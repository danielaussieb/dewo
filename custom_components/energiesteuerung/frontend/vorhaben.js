// Energiesteuerung -- Karten "Gro\u00dfer Verbrauch geplant" und "Kein Holz bis" (VORHABEN_V1 28.12.2026; Nutzer 28.12.: "Ja, fuer jedes Haus").
// Teile der Seite wie urlaub.js: new Verbrauch/HolzPause({ort, unter, huelle, senden, neu}). daten(d) nimmt den Teil aus energiesteuerung/vorhaben, plan(p) den Plan der Seite
// (Felder verbrauch, holzpause); senden(...) -> {ok, grund}; neu() laedt danach nach. Ruft HA nie selbst, setzt nur Text. Die Felder sind reine Eingabe: was gilt, steht als
// Liste darueber, darum schreibt hier nie jemand in ein Feld, in dem gerade getippt wird (UHRZEIT_TIPPEN_V1). Reines ASCII: Umlaute als \u-Escapes.

export const VERSION = "VORHABEN_V1";
const WEIT = "9999-12-31T23:59";
const PLAN_H = 48;   // so weit reicht der Plan der App

function el(tag, klasse, text) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  if (text !== undefined && text !== null) e.textContent = String(text);
  return e;
}
const WOTAG = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"];
const zeit = (t) => { const m = /^(\d{4})-(\d\d)-(\d\d)T(\d\d:\d\d)/.exec(t || ""); return m ? WOTAG[new Date(+m[1], +m[2] - 1, +m[3]).getDay()] + ", " + m[3] + "." + m[2] + ". " + m[4] : "?"; };   // wie in urlaub.js
const komma = (v, n) => String(Math.round(v * 10 ** n) / 10 ** n).replace(".", ",");
const min = (t) => Date.UTC(+t.slice(0, 4), +t.slice(5, 7) - 1, +t.slice(8, 10), +t.slice(11, 13), +t.slice(14, 16)) / 60000;   // Unterschiede in Ortszeit; eine Stunde Umstellung stoert hier nicht
export const spanne = (x) => zeit(x.ab) + " bis " + (x.ab.slice(0, 10) === x.bis.slice(0, 10) ? x.bis.slice(11, 16) : zeit(x.bis));

// Was der Plan aus einem Eintrag macht. x: Eintrag, d: Teil last, jetzt: Ortszeit, P: Feld verbrauch des Plans ([[ab, bis, kW, kWh im Plan], ...]) oder null
export function wirkung(x, jetzt, P, lange) {
  if (min(x.ab) - min(jetzt) >= PLAN_H * 60) return "Der Plan reicht zwei Tage weit. Er rechnet damit, sobald der Beginn n\u00e4her r\u00fcckt.";
  const p = (Array.isArray(P) ? P : []).find((y) => String(y[1]).slice(0, 16) === x.bis && Math.abs(y[2] - x.kw) < 0.01 && (x.laeuft || String(y[0]).slice(0, 16) === x.ab));
  if (!p) return lange ? "Der Plan der App rechnet noch nicht damit. Pr\u00fcf, ob die App l\u00e4uft und auf dem neuesten Stand ist." : "Der n\u00e4chste Plan rechnet damit, sp\u00e4testens in 15 Minuten.";
  return "Im Plan mit " + komma(p[3], 1) + "\u00a0kWh" + (p[4] ? ", die Ladung des angesteckten Autos ist schon abgezogen." : ".");
}
const HOLZ_GILT = " plant die App keine Holzf\u00fcllung. Reicht die Sonne nicht und gibt es eine W\u00e4rmepumpe, darf sie Strom aus dem Netz nehmen, auch wenn sie das sonst nicht darf. Schafft sie es nicht allein, steht es hier, sobald der Plan damit rechnet.";
export function holzSaetze(d, jetzt, w, lange) {
  if (!d.da) return ["Trag ein, bis wann niemand Holz nachlegt, etwa bei Krankheit oder wenn das Holz aus ist. So lange" + HOLZ_GILT];
  if (d.grund) return [d.grund + " So gilt die Pause nicht."];
  if (!w || !w.aktiv || String(w.bis).slice(0, 16) !== d.bis) return lange ? ["Der Plan der App rechnet noch nicht damit. Pr\u00fcf, ob die App l\u00e4uft und auf dem neuesten Stand ist."] : ["Der n\u00e4chste Plan rechnet damit, sp\u00e4testens in 15 Minuten.", "Bis " + zeit(d.bis) + HOLZ_GILT];
  const S = ["Bis " + zeit(d.bis) + " plant die App kein Holz."];
  if (w.wp === false) S.push("Eine W\u00e4rmepumpe, die einspringen kann, gibt es hier nicht. Ohne andere Heizung wird es k\u00fchler.");
  else S.push(w.kwh_48h > 0.05 ? "Die W\u00e4rmepumpe nimmt daf\u00fcr in den n\u00e4chsten zwei Tagen voraussichtlich " + komma(w.kwh_48h, 1) + "\u00a0kWh aus dem Netz." : "In den n\u00e4chsten zwei Tagen reicht es voraussichtlich ohne Strom aus dem Netz.");
  if (w.reicht === false && w.wp !== false) S.push("Sie schafft es voraussichtlich nicht allein" + (w.luecke_ab ? " (ab " + w.luecke_ab + " Uhr)" : "") + ". Leg dann doch Holz nach oder rechne mit einem k\u00fchleren Haus.");
  return S;
}

