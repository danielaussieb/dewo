// Energiesteuerung -- je Geraet ein Zeitband (BAENDER_V1 22.12.2026; Nutzer 22.12.: "das Ganze unter dem Dashboard ist noch viel zu schwierig zu verstehen",
// "hilfreich waere immer eine Rueckschau, ein aktueller Stand und eine Vorschau", "mit moeglichst wenig Text, leicht erfassbar").
// Element <energiesteuerung-baender>. Oben ein Satz: ist alles in Ordnung, und wenn nicht, was ist zu tun. Darunter je Geraet Haken, Name, was es jetzt tut, und
// ein Band: links kraeftig, was gemessen wurde, rechts blass mit gestricheltem Rand, was geplant ist. Grund und Einzelheiten erst beim Antippen.
// Eigenschaften: hass . achse {T0, T1, jetzt, links, rechts, breite, schmal} (ms und px, vom Diagramm darueber; ohne sie eine eigene) . zeiger (ms | null).
// Woher: energiesteuerung/baender (App: Geraete, Plan, Zustand) und der Verlauf aus recorder/* und history/* (wie zeitstrahl.js). Liest nur, stellt nie; was
// bedient werden soll, meldet es der Seite als Ereignis "energiesteuerung-baender" {was: "automatik" | "wp" | "verlauf", ...}. Reines ASCII: Umlaute als \u-Escapes.

// ZEITLINIE_UEBERALL_V1 (23.12.2026; Nutzer 23.12.: "hier kann ich den Zeitbalken nicht verschieben ... und sehe auch die Uhrzeit nicht"): die Zeitlinie laesst sich
// auch auf den Baendern ziehen, und eine Stundenleiste mit ihrer Uhrzeit bleibt beim Scrollen oben stehen.
export const VERSION = "BAENDER_V1";
const SLOT = 300000, STUNDE = 3600000, VOR = 24 * STUNDE, NACH = 48 * STUNDE, NACH_SCHMAL = 24 * STUNDE;
const NEU_MS = 60000, VERLAUF_MS = 300000;
const GREIF_PX = 12;                   // so nah an der Zeitlinie zeigt die Maus den Zieh-Pfeil
const ZUG_PX = 6;                      // ab hier ist es ein Ziehen und kein Antippen mehr
const RUHE_W = 50;                     // Akku: darunter ruht er
const LUECKE = 2;                      // so viele Slots (10 min) Pause trennen zwei Laeufe noch nicht
const NACHLAUF_MS = 20 * 60000;
const ANDERS_MS = 30 * 60000;          // ab dieser Abweichung sagt die Seite, was geplant war
const KREIS = { haus: 1, nebengebaeude: 1 };   // Heizkreise laufen im Winter fast immer: vorn nur, wenn etwas nicht stimmt
const WAS = { laeuft: "l\u00e4uft", laedt: "l\u00e4dt", versorgt: "versorgt das Haus", anheizen: "anheizen", starten: "gut zum Starten", senkt: "abgesenkt", zieht: "zieht Strom" };
// FARBEN_V1: dieselben Farben wie Diagramm und Kacheln (farben_gate.py vergleicht sie), dazu die Schrift, die darauf lesbar ist
const SACHE = { waermepumpe: ["#9469f1", "#fff"], heizstab: ["#cb0a96", "#fff"], holzkessel: ["#885e27", "#fff"], heizkessel: ["#885e27", "#fff"], solarthermie: ["#f2b233", "#1f2933"], hausakku: ["#219c54", "#fff"], zusatzakku: ["#219c54", "#fff"],
  warmwasser: ["#f77cad", "#1f2933"], wwstrom: ["#f77cad", "#1f2933"], auto: ["#03b5be", "#1f2933"], haus: ["#2f6db9", "#fff"], nebengebaeude: ["#2f6db9", "#fff"], heizstrom: ["#95365c", "#fff"], geraete: ["#96c2fb", "#1f2933"] };
const wasWort = (z, w) => (z.platz === "holzkessel" && w === "laeuft" ? "brennt" : WAS[w]);   // HOLZ_BRENNT_V1
const KURZ = { zieht: "Strom", versorgt: "versorgt", starten: "g\u00fcnstig" };
// LAUF_GANZ_V1 (26.12.2026, fremdes Haus: Geschirrspueler und Gastherme standen nur in ihren Heizphasen als "an" da). Gemessene Spuelgaenge: zwischen zwei
// Heizphasen 10 bis 70 W, in Ruhe 1 W; die Pausen dauern bis zu zwei Stunden. Ein Lauf beginnt und endet deshalb bei NEBEN_W, nicht erst bei der vollen Leistung.
const NEBEN_W = 8;                     // so viel zieht ein Geraet in Ruhe nicht (EU: hoechstens 2 W, mit Funk 8 W)
const GRUND_W = 15;                    // zieht es nie weniger, ist seine Ruhe unbekannt ...
const PAUSE = 24;                      // laenger (2 h) dauert keine Pause zwischen zwei Heizphasen: danach ist es ein neuer Lauf
const RAND = 6;                        // Vor- und Nachlauf ohne volle Leistung, hoechstens 30 min: danach ist es Bereitschaft
const TAKT = 6;                        // ... dann verbindet nur eine kurze Pause (so viele Slots, 30 min), etwa das Takten eines Brenners
// ZIEHT_STROM_V1 (26.12.2026, fremdes Haus): der Zaehler einer Gastherme sieht nur ihre Umwaelzpumpe, 45 bis 60 W rund um die Uhr. Das ist kein Heizen: solange
// die App ein Geraet nur misst und es so wenig zieht, steht "zieht Strom" da, nicht "laeuft".
const LEISE_W = 100;                   // was arbeitet (heizt, schleudert, saugt), zieht im Lauf mehr
const TAGESLANG = 144;                 // erst nach so vielen Messwerten (12 h) gilt "nie in Ruhe": vorher ist es vielleicht nur mitten im Lauf
const GENAU = { hausakku: 1, zusatzakku: 1, auto: 1, waermepumpe: 1, heizstab: 1, holzkessel: 1, solarthermie: 1, haus: 1, nebengebaeude: 1 };   // hier zaehlt die Pause selbst
const STELLT_MAX = 200, STELLT_ALLE = 500;   // so viele Aenderungen nennt die App hoechstens (je Geraet, zusammen: basis/stelljournal.py); mehr heisst, aeltere fehlen
const WARTE_NEU_MS = 5 * 60000;             // NEUSTART_STILL_V1: so lange darf die App nach einem Neustart schweigen, ohne dass die Seite etwas meldet
const ALT_MS = 10 * 60000;            // aelter: die App nennt nichts mehr, also auch keine gruenen Haken
const ZEICHEN = { unklar: "?", ok: "\u2713", hinsehen: "!", fehler: "\u2715", hand: "\u2013", zeigt: "" };
const ZWORT = { unklar: "gerade unbekannt", ok: "in Ordnung", hinsehen: "bitte hinsehen", fehler: "reagiert nicht", hand: "von Hand angehalten", zeigt: "wird nur angezeigt" };
const WAERME = { holzkessel: 1, solarthermie: 1, haus: 1, nebengebaeude: 1 };   // RUECKBLICK_GANZ_V1: was hier in Watt gemessen wird, kann Waerme sein, kein Strom
const AN = { on: 1, true: 1, an: 1, ein: 1, eingeschaltet: 1, "l\u00e4uft": 1, open: 1, heat: 1 }, AUS = { off: 1, false: 1, aus: 1, ausgeschaltet: 1, steht: 1, closed: 1 };

// FEHLER_KLAR_V1: was Home Assistant ablehnt, als Satz. Bricht die Verbindung ab, liefert es {type, success, error: {code: 3, message}} -- daraus wurde "[object Object]"
function fehlerText(e) {
  const f = e && typeof e === "object" && e.error && typeof e.error === "object" ? e.error : e;
  if (f === 3 || (f && f.code === 3)) return "die Verbindung zu Home Assistant war kurz weg";
  if (f && typeof f === "object") return typeof f.message === "string" && f.message ? f.message : typeof f.code === "string" || typeof f.code === "number" ? "Fehler " + f.code : "unbekannter Fehler";
  return String(f);
}
function el(tag, klasse, text) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  if (text !== undefined && text !== null) e.textContent = String(text);
  return e;
}
export function zahlAus(s) {
  if (s === null || s === undefined) return NaN;
  if (typeof s === "number") return s;
  const t = String(s).trim().toLowerCase();
  if (t in AN) return 1;
  if (t in AUS) return 0;
  return t === "" ? NaN : Number(t.replace(",", "."));
}
function zwei(n) { return (n < 10 ? "0" : "") + n; }
function hm(ms) { const d = new Date(ms); return zwei(d.getHours()) + ":" + zwei(d.getMinutes()); }
const komma = (v) => v.toFixed(1).replace(".", ",");
const kwhWort = (v) => (v < 0.05 ? "unter 0,1" : komma(v)) + "\u00a0kWh";
function vonBis(L, einheit) {   // [Zahlen] -> "41 bis 55 Grad"; "" ohne Zahl
  const w = L.filter(isFinite), a = Math.round(Math.min(...w)), b = Math.round(Math.max(...w));
  return w.length ? (a === b ? "" : a + " bis ") + b + "\u00a0" + einheit : "";
}
export function tag(ms, jetzt) {
  const a = new Date(ms), b = new Date(jetzt), n = Math.round((new Date(a.getFullYear(), a.getMonth(), a.getDate()) - new Date(b.getFullYear(), b.getMonth(), b.getDate())) / 86400000);
  return n === 0 ? "heute" : n === -1 ? "gestern" : n === 1 ? "morgen" : ["Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag"][a.getDay()];
}
export function spanne(a, b, jetzt) {
  const ta = tag(a, jetzt), tb = tag(b, jetzt);
  return ta + " " + hm(a) + "\u2013" + (ta === tb ? "" : tb + " ") + hm(b);
}

