// Energiesteuerung -- Karte "Warmwasser" (WW_KARTE_V1, Paket 58, 25.12.2026; Nutzer 25.12.: das Warmwasser mit Weitblick planen, auch zu wann es warm sein soll, und Legionellen mit Frist).
// Je Geraet: wie warm, wie lange es reicht, wann geladen wird und womit, der naechste Lauf gegen Legionellen, was die App gelernt hat. Alles aus dem Plan (Feld wasser), nichts gerechnet.
// Ein Teil der Seite (kein eigenes Element): new Warmwasser({ort, unter, huelle}); plan(p) nimmt den Plan der Seite entgegen. Ruft HA nie selbst, setzt nur Text. Reines ASCII: Umlaute als \u-Escapes.

export const VERSION = "WARMWASSER_V1";
const WOTAG = ["Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag"];
const NS = "http://www.w3.org/2000/svg";
const istZahl = (v) => typeof v === "number" && isFinite(v);

function el(tag, klasse, text) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  if (text !== undefined && text !== null) e.textContent = String(text);
  return e;
}
function svg(tag, a, text) {
  const e = document.createElementNS(NS, tag);
  for (const k of Object.keys(a || {})) e.setAttribute(k, a[k]);
  if (text !== undefined) e.textContent = String(text);
  return e;
}
const komma = (v, n) => v.toFixed(n).replace(".", ",");
const grad = (v) => Math.round(v) + "\u00a0\u00b0C";
// "2026-12-27T16:00[:00+01:00]" -> Teile, so wie sie dastehen (Ortszeit des Hauses)
function teile(t) {
  const m = /^(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d)/.exec(t || "");
  return m ? { tag: Date.UTC(+m[1], +m[2] - 1, +m[3]) / 86400000, wo: new Date(Date.UTC(+m[1], +m[2] - 1, +m[3])).getUTCDay(), d: +m[3], m: +m[2], h: +m[4], uhr: +m[4] + ":" + m[5] } : null;
}
export function tagWort(t, ab) {
  const a = teile(t), b = teile(ab), n = a && b ? a.tag - b.tag : null;
  return n === null ? "" : n === 0 ? "heute" : n === 1 ? "morgen" : n === -1 ? "gestern" : n < -1 && n > -7 ? "letzten " + WOTAG[a.wo] : n > 1 && n < 7 ? WOTAG[a.wo] : WOTAG[a.wo] + ", " + a.d + "." + a.m + ".";
}
const womit = (x) => (x.sonne >= 0.9 ? "mit Sonne" : (x.sonne >= 0.1 ? "teils mit Sonne, sonst" : "mit") + (istZahl(x.ct) ? " Strom zu " + Math.round(x.ct) + "\u00a0ct" : " Netzstrom"));

// -> der Satz unter dem Namen
export function satz(g) {
  if (g.fehler) return "Die App kann dieses Ger\u00e4t gerade nicht einplanen. Es regelt sich selbst.";
  const S = [], L = Array.isArray(g.laeufe) ? g.laeufe : [];
  const v = L.find((x) => !x.legionellen);
  if (g.stellt === false) return "Die App plant dieses Ger\u00e4t, schaltet es aber noch nicht." + (v ? " Sie w\u00fcrde " + (v.ab <= g.ab ? "jetzt bis " : tagWort(v.ab, g.ab) + " " + teile(v.ab).uhr + " bis ") + (tagWort(v.bis, g.ab) !== tagWort(v.ab, g.ab) ? tagWort(v.bis, g.ab) + " " : "") + teile(v.bis).uhr + " " + womit(v) + " laden." : "");   // WUERDE_LADEN_V1
  if (v) {
    const jetzt = v.ab <= g.ab, w = tagWort(v.ab, g.ab), wb = tagWort(v.bis, g.ab);
    S.push((jetzt ? "L\u00e4dt jetzt bis " : "L\u00e4dt " + w + " " + teile(v.ab).uhr + " bis ") + (wb !== w ? wb + " " : "") + teile(v.bis).uhr + " " + womit(v) + ".");
  } else S.push("In den n\u00e4chsten zwei Tagen l\u00e4dt die App nicht auf Vorrat.");
  S.push(g.reicht_bis ? "Ohne Nachladen reicht es bis " + tagWort(g.reicht_bis, g.ab) + " " + teile(g.reicht_bis).h + "\u00a0Uhr." : "Es reicht l\u00e4nger als zwei Tage.");
  return S.join(" ");
}

