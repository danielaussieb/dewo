#!/usr/bin/env python3
# -*- coding: ascii -*-
"""grundlast.py -- GRUNDLAST_V19 (27.12.2026, AKKU_ORT_V1 und BILANZ_V1: Abschnitt BILANZ_V1); V18 (27.12.2026, AUTOS_V1: Name und Ladestand je Auto fuer die Anzeige); V16 (24.12.2026, GERAET_KEIN_AUTO_V1: ein Heizstab an evcc, den die App ueber einen eigenen Zaehler kennt, wird einmal abgezogen); V14 (23.12.2026, WEITERE_LADEPUNKTE_V1: fuehrt evcc mehr als einen Auto-Ladepunkt, zieht die Grundlast jeden ab, nicht nur den mit der Rolle auto.w --
der Verteiler plant jeden selbst, das Laden am zweiten stand sonst als Verbrauch des Hauses UND als Auto im Plan); V12 (22.12.2026, AKKU_FEHLT_V1: misst niemand Laden oder Entladen des Hausakkus, sagt der Status das; die Zahl ist dieselbe wie
in V10); V10 (22.12.2026, WP_SCHAETZ_V1: hat die Waermepumpe keine Rolle wp.el_w, steckte sie im Lastprofil und der Plan rechnete ihren Strom
noch einmal dazu; jetzt zieht die Grundlast genau das ab, was der Plan dazurechnet -- Abschnitt WP_SCHAETZ_V1); V9 (22.12.2026, DASHBOARD_SCHEMA_V1, AKKU_NETTO_V1: hat der Hausakku nicht beide eigenen Leistungen (entlade_w und lade_w), gilt auf
Weg A die der Wallbox-Steuerung (akku.w_evcc, > 0 entlaedt) -- sonst zaehlte sein Laden als Verbrauch des Hauses und sein Entladen fehlte; gemessen an einem Haus
mit evcc: 3200 statt 700 W beim Laden, 0 statt 500 W nachts); V8 (14.12.2026, Paket 10, ABZUG_JE_V1: das Attribut teile traegt zusaetzlich abzug_je {Teil: W} -- je lesbarem Abzug
(wp.el_w, heizstab.w, auto.w, verbraucher <id>) die Watt, die nicht in der Grundlast stecken; Zahl, Status und abzug_w gleich V7. Leser: die Kachel
Verbrauch im Anlagenbild nennt sie als laufende Geraete. Rueckweg: ein --zurueck des Buendels); V7 (09.12.2026, Buendel e5512a, Vertrag SCHNITT_48 1a MELDEN_APP_V1: mit ES_SCHATTEN=1 UND ES_MELDET=1 -- die App meldet selbst -- sendet --cron per MQTT wie V5 (Zugang nur aus der Umgebung: ohne MQTT_HOST oder MQTT_USER rc 1, nie die Vorgabe-Adresse) UND schreibt dieselbe Datei ~/grundlast/schatten.json wie V6 (rc 1, wenn eines scheitert); ohne ES_MELDET wie V6; Rueckweg: ein --zurueck e5512a; V6 08.12.2026, Buendel e5312a, RESTPLAN P5 N3 SCHATTEN_DATEI_V1: im Schatten der App -- Umgebung ES_SCHATTEN=1, nur dort gesetzt -- sendet --cron nichts per MQTT und schreibt das Ergebnis atomar nach ~/grundlast/schatten.json (GRUNDLAST_SCHATTEN_V1); ohne die Umgebung derselbe Weg wie V5; Rueckweg: ein --zurueck e5312a; V5 18.11.2026, Buendel e0512a DAEMMERUNG_V2: Schwelle 10 statt 5 Grad; V4 15.11.2026, Buendel e0312a DAEMMERUNG_V1: stiller Wechselrichter in der Daemmerung; V3 14.11.2026, Block N3: steuerbare Verbraucher; V2 Block N2 weiche Vorlagen; V1 13.11.2026, Block U8c-1 Zulieferer): die Grundlast des Hauses aus den Rollen
des Standorts, als eigener Sensor -- V2 dazu Hausverbrauch am AC-Bus und Stromaufnahme der Waermepumpe aus denselben Rollen und derselben Abfrage.

Warum: jeder Standort braucht die Grundlast (48-h-Reihe: Lastprofil und MUST; Verteiler: Last jetzt; Kern und Lernkern: Verlauf), aber die
Vorlage in HA (der Grundlast-Sensor der Vorlage, Pakete energie.yaml + hausverbrauch_ac.yaml) nennt die Wechselrichter, den Netzzaehler und
die Abzuege des ersten Standorts mit Namen. Dieses Skript rechnet die Groesse nach ihrem Wortlaut aus den Rollen (basis.anlage) -- des Referenzstandorts Vorlage
zieht zusaetzlich die Bad-Heizkoerper ab, liest das Netz ueber evcc und haelt Spitzen; den Unterschied misst U8c-2 -- und meldet sie per MQTT
als sensor.grundlast_rechner (Katalog aus.grundlast; state_class measurement -- HA fuehrt die Langzeitstatistik). Kein Leser ist
umgestellt (das ist U8c-2): die 48-h-Reihe braucht 100 Stunden Statistik ihrer Quelle, also laeuft der Sensor erst neben der Vorlage.

Rechnung (rechne(), ohne HA):
  AC-Bus   = Netz (netz.w, > 0 Bezug) + Summe der Wechselrichter-Ausgaenge (Listen-Rolle pv.ac_w)          Weg 'Knoten'
             ohne pv.ac_w: Netz + PV (pv.w) + Hausakku entlaedt (akku.entlade_w) - laedt (akku.lade_w)    Weg 'A'
             (jede fehlende Rolle -- kein Ding -- ist Groesse null)
  Abzuege  = die steuerbaren Lasten: eine Liste je Phase (wp.el_w) als Summe der Betraege (das Vorzeichen eines Phasenwandlers ist seine
             Einbaurichtung -- gemessen 13.11.: des Referenzstandorts 3EM-Phasen zeigen im Lauf negativ, Abnahme e2111a; wie die Vorlage shelly3em_wp.yaml),
             eine einzelne Leistung auf 0 geklemmt (Rauschen um 0; wie die Vorlage beim Auto): Waermepumpe (wp.el_w), Heizstab (heizstab.w), Auto (auto.w, kW), jedes Ding der Art
             verbraucher mit Kennwert ausser_grundlast oder (V3) steuerbar und Rolle w -- steuerbar: eine Last, die der Plan bzw. ein eigener Regler
             schaltet und die nicht zur Grundlast gehoert (Referenzstandort: die Bad-Heizkoerper als PV-Ueberlauf). Nur grundlast.py liest steuerbar; der
             Verteiler kennt fuer ausser_grundlast die Abende eines Geraets mit Namen (Sauna) und verlangt dafuer name -- darum ein eigener Kennwert
  Grundlast = max(0, AC-Bus - Abzuege), in W, ganzzahlig
V2 (rechne_bus, rechne_wp; kein Leser umgestellt -- Umschalten wie U8c-2 ueber die eid im Katalog, nach Messung):
  Hausverbrauch Bus = max(0, AC-Bus), Status wie die Grundlast ohne die Abzuege (NACHT bleibt sichtbar)   -> sensor.grundlast_hausverbrauch_bus (aus.hausverbrauch_bus)
                      (des Referenzstandorts Vorlage haus.ac_bus_w rechnet dieselbe Summe mit dem Netz ueber evcc statt Smart Meter)
  WP Aufnahme       = Summe der Betraege der Phasen (wp.el_w), wie die Vorlage wp.aufnahme_w           -> sensor.grundlast_wp_aufnahme (aus.wp_aufnahme)
                      Phasen unlesbar oder keine: Verdichter (wp.verdichter) aus -> 0 (AUSFALL bei toten Phasen), an -> keine Zahl (AUSFALL;
                      die Vorlage schaetzt 1800 W -- hier keine Schaetzung: ein Kennwert an der Waermepumpe braucht eine Verteiler-Fassung,
                      eine feste Zahl gilt nur fuer Referenzstandort), unlesbar -> keine Zahl (FEHLER); ohne Ding am Platz waermepumpe 0 mit Status AUS
Tot ist nicht fehlend:
  Netz unlesbar                         -> keine Zahl (Sensor online, Zustand unknown), Status FEHLER
  Wechselrichter in kW oder MW          -> umgerechnet nach der Einheit seines Zustands (ZWEI_WR_V1, 23.12.2026)
  Wechselrichter unlesbar, Sonne unter dem Horizont (sun.sun)   -> 0 (nachts melden reine PV-Wechselrichter nichts), Status 'NACHT: n ... still'
                                        (nie OK: ein Hybrid mit Akku liefert auch nachts -- still ist dann zu niedrig, darum sichtbar)
  V11 PV_SCHLAEFT_V1: ohne Wechselrichter-Liste (Weg A) gilt fuer die PV-Leistung dasselbe, nachts und in der Daemmerung
  V4 DAEMMERUNG_V1: Wechselrichter unlesbar, Sonne ueber dem Horizont, Sonnenhoehe (Attribut elevation von sun.sun) lesbar und unter
                                        DAEMMERUNG_GRAD -> 0, Status 'DAEMMERUNG: n von m ... still bei Sonnenhoehe x Grad, als 0' (nie OK);
                                        teile wr_daemmerung_still und sonne_grad (wr_nachts_still bleibt die Nacht). Gemessen 15.11. (G1511):
                                        ein reiner PV-Wechselrichter meldet morgens bis ~18 min nach Sonnenaufgang (~2,0 Grad) und abends ab
                                        3-9 min vor Sonnenuntergang (~0,9 bis 0,2 Grad) nichts -- laenger als expire_after. Schwelle 5 Grad
                                        (3 Grad ueber der hoechsten gemessenen Hoehe; Herleitung LIESMICH, Buendel e0312a) -- V5 DAEMMERUNG_V2:
                                        10 Grad (widerlegt 16./17.11.: still bis 5,4 bzw. 7,7 Grad; LIESMICH Nr. 80, Buendel e0512a)
  Wechselrichter unlesbar bei Tag (Sonnenhoehe unlesbar oder ab der Schwelle), oder sun.sun unlesbar -> keine Zahl, Status FEHLER
                                        (der Text nennt die Sonnenhoehe)
  evcc fuehrt mehrere Auto-Ladepunkte    -> jeder weitere wird abgezogen (WEITERE_LADEPUNKTE_V1, /api/state wie der Verteiler)
  ein Abzug unlesbar                    -> 0 (die Grundlast wird zu hoch = weniger Freigabe fuer die WP, wie die Vorlage), Status AUSFALL
  Standort unlesbar oder pruefe() meldet etwas -> keine Zahl, Status FEHLER (nie mit einem halben Standort rechnen)
Aufruf:
  grundlast.py --cron              jede Minute (Crontab): lesen, rechnen, senden; Ausgabe nur bei Fehler (rc 1: HA oder MQTT nicht erreichbar)
  grundlast.py --dry               lesen und rechnen, nichts senden; eine Zeile GRUNDLAST ... und der Vergleich mit haus.grundlast_kw
                                   (V4: dazu eine Zeile SONNE mit Zustand und Hoehe von sun.sun und der Schwelle)
  grundlast.py --zustaende DATEI [--json AUS]   rechnen aus einem Zustands-Auszug ({entity_id: {state, ...}}), ohne HA und MQTT
  grundlast.py --selftest
Fehlerkanal: Attribute status und stand (echter Zeitstempel) am Sensor -- er bleibt online, ohne Zahl ist sein Zustand unknown (Attribute sichtbar);
jeder Wechsel des Status eine Zeile in ~/grundlast/status.log; Puls ~/puls/grundlast (rc 1 nur, wenn HA oder MQTT nicht erreichbar oder ein Lauf
noch laeuft -- flock -n in der Crontab), expire_after 300 s. Ohne Zahl kein Alarm: der Sensor hat bis U8c-2 keinen Leser.
Rueckweg: ein --zurueck (entfernt die Crontab-Zeile; der Sensor wird nach 5 min unavailable)."""
import datetime as dt
import json
import os
import re
import sys
import time
import unicodedata

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.append(HIER)
from basis import anlage as basis_anlage   # noqa: E402

VERSION = 'GRUNDLAST_V21'   # V21 (Paket 67, 29.12.2026): abgewaehlte Ladepunkte zaehlen nicht zum Haus (LADEPUNKT_WAHL_V1). V20 (Paket 66, 28.12.2026): KEIN_AUTO_V1 und LADE_KW_V1, die gemessene Ladeleistung je Ladepunkt. V19 (Paket 65, 27.12.2026): AKKU_ORT_V1 (steckt der Hausakku im Wert der Wechselrichter?), BILANZ_V1 (keine 0 W, wenn gemessene Geraete ziehen). V18 (Paket 64, 27.12.2026): AUTOS_V1 (Name und Ladestand je Auto fuer die Anzeige). V17 (Paket 51, 24.12.2026): MESSUNG_KW_V1 (der Zaehler eines Geraets darf in kW messen). V16 (Paket 49, 24.12.2026): GERAET_KEIN_AUTO_V1 (ein Heizstab an evcc wird nicht zweimal abgezogen). V15 (Paket 48, 24.12.2026): ZWEI_WR_V1 (jeder Wechselrichter in seiner Einheit). WEITERE_LADEPUNKTE_V1. V13 MELDEWEG_V1 (ohne MQTT-Broker durch das Schreibtor der App). V12 STROMHEIZUNG_PLAN_V1 (elektrische Heizungen im Plan stecken nicht in der Grundlast). AKKU_FEHLT_V1. V10 WP_SCHAETZ_V1. V9 AKKU_NETTO_V1. V8 ABZUG_JE_V1 (Paket 10): teile.abzug_je {Teil: W} je lesbarem Abzug, Rechnung gleich; V7 MELDEN_APP_V1 (e5512a): mit ES_SCHATTEN=1 und ES_MELDET=1 MQTT wie V5 und die Datei wie V6; V6 SCHATTEN_DATEI_V1 (e5312a): mit ES_SCHATTEN=1 kein MQTT, Ergebnis nach ~/grundlast/schatten.json; sonst wie V5
SCHATTEN_FASSUNG = 'GRUNDLAST_SCHATTEN_V1'
# DAEMMERUNG_V1 (V4): unter dieser Sonnenhoehe (Grad, Attribut elevation von sun.sun) gilt ein stiller Wechselrichter-Ausgang bei Sonne ueber dem
# Horizont als 0 (Status DAEMMERUNG, nie OK). Gemessen 15.11.: still bis ~2,0 Grad (morgens, ~18 min nach Aufgang), abends ab ~0,9 Grad;
# 5 Grad = 3 Grad Abstand (Nov./Dez. ~25 min). Widerlegt, wenn status.log bei Tag 'FEHLER: Wechselrichter ... Sonnenhoehe' zwischen 5 und
# ~8 Grad zeigt (Schwelle zu tief) -- ein Wechselrichter, der ab 5 Grad still ist, bleibt FEHLER.
# DAEMMERUNG_V2 (V5, 18.11.2026, Buendel e0512a): widerlegt am 16.11. 08:12 (Symo, Sueddach 40 Grad, still bis hoechstens 5,4 Grad) und 17.11. 15:04
# (Galvo, Nord, Flachdach 5 Grad, 2 min still bei 7,7 Grad) -- R1811G an ~/grundlast/status.log, Hoehen nachgerechnet. 10 Grad = 2,3 Grad ueber dem
# hoechsten gemessenen Fall (Dez. mittags hoechstens 14,8 Grad). Widerlegt, wenn status.log 'FEHLER: Wechselrichter ... (Sonnenhoehe x Grad' mit x ab 10
# an einem trueben Tag zeigt (am ehesten der Nord-Galvo). Rueckweg: ein --zurueck e0512a.
DAEMMERUNG_GRAD = 10.0   # DAEMMERUNG_V2 (V5; V4: 5.0)
TOT = ('unknown', 'unavailable', 'none', '', None)
UID = 'grundlast_rechner'
T_STATE, T_ATTR, T_VERF = 'grundlast/state', 'grundlast/attr', 'grundlast/verfuegbar'
CONFIG_TOPIC = 'homeassistant/sensor/grundlast/rechner/config'
CONFIG = {'name': 'Rechner', 'unique_id': UID, 'state_topic': T_STATE, 'json_attributes_topic': T_ATTR, 'availability_topic': T_VERF,
          'unit_of_measurement': 'W', 'device_class': 'power', 'state_class': 'measurement', 'expire_after': 300,
          'device': {'identifiers': ['grundlast_rechner'], 'name': 'Grundlast', 'manufacturer': 'LXC107'}}
# V2: zwei weitere Sensoren am selben Geraet (Verfuegbarkeit gemeinsam): Hausverbrauch am AC-Bus, WP-Aufnahme
BUS = {'uid': 'grundlast_hausverbrauch_bus', 'name': 'Hausverbrauch Bus', 'state': 'grundlast/bus/state', 'attr': 'grundlast/bus/attr',
       'config': 'homeassistant/sensor/grundlast/bus/config'}
WPA = {'uid': 'grundlast_wp_aufnahme', 'name': 'WP Aufnahme', 'state': 'grundlast/wp/state', 'attr': 'grundlast/wp/attr',
       'config': 'homeassistant/sensor/grundlast/wp/config'}


def _config(d):
    return dict(CONFIG, name=d['name'], unique_id=d['uid'], state_topic=d['state'], json_attributes_topic=d['attr'])


def _zahl(z):
    """Zustand -> float oder None (tot/unlesbar)."""
    if not isinstance(z, dict) or z.get('state') in TOT:
        return None
    try:
        return float(z.get('state'))
    except (TypeError, ValueError):
        return None


IN_WATT = {'kW': 1000.0, 'KW': 1000.0, 'kw': 1000.0, 'MW': 1000000.0, 'mW': 0.001}   # ZWEI_WR_V1


def _watt(z):
    """ZWEI_WR_V1 (23.12.2026): der Ausgang eines Wechselrichters in W. Mehrere in kW gehen nicht durch die Normierung (nachts meldet einer nichts, die Summe fiele ganz aus) --
    bis dahin zaehlten 3,2 kW als 3 W, und der Verbrauch des Hauses fehlte um die ganze PV."""
    v = _zahl(z)
    u = (z.get('attributes') or {}).get('unit_of_measurement') if v is not None and isinstance(z.get('attributes'), dict) else None
    return v * IN_WATT.get(u.strip(), 1.0) if isinstance(u, str) else v


def _hoehe(z):
    """V4 DAEMMERUNG_V1: Zustand von sun.sun -> Sonnenhoehe in Grad (Attribut elevation, eine Zahl von -90 bis 90) oder None (unlesbar:
    fehlt, Text, Wahrheitswert, NaN, ausserhalb). Wirft nie."""
    a = z.get('attributes') if isinstance(z, dict) else None
    v = a.get('elevation') if isinstance(a, dict) else None
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return float(v) if -90.0 <= v <= 90.0 else None


def _bei_hoehe(h):
    """V4: der Zusatz zu 'FEHLER: Wechselrichter ... unlesbar bei Tag' -- die Sonnenhoehe, an der der Fehler gilt."""
    return ' (Sonnenhoehe unlesbar)' if h is None else ' (Sonnenhoehe %.1f Grad, Schwelle %g Grad)' % (h, DAEMMERUNG_GRAD)


def _still_text(t):
    """V4 DAEMMERUNG_V1: der Status-Teil der stillen Wechselrichter aus den teile -- NACHT (wr_nachts_still) oder DAEMMERUNG
    (wr_daemmerung_still, sonne_grad); None, wenn keiner still ist. Ein Text fuer Grundlast und Bus."""
    if t.get('wr_nachts_still'):
        return 'NACHT: %d von %d Wechselrichtern still, als 0' % (t['wr_nachts_still'], t['wr_n'])
    if t.get('wr_daemmerung_still'):
        return 'DAEMMERUNG: %d von %d Wechselrichtern still bei Sonnenhoehe %.1f Grad, als 0' % (t['wr_daemmerung_still'], t['wr_n'], t['sonne_grad'])
    return None


# --- WP_SCHAETZ_V1 (V10, 22.12.2026, BAU_2026-12-81): Waermepumpe ohne Stromzaehler (keine Rolle wp.el_w) ---
# Der Plan rechnet ihren Strom selbst auf die Grundlast. Ohne Abzug steht er dort zweimal: im gelernten Lastprofil und in der Rechnung. Abgezogen wird,
# was der Plan dazurechnet (Verteiler direkt_lesen bzw. wp_angabe) -- ein Fehler dieser Schaetzung hebt sich groesstenteils auf, weil das Profil ihn mitlernt:
#   ohne Puffer   Waermebedarf der laufenden Stunde (aus.waermeplan_48h) / cop, auch wenn sie gerade taktet (nie unter 0)
#   mit Puffer    im Lauf (wp.verdichter) die Aufnahme im Plan: Kennwert aufnahme_kw, sonst die der Rechnung ohne Angabe
# Gemessen an 300 nachgebauten Haeusern ohne Puffer (Fehler der Tageslast in Prozent des Heizstroms, ab dem 31. Heiztag): doppelt 103, so 12, mit Zaehler 15;
# schaltet die Waermepumpe nur ein und aus, so 22 (in ihren Pausen endet der Abzug bei 0).
# Kennt der Plan sie nicht (kein Waermeplan, Speicherkette nicht im Kern), wird nichts abgezogen: dann traegt sie allein das Profil. Mit wp.el_w unveraendert.
WP_COP_VORGABE = {'sole': 4.3}; WP_COP_VORGABE_LUFT = 3.4   # = Verteiler WP_COP_VORGABE_V1 (hausbild/wp_schaetz.py vergleicht)
WP_KW_VORGABE = 2.062   # = Verteiler P wp_pel_a_w + wp_pel_b_w_k x 35 C (ebenso)


