// ZEITSTRAHL_V4 (04.12.2026, Buendel e3712b, Nutzer 04.12. 15:00 "jaa leere koennen raus"; Rueckweg: ein --zurueck e3712b): ZEILEN_MIT_WERT_V1 Kasten
//   und Dialog nur Zeilen mit Wert; ZEIT_GLEICH_V1 eine Zeit-Regel (Slot/Viertel, EINE Jetzt-Grenze je Abfrage, Lage aus pointerup) fuer beide;
//   LIVE_SPITZE_V1 Live-Wert ueber der Skala der Strom-Spur: EIN neues Bild, Skala waechst bis zum naechsten Abruf. Schalter unten (const ... = true).
// ZEITSTRAHL_V3 (04.12.2026, Buendel e3612f, Nutzer 04.12. 12:38 "mehrere dinge am zeitstrahl diagramm, die schlechter sind als am alten";
//   Rueckweg: ein --zurueck e3612f):
//   PREIS_FARBE_V1 -- die Preis-Spur faerbt wie das alte Bild (dash2/zeitstrahl_karte.js V7 ZS_STREIFEN_V1): je Preisstufe ein Band von
//   gruen (billig) nach rot (teuer) nach dem Rang im gezeigten Fenster (Messung und Plan gemeinsam, je Viertel ein Wert; Ties gemittelt;
//   dieselbe Farbformel ampel()); die Stufenlinie mit ct-Skala liegt darueber; die Plan-Seite liegt wie bisher unter dem hellen Schleier.
//   NETZ_UNTEN_V1 -- die Strom-Spur hat einen Bereich unter der Nulllinie: Netzbezug (positiv = Bezug) wird nach unten gezeichnet (rote
//   Flaeche, Messung und Plan), EINE Skala fuer die ganze Spur (Pixel je kW oben = unten), Nulllinie deutlich, unten eine runde Marke, wenn
//   Platz ist. Hoehe unten = groesster Bezug im Fenster auf dieser Skala, mindestens 20 px (schmal 16), hoechstens 45 % der Spur; reicht das
//   nicht, wird die ganze Spur gestaucht. Einspeisung wie bisher nicht gezeigt; Werte nennen den Bezug positiv.
//   MAUS_WERTE_V1 -- mit Maus (pointerType mouse): Ueberfahren zeigt eine senkrechte Linie und einen schwebenden Kasten mit Zeit,
//   gemessen/Plan und den Werten aller Reihen (dieselben Zeilen wie der Dialog, ohne Knoepfe), folgt dem Zeiger, bleibt in der Karte;
//   Verlassen nimmt ihn weg. Kein Neuzeichnen des Bildes, nur Linie und Kasten verschieben (requestAnimationFrame). Antippen/Klick wie V2.
// ZEITSTRAHL_V2 (03.12.2026, Buendel e3412f, Nutzer 03.12. 13:02; Rueckweg: ein --zurueck e3412f):
//   AKKU_HALTEN_ANZEIGE_V1 -- die Akku-Spur zeigt wie das alte Bild, wo der Akku h\u00e4lt: schraffiert aus plan.akku_halten (zeitstrahl.py V10:
//   gemessen = die Codes des byd_manager-Protokolls je Viertel, P/H grau, K lila; dicht = gesperrt, licht = begrenzt; '?' nie; Plan = die
//   Entlade-Grenze der n\u00e4chsten Viertel, heller), dazu die B\u00e4nder grau bis zur Untergrenze und hellgr\u00fcn freier Akku (Reihe untergrenze:
//   gemessen akku.floor_wp, Plan aus der Datei) und die Legende des alten Bildes. Fehlt das Feld (alte Datei/alter Motor): wie V1.
//   PV_OHNE_ZUSATZAKKU_V1 -- die gemessene PV ohne die Abgabe des Zusatzakkus: nur mit Rolle d2.batterie_w UND einem Ding am Platz
//   pv_zusatzakku (dessen Wechselrichter speist die Abgabe in die PV-Summe); PV = max(0, PV - Abgabe), Abgabe = max(0, d2.batterie_w);
//   das Abgezogene z\u00e4hlt in der internen Akku-Leistung mit (Haus unver\u00e4ndert). Tot -> keine Korrektur. Der Plan ist nicht betroffen.
// ZEITSTRAHL_V1 (+ ableitungen) (24.11.2026, Bau-Helfer Z) -- Energiesteuerung: Zeitstrahl (Messung + Plan auf EINER Achse) und Absicht je Stellweg.
// Custom Element <energiesteuerung-zeitstrahl>: Vanilla-JS, eigenes SVG, keine Fremd-Bibliothek, keine ha-*-Elemente.
// Eigenschaften (setzt die Rahmen-Seite): anzeige (ANZEIGE_V1, einmal) . hass (bei jeder Zustandsaenderung) . narrow . plan (PLAN_V1 | null).
// Achse -24 h .. jetzt .. +48 h; je Reihe EIN <path> (Messung links, Plan rechts unter einem hellen Schleier).
// Welche Entity: nur ueber anzeige (Rolle = Katalog-Schluessel der Rolle; Listen werden summiert); was der Standort nicht hat, faellt weg.
// Verlauf: recorder/statistics_during_period (5 min); Entities ohne Statistik ueber history/history_during_period. Abruf beim ersten
// Mal, dann alle 5 min, nie bei verborgener Seite; dazwischen haengt hass.states die juengsten Werte an (nur der betroffene Pfad).
// Liest nur: callWS ausschliesslich fuer recorder/* und history/*; keine Regler, kein Schreiben.
// Reines ASCII: Umlaute als \u-Escapes.

const ZS_VERSION = "ZEITSTRAHL_V4";
const ZEILEN_MIT_WERT = true;      // ZEILEN_MIT_WERT_V1 (aus = V3: Zeilen mit Verlauf-Knopf auch ohne Wert)
const ZEIT_GLEICH = true;          // ZEIT_GLEICH_V1 (aus = V3: Zeit aus der Zeigerlage, Klick in ganzen Pixeln)
const LIVE_SPITZE = true;          // LIVE_SPITZE_V1 (aus = V3: Live-Wert ueber der Skala bis zum naechsten Bild abgeschnitten)
const VIERTEL = 900000;
const SLOT = 300000;                 // 5 min, Raster der Statistik
const VOR_MS = 24 * 3600000;
const NACH_MS = 48 * 3600000;
const ABRUF_ALLE = 300000;           // Verlauf alle 5 min neu
const NEU_NACH_FEHLER = 60000;       // nach einem Fehler schon nach 1 min wieder versuchen
const LUECKE = 20 * 60000;           // Messluecke > 20 min: Linie bricht ab
const LIVE_MAX = 120;
const PLAN_NULL = "kein Plan geliefert";

