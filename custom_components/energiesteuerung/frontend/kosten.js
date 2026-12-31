// Energiesteuerung -- "Was der Strom gekostet hat" (KOSTEN_V1 23.12.2026; Nutzer 22.12.: Tageskosten mit und ohne Steuerung, als Beweis des Nutzens).
// Gezahlt ist gemessen, "ohne Steuerung" ist gerechnet, und so steht es auch da: Zahl mit "rund", gestrichelter Rahmen, im Bild ein Strich, dazu wie genau der Vergleich ist.
// V2 KOSTEN_JAHR_V1: dieselbe Ansicht auch je Monat (d.monate, d.jahr), sobald es zwei Monate gibt; aus Tagen werden Monate, sonst aendert sich nichts.
// V4 MIT_APP_V1 (26.12.2026): zeigt die App nur, vergleicht der Abschnitt mit dem, was der Strom mit ihr gekostet haette (d.mitapp aus basis/mitapp.py), je Tag mit den Zeiten, zu denen
// sie den Hausakku anders gefuehrt haette. Steuert sie selbst, gilt wieder der Vergleich mit ohne Steuerung; beides wird nie zusammengezaehlt. kachel(d): die Kachel auf der Startseite.
// V5 GESTELLT_V1 (26.12.2026): bei "gespart" zaehlen auch Haushaltsgeraete, die die App gestartet hat, und Autos unter ihrer Preisgrenze (d.gestellt, basis/gestellt.py), je Tag mit ihrem Anteil.
// Ein Teil der Seite (kein eigenes Element): new Stromkosten({ort, unter, huelle, holen}). holen() -> Antwort von energiesteuerung/kosten (basis/nutzen.py anzeige).
// Liest nur, ruft HA nie selbst, setzt nur Text. Reines ASCII: Umlaute als \u-Escapes.

export const VERSION = "STROMKOSTEN_V5";
const TAG_MS = 86400000;
const WOTAG = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"];
const MONAT = ["Januar", "Februar", "M\u00e4rz", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"];

function el(tag, klasse, text) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  if (text !== undefined && text !== null) e.textContent = String(text);
  return e;
}
const istZahl = (v) => typeof v === "number" && isFinite(v);
export function euro(v) { return istZahl(v) ? (v < 0 ? "\u2212" : "") + Math.abs(v).toFixed(2).replace(".", ",").replace(/\B(?=(\d{3})+,)/g, ".") + "\u00a0\u20ac" : "?"; }
export function rund(v, ab = 100) { return Math.abs(v) >= ab ? euro(Math.round(v)).replace(",00", "") : euro(Math.round(v * 10) / 10); }   // gerechnet: auf 10 Cent, ab 100 Euro auf ganze
export function ohneSatz(t, o) { return o === null ? "" : Math.abs(o - t.ist) < Math.max(0.1, t.genau || 0) ? ", ohne Steuerung etwa gleich viel (gerechnet)" : ", ohne Steuerung rund " + rund(o) + " (gerechnet)"; }
const gross = (t) => t.charAt(0).toUpperCase() + t.slice(1);
function kwh(v) { return istZahl(v) ? v.toFixed(1).replace(".", ",") + "\u00a0kWh" : "?"; }
function datum(d) { return new Date(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8, 10)); }   // "2026-12-22" -> Mitternacht der Ortszeit
export function tagName(d, jetzt) {
  const j = new Date(jetzt), n = Math.round((new Date(j.getFullYear(), j.getMonth(), j.getDate()) - datum(d)) / TAG_MS);
  return (n === 1 ? "gestern" : WOTAG[datum(d).getDay()]) + ", " + d.slice(8, 10) + "." + d.slice(5, 7) + ".";
}
export function monatName(d) { return MONAT[+d.slice(5, 7) - 1] + " " + d.slice(0, 4); }   // "2026-12"
const naechster = (d) => (d.slice(5) === "12" ? +d.slice(0, 4) + 1 + "-01" : d.slice(0, 5) + String(+d.slice(5) + 1).padStart(2, "0"));
function teilmonat(t) { return t.n >= new Date(+t.d.slice(0, 4), +t.d.slice(5), 0).getDate() ? "" : t.n === 1 ? " (ein Tag)" : " (" + t.n + " Tage)"; }   // nicht der ganze Monat ist gemessen
export function jeMonat(d) { return !!d.jahr && Array.isArray(d.monate) && d.monate.length > 1; }

