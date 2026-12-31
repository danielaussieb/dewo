// Energiesteuerung -- ZEITFELD_V1 (31.12.2026): Datum und Uhrzeit als zwei Felder nebeneinander. Rueckmeldung aus dem zweiten Haus: "Hier waere eigentlich ein Kalender schoener".
// Grund: fuer ein gemeinsames Feld (datetime-local) oeffnet Android fest eingebaut ein Drehrad fuer alles zusammen; fuer ein Datum allein den Kalender, fuer eine Uhrzeit allein die Uhr
// (Chromium, InputDialogContainer.java). Darum hier nie wieder datetime-local (zeitfeld_waechter in integration_gate.py).
// new Zeitfeld(text, rolle): .ort (haengt die Karte ein), .value "JJJJ-MM-TTThh:mm" oder "" wie bei einem Feld, .min/.max ebenso (begrenzen den Tag). Setzt nur Text. Reines ASCII.

export const VERSION = "ZEITFELD_V1";
const WEIT = "9999-12-31T23:59";   // ohne diese Grenze nimmt das Jahr sechs Ziffern, und wer durchtippt, landet im Jahr 202718
const JAHR_HINTEN = /2001$/.test(new Date(2001, 10, 22).toLocaleDateString());   // TT.MM.JJJJ: nach dem Jahr ist das Datum fertig

export class Zeitfeld {
  constructor(text, rolle) {
    this.ort = document.createElement("div"); this.ort.className = "zf"; this.ort.setAttribute("role", "group"); this.ort.setAttribute("aria-label", text);
    const s = document.createElement("span"), z = document.createElement("div"), st = document.createElement("style");
    s.textContent = text; z.className = "zf-zeile";
    st.textContent = `
.zf { flex: 1 1 250px; min-width: 0; display: flex; flex-direction: column; gap: 4px; font-size: 13px; } .zf-zeile { display: flex; gap: 6px; }
.zf input { font: inherit; font-size: 16px; min-height: 40px; box-sizing: border-box; min-width: 0; margin: 0; padding: 4px 8px; border: 1px solid var(--divider-color, rgba(0,0,0,.2)); border-radius: 8px; background: var(--card-background-color, #fff); color: var(--primary-text-color, #1f2933); }
.zf input[type=date] { flex: 3 1 0; } .zf input[type=time] { flex: 2 1 0; } .zf input:focus-visible { outline: 2px solid var(--primary-color, #0288d1); outline-offset: 1px; }
`;
    [this.tag, this.uhr] = [["date", "", "Datum"], ["time", "-uhr", "Uhrzeit"]].map(([typ, r, n]) => {
      const i = document.createElement("input");
      i.type = typ; i.setAttribute("data-rolle", rolle + r); i.setAttribute("aria-label", text + ", " + n);
      return i;
    });
    this.uhr.step = "900"; this.max = WEIT; this.min = "";
    // Wer alles am Stueck tippt (301220261815), kommt nach der letzten Ziffer des Jahres von selbst zur Uhrzeit
    let jahr = 0, ziffer = false;
    this.tag.addEventListener("focus", () => { jahr = +this.tag.value.slice(0, 4); ziffer = false; });
    this.tag.addEventListener("keydown", (e) => { ziffer = /^\d$/.test(e.key); });
    this.tag.addEventListener("input", () => { const j = +this.tag.value.slice(0, 4), fertig = JAHR_HINTEN && ziffer && jahr > 0 && jahr < 2000 && j >= 2000; if (j) jahr = j; if (fertig) this.uhr.focus(); });   // nur nach einem angefangenen Jahr (0002, 0020, 0202, 2026): ein Datum kann auch durch die erste Ziffer von Tag oder Monat wieder gueltig werden
    z.append(this.tag, this.uhr); this.ort.append(st, s, z);
  }

  get value() { return this.tag.value && this.uhr.value ? this.tag.value + "T" + this.uhr.value.slice(0, 5) : ""; }
  set value(v) { [this.tag.value, this.uhr.value] = v ? [v.slice(0, 10), v.slice(11, 16)] : ["", ""]; }
  get min() { return this._min; }
  set min(v) { this._min = v; this.tag.min = v.slice(0, 10); }
  get max() { return this._max; }
  set max(v) { this._max = v; this.tag.max = v.slice(0, 10); }
  get fokus() { return this.tag.matches(":focus") || this.uhr.matches(":focus"); }
  // Teile fehlen (value eines Feldes ist dann leer!) oder das Jahr ist erst angefangen
  get halb() { return this.tag.validity.badInput || this.uhr.validity.badInput || !this.tag.value !== !this.uhr.value || (!!this.tag.value && !(+this.tag.value.slice(0, 4) >= 2000)); }
  // was genau noch fehlt, in Worten; "" wenn beides da oder ein Feld nur angefangen ist
  get fehlt() { return this.tag.validity.badInput || this.uhr.validity.badInput ? "" : this.tag.value && !this.uhr.value ? "die Uhrzeit" : !this.tag.value && this.uhr.value ? "das Datum. Soll hier nichts stehen, leer auch die Uhrzeit" : ""; }
}
