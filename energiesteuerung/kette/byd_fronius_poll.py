#!/usr/bin/env python3
# byd_fronius_poll.py -- taeglich 06:15 (unter ~/gen24.lock): SOH, Kapazitaet und Lebensdauer-Wirkungsgrad des BYD aus der Gen24
# (/components/readable, ohne Anmeldung) -> vier input_number in HA. Ohne Flag = Dry-Run, --apply = schreibt, --selftest = Pruefung.
# BYD_FRONIUS_POLL_V2 (17.10.2026, b1710c, UMBAU S2b): Zugang und HA-REST aus ~/basis (zugang, ha) -- Rechnung, Plausibilitaet, Ausgabe
#   und rc wie V1. Benannt anders: (a) Zugang wie basis: die Umgebung zuerst, fehlt dort HASS_URL/HASS_TOKEN, traegt /root/.wp_env
#   (V1 las nur die Umgebung; im Cron gleich -- die Zeile laedt die Datei vorher; der Installer prueft am Puls und im Log, dass V1 im Cron
#   schreibt); basis.zugang kuerzt dabei Leerraum und ein '/api' am Ende von HASS_URL und den Token (V1 nur '/' am Ende); (b) ein HTTP-Fehler beim Setzen heisst
#   'FEHLER set k: HTTP 400' statt 'HTTP Error 400: Bad Request' (der Status kommt aus basis.ha.roh, kein Leser parst den Text).
#   Befund ohne Korrektur (Umzug, nicht beides): scheitert ein Setzen, endet der Lauf trotzdem mit rc 0 (wie V1) -- der Puls sieht es nicht.
# BYD_FRONIUS_POLL_V3 (07.12.2026, Buendel e4812a, RESTPLAN P4-0): GEN24_ADRESSE_V1 -- keine Adresse im Code: der Host kommt aus basis.gen24.host_aus
#   (GEN24_HOST der Umgebung/~/.wp_env, sonst die Adresse gen24 des Standorts; fehlt beides: FEHLER, rc 1, nichts geschrieben -- nie eine stille Vorgabe).
#   ROLLEN_POLL_V1 -- die vier Helfer ueber Rollen aus ~/anlage (Katalog V33: regler.byd_soh, regler.byd_kapazitaet_ist, regler.byd_kapazitaet_nutzbar,
#   regler.byd_wirkungsgrad); fehlt eine Rolle am Standort, sagt der Lauf 'FEHLER set <Schluessel>: Rolle fehlt' und setzt die uebrigen. In Referenzstandort dieselben
#   vier Entities in derselben Reihenfolge, derselbe Koerper (Selbsttest). Rechnung und rc wie V2.
# RUECKWEG  ein --zurueck e4812a   (V2: cp -p ~/archiv/byd_fronius_poll.py.vor_b1710c ~/byd_fronius_poll.py galt fuer V1)
import os, sys, json, time, urllib.request

sys.path.append(os.path.expanduser('~'))       # ~/basis (ein Job in ~ findet sie schon ueber sys.path[0])
from basis import zugang                       # noqa: E402
from basis.ha import HA                        # noqa: E402
from basis import gen24 as basis_gen24         # noqa: E402  GEN24_ADRESSE_V1 (V3)
from basis import anlage as basis_anlage       # noqa: E402  ROLLEN_POLL_V1 (V3)

VERSION = 'BYD_FRONIUS_POLL_V3'
ENDPOINT = None   # GEN24_ADRESSE_V1 (V3): None = 'http://' + basis.gen24.host_aus(Zugang) + PFAD; der Selbsttest setzt eine URL
PFAD = '/components/readable'   # ohne Anmeldung (lesend)
ROLLEN = (('byd_soh', 'regler.byd_soh'), ('byd_kapazitaet_ist', 'regler.byd_kapazitaet_ist'), ('byd_kapazitaet_nutzbar', 'regler.byd_kapazitaet_nutzbar'),
          ('byd_wirkungsgrad', 'regler.byd_wirkungsgrad'))   # ROLLEN_POLL_V1 (V3): Wert -> Rolle (Katalog V33), in dieser Reihenfolge gesetzt
