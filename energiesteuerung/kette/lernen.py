#!/usr/bin/env python3
# -*- coding: ascii -*-
"""lernen.py  LERNEN_V2 -- der Lernkern: was der Verteiler bisher fest annimmt, aus den eigenen Daten lernen.

Betreiber 19.10.2026 21:44: "mach das so mit 2 und 3 - und achte gleich darauf, dass wir nicht wuchern sondern universell denken,
ausbaufaehig, aber effizient und zielgerichtet". Ein Baustein, ein Datenweg, drei Teile in einem Lauf:

  1 TABELLE     ~/lernen/tag.csv    je Tag: PV-Ist (pv_erzeugung_tag, Gegenprobe drei Zaehler), Prognose gleicher Tag 06:00 und
                                    Vortag 18:00 (forecast_pv_gesamt_heute/_morgen = A+B+C, wie PV_HEUTE), pv_faktor_7_tage
                ~/lernen/stunde.csv je Stunde und Vorlauf: Plan-PV, -Haushalt, -WP aus dem Bucket prognose (PROGNOSE_INFLUX_V1,
                                    Tag vorlauf = Viertel voraus) gegen Ist (evcc_pv_power, hausverbrauch_grundlast,
                                    wp_leistung_gemessen) -- der Bucket haelt 90 Tage, die Tabelle hebt die Paare dauerhaft auf
  2 LERNER      je Lerner ein Block in ~/modell/lernen.json mit demselben Vertrag: version, stand, status ('OK' nur, wenn die
                Pruefung gegen die einfache Regel bestanden ist), n, pruefung, werte. Der Verteiler liest jeden Block ueber
                dieselbe Pruefung (Status OK, nicht aelter als LERN_MAX_TAGE) -- ein neuer Lerner ist eine Funktion in LERNER.
                PV_BAND_V1: Ist / Plan-PV des Vortags (Prognose x pv_faktor_7_tage, wie der Plan ab morgen rechnet) als drei
                gleich gewichtete Zukuenfte (Mittel der Drittel) je Klarheitsklasse k = Plan / Klarhimmel des Monats;
                Pruefung: CRPS auf dem juengsten Drittel der Tage, bedingt gegen unbedingt gegen 'der Plan stimmt' (1,0).
  3 RUECKBLICK  ~/lernen/rueckblick.csv je Tag: Prognoseguete nach Vorlauf (PV, Haushalt), der erste Plan des Tages gegen
                den Tag, und die Rueckschau: der Mitschnitt des Tagesanfangs mit dem gemessenen PV und Haushalt -- wann die
                WP mit dem Wissen von heute gelaufen waere und was der Unterschied zum Gelaufenen im Modell kostet.

Schreibt nur ~/lernen/ und ~/modell/lernen.json (eigener Schreiber, nicht parameter.json des Kerns). Liest Influx, die
Mitschnitte und die Plan-Dateien; schaltet nichts. Kanal: ~/lernen/status.txt je Lauf; eine Zeile auf stderr (cron.log)
nur beim Wechsel nach FEHLER. Jeder Teil hat seinen eigenen Status; ein Fehler in einem Teil laesst die anderen laufen.

Aufruf:  /root/wp/bin/python -B /root/lernen.py --nacht [--cron]        (Cron 40 2 * * *)
         /root/wp/bin/python -B /root/lernen.py --nacht --ab 2025-11-01  (Tabelle ab diesem Tag; einmalig beim Einbau)
         /root/wp/bin/python -B /root/lernen.py --bericht                (was gelernt ist, ohne zu rechnen)
         /root/wp/bin/python -B /root/lernen.py --selbsttest [--verteiler /tmp/<buendel>/verteiler.py]
V2 (21.10.2026, b2110a, Verteiler V71): die Rueckschau legt die P des Mitschnitts auf die Code-P des Verteilers -- neue Schluessel
  behalten ihren Code-Wert, ein umbenannter (P_UMBENANNT) bekommt den Wert seines alten Namens; vorher ersetzte sie P ganz, und ein
  Mitschnitt von V70 brach unter V71 mit KeyError ab (Zweitpruefer b2110a). Der Selbsttest laedt verteiler_test.py aus dem Teile-Ordner
  des Verteilers (_VT_PRUEF) statt fest aus v68.
"""
import argparse
import copy
import csv
import glob
import gzip
import io
import json
import math
import os
import pickle
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

# ROLLEN_LN_V1 (10.11.2026, e1011o, OPTIMIEREN 4 Schritt 3 (c) = Zielbild E1): die 16 Influx-Objektnamen (= entity_id ohne Domain) kommen
# ueber Rollen aus ~/anlage, die drei Zaehler und die Prognose je Dach als Listen-Rollen (ein Standort hat davon beliebig viele).
# Rechnung gleich: in Referenzstandort tragen alle zehn Konstanten dieselben Namen wie vorher (Gate lernen_gleich.py). Braucht ANLAGE_V4 (e1011l).
sys.path.append(os.path.expanduser("~"))
from basis import anlage as basis_anlage  # noqa: E402


def _objekt(schluessel):
    """Schluessel -> Objektname in Influx. Rolle fehlt am Standort -> ein Name, den es nicht gibt (die Reihe bleibt leer wie bei einem toten Sensor)."""
    try:
        return basis_anlage.ent(schluessel).split(".", 1)[1]
    except basis_anlage.RolleFehlt:
        return "rolle_fehlt_" + schluessel.replace(".", "_")


def _objekte(schluessel):
    """Listen-Rolle -> Tupel der Objektnamen in der Reihenfolge des Standorts; nicht zugeordnet -> leer."""
    try:
        return tuple(e.split(".", 1)[1] for e in basis_anlage.liste(schluessel))
    except basis_anlage.RolleFehlt:
        return ()


# LERNER_DING_V1 (12.11.2026, Block U7): jeder Lerner gehoert zu dem Ding an seinem Platz (LERNER_PLATZ); steht dort keins, sagt sein Block
# 'AUS: ohne <platz> ...' und fragt nichts -- AUS zaehlt nicht als FEHLER (V3: ohne PV war der Lauf jede Nacht FEHLER, rc 1). Ohne PV ruht
# tag.csv; die Spalten pv und wp von stunde.csv fragen nur, wo das Ding steht. Ein unlesbarer Standort ist nie 'ohne Ding' (rechnet wie V3).
_FEHLEN = []   # [frozenset der leeren Plaetze]; leer = noch nicht gefragt
LERNER_PLATZ = {"pv_band": "pv"}
SPALTE_PLATZ = {"pv": "pv", "wp": "waermepumpe"}


def plaetze_fehlen():
    """LERNER_DING_V1: -> frozenset der Plaetze des Katalogs ohne Ding an diesem Standort, einmal je Prozess; unlesbar oder pruefe() meldet etwas -> leer."""
    if not _FEHLEN:
        try:
            pl = basis_anlage.katalog().get("plaetze") or {}
            da = {d.get("platz") for d in basis_anlage.dinge()}
            _FEHLEN.append(frozenset() if basis_anlage.pruefe() else frozenset(p for p in pl if p not in da))   # Nachkorrektur Zweitpruefer: Standort mit Fehlern nie 'ohne Ding'
        except Exception:
            _FEHLEN.append(frozenset())
    return _FEHLEN[0]


def _ohne(platz):
    """LERNER_DING_V1: steht an diesem Platz kein Ding? (unlesbarer Standort: nie)"""
    return platz in plaetze_fehlen()


def _ohne_spalte(n):
    """LERNER_DING_V1: die Spalte n von stunde.csv (pv, haus, wp) gehoert zu einem Ding, das fehlt?"""
    return n in SPALTE_PLATZ and _ohne(SPALTE_PLATZ[n])


def _aus_lerner(name):
    """LERNER_DING_V1: None, wenn der Lerner sein Ding hat (oder keins braucht); sonst sein Block 'AUS: ohne ...'."""
    p = LERNER_PLATZ.get(name)
    if p is None or not _ohne(p):
        return None
    return {"version": VERSION, "status": "AUS: ohne %s an diesem Standort (Platz leer)" % p, "n": 0}


