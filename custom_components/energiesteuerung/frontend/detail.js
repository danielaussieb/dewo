// DETAIL_FENSTER_V1 (25.11.2026) -- Inhalt des Fensters einer Kachel aus den Standort-Daten detail.json (DETAIL_V1, detail_bilden.py):
// die Popups des alten Dashboards, Block fuer Block: werte (Zeilen mit Name, Zustand, Zusatz, Farben), diagramm (wie apexcharts: Spanne,
// Achsen, Reihen Linie/Flaeche/Treppe/Saeule, Gruppierung, Statistik, Umrechnung, Erzeuger), verlauf (wie history-graph), statistik
// (wie statistics-graph), text (Jinja, vom Gesicht gerendert; das Bild reicht die Texte herein), wenn (Bedingungen auf Zustaende), abschnitt.
// Die gerechneten Texte des alten Dashboards kommen aus dem Standort-Modul /local/dewo_detail.js (window.DEWO_DETAIL[kennung], Funktionen
// mit den Signaturen von button-card bzw. apexcharts) -- als Datei geladen wie jede Lovelace-Ressource, nie Code aus Text.
// Regeln wie anlagenbild.js: Vanilla-JS, keine Fremd-Bibliothek, keine ha-*-Elemente, kein HTML-Einsetzen (Text nur ueber textContent; eine
// Grafik, die eine Vorlage als SVG liefert, wird ein <img> mit data:-URL -- darin laeuft kein Code), kein Dienst: Antippen oeffnet den
// HA-Dialog der Entity (dort laesst sich stellen) bzw. ein Unterfenster. Liest hass.states und callWS recorder/* und history/*.
// Fehlerkanal: eine Vorlage, die wirft, zeigt '\u2013' und zaehlt in data-fehler; ein Diagramm ohne Daten sagt es in einem Satz.
// Reines ASCII: Umlaute als \u-Escapes.

// FEHLER_KLAR_V1: was Home Assistant ablehnt, als Satz. Bricht die Verbindung ab, liefert es {type, success, error: {code: 3, message}} -- daraus wurde "[object Object]"
function fehlerText(e) {
  const f = e && typeof e === "object" && e.error && typeof e.error === "object" ? e.error : e;
  if (f === 3 || (f && f.code === 3)) return "die Verbindung zu Home Assistant war kurz weg";
  if (f && typeof f === "object") return typeof f.message === "string" && f.message ? f.message : typeof f.code === "string" || typeof f.code === "number" ? "Fehler " + f.code : "unbekannter Fehler";
  return String(f);
}
export const VERSION = "DETAIL_FENSTER_V2";
const NS = "http://www.w3.org/2000/svg";
const H_DIAGRAMM = 210;
const FARBEN = ["#1c7ed6", "#e8590c", "#2f9e44", "#ae3ec9", "#f59f00", "#0ca678", "#e03131", "#495057"];
const STIL_ERLAUBT = ["color", "background", "background-color", "border", "border-color", "opacity", "font-weight",
  "font-size", "height", "white-space", "letter-spacing", "text-transform", "text-align", "padding", "border-radius"];
