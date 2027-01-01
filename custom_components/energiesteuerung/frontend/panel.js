// Energiesteuerung -- Seite "Strom + Waerme" (PANEL_V16 26.12.2026 KOPF_OBEN_V1: eine Kopfzeile mit Zustand, Wetter und Menue, Meldungen als Zeile darunter;
// PANEL_V15 22.12.2026 Paket 44 NORM_SEITE_V1: umgerechnete Werte rechnet die Seite aus ihren Quellen, statt "Wert fehlt"; PANEL_V14 22.12.2026 Paket 43 BAENDER_V1: unter dem Diagramm je Geraet ein Zeitband (baender.js); alles Weitere zugeklappt: "Fr\u00fchere Tage",
// "Anhalten und Automatik" (klappt von selbst auf, sobald etwas angehalten ist oder die App schweigt), "F\u00fcr Fachleute"; PANEL_V13 22.12.2026 DASHBOARD_SCHEMA_V1: "Akku-Steuerung anhalten" steht nur in einem Haus mit Akku (oder solange
// sie angehalten ist), "Waermepumpe anhalten" nur mit Waermepumpe; ohne Anlagenmodell beide wie bisher; ohne Akku, aber mit gesteuerten Geraeten heisst der Knopf
// "Geraete-Steuerung anhalten" (derselbe Befehl haelt sie an); eine offene Seite uebernimmt ein geaendertes Anlagenmodell im Takt des Plans; PANEL_V12 19.12.2026 Paket 19 PROTOKOLL_KNOPF_V1: ganz unten der Abschnitt "Protokoll" fuer JEDEN
// angemeldeten Nutzer -- Knopf "Protokoll herunterladen" (7 Tage) und "alles": energiesteuerung/protokoll_link liefert einen signierten Pfad, der Browser
// (auch die Handy-App) laedt ihn als Datei; ein Fehler steht in der Zeile darunter; PANEL_V11 07.12.2026 e4712a STELLER_STAND_V1: im Block "Steuerung" je Steller-Motor eine Zeile mit seinem
// Stand (angehalten seit/von, je Akku nach Plan oder Grundzustand, Stand seit), aus dem Attribut steller_stand des Sensors Motor schweigt (GESICHT_V14);
// weicht ein Steller-Motor vom Hauptmotor ab, sagt es die Sonderfall-Zeile, solange es gilt; PANEL_V10 03.12.2026 e3412c WP_ANHALTEN_V1: im Block "Steuerung" direkt unter der Akku-Steuerung die Waermepumpe --
// Knopf "Waermepumpe anhalten" (jeder, mit Rueckfrage) und angehalten die rote Zeile mit Admin "Waermepumpe wieder nach Plan", ueber dieselben zwei Kommandos
// energiesteuerung/not_aus | not_aus_aufheben mit bereich "wp"; nichts davon im Kopf (Nutzer 01.12.); PANEL_V9 01.12.2026 e3212c: rote Zeile "Motor antwortet nicht seit ..." aus binary_sensor Motor schweigt,
// Grundzustand nach einem Update; PANEL_V8 01.12.2026 e3212a SCHUTZ_V1, e3212b ANHALTEN_V1: angezeigt heisst der Not-Aus "Akku-Steuerung
// anhalten", der Normalzustand "Grundzustand" (Nutzer 01.12. 12:39; WS-Typen und Entity-IDs unveraendert); Zeile Schutz unter der Statuszeile -- Not-Aus fuer alle, aufheben und
// "nach Plan" an/aus nur Admin, ueber die drei Kommandos energiesteuerung/not_aus | not_aus_aufheben | scharf_setzen; die Schutz-Entities sind keine
// Kacheln; PANEL_V7 27.11.2026 e2712f NEUE_FASSUNG_V1: neue Teile -> die Browser-Seite laedt sich einmal neu; PANEL_V6, 26.11.2026 e2612a: als Karte (data-karte, karte.js) kein eigenes Menue-Symbol;
// V5 e2512c; V4 e2412a; V3 e2212a; V2 e1912b S6/S7 lesend; V1 GESICHT_V1 e1712a)
// V5 KOMPAKT_V1 (Nutzer 26.11. 16:55: "oben verlieren wir viel zu viel mit ok usw"): die Motor-Zeile steht klein neben dem Titel; ihr Grund
// nur, wenn der Motor nicht OK sagt (sonst als title); keine Ueberschrift "Anlage" mehr.
// V3 ANORDNUNG_V1: das Anlagenbild bekommt die gespeicherte Anordnung aus energiesteuerung/anzeige (a.anordnung) vor dem Modell.
// Rahmen: Statuszeile (Motor), Anlagenbild (anlagenbild.js), Zeitstrahl mit Absicht (zeitstrahl.js), unten die Motor-Kacheln.
// Baut sein DOM EINMAL; danach nur Texte und Attribute (Diff). Liest hass.states/hass.entities und zwei lesende
// WebSocket-Kommandos der Integration (energiesteuerung/anzeige, energiesteuerung/plan); fragt den Motor nie direkt,
// ruft keinen Dienst. Teile laden mit eigenem Cache-Bust (md5-8 aus der Panel-Konfiguration); fehlt ein Teil oder
// scheitert er, steht an seiner Stelle ein Satz -- die Seite bleibt. Reines ASCII: Umlaute als \u-Escapes.

// MELDUNG_KLAR_V1: fuer Bewohner gibt es nur "die App" -- interne Woerter kommen hier nicht durch
const GRUNDZUSTAND_HEISST = "Im Grundzustand gilt die sichere Einstellung, die das Ger\u00e4t ohne Plan hat.";   // GRUNDZUSTAND_V1 (Paket 56): einmal erkl\u00e4rt, dort wo das Wort steht
const teilFehlt = (e) => { console.warn("DEWO Energiesteuerung", e); return "Dieser Teil lie\u00df sich nicht laden. Bitte lade die Seite neu."; };   // ROHFEHLER_V1 (Paket 56): der rohe Fehler steht in der Konsole
const appWort = (t) => String(t == null ? "" : t).replace(/\bder Motor\b/g, "die App").replace(/\bDer Motor\b/g, "Die App").replace(/\bvom Motor\b/g, "von der App").replace(/\bam Motor\b/g, "an der App")
  .replace(/^Motor nicht eingerichtet/, "Die Seite ist noch nicht mit der App verbunden").replace(/^Motor /, "Die App ").replace(/\bMotor\b/g, "App").replace(/ -- /g, " \u2013 ");
const EINRICHTEN_PFAD = "energiesteuerung-einrichtung";
const UEBERNIMMT_MS = 10 * 60000;   // so lange darf der Treiber nach dem Einschalten brauchen
const DOMAIN_VORGABE = "energiesteuerung";
const TITEL = "Strom + W\u00e4rme";
const PLAN_TAKT_MS = 300000;
const PLAN_NOCHMAL_MS = [5000, 15000, 45000];   // PLAN_BLEIBT_V1: nach einem Aussetzer nicht erst mit dem naechsten Takt
const PLAN_GILT_MS = 7200000;                   // so alt darf ein Plan hoechstens dastehen (wie motor.py PLAN_ALTER_MAX_S)
const AUSSETZER = /^Motor antwortet nicht: (keine Antwort|HTTP 5|(Client|Server)\w*$)/;   // gesicht.py plan_holen: die App war nicht zu erreichen; alles andere hat sie selbst gesagt
// FEHLER_KLAR_V1: was Home Assistant ablehnt, als Satz. Bricht die Verbindung ab, liefert es {type, success, error: {code: 3, message}} -- daraus wurde "[object Object]"
function fehlerText(e) {
  const f = e && typeof e === "object" && e.error && typeof e.error === "object" ? e.error : e;
  if (f === 3 || (f && f.code === 3)) return "die Verbindung zu Home Assistant war kurz weg";
  if (f && typeof f === "object") return typeof f.message === "string" && f.message ? f.message : typeof f.code === "string" || typeof f.code === "number" ? "Fehler " + f.code : "unbekannter Fehler";
  return String(f);
}
function keineLeitung(e) { return e === 3 || (e && (e.code === 3 || (e.error && e.error.code === 3))) || false; }
const WORT = { unavailable: "nicht verf\u00fcgbar", unknown: "unbekannt", an: "an", aus: "aus" };
// OHNE_WERT_V1 (27.12.2026, fremdes Haus: Kacheln "unbekannt" an Urlaub und Strompreis): "unbekannt" heisst hier meist, dass es dazu nichts gibt (kein Urlaub eingetragen,
// eine Preisquelle, die dieses Haus nicht nutzt); dann steht keine Kachel da. Sichtbar bleibt es, wo die App den Wert braucht: ihre Lebenszeichen, die Geraete, was das Modell
// des Hauses nennt, und alles, solange das Modell nicht lesbar ist. "Nicht verfuegbar" steht immer da. x: {id, schluessel, st}, modell: das Anzeige-Modell oder null
export function nieEingetragen(x, modell) {
  if (x.st.state !== "unknown") return false;
  if (/^datetime\.\w*urlaub_(ab|bis)(_\d+)?$/.test(x.id)) return true;
  if (!modell || ["heartbeat", "systemcheck", "geraet"].includes(x.schluessel)) return false;
  return !JSON.stringify(modell).includes('"' + x.id + '"');
}
const FARBE = {
  OK: "var(--success-color, #2e7d32)",
  WARNUNG: "var(--warning-color, #ef6c00)",
  FEHLER: "var(--error-color, #c62828)",
  unavailable: "var(--error-color, #c62828)",
};
const REIHE = ["heartbeat"];
// BAENDER_V1: Vergleich mit den alten cron-Laeufen und ein fester Wert -- sagen in der App nichts mehr aus, also keine Kachel (die Entities bleiben)
const OHNE_KACHEL = ["scharf", "laeufe_gleich", "laeufe_fehlt", "laeufe_extra", "laeufe_ohne_beleg"];
// SCHUTZ_V1: die Schutz-Entities (Not-Aus, Knopf, <Name> nach Plan) stehen in der Zeile Schutz, nie als Kachel. Scheitert ein Befehl, steht der Grund
// SCHUTZ_FEHLER_MS lang in der Zeile; schweigt der Motor, sagt die Zeile das (nie still).
const SCHUTZ_FOLGE = ["hausakku", "ladeziel", "d2"];
const SCHUTZ_PLATZ = { hausakku: "hausakku", ladeziel: "hausakku", d2: "zusatzakku", evcc_rahmen: "auto" };   // DASHBOARD_SCHEMA_V1: das Ding hinter "... nach Plan"
const NUR_AKKU = /^(Hausakku|Ladeziel|Zusatzakku)$/;   // die Woerter der App (haelt_an) fuer alles, was zum Akku gehoert
const WEG_WORT = { evcc_rahmen: "Autoladen abstimmen" };   // Sensor ohne eigenen Namen ("evcc_rahmen nach Plan")
const OHNE_NOT_AUS = { auto: "Wallbox", sg_ready: "W\u00e4rmepumpe", heizkurve: "Heizkurve", heizkurve_ng: "Heizkurve Nebengeb\u00e4ude" };
const SCHUTZ_FEHLER_MS = 120000;
function istSchutz(s) { return s === "not_aus" || s === "not_aus_knopf" || s === "schweigt" || s === "wp_angehalten" || s === "wp_anhalten_knopf" || s.indexOf("nach_plan_") === 0; }   // e3212c: schweigt; e3412c: die Waermepumpe
// ---- NORM_SEITE_V1 (22.12.2026): umgerechnete Werte (PV in kW, Netz mit anderem Vorzeichen, "laeuft" aus einer Drehzahl). Die App rechnet sie beim Lesen aus
// (basis/norm.py); in Home Assistant gibt es ihre Entity es_norm_* nicht, darum stand auf der Seite "Wert fehlt". Das Modell nennt je Entity die Form
// (anzeige.normierung), hier rechnet die Seite dieselbe Regel: aus dem Zustand der Quelle und aus ihrem Verlauf. Alle Teile bekommen nur das fertige hass.
// Was die Seite nicht rechnen kann (Zaehler je Tag, Preisreihen), bleibt ohne Wert -- nie eine falsche Zahl. Geprueft gegen basis/norm.py: schema_seite_gate.py.
const NORM_SCHREIB = { "\u20ac/kWh": "EUR/kWh", "\u20ac/MWh": "EUR/MWh", "Cent/kWh": "ct/kWh", "c/kWh": "ct/kWh", ct: "ct/kWh", C: "\u00b0C", "\u2103": "\u00b0C", F: "\u00b0F",
  kwh: "kWh", KWh: "kWh", wh: "Wh", kw: "kW", w: "W", sec: "s", Sekunden: "s" };
const NORM_EINHEIT = { W: ["leistung", 1, 0], kW: ["leistung", 1000, 0], MW: ["leistung", 1e6, 0], Wh: ["energie", 0.001, 0], kWh: ["energie", 1, 0], MWh: ["energie", 1000, 0],
  "ct/kWh": ["preis", 1, 0], "EUR/kWh": ["preis", 100, 0], "EUR/MWh": ["preis", 0.1, 0], "\u00b0C": ["temperatur", 1, 0], K: ["temperatur", 1, -273.15],
  "\u00b0F": ["temperatur", 5 / 9, -32 * 5 / 9], "%": ["anteil", 1, 0], s: ["dauer", 1, 0], min: ["dauer", 60, 0], h: ["dauer", 3600, 0] };
