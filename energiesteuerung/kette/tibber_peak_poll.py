#!/usr/bin/env python3
"""tibber_peak_poll.py v5 — Stundenpreise (heute + MORGEN) von der Tibber-API.

Schreibt in HA:
  Preis-Sensor (Rolle preis.tibber, POST)     = aktuelle ct + volle Stundenkurve
                                                heute/morgen und die Viertel als Attribute

Nutzung: Dry-Run · --apply · --selftest
V5 TIBBER_HELFER_WEG_V1 (27.12.2026): die vier Helfer input_number.tibber_* (Max und Min der naechsten 12 h) schreibt niemand mehr. Gelesen hat sie nur das
alte Bild; dieselben Werte stehen je Viertel im Preis-Sensor (rest_max_viertel, min12_viertel).
Env: TIBBER_TOKEN, HASS_URL, HASS_TOKEN. Fehler => nichts schreiben.
Cron:  7 * * * *  . $HOME/.wp_env && $HOME/wp/bin/python $HOME/tibber_peak_poll.py --apply
V4 (17.10.2026, Umbau S2b, Buendel b1710e): Rechnung als reine Funktionen (slots_aus, viertel_aus) mit Selbsttest --
Normaltag, Zeitumstellung 25.10. (100 Viertel, 02:xx zweimal) und 29.03. (92), ohne Morgen-Preise, Luecke, Fehler; ein Abruf
(abfrage) fuer beide Tibber-Anfragen; main(argv). Ausgabe, Dienst-Aufrufe und der Preis-Sensor unveraendert (Pruefstand
alt gegen neu), bis auf die Kennung poller_version TPP_V4 (Leser: keiner).
"""
import os, sys, json, datetime

sys.path.append(os.path.expanduser('~'))
from basis import ha, zugang
# ROLLE_PREISE_V1 (09.12.2026, Buendel e5412a, Auftrag BAU_2026-12-47 A1; Rueckweg ein --zurueck e5412a): der Zustand mit der Preiskurve geht an die
#   Entity der Rolle preis.tibber aus ~/anlage statt an einen festen Namen (am Referenzstandort dieselbe Entity wie bisher: Verhalten gleich);
#   fehlt die Rolle am Standort, an eine Entity, die es nicht gibt.
from basis import anlage as basis_anlage   # ROLLE_PREISE_V1
def _rolle(schluessel):   # ROLLE_PREISE_V1: Schluessel -> entity_id aus ~/anlage
    try:   # ROLLE_PREISE_V1
        return basis_anlage.ent(schluessel)   # ROLLE_PREISE_V1
    except basis_anlage.RolleFehlt:   # ROLLE_PREISE_V1
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLE_PREISE_V1
E_PREISE = _rolle('preis.tibber')   # ROLLE_PREISE_V1

try:
    from zoneinfo import ZoneInfo
    BERLIN = ZoneInfo("Europe/Berlin")
except Exception:
    BERLIN = None

VERSION = "TPP_V5"
TIBBER_URL = "https://api.tibber.com/v1-beta/gql"
Q_STUNDE = ("{viewer{homes{currentSubscription{priceInfo{"
            "current{total startsAt} today{total startsAt} tomorrow{total startsAt}}}}}}")
Q_VIERTEL = ("{viewer{homes{currentSubscription{priceInfo(resolution: QUARTER_HOURLY){"
             "today{total startsAt} tomorrow{total startsAt}}}}}}")

def abfrage(q, token, post=None):
    """Ein Tibber-Abruf -> priceInfo des ersten Homes mit Preisen heute. post(url, headers, json, timeout) -> Antwort mit
    raise_for_status() und json() (Vorgabe requests.post). Wirft bei HTTP-Fehler, 'errors' oder ohne Home."""
    if post is None:
        import requests
        post = lambda url, headers, json, timeout: requests.post(url, headers=headers, json=json, timeout=timeout)
    r = post(TIBBER_URL, headers={"Authorization": f"Bearer {token}"}, json={"query": q}, timeout=15)
    r.raise_for_status()
    d = r.json()
    if "errors" in d:
        return {"errors": d["errors"]}
    for home in d["data"]["viewer"]["homes"]:
        pi = (home.get("currentSubscription") or {}).get("priceInfo")
        if pi and pi.get("today"):
            return pi
    raise RuntimeError("kein Home mit priceInfo gefunden")


