// Energiesteuerung -- "Was die App gelernt hat" (LERNKARTE_V1 22.12.2026; Nutzer 22.12.: sehen, was gelernt wurde, woraus und was es bewirkt, "mit moeglichst
// wenig Text"; einen Tag oder ein Geraet ausnehmen und das zuruecknehmen). Je Gelerntem eine Zeile mit kleinem Bild; angetippt: Gelernt, Woraus, Wirkung.
// Ein Teil der Seite (kein eigenes Element): new Gelerntes({ort, unter, huelle, holen, senden, admin, hass, verlauf}). holen() -> Antwort von energiesteuerung/lernen,
// senden(art, name, an, wert) -> {ok, grund}; wert = die Zahl, die beim Ja auf dem Knopf stand. verlauf(ids, von, bis) -> Stundenmittel je Sensor, hass() nur fuer Einheiten und Zeitzone. Ruft HA nie selbst, setzt nur Text (Namen kommen vom Standort). Reines ASCII: Umlaute als \u-Escapes.

export const VERSION = "LERNKARTE_V7";   // V7 (29.12.2026): oben steht, was dem Plan fehlt (WAS_FEHLT_V1). V6 (27.12.2026): ein angetippter Tag zeigt seine Stunden und Geraete, ein Fragezeichen erklaert die Farben (TAG_STUNDEN_V1). V5 (26.12.2026): scheitert ein Lerner, steht es hier; die Liste "Lernen" unter "Fuer Fachleute" ist weg (LERNEN_GESCHEITERT_V1). V4: die angegebene Akkugroesse passt nicht zur Messung (AKKU_GEGENPROBE_V1). V3: Plan gegen Messung (ZEUGNIS_V1), Lernen anhalten, einzeln und ganz (LERN_AUS_V1). V2: Heizbedarf mit Vorschlag (HEIZ_LERNER_V1)
const KEINE_ANTWORT = "Home Assistant hat nicht geantwortet. Bitte gleich noch einmal versuchen.";   // ROHFEHLER_V1 (Paket 56): nie ein roher Fehlertext auf der Seite
const TAG_MS = 86400000, HOCH_TAGE = 7, AUS_TAGE = 60;   // so lange steht ein auffaelliger Tag im Kopf; so weit zurueck laesst sich ein Tag ausnehmen (App)
const FARBE = ["#0f9b7a", "#8a74e0", "#d14d86", "#8f8a1a"], WEITERE = "#a9afb6", REST = "#656c74";   // hell und dunkel geprueft (auch Farbsehschwaeche); Blau und Orange sind auf der Karte schon vergeben
const TAGE_NEU_MS = 3600000, AB_KWH = 0.05;
const NS = "http://www.w3.org/2000/svg";
const NAME = { zeugnis: "Plan und Messung", netz: "Netzbezug", netz_ohne_auto: "Netzbezug ohne Auto", verbrauch: "Hausverbrauch", geraete: "Haushaltsger\u00e4te", sonne: "Sonnenstrom", akku: "Hausakku", wp: "W\u00e4rmepumpe", puffer: "Puffer", heizbedarf: "Heizbedarf", haus: "Haus" };
const EINHEIT = { sonne: "\u00a0%", akku: "\u00a0kWh", wp: "\u00a0kWh W\u00e4rme", puffer: "\u00a0kWh", heizbedarf: "\u00a0kWh im Jahr", haus: "\u00a0\u00b0C" };
const STELLEN = { sonne: 0, akku: 1, wp: 1, puffer: 0, haus: 1 };
const WOTAG = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"];

const LERNER = { entlade_faktor: "Hausakku", satt_ruecklauf_c: "Puffer", satt_unten_c: "Puffer", satt_puffer_kwh: "Puffer", platz_faktor: "Puffer", puffer_morgen: "Puffer", k_steh_kwh_h_k: "Heizkreis",
  hk_haus_nacht_kwh_h: "Heizkreis", ng_kreis_kwh_h: "Heizkreis", haushalt: "Haushaltsger\u00e4te", profile: "Haushaltsger\u00e4te", haushalt_abw_kwh: "Hausverbrauch", last_nachlauf: "Hausverbrauch", buchung: "Hausverbrauch",
  guetegrad: "W\u00e4rmepumpe", wp_strom: "W\u00e4rmepumpe", haus_kw_k: "Haus", raum_tau_h: "Haus", urlaub: "Urlaub", heizbedarf: "Heizbedarf", zeugnis: "Plan und Messung", kosten: "Stromkosten", ladeziel: "Auto" };

function el(tag, klasse, text) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  if (text !== undefined && text !== null) e.textContent = String(text);
  return e;
}
function svg(tag, attr) {
  const e = document.createElementNS(NS, tag);
  for (const k of Object.keys(attr)) e.setAttribute(k, attr[k]);
  return e;
}
function zahl(v, n) { return typeof v === "number" && isFinite(v) ? v.toFixed(n).replace(".", ",") : "?"; }
function datum(d) { return new Date(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8, 10)); }   // "2026-12-22" -> Mitternacht der Ortszeit
function kurz(d) { return WOTAG[datum(d).getDay()] + " " + d.slice(8, 10) + "." + d.slice(5, 7) + "."; }
export function vor(d, jetzt) {   // Tag -> "heute" | "gestern" | "vor 5 Tagen"
  const j = new Date(jetzt), n = Math.round((new Date(j.getFullYear(), j.getMonth(), j.getDate()) - datum(d)) / TAG_MS);
  return n <= 0 ? "heute" : n === 1 ? "gestern" : "vor " + n + " Tagen";
}
function alter(d, jetzt) { return Math.round((jetzt - datum(d)) / TAG_MS - 0.5); }
function takt(t) { return t < 1.5 ? "jeden Tag" : "alle " + Math.round(t) + " Tage"; }
function rund(w) { return typeof w === "number" && isFinite(w) ? String(Math.round(w)).replace(/\B(?=(\d{3})+$)/g, ".") : "?"; }   // 17200 -> 17.200
function wert(id, w, k) {
  if (k && kw(k)) return zahl(w, 1) + "\u00a0kW";
  if (id === "heizbedarf") return rund(w) + EINHEIT[id];
  return zahl(id === "sonne" ? w * 100 : w, STELLEN[id] === undefined ? 1 : STELLEN[id]) + (EINHEIT[id] || "");
}

function kw(k) { return k.id === "wp" && !!k.angabe; }   // WP_GEGENPROBE_V1: die Zeile zeigt dann kW Strom statt W\u00e4rme je kWh