def wp_schaetz_lesen():
    """WP_SCHAETZ_V1: -> None (keine Schaetzung) oder {'art': 'direkt', 'cop', 'plan'} | {'art': 'puffer', 'kw', 'laeuft'}. Dieselben Faelle, in denen der
    Verteiler ihren Strom rechnet (waerme_liste: 'direkt' ohne Puffer, 'kern' mit Puffer)."""
    wp = next((d for d in basis_anlage.dinge('waermeerzeuger') if d.get('platz') == 'waermepumpe'), None)
    if wp is None:
        return None
    platz = {str(d['id']): d.get('platz') for d in basis_anlage.dinge('waermespeicher')}
    kw = wp.get('kennwerte') or {}
    kette = tuple(platz.get(x.strip()) for x in kw['speicher'].split(',')) if isinstance(kw.get('speicher'), str) else None
    if 'puffer' in platz.values():
        if kette not in (None, ('puffer',), ('warmwasser', 'puffer')):
            return None
        return {'art': 'puffer', 'kw': float(kw.get('aufnahme_kw', WP_KW_VORGABE)), 'laeuft': basis_anlage.ent('wp.verdichter')}
    if kette not in (None, ('haus',), ('warmwasser',)):
        return None
    cop = kw.get('cop')
    if cop is None:
        cop = WP_COP_VORGABE.get((basis_anlage.standort().get('ziele') or {}).get('wp_quelle'), WP_COP_VORGABE_LUFT)
    return {'art': 'direkt', 'cop': float(cop), 'plan': basis_anlage.ent('aus.waermeplan_48h')}


def wp_schaetzen(w, Z, jetzt=None):
    """WP_SCHAETZ_V1: -> (W oder None, Text oder None). None = nichts abziehen, der Text sagt warum (beginnt mit AUSFALL, wenn ein Wert tot ist). Wirft nie."""
    try:
        if w['art'] == 'puffer':
            k = (Z.get(w['laeuft']) or {}).get('state')
            if k not in ('on', 'off'):
                return None, 'AUSFALL: Waermepumpe ohne Stromzaehler, Verdichter unlesbar, als 0 gerechnet (Grundlast zu hoch)'
            return (w['kw'] * 1000.0 if k == 'on' else 0.0), None
        z = Z.get(w['plan']) or {}
        if z.get('state') in TOT:
            return None, 'Waermepumpe ohne Stromzaehler steckt in der Grundlast (kein Waermeplan)'
        a = z.get('attributes') or {}
        jetzt = jetzt or dt.datetime.now().astimezone()
        for t, q in zip(a.get('zeiten') or [], a.get('waermebedarf_kwh') or []):
            t = dt.datetime.fromisoformat(str(t).replace('Z', '+00:00'))
            if t <= jetzt < t + dt.timedelta(hours=1):
                if isinstance(q, bool) or not isinstance(q, (int, float)) or not q >= 0:
                    break
                return q / w['cop'] * 1000.0, None
        return None, 'Waermepumpe ohne Stromzaehler steckt in der Grundlast (Waermeplan ohne diese Stunde)'
    except Exception as x:
        return None, ('AUSFALL: Waermepumpe ohne Stromzaehler, Schaetzung %s: %s' % (type(x).__name__, x))[:120]
# --- /WP_SCHAETZ_V1 ---


def _baustein(b):
    """hat der Standort den Baustein? False auch, wenn der Katalog ihn nicht kennt."""
    try:
        return bool(basis_anlage.hat(b))
    except KeyError:
        return False


def heim():
    """HEIM_V1 (V19, 27.12.2026): der Ordner, in den die Grundlast schreibt. In der App hat sie ein eigenes Heim (start.py KERN_REL: /data/kette/kern); die Zeitreihe laeuft eine Ebene
    darueber (/data/kette) und der Motor zwei (/data), und beide lasen die gemerkten Ladepunkte an einer Stelle, an der nie etwas stand."""
    h = os.path.expanduser('~')
    return next((p for p in (os.path.join(h, *x, 'grundlast') for x in (('kern',), ('kette', 'kern'))) if os.path.isdir(p)), os.path.join(h, 'grundlast'))


# --- BILANZ_V1 (V19, 27.12.2026) ---
# Gemessen an einem fremden Haus: Netz 0, PV 0, der Hausakku entlaedt mit 390 W, ein gemessenes Geraet zieht 46 W -- und der Verbrauch steht bei 0 W.
# AKKU_ORT_V1: der Ausgang eines Hybrid-Wechselrichters (pv.ac_w) enthaelt den Akku, darum zaehlt ihn der Weg 'Knoten' nicht dazu. Steht in der Rolle aber die
#   Leistung der Module oder ein Wechselrichter ohne Akku, fehlt er im Verbrauch. Nachts ist es messbar, ohne Annahme ueber die PV: arbeitet der Akku und die
#   Wechselrichter melden dasselbe, steckt er darin ('drin'); melden sie fast nichts, waehrend er entlaedt, nicht ('draussen') -- dann zaehlt er dazu. Laedt er aus dem
#   Netz und der Ausgang meldet 0, sagt das nichts: mancher Ausgang zeigt nur die Abgabe. Ein nachts stiller Wechselrichter gilt wie in rechne() als 0. Ein Urteil gilt erst nach
#   ORT_MIN Minuten in Folge (ORT_STILL_MIN mit einem stillen) und bleibt ueber den Tag; mit anderen Sensoren beginnt es neu. Ohne Urteil wie V18. Mit einem Zusatzakku (er steckt in keinem der Werte)
#   prueft niemand.
# BILANZ_V1: bleibt nach den gemessenen Abzuegen fast nichts uebrig, waehrend gemessene Geraete, die darin stecken muessten, Strom ziehen, stimmt die Zuordnung
#   nicht. Dann gibt es keine Zahl (Status 'PASST NICHT: ...') statt 0 W: niemand zeigt, plant oder lernt damit. Ebenso, wenn Netz, PV und Akku zusammen dauernd
#   weniger als nichts ergeben (ein Vorzeichen verkehrt); eine kurze Spitze bleibt eine SPITZE. BILANZ_AN bzw. MINUS_AN von BILANZ_N Minuten schalten es ein, BILANZ_GUT gute
#   Minuten in Folge wieder aus. Mit einem Zusatzakku rechnet hier niemand: was er abgibt, fehlt zu Recht in der Summe.
# Rueckweg: _BILANZ = False.
_BILANZ = True
ORT_AB_W, ORT_DRAUSSEN, ORT_DRIN, ORT_MIN, ORT_STILL_MIN = 200.0, 0.35, 0.65, 5, 30
BILANZ_LEER_W, BILANZ_N, BILANZ_AN, MINUS_AN, BILANZ_GUT, BILANZ_FEHLER = 20.0, 10, 3, 8, 3, 0.05


def bilanz_datei(ordner=None):
    return os.path.join(ordner or heim(), 'bilanz.json')


def bilanz_gemerkt(ordner=None):
    """-> {'quellen', 'ort', 'neu', 'n', 'leer', 'minus', 'passt_nicht'} vom letzten Lauf, {} ohne oder mit fremdem Inhalt. Wirft nie."""
    try:
        with open(bilanz_datei(ordner), encoding='ascii') as f:
            d = json.load(f)
        gut = isinstance(d, dict) and isinstance(d.get('n') or 0, int) and all(isinstance(d.get(k) or [], list) for k in ('leer', 'minus'))
        return d if gut else {}
    except Exception:   # noqa: BLE001 -- noch nie geschrieben oder abgerissen: das Urteil bildet sich neu
        return {}


def bilanz_merken(d, ordner=None):
    """atomar, nur wenn sich etwas aendert. Wirft nie: ohne Datei rechnet der naechste Lauf wie V18."""
    try:
        if d == bilanz_gemerkt(ordner):
            return
        p = bilanz_datei(ordner)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + '.neu', 'w', encoding='ascii') as f:
            json.dump(d, f, sort_keys=True)
        os.replace(p + '.neu', p)
    except OSError:
        pass


def _akku_quellen(S):
    return [sorted(S.get('ac') or []), S.get('akku_aus'), S.get('akku_ein'), S.get('akku_netto')]


def akku_w(S, Z):
    """-> Leistung des Hausakkus in W (> 0 entlaedt); None, wenn ein Wert fehlt oder nur eine Richtung gemessen ist."""
    if S.get('akku_netto'):
        return _zahl(Z.get(S['akku_netto']))
    if not (S.get('akku_aus') and S.get('akku_ein')):
        return None
    a, e = _zahl(Z.get(S['akku_aus'])), _zahl(Z.get(S['akku_ein']))
    return None if a is None or e is None else a - e


def akku_ort(S, Z):
    """AKKU_ORT_V1: 'drin', 'draussen' oder None (diese Minute sagt nichts): nur nachts, nur wenn der Akku arbeitet; 'draussen' nur, wenn er entlaedt. Rein."""
    if not S.get('ort_pruefen') or (Z.get(S.get('sonne')) or {}).get('state') != 'below_horizon':
        return None
    a, W = akku_w(S, Z), [_watt(Z.get(e)) or 0.0 for e in S.get('ac') or []]
    if a is None or abs(a) < ORT_AB_W or not W:
        return None
    t = sum(W) / a   # gleiche Richtung -> positiv
    return ('draussen' if a > 0 else None) if abs(t) <= ORT_DRAUSSEN else 'drin' if t >= ORT_DRIN else None


def ort_weiter(alt, S, urteil, still=False):
    """-> {'quellen', 'ort', 'neu', 'n'}: ein Wechsel erst nach ORT_MIN klaren Minuten in Folge; eine Minute ohne Urteil zaehlt nicht. still: ein Wechselrichter meldet
    nichts; das bildet nur das erste Urteil (ORT_STILL_MIN) und dreht nie eines um: faellt nachts nur seine Verbindung aus, zaehlte der Akku sonst den ganzen Tag doppelt. Rein."""
    q = _akku_quellen(S)
    d = {k: alt.get(k) for k in ('ort', 'neu', 'n')} if alt.get('quellen') == q else {'ort': None, 'neu': None, 'n': 0}
    if urteil is None or still and d['ort'] is not None:
        pass
    elif urteil == d['ort']:
        d.update(neu=None, n=0)
    else:
        d.update(neu=urteil, n=(d['n'] or 0) + 1 if d['neu'] == urteil else 1)
        if d['n'] >= (ORT_STILL_MIN if still else ORT_MIN):
            d.update(ort=urteil, neu=None, n=0)
    return dict(d, quellen=q)


def geraete_w(S, Z):
    """-> Summe der gemessenen Geraete, die im Rest stecken muessten (W); ein Geraet ohne Wert zaehlt nicht. Rein."""
    return sum(max(0.0, _watt(Z.get(e)) or 0.0) for e in S.get('mess') or [])


def bilanz_weiter(alt, r, g, durch=0.0):
    """BILANZ_V1 -> {'leer', 'minus': [0/1 der letzten Minuten], 'passt_nicht'}. Eine Minute ohne Zahl zaehlt nicht; bleibt wenig uebrig und es laeuft auch nichts Gemessenes, sagt
    sie weder ja noch nein. durch: die groesste Leistung in der Rechnung (W); ein Widerspruch unter BILANZ_FEHLER davon kann der Messfehler zwischen zwei Zaehlern sein. Rein."""
    L = {k: [x for x in alt.get(k) or [] if x in (0, 1)] for k in ('leer', 'minus')}
    an, t = alt.get('passt_nicht') is True, r.get('teile') or {}
    if r.get('w') is None or not isinstance(t.get('bus_w'), (int, float)):
        return dict(L, passt_nicht=an)
    rest, grenze = t['bus_w'] - t.get('abzug_gemessen_w', 0), max(BILANZ_LEER_W, BILANZ_FEHLER * durch)
    L['minus'] = (L['minus'] + [int(t['bus_w'] < -grenze)])[-BILANZ_N:]
    if t['bus_w'] >= 0 and (rest >= BILANZ_LEER_W or g >= BILANZ_LEER_W and g - rest >= grenze or rest <= -grenze):
        L['leer'] = (L['leer'] + [int(rest < BILANZ_LEER_W)])[-BILANZ_N:]
    if not an:
        an = sum(L['leer']) >= BILANZ_AN or sum(L['minus']) >= MINUS_AN
    elif all(len(x) >= BILANZ_GUT and not any(x[-BILANZ_GUT:]) for x in L.values()):
        an, L = False, {'leer': [], 'minus': []}
    return dict(L, passt_nicht=an)


def bilanz(S, Z, r, ordner=None, merken=False):
    """-> r, oder r ohne Zahl mit dem Status 'PASST NICHT: ...'."""
    if not _BILANZ or S.get('zusatzakku'):
        return r
    alt, g = bilanz_gemerkt(ordner), geraete_w(S, Z)
    still = any(_watt(Z.get(e)) is None for e in S.get('ac') or [])
    ort = ort_weiter(alt, S, akku_ort(S, Z), still) if S.get('ort_pruefen') else {}
    durch = max([abs(v) for v in [_watt(Z.get(e)) for e in [S.get('netz'), S.get('pv')] + list(S.get('ac') or [])] + [akku_w(S, Z)] if v is not None] + [0.0])
    neu = dict(ort, **bilanz_weiter(alt, r, g, durch))
    if merken:   # gilt der Akku ab der naechsten Minute anders, beginnt die Zaehlung neu: die alten Minuten sagen ueber die neue Rechnung nichts
        bilanz_merken(dict(ort, leer=[], minus=[], passt_nicht=False) if ort.get('ort') != alt.get('ort') else neu, ordner)
    if not neu['passt_nicht'] or r.get('w') is None:
        return r
    t = r['teile']; rest = round(t['bus_w'] - t['abzug_gemessen_w'])
    return dict(r, w=None, teile=dict(t, geraete_w=int(round(g))), status='PASST NICHT: ' + (
        'Netz, PV und Akku ergeben zusammen %d W' % t['bus_w'] if t['bus_w'] < 0 else
        'abgezogen werden %d W, da sind aber nur %d W' % (t['abzug_gemessen_w'], t['bus_w']) if rest <= -BILANZ_LEER_W else
        'nach allen Abzuegen bleiben %d W, gemessene Geraete ziehen aber %d W' % (rest, round(g)) if rest < BILANZ_LEER_W <= g else 'die Messwerte haben eben noch nicht zusammengepasst'))
# --- /BILANZ_V1 ---


def standort_lesen():
    """-> dict mit den Entities, die die Rechnung braucht (je Rolle: entity_id, Liste oder None = kein Ding), oder wirft (ValueError mit Grund).
    Ein Standort, an dem pruefe() etwas meldet, ist ein Fehler -- nie ein Standort ohne Dinge."""
    p = basis_anlage.pruefe()
    if p:
        raise ValueError('Standort mit Befund: %s' % '; '.join(str(x) for x in p[:2]))

    def ein(k):
        try:
            return basis_anlage.ent(k)
        except basis_anlage.RolleFehlt:
            return None

    def li(k):
        try:
            return basis_anlage.liste(k) or None
        except basis_anlage.RolleFehlt:
            return None
    def platz(p):   # V2: ein Katalog ohne diesen Platz kippt nie die Grundlast -- rechne_wp meldet ihn (Zweitpruefer e2211b)
        try:
            return basis_anlage.hat_platz(p)
        except KeyError:
            return 'unbekannt'
    ab = [('wp.el_w', li('wp.el_w'), 1.0)] + [(k, ein(k), f) for k, f in (('heizstab.w', 1.0), ('auto.w', 1000.0))]
    for d in basis_anlage.dinge('verbraucher'):
        if (d['kennwerte'].get('ausser_grundlast') is True or d['kennwerte'].get('steuerbar') is True) and isinstance(d['rollen'].get('w'), str):   # V3: steuerbar
            ab.append(('verbraucher %s' % d['id'], d['rollen']['w'], 1.0))
    mess = [d['rollen']['w'] for d in basis_anlage.dinge('verbraucher') if isinstance(d['rollen'].get('w'), str) and d['rollen']['w'] not in [y for x in ab for y in (x[1] if isinstance(x[1], list) else [x[1]])]]   # BILANZ_V1
    aus, rein = ein('akku.entlade_w'), ein('akku.lade_w')
    netto = None if aus and rein else ein('akku.w_evcc')   # AKKU_NETTO_V1: nur eine Richtung gemessen -> die andere fehlte; dann gilt die Leistung mit Vorzeichen allein
    S = {'netz': ein('netz.w'), 'ac': li('pv.ac_w'), 'pv': ein('pv.w'), 'akku_aus': None if netto else aus, 'akku_ein': None if netto else rein, 'akku_netto': netto,
            'abzug': [x for x in ab if x[1]], 'sonne': 'sun.sun',
            'akku_fehlt': None if li('pv.ac_w') or netto or (aus and rein) or platz('hausakku') is not True else 'Entladen' if rein else 'Laden' if aus else 'Leistung',   # AKKU_FEHLT_V1
            'auto_evcc': ein('auto.w') if ein('auto.w') and _baustein('auto') else None,   # WEITERE_LADEPUNKTE_V1
            'schon': [x for _n, e, _f in ab if e for x in (e if isinstance(e, list) else [e])],   # STROMHEIZUNG_PLAN_V1
            'wp_schaetz': None if li('wp.el_w') else wp_schaetz_lesen(),   # WP_SCHAETZ_V1
            'wp_ding': platz('waermepumpe'), 'wp_phasen': li('wp.el_w'), 'wp_laeuft': ein('wp.verdichter'), 'mess': mess,   # V2
            'zusatzakku': platz('zusatzakku') is True or platz('pv_zusatzakku') is True}   # BILANZ_V1
    S['ort_pruefen'] = bool(_BILANZ and S['ac'] and (netto or (aus and rein)) and not S['zusatzakku'])   # AKKU_ORT_V1
    M = bilanz_gemerkt() if S['ort_pruefen'] else {}
    S['akku_draussen'] = M.get('ort') == 'draussen' and M.get('quellen') == _akku_quellen(S)
    return S


# --- WEITERE_LADEPUNKTE_V1 (V14, 23.12.2026): Haeuser mit mehreren Wallboxen an evcc ---
# Die Rolle auto.w nennt einen Ladepunkt; der Verteiler plant ab zwei Auto-Ladepunkten jeden (LADEPUNKTE_V1). Gemessen nachgestellt: Haus 600 W, am zweiten laedt ein Auto
# mit 11 kW -> Grundlast 11600 W, Status OK. Darum fragt die Grundlast evcc wie der Verteiler und zieht jeden weiteren ab. Mit einem Ladepunkt, ohne Baustein auto (nur
# gemessen) und ohne evcc rechnet sie wie V13. Rueckweg: _WEITERE_LADEPUNKTE = False.
_WEITERE_LADEPUNKTE = True
# GERAET_KEIN_AUTO_V1 (V16, 24.12.2026): nicht jeder Ladepunkt ist ein Auto. Ein Heizstab an evcc, den die App ueber einen eigenen Zaehler kennt, wurde zweimal abgezogen
# (Haus 600 W, Heizstab 2000 W -> Grundlast 0). Zwei Merkmale: evcc nennt ihn ein Dauergeraet (chargerFeatureIntegratedDevice: nie ein Fahrzeug), oder an ihm steckt kein
# Fahrzeug und er zieht soviel wie ein Heizstab oder Verbraucher, der schon abgezogen ist. Die Waermepumpe zaehlt dabei nicht: sie laeuft lange zwischen 1,4 und 5 kW, wo
# auch ein Gast-Auto laedt (Zweitpruefer: Haus 600 W, Grundlast 2900 W). Rueckweg: False.
_GERAET_KEIN_AUTO = True
GERAET_AB_W, GERAET_TOL_W, GERAET_TOL, GERAET_VERGISS = 100.0, 50.0, 0.05, 5
# KLEIN_LADER_V1 (V19, 27.12.2026): ein Maehroboter ist in evcc oft ein Fahrzeug an seinem Ladepunkt und in der App zugleich ein Verbraucher mit eigenem Zaehler (550 W Haus, 150 W Laden
# -> Grundlast 400 W). Ein Auto laedt mit mindestens 6 A (1,4 kW); darunter gilt auch mit Fahrzeug der Vergleich, darueber ist es sofort ein Auto
# und bleibt es, solange ein Fahrzeug daran haengt (IST_AUTO je Titel): am Ende einer Ladung liefe es sonst kurz so wenig wie ein Verbraucher und gaelte danach als einer.
AUTO_AB_W, IST_AUTO = 1000.0, -1
WEITERE = 'evcc.weitere_ladepunkte'   # Schluessel in den Zustaenden Z, keine Entity
EVCC_PORT, EVCC_FRIST_S = 7070, 4   # Port wie der Verteiler (AUTO_EVCC_PORT)


def _slug(t):
    """Titel eines Ladepunkts, wie ihn Home Assistant in die Namen der Entities schreibt (Umlaute ohne Punkte: Sued mit ue-Umlaut -> sud)."""
    t = unicodedata.normalize('NFKD', str(t or '').lower().replace('\xdf', 'ss'))
    return re.sub(r'[^a-z0-9]+', '_', ''.join(c for c in t if not unicodedata.combining(c))).strip('_')


