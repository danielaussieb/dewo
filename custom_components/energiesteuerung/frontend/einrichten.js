// Energiesteuerung -- Seite "Einrichtung" (BLAETTERN_V1 22.12.2026, E307; Nutzer 22.12.: "einfach was zum Durchschalten, vor und zurueck, fertig").
// Links das Haus, die Geraete und alles Allgemeine; rechts eine Seite nach der anderen, unten fest Zurueck und Weiter. Die Seiten selbst kommen von
// einrichten.py (dieselben Schritte und Pruefungen wie im Dialog); hier steht nur, wie eine Frage aussieht. Was in einer Seite steht, bleibt beim
// Blaettern stehen. Setzt nur Text (Namen kommen vom Standort). Reines ASCII: Umlaute als \u-Escapes.

export const VERSION = "EINRICHTEN_V1";
const K = "energiesteuerung/einrichten_";
const NEUSTART_MS = 240000, NEUSTART_TAKT = 4000;
const WARTE_MS = 900, GERAET_VERSUCHE = 12, LISTE_MAX = 60;
const APP_SCHRITTE = [["quelle", "App in Home Assistant bekannt machen"], ["installieren", "App laden und installieren"], ["starten", "App starten"], ["warten", "Verbinden"]];   // APP_HOLEN_V1
const NICHT_DA = "__gibt_es_nicht__";   // "Gibt es bei mir nicht"
const EINHEIT = { W: ["W", "kW"], kW: ["W", "kW"], kWh: ["kWh", "Wh", "MWh"], "\u00b0C": ["\u00b0C", "\u00b0F", "K"], "%": ["%"] };
const ENTITY = /^[a-z_]+\.[a-z0-9_]+$/;
const UHR = /^([01]?\d|2[0-3]):[0-5]\d$/;
const NAME = { user: "Was", geraet_wahl: "Welches", modus: "Start", schalten: "Womit", programm: "Programm", ziel: "Zeit", ww_speicher: "Speicher", ww_zeiten: "Zeiten", ww_legio: "Schutz", woraus: "Strom", schutz: "Fein", satz: "Pr\u00fcfen" };
const WASSER = ["ww_speicher", "ww_zeiten", "ww_legio"];
const LEISTE = ["user", "modus", "schalten", "ziel", "satz"];       // die Schrittleiste eines Geraets; "woraus" und "schutz" kommen dazu, wenn es sie gibt
const ETAPPEN = [   // die Einrichtung des Hauses: wo man gerade ist. Eine Seite, die hier fehlt, zaehlt zur Etappe davor
  ["Haus", ["haus", "stufe1", "bild", "bild_falsch", "bild_fehlt"]], ["Schalten", ["evcc", "stufe2", "zweiter"]],
  ["Messwerte", ["strom", "speicher", "auto", "waerme_waermepumpe", "waerme_puffer", "waerme_warmwasser", "waerme_heizstab", "waerme_holzkessel", "waerme_heizkessel", "waerme_solarthermie", "waerme_haus", "waerme_nebengebaeude", "geraete", "stellen", "umgebung", "steuerung", "helfer"]],
  ["Prognose und Preise", ["richtung", "prognose", "dach", "dach_wr", "planung", "verbrauch", "verbrauch_stimmt", "tarif", "preis", "preis_app", "zeiten", "netzentgelt", "griffe", "griffe_rezept", "griffe_wert"]], ["Pr\u00fcfen", ["regeln", "abschluss"]],
];
// EIN_ABSCHLUSS_V1 (24.12.2026, Ansage des Nutzers "man hat dreimal einen Abschluss"): ein Geraet ist EIN Weg mit drei Etappen, oben immer zu sehen; fertig ist er erst, wenn die Automatik an ist
// TEILE_V1 (25.12.2026, Ansage des Nutzers "das ganze Menue braucht klarere Strukturen und Status"): vorn steht jeder Teil der Anlage mit genau einem Zustand (teile.py), darunter, was fuers ganze Haus gilt.
// Ein Punkt, der hier fehlt, steht unter "Regeln und Ziele"
const WERT_SEITEN = [...ETAPPEN[2][1], "tarif"];
const GANZ = [["regeln", "Regeln und Ziele", ["regeln", "ziele", "einst"]], ["zugang", "Meldungen und Zug\u00e4nge", ["meldungen", "zugaenge", "evcc", "ohmpilot"]], ["autos", "Automatiken", ["tests", "anlage_schalten"]], ["", "", ["anlage_angaben", "anlage_teil", "autos_soc", "ladepunkte", "fahrtag", "kacheln", "kacheln_namen", "uebernehmen"]]];
const ZU_AUTO = ["autos_soc", "ladepunkte", "fahrtag"];   // LADEPUNKT_WAHL_V1: wer sein Auto sucht, sucht es unter "Autos und Laden"; nur ohne einen solchen Teil steht es bei "Fuers ganze Haus"
const ganzVon = (id) => (GANZ.find((b) => b[2].includes(id.split("|")[0])) || GANZ[0])[0];
const ZEICHEN = { fertig: ["ok", "\u2713"], fehlt: ["w", "!"], neu: ["neu", "\u25cf"], aus: ["leer sw", ""], ohne: ["leer", "\u2013"], an: ["ok sw", ""], ein: ["fest", "\u2713"] };   // AN_AUS_V1 (31.12.2026, Echtfall zweites Haus: der Akku hie\u00df "fertig", die W\u00e4rmepumpe "an", beide schalteten): eingerichtet ist ein Haken, geschaltet ein kleiner Schalter. Jede Zeile mit einer Automatik sagt an oder aus
const BEREIT_MS = 30000, NACHSEHEN_MS = 20000, STAND = (u) => JSON.stringify(u || null);
const SAGT_AUS = ["Test fehlt", "noch aus", "fehlt noch", "kurz aus", "Grundzustand", "Test l\u00e4uft", "schaltet nicht", "geht nicht"];   // AN_AUS_V1: Woerter, nach denen kein "aus" mehr noetig ist (teile.py, _autoStand)
const LEGENDE = [["an", "an", "eingerichtet, die App schaltet hier nach Plan"], ["aus", "aus", "eingerichtet, die App schaltet hier nicht"], ["ein", "eingerichtet", "alles angegeben, hier gibt es nichts einzuschalten"], ["fehlt", "fehlt noch", "auch \u201eAngabe fehlt\u201c oder \u201eTest fehlt\u201c, der Grund steht daneben"], ["neu", "nicht \u00fcbernommen", "deine \u00c4nderung wartet noch"]];
const WEG4 = ["Angaben", "\u00dcbernehmen", "Testen", "L\u00e4uft"];   // EIN_ABSCHLUSS_V1: ein Weg fuer alles, oben immer zu sehen
const BEIM = { ang: "Angaben", ziel: "Vorgaben", regel: "Regeln", einst: "Feineinstellungen" };   // BEIM_TEIL_V1
const beimTeil = (o) => { const [a, b] = String((o || {}).schluessel || "").split("|"); return b && BEIM[a] ? a : ""; };
const plural = (n, eins, viele) => (n === 1 ? eins : n + " " + viele);
const reihung = (L) => (L.length < 2 ? L.join("") : L.slice(0, -1).join(", ") + " und " + L[L.length - 1]);
const WO = { regeln: "Alles auf einen Blick, das meiste gleich \u00e4nderbar", ziele: "Worauf die App achten soll", anlage_schalten: "Was die App schaltet und was etwas anderes", tests: "Die letzten Ergebnisse",
  anlage_angaben: "Gr\u00f6\u00dfen, Leistungen und Verbrauch", anlage_verbrauch: "\u00d6l, Gas, Holz oder Strom im Jahr", anlage_teil: "Zum Beispiel Akku, Wallbox oder W\u00e4rmepumpe", zugaenge: "Adressen und Schl\u00fcssel, zum Beispiel evcc und Tibber", meldungen: "Welche Handys Nachrichten bekommen", autos_soc: "Ladestand unterwegs, und was in evcc kein Auto ist", ladepunkte: "Welche die App zeigt und plant", fahrtag: "Damit ein Auto an Tagen ohne Fahrt nicht unn\u00f6tig voll geladen wird", kacheln: "Zisterne, R\u00e4ume und was dein Haus sonst noch hat", kacheln_namen: "Zum Beispiel \u201eSolardach\u201c statt \u201ePV\u201c" };

const WW_WP = (h) => (h.grund || "").startsWith("um ihn k\u00fcmmert sich");   // der Warmwasserspeicher geh\u00f6rt zur Warmwasser-W\u00e4rmepumpe
const FRAGE = "Welches Ger\u00e4t?";
const TEXT = {   // hier geht es gleich weiter, der Dialog von HA schickt an eine andere Stelle
  anlage_teil: "W\u00e4hle, was dazukommt oder sich \u00e4ndert. Danach kommen nur die Fragen dazu.",
  anlage_schalten: "W\u00e4hle, was sich \u00e4ndert. Danach kommen nur die Fragen dazu. Ein neuer Weg plant zuerst nur, schalten darf er erst nach bestandener Pr\u00fcfung.",
};

const STUFEN = [[/^Schalter Stufe 1/, "Schalter"], [/^Leistung Stufe 1/, "Leistung"], [/^Schalter Stufe 2/, "Schalter f\u00fcr die zweite Heizstufe"], [/^Leistung Stufe 2/, "Leistung der zweiten Heizstufe"], [/^Schaltabstand \(Grad\)/, "Schaltet wieder ein, wenn es so viel Grad k\u00e4lter ist"]];
const TITEL = { planung: "Angaben f\u00fcr den Plan" };
const ANDERS = [
  [/^Haus h\u00f6chstens beim Aufheizen \(Estrich\)/, "So warm darf das Haus beim Aufheizen h\u00f6chstens werden"], [/^\u00dcberbr\u00fcckung ohne Holz h\u00f6chstens/, "So lange kommt das Haus h\u00f6chstens ohne Holz aus"],
  [/^Au\u00dfen(luft)?: Temperatur am Kesself\u00fchler/, "Au\u00dfentemperatur"], [/^Warmwasser: Temperatur am Kesself\u00fchler/, "Warmwasser: Temperatur laut Heizkessel"],   // Werkstattwoerter in Feldnamen: der Name in Home Assistant bleibt, hier steht, worum es geht
  [/^Was ein Start der W\u00e4rmepumpe kostet/, "Verschlei\u00df je Start der W\u00e4rmepumpe"], [/^Vorrat oben im Puffer \u00fcber dem Vorlauf/, "Pufferspeicher oben: so viel w\u00e4rmer als der Vorlauf"],
  [/^evcc: h\u00f6chstens so viel Leistung h\u00e4lt evcc f\u00fcr eine startende W\u00e4rmepumpe frei/, "So viel Solarstrom l\u00e4sst evcc h\u00f6chstens f\u00fcr den Start der W\u00e4rmepumpe \u00fcbrig"],
  [/^Zusatzakku: Untergrenze, unter die er nur mit eigener Sonne liefert/, "Zusatzakku: darunter liefert er nur Strom aus eigenen Modulen"], [/^Zusatzakku: Schutzgrenze, unter die er nie geliefert wird/, "Zusatzakku: darunter liefert er nie"],
];
const NEBENBEI = [
  [/^F\u00fchler im Raum/, "Jedes Thermometer in Home Assistant geht, auch ein Raumthermostat. Es muss nicht zum Schalter der Heizung geh\u00f6ren. Bei mehreren gilt der erste, der einen Wert meldet."],
  [/^Tagesmittel drau\u00dfen unter/, "Ein guter Anfang ist die Heizgrenze deines Hauses. Ist es im Tagesmittel w\u00e4rmer, bleibt die Heizung aus, zum Beispiel im Sommer."],
  // woher die Zahl kommt und wie genau sie sein muss
  [/^Energie je Lauf/, "Eine Sch\u00e4tzung gen\u00fcgt. Misst ein Stecker mit, zeigt die App hier nach einigen L\u00e4ufen den gemessenen Verbrauch."],
  [/^So lange l\u00e4uft es/, "Ungef\u00e4hr gen\u00fcgt, lieber etwas zu lang."],
  [/^Leistung \(W\)/, "So viel braucht es, wenn es l\u00e4uft. Das steht auf dem Typenschild."],
  [/^H\u00f6chstens am Tag/, "Mehr Strom gibt ihm die App an einem Tag nicht, auch wenn die Sonne scheint."],
];
const TITEL_FRAGT = ["modus", "anlage_teil", "anlage_schalten", "geraet_wahl", "user"];   // hier fragt die Ueberschrift selbst
const WAEHLT = ["kacheln", "anlage_teil", "anlage_schalten", "anlage_wert", "anlage_angaben_wahl", "einstellungen", "tests"];   // hier wird nur ausgesucht: keine Eingabe, die verloren gehen koennte
const SPEICHERT = ["regeln", "ziele", "einst_fort", "anlage_angaben", "zugaenge", "meldungen", "anlage_entity", "einst_grund", "anlage_flaeche", "anlage_wr", "autos_soc", "ladepunkte", "fahrtag_zeigt", "kachel", "kacheln_namen"];   // hier ist nach dem Knopf Schluss: er sagt, was er tut

const NOCHMAL = "tippe auf \u201eTrotzdem weiter\u201c";
const WEGE = [   // die Texte kommen aus dem Dialog; hier heissen die Wege anders
  [/Mehrere Zeiten mit Komma trennen: [\d:, -]+\. Es gehen nur Viertelstunden\./g, "Es gehen nur Viertelstunden."],
  [/Separate several periods with a comma: [\d:, -]+\. Quarter hours only\./g, "Quarter hours only."],
  [/Ab jetzt rechnet die App mit deinem Haus\./g, "Nach dem \u201e\u00dcbernehmen\u201c rechnet die App mit deinem Haus."],
  [/ Genauer geht es in Grad am Kompass[^.]*\./g, ""], [/ \(Ziel \u201enach Preis\u201c\)/g, ""],
  [/, nichts vorgew\u00e4hlt\./g, "."], [/ \(bis 1000\)/g, ""], [/Au\u00dfen(luft)?: Temperatur am Kesself\u00fchler/g, "Au\u00dfentemperatur"], [/: Temperatur am Kesself\u00fchler/g, ": Temperatur laut Heizkessel"],   // wie das Feld (ANDERS), sonst findet der Hinweis sein Feld nicht
  [/\bauf OK\b/g, "auf \u201eWeiter\u201c"],
  [/Noch leer\. Zum \u00dcberspringen noch einmal auf den Knopf unten tippen\./g, "Noch leer. Zum \u00dcberspringen " + NOCHMAL + "."],   // der Knopf heisst dann so
  [/dr\u00fccke (?:unten )?noch einmal auf den Knopf(?: unten)?/g, NOCHMAL], [/(: |, |und )noch einmal auf den Knopf unten/g, "$1" + NOCHMAL],
  [/\u201eNeu konfigurieren\u201c fragt nur/g, "die Einrichtung fragt nur"], [/fragt \u201eNeu konfigurieren\u201c nur/g, "kommen nur die Fragen f\u00fcr"],
  [/Konfigurieren \u2192 Anlage \u00e4ndern \u2192 \u201e?([^\u201e\u201c.\u2192\n]+?)\u201c?\./g, "in der \u00dcbersicht unter \u201e$1\u201c."],
  [/\u201e?Konfigurieren\u201c? \u2192 \u201e?Entwurf der Einrichtung \u00fcbernehmen\u201c?/g, "in der \u00dcbersicht \u201e\u00dcbernehmen\u201c"],
  [/(unter )?\u201e?(?:Konfigurieren|Anlage \u00e4ndern)\u201c? \u2192 \u201e?(Ger\u00e4te|Zug\u00e4nge der App|Anlage \u00e4ndern|Angaben zum Haus|Solar-Prognose|Ziele des Hauses)\u201c?/g, "in der \u00dcbersicht unter \u201e$2\u201c"],
  [/unter \u201eAnlage \u00e4ndern\u201c bei \u201eevcc direkt verbinden\u201c/g, "in der \u00dcbersicht unter \u201eMeldungen und Zug\u00e4nge \u2192 evcc direkt verbinden\u201c"],   // AUTO_EVCC_V1
  [/\u201eAngaben zum Haus\u201c und \u201eSensor austauschen\u201c/g, "\u201eDein Haus\u201c beim jeweiligen Teil"], [/\u201eAngaben zum Haus\u201c/g, "\u201eDein Haus\u201c beim jeweiligen Teil"],   // BEIM_TEIL_V1
  [/Unter in der \u00dcbersicht unter/g, "In der \u00dcbersicht unter"], [/\u201eAnlage \u00e4ndern\u201c/g, "\u201eDein Haus\u201c"],
  [/ unter Konfigurieren\b/g, " in der \u00dcbersicht"], [/ \(siehe oben\)/g, ""], [/In Klammern steht, was m\u00f6glich ist\.[ \t]*/g, ""],
  [/unter \u201eSensor austauschen\u201c( beim Strompreis)?/g, "unter \u201eDein Haus\u201c beim jeweiligen Teil"], [/Jetzt kannst du das Ger\u00e4t einschalten\./g, "Jetzt kannst du die Automatik einschalten."], [/Vorgaben an evcc/g, "Autoladen abstimmen"],
  [/Vorbedingungen gepr\u00fcft/g, "Ger\u00e4t erreichbar"], [/Einschalten, es meldet an/g, "Eingeschaltet"], [/Zur\u00fcck auf aus/g, "Wieder ausgeschaltet"], [/Was dabei genau geschaltet wurde, steht auf der Seite \u201eStrom \+ W\u00e4rme\u201c unter \u201eWas die App geregelt hat\u201c\.\s*/g, ""],
  [/Fenster schlie\u00dfen, neu beginnen und eine andere Schaltart w\u00e4hlen/g, "zur\u00fcck und eine andere Schaltart w\u00e4hlen"], [/Fenster schlie\u00dfen, neu beginnen und \u201eNur empfehlen\u201c w\u00e4hlen/g, "zur\u00fcck und \u201eNur empfehlen\u201c w\u00e4hlen"],
  [/Bitte den Assistenten schlie\u00dfen und neu \u00f6ffnen\./g, "Bitte das Ger\u00e4t in der \u00dcbersicht noch einmal \u00f6ffnen."], [/, sonst beim Eintrag \u22ee \u2192 \u201eNeu konfigurieren\u201c/g, ""], [/Nichts zu tun: der Standort ist schon so\./g, "Es hat sich nichts ge\u00e4ndert."],
  [/Du kannst das Fenster schlie\u00dfen: der/g, "Du kannst die Seite verlassen: Der"],
  [/wenn der Plan es will/g, "wenn es g\u00fcnstig ist"], [/\(beim Vorladen ([^)]*)\)/g, "(mit viel PV-Strom $1)"],
  [/^\u2705\s*/gm, ""], [/\u2705/g, "\u2713"], [/\u26aa/g, "\u25cb"], [/\u23f3/g, "\u2026"], [/\u274c/g, "\u2717"], [/\u2796/g, "\u2013"], [/\u26a0\uFE0F?\s*/g, "Achtung: "],
  [/unter \u201e(Das gilt in deinem Haus|Ziele des Hauses)\u201c/g, "unter \u201eRegeln und Ziele \u2192 $1\u201c"], [/unter \u201e(Zug\u00e4nge der App|Wer bekommt Meldungen\?)\u201c/g, "unter \u201eMeldungen und Zug\u00e4nge \u2192 $1\u201c"],   // GLIEDERUNG_V1: der ganze Weg
  [/unter \u201eSolar-Prognose\u201c/g, "unter \u201ePV-Anlage \u2192 Solar-Prognose\u201c"], [/unter \u201eVerbrauch der Heizung\u201c/g, "unter \u201eWohnhaus \u2192 Verbrauch der Heizung\u201c"], [/unter \u201eWer schaltet was\u201c/g, "unter \u201eAutomatiken \u2192 Wer schaltet was\u201c"],
];
const AENDERN = { zurueck_modus: "Wer es startet", zurueck_schalten: "Schalter und Messwerte", zurueck_programm: "Programm", zurueck_ziel: "Zeit und Verbrauch", zurueck_schutz: "Wann es starten darf" };
const AENDERN_HEIZT = { zurueck_user: "Name", zurueck_schalten: "Schalter und Messwerte", zurueck_ziel: "Temperatur im Raum und drau\u00dfen", zurueck_woraus: "Welcher Strom, wie viel am Tag", zurueck_schutz: "Zeiten und Sperrschalter" };   // ELEKTROHEIZUNG_V1
const RAUMFELD = /^(F\u00fchler im Raum|Wunschtemperatur|Schaltet wieder ein, wenn es so viel k\u00e4lter|Bei viel PV-Strom w\u00e4rmer)/;
function kurzliste(L) {   // [[Wort, Wert]] -> eine kleine Tafel statt eines langen Satzes
  const d = el("dl", "k kurz"); let vor = "";
  for (const [a, b] of L) { d.append(el("dt", "", a === vor ? "" : a), el("dd", "", b)); vor = a; }
  return d;
}

const KACHEL = 256, KARTE_ZOOM = 19, WINDE = ["Nord", "Nordost", "Ost", "S\u00fcdost", "S\u00fcd", "S\u00fcdwest", "West", "Nordwest"];
export function windName(g) { return WINDE[Math.round((((g % 360) + 360) % 360) / 45) % 8]; }
export function kachelOrt(lat, lon, z) {   // Grad -> Ort in Kacheln (Web-Mercator)
  const n = 2 ** z, b = (lat * Math.PI) / 180;
  return { x: ((lon + 180) / 360) * n, y: ((1 - Math.log(Math.tan(b) + 1 / Math.cos(b)) / Math.PI) / 2) * n };
}
async function kartenSchluessel(hass) {   // null: \u00e4lteres Home Assistant ohne eigene Kartenbilder
  try { return (await hass.callWS({ type: "map_tiles/access_token" })).token || null; } catch (x) { return null; }
}
let karteAn = false;   // KARTE_TIPP_V1: die Kartenbilder verraten OpenStreetMap den Standort -- erst nach "Karte zeigen", und nur, solange die Seite offen ist
function karte(hass, lies, setze, kopfId, was, start, weg) {   // die Himmelsrichtung der Module: ein Pfeil auf der Karte am eigenen Haus; ohne Karte bleibt der Kompass
  const c = hass.config || {}, lat = c.latitude, lon = c.longitude, ort = typeof lat === "number" && typeof lon === "number" && (lat || lon) ? kachelOrt(lat, lon, KARTE_ZOOM) : null;
  const num = (w) => { const z = leer(w) ? NaN : Number(String(w).trim().replace(",", ".")); return isFinite(z) ? z : null; }, war = num(start);   // start: was gespeichert ist, nicht was seither eingestellt wurde
  let grad = num(lies()), dx = 0, dy = 0;
  const feld = el("div", "karte"), bild = el("div", "kacheln"), pfeil = el("div", "pfeil"), griff = el("div", "griff");
  pfeil.append(griff); feld.append(bild);
  for (const [t, k] of [["N", "n"], ["O", "o"], ["S", "s"], ["W", "w"]]) feld.append(el("b", "wind " + k, t));
  feld.append(pfeil);
  const text = el("output", "grad"), quelle = el("small", "quelle", "Karte: \u00a9 OpenStreetMap");
  const schieb = el("span", "", " Liegt dein Haus nicht in der Mitte, verschieb die Karte."), passt = knopf("link", () => stell(180), "S\u00fcden stimmt");
  griff.setAttribute("role", "slider"); griff.setAttribute("aria-valuemin", "0"); griff.setAttribute("aria-valuemax", "359"); griff.setAttribute("aria-labelledby", kopfId);
  // RICHTUNG_FEST_V1 (26.12.2026, Nutzer: beim Scrollen ins Bild getippt, schon war die Himmelsrichtung verstellt): gedreht wird erst nach "Richtung aendern"; davor scrollt der Finger ueber das Bild hinweg.
  // Darunter steht, was vorher galt, mit dem Weg zurueck
  let auf = false;
  const wort = (g) => windName(g) + " \u00b7 " + Math.round(g) + "\u00b0", satz = el("span"), vorher = el("div", "hilfe"), dreh = knopf("k dreher", () => offen(!auf));
  const offen = (an) => { auf = an; feld.classList.toggle("auf", an); griff.tabIndex = an ? 0 : -1; mal(); if (an) { feld.scrollIntoView({ block: "nearest" }); griff.focus({ preventScroll: true }); } };
  const mal = () => {
    satz.textContent = auf ? "Zieh den Pfeil dorthin, wohin die " + (was || "Module") + " zeigen." : "Der Pfeil zeigt dorthin, wohin die " + (was || "Module") + " zeigen."; schieb.hidden = !auf || !mit;
    dreh.textContent = auf ? "Fertig" : grad === null ? "Richtung einstellen" : "Richtung \u00e4ndern"; griff.setAttribute("aria-disabled", String(!auf));
    vorher.hidden = war === null || grad === war; vorher.replaceChildren(...(vorher.hidden ? [] : ["Ge\u00e4ndert, vorher " + wort(war) + ". ", knopf("link", () => { grad = war; setze(String(start)); mal(); gemeldet(); dreh.focus({ preventScroll: true }); }, "Zur\u00fccksetzen")]));
    const g = grad === null ? 180 : grad;
    pfeil.style.transform = "rotate(" + g + "deg)"; pfeil.classList.toggle("offen", grad === null);
    passt.hidden = grad !== null; leer_.hidden = !weg || grad === null;
    text.textContent = grad === null ? "Noch keine Richtung gew\u00e4hlt" : wort(g);
    griff.setAttribute("aria-valuenow", String(Math.round(g))); griff.setAttribute("aria-valuetext", text.textContent);
  };
  const gemeldet = () => feld.dispatchEvent(new Event("input", { bubbles: true })), leer_ = knopf("link", () => { grad = null; setze(""); mal(); gemeldet(); dreh.focus({ preventScroll: true }); }, "Entfernen");
  const stell = (g) => { grad = ((Math.round(g) % 360) + 360) % 360; setze(String(grad)); mal(); gemeldet(); };
  const zeig = knopf("link", () => { karteAn = true; kacheln(); }, "Karte zeigen"), frage = el("div", "kfrage", zeig, el("small", "quelle", "OpenStreetMap sieht dabei, wo dein Haus steht."));
  let mit = false, lauf = 0, stumm = false;   // die Kacheln holt Home Assistant selbst bei OpenStreetMap, dieser Browser fragt dort nie an
  const kacheln = async () => {
    if (!karteAn) return;
    frage.hidden = true;
    if (stumm) return;   // kam hier kein einziges Bild, bleibt es beim Kompass
    const nr = ++lauf;
    const t = await kartenSchluessel(hass);
    if (nr !== lauf) return;
    if (!t) { ohne(); return; }
    const w = feld.clientWidth || 320, h = feld.clientHeight || 320, x0 = ort.x * KACHEL - dx - w / 2, y0 = ort.y * KACHEL - dy - h / 2, B = [];
    for (let x = Math.floor(x0 / KACHEL); x * KACHEL < x0 + w; x++) for (let y = Math.floor(y0 / KACHEL); y * KACHEL < y0 + h; y++) {
      const i = el("img"), u = "/api/map_tiles/raster/" + KARTE_ZOOM + "/" + x + "/" + y + ".png?token=" + encodeURIComponent(t);
      i.alt = ""; i.draggable = false; i.referrerPolicy = "no-referrer";
      i.src = hass.hassUrl ? hass.hassUrl(u) : u;
      i.style.left = x * KACHEL - x0 + "px"; i.style.top = y * KACHEL - y0 + "px";
      i.addEventListener("load", () => { if (nr !== lauf || mit) return; mit = true; feld.style.maxWidth = ""; quelle.hidden = false; mal(); });   // breit wird es erst, wenn ein Bild da ist
      i.addEventListener("error", () => { i.remove(); if (nr === lauf && !bild.children.length) { stumm = true; ohne(); } });
      B.push(i);
    }
    bild.style.transform = ""; bild.replaceChildren(...B);
  };
  const ohne = () => { mit = false; feld.style.maxWidth = "300px"; bild.replaceChildren(); quelle.hidden = true; mal(); };
  let zug = null;
  feld.addEventListener("pointerdown", (e) => {   // am Pfeil drehen, daneben die Karte schieben
    if (!auf || !e.isPrimary) return;
    const r = feld.getBoundingClientRect(), x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2;
    zug = { dreht: !mit || e.composedPath().includes(griff), x: e.clientX, y: e.clientY, dx, dy, weit: false, px: x, py: y };
    feld.setPointerCapture(e.pointerId); e.preventDefault(); griff.focus({ preventScroll: true });
  });
  feld.addEventListener("pointermove", (e) => {
    if (!zug) return;
    const r = feld.getBoundingClientRect(), x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2;
    if (Math.hypot(e.clientX - zug.x, e.clientY - zug.y) > 4) zug.weit = true;
    if (zug.dreht) stell((Math.atan2(x, -y) * 180) / Math.PI);
    else if (zug.weit) { dx = zug.dx + e.clientX - zug.x; dy = zug.dy + e.clientY - zug.y; bild.style.transform = "translate(" + (dx - zug.dx) + "px," + (dy - zug.dy) + "px)"; }
  });
  const los = () => { if (!zug) return; const z = zug; zug = null; if (z.dreht || !z.weit) { if (!z.weit) stell((Math.atan2(z.px, -z.py) * 180) / Math.PI); } else kacheln(); };
  feld.addEventListener("pointerup", los); feld.addEventListener("pointercancel", () => { zug = null; if (mit) kacheln(); });
  griff.addEventListener("keydown", (e) => { if (!auf) return; const d = { ArrowRight: 5, ArrowUp: 5, ArrowLeft: -5, ArrowDown: -5 }[e.key]; if (d) { e.preventDefault(); stell((grad === null ? 180 : grad) + d); } });
  new IntersectionObserver((L) => { if (auf && !L[L.length - 1].isIntersecting) offen(false); }).observe(feld);   // weitergescrollt: beim naechsten Vorbeikommen ist es wieder fest
  offen(false); ohne();
  if (ort) new ResizeObserver(kacheln).observe(feld); else frage.hidden = true;
  return el("div", "", el("p", "hilfe", satz, schieb), feld, el("div", "unter", el("span", "", text, passt, leer_), quelle), vorher, dreh, frage);
}

export function wege(t) { return WEGE.reduce((x, [a, b]) => x.replace(a, b), t); }
function entfalten(r) {   // LISTE_EINMAL_V1: grosse Auswahllisten kommen als Nummern in eine gemeinsame Tafel
  if (!r || !r.tafel) return r;
  const T = r.tafel.map(([value, label]) => ({ value, label }));
  const f = (L) => { for (const x of L || []) { const s = (x.selector || {}).select; if (s && s.nummern) { s.options = s.nummern.map((i) => T[i]); delete s.nummern; } f(x.schema); } };
  f(r.felder); delete r.tafel;
  return r;
}
function umschreiben(r) {   // -> dieselbe Antwort mit den Wegen dieser Seite; Namen von Feldern und Werte bleiben unberuehrt
  if (!r || typeof r !== "object") return r;
  for (const k of ["text", "abgelehnt"]) if (typeof r[k] === "string") r[k] = wege(r[k]);
  for (const k of Object.keys(r.fehler || {})) r.fehler[k] = wege(String(r.fehler[k]));
  const f = (L) => { for (const x of L || []) { if (x.hilfe) x.hilfe = wege(x.hilfe); for (const y of ((x.selector || {}).select || {}).options || []) if (y.label === "Puffer") y.label = "Pufferspeicher"; f(x.schema); } };
  f(r.felder);
  return r;
}

const WAS = {   // was ein Handgriff am Geraet bewirkt
  stellweg_test: "Pr\u00fcft einmal, ob das Schalten klappt", selbsttest: "Probelauf: schaltet das Ger\u00e4t ein paar Minuten ein und danach wieder zur\u00fcck", scharf_an: "Ab dann schaltet die App von selbst, so wie du es eingestellt hast", scharf_aus: "Die App schaltet hier dann nichts mehr",
  test_ansehen: "So lief die letzte Pr\u00fcfung", aendern: "Start, Zeit und Sensoren", teilen: "Jeder bekommt seinen eigenen Schalter und eigene Werte", entfernen: "Die App schaltet es dann nicht mehr und vergisst die Einstellungen", steuern: "Die App soll es starten oder schalten",
};

const WAS_HEIZT = { aendern: "Temperaturen, Strom, Zeiten, Schalter" };   // ELEKTROHEIZUNG_V1
const WAS_RAT = { aendern: "Auch, ob die App es schalten soll", entfernen: "Die App nennt daf\u00fcr dann keine beste Zeit mehr und vergisst die Einstellungen" };   // NUR_EMPFOHLEN_V1

const VORAUS = [{ next_step_id: "aendern" }, { "Wie weiter?": "zurueck_ww_speicher" }], VORAUS_TEXT = "Ohne diese Angabe macht die App warmes Wasser nur dann auf Vorrat, wenn gerade genug Sonnenstrom \u00fcbrig ist. Sag ihr, wie gro\u00df der Speicher ist, dann plant sie mehrere Tage voraus. Die geplanten Zeiten stehen danach auf \u201eStrom + W\u00e4rme\u201c.";   // VORAUS_FEHLT_V1 (26.12.2026, Echtfall zweites Haus): ein Geraet von vor Paket 58
const FEHLT = { programm: "Programm am Ger\u00e4t", test: "Schalt-Test", an: "Einschalten" };   // ES_FEHLT_V1: der eine naechste Schritt, bis ein Geraet nach Plan schaltet (optionen.py es_fehlt)
const SCHRITT = { programm: ["Programm w\u00e4hlen", "X braucht noch das Programm, das die App starten soll. Danach kommen Schalt-Test und Einschalten.", "Programm am Ger\u00e4t w\u00e4hlen"], test: ["Jetzt testen", "X wartet auf den Schalt-Test. Die App schaltet dabei einmal ein und wieder aus. Danach schaltest du die Automatik ein.", "Einmal testen, dann einschalten"], an: ["Einschalten", "Der Schalt-Test von X ist bestanden. Es fehlt nur noch das Einschalten.", "Test bestanden, nur noch einschalten"] };
const KURZ = { regeln: "Was in deinem Haus gilt", ziele: "Ziele", meldungen: "Handys", zugaenge: "evcc, Tibber" };

// ORT_ZEIGEN_V1 (26.12.2026): Wetter und Sonnenstand rechnet die App fuer den Ort, den Home Assistant kennt. Gezeigt, nie gefragt; geaendert wird er in Home Assistant, die App nimmt ihn von selbst.
const HB_TEIL = { warmwasser: ["hb.warmwasser", "hb.heizung"], puffer: ["hb.warmwasser"], heizstab: ["hb.warmwasser"], solarthermie: ["hb.warmwasser"], waermepumpe: ["hb.heizung"], holzkessel: ["hb.heizung"] };   // FRAGE_DA_V1: wo die offene Frage zu diesem Platz steht (basis/hausbild.py einstufen, kern.py HB_TEILE). Am Puffer ist es der Heizstab; am Warmwasser auch, ob es einen Puffer gibt
const ORT_ZOOM = 12;   // rund zehn Kilometer im Bild: man erkennt den eigenen Ort
export function ortVon(hass) {   // -> { lat, lon } oder null: nicht eingetragen (0/0) oder nicht lesbar
  const c = (hass && hass.config) || {}, a = c.latitude, b = c.longitude;
  return typeof a === "number" && typeof b === "number" && isFinite(a) && isFinite(b) && (a || b) ? { lat: a, lon: b } : null;
}
export function ortWort(o) {   // "52,52\u00b0 Nord, 13,40\u00b0 Ost"
  const g = (x) => Math.abs(x).toFixed(2).replace(".", ",") + "\u00b0";
  return g(o.lat) + (o.lat < 0 ? " S\u00fcd, " : " Nord, ") + g(o.lon) + (o.lon < 0 ? " West" : " Ost");
}
function ortBlock(hass) {
  const o = ortVon(hass), weg = el("a", "", "Einstellungen \u2192 System \u2192 Allgemein \u2192 Standort bearbeiten"); weg.href = "/config/general";
  const wo = el("p", "ein", o ? "Falsch? \u00c4ndern kannst du ihn in Home Assistant unter " : "Trag ihn in Home Assistant ein unter ", weg, ". Die App nimmt ihn dann von selbst.");
  if (!o) return el("div", "", el("p", "", "In Home Assistant ist kein Ort eingetragen. Ohne ihn fehlen der App Wetter und Solar-Prognose."), wo);
  const feld = el("div", "karte ortk"), bild = el("div", "kacheln"), quelle = el("small", "quelle", "Karte: \u00a9 OpenStreetMap"), frage = el("div", "kfrage"), nein = el("p", "hilfe", "Die Karte l\u00e4sst sich hier gerade nicht laden.");
  feld.append(bild, el("div", "punkt")); feld.hidden = quelle.hidden = nein.hidden = true; feld.setAttribute("role", "img"); feld.setAttribute("aria-label", "Karte, der Punkt in der Mitte ist der Ort aus Home Assistant");
  const zeig = async () => {
    karteAn = true; frage.hidden = true; feld.hidden = false;
    const weg_ = () => { feld.hidden = quelle.hidden = true; nein.hidden = false; };
    const t = await kartenSchluessel(hass);
    if (!t) { weg_(); return; }
    const m = kachelOrt(o.lat, o.lon, ORT_ZOOM), w = 420, x0 = m.x * KACHEL - w / 2, y0 = m.y * KACHEL - w / 2, B = [];
    for (let x = Math.floor(x0 / KACHEL); x * KACHEL < x0 + w; x++) for (let y = Math.floor(y0 / KACHEL); y * KACHEL < y0 + w; y++) {
      const i = el("img"), z = "/api/map_tiles/raster/" + ORT_ZOOM + "/" + x + "/" + y + ".png?token=" + encodeURIComponent(t);
      i.alt = ""; i.referrerPolicy = "no-referrer"; i.src = hass.hassUrl ? hass.hassUrl(z) : z;
      i.style.left = "calc(50% + " + (x * KACHEL - x0 - w / 2) + "px)"; i.style.top = "calc(50% + " + (y * KACHEL - y0 - w / 2) + "px)";
      i.addEventListener("load", () => { quelle.hidden = false; }); i.addEventListener("error", () => { i.remove(); if (!bild.children.length) weg_(); });
      B.push(i);
    }
    bild.replaceChildren(...B);
  };
  frage.append(knopf("link", zeig, "Auf der Karte zeigen"), el("small", "quelle", "OpenStreetMap sieht dabei, in welcher Gegend dein Haus steht."));
  if (karteAn) zeig();
  return el("div", "", el("p", "", "Wetter und Sonne rechnet die App f\u00fcr den Ort aus Home Assistant: " + ortWort(o) + "."), feld, quelle, nein, frage, wo);
}