// eine Karte der App -> der Satz ihrer Zeile
export function satz(k) {
  switch (k.id) {
    case "verbrauch": return k.werktag === null || k.wochenende === null ? zahl(k.werktag === null ? k.wochenende : k.werktag, 1) + " kWh am Tag"
      : zahl(k.werktag, 1) + " kWh am Werktag, " + zahl(k.wochenende, 1) + " am Wochenende";
    case "geraete": {
      const n = k.geraete.filter((g) => g.zustand === "laeuft").length, p = k.geraete.filter((g) => g.zustand === "pause" || g.zustand === "aus").map((g) => g.name);
      return (n === 0 ? "keins eingeplant" : n === 1 ? "1 Ger\u00e4t eingeplant" : n + " Ger\u00e4te eingeplant") + (p.length === 1 ? ", " + p[0] + " nicht" : p.length ? ", " + p.length + " nicht" : "");
    }
    case "sonne": return k.anteil >= 0.995 ? "liefert so viel wie vorhergesagt" : "liefert " + zahl(k.anteil * 100, 0) + " % der Vorhersage";
    case "akku": return k.angabe ? "gibt gemessen rund " + zahl(k.gemessen, 1) + " kWh her, eingetragen sind " + zahl(k.von, 1) : "voll geladen kommen " + zahl(k.wert, 1) + " von " + zahl(k.von, 1) + "\u00a0kWh heraus";
    case "wp": return k.angabe ? "zieht an kalten Tagen " + (k.angabe === "zu_gross" ? "auch in den st\u00e4rksten Stunden meist nur rund " : "fast immer mehr als rund ") + zahl(k.gemessen, 1) + " kW Strom, " + (k.angenommen ? "gerechnet wird mit " : "eingetragen sind ") + zahl(k.von, 1) : "1 kWh Strom macht " + zahl(k.wert, 1) + "\u00a0kWh W\u00e4rme";
    case "puffer": return "voll bei " + zahl(k.wert, 0) + " kWh";
    case "heizbedarf": return "rund " + rund(k.wert) + " kWh W\u00e4rme im Jahr" + (k.angenommen ? ", gemessen" : k.geschaetzt ? ", gesch\u00e4tzt" : ", wie angegeben");
    case "zeugnis": {
      const w = k.werte.find((x) => x.id === "netz") || k.werte[0];
      return zeugnisName(w) + " an " + w.n + " Tagen im Mittel " + zahl(w.fehler, 1) + "\u00a0kWh daneben";
    }
    case "haus": return "k\u00fchlt ohne Heizung nachts etwa " + zahl(k.wert, 1) + "\u00a0\u00b0C ab";
    default: return "";
  }
}
export function zeugnisName(w) { return NAME[w.id === "netz" && w.ohne_auto ? "netz_ohne_auto" : w.id]; }   // wann das Auto laedt, plant evcc oder der Mensch: die App zieht es ab
// angehalten: womit der Plan jetzt rechnet; "" = die App sagt es nicht
export function imPlan(k) {
  switch (k.id) {
    case "sonne": return "die reine Vorhersage";
    case "akku": return k.im_plan ? zahl(k.im_plan, 1) + " von " + zahl(k.von, 1) + "\u00a0kWh" : "";
    case "wp": return k.im_plan ? zahl(k.im_plan, 1) + "\u00a0kWh W\u00e4rme aus 1 kWh Strom" : "";
    case "puffer": return k.im_plan ? "voll bei " + zahl(k.im_plan, 0) + "\u00a0kWh" : "";
    default: return "ein vorsichtiger fester Wert";
  }
}
// ein Wert des Zeugnisses -> wohin der Plan meist danebenlag
export function richtung(w) { return Math.abs(w.schief) < 0.5 * w.fehler || w.fehler < 0.05 ? "mal mehr, mal weniger" : w.schief > 0 ? "zu viel geplant" : "zu wenig geplant"; }
// PV_SCHATTEN_V1: [[Stunde, Anteil weniger]] -> ein Satz; da nur, solange der Plan damit rechnet
export function schatten(k) {
  const L = Array.isArray(k.schatten) ? k.schatten : [], T = [];
  L.forEach(([h]) => { const l = T[T.length - 1]; if (l && l[1] === h) l[1] = h + 1; else T.push([h, h + 1]); });
  return T.length ? " Von " + T.map(([a, b]) => a + " bis " + b).join(" und von ") + " Uhr plant sie weniger ein: Dort kam zuletzt deutlich weniger an als vorhergesagt, meist ist das Schatten auf den Modulen." : "";
}
function wirkung(k) {
  switch (k.id) {
    case "verbrauch": return k.plan_24h === null || k.plan_24h === undefined ? "" : "Der Plan rechnet f\u00fcr die n\u00e4chsten 24 Stunden mit " + zahl(k.plan_24h, 1) + " kWh.";
    case "sonne": return "Sagt die Vorhersage f\u00fcr morgen 10 kWh, plant die App mit " + zahl(k.anteil * 10, 1) + "." + schatten(k);
    case "akku": return k.angabe ? "Der Plan rechnet mit " + zahl(k.im_plan || k.wert, 1) + " kWh, also mit " + (k.angabe === "zu_gross" ? "mehr" : "weniger") + ", als der Akku hergibt." : "Aus 10 kWh im Akku plant die App " + zahl((10 * k.wert) / k.von, 1) + " kWh f\u00fcrs Haus ein.";
    case "wp": return k.angabe ? "Passt die Messung, plant die App sie mit " + (k.angabe === "zu_gross" ? "zu viel" : "zu wenig") + " Strom ein." : "So viel Strom plant die App f\u00fcr W\u00e4rme ein (bei " + zahl(k.bei_c, 0) + " \u00b0C im Puffer" + (k.quelle_c === undefined ? "" : " und " + zahl(k.quelle_c, 1) + " \u00b0C drau\u00dfen oder im Boden") + "; ist es k\u00e4lter, braucht sie mehr).";
    case "puffer": return "Die W\u00e4rmepumpe l\u00e4dt den Puffer h\u00f6chstens bis " + zahl(k.grenze || k.wert, 0) + " kWh" + (k.grenze ? ", so ist es eingestellt." : ".");
    case "heizbedarf": return "Bei 0\u00a0\u00b0C drau\u00dfen plant die App " + rund(k.tag_0c) + " kWh W\u00e4rme am Tag ein.";
    case "haus": return "Z\u00e4hlt, wenn die Heizung pausiert, etwa im Urlaub (Beispiel: au\u00dfen 5 \u00b0C, 10 Stunden).";
    default: return "";
  }
}
// wie weit das Messen des Heizbedarfs ist, ein Satz
export function heizstand(k) {
  if (k.zustand === "aus") return "Die App lernt diesen Wert nicht.";
  if (k.zustand === "ausgesetzt") return "Das Lernen dieses Werts ruht, weil er geschadet hat.";
  if (k.sperre_bis) return "Der Z\u00e4hler sprang pl\u00f6tzlich. Bis " + kurz(k.sperre_bis) + " gilt die Angabe. Bitte pr\u00fcfe ihn.";
  if (k.vorschlag) return "Gemessen an den letzten kalten Tagen. Nimm es nicht an, wenn du nebenbei mit einem Ofen heizt.";
  if (k.angenommen) return "Diesen Wert hast Du angenommen.";
  if (k.fehlen) return "Noch " + k.fehlen + (k.fehlen === 1 ? " kalter Tag" : " kalte Tage") + ", dann vergleicht die App ihre Messung damit.";
  return k.messwert && Math.abs(k.messwert / k.wert - 1) > 0.12 ? "Die Messung ist noch nicht eindeutig." : "Die Messung passt dazu.";
}
export function auffaellig(karten, jetzt) {   // Tage, die der Mensch ansehen sollte
  const v = (karten || []).find((k) => k.id === "verbrauch");
  return v ? v.tage.filter((t) => t.hoch && alter(t.d, jetzt) <= HOCH_TAGE) : [];
}

export function schadet(karten) {   // der gelernte Sonnenwert lag zuletzt weiter daneben als die reine Vorhersage
  const z = (karten || []).find((k) => k.id === "zeugnis"), s = (karten || []).find((k) => k.id === "sonne");
  return !!(z && s && !s.aus && z.werte.some((w) => w.id === "sonne" && w.schlechter));
}

// der Akku gibt gemessen viel mehr oder weniger her, als eingetragen ist (AKKU_GEGENPROBE_V1); wer das Lernen hier anhaelt, hat es gesehen
// ebenso die W\u00e4rmepumpe, die viel mehr oder weniger Strom zieht (WP_GEGENPROBE_V1)
export function angabeFalsch(k) { return (k.id === "akku" || k.id === "wp") && !!k.angabe && !k.aus; }

// LERNEN_GESCHEITERT_V1: was beim letzten Lernen wirklich schiefging, als ein Satz; "" = nichts. Noch zu wenig gemessen, angehalten oder am neuen Haus ohne Datei ist kein Fehler
export function gescheitert(d) {
  const N = [...new Set((Array.isArray(d.lerner) ? d.lerner : []).filter((l) => l && l.status === "FEHLER").map((l) => LERNER[l.name] || "ein weiterer Wert"))];
  if (N.length) return "Beim letzten Lernen hat etwas nicht geklappt: " + N.join(", ") + ". Die App versucht es jeden Tag von selbst wieder, geplant wird weiter.";
  return /nicht lesbar/.test(String(d.grund || "")) ? "Die App kann das Gelernte gerade nicht lesen. Sie lernt jeden Tag von selbst neu, geplant wird weiter." : "";
}