const NORM_OP = { ">": (x, w) => x > w, ">=": (x, w) => x >= w, "<": (x, w) => x < w, "<=": (x, w) => x <= w, "==": (x, w) => x === w, "!=": (x, w) => x !== w };
function normEinheit(u) { if (typeof u !== "string") return null; const t = u.trim(); return (Object.prototype.hasOwnProperty.call(NORM_SCHREIB, t) ? NORM_SCHREIB[t] : t) || null; }
function normUm(x, von, nach) {
  const a = normEinheit(von), b = normEinheit(nach), A = NORM_EINHEIT[a], B = NORM_EINHEIT[b];
  if (a !== null && a === b) return x;
  return A && B && A[0] === B[0] ? (x * A[1] + A[2] - B[2]) / B[1] : NaN;
}
function normZahl(s) { if (typeof s === "number") return isFinite(s) ? s : NaN; return typeof s === "string" && s.trim() !== "" && isFinite(Number(s)) ? Number(s) : NaN; }
function normTot(s) { return s === undefined || s === null || s === "" || s === "unavailable" || s === "unknown"; }
export function normQuellen(f) { return typeof f.quelle === "string" ? [f.quelle] : Array.isArray(f.summe) ? f.summe : Array.isArray(f.paar) ? f.paar : []; }
const NORM_KENNT = ["quelle", "summe", "paar", "einheit", "umkehren", "gedreht", "nur", "an_wenn", "an_wenn_text", "attribut", "soll", "text"];   // eine Form, die eine neuere App dazulernt, bleibt ohne Wert statt falsch
export function normKann(f) {
  return !!f && typeof f === "object" && Object.keys(f).every((k) => NORM_KENNT.indexOf(k) >= 0) && normQuellen(f).length > 0 && (f.nur === undefined || f.nur === "plus" || f.nur === "minus") &&
    (f.attribut === undefined || (f.attribut === "current_temperature" && typeof f.quelle === "string" && !!f.einheit));
}
// ATTRIBUT_V1 (22.12.2026): an Boiler und Thermostat steht die Temperatur nur als Zusatzangabe; ihr Zustand ("eco", "off") sagt nur, ob sie erreichbar sind
function normRoh(f, zustand, attribute) {
  if (!f.attribut) return zustand;
  const w = (attribute || {})[f.attribut];
  return zustand === "unavailable" || zustand === undefined || zustand === null || zustand === "" ? "unavailable" : w === undefined || w === null ? undefined : String(w);
}
function normZustandsform(f) { return !!(f.an_wenn || f.an_wenn_text); }
// Zahlen der Quellen (Reihenfolge normQuellen, Einheit je Quelle in HA) -> Zahl der Rolle in f.soll; NaN = kein Wert
function normRechne(f, werte, einheiten) {
  const q = normQuellen(f), w = werte.map((x, i) => normUm(x, f.einheit || einheiten[i], f.soll));
  let v = f.paar ? w[0] - w[1] : w.reduce((s, x, i) => s + (f.gedreht && f.gedreht.indexOf(q[i]) >= 0 ? -x : x), 0);
  if (f.umkehren) v = -v;
  if (f.nur) v = isFinite(v) ? Math.max(f.nur === "minus" ? -v : v, 0) : NaN;
  return isFinite(v) ? Math.round(v * 1e6) / 1e6 + 0 : NaN;
}
// Zustaende der Quellen -> Zustand der Norm-Entity, wie basis/norm.py ihn bildet
export function normZustand(f, zustaende, einheiten) {
  if (zustaende.some(normTot)) return "unavailable";
  if (f.an_wenn_text) { const t = String(zustaende[0]).trim().toLowerCase(); return f.an_wenn_text.some((x) => String(x).trim().toLowerCase() === t) ? "on" : "off"; }
  const w = zustaende.map(normZahl);
  if (f.an_wenn) {
    const x = f.einheit && normEinheit(einheiten[0]) ? normUm(w[0], einheiten[0], f.einheit) : w[0];
    return !isFinite(x) || !NORM_OP[f.an_wenn.op] ? "unavailable" : NORM_OP[f.an_wenn.op](x, Number(f.an_wenn.wert)) ? "on" : "off";
  }
  const v = normRechne(f, w, einheiten);
  return isFinite(v) ? String(v) : "unavailable";
}
function normMs(t) { return typeof t === "number" ? (t < 1e11 ? t * 1000 : t) : Date.parse(t); }
// Statistik der Quellen -> Statistik der Norm-Entity. null = so nicht zu rechnen (dann fragt die Seite den Verlauf der Zustaende).
// Grenze: eine Richtung (nur) kommt aus dem Mittel von fuenf Minuten; laedt und entlaedt der Akku darin beides, zeigt die Kurve die Differenz.
export function normStatistik(f, je, einheiten, periode) {
  if (normZustandsform(f) || je.some((l) => !Array.isArray(l) || !l.length)) return null;
  if (f.nur && periode !== "5minute") return null;   // eine Richtung aus dem Mittel einer Stunde waere falsch: Laden und Entladen hoeben sich auf
  const rest = je.slice(1).map((l) => new Map(l.map((e) => [normMs(e.start), e]))), aus = [];
  for (const e of je[0]) {
    const z = [e].concat(rest.map((m) => m.get(normMs(e.start))));
    if (z.some((x) => !x)) continue;
    const r = { start: e.start, end: e.end };
    for (const k of ["mean", "state", "sum", "change", "min", "max"]) {
      if ((k === "min" || k === "max") && (z.length > 1 || f.umkehren || f.nur)) continue;
      if (z.some((x) => x[k] === null || x[k] === undefined)) continue;
      const v = normRechne(f, z.map((x) => Number(x[k])), einheiten);
      if (isFinite(v)) r[k] = v;
    }
    if (Object.keys(r).length > 2) aus.push(r);
  }
  return aus.length ? aus : null;
}
// Verlauf der Quellen -> Verlauf der Norm-Entity: bei jedem Wechsel einer Quelle neu gerechnet, sobald alle bekannt sind
export function normVerlauf(f, je, einheiten) {
  if (je.some((l) => !Array.isArray(l) || !l.length)) return [];
  const p = [], jetzt = je.map(() => undefined), aus = [];
  je.forEach((l, i) => l.forEach((e) => {
    const t = e.lu !== undefined ? e.lu * 1000 : e.lc !== undefined ? e.lc * 1000 : normMs(e.last_updated !== undefined ? e.last_updated : e.last_changed);
    const roh = normRoh(f, e.s !== undefined ? e.s : e.state, e.a || e.attributes);
    if (isFinite(t) && !(f.attribut && roh === undefined)) p.push([t, i, roh]);   // ohne Zusatzangabe sagt der Punkt nichts ueber die Temperatur
  }));
  p.sort((a, b) => a[0] - b[0]);
  const da = new Set();
  p.forEach((x, n) => {
    jetzt[x[1]] = x[2]; da.add(x[1]);
    if (da.size < je.length || (n + 1 < p.length && p[n + 1][0] === x[0])) return;
    const s = normZustand(f, jetzt, einheiten);
    if (!aus.length || aus[aus.length - 1].s !== s) aus.push({ s: s, lu: x[0] / 1000 });
  });
  return aus;
}
// TEILSUMME_V1: antwortet von mehreren Quellen eine nicht, gibt es keine Summe; was die uebrigen ergeben, steht dabei wie in basis/norm.py
function normTeil(f, q) {
  const ohne = (o) => !o || !isFinite(normZahl(o.state)), fehlt = f.summe.filter((id, i) => ohne(q[i])), da = q.filter((o) => !ohne(o)), g = Object.assign({}, f, { summe: f.summe.filter((id) => fehlt.indexOf(id) < 0) });
  const v = da.length && fehlt.length ? Number(normZustand(g, da.map((o) => o.state), da.map((o) => (o.attributes || {}).unit_of_measurement))) : NaN;
  return isFinite(v) ? { teilsumme: v, fehlt: fehlt, quellen: Object.assign({}, ...f.summe.map((id) => ({ [id]: {} }))) } : {};
}
// hass fuer die Teile: dieselben Zustaende, dazu die umgerechneten; Verlauf und Statistik einer Norm-Entity kommen aus ihren Quellen.
// merk (Map) haelt einen Zustand fest, solange seine Quellen dieselben sind: die Teile erkennen eine Aenderung am Objekt.
export function normHass(hass, N, merk) {
  const S = hass.states || {}, dazu = {}, einh = (id) => ((S[id] || {}).attributes || {}).unit_of_measurement;
  for (const eid of Object.keys(N)) {
    const f = N[eid], q = normQuellen(f).map((id) => S[id]), alt = merk.get(eid);
    if (S[eid] || !q.some((o) => o)) continue;   // gibt es sie wirklich, gilt sie; ohne jede Quelle fehlt der Wert auch hier
    if (alt && alt.f === f && alt.q.length === q.length && alt.q.every((o, i) => o === q[i])) { dazu[eid] = alt.o; continue; }
    const st = normZustand(f, q.map((o) => (o ? normRoh(f, o.state, o.attributes) : undefined)), q.map((o) => ((o || {}).attributes || {}).unit_of_measurement));
    const a = { friendly_name: f.text || eid }, dc = f.attribut ? "temperature" : (((q[0] || {}).attributes) || {}).device_class;
    const zeit = q.filter((o) => o).map((o) => (f.attribut && o.last_updated) || o.last_changed || o.last_updated).sort((x, y) => Date.parse(x) - Date.parse(y)).pop();   // die juengste Quelle, wie das Bild bei Listen: nachts steht die Einspeisung stundenlang auf 0
    if (!normZustandsform(f)) { a.unit_of_measurement = f.soll; a.state_class = "measurement"; if (dc) a.device_class = dc; }
    if (st === "unavailable" && f.summe && f.soll === "W") Object.assign(a, normTeil(f, q));
    const o = { entity_id: eid, state: st, attributes: a, last_changed: zeit, last_updated: zeit };
    merk.set(eid, { f: f, q: q, o: o });
    dazu[eid] = o;
  }
  const steht = (id, ab) => {   // HA raeumt auch die letzte Zeile weg, wenn sich ein Wert laenger nicht aendert: dann galt der heutige Zustand schon vor dem Fenster
    const o = S[id], t = Date.parse(ab);
    return o && Date.parse(o.last_changed) <= t ? [{ s: o.state, a: Date.parse(o.last_updated) <= t ? o.attributes : {}, lu: t / 1000 }] : undefined;   // die Zusatzangabe von heute galt nur, wenn sich seither auch sie nicht aenderte
  };
  const holen = (msg) => {
    const feld = !msg ? null : msg.type === "recorder/statistics_during_period" ? "statistic_ids" : msg.type === "history/history_during_period" ? "entity_ids" : null;
    const ids = feld && Array.isArray(msg[feld]) ? msg[feld] : [];
    if (!ids.some((id) => N[id] && !S[id])) return hass.callWS(msg);
    const fragen = Array.from(new Set([].concat.apply([], ids.map((id) => (N[id] && !S[id] ? normQuellen(N[id]) : [id])))));
    const mitA = feld === "entity_ids" ? Array.from(new Set([].concat.apply([], ids.map((id) => (N[id] && !S[id] && N[id].attribut ? normQuellen(N[id]) : []))))) : [];   // ATTRIBUT_V1: diese brauchen ihre Attribute
    const voll = mitA.length ? hass.callWS(Object.assign({}, msg, { [feld]: mitA, minimal_response: false, no_attributes: false })) : Promise.resolve({});
    return Promise.all([hass.callWS(Object.assign({}, msg, { [feld]: fragen })), voll]).then(([a, va]) => {
      const aus = {}, r = a || {}, rv = va || {};
      for (const id of ids) {
        const f = N[id] && !S[id] ? N[id] : null, q = f ? normQuellen(f) : [], l = !f ? r[id]
          : feld === "statistic_ids" ? normStatistik(f, q.map((x) => r[x]), q.map(einh), msg.period) : normVerlauf(f, q.map((x) => { const l_ = f.attribut ? rv[x] : r[x]; return Array.isArray(l_) && l_.length ? l_ : steht(x, msg.start_time); }), q.map(einh));
        if (l) aus[id] = l;
      }
      return aus;
    });
  };
  return Object.assign({}, hass, { states: Object.assign({}, S, dazu), callWS: typeof hass.callWS === "function" ? holen : hass.callWS });
}
// das Modell -> {Norm-Entity: Form}, nur was die Seite rechnen kann; null = nichts umzurechnen (dann bekommen die Teile hass unveraendert)
export function normAus(modell) {
  const N = modell && modell.normierung, aus = {};
  if (N && typeof N === "object") for (const eid of Object.keys(N)) if (normKann(N[eid])) aus[eid] = N[eid];
  return Object.keys(aus).length ? aus : null;
}
function aufzaehlung(l) { return l.length < 2 ? (l[0] || "") : l.slice(0, -1).join(", ") + " und " + l[l.length - 1]; }

// STELLER_STAND_V1 (PANEL_V11, e4712a): ein Eintrag von steller_stand -> die Zeile im Block "Steuerung" (immer, mit dem Alter des Stands) bzw. der
// Satz fuer die Sonderfall-Zeile ("" = nichts Besonderes). Antwortet ein Steller-Motor nicht, steht das nur im Block (rot wird es mit Motor schweigt).
function stellerAbweichung(s, hauptAktiv, hauptAus) {
  if (!s || typeof s !== "object" || s.erreichbar !== true) return "";
  const wer = String(s.name || "Motor");
  if (s.not_aus === true) return hauptAktiv ? "" : wer + ": Akku-Steuerung angehalten seit " + uhrzeit(s.seit) + (s.von ? " (von " + s.von + ")" : "");
  if (s.not_aus !== false) return wer + " meldet keinen Schutz-Zustand";
  if (hauptAktiv) return wer + ": Akku-Steuerung nicht angehalten";
  const w = (Array.isArray(s.wege) ? s.wege : []).filter((x) => x.nach_plan !== true && !(x.nach_plan === false && (hauptAus || []).indexOf(x.stellweg) >= 0))
    .map((x) => String(x.wort || x.stellweg) + (x.nach_plan === false ? " im Grundzustand" + (x.seit ? " seit " + uhrzeit(x.seit) : "") : " unbekannt"));
  return w.length ? wer + ": " + aufzaehlung(w) : "";
}
function zweistellig(n) { return n < 10 ? "0" + n : "" + n; }
function uhrzeit(iso) {
  const d = new Date(iso);
  if (isNaN(d.getTime())) return "?";
  const hm = zweistellig(d.getHours()) + ":" + zweistellig(d.getMinutes());
  if (d.toDateString() === new Date().toDateString()) return hm;
  return zweistellig(d.getDate()) + "." + zweistellig(d.getMonth() + 1) + ". " + hm;
}
function alterText(sekunden) {
  if (!isFinite(sekunden)) return "?";
  const s = Math.max(0, Math.round(sekunden));
  if (s < 90) return s + " s";
  const m = Math.round(s / 60);
  if (m < 90) return m + " min";
  const h = Math.round(m / 6) / 10;
  if (h < 36) return ("" + h).replace(".", ",") + " h";
  return Math.round(h / 24) + " d";
}
// NEUE_FASSUNG_V1 (Nutzer 27.11. 20:31/20:47, BEREINIGT_V1: nach jedem Buendel war Strg+F5 noetig): die Seite laedt ihre Teile einmal je Browser-Seite;
// meldet HA danach andere Teile (Integration neu geladen oder HA neu gestartet -- HA reicht die Seiten-Info nach, auch an die Karte), laedt sich
// die Browser-Seite einmal neu. Je Fassung hoechstens einmal (sessionStorage); ohne Speicher gar nicht (keine Schleife).
const FASSUNG_SCHLUESSEL = "energiesteuerung_fassung";
// SEITE_NEU_V1 (27.12.2026, fremdes Haus: das Handy zeigte Tage nach dem Update noch die alte Seite): aendert sich die Seiten-Info, setzt HA in der Seitenleiste ein
// NEUES Element derselben alten Klasse ein, der Setter panel sieht dort nie einen Wechsel. Darum merkt sich das Modul die Fassung, nicht das Element.
let GELADEN;
let LETZTES = null;   // STAND_BLEIBT_V1: Plan, Modell und Verlauf des vorigen Elements; HA baut die Seite nach fuenf Minuten im Hintergrund neu
function fassungSig(panel) {
  const c = (panel && panel.config) || {};
  const t = c.teile || {};
  const pc = c._panel_custom || {};
  return Object.keys(t).sort().map((k) => k + "=" + t[k]).join(",") + "|" + (typeof pc.module_url === "string" ? pc.module_url : "");
}
function fassungNeuLaden(sig) {
  try {
    if (window.sessionStorage.getItem(FASSUNG_SCHLUESSEL) === sig) return false;
    window.sessionStorage.setItem(FASSUNG_SCHLUESSEL, sig);
  } catch (e) { return false; }
  if (typeof window.__energiesteuerungNeuLaden === "function") window.__energiesteuerungNeuLaden(sig);   // nur das Pruefgeruest
  else window.location.reload();
  return true;
}
function sekundenSeit(iso) { return (Date.now() - new Date(iso).getTime()) / 1000; }

function modellSig(a) {   // der Inhalt ohne den Zeitpunkt, zu dem er gebildet wurde
  try { return JSON.stringify([Object.assign({}, a.anzeige, { erzeugt: null, standort_md5: null, katalog_md5: null }), a.kacheln || null, a.kachel_namen || null]); } catch (e) { return ""; }
}

// PROTOKOLL_APP_V1: laeuft die Seite in der Home-Assistant-App (Android, iPhone)? Wie die Oberflaeche von Home Assistant es selbst erkennt
function inAndroidApp() {
  return !!(window.externalAppV2 || window.externalApp);
}

function inApp() {
  const w = window;
  return !!(w.externalAppV2 || w.externalApp || (w.webkit && w.webkit.messageHandlers && w.webkit.messageHandlers.getExternalAuth) || w.location.search.includes("external_auth=1"));
}

const LAGE_GILT_MS = 600000;   // KOPF_OBEN_V1: so alt darf ein gruener Satz oben sein
// KOPF_OBEN_V1: Wetterwoerter von Home Assistant -> Zeichen mdi:weather-*
const WETTER_BILD = { sunny: "sunny", "clear-night": "night", partlycloudy: "partly-cloudy", cloudy: "cloudy", fog: "fog", rainy: "rainy", pouring: "pouring", snowy: "snowy", "snowy-rainy": "snowy-rainy",
  lightning: "lightning", "lightning-rainy": "lightning-rainy", hail: "hail", windy: "windy", "windy-variant": "windy-variant", exceptional: "cloudy-alert" };
// KOPF_OBEN_V1: Zeichen des Menues (Material Design Icons, wie Home Assistant)
const MENUE_BILD = {
  planung: "M19 19H5V8h14m-3-7v2H8V1H6v2H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V5a2 2 0 0 0-2-2h-1V1z",
  verbrauch: "M7 2v11h3v9l7-12h-4l4-8z",
  holzpause: "M12 23a7.500 7.500 0 0 1-5.140-12.950C8.500 8.500 11.500 6.500 11 1.500c6 4 9 8 3 14 1 0 2.500 0 5-2.470.27.77.5 1.600.5 2.470a7.500 7.500 0 0 1-7.500 7.500z",
  waechter: "M12 1 3 5v6c0 5.5 3.800 10.700 9 12 5.200-1.300 9-6.500 9-12V5zm-2 16-4-4 1.400-1.400L10 14.200l6.600-6.600L18 9z",
  anordnen: "M3 3h8v8H3zm10 0h8v5h-8zM3 13h8v8H3zm10-3h8v11h-8z",
  einrichtung: "M12 15.500A3.500 3.500 0 1 1 12 8.500a3.500 3.500 0 0 1 0 7m7.430-2.530a7.800 7.800 0 0 0 0-1.940l2.110-1.650a.5.5 0 0 0 .12-.64l-2-3.460a.5.5 0 0 0-.61-.22l-2.490 1a7.300 7.300 0 0 0-1.690-.98l-.38-2.650A.5.5 0 0 0 14 2h-4a.5.5 0 0 0-.5.42l-.37 2.650c-.61.25-1.170.59-1.690.98l-2.490-1a.5.5 0 0 0-.61.22l-2 3.460a.5.5 0 0 0 .12.640l2.110 1.650a7.800 7.800 0 0 0 0 1.940l-2.110 1.650a.5.5 0 0 0-.12.640l2 3.460c.12.220.39.300.61.220l2.490-1c.52.400 1.080.730 1.690.980l.37 2.650c.04.240.25.420.5.420h4c.25 0 .46-.180.5-.420l.37-2.650c.61-.250 1.170-.580 1.690-.980l2.490 1c.22.080.49 0 .61-.220l2-3.460a.5.5 0 0 0-.12-.640z",
};
class EnergiesteuerungPanel extends HTMLElement {
  constructor() {
    super();
    this._hass = null;
    this._narrow = false;
    this._panel = null;
    this._uhr = null;
    this._planUhr = null;
    this._gebaut = false;
    this._kacheln = {};
    this._teile = {};
    this._anzeige = null;
    this._plan = null;
    this._geladen = false;
    this._letzteStates = null;
    this._schutzFehler = "";   // SCHUTZ_V1
    this._schutzFehlerUm = 0;
    this._schutzLaeuft = false;
    this._dlgArt = null;
    this.attachShadow({ mode: "open" });
    this._norm = null;   // NORM_SEITE_V1
    this._normMerk = new Map();
    this._hassVon = null;
    this.addEventListener("hass-more-info", (ev) => {   // eine umgerechnete Entity gibt es in HA nicht: der HA-Dialog zeigt ihre Quelle
      const d = ev.detail, f = d && this._norm && this._norm[d.entityId];
      if (f && !(this._hass.states || {})[d.entityId]) d.entityId = normQuellen(f)[0];
    }, true);
    this._aufSicht = () => { if (document.visibilityState === "visible") this._planHolen(); };
  }

  set hass(hass) {
    this._hass = hass;
    this._bauen();
    this._laden();
    if (hass && hass.states !== this._letzteStates) { this._letzteStates = hass.states; this._zeichnen(); }
    for (const n of Object.keys(this._teile)) this._teilSetzen(n, "hass", this._hassTeile());
  }
  get hass() { return this._hass; }
  _hassTeile() {   // NORM_SEITE_V1: was die Teile bekommen
    if (!this._norm || !this._hass) return this._hass;
    if (this._hassVon !== this._hass) { this._hassNorm = normHass(this._hass, this._norm, this._normMerk); this._hassVon = this._hass; }
    return this._hassNorm;
  }
  _modellGilt(a) {   // das Modell und seine Formen gelten immer zusammen
    this._anzeige = a;
    this._melderSetzen();
    this._norm = normAus(a.anzeige);
    const wr = ((a.anzeige || {}).ableitungen || {})["aus.waermeplan_48h"];
    this._wetterRolle = wr && typeof wr.entity_id === "string" ? wr.entity_id : "";   // KOPF_OBEN_V1
    this._hassVon = null;
  }
  set narrow(wert) {
    this._narrow = !!wert;
    this._zeichnen();
    for (const n of Object.keys(this._teile)) this._teilSetzen(n, "narrow", this._narrow);
  }
  get narrow() { return this._narrow; }
  set panel(wert) {
    this._panel = wert;
    const sig = fassungSig(wert);   // NEUE_FASSUNG_V1
    if (GELADEN === undefined) GELADEN = sig;
    else if (sig !== GELADEN) {
      this._fassungOffen = sig;   // nie mitten im Anordnen (der Entwurf ginge verloren; Zweitpruefer e2712f): nachgeholt alle 10 s
      if (this._fassungNachholen()) return;
    }
    this._laden();
  }
  _fassungNachholen() {
    const sig = this._fassungOffen;
    if (!sig) return false;
    const b = this._teile && this._teile.bild;
    if (b && b._bearbeiten) return false;
    this._fassungOffen = null;
    return fassungNeuLaden(sig);
  }
  get panel() { return this._panel; }

