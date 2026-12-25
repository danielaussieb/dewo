// Energiesteuerung -- "Was die App geregelt hat" (STELLT_V1 22.12.2026 STELLJOURNAL_V1, Nutzer 22.12.: in der App sehen, was sie wann wie regelt; vorn ohne
// Technikwoerter, die Einzelheiten beim Antippen). Drei Stellen, eine Quelle (energiesteuerung/stellt, geholt von panel.js):
//   ort      die Liste: je Handlung Uhrzeit, Satz, Grund; Antippen klappt die Technik auf (Entity, vorher, gesetzt, nachgelesen, Weg, Versuche)
//   hinweis  oben auf der Seite: ein Schalt-Test laeuft gerade, ist bestanden (sechs Stunden lang oder bis ihn jemand wegklickt, GESEHEN_TEST_V1) oder nicht bestanden (bis zum naechsten); Antippen fuehrt in die Liste
//   fenster  im Fenster einer Kachel: "Zuletzt gestellt" und davor, nur dieses Geraet
// Liest nur, ruft HA nie selbst, setzt nur Text. Reines ASCII: Umlaute als \u-Escapes.

export const VERSION = "STELLT_V1";
const ERSTE = 8, MEHR = 25, FENSTER_N = 4;   // so viele Handlungen stehen zuerst da, kommen dazu, stehen im Fenster einer Kachel
const LAEUFT_MS = 5000, GUT_ZEIGEN_S = 6 * 3600;   // Takt, waehrend ein Test laeuft; so lange steht ein bestandener Test oben, wenn ihn niemand wegklickt
const ERGEBNIS = { bestanden: "bestanden", fehl: "nicht bestanden", laeuft: "l\u00e4uft" };

function el(tag, klasse, text) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  if (text !== undefined && text !== null) e.textContent = String(text);
  return e;
}
function zwei(n) { return (n < 10 ? "0" : "") + n; }
function uhr(d, s) { return zwei(d.getHours()) + ":" + zwei(d.getMinutes()) + (s ? ":" + zwei(d.getSeconds()) : ""); }
export function tag(d, jetzt) {
  const a = new Date(d.getFullYear(), d.getMonth(), d.getDate()), b = new Date(jetzt.getFullYear(), jetzt.getMonth(), jetzt.getDate());
  const n = Math.round((b - a) / 86400000);
  if (n === 0) return "heute";
  if (n === 1) return "gestern";
  return ["Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag"][d.getDay()] + ", " + d.getDate() + "." + (d.getMonth() + 1) + ".";
}
export function dauer(von, bis) {
  const s = Math.round((new Date(bis) - new Date(von)) / 1000);
  if (!isFinite(s) || s < 0) return "";
  return s < 90 ? s + " s" : Math.round(s / 60) + " min";
}
function satz(v, mitName) { return v.art === "test" ? (mitName ? v.name + ": " : "") + v.satz : mitName ? v.name + " " + v.satz : v.satz.charAt(0).toUpperCase() + v.satz.slice(1); }
function gut(v) { return v && typeof v === "object" && typeof v.satz === "string" && typeof v.name === "string" && !isNaN(new Date(v.um).getTime()); }

export function technik(v) {   // die Ebene darunter: hier stehen die Entities und Werte
  const t = el("div", "sj-technik");
  t.setAttribute("data-rolle", "stellt-technik");
  const L = Array.isArray(v.technik) ? v.technik : [];
  if (!L.length) { t.appendChild(el("div", "sj-fuss", "Zu diesem Test sind keine einzelnen Schaltungen aufgezeichnet.")); return t; }
  const tb = el("table"), kopf = el("tr");
  for (const n of ["Gestellt", "vorher", "gesetzt", "zur\u00fcckgelesen"]) kopf.appendChild(el("th", "", n));
  tb.appendChild(kopf);
  for (const z of L) {
    const tr = el("tr"), wer = el("td", "sj-ziel");
    if (z.was) wer.appendChild(el("div", "", z.was));
    wer.appendChild(el("code", "", z.ziel));
    tr.appendChild(wer);
    const zelle = (n, x, k) => { const td = el("td", k || "", x); td.setAttribute("data-kopf", n); tr.appendChild(td); };
    zelle("vorher", z.vorher);
    zelle("gesetzt", z.gesetzt);
    if (z.ok === false) zelle("zur\u00fcckgelesen", "nicht angenommen" + (z.fehler ? " (" + z.fehler + ")" : ""), "sj-schlecht");
    else if (z.gelesen === null || z.gelesen === undefined) zelle("zur\u00fcckgelesen", "\u2013");
    else zelle("zur\u00fcckgelesen", (z.bestaetigt ? "\u2713 " : "") + z.gelesen, z.bestaetigt ? "sj-gut" : "sj-schlecht");
    tb.appendChild(tr);
  }
  t.appendChild(tb);
  const wege = Array.from(new Set(L.map((z) => z.weg))), mehr = Math.max(...L.map((z) => z.versuche || 1));
  t.appendChild(el("div", "sj-fuss", uhr(new Date(v.um), true) + " \u00b7 Weg: " + wege.join(" und ") + (mehr > 1 ? " \u00b7 " + mehr + " Versuche" : "")));
  return t;
}