// WAS_FEHLT_V1 (29.12.2026, Nutzer: die App soll sagen, was ihr noch fehlt, um besser zu werden): d.fehlt der App (basis/lernkarte.py fehlt) und die Karten -> die Teile der Zeile,
// null = die App sagt nichts dazu, dann fehlt die Zeile. offen passt nicht zur Messung (gelb), hilft fehlt und lohnt sich, klein bringt nur Cent, still = ein ruhiger Satz ohne Aufgabe.
// d.angaben: was in der Einrichtung fehlt oder nur angenommen ist (WOZU_V1). Ein Teil: {t Titel, x was ist los, w was es bewirkt, k Knopf, z Ziel in der Einrichtung, karte oder die Zeile darunter}
const TEIL = { netz: "Netz", pv: "PV", hausakku: "Hausakku" };
function und(L) { const N = (Array.isArray(L) ? L : []).map((x) => TEIL[x]).filter(Boolean); return N.length > 1 ? N.slice(0, -1).join(", ") + " und " + N[N.length - 1] : N[0] || "den Messwerten"; }
export function wasFehlt(d) {
  const F = d && d.fehlt, K = (d && d.karten) || [];
  if (!F || !["offen", "hilft", "klein", "lernt"].every((n) => Array.isArray(F[n]))) return null;
  const teil = (f) => {
    switch (f.id) {
      case "bilanz": return { t: "Der Hausverbrauch kann nicht stimmen", x: f.art === "minus" ? und(f.teile) + " ergeben zusammen weniger als nichts. Vermutlich ist irgendwo Plus und Minus vertauscht, oder es steht der falsche Sensor da."
        : f.art === "abzug" ? "W\u00e4rmepumpe, Auto oder andere gro\u00dfe Verbraucher melden zusammen mehr Strom, als im ganzen Haus ankommt. Vermutlich steht bei ihnen, beim Netz, bei PV oder Akku ein falscher Sensor."
        : "Nach " + und(f.teile) + " br\u00e4uchte das Haus fast keinen Strom, gemessene Ger\u00e4te ziehen aber welchen. Vermutlich steht irgendwo der falsche Sensor da.",
        w: "Bis das stimmt, lernt die App den Verbrauch deines Hauses nicht weiter.", k: "Sensoren ansehen", z: "?platz=" + (f.platz === "netz" ? "netz" : "pv") };
      case "flaeche": return { t: (f.name && !/^Fl(ae|\u00e4)che \d+$/.test(f.name) ? f.name : "PV-Fl\u00e4che " + f.nr) + ": Gr\u00f6\u00dfe pr\u00fcfen", x: "Eingetragen sind nur " + zahl(f.kwp, 2) + "\u00a0kWp, das ist weniger als ein Modul. Die Fl\u00e4che hat aber einen eigenen Messwert.",
        w: "Was sie liefert, fehlt in der Vorhersage. Gibt es sie nicht, entferne sie.", k: "Fl\u00e4che ansehen", z: "?platz=pv" };
      case "wp_messung": return { t: "Stromverbrauch der W\u00e4rmepumpe", x: "Er wird nicht gemessen. Gibt es daf\u00fcr einen Leistungsmesser in Home Assistant, trage ihn ein.",
        w: "Die App merkt sonst nicht, wenn die eingetragene Leistung falsch ist.", k: "Eintragen", z: "?platz=waermepumpe" };
      case "pv_messung": return { t: "Leistung der PV", x: "Sie ist nicht eingetragen. Der Wechselrichter meldet sie meist.",
        w: "Ohne sie wei\u00df die App nicht, wie viel Strom das Haus braucht, solange die Sonne scheint.", k: "Eintragen", z: "?platz=pv" };
      case "akku_messung": return { t: f.art === "laden" ? "Laden des Hausakkus" : f.art === "entladen" ? "Entladen des Hausakkus" : "Laden und Entladen des Hausakkus", x: "Diese Leistung ist nicht eingetragen. Der Wechselrichter meldet sie meist.",
        w: "Ohne sie stimmt der gelernte Hausverbrauch nicht, solange der Akku " + (f.art === "laden" ? "l\u00e4dt" : f.art === "entladen" ? "entl\u00e4dt" : "l\u00e4dt oder entl\u00e4dt") + ".", k: "Eintragen", z: "?platz=hausakku" };
      case "pv_gesamt": return { t: "\u201eErzeugung heute\u201c z\u00e4hlt nicht nur heute", x: "Der Sensor steht auf " + rund(f.kwh) + " kWh, das ist der Z\u00e4hler seit der Inbetriebnahme. Die App rechnet den Tag aus der Leistung.", k: "Sensor \u00e4ndern", z: "?rolle=pv.heute_kwh&platz=pv" };
      case "pv_heute": return { t: "Tagesz\u00e4hler der PV", x: "Er ist nicht eingetragen. Die App rechnet den Tag aus der Leistung.", k: "Eintragen", z: "?rolle=pv.heute_kwh&platz=pv" };
      case "geraet": return { t: f.name + " ohne eigenen Strommesser", x: "Die App sieht nur am Verbrauch des ganzen Hauses, was das Ger\u00e4t braucht." };
      default: return null;   // eine neuere App kennt mehr
    }
  }, alle = (L) => L.map(teil).filter(Boolean);
  const unten = K.filter(angabeFalsch).map((k) => ({ t: NAME[k.id] + ": Angabe passt nicht zur Messung", x: "Die Zeile \u201e" + NAME[k.id] + "\u201c weiter unten sagt, was gemessen wurde.", k: "Ansehen", karte: k.id }))
    .concat(K.filter((k) => k.vorschlag).map((k) => ({ t: NAME[k.id] + ": gemessen kommt etwas anderes heraus", x: "Der Vorschlag steht weiter unten in der Zeile \u201e" + NAME[k.id] + "\u201c.", k: "Ansehen", karte: k.id })));
  const still = [], n = F.daneben, L = F.lernt.filter((l) => NAME[l.id]);
  if (n && NAME[n.id]) still.push("Am unsichersten im Plan: " + NAME[n.id] + ". An " + n.n + " Tagen lag er im Mittel " + zahl(n.fehler, 1) + "\u00a0kWh daneben, gemessen wurden " + zahl(n.ist, 1) + "\u00a0kWh am Tag." + (n.lernt ? " Daran lernt die App jeden Tag selbst." : ""));
  if (L.length) still.push("Das lernt die App gerade selbst: " + L.map((l) => NAME[l.id] + " (" + l.n + " von " + l.von + " Messungen)").join(", ") + ".");
  if (!still.length) still.push("Die App sieht jeden Tag nach, ob ihre Angaben zu den Messungen passen.");
  // WOZU_V1 (31.12.2026): dazu die Angaben, die niemand eingetragen hat (die Liste der Einrichtung, d.angaben). Was dort zuletzt am weitesten danebenlag, steht vorn; was die Zeilen darunter schon sagen, nicht noch einmal
  const nah = { wp: ["waermepumpe", "puffer", "haus"], sonne: ["pv"] }[(n || {}).id] || [], bedarf = K.some((k) => k.id === "heizbedarf" && (k.vorschlag || k.angenommen)), falsch = K.filter(angabeFalsch).map((k) => ({ akku: "kap_kwh", wp: "aufnahme_kw" }[k.id]));
  const A = (Array.isArray(d.angaben) ? d.angaben : []).filter((a) => a && a.t && !(bedarf && a.kennwert === "heizwaerme_kwh_jahr") && !(falsch.includes(a.kennwert) && a.platz !== "zusatzakku")), vorn = (a) => (nah.includes(a.platz) ? 0 : 1);
  const angabe = (h) => A.filter((a) => (a.hebel === "lohnt") === h).sort((a, b) => vorn(a) - vorn(b)).map((a, i) => ({ t: a.t, x: a.x, w: a.w + (h && i === 0 && !vorn(a) && NAME[n.id] ? " Hier lag der Plan zuletzt am weitesten daneben." : ""), k: "Eintragen", z: "?platz=" + encodeURIComponent(a.platz), angabe: true }));
  return { eigen: alle(F.offen), offen: alle(F.offen).concat(unten), hilft: alle(F.hilft).concat(angabe(true)), klein: alle(F.klein).concat(angabe(false)), still };
}

export class Gelerntes {
  constructor(o) { this._o = o; this._d = null; this._auf = null; this._wahl = null; this._sig = ""; this._laeuft = false; this._text = ""; this._hilfe = false; this._kleinAuf = false; this._ger = null; o.ort.replaceChildren(); }

