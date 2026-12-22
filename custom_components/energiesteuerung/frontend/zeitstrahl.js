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

const ZS_VERSION = "ZEITSTRAHL_V6";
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
const NEU_NACH_FEHLER = 60000;       // nach einem Fehler schon nach 1 min wieder versuchen
const LUECKE = 20 * 60000;           // Messluecke > 20 min: Linie bricht ab
const LIVE_MAX = 120;
const PLAN_NULL = "kein Plan geliefert";
const KLEIN_KW = 0.05;               // darunter gilt eine Leistung in der Ablese-Leiste als 0 (Rauschen der Zaehler)
const PUFFER_FASSUNG = "PUFFER_VOLL_V1";   // PUFFER_PROZENT_V1: Feld puffer_voll der Plan-Datei (zeitstrahl.py V12)

// Reihen. rollen = Alternativen; jede Alternative = Liste von Rollen-Schluesseln, deren Entities summiert werden ('-' davor: abziehen).
// Die erste Alternative, die der Standort ganz hat, gilt. spur: strom | preis | akku | puffer | band | intern (nur gerechnet) | null (nur Ablesen).
// platz: das Ding (Platz des Katalogs), zu dem die Reihe gehoert (SCHEMA_SPUREN_V1; "verbraucher" = irgendein gemessenes Geraet); ab: Schwelle, ab der eine Zahl
// "an" heisst (zweite Alternative einer Bandreihe).
// stapel: Lage im Verbrauchs-Stapel (STROM_STAPEL_V1); zeile: Bandzeile (zwei Reihen teilen eine Zeile: hell = frei, dunkel = laeuft).
const ABGAS_BRENNT_C = 80;           // wie anlagenbild.js: ohne die Vorlage "Holz brennt" gilt der Kessel ab dieser Abgastemperatur als brennend
const REIHEN = [
  { name: "pv", titel: "PV", platz: ["pv", "pv_zusatzakku"], spur: "strom", art: "flaeche", ziel: "kW", rollen: [["pv.w"], ["pv.ac_w"]] },
  { name: "haus", titel: "Haushalt", spur: "strom", art: "flaeche", stapel: 1, ziel: "kW", abgeleitet: "haus" },
  { name: "geraete", titel: "Ger\u00e4te", spur: "strom", art: "flaeche", stapel: 2, ziel: "kW", verbraucher: true, platz: "verbraucher" },
  { name: "wp", titel: "W\u00e4rmepumpe", spur: "strom", art: "flaeche", stapel: 3, ziel: "kW", betrag: true, platz: "waermepumpe", rollen: [["wp.el_w"]] },
  { name: "auto", titel: "Auto", spur: "strom", art: "flaeche", stapel: 4, ziel: "kW", platz: "auto", rollen: [["auto.w"]] },
  { name: "heizstab", titel: "Heizstab", spur: "strom", art: "flaeche", stapel: 5, ziel: "kW", platz: "heizstab", rollen: [["heizstab.w"]] },   // HEIZSTAB_SPUR_V1
  { name: "netz", titel: "aus dem Netz", spur: "strom", art: "flaeche", ziel: "kW", nurPositiv: true, unten: true, rollen: [["netz.w"]] },   // NETZ_UNTEN_V1
  { name: "netzladen", titel: "davon l\u00e4dt den Akku", spur: "strom", art: "flaeche", ziel: "kW", nurPositiv: true, unten: true, platz: "hausakku", abgeleitet: "netzladen" },   // STROM_STAPEL_V1
  { name: "akku", titel: "Akku", spur: "akku", art: "linie", ziel: "%", platz: "hausakku", rollen: [["akku.soc"]] },
  { name: "puffer", titel: "Puffer", spur: "puffer", art: "linie", ziel: null, platz: "puffer",
    rollen: [["puffer.inhalt_kwh"], ["puffer.mitte_c"], ["puffer.oben_c"], ["puffer.unten_c"]] },
  { name: "preis", titel: "Strompreis", spur: "preis", art: "stufe", ziel: "ct", rollen: [["preis.jetzt_eur_kwh"]] },
  { name: "wp_laeuft", titel: "W\u00e4rmepumpe l\u00e4uft", spur: "band", art: "band", zeile: "wp", platz: "waermepumpe", rollen: [["wp.verdichter"]] },
  { name: "wp_frei", titel: "W\u00e4rmepumpe darf laufen", spur: "band", art: "band", zeile: "wp", hell: true, platz: "waermepumpe", rollen: [["wp.sg4"]] },
  { name: "solar", titel: "Solar liefert", spur: "band", art: "band", zeile: "solar", platz: "solarthermie", rollen: [["solar.pumpe_an"], ["solar.pumpe"]] },
  { name: "holz", titel: "Holz brennt", spur: "band", art: "band", zeile: "holz", platz: "holzkessel", ab: ABGAS_BRENNT_C, rollen: [["holz.brennt"], ["kessel.abgas_c"]] },
  { name: "hk_haus", titel: "Heizkreis Haus an", spur: "band", art: "band", zeile: "hk_haus", rollen: [["hk.pumpe"]] },
  { name: "hk_ng", titel: "Heizkreis Nebengeb\u00e4ude an", spur: "band", art: "band", zeile: "hk_ng", rollen: [["ng.pumpe"]] },
  { name: "aussen", titel: "Au\u00dfen", spur: null, art: "linie", ziel: null, rollen: [["aussen.kessel_c"]] },
  { name: "warmwasser", titel: "Warmwasser", spur: "extra", art: "linie", ziel: null, platz: "warmwasser", rollen: [["ww.unten_c"], ["ww.oben_c"], ["ww.eta_c"]] },   // WW_SPUR_V1: Messung und Plan (zeitstrahl.py V15)
  { name: "_akku", titel: "Akku-Leistung", spur: "intern", ziel: "kW", rollen: [["akku.w_evcc"], ["akku.entlade_w", "-akku.lade_w"]] },
  { name: "untergrenze", titel: "Untergrenze", spur: "akku", art: "grenze", ziel: "%", platz: "hausakku", rollen: [["akku.floor_wp"]] },   // AKKU_HALTEN_ANZEIGE_V1
  { name: "_zusatz", titel: "Zusatzakku-Abgabe", spur: "intern", ziel: "kW", rollen: [["d2.batterie_w"]] },   // PV_OHNE_ZUSATZAKKU_V1 (> 0 gibt ab)
];
// Bandzeilen in dieser Reihenfolge, Beschriftung im Bild
const ZEILEN = [["wp", "WP"], ["holz", "Holz"], ["solar", "Solar"], ["hk_haus", "HK Haus"], ["hk_ng", "HK Neben"]];   // Namen im linken Rand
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
// Farben nach Okabe-Ito (farbenblind-tauglich); die Bedeutung steht zusaetzlich als Form (Linie, Flaeche, Schraffur) oder Wort.
const FARBE = {
  pv: "#c99a00", haus: "#0072b2", geraete: "#cc79a7", wp: "#2a9d8f", auto: "#5e3c99", heizstab: "#8c4a2f", netz: "#d55e00", netzladen: "#d55e00", akku: "#009e73",
  puffer: "#b03a2e", preis: "#4a5560", wp_laeuft: "#2a9d8f", wp_frei: "#2a9d8f", solar: "#c99a00", holz: "#9c6b30",
  hk_haus: "#4f6d8a", hk_ng: "#8fa6bd", aussen: "#4f6d8a", extra: "#868e96",
};
// LADEPUNKTE_V1: je Ladepunkt eine Linie (Plan), Toene der Auto-Farbe, Reihenfolge nach Nummer
const LP_FARBE = ["#5e3c99", "#9a7fd1", "#3b2370", "#c3b1e8"];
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