// ---------------------------------------------------------------- Kleinkram
function el(tag, klasse, ...kinder) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  for (const k of kinder) if (k !== null && k !== undefined && k !== "") e.append(k);
  return e;
}
function knopf(klasse, tun, ...kinder) {
  const b = el("button", klasse, ...kinder);
  b.type = "button";
  b.addEventListener("click", tun);
  return b;
}
export function ohneBild(t) { return String(t || "").replace(/^(\p{Extended_Pictographic}|\uFE0F|\u200D|\s)+/u, ""); }   // Bildzeichen am Anfang eines Menuepunkts
export function teilen(t) {   // "Nur empfehlen -- du startest selbst" -> [Ueberschrift, Erklaerung]
  const i = t.indexOf(" \u2013 ");
  return i > 0 ? [t.slice(0, i), wege(t.slice(i + 3, i + 4).toUpperCase() + t.slice(i + 4))] : [t, ""];
}
export function sensorTeile(label, id) {   // "Geschirrspueler Leistung \u00b7 0 W (sensor.x) \u00b7 Shelly" -> {name, wert, von}
  const i = label.indexOf(" (" + id + ")");
  const kopf = i < 0 ? label : label.slice(0, i), von = i < 0 ? "" : label.slice(i + id.length + 3).replace(/^\s*\u00b7\s*/, "");
  const j = kopf.lastIndexOf(" \u00b7 ");
  return { name: j < 0 ? kopf : kopf.slice(0, j), wert: j < 0 ? "" : kopf.slice(j + 3), von };
}
export function lesbar(v) {   // "22:00-06:00, 13:00-15:00"? Alles andere (und ein ganzer Tag) bleibt Text, damit nichts verloren geht
  const T = String(v || "").split(",").map((t) => t.trim()).filter(Boolean);
  return T.every((t) => /^\d\d?:\d\d\s*[-\u2013]\s*\d\d?:\d\d$/.test(t) && !/^0?0:00\s*[-\u2013]\s*(24|00):00$/.test(t));
}
export function feldName(t) {   // "Groesse des Hausakkus, nutzbar (0,5 bis 500 kWh)" -> {name, zusatz, frei, pflicht, min, max, einheit}
  for (const [a, b] of [...ANDERS, ...STUFEN]) t = t.replace(a, b);
  const aus = { frei: /\((optional|freiwillig)\)/.test(t), pflicht: /\(Pflicht\)/.test(t) };
  let n = t.replace(/\s*\((optional|freiwillig|Pflicht)\)/g, "").replace(/\s*\(Uhrzeit[^)]*\)/, "").replace(/^(Nur zu diesen Zeiten), .*$/, "$1").replace(/ gilt von bis \(z\. B\. [^)]*\)/, " gilt");
  const m = /\s*\((-?[\d.,]+) bis (-?[\d.,]+)\s*([^)]*)\)/.exec(n), e = m ? null : /\s*\((k?Wh|k?W|EUR|\u00b0C|K|Minuten|Tage|Liter|ct\/kWh|%|h|Uhr)\)$/.exec(n);
  if (m) { aus.min = zahl(m[1]); aus.max = zahl(m[2]); aus.einheit = m[3]; aus.bereich = m[1] + " bis " + m[2]; n = n.replace(m[0], ""); }
  if (e) { aus.einheit = e[1]; n = n.replace(e[0], ""); }
  n = n.replace(/ \(bis 1000\)/, "");
  const [name, zusatz] = teilen(n);
  return Object.assign(aus, { name, zusatz });
}
export function jaKnopf(t) {   // "Ja, jetzt pruefen (das Geraet schaltet dabei kurz)" -> ["Jetzt pruefen", "Das Geraet schaltet dabei kurz"]; ein langer Satz bleibt stehen
  const m = /^Ja, (.+?)(?: \((.+)\)| \u2013 (.+))?$/.exec(t);
  if (!m) return null;
  const gross = (x) => (x ? x[0].toUpperCase() + x.slice(1) : "");
  return m[1].length > 24 ? ["Ja", gross(m[1])] : [gross(m[1]), gross(m[2] || m[3])];
}
// UHRZEIT_TIPPEN_V1: ein halb ausgefuelltes Uhrzeitfeld hat einen leeren Wert und saehe aus wie nichts eingetragen; ausser: eine Zeile, die nicht zaehlt
const UHR_HALB = "Hier fehlt noch ein Teil der Uhrzeit.";
const uhrHalb = (ort, ausser) => !!ort && [...ort.querySelectorAll('input[type="time"]')].some((i) => i.validity.badInput && !(ausser && ausser.contains(i)));
export function zahl(t) {   // "1.234,5" | "0,8" | "0.8" -> Zahl | NaN
  const s = String(t).trim().replace(/\s/g, "");
  if (!/^-?[\d.,]+$/.test(s)) return NaN;
  if (s.includes(",")) return Number(s.replace(/\./g, "").replace(",", "."));
  if (/^-?\d{1,3}(\.\d{3})+$/.test(s) && !/^-?0\./.test(s)) return Number(s.replace(/\./g, ""));   // 4.500 ist viertausendfuenfhundert
  return Number(s);
}
const wieder = (o) => ({ schluessel: o.schluessel, name: o.name, geraet: o.geraet, art: o.ruf, pfad: o.pfad, teil: o.teil, leiste: o.leiste, gelernt: o.gelernt, haus: o.haus, platz: o.platz, davor: o.davor, warAn: o.warAn, erst: o.erst, rueck: o.rueck, frisch: o.frisch });   // derselbe Weg noch einmal von vorn
export function vorgabe(f) {
  const v = "default" in f ? f.default : (f.description || {}).suggested_value;
  return v === null || v === undefined ? "" : v;
}
const einfach = (t) => ohneBild(t).replace(/\s*\([^)]*\)/g, "").trim();
export function verteilen(text, felder) {   // "- **Antwort**: Erklaerung" an die Antwort, "- Feld (Einheit): ohne Angabe ..." ans Feld -> der uebrige Text
  const O = {}, N = {}, rest = [];
  let pruefen = false;
  for (const f of felder || []) {
    N[einfach(teilen(f.titel || "")[0])] = N[einfach(f.titel || "")] = N[einfach(wege(f.titel || ""))] = f;   // der Text ging schon durch wege()
    if (f.selector && f.selector.select) for (const o of opt(f)) (O[einfach(o.label)] = O[einfach(o.label)] || []).push([f, o.value]);
  }
  for (const z of String(text || "").split("\n")) {
    if (/^\s*\*\*Bitte pr\u00fcfen:\*\*/.test(z)) { pruefen = true; continue; }
    if (!z.trim()) pruefen = false;
    const c = /^\s*[-*]\s+([^*].*?): (.+)$/.exec(z);
    const a = /^\s*[-*]\s+\*\*(.+?)\*\*:?\s*(.+)$/.exec(z), b = /^\s*[-*]\s+([^*].*?):\s+((?:ohne Angabe|bisher|heute).+)$/.exec(z);
    if (a && N[einfach(a[1])]) { const f = N[einfach(a[1])]; f.hilfe = f.hilfe || a[2]; continue; }
    if (pruefen && c) {   // FELD_MIT_DOPPELPUNKT_V1 (31.12.2026): "Netz: Leistung jetzt: ..." -- der Feldname darf selbst einen Doppelpunkt haben, der laengste passende gilt
      const t = z.replace(/^\s*[-*]\s+/, ""), I = [...t.matchAll(/: /g)].map((m) => m.index).filter((i) => N[einfach(t.slice(0, i))]), i = I[I.length - 1];
      if (i) { const f = N[einfach(t.slice(0, i))]; f.weich = (f.weich ? f.weich + " " : "") + t.slice(i + 2); continue; }
    }
    if (a && O[einfach(a[1])]) { for (const [f, w] of O[einfach(a[1])]) (f.erklaert = f.erklaert || {})[w] = a[2]; continue; }
    if (b && N[einfach(b[1])]) { const f = N[einfach(b[1])]; f.hilfe = f.hilfe || b[2][0].toUpperCase() + b[2].slice(1) + (/[.!?]$/.test(b[2]) ? "" : "."); continue; }
    rest.push(z);
  }
  return rest.join("\n").split(/\n\s*\n/).filter((x) => !/^(Noch ohne Angabe:|Als Zahl eintragen:|\u201e\(Pflicht\)\u201c muss gef\u00fcllt sein.*)\s*$/.test(x.trim())).join("\n\n");
}
const schrittVon = (r) => r.schritt + (r.fuer ? "#" + encodeURIComponent(r.fuer) : "");   // derselbe Schritt fuer ein anderes Ding (eine andere eigene Kachel) ist eine andere Frage
const blatt = (r) => schrittVon(r) + "|" + (r.felder || []).map((f) => f.name).join("|");   // eine Seite: derselbe Schritt kann mehrere haben (Dein Haus)
const LEISTUNG = /^Leistung( aller zusammen| Stufe 1)? \(W\)$/;
const leer = (v) => v === "" || v === null || v === undefined || (Array.isArray(v) && !v.length);
// FELD_LEER_V1 (26.12.2026, Nutzer: "ich kann nur eine andere nehmen, aber nicht das Feld leer bekommen"): ein freiwilliges Feld laesst sich sichtbar wieder leeren. Mit "default" gilt leer als die Vorgabe
// (so rechnet Home Assistant), dort hat die Frage immer eine Antwort. Eine Auswahl aus Karten ist meist eine Frage, die beantwortet sein muss; wo sie leer bleiben darf, sagt es der Server (leerbar)
const leerbar = (f) => !f.required && !("default" in f) && !f.pflicht && !/\(Pflicht\)/.test(f.titel || "");
const uhrWeg = (i) => {   // nicht jede Uhr am Handy hat einen Knopf zum Loeschen
  const w = knopf("link", () => { i.value = ""; i.dispatchEvent(new Event("input", { bubbles: true })); i.focus({ preventScroll: true }); }, "Entfernen"), da = () => { w.hidden = !i.value; };
  i.addEventListener("input", da); da(); return w;
};
const opt = (f) => ((f.selector.select || {}).options || []).map((o) => (typeof o === "string" ? { value: o, label: o } : o));
const quelle = (f, w) => { const x = opt(f).find((y) => y.value === w); return x && String(x.label).split(": ")[0]; };   // der Name einer Solar-Prognose ohne ihre Tageswerte
const gleich = (a, b) => JSON.stringify(a) === JSON.stringify(b);