  laden() {
    return this._o.holen().then((d) => {
      if (!(d && d.ok) && this._d && this._d.ok) return;   // STAND_BLEIBT_V1: keine Antwort -- der letzte Stand bleibt, auch fuer die Knoepfe
      this._d = d;
      const F = wasFehlt(d), da = !!(d && d.ok && Array.isArray(d.karten) && (d.karten.length || this._ausgenommen().length || this._alles() || gescheitert(d) || (F && (F.offen.length || F.hilft.length))));
      if (d && d.ok) this._o.huelle.style.display = da ? "" : "none";   // eine App ohne die Karte: der Abschnitt fehlt; kurz keine Antwort: der letzte Stand bleibt
      if (da) this._zeichnen(false);
    }).catch(() => {});
  }
  _ausgenommen() {
    // ein angehaltener oder angenommener Lernwert, dessen Zeile gerade fehlt (zu wenig gemessen, Anlage geaendert), laesst sich nur hier zuruecknehmen
    const a = (this._d && this._d.ausnahmen) || {}, W = a.werte || {}, ohne = Object.keys(W).sort().filter((n) => n !== "alles" && NAME[n] && !(this._d.karten || []).some((k) => k.id === n));
    return Object.keys(a.tage || {}).sort().map((n) => ["tag", n]).concat(Object.keys(a.geraete || {}).sort().map((n) => ["geraet", n]),
      ohne.filter((n) => W[n] && W[n].ja).map((n) => ["wert", n]), ohne.filter((n) => W[n] && W[n].aus).map((n) => ["lernen", n]));
  }
  _alles() { const w = ((this._d && this._d.ausnahmen) || {}).werte || {}; return !!(w.alles && w.alles.aus); }   // das ganze Lernen angehalten
  _frisch(n) {   // in der letzten Stunde angehalten: der Plan nimmt den Wert vielleicht noch
    const w = (((this._d && this._d.ausnahmen) || {}).werte || {})[n], t = w && w.aus ? Date.now() - new Date(w.aus.um) : NaN;
    return t >= 0 && t < 3600000;
  }
  _darf() { return !!(this._d.ausnehmen && this._o.admin()); }
  _setzen(art, name, an, zahl_) {
    if (this._laeuft) return;
    this._laeuft = true; this._text = "wird gespeichert \u2026"; this._zeichnen(true);
    this._o.senden(art, name, an, zahl_).then((r) => {
      this._text = r && r.ok ? "Gespeichert. Der Plan rechnet meist binnen einer Stunde damit." : "Nicht gespeichert: " + ((r && r.grund) || KEINE_ANTWORT);
    }, (e) => { this._text = "Nicht gespeichert: " + KEINE_ANTWORT; })
      .then(() => { this._laeuft = false; return this.laden(); }).then(() => this._zeichnen(true));
  }
  _knopf(text, tat) {
    const b = el("button", "lk-knopf", text);
    b.type = "button"; b.disabled = this._laeuft;
    b.addEventListener("click", tat);
    return b;
  }

  _zeichnen(immer) {
    if (!this._d || !this._d.ok) return;
    const jetzt = Date.now(), sig = JSON.stringify([this._d.karten, this._d.fehlt, this._d.angaben, this._d.ausnahmen, this._d.stand, this._d.ausnehmen, gescheitert(this._d), this._o.admin(), new Date(jetzt).getDate()]);
    if (!immer && sig === this._sig) return;
    this._sig = sig;
    const H = auffaellig(this._d.karten, jetzt), V = this._d.karten.some((k) => k.vorschlag), A = this._d.karten.filter(angabeFalsch).map((k) => NAME[k.id]), S = schadet(this._d.karten), alles = this._alles(), G = gescheitert(this._d), F = wasFehlt(this._d), E = F ? F.eigen.length : 0, box = el("div", "lk"), st = this._d.stand ? new Date(this._d.stand) : null;
    this._o.unter.textContent = E || H.length || V || S || A.length ? "Bitte ansehen: " + (E ? [E === 1 ? "eine Angabe" : E + " Angaben"] : []).concat(V ? ["Heizbedarf"] : []).concat(A, S ? ["Sonnenstrom"] : [], H.map((t) => kurz(t.d))).join(", ") : G ? "zuletzt hat etwas nicht geklappt" : alles ? "Lernen angehalten" : "und womit sie rechnet";
    this._o.unter.classList.toggle("lk-hin", E > 0 || H.length > 0 || V || S || A.length > 0 || !!G);
    box.appendChild(stil());
    if (G) { const z = el("div", "lk-aus lk-hin", G); z.setAttribute("data-rolle", "lernen-gescheitert"); box.appendChild(z); }
    if (F) box.appendChild(this._fehltZeile(F));
    for (const k of this._d.karten) box.appendChild(this._zeile(k, H, jetzt));
    const aus = this._ausgenommen();
    if (aus.length) {
      const z = el("div", "lk-aus");
      z.setAttribute("data-rolle", "lernen-ausgenommen");
      z.appendChild(el("span", "lk-grau", "Von Hand ausgenommen"));
      for (const [art, n] of aus) {
        const p = el("span", "lk-eins", art === "tag" ? kurz(n) : art === "wert" ? NAME[n] + ": Messung angenommen" : art === "lernen" ? NAME[n] + " nicht lernen" : n);
        if (this._darf()) { const b = this._knopf("zur\u00fccknehmen", () => this._setzen(art, n, false)); b.setAttribute("data-zurueck", n); p.appendChild(b); }
        z.appendChild(p);
      }
      box.appendChild(z);
    }
    const o = this._d.ohne_lernen || {}, fuss = [];
    if (o.hohe_last) fuss.push(o.hohe_last === 1 ? "1 Zeit mit hoher Last" : o.hohe_last + " Zeiten mit hoher Last");
    if (o.urlaub) fuss.push(o.urlaub === 1 ? "1 Urlaub" : o.urlaub + " Urlaube");
    const f = el("div", "lk-fuss", fuss.length ? "Von selbst nicht mitgelernt: " + fuss.join(", ") : "");
    if (st && isFinite(st)) f.appendChild(el("span", "lk-stand", "Stand " + kurz(iso(st)) + " " + ("0" + st.getHours()).slice(-2) + ":" + ("0" + st.getMinutes()).slice(-2)));
    if (alles || (this._darf() && this._d.karten.some((k) => k.aus !== undefined))) {   // LERN_AUS_V1
      const z = el("div", "lk-aus");
      z.setAttribute("data-rolle", "lernen-alles");
      z.appendChild(el("span", "lk-grau", alles ? "Das Lernen ist angehalten, der Plan rechnet mit festen Werten. Gemessen wird weiter. Nur Hausverbrauch, Ger\u00e4te und Strompreise lernt die App weiter und plant damit." : "Ohne Gelerntes rechnet der Plan mit festen Werten."));
      if (this._darf()) { const b = this._knopf(alles ? "Wieder lernen" : "Alles Lernen anhalten", () => this._setzen("lernen", "alles", !alles)); b.setAttribute("data-alles", alles ? "aus" : "an"); z.appendChild(b); }
      box.appendChild(z);
    }
    if (this._text) { const m = el("div", "lk-meldung", this._text); m.setAttribute("role", "status"); box.appendChild(m); }
    box.appendChild(f);
    this._o.ort.replaceChildren(box);
  }
  _fehltZeile(F) {   // WAS_FEHLT_V1
    const auf = this._auf === "fehlt", box = el("div", "lk-e lk-fehlt"), b = el("button", "lk-kopf"), t = el("span", "lk-text"), n = F.offen.length, h = F.hilft.length;
    box.setAttribute("data-karte", "fehlt");
    b.type = "button"; b.setAttribute("aria-expanded", String(auf));
    t.append(el("b", "", "Was dem Plan fehlt"), el("span", n ? "lk-hin" : "lk-satz", n ? (n === 1 ? "eine Angabe passt nicht" : n + " Angaben passen nicht") : h ? (F.hilft.some((f) => f.angabe) ? (h === 1 ? "eine Angabe w\u00fcrde helfen" : h + " Angaben w\u00fcrden helfen") : h === 1 ? "ein Messwert w\u00fcrde helfen" : h + " Messwerte w\u00fcrden helfen") : "nichts, was sich lohnt"));
    b.append(el("span", "lk-pkt " + (n ? "lk-y" : h ? "lk-steht" : "lk-ok"), n ? "!" : h ? "+" : "\u2713"), t, el("span", "lk-pfeil", auf ? "\u2304" : "\u203a"));
    b.firstChild.title = n ? "bitte ansehen" : h ? "w\u00fcrde helfen" : "in Ordnung";
    b.addEventListener("click", () => { this._auf = auf ? null : "fehlt"; this._wahl = null; this._text = ""; this._zeichnen(true); });
    box.appendChild(b);
    if (!auf) return box;
    const o = el("div", "lk-det"), teil = (f) => {
      const z = el("div", "lk-f");
      z.append(el("b", "", f.t), el("span", "", f.x));
      if (f.w) z.appendChild(el("span", "lk-grau", f.w));
      if (f.karte) z.appendChild(this._knopf(f.k, () => { this._auf = f.karte; this._wahl = null; this._zeichnen(true); }));
      else if (f.z && this._o.admin() && this._o.einrichten) z.appendChild(this._knopf(f.k, () => this._o.einrichten(f.z)));
      return z;
    };
    o.append(...F.offen.map(teil), ...F.hilft.map(teil));
    for (const s of F.still) { const z = el("div", "lk-f"); z.appendChild(el("span", "lk-grau", s)); o.appendChild(z); }
    if (F.klein.length) {   // bringt nur Cent: zugeklappt und als nicht noetig markiert
      const z = el("div", "lk-f lk-klein"), k = el("button", "", "Nicht n\u00f6tig, bringt h\u00f6chstens ein paar Cent: " + F.klein.length + (this._kleinAuf ? " \u2304" : " \u203a"));
      k.type = "button"; k.setAttribute("aria-expanded", String(this._kleinAuf));
      k.addEventListener("click", () => { this._kleinAuf = !this._kleinAuf; this._zeichnen(true); });
      z.appendChild(k); o.appendChild(z);
      if (this._kleinAuf) o.append(...F.klein.map(teil));
    }
    box.appendChild(o);
    return box;
  }
  _zeile(k, H, jetzt) {
    const auf = this._auf === k.id, box = el("div", "lk-e"), b = el("button", "lk-kopf"), S = k.id === "sonne" && schadet(this._d.karten), A = angabeFalsch(k), hin = (k.id === "verbrauch" && H.length > 0) || !!k.vorschlag || S || A;
    const ruht = !!k.aus && k.id !== "heizbedarf", plan = ruht ? imPlan(k) : "";
    box.setAttribute("data-karte", k.id);
    b.type = "button"; b.setAttribute("aria-expanded", String(auf));
    const t = el("span", "lk-text");
    t.append(el("b", "", NAME[k.id] || k.id), el("span", hin ? "lk-hin" : "lk-satz", k.vorschlag ? "gemessen eher " + rund(k.vorschlag) + " statt " + rund(k.wert) + " kWh im Jahr" : S ? "die reine Vorhersage traf zuletzt besser" : A ? satz(k) : hin ? kurz(H[H.length - 1].d) + " ungew\u00f6hnlich hoch"
      : ruht ? "angehalten" + (plan ? ", im Plan " + plan : "") : satz(k)));
    b.append(el("span", "lk-pkt " + (hin ? "lk-y" : k.aus ? "lk-steht" : "lk-ok"), hin ? "!" : k.aus ? "\u2013" : "\u2713"), t, mini(k), el("span", "lk-pfeil", auf ? "\u2304" : "\u203a"));
    b.firstChild.title = hin ? "bitte ansehen" : k.aus ? "angehalten" : "in Ordnung";
    b.addEventListener("click", () => { this._auf = auf ? null : k.id; this._wahl = null; this._text = ""; this._zeichnen(true); });
    box.appendChild(b);
    if (auf) box.appendChild(k.id === "geraete" ? this._geraete(k, jetzt) : k.id === "zeugnis" ? this._zeugnis(k) : this._einzeln(k, jetzt));
    return box;
  }
  _teil(ort, name, ...inhalt) { const z = el("div", "lk-teil"), r = el("div", "lk-rechts"); r.append(...inhalt); z.append(el("span", "lk-grau", name), r); ort.appendChild(z); }