// Unterschied > 0: gespart. Kleiner als die Genauigkeit: kein Urteil.
export function urteil(s) {
  const d = s.ohne - s.ist_m;
  return Math.abs(d) <= s.genau ? { art: "gleich", wort: "Kaum ein Unterschied", betrag: d } : d > 0 ? { art: "gespart", wort: "Gespart", betrag: d } : { art: "mehr", wort: "Mehr bezahlt", betrag: -d };
}
// MIT_APP_V1: was die App gespart haette, solange sie nur zeigt; null, wenn sie selbst steuert, nichts gerechnet ist oder die Tage, an denen sie selbst steuerte, mehr hergeben
export function haette(d) { const x = d.mitapp; return x && x.jetzt === true && (x.vergleich || !d.vergleich) ? x : null; }
export function urteilApp(s) {
  const d = s.ist - s.mit;
  return Math.abs(d) <= s.genau ? { art: "gleich", wort: "Kaum ein Unterschied", betrag: d } : d > 0 ? { art: "gespart", wort: "H\u00e4tte gespart", betrag: d } : { art: "mehr", wort: "W\u00e4re teurer gewesen", betrag: -d };
}
const grad = (v) => String(Math.round(v)) + "\u00a0\u00b0C";
const tagen = (n) => (n === 1 ? "an einem Tag" : "an " + n + " Tagen");
function haetteSatz(s) {
  const u = urteilApp(s);
  return u.art === "gleich" ? tagen(s.m) + " mit der App etwa gleich viel" : tagen(s.m) + (u.art === "gespart" ? " h\u00e4tte die App rund " + rund(u.betrag) + " gespart" : " w\u00e4re es mit der App rund " + rund(u.betrag) + " teurer gewesen");
}
function sonstSatz(M, zaehlt) {   // Tage, an denen sie nur zeigte, neben dem Vergleich der anderen
  const u = urteilApp(M.summe);
  return "An " + M.summe.m + " Tagen steuerte die App noch nicht alles selbst: " + (u.art === "gleich" ? "Mit ihr w\u00e4re es etwa gleich viel gewesen" : u.art === "gespart" ? "Sie h\u00e4tte rund " + rund(u.betrag) + " gespart" : "Mit ihr w\u00e4re es rund " + rund(u.betrag) + " teurer gewesen") + " (gerechnet)." + (zaehlt ? " Das z\u00e4hlt oben nicht mit." : "");
}
function hatSatz(s) {   // und umgekehrt
  const u = urteil(s);
  const T = TEILE.filter(([k]) => istZahl(s[k])).map(([, , w]) => w), was = T.length && !istZahl(s.akku) && !istZahl(s.wp) ? " (" + liste(T) + ")" : "";   // steuert sie nur einen Teil, steht da, welchen
  return "An " + s.m + " Tagen steuerte die App " + (was ? "schon " : "") + "selbst" + was + ": " + (u.art === "gleich" ? "Das machte kaum einen Unterschied" : u.art === "gespart" ? "Sie hat rund " + rund(u.betrag) + " gespart" : "Es war rund " + rund(u.betrag) + " teurer als ohne sie") + " (gerechnet). Das z\u00e4hlt oben nicht mit.";
}
// die Kachel auf der Startseite -> {titel, wert, unter, art: "gut" | "schlecht" | "neutral"} oder null: es gibt nichts zu vergleichen
export function kachel(d) {
  if (!d || !d.ok) return null;
  const h = haette(d), s = h ? h.summe : d.summe, noch = h ? h.noch : d.noch;
  if (h ? h.vergleich : d.vergleich && s) {
    const u = h ? urteilApp(s) : urteil(s), wann = s.m >= 28 ? "letzte 30 Tage" : tagen(s.m);
    if (u.art === "gleich") return { titel: h ? "Mit der App" : "Ersparnis", wert: "fast gleich", unter: wann, art: "neutral" };
    return { titel: u.art === "gespart" ? (h ? "H\u00e4tte gespart" : "Gespart") : h ? "W\u00e4re teurer" : "Mehr bezahlt", wert: "rund " + rund(u.betrag), unter: h ? "wenn die App geschaltet h\u00e4tte, " + wann : wann, art: u.art === "gespart" ? "gut" : "schlecht" };
  }
  if ((h && h.grund) || !istZahl(noch) || noch < 1) return null;
  return { titel: "Ersparnis", wert: noch === 1 ? "ab morgen" : "noch " + noch + " Tage", unter: "dann steht hier die erste Summe", art: "neutral" };
}
const uhr = (von, bis) => { const g = (t) => t.slice(3) === "00", k = (t) => (g(von) && g(bis) ? String(+t.slice(0, 2)) : t); return k(von) + " bis " + (bis === "00:00" ? "24" + (g(von) ? "" : ":00") : k(bis)) + "\u00a0Uhr"; };
const nurAkku = (Z) => !Array.isArray(Z) || Z.length === 1 && Z[0] === "akku";
const TAT = {
  haus_weniger: "Akku geschont, das Haus mit Netzstrom versorgt", haus_leer: "Akku schon leer, Strom aus dem Netz", sonne_voll: "Akku schon voll, Sonnenstrom eingespeist", haus_mehr: "Haus aus dem Akku versorgt statt Strom gekauft",
  netz_mehr: "Akku aus dem Netz geladen", netz_weniger: "Akku nicht aus dem Netz geladen",
  sonne_mehr: "mehr Sonnenstrom gespeichert, weniger eingespeist", sonne_weniger: "weniger Sonnenstrom gespeichert, mehr eingespeist", klein: "Alles \u00dcbrige zusammen" };
const GERAET = {   // je Geraet: (Name, "1,2 kWh ")
  wasser_mehr: (w, k) => w + ": " + k + "mehr geheizt", wasser_weniger: (w, k) => w + ": " + k + "weniger geheizt",
  auto_mehr: (_w, k) => "Autos: " + k + "mehr geladen", auto_weniger: (_w, k) => "Autos: " + k + "weniger geladen" };
export function tat(z, zaehlt) {   // eine Zeile aus basis/mitapp.zeilen(), zaehlt: was mitgerechnet ist -> [Zeit, was die App anders gemacht haette, Betrag]
  const e = euro(Math.abs(z.eur)) + (z.eur > 0 ? " mehr" : " weniger");
  const wo = nurAkku(zaehlt) ? "im Akku" : zaehlt.includes("akku") ? "in Akku, Warmwasser oder Auto" : "in Warmwasser oder Auto";
  if (z.art === "abend") return ["", z.eur < 0 ? "Abends mehr Strom " + wo + " \u00fcbrig, z\u00e4hlt als Guthaben" : "Abends weniger Strom " + wo + " \u00fcbrig, wird abgezogen", e];
  if (z.art === "morgen") return ["", z.eur > 0 ? "Ausgleich: war am Tag davor schon als Guthaben gez\u00e4hlt" : "Ausgleich: war am Tag davor schon abgezogen", e];
  const g = GERAET[z.art];
  if (!TAT[z.art] && !g) return null;
  return [z.von ? uhr(z.von, z.bis) + (istZahl(z.ct) ? " (" + Math.round(z.ct) + "\u00a0ct/kWh)" : "") : "", TAT[z.art] || g(z.wer || "Warmwasser", istZahl(z.kwh) ? kwh(z.kwh) + " " : ""), e];
}
// was in der Rechnung mitzaehlt und was nicht (basis/mitapp.anzeige: zaehlt, nicht) -> [Satz, Satz]
const liste = (L) => L.length < 2 ? L.join("") : L.slice(0, -1).join(", ") + " und " + L[L.length - 1];
const NICHT = {
  groesse: "Die Gr\u00f6\u00dfe des Warmwasserspeichers fehlt noch. Trag sie in der Einrichtung bei diesem Ger\u00e4t ein.", strom: "Der Stromverbrauch wird dort nicht gemessen.", fuehler: "Die Wassertemperatur wird nicht gemessen.",
  heizung: "Wie warm das Haus mit der App geworden w\u00e4re, l\u00e4sst sich aus den Messwerten noch nicht nachrechnen.", geraet: "Wann der Start mit der App gewesen w\u00e4re, wei\u00df niemand.",
  messung: "Am letzten Tag fehlten Messwerte.", aufzeichnung: "Die Aufzeichnung daf\u00fcr hat gerade erst begonnen.",
  eigen: "Wie warm das Wasser ohne die App w\u00e4re, fehlt noch. Trag es in der Einrichtung bei diesem Ger\u00e4t ein.",
  selbst: "Das regelt hier nicht die App." };