def _wert_w(w):
    return float(w) if isinstance(w, (int, float)) and not isinstance(w, bool) and abs(w) < 100000.0 else 0.0


def ladepunkte_lesen(state):
    """evcc /api/state -> [{titel, slug, w (None = unlesbar), fahrzeug}] je Auto-Ladepunkt; Waermeerzeuger (chargerFeatureHeating) und Dauergeraete
    (chargerFeatureIntegratedDevice) zaehlen nicht. Wirft bei einer kaputten Antwort."""
    lps = state.get('result', state)['loadpoints']
    if not isinstance(lps, list):
        raise ValueError('evcc ohne Ladepunkte')
    out = []
    for i, x in enumerate(x for x in lps if isinstance(x, dict) and not x.get('chargerFeatureHeating') and not (_GERAET_KEIN_AUTO and x.get('chargerFeatureIntegratedDevice') and not x.get('esAus'))):   # LADEPUNKT_WAHL_V1: abgewaehlt heisst nicht gezeigt und nicht geplant; was dort laedt, ist trotzdem nicht der Verbrauch des Hauses
        w = x.get('chargePower')
        gut = isinstance(w, (int, float)) and not isinstance(w, bool) and abs(w) < 100000.0   # NaN faellt auch heraus
        out.append({'titel': str(x.get('title') or 'Ladepunkt %d' % (i + 1))[:40], 'slug': _slug(x.get('title')), 'w': max(0.0, float(w)) if gut else None,
                    'fahrzeug': bool(x.get('vehicleName')), 'geraet': max(0.0, _wert_w(x['esGeraet'].get('w'))) if isinstance(x.get('esGeraet'), dict) else None})   # W des Geraets, None = keines; KEIN_AUTO_V1 (basis/evcc_geraete.py)
    return out


def geraete_an_evcc(L, V, alt):
    """GERAET_KEIN_AUTO_V1: L = ladepunkte_lesen, V = [W der Verbraucher, die schon abgezogen sind], alt = {Titel: Minuten, die er zuletzt anders lief} -> ([die Ladepunkte,
    die einer davon sind], alt neu). Jeder Verbraucher erklaert einen Ladepunkt. Steht der Ladepunkt, gilt das letzte Mal; laeuft er GERAET_VERGISS Minuten anders als alle
    (evcc und der Zaehler lesen nicht im selben Augenblick), ist er keiner mehr. Gleiche Titel merkt sich niemand."""
    out, neu, frei, T = [], {}, list(V), [x['titel'] for x in L]
    for x in L if _GERAET_KEIN_AUTO else ():
        t = x['titel']; n = alt.get(t) if T.count(t) == 1 else None
        war = n == IST_AUTO or x['fahrzeug'] and (x['w'] or 0.0) >= AUTO_AB_W
        if war and T.count(t) == 1:
            neu[t] = IST_AUTO
        if war and x['fahrzeug']:
            continue
        n = None if war else n   # ohne Fahrzeug gilt wieder der Vergleich: evcc kann einem Heizstab kurz ein Fahrzeug zugeordnet haben
        if x['w'] is not None and x['w'] >= GERAET_AB_W:
            v = min(frei, key=lambda y: abs(y - x['w']), default=None)
            if v is not None and abs(v - x['w']) <= max(GERAET_TOL_W, GERAET_TOL * x['w']):
                frei.remove(v); n = 0
            elif n is not None:
                n = n + 1 if n < GERAET_VERGISS else None
        if n is not None:
            out.append(x)
            if T.count(t) == 1:
                neu[t] = n
    return out, neu


def _zaehler_namen(rolle_w, sl):
    """wie der Leistungszaehler dieses Ladepunkts in HA heissen kann: nach dem Muster der Rolle auto.w, sonst wie die evcc-Integration ihn nennt."""
    m = re.match(r'^(sensor\.evcc_)(.+)(_charge_power)(_\d+)?$', str(rolle_w))
    return list(dict.fromkeys(([m.group(1) + sl + m.group(3) + (m.group(4) or '')] if m else []) + ['sensor.evcc_%s_charge_power' % sl])) if sl else []


def ladepunkte_datei(ordner=None):
    return os.path.join(ordner or heim(), 'ladepunkte.json')


def ladepunkte_gemerkt(ordner=None):
    """-> [{titel, entity}] der Ladepunkte neben dem der Rolle auto.w, vom letzten Mal, als evcc antwortete (Leser: hier und modell.zg_quellen); entity None: kein
    Zaehler in HA gefunden, oder keiner der Ladepunkte ist sicher der der Rolle. [] ohne. Wirft nie."""
    try:
        with open(ladepunkte_datei(ordner), encoding='ascii') as f:
            return [{'titel': str(x['titel']), 'entity': x['entity'] if isinstance(x['entity'], str) else None} for x in json.load(f)['weitere']] if _WEITERE_LADEPUNKTE else []
    except Exception:
        return []


def geraete_gemerkt(ordner=None):
    """-> {Titel: Minuten} der Ladepunkte, die zuletzt ein schon abgezogener Verbraucher waren (geraete_an_evcc); {} ohne. Wirft nie."""
    try:
        with open(ladepunkte_datei(ordner), encoding='ascii') as f:
            return {str(k): int(v) for k, v in json.load(f)['geraete'].items()}
    except Exception:
        return {}


def _evcc_holen(url):
    import urllib.request
    ende = time.monotonic() + EVCC_FRIST_S; b = b''
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url, timeout=EVCC_FRIST_S) as a:
        while True:
            t = a.read1(65536)
            if not t:
                return json.loads(b.decode('utf-8'))
            b += t
            if time.monotonic() > ende or len(b) > 4000000:   # die Frist gilt fuer die ganze Antwort, nicht je Stueck
                raise ValueError('evcc antwortet zu langsam oder zu lang')


# --- AUTOS_V1 (V18, 27.12.2026): Name und Ladestand jedes Autos, auch der nicht angesteckten ---
# evcc nennt den Ladestand nur am Ladepunkt, also solange das Auto angesteckt ist (vehicles in /api/state traegt Titel und Groesse, keinen Ladestand; Quelltext evcc
# core/site_vehicles.go). Die Grundlast fragt evcc jede Minute; hier merkt sie sich je Auto den letzten Wert mit seiner Uhrzeit. Nur fuer die Anzeige: gerechnet wird damit nichts.
_AUTOS = True   # Rueckweg: False
AUTOS_MAX, AUTO_TITEL_MAX = 12, 40


def autos_datei(ordner=None):
    return os.path.join(ordner or heim(), 'autos.json')


def autos_lesen(ordner=None):
    """-> {'stand': ISO, 'autos': [...]} vom letzten Mal oder {}. Wirft nie."""
    try:
        with open(autos_datei(ordner), encoding='ascii') as f:
            d = json.load(f)
        return d if isinstance(d, dict) and isinstance(d.get('autos'), list) else {}
    except (OSError, ValueError):
        return {}


def autos_aus(state, rolle, alt, jetzt):
    """evcc /api/state + die gemerkten Autos alt + jetzt (ISO) -> [{id, name, soc (% | None), stand (ISO, von wann soc ist | None), angesteckt, laedt, w, rest_kwh, rolle}]: erst die
    angesteckten in der Folge der Ladepunkte, dann die uebrigen Fahrzeuge aus evcc. rolle: es haengt an dem Ladepunkt, den die Rolle auto.w misst (None: kein Ladepunkt aus evcc passt zu ihr, etwa weil ein Sensor des Herstellers sie misst). Ein angestecktes Auto, das evcc
    nicht kennt, heisst nach seinem Ladepunkt (id None, nichts wird gemerkt). Wirft bei einer kaputten Antwort."""
    st = state.get('result', state)
    zahl = lambda x, lo, hi: float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and lo <= x <= hi else None   # NaN faellt auch heraus
    text = lambda x: ' '.join(str(x).split())[:AUTO_TITEL_MAX] if isinstance(x, str) and x.strip() else None
    F = st.get('vehicles') if isinstance(st.get('vehicles'), dict) else {}
    mind = lambda k: (zahl(F[k].get('minSoc'), 0, 100) or 0.0) if isinstance(F.get(k), dict) else None   # Mindestladung (FAHRTAG_V1); evcc laesst das Feld weg, wenn keine eingestellt ist
    vor = {a['id']: a for a in alt if isinstance(a, dict) and isinstance(a.get('id'), str) and a['id']}
    L = [x for x in st['loadpoints'] if isinstance(x, dict) and not x.get('chargerFeatureHeating') and (x.get('esAus') or not x.get('chargerFeatureIntegratedDevice'))]
    meiner = [len(L) == 1 or str(rolle) in _zaehler_namen(rolle, _slug(x.get('title'))) for x in L]
    out = []
    for i, x in enumerate(L):
        if x.get('esAus') and not (x.get('connected') is True and x.get('vehicleName') in F):   # LADEPUNKT_WAHL_V1: dort nennt die Seite nur ein Auto, das evcc kennt; es hiesse sonst "nicht angesteckt"
            continue
        g = x.get('esGeraet')
        if isinstance(g, dict):   # KEIN_AUTO_V1: kein Auto, aber es haengt gerade an der Wallbox, und die Kachel soll es beim Namen nennen
            out.append({'id': str(g.get('id')), 'name': text(g.get('name')) or 'Ger\u00e4t', 'soc': None, 'stand': None, 'angesteckt': True, 'laedt': g.get('laedt') is True, 'w': zahl(g.get('w'), 0, 100000), 'rest_kwh': None,
                        'rolle': meiner[i] if any(meiner) else None, 'kein_auto': True})
        if x.get('connected') is not True:
            continue
        i_ = x['vehicleName'] if isinstance(x.get('vehicleName'), str) and x['vehicleName'] else None
        soc = zahl(x.get('vehicleSoc'), 0.5, 100)   # 0 heisst bei evcc: nicht bekannt
        a = {'id': i_, 'name': text((F.get(i_) or {}).get('title')) or text(x.get('vehicleTitle')) or (text(i_) if i_ else 'Auto an ' + (text(x.get('title')) or 'Ladepunkt %d' % (i + 1))), 'soc': soc, 'stand': jetzt if soc is not None else None,
             'angesteckt': True, 'laedt': x.get('charging') is True, 'w': zahl(x.get('chargePower'), 0, 100000), 'rest_kwh': None,
             'rolle': meiner[i] if any(meiner) else None, 'mindest': mind(i_)}
        r = zahl(x.get('chargeRemainingEnergy'), 1, 1000000)
        a['rest_kwh'] = round(r / 1000.0, 1) if r else None
        if soc is None and i_ in vor:
            a.update(soc=vor[i_].get('soc'), stand=vor[i_].get('stand'))
        out.append(a)
    da = {a['id'] for a in out}
    for k in F:
        if k not in da and isinstance(F[k], dict):
            v = vor.get(k) or {}
            out.append({'id': k, 'name': text(F[k].get('title')) or text(k) or 'Auto', 'soc': v.get('soc'), 'stand': v.get('stand'), 'angesteckt': False, 'laedt': False, 'w': None, 'rest_kwh': None, 'rolle': False, 'mindest': mind(k)})
    return out[:AUTOS_MAX]


def ladepunkte_wahl(state, rolle):
    """LADEPUNKT_WAHL_V1: -> [{titel, rolle, aus}] der Ladepunkte, unter denen die Einrichtung waehlen laesst (rolle wie in autos_aus: None, wenn keiner sicher der Wallbox der App ist)."""
    L = [x for x in state.get('result', state)['loadpoints'] if isinstance(x, dict) and not x.get('chargerFeatureHeating') and (x.get('esAus') or not x.get('chargerFeatureIntegratedDevice'))]
    M = [len(L) == 1 or str(rolle) in _zaehler_namen(rolle, _slug(x.get('title'))) for x in L]
    return [{'titel': str(x.get('title') or ''), 'rolle': m if any(M) else None, 'aus': x.get('esAus') is True} for x, m in zip(L, M)][:AUTOS_MAX]


def autos_merken(state, rolle, ordner=None, jetzt=None):
    """autos_aus -> autos.json (nur Anzeige: jeder Fehler laesst die Grundlast unberuehrt)."""
    if not _AUTOS:
        return
    try:
        t = jetzt or dt.datetime.now().astimezone().isoformat(timespec='seconds'); p = autos_datei(ordner)
        A = autos_aus(state, rolle, autos_lesen(ordner).get('autos') or [], t)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + '.neu', 'w', encoding='ascii') as f:
            f.write(json.dumps({'stand': t, 'autos': A, 'ladepunkte': ladepunkte_wahl(state, rolle)}) + '\n')
        os.replace(p + '.neu', p)
    except Exception:
        pass
# --- /AUTOS_V1 ---


def weitere_lesen(C, S, ordner=None, holen=None, Z=None):
    """-> Zustand fuer Z[WEITERE] {'state': 'OK' | 'AUSFALL', 'attributes': {'summe_w': W aller Auto-Ladepunkte zusammen | None}} oder None (hoechstens ein Ladepunkt:
    auto.w genuegt). rechne() zieht ab, was davon noch nicht in auto.w steckt -- dafuer muss niemand wissen, welcher Ladepunkt der der Rolle ist (umbenannt, Umlaut, eigener
    Zaehler). Ein Ladepunkt, dessen Zaehler schon als Verbraucher abgezogen wird oder der soviel zieht wie einer (geraete_an_evcc; Z = Zustaende), zaehlt nicht mit. Schweigt evcc, ist das nur bei mehreren ein Ausfall. Wirft nie."""
    if not _WEITERE_LADEPUNKTE or not S.get('auto_evcc'):
        return None
    rolle = S['auto_evcc']; alt = ladepunkte_gemerkt(ordner)
    try:
        roh = (holen or _evcc_holen)(re.sub(r':[0-9]+/?$', ':%d' % EVCC_PORT, C.url) + '/api/state')
        L = ladepunkte_lesen(roh)
    except Exception:   # der Text eines Fehlers koennte die Adresse nennen
        return {'state': 'AUSFALL', 'attributes': {'summe_w': None}} if alt else None
    autos_merken(roh, rolle, ordner)   # AUTOS_V1
    hier = [x for x in L if rolle in _zaehler_namen(rolle, x['slug'])] or L   # passt keiner zur Rolle (eigener Zaehler, umbenannt), kann es jeder sein: dann zaehlt, was evcc an Autos misst
    dran = sum(x['geraet'] or 0.0 for x in hier)   # KEIN_AUTO_V1: an dem Ladepunkt, den auto.w misst, haengt gerade ein Geraet, das kein Auto ist
    schon = (set(S.get('schon') or ()) | set(geraete_lesen(True))) - {rolle}   # GERAET_LESEN_V1: auch die Waerme-Geraete zieht rechne() schon ab
    dort = schon & {n for x in L for n in _zaehler_namen(rolle, x['slug'])}   # diese Zaehler sind selbst Ladepunkte
    L = [x for x in L if not schon & set(_zaehler_namen(rolle, x['slug']))]
    V = [abzug_w(e, f, Z or {}) for n, e, f in S.get('abzug') or () if n not in ('auto.w', 'wp.el_w') and e not in dort] + [w for _n, w, wie in stromheizung_abzug(Z or {}, set(S.get('schon') or ()) | dort) if wie == 'gemessen']   # die Nennleistung eines Schalters beweist nichts: ein Gast-Auto zieht oft dasselbe
    gem = geraete_gemerkt(ordner); weg, geraete = geraete_an_evcc([x for x in L if rolle not in _zaehler_namen(rolle, x['slug'])], [v for v in V if v is not None], gem)
    L = [x for x in L if not any(x is y for y in weg)]
    W = [x for x in L if rolle not in _zaehler_namen(rolle, x['slug'])] if len(L) > 1 else []
    neu = []
    for x in W:   # der Zaehler in HA: nur, wenn es ihn wirklich gibt
        e = next((a['entity'] for a in alt if a['titel'] == x['titel'] and a['entity'] in _zaehler_namen(rolle, x['slug'])), None) if len(W) < len(L) else None
        for n in _zaehler_namen(rolle, x['slug']) if e is None and len(W) < len(L) else ():
            try:
                e = e or (n if C.zustand(n) else None)
            except Exception:
                pass
        neu.append({'titel': x['titel'], 'entity': e})
    if neu != alt or geraete != gem:
        try:
            p = ladepunkte_datei(ordner)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p + '.neu', 'w', encoding='ascii') as f:
                f.write(json.dumps({'weitere': neu, 'geraete': geraete, 'stand': dt.datetime.now().astimezone().isoformat(timespec='seconds')}) + '\n')
            os.replace(p + '.neu', p)
        except OSError:
            pass
    if len(L) < 2 and not dran:
        return None
    return {'state': 'OK', 'attributes': dict({'summe_w': None if any(x['w'] is None for x in L) else sum(x['w'] for x in L)}, **({'geraet_w': dran} if dran else {}))}
# --- /WEITERE_LADEPUNKTE_V1 ---


def geraete_lesen(rein=False):
    """GERAET_LESEN_V1 (27.12.2026, Echtfall zweites Haus): die Entities, die stromheizung_abzug braucht (Messung, Kontakte, Thermostat). live_lesen las sie nie: der Strom solcher Geraete blieb im
    Hausverbrauch, und der Plan haette ihn nach PROFIL_TAGE noch einmal dazugerechnet. rein: nur die Zaehler. Wirft nie."""
    try:
        from basis import stromheizung
        from basis import warmwasser
        H = stromheizung.geraete(basis_anlage)
        r = [e for d in H + warmwasser.geraete(basis_anlage) for e in d['messung']]
        if not rein:
            r += [e for d in H if not d['messung'] for e in list(d['kontakte']) + [d['thermostat']] if e]
        return r
    except Exception:
        return []


def geraete_abgezogen(schon=()):
    """ABZUG_AB_V1: [(id, [Entities], ob ihr Zaehler ohnehin schon abgezogen wird)] der Heiz- und Warmwassergeraete, deren Strom rechne() vom Hausverbrauch abzieht. Wirft nie."""
    try:
        from basis import stromheizung
        from basis import warmwasser
        H, W = stromheizung.geraete(basis_anlage), warmwasser.geraete(basis_anlage)
        r = [(str(d['id']), list(d['messung'] or d['kontakte'] or ([d['thermostat']] if d['thermostat'] else []))) for d in H] + [(str(d['id']), list(d['messung'])) for d in W]
        return [(i, E, any(e in schon for e in E)) for i, E in r if E]
    except Exception:
        return []


def stromheizung_abzug(Z, schon, jetzt=None):
    """STROMHEIZUNG_PLAN_V1 (22.12.2026, BAU_2026-12-88): [(Name, W oder None, wie)] je elektrischer Heizung im Plan: gemessen, sonst Nennleistung bei geschlossenem
    Schalter. Ohne solches Geraet []. Wirft nie (dann bleibt der Strom in der Grundlast)."""
    try:
        from basis import stromheizung
        from basis import warmwasser
        return stromheizung.abzug(basis_anlage, Z, schon, os.path.expanduser('~'), jetzt) + warmwasser.abzug(basis_anlage, Z, set(schon) | {e for d in stromheizung.geraete(basis_anlage) for e in d['messung']})   # ein gemeinsamer Zaehler nur einmal
    except Exception:
        return []


def abzug_w(e, f, Z):
    """-> W eines Eintrags aus S['abzug']; None = unlesbar. Phasen (Liste): Betrag, wegen der Einbaurichtung; einzeln: geklemmt"""
    vs = [_watt(Z.get(x)) if f == 1.0 else _zahl(Z.get(x)) for x in (e if isinstance(e, list) else [e])]   # MESSUNG_KW_V1: der eigene Zaehler eines Geraets darf in kW zaehlen (auto.w ist im Katalog kW, dort rechnet f)
    if any(v is None for v in vs):
        return None
    return (sum(abs(v) for v in vs) if isinstance(e, list) else max(0.0, vs[0])) * f