// Text mit **fett**, Listen und Tabellen -> Knoten (nie HTML aus der Fremde)
export function absaetze(t) {
  const F = document.createDocumentFragment();
  const link = (w, u) => { const a = el("a", "", w); a.href = u; a.target = "_blank"; a.rel = "noopener noreferrer"; return a; };   // AUTO_EVCC_V1: nur https, alles andere bleibt Text
  const worte = (x) => x.split(/(\[[^\]]+\]\([^)]*\))/).filter((t) => t).map((t) => { const m = /^\[([^\]]+)\]\(([^)]*)\)$/.exec(t); return !m ? t.replace(/`/g, "") : /^https:\/\/[^\s"'<>]+$/.test(m[2]) ? link(m[1], m[2]) : m[1]; });
  const zeile = (e, s) => { s.split(/\*\*(.+?)\*\*/).forEach((x, i) => { if (x) e.append(...(i % 2 ? [el("b", "", x)] : worte(x))); }); return e; };
  for (const block of String(t || "").split(/\n\s*\n/)) {
    let liste = null, tab = null, p = null;
    const warn = /^\s*<ha-alert[^>]*>([\s\S]*?)<\/ha-alert>\s*$/.exec(block);
    if (warn) { F.append(zeile(el("div", "weich"), warn[1])); continue; }
    const img = /^\s*<img src="(data:image\/svg\+xml;base64,[A-Za-z0-9+/=]+)" alt="([^"]*)"/.exec(block);   // das Haus als Bild: als <img>, darin laeuft kein Skript
    if (img) { const b = el("img", "bild"); b.src = img[1]; b.alt = img[2]; F.append(b); continue; }
    const Z = block.split("\n"), strich = (z) => /^[\s|:-]+$/.test(z || "") && /\|/.test(z);
    for (let i = 0; i < Z.length; i++) {
      const z = Z[i];
      if (!z.trim() || (/^\s*\|/.test(z) && strich(Z[i + 1]))) continue;   // die Kopfzeile einer Tabelle sagt hier nichts
      if (/^\s*\|/.test(z)) {
        if (/^[\s|:-]+$/.test(z)) continue;
        if (!tab) F.append(tab = el("div", "tab"));
        const d = el("div", "tabz"), c = z.trim().replace(/^\||\|$/g, "").split("|").map((x) => x.trim());
        if (!c.some((x) => x)) continue;
        for (const x of c) d.append(zeile(el("span"), x));
        tab.append(d); liste = p = null;
      } else if (/^\s*[-*\u2022]\s+/.test(z)) {
        if (!liste) F.append(liste = el("ul"));
        liste.append(zeile(el("li"), z.replace(/^\s*[-*\u2022]\s+/, ""))); tab = p = null;
      } else {
        if (p) p.append(el("br")); else F.append(p = el("p"));
        zeile(p, z.replace(/^#+\s*/, "")); liste = tab = null;
      }
    }
  }
  return F;
}

// ---------------------------------------------------------------- Aussehen
// RAND_V1 (26.12.2026, Nutzer: am Handy immer ein Stueck scrollbar, der Kopf rutscht unter die Statusleiste): neuere Home Assistant legen selbst einen Rand fuer Status- und Gestenleiste um die Seite ([rand]), dann ist sie um ihn niedriger; aeltere nicht, dann haelt sie ihn selbst ein (--io, --iu)
const STIL = `
:host{display:block;height:100vh;height:100dvh;--io:var(--safe-area-inset-top,0px);--iu:var(--safe-area-inset-bottom,env(safe-area-inset-bottom,0px));--gru:#2e7d32;--ora:#c84a00;--pri:var(--primary-color,#03a9f4);--ink:var(--primary-text-color,#1b2226);--mut:var(--secondary-text-color,#55636b);--card:var(--card-background-color,#fff);
--bg:var(--primary-background-color,#eef1f3);--line:var(--divider-color,#d9dfe3);--on:var(--text-primary-color,#fff);--rot:var(--error-color,#c62828);
--soft:color-mix(in srgb,var(--pri) 12%,var(--card));--vor:color-mix(in srgb,var(--pri) 68%,#000);--ptx:color-mix(in srgb,var(--pri) 56%,var(--ink));--okt:color-mix(in srgb,var(--success-color,#2e7d32) 60%,var(--ink));--okb:color-mix(in srgb,var(--success-color,#2e7d32) 14%,var(--card));
--wat:color-mix(in srgb,var(--warning-color,#ef6c00) 65%,var(--ink));--wab:color-mix(in srgb,var(--warning-color,#ef6c00) 14%,var(--card))}
:host([rand]){--io:0px;--iu:0px;height:calc(100vh - var(--safe-area-inset-top,0px) - var(--safe-area-inset-bottom,0px));height:calc(100dvh - var(--safe-area-inset-top,0px) - var(--safe-area-inset-bottom,0px))}
*{box-sizing:border-box;min-width:0}
.alles{height:100%;min-height:0;display:flex;flex-direction:column;background:var(--bg);color:var(--ink);font:16px/1.5 var(--ha-font-family-body,Roboto,system-ui,sans-serif)}
.oben{display:flex;align-items:center;gap:4px;box-sizing:content-box;height:56px;padding:var(--io) 8px 0;background:var(--app-header-background-color,var(--pri));color:var(--app-header-text-color,#fff);flex:none}
.oben h1{font-size:20px;font-weight:400;margin:0;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
button{font:inherit;color:inherit;border:0;background:none;cursor:pointer;text-align:left}
button:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid var(--pri);outline-offset:2px}
.rund{width:48px;height:48px;border-radius:50%;display:grid;place-items:center;flex:none}.rund svg{width:24px;height:24px;fill:currentColor}
.teile{flex:1;min-height:0;display:grid;grid-template-columns:330px minmax(0,1fr)}
nav{overflow:auto;padding:12px;background:var(--card);border-right:1px solid var(--line)}
nav h2{font-size:14px;font-weight:500;color:var(--mut);margin:18px 10px 4px}nav h2:first-child{margin-top:6px}
nav button{width:100%;display:flex;align-items:center;gap:12px;padding:9px 10px;min-height:52px;border-radius:12px}
@media(hover:hover){nav button:not(.vor):hover{background:var(--bg)}}nav button.da{background:var(--soft)}
nav .bild1,nav .winkel{display:grid;flex:none}nav svg{width:24px;height:24px;fill:currentColor}nav .bild1{width:40px;height:40px;border-radius:50%;place-items:center;background:var(--soft);color:var(--ptx)}nav .winkel{color:var(--mut)}nav .ber{min-height:68px}nav .zur{color:var(--ptx);font-weight:500}nav .zur svg{width:20px;height:20px}nav h2.gr{font-size:20px;color:var(--ink);margin:6px 10px 10px}nav:focus{outline:none}nav hr{border:0;border-top:1px solid var(--line);margin:12px 10px}
nav b,nav small{display:block;line-height:1.3}nav b{font-weight:500;overflow-wrap:anywhere}nav small{color:var(--mut);font-size:13px}.txt{flex:1}
.m{font-size:13px;font-weight:500;padding:3px 9px;border-radius:99px;white-space:nowrap;flex:none;color:var(--ptx);background:var(--soft)}
.m.ok{color:var(--okt);background:var(--okb)}.m.leer{color:var(--mut);background:var(--bg)}.m.w{color:var(--wat);background:var(--wab)}
main{display:flex;flex-direction:column;min-height:0;overflow:hidden}
.kopf{padding:10px 28px;background:var(--card);border-bottom:1px solid var(--line);flex:none}
.kopf>div{display:flex;align-items:center;gap:8px;min-height:44px}.kopf strong{font-size:18px;font-weight:500;flex:1}
[hidden]{display:none!important}
ol{list-style:none;display:flex;gap:6px;margin:4px 0 0;padding:0}ol li{flex:1 1 auto}
ol button,ol span{display:block;width:100%;font-size:14px;color:var(--mut);padding:8px 0 2px;border-top:5px solid var(--line);min-height:44px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
ol button.war,ol span.war{border-color:var(--pri);color:var(--ink)}ol button.da,ol span.da{border-color:var(--pri);color:var(--ptx);font-weight:700}ol button:disabled{cursor:default}
ol.mit span{min-height:0}ol.mit span.da{border-image:linear-gradient(to right,var(--pri) var(--teil),var(--line) var(--teil)) 1}.wo{font-size:14px;color:var(--mut);padding:4px 0 6px}
ol.klein{margin:0;gap:10px}ol.klein li{flex:0 1 auto}ol.klein button{border:0;font-size:13px;padding:0}nav .vor{justify-content:center}
.blatt{flex:1;overflow:auto;padding:26px 28px}.blatt>div{max-width:660px;margin:auto}
h3{font-size:26px;font-weight:500;line-height:1.2;margin:0 0 8px;text-wrap:balance}h3:focus{outline:none}h3 .link{font-size:16px;margin-left:4px}.namefeld input{font-size:22px;font-weight:500}
.ein,.ein p{color:var(--mut)}p{margin:0 0 12px}.ein{margin-bottom:18px}.ein b{color:var(--ink);font-weight:500}.ein a,.weich a,.gut a,.nein a,.hilfe a{color:var(--ptx);text-decoration:underline;text-underline-offset:2px;overflow-wrap:anywhere}ul{margin:0 0 12px;padding-left:20px}
.k{display:block;width:100%;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin-bottom:10px}
button.k{display:flex;gap:14px;align-items:flex-start;min-height:52px}button.k:hover{border-color:var(--pri)}button.k.an{border:2px solid var(--pri);padding:13px 15px;background:var(--soft)}
.r{width:22px;height:22px;border-radius:50%;border:2px solid var(--mut);flex:none;margin-top:1px}.an .r{border:7px solid var(--pri)}
.r.eck{border-radius:6px}.an .r.eck{border:2px solid var(--pri);background:var(--pri);position:relative}.an .r.eck::after{content:"";position:absolute;left:5px;top:1px;width:5px;height:10px;border:solid var(--on);border-width:0 3px 3px 0;transform:rotate(45deg)}
.k b{font-weight:500;display:block;overflow-wrap:anywhere}.k small{color:var(--mut);font-size:14px;display:block;line-height:1.4;overflow-wrap:anywhere}
.f{margin:0 0 22px}.f>.fn{font-weight:500;margin-bottom:8px;display:block;overflow-wrap:anywhere}.f>.fn small:not(.m),.hilfe{color:var(--mut);font-size:14px;font-weight:400;display:block;line-height:1.4}.hilfe{margin-top:6px}.hilfe .link{margin:-12px 0}
.z{display:flex;align-items:center;gap:12px;flex-wrap:wrap}.z .txt{flex:1 1 170px}.wert{font-weight:500;font-size:18px;overflow-wrap:anywhere}
.rechts{display:flex;align-items:center;gap:6px;margin-left:auto;flex:none;max-width:100%}.sz{display:flex;gap:12px;justify-content:space-between;padding:3px 0}.sz small{flex:1}.sz .wert{font-size:16px;text-align:right}
.link{color:var(--ptx);font-weight:500;min-height:44px;padding:0 8px;border-radius:10px}.link:hover{background:var(--soft)}
input{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--mut);border-radius:12px;min-height:50px;padding:0 14px;width:100%}
:host([dunkel]) input,:host([dunkel]) select{color-scheme:dark}
input[type=time]{font-size:24px;font-weight:500;border:2px solid var(--pri);min-height:56px;max-width:220px}
.zahl{display:flex;align-items:center;gap:10px;max-width:260px}.zahl span{color:var(--mut);white-space:nowrap}.zahl select{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--mut);border-radius:12px;min-height:50px;padding:0 10px;flex:none}
.regel{display:grid;grid-template-columns:1fr 1fr auto;gap:10px;align-items:end;padding:10px 0;border-bottom:1px solid var(--line)}.regel.eine{grid-template-columns:220px;border:0}.regel label{color:var(--mut);font-size:14px}.regel input[type=time]{display:block;max-width:none;padding:0 8px;font-size:21px}
.liste{margin-top:10px;border-top:1px solid var(--line);padding-top:12px}.liste .wahl{max-height:320px;overflow:auto;margin-top:8px}
.liste button{display:flex;width:100%;gap:12px;align-items:center;min-height:48px;padding:6px 10px;border-radius:10px}.liste button:hover{background:var(--soft)}.liste button.an{background:var(--soft)}
.vl{text-align:left;border-radius:10px;min-height:44px}.vl:hover{background:var(--soft)}.z+.z .vl{margin-top:8px}.vl .vlt{color:var(--ptx);font-weight:500}.pb{margin:10px 0 14px}.pb svg{display:block;width:100%;height:84px;margin:6px 0 2px}.pb .fl{fill:var(--soft)}.pb .li{fill:none;stroke:var(--pri);stroke-width:2;vector-effect:non-scaling-stroke}.pb .tg,.pb .je{stroke:var(--line);stroke-width:1;vector-effect:non-scaling-stroke}.pb .je{stroke:var(--ink);stroke-dasharray:3 3}.pbf{display:flex;justify-content:space-between;color:var(--mut);font-size:12px}
.liste .w{color:var(--mut);max-width:40%;text-align:right;overflow-wrap:anywhere}
.f.rot .k,.f.rot input{border-color:var(--rot)}.rott{color:var(--rot);font-size:14px;margin-top:6px}
.nein{background:color-mix(in srgb,var(--rot) 10%,var(--card));border:1px solid var(--rot);border-radius:14px;padding:12px 16px;margin-bottom:18px}.nein p:last-child{margin:0}.nein,.gut,.ein,.hilfe{overflow-wrap:anywhere}
.gut{background:var(--okb);border-radius:14px;padding:12px 16px;margin-bottom:18px;color:var(--okt)}.gut p{margin:0}
.fuss:empty{display:none}.fuss{display:flex;gap:12px;padding:12px 28px calc(12px + var(--iu));background:var(--card);border-top:1px solid var(--line);flex:none}
.fuss button{min-height:50px;border-radius:99px;padding:0 24px;font-weight:500;text-align:center;border:1px solid var(--mut)}
.vor{background:var(--vor);color:var(--on);border-radius:99px;padding:0 24px;min-height:48px;font-weight:500;text-align:center;margin-top:12px}.fuss .vor{margin-top:0;border-color:var(--vor);margin-left:auto;min-width:150px}.fuss button:disabled{opacity:.45;cursor:default}
.tab{margin-bottom:14px}.tabz{display:flex;gap:12px;padding:10px 0;border-bottom:1px solid var(--line)}.tabz span:last-child{flex:1}
details{margin-bottom:22px}.k details{margin:6px 0 0}.k details .k{background:var(--bg)}.k .f:last-child{margin-bottom:4px}summary{cursor:pointer;min-height:44px;display:flex;align-items:center;color:var(--ptx);font-weight:500}summary::before{content:"+";width:24px;flex:none;font-size:20px}details[open] summary::before{content:"\\2013"}
.nacht .bild{filter:invert(.88) hue-rotate(180deg)}.bild{display:block;width:100%;max-width:440px;margin:0 auto 18px;border-radius:14px}
.kurz{display:grid;grid-template-columns:auto 1fr;gap:8px 16px;margin:0 0 12px}.kurz dt{color:var(--secondary-text-color);font-size:15px}.kurz dd{margin:0;font-weight:500}
.karte{position:relative;width:100%;max-width:420px;aspect-ratio:1;border-radius:12px;overflow:hidden;background:var(--divider-color,#e0e0e0);user-select:none;margin:8px 0}.karte.auf{touch-action:none;cursor:grab;outline:3px solid var(--pri)}.dreher{margin-top:8px;font-weight:500;color:var(--ptx)}
.kacheln{position:absolute;inset:0}.kacheln img{position:absolute;width:256px;height:256px;pointer-events:none}
.wind{position:absolute;width:26px;height:26px;border-radius:50%;background:#fff;color:#333;font-size:14px;line-height:26px;text-align:center;pointer-events:none}.wind.n{top:6px;left:calc(50% - 13px)}.wind.s{bottom:6px;left:calc(50% - 13px)}.wind.w{left:6px;top:calc(50% - 13px)}.wind.o{right:6px;top:calc(50% - 13px)}
.pfeil{position:absolute;left:50%;top:50%;width:0;height:0;pointer-events:none}.pfeil::before{content:"";position:absolute;left:-4px;bottom:0;width:8px;height:88px;background:#d84315;border-radius:4px;box-shadow:0 0 0 2px #fff}.pfeil::after{content:"";position:absolute;left:-7px;top:-7px;width:14px;height:14px;border-radius:50%;background:#d84315;box-shadow:0 0 0 2px #fff}
.griff{position:absolute;left:-28px;top:-132px;width:56px;height:56px;display:grid;place-items:center;border-radius:50%;z-index:1}.karte.auf .griff{pointer-events:auto;cursor:grab}.griff::before{content:"";border:18px solid transparent;border-top:0;border-bottom:32px solid #d84315;filter:drop-shadow(0 0 2px #fff) drop-shadow(0 0 1px #fff)}.griff:focus-visible{outline:3px solid var(--primary-color)}.pfeil.offen{opacity:.55}
.ortk[hidden]{display:none}.punkt{position:absolute;left:50%;top:50%;width:20px;height:20px;margin:-10px 0 0 -10px;border-radius:50%;background:#d84315;box-shadow:0 0 0 3px #fff,0 1px 6px 3px rgba(0,0,0,.4);pointer-events:none}
.kfrage{display:flex;align-items:center;gap:0 8px;flex-wrap:wrap}.kfrage[hidden]{display:none}.kfrage .link{padding-left:0}
.unter{display:flex;justify-content:space-between;gap:12px;align-items:baseline;flex-wrap:wrap}.grad{font-weight:600}.quelle{color:var(--secondary-text-color);font-size:12px}
.weich{background:var(--wab);border-radius:12px;padding:10px 14px;margin-top:8px;font-size:15px}.vorb{margin:0 0 18px}.vorb p:last-child{margin:0}.weich:empty,.rott:empty{display:none}
.m.i{display:inline-flex;gap:5px;align-items:center}.m.neu{color:var(--ptx);background:var(--soft)}.m.fest{color:var(--mut);background:none;padding-right:0}.m.sw>span:first-child{width:20px;height:12px;border-radius:12px;background:var(--mut);position:relative;flex:none}.m.sw>span:first-child::after{content:"";position:absolute;left:2px;top:2px;width:8px;height:8px;border-radius:50%;background:var(--card)}.m.ok.sw>span:first-child{background:var(--gru)}.m.ok.sw>span:first-child::after{left:10px}
.weg{display:flex;gap:0;margin:6px 0 4px}.weg li{flex:1 1 0;text-align:center;position:relative;font-size:13px;color:var(--mut);line-height:1.3}.weg i{display:grid;place-items:center;width:26px;height:26px;border-radius:50%;margin:0 auto 3px;background:var(--bg);border:2px solid var(--line);font-style:normal;font-size:14px;font-weight:600;position:relative;z-index:1}
.weg li+li::before{content:"";position:absolute;top:12px;right:50%;width:100%;height:3px;background:var(--line)}.weg li.ok+li::before{background:var(--gru)}
.weg .ok i,.sch.ok i{background:var(--gru);border-color:var(--gru);color:#fff}.weg .wa i,.sch.wa i{background:var(--ora);border-color:var(--ora);color:#fff}.weg .wa{color:var(--wat);font-weight:600}.weg .da i{background:var(--vor);border-color:var(--vor);color:var(--on)}.weg .da{color:var(--ink);font-weight:600}
.sch{display:flex;gap:12px;padding:10px 0;border-top:1px solid var(--line);align-items:flex-start}.sch:first-child{border:0}.sch>div{flex:1}.sch i{font-style:normal;width:24px;height:24px;border-radius:50%;display:grid;place-items:center;flex:none;font-size:14px;font-weight:600;background:var(--bg);border:2px solid var(--line)}.sch.da i{border-color:var(--vor);border-right-color:transparent;background:none;animation:d 1s linear infinite}.ohne .sch i{display:none}
.k .sch small{display:block}.ae{padding:10px 0;border-top:1px solid var(--line)}.ae:first-child{border:0;padding-top:0}.ae:last-child{padding-bottom:0}.stand .ae{padding:6px 0;border:0}.an2{color:var(--mut)}.an2,.nn{overflow-wrap:anywhere}
.gr{height:8px;border-radius:8px;background:var(--line);overflow:hidden;margin:6px 10px 4px}.gr span{display:block;height:100%;background:var(--gru)}.grt{margin:0 10px 10px;font-size:14px;color:var(--mut)}
.stand{border-radius:16px;padding:14px 16px;margin:0 0 12px;background:var(--wab)}.stand.neu{background:var(--soft)}.stand.ok{background:var(--okb)}.stand>b{font-size:17px;font-weight:500;display:block;line-height:1.3}.stand p{margin:4px 0 0}.stand .vor{width:100%;margin-top:12px}.stand .link{padding-left:0;margin-right:16px}nav .stand button{width:auto;min-height:44px;padding:0 8px 0 0;border-radius:10px}nav .stand button.vor{width:100%;justify-content:center;padding:0 16px;min-height:48px;border-radius:99px;margin-top:12px}
nav h2.gr0{font-size:20px;color:var(--ink);margin:14px 10px 4px}.tz{width:100%;display:flex;align-items:center;gap:10px;padding:9px 10px;min-height:56px;border-radius:12px}.tz b{font-weight:500;display:block;line-height:1.3;overflow-wrap:anywhere;hyphens:auto}.tz small{display:block;color:var(--mut);font-size:14px;line-height:1.35;overflow-wrap:anywhere}.was{padding:0 10px 8px;font-size:14px;line-height:1.4;overflow-wrap:anywhere}.link.weit{display:block;padding:0 10px 10px}nav .tz small{font-size:13px}.winkel{display:grid;flex:none;color:var(--mut)}.winkel svg{width:22px;height:22px;fill:currentColor}
.gz{width:40px;height:40px;flex:none;border-radius:11px;display:grid;place-items:center;--gf:#55636b;color:var(--gf);background:color-mix(in srgb,var(--gf) 13%,var(--card));border:1px solid color-mix(in srgb,var(--gf) 45%,var(--card))}nav .gz svg{fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}:host([dunkel]) .gz{color:color-mix(in srgb,var(--gf) 60%,#fff)}
.gm{display:flex;flex-direction:column;align-items:flex-end;gap:4px;flex:none}.gm.quer{flex-direction:row;align-items:center;gap:8px}.m.nur span{margin:0}.vor-lesen{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.runter{transform:rotate(90deg)}.hoch{transform:rotate(-90deg)}.gl{margin:0 0 8px 29px;border-left:2px solid color-mix(in srgb,var(--gf) 45%,var(--card));padding-left:14px}nav .tz.gk{min-height:64px}nav button.gk[data-gruppe] small{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.liste1{padding:4px 6px}.liste1 .tz+.tz{border-top:1px solid var(--line);border-radius:0}@media(hover:hover){button.tz:hover{background:var(--bg)}}.klein{font-size:14px;min-height:0;padding:4px 0}.satz1{margin:0 0 14px;color:var(--mut)}.satz1 .m{margin-right:6px}.leg{display:flex;gap:10px;align-items:center;padding:5px 0;color:var(--mut)}h4{font-size:15px;font-weight:500;color:var(--mut);margin:20px 0 8px}
.schalt{width:52px;height:44px;flex:none;display:grid;place-items:center;border-radius:12px}.schalt i{width:44px;height:24px;border-radius:24px;background:var(--mut);position:relative;transition:background .15s}.schalt i::after{content:"";position:absolute;left:3px;top:3px;width:18px;height:18px;border-radius:50%;background:var(--card);transition:left .15s}.schalt[aria-checked=true] i{background:var(--gru)}.schalt[aria-checked=true] i::after{left:23px}.schalt:disabled{opacity:.5}
.lade{height:8px;border-radius:4px;background:var(--line);overflow:hidden;margin:10px 0 12px}.lade i{display:block;height:100%;width:3%;border-radius:4px;background:var(--pri);transition:width .3s linear}
.balken{display:flex;gap:5px;padding:4px 0 6px}.balken i{flex:1;height:5px;border-radius:3px;background:var(--line)}.balken i.an{background:var(--pri)}
.fn .frei{display:inline;margin-left:8px;font-weight:400}.fn .m{margin-left:8px;vertical-align:2px}.dreh{width:26px;height:26px;border-radius:50%;border:3px solid var(--line);border-top-color:var(--pri);animation:d 1s linear infinite;margin:8px 0 18px}@keyframes d{to{transform:rotate(1turn)}}@media(prefers-reduced-motion:reduce){.dreh{animation-duration:4s}}
@media(max-width:760px){.teile{grid-template-columns:minmax(0,1fr)}.teile.auf nav{display:none}.teile:not(.auf) main{display:none}nav{border:0}.kopf{padding:4px 16px 8px}.blatt{padding:20px 16px}.fuss{padding:10px 16px calc(10px + var(--iu))}
.fuss button{flex:1;padding:0 12px}.fuss .vor{min-width:0;margin:0}h3{font-size:23px}ol button,ol span{font-size:13px}}
/* PC_SCHRIFT_V1 (26.12.2026): am PC mit Maus die in Home Assistant uebliche Groesse; Handy und Tablet (Finger) bleiben gross */
@media(min-width:761px) and (pointer:fine){.alles{font-size:14px;line-height:1.45}.oben{height:48px}.oben h1{font-size:18px}.rund{width:40px;height:40px}
.teile{grid-template-columns:340px minmax(0,1fr)}nav{padding:8px}nav .tz.gk{min-height:52px}.gz{width:34px;height:34px}nav .gz svg{width:20px;height:20px}.gl{margin-left:25px;padding-left:12px}nav h2{font-size:12px;margin:12px 8px 2px}nav h2.gr,nav h2.gr0{font-size:16px;margin:8px 8px 4px}nav button{min-height:38px;padding:5px 8px;gap:10px;border-radius:10px}nav small,nav .tz small{font-size:12px}nav .ber{min-height:48px}nav hr{margin:8px}nav .bild1{width:32px;height:32px}
nav .stand button{min-height:34px}nav .stand button.vor{min-height:36px;margin-top:8px}.m{font-size:12px;padding:1px 8px}.tz{min-height:40px;padding:6px 8px}.tz small,.k small,.f>.fn small:not(.m),.hilfe,.rott,.grt,.wo,.klein,.regel label{font-size:12.5px}.winkel svg{width:18px;height:18px}
.kopf{padding:4px 24px}.kopf>div{min-height:36px}.kopf>div.balken{min-height:0;padding:4px 0 2px}.kopf strong{font-size:16px}.wo{padding:2px 0 4px}.weg{margin:2px 0 6px}.weg li{font-size:12px;line-height:1.2}.weg i{width:22px;height:22px;font-size:12px;margin-bottom:2px}.weg li+li::before{top:10px;height:2px}ol button,ol span{font-size:12.5px;min-height:34px;padding-top:5px;border-top-width:4px}
.blatt{padding:18px 24px}h3{font-size:20px;margin-bottom:6px}h3 .link{font-size:14px}h4{font-size:13px;margin:14px 0 6px}.namefeld input{font-size:18px}p{margin-bottom:8px}.ein{margin-bottom:14px}.k{padding:10px 14px;margin-bottom:8px;border-radius:12px}button.k{min-height:42px;gap:12px}button.k.an{padding:9px 13px}.r{width:18px;height:18px}.an .r{border-width:6px}.an .r.eck::after{left:4px;top:0;width:4px;height:9px;border-width:0 2px 2px 0}
.f{margin-bottom:16px}.f>.fn{margin-bottom:5px}.wert{font-size:15px}.sz .wert{font-size:14px}.link{min-height:34px}.hilfe .link{margin:-8px 0}input,.zahl select{min-height:40px;border-radius:10px;padding:0 12px}input[type=time]{font-size:18px;min-height:42px;max-width:160px}.regel input[type=time]{font-size:16px}.liste button{min-height:38px}.vl{min-height:34px}summary{min-height:34px}summary::before{width:20px;font-size:17px}
.fuss{padding:8px 24px calc(8px + var(--iu))}.fuss button,.vor{min-height:38px;padding:0 20px}.fuss .vor{min-width:120px}.stand{padding:10px 14px;margin-bottom:8px;border-radius:12px}.stand>b{font-size:14.5px}.nein,.gut{padding:9px 14px;margin-bottom:14px;border-radius:12px}.weich{font-size:13.5px;padding:8px 12px}.kurz{gap:5px 14px}.kurz dt{font-size:13px}.karte{max-width:340px}.sch{padding:7px 0}.sch i{width:20px;height:20px;font-size:12px}.leg{padding:3px 0}.schalt{height:34px}}
`;
// GRUPPEN_V1 (26.12.2026, vom Nutzer am Bild bestaetigt): die Teile des Hauses stehen in aufklappbaren Gruppen, Farben und Sinnbilder wie die Kacheln (anlagenbild.js). Welcher Teil wohin gehoert, sagt teile.py
const GRUPPEN = [["strom", "Strom", "#7a8794", ["M12 3 7 21M12 3l5 18M8.6 15h6.8M9.9 10h4.2M5 7.5h14"]], ["waerme", "Heizung und Warmwasser", "#9469f1", ["M12 3c1 4 5.2 5.2 5.2 10.2a5.2 5.2 0 0 1-10.4 0c0-2 1-3.2 2-4.2 0 2 1 3 2 3 0-3-1-5 1.2-9z"]], ["elektro", "Elektroheizungen", "#95365c", ["M5 6v13M9.5 6v13M14 6v13M18.5 6v13", "M3.5 9h17M3.5 16h17"]],
  ["auto", "Autos und Laden", "#03b5be", ["M4 16v-3l2-5h12l2 5v3z", "M5.2 13h13.6M6.5 16v2.3M17.5 16v2.3"]], ["geraete", "Ger\u00e4te", "#2f6db9", ["M9 3v5M15 3v5", "M6.500 8h11v3.500a5.500 5.500 0 0 1-11 0z", "M12 17v4"]]];
const gruppeVon = (x) => (x.gruppe === "ganz" || GRUPPEN.some((g) => g[0] === x.gruppe) ? x.gruppe : "geraete");   // Unbekanntes verschwindet nie
const GR_GANZ = ["ganz", "F\u00fcrs ganze Haus", "#55636b", ["M4 7h9M17 7h3M4 17h3M11 17h9", "M15 5a2 2 0 1 0 0 4a2 2 0 1 0 0-4zM9 15a2 2 0 1 0 0 4a2 2 0 1 0 0-4z"]], GR_NOCHMAL = ["nochmal", "Einrichtung wiederholen", "#55636b", ["M19 12a7 7 0 1 1-2-4.900", "M17.500 3v4.500H13"]];
const AUF = "energiesteuerung-gruppen";   // welche Gruppen offen sind, nur in diesem Fenster
const strich = (P) => { const S = "http://www.w3.org/2000/svg", v = document.createElementNS(S, "svg"); v.setAttribute("viewBox", "0 0 24 24"); v.setAttribute("aria-hidden", "true"); for (const d of P) { const p = document.createElementNS(S, "path"); p.setAttribute("d", d); v.append(p); } return v; };
const WINKEL = "M8.59,16.58L13.17,12L8.59,7.41L10,6L16,12L10,18L8.59,16.58Z";
const PFEIL = "M20,11V13H8L13.5,18.5L12.08,19.92L4.16,12L12.08,4.08L13.5,5.5L8,11H20Z";
function bild(d) {
  const N = "http://www.w3.org/2000/svg", s = document.createElementNS(N, "svg"), p = document.createElementNS(N, "path");
  s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("aria-hidden", "true"); p.setAttribute("d", d); s.append(p);
  return s;
}

// ---------------------------------------------------------------- die Seite
const DOPPEL_MS = 450;
const FACH = "energiesteuerung-einrichtung";
const TEIL = "energiesteuerung-teil";   // TEIL_BLEIBT_V1: welcher Teil des Hauses gerade offen ist, nur in diesem Fenster
const RUHT = (() => {   // angefangene Wege: "jetzt", wenn die Seite verlassen wird (beim naechsten Oeffnen geht er dort weiter), "spaeter" die, die jemand selbst beiseitegelegt hat
  const aus = { jetzt: null, spaeter: [] }, lies = (h) => (h && h.ort ? { ort: h.ort, merk: new Map(h.merk), um: h.um } : null);   // auch nach dem Schliessen der App noch da; Schluessel stehen nie darin
  try { const h = JSON.parse(localStorage.getItem(FACH)) || {}; aus.jetzt = lies(h.jetzt); aus.spaeter = (h.spaeter || []).map(lies).filter(Boolean); } catch (x) { /* nichts abgelegt */ }
  return aus;
})();
const AUS = (() => { try { return JSON.parse(localStorage.getItem(FACH + "-aus")) || {}; } catch (x) { return {}; } })();   // zum Aendern ausgeschaltet: {Geraet: {name, um}}, bis es wieder an ist
function ausMerken(id, name) { if (name) AUS[id] = { name, um: Date.now() }; else delete AUS[id]; try { localStorage.setItem(FACH + "-aus", JSON.stringify(AUS)); } catch (x) { /* dann nur bis zum Neuladen */ } }
const RUHT_MS = 55 * 60000, LIEGT_MS = 7 * 864e5;
const stufe = () => (history.state && +history.state.einrichtung) || 0;   // EIN_SCHRITT_V1
class Einrichtung extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._u = null;          // Uebersicht
    this._ort = null;        // null (Uebersicht) | {art: "teil", id} | {art: "haus", i, teil} (Messwerte eines Teils) | {art: "gang", ...}
    this._merk = new Map();  // was in einer Seite stand: "<Gang>|<Schritt>" -> {feld: {vor, wert}}
    this._sperre = false;
    this._pop = () => this._browserZurueck();
    this._weg = (e) => { if (this._u) { if (e.type !== "pagehide" && document.visibilityState === "visible" && this._ort) this._lebt(); else this._ablegen(); } };
  }

  set hass(h) {
    this._hass = h;
    this.toggleAttribute("dunkel", !!(h && h.themes && h.themes.darkMode));
    if (!this._gebaut) this._bauen();
    this._jetztWerte();
  }
  get hass() { return this._hass; }
  set narrow(v) { this._schmal = !!v; }
  set route(r) { this._route = r; }
  set panel(p) { this._panel = p; }

  connectedCallback() {
    karteAn = false;
    this.toggleAttribute("rand", !!(this.parentElement && this.parentElement.style.paddingTop));   // RAND_V1: ha-panel-custom setzt seinen Rand, bevor es die Seite einhaengt
    this._pfad = location.pathname; this._soll = stufe(); this._geht = false;
    if (this._ort && this._ort.art !== "gang" && !stufe()) { this._ort = null; if (this._u) { this._leer(); this._uebersicht(); } }   // neu geoeffnet: vorn beginnen
    window.addEventListener("popstate", this._pop);
    window.addEventListener("pagehide", this._weg);
    document.addEventListener("visibilitychange", this._weg);
    if (this._u && this._u.app_fehlt) { this._abgehaengt = false; this._appFragen(); return; }   // APP_HOLEN_V1
    if (this._u && !this._bereitUhr) this._bereiten(false);   // BEREIT_V1
    if (this._abgehaengt) { this._abgehaengt = false; this._holen(); }
    else if (this._u && RUHT.jetzt) this._weitermachen(RUHT.jetzt);   // Home Assistant haengt dieselbe Seite nach einer Pause wieder ein
  }
  disconnectedCallback() {
    window.removeEventListener("popstate", this._pop);
    window.removeEventListener("pagehide", this._weg);
    document.removeEventListener("visibilitychange", this._weg);
    clearTimeout(this._uhr); clearTimeout(this._testUhr); clearTimeout(this._spurUhr); clearTimeout(this._appUhr);
    this._ablegen();
  }
  _ablegen(spaeter) {   // nichts verwerfen: ein Blick auf eine andere Seite oder ein Neuladen kostet keine Eingaben. Schluessel (Tibber) stehen nie darin: roh() gibt sie nicht her.
    const o = this._ort, an = o && o.art === "gang" && o.r && o.r.sitzung && !o.r.ende;
    if (an) this._merken();
    const h = an ? { ort: o, merk: new Map([...this._merk].filter(([k]) => k.startsWith(o.schluessel + "|"))), um: Date.now() } : null;
    if (!spaeter) RUHT.jetzt = h; else if (h) RUHT.spaeter = [h, ...RUHT.spaeter.filter((x) => x.ort.schluessel !== o.schluessel)].slice(0, 12);
    this._fachSchreiben();
  }
  _lebt() { RUHT.jetzt = null; this._fachSchreiben(); }   // der Weg steht wieder auf der Seite: was beim Weggehen abgelegt wurde, darf nie ein zweites Mal aufleben
  _vergessen(schluessel, bis) { for (const k of [...this._merk.keys()]) if (k.startsWith(schluessel + "|") && !(bis || []).includes(k.split("|").slice(schluessel.split("|").length)[0])) this._merk.delete(k); }
  _fachSchreiben() {
    const flach = (h) => h && { ort: Object.assign({}, h.ort, { r: h.ort.r && { sitzung: h.ort.r.sitzung }, von: h.ort.von && h.ort.von.art !== "gang" ? h.ort.von : null }), merk: [...h.merk], um: h.um };
    RUHT.spaeter = RUHT.spaeter.filter((x) => Date.now() - x.um < LIEGT_MS);
    try {
      if (!RUHT.jetzt && !RUHT.spaeter.length) localStorage.removeItem(FACH);
      else localStorage.setItem(FACH, JSON.stringify({ jetzt: flach(RUHT.jetzt), spaeter: RUHT.spaeter.map(flach) }));
    } catch (x) { /* ohne Ablage geht nur das Neuladen verloren */ }
  }
  async _weitermachen(h) {   // -> true, wenn ein angefangener Weg wieder da steht (oder die Seite sagt, warum nicht)
    if (!h) return false;
    if (RUHT.jetzt === h) RUHT.jetzt = null; else RUHT.spaeter = RUHT.spaeter.filter((x) => x !== h);
    if (Date.now() - h.um > LIEGT_MS) { this._fachSchreiben(); return false; }
    const s = h.ort.r && h.ort.r.sitzung, r = s ? await this._sicher(() => this._ruf("lesen", { sitzung: s, heute: true })) : {};
    const gesucht = WAEHLT.map((x) => h.ort.schluessel + "|" + x + "|"), anders = [...h.merk].some(([k, M]) => !gesucht.some((x) => k.startsWith(x)) && Object.values(M || {}).some((m) => m.anders));   // ein gew\u00e4hltes Thema ist keine Eingabe
    for (const [k, v] of h.merk) this._merk.set(k, v);
    this._ort = Object.assign(h.ort, { r: null, beruehrt: h.ort.schluessel !== "uebernehmen" && (h.ort.beruehrt || anders) });   // was hier wieder da steht, ist eingetragen und noch nicht gespeichert
    this._teile.classList.add("auf"); this._uebersicht();   // der Verlauf bleibt, bis die Seite wieder da steht (_knoepfe): was jetzt entsteht, entsteht ohne Tippen
    if (r.sitzung) { this._zeigen(r); return true; }
    if (r.art === "weg" && !r.anders && !h.ort.davor) { this._gang(Object.assign(wieder(h.ort), { gut: h.ort.beruehrt ? "Deine Antworten sind noch eingetragen. Bl\u00e4ttere mit \u201eWeiter\u201c bis dorthin, wo du warst." : "" })); return true; }
    this._nochEinmal(h.ort, r.art === "weg" && r.anders ? r.text : r.art === "stumm" ? r.text + " Deine Antworten sind noch da." : "Beginne noch einmal, deine Antworten sind schon eingetragen.");   // neu gestartet, zu lange her oder inzwischen geaendert: die Antworten sind noch hier
    return true;
  }

  _nochEinmal(o, text) { this._schluss(text, false, "Noch einmal beginnen", () => this._gang(wieder(o)), "Noch einmal von vorn"); }

  _ruf(was, daten) { return this._hass.callWS(Object.assign({ type: K + was }, daten || {}, (this._u || {}).kurz && ["beginnen", "weiter", "zurueck", "lesen"].includes(was) ? { kurz: true } : {})).then((x) => (was === "uebersicht" ? x : umschreiben(entfalten(x)))); }

  _bauen() {
    this._gebaut = true;
    const st = el("style");
    st.textContent = STIL;
    this._nav = el("nav");
    this._nav.setAttribute("aria-label", "\u00dcbersicht"); this._nav.tabIndex = -1;
    this._kopf = el("div", "kopf");
    this._inhalt = el("div");
    this._blatt = el("div", "blatt", this._inhalt);
    this._fuss = el("div", "fuss");
    this._teile = el("div", "teile", this._nav, el("main", "", this._kopf, this._blatt, this._fuss));
    const raus = knopf("rund", () => this._hinaus(), bild(PFEIL));
    this._raus = raus; this._rausName();
    this.shadowRoot.append(st, el("div", "alles", el("div", "oben", raus, this._h1 = el("h1", "", "Einrichtung")), this._teile));
    this._nav.append(el("p", "", "Einen Moment \u2026"));
    this._holen();
  }

  _hinaus() {
    if (this._frage) { this._frage(); return; }
    if (this._ort && this._schmalJetzt()) { this._zurueck(); return; }
    const raus = () => {
      if (this._ausHa() || history.state && history.state.einrichtungVon) { this._geht = false; history.go(-stufe() - 1); return; }   // von dort gekommen: dorthin zurueck, sonst fuehrte die naechste Geste wieder hierher
      history.pushState(null, "", "/" + (this._u && this._u.app_fehlt ? "config/integrations/integration/energiesteuerung" : ((this._panel || {}).config || {}).zurueck || "energiesteuerung"));
      window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
    };
    this._gefragt(raus);
  }
  _ausHa() {   // EIN_WEG_V1: liegt im Verlauf vor dieser Seite eine andere Seite von Home Assistant (Zahnrad)? Dorthin fuehrt dann der Pfeil oben. Der Browser nennt nur Eintraege derselben Adresse
    const N = window.navigation, da = N && N.currentEntry, v = da && N.entries()[da.index - stufe() - 1];
    return !!v && !!v.url && new URL(v.url).pathname !== location.pathname;
  }
  _rausName() { const o = this._ort, s = o && this._schmalJetzt(); this._raus.setAttribute("aria-label", !s ? (this._ausHa() ? "Zur\u00fcck" : "Zur\u00fcck zu Strom + W\u00e4rme") : o.art === "teil" ? "Zur \u00dcbersicht" : "Zur\u00fcck"); }
  _schmalJetzt() { return matchMedia("(max-width:760px)").matches; }

  // der Zurueck-Knopf des Handys blaettert zurueck, statt die Seite zu verlassen
  // EIN_SCHRITT_V1: im Verlauf des Browsers liegt je Schritt ein Eintrag, angelegt beim Tippen. Wer sie erst nach der Geste nachlegt, verliert sie: Chrome und Android ueberspringen
  // Eintraege, die ohne Tippen entstanden sind, und die zweite Geste fuehrte ganz hinaus.
  _tiefe() {   // so viele Gesten sind es bis zur Uebersicht
    const o = this._ort, vorn = (x) => (!x ? 0 : x.art === "teil" ? 1 : x.art === "haus" ? 2 : 0);   // TEILE_V1: ein Teil ist ein Schritt, seine Messwerte sind der naechste
    if (!o || o.art !== "gang") return vorn(o);
    const r = o.r && !o.r.ende ? o.r : null;
    return vorn(o.von) + 1 + (r ? (r.tiefe || 0) + (o.davor ? 1 : 0) + (o.warAn ? 1 : 0) + (this._vomErgebnis(o) ? 1 : 0) : 0) + (this._frage || this._lange ? 1 : 0);
  }
  _spur() {
    if (!this.isConnected || this._geht || location.pathname !== this._pfad) return;
    const n = this._tiefe(), da = stufe();
    if (n > da && (this._wisch || this._sperre && !this._lange)) return;   // ein Eintrag ohne Tippen z\u00e4hlt f\u00fcr die Geste nicht: erst die Antwort abwarten
    this._soll = n;
    for (let k = da + 1; k <= n; k++) history.pushState(Object.assign({}, history.state, { einrichtung: k }), "");
    if (da > n) { this._geht = true; history.go(n - da); }
  }
  _browserZurueck() {
    if (location.pathname !== this._pfad) return;
    if (this._geht) { this._geht = false; this._spur(); return; }   // das waren wir selbst
    if (stufe() >= this._soll || !this._ort) { this._spur(); return; }
    this._soll = stufe();
    if (this._sperre) { this._lange = false; this._wisch = true; return; }   // ZURUECK_WARTET_V1: die App arbeitet noch. Der Schritt zur\u00fcck folgt, sobald die Antwort da ist
    if (this._frage) { this._frage(); this._spur(); return; }
    this._geste = true;
    const fertig = this._zurueck();
    this._geste = false;
    fertig.then(() => this._spur());
  }

  // ZURUECK_WARTET_V1: wer w\u00e4hrend "Einen Moment" zur\u00fcckwischt, landet einen Schritt vor der Antwort. Was schon gespeichert oder gestartet ist, bleibt stehen: das muss man sehen
  async _nachholen() {
    if (this._holt || this._sperre) return;
    this._holt = true;
    while (this._wisch && this._ort && !(this._ort.r && this._ort.r.ende)) {
      const vor = this._tiefe();
      if (vor <= stufe()) break;
      this._geste = true;
      const fertig = this._zurueck();
      this._geste = false;
      await fertig;
      if (this._tiefe() >= vor) break;
    }
    this._wisch = this._holt = false;
    this._spur();
  }

  async _holen() {
    let teil = null;
    try { if (!this._u || this._u.fehler) { if (stufe()) teil = sessionStorage.getItem(TEIL); } } catch (x) { /* dann vorn */ }
    let u = null;
    const fertig = this._bereiten(!this._u);
    try { u = await this._ruf("uebersicht"); } catch (x) { /* unten */ }
    if (u && u.app_fehlt && this.isConnected) { this._appSeite(u.app_fehlt); return; }
    if (u && !u.weg) await fertig;
    if (!this.isConnected) { this._abgehaengt = true; return; }   // ZAHNRAD_ZIEL_V1: schon woanders -- Adresse und angefangener Weg gehoeren der Seite, die jetzt offen ist
    if (u) {
      this._u = u.weg ? { haus: [], geraete: [], mehr: [], fehler: "Die DEWO Energiesteuerung ist gerade nicht geladen." } : u;
    } else {
      this._u = this._u || { haus: [], geraete: [], mehr: [], fehler: "Home Assistant antwortet gerade nicht." };
    }
    this._uebersicht();
    const suchT = location.search || this._ziel || "", such = new URLSearchParams(suchT), rolle = !this._ort && such.get("rolle"), ziel = !this._ort && such.get("teil");   // aus dem Schema: gleich zu diesem Wert
    const j = rolle ? this._u.haus.findIndex((h) => h.werte.some((w) => w.rolle === rolle)) : -1;
    const kachel = !this._ort && (such.get("platz") || such.get("geraet")), bereit = !this._u.neu && !this._u.fehler;   // ZAHNRAD_ZIEL_V1: aus dem Fenster einer Kachel
    const punkt = !this._ort && bereit && (this._u.mehr || []).find((m) => m.id === such.get("punkt"));   // EIGENE_KACHEL_V1: aus dem Fenster einer eigenen Kachel
    if (rolle || ziel || kachel || punkt) history.replaceState(history.state, "", location.pathname);
    this._ziel = this._u.fehler && (rolle || ziel || kachel) ? suchT : null;   // noch keine Antwort: beim naechsten Versuch dorthin
    if ((j >= 0 || (ziel || kachel) && bereit) && RUHT.jetzt) { const h = RUHT.jetzt; RUHT.jetzt = null; RUHT.spaeter = [h, ...RUHT.spaeter.filter((x) => x.ort.schluessel !== h.ort.schluessel)].slice(0, 12); this._fachSchreiben(); this._uebersicht(); }   // was sonst noch angefangen ist, liegt dann oben in der Uebersicht
    if (j >= 0) { this._haus(j); this._wertAendern(j, this._u.haus[j].werte.find((w) => w.rolle === rolle)); return; }
    if (punkt) { this._punktZeile(punkt).tun(); return; }
    if (kachel && bereit && this._zuKachel(such.get("platz"), such.get("geraet"), such.get("voraus"))) return;
    if (ziel && ziel !== "*" && bereit && (ziel[0] === "*" || ziel === "automatiken" || (this._u.teile || []).some((x) => x.id === ziel))) { this._teil(ziel === "automatiken" ? "*autos" : ziel); if (this._ort) return; }   // von "Strom + Waerme": gleich zu allen Automatiken
    if (!this._ort && RUHT.jetzt && await this._weitermachen(RUHT.jetzt)) return;
    if (!this._ort) {   // TEIL_BLEIBT_V1: nach dem Neuladen derselbe Teil des Hauses
      const n = teil && teil[0] === "=" ? this._u.haus.findIndex((h) => "=" + h.platz === teil) : -1;
      if (n >= 0) this._haus(n); else if (teil && !this._u.neu && !this._u.fehler) this._teil(teil); else this._leer();
    }
  }

  // APP_HOLEN_V1 (30.12.2026, Nutzer: "hab aber die App nicht ... das muss am St\u00fcck automatisch klappen"): ohne App keine Frage. Ein Knopf installiert sie, danach geht es von selbst weiter
  _appSeite(A) {
    const vor = this._app || {}, holt = A.art === "holt", i = holt ? APP_SCHRITTE.findIndex((x) => x[0] === A.schritt) : -1, min = Math.floor((A.seit_s || 0) / 60);
    if (this._ort) { this._ende(); this._ort = null; }
    this._app = A; this._u = { haus: [], geraete: [], mehr: [], neu: true, app_fehlt: A };
    clearTimeout(this._appUhr);
    this._appUhr = setTimeout(() => this._appFragen(), holt ? 2000 : 5000);
    A.bild = JSON.stringify([A.art, A.schritt, A.fehler, min]);
    if (vor.bild === A.bild) return;   // nichts Neues: der Knopf unter dem Finger bleibt stehen
    const steht = A.art === "steht", startet = A.art === "startet", ohne = A.art === "ohne", unklar = A.art === "unklar";
    const titel = holt ? "Die App wird installiert" : A.fehler ? "Das hat noch nicht geklappt" : ohne ? "Hier fehlt die App" : unklar || startet ? "Einen Moment" : steht ? "Die App l\u00e4uft noch nicht" : "Zuerst die App";
    const text = holt ? "Du musst nichts tun. Das dauert einige Minuten und geht auch weiter, wenn du die Seite schlie\u00dft." + (min ? " L\u00e4uft seit " + plural(min, "einer Minute", "Minuten") + "." : "")
      : A.fehler ? A.fehler : ohne ? "Ohne sie gibt es keinen Plan, und dieses Home Assistant kann keine Apps installieren. Das geht nur mit Home Assistant OS, zum Beispiel auf einem Home Assistant Green oder einem Raspberry Pi."
      : unklar ? "Home Assistant gibt \u00fcber seine Apps gerade keine Auskunft. Vielleicht startet es noch. Die Seite versucht es von selbst weiter."
      : startet ? "Die App ist gestartet und meldet sich gleich. Die Seite geht dann von selbst weiter."
      : steht ? "Sie ist installiert, aber noch nicht gestartet. Erst mit ihr gibt es einen Plan." : "Sie rechnet den Plan und fehlt hier noch. Home Assistant installiert und startet sie f\u00fcr dich, geladen von github.com. Das dauert einige Minuten.";
    const wort = holt || ohne || unklar || startet ? null : A.fehler ? "Noch einmal versuchen" : steht ? "App starten" : "App installieren";
    const tun = () => { this._appSeite({ art: "holt", schritt: "quelle", seit_s: 0 }); this._appFragen(true); };
    const danach = holt || ohne ? [] : [el("p", "ein", "Danach kommen die Fragen zu deinem Haus. Was du schon eingegeben hast, bleibt.")];
    const karte = el("div", "stand " + (A.fehler || ohne ? "w" : "neu"), el("b", "", titel), el("p", "", text));
    karte.setAttribute("role", "status");
    if (wort) karte.append(knopf("vor", tun, wort));
    const L = holt ? [...APP_SCHRITTE.map((x, k) => [k < i ? "ok" : k === i ? "da" : "", x[1]]), ["", "Fragen zu deinem Haus"]] : null, hand = A.fehler && A.hand ? [el("p", "ein", A.hand)] : [];
    this._teile.classList.remove("auf");
    this._nav.replaceChildren(karte, ...(L ? [this._schritte(L)] : []), ...hand, ...danach);
    this._kopf.replaceChildren(el("div", "", el("strong", "", "Einrichtung")));
    this._inhalt.replaceChildren(this._ueber(titel), ...(holt ? [el("div", "dreh")] : []), el("p", "ein", text), ...danach.map((x) => x.cloneNode(true)));
    this._knoepfe(null, null, wort, tun);
  }
  async _appFragen(holen) {
    clearTimeout(this._appUhr);
    let a = null;
    try { a = await this._ruf("app", holen ? { holen: true } : {}); } catch (x) { /* Home Assistant startet vielleicht neu */ }
    clearTimeout(this._appUhr);
    if (!this.isConnected) return;
    if (a && !a.app_fehlt) { this._app = this._u = null; this._nav.replaceChildren(el("p", "", "Einen Moment \u2026")); this._inhalt.replaceChildren(el("div", "dreh")); this._holen(); return; }
    this._appSeite(a ? a.app_fehlt : this._app || { art: "unklar" });
  }

  // BEREIT_V1: einmal beim \u00d6ffnen alle Sensoren durchsehen, mit Balken; danach bl\u00e4ttert man ohne Warten. Solange die Seite zu sehen ist, sieht sie alle halbe Minute nach, ob noch alles stimmt
  async _bereiten(zeigen) {
    clearInterval(this._bereitUhr);
    this._bereitUhr = setInterval(() => { if (!this.isConnected) { clearInterval(this._bereitUhr); this._bereitUhr = null; } else if (document.visibilityState === "visible") this._ruf("bereit", { neu: true, takt: true }).catch(() => {}); }, BEREIT_MS);
    const bis = Date.now() + 90000;
    let b = null, fuell = null, neu = true;
    try {
      while ((neu || this.isConnected) && Date.now() < bis) {
        b = await this._ruf("bereit", neu ? { neu } : {}); neu = false;
        if (!b || b.fertig !== false || !zeigen) return;
        if (!fuell && Date.now() > bis - 90000 + 400) {
          const bk = el("div", "lade", fuell = el("i"));
          bk.setAttribute("role", "progressbar"); bk.setAttribute("aria-label", "Einrichtung wird vorbereitet"); bk.setAttribute("aria-valuemin", "0"); bk.setAttribute("aria-valuemax", "100");
          this._nav.replaceChildren(el("h2", "gr0", "Einrichtung wird vorbereitet"), bk, el("p", "", "Deine Sensoren werden einmal durchgesehen. Danach geht es ohne Warten weiter."));
        }
        if (fuell) { const p = Math.max(3, Math.round(b.anteil * 100)); fuell.style.width = p + "%"; fuell.parentElement.setAttribute("aria-valuenow", p); }
        await new Promise((f) => setTimeout(f, 300));
      }
    } catch (x) { /* dann rechnet der Klick selbst */ }
  }

  _zuKachel(platz, geraet, voraus) {   // ZAHNRAD_ZIEL_V1 -> true, wenn der Teil (oder das Geraet) dieser Kachel offen ist; gibt es ihn hier nicht, bleibt es bei der Uebersicht
    const U = this._u, T = U.teile || [], da = platz && (T.find((x) => x.haus.some((i) => (U.haus[i] || {}).platz === platz)) || T.find((x) => x.id === platz));
    const id = geraet || platz, g = !da && U.geraete.find((x) => x.ding === id || x.id === id), t = da || T.find((x) => (g ? x.geraete.includes(g.id) : geraet && x.id === "geraete"));
    if (!t) return false;
    this._teil(t.id);
    if (g && voraus && this._vorausOffen(g)) this._darf(() => this._voraus(g)); else if (g) this._geraet(g);   // VORAUS_FEHLT_V1: "Jetzt eintragen" im Zeitband
    return true;
  }

  // TEILE_V1: was als Naechstes zu tun ist, das Wichtigste zuerst; oben steht genau ein Knopf
  _hinweisKarten() {
    const U = this._u, o = this._ort || {}, L = [], G = U.geraete, P = U.pause || [], ruhig = P.filter((p) => !p.grund), T = U.teile || [];
    const karte = (art, titel, text, knopfText, tun, ...dazu) => L.push({ art, titel, text, knopf: knopfText, tun, dazu: dazu.filter(Boolean) });
    const wartet = U.wartet && (U.mehr || []).find((m) => m.id === "uebernehmen"), gleich = this._startetGerade();
    if (U.ha_neustart) karte("w", "Home Assistant muss einmal neu starten", "Das Update auf " + U.ha_neustart[1] + " liegt bereit, es l\u00e4uft aber noch " + U.ha_neustart[0] + ". Bis dahin kann hier noch Altes stehen. Neu starten: Einstellungen, System, oben rechts das Ein-Aus-Zeichen.");   // HA_NEUSTART_SAGEN_V1 (26.12.2026, Echtfall zweites Haus): bisher sagte es nur "Alles noch einmal durchgehen"
    if (U.neustart && this._haengt() && !gleich) karte("w", "\u00dcbernommen, gilt aber noch nicht", (this._startNein || "Daf\u00fcr muss die App einmal neu starten. Danach geht alles von selbst weiter.") + (ruhig.length ? " Bis dahin aus: " + reihung(ruhig.map((p) => p.name)) + "." : ""), "App jetzt neu starten", () => this._darf(() => this._neuStarten()));
    else if (U.startet && !U.neu && (!U.fehler || gleich)) karte("neu", "Die App startet gerade neu", "Das dauert etwa eine Minute. " + (ruhig.length ? plural(ruhig.length, "Eine Automatik geht", "Automatiken gehen") + " danach von selbst wieder an: " + reihung(ruhig.map((p) => p.name)) + "." : "Du musst nichts tun."));
    else if (ruhig.length) karte("neu", plural(ruhig.length, "Eine Automatik ist", "Automatiken sind") + " kurz aus", reihung(ruhig.map((p) => p.name)) + ". Die App schaltet " + (ruhig.length > 1 ? "sie" : "das") + " gleich von selbst wieder ein.");
    for (const p of P.filter((x) => x.grund)) { const g = G.find((x) => x.id === p.id); if (!g || !g.fehlt) karte("w", p.name + " ist seit dem \u00dcbernehmen aus", String(p.grund).replace(/\.?$/, "."), g ? "Ansehen" : null, () => this._darf(() => this._geraet(g))); }
    if (wartet && o.schluessel !== "uebernehmen") {
      const p = U.plan, n = p && !p.erst ? p.anders.length + p.mehr : 0;
      karte("neu", U.neu || p && p.erst ? "Fast fertig: noch \u00fcbernehmen" : n ? (n > 1 ? n + " \u00c4nderungen sind" : "Eine \u00c4nderung ist") + " noch nicht \u00fcbernommen" : "Noch nicht \u00fcbernommen", "Deine Antworten sind gespeichert, die App rechnet aber noch nicht damit.", "Ansehen und \u00fcbernehmen", () => this._darf(() => this._uebernehmen("\u00dcbernehmen")), U.neu ? null : this._entwurfWeg());
    }
    const steht = G.filter((g) => g.angehalten);   // ANGEHALTEN_V1: dann schaltet die App dort nicht, auch wenn der Schalter an ist
    if (steht.length) karte("w", plural(steht.length, "Eine Automatik steht", "Automatiken stehen") + " im Grundzustand", reihung(steht.map((g) => g.name)) + ". Das hat jemand auf \u201eStrom + W\u00e4rme\u201c getan, dort geht es auch weiter.", "Zu \u201eStrom + W\u00e4rme\u201c", () => this._darf(() => this._zumPlan()));
    if (U.nur_zeigen && !wartet && !["*stand", "*autos"].includes(o.id)) L.push(this._nzKarte());   // NUR_ZEIGEN_V1, dort steht sie rechts
    for (const h of RUHT.spaeter) if (Date.now() - h.um < LIEGT_MS) karte("neu", "Angefangen: " + this._wegName(h), "Deine Antworten liegen noch bereit.", "Weitermachen", () => this._darf(() => { this._ende(); this._weitermachen(h); }), this._zweimal(() => { RUHT.spaeter = RUHT.spaeter.filter((x) => x !== h); this._vergessen(h.ort.schluessel); this._fachSchreiben(); this._uebersicht(); }));
    for (const [id, a] of Object.entries(AUS)) {   // zum Aendern ausgeschaltet und nicht wieder eingeschaltet: das bleibt nie still so
      const g = G.find((x) => x.id === id);
      if (Date.now() - a.um > 7 * 864e5 || !g || (g.art !== "aus" && Date.now() - a.um > 60000)) { if (G.length) ausMerken(id); continue; }
      if (g.art !== "aus" || o.geraet === id || P.some((p) => p.id === id)) continue;
      karte("w", a.name + " ist noch aus", "Du hast die Automatik zum \u00c4ndern ausgeschaltet.", "Wieder einschalten", () => this._darf(() => this._wiederAn({ geraet: id, name: a.name, gelernt: g.gelernt })), knopf("link", () => { ausMerken(id); this._uebersicht(); }, "Aus lassen"));
    }
    for (const g of G.filter((x) => this._vorausOffen(x) && x.art !== "messen" && o.geraet !== x.id && !AUS[x.id] && !RUHT.spaeter.some((y) => y.ort.geraet === x.id))) karte("w", g.name + ": Gr\u00f6\u00dfe des Speichers fehlt", VORAUS_TEXT, "Eintragen", () => this._darf(() => this._voraus(g)));
    const offen = G.filter((g) => g.fehlt && g.art !== "an" && g.art !== "messen" && o.geraet !== g.id && !AUS[g.id] && !RUHT.spaeter.some((x) => x.ort.geraet === g.id));   // angefangen und nicht zu Ende: der Rest steht vorn
    if (offen.length) { const g = offen[0], [wort, was] = SCHRITT[g.fehlt]; karte("w", "Fast fertig: " + plural(offen.length, "1 Schritt fehlt", "Schritte fehlen"), offen.length === 1 ? was.replace("X", g.name) : offen.map((x) => x.name + ": " + FEHLT[x.fehlt]).join(", ") + ". Ohne das schaltet die App dort nichts.", (offen.length > 1 ? g.name + ": " : "") + wort, () => this._darf(() => this._naechster(g))); }
    for (const g of G.filter((x) => x.test === "laeuft" && o.geraet !== x.id)) karte("neu", "Der Schalt-Test l\u00e4uft: " + g.name, "Danach geht es hier weiter.", "Ansehen", () => this._darf(() => this._geraet(g)));
    const luecken = T.filter((x) => x.zustand === "fehlt" && !gleich && !x.geraete.some((id) => { const g = G.find((y) => y.id === id); return g && (g.fehlt || g.angehalten || g.test === "laeuft" || this._vorausOffen(g)) || P.some((p) => p.id === id); }));   // mehrere: eine Karte, die Zeilen in den Gruppen sagen, was genau fehlt
    if (luecken.length === 1 && luecken[0].wort === "Ort fehlt") karte("w", "Der Ort fehlt noch", "Ohne ihn kennt die App weder Wetter noch Sonne.", "Ort ansehen", () => this._darf(() => this._teil("*ort")));   // ORT_STATUS_V1: behoben wird es dort, nicht am Teil
    else if (luecken.length > 1) karte("w", "Bei " + luecken.length + " Teilen fehlt noch etwas", reihung(luecken.map((t) => t.name)) + ".", luecken[0].name + " ansehen", () => this._darf(() => this._teil(luecken[0].id)));
    else for (const t of luecken) karte("w", t.name + ": " + t.wort, t.satz.replace(/\.?$/, "."), "Ansehen", () => this._darf(() => this._teil(t.id)));
    const mel = (U.mehr || []).find((m) => m.fehlt);   // ES_FEHLT_V1: es schaltet schon etwas, aber niemand hat je gesagt, wer davon erfahren soll
    if (mel && o.schluessel !== mel.id) karte("w", "Wer bekommt Meldungen?", "Noch ist kein Handy ausgew\u00e4hlt. Nachrichten der App stehen dann nur in Home Assistant.", "Handy ausw\u00e4hlen", () => this._darf(() => this._gang({ schluessel: mel.id, name: ohneBild(mel.text), art: "opt", pfad: mel.pfad })));
    return L;
  }
  _nzKarte() {
    const da = () => { const o = this._ort; if (o && o.art === "teil") this._teil(o.id, null, true); };
    return { art: "w", titel: "N\u00e4chster Schritt: Die App stellen lassen", text: (this._nzNein ? this._nzNein + " " : "") + "Noch zeigt sie nur an, was sie tun w\u00fcrde, und schaltet nichts. " + this._nzDanach(), dazu: [this._zweimal(() => this._stellen().then(da), "Ab jetzt stellen", "Ja, ab jetzt stellen", "vor")] };
  }
  _karteBauen(k, vorn) {
    const b = el("div", "stand " + k.art, el("b", "", k.titel), k.text ? el("p", "", k.text) : null);
    if (k.knopf) b.append(knopf(vorn ? "vor" : "link", k.tun, k.knopf));
    b.append(...(k.dazu || []));
    return b;
  }
  _marke(z, wort) { const [k, x] = ZEICHEN[z]; const m = el("span", "m i " + k, el("span", "", x), wort); m.firstChild.setAttribute("aria-hidden", "true"); return m; }
  // ---- AN_AUS_V1: was die App bei diesen Geraeten gerade schaltet -> [Zeichen, Wort] | null. null: nichts zu schalten, oder das Zeichen daneben sagt schon, warum es aus ist
  _haelt(g) { return !!(g.angehalten || g.steht || g.test === "laeuft" || (this._u.pause || []).some((p) => p.id === g.id)); }
  _an(g) { return g.art === "an" && !this._u.nur_zeigen && !this._haelt(g); }
  _anAus(Z, gruppe) {   // Z: Zeilen {z, wort, G}. Sagt das Wort daneben schon, warum es nicht schaltet (SAGT_AUS), steht kein aus dazu; alles andere heisst an oder aus
    const L = Z.flatMap((x) => (x.G || []).filter((g) => ["an", "aus"].includes(g.art)).map((g) => [g, x.z === "fehlt" && SAGT_AUS.includes(x.wort) && (this._haelt(g) || !!g.fehlt && g.art !== "an")])), n = L.filter(([g]) => this._an(g)).length, aus = L.filter(([g, klar]) => !klar && !this._an(g)).length;
    if (!n && !aus) return null;
    return this._u.nur_zeigen ? ["aus", "zeigt nur an"] : !n ? ["aus", gruppe && L.length > 1 ? aus + " aus" : "aus"] : ["an", n < L.length ? n + " von " + L.length + " an" : gruppe && n > 1 ? n + " an" : "an"];
  }
  _marken(z, wort, lauf) {   // eingerichtet steht nur da, wo es nichts zu schalten gibt; was fehlt oder wartet, immer
    const M = [z && (!lauf || z === "fehlt" || z === "neu") ? this._marke(z === "fertig" && (!wort || wort === "eingerichtet") ? "ein" : z, wort) : null, lauf ? this._marke(...lauf) : null].filter(Boolean);
    return M.length > 1 ? el("span", "gm", ...M) : M[0] || null;
  }
  _reihe(name, sub, z, wort, tun, da, lauf) { return knopf("tz" + (da ? " da" : ""), tun, el("span", "txt", el("b", "", name), sub ? el("small", "", sub) : null), this._marken(z, wort, lauf), el("span", "winkel", bild(WINKEL))); }
  // ---- GRUPPEN_V1: Z = [{name, sub, z, wort, tun, da}]; zugeklappt sagt die Gruppe, was in ihr fehlt, wartet oder aus ist. Aufklappen ist kein Schritt im Verlauf
  _zeilenTeile(id) {
    const U = this._u, o = this._ort || {}, T = U.teile || [], G = U.geraete || [], alle = T.find((t) => t.id === "geraete"), A = (U.plan || {}).anders || [];
    const Z = T.filter((t) => t !== alle && gruppeVon(t) === id).map((t) => ({ name: t.name, sub: t.satz, z: t.zustand, wort: t.zustand === "fertig" ? "eingerichtet" : t.wort, G: G.filter((g) => t.geraete.includes(g.id)), tun: () => this._darf(() => this._teil(t.id)), da: this._offen() === t.id }));
    const D = alle ? G.filter((g) => alle.geraete.includes(g.id)) : [];
    for (const g of D) if (gruppeVon(g) === id) { const neu = A.some((x) => x.platz === g.id), [z, w, satz] = this._autoStand(g); Z.push({ name: g.name, sub: satz, z: neu ? "neu" : z, wort: neu ? "nicht \u00fcbernommen" : w, G: [g], tun: () => this._darf(() => this._geraet(g)), da: o.geraet === g.id }); }
    const N = id === "geraete" ? A.filter((x) => String(x.platz).startsWith("ding_") && !D.some((g) => g.id === x.platz)) : [];   // neu, die App kennt es erst nach dem Uebernehmen
    for (const n of new Set(N.map((x) => x.teil))) Z.push({ name: n, sub: "Wartet auf \u201e\u00dcbernehmen\u201c", z: "neu", wort: "nicht \u00fcbernommen", tun: () => this._darf(() => this._uebernehmen("\u00dcbernehmen")), da: false });   // auch das allererste, dann gibt es den Teil noch nicht
    if (!alle) return Z;
    const rest = alle.neu - N.length - A.filter((x) => D.some((g) => g.id === x.platz)).length;   // was sich an keinem einzelnen Geraet aendert
    if (id === "geraete" && (rest > 0 || ["mehr", "haus", "angaben", "schalten"].some((k) => (alle[k] || []).length) || !o.geraet && this._offen() === "geraete")) Z.push({ name: "Alle Ger\u00e4te", sub: "Die ganze Liste und gemeinsame Einstellungen", z: rest > 0 ? "neu" : null, wort: "nicht \u00fcbernommen", tun: () => this._darf(() => this._teil("geraete")), da: !o.geraet && this._offen() === "geraete" });
    return Z;
  }
  _offeneGruppen() { if (!this._auf) { try { this._auf = new Set(JSON.parse(sessionStorage.getItem(AUF) || "[]")); } catch (x) { this._auf = new Set(); } } return this._auf; }
  _aufMerken() { try { sessionStorage.setItem(AUF, JSON.stringify([...this._offeneGruppen()])); } catch (x) { /* dann nur bis zum Neuladen */ } }
  _gruppe([id, name, farbe, zeichen], Z) {
    const zahl = (k) => Z.filter((x) => x.z === k).length, chip = el("span", "gz", strich(zeichen)), da = Z.some((x) => x.da), auf = this._offeneGruppen().has(id);
    chip.style.setProperty("--gf", farbe);
    if (!Z.length) return [];
    if (Z.length === 1) { const x = Z[0], b = this._reihe(x.name, x.sub, x.z, x.wort, x.tun, x.da, this._anAus([x])); b.classList.add("gk"); b.prepend(chip); return [b]; }
    const M = el("span", "gm", ...[["fehlt", "fehlt"], ["neu", "neu"]].filter(([k]) => zahl(k)).map(([k, w]) => this._marke(k, zahl(k) + " " + (k === "fehlt" && zahl(k) > 1 ? "fehlen" : w))));
    const lauf = this._anAus(Z, true);
    if (!M.childNodes.length && Z.some((x) => x.z)) { const m = this._marke("ein", ""); m.classList.add("nur"); m.append(el("span", "vor-lesen", "alles eingerichtet")); M.append(m); M.classList.add("quer"); }
    if (lauf) M.append(this._marke(...lauf));
    const k = knopf("tz gk" + (da && !auf ? " da" : ""), () => { const A = this._offeneGruppen(); if (!A.delete(id)) A.add(id); this._aufMerken(); this._uebersicht(); const n = this._nav.querySelector('[data-gruppe="' + id + '"]'); if (n) { n.focus({ preventScroll: true }); if (n.getAttribute("aria-expanded") === "true") { n.nextSibling.scrollIntoView({ block: "nearest" }); n.scrollIntoView({ block: "nearest" }); } } },
      chip, el("span", "txt", el("b", "", name), auf ? null : el("small", "", Z.map((x) => x.name).join(", "))), auf ? null : M, el("span", "winkel " + (auf ? "hoch" : "runter"), bild(WINKEL)));
    k.dataset.gruppe = id; k.setAttribute("aria-expanded", String(auf));
    if (!auf) return [k];
    const L = el("div", "gl", ...Z.map((x) => this._reihe(x.name, x.sub, x.z, x.wort, x.tun, x.da, this._anAus([x])))); L.style.setProperty("--gf", farbe);
    return [k, L];
  }
  _legende() { return [el("h4", "", "Zeichen in allen Men\u00fcs"), el("div", "k", ...LEGENDE.map(([z, w, t]) => el("div", "leg", this._marke(z, w), el("span", "", t))))]; }
  _balken() {
    const T = [...GRUPPEN, GR_GANZ].flatMap((g) => this._zeilenTeile(g[0])).filter((x) => x.z).map((x) => ({ zustand: x.z })).concat(ortVon(this._hass) ? [] : [{ zustand: "fehlt" }]), n = T.filter((t) => t.zustand === "fertig" || t.zustand === "aus").length, D = (this._u.geraete || []).filter((g) => ["an", "aus"].includes(g.art)), an = D.filter((g) => this._an(g)).length;
    const g = el("div", "gr", el("span")); g.firstChild.style.width = (T.length ? (100 * n) / T.length : 0) + "%"; g.setAttribute("aria-hidden", "true");
    return [g, el("p", "grt", (n === T.length ? plural(n, "Eingerichtet", "Teile eingerichtet").replace(/^\d/, "Alle $&") : n + " von " + T.length + " Teilen eingerichtet") + (!D.length ? "" : this._u.nur_zeigen ? ", die App zeigt aber nur an" : ". " + an + " von " + plural(D.length, "1 Automatik", "Automatiken") + " an"))];
  }

  // ---------------------------------------------------------------- links
  _uebersicht() {
    const U = this._u, N = this._nav, o = this._ort || {};
    N.replaceChildren();
    if (U.fehler && !this._startetGerade()) N.append(el("div", "nein", el("p", "", U.fehler), this._startNein ? el("p", "", this._startNein) : null), knopf("link", () => this._holen(), "Noch einmal versuchen"), U.app === false && !U.neu ? this._zweimal(() => this._neuStarten(), "App neu starten", "Ja, App neu starten") : "");
    const K = this._hinweisKarten();
    if (U.neu) {
      const wartet = U.wartet;
      N.append(...K.map((k, i) => this._karteBauen(k, !i)), ...[el("h2", "", "Dein Haus"), wartet ? null : el("p", "ein", "Hier ist noch nichts eingerichtet. Die App sucht in Home Assistant nach allem, was sie kennt, und du best\u00e4tigst es Seite f\u00fcr Seite."),
        o.schluessel === "erst" || o.erst || RUHT.spaeter.some((x) => x.ort.schluessel === "erst") ? null : knopf("k an", () => this._erst(), el("span", "txt", el("b", "", wartet ? "Einrichtung noch einmal durchgehen" : "Einrichtung beginnen"))), el("h2", "", "Ort f\u00fcr Wetter und Sonne"), ortBlock(this._hass)].filter(Boolean));   // mittendrin gibt es nichts zu beginnen
      return;
    }
    this._nachziehen();
    this._rausName();
    const T = U.teile || [], M = U.mehr || [], da = (id) => this._offen() === id;
    if (K.length) N.append(this._karteBauen(K[0], true));
    else if (T.length && !U.fehler && !ortVon(this._hass)) N.append(el("div", "stand", el("b", "", "Der Ort fehlt noch"), el("p", "", "Ohne ihn kennt die App weder Wetter noch Sonne."), knopf("vor", () => this._darf(() => this._teil("*ort")), "Ort ansehen")));
    else if (T.length && !U.fehler) { const S = U.geraete.filter((g) => ["an", "aus"].includes(g.art)), an = S.filter((g) => this._an(g)).length; N.append(el("div", "stand ok", el("b", "", "Alles eingerichtet"), el("p", "", !an ? "Die App misst und plant. Sie schaltet hier nichts" + (U.nur_zeigen && S.length ? ", weil sie nur anzeigt." : S.length && S.every((g) => g.art === "aus") ? ", weil jede Automatik aus ist." : ".") : (an < S.length ? an + " von " + S.length + " Automatiken " + (an === 1 ? "ist an und schaltet" : "sind an und schalten") : plural(an, "Eine Automatik ist an und schaltet", "Automatiken sind an und schalten")) + " nach Plan. Du musst nichts tun."))); }
    N.append(el("h2", "gr0", "Dein Haus"), ...(T.length ? this._balken() : []));
    if (U.behalten && !U.wartet) N.append(el("p", "ein", "Diese Angaben hat die App behalten, auch wenn du die Integration gel\u00f6scht und neu angelegt hast. Stimmt etwas nicht mehr, tippe den Teil an" + (U.von_vorn ? ". Ganz leer beginnst du weiter unten mit \u201eEinrichtung neu beginnen\u201c." : ".")));   // BEHALTEN_SAGEN_V1
    const H = GRUPPEN.map((g) => [g, this._zeilenTeile(g[0])]), E = this._zeilenTeile("ganz"), V = [];   // GRUPPEN_V1: was offen ist, klappt seine Gruppe auf -- einmal, danach entscheidet, wer davor sitzt
    const R = M.filter((m) => (U.ganz || []).includes(m.id)), D = U.geraete.filter((g) => ["an", "aus"].includes(g.art)), an = D.filter((g) => this._an(g)).length, W = [];
    const zeile = (name, sub, z, wort, tun, x) => ({ name, sub, z, wort, tun: () => this._darf(tun), da: x });
    if (D.length || R.some((m) => ganzVon(m.id) === "autos")) W.push(zeile("Automatiken", D.length ? (U.nur_zeigen ? "Die App zeigt nur an" : an + " von " + D.length + " an") + ". Alle Schalter an einer Stelle" : "Noch schaltet die App nichts", null, "", () => this._teil("*autos"), da("*autos")));
    for (const [id, name] of GANZ) if (id && id !== "autos") { const L = R.filter((m) => ganzVon(m.id) === id); if (L.length) W.push(zeile(name, L.slice(0, 3).map((m) => KURZ[m.id] || ohneBild(m.text).replace(/\s*\([^)]*\)$/, "")).join(", "), U.ziele_neu && id === "regeln" ? "neu" : null, "nicht \u00fcbernommen", () => this._teil("*" + id), da("*" + id))); }
    const Au = H.find(([g]) => g[0] === "auto")[1], zuAuto = Au.length > 0;
    for (const m of R) if (ganzVon(m.id) === "" && !["uebernehmen", "anlage_teil"].includes(m.id)) (zuAuto && ZU_AUTO.includes(m.id) ? Au : W).push(this._punktZeile(m));
    { const O = ortVon(this._hass); W.push(zeile("Ort f\u00fcr Wetter und Sonne", O ? "Aus Home Assistant \u00fcbernommen" : "In Home Assistant ist keiner eingetragen", O ? null : "fehlt", "fehlt", () => this._teil("*ort"), da("*ort"))); }   // ORT_ZEIGEN_V1
    W.push(...E);
    V.push(zeile("Alles noch einmal durchgehen", U.fest ? "Nur zum Ansehen: \u00dcbernehmen kann die App hier nichts" : "Die ganze Einrichtung, mit deinen Antworten von heute", null, "", () => this._erst(), o.schluessel === "erst"));   // EIN_WEG_V1
    if (U.von_vorn) V.push(zeile("Einrichtung neu beginnen", "Alle Fragen noch einmal, ohne deine bisherigen Antworten", null, "", () => this._teil("*frisch"), o.schluessel === "frisch" || da("*frisch")));   // VON_VORN_V1
    if (U.stand) V.push(zeile(U.stand.zurueck ? "Zuletzt r\u00fcckg\u00e4ngig gemacht" : "Zuletzt \u00fcbernommen", this._wann(U.stand.am || U.stand.um) + ((U.stand.anders || []).length ? ". Was sich ge\u00e4ndert hat" : ""), null, "", () => this._teil("*stand"), da("*stand")));
    const A = [...H, [GR_GANZ, W], [GR_NOCHMAL, V]], offen = JSON.stringify([this._offen(), o.geraet || null, o.schluessel || null]);
    if (offen !== this._aufFuer) { this._aufFuer = offen; for (const [g, Z] of A) if (Z.some((x) => x.da)) this._offeneGruppen().add(g[0]); this._aufMerken(); }
    for (const [g, Z] of H) N.append(...this._gruppe(g, Z));
    if (K.length > 1) N.append(el("h2", "", "Au\u00dferdem offen"), ...K.slice(1).map((k) => this._karteBauen(k)));
    N.append(el("hr"), ...this._gruppe(GR_GANZ, W), ...this._gruppe(GR_NOCHMAL, V));
    const dazu = (name, sub, tun, x) => { const b = this._reihe(name, sub, null, "", tun, x); b.classList.add("dazu"); b.prepend(el("span", "gz", strich(["M12 5v14M5 12h14"]))); return b; }, teil = R.find((m) => m.id === "anlage_teil");
    N.append(dazu("Ger\u00e4t hinzuf\u00fcgen", "Zum Beispiel Waschmaschine oder Sauna", () => this._darf(() => this._gang({ schluessel: "neu|" + Date.now(), name: "Neues Ger\u00e4t", art: "neu", pfad: [], leiste: true })), /^neu\|/.test(o.schluessel || "")));
    if (teil) { const x = this._punktZeile(teil); N.append(dazu(x.name, x.sub, x.tun, x.da)); }
  }
  _offen() { let o = this._ort; if (o && o.art === "gang") o = o.von; return o ? (o.art === "teil" ? o.id : o.teil) : null; }   // welcher Teil links hervorgehoben ist
  _punktZeile(m) { const o = this._ort || {}, t = ohneBild(m.text).replace(/\s*\([^)]*\)$/, ""); return { name: t, sub: m.steht || WO[m.id], z: null, wort: "", tun: () => this._darf(() => this._gang({ schluessel: m.id, name: t, art: "opt", pfad: m.pfad, ...(m.teil ? { teil: m.teil } : {}) })), da: o.schluessel === m.id }; }
  _punkt(m) { const x = this._punktZeile(m); return this._reihe(x.name, x.sub, x.z, x.wort, x.tun, x.da); }
  _wann(um) {   // "heute um 10:04" | "am 24.12. um 9:12"
    const d = new Date(um), h = new Date(), zwei = (x) => String(x).padStart(2, "0"); if (isNaN(d)) return "";
    return (d.toDateString() === h.toDateString() ? "heute" : "am " + d.getDate() + "." + (d.getMonth() + 1) + ".") + " um " + d.getHours() + ":" + zwei(d.getMinutes());
  }
  _zweimal(tun, wort, frage, klasse) {   // erst beim zweiten Tippen geschieht es
    const b = knopf(klasse || "link", () => { if (b.sicher) { if (Date.now() - b.sicher < 600) return; b.disabled = true; tun(); } else { b.sicher = Date.now(); b.textContent = frage || "Wirklich verwerfen?"; } }, wort || "Verwerfen");
    return b;
  }

  // ---------------------------------------------------------------- ein Teil der Anlage: alles dazu an einer Stelle, jede Zeile mit ihrem Zustand
  _teil(id, meldung, still) {
    this._ende();
    const U = this._u, t = (U.teile || []).find((x) => x.id === id), oben = still ? this._blatt.scrollTop : 0;
    if (!t && !(GANZ.some((g) => g[0] && "*" + g[0] === id) || id === "*ort" || id === "*stand" && U.stand || id === "*frisch" && U.von_vorn)) { this._zurUebersicht(); return; }
    this._ort = { art: "teil", id };
    try { sessionStorage.setItem(TEIL, id); } catch (x) { /* ohne Ablage beginnt das Neuladen vorn */ }
    this._teile.classList.add("auf");
    this._uebersicht();
    const I = this._inhalt; this._felder = [];
    I.replaceChildren();
    if (id === "*stand") this._standSeite(I);
    else if (id === "*autos") this._autosSeite(I);
    else if (id === "*frisch") this._frischSeite(I);
    else if (id === "*ort") { this._kopfZeile("Ort f\u00fcr Wetter und Sonne"); I.append(ortBlock(this._hass)); }
    else if (!t) { this._kopfZeile(GANZ.find((g) => "*" + g[0] === id)[1]); I.append(...(U.ziele_neu && id === "*regeln" ? [this._wartetKarte((x) => !x.platz)] : []), el("div", "k liste1", ...(U.mehr || []).filter((m) => (U.ganz || []).includes(m.id) && "*" + ganzVon(m.id) === id).map((m) => this._punkt(m)))); }
    else this._teilSeite(I, t);
    if (meldung) I.prepend(el("div", "gut", el("p", "", meldung)));
    this._jetztWerte();
    if (id === "*stand") { this._hinweise = null; this._knoepfe("Zur \u00dcbersicht", () => this._zurUebersicht(), "Zum Plan", () => this._zumPlan()); } else this._knoepfe(this._schmalJetzt() ? "Zur \u00dcbersicht" : null, () => this._zurUebersicht());
    this._blatt.scrollTop = oben;
  }
  _wartetKarte(gehoert) {   // was an diesem Teil geaendert, aber noch nicht uebernommen ist
    const A = ((this._u.plan || {}).anders || []).filter(gehoert), b = el("div", "stand neu", el("b", "", plural(A.length || 1, "Eine \u00c4nderung ist", "\u00c4nderungen sind") + " noch nicht \u00fcbernommen"));
    b.append(...this._aenderungen(A), knopf("vor", () => this._uebernehmen("\u00dcbernehmen"), "Ansehen und \u00fcbernehmen"));
    return b;
  }
  _teilSeite(I, t) {
    const U = this._u, G = U.geraete.filter((g) => t.geraete.includes(g.id)), H = t.haus.map((i) => [i, U.haus[i]]), plaetze = H.map((x) => x[1].platz), mein = (x) => plaetze.includes(x.platz) || t.id === "geraete" && String(x.platz).startsWith("ding_");
    const neu = ((U.plan || {}).anders || []).filter(mein), hat = (...arten) => neu.some((x) => arten.includes(x.art)), steuer = G.filter((g) => ["an", "aus"].includes(g.art)), offen = G.filter((g) => g.fehlt && g.art !== "an");
    const laeuft = steuer.filter((g) => g.art === "an" && !this._haelt(g)).length, nz = U.nur_zeigen && steuer.length > 0;
    this._kopfZeile(t.name, t.id === "geraete" || !steuer.length ? (t.neu ? ["ok", "da", "", ""] : null) : t.neu ? ["ok", "da", "", ""] : offen.length ? (offen[0].fehlt === "programm" ? ["wa", "", "", ""] : offen[0].fehlt === "test" ? ["ok", "ok", "wa", ""] : ["ok", "ok", "ok", "wa"]) : nz ? ["ok", "ok", "wa", ""] : ["ok", "ok", "ok", laeuft ? "ok" : "aus"]);
    const falsch = H.map((x) => x[1].passt_nicht).find(Boolean);   // GRIFF_BESTAND_V1
    if (t.neu) I.append(this._wartetKarte(mein));
    else if (falsch) I.append(this._karteBauen({ art: "w", titel: "Der Schalter passt nicht", text: falsch + ". Geh die Einrichtung noch einmal durch, deine Antworten stehen schon da.", knopf: "Alles noch einmal durchgehen", tun: () => this._erst() }, true));
    else if (offen.length) { const g = offen[0], [wort, was] = SCHRITT[g.fehlt]; I.append(this._karteBauen({ art: "w", titel: "N\u00e4chster Schritt: " + FEHLT[g.fehlt], text: was.replace("X", g.name), knopf: wort, tun: () => this._naechster(g) }, true)); }
    else if (nz) I.append(this._karteBauen(this._nzKarte(), true));
    else I.append(el("p", "satz1", this._marken(t.zustand, t.zustand === "fertig" ? "eingerichtet" : t.wort, this._anAus([{ z: t.zustand, wort: t.wort, G }])), " " + t.satz));
    if (t.wort === "Ort fehlt") I.append(knopf("vor", () => this._teil("*ort"), "Ort ansehen"));   // ORT_STATUS_V1
    const anlegen = H.map((x) => x[1]).find((h) => h.einrichten);
    if (anlegen) {   // BWWP_DA_V1
      I.append(this._karteBauen({ art: "w", titel: "N\u00e4chster Schritt: Ger\u00e4t einrichten", text: "Zeig der App, wor\u00fcber sie die " + t.name + " schaltet. Danach steht sie im Plan.", knopf: "Jetzt einrichten", tun: () => this._anlegen(anlegen) }, true),
        el("div", "k liste1", this._reihe("Sie regelt sich selbst", "Dann zeigt die App sie nur", null, "", () => this._gang({ schluessel: "t|hb.warmwasser", name: "Warmwasser", art: "haus", teil: "hb.warmwasser" }))));
      return;
    }
    const pv = H.map((x) => x[1]).find((h) => h.pv);
    if (pv) this._pvFlaechen(I, pv.pv);
    const viele = H.length > 1, R = [], stumm = (w) => w.ids.every((e) => ["unavailable", "unknown", undefined].includes((this._hass.states[e] || {}).state));
    for (const [i, h] of H) {
      const pk = h.werte.find((w) => w.kurve);
      if (pk) I.append(this._preisbild(pk.kurve));   // PREIS_BILD_V1: auch nach der Einrichtung zu sehen
      const da = h.werte.filter((w) => w.da), zaehlt = da.filter((w) => !w.ids.length || !w.ids.every((e) => this._wartet(w, e))), tot = zaehlt.length > 0 && zaehlt.every(stumm), leise = zaehlt.filter(stumm).length;   // ein einzelner Wert darf fehlen (kein Auto am Kabel, kein Fuehler im Speicher); erst wenn gar nichts kommt, ist etwas faul
      if (h.als_geraet) { R.push(this._reihe("Mit Sonne oder billigem Strom heizen", "Als Ger\u00e4t eingerichtet. Zustand und Schalter stehen dort", null, "", () => this._teil("geraete"))); if (!h.werte.length && h.grund !== "eine Antwort fehlt") continue; }
      if (h.werte.length) R.push(this._reihe("Messwerte" + (viele ? ": " + h.name : ""), (da.length === 1 ? "1 Wert" : da.length + " Werte") + (leise && !tot ? ", " + leise + (leise === 1 ? " liefert" : " liefern") + " gerade nichts" : " aus Home Assistant"), tot ? "fehlt" : neu.some((x) => x.platz === h.platz && ["wert", "richtung"].includes(x.art)) ? "neu" : da.length ? "fertig" : "ohne", tot ? "kein Wert" : neu.some((x) => x.platz === h.platz && ["wert", "richtung"].includes(x.art)) ? "nicht \u00fcbernommen" : da.length ? "eingerichtet" : "keine", () => this._haus(i, null, t.id)));
      else if (h.platz === "bwwp" && h.grund === "eine Antwort fehlt") R.push(this._reihe("Wer schaltet sie?", "Sie selbst oder die App, das ist noch offen", "fehlt", "Antwort fehlt", () => this._gang({ schluessel: "t|hb.warmwasser", name: "Warmwasser", art: "haus", teil: "hb.warmwasser" })));
      else if (h.grund === "eine Antwort fehlt" && HB_TEIL[h.platz]) for (const q of HB_TEIL[h.platz].filter((x) => x === "hb.warmwasser" || h.platz !== "warmwasser" || !U.haus.some((y) => y.platz === "puffer")))   // FRAGE_DA_V1: "Ansehen" fuehrt zur Frage
        R.push(this._reihe(q === "hb.warmwasser" ? "Fragen zu Warmwasser und Heizstab" : "Fragen zu Heizung und Pufferspeicher", "Bis alles beantwortet ist, plant und schaltet die App hier nichts", "fehlt", "Antwort fehlt", () => this._gang({ schluessel: "t|" + q, name: t.name, art: "haus", teil: q })));
      else if (WW_WP(h)) R.push(el("div", "tz", el("span", "txt", el("b", "", viele ? h.name : "Speicher"), el("small", "", "Um ihn k\u00fcmmert sich die Warmwasser-W\u00e4rmepumpe."))));
      else R.push(el("div", "tz", el("span", "txt", el("b", "", viele ? h.name : "Nur im Bild"), el("small", "", "Die App plant und schaltet hier nichts" + (h.grund ? ": " + h.grund : "") + "."))));
    }
    const pl = H.map((x) => x[1]).find((h) => h.planen !== undefined);
    if (pl && !G.length) R.unshift(this._reihe("Mit Sonne oder billigem Strom heizen", "Zeig der App, wor\u00fcber sie den Boiler schaltet", null, "", () => this._gang({ schluessel: "g|" + pl.planen, name: pl.name, art: "neu", pfad: pl.planen ? [{ [FRAGE]: pl.planen }] : [], teil: "elektroboiler", leiste: true })));
    if (pv && t.angaben.length && (!U.mehr.some((m) => m.id === "anlage_pv") || t.angabe_fehlt || pv.pv.alle)) R.push(this._reihe(pv.pv.alle ? "Grenze f\u00fcr alle Wechselrichter zusammen" : "Angaben", pv.pv.alle ? "H\u00f6chstens " + pv.pv.alle + " kW. Gilt, bis jede Fl\u00e4che ihren Wechselrichter mit seiner Leistung hat" : t.angabe_fehlt ? (t.angabe_fehlt === "leer" ? "Bitte eintragen" : "Bitte ansehen und best\u00e4tigen") : "Zahlen zu diesem Teil", hat("angabe") ? "neu" : t.angabe_fehlt ? "fehlt" : "fertig", hat("angabe") ? "nicht \u00fcbernommen" : t.angabe_fehlt ? "Angabe fehlt" : "eingerichtet", () => this._beimTeil(t, "ang", plaetze.join(","))));
    for (const s of t.schalten) { const m = /^(.*?) \((z)um Beispiel (.*)\)$/.exec(s.text); R.push(this._reihe(m ? m[1] : s.text, m ? "Zum Beispiel " + m[3] : "Ansehen oder \u00e4ndern", s.id !== "sw.zweiter" && hat("steller", "geraet") ? "neu" : null, "nicht \u00fcbernommen", () => this._gang({ schluessel: "t|" + s.id, name: t.name, art: "haus", teil: s.id }))); }
    if (t.id === "geraete") for (const g of G) { const [z, w, satz] = this._autoStand(g); R.push(this._reihe(g.name, satz, z, w, () => this._geraet(g), false, this._anAus([{ z, wort: w, G: [g] }]))); }
    if (pv) { const m = this._u.mehr.find((x) => x.id === "anlage_prognose"), q = pv.pv.quelle, n = pv.pv.heute; if (m && t.mehr.includes(m.id)) R.unshift(this._reihe("Solar-Prognose", q === "app" ? "Rechnet die App aus deinen Fl\u00e4chen" + (n === null || n === undefined ? "" : ", heute " + String(Math.round(n)) + " kWh") : q === "evcc" ? "Kommt aus evcc" : q ? "Kommt von " + q : WO[m.id] || "Woher sie kommt", null, "", () => this._gang({ schluessel: m.id, name: "Solar-Prognose", art: "opt", pfad: m.pfad }))); }
    if (R.length) I.append(...(pv ? [el("h4", "", "Gilt f\u00fcr die ganze Anlage")] : []), el("div", "k liste1", ...R));
    if (t.id !== "geraete") for (const g of G) this._automatik(I, g, steuer.length > 1);
    this._eigenes(I, t, pv ? [] : t.angaben, plaetze, hat("angabe"));
    const M = t.mehr.filter((id) => !pv || !["anlage_pv", "anlage_prognose"].includes(id)).map((id) => (U.mehr || []).find((m) => m.id === id)).filter(Boolean);
    if (M.length) I.append(el("h4", "", "Mehr dazu"), el("div", "k liste1", ...M.map((m) => { const b = this._punkt(m); if (m.id.startsWith("einst|")) { b.querySelector("b").textContent = "Grenzen und Werte"; if (!b.querySelector("small")) b.querySelector(".txt").append(el("small", "", "Feineinstellungen, m\u00fcssen nicht ge\u00e4ndert werden")); } return b; })));
    if (t.id === "geraete") I.append(knopf("k", () => this._gang({ schluessel: "neu|" + Date.now(), name: "Neues Ger\u00e4t", art: "neu", pfad: [], leiste: true }), el("span", "txt", el("b", "", "Ger\u00e4t hinzuf\u00fcgen"))));
    I.append(...this._legende());
  }
  // BEIM_TEIL_V1 (01.01.2027, der Nutzer suchte die Fuehlerhoehen beim Pufferspeicher, dort stand nur "Angaben, 1 eingetragen"): alles, was sich zu einem Teil einstellen laesst, steht mit Namen und heutigem Wert da
  _beimTeil(t, art, teil, gruppe) {
    const pfad = { ang: [{ next_step_id: "anlage" }, { next_step_id: "anlage_angaben" }], ziel: [{ next_step_id: "ziele" }], regel: [{ next_step_id: "regeln" }], einst: [{ next_step_id: "einstellungen" }, { "Welche Einstellungen?": String(gruppe).split("|")[1] }] }[art];
    this._gang({ schluessel: art + "|" + t.id + (gruppe ? "|" + gruppe : ""), name: t.name + ": " + BEIM[art], art: "opt", pfad, teil });
  }
  _eigenes(I, t, A, plaetze, neu) {
    const kurz = (n) => { for (const [a, b] of ANDERS) n = n.replace(a, b); const j = n.indexOf(": "); if (j > 0 && n.slice(0, j) === t.name) n = n.slice(j + 2); return n.slice(0, 1).toUpperCase() + n.slice(1); };
    const satz = (x) => x.wert !== null && x.wert !== undefined ? x.wert + (x.fehlt ? ", nur angenommen. Bitte pr\u00fcfen" : x.fest ? ", hier nicht \u00e4nderbar" : "") : x.folge ? x.folge.slice(0, 1).toUpperCase() + x.folge.slice(1).split(/\. |\s\(/)[0] : "Nichts eingetragen";
    const W = t.werte || [], zeile = (x, art, teil) => this._reihe(kurz(x.name), satz(x), x.fehlt ? "fehlt" : null, x.fehlt ? "Angabe fehlt" : "", () => this._beimTeil(t, art, teil, x.gruppe));
    const V = [...A.map((x) => zeile(x, "ang", plaetze.join(","))), ...["ziel", "regel"].flatMap((a) => W.filter((x) => x.art === a).map((x) => zeile(x, a, x.teil)))], E = W.filter((x) => x.art === "einst").map((x) => zeile(x, "einst", x.teil));
    if (V.length) I.append(el("h4", "", "Angaben"), neu ? el("p", "hilfe", "Eine \u00c4nderung ist noch nicht \u00fcbernommen.") : "", el("div", "k liste1", ...V));
    if (E.length) I.append(el("h4", "", "Feineinstellungen"), el("p", "hilfe", "M\u00fcssen nicht ge\u00e4ndert werden."), el("div", "k liste1", ...E));
  }
  _pvFlaechen(I, p) {   // PV_JE_FLAECHE_V1 (26.12.2026, Ansage des Nutzers "alles je PV-Flaeche gemeinsam"): je Flaeche eine Zeile mit allem, was zu ihr gehoert; ein Wechselrichter fuer mehrere Flaechen steht einmal da
    const m = (this._u.mehr || []).find((x) => x.id === "anlage_pv");
    if (!m) return;
    const los = (id) => () => this._gang({ schluessel: "pv|" + id, name: "PV-Anlage", art: "opt", pfad: [...m.pfad, { was: id }] });
    I.append(el("h4", "", "Deine Fl\u00e4chen"), el("p", "hilfe", "Je Dachrichtung eine Fl\u00e4che, meist ist das ein Eingang (MPPT) am Wechselrichter. Mehrere Fl\u00e4chen d\u00fcrfen am selben Wechselrichter h\u00e4ngen."));
    if (p.flaechen.length) I.append(el("div", "k liste1", ...p.flaechen.map((f) => {
      const z = this._reihe(f.name, f.text + (f.wr ? " \u00b7 " + f.wr : ""), null, "", los(f.id));
      if (f.schnee) z.querySelector(".txt").append(el("small", "", f.schnee));   // PV_SCHNEE_V1
      if ((f.mess || []).length) { const v = el("span", "wert"); v.dataset[f.mess.length > 1 ? "summe" : "e"] = f.mess.join(" "); z.querySelector(".winkel").before(v); }
      return z;
    })));
    if (p.mehr) I.append(knopf("k", los("neu"), el("span", "txt", el("b", "", "Fl\u00e4che hinzuf\u00fcgen"), p.flaechen.length ? null : el("small", "", "Leistung, Neigung und Richtung deiner Module. Daraus rechnet die App die Solar-Prognose"))));
    else if (p.flaechen.length) I.append(el("p", "hilfe", "Mehr als " + p.hoechstens + " Fl\u00e4chen kennt die App nicht. Fass Module mit gleicher Richtung und Neigung zu einer zusammen."));
    if (p.wr.length) I.append(el("h4", "", p.wr.length > 1 ? "Deine Wechselrichter" : "Dein Wechselrichter"), el("div", "k liste1", ...p.wr.map((w) => {
      const z = this._reihe(w.name, w.text, null, "", los(w.id));
      if (w.mess) { const v = el("span", "wert"); v.dataset.e = w.mess; z.querySelector(".winkel").before(v); }
      return z;
    })));
  }
  _autoStand(g) {   // ein Geraet -> [Zustand, Wort, Satz]
    const p = (this._u.pause || []).find((x) => x.id === g.id), w = this._gesagt && this._gesagt.id === g.id ? this._gesagt : null;
    if (w && w.nein) return ["fehlt", "geht nicht", w.nein];
    if (p && !p.grund) return ["fehlt", "kurz aus", "Geht gleich von selbst wieder an"];
    if (g.passt_nicht) return ["fehlt", "Schalter passt nicht", g.passt_nicht];   // GRIFF_BESTAND_V1
    if (this._vorausOffen(g)) return ["fehlt", "Angabe fehlt", "Gr\u00f6\u00dfe des Speichers eintragen"];   // VORAUS_FEHLT_V1
    if (g.fehlt && g.art !== "an") return ["fehlt", { test: "Test fehlt", an: "noch aus", programm: "fehlt noch" }[g.fehlt], SCHRITT[g.fehlt][2]];
    if (p) return ["fehlt", "noch aus", p.grund];
    if (g.angehalten) return ["fehlt", "Grundzustand", "Von Hand in den Grundzustand gesetzt, auf \u201eStrom + W\u00e4rme\u201c"];   // ANGEHALTEN_V1
    if (g.test === "laeuft") return ["fehlt", "Test l\u00e4uft", "Danach geht es weiter"];
    if (g.steht) return ["fehlt", "schaltet nicht", g.stand];
    if (g.art === "an" && g.test === "fehl" && !this._u.nur_zeigen) return ["fehlt", "Test nicht bestanden", "Schaltet weiter nach Plan. Unter \u201eTesten und mehr\u201c steht, was los war"];   // TEST_FEHL_SICHTBAR_V1
    if (g.art === "an" && this._u.nur_zeigen) return ["aus", "zeigt nur an", "Geplant, schaltet noch nicht"];
    if (g.art === "an") return ["fertig", "an", w ? "Eingeschaltet. Bis die App \u00fcbernimmt, vergehen wenige Minuten" : g.fehlt ? "Schaltet nach Plan. Das Programm kannst du noch w\u00e4hlen" : "Schaltet nach Plan"];
    if (g.art === "aus") return ["aus", this._u.nur_zeigen ? "zeigt nur an" : "aus", this._u.nur_zeigen ? "Schaltet erst nach \u201eAb jetzt stellen\u201c" : g.ruht ? "Steht auf \u201e" + g.ruht + "\u201c und macht kein warmes Wasser, bis du sie einschaltest" : ["sg_ready", "hausakku", "auto", "ww_wp", "d2", "heizkurve", "heizkurve_ng"].includes(g.id) ? "L\u00e4uft nach der eigenen Regelung, die App plant nur" : "Die App schaltet hier nichts, sie plant nur"];
    return ["fertig", "eingerichtet", g.art === "rat" ? "Die App nennt nur die beste Zeit" : g.ding ? "Antippen, um es steuern zu lassen" : "Wird nur gemessen"];
  }
  _automatik(I, g, name) {   // AUTOMATIKEN_V1: Test und Schalter eines Geraets an einer Stelle
    const [z, w, satz] = this._autoStand(g), R = [], kopf = el("div", "k liste1");
    const s = el("div", "tz", el("span", "txt", el("b", "", name === null ? g.name : name ? "Automatik: " + g.name : "Automatik"), el("small", "", satz)), g.kann && z !== "fehlt" && !this._u.nur_zeigen ? "" : this._marken(z, w, z === "fehlt" ? null : this._anAus([{ z, wort: w, G: [g] }])) || "");   // AN_AUS_V1: der Schalter daneben sagt es schon
    if (g.kann) {
      const b = knopf("schalt", () => this._umschalten(g, g.kann === "an", b), el("i")); b.setAttribute("role", "switch"); b.setAttribute("aria-checked", String(g.kann === "aus")); b.setAttribute("aria-label", "Automatik " + g.name); b.disabled = this._schaltet === g.id;
      s.append(b);
    } else if (g.fehlt && SCHRITT[g.fehlt]) s.append(knopf("link", () => this._naechster(g), SCHRITT[g.fehlt][0]));
    kopf.append(s, g.was ? el("div", "was", g.was) : "", name === null && !g.fehlt ? knopf("link klein weit", () => this._geraet(g), g.test && g.test !== "keiner" ? "Testen und mehr" : "Mehr dazu") : "");
    if (name !== null) {
      if (g.test && g.test !== "keiner" || g.fehlt === "test") kopf.append(this._reihe("Schalt-Test", g.test === "laeuft" ? "L\u00e4uft gerade" : g.fehlt === "test" ? "Pr\u00fcft einmal, ob das Schalten klappt" : g.test === "bestanden" ? "Zuletzt bestanden" : "Zuletzt nicht bestanden", g.fehlt === "test" || g.test !== "bestanden" ? "fehlt" : "fertig", g.test === "laeuft" ? "l\u00e4uft" : g.fehlt === "test" ? "fehlt" : g.test === "bestanden" ? "bestanden" : "nicht bestanden", () => (g.fehlt === "test" ? this._naechster(g) : this._geraet(g))));
      else kopf.append(this._reihe("Alles zu dieser Automatik", g.id.startsWith("ding_") ? "\u00c4ndern, testen, entfernen" : "Testen und letzte Pr\u00fcfung", null, "", () => this._geraet(g)));
    }
    I.append(kopf);
  }
  _autosSeite(I) {
    const U = this._u, G = U.geraete.filter((g) => ["an", "aus"].includes(g.art));   // immer dieselbe Reihenfolge: sonst trifft man beim n\u00e4chsten Mal den falschen Schalter
    this._kopfZeile("Automatiken");
    I.append(this._ueber("Was die App schaltet"), el("p", "ein", "Ist ein Schalter an, schaltet die App dort nach Plan, au\u00dfer daneben steht etwas anderes. Ist er aus, l\u00e4uft das Ger\u00e4t nach seiner eigenen Regelung."), ...(U.nur_zeigen && G.length ? [this._karteBauen(this._nzKarte(), true)] : []));
    for (const g of G) this._automatik(I, g, null);
    if (!G.length) I.append(el("p", "", "Hier schaltet die App noch nichts."));
    const L = (U.mehr || []).filter((m) => ganzVon(m.id) === "autos");
    if (L.length) I.append(el("h4", "", "Mehr dazu"), el("div", "k liste1", ...L.map((m) => this._punkt(m))));
  }
  async _umschalten(g, an, b) {
    if (this._schaltet) return;
    this._schaltet = g.id; b.disabled = true; b.setAttribute("aria-checked", String(an)); ausMerken(g.id);
    const a = await this._sicher(() => this._ruf("automatik", { stellweg: g.id, an }));
    this._schaltet = null;
    this._gesagt = a.ok ? (an ? { id: g.id } : null) : { id: g.id, nein: "Das hat nicht geklappt: " + String(a.grund || a.text || "Die App hat abgelehnt").replace(/\.?$/, ".") };
    if (a.ok) Object.assign(g, { art: an ? "an" : "aus", kann: an ? "aus" : "an", hand: !an, fehlt: null, angehalten: an && g.angehalten });   // die App meldet es erst mit ihrer naechsten Runde
    const t = a.ok && (this._u.teile || []).find((x) => x.geraete.includes(g.id)), S = t ? this._u.geraete.filter((x) => t.geraete.includes(x.id) && ["an", "aus"].includes(x.art)) : [];
    if (t && t.zustand !== "neu" && !S.some((x) => this._autoStand(x)[0] === "fehlt")) Object.assign(t, S.some((x) => x.art === "an") ? { zustand: "fertig", wort: "an", satz: S.some((x) => x.art !== "an") ? "Aus: " + S.filter((x) => x.art !== "an").map((x) => x.name).join(", ") : this._u.nur_zeigen ? "Geplant, schaltet noch nicht" : "Schaltet nach Plan" } : { zustand: "aus", wort: "aus", satz: "Von dir ausgeschaltet" });
    const o = this._ort;
    if (o && o.art === "teil") this._teil(o.id, null, true);
    if (a.ok) setTimeout(() => this._frisch(), 4000);
  }

  // ---------------------------------------------------------------- uebernehmen: was sich aendert, was dabei geschieht, wie es danach steht
  _aenderungen(A) {   // [{teil, was, alt, neu}] -> Zeilen mit vorher und jetzt; gab es vorher gar nichts, steht nur, was jetzt gilt
    const vorher = A.some((x) => x.alt !== null);
    return A.map((x) => {
      const d = el("div", "ae", el("b", "", x.was === null ? x.teil : x.was.startsWith(x.teil) || !x.platz ? x.was : x.teil + ": " + x.was));
      if (x.was === null) d.append(el("div", "nn", x.alt === null ? "kommt neu dazu" : x.neu === null ? "f\u00e4llt weg" : "ge\u00e4ndert"));
      else d.append(vorher ? el("div", "an2", "vorher: " + (x.alt === null ? "nichts angegeben" : x.alt)) : "", el("div", "nn", (vorher ? "jetzt: " : "") + (x.neu === null ? "nichts angegeben" : x.neu)));
      return d;
    });
  }
  _aendKarte(p) { const n = p.mehr || 0; return el("div", "k", ...this._aenderungen(p.anders || []), n ? el("div", "ae", el("b", "", (p.anders || []).length ? plural(n, "Dazu eine kleinere Angabe", "kleinere Angaben") : plural(n, "Eine kleinere Angabe", "kleinere Angaben"))) : null); }
  _schritte(L) { return el("div", "k", ...L.map(([k, a, b]) => { const i = el("i", "", { ok: "\u2713", wa: "!", aus: "\u2013" }[k] || ""); i.setAttribute("aria-hidden", "true"); return el("div", "sch " + k, i, el("div", "", a, b ? el("small", "", b) : null)); })); }
  _planTitel(p) { const n = p.anders.length + p.mehr; return p.nichts ? "Es \u00e4ndert sich nichts" : p.erst ? "Fertig, jetzt \u00fcbernehmen" : n ? plural(n, "Eine \u00c4nderung", "\u00c4nderungen") + " \u00fcbernehmen?" : "\u00dcbernehmen?"; }
  _planSeite(I, p) {
    if (p.nichts) { I.append(el("p", "ein", "Deine Antworten sind dieselben wie bisher, oder sie \u00e4ndern an deiner Anlage nichts. Du musst nichts \u00fcbernehmen.")); return; }
    if (p.erst || !(p.anders.length + p.mehr)) { const k = el("div", "ein"); k.append(absaetze(p.aendert.join("\n"))); I.append(k); } else I.append(this._aendKarte(p));
    const L = [["", "Die App startet einmal neu", "Das dauert etwa eine Minute."]];
    if (p.kurz.length) L.push(["", plural(p.kurz.length, "Eine Automatik geht", "Automatiken gehen") + " kurz aus", reihung(p.kurz) + ". Danach schaltet die App " + (p.kurz.length > 1 ? "sie" : "das") + " selbst wieder ein. Du musst nichts tun."]);
    if (p.wartet.length) L.push(["", (p.erst ? "Schaltet erst nach dem Test: " : "Bleibt aus bis zum Test: ") + reihung(p.wartet), "Der Weg, \u00fcber den geschaltet wird, ist neu. Du testest ihn danach einmal und schaltest dann die Automatik ein."]);
    I.append(el("h4", "", "Was dabei passiert"), this._schritte(L.map(([, a, b], i) => [String(i + 1), a, b])));
    I.lastChild.classList.add("ohne");
    for (const t of [...p.hinweise.filter((x) => x), p.zusatz].filter(Boolean)) { const k = el("div", /^\s*\u26a0/.test(t) ? "weich vorb" : "ein"); k.append(absaetze(wege(t))); I.append(k); }
    if ((p.gleich || []).length) I.append(el("details", "", el("summary", "", "Das bleibt gleich"), el("p", "ein", reihung(p.gleich) + ".")));
  }
  _lauf(o, n) {   // die Schritte des Uebernehmens, waehrend sie geschehen. n: 1 anhalten, 2 Neustart, 3 wieder an
    const p = o.plan || { anders: [], mehr: 0, kurz: [], wartet: [] }, z = (k) => (k < n ? "ok" : k === n ? "da" : ""), I = this._inhalt, N = p.anders.length + p.mehr;
    if (o.laeuft === n) return;
    o.laeuft = n;
    this._kopfZeile(o.name, ["ok", "da", "", ""]);
    const L = [["ok", o.rueck ? "Der fr\u00fchere Stand liegt bereit" : "Angaben gespeichert", !o.rueck && N && !p.erst ? plural(N, "Eine \u00c4nderung", "\u00c4nderungen") : ""]];
    const ruht = p.kurz.length + p.wartet.length || o.rueck;   // wo gerade nichts schaltet, geht auch nichts aus
    if (ruht) L.push([z(1), n > 1 ? "Automatiken kurz ausgeschaltet" : "Automatiken gehen kurz aus", (p.kurz.length ? reihung(p.kurz) + ". " : "") + "Die Ger\u00e4te laufen solange nach ihrer eigenen Regelung."]);
    L.push([p.erst && n === 1 ? "da" : z(2), "App startet neu", "Etwa eine Minute"]);
    if (ruht) L.push([z(3), "Automatiken gehen von selbst wieder an", p.wartet.length ? "Nur " + reihung(p.wartet) + " wartet auf den Test, den machst du danach einmal." : ""]);
    I.replaceChildren(this._ueber(o.rueck ? "Die App holt den fr\u00fcheren Stand zur\u00fcck" : "Die App \u00fcbernimmt deine \u00c4nderungen"), el("p", "ein", "Du musst nichts tun. Es geht auch weiter, wenn du die Seite schlie\u00dft."), this._schritte(L));
    if (!o.rueck && N && !p.erst) I.append(el("h4", "", "Das \u00e4ndert sich"), this._aendKarte(p));
    this._knoepfe(null, null, n > 1 ? "Zur \u00dcbersicht" : null, () => this._schliessen());
    this._blatt.scrollTop = 0;
    if (n === 1) { clearTimeout(this._lang); const satz = I.children[1]; this._lang = setTimeout(() => { if (this._ort === o && o.laeuft === 1 && satz.isConnected) satz.textContent = "Die App stellt zuerst zur\u00fcck, was sie an deinen Ger\u00e4ten eingestellt hat. Das kann ein paar Minuten dauern, bitte die Seite offen lassen."; }, 15000); }
  }
  async _nachNeustart(o, L) {   // UEBERNOMMEN_V1: "Uebernommen" steht erst da, wenn die App mit den neuen Angaben rechnet und wieder an ist, was dafuer ausging
    this._lauf(o, 2);
    let gut = false;
    for (let ende = Date.now() + NEUSTART_MS; Date.now() < ende;) {
      await new Promise((f) => setTimeout(f, NEUSTART_TAKT));
      if (this._ort !== o || !this.isConnected) return;
      const u = await this._sicher(() => this._ruf("uebersicht"));
      if (this._ort !== o) return;
      if (!u.geraete) continue;
      this._u = u; this._uebersicht();
      if (!u.app || u.startet) continue;
      if (!gut) { gut = true; ende = Math.min(ende, Date.now() + 60000); this._lauf(o, 3); }
      if (!(u.pause || []).some((p) => !p.grund)) break;
    }
    if (!gut) { this._startFehlt(o, L); return; }
    this._hinweise = L; this._startNein = "";
    if (this._u.stand) this._teil("*stand"); else this._schluss(["Die App rechnet jetzt damit.", ...L].join("\n\n"), true, null, null, "\u00dcbernommen");
  }
  _startFehlt(o, L) {
    this._startNein = this._startNein || "Das hat nicht von selbst geklappt. Tippe hier, es dauert etwa eine Minute.";   // auch vorn, bis der Neustart gelingt
    this._kopfZeile(o.name, ["ok", "wa", "", ""]);
    const ruhig = (this._u.pause || []).filter((p) => !p.grund).map((p) => p.name);
    this._inhalt.replaceChildren(this._ueber("Gespeichert, gilt aber noch nicht"), this._karteBauen({ art: "w", titel: "Die App muss einmal neu starten", text: this._startNein + (ruhig.length ? " Bis dahin bleibt aus: " + reihung(ruhig) + "." : ""), knopf: "App jetzt neu starten", tun: () => this._neuStarten(o, L) }, true), ...(L || []).map((t) => { const k = el("div", "ein"); k.append(absaetze(t)); return k; }));
    this._knoepfe(null, null, "Zur \u00dcbersicht", () => this._schliessen());
    this._blatt.scrollTop = 0;
  }
  _startetGerade() { return !!this._u.startet && !this._u.neu && (!this._haengt() || Date.now() - (this._neuUm || 0) < NEUSTART_MS); }   // nach dem \u00dcbernehmen: dass die App jetzt nicht antwortet, ist kein Fehler
  _haengt() { const um = this._u.stand && new Date(this._u.stand.um); return !!this._startNein || !um || Date.now() - um > NEUSTART_MS; }   // seit dem Uebernehmen laengst Zeit fuer den Neustart gewesen
  async _neuStarten(o, L) {   // APP_NEUSTART_V1: der Knopf tut es, niemand muss wissen, wo die App in Home Assistant steht
    if (!o) { this._gang0("Neustart"); o = this._ort; }
    o.laeuft = 0; this._startNein = "";
    this._inhalt.replaceChildren(this._ueber("Die App startet neu"), el("div", "dreh"), el("p", "ein", "Das dauert etwa eine Minute."));
    this._knoepfe();
    const a = await this._sicher(() => this._hass.callWS({ type: K.replace("einrichten_", "app_neustart") }));
    if (this._ort !== o) return;
    if (a.ok) { this._nachNeustart(o, L || []); return; }
    this._startNein = "Von hier aus ging es nicht. \u00d6ffne in Home Assistant \u201eEinstellungen\u201c, dann \u201eApps\u201c, dann \u201eDEWO Energiesteuerung\u201c und tippe dort auf \u201eNeu starten\u201c.";
    this._startFehlt(o, L);
  }
  _gang0(name) { this._ende(); this._ort = { art: "gang", schluessel: "neustart", name, weg: [], von: this._ort && this._ort.art !== "gang" ? this._ort : null, r: null }; this._teile.classList.add("auf"); this._uebersicht(); }
  // VON_VORN_V1 (26.12.2026, Echtfall zweites Haus: nach dem Loeschen der Integration war alles wieder da, einen Knopf gab es nicht): leer beginnen, das laufende Haus bleibt bis zum Uebernehmen
  _frischSeite(I) {
    this._kopfZeile("Einrichtung neu beginnen");
    I.append(this._ueber("Einrichtung neu beginnen"), el("p", "ein", "Du beantwortest alle Fragen noch einmal, ohne deine bisherigen Antworten. Was Home Assistant selbst erkennt, steht als Vorschlag da. Bis du am Ende auf \u201e\u00dcbernehmen\u201c tippst, l\u00e4uft alles weiter wie jetzt. Stimmt nur ein Teil nicht, \u00e4ndere lieber nur diesen."),
      this._schritte([["ok", "Das bleibt", "Ger\u00e4te im Haushalt mit ihren Einstellungen, Zug\u00e4nge und Meldungen"], ["aus", "Das ersetzt du", "Alles \u00fcber dein Haus: Teile, Messwerte, Angaben und Regeln. Was du nicht wieder einrichtest, schaltet die App nach dem \u00dcbernehmen nicht mehr"], ["ok", "Zur\u00fcck geht es auch", "Nach dem \u00dcbernehmen unter \u201eZuletzt \u00fcbernommen\u201c mit \u201eLetzte \u00dcbernahme r\u00fcckg\u00e4ngig machen\u201c"]]),
      this._zweimal(() => { this._vergessen("frisch"); RUHT.spaeter = RUHT.spaeter.filter((x) => x.ort.schluessel !== "frisch"); this._fachSchreiben(); this._gang({ schluessel: "frisch", name: "Einrichtung neu beginnen", art: "haus", frisch: true }); }, "Neu beginnen", "Ja, neu beginnen", "vor"));
  }
  _standSeite(I) {
    const U = this._u, s = U.stand, G = U.geraete, an = G.filter((g) => g.art === "an" && !this._haelt(g)), wartet = G.filter((g) => (g.art === "aus" || this._haelt(g)) && this._autoStand(g)[0] === "fehlt"), aus = G.filter((g) => g.art === "aus" && !wartet.includes(g)), offen = wartet.filter((g) => g.fehlt), nz = U.nur_zeigen && an.length + wartet.length + aus.length > 0;
    this._kopfZeile(s.zurueck ? "R\u00fcckg\u00e4ngig gemacht" : "\u00dcbernommen", nz ? ["ok", "ok", "wa", ""] : offen.length ? (offen[0].fehlt === "an" ? ["ok", "ok", "ok", "wa"] : ["ok", "ok", "wa", ""]) : an.length ? ["ok", "ok", "ok", "ok"] : ["ok", "ok", "aus", "aus"]);
    const neuT = (U.teile || []).find((t) => t.haus.some((i) => U.haus[i].einrichten)), offenT = (U.teile || []).filter((t) => t.zustand === "fehlt" && t !== neuT);   // BWWP_DA_V1, ANGABE_FEHLT_V1: "nichts mehr tun" nur, wenn es stimmt
    I.append(this._ueber((s.zurueck ? "R\u00fcckg\u00e4ngig gemacht " : "\u00dcbernommen ") + this._wann(s.am || s.um)), el("p", "ein", U.startet ? "Die App startet gerade noch neu." : U.wartet ? "Danach hast du noch etwas ge\u00e4ndert, das ist nicht \u00fcbernommen." : s.zurueck ? "Der fr\u00fchere Stand gilt wieder." : nz ? "Die App rechnet mit deinen Angaben. Schalten darf sie noch nicht." : "Die App rechnet mit deinen Angaben." + (offen.length ? " " + plural(offen.length, "Ein Schritt fehlt", "Schritte fehlen") + " noch." : neuT || offenT.length ? "" : " Du musst nichts mehr tun.")));
    if (neuT && !U.startet && !U.wartet) I.append(this._karteBauen({ art: "w", titel: neuT.name + ": noch einrichten", text: "Zeig der App, wor\u00fcber sie das Ger\u00e4t schaltet. Danach steht es im Plan.", knopf: "Jetzt einrichten", tun: () => this._anlegen(U.haus[neuT.haus.find((i) => U.haus[i].einrichten)]) }, true));
    if (offenT.length && !offen.length && !U.startet && !U.wartet) I.append(el("p", "ein", "Noch offen: " + reihung(offenT.map((t) => t.name + " (" + t.wort + ")")) + ". Das steht vorn unter \u201eDein Haus\u201c."));
    if (offen.length) { const g = offen[0], [wort, was] = SCHRITT[g.fehlt]; I.append(this._karteBauen({ art: "w", titel: g.name + ": " + FEHLT[g.fehlt], text: was.replace("X", g.name), knopf: wort, tun: () => this._naechster(g) }, true)); }
    else if (nz && !U.startet && !U.wartet) I.append(this._karteBauen(this._nzKarte(), true));
    const L = [], N = (A) => reihung(A.map((g) => g.name));
    if (an.length) L.push(nz ? ["aus", plural(an.length, "Eine Automatik ist", "Automatiken sind") + " eingeschaltet und wartet auf \u201eAb jetzt stellen\u201c".replace("wartet", an.length > 1 ? "warten" : "wartet"), N(an)] : ["ok", plural(an.length, "Eine Automatik l\u00e4uft", "Automatiken laufen"), N(an)]);
    if (wartet.length) L.push(["wa", plural(wartet.length, "Eine Automatik wartet", "Automatiken warten"), wartet.map((g) => g.name + ": " + this._autoStand(g)[1]).join(", ")]);
    const hand = nz ? [] : aus.filter((g) => g.hand), rest = aus.filter((g) => !hand.includes(g));
    if (hand.length) L.push(["aus", plural(hand.length, "Eine Automatik hast", "Automatiken hast") + " du ausgeschaltet", N(hand)]);
    if (rest.length) L.push(["aus", plural(rest.length, "Eine Automatik ist", "Automatiken sind") + (nz ? " noch aus" : " aus wie vorher"), N(rest)]);
    if (L.length) I.append(el("h4", "", "So steht es"), this._schritte(L), knopf("link", () => this._teil("*autos"), "Alle Automatiken mit Schalter"));
    for (const t of (this._hinweise || []).filter((x, i, A) => A.indexOf(x) === i && !(neuT && /Danach noch unter/.test(x) && !/,/.test(x)) && !(nz && /^\s*(Die App zeigt erst einmal nur an|Hier plant und zeigt)/.test(x)))) { const k = el("div", /^\s*\u26a0/.test(t) ? "weich vorb" : "ein"); k.append(absaetze(wege(t))); I.append(k); }
    if (s.erst) {   // was nur im Bild steht, rechnet nicht mit
      const A = (s.anders || []).filter((x) => x.art === "teil"), nur = (x) => U.haus.some((h) => h.platz === x.platz && !h.werte.length && (h.grund || h.einrichten)), ww = (x) => U.haus.some((h) => h.platz === x.platz && WW_WP(h)), N = (L) => reihung(L.map((x) => x.teil)) + ".";
      I.append(el("h4", "", "Damit rechnet die App jetzt"), el("p", "ein", N(A.filter((x) => !nur(x)))));
      const B = A.filter((x) => nur(x) && !ww(x));
      if (B.length) I.append(el("p", "ein", "Dazu im Bild deines Hauses, ohne Plan: " + N(B)));
    }
    else if ((s.anders || []).length || s.mehr) I.append(el("h4", "", "Das hat sich ge\u00e4ndert"), this._aendKarte(s));
    else if (s.anders) I.append(el("p", "ein", "An deinen Angaben hat sich dabei nichts ge\u00e4ndert."));
    if ((s.gleich || []).length) I.append(el("details", "", el("summary", "", "Gleich geblieben"), el("p", "ein", reihung(s.gleich) + ".")));
    if (!s.zurueck && !s.anders) I.append(el("p", "ein", "Was sich dabei ge\u00e4ndert hat, ist nicht aufgeschrieben. Ab dem n\u00e4chsten \u00dcbernehmen steht es hier."));
    const rueck = !U.wartet && !s.zurueck && (U.mehr || []).find((m) => m.id === "uebernehmen");
    if (rueck) { const t = "Letzte \u00dcbernahme r\u00fcckg\u00e4ngig machen"; I.append(knopf("link", () => this._gang({ schluessel: "uebernehmen", name: t, art: "opt", pfad: rueck.pfad, rueck: true }), t)); }
  }
  _zumPlan() {
    history.pushState(null, "", "/" + (((this._panel || {}).config || {}).zurueck || "energiesteuerung"));
    window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
  }
  // NUR_ZEIGEN_V1: die App plant und zeigt nur, bis jemand sie stellen laesst -- vorher geht auch kein Schalt-Test
  _nzDanach() {
    const L = this._u.schaltet;
    return !L ? "Danach schaltet sie alle eingeschalteten Ger\u00e4te nach Plan." : L.length ? "Danach schaltet sie nach Plan: " + L.join(", ") + "." : "Danach pr\u00fcfst du jedes Ger\u00e4t einmal mit dem Schalt-Test und schaltest es ein.";
  }
  async _stellen() {   // -> true, wenn die App ab jetzt stellen darf
    const a = await this._hass.callWS({ type: K.replace("einrichten_", "not_aus_aufheben"), bereich: "nur_zeigen" }).catch((x) => ({ ok: false, grund: x && x.message }));
    const gut = !!a && a.ok !== false;
    this._nzNein = gut ? "" : "Das hat nicht geklappt" + (a && a.grund ? ": " + String(a.grund).replace(/\.?$/, ".") : ".");
    await this._ruf("uebersicht").then((u) => { if (!u.weg) this._u = u; }).catch(() => {});
    if (gut) this._u.nur_zeigen = false;
    if (this.isConnected) this._uebersicht();
    return gut;
  }
  _entwurfWeg() { return this._zweimal(() => this._ruf("entwurf_weg").catch(() => {}).then(() => { if (this._ort && this._ort.schluessel === "uebernehmen") this._zurUebersicht(); else this._holen(); })); }

  _geraet(g, gut) {
    if (g.art === "messen" && g.ding) this._gang({ schluessel: "g|" + g.ding, geraet: g.id, name: g.name, art: "neu", pfad: [{ [FRAGE]: g.ding }], leiste: true, gelernt: g.gelernt, vorbei: ["user"] });
    else this._gang({ schluessel: "a|" + g.id, geraet: g.id, name: g.name, art: "opt", pfad: [{ next_step_id: "geraete" }, { [FRAGE]: g.id }].concat(g.test === "laeuft" ? [{ next_step_id: "test_ansehen" }] : []), leiste: false, drei: g.art === "aus" && g.test === "laeuft", gelernt: g.gelernt, gut });   // laeuft der Schalt-Test, geht es gleich zu ihm; ist er inzwischen fertig, zu seinem Ergebnis und nicht zur Frage, ob er starten soll
  }

  _vorausOffen(g) { return !!g.voraus_fehlt && !g.angehalten && !g.steht && !g.hand && g.test !== "laeuft" && !(this._u.pause || []).some((x) => x.id === g.id); }   // wie teile.py: Dringenderes und Gewolltes geht vor
  _voraus(g, geht) {   // VORAUS_FEHLT_V1: gleich zur Seite des Speichers; ein eingeschaltetes Geraet aendert die App nie, dort fuehrt der Weg ueber sein Menue
    if (g.art === "an" && !geht) { this._geraet(g); return; }
    this._gang({ schluessel: "a|" + g.id, geraet: g.id, name: g.name, art: "opt", pfad: [{ next_step_id: "geraete" }, { [FRAGE]: g.id }, ...VORAUS], gelernt: g.gelernt });
  }

  _uebernehmen(name, erst) { this._gang({ schluessel: "uebernehmen", name, art: "opt", erst, pfad: [{ next_step_id: "uebernehmen" }] }); }

  _anlegen(h) { this._gang({ schluessel: "neu|" + h.platz, name: h.name, art: "neu", pfad: [], teil: h.einrichten, leiste: true }); }   // BWWP_DA_V1
  _naechster(g) {   // der eine Schritt, der diesem Geraet fehlt, ohne Umweg ueber sein Menue
    if (g.fehlt === "programm") { this._geraet(g); return; }
    this._gang({ schluessel: "a|" + g.id, geraet: g.id, name: g.name, art: "opt", pfad: [{ next_step_id: "geraete" }, { [FRAGE]: g.id }, { next_step_id: g.fehlt === "an" ? "scharf_an" : "stellweg_test" }], gelernt: g.gelernt, drei: true });
  }

  _erst() { this._gang({ schluessel: "erst", name: "Einrichtung", art: "haus" }); }

  _leer() {
    this._teile.classList.remove("auf");
    this._kopf.replaceChildren(el("div", "", el("strong", "", "Einrichtung")));
    const wartet = this._u && this._u.wartet, liegt = RUHT.spaeter.find((x) => x.ort.schluessel === "erst");
    if (!wartet && liegt && this._u && this._u.neu) { this._inhalt.replaceChildren(this._ueber("Einrichtung angefangen"), el("p", "ein", "Deine Antworten liegen noch bereit.")); this._knoepfe(null, null, "Weitermachen", () => this._erst()); return; }
    if (wartet) { this._inhalt.replaceChildren(this._ueber("Noch nicht \u00fcbernommen"), el("p", "ein", "Deine Antworten sind gespeichert. Die App rechnet erst damit, wenn du sie \u00fcbernimmst.")); this._knoepfe(null, null, "\u00dcbernehmen", () => this._uebernehmen("\u00dcbernehmen")); return; }
    this._inhalt.replaceChildren(...(this._u && this._u.neu ? [this._ueber("Hier geht es los"), el("p", "ein", "Die App sucht in Home Assistant nach allem, was sie kennt, und du best\u00e4tigst es Seite f\u00fcr Seite.")] : [this._ueber("Dein Haus"), el("p", "ein", "Links stehen die Teile deiner Anlage in Gruppen. Tippe eine Gruppe an, dann den Teil, den du ansehen oder \u00e4ndern willst."), ...this._legende()]));
    this._knoepfe(null, null, this._u && this._u.neu ? "Einrichtung beginnen" : null, () => this._erst());
  }

  _zurUebersicht() {
    this._ziel = null;   // wer selbst weitergegangen ist, springt nicht mehr zur Kachel
    clearTimeout(this._uhr);
    this._ende();
    this._ort = null; this._lebt();
    try { sessionStorage.removeItem(TEIL); } catch (x) { /* war nie da */ }
    this._holen().then(() => { if (!this._ort && this._u.wartet) this._nav.scrollTop = 0; });
    this._leer(); this._uebersicht();
  }

  // ---------------------------------------------------------------- die Messwerte eines Teils: was ist angeschlossen, stimmt es?
  _haus(i, meldung, teil) {
    this._ende();
    const h = this._u.haus[i];
    if (!h) { this._zurUebersicht(); return; }   // die Uebersicht hat sich inzwischen geaendert
    const t = (this._u.teile || []).find((x) => x.haus.includes(i));
    this._ort = { art: "haus", i, teil: teil || t && t.id };
    try { sessionStorage.setItem(TEIL, "=" + h.platz); } catch (x) { /* ohne Ablage beginnt das Neuladen vorn */ }
    this._teile.classList.add("auf");
    this._uebersicht();
    this._kopfZeile(h.name);
    const I = this._inhalt;
    if (!h.werte.length) I.replaceChildren(this._ueber("Nur angezeigt"), el("div", "ein", el("p", "", "\u201e" + h.name + "\u201c steht im Bild deines Hauses. Die App plant und schaltet hier nichts" + (h.grund ? ": " + h.grund + "." : "."))));
    else I.replaceChildren(this._ueber("Stimmen diese Werte?"), el("div", "ein", el("p", "", "Das hat die App f\u00fcr \u201e" + h.name + "\u201c verbunden, mit dem Wert von jetzt. Stimmt etwas nicht, tippe auf \u201e\u00c4ndern\u201c.")));
    if (meldung) I.append(el("div", "gut", el("p", "", meldung)));
    const vorn = new Set(h.werte.map((w) => w.name.split(": ")[0]));   // "Strompreis: Jetzt" bleibt ganz, wenn der Teil noch anderes misst
    const hoehe = (w) => { const m = /(oben|Mitte|unten)\b/.exec(w.name); return m ? ["oben", "Mitte", "unten"].indexOf(m[1]) : 3; };   // von oben nach unten, wie im Speicher
    const kurz = (n0) => { let n = n0; for (const [a, b] of ANDERS) n = n.replace(a, b); const j = vorn.size === 1 ? n.indexOf(": ") : -1; return j > 0 ? n.slice(j + 2, j + 3).toUpperCase() + n.slice(j + 3) : n; };
    for (const w of h.werte.slice().sort((a, b) => b.da - a.da || hoehe(a) - hoehe(b))) {
      const tausch = knopf("link", () => this._wertAendern(i, w), w.da ? "\u00c4ndern" : "Angeben");
      tausch.setAttribute("aria-label", kurz(w.name) + (w.da ? " \u00e4ndern" : " angeben"));
      const ids = w.ids || [], k = el("div", "k"), wert = (e) => { const v = el("span", "wert"); v.dataset.e = e; if (((w.tag_aus || {})[e] || {}).tag) v.wartet = () => this._wartet(w, e); const a = this._hass.states[e]; if (/(_pct|soc)$/.test(w.rolle) && a && isFinite(+a.state) && !(a.attributes || {}).unit_of_measurement) v.dataset.mit = "\u00a0%"; return v; };
      const von = (e) => ((w.tag_aus || {})[e] || {}).name || (((this._hass.states[e] || {}).attributes || {}).friendly_name || e), vl = (e) => (ENTITY.test(e) && this._hass.states[e] ? knopf("link klein", () => this._verlauf(e), "Verlauf ansehen") : null);
      k.append(el("div", "z", el("span", "txt", el("b", "", kurz(w.name)), ids.length > 1 ? null : el("small", "", w.da ? von(ids[0]) : "nicht angegeben"), ids.length === 1 ? vl(ids[0]) : null), el("span", "rechts", ids.length === 1 ? wert(ids[0]) : null, tausch)));
      if (ids.length > 1) for (const e of ids) k.append(el("div", "sz", el("small", "", von(e), " ", vl(e)), wert(e)));
      for (const e of w.gesamt || []) k.append(el("div", "weich", el("p", "", "\u201e" + von(e) + "\u201c z\u00e4hlt alles seit der Inbetriebnahme. Tippe auf \u201e\u00c4ndern\u201c und dort auf den Knopf unten, dann steht hier der Wert von heute.")));   // PV_KLAR_V1
      for (const e of ids) if ((w.tag_aus || {})[e]) k.append(el("small", "", (ids.length > 1 ? von(e) + ": " : "") + w.tag_aus[e].satz));   // PV_KLAR_V1
      for (const e of ids) if (((w.tag_aus || {})[e] || {}).tag) { const m = el("small", "", "Der erste Wert kommt, sobald \u201e" + von(e) + "\u201c weiterz\u00e4hlt, sp\u00e4testens um Mitternacht."); m.dataset.wartet = 1; m.wartet = () => this._wartet(w, e); k.append(m); }
      I.append(k);
    }
    this._jetztWerte();
    if (this._ort.teil) this._knoepfe("Zur\u00fcck", () => this._zurueck(), null); else this._knoepfe("Zur \u00dcbersicht", () => this._zurUebersicht());
  }

  // ein neuer Tageszaehler hat in Home Assistant keinen Wert, bis sein Zaehler sich das erste Mal bewegt: kein Fehler. Liefert der Zaehler selbst nichts, ist es einer
  _wartet(w, e) { return !!((w.tag_aus || {})[e] || {}).tag && (this._hass.states[e] || {}).state === "unknown" && (w.tag_aus[e].aus || []).every((q) => isFinite(parseFloat((this._hass.states[q] || {}).state))); }

  _wertAendern(i, w) { this._gang({ schluessel: "w|" + w.rolle, name: this._u.haus[i].name, art: "opt", haus: i, platz: this._u.haus[i].platz, pfad: [{ next_step_id: "anlage" }, { next_step_id: "anlage_wert" }, { wert: w.rolle }] }); }

  // ---------------------------------------------------------------- ein Gang durch die Seiten
  async _gang(g) {
    this._ende(); this._lebt();
    const liegt = RUHT.spaeter.find((x) => x.ort.schluessel === g.schluessel);   // hier wurde schon etwas angefangen: dort geht es weiter, egal ueber welchen Knopf
    if (liegt && !g.wiederAn && !g.warAn && await this._weitermachen(liegt)) return;
    if (liegt) { RUHT.spaeter = RUHT.spaeter.filter((x) => x !== liegt); this._fachSchreiben(); }
    clearTimeout(this._uhr);
    this._ort = Object.assign({ art: "gang", weg: [], von: this._ort && this._ort.art === "gang" ? this._ort.von : this._ort }, g, { ruf: g.art, art: "gang" });
    const o = this._ort;
    this._teile.classList.add("auf");
    this._spur();
    this._uebersicht();
    this._kopfZeile(o.name);
    this._warten();
    if (o.geraet) await this._ruf("uebersicht").then((u) => { if (!u.weg && u.geraete) this._u = u; }).catch(() => {});   // am Rechner steht die Liste lange da: Test und Schalten koennen inzwischen anders sein
    if (this._ort !== o) return;
    let r = await this._sicher(() => this._ruf("beginnen", Object.assign({ art: o.ruf, pfad: o.pfad || [] }, o.teil ? { teil: o.teil } : {}, o.frisch ? { von_vorn: true } : {})));
    if (this._ort !== o) { if (r && r.sitzung && !r.ende) this._ruf("ende", { sitzung: r.sitzung }).catch(() => {}); return; }
    // steht die Antwort bei einem bekannten Geraet schon fest (was ist es?), geht es gleich zur ersten echten Frage; Zurueck fuehrt trotzdem hin
    while (r && r.art === "form" && (o.vorbei || []).includes(r.schritt) && r.felder.every((f) => !leer(vorgabe(f)))) {
      o.weg.push(r.schritt); o.vorbei = o.vorbei.filter((x) => x !== r.schritt);
      const n = await this._sicher(() => this._ruf("weiter", { sitzung: r.sitzung, werte: this._vorwerte(r.felder) }));
      if (this._ort !== o) return;
      if (!n) break;
      r = n;
    }
    this._zeigen(r);
  }

  _vorwerte(F) { const W = {}; for (const f of F) { const v = vorgabe(f); if (!leer(v)) W[f.name] = v; } return W; }

  async _sicher(tun) {
    try { return await tun(); } catch (x) { return { art: "stumm", text: "Home Assistant hat gerade nicht geantwortet. Bitte noch einmal versuchen." }; }
  }

  _ende() {
    const o = this._ort;
    if (o && o.art === "gang" && o.r && o.r.sitzung && !o.r.ende) this._ruf("ende", { sitzung: o.r.sitzung }).catch(() => {});
    if (o) o.r = null;
  }

  _zeigen(r, meldung) {
    this._dazu = r.dazu || {};
    const o = this._ort;
    clearTimeout(this._uhr);
    if (r.art === "stumm") { if (o.r && o.r.art !== "stumm") { o.unklar = true; this._zeigen(o.r, r.text); return; } o.r = null; this._schluss(r.text, false); return; }
    if (r.art === "weg") { const war = o.r; o.r = null; if (war) this._nochEinmal(o, r.text); else this._schluss(r.text, false); return; }
    if (r.art === "ungueltig") {
      if (!o.r) { this._schluss("Die App bietet das gerade nicht an. Bitte gleich noch einmal versuchen.", false); return; }
      const s = Object.assign({}, o.r, { fehler: {} });
      for (const k of Object.keys(r.fehler)) s.fehler[k] = "Diese Angabe passt hier nicht. Bitte noch einmal w\u00e4hlen.";
      this._zeigen(s); return;
    }
    const neu = !o.r || blatt(o.r) !== blatt(r) || o.r.art !== r.art;
    o.r = r;
    if (r.ende) { this._fertig(r); return; }
    if (o.weg[o.weg.length - 1] !== r.schritt) o.weg.push(r.schritt);
    if (r.schritt === "test_ergebnis" && o.lief && !o.vonselbst && this._etappe(o) >= 0 && (r.wahl || []).some((w) => w.id === "scharf_an")) {   // EIN_ABSCHLUSS_V1: bestanden ist kein Abschluss, das Einschalten kommt gleich danach
      o.vonselbst = true; this._felder = [];
      const offen = (r.text || "").split(/\n\s*\n/).filter((z) => !/^\s*(\*\*[^*\n]+\*\*\s*$|\S*\s*\**Bestanden|Gilt bis|Jetzt kannst du|\*\*Einzelheiten|[|]|<)/.test(z) && !/[\u2713\u25cb\u2705\u2611]/.test(z) && z.trim() !== "Einzelheiten");   // was der Test nicht pruefen konnte, muss hier stehen
      o.gut = "Schalt-Test bestanden."; o.vorbehalt = offen.join("\n\n");
      this._nachsehen(); this._weiter({ next_step_id: "scharf_an" });
      return;
    }
    if (r.schritt === "modus") o.empfiehlt = false;
    if (r.schritt === "satz") o.empfiehlt = /du startest/.test(JSON.stringify(r.kurz || []));
    if (r.schritt === "bild" && leer(vorgabe(r.felder[0])) && opt(r.felder[0]).some((x) => x.value === "ja")) r.felder[0].default = "ja";   // "Weiter" heisst hier: ja
    const I = this._inhalt, oben = this._blatt.scrollTop;
    if (r.schritt === "abschluss") this._danach = (r.text || "").split("\n").filter((z) => /^\*\*Danach noch unter/.test(z));   // steht auf der letzten Seite noch einmal
    const amGeraet = r.art === "menu" && r.schritt === "geraet";
    if (amGeraet) o.beruehrt = false;
    if (neu && r.schritt === "test_ergebnis") this._nachsehen();   // links und auf der Geraeteseite gilt der Test sofort
    const zeit = r.art === "form" && r.schritt === "ziel" && r.felder.some((f) => /^Fertig bis/.test(f.titel));
    const thema = r.schritt === "haus" && /^\s*\*\*([^*\n]+)\*\*\s*$/m.exec(r.text || "");   // je Seite ein Thema: es ist die Ueberschrift
    if (thema) r = Object.assign({}, r, { titel: thema[1], text: r.text.replace(thema[0], "").replace("Noch ist nichts eingerichtet \u2013 hier geht es los.", "").replace("Danach zeigen wir dir dein Haus als Bild.", "").replace(r.zurueck || o.teil ? /Dein Haus in ein paar kurzen Fragen, am Ende siehst du es als Bild\.\s*/ : "\0", "") });
    if (r.schritt !== "uebernehmen") o.laeuft = 0;
    const P = r.schritt === "uebernehmen" && !o.rueck && r.plan || null;
    if (P) { o.plan = P; o.laeuft = 0; r = Object.assign({}, r, { text: "" }); }
    const beim = beimTeil(o);
    if (beim) r = Object.assign({}, r, { text: (r.text || "").replace("Diese Fragen gelten f\u00fcr das ganze Haus.", "").replace(/\*\*Beim jeweiligen Teil oder [^*]*\*\*/, "").trim() });
    const titel = P ? this._planTitel(P) : r.schritt === "uebernehmen" ? (o.erst ? "Fertig, jetzt \u00fcbernehmen" : "\u00dcbernehmen") : r.schritt === "satz" && o.schluessel.startsWith("a|") ? "Werte \u00e4ndern" : zeit ? "Bis wann soll es fertig sein?" : amGeraet ? o.name : r.schritt === "schalten" && r.felder.length === 1 && /^Leistungsmessung/.test(r.felder[0].titel) ? "Misst ein Stecker mit?" : beim ? BEIM[beim] : TITEL[r.schritt] || ohneBild(r.titel);
    { const m = /^\s*([^.\n]{3,40})\. (?=\S)/.exec(r.text || ""); if (m && titel && titel.endsWith(": " + m[1])) r = Object.assign({}, r, { text: r.text.slice(m[0].length) }); }   // die Ueberschrift sagt es schon
    this._kopfZeile(o.name);
    const schrift = /(\d+)\D+(\d+)\D+(\d+)/.exec(getComputedStyle(this._blatt).color);
    I.classList.toggle("nacht", !!schrift && +schrift[1] + +schrift[2] + +schrift[3] > 420);
    I.replaceChildren(this._ueber(titel || o.name));
    const nein = meldung || r.abgelehnt || (r.fehler || {}).base;
    const frageOffen = r.art === "form" && !neu && /jede Frage/.test((r.fehler || {}).base || "") && !meldung && !r.abgelehnt;   // das steht gleich an der Frage selbst
    const leereFelder = () => this._felder.filter((f) => leer(f.wert()) && f.fehler && (f.f.selector && f.f.selector.select ? opt(f.f).length : r.schritt === "bild_fehlt"));
    if (nein && !frageOffen) { const n = el("div", "nein"); n.setAttribute("role", "alert"); n.append(absaetze(nein)); I.append(n); }
    if (o.gut) { const k = el("div", "gut"); k.append(absaetze(o.gut)); I.append(k); o.gut = ""; }
    if (["scharf_an", "geraet"].includes(r.schritt)) {   // was der bestandene Test nicht pruefen konnte, steht da, bis das Geraet an ist: auch nach dem Neuladen und beim Weitermachen
      const g = this._u && this._u.geraete.find((x) => x.id === o.geraet), v = o.vorbehalt || (g && g.art === "aus" && g.offen);
      if (v) { const k = el("div", "weich vorb"); k.append(absaetze(v)); I.append(k); }
    }
    const ein = el("div", "ein");
    if (amGeraet) r = Object.assign({}, r, { text: String(r.text || "").replace(o.name + " \u00b7 ", "").replace(/^./, (x) => x.toUpperCase()) });
    ein.append(absaetze(TEXT[r.schritt] || (zeit ? "Die App sucht davor die g\u00fcnstigste Zeit. Es z\u00e4hlt, wann du das Ger\u00e4t startbereit machst." : "") || verteilen(r.text, r.felder).split(/\n\s*\n/).filter((x) => !/^(Vorgew\u00e4hlt:|Neu konfigurieren:)/.test(x.trim())).join("\n\n")
      .replace("unter Konfigurieren \u2192 Ger\u00e4te einschaltest", "danach hier einschaltest").replace(/\*\*Schritt \d+ von \d+\*\*\s*[\u25cf\u25cb]*\s*/, "").replace(/\s*Zum Suchen ins Feld tippen\./, "").replace(/\s*\((\u00fcberall ist schon etwas vorgew\u00e4hlt|ohne Vorwahl: \d+ Fragen?)\)/, "").replace(/ {2,}/g, " ")));
    if (r.preisbild) { const p = [...ein.children].find((x) => /Strompreis holt die App/.test(x.textContent)); if (p) p.after(this._preisbild(r.preisbild)); }
    const ez = [...ein.children].find((p) => p.textContent.trim() === "Einzelheiten");
    if (ez) { const d = el("details", "", el("summary", "", "Einzelheiten")); while (ez.nextSibling) d.append(ez.nextSibling); ez.replaceWith(d); }
    const ps = [...ein.children];
    if (r.art === "form" && !["satz", "bild", "abschluss", "stellweg_test", "evcc"].includes(r.schritt) && (r.schritt !== "uebernehmen" || o.erst) && !Object.keys(r.fehler || {}).length && ein.textContent.length > 230) {   // der Anfang reicht meist
      const p1 = ps[0], j = p1.tagName === "P" && p1.children.length === 0 ? p1.textContent.search(/[.!?] (?=[A-Z\u00c4\u00d6\u00dc\u201e])/) : -1, rest = el("div");
      if (j > 0 && p1.textContent.length > 230) { rest.append(el("p", "", p1.textContent.slice(j + 2))); p1.textContent = p1.textContent.slice(0, j + 1); }
      rest.append(...ps.slice(r.schritt === "preis_app" || /:$/.test(p1.textContent.trim()) ? 2 : 1)); rest.hidden = true;   // dort sagt erst der zweite Absatz, was einzutragen ist. LISTE_DAZU_V1: nach einem Doppelpunkt ("Das \u00e4ndert sich:") bleibt die Liste stehen
      const b = knopf("link", () => { rest.hidden = !rest.hidden; b.textContent = rest.hidden ? "Mehr dazu" : "Weniger"; }, "Mehr dazu");
      ein.append(b, rest);
      const L = [...rest.children];   // WARNUNG_OFFEN_V1: was zu tun ist, steht nie hinter "Mehr dazu"; endet die Warnung auf einen Doppelpunkt, bleibt ihre Liste dabei
      L.forEach((p, k) => { if (/^Achtung:/.test(p.textContent.trim())) { b.before(p); if (/:$/.test(p.textContent.trim()) && L[k + 1]) b.before(L[k + 1]); } });
      if (!rest.childNodes.length) b.remove();
    }
    if (r.schritt === "satz" && !nein) {   // eine kurze Liste oder ein Satz reicht
      if ((r.kurz || []).length) ein.replaceChildren(); else ein.replaceChildren(...[...ein.children].slice(0, 1));
    }
    if (ein.childNodes.length) I.append(ein);
    if (P) this._planSeite(I, P);
    this._felder = [];
    if (r.art === "form") this._form(r);
    else if (r.art === "menu") this._menue(r);
    else if (r.art === "progress") { if (r.schritt === "test_lauf") o.lief = true; this._laeuft(r, neu); }
    if (r.schritt === "anlage_entity" && neu && this._felder.length === 1 && this._felder[0].ort.oeffnen) this._felder[0].ort.oeffnen();   // "Aendern" war schon gedrueckt
    if (neu) { this._blatt.scrollTop = 0; this._inhalt.querySelector("h3").focus({ preventScroll: true }); } else this._blatt.scrollTop = nein && !frageOffen ? 0 : oben;
    if (r.art === "form" && !neu && /jede Frage/.test((r.fehler || {}).base || "")) {   // sagen, welche Frage gemeint ist, und hinblaettern
      const L = leereFelder();
      for (const f of L) f.fehler((f.f.selector.select || {}).multiple ? "Bitte mindestens eins ankreuzen." : "Hier fehlt noch deine Antwort.");
      if (L.length) this._hin(L[0]);
    } else if (r.art === "form" && !neu && !nein) { const x = this._felder.find((f) => f.hart || (r.fehler || {})[f.f.name]); if (x) this._hin(x); }
    this._jetztWerte();
  }

  _hin(x) { const d = x.ort.closest("details"); if (d) d.open = true; (x.ort.querySelector(".rott") || x.ort).scrollIntoView({ block: "center" }); }   // zum Satz, der sagt, was fehlt

  _ueber(t) { const h = el("h3", "", t); h.tabIndex = -1; return h; }

  _weg4(Z) {   // Z: je Etappe ok (getan) | da (jetzt) | wa (hier fehlt etwas) | aus | "" (kommt noch)
    const ol = el("ol", "weg"), wort = { ok: "erledigt", da: "jetzt", wa: "hier fehlt etwas", aus: "ausgeschaltet", "": "kommt noch" };
    ol.setAttribute("aria-label", "Fortschritt");
    WEG4.forEach((n, k) => { const li = el("li", Z[k], el("i", "", { ok: "\u2713", wa: "!", aus: "\u2013" }[Z[k]] || String(k + 1)), n); li.setAttribute("aria-label", n + ": " + wort[Z[k]]); if (Z[k] === "da" || Z[k] === "wa") li.setAttribute("aria-current", "step"); ol.append(li); });
    return ol;
  }
  _kopfZeile(name, weg) {
    const o = this._ort, z = el("div", "", el("strong", "", name));
    if (o && o.art === "gang") z.append(knopf("link", () => this._darf(() => this._schliessen()), "Schlie\u00dfen"));
    this._kopf.replaceChildren(z);
    if (weg) { this._kopf.append(this._weg4(weg)); return; }
    if (o && o.schluessel === "uebernehmen" && !o.rueck) { this._kopf.append(this._weg4(["ok", "da", "", ""])); return; }
    if (o && o.art === "gang" && o.ruf === "haus" && o.r) {
      this._kopf.append(this._weg4(["da", "", "", ""]));
      const i = o.teil ? -1 : ETAPPEN.findIndex((x) => x[1].includes(o.r.schritt));
      if (i >= 0) o.etappe = i;
      const [nr, n] = i >= 0 && o.r.seite || [], jetzt = o.etappe || 0;   // FORTSCHRITT_V1: wie weit man in dieser Etappe ist und was danach kommt
      if (n) {
        const bk = el("div", "balken");
        bk.setAttribute("aria-hidden", "true");
        ETAPPEN.forEach((_, k) => { const b = el("i", k < jetzt ? "an" : ""); if (k === jetzt) b.style.background = "linear-gradient(to right,var(--pri) " + Math.round(100 * nr / n) + "%,var(--line) 0)"; bk.append(b); });
        this._kopf.append(bk, el("div", "wo", ETAPPEN[jetzt][0] + ": " + (n === 1 ? "nur diese Seite" : "Seite " + nr + (o.r.schritt === "haus" ? " von etwa " : " von ") + n) + (ETAPPEN[jetzt + 1] ? ", danach: " + ETAPPEN[jetzt + 1][0] : this._u && this._u.fest ? "" : ", danach: \u00dcbernehmen")));
      }
      return;
    }
    const w3 = this._etappe(o);
    if (w3 >= 0) this._kopf.append(this._weg4(WEG4.map((_, k) => (k < w3 ? "ok" : k === w3 ? "da" : ""))));
    const st = o && o.r && /\*\*Schritt (\d+) von (\d+)\*\*/.exec(o.r.text || "");
    if (st) {
      const bk = el("div", "balken");
      bk.setAttribute("role", "img"); bk.setAttribute("aria-label", "Schritt " + st[1] + " von " + st[2]);
      for (let i = 1; i <= +st[2]; i++) bk.append(el("i", i <= +st[1] ? "an" : ""));
      z.insertBefore(el("small", "m", st[1] + " von " + st[2]), z.children[1] || null);
      this._kopf.append(bk);
    }
    if (!o || !o.leiste) return;
    const da = o.r ? o.r.schritt : null, war = o.weg, L = LEISTE.slice();
    if (da === "programm" || war.includes("programm")) L.splice(3, 0, "programm");
    if (WASSER.includes(da) || WASSER.some((x) => war.includes(x))) L.splice(L.indexOf("ziel"), 1, ...WASSER);   // WARMWASSER_PLAN_V1: der Speicher fragt statt nach dem Ziel nach sich selbst
    for (const x of ["woraus", "schutz"]) if (war.includes(x)) L.splice(L.length - 1, 0, x);
    if (da && !L.includes(da)) return;   // eine Seite ausserhalb der Leiste (welches Geraet?)
    for (const x of L.slice(0, Math.max(L.indexOf(da), 0))) if (!war.includes(x)) L.splice(L.indexOf(x), 1);   // was schon feststand, wurde nicht gefragt
    const ol = el("ol", w3 >= 0 ? "klein" : ""), jetzt = L.indexOf(da);
    L.forEach((x, i) => {
      const b = knopf(i === jetzt ? "da" : i < jetzt ? "war" : "", () => this._zuSchritt(x), NAME[x] || x);
      b.disabled = !(i < jetzt && war.includes(x));
      if (i === jetzt) b.setAttribute("aria-current", "step");
      ol.append(el("li", "", b));
    });
    this._kopf.append(ol);
  }

  // EIN_ABSCHLUSS_V1 -> 0..3: die Etappe aus WEG4, in der dieses Geraet gerade ist, 4: alles getan, -1: hier gibt es keine (kein Geraet, laeuft schon, oder die App empfiehlt nur)
  _etappe(o) {
    if (!o || o.art !== "gang" || o.empfiehlt) return -1;
    if (o.istAn || o.r && o.r.laeuft) return 4;   // WEG_FERTIG_V1: Test bestanden und die Automatik ist an -- hier ist nichts mehr zu tun
    if (o.leiste) return o.r && o.r.schritt === "satz" ? 1 : 0;
    const g = o.geraet && this._u && this._u.geraete.find((x) => x.id === o.geraet), s = o.r && !o.r.ende ? o.r.schritt : null;
    if (!g || g.art === "an" && !o.drei || !(o.drei || g.fehlt || o.warAn)) return -1;
    o.drei = true;
    return s === "scharf_an" ? 3 : s === "test_ergebnis" && (o.r.wahl || []).some((w) => w.id === "scharf_an") ? 3 : ["stellweg_test", "test_lauf", "test_ergebnis"].includes(s) ? 2 : s === "geraet" || !s ? (g.test === "bestanden" ? 3 : g.fehlt === "programm" ? 0 : 2) : s === "satz" ? 1 : NAME[s] || s === "aendern" ? 0 : -1;
  }
  _knoepfe(zurueck, tunZ, weiter, tunW, um = Date.now()) {
    this._frage = null; this._lange = false; this._rausName();
    clearTimeout(this._spurUhr); this._spurUhr = setTimeout(() => this._spur());
    this._fuss.replaceChildren();
    const einmal = (tun) => () => { if (Date.now() - um > DOPPEL_MS) tun(); };   // der zweite Klick eines Doppelklicks gilt nicht der naechsten Seite
    if (zurueck) this._fuss.append(knopf("", einmal(tunZ), zurueck));
    if (weiter) this._fuss.append(knopf("vor", einmal(tunW), weiter));
  }
  _warten(text) {
    if (this._ort.sendet) { this._ort.sendet = false; this._lauf(this._ort, 1); return; }   // ab hier zeigt die Seite die Schritte des Uebernehmens
    for (const b of this._fuss.children) b.disabled = true;
    clearTimeout(this._lang);
    const f = this._fuss.lastChild;
    if (this._ort.r && f) this._lang = setTimeout(() => { if (f.isConnected && f.disabled) f.textContent = "Einen Moment \u2026"; }, 900);
    if (!this._ort.r) this._inhalt.replaceChildren(el("div", "dreh"), el("p", "ein", text || "Einen Moment \u2026"));
  }

  // Eingaben gehen nie ohne Rueckfrage verloren
  _darf(tun) {
    const o = this._ort;
    if (!o || o.art !== "gang" || !o.r || o.r.ende || o.schluessel === "uebernehmen") { tun(); return; }
    if (this._frage) this._felder = this._frage.felder;   // es wurde schon gefragt, jetzt geht es woandershin
    if (this._ungeschaltet() && !this._geste) { this._nochNichtAn(tun); return; }   // nach der Geste steht es in der Uebersicht
    if (!["form", "menu"].includes(o.r.art) || !(o.beruehrt || !WAEHLT.includes(o.r.schritt) && this._felder.some((f) => (f.voll && f.voll()) || !gleich(f.roh(), f.anfang)))) { tun(); return; }
    this._merken();
    const alt = o.r, F = this._felder, los = () => { this._frage = null; this._felder = F; };
    const teil = this._geste && o.von || null;   // die Geste fuehrt zu dem Teil, von dem man kam
    const spaeter = () => { los(); this._ablegen(true); if (teil) { this._felder = []; this._zuOrt(teil); return; } this._felder = []; this._ort = null; tun(); this._nav.scrollTop = 0; setTimeout(() => { this._nav.scrollTop = 0; }, 60); };
    if (this._geste) { spaeter(); return; }   // eine Geste ist ein Schritt und verliert nichts: die Antworten liegen oben in der Uebersicht bereit
    o.beruehrt = true;   // nach "Weitermachen" stehen die Antworten wieder da und sind weiter nicht gespeichert
    this._felder = [];
    this._inhalt.replaceChildren(this._ueber("Eingaben verwerfen?"), el("p", "ein", "\u201e" + this._wegName({ ort: o, merk: this._merk }) + "\u201c ist noch nicht gespeichert. Gespeichert wird erst " + (this._ort && (this._ort.art === "opt" || SPEICHERT.includes((this._ort.r || {}).schritt)) ? "mit \u201eSpeichern\u201c." : "ganz am Ende.")));
    this._knoepfe("Verwerfen", () => { this._vergessen(o.schluessel); o.beruehrt = false; this._frage = null; this._felder = []; tun(); }, "Zur\u00fcck zu den Eingaben", () => { los(); this._zeigen(alt); });
    this._inhalt.append(knopf("k", spaeter, el("span", "txt", el("b", "", "Sp\u00e4ter weitermachen"), el("small", "", "Deine Antworten bleiben auf diesem Ger\u00e4t eine Woche liegen. Du findest sie oben in der \u00dcbersicht."))));
    this._frage = Object.assign(() => { los(); this._zeigen(alt); }, { felder: F });
    this._inhalt.querySelector("h3").focus({ preventScroll: true });
  }
  // ES_FEHLT_V1: der Schalt-Test ist bestanden und niemand hat eingeschaltet. Einmal fragen, dann geht es weiter; in der Uebersicht steht es danach auch.
  // Wer nur einen alten Test ansieht, wird nicht gefragt, es sei denn, das Einschalten steht noch aus.
  _ungeschaltet() {
    const o = this._ort, r = o && o.r;
    if (!r || o.art !== "gang" || o.gefragt || r.ende || !(r.schritt === "test_ergebnis" && (r.wahl || []).some((w) => w.id === "scharf_an") || r.schritt === "scharf_an" && o.vonselbst)) return false;
    return !!o.lief || ((this._u || {}).geraete || []).some((g) => g.id === o.geraet && g.fehlt === "an");
  }
  _gefragt(tun) { if (this._ungeschaltet()) this._nochNichtAn(tun); else tun(); }
  _nochNichtAn(tun) {
    const o = this._ort, alt = o.r, F = this._felder, los = () => { this._frage = null; this._felder = F; };
    o.gefragt = true; this._felder = [];
    this._inhalt.replaceChildren(this._ueber("Noch nicht eingeschaltet"), el("p", "ein", "Der Schalt-Test" + (o.geraet ? " von \u201e" + o.name + "\u201c" : "") + " ist bestanden. Erst wenn du einschaltest, schaltet die App nach Plan."));
    this._knoepfe("Sp\u00e4ter", () => { los(); tun(); }, "Einschalten", () => { los(); this._weiter(alt.schritt === "scharf_an" ? { [alt.felder[0].name]: true } : { next_step_id: "scharf_an" }); });
    this._frage = Object.assign(() => { los(); this._zeigen(alt); }, { felder: F });
    this._inhalt.querySelector("h3").focus({ preventScroll: true });
  }
  _wegName(h) {   // "Neues Geraet" heisst so, wie der Mensch es genannt hat
    if (!/^neu\|/.test(h.ort.schluessel)) return h.ort.name;
    for (const [k, M] of h.merk) if (k.startsWith(h.ort.schluessel + "|")) for (const [n, m] of Object.entries(M)) if (/^(Name|name|Wie hei\u00dft)/.test(n) && typeof m.wert === "string" && m.wert.trim()) return m.wert.trim();
    return h.ort.name;
  }
  _wiederAn(o, gut) { this._gang({ schluessel: "a|" + o.geraet, geraet: o.geraet, name: o.name, art: "opt", pfad: [{ next_step_id: "geraete" }, { [FRAGE]: o.geraet }], gelernt: o.gelernt, wiederAn: true, gut }); }

  _zuOrt(v, meldung) {   // zurueck zu dem Teil, von dem man kam. Die Uebersicht kann inzwischen anders sortiert sein: gesucht wird nach seinem Namen
    this._ort = null;
    if (v.art === "teil") { this._teil(v.id, meldung); return; }
    this._haus(v.i, meldung, v.teil);
  }
  _schliessen() {
    const o = this._ort, v = o && o.von;
    if (o && o.warAn) {   // fuers Aendern ausgeschaltet und dann abgebrochen: nicht still aus lassen
      this._ende();
      this._wiederAn(o, "Du hast nichts ge\u00e4ndert. Die Automatik ist noch aus.");
      return;
    }
    this._ende();
    if (v) { this._zuOrt(v); this._nachsehen(); return; }
    this._zurUebersicht();
  }

  // ---------------------------------------------------------------- vor und zurueck
  _merken() {
    const o = this._ort, r = o.r;
    if (!r || r.art !== "form" || this._frage) return;   // bei einer offenen Rueckfrage ist die Seite schon gemerkt
    const M = {};
    const davor = this._merk.get(o.schluessel + "|" + blatt(r)) || {};
    for (const f of this._felder) {   // anders: hat der Mensch hier etwas geaendert? Verglichen mit dem, was beim ersten Oeffnen im Feld stand, nicht mit der rohen Vorgabe (15 und "15" sind dasselbe)
      const n = f.f.name, start = f.neu ? f.anfang : davor[n] ? davor[n].start : vorgabe(f.f);
      const wert = uhrHalb(f.ort) ? f.anfang : f.roh();   // halb Getipptes wird nicht gemerkt: es gilt wieder, was vorher dastand
      M[n] = { vor: vorgabe(f.f), wert, start, anders: !gleich(wert, start) };
      const d = davor[n];   // ZURUECK_NACH_FEHLER_V1 (30.12.2026, Durchgang ohne Vorwissen: kWp, Neigung und Richtung weg): nach einer roten Meldung steht als Vorgabe da, was der Mensch eben eintippte. ur = was vorher dastand; nach dem Zurueck stellt die Seite die Frage wieder so
      if (d && Object.keys(r.fehler || {}).length) Object.assign(M[n], { ur: "ur" in d ? d.ur : d.vor, start: d.start, anders: !gleich(wert, d.start) });
      if (r.schritt === "prognose" && f.f.selector && f.f.selector.select) M[n].quelle = quelle(f.f, wert);
    }
    for (const f of this._felder) if (f.voll && f.voll() && !(o.geheim = o.geheim || []).includes(f.f.name)) o.geheim.push(f.f.name);   // ein Schluessel wird nie gemerkt, nur, dass er noch einmal noetig ist
    const vorher = this._merk.get(o.schluessel + "|" + blatt(r));
    if (r.schritt === "geraet_wahl" && vorher && Object.keys(M).some((k) => vorher[k] && !gleich(vorher[k].wert, M[k].wert))) this._vergessen(o.schluessel, ["user"]);   // ein anderes Geraet: Schalter, Leistung und Zeiten des ersten gelten nicht mit
    this._merk.delete(o.schluessel + "|" + blatt(r)); this._merk.set(o.schluessel + "|" + blatt(r), M);   // zuletzt beantwortet steht hinten
  }
  _gemerkt(f) {   // -> Wert | undefined; nur, wenn die Seite dieselbe Frage mit derselben Vorgabe stellt
    if (this._ort.r.schritt === "bild") return undefined;   // nach einer Aenderung am Bild gilt die Frage neu
    const s = f.selector && f.selector.select, vorn = this._ort.schluessel + "|" + schrittVon(this._ort.r) + "|";
    if (WAEHLT.includes(this._ort.r.schritt)) return undefined;   // hier wird nur ausgesucht, worum es geht
    let M = this._merk.get(this._ort.schluessel + "|" + blatt(this._ort.r));
    if (!(M && f.name in M) && (s || (f.selector || {}).entity)) M = [...this._merk].reverse().filter(([k, x]) => k.startsWith(vorn) && f.name in x).map((x) => x[1])[0];   // dieselbe Frage stand schon da, nur mit anderen daneben (eine Antwort davor wurde geaendert)
    let m = M && M[f.name];
    if (m && "ur" in m && !gleich(m.vor, vorgabe(f)) && gleich(m.ur, vorgabe(f))) m = Object.assign({}, m, { vor: m.ur });   // ZURUECK_NACH_FEHLER_V1
    if (m && s && !s.custom_value && Array.isArray(m.wert)) { 
      const L = opt(f).map((x) => x.value), damals = [].concat(leer(m.vor) ? [] : m.vor), heute = [].concat(leer(vorgabe(f)) ? [] : vorgabe(f));
      if (gleich(m.wert, m.vor)) return undefined;
      const da = L.filter((x) => (m.wert.includes(x) && !damals.includes(x)) || (heute.includes(x) && (m.wert.includes(x) || !damals.includes(x))));   // nur, was der Mensch dazu- oder weggenommen hat; was sich seither am Haus geaendert hat, bleibt
      return da.length || !m.wert.length ? da : undefined;   // alles abgewaehlt ist auch eine Antwort
    }
    if (LEISTUNG.test(f.name) && /^(neu|g)\|/.test(this._ort.schluessel)) {   // ART_BLEIBT_V1: eine andere Art des Geraets schlaegt eine andere Leistung vor, die eingetippte gilt weiter
      const w = [...this._merk].reverse().filter(([k, x]) => k.startsWith(vorn) && Object.keys(x).some((y) => LEISTUNG.test(y))).map((x) => x[1][Object.keys(x[1]).find((y) => LEISTUNG.test(y))])[0];
      if (w && w.anders && w.wert !== "") return w.wert;
    }
    if (m && m.anders && m.quelle && this._ort.r.schritt === "prognose") {   // PROGNOSE_BLEIBT_V1: die gewaehlte Solar-Prognose, auch wenn evcc dazukam (andere Vorauswahl) und sie in der Liste jetzt an anderer Stelle steht; gibt es sie nicht mehr, gilt der neue Vorschlag
      const g = opt(f).filter((x) => quelle(f, x.value) === m.quelle);
      return g.length === 1 ? g[0].value : gleich(m.vor, vorgabe(f)) && g.some((x) => x.value === m.wert) ? m.wert : undefined;
    }
    const selbst = m && m.anders && ["erst", "frisch"].includes(this._ort.schluessel) && s && s.custom_value && [].concat(m.wert).length && [].concat(m.wert).every((x) => ENTITY.test(x) && (opt(f).some((y) => y.value === x) || !!this._zu(x)));   // WAHL_BLEIBT_V1: einen Sensor, den der Mensch in der Einrichtung selbst gewaehlt hat, verdraengt kein neuer Vorschlag (evcc eben dazugekommen). Die Frage heisst dort wie ihr Wert, eine andere mit demselben Namen gibt es nicht
    if (!m || !selbst && !gleich(m.vor, vorgabe(f))) return undefined;
    if (s && !s.custom_value) {
      const L = opt(f).map((x) => x.value);
      if ((Array.isArray(m.wert) ? m.wert : [m.wert]).some((x) => x !== "" && !L.includes(x))) return undefined;
    }
    return m.wert;
  }

  async _weiter(dazu) {
    const o = this._ort, r = o.r;
    if (this._sperre || !r) return;
    const W = Object.assign({}, dazu);
    if (r.art === "form") {
      let schlecht = null;
      for (const f of this._felder) {
        if (f.ort && f.ort.hidden && f.ruht) { const v = vorgabe(f.f); if (!leer(v) && !f.in) W[f.f.name] = v; continue; }   // ELEKTROHEIZUNG_V1: ohne sein Haekchen zaehlt das Feld nicht und haelt nichts auf
        if (f.ort && f.ort.hidden && /^Darf der Hausakku aus dem Netz laden/.test(f.f.titel)) { W[f.f.name] = "nein"; continue; }
        const e = uhrHalb(f.ort) ? UHR_HALB : f.pruefen();
        f.fehler(e);
        if (e && !schlecht) schlecht = f;
        const v = f.wert();
        if (!leer(v) || v === false || (Array.isArray(v) && !leer(vorgabe(f.f)))) {   // eine geleerte Mehrfachwahl geht als [] mit, sonst gaelte wieder die Vorgabe
          if (f.in) (W[f.in] = W[f.in] || {})[f.f.name] = v; else if (!(f.f.name in W)) W[f.f.name] = v; }
      }
      for (const f of r.felder) if (f.type === "expandable" && !W[f.name]) W[f.name] = {};
      if (r.schritt === "anlage_entity" && !r.gleich_ok && !schlecht && !r.fehler?.base && this._felder.length && !Object.keys(r.fehler || {}).length && this._felder.every((f) => gleich(f.roh(), f.anfang) && [undefined, vorgabe(f.f)].some((x) => gleich(this._gemerkt(f.f), x)))) { schlecht = this._felder[0]; schlecht.fehler("Hier hat sich nichts ge\u00e4ndert. Tippe auf \u201e\u00c4ndern\u201c und w\u00e4hle einen anderen Sensor."); }
      if (schlecht) { this._hin(schlecht); return; }
      this._merken();
      if (r.schritt === "anlage_entity") { const n = [].concat(this._felder[0].wert()).filter((x) => ENTITY.test(x)); o.neuWert = n.length ? n : null; }
      if (o.ruf !== "opt" || !WAEHLT.includes(r.schritt) && this._felder.some((f) => !gleich(f.roh(), f.anfang))) o.beruehrt = true;   // eine Einrichtung: auch bestaetigte Vorschlaege sind Antworten
    }
    if (r.art === "form" && (r.schritt === "anlage_teil" || r.schritt === "anlage_schalten") && W.teil) {   // gleich zu den Fragen, statt sie an einer anderen Stelle zu suchen
      this._gang({ schluessel: "t|" + W.teil, name: o.name, art: "haus", teil: W.teil, davor: { schluessel: o.schluessel, name: o.name, art: "opt", pfad: o.pfad } });
      return;
    }
    if (r.schritt === "modus" && o.leiste) o.empfiehlt = Object.values(W).includes("empfehlung");   // die App nennt nur die Zeit: dann gibt es weder Test noch Automatik
    await this._schicken(() => this._ruf("weiter", { sitzung: r.sitzung, werte: W }));
  }

  async _schicken(tun, zurueck) {
    const o = this._ort, tippt = !zurueck && !this._geste && (!navigator.userActivation || navigator.userActivation.isActive);
    this._sperre = true;
    this._warten();
    if (tippt && !this._wisch) { this._lange = true; this._spur(); }   // der Eintrag f\u00fcr die n\u00e4chste Seite entsteht beim Tippen, nicht erst mit der Antwort
    if (o.unklar) {   // die letzte Antwort kam nicht an, der Auftrag vielleicht schon: erst nachsehen, wo es steht
      const n = await this._sicher(() => this._ruf("lesen", { sitzung: o.r.sitzung }));
      if (this._ort !== o) { this._sperre = this._wisch = false; return null; }
      if (n.art === "stumm" || n.ende || n.art === "weg" || n.art !== o.r.art || blatt(n) !== blatt(o.r)) {
        this._sperre = false;
        if (n.art !== "stumm") o.unklar = false;
        this._zeigen(n);
        if (this._wisch) this._nachholen();
        return n;
      }
      o.unklar = false;
    }
    const r = await this._sicher(tun);
    this._sperre = false;
    if (this._ort !== o) { this._wisch = false; return null; }
    this._zeigen(r);
    if (this._wisch) this._nachholen();
    return r;
  }

  _heim(o) { const x = o.geraet && this._u && this._u.geraete.find((y) => y.id === o.geraet); if (x) return this._gang({ schluessel: "a|" + x.id, geraet: x.id, name: x.name, art: "opt", pfad: [{ next_step_id: "geraete" }, { [FRAGE]: x.id }], leiste: false, gelernt: x.gelernt }); this._schliessen(); }
  _vomErgebnis(o) { return !!(o && o.geraet && o.r && !o.r.ende && !o.r.zurueck && o.r.schritt === "test_ergebnis" && !(o.r.wahl || []).some((w) => w.id === "scharf_an")); }   // GESTE_GERAET_V1: die Geste fuehrt dorthin, wo auch der Knopf "Zum Geraet" hinfuehrt
  async _zurueck() {
    const o = this._ort;
    if (this._sperre || !o) return;
    if (this._vomErgebnis(o)) { await this._heim(o); return; }
    if (o.art === "haus" && o.teil) { this._teil(o.teil); return; }
    if (o.art !== "gang") { this._zurUebersicht(); return; }
    if (!o.r || o.r.ende || !o.r.zurueck) { if (o.davor && o.r && !o.r.ende) this._darf(() => this._gang(o.davor)); else this._darf(() => this._schliessen()); return; }
    this._merken();
    if (!WAEHLT.includes(o.r.schritt) && this._felder.some((f) => !gleich(f.roh(), f.anfang))) o.beruehrt = true;   // ZURUECK_MERKT_V1: auch was man vor dem Zur\u00fcck ge\u00e4ndert hat, ist eine Eingabe
    o.weg.pop();
    await this._schicken(() => this._ruf("zurueck", { sitzung: o.r.sitzung }), true);
  }
  async _zuSchritt(x) {
    const o = this._ort;
    while (this._ort === o && o.r && o.r.zurueck && o.r.schritt !== x) { const vor = o.r; await this._zurueck(); if (o.r === vor) return; }
  }

  // ---------------------------------------------------------------- die Arten von Seiten
  _nameOben(fehler) {   // NAME_OBEN_V1 (26.12.2026, Nutzer: "direkt in der Ueberschrift umbenennen, nicht extra ein Feld"): der Name der Modulflaeche steht in der Ueberschrift und wird dort geaendert
    const x = this._felder.find((y) => /^(Fl\u00e4che \d+: )?Name, z\. B\./.test(y.f.titel)), h = this._inhalt.querySelector("h3");
    if (!x) return;
    const nr = /^Fl\u00e4che \d+/.exec(x.f.titel), m = [/^(anlage_)?dach$/.test(this._ort.r.schritt) ? /^(.*?: )?/.exec(h.textContent)[0] : "", nr ? nr[0] : "Wechselrichter"];   // davor steht hoechstens, worum es geht ("Solarmodule: ")
    const heisst = (n) => m[0] + (n ? (nr || /wechselrichter/i.test(n) ? n : m[1] + " " + n) : m[1]);   // PV_WR_V1: wie kern.wr_heisst
    const i = x.ort.querySelector("input"), kopf = x.ort.querySelector(".fn");
    let vor = i.value;
    kopf.remove(); i.removeAttribute("aria-labelledby"); i.setAttribute("aria-label", nr ? "Name der Fl\u00e4che" : "Name des Wechselrichters"); i.placeholder = nr ? "zum Beispiel S\u00fcddach" : "zum Beispiel Haus"; i.maxLength = 30; i.enterKeyHint = "done"; x.ort.classList.add("namefeld"); h.after(x.ort);
    const zeig = (an) => { x.ort.hidden = !an; h.hidden = an; h.replaceChildren(heisst(i.value.trim()) + " ", knopf("link", auf, i.value.trim() ? "Umbenennen" : "Name geben")); };
    const auf = (e) => { e.stopPropagation(); vor = i.value; zeig(true); i.focus(); i.select(); };
    h.addEventListener("click", auf);
    i.addEventListener("blur", () => { if (h.isConnected && !x.ort.querySelector(".rott").textContent) zeig(false); });   // solange dort ein Fehler steht, bleibt es offen
    i.addEventListener("keydown", (e) => { if (e.key === "Escape") i.value = vor; if (e.key === "Enter" || e.key === "Escape") { e.preventDefault(); e.stopPropagation(); i.blur(); const b = h.querySelector("button"); if (b && !h.hidden) b.focus(); } });
    zeig(!!fehler[x.f.name]);
  }
  _form(r) {
    const o = this._ort, I = this._inhalt;
    let F = r.felder, hinten = null;
    const weiter = r.schritt === "satz" && F.length === 1 ? F[0] : null;   // "Passt das so?": Zurueck und die Leiste ersetzen die Spruenge "Aendern: ..."
    const aendern = o.schluessel.startsWith("a|"), nurRat = /du startest/.test(JSON.stringify(r.kurz || [])), NAMEN = r.heizt ? AENDERN_HEIZT : AENDERN;
    const laeuft = aendern && !!this._u && (this._u.geraete || []).some((g) => g.id === o.geraet && g.art === "an");   // WERTE_IM_BETRIEB_V1: danach laeuft es einfach weiter
    if (weiter) {
      F = [];
      o.soll = r.kurz || [];
      if ((r.kurz || []).length) I.append(kurzliste(r.kurz));
      if (aendern) I.append(el("h4", "", "Was m\u00f6chtest du \u00e4ndern?"));
      for (const x of opt(weiter)) {   // nur was sich nicht zurueckblaettern laesst, steht als eigener Punkt da
        if (!x.value.startsWith("zurueck_") || (!r.heizt && (r.kurz || []).length && x.value === "zurueck_schutz" && !/starten darf$/.test(x.label)) || (!aendern && o.weg.slice(0, Math.max(0, o.weg.indexOf("satz"))).includes(x.value.slice(8)))) continue;
        I.append(knopf("k", () => this._weiter({ [weiter.name]: x.value }), el("span", "txt", ...(NAMEN[x.value] && (r.kurz || []).length ? [el("b", "", NAMEN[x.value])] : [el("b", "", x.label.replace(/^\u00c4ndern: /, "")), el("small", "", "Ansehen oder \u00e4ndern")]))));
      }
      hinten = () => this._weiter({ [weiter.name]: "uebernehmen" });
    }
    const ueb = r.schritt === "uebernehmen" ? F.find((f) => (f.selector || {}).select && opt(f).some((x) => x.value === "uebernehmen")) : null;   // der Knopf ist die Antwort; Fragen daneben (Zugang zu evcc) stehen als Felder da
    if (ueb && o.rueck) {
      if (opt(ueb).some((x) => x.value === "verwerfen")) this._zurueckholen(r, () => { o.sendet = true; this._weiter({ [ueb.name]: "verwerfen" }); }, () => this._schliessen()); else this._schluss("Es gibt noch keinen fr\u00fcheren Stand, zu dem die App zur\u00fcck k\u00f6nnte.", true, null, null, "Nichts zum Zur\u00fcckholen");
      return;
    }
    if (ueb) {
      F = F.filter((f) => f !== ueb);
      hinten = () => { o.sendet = true; this._weiter({ [ueb.name]: "uebernehmen" }); };
    }
    if (ueb && r.plan && r.plan.nichts && !F.length) {   // ein Neustart fuer nichts waere nur Unruhe
      I.append(knopf("link", hinten, "Trotzdem \u00fcbernehmen"));
      this._knoepfe(null, null, "Fertig", () => this._ruf("entwurf_weg").catch(() => {}).then(() => { this._u.wartet = false; this._schliessen(); }));
      return;
    }
    const probe = r.schritt === "stellweg_test" && F.length === 1 && opt(F[0]).some((x) => x.value === "spaeter") ? F[0] : null;
    if (probe) {   // EIN_ABSCHLUSS_V1: was der Test tut, steht darueber; jeder Weg ist ein eigener Knopf, und ohne ihn laeuft nichts an
      const hat = (v) => opt(probe).some((x) => x.value === v), los = (v) => this._weiter({ [probe.name]: v });
      for (const x of opt(probe)) if (!["jetzt", "spaeter"].includes(x.value)) { const [a, b] = teilen(x.label.replace(/ \(([^)]*)\)$/, " \u2013 $1")); I.append(knopf("k", () => los(x.value), el("span", "txt", el("b", "", a), b ? el("small", "", b.replace(/^./, (y) => y.toUpperCase())) : null))); }
      this._knoepfe(r.zurueck ? "Zur\u00fcck" : "Sp\u00e4ter", () => this._zurueck(), hat("jetzt") ? "Jetzt testen" : null, () => los("jetzt"));
      if (!hat("jetzt")) this._nachfragen(r, 20000);   // TEST_WARTET_V1: wer hier auf die genannte Uhrzeit wartet, bekommt den Knopf von selbst
      return;
    }
    const ja = !ueb && F.length === 1 && (F[0].selector || {}).boolean ? jaKnopf(F[0].titel) : null;
    if (ja) {   // eine einzige Bestaetigung: der Knopf unten sagt, was passiert
      if (ja[1]) I.append(el("p", "", ja[1] + "."));
      this._knoepfe(r.zurueck ? "Zur\u00fcck" : o.drei ? "Sp\u00e4ter" : "Abbrechen", () => this._zurueck(), ja[0], () => this._weiter({ [F[0].name]: true }));
      return;
    }
    const still = (f) => (r.still || []).includes(f.name) && !(r.fehler || {})[f.name] && !leer(vorgabe(f));
    for (const f of F.filter(still)) this._felder.push({ f, anfang: vorgabe(f), wert: () => vorgabe(f), roh: () => vorgabe(f), pruefen: () => "", fehler: () => {} });   // belegt und hier ohne Wirkung: geht mit, wird nicht gefragt
    F = F.filter((f) => !still(f));
    const weg = r.schritt === "anlage_flaeche" || r.schritt === "kachel" ? F.find((f) => (f.selector || {}).boolean && (r.schritt !== "kachel" || f.name === "entfernen")) : null; F = F.filter((f) => f !== weg);
    const fort = F.find((f) => /^Danach die fortgeschrittenen/.test(f.titel)); F = F.filter((f) => f !== fort);   // kein Haken, der den Knopf umdeutet: ein eigener Weg
    const bauen = (f, ort, drin) => {
      if (f.type === "expandable") {
        const d = el("details", "", el("summary", "", f.titel));
        if (f.expanded || (r.fehler || {})[f.name]) d.open = true;
        if (f.hilfe) d.append(el("p", "hilfe", f.hilfe));
        for (const x of f.schema) bauen(x, d, f.name);
        ort.append(d);
        return;
      }
      const x = this._feld(f, (r.fehler || {})[f.name], F.length === 1);
      if (!x) return;
      x.in = drin; x.anfang = x.roh();
      this._felder.push(x);
      ort.append(x.ort);
    };
    const g = o.gelernt, gem = (f) => g && typeof g.kwh === "number" && g.n >= 5 && /^(Energie je Lauf|So lange l\u00e4uft es)/.test(f.titel);
    const einmal = (f) => /^(\u201eFertig bis\u201c aus einem Feld|Anmelden auch \u00fcber)/.test(f.titel);
    const neben = (f) => r.schritt === "ziele" && !beimTeil(this._ort) && /^(Woher holt die W\u00e4rmepumpe|Womit rechnet die App)/.test(f.titel);
    const regler = (f) => /aus einem Regler in Home Assistant/.test(f.titel);   // dieselbe Zahl, nur aus einem Helfer: wer das nicht kennt, braucht es nicht
    const selten = (f) => !regler(f) && r.schritt === "woraus" && F.length > 4 && !/^Woraus darf|: an ab|^H\u00f6chstens am Tag|^Bei viel PV-Strom h\u00f6chstens/.test(f.titel);
    const teile = (f) => r.schritt === "zugaenge" && f.name === "teile";
    const zu = (wer, titel, satz) => {
      const L = F.filter(wer); if (!L.length) return;
      const d = el("details", "k", el("summary", "", titel), satz ? el("p", "hilfe", satz) : null);
      for (const f of L) bauen(f, d, null);
      d.open = L.some((f) => (r.fehler || {})[f.name]);
      I.append(d);
    };
    // PFLICHT_ZUERST_V1 (25.12.2026, Ansage des Nutzers "erstmal nur Pflichtfelder und dann das Weitere", keine eigene Kurzeinrichtung): auf den Seiten mit Messwerten und Zahlen steht oben, was sein muss, dann,
    // was noch leer ist; was schon gefunden ist und nicht sein muss, steht darunter zugeklappt. Weggelassen wird nichts
    const muss = (f) => !!f.pflicht || feldName(f.titel || "").pflicht, zuerst = WERT_SEITEN.includes(r.schritt) && F.some(muss);
    const dabei = (f) => zuerst && f.type !== "expandable" && !muss(f) && !leer(vorgabe(f)) && !(Array.isArray(vorgabe(f)) && !vorgabe(f).length) && !(r.fehler || {})[f.name];
    if (zuerst) F = [...F.filter(muss), ...F.filter((f) => !muss(f))];
    if (o.ruf === "haus") {   // PFLICHT_EHRLICH_V1: ein Satz, solange auf der Seite etwas offen ist
      const offen = (L) => L.some((f) => leer(vorgabe(f)));
      const t = r.schritt === "dach" ? offen(F.filter((f) => this._dachWert(f))) && "Trag Leistung, Neigung und Himmelsrichtung zusammen ein. Wei\u00dft du sie noch nicht, lass alle drei leer und trag sie sp\u00e4ter nach."
        : [WERT_SEITEN.includes(r.schritt) && offen(F.filter((f) => muss(f) && !f.wichtig)) && "\u201ePflicht\u201c braucht eine Antwort. Hast du es nicht, w\u00e4hle \u201eGibt es bei mir nicht\u201c.", offen(F.filter((f) => f.wichtig)) && "\u201eWichtig\u201c braucht die App f\u00fcr einen guten Plan. Wei\u00dft du es nicht, kannst du es sp\u00e4ter nachtragen."].filter(Boolean).join(" ");
      if (t) I.append(el("p", "hilfe", t));
    }
    for (const f of F) if (!gem(f) && !einmal(f) && !neben(f) && !regler(f) && !selten(f) && !teile(f) && !dabei(f)) bauen(f, I, null);
    if (/^(anlage_)?dach(_wr)?$|^anlage_(flaeche|wr)$/.test(r.schritt)) this._nameOben((r.fehler || {}));
    if (weg) I.append(this._zweimal(() => this._weiter(Object.assign(this._vorwerte(r.felder), { [weg.name]: true })), r.schritt === "kachel" ? "Kachel entfernen" : "Fl\u00e4che entfernen", "Wirklich entfernen?"));   // PV_JE_FLAECHE_V1
    zu(dabei, "Schon gefunden: " + F.filter(dabei).map((f) => feldName(f.titel).name).join(", "));
    if (fort) I.append(knopf("link", () => this._weiter({ [fort.name]: true }), "Fortgeschrittene Einstellungen"));
    zu(selten, "Weitere Grenzen");
    zu(regler, "Werte aus einem Regler in Home Assistant nehmen", "Nur wenn du so einen Regler schon hast. Dann gilt sein Wert statt der Zahl oben.");
    zu(teile, "Einzelheiten: was die App selbst macht", "Alles ist richtig eingestellt. Ohne den Haken \u201eGer\u00e4te schalten\u201c schaltet die App nichts mehr.");
    const stufe = (t) => (/Stufe (\d)/.exec(t) || [])[1];   // eine zweite Stufe gibt es erst, wenn ihr Schalter gewaehlt ist
    const nachStufen = () => { for (const f of this._felder) { const n = /^Leistung Stufe/.test(f.f.titel) && stufe(f.f.titel), s = n && n !== "1" && this._felder.find((y) => /^Schalter Stufe/.test(y.f.titel) && stufe(y.f.titel) === n); if (s) f.ort.hidden = leer(s.wert()); } };
    if (F.some((f) => /^Schalter Stufe/.test(f.titel))) { nachStufen(); for (const f of this._felder) if (/^Schalter Stufe/.test(f.f.titel)) f.ort.addEventListener("input", nachStufen); }
    const wer = this._felder.find((x) => /^Wer soll den Hausakku steuern/.test(x.f.titel)), netz = this._felder.find((x) => /^Darf der Hausakku aus dem Netz laden/.test(x.f.titel));
    if (wer && netz) { const m = () => { netz.ort.hidden = wer.wert() === "niemand"; }; m(); wer.ort.addEventListener("input", m); }   // steuert ihn niemand, laedt ihn auch niemand aus dem Netz
    for (const x of this._felder) {   // REGLER_GILT_V1 (27.12.2026): haengt eine Zahl an einem Regler, gilt der Regler -- wer daneben eine Zahl eintippte, aenderte nichts und erfuhr es nicht
      const q = !regler(x.f) && this._felder.find((y) => y.f.titel === x.f.titel + " \u2013 aus einem Regler in Home Assistant (optional)"), i = q && x.ort && x.ort.querySelector("input");
      if (!i || leer(q.wert())) continue;
      const e = q.wert(), z = this._zu(e), rest = [...x.ort.children].filter((c) => !c.classList.contains("fn") && !c.classList.contains("rott"));
      const karte = el("div", "k", el("div", "z", el("span", "txt", el("b", "", (((z || {}).attributes) || {}).friendly_name || e), el("small", "", "Dieser Regler in Home Assistant gibt den Wert vor.")), el("span", "wert", this._stand(e)), knopf("link", () => {
        q.wert = q.roh = () => ""; q.pruefen = () => ""; if (q.ort) q.ort.hidden = true;
        if (z && isFinite(zahl(z.state))) i.value = String(+z.state).replace(".", ",");
        karte.remove(); for (const c of rest) c.hidden = false; i.dispatchEvent(new Event("input", { bubbles: true })); i.focus();
      }, "Selbst eintragen")));
      x.gilt = () => (karte.isConnected && z ? zahl(z.state) : zahl(String(x.wert() ?? "")));
      for (const c of rest) c.hidden = true;
      x.ort.insertBefore(karte, rest[0] || null);
      if (q.ort) q.ort.addEventListener("input", () => { if (karte.isConnected && q.wert() !== e) { karte.remove(); for (const c of rest) c.hidden = false; } });
    }
    const raum = this._felder.find((x) => x.f.titel === "Nach der Raumtemperatur"), kalt = this._felder.find((x) => x.f.titel === "Nur wenn es drau\u00dfen kalt ist");
    if (r.schritt === "ziel" && (raum || kalt)) {   // ELEKTROHEIZUNG_V1: jedes Haekchen zeigt seine Felder; die Hysterese steht als Beispiel mit den eigenen Zahlen da
      const soll = this._felder.find((x) => /^Wunschtemperatur/.test(x.f.titel) && !regler(x.f)), hyst = this._felder.find((x) => /^Schaltet wieder ein/.test(x.f.titel)), bsp = el("p", "hilfe");
      if (hyst) hyst.ort.append(bsp);
      const m = () => {
        for (const x of this._felder) { const w = RAUMFELD.test(x.f.titel) && raum ? raum : /^Tagesmittel drau\u00dfen unter/.test(x.f.titel) ? kalt : null; if (w) { x.ruht = true; x.ort.hidden = w.wert() !== true; } }
        for (const d of I.querySelectorAll("details.k")) d.hidden = !!raum && !raum.wert() && [...d.querySelectorAll(".f")].every((y) => y.hidden);
        const [s, h] = [soll, hyst].map((x) => (x ? x.gilt ? x.gilt() : zahl(String(x.wert() ?? "")) : NaN)), z = (x) => String(Math.round(x * 100) / 100).replace(".", ",") + " \u00b0C";
        bsp.textContent = isFinite(s) && isFinite(h) ? "Hysterese: hier an unter " + z(s - h) + ", aus ab " + z(s) + "." : "";
      };
      m(); for (const e of ["input", "click"]) I.addEventListener(e, () => setTimeout(m));
    }
    if (F.some(neben)) {   // keine Ziele, sondern womit die App rechnet: einmal beantwortet, selten geaendert
      const d = el("details", "k", el("summary", "", "Womit die App rechnet"));
      for (const f of F.filter(neben)) bauen(f, d, null);
      d.open = F.some((f) => neben(f) && (leer(vorgabe(f)) || (r.fehler || {})[f.name]));
      I.append(d);
    }
    if (F.some(einmal)) {
      const k = el("div", "k", el("div", "z", el("b", "txt", "Heute mal anders?"), el("span", "m w", "nur dieser Lauf")), el("small", "", "Daf\u00fcr gibt es in Home Assistant einen Schalter und ein Zeitfeld. Danach gelten wieder deine festen Zeiten."));
      const d = el("details", "", el("summary", "", "So ist es verbunden"));
      for (const f of F.filter(einmal)) bauen(Object.assign({}, f, { titel: f.titel.startsWith("\u201e") ? "Uhrzeit f\u00fcr diesen Lauf" : "Schalter \u201eangemeldet\u201c" }), d, null);
      if (this._felder.some((x) => einmal(r.felder.find((y) => y.name === x.f.name)) && ((r.fehler || {})[x.f.name] || leer(x.wert())))) d.open = true;
      k.append(d); I.append(k);
    }
    if (F.some(gem)) {   // Gemessenes wird gezeigt, nicht gefragt
      const d = el("details", "", el("summary", "", "Selbst eintragen"));
      for (const f of F.filter(gem)) bauen(f, d, null);
      if (F.some((f) => gem(f) && (r.fehler || {})[f.name])) d.open = true;
      const kwh = (x) => String(Math.round(x * 100) / 100).replace(".", ",") + " kWh", fe = F.find((f) => /^Energie je Lauf/.test(f.titel)), ei = fe && o.schluessel.startsWith("a|") ? zahl(String(vorgabe(fe) ?? "")) : NaN;
      const fd = F.find((f) => /^So lange l\u00e4uft es/.test(f.titel)), dauer = fd && zahl(String(vorgabe(fd) ?? ""));
      const eigen = isFinite(ei) && Math.abs(ei - g.kwh) > 0.005;
      I.append(el("div", "k", el("div", "z", el("span", "txt", el("b", "", "Verbrauch je Lauf"), el("small", "", eigen ? "Selbst eingetragen. Gemessen sind im Schnitt " + kwh(g.kwh) + "." : "Gemessen aus " + g.n + " L\u00e4ufen. Hier musst du nichts eintragen."), dauer ? el("small", "", "Laufzeit: " + dauer + " Minuten.") : null), el("span", "wert", kwh(eigen ? ei : g.kwh)), eigen ? null : el("span", "m ok", "lernt weiter")), d));
    }
    if (ueb && !r.plan) for (const x of opt(ueb)) if (x.value !== "uebernehmen") I.append(knopf("link", () => (x.value === "verwerfen" ? this._zurueckholen(r, () => this._weiter({ [ueb.name]: x.value })) : this._weiter({ [ueb.name]: x.value })), x.value === "verwerfen" ? "Letzte \u00dcbernahme r\u00fcckg\u00e4ngig machen" : x.label));
    if (!weiter && !ueb && r.felder.length && !this._felder.length && !I.querySelector("details")) {   // hier gibt es nichts einzustellen
      if (r.schritt === "meldungen") I.append(el("div", "k", el("b", "", "Noch kein Handy gefunden"), el("small", "", "Installiere auf dem Handy die App \u201eHome Assistant\u201c und melde dich dort an. Danach kannst du es hier ausw\u00e4hlen.")));
      this._knoepfe(null, null, "Zur \u00dcbersicht", () => this._schliessen());
      return;
    }
    this._knoepfe(r.zurueck || o.davor ? "Zur\u00fcck" : ueb ? "Sp\u00e4ter" : "Abbrechen", () => this._zurueck(), weiter ? (nurRat || laeuft || this._u.nur_zeigen ? "Speichern" : aendern ? "Speichern und weiter" : "Zum Schalt-Test") : ueb && !this._felder.some((x) => x.trotz) ? "\u00dcbernehmen" : (this._felder.some((x) => x.trotz) || [r.abgelehnt, (r.fehler || {}).base, r.text].some((t) => (t || "").includes(NOCHMAL))) && !this._felder.some((x) => x.hart) ? "Trotzdem weiter" : r.schritt === "teilen" ? "Aufteilen" : SPEICHERT.includes(r.schritt) && !r.noch && (r.schritt !== "regeln" || o.ruf === "opt") ? "Speichern" : "Weiter", hinten || (() => this._weiter()));
    const wr = r.schritt === "anlage_flaeche" && this._felder.find((x) => /: Wechselrichter$/.test(x.f.titel));   // ein neuer Wechselrichter hat noch seine eigene Seite
    if (wr) { const b = this._fuss.lastElementChild, wort = b.textContent, m = () => { if ([wort, "Weiter"].includes(b.textContent)) b.textContent = wr.wert() === "neu" ? "Weiter" : wort; }; wr.ort.addEventListener("input", m); wr.ort.addEventListener("click", m); m(); }
  }

  _zurueckholen(r, tun, nein) {   // der alte Stand ersetzt den heutigen: nie mit einem Tipp
    const s = (this._u || {}).stand, zu = s && !s.erst && !s.zurueck ? (s.anders || []).map((x) => Object.assign({}, x, { alt: x.neu, neu: x.alt })) : [];
    const F = this._felder, da = () => { this._frage = null; this._felder = F; }, warum = r.abgelehnt || (r.fehler || {}).base;   // lehnt die App ab (etwas schaltet gerade), steht der Grund da
    this._merken();
    this._inhalt.replaceChildren(this._ueber("Alten Stand zur\u00fcckholen?"), ...(warum ? [el("div", "nein", absaetze(warum))] : []), el("p", "ein", "Was du mit der letzten \u00dcbernahme ge\u00e4ndert hast, gilt dann nicht mehr. Die App startet neu, das dauert etwa eine Minute. Was vorher lief, geht danach von selbst wieder an. Nur wo die App dann \u00fcber etwas anderes schaltet als jetzt, brauchst du erst einen neuen Schalt-Test."), ...(zu.length ? [el("h4", "", "Das kommt zur\u00fcck"), this._aendKarte({ anders: zu, mehr: 0 })] : []));
    this._felder = [];
    this._knoepfe("Abbrechen", () => { da(); if (nein) nein(); else this._zeigen(r); }, "Zur\u00fcckholen", () => { da(); this._felder = []; tun(); });
    this._frage = Object.assign(() => { da(); if (nein) nein(); else this._zeigen(r); }, { felder: F });
    this._blatt.scrollTop = 0; this._inhalt.querySelector("h3").focus({ preventScroll: true });
  }

  _menue(r) {
    const o = this._ort;
    const erg = r.schritt === "test_ergebnis";
    const L = r.wahl.filter((w) => !["init", "anlage"].concat(erg ? ["tests"] : []).includes(w.id));   // NOCH_EINMAL_V1: vom Ergebnis fuehrt kein Weg im Kreis; zurueck geht es unten
    if (r.schritt === "geraet" && L.some((w) => w.id === "test_ansehen")) for (const w of L) if (w.id === "stellweg_test") w.text = "Noch einmal testen";
    if (r.schritt === "geraet" && L.some((w) => w.id === "stellweg_test")) { const i = L.findIndex((w) => w.id === "selbsttest"); if (i >= 0) L.splice(i, 1); }   // ein Test reicht: der Schalt-Test prueft mehr
    const g = r.schritt === "geraet" && this._u && this._u.geraete.find((x) => x.id === o.geraet), platz = (w) => (w.id === "entfernen" ? 1 : g && g.heizt && w.id === "aendern" ? -1 : 0);
    L.sort((a, b) => platz(a) - platz(b));   // was etwas wegnimmt, steht zuletzt; an einer Heizung stehen die Werte zuerst (ELEKTROHEIZUNG_V1)
    const test = L.findIndex((w) => w.id === "stellweg_test"), ein = L.findIndex((w) => w.id === "scharf_an");
    const zeigt = !!g && !!this._u.nur_zeigen && test >= 0;   // NUR_ZEIGEN_V1: solange lehnt die App den Schalt-Test ab
    const aus = L.some((w) => w.id === "scharf_aus"), erst = !zeigt && !!g && !!g.test && (g.test !== "bestanden" || g.fehlt === "test") && test >= 0 && !aus && (ein >= 0 || g.id !== "evcc_rahmen");   // die App lehnt das Einschalten vorher ab, der Weg dorthin fehlt dann (ERST_TEST_V1)
    const prog = !!g && g.fehlt === "programm" && (aus || L.some((w) => w.id === "aendern")), jetztAn = !!g && g.fehlt === "an" && ein >= 0;   // ES_FEHLT_V1
    if (erst) { if (ein >= 0) L.splice(ein, 1); L.splice(L.findIndex((w) => w.id === "stellweg_test"), 1); }   // der Schalt-Test ist der naechste Schritt und liegt auf dem Knopf (kommt vorher das Programm, folgt er danach von selbst)
    if (zeigt) for (const id of ["stellweg_test"].concat(g.test === "bestanden" ? [] : ["scharf_an"])) { const i = L.findIndex((w) => w.id === id); if (i >= 0) L.splice(i, 1); }
    const nochmal = erg && ein < 0 && test >= 0 && !r.laeuft;   // sonst liegt das Einschalten auf dem Knopf und der neue Test steht darueber
    if (g && (g.satz || (g.kurz || []).length)) this._inhalt.append((g.kurz || []).length ? kurzliste(g.kurz) : el("div", "k", el("b", "", "Das gilt"), el("div", "hilfe", absaetze(wege(g.satz)))));
    const satz = zeigt ? (this._nzNein ? this._nzNein + " " : "") + "Die App zeigt gerade nur an und schaltet nichts. Den Schalt-Test gibt es, sobald sie stellen darf. " + this._nzDanach() : prog ? (aus && !L.some((w) => w.id === "aendern") ? "Die App fragt noch nach dem Programm am Ger\u00e4t. Daf\u00fcr geht die Automatik kurz aus, danach schaltest du sie wieder ein." : "Als N\u00e4chstes das Programm am Ger\u00e4t: Danach merkt sich die App deine Wahl und kann sie starten. Dann kommen Schalt-Test und Einschalten.")
      : jetztAn ? "Der Schalt-Test ist bestanden. Erst wenn du einschaltest, schaltet die App nach Plan." : r.schritt === "test_ergebnis" && ein >= 0 ? "Bis dahin schaltet die App hier nichts." : "";
    if (satz) this._inhalt.append(el("p", "", satz));
    else if (erst) this._inhalt.append(el("p", "", "Als N\u00e4chstes der Schalt-Test: Die App pr\u00fcft einmal, ob das Schalten klappt. Danach kannst du die Automatik einschalten."));
    const kurzAus = (voraus) => { o.voraus = voraus === true; o.danach = "aendern"; ausMerken(o.geraet, o.name); this._weiter({ next_step_id: "scharf_aus" }); };
    const geht = L.some((w) => w.id === "aendern");   // WERTE_IM_BETRIEB_V1: diese App nimmt neue Werte auch an, solange das Geraet eingeschaltet ist
    if (g && g.voraus_fehlt && (aus || geht)) this._inhalt.append(knopf("k", () => { if (!geht) kurzAus(true); else this._voraus(g, true); }, el("span", "txt", el("b", "", "Vorausplanen"), el("small", "", VORAUS_TEXT + (!geht ? " Daf\u00fcr geht die Automatik kurz aus. Danach schaltest du sie wieder ein." : "")))));
    for (const w of L) {
      if ((erg || jetztAn) && w.id === "scharf_an" || nochmal && w.id === "stellweg_test") continue;
      const [a, c] = teilen(ohneBild(w.text)), b = c || (r.schritt === "geraet" ? (g && g.art === "rat" && WAS_RAT[w.id]) || (g && g.heizt && WAS_HEIZT[w.id]) || WAS[w.id] : "");
      this._inhalt.append(knopf("k", () => { o.weg.push("menue"); if (w.id === "scharf_aus") ausMerken(o.geraet); if (o.ruf !== "opt") o.beruehrt = true; this._weiter({ next_step_id: w.id }); }, el("span", "txt", el("b", "", a), b ? el("small", "", b) : null)));
    }
    if (r.schritt === "geraet" && aus && !geht && /hier hinzugef/.test(r.text)) {   // eine aeltere App aendert ein eingeschaltetes Geraet nie: der Weg fuehrt uebers Ausschalten, ohne dass man ihn suchen muss
      this._inhalt.append(knopf("k", kurzAus, el("span", "txt", el("b", "", "Werte \u00e4ndern"), el("small", "", "Daf\u00fcr geht die Automatik kurz aus. Danach schaltest du sie wieder ein. \u00c4nderst du, wor\u00fcber geschaltet wird, kommt davor ein Schalt-Test."))));
    }
    const mehr = g && g.heizt ? this._u.geraete.filter((x) => x.heizt && x.id !== g.id) : [];
    if (mehr.length) this._inhalt.append(el("h4", "", "Andere Heizk\u00f6rper im Haus"), ...mehr.map((x) => knopf("k", () => this._geraet(x), el("span", "txt", el("b", "", x.name), el("small", "", "Eigener Schalter, eigene Werte")))));   // ELEKTROHEIZUNG_V1
    const an = (r.schritt === "test_ergebnis" || o.wiederAn || jetztAn) && L.find((w) => w.id === "scharf_an");   // bestanden: der naechste Schritt liegt auf dem Knopf
    const [links, raus] = r.zurueck ? ["Zur\u00fcck", () => this._zurueck()] : erg && o.geraet ? ["Zum Ger\u00e4t", () => this._heim(o)] : erg && r.wahl.some((w) => w.id === "tests") ? ["Alle Schalt-Tests", () => this._weiter({ next_step_id: "tests" })] : [this._schmalJetzt() ? "Zur \u00dcbersicht" : null, () => this._gefragt(() => this._schliessen())];
    this._knoepfe(links, raus, zeigt ? "Ab jetzt stellen" : prog ? "Programm w\u00e4hlen" : erst ? "Zum Schalt-Test" : nochmal ? "Noch einmal testen" : r.laeuft ? "Fertig" : an ? (o.wiederAn ? "Wieder einschalten" : "Einschalten") : null,
      () => { if (r.laeuft && !zeigt && !prog && !erst) { this._schliessen(); return; } if (zeigt) { this._stellen().then(() => { if (this._ort === o) this._zeigen(r); }); return; } if (prog && aus && !geht) { kurzAus(); return; } if (prog || erst || nochmal) o.weg.push("menue"); this._weiter({ next_step_id: prog ? "aendern" : erst || nochmal ? "stellweg_test" : "scharf_an" }); });
  }

  _laeuft(r, neu) {
    this._inhalt.append(el("div", "dreh"));
    this._knoepfe("Zur \u00dcbersicht", () => this._schliessen(), null, null, neu ? undefined : 0);   // nur nachgezogen: der Knopf gilt sofort, sonst fiele jeder zweite Tipp in die Sperre
    this._nachfragen(r, WARTE_MS);
  }
  _nachfragen(r, ms) {   // neu gezeichnet wird nur, was sich geaendert hat
    const o = this._ort;
    this._uhr = setTimeout(async () => {
      const n = await this._sicher(() => this._ruf("lesen", { sitzung: r.sitzung }));
      if (this._ort !== o) return;
      if (n.art === "stumm") this._nachfragen(r, WARTE_MS * 4);
      else if (["progress", "form"].includes(n.art) && blatt(n) === blatt(r) && n.titel === r.titel && n.text === r.text) this._nachfragen(n, n.art === "form" ? ms : WARTE_MS);
      else this._zeigen(n);
    }, ms);
  }

  _schluss(text, gut, knopfText, tun, titel) {
    if (gut && /startet jetzt selbst neu/.test(text || "")) this._neuUm = Date.now();   // auch nach einer neuen Adresse, nicht nur nach dem \u00dcbernehmen
    this._kopfZeile(this._ort.name);
    const k = el("div", gut ? "gut" : "nein");
    k.append(absaetze(text));
    this._inhalt.replaceChildren(this._ueber(titel || (gut ? "Erledigt" : "Das hat nicht geklappt")), k);
    const heim = this._ort.von ? "Fertig" : "Zur \u00dcbersicht";
    this._knoepfe(tun ? heim : null, () => this._schliessen(), knopfText || heim, tun || (() => this._schliessen()));
    this._blatt.scrollTop = 0;
  }

  _fertig(r) {
    const o = this._ort;
    const gut = !["abgelehnt", "rechenfehler", "schreibfehler", "keine_zustaende", "app_antwortet_nicht", "motor_fehlt", "neustart"].includes(r.grund);
    if (gut) this._vergessen(o.schluessel);
    if (!gut && [...this._merk.keys()].some((k) => k.startsWith(o.schluessel + "|"))) { this._nochEinmal(o, r.text); return; }   // die Antworten sind noch da
    if (RUHT.spaeter.some((x) => x.ort.schluessel === o.schluessel)) { RUHT.spaeter = RUHT.spaeter.filter((x) => x.ort.schluessel !== o.schluessel); this._fachSchreiben(); }   // derselbe Weg ist fertig: das Beiseitegelegte ist ueberholt
    if (r.grund === "geraet_gleich" && o.warAn) { this._schliessen(); return; }
    o.warAn = false;
    if (gut && o.weg[o.weg.length - 1] === "scharf_an" && !/^\s*Nichts/.test(r.text)) { o.istAn = true; this._schluss(r.text, true, null, null, "Fertig"); this._nachsehen(); return; }   // EIN_ABSCHLUSS_V1: der eine Abschluss
    if (r.grund === "entwurf_fest") { this._schluss(r.text, true, null, null, "Nichts ge\u00e4ndert"); return; }   // FEST_V1
    if (r.grund === "geraet_uebernommen") { this._nachUebernahme(r); return; }
    if (r.grund === "geraet_geaendert") { this._nachUebernahme(r, "Ge\u00e4ndert. Die Automatik l\u00e4uft mit den neuen Werten weiter."); return; }   // WERTE_IM_BETRIEB_V1
    if (r.grund === "geraet_test_gilt") { this._nachUebernahme(r, "Ge\u00e4ndert. Der Schalt-Test gilt weiter, du kannst das Ger\u00e4t gleich wieder einschalten."); return; }
    if (r.grund === "geraet_geteilt") { this._schluss(r.text, true, null, null, "Aufgeteilt"); this._nachsehen(); return; }   // AUFTEILEN_V1
    if (r.grund === "entwurf_geschrieben") { this._uebernehmen(o.name, o.ruf === "haus" && !o.teil); return; }   // gespeichert: gleich weiter zu dem, was sich aendert
    if (gut && o.schluessel.startsWith("pv|")) {   // PV_JE_FLAECHE_V1: zurueck zu den Flaechen, dort steht schon, was jetzt gilt
      this._ruf("uebersicht").then((u) => { if (!u.weg) this._u = u; }).catch(() => {}).then(() => {
        if (this._ort !== o) return;
        this._teil("pv", r.text.split("\n").filter((z) => !/^- /.test(z)).join(" ").replace(/^\s*\u2705\s*/, ""));
      });
      return;
    }
    if (gut && typeof o.haus === "number") {   // ein Messwert ist getauscht: zurueck zu seinem Teil, mit dem neuen Wert
      const t = r.text;
      this._ruf("uebersicht").then((u) => { if (!u.weg) this._u = u; }).catch(() => {}).then(() => {
        if (this._ort !== o) return;
        const i = Math.max(0, this._u.haus.findIndex((h) => h.platz === o.platz)), h = this._u.haus[i], w = (r.werte || o.neuWert) && h && h.werte.find((x) => o.schluessel === "w|" + x.rolle), nichts = /^Nichts/.test(t.trim());
        if (w && !nichts) { w.ids = r.werte || o.neuWert; w.tag_aus = r.tag_aus; w.gesamt = null; w.da = w.ids.length > 0; }   // die App nennt ihn erst nach ihrer naechsten Runde. PV_KLAR_V1: aus einem Gesamtzaehler wird ein Tageswert, der steht hier, nicht der Zaehler
        this._haus(i, nichts ? t.replace(/\*\*/g, "") : w && w.da ? "Ge\u00e4ndert. Die App rechnet in wenigen Minuten damit." + (/Leistung/.test(w.name) ? " Schau kurz, ob auch das Vorzeichen stimmt." : "") + (Object.values(w.tag_aus || {}).some((x) => x.tag) ? " Der Wert von heute stimmt sp\u00e4testens ab morgen f\u00fcr den ganzen Tag." : "") + (r.dazu ? " " + r.dazu : "") : t.replace(/\*\*/g, ""), o.von && o.von.teil);
      });
      return;
    }
    if (gut && o.danach) {
      this._inhalt.replaceChildren(this._ueber("Wird ausgeschaltet"), el("div", "dreh"), el("p", "ein", "Einen Moment, die App schaltet das Ger\u00e4t aus."));
      this._knoepfe("Zur \u00dcbersicht", () => this._schliessen());
      this._bisAus(o).then((aus) => {
        if (this._ort !== o) return;
        if (!aus) { this._schluss("Die App hat das Ger\u00e4t noch nicht als ausgeschaltet gemeldet. \u00d6ffne es gleich noch einmal in der \u00dcbersicht und tippe dort auf \u201eWerte \u00e4ndern\u201c.", false); return; }
        this._gang({ schluessel: "a|" + o.geraet, geraet: o.geraet, name: o.name, art: "opt", pfad: [...o.pfad, ...(o.voraus ? VORAUS : [{ next_step_id: o.danach }])], gelernt: o.gelernt, warAn: true, gut: "Die Automatik ist jetzt aus. Nach dem \u00c4ndern schaltest du sie wieder ein." });
      });
      return;
    }
    if (gut && o.rueck) this._ruf("entwurf_weg").catch(() => {});   // wer zurueckgeht, will den Entwurf nicht, der ihn dorthin brachte
    if (gut && o.schluessel === "uebernehmen") {
      const selbst = /startet jetzt selbst neu/.test(r.text), Z = r.text.split("\n");
      if (!/^\s*(Achtung: |\u2713\s*)?(\u00dcbernommen|Vorheriger Stand zur\u00fcck)/.test(r.text)) this._schluss(r.text, true);
      else {   // was nur jetzt zu wissen ist, steht unter dem Ergebnis; alles andere nennt die Seite selbst
        const L = [...Z.filter((z, k) => k && /^\s*(\u26a0|Achtung: )/.test(z)), ...(this._danach || []), ...Z.filter((z) => /^\s*(Hier plant und zeigt|Die App schaltet hier nichts|Die App zeigt erst einmal nur an|Entfallen, weil)/.test(z)), ...r.text.split(/\n\s*\n/).filter((z) => /in evcc/i.test(z) && !/^\s*(Achtung: )?\u00dcbernommen/.test(z)), ...(r.text.match(/Der erste Plan [^.]*\./) || [])]; this._danach = null;
        if (selbst) this._nachNeustart(o, L); else this._startFehlt(o, L);
        return;
      }
    } else this._schluss(gut && /^\s*Gespeichert: /.test(r.text) ? r.text.trim().replace(/^Gespeichert: ([^]*?)(\.?)$/, (_, L, p) => "Gespeichert: " + L.split(", ").map((n) => ANDERS.reduce((x, [a, b]) => x.replace(a, b), n)).join(", ") + p).replace(/ \([^)]*\)\./, ".") + "\n\nDas gilt sofort, \u00fcbernehmen musst du es nicht." : r.text, gut, null, null, gut && /^\s*Gespeichert: /.test(r.text) ? "Gespeichert" : null);
    if (gut) this._nachsehen();
  }

  _nachsehen() { this._frisch(); setTimeout(() => this._frisch(), 6000); }   // die Liste links zeigt, was die App jetzt meldet: gleich, und noch einmal, wenn sie nachgezogen hat
  _frisch(still) { if (this.isConnected) this._ruf("uebersicht").then((u) => { if (u.weg) this._nachziehen(); else if (this.isConnected) { const alt = STAND(this._u); this._u = u; if (this._ziel && !this._ort && !u.fehler) { this._holen(); return; } if (still && alt === STAND(u)) { this._nachziehen(); return; } this._gesagt = this._gesagt && this._gesagt.nein ? this._gesagt : null; if (this._ort && this._ort.art === "teil" && !this._schaltet) this._teil(this._ort.id, null, true); else this._uebersicht(); } }).catch(() => this._nachziehen()); }
  _nachziehen() {   // laeuft ein Schalt-Test, soll sein Ende in der Uebersicht stehen, ohne dass man neu laedt; ein verpasster Abruf beendet das nicht
    clearTimeout(this._testUhr);
    if (this.isConnected && ((this._u || {}).geraete || []).some((g) => g.test === "laeuft")) this._testUhr = setTimeout(() => this._frisch(), 15000);
    else if (this.isConnected && this._u && (this._u.startet && !this._u.neu || (this._u.pause || []).some((p) => !p.grund))) this._testUhr = setTimeout(() => this._frisch(), 5000);   // bis alles wieder laeuft
    else if (this.isConnected) this._testUhr = setTimeout(() => { if (document.visibilityState === "visible" && !this._schaltet && !(this._ort && this._ort.art === "gang")) this._frisch(true); else this._nachziehen(); }, NACHSEHEN_MS);   // am Handy geaendert: der Rechner zeigt es auch, ohne dass jemand neu laedt
  }
  async _bisAus(o) {
    for (let i = 0; i < GERAET_VERSUCHE && this._ort === o; i++) {
      const u = await this._sicher(() => this._ruf("uebersicht")), g = u.geraete && u.geraete.find((x) => x.id === o.geraet);
      if (g && g.art === "aus") { this._u = u; return true; }
      await new Promise((ok) => setTimeout(ok, 1000));
    }
    return false;
  }

  // das Geraet ist uebernommen: der Schalt-Test und das Einschalten sind die naechsten Seiten, nicht ein anderer Ort
  async _nachUebernahme(r, satz) {
    const o = this._ort;
    this._inhalt.replaceChildren(this._ueber("Einen Moment"), el("div", "dreh"), el("p", "ein", "Die App \u00fcbernimmt die Angaben zu \u201e" + (r.name || o.name) + "\u201c. Das dauert ein paar Sekunden."));
    this._knoepfe("Zur \u00dcbersicht", () => this._schliessen());
    for (let i = 0; i < GERAET_VERSUCHE; i++) {
      const u = await this._sicher(() => this._ruf("uebersicht"));
      if (this._ort !== o) return;
      const g = u.geraete && u.geraete.find((x) => (o.geraet ? x.id === o.geraet : x.name === r.name) && x.art !== "messen");
      const soll = JSON.stringify(o.soll || []), alt = g && o.geraet && (g.kurz || []).length && soll !== "[]" && JSON.stringify(g.kurz) !== soll && i < GERAET_VERSUCHE - 1;   // die App kennt das Geraet schon, meldet aber noch die Werte von eben
      if (g && !alt) {
        this._u = u;
        const nun = u.nur_zeigen || g.art !== "aus" || g.fehlt === "programm" ? null : g.test !== "bestanden" || g.fehlt === "test" ? "stellweg_test" : satz ? "scharf_an" : null;   // EIN_ABSCHLUSS_V1: ohne Zwischenhalt weiter
        if (nun) { this._gang({ schluessel: "a|" + g.id, geraet: g.id, name: g.name, art: "opt", pfad: [{ next_step_id: "geraete" }, { [FRAGE]: g.id }, { next_step_id: nun }], gelernt: g.gelernt, drei: true, gut: nun === "scharf_an" ? "Ge\u00e4ndert. Der Schalt-Test gilt weiter." : "Deine Angaben sind gespeichert und gelten schon, \u00fcbernehmen musst du hier nichts. Jetzt fehlt noch der Test." }); return; }
        this._geraet(g, satz || (u.nur_zeigen ? "Gespeichert." : g.art === "an" ? "Gespeichert. Die Automatik ist an und nimmt gleich die neuen Werte." : "Gespeichert. Jetzt noch pr\u00fcfen und einschalten.")); return; }
      await new Promise((ok) => setTimeout(ok, 1500));
      if (this._ort !== o) return;
    }
    this._schluss("\u201e" + (r.name || o.name) + "\u201c ist gespeichert und schaltet noch nicht. Die App hat es noch nicht aufgenommen. Schau gleich noch einmal in die \u00dcbersicht, dort startest du den Schalt-Test.", true);
  }

  // ---------------------------------------------------------------- eine Frage
  _dachWert(f) { return this._ort.ruf === "haus" && this._ort.r.schritt === "dach" && /: (Leistung|Neigung|Himmelsrichtung)/.test(f.titel); }
  // -> {f, ort, wert(), roh(), pruefen(), fehler(t)}
  _feld(f, fehler, allein) {
    if (!f.hilfe) for (const [m, t] of NEBENBEI) if (m.test(f.titel)) f = Object.assign({}, f, { hilfe: t });
    const s = f.selector || {}, art = Object.keys(s)[0] || "text", c = s[art] || {}, n = feldName(f.titel);
    const g = this._gemerkt(f);
    if (fehler && "number" in (f.selector || {}) && g !== undefined && isFinite(zahl(String(g))) && zahl(String(g)) !== zahl(String(vorgabe(f) ?? "").replace(".", ","))) fehler = "";   // nach "Weitermachen": die Zahl ist schon berichtigt, die Meldung galt der alten
    let v = g !== undefined ? g : vorgabe(f);
    const x = { f, neu: g === undefined, wert: () => v, roh: () => v, pruefen: () => (f.required && leer(v) && v !== false ? "Hier fehlt noch deine Antwort." : "") };
    const ort = x.ort = el("div", "f"), kopf = el("span", "fn", n.name), rot = el("div", "rott");
    rot.setAttribute("role", "alert");
    const kopfId = "f" + Math.random().toString(36).slice(2);
    kopf.id = kopfId;
    const wichtig = f.wichtig || this._dachWert(f);   // PFLICHT_EHRLICH_V1 (26.12.2026, Echtfall zweites Haus): "Pflicht" nur, wo es ohne Antwort nicht weitergeht; was sich ueberspringen laesst, heisst "wichtig"
    if (wichtig) kopf.append(el("small", "m", "Wichtig")); else if (n.pflicht || f.pflicht) kopf.append(el("small", "m", "Pflicht"));
    if (f.angenommen) kopf.append(el("small", "m", "nur angenommen"));   // ANGABE_FEHLT_V1: stehen lassen und speichern best\u00e4tigt die Zahl
    if (n.frei || f.frei) kopf.append(el("small", "frei", "freiwillig"));
    if (n.zusatz) kopf.append(el("small", "", n.zusatz));
    x.fehler = (t) => { rot.textContent = t || ""; ort.classList.toggle("rot", !!t); };
    const vorn = /^(anlage_)?dach$|^anlage_flaeche$/.test(this._ort.r.schritt) && /^Fl\u00e4che \d+: /.test(n.name) ? n.name.slice(0, n.name.indexOf(": ") + 2) : ohneBild(this._ort.r.titel) + ": ";   // "Solarthermie: Neigung" auf der Seite "Solarthermie"
    if (n.name.startsWith(vorn)) { n.name = n.name.slice(vorn.length); kopf.firstChild.data = n.name = n.name[0].toUpperCase() + n.name.slice(1); }
    const seite = einfach(this._ort.r.titel);
    if (!(art === "select" && (einfach(n.name) === seite || allein && seite.includes("?") && TITEL_FRAGT.includes(this._ort.r.schritt)))) ort.append(kopf);   // die Ueberschrift der Seite ist die Frage: nicht zweimal
    const gelernt = this._ort.gelernt;
    if (art === "number") {
      if (gelernt && /^Energie je Lauf/.test(f.titel) && typeof gelernt.kwh === "number" && g === undefined && !(this._ort.schluessel.startsWith("a|") && !leer(v))) {   // gemessen schlaegt geschaetzt
        v = Math.round(gelernt.kwh * 100) / 100;
        f = x.f = Object.assign({}, f, { hilfe: "Gemessen, im Schnitt aus " + gelernt.n + " L\u00e4ufen." });
      }
      let kw = null;
      const i = el("input");
      i.inputMode = "decimal"; i.autocomplete = "off"; i.value = leer(v) ? "" : String(v).replace(".", ",");
      i.setAttribute("aria-labelledby", kopfId);
      if (c.unit_of_measurement === "Uhr") {   // eine volle Stunde: Uhrzeit statt Zahl
        i.type = "time"; i.step = 3600; i.value = leer(v) ? "" : String(Math.floor(v)).padStart(2, "0") + ":00";
        x.roh = () => i.value;
        if (g !== undefined) i.value = g;
        x.wert = () => (i.value ? +i.value.slice(0, 2) : "");
        x.pruefen = () => (!i.value && f.required ? "Hier fehlt noch die Uhrzeit." : i.value && !i.value.endsWith(":00") ? "Bitte eine volle Stunde, zum Beispiel " + i.value.slice(0, 2) + ":00." : "");
      } else {
      const hoch = [c.max, (f.grenzen || [])[1], n.max].find((w) => typeof w === "number");
      if (c.unit_of_measurement === "W" && !(hoch < 1000)) {   // WATT_KW_V1: auf dem Typenschild steht oft kW; gemerkt und gesendet wird immer Watt
        kw = el("select", "", el("option", "", "W"), el("option", "", "kW"));
        kw.setAttribute("aria-label", "Einheit");
        let hin = null;   // der Text vor und nach dem letzten Umschalten
        kw.addEventListener("change", () => {   // 2000 W sind 2 kW; wer aber 2,2 getippt hat und dann kW waehlt, meint 2,2 kW. Gleich wieder zurueck: wie vorher
          if (hin && hin[1] === i.value) { i.value = hin[0]; hin = null; return; }
          hin = [i.value];
          const z = zahl(i.value), klein = kw.value === "kW";
          if (i.value.trim() && isFinite(z) && (klein ? z >= 50 : z < 1000)) i.value = String(+(klein ? z / 1000 : z * 1000).toFixed(6)).replace(".", ",");
          hin[1] = i.value;
        });
      }
      const text = () => { const z = zahl(i.value); return !kw || kw.value === "W" || !i.value.trim() || !isFinite(z) ? i.value : String(+(z * 1000).toFixed(3)).replace(".", ","); };
      x.roh = text;
      if (g !== undefined) i.value = g;
      x.wert = () => (text().trim() === "" ? "" : zahl(text()));
      x.pruefen = () => {
        const t = text().trim(), z = zahl(t);
        if (!t) return f.required ? "Hier fehlt noch eine Zahl." : "";
        if (!isFinite(z)) return "Das ist keine Zahl.";
        if (typeof n.min === "number" && (z < n.min || z > n.max)) return "Das passt nicht. M\u00f6glich ist " + n.bereich + (n.einheit ? " " + n.einheit : "") + ".";
        if (typeof c.min === "number" && z < c.min) return "Mindestens " + String(c.min).replace(".", ",") + ".";
        if (typeof c.max === "number" && z > c.max) return "H\u00f6chstens " + String(c.max).replace(".", ",") + ".";
        return "";
      };
      }
      if (/Himmelsrichtung/.test(f.titel)) {   // dieselbe Karte wie bei den Solarmodulen
        i.hidden = true; ort.append(i, karte(this._hass, () => i.value, (w) => { i.value = w.replace(".", ","); }, kopfId, /Kollektor|Solarthermie/.test(f.titel + this._ort.r.titel) ? "Kollektoren" : "", vorgabe(f), leerbar(f)));
        ort.append(rot); x.fehler(fehler); return x;
      }
      const e = { min: "Minuten", h: "Stunden", L: "Liter", m2: "m\u00b2", "kWh/kWh": "", "kW/K": "kW je Grad", "Grad C": "\u00b0C" }[c.unit_of_measurement];
      ort.append(el("div", "zahl", i, kw || el("span", "", e === undefined ? c.unit_of_measurement || n.einheit || "" : e)));
      if (i.type === "time") { ort.lastChild.lastChild.remove(); if (leerbar(f)) ort.lastChild.append(uhrWeg(i)); }
    } else if (art === "boolean") {
      v = v === true;
      const b = knopf("k", () => { v = !v; mal(); }, el("span", "r eck"), el("span", "txt", el("b", "", n.name), n.zusatz ? el("small", "", n.zusatz) : null));
      const mal = () => { b.classList.toggle("an", v); b.setAttribute("aria-checked", String(v)); };
      b.setAttribute("role", "checkbox"); mal();
      ort.replaceChildren(b);
    } else if (art === "text") {
      if (/^Fertig bis/.test(f.titel) && this._ort.r.schritt === "ziel") { this._zeiten(x, ort, kopf, v, (this._ort.r.text || "") + f.titel); if (f.hilfe) ort.append(this._hilfe(f.hilfe)); ort.append(rot); x.fehler(fehler); return x; }
      if (/^Nur zu diesen Zeiten|nie laufen lassen\?/.test(f.titel) || (/gilt von bis/.test(f.titel) && lesbar(v))) { this._fenster(x, ort, v, /gilt von bis/.test(f.titel)); if (f.hilfe) ort.append(this._hilfe(f.hilfe)); ort.append(rot); x.fehler(fehler); return x; }
      const i = el("input"), uhr = UHR.test(vorgabe(f)) || /Uhrzeit/.test(f.titel);
      i.type = uhr ? "time" : c.type === "password" ? "password" : c.type === "url" ? "url" : "text";
      i.value = uhr && UHR.test(v) ? String(v).padStart(5, "0") : v;
      i.setAttribute("aria-labelledby", kopfId);
      if (i.type === "password") i.autocomplete = "new-password";
      x.wert = x.roh = () => i.value.trim();
      if (i.type === "password") {   // ein Schluessel bleibt nirgends liegen, zaehlt aber als Eingabe
        x.roh = () => ""; x.voll = () => !!i.value.trim();
        const o = this._ort; if (!fehler && o.geheim && o.geheim.includes(f.name)) fehler = "Bitte noch einmal eintragen, sonst wird der Schl\u00fcssel nicht gespeichert.";
      }
      x.pruefen = () => (f.required && !i.value.trim() ? "Hier fehlt noch etwas." : "");
      ort.append(i);
      if (uhr && leerbar(f)) ort.append(uhrWeg(i));
    } else if (art === "select" || art === "entity") {
      const O = art === "select" ? opt(f) : this._entities(c);
      if (!O.length && !c.custom_value && art === "select") return null;   // es gibt hier nichts zu waehlen
      const sensor = art === "entity" || (O.length > 0 && O.filter((o) => ENTITY.test(o.value) && (o.label.includes("(" + o.value + ")") || this._zu(o.value))).length > O.length / 2);
      const setze = (w) => { v = w; if (!leer(w)) for (const h of ort.querySelectorAll(".hilfe .weich")) h.remove(); };   // gewaehlt: der Hinweis auf eine fehlende oder unsichere Vorwahl ist erledigt
      if (/Himmelsrichtung/.test(f.titel)) { setze(leer(v) ? "" : String(v)); ort.append(karte(this._hass, () => v, setze, kopfId, "", vorgabe(f))); }
      else if (sensor || c.custom_value) this._sensorwahl(ort, O, c, () => v, setze, kopfId, f.required, f.hilfe, f.titel, f.kurven, leerbar(f), f.summe);
      else this._karten(ort, O, c, () => v, setze, kopfId, n.name, f.erklaert || {}, !!f.leerbar && leerbar(f));
    } else ort.append(el("p", "hilfe", "Diese Frage geht nur im Dialog von Home Assistant."));
    if (f.hilfe && !/Himmelsrichtung/.test(f.titel)) ort.append(this._hilfe(f.hilfe, !!fehler || !!f.weich || ((this._ort || {}).r || {}).schritt === "richtung"));
    const knapp = ort.querySelector(".hilfe .weich");
    if (knapp && g !== undefined && !leer(v) && /^Kein Vorschlag/.test(knapp.textContent)) knapp.remove();
    else if (knapp && /passt fast genauso gut/.test(knapp.textContent)) {   // welcher denn? Der naechste in der Reihe der Vorschlaege
      const y = (((f.selector || {}).select || {}).options ? opt(f) : []).find((z) => ENTITY.test(z.value) && z.value !== v && !(Array.isArray(v) && v.includes(z.value)));
      const w0 = Number((this._zu(Array.isArray(v) ? v[0] : v) || {}).state), w1 = Number((y && this._zu(y.value) || {}).state), nah = w0 && w1 && w0 / w1 > 0.2 && w0 / w1 < 5;   // misst er offensichtlich etwas anderes oder gerade nichts, hilft der Vergleich nicht
      if (!y || !nah) knapp.remove();
      else knapp.textContent = "Fast genauso gut passt \u201e" + sensorTeile(y.label, y.value).name + "\u201c (jetzt " + this._stand(y.value) + "). Bitte vergleichen.";
    }
    ort.append(rot);
    ort.addEventListener("input", () => { x.fehler(""); const w = ort.querySelector(":scope>.weich"); if (w) w.remove(); x.weich = x.trotz = false; const v = this._fuss.querySelector(".vor"); if (v && v.textContent === "Trotzdem weiter" && !this._felder.some((y) => y.trotz)) v.textContent = this._ort && this._ort.r && this._ort.r.schritt === "uebernehmen" ? "\u00dcbernehmen" : SPEICHERT.includes(((this._ort || {}).r || {}).schritt) && (this._ort.r.schritt !== "regeln" || this._ort.ruf === "opt") ? "Speichern" : "Weiter"; });   // was gerade berichtigt wird, ist nicht mehr falsch
    x.trotz = (fehler || "").includes(NOCHMAL);
    x.weich = /^Noch leer\. Zum \u00dcberspringen/.test(fehler || "") || (!fehler && !!f.weich);
    if (f.weich || x.weich) {   // kein Fehler, nur ein Hinweis: "Trotzdem weiter" unten nimmt es an
      const w = el("div", "weich"), t = String(f.weich || "Hier steht noch nichts.").replace(/^leer\s*[\u2013.]\s*/, "Noch leer. ").replace(/\s*Gibt es ihn nicht, noch einmal[^.]*\./, "");
      w.append(t[0].toUpperCase() + t.slice(1)); ort.append(w);
    }
    if (!n.bereich) { const b = f.grenzen ? [0, ...f.grenzen] : /Bereich (-?[\d.,]+)\s?[\u2013-]\s?(-?[\d.,]+)/.exec(f.hilfe || ""); if (b) { n.bereich = String(b[1]).replace(".", ",") + " bis " + String(b[2]).replace(".", ","); n.einheit = n.einheit || c.unit_of_measurement || ""; } }
    if (/au\u00dferhalb des (m\u00f6glichen )?Bereichs/.test(fehler || "") && n.bereich) fehler = "M\u00f6glich ist " + n.bereich + (n.einheit ? " " + n.einheit : "") + ".";
    x.hart = !!fehler && !x.weich && !x.trotz;
    if (!x.weich) x.fehler(fehler);
    return x;
  }

  // "fertig bis": eine Uhrzeit oder je nachdem, wann das Geraet startbereit ist -> "18:00" | "ab 06:00 bis 15:00, ab 19:30 bis 06:00"
  _zeiten(x, ort, kopf, v) {
    let R = String(v || "").split(",").map((t) => /ab\s+(\d\d?:\d\d)\s+bis\s+(\d\d?:\d\d)/.exec(t)).filter(Boolean).map((m) => ({ ab: m[1].padStart(5, "0"), bis: m[2].padStart(5, "0") }));
    if (!R.length) R = [{ ab: "06:00", bis: UHR.test(v) ? String(v).padStart(5, "0") : "18:00" }];
    kopf.textContent = "";
    const karte = el("div", "k"), regeln = el("div"), satz = el("div", "hilfe");
    const feld = (r, w, name) => { const i = el("input"); i.type = "time"; i.value = r[w]; i.setAttribute("aria-label", name); i.addEventListener("change", () => { r[w] = i.value; sagen(); }); return el("label", "", name, i); };
    const sagen = () => {
      const S = R.filter((r) => r.ab && r.bis).slice().sort((a, b) => (a.ab < b.ab ? -1 : 1));
      if (R.length < 2 || S.length < R.length || new Set(S.map((r) => r.ab)).size < S.length) { satz.textContent = ""; x.fehler(""); return; }
      satz.replaceChildren(...S.flatMap((r, i) => {
        const n = S[(i + 1) % S.length].ab, morgen = " am n\u00e4chsten " + (r.bis < "12:00" ? "Morgen" : "Tag"), z = (a, b, t) => el("div", "", "Bereit " + a + "\u2013" + b + ": fertig bis " + r.bis + " Uhr" + t);
        if (r.bis <= r.ab) return z(r.ab, n, morgen);
        return n > r.ab && r.bis < n ? [z(r.ab, r.bis, ""), z(r.bis, n, morgen)] : z(r.ab, n, "");   // wer nach der Frist kommt, bekommt sie erst am naechsten Tag
      }));
      x.fehler("");
    };
    const mal = () => {
      regeln.replaceChildren(...R.map((r, i) => {
        if (R.length === 1) return el("div", "regel eine", feld(r, "bis", "Fertig bis"));
        const weg = knopf("link", () => { if (uhrHalb(regeln, weg.parentNode)) { x.fehler(UHR_HALB); return; } R.splice(i, 1); mal(); }, "Weg");
        weg.setAttribute("aria-label", "Zeit " + (i + 1) + " entfernen");
        return el("div", "regel", feld(r, "ab", "Startbereit ab"), feld(r, "bis", "Fertig bis"), weg);
      }));
      dazu.hidden = R.length >= 4 || !this._ort.r.regeln;
      dazu.textContent = R.length === 1 ? "Abends oder morgens eine andere Zeit" : "Noch eine Zeit";
      sagen();
    };
    const dazu = knopf("link", () => { if (uhrHalb(regeln)) { x.fehler(UHR_HALB); return; } R.push(R.some((r) => r.ab >= "17:00") ? { ab: "12:00", bis: "18:00" } : { ab: "18:00", bis: "06:00" }); mal(); });
    karte.append(el("div", "z", el("b", "txt", "Deine festen Zeiten"), el("span", "m", "gelten immer")), regeln, satz, dazu);
    ort.append(karte);
    x.wert = x.roh = () => (R.length === 1 ? R[0].bis : R.map((r) => "ab " + r.ab + " bis " + r.bis).join(", "));
    x.pruefen = () => {
      if (R.some((r) => !r.bis || (R.length > 1 && !r.ab))) return "Hier fehlt noch eine Uhrzeit.";
      if (R.length > 1 && new Set(R.map((r) => r.ab)).size < R.length) return "Zwei Zeiten beginnen zur selben Uhrzeit.";
      const m = (t) => +t.slice(0, 2) * 60 + +t.slice(3);
      if (R.length > 1 && R.some((r) => r.ab === r.bis)) return "Beginn und Ende sind gleich.";
      return R.length > 1 && R.some((r) => (m(r.bis) - m(r.ab) + 1440) % 1440 < 60) ? "Zwischen Beginn und Ende liegt weniger als eine Stunde. Das reicht f\u00fcr keinen Lauf." : "";
    };
    mal();
  }

  // "08:00-18:00, 20:00-22:00": je Zeitraum zwei Uhrzeiten statt einer Zeile zum Tippen
  _fenster(x, ort, v, preis) {   // preis: Zeiten eines Strompreises, in Viertelstunden, und ohne Zeit gilt er nie
    const R = String(v || "").split(",").map((t) => /(\d\d?:\d\d)\s*[-\u2013]\s*(\d\d?:\d\d)/.exec(t)).filter(Boolean).map((m) => [m[1].padStart(5, "0"), m[2].padStart(5, "0").replace("24:00", "00:00")]);
    if (preis && !R.length) R.push(["", ""]);
    const k = el("div", "k"), zeilen = el("div"), dazu = knopf("link", () => { if (uhrHalb(zeilen)) { x.fehler(UHR_HALB); return; } R.push(["", ""]); mal(); });
    const feld = (z, n, name) => { const i = el("input"); i.type = "time"; if (preis) i.step = 900; i.value = z[n]; i.setAttribute("aria-label", name); i.addEventListener("change", () => { z[n] = i.value; x.fehler(""); }); return el("label", "", name, i); };
    const mal = () => {
      zeilen.replaceChildren(...(R.length ? R.map((z, i) => { const weg = knopf("link", () => { if (uhrHalb(zeilen, weg.parentNode)) { x.fehler(UHR_HALB); return; } R.splice(i, 1); mal(); ort.dispatchEvent(new Event("input")); }, "Weg"); weg.setAttribute("aria-label", "Zeitraum " + (i + 1) + " entfernen"); weg.hidden = !!preis && R.length === 1; return el("div", "regel", feld(z, 0, "Von"), feld(z, 1, "Bis"), weg); }) : [el("small", "", preis ? "Noch keine Zeit" : "Zu jeder Zeit")]));
      dazu.textContent = R.length ? "Noch ein Zeitraum" : "Zeitraum angeben";
    };
    k.append(zeilen, dazu); ort.append(k); mal();
    x.wert = x.roh = () => R.filter((z) => z[0] || z[1]).map((z) => z[0] + "-" + z[1]).join(", ");
    x.pruefen = () => (R.some((z) => !z[0] !== !z[1]) ? "Hier fehlt noch eine Uhrzeit." : R.some((z) => z[0] && z[0] === z[1]) ? "Beginn und Ende sind gleich." : preis && R.some((z) => [z[0], z[1]].some((t) => t && +t.slice(3) % 15)) ? "Es gehen nur Viertelstunden, zum Beispiel 22:15." : "");
  }

  // der erste Satz steht da, der Rest hinter "Mehr dazu"
  _hilfe(t, offen) {
    const s = t.replace(/^(Vorgew\u00e4hlt|Gew\u00e4hlt) ist \u201e[^\u201c]*\u201c\.\s*/, ""), h = /\s*Hinweis: ([^.]+)\.?\s*$/.exec(s), d = el("div", "hilfe");
    const T = (h ? s.slice(0, h.index) : s).replace(/z\. B\./g, "z.\u00a0B.").split(/(?<=[^\dB.][.!?]) (?=[A-Z\u00c4\u00d6\u00dc\u201e])/);
    d.append(T[0]);
    if (T.length > 1) { const r = el("span", "", " " + T.slice(1).join(" ")), b = knopf("link", () => { r.hidden = !r.hidden; b.textContent = r.hidden ? "Mehr dazu" : "Weniger"; }, "Mehr dazu"); r.hidden = !offen; d.append(r); if (!offen) d.append(" ", b); }
    if (h && !(offen && /^kein Vorschlag passt/.test(h[1]))) d.append(el("div", "weich", h[1][0].toUpperCase() + h[1].slice(1) + "."));
    return d;
  }

  _karten(ort, O, c, lies, setze, kopfId, name, hinweis, weg) {
    const g = el("div"), viele = !!c.multiple;
    g.setAttribute("role", viele ? "group" : "radiogroup");
    if (ort.querySelector("#" + kopfId)) g.setAttribute("aria-labelledby", kopfId); else g.setAttribute("aria-label", name);
    const an = (w) => (viele ? (lies() || []).includes(w) : lies() === w);
    const B = O.map((o) => {
      let [a, b] = teilen(ohneBild(o.label));
      const p = a.indexOf(" \u00b7 ");
      if (p > 0) { b = a.slice(p + 3, p + 4).toUpperCase() + a.slice(p + 4) + (b ? ". " + b : ""); a = a.slice(0, p); }
      if (hinweis[o.value]) b = hinweis[o.value];
      const k = knopf("k", () => {
        if (viele) {
          const L = lies() || [], frei = (w) => { const x = O.find((y) => y.value === w); return !!x && /^(Wei\u00df ich( noch)? nicht|Nichts davon|Keins? davon)/.test(ohneBild(x.label)); };
          setze(L.includes(o.value) ? L.filter((x) => x !== o.value) : frei(o.value) ? [o.value] : [...L.filter((x) => !frei(x)), o.value]);
        } else setze(o.value);
        mal(); ort.dispatchEvent(new Event("input"));
      }, el("span", "r" + (viele ? " eck" : "")), el("span", "txt", el("b", "", a), b ? el("small", "", b) : null));
      k.setAttribute("role", viele ? "checkbox" : "radio");
      return [k, o.value];
    });
    let rest = null;   // "Etwas anderes waehlen" einer langen Liste
    const ohne = weg && !viele ? knopf("link", () => { setze(""); for (const [k] of B) k.hidden = false; if (rest) rest.remove(); mal(); ort.dispatchEvent(new Event("input")); B[0][0].focus({ preventScroll: true }); }, "Auswahl entfernen") : null;
    const mal = () => { const da = B.some(([, w]) => an(w)); if (ohne) ohne.hidden = !da; B.forEach(([k, w], i) => { k.classList.toggle("an", an(w)); k.setAttribute("aria-checked", String(an(w))); if (!viele) k.tabIndex = an(w) || (!da && !i) ? 0 : -1; }); };
    if (!viele) g.addEventListener("keydown", (e) => {   // wie bei jeder Auswahl: die Pfeiltasten wechseln
      if (e.altKey || e.ctrlKey || e.metaKey) return;   // Alt+Pfeil blaettert im Browser
      const d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key], i = B.findIndex(([k]) => k === this.shadowRoot.activeElement);
      if (!d || i < 0) return;
      e.preventDefault(); const n = B[(i + d + B.length) % B.length][0]; n.click(); n.focus();
    });
    mal();
    g.append(...B.map((x) => x[0]));
    if (!viele && O.length > 5 && O.some((o) => an(o.value))) {   // eine lange Liste mit Vorschlag: erst der Vorschlag, der Rest auf Wunsch
      const mehr = knopf("link", () => { for (const [k] of B) k.hidden = false; mehr.remove(); const n = B.find(([, w]) => an(w)); (n || B[0])[0].focus({ preventScroll: true }); }, "Etwas anderes w\u00e4hlen");
      rest = mehr;
      for (const [k, w] of B) k.hidden = !an(w);
      g.append(mehr);
    }
    ort.append(g); if (ohne) ort.append(ohne);
  }

  _entities(c) {   // Auswahl ueber alle Entities, wie der Waehler von HA
    const D = [].concat(c.domain || [], ...(c.filter ? [].concat(c.filter).map((x) => x.domain || []) : []));
    const S = this._hass.states, nur = Array.isArray(c.include_entities) ? c.include_entities : null;   // eine feste Liste gilt auch hier, sonst lehnt der Server die Wahl erst hinterher ab
    return (nur || Object.keys(S)).filter((e) => S[e] && (!D.length || D.includes(e.split(".")[0]))).sort().map((e) => ({ value: e, label: ((S[e].attributes || {}).friendly_name || e) + " \u00b7 " + this._stand(e) + " (" + e + ")" }));
  }

  _zu(e) { return this._hass.states[e] || (this._dazu || {})[e]; }   // evcc ueber seine Adresse: die Werte gibt es in Home Assistant erst nach dem Uebernehmen, die Seite bringt sie mit

  _stand(e) {
    const s = this._zu(e);
    if (!s) return "gibt es gerade nicht";
    if (s.state === "unavailable") return e.startsWith("button.") ? "gerade nicht bereit" : "nicht verf\u00fcgbar";
    if (s.state === "unknown") return e.startsWith("button.") ? "bereit" : "unbekannt";
    if (e.startsWith("button.")) return "bereit";
    const d = /^(\d{4})-(\d\d)-(\d\d)[ T](\d\d:\d\d)/.exec(s.state);
    if (d) return d[3] + "." + d[2] + ". " + d[4] + " Uhr";
    const eur = (s.attributes || {}).unit_of_measurement === "EUR/kWh" || (s.attributes || {}).unit_of_measurement === "\u20ac/kWh";   // Preise ueberall in Cent
    if (eur && s.state !== "" && isFinite(+s.state)) return (+s.state * 100).toLocaleString("de-DE", { maximumFractionDigits: 1 }) + "\u00a0ct/kWh";
    if ((s.attributes || {}).unit_of_measurement === "s" && s.state !== "" && Math.abs(+s.state) >= 36000) return Math.round(+s.state / 3600).toLocaleString("de-DE") + "\u00a0h";   // ein Z\u00e4hler f\u00fcr Betriebsstunden in Sekunden: 33520500 s sagt niemandem etwas
    const n = Number(s.state), u = (s.attributes || {}).unit_of_measurement, st = u === "W" || u === "Wh" ? (Math.abs(n) >= 100 ? 0 : 1) : 2, fest = () => (Number(n.toFixed(st)) || 0).toLocaleString("de-DE", { maximumFractionDigits: st }) + (u ? "\u00a0" + u : "");
    if (s.state !== "" && isFinite(n) && (String(s.state).split(".")[1] || "").length > st) return fest();   // mehr Stellen, als ein Mensch braucht
    try { if (this._hass.formatEntityState) return this._hass.formatEntityState(s); } catch (x) { /* dann von Hand */ }
    if (s.state !== "" && isFinite(n)) return fest();
    return { on: "an", off: "aus" }[s.state] || s.state;
  }

  _summe(E) {   // FLAECHE_SUMME_V1 (27.12.2026): eine Fl\u00e4che mit mehreren Messwerten zeigt ihre Summe; fehlt einer, sagt sie das
    let s = 0;
    for (const e of E) {
      const z = this._zu(e), n = z && z.state !== "" ? Number(z.state) * ({ W: 1, kW: 1000, MW: 1e6 }[(z.attributes || {}).unit_of_measurement] || NaN) : NaN;
      if (!isFinite(n)) return isFinite(z ? z.state : NaN) ? "" : this._stand(e);
      s += n;
    }
    return (Math.round(s) || 0).toLocaleString("de-DE") + "\u00a0W";
  }

  _verlauf(e) {   // VERLAUF_V1: das Fenster von Home Assistant mit dem Verlauf; eine Entity, die es dort (noch) nicht gibt, hat keins
    this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: e } }));
  }

  _preisbild(K) {   // PREIS_BILD_V1: die Preise von heute (und morgen), wie die App sie liest
    const W = [...K.heute, ...K.morgen], n = W.length, hoch = Math.max(...W), tief = Math.min(...W), B = 320, H = 84, o = Math.min(0, tief), y = (w) => H - 4 - (w - o) / ((hoch - o) || 1) * (H - 12), x = (i) => i / n * B;
    const ct = (w) => w.toLocaleString("de-DE", { maximumFractionDigits: 1 }), tage = K.morgen.length ? "Heute und morgen" : "Heute", jetzt = new Date();
    const d = W.map((w, i) => (i ? "V" : "M0 ") + y(w).toFixed(1) + "H" + x(i + 1).toFixed(1)).join(""), ix = (jetzt.getHours() * 60 + jetzt.getMinutes()) / 1440 * K.heute.length;
    const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"), t = (tag, a) => { const e = document.createElementNS("http://www.w3.org/2000/svg", tag); for (const k of Object.keys(a)) e.setAttribute(k, a[k]); s.append(e); };
    s.setAttribute("viewBox", "0 0 " + B + " " + H); s.setAttribute("preserveAspectRatio", "none"); s.setAttribute("role", "img");
    s.setAttribute("aria-label", tage + " zwischen " + ct(tief) + " und " + ct(hoch) + " Cent je Kilowattstunde");
    t("path", { d: d + "V" + y(o).toFixed(1) + "H0Z", class: "fl" }); t("path", { d, class: "li" });
    if (K.morgen.length) t("path", { d: "M" + x(K.heute.length) + " 0V" + H, class: "tg" });
    t("path", { d: "M" + x(ix).toFixed(1) + " 0V" + H, class: "je" });
    const fuss = el("div", "pbf", el("span", "", "0 Uhr"), K.morgen.length ? el("span", "", "morgen, 0 Uhr") : el("span", "", "12 Uhr"), el("span", "", "24 Uhr"));
    return el("div", "pb", el("small", "", tage + ": " + ct(tief) + " bis " + ct(hoch) + " ct/kWh, jetzt " + ct(W[Math.min(K.heute.length - 1, Math.floor(ix))]) + " (senkrechte Linie)." + (K.morgen.length ? "" : " Die Preise f\u00fcr morgen kommen meist gegen 13 Uhr.")), s, fuss);
  }

  _sensorwahl(ort, O, c, lies, setze, kopfId, pflicht, frage, titel, kurven, weg, summe) {
    const viele = !!c.multiple, karte = el("div", "k"), da = el("div"), liste = el("div", "liste");
    const such = el("input"), wahl = el("div", "wahl");
    liste.hidden = true;
    such.placeholder = "Suchen"; such.type = "search"; such.setAttribute("aria-label", "Suchen");
    const info = (w) => {
      const o = O.find((x) => x.value === w);
      if (!ENTITY.test(w)) return { name: o ? o.label : w, wert: "", von: "" };
      const t = sensorTeile(o ? o.label : ((this._zu(w) || {}).attributes || {}).friendly_name || w, w);
      return { name: t.name, wert: this._stand(w), von: t.von || w };
    };
    let namen = null;   // GLEICHE_NAMEN_V1: hei\u00dfen zwei Sensoren gleich, steht ihre Kennung dabei
    const genau = (w, t) => {
      if (!namen) { namen = {}; for (const o of O) if (ENTITY.test(o.value)) { const x = sensorTeile(o.label, o.value), k = x.name + "|" + x.von; if (x.von) namen[k] = (namen[k] || 0) + 1; } }
      return namen[t.name + "|" + t.von] > 1 ? Object.assign(t, { von: t.von + " \u00b7 " + w }) : t;
    };
    ort.oeffnen = () => auf(true);
    const auf = (an) => { liste.hidden = !an; if (an) { such.value = ""; suche(); if (!this._schmalJetzt()) such.focus(); } mal(); };
    const mal = () => {
      const L = viele ? lies() || [] : leer(lies()) ? [] : [lies()];
      da.replaceChildren();
      for (const w of L) {
        const t = genau(w, info(w)), wt = el("span", "wert", t.wert), z = el("div", "z", ENTITY.test(w) && this._hass.states[w] ? knopf("txt vl", () => this._verlauf(w), el("b", "", t.name), el("small", "", t.von), el("small", "vlt", "Verlauf ansehen")) : el("span", "txt", el("b", "", t.name), el("small", "", t.von)), el("span", "rechts", wt));
        if (ENTITY.test(w)) wt.dataset.e = w;
        if (viele) z.lastChild.append(knopf("link", () => { setze(lies().filter((x) => x !== w)); mal(); }, "Entfernen"));
        else z.lastChild.append(knopf("link", () => auf(liste.hidden), liste.hidden ? "\u00c4ndern" : "Zuklappen"));
        if (!viele && weg) z.lastChild.append(knopf("link", () => { setze(""); ort.dispatchEvent(new Event("input")); auf(false); const b = da.querySelector("button"); if (b) b.focus({ preventScroll: true }); }, "Entfernen"));
        da.append(z);
        if (kurven && kurven[w]) da.append(this._preisbild(kurven[w]));
        else if (kurven && kurven[w] === null) da.append(el("small", "keine", "Hier stehen keine Preise f\u00fcr heute und morgen, nur der Preis von jetzt."));
        if (w.startsWith("button.") && t.wert === "gerade nicht bereit") da.append(el("small", "", "Das ist normal, solange am Ger\u00e4t kein Programm mit Fernstart gew\u00e4hlt ist."));
      }
      if (viele && L.length > 1 && summe) da.append(el("small", "", "Die App z\u00e4hlt diese " + L.length + " Werte zusammen. Misst einer dasselbe wie ein anderer, entferne ihn, sonst z\u00e4hlt der Strom doppelt."));   // PV_KLAR_V1
      if (viele || !L.length) da.append(el("div", "z", el("span", "txt", L.length ? "" : el("small", "", "Noch nichts ausgew\u00e4hlt")), knopf("link", () => auf(liste.hidden), liste.hidden ? (L.length ? "Noch einen" : "Ausw\u00e4hlen") : "Zuklappen")));
      if (!viele && !L.length && liste.hidden && O.some((x) => x.value === NICHT_DA)) da.append(knopf("link", () => nimm(NICHT_DA), "Gibt es bei mir nicht"));
      da.querySelectorAll("button").forEach((b) => b.setAttribute("aria-describedby", kopfId));
    };
    const nimm = (w) => { if (viele) { const L = lies() || []; setze(L.includes(w) ? L : [...L, w]); } else setze(w); ort.dispatchEvent(new Event("input")); auf(false); const b = da.querySelector("button"); if (b) b.focus({ preventScroll: true }); };
    const suche = () => {
      const q = such.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      let T = O.map((o) => [o.value, o.label]);
      if (c.custom_value && q.length) {   // auch, was nicht vorgeschlagen ist
        const S = this._hass.states, dom = new Set(O.map((o) => o.value.split(".")[0])), drin = new Set(O.map((o) => o.value));
        for (const e of Object.keys(S)) if (!drin.has(e) && (!dom.size || dom.has(e.split(".")[0]))) T.push([e, ((S[e].attributes || {}).friendly_name || e) + " (" + e + ")"]);
      }
      const alle = T.length;   // ohne Suche zuerst, was der Einheit nach passen kann
      T = T.filter(([w]) => w !== NICHT_DA);
      const EH = !q.length && EINHEIT[(/Messwert in (\u00b0C|%|kWh|kW|W)(?=[ ,.]|$)/.exec(frage || "") || [])[1]];
      if (EH) { const P = T.filter(([w]) => EH.includes(((this._zu(w) || {}).attributes || {}).unit_of_measurement)); if (P.length) T = P; }
      if (!q.length && /^Start-Knopf/.test(titel || "")) { const P = T.filter(([w, l]) => /start/i.test(l) && !/neu[ _]?start|restart|reboot/i.test(l + w)); if (P.length) T = P; }
      const versteckt = T.length < alle - 1 && !q.length;
      const eng = (x) => x.replace(/[\s_.-]+/g, "");   // SUCHE_ENG_V1 (26.12.2026): "mppt1" und "mppt-leistung" finden "MPPT 1 DC-Leistung"
      T = T.filter(([w, l]) => { const h = (l + " " + w).toLowerCase(), k = eng(h); return q.every((x) => h.includes(x) || k.includes(eng(x)) || x.split(/[_.-]+/).every((y) => h.includes(y))); });
      wahl.replaceChildren();
      if (!viele && !pflicht && !leer(lies())) wahl.append(O.some((x) => x.value === NICHT_DA) ? knopf("", () => nimm(NICHT_DA), el("span", "txt", "Gibt es bei mir nicht")) : knopf("", () => { setze(""); auf(false); }, el("span", "txt", "Nichts davon")));
      for (const [w] of T.slice(0, LISTE_MAX)) {
        const t = genau(w, info(w));
        wahl.append(knopf(lies() === w ? "an" : "", () => nimm(w), el("span", "txt", el("b", "", t.name), el("small", "", t.von || w)), el("span", "w", t.wert)));
      }
      if (!T.length) wahl.append(el("p", "hilfe", "Nichts gefunden."));
      if (T.length > LISTE_MAX) wahl.append(el("p", "hilfe", "Es gibt noch " + (T.length - LISTE_MAX) + " weitere. Tippe oben ein Wort zum Suchen."));
      else if (versteckt) wahl.append(el("p", "hilfe", "Hier steht nur, was passen kann. Die Suche findet alles."));
    };
    such.addEventListener("input", (e) => { e.stopPropagation(); suche(); });
    liste.addEventListener("keydown", (e) => { if (e.key === "Escape") { e.stopPropagation(); auf(false); const b = da.querySelector("button"); if (b) b.focus(); } });
    liste.append(such, wahl);
    karte.append(da, liste);
    ort.append(karte);
    mal();
  }

  // die Werte von jetzt laufen mit, ohne die Seite neu zu bauen
  _jetztWerte() {
    if (!this._inhalt || !this._hass || !this._hass.states) return;
    for (const w of this._inhalt.querySelectorAll("[data-summe]")) {
      const t = this._summe(w.dataset.summe.split(" "));
      if (w.textContent !== t) w.textContent = t;
    }
    for (const w of this._inhalt.querySelectorAll("[data-wartet]")) w.hidden = !w.wartet();
    for (const w of this._inhalt.querySelectorAll("[data-e]")) {
      const t = w.wartet && w.wartet() ? "noch kein Wert" : this._stand(w.dataset.e) + (w.dataset.mit || "");
      if (w.textContent !== t) w.textContent = t;
    }
  }
}
if (!customElements.get("energiesteuerung-einrichtung")) customElements.define("energiesteuerung-einrichtung", Einrichtung);
else {   // SEITE_NEU_V1 (wie panel.js): HA hat eine neue Fassung geladen, gezeigt wird noch die alte -- einmal je Fassung neu laden
  try {
    if (window.sessionStorage.getItem("energiesteuerung_einrichtung") !== import.meta.url) { window.sessionStorage.setItem("energiesteuerung_einrichtung", import.meta.url); (window.__energiesteuerungNeuLaden || (() => window.location.reload()))(import.meta.url); }
  } catch (e) { /* ohne Speicher kein Neuladen: keine Schleife */ }
}