export function zaehltSaetze(M, NICHT_ = NICHT) {
  const n = (x) => (x === "akku" ? "der Hausakku" : x === "auto" ? "das Laden der Autos" : x), Z = (Array.isArray(M.zaehlt) ? M.zaehlt : ["akku"]).map(n), L = liste(Z);
  const je = new Map();
  for (const [w, g] of Array.isArray(M.nicht) ? M.nicht : []) if (NICHT_[g]) je.set(NICHT_[g], [...(je.get(NICHT_[g]) || []), w === "auto" ? "das Laden der Autos" : w]);
  const gross = (t) => t[0].toUpperCase() + t.slice(1);
  const N = M.summe && M.summe.m, teils = (Array.isArray(M.teils) ? M.teils : []).filter(([, k]) => k > 0 && k < N).map(([w, k]) => gross(n(w)) + " z\u00e4hlt an " + k + " von " + N + " Tagen mit.");
  return [Z.length ? (Z.length === 1 ? "Mitgerechnet ist " : "Mitgerechnet sind ") + L + "." : "", ...teils, ...[...je].map(([g, W]) => (g === NICHT_.selbst ? "Nicht" : "Noch nicht") + " mitgerechnet: " + liste(W) + ". " + gross(g))].filter(Boolean);
}

const OHNE = "Was dort ohne die App gewesen w\u00e4re, l\u00e4sst sich noch nicht nachrechnen.";
export function mitgezaehlt(d, s) {   // GESTELLT_V1: dieselben Saetze, wo die App steuert
  const g = d.gestellt || {}, Z = Array.isArray(g.zaehlt) ? g.zaehlt : [], G = Z.filter((x) => x !== "auto"), da = [], spaeter = [], seit = [];
  if (istZahl(s.akku)) da.push("akku");
  if (istZahl(s.wp)) da.push("die W\u00e4rmepumpe");
  (istZahl(s.geraete) ? da : spaeter).push(...G);
  if (Z.includes("auto")) (istZahl(s.auto) ? da : spaeter).push("auto");
  (istZahl(s.wasser) ? da : spaeter).push(...(Array.isArray(g.wasser) ? g.wasser : []));   // WASSER_GESTELLT_V1
  spaeter.push(...(Array.isArray(g.wartet) ? g.wartet : []));
  const tag = (x) => +x.slice(8, 10) + "." + +x.slice(5, 7) + ".", spaet = (k) => g.seit && g.seit[k] && d.tage.length && d.tage[0].d < g.seit[k];
  if (istZahl(s.geraete) && spaet("geraete")) seit.push("Haushaltsger\u00e4te z\u00e4hlen seit dem " + tag(g.seit.geraete) + " mit.");
  if (istZahl(s.auto) && spaet("auto")) seit.push("Das Laden der Autos z\u00e4hlt seit dem " + tag(g.seit.auto) + " mit.");
  if (istZahl(s.wasser) && spaet("wasser")) seit.push("Warmwasser z\u00e4hlt seit dem " + tag(g.seit.wasser) + " mit.");
  const S = zaehltSaetze({ zaehlt: da, nicht: g.nicht }, { ...NICHT, heizung: OHNE, geraet: OHNE }), n = da.length ? 1 : 0;
  return [...S.slice(0, n), ...seit, spaeter.length ? "Z\u00e4hlt mit, sobald die App dort zum ersten Mal etwas verschoben hat: " + liste(spaeter.map((x) => (x === "auto" ? "das Laden der Autos" : x))) + "." : "", ...S.slice(n),
    istZahl(s.auto) ? "L\u00e4dt ein Auto auch unterwegs, kann sein Anteil zu gut aussehen." : ""].filter(Boolean);
}

export function unterzeile(d) {   // die zugeklappte Zeile
  const t = d.tage[d.tage.length - 1], s = d.summe, h = haette(d);
  if (!t) return "in den letzten 30 Tagen kein ganzer Tag gemessen";
  if (h && h.vergleich) return haetteSatz(h.summe) + " (gerechnet)";
  if (!d.vergleich) return tagName(t.d, Date.now()) + ": " + euro(t.ist);
  const u = urteil(s);
  return u.art === "gleich" ? s.m + " Tage: " + euro(s.ist_m) : "an " + s.m + " Tagen rund " + rund(u.betrag) + (u.art === "gespart" ? " gespart" : " mehr als ohne Steuerung") + " (gerechnet)";
}
const TEILE = [["akku", "den Hausakku", "Hausakku"], ["wp", "die W\u00e4rmepumpe", "W\u00e4rmepumpe"], ["geraete", "die Haushaltsger\u00e4te", "Haushaltsger\u00e4te"], ["auto", "das Laden der Autos", "Laden der Autos"], ["wasser", "das Warmwasser", "Warmwasser"]];
export function anteile(s) {   // nur wenn mehr als eines mitzaehlt
  const L = TEILE.filter(([k]) => istZahl(s[k]));
  const t = (v) => (Math.abs(v) < 0.05 ? " fast nichts" : " rund " + rund(Math.abs(v)) + (v < 0 ? " mehr" : " weniger"));
  return L.length < 2 ? "" : "Gerechnet: " + L.map(([k, wort]) => "durch " + wort + t(s[k])).join(", ") + ".";
}
// GESTELLT_V1: ein Tag, an dem die App gesteuert hat, je Geraet -> [[Zeit, was, EUR gespart]]
export function gebracht(t) {
  const L = [], T = t.teile || {}, u = (x) => x.slice(11, 16);
  for (const [k, , wort] of TEILE) {
    if (!istZahl(T[k])) continue;
    const Z = k === "geraete" && Array.isArray(t.laeufe) ? t.laeufe : [];
    if (!Z.length && Math.abs(T[k]) < 0.005) continue;
    const lief = (x) => x.name + (new Date(x.um) - new Date(x.seit) < 9e5 ? " gleich gestartet" : " um " + u(x.um) + " statt " + (x.seit.slice(0, 10) === x.um.slice(0, 10) ? "" : "am Tag davor ") + "um " + u(x.seit) + "\u00a0Uhr gestartet");
    L.push([Z.map(lief).join(", ") || wort, T[k]]);
  }
  return L;
}
// ANTEIL_REIHE_V1 (31.12.2026): basis/nutzen.py nimmt die Steuerung der Reihe nach weg, den Hausakku zuerst. Was danach kommt, rechnet mit einem Akku wie von Werk und kann dort teurer sein,
// obwohl es im echten Haus aus dem billig geladenen Akku lief. Die Summe stimmt, der Anteil allein fuehrt in die Irre: das sagen. T: Anteile EINES Tages (in der Summe
// ueber viele Tage kann das Minus von Tagen ohne Akkusteuerung stammen). Ist das Minus groesser als der Vorteil des Akkus, erklaert er es nicht: dann steht nichts da
export function reihe(T) {
  const c = (k) => (T && istZahl(T[k]) ? Math.round(T[k] * 100) : 0), minus = TEILE.reduce((a, [k]) => a - (k === "akku" ? 0 : Math.min(0, c(k))), 0);
  return minus > 0 && minus <= c("akku") ? "Es z\u00e4hlt, was unterm Strich steht. Den Vorteil des g\u00fcnstig geladenen Hausakkus rechnet die App ganz dem Hausakku zu, darum hei\u00dft ein Minus daneben nicht unbedingt, dass die Startzeit schlecht war." : "";
}

