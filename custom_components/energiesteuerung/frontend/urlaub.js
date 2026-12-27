// Energiesteuerung -- Karte "Urlaub" (URLAUB_ALLE_V1 23.12.2026, Paket 48; Nutzer 23.12.: "Urlaub fuer alle, na klar").
// Zwei Zeiten, einmal eingetragen, gelten fuer alles, was die App plant. Darunter steht, was sie daraus macht -- aus dem Plan, nicht aus Annahmen.
// Ein Teil der Seite (kein eigenes Element): new Urlaub({ort, unter, huelle, holen, senden}). holen() -> energiesteuerung/urlaub; senden(ab, bis) -> {ok, grund};
// plan(p) nimmt den Plan der Seite entgegen (Feld urlaub). Ruft HA nie selbst, setzt nur Text. Reines ASCII: Umlaute als \u-Escapes.

export const VERSION = "URLAUB_V1";
const WOTAG = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"];

function el(tag, klasse, text) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  if (text !== undefined && text !== null) e.textContent = String(text);
  return e;
}
// "2026-12-27T16:00[:00+01:00]" -> "So, 27.12. 16:00", so wie es dasteht (Ortszeit des Hauses)
export function zeit(t) {
  const m = /^(\d{4})-(\d\d)-(\d\d)T(\d\d:\d\d)/.exec(t || "");
  return m ? WOTAG[new Date(+m[1], +m[2] - 1, +m[3]).getDay()] + ", " + m[3] + "." + m[2] + ". " + m[4] : "?";
}
const WEIT = "9999-12-31T23:59";   // ohne diese Grenze nimmt das Jahr sechs Ziffern, und wer durchtippt, landet im Jahr 202718
const grad = (v) => String(Math.round(v * 10) / 10).replace(".", ",") + "\u00a0\u00b0C";
const vor = (a, b) => String(a).slice(0, 16) < String(b).slice(0, 16);