VERSION = "LERNEN_V8"   # PV_OHNE_ZUSATZAKKU_V1 (19.12.2026, Integration 1.22.1 / naechstes App-Buendel; Nutzer 19.12. 20:14 "PV 501 W", Sonne weg,
# Zusatzakku entlaedt 521 W): pv.w enthaelt den Ausgang des Wechselrichters am Zusatzakku und damit seine Abgabe; das PV-Ist je Stunde
# (stunde.csv pv_ist, Rueckblick, Rueckschau) zieht sie je Minute ab wie zeitstrahl.py: PV = max(0, pv.w - max(0, d2.batterie_w)), nur mit
# einem Ding am Platz pv_zusatzakku; eine tote Minute der Abgabe laesst pv.w roh. tag.csv (pv.heute_kwh) bleibt. Rueckweg: PV_OHNE_ZUSATZAKKU = False.
# LERNEN_V7  # PROGNOSE_PLAENE_V1 + SKALA_REIHEN_V1 (08.12.2026, Buendel e5212b, BAU_2026-12-46 N2, RESTPLAN P5): die zwei letzten direkten Influx-Abfragen des Lernkerns bekommen einen Weg ohne Influx -- (1) die Plan-Seite von stunde.csv aus dem eigenen Speicher ~/lernen/prognose_plan.csv, den jeder Nachtlauf aus den Plan-Dateien des Verteilers fuellt (Schalter PROGNOSE_QUELLE unten; "influx" = der Bucket prognose wie V6, der Speicher laeuft dann im Schatten mit und wird je Nacht gegen den Bucket verglichen: ~/lernen/prognose_vergleich.txt); im Schatten der App (ES_SCHATTEN=1) immer der Speicher; (2) skala_pruefen liest den letzten Stand der Prognose ueber die eine Lese-Stelle basis/reihen.py (letzter; Schalter QUELLE dort). Rueckweg: ein --zurueck e5212b. LERNEN_V6 REIHEN_V1 (24.11.2026, Bauplan S2 Teil b): reihe liest ueber die eine Lese-Stelle basis/reihen.py (Schalter QUELLE dort; 'influx' = dieselbe Abfrage und derselbe runner wie V5); der Selbsttest wirft, wenn der Verteiler kein _VT_PRUEF traegt (statt still auf v68 zu greifen). LERNEN_V5 KALTSTART_LERNEN_V1 (14.11.2026, EW3 par. 3 T3): ein neuer Standort (tag.csv ohne einen Tag) ohne einen Punkt der PV-Ist-Reihe -> tag.csv ZU WENIG, die Tabelle ist OK und pv_band sagt ZU WENIG (V4: TABELLE FEHLER, Lerner uebersprungen); mit Bestand bleibt eine leere Reihe FEHLER (tote Quelle). LERNEN_V4 LERNER_DING_V1 (12.11.2026, Block U7): ohne PV-Ding pv_band AUS und tag.csv ruht (V3: jede Nacht FEHLER), Spalten pv/wp nur mit ihrem Ding . RUECK_GLEICH_V1 (28.10.2026): Rueckschau A und B ueber denselben Weg. Davor LERNEN_V2
RUECK_GLEICH = True   # Rueckweg sed -i 's/^RUECK_GLEICH = True/RUECK_GLEICH = False/' ~/lernen.py -- B wie V2 (Optimierer-Weg)
TZ = ZoneInfo("Europe/Berlin")
HOME = os.path.expanduser("~")
ORDNER = os.path.join(HOME, "lernen")
MODELL = os.path.join(HOME, "modell", "lernen.json")
VERTEILER = os.path.join(HOME, "verteiler.py")
EINGANG = os.path.join(HOME, "verteiler", "eingang")
PLAENE = os.path.join(HOME, "verteiler")
BUCKET = "homeassistant"
PROGNOSE_BUCKET = "prognose"
PROGNOSE_QUELLE = "influx"   # PROGNOSE_PLAENE_V1: "influx" (Bucket prognose, wie V6) oder "plaene" (Speicher aus den Plan-Dateien). Umschalten erst nach Naechten mit Vergleich GLEICH: sed -i 's/^PROGNOSE_QUELLE = "influx"/PROGNOSE_QUELLE = "plaene"/' ~/lernen.py -- Rueckweg umgekehrt
PROGNOSE_QUELLEN = ("influx", "plaene")
PROG_SPEICHER = "prognose_plan.csv"            # im Ordner des Lernkerns: je Viertel und Vorlauf der juengste Plan-Wert
PROG_SPEICHER_KOPF = ["zeit", "vorlauf", "pv", "haushalt", "wp_el", "plan"]
PROG_SPEICHER_TAGE = 7                         # so lange (Zeit des Viertels) haelt der Speicher: 3 Tage Nachziehen + 36,75 h Vorlauf, mit Rand
PROG_FELDER = ("pv", "haushalt", "wp_el")      # dieselben drei Felder, die prognose_stunden aus dem Bucket liest
PROG_VERGLEICH = "prognose_vergleich.txt"      # Schattenvergleich Speicher gegen Bucket, eine Zeile je Nachtlauf (nur mit Quelle influx)
PROG_VERGLEICH_ZEILEN = 400                    # so viele Zeilen bleiben (gut ein Jahr Naechte); aeltere fallen vorn weg
ENERGIE = {"Wh": 0.001, "kWh": 1.0}          # -> kWh
LEISTUNG = {"W": 1.0, "kW": 1000.0}           # -> W

IST = _objekt("pv.heute_kwh")
ZAEHLER = _objekte("pv.zaehler_tag")
PROG_HEUTE = _objekt("pv.prognose_heute_kwh")
PROG_MORGEN = _objekt("pv.prognose_morgen_kwh")
PROG_HEUTE_DAECHER = _objekte("pv.prognose_heute_daecher_kwh")
PROG_MORGEN_DAECHER = _objekte("pv.prognose_morgen_daecher_kwh")
FAKTOR = _objekt("pv.faktor_7t")
PV_LEISTUNG = _objekt("pv.w")                  # wie der Zeitstrahl und SONDE_PVABW_V1
HAUS_LEISTUNG = _objekt("haus.grundlast_kw")      # LIVE_E des Verteilers: die Groesse des Lastprofils
WP_LEISTUNG = _objekt("wp.leistung_gemessen_w")           # 3EM, der Verdichter
PV_OHNE_ZUSATZAKKU = True   # PV_OHNE_ZUSATZAKKU_V1 (V8): False = pv_ist roh wie V7


def _zusatz_abgabe():
    """PV_OHNE_ZUSATZAKKU_V1 (V8), wie zeitstrahl.py: -> Objektname der Rolle d2.batterie_w (Zusatzakku, > 0 gibt ab), wenn der Standort ein Ding am
    Platz pv_zusatzakku hat (dann speist der Zusatzakku ueber den Wechselrichter seiner PV, und pv.w enthaelt seine Abgabe); sonst None."""
    try:
        if not basis_anlage.hat_platz("pv_zusatzakku"):
            return None
        return basis_anlage.ent("d2.batterie_w").split(".", 1)[1]
    except Exception:   # noqa: BLE001 -- Rolle fehlt oder Standort unlesbar: keine Korrektur (wie zeitstrahl.py)
        return None


D2_ABGABE = _zusatz_abgabe()   # PV_OHNE_ZUSATZAKKU_V1
VORLAEUFE = (1, 4, 16, 48, 96, 144)            # Viertel voraus: 15 min, 1 h, 4 h, 12 h, 24 h, 36 h
WP_AN_W = 300.0                                # Viertelmittel ueber 300 W = WP lief

BAND_MIN_TAGE = 30                             # weniger -> Status ZU WENIG, der Verteiler rechnet ohne Band
BAND_MIN_JE_KLASSE = 15
BAND_MARGE = 0.05                              # OK erst, wenn das Band die Regel 'der Plan stimmt' um 5 % schlaegt (kein Flattern)
PROG_MIN_KWH = 2.0                             # darunter ist das Verhaeltnis instabil
FAKTOR_GRENZEN = (0.05, 3.0)                   # Faktoren im Band; Ist/Plan ueber 3: Datenfehler (Prognose haengt), der Tag faellt -- unter
                                               # 0,05 bleibt er (Schnee auf den Modulen, Ausfall: genau das Risiko, das das Band tragen soll)
MITTEL_MAX = 1.0                               # PV_FAKTOR_V1 wie der Verteiler: im Mittel nie mehr PV erwarten als der Plan (Form bleibt)
SKALA_TOLERANZ = 0.10                          # Vertrag mit dem Verteiler: PLAN48 tage(morgen)/Faktor gegen die Prognose-Summe
HALTE_VORLAUF = timedelta(days=7)              # Leistungen: so weit zurueck wird der letzte Stand gesucht (HA schreibt nur bei Aenderung)
HALTE_AKTIV_W = 50.0                           # ein Wert ueber 50 W aendert sich im Betrieb laufend (Sekunden): haelt hoechstens
HALTE_AKTIV_MAX = timedelta(minutes=90)        # 90 min, sonst unbekannt (Quelle haengt, HA schreibt 'unavailable' nicht als Zahl)

TAG_KOPF = ["datum", "ist_kwh", "zaehler_kwh", "prog_heute_kwh", "prog_morgen_kwh", "f7"]
STUNDE_KOPF = ["stunde", "vorlauf", "pv_plan", "haus_plan", "wp_plan", "pv_ist", "haus_ist", "wp_ist"]
RUECK_KOPF = ["datum", "status", "pv_mae_1h", "pv_bias_1h", "pv_mae_24h", "pv_bias_24h", "haus_mae_1h", "haus_mae_24h",
              "plan_pv", "ist_pv", "plan_haus", "ist_haus", "plan_wp", "ist_wp", "ist_start", "rueck_start", "rueck_wp",
              "regret_eur", "mitschnitt"]


# ---------------------------------------------------------------- Influx
INFLUX = shutil.which("influx") or next((x for x in ("/usr/local/bin/influx", "/usr/bin/influx") if os.path.exists(x)), "influx")


def influx_lauf(text):
    r = subprocess.run(["timeout", "120", INFLUX, "query", "--raw", text], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("influx rc %d: %s" % (r.returncode, (r.stderr or "").strip()[:300]))
    return r.stdout


def iso_z(t):
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def zeilen(text):
    """Annotated CSV (--raw, CRLF) -> Liste von dicts (alle Spalten)."""
    out = []
    kopf = None
    for row in csv.reader(io.StringIO(text.replace("\r\n", "\n").replace("\r", "\n"))):
        if not row or all(c == "" for c in row):
            kopf = None
            continue
        if row[0].startswith("#"):
            continue
        if "_time" in row and "_value" in row:
            kopf = row
            continue
        if kopf is None or len(row) != len(kopf):
            continue
        out.append(dict(zip(kopf, row)))
    return out


def zahl(s):
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return None if (math.isnan(v) or math.isinf(v)) else v


def reihe(eid, start, stop, runner, einheiten, fenster="1h", fn="last"):
    """Eine HA-Reihe aus Influx -> ({utc_fensterende: wert in der Basiseinheit}, Info). Einheit je Punkt (sie wechselt in der
    Historie, pv_erzeugung_tag Wh/kWh); eine unbekannte Einheit -> Ausnahme mit Namen. Keine Punkte -> Ausnahme.
    REIHEN_V1: die Antwort kommt von der einen Lese-Stelle basis/reihen.py (Schalter QUELLE dort): 'influx' = runner(dieselbe
    Abfrage wie V5), 'mitschnitt' = dieselbe CSV-Form aus dem Motor-Mitschnitt (runner wird dann nicht gefragt)."""
    from basis import reihen as basis_reihen   # REIHEN_V1
    out = {}; einh = {}
    for d in zeilen(basis_reihen.fenster(eid, start, stop, runner, fenster, fn, BUCKET)):
        v = zahl(d.get("_value")); m = d.get("_measurement", "")
        if v is None:
            continue
        if einheiten is not None:
            if m not in einheiten:
                raise RuntimeError("%s: Einheit %s unbekannt" % (eid, m))
            v = v * einheiten[m]
        out[datetime.fromisoformat(d["_time"].replace("Z", "+00:00"))] = v
        einh[m] = einh.get(m, 0) + 1
    if not out:
        raise RuntimeError("%s: keine Punkte" % eid)
    return out, "%s %d Punkte [%s]" % (eid, len(out), ", ".join("%s %d" % kv for kv in sorted(einh.items())))


def tag_von(t):
    """aggregateWindow stempelt das Fensterende -> das Ortsdatum des Fensters ist das von t - 1 min."""
    return (t - timedelta(minutes=1)).astimezone(TZ).date()


def tag_max(r):
    out = {}
    for t, v in r.items():
        d = tag_von(t)
        out[d] = max(out.get(d, 0.0), v)
    return out


def stand_um(r, tag, stunde):
    """Der Stand um stunde Ortszeit am Tag tag = der letzte Wert seit Mitternacht desselben Tages (HA schreibt nur bei Aenderung,
    ein Stand haelt bis zum naechsten; ein Stempel genau 00:00 ist der Stand von gestern). Keiner -> None."""
    null = datetime(tag.year, tag.month, tag.day, 0, 0, tzinfo=TZ)
    ziel = null + timedelta(hours=stunde)
    k = [t for t in r if null < t <= ziel]
    return r[max(k)] if k else None


def stand_vor(r, ziel, stunden=48):
    k = [t for t in r if ziel - timedelta(hours=stunden) < t <= ziel]
    return r[max(k)] if k else None


# ---------------------------------------------------------------- 1 Tabelle
def csv_lesen(pfad, kopf):
    if not os.path.exists(pfad):
        return []
    with open(pfad, newline="") as fh:
        r = csv.DictReader(fh)
        if r.fieldnames != kopf:
            raise RuntimeError("%s: Kopf %s statt %s" % (pfad, r.fieldnames, kopf))
        return list(r)


def csv_schreiben(pfad, kopf, zeilen_):
    tmp = pfad + ".tmp"
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=kopf)
        w.writeheader()
        for z in zeilen_:
            w.writerow({k: ("" if z.get(k) is None else z.get(k)) for k in kopf})
    os.replace(tmp, pfad)