// Slots (Wert oder NaN) -> [[von, bis, was], ...]; kurze Luecken zaehlen mit, ein einzelner Slot bleibt sichtbar
export function laeufe(S, T0, jetzt) {
  const out = [];
  S.forEach((w, i) => {
    if (!w) return;
    const a = T0 + i * SLOT, b = Math.min(a + SLOT, jetzt), l = out[out.length - 1];
    if (l && l[2] === w && a - l[1] <= LUECKE * SLOT) l[1] = b; else out.push([a, b, w]);
  });
  return out;
}
// zeitgewichteter Mittelwert je Slot aus Zustandswechseln
export function slots(liste, T0, n, jetzt, lies = zahlAus) {
  const p = [];
  for (const e of liste || []) {
    if (!e || typeof e !== "object") continue;
    const t = e.lu !== undefined ? e.lu * 1000 : e.lc !== undefined ? e.lc * 1000 : Date.parse(e.last_updated || e.last_changed);
    if (isFinite(t)) p.push([t, lies(e.s !== undefined ? e.s : e.state)]);
  }
  p.sort((a, b) => a[0] - b[0]);
  const s = new Array(n).fill(0), d = new Array(n).fill(0);
  p.forEach(([t, v], k) => {
    if (!isFinite(v)) return;
    let a = Math.max(t, T0);
    const ende = Math.min(k + 1 < p.length ? p[k + 1][0] : jetzt, T0 + n * SLOT);
    while (a < ende) {
      const i = Math.floor((a - T0) / SLOT), b = Math.min(ende, T0 + (i + 1) * SLOT);
      s[i] += v * (b - a); d[i] += b - a; a = b;
    }
  });
  return s.map((x, i) => (d[i] ? x / d[i] : NaN));
}
export function entities(m) { return m ? [].concat(m.e || [], m.netto || [], m.laedt || [], m.gibt || []) : []; }
// STATUS_LAEUFT_V1: ein Geraet mit eigenem Status sagt selbst, ob es laeuft (ein Geschirrspueler braucht beim Spuelen lange unter 50 W): Status -> 1 laeuft, 0 nicht, NaN unlesbar
export function alle(m) { return entities(m).concat(m && m.zustand ? [m.zustand.e] : []); }
export function statusAuf(an) { return (s) => (s === null || s === undefined || s === "" || s === "unavailable" || s === "unknown" ? NaN : an.includes(String(s)) ? 1 : 0); }
// LAUF_GANZ_V1: S = was es je Slot tat ("laeuft" | "" | null), W = Watt je Slot -> ab wie viel Watt es noch zum Lauf gehoert; NaN = Ruhe unbekannt
export function nebenAb(W) {
  const w = W.filter(isFinite).sort((a, b) => a - b), ruhe = w[Math.floor(w.length * 0.05)];   // nicht der kleinste: ein einzelner Aussetzer der Steckdose ist keine Ruhe
  return !w.length || ruhe >= GRUND_W ? NaN : Math.max(NEBEN_W, 2 * ruhe);
}
export function ganz(S, W) {
  const ab = nebenAb(W), kennt = isFinite(ab), stufe = kennt ? ab : GRUND_W, L = S.slice();
  const fuellen = (a, b) => { for (let k = a; k <= b; k++) L[k] = "laeuft"; };
  let ende = S.length - 1, l = -1;
  while (ende >= 0 && S[ende] === null) ende--;   // die Statistik haengt nach
  const weit = (i, r) => {   // wie weit zieht es von der vollen Leistung aus noch mehr als in Ruhe? kurze Einbrueche zaehlen mit, eine Messluecke nicht
    let g = i, zu = 0;
    for (let k = i + r; k >= 0 && k <= ende && S[k] !== "laeuft" && S[k] !== null && zu <= LUECKE; k += r) if (W[k] >= stufe) { g = k; zu = 0; } else zu += 1;
    return g;
  };
  for (let i = 0; i <= ende; i++) {
    if (S[i] !== "laeuft") continue;
    const h = kennt ? weit(i, -1) : i, v = l >= 0 ? weit(l, 1) : -1;
    if (l >= 0 && i - l - 1 <= (kennt ? PAUSE : TAKT) && h <= v + LUECKE + 1 && (kennt || v === i - 1)) fuellen(l + 1, i - 1);   // eine Pause im Lauf
    else { if (l >= 0 && kennt) fuellen(l + 1, Math.min(v, l + RAND)); if (kennt) fuellen(Math.max(h, i - RAND), i - 1); }
    l = i;
  }
  if (l >= 0 && kennt) { const v = weit(l, 1); fuellen(l + 1, v >= ende - LUECKE && ende - l <= PAUSE ? v : Math.min(v, l + RAND)); }   // bis jetzt: vielleicht nur eine Pause
  return L;
}
// ZIEHT_STROM_V1: zieht es rund um die Uhr ein wenig (nie in Ruhe)? -> ab wie viel Watt es arbeitet; sonst NaN
export function dauerndAb(W) {
  const w = W.filter(isFinite).sort((a, b) => a - b), ruhe = w[Math.floor(w.length * 0.05)];
  return w.length >= TAGESLANG && ruhe >= GRUND_W && ruhe < LEISE_W ? Math.max(LEISE_W, 2 * ruhe) : NaN;
}
// S und W wie bei ganz(), aber fuer ein Geraet, das die App nur misst -> dazu "zieht" fuer alles, was nur wenig Strom ist
export function gemessen(S, W) {
  const ab = dauerndAb(W);
  if (isFinite(ab)) return ganz(S.map((s, i) => (s === "laeuft" && W[i] < ab ? "" : s)), W).map((s, i) => (s === "" && W[i] >= GRUND_W ? "zieht" : s));
  const klein = ganz(S, W), L = ganz(S.map((s, i) => (s === "laeuft" && W[i] < LEISE_W ? "" : s)), W);   // der Lauf reicht nur um die grossen Werte herum: eine Spitze faerbt nicht den ganzen Tag
  for (let i = 0; i < L.length; i++) if (L[i] === "" && klein[i] === "laeuft") L[i] = "zieht";
  return L;
}
// Messung + ein Leser (Entity -> Zahl; Leistung in W) -> was tut es: "laeuft" | "laedt" | "versorgt" | "" (ruht) | null (kein Wert)
export function tut(z, wert) {
  const m = z.mess;
  if (!m) return null;
  const sum = (L) => { const w = (L || []).map(wert).filter(isFinite); return w.length ? w.reduce((a, b) => a + b, 0) : NaN; };
  const fehlt = entities(m).some((e) => !isFinite(wert(e)));   // fehlt ein Teil und der Rest ruht, weiss man es nicht
  if (m.art === "akku") {
    const v = m.netto ? -sum(m.netto) : (Math.abs(sum(m.laedt)) || 0) - (Math.abs(sum(m.gibt)) || 0);   // > 0 laedt
    if (m.netto ? !isFinite(v) : !isFinite(sum(m.laedt)) && !isFinite(sum(m.gibt))) return null;
    return v >= RUHE_W ? "laedt" : v <= -RUHE_W ? "versorgt" : fehlt ? null : "";
  }
  const st = m.zustand ? wert(m.zustand.e) : NaN, w = (m.e || []).map(wert).filter(isFinite);
  if (!w.length && !isFinite(st)) return null;
  const an = st > 0.3 || (m.art === "an" ? w.some((x) => x > 0.3) : w.reduce((a, b) => a + Math.abs(b), 0) >= (m.ab || 50));
  return an ? (z.platz === "auto" ? "laedt" : "laeuft") : fehlt && !isFinite(st) ? null : "";
}

// HINWEISE_ALLE_V1: derselbe Satz zu mehreren Geraeten steht einmal da, mit allen Namen davor; doppelte entfallen
export function gebuendelt(L) {
  const G = new Map();
  for (const x of L) {
    const m = /^([^:.]{2,40}): (.+)$/s.exec(x.was), k = (m ? m[2] : x.was) + "|" + x.tun;
    if (!G.has(k)) G.set(k, { n: [], satz: m ? m[2] : x.was, tun: x.tun });
    if (m && !G.get(k).n.includes(m[1])) G.get(k).n.push(m[1]);
  }
  return [...G.values()].map((g) => ({ was: (g.n.length ? g.n.join(", ") + ": " : "") + (g.n.length > 1 ? g.satz.replace("zu diesem Ger\u00e4t", "zu diesen Ger\u00e4ten") : g.satz), tun: g.tun }));
}

// KEIN_BEFUND_WEG_V1 (27.12.2026): alles, was gerade zu melden ist, steht in einem Satz -- das Wichtigste vorn, der Rest zum Aufklappen. Frueher galt bei gleichem Rang nur einer, der andere fehlte ganz.
const rang = (l) => (l.melder && l.art === "fehler" ? 4 : RANG[l.art] || 0);   // Rauch, Gas und Wasser stehen vor jeder Stoerung der App
const RANG = { zeigt: 0, ok: 0, hand: 1, hinsehen: 2, fehler: 3 };
export function satz(l) {   // das Geraet steht nur in der Ueberschrift: "Boiler: bitte hinsehen"
  const wer = /^(.+?): bitte hinsehen$/i.exec(l.text), allg = /^(Bitte hinsehen|Etwas stimmt nicht|Zur Info)$/.test(l.text), tun = l.tun || "";
  return !l.folge ? { was: l.text, tun } : wer ? { was: wer[1] + ": " + l.folge, tun } : allg ? { was: l.folge, tun } : { was: l.text, tun: (l.folge + " " + tun).trim() };
}
export function zusammen(L) {   // [Lage oder null] -> eine Lage; bei gleichem Rang gilt die Reihenfolge
  const S = L.filter(Boolean).sort((a, b) => rang(b) - rang(a));
  if (S.length < 2) return S[0] || null;
  const sig = (x) => x.was + "|" + (x.tun || ""), da = new Set([sig(satz(S[0]))]), mehr = (S[0].mehr || []).slice();
  for (const x of mehr) da.add(sig(x));
  for (const l of S.slice(1)) for (const x of (RANG[l.art] ? [satz(l)] : []).concat(l.mehr || [])) if (!da.has(sig(x))) { da.add(sig(x)); mehr.push(x); }
  return Object.assign({}, S[0], { mehr });
}
// MELDER_V1: ein Melder, den jemand auf eine eigene Kachel gelegt hat, meldet auch oben auf der Seite; neben "Alles in Ordnung" darf kein Wasser im Keller stehen
const MELDER = { moisture: ["fehler", "Wasser gemeldet"], smoke: ["fehler", "Rauch gemeldet"], carbon_monoxide: ["fehler", "Kohlenmonoxid gemeldet"], gas: ["fehler", "Gas gemeldet"], safety: ["fehler", "Gefahr gemeldet"], heat: ["fehler", "Hitze gemeldet"], problem: ["hinsehen", "St\u00f6rung gemeldet"] };
const BATTERIE_LEER = 20;   // Prozent
const MELDER_WEG_MS = 10 * 60000;   // so lange darf ein Melder nach einem Neustart fehlen
const kachelIds = (k) => [k.haupt, k.pegel].concat(k.werte || []).filter((e) => typeof e === "string" && e);
export function melder(hass, kacheln) {
  const S = (hass && hass.states) || {}, aus = [], schon = new Set();
  for (const k of kacheln || []) {
    if (k.still) continue;   // in der Einrichtung abgewaehlt, zum Beispiel ein Regensensor im Garten
    const E = kachelIds(k).filter((e) => S[e]), art = (e) => (S[e].attributes || {}).device_class, wo = (e) => ": " + k.name + ", " + ((S[e].attributes || {}).friendly_name || e);
    const M = E.filter((e) => e.startsWith("binary_sensor.") && MELDER[art(e)]);
    for (const e of M) if (S[e].state === "on" && !schon.has(e)) { schon.add(e); const [a, t] = MELDER[art(e)]; aus.push({ melder: true, art: a, text: t + wo(e), tun: a === "fehler" ? "Bitte sofort nachsehen." : "Bitte nachsehen." }); }
    for (const e of M) if (S[e].state === "unavailable" && art(e) !== "problem" && !schon.has(e) && Date.now() - Date.parse(S[e].last_changed) > MELDER_WEG_MS) { schon.add(e); aus.push({ melder: true, art: "hinsehen", text: "Melder nicht erreichbar" + wo(e), tun: "Er kann gerade nichts melden. Bitte Strom, Batterie und Funk pr\u00fcfen." }); }
    if (M.some((e) => art(e) !== "problem")) for (const e of E) if (art(e) === "battery" && !schon.has(e) && (S[e].state === "on" || (e.startsWith("sensor.") && S[e].state !== "" && +S[e].state < BATTERIE_LEER))) { schon.add(e); aus.push({ melder: true, art: "hinsehen", text: "Batterie fast leer" + wo(e), tun: "Ohne Batterie meldet der Melder nichts mehr. Bitte wechseln." }); }   // eine Stoerung meldet auch ein Speicher, dessen Ladestand kein Fall fuer neue Batterien ist
  }
  return aus;
}
function eigeneLage(hass, k, vor) {
  const E = hass.entities || {}, i = Object.keys(E).find((x) => E[x] && E[x].platform === "energiesteuerung" && E[x].translation_key === k && x.startsWith(vor));
  return i ? (hass.states || {})[i] || null : null;
}
// die eigene Pruefung der Integration (Sensor Systemcheck) gehoert in denselben Satz: es gibt nur ein "alles in Ordnung"
export function systemcheck(hass) {   // -> [Lage]
  const w = eigeneLage(hass, "schweigt", "binary_sensor."), s = eigeneLage(hass, "systemcheck", "sensor."), a = (s && s.attributes) || {};
  const stumm = w && w.state === "on" ? [{ stumm: true, art: "fehler", text: "Die App antwortet nicht", folge: String((w.attributes || {}).text || "Die Ger\u00e4te gehen von selbst in den Grundzustand."), tun: "In Home Assistant unter Einstellungen, Apps nachsehen, ob die App l\u00e4uft, und sie neu starten." }] : [];
  if (!s || (a.ampel !== "rot" && a.ampel !== "gelb")) return stumm;
  const b = [...new Set([].concat(a.befunde || [], a.hinweise || []))].map((x) => (typeof x === "string" ? x : (x && (x.text || x.klartext)) || "")).filter(Boolean);
  const K = b.map((x) => (Array.isArray(a.klar) ? a.klar : []).find((y) => y && y.roh === x) || null), n = Math.max(0, K.findIndex((x) => !x || !x.ruhig)), k = K[n];   // MELDUNG_KLAR_V1: was los ist, was zu tun ist, welcher Knopf; voran, was etwas verlangt
  const ruhig = b.length > 0 && K.every((x) => x && x.ruhig) && (Array.isArray(a.hinweise) ? a.hinweise : []).every((x) => (a.klar || []).some((y) => y && y.roh === x && y.ruhig));   // bei keinem etwas zu tun: kein Rot
  if (stumm.length && !b.length) return stumm;   // mehr als "antwortet nicht" weiss der Systemcheck dann auch nicht
  return stumm.concat({ art: a.ampel === "rot" && !ruhig ? "fehler" : "hinsehen", text: ruhig ? "Zur Info" : a.ampel === "rot" ? "Etwas stimmt nicht" : "Bitte hinsehen", folge: (k && k.was) || b[n] || a.text || "", tun: (k && k.tun) || "", knopf: k && k.knopf,
    mehr: gebuendelt(b.map((x, i) => (i === n ? null : { was: (K[i] && K[i].was) || x, tun: (K[i] && K[i].tun) || "" })).filter(Boolean)) });   // HINWEISE_ALLE_V1: hier zum Aufklappen; unter "Fuer Fachleute" standen sie nur im Fenster einer Kachel
}