// gestellt, aber nicht messbar: das sagen, statt ewig herunterzuzaehlen
const FEHLT = [["hausakku", "F\u00fcr den Vergleich fehlen Leistung oder Ladestand des Hausakkus: Sie kommen nicht l\u00fcckenlos an."],
  ["akku_groesse", "Der Hausakku hat sich noch zu wenig bewegt. Sobald die App seine Gr\u00f6\u00dfe messen kann, vergleicht sie mit demselben Haus ohne Steuerung."],
  ["waermepumpe", "Die W\u00e4rmepumpe fehlt im Vergleich: Ihr Stromverbrauch wird nicht oder nicht l\u00fcckenlos gemessen."]];
const OHNE_VERGLEICH = {
  messung: "Messwerte vom Stromz\u00e4hler oder vom Hausakku kommen nicht l\u00fcckenlos an.",
  plan: "Es fehlte zu lange ein Plan.",
  null: "Deine Anlage darf nicht oder kaum einspeisen, und wie viel Sonnenstrom sie abregelt, zeigt kein Z\u00e4hler.",
  fehler: "Die Rechnung ist abgebrochen, die App versucht es am n\u00e4chsten Tag wieder.",
  boden: "Der Hausakku blieb mehrmals stehen, obwohl das Haus Strom brauchte. Ob er da leer war, erkennt die App erst, wenn du unter Konfigurieren \u201eHausakku: so viel bleibt immer drin (Prozent)\u201c ausf\u00fcllst.",
  akku: "Daf\u00fcr m\u00fcssen Gr\u00f6\u00dfe und Ladestand des Hausakkus bekannt sein." };
const wpFehlt = (n) => (n === 1 ? "An einem Tag" : "An " + n + " Tagen") + " fehlt die W\u00e4rmepumpe im Vergleich, weil ihr Stromverbrauch nicht l\u00fcckenlos gemessen ist.";
const fehlt = (d, k) => Array.isArray(d.fehlt) && d.fehlt.includes(k);

// LADEZIEL_KOSTEN_V1: was das t\u00e4gliche Ladeziel in evcc gekostet hat, im Nachhinein gerechnet (basis/ladeziel.py) -> [erster Satz, Rest]
export function ladeziel(x, viele) {
  if (!x || !istZahl(x.eur) || !istZahl(x.ziel) || !istZahl(x.tage)) return null;
  const wer = "Das t\u00e4gliche Ladeziel " + Math.round(x.ziel) + "\u00a0%" + (viele ? " f\u00fcr " + x.auto : "") + " hat in den letzten " + x.tage + " Tagen ", M = x.summe;
  const wenig = x.eur < 1, erster = wer + (wenig ? "fast nichts gekostet (gerechnet)." : "etwa " + ganz(x.eur) + " gekostet (gerechnet).");
  const rest = [];
  if (!wenig) rest.push("So viel weniger h\u00e4tte das Laden gekostet, wenn das Auto nur eine Reserve h\u00e4lt und sonst auf Sonne und billige Stunden wartet.");
  if (!wenig && istZahl(x.eur50) && x.eur50 < x.eur) rest.push("Mit einem Ziel von 50\u00a0% w\u00e4ren es " + (x.eur50 < 1 ? "fast nichts" : "etwa " + ganz(x.eur50)) + ".");
  if (M && istZahl(M.eur) && M.monate > 1) rest.push(M.monate + " volle Monate seit " + monatName(M.ab) + ": etwa " + ganz(M.eur) + ".");
  if (!wenig) rest.push("\u00c4ndern kannst du das Ziel in evcc.");
  return [erster, rest.join(" ")];
}
const ganz = (v) => Math.round(v) + "\u00a0\u20ac";

export class Stromkosten {
  constructor(o) { this._o = o; this._d = null; this._wahl = null; this._sicht = "tage"; this._sig = ""; o.ort.replaceChildren(); }

  laden() {
    return this._o.holen().then((d) => {
      if (!d || !d.ok) return;   // kurz keine Antwort: der letzte Stand bleibt; eine App ohne diese Auskunft: der Abschnitt fehlt
      const da = Array.isArray(d.tage) && (jeMonat(d) || (d.tage.length > 0 && !!d.summe));
      this._o.huelle.style.display = da ? "" : "none";
      if (!da) return;
      const sig = JSON.stringify([d.tage, d.summe, d.vergleich, d.noch, d.luecken, d.verg_ct, d.verg_ang, d.min_pct, d.fehlt, d.null, d.monate, d.jahr, d.ladeziel, d.mitapp, d.gestellt, new Date().toDateString()]);
      this._d = d;
      if (sig !== this._sig) { this._sig = sig; this._zeichnen(); }
    }).catch(() => {});
  }

