// Energiesteuerung -- Karte "Strom + Waerme" fuer ein Dashboard (KARTE_V1, 26.11.2026, Buendel e2612a).
// Nutzer 26.11. 19:16 (BEREINIGT_V1) "ja mach A": die erste Seite des Hauptdashboards IST die Seite "Strom + Waerme" -- ohne zweiten Code:
// die Karte holt aus hass.panels die eigene Seite der Integration (Pfad strom-waerme, von gesicht.py angelegt), laedt deren Modul
// (dieselbe Adresse mit Cache-Bust wie die Seitenleiste, also dasselbe Modul) und setzt das Element energiesteuerung-panel ein.
// Nur dieses Element, nur ein Modul unter /energiesteuerung_static/panel.js -- sonst ein Satz statt der Seite.
// Als Karte gibt es kein eigenes Menue-Symbol (das Dashboard hat seine Kopfleiste); schmal/breit folgt der Breite der Karte.
// Reines ASCII: Umlaute als \u-Escapes. Typ im Dashboard: custom:energiesteuerung-karte (Ansicht type: panel).

const KARTE_PFAD = "strom-waerme";
const KARTE_ELEMENT = "energiesteuerung-panel";
const KARTE_MODUL = "/energiesteuerung_static/panel.js";
const KARTE_SCHMAL_PX = 870;   // wie HA: darunter "narrow"
const KARTE_LADEN_MS = 15000;  // Modul geladen, Element nicht definiert -> nach 15 s ein Satz statt einer leeren Karte (Zweitpruefer e2612a)

class EnergiesteuerungKarte extends HTMLElement {
  constructor() {
    super();
    this._hass = null;
    this._seite = null;
    this._laedt = false;
    this._grund = "";
    this._ro = null;
  }
  setConfig(c) { this._cfg = c || {}; }
  getCardSize() { return 50; }
  getGridOptions() { return { columns: "full" }; }
  set hass(h) {
    this._hass = h;
    this._sicher(() => {
      this._los();
      if (!this._seite) return;
      // die Seite wurde neu angemeldet (Integration neu geladen, neue Teile): die neue Panel-Info nachreichen (Zweitpruefer e2612a)
      const pn = h && h.panels && h.panels[KARTE_PFAD];
      if (pn && pn !== this._pn) { this._pn = pn; this._seite.panel = pn; }
      this._seite.hass = h;
    });
  }
  get hass() { return this._hass; }
  connectedCallback() {
    this.style.display = "block";
    if (!this._ro && window.ResizeObserver) {
      this._ro = new ResizeObserver(() => this._sicher(() => this._breite()));
      this._ro.observe(this);
    }
    this._sicher(() => this._los());
  }
  disconnectedCallback() {
    if (this._ro) { this._ro.disconnect(); this._ro = null; }
  }
  _sicher(f) {
    try { f(); } catch (e) { console.error("energiesteuerung-karte", e); this._satz("Strom + W\u00e4rme: Fehler in der Karte (" + String((e && e.message) || e).slice(0, 80) + ")"); }
  }
  _satz(t) {
    if (this._grund === t) return;
    this._grund = t;
    const d = document.createElement("div");
    d.setAttribute("data-rolle", "karte-satz");
    d.style.cssText = "padding:16px;border-left:6px solid var(--error-color,#c62828);background:var(--card-background-color,#fff);border-radius:8px;font-size:14px";
    d.textContent = t;
    this.replaceChildren(d);
    this._seite = null;
  }
  _breite() {
    if (!this._seite) return;
    const w = this.clientWidth;
    if (w > 0) this._seite.narrow = w < KARTE_SCHMAL_PX;
  }
  _los() {
    if (this._seite || this._laedt || !this._hass) return;
    const pn = this._hass.panels && this._hass.panels[KARTE_PFAD];
    const pc = pn && pn.config && pn.config._panel_custom;
    const u = pc && typeof pc.module_url === "string" ? pc.module_url : "";
    if (!pc || pc.name !== KARTE_ELEMENT || u.split("?")[0] !== KARTE_MODUL) {
      this._satz("Die Seite \u201eStrom + W\u00e4rme\u201c ist nicht geladen (Integration energiesteuerung) \u2013 in der Seitenleiste nachsehen.");
      return;
    }
    this._laedt = true;
    const frist = new Promise((_, nein) => window.setTimeout(() => nein(new Error("Element nicht definiert nach " + (KARTE_LADEN_MS / 1000) + " s")), KARTE_LADEN_MS));
    import(u).then(() => Promise.race([customElements.whenDefined(KARTE_ELEMENT), frist])).then(() => this._sicher(() => {
      this._laedt = false;
      if (this._seite) return;
      const p = document.createElement(KARTE_ELEMENT);
      p.setAttribute("data-karte", "");   // PANEL_V6: kein eigenes Menue-Symbol
      p.narrow = this.clientWidth > 0 && this.clientWidth < KARTE_SCHMAL_PX;
      p.route = { prefix: "/" + KARTE_PFAD, path: "" };
      p.panel = pn;
      this._pn = pn;
      p.hass = this._hass;
      this._grund = "";
      this.replaceChildren(p);
      this._seite = p;
    })).catch((e) => { this._laedt = false; this._satz("Strom + W\u00e4rme nicht ladbar (" + String((e && e.message) || e).slice(0, 80) + ")"); });
  }
}

if (!customElements.get("energiesteuerung-karte")) {
  customElements.define("energiesteuerung-karte", EnergiesteuerungKarte);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "energiesteuerung-karte", name: "Strom + W\u00e4rme", description: "Die Seite Strom + W\u00e4rme als Karte (Ansicht Panel)" });
}