class EnergiesteuerungBaender extends HTMLElement {
  static fehler = false;  // die Lage ist rot: die Seite klappt "Anhalten und Automatik" auf
  static lage = null;   // KOPF_OBEN_V1: der Satz oben im Block, die Seite zeigt ihn auch in ihrer Kopfzeile
  static _da = new Set();
  static _wasser = null;
  static get wasser() { return this._wasser; }   // SEITE_KOMPAKT_V1: das Modul wasser.js; kommt es nach dem Plan an, zeichnen die offenen Baender neu
  static set wasser(m) { if (m === this._wasser) return; this._wasser = m; for (const b of this._da) if (b._d) { b._verlaufUm = 0; b._zeichnen(); } }
  static _kacheln = [];
  static get kacheln() { return this._kacheln; }   // MELDER_V1: die eigenen Kacheln, von der Seite gesetzt
  static set kacheln(L) { if (JSON.stringify(L) === JSON.stringify(this._kacheln)) return; this._kacheln = L; for (const b of this._da) if (b._hass) { b._nutzt = b._nutztBilden(); b._zeichnen(); } }
  static satz = satz;
  static befund(hass) { return zusammen(systemcheck(hass).concat(melder(hass, this._kacheln))); }   // KEIN_BEFUND_WEG_V1: auch ohne diesen Block, wenn sein Verlauf gerade nicht zu lesen ist
  static zeigt = false;   // true, sobald die App einen Stand geliefert hat: dann braucht die Seite keine eigene Statuszeile mehr
  constructor() {
    super();
    this._hass = null; this._d = null; this._achse = null; this._zeiger = null;
    this._roh = {}; this._T0 = 0; this._verlaufUm = 0; this._holt = false; this._offen = null; this._mehr = false; this._sig = ""; this._breite = 0;
    this.attachShadow({ mode: "open" });
    this._ort = el("div", "b-ort");
    this._zieh = null; this._nachZug = 0; this._warte = null; this._raf = 0;
    this._ziehen();
    this.shadowRoot.append(this._stil(), this._ort);
    this._sicht = () => { if (document.visibilityState === "visible") this.laden(); };
  }
  set hass(h) {
    const alt = this._hass;
    this._hass = h;
    if (!alt) { this._nutzt = this._nutztBilden(); this._schutzSig = this._schutz(); this.laden(); return; }
    if (h.entities !== alt.entities || !this._nutzt) this._nutzt = this._nutztBilden();   // HA setzt hass bei jeder Aenderung im Haus: nur zeichnen, wenn eine der eigenen dabei ist
    if (h.entities !== alt.entities || this._nutzt.some((e) => h.states[e] !== alt.states[e])) this._zeichnen();
    const s = this._schutz();   // NUR_ZEIGEN_SOFORT_V1: "Nur zeigen" wurde ein- oder ausgeschaltet: gleich nachlesen, nicht erst mit dem Takt
    if (s !== this._schutzSig) { this._schutzSig = s; if (this._holt) this._nochmal = true; else this.laden(); }
  }
  _schutz() {
    const z = this._schutzId && this._hass.states[this._schutzId];
    return z ? z.state + "|" + ((z.attributes || {}).nur_zeigen === true) : "";
  }
  _nutztBilden() {
    const E = this._hass.entities || {}, eigen = Object.keys(E).filter((x) => E[x] && E[x].platform === "energiesteuerung");
    this._schutzId = eigen.find((x) => E[x].translation_key === "not_aus");
    return Array.from(new Set(eigen.concat(this._d ? this._d.zeilen.flatMap((z) => alle(z.mess).concat(z.schalter || [], this._wwFuehler(z) || [])) : [], EnergiesteuerungBaender._kacheln.flatMap(kachelIds))));
  }
  get hass() { return this._hass; }
  // SEITE_KOMPAKT_V1: das Warmwasser im Plan (Feld wasser) -- Worte und Kurve kommen aus wasser.js (static wasser, von der Seite gesetzt)
  set plan(p) { const neu = p !== this._planP; this._planP = p && typeof p === "object" ? p : null; if (neu && this._d) this._zeichnen(); }
  _ww(z) { const m = EnergiesteuerungBaender.wasser; return m ? m.ausPlan(this._planP, z.id) : null; }
  _wwFuehler(z) { const d = ((this.anzeige && this.anzeige.dinge) || []).find((x) => x && x.geraet === z.id), c = d && d.rollen && d.rollen.c; return (c && c.entity_id) || ""; }
  _wwWort(x, g) {   // "55 Grad, reicht bis 20:30"; was die Zeile zu melden hat (Stoerung, angehalten), geht vor
    const f = this._wwFuehler(x.z), st = f && (this._hass.states || {})[f], t0 = st ? zahlAus(st.state) : NaN, t = /F$/.test(this._einheit(f)) ? (t0 - 32) / 1.8 : t0, w = EnergiesteuerungBaender.wasser.worte(g).wort;
    const c = isFinite(t) && t >= 1 ? Math.round(t) + "\u00a0\u00b0C" : st ? "Messwert fehlt" : typeof g.t_c === "number" ? (g.t_quelle === "gemessen" ? "" : "etwa ") + Math.round(g.t_c) + "\u00a0\u00b0C" : "";
    return [x.t ? "l\u00e4dt" : x.z.gesperrt ? "gesperrt" : "", c, w].filter(Boolean).join(" \u00b7 ");
  }
  set achse(a) { this._achse = a && a.breite > 0 && a.T1 > a.T0 ? a : null; if (this._achse && this._achse.tag) this._tagLaden(); this._zeichnen(); }
  get achse() { return this._achse; }
  set zeiger(t) {
    const vor = this._zeiger;
    this._zeiger = typeof t === "number" ? t : null;
    if ((vor === null) !== (this._zeiger === null)) this._zeichnen();   // JETZT_WORT_V1
    this._zeigerSetzen();
  }
  get zeiger() { return this._zeiger; }
  set uhr(s) { this._uhr1 = typeof s === "string" ? s : ""; }   // die Uhrzeit zum naechsten Zeiger, wie der Zeitstrahl sie nennt (auf den Wert gerundet)
  // ZEITLINIE_UEBERALL_V1: auch auf den Baendern laesst sich die Zeitlinie greifen. Waagrecht ziehen verschiebt sie, senkrecht wischen scrollt weiter die Seite,
  // Antippen oeffnet weiter die Zeile; nur auf der Stundenleiste stellt schon das Antippen die Zeit. Wer das Element traegt, hoert "energiesteuerung-zeit" {t}
  // und setzt den Zeiger; hoert niemand zu, setzt es ihn selbst. Die Zuhoerer haengen am Rahmen: die Zeilen darin werden waehrend des Ziehens neu gebaut.
  _ziehen() {
    const o = this._ort, bei = (e, klemmen) => {
      const f = this._feld, g = this._g;
      if (!f || !g) return null;
      const x = e.clientX - f.getBoundingClientRect().left - g.l, w = g.b - g.l - g.r;
      if (!klemmen && (x < 0 || x > w)) return null;
      return g.T0 + Math.max(0, Math.min(1, x / w)) * (g.T1 - g.T0);
    };
    o.addEventListener("pointerdown", (e) => {
      if (!e.isPrimary) return;   // ein zweiter Finger stoert den ersten nicht
      this._zieh = null; this._nachZug = 0;
      const n = e.target, an = n && n.closest ? n : null;
      if (e.button || !an || !an.closest(".b-feld") || (an.closest(".b-det") && !an.closest(".b-kurve svg")) || bei(e, !!an.closest(".b-uhr")) === null) return;
      this._zieh = { id: e.pointerId, x: e.clientX, y: e.clientY, leiste: (!!an.closest(".b-skala") && !an.closest(".b-uhr")) || !!an.closest(".b-kurve svg"), zieht: false };
    });
    o.addEventListener("pointermove", (e) => {
      const z = this._zieh;
      if (e.pointerType === "mouse") o.classList.toggle("greif", !!(z && z.zieht) || this._anLinie(e));   // MAUS_ZIEHT_V1: an der Linie zeigt die Maus, dass sie sich ziehen laesst
      if (!z || z.id !== e.pointerId) return;
      if (e.pointerType === "mouse" && !(e.buttons & 1)) { this._zieh = null; return; }   // ausserhalb des Fensters losgelassen
      if (!z.zieht) {
        const dx = Math.abs(e.clientX - z.x), dy = Math.abs(e.clientY - z.y);
        if (dx < ZUG_PX || dx < dy) return;
        z.zieht = true;
        try { o.setPointerCapture(e.pointerId); } catch (x) { /* der Finger ist schon weg */ }
      }
      this._warte = bei(e, true);
      if (!this._raf) this._raf = window.requestAnimationFrame(() => { this._raf = 0; const t = this._warte; this._warte = null; if (t !== null) this._zeitMelden(t); });
    });
    const ende = (e, gilt) => {
      const z = this._zieh;
      if (!z || z.id !== e.pointerId) return;
      this._zieh = null;
      if (z.zieht) this._nachZug = Date.now();
      if (z.leiste) this._nachZug = Date.now();   // die Uhrzeit steht jetzt unter dem Finger: derselbe Tipp loest sie nicht gleich wieder
      if (gilt && (z.zieht || z.leiste)) { this._warte = null; const t = bei(e, true); if (t !== null) this._zeitMelden(t); }
    };
    o.addEventListener("pointerup", (e) => ende(e, true));
    o.addEventListener("pointercancel", (e) => ende(e, false));   // senkrecht gewischt: die Seite scrollt
    o.addEventListener("click", (e) => { if (this._nachZug && Date.now() - this._nachZug < 500) { e.stopPropagation(); e.preventDefault(); } this._nachZug = 0; }, true);   // das Loslassen nach dem Ziehen oeffnet keine Zeile (Chrome schickt den Klick nach setPointerCapture schon an den Rahmen, nicht jeder Browser)
  }
  _anLinie(e) {
    const f = this._feld, g = this._g, t = this._zeiger;
    if (!f || !g || t === null || t === undefined || !e.target.closest || !e.target.closest(".b-feld") || (e.target.closest(".b-det") && !e.target.closest(".b-kurve svg"))) return false;
    return Math.abs(e.clientX - f.getBoundingClientRect().left - g.l - this._x(t, g)) <= GREIF_PX;
  }
  _zeitMelden(t) {
    if (this.dispatchEvent(new CustomEvent("energiesteuerung-zeit", { cancelable: true, detail: { t } }))) { this._uhr1 = ""; this.zeiger = t; }
  }
  get leer() { return !this._d && !!(this._alt || this._fehler); }   // die App liefert (noch) nichts: der Zeitstrahl behaelt dann seine einfachen Balken
  connectedCallback() {
    EnergiesteuerungBaender._da.add(this);
    this._uhr = window.setInterval(() => { if (document.visibilityState === "visible") this.laden(); }, NEU_MS);
    document.addEventListener("visibilitychange", this._sicht);
    if (window.ResizeObserver) { this._ro = new ResizeObserver(() => { const b = this.clientWidth; if (b && Math.abs(b - this._breite) > 1 && !this._achse) this._zeichnen(); }); this._ro.observe(this); }
    this.laden();
  }
  disconnectedCallback() {
    EnergiesteuerungBaender._da.delete(this);
    window.clearInterval(this._uhr);
    document.removeEventListener("visibilitychange", this._sicht);
    if (this._ro) this._ro.disconnect();
  }

