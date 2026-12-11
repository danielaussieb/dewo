#!/usr/bin/env python3
# POLL_GUARD_V4 (17.10.2026, Umbau S2b, b1710e): Selbsttest (--selftest) fuer die Entscheidung und die Frische-Rechnung; main(argv);
#   Entscheidung, Log und Dienst-Aufruf unveraendert (Pruefstand alt gegen neu). Kennung nur hier im Kopf (kein Leser).
# POLL_GUARD_V3 (15.10.2026, b1510e): Zugang und HA aus ~/basis (urllib statt requests); Entscheidung unveraendert.
# POLL_GUARD_V2 (29.09.2026): EcoFlow raus (Praefix delta2_ seit der Umbenennung ohne Entitaet), OK-Zeilen still -- das Log zeigt nur Abweichungen. Rueckweg: .bak_20260929_u1_vor_v2
"""
poll_guard.py -- generischer Frische-Wächter auf LXC 107 (Cron). Loest eta26_guard ab.

Ueberwacht mehrere Poll-Integrationen (ETA .26, EcoFlow/Delta2, ...). Je Integration:
frischester last_updated ueber ihre Praefix-Entitaeten; zu alt -> Config-Entry per
HA-REST neu laden. Pro Integration eigener Cooldown + 3-Strikes-Stopp. Kein HA-YAML.

Warum: nach HA-Neustarts kommen mehrere Poll-Integrationen still nicht zurueck
(07.07.: ETA .26 16h, pv_erzeugung_tag, EcoFlow 27h). Der Guard faengt das generisch.

Hinweis EcoFlow: Cloud-Integration. Nachts (Balkon dunkel) kann sie legitim ruhen ->
ein paar gebremste Reloads am Abend, dann Stopp (harmlos, Cloud-Reload ist billig).
Threshold notfalls hochsetzen oder Integration aus der Liste nehmen.

Cron (root auf 107):
  */5 * * * * /root/wp/bin/python /root/poll_guard.py >> /root/poll_guard.log 2>&1
"""
import json
import os
import re   # PRAEFIX_ROLLE_V1
import sys
from datetime import datetime, timezone

sys.path.append(os.path.expanduser('~'))
from basis import ha, zugang  # noqa: E402
# ROLLEN_KL_V1 (10.11.2026, e1011e, OPTIMIEREN 4 Schritt 3 = Zielbild E1): Entity-Namen ueber Rollen aus ~/anlage; Verhalten gleich.
from basis import anlage as basis_anlage   # ROLLEN_KL_V1 (nur B)
def _rolle(schluessel):   # ROLLEN_KL_V1 (nur B): Schluessel -> entity_id aus ~/anlage; Rolle fehlt am Standort -> eine Entity, die es nicht gibt (Lesen scheitert wie bei einem toten Sensor)
    try:   # ROLLEN_KL_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_KL_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_KL_V1 (nur B)
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLEN_KL_V1 (nur B)

# --- Zu ueberwachende Integrationen -----------------------------------------
# name          : Schluessel in der State-Datei + Log
# prefix        : object_id-Praefix (grenzt die Entitaeten ab; eine andere Adresse im Namen zaehlt nicht!)
#                 PRAEFIX_ROLLE_V1 (A7, 10.12.2026, Code der Kette oeffentlich): aus der Entity der Rolle abgeleitet (_praefix), kein fester
#                 Name des Standorts im Code; am Referenzstandort derselbe Praefix wie vorher.
# reload_entity : irgendeine Entitaet der Integration (mit Domain) -> Reload-Ziel
# threshold_min : aelter -> Poll gilt als tot (opt., sonst THRESHOLD_MIN)
def _praefix(eid):   # PRAEFIX_ROLLE_V1: object_id bis einschliesslich der Adresse im Namen (<name>_<a>_<b>_<c>_<d>_, so benennt die ETA-Integration nach dem Host); ohne Adresse im Namen die ganze object_id
    oid = str(eid).split('.', 1)[-1]
    m = re.match(r'([a-z][a-z0-9]*_(?:\d{1,3}_){4})', oid)
    return m.group(1) if m else oid


_ETA_RELOAD = _rolle('puffer.oben_c')   # PRAEFIX_ROLLE_V1
INTEGRATIONS = [
    {"name": "eta26",   "prefix": _praefix(_ETA_RELOAD),   # PRAEFIX_ROLLE_V1
     "reload_entity": _ETA_RELOAD,
     "threshold_min": 40.0},
]

