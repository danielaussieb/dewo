// Energiesteuerung -- "Was der Strom gekostet hat" (KOSTEN_V1 23.12.2026; Nutzer 22.12.: Tageskosten mit und ohne Steuerung, als Beweis des Nutzens).
// Gezahlt ist gemessen, "ohne Steuerung" ist gerechnet, und so steht es auch da: Zahl mit "rund", gestrichelter Rahmen, im Bild ein Strich, dazu wie genau der Vergleich ist.
// V2 KOSTEN_JAHR_V1: dieselbe Ansicht auch je Monat (d.monate, d.jahr), sobald es zwei Monate gibt; aus Tagen werden Monate, sonst aendert sich nichts.
// Ein Teil der Seite (kein eigenes Element): new Stromkosten({ort, unter, huelle, holen}). holen() -> Antwort von energiesteuerung/kosten (basis/nutzen.py anzeige).
// Liest nur, ruft HA nie selbst, setzt nur Text. Reines ASCII: Umlaute als \u-Escapes.

export const VERSION = "STROMKOSTEN_V3";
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
export function unterzeile(d) {   // die zugeklappte Zeile
  const t = d.tage[d.tage.length - 1], s = d.summe;
  if (!t) return "in den letzten 30 Tagen kein ganzer Tag gemessen";
  if (!d.vergleich) return tagName(t.d, Date.now()) + ": " + euro(t.ist);
  const u = urteil(s);
  return u.art === "gleich" ? s.m + " Tage: " + euro(s.ist_m) : "an " + s.m + " Tagen rund " + rund(u.betrag) + (u.art === "gespart" ? " gespart" : " mehr als ohne Steuerung") + " (gerechnet)";
}
export function anteile(s) {   // nur wenn die App beides stellt
  if (!istZahl(s.akku) || !istZahl(s.wp)) return "";
  const t = (v) => (Math.abs(v) < 0.05 ? " fast nichts" : " rund " + rund(Math.abs(v)) + (v < 0 ? " mehr" : " weniger"));
  return "Gerechnet: durch den Hausakku" + t(s.akku) + ", durch die W\u00e4rmepumpe" + t(s.wp) + ".";
}