def rechne(S, Z, jetzt=None):
    """S = standort_lesen(), Z = {entity_id: zustand} -> dict (w: int oder None, weg, status, teile). Wirft nie."""
    try:
        teile = {}
        netz = _zahl(Z.get(S['netz'])) if S['netz'] else None
        if netz is None:
            return {'w': None, 'weg': None, 'status': 'FEHLER: Netz unlesbar (%s)' % (S['netz'] or 'keine Rolle netz.w'), 'teile': {}}
        teile['netz_w'] = round(netz)
        nachts = {'below_horizon': True, 'above_horizon': False}.get((Z.get(S.get('sonne')) or {}).get('state'))
        hoehe = _hoehe(Z.get(S['sonne'])) if nachts is False else None   # DAEMMERUNG_V1: die Hoehe zaehlt nur bei Sonne ueber dem Horizont (nachts wie V3)
        if S['ac']:
            weg = 'Knoten'; summe = 0.0; still = 0; daemmer = 0
            for e in S['ac']:
                v = _watt(Z.get(e))
                if v is None:
                    if hoehe is not None:
                        teile['sonne_grad'] = hoehe
                    if nachts is False and hoehe is not None and hoehe < DAEMMERUNG_GRAD:   # DAEMMERUNG_V1: Daemmerung -> 0, nie OK
                        daemmer += 1; v = 0.0
                    elif nachts is not True:
                        return {'w': None, 'weg': weg, 'status': 'FEHLER: Wechselrichter %s unlesbar %s' % (e, ('bei Tag' + _bei_hoehe(hoehe)) if nachts is False else '(Sonnenstand unlesbar)'), 'teile': teile}
                    else:
                        still += 1; v = 0.0
                summe += v
            teile['wr_w'] = round(summe); teile['wr_n'] = len(S['ac']); teile['wr_nachts_still'] = still
            if daemmer:   # DAEMMERUNG_V1: nur mit stillen Wechselrichtern -- am Tag sind die teile wie V3
                teile['wr_daemmerung_still'] = daemmer
            bus = netz + summe
            if S.get('akku_draussen'):   # AKKU_ORT_V1
                a_ = akku_w(S, Z)
                if a_ is None:
                    return {'w': None, 'weg': weg, 'status': 'FEHLER: Leistung des Hausakkus unlesbar', 'teile': teile}
                teile['akku_dazu_w'] = round(a_); bus += a_
        else:
            weg = 'A'; bus = netz
            for k, sg in (('pv', 1.0), ('akku_aus', 1.0), ('akku_ein', -1.0), ('akku_netto', 1.0)):
                if S.get(k):
                    v = _zahl(Z.get(S[k]))
                    if v is None and k == 'pv' and (nachts or hoehe is not None and hoehe < DAEMMERUNG_GRAD):   # PV_SCHLAEFT_V1: wie beim Ausgang oben -- viele Wechselrichter melden nachts nichts
                        teile.update({'wr_n': 1, 'wr_nachts_still': 1} if nachts else {'wr_n': 1, 'wr_nachts_still': 0, 'wr_daemmerung_still': 1, 'sonne_grad': hoehe})
                        v = 0.0
                    if v is None:
                        return {'w': None, 'weg': weg, 'status': 'FEHLER: %s unlesbar (%s)' % (k, S[k]), 'teile': teile}
                    teile[k + '_w'] = round(v); bus += sg * v
        teile['bus_w'] = round(bus)
        abz = 0.0; aus = []; je = {}
        for name, e, f in S['abzug']:   # e: eine Entity oder eine Liste (Summe, z. B. je Phase); ein toter Eintrag macht den ganzen Abzug unlesbar
            a_ = abzug_w(e, f, Z)
            if a_ is None:
                aus.append(name); continue
            abz += a_
            je[name] = int(round(a_))   # ABZUG_JE_V1 (V8): je Teil, was nicht in der Grundlast steckt -- die Kachel Verbrauch nennt es als laufendes Geraet
        if Z.get(WEITERE):   # WEITERE_LADEPUNKTE_V1: was die Ladepunkte zusammen mehr ziehen als auto.w; in abzug_je beim Auto, der Hausverbrauch nennt eine Zahl
            g_ = (Z[WEITERE].get('attributes') or {}).get('summe_w')
            if g_ is None:
                aus.append('weitere Ladepunkte in evcc')
            else:
                mehr = g_ - sum(max(0.0, (_zahl(Z.get(e)) or 0.0) * f) for n, e, f in S['abzug'] if n == 'auto.w')
                mehr = max(-((Z[WEITERE].get('attributes') or {}).get('geraet_w') or 0.0), mehr)   # KEIN_AUTO_V1: was in auto.w der Strom eines Geraets ist, gehoert zum Haus -- hoechstens soviel, wie evcc an ihm misst; ein Auto, das nur auto.w kennt, bleibt abgezogen
                abz += mehr
                je['auto.w'] = je.get('auto.w', 0) + int(round(mehr))
        teile['abzug_gemessen_w'] = round(abz)   # BILANZ_V1: ohne die geschaetzten Teile unten
        geschaetzt = None
        if S.get('wp_schaetz'):   # WP_SCHAETZ_V1: nicht in abzug_je -- dort stehen gemessene, laufende Geraete
            g_, geschaetzt = wp_schaetzen(S['wp_schaetz'], Z, jetzt)
            if g_ is not None:
                abz += g_
                teile['wp_geschaetzt_w'] = int(round(g_))
                geschaetzt = 'Waermepumpe ohne Stromzaehler, geschaetzt %d W abgezogen' % round(g_)
        heizt = stromheizung_abzug(Z, S.get('schon') or (), jetzt)   # STROMHEIZUNG_PLAN_V1: der Plan rechnet diese Heizungen selbst dazu
        for name, v, _wie in heizt:
            if v is None:
                aus.append(name); continue
            abz += v
            je[name] = int(round(v))
        teile['abzug_w'] = round(abz)
        teile['abzug_je'] = je
        w = int(round(max(0.0, bus - abz)))
        st = []
        if aus:
            st.append('AUSFALL: %s unlesbar, als 0 gerechnet (Grundlast zu hoch)' % ', '.join(aus))
        if bus < 0:   # V3 SPITZE_V1: ein negativer Knoten (PV-Rampe: Netz und Wechselrichter nicht gleichzeitig gelesen) -- der Sensor haelt seinen
            st.append('SPITZE: Knoten %d W negativ, letzter Wert gilt' % round(bus))   # letzten Wert wie die Vorlage (nachrichten sendet keinen Zustand)
        if _still_text(teile):   # NACHT wie V3; V4 DAEMMERUNG_V1: DAEMMERUNG
            st.append(_still_text(teile))
        if geschaetzt:   # WP_SCHAETZ_V1
            if geschaetzt.startswith('AUSFALL'):
                st.insert(0, geschaetzt)
            else:
                st.append(geschaetzt if st else 'OK: ' + geschaetzt)
        if S.get('akku_fehlt'):   # AKKU_FEHLT_V1: gerechnet wird wie immer, aber niemand soll die Zahl fuer genau halten
            x = 'Hausakku: %s misst niemand, %s' % (S['akku_fehlt'], 'sein Entladen fehlt im Verbrauch' if S['akku_fehlt'] == 'Entladen' else 'sein Laden zaehlt als Verbrauch')
            st.append(x if st else 'OK: ' + x)
        if 'akku_dazu_w' in teile:   # AKKU_ORT_V1
            x = 'Hausakku zaehlt dazu, er steckt nicht im Wert der Wechselrichter'
            st.append(x if st else 'OK: ' + x)
        st = ' . '.join(st) or 'OK'
        return {'w': w, 'weg': weg, 'status': st, 'teile': teile}
    except Exception as x:
        return {'w': None, 'weg': None, 'status': ('FEHLER: %s: %s' % (type(x).__name__, x))[:160], 'teile': {}}


def rechne_bus(r):
    """V2: Hausverbrauch am AC-Bus aus der Rechnung der Grundlast (teile bus_w): max(0, bus_w) in W; ohne bus_w keine Zahl mit dem Status der
    Grundlast (Netz oder Wechselrichter unlesbar). Die Abzuege beruehren den Bus nicht; NACHT (V4: und DAEMMERUNG) bleibt im Status. Wirft nie."""
    t = r.get('teile') or {}
    if not isinstance(t.get('bus_w'), (int, float)):
        return {'w': None, 'status': str(r.get('status') or 'FEHLER')[:160], 'quelle': r.get('weg')}
    st = _still_text(t) or 'OK'   # V4 DAEMMERUNG_V1: NACHT oder DAEMMERUNG wie die Grundlast
    if str(r.get('status') or '').startswith('PASST NICHT'):   # BILANZ_V1
        return {'w': None, 'status': r['status'], 'quelle': r.get('weg')}
    if t['bus_w'] < 0:   # Zweitpruefer e2211b: ein negativer Knoten (PV-Rampe, Auszug nicht gleichzeitig) ist nie OK
        st = 'SPITZE: Bus negativ (%d W), als 0' % t['bus_w'] + ('' if st == 'OK' else ' . ' + st)
    return {'w': int(max(0, t['bus_w'])), 'status': st, 'quelle': r.get('weg')}


def rechne_wp(S, Z):
    """V2: Stromaufnahme der Waermepumpe in W -> {w, status, quelle}. Kaskade (Kopf der Datei): Phasen (Summe der Betraege) . Verdichter aus -> 0 .
    Verdichter an -> keine Zahl (keine Schaetzung) . unlesbar -> keine Zahl. Ohne Ding am Platz waermepumpe: 0, Status AUS. Wirft nie."""
    try:
        if S.get('wp_ding') == 'unbekannt':
            return {'w': None, 'status': 'FEHLER: Platz waermepumpe nicht im Katalog', 'quelle': None}
        if not S.get('wp_ding'):
            return {'w': 0, 'status': 'AUS: keine Waermepumpe an diesem Standort', 'quelle': 'kein Ding'}
        ph = S.get('wp_phasen') or []
        vs = [_zahl(Z.get(e)) for e in ph]
        if ph and all(v is not None for v in vs):
            return {'w': int(round(sum(abs(v) for v in vs))), 'status': 'OK', 'quelle': 'phasen'}
        warum = 'Phasen unlesbar' if ph else 'ohne Phasen-Messung'
        k = (Z.get(S['wp_laeuft']) or {}).get('state') if S.get('wp_laeuft') else None
        if k == 'off':
            return {'w': 0, 'status': ('AUSFALL: %s, Verdichter aus, als 0' % warum) if ph else 'OK: ohne Phasen-Messung, Verdichter aus', 'quelle': 'aus'}
        if k == 'on':
            return {'w': None, 'status': 'AUSFALL: %s, Verdichter an (keine Schaetzung)' % warum, 'quelle': None}
        return {'w': None, 'status': 'FEHLER: %s, Verdichter %s' % (warum, 'unlesbar' if S.get('wp_laeuft') else 'ohne Rolle wp.verdichter'), 'quelle': None}
    except Exception as x:
        return {'w': None, 'status': ('FEHLER: %s: %s' % (type(x).__name__, x))[:160], 'quelle': None}


def ergebnis(Z, merken=False, ordner=None):
    """Standort lesen und rechnen -> dict mit version und stand; V2 dazu bus und wp. merken: BILANZ_V1 schreibt sein Urteil fuer den naechsten Lauf (nur --cron)."""
    try:
        Z = basis_anlage.umkehren_zustaende(Z)   # UMKEHREN_V1 (ANLAGE_V8): umgekehrte Messwandler des Standorts -- hier, wo die Werte hereinkommen
        S = standort_lesen()
        r = bilanz(S, Z, rechne(S, Z), ordner, merken)
        r['bus'] = rechne_bus(r)
        r['wp'] = rechne_wp(S, Z)
    except Exception as x:
        r = {'w': None, 'weg': None, 'status': ('FEHLER: Standort unlesbar: %s' % x)[:160], 'teile': {}}
        r['bus'] = {'w': None, 'status': r['status']}
        r['wp'] = {'w': None, 'status': r['status'], 'quelle': None}
    r['version'] = VERSION
    r['stand'] = dt.datetime.now().astimezone().isoformat(timespec='seconds')
    return r


def zeile(r):
    return 'GRUNDLAST %s . Weg %s . %s' % ('%d W' % r['w'] if r['w'] is not None else 'ohne Zahl', r['weg'] or '-', r['status'])


def zeile2(r):
    """V2: die zwei weiteren Sensoren in einer Zeile."""
    z = lambda x: ('%d W' % x['w'] if x.get('w') is not None else 'ohne Zahl') + ' . ' + str(x.get('status'))
    return 'BUS %s . WP_AUFNAHME %s' % (z(r.get('bus') or {}), z(r.get('wp') or {}))


def nachrichten(r):
    """-> [(topic, text, retain)] fuer basis.publish.mqtt_senden: Discovery, Verfuegbarkeit (immer online -- offline verbirgt die Attribute),
    Zustand (ohne Zahl 'None' = unknown in HA), Attribute."""
    m = [(CONFIG_TOPIC, json.dumps(CONFIG), True), (T_VERF, 'online', True), (T_STATE, str(r['w']) if r['w'] is not None else 'None', True)]
    if 'SPITZE' in str(r.get('status') or ''):   # V3: der Zustand bleibt (retained, expire_after 300 s: eine Spitze ueber 5 min macht den Sensor unavailable)
        m = m[:2]
    m.append((T_ATTR, json.dumps({k: r[k] for k in ('status', 'weg', 'teile', 'stand', 'version')}), True))
    for d, x in ((BUS, r.get('bus')), (WPA, r.get('wp'))):   # V2
        if not isinstance(x, dict):
            continue
        m += [(d['config'], json.dumps(_config(d)), True), (d['state'], str(x['w']) if x.get('w') is not None else 'None', True),
              (d['attr'], json.dumps({'status': x.get('status'), 'quelle': x.get('quelle'), 'stand': r.get('stand'), 'version': r.get('version')}), True)]
    return m


def statuslog(r, ordner=None):
    """jeder Wechsel des Status (und von Zahl zu keiner Zahl) eine Zeile in ~/grundlast/status.log; wirft nie."""
    try:
        d = ordner or os.path.join(os.path.expanduser('~'), 'grundlast')
        os.makedirs(d, exist_ok=True)
        k = '%s|%s|%s' % (''.join(c for c in re.sub(r'-(?=\d)', '', str(r['status'])) if not c.isdigit()), r['w'] is None, (r.get('wp') or {}).get('status'))   # V3: ohne Ziffern (SPITZE nennt Watt); V4 DAEMMERUNG_V1: ohne Vorzeichen (die Sonnenhoehe geht durch 0)
        lp = os.path.join(d, 'letzt.txt')
        alt = open(lp).read() if os.path.exists(lp) else None
        if k != alt:
            with open(os.path.join(d, 'status.log'), 'a') as f:
                f.write('%s %s . %s\n' % (r['stand'], zeile(r), zeile2(r)))
            open(lp, 'w').write(k)
    except Exception:
        pass


def schatten_ablegen(r, ordner=None):
    """SCHATTEN_DATEI_V1: das Ergebnis dieses Laufs als Datei ~/grundlast/schatten.json (atomar; die App liefert sie in ihrer Auskunft aus, der
    Rechner vergleicht). Kein Netz. -> rc 0, bei einem Schreibfehler rc 1 mit einer Zeile."""
    try:
        d = ordner or os.path.join(os.path.expanduser('~'), 'grundlast')
        os.makedirs(d, exist_ok=True)
        aus = {'fassung': SCHATTEN_FASSUNG, 'version': r.get('version'), 'stand': r.get('stand'), 'w': r.get('w'), 'status': r.get('status'),
               'weg': r.get('weg'), 'teile': {k: v for k, v in (r.get('teile') or {}).items() if not isinstance(v, dict)}, 'bus': {k: (r.get('bus') or {}).get(k) for k in ('w', 'status')},
               'wp': {k: (r.get('wp') or {}).get(k) for k in ('w', 'status')}}
        tmp = os.path.join(d, 'schatten.json.neu')
        with open(tmp, 'w', encoding='ascii') as f:
            f.write(json.dumps(aus, ensure_ascii=True, sort_keys=True) + '\n')
        os.replace(tmp, os.path.join(d, 'schatten.json'))
        return 0
    except Exception as x:
        print('%s %s ABBRUCH: Schatten-Datei (%s: %s)' % (VERSION, r.get('stand'), type(x).__name__, str(x)[:120]))
        return 1


def meldet(umg=None):
    """MELDEN_APP_V1 (V7): meldet die App selbst? Nur ES_SCHATTEN=1 UND ES_MELDET=1 (genau '1'); ES_MELDET allein gilt nicht. Gelesen je Aufruf."""
    u = os.environ if umg is None else umg
    return u.get('ES_SCHATTEN') == '1' and u.get('ES_MELDET') == '1'


def melden_fehlt(umg=None):
    """MELDEN_APP_V1 (V7): '' wenn MQTT_HOST und MQTT_USER in der Umgebung stehen (nicht aus ~/.wp_env), sonst der Grund -- nie eine Vorgabe-Adresse."""
    u = os.environ if umg is None else umg
    f = [k for k in ('MQTT_HOST', 'MQTT_USER') if not str(u.get(k) or '').strip()]
    return ('MELDEN_APP_V1: ES_MELDET ohne %s in der Umgebung -- keine Vorgabe-Adresse, nichts gesendet' % ' und '.join(f)) if f else ''


def ueber_tor(umg=None):
    """MELDEWEG_V1 (V13): das Haus hat keinen MQTT-Broker -- die App setzt neben ES_MELDET=1 auch ES_MELDEWEG=tor."""
    u = os.environ if umg is None else umg
    return meldet(u) and u.get('ES_MELDEWEG') == 'tor'


def tor_zustaende(r, letzter=None, jetzt=None):
    """MELDEWEG_V1 (V13): -> [(Rolle, {'state', 'attributes'}, Frist in s oder None)] -- die Zustaende, die HA aus nachrichten(r) bildet. Eine Spitze laesst
    den Zustand stehen, bis seine Frist um ist: letzter = {'w', 'um'} des letzten gemeldeten Werts. Ohne Zahl 'unknown', wie bei MQTT."""
    t = time.time() if jetzt is None else jetzt
    frist = CONFIG['expire_after']

    def koerper(name, zustand, attr):
        a = {'state_class': CONFIG['state_class']}
        a.update(attr)
        a.update(unit_of_measurement=CONFIG['unit_of_measurement'], device_class=CONFIG['device_class'], friendly_name='%s %s' % (CONFIG['device']['name'], name))
        return {'state': zustand, 'attributes': a}
    s = lambda w: str(w) if w is not None else 'unknown'
    zst, f = s(r['w']), frist
    if 'SPITZE' in (r.get('status') or ''):
        rest = frist - (t - letzter['um']) if letzter else 0
        zst, f = (s(letzter['w']), max(1, int(rest))) if 0 < rest <= frist else ('unavailable', None) if letzter else ('unknown', None)
    out = [('haus.grundlast_kw', koerper(CONFIG['name'], zst, {k: r[k] for k in ('status', 'weg', 'teile', 'stand', 'version')}), f)]
    for rolle, d, x in (('aus.hausverbrauch_bus', BUS, r.get('bus')), ('aus.wp_aufnahme', WPA, r.get('wp'))):
        if isinstance(x, dict):
            out.append((rolle, koerper(d['name'], s(x.get('w')), {'status': x.get('status'), 'quelle': x.get('quelle'), 'stand': r.get('stand'), 'version': r.get('version')}), frist))
    return out


def tor_senden(r, ordner=None, post=None):
    """MELDEWEG_V1 (V13): die drei Sensoren durch das Schreibtor der App (ZUSTAND_URL, nur 127.0.0.1). -> rc 0, sonst 1 mit einer Zeile je Fehler."""
    import schatten_rest
    p = os.path.join(ordner or os.path.join(os.path.expanduser('~'), 'grundlast'), 'gemeldet.json')
    try:
        with open(p, encoding='ascii') as f:
            letzter = json.load(f)
        letzter = {'w': letzter['w'], 'um': float(letzter['um'])}
    except Exception:   # noqa: BLE001 -- noch nie gemeldet
        letzter = None
    jetzt = time.time()
    try:
        url = schatten_rest.tor_url(os.environ.get('ZUSTAND_URL', ''))
    except schatten_rest.SchattenFehler as x:
        print('%s %s ABBRUCH: %s' % (VERSION, r['stand'], x))
        return 1
    if post is None:
        import requests
        post = requests.post
    fehler = 0
    for rolle, k, frist in tor_zustaende(r, letzter, jetzt):
        kopf = {'Authorization': 'Bearer ' + os.environ.get('HASS_TOKEN', ''), 'Content-Type': 'application/json'}
        if frist:
            kopf['X-Schreibtor-Verfall-S'] = str(frist)
        try:
            a = post(url + '/api/states/' + basis_anlage.ent(rolle), data=json.dumps(k), timeout=10, headers=kopf)
            if a.status_code not in (200, 201):
                try:
                    g = str(a.json().get('grund') or '')
                except Exception:   # noqa: BLE001
                    g = ''
                raise RuntimeError('HTTP %s %s' % (a.status_code, g))
            if rolle == 'haus.grundlast_kw' and 'SPITZE' not in str(r.get('status') or ''):
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p + '.neu', 'w', encoding='ascii') as f:
                    json.dump({'w': r['w'], 'um': jetzt}, f)
                os.replace(p + '.neu', p)
        except Exception as x:   # noqa: BLE001 -- ein Sensor haelt die anderen nicht auf
            fehler = 1
            print('%s %s ABBRUCH: %s nicht gemeldet (%s: %s)' % (VERSION, r['stand'], rolle, type(x).__name__, str(x)[:160]))
    return fehler


def live_lesen():
    """-> (HA, Zustaende der gebrauchten Entities). Einzelabfragen (zustand: 404 -> None = tot)."""
    from basis import ha as basis_ha, zugang
    C = basis_ha.HA(*zugang.ha_zugang(env=zugang.umgebung()), timeout=5)
    try:
        S = standort_lesen()
    except Exception:
        return C, {}
    eids = [S['netz'], S['pv'], S['akku_aus'], S['akku_ein'], S.get('akku_netto'), S['sonne'], S['wp_laeuft'], (S.get('wp_schaetz') or {}).get('plan')] + list(S['ac'] or []) + list(S['wp_phasen'] or []) + [x for _, e, _ in S['abzug'] for x in (e if isinstance(e, list) else [e])] + geraete_lesen()   # GERAET_LESEN_V1
    Z = {}
    for e in eids:
        if e and e not in Z:
            Z[e] = C.zustand(e)
    w = weitere_lesen(C, S, Z=Z)   # WEITERE_LADEPUNKTE_V1
    if w:
        Z[WEITERE] = w
    if _BILANZ and S.get('mess') and not S.get('zusatzakku'):   # BILANZ_V1: die uebrigen Geraete fragt nur, wer sie braucht (kaum Verbrauch, oder die Werte passten eben noch nicht)
        r = rechne(S, basis_anlage.umkehren_zustaende(Z)); t = r.get('teile') or {}
        if r.get('w') is not None and t['bus_w'] - t['abzug_gemessen_w'] < BILANZ_LEER_W:
            for e in S['mess']:
                try:
                    Z.setdefault(e, None); Z[e] = Z[e] or C.zustand(e)
                except Exception:   # noqa: BLE001 -- ein Geraet ohne Wert zaehlt nicht; die Grundlast haengt nicht daran
                    pass
    return C, Z