class Karte {
  constructor(o) { this._o = o; this._d = null; this._p = null; this._seit = Date.now(); this._bauen(); }

  daten(d, jetzt) {
    this.kann = !!d;
    const da = this.kann && this._hat(d);
    this._o.huelle.style.display = this.kann && (da || this._o.huelle.open) ? "" : "none";   // wie der Urlaub: sonst nur ueber das Menue
    if (!d) return;
    if (this._d && JSON.stringify(this._d) !== JSON.stringify(d)) this._seit = Date.now();
    this._d = d; this._jetzt = jetzt;
    this._zeigen();
  }
  plan(p) { this._p = p && p.ok !== false ? p : null; if (this._d) this._zeigen(); }
  _lange() { return Date.now() - this._seit > 20 * 60000; }

  _zeitfeld(text, rolle) {
    const l = el("label", "vh-feld"), i = el("input", "");
    i.type = "datetime-local"; i.step = "900"; i.max = WEIT; i.setAttribute("data-rolle", rolle);
    l.append(el("span", "", text), i);
    return [l, i];
  }
  _knopf(text, rolle, los, haupt) {
    const b = el("button", haupt ? "vh-haupt" : "", text);
    b.type = "button"; b.setAttribute("data-rolle", rolle); b.addEventListener("click", los);
    return b;
  }
  _halb(i) { return i.validity.badInput || (!!i.value && !(+i.value.slice(0, 4) >= 2000)); }
  _rahmen() {
    this._w = el("div", "vh"); this._meldung = el("div", "vh-meldung", ""); this._meldung.setAttribute("role", "alert");
    this._w.append(this._stil());
    this._o.ort.replaceChildren(this._w);
  }
  _los(los, danach) {   // ein Auftrag nach dem anderen; die Meldung steht bis zum naechsten
    if (this._laeuft) return Promise.resolve();
    this._laeuft = true; this._meldung.textContent = "";
    this._w.querySelectorAll("button").forEach((b) => { b.disabled = true; });
    return los().then((r) => {
      if (!r || !r.ok) { this._meldung.textContent = (r && r.grund) || "Nicht gespeichert. Bitte noch einmal versuchen."; return null; }
      danach();
      return this._o.neu();
    }).catch(() => { this._meldung.textContent = "Nicht gespeichert. Bitte noch einmal versuchen."; })
      .then(() => { this._laeuft = false; this._w.querySelectorAll("button").forEach((b) => { b.disabled = false; }); });
  }
  _stil() {
    const s = document.createElement("style");
    s.textContent = `
.vh { font-size: 14px; } .vh p { margin: 0 0 8px; } .vh-zeile { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 10px; margin: 2px 0 10px; } .vh-feld { flex: 1 1 200px; min-width: 0; display: flex; flex-direction: column; gap: 4px; font-size: 13px; }
.vh-feld.vh-schmal { flex: 0 1 130px; }
.vh-feld input { font: inherit; font-size: 16px; min-height: 40px; box-sizing: border-box; width: 100%; padding: 4px 10px; border: 1px solid var(--divider-color, rgba(0,0,0,.2)); border-radius: 8px; background: var(--card-background-color, #fff); color: var(--primary-text-color, #1f2933); }
.vh button { font: inherit; min-height: 40px; padding: 4px 16px; border: 1px solid var(--divider-color, rgba(0,0,0,.2)); border-radius: 8px; background: none; color: var(--primary-text-color, #1f2933); cursor: pointer; }
.vh .vh-haupt { background: var(--primary-color, #0288d1); border-color: var(--primary-color, #0288d1); color: var(--text-primary-color, #fff); } .vh button:disabled { opacity: .5; cursor: default; }
.vh button:focus-visible, .vh input:focus-visible { outline: 2px solid var(--primary-color, #0288d1); outline-offset: 1px; }
.vh-ein { display: flex; gap: 10px; align-items: center; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid var(--divider-color, rgba(0,0,0,.12)); } .vh-ein > div { min-width: 0; } .vh-ein button { flex: none; } .vh-liste:not(:empty) { margin-bottom: 12px; }
.vh-klein { font-size: 13px; color: var(--secondary-text-color, #5f6b76); } .vh-meldung:not(:empty) { margin: 0 0 8px; color: var(--error-color, #b3261e); }
`;
    return s;
  }
}