// -> {wann, frist, rest, ton} oder null: der Lauf gegen Legionellen
export function legionellen(g) {
  const h = g.hygiene;
  if (!h || g.fehler) return null;
  const S = [], z = h.zuletzt, grund = "mindestens " + Math.round(h.c) + "\u00a0\u00b0C";
  if (g.stellt === false) S.push("Die App schaltet das Ger\u00e4t noch nicht, darum macht sie auch diesen Lauf nicht.");
  else if (h.nicht_erreicht) S.push("Das Wasser wurde heute nicht lange genug hei\u00df. Die App versucht es morgen wieder. Steht der Regler am Ger\u00e4t hoch genug?");
  else if (h.geplant) S.push("Geplant " + tagWort(h.geplant, g.ab) + " gegen " + teile(h.geplant).uhr + ".");
  else S.push("Noch nicht n\u00f6tig. Die App sucht daf\u00fcr sonnige oder billige Stunden.");
  if (z) S.push("Zuletzt " + (h.wie === "gemessen" ? grund + " " + tagWort(z, g.ab) + (istZahl(h.minuten) ? ", " + h.minuten + " Minuten lang gemessen." : " gemessen.") : tagWort(z, g.ab) + " gelaufen, die Temperatur ist nicht gemessen."));
  else S.push("Bisher ist noch kein Lauf gemessen.");
  return { text: S.join(" "), frist: (h.ueberfaellig ? "\u00fcberf\u00e4llig seit " : "sp\u00e4testens ") + tagWort(h.frist, g.ab), rot: !!(h.ueberfaellig || h.nicht_erreicht) };
}

// -> Satz: Verbrauch und wann am meisten
export function gelernt(g) {
  if (g.fehler || !istZahl(g.verbrauch_kwh_tag)) return "";
  const P = Array.isArray(g.profil) && g.profil.length === 24 ? g.profil : null, summe = P ? P.reduce((a, b) => a + b, 0) : 0;
  let wann = "";
  if (P && summe > 0) {
    let k = 0;
    for (let i = 1; i < 24; i++) if (P[i] + P[(i + 1) % 24] > P[k] + P[(k + 1) % 24]) k = i;
    if (P[k] + P[(k + 1) % 24] > 3 * summe / 24) wann = ", am meisten zwischen " + k + " und " + ((k + 2) % 24) + "\u00a0Uhr";
  }
  const q = String(g.verbrauch_quelle || "");
  return "Ihr braucht rund " + komma(g.verbrauch_kwh_tag, g.verbrauch_kwh_tag < 10 ? 1 : 0) + "\u00a0kWh W\u00e4rme f\u00fcr Warmwasser am Tag" + wann + " (" + q + ")." + (/^gemessen/.test(q) ? "" : " Nach ein paar Tagen rechnet die App mit dem, was sie misst.");
}
export function warmZeiten(g) { return Array.isArray(g.warm) && g.warm.length && istZahl(g.warm_c) ? "Dein Wunsch: " + g.warm.map((p) => p[0] + " bis " + p[1]).join(" und ") + " mindestens " + grad(g.warm_c) + "." : ""; }

export class Warmwasser {
  constructor(o) {
    this._o = o; this._L = null; this._breite = 0;
    if (typeof ResizeObserver !== "undefined") new ResizeObserver(() => { const b = o.ort.clientWidth; if (b && Math.abs(b - this._breite) > 4) this._zeigen(); }).observe(o.ort);
  }