export class Stellt {
  constructor(o) {
    this._o = o;
    this._d = null;
    this._filter = "";
    this._n = ERSTE;
    this._auf = new Set();
    this._uhr = null;
    this._laeuft = false;
    this._sig = "";
    this._weg = new Set();   // GESEHEN_TEST_V1: hier weggeklickt, bis die Antwort es bestaetigt
  }
  ruhe() { window.clearTimeout(this._uhr); this._uhr = null; }
  async laden() {
    if (this._laeuft) return;
    this._laeuft = true;
    let d = null;
    try { d = await this._o.holen(); } catch (e) { d = { ok: false, grund: "nicht lesbar" }; }
    this._laeuft = false;
    if (d && d.ok) d.vorgaenge = (d.vorgaenge || []).filter(gut);
    if (d && d.ok) { this._d = d; this._grund = ""; } else this._grund = (d && d.grund) || "unbekannt";
    this._alt = !!(d && d.alt);
    this._zeichnen();
    this.ruhe();
    if (d && d.ok && d.vorgaenge.some((v) => v.ergebnis === "laeuft") && this._o.ort.isConnected && document.visibilityState === "visible") this._uhr = window.setTimeout(() => this.laden(), LAEUFT_MS);
  }
  _zeichnen() {
    const ort = this._o.ort;
    ort.style.display = this._alt && !this._d ? "none" : "";   // eine aeltere App kennt die Liste nicht: kein leerer Abschnitt
    if (this._o.huelle) this._o.huelle.style.display = ort.style.display;   // BAENDER_V1: der zugeklappte Abschnitt drumherum
    const sig = JSON.stringify([this._d, this._grund, this._filter, this._n, Array.from(this._auf), new Date().toDateString()]);
    this._hinweis();
    if (sig === this._sig) return;
    this._sig = sig;
    const fokus = ort.getRootNode().activeElement, fk = fokus && fokus.getAttribute ? fokus.getAttribute("data-k") : null;
    const karte = el("div", "sj-karte"), V = this._d ? this._d.vorgaenge : [];
    karte.setAttribute("data-rolle", "stellt");
    karte.appendChild(el("div", "sj-unter", "Jede \u00c4nderung an einem Ger\u00e4t: wann, was und warum. Antippen zeigt die Einzelheiten."));
    if (this._grund) karte.appendChild(el("div", "sj-schlecht sj-unter", (this._d ? "Gerade nicht aktuell: " : "") + this._grund));
    const namen = Array.from(new Set(V.map((v) => v.name)));
    const wahl = [["", "Alle"]].concat(namen.sort().map((n) => ["n:" + n, n]));
    if (V.some((v) => v.art === "test")) wahl.push(["test", "Nur Tests"]);
    if (this._filter && !wahl.some((w) => w[0] === this._filter)) this._filter = "";
    if (wahl.length > 2) {
      const c = el("div", "sj-chips");
      for (const [k, n] of wahl) {
        const b = el("button", "", n);
        b.type = "button";
        b.setAttribute("data-k", "f" + k);
        b.setAttribute("aria-pressed", String(k === this._filter));
        b.addEventListener("click", () => { this._filter = k; this._n = ERSTE; this._zeichnen(); });
        c.appendChild(b);
      }
      karte.appendChild(c);
    }
    const L = V.filter((v) => !this._filter || (this._filter === "test" ? v.art === "test" : "n:" + v.name === this._filter));
    let letzter = "";
    const jetzt = new Date();
    for (const v of L.slice(0, this._n)) {
      const t = tag(new Date(v.um), jetzt);
      if (t !== letzter) { karte.appendChild(el("div", "sj-tag", t)); letzter = t; }
      karte.appendChild(this._zeile(v));
    }
    if (!L.length && this._d) karte.appendChild(el("div", "sj-unter", "Noch nichts aufgezeichnet. Sobald die App etwas stellt, steht es hier."));
    if (L.length > this._n) {
      const m = el("button", "sj-mehr", "\u00c4ltere zeigen");
      m.type = "button";
      m.setAttribute("data-k", "mehr");
      m.addEventListener("click", () => { this._n += MEHR; this._zeichnen(); });
      karte.appendChild(m);
    } else if (L.length && this._d.seit && this._d.tage && (jetzt - new Date(this._d.seit)) / 86400000 < this._d.tage - 1) {
      const s = new Date(this._d.seit);
      karte.appendChild(el("div", "sj-fuss", "Aufgezeichnet seit " + tag(s, jetzt) + " " + uhr(s) + "."));
    }
    ort.replaceChildren(stil(), ...(this._o.huelle ? [] : [el("h2", "", "Was die App geregelt hat")]), karte);
    if (fk) { const b = Array.from(ort.querySelectorAll("[data-k]")).find((x) => x.getAttribute("data-k") === fk); if (b) b.focus({ preventScroll: true }); }
  }
  _zeile(v) {
    const auf = this._auf.has(v.id), box = el("div", "sj-e");
    box.setAttribute("data-vorgang", v.id);
    const b = el("button", "sj-kopf");
    b.type = "button";
    b.setAttribute("data-k", "v" + v.id);
    b.setAttribute("aria-expanded", String(auf));
    const m = el("span", "sj-mitte"), s = el("span", "sj-satz", satz(v, true));
    if (v.art === "test" && ERGEBNIS[v.ergebnis]) s.appendChild(el("span", "sj-marke sj-" + v.ergebnis, ERGEBNIS[v.ergebnis]));
    else if (v.ok === false) s.appendChild(el("span", "sj-marke sj-fehl", "nicht angenommen"));
    else if (v.folgt === false) s.appendChild(el("span", "sj-marke sj-fehl", "Ger\u00e4t folgt nicht"));
    m.appendChild(s);
    if (v.schritt || v.grund) m.appendChild(el("span", "sj-grund", v.schritt || v.grund));
    b.append(el("span", "sj-uhr", uhr(new Date(v.um))), m, el("span", "sj-pfeil", auf ? "\u2304" : "\u203a"));
    b.addEventListener("click", () => { if (auf) this._auf.delete(v.id); else this._auf.add(v.id); this._zeichnen(); });
    box.appendChild(b);
    if (auf) box.appendChild(technik(v));
    return box;
  }
  nur(sw) {   // BAENDER_V1: nur dieses Geraet (vom Zeitband aus)
    const v = (this._d ? this._d.vorgaenge : []).find((x) => sw.indexOf(x.sw) >= 0);
    this._filter = v ? "n:" + v.name : "";
    this._n = ERSTE;
    this._zeichnen();
  }
  _zeigen(v) {   // vom Hinweis in die Liste: aufgeklappt und im Bild
    if (this._o.huelle) this._o.huelle.open = true;
    this._filter = "";
    this._n = Math.max(this._n, this._d.vorgaenge.indexOf(v) + 1);
    this._auf.add(v.id);
    this._zeichnen();
    const z = Array.from(this._o.ort.querySelectorAll("[data-vorgang]")).find((x) => x.getAttribute("data-vorgang") === v.id);
    if (z && z.scrollIntoView) z.scrollIntoView({ block: "center" });
  }
  _hinweis() {
    const T = {}, jetzt = Date.now();
    for (const v of this._d ? this._d.vorgaenge : []) if (v.art === "test" && ERGEBNIS[v.ergebnis] && !T[v.sw]) T[v.sw] = v;   // je Geraet der juengste mit Ergebnis
    const A = Object.keys(T).map((k) => T[k]), ende = (v) => new Date(v.bis || v.um).getTime();
    const L = A.filter((v) => v.ergebnis !== "bestanden"), g = A.filter((v) => v.ergebnis === "bestanden" && (jetzt - ende(v)) / 1000 < GUT_ZEIGEN_S && !(this._d.gesehen || []).includes(v.sw + "|" + v.um) && !this._weg.has(v.sw + "|" + v.um)).sort((a, b) => ende(b) - ende(a))[0];
    if (g) L.push(g);
    const Z = L.map((v) => {
      const b = el("button", "sj-hinweis sj-h-" + v.ergebnis), um = new Date(v.um);
      b.type = "button";
      b.setAttribute("data-rolle", "stellt-hinweis");
      b.appendChild(el("b", "", (v.ergebnis === "bestanden" ? "\u2713 " : "") + "Schalt-Test " + v.name + " " + (v.ergebnis === "laeuft" ? "l\u00e4uft gerade" : ERGEBNIS[v.ergebnis])));
      const d = v.ergebnis === "bestanden" && v.bis ? dauer(v.um, v.bis) : "";
      b.appendChild(el("span", "", v.ergebnis === "laeuft" ? ", seit " + uhr(um) + (v.schritt ? ": " + v.schritt : "") : ", " + tag(um, new Date()) + " " + uhr(um) + (d ? ", dauerte " + d : "")
        + (v.ergebnis === "fehl" && v.grund ? ": " + v.grund : "")));
      b.appendChild(el("span", "sj-pfeil", "\u203a"));
      b.addEventListener("click", () => this._zeigen(v));
      if (v.ergebnis !== "bestanden" || !this._o.gesehen) return b;
      const z = el("div", "sj-hz"), w = el("button", "sj-weg", "Gesehen");
      w.type = "button";
      w.setAttribute("data-rolle", "stellt-gesehen");
      w.setAttribute("aria-label", "Schalt-Test " + v.name + ": gesehen, ausblenden");
      w.addEventListener("click", () => this._gesehen(v));
      z.append(b, w);
      return z;
    });
    const sig = Z.map((b) => b.textContent).join("|");
    if (sig === this._hSig) return;
    this._hSig = sig;
    this._o.hinweis.replaceChildren(...(Z.length ? [stil()].concat(Z) : []));
  }
  _gesehen(v) {   // GESEHEN_TEST_V1: gleich weg; kann Home Assistant es nicht merken, kommt der Hinweis zurueck
    const k = v.sw + "|" + v.um;
    this._weg.add(k);
    this._hinweis();
    this._o.gesehen(k).then((r) => { if (!r || !r.ok) throw new Error("nein"); if (this._d) this._d.gesehen = r.gesehen; }).catch(() => { this._weg.delete(k); this._hinweis(); });
  }
  fenster(ids) {   // -> Knoten fuer das Fenster einer Kachel oder null (die App stellt dort nichts)
    const V = (this._d ? this._d.vorgaenge : []).filter((v) => v.ding && ids.indexOf(v.ding) >= 0);
    if (!V.length) return null;
    const jetzt = new Date(), mit = new Set(V.map((v) => v.name)).size > 1, k = el("div", "sj-fenster");
    k.setAttribute("data-rolle", "stellt-fenster");
    k.append(stil(), el("div", "d-abschnitt", "Zuletzt gestellt"));
    const zeile = (v, gross) => {
      const d = el("details", "sj-f" + (gross ? " sj-gross" : "")), s = el("summary"), um = new Date(v.um);
      s.append(el("span", "sj-satz", satz(v, mit) + (v.art === "test" && ERGEBNIS[v.ergebnis] ? " " + ERGEBNIS[v.ergebnis] : v.ok === false ? " \u2013 nicht angenommen" : v.folgt === false ? " \u2013 Ger\u00e4t folgt nicht" : "")),
        el("span", "sj-grund", tag(um, jetzt) + " " + uhr(um) + (gross && v.grund ? " \u00b7 " + v.grund : "")));
      d.append(s, technik(v));
      return d;
    };
    k.appendChild(zeile(V[0], true));
    if (V.length > 1) {
      k.appendChild(el("div", "d-abschnitt", "Davor"));
      for (const v of V.slice(1, FENSTER_N)) k.appendChild(zeile(v, false));
    }
    return k;
  }
}