# --- globale Leitplanken -----------------------------------------------------
THRESHOLD_MIN  = 20.0     # Default, falls je Integration nicht gesetzt
MIN_RELOAD_MIN = 20.0     # Cooldown zwischen Reloads (pro Integration)
MAX_FAILS      = 3        # danach aufgeben -> manuell
STATE_FILE     = os.path.expanduser("~/poll_guard_state.json")


def load_env():
    """POLL_GUARD_V3 (b1510e): Zugang aus ~/basis (Umgebung vor ~/.wp_env) -> HA-Client"""
    try:
        return ha.HA(*zugang.ha_zugang(), timeout=30)
    except zugang.ZugangFehlt:
        sys.exit("HASS_URL/HASS_TOKEN weder in Env noch in ~/.wp_env.")


def load_state():
    try:
        s = json.load(open(STATE_FILE))
        return s if isinstance(s, dict) else {}
    except Exception:
        return {}


def save_state(st):
    try:
        json.dump(st, open(STATE_FILE, "w"))
    except Exception as e:
        log(f"WARN State-Datei nicht schreibbar: {e}")


def log(msg):
    print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  {msg}", flush=True)


def get_states(c):
    return c.json("/api/states")


def freshest_age_min(states, prefix, now=None):
    now = now or datetime.now(timezone.utc)
    newest = None
    for s in states:
        if prefix in s.get("entity_id", ""):
            lu = s.get("last_updated")
            if not lu:
                continue
            try:
                t = datetime.fromisoformat(lu.replace("Z", "+00:00"))
            except Exception:
                continue
            if newest is None or t > newest:
                newest = t
    return None if newest is None else (now - newest).total_seconds() / 60.0


def reload_entry(c, entity):
    c.anfrage("/api/services/homeassistant/reload_config_entry", {"entity_id": entity}, timeout=60)


def decide(age_min, st, now_ts, threshold, min_reload_min, max_fails):
    """Reine Entscheidung -> (do_reload, new_state, msg)."""
    ns = dict(st)
    if age_min is None:
        return False, ns, "WARN keine Entitaet fuer Praefix gefunden -> nichts getan"
    if age_min <= threshold:
        if ns.get("fails", 0) > 0:
            ns["fails"] = 0
            return False, ns, f"OK erholt (age={age_min:.1f}min) -> Zaehler zurueck"
        return False, ns, f"OK frisch (age={age_min:.1f}min)"
    elapsed_min = (now_ts - ns.get("last_reload", 0.0)) / 60.0
    if ns.get("fails", 0) >= max_fails:
        return False, ns, (f"STALE age={age_min:.1f}min -- aufgegeben "
                           f"({ns['fails']} Reloads erfolglos), MANUELL noetig")
    if elapsed_min < min_reload_min:
        return False, ns, (f"STALE age={age_min:.1f}min -- Cooldown "
                           f"({elapsed_min:.0f}<{min_reload_min:.0f}min), warte")
    ns["fails"] = ns.get("fails", 0) + 1
    ns["last_reload"] = now_ts
    return True, ns, f"STALE age={age_min:.1f}min -> RELOAD (Versuch {ns['fails']}/{max_fails})"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv:
        return selftest()
    c = load_env()
    try:
        states = get_states(c)
    except Exception as e:
        log(f"WARN HA nicht erreichbar: {e}")
        return
    allstate = load_state()
    now_ts = datetime.now(timezone.utc).timestamp()
    for ig in INTEGRATIONS:
        name = ig["name"]
        thr = ig.get("threshold_min", THRESHOLD_MIN)
        age = freshest_age_min(states, ig["prefix"])
        st = allstate.get(name, {"last_reload": 0.0, "fails": 0})
        do_reload, new_st, msg = decide(age, st, now_ts, thr, MIN_RELOAD_MIN, MAX_FAILS)
        if not msg.startswith("OK frisch"):
            log(f"[{name}] {msg}")
        if do_reload:
            try:
                reload_entry(c, ig["reload_entity"])
            except Exception as e:
                log(f"[{name}] WARN Reload-Aufruf fehlgeschlagen: {e}")
        allstate[name] = new_st
    save_state(allstate)