  plan(p) {
    this._L = p && p.ok !== false && Array.isArray(p.wasser) ? p.wasser.filter((g) => g && typeof g === "object") : null;
    this._zeigen();
  }

  _zeigen() {
    const L = this._L, da = !!(L && L.length);
    this._o.huelle.style.display = da ? "" : "none";
    if (!da) return;
    const g0 = L[0];
    this._o.unter.textContent = L.length === 1 && istZahl(g0.t_c) ? grad(g0.t_c) + (g0.t_quelle === "gemessen" ? "" : " (gerechnet)") : L.length > 1 ? L.length + " Ger\u00e4te" : "";
    this._breite = this._o.ort.clientWidth;
    const h = el("div", "ww");
    h.append(this._stil());
    for (const g of L) h.append(this._karte(g));
    this._o.ort.replaceChildren(h);
  }

  _karte(g) {
    const k = el("section", "ww-geraet"), kopf = el("div", "ww-kopf");
    k.setAttribute("data-ding", String(g.ding || ""));
    kopf.append(el("b", "", g.name || "Warmwasser"));
    if (istZahl(g.t_c)) { const t = el("span", "ww-t", grad(g.t_c)); if (g.t_quelle !== "gemessen") t.append(el("small", "", " gerechnet")); kopf.append(t); }
    k.append(kopf, el("p", "ww-satz", satz(g)));
    const b = this._bild(g);
    if (b) k.append(b);
    const l = legionellen(g);
    if (l) {
      const x = el("div", "ww-legio" + (l.rot ? " ww-rot" : "")), z = el("div", "ww-legio-kopf");
      z.append(el("b", "", "Lauf gegen Legionellen"), el("span", "ww-frist", l.frist));
      x.append(z, el("div", "", l.text));
      k.append(x);
    }
    for (const t of [warmZeiten(g), gelernt(g)]) if (t) k.append(el("p", "ww-klein", t));
    return k;
  }

  // die Temperatur der naechsten 48 Stunden, dahinter die Zeiten, in denen geladen wird
  _bild(g) {
    const V = Array.isArray(g.verlauf) ? g.verlauf : [], t0 = Date.parse(g.ab);
    if (V.length < 8 || !isFinite(t0)) return null;
    const W = Math.max(260, Math.min(this._breite || 640, 1400)), H = 158, li = 34, re = W - 8, ob = 22, un = 118, bis = t0 + V.length * 900000;
    const c = V.concat(istZahl(g.warm_c) ? [g.warm_c] : [], istZahl(g.unter_c) ? [g.unter_c] : []), lo = Math.floor((Math.min(...c) - 1) / 5) * 5, hi = Math.ceil((Math.max(...c) + 1) / 5) * 5;
    const x = (t) => li + (re - li) * (t - t0) / (bis - t0), y = (v) => un - (un - ob) * (v - lo) / (hi - lo), s = svg("svg", { viewBox: "0 0 " + W + " " + H, width: W, height: H, role: "img" });
    s.append(svg("title", {}, "Voraussichtliche Temperatur in den n\u00e4chsten zwei Tagen. " + satz(g)));
    const Lf = Array.isArray(g.laeufe) ? g.laeufe : [];
    let frei = -1e9;
    for (const f of Lf) {
      const a = Math.max(li, x(Date.parse(f.ab))), b = Math.min(re, x(Date.parse(f.bis)));
      if (!(b > a)) continue;
      const art = f.legionellen ? "legio" : f.sonne >= 0.5 ? "sonne" : "netz", wort = { legio: "Legionellen", sonne: "Sonne", netz: f.sonne >= 0.1 ? "teils Sonne" : istZahl(f.ct) ? "Strom " + Math.round(f.ct) + "\u00a0ct" : "Netzstrom" }[art], m = (a + b) / 2, br = wort.length * 6.2;
      s.append(svg("rect", { x: a.toFixed(1), y: ob, width: Math.max(2, b - a).toFixed(1), height: un - ob, class: "ww-b-" + art }));
      const mx = Math.min(Math.max(m, li + br / 2), re - br / 2);
      if (mx - br / 2 > frei) { s.append(svg("text", { x: mx.toFixed(1), y: ob - 7, "text-anchor": "middle" }, wort)); frei = mx + br / 2 + 4; }
    }
    for (let v = lo; v <= hi; v += hi - lo > 20 ? 10 : 5) s.append(svg("line", { x1: li, x2: re, y1: y(v), y2: y(v), class: "ww-gitter" }), svg("text", { x: li - 5, y: y(v) + 4, "text-anchor": "end" }, v + "\u00b0"));
    const jedes = (re - li) / 48 * 6 < 24 ? 12 : 6;
    for (let k = 0; k <= V.length; k++) {
      const t = t0 + k * 900000, d = new Date(t);
      if (d.getMinutes() !== 0 || d.getHours() % jedes) continue;
      if (x(t) > re - 6) continue;
      s.append(svg("text", { x: x(t).toFixed(1), y: un + 15, "text-anchor": "middle" }, d.getHours()));
      if (d.getHours() === 0) s.append(svg("line", { x1: x(t).toFixed(1), x2: x(t).toFixed(1), y1: ob, y2: un, class: "ww-tag" }));
      if (d.getHours() === 12) s.append(svg("text", { x: x(t).toFixed(1), y: un + 32, "text-anchor": "middle" }, tagWort(iso(d), g.ab)));
    }
    s.append(svg("path", { d: V.map((v, k) => (k ? "L" : "M") + x(t0 + k * 900000).toFixed(1) + " " + y(v).toFixed(1)).join(""), class: "ww-linie" }));
    const h = el("div", "ww-bild");
    h.append(s);
    return h;
  }