def selbsttest():
    ok = [0, 0]

    def ck(c, t):
        ok[0 if c else 1] += 1
        if not c:
            print('  [FEHL] %s' % t)
    st = lambda v: {'state': v}
    S = {'netz': 'n', 'ac': ['a1', 'a2'], 'pv': 'p', 'akku_aus': 'ka', 'akku_ein': 'ke', 'abzug': [('wp.el_w', ['wp1', 'wp2'], 1.0), ('heizstab.w', 'hs', 1.0), ('auto.w', 'au', 1000.0)], 'sonne': 's'}
    Z = {'n': st('800'), 'a1': st('1200'), 'a2': st('300'), 'p': st('9999'), 'ka': st('9999'), 'ke': st('9999'), 'wp1': st('1000'), 'wp2': st('500'), 'hs': st('200'), 'au': st('0.1'),
         's': st('above_horizon')}
    r = rechne(S, Z)
    ck(r['w'] == 800 + 1500 - 1500 - 200 - 100 and r['weg'] == 'Knoten' and r['status'] == 'OK', 'Knoten: Netz + WR - Abzuege %s' % r)
    ck(r['teile']['abzug_je'] == {'wp.el_w': 1500, 'heizstab.w': 200, 'auto.w': 100} and r['teile']['abzug_w'] == 1800, 'V8 abzug_je: je Teil die Watt, Summe = abzug_w %s' % r['teile'])
    r_ = rechne(S, dict(Z, hs=st('unavailable'), wp1=st('-700')))
    ck(r_['teile']['abzug_je'] == {'wp.el_w': 1200, 'auto.w': 100} and 'heizstab.w unlesbar' in r_['status'], 'V8 abzug_je: Phasen als Betrag, ein toter Teil fehlt (nie 0) %s' % r_['teile'])
    kw_ = lambda v, u: {'state': v, 'attributes': {'unit_of_measurement': u}}   # ZWEI_WR_V1
    for a1, a2 in ((kw_('1.2', 'kW'), kw_('0.3', 'kW')), (kw_('1.2', ' kW '), kw_('300', 'W')), (kw_('0.0012', 'MW'), kw_('300000', 'mW')), (kw_('1200', None), {'state': '300', 'attributes': None})):
        r_ = rechne(S, dict(Z, a1=a1, a2=a2))
        ck(r_['w'] == rechne(S, Z)['w'] and r_['teile']['wr_w'] == 1500 and r_['status'] == 'OK', 'ZWEI_WR_V1 jeder Wechselrichter in seiner Einheit %s' % r_)
    r_ = rechne(S, dict(Z, a1=kw_('-1.2', 'kW'), a2=kw_('unavailable', 'kW'), s=st('below_horizon'), n=st('4000')))
    ck(r_['teile']['wr_w'] == -1200 and r_['teile']['wr_nachts_still'] == 1 and r_['w'] == 1000, 'ZWEI_WR_V1 ein Hybrid laedt nachts aus dem Netz, der andere schlaeft %s' % r_)
    r = rechne(dict(S, ac=None), Z)
    ck(r['w'] == int(800 + 9999 + 9999 - 9999 - 1800) and r['weg'] == 'A', 'Weg A ohne Wechselrichter-Liste %s' % r)
    pn_ = lambda s_, h_=None, **m: rechne(dict(S, ac=None, abzug=[]), dict(Z, **dict({'ka': st('500'), 'ke': st('0'), 'p': st('unavailable'), 's': {'state': s_, 'attributes': {'elevation': h_}}}, **m)))   # PV_SCHLAEFT_V1 (V11)
    ck((pn_('below_horizon')['w'], pn_('below_horizon')['status']) == (1300, 'NACHT: 1 von 1 Wechselrichtern still, als 0') and pn_('above_horizon', 3.0)['w'] == 1300 and pn_('above_horizon', 3.0)['status'].startswith('DAEMMERUNG: 1 von 1')
       and rechne_bus(pn_('below_horizon'))['status'].startswith('NACHT'), 'V11 schlaeft die PV-Leistung nachts, zaehlt sie 0 %s' % pn_('below_horizon'))
    ck([pn_(*x)['w'] for x in (('above_horizon', 30.0), ('above_horizon',), ('unavailable',))] == [None] * 3 and pn_('below_horizon', ka=st('unavailable'))['w'] is None and 'pv unlesbar' in pn_('above_horizon', 30.0)['status'],
       'V11 am Tag, ohne Sonnenstand und beim Akku bleibt es ein Ausfall')
    N_ = dict(S, ac=None, akku_aus=None, akku_ein=None, akku_netto='kn', abzug=[])   # AKKU_NETTO_V1 (V9)
    r, r_ = rechne(N_, dict(Z, n=st('-2400'), p=st('9200'), kn=st('-2500'))), rechne(N_, dict(Z, n=st('0'), p=st('0'), kn=st('500')))
    ck(r['w'] == 4300 and r['teile']['akku_netto_w'] == -2500 and r_['w'] == 500 and r_['status'] == 'OK', 'V9 Akku nur ueber die Wallbox-Steuerung: laden ist kein Verbrauch, entladen zaehlt %s %s' % (r, r_))
    ck(rechne(N_, dict(Z, kn=st('unavailable')))['w'] is None and 'akku_netto unlesbar' in rechne(N_, dict(Z, kn=st('unavailable')))['status'], 'V9 Akku-Leistung tot -> keine Zahl')
    ck(rechne(dict(N_, akku_netto=None), Z)['teile'].get('akku_netto_w') is None, 'V9 ohne die Rolle wie V8')
    F_ = [rechne(dict(N_, akku_netto=None, akku_fehlt=x), Z) for x in (None, 'Leistung', 'Laden', 'Entladen')]   # AKKU_FEHLT_V1 (V11)
    ck(len({r_['w'] for r_ in F_}) == 1 and [r_['status'] for r_ in F_] == ['OK', 'OK: Hausakku: Leistung misst niemand, sein Laden zaehlt als Verbrauch', 'OK: Hausakku: Laden misst niemand, sein Laden zaehlt als Verbrauch',
       'OK: Hausakku: Entladen misst niemand, sein Entladen fehlt im Verbrauch'], 'V11 ohne Akku-Leistung dieselbe Zahl, der Status sagt es %s' % [r_['status'] for r_ in F_])
    t0 = dt.datetime(2026, 12, 22, 5, 30, tzinfo=dt.timezone(dt.timedelta(hours=1)))   # WP_SCHAETZ_V1 (V10)
    D_ = {'netz': 'n', 'ac': None, 'abzug': [], 'sonne': 's', 'wp_schaetz': {'art': 'direkt', 'cop': 3.4, 'plan': 'wp48'}}
    P_ = {'state': '50', 'attributes': {'zeiten': ['2026-12-22T%02d:00:00+01:00' % h for h in (4, 5, 6)], 'waermebedarf_kwh': [1.7, 3.4, 6.8]}}
    r = rechne(D_, {'n': st('1500'), 'wp48': P_}, t0)
    ck(r['w'] == 500 and r['teile']['wp_geschaetzt_w'] == 1000 and r['teile']['abzug_w'] == 1000 and r['teile']['abzug_je'] == {} and r['status'].startswith('OK: Waermepumpe ohne Stromzaehler'),
       'V10 ohne Puffer: Waermebedarf der Stunde / cop, nicht als laufendes Geraet %s' % r)
    ck(rechne(D_, {'n': st('300'), 'wp48': P_}, t0)['w'] == 0, 'V10 nie unter 0')
    for z_, t_ in ((None, 'kein Waermeplan'), (st('unavailable'), 'kein Waermeplan'), (dict(P_, attributes={}), 'ohne diese Stunde'),
                   (dict(P_, attributes=dict(P_['attributes'], waermebedarf_kwh=[1.7, None, 6.8])), 'ohne diese Stunde')):
        r = rechne(D_, {'n': st('1500'), 'wp48': z_}, t0)
        ck(r['w'] == 1500 and 'wp_geschaetzt_w' not in r['teile'] and r['status'].startswith('OK: ') and t_ in r['status'], 'V10 ohne Waermeplan kein Abzug, der Status sagt es %s' % r)
    M_ = dict(D_, wp_schaetz={'art': 'puffer', 'kw': 2.0, 'laeuft': 'vd'})
    ck([rechne(M_, {'n': st('2400'), 'vd': st(x)})['w'] for x in ('on', 'off')] == [400, 2400], 'V10 mit Puffer: nur im Lauf')
    r = rechne(M_, {'n': st('2400'), 'vd': st('unknown')})
    ck(r['w'] == 2400 and r['status'].startswith('AUSFALL: Waermepumpe ohne Stromzaehler'), 'V10 Verdichter tot -> AUSFALL %s' % r)
    r = rechne(dict(S, ac=None, pv=None, akku_aus=None, akku_ein=None, abzug=[]), Z)
    ck(r['w'] == 800 and r['status'] == 'OK', 'nur Netz (Groesse null fuer alles andere) %s' % r)
    r = rechne(S, dict(Z, n=st('unavailable')))
    ck(r['w'] is None and r['status'].startswith('FEHLER: Netz'), 'Netz tot -> keine Zahl %s' % r)
    r = rechne(S, dict(Z, a2=st('unavailable'), s=st('below_horizon')))
    ck(r['w'] == 800 + 1200 - 1800 and r['teile']['wr_nachts_still'] == 1 and r['status'] == 'NACHT: 1 von 2 Wechselrichtern still, als 0', 'WR still bei Nacht -> 0, Status NACHT %s' % r)
    r = rechne(S, dict(Z, a2=st('unavailable')))
    ck(r['w'] is None and 'bei Tag' in r['status'], 'WR tot bei Tag -> keine Zahl %s' % r)
    r = rechne(S, {k: v for k, v in dict(Z, a2=st('unavailable')).items() if k != 's'})
    ck(r['w'] is None and 'Sonnenstand' in r['status'], 'WR tot, Sonne unlesbar -> keine Zahl %s' % r)
    r = rechne(S, dict(Z, wp1=st('-1000'), wp2=st('500')))
    ck(r['w'] == 500 and r['status'] == 'OK', 'WP-Phasen gemischt (Einbaurichtung) -> Betrag je Phase, Grundlast gleich %s' % r)
    r = rechne(S, dict(Z, hs=st('-30')))
    ck(r['w'] == 700 and r['status'] == 'OK', 'Heizstab -30 W (Rauschen) -> 0, nicht +30 %s' % r)
    r = rechne(S, dict(Z, wp2=st('unknown')))
    ck(r['w'] == 800 + 1500 - 300 and r['status'].startswith('AUSFALL: wp.el_w'), 'Abzug tot -> 0, AUSFALL %s' % r)
    r = rechne(S, dict(Z, n=st('-5000')))
    ck(r['w'] == 0, 'nie unter 0 %s' % r)
    r = rechne(dict(S, ac=None), dict(Z, p=st('x')))
    ck(r['w'] is None and r['status'].startswith('FEHLER: pv'), 'Weg A: PV tot -> keine Zahl %s' % r)
    r = rechne({}, Z)
    ck(r['w'] is None and r['status'].startswith('FEHLER'), 'kaputter Standort wirft nicht %s' % r)
    m = nachrichten(dict(rechne(S, Z), stand='x', version=VERSION))
    ck([t for t, _, _ in m] == [CONFIG_TOPIC, T_VERF, T_STATE, T_ATTR] and m[1][1] == 'online' and m[2][1] == '500', 'Nachrichten mit Zahl %s' % m[1:3])
    m = nachrichten(dict(rechne(S, dict(Z, n=st('unavailable'))), stand='x', version=VERSION))
    ck([t for t, _, _ in m] == [CONFIG_TOPIC, T_VERF, T_STATE, T_ATTR] and m[1][1] == 'online' and m[2][1] == 'None', 'Nachrichten ohne Zahl: online, Zustand None')
    # V2: Bus und WP-Aufnahme
    SW = dict(S, wp_ding=True, wp_phasen=['wp1', 'wp2'], wp_laeuft='vd')
    r = rechne(S, Z)
    ck(rechne_bus(r) == {'w': 800 + 1500, 'status': 'OK', 'quelle': 'Knoten'}, 'Bus = Netz + WR %s' % rechne_bus(r))
    ck(rechne_bus(rechne(S, dict(Z, n=st('-5000'))))['w'] == 0 and rechne_bus(rechne(S, dict(Z, n=st('-5000'))))['status'].startswith('SPITZE'), 'Bus nie unter 0, Status SPITZE')
    ck(rechne_wp(dict(SW, wp_ding='unbekannt'), Z)['w'] is None and rechne_wp(dict(SW, wp_ding='unbekannt'), Z)['status'].startswith('FEHLER: Platz'), 'Katalog ohne Platz waermepumpe -> FEHLER nur an der WP')
    ck(rechne_bus(rechne(S, dict(Z, n=st('x'))))['w'] is None and rechne_bus(rechne(S, dict(Z, n=st('x'))))['status'].startswith('FEHLER: Netz'), 'Bus: Netz tot -> keine Zahl')
    rb = rechne_bus(rechne(S, dict(Z, a2=st('unavailable'), s=st('below_horizon'))))
    ck(rb['w'] == 2000 and rb['status'].startswith('NACHT'), 'Bus: WR still bei Nacht -> 0, Status NACHT %s' % rb)
    ck(rechne_bus(rechne(S, dict(Z, wp2=st('unknown'))))['status'] == 'OK', 'Bus: ein toter Abzug beruehrt den Bus nicht')
    ck(rechne_bus(rechne(dict(S, ac=None), Z))['w'] == int(800 + 9999 + 9999 - 9999), 'Bus Weg A')
    ck(rechne_wp(SW, dict(Z, wp1=st('-1000'), wp2=st('500'))) == {'w': 1500, 'status': 'OK', 'quelle': 'phasen'}, 'WP: Summe der Betraege')
    ck(rechne_wp(SW, dict(Z, wp2=st('x'), vd=st('off')))['w'] == 0 and rechne_wp(SW, dict(Z, wp2=st('x'), vd=st('off')))['status'].startswith('AUSFALL'), 'WP: Phase tot, Verdichter aus -> 0, AUSFALL')
    ck(rechne_wp(SW, dict(Z, wp2=st('x'), vd=st('on')))['w'] is None, 'WP: Phase tot, Verdichter an -> keine Zahl (keine Schaetzung)')
    ck(rechne_wp(SW, dict(Z, wp2=st('x'), vd=st('unavailable')))['status'].startswith('FEHLER'), 'WP: Phase und Verdichter tot -> FEHLER')
    ck(rechne_wp(dict(SW, wp_phasen=None), dict(Z, vd=st('off'))) == {'w': 0, 'status': 'OK: ohne Phasen-Messung, Verdichter aus', 'quelle': 'aus'}, 'WP ohne Phasen, aus -> 0')
    ck(rechne_wp(dict(SW, wp_ding=False), Z)['w'] == 0 and rechne_wp(dict(SW, wp_ding=False), Z)['status'].startswith('AUS:'), 'ohne WP-Ding 0, AUS')
    ck(rechne_wp(dict(SW, wp_laeuft=None, wp_phasen=None), Z)['status'].startswith('FEHLER'), 'WP ohne Phasen und ohne Verdichter -> FEHLER')
    r2 = dict(rechne(S, Z), stand='x', version=VERSION, bus=rechne_bus(rechne(S, Z)), wp=rechne_wp(SW, dict(Z, wp2=st('x'), vd=st('on'))))
    m = nachrichten(r2); T = [t for t, _, _ in m]
    ck(json.loads(dict((t, p) for t, p, _ in m)[BUS['attr']])['quelle'] == 'Knoten', 'Bus-Attribute nennen den Weg')
    alt_ = {n_: getattr(basis_anlage, n_) for n_ in ('pruefe', 'ent', 'liste', 'dinge', 'hat_platz')}
    try:   # ein Katalog ohne den Platz waermepumpe: standort_lesen wirft nicht (die Grundlast rechnet), rechne_wp meldet FEHLER
        def _fehlt(*_a):
            raise basis_anlage.RolleFehlt('x')
        def _kein_platz(_p):
            raise KeyError(_p)
        basis_anlage.pruefe = lambda: []; basis_anlage.ent = _fehlt; basis_anlage.liste = lambda k: []; basis_anlage.dinge = lambda art=None: []; basis_anlage.hat_platz = _kein_platz
        S0 = standort_lesen()
        ck(S0['wp_ding'] == 'unbekannt' and rechne_wp(S0, {})['status'].startswith('FEHLER: Platz'), 'Platz waermepumpe nicht im Katalog: Grundlast liest weiter, WP FEHLER')
    except Exception as x:
        ck(False, 'Platz waermepumpe nicht im Katalog wirft %s' % x)
    finally:
        for n_, f_ in alt_.items():
            setattr(basis_anlage, n_, f_)
    ck(T == [CONFIG_TOPIC, T_VERF, T_STATE, T_ATTR, BUS['config'], BUS['state'], BUS['attr'], WPA['config'], WPA['state'], WPA['attr']], 'V2 Nachrichten: drei Sensoren %s' % T)
    ck(dict((t, p) for t, p, _ in m)[BUS['state']] == '2300' and dict((t, p) for t, p, _ in m)[WPA['state']] == 'None', 'V2 Zustaende Bus 2300, WP ohne Zahl')
    cb = json.loads(dict((t, p) for t, p, _ in m)[BUS['config']]); cw = json.loads(dict((t, p) for t, p, _ in m)[WPA['config']])
    ck(cb['unique_id'] != cw['unique_id'] != CONFIG['unique_id'] and cb['availability_topic'] == T_VERF and cw['state_class'] == 'measurement' and cb['device'] == CONFIG['device'],
       'V2 Discovery: eigene unique_id, gemeinsame Verfuegbarkeit und Geraet')
    import tempfile
    td = tempfile.mkdtemp(); a1 = dict(rechne(S, Z), stand='t1'); a2 = dict(a1, stand='t2'); a3 = dict(rechne(S, dict(Z, n=st('x'))), stand='t3')
    for x in (a1, a2, a3, a3):
        statuslog(x, td)
    z = open(os.path.join(td, 'status.log')).read().splitlines()
    ck(all('BUS' in x and 'WP_AUFNAHME' in x for x in z), 'Status-Log mit Bus und WP %s' % z[:1])
    td3 = tempfile.mkdtemp()
    for nn in ('-5000', '-4000', '-3000'):
        statuslog(dict(rechne(S, dict(Z, n=st(nn))), stand='t', version=VERSION, bus={}, wp={}), td3)
    ck(len(open(os.path.join(td3, 'status.log')).read().splitlines()) == 1, 'V3: drei Minuten SPITZE mit anderer Wattzahl = eine Zeile')
    ck(len(z) == 2 and z[0].startswith('t1 GRUNDLAST 500 W') and z[1].startswith('t3 GRUNDLAST ohne Zahl'), 'Status-Log nur bei Wechsel %s' % z)
    ck(CONFIG['state_class'] == 'measurement' and CONFIG['unit_of_measurement'] == 'W' and CONFIG['expire_after'] == 300, 'Discovery: Statistik, W, Ablauf')
    rs = rechne(S, dict(Z, n=st('-5000')))
    ck(rs['w'] == 0 and rs['status'].startswith('SPITZE') and T_STATE not in [t for t, _p, _r in nachrichten(dict(rs, stand='x', version=VERSION))],
       'V3 Spitze: Status SPITZE, kein Zustand gesendet (letzter Wert gilt) %s' % rs['status'])
    ck(T_ATTR in [t for t, _p, _r in nachrichten(dict(rs, stand='x', version=VERSION))], 'V3 Spitze: Attribute gehen raus')
    alt3 = basis_anlage.dinge
    alt_ = {n_: getattr(basis_anlage, n_) for n_ in ('pruefe', 'ent', 'liste', 'hat_platz')}
    try:   # V3: steuerbar zieht ab wie ausser_grundlast; ein Verbraucher ohne beides nicht; steuerbar nur als True
        def _fehlt3(*_a):
            raise basis_anlage.RolleFehlt('x')
        basis_anlage.pruefe = lambda: []; basis_anlage.ent = _fehlt3; basis_anlage.liste = lambda k: []; basis_anlage.hat_platz = lambda p: False
        basis_anlage.dinge = lambda art=None: [{'id': 'bad', 'rollen': {'w': 'b1'}, 'kennwerte': {'steuerbar': True}}, {'id': 'lu', 'rollen': {'w': 'b2'}, 'kennwerte': {}},
                                               {'id': 'x', 'rollen': {'w': 'b3'}, 'kennwerte': {'steuerbar': 'ja'}}]
        S3 = standort_lesen()
        ck([abzug_w('b1', 1.0, {'b1': {'state': '2.2', 'attributes': {'unit_of_measurement': u_}}}) for u_ in ('kW', 'W')] == [2200.0, 2.2] and abzug_w('a', 1000.0, {'a': {'state': '11', 'attributes': {'unit_of_measurement': 'kW'}}}) == 11000.0,
           'MESSUNG_KW_V1: der Zaehler eines Geraets in kW zieht 2200 W ab, auto.w (Katalog kW) rechnet nicht doppelt')
        ck([n_ for n_, _e, _f in S3['abzug']] == ['verbraucher bad'], 'V3: steuerbar zieht ab, ohne Kennwert und steuerbar=ja nicht %s' % S3['abzug'])
    except Exception as x:
        ck(False, 'V3 steuerbar wirft %s' % x)
    finally:
        basis_anlage.dinge = alt3
        for n_, f_ in alt_.items():
            setattr(basis_anlage, n_, f_)
    # V4 DAEMMERUNG_V1
    so = lambda zst, h: {'state': zst, 'attributes': ({} if h == 'fehlt' else {'elevation': h})}
    r = rechne(S, dict(Z, a2=st('unavailable'), s=so('above_horizon', 2.0)))
    ck(r['w'] == 800 + 1200 - 1800 and r['teile'].get('wr_daemmerung_still') == 1 and r['teile']['wr_nachts_still'] == 0 and r['teile'].get('sonne_grad') == 2.0
       and r['status'] == 'DAEMMERUNG: 1 von 2 Wechselrichtern still bei Sonnenhoehe 2.0 Grad, als 0', 'V4 WR still bei 2 Grad -> 0, Status DAEMMERUNG %s' % r)
    rb = rechne_bus(r)
    ck(rb['w'] == 2000 and rb['status'].startswith('DAEMMERUNG: 1 von 2'), 'V4 Bus in der Daemmerung -> Zahl, Status DAEMMERUNG %s' % rb)
    r = rechne(S, dict(Z, a1=st('unknown'), a2=st('unavailable'), s=so('above_horizon', -0.5)))
    ck(r['w'] == 0 and r['status'].startswith('DAEMMERUNG: 2 von 2') and 'Sonnenhoehe -0.5 Grad' in r['status'], 'V4 beide still knapp nach dem Aufgang (-0,5 Grad) %s' % r)
    for h_ in (4.9, 7.7, 9.9):   # DAEMMERUNG_V2 (V5): 7,7 Grad gemessen 17.11. (Galvo), 9,9 knapp unter der Schwelle
        r = rechne(S, dict(Z, a2=st('unavailable'), s=so('above_horizon', h_)))
        ck(r['w'] == 200 and r['status'].startswith('DAEMMERUNG'), 'V5 %s Grad -> Daemmerung %s' % (h_, r))
    for h_ in (DAEMMERUNG_GRAD, 10.1, 30.0, 30):   # DAEMMERUNG_V2 (V5): 10.1 statt 5.1
        r = rechne(S, dict(Z, a2=st('unavailable'), s=so('above_horizon', h_)))
        ck(r['w'] is None and r['status'].startswith('FEHLER: Wechselrichter a2 unlesbar bei Tag (Sonnenhoehe') and 'Schwelle 10 Grad' in r['status']
           and 'wr_daemmerung_still' not in r['teile'], 'V4 still bei %s Grad -> keine Zahl, FEHLER %s' % (h_, r))
    for h_ in ('fehlt', None, '2.0', True, float('nan'), 91.0, -91.0, [2.0]):
        r = rechne(S, dict(Z, a2=st('unavailable'), s=so('above_horizon', h_)))
        ck(r['w'] is None and r['status'].endswith('bei Tag (Sonnenhoehe unlesbar)') and 'sonne_grad' not in r['teile'], 'V4 Hoehe unlesbar (%r) -> keine Zahl, FEHLER %s' % (h_, r))
    r = rechne(S, dict(Z, a2=st('unavailable'), s=so('below_horizon', 2.0)))
    ck(r['w'] == 200 and r['status'] == 'NACHT: 1 von 2 Wechselrichtern still, als 0' and 'sonne_grad' not in r['teile'] and 'wr_daemmerung_still' not in r['teile'],
       'V4 Nacht wie V3, auch mit Hoehe %s' % r)
    r = rechne(S, dict(Z, s=so('above_horizon', 2.0)))
    ck(r['status'] == 'OK' and sorted(r['teile']) == ['abzug_gemessen_w', 'abzug_je', 'abzug_w', 'bus_w', 'netz_w', 'wr_n', 'wr_nachts_still', 'wr_w'], 'V4 alle lesbar: teile wie V3 und abzug_je (V8) %s' % sorted(r['teile']))
    r = rechne(S, dict(Z, a2=st('unavailable'), s=so('above_horizon', 2.0), wp2=st('x')))
    ck(r['w'] == 200 + 1500 and r['status'].startswith('AUSFALL: wp.el_w') and r['status'].endswith('DAEMMERUNG: 1 von 2 Wechselrichtern still bei Sonnenhoehe 2.0 Grad, als 0'),
       'V4 Daemmerung neben AUSFALL %s' % r['status'])
    m = nachrichten(dict(rechne(S, dict(Z, a2=st('unavailable'), s=so('above_horizon', 2.0))), stand='x', version=VERSION))
    ck(dict((t, p) for t, p, _ in m).get(T_STATE) == '200', 'V4 Daemmerung sendet die Zahl')
    td4 = tempfile.mkdtemp()
    for h_ in (-0.6, -0.04, 0.4, 1.9):
        statuslog(dict(rechne(S, dict(Z, a2=st('unavailable'), s=so('above_horizon', h_))), stand='t', version=VERSION, bus={}, wp={}), td4)
    statuslog(dict(rechne(S, dict(Z, s=so('above_horizon', 5.5))), stand='t', version=VERSION, bus={}, wp={}), td4)
    ck(len(open(os.path.join(td4, 'status.log')).read().splitlines()) == 2, 'V4: Daemmerung durch 0 Grad = eine Zeile, dann OK eine')
    # V6 SCHATTEN_DATEI_V1: im Schatten (ES_SCHATTEN=1) schreibt --cron die Datei und sendet nie; ohne die Umgebung der MQTT-Weg wie V5
    td6 = tempfile.mkdtemp()
    r6 = dict(rechne(S, Z), stand='2026-12-08T10:00:00+01:00', version=VERSION, bus={'w': 123, 'status': 'OK', 'x': 1}, wp={'w': None, 'status': 'FEHLER: y', 'quelle': 'q'})
    ck(schatten_ablegen(r6, td6) == 0 and sorted(os.listdir(td6)) == ['schatten.json'], 'V6 Schatten: genau eine Datei schatten.json, kein Rest')
    d6 = json.load(open(os.path.join(td6, 'schatten.json')))
    ck(d6 == {'fassung': 'GRUNDLAST_SCHATTEN_V1', 'version': VERSION, 'stand': r6['stand'], 'w': r6['w'], 'status': r6['status'], 'weg': r6.get('weg'),
              'bus': {'w': 123, 'status': 'OK'}, 'wp': {'w': None, 'status': 'FEHLER: y'}, 'teile': {k: v for k, v in r6['teile'].items() if k != 'abzug_je'}}, 'V6 Schatten: Inhalt = Zahl, Status, Stand, Bus und WP, V19 dazu die teile ohne Namen %s' % d6)
    ck(schatten_ablegen(r6, os.path.join(td6, 'schatten.json', 'x')) == 1, 'V6 Schatten: Ordner nicht anlegbar -> rc 1 (nie still)')
    g_ = globals(); alt6 = {k: g_[k] for k in ('live_lesen', 'statuslog', 'ergebnis', 'schatten_ablegen')}; env6 = os.environ.get('ES_SCHATTEN')
    import basis.publish as _pub6
    pub6 = _pub6.mqtt_senden; ruf6 = []
    try:
        g_['live_lesen'] = lambda: (None, {}); g_['statuslog'] = lambda r: None; g_['ergebnis'] = lambda Z_, **k_: r6
        g_['schatten_ablegen'] = lambda r: (ruf6.append('datei'), 0)[1]
        _pub6.mqtt_senden = lambda env, n_, warte_s=1.0: ruf6.append('mqtt')
        os.environ['ES_SCHATTEN'] = '1'
        ck(main(['--cron']) == 0 and ruf6 == ['datei'], 'V6 Schatten: --cron mit ES_SCHATTEN=1 -> nur die Datei, kein MQTT %s' % ruf6)
        del ruf6[:]
        for w_ in ('0', '', 'ja'):
            os.environ['ES_SCHATTEN'] = w_
            main(['--cron'])
        os.environ.pop('ES_SCHATTEN')
        main(['--cron'])
        ck(ruf6 == ['mqtt'] * 4, 'V6: ohne ES_SCHATTEN=1 (fehlt, 0, leer, ja) der MQTT-Weg wie V5, nie die Datei %s' % ruf6)
    finally:
        g_.update(alt6); _pub6.mqtt_senden = pub6
        if env6 is None:
            os.environ.pop('ES_SCHATTEN', None)
        else:
            os.environ['ES_SCHATTEN'] = env6
    # V7 MELDEN_APP_V1 (e5512a): meldet die App (ES_SCHATTEN=1 und ES_MELDET=1), schreibt --cron die Datei UND sendet wie V5; ohne Zugang in der Umgebung
    #   rc 1 ohne zu senden; ES_MELDET ohne ES_SCHATTEN wie V5 (die Laeufe mit paho-Attrappe faehrt ein/claude/melden_gleich.py)
    alt7 = {k: g_[k] for k in ('live_lesen', 'statuslog', 'ergebnis', 'schatten_ablegen')}
    env7 = {k: os.environ.get(k) for k in ('ES_SCHATTEN', 'ES_MELDET', 'MQTT_HOST', 'MQTT_USER')}
    ruf7 = []; st7 = {'datei': 0, 'mqtt': None}

    def _senden7(env, n_, warte_s=1.0):
        ruf7.append(('mqtt', env.get('MQTT_HOST'), len(n_)))
        if st7['mqtt']:
            raise OSError(st7['mqtt'])
        return len(n_)

    def lauf7(**u_):
        del ruf7[:]
        for k_ in env7:
            os.environ.pop(k_, None)
        os.environ.update(u_)
        return main(['--cron']), list(ruf7)
    m7 = ('mqtt', 'h7', len(nachrichten(r6))); z7 = {'MQTT_HOST': 'h7', 'MQTT_USER': 'u7'}
    try:
        g_['live_lesen'] = lambda: (None, {}); g_['statuslog'] = lambda r: None; g_['ergebnis'] = lambda Z_, **k_: r6
        g_['schatten_ablegen'] = lambda r: (ruf7.append('datei'), st7['datei'])[1]
        _pub6.mqtt_senden = _senden7
        ck(lauf7(ES_SCHATTEN='1', ES_MELDET='1', **z7) == (0, ['datei', m7]), 'V7 meldet: die Datei UND MQTT an den Broker aus der Umgebung')
        ck(all(lauf7(ES_SCHATTEN='1', ES_MELDET=w_, **z7) == (0, ['datei']) for w_ in ('0', '', 'ja')) and lauf7(ES_SCHATTEN='1', **z7) == (0, ['datei']),
           'V7: im Schatten ohne ES_MELDET=1 (fehlt, 0, leer, ja) wie V6 -- nur die Datei, kein MQTT')
        ck(lauf7(ES_MELDET='1', **z7) == (0, [m7]), 'V7: ES_MELDET ohne ES_SCHATTEN wie V5 -- nur MQTT, keine Datei')
        ck(lauf7(ES_SCHATTEN='1', ES_MELDET='1', MQTT_USER='u7') == (1, ['datei']), 'V7 meldet ohne MQTT_HOST: rc 1, nichts gesendet (keine Vorgabe-Adresse), die Datei steht')
        ck(lauf7(ES_SCHATTEN='1', ES_MELDET='1', MQTT_HOST='h7', MQTT_USER=' ') == (1, ['datei']), 'V7 meldet ohne MQTT_USER (leer): rc 1, nichts gesendet')
        st7['mqtt'] = 'Broker weg'
        ck(lauf7(ES_SCHATTEN='1', ES_MELDET='1', **z7) == (1, ['datei', m7]), 'V7 meldet, Senden scheitert: rc 1')
        st7['mqtt'] = None; st7['datei'] = 1
        ck(lauf7(ES_SCHATTEN='1', ES_MELDET='1', **z7) == (1, ['datei', m7]), 'V7 meldet, die Datei scheitert: trotzdem gesendet, rc 1')
    finally:
        g_.update(alt7); _pub6.mqtt_senden = pub6
        for k_, v_ in env7.items():
            if v_ is None:
                os.environ.pop(k_, None)
            else:
                os.environ[k_] = v_
    # V13 MELDEWEG_V1: ohne MQTT-Broker dieselben drei Sensoren durch das Schreibtor
    r13 = dict(r6, teile={'netz_w': 1}, weg='A', wp={'w': None, 'status': 'FEHLER: y', 'quelle': None}, bus={'w': 123, 'status': 'OK', 'quelle': 'A'})
    z13 = tor_zustaende(r13, None, 1000.0)
    m13 = dict((t, p) for t, p, _ in nachrichten(r13))
    ck([x[0] for x in z13] == ['haus.grundlast_kw', 'aus.hausverbrauch_bus', 'aus.wp_aufnahme'] and [x[1]['state'] for x in z13] == [str(r6['w']), '123', 'unknown'] and [x[2] for x in z13] == [300] * 3,
       'V13 drei Zustaende, ohne Zahl unknown, Frist wie expire_after %s' % z13)
    ck(all(dict(json.loads(m13[t_]), state_class='measurement', unit_of_measurement='W', device_class='power', friendly_name=n_) == x[1]['attributes']
           for x, t_, n_ in zip(z13, (T_ATTR, BUS['attr'], WPA['attr']), ('Grundlast Rechner', 'Grundlast Hausverbrauch Bus', 'Grundlast WP Aufnahme'))), 'V13 Attribute = MQTT-Nachricht + Einheit, Klassen, Name')
    sp13 = dict(r13, status='SPITZE: x', w=0)
    ck([(tor_zustaende(sp13, l_, 1000.0)[0][1]['state'], tor_zustaende(sp13, l_, 1000.0)[0][2]) for l_ in ({'w': 640, 'um': 900.0}, {'w': 640, 'um': 699.0}, {'w': None, 'um': 990.0}, {'w': 640, 'um': 1100.0}, None)]
       == [('640', 200), ('unavailable', None), ('unknown', 290), ('unavailable', None), ('unknown', None)], 'V13 Spitze: der letzte Wert gilt den Rest seiner Frist, danach unavailable')
    td13 = tempfile.mkdtemp(); env13 = {k: os.environ.get(k) for k in ('ES_SCHATTEN', 'ES_MELDET', 'ES_MELDEWEG', 'ZUSTAND_URL')}; post13 = []; ent13 = basis_anlage.ent

    class A13(object):
        def __init__(self, c):
            self.status_code = c

        def json(self):
            return {'grund': 'die Entity gehoert nicht der App'}

    def p13(code=lambda u: 200):
        return lambda u, data=None, timeout=None, headers=None: (post13.append((u, json.loads(data), headers.get('X-Schreibtor-Verfall-S'))), A13(code(u)))[1]
    alt13 = {k: g_[k] for k in ('live_lesen', 'statuslog', 'ergebnis', 'schatten_ablegen', 'tor_senden')}
    try:
        basis_anlage.ent = lambda k: 'sensor.' + k.replace('.', '_')
        os.environ['ZUSTAND_URL'] = 'http://127.0.0.1:1/'
        ck(tor_senden(r13, td13, p13()) == 0 and [x[0] for x in post13] == ['http://127.0.0.1:1/api/states/sensor.' + n_ for n_ in ('haus_grundlast_kw', 'aus_hausverbrauch_bus', 'aus_wp_aufnahme')]
           and [x[2] for x in post13] == ['300'] * 3 and json.load(open(os.path.join(td13, 'gemeldet.json')))['w'] == r6['w'], 'V13 senden: drei POST, der letzte Wert gemerkt %s' % post13)
        del post13[:]
        ck(tor_senden(sp13, td13, p13()) == 0 and post13[0][1]['state'] == str(r6['w']) and json.load(open(os.path.join(td13, 'gemeldet.json')))['w'] == r6['w'], 'V13 senden: eine Spitze behaelt den Wert und merkt nichts')
        del post13[:]
        ck(tor_senden(r13, td13, p13(lambda u: 403 if 'bus' in u else 200)) == 1 and len(post13) == 3, 'V13 senden: ein abgelehnter Sensor -> rc 1, die anderen gehen')
        del post13[:]
        for u_ in ('http://192.0.2.13:8123', ''):
            os.environ['ZUSTAND_URL'] = u_
            ck(tor_senden(r13, td13, p13()) == 1 and not post13, 'V13 senden: ZUSTAND_URL %r ist nicht das Tor -> rc 1, nichts gesendet' % u_)
        ruf13 = []
        g_['live_lesen'] = lambda: (None, {}); g_['statuslog'] = lambda r: None; g_['ergebnis'] = lambda Z_, **k_: r6
        g_['schatten_ablegen'] = lambda r: (ruf13.append('datei'), 0)[1]; g_['tor_senden'] = lambda r: (ruf13.append('tor'), 0)[1]
        os.environ.update(ES_SCHATTEN='1', ES_MELDET='1', ES_MELDEWEG='tor')
        ck(main(['--cron']) == 0 and ruf13 == ['datei', 'tor'], 'V13 --cron ohne Broker: Datei und Schreibtor, kein MQTT %s' % ruf13)
        g_['tor_senden'] = lambda r: 1
        ck(main(['--cron']) == 1, 'V13 --cron: Melden gescheitert -> rc 1')
        os.environ.pop('ES_MELDET'); del ruf13[:]
        ck(main(['--cron']) == 0 and ruf13 == ['datei'], 'V13 --cron: ES_MELDEWEG ohne ES_MELDET bleibt Schatten')
    finally:
        g_.update(alt13); basis_anlage.ent = ent13
        for k_, v_ in env13.items():
            if v_ is None:
                os.environ.pop(k_, None)
            else:
                os.environ[k_] = v_
    # V14 WEITERE_LADEPUNKTE_V1
    lp_ = lambda t_, w_, **k_: dict({'title': t_, 'chargePower': w_}, **k_)
    H_, G_, B_ = lp_('Einfahrt', 100), lp_('Garage 2', 11000), lp_('Boiler', 2000, chargerFeatureHeating=True)
    e14, g14 = 'sensor.evcc_einfahrt_charge_power', 'sensor.evcc_garage_2_charge_power'
    ck([_slug(x) for x in ('Garage 2', 'S\xfcd', 'Stra\xdfe', 'Einfahrt-Ost', None)] == ['garage_2', 'sud', 'strasse', 'einfahrt_ost', ''], 'V14 Titel wie in den Namen von Home Assistant')
    ck([x['titel'] for x in ladepunkte_lesen({'result': {'loadpoints': [G_, B_, H_]}})] == ['Garage 2', 'Einfahrt'] and [x['w'] for x in ladepunkte_lesen({'loadpoints': [lp_('X', None), lp_('X', -30), lp_('X', float('nan'))]})] == [None, 0.0, None],
       'V14 nur Autos, unter 0 geklemmt, ohne Leistung unlesbar')

    class C14(object):
        url, da, gefragt = 'http://192.0.2.14:8123', (g14, 'sensor.evcc_sud_charge_power'), []

        def zustand(self, e):
            self.gefragt.append(e)
            return st('0') if e in self.da else None
    td14 = tempfile.mkdtemp(); url14 = []

    def les14(L_, rolle=e14, da=C14.da, **k_):
        def holen(u):
            url14.append(u)
            return {'result': {'loadpoints': L_}} if L_ is not None else 1 / 0
        c_ = C14(); c_.da = da; del c_.gefragt[:]
        return weitere_lesen(c_, dict({'auto_evcc': rolle, 'schon': [rolle]}, **k_), td14, holen)
    gem14 = lambda: [x['entity'] for x in ladepunkte_gemerkt(td14)]
    ck(les14(None) is None and les14([H_, B_]) is None and les14([G_]) is None and gem14() == [], 'V14 ein Ladepunkt: nichts abzuziehen, und schweigt evcc, kein Ausfall')
    z14 = les14([H_, G_, B_])
    ck(url14[0] == 'http://192.0.2.14:7070/api/state' and z14 == {'state': 'OK', 'attributes': {'summe_w': 11100.0}} and gem14() == [g14], 'V14 zwei Ladepunkte: Summe, gemerkt mit dem Zaehler in HA %s' % z14)
    ck(les14([H_, G_]) == z14 and C14.gefragt == [], 'V14 der bekannte Zaehler wird nicht jede Minute gesucht')
    # V18 AUTOS_V1
    td18 = tempfile.mkdtemp()
    def aut18(L_, t_, F_=None, rolle=e14):
        autos_merken({'result': {'loadpoints': L_, 'vehicles': {'a1': {'title': 'Kombi'}, 'a2': {'title': 'Kleiner'}} if F_ is None else F_}}, rolle, td18, t_)
        return [(x['name'], x['soc'], x['stand'], x['angesteckt'], x['rolle']) for x in autos_lesen(td18)['autos']]
    an18 = lambda t_, v_, soc_, **k_: lp_(t_, 0, connected=True, vehicleName=v_, vehicleSoc=soc_, **k_)
    a18 = [aut18([an18('Einfahrt', 'a1', 62), an18('Garage 2', 'a2', 48)], 'T1'), aut18([an18('Einfahrt', 'a1', 63), lp_('Garage 2', 0, connected=False, vehicleName='a2', vehicleSoc=48)], 'T2')]
    ck(a18 == [[('Kombi', 62.0, 'T1', True, True), ('Kleiner', 48.0, 'T1', True, False)], [('Kombi', 63.0, 'T2', True, True), ('Kleiner', 48.0, 'T1', False, False)]], 'V18 abgesteckt: der letzte Ladestand bleibt mit seiner Uhrzeit %s' % a18)
    a18 = aut18([an18('Einfahrt', 'a1', 0), an18('Garage 2', '', 0), an18('Boiler', 'b', 55, chargerFeatureHeating=True)], 'T3')
    ck(a18 == [('Kombi', 63.0, 'T2', True, True), ('Auto an Garage 2', None, None, True, False), ('Kleiner', 48.0, 'T1', False, False)], 'V18 0 %% heisst unbekannt, ein Gast heisst nach dem Ladepunkt, ein Heizgeraet ist kein Auto %s' % a18)
    ck(aut18([an18('Einfahrt', 'a1', 60)], 'T4', {}) == [('a1', 60.0, 'T4', True, True)] and aut18(None, 'T5')[0][2] == 'T4', 'V18 ohne Liste der Fahrzeuge der Name aus evcc; eine kaputte Antwort laesst alles stehen')
    aut18([an18('Einfahrt', 'a1', 60), an18('Garage 2', '', 0)], 'T5', {'a1': {'minSoc': 25}, 'a2': {}}); ck([x['mindest'] for x in autos_lesen(td18)['autos']] == [25.0, None, 0.0], 'V18 FAHRTAG_V1 Mindestladung je Auto, 0 wenn keine eingestellt ist, None beim Gast')
    ck([x[4] for x in aut18([an18('Einfahrt', 'a1', 60), an18('Garage 2', 'a2', 48)], 'T6', rolle='sensor.hersteller_w')] == [None, None], 'V18 misst ein Sensor des Herstellers die Wallbox, sagt niemand, welcher Ladepunkt das ist')
    les14([an18('Einfahrt', 'a1', 71)]); ck([x['soc'] for x in autos_lesen(td14)['autos']] == [71.0], 'V18 auch mit nur einem Ladepunkt')
    g_['_AUTOS'] = False; les14([an18('Einfahrt', 'a1', 72)]); ck([x['soc'] for x in autos_lesen(td14)['autos']] == [71.0], 'V18 Rueckweg'); g_['_AUTOS'] = True; les14([H_, G_])
    # KEIN_AUTO_V1: was basis/evcc_geraete.py aus dem Ladepunkt macht, an dem ein Geraet steckt, das kein Auto ist
    ge_ = lambda t_, w_: lp_(t_, 0, connected=False, vehicleName='', esGeraet={'id': 'r', 'name': 'Roboter', 'laedt': True, 'w': w_})
    lk_ = lambda L_: (lambda C: weitere_lesen(C, {'auto_evcc': 'sensor.evcc_einfahrt_charge_power', 'schon': [], 'abzug': []}, tempfile.mkdtemp(), lambda u: {'loadpoints': L_}))(type('CK', (), {'url': 'http://192.0.2.1:8123', 'zustand': lambda s, n: None})())
    Sk_, Zk_ = {'netz': 'n', 'ac': None, 'abzug': [('auto.w', 'au', 1000.0)], 'sonne': 's'}, {'n': st('11750'), 'au': st('0.15'), 's': st('below_horizon')}
    rk_ = lambda L_, netz_, au_: (lambda w_: rechne(Sk_, dict(Zk_, n=st(netz_), au=st(au_), **({WEITERE: w_} if w_ else {})))['w'])(lk_(L_))
    ck([rk_([ge_('Einfahrt', 150), lp_('Garage', 11000)], '11750', '0.15'), rk_([lp_('Einfahrt', 11000), ge_('Garage', 150)], '11750', '11'), rk_([ge_('Einfahrt', 150)], '750', '0.15'), rk_([lp_('Einfahrt', 11000)], '11600', '11'), rk_([lp_('Einfahrt', 11000), lp_('Garage', 100)], '11700', '11')]
       == [750, 750, 750, 600, 600] and [(lk_([ge_(a_, 150), lp_(b_, 0)]) or {}).get('attributes') for a_, b_ in (('X', 'Y'), ('Y', 'Einfahrt'))] == [{'summe_w': 0.0, 'geraet_w': 150.0}, {'summe_w': 0.0}] and [rk_([ge_('X', 150), lp_('Y', w_)], '11750', '11') for w_ in (11000, 0)] == [750, 900] and rk_([ge_('Einfahrt', None)], '750', '0.15') == 600, 'KEIN_AUTO_V1: das Geraet gehoert zum Haus, das echte Auto daneben nicht, an jedem Platz')
    au_ = autos_aus({'loadpoints': [ge_('Einfahrt', 150), lp_('Garage', 11000, connected=True, vehicleName='a1')], 'vehicles': {'a1': {'title': 'Kombi'}}}, 'sensor.evcc_einfahrt_charge_power', [], 'T')
    tk_ = tempfile.mkdtemp(); hk_ = []   # der Zaehler des zweiten Ladepunkts bleibt gemerkt, ob dort das Geraet steckt oder nicht
    for l_ in (ge_('Garten', 150), lp_('Garten', 0), ge_('Garten', 150)):
        weitere_lesen(type('CK2', (), {'url': 'http://192.0.2.1:8123', 'zustand': lambda s, n: n == 'sensor.evcc_garten_charge_power'})(), {'auto_evcc': 'sensor.evcc_einfahrt_charge_power', 'schon': [], 'abzug': []}, tk_, lambda u: {'loadpoints': [lp_('Einfahrt', 0), l_]})
        hk_.append([(x['titel'], x['entity']) for x in ladepunkte_gemerkt(tk_)])
    ck(hk_ == [[('Garten', 'sensor.evcc_garten_charge_power')]] * 3 and lk_([ge_('X', 150), ge_('Y', 300)])['attributes']['geraet_w'] == 450.0 and [_wert_w(w_) for w_ in (float('nan'), 1e9, True, '5', None, 7)] == [0.0] * 5 + [7.0], 'KEIN_AUTO_V1: gemerkte Ladepunkte wechseln nicht, mehrere Geraete zaehlen zusammen, Unsinn zaehlt 0')
    ck([(x['name'], x['angesteckt'], x['w'], x['rolle'], x.get('kein_auto')) for x in au_] == [('Roboter', True, 150.0, True, True), ('Kombi', True, 11000.0, False, None)], 'KEIN_AUTO_V1: die Seite erfaehrt, was an der Wallbox haengt (%s)' % au_)
    # LADEPUNKT_WAHL_V1
    ab_ = lambda t_, w_, **k: lp_(t_, w_, **dict({'esAus': True, 'chargerFeatureIntegratedDevice': True}, **k))
    ck([rk_([lp_('Einfahrt', 0), ab_('Garage', 11000)], '11600', '0'), rk_([lp_('Einfahrt', 11000), ab_('Garage', 0)], '11600', '11'), rk_([lp_('Einfahrt', 0), ab_('Garage', 11000, chargerFeatureHeating=True)], '11600', '0')] == [600, 600, 11600], 'LADEPUNKT_WAHL_V1: was an einem abgewaehlten Ladepunkt laedt, zaehlt nicht zum Haus')
    sa_ = {'loadpoints': [lp_('Einfahrt', 0, connected=False, vehicleName=''), ab_('Garage', 11000, connected=True, vehicleName='a1'), ab_('Hof', 9, connected=True, vehicleName=''), lp_('WP', 5, chargerFeatureHeating=True)], 'vehicles': {'a1': {'title': 'Kombi'}, 'a2': {'title': 'Zwei'}}}
    ra_ = 'sensor.evcc_einfahrt_charge_power'; ck([(x['name'], x['angesteckt'], x['rolle']) for x in autos_aus(sa_, ra_, [], 'T')] == [('Kombi', True, False), ('Zwei', False, False)], 'LADEPUNKT_WAHL_V1: ein bekanntes Auto steht dort als angesteckt, ein unbekanntes nicht')
    tw_ = tempfile.mkdtemp(); autos_merken(sa_, ra_, tw_); ck([(x['titel'], x['aus']) for x in autos_lesen(tw_).get('ladepunkte') or ()] == [('Einfahrt', False), ('Garage', True), ('Hof', True)], 'LADEPUNKT_WAHL_V1: die Ladepunkte stehen in autos.json')
    ck([ladepunkte_wahl(sa_, r_) for r_ in (ra_, 'sensor.x')] == [[{'titel': t_, 'rolle': b_, 'aus': a_} for t_, b_, a_ in (('Einfahrt', e_, False), ('Garage', f_, True), ('Hof', f_, True))] for e_, f_ in ((True, False), (None, None))], 'LADEPUNKT_WAHL_V1: die Einrichtung kennt auch die abgewaehlten')
    a14 = les14(None); ck(a14 == {'state': 'AUSFALL', 'attributes': {'summe_w': None}} and les14([H_, lp_('Garage 2', None)])['attributes'] == {'summe_w': None}, 'V14 schweigt evcc oder ein Ladepunkt, ist es bei mehreren ein Ausfall')
    ck(les14([H_, G_], rolle=e14 + '_2') == z14 and gem14() == [g14], 'V14 traegt nur die Rolle eine Nummer am Ende, findet sich der andere Zaehler ohne %s' % gem14())
    ck(les14([H_, lp_('S\xfcd', 5)]) and gem14() == ['sensor.evcc_sud_charge_power'], 'V14 Umlaut im Titel')
    ck(les14([H_, G_], rolle='sensor.wallbox_w') == z14 and gem14() == [None, None] and les14([lp_('Vorplatz', 100), G_]) == z14 and gem14() == [None, None], 'V14 gehoert keiner sicher zur Rolle: Summe ja, Zaehler fuer die Tageskosten nein')
    ck(les14([H_, G_], da=()) == z14 and gem14() == [None], 'V14 ohne Zaehler in HA zieht die Grundlast trotzdem ab')
    ck(les14([H_, G_], schon=[e14, g14]) is None and gem14() == [] and les14([H_, G_, lp_('X', 7)], schon=[e14, g14])['attributes'] == {'summe_w': 107.0}, 'V14 schon als Verbraucher eingetragen: nicht noch einmal')
    n14 = len(url14); ck(les14([H_, G_], rolle=None) is None and len(url14) == n14, 'V14 ohne evcc am Auto wird evcc nicht gefragt')
    les14([H_, G_]); ck(les14([H_]) is None and gem14() == [], 'V14 die zweite Wallbox ist wieder weg: vergessen')
    g_['_WEITERE_LADEPUNKTE'] = False; ck(les14([H_, G_]) is None, 'V14 Rueckweg: aus rechnet wie V13'); g_['_WEITERE_LADEPUNKTE'] = True
    S1_ = {'netz': 'n', 'ac': None, 'abzug': [('auto.w', 'au', 1000.0)], 'sonne': 's'}; Z1_ = {'n': st('11700'), 'au': st('0.1'), 's': st('below_horizon')}
    r, r_, r0_ = rechne(S1_, dict(Z1_, **{WEITERE: z14})), rechne(S1_, dict(Z1_, **{WEITERE: a14})), rechne(S1_, Z1_)
    ck((r['w'], r['status'], r['teile']['abzug_je'], r['teile']['abzug_w']) == (600, 'OK', {'auto.w': 11100}, 11100) and rechne_bus(r)['w'] == 11700, 'V14 Haus 600 W, zweites Auto 11 kW: Grundlast 600 W %s' % r)
    ck(r_['w'] == 11600 and r_['status'].startswith('AUSFALL: weitere Ladepunkte in evcc unlesbar') and (r0_['w'], r0_['status']) == (11600, 'OK'), 'V14 unlesbar: sichtbar zu hoch %s' % r_['status'])
    ck(rechne(S1_, dict(Z1_, au=st('11.2'), **{WEITERE: z14}))['teile']['abzug_je'] == {'auto.w': 11200}, 'V14 auto.w misst schon alles (oder ist gerade neuer): nichts kommt dazu')
    ck(rechne(S1_, dict(Z1_, au=st('unavailable'), **{WEITERE: z14}))['w'] == 600, 'V14 auto.w tot: evcc nennt beide')
    # GERAET_LESEN_V1 (27.12.2026): live_lesen holt auch die Zaehler der Warmwasser- und Heizgeraete, und ein Geraet, das auch an evcc haengt, wird nicht zweimal abgezogen
    from basis import stromheizung as sh_, warmwasser as ww_, ha as ha_, zugang as zg_
    alt18 = (sh_.geraete, ww_.geraete, g_['standort_lesen'], ha_.HA, zg_.ha_zugang, g_['weitere_lesen']); ge_ = []
    d18 = lambda n_, m_=(), k_=(), t_=None: {'id': n_, 'name': n_, 'messung': list(m_), 'kontakte': list(k_), 'thermostat': t_, 'kw': 0.6, 'laden': None, 'bauart': 'raum'}

    class C18(object):
        url = 'http://192.0.2.14:8123'

        def __init__(self, *a_, **k_):
            pass

        def zustand(self, e):
            ge_.append(e)
            return {'n18': st('900'), 'ww18': st('500'), 'sw18': st('on'), 'k18': {'state': 'heat', 'attributes': {'hvac_action': 'idle'}}}.get(e)
    try:
        ww_.geraete = lambda a_: [d18('Wasser', ['ww18'], ['nie18'])]; sh_.geraete = lambda a_: [d18('Ofen', (), ['sw18']), d18('Klima', (), (), 'k18')]
        S18_ = {'netz': 'n18', 'ac': None, 'pv': None, 'akku_aus': None, 'akku_ein': None, 'sonne': None, 'wp_laeuft': None, 'wp_phasen': None, 'abzug': []}
        g_['standort_lesen'] = lambda: S18_; ha_.HA = C18; zg_.ha_zugang = lambda **k_: (); g_['weitere_lesen'] = lambda *a_, **k_: None
        r18_ = rechne(S18_, live_lesen()[1])
        ck({'ww18', 'sw18', 'k18'} <= set(ge_) and 'nie18' not in ge_ and r18_['teile']['abzug_je'] == {'Wasser': 500, 'Ofen': 600, 'Klima': 0} and r18_['w'] == 0 and r18_['status'] == 'OK', 'GERAET_LESEN_V1 Zaehler, Schalter und Thermostat werden gelesen und abgezogen %s %s' % (ge_, r18_))
        g_['weitere_lesen'] = alt18[5]; sh_.geraete = lambda a_: []
        w18_ = lambda L_, z_='2000': (weitere_lesen(C18(), {'auto_evcc': e14, 'schon': [e14], 'abzug': [('auto.w', e14, 1000.0)]}, tempfile.mkdtemp(), lambda u: {'loadpoints': L_}, Z={'ww18': st(z_), e14: st('0.1')}) or {}).get('attributes', {}).get('summe_w')
        ck(w18_([H_, lp_('Speicher', 2010)]) is None and w18_([H_, lp_('Speicher', 2010)], '0') == 2110.0, 'GERAET_LESEN_V1 zieht ein Ladepunkt soviel wie die Warmwasser-Waermepumpe am eigenen Zaehler, ist er sie')
        ww_.geraete = lambda a_: [d18('Wasser', ['sensor.evcc_speicher_charge_power'])]
        ck(w18_([H_, lp_('Speicher', 2010)]) is None, 'GERAET_LESEN_V1 misst ihr Zaehler den Ladepunkt selbst, zaehlt er nicht als Auto')
        ww_.geraete = lambda a_: [d18('Wasser', ['ww18'])]; sh_.geraete = lambda a_: [d18('Ofen', (), ['sw18'])]
        g18_ = lambda L_: (weitere_lesen(C18(), {'auto_evcc': e14, 'schon': [e14], 'abzug': [('auto.w', e14, 1000.0)]}, tempfile.mkdtemp(), lambda u: {'loadpoints': L_}, Z={'ww18': st('0'), 'sw18': st('on'), e14: st('0.1')}) or {}).get('attributes', {}).get('summe_w')
        ck(g18_([H_, lp_('Gast', 605)]) == 705.0, 'GERAET_LESEN_V1 ein Gast-Auto, das soviel zieht wie die Nennleistung eines Ofens am Schalter, bleibt ein Auto (%s)' % g18_([H_, lp_('Gast', 605)]))
        sh_.geraete = lambda a_: [d18('Ofen', ['ww18'], ['sw18'])]
        ck(stromheizung_abzug({'ww18': st('700')}, ()) == [('Ofen', 700.0, 'gemessen')], 'GERAET_LESEN_V1 Heizung und Warmwasser an einem Zaehler: einmal abgezogen')
        sh_.geraete = lambda a_: [d18('Ofen', (), ['sw18']), d18('Klima', (), (), 'k18'), d18('Nichts')]; ab18_ = geraete_abgezogen(['ww18'])
        ck([x[1:] for x in ab18_] == [(['sw18'], False), (['k18'], False), (['ww18'], True)], 'ABZUG_AB_V1 was abgezogen wird, und was ohnehin schon %s' % ab18_)
        ww_.geraete = lambda a_: 1 / 0; ck(geraete_abgezogen() == [], 'ABZUG_AB_V1 wirft nie'); ck(geraete_lesen() == [], 'GERAET_LESEN_V1 wirft nie')
    finally:
        sh_.geraete, ww_.geraete, g_['standort_lesen'], ha_.HA, zg_.ha_zugang, g_['weitere_lesen'] = alt18
    # V19 BILANZ_V1 und AKKU_ORT_V1: der gemessene Abend an einem fremden Haus (Netz 0, PV 0, Akku entlaedt 390 W, ein Geraet zieht 46 W)
    td19 = tempfile.mkdtemp(); alt19 = (g_['bilanz_gemerkt'], g_['standort_lesen'], ha_.HA, zg_.ha_zugang, g_['weitere_lesen'], g_['geraete_lesen'])
    S19 = {'netz': 'n', 'ac': ['a1'], 'pv': 'p', 'akku_aus': 'ka', 'akku_ein': 'ke', 'abzug': [], 'sonne': 's', 'mess': ['g1', 'g2'], 'ort_pruefen': True, 'akku_draussen': False}
    Z19 = {'n': st('0'), 'a1': st('0'), 'p': st('0'), 'ka': st('390'), 'ke': st('0'), 'g1': st('46'), 'g2': st('unavailable'), 's': st('below_horizon')}

    def lauf19(S_, *Zs, d_=None):   # wie --cron: jede Minute ein eigener Prozess, das Urteil kommt aus der Datei
        d_ = d_ or tempfile.mkdtemp(dir=td19); out = []
        for z_ in Zs:
            M_ = bilanz_gemerkt(d_); s_ = dict(S_, akku_draussen=M_.get('ort') == 'draussen' and M_.get('quellen') == _akku_quellen(S_))
            out.append(bilanz(s_, z_, rechne(s_, z_), d_, True))
        return out
    try:
        R_ = lauf19(S19, *[Z19] * 12)
        ck([x['w'] for x in R_] == [0] * 2 + [None] * 2 + [0] * 0 + [None] + [390] * 7, 'V19 Abend: nach zwei Minuten keine 0 W mehr, nach fuenf zaehlt der Akku dazu %s' % [x['w'] for x in R_])
        ck(R_[4]['status'] == 'PASST NICHT: nach allen Abzuegen bleiben 0 W, gemessene Geraete ziehen aber 46 W' and rechne_bus(R_[4]) == {'w': None, 'status': R_[4]['status'], 'quelle': 'Knoten'}, 'V19 der Status nennt beide Zahlen, auch der Hausverbrauch hat keine %s' % R_[4])
        ck(R_[-1]['status'].startswith('OK: Hausakku zaehlt dazu') and R_[-1]['teile']['akku_dazu_w'] == 390 and rechne_bus(R_[-1])['w'] == 390, 'V19 danach steht der Akku im Verbrauch %s' % R_[-1])
        ck(json.loads(nachrichten(dict(R_[4], stand='x', version='y'))[3][1])['status'].startswith('PASST NICHT') and nachrichten(dict(R_[4], stand='x', version='y'))[2][1] == 'None', 'V19 Meldung: Zustand unbekannt, Grund im Attribut %s' % nachrichten(dict(R_[4], stand='x', version='y'))[2:4])
        W19 = lambda S_=S19, n_=8, **z_: lauf19(S_, *[dict(Z19, **{k: st(v) for k, v in z_.items()})] * n_)[-1]
        ck([W19(a1='385')['w'], W19(a1='300', ka='400')['w'], W19(a1='-900', ka='0', ke='1000', n='1300')['w']] == [385, 300, 400], 'V19 ein Hybrid enthaelt den Akku, entladen und nachts laden: nichts kommt dazu')
        ck([W19(a1='0', ka='0', ke='1000', n='1400')['w'], W19(a1='200', n='100')['w'], W19(ka='150', n='100')['w'], W19(a1='unavailable', n='100')['w'], W19(s='above_horizon', n='100')['w'], W19(dict(S19, ort_pruefen=False), n='100')['w']]
           == [1400, 300, 100, 100, 100, 100], 'V19 Laden bei stillem Ausgang, halb und halb, wenig Leistung, stiller Wechselrichter, Tag oder Zusatzakku: kein Urteil')
        ck([W19(n_=n_, a1='unavailable', n='100')['w'] for n_ in (30, 31)] == [100, 490], 'V19 ein nachts stiller Wechselrichter ohne den Akku: nach einer halben Stunde zaehlt der Akku dazu')
        dh_ = tempfile.mkdtemp(dir=td19); lauf19(S19, *[dict(Z19, a1=st('390'))] * 6 + [dict(Z19, a1=st('unavailable'))] * 40, d_=dh_)
        ck(bilanz_gemerkt(dh_)['ort'] == 'drin' and lauf19(S19, *[dict(Z19, a1=st('1500'), ka=st('1000'), n=st('0'), s=st('above_horizon'))] * 3, d_=dh_)[-1]['w'] == 1500, 'V19 faellt nachts die Verbindung zum Hybrid aus, bleibt der Akku drin')
        ck([x['passt_nicht'] for x in (bilanz_weiter({'leer': [1, 1]}, {'w': 0, 'teile': {'bus_w': 10}}, 60.0, d_) for d_ in (0, 900, 1100, 8000))] == [True, True, False, False], 'V19 bei 8 kW Durchsatz sind 50 W kein Widerspruch')
        dh_ = tempfile.mkdtemp(dir=td19); lauf19(S19, *[dict(Z19, a1=st('390'))] * 6, d_=dh_); lauf19(S19, *[dict(Z19, a1=st('0'), ka=st('0'), ke=st('3000'), n=st('3400'))] * 60, d_=dh_)
        ck(bilanz_gemerkt(dh_)['ort'] == 'drin', 'V19 ein Hybrid, dessen Ausgang beim Laden aus dem Netz 0 meldet, bleibt drin')
        N19 = dict(S19, akku_aus=None, akku_ein=None, akku_netto='kn')
        ck([lauf19(N19, *[dict(Z19, n=st('100'), kn=st(v), a1=st(w))] * 8)[-1]['w'] for v, w in (('390', '0'), ('390', '380'), ('unavailable', '0'))] == [490, 480, 100], 'V19 dasselbe mit der Leistung mit Vorzeichen')
        d19 = tempfile.mkdtemp(dir=td19); lauf19(S19, *[Z19] * 5, d_=d19); T19 = dict(Z19, s=st('above_horizon'), a1=st('3000'), p=st('3000'), ka=st('0'), ke=st('2000'), n=st('-500'))
        ck(lauf19(S19, *[T19] * 9, d_=d19)[-1]['w'] == 500, 'V19 das Urteil der Nacht gilt am Tag: 3000 W Module, 2000 W in den Akku, 500 W ins Netz')
        ck([x['w'] for x in lauf19(S19, *[dict(Z19, a1=st('390'))] * 6, d_=d19)] == [780] * 5 + [390], 'V19 traegt jemand den richtigen Wert ein, dreht das Urteil nach fuenf Minuten')
        ck(lauf19(dict(S19, ac=['a2']), dict(Z19, a2=st('390')), d_=d19)[0]['w'] == 390 and bilanz_gemerkt(d19)['ort'] is None, 'V19 mit anderen Sensoren gilt das alte Urteil sofort nicht mehr')
        ck(lauf19(S19, *[dict(Z19, ka=st('unavailable'))] * 2, d_=(lauf19(S19, *[Z19] * 5, d_=d19), d19)[1])[-1]['w'] is None, 'V19 steckt der Akku nicht darin und ist unlesbar: keine Zahl')
        A19 = dict(S19, ac=None, ort_pruefen=False); leer_ = dict(Z19, ka=st('0')); voll_ = dict(Z19, ka=st('300'))
        L_ = [x['w'] for x in lauf19(A19, *[leer_] * 5 + [voll_] * 9)]
        ck(L_ == [0] * 2 + [None] * 5 + [300] * 7, 'V19 ohne Wechselrichter-Liste: nach drei Minuten keine Zahl, zurueck nach drei guten %s' % L_)
        L_ = [x['w'] for x in lauf19(A19, *[leer_] * 5 + [dict(leer_, g1=st('0'))] * 9)]
        ck(L_ == [0] * 2 + [None] * 12, 'V19 geht das Geraet aus und es bleibt nichts uebrig, wird daraus nicht wieder eine 0 %s' % L_)
        ck([x['w'] for x in lauf19(dict(A19, zusatzakku=True), *[leer_] * 12)] == [0] * 12, 'V19 mit einem Zusatzakku rechnet alles wie V18')
        ck([lauf19(A19, *[dict(leer_, **{k: st(v) for k, v in z_.items()})] * 12)[-1]['w'] for z_ in ({'g1': '0'}, {'g1': '19'}, {'n': '25'}, {'g1': 'unavailable'})] == [0, 0, 25, 0], 'V19 leeres Haus, Standby und Geraete ohne Wert: 0 W bleibt 0 W')
        B_ = dict(A19, abzug=[('heizstab.w', 'hs', 1.0)])
        ck([lauf19(B_, *[dict(leer_, n=st('2000'), hs=st(h_), g1=st('150'))] * 12)[-1]['w'] for h_ in ('2000', '1900')] == [None, 100], 'V19 auch ein doppelter Abzug faellt auf')
        ck([x['w'] for x in lauf19(A19, *[dict(leer_, n=st('-300'))] * 12)] == [0] * 7 + [None] * 5, 'V19 ein dauernd negativer Knoten passt nicht')
        P_ = lauf19(B_, *[dict(leer_, n=st('2600'), hs=st('4000'), g1=st('0'))] * 9)[-1]
        ck(P_['status'] == 'PASST NICHT: abgezogen werden 4000 W, da sind aber nur 2600 W', 'V19 mehr abgezogen als da ist, auch ohne ein weiteres Geraet %s' % P_)
        P_ = lauf19(A19, *[dict(leer_, n=st('-300'))] * 9)[-1]
        ck(P_['status'] == 'PASST NICHT: Netz, PV und Akku ergeben zusammen -300 W' and rechne_bus(P_)['w'] is None, 'V19 der Status nennt die Summe %s' % P_)
        ck([x['w'] for x in lauf19(A19, *([dict(leer_, n=st('-300'))] * 5 + [dict(leer_, n=st('500'))] * 5) * 3)] == ([0] * 5 + [500] * 5) * 3, 'V19 kurze Spitzen bleiben SPITZEN')
        S_g = dict(A19, wp_schaetz={'x': 1}); alt_s = g_['wp_schaetzen']; g_['wp_schaetzen'] = lambda *a_: (500.0, None)
        ck(lauf19(S_g, *[dict(leer_, n=st('300'))] * 12)[-1]['w'] == 0, 'V19 eine zu hoch geschaetzte Waermepumpe ist kein Widerspruch'); g_['wp_schaetzen'] = alt_s
        open(bilanz_datei(td19), 'w').write('{"ort": "drau'); ck(bilanz_gemerkt(td19) == {} and [(open(bilanz_datei(td19), 'w').write(x_), bilanz_gemerkt(td19))[1] for x_ in ('{"leer": 5}', '{"n": "x"}', '[]')] == [{}] * 3 and bilanz_merken({'a': 1}, os.path.join(bilanz_datei(td19), 'x')) is None, 'V19 abgerissene Datei und voller Datentraeger halten nichts auf')
        gel19 = []

        class C19:
            def __init__(self, *a_, **k_): pass

            def zustand(self, e):
                gel19.append(e); return dict(Z19, n=st(netz19)).get(e)
        g_['standort_lesen'] = lambda: dict(A19, akku_netto=None, wp_laeuft=None, wp_phasen=None); ha_.HA = C19; zg_.ha_zugang = lambda **k_: (); g_['weitere_lesen'] = lambda *a_, **k_: None; g_['geraete_lesen'] = lambda rein=False: []
        netz19 = '800'; live_lesen(); a_ = list(gel19); netz19 = '-385'; live_lesen()
        ck('g1' not in a_ and 'g1' in gel19, 'V19 die uebrigen Geraete werden nur gefragt, wenn kaum Verbrauch uebrig bleibt %s' % gel19)
        h19, hd_ = os.environ.get('HOME'), tempfile.mkdtemp(dir=td19); W_ = {'': hd_ + '/grundlast'}
        try:
            for x_ in ('data/kette/kern', 'data/kette', 'data'):
                os.makedirs(hd_ + '/data/kette/kern/grundlast', exist_ok=True); os.environ['HOME'] = os.path.join(hd_, x_); W_[x_] = os.path.dirname(ladepunkte_datei())
            os.environ['HOME'] = hd_; W_[''] = W_[''] == os.path.dirname(bilanz_datei())
        finally:
            os.environ.pop('HOME') if h19 is None else os.environ.update(HOME=h19)
        ck(W_ == {'': True, **{x_: hd_ + '/data/kette/kern/grundlast' for x_ in ('data/kette/kern', 'data/kette', 'data')}}, 'V19 HEIM_V1 Grundlast, Zeitreihe und Motor lesen denselben Ordner %s' % W_)
        g_['_BILANZ'] = False; ck(lauf19(S19, *[Z19] * 12)[-1]['w'] == 0, 'V19 Rueckweg: wie V18')
    finally:
        g_['_BILANZ'] = True; g_['bilanz_gemerkt'], g_['standort_lesen'], ha_.HA, zg_.ha_zugang, g_['weitere_lesen'], g_['geraete_lesen'] = alt19
    # V16 GERAET_KEIN_AUTO_V1: ein Heizstab an evcc, den die App ueber einen eigenen Zaehler kennt
    R16_ = lambda w_, **k_: lp_('Heizstab', w_, **k_)
    S16_ = {'auto_evcc': e14, 'schon': [e14, 'hs', 'p1', 'p2'], 'abzug': [('wp.el_w', ['p1', 'p2'], 1.0), ('heizstab.w', 'hs', 1.0), ('auto.w', e14, 1000.0)]}
    Z16_ = lambda hs_, wp_='0', au_='0.1': {'hs': st(hs_), 'p1': st(wp_), 'p2': st(wp_), e14: st(au_), 'n': st('2700'), 's': st('below_horizon')}

    def les16(L_, Z_):
        c_ = C14(); c_.da = (); del c_.gefragt[:]
        return weitere_lesen(c_, S16_, td14, lambda u: {'loadpoints': L_} if L_ is not None else 1 / 0, Z=Z_)
    a16 = lambda z_: (z_ or {}).get('attributes', {}).get('summe_w')
    z16 = les16([H_, R16_(2010)], Z16_('2000')); r = rechne(dict(S16_, netz='n', ac=None, sonne='s'), dict(Z16_('2000'), **({WEITERE: z16} if z16 else {})))
    ck(z16 is None and geraete_gemerkt(td14) == {'Heizstab': 0} and ladepunkte_gemerkt(td14) == [] and (r['w'], r['status'], r['teile']['abzug_je']) == (600, 'OK', {'wp.el_w': 0, 'heizstab.w': 2000, 'auto.w': 100}), 'V16 Haus 600 W, Heizstab 2000 W an evcc und am eigenen Zaehler: einmal abgezogen %s' % r)
    ck(les16([H_, R16_(0)], Z16_('0')) is None and les16([H_, R16_(None)], Z16_('0')) is None and les16(None, Z16_('0')) is None and geraete_gemerkt(td14) == {'Heizstab': 0}, 'V16 steht er oder ist er unlesbar, gilt das letzte Mal: kein Ausfall')
    ck(a16(les16([H_, G_, R16_(2010)], Z16_('2000'))) == 11100.0 and [x['titel'] for x in ladepunkte_gemerkt(td14)] == ['Garage 2'], 'V16 die zweite Wallbox daneben zaehlt weiter')
    ck([a16(les16([H_, R16_(5000)], Z16_('2000'))) for _i in range(7)] == [None] * 5 + [5100.0] * 2 and geraete_gemerkt(td14) == {} and a16(les16([H_, R16_(0)], Z16_('0'))) == 100.0, 'V16 zieht er laenger als fuenf Minuten anders als jeder Verbraucher, ist er ein Auto')
    ck([a16(les16([H_, R16_(a_)], Z16_(b_))) for a_, b_ in ((2010, '2000'), (2010, '0'), (0, '0'), (0, '2000'), (2010, '2000'))] == [None] * 5 and geraete_gemerkt(td14) == {'Heizstab': 0}, 'V16 evcc liest eine Minute spaeter als der Zaehler: beim Schalten nicht vergessen')
    gem_ = lambda: geraete_gemerkt(td14)
    ck(les16([H_, lp_('Robi', 150, vehicleName='robi')], Z16_('152')) is None and gem_() == {'Robi': 0} and les16([H_, lp_('Robi', 0, vehicleName='robi')], Z16_('0')) is None and gem_() == {'Robi': 0}, 'V19 KLEIN_LADER_V1 Maehroboter mit Fahrzeug und eigenem Zaehler: einmal abgezogen')
    ck(a16(les16([H_, lp_('Robi', 1400, vehicleName='robi')], Z16_('1400'))) == 1500.0 and gem_() == {'Robi': IST_AUTO}, 'V19 KLEIN_LADER_V1 ab 1000 W ist es sofort ein Auto')
    ck([a16(les16([H_, lp_('Robi', w_, vehicleName='robi')], Z16_(v_))) for w_, v_ in ((310, '300'), (0, '300'), (7000, '300'))] == [410.0, 100.0, 7100.0], 'V19 KLEIN_LADER_V1 und bleibt es, auch wenn es am Ende so wenig laedt wie ein Verbraucher')
    ck([a16(les16([H_, lp_('Stab 9', 2010, vehicleName=f_)], Z16_('2000'))) for f_ in ('ev1', None, None)] == [2110.0, None, None], 'V19 KLEIN_LADER_V1 ein Heizstab, dem evcc eine Minute lang ein Fahrzeug zuordnet, wird danach wieder nur einmal abgezogen')
    S16b_ = dict(S16_, auto_evcc='sensor.wallbox_leistung'); alt16_ = S16_; S16_ = S16b_
    ck([a16(les16([lp_('Links', a_, vehicleName='a'), lp_('Rechts', b_, vehicleName='b')], Z16_('300'))) for a_, b_ in ((7000, 0), (310, 0), (0, 0), (0, 11000))] == [7000.0, 310.0, 0.0, 11000.0], 'V19 KLEIN_LADER_V1 eigener Zaehler am Auto, zwei Wallboxen: jede Ladung zaehlt'); S16_ = alt16_
    ck(a16(les16([H_, lp_('Robi 2', 300, vehicleName='robi')], Z16_('0'))) == 400.0, 'V19 KLEIN_LADER_V1 ohne eigenen Zaehler wird er wie bisher abgezogen')
    ck(a16(les16([H_, lp_('Garage 9', 2000, vehicleName='ev1')], Z16_('2000'))) == 2100.0 and geraete_gemerkt(td14) == {'Garage 9': IST_AUTO}, 'V16 an einer Wallbox mit Fahrzeug zaehlt die gleiche Leistung nicht')
    ck(les16([H_, lp_('Stab 3', 3100)], Z16_('3000')) is None and a16(les16([H_, lp_('Stab 4', 3200)], Z16_('3000'))) == 3300.0 and a16(les16([H_, lp_('Gast', 3000)], Z16_('0', '1500'))) == 3100.0, 'V16 5 % Spiel; zieht ein Gast-Auto soviel wie die Waermepumpe, bleibt es ein Auto')
    ck(a16(les16([H_, R16_(2000), lp_('Garage 2', 2010)], Z16_('2000'))) in (2110.0, 2100.0), 'V16 jeder Verbraucher erklaert einen Ladepunkt, nicht zwei')
    ck(a16(les16([H_, lp_('Garage', 2010), lp_('Garage', 11000)], Z16_('2000'))) == 11100.0 and geraete_gemerkt(td14) == {}, 'V16 zwei gleiche Titel: nur der eine ist der Heizstab, gemerkt wird nichts')
    c16_ = C14(); c16_.da = (); r16_ = weitere_lesen(c16_, dict(S16_, schon=S16_['schon'] + ['sensor.evcc_pumpe_charge_power'], abzug=S16_['abzug'] + [('verbraucher p', 'sensor.evcc_pumpe_charge_power', 1.0)]), td14, lambda u: {'loadpoints': [H_, lp_('Pumpe', 2030), lp_('Gast', 2030)]}, Z=dict(Z16_('0'), **{'sensor.evcc_pumpe_charge_power': st('2030')}))
    ck(a16(r16_) == 2130.0, 'V16 ein Verbraucher, der selbst der Ladepunkt ist, erklaert keinen zweiten')
    ck(a16(les16([H_, lp_('Stab 2', 90), G_], Z16_('90'))) == 11190.0, 'V16 unter 100 W wird nichts verglichen')
    ck(les16([H_, lp_('Klima', 900, chargerFeatureIntegratedDevice=True)], Z16_('0')) is None and ladepunkte_gemerkt(td14) == [], 'V16 ein Dauergeraet laut evcc ist kein Auto')
    ck(a16(les16([lp_('Einfahrt', 2000), G_], Z16_('2000', au_='2.0'))) == 13000.0, 'V16 der Ladepunkt der Rolle auto.w ist immer ein Auto')
    g_['_GERAET_KEIN_AUTO'] = False; ck(a16(les16([H_, R16_(2010)], Z16_('2000'))) == 2110.0, 'V16 Rueckweg: aus rechnet wie V15'); g_['_GERAET_KEIN_AUTO'] = True
    import shutil
    for d_ in (td19, td14, td, td3, td4, td6, td13):   # V4: die Wegwerf-Ordner des Selbsttests gehen wieder weg
        shutil.rmtree(d_, ignore_errors=True)
    print('SELBSTTEST %s %d ok / %d FEHL' % (VERSION, ok[0], ok[1]))
    return 0 if not ok[1] else 1