// gestellt, aber nicht messbar: das sagen, statt ewig herunterzuzaehlen
const FEHLT = [["hausakku", "F\u00fcr den Vergleich fehlen Leistung oder Ladestand des Hausakkus: Sie kommen nicht l\u00fcckenlos an."],
  ["akku_groesse", "Der Hausakku hat sich noch zu wenig bewegt. Sobald die App seine Gr\u00f6\u00dfe messen kann, vergleicht sie mit demselben Haus ohne Steuerung."],
  ["waermepumpe", "Die W\u00e4rmepumpe fehlt im Vergleich: Ihr Stromverbrauch wird nicht oder nicht l\u00fcckenlos gemessen."]];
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
      const sig = JSON.stringify([d.tage, d.summe, d.vergleich, d.noch, d.luecken, d.verg_ct, d.verg_ang, d.min_pct, d.fehlt, d.null, d.monate, d.jahr, d.ladeziel, new Date().toDateString()]);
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
    const ohne = (t) => (d.vergleich && istZahl(t.ohne) ? t.ohne : null), W = d.tage.flatMap((t) => (ohne(t) === null ? [t.ist] : [t.ist, t.ohne]));
    const oben = Math.max(0.5, ...W), unten = Math.min(0, ...W), spanne = oben - unten, pz = (v) => (100 * v) / spanne;
    if (!je.has(this._wahl)) this._wahl = d.tage[d.tage.length - 1].d;
    if (d.vergleich) {
      const l = el("div", "ko-legende");
      l.append(el("span", "ko-l-ist", "bezahlt, gemessen"), el("span", "ko-l-ohne", "ohne Steuerung, gerechnet"));
      h.append(l);
    }
    const feld = el("div", "ko-feld"), achse = el("div", "ko-skala"), S = el("div", "ko-saeulen" + (mo ? " ko-monate" : "")), satz = el("div", "ko-satz");
    achse.append(el("span", "", euro(oben)), el("span", "", unten < 0 ? euro(unten) : euro(0)));
    satz.setAttribute("aria-live", "polite");
    satz.setAttribute("data-rolle", "kosten-tag");
    const waehle = (n) => {
      this._wahl = n;
      for (const b of S.children) b.classList.toggle("ko-an", b.getAttribute("data-tag") === n);
      const t = je.get(n), o = ohne(t);
      satz.textContent = heisst(n) + (mo ? teilmonat(t) : "") + ": " + euro(t.ist) + " bezahlt" + ohneSatz(t, o) + ". " + kwh(t.bezug) + " gekauft" + (t.einsp >= 0.05 ? ", " + kwh(t.einsp) + " eingespeist." : ".");
    };
    for (const [n, t] of A) {
      const b = el(t ? "button" : "span", "ko-tag");
      b.setAttribute("data-tag", n);
      if (t) {
        const o = ohne(t);
        b.type = "button"; b.title = heisst(n) + ": " + euro(t.ist); b.setAttribute("aria-label", b.title + ohneSatz(t, o));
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
    rechts.append(S, enden); feld.append(achse, rechts); h.append(feld, satz);
    waehle(this._wahl);
    return h;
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
    const f = el("div", "ko-fuss"), p = (t) => { if (t) f.append(el("p", "", t)); };
    if (d.vergleich) {
      p(urteil(s).art === "gleich" ? "" : anteile(s));   // ein Unterschied, der keiner ist, wird nicht aufgeteilt
      if (d.null) p("Seit deine Anlage Sonnenstrom abregelt, kommt kein Vergleich mehr dazu: Wie viel ein Haus ohne Steuerung davon genutzt h\u00e4tte, zeigt kein Z\u00e4hler.");
    } else if (d.null) p("Deine Anlage darf nicht oder kaum einspeisen und regelt Sonnenstrom ab. Wie viel ein Haus ohne Steuerung davon genutzt h\u00e4tte, zeigt kein Z\u00e4hler. Deshalb gibt es hier keinen Vergleich.");
    else if (istZahl(d.noch) && d.noch > 0) p("Noch " + d.noch + (d.noch === 1 ? " Tag" : " Tage") + ", dann vergleicht die App mit demselben Haus ohne Steuerung.");
    else if (d.noch === null && !FEHLT.some(([k]) => fehlt(d, k))) p("Den Vergleich mit einem Haus ohne Steuerung gibt es, sobald die App den Hausakku oder die W\u00e4rmepumpe steuert.");
    const zeitweise = d.vergleich && istZahl(s.wp_fehlt) && s.wp_fehlt < s.m;   // die Waermepumpe ist im Vergleich, wenigstens an einem Teil der Tage
    if (zeitweise && s.wp_fehlt > 0) p(wpFehlt(s.wp_fehlt));
    for (const [k, satz] of FEHLT) if (fehlt(d, k) && !(k === "waermepumpe" && zeitweise) && !(k === "akku_groesse" && d.vergleich)) p(satz);   // kein Satz gegen den Vergleich darueber
    if (mo && d.vergleich && s.n > s.m) p((s.n - s.m === 1 ? "Ein weiterer Tag ist" : s.n - s.m + " weitere Tage sind") + " ohne Vergleich. In den Summen oben fehlen sie.");
    if (d.tage.some((t) => t.ist < 0)) p("Ein Minus hei\u00dft: Die Einspeisung brachte mehr ein, als der Strom kostete.");
    if (d.luecken > 0) p(d.luecken === 1 ? "Ein Tag fehlt, weil Messwerte oder Preise fehlten." : d.luecken + " Tage fehlen, weil Messwerte oder Preise fehlten.");
    const w = el("details", "ko-wie-viel"), ul = el("ul", "");
    w.append(el("summary", "", "So ist gerechnet"));
    const li = (t) => ul.append(el("li", "", t));
    li("Bezahlt: gekaufter Strom mal Preis der Viertelstunde, minus Verg\u00fctung" + (istZahl(d.verg_ct) ? " (" + (mo ? "zuletzt " : "") + (d.verg_ang ? "angenommen " : "") + String(Math.round(d.verg_ct * 100) / 100).replace(".", ",") + " Cent je eingespeister kWh)" : "") + ". Ohne Grundgeb\u00fchr. Fehlen an einem Tag bis zu einer Stunde Messwerte, fehlt diese Zeit auch im Betrag."
      + (d.verg_ang ? " F\u00fcr dein Haus ist keine Verg\u00fctung eingetragen." : ""));
    if (d.vergleich || d.noch !== null) {
      li("Ohne Steuerung hei\u00dft: gleiches Wetter, gleicher Verbrauch, gleiche Preise. Niemand kann das messen, die App rechnet es aus.");
      if (!d.vergleich || s.akku !== null) li("Der Hausakku speichert dann nur \u00fcbrigen Sonnenstrom und gibt ihn ab, sobald das Haus Strom braucht. Er l\u00e4dt nie aus dem Netz"
        + (istZahl(d.min_pct) && !mo ? " und leert sich bis auf " + d.min_pct + "\u00a0%" : "") + ".");
      if (!d.vergleich || s.wp !== null) li("Die W\u00e4rmepumpe verbraucht am Tag gleich viel Strom, aber gleichm\u00e4\u00dfig \u00fcber den Tag verteilt, als g\u00e4be es keine Zeitschaltung.");
      li("Autos und Ger\u00e4te bleiben, wie sie gelaufen sind. Was die App dort spart, z\u00e4hlt hier nicht mit.");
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
.ko-fuss { border-top: 1px solid var(--ko-r); padding-top: 10px; color: var(--secondary-text-color, #727272); font-size: 13px; } .ko-wie-viel summary { cursor: pointer; } .ko-wie-viel ul { margin: 6px 0 0; padding-left: 18px; } .ko-wie-viel li { margin-bottom: 4px; max-width: 640px; }
`;
    return s;
  }
}
