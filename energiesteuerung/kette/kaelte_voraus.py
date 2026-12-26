#!/usr/bin/env python3
# KAELTE_VORAUS_V2 -- LXC 107, Cron 7-59/20 und Neustart-Wiederkehr (rest_wiederkehr startet '--apply' bei 404).
# Aussentemperatur-Prognose von Open-Meteo (dieselbe Quelle wie die Prognosekette) -> sensor.kaelte_voraus.
# Schreibt GENAU diese eine Entity, keinen Aktor. Koordinaten aus HA /api/config, nicht im Skript.
# Warum ein eigener Publisher: seit HA 2024 liefern Forecasts nur ueber weather.get_forecasts, ein Template kommt an die
# Stundenreihe nicht heran (gemessen 19.09., Block F0 der Aktor-Sonde).
#
# FEHLERKANAL  Attribut fehler ("" = sauber) + betrieb + stand. Ein Fehlschlag schreibt NICHT: der alte State bleibt
#              stehen, sein Alter ist der Befund (eine stumme 0 waere keiner). Fehler auf stderr -- im Cron ist eine
#              leere ~/kaelte_voraus.log der Gesundheitsbeweis.
# AUSFALL      Ein REST-State ueberlebt keinen HA-Neustart; der Leser (luefter_vorschau) prueft Existenz und Alter --
#              faellt dieser Sensor aus, wird nur die Vorausschau inaktiv. Fail-safe.
# ZUGANG       basis.zugang: Umgebung vor ~/.wp_env (V1 nur Umgebung; im Cron gleich, die Zeile laedt die Datei).
# SELBSTTEST   --selftest -> ~/pruef/kaelte_voraus_test.py (Weiche; Ergebniszeile SELBSTTEST KAELTE_VORAUS_V2: n ok / m FEHL)
# RUECKWEG     cp -p ~/archiv/kaelte_voraus.py.bak_<stempel>_vor_b1510a ~/kaelte_voraus.py  (der Installer druckt die Zeile)
import os
import sys
import urllib.error
from datetime import datetime

sys.path.append(os.path.expanduser('~'))       # ~/basis (ein Job in ~ findet sie schon ueber sys.path[0])
from basis import web, zeit, zugang            # noqa: E402
from basis.ha import HA                        # noqa: E402
# ROLLEN_KL_V1 (10.11.2026, e1011e, OPTIMIEREN 4 Schritt 3 = Zielbild E1): Entity-Namen ueber Rollen aus ~/anlage; Verhalten gleich.
from basis import anlage as basis_anlage   # ROLLEN_KL_V1 (nur B)
def _rolle(schluessel):   # ROLLEN_KL_V1 (nur B): Schluessel -> entity_id aus ~/anlage; Rolle fehlt am Standort -> eine Entity, die es nicht gibt (Lesen scheitert wie bei einem toten Sensor)
    try:   # ROLLEN_KL_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_KL_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_KL_V1 (nur B)
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLEN_KL_V1 (nur B)

VERSION = "KAELTE_VORAUS_V2"
ENTITY = _rolle('aus.kaelte_voraus')
OM = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_S = 45


def prognose(om_basis, lat, lon, timeout=TIMEOUT_S):
    u = ("%s?latitude=%.2f&longitude=%.2f&hourly=temperature_2m&forecast_days=4"
         "&timezone=Europe%%2FBerlin" % (om_basis, float(lat), float(lon)))   # ORT_GRUND_V1: nach aussen nur auf rund einen Kilometer
    d = web.hole_json(u, timeout)
    zt = d.get("hourly", {}).get("time", [])
    tw = d.get("hourly", {}).get("temperature_2m", [])
    if not zt or len(zt) != len(tw):
        raise ValueError("Open-Meteo: time/temperature_2m fehlen oder ungleich lang")
    return zt, tw