def main(a):
    if '--selftest' in a:
        return selbsttest()
    if '--zustaende' in a:
        Z = json.load(open(a[a.index('--zustaende') + 1], encoding='utf-8'))
        r = ergebnis(Z)
        print(zeile(r))
        print(zeile2(r))
        if '--json' in a:
            json.dump(r, open(a[a.index('--json') + 1], 'w'))
        return 0
    if '--dry' in a or '--cron' in a:
        try:
            C, Z = live_lesen()
        except Exception as x:
            print('%s ABBRUCH: HA nicht lesbar (%s: %s)' % (VERSION, type(x).__name__, str(x)[:120]))
            return 1
        r = ergebnis(Z, merken='--cron' in a)
        if '--dry' in a:
            print(zeile(r))
            print(zeile2(r))
            sz = Z.get('sun.sun') or {}; h = _hoehe(sz)   # V4 DAEMMERUNG_V1: Zustand und Hoehe, wie rechne() sie liest
            print('SONNE %s . Hoehe %s . Schwelle %g Grad' % (sz.get('state'), ('%.1f Grad' % h) if h is not None else 'unlesbar', DAEMMERUNG_GRAD))
            for k, x in (('haus.ac_bus_w', r['bus']), ('wp.aufnahme_w', r['wp'])):   # V2: gegen die Vorlagen
                try:
                    v = C.zustand(basis_anlage.ent(k))
                    print('VERGLEICH %s %s W (Vorlage) . Differenz %s W' % (k, (v or {}).get('state'),
                          ('%+d' % (x['w'] - round(float(v['state'])))) if x.get('w') is not None and _zahl(v) is not None else '-'))
                except Exception as y:
                    print('VERGLEICH %s unlesbar (%s)' % (k, str(y)[:80]))
            try:
                v = C.zustand(basis_anlage.ent('haus.grundlast_kw'))
                print('VERGLEICH haus.grundlast_kw %s W (Vorlage) . Differenz %s W' % (
                    (v or {}).get('state'), ('%+d' % (r['w'] - round(float(v['state'])))) if r['w'] is not None and _zahl(v) is not None else '-'))
            except Exception as x:
                print('VERGLEICH haus.grundlast_kw unlesbar (%s)' % str(x)[:80])
            return 0
        statuslog(r)
        if os.environ.get('ES_SCHATTEN') == '1' and not meldet():   # SCHATTEN_DATEI_V1: der Kern im Schatten der App -- nie MQTT, nie ein POST (der Sensor gehoert dem Rechner); MELDEN_APP_V1: nur ohne ES_MELDET
            return schatten_ablegen(r)
        rc_m = 0   # MELDEN_APP_V1
        if meldet():   # MELDEN_APP_V1: die App meldet -- die Datei wie V6 (Auskunft kern_grundlast der App) UND der MQTT-Weg wie V5
            rc_m = schatten_ablegen(r)   # MELDEN_APP_V1
            if ueber_tor():   # MELDEWEG_V1: kein Broker im Haus
                return tor_senden(r) or rc_m   # MELDEWEG_V1
            if melden_fehlt():   # MELDEN_APP_V1: kein Zugang in der Umgebung -- nie die Vorgabe-Adresse, nichts gesendet
                print('%s %s ABBRUCH: %s' % (VERSION, r['stand'], melden_fehlt()))   # MELDEN_APP_V1
                return 1   # MELDEN_APP_V1
        try:
            from basis import publish, zugang
            publish.mqtt_senden(zugang.umgebung(), nachrichten(r))
        except Exception as x:
            print('%s %s ABBRUCH: MQTT (%s: %s)' % (VERSION, r['stand'], type(x).__name__, str(x)[:120]))
            return 1
        return rc_m   # MELDEN_APP_V1: ohne ES_MELDET 0 wie V5; meldet die App, zaehlt die Datei mit
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