def selftest():
    """V4: die reine Entscheidung (decide) und die Frische (freshest_age_min) an gestellten Faellen; kein HA."""
    from basis import selbsttest
    p = selbsttest.Pruefung("POLL_GUARD_V4")
    t0 = 1792130000.0
    leer = {"last_reload": 0.0, "fails": 0}
    p.gleich(decide(None, leer, t0, 40.0, 20.0, 3)[0:2], (False, leer), "keine Entitaet: nichts tun, Zustand bleibt")
    p.gleich(decide(12.0, leer, t0, 40.0, 20.0, 3)[2], "OK frisch (age=12.0min)", "frisch: OK frisch, still im Log")
    p.gleich(decide(40.0, leer, t0, 40.0, 20.0, 3)[0], False, "Grenze: 40,0 min bei Schwelle 40 gilt als frisch")
    r, ns, m = decide(41.0, leer, t0, 40.0, 20.0, 3)
    p.gleich((r, ns, m), (True, {"last_reload": t0, "fails": 1}, "STALE age=41.0min -> RELOAD (Versuch 1/3)"), "alt: erster Reload")
    r, ns2, m = decide(55.0, ns, t0 + 600, 40.0, 20.0, 3)
    p.ok(not r and ns2 == ns and "Cooldown (10<20min)" in m, "10 min nach dem Reload: Cooldown, kein zweiter (%s)" % m)
    r, ns3, m = decide(70.0, ns, t0 + 1200, 40.0, 20.0, 3)
    p.ok(r and ns3["fails"] == 2, "20 min danach: zweiter Reload")
    r, ns4, m = decide(90.0, dict(ns3, fails=3), t0 + 9999, 40.0, 20.0, 3)
    p.ok(not r and "aufgegeben (3 Reloads erfolglos), MANUELL" in m, "nach 3 Versuchen: aufgegeben (%s)" % m)
    r, ns5, m = decide(5.0, dict(ns3, fails=2), t0 + 9999, 40.0, 20.0, 3)
    p.ok(not r and ns5["fails"] == 0 and m.startswith("OK erholt"), "wieder frisch: Zaehler zurueck (%s)" % m)
    now = datetime(2026, 10, 17, 6, 0, tzinfo=timezone.utc)
    st = [{"entity_id": "sensor.eta_192_0_2_26_a", "last_updated": "2026-10-17T05:30:00+00:00"},
          {"entity_id": "sensor.eta_192_0_2_26_b", "last_updated": "2026-10-17T05:50:00.5Z"},
          {"entity_id": "sensor.eta_192_0_2_163_c", "last_updated": "2026-10-17T05:59:00+00:00"},
          {"entity_id": "sensor.eta_192_0_2_26_d", "last_updated": "kaputt"}, {"entity_id": "sensor.eta_192_0_2_26_e"}]
    p.ok(abs(freshest_age_min(st, "eta_192_0_2_26_", now) - 9.99166) < 1e-3, "Frische: der juengste der .26 (05:50:00.5), .163 zaehlt nicht, kaputte Zeiten nicht")
    p.gleich(freshest_age_min(st, "eta_192_0_2_99_", now), None, "Frische: kein Treffer -> None")
    p.gleich([_praefix('sensor.eta_192_0_2_26_puffer_oben'), _praefix('sensor.eta_192_0_2_163_x_y'), _praefix('sensor.puffer_oben'), _praefix('sensor.rolle_fehlt_puffer_oben_c')],
             ['eta_192_0_2_26_', 'eta_192_0_2_163_', 'puffer_oben', 'rolle_fehlt_puffer_oben_c'], "PRAEFIX_ROLLE_V1: Praefix bis zur Adresse im Namen, sonst die object_id")
    p.gleich(INTEGRATIONS[0]["prefix"], _praefix(INTEGRATIONS[0]["reload_entity"]), "PRAEFIX_ROLLE_V1: der Praefix kommt aus der Entity der Rolle")
    p.gleich([(i["name"], i["threshold_min"]) for i in INTEGRATIONS], [("eta26", 40.0)], "Integrationen: eta26 mit 40 min (ANLAGE)")
    return p.ende()


if __name__ == "__main__":
    rc = main()
    if isinstance(rc, int):
        sys.exit(rc)
