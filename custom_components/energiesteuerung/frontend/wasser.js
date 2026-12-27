// Energiesteuerung -- was die Seite zum Warmwasser sagt (WW_KARTE_V1, Paket 58, 25.12.2026; Nutzer 25.12.: das Warmwasser mit Weitblick planen, auch zu wann es warm sein soll, und
// Legionellen mit Frist). SEITE_KOMPAKT_V1 (Paket 64, 27.12.2026): kein eigener Abschnitt mehr. Die Kachel im Bild (anlagenbild.js) und die Zeile unter der Akkukurve (baender.js) nehmen
// von hier die Worte, die aufgeklappte Zeile die Kurve. Alles aus dem Plan (Feld wasser), nichts gerechnet. Ruft HA nie selbst, setzt nur Text. Reines ASCII: Umlaute als \u-Escapes.

export const VERSION = "WARMWASSER_V2";
const WOTAG = ["Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag"];
const NS = "http://www.w3.org/2000/svg";
const istZahl = (v) => typeof v === "number" && isFinite(v);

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
export const womit = (x) => (x.sonne >= 0.9 ? "mit Sonne" : (x.sonne >= 0.1 ? "teils mit Sonne, sonst" : "mit") + (istZahl(x.ct) ? " Strom zu " + Math.round(x.ct) + "\u00a0ct" : " Netzstrom"));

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

// ---- SEITE_KOMPAKT_V1 ----
const PLAN_FRISCH_MS = 45 * 60000, KNAPP_H = 12, WT_KURZ = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"];
const uhr = (d) => String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
const tageBis = (d, j) => Math.round((new Date(d.getFullYear(), d.getMonth(), d.getDate()) - new Date(j.getFullYear(), j.getMonth(), j.getDate())) / 86400000);
const tagKurz = (d, j) => { const n = tageBis(d, j); return n === 0 ? "" : n === 1 ? "morgen " : WT_KURZ[d.getDay()] + " "; };
// der Eintrag eines Geraets im Plan der Seite, nur solange der Plan frisch ist; sonst null
export function ausPlan(p, id) {
  if (!p || p.ok !== true || !Array.isArray(p.wasser) || !(Date.now() - Date.parse(p.geschrieben || p.um) < PLAN_FRISCH_MS)) return null;
  return p.wasser.find((g) => g && typeof g === "object" && g.ding === id) || null;
}
// -> {wort, unter}, kurz fuer Kachel und Zeile: bis wann es reicht und die naechste Ladung
export function worte(g) {
  if (!g) return { wort: "", unter: "" };
  if (g.fehler) return { wort: "regelt sich selbst", unter: "" };
  const j = new Date(), r = new Date(g.reicht_bis || NaN), h = (r - j) / 36e5;
  const wort = !g.reicht_bis ? "reicht \u00fcber 2 Tage" : !isFinite(h) ? "" : h <= 0.25 ? "wird knapp" : h <= KNAPP_H ? "reicht bis " + tagKurz(r, j) + uhr(r)
    : "reicht bis " + (tageBis(r, j) === 0 ? "" : WT_KURZ[r.getDay()] + " ") + r.getHours() + "\u00a0Uhr";   // weit voraus nur die Stunde, wie im Satz darunter
  const l = (Array.isArray(g.laeufe) ? g.laeufe : []).find((x) => x && Date.parse(x.bis) > j.getTime());
  if (!l) return { wort: wort, unter: "" };
  const a = new Date(l.ab), b = new Date(l.bis);
  if (a <= j) return { wort: wort, unter: (g.stellt === false ? "geplant bis " : "l\u00e4dt bis ") + tagKurz(b, j) + uhr(b) };
  return { wort: wort, unter: "geplant " + tagKurz(a, j) + uhr(a) + " bis " + (tageBis(b, j) !== tageBis(a, j) ? tagKurz(b, j) : "") + uhr(b) };
}
// Die Kurve in der aufgeklappten Zeile, auf der Zeitachse der Baender: gemessen durchgezogen, geplant gestrichelt, dahinter die Zeiten, in denen geladen wurde oder wird.
// o: {g, mess: [[ms, Grad]], war: [[ab, bis]], plan: [[ab, bis]], T0, T1, jetzt, l, r, b, je}; -> svg oder null
export function kurve(o) {
  const V = Array.isArray(o.g.verlauf) ? o.g.verlauf : [], t0 = Date.parse(o.g.ab), M = o.mess.filter((p) => p[0] >= o.T0 && p[0] <= o.jetzt && isFinite(p[1]));
  const P = isFinite(t0) ? V.map((v, k) => [t0 + k * 900000, v]).filter((p) => istZahl(p[1]) && p[0] > o.jetzt && p[0] <= o.T1) : [];
  if (P.length < 4 && M.length < 4) return null;
  if (M.length && P.length) P.unshift(o.jetzt - M[M.length - 1][0] < 1800000 ? [o.jetzt, M[M.length - 1][1]] : P[0]);
  const w = M.concat(P).map((p) => p[1]).concat(istZahl(o.g.unter_c) ? [o.g.unter_c] : []), lo = Math.floor((Math.min(...w) - 1) / 10) * 10, hi = Math.max(lo + 20, Math.ceil((Math.max(...w) + 1) / 10) * 10);
  const H = 128, ob = 8, un = 104, re = o.b - o.r, x = (t) => o.l + (Math.max(o.T0, Math.min(o.T1, t)) - o.T0) / (o.T1 - o.T0) * (re - o.l), y = (v) => un - (un - ob) * (v - lo) / (hi - lo);
  const s = svg("svg", { width: o.b, height: H, role: "img", class: "ww-kurve" });
  s.append(svg("title", {}, "Temperatur des Warmwassers: bis jetzt gemessen, danach geplant"), svg("rect", { x: x(o.jetzt), y: ob, width: Math.max(0, re - x(o.jetzt)), height: un - ob, class: "ww-nun" }));
  for (const [L, k] of [[o.war, "ww-war"], [o.plan, "ww-wird"]]) for (const f of L) { const a = x(f[0]), b = x(f[1]); if (b > a) s.append(svg("rect", { x: a.toFixed(1), y: ob, width: Math.max(2, b - a).toFixed(1), height: un - ob, class: k })); }
  for (let v = lo; v <= hi; v += hi - lo > 40 ? 20 : 10) s.append(svg("line", { x1: o.l, x2: re, y1: y(v), y2: y(v), class: "ww-gitter" }), svg("text", { x: o.l - 5, y: y(v) + 4, "text-anchor": "end" }, v + "\u00b0"));
  const d = new Date(o.T0);
  d.setMinutes(0, 0, 0);
  for (d.setHours(d.getHours() + 1); d.getTime() < o.T1; d.setHours(d.getHours() + 1)) if (d.getHours() % o.je === 0 && d.getTime() - o.T0 > 3600000 && o.T1 - d.getTime() > 3600000) s.append(svg("text", { x: x(d.getTime()).toFixed(1), y: un + 16, "text-anchor": "middle" }, d.getHours() || WT_KURZ[d.getDay()]));
  const pfad = (L, k) => { let z = "", vor = 0; for (const p of L) { z += (vor && p[0] - vor < 5400000 ? "L" : "M") + x(p[0]).toFixed(1) + " " + y(p[1]).toFixed(1); vor = p[0]; } if (z) s.append(svg("path", { d: z, class: k })); };
  pfad(M, "ww-ist"); pfad(P, "ww-soll");
  s.append(svg("line", { x1: x(o.jetzt), x2: x(o.jetzt), y1: ob - 4, y2: un, class: "ww-jetzt" }));
  return s;
}