function stil() {
  const s = document.createElement("style");
  s.textContent = `
.sj-karte { background: var(--card-background-color, #fff); border-radius: 12px; padding: 10px 14px; border: 1px solid var(--divider-color, rgba(0,0,0,.12)); }
.sj-unter { font-size: 13px; color: var(--secondary-text-color); }
.sj-chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 2px; }
.sj-chips button, .sj-mehr { font: inherit; font-size: 13px; padding: 4px 12px; border-radius: 16px; cursor: pointer; color: var(--primary-text-color);
  background: none; border: 1px solid var(--divider-color, rgba(0,0,0,.25)); }
.sj-chips button[aria-pressed="true"] { background: var(--primary-color, #03a9f4); border-color: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); }
.sj-mehr { margin-top: 10px; }
.sj-tag { font-size: 12px; font-weight: 600; color: var(--secondary-text-color); margin: 12px 0 2px; }
.sj-tag::first-letter { text-transform: uppercase; }
.sj-e { border-top: 1px solid var(--divider-color, rgba(0,0,0,.12)); }
.sj-kopf { display: grid; grid-template-columns: 46px 1fr 16px; gap: 8px; width: 100%; text-align: left; padding: 9px 0; font: inherit; font-size: 15px; color: inherit;
  background: none; border: none; cursor: pointer; }
.sj-uhr { color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
.sj-mitte { display: flex; flex-direction: column; min-width: 0; }
.sj-satz { font-weight: 500; }
.sj-grund { font-size: 13px; color: var(--secondary-text-color); overflow-wrap: anywhere; }
.sj-pfeil { color: var(--secondary-text-color); font-size: 18px; line-height: 1; justify-self: end; }
.sj-satz > .sj-marke { margin: 0 0 0 8px; }
.sj-marke { display: inline-block; padding: 0 8px; border-radius: 6px; font-size: 12px; font-weight: 600; border: 1px solid currentColor; }
.sj-bestanden, .sj-gut { color: var(--success-color, #2e7d32); }
.sj-fehl, .sj-schlecht { color: var(--error-color, #c62828); }
.sj-laeuft { color: var(--primary-color, #0288d1); }
.sj-technik { margin: 0 0 10px; padding: 8px 12px; border-radius: 9px; background: var(--secondary-background-color, #f4f7fa); font-size: 13px; }
.sj-technik table { border-collapse: collapse; width: 100%; font-size: inherit; color: inherit; }
.sj-technik th, .sj-technik td { text-align: left; vertical-align: top; padding: 4px 10px 4px 0; }
.sj-technik th { font-weight: 500; color: var(--secondary-text-color); }
.sj-technik code { font-size: 12px; overflow-wrap: anywhere; color: var(--secondary-text-color); }
.sj-fuss { font-size: 12px; color: var(--secondary-text-color); margin-top: 6px; }
.sj-hinweis { display: block; width: 100%; text-align: left; font: inherit; font-size: 14px; color: var(--primary-text-color); padding: 8px 12px; margin: 0 0 8px; cursor: pointer;
  border: none; border-left: 5px solid var(--primary-color, #0288d1); border-radius: 10px; background: var(--card-background-color, #fff); }
.sj-hinweis .sj-pfeil { margin-left: 6px; }
.sj-hz { display: flex; margin: 0 0 8px; background: var(--card-background-color, #fff); border-radius: 10px; } .sj-hz .sj-hinweis { margin: 0; flex: 1; min-width: 0; }
.sj-weg { font: inherit; font-size: 14px; font-weight: 600; min-height: 44px; padding: 0 16px; border: none; background: none; color: var(--primary-color, #0288d1); cursor: pointer; }
.sj-h-bestanden { border-left-color: var(--success-color, #2e7d32); }
.sj-h-fehl { border-left-color: var(--error-color, #c62828); }
.sj-f { padding: 6px 14px; }
.sj-f summary { cursor: pointer; list-style-position: outside; margin-left: 14px; }
.sj-f .sj-satz { display: block; font-size: 13px; }
.sj-f .sj-grund { display: block; font-size: 12px; }
.sj-gross .sj-satz { font-size: 15px; }
.sj-f .sj-technik { margin: 6px 0 4px; }
@media (max-width: 600px) {
  .sj-technik tr:first-child { display: none; }
  .sj-technik tr { display: block; padding: 5px 0; border-top: 1px solid var(--divider-color, rgba(0,0,0,.12)); }
  .sj-technik td { display: block; padding: 1px 0; }
  .sj-technik td[data-kopf]::before { content: attr(data-kopf) ": "; color: var(--secondary-text-color); }
}`;
  return s;
}