// Was der Plan aus dem Urlaub macht -> [Saetze]. d: Antwort von HA, u: Feld urlaub des Plans oder null
const SELBST = " Stell sie vor der Abreise selbst niedriger.";
const WARUM = {
  kein: "Die App senkt deine Heizung nicht ab.",
  aus: "Die App senkt deine Heizung noch nicht ab, weil die Heizkurve bei ihr nicht eingeschaltet ist.",
  raum: "Ohne Messwert vom Raumf\u00fchler senkt die App die Heizung nicht ab, sonst k\u00f6nnte es zu kalt werden.",
};
// Was jedes Geraet tut, sagt der Plan (Angabe seiner Vorlage): ein neues Geraet steht von selbst hier
const TUT = [
  ["aus", () => "Bleibt aus, bis die App wieder aufheizt: "], ["tiefer", (u) => "H\u00e4lt nur " + grad(u.notgrenze_c || 14) + ": "], ["weniger", () => "L\u00e4dt weniger: "],
  ["selbst", () => "Regelt sich selbst, stell es am Ger\u00e4t auf Urlaub: "], ["hand", () => "Schaltet die App noch nicht, stell es selbst ab: "], ["weiter", () => "L\u00e4uft wie immer: "],
];
export function geraete(u, kopf) {
  const L = u && Array.isArray(u.geraete) ? u.geraete : [];
  const S = TUT.map(([k, f]) => [L.filter((x) => x[1] === k).map((x) => x[0]), f]).filter((x) => x[0].length).map(([n, f]) => f(u) + n.join(", ") + ".");
  return S.length ? [kopf || "Solange niemand da ist:"].concat(S) : S;
}
const warum = (h, u, weg) => h === "kein" && (u.geraete || []).some((x) => x[1] === "tiefer" || x[1] === "weniger") ? (weg ? null : "Andere Heizungen im Haus stell vor der Abreise selbst niedriger.") : WARUM[h] && WARUM[h] + (weg ? "" : SELBST);
export function saetze(d, u, lange) {
  const h = u ? u.heizung : undefined, S = [], weg = !!d.da && !(d.ab && vor(d.jetzt, d.ab)), warm = !!(u && u.wieder_ab && !vor(d.jetzt, u.wieder_ab));   // weg: schon verreist; warm: die Geraete heizen wieder
  if (!d.da) {
    S.push("Trag ein, wann niemand zu Hause ist. Es gilt f\u00fcr alles, was die App plant.");
    if (warum(h, u)) S.push(warum(h, u));
    return S.concat(geraete(u));
  }
  if (d.grund) return [d.grund + " So gilt der Urlaub nicht."];
  if (d.gilt_ab) return ["Die App plant diesen Urlaub ab " + zeit(d.gilt_ab) + " ein."];
  if (!u || !u.aktiv || String(u.bis).slice(0, 16) !== d.bis) return [lange ? "Der Plan der App rechnet noch nicht damit. Pr\u00fcf, ob die App l\u00e4uft und auf dem neuesten Stand ist." : "Der n\u00e4chste Plan rechnet damit, sp\u00e4testens in 15 Minuten."];
  if (h === "not") S.push("Im Haus ist es an der Grenze von " + grad(u.notgrenze_c) + ". Die App senkt nicht weiter ab und heizt normal.");
  else if (h && h !== "app") { if (warum(h, u, weg)) S.push(warum(h, u, weg)); }
  else if (u.absenken_ab ? !vor(u.absenken_ab, u.vorheizen_ab) : !weg && d.ab && !vor(d.ab, u.vorheizen_ab)) S.push("F\u00fcr so kurze Zeit senkt die App die Heizung nicht ab.");
  else if (u.absenken_ab && vor(d.jetzt, u.absenken_ab)) S.push("Heizung: ab " + zeit(u.absenken_ab) + " abgesenkt, voraussichtlich ab " + zeit(u.vorheizen_ab) + " heizt die App wieder vor. Es bleiben mindestens " + grad(u.notgrenze_c) + ".");
  else if (vor(d.jetzt, u.vorheizen_ab)) S.push("Die Heizung ist abgesenkt, voraussichtlich ab " + zeit(u.vorheizen_ab) + " heizt die App wieder vor. Es bleiben mindestens " + grad(u.notgrenze_c) + ".");
  else S.push("Die App heizt das Haus f\u00fcr die R\u00fcckkehr vor.");
  if (u.warm === false) S.push("Bis zur R\u00fcckkehr wird es voraussichtlich nicht ganz warm.");
  S.push("F\u00fcr die Abwesenheit rechnet die App mit weniger Stromverbrauch im Haushalt" + (u.warmwasser && u.warm !== false ? ", warmes Wasser gibt es wieder zur R\u00fcckkehr." : "."));
  const hand = (u.geraete || []).filter((x) => x[1] === "hand").map((x) => x[0]);
  if (!weg && u.wieder_ab && d.ab && !vor(d.ab, u.wieder_ab)) S.push("Die Ger\u00e4te laufen f\u00fcr so kurze Zeit wie immer.");
  else S.push(...(warm ? ["Die Ger\u00e4te laufen f\u00fcr die R\u00fcckkehr wieder wie immer."].concat(hand.length && !(d.ab && !vor(d.ab, u.wieder_ab)) ? ["Nach der R\u00fcckkehr selbst wieder einschalten: " + hand.join(", ") + "."] : []) : geraete(u, u.wieder_ab ? "Ab der Abreise, bis die App alles f\u00fcr die R\u00fcckkehr vorbereitet (voraussichtlich ab " + zeit(u.wieder_ab) + "):" : null)));
  if (weg) S.push("Kommst du fr\u00fcher zur\u00fcck, l\u00f6sch den Urlaub hier.");
  return S;
}
export function unterzeile(d) {
  if (!d.da) return "nichts eingetragen";
  return d.grund ? "gilt nicht" : d.ab && vor(d.jetzt, d.ab) ? zeit(d.ab) + " bis " + zeit(d.bis) : "bis " + zeit(d.bis);
}

export class Urlaub {
  constructor(o) { this._o = o; this._d = null; this._p = null; this._bauen(); }