  _zeichnen() {
    const alle = this._d, jm = jeMonat(alle), mo = jm && (this._sicht === "monate" || !alle.tage.length);
    const d = mo ? { ...alle, tage: alle.monate, summe: alle.jahr, vergleich: alle.jahr.vergleich === true, noch: alle.tage.length ? alle.noch : 0, luecken: 0 } : alle, s = d.summe;
    this._o.unter.textContent = unterzeile(alle);
    const w = el("div", "ko");
    w.append(this._stil());
    if (jm && alle.tage.length) w.append(this._waehler());
    this._h = mo ? null : haette(alle);
    this._mit = new Map(((!mo && alle.mitapp && alle.mitapp.tage) || []).map((t) => [t.d, t]));
    w.append(this._zahlen(d, s), this._tage(d, mo), this._ladeziel(alle), this._saetze(d, s, mo));
    this._o.ort.replaceChildren(w);
  }

  _waehler() {
    const w = el("div", "ko-sicht");
    w.setAttribute("role", "group"); w.setAttribute("aria-label", "Zeitraum");
    for (const [k, t] of [["tage", "Letzte 30 Tage"], ["monate", "Monate"]]) {
      const b = el("button", "", t);
      b.type = "button"; b.setAttribute("data-sicht", k); b.setAttribute("aria-pressed", String(k === this._sicht));
      b.addEventListener("click", () => { if (k === this._sicht) return; this._sicht = k; this._zeichnen(); this._o.ort.querySelector('[data-sicht="' + k + '"]').focus(); });
      w.append(b);
    }
    return w;
  }

  _zahl(titel, betrag, wie, klasse) {
    const k = el("div", "ko-zahl" + (klasse ? " " + klasse : ""));
    k.append(el("div", "ko-titel", titel), el("div", "ko-betrag", betrag), el("div", "ko-wie", wie));
    return k;
  }
  _zahlen(d, s) {
    const z = el("div", "ko-zahlen");
    z.setAttribute("data-rolle", "kosten-zahlen");
    if (this._h && this._h.vergleich) {
      const a = this._h.summe, u = urteilApp(a);
      z.append(this._zahl("Bezahlt mit deiner heutigen Steuerung", euro(a.ist), tagen(a.m) + ", gemessen", ""), this._zahl("Mit der App", "rund " + rund(a.mit), "gerechnet", "ko-gerechnet"),
        this._zahl(u.wort, u.art === "gleich" ? "" : "rund " + rund(u.betrag), "gerechnet, auf etwa " + rund(Math.max(0.1, a.genau), 10) + " genau", "ko-gerechnet ko-" + u.art));
      return z;
    }
    if (!d.vergleich) { z.append(this._zahl("Bezahlt", euro(s.ist), (s.n === 1 ? "an einem Tag" : "an " + s.n + " Tagen") + ", gemessen", "")); return z; }
    const u = urteil(s);
    z.append(this._zahl("Bezahlt", euro(s.ist_m), "an " + s.m + " Tagen, gemessen", ""), this._zahl("Ohne Steuerung", "rund " + rund(s.ohne), "gerechnet", "ko-gerechnet"),
      this._zahl(u.wort, u.art === "gleich" ? "" : "rund " + rund(u.betrag), "gerechnet, auf etwa " + rund(Math.max(0.1, s.genau), 10) + " genau", "ko-gerechnet ko-" + u.art));
    return z;
  }

  // je Tag eine Saeule (gemessen) und ein Strich (gerechnet); unter null: die Einspeisung brachte mehr ein, als der Strom kostete
  _tage(d, mo) {
    const heisst = (n) => (mo ? monatName(n) : gross(tagName(n, Date.now())));
    const h = el("div", "ko-tage"), je = new Map(d.tage.map((t) => [t.d, t])), A = [];
    if (mo) for (let n = d.tage[0].d; A.length < 12 && n <= d.tage[d.tage.length - 1].d; n = naechster(n)) A.push([n, je.get(n) || null]);
    else for (let x = datum(d.tage[0].d); ; x = new Date(x.getFullYear(), x.getMonth(), x.getDate() + 1)) {
      const n = x.getFullYear() + "-" + String(x.getMonth() + 1).padStart(2, "0") + "-" + String(x.getDate()).padStart(2, "0");
      A.push([n, je.get(n) || null]);
      if (n >= d.tage[d.tage.length - 1].d || A.length > 40) break;
    }
    const h_ = this._h, ohne = (t) => (h_ ? (this._mit.has(t.d) ? this._mit.get(t.d).mit : null) : (d.vergleich && istZahl(t.ohne) ? t.ohne : null)), W = d.tage.flatMap((t) => (ohne(t) === null ? [t.ist] : [t.ist, ohne(t)]));
    const dazu = (t) => { const x = this._mit.get(t.d); return x && (h_ || ohne(t) === null) ? (Math.abs(x.mit - t.ist) < 0.1 ? ", mit der App etwa gleich viel (gerechnet)" : ", mit der App rund " + rund(x.mit) + " (gerechnet)") : ohneSatz(t, ohne(t)); };
    const oben = Math.max(0.5, ...W), unten = Math.min(0, ...W), spanne = oben - unten, pz = (v) => (100 * v) / spanne;
    if (!je.has(this._wahl)) this._wahl = d.tage[d.tage.length - 1].d;
    if (h_ ? this._mit.size : d.vergleich) {
      const l = el("div", "ko-legende");
      l.append(el("span", "ko-l-ist", "bezahlt, gemessen"), el("span", "ko-l-ohne", h_ ? "mit der App, gerechnet" : "ohne Steuerung, gerechnet"));
      h.append(l);
    }
    const feld = el("div", "ko-feld"), achse = el("div", "ko-skala"), S = el("div", "ko-saeulen" + (mo ? " ko-monate" : "")), satz = el("div", "ko-satz"), taten = el("div", "ko-taten");
    achse.append(el("span", "", euro(oben)), el("span", "", unten < 0 ? euro(unten) : euro(0)));
    satz.setAttribute("aria-live", "polite");
    satz.setAttribute("data-rolle", "kosten-tag");
    const waehle = (n) => {
      this._wahl = n;
      for (const b of S.children) b.classList.toggle("ko-an", b.getAttribute("data-tag") === n);
      const t = je.get(n);
      if (!h_ && !mo && d.vergleich && istZahl(t.ohne)) this._gebracht(taten, t); else this._taten(taten, this._mit.get(n));
      satz.textContent = heisst(n) + (mo ? teilmonat(t) : "") + ": " + euro(t.ist) + " bezahlt" + dazu(t) + ". " + kwh(t.bezug) + " gekauft" + (t.einsp >= 0.05 ? ", " + kwh(t.einsp) + " eingespeist." : ".");
    };
    for (const [n, t] of A) {
      const b = el(t ? "button" : "span", "ko-tag");
      b.setAttribute("data-tag", n);
      if (t) {
        const o = ohne(t);
        b.type = "button"; b.title = heisst(n) + ": " + euro(t.ist); b.setAttribute("aria-label", b.title + dazu(t));
        const i = el("span", "ko-ist"); i.style.bottom = pz(Math.min(0, t.ist) - unten) + "%"; i.style.height = "max(2px, " + pz(Math.abs(t.ist)) + "%)"; b.append(i);
        if (o !== null) { const m = el("span", "ko-ohne"); m.style.bottom = pz(o - unten) + "%"; b.append(m); }
        b.addEventListener("click", () => waehle(n));
      }
      if (mo) b.append(el("span", "ko-mon", monatName(n).slice(0, 3)));
      S.append(b);
    }
    const null_ = el("span", "ko-null"); null_.style.bottom = pz(-unten) + "%";
    S.append(null_);
    const enden = el("div", "ko-enden");
    if (A.length === 1) enden.style.justifyContent = "center";   // eine Saeule steht in der Mitte, ihr Tag darunter
    if (!mo) enden.append(el("span", "", tagName(A[0][0], Date.now())), A.length > 1 ? el("span", "", tagName(A[A.length - 1][0], Date.now())) : "");
    const rechts = el("div", "ko-rechts");   // die Tage stehen unter den Saeulen, nicht unter der Skala
    rechts.append(S, enden); feld.append(achse, rechts); h.append(feld, satz, taten);
    waehle(this._wahl);
    return h;
  }