# IST_AUS_LEISTUNG_V1 (22.12.2026): ein Haus ohne den Tageszaehler pv.heute_kwh (Rolle nicht zugeordnet) misst den Tag aus der PV-Leistung.
# Ein Tag zaehlt nur mit der ganzen Kurve: sie faengt klein an, hoert klein auf und hat dazwischen keine unbekannte Minute (minuten() haelt einen Wert
# bis 90 min; nachts darf der Wechselrichter schweigen). Steckt die Abgabe eines Zusatzakkus in der Leistung und fehlt seine Reihe, zaehlt der
# Tag nicht. Mit zugeordnetem Zaehler: kein Aufruf, auch wenn er tot ist.
IST_RAND_ANTEIL = 0.2
IST_GESAMT_KWH = 1000.0   # GESAMT_TAG_V1 (27.12.2026): so viel erzeugt keine Anlage an einem Tag (wie config_flow.GESAMT_AB_KWH)


def ist_fehlt():
    return IST.startswith("rolle_fehlt_") and not PV_LEISTUNG.startswith("rolle_fehlt_")


def ist_aus_leistung(start, stop, runner):
    """IST_AUS_LEISTUNG_V1: -> ({date: kWh}, Info); wirft wie reihe(), wenn die Leistung keinen Punkt hat"""
    mw, i = minuten(PV_LEISTUNG, start, stop, runner, LEISTUNG)
    if PV_OHNE_ZUSATZAKKU and D2_ABGABE:
        try:
            ab = minuten(D2_ABGABE, start, stop, runner, LEISTUNG)[0]
        except RuntimeError as e:
            return {}, "%s; %s -- Abgabe des Zusatzakkus unbekannt, kein Tag zaehlt" % (i, e)
        mw = [None if a is None else x for x, a in zip(abgabe_abziehen(mw, ab), ab)]
    je = {}; s = start.astimezone(timezone.utc)
    for m, x in enumerate(mw):
        je.setdefault((s + timedelta(minutes=m)).astimezone(TZ).date(), []).append(x)
    out = {}
    for d, xs in je.items():
        da = [m for m, x in enumerate(xs) if x is not None and x > 0]
        if not da:
            continue
        kurve = xs[da[0]:da[-1] + 1]; rand = IST_RAND_ANTEIL * max(x for x in kurve if x is not None)
        if kurve[0] <= rand and kurve[-1] <= rand and None not in kurve:
            out[d] = sum(max(0.0, x) for x in kurve) / 60000.0
    return out, "%s -- Tagesmenge aus der Leistung, %d ganze Tage" % (i, len(out))


def tabelle_tag(ab, bis, runner):
    """Je Tag ab..bis (Ortsdaten, bis einschliesslich) -> {datum: zeile}. Die Prognose fuer den Tag d stammt vom Vortag."""
    start = datetime(ab.year, ab.month, ab.day, tzinfo=TZ) - timedelta(days=3)
    stop = datetime(bis.year, bis.month, bis.day, tzinfo=TZ) + timedelta(days=1, hours=1)
    info = []
    if ist_fehlt():   # IST_AUS_LEISTUNG_V1
        ist, i = ist_aus_leistung(start, stop, runner); info.append(i)
    else:
        ist_r, i = reihe(IST, start, stop, runner, ENERGIE); info.append(i)
        ist = tag_max(ist_r)
        weg = {d for d, v in ist.items() if v > IST_GESAMT_KWH}
        if weg:   # GESAMT_TAG_V1: ein Gesamtzaehler steht in der Rolle -- diese Tage zaehlt die Leistung
            ist = {d: v for d, v in ist.items() if d not in weg}
            info.append("%s: %d Tage ueber %.0f kWh, das ist ein Gesamtzaehler" % (IST, len(weg), IST_GESAMT_KWH))
            if not PV_LEISTUNG.startswith("rolle_fehlt_"):
                try:
                    aus, i = ist_aus_leistung(start, stop, runner); info.append(i)
                    ist.update({d: v for d, v in aus.items() if d in weg})
                except RuntimeError as e:
                    info.append("%s -- ohne Ersatz aus der Leistung" % e)
    zs = []
    for eid in ZAEHLER:
        try:
            r, i = reihe(eid, start, stop, runner, ENERGIE); info.append(i); zs.append(tag_max(r))
        except RuntimeError as e:
            info.append("%s -- ohne Gegenprobe" % e); zs = None
            break
    def quelle(eids):   # -> Liste der Reihen oder None (eine fehlt ganz)
        try:
            rs = [reihe(x, start, stop, runner, ENERGIE) for x in eids]
        except RuntimeError as e:
            info.append("%s -- diese Quelle fehlt" % e)
            return None
        info.extend(i for _, i in rs)
        return [r for r, _ in rs]
    # je Tag die Summe A+B+C, die auch PV_HEUTE liest; fehlt sie an einem Tag, die drei Dach-Prognosen (Stand je Dach, dann Summe)
    q_heute = (quelle((PROG_HEUTE,)), quelle(PROG_HEUTE_DAECHER))
    q_morgen = (quelle((PROG_MORGEN,)), quelle(PROG_MORGEN_DAECHER))
    n_quelle = {"Summe": 0, "Daecher": 0}

    def stand_summe(rs, tag, stunde):
        if not rs:
            return None
        xs = [stand_um(r, tag, stunde) for r in rs]
        return None if any(x is None for x in xs) else sum(xs)

    def prognose(qs, tag, stunde):
        for name, rs in zip(("Summe", "Daecher"), qs):
            v = stand_summe(rs, tag, stunde)
            if v is not None:
                n_quelle[name] += 1
                return v
        return None
    try:
        fr, i = reihe(FAKTOR, start, stop, runner, None); info.append(i)
    except RuntimeError as e:
        fr = {}; info.append("%s -- ohne Faktor" % e)
    out = {}
    d = ab
    while d <= bis:
        y = d - timedelta(days=1)
        z = {"datum": d.isoformat(), "ist_kwh": ist.get(d),
             "zaehler_kwh": (sum(z_[d] for z_ in zs) if zs and all(d in z_ for z_ in zs) else None),
             "prog_heute_kwh": prognose(q_heute, d, 6), "prog_morgen_kwh": prognose(q_morgen, y, 18),
             "f7": stand_vor(fr, datetime(y.year, y.month, y.day, 18, 0, tzinfo=TZ)) if fr else None}
        if z["ist_kwh"] is not None:
            out[d.isoformat()] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in z.items()}
        d += timedelta(days=1)
    info.append("Prognose-Staende: aus der Summe %d, aus den drei Daechern %d" % (n_quelle["Summe"], n_quelle["Daecher"]))
    return out, info


def prognose_quelle():
    """PROGNOSE_PLAENE_V1: woher die Plan-Seite von stunde.csv kommt. Der Schalter PROGNOSE_QUELLE; im Schatten der App (ES_SCHATTEN=1 setzt
    nur die App -- dort gibt es kein Influx) immer "plaene". Ein unbekannter Wert ist ein Fehler (nie still Influx)."""
    if PROGNOSE_QUELLE not in PROGNOSE_QUELLEN:
        raise ValueError("PROGNOSE_QUELLE %r unbekannt (erlaubt: %s)" % (PROGNOSE_QUELLE, ", ".join(PROGNOSE_QUELLEN)))
    return "plaene" if os.environ.get("ES_SCHATTEN") == "1" else PROGNOSE_QUELLE


def _prog_bereich(ab, bis):
    start = datetime(ab.year, ab.month, ab.day, tzinfo=TZ).astimezone(timezone.utc)
    stop = (datetime(bis.year, bis.month, bis.day, tzinfo=TZ) + timedelta(days=1)).astimezone(timezone.utc)
    return start, stop