def rechne(zt, tw, jetzt):
    """Schneidet die Reihe AB JETZT ab und mittelt ueber 24/48/72 h. Open-Meteo liefert mit timezone=Europe/Berlin
    NAIVE Ortszeit (ein Versatz fuer die ganze Antwort, M12_ZEIT_V1) -- verglichen wird darum auf der naiven
    Ortszeit-Achse, nicht umgekehrt (ein zeitzonenbehaftetes jetzt gegen naive Stempel wirft)."""
    grenze = jetzt.replace(tzinfo=None, minute=0, second=0, microsecond=0)
    reihe = []
    for t, v in zip(zt, tw):
        if v is None:
            continue
        try:
            d = datetime.fromisoformat(t)
        except ValueError:
            continue
        if d.tzinfo is not None:
            d = d.astimezone().replace(tzinfo=None)
        if d >= grenze:
            reihe.append(float(v))
    if len(reihe) < 24:
        raise ValueError("nur %d Zukunftsstunden -- zu wenig fuer 24 h" % len(reihe))
    a = {"stunden": len(reihe)}
    for h in (24, 48, 72):
        w = reihe[:h]
        if len(w) >= h * 0.9:
            a["t_mittel_%dh" % h] = round(sum(w) / len(w), 2)
            a["t_min_%dh" % h] = round(min(w), 1)
        else:
            a["t_mittel_%dh" % h] = None
            a["t_min_%dh" % h] = None
    a["stunden_unter_8"] = sum(1 for v in reihe[:48] if v < 8.0)
    a["stunden_unter_12"] = sum(1 for v in reihe[:48] if v < 12.0)
    return a


def lauf(url, tok, om_basis=None, apply=False):
    jetzt = zeit.jetzt()
    ha = HA(url, tok, timeout=TIMEOUT_S)
    attr = {"version": VERSION, "unit_of_measurement": "°C",
            "friendly_name": "Kaelte voraus (48 h)", "state_class": "measurement",
            "stand": jetzt.isoformat(timespec="seconds"), "fehler": "", "betrieb": "ok",
            "quelle": "open-meteo temperature_2m"}
    try:
        cfg = ha.konfig()
        lat, lon = cfg.get("latitude"), cfg.get("longitude")
        if lat is None or lon is None or not (lat or lon):   # ORT_ZEIGEN_V1: 0/0 heisst nicht eingetragen
            raise ValueError("HA /api/config ohne Koordinaten")
        attr["koordinaten"] = "%.2f,%.2f" % (float(lat), float(lon))   # ORT_GRUND_V1
        zt, tw = prognose(om_basis or OM, lat, lon)
        attr.update(rechne(zt, tw, jetzt))
        state = attr["t_mittel_48h"]
        if state is None:
            raise ValueError("48-h-Mittel nicht berechenbar")
    except Exception as e:
        sys.stderr.write("%s FEHLER %s: %s\n" % (jetzt.strftime("%Y-%m-%d %H:%M:%S"), type(e).__name__, e))
        sys.stderr.write("-> der alte State bleibt STEHEN; sein Alter ist der Befund.\n")
        return 4
    print("%s  %s" % (VERSION, jetzt.strftime("%Y-%m-%d %H:%M:%S")))
    print("  Koordinaten %s   %d Zukunftsstunden" % (attr["koordinaten"], attr["stunden"]))
    for h in (24, 48, 72):
        print("  %2d h: Mittel %6s C   Minimum %6s C" % (h, attr["t_mittel_%dh" % h], attr["t_min_%dh" % h]))
    print("  Stunden unter 12 C in 48 h: %d   unter 8 C: %d" % (attr["stunden_unter_12"], attr["stunden_unter_8"]))
    print("  -> %s = %.2f" % (ENTITY, state))
    if not apply:
        print("  DRY-RUN -- nichts geschrieben. Mit --apply schreiben.")
        return 0
    ha.setze(ENTITY, round(state, 2), attr)
    print("  GESCHRIEBEN.")
    return 0


def selbsttest():
    from pruef.kaelte_voraus_test import pruefe
    return pruefe(sys.modules[__name__])


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv:
        return selbsttest()
    da, name = zugang.maschine()
    if not da:
        print("ABBRUCH: falsche Maschine (%s) -- gehoert auf LXC 107 'influxdb'." % name)
        return 3
    try:
        url, tok = zugang.ha_zugang()
    except zugang.ZugangFehlt:
        print("ABBRUCH: HASS_URL/HASS_TOKEN fehlen -- '. ~/.wp_env' vergessen?")
        return 3
    try:
        return lauf(url, tok, apply="--apply" in argv)
    except urllib.error.HTTPError as e:
        print("ABBRUCH: HTTP %s" % e.code)
        return 4


if __name__ == "__main__":
    sys.exit(main())