APPLY = "--apply" in sys.argv


def endpoint():
    """GEN24_ADRESSE_V1 (V3): -> die URL von components/readable; ohne Adresse KeyError mit Grund (basis.gen24.host_aus)."""
    if ENDPOINT:
        return ENDPOINT
    return 'http://' + basis_gen24.host_aus(zugang.umgebung()) + PFAD


def fetch():
    with urllib.request.urlopen(endpoint(), timeout=15) as r: return json.loads(r.read())


def extract(d):
    data = d["Body"]["Data"]
    byd = next((v for k, v in data.items() if k.startswith("BYD_Storage")), None)
    if not byd: raise RuntimeError("BYD-Block nicht gefunden")
    ch = byd["channels"]
    soh = float(ch["BAT_VALUE_STATE_OF_HEALTH_RELATIVE_U16"])
    cap_i = float(ch["BAT_ENERGYACTIVE_MAX_CAPACITY_F64"]) / 3600 / 1000
    cap_n = float(ch["BAT_ENERGYACTIVE_MAX_CAPACITY_F64"]) / 3600 / 1000
    lc = float(ch["BAT_ENERGYACTIVE_LIFETIME_CHARGED_F64"]); ld = float(ch["BAT_ENERGYACTIVE_LIFETIME_DISCHARGED_F64"])
    eta = (ld / lc * 100) if lc > 0 else 0.0
    if not (50 <= soh <= 100): raise ValueError(f"SOH implausibel {soh}")
    if not (5 <= cap_i <= 30):  raise ValueError(f"cap_ist implausibel {cap_i}")
    if not (5 <= cap_n <= 30):  raise ValueError(f"cap_nutz implausibel {cap_n}")
    if not (70 <= eta <= 100):  raise ValueError(f"eta implausibel {eta}")
    return {"byd_soh": round(soh, 1), "byd_kapazitaet_ist": round(cap_i, 2),
            "byd_kapazitaet_nutzbar": round(cap_n, 2), "byd_wirkungsgrad": round(eta, 1)}


def set_in(ha, eid, v):
    """ROLLEN_POLL_V1 (V3): setzt die Entity eid (aus der Rolle) ueber den Dienst ihrer Domain set_value."""
    st, _ = ha.roh("/api/services/%s/set_value" % eid.split('.', 1)[0], {"entity_id": eid, "value": v})
    if st >= 400:
        raise RuntimeError(f"HTTP {st}")
    return st


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if '--selftest' in argv:
        sys.path.insert(0, os.path.join(os.path.expanduser('~'), 'pruef'))
        import byd_fronius_poll_test
        sys.exit(byd_fronius_poll_test.selbsttest(sys.modules[__name__]))
    try: vals = extract(fetch())
    except Exception as e:   # V3: auch ohne Adresse (KeyError aus host_aus) -- rc 1, nichts geschrieben
        print(f"[{time.strftime('%F %T')}] FEHLER: {e} -> nichts geschrieben, alte Werte bleiben."); sys.exit(1)
    print(f"[{time.strftime('%F %T')}] gelesen: " + " · ".join(f"{k}={v}" for k, v in vals.items()))
    if not APPLY: print("DRY-RUN. Mit --apply werden die 4 input_number gesetzt."); return
    try:
        url, tok = zugang.ha_zugang()
    except zugang.ZugangFehlt:
        print("HASS_URL/HASS_TOKEN fehlen."); sys.exit(2)
    ha = HA(url, tok, timeout=15)
    for k, rolle in ROLLEN:   # ROLLEN_POLL_V1 (V3): ueber die Rolle; fehlt sie, die uebrigen trotzdem (wie ein HA-Fehler beim Setzen)
        v = vals[k]
        try: eid = basis_anlage.ent(rolle)
        except Exception as e:
            print(f"  FEHLER set {k}: Rolle {rolle} fehlt ({type(e).__name__})"); continue
        try: print(f"  set {eid} = {v} ->", set_in(ha, eid, v))
        except Exception as e: print(f"  FEHLER set {k}: {e}")


if __name__ == "__main__": main()