  _einzeln(k, jetzt) {
    const o = el("div", "lk-det"), v = k.id === "verbrauch";
    const F = v ? k.tage.map((t) => ({ d: t.d, w: t.kwh, aus: t.aus, hoch: t.hoch, we: t.wochenende })) : k.faelle || [];
    const tag = v && k.tage.find((t) => t.d === this._wahl && Array.isArray(t.w)), auf = tag ? this._aufteilung(tag) : null;
    if (tag) this._teil(o, kurz(tag.d), tagbild(k, tag, auf)); else if (v) this._teil(o, "Gelernt", stunden(k)); else this._teil(o, k.id === "heizbedarf" && !k.angenommen ? "Im Plan" : "Gelernt", el("b", "", satz(k)));
    if (F.length) {
      const w = F.find((x) => this._wahl === x.d), z = el("div", "lk-wahl");
      if (w) {
        z.appendChild(el("b", "", kurz(w.d) + ": " + (v ? zahl(w.w, 1) + " kWh" : wert(k.id, w.w, k)) + (w.aus === "hand" ? ", ausgenommen" : w.aus ? ", zum Teil nicht mitgelernt" : "")));
        const n = alter(w.d, jetzt);
        if (this._darf() && k.id !== "sonne" && w.aus !== "hand" && n >= 1 && n <= AUS_TAGE) { const b = this._knopf("Diesen Tag nicht mitlernen", () => this._setzen("tag", w.d, true)); b.setAttribute("data-aus", w.d); z.appendChild(b); }
      } else z.appendChild(el("span", "lk-grau", (v ? F.length + " Tage" : F.length === 1 ? "1 Messung" : F.length + " Messungen") + ", " + kurz(F[0].d) + " bis " + kurz(F[F.length - 1].d) + " Antippen f\u00fcr Einzelheiten."));
      this._teil(o, "Woraus", this._saeulen(k, F, v), ...(v && this._hilfe ? [farben()] : []), z, ...(auf ? [liste(auf)] : []));
      if (v) {
        const q = el("button", "lk-frage", "?");
        q.type = "button"; q.title = "Was die Farben bedeuten"; q.setAttribute("aria-label", q.title); q.setAttribute("aria-expanded", String(this._hilfe));
        q.addEventListener("click", () => { this._hilfe = !this._hilfe; this._zeichnen(true); });
        o.lastChild.firstChild.appendChild(q);
      }
    }
    const ruht = !!k.aus && k.id !== "heizbedarf", t = ruht ? "" : wirkung(k);
    if (t) this._teil(o, "Wirkung", el("span", "", t));
    if (angabeFalsch(k) && k.id === "wp") this._teil(o, "Angabe", el("span", "", this._darf() ? (k.angenommen ? "Trage ihre Stromaufnahme im Betrieb" : "Pr\u00fcfe ihre Stromaufnahme im Betrieb") + " unter Konfigurieren \u2192 Anlage \u00e4ndern \u2192 Angaben zum Haus" + (k.angenommen ? " ein" : "") + ". Gemeint ist der Strom bei voller Leistung an kalten Tagen, nicht die Heizleistung" + (k.angabe === "zu_klein" ? ", ohne Heizstab" : "") + "." + (k.angabe === "zu_gross" ? " Lief sie noch nie mit voller Kraft, ist der richtige Wert h\u00f6her als der gemessene." : "") + " Die App vergleicht einmal am Tag. " + (k.angenommen ? "Soll es so bleiben" : "Stimmt die Angabe") + ", w\u00e4hle hier \u201eNicht lernen\u201c."
      : (k.angenommen ? "Ihre Leistung ist nicht eingetragen. Eintragen" : "Passt die eingetragene Leistung nicht? \u00c4ndern") + " kann sie, wer Home Assistant verwaltet."));
    else if (angabeFalsch(k)) this._teil(o, "Angabe", el("span", "", this._darf() ? "Passt die eingetragene Gr\u00f6\u00dfe nicht, \u00e4ndere sie unter Konfigurieren \u2192 Anlage \u00e4ndern \u2192 Angaben zum Haus. Die App vergleicht einmal am Tag. Stimmt die Gr\u00f6\u00dfe, misst sie das Entladen nicht richtig. Dann w\u00e4hle hier \u201eNicht lernen\u201c."
      : "Passt die eingetragene Gr\u00f6\u00dfe nicht? \u00c4ndern kann sie, wer Home Assistant verwaltet."));
    if (ruht && imPlan(k)) this._teil(o, "Im Plan", el("b", "", imPlan(k)), k.id === "sonne" ? el("span", "", " F\u00fcr heute passt die App sie am Z\u00e4hler an.") : "");
    if (k.aus !== undefined && k.id !== "heizbedarf" && (ruht || this._darf())) this._teil(o, "Lernen", ...this._lernen(k, ruht));
    if (k.id === "heizbedarf") this._teil(o, k.vorschlag ? "Vorschlag" : "Stand", ...this._heiz(k));
    return o;
  }
  // ein Lernwert: anhalten und wieder erlauben (LERN_AUS_V1). Ist das ganze Lernen angehalten, geht es nur unten weiter
  _lernen(k, ruht) {
    const w = el("div", "lk-wahl"), alles = this._alles();
    if (this._darf() && !alles) { const b = this._knopf(ruht ? "Wieder lernen" : "Nicht lernen", () => this._setzen("lernen", k.id, !ruht)); b.setAttribute("data-lernen", ruht ? "an" : "aus"); w.appendChild(b); }
    return [el("span", "", alles ? "Das ganze Lernen ist angehalten." : ruht ? (this._frisch(k.id) ? "Angehalten. Das wirkt meist binnen einer Stunde." : "Angehalten. Die App misst weiter, der Plan rechnet nicht damit.")
      : k.id === "sonne" && schadet(this._d.karten) ? "In den letzten Tagen traf die reine Vorhersage besser als dieser Wert." : k.folgt ? "Wieder erlaubt. Das wirkt meist binnen einer Stunde." : kw(k) ? "Gemessen wird nur zum Vergleich. Der Plan rechnet weiter mit " + zahl(k.von, 1) + "\u00a0kW." : "Der Plan rechnet mit dem gelernten Wert."), w];
  }
  // Plan gegen Zaehler, je Groesse eine Zeile (ZEUGNIS_V1)
  _zeugnis(k) {
    const o = el("div", "lk-det lk-gtab"), kopf = el("div", "lk-g lk-grau"), s = k.werte.find((w) => w.id === "sonne"), n = Math.max(...k.werte.map((w) => w.n));
    kopf.append(el("span", "", "je Tag"), el("span", "", "gemessen"), el("span", "", "daneben"), el("span", "", ""));
    o.appendChild(kopf);
    for (const w of k.werte) {
      const z = el("div", "lk-g");
      z.setAttribute("data-zeugnis", w.id);
      z.append(el("b", "", zeugnisName(w)), el("span", "", zahl(w.ist, 1) + " kWh"), el("span", "", zahl(w.fehler, 1) + " kWh"), el("span", "lk-grau", richtung(w)));
      o.appendChild(z);
    }
    const t = [n + " Tage bis " + kurz(k.bis) + " Verglichen wird, was der Plan um Mitternacht erwartet hat, mit den Z\u00e4hlern."];
    if (s && Math.abs(s.ohne - s.fehler) >= 0.1) t.push("Sonnenstrom ohne den gelernten Wert: " + zahl(s.ohne, 1) + " kWh daneben.");
    for (const x of t) o.appendChild(el("div", "lk-grau lk-satz2", x));
    return o;
  }
  // Heizbedarf: annehmen, zurueck, nicht lernen
  _heiz(k) {
    const w = el("div", "lk-wahl"), n = (text, art, an, zahl_) => { const b = this._knopf(text, () => this._setzen(art, k.id, an, zahl_)); b.setAttribute("data-wert", art + (an ? "-an" : "-aus")); w.appendChild(b); };
    if (this._darf()) {
      if (k.vorschlag) n("Mit " + rund(k.vorschlag) + " kWh rechnen", "wert", true, k.vorschlag);
      if (k.angenommen) n("Zur\u00fcck zur Angabe (" + rund(k.angabe) + " kWh)", "wert", false);
      if (this._alles()) { /* unten geht es weiter */ } else if (k.zustand === "aus" || k.zustand === "ausgesetzt") n("Wieder lernen", "lernen", false); else n("Nicht lernen", "lernen", true);
    }
    return [el("span", "", heizstand(k)), w];
  }
  // je Fall eine Saeule (Verbrauch) oder ein Punkt (Messungen), jede ein Knopf
  _saeulen(k, F, v) {
    const ort = el("div", "lk-saeulen"), W = F.map((x) => x.w), ziel = v ? null : k.id === "sonne" ? k.anteil : k.wert;
    const lo = v ? 0 : Math.min(...W, ziel), hi = Math.max(...W, v ? 0 : ziel), y = (w) => (v ? 0 : 8) + (hi > lo ? (w - lo) / (hi - lo) : 0.5) * (v ? 100 : 80);
    if (!v) { const l = el("span", "lk-linie"); l.style.bottom = y(ziel) + "%"; ort.appendChild(l); }
    for (const x of F) {
      const b = el("button", "lk-tag" + (this._wahl === x.d ? " lk-an" : "")), m = el("span", v ? "lk-balken" + (x.we ? " lk-we" : "") + (x.aus ? " lk-weg" : "") + (x.hoch ? " lk-hoch" : "") : "lk-punkt");
      b.type = "button"; b.setAttribute("data-tag", x.d); b.setAttribute("aria-pressed", String(this._wahl === x.d));
      b.title = kurz(x.d) + ": " + (v ? zahl(x.w, 1) + " kWh" : wert(k.id, x.w, k)); b.setAttribute("aria-label", b.title);
      if (v) m.style.height = Math.max(2, y(x.w)) + "%"; else m.style.bottom = y(x.w) + "%";
      b.appendChild(m);
      b.addEventListener("click", () => { this._wahl = this._wahl === x.d ? null : x.d; this._text = ""; if (v && this._wahl) this._geraeteHolen(k); this._zeichnen(true); });
      ort.appendChild(b);
    }
    return ort;
  }
  // TAG_STUNDEN_V1: der Verlauf aller Geraete ueber die gezeigten Tage, einmal geholt; danach blaettert man ohne Warten
  _geraeteHolen(k) {
    const q = this._d.tag, h = this._o.hass && this._o.hass(), alleG = q && Array.isArray(q.geraete) && Array.isArray(q.dazu) ? q.geraete.concat(q.dazu) : [], sig = JSON.stringify([alleG, k.tage.map((t) => t.d)]);
    if (!alleG.length || !h || !this._o.verlauf || (this._ger && this._ger.sig === sig && (this._ger.laedt || Date.now() - this._ger.um < TAGE_NEU_MS))) return;
    const E = [...new Set(alleG.flatMap((g) => g.e))], g = this._ger = { sig, laedt: true, um: Date.now(), T: null }, rand = 14 * 3600000;   // der Tag gilt am Ort des Hauses, das Handy kann anderswo sein
    this._o.verlauf(E, new Date(datum(k.tage[0].d).getTime() - rand).toISOString(), new Date(datum(k.tage[k.tage.length - 1].d).getTime() + TAG_MS + rand).toISOString())
      .then((r) => { g.T = jeTag(r || {}, h, E); }).catch(() => { g.um = 0; }).then(() => { g.laedt = false; if (this._ger === g && this._wahl) this._zeichnen(true); });
  }
  // ein Tag -> {teile: [{name, farbe, w[24], kwh}], rest, dazu: [{name, kwh}], stand}
  _aufteilung(t) {
    const g = this._ger, q = this._d.tag, T = g && g.T;
    if (!g || !q || !Array.isArray(q.geraete) || !Array.isArray(q.dazu)) return null;
    if (!T) return { teile: [], dazu: [], stand: g.laedt ? "Ger\u00e4te werden gelesen \u2026" : "Der Verlauf der Ger\u00e4te ist gerade nicht lesbar." };
    const ganz = (x) => x.e.reduce((s, e) => s + Object.values(T[e] || {}).reduce((a, w) => a + summe(w), 0), 0);
    const rang = q.geraete.map((x) => [x.name, ganz(x)]).filter((x) => x[1] > 0).sort((a, b) => b[1] - a[1]).map((x) => x[0]);   // die Farbe gilt fuer alle Tage: die groessten Verbraucher zuerst
    const am = (x, extra) => { const w = new Array(24).fill(0); x.e.forEach((e) => ((T[e] || {})[t.d] || []).forEach((v, i) => { if (extra || t.w[i] !== null) w[i] += v; })); return { name: x.name, w, kwh: summe(w) / 1000 }; };   // fehlt der Hausverbrauch einer Stunde, zaehlen dort auch seine Geraete nicht; was daneben steht (extra), schon
    const teile = q.geraete.map((x) => am(x)).filter((x) => x.kwh >= AB_KWH).map((x) => Object.assign(x, { farbe: FARBE[rang.indexOf(x.name)] || WEITERE })).sort((a, b) => rang.indexOf(a.name) - rang.indexOf(b.name));
    const rest = t.w.map((w, i) => Math.max(0, (w || 0) - teile.reduce((a, x) => a + x.w[i], 0)));
    return { teile, rest: summe(rest) / 1000, dazu: q.dazu.map((x) => am(x, true)).filter((x) => x.kwh >= AB_KWH), stand: "" };
  }
  _geraete(k, jetzt) {
    const o = el("div", "lk-det lk-gtab"), kopf = el("div", "lk-g lk-grau");
    kopf.append(el("span", "", ""), el("span", "", "l\u00e4uft"), el("span", "", "je Lauf"), el("span", "", "zuletzt"));
    o.appendChild(kopf);
    for (const g of k.geraete) {
      const b = el("button", "lk-g" + (g.zustand === "laeuft" ? "" : " lk-ruht")), an = this._wahl === g.name;
      b.type = "button"; b.setAttribute("data-geraet", g.name); b.setAttribute("aria-expanded", String(an));
      b.append(el("b", "", g.name), el("span", "", g.zustand === "lernt" || g.alle_tage === null ? "lernt noch" : takt(g.alle_tage)), el("span", "", g.kwh === null ? "" : zahl(g.kwh, 1) + " kWh"), el("span", "", g.letztes ? vor(g.letztes, jetzt) : ""));
      b.addEventListener("click", () => { this._wahl = an ? null : g.name; this._text = ""; this._zeichnen(true); });
      o.appendChild(b);
      if (!an && g.zustand !== "pause") continue;
      const z = el("div", "lk-wahl");
      z.appendChild(el("span", "", g.zustand === "aus" ? "Von Hand ausgenommen. Eingeplant nur, wenn du es anmeldest."
        : g.zustand === "pause" ? "Lief lange nicht, deshalb nicht eingeplant. Nach dem n\u00e4chsten Lauf wieder."
        : g.zustand === "lernt" ? "Noch zu wenige L\u00e4ufe, um damit zu planen."
        : g.plan_kwh === null ? "" : g.plan_kwh > 0 ? "Der Plan h\u00e4lt daf\u00fcr in den n\u00e4chsten 2 Tagen " + zahl(g.plan_kwh, 1) + " kWh frei." : "In den n\u00e4chsten 2 Tagen nicht eingeplant."));
      if (this._darf() && an) {
        const x = this._knopf(g.zustand === "aus" ? "Wieder einplanen" : "Nicht mehr einplanen", () => this._setzen("geraet", g.name, g.zustand !== "aus"));
        x.setAttribute("data-gaus", g.name); z.appendChild(x);
      }
      o.appendChild(z);
    }
    return o;
  }
}