  connectedCallback() {
    this._modellNachziehen();   // wieder eingehaengt (zurueck von "Konfigurieren")
    this._uhr = window.setInterval(() => { this._zeichnen(); this._fassungNachholen(); }, 10000);   // NEUE_FASSUNG_V1: nach dem Anordnen nachholen
    this._planUhr = window.setInterval(() => { if (document.visibilityState === "visible") this._planHolen(); }, PLAN_TAKT_MS);
    document.addEventListener("visibilitychange", this._aufSicht);
    this._bauen();
    this._zeichnen();
  }
  disconnectedCallback() {
    if (this._anzeige && this._anzeige.ok) LETZTES = { modell: Object.assign({}, this._anzeige, this._teile.bild ? { anordnung: this._teile.bild._anordnungRoh || this._anzeige.anordnung || null } : {}), plan: this._plan && this._plan.ok === true ? this._plan : null, zeit: this._teile.zeit ? this._teile.zeit.stand || null : null };   // STAND_BLEIBT_V1
    window.clearInterval(this._uhr);
    window.clearInterval(this._planUhr);
    window.clearTimeout(this._planNochmal);
    window.clearTimeout(this._modellNochmal);
    this._modellNochmal = 0;
    if (this._stellt) this._stellt.ruhe();   // STELLJOURNAL_V1
    document.removeEventListener("visibilitychange", this._aufSicht);
    this._uhr = null;
    this._planUhr = null;
  }

  // Ein Teil (Bild, Zeitstrahl) kippt nie den Rahmen: wirft sein Setter, steht an seiner Stelle ein Satz (Zweitpruefer e1912b Nr. 1).
  _teilSetzen(name, feld, wert) {
    const el = this._teile[name];
    if (!el) return;
    try {
      el[feld] = wert;
    } catch (e) {
      this._teile[name] = null;
      const satz = this._el("div", "satz", "Teil gestoppt: " + fehlerText(e));
      satz.setAttribute("data-rolle", "satz-" + name);
      if (el.parentNode) el.replaceWith(satz);
      this._platz[name].box.classList.remove("da");
      this._platz[name].satz = satz;
      this._wartet = true;   // FEHLER_GEHT_V1: der naechste Takt setzt den Teil neu ein, der Satz bleibt nicht bis zum Neuladen
      this._baldNachholen();
    }
  }

  _cfg() { return (this._panel && this._panel.config) || {}; }
  _domain() { return this._cfg().domain || DOMAIN_VORGABE; }

  _el(tag, klasse, text) {
    const el = document.createElement(tag);
    if (klasse) el.className = klasse;
    if (text !== undefined && text !== null) el.textContent = text;
    return el;
  }