  async laden() {
    const h = this._hass;
    if (!h || !h.callWS || this._holt || !this.isConnected) return;
    this._holt = true;
    try {
      const d = await h.callWS({ type: "energiesteuerung/baender" }).catch((e) => ({ ok: false, grund: fehlerText(e), alt: !!(e && e.code === "unknown_command") }));
      if (d && d.ok) { this._d = d; this._nutzt = null; this._fehler = ""; this._fehlt = 0; this._gutUm = Date.now(); EnergiesteuerungBaender.zeigt = true; } else { this._fehlt = (this._fehlt || 0) + 1; this._gutUm = this._gutUm || Date.now(); this._fehler = (d && d.grund) || "unbekannt"; this._alt = !!(d && d.alt); }
      this.style.display = this._alt && !this._d ? "none" : "";   // eine aeltere App kennt die Baender nicht
      this._zeichnen();
      if (this._d) await this._verlauf();
    } finally { this._holt = false; }
    this._zeichnen();
    if (this._nochmal) { this._nochmal = false; this.laden(); }   // was gerade gelesen wurde, ist von vor dem Umschalten
  }
  // TAGE_BLAETTERN_V1: zeigt das Bild darueber einen vergangenen Tag, zeigen die Baender denselben -- was lief, wie lange; kein Plan und kein Zustand von heute
  // RUECKBLICK_GANZ_V1 (Nutzer 29.12.2026): dazu Warmwassertemperatur, Ladestand der Akkus und der Strom je Geraet, auch wo Home Assistant nur noch Stundenwerte hat
  _tagE() { return Array.from(new Set(this._d.zeilen.flatMap((z) => alle(z.mess).concat((z.mess && z.mess.soc) || [], this._wwDing(z) ? this._wwFuehler(z) || [] : [])))); }
  _wwDing(z) { return ((this.anzeige && this.anzeige.dinge) || []).some((x) => x && x.geraet === z.id && x.art === "gezeigt"); }   // dieselbe Regel wie die Kachel Warmwasser (anlagenbild.js)
  async _tagLaden() {
    const a = this._achse, k = this._d && this._tagE().join() + a.T0;
    if (!k || !this._hass || !this._hass.callWS || (this._tagK === k && !(this._tagD && !this._tagD.roh && Date.now() > this._tagNeuAb))) return;
    this._tagK = k; this._tagD = (this._tage = this._tage || new Map()).get(k) || null;
    if (this._tagD) return;
    let d;
    try { d = Object.assign({ T0: a.T0, T1: a.T1 }, await this._lesen(this._tagE(), a.T0, Math.round((a.T1 - a.T0) / SLOT), a.T1, true));
      d.weg = Date.now() - a.T1 > 48 * STUNDE && !Object.keys(d.roh).some((e) => d.roh[e].some(isFinite)); } catch (x) { d = { T0: a.T0, T1: a.T1, roh: null }; }
    if (d.roh && Date.now() - a.T1 > 6 * SLOT) { this._tage.set(k, d); if (this._tage.size > 20) this._tage.delete(this._tage.keys().next().value); }
    if (this._tagK !== k) return;
    this._tagD = d;
    if (!d.roh) this._tagNeuAb = Date.now() + 15000;   // nicht lesbar: spaeter wieder fragen, nie sofort -- _zeichnen ruft gleich wieder hierher
    this._zeichnen();
  }
  _warTag(z) {
    const D = this._tagD, E = D && D.roh ? alle(z.mess).filter((e) => D.roh[e]) : [], mehr = D && D.roh ? this._tagWerte(z, D) : {}, leer = Object.assign([], { luecken: [], gemessen: 0, t: "" }, mehr);
    if (!E.length) return leer;
    const { S, W, L, n } = this._gelaufen(z, D.roh, E, D.T0, D.T1);
    L.t = ""; L.hoch = Math.round(Math.max(0, ...W.filter(isFinite)));
    L.luecken = laeufe(S.map((w) => (w === null ? "luecke" : "")), D.T0, D.T1).filter((x) => x[1] - x[0] > 3 * SLOT);
    L.gemessen = S.filter((w) => w !== null).length / n;
    return Object.assign(L, mehr);
  }
  _tagWerte(z, D) {   // -> {kwh, soc: "20 bis 80 %", grad: "41 bis 55 Grad", punkte: [[ms, Grad, Stundenmittel]]}; was nicht gemessen ist, fehlt
    const m = z.mess, aus = {}, wert = (e, i) => (D.roh[e] && isFinite(D.roh[e][i]) ? D.roh[e][i] : D.std[e] ? D.std[e][i] : NaN), n = Math.round((D.T1 - D.T0) / SLOT);
    if (m && m.art === "watt" && (m.e || []).length && !WAERME[z.platz]) {
      let s = 0, da = 0;
      for (let i = 0; i < n; i++) { const w = m.e.reduce((q, e) => q + Math.abs(wert(e, i)) * this._faktor(e), 0); if (isFinite(w)) { s += w; da++; } }
      if (da >= 0.9 * n) aus.kwh = s / 12000;
    }
    if (m && m.soc && m.soc[0]) aus.soc = vonBis(Array.from({ length: n }, (_, i) => wert(m.soc[0], i)), "%");
    const f = this._wwDing(z) ? this._wwFuehler(z) : "", WM = EnergiesteuerungBaender.wasser;
    if (f && WM) {
      const inF = /F$/.test(this._einheit(f)), P = [], R = D.roh[f] || [], H = D.std[f];
      for (let i = 0; i < n; i++) {
        const mitte = H && i % 12 === 6 && !R.slice(i - 6, i + 6).some(isFinite), v = mitte ? H[i] : R[i];   // eine Stunde ohne feine Werte: ihr Mittel, einmal in der Mitte
        P.push([D.T0 + (mitte ? i : i + 0.5) * SLOT, inF ? (v - 32) / 1.8 : v, mitte]);
      }
      aus.punkte = P;
      aus.grad = vonBis(WM.sauber(P).map((p) => p[1]), "\u00b0C");
    }
    return aus;
  }
  _wortTag(war, z) {
    if (!this._tagD) return "wird geladen \u2026";
    if (!this._tagD.roh) return "gerade nicht lesbar";
    if (war.soc) return war.soc;
    if (war.punkte) return [war.grad, z.mess && (war.gemessen || war.kwh !== undefined) ? this._dauerTag(war) : ""].filter(Boolean).join(" \u00b7 ") || this._dauerTag(war);
    return this._dauerTag(war);
  }
  _dauerTag(war) {
    if (!war.gemessen) return war.kwh !== undefined ? kwhWort(war.kwh) : this._tagD.weg ? "nicht mehr aufgezeichnet" : "keine Daten";
    const m = (k) => Math.round(war.reduce((q, w) => q + (!k === (w[2] === "zieht") ? w[1] - w[0] : 0), 0) / 60000), l = m(true), t = l || m(false);
    return (t ? (l ? "" : "etwas Strom, ") + (t >= 60 ? Math.floor(t / 60) + " h" + (t % 60 ? " " + (t % 60) + " min" : "") : t + " min") : "aus") + (war.gemessen < 0.9 ? ", l\u00fcckenhaft" : "");
  }
  async _verlauf() {
    const h = this._hass, E = Array.from(new Set(this._d.zeilen.flatMap((z) => alle(z.mess).concat(this._wwFuehler(z) || [])))), jetzt = Date.now();
    if (!E.length || (jetzt - this._verlaufUm < VERLAUF_MS && E.every((e) => e in this._roh) && !(this._ohne || []).some((e) => h.states[e]))) return;   // eine Entity, die hass eben noch nicht trug, wird nachgeholt
    const T0 = Math.floor((jetzt - VOR) / SLOT) * SLOT, n = Math.ceil((jetzt - T0) / SLOT);
    try {
      const { roh } = await this._lesen(E, T0, n, jetzt);
      this._ohne = E.filter((e) => !h.states[e]);
      this._roh = roh; this._T0 = T0; this._verlaufUm = jetzt; this._vFehler = "";
    } catch (x) { this._vFehler = "Der Verlauf ist gerade nicht lesbar."; this._verlaufUm = jetzt - VERLAUF_MS + NEU_MS; }
  }
  // was die App an diesem Geraet an dem Tag verstellt hat, aus ihrer Aufzeichnung (energiesteuerung/stellt); gefragt wird erst, wenn eine Zeile offen ist
  _stelltHolen() {
    const s = this._stellt;
    if (s && (s.holt || Date.now() - s.um < (s.d ? VERLAUF_MS : NEU_MS))) return s;
    const neu = this._stellt = { d: s ? s.d : null, um: Date.now(), holt: true };
    this._hass.callWS({ type: "energiesteuerung/stellt" }).catch(() => null).then((d) => { neu.d = d && d.ok && Array.isArray(d.vorgaenge) ? d : null; neu.um = Date.now(); neu.holt = false; this._zeichnen(); });
    return neu;
  }
  _geregelt(z, g) {   // -> [Zeilen]
    const s = this._stelltHolen(), d = s.d;
    if (!d) return [s.holt ? "wird geladen \u2026" : "Gerade nicht lesbar."];
    const V = d.vorgaenge.filter((v) => v && z.sw.indexOf(v.sw) >= 0 && typeof v.satz === "string" && isFinite(Date.parse(v.um))).sort((a, b) => Date.parse(a.um) - Date.parse(b.um));
    const L = V.filter((v) => Date.parse(v.um) >= g.T0 && Date.parse(v.um) < g.T1), tage = Number(d.tage) || 7;
    const ab = Math.max(Date.now() - tage * 24 * STUNDE, V.length >= STELLT_MAX || d.vorgaenge.length >= STELLT_ALLE ? Date.parse((V[0] || d.vorgaenge[d.vorgaenge.length - 1]).um) : 0), weg = "Die App hebt h\u00f6chstens " + tage + " Tage auf, was sie verstellt hat.";
    if (!L.length) return [g.T0 < ab ? weg : "F\u00fcr diesen Tag ist keine \u00c4nderung aufgezeichnet."];
    const zeile = (v) => hm(Date.parse(v.um)) + " " + v.satz.replace(/\.$/, "") + (v.ok === false ? ", nicht angenommen" : v.folgt === false ? ", das Ger\u00e4t folgte nicht" : "") + (v.grund ? ". " + String(v.grund).replace(/\.$/, "") : "") + ".";
    return L.slice(0, 12).map(zeile).concat(L.length > 12 ? ["und " + (L.length - 12) + " weitere \u00c4nderungen"] : [], g.T0 < ab ? [weg] : []);
  }
  async _lesen(E, T0, n, jetzt, stunden) {   // die Entities E je Slot von T0 bis jetzt (= Ende); stunden: dazu std, die Stundenwerte dort, wo es keine feinen mehr gibt
    const h = this._hass, roh = {}, std = {}, von = { start_time: new Date(T0).toISOString(), end_time: new Date(jetzt).toISOString() };
    {
      const Z = E.filter((e) => e.startsWith("sensor.") && (((h.states[e] || {}).attributes) || {}).unit_of_measurement);
      const st = Z.length ? (await h.callWS(Object.assign({ type: "recorder/statistics_during_period", statistic_ids: Z, period: "5minute", types: ["mean", "min"], units: {} }, von))) || {} : {};
      const WM = EnergiesteuerungBaender.wasser, ww = new Set(this._d.zeilen.map((z) => this._wwFuehler(z)));   // AUSSETZER_V1
      const fuellen = (L, e, breit) => {
        const a = new Array(n).fill(NaN);
        for (const x of L) { const i = Math.round(((typeof x.start === "number" ? (x.start < 1e11 ? x.start * 1000 : x.start) : Date.parse(x.start)) - T0) / SLOT); if (x.mean !== null) for (let k = Math.max(0, i); k < Math.min(n, i + breit); k++) a[k] = WM && ww.has(e) && typeof x.min === "number" && WM.zuKalt(x.min, this._einheit(e)) ? -99 : Number(x.mean); }
        return a;
      };
      for (const e of Z) {
        if (!Array.isArray(st[e]) || !st[e].length) continue;
        roh[e] = fuellen(st[e], e, 1);
      }
      const K = stunden ? Z.filter((e) => !roh[e] || !roh[e].slice(0, 12).some(isFinite)) : [];
      const hs = K.length ? (await h.callWS(Object.assign({ type: "recorder/statistics_during_period", statistic_ids: K, period: "hour", types: ["mean", "min"], units: {} }, von))) || {} : {};
      for (const e of K) if (Array.isArray(hs[e]) && hs[e].length) { std[e] = fuellen(hs[e], e, 12); roh[e] = roh[e] || new Array(n).fill(NaN); }
      const R = E.filter((e) => !roh[e]);
      const hi = R.length ? (await h.callWS(Object.assign({ type: "history/history_during_period", entity_ids: R, minimal_response: true, no_attributes: true, significant_changes_only: false }, von))) || {} : {};
      for (const e of R) roh[e] = WM && ww.has(e) ? slots(hi[e], T0, n, jetzt, (s) => { const v = zahlAus(s); return WM.zuKalt(v, this._einheit(e)) ? -1e9 : v; }) : slots(hi[e], T0, n, jetzt, this._lies(e));   // so tief, dass schon eine Sekunde Aussetzer den ganzen Abschnitt ungueltig macht
    }
    return { roh, std };
  }
  _lies(e) { const z = this._d && this._d.zeilen.find((x) => x.mess && x.mess.zustand && x.mess.zustand.e === e); return z ? statusAuf(z.mess.zustand.an || []) : zahlAus; }
  _einheit(e) { return String((((this._hass.states || {})[e] || {}).attributes || {}).unit_of_measurement || "").trim(); }
  _faktor(e) { const u = String((((this._hass.states || {})[e] || {}).attributes || {}).unit_of_measurement || "").trim(); return u === "kW" ? 1000 : u === "MW" ? 1e6 : 1; }
  _art(z) {
    const watt = !GENAU[z.platz] && !!z.mess && z.mess.art === "watt" && !z.mess.zustand, nur = watt && !(z.sw && z.sw.length);   // ZIEHT_STROM_V1: was die App selbst einschaltet, "laeuft" auch mit wenig Watt
    return { watt, nur };
  }
  _gelaufen(z, roh, E, T0, T1) {   // S: was es je Abschnitt tat, W: Leistung je Abschnitt, L: die Laeufe von T0 bis T1
    const { watt, nur } = this._art(z), f = {}, n = roh[E[0]].length, S = [];
    for (const e of E) f[e] = this._faktor(e);
    for (let i = 0; i < n; i++) S.push(tut(z, (e) => (roh[e] ? roh[e][i] * f[e] : NaN)));
    const W = watt ? S.map((_, i) => z.mess.e.reduce((a, e) => a + (roh[e] ? Math.abs(roh[e][i]) * f[e] : NaN), 0)) : [];
    return { S, W, n, L: laeufe(nur ? gemessen(S, W) : watt ? ganz(S, W) : S, T0, T1) };
  }
  _war(z) {
    const E = alle(z.mess).filter((e) => this._roh[e]), { watt, nur } = this._art(z);
    if (!E.length) { const t = this._jetzt(z), w = nur ? this._watt(z) : NaN; return Object.assign([], { luecken: [], gemessen: 0, hoch: Math.round(w), t: t && w < LEISE_W ? "zieht" : t }); }
    const { S, W, L, n } = this._gelaufen(z, this._roh, E, this._T0, Date.now()), l = L[L.length - 1];
    let t = this._jetzt(z);
    const ab = watt ? nebenAb(W) : NaN;
    if (watt && t === "" && l && Date.now() - l[1] < NACHLAUF_MS && this._watt(z) >= ab) t = "laeuft";   // mitten im Lauf, gerade zwischen zwei Heizphasen; ist die Ruhe unbekannt (NaN), gilt nur die volle Leistung
    if (nur) L.hoch = Math.round(Math.max(this._watt(z) || 0, ...W.filter(isFinite)));
    if (nur && t !== null) {
      const w = this._watt(z), da = dauerndAb(W);
      if (isFinite(da) && isFinite(w)) t = w >= da ? "laeuft" : w >= GRUND_W ? "zieht" : "";
      else if (t && w < LEISE_W && !(l && l[2] === "laeuft" && Date.now() - l[1] < NACHLAUF_MS)) t = "zieht";
    }
    L.t = t;
    if (l && t === l[2] && Date.now() - l[1] < NACHLAUF_MS) l[1] = Date.now();   // die Statistik haengt bis zu zehn Minuten nach
    L.luecken = laeufe(S.map((w) => (w === null ? "luecke" : "")), this._T0, Date.now()).filter((x) => x[1] - x[0] > 3 * SLOT);
    L.gemessen = S.filter((w) => w !== null).length / n;
    return L;
  }
  _watt(z) { return z.mess.e.reduce((a, e) => { const s = (this._hass.states || {})[e]; return a + (s ? Math.abs(zahlAus(s.state)) * this._faktor(e) : NaN); }, 0); }
  _jetzt(z) { return tut(z, (e) => { const s = (this._hass.states || {})[e]; return s ? this._lies(e)(s.state) * this._faktor(e) : NaN; }); }
  _wort(z, t, n, eng) {
    if (z.zustand === "fehler") return z.wort || "reagiert nicht";
    if (z.wort && t && z.wort.indexOf("Automatik ") === 0) return eng ? z.wort : wasWort(z, t) + " \u00b7 " + z.wort;   // TEILS_AUS_V1: ein Akku, der gerade laedt, verschweigt sonst, dass seine Automatik aus ist
    if (z.wort && !t) return z.wort;
    if (n && n[2] === "anheizen" && !t && tag(n[0], Date.now()) === "heute") { const jz = n[0] <= Date.now(); return z.fuellungen === 2 ? (jz ? "jetzt" : "ab " + hm(n[0])) + " zwei F\u00fcllungen" : jz ? "bitte jetzt anheizen" : "bitte ab " + hm(n[0]) + " anheizen"; }   // HOLZ_ZWEI_V1
    const soc = z.mess && z.mess.soc && z.mess.soc[0] && (this._hass.states || {})[z.mess.soc[0]], p = soc ? Number(soc.state) : NaN;
    const a = t === null ? (z.mess ? "Messwert fehlt" : z.gesperrt ? "gesperrt" : "") : t ? (eng && KURZ[t]) || wasWort(z, t) : z.haelt ? "spart Strom auf" : z.mess && z.mess.art === "akku" ? "ruht" : z.platz === "auto" && z.grund === "Nicht angesteckt" ? "nicht angesteckt" : "aus";
    return (isFinite(p) ? Math.round(p) + " %" + (a ? " \u00b7 " : "") : "") + a;
  }