export class Verbrauch extends Karte {
  _hat(d) { return d.eintraege.length > 0; }
  _bauen() {
    this._rahmen();
    const z = el("div", "vh-zeile"), k = el("div", "vh-zeile"), l = el("label", "vh-feld vh-schmal");
    let a, b;
    [a, this._ab] = this._zeitfeld("Beginn", "verbrauch-ab"); [b, this._bis] = this._zeitfeld("Ende", "verbrauch-bis");
    this._kw = el("input", ""); this._kw.type = "text"; this._kw.inputMode = "decimal"; this._kw.setAttribute("data-rolle", "verbrauch-kw"); this._kw.setAttribute("autocomplete", "off");   // Text: "3,5" geht in jeder Sprache des Browsers
    l.append(el("span", "", "Leistung in kW"), this._kw);
    z.append(a, b, l);
    k.append(this._knopf("Eintragen", "verbrauch-speichern", () => this._eintragen(), true));
    this._liste = el("div", "vh-liste"); this._liste.setAttribute("data-rolle", "verbrauch-liste");
    this._w.append(el("p", "", "Steht etwas an, das viel Strom braucht und das die App nicht kennen kann, etwa ein Auto zu Besuch, ein Heizl\u00fcfter oder ein langer Backtag? Sie rechnet den Strom f\u00fcr diese Zeit mit ein. Deine eigenen Autos und Ger\u00e4te, die in der App eingerichtet sind, tr\u00e4gst du hier nicht ein, sonst z\u00e4hlen sie doppelt."),
      this._liste, z, el("p", "vh-klein", "Zum Sch\u00e4tzen: Backofen 2 bis 3 kW, Auto an der Steckdose 2 kW, Sauna 6 bis 9 kW, Auto an der Wallbox meist 11 kW."), this._meldung, k);
  }
  _eintragen() {
    if (this._halb(this._ab) || this._halb(this._bis) || !this._ab.value || !this._bis.value) { this._meldung.textContent = "Bitte Beginn und Ende vollst\u00e4ndig eintragen."; return; }
    const t = this._kw.value.trim().replace(/\s*kw$/i, "").replace(",", ".");
    if (!/^\d+(\.\d+)?$/.test(t)) { this._meldung.textContent = "Bitte die Leistung als Zahl eintragen, zum Beispiel 3,5."; return; }
    this._los(() => this._o.senden({ ab: this._ab.value, bis: this._bis.value, kw: +t }), () => { this._ab.value = this._bis.value = this._kw.value = ""; });
  }
  _zeigen() {
    const L = this._d.eintraege;
    this._o.unter.textContent = !L.length ? "nichts eingetragen" : this._d.grund ? "gilt nicht" : L[0].laeuft ? "l\u00e4uft bis " + zeit(L[0].bis) : L.length > 1 ? L.length + " eingetragen" : zeit(L[0].ab);
    this._liste.replaceChildren(...(this._d.grund ? [el("p", "vh-meldung", this._d.grund + " So gilt der Eintrag nicht.")] : []), ...L.map((x) => {
      const z = el("div", "vh-ein"), t = el("div", "");
      t.append(el("b", "", spanne(x)), el("div", "", komma(x.kw, 2) + "\u00a0kW, zusammen " + komma(x.kw * (min(x.bis) - min(x.ab)) / 60, 1) + "\u00a0kWh"));
      if (!this._d.grund) t.append(el("div", "vh-klein", wirkung(x, this._jetzt, this._p && this._p.verbrauch, this._lange())));
      const b = this._knopf(x.laeuft ? "Beenden" : "L\u00f6schen", "verbrauch-loeschen", () => this._los(() => this._o.senden({ ab: x.ab, bis: x.bis, kw: x.kw, weg: true }), () => {}));
      b.setAttribute("aria-label", b.textContent + ": " + spanne(x));
      b.disabled = !!this._laeuft;
      z.append(t, b);
      return z;
    }));
  }
}

export class HolzPause extends Karte {
  _hat(d) { return !!d.da; }
  _bauen() {
    this._rahmen();
    const z = el("div", "vh-zeile");
    let a;
    [a, this._bis] = this._zeitfeld("Kein Holz bis", "holz-bis");
    this._speichern = this._knopf("Speichern", "holz-speichern", () => {
      if (this._halb(this._bis) || !this._bis.value) { this._meldung.textContent = "Bitte Tag und Uhrzeit vollst\u00e4ndig eintragen."; return; }
      this._los(() => this._o.senden(this._bis.value), () => { this._bis.value = ""; });
    }, true);
    this._weg = this._knopf("Ab sofort wieder Holz", "holz-loeschen", () => this._los(() => this._o.senden(null), () => {}));
    this._text = el("div", ""); this._text.setAttribute("data-rolle", "holz-text");
    z.append(a, this._speichern, this._weg);
    this._w.append(this._text, z, this._meldung);
  }
  _zeigen() {
    const d = this._d;
    this._o.unter.textContent = !d.da ? "nichts eingetragen" : d.grund ? "gilt nicht" : "bis " + zeit(d.bis);
    this._weg.style.display = d.da ? "" : "none";
    this._speichern.textContent = d.da ? "Zeit \u00e4ndern" : "Speichern";
    this._text.replaceChildren(...holzSaetze(d, this._jetzt, this._p && this._p.holzpause, this._lange()).map((t) => el("p", "", t)));
  }
}