def prognose_sammeln(plaene, ordner, jetzt, schreiben=True):
    """PROGNOSE_PLAENE_V1: Plan-Dateien des Verteilers (plan_JJJJMMTT_HHMM.json mit zeiten und reihen) -> Speicher ordner/prognose_plan.csv:
    je Viertel t und Vorlauf i (= Platz des Viertels im Plan; so schreibt der Verteiler den Tag vorlauf in den Bucket, vt_04 prognose_zeilen)
    die Felder pv, haushalt, wp_el -- nur die Vorlaeufe, die stunde.csv braucht. Regel wie im Bucket: gleicher Zeitpunkt und gleicher Vorlauf
    sind derselbe Punkt, der spaeter geschriebene Plan gilt (Name der Datei = Stempel des Laufs). Der Verteiler behaelt nur seine letzten 200
    Plaene (~2 Tage); der Speicher traegt die Werte von Nacht zu Nacht weiter und vergisst nach PROG_SPEICHER_TAGE.
    -> (speicher {(epoch s, vorlauf): {pv, haushalt, wp_el, plan}}, Info). Eine unlesbare Plan-Datei wird gezaehlt, nie ein Abbruch;
    ein unlesbarer Speicher wirft (der Aufrufer zeigt den Fehler)."""
    ps = os.path.join(ordner, PROG_SPEICHER)
    sp = {}
    for z in csv_lesen(ps, PROG_SPEICHER_KOPF):
        try:
            sp[(int(z["zeit"]), int(z["vorlauf"]))] = {"pv": zahl(z.get("pv")), "haushalt": zahl(z.get("haushalt")), "wp_el": zahl(z.get("wp_el")), "plan": z.get("plan") or ""}
        except (TypeError, ValueError):
            continue
    tags = set(k + j for k in VORLAEUFE for j in range(4))
    n_dat = n_kaputt = n_neu = 0
    for pf in sorted(glob.glob(os.path.join(plaene, "plan_*.json"))):
        st = os.path.basename(pf)[5:-5]
        if len(st) != 13 or not (st[:8] + st[9:]).isdigit():
            continue
        try:
            with open(pf) as fh:
                d = json.load(fh)
            zt = [datetime.fromisoformat(x) for x in d["zeiten"]]
            r = d["reihen"]
            if (d.get("attr") or {}).get("waerme_weg"):   # WAERME_WEG_V1: die Waermepumpe ist dort unbekannt, nicht aus
                r = dict(r, wp_el=None)
            if any(t.tzinfo is None for t in zt):
                raise ValueError("Zeit ohne Zone")
        except Exception:
            n_kaputt += 1   # z. B. die eben geschriebene Datei eines laufenden Verteilers -- die naechste Nacht liest sie
            continue
        n_dat += 1
        for i in tags:
            if i >= len(zt):
                continue
            key = (int(zt[i].timestamp()), i)
            alt = sp.get(key)
            if alt is not None and alt["plan"] > st:
                continue   # ein spaeterer Plan steht schon
            w = {"plan": st}
            for f in PROG_FELDER:
                v = r.get(f)
                w[f] = round(float(v[i]), 4) if isinstance(v, list) and i < len(v) and zahl(v[i]) is not None else None
            if alt is None or alt != w:
                n_neu += 1
            sp[key] = w
    grenze = int((jetzt - timedelta(days=PROG_SPEICHER_TAGE)).timestamp())
    sp = {k: v for k, v in sp.items() if k[0] >= grenze}
    if schreiben:
        os.makedirs(ordner, exist_ok=True)
        csv_schreiben(ps, PROG_SPEICHER_KOPF, [dict(sp[k], zeit=k[0], vorlauf=k[1]) for k in sorted(sp)])
    return sp, "Plan-Speicher: %d Plan-Dateien gelesen%s, %d Punkte neu, %d im Speicher" % (n_dat, (", %d unlesbar" % n_kaputt) if n_kaputt else "", n_neu, len(sp))


def _prog_roh_speicher(sp, start, stop):
    """Speicher -> dieselbe Form wie die Antwort des Buckets: {(Zeit UTC, vorlauf, feld): wert} fuer start <= Zeit < stop"""
    a, b = int(start.timestamp()), int(stop.timestamp())
    roh = {}
    for (t, vl), w in sp.items():
        if a <= t < b:
            for f in PROG_FELDER:
                if w.get(f) is not None:
                    roh[(datetime.fromtimestamp(t, timezone.utc), vl, f)] = w[f]
    return roh


def _prog_roh_influx(start, stop, runner):
    tags = sorted({k + j for k in VORLAEUFE for j in range(4)})
    flt = " or ".join('r.vorlauf == "%d"' % t for t in tags)
    flux = ('from(bucket: "%s")\n  |> range(start: %s, stop: %s)\n'
            '  |> filter(fn: (r) => r._measurement == "plan" and (r._field == "pv" or r._field == "haushalt" or r._field == "wp_el"))\n'
            '  |> filter(fn: (r) => %s)\n  |> keep(columns: ["_time", "_value", "_field", "vorlauf"])\n' % (PROGNOSE_BUCKET, iso_z(start), iso_z(stop), flt))
    roh = {}
    for d in zeilen(runner(flux)):
        v = zahl(d.get("_value")); vl = d.get("vorlauf")
        if v is None or vl is None:
            continue
        t = datetime.fromisoformat(d["_time"].replace("Z", "+00:00"))
        roh[(t, int(vl), d.get("_field"))] = v
    return roh


def prognose_vergleich(plan_i, plan_s):
    """Schattenvergleich der Plan-Seite: Bucket (plan_i) gegen Speicher (plan_s), je (Stunde, Vorlauf, Groesse).
    -> (urteil GLEICH|TEILMENGE|ANDERS, Text). TEILMENGE: kein Wert anders, aber Paare nur im Bucket (der Speicher ist noch jung);
    ANDERS: ein Wert weicht ab oder ein Paar steht nur im Speicher (ein Plan, den der Bucket nicht bekam)."""
    gleich = anders = nur_i = nur_s = 0
    bsp = ""
    for key in set(plan_i) | set(plan_s):
        a, b = plan_i.get(key) or {}, plan_s.get(key) or {}
        for n in ("pv", "haus", "wp"):
            x, y = a.get(n), b.get(n)
            if x is None and y is None:
                continue
            if y is None:
                nur_i += 1
            elif x is None:
                nur_s += 1
                bsp = bsp or "%s Vorlauf %s %s nur im Speicher" % (key[0], key[1], n)
            elif abs(x - y) > 1e-6:
                anders += 1
                bsp = bsp or "%s Vorlauf %s %s Bucket %s Speicher %s" % (key[0], key[1], n, x, y)
            else:
                gleich += 1
    urteil = "ANDERS" if (anders or nur_s) else ("TEILMENGE" if nur_i else "GLEICH")
    return urteil, "%s: gleich %d . anders %d . nur Bucket %d . nur Speicher %d%s" % (urteil, gleich, anders, nur_i, nur_s, (" . " + bsp) if bsp else "")


def prognose_stunden(ab, bis, runner, speicher=None):
    """Plan-Seite von stunde.csv: je Stunde H und Vorlauf k (Viertel voraus bis zum Stundenbeginn) die Summe der vier Viertel, die der Lauf
    k Viertel vor H fuer die Viertel von H plante (Viertel j mit Tag vorlauf = k + j). -> {(stunde_iso, k): {pv, haus, wp}}.
    speicher None: aus dem Bucket prognose (wie V6); sonst aus dem Speicher von prognose_sammeln (PROGNOSE_PLAENE_V1) -- runner ungefragt."""
    start, stop = _prog_bereich(ab, bis)
    roh = _prog_roh_influx(start, stop, runner) if speicher is None else _prog_roh_speicher(speicher, start, stop)
    feld = {"pv": "pv", "haushalt": "haus", "wp_el": "wp"}
    out = {}
    h = start
    while h < stop:
        for k in VORLAEUFE:
            w = {}
            for f, n in feld.items():
                xs = [roh.get((h + timedelta(minutes=15 * j), k + j, f)) for j in range(4)]
                if all(x is not None for x in xs):
                    w[n] = round(sum(xs), 4)
            if w:
                out[(h.astimezone(TZ).isoformat(), k)] = w
        h += timedelta(hours=1)   # in UTC: die Umstellung (25 h am 25.10.) zaehlt jede Stunde einmal
    return out


def minuten(eid, start, stop, runner, einheiten):
    """Leistung je Minute [start, stop) -> (Liste W oder None, Info). HA schreibt nur bei Aenderung: ein Wert gilt bis zum naechsten
    (Minuten-Letzter; aggregateWindow stempelt das Fensterende, das Fenster [e - 1 min, e) ist die Minute davor). Der Stand vor start
    kommt aus HALTE_VORLAUF davor; Minuten vor dem ersten Punkt bleiben None. Keine Punkte -> Ausnahme (reihe)."""
    r, info = reihe(eid, start - HALTE_VORLAUF, stop, runner, einheiten, "1m", "last")
    pts = sorted(r.items())
    s = start.astimezone(timezone.utc)
    n = int(round((stop.astimezone(timezone.utc) - s).total_seconds() / 60.0))   # in UTC: am 25.10. hat der Tag 1500 Minuten
    out = [None] * n
    j = 0; cur = None; t_cur = None
    for m in range(n):
        ende = s + timedelta(minutes=m + 1)
        while j < len(pts) and pts[j][0] <= ende:
            cur = pts[j][1]; t_cur = pts[j][0]; j += 1
        if cur is not None and abs(cur) > HALTE_AKTIV_W and ende - t_cur > HALTE_AKTIV_MAX:
            out[m] = None   # ein aktiver Wert ohne Aenderung seit 90 min: die Quelle steht, nicht die Anlage
        else:
            out[m] = cur
    return out, info


def abgabe_abziehen(pv, ab):
    """PV_OHNE_ZUSATZAKKU_V1 (V8): je Minute PV = max(0, pv - Abgabe), Abgabe = max(0, ab); pv None bleibt None, ab None (tot) laesst pv roh."""
    if ab is None:
        return list(pv)
    return [x if x is None or a is None or a <= 0 else max(0.0, x - a) for x, a in zip(pv, ab)]


def ist_stunden(ab, bis, runner):
    """Ist je Stunde (kWh) aus den Leistungen, zeitgewichtet ueber die Minuten -> {stunde_iso: {pv, haus, wp}}, Info.
    Eine Stunde zaehlt nur mit allen 60 Minuten bekannt."""
    start = datetime(ab.year, ab.month, ab.day, tzinfo=TZ)
    stop = datetime(bis.year, bis.month, bis.day, tzinfo=TZ) + timedelta(days=1)
    s = start.astimezone(timezone.utc)
    out = {}; info = []
    for eid, n in ((PV_LEISTUNG, "pv"), (HAUS_LEISTUNG, "haus"), (WP_LEISTUNG, "wp")):
        if _ohne_spalte(n):   # LERNER_DING_V1: kein Ding, keine Spalte, keine Frage
            continue
        try:
            mw, i = minuten(eid, start, stop, runner, LEISTUNG); info.append(i)
        except RuntimeError as e:
            info.append("%s -- Spalte leer" % e)
            continue
        if n == "pv" and PV_OHNE_ZUSATZAKKU and D2_ABGABE:   # PV_OHNE_ZUSATZAKKU_V1: die Abgabe des Zusatzakkus ist keine PV
            try:
                ab, i2 = minuten(D2_ABGABE, start, stop, runner, LEISTUNG); info.append(i2)
            except RuntimeError as e:
                ab = None; info.append("%s -- PV ohne Abzug des Zusatzakkus" % e)
            mw = abgabe_abziehen(mw, ab)
        for h0 in range(0, len(mw) - 59, 60):
            xs = mw[h0:h0 + 60]
            if all(x is not None for x in xs):
                h = (s + timedelta(minutes=h0)).astimezone(TZ)
                out.setdefault(h.isoformat(), {})[n] = round(sum(max(0.0, x) for x in xs) / 60.0 / 1000.0, 4)
    return out, info