  _stil() {
    const s = document.createElement("style");
    s.textContent = `
.ww { font-size: 14px; } .ww p { margin: 0 0 8px; } .ww-geraet + .ww-geraet { border-top: 1px solid var(--divider-color, rgba(0,0,0,.12)); padding-top: 12px; margin-top: 12px; }
.ww-kopf, .ww-legio-kopf { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; flex-wrap: wrap; } .ww-kopf b { font-size: 16px; } .ww-t { font-size: 20px; font-weight: 600; } .ww-t small { font-size: 12px; font-weight: 400; }
.ww-bild svg { display: block; max-width: 100%; } .ww-bild text { font-size: 12px; fill: var(--secondary-text-color, #727272); } .ww-gitter { stroke: var(--divider-color, rgba(0,0,0,.12)); } .ww-tag { stroke: var(--divider-color, rgba(0,0,0,.2)); stroke-dasharray: 3 3; }
.ww-linie { fill: none; stroke: #d9622b; stroke-width: 2.5; stroke-linejoin: round; } .ww-b-sonne { fill: #f2b233; opacity: .32; } .ww-b-netz { fill: #4a90c2; opacity: .28; } .ww-b-legio { fill: #b03a2e; opacity: .25; }
.ww-legio { border: 1px solid var(--divider-color, rgba(0,0,0,.12)); border-radius: 10px; padding: 8px 12px; margin: 4px 0 10px; } .ww-frist { font-size: 13px; color: var(--secondary-text-color, #727272); } .ww-rot { border-color: var(--error-color, #b3261e); } .ww-rot .ww-frist { color: var(--error-color, #b3261e); font-weight: 600; }
.ww .ww-klein { font-size: 13px; color: var(--secondary-text-color, #727272); }
`;
    return s;
  }
}
function iso(d) { const z = (n) => String(n).padStart(2, "0"); return d.getFullYear() + "-" + z(d.getMonth() + 1) + "-" + z(d.getDate()) + "T" + z(d.getHours()) + ":" + z(d.getMinutes()); }