  // MIT_APP_V1: der gewaehlte Tag, Zeile fuer Zeile; die Betraege ergeben zusammen den Unterschied des Tages
  _taten(ort, x) {
    ort.replaceChildren();
    ort.setAttribute("data-rolle", "kosten-taten");
    if (!x) return;
    const L = (Array.isArray(x.zeilen) ? x.zeilen : []).filter((z) => istZahl(z.eur)).map((z) => [tat(z, this._h && this._h.zaehlt), z.eur]).filter((z) => z[0]);
    const g = L.reduce((a, z) => a + Math.round(z[1] * 100), 0) / 100;
    if (!L.some(([z]) => z[0]) && Math.abs(g) < 0.1) { ort.append(el("div", "ko-wie", "An diesem Tag h\u00e4tte die App kaum etwas anders gemacht.")); return; }
    ort.append(el("div", "ko-taten-titel", "Das h\u00e4tte die App anders gemacht (gerechnet)"));
    for (const [z] of L) this._tat(ort, ...z);
    this._tat(ort, "", "Unterm Strich", g === 0 ? "gleich viel" : euro(Math.abs(g)) + (g > 0 ? " mehr" : " weniger"), " ko-tat-summe");
  }

  _tat(ort, zeit, was, betrag, k) {
    const z = el("div", "ko-tat" + (k || "")), t = el("div", "ko-tat-was");
    if (zeit) t.append(el("span", "ko-tat-zeit", zeit));
    t.append(el("span", "", was)); z.append(t, el("div", "ko-tat-eur", betrag)); ort.append(z);
  }
  // GESTELLT_V1: was das Steuern an diesem Tag gebracht hat, je Geraet
  _gebracht(ort, t) {
    ort.replaceChildren();
    ort.setAttribute("data-rolle", "kosten-taten");
    const L = gebracht(t), c = (v) => Math.round(v * 100) / 100, wort = (v) => (c(v) === 0 ? "gleich viel" : euro(Math.abs(c(v))) + (v > 0 ? " gespart" : " mehr bezahlt"));
    if (!L.length) return;
    ort.append(el("div", "ko-taten-titel", "Das hat die App an diesem Tag gebracht (gerechnet)"));
    for (const [was, v] of L) this._tat(ort, "", was, wort(v));
    if (L.length > 1) this._tat(ort, "", "Unterm Strich", wort(L.reduce((a, z) => a + c(z[1]), 0)), " ko-tat-summe");
    const h = reihe(t.teile);
    if (h) { const z = el("div", "ko-reihe", h); z.setAttribute("data-rolle", "kosten-reihe"); ort.append(z); }
  }

  _ladeziel(d) {
    const L = Array.isArray(d.ladeziel) ? d.ladeziel : [], h = el("div", "");
    for (const x of L) {
      const t = ladeziel(x, L.length > 1);
      if (!t) continue;
      const k = el("div", "ko-ziel");
      k.setAttribute("data-rolle", "kosten-ladeziel");
      k.append(el("div", "ko-ziel-satz", t[0]));
      if (t[1]) k.append(el("div", "ko-wie", t[1]));
      h.append(k);
    }
    return h;
  }