class EnergiesteuerungZeitstrahl extends HTMLElement {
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
    this._zeigt = null;        // ABLESE_LEISTE_V1: {t (Zeigerlage ms), fest} oder null (= jetzt)
    this._sichtbar = () => { if (!document.hidden) this._pruefeAbruf(); };
    this._aussen = (e) => {   // ABLESE_LEISTE_V1: ein Tipp/Klick ausserhalb des Bildes und der Leiste loest den festen Zeitpunkt
      if (!this._zeigt || !this._zeigt.fest) return;
      const pfad = typeof e.composedPath === "function" ? e.composedPath() : [];
      if (pfad.indexOf(this._elBild) >= 0 || pfad.indexOf(this._elAblese) >= 0) return;
      this._loesen();
    };
    this.attachShadow({ mode: "open" });
    this._bauen();
  }

  // ---- Eigenschaften ----
  set anzeige(a) { this._anzeige = a || null; this._aufloesen(); this._neueIds(); this._planEinhaengen(); this._pruefeAbruf(); this._zeichnen(); }
  get anzeige() { return this._anzeige; }
  set hass(h) {
    const erstes = !this._hass;
    this._hass = h || null;
    if (erstes) this._zeichnen();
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
    this._plan = neu; this._planEinhaengen(); this._zeichnen();
  }
  get plan() { return this._plan; }

  connectedCallback() {
    this._takt = window.setInterval(() => { if (!document.hidden) { this._pruefeAbruf(); if (this._elStand) this._kopfZeichnen(); } }, 30000);   // Alter laeuft mit der Uhr
    document.addEventListener("visibilitychange", this._sichtbar);
    window.addEventListener("pointerdown", this._aussen, true);
    if (window.ResizeObserver && !this._ro) {
      this._ro = new ResizeObserver(() => {
        const b = Math.round(this.clientWidth || 0);
        if (b && Math.abs(b - this._breite) > 16) this._zeichnen();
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
    if (this._ro) { this._ro.disconnect(); this._ro = null; }
  }

  // Fuer Pruefungen: was das Element zeichnet (ohne DOM zu lesen).
  reihen() {
    return this._reihen.filter((r) => r.def.spur !== "intern").map((r) => ({
      name: r.def.name, titel: r.def.titel, spur: r.def.spur, einheit: r.einheit, haupt: r.haupt, quelle: this._quelle(r),
      nurPlan: !r.terme && !r.abgeleitet, mess: r.mess ? Array.from(r.mess) : [], live: r.live.slice(),
      plan: r.plan ? r.plan.punkte.slice() : [], eigen: !!(r.plan && r.plan.eigen),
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
      .kopf { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 14px; }
      .kopf h2 { font-size: 18px; font-weight: 500; margin: 0; }
      .stand { font-size: 13px; color: var(--secondary-text-color); }
      .alt { color: var(--error-color, #c62828); font-weight: 600; }
      .fehler { font-size: 14px; color: var(--error-color, #c62828); margin-top: 4px; }
      .fehler:empty { display: none; }
      .ablese { position: sticky; top: 0; z-index: 2; margin: 8px 0 4px; padding: 6px 10px; border-radius: 10px;
        background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, rgba(0,0,0,.14));
        box-shadow: 0 2px 6px rgba(0,0,0,.08); display: grid; grid-template-columns: 150px 1.3fr 1fr 1fr 44px; gap: 2px 14px;
        font-size: 14px; line-height: 1.35; min-height: 44px; box-sizing: border-box; }
      .ablese.fest { border-color: var(--primary-text-color, #2b3440); }
      .ablese .zeit b { font-size: 16px; display: block; }
      .ablese .art { display: inline-block; font-size: 12px; padding: 0 6px; border-radius: 8px; margin-top: 2px; }
      .ablese .art.gemessen { background: rgba(0,114,178,.14); color: inherit; }
      .ablese .art.plan { border: 1px dashed var(--secondary-text-color, #5f6b78); color: inherit; }
      .ablese .tipp { display: block; font-size: 12px; color: var(--secondary-text-color); margin-top: 2px; }
      .ablese .gr { min-width: 0; }
      .ablese .gk { display: block; font-size: 12px; font-weight: 600; letter-spacing: .02em; color: var(--secondary-text-color); text-transform: uppercase; }
      .ablese .gz { display: flex; align-items: baseline; gap: 0 4px; white-space: nowrap; min-width: 0; }
      .ablese .gz .wo { overflow: hidden; text-overflow: ellipsis; min-width: 0; flex: 0 1 auto; }
      .ablese .gz .za, .ablese .gz .za + .neben { flex: none; }
      .ablese .gz[data-reihe="verbrauch"] .wo { flex: none; }   /* "Verbrauch" bleibt lesbar; reicht der Platz nicht, kuerzt die Aufteilung (sie steht ganz an der Kachel) */
      .ablese .gz[data-reihe="verbrauch"] .za + .neben { flex: 0 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; font-size: 13px; }
      .ablese .gz.breit { white-space: normal; }
      .ablese .gz.breit .wo { overflow: visible; }
      .ablese .gz.leer { color: var(--secondary-text-color); }
      .ablese .gz .neben { color: var(--secondary-text-color); }
      .ablese .gz.neben { color: var(--secondary-text-color); font-size: 13px; }
      .ablese .los { font: inherit; font-size: 22px; line-height: 1; width: 44px; height: 44px; border-radius: 22px; border: 1px solid var(--divider-color, #ccc);
        background: none; color: inherit; cursor: pointer; align-self: start; }
      .ablese .los[hidden] { display: block; visibility: hidden; }   /* Platz bleibt: die Leiste waechst beim ersten Tipp nicht */
      .ablese i.sw { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 4px; vertical-align: -1px; }
      .schmal .ablese { grid-template-columns: 1fr 44px; gap: 2px 8px; font-size: 13px; padding: 5px 8px; }
      .schmal .ablese .zeit { grid-column: 1; }
      .schmal .ablese .los { grid-column: 2; grid-row: 1; }
      .schmal .ablese .raster { grid-column: 1 / -1; display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 1px 10px; }
      .schmal .ablese .gz.breit { grid-column: 1 / -1; min-height: 2.7em; }   /* zwei Zeilen reserviert: die Hoehe bleibt fest */
      .schmal .ablese .tipp { display: inline; margin-left: 6px; }
      .schmal .ablese .zeit b { display: inline; font-size: 15px; margin-right: 6px; }
      .legende { margin: 8px 0 2px; display: grid; gap: 4px; }
      .lg { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 6px; font-size: 13px; }
      .lg .lk { font-size: 12px; font-weight: 600; text-transform: uppercase; color: var(--secondary-text-color); min-width: 56px; }
      .chip { font: inherit; font-size: 13px; color: inherit; background: none; border: 1px solid var(--divider-color, rgba(0,0,0,.12));
        border-radius: 12px; padding: 2px 8px; cursor: pointer; min-height: 26px; display: inline-flex; align-items: center; box-sizing: border-box; }
      .chip[disabled], span.chip { cursor: default; }
      .chip i, .lg i { display: inline-block; width: 14px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }
      .chip i.linie { height: 3px; vertical-align: 3px; }
      .lg .satz2 { color: var(--secondary-text-color); font-size: 12px; }
      .schmal .chip { font-size: 12px; padding: 1px 6px; min-height: 24px; }
      .schmal .lg { gap: 3px 4px; }
      .schmal .lg .lk { min-width: 0; width: 100%; }
      details.lgk > summary { cursor: pointer; font-size: 13px; color: var(--secondary-text-color); padding: 4px 0; min-height: 28px; }
      .bild { width: 100%; outline: none; }
      .bild:focus-visible { box-shadow: 0 0 0 2px var(--primary-color, #03a9f4); border-radius: 4px; }
      .bild svg { display: block; width: 100%; height: auto; touch-action: pan-y; user-select: none; -webkit-user-select: none; cursor: crosshair; }
      svg .t { fill: var(--secondary-text-color, #66727f); font-size: 11px; }
      svg .t.ohne { fill-opacity: .45; }
      svg .tl { fill: var(--primary-text-color, #2b3440); font-size: 12px; font-weight: 600; paint-order: stroke;
        stroke: var(--card-background-color, #fff); stroke-width: 3px; stroke-linejoin: round; }
      svg .tb { fill: var(--primary-text-color, #2b3440); font-size: 11px; paint-order: stroke;
        stroke: var(--card-background-color, #fff); stroke-width: 3px; stroke-linejoin: round; }
      svg .tk { fill: var(--secondary-text-color, #66727f); font-size: 11px; paint-order: stroke;
        stroke: var(--card-background-color, #fff); stroke-width: 3px; stroke-opacity: .85; stroke-linejoin: round; }
      svg .tp { fill: var(--primary-text-color, #2b3440); font-size: 13px; }
      svg .tpb { fill: var(--primary-text-color, #2b3440); font-size: 13px; font-weight: 700; }
      svg .gitter { stroke: var(--divider-color, #e4ebf2); fill: none; }
      svg .tag { stroke: var(--secondary-text-color, #b9c2cc); stroke-opacity: .45; fill: none; }
      svg .jetzt { stroke: var(--primary-text-color, #2b3440); stroke-width: 1.5; }
      svg .schleier { fill: var(--card-background-color, #fff); fill-opacity: .38; pointer-events: none; }
      svg .zukunft { fill: var(--secondary-background-color, #eef1f5); fill-opacity: .6; }
      svg path.r { pointer-events: none; }
      svg line.mauslinie { stroke: #1565c0; stroke-width: 1.5; stroke-dasharray: 5 3; pointer-events: none; }
      svg g.fahne rect { fill: #1565c0; }
      svg g.fahne text { fill: #fff; font-size: 11px; font-weight: 600; }
      svg .null { stroke: var(--primary-text-color, #2b3440); stroke-opacity: .7; stroke-width: 1.3; }
      .absicht { margin-top: 10px; border-top: 1px solid var(--divider-color, rgba(0,0,0,.12)); padding-top: 8px; }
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
    `;
    const karte = document.createElement("div");
    karte.className = "karte";
    const kopf = document.createElement("div");
    kopf.className = "kopf";
    const h2 = document.createElement("h2");
    h2.textContent = "Zeitstrahl";
    this._elStand = document.createElement("span");
    this._elStand.className = "stand";
    this._elStand.setAttribute("data-rolle", "verlauf-stand");
    this._elPlanStand = document.createElement("span");
    this._elPlanStand.className = "stand";
    this._elPlanStand.setAttribute("data-rolle", "plan-stand");
    kopf.append(h2, this._elStand, this._elPlanStand);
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
    this._elLegende.addEventListener("click", (e) => {
      const b = e.target.closest ? e.target.closest("button[data-haupt]") : null;
      if (b) this._mehrInfo(b.getAttribute("data-haupt"));
    });
    this._elBild = document.createElement("div");
    this._elBild.className = "bild";
    this._elBild.tabIndex = 0;
    this._elBild.setAttribute("role", "group");
    this._elBild.setAttribute("aria-label", "Zeitstrahl: mit der Maus oder dem Finger ablesen, Pfeiltasten verschieben, Esc l\u00f6st");
    this._zieht = null;   // Touch/Stift: pointerId, solange der Finger auf dem Bild ist
    this._mausRaf = 0;
    this._wartet = null;
    this._elBild.addEventListener("pointermove", (e) => {
      if (e.pointerType === "mouse") {
        if (this._zeigt && this._zeigt.fest) return;   // fest gesetzt: Ueberfahren aendert nichts (Klick setzt neu)
        const z = this._zeitBei(e.clientX);
        if (z === null) { this._zeigenJetzt(); return; }
        this._wartet = { t: z.t, fest: false };
        if (!this._mausRaf) this._mausRaf = window.requestAnimationFrame(() => { this._mausRaf = 0; const w = this._wartet; this._wartet = null;
          if (w && !(this._zeigt && this._zeigt.fest && !w.fest)) this._zeigen(w.t, w.fest); });
        return;
      }
      if (this._zieht !== e.pointerId) return;   // Touch/Stift: nur solange der Finger auf dem Bild liegt (waagrecht ziehen)
      const z = this._zeitBei(e.clientX);
      if (z) { this._wartet = { t: z.t, fest: true }; if (!this._mausRaf) this._mausRaf = window.requestAnimationFrame(() => { this._mausRaf = 0; const w = this._wartet; this._wartet = null; if (w) this._zeigen(w.t, true); }); }
    });
    this._elBild.addEventListener("pointerdown", (e) => {
      if (e.pointerType === "mouse") return;   // Maus: Klick (unten)
      const z = this._zeitBei(e.clientX);
      if (!z) return;
      this._zieht = e.pointerId;
      this._zeigen(z.t, true);
    });
    const ende = (e) => { if (this._zieht === e.pointerId) this._zieht = null; };
    this._zeiger = null;
    this._elBild.addEventListener("pointerup", (e) => { if (e.pointerType === "mouse") this._zeiger = { x: e.clientX, y: e.clientY }; ende(e); });
    this._elBild.addEventListener("pointercancel", ende);   // senkrecht gewischt: die Seite scrollt, der Zeitpunkt bleibt
    this._elBild.addEventListener("pointerleave", (e) => { if (e.pointerType === "mouse" && !(this._zeigt && this._zeigt.fest)) this._zeigenJetzt(); });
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
    karte.append(kopf, this._elFehler, this._elAblese, this._elBild, this._elLegende, this._elAbsicht);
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
        if (d.art === "verbraucher" && feld === "w") for (const id of ids) if (!verbr.some((v) => v.id === id)) verbr.push({ id: id });
      }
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
    const liste = [];
    for (const def of REIHEN) {
      let terme = null, einheit = null, altIdx = -1;
      if (def.verbraucher) {
        if (verbr.length) terme = verbr.map((v) => ({ id: v.id, vz: 1 }));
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
    // Haus braucht PV und Netz; fehlt eins, faellt Haus weg.
    const hat = (n) => liste.some((r) => r.def.name === n && r.terme);
    for (const r of liste) if (r.def.abgeleitet === "haus" && !((hat("pv") || this._ohnePv()) && hat("netz"))) r.fehlt = true;
    for (const r of liste) if (r.def.abgeleitet === "netzladen" && !(hat("netz") && hat("_akku") && this._hatPlatz(r.def.platz))) r.fehlt = true;   // STROM_STAPEL_V1: gemessen nur mit Netz und Akku-Leistung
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
      if (r.def.betrag) v = Math.abs(v);
      s += t.vz * f * v;
      n++;
    }
    if (n && r.def.ab !== undefined && r.altIdx === 1) return s >= r.def.ab ? 1 : 0;   // DASHBOARD_SCHEMA_V1: Abgas statt "brennt"
    return n ? s : NaN;
  }
  // akkuTot: die Akku-Leistung ist zugeordnet, fehlt aber gerade -- dann keine Zahl statt einer falschen (Laden gaelte sonst als Haushalt)
  _haus(wert, akkuTot) {
    const pv = this._ohnePv() ? 0 : wert("pv"), netz = wert("netz");
    if (!isFinite(pv) || !isFinite(netz)) return NaN;
    const z = (n) => { const v = wert(n); return isFinite(v) ? v : 0; };
    const pvR = this._reihen.find((r) => r.def.name === "pv"), ac = pvR && pvR.terme && pvR.altIdx === 1;   // nur die AC-Leistung des Wechselrichters: der Akku steckt darin
    if (akkuTot && !ac) return NaN;
    return Math.max(0, pv + netz + (ac ? 0 : z("_akku")) - z("wp") - z("geraete") - z("auto") - z("heizstab"));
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
    if (!this._planOk()) return NaN;
    const p = this._plan.puffer_voll;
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
      if (!pr || typeof pr.name !== "string" || !Array.isArray(pr.punkte)) continue;
      const pk = pr.punkte.filter((p) => Array.isArray(p) && p.length > 1 && isFinite(Number(p[0])))
        .map((p) => [Number(p[0]) * 1000, zahlAus(p[1])]).sort((a, b) => a[0] - b[0]);
      let r = this._reihen.find((x) => x.def.name === pr.name && x.def.spur !== "intern");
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
    pzt();
  }

  // ---- Abruf ----
  _neueIds() {   // DASHBOARD_SCHEMA_V1: nach "Konfigurieren" kennt das Modell Entities ohne Verlauf -- gleich holen statt bis zu 5 min spaeter
    if (!this._fehler && this._ids().some((id) => !this._quelleId || this._quelleId[id] === undefined)) this._naechster = 0;
  }
  _pruefeAbruf() {
    if (!this._hass || !this._anzeige || this._holt || !this.isConnected) return;
    if (document.hidden) return;
    if (Date.now() < this._naechster) return;
    this._abrufen();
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
    const st = (hass && hass.states) || {};
    const mitStat = ids.filter((id) => id.indexOf("sensor.") === 0 &&
      !(st[id] && st[id].attributes && st[id].attributes.state_class === undefined && st[id].attributes.unit_of_measurement === undefined));
    const start = new Date(T0).toISOString(), ende = new Date(jetzt).toISOString();
    const roh = {}, quelle = {};
    try {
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
      this._roh = roh;
      this._quelleId = quelle;
      this._T0 = T0;
      this._jetzt = jetzt;
      this._standMs = jetzt;
      this._fehler = null;
      for (const r of this._reihen) r.live = [];
      this._spitze = null;   // LIVE_SPITZE_V1: regulaeres Neuzeichnen -- die Skala folgt wieder den Daten
      this._naechster = jetzt + ABRUF_ALLE;
      this._neueIds();   // das Modell kann sich waehrend des Abrufs geaendert haben
      this._rechnen();
    } catch (e) {
      const g = (e && (e.message || e.code)) || String(e);
      this._fehler = { grund: String(g), um: Date.now() };
      this._naechster = Date.now() + NEU_NACH_FEHLER;
    } finally {
      this._holt = false;
    }
    this._zeichnen();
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
    if (!h || !h.states || !isFinite(this._T0) || !this._geo) { this._merkeAlt(); return; }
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
      if (r.abgeleitet === "haus" && hatGeaendert(["pv", "netz", "_akku", "wp", "geraete", "auto", "heizstab", "_zusatz"])) {
        wert.haus = this._haus((nm) => wert[nm], akkuTot);
        geaendert.add(r);
      }
      if (r.abgeleitet === "netzladen" && hatGeaendert(["netz", "_akku", "_zusatz"])) {   // STROM_STAPEL_V1
        wert.netzladen = netzLaedt(wert.netz, wert._akku);
        geaendert.add(r);
      }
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
      const v = wert[r.def.name];
      const l = r.live;
      if (l.length && jetzt - l[l.length - 1][0] < 30000) l[l.length - 1] = [jetzt, v];
      else l.push([jetzt, v]);
      if (l.length > LIVE_MAX) l.splice(0, l.length - LIVE_MAX);
    }
    if (this._neuBild) { this._neuBild = false; this._merkeAlt(); this._zeichnen(); return; }
    let gezeichnet = false;
    if ([...geaendert].some((r) => r.def.spur === "strom")) {   // STROM_STAPEL_V1: der Stapel haengt an allen Lagen -- alle Strom-Pfade neu
      this._stapel = this._stapelSeg(this._lagen());
      for (const r of this._reihen) if (r.def.spur === "strom" && r.pfad) { r.pfad.setAttribute("d", this._d(r, r.def.name === "pv")); gezeichnet = true; }
      if (this._pvFlaeche && pvR) this._pvFlaeche.setAttribute("d", this._d(pvR));
    }
    for (const r of geaendert) {
      if (r.def.spur === "strom" || !r.pfad) continue;
      r.pfad.setAttribute("d", this._d(r)); gezeichnet = true;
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

  // STROM_STAPEL_V1: die Lagen des Verbrauchs-Stapels (Haushalt unten, dann Geraete, Waermepumpe, Auto), nur die der Standort zeigt
  _lagen() {
    return this._reihen.filter((r) => r.def.stapel && r.def.spur === "strom").sort((a, b) => a.def.stapel - b.def.stapel);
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

  _d(r, linieNull) {
    const sp = this._geo.spuren[r.def.spur === "extra" ? "x_" + r.def.name : r.def.spur];
    if (!sp) return "";
    const y = r.def.unten && sp.yUnten ? sp.yUnten : sp.y, yb = r.band || null;   // NETZ_UNTEN_V1: Bezug unter der Nulllinie
    if (r.def.stapel && r.def.spur === "strom") return this._dStapel(r, y);   // STROM_STAPEL_V1
    if (r.def.name === "netzladen" && sp.yUnten) return this._dNetzladen(r, sp.yUnten);
    let d = "";
    const linie = linieNull === true;   // PV-Linie: eine Stufenlinie nur, wo PV > 0 (nachts keine Linie auf der Null)
    if (r.mess || r.live.length) d += this._dTeil(r, this._segMess(r), linie ? "pvlinie" : (r.def.art === "band" ? "band" : r.def.art), y, yb);
    if (r.plan) {
      const yp = r.plan.eigen && sp.yPlan ? sp.yPlan : y;
      d += this._dTeil(r, this._segPlan(r), linie ? "pvlinie" : r.plan.art, yp, yb);
    }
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
    if (!this._anzeige) {
      this._elLegende.replaceChildren();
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
      if (isFinite(pa) && pa > 45) {
        const b = document.createElement("span");
        b.className = "alt";
        b.textContent = " (" + (pa < 120 ? pa + " min" : Math.round(pa / 60) + " h") + " alt)";
        this._elPlanStand.appendChild(b);
      }
    } else {
      this._elPlanStand.textContent = "Plan: " + this._planGrund();
    }
    this._elFehler.textContent = this._fehler ? "Verlauf nicht lesbar: " + this._fehler.grund + " (" + hm(this._fehler.um) + ")" : "";
  }

  // ABLESE_LEISTE_V1: Legende unter dem Bild, je Gruppe eine Zeile; Knopf = Verlauf der Reihe (more-info), Muster als Kaestchen erklaert
  _legendeZeichnen() {
    const da = (n) => this._reihen.find((r) => r.def.name === n && r.def.spur && r.def.spur !== "intern");
    const gruppe = (titel, rolle) => { const z = document.createElement("div"); z.className = "lg"; z.setAttribute("data-gruppe", rolle);
      const k = document.createElement("span"); k.className = "lk"; k.textContent = titel; z.appendChild(k); return z; };
    const chip = (z, name, text, hinter, linie) => {
      const r = name ? da(name) : null;
      const b = document.createElement(r && r.haupt ? "button" : "span");
      b.className = "chip";
      if (name) b.setAttribute("data-reihe", name);
      if (r && r.haupt) { b.setAttribute("data-haupt", r.haupt); b.title = "Verlauf"; }
      const i = document.createElement("i");
      if (linie) i.className = "linie";
      i.style.background = hinter;
      b.append(i, document.createTextNode(text + (r && r.nurPlan ? " (nur Plan)" : "")));
      z.appendChild(b);
      return b;
    };
    const satz = (z, t, rolle) => { const s = document.createElement("span"); s.className = "satz2"; s.textContent = t; if (rolle) s.setAttribute("data-rolle", rolle); z.appendChild(s); };
    const schraffur = (f) => "repeating-linear-gradient(135deg, " + f + " 0 2px, transparent 2px 5px)";
    const out = [];
    const st = gruppe("Strom", "strom");
    const lg = ["haus", "geraete", "wp", "auto", "heizstab"].filter((n) => da(n));
    if (lg.length) satz(st, "Verbrauch \u00fcbereinander:");
    for (const n of lg) chip(st, n, da(n).def.titel, FARBE[n]);
    if (da("pv")) chip(st, "pv", "PV (gelbe Linie; dar\u00fcber hinaus = mehr Sonne als Verbrauch)", FARBE.pv, true);
    if (da("netz")) chip(st, "netz", "aus dem Netz (nach unten)", FARBE.netz);
    if (da("netzladen")) chip(st, "netzladen", "davon Akku: Netz l\u00e4dt den Akku (gestreift, unten)", schraffur(FARBE.netz) + ", #fbe3d6");
    for (const r of this._reihen) if (lpFarbe(r.def.name) && r.def.spur && r.def.spur !== "intern") chip(st, r.def.name, "Ladepunkt " + r.def.titel, lpFarbe(r.def.name), true);  // LADEPUNKTE_V1
    if (da("preis")) chip(st, "preis", "Strompreis: gr\u00fcn g\u00fcnstig, rot teuer", "linear-gradient(90deg, " + ampel(0) + ", " + ampel(0.5) + ", " + ampel(1) + ")");
    if (st.childNodes.length > 1) out.push(st);
    const ak = gruppe("Akku", "akku");
    if (da("akku")) {
      chip(ak, "akku", "Ladestand", FARBE.akku, true);
      if (this._hatBand) { chip(ak, null, "\u00fcber Untergrenze (freier Akku)", "rgba(0,158,115,.28)"); chip(ak, null, "Untergrenze (Linie; darunter f\u00fcrs Haus)", "#5f6b78", true); }
      const hz = this._hz || { P: 0, K: 0, H: 0 };
      if (hz.P + hz.H) chip(ak, null, "aufgespart: Strom sp\u00e4ter teurer", schraffur("#5f6b78"));
      if (hz.K) chip(ak, null, "aufgespart: nicht ins Auto", schraffur("#7048e8"));
      if (this._akF) satz(ak, this._akF, "akku-protokoll");
      out.push(ak);
    }
    const wa = gruppe("W\u00e4rme", "waerme");
    const pr = da("puffer");
    if (pr) chip(wa, "puffer", pr.pzt && this._pVoll > 0 ? (this._hatPlatz("waermepumpe") ? "Puffer: 0 % = leer, voll = so weit die W\u00e4rmepumpe l\u00e4dt (dar\u00fcber nur mit Holz/Sonne)" : "Puffer: 0 % = leer, voll = Obergrenze im Plan") : "Puffer", FARBE.puffer, true);
    if (da("wp_laeuft") || da("wp_frei") || da("holz") || da("solar")) satz(wa, "Balken: gef\u00fcllt = l\u00e4uft/brennt" + (da("wp_frei") || this._hatPlatz("waermepumpe") ? ", Rahmen = W\u00e4rmepumpe darf laufen" : "") + "; rechts von \u201ejetzt\u201c blasser = Plan");
    if (wa.childNodes.length > 1) out.push(wa);
    const ze = gruppe("Zeit", "zeit");
    satz(ze, "links gemessen \u00b7 rechts von \u201ejetzt\u201c grau hinterlegt: Plan");
    out.push(ze);
    if (this._schmal) {   // Handy: die Legende einklappbar (sie ist lang); der Zustand bleibt beim Neuzeichnen
      const d = document.createElement("details");
      d.className = "lgk";
      d.open = !!this._legendeOffen;
      d.addEventListener("toggle", () => { this._legendeOffen = d.open; });
      const su = document.createElement("summary");
      su.textContent = "Was bedeuten Farben und Muster?";
      d.append(su, ...out);
      this._elLegende.replaceChildren(d);
    } else this._elLegende.replaceChildren(...out);
  }

  _bildZeichnen(schmal) {
    const W = Math.max(300, Math.round(this.clientWidth || (schmal ? 380 : 1000)) - 26);
    this._breite = Math.round(this.clientWidth || 0);
    const L = schmal ? 58 : 58, R = 8;   // links: Achsenzahlen und die Namen der Bandzeilen (nie Text auf den Daten)
    const jetzt = this._jetzt;
    const g = { W: W, L: L, R: R, T0: jetzt - (schmal ? VOR_SCHMAL_MS : VOR_MS), T1: jetzt + (schmal ? NACH_SCHMAL_MS : NACH_MS), spuren: {}, schmal: schmal };
    this._geo = g;
    const sicht = this._reihen.filter((r) => r.def.spur && r.def.spur !== "intern");
    const hatSpur = (s) => sicht.some((r) => r.def.spur === s);
    const extras = sicht.filter((r) => r.def.spur === "extra");
    const zeilen = ZEILEN.filter((z) => sicht.some((r) => r.def.spur === "band" && r.def.zeile === z[0]));
    let y = 20;   // darueber die Kopfzeile "gemessen | Plan"
    const spur = (name, h, lu) => { y += lu; g.spuren[name] = { y0: y, y1: y + h }; y += h; };
    if (hatSpur("preis")) spur("preis", schmal ? 16 : 20, 2);
    // NETZ_UNTEN_V1 + STROM_STAPEL_V1: EINE Skala fuer die ganze Strom-Spur (Pixel je kW oben = unten). Oben die Summe des Stapels und die PV,
    // unten der groesste Bezug (hoechstens 45 % der Spur; reicht das nicht, wird die ganze Spur gemeinsam gestaucht).
    const oben = schmal ? 120 : 160;
    let vmax = 1, bmax = 0, unterH = 0, kpx = 0, obenH = oben;
    this._stapel = this._stapelSeg(this._lagen());
    if (hatSpur("strom")) {
      for (const q of this._stapel) { let s = 0; for (const v of q.v) if (isFinite(v)) s += v; if (q.b > g.T0 && q.a < g.T1 && s > vmax) vmax = s; }
      for (const r of sicht) if (r.def.spur === "strom" && !r.def.unten && !r.def.stapel) for (const w of this._werteVon(r, false)) if (w > vmax) vmax = w;
      if (LIVE_SPITZE && this._spitze) vmax = Math.max(vmax, this._spitze.oben);   // LIVE_SPITZE_V1: die Skala waechst nur bis zum naechsten Abruf
      vmax *= 1.08;
      kpx = oben / vmax;
      const nz = sicht.filter((r) => r.def.spur === "strom" && r.def.unten);
      if (nz.length) {
        for (const r of nz) for (const w of this._werteVon(r, false)) if (w > bmax) bmax = w;
        if (LIVE_SPITZE && this._spitze) bmax = Math.max(bmax, this._spitze.unten);
        bmax *= 1.08;
        const umax = oben * 0.45 / 0.55;
        if (bmax * kpx > umax) kpx = umax / bmax;   // gemeinsam stauchen, nie nur unten
        unterH = Math.max(schmal ? 16 : 20, bmax * kpx);
      }
      obenH = Math.max(schmal ? 56 : 72, Math.min(oben, vmax * kpx));   // gestaucht: oben nur so hoch, wie die Daten auf dieser Skala brauchen
      spur("strom", obenH + unterH, 18);
    }
    if (hatSpur("akku")) spur("akku", schmal ? 54 : 64, 20);
    if (hatSpur("puffer")) spur("puffer", schmal ? 50 : 60, 20);
    for (const r of extras) { spur("x_" + r.def.name, 46, 20); g.spuren["x_" + r.def.name].eine = r; }
    if (zeilen.length) spur("band", zeilen.length * 15, 12);
    const unten = y;
    g.unten = unten;
    const H = y + 32;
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
      for (let k = st; k < vo * 0.97; k += st) { hlinie(sp.y(k)); text(L - 5, sp.y(k) + 4, zahlText(k, k % 1 ? 1 : 0), "t", "end", "achse-strom"); }
      text(L - 5, z0 + 4, "0", "t", "end", "achse-strom");
      text(L, sp.y0 - 5, schmal ? "Strom kW: \u2191 Verbrauch \u00b7 \u2193 aus dem Netz" : "Strom in kW: Verbrauch nach oben, aus dem Netz nach unten", "tl", null, "strom-titel");
      if (unterH) {   // Bezug nach unten auf DERSELBEN Skala; die Marken ohne Minus (die Spur sagt "aus dem Netz")
        const vu = unterH / kpx;
        sp.vu = vu;
        sp.yUnten = (v) => z0 + Math.max(0, Math.min(vu, v)) * kpx;
        const su = schritt3(vu);
        if (su * kpx >= 14) for (let k = su; k <= vu + 1e-9; k += su) { hlinie(sp.yUnten(k)); text(L - 5, sp.yUnten(k) + 4, zahlText(k, k % 1 ? 1 : 0), "t", "end", "achse-netz"); }
        hlinie(sp.y1);
        nullLinie = '<line class="null" x1="' + L + '" x2="' + (W - R) + '" y1="' + z0.toFixed(1) + '" y2="' + z0.toFixed(1) + '"/>';
      } else hlinie(sp.y1);
      const ev = sammeln((r) => r.def.spur === "strom", true);
      if (ev.length) sp.yPlan = lin(Math.min(0, ...ev), Math.max(...ev) || 1, sp.y0, z0);
    }
    if (g.spuren.akku) {
      const sp = g.spuren.akku;
      sp.y = lin(0, 100, sp.y0, sp.y1);
      for (const k of [0, 50, 100]) { hlinie(sp.y(k)); text(L - 5, sp.y(k) + 4, "" + k, "t", "end"); }
      text(L, sp.y0 - 5, "Akku %", "tl");
      const ev = sammeln((r) => r.def.spur === "akku", true);
      if (ev.length) sp.yPlan = lin(Math.min(...ev), Math.max(...ev) + 1e-9, sp.y0, sp.y1);
    }
    const freieSkala = (name, filter, titel, zahlen) => {
      const sp = g.spuren[name];
      if (!sp) return;
      const v = sammeln(filter, false);
      let lo = v.length ? Math.min(...v) : 0, hi = v.length ? Math.max(...v) : 1;
      const pad = Math.max(0.5, (hi - lo) * 0.1);
      lo -= pad; hi += pad;
      sp.y = lin(lo, hi, sp.y0, sp.y1);
      hlinie(sp.y1);
      if (zahlen) {
        text(L - 5, sp.y0 + 9, zahlText(hi, hi - lo < 5 ? 1 : 0), "t", "end");
        text(L - 5, sp.y1 + 3, zahlText(lo, hi - lo < 5 ? 1 : 0), "t", "end");
      }
      if (titel) text(L, sp.y0 - 5, titel, "tl");
      const ev = sammeln(filter, true);
      if (ev.length) {
        const a = Math.min(...ev), b = Math.max(...ev), p2 = Math.max(0.5, (b - a) * 0.1);
        sp.yPlan = lin(a - p2, b + p2, sp.y0, sp.y1);
        const er = sicht.find((r) => filter(r) && r.plan && r.plan.eigen);
        if (zahlen) text(W - R - 4, sp.y0 - 5, "Plan in " + (er.plan.einheit || "?") + ": " + zahlText(a - p2, 0) + "\u2013" + zahlText(b + p2, 0), "t", "end");
      }
    };
    const pr = sicht.find((r) => r.def.spur === "puffer");
    if (g.spuren.puffer && pr && pr.pzt && this._pVoll > 0) {   // PUFFER_PROZENT_V1: 0 = leer, 100 = voll
      const sp = g.spuren.puffer;
      const v = sammeln((r) => r.def.spur === "puffer", false);
      const hi = Math.max(100, Math.ceil((v.length ? Math.max(...v) : 0) * 1.05 / 10) * 10);
      sp.y = lin(0, hi, sp.y0, sp.y1);
      for (const k of [0, 50]) { hlinie(sp.y(k)); text(L - 5, sp.y(k) + 4, "" + k, "t", "end"); }
      strich += "M" + L + "," + sp.y(100).toFixed(1) + "H" + (W - R);
      text(L - 5, sp.y(100) + 4, "voll", "t", "end", "puffer-voll");
      if (hi > 100 && sp.y(100) - sp.y0 > 16) text(L - 5, sp.y0 + 9, "" + hi, "t", "end");
      text(L, sp.y0 - 5, "Puffer %", "tl", null, "puffer-titel");
    } else {
      freieSkala("puffer", (r) => r.def.spur === "puffer", "Puffer" + (pr && (pr.einheit || pr.altIdx === 0) ? " " + (pr.einheit || "kWh") : ""), true);
    }
    freieSkala("preis", (r) => r.def.spur === "preis", "", false);
    if (g.spuren.preis) text(L - 5, g.spuren.preis.y0 + (schmal ? 12 : 14), "Preis", "t", "end", "preis-titel");
    for (const r of extras) freieSkala("x_" + r.def.name, (x) => x === r, r.def.titel + (r.einheit ? " " + r.einheit : ""), true);
    if (g.spuren.band) {
      const sp = g.spuren.band;
      sp.y = () => sp.y0;
      let leerGesagt = false;
      zeilen.forEach((z, k) => {
        const yy = sp.y0 + k * 15;
        for (const r of sicht) if (r.def.spur === "band" && r.def.zeile === z[0]) r.band = [yy + 2, yy + 13];
        if (k) gitter += "M" + L + "," + yy.toFixed(1) + "H" + (W - R);
        const rz = sicht.filter((r) => r.def.spur === "band" && r.def.zeile === z[0]);   // ohne gemessenen Wert im Fenster: Name grau + EIN Hinweis (nie eine stumme "aus"-Zeile)
        const ohne = !rz.some((r) => (r.mess && Array.from(r.mess).some((v) => isFinite(v))) || r.live.some((l) => isFinite(l[1])));
        text(L - 5, yy + 11.5, z[1], ohne ? "t ohne" : "t", "end", "band-titel");
        if (ohne && !leerGesagt) { leerGesagt = true; text(L + 6, yy + 11.5, "graue Namen: keine Messdaten", "tk", null, "band-leer"); }
      });
    }
    // Zeitraster: Stunden (6 h) und Mitternacht
    let tage = "";
    for (let t = Math.ceil(g.T0 / 3600000) * 3600000; t <= g.T1; t += 3600000) {
      const d = new Date(t);
      if (d.getMinutes() !== 0) continue;
      const xx = this._x(t).toFixed(1);
      if (d.getHours() === 0) {
        tage += "M" + xx + ",20V" + (unten + 4);
        text(+xx + 3, unten + 28, this._tagName(t, jetzt), "tl");
      } else if (d.getHours() % 6 === 0) {
        gitter += "M" + xx + "," + (g.spuren.strom ? g.spuren.strom.y0 : 20) + "V" + unten;
        text(xx, unten + 13, zweistellig(d.getHours()), "t", "middle", "stunde");
      }
    }
    const xj = this._x(jetzt);
    svg += '<defs><pattern id="zsN" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#fbe3d6"/><rect width="2.4" height="6" fill="' + FARBE.netz + '"/></pattern></defs>';
    svg += '<rect class="zukunft" x="' + xj.toFixed(1) + '" y="18" width="' + (W - R - xj).toFixed(1) + '" height="' + (unten - 16) + '"/>';
    svg += this._preisFarbe(g);   // PREIS_FARBE_V1: Baender unter Gitter und Stufenlinie
    svg += '<path class="gitter" d="' + gitter + '"/><path class="tag" d="' + tage + '"/>';
    if (strich) svg += '<path class="voll" d="' + strich + '" stroke="' + FARBE.puffer + '" stroke-opacity=".6" stroke-dasharray="4 3" fill="none"/>';
    svg += this._akkuUnten(g, schmal);   // AKKU_HALTEN_ANZEIGE_V1: Baender und Schraffur unter der Akku-Linie
    // Reihen: je Reihe EIN Pfad; Reihenfolge: PV-Flaeche, Stapel, Netz, Schraffur, PV-Linie, die anderen Spuren, Baender
    const pfad = (r, attr, d) => '<path data-reihe="' + esc(r.def.name) + '"' + (r.haupt ? ' data-haupt="' + esc(r.haupt) + '"' : "") + " " + attr + ' d="' + (d === undefined ? this._d(r) : d) + '"/>';
    const pvR = sicht.find((r) => r.def.name === "pv");
    if (pvR) svg += '<path class="pvf" pointer-events="none" fill="' + FARBE.pv + '" fill-opacity=".16" stroke="none" d="' + this._d(pvR) + '"/>';
    for (const r of this._lagen()) svg += pfad(r, 'class="r stapel" fill="' + FARBE[r.def.name] + '" fill-opacity=".78" stroke="var(--card-background-color, #fff)" stroke-opacity=".7" stroke-width=".5"');
    const nz = sicht.find((r) => r.def.name === "netz"), nl = sicht.find((r) => r.def.name === "netzladen");
    if (nz) svg += pfad(nz, 'class="r" fill="' + FARBE.netz + '" fill-opacity=".22" stroke="' + FARBE.netz + '" stroke-width="1.4"');
    if (nl) svg += pfad(nl, 'class="r netzladen" fill="url(#zsN)" stroke="' + FARBE.netz + '" stroke-width="1"');   // haengt unten an der Netz-Saeule
    if (pvR) svg += pfad(pvR, 'class="r pvl" fill="none" stroke="' + FARBE.pv + '" stroke-width="2.2" stroke-linejoin="round"', this._d(pvR, true));
    for (const r of sicht) {
      if (r.def.spur === "strom" && (r.def.stapel || r.def.name === "pv" || r.def.name === "netz" || r.def.name === "netzladen")) continue;
      const f = FARBE[r.def.name] || lpFarbe(r.def.name) || FARBE.extra;
      const art = r.def.art;
      if (art === "grenze") continue;   // AKKU_HALTEN_ANZEIGE_V1: als Band in _akkuUnten
      let attr;
      if (art === "band") attr = r.def.hell ? 'class="r band" fill="none" stroke="' + f + '" stroke-width="1.4"' : 'class="r band" fill="' + f + '" stroke="none"';   // darf laufen = Rahmen, laeuft = gefuellt
      else if (art === "flaeche") attr = 'class="r" fill="' + f + '" fill-opacity=".28" stroke="' + f + '" stroke-width="1.6"';
      else attr = 'class="r" fill="none" stroke="' + f + '" stroke-width="' + (r.def.spur === "preis" ? 1.4 : 2.2) + '" stroke-linejoin="round"';
      svg += pfad(r, attr);
    }
    svg += nullLinie;
    svg += '<rect class="schleier" x="' + xj.toFixed(1) + '" y="18" width="' + (W - R - xj).toFixed(1) + '" height="' + (unten - 16) + '"/>';
    if (!this._planOk()) {
      const sp = g.spuren.strom || g.spuren.akku || { y0: 20, y1: 60 };
      const mitte = (xj + W - R) / 2, breite = W - R - xj - 12;
      const zeilen2 = this._umbrechen(this._planGrund(), Math.max(12, Math.floor(breite / 7.2)));
      let yy = (sp.y0 + sp.y1) / 2 - (zeilen2.length * 16) / 2;
      text(mitte, yy, "Plan", "tpb", "middle");
      for (const z of zeilen2) { yy += 16; text(mitte, yy, z, "tp", "middle"); }
    }
    // Kopfzeile ueber dem Bild: links gemessen, rechts Plan
    text(xj - 24, 13, "\u2190 gemessen", "tl", "end", "kopf-gemessen");
    text(xj, 13, "jetzt", "tl", "middle", "kopf-jetzt");
    text(xj + 24, 13, "Plan \u2192", "tl", null, "kopf-plan");
    svg += achse.join("");
    svg += '<line class="jetzt" x1="' + xj.toFixed(1) + '" x2="' + xj.toFixed(1) + '" y1="17" y2="' + (unten + 2) + '"/>';
    svg += '<line class="mauslinie" x1="0" x2="0" y1="18" y2="' + (unten + 2) + '" style="display:none"/>';
    for (const yf of [unten + 2]) svg += '<g class="fahne" data-y="' + yf + '" style="display:none"><rect x="-18" y="0" width="36" height="15" rx="4"/><text x="0" y="11" text-anchor="middle"></text></g>';
    this._elBild.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Zeitstrahl">' + svg + "</svg>";
    this._svg = this._elBild.firstChild;
    this._elJetzt = this._svg.querySelector("line.jetzt");
    this._elLinie = this._svg.querySelector("line.mauslinie");
    this._elFahnen = Array.from(this._svg.querySelectorAll("g.fahne"));
    this._elStunden = Array.from(this._svg.querySelectorAll("text[data-rolle=stunde]"));
    this._pvFlaeche = this._svg.querySelector("path.pvf");
    for (const r of this._reihen) r.pfad = null;
    for (const p of this._svg.querySelectorAll("path[data-reihe]")) {
      const r = this._reihen.find((x) => x.def.name === p.getAttribute("data-reihe"));
      if (r) r.pfad = p;
    }
  }
  _tagName(t, jetzt) {
    const d = new Date(t), j = new Date(jetzt);
    if (d.toDateString() === j.toDateString()) return "heute";
    if (d.toDateString() === new Date(jetzt + 86400000).toDateString()) return "morgen";
    if (d.toDateString() === new Date(jetzt - 86400000).toDateString()) return "gestern";
    return TAG[d.getDay()] + " " + d.getDate() + "." + (d.getMonth() + 1) + ".";
  }

  // ---- AKKU_HALTEN_ANZEIGE_V1: Akku-Spur wie das alte Bild (dash2/zeitstrahl_karte.js V7) ----
  // Feld akku_halten der Plan-Datei, nur in bekannter Form; sonst null (die Seite zeichnet dann wie V1).
  _halten() {
    if (!this._planOk()) return null;
    const h = this._plan.akku_halten;
    if (!h || typeof h !== "object" || h.fassung !== HALTEN_FASSUNG || typeof h.gemessen !== "string") return null;
    const sch = Number(h.schritt), ab = Number(h.ab);
    if (!(sch > 0) || typeof h.ab !== "number" || !isFinite(ab)) return null;
    return { sch: sch * 1000, ab: ab * 1000, codes: h.gemessen, w: Array.isArray(h.gemessen_w) ? h.gemessen_w : [],
      plan: Array.isArray(h.plan) ? h.plan : [], status: typeof h.status === "string" ? h.status : "" };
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
  _akkuUnten(g, schmal) {
    void schmal;
    const sp = g.spuren.akku;
    this._hz = { P: 0, K: 0, H: 0 }; this._hatBand = false; this._akF = "";
    if (!sp) return "";
    let s = '<defs><pattern id="zsP" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2.2" height="6" fill="#5f6b78" opacity=".7"/></pattern>' +
      '<pattern id="zsK" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2.2" height="6" fill="#7048e8" opacity=".45"/></pattern></defs>';
    // Schraffur kraeftiger als vorher (im Plan liegt sie unter dem Schleier)
    // Schraffur: dicht = gesperrt, licht = begrenzt; Plan heller
    const hz = this._hz;
    let hs = "";
    for (const v of this.haltViertel()) {
      if (v.b <= g.T0 || v.a >= g.T1) continue;
      hz[v.g]++;
      const op = (v.w > 0 ? 0.5 : 1) * (v.plan ? 0.85 : 1);
      const xa = this._x(v.a), xb = this._x(v.b);
      hs += '<rect class="halt" data-halt="' + v.g + (v.plan ? "p" : "") + '" x="' + xa.toFixed(1) + '" y="' + sp.y0.toFixed(1) + '" width="' + (xb - xa + 0.4).toFixed(1) +
        '" height="' + (sp.y1 - sp.y0).toFixed(1) + '" fill="url(#' + (v.g === "K" ? "zsK" : "zsP") + ')"' + (op < 1 ? ' opacity="' + op.toFixed(2) + '"' : "") + "/>";
    }
    // B\u00e4nder: grau von 0 bis zur Untergrenze, hellgr\u00fcn von der Untergrenze bis zum Ladestand (gemessen je Slot, Plan je Punkt)
    const ug = this._reihen.find((r) => r.def.name === "untergrenze"), ak = this._reihen.find((r) => r.def.name === "akku");
    let grau = "", gruen = "", ugl = "";
    if (ug && ak) {
      const seg = [];
      if (ug.mess && ak.mess) for (let i = 0; i < Math.min(ug.mess.length, ak.mess.length); i++) seg.push([this._T0 + i * SLOT, this._T0 + (i + 1) * SLOT, ak.mess[i], ug.mess[i]]);
      if (ug.plan && ak.plan) {
        const up = {};
        for (const p of ug.plan.punkte) up[p[0]] = p[1];
        const pk = ak.plan.punkte;
        for (let k = 0; k < pk.length; k++) {
          const t1 = k + 1 < pk.length ? pk[k + 1][0] : pk[k][0] + 900000;
          if (pk[k][0] in up) seg.push([pk[k][0], t1, pk[k][1], up[pk[k][0]]]);
        }
      }
      for (const q of seg) {
        if (!isFinite(q[3]) || q[1] <= g.T0 || q[0] >= g.T1) continue;
        const xa = this._x(q[0]).toFixed(1), xb = this._x(q[1]).toFixed(1), yr = sp.y(q[3]).toFixed(1), y0 = sp.y(0).toFixed(1);
        grau += "M" + xa + "," + y0 + "H" + xb + "V" + yr + "H" + xa + "Z";
        ugl += "M" + xa + "," + yr + "H" + xb;
        if (isFinite(q[2]) && q[2] > q[3]) gruen += "M" + xa + "," + yr + "H" + xb + "V" + sp.y(q[2]).toFixed(1) + "H" + xa + "Z";
      }
    }
    if (hs) s += '<g class="halten" pointer-events="none">' + hs + "</g>";
    if (grau) s += '<path class="unter" pointer-events="none" fill="#96a0ac" fill-opacity=".16" d="' + grau + '"/>' +
      '<path class="ug-linie" pointer-events="none" fill="none" stroke="#5f6b78" stroke-width="1.6" d="' + ugl + '"/>';   // Untergrenze als Linie (Grau heisst nicht doppelt)
    if (gruen) s += '<path class="frei" pointer-events="none" fill="#009e73" fill-opacity=".22" d="' + gruen + '"/>';
    this._hatBand = !!grau;
    const h = this._halten();
    this._akF = h && h.status && h.status.indexOf("OK") !== 0 ? "Akku-Protokoll: " + h.status.split(":")[0] : "";   // Fehlerkanal des Protokolls
    return s;
  }

  // ---- PREIS_FARBE_V1: Baender der Preis-Spur gruen (billig) -> rot (teuer), Rang im gezeigten Fenster (Messung und Plan gemeinsam) ----
  _preisFarbe(g) {
    const sp = g.spuren.preis;
    const r = this._reihen.find((x) => x.def.name === "preis" && x.def.spur === "preis");
    this._preisRang = null;
    if (!sp || !r) return "";
    const seg = [];   // [a, b, ct, plan]
    for (const q of this._segMess(r)) if (isFinite(q[2])) seg.push([q[0], q[1], q[2], false]);
    if (r.plan && !r.plan.eigen) {   // Plan erst hinter der Messung (keine Doppelung um jetzt)
      const ende = seg.length ? seg[seg.length - 1][1] : -Infinity;
      for (const q of this._segPlan(r)) { const a = Math.max(q[0], ende); if (isFinite(q[2]) && q[1] > a) seg.push([a, q[1], q[2], true]); }
    }
    const im = seg.filter((q) => q[1] > g.T0 && q[0] < g.T1);
    if (!im.length) return "";
    // je Viertel ein Wert (wie R.ct im alten Bild): Messung = Mittel der Slots im Viertel, Plan = sein Wert je ueberdecktem Viertel
    const vt = {};
    for (const q of im) for (let t = Math.max(q[0], g.T0); t < Math.min(q[1], g.T1); t = (Math.floor(t / 900000) + 1) * 900000) {
      const k = Math.floor(t / 900000);
      (vt[k] = vt[k] || []).push(q[2]);
    }
    const rang = rangIn(Object.keys(vt).map((k) => vt[k].reduce((a, b) => a + b, 0) / vt[k].length).sort((a, b) => a - b));
    this._preisRang = rang;   // ABLESE_LEISTE_V1: dasselbe Wort wie die Farbe (guenstig / mittel / teuer)
    let s = "", lauf = null;
    const aus = () => {
      if (!lauf) return;
      const xa = this._x(lauf[0]), xb = this._x(lauf[1]);
      s += '<rect class="pf" data-rang="' + lauf[3].toFixed(3) + '"' + (lauf[4] ? ' data-plan="1"' : "") + ' x="' + xa.toFixed(1) + '" y="' + sp.y0.toFixed(1) +
        '" width="' + (xb - xa + 0.4).toFixed(1) + '" height="' + (sp.y1 - sp.y0).toFixed(1) + '" fill="' + lauf[2] + '"/>';
      lauf = null;
    };
    for (const q of im) {
      const u = rang(q[2]), f = ampel(u);
      if (lauf && lauf[2] === f && lauf[4] === q[3] && q[0] - lauf[1] < 1000) lauf[1] = q[1];
      else { aus(); lauf = [q[0], q[1], f, u, q[3]]; }
    }
    aus();
    return '<g class="preisfarbe" pointer-events="none" opacity=".55">' + s + "</g>";
  }

  _umbrechen(t, max) {
    const w = String(t).split(/\s+/), z = [];
    let a = "";
    for (const x of w) { if (a && (a + " " + x).length > max) { z.push(a); a = x; } else a = a ? a + " " + x : x; }
    if (a) z.push(a);
    return z;
  }

  // ---- Absicht je Stellweg (lesend) ----
  _absichtZeichnen(schmal) {
    const k = [];
    const h3 = document.createElement("h3");
    h3.textContent = "Absicht je Stellweg";
    if (this._planOk()) {
      const s = document.createElement("span");
      s.textContent = "Stand " + zeitText(isoMs(this._plan.um));
      h3.appendChild(s);
    }
    k.push(h3);
    if (!this._planOk()) {
      k.push(this._satz(this._planGrund()));
    } else {
      const liste = Array.isArray(this._plan.absicht) ? this._plan.absicht : [];
      if (!liste.length) k.push(this._satz(typeof this._plan.absicht_satz === "string" && this._plan.absicht_satz ? this._plan.absicht_satz : "keine Absicht im Plan"));
      for (const a of liste) {
        if (!a || typeof a !== "object") continue;
        const z = document.createElement("div");
        z.className = "az";
        z.setAttribute("data-stellweg", String(a.stellweg || ""));
        const sp = (kl, t) => { const e = document.createElement("span"); e.className = kl; e.textContent = t; z.appendChild(e); };
        sp("name", a.anzeige || a.stellweg || "?");
        sp("wort", a.wort || "\u2013");
        sp(a.scharf === true ? "scharf" : "nicht", a.scharf === true ? "scharf" : "nicht scharf");
        const ab = isoMs(a.ab), bis = isoMs(a.bis);
        const zeit = (isFinite(ab) ? "ab " + zeitText(ab) : "") + (isFinite(bis) ? (isFinite(ab) ? " " : "") + "bis " + zeitText(bis) : "");
        sp("zeit klein", (zeit || "ohne Zeitraum") + " \u00b7 Test: " + (a.test ? a.test : "keiner"));
        sp("grund", a.grund || "");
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
  _zeitBei(cx) {
    const g = this._geo;
    if (!g || !this._svg || !this._svg.isConnected) return null;
    const box = this._svg.getBoundingClientRect();
    if (!box.width) return null;
    const xs = (cx - box.left) / box.width * g.W;
    if (xs < g.L || xs > g.W - g.R) return null;
    return { t: g.T0 + (xs - g.L) / (g.W - g.L - g.R) * (g.T1 - g.T0) };
  }
  _taste(e) {
    const g = this._geo;
    if (!g) return;
    if (e.key === "Escape" || e.key === "Home") { if (this._zeigt) { this._loesen(); e.preventDefault(); } return; }
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    const basis = this._zeigt ? this._zeigt.t : Date.now();
    const schritt = (e.shiftKey ? 60 : 15) * 60000 * (e.key === "ArrowLeft" ? -1 : 1);
    this._zeigen(Math.max(g.T0, Math.min(g.T1, basis + schritt)), true);
    e.preventDefault();
  }
  _zeigen(t, fest) { this._zeigt = { t: t, fest: !!fest }; this._ableseZeichnen(); }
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
      let v = NaN;
      for (const pp of r.plan.punkte) if (pp[0] <= t) v = pp[1]; else break;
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

  // Was die Leiste zur Zeit t sagt: {t, zeit, art (jetzt | gemessen | Plan), strom: [...], akku: [...], waerme: [...]}; je Eintrag
  // [Wort, Zahl mit Einheit oder "", Zusatz oder "", Platz, leer]. FESTE PLAETZE (nach dem Blick 08.12.: die Leiste huepft nicht): Strom
  // verbrauch, pv, netz, netzladen, preis; Akku akku, akku_leistung, frei; Waerme puffer, wp, an. Ohne Wert steht der Platz mit "\u2013" (leer true);
  // ein Platz, den der Standort nicht hat, faellt ganz weg (das bleibt beim Ablesen gleich). Leistungen unter KLEIN_KW zaehlen als 0.
  // jetzt = true: der juengste gemessene Wert (Live, sonst der letzte Slot), nie der Plan.
  _ablesen(t, nun, jetzt) {
    const kw = (v) => zahlText(v, 1) + " kW";
    const W = (n) => {
      const r = this._reihen.find((x) => x.def.name === n);
      if (!r) return null;
      let w = this._wertBei(r, t, nun);
      if (jetzt && (w.plan || !isFinite(w.v))) {   // jetzt: nie der Plan -- der juengste gemessene Wert (Live, sonst der letzte Slot)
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
    const k = !!this._schmal;   // Handy: kurze Woerter, damit keine Zahl abgeschnitten wird
    const NL = "davon Akku", UG = "\u00fcber Untergrenze";   // Desktop und Handy dieselben Woerter (kurz genug fuer das Handy-Raster)
    out.zeit = (jetzt ? "jetzt" : this._tagName(t, isFinite(this._jetzt) ? this._jetzt : nun)) + " " + hm(t);
    if (jetzt) {   // was angezeigt wird, zeigt sein Alter: der juengste Wert (Abruf oder Live) aelter als 15 min -> "Stand hh:mm (n min alt)"
      let neu = isFinite(this._standMs) ? this._standMs : -Infinity;
      for (const r of this._reihen) if (r.live.length) neu = Math.max(neu, r.live[r.live.length - 1][0]);
      const alt = Math.round((nun - neu) / 60000);
      if (isFinite(neu) && alt > 15) { out.zeit = "Stand " + hm(neu); out.alt = alt + " min alt"; }
    }
    // Strom
    const teile = [["haus", "Haushalt"], ["geraete", "Ger\u00e4te"], ["wp", "W\u00e4rmepumpe"], ["auto", "Auto"], ["heizstab", "Heizstab"]].map((p) => [p[1], zk(p[0])]).filter((p) => isFinite(p[1]));
    const verbrauch = teile.length ? teile.reduce((a, p) => a + p[1], 0) : NaN;
    if (["haus", "geraete", "wp", "auto", "heizstab"].some(hat)) {
      const gross = teile.filter((p) => p[1] >= KLEIN_KW), ganz = !hat("haus") || isFinite(zk("haus"));   // ohne den Haushalt ist die Summe der Geraete nicht der Verbrauch
      if (!ganz && gross.length && !k) out.strom.push(["Verbrauch", "\u2013", gross.map((p) => p[0] + " " + zahlText(p[1], 1)).join(" \u00b7 "), "verbrauch", true]);
      else if (ganz && isFinite(verbrauch)) out.strom.push(["Verbrauch", kw(verbrauch), gross.length > 1 && !k ? gross.map((p) => p[0] + " " + zahlText(p[1], 1)).join(" \u00b7 ") : "", "verbrauch"]);
      else leer("strom", "Verbrauch", "verbrauch");
    }
    const pv = zk("pv");
    if (hat("pv")) { if (isFinite(pv)) out.strom.push(["PV", kw(pv >= KLEIN_KW ? pv : 0), "", "pv"]); else leer("strom", "PV", "pv"); }
    const nz = zk("netz"), nl = zk("netzladen");
    if (hat("netz")) {
      if (!isFinite(nz)) leer("strom", "aus dem Netz", "netz");
      else if (nz >= KLEIN_KW) out.strom.push(["aus dem Netz", kw(nz), "", "netz"]);
      else out.strom.push(["nichts aus dem Netz", "", "", "netz"]);
    }
    if (hat("netzladen")) {
      if (isFinite(nl) && nl >= KLEIN_KW && isFinite(nz) && nz >= KLEIN_KW) out.strom.push([NL, kw(Math.min(nl, nz)), "", "netzladen"]);
      else leer("strom", NL, "netzladen");
    }
    const ct = zk("preis");
    if (hat("preis")) {
      const u = isFinite(ct) && this._preisRang ? this._preisRang(ct) : NaN;
      if (isFinite(ct)) out.strom.push(["Strompreis", zahlText(ct, 0) + " ct", isFinite(u) ? (u < 1 / 3 ? "g\u00fcnstig" : u > 2 / 3 ? "teuer" : "mittel") : "", "preis"]);
      else leer("strom", "Strompreis", "preis");
    }
    // Akku
    if (hat("akku")) {
      const soc = zk("akku");
      if (isFinite(soc)) out.akku.push(["Akku", zahlText(soc, 0) + " %", "", "akku"]); else leer("akku", "Akku", "akku");
      const ak = W("_akku");
      let leist = null;
      if (ak && isFinite(ak.v) && !ak.plan) {   // gemessen: > 0 gibt ab, < 0 laedt
        leist = ak.v <= -KLEIN_KW ? ["Akku l\u00e4dt", kw(-ak.v), isFinite(nl) && nl >= KLEIN_KW ? "Netz" : ""] : ak.v >= KLEIN_KW ? ["Akku gibt ab", kw(ak.v), ""] : ["Akku ruht", "", ""];
      } else if (plan) {   // Plan: aus der Bilanz Verbrauch = PV + Netz + Akku (die Plan-Reihen derselben Datei); Netzladen aus seiner Reihe
        const bil = isFinite(verbrauch) ? verbrauch - (isFinite(pv) ? pv : 0) - (isFinite(nz) ? nz : 0) : NaN;
        if (isFinite(nl) && nl >= KLEIN_KW) leist = ["Akku l\u00e4dt", kw(nl), "Netz"];
        else if (isFinite(bil)) leist = bil >= KLEIN_KW ? ["Akku gibt ab", kw(bil), ""] : bil <= -KLEIN_KW ? ["Akku l\u00e4dt", kw(-bil), ""] : ["Akku ruht", "", ""];
      }
      const hv = this.haltViertel().find((v) => v.a <= t && t < v.b);
      if (hv && (!leist || leist[0] !== "Akku l\u00e4dt")) leist = ["Akku aufgespart", "", hv.g === "K" ? "nicht ins Auto" : "Strom sp\u00e4ter teurer"];
      if (leist) out.akku.push(leist.concat(["akku_leistung"])); else leer("akku", "Akku Leistung", "akku_leistung");
      if (hat("untergrenze")) {
        const ug = zk("untergrenze");   // Wortliste: freier Akku = was ueber der Untergrenze liegt (das hellgruene Band)
        if (isFinite(ug) && isFinite(soc)) out.akku.push([UG, zahlText(Math.max(0, soc - ug), 0) + " %", "", "frei"]);
        else leer("akku", UG, "frei");
      }
    }
    // Waerme
    if (hat("puffer")) {
      const pu = W("puffer");
      if (pu && isFinite(pu.v)) {
        if (pu.r.pzt && this._pVoll > 0) out.waerme.push(["Puffer", zahlText(pu.v, 0) + " %", zahlText(pu.roh, 0) + " kWh", "puffer"]);
        else if (pu.plan && pu.r.plan && pu.r.plan.eigen) out.waerme.push(["Puffer", zahlText(pu.v, 0) + " " + pu.r.plan.einheit, "", "puffer"]);   // gemessen in \u00b0C, geplant in kWh: die Einheit des Plans
        else out.waerme.push(["Puffer", zahlText(pu.v) + (pu.r.einheit ? " " + pu.r.einheit : (pu.r.altIdx === 0 ? " kWh" : "")), "", "puffer"]);
      } else leer("waerme", "Puffer", "puffer");
    }
    if (hat("wp_laeuft") || hat("wp_frei") || hat("wp")) {
      const lauf = an("wp_laeuft"), frei = an("wp_frei"), wpkw = zk("wp");   // aus nur mit einem Wert (Verdichter, Freigabe oder Leistung)
      if (lauf || (lauf === null && isFinite(wpkw) && wpkw >= KLEIN_KW)) out.waerme.push(["W\u00e4rmepumpe l\u00e4uft", isFinite(wpkw) && wpkw >= KLEIN_KW ? kw(wpkw) : "", "", "wp"]);
      else if (frei) out.waerme.push(["W\u00e4rmepumpe darf laufen", "", "", "wp"]);
      else if (lauf === false || frei === false) out.waerme.push(["W\u00e4rmepumpe aus", "", "", "wp"]);
      else if (isFinite(wpkw)) out.waerme.push(["W\u00e4rmepumpe zieht", kw(0), "", "wp"]);   // nur die Leistung ist gemessen: aus ihr benennen, nicht "aus"
      else leer("waerme", "W\u00e4rmepumpe", "wp");
    }
    const ans = [["holz", "Holz brennt"], ["solar", "Solar liefert"], ["hk_haus", "Heizkreis Haus"], ["hk_ng", "Heizkreis Nebengeb\u00e4ude"]].filter((p) => hat(p[0]));
    if (ans.length) {   // ein fehlender Verlauf heisst nie "aus": ohne Wert -> "keine Daten"
      const kurz = (p) => p[0].indexOf("hk_") === 0 ? "Heizkreise" : p[1].split(" ")[0], kurz2 = kurz;
      const nieGemessen = (n) => { const x = this._reihen.find((y) => y.def.name === n); return !!(x && !x.terme && !x.abgeleitet); };   // nur im Plan: das Haus misst es nicht
      const jaw = ans.filter((p) => an(p[0]) === true).map((p) => p[1] + (p[0].indexOf("hk_") === 0 ? " an" : ""));
      const nein = [...new Set(ans.filter((p) => an(p[0]) === false).map(kurz))], ohne = [...new Set(ans.filter((p) => an(p[0]) === null && !nieGemessen(p[0])).map(kurz2))];
      const ohneSensor = [...new Set(ans.filter((p) => an(p[0]) === null && nieGemessen(p[0])).map(kurz2))];
      const teil = [];
      if (jaw.length) teil.push(jaw.join(" \u00b7 "));
      else if (nein.length) teil.push("aus: " + nein.join(", "));
      if (ohne.length) teil.push("keine Daten: " + ohne.join(", "));
      if (ohneSensor.length) teil.push("ohne Messwert: " + ohneSensor.join(", "));
      out.waerme.push([teil.join(" \u00b7 "), "", "", "an", !jaw.length && !nein.length]);
    }
    for (const r of this._reihen) if (r.def.spur === "extra") {   // Plan-Reihen, die die Seite nicht kennt
      const x = W(r.def.name);
      if (x && isFinite(x.v)) out.waerme.push([r.def.titel, zahlText(x.v) + (r.einheit ? " " + r.einheit : ""), "", r.def.name]);
    }
    return out;
  }

  // Leiste und Senkrechte zeichnen (kein Neuzeichnen des Bildes); Inhalt nur neu, wenn sich Zeit, Art, fest oder die Daten aendern.
  // Feste Plaetze: Desktop drei Spalten mit fester Zeilenzahl, Handy ein Raster mit zwei Spalten -- die Hoehe aendert sich beim Ablesen nicht.
  _ableseZeichnen() {
    const el = this._elAblese;
    if (!el) return;
    const z = this._zeigt;
    if (!this._geo || !isFinite(this._T0)) {
      el.replaceChildren(this._satz(this._anzeige ? (this._fehler ? "kein Verlauf" : "Verlauf wird geladen \u2026") : "keine Anzeige-Daten"));
      this._abl = null;
      return;
    }
    const nun = Date.now();
    const t = z ? this._werteZeit(z.t, nun) : nun;
    const schl = (z ? Math.floor(t / 60000) + "|" + (z.fest ? 1 : 0) + "|" + (t > nun ? "p" : "m") : "jetzt|" + Math.floor(nun / 60000)) + "|" + (this._datenStand || 0) + "|" + (this._schmal ? 1 : 0);
    if (this._elLinie) {
      if (z) {
        const x = this._x(z.t), g = this._geo;
        this._elLinie.setAttribute("x1", x.toFixed(1)); this._elLinie.setAttribute("x2", x.toFixed(1)); this._elLinie.style.display = "";
        const tz = hm(this._werteZeit(z.t, nun));
        for (const st of this._elStunden || []) st.style.visibility = Math.abs(+st.getAttribute("x") - x) < 30 ? "hidden" : "";   // die Fahne deckt keine halbe Zahl zu
        for (const f of this._elFahnen) {   // Uhrzeit-Faehnchen unten an der Ablese-Linie (in der Stundenzeile), im Bild gehalten
          f.style.display = "";
          const xx = Math.max(g.L + 18, Math.min(g.W - g.R - 18, x));
          f.setAttribute("transform", "translate(" + xx.toFixed(1) + "," + f.getAttribute("data-y") + ")");
          f.querySelector("text").textContent = tz;
        }
      } else {
        this._elLinie.style.display = "none";
        for (const f of this._elFahnen) f.style.display = "none";
        for (const st of this._elStunden || []) st.style.visibility = "";
      }
    }
    if (schl !== this._ableseSchl) {
      this._ableseSchl = schl;
      const a = this._ablesen(t, nun, !z);
      this._abl = a;
      const schmal = !!this._schmal;
      const tipp = !z ? (schmal ? "antippen/ziehen: andere Zeit" : "Maus \u00fcbers Bild: andere Zeit, Klick h\u00e4lt fest")
        : z.fest ? (schmal ? "\u00d7 = zur\u00fcck zu jetzt" : "festgehalten \u00b7 \u00d7 oder Esc: zur\u00fcck zu jetzt") : "Klick h\u00e4lt fest";
      const artKl = a.art === "Plan" ? "plan" : a.art === "jetzt" ? "jetzt" : "gemessen";
      let h = '<div class="zeit"><b data-rolle="ablese-zeit">' + esc(a.zeit) + "</b>" + (a.art === "jetzt" ? "" : '<span class="art ' + artKl + '" data-rolle="ablese-art">' + esc(a.art) + "</span>") +
        (a.alt ? '<span class="tipp alt" data-rolle="ablese-alt">' + esc(a.alt) + "</span>" : "") + '<span class="tipp">' + esc(tipp) + "</span></div>";
      const SW = { pv: FARBE.pv, netz: FARBE.netz, akku: FARBE.akku, puffer: FARBE.puffer, frei: "rgba(0,158,115,.35)",
        netzladen: "repeating-linear-gradient(135deg," + FARBE.netz + " 0 2px,#fbe3d6 2px 5px)" };
      const sw = (n) => SW[n] ? '<i class="sw" style="background:' + SW[n] + '"></i>' : "";
      // Wort darf kuerzen, die Zahl mit Einheit nie (eigenes Feld); der Platz "an" (Waerme-Liste) geht ueber die ganze Breite und bricht um
      const eintrag = (e) => '<span class="gz' + (e[4] ? " leer" : "") + (e[3] === "an" ? " breit" : "") + '" data-reihe="' + esc(e[3]) + '">' + sw(e[3]) +
        '<span class="wo">' + esc(e[0]) + (e[2] && !e[1] ? ' <span class="neben">(' + esc(e[2]) + ")</span>" : "") + "</span>" +
        (e[1] ? ' <b class="za">' + esc(e[1]) + "</b>" + (e[2] ? ' <span class="neben">(' + esc(e[2]) + ")</span>" : "") : "") + "</span>";
      if (schmal) {
        h += '<div class="raster">';
        for (const g of ["strom", "akku", "waerme"]) for (const e of a[g]) h += eintrag(e);
        h += "</div>";
      } else {
        for (const [g, titel] of [["strom", "Strom"], ["akku", "Akku"], ["waerme", "W\u00e4rme"]]) {
          if (!a[g].length && this._plaetze && this._plaetze.size) continue;   // SCHEMA_SPUREN_V1: ohne Akku (ohne Waerme) keine leere Spalte
          h += '<div class="gr" data-gruppe="' + g + '"><span class="gk">' + titel + "</span>";
          for (const e of a[g]) h += eintrag(e);
          h += "</div>";
        }
      }
      h += '<button class="los" aria-label="zur\u00fcck zu jetzt" title="zur\u00fcck zu jetzt"' + (z && z.fest ? "" : " hidden") + ">\u00d7</button>";
      el.innerHTML = h;
      el.classList.toggle("fest", !!(z && z.fest));
    }
    this._ableseKlemmen();
  }

  // ABLESE_LEISTE_V1: die Leiste bleibt im sichtbaren Bereich -- sticky erledigt das im Normalfall; schneidet ein scrollender Vorfahr oder das
  // Fenster sie trotzdem ab (sticky greift nicht), schiebt eine Verschiebung sie hinein, nie ueber das Bild hinaus.
  _ableseKlemmen() {
    const el = this._elAblese;
    if (!el || !el.isConnected || !this._geo) return;
    let oben = 0, unten = window.innerHeight || 0;
    let n = this;
    for (let k = 0; n && k < 60; k++) {
      n = n.parentNode || (n.host ? n.host : null);
      if (n && n.nodeType === 1) {
        const cs = window.getComputedStyle(n);
        if (/(auto|scroll|hidden|clip)/.test(cs.overflowY + " " + cs.overflow)) { const r = n.getBoundingClientRect(); oben = Math.max(oben, r.top); unten = Math.min(unten, r.bottom); }
      }
    }
    const alt = this._ableseVersatz || 0;
    const r = el.getBoundingClientRect(), b = this._elBild.getBoundingClientRect();
    const natur = r.top - alt;
    let v = 0;
    if (natur < oben) v = Math.min(oben - natur, Math.max(0, b.bottom - r.height - natur));
    if (Math.abs(v - alt) > 0.5) {
      this._ableseVersatz = v;
      el.style.transform = v ? "translateY(" + Math.round(v) + "px)" : "";
    }
  }

}

if (!customElements.get("energiesteuerung-zeitstrahl")) {
  customElements.define("energiesteuerung-zeitstrahl", EnergiesteuerungZeitstrahl);
}