  _geo() {
    const a = this._achse, jetzt = Date.now();
    if (a) return { T0: a.T0, T1: a.T1, jetzt: a.jetzt || jetzt, l: a.links, r: a.rechts, b: a.breite, schmal: a.links < 100, eigen: false };
    this._breite = this.clientWidth || 800;
    const s = this._breite < 600;
    return { T0: jetzt - VOR, T1: jetzt + (s ? NACH_SCHMAL : NACH), jetzt, l: s ? 34 : 230, r: 24, b: this._breite - 2, schmal: s, eigen: true };
  }
  _zeichnen() {
    if (!this._hass || !this.isConnected) return;
    const g = this._geo(), d = this._d;
    if (g.b < 50) return;
    const TG = !!(this._achse && this._achse.tag);   // TAGE_BLAETTERN_V1
    if (TG && d) this._tagLaden();
    const Z = d && TG ? d.zeilen.filter((z) => z.mess || this._wwDing(z)).map((z) => { const war = this._warTag(z); return { z: Object.assign({}, z, { zustand: "zeigt" }), war, t: "", plan: [], voll: [], wort: this._wortTag(war, z) }; }) : d ? d.zeilen.map((z) => {
      const war = this._war(z), t = war.t, voll = z.plan.map((p) => [p[0] * 1000, p[1] * 1000, p[2]]).filter((p) => p[1] > g.jetzt && !(z.platz === "holzkessel" && t === "" && p[2] === "laeuft")), plan = voll.filter((p) => p[0] < g.T1);
      return { z, war, t, plan, voll };   // PLAN_VOLL_V1: aufgeklappt steht alles Eingeplante, auch was am Handy rechts neben dem Bild liegt
    }) : [];
    const w0 = this._eigen("schweigt", "binary_sensor."), stumm = !!(w0 && w0.state === "on"), veraltet = !!(d && d.stand && Date.now() - d.stand * 1000 > ALT_MS) || ((this._fehlt || 0) >= 2 && Date.now() - this._gutUm > WARTE_NEU_MS), unklar = stumm || veraltet;   // NEUSTART_STILL_V1: ein Neustart der App dauert keine f\u00fcnf Minuten
    this._unklar = unklar;
    if (unklar && !TG) for (const x of Z) { x.plan = x.voll = []; if (x.z.zustand === "ok") x.z = Object.assign({}, x.z, { zustand: "unklar" }); }
    if (!TG) for (const x of Z) if (x.z.zustand === "ok" && x.z.mess && x.t === null) x.z = Object.assign({}, x.z, { zustand: "unklar" });   // kein Messwert: kein gruener Haken
    if (!TG) for (const x of Z) x.wort = this._wort(x.z, x.t, x.plan[0], g.b < 340);
    const W = Z.filter((x) => (x.ww = TG ? (this._wwDing(x.z) ? {} : null) : this._ww(x.z)));   // SEITE_KOMPAKT_V1: das Warmwasser steht zuerst, gleich unter der Akkukurve
    for (const x of W) {
      if (W.length === 1) x.z = Object.assign({}, x.z, { name: "Warmwasser", geraetename: x.z.name });
      if (!TG && (x.z.zustand === "ok" || x.z.zustand === "zeigt") && !x.z.wort) x.wort = this._wwWort(x, x.ww);
    }
    if (W.length) Z.sort((a, b) => (b.ww ? 1 : 0) - (a.ww ? 1 : 0));
    const sc = systemcheck(this._hass), mel = melder(this._hass, EnergiesteuerungBaender._kacheln);
    if (unklar && !stumm) sc.unshift({ art: "hinsehen", text: "Die App nennt gerade keinen neuen Stand", folge: this._fehler || "" });
    const sig = JSON.stringify([Math.round(g.T0 / 60000), Math.round(g.T1 / 60000), Math.round(g.jetzt / 60000), g.l, g.r, g.b, Z.map((x) => [x.z, x.war, x.war.luecken, x.wort, x.voll, x.ww && x.ww.ab, x.war.kwh]), d && d.lage, d && d.plan, this._zeiger === null, this._fehler, this._vFehler, sc, mel, veraltet, this._offen, this._mehr, this._legende, TG, TG && this._stellt && [this._stellt.um, this._stellt.holt]]);
    if (sig === this._sig) return;
    this._sig = sig; this._wwk = null;
    const wurzel = this.shadowRoot, fk = wurzel.activeElement && wurzel.activeElement.getAttribute("data-k");
    const k = el("div", "b-karte" + (g.schmal ? " schmal" : ""));
    k.style.setProperty("--l", g.l + "px"); k.style.setProperty("--r", g.r + "px");
    const ko = this._kopf(d, sc.concat(mel), veraltet), ruhig = /^(ok|zeigt)$/.test(ko.getAttribute("data-art"));   // SEITE_KOMPAKT_V1: ist nichts zu melden, steht der Satz schon in der Zeile ganz oben
    if (!ruhig || !d || g.eigen) k.appendChild(ko);
    if (d) {
      const weg = (x) => !!this._tagD.weg && x.war.kwh === undefined;
      const still = (x) => TG ? !!this._tagD && !!this._tagD.roh && !x.war.length && (x.war.gemessen >= 0.9 || weg(x)) && !x.ww && !x.war.soc : (x.z.zustand === "ok" || x.z.zustand === "zeigt" || x.z.zustand === "unklar") && !x.ww && (x.z.platz === "hausakku" ? !g.eigen && !x.plan.length : (KREIS[x.z.platz] && !x.plan.length) || (!x.war.length && !x.plan.length && (x.z.mess ? x.t === "" : true)));   // SEITE_KOMPAKT_V1: der Hausakku ohne Band steht bei den weiteren, seine Kurve ist direkt darueber
      const vorn = Z.filter((x) => !still(x)), rest = Z.filter(still), feld = el("div", "b-feld");
      this._feld = feld;
      const sk = g.eigen ? this._skala(g) : this._leiste(g);
      this._ub = el("button", "b-uhr"); this._ub.type = "button"; this._ub.setAttribute("data-k", "uhr"); this._ub.addEventListener("click", () => this._zeitMelden(null));
      sk.appendChild(this._ub);
      feld.appendChild(sk);
      for (const x of vorn) feld.append(...this._zeile(x, g));
      if (rest.length > 1) {
        const b = el("button", "b-zeile b-rest"); b.type = "button"; b.setAttribute("data-k", "mehr"); b.setAttribute("aria-expanded", String(this._mehr));
        b.append(el("span", "b-rest-text", rest.length + " weitere Ger\u00e4te" + (TG ? (this._tagD.weg ? ": Zeiten nicht mehr aufgezeichnet" : ": an diesem Tag aus") : unklar ? "" : ": alles wie vorgesehen")), el("span", "b-pfeil", this._mehr ? "\u2303" : "\u2304"));
        b.addEventListener("click", () => { this._mehr = !this._mehr; this._zeichnen(); });
        feld.appendChild(b);
        if (this._mehr) for (const x of rest) feld.append(...this._zeile(x, g));
      } else for (const x of rest) feld.append(...this._zeile(x, g));
      this._zl = el("div", "b-zeiger"); feld.appendChild(this._zl);
      k.append(feld, this._zeichen(Z.some((x) => x.plan.some((p) => p[2] === "anheizen")), Z.some((x) => x.t === "zieht" || x.war.some((w) => w[2] === "zieht"))));
    }
    this._ort.replaceChildren(k);
    this._namenKuerzen();
    this._g = g;
    this._obenSetzen();
    this._zeigerSetzen();
    if (fk) { const b = Array.from(this._ort.querySelectorAll("[data-k]")).find((x) => x.getAttribute("data-k") === fk); if (b) b.focus({ preventScroll: true }); }
  }
  // NAME_GANZ_V1: passt ein Name am kleinen Handy nicht in seine zwei Zeilen, faellt die Mitte weg, nicht das Ende -- "... am Fenster links" und "... rechts" bleiben zu unterscheiden; angetippt steht er ganz da
  _namenKuerzen() {
    for (const b of this._ort.querySelectorAll(".b-nt b")) {
      const passt = () => b.scrollHeight <= b.clientHeight + 1 && b.scrollWidth <= b.clientWidth + 1;
      if (!b.clientHeight || passt()) continue;
      const Z = Array.from(b.textContent), zeile = b.closest(".b-zeile"), d = zeile.nextElementSibling;
      let u = 4, o = Z.length - 1;
      while (u < o) {   // die laengste Fassung, die passt
        const n = Math.ceil((u + o) / 2), e = Math.floor(n / 2);
        b.textContent = Z.slice(0, n - e).join("").trimEnd() + "\u2026" + Z.slice(-e).join("").trimStart();
        if (passt()) u = n; else o = n - 1;
      }
      const e = Math.floor(u / 2), vorn = Z.slice(0, u - e).join(""), hinten = Z.slice(-e).join("");   // angeschnittene Worte ganz weg, solange auf jeder Seite eines bleibt
      b.textContent = (/\S\s/.test(vorn) ? vorn.replace(/\s\S*$/, "") : vorn) + " \u2026 " + (/\s\S/.test(hinten) ? hinten.replace(/^\S*\s+/, "") : hinten);
      if (!passt()) b.textContent = vorn.trimEnd() + "\u2026" + hinten.trimStart();
      b.title = Z.join(""); b.setAttribute("aria-label", b.title);
      if (d && d.getAttribute("data-rolle") === "detail") d.prepend(el("b", "b-ganz", b.title));
    }
  }
  _x(t, g) { return (Math.max(g.T0, Math.min(g.T1, t)) - g.T0) / (g.T1 - g.T0) * (g.b - g.l - g.r); }
  _wwWert() {   // WERT_ZUR_ZEIT_V1: die Temperatur zur Zeitlinie, ueber der Kurve
    if (!this._wwk) return;
    const t = this._zeiger, w = this._wwk.s.zeigen(t), wann = t === null ? "" : tag(t, Date.now());
    this._wwk.w.textContent = w ? wann.replace(/^./, (q) => q.toUpperCase()) + " " + (this._uhr1 || hm(t)) + ": " + w : "Kurve antippen: Temperatur zu dieser Zeit";
  }
  _zeigerSetzen() {
    this._wwWert();
    if (!this._zl || !this._g) return;
    const TG = !!(this._achse && this._achse.tag), t = this._zeiger, g = this._g, an = t !== null && t >= g.T0 && t <= g.T1;
    this._zl.style.display = this._ub.style.display = an ? "" : "none";
    if (!an) return;
    const x = g.l + this._x(t, g), wann = tag(t, Date.now()), u = (wann === "heute" || TG ? "" : wann + " ") + (this._uhr1 || hm(t));
    this._zl.style.left = x + "px";
    if (this._ub.textContent !== u) { this._ub.textContent = u; this._ub.setAttribute("aria-label", u + (TG ? ", zur\u00fcck zum ganzen Tag" : ", zur\u00fcck zu jetzt")); }
    const h = this._ub.offsetWidth / 2;   // die Uhrzeit bleibt ganz im Bild
    this._ub.style.left = Math.max(h + 4, Math.min(g.b - h - 4, x)) + "px";
  }
  _eigen(k, vor) { return eigeneLage(this._hass, k, vor); }
  _kopf(d, sc, alt_) {
    const war = alt_ && d && d.lage && RANG[d.lage.art] ? [satz(d.lage)].concat(d.lage.mehr || []).map((x) => ({ was: "Zuletzt gemeldet: " + x.was, tun: x.tun || "" })) : [];   // ein alter Stand steht nie vorn und nie als heutiger
    let l = zusammen(sc.filter((x) => x.stumm).concat(d && !(alt_ && sc.length) ? d.lage : null, sc.filter((x) => !x.stumm)));
    if (l && war.length && sc.length) l = Object.assign({}, l, { mehr: (l.mehr || []).concat(war) });
    if (!l && this._fehler && Date.now() - this._gutUm <= WARTE_NEU_MS) l = { art: "zeigt", text: "Warte auf die App", folge: "Nach einem Neustart dauert das ein paar Minuten." };   // NEUSTART_STILL_V1
    if (!l) l = { art: this._fehler ? "hinsehen" : "zeigt", text: this._fehler ? "Die App nennt gerade keinen Stand" : "l\u00e4dt \u2026", folge: this._fehler };
    const k = el("div", "b-kopf z-" + l.art), t = el("div", "b-ktext"), alt = d && d.stand ? Date.now() - d.stand * 1000 : 0;
    k.setAttribute("data-rolle", "lage"); k.setAttribute("data-art", l.art);
    t.appendChild(el("div", "b-lage", l.text));
    if (l.folge) t.appendChild(el("div", "b-folge", l.folge));
    if (l.tun) t.appendChild(el("div", "b-tun", l.tun));
    if (l.mehr && l.mehr.length) {
      const m = el("details", "b-mehrh"); m.open = this._mehrAuf === true;
      m.appendChild(el("summary", "", l.mehr.length === 1 ? "Ein weiterer Hinweis" : l.mehr.length + " weitere Hinweise"));
      for (const x of l.mehr) { const z = el("div", "b-folge", x.was); if (x.tun) z.appendChild(el("div", "", x.tun)); m.appendChild(z); }
      m.addEventListener("toggle", () => { this._mehrAuf = m.open; });
      t.appendChild(m);
    }
    const admin = !!(this._hass && this._hass.user && this._hass.user.is_admin);
    if (admin && (l.knopf === "neustart" || l.knopf === "geraete")) {   // MELDUNG_KLAR_V1: die Seite fuehrt den Knopf aus (panel.js)
      const kn = el("button", "b-los", l.knopf === "neustart" ? "App neu starten" : "Einrichtung \u00f6ffnen");
      kn.type = "button"; kn.setAttribute("data-k", "kopf-" + l.knopf);
      kn.addEventListener("click", () => this.dispatchEvent(new CustomEvent("energiesteuerung-baender", { detail: { was: l.knopf }, bubbles: true, composed: true })));
      t.appendChild(kn);
    }
    EnergiesteuerungBaender.fehler = [alt_ || !d ? null : d.lage].concat(sc, l).some((x) => x && x.art === "fehler" && !x.melder);   // Wasser im Keller ist kein Anlass, die Automatik anzuhalten
    EnergiesteuerungBaender.lage = { art: l.art, text: l.text || "", folge: l.folge || "", tun: l.tun || "", mehr: (l.mehr || []).map((x) => x.was), stand: d && d.stand ? d.stand * 1000 : 0 };   // KOPF_OBEN_V1: derselbe Zustand oben auf der Seite
    this.dispatchEvent(new CustomEvent("energiesteuerung-baender", { detail: { was: "lage" }, bubbles: true, composed: true }));
    k.append(this._punkt(l.art, true), t, el("span", "b-stand" + (alt > 5 * NEU_MS ? " alt" : ""), d && d.stand ? "Stand " + hm(d.stand * 1000) : ""));
    return k;
  }
  _punkt(z, gross) { const p = el("span", "b-punkt p-" + z + (gross ? " gross" : ""), ZEICHEN[z] || ""); p.setAttribute("role", "img"); p.setAttribute("aria-label", ZWORT[z] || ""); p.title = ZWORT[z] || ""; return p; }
  // Stundenleiste ueber den Zeilen, wenn die Achse vom Zeitstrahl kommt: bleibt beim Scrollen stehen und traegt die Uhrzeit der Zeitlinie
  _leiste(g) {
    const s = el("div", "b-skala b-leiste"), d = new Date(g.T0), je = g.schmal ? 6 : 3;
    s.title = "Antippen oder ziehen: andere Zeit";
    d.setMinutes(0, 0, 0); d.setHours(d.getHours() + 1);
    for (; d.getTime() < g.T1; d.setHours(d.getHours() + 1)) if (d.getHours() % je === 0 && g.T1 - d.getTime() > STUNDE && d.getTime() - g.T0 > STUNDE) {
      const h = d.getHours(), e = el("span", h ? "b-t" : "b-t tag", h ? String(h) : ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"][d.getDay()]);
      e.style.left = g.l + this._x(d.getTime(), g) + "px"; s.appendChild(e);
    }
    return s;
  }
  // Wo die feste Kopfzeile von Home Assistant endet: darunter bleibt die Stundenleiste stehen. Ohne eine solche Zeile gilt der obere Rand.
  _obenSetzen() {
    let n = this, unten = 0;
    while (!unten) {
      const w = n.getRootNode();
      if (!w || !w.host) break;
      n = w.host;
      for (const q of w === this.shadowRoot ? [] : w.querySelectorAll(".header, .toolbar, header, ha-top-app-bar-fixed")) {
        const k = (q.shadowRoot && q.shadowRoot.querySelector("header")) || q, r = k.getBoundingClientRect(), wo = getComputedStyle(k).position;
        if ((wo === "fixed" || wo === "sticky") && r.width > 0 && r.top <= 1 && r.bottom > 0 && r.bottom < 200) { unten = Math.round(r.bottom) - 1; break; }
      }
    }
    this.style.setProperty("--b-oben", unten + "px");
  }
  _skala(g) {
    const s = el("div", "b-skala"), f = (t, x, k) => { const e = el("span", k, x); e.style.left = g.l + this._x(t, g) + "px"; s.appendChild(e); };
    const d = new Date(g.T0); d.setMinutes(0, 0, 0); d.setHours(d.getHours() + 1);
    const je = g.schmal ? 12 : 6;
    for (; d.getTime() < g.T1; d.setHours(d.getHours() + 1)) if (d.getHours() % je === 0 && Math.abs(d.getTime() - g.jetzt) > 2 * STUNDE && g.T1 - d.getTime() > STUNDE && d.getTime() - g.T0 > STUNDE) f(d.getTime(), d.getHours() ? d.getHours() + " Uhr" : ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"][d.getDay()], d.getHours() ? "b-t" : "b-t tag");
    f(g.jetzt, "jetzt", "b-jt");
    s.append(el("span", "b-war", "Das war"), el("span", "b-wird", "Geplant"));
    return s;
  }
  // FARBEN_V1: [Farbe, Schrift darauf] der Sache, zu der die Zeile gehoert -- erst Warmwasser aus Strom, dann der Platz, dann was das Geraet laut Einrichtung ist, sonst ein Geraet. Nie nach dem Namen.
  _farbe(z) {
    const d = ((this.anzeige && this.anzeige.dinge) || []).find((x) => x && (x.id === z.id || x.geraet === z.id)) || {};
    const s = (d.strom && d.strom.in) || d.sache;   // ein Elektroboiler am Platz des Heizstabs bleibt Warmwasser, wie im Verlauf
    return (s === "wwstrom" && SACHE.wwstrom) || SACHE[z.platz] || SACHE[s] || SACHE.geraete;
  }
  _zeile(x, g) {
    const { z, war, plan, wort } = x, auf = this._offen === z.id, b = el("button", "b-zeile"), nm = el("span", "b-nm"), nt = el("span", "b-nt");
    const bf = this._farbe(z);   // FARBEN_V1
    b.style.setProperty("--bf", bf[0]); b.style.setProperty("--bt", bf[1]); b.style.setProperty("--bo", bf[1] === "#fff" ? "0 0 2px rgba(0,0,0,.6)" : "none");
    b.type = "button"; b.setAttribute("data-k", "z" + z.id); b.setAttribute("data-geraet", z.id); b.setAttribute("data-platz", z.platz || ""); b.setAttribute("data-zustand", z.zustand); b.setAttribute("aria-expanded", String(auf));
    nt.append(el("b", "", z.name), el("span", "b-wort", (!(this._achse && this._achse.tag) && this._zeiger !== null && z.mess && wort && wort !== z.wort && !/^bitte /.test(wort) ? "jetzt " : "") + wort));
    nm.append(this._punkt(z.zustand), nt);
    b.appendChild(nm);
    const kurve = z.platz === "hausakku";   // seinen Verlauf zeigt die Akku-Kurve im Diagramm; ein Band hat er nur, wenn das Laden aus dem Netz eingeplant ist
    const ohne = !!(this._achse && this._achse.tag && this._tagD && this._tagD.roh) && !war.gemessen;   // RUECKBLICK_GANZ_V1: keine Zeiten, also auch kein leeres Band
    if ((kurve && !plan.length) || ohne) b.classList.add("b-kurz");
    if ((!kurve || plan.length) && !ohne) {
      const band = el("span", "b-band"), W = g.b - g.l - g.r;
      band.appendChild(el("span", "b-ruht"));
      const seg = (a, e, w, k) => {
        const l = this._x(a, g), r = this._x(e, g);
        if (r <= l) return;
        const s = el("span", "b-s w-" + w + (k ? " " + k : "")), br = Math.max(3, r - l), txt = [wasWort(z, w), KURZ[w]].find((q) => q && q.length * 7 + 10 < br);
        s.style.left = Math.min(l, W - 3) + "px"; s.style.width = br + "px";
        if (txt) s.textContent = txt;
        s.title = wasWort(z, w) + " " + spanne(a, e, g.jetzt) + (k ? " (geplant)" : "");
        band.appendChild(s);
      };
      if (!kurve) for (const w of war.luecken) if (w[1] > g.T0) { const s = el("span", "b-luecke"), l = this._x(w[0], g); s.style.left = l + "px"; s.style.width = this._x(w[1], g) - l + "px"; s.title = "nicht aufgezeichnet"; band.appendChild(s); }
      if (!kurve) for (const w of war) if (w[1] > g.T0) seg(w[0], w[1], w[2]);
      for (const p of plan) seg(Math.max(p[0], g.jetzt), p[1], p[2], "plan");
      if ((KREIS[z.platz] || z.bedarf) && !plan.length && !(this._achse && this._achse.tag)) { const s = el("span", "b-kp", z.bedarf ? (z.voraus_fehlt ? "Vorrat nur mit Sonne" : "nach Bedarf") : "nicht geplant"); s.style.left = this._x(g.jetzt, g) + 10 + "px"; band.appendChild(s); }
      const zk = el("span", "b-zk"); zk.style.left = this._x(g.jetzt, g) + "px";
      if (!(this._achse && this._achse.tag)) band.prepend(zk);
      b.appendChild(band);
    }
    if (kurve && !g.schmal) b.appendChild(el("span", "b-siehe", "siehe Akku-Kurve im Diagramm"));
    b.appendChild(el("span", "b-pfeil", auf ? "\u2303" : "\u203a"));
    b.addEventListener("click", () => { this._offen = auf ? null : z.id; this._zeichnen(); });
    return auf ? [b, this._detail(x, g)] : [b];
  }
  _detail(x, g) {
    const { z, war, voll: plan, t, wort } = x, box = el("div", "b-det"), j = g.jetzt, r = (k, fett, ...zeilen) => {
      const e = el("div", "b-dz"), w = el("div"); e.append(el("div", "b-dk", k), w);
      if (fett) w.appendChild(el("b", "", fett));
      for (const s of zeilen) if (s) w.appendChild(el("div", "", s));
      box.appendChild(e);
    };
    box.setAttribute("data-rolle", "detail");
    const ww = x.ww, WM = EnergiesteuerungBaender.wasser;   // SEITE_KOMPAKT_V1
    if (this._achse && this._achse.tag) {   // TAGE_BLAETTERN_V1
      const L = war.filter((w) => w[2] !== "zieht"), z5 = (w) => hm(w[0]) + "\u2013" + (w[1] >= g.T1 ? "24:00" : hm(w[1])), Q = L.length ? L : war;
      const zeiten = (Q) => (Q.length ? Q.slice(0, 12).map(z5).join(", ") + (Q.length > 12 ? " und " + (Q.length - 12) + " weitere Male" : "") : ""), je = (k, t) => { const q = war.filter((w) => w[2] === k); return q.length ? t + zeiten(q) : ""; };
      if (ww && war.punkte && WM) this._wwKurve(box, { g: ww, mess: war.punkte, war: L, plan: [], T0: g.T0, T1: g.T1, jetzt: g.T1, l: g.l, r: g.r, b: g.b, je: g.schmal ? 12 : 6 });
      if (z.mess && z.mess.art === "akku") r("An diesem Tag", (war.soc ? "Ladestand " : "") + wort, je("laedt", "Geladen: "), je("versorgt", "Haus versorgt: "));
      else r("An diesem Tag", wort, zeiten(Q));
      const sp = this._achse.sperre;
      if (z.platz === "hausakku" && (z.sw || []).length && this._tagD && this._tagD.roh && sp && sp !== "ganz") r("Gesperrt", "", sp === "unlesbar" ? "Gerade nicht lesbar." : sp === "teils" ? "Nur f\u00fcr einen Teil des Tages ist aufgezeichnet, wann der Akku gesperrt war." : "F\u00fcr diesen Tag ist nicht aufgezeichnet, wann der Akku gesperrt war.");
      if (z.mess && !war.gemessen && this._tagD && this._tagD.weg) r("Hinweis", "", "So weit zur\u00fcck hebt Home Assistant nicht auf, wann das Ger\u00e4t lief.");
      if (war.kwh !== undefined && war.gemessen) r("Strom", kwhWort(war.kwh));
      if (z.sw && z.sw.length) r("Geregelt", "", ...this._geregelt(z, g));
      return box;
    }
    if (ww) {
      const f = this._wwFuehler(z), R = (f && this._roh[f]) || [], inF = /F$/.test(this._einheit(f)), mess = R.map((v, i) => [this._T0 + (i + 0.5) * SLOT, inF ? (v - 32) / 1.8 : v]);
      this._wwKurve(box, { g: ww, mess: mess, war: war.filter((w) => w[2] !== "zieht"), plan: plan, T0: g.T0, T1: g.T1, jetzt: j, l: g.l, r: g.r, b: g.b, je: g.schmal ? 12 : 6 });
    }
    const vp = (z.vorplan || []).map((p) => [p[0] * 1000, p[1] * 1000]), fertig = war.filter((w) => !(t && w === war[war.length - 1] && j - w[1] < 2 * SLOT)), l = fertig[fertig.length - 1], L = z.letzte || [];
    if (l && z.platz !== "hausakku") {
      const nah = vp.filter((p) => p[0] < l[1] + 3 * STUNDE && p[1] > l[0] - 3 * STUNDE), gr = L.find((q) => q.grund && Math.abs(q.um * 1000 - l[1]) < 15 * 60000);
      const v = nah.length ? [nah[0][0], nah[nah.length - 1][1]] : null, anders = v && (Math.abs(v[0] - l[0]) > ANDERS_MS || Math.abs(v[1] - l[1]) > ANDERS_MS);
      r("Zuletzt", (z.platz === "zusatzakku" ? WAS[l[2]] + " " : l[2] === "zieht" ? "Strom gezogen " : "") + spanne(l[0], l[1], j), anders ? (z.nur ? "Nach dem Plan der App w\u00e4re es " + spanne(v[0], v[1], j) + " gewesen." : "Geplant war " + spanne(v[0], v[1], j) + ".") : "", gr ? "Beendet: " + gr.grund + "." : "");
    } else if (vp.length && !war.length && war.gemessen > 0.9) r("Zuletzt", "nichts", z.nur ? "Die App h\u00e4tte es " + spanne(vp[0][0], vp[vp.length - 1][1], j) + " laufen lassen." : "Geplant war " + spanne(vp[0][0], vp[vp.length - 1][1], j) + ". Es kam anders.");
    else if (z.platz === "hausakku" && L.length) r("Zuletzt", tag(L[0].um * 1000, j) + " " + hm(L[0].um * 1000), "Der Akku " + L[0].satz + ".", L[0].grund ? L[0].grund + "." : "");
    const sn = z.schalter && ((((this._hass.states || {})[z.schalter] || {}).attributes || {}).friendly_name || z.schalter);
    if (!ww || z.folge || z.tun || sn || z.gesperrt || (z.zustand !== "ok" && z.zustand !== "zeigt")) r("Jetzt", (wort || ZWORT[z.zustand]).replace(/^bitte /, "Bitte "), sn ? "Der Schalter \u201e" + sn + "\u201c in Home Assistant ist aus. Einschalten, dann steuert die App es wieder." : z.grund && z.grund.toLowerCase() !== String(wort).toLowerCase() ? z.grund.replace(/\.$/, "") + "." : "", z.folge, z.tun);
    const dauer = (k) => war.reduce((q, w) => q + (w[2] === k ? w[1] - w[0] : 0), 0);
    if (t === "zieht" || dauer("zieht") > dauer("laeuft")) r("Hinweis", "", "Gemessen wird nur, wie viel Strom das Ger\u00e4t zieht, " + (war.length ? "in den letzten 24 Stunden h\u00f6chstens " : "gerade ") + war.hoch + " W. Ob eine Heizung gerade heizt, ist daran nicht zu erkennen.");   // ZIEHT_STROM_V1
    const p = plan[0], l0 = war[war.length - 1], ok = this._d.plan && this._d.plan.ok && !this._unklar;
    if (ww && ok && z.zustand !== "hand") {   // SEITE_KOMPAKT_V1: Satz, Legionellen und Verbrauch in den Worten von wasser.js
      const n = (Array.isArray(ww.laeufe) ? ww.laeufe : []).find((q) => q && !q.legionellen && Date.parse(q.bis) > j), a = n ? Date.parse(n.ab) : 0;
      if (n && !ww.fehler) r("Geplant", a <= j ? "jetzt bis " + (tag(Date.parse(n.bis), j) === "heute" ? "" : tag(Date.parse(n.bis), j) + " ") + hm(Date.parse(n.bis)) : spanne(a, Date.parse(n.bis), j), WM.womit(n).replace(/^./, (q) => q.toUpperCase()) + ".", plan[1] ? "Danach " + spanne(plan[1][0], plan[1][1], j) + "." : "", WM.warmZeiten(ww));
      else r("Geplant", "", WM.satz(ww), WM.warmZeiten(ww));
      const nh = ww.fehler ? [] : WM.nachheizen(ww).filter((q) => q[1] > j);   // NACHHEIZEN_V1
      if (nh.length) r("Nachheizen", (nh[0][0] <= j ? "jetzt bis " + (tag(nh[0][1], j) === "heute" ? "" : tag(nh[0][1], j) + " ") + hm(nh[0][1]) : spanne(nh[0][0], nh[0][1], j)) + (nh.length > 1 ? " und " + (nh.length - 1) + (nh.length > 2 ? " weitere Male" : " weiteres Mal") : ""), "So erwartet es der Plan: Das Wasser ist dann zu weit abgek\u00fchlt und wird nachgeheizt." + (nh[0][0] < g.T1 ? " In der Kurve grau hinterlegt." : ""));
      const l = WM.legionellen(ww), v = WM.gelernt(ww);
      if (l) { r("Legionellen", l.frist, l.text); if (l.rot) box.lastChild.classList.add("b-rot"); }
      if (v) r("Verbrauch", "", v);
      if (z.geraetename) r("Ger\u00e4t", "", z.geraetename);
    } else if (z.zustand === "hand") r("Geplant", "", z.wort === "Automatik aus" ? "Nichts, solange die Automatik aus ist." : "Nichts, solange es " + (z.wort || "aus") + " ist."); else
    if (!ok) r("Geplant", "", "Gerade gibt es keinen aktuellen Plan.");
    else if (p && p[2] === "anheizen") {   // das Fenster ist der Abbrand: angeheizt wird an seinem Anfang
      const ab = (t) => (tag(t, j) === "heute" ? "um " : tag(t, j) + " um ") + hm(t);
      const nach = t && p[0] <= j && l0 && j - l0[1] < 2 * SLOT && l0[0] + 2 * SLOT < Date.parse(this._d.plan.um);   // HOLZ_BRENNT_V1: der Plan kannte das Feuer schon und will trotzdem Holz. Ein juengeres (auch eines, das der Verlauf noch nicht kennt) ist die Antwort auf seine Bitte
      r("Geplant", (p[0] > j ? "anheizen " + ab(p[0]) + ", brennt " : nach ? "brennt, bitte jetzt nachlegen, dann " : t ? "brennt " : "jetzt anheizen, brennt ") + "bis etwa " + (tag(p[1], j) === "heute" ? "" : tag(p[1], j) + " ") + hm(p[1]), z.fuellungen === 2 ? "Bitte zwei F\u00fcllungen nacheinander verbrennen, sonst ist bald wieder ein Feuer n\u00f6tig." : plan[1] ? "Danach wieder " + ab(plan[1][0]) + (plan.length > 2 ? " und " + (plan.length - 2) + " weitere Male" : "") + "." : "");
    } else if (p && p[2] === "laeuft" && z.platz === "holzkessel") {   // HOLZ_BRENNT_V1: das Feuer von jetzt, keine Bitte
      const q = plan.find((w) => w[2] === "anheizen");
      r("Geplant", "brennt bis etwa " + (tag(p[1], j) === "heute" ? "" : tag(p[1], j) + " ") + hm(p[1]), q ? "Danach wieder anheizen " + (tag(q[0], j) === "heute" ? "um " : tag(q[0], j) + " um ") + hm(q[0]) + (z.fuellungen === 2 ? ", dann bitte zwei F\u00fcllungen nacheinander" : "") + "." : "");
    } else if (p) r("Geplant", (p[2] === "starten" ? "gut zum Starten: " : p[2] === "senkt" ? "abgesenkt " : z.platz === "hausakku" ? "aus dem Netz laden, " : "") + (p[0] <= j ? "jetzt bis " + (tag(p[1], j) === "heute" ? "" : tag(p[1], j) + " ") + hm(p[1]) : spanne(p[0], p[1], j)),
      plan[1] ? "Danach " + spanne(plan[1][0], plan[1][1], j) + (plan.length > 2 ? " und " + (plan.length - 2) + " weitere" : "") + "." : "");
    else if (z.bedarf && z.voraus_fehlt) r("Geplant", "Vorrat nur mit Sonnenstrom", "Die App l\u00e4dt vor, wenn genug davon \u00fcbrig ist. K\u00fchlt das Wasser ab, wird es wie gewohnt nachgeheizt.");   // VORAUS_FEHLT_V1
    else if (z.bedarf) r("Geplant", "nach Bedarf", z.erwartet || "Die App entscheidet alle 15 Minuten neu, ob es l\u00e4uft.");   // PUMPE_ERWARTET_V1
    else if (z.platz === "zusatzakku") r("Geplant", "", "L\u00e4dt, wenn die Sonne scheint.");
    else if (z.platz === "hausakku") r("Geplant", "", "Siehe Akku-Kurve im Diagramm.");
    else if (z.platz === "waermepumpe" || z.platz === "heizstab" || z.platz === "auto") r("Geplant", "", "In den n\u00e4chsten zwei Tagen nichts.");
    const chef = !!(this._hass.user && this._hass.user.is_admin);
    if (z.voraus_fehlt && z.zustand !== "hand") r("Es fehlt", "die Gr\u00f6\u00dfe des Speichers", "Damit plant die App das Laden mehrere Tage voraus, nach Wetter und Strompreis." + (chef ? "" : " Eintragen kann sie, wer Home Assistant verwaltet."));   // VORAUS_FEHLT_V1 (26.12.2026, Echtfall zweites Haus: "nach Bedarf" klang nach fertig)
    const kn = el("div", "b-knoepfe"), knopf = (n, detail) => { const b = el("button", "b-knopf", n); b.type = "button"; b.setAttribute("data-k", "k" + n); b.addEventListener("click", () => this._melden(detail)); kn.appendChild(b); };
    if (z.voraus_fehlt && z.zustand !== "hand" && chef) knopf("Jetzt eintragen", { was: "geraet", id: z.id });
    if (z.zustand !== "zeigt" && z.sw.length) {
      const wpS = z.platz === "waermepumpe" ? this._eigen("wp_angehalten", "binary_sensor.") : null, admin = !!(this._hass.user && this._hass.user.is_admin);   // NUR_ZEIGEN_V1: anhalten geht fuer das ganze Haus; eine von frueher noch angehaltene laesst sich hier wieder nach Plan stellen
      if (wpS && wpS.state === "on" && admin) knopf("Wieder nach Plan", { was: "wp", id: z.id, an: true });
      if (admin && z.sw.some((s) => this._eigen("nach_plan_" + s, ""))) knopf("Automatik an oder aus", { was: "automatik", id: z.id, sw: z.sw });
      if (L.length) knopf("Alles, was geregelt wurde", { was: "verlauf", id: z.id, sw: z.sw, name: z.name });
    }
    if (z.schalter) knopf("Schalter \u00f6ffnen", { was: "info", entity: z.schalter });
    const e = alle(z.mess)[0];
    if (e) knopf("Verlauf in Home Assistant", { was: "info", entity: e });
    if (kn.children.length) box.appendChild(kn);
    if (z.nur) box.appendChild(el("div", "b-fuss", "Die App zeigt gerade nur an: So w\u00fcrde sie das Ger\u00e4t steuern."));   // NUR_ZEIGEN_V1
    else if (z.zustand === "zeigt") box.appendChild(el("div", "b-fuss", "Dieses Ger\u00e4t steuert die App nicht, sie zeigt es nur."));
    return box;
  }
  _wwKurve(box, o) {
    const s = EnergiesteuerungBaender.wasser.kurve(o);
    if (s) { const h = el("div", "b-kurve"), w = el("div", "b-kwert"); h.append(w, s); box.appendChild(h); this._wwk = { s, w }; }   // WERT_ZUR_ZEIT_V1
  }
  _melden(d) {
    if (d.was === "info") { const ev = new Event("hass-more-info", { bubbles: true, composed: true }); ev.detail = { entityId: d.entity }; this.dispatchEvent(ev); return; }
    this.dispatchEvent(new CustomEvent("energiesteuerung-baender", { bubbles: true, composed: true, detail: d }));
  }
  _zeichen(holz, zieht) {
    const l = el("div", "b-leg"), c = (k, t) => { const s = el("span"); for (const q of k) s.appendChild(el("i", q)); s.append(t); return s; };
    l.append(c(["w-farbe"], "l\u00e4uft, in der Farbe des Ger\u00e4ts"), c(["w-versorgt"], "versorgt das Haus"));
    if (!(this._achse && this._achse.tag)) l.append(c(["w-farbe plan"], "blass: geplant"));
    if (zieht) l.appendChild(c(["w-zieht"], "zieht nur etwas Strom"));
    if (holz) l.appendChild(c(["w-anheizen plan"], "bitte anheizen"));
    const b = el("button", "b-frage", this._legende ? "weniger" : "Was hei\u00dfen die Zeichen?");
    b.type = "button"; b.setAttribute("data-k", "legende"); b.setAttribute("aria-expanded", String(!!this._legende));
    b.addEventListener("click", () => { this._legende = !this._legende; this._zeichnen(); });
    l.appendChild(b);
    if (this._legende) {
      const m = el("div", "b-legmehr"), T = { ok: "In Ordnung. Auch dann, wenn das Ger\u00e4t gerade aus ist: So ist es vorgesehen.", unklar: "Gerade kommt kein Wert an.", hinsehen: "Bitte hinsehen. Es l\u00e4uft weiter, aber etwas ist ungew\u00f6hnlich.", fehler: "Fehler. Antippen zeigt, was zu tun ist.", hand: "Jemand hat die Automatik f\u00fcr dieses Ger\u00e4t angehalten." };
      for (const k of Object.keys(T)) { const s = el("div"); s.append(this._punkt(k), el("span", "", T[k])); m.appendChild(s); }
      l.appendChild(m);
    }
    if (this._vFehler) l.appendChild(el("div", "b-legmehr", this._vFehler));
    return l;
  }
  _stil() {
    const s = document.createElement("style");
    s.textContent = `
      :host { display: block; font-size: 15px; line-height: 1.35; color: var(--primary-text-color, #1f2933); }
      button { font: inherit; color: inherit; background: none; border: 0; margin: 0; padding: 0; text-align: left; cursor: pointer; }
      button:focus-visible { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: -2px; }
      .b-karte { background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, #dfe3e8); border-radius: 12px; overflow: hidden; overflow: clip; }
      .b-kopf { display: flex; align-items: center; gap: 12px; padding: 12px 14px; border-bottom: 1px solid var(--divider-color, #e8ebee); }
      .b-lage { font-size: 19px; font-weight: 600; } .b-tun { font-weight: 500; margin-top: 2px; } .b-mehrh { margin-top: 6px; } .b-mehrh summary { cursor: pointer; min-height: 44px; display: flex; align-items: center; color: var(--primary-color, #0288d1); font-weight: 500; } .b-mehrh .b-folge { padding: 6px 0; border-top: 1px solid var(--divider-color, #e8ebee); } .b-mehrh .b-folge div { color: var(--primary-text-color, #212121); } .b-los { font: inherit; font-weight: 600; min-height: 44px; margin-top: 8px; padding: 0 18px; border-radius: 22px; border: 1.5px solid var(--primary-color, #0288d1); background: none; color: var(--primary-color, #0288d1); cursor: pointer; } .b-ktext { flex: 1; min-width: 0; }
      .b-folge, .b-stand, .b-wort, .b-dk, .b-fuss { color: var(--secondary-text-color, #55616d); } .b-stand { font-size: 13px; white-space: nowrap; } .b-stand.alt { color: var(--error-color, #c62828); }
      .b-punkt { flex: none; box-sizing: border-box; width: 20px; height: 20px; border-radius: 50%; color: #fff; font: 700 12px/20px Arial, sans-serif; text-align: center; }
      .schmal .b-kopf { align-items: flex-start; } .schmal .b-stand { line-height: 32px; }
      .b-punkt.gross { width: 32px; height: 32px; font-size: 18px; line-height: 32px; }
      .p-ok { background: #2e7d32; } .p-hinsehen { background: #b26a00; } .p-fehler { background: #c62828; } .p-hand, .p-unklar { background: #6b7785; } .p-zeigt { visibility: hidden; } .b-kopf .p-zeigt { display: none; }
      .b-feld { position: relative; }
      .greif, .greif * { cursor: ew-resize !important; }
      .b-zeile, .b-skala { touch-action: pan-y; -webkit-touch-callout: none; user-select: none; -webkit-user-select: none; }
      .b-zeile { position: relative; display: block; box-sizing: border-box; width: 100%; height: 52px; border-top: 1px solid var(--divider-color, #eef1f4); }
      .b-feld > .b-zeile:first-child { border-top: 0; }
      .b-nm { position: absolute; left: 14px; top: 0; bottom: 0; width: calc(var(--l) - 22px); display: flex; align-items: center; gap: 10px; }
      .b-nt { min-width: 0; } .b-nt b, .b-wort { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .b-nt b { font-weight: 600; white-space: normal; line-height: 1.12; max-height: 2.24em; } .b-wort { font-size: 13.5px; line-height: 1.2; }
      .b-band { position: absolute; left: var(--l); right: var(--r); top: 0; bottom: 0; }
      .b-ruht { position: absolute; left: 0; right: 0; top: 25px; height: 2px; background: var(--divider-color, #d5dbe1); }
      .b-zk { position: absolute; top: 0; bottom: 0; right: 0; background: var(--secondary-background-color, #f1f3f6); opacity: .7; border-left: 2px solid var(--primary-text-color, #1f2933); }
      .b-s { position: absolute; box-sizing: border-box; top: 13px; height: 26px; border-radius: 5px; font-size: 12.5px; line-height: 26px; text-align: center; white-space: nowrap; overflow: hidden; color: #fff; }
      .w-laeuft, .w-laedt, .w-starten { text-shadow: var(--bo, none); } .w-laeuft, .w-laedt { background: var(--bf, #2f6db9); color: var(--bt, #fff); } .w-versorgt { background: #219c54 repeating-linear-gradient(135deg, transparent 0 5px, rgba(0,0,0,.16) 5px 10px); text-shadow: 0 0 2px rgba(0,0,0,.6); } .w-zieht { background: #6b7785; } .b-leg i.w-farbe { background: linear-gradient(90deg, #96c2fb 34%, #9469f1 34% 67%, #f77cad 67%); } .b-leg i.w-farbe.plan { opacity: .5; } .w-anheizen { background: #885e27; } .w-starten { background: var(--bf, #2f6db9); color: var(--bt, #fff); }
      .plan { border: 1.5px dashed; } .b-s.plan { line-height: 23px; }
      .w-laeuft.plan, .w-laedt.plan, .w-starten.plan { background: color-mix(in srgb, var(--bf, #2f6db9) 28%, var(--card-background-color, #fff)); border-color: var(--bf, #2f6db9); color: var(--primary-text-color, #1f2933); } .b-s.plan { text-shadow: none; } .w-versorgt.plan { background: repeating-linear-gradient(135deg, transparent 0 5px, rgba(0,0,0,.16) 5px 10px), color-mix(in srgb, #219c54 28%, var(--card-background-color, #fff)); border-color: #219c54; color: var(--primary-text-color, #1f2933); } .w-anheizen.plan { background: color-mix(in srgb, #885e27 28%, var(--card-background-color, #fff)); border-color: #885e27; color: var(--primary-text-color, #1f2933); } .w-senkt.plan { background: #e9ecef; color: #4a5560; }
      .b-siehe { position: absolute; top: 1px; z-index: 1; padding-right: 6px; background: var(--card-background-color, #fff); left: var(--l); line-height: 50px; font-size: 13px; color: var(--secondary-text-color, #66727f); }
      .b-kp { position: absolute; top: 17px; padding: 0 6px; font-size: 12.5px; color: var(--secondary-text-color, #66727f); background: var(--secondary-background-color, #f1f3f6); } .schmal .b-kp { top: 7px; }
      .b-luecke { position: absolute; top: 24px; height: 4px; background: var(--card-background-color, #fff); } .schmal .b-luecke { top: 14px; }
      .b-pfeil { position: absolute; right: 7px; top: 0; line-height: 52px; font-size: 18px; color: var(--secondary-text-color, #8a96a3); }
      .b-rest { height: 42px; color: var(--secondary-text-color, #55616d); } .b-rest-text { position: absolute; left: 44px; top: 0; line-height: 42px; } .b-rest .b-pfeil { line-height: 42px; }
      .b-zeiger { position: absolute; top: 0; bottom: 0; margin-left: -1px; border-left: 2px solid #2f80d8; pointer-events: none; }
      .b-skala { position: relative; height: 46px; font-size: 12px; color: var(--secondary-text-color, #66727f); } .b-skala span { position: absolute; white-space: nowrap; }
      .b-skala { position: sticky; top: var(--b-oben, 0px); z-index: 3; cursor: ew-resize; background: var(--card-background-color, #fff); }
      .b-leiste { height: 26px; box-sizing: border-box; border-bottom: 1px solid var(--divider-color, #eef1f4); } .b-leiste .b-t { bottom: 4px; }
      .b-uhr { position: absolute; bottom: 1px; z-index: 1; transform: translateX(-50%); height: 23px; padding: 0 9px; border-radius: 12px; background: #1565c0; color: #fff; font-size: 13px; font-weight: 600; line-height: 23px; white-space: nowrap; }
      .b-uhr::after { content: "\\00d7"; margin-left: 6px; font-weight: 400; } .b-uhr::before { content: ""; position: absolute; inset: -8px -6px; }
      .b-t, .b-jt { transform: translateX(-50%); } .b-t { bottom: 3px; } .b-t.tag { font-weight: 700; } .b-jt { top: 3px; background: var(--primary-text-color, #1f2933); color: var(--card-background-color, #fff); border-radius: 10px; padding: 1px 9px; }
      .b-war { left: var(--l); top: 4px; font-weight: 600; } .b-wird { right: var(--r); top: 4px; font-weight: 600; }
      .schmal .b-zeile { height: 72px; } .schmal .b-rest { height: 42px; } .schmal .b-nm { left: 8px; width: calc(100% - 34px); bottom: auto; height: 34px; gap: 8px; }
      .schmal .b-nm { z-index: 1; } .schmal .b-nt, .schmal .b-rest-text { background: var(--card-background-color, #fff); padding-right: 6px; } .schmal .b-rest-text { z-index: 1; line-height: 40px; right: 24px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 14px; }
      .schmal .b-nt { display: flex; gap: 8px; align-items: baseline; } .schmal .b-wort { flex: none; max-width: min(240px, 62vw); } .schmal .b-band { top: 34px; } .schmal .b-ruht { top: 15px; } .schmal .b-s { top: 4px; height: 24px; line-height: 24px; } .schmal .b-s.plan { line-height: 21px; }
      .schmal .b-zeile.b-kurz { height: 44px; } .schmal .b-pfeil { line-height: 36px; } .schmal .b-rest .b-pfeil { line-height: 42px; } .schmal .b-rest-text { left: 36px; }
      .b-kurve { margin: 0 -14px 4px -44px; } .schmal .b-kurve { margin-left: -12px; } .b-kurve svg { display: block; max-width: 100%; } .b-kwert { padding: 4px 14px 2px 44px; font-weight: 600; } .schmal .b-kwert { padding-left: 12px; } .b-kurve svg { cursor: crosshair; touch-action: pan-y; -webkit-touch-callout: none; user-select: none; -webkit-user-select: none; } .b-kurve text { font-size: 12px; fill: var(--secondary-text-color, #55616d); } .b-rot b { color: var(--error-color, #c62828); }
      .ww-gitter { stroke: var(--divider-color, #d5dbe1); } .ww-nun { fill: var(--secondary-background-color, #f1f3f6); opacity: .7; } .ww-war { fill: #f77cad; opacity: .35; } .ww-wird { fill: #f77cad; opacity: .16; } .ww-halt { fill: #6b7785; opacity: .22; } .ww-punkt { fill: #f77cad; stroke: var(--card-background-color, #fff); stroke-width: 2; } .ww-jetzt { stroke: var(--primary-text-color, #1f2933); stroke-width: 2; }
      .ww-ist, .ww-soll { fill: none; stroke: #f77cad; stroke-width: 3; stroke-linejoin: round; } .ww-soll { stroke-dasharray: 5 4; }
      .b-ganz { display: block; padding: 4px 0 6px; font-weight: 600; overflow-wrap: anywhere; }
      .b-det { padding: 2px 14px 14px 44px; } .schmal .b-det { padding-left: 12px; }
      .b-dz { display: grid; grid-template-columns: 90px 1fr; padding: 7px 0; border-top: 1px solid var(--divider-color, #eef1f4); } .b-dz:first-child { border-top: 0; } .b-dz b { font-weight: 600; }
      .b-knoepfe { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; } .b-knopf { border: 1.5px solid var(--primary-color, #155a8a); border-radius: 18px; padding: 5px 14px; font-weight: 500; } .b-fuss { font-size: 13px; margin-top: 10px; }
      .b-leg { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 18px; padding: 9px 14px; border-top: 1px solid var(--divider-color, #e8ebee); font-size: 13px; color: var(--secondary-text-color, #55616d); }
      .b-leg i { display: inline-block; box-sizing: border-box; width: 20px; height: 12px; border-radius: 3px; margin-right: 5px; vertical-align: -1px; } .b-frage { text-decoration: underline dotted; }
      .b-legmehr { flex-basis: 100%; } .b-legmehr > div { display: flex; gap: 10px; align-items: center; padding: 4px 0; }
      @media (prefers-color-scheme: dark) { .b-knopf { color: var(--primary-text-color); } }
    `;
    return s;
  }
}
if (!customElements.get("energiesteuerung-baender")) customElements.define("energiesteuerung-baender", EnergiesteuerungBaender);