// MASS_V1 (25.11. abends, Echtfall e2412a, Nutzer: "teilweise skaliert es unnoetig riesig"; BEREINIGT_V1): die Masse der alten Kacheln gelten mit --
// Schriftgroesse 8..40 px, die Hoehe der Kachel als Mindesthoehe 24..400 px (nie abgeschnitten), Umbruch wie button-card (eine Zeile,
// "..." am Ende; der ganze Text steht im title).
function stilWert(p, s) {
  const px = /^(\d+(?:\.\d+)?)px$/.exec(s);
  if (p === "font-size") return px && +px[1] >= 8 && +px[1] <= 40 ? s : null;
  if (p === "height") return px && +px[1] >= 24 && +px[1] <= 400 ? s : null;
  if (p === "white-space") return ["normal", "nowrap", "pre-line", "pre-wrap"].indexOf(s) >= 0 ? s : null;
  if (p === "text-transform") return ["none", "uppercase", "lowercase", "capitalize"].indexOf(s) >= 0 ? s : null;
  if (p === "padding") return /^(\d+(\.\d+)?px)(\s+\d+(\.\d+)?px){0,3}$/.test(s) && s.split(/\s+/).every((x) => parseFloat(x) <= 40) ? s : null;
  if (p === "letter-spacing") return /^-?\d+(\.\d+)?px$/.test(s) && Math.abs(parseFloat(s)) <= 10 ? s : null;
  if (p === "border-radius") return px && +px[1] <= 40 ? s : null;
  if (p === "text-align") return ["left", "right", "center", "start", "end"].indexOf(s) >= 0 ? s : null;
  return s;
}
// FENSTER_THEMA_V1: die zwei fast schwarzen Farben des alten Dashboards folgen der Schrift des Themas (auf dunklem Grund sonst unsichtbar)
function tinte(f) { return /^#(2b3440|212529)$/i.test(String(f || "")) ? "var(--primary-text-color," + f + ")" : f; }
const BIN_WORT = { on: "an", off: "aus", unavailable: "nicht verf\u00fcgbar", unknown: "unbekannt" };

function el(tag, klasse, text) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  if (text !== undefined && text !== null) e.textContent = String(text);
  return e;
}
function svgEl(tag, attr) {
  const e = document.createElementNS(NS, tag);
  for (const k of Object.keys(attr || {})) e.setAttribute(k, attr[k]);
  return e;
}
function setze(knoten, t) {
  const s = t === null || t === undefined ? "" : String(t);
  if (knoten.textContent !== s) knoten.textContent = s;
}
function zahlText(v, stellen) {
  if (!isFinite(v)) return "\u2013";
  const d = stellen !== undefined ? stellen : Math.abs(v) >= 100 ? 0 : Math.abs(v) >= 10 ? 1 : 2;
  return v.toLocaleString("de-DE", { minimumFractionDigits: 0, maximumFractionDigits: d });
}
// Zustand wie HA ihn zeigt: Zahl mit Einheit (deutsches Komma), binaer an/aus, sonst das Wort
function zustandText(o, attribut) {
  if (!o) return "\u2013";
  if (attribut) {
    const a = (o.attributes || {})[attribut];
    if (a === undefined || a === null) return "\u2013";
    return typeof a === "number" ? zahlText(a) : typeof a === "object" ? JSON.stringify(a).slice(0, 80) : String(a);
  }
  const s = String(o.state);
  if (BIN_WORT[s] && (o.entity_id || "").indexOf("binary_sensor.") === 0) return BIN_WORT[s];
  if (s === "unavailable" || s === "unknown") return BIN_WORT[s];
  const n = Number(s);
  const e = (o.attributes || {}).unit_of_measurement;
  if (s.trim() !== "" && isFinite(n)) return zahlText(n) + (e ? " " + e : "");
  if (/^\d{4}-\d\d-\d\d[ T]\d\d:\d\d/.test(s)) {
    const d = new Date(s.replace(" ", "T"));
    if (isFinite(d)) return d.toLocaleString("de-DE", { weekday: "short", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
  }
  return BIN_WORT[s] || s;
}
// FENSTER_KLAR_V1: was die Zeile bedeutet, statt des rohen Zustands; null = wie bisher. plan: Entity des Geraets -- hat die App den Start uebernommen, steht er da.
// worte: {on, off}. vorbei: das Ende des Zeitraums ist vergangen, die Angabe gilt nicht mehr
function klarText(z, o, st) {
  const p = z.plan ? st[z.plan] : null;
  if (z.plan && (!p || p.state === "unavailable" || p.state === "unknown")) return BIN_WORT.unavailable;
  if (p) {   // dieselbe Reihenfolge wie im Fenster "Geraete einschalten": erst was nicht geht, dann der Plan
    const a = p.attributes || {}, g = String(a.grund || ""), e = a.einmal && typeof a.einmal === "object" ? a.einmal : {};
    const not = st["binary_sensor.energiesteuerung_motor_not_aus"];
    if (not && not.state === "on") return "zeigt nur, schaltet nichts";
    if (p.state === "Fehler") return "St\u00f6rung, bitte nachsehen";
    if (p.state === "gesperrt" || g.indexOf("gesperrt") === 0) return "gesperrt";
    if (g.indexOf("aus von Hand") === 0 || ((e.phase === "wartet" || e.phase === "laeuft" || (o && o.state === "on")) && !a.scharf)) return "Automatik aus";
    if ((e.phase === "wartet" || e.phase === "laeuft") && g.indexOf("Hand ruht") >= 0) return "von Hand geschaltet";   // solange stellt die App den Kontakt nicht
    if ((e.phase === "laeuft" || p.state === "l\u00e4uft") && e.ohne_lauf) return "nicht angelaufen, bitte nachsehen";
    if (e.phase === "laeuft") return "l\u00e4uft";   // der Zustand allein heisst am Stecker nur: Strom ist an
    if (e.phase === "wartet") {
      const d = new Date(e.geplant || NaN), j = new Date(), t = (x) => new Date(x.getFullYear(), x.getMonth(), x.getDate());
      if (e.unbereit) return "nicht startbereit";
      if (!isFinite(d) || j - d > 900000) return "wartet auf den Start";
      if (d <= j) return "startet gleich";
      const n = Math.round((t(d) - t(j)) / 86400000);
      return "startet " + (n === 0 ? "" : n === 1 ? "morgen " : d.toLocaleDateString("de-DE", { weekday: "short", day: "2-digit", month: "2-digit" }) + " ") + d.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" });
    }
  }
  if (z.vorbei) {   // nur ein lesbares, vergangenes Datum heisst "nicht gesetzt"; ein Ausfall bleibt ein Ausfall
    const zeit = (eid) => { const b = eid ? st[eid] : null, x = b && b.attributes ? b.attributes.timestamp : null; return typeof x === "number" ? x * 1000 : NaN; };
    const ab = zeit(z.vorbei.a), bis = zeit(z.vorbei.b), jetzt = Date.now();
    if (bis <= jetzt) {
      if (z.entity === z.vorbei.b) return ab > jetzt ? "fehlt noch" : "nicht gesetzt";
      if (ab <= jetzt) return "nicht gesetzt";
    }
  }
  return z.worte && o && Object.prototype.hasOwnProperty.call(z.worte, String(o.state)) ? z.worte[String(o.state)] : null;
}
// SVG_UND_V1 (21.12.2026, Echtfall Nebengebaeude): als data:-URL ist eine Grafik strenges XML -- ein nacktes "&" in einem Text der Vorlage
// ("ZIELBAND & BEDARF") machte das ganze Bild leer (weisse Flaeche); button-card hatte es geschluckt. Jedes "&", das keine XML-Referenz
// beginnt (amp lt gt quot apos, &#..; &#x..;), wird "&amp;". Laedt das Bild trotzdem nicht, steht ein Satz da statt einer leeren Flaeche.
// Grenze: auch in CDATA wird "&" ersetzt (dort steht es dann woertlich als "&amp;"); keine Vorlage des Standorts nutzt CDATA.
function svgUnd(t) {
  return t.replace(/&(?!(?:amp|lt|gt|quot|apos|#[0-9]+|#x[0-9a-fA-F]+);)/g, "&amp;");
}
// Ausgabe einer Vorlage: SVG -> Bild, sonst Text (Markup wird zu Text, nie eingesetzt)
function ausgabeSetzen(knoten, wert) {
  if (wert === null || wert === undefined) { knoten.replaceChildren(); return; }
  const s = String(wert);
  const roh = s.trim();
  const t = roh.indexOf("<svg") === 0 ? svgUnd(roh) : roh;
  if (t.indexOf("<svg") === 0) {
    if (knoten._svg === t) return;
    knoten._svg = t;
    const img = el("img", "dd-grafik");
    const vb = /viewBox="\s*[-\d.]+\s+[-\d.]+\s+([\d.]+)/.exec(t);   // MASS_V1: hoechstens so breit, wie die Vorlage sie zeichnet
    if (vb && +vb[1] >= 50 && +vb[1] <= 2000) img.style.maxWidth = Math.round(+vb[1]) + "px";
    img.setAttribute("alt", "");
    img.addEventListener("error", () => { if (knoten._svg === t) knoten.replaceChildren(el("div", "dd-satz", "Grafik nicht lesbar")); }, { once: true });
    img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(t);
    knoten.replaceChildren(img);
    return;
  }
  knoten._svg = null;
  if (t.indexOf("<") >= 0) {
    if (knoten._html === t) return;
    const doc = new DOMParser().parseFromString(t, "text/html");   // inert: kein Skript, kein Ereignis
    // HTML_SICHER_V1 (Teil 2, "Heute und morgen"): eine Vorlage mit Klassen oder eigenem Stil wird nachgebaut -- nur erlaubte Elemente,
    // Klassen, title und gepruefte Stil-Eigenschaften, Text nur als Text, ihr CSS ohne url()/@import in einem eigenen Schatten-Baum
    // (wirkt nur dort); sonst wie bisher nur der Text
    if (/<style|\sclass=/.test(t) && doc.body) {
      knoten._html = t;
      const wirt = el("div", "dd-html");
      const sr = wirt.attachShadow({ mode: "open" });
      const css = Array.from(doc.querySelectorAll("style")).map((x) => x.textContent || "").join("\n");
      // kein Escape (\75 rl( waere url(), keine Adresse ueber url/image-set/image()/src()/@import/@font-face/@namespace (Zweitpruefer e2512b)
      if (css && !/\\|url|image-set|image\s*\(|src\s*\(|@import|@font-face|@namespace|expression|javascript|behavior|-moz-binding/i.test(css)) sr.appendChild(el("style", null, css));
      for (const k of Array.from(doc.body.childNodes)) { const n = htmlNachbau(k, 0); if (n) sr.appendChild(n); }
      knoten.replaceChildren(wirt);
      return;
    }
    knoten._html = null;
    setze(knoten, (doc.body && doc.body.textContent || "").replace(/\s+/g, " ").trim());
    return;
  }
  knoten._html = null;
  setze(knoten, s);
}

// HTML_SICHER_V1: Nachbau eines Knotens aus dem inerten Dokument -- nie das Original einhaengen, nie ein Attribut ausser class/title/style
const HTML_TAGS = new Set(["div", "span", "b", "i", "small", "strong", "em", "br", "p", "ul", "ol", "li", "table", "thead", "tbody", "tr", "td", "th",
  "details", "summary", "sup", "sub"]);
const HTML_STIL = new Set(["grid-template-columns", "grid-column", "grid-row", "background", "background-color", "color", "font-weight", "font-size",
  "width", "min-width", "max-width", "height", "text-align", "padding", "margin", "opacity", "border", "border-color", "display", "gap", "white-space",
  "letter-spacing", "line-height", "border-radius", "flex", "justify-content", "align-items"]);
function htmlNachbau(n, tiefe) {
  if (tiefe > 40) return null;
  if (n.nodeType === 3) return document.createTextNode(n.nodeValue || "");
  if (n.nodeType !== 1) return null;
  const tag = String(n.tagName || "").toLowerCase();
  if (tag === "style" || tag === "script" || tag === "ha-icon") return null;
  const kinder = Array.from(n.childNodes).map((k) => htmlNachbau(k, tiefe + 1)).filter((k) => k);
  if (!HTML_TAGS.has(tag)) { const f = document.createDocumentFragment(); for (const k of kinder) f.appendChild(k); return f; }
  const e = document.createElement(tag);
  const kl = String(n.getAttribute("class") || "").split(/\s+/).filter((x) => /^[A-Za-z][\w-]{0,40}$/.test(x));
  if (kl.length) e.className = kl.join(" ");
  const ti = n.getAttribute("title");
  if (ti) e.title = String(ti).slice(0, 500);
  for (const d of String(n.getAttribute("style") || "").split(";")) {
    const i = d.indexOf(":");
    if (i < 0) continue;
    const p = d.slice(0, i).trim().toLowerCase(), v = d.slice(i + 1).trim();
    if (HTML_STIL.has(p) && /^[#\w\s(),.%\/-]{0,200}$/.test(v) && !/url|expression/i.test(v)) e.style.setProperty(p, v);
  }
  for (const k of kinder) e.appendChild(k);
  return e;
}

// ---- Zeit ----
function spanneMs(s) {
  const m = /^\s*(\d+(?:\.\d+)?)\s*(min|h|d|w)\s*$/.exec(String(s || "24h"));
  if (!m) return 24 * 3600000;
  const f = { min: 60000, h: 3600000, d: 86400000, w: 7 * 86400000 }[m[2]];
  return Number(m[1]) * f;
}
function versatzMs(s) {
  const m = /^\s*([+-])\s*(\d+(?:\.\d+)?)\s*(min|h|d|w)\s*$/.exec(String(s || ""));
  return m ? (m[1] === "-" ? -1 : 1) * spanneMs(m[2] + m[3]) : 0;
}
function zeitraum(def) {
  const span = def.span && typeof def.span === "object" ? def.span : {};
  const lang = spanneMs(def.spanne);
  const jetzt = new Date();
  let ende, start;
  if (span.start) {
    const s = new Date(jetzt);
    if (span.start === "day") s.setHours(0, 0, 0, 0); else if (span.start === "hour") s.setMinutes(0, 0, 0);
    start = +s; ende = start + lang;
  } else {
    const e = new Date(jetzt);
    if (span.end === "day") { e.setHours(24, 0, 0, 0); } else if (span.end === "hour") { e.setMinutes(60, 0, 0); }
    ende = +e; start = ende - lang;
  }
  const v = versatzMs(span.offset);
  return { start: start + v, ende: ende + v, jetzt: +jetzt };
}

// ---- Daten ----
function punkteAusHistorie(liste, attribut) {
  const p = [];
  for (const e of liste || []) {
    if (!e || typeof e !== "object") continue;
    const t = e.lu !== undefined ? e.lu * 1000 : e.lc !== undefined ? e.lc * 1000 : Date.parse(e.last_updated || e.last_changed);
    let v = attribut ? (e.a || e.attributes || {})[attribut] : (e.s !== undefined ? e.s : e.state);
    if (isFinite(t)) p.push([t, v]);
  }
  p.sort((a, b) => a[0] - b[0]);
  return p;
}
function gruppieren(p, g, start, ende) {
  if (!g || typeof g !== "object") return p;
  const dur = spanneMs(g.duration || "5min");
  const func = g.func || "avg";
  const fill = g.fill || "last";
  const out = [];
  let q = 0, letzter = null;
  const off = -new Date(start).getTimezoneOffset() * 60000;   // Koerbe in Ortszeit (ein Tageskorb = Orts-Mitternacht bis Mitternacht)
  const zahl = (v) => v !== null && v !== undefined && isFinite(v);
  for (let t = Math.floor((start + off) / dur) * dur - off; t < ende; t += dur) {
    const vs = [];
    while (q < p.length && p[q][0] < t + dur) { if (p[q][0] >= t && zahl(p[q][1])) vs.push(p[q][1]); else if (p[q][0] < t && zahl(p[q][1])) letzter = p[q][1]; q++; }
    let v = null;
    if (vs.length) {
      if (func === "avg") v = vs.reduce((a, b) => a + b, 0) / vs.length;
      else if (func === "min") v = Math.min.apply(null, vs);
      else if (func === "max") v = Math.max.apply(null, vs);
      else if (func === "sum") v = vs.reduce((a, b) => a + b, 0);
      else if (func === "first") v = vs[0];
      else if (func === "median") { const s = vs.slice().sort((a, b) => a - b); v = s[Math.floor(s.length / 2)]; }
      else if (func === "delta" || func === "diff") v = vs[vs.length - 1] - (func === "diff" && letzter !== null ? letzter : vs[0]);
      else v = vs[vs.length - 1];
      letzter = vs[vs.length - 1];
    } else if (t > Date.now()) v = null;
    else if (fill === "zero") v = 0;
    else if (fill === "last") v = func === "delta" || func === "diff" ? 0 : letzter;
    out.push([t, v]);
  }
  return out;
}

export class DetailAnsicht {
  // fenster: ein Eintrag aus detail.fenster; umg: {hass(), fns, mehrInfo(eid), texte(ids) -> Promise<{id: text}>}
  constructor(fenster, umg) {
    this.f = fenster;
    this.umg = umg;
    this.fehler = 0;
    this.zu = false;       // setzt das Bild beim Schliessen
    this.zeilen = [];      // {aktualisieren()}
    this.wenns = [];
    this.diagramme = [];
    this.texte = [];
    this.knoten = el("div", "dd-detail");
    this.knoten.setAttribute("data-rolle", "detail");
    this.unter = {};
    this._bloecke(this.knoten, fenster.bloecke || []);
    for (const k of Object.keys(fenster.unter || {})) {
      const u = fenster.unter[k];
      const s = el("section", "dd-unter");
      s.setAttribute("data-unter", k);
      s.hidden = true;
      if (u.titel) s.appendChild(el("div", "dd-abschnitt", u.titel));
      this._bloecke(s, u.bloecke || []);
      this.unter[k] = s;
      this.knoten.appendChild(s);
    }
  }
  _hass() { return this.umg.hass() || { states: {} }; }
  _rufe(fn, args) {
    const f = fn && this.umg.fns && this.umg.fns[fn.fn];
    if (typeof f !== "function") return { ok: false };
    try { return { ok: true, v: f.apply(null, args) }; } catch (e) { this.fehler++; this.knoten.setAttribute("data-fehler", String(this.fehler)); return { ok: false, fehler: true }; }
  }
  _bc(fn, entityId, vars) {   // button-card-Vorlage: (states, entity, user, hass, variables, html, helpers)
    const h = this._hass();
    const st = h.states || {};
    return this._rufe(fn, [st, entityId ? st[entityId] : undefined, h.user, h, vars || {}, null, {}]);
  }
  _bloecke(ziel, bloecke) {
    for (const b of bloecke) {
      if (!b || typeof b !== "object") continue;
      if (b.art === "werte") this._werte(ziel, b);
      else if (b.art === "abschnitt") ziel.appendChild(el("div", "dd-abschnitt", b.text || ""));
      else if (b.art === "text") this._text(ziel, b);
      else if (b.art === "klappe") {   // FENSTER_KLAR_V1: selten Gebrauchtes, zugeklappt
        const k = el("details", "dd-klappe");
        k.appendChild(el("summary", null, b.titel || ""));
        this._bloecke(k, b.bloecke || []);
        ziel.appendChild(k);
      }
      else if (b.art === "wenn") {
        const k = el("div", "dd-wenn");
        this._bloecke(k, b.bloecke || []);
        this.wenns.push({ k: k, b: b.bedingungen || [] });
        ziel.appendChild(k);
      } else if (b.art === "diagramm" || b.art === "verlauf" || b.art === "statistik") {
        const k = el("div", "dd-diagramm");
        k.setAttribute("data-rolle", "diagramm");
        const titel = b.titel || null;
        if (titel) k.appendChild(el("div", "dd-dtitel", titel));
        const flaeche = el("div", "dd-dflaeche");
        flaeche.appendChild(el("div", "dd-satz", "Verlauf l\u00e4dt \u2026"));
        k.appendChild(flaeche);
        ziel.appendChild(k);
        this.diagramme.push({ b: b, k: flaeche });
      }
    }
  }
  _werte(ziel, b) {
    const box = el("div", b.liste ? "dd-liste" : "dd-werte");
    for (const z of b.zeilen || []) {
      if (z.abschnitt !== undefined) { box.appendChild(el("div", "dd-abschnitt", z.abschnitt)); continue; }
      if (z.wenn) {
        const k = el("div", "dd-wenn");
        if (z.zeile && z.zeile.zeitfenster) this._zeitfenster(k, z.zeile.zeitfenster); else this._zeile(k, z.zeile, b.liste);   // FENSTER_KLAR_V1: vorher stand dort nur ein Strich
        this.wenns.push({ k: k, b: z.wenn });
        box.appendChild(k);
        continue;
      }
      if (z.zeitfenster) { this._zeitfenster(box, z.zeitfenster); continue; }
      this._zeile(box, z, b.liste);
    }
    ziel.appendChild(box);
  }
  _zeitfenster(box, zf) {
    const w = zf.titel ? ["ab", "bis"] : zf.art === "geraet" ? ["fr\u00fchestens ab", "fertig bis"] : ["von", "bis"];
    for (const [eid, wort] of [[zf.a, w[0]], [zf.b, w[1]]]) {
      if (!eid) continue;
      this._zeile(box, { entity: eid, name: (zf.titel ? zf.titel + " " : "") + wort, zustand: true, vorbei: zf.art === "urlaub" || zf.art === "holz" ? zf : null, tippen: { art: "mehr", entity: eid } }, true);
    }
  }
  _zeile(box, z, liste) {
    if (!z) return;
    const k = el("button", liste ? "dd-lz" : "dd-kachel");
    k.setAttribute("type", "button");
    if (z.entity) k.setAttribute("data-entity", z.entity);
    const n = el("span", "dd-kn"), w = el("span", "dd-kw"), l = el("span", "dd-kl");
    k.appendChild(n);
    k.appendChild(w);
    k.appendChild(l);
    const felder = {};
    for (const f of Object.keys(z.felder || {})) {
      const v = z.felder[f];
      const fk = el("div", "dd-feld");
      fk.setAttribute("data-feld", f);
      if (v && v.bloecke) this._bloecke(fk, v.bloecke);
      else felder[f] = { k: fk, v: v };
      k.appendChild(fk);
    }
    const tip = z.tippen || { art: z.entity ? "mehr" : "keine", entity: z.entity };
    if (tip.art === "keine") k.classList.add("still");
    k.addEventListener("click", (ev) => {
      ev.stopPropagation();
      const ziel = typeof tip.entity === "string" && tip.entity ? tip.entity : (typeof z.entity === "string" ? z.entity : null);
      if (tip.art === "mehr" && ziel) this.umg.mehrInfo(ziel);
      else if (tip.art === "fenster" && this.unter[tip.ziel]) { const s = this.unter[tip.ziel]; s.hidden = !s.hidden; if (!s.hidden) s.scrollIntoView({ block: "nearest" }); }
    });
    box.appendChild(k);
    const zeile = {
      aktualisieren: () => {
        const h = this._hass();
        const o = z.entity ? (h.states || {})[z.entity] : null;
        const vars = {};
        for (const vk of Object.keys(z.variablen || {})) {
          const vv = z.variablen[vk];
          if (vv && typeof vv === "object" && vv.fn) { const r = this._bc(vv, z.entity, {}); vars[vk] = r.ok ? r.v : undefined; } else vars[vk] = vv;
        }
        const wert = (x, sonst) => {
          if (x && typeof x === "object" && x.fn) { const r = this._bc(x, z.entity, vars); return r.ok ? r.v : (r.fehler ? "\u2013" : sonst); }
          return x === undefined ? sonst : x;
        };
        const name = wert(z.name, o && o.attributes ? (o.attributes.friendly_name || z.entity) : (z.entity || ""));
        setze(n, (z.vor || "") + (name === null || name === undefined ? "" : String(name)));
        if (z.zustand || liste || z.attribut) {
          const roh = klarText(z, o, h.states || {}) || (z.attribut ? zustandText(o, z.attribut) + (z.nach || "") : zustandText(o));
          ausgabeSetzen(w, z.text !== undefined && z.text !== null ? wert(z.text, roh) : roh);
          if (!liste) { const ganz = w._svg || w._html ? "" : w.textContent; if (w.title !== ganz) w.title = ganz; }   // MASS_V1: abgeschnitten -> ganz im title
        }
        if (z.label !== undefined) ausgabeSetzen(l, wert(z.label, ""));
        for (const f of Object.keys(felder)) ausgabeSetzen(felder[f].k, wert(felder[f].v, ""));
        const teile = { state: w, name: n, label: l, card: k };
        const anwenden = (stil) => {
          for (const t of Object.keys(stil || {})) {
            const ziel = teile[t];
            if (!ziel) continue;
            for (const p of Object.keys(stil[t])) {
              if (STIL_ERLAUBT.indexOf(p) < 0) continue;
              const v = wert(stil[t][p], "");
              const s = v === null || v === undefined ? "" : String(v);
              let gut = /^[#a-zA-Z0-9(),.%\s-]{0,80}$/.test(s) ? stilWert(p, s.trim()) : null;
              if (p === "color" && gut && !(stil.card && (stil.card.background || stil.card["background-color"]))) gut = tinte(gut);   // FENSTER_THEMA_V1
              const q = p === "height" ? "min-height" : p;   // MASS_V1: Hoehe nie als Deckel
              if (gut !== null) ziel.style.setProperty(q, gut); else ziel.style.removeProperty(q);
            }
          }
        };
        if (z.stil) anwenden(z.stil);
        if (z.zustand_stil) {   // button-card 'state': erster passender Eintrag; vorher gesetzte Eigenschaften zuerst zuruecknehmen
          for (const [t, p] of zeile.zgesetzt || []) if (teile[t]) teile[t].style.removeProperty(p);
          if (z.stil) anwenden(z.stil);
          zeile.zgesetzt = [];
          const s = o ? String(o.state) : "";
          const treffer = z.zustand_stil.find((e) => {
            const v = e.wert && typeof e.wert === "object" && e.wert.fn ? wert(e.wert, null) : e.wert;
            const op = e.op || "==";
            if (op === "default") return true;
            if (v === undefined || v === null) return false;
            if (op === "==") return String(v) === s;
            if (op === "!=") return String(v) !== s;
            const a = Number(s), b = Number(v);
            if (op === "<") return a < b; if (op === "<=") return a <= b; if (op === ">") return a > b; if (op === ">=") return a >= b;
            if (op === "regex") { try { return new RegExp(String(v)).test(s); } catch (x) { return false; } }
            return false;
          });
          if (treffer) {
            anwenden(treffer.stil);
            for (const t of Object.keys(treffer.stil || {})) if (teile[t]) for (const p of Object.keys(treffer.stil[t])) zeile.zgesetzt.push([t, p === "height" ? "min-height" : p]);
            if (treffer.name !== undefined && treffer.name !== null) setze(n, wert(treffer.name, ""));
          }
        }
      },
    };
    this.zeilen.push(zeile);
  }
  _text(ziel, b) {
    const k = el("div", "dd-text");
    if (b.titel) k.appendChild(el("div", "dd-abschnitt", b.titel));
    const inhalt = el("div", b.form === "zeilen" ? "dd-tinhalt dd-tzeilen" : "dd-tinhalt");
    k.appendChild(inhalt);
    ziel.appendChild(k);
    if (b.jinja && b.id) { inhalt.appendChild(el("div", "dd-satz", "\u2026")); this.texte.push({ id: b.id, k: inhalt }); }
    else textSetzen(inhalt, b.vorlage || "");
  }
  wennPruefen() {
    const st = this._hass().states || {};
    for (const w of this.wenns) {
      let an = true;
      for (const c of w.b) {
        if (!c || typeof c !== "object") continue;
        if (c.condition === "screen" && c.media_query) { an = an && window.matchMedia(c.media_query).matches; continue; }
        const o = st[c.entity];
        const s = o ? String(o.state) : "unavailable";
        if (c.state !== undefined) an = an && (Array.isArray(c.state) ? c.state.map(String).indexOf(s) >= 0 : String(c.state) === s);
        if (c.state_not !== undefined) an = an && (Array.isArray(c.state_not) ? c.state_not.map(String).indexOf(s) < 0 : String(c.state_not) !== s);
        if (c.above !== undefined) an = an && Number(s) > Number(c.above);
        if (c.below !== undefined) an = an && Number(s) < Number(c.below);
      }
      if (w.k.hidden === an) w.k.hidden = !an;
    }
  }
  aktualisieren() {
    this.wennPruefen();
    for (const z of this.zeilen) z.aktualisieren();
  }
  async texteLaden() {
    if (!this.texte.length || typeof this.umg.texte !== "function") return;
    try {
      const r = await this.umg.texte();
      for (const t of this.texte) {
        const v = r && Object.prototype.hasOwnProperty.call(r, t.id) ? r[t.id] : null;
        if (v === null) setze(t.k, "Text nicht lesbar."); else textSetzen(t.k, v);
      }
    } catch (e) {
      for (const t of this.texte) setze(t.k, "Text nicht lesbar (" + fehlerText(e) + ").");
    }
  }
  async diagrammeLaden() {
    for (const d of this.diagramme) {
      if (this.zu) return;   // Fenster geschlossen: keine weiteren Abfragen
      try { await this._diagramm(d); } catch (e) { d.k.replaceChildren(el("div", "dd-satz", "Verlauf nicht lesbar (" + fehlerText(e) + ").")); }
    }
  }
  async _diagramm(d) {
    const b = d.b, h = this._hass();
    if (typeof h.callWS !== "function") { d.k.replaceChildren(el("div", "dd-satz", "Verlauf nicht lesbar (keine Verbindung).")); return; }
    let reihen = [], zr, achsen = [];
    if (b.art === "diagramm") {
      zr = zeitraum(b);
      achsen = Array.isArray(b.achsen) ? b.achsen : [];
      reihen = await this._reihenApex(b, zr, h);
    } else if (b.art === "verlauf") {
      zr = { start: Date.now() - (Number(b.stunden) || 24) * 3600000, ende: Date.now(), jetzt: Date.now() };
      reihen = await this._reihenHistorie(b.entities || [], zr, h);
    } else {
      zr = { start: Date.now() - (Number(b.tage) || 30) * 86400000, ende: Date.now(), jetzt: Date.now() };
      reihen = await this._reihenStatistik(b, zr, h);
    }
    const mit = reihen.filter((r) => r.punkte.some((p) => p[1] !== null && isFinite(p[1])) || (r.leiste && r.leiste.length));
    if (!mit.length) { d.k.replaceChildren(el("div", "dd-satz", "F\u00fcr diesen Zeitraum ist kein Verlauf gespeichert.")); return; }
    const breite = Math.max(320, Math.round(d.k.getBoundingClientRect().width) || 600);
    d.k.replaceChildren(zeichne(mit, zr, achsen, breite, b));
  }
  async _reihenApex(b, zr, h) {
    const st = h.states || {};
    const alle = b.alle || {};
    const roh = [], mitAttr = [], stat = [];
    const reihen = (b.reihen || []).map((s0, i) => {
      const s = Object.assign({}, alle, s0);
      return { s: s, i: i, name: s.name || s.entity || "", farbe: tinte(s.color) || FARBEN[i % FARBEN.length], typ: s.type || "line",
        kurve: s.curve || "smooth", achse: s.yaxis_id || null, breite: Number(s.stroke_width) || 2, deckkraft: s.opacity,
        sichtbar: !(s.show && s.show.in_chart === false), einheit: s.unit || "", punkte: [] };
    });
    for (const r of reihen) {
      if (r.s.erzeuger) continue;
      if (r.s.statistics) stat.push(r);
      else if (r.s.attribute) mitAttr.push(r);
      else roh.push(r);
    }
    const start = new Date(zr.start).toISOString(), ende = new Date(Math.min(zr.ende, zr.jetzt)).toISOString();
    const hist = async (liste, attr) => {
      const ids = Array.from(new Set(liste.map((r) => r.s.entity).filter(Boolean)));
      if (!ids.length) return {};
      return await h.callWS({ type: "history/history_during_period", start_time: start, end_time: ende, entity_ids: ids,
        minimal_response: !attr, no_attributes: !attr, significant_changes_only: false }) || {};
    };
    const hr = await hist(roh, false), ha = await hist(mitAttr, true);
    for (const r of roh.concat(mitAttr)) {
      const quelle = (r.s.attribute ? ha : hr)[r.s.entity];
      let p = punkteAusHistorie(quelle, r.s.attribute);
      p = p.map((x) => [x[0], this._umrechnen(r.s, x[1], st)]);
      p = gruppieren(p, r.s.group_by, zr.start, Math.min(zr.ende, zr.jetzt + 1));
      if (r.s.extend_to !== false && p.length) { const l = p[p.length - 1]; if (l[1] !== null && l[0] < zr.jetzt) p.push([zr.jetzt, l[1]]); }
      r.punkte = p;
    }
    for (const r of stat) {
      const sd = r.s.statistics || {};
      const per = sd.period || "hour";
      const typ = sd.type || "mean";
      const res = await h.callWS({ type: "recorder/statistics_during_period", start_time: start, end_time: ende, statistic_ids: [r.s.entity],
        period: per, types: [typ], units: {} }) || {};
      r.punkte = (res[r.s.entity] || []).map((e) => [typeof e.start === "number" ? e.start : Date.parse(e.start), this._umrechnen(r.s, e[typ], st)]);
      r.saeule = r.typ === "column";
    }
    for (const r of reihen) {
      if (!r.s.erzeuger) continue;
      const o = st[r.s.entity];
      const f = this.umg.fns && this.umg.fns[r.s.erzeuger.fn];
      let p = [];
      if (typeof f === "function" && o) {
        try { p = await f(o, new Date(zr.start), new Date(zr.ende), h, null); } catch (e) { this.fehler++; this.knoten.setAttribute("data-fehler", String(this.fehler)); p = []; }
      }
      r.punkte = (Array.isArray(p) ? p : []).map((x) => Array.isArray(x) ? [Number(new Date(x[0])), x[1] === null ? null : Number(x[1])]
        : x && typeof x === "object" ? [Number(new Date(x.x)), x.y === null ? null : Number(x.y)] : null).filter((x) => x && isFinite(x[0]));
      r.erzeugt = true;
    }
    return reihen.filter((r) => r.sichtbar);
  }
  _umrechnen(s, x, st) {
    if (s.umrechnung) {
      const f = this.umg.fns && this.umg.fns[s.umrechnung.fn];
      if (typeof f === "function") {
        try { const v = f(x, this._hass(), st[s.entity]); return v === null || v === undefined ? null : Number(v); } catch (e) { this.fehler++; return null; }
      }
    }
    const n = x === null || x === undefined || x === "" ? NaN : Number(x);
    return isFinite(n) ? n : null;
  }
  async _reihenHistorie(ents, zr, h) {
    const ids = ents.map((e) => e.entity).filter(Boolean);
    if (!ids.length) return [];
    const res = await h.callWS({ type: "history/history_during_period", start_time: new Date(zr.start).toISOString(),
      end_time: new Date(zr.ende).toISOString(), entity_ids: ids, minimal_response: true, no_attributes: true, significant_changes_only: false }) || {};
    return ents.map((e, i) => {
      const p = punkteAusHistorie(res[e.entity]);
      const zahl = p.length && p.every((x) => x[1] === null || x[1] === "unavailable" || x[1] === "unknown" || isFinite(Number(x[1])));
      const o = (h.states || {})[e.entity];
      const r = { name: e.name || (o && o.attributes && o.attributes.friendly_name) || e.entity, farbe: FARBEN[i % FARBEN.length], typ: "line",
        kurve: "stepline", breite: 2, einheit: (o && o.attributes && o.attributes.unit_of_measurement) || "", achse: null, punkte: [] };
      if (zahl) { r.punkte = p.map((x) => [x[0], isFinite(Number(x[1])) && x[1] !== null && x[1] !== "" ? Number(x[1]) : null]); if (r.punkte.length) r.punkte.push([zr.jetzt, r.punkte[r.punkte.length - 1][1]]); }
      else r.leiste = p.map((x, j) => [x[0], j + 1 < p.length ? p[j + 1][0] : zr.ende, x[1]]);
      return r;
    });
  }
  async _reihenStatistik(b, zr, h) {
    const ids = (b.entities || []).map((e) => e.entity).filter(Boolean);
    if (!ids.length) return [];
    const per = b.periode || "hour";
    const typen = b.typen && b.typen.length ? b.typen : ["mean"];
    const res = await h.callWS({ type: "recorder/statistics_during_period", start_time: new Date(zr.start).toISOString(),
      end_time: new Date(zr.ende).toISOString(), statistic_ids: ids, period: per, types: typen, units: {} }) || {};
    const out = [];
    (b.entities || []).forEach((e, i) => {
      const o = (h.states || {})[e.entity];
      for (const t of typen) {
        out.push({ name: (e.name || (o && o.attributes && o.attributes.friendly_name) || e.entity) + (typen.length > 1 ? " (" + t + ")" : ""),
          farbe: FARBEN[(i * typen.length + typen.indexOf(t)) % FARBEN.length], typ: b.form === "bar" ? "column" : "line", kurve: "straight", breite: 2,
          einheit: (o && o.attributes && o.attributes.unit_of_measurement) || "", achse: null, saeule: b.form === "bar",
          punkte: (res[e.entity] || []).map((x) => [typeof x.start === "number" ? x.start : Date.parse(x.start), x[t] === null || x[t] === undefined ? null : Number(x[t])]) });
      }
    });
    return out;
  }
}

// Markdown-arm: Zeilen, Ueberschriften (#), Fett (**), Spiegelstriche, Tabellen (|) -- alles als Text
function textSetzen(k, roh) {
  const zeilen = String(roh).replace(/<br\s*\/?>/gi, "\n").replace(/<[^>]+>/g, "").split("\n");
  const out = [];
  let tab = null;
  for (const z0 of zeilen) {
    const z = z0.replace(/\s+$/, "");
    if (/^\s*\|/.test(z)) {
      if (/^\s*\|[\s:|-]+\|\s*$/.test(z)) continue;   // Trennzeile
      if (!tab) { tab = el("div", "dd-tab"); out.push(tab); }
      const r = el("div", "dd-tr");
      for (const zelle of z.trim().replace(/^\||\|$/g, "").split("|")) r.appendChild(fett(punkt(el("span", "dd-td"), zelle.trim()), zelle.trim().replace(PUNKT, "")));
      tab.appendChild(r);
      continue;
    }
    tab = null;
    if (!z.trim()) { out.push(el("div", "dd-leer")); continue; }
    const m = /^(#{1,4})\s+(.*)$/.exec(z);
    if (m) { out.push(fett(punkt(el("div", "dd-th"), m[2]), m[2].replace(PUNKT, ""))); continue; }
    const kl = /^\s*([*_])(?![*_\s])(.*[^*_\s])\1$/.exec(z);   // FENSTER_THEMA_V1: eine ganze Zeile in *...* oder _..._ ist ein Nebensatz, keine Sternchen
    if (kl && kl[2].indexOf(kl[1]) < 0) { out.push(fett(el("div", "dd-satz"), kl[2])); continue; }
    const s = /^\s*[-*]\s+(.*)$/.exec(z);
    out.push(s ? fett(el("div", "dd-tp"), "\u2022 " + s[1]) : fett(punkt(el("div", "dd-tz"), z), z.replace(PUNKT, "")));
  }
  k.replaceChildren.apply(k, out);
}
// FENSTER_KLAR_V1: ein Farbpunkt am Anfang einer Ueberschrift oder Zelle wird der Punkt der Seite, nicht das Emoji des Geraets
const PUNKT = /^(\ud83d\udfe2|\ud83d\udfe1|\ud83d\udd34)\s*/;
function punkt(k, t) {
  const m = PUNKT.exec(t);
  if (m) { const p = el("i", "dd-punkt " + (m[1] === "\ud83d\udfe2" ? "gut" : m[1] === "\ud83d\udd34" ? "rot" : "gelb")); p.setAttribute("role", "img"); p.setAttribute("aria-label", m[1] === "\ud83d\udfe2" ? "in Ordnung" : m[1] === "\ud83d\udd34" ? "St\u00f6rung" : "Hinweis"); k.appendChild(p); k.classList.add("mit-punkt"); }
  return k;
}
function fett(k, t) {
  const teile = String(t).replace(/&nbsp;/g, "\u00a0").replace(/&amp;/g, "&").split("**");
  teile.forEach((x, i) => { if (!x) return; if (i % 2) k.appendChild(el("b", null, x)); else k.appendChild(document.createTextNode(x)); });
  return k;
}

// ---- Zeichnen ----
// MASS_V1: runde Schritte fuer die Achsen (1, 2, 2,5, 5 je Zehnerpotenz), etwa n Teile
function schritt(spanne, n) {
  if (!(spanne > 0)) return 1;
  const roh = spanne / n, p = Math.pow(10, Math.floor(Math.log10(roh)));
  for (const f of [1, 2, 2.5, 5, 10]) if (f * p >= roh - 1e-12) return f * p;
  return 10 * p;
}
// feste Enden (Grenzen gesetzt): die Teilung, die die Spanne in die rundesten Stuecke schneidet (4..6 Teile, sonst 4)
function teilung(spanne) {
  for (const n of [6, 5, 4]) { const st = spanne / n, p = Math.pow(10, Math.floor(Math.log10(st))); if (Math.abs(st / p * 4 - Math.round(st / p * 4)) < 1e-6) return n; }
  return 4;
}
function zeichne(reihen, zr, achsenDef, W, b) {
  const kasten = el("div", "dd-dkasten");
  const leisten = reihen.filter((r) => r.leiste);
  const linien = reihen.filter((r) => !r.leiste);
  const H = linien.length ? H_DIAGRAMM : 0, LH = 22;
  const HG = H + leisten.length * LH + 20;
  const svg = svgEl("svg", { viewBox: "0 0 " + W + " " + HG, role: "img", "class": "dd-svg" });
  // Achsen: je Kennung eine; ohne Kennung die erste
  const ids = [];
  for (const r of linien) { const a = r.achse || (achsenDef[0] && achsenDef[0].id) || "_"; r._a = a; if (ids.indexOf(a) < 0) ids.push(a); }
  const ach = {};
  ids.forEach((a, i) => {
    const d = achsenDef.find((x) => x.id === a) || (a === "_" ? achsenDef[0] : null) || {};
    let lo = Infinity, hi = -Infinity;
    for (const r of linien) if (r._a === a) for (const p of r.punkte) if (p[1] !== null && isFinite(p[1])) { if (p[1] < lo) lo = p[1]; if (p[1] > hi) hi = p[1]; }
    const fest = (x, w) => (typeof x === "number" ? x : typeof x === "string" && /^~?-?\d/.test(x) ? (x[0] === "~" ? null : Number(x)) : null);
    const weich = (x) => (typeof x === "string" && x[0] === "~" ? Number(x.slice(1)) : null);
    const mi = fest(d.min), ma = fest(d.max), wmi = weich(d.min), wma = weich(d.max);
    if (wmi !== null && isFinite(wmi)) lo = Math.min(lo, wmi);
    if (wma !== null && isFinite(wma)) hi = Math.max(hi, wma);
    if (mi !== null) lo = mi;
    if (ma !== null) hi = ma;
    if (!isFinite(lo) || !isFinite(hi)) { lo = 0; hi = 1; }
    if (linien.some((r) => r._a === a && (r.typ === "column" || r.typ === "area")) && lo > 0 && mi === null) lo = 0;
    if (linien.some((r) => r._a === a && (r.typ === "column" || r.typ === "area")) && hi < 0 && ma === null) hi = 0;   // MASS_V1: Saeulen haengen an der Null
    if (hi - lo < Math.max(1e-9, Math.abs(lo) * 1e-9)) hi = lo + 1;   // auch bei grossen Zahlen mit Rechenrauschen (Zweitpruefer e2512a)
    // MASS_V1: wie apexcharts -- eine weiche Grenze (~N) gilt genau (kein Rand dazu); ohne jede Grenze eine runde Skala mit runden
    // Enden (vorher +6 % Rand auch bei weichen Grenzen: Akku -7.630 .. 4.130 statt -7.000 .. 3.500); Teilung je in runde Schritte.
    const frei = (x) => x === undefined || x === null || x === "auto";
    let ticks;
    if (frei(d.min) && frei(d.max)) {
      // nie feiner als die angezeigten Stellen (sonst doppelte Marken, Zweitpruefer e2512a)
      const stl = d.decimals !== undefined ? Number(d.decimals) : Math.max(Math.abs(lo), Math.abs(hi)) >= 100 ? 0 : Math.max(Math.abs(lo), Math.abs(hi)) >= 10 ? 1 : 2;
      const st = Math.max(schritt(hi - lo, 5), isFinite(stl) && stl >= 0 && stl <= 6 ? Math.pow(10, -stl) : 0);
      lo = Math.floor(lo / st + 1e-9) * st; hi = Math.ceil(hi / st - 1e-9) * st;
      if (!(hi - lo >= st / 2)) hi = lo + st;
      const n = Math.min(50, Math.max(1, Math.round((hi - lo) / st)));   // gezaehlt, nie aufaddiert (Endlosschleife bei v + st === v)
      ticks = []; for (let j = 0; j <= n; j++) ticks.push(lo + j * st);
    } else {
      const n = teilung(hi - lo);
      ticks = []; for (let j = 0; j <= n; j++) ticks.push(lo + (hi - lo) * j / n);
    }
    // MASS_V1: eine Achse mit show:false zeichnet keine Marken (apexcharts); rechts steht nur, was opposite sagt (ohne Angabe die zweite)
    const def = achsenDef.find((x) => x.id === a) || (a === "_" ? achsenDef[0] : null);
    const gegen = achsenDef.some((x) => x && x.opposite);   // keine sagt opposite: die zweite rechts wie bisher (Zweitpruefer e2512a)
    ach[a] = { lo: lo, hi: hi, ticks: ticks, rechts: def && gegen ? !!def.opposite : i === 1, zeigen: !(def && def.show === false), stellen: d.decimals };
  });
  const sicht = ids.filter((a) => ach[a].zeigen);
  const L = leisten.length ? 120 : 46, R = sicht.some((a) => ach[a].rechts) ? 46 : 10, O = 10, U = 20;
  const xf = (t) => L + ((t - zr.start) / (zr.ende - zr.start)) * (W - L - R);
  const yf = (a, v) => O + (1 - (v - ach[a].lo) / (ach[a].hi - ach[a].lo)) * (H - O - U);
  if (H) {
    for (const a of sicht) {
      const A = ach[a];
      let vorher = null;
      for (const v of A.ticks) {
        if (a === sicht[0]) svg.appendChild(svgEl("line", { "class": "dd-ax", x1: L, x2: W - R, y1: yf(a, v).toFixed(1), y2: yf(a, v).toFixed(1) }));
        const t = svgEl("text", { x: A.rechts ? W - R + 4 : L - 4, y: (yf(a, v) + 4).toFixed(1), "text-anchor": A.rechts ? "start" : "end" });
        const txt = zahlText(v, A.stellen).replace(/^-(0(,0*)?)$/, "$1");   // kein "-0"
        if (txt === vorher) continue;   // gleiche Marke zweimal: nur einmal
        vorher = txt;
        t.textContent = txt;
        svg.appendChild(t);
      }
    }
    // Zeitmarken
    const lang = zr.ende - zr.start;
    const schritt = lang <= 30 * 3600000 ? 6 * 3600000 : lang <= 4 * 86400000 ? 12 * 3600000 : lang <= 16 * 86400000 ? 2 * 86400000 : 14 * 86400000;
    const d0 = new Date(zr.start); d0.setHours(0, 0, 0, 0);   // Marken ab Orts-Mitternacht (0/6/12/18 bzw. Tage)
    for (let t = +d0; t <= zr.ende; t += schritt) {
      if (t < zr.start) continue;
      const d = new Date(t);
      const tx = svgEl("text", { x: xf(t).toFixed(1), y: H - 5, "text-anchor": "middle" });
      tx.textContent = schritt < 86400000 && d.getHours() !== 0 ? String(d.getHours()).padStart(2, "0") : d.getDate() + "." + (d.getMonth() + 1) + ".";
      svg.appendChild(tx);
    }
    if (zr.jetzt > zr.start && zr.jetzt < zr.ende) svg.appendChild(svgEl("line", { "class": "dd-jetzt", x1: xf(zr.jetzt).toFixed(1), x2: xf(zr.jetzt).toFixed(1), y1: O, y2: H - U }));
    const saeulen = linien.filter((r) => r.typ === "column");
    linien.forEach((r) => {
      const a = r._a;
      const pts = r.punkte.filter((p) => p[0] >= zr.start - 1 && p[0] <= zr.ende + 1);
      if (r.typ === "column") {
        const j = saeulen.indexOf(r), n = saeulen.length;
        const abst = pts.length > 1 ? Math.max(2, (xf(pts[1][0]) - xf(pts[0][0]))) : 8;
        const bw = Math.max(1, (abst * 0.8) / n);
        const y0 = yf(a, Math.max(ach[a].lo, Math.min(ach[a].hi, 0)));
        for (const p of pts) {
          if (p[1] === null || !isFinite(p[1])) continue;
          const x = xf(p[0]) - (abst * 0.4) + j * bw, y = yf(a, p[1]);
          svg.appendChild(svgEl("rect", { x: x.toFixed(1), y: Math.min(y, y0).toFixed(1), width: bw.toFixed(1), height: Math.abs(y0 - y).toFixed(1), fill: r.farbe }));
        }
        return;
      }
      let dstr = "", offen = false, erster = null, letzter = null;
      for (let i = 0; i < pts.length; i++) {
        const p = pts[i];
        if (p[1] === null || !isFinite(p[1])) { offen = false; continue; }
        const x = xf(p[0]).toFixed(1), y = yf(a, p[1]).toFixed(1);
        if (!offen) { dstr += "M" + x + " " + y; offen = true; if (!erster) erster = x; }
        else if (r.kurve === "stepline") dstr += "H" + x + "V" + y;
        else dstr += "L" + x + " " + y;
        letzter = x;
      }
      if (!dstr) return;
      if (r.typ === "area" && erster !== null) {
        const y0 = yf(a, Math.max(ach[a].lo, Math.min(ach[a].hi, 0))).toFixed(1);
        svg.appendChild(svgEl("path", { d: dstr + "L" + letzter + " " + y0 + "L" + erster + " " + y0 + "Z", fill: r.farbe,
          "fill-opacity": r.deckkraft !== undefined ? String(r.deckkraft) : "0.25", stroke: "none" }));
      }
      svg.appendChild(svgEl("path", { d: dstr, fill: "none", stroke: r.farbe, "stroke-width": String(r.breite), "stroke-linejoin": "round" }));
    });
  }
  // Zeitleisten (Zustaende als Text)
  leisten.forEach((r, i) => {
    const y = H + i * LH + 4;
    const tn = svgEl("text", { x: L - 4, y: y + 14, "text-anchor": "end" });
    tn.textContent = r.name.length > 20 ? r.name.slice(0, 19) + "\u2026" : r.name;
    svg.appendChild(tn);
    const farben = {};
    let fi = 0;
    for (const s of r.leiste) {
      const x1 = Math.max(xf(zr.start), xf(s[0])), x2 = Math.min(xf(zr.ende), xf(s[1]));
      if (x2 <= x1) continue;
      const wort = String(s[2]);
      if (!farben[wort]) farben[wort] = wort === "off" ? "#dee2e6" : wort === "on" ? "#2f9e44" : FARBEN[fi++ % FARBEN.length];
      svg.appendChild(svgEl("rect", { x: x1.toFixed(1), y: y, width: (x2 - x1).toFixed(1), height: LH - 4, fill: farben[wort] }));
      if (x2 - x1 > 40) { const t = svgEl("text", { x: (x1 + 3).toFixed(1), y: y + 13, "class": "dd-lw" }); t.textContent = (BIN_WORT[wort] || wort).slice(0, Math.floor((x2 - x1) / 6)); svg.appendChild(t); }
    }
  });
  kasten.appendChild(svg);
  const leg = el("div", "dd-leg");
  for (const r of linien) {
    const s = el("span", "dd-li");
    const p = el("i", "dd-lp");
    p.style.background = r.farbe;
    s.appendChild(p);
    let t = r.name;
    const last = r.punkte.slice().reverse().find((x) => x[1] !== null && isFinite(x[1]) && x[0] <= zr.jetzt + 1);
    if (last && !(r.s && r.s.show && r.s.show.legend_value === false)) t += ": " + zahlText(last[1]) + (r.einheit ? (r.einheit[0] === " " ? r.einheit : " " + r.einheit) : "");
    s.appendChild(document.createTextNode(t));
    leg.appendChild(s);
  }
  if (linien.length) kasten.appendChild(leg);
  return kasten;
}

export const STIL = `
.dd-detail{display:flex;flex-direction:column;gap:8px}
.dd-werte{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:6px}
.dd-liste{display:flex;flex-direction:column}
.dd-kachel{all:unset;box-sizing:border-box;cursor:pointer;display:flex;flex-direction:column;justify-content:center;gap:2px;padding:8px 10px;
  border-radius:10px;border:1px solid var(--divider-color,#e0e0e0);background:var(--card-background-color,#fff);min-height:52px;min-width:0}
.dd-kachel>.dd-kn,.dd-kachel>.dd-kw,.dd-kachel>.dd-kl{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.dd-kachel.still,.dd-lz.still{cursor:default}
.dd-kn{font-size:12px;color:var(--secondary-text-color,#6b7280)}
.dd-kw{font-size:15px;font-weight:400;color:var(--primary-text-color,#111)}
.dd-kl{font-size:12px;color:var(--secondary-text-color,#6b7280)}
.dd-kl:empty{display:none}
.dd-lz{all:unset;box-sizing:border-box;cursor:pointer;display:grid;grid-template-columns:1fr auto;gap:2px 10px;padding:5px 2px;
  border-bottom:1px solid var(--divider-color,#eee);font-size:14px}
.dd-lz .dd-kn{font-size:14px;color:var(--primary-text-color,#111)}
.dd-lz .dd-kw{font-size:14px;font-weight:500;text-align:right}
.dd-lz .dd-kl{grid-column:1/3}
.dd-feld{font-size:13px;white-space:pre-line}
.dd-feld:empty{display:none}
.dd-grafik{width:100%;height:auto;display:block;margin:0 auto;background:#fff;border-radius:8px}   /* FENSTER_THEMA_V1: die Grafiken sind fuer hellen Grund gezeichnet */
.dd-html{display:block;min-width:0}
.dd-abschnitt{font-size:13px;font-weight:600;color:var(--secondary-text-color,#6b7280);margin-top:6px}
.dd-diagramm{border:1px solid var(--divider-color,#e0e0e0);border-radius:10px;padding:8px}
.dd-dtitel{font-size:14px;font-weight:600;margin-bottom:4px}
.dd-svg{width:100%;height:auto;display:block;font:11px sans-serif;fill:var(--secondary-text-color,#6b7280)}
.dd-ax{stroke:var(--divider-color,#e5e7eb);stroke-width:1}
.dd-jetzt{stroke:#adb5bd;stroke-dasharray:4 3}
.dd-lw{fill:#fff;font-size:10px}
.dd-leg{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:12px;margin-top:4px}
.dd-lp{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px;vertical-align:middle}
.dd-text{font-size:14px}
.dd-th{font-weight:700;margin-top:4px}
.dd-th.mit-punkt{font-size:18px;margin:4px 0 2px}
.dd-punkt{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:9px;vertical-align:middle;background:#e8820c}
.dd-punkt.gut{background:var(--success-color,#2f9e44)}
.dd-punkt.rot{background:var(--error-color,#e03131)}
.dd-tinhalt{overflow-wrap:anywhere}
.dd-tzeilen .dd-tab{display:flex;flex-direction:column}
.dd-tzeilen .dd-tr{display:flex;justify-content:space-between;gap:10px;padding:5px 2px;border-bottom:1px solid var(--divider-color,#eee);font-size:14px}
.dd-tzeilen .dd-td{border:0;padding:0}
.dd-tzeilen .dd-td:last-child{font-weight:500;text-align:right}
.dd-liste>.dd-wenn:not([hidden]){display:flex;flex-direction:column;padding-left:14px}
.dd-klappe{margin-top:10px;border-top:1px solid var(--divider-color,#eee)}
.dd-klappe>summary{cursor:pointer;padding:12px 2px;font-size:14px;font-weight:600;color:var(--secondary-text-color,#6b7280)}
.dd-leer{height:6px}
.dd-tab{display:table;border-collapse:collapse;font-size:13px}
.dd-tr{display:table-row}
.dd-td{display:table-cell;padding:2px 8px 2px 0;border-bottom:1px solid var(--divider-color,#eee)}
.dd-satz{font-size:13px;color:var(--secondary-text-color,#6b7280)}
.dd-unter{border-left:3px solid var(--divider-color,#ddd);padding-left:8px}
`;