  _saetze(d, s, mo) {
    const f = el("div", "ko-fuss"), p = (t) => { if (t) f.append(el("p", "", t)); }, h = this._h, M = d.mitapp;
    if (h) {   // die App zeigt nur
      if (h.grund && h.vergleich) p("In den letzten Tagen kam kein Vergleich dazu. " + OHNE_VERGLEICH[h.grund]);
      else if (h.grund) p("Was die App gespart h\u00e4tte, l\u00e4sst sich gerade nicht rechnen. " + OHNE_VERGLEICH[h.grund]);
      else if (h.noch > 0) p("Noch " + h.noch + (h.noch === 1 ? " Tag" : " Tage") + ", dann steht hier, was die App insgesamt gespart h\u00e4tte.");
      p("Gerechnet wird nur mit dem, was die App bei dir auch wirklich steuern k\u00f6nnte.");
      if (h.vergleich && urteilApp(h.summe).art === "mehr") p("Teurer wird es zum Beispiel, wenn die Vorhersage f\u00fcr Sonne oder Verbrauch danebenlag.");
      zaehltSaetze(h).forEach(p);
    } else if (d.vergleich) {
      p(urteil(s).art === "gleich" ? "" : anteile(s));   // ein Unterschied, der keiner ist, wird nicht aufgeteilt
      if (d.gestellt) mitgezaehlt(d, s).forEach(p);
      if (d.null) p("Seit deine Anlage Sonnenstrom abregelt, kommt kein Vergleich mehr dazu: Wie viel ein Haus ohne Steuerung davon genutzt h\u00e4tte, zeigt kein Z\u00e4hler.");
    } else if (d.null) p("Deine Anlage darf nicht oder kaum einspeisen und regelt Sonnenstrom ab. Wie viel ein Haus ohne Steuerung davon genutzt h\u00e4tte, zeigt kein Z\u00e4hler. Deshalb gibt es hier keinen Vergleich.");
    else if (istZahl(d.noch) && d.noch > 0) p("Noch " + d.noch + (d.noch === 1 ? " Tag" : " Tage") + ", dann vergleicht die App mit demselben Haus ohne Steuerung.");
    else if (d.noch === null && !FEHLT.some(([k]) => fehlt(d, k))) p("Den Vergleich mit einem Haus ohne Steuerung gibt es, sobald die App den Hausakku, die W\u00e4rmepumpe, Haushaltsger\u00e4te, das Laden der Autos oder elektrisches Warmwasser steuert.");
    if (h && d.vergleich && s) p(hatSatz(s));
    else if (h && s && s.m > 0 && d.noch > 0) p("Was die App schon selbst steuert, z\u00e4hlt oben nicht mit. Noch " + d.noch + (d.noch === 1 ? " Tag" : " Tage") + ", dann steht hier, was das gebracht hat.");
    if (!h && !mo && M && M.vergleich) p(sonstSatz(M, d.vergleich));
    const zeitweise = !h && d.vergleich && istZahl(s.wp_fehlt) && s.wp_fehlt < s.m;   // die Waermepumpe ist im Vergleich, wenigstens an einem Teil der Tage
    if (zeitweise && s.wp_fehlt > 0) p(wpFehlt(s.wp_fehlt));
    for (const [k, satz] of FEHLT) if (!h && fehlt(d, k) && !(k === "waermepumpe" && zeitweise) && !(k === "akku_groesse" && d.vergleich)) p(satz);   // kein Satz gegen den Vergleich darueber
    if (mo && d.vergleich && s.n > s.m) p((s.n - s.m === 1 ? "Ein weiterer Tag ist" : s.n - s.m + " weitere Tage sind") + " ohne Vergleich. In den Summen oben fehlen sie.");
    if (d.tage.some((t) => t.ist < 0)) p("Ein Minus hei\u00dft: Die Einspeisung brachte mehr ein, als der Strom kostete.");
    if (d.luecken > 0) p(d.luecken === 1 ? "Ein Tag fehlt, weil Messwerte oder Preise fehlten." : d.luecken + " Tage fehlen, weil Messwerte oder Preise fehlten.");
    const w = el("details", "ko-wie-viel"), ul = el("ul", "");
    w.append(el("summary", "", "So ist gerechnet"));
    const li = (t) => ul.append(el("li", "", t));
    li("Bezahlt: gekaufter Strom mal Preis der Viertelstunde, minus Verg\u00fctung" + (istZahl(d.verg_ct) ? " (" + (mo ? "zuletzt " : "") + (d.verg_ang ? "angenommen " : "") + String(Math.round(d.verg_ct * 100) / 100).replace(".", ",") + " Cent je eingespeister kWh)" : "") + ". Ohne Grundgeb\u00fchr. Fehlen an einem Tag bis zu einer Stunde Messwerte, fehlt diese Zeit auch im Betrag."
      + (d.verg_ang ? " F\u00fcr dein Haus ist keine Verg\u00fctung eingetragen." : ""));
    const regel = () => { for (const [w, bis, ab, art] of (d.gestellt && Array.isArray(d.gestellt.regel) && d.gestellt.regel) || []) {   // WASSER_GESTELLT_V1
      const von = ", bis " + grad(bis) + " und wieder ab " + grad(ab) + ".";
      li(w + (art === "sperren" ? ": Ohne die App st\u00fcnde der Regler am Boiler wie fr\u00fcher auf " + grad(bis) + " und w\u00fcrde ab " + grad(ab) + " nachheizen." : art === "aus" ? ": Von selbst heizt sie nicht. Verglichen wird deshalb mit Wasser, das einfach immer warm gehalten wird" + von : ": Ohne die App h\u00e4tte das Ger\u00e4t das Wasser selbst warm gehalten" + von)
        + " Der Verbrauch an warmem Wasser bleibt gleich." + (art === "sperren" ? "" : " Was jemand von Hand geheizt hat und das Erhitzen gegen Legionellen z\u00e4hlen auf beiden Seiten."));
    } };
    if (h) {
      li("Mit der App hei\u00dft: gleiches Wetter, gleicher Verbrauch, gleiche Preise. Nur was oben als mitgerechnet steht, l\u00e4uft so, wie die App es aufgetragen h\u00e4tte. Alles andere bleibt, wie es gelaufen ist. Niemand kann das messen, die App rechnet es aus.");
      li("Sie rechnet nur mit dem, was sie in dem Augenblick wusste: der Vorhersage und den Preisen von damals. Lag die Vorhersage daneben, steht das hier als Verlust.");
      if ((h.zaehlt || []).includes("auto")) li("Bei den Autos z\u00e4hlt nur die Preisgrenze, die die App in evcc (deiner Ladesteuerung) setzen w\u00fcrde. Ladeziele, Ladepl\u00e4ne und das Laden mit Sonnenstrom macht evcc selbst.");
      if (d.vergleich && istZahl(s.wasser)) regel();
      const akku = (h.zaehlt || ["akku"]).includes("akku");
      if (akku) li("Was abends mehr oder weniger im Akku ist, ist eingerechnet.");
      if (!nurAkku(h.zaehlt)) li("Was die App fr\u00fcher als sonst ins Warmwasser oder ins Auto l\u00e4dt, gilt erst als gespart, wenn es sp\u00e4ter teureren Strom ersetzt hat.");
    } else if (d.vergleich || d.noch !== null) {
      li("Ohne Steuerung hei\u00dft: gleiches Wetter, gleicher Verbrauch, gleiche Preise. Niemand kann das messen, die App rechnet es aus.");
      if (!d.vergleich || s.akku !== null) li("Der Hausakku speichert dann nur \u00fcbrigen Sonnenstrom und gibt ihn ab, sobald das Haus Strom braucht. Er l\u00e4dt nie aus dem Netz"
        + (istZahl(d.min_pct) && !mo ? " und leert sich bis auf " + d.min_pct + "\u00a0%" : "") + ".");
      if (!d.vergleich || s.wp !== null) li("Die W\u00e4rmepumpe verbraucht am Tag gleich viel Strom, aber gleichm\u00e4\u00dfig \u00fcber den Tag verteilt, als g\u00e4be es keine Zeitschaltung.");
      const Z = (d.gestellt && d.gestellt.zaehlt) || [];
      if (Z.some((x) => x !== "auto")) li("Haushaltsger\u00e4te, die die App gestartet hat, w\u00e4ren sofort gelaufen, sobald sie bereit waren.");
      if (Z.includes("auto")) li("Autos h\u00e4tten so geladen, wie evcc (deine Ladesteuerung) es ohne die Preisgrenze der App getan h\u00e4tte. Was ein Auto fr\u00fcher als sonst l\u00e4dt, gilt erst als gespart, wenn es sp\u00e4ter teureren Strom ersetzt hat.");
      regel();
      li("Alles andere bleibt, wie es gelaufen ist.");
      li("Was abends mehr oder weniger im Akku ist, ist eingerechnet.");
    }
    w.append(ul); f.append(w);
    return f;
  }