def fetch(token, post=None):
    pi = abfrage(Q_STUNDE, token, post)
    if "errors" in pi:
        raise RuntimeError(pi["errors"])
    return pi


def lokal(dt):
    return dt.astimezone(BERLIN) if BERLIN else dt


def slots_aus(pi, heute_l):
    """priceInfo (Stunden) -> Slots [{start, ct, h, tag}] in Tibber-Reihenfolge. Rein."""
    slots = []
    for tag, arr in (("heute", pi.get("today") or []), ("morgen", pi.get("tomorrow") or [])):
        for p in arr:
            start = datetime.datetime.fromisoformat(p["startsAt"])
            slots.append({"start": start, "ct": p["total"] * 100.0,
                          "h": lokal(start).hour,
                          "tag": "heute" if lokal(start).date() == heute_l else "morgen"})
    return slots


def viertel_aus(pi, heute_l, now):
    """V3 (Div. 216): Viertelpreise aus priceInfo(QUARTER_HOURLY) -> die Felder fuer den Preis-Sensor (Rolle preis.tibber, ohne viertel_abruf).
    Status OK nur bei 15-min-Abstaenden und 92/96/100 Vierteln heute. Wirft bei kaputten Eintraegen (der Aufrufer faengt). Rein."""
    out = {"heute_viertel": [], "morgen_viertel": [], "rest_max_viertel": None, "min12_viertel": None}
    slots = []
    for arr in (pi.get("today") or [], pi.get("tomorrow") or []):
        for p in arr:
            st = datetime.datetime.fromisoformat(p["startsAt"])
            e = {"t": lokal(st).strftime("%H:%M"), "ct": round(p["total"] * 100.0, 2)}
            out["heute_viertel" if lokal(st).date() == heute_l else "morgen_viertel"].append(e)
            slots.append((st, e))
    schritte = sorted({int((b[0] - a[0]).total_seconds() // 60) for a, b in zip(slots, slots[1:])})
    v15 = datetime.timedelta(minutes=15)
    fenster = [e for st, e in slots if st + v15 > now and st < now + datetime.timedelta(hours=12)]
    if fenster:
        out["rest_max_viertel"] = max(fenster, key=lambda e: e["ct"])
        out["min12_viertel"] = min(fenster, key=lambda e: e["ct"])
    n = len(out["heute_viertel"])
    if schritte != [15]:
        out["viertel_status"] = "WARNUNG: Abstaende %s min statt 15" % schritte
    elif n not in (92, 96, 100):
        out["viertel_status"] = "WARNUNG: %d Viertel heute" % n
    else:
        out["viertel_status"] = "OK"
    return out


def viertel_kurve(heute_l, now, token, post=None):
    """V3 (Div. 216): Viertelpreise als ZUSATZ -- heute/morgen (Stunden) bleiben unberuehrt. Eigener Abruf mit
    resolution QUARTER_HOURLY, eigener Fehlerkanal: jeder Fehler -> leere Listen + viertel_status FEHLER, nie ein Abbruch."""
    out = {"heute_viertel": [], "morgen_viertel": [], "rest_max_viertel": None,
           "min12_viertel": None, "viertel_status": "", "viertel_abruf": "",
           "poller_version": VERSION}
    try:
        pi = abfrage(Q_VIERTEL, token, post)
        if "errors" in pi:
            raise RuntimeError(str(pi["errors"])[:160])
        out.update(viertel_aus(pi, heute_l, now))
    except Exception as ex:
        out.update({"heute_viertel": [], "morgen_viertel": [], "rest_max_viertel": None,
                    "min12_viertel": None, "viertel_status": "FEHLER: %s" % str(ex)[:160]})
    out["viertel_abruf"] = lokal(now).isoformat(timespec="seconds")
    return out


_HA = []
def ha_client():
    """TPP_V3.1 (b1510e): HA-Zugang aus ~/basis (Umgebung vor ~/.wp_env), erst beim Schreiben (Trockenlauf ohne HA)"""
    if not _HA:
        _HA.append(ha.HA(*zugang.ha_zugang(), timeout=10))
    return _HA[0]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv:
        return selftest()
    # Klammern hier und in der naechsten Zeile: sonst haelt der Geheimnis-Filter von ein die Datei aus Git und Spiegel (Div. 347)
    token = (os.environ.get("TIBBER_TOKEN", ""))
    if not (token):
        sys.exit("ABBRUCH: TIBBER_TOKEN fehlt (in ~/.wp_env).")
    pi = fetch(token)
    now = datetime.datetime.now(datetime.timezone.utc)
    heute_l = lokal(now).date()
    slots = slots_aus(pi, heute_l)
    cur_ct = pi["current"]["total"] * 100.0

    morgen_da = any(s["tag"] == "morgen" for s in slots)
    print("aktuell %.1f ct . %d Stunden-Slots . Morgen-Daten: %s" % (cur_ct, len(slots), "ja" if morgen_da else "nein (kommen ~13 Uhr)"))

    vq = viertel_kurve(heute_l, now, token)
    print("Viertel: %s . heute %d . morgen %d . 12h-Max %s . 12h-Min %s" % (
        vq["viertel_status"], len(vq["heute_viertel"]), len(vq["morgen_viertel"]),
        vq["rest_max_viertel"], vq["min12_viertel"]))

    if "--apply" not in argv:
        print("DRY-RUN. Mit --apply schreiben.")
        return

    kurve = {"heute": [{"h": s["h"], "ct": round(s["ct"], 1)} for s in slots if s["tag"] == "heute"],
             "morgen": [{"h": s["h"], "ct": round(s["ct"], 1)} for s in slots if s["tag"] == "morgen"]}
    body = {"state": round(cur_ct, 1),
            "attributes": {"unit_of_measurement": "ct/kWh",
                           "friendly_name": "Tibber Preiskurve",
                           "icon": "mdi:chart-line",
                           **kurve, **vq}}
    ha_client().anfrage("/api/states/" + E_PREISE, body)   # ROLLE_PREISE_V1
    print("GESCHRIEBEN (%s)." % E_PREISE)   # ROLLE_PREISE_V1 (A7): der Name der Rolle statt eines festen Namens (am Referenzstandort gleich)


# ---------------- Selbsttest (feste Uhr, gestellte Tibber-Antworten; kein Netz, kein HA)
def _tag(datum, schritt_min, preis=lambda k: 0.20 + 0.01 * (k % 8)):
    """Tibber-Liste fuer einen Kalendertag (Berlin) in echter Zeit ab lokaler Mitternacht, schritt_min 15 oder 60."""
    a = datetime.datetime.combine(datum, datetime.time(0, 0), tzinfo=BERLIN)
    b = datetime.datetime.combine(datum + datetime.timedelta(days=1), datetime.time(0, 0), tzinfo=BERLIN)
    t, k, out = a.astimezone(datetime.timezone.utc), 0, []
    while t < b.astimezone(datetime.timezone.utc):
        out.append({"total": round(preis(k), 4), "startsAt": lokal(t).isoformat()})
        t += datetime.timedelta(minutes=schritt_min); k += 1
    return out


class _Antwort:
    def __init__(self, status, daten):
        self.status_code, self._d = status, daten
    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError("HTTP %d" % self.status_code)
    def json(self):
        return self._d


def selftest():
    sys.path.append(os.path.expanduser('~'))
    from basis import selbsttest
    p = selbsttest.Pruefung(VERSION)
    d = datetime.date
    utc = datetime.timezone.utc
    # Normaltag 16.10. 09:07 (+02:00), Morgen-Preise noch nicht da
    now = datetime.datetime(2026, 10, 16, 7, 7, tzinfo=utc)
    pi = {"current": {"total": 0.25}, "today": _tag(d(2026, 10, 16), 60), "tomorrow": []}
    s = slots_aus(pi, lokal(now).date())
    p.gleich((len(s), s[9]["h"], s[0]["tag"]), (24, 9, "heute"), "Normaltag: 24 Stunden-Slots, Slot 9 = 09 Uhr, heute")
    # Viertel: Normaltag 96, Zeitumstellung 25.10. 100 (02:xx zweimal), 29.03. 92
    for datum, n_soll in ((d(2026, 10, 16), 96), (d(2026, 10, 25), 100), (d(2027, 3, 28), 92)):
        nw = datetime.datetime.combine(datum, datetime.time(12, 7), tzinfo=BERLIN).astimezone(utc)
        v = viertel_aus({"today": _tag(datum, 15), "tomorrow": []}, lokal(nw).date(), nw)
        p.gleich((len(v["heute_viertel"]), v["viertel_status"]), (n_soll, "OK"), "Viertel %s: %d heute, OK" % (datum, n_soll))
    v25 = viertel_aus({"today": _tag(d(2026, 10, 25), 15), "tomorrow": []}, d(2026, 10, 25),
                      datetime.datetime(2026, 10, 25, 0, 7, tzinfo=utc))
    ts = [e["t"] for e in v25["heute_viertel"]]
    p.gleich((ts.count("02:00"), ts.count("02:45"), ts.count("03:00"), ts[8:13]), (2, 2, 1, ["02:00", "02:15", "02:30", "02:45", "02:00"]),
             "25.10.: 02:00 bis 02:45 zweimal in Tibber-Reihenfolge, 03:00 einmal")
    s25 = slots_aus({"today": _tag(d(2026, 10, 25), 60), "tomorrow": []}, d(2026, 10, 25))
    p.gleich(([x["h"] for x in s25].count(2), len(s25)), (2, 25), "25.10. Stunden: 25 Slots, Stunde 2 zweimal")
    # Fenster ueber die Umstellung: 25.10. 00:07 Ortszeit (+02:00) -> 12 echte Stunden = 48 Viertel
    p.gleich(len([1 for st in v25["heute_viertel"]]), 100, "25.10.: alle 100 Viertel heute")
    nw25 = datetime.datetime(2026, 10, 24, 22, 7, tzinfo=utc)
    v25b = viertel_aus({"today": _tag(d(2026, 10, 25), 15), "tomorrow": []}, d(2026, 10, 25), nw25)
    p.ok(v25b["rest_max_viertel"] is not None, "25.10. 00:07: das 12-h-Fenster findet Viertel (rest_max_viertel)")
    # Luecke und falsche Anzahl
    lu = _tag(d(2026, 10, 16), 15); del lu[40]
    v = viertel_aus({"today": lu, "tomorrow": []}, d(2026, 10, 16), datetime.datetime(2026, 10, 16, 7, 7, tzinfo=utc))
    p.ok(v["viertel_status"].startswith("WARNUNG: Abstaende [15, 30]"), "Luecke: WARNUNG mit den Abstaenden (%s)" % v["viertel_status"])
    v = viertel_aus({"today": _tag(d(2026, 10, 16), 15)[:90], "tomorrow": []}, d(2026, 10, 16), datetime.datetime(2026, 10, 16, 7, 7, tzinfo=utc))
    p.gleich(v["viertel_status"], "WARNUNG: 90 Viertel heute", "90 Viertel: WARNUNG")
    # Abruf: Fehler und Fehlerkanal
    def post_mit(status, daten):
        return lambda url, headers, json, timeout: _Antwort(status, daten)
    homes = {"data": {"viewer": {"homes": [{"currentSubscription": None}, {"currentSubscription": {"priceInfo": pi}}]}}}
    p.gleich(abfrage(Q_STUNDE, "x", post_mit(200, homes))["current"], {"total": 0.25}, "abfrage: das erste Home mit Preisen (das zweite)")
    try:
        abfrage(Q_STUNDE, "x", post_mit(500, {}))
        p.ok(False, "abfrage: HTTP 500 wirft")
    except RuntimeError as e:
        p.ok("500" in str(e), "abfrage: HTTP 500 wirft (%s)" % e)
    try:
        fetch("x", post_mit(200, {"errors": [{"message": "kaputt"}]}))
        p.ok(False, "fetch: errors wirft")
    except RuntimeError as e:
        p.ok("kaputt" in str(e), "fetch: errors wirft")
    vk = viertel_kurve(d(2026, 10, 16), now, "x", post_mit(200, {"errors": [{"message": "q"}]}))
    p.ok(vk["viertel_status"].startswith("FEHLER: ") and vk["heute_viertel"] == [] and vk["viertel_abruf"] == "2026-10-16T09:07:00+02:00"
         and vk["poller_version"] == VERSION, "viertel_kurve: Fehler -> FEHLER, leere Listen, Abruf-Zeit, Kennung (%s)" % vk["viertel_status"][:40])
    vk = viertel_kurve(d(2026, 10, 16), now, "x", post_mit(200, {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {
        "today": _tag(d(2026, 10, 16), 15), "tomorrow": []}}}]}}}))
    p.gleich((vk["viertel_status"], len(vk["heute_viertel"]), list(vk)[-1]), ("OK", 96, "poller_version"), "viertel_kurve: Gutfall 96 Viertel, Felder in der Reihenfolge von V3 (Kennung zuletzt)")
    return p.ende()


if __name__ == "__main__":
    rc = main()
    if isinstance(rc, int):
        sys.exit(rc)