def _tag_oder_neu(ab, bis, runner, tag):
    """KALTSTART_LERNEN_V1: tabelle_tag; ein Standort ohne einen Tag in tag.csv, dessen PV-Ist-Reihe keinen Punkt hat, ist neu -> keine Tage,
    ZU WENIG in der Info (pv_band sagt dann selbst ZU WENIG). Mit Bestand oder bei jedem anderen Fehler: wirft wie vorher."""
    try:
        return tabelle_tag(ab, bis, runner)
    except RuntimeError as e:
        if tag or str(e) != "%s: keine Punkte" % (PV_LEISTUNG if ist_fehlt() else IST):
            raise
        return {}, ["tag.csv: ZU WENIG: %s -- neuer Standort, noch kein Tag" % e]


def tabelle_nachziehen(ab, bis, runner, ordner, plaene=None, jetzt=None):
    """tag.csv und stunde.csv fuer ab..bis neu rechnen und mit dem Bestand zusammenfuehren (Schluessel datum bzw. stunde+vorlauf).
    PROGNOSE_PLAENE_V1: mit plaene (Ordner der Plan-Dateien) fuellt jeder Lauf den Plan-Speicher; Quelle "plaene": die Plan-Seite kommt aus
    ihm, kein Influx; Quelle "influx": wie V6 aus dem Bucket, der Speicher laeuft im Schatten mit und wird verglichen (nur Info und
    prognose_vergleich.txt -- ein Fehler dort aendert weder stunde.csv noch den Status). Ohne plaene: genau V6."""
    os.makedirs(ordner, exist_ok=True)
    pt = os.path.join(ordner, "tag.csv"); ps = os.path.join(ordner, "stunde.csv")
    tag = {z["datum"]: z for z in csv_lesen(pt, TAG_KOPF)}
    neu, info = ({}, ["tag.csv: AUS: ohne pv an diesem Standort (Platz leer) -- ruht"]) if _ohne("pv") else _tag_oder_neu(ab, bis, runner, tag)   # LERNER_DING_V1, KALTSTART_LERNEN_V1
    tag.update(neu)
    csv_schreiben(pt, TAG_KOPF, [tag[k] for k in sorted(tag)])
    st = {(z["stunde"], z["vorlauf"]): z for z in csv_lesen(ps, STUNDE_KOPF)}
    n_st = 0
    try:
        quelle = prognose_quelle()
        sp = None
        if plaene is not None:
            try:
                sp, i3 = prognose_sammeln(plaene, ordner, jetzt or datetime.now(TZ))
                info.append(i3)
            except Exception as e:
                if quelle == "plaene":
                    raise
                info.append(("Plan-Speicher: FEHLER %s: %s -- stunde.csv unberuehrt aus dem Bucket" % (type(e).__name__, e))[:200])
        if quelle == "plaene":
            if sp is None:
                raise RuntimeError("Quelle plaene ohne Ordner der Plan-Dateien")
            plan = prognose_stunden(ab, bis, runner, speicher=sp)
        else:
            plan = prognose_stunden(ab, bis, runner)
            if sp is not None:
                try:
                    urteil, vt = prognose_vergleich(plan, prognose_stunden(ab, bis, runner, speicher=sp))
                    info.append("Plan-Speicher gegen Bucket %s..%s %s" % (ab, bis, vt))
                    pv_ = os.path.join(ordner, PROG_VERGLEICH)
                    alt_ = []
                    if os.path.exists(pv_):
                        with open(pv_, errors="replace") as fh:   # ein kaputtes Byte macht die Datei nicht fuer immer unlesbar
                            alt_ = [x for x in fh.read().splitlines() if x.strip()]
                    alt_.append("%s %s..%s %s" % ((jetzt or datetime.now(TZ)).isoformat(timespec="seconds"), ab, bis, vt))
                    with open(pv_ + ".tmp", "w") as fh:   # gekappt und atomar: die Datei waechst nicht ohne Ende
                        fh.write("\n".join(alt_[-PROG_VERGLEICH_ZEILEN:]) + "\n")
                    os.replace(pv_ + ".tmp", pv_)
                except Exception as e:
                    info.append(("Plan-Speicher gegen Bucket: FEHLER %s: %s" % (type(e).__name__, e))[:200])
        if plan:   # Ist nur, wo der Bucket Plaene hat (er haelt 90 Tage) -- spart beim ersten Lauf ein Jahr Leistungsreihen
            p0 = min(datetime.fromisoformat(h) for h, _ in plan).date()
            ist, i2 = ist_stunden(max(ab, p0), bis, runner); info.extend(i2)
        else:
            ist = {}; info.append("%s ohne Plan %s..%s -- Ist nicht gelesen" % ("Bucket %s" % PROGNOSE_BUCKET if quelle == "influx" else "Plan-Speicher", ab, bis))
        for (h, k), w in plan.items():
            z = {"stunde": h, "vorlauf": str(k), "pv_plan": w.get("pv"), "haus_plan": w.get("haus"), "wp_plan": w.get("wp")}
            iw = ist.get(h, {})
            z.update({"pv_ist": iw.get("pv"), "haus_ist": iw.get("haus"), "wp_ist": iw.get("wp")})
            st[(h, str(k))] = z; n_st += 1
        csv_schreiben(ps, STUNDE_KOPF, [st[k] for k in sorted(st)])
        info.append("stunde.csv: %d Stunden x Vorlauf neu, %d gesamt" % (n_st, len(st)))
        st_status = "OK"
    except Exception as e:   # tag.csv ist schon geschrieben: die Lerner laufen weiter, der Lauf zeigt den Fehler
        st_status = ("FEHLER: %s: %s" % (type(e).__name__, e))[:160]
        info.append("stunde.csv: %s -- nur tag.csv" % st_status)
    return {"tag": len(tag), "neu": len(neu), "stunde": len(st), "info": info, "stunde_status": st_status}


# ---------------------------------------------------------------- 2 Lerner
def quantil(xs, p):
    xs = sorted(xs)
    k = (len(xs) - 1) * p
    f = int(math.floor(k)); c = min(f + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)


def drittel(xs):
    xs = sorted(xs); n = len(xs); a, b = n // 3, n - n // 3
    return [statistics.mean(xs[:a]), statistics.mean(xs[a:b]), statistics.mean(xs[b:])]


def crps3(punkte, y):
    """CRPS einer gleich gewichteten Verteilung aus Punkten gegen die Beobachtung y (kleiner = besser)."""
    n = len(punkte); w = 1.0 / n
    a = sum(w * abs(p - y) for p in punkte)
    b = sum(w * w * abs(p - q) for p in punkte for q in punkte)
    return a - 0.5 * b


MONATSMITTE = (15, 46, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349)   # Tag im Jahr des 15.


def abstand_tage(a, b):
    """Kreisabstand zweier Tage im Jahr (1..366) in Tagen."""
    x = abs(a - b) % 365
    return min(x, 365 - x)


def klar_monat(tage):
    """Klarhimmel je Monat (kWh am Tag): p95 der Ist-Tage im Fenster Monatsmitte +/- 30 Tage; fehlende Monate vom Nachbarn."""
    werte = []
    for m in range(12):
        xs = [z["ist"] for z in tage if abstand_tage(z["d"].timetuple().tm_yday, MONATSMITTE[m]) <= 30]
        werte.append(quantil(xs, 0.95) if len(xs) >= 5 else None)
    for _ in range(12):
        for m in range(12):
            if werte[m] is None:
                nb = [werte[(m - 1) % 12], werte[(m + 1) % 12]]
                nb = [x for x in nb if x is not None]
                if nb:
                    werte[m] = statistics.mean(nb)
    return [round(x, 2) if x is not None else None for x in werte]


def klar_am(klar, d):
    """Klarhimmel am Tag d: linear zwischen den beiden naechsten Monatsmitten (ueber den Jahreswechsel im Kreis)."""
    t = d.timetuple().tm_yday
    for m in range(12):
        a, b = MONATSMITTE[m], MONATSMITTE[(m + 1) % 12] + (365 if m == 11 else 0)
        tt = t + (365 if (m == 11 and t < MONATSMITTE[0]) else 0)
        if a <= tt < b:
            x = (tt - a) / float(b - a); va, vb = klar[m], klar[(m + 1) % 12]
            if va is None or vb is None:
                return va if vb is None else vb
            return va + (vb - va) * x
    return klar[0]


def band_klassen(paare, grenzen):
    """paare [(k, r)] -> je Klasse (k <= grenze) die Drittel-Mittel; None, wenn eine Klasse zu klein ist."""
    out = []
    for gi in range(len(grenzen) + 1):
        lo = grenzen[gi - 1] if gi > 0 else -1e9; hi = grenzen[gi] if gi < len(grenzen) else 1e9
        rs = [r for k, r in paare if lo < k <= hi]
        if len(rs) < BAND_MIN_JE_KLASSE:
            return None
        f = [min(FAKTOR_GRENZEN[1], max(FAKTOR_GRENZEN[0], x)) for x in drittel(rs)]
        m = sum(f) / len(f)
        if m > MITTEL_MAX:   # das gepruefte Band ist das, mit dem der Verteiler rechnet (band_tage deckelt genauso)
            f = [max(FAKTOR_GRENZEN[0], x * MITTEL_MAX / m) for x in f]
        out.append({"faktoren": [round(x, 3) for x in f], "n": len(rs), "mittel_roh": round(m, 3)})
    return out


def band_faktoren(band, k):
    gr = band.get("k_grenzen") or []
    for gi, g in enumerate(gr):
        if k <= g:
            return band["klassen"][gi]["faktoren"]
    return band["klassen"][len(gr)]["faktoren"]


def band_status(crps_band, crps_plan):
    """OK erst, wenn das Band die Regel 'der Plan stimmt' um BAND_MARGE schlaegt (sonst flattert der Status Nacht fuer Nacht)."""
    if crps_band < (1.0 - BAND_MARGE) * crps_plan:
        return "OK"
    return "SCHWACH: Band nicht %d %% besser als 'der Plan stimmt' (CRPS %.3f gegen %.3f)" % (round(100 * BAND_MARGE), crps_band, crps_plan)