  _stil() {
    const s = document.createElement("style");
    s.textContent = `
.ko { --ko-a: #5b7fa6; --ko-r: var(--divider-color, rgba(0,0,0,.12)); font-size: 14px; } .ko p { margin: 0 0 6px; }
.ko-sicht { display: flex; flex-wrap: wrap; gap: 6px; margin: 2px 0 10px; } .ko-sicht button { font: inherit; font-size: 13px; min-height: 36px; padding: 4px 14px; border: 1px solid var(--ko-r); border-radius: 18px; background: none; color: inherit; cursor: pointer; }
.ko-sicht button[aria-pressed="true"] { background: var(--secondary-background-color, #eef2f6); border-color: var(--secondary-text-color, #727272); font-weight: 600; } .ko-sicht button:focus-visible { outline: 2px solid var(--primary-color, #0288d1); outline-offset: 1px; }
.ko-zahlen { display: flex; flex-wrap: wrap; gap: 8px; margin: 2px 0 14px; }
.ko-zahl { flex: 1 1 150px; min-width: 0; box-sizing: border-box; border: 1px solid var(--ko-r); border-radius: 10px; padding: 8px 12px; } .ko-gerechnet { border: 1.5px dashed var(--secondary-text-color, #727272); }
.ko-titel { font-size: 13px; } .ko-betrag { font-size: 20px; font-weight: 600; line-height: 1.3; } .ko-betrag:empty { display: none; } .ko-wie { font-size: 12px; color: var(--secondary-text-color, #727272); }
.ko-ziel { border: 1.5px dashed var(--secondary-text-color, #727272); border-radius: 10px; padding: 8px 12px; margin: 0 0 10px; max-width: 640px; } .ko-ziel-satz { font-weight: 600; }
.ko-legende { display: flex; flex-wrap: wrap; gap: 2px 16px; margin-bottom: 8px; font-size: 13px; } .ko-legende span::before { content: ""; display: inline-block; width: 11px; height: 11px; margin-right: 6px; vertical-align: -1px; box-sizing: border-box; border-radius: 2px; }
.ko-l-ist::before { background: var(--ko-a); } .ko-legende .ko-l-ohne::before { width: 14px; height: 2.5px; vertical-align: 3px; background: var(--primary-text-color, #1f2933); }
.ko-feld { display: flex; gap: 8px; } .ko-skala { height: 120px; display: flex; flex-direction: column; justify-content: space-between; text-align: right; font-size: 12px; color: var(--secondary-text-color, #727272); white-space: nowrap; }
.ko-rechts { flex: 1; min-width: 0; } .ko-saeulen { position: relative; display: flex; height: 120px; } .ko-null { position: absolute; left: 0; right: 0; border-top: 1px solid var(--secondary-text-color, #727272); opacity: .6; pointer-events: none; }
.ko-tag { position: relative; flex: 1; min-width: 0; height: 100%; padding: 0; margin: 0; border: 0; background: none; border-radius: 4px; } button.ko-tag { cursor: pointer; } button.ko-tag:hover, .ko-tag.ko-an { background: var(--secondary-background-color, #eef2f6); }
.ko-tag:focus-visible { outline: 2px solid var(--primary-color, #0288d1); outline-offset: 1px; }
.ko-ist, .ko-ohne { position: absolute; left: 1px; right: 1px; margin: 0 auto; max-width: 22px; } .ko-monate { margin-bottom: 18px; } .ko-mon { position: absolute; top: calc(100% + 3px); left: 0; right: 0; text-align: center; font-size: 11px; color: var(--secondary-text-color, #727272); } .ko-monate .ko-ist, .ko-monate .ko-ohne { left: 12%; right: 12%; max-width: 44px; } .ko-ist { background: var(--ko-a); border-radius: 3px; }
.ko-ohne { height: 2.5px; margin-bottom: -1px; background: var(--primary-text-color, #1f2933); box-shadow: 0 0 0 1px var(--card-background-color, #fff); }
.ko-enden { display: flex; justify-content: space-between; margin-top: 3px; font-size: 12px; color: var(--secondary-text-color, #727272); } .ko-satz { margin: 8px 0 12px; font-weight: 600; }
.ko-taten { margin: 0 0 12px; max-width: 640px; } .ko-taten:empty { display: none; } .ko-taten-titel { font-size: 13px; margin-bottom: 4px; } .ko-tat { display: flex; justify-content: space-between; gap: 12px; padding: 6px 0; border-top: 1px solid var(--ko-r); }
.ko-tat-was { min-width: 0; } .ko-tat-zeit { display: block; font-size: 12px; color: var(--secondary-text-color, #727272); } .ko-tat-eur { white-space: nowrap; text-align: right; } .ko-tat-summe { font-weight: 600; } .ko-reihe { font-size: 12px; color: var(--secondary-text-color, #727272); padding-top: 4px; }
.ko-fuss { border-top: 1px solid var(--ko-r); padding-top: 10px; color: var(--secondary-text-color, #727272); font-size: 13px; } .ko-wie-viel summary { cursor: pointer; } .ko-wie-viel ul { margin: 6px 0 0; padding-left: 18px; } .ko-wie-viel li { margin-bottom: 4px; max-width: 640px; }
`;
    return s;
  }
}