  plan(p) { this._p = p && p.ok !== false && p.urlaub && typeof p.urlaub === "object" ? p.urlaub : null; this._zeigen(); }

  laden() {
    return this._o.holen().then((d) => {
      this.kann = !!(d && d.ok);   // SEITE_KOMPAKT_V1: eingetragen wird ueber das Menue; der Abschnitt steht nur da, wenn etwas eingetragen oder er gerade offen ist
      this._o.huelle.style.display = this.kann && (d.da || this._o.huelle.open) ? "" : "none";
      if (!d || !d.ok) return;
      const neu = !this._d || this._d.ab !== d.ab || this._d.bis !== d.bis;
      if (neu) this._seit = Date.now();
      this._d = d;
      this._fuellen();
      this._zeigen();
    }).catch(() => {});
  }

  // UHRZEIT_TIPPEN_V1 (Nutzer 24.12.: "ich kann hier nicht 18 tippen dann schreibt es 08"): wer value, min oder max eines Feldes setzt, in dem gerade getippt wird,
  // bricht die Eingabe nach der ersten Ziffer ab und leert ein halb ausgefuelltes Feld. Darum bleibt ein Feld unberuehrt, solange der Cursor darin steht; beim Verlassen wird nachgeholt.
  _tippt() { return this._ab.matches(":focus") || this._bis.matches(":focus"); }
  _halb(i) { return i.validity.badInput || (!!i.value && !(+i.value.slice(0, 4) >= 2000)); }   // Teile fehlen (value ist dann leer!) oder das Jahr ist erst angefangen
  _anders(k) { const i = [this._ab, this._bis][k]; return i.value !== this._voll[k] || this._halb(i); }
  _offen() { return this._anders(0) || this._anders(1); }
  _fuellen() {   // was jemand eingetippt hat, bleibt stehen; das andere Feld folgt Home Assistant
    if (this._d) [this._d.ab || "", this._d.bis || ""].forEach((v, k) => {
      const i = [this._ab, this._bis][k];
      if (i.value === v) this._voll[k] = v;
      else if (v !== this._voll[k] && !(i.matches(":focus") && this._taste) && !this._anders(k)) i.value = this._voll[k] = v;
    });
  }

  _feld(text, rolle) {
    const l = el("label", "ur-feld"), i = el("input", "");
    i.type = "datetime-local"; i.step = "900"; i.max = WEIT; i.setAttribute("data-rolle", rolle);
    i.addEventListener("input", () => { this._meldung.textContent = ""; this._zeigen(); });
    i.addEventListener("focus", () => { this._taste = false; });
    i.addEventListener("keydown", (e) => { if (e.key !== "Tab" && e.key !== "Shift") this._taste = true; });   // ohne Taste seit dem Betreten darf das Feld Home Assistant folgen
    i.addEventListener("keyup", () => this._zeigen());   // ein leeres Feld meldet halb Getipptes nicht als "input"
    i.addEventListener("blur", () => setTimeout(() => { this._fuellen(); this._zeigen(); }));   // erst wenn der Cursor im anderen Feld steht: sonst verschluckt min oder max dort den Klick (URLAUB_KLICK_V1)
    l.append(el("span", "", text), i);
    return [l, i];
  }

  _bauen() {
    const w = el("div", "ur"), z = el("div", "ur-zeile"), k = el("div", "ur-zeile");
    let a, b;
    [a, this._ab] = this._feld("Urlaub ab", "urlaub-ab"); [b, this._bis] = this._feld("Urlaub bis", "urlaub-bis");
    this._voll = ["", ""];
    this._speichern = el("button", "ur-haupt", "Speichern"); this._speichern.type = "button"; this._speichern.setAttribute("data-rolle", "urlaub-speichern");
    this._weg = el("button", "", "Urlaub l\u00f6schen"); this._weg.type = "button"; this._weg.setAttribute("data-rolle", "urlaub-loeschen");
    this._speichern.addEventListener("click", () => {
      const halb = [[this._ab, "Urlaub ab"], [this._bis, "Urlaub bis"]].filter(([i]) => this._halb(i)).map(([, n]) => "\u201e" + n + "\u201c");
      if (halb.length) this._meldung.textContent = halb.join(" und ") + (halb.length > 1 ? " sind" : " ist") + " noch nicht vollst\u00e4ndig, oder den Tag gibt es nicht.";
      else this._senden(this._ab.value || null, this._bis.value || null);
    });
    this._weg.addEventListener("click", () => this._senden(null, null));
    this._meldung = el("div", "ur-meldung", ""); this._meldung.setAttribute("role", "alert");
    this._text = el("div", "ur-text"); this._text.setAttribute("data-rolle", "urlaub-text");
    z.append(a, b); k.append(this._speichern, this._weg);
    w.append(this._stil(), z, k, this._meldung, this._text);
    this._o.ort.replaceChildren(w);
  }