// Reihen wie der heutige Zeitstrahl (zeitstrahl.py ZEITSTRAHL_V8). rollen = Alternativen; jede Alternative = Liste von
// Rollen-Schluesseln, deren Entities summiert werden ('-' davor: abziehen). Die erste Alternative, die der Standort ganz hat, gilt.
// spur: strom | preis | akku | puffer | band | intern (nur fuer Haus gerechnet) | null (nur im Werte-Fenster).
const REIHEN = [
  { name: "pv", titel: "PV", spur: "strom", art: "flaeche", ziel: "kW", rollen: [["pv.w"], ["pv.ac_w"]] },
  { name: "haus", titel: "Haus", spur: "strom", art: "linie", ziel: "kW", abgeleitet: "haus" },
  { name: "geraete", titel: "Ger\u00e4te", spur: "strom", art: "linie", ziel: "kW", verbraucher: true },
  { name: "wp", titel: "W\u00e4rmepumpe", spur: "strom", art: "linie", ziel: "kW", betrag: true, rollen: [["wp.el_w"]] },
  { name: "auto", titel: "Auto", spur: "strom", art: "linie", ziel: "kW", rollen: [["auto.w"]] },
  { name: "netz", titel: "Netzbezug", spur: "strom", art: "flaeche", ziel: "kW", nurPositiv: true, unten: true, rollen: [["netz.w"]] },   // NETZ_UNTEN_V1
  { name: "akku", titel: "Akku", spur: "akku", art: "linie", ziel: "%", rollen: [["akku.soc"]] },
  { name: "puffer", titel: "Puffer", spur: "puffer", art: "linie", ziel: null,
    rollen: [["puffer.inhalt_kwh"], ["puffer.mitte_c"], ["puffer.oben_c"], ["puffer.unten_c"]] },
  { name: "preis", titel: "Strompreis", spur: "preis", art: "stufe", ziel: "ct", rollen: [["preis.jetzt_eur_kwh"]] },
  { name: "wp_laeuft", titel: "WP l\u00e4uft", kurz: "WP", spur: "band", art: "band", rollen: [["wp.verdichter"]] },
  { name: "wp_frei", titel: "WP frei", spur: "band", art: "band", rollen: [["wp.sg4"]] },
  { name: "solar", titel: "Solar", spur: "band", art: "band", rollen: [["solar.pumpe_an"], ["solar.pumpe"]] },
  { name: "holz", titel: "Holz", spur: "band", art: "band", rollen: [["holz.brennt"]] },
  { name: "hk_haus", titel: "Heizkreis Haus", kurz: "HK Haus", spur: "band", art: "band", rollen: [["hk.pumpe"]] },
  { name: "hk_ng", titel: "Heizkreis NG", kurz: "HK NG", spur: "band", art: "band", rollen: [["ng.pumpe"]] },
  { name: "aussen", titel: "Au\u00dfen", spur: null, art: "linie", ziel: null, rollen: [["aussen.kessel_c"]] },
  { name: "_akku", titel: "Akku-Leistung", spur: "intern", ziel: "kW", rollen: [["akku.w_evcc"], ["akku.entlade_w", "-akku.lade_w"]] },
  { name: "_heizstab", titel: "Heizstab", spur: "intern", ziel: "kW", rollen: [["heizstab.w"]] },
  { name: "untergrenze", titel: "Akku-Untergrenze", spur: "akku", art: "grenze", ziel: "%", rollen: [["akku.floor_wp"]] },   // AKKU_HALTEN_ANZEIGE_V1
  { name: "_zusatz", titel: "Zusatzakku-Abgabe", spur: "intern", ziel: "kW", rollen: [["d2.batterie_w"]] },   // PV_OHNE_ZUSATZAKKU_V1 (> 0 gibt ab)
];
const HALTEN_FASSUNG = "AKKU_HALTEN_ANZEIGE_V1";   // AKKU_HALTEN_ANZEIGE_V1: Feld akku_halten der Plan-Datei (zeitstrahl.py V10)
const ZUSATZ_PLATZ = "pv_zusatzakku";               // PV_OHNE_ZUSATZAKKU_V1: Katalog-Platz "PV am Zusatzakku"
// PV_OHNE_ZUSATZAKKU_V1: (pv, akku, abgabe) in kW -> [pv, akku]; Abgabe tot oder <= 0: unver\u00e4ndert; sonst PV = max(0, pv - Abgabe), das
// Abgezogene z\u00e4hlt zur Akku-Leistung (pv + akku bleibt gleich).
function ohneAbgabe(pv, akku, abg) {
  if (!isFinite(abg) || abg <= 0 || !isFinite(pv)) return [pv, akku];
  const neu = Math.max(0, pv - abg);
  return [neu, (isFinite(akku) ? akku : 0) + (pv - neu)];
}
const FARBE = {
  pv: "#eab308", haus: "#1c7ed6", geraete: "#e64980", wp: "#e8820c", auto: "#7048e8", netz: "#e03131", akku: "#2f9e44",
  puffer: "#c2410c", preis: "#5c6b7a", wp_laeuft: "#e8820c", wp_frei: "#f4b26a", solar: "#d4a106", holz: "#8a5a2b",
  hk_haus: "#4f6d8a", hk_ng: "#8fa6bd", aussen: "#4f6d8a", extra: "#868e96",
};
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
    this._dialog = null;
    this._takt = null;
    this._ro = null;
    this._sichtbar = () => { if (!document.hidden) this._pruefeAbruf(); };
    this.attachShadow({ mode: "open" });
    this._bauen();
  }

  // ---- Eigenschaften ----
  set anzeige(a) { this._anzeige = a || null; this._aufloesen(); this._planEinhaengen(); this._pruefeAbruf(); this._zeichnen(); }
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

  // ---- Grundgeruest (einmal) ----
  _bauen() {
    const root = this.shadowRoot;
    const stil = document.createElement("style");
    stil.textContent = `
      :host { display: block; color: var(--primary-text-color); font-family: var(--ha-font-family-body, Roboto, sans-serif); }
      .karte { background: var(--card-background-color, #fff); border-radius: var(--ha-card-border-radius, 12px);
        border: 1px solid var(--divider-color, rgba(0,0,0,.12)); box-shadow: var(--ha-card-box-shadow, none);
        padding: 12px; box-sizing: border-box; max-width: 100%; overflow: hidden; position: relative; }
      .kopf { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 14px; }
      .kopf h2 { font-size: 18px; font-weight: 500; margin: 0; }
      .stand { font-size: 13px; color: var(--secondary-text-color); }
      .alt { color: var(--error-color, #c62828); font-weight: 600; }
      .fehler { font-size: 14px; color: var(--error-color, #c62828); margin-top: 4px; }
      .fehler:empty { display: none; }
      .legende { display: flex; flex-wrap: wrap; gap: 4px 6px; margin: 8px 0 4px; }
      .chip { font: inherit; font-size: 13px; color: inherit; background: none; border: 1px solid var(--divider-color, rgba(0,0,0,.12));
        border-radius: 12px; padding: 2px 8px; cursor: pointer; }
      .chip[disabled] { cursor: default; opacity: .8; }
      .chip i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }
      .bild { width: 100%; }
      .bild svg { display: block; width: 100%; height: auto; touch-action: manipulation; }
      svg .t { fill: var(--secondary-text-color, #7a8794); font-size: 11px; }
      svg .tl { fill: var(--primary-text-color, #2b3440); font-size: 12px; font-weight: 600; paint-order: stroke;
        stroke: var(--card-background-color, #fff); stroke-width: 3px; stroke-linejoin: round; }
      svg .tb { fill: var(--secondary-text-color, #7a8794); font-size: 10px; }
      svg .tk { fill: var(--secondary-text-color, #7a8794); font-size: 11px; paint-order: stroke;
        stroke: var(--card-background-color, #fff); stroke-width: 3px; stroke-opacity: .85; stroke-linejoin: round; }
      svg .tp { fill: var(--primary-text-color, #2b3440); font-size: 13px; }
      svg .tpb { fill: var(--primary-text-color, #2b3440); font-size: 13px; font-weight: 700; }
      svg .gitter { stroke: var(--divider-color, #e4ebf2); fill: none; }
      svg .tag { stroke: var(--secondary-text-color, #b9c2cc); stroke-opacity: .45; fill: none; }
      svg .jetzt { stroke: var(--primary-text-color, #2b3440); stroke-width: 1.5; }
      svg .schleier { fill: var(--card-background-color, #fff); fill-opacity: .42; pointer-events: none; }
      svg .zukunft { fill: var(--secondary-background-color, #eef1f5); fill-opacity: .55; }
      svg path.r { pointer-events: visibleStroke; cursor: pointer; }
      svg path.r.band { pointer-events: visibleFill; }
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
      .mauskasten { position: absolute; left: 0; top: 0; z-index: 3; pointer-events: none; background: var(--card-background-color, #fff);
        color: var(--primary-text-color); border: 1px solid var(--divider-color, #ccc); border-radius: 8px; padding: 6px 8px; font-size: 13px;
        box-shadow: 0 2px 8px rgba(0,0,0,.18); white-space: nowrap; }
      .mauskasten[hidden] { display: none; }
      .mauskasten table { border-collapse: collapse; margin-top: 3px; }
      .mauskasten td { padding: 1px 8px 1px 0; }
      .mauskasten td.w { text-align: right; font-variant-numeric: tabular-nums; padding-right: 0; }
      svg line.mauslinie { stroke: var(--primary-text-color, #2b3440); stroke-opacity: .55; stroke-width: 1; stroke-dasharray: 3 3; pointer-events: none; }
      svg .null { stroke: var(--primary-text-color, #2b3440); stroke-opacity: .6; stroke-width: 1.3; }
      dialog { border: 1px solid var(--divider-color, #ccc); border-radius: 12px; padding: 12px 14px; max-width: min(92vw, 420px);
        background: var(--card-background-color, #fff); color: var(--primary-text-color); }
      dialog table { border-collapse: collapse; font-size: 14px; width: 100%; }
      dialog td { padding: 3px 6px; }
      dialog td.w { text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; }
      dialog button { font: inherit; font-size: 13px; }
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
    this._elLegende = document.createElement("div");
    this._elLegende.className = "legende";
    this._elLegende.addEventListener("click", (e) => {
      const b = e.target.closest ? e.target.closest("button[data-reihe]") : null;
      if (b && b.getAttribute("data-haupt")) this._mehrInfo(b.getAttribute("data-haupt"));
    });
    this._elBild = document.createElement("div");
    this._elBild.className = "bild";
    this._elBild.addEventListener("click", (e) => this._antippen(e));
    this._zeiger = null;   // ZEIT_GLEICH_V1: click traegt ganze Pixel (Chrome), pointerup die gebrochene Lage wie pointermove
    this._elBild.addEventListener("pointerup", (e) => { if (ZEIT_GLEICH) this._zeiger = { x: e.clientX, y: e.clientY }; });
    // MAUS_WERTE_V1: nur Maus (Touch und Stift bleiben beim Antippen); je Bildschirmbild hoechstens eine Verschiebung, nie ein Neuzeichnen
    this._maus = null;
    this._mausRaf = 0;
    this._mausSchl = null;
    this._elBild.addEventListener("pointermove", (e) => {
      if (e.pointerType !== "mouse") return;
      this._maus = { x: e.clientX, y: e.clientY };
      if (!this._mausRaf) this._mausRaf = window.requestAnimationFrame(() => { this._mausRaf = 0; this._mausZeigen(); });
    });
    this._elBild.addEventListener("pointerleave", (e) => { if (e.pointerType === "mouse") this._mausWeg(true); });
    this._elMaus = document.createElement("div");
    this._elMaus.className = "mauskasten";
    this._elMaus.setAttribute("data-rolle", "maus-werte");
    this._elMaus.hidden = true;
    this._elAbsicht = document.createElement("div");
    this._elAbsicht.className = "absicht";
    this._elAbsicht.setAttribute("data-rolle", "absicht");
    karte.append(kopf, this._elFehler, this._elLegende, this._elBild, this._elAbsicht, this._elMaus);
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
    const liste = [];
    for (const def of REIHEN) {
      let terme = null, einheit = null;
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
          if (ok && t.length) { terme = t; einheit = e1; break; }
        }
      }
      if (!terme && !def.abgeleitet) { liste.push({ def: def, terme: null, fehlt: true }); continue; }
      const r = { def: def, terme: terme, abgeleitet: def.abgeleitet || null, live: [], mess: null, plan: null, pfad: null, fehlt: false };
      r.einheit = def.ziel || einheit || "";
      r.haupt = terme ? (terme.find((t) => t.vz > 0) || terme[0]).id : null;
      liste.push(r);
    }
    // PV_OHNE_ZUSATZAKKU_V1: die Korrektur nur mit einem Ding am Platz pv_zusatzakku UND der Rolle d2.batterie_w; sonst wird sie nicht gelesen.
    this._zusatzAn = dinge.some((d) => d && d.platz === ZUSATZ_PLATZ) && liste.some((r) => r.def.name === "_zusatz" && r.terme);
    for (const r of liste) if (r.def.name === "_zusatz" && !this._zusatzAn) r.fehlt = true;
    // Haus braucht PV und Netz; fehlt eins, faellt Haus weg.
    const hat = (n) => liste.some((r) => r.def.name === n && r.terme);
    for (const r of liste) if (r.def.abgeleitet === "haus" && !(hat("pv") && hat("netz"))) r.fehlt = true;
    this._alleDefs = liste;
    this._reihen = liste.filter((r) => !r.fehlt);
    this._rechnen();
  }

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
    return n ? s : NaN;
  }
  _haus(wert) {
    const pv = wert("pv"), netz = wert("netz");
    if (!isFinite(pv) || !isFinite(netz)) return NaN;
    const z = (n) => { const v = wert(n); return isFinite(v) ? v : 0; };
    return Math.max(0, pv + netz + z("_akku") - z("wp") - z("geraete") - z("auto") - z("_heizstab"));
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
    if (this._zusatzAn && nach.pv && nach._zusatz) {   // PV_OHNE_ZUSATZAKKU_V1: Abgabe des Zusatzakkus aus der PV in die Akku-Leistung
      const pv = nach.pv.mess, zu = nach._zusatz.mess;
      if (!nach._akku) nach._akku = { mess: new Float64Array(n).fill(NaN) };
      const ak = nach._akku.mess;
      for (let i = 0; i < n; i++) { const k = ohneAbgabe(pv[i], ak[i], zu[i]); if (k[0] !== pv[i]) { pv[i] = k[0]; ak[i] = k[1]; } }
    }
    for (const r of this._reihen) {
      if (r.abgeleitet !== "haus") continue;
      const m = new Float64Array(n).fill(NaN);
      for (let i = 0; i < n; i++) m[i] = this._haus((nm) => (nach[nm] && nach[nm].mess ? nach[nm].mess[i] : NaN));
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
  _planEinhaengen() {
    for (const r of this._reihen) r.plan = null;
    this._reihen = this._reihen.filter((r) => !r.nurPlan);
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
        const def = def0 || { name: pr.name, titel: pr.name, spur: spur, art: "linie", ziel: spur === "strom" ? "kW" : (ein === "%" ? "%" : ein) };
        r = { def: def, terme: null, abgeleitet: null, live: [], mess: null, plan: null, pfad: null, nurPlan: true,
          einheit: def.ziel || ein, haupt: null };
        if (def.spur === null) continue;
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
  }

  // ---- Abruf ----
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
    for (const r of this._reihen) {
      if (!r.terme) continue;
      const v = this._kombi(r, (id) => (h.states[id] ? zahlAus(h.states[id].state) : NaN));
      wert[r.def.name] = v;
      if (r.terme.some((t) => neu(t.id))) geaendert.add(r);
    }
    const pvR = this._reihen.find((x) => x.def.name === "pv");
    if (this._zusatzAn && pvR && "_zusatz" in wert) {   // PV_OHNE_ZUSATZAKKU_V1: live wie in der Messung
      const k = ohneAbgabe(wert.pv, wert._akku, wert._zusatz);
      wert.pv = k[0]; wert._akku = k[1];
      if (this._reihen.some((x) => x.def.name === "_zusatz" && geaendert.has(x))) geaendert.add(pvR);
    }
    for (const r of this._reihen) {
      if (r.abgeleitet !== "haus") continue;
      const komp = ["pv", "netz", "_akku", "wp", "geraete", "auto", "_heizstab", "_zusatz"];
      if (this._reihen.some((x) => geaendert.has(x) && komp.indexOf(x.def.name) >= 0)) {
        wert.haus = this._haus((nm) => wert[nm]);
        geaendert.add(r);
      }
    }
    let gezeichnet = false;
    const sp = LIVE_SPITZE ? this._geo.spuren.strom : null;
    if (sp) for (const r of geaendert) {   // LIVE_SPITZE_V1: ein Wert ueber der Skala der Strom-Spur -> EIN neues Bild, die Skala merkt sich die Spitze
      const v = this._anzeigeWert(r, wert[r.def.name]);
      if (r.def.spur === "strom" && r.pfad && v > (r.def.unten ? sp.vu : sp.vo)) {
        this._neuBild = true;
        const s = this._spitze || (this._spitze = { oben: 0, unten: 0 });
        if (r.def.unten) s.unten = Math.max(s.unten, v); else s.oben = Math.max(s.oben, v);
      }
    }
    for (const r of geaendert) {
      const v = wert[r.def.name];
      const l = r.live;
      if (l.length && jetzt - l[l.length - 1][0] < 30000) l[l.length - 1] = [jetzt, v];
      else l.push([jetzt, v]);
      if (l.length > LIVE_MAX) l.splice(0, l.length - LIVE_MAX);
      if (this._neuBild) continue;
      if (r.pfad) { r.pfad.setAttribute("d", this._d(r)); gezeichnet = true; }
    }
    if (this._neuBild) { this._neuBild = false; this._merkeAlt(); this._zeichnen(); return; }
    if (gezeichnet && this._elJetzt) {
      const x = this._x(jetzt).toFixed(1);
      this._elJetzt.setAttribute("x1", x);
      this._elJetzt.setAttribute("x2", x);
    }
    this._merkeAlt();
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
  _anzeigeWert(r, v) { return r.def.nurPositiv && isFinite(v) ? Math.max(0, v) : v; }

  _dTeil(r, seg, art, y, y0) {
    const g = this._geo;
    let d = "";
    const fx = (t) => this._x(t).toFixed(1);
    const fy = (v) => y(v).toFixed(1);
    if (art === "band") {
      let st = null;
      for (let k = 0; k <= seg.length; k++) {
        const an = k < seg.length && isFinite(seg[k][2]) && seg[k][2] > 0;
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
      if (!isFinite(v) || s[1] <= g.T0 || s[0] >= g.T1) { zu(); vorEnde = NaN; continue; }
      if (isFinite(vorEnde) && s[0] - vorEnde > LUECKE) zu();
      if (art === "stufe" || art === "flaeche") {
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

  _d(r) {
    const sp = this._geo.spuren[r.def.spur === "extra" ? "x_" + r.def.name : r.def.spur];
    if (!sp) return "";
    const y = r.def.unten && sp.yUnten ? sp.yUnten : sp.y, yb = r.band || null;   // NETZ_UNTEN_V1: Bezug unter der Nulllinie
    let d = "";
    if (r.mess || r.live.length) d += this._dTeil(r, this._segMess(r), r.def.art === "band" ? "band" : r.def.art, y, yb);
    if (r.plan) {
      const yp = r.plan.eigen && sp.yPlan ? sp.yPlan : y;
      d += this._dTeil(r, this._segPlan(r), r.plan.art, yp, yb);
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
    this._kopfZeichnen();
    this._absichtZeichnen(schmal);
    if (!this._anzeige) {
      this._elLegende.replaceChildren();
      this._elBild.replaceChildren(this._satz("Zeitstrahl: keine Anzeige-Daten (anzeige fehlt)"));
      this._geo = null;
      return;
    }
    if (!isFinite(this._T0)) {
      this._legendeZeichnen();
      this._elBild.replaceChildren(this._satz(this._fehler ? "kein Verlauf" : "Verlauf wird geladen \u2026"));
      this._geo = null;
      return;
    }
    this._legendeZeichnen();
    try {
      this._bildZeichnen(schmal);
    } catch (e) {
      this._geo = null;
      this._elBild.replaceChildren(this._satz("Zeitstrahl nicht zeichenbar: " + ((e && e.message) || e)));
    }
  }

  _satz(t) { const d = document.createElement("div"); d.className = "satz"; d.textContent = t; return d; }

  _kopfZeichnen() {
    let s = isFinite(this._standMs) ? "Verlauf Stand " + zeitText(this._standMs) : "Verlauf noch nicht geladen";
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
      this._elPlanStand.textContent = "Plan Stand " + zeitText(um);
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

  _legendeZeichnen() {
    const knoepfe = [];
    for (const r of this._reihen) {
      if (r.def.spur === "intern" || r.def.spur === null || r.def.art === "grenze") continue;   // AKKU_HALTEN_ANZEIGE_V1: Untergrenze steht als Band
      const b = document.createElement("button");
      b.className = "chip";
      b.setAttribute("data-reihe", r.def.name);
      if (r.haupt) b.setAttribute("data-haupt", r.haupt); else b.disabled = true;
      const i = document.createElement("i");
      i.style.background = r.def.name === "preis" ? "linear-gradient(90deg, " + ampel(0) + ", " + ampel(0.5) + ", " + ampel(1) + ")" : (FARBE[r.def.name] || FARBE.extra);   // PREIS_FARBE_V1
      b.append(i, document.createTextNode(r.def.titel + (r.nurPlan ? " (Plan)" : "")));
      knoepfe.push(b);
    }
    this._elLegende.replaceChildren(...knoepfe);
  }

  _bildZeichnen(schmal) {
    const W = Math.max(300, Math.round(this.clientWidth || (schmal ? 380 : 1000)) - 26);
    this._breite = Math.round(this.clientWidth || 0);
    const L = schmal ? 46 : 54, R = 8;
    const jetzt = this._jetzt;
    const g = { W: W, L: L, R: R, T0: jetzt - VOR_MS, T1: jetzt + NACH_MS, spuren: {} };
    this._geo = g;
    const sicht = this._reihen.filter((r) => r.def.spur && r.def.spur !== "intern");
    const hatSpur = (s) => sicht.some((r) => r.def.spur === s);
    const extras = sicht.filter((r) => r.def.spur === "extra");
    const baender = sicht.filter((r) => r.def.spur === "band");
    const plan = [];
    let y = 8;
    const spur = (name, h, lu) => { y += lu; g.spuren[name] = { y0: y, y1: y + h }; y += h; };
    if (hatSpur("preis")) spur("preis", 26, 4);
    // NETZ_UNTEN_V1: EINE Skala fuer die ganze Strom-Spur (Pixel je kW oben = unten). Der Bereich unter 0 ist so hoch, wie der groesste
    // Bezug im Fenster (Messung, Live, Plan) auf dieser Skala braucht, mindestens 20 px (schmal 16), hoechstens 45 % der Spurhoehe; reicht das
    // nicht, wird die ganze Spur gemeinsam gestaucht (oben bleibt die Hoehe, zeigt dann mehr kW). Keine Bezugsspitze wird abgeschnitten.
    const oben = schmal ? 140 : 180;
    let vmax = 1, bmax = 0, unterH = 0, kpx = 0;
    if (hatSpur("strom")) {
      for (const r of sicht) if (r.def.spur === "strom" && !r.def.unten) for (const w of this._werteVon(r, false)) if (w > vmax) vmax = w;
      if (LIVE_SPITZE && this._spitze) vmax = Math.max(vmax, this._spitze.oben);   // LIVE_SPITZE_V1: die Skala waechst nur bis zum naechsten Abruf
      vmax *= 1.08;
      kpx = oben / vmax;   // Pixel je kW
      const nz = sicht.find((r) => r.def.spur === "strom" && r.def.unten);
      if (nz) {
        for (const w of this._werteVon(nz, false)) if (w > bmax) bmax = w;
        if (LIVE_SPITZE && this._spitze) bmax = Math.max(bmax, this._spitze.unten);
        bmax *= 1.08;
        const umax = oben * 0.45 / 0.55;   // unten hoechstens 45 % der Spur (oben + unten)
        if (bmax * kpx > umax) kpx = umax / bmax;   // gemeinsam stauchen, nie nur unten
        unterH = Math.max(schmal ? 16 : 20, bmax * kpx);
      }
      spur("strom", oben + unterH, 14);
    }
    if (hatSpur("akku")) spur("akku", schmal ? 62 : 74, 14);
    if (hatSpur("puffer")) spur("puffer", schmal ? 58 : 70, 14);
    for (const r of extras) { spur("x_" + r.def.name, 46, 14); g.spuren["x_" + r.def.name].eine = r; }
    if (baender.length) spur("band", baender.length * 10, 12);
    const unten = y;
    g.unten = unten;   // MAUS_WERTE_V1: Laenge der Maus-Linie
    const H = y + (schmal ? 30 : 32);
    // Skalen
    let svg = "", nullLinie = "";   // NETZ_UNTEN_V1: Nulllinie ueber den Flaechen
    const lin = (lo, hi, y0, y1) => { const sp = hi - lo || 1; return (v) => y1 - (Math.max(lo, Math.min(hi, v)) - lo) / sp * (y1 - y0); };
    const sammeln = (filter, eigen) => { const v = []; for (const r of sicht) if (filter(r)) for (const w of this._werteVon(r, eigen)) v.push(w); return v; };
    const achse = [];
    const text = (x, yy, t, kl, anker) => achse.push('<text x="' + (+x).toFixed(1) + '" y="' + (+yy).toFixed(1) + '" class="' + (kl || "t") + '"' +
      (anker ? ' text-anchor="' + anker + '"' : "") + ">" + esc(t) + "</text>");
    let gitter = "";
    const hlinie = (yy) => { gitter += "M" + L + "," + yy.toFixed(1) + "H" + (W - R); };
    if (g.spuren.strom) {
      const sp = g.spuren.strom;
      const z0 = sp.y1 - unterH;   // NETZ_UNTEN_V1: Nulllinie
      sp.z0 = z0;
      sp.kpx = kpx;
      const vo = oben / kpx;   // kW am oberen Rand (= vmax; groesser, wenn gestaucht)
      sp.vo = vo;   // LIVE_SPITZE_V1
      sp.vu = 0;
      sp.y = lin(0, vo, sp.y0, z0);
      const st = schritt(vo);
      for (let k = st; k < vo; k += st) { hlinie(sp.y(k)); text(L - 5, sp.y(k) + 4, zahlText(k, k % 1 ? 1 : 0), "t", "end"); }
      text(L - 5, z0 + 4, "0", "t", "end");
      text(L + 6, sp.y0 + 12, "Strom kW", "tl");
      if (unterH) {   // NETZ_UNTEN_V1: Bezug nach unten auf DERSELBEN Skala (positiv = Bezug, beschriftet mit Minus)
        const vu = unterH / kpx;   // kW am unteren Rand
        sp.vu = vu;   // LIVE_SPITZE_V1
        sp.yUnten = (v) => z0 + Math.max(0, Math.min(vu, v)) * kpx;
        let su = 0;   // runde Marke: die kleinste, die 12 px Abstand zur Null hat und noch hineinpasst; sonst keine
        for (const m of [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50]) if (!su && m * kpx >= 12 && m <= vu + 1e-9) su = m;
        if (su) for (let k = su; k <= vu + 1e-9; k += su) { hlinie(sp.yUnten(k)); text(L - 5, sp.yUnten(k) + 4, "-" + zahlText(k, k % 1 ? 1 : 0), "t", "end"); }
        hlinie(sp.y1);
        text(L + 6, sp.y1 - 4, su ? "Netzbezug kW" : "Netzbezug", "tk");
        nullLinie = '<line class="null" x1="' + L + '" x2="' + (W - R) + '" y1="' + z0.toFixed(1) + '" y2="' + z0.toFixed(1) + '"/>';
      } else hlinie(sp.y1);
      const ev = sammeln((r) => r.def.spur === "strom", true);
      if (ev.length) sp.yPlan = lin(Math.min(0, ...ev), Math.max(...ev) || 1, sp.y0, z0);
    }
    if (g.spuren.akku) {
      const sp = g.spuren.akku;
      sp.y = lin(0, 100, sp.y0, sp.y1);
      for (const k of [0, 50, 100]) { hlinie(sp.y(k)); text(L - 5, sp.y(k) + 4, "" + k, "t", "end"); }
      text(L + 6, sp.y0 + 12, "Akku %", "tl");
      const ev = sammeln((r) => r.def.spur === "akku", true);
      if (ev.length) sp.yPlan = lin(Math.min(...ev), Math.max(...ev) + 1e-9, sp.y0, sp.y1);
    }
    const freieSkala = (name, filter, titel) => {
      const sp = g.spuren[name];
      if (!sp) return;
      const v = sammeln(filter, false);
      let lo = v.length ? Math.min(...v) : 0, hi = v.length ? Math.max(...v) : 1;
      const pad = Math.max(0.5, (hi - lo) * 0.1);
      lo -= pad; hi += pad;
      sp.y = lin(lo, hi, sp.y0, sp.y1);
      hlinie(sp.y1);
      text(L - 5, sp.y0 + 9, zahlText(hi, hi - lo < 5 ? 1 : 0), "t", "end");
      text(L - 5, sp.y1 + 3, zahlText(lo, hi - lo < 5 ? 1 : 0), "t", "end");
      text(L + 6, sp.y0 + 12, titel, "tl");
      const ev = sammeln(filter, true);
      if (ev.length) {
        const a = Math.min(...ev), b = Math.max(...ev), p2 = Math.max(0.5, (b - a) * 0.1);
        sp.yPlan = lin(a - p2, b + p2, sp.y0, sp.y1);
        const er = sicht.find((r) => filter(r) && r.plan && r.plan.eigen);
        text(W - R - 4, sp.y0 + 12, "Plan in " + (er.plan.einheit || "?") + ": " + zahlText(a - p2, 0) + "\u2013" + zahlText(b + p2, 0), "t", "end");
      }
    };
    const pr = sicht.find((r) => r.def.spur === "puffer");
    freieSkala("puffer", (r) => r.def.spur === "puffer", "Puffer" + (pr && pr.einheit ? " " + pr.einheit : ""));
    freieSkala("preis", (r) => r.def.spur === "preis", "Preis ct");
    for (const r of extras) freieSkala("x_" + r.def.name, (x) => x === r, r.def.titel + (r.einheit ? " " + r.einheit : ""));
    if (g.spuren.band) {
      const sp = g.spuren.band;
      sp.y = () => sp.y0;
      baender.forEach((r, k) => {
        const yy = sp.y0 + k * 10;
        r.band = [yy + 1, yy + 8];
        text(L - 4, yy + 8, r.def.kurz || r.def.titel, "tb", "end");
      });
    }
    // Zeitraster: Stunden (6 h bzw. 12 h) und Mitternacht
    let tage = "";
    const stufe = schmal ? 12 : 6;
    for (let t = Math.ceil(g.T0 / 3600000) * 3600000; t <= g.T1; t += 3600000) {
      const d = new Date(t);
      if (d.getMinutes() !== 0) continue;
      const xx = this._x(t).toFixed(1);
      if (d.getHours() === 0) {
        tage += "M" + xx + ",8V" + (unten + 4);
        const name = d.toDateString() === new Date(jetzt).toDateString() ? "heute" :
          (d.toDateString() === new Date(jetzt + 86400000).toDateString() ? "morgen" : TAG[d.getDay()] + " " + d.getDate() + "." + (d.getMonth() + 1) + ".");
        text(+xx + 3, unten + (schmal ? 26 : 28), name, "tl");
      } else if (d.getHours() % stufe === 0) {
        gitter += "M" + xx + "," + (g.spuren.strom ? g.spuren.strom.y0 : 8) + "V" + unten;
        text(xx, unten + 13, zweistellig(d.getHours()), "t", "middle");
      }
    }
    // Zukunft hinterlegen
    const xj = this._x(jetzt);
    svg += '<rect class="zukunft" x="' + xj.toFixed(1) + '" y="4" width="' + (W - R - xj).toFixed(1) + '" height="' + (unten - 2) + '"/>';
    svg += this._preisFarbe(g);   // PREIS_FARBE_V1: Baender unter Gitter und Stufenlinie
    svg += '<path class="gitter" d="' + gitter + '"/><path class="tag" d="' + tage + '"/>';
    svg += this._akkuUnten(g, schmal);   // AKKU_HALTEN_ANZEIGE_V1: B\u00e4nder und Schraffur unter der Akku-Linie
    // Reihen: je Reihe EIN Pfad
    const ordnung = ["pv", "haus", "geraete", "wp", "auto", "netz"];
    sicht.sort((a, b) => {
      const ia = ordnung.indexOf(a.def.name), ib = ordnung.indexOf(b.def.name);
      return (ia < 0 ? 50 : ia) - (ib < 0 ? 50 : ib);
    });
    for (const r of sicht) {
      const f = FARBE[r.def.name] || FARBE.extra;
      const art = r.def.art;
      if (art === "grenze") continue;   // AKKU_HALTEN_ANZEIGE_V1: als Band in _akkuUnten
      let attr;
      if (art === "band") attr = 'class="r band" fill="' + f + '" stroke="none"';
      else if (art === "flaeche") attr = 'class="r" fill="' + f + '" fill-opacity=".28" stroke="' + f + '" stroke-width="1.6"';
      else attr = 'class="r" fill="none" stroke="' + f + '" stroke-width="' + (r.def.spur === "strom" ? 1.8 : 2.2) + '" stroke-linejoin="round"';
      if (r.plan && r.plan.art === "flaeche" && art !== "flaeche" && art !== "band") attr = attr.replace('fill="none"', 'fill="' + f + '" fill-opacity=".2"');
      plan.push('<path data-reihe="' + esc(r.def.name) + '"' + (r.haupt ? ' data-haupt="' + esc(r.haupt) + '"' : "") + " " + attr + ' d="' + this._d(r) + '"/>');
    }
    svg += plan.join("");
    svg += nullLinie;
    // Plan heller: Schleier ueber der Zukunft; ohne Plan der Satz in Klartext
    svg += '<rect class="schleier" x="' + xj.toFixed(1) + '" y="4" width="' + (W - R - xj).toFixed(1) + '" height="' + (unten - 2) + '"/>';
    if (!this._planOk()) {
      const sp = g.spuren.strom || g.spuren.akku || { y0: 20, y1: 60 };
      const mitte = (xj + W - R) / 2, breite = W - R - xj - 12;
      const zeilen = this._umbrechen(this._planGrund(), Math.max(12, Math.floor(breite / 7.2)));
      let yy = (sp.y0 + sp.y1) / 2 - (zeilen.length * 16) / 2;
      text(mitte, yy, "Plan", "tpb", "middle");
      for (const z of zeilen) { yy += 16; text(mitte, yy, z, "tp", "middle"); }
    } else {
      text(xj + 6, (g.spuren.strom || g.spuren.akku || { y0: 12 }).y0 + 12, "Plan", "tl");
    }
    svg += achse.join("");
    svg += '<line class="jetzt" x1="' + xj.toFixed(1) + '" x2="' + xj.toFixed(1) + '" y1="4" y2="' + (unten + 2) + '"/>';
    svg += '<text class="tl" x="' + (xj - 4).toFixed(1) + '" y="' + ((g.spuren.strom || { y0: 14 }).y0 - 2) + '" text-anchor="end">jetzt</text>';
    this._elBild.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Zeitstrahl">' + svg + "</svg>";
    this._svg = this._elBild.firstChild;
    this._elJetzt = this._svg.querySelector("line.jetzt");
    for (const r of this._reihen) r.pfad = null;
    for (const p of this._svg.querySelectorAll("path[data-reihe]")) {
      const r = this._reihen.find((x) => x.def.name === p.getAttribute("data-reihe"));
      if (r) r.pfad = p;
    }
    this._mausSchl = null;   // MAUS_WERTE_V1: neues Bild -- steht die Maus darueber, zeigt der Kasten die neuen Werte
    if (this._maus && this._elMaus && !this._elMaus.hidden && !this._mausRaf) this._mausRaf = window.requestAnimationFrame(() => { this._mausRaf = 0; this._mausZeigen(); });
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
    const sp = g.spuren.akku;
    if (!sp) return "";
    let s = '<defs><pattern id="zsP" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2.2" height="6" fill="#7a8794" opacity=".5"/></pattern>' +
      '<pattern id="zsK" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2.2" height="6" fill="#7048e8" opacity=".45"/></pattern></defs>';
    // Schraffur: dicht = gesperrt, licht = begrenzt; Plan heller
    const hz = { P: 0, K: 0, H: 0 };
    let hs = "";
    for (const v of this.haltViertel()) {
      if (v.b <= g.T0 || v.a >= g.T1) continue;
      hz[v.g]++;
      const op = (v.w > 0 ? 0.45 : 1) * (v.plan ? 0.6 : 1);
      const xa = this._x(v.a), xb = this._x(v.b);
      hs += '<rect class="halt" data-halt="' + v.g + (v.plan ? "p" : "") + '" x="' + xa.toFixed(1) + '" y="' + sp.y0.toFixed(1) + '" width="' + (xb - xa + 0.4).toFixed(1) +
        '" height="' + (sp.y1 - sp.y0).toFixed(1) + '" fill="url(#' + (v.g === "K" ? "zsK" : "zsP") + ')"' + (op < 1 ? ' opacity="' + op.toFixed(2) + '"' : "") + "/>";
    }
    // B\u00e4nder: grau von 0 bis zur Untergrenze, hellgr\u00fcn von der Untergrenze bis zum Ladestand (gemessen je Slot, Plan je Punkt)
    const ug = this._reihen.find((r) => r.def.name === "untergrenze"), ak = this._reihen.find((r) => r.def.name === "akku");
    let grau = "", gruen = "";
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
        if (isFinite(q[2]) && q[2] > q[3]) gruen += "M" + xa + "," + yr + "H" + xb + "V" + sp.y(q[2]).toFixed(1) + "H" + xa + "Z";
      }
    }
    if (hs) s += '<g class="halten" pointer-events="none">' + hs + "</g>";
    if (grau) s += '<path class="unter" pointer-events="none" fill="#b9c2cc" fill-opacity=".3" d="' + grau + '"/>';
    if (gruen) s += '<path class="frei" pointer-events="none" fill="#2f9e44" fill-opacity=".22" d="' + gruen + '"/>';
    // Legende im Wortlaut des alten Bildes (Breite entscheidet die Fassung)
    const h = this._halten();
    const hl = hz.P + hz.H ? (hz.K ? "schraffiert: Akku h\u00e4lt (grau: Strom sp\u00e4ter teurer \u00b7 lila: nicht ins Auto)" : "schraffiert: Akku h\u00e4lt, Strom sp\u00e4ter teurer")
      : (hz.K ? "lila schraffiert: Akku h\u00e4lt, nicht ins Auto" : "");
    const hk = hz.P + hz.H ? "schraffiert h\u00e4lt" : (hz.K ? "lila schraffiert h\u00e4lt (Auto)" : "");
    const akF = h && h.status && h.status.indexOf("OK") !== 0 ? " \u00b7 Akku-Protokoll: " + h.status.split(":")[0] : "";
    const band = !!grau;
    const lang = band ? (schmal ? "hellgr\u00fcn freier Akku \u00b7 grau Untergrenze" : "hellgr\u00fcn freier Akku (f\u00fcr die WP) \u00b7 grau bis zur Untergrenze (f\u00fcrs Haus)") : "";
    const mittel = band ? "hellgr\u00fcn freier Akku \u00b7 grau Untergrenze" : "", kurz = band ? "freier Akku \u00b7 Untergrenze" : "";
    const zus = (a, b) => [a, b].filter(Boolean).join(" \u00b7 ");
    const kap = [zus(lang, hl) + akF, zus(mittel, hk) + akF, zus(kurz, hk) + akF];
    const breite = g.W - g.R - g.L - 12;
    const tw = (t) => { let w = 0; for (const c of t) w += " .,:;!|il\u00b7'()".indexOf(c) >= 0 ? 0.3 : ("mwMW%".indexOf(c) >= 0 ? 0.86 : (c >= "A" && c <= "Z" ? 0.66 : 0.56)); return w * 11; };
    const z = kap.find((k) => k && tw(k) < breite) || kap[2];
    if (z) s += '<text class="tk" data-rolle="akku-legende" x="' + (g.L + 6).toFixed(1) + '" y="' + (sp.y1 - 4).toFixed(1) + '">' + esc(z) + "</text>";
    return s;
  }

  // ---- PREIS_FARBE_V1: Baender der Preis-Spur gruen (billig) -> rot (teuer), Rang im gezeigten Fenster (Messung und Plan gemeinsam) ----
  _preisFarbe(g) {
    const sp = g.spuren.preis;
    const r = this._reihen.find((x) => x.def.name === "preis" && x.def.spur === "preis");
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
      if (!liste.length) k.push(this._satz("keine Absicht im Plan"));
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

  // ---- Antippen ----
  _mehrInfo(id) {
    this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: id } }));
  }

  _antippen(e) {
    if (!this._geo || !this._svg) return;
    const p = e.target && e.target.closest ? e.target.closest("path[data-reihe]") : null;
    if (p && p.getAttribute("data-haupt")) { this._mehrInfo(p.getAttribute("data-haupt")); return; }
    const box = this._svg.getBoundingClientRect();
    if (!box.width) return;
    const z = this._zeiger;
    this._zeiger = null;
    const cx = z && Math.abs(z.x - e.clientX) <= 1 && Math.abs(z.y - e.clientY) <= 1 ? z.x : e.clientX;   // ZEIT_GLEICH_V1
    const xs = (cx - box.left) / box.width * this._geo.W;
    const g = this._geo;
    const t = g.T0 + (xs - g.L) / (g.W - g.L - g.R) * (g.T1 - g.T0);
    if (t < g.T0 || t > g.T1) return;
    const nun = ZEIT_GLEICH ? Date.now() : undefined;   // ZEIT_GLEICH_V1: EINE Jetzt-Grenze fuer Zeit, Kopf und Werte dieser Abfrage
    this._dialogOeffnen(this._werteZeit(t, nun), nun);
  }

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

  // ZEIT_GLEICH_V1: EINE Zeit fuer Kasten und Dialog -- der Beginn dessen, woran die Werte haengen: Messung der 5-min-Slot, Live die Minute,
  // Plan das Viertel (nie vor jetzt, damit "Plan" bleibt, was es war). nun = die EINE Jetzt-Grenze der Abfrage (auch fuer Kopf und Werte).
  // Aus: die Zeit der Zeigerlage wie V3.
  _werteZeit(t, nun) {
    if (!ZEIT_GLEICH || !isFinite(t)) return t;
    const j = this._jetzt;
    if (isFinite(this._T0) && t <= j + 1) return this._T0 + Math.max(0, Math.floor((t - this._T0) / SLOT)) * SLOT;
    const ab = Math.floor(j) + 2;
    if (t <= nun) return Math.min(t, Math.max(ab, Math.floor(t / 60000) * 60000));
    return Math.max(Math.floor(nun) + 1, Math.floor(t / VIERTEL) * VIERTEL);
  }

  // MAUS_WERTE_V1: Kopf und Zeilen des Werte-Fensters -- der Dialog (mit Knoepfen "Verlauf") und der Maus-Kasten (ohne) zeigen dieselbe Tabelle
  _werteKopf(t, nun) {
    const d = new Date(t);
    const zukunft = t > (nun === undefined ? Date.now() : nun);
    return "<b>" + TAG[d.getDay()] + " " + hm(t) + "</b> \u00b7 " + (zukunft ? "Plan" : "gemessen");
  }
  _werteZeilen(t, knoepfe, nun) {
    let h = "";
    for (const r of this._reihen) {
      if (r.def.spur === "intern") continue;
      const w = this._wertBei(r, t, nun);
      if (!isFinite(w.v) && (ZEILEN_MIT_WERT || !r.haupt)) continue;   // ZEILEN_MIT_WERT_V1: ohne Wert keine Zeile, Kasten wie Dialog
      let wt;
      if (r.def.art === "band") wt = isFinite(w.v) ? (w.v > 0 ? "an" : "aus") : "\u2013";
      else wt = zahlText(this._anzeigeWert(r, w.v)) + (isFinite(w.v) && r.einheit ? " " + (w.plan && r.plan && r.plan.eigen ? r.plan.einheit : r.einheit) : "");
      h += "<tr><td>" + esc(r.def.titel) + '</td><td class="w">' + esc(wt) + "</td>" + (knoepfe ? "<td>" +
        (r.haupt ? '<button data-haupt="' + esc(r.haupt) + '">Verlauf</button>' : "") + "</td>" : "") + "</tr>";
    }
    return h;
  }

  // MAUS_WERTE_V1: Linie und Kasten an die letzte Zeigerlage (einmal je Bildschirmbild); ausserhalb der Zeitachse weg
  _mausZeigen() {
    const m = this._maus, g = this._geo;
    if (!m || !g || !this._svg || !this._svg.isConnected) { this._mausWeg(false); return; }
    const box = this._svg.getBoundingClientRect();
    if (!box.width) return;
    const xs = (m.x - box.left) / box.width * g.W;
    if (xs < g.L || xs > g.W - g.R) { this._mausWeg(false); return; }
    const nun = ZEIT_GLEICH ? Date.now() : undefined;   // ZEIT_GLEICH_V1: EINE Jetzt-Grenze je Abfrage, dieselbe Regel wie der Dialog
    const t = this._werteZeit(g.T0 + (xs - g.L) / (g.W - g.L - g.R) * (g.T1 - g.T0), nun);
    let li = this._svg.querySelector("line.mauslinie");
    if (!li) {
      li = document.createElementNS("http://www.w3.org/2000/svg", "line");
      li.setAttribute("class", "mauslinie");
      li.setAttribute("y1", "4");
      li.setAttribute("y2", String((g.unten || 0) + 2));
      this._svg.appendChild(li);
    }
    li.setAttribute("x1", xs.toFixed(1));
    li.setAttribute("x2", xs.toFixed(1));
    li.style.display = "";
    const k = this._werteKopf(t, nun) + "|" + Math.floor(t / 60000);
    if (k !== this._mausSchl) {   // Inhalt nur neu, wenn sich Minute oder gemessen/Plan aendert
      this._mausSchl = k;
      this._elMaus.innerHTML = this._werteKopf(t, nun) + "<table>" + this._werteZeilen(t, false, nun) + "</table>";
    }
    this._elMaus.hidden = false;
    const kr = this._karte.getBoundingClientRect(), bw = this._elMaus.offsetWidth, bh = this._elMaus.offsetHeight;
    let x = m.x - kr.left + 14, y = m.y - kr.top + 14;
    if (x + bw > kr.width - 4) x = m.x - kr.left - 14 - bw;   // rechts kein Platz: links vom Zeiger
    if (y + bh > kr.height - 4) y = m.y - kr.top - 14 - bh;   // unten kein Platz: ueber dem Zeiger
    x = Math.max(4, Math.min(x, kr.width - bw - 4));
    y = Math.max(4, Math.min(y, kr.height - bh - 4));
    this._elMaus.style.transform = "translate(" + Math.round(x) + "px, " + Math.round(y) + "px)";
  }
  _mausWeg(ganz) {
    if (ganz) this._maus = null;
    if (this._elMaus) this._elMaus.hidden = true;
    this._mausSchl = null;
    const li = this._svg ? this._svg.querySelector("line.mauslinie") : null;
    if (li) li.style.display = "none";
  }

  _dialogOeffnen(t, nun) {
    if (!this._dialog) {
      this._dialog = document.createElement("dialog");
      this._dialog.addEventListener("click", (e) => {
        const b = e.target.closest ? e.target.closest("button") : null;
        if (e.target === this._dialog || (b && b.getAttribute("data-zu") !== null)) { this._dialog.close(); return; }
        if (b && b.getAttribute("data-haupt")) { this._dialog.close(); this._mehrInfo(b.getAttribute("data-haupt")); }
      });
      this._karte.appendChild(this._dialog);
    }
    this._mausWeg(false);   // MAUS_WERTE_V1: der Kasten geht, wenn der Dialog kommt
    let h = this._werteKopf(t, nun) + "<table>" + this._werteZeilen(t, true, nun);
    h += '</table><div style="text-align:right;margin-top:8px"><button data-zu="1">Schlie\u00dfen</button></div>';
    this._dialog.innerHTML = h;
    if (typeof this._dialog.showModal === "function") this._dialog.showModal(); else this._dialog.setAttribute("open", "");
  }
}

if (!customElements.get("energiesteuerung-zeitstrahl")) {
  customElements.define("energiesteuerung-zeitstrahl", EnergiesteuerungZeitstrahl);
}