# FAKTOR_EIGEN_V1 (22.12.2026): ein Haus ohne die HA-Vorlage pv.faktor_7t (anlage.json ohne_vorlage) hat nie eine Reihe f7 -- jeder Tag fiel aus dem
# PV-Band, es lernte dort nie. Der Faktor des Vorabends kommt dann aus tag.csv selbst, nach der Regel, mit der auch die App ihn fuehrt
# (basis/pv_faktor.py): Summe Ist / Summe Prognose der letzten 7 vollen Tage, hoechstens 1, unter 3 Tagen 1.
# Er rechnet mit derselben Tages-Prognose, durch die das Band teilt; springt die App in ihrem Faktor (andere Module, Ausfall), weicht er ein paar Tage ab.
# Wo die Vorlage lebt, bleibt alles wie es war (fehlt dort f7, faellt der Tag weg).
def faktor_eigen():
    """FAKTOR_EIGEN_V1: -> None (die Vorlage lebt hier oder der Standort ist unlesbar), 'roh' oder das Modul basis.pv_faktor"""
    try:
        if "pv.faktor_7t" not in basis_anlage.ohne_vorlage():
            return None
    except Exception:
        return None
    if ist_fehlt():   # ohne Tageszaehler fuehrt auch die App keinen Faktor (start.py pv_faktor_standort): der Plan rechnet roh
        return "roh"
    from basis import pv_faktor   # fehlt das Modul im Paket, ist das ein FEHLER des Lerners, nie still roh
    return pv_faktor


def faktor_vorabend(tab, tag, regel):
    """FAKTOR_EIGEN_V1: tab = {date: (Ist, Prognose vom Vortag)} -> der Faktor, der am Vorabend von tag galt (nur Tage davor); nie 0, das hiesse Ausfall"""
    if regel == "roh":
        return 1.0
    abend = tag - timedelta(days=1)
    L = [tab[d] for d in sorted(tab) if abend - timedelta(days=regel.ALT_TAGE) <= d < abend and tab[d][1] >= regel.PROG_MIN_KWH][-regel.TAGE:]
    sp = sum(p for _, p in L)
    return max(0.0001, min(1.0, sum(i for i, _ in L) / sp)) if len(L) >= regel.MIN_TAGE and sp > 0 else 1.0