  // Einmal: Gerippe der Seite. Danach nur Texte/Attribute.
  _bauen() {
    if (this._gebaut || !this.shadowRoot) return;
    const seite = this._el("div", "seite");
    const kopf = this._el("div", "kopf");
    this._menue = this._el("button", "menue", "\u2630");
    this._menue.setAttribute("aria-label", "Men\u00fc");
    this._menue.addEventListener("click", () => {
      this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true }));
    });
    this._kopf = kopf;
    kopf.appendChild(this._el("h1", "", TITEL));
    seite.appendChild(kopf);
    seite.appendChild(this._nzBauen());   // NUR_ZEIGEN_V1: ganz oben, solange die App nur zeigt
    this._zeile = this._el("div", "status");
    this._zeile.setAttribute("data-rolle", "statuszeile");
    this._zWer = this._el("span", "wer", "");
    this._zWort = this._el("span", "wort", "");
    this._zGrund = this._el("span", "grund", "");
    this._zAlter = this._el("span", "alter", "");
    this._zeile.append(this._zWer, this._zWort, this._zGrund, this._zAlter);
    kopf.appendChild(this._zeile);   // KOMPAKT_V1: neben dem Titel
    this._kopfBauen(kopf, seite);   // KOPF_OBEN_V1
    this._schutzBauen(kopf);   // SCHUTZ_V1; PANEL_V9: baut den Block Steuerung (im Kopf nichts)
    this._platz = {};
    this._neu = this._el("div", "nurzeigen neustart");   // NEUSTART_SAGEN_V1: uebernommen, gilt erst nach dem Neustart
    this._neu.setAttribute("data-rolle", "neustart");
    this._neu.style.display = "none";
    const nt = this._el("div", "nz-text");
    this._neuUnter = this._el("div", "nz-unter", "");
    nt.append(this._el("b", "", "Deine \u00c4nderungen gelten noch nicht"), this._neuUnter);
    this._neuKnopf = this._el("button", "s-knopf nz-los", "App neu starten");
    this._neuKnopf.type = "button";
    this._neuKnopf.addEventListener("click", () => this._appNeuStarten());
    this._neu.append(nt, this._neuKnopf);
    seite.appendChild(this._neu);
    this._stelltHinweis = this._el("div", "");   // STELLJOURNAL_V1: laufender oder juengster Schalt-Test, leer ohne
    seite.appendChild(this._stelltHinweis);
    for (const [name, titel] of [["bild", "Anlage"], ["zeit", "Verlauf und Plan"]]) {
      const box = this._el("section", "teil teil-" + name);
      box.setAttribute("data-teil", name);
      if (name !== "bild") box.appendChild(this._el("h2", "", titel));   // KOMPAKT_V1: das Bild ohne Ueberschrift
      const satz = this._el("div", "satz", "l\u00e4dt \u2026");
      satz.setAttribute("data-rolle", "satz-" + name);
      box.appendChild(satz);
      seite.appendChild(box);
      this._platz[name] = { box, satz };
    }
    this._stand = this._el("div", "stand", "");
    this._stand.setAttribute("data-rolle", "standort-stand");
    this._stelltOrt = this._el("section", "teil stelltteil");   // STELLJOURNAL_V1: "Was die App geregelt hat"
    this._baenderBauen(seite);   // BAENDER_V1
    this._fTage = this._klapp("tage", "Fr\u00fchere Tage", "was die App geregelt hat", this._stelltOrt);
    this._fTage.style.display = "none";
    this._fSteuer = this._klapp("steuerung", "Steuerung", " ", this._steuer);   // PANEL_V9: der Block Steuerung
    this._urlOrt = this._el("div", "");   // URLAUB_ALLE_V1: zu sehen, sobald Home Assistant die zwei Zeiten kennt (urlaub.js)
    this._fUrl = this._klapp("urlaub", "Urlaub", " ", this._urlOrt);
    this._fUrl.style.display = "none";
    this._vbOrt = this._el("div", ""); this._hpOrt = this._el("div", "");   // VORHABEN_V1: wie der Urlaub, zu sehen ueber das Menue oder solange etwas eingetragen ist (vorhaben.js)
    this._fVb = this._klapp("verbrauch", "Gro\u00dfer Verbrauch geplant", " ", this._vbOrt);
    this._fHp = this._klapp("holzpause", "Kein Holz bis", " ", this._hpOrt);
    this._fVb.style.display = this._fHp.style.display = "none";
    this._kostOrt = this._el("div", "");   // KOSTEN_V1: zu sehen, sobald die App den ersten Tag gemessen hat (kosten.js)
    this._fKost = this._klapp("kosten", "Was der Strom gekostet hat", " ", this._kostOrt);
    this._fKost.style.display = "none";
    this._lernOrt = this._el("div", "");   // LERNKARTE_V1: zu sehen, sobald die App etwas Gelerntes nennt (lernen.js)
    this._fLern = this._klapp("gelernt", "Was die App gelernt hat", " ", this._lernOrt);
    this._fLern.style.display = "none";
    const fach = this._el("div", "fach");
    this._fFach = this._klapp("fachleute", "F\u00fcr Fachleute", "Messwerte der App, Protokoll", fach);
    seite.append(this._fUrl, this._fVb, this._fHp, this._fKost, this._fTage, this._fLern, this._fSteuer, this._fFach);
    const motor = this._el("section", "teil motorteil");
    motor.appendChild(this._el("h2", "", "App"));
    this._raster = this._el("div", "raster");
    motor.appendChild(this._raster);
    fach.appendChild(motor);
    fach.appendChild(this._protokollBauen());   // PROTOKOLL_KNOPF_V1 (PANEL_V12)
    fach.appendChild(this._stand);
    this._seite = seite;
    this.shadowRoot.replaceChildren(this._stil(), seite);
    this._gebaut = true;
  }

  // Einmal je Seite: Teile laden, Anzeige-Modell holen, Plan holen.
  _laden() {
    if (this._geladen || !this._hass || !this._hass.callWS || !this._panel || !this._gebaut) return;
    this._geladen = true;
    if (!this._plan && LETZTES && LETZTES.plan && Date.now() - Date.parse(LETZTES.plan.um) < PLAN_GILT_MS) this._plan = LETZTES.plan;   // STAND_BLEIBT_V1
    const cfg = this._cfg();
    const teile = cfg.teile || {};
    const basis = cfg.static || "/energiesteuerung_static";
    const plan = [["bild", "anlagenbild.js", "energiesteuerung-anlagenbild"], ["zeit", "zeitstrahl.js", "energiesteuerung-zeitstrahl"]];
    const geholt = this._anzeigeHolen();
    const bv = teile["baender.js"];   // BAENDER_V1: vor dem Zeitstrahl, damit er die Baender unter sein Diagramm haengen kann; fehlt der Teil, bleibt die Seite
    const baender = bv ? import(basis + "/baender.js?v=" + bv).catch((e) => { this._bHuelle.title = "Zeitb\u00e4nder nicht geladen: " + fehlerText(e); this._ohneMelder = true; this._zeichnen(); }) : Promise.resolve();
    for (const [name, datei, element] of plan) {
      const v = teile[datei];
      if (!v) { this._satz(name, "Dieser Teil fehlt in dieser Fassung."); continue; }
      import(basis + "/" + datei + "?v=" + v)
        .then(() => (name === "zeit" ? baender : null))
        .then(() => geholt)
        .then((a) => this._teilEinsetzen(name, element, a))
        .catch((e) => this._satz(name, teilFehlt(e)))
        .then(() => { if (name === "zeit") this._baenderSetzen(); });
    }
    if (!teile["zeitstrahl.js"]) baender.then(() => this._baenderSetzen());
    const sv = teile["stellt.js"];
    if (sv) {   // STELLJOURNAL_V1: fehlt oder scheitert der Teil, bleibt die Seite wie vorher
      import(basis + "/stellt.js?v=" + sv).then((m) => {
        this._stellt = new m.Stellt({ hinweis: this._stelltHinweis, ort: this._stelltOrt, huelle: this._fTage, holen: () => this._stelltHolen(), gesehen: (k) => this._hass.callWS({ type: this._domain() + "/stellt_gesehen", test: k }) });
        if (this._teile.bild) this._teile.bild.stellt = this._stellt;
        this._stellt.laden();
      }).catch((e) => { this._stelltHinweis.title = "Liste nicht geladen: " + fehlerText(e); });
    }
    const wv = teile["wasser.js"];
    if (wv) {   // WW_KARTE_V1: fehlt oder scheitert der Teil, bleibt die Seite wie vorher
      import(basis + "/wasser.js?v=" + wv).then((m) => {
        this._ww = m;   // SEITE_KOMPAKT_V1: Worte und Kurve fuer die Kachel im Bild und die Zeile unter der Akkukurve
        this._wasserSetzen();
      }).catch((e) => { this._stand.title = "Warmwasser nicht geladen: " + fehlerText(e); });
    }
    const fv = teile["zeitfeld.js"], zeitfeld = () => import(basis + "/zeitfeld.js?v=" + fv);   // ZEITFELD_V1: Datum und Uhrzeit, fuer Urlaub und Vorhaben
    const uv = teile["urlaub.js"];
    if (uv) {   // URLAUB_ALLE_V1: fehlt oder scheitert der Teil, bleibt die Seite wie vorher
      Promise.all([import(basis + "/urlaub.js?v=" + uv), zeitfeld()]).then(([m, z]) => {
        this._url = new m.Urlaub({ ort: this._urlOrt, unter: this._fUrl.querySelector(".k-unter"), huelle: this._fUrl, Zeitfeld: z.Zeitfeld,
          holen: () => this._hass.callWS({ type: this._domain() + "/urlaub" }).catch(() => ({ ok: false })),
          senden: (ab, bis) => this._hass.callWS({ type: this._domain() + "/urlaub_setzen", ab, bis }) });
        if (this._plan) this._url.plan(this._plan);
        this._url.laden();
      }).catch((e) => { this._stand.title = "Urlaub nicht geladen: " + fehlerText(e); });
    }
    const vv = teile["vorhaben.js"];
    if (vv) {   // VORHABEN_V1: fehlt oder scheitert der Teil, bleibt die Seite wie vorher
      Promise.all([import(basis + "/vorhaben.js?v=" + vv), zeitfeld()]).then(([m, z]) => {
        const ruf = (typ, d) => this._hass.callWS(Object.assign({ type: this._domain() + "/" + typ }, d)), neu = () => this._vorhabenLaden();
        this._vb = new m.Verbrauch({ ort: this._vbOrt, unter: this._fVb.querySelector(".k-unter"), huelle: this._fVb, Zeitfeld: z.Zeitfeld, senden: (d) => ruf("verbrauch_setzen", d), neu });
        this._hp = new m.HolzPause({ ort: this._hpOrt, unter: this._fHp.querySelector(".k-unter"), huelle: this._fHp, Zeitfeld: z.Zeitfeld, senden: (bis) => ruf("holz_setzen", { bis }), neu });
        if (this._plan) for (const k of [this._vb, this._hp]) k.plan(this._plan);
        neu();
      }).catch((e) => { this._stand.title = "Vorhaben nicht geladen: " + fehlerText(e); });
    }
    const kv = teile["kosten.js"];
    if (kv) {   // KOSTEN_V1: fehlt oder scheitert der Teil, bleibt die Seite wie vorher
      import(basis + "/kosten.js?v=" + kv).then((m) => {
        this._kost = new m.Stromkosten({ ort: this._kostOrt, unter: this._fKost.querySelector(".k-unter"), huelle: this._fKost,
          holen: () => this._hass.callWS({ type: this._domain() + "/kosten" }).then((d) => { this._kennzahlen(m, d); return d; }, () => ({ ok: false })) });
        this._kost.laden();
      }).catch((e) => { this._stand.title = "Stromkosten nicht geladen: " + fehlerText(e); });
    }
    const lv = teile["lernen.js"];
    if (lv) {   // LERNKARTE_V1: fehlt oder scheitert der Teil, bleibt die Seite wie vorher
      import(basis + "/lernen.js?v=" + lv).then((m) => {
        this._lernt = new m.Gelerntes({ ort: this._lernOrt, unter: this._fLern.querySelector(".k-unter"), huelle: this._fLern, holen: () => this._lernenFrage(),
          senden: (art, name, an, wert) => this._hass.callWS({ type: this._domain() + "/lernen_ausnahme", art, name, an, ...(wert ? { wert } : {}) }),
          admin: () => !!(this._hass && this._hass.user && this._hass.user.is_admin), einrichten: (wohin) => this._einrichten(wohin),   // WAS_FEHLT_V1
          hass: () => this._hassNorm || this._hass,   // TAG_STUNDEN_V1: mit den umgerechneten Sensoren
          verlauf: (ids, von, bis) => (this._hassNorm || this._hass).callWS({ type: "recorder/statistics_during_period", start_time: von, end_time: bis, statistic_ids: ids, period: "hour", types: ["mean"], units: {} }) });
        this._lernt.laden();
      }).catch((e) => { this._stand.title = "Gelerntes nicht geladen: " + fehlerText(e); });
    }
    this._planHolen();
  }

  // ---- BAENDER_V1: je Geraet ein Zeitband. Der Zeitstrahl haengt sie selbst unter sein Diagramm (gleiche Zeitachse, erkennbar an mitBaendern); kann er es
  // nicht, stehen sie hier darunter mit eigener Achse. Bedient wird nur hier: das Element meldet "energiesteuerung-baender", die Seite fragt nach wie immer.
  _klapp(rolle, titel, unter, inhalt) {
    const d = this._el("details", "teil klapp"), s = this._el("summary", "");
    d.setAttribute("data-rolle", "klapp-" + rolle);
    s.appendChild(this._el("b", "", titel));
    if (unter) s.appendChild(this._el("span", "k-unter", unter));
    d.append(s, inhalt);
    return d;
  }
  // ---- KOPF_OBEN_V1 (26.12.2026, Nutzer: Auswahl "Bild zuerst"): eine Zeile ueber dem Bild. Links ein Zustand (der Satz ueber den Baendern), rechts Wetter und das
  // Menue. Was Aufmerksamkeit braucht, steht als eigene Zeile darunter und nie nur im Menue.
  _kopfBauen(kopf, seite) {
    const knopf = (k, los) => { const b = this._el("button", k); b.type = "button"; b.addEventListener("click", los); return b; };
    this._kZustand = knopf("k-zustand", () => this._zuBaendern());
    this._kZustand.setAttribute("data-rolle", "kopf-zustand");
    this._kPunkt = this._el("i", "");
    this._kWort = this._el("span", "", "");
    this._kStand = this._el("small", "", "");
    this._kZustand.append(this._kPunkt, this._kWort, this._kStand);
    this._kWetter = knopf("k-wetter", () => { if (this._wetterEid) this._mehrInfo(this._wetterEid); });
    this._kWetter.setAttribute("data-rolle", "kopf-wetter");
    this._mKnopf = knopf("m-knopf", () => this._menueAuf(this._mListe.hidden));
    this._mKnopf.innerHTML = '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path fill="currentColor" d="M12 16a2 2 0 1 1 0 4 2 2 0 0 1 0-4m0-6a2 2 0 1 1 0 4 2 2 0 0 1 0-4m0-6a2 2 0 1 1 0 4 2 2 0 0 1 0-4"/></svg>';
    for (const [k, w] of [["data-rolle", "kopf-menue"], ["aria-label", "Mehr"], ["aria-haspopup", "menu"], ["aria-expanded", "false"]]) this._mKnopf.setAttribute(k, w);
    this._mListe = this._el("div", "m-liste");
    this._mListe.setAttribute("role", "menu");
    this._mListe.setAttribute("data-rolle", "kopf-menue-liste");
    this._mListe.hidden = true;
    this._mListe.addEventListener("keydown", (e) => {
      const P = Array.from(this._mListe.querySelectorAll("button")), i = P.indexOf(this.shadowRoot.activeElement);
      if (e.key === "Escape") { this._menueAuf(false); this._mKnopf.focus(); }
      else if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); P[(i + (e.key === "ArrowDown" ? 1 : P.length - 1)) % P.length].focus(); }
    });
    seite.addEventListener("pointerdown", (e) => { if (!this._mListe.hidden && !this._mListe.contains(e.target) && !this._mKnopf.contains(e.target)) this._menueAuf(false); });
    const rechts = this._el("div", "k-rechts");
    rechts.append(this._mKnopf, this._mListe);
    kopf.append(this._kZustand, this._kWetter, rechts);
    this._kMeldung = this._el("div", "k-meldung");
    this._kMeldung.setAttribute("data-rolle", "kopf-meldung");
    this._kMeldung.setAttribute("role", "status");
    this._kMeldung.style.display = "none";
    seite.appendChild(this._kMeldung);
  }
  _mehrInfo(eid) {
    const ev = new Event("hass-more-info", { bubbles: true, composed: true });
    ev.detail = { entityId: eid };
    this.dispatchEvent(ev);
  }
  // KENNZAHLEN_V1: Autarkie und Ersparnis fuer die Reihe unter dem Bild, aus derselben Antwort wie der Abschnitt Stromkosten
  _kennzahlen(m, d) {
    if (!d || !d.ok) return;
    const x = d.autark, K = { autark: null, geld: null, ohneAkku: !!x && !x.akku, geldAuf: () => { if (this._fKost.style.display === "none") return; this._fKost.open = true; this._fKost.scrollIntoView({ block: "start", behavior: "smooth" }); } };
    if (x) {
      K.autark = typeof x.pct === "number" ? { titel: "Strom-Autarkie", wert: Math.round(x.pct) + "\u00a0%", unter: (x.tage >= 28 ? "letzte 30 Tage, " : "an " + x.tage + " Tagen, ") + Math.round(x.bezug) + "\u00a0kWh zugekauft", art: x.pct >= 80 ? "gut" : "" }
        : { titel: "Strom-Autarkie", wert: x.noch === 1 ? "ab morgen" : "noch " + x.noch + " Tage", unter: "dann steht hier der erste Wert", art: "" };
    }
    try { K.geld = typeof m.kachel === "function" && Array.isArray(d.tage) && d.tage.length ? m.kachel(d) || null : null; } catch (e) { K.geld = null; }
    this._kennz = K;
    if (this._teile.bild) this._teile.bild.kennzahlen = K;
  }
  _zuBaendern() {
    const z = this._teile.baender || (this._teile.zeit && this._teile.zeit.shadowRoot && this._teile.zeit.shadowRoot.querySelector("energiesteuerung-baender"));
    if (z) z.scrollIntoView({ block: "start", behavior: "smooth" });
  }
  // nur, was es an diesem Haus und fuer diesen Menschen gibt
  _menuePunkte() {
    const b = this._teile.bild, h = this._hass || {}, P = [], { L, M, gut } = this._kopfStand(this._appGut);
    const auf = (f) => () => { f.style.display = ""; f.open = true; f.scrollIntoView({ block: "start", behavior: "smooth" }); };
    if (this._url && this._url.kann) P.push(["planung", "Urlaub", MENUE_BILD.planung, auf(this._fUrl)]);
    if (this._vb && this._vb.kann) P.push(["verbrauch", "Gro\u00dfer Verbrauch geplant", MENUE_BILD.verbrauch, auf(this._fVb)]);
    if (this._hp && this._hp.kann) P.push(["holzpause", "Kein Holz bis", MENUE_BILD.holzpause, auf(this._fHp)]);
    if (L || M.length) P.push(["waechter", "W\u00e4chter", MENUE_BILD.waechter, () => this._zuBaendern(), M.length ? String(M.reduce((n, m) => n + 1 + m.mehr, 0)) : gut ? "in Ordnung" : "", M.length ? M[0].art : "ok"]);
    if (b && b.darfAnordnen && b.darfAnordnen()) P.push(["anordnen", "Kacheln anordnen", MENUE_BILD.anordnen, () => b.anordnen()]);
    if (h.user && h.user.is_admin && h.panels && h.panels[EINRICHTEN_PFAD]) P.push(["einrichtung", "Einrichtung", MENUE_BILD.einrichtung, () => this._einrichten("")]);
    return P;
  }
  _menueAuf(auf) {
    if (auf && !this._menuePunkte().length) return;
    this._mListe.hidden = !auf;
    this._mKnopf.setAttribute("aria-expanded", auf ? "true" : "false");
    if (!auf) return;
    this._mListe.replaceChildren(...this._menuePunkte().map((p) => {
      const k = this._el("button", "m-punkt");
      k.type = "button";
      k.setAttribute("role", "menuitem");
      k.setAttribute("data-rolle", "menue-" + p[0]);
      k.innerHTML = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="' + p[2] + '"/></svg>';   // nur feste Zeichen aus MENUE_BILD
      k.appendChild(this._el("span", "", p[1]));
      if (p[4]) k.appendChild(this._el("em", "z-" + p[5], p[4]));
      k.addEventListener("click", () => { this._menueAuf(false); this._mKnopf.focus(); p[3](); });
      return k;
    }));
    this._mListe.querySelector("button").focus({ preventScroll: true });
  }
  // Wetter der App (Attribut wetter am Waermeplan, an jedem Haus gleich). Jetzt: der Aussenfuehler des Hauses vor der
  // Vorhersage. Ohne alles bleibt die Zeile weg.
  _wetterText() {
    const b = this._teile.bild, a = b && b.aussen ? b.aussen() : null;
    const q = this._wetterRolle, st = q && this._hass && this._hass.states[q], W = st && st.attributes && st.attributes.wetter;
    if (W && Array.isArray(W.tage)) {
      const j = new Date(), um = (n) => { const d = new Date(j.getFullYear(), j.getMonth(), j.getDate() + n), z = (x) => String(x).padStart(2, "0"); return d.getFullYear() + "-" + z(d.getMonth() + 1) + "-" + z(d.getDate()); };
      const zahl = (x) => typeof x === "number" && isFinite(x), tag = (n) => W.tage.find((t) => t && t.tag === um(n)) || {};
      const satz = (t) => [zahl(t.tmin) && zahl(t.tmax) ? (Math.round(t.tmin) + " bis " + Math.round(t.tmax) + "\u00b0").replace(/-/g, "\u2212") : "", zahl(t.regen_mm) ? (t.regen_mm < 0.1 ? "kein Regen" : "Regen " + String(Math.round(t.regen_mm * 10) / 10).replace(".", ",") + " mm") : ""].filter(Boolean).join(" \u00b7 ");
      const heute = satz(tag(0)), morgen = satz(tag(1)), h = typeof W.stand === "string" ? (j - new Date(W.stand)) / 36e5 : NaN;
      const gross = a ? a.text : zahl(W.jetzt_c) && h <= 6 ? (Math.round(W.jetzt_c * 10) / 10 || 0).toFixed(1).replace(".", ",").replace("-", "\u2212") + " \u00b0C" : "";   // eine alte Vorhersage ist kein "jetzt"
      if (gross || heute || morgen) return { gross: gross, bild: WETTER_BILD[tag(0).zustand] || "", rest: [heute && "heute " + heute, morgen && "morgen " + morgen, h > 6 ? "Vorhersage " + Math.round(h) + " h alt" : ""].filter(Boolean).join(" \u00b7 "), eid: (a && a.eid) || "" };
    }
    return a ? { gross: a.text, rest: "drau\u00dfen", eid: a.eid } : null;
  }
  _wetterBild(n) { const i = document.createElement("ha-icon"); i.icon = "mdi:weather-" + n; i.setAttribute("icon", i.icon); i.setAttribute("aria-hidden", "true"); return i; }
  _kopfZeichnen(datenStatus) {
    const appGut = datenStatus === "OK";
    this._appGut = appGut;
    const w = this._wetterText(), sigW = JSON.stringify(w);
    if (sigW !== this._wetterSig) {
      this._wetterSig = sigW;
      this._wetterEid = w ? w.eid : "";
      this._kWetter.replaceChildren(...(w ? [...(w.bild ? [this._wetterBild(w.bild)] : []), this._el("b", "", w.gross), document.createTextNode(" " + w.rest)] : []));
      this._kWetter.style.display = w ? "" : "none";
      this._kWetter.disabled = !this._wetterEid;
    }
    const { L, M, gut } = this._kopfStand(appGut);
    this._kZustand.style.display = L && !M.length && (gut || L.art !== "ok") ? "" : "none";
    this._kWetter.classList.toggle("allein", this._kZustand.style.display === "none");
    if (L) {
      this._kZustand.setAttribute("data-art", L.art);
      this._setze(this._kWort, L.text);
      this._setze(this._kStand, L.stand ? "Stand " + new Date(L.stand).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }) : "");
    }
    this._mKnopf.style.display = this._menuePunkte().length ? "" : "none";
    const sigM = JSON.stringify(M);
    if (sigM === this._meldungSig) return;
    this._meldungSig = sigM;
    this._kMeldung.style.display = M.length ? "" : "none";
    this._kMeldung.replaceChildren(...M.map((m) => {
      const z = this._el("div", "k-mzeile"), t = this._el("button", "k-mtext");
      z.setAttribute("data-art", m.art);
      t.type = "button";
      t.append(this._el("b", "", m.was), this._el("span", "", m.tun), this._el("span", "k-mehr", m.mehr ? (m.mehr === 1 ? "und ein weiterer Hinweis" : "und " + m.mehr + " weitere Hinweise") : ""));
      t.addEventListener("click", () => this._zuBaendern());
      z.appendChild(t);
      return z;
    }));
  }
  // Der Satz der Baender gilt nur, solange sie da sind; ein altes "in Ordnung" ist keins.
  _lage() {
    const b = this._teile.baender || (this._teile.zeit && this._teile.zeit.shadowRoot && this._teile.zeit.shadowRoot.querySelector("energiesteuerung-baender"));
    const L = b && b.isConnected && b.style.display !== "none" ? (customElements.get("energiesteuerung-baender") || {}).lage : null;
    if (L && !(L.art === "ok" && !(Date.now() - L.stand < LAGE_GILT_MS))) return L;
    const K = customElements.get("energiesteuerung-baender"), B = K && K.befund && this._hass ? K.befund(this._hass) : null;   // KEIN_BEFUND_WEG_V1: ohne die Baender sieht die Seite selbst nach
    if (!K && this._ohneMelder) return { art: "hinsehen", text: "Ein Teil der Seite fehlt", folge: "", tun: "Warnungen stehen hier gerade nicht. Bitte die Seite neu laden.", mehr: [], stand: 0 };
    return B ? { art: B.art, text: B.text || "", folge: B.folge || "", tun: B.tun || "", mehr: (B.mehr || []).map((x) => x.was), stand: 0 } : null;
  }
  // Ein Zustand aus App und Waechter: der Satz der Baender. Gruen nur, wenn er es sagt und die Daten da sind.
  _kopfStand(appGut) {
    const L = this._lage(), M = [];
    if (L && (L.art === "fehler" || L.art === "hinsehen")) {
      M.push(Object.assign({ art: L.art, mehr: L.mehr.length }, (customElements.get("energiesteuerung-baender") || { satz: (l) => ({ was: l.text, tun: l.tun }) }).satz(L)));
    }
    return { L: L, M: M, gut: appGut && !M.length && !!L && L.art === "ok" };
  }

  _baenderBauen(seite) {
    this._bHuelle = this._el("section", "teil teil-baender");
    this._bHuelle.style.display = "none";
    seite.appendChild(this._bHuelle);
    seite.addEventListener("energiesteuerung-baender", (ev) => this._baenderTat(ev.detail || {}));
  }
  _melderSetzen() { const K = customElements.get("energiesteuerung-baender"); if (K) K.kacheln = (this._anzeige && this._anzeige.kacheln) || []; }   // MELDER_V1
  _baenderSetzen() {
    this._melderSetzen();
    const k = customElements.get("energiesteuerung-baender"), z = customElements.get("energiesteuerung-zeitstrahl");
    if (this._teile.baender && this._teile.zeit && z && z.mitBaendern) {   // BAENDER_EINMAL_V1: der Zeitstrahl kam spaeter (Neustart der App) und traegt sie selbst: die Zeilen von hier gehen
      this._teile.baender.remove();
      this._teile.baender = null;
      this._bHuelle.style.display = "none";
    }
    if (this._platz.baender && this._platz.baender.satz && k) { this._platz.baender.satz.remove(); this._platz.baender.satz = null; }   // FEHLER_GEHT_V1
    if (!k || this._teile.baender || (this._teile.zeit && z && z.mitBaendern === true)) return;
    const el = document.createElement("energiesteuerung-baender");
    this._platz.baender = { box: this._bHuelle, satz: null };
    this._bHuelle.appendChild(el);
    this._bHuelle.style.display = "";
    this._teile.baender = el;
    el.anzeige = this._teile.bild && this._teile.bild.anzeige;
    this._wasserSetzen();
    this._teilSetzen("baender", "hass", this._hassTeile());
  }
  _einrichten(wohin) {
    window.history.pushState({ einrichtungVon: 1 }, "", "/" + EINRICHTEN_PFAD + wohin);
    window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
  }
  _baenderTat(d) {
    if (d.was === "lage") this._zeichnen();
    else if (d.was === "wp") { if (d.an) this._wAuf.click(); }   // ein Befehl, eine Stelle: der Knopf im Block Steuerung
    else if (d.was === "neustart") this._dialogFrage("app-neustart", "App neu starten", ["Das dauert etwa eine Minute. So lange schaltet die App nichts, danach geht es von selbst weiter."], "Neu starten", () => this._appNeuStarten());
    else if (d.was === "geraete") this._einrichten("?teil=automatiken");
    else if (d.was === "geraet" && d.id) this._einrichten("?geraet=" + encodeURIComponent(d.id) + "&voraus=1");   // VORAUS_FEHLT_V1
    else if (d.was === "automatik") this._dialogNachPlan(Array.isArray(d.sw) ? d.sw : null);
    else if (d.was === "verlauf" && this._stellt) { this._fTage.open = true; this._stellt.nur(Array.isArray(d.sw) ? d.sw : []); this._fTage.scrollIntoView({ block: "start" }); }
  }

  // NEUSTART_SAGEN_V1: ein Knopf statt "App oder Integration?"; energiesteuerung/app_neustart (einrichten.py). Geht es nicht, steht der ganze Weg da.
  _appNeuStarten() {
    if (this._neuLaeuft || !this._hass || !this._hass.callWS) return;
    const zeigen = (t) => { this._neuText = t; this._neuZeichnen(); }, weg = "Das ging nicht von hier. \u00d6ffne in Home Assistant Einstellungen, dann Apps, dann DEWO Energiesteuerung, und dr\u00fccke dort \u201eNeu starten\u201c.";
    this._neuLaeuft = Date.now();
    zeigen("Die App startet neu. Das dauert etwa eine Minute \u2026");
    window.setTimeout(() => { this._neuLaeuft = 0; this._neuText = ""; this._neuZeichnen(); }, 120000);
    this._hass.callWS({ type: this._domain() + "/app_neustart" }).then((r) => { if (!r || !r.ok) throw new Error("nein"); }).catch(() => { this._neuLaeuft = 0; zeigen(weg); });
  }
  _neuZeichnen() {
    const s = this._eigene().find((x) => x.schluessel === "status"), noetig = !!(s && (s.st.attributes || {}).neustart_noetig === true);
    const admin = !!(this._hass && this._hass.user && this._hass.user.is_admin);
    this._neu.style.display = noetig || this._neuText ? "" : "none";
    this._setze(this._neu.querySelector("b"), noetig && !this._neuLaeuft ? "Deine \u00c4nderungen gelten noch nicht" : this._neuLaeuft ? "Neustart l\u00e4uft" : "Neustart");
    this._setze(this._neuUnter, this._neuText || ("Dazu muss die App einmal neu starten, das dauert etwa eine Minute. Bis dahin nimmt sie keine Eingaben an. Es ist nichts kaputt." + (admin ? "" : " Das kann nur ein Admin.")));
    this._neuKnopf.style.display = admin && noetig && !this._neuLaeuft ? "" : "none";
  }
  _stelltHolen() {
    if (!this._hass || !this._hass.callWS) return Promise.resolve({ ok: false, grund: "keine Verbindung" });
    return this._hass.callWS({ type: this._domain() + "/stellt" }).then((r) => (r && r.grund ? Object.assign({}, r, { grund: appWort(r.grund) }) : r))
      .catch((e) => ({ ok: false, grund: "nicht lesbar (" + fehlerText(e) + ")", alt: !!(e && e.code === "unknown_command") }));
  }
  _stelltNeu() {   // ein Schalt-Test beginnt oder endet: gleich nachlesen, nicht erst mit dem Takt
    const x = this._stellt && this._eigene().find((e) => e.schluessel === "schalt_test");
    const sig = x ? x.st.state + "|" + ((x.st.attributes || {}).start || "") : "";
    if (this._stellt && this._stelltSig !== undefined && this._stelltSig !== sig) this._stellt.laden();
    if (this._stellt) this._stelltSig = sig;
  }

  _anzeigeHolen() {
    return this._hass.callWS({ type: this._domain() + "/anzeige" })
      .catch((e) => (!this._anzeige && keineLeitung(e) && LETZTES && LETZTES.modell && Object.assign({}, LETZTES.modell, { vorrat: true })) || ({ ok: false, weg: keineLeitung(e), grund: "Anzeige-Modell nicht lesbar (" + fehlerText(e) + ")" }));
  }

  _teilEinsetzen(name, element, a) {
    if (this._teile[name]) return;
    if (!a || !a.ok) { this._leer = !!(a && a.fehlt); this._leerDa = this._appDa(); this._leerUm = Date.now(); if (!this._leer) this._satz(name, a && a.weg ? "Home Assistant antwortet gerade nicht. Die Seite versucht es von selbst noch einmal." : "Kein Anlagenmodell: " + ((a && a.grund) || "unbekannt")); this._leerZeigen(); this._wartet = true; if (a && a.weg) this._baldNachholen(); return; }
    if (this._leer) { this._leer = false; this._leerZeigen(); }
    this._modellGilt(a);
    this._modellSig = modellSig(a);
    if (a.vorrat) this._baldNachholen();   // das Modell des vorigen Elements: gleich nach dem heutigen fragen
    const klasse = customElements.get(element);
    let el = null;
    try {
      el = document.createElement(element);
      if (!klasse || !(el instanceof klasse)) throw new Error("Element " + element + " nicht bereit");
      el.narrow = this._narrow;
      if (name === "bild") el.kopfZiel = true;   // KOPF_OBEN_V1: vor dem Modell
      if (name === "bild") el.kennzahlen = this._kennz || null;
      if (name === "bild") {   // ANORDNUNG_V1: vor dem Modell, sonst zeichnet das Bild erst im Raster
        el.anordnung = a.anordnung || null;
        if (a.anordnung_grund) el.anordnungGrund = a.anordnung_grund;
        el.kacheln = { kacheln: a.kacheln || [], namen: a.kachel_namen || {}, grund: a.kacheln_grund || "" };   // EIGENE_KACHEL_V1
      }
      if (name === "zeit" && LETZTES && typeof el.uebernehmen === "function") el.uebernehmen(LETZTES.zeit);
      el.anzeige = a.anzeige;
      if (name === "bild") el.wasser = this._ww || null;
      el.plan = this._plan;
      if (name === "bild" && this._stellt) el.stellt = this._stellt;   // STELLJOURNAL_V1: "Zuletzt gestellt" im Fenster
      el.hass = this._hassTeile();
    } catch (e) {
      this._satz(name, teilFehlt(e));
      this._wartet = true;   // FEHLER_GEHT_V1
      this._baldNachholen();
      return;
    }
    this._teile[name] = el;
    this._platz[name].satz.replaceWith(el);
    this._platz[name].box.classList.add("da");   // SEITE_KOMPAKT_V1: das Teil traegt seine Ueberschrift selbst
    if (name === "zeit") this._baenderSetzen();
    this._wasserSetzen();
    this._zeichnen();
  }

  _baldNachholen() {   // STAND_BLEIBT_V1: das Modell kam nicht an -- nach 5, 15, 45 s noch einmal, nicht erst mit dem Takt
    if (this._modellNochmal || !((this._modellMal || 0) < PLAN_NOCHMAL_MS.length)) return;
    this._modellNochmal = window.setTimeout(() => { this._modellNochmal = 0; if (this.isConnected && document.visibilityState === "visible") { if (this._wartet) this._nachholen(); else this._modellNachziehen(); } }, PLAN_NOCHMAL_MS[this._modellMal || 0]);
    this._modellMal = (this._modellMal || 0) + 1;
  }
  // Ein voruebergehender Fehler beim Anzeige-Modell (Eintrag laedt neu, Verbindung weg) heilt beim naechsten Takt (Zweitpruefer Nr. 4).
  _nachholen() {
    if (!this._wartet || !this._hass || !this._hass.callWS) return;
    this._wartet = false;
    const teile = this._cfg().teile || {};
    this._anzeigeHolen().then((a) => {
      const steht = !!(this._teile.bild || this._teile.zeit) && a && a.ok && this._anzeige && this._anzeige.ok;
      if (steht) a = Object.assign({}, this._anzeige, { anordnung: a.anordnung, anordnung_grund: a.anordnung_grund });   // FEHLER_GEHT_V1: neben einem stehenden Teil gilt dessen Modell, das neue bekommen danach beide zugleich
      if (teile["anlagenbild.js"] && customElements.get("energiesteuerung-anlagenbild")) this._teilEinsetzen("bild", "energiesteuerung-anlagenbild", a);
      if (teile["zeitstrahl.js"] && customElements.get("energiesteuerung-zeitstrahl")) this._teilEinsetzen("zeit", "energiesteuerung-zeitstrahl", a);
      this._baenderSetzen();   // FEHLER_GEHT_V1: auch die Baender ohne Zeitstrahl
      if (steht) this._modellNachziehen();
    });
  }

  // DASHBOARD_SCHEMA_V1: nach "Konfigurieren" (oder einem Sensor-Tausch) zeigt auch eine offene Seite das neue Schema -- im Takt des Plans und beim
  // Wiederkommen. Nur bei neuem Inhalt, nie mitten im Anordnen; ein Fehler laesst das alte Bild stehen.
  _modellNachziehen() {
    if (!this._geladen || this._modellSig === undefined || this._modellLaeuft || !this._hass || !this._hass.callWS) return;
    this._modellLaeuft = true;
    this._anzeigeHolen().then((a) => {
      if (a && a.weg && this._anzeige && this._anzeige.vorrat) this._baldNachholen();   // STAND_BLEIBT_V1: noch keine Leitung
      const sig = a && a.ok ? modellSig(a) : this._modellSig, bild = this._teile.bild;
      if (sig === this._modellSig || (bild && bild._bearbeiten)) return;
      this._modellSig = sig;
      this._modellGilt(a);
      for (const n of Object.keys(this._teile)) this._teilSetzen(n, "hass", this._hassTeile());   // NORM_SEITE_V1: vor dem Modell, sonst fragt es nach Entities, die hass noch nicht traegt
      this._teilSetzen("bild", "kacheln", { kacheln: a.kacheln || [], namen: a.kachel_namen || {}, grund: a.kacheln_grund || "" });   // EIGENE_KACHEL_V1
      for (const n of ["bild", "zeit"]) this._teilSetzen(n, "anzeige", a.anzeige);
      this._zeichnen();
    }).finally(() => { this._modellLaeuft = false; });
  }

  _planHolen() {
    this._modellMal = 0;
    this._nachholen();
    this._modellNachziehen();
    if (!this._hass || !this._hass.callWS) return;
    this._planFragen(0);
    if (this._stellt) this._stellt.laden();   // STELLJOURNAL_V1
    if (this._lernt) this._lernt.laden();   // LERNKARTE_V1
    if (this._kost) this._kost.laden();   // KOSTEN_V1
  }

  // PLAN_BLEIBT_V1: war nur die Leitung kurz weg oder die App nicht zu erreichen, bleibt der letzte Plan stehen -- mit dem Hinweis, dass kein neuer ankommt (Feld
  // stumm), und hoechstens PLAN_GILT_MS ab seinem Stand. Sagt die App selbst, dass sie keinen Plan hat, gilt das sofort.
  _planFragen(versuch) {
    window.clearTimeout(this._planNochmal);
    const nr = this._planNr = (this._planNr || 0) + 1;
    this._hass.callWS({ type: this._domain() + "/plan" })
      .then((p) => ({ p: p, weg: !!(p && p.ok !== true && AUSSETZER.test(String(p.grund || ""))) }), (e) => ({ p: { ok: false, grund: ((t) => (/^die /.test(t) ? "D" + t.slice(1) : "Plan nicht lesbar: " + t))(fehlerText(e)) }, weg: true }))
      .then((r) => {
        if (nr !== this._planNr) return;   // eine spaetere Frage laeuft schon
        let p = r.p;
        if (p && p.ok !== true && p.grund) p = Object.assign({}, p, { grund: r.weg ? String(p.grund).replace(AUSSETZER, "Die App antwortet gerade nicht").replace(/^(Die App antwortet gerade nicht).*/, "$1") : appWort(String(p.grund)) });
        if (r.weg) {
          const alt = this._plan, um = alt && alt.ok === true ? Date.parse(alt.um) : NaN;
          if (Date.now() - um < PLAN_GILT_MS) p = Object.assign({}, alt, { stumm: p.grund });
          if (versuch < PLAN_NOCHMAL_MS.length && this.isConnected) this._planNochmal = window.setTimeout(() => { if (this._hass && document.visibilityState === "visible") this._planFragen(versuch + 1); }, PLAN_NOCHMAL_MS[versuch]);
        }
        if (versuch && !r.weg) for (const t of [this._stellt, this._lernt, this._kost]) if (t) t.laden();   // STAND_BLEIBT_V1: die Verbindung ist wieder da, auch der Rest wird nachgeholt
        this._plan = p;
        for (const n of ["zeit", "bild", "baender"]) this._teilSetzen(n, "plan", p);
        if (this._url) { this._url.plan(p); if (!versuch) this._url.laden(); }   // URLAUB_ALLE_V1
        if (this._vb) { this._vb.plan(p); this._hp.plan(p); if (!versuch) this._vorhabenLaden(); }   // VORHABEN_V1
      });
  }

  _vorhabenLaden() {   // VORHABEN_V1
    return this._hass.callWS({ type: this._domain() + "/vorhaben" }).then((d) => {
      const ok = !!(d && d.ok);
      this._vb.daten(ok ? d.last : null, ok ? d.jetzt : null);
      this._hp.daten(ok ? d.holz : null, ok ? d.jetzt : null);
    }).catch(() => {});
  }

  _wasserSetzen() {
    const B = customElements.get("energiesteuerung-baender");
    if (!this._ww) return;
    if (B) B.wasser = this._ww;
    this._teilSetzen("bild", "wasser", this._ww);
    if (this._plan) for (const n of ["zeit", "bild", "baender"]) this._teilSetzen(n, "plan", n === "zeit" ? this._plan : Object.assign({}, this._plan));
  }

  _lernenFrage() {
    if (!this._hass || !this._hass.callWS) return Promise.resolve({ ok: false, grund: "keine Verbindung" });
    return this._hass.callWS({ type: this._domain() + "/lernen" }).catch((e) => ({ ok: false, grund: "Lernzustand nicht lesbar (" + fehlerText(e) + ")" }));
  }
  // NICHTS_DA_V1: noch keine Anlage -- statt des Dateinamens der eine Schritt, der weiterhilft; Verlauf, Plan und "kein Stand" haben dann nichts zu zeigen
  _appDa() { const st = this._eigene().find((x) => x.schluessel === "status"); return !!st && st.st.state !== "unavailable"; }
  _leerZeigen() {
    const p = this._platz && this._platz.bild, app = this._appDa(), da = app && this._leerDa;   // "noch nicht eingerichtet" nur, wenn die App das selbst gesagt hat
    if (this._leer && app && Date.now() - this._leerUm > 8000) { this._leerUm = Date.now(); this._nachholen(); }   // sie kam wieder oder ein anderer richtet gerade ein: nicht erst mit dem Takt des Plans
    const art = !this._leer ? "" : da ? "beginnen" : "wartet";
    if (art) this._seite.setAttribute("data-leer", art); else this._seite.removeAttribute("data-leer");
    if (!p || !p.satz || !p.satz.parentNode || (p.satz.getAttribute("data-leer") || "") === art) return;
    if (!art) { p.satz.removeAttribute("data-leer"); return; }   // ein anderer Grund: der Satz sagt ihn
    const admin = !!(this._hass && this._hass.user && this._hass.user.is_admin && this._hass.panels && this._hass.panels[EINRICHTEN_PFAD]);
    p.satz.setAttribute("data-leer", art);
    p.satz.replaceChildren(this._el("b", "", da ? "Dein Haus ist noch nicht eingerichtet" : "Die App antwortet gerade nicht"),
      this._el("p", "", !da ? "Sobald sie l\u00e4uft, geht es hier weiter. In Home Assistant unter Einstellungen, Apps nachsehen, ob sie gestartet ist."
        : admin ? "Die App sucht in Home Assistant nach allem, was sie kennt, und du best\u00e4tigst es Seite f\u00fcr Seite." : "Das kann nur jemand mit Verwalter-Rechten in Home Assistant."));
    if (da && admin) { const k = this._el("button", "los", "Einrichtung beginnen"); k.type = "button"; k.addEventListener("click", () => this._einrichten("")); p.satz.appendChild(k); }
  }

  _satz(name, text) {
    const p = this._platz && this._platz[name];
    if (p && p.satz && p.satz.parentNode) p.satz.textContent = text;   // nicht isConnected: HA setzt hass vor dem Einhaengen
  }

  _eigene() {
    const hass = this._hass;
    if (!hass || !hass.entities || !hass.states) return [];
    const domain = this._domain();
    const liste = [];
    for (const id of Object.keys(hass.entities)) {
      const e = hass.entities[id];
      if (!e || e.platform !== domain) continue;
      const st = hass.states[id];
      if (!st) continue;
      liste.push({ id: id, schluessel: e.translation_key || "", st: st });
    }
    return liste;
  }

  _name(st) {
    let n = (st.attributes && st.attributes.friendly_name) || st.entity_id;
    if (n.indexOf("Motor ") === 0) n = n.substring(6);
    return n;
  }

  _wert(st) {
    if (st.state === "unavailable") return WORT.unavailable;
    if (st.state === "unknown") return WORT.unknown;
    if (st.entity_id.indexOf("binary_sensor.") === 0) return st.state === "on" ? WORT.an : WORT.aus;
    const einheit = st.attributes && st.attributes.unit_of_measurement;
    let text = st.state;
    const zahl = Number(st.state);
    if (st.state !== "" && isFinite(zahl) && !Number.isInteger(zahl)) text = ("" + Math.round(zahl)).replace(".", ",");
    return einheit ? text + " " + einheit : text;
  }

  _zahl(k) {
    const st = k.st;
    if (k.schluessel === "heartbeat" && st.state !== "unavailable" && st.state !== "unknown") return alterText(sekundenSeit(st.state));
    return this._wert(st);
  }

  _setze(el, text) { if (el.textContent !== text) el.textContent = text; }

  _zeichnen() {
    if (!this._gebaut) return;
    const menue = this._narrow && !this.hasAttribute("data-karte");   // PANEL_V6: im Dashboard hat die Kopfleiste das Menue
    if (menue && !this._menue.isConnected) this._kopf.insertBefore(this._menue, this._kopf.firstChild);
    if (!menue && this._menue.isConnected) this._menue.remove();
    this._stelltNeu();
    this._neuZeichnen();
    if (this._leer) this._leerZeigen();   // NICHTS_DA_V1: die App kam oder ging
    const eigene = this._eigene();
    const status = eigene.find((x) => x.schluessel === "status");
    const herz = eigene.find((x) => x.schluessel === "heartbeat");
    let farbe = FARBE.unavailable;
    let datenStatus = "";
    if (!status) {
      this._setze(this._zWer, "");
      this._setze(this._zWort, "keine Daten");
      this._setze(this._zGrund, "Die Seite hat noch keine Verbindung zur App. Direkt nach einem Neustart dauert das bis zu zwei Minuten. Kommt nichts, starte die App neu: Einstellungen, Apps, DEWO Energiesteuerung.");
      this._zeile.title = "";
      this._setze(this._zAlter, "");
    } else if (status.st.state === "unavailable") {
      this._setze(this._zWer, "App");
      this._setze(this._zWort, "antwortet nicht");
      this._setze(this._zGrund, "Startet sie gerade neu, dauert das etwa zwei Minuten. Sonst: Einstellungen, Apps, DEWO Energiesteuerung, dort neu starten.");
      this._zeile.title = "";
      this._setze(this._zAlter, "");
      datenStatus = "unavailable";
    } else {
      const wort = status.st.state === "unknown" ? WORT.unknown : status.st.state;
      this._setze(this._zWer, "App");
      this._setze(this._zWort, wort === "OK" ? "l\u00e4uft" : wort === "WARNUNG" ? "Hinweis" : wort === "FEHLER" ? "St\u00f6rung" : wort);
      const grund = (status.st.attributes && status.st.attributes.grund) || "";
      const kl = (status.st.attributes || {}).klar;
      this._setze(this._zGrund, wort === "OK" ? "" : kl && kl.was ? kl.was + " " + kl.tun : appWort(grund));   // KOMPAKT_V1: der Grund steht nur, wenn etwas nicht OK ist
      if (this._zeile.title !== grund) this._zeile.title = grund;
      this._setze(this._zAlter, herz && herz.st.state !== "unavailable" && herz.st.state !== "unknown"
        ? "zuletzt gemeldet vor " + alterText(sekundenSeit(herz.st.state)) : "");
      farbe = FARBE[wort] || FARBE.unavailable;
      datenStatus = wort;
    }
    for (const sp of [this._zWer, this._zGrund, this._zAlter]) sp.style.display = sp.textContent ? "" : "none";
    if (this._zeile.style.borderLeftColor !== farbe) this._zeile.style.borderLeftColor = farbe;
    if (datenStatus) this._zeile.setAttribute("data-status", datenStatus); else this._zeile.removeAttribute("data-status");
    this._zeile.style.display = datenStatus === "OK" && (customElements.get("energiesteuerung-baender") || {}).zeigt && this._lage() ? "none" : "";   // BAENDER_V1: "Alles in Ordnung" steht mit Stand ueber den Baendern
    this._kopfZeichnen(datenStatus);   // KOPF_OBEN_V1
    this._schutzZeichnen(eigene);   // SCHUTZ_V1
    const los = this._steuer.style.display !== "none" && ((customElements.get("energiesteuerung-baender") || {}).fehler === true || this._schutz.style.display !== "none" || !/^(aus|zeigt)$/.test(this._steuer.getAttribute("data-zustand")) || /^(aktiv|tot)$/.test(this._wp.style.display === "none" ? "" : this._wp.getAttribute("data-zustand")));
    this._fSteuer.style.display = this._steuer.style.display;
    if (los && !this._fSteuerLos) this._fSteuer.open = true;   // einmal je Anlass: wer sie zuklappt, behaelt sie zu
    this._fSteuerLos = los;

    if (this._anzeige && this._anzeige.datei_um) {
      this._setze(this._stand, "Anlagenmodell vom " + uhrzeit(new Date(this._anzeige.datei_um * 1000).toISOString()) +
        " (Standort " + String((this._anzeige.anzeige || {}).standort_md5 || "?").substring(0, 8) + ")");
    }

    const kacheln = eigene.filter((x) => !nieEingetragen(x, this._anzeige && this._anzeige.ok ? this._anzeige.anzeige : null) && x.schluessel !== "status" && !istSchutz(x.schluessel) && OHNE_KACHEL.indexOf(x.schluessel) < 0 && x.id.indexOf("button.") !== 0).sort((a, b) => {
      const ia = REIHE.indexOf(a.schluessel), ib = REIHE.indexOf(b.schluessel);
      return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib);
    });
    const da = {};
    for (const k of kacheln) {
      da[k.id] = true;
      let z = this._kacheln[k.id];
      if (!z) {
        const kachel = this._el("div", "kachel");
        kachel.setAttribute("data-entity", k.id);
        z = { kachel, zahl: this._el("div", "zahl", ""), name: this._el("div", "wortname", ""), alter: this._el("div", "alter", "") };
        kachel.append(z.zahl, z.name, z.alter);
        kachel.addEventListener("click", () => {
          const ev = new Event("hass-more-info", { bubbles: true, composed: true });
          ev.detail = { entityId: k.id };
          this.dispatchEvent(ev);
        });
        this._kacheln[k.id] = z;
        this._raster.appendChild(kachel);
      }
      this._setze(z.zahl, this._zahl(k));
      this._setze(z.name, this._name(k.st));
      this._setze(z.alter, "seit " + uhrzeit(k.st.last_changed) + " (" + alterText(sekundenSeit(k.st.last_changed)) + ")");
    }
    for (const id of Object.keys(this._kacheln)) {
      if (!da[id]) { this._kacheln[id].kachel.remove(); delete this._kacheln[id]; }
    }
    kacheln.forEach((k, i) => {
      const el = this._kacheln[k.id].kachel;
      if (this._raster.children[i] !== el) this._raster.insertBefore(el, this._raster.children[i] || null);
    });
  }

  // ---- PROTOKOLL_KNOPF_V1 (PANEL_V12): fuer jeden angemeldeten Nutzer; nur das eine lesende Kommando protokoll_link
  _protokollBauen() {
    const p = this._el("section", "teil protokollteil");
    p.setAttribute("data-rolle", "protokoll");
    p.appendChild(this._el("h2", "", "Protokoll"));
    const z = this._el("div", "protokoll-zeile");
    this._pKnopf = this._el("button", "s-knopf", "Protokoll herunterladen (7 Tage)");
    this._pKnopf.setAttribute("data-rolle", "protokoll-7");
    this._pKnopf.addEventListener("click", () => this._protokollHolen("7"));
    this._pAlles = this._el("button", "s-knopf", "alles");
    this._pAlles.setAttribute("data-rolle", "protokoll-alles");
    this._pAlles.addEventListener("click", () => this._protokollHolen("alles"));
    this._pText = this._el("span", "s-text", "eine Datei mit dem Protokoll von App und Integration (ohne Zugangsdaten und genauen Standort, Benutzer als \u201eNutzer 1\u201c) \u2013 zum Weiterschicken");
    this._pText.setAttribute("data-rolle", "protokoll-text");
    z.append(this._pKnopf, this._pAlles, this._pText);
    p.appendChild(z);
    // PROTOKOLL_APP_V1: der Weg der Oberflaeche von Home Assistant selbst (Link mit download und _blank), aber als Knopf zum Antippen: nach dem Packen
    // ist der erste Fingertipp zu lange her, und die Apps fuer Android und iPhone koennen einen Download ohne frischen Tipp uebergehen
    this._pDatei = this._el("a", "s-knopf nz-los", "Datei speichern");
    this._pDatei.style.textDecoration = "none";
    this._pDatei.setAttribute("data-rolle", "protokoll-datei");
    this._pDatei.target = "_blank";
    this._pDatei.rel = "noopener";
    this._pDatei.download = "";
    this._pDatei.addEventListener("click", (e) => {
      if (this._pBlob || Date.now() - this._pSeit < 840000) return;   // der Blob liegt in der Seite und laeuft nicht ab
      e.preventDefault();
      this._pZeile.style.display = "none";
      this._pText.textContent = "Die Datei liegt nicht mehr bereit, bitte noch einmal herunterladen";
    });
    this._pLink = this._el("button", "s-knopf", "Link kopieren");   // der unterschriebene Link geht in jedem Browser, der Home Assistant erreicht
    this._pLink.setAttribute("data-rolle", "protokoll-link");
    this._pFeld = this._el("input", "protokoll-feld");
    this._pFeld.readOnly = true;
    this._pFeld.hidden = true;
    this._pLink.addEventListener("click", () => {
      if (Date.now() - this._pSeit > 840000) { this._pLink.textContent = "Link abgelaufen, bitte neu herunterladen"; return; }
      const f = document.createElement("textarea");   // navigator.clipboard gibt es ohne https nicht
      f.value = new URL(this._pPfad, location.href).href;
      f.style.position = "fixed";
      f.style.opacity = "0";
      this.shadowRoot.appendChild(f);
      f.focus();
      f.select();
      let ok = false;
      try { ok = document.execCommand("copy"); } catch (_e) { ok = false; }
      f.remove();
      if (ok) { this._pLink.textContent = "Link kopiert"; return; }
      this._pFeld.value = new URL(this._pPfad, location.href).href;   // Kopieren verboten: den Link zum Markieren zeigen
      this._pFeld.hidden = false;
    });
    this._pZeile = this._el("div", "protokoll-zeile");
    this._pZeile.style.display = "none";
    this._pZeile.append(this._pDatei, this._el("span", "s-text", "Kommt nichts an? Dann"), this._pLink, this._pFeld, this._el("span", "s-text", "und in Chrome oder Safari einf\u00fcgen (gilt 15 Minuten, ohne Anmeldung)."));
    p.appendChild(this._pZeile);
    return p;
  }

  _protokollHolen(tage) {
    if (!this._hass || !this._hass.callWS || this._pLaeuft) return;
    this._pLaeuft = true;
    // PROTOKOLL_FERTIG_V1: die Integration packt im Hintergrund, die Seite fragt nach und holt die Datei erst, wenn sie fertig daliegt
    const t0 = Date.now(), knoepfe = [this._pKnopf, this._pAlles];
    knoepfe.forEach((k) => { k.disabled = true; });
    this._pZeile.style.display = "none";
    const text = (r) => {
      const s = Math.round((Date.now() - t0) / 1000);
      if (r && r.schritt === "laden") {
        const mb = (x) => x.toFixed(1).replace(".", ",");
        this._pText.textContent = "fertig gepackt, die Datei kommt aufs Handy \u2026 " + mb(r.mb) + (r.von ? " von " + mb(r.von) : "") + " MB";
        return;
      }
      this._pText.textContent = (r && r.schritt === "packen" ? "wird gepackt \u2026 " : r && r.schritt === "wartet" ? "ein anderes Protokoll ist noch in Arbeit, danach kommt dieses \u2026 " : "die App stellt das Protokoll zusammen, das kann ein paar Minuten dauern \u2026 ") + (s >= 60 ? Math.floor(s / 60) + " min " : "") + (s % 60) + " s";
    };
    let stand = null, fehl = 0;
    text(stand);
    const uhr = window.setInterval(() => text(stand), 1000);
    // PROTOKOLL_FLINK_V1: nach Bildschirm aus oder WLAN-Wechsel kommt auf eine Frage manchmal nie eine Antwort -- dann nach 20 s neu fragen, sonst laeuft die Uhr ewig
    const frist = (p) => { let u = 0; return Promise.race([p, new Promise((_ok, nein) => { u = window.setTimeout(() => nein({ code: "timeout", message: "Home Assistant antwortet nicht" }), 20000); })]).finally(() => window.clearTimeout(u)); };
    const fragen = (neu) => frist(this._hass.callWS({ type: this._domain() + "/protokoll_link", tage: tage, warten: true, neu: neu })).then((r) => {
      fehl = 0;
      if (!r.laeuft) return r;
      stand = r;
      return new Promise((ok) => window.setTimeout(ok, 1500)).then(() => fragen(false));
    }, (e) => {   // kurz getrennt (Handy gesperrt, WLAN gewechselt): der Auftrag laeuft in Home Assistant weiter
      if ((e && e.code && e.code !== 3 && e.code !== "timeout") || Date.now() - t0 > 900000 || (fehl += 1) > 20) throw e;
      return new Promise((ok) => window.setTimeout(ok, 3000)).then(() => fragen(neu));   // kam die erste Frage nicht an, gilt der Klick noch
    });
    fragen(true).then((r) => {
      if (!inAndroidApp()) return r;
      // PROTOKOLL_BLOB_V1: die Android-App gibt eine Adresse an den Download-Dienst von Android, und der holt sie selbst noch einmal ("Unbekannter Fehler",
      // Echtfall 25.12.). Deshalb laedt die Seite die Datei selbst und bietet sie als Blob an; geht das nicht, bleibt der Link
      // Echtfall 26.12.: gepackt nach knapp 2 min, dann liefen 16 MB ueber eine langsame Leitung, und die Seite sagte weiter "stellt zusammen"
      stand = { schritt: "laden", mb: 0, von: 0 };
      text(stand);
      const fertigUm = Date.now(), ab = new AbortController();
      let ruhe = 0, wache = 0;   // Sekunden ohne Byte, gezaehlt: bei dunklem Bildschirm steht auch die Zaehlung
      const holen = fetch(r.pfad, { signal: ab.signal }).then((x) => {
        if (!x.ok) throw new Error("HTTP " + x.status);
        ruhe = 0;
        if (!x.body || !x.body.getReader) return x.blob();
        const leser = x.body.getReader(), teile = [];
        const von = x.headers.get("Content-Encoding") ? 0 : Number(x.headers.get("Content-Length")) || 0;   // packt ein Proxy, passt die Laenge nicht
        let n = 0;
        const weiter = () => leser.read().then((t) => {
          if (t.done) {
            if (von && n !== von) throw new Error("unvollstaendig");
            return new Blob(teile).slice(0, n, "application/gzip");   // die Art gibt der App die Endung .gz
          }
          teile.push(t.value);
          n += t.value.length;
          ruhe = 0;
          stand = { schritt: "laden", mb: n / 1e6, von: von / 1e6 };
          return weiter();
        });
        return weiter();
      }).then((b) => Object.assign({ blob: b }, r));
      const still = new Promise((_ok, nein) => {   // 45 s lang kein Byte: dann bleibt der Link
        wache = window.setInterval(() => { if ((ruhe += 1) > 45) nein(new Error("still")); }, 1000);
      });
      return Promise.race([holen, still]).catch(() => { ab.abort(); return r; }).then((e) => Object.assign({ um: fertigUm }, e)).finally(() => window.clearInterval(wache));
    }).then((r) => {
      const um = uhrzeit(new Date().toISOString());
      this._pSeit = r.um || Date.now();   // der Link gilt ab dem Packen, nicht ab dem Ende der Uebertragung
      this._pPfad = r.pfad;
      this._pDatei.href = r.pfad;
      this._pDatei.target = "_blank";
      if (this._pBlob) URL.revokeObjectURL(this._pBlob);   // erst beim naechsten Mal: die App liest den Blob nach dem Tippen
      this._pBlob = null;
      if (r.blob) {
        this._pBlob = URL.createObjectURL(r.blob);
        this._pDatei.href = this._pBlob;
        this._pDatei.removeAttribute("target");
        this._pDatei.download = "dewo_protokoll_" + new Date().toISOString().slice(0, 10) + ".tgz";
      }
      this._pLink.textContent = "Link kopieren";
      this._pFeld.hidden = true;
      this._pZeile.style.display = "";
      if (inApp()) {
        this._pText.textContent = "Fertig gepackt " + um + " \u2013 jetzt auf \u201eDatei speichern\u201c tippen" + (inAndroidApp() && !r.blob ? ". Die \u00dcbertragung aufs Handy brach ab: klappt es nicht, den Link in Chrome \u00f6ffnen" : "") + (r.blob ? ". Sie liegt danach unter \u201eDownloads\u201c, oft mit einem langen Zahlennamen: die neueste nehmen" : "");
        return;
      }
      const a = document.createElement("a");
      a.href = r.pfad;
      a.download = "";
      a.rel = "noopener";
      a.style.display = "none";
      this.shadowRoot.appendChild(a);
      a.click();
      a.remove();
      this._pText.textContent = "Fertig gepackt " + um + " \u2013 der Download startet jetzt, die Datei endet auf .tgz";
    }).catch((e) => {
      this._pText.textContent = "Protokoll nicht geholt: " + fehlerText(e);
    }).finally(() => { window.clearInterval(uhr); knoepfe.forEach((k) => { k.disabled = false; }); this._pLaeuft = false; });
  }

  // ---- SCHUTZ_V1 (PANEL_V8), Anordnung PANEL_V9 (e3212c, Nutzer 01.12. 13:22/13:23: "nein bitte ganz unten iwo hin -- nicht in die kopfzeile"):
  // im Kopf steht in KEINER Lage etwas vom Schutz. Alles steht unten im Block "Steuerung" im Abschnitt Motor (nach den Kacheln): die Zeile fuer den
  // Sonderfall (angehalten rot mit Admin "wieder an", Motor schweigt rot, ein Akku nicht nach Plan oder nach einem Update unbekannt orange, ein
  // gescheiterter Befehl orange; im Normalfall unsichtbar), darunter der Knopf und je Akku "nach Plan" (Admin antippbar).
  _schutzBauen(kopf) {
    const z = this._el("div", "schutz");
    z.setAttribute("data-rolle", "schutz");
    this._sText = this._el("span", "s-text", "");
    this._sText.setAttribute("data-rolle", "schutz-text");
    this._sWege = this._el("span", "s-wege", "");
    this._sAuf = this._el("button", "s-knopf", "Akku-Steuerung wieder an");
    this._sAuf.setAttribute("data-rolle", "not-aus-aufheben");
    this._sAuf.addEventListener("click", () => this._schutzSenden({ type: this._domain() + "/not_aus_aufheben" }, this._steuerung() + " nicht wieder angeschaltet"));
    this._sFehler = this._el("span", "s-fehler", "");
    this._sFehler.setAttribute("data-rolle", "schutz-fehler");
    z.append(this._sText, this._sWege, this._sAuf, this._sFehler);
    z.style.display = "none";
    z.setAttribute("data-zustand", "normal");
    this._schutz = z;
    const b = this._el("div", "steuerung");   // der Block unten im Abschnitt Motor (in _bauen vor die Kacheln gesetzt)
    b.setAttribute("data-rolle", "steuerung");
    b.style.display = "none";
    b.appendChild(z);   // die Sonderfall-Zeile steht im Block, nie im Kopf
    this._sKnopf = this._el("button", "s-knopf", "Nur zeigen, nichts schalten");
    this._sKnopf.setAttribute("data-rolle", "not-aus");
    this._sKnopf.addEventListener("click", () => this._dialogNurZeigen());
    this._bText = this._el("span", "s-text", "");
    this._bText.setAttribute("data-rolle", "steuerung-text");
    this._bWege = this._el("span", "s-wege", "");
    this._bAlle = this._el("button", "s-knopf", "Automatiken ansehen und schalten");   // AUTOMATIKEN_V1: alle Schalter stehen an einer Stelle in der Einrichtung
    this._bAlle.setAttribute("data-rolle", "alle-automatiken");
    this._bAlle.style.display = "none";
    this._bAlle.addEventListener("click", () => this._einrichten("?teil=automatiken"));
    b.append(this._bWege, this._bAlle, this._sKnopf, this._bText);
    // Die Waermepumpe allein haelt hier niemand mehr an (NUR_ZEIGEN_V1); eine von frueher noch angehaltene steht hier, bis ein Admin sie wieder nach Plan stellt
    const w = this._el("div", "wp-steuerung");
    w.setAttribute("data-rolle", "wp-steuerung");
    w.setAttribute("data-zustand", "aus");
    this._wText = this._el("span", "s-text", "");
    this._wText.setAttribute("data-rolle", "wp-text");
    this._wAuf = this._el("button", "s-knopf", "W\u00e4rmepumpe wieder nach Plan");
    this._wAuf.setAttribute("data-rolle", "wp-wieder");
    this._wAuf.addEventListener("click", () => this._schutzSenden({ type: this._domain() + "/not_aus_aufheben", bereich: "wp" }, "W\u00e4rmepumpe nicht wieder nach Plan"));
    w.append(this._wText, this._wAuf);
    w.style.display = "none";
    b.appendChild(w);
    this._wp = w;
    this._steuer = b;
    this._dlg = this._el("div", "dialog-grund");
    this._dlg.setAttribute("data-rolle", "schutz-dialog");
    this._dlg.style.display = "none";
    this._dlg.addEventListener("click", (ev) => { if (ev.target === this._dlg) this._dialogZu(); });
  }

  _wege(eigene) {
    return eigene.filter((x) => x.schluessel.indexOf("nach_plan_") === 0).map((x) => {
      const n = x.schluessel.substring(10);
      const fn = (x.st.attributes && x.st.attributes.friendly_name) || n;
      // NACH_PLAN_ECHT_V1: der Sensor ist auch aus, wo die App nichts stellt -- hier zaehlt der Umschalter (scharf), dass sie nichts stellt, sagt das Wort
      const at = x.st.attributes || {}, st = x.st.state === "off" && at.scharf === true ? Object.assign({}, x.st, { state: "on" }) : x.st;
      // Nachbesserung: sperre_wirkt false = Not-Aus/Abschalten erreicht diesen Akku nicht (Freigabe fehlt) -- nie still "im Normalzustand"
      return { id: x.id, st: st, name: n, stellt: at.stellt !== false, wort: WEG_WORT[n] || fn.replace(/ nach Plan$/, ""), wirkt: !(x.st.attributes && x.st.attributes.sperre_wirkt === false) };
    }).filter((w) => !SCHUTZ_PLATZ[w.name] || this._hatPlatz(SCHUTZ_PLATZ[w.name])).sort((a, b) => {   // DASHBOARD_SCHEMA_V1: kein "Hausakku: nicht verfuegbar" ohne Hausakku
      const ia = SCHUTZ_FOLGE.indexOf(a.name), ib = SCHUTZ_FOLGE.indexOf(b.name);
      return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib) || (a.name < b.name ? -1 : 1);
    });
  }

  _wegText(w, notAus) {
    const s = w.st.state, a = w.st.attributes || {};
    if (notAus && !w.wirkt) return w.wort + ": Anhalten wirkt hier nicht (Freigabe fehlt)";
    if (s === "on" && w.wirkt && !w.stellt && a.scharf === true && a.seit) {   // EINGESCHALTET_V1 (25.12.2026): der Schalter ist an, der Treiber hat ihn noch nicht uebernommen
      if (Date.now() - new Date(a.seit) < UEBERNIMMT_MS) return w.wort + ": eingeschaltet, \u00fcbernimmt in wenigen Minuten";
      return w.wort + ": eingeschaltet, schaltet aber nicht" + (a.grund ? ". " + a.grund : "");
    }
    if (s === "on") return w.wort + (w.wirkt && w.stellt ? ": nach Plan" : ": steuert die App hier nicht");   // ohne Treiber-Marker stellt hier niemand
    if (s === "off" && !w.wirkt) return w.wort + ": Abschalten wirkt hier nicht (Freigabe fehlt)";
    if (s === "off" && String((w.st.attributes && w.st.attributes.grund) || "").indexOf("Selbsttest:") === 0)   // SELBSTTEST_GERAETE_V1 (e3212c, B5)
      return w.wort + ": Grundzustand nach einem Update, bis ein Test besteht";
    if (s === "off") return w.wort + ": Grundzustand seit " + uhrzeit((w.st.attributes && w.st.attributes.seit) || w.st.last_changed);
    return w.wort + ": " + (s === "unavailable" ? WORT.unavailable : WORT.unknown);
  }

  // die kurze Zeile im Kopf fuer einen Akku im Sonderfall
  _kopfText(w) {
    const a = w.st.attributes || {};
    if (w.st.state === "off" && String(a.grund || "").indexOf("Selbsttest:") === 0) return w.wort + " im Grundzustand nach einem Update, bis ein Test besteht";
    if (w.st.state === "off" && !w.wirkt) return w.wort + ": Abschalten wirkt hier nicht (Freigabe fehlt)";
    if (w.st.state === "off") return w.wort + " im Grundzustand seit " + uhrzeit(a.seit || w.st.last_changed);
    return w.wort + ": nach einem Update unbekannt";
  }

  _worte(box, liste, knopf, notAus, schl) {
    const sig = liste.length ? schl + (knopf ? "|a|" : "|n|") + liste.map((w) => w.id).join(",") : "";
    if (box._sig !== sig) {
      box._sig = sig;
      const neu = [];
      for (const w of liste) {
        const el = this._el(knopf ? "button" : "span", "s-wort", "");
        el.setAttribute("data-rolle", "nach-plan");
        el.setAttribute("data-stellweg", w.name);
        if (knopf) el.addEventListener("click", () => this._dialogNachPlan());
        neu.push(el);
      }
      box.replaceChildren(...neu);
    }
    liste.forEach((w, i) => {
      const el = box.children[i];
      if (!el) return;
      this._setze(el, this._wegText(w, notAus));
      const an = (notAus || w.st.state === "off") && !w.wirkt ? "nicht" : (w.st.state === "on" ? "an" : (w.st.state === "off" ? "aus" : "?"));
      if (el.getAttribute("data-an") !== an) el.setAttribute("data-an", an);
    });
    box.style.display = liste.length ? "" : "none";
  }

  // DASHBOARD_SCHEMA_V1: hat das Haus ein Ding an einem dieser Plaetze? Ohne lesbares Modell ja (lieber ein Knopf zu viel als keiner)
  _hatPlatz(...plaetze) {
    const m = this._anzeige && this._anzeige.anzeige, d = m && Array.isArray(m.dinge) ? m.dinge : [];
    return !d.some((x) => x && x.platz) || d.some((x) => x && plaetze.indexOf(x.platz) >= 0);
  }

  // so heisst der Befehl: "Akku-Steuerung" nur, wenn er allein Akkus anhaelt; sobald Heizkurve, Wallbox oder Geraete dazugehoeren, "Steuerung" (E235, P8-C1)
  _steuerung() {
    const h = this._haeltAn(this._eigene());
    return this._hatPlatz("hausakku", "zusatzakku") && !(h && h.some((x) => !NUR_AKKU.test(x))) ? "Akku-Steuerung" : "Steuerung";
  }
  // HAELT_AN_V1: was der Befehl in diesem Haus wirklich anhaelt, in Worten; null = die App sagt es (noch) nicht
  _haeltAn(eigene) {
    const na = eigene.find((x) => x.schluessel === "not_aus"), h = na && na.st.attributes ? na.st.attributes.haelt_an : null;
    return Array.isArray(h) ? h.filter((x, i) => typeof x === "string" && x && h.indexOf(x) === i) : null;
  }

  _schutzZeichnen(eigene) {
    if (!this._schutz) return;
    const na = eigene.find((x) => x.schluessel === "not_aus");
    const wege = this._wege(eigene), h = this._haeltAn(eigene), st = this._steuerung(), akkuDa = this._hatPlatz("hausakku", "zusatzakku");
    if (!na && !wege.length) { this._schutz.style.display = "none"; this._steuer.style.display = "none"; this._nzZeichnen(null, false, false); return; }
    const admin = !!(this._hass && this._hass.user && this._hass.user.is_admin);
    const sw = eigene.find((x) => x.schluessel === "schweigt");   // SCHUTZ_AUSSEN_V1 (e3212c): der Motor schweigt >= 18 min -- rote Zeile mit dem Text der Integration
    const schweigt = !!(sw && sw.st.state === "on");
    const tot = schweigt || !na || na.st.state === "unavailable" || na.st.state === "unknown";
    const nz = !tot && na.st.state === "on" && (na.st.attributes || {}).nur_zeigen === true;   // NUR_ZEIGEN_V1
    this._nzZeichnen(na, nz, admin);
    const aktiv = !tot && na.st.state === "on" && !nz;   // angehalten wie bis Paket 48: gibt es noch, bis ein Admin wieder anschaltet
    const zustand = nz ? "zeigt" : schweigt ? "schweigt" : (tot ? "tot" : (aktiv ? "aktiv" : "aus"));
    const f = this._schutzFehler && Date.now() - this._schutzFehlerUm < SCHUTZ_FEHLER_MS ? this._schutzFehler : "";
    const ab = zustand === "aus" ? wege.filter((w) => w.st.state === "off" || (w.st.attributes && w.st.attributes.selbsttest_status === "UNBEKANNT")) : [];
    const stl = sw && sw.st.attributes && Array.isArray(sw.st.attributes.steller_stand) ? sw.st.attributes.steller_stand : [];   // STELLER_STAND_V1
    const stAb = schweigt || tot ? [] : stl.map((s) => stellerAbweichung(s, aktiv || nz, wege.filter((w) => w.st.state === "off").map((w) => w.name))).filter((x) => x);
    const kopf = schweigt ? "schweigt" : (aktiv ? "aktiv" : (ab.length || stAb.length ? "abweichung" : (f ? "fehler" : "")));   // "" = Normalfall: oben nichts
    if (this._schutz.getAttribute("data-zustand") !== (kopf || "normal")) this._schutz.setAttribute("data-zustand", kopf || "normal");
    this._schutz.style.display = kopf ? "" : "none";
    this._sAuf.style.display = aktiv && admin ? "" : "none";
    this._sKnopf.disabled = !!this._schutzLaeuft;
    this._sAuf.disabled = !!this._schutzLaeuft;
    if (schweigt) {
      this._setze(this._sText, appWort((sw.st.attributes && sw.st.attributes.text) || "") || ("Die App antwortet nicht seit " + uhrzeit((sw.st.attributes && sw.st.attributes.seit) || sw.st.last_changed)));
    } else if (aktiv) {
      const a = na.st.attributes || {};
      const ohne = [];
      const wpH = eigene.find((x) => x.schluessel === "wp_angehalten");   // WP_ANHALTEN_V1: ist die Waermepumpe selbst angehalten, folgt sie nicht dem Plan
      for (const n of (Array.isArray(a.nicht_im_not_aus) ? a.nicht_im_not_aus : ["sg_ready", "heizkurve"])) {
        if (n === "sg_ready" && wpH && wpH.st.state === "on") continue;
        const w = OHNE_NOT_AUS[n] || n;
        if (ohne.indexOf(w) < 0) ohne.push(w);
      }
      let namen = wege.length ? wege.filter((w) => w.wirkt).map((w) => w.wort) : ["die Akkus"];   // nur die Akkus, an denen er wirkt
      if (h) { namen = h; ohne.length = 0; if (this._hatPlatz("waermepumpe") && !(wpH && wpH.st.state === "on")) ohne.push(OHNE_NOT_AUS.sg_ready); }   // HAELT_AN_V1
      this._setze(this._sText, st + " angehalten seit " + uhrzeit(a.seit || na.st.last_changed) + (a.von ? " (von " + a.von + ")" : "") + " \u2013 " +
        (namen.length ? aufzaehlung(namen) + " im Grundzustand" : (akkuDa ? "an keinem Akku wirksam" : "an keinem Ger\u00e4t wirksam")) +
        (ohne.length ? "; " + aufzaehlung(ohne) + (ohne.length > 1 ? " folgen" : " folgt") + " weiter dem Plan" : "") +
        (stAb.length ? "; " + stAb.join("; ") : ""));   // STELLER_STAND_V1: ein Steller-Motor, der nicht mit angehalten ist
    } else if (ab.length || stAb.length) {
      this._setze(this._sText, ab.map((w) => this._kopfText(w)).concat(stAb).join("; "));
    } else {
      this._setze(this._sText, "");
    }
    if (/Grundzustand/.test(this._sText.textContent)) this._setze(this._sText, this._sText.textContent + ". " + GRUNDZUSTAND_HEISST);
    this._sText.style.display = this._sText.textContent ? "" : "none";
    this._worte(this._sWege, aktiv ? wege.filter((w) => !w.wirkt) : [], false, true, "kopf");   // angehalten: oben die Akkus, an denen es NICHT wirkt
    this._setze(this._sFehler, f);
    this._sFehler.style.display = f ? "" : "none";
    // Block "Steuerung" unten im Abschnitt Motor
    this._steuer.style.display = "";
    if (this._steuer.getAttribute("data-zustand") !== zustand) this._steuer.setAttribute("data-zustand", zustand);
    this._setze(this._sAuf, st + " wieder an");
    this._sKnopf.style.display = zustand === "aus" ? "" : "none";
    this._setze(this._fSteuer.querySelector(".k-unter"), zustand === "aus" ? "Die App schaltet nach Plan" : "");
    const bt = tot ? "Umschalten gerade nicht m\u00f6glich: " + (na && na.st.state === "unknown" && !schweigt ? "die App startet gerade" : "die App antwortet nicht") +
      (na ? " (seit " + uhrzeit(na.st.last_changed) + ")" : "") : (aktiv ? st + " angehalten" : "");
    this._setze(this._bText, bt);
    this._bText.style.display = bt ? "" : "none";
    const seite = admin && !!((this._hass.panels || {})[EINRICHTEN_PFAD]);
    this._bAlle.style.display = seite && !tot ? "" : "none";
    this._worte(this._bWege, zustand === "aus" ? wege : [], admin && !seite && zustand === "aus", false, "block");   // ohne die Seite (alte Integration) schaltet man wie bisher am Wort
    const wpAlt = this._wpZeichnen(eigene, admin, schweigt);   // WP_ANHALTEN_V1
    if (nz && !wpAlt) this._steuer.style.display = "none";   // NUR_ZEIGEN_V1: alles steht oben im Hinweis, der Block waere leer
    if (this._dlgArt === "nach-plan") this._dialogNachPlanFuellen();
  }

  // WP_ANHALTEN_V1: nur noch, solange die Waermepumpe von frueher angehalten ist -- seit wann, von wem und (Admin) "wieder nach Plan"
  _wpZeichnen(eigene, admin, schweigt) {
    if (!this._wp) return false;
    const wp = eigene.find((x) => x.schluessel === "wp_angehalten");
    const an = !!wp && !schweigt && wp.st.state === "on", z = an ? "aktiv" : "aus";
    this._wp.style.display = an ? "" : "none";
    if (this._wp.getAttribute("data-zustand") !== z) this._wp.setAttribute("data-zustand", z);
    if (!an) return false;
    const a = wp.st.attributes || {}, nein = a.kann === false;   // WP_STEHT_V1: hier kann die App sie nicht anhalten
    this._wAuf.style.display = admin ? "" : "none";
    this._wAuf.disabled = !!this._schutzLaeuft;
    let t = "";
    if (nein) t = "W\u00e4rmepumpe angehalten, sie regelt sich aber selbst. " + String(a.warum || "");
    else if (a.steht === false) t = a.wartet ? "W\u00e4rmepumpe wird angehalten: Sie heizt noch bis zum Ende ihrer Mindestlaufzeit" : a.warum ? "W\u00e4rmepumpe nicht angehalten. " + String(a.warum) : "W\u00e4rmepumpe steht noch nicht still. Bleibt es l\u00e4nger als zehn Minuten so, bitte am Ger\u00e4t nachsehen";
    else if (a.kaputt === true) t = "W\u00e4rmepumpe angehalten (Sperre unlesbar) \u2013 sie startet nicht, bis ein Admin sie wieder nach Plan schaltet";
    else t = (a.steht === true && a.wie === "tiefer" ? "W\u00e4rmepumpe abgesenkt seit " : "W\u00e4rmepumpe angehalten seit ") + uhrzeit(a.seit || wp.st.last_changed) + (a.von ? " (von " + a.von + ")" : "") +
      (a.steht === true ? (a.wie === "tiefer" ? " \u2013 so weit, wie es eingerichtet ist, bis ein Admin sie wieder nach Plan schaltet" : " \u2013 sie heizt nicht, bis ein Admin sie wieder nach Plan schaltet") :
        " \u2013 sie startet nicht aus dem Plan; Akkus und Heizkurve folgen weiter dem Plan");
    this._setze(this._wText, t);
    return true;
  }

  _schutzFehlerSetzen(text) {
    this._schutzFehler = text;
    this._schutzFehlerUm = Date.now();
  }

  // die drei schreibenden Kommandos der Integration; ein Nein ({ok: false, grund}) oder ein Fehler steht in der Zeile
  _schutzSenden(msg, vorsatz) {
    if (!this._hass || !this._hass.callWS || this._schutzLaeuft) return Promise.resolve(null);
    this._schutzLaeuft = true;
    this._schutzFehlerSetzen("");
    this._zeichnen();
    return this._hass.callWS(msg).then((r) => {
      if (r && r.ok === false) this._schutzFehlerSetzen(vorsatz + ": " + appWort(r.grund || "abgelehnt"));
      return r;
    }, (e) => {
      this._schutzFehlerSetzen(vorsatz + ": " + appWort(fehlerText(e)));
      return null;
    }).then((r) => {
      this._schutzLaeuft = false;
      this._zeichnen();
      return r;
    });
  }

  _dialogOeffnen(art) {
    this._dlgArt = art;
    const box = this._el("div", "dialog");
    box.setAttribute("data-art", art);
    this._dlg.replaceChildren(box);
    if (!this._dlg.isConnected && this._seite) this._seite.appendChild(this._dlg);
    this._dlg.style.display = "";
    return box;
  }

  _dialogZu() {
    this._dlgArt = null;
    this._dlg.style.display = "none";
    this._dlg.replaceChildren();
  }

  // ---- NUR_ZEIGEN_V1 (24.12.2026): ein Schalter fuer das ganze Haus samt Waermepumpe. An darf ihn jeder machen, wieder stellen laesst nur ein Admin.
  _nzBauen() {
    const z = this._el("div", "nurzeigen");
    z.setAttribute("data-rolle", "nur-zeigen");
    z.style.display = "none";
    const t = this._el("div", "nz-text");
    this._nzUnter = this._el("div", "nz-unter", "");
    this._nzBleibt = this._el("div", "nz-unter", "");
    t.append(this._el("b", "", "Nur Anzeige: Die App schaltet nichts"), this._nzUnter, this._nzBleibt);
    this._nzKnopf = this._el("button", "s-knopf nz-los", "Ab jetzt stellen");
    this._nzKnopf.setAttribute("data-rolle", "ab-jetzt-stellen");
    this._nzKnopf.addEventListener("click", () => this._dialogStellen());
    z.append(t, this._nzKnopf);
    this._nz = z;
    return z;
  }
  _nzZeichnen(na, an, admin) {
    if (!this._nz) return;
    this._nz.style.display = an ? "" : "none";
    if (!an) return;
    const a = na.st.attributes || {}, b = Array.isArray(a.bleibt) ? a.bleibt : [];
    this._setze(this._nzUnter, "Sie rechnet weiter und zeigt, was sie tun w\u00fcrde. Seit " + uhrzeit(a.seit || na.st.last_changed) + (a.von ? " (" + a.von + ")" : "") + "." + (admin ? "" : " Wieder stellen lassen kann es nur ein Admin."));
    this._setze(this._nzBleibt, b.length ? "Ohne die App l\u00e4uft weiter: " + aufzaehlung(b) + "." : "");
    this._nzKnopf.style.display = admin ? "" : "none";
    this._nzKnopf.disabled = !!this._schutzLaeuft;
  }
  _dialogFrage(art, titel, texte, ja, tun) {
    const box = this._dialogOeffnen(art);
    box.appendChild(this._el("div", "d-titel", titel));
    for (const t of texte) if (t) box.appendChild(this._el("div", "d-text", t));
    const leiste = this._el("div", "d-leiste"), n = this._el("button", "s-knopf", "Abbrechen"), j = this._el("button", "s-knopf", ja);
    n.setAttribute("data-rolle", "abbrechen");
    n.addEventListener("click", () => this._dialogZu());
    j.setAttribute("data-rolle", "bestaetigen");
    j.addEventListener("click", () => { this._dialogZu(); tun(); });
    leiste.append(n, j);
    box.appendChild(leiste);
  }
  // was die App in diesem Haus schaltet, sobald sie stellen darf, in Worten, die Waermepumpe eingeschlossen; null = sie sagt es (noch) nicht
  _schaltet() {
    const na = this._eigene().find((x) => x.schluessel === "not_aus"), h = na && na.st.attributes ? na.st.attributes.schaltet : null;
    return Array.isArray(h) ? h.filter((x, i) => typeof x === "string" && x && h.indexOf(x) === i) : null;
  }
  _dialogNurZeigen() {
    const h = this._schaltet();
    this._dialogFrage("nur-zeigen", "Nur zeigen, nichts schalten", [
      (h && h.length ? aufzaehlung(h) + (h.length > 1 ? " laufen" : " l\u00e4uft") : "Alle Ger\u00e4te laufen") + " dann wie ohne die App. Der Plan rechnet weiter, und du siehst, was sie tun w\u00fcrde.",
      this._hatPlatz("waermepumpe") ? "L\u00e4uft die W\u00e4rmepumpe gerade, endet der Lauf nach ihrer Mindestlaufzeit." : ""],
      "Nur zeigen", () => this._schutzSenden({ type: this._domain() + "/not_aus", bereich: "nur_zeigen" }, "Die App schaltet weiter"));
  }
  _dialogStellen() {
    const h = this._schaltet();
    this._dialogFrage("stellen", "Ab jetzt stellen", [h && !h.length ? "Noch ist kein Ger\u00e4t eingeschaltet. Pr\u00fcfe danach unter \u201eEinrichtung\u201c jedes einmal mit dem Schalt-Test und schalte es ein, dann steuert es die App."
      : "Die App schaltet dann " + (h ? aufzaehlung(h) : "alle eingeschalteten Ger\u00e4te") + " wieder nach Plan."],
      "Ab jetzt stellen", () => this._schutzSenden({ type: this._domain() + "/not_aus_aufheben", bereich: "nur_zeigen" }, "Die App zeigt weiter nur an"));
  }

  _dialogNachPlan(nur) {
    const box = this._dialogOeffnen("nach-plan");
    this._dlgNur = Array.isArray(nur) ? nur : null;   // BAENDER_V1: nur die Stellwege des angetippten Geraets
    box.appendChild(this._el("div", "d-titel", "Automatik"));
    box.appendChild(this._el("div", "d-text", "Aus hei\u00dft: Der Plan wird nur angezeigt, geschaltet wird nicht. " + GRUNDZUSTAND_HEISST));
    this._dlgListe = this._el("div", "d-liste");
    box.appendChild(this._dlgListe);
    this._dlgFehler = this._el("div", "s-fehler", "");
    this._dlgFehler.setAttribute("data-rolle", "dialog-fehler");
    box.appendChild(this._dlgFehler);
    const leiste = this._el("div", "d-leiste");
    const zu = this._el("button", "s-knopf", "Schlie\u00dfen");
    zu.setAttribute("data-rolle", "schliessen");
    zu.addEventListener("click", () => this._dialogZu());
    leiste.append(zu);
    box.appendChild(leiste);
    this._dlgSig = null;
    this._dialogNachPlanFuellen();
  }

  _dialogNachPlanFuellen() {
    if (!this._dlgListe) return;
    const wege = this._wege(this._eigene()).filter((w) => !this._dlgNur || this._dlgNur.indexOf(w.name) >= 0);
    const sig = wege.map((w) => w.id + "=" + w.st.state + "|" + w.stellt + "|" + ((w.st.attributes || {}).an_moeglich) + "|" + ((w.st.attributes || {}).an_grund || "")).join(",") +
      "#" + (this._schutzLaeuft ? 1 : 0);
    if (sig === this._dlgSig) {
      this._setze(this._dlgFehler, this._schutzFehler || "");
      return;
    }
    this._dlgSig = sig;
    const zeilen = [];
    for (const w of wege) {
      const a = w.st.attributes || {};
      const z = this._el("div", "d-zeile");
      z.setAttribute("data-stellweg", w.name);
      z.appendChild(this._el("span", "d-wort", this._wegText(w)));
      const an = w.st.state === "on";
      const k = this._el("button", "s-knopf", an ? "nach Plan aus" : "nach Plan an");
      k.setAttribute("data-rolle", an ? "nach-plan-aus" : "nach-plan-an");
      k.disabled = !!this._schutzLaeuft || w.st.state === "unavailable" || w.st.state === "unknown";
      k.addEventListener("click", () => this._schutzSenden({ type: this._domain() + "/scharf_setzen", stellweg: w.name, scharf: !an },
        w.wort + (an ? ": nicht in den Grundzustand gestellt" : ": nicht nach Plan gestellt")));
      z.appendChild(k);
      if (!an && a.an_moeglich === false && a.an_grund) {
        const g = this._el("div", "d-grund", a.an_grund);
        g.setAttribute("data-rolle", "an-grund");
        z.appendChild(g);
      }
      zeilen.push(z);
    }
    this._dlgListe.replaceChildren(...zeilen);
    this._setze(this._dlgFehler, this._schutzFehler || "");
  }

  _stil() {
    const s = document.createElement("style");
    s.textContent = `
      :host { display: block; min-height: 100%; background: var(--primary-background-color);
        color: var(--primary-text-color); font-family: var(--ha-font-family-body, Roboto, sans-serif); }
      .seite { padding: 10px 16px 16px; max-width: 1200px; margin: 0 auto; box-sizing: border-box; }
      .kopf { display: flex; align-items: center; flex-wrap: wrap; gap: 4px 12px; margin: 0 0 6px; }
      .kopf h1 { font-size: 20px; font-weight: 400; margin: 0; }
      .menue { font-size: 22px; background: none; border: none; color: inherit; cursor: pointer; padding: 4px 8px; }
      /* KOPF_OBEN_V1 */
      .kopf { position: relative; min-height: 44px; padding-right: 48px; }
      .k-zustand, .k-wetter { font: inherit; font-size: 14px; color: var(--secondary-text-color); background: none; border: 0; padding: 6px 0; cursor: pointer; text-align: left; }
      .k-wetter:disabled { cursor: default; }
      .k-zustand { display: flex; align-items: center; gap: 6px; font-weight: 600; color: var(--primary-text-color); }
      .k-zustand small { font-size: 13px; font-weight: 400; color: var(--secondary-text-color); }
      .k-zustand i { width: 9px; height: 9px; border-radius: 50%; background: #6b7785; flex: 0 0 auto; }
      .k-zustand[data-art="ok"] { color: var(--success-color, #2e7d32); } .k-zustand[data-art="ok"] i { background: currentColor; }
      .k-wetter { margin-left: auto; } .k-wetter ha-icon { --mdc-icon-size: 22px; margin-right: 6px; vertical-align: -5px; } .k-wetter b { font-size: 18px; font-weight: 600; color: var(--primary-text-color); }
      .k-rechts { position: absolute; right: -8px; top: 0; }   /* fest oben rechts, auch am Tablet und in der schmalen Spalte eines Dashboards */
      .m-knopf { width: 44px; height: 44px; display: grid; place-items: center; border: 0; border-radius: 50%; background: none; color: var(--secondary-text-color); cursor: pointer; }
      .m-knopf:hover, .m-knopf[aria-expanded="true"] { background: rgba(127,127,127,.16); }
      .m-liste { position: absolute; right: 4px; top: 46px; z-index: 20; min-width: 250px; max-width: calc(100vw - 24px); padding: 8px 0; background: var(--card-background-color, #fff); border-radius: 8px; box-shadow: 0 4px 18px rgba(0,0,0,.28); }
      .m-liste[hidden] { display: none; }
      .m-punkt { display: flex; align-items: center; gap: 16px; width: 100%; min-height: 48px; padding: 0 18px; font: inherit; font-size: 15px; color: var(--primary-text-color); background: none; border: 0; cursor: pointer; text-align: left; white-space: nowrap; }
      .m-punkt:hover, .m-punkt:focus-visible { background: rgba(127,127,127,.14); outline: none; }
      .m-punkt svg { color: var(--secondary-text-color); flex: 0 0 auto; }
      .m-punkt em { margin-left: auto; font-style: normal; font-size: 13px; } .m-punkt em.z-ok { color: var(--success-color, #2e7d32); }
      .m-punkt em.z-fehler, .m-punkt em.z-hinsehen { color: #fff; background: #c62828; border-radius: 10px; padding: 1px 8px; font-weight: 600; } .m-punkt em.z-hinsehen { background: #b26a00; }
      .k-meldung { margin: 0 0 10px; }
      .k-mzeile { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 14px; margin: 0 0 6px; padding: 10px 14px; background: var(--card-background-color, #fff); border: 1px solid #b26a00; border-left-width: 6px; border-radius: 12px; }
      .k-mzeile[data-art="fehler"] { border-color: var(--error-color, #c62828); }
      .k-mtext { flex: 1 1 260px; min-width: 0; font: inherit; font-size: 15px; color: inherit; background: none; border: 0; padding: 0; text-align: left; cursor: pointer; } .k-mtext > * { display: block; } .k-mtext > :empty { display: none; }
      .k-mzeile[data-art="fehler"] b { color: var(--error-color, #c62828); } .k-mehr { font-size: 13px; color: var(--secondary-text-color); }
      @media (max-width: 700px) { .kopf { gap: 0 8px; padding-right: 0; } .kopf h1 { flex: 1 1 auto; margin-right: 48px; line-height: 40px; } .status { margin-right: 48px; } .k-zustand { order: 2; } .k-wetter { order: 3; margin-left: 0; } .k-wetter.allein { margin-right: 48px; } .k-zustand { flex: 1 1 auto; } .schutz { order: 4; } }
      .status { display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 8px; padding: 3px 10px;
        background: var(--card-background-color, #fff); border-radius: 14px;
        border-left: 5px solid; box-shadow: var(--ha-card-box-shadow, none); }
      .status .wer { font-size: 13px; color: var(--secondary-text-color); }
      .status .wort { font-size: 14px; font-weight: 600; }
      .status .grund { font-size: 13px; }
      .status .alter { font-size: 12px; color: var(--secondary-text-color); }
      .status:not([data-status="OK"]) { padding: 6px 12px; order: 5; flex: 1 0 100%; box-sizing: border-box; }   /* KOPF_OBEN_V1: eigene Zeile, das Menue bleibt oben rechts */
      .status:not([data-status="OK"]) .wort { font-size: 18px; }
      .teil { margin-bottom: 14px; }
      .nurzeigen { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px; padding: 12px 16px; margin: 0 0 12px; background: var(--card-background-color, #fff); border-radius: 12px; border: 1px solid var(--warning-color, #b26a00); border-left-width: 6px; }
      .nz-text { flex: 1 1 260px; min-width: 0; font-size: 16px; } .nz-unter { font-size: 14px; color: var(--secondary-text-color); margin-top: 2px; }
      .s-knopf.nz-los { font-size: 15px; padding: 8px 18px; border-radius: 20px; color: var(--text-primary-color, #fff); background: var(--primary-color, #03a9f4); border-color: var(--primary-color, #03a9f4); }
      .klapp { background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, rgba(0,0,0,.12)); border-radius: 12px; margin-bottom: 8px; }
      .klapp > summary { cursor: pointer; padding: 12px 14px; font-size: 15px; } .klapp > summary b { font-weight: 600; } .klapp > :not(summary) { margin: 0; padding: 0 14px 14px; }
      .k-unter { margin-left: 8px; font-size: 13px; color: var(--secondary-text-color); } .klapp .sj-karte { border: 0; padding: 0; } .fach .teil { margin: 0 0 14px; }
      .teil-zeit.da > h2 { display: none; }
      .teil h2 { font-size: 16px; font-weight: 500; margin: 0 0 8px; color: var(--secondary-text-color); }
      .satz { padding: 12px 16px; background: var(--card-background-color, #fff); border-radius: 12px;
        border: 1px dashed var(--divider-color, rgba(0,0,0,.2)); font-size: 15px; }
      .satz[data-leer] { padding: 20px; border-style: solid; } .satz[data-leer] b { font-size: 18px; font-weight: 500; } .satz[data-leer] p { margin: 6px 0 0; color: var(--secondary-text-color); }
      .los { margin-top: 14px; min-height: 44px; padding: 0 20px; font: inherit; color: var(--text-primary-color, #fff); background: var(--primary-color); border: 0; border-radius: 22px; cursor: pointer; }
      [data-leer] .teil-zeit, [data-leer="beginnen"] .teil-baender, [data-leer] .nurzeigen { display: none !important; }
      .stand { font-size: 12px; color: var(--secondary-text-color); margin-top: 4px; }
      .raster { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 12px; }
      .kachel { background: var(--card-background-color, #fff); border-radius: var(--ha-card-border-radius, 12px);
        padding: 12px; cursor: pointer; box-shadow: var(--ha-card-box-shadow, none);
        border: 1px solid var(--divider-color, rgba(0,0,0,.12)); }
      .kachel .zahl { font-size: 22px; font-weight: 500; }
      .kachel .wortname { font-size: 14px; margin-top: 4px; }
      .kachel .alter { font-size: 12px; color: var(--secondary-text-color); margin-top: 4px; }
      .schutz[data-zustand="abweichung"], .schutz[data-zustand="fehler"] { background: var(--card-background-color, #fff); border-left: 5px solid var(--warning-color, #ef6c00);
        border-radius: 12px; padding: 5px 12px; font-size: 14px; }
      .schutz[data-zustand="abweichung"] .s-text { color: var(--warning-color, #ef6c00); font-weight: 600; }
      .steuerung { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; font-size: 13px; margin: 12px 0 0; }
      .protokoll-zeile { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; font-size: 13px; margin-top: 8px; }   /* PROTOKOLL_KNOPF_V1 */
      .wp-steuerung { flex-basis: 100%; display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; }   /* WP_ANHALTEN_V1: eine eigene Zeile unter der Akku-Steuerung */
      .wp-steuerung[data-zustand="aktiv"] { background: var(--error-color, #c62828); color: #fff; border-radius: 12px; padding: 6px 12px; font-size: 15px; font-weight: 500; }
      .wp-steuerung[data-zustand="aktiv"] .s-knopf { background: #fff; color: var(--error-color, #c62828); border-color: #fff; font-weight: 600; }
      .wp-steuerung[data-zustand="tot"] .s-text { color: var(--error-color, #c62828); }
      .steuerung[data-zustand="tot"] > .s-text, .steuerung[data-zustand="schweigt"] > .s-text { color: var(--error-color, #c62828); }   /* nur die Zeile des Blocks, nicht die rote Sonderfall-Zeile */
      .schutz[data-zustand="schweigt"] { background: var(--error-color, #c62828); color: #fff; border-radius: 12px; padding: 6px 12px; font-size: 15px; font-weight: 500; }
      .schutz { flex-basis: 100%; display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; font-size: 13px; }
      .schutz[data-zustand="aktiv"] { background: var(--error-color, #c62828); color: #fff; border-radius: 12px; padding: 6px 12px;
        font-size: 15px; font-weight: 500; }
      .schutz[data-zustand="tot"] .s-text { color: var(--error-color, #c62828); }
      .steuerung > .s-wege { flex: 1 1 100%; }
      .s-wege { display: flex; flex-wrap: wrap; gap: 2px 12px; }
      .s-knopf { font: inherit; font-size: 13px; padding: 3px 12px; border-radius: 14px; cursor: pointer;
        border: 1px solid var(--divider-color, rgba(0,0,0,.25)); background: var(--card-background-color, #fff); color: var(--primary-text-color); }
      .s-knopf:disabled { opacity: .5; cursor: default; }
      .s-knopf.notaus { border: 2px solid var(--error-color, #c62828); color: var(--error-color, #c62828); font-weight: 600; }
      .schutz[data-zustand="aktiv"] .s-knopf { background: #fff; color: var(--error-color, #c62828); border-color: #fff; font-weight: 600; }
      .s-wort { color: var(--secondary-text-color); font: inherit; }
      button.s-wort { background: none; border: none; padding: 0; cursor: pointer; text-decoration: underline dotted; }
      .s-wort[data-an="aus"] { color: var(--warning-color, #ef6c00); }
      .s-wort[data-an="nicht"] { color: var(--error-color, #c62828); font-weight: 600; }
      .schutz[data-zustand="aktiv"] .s-wort { color: #fff; font-weight: 600; text-decoration: underline; }
      .s-fehler { color: var(--error-color, #c62828); font-weight: 500; }
      .schutz[data-zustand="aktiv"] .s-fehler { color: #fff; text-decoration: underline; }
      .dialog-grund { position: fixed; inset: 0; background: rgba(0,0,0,.45); display: flex; align-items: center; justify-content: center; z-index: 10; }
      .dialog { background: var(--card-background-color, #fff); color: var(--primary-text-color); border-radius: 14px; padding: 16px 18px;
        width: calc(100% - 40px); max-width: 440px; box-sizing: border-box; box-shadow: 0 8px 28px rgba(0,0,0,.35); }
      .d-titel { font-size: 18px; font-weight: 500; margin-bottom: 8px; }
      .d-text { font-size: 15px; margin-bottom: 12px; }
      .d-zeile { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 12px; padding: 8px 0;
        border-top: 1px solid var(--divider-color, rgba(0,0,0,.12)); }
      .d-grund { flex-basis: 100%; font-size: 13px; color: var(--secondary-text-color); }
      .d-leiste { display: flex; justify-content: flex-end; gap: 10px; margin-top: 12px; }
      .dialog .s-knopf { font-size: 15px; padding: 6px 16px; }
    `;
    return s;
  }
}

if (!customElements.get("energiesteuerung-panel")) {
  customElements.define("energiesteuerung-panel", EnergiesteuerungPanel);
} else fassungNeuLaden(import.meta.url);   // SEITE_NEU_V1: HA hat eine neue panel.js geladen, gezeigt wird noch die alte Klasse -- so kommt auch eine Seite nach, die SEITE_NEU_V1 selbst noch nicht kennt