function iso(t) { return t.getFullYear() + "-" + ("0" + (t.getMonth() + 1)).slice(-2) + "-" + ("0" + t.getDate()).slice(-2); }
function linie(W, hoch, b, h, klasse) {
  const n = W.length - 1;
  return svg("polyline", { points: W.map((w, i) => (w === null ? null : (i * b) / n + "," + (h - 2 - (w / hoch) * (h - 5)).toFixed(1))).filter((x) => x).join(" "), class: klasse, fill: "none", "vector-effect": "non-scaling-stroke" });
}
function kurven(k, h) {
  const hoch = Math.max(1, ...k.w_werktag.concat(k.w_wochenende).map((x) => x || 0)), s = svg("svg", { viewBox: "0 0 240 " + h, preserveAspectRatio: "none", "aria-hidden": "true" });
  s.append(linie(k.w_werktag, hoch, 240, h, "lk-lw"), linie(k.w_wochenende, hoch, 240, h, "lk-le"));
  return [s, hoch];
}
function mini(k) {
  const m = el("span", "lk-mini");
  if (k.id === "verbrauch") m.appendChild(kurven(k, 30)[0]);
  else if (k.faelle && k.faelle.length) {
    const W = k.faelle.map((x) => x.w), z = k.id === "sonne" ? k.anteil : k.wert, lo = Math.min(...W, z), hi = Math.max(...W, z), y = (w) => 12 + (hi > lo ? (w - lo) / (hi - lo) : 0.5) * 70;
    const l = el("span", "lk-linie"); l.style.bottom = y(z) + "%"; m.appendChild(l);
    W.forEach((w, i) => { const p = el("span", "lk-punkt"); p.style.bottom = y(w) + "%"; p.style.left = ((i + 0.5) * 100) / W.length + "%"; m.appendChild(p); });
  }
  return m;
}
function stunden(k) {   // der gelernte Tag, Stunde fuer Stunde
  const o = el("div", "lk-kurve"), [s, hoch] = kurven(k, 110), x = achse(), l = el("div", "lk-legende");
  s.removeAttribute("aria-hidden"); s.setAttribute("role", "img"); s.setAttribute("aria-label", satz(k));
  if (k.werktag !== null) l.appendChild(el("span", "lk-kw", "Werktag"));
  if (k.wochenende !== null) l.appendChild(el("span", "lk-ke", "Wochenende"));
  l.appendChild(el("span", "lk-grau", "h\u00f6chste Stunde " + zahl(hoch / 1000, 1) + " kWh"));
  o.append(l, s, x);
  return o;
}
function summe(w) { return w.reduce((a, b) => a + (b || 0), 0); }
// Statistik je Sensor -> {Sensor: {Tag: [24 Wh]}} nach der Uhr am Ort des Hauses
export function jeTag(r, h, E) {
  const uhr = new Intl.DateTimeFormat("en-CA", { timeZone: (h.config && h.config.time_zone) || undefined, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", hourCycle: "h23" }), T = {};
  for (const e of E) {
    const u = String((((h.states || {})[e] || {}).attributes || {}).unit_of_measurement || "").trim(), mal = u === "kW" ? 1000 : u === "MW" ? 1e6 : 1, o = T[e] = {};
    for (const x of Array.isArray(r[e]) ? r[e] : []) {
      if (typeof x.mean !== "number" || !isFinite(x.mean)) continue;
      const p = {};
      uhr.formatToParts(new Date(x.start)).forEach((y) => { p[y.type] = y.value; });
      const d = p.year + "-" + p.month + "-" + p.day;
      (o[d] = o[d] || new Array(24).fill(0))[+p.hour] += Math.abs(x.mean) * mal;
    }
  }
  return T;
}
// ein Tag Stunde fuer Stunde: unten, was niemand einzeln misst, darauf die Geraete; gestrichelt, wie es sonst an so einem Tag ist
function tagbild(k, t, auf) {
  const norm = t.wochenende ? k.w_wochenende : k.w_werktag, G = (auf && auf.teile) || [], H = 105, hoch = Math.max(1, ...t.w.map((w, i) => Math.max(w || 0, G.reduce((a, g) => a + g.w[i], 0))), ...norm.map((w) => w || 0));
  const o = el("div", "lk-kurve"), s = svg("svg", { viewBox: "0 0 240 110", preserveAspectRatio: "none", role: "img", "aria-label": kurz(t.d) + ": " + zahl(t.kwh, 1) + " kWh" }), l = el("div", "lk-legende");
  for (let i = 0; i < 24; i++) {
    let y = 108;
    [{ farbe: REST, w: t.w.map((w, j) => Math.max(0, (w || 0) - G.reduce((a, g) => a + g.w[j], 0))) }].concat(G).forEach((g) => {
      const h = (g.w[i] / hoch) * H;
      if (h >= 0.4) s.appendChild(svg("rect", { x: i * 10 + 0.9, width: 8.2, y: (y - h).toFixed(1), height: Math.max(0.4, h - (y < 108 ? 1 : 0)).toFixed(1), fill: g.farbe }));
      y -= h;
    });
  }
  if (!norm.includes(null)) {
    s.appendChild(svg("path", { d: norm.map((w, i) => (i ? "L" : "M") + i * 10 + "," + (108 - (w / hoch) * H).toFixed(1) + "H" + (i * 10 + 10)).join(""), class: "lk-norm", fill: "none", "vector-effect": "non-scaling-stroke" }));
    l.appendChild(el("span", "lk-kn", "sonst am " + (t.wochenende ? "Wochenende" : "Werktag")));
  }
  l.appendChild(el("span", "lk-grau", "h\u00f6chste Stunde " + zahl(Math.max(0, ...t.w.map((w) => w || 0)) / 1000, 1) + " kWh"));
  o.append(l, s, achse());
  return o;
}
function liste(a) {
  const o = el("div", "lk-auft"), z = (name, kwh, farbe) => { const e = el("div", farbe ? "" : "lk-grau"), p = el("i", ""); if (farbe) p.style.background = farbe; e.append(p, el("span", "", name), el("b", "", zahl(kwh, 1) + "\u00a0kWh")); o.appendChild(e); };
  if (a.stand) { o.appendChild(el("span", "lk-grau", a.stand)); return o; }
  a.teile.forEach((x) => z(x.name, x.kwh, x.farbe));
  z("nicht einzeln gemessen", a.rest, REST);
  if (a.dazu.length) o.appendChild(el("span", "lk-grau lk-dazu", "Nicht im Hausverbrauch"));
  a.dazu.forEach((x) => z(x.name, x.kwh, ""));
  return o;
}
function farben() {
  const o = el("div", "lk-farben");
  for (const [c, t] of [["", "Werktag"], [" lk-we", "Wochenende"], [" lk-hoch", "ungew\u00f6hnlich hoch"], [" lk-weg", "nicht oder nur zum Teil mitgelernt"]]) { const e = el("span", ""); e.append(el("i", "lk-balken" + c), t); o.appendChild(e); }
  return o;
}
function achse() {
  const x = el("div", "lk-achse");
  for (const u of ["0 Uhr", "6", "12", "18", "24"]) x.appendChild(el("span", "", u));
  return x;
}
function stil() {
  const s = document.createElement("style");
  s.textContent = `
.lk { --lk-a: #5b7fa6; --lk-b: var(--primary-text-color, #1f2933); --lk-r: var(--divider-color, rgba(0,0,0,.12)); font-size: 14px; }
.lk button { font: inherit; color: inherit; background: none; border: 0; padding: 0; cursor: pointer; text-align: left; }
.lk-e { border-top: 1px solid var(--lk-r); }
.lk .lk-kopf { display: grid; grid-template-columns: 20px 1fr 150px 14px; gap: 12px; align-items: center; width: 100%; min-height: 46px; }
.lk .lk-fehlt > .lk-kopf { grid-template-columns: 20px 1fr 14px; }
.lk-f { padding: 9px 0; border-top: 1px solid var(--lk-r); max-width: 640px; } .lk-f:first-child { border-top: 0; padding-top: 2px; } .lk-f > b, .lk-f > span { display: block; line-height: 1.4; } .lk-f > b { font-weight: 600; } .lk .lk-f > .lk-knopf { margin-top: 8px; } .lk .lk-klein > button { color: var(--secondary-text-color); min-height: 28px; }
.lk-text { display: grid; grid-template-columns: 160px 1fr; gap: 0 12px; align-items: baseline; min-width: 0; } .lk-text b { font-weight: 600; }
.lk-satz, .lk-grau, .lk-pfeil { color: var(--secondary-text-color); } .lk-pfeil { font-size: 18px; text-align: right; }
.lk-hin { color: var(--warning-color, #b26a00) !important; font-weight: 600; }
.lk-pkt { width: 20px; height: 20px; border-radius: 50%; color: #fff; font: 700 13px/20px Arial, sans-serif; text-align: center; }
.lk-pkt.lk-ok { background: var(--success-color, #2e7d32); } .lk-pkt.lk-y { background: var(--warning-color, #b26a00); } .lk-pkt.lk-steht { background: var(--secondary-text-color, #727272); } .lk-satz2 { padding-top: 6px; max-width: 640px; }
.lk-mini { position: relative; display: block; height: 30px; } .lk svg { display: block; width: 100%; height: 100%; overflow: visible; }
.lk-lw, .lk-le { stroke-width: 2; stroke-linejoin: round; } .lk-lw { stroke: var(--lk-a); } .lk-le { stroke: var(--lk-b); }
.lk-linie { position: absolute; left: 0; right: 0; height: 0; border-top: 1.5px solid var(--secondary-text-color); opacity: .6; }
.lk-punkt { position: absolute; width: 8px; height: 8px; margin: 0 0 -4px -4px; border-radius: 50%; background: var(--lk-a); } .lk-mini .lk-punkt { width: 6px; height: 6px; margin: 0 0 -3px -3px; }
.lk-det { padding: 2px 0 12px 32px; } .lk-teil { display: grid; grid-template-columns: 76px 1fr; gap: 10px; padding: 8px 0; } .lk-rechts { min-width: 0; max-width: 640px; }
.lk-kurve svg { height: 110px; } .lk-achse { display: flex; justify-content: space-between; font-size: 12px; color: var(--secondary-text-color); border-top: 1px solid var(--lk-r); padding-top: 2px; }
.lk-legende { display: flex; flex-wrap: wrap; gap: 2px 16px; margin-bottom: 6px; font-size: 13px; } .lk-kw::before, .lk-ke::before { content: ""; display: inline-block; width: 14px; height: 0; border-top: 3px solid var(--lk-a); margin-right: 6px; vertical-align: middle; } .lk-ke::before { border-color: var(--lk-b); }
.lk-saeulen { position: relative; display: flex; height: 84px; border-bottom: 1px solid var(--lk-r); }
.lk .lk-tag { position: relative; flex: 1; min-width: 0; height: 100%; border-radius: 4px 4px 0 0; } .lk .lk-tag:hover, .lk .lk-tag.lk-an { background: var(--secondary-background-color, #eef2f6); }
.lk-tag .lk-punkt { left: 50%; } .lk-an .lk-punkt { box-shadow: 0 0 0 2px var(--lk-b); }
.lk-balken { position: absolute; bottom: 0; left: 1px; right: 1px; margin: 0 auto; max-width: 22px; background: var(--lk-a); border-radius: 3px 3px 0 0; box-sizing: border-box; } .lk-we { background: var(--lk-b); }
.lk-hoch { background: var(--warning-color, #b26a00); } .lk-weg { background: none; border: 1.5px dashed var(--secondary-text-color); border-bottom: 0; }
.lk .lk-frage { width: 20px; height: 20px; margin-left: 8px; border: 1px solid var(--secondary-text-color); border-radius: 50%; color: var(--secondary-text-color); font-size: 12px; line-height: 18px; text-align: center; position: relative; } .lk .lk-frage::after { content: ""; position: absolute; inset: -10px; }
.lk-farben { display: grid; grid-template-columns: auto auto; justify-content: start; gap: 5px 18px; padding: 10px 0 2px; font-size: 13px; } .lk-farben span { display: flex; align-items: center; gap: 7px; }
.lk-farben i, .lk-auft i { position: static; flex: none; width: 12px; height: 12px; margin: 0; border-radius: 3px; } .lk-farben .lk-weg { border-bottom: 1.5px dashed var(--secondary-text-color); }
.lk-auft div { display: grid; grid-template-columns: 12px 1fr auto; gap: 8px; align-items: center; padding: 3px 0; } .lk-auft span { overflow-wrap: anywhere; } .lk-auft b { font-weight: 600; } .lk-dazu { display: block; border-top: 1px solid var(--lk-r); margin-top: 4px; padding-top: 7px; font-size: 13px; }
.lk-norm { stroke: var(--lk-b); stroke-width: 1.5; stroke-dasharray: 4 3; } .lk-kn::before { content: ""; display: inline-block; width: 16px; border-top: 2px dashed var(--lk-b); margin-right: 6px; vertical-align: middle; }
.lk-wahl { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; padding: 6px 0; min-height: 34px; box-sizing: border-box; }
.lk .lk-knopf { border: 1px solid var(--primary-color, #0288d1); color: var(--primary-color, #0277bd); border-radius: 16px; padding: 4px 12px; font-size: 13px; } .lk .lk-knopf:disabled { opacity: .5; }
.lk .lk-gtab > .lk-g { display: grid; grid-template-columns: minmax(110px, 180px) 100px 80px 1fr; gap: 8px; width: 100%; padding: 6px 0; align-items: baseline; } .lk-g b { font-weight: 600; overflow-wrap: anywhere; }
.lk-ruht { opacity: .65; } .lk-aus { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 14px; padding: 10px 0; border-top: 1px solid var(--lk-r); } .lk-eins { display: inline-flex; align-items: center; gap: 8px; font-weight: 600; }
.lk-fuss { display: flex; flex-wrap: wrap; gap: 4px 16px; border-top: 1px solid var(--lk-r); padding-top: 10px; font-size: 13px; color: var(--secondary-text-color); } .lk-stand { margin-left: auto; } .lk-meldung { padding: 8px 0; font-weight: 600; }
.lk button:focus-visible { outline: 2px solid var(--primary-color, #0288d1); outline-offset: 1px; }
@media (max-width: 600px) {
  .lk .lk-fehlt > .lk-kopf { grid-template-columns: 20px 1fr 10px; }
  .lk .lk-kopf { grid-template-columns: 20px 1fr 64px 10px; gap: 9px; min-height: 52px; } .lk-text { grid-template-columns: 1fr; } .lk-satz, .lk-text .lk-hin { font-size: 13px; }
  .lk-det { padding-left: 0; } .lk-teil { grid-template-columns: 1fr; gap: 2px; } .lk .lk-gtab > .lk-g { grid-template-columns: 1fr 72px 54px 74px; gap: 4px; font-size: 12.5px; }
}`;
  return s;
}