def lerne_pv_band(ordner, jetzt):
    """PV_BAND_V1: aus tag.csv -> Block (siehe Kopf). Wirft nie."""
    blk = {"version": "PV_BAND_V1", "stand": jetzt.isoformat(timespec="seconds"), "quelle": "%s / (%s x %s)" % (IST, PROG_MORGEN, FAKTOR)}
    try:
        tage = []
        raus = 0; unpl = 0
        zeilen_ = csv_lesen(os.path.join(ordner, "tag.csv"), TAG_KOPF)
        regel = faktor_eigen()
        tab = {date.fromisoformat(z["datum"]): (zahl(z["ist_kwh"]), zahl(z["prog_morgen_kwh"])) for z in zeilen_} if regel else {}
        tab = {d: x for d, x in tab.items() if None not in x}
        if regel:
            blk["quelle"] = "%s / (%s%s)" % (PV_LEISTUNG if ist_fehlt() else IST, PROG_MORGEN, "" if regel == "roh" else " x Faktor aus tag.csv")
        for z in zeilen_:
            ist = zahl(z["ist_kwh"]); pm = zahl(z["prog_morgen_kwh"]); f7 = zahl(z["f7"]); zs = zahl(z["zaehler_kwh"])
            if f7 is None and regel:
                f7 = faktor_vorabend(tab, date.fromisoformat(z["datum"]), regel)
            if ist is None or pm is None or f7 is None:
                continue
            if zs is not None and zs > 1.0 and abs(ist / zs - 1.0) > 0.05:
                raus += 1
                continue
            plan = pm * (1.0 if f7 <= 0 else min(1.0, max(0.2, f7)))   # wie PV_FAKTOR_V1: <= 0 (der Sensor meldet -1 bei Ausfall) -> roh
            if plan < PROG_MIN_KWH:
                continue
            if ist / plan > FAKTOR_GRENZEN[1]:
                unpl += 1
                continue
            tage.append({"d": date.fromisoformat(z["datum"]), "ist": ist, "plan": plan, "r": ist / plan})
        blk["n"] = len(tage); blk["raus_gegenprobe"] = raus; blk["raus_unplausibel"] = unpl
        if len(tage) < BAND_MIN_TAGE:
            blk["status"] = "ZU WENIG: %d Tage (mindestens %d)" % (len(tage), BAND_MIN_TAGE)
            return blk
        tage.sort(key=lambda z: z["d"])
        klar = klar_monat(tage)
        for z in tage:
            kl = klar_am(klar, z["d"])
            z["k"] = z["plan"] / kl if kl else 1.0
        n_test = max(10, len(tage) // 3)
        lern, test = tage[:-n_test], tage[-n_test:]

        def kandidaten(menge):
            ks = sorted(z["k"] for z in menge)
            gr = [round(quantil(ks, 1 / 3.0), 3), round(quantil(ks, 2 / 3.0), 3)]
            out = {"unbedingt": ([], band_klassen([(z["k"], z["r"]) for z in menge], []))}
            kb = band_klassen([(z["k"], z["r"]) for z in menge], gr)
            if kb is not None:
                out["bedingt"] = (gr, kb)
            return out
        cr = {}
        for name, (gr, kl_) in kandidaten(lern).items():
            if kl_ is None:
                continue
            b_ = {"k_grenzen": gr, "klassen": kl_}
            cr[name] = statistics.mean(crps3(band_faktoren(b_, z["k"]), z["r"]) for z in test)
        cr["plan"] = statistics.mean(abs(1.0 - z["r"]) for z in test)
        wahl = min((k for k in cr if k != "plan"), key=lambda k: cr[k])
        alle = kandidaten(tage)
        if wahl not in alle:
            wahl = "unbedingt"
        gr, kl_ = alle[wahl]
        blk.update({"methode": wahl, "k_grenzen": gr, "klassen": kl_, "klar_kwh_monat": klar,
                    "pruefung": {"n_test": n_test, "crps": {k: round(v, 4) for k, v in cr.items()}},
                    "von": tage[0]["d"].isoformat(), "bis": tage[-1]["d"].isoformat()})
        blk["status"] = band_status(cr[wahl], cr["plan"])
        return blk
    except Exception as e:
        blk["status"] = ("FEHLER: %s: %s" % (type(e).__name__, e))[:160]
        return blk


LERNER = (("pv_band", lerne_pv_band),)   # erweitern: (name, funktion(ordner, jetzt) -> Block mit status)


def modell_schreiben(bloecke, pfad):
    alt = {}
    if os.path.exists(pfad):
        try:
            with open(pfad) as fh:
                alt = json.load(fh)
        except Exception:
            alt = {}
    alt.update(bloecke)
    alt["version"] = VERSION
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    tmp = pfad + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(alt, fh, indent=1, sort_keys=True)
    os.replace(tmp, pfad)


# ---------------------------------------------------------------- 3 Rueckblick
def lade_verteiler(pfad):
    """Den Verteiler in einen eigenen Namensraum laden (wie ein Import, main laeuft nicht)."""
    g = {"__file__": os.path.realpath(pfad), "__name__": "lernen_verteiler"}
    with open(pfad, encoding="utf-8") as fh:
        exec(compile(fh.read(), pfad, "exec"), g)
    g["_P_CODE"] = copy.deepcopy(g["P"])   # V2: die Code-P des Verteilers, bevor ein Mitschnitt sie ueberlagert
    return g


def mitschnitt_am(eingang, d):
    """Der frueheste Mitschnitt des Tages d zwischen 00:00 und 01:00 (Dateiname E_YYYYmmdd_HHMMSS) oder None. Einer ohne die Werte der Heizung (WAERME_WEG_V1) zaehlt
    nicht: dort gibt es keine Waermepumpe, und der Vergleich mit dem Tag, wie er war, misst nichts."""
    for p in sorted(glob.glob(os.path.join(eingang, "E_%s_00*.pkl.gz" % d.strftime("%Y%m%d")))):
        try:
            with gzip.open(p, "rb") as fh:
                if (pickle.load(fh).get("E") or {}).get("waerme_weg"):
                    continue
        except Exception:   # unlesbar: rueckschau sagt es
            pass
        return p
    return None


def plan_am(plaene, d):
    """Der frueheste Plan des Tages d zwischen 00:00 und 01:00 oder None; einer ohne die Werte der Heizung zaehlt nicht, wie bei mitschnitt_am"""
    for p in sorted(glob.glob(os.path.join(plaene, "plan_%s_00*.json" % d.strftime("%Y%m%d")))):
        try:
            with open(p) as fh:
                if (json.load(fh).get("attr") or {}).get("waerme_weg"):
                    continue
        except Exception:   # unlesbar: wer ihn liest, sagt es
            pass
        return p
    return None


def guete(stunden, d, k, plan, ist):
    """MAE und Bias (Plan - Ist, kWh je Stunde) am Tag d fuer Vorlauf k, nur Stunden mit Plan oder Ist > 0,05 kWh."""
    xs = []
    for z in stunden:
        if z["vorlauf"] != str(k) or not z["stunde"].startswith(d.isoformat()):
            continue
        a, b = zahl(z[plan]), zahl(z[ist])
        if a is None or b is None or (a < 0.05 and b < 0.05):
            continue
        xs.append(a - b)
    if not xs:
        return None, None
    return round(statistics.mean(abs(x) for x in xs), 3), round(statistics.mean(xs), 3)


def viertel_des_tages(d):
    """Die Viertelanfaenge (UTC) des Ortstags d: 92, 96 oder 100."""
    s = datetime(d.year, d.month, d.day, tzinfo=TZ).astimezone(timezone.utc)
    e = (datetime(d.year, d.month, d.day, tzinfo=TZ) + timedelta(days=1)).astimezone(timezone.utc)
    return [s + timedelta(minutes=15 * i) for i in range(int((e - s).total_seconds() // 900))]


def ist_viertel(d, runner, eid, schwelle=None):
    """Viertelmittel (W) einer Leistung am Tag d, zeitgewichtet -> {Viertelanfang UTC: Wert}; mit schwelle -> 0/1. Nur ganz bekannte
    Viertel; keine Punkte (auch nicht im Vorlauf) -> Ausnahme."""
    start = datetime(d.year, d.month, d.day, tzinfo=TZ)
    mw, _ = minuten(eid, start, start + timedelta(days=1), runner, LEISTUNG)
    s = start.astimezone(timezone.utc); out = {}
    for q0 in range(0, len(mw) - 14, 15):
        xs = mw[q0:q0 + 15]
        if all(x is not None for x in xs):
            v = sum(xs) / 15.0
            out[s + timedelta(minutes=q0)] = int(v > schwelle) if schwelle is not None else v
    return out


def rueckschau(g, pfad, d, pv_h, haus_h, wp_ist):
    """Mitschnitt des Tagesanfangs mit dem Ist von Tag d: PV und Haushalt der Stunden von d gemessen (Zuschlaege, Erwartung und
    Buchungen fuer d auf 0 -- das Gemessene enthaelt sie). B = optimiere (mit dem Wissen von heute), A = derselbe Tag mit der WP,
    wie sie lief (wp_fix), danach wie B. -> dict."""
    with gzip.open(pfad, "rb") as fh:
        snap = pickle.load(fh)
    P = g["P"]; P.clear(); P.update(copy.deepcopy(g.get("_P_CODE") or {})); P.update(copy.deepcopy(snap["P"]))   # V2: Code-P, darauf die des Laufs
    for a_, n_ in (g.get("P_UMBENANNT") or {}).items():   # V2: der Wert des alten Namens gilt, wenn der Mitschnitt den neuen nicht kennt
        if a_ in snap["P"] and n_ not in snap["P"]:
            P[n_] = copy.deepcopy(snap["P"][a_])
    for k, v in (snap.get("schalter") or {}).items():
        if k in g and type(g[k]) is type(v) and k not in ("VERSION", "HOME", "OUTDIR"):
            g[k] = v
    if "MITTE" in g:   # V69: B waehlt nach demselben Mass, mit dem A und B bewertet werden (bewerte) -- sonst kann der Unterschied < 0 werden
        g["MITTE"] = False
    E = copy.deepcopy(snap["E"]); j = snap["jetzt"]
    n_pv = 0
    for i, z in enumerate(E["plan_zeiten"]):
        lz = z.astimezone(TZ)
        if lz.date() != d:
            continue
        h = lz.replace(minute=0, second=0, microsecond=0).isoformat()
        if h in pv_h:
            E["plan_pv_w"][i] = pv_h[h] * 1000.0; n_pv += 1
            if E.get("plan_pv_w_roh") is not None:
                E["plan_pv_w_roh"][i] = pv_h[h] * 1000.0
        if h in haus_h:
            E["plan_last_w"][i] = haus_h[h] * 1000.0
    for k_ in ("zusatz_last", "erwartet_last", "live_last"):
        if isinstance(E.get(k_), dict):
            E[k_] = {t: v for t, v in E[k_].items() if datetime.fromtimestamp(t, TZ).date() != d}
    Eo = copy.deepcopy(E)
    b = g["optimiere"](Eo, j)   # Eo traegt danach den Endwert des Laufs (WEITSICHT) -- beide Plaene werden damit bewertet
    q = b["q"]; N = g["N"]
    fix = [int(x) for x in b["R"]["wp_an"]]
    n_ist = 0
    for i, t in enumerate(q):
        if t.astimezone(TZ).date() == d:
            v = wp_ist.get(t.astimezone(timezone.utc))
            if v is not None:
                fix[i] = int(v); n_ist += 1
    a = g["plane"](copy.deepcopy(E), j, wp_fix=fix)
    s_a = g["bewerte"](Eo, a)[0]; s_b = g["bewerte"](Eo, b)[0]
    if RUECK_GLEICH:   # RUECK_GLEICH_V1 (28.10.2026): B ueber denselben Weg wie A (wp_fix) -- der Anzeige-Weg ist nicht der Optimierer-Weg
        # (Labor 28.10.: derselbe Fahrplan ueber wp_fix kostet in 13 von 22 Mitschnitten mehr, bis 9 EUR -- weniger WP-Strom, eine
        # Holz-Ladung). Mit gleichem Weg misst der Unterschied nur, was die WP anders tat. Widerlegt, wenn A == B (gleicher Fahrplan) != 0.
        s_b = g["bewerte"](Eo, g["plane"](copy.deepcopy(E), j, wp_fix=[int(x) for x in b["R"]["wp_an"]]))[0]
    tag_i = [i for i, t in enumerate(q) if t.astimezone(TZ).date() == d]

    def erster(o):
        x = [i for i in tag_i if o["R"]["wp_an"][i]]
        return q[x[0]].astimezone(TZ).strftime("%H:%M") if x else "-"
    return {"regret_eur": round(s_a - s_b, 3), "rueck_start": erster(b), "ist_start": erster(a),
            "rueck_plan": {q[i].astimezone(timezone.utc): int(b["R"]["wp_an"][i]) for i in tag_i},
            "rueck_wp": round(sum(b["R"]["wp_el"][i] for i in tag_i), 2), "ist_wp_modell": round(sum(a["R"]["wp_el"][i] for i in tag_i), 2),
            "pv_stunden": n_pv, "wp_viertel": n_ist, "viertel_im_plan": len(tag_i)}


def rueckblick(d, ordner, runner, verteiler=VERTEILER, eingang=EINGANG, plaene=PLAENE):
    """Rueckblick fuer Tag d -> Zeile (RUECK_KOPF). Jeder Teil mit eigenem Status; wirft nie."""
    z = {"datum": d.isoformat()}; st = []
    try:
        stunden = csv_lesen(os.path.join(ordner, "stunde.csv"), STUNDE_KOPF)
        z["pv_mae_1h"], z["pv_bias_1h"] = guete(stunden, d, 4, "pv_plan", "pv_ist")
        z["pv_mae_24h"], z["pv_bias_24h"] = guete(stunden, d, 96, "pv_plan", "pv_ist")
        z["haus_mae_1h"], _ = guete(stunden, d, 4, "haus_plan", "haus_ist")
        z["haus_mae_24h"], _ = guete(stunden, d, 96, "haus_plan", "haus_ist")
        st.append("guete OK" if z["pv_mae_1h"] is not None else "guete: keine Stunden")
    except Exception as e:
        st.append(("guete FEHLER %s" % e)[:80])
    vq = viertel_des_tages(d); n_h = len(vq) // 4
    ist = {}
    try:   # das Ist des Tages direkt aus den Leistungen (zeitgewichtet), unabhaengig vom Bucket prognose
        ist, _ = ist_stunden(d, d, runner)
        for n in ("pv", "haus", "wp"):
            xs = [w[n] for w in ist.values() if n in w]
            z["ist_" + n] = round(sum(xs), 1) if len(xs) == n_h else None
    except Exception as e:
        st.append(("ist FEHLER %s" % e)[:80])
    try:
        pf = plan_am(plaene, d)
        if pf is None:
            st.append("plan: keiner 00:xx")
        else:
            with open(pf) as fh:
                p = json.load(fh)
            idx = [i for i, t in enumerate(p["zeiten"]) if datetime.fromisoformat(t).astimezone(TZ).date() == d]
            R = p["reihen"]
            z["plan_pv"] = round(sum(R["pv"][i] for i in idx), 1); z["plan_haus"] = round(sum(R["haushalt"][i] for i in idx), 1)
            z["plan_wp"] = round(sum(R["wp_el"][i] for i in idx), 1)
            st.append("plan %s" % os.path.basename(pf)[5:18])
    except Exception as e:
        st.append(("plan FEHLER %s" % e)[:80])
    try:
        pf = mitschnitt_am(eingang, d)
        if pf is None:
            st.append("rueckschau: kein Mitschnitt 00:xx")
        else:
            pv_h = {h: w["pv"] for h, w in ist.items() if "pv" in w}
            haus_h = {h: w["haus"] for h, w in ist.items() if "haus" in w}
            if len(pv_h) < n_h or len(haus_h) < n_h:
                st.append("rueckschau: Ist nur PV %d / Haus %d von %d Stunden" % (len(pv_h), len(haus_h), n_h))
            else:
                try:
                    wp_ist = ist_viertel(d, runner, WP_LEISTUNG, WP_AN_W)
                except RuntimeError as e:   # keine Punkte, auch nicht im Vorlauf: unbekannt, kein Fehler des Lernkerns
                    wp_ist = None; st.append(("rueckschau: WP-Ist unbekannt (%s)" % e)[:100])
                if wp_ist is not None:
                    n_wp = sum(1 for t in vq if t in wp_ist)
                    if n_wp < len(vq):   # nie aus dem Rueckschau-Plan auffuellen: der Unterschied liefe gegen 0
                        st.append("rueckschau: WP-Ist nur %d von %d Vierteln" % (n_wp, len(vq)))
                    else:
                        g = lade_verteiler(verteiler)
                        r = rueckschau(g, pf, d, pv_h, haus_h, wp_ist)
                        z.update({"ist_start": r["ist_start"], "rueck_start": r["rueck_start"], "rueck_wp": r["rueck_wp"], "regret_eur": r["regret_eur"],
                                  "mitschnitt": os.path.basename(pf)[2:17]})
                        st.append("rueckschau OK")
    except Exception as e:
        st.append(("rueckschau FEHLER %s: %s" % (type(e).__name__, e))[:100])
    z["status"] = " . ".join(st)[:200]
    return z


def skala_pruefen(eingang, runner):
    """Vertrag Lerner <-> Verteiler: misst der Verteiler mit derselben Groesse? Der juengste Mitschnitt: PLAN48 tage fuer morgen
    / pv_faktor gegen forecast_pv_gesamt_morgen zur Zeit, als PLAN48 publiziert wurde (plan_stand; der juengste Stand seit
    Mitternacht). -> (Verhaeltnis oder None, Info, Datum). Wirft nie."""
    try:
        pf = sorted(glob.glob(os.path.join(eingang, "E_*.pkl.gz")))
        if not pf:
            return None, "ungeprueft: kein Mitschnitt", None
        with gzip.open(pf[-1], "rb") as fh:
            snap = pickle.load(fh)
        E = snap.get("E") or {}; name = os.path.basename(pf[-1])[2:17]
        t = E.get("plan_stand") if isinstance(E.get("plan_stand"), datetime) else snap["jetzt"]
        lt = t.astimezone(TZ); tag = lt.date().isoformat()
        fx = float((E.get("pv_faktor") or {}).get("wert") or 1.0)
        v = ((E.get("pv_schatten") or {}).get("tage_ohne") or E.get("plan_tage") or {}).get((lt.date() + timedelta(days=1)).isoformat())
        if not v:
            return None, "ungeprueft: Mitschnitt %s ohne tage fuer morgen" % name, tag
        a = sum(float(x) for x in v) / fx
        null = datetime(lt.year, lt.month, lt.day, tzinfo=TZ)
        from basis import reihen as basis_reihen   # SKALA_REIHEN_V1: die eine Lese-Stelle (Schalter QUELLE dort; "influx" = die Abfrage bis V6, Zeichen fuer Zeichen)
        b = None
        for d_ in zeilen(basis_reihen.letzter(PROG_MORGEN, null, t + timedelta(seconds=1), runner, BUCKET)):
            x = zahl(d_.get("_value")); m = d_.get("_measurement", "")
            if x is not None and m in ENERGIE:
                b = x * ENERGIE[m]
        if b is None or b < PROG_MIN_KWH:
            return None, "ungeprueft: %s seit Mitternacht %s" % (PROG_MORGEN, "fehlt" if b is None else "%.1f kWh (zu klein)" % b), tag
        return a / b, "Mitschnitt %s, PLAN48 %s: tage(morgen) %.1f / Faktor %.2f = %.1f kWh gegen %s %.1f kWh -> %.2f" % (
            name, lt.strftime("%H:%M"), a * fx, fx, a, PROG_MORGEN, b, a / b), tag
    except Exception as e:
        return None, ("ungeprueft: %s: %s" % (type(e).__name__, e))[:120], None


# ---------------------------------------------------------------- Lauf
def nacht(jetzt, runner, ab=None, ordner=ORDNER, modell=MODELL, verteiler=VERTEILER, eingang=EINGANG, plaene=PLAENE):
    """Ein Nachtlauf -> (gesamtstatus, Textzeilen). Teile: Tabelle, Lerner, Rueckblick gestern (und vorgestern, falls er fehlt)."""
    os.makedirs(ordner, exist_ok=True)
    gestern = jetzt.astimezone(TZ).date() - timedelta(days=1)
    txt = []; teile = {}
    try:
        if ab is None:
            alt = csv_lesen(os.path.join(ordner, "tag.csv"), TAG_KOPF)
            ab = (date.fromisoformat(alt[-1]["datum"]) - timedelta(days=2)) if alt else gestern - timedelta(days=14)
        t = tabelle_nachziehen(ab, gestern, runner, ordner, plaene, jetzt)   # PROGNOSE_PLAENE_V1
        teile["tabelle"] = "OK"
        if t["stunde_status"] != "OK":
            teile["stunde"] = t["stunde_status"]
        txt.append("TABELLE ab %s: tag.csv %d Tage (%d neu gerechnet), stunde.csv %d Zeilen" % (ab, t["tag"], t["neu"], t["stunde"]))
        txt.extend("  " + i for i in t["info"])
    except Exception as e:
        teile["tabelle"] = ("FEHLER: %s: %s" % (type(e).__name__, e))[:160]
        txt.append("TABELLE " + teile["tabelle"])
    if teile["tabelle"] == "OK":
        bl = {}
        for name, f in LERNER:
            bl[name] = _aus_lerner(name) or f(ordner, jetzt)   # LERNER_DING_V1
            teile[name] = str(bl[name].get("status"))[:80]
            txt.append("LERNER %s: %s" % (name, bericht_block(name, bl[name])))
        if bl.get("pv_band", {}).get("status") == "OK":   # Vertrag mit dem Verteiler: dieselbe Groesse? (zwei Tage hintereinander)
            verh, info, tag = skala_pruefen(eingang, runner)
            try:
                with open(modell) as fh:
                    vl = ((json.load(fh).get("pv_band") or {}).get("skala") or {}).get("verlauf") or []
            except Exception:
                vl = []
            vl = [x for x in vl if isinstance(x, list) and len(x) == 2 and isinstance(x[1], (int, float))]
            if verh is not None:
                if vl and vl[-1][0] == tag:
                    vl[-1] = [tag, round(verh, 3)]
                else:
                    vl.append([tag, round(verh, 3)])
            vl = vl[-7:]
            bl["pv_band"]["skala"] = {"verh": None if verh is None else round(verh, 3), "info": info, "verlauf": vl}
            txt.append("SKALA %s" % info)
            aus = lambda x: abs(x - 1.0) > SKALA_TOLERANZ
            if verh is not None and aus(verh):
                if len(vl) >= 2 and aus(vl[-2][1]):   # an zwei Tagen: kein Zufall (ein Dach noch nicht nachgezogen), sondern zwei Groessen
                    bl["pv_band"]["status"] = ("SKALA %.2f: PLAN48 tage und Prognose-Summe sind nicht dieselbe Groesse (Toleranz %d %%, zwei Tage)" % (
                        verh, round(100 * SKALA_TOLERANZ)))[:120]
                    teile["pv_band"] = bl["pv_band"]["status"][:80]
                    teile["skala"] = "FEHLER: Verhaeltnis %.2f an zwei Tagen" % verh
                else:
                    teile["skala"] = "HINWEIS: %.2f ausserhalb, zaehlt erst am zweiten Tag" % verh
        try:
            modell_schreiben(bl, modell)
        except Exception as e:
            teile["modell"] = ("FEHLER: %s" % e)[:120]
    else:   # kein Lernen auf altem Bestand: die Bloecke bleiben mit ihrem Stand, der Leser merkt das Alter (LERN_MAX_TAGE)
        txt.append("LERNER uebersprungen (Tabelle nicht OK): lernen.json bleibt mit ihrem Stand")
    try:
        pr = os.path.join(ordner, "rueckblick.csv")
        zs = {z["datum"]: z for z in csv_lesen(pr, RUECK_KOPF)}
        for d in (gestern - timedelta(days=1), gestern):
            if d.isoformat() in zs and d != gestern:
                continue
            z = rueckblick(d, ordner, runner, verteiler, eingang, plaene)
            zs[d.isoformat()] = z
            txt.append("RUECKBLICK %s: %s" % (d, rueck_text(z)))
        csv_schreiben(pr, RUECK_KOPF, [zs[k] for k in sorted(zs)])
        teile["rueckblick"] = "FEHLER" if "FEHLER" in str(zs[gestern.isoformat()].get("status")) else "OK"
    except Exception as e:
        teile["rueckblick"] = ("FEHLER: %s: %s" % (type(e).__name__, e))[:160]
        txt.append("RUECKBLICK " + teile["rueckblick"])
    fehl = [k for k, v in teile.items() if str(v).startswith("FEHLER")]
    gesamt = ("FEHLER: " + ", ".join(fehl)) if fehl else "OK"
    return gesamt, teile, txt


def bericht_block(name, b):
    if name == "pv_band":
        if not str(b.get("status", "")).startswith(("OK", "SCHWACH")):
            return "%s (n %s)" % (b.get("status"), b.get("n"))
        kl = " | ".join("Klasse %d: %s (n %d)" % (i + 1, " ".join("%.2f" % x for x in k["faktoren"]), k["n"]) for i, k in enumerate(b["klassen"]))
        return "%s . %s . n %d (%s bis %s) . Grenzen k %s . %s . CRPS %s" % (b["status"], b["methode"], b["n"], b["von"], b["bis"], b["k_grenzen"], kl,
                                                                        b["pruefung"]["crps"])
    return str(b.get("status"))


def rueck_text(z):
    f = lambda k: "-" if z.get(k) in (None, "") else z.get(k)
    return ("PV-Fehler je Stunde 1 h voraus %s (Bias %s), 24 h voraus %s (Bias %s) kWh . Haushalt 1 h %s, 24 h %s kWh . "
            "Plan 00:xx PV %s / Haus %s / WP %s, Ist %s / %s / %s kWh . WP Start Ist %s, mit Wissen von heute %s (%s kWh), "
            "Unterschied %s EUR . %s" % (f("pv_mae_1h"), f("pv_bias_1h"), f("pv_mae_24h"), f("pv_bias_24h"), f("haus_mae_1h"), f("haus_mae_24h"),
                                         f("plan_pv"), f("plan_haus"), f("plan_wp"), f("ist_pv"), f("ist_haus"), f("ist_wp"), f("ist_start"),
                                         f("rueck_start"), f("rueck_wp"), f("regret_eur"), z.get("status")))


def __getattr__(name):   # PRUEFTEIL_V1: der Selbsttest liegt in basis/pruef/lernen_teil.py und kommt erst, wenn jemand ihn braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'basis', 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'lernen', name)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--nacht", action="store_true")
    ap.add_argument("--ab", default="")
    ap.add_argument("--cron", action="store_true")
    ap.add_argument("--bericht", action="store_true")
    ap.add_argument("--selbsttest", action="store_true")
    ap.add_argument("--verteiler", default="")   # V2: der Selbsttest gegen einen Pruefling
    a = ap.parse_args(argv)
    if a.selbsttest:
        return __getattr__('selbsttest')(a.verteiler or None)
    if a.bericht:
        try:
            with open(MODELL) as fh:
                m = json.load(fh)
        except (OSError, ValueError) as e:
            print("kein lesbares %s (%s)" % (MODELL, type(e).__name__))
            return 1
        for name, _ in LERNER:
            print("%s: %s" % (name, bericht_block(name, m.get(name, {}))))
        for z in csv_lesen(os.path.join(ORDNER, "rueckblick.csv"), RUECK_KOPF)[-7:]:
            print("RUECKBLICK %s: %s" % (z["datum"], rueck_text(z)))
        return 0
    if not a.nacht:
        ap.print_help()
        return 2
    jetzt = datetime.now(TZ)
    gesamt, teile, txt = nacht(jetzt, influx_lauf, date.fromisoformat(a.ab) if a.ab else None)
    pfad = os.path.join(ORDNER, "status.txt")
    try:
        alt = open(pfad).read()
    except Exception:
        alt = ""
    with open(pfad + ".tmp", "w") as fh:
        fh.write("%s %s %s . %s\n" % (jetzt.isoformat(timespec="seconds"), VERSION, gesamt, " . ".join("%s %s" % kv for kv in teile.items())))
    os.replace(pfad + ".tmp", pfad)
    if gesamt.startswith("FEHLER") and " FEHLER" not in alt:
        print("LERNEN %s" % gesamt, file=sys.stderr)
    if not a.cron:
        print("%s %s" % (VERSION, gesamt))
        for t in txt:
            print(t)
    return 1 if gesamt.startswith("FEHLER") else 0


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--selbsttest-verteiler":
        sys.exit(__getattr__('selbsttest')(sys.argv[2]))
    sys.exit(main())