  _senden(ab, bis) {
    this._speichern.disabled = this._weg.disabled = true; this._meldung.textContent = "";
    const F = [this._ab, this._bis], davor = F.map((i) => i.value);
    return this._o.senden(ab, bis).then((r) => {
      if (!r || !r.ok) { this._meldung.textContent = (r && r.grund) || "Nicht gespeichert. Bitte noch einmal versuchen."; return null; }
      if (!ab && !bis) F.forEach((i, k) => { if (i.value === davor[k]) { i.value = ""; this._voll[k] = ""; } });   // was seit dem Absenden neu eingetippt wurde, bleibt
      [ab || "", bis || ""].forEach((v, k) => { if (F[k].value === v || this._anders(k)) this._voll[k] = v; });
      this._d = null;   // gespeichert: ab jetzt gilt, was Home Assistant zeigt
      return this.laden();
    }).catch(() => { this._meldung.textContent = "Nicht gespeichert. Bitte noch einmal versuchen."; }).then(() => { this._speichern.disabled = this._weg.disabled = false; this._zeigen(); });
  }

  _zeigen() {
    const d = this._d;
    if (!d) return;
    this._o.unter.textContent = unterzeile(d);
    this._speichern.style.display = this._offen() ? "" : "none";
    this._weg.style.display = d.da ? "" : "none";
    if (!this._tippt()) for (const [i, k, w] of [[this._ab, "max", (!this._halb(this._bis) && this._bis.value) || WEIT], [this._bis, "min", this._halb(this._ab) ? "" : this._ab.value]]) if (!this._halb(i) && i[k] !== w) i[k] = w;
    this._text.replaceChildren(...saetze(d, this._p, Date.now() - this._seit > 20 * 60000).map((t) => el("p", "", t)));
  }

  _stil() {
    const s = document.createElement("style");
    s.textContent = `
.ur { font-size: 14px; } .ur-zeile { display: flex; flex-wrap: wrap; gap: 10px; margin: 2px 0 10px; } .ur-feld { flex: 1 1 200px; min-width: 0; display: flex; flex-direction: column; gap: 4px; font-size: 13px; }
.ur-feld input { font: inherit; font-size: 16px; min-height: 40px; box-sizing: border-box; width: 100%; padding: 4px 10px; border: 1px solid var(--divider-color, rgba(0,0,0,.2)); border-radius: 8px; background: var(--card-background-color, #fff); color: var(--primary-text-color, #1f2933); }
.ur button { font: inherit; min-height: 40px; padding: 4px 16px; border: 1px solid var(--divider-color, rgba(0,0,0,.2)); border-radius: 8px; background: none; color: var(--primary-text-color, #1f2933); cursor: pointer; }
.ur button.ur-haupt { background: var(--primary-color, #0288d1); border-color: var(--primary-color, #0288d1); color: var(--text-primary-color, #fff); } .ur button:disabled { opacity: .5; cursor: default; }
.ur button:focus-visible, .ur input:focus-visible { outline: 2px solid var(--primary-color, #0288d1); outline-offset: 1px; }
.ur-meldung:not(:empty) { margin: 0 0 8px; color: var(--error-color, #b3261e); } .ur-text p { margin: 0 0 6px; }
`;
    return s;
  }
}
