#!/usr/bin/env python
# ecoflow_ost_manager.py v3.12 (SCHALTER_ABBAU_V2, 08.11.2026: VIERTEL_AUFTRAG fest) . v3.11 (VIERTEL_AUFTRAG_V1, 05.11.2026: um :01 der Auftrag des laufenden Viertels) . v3.8 (D2_LEISTUNG_V1, 12.10.2026: die Ausgangsleistung folgt dem Plan) - S4-Exekutor Ecoflow-Delta2 (Balkon Ost). v3.5 PREIS_HALT_V1 (09.10.2026): haelt der BYD fuer teurere Viertel (Fenster des Verteilers), liefert Live nicht. v3.4 SCHREIBFEHLER_V1 (05.10.2026, Review R-03): Schreibfehler in Folge als Attribut . v3.3 LAUF_TZ_V1 (05.10.2026): 'lauf' mit Zeitzone.
# v1 (25.09.2026, VERTEILER_AUFTRAG_V1, Betreiber: "den delta schon dazu - dafuer ist er ja da", alle Register automatisch):
#   mit ~/ecoflow_ost_manager/VERTEILER_OK folgt der Modus dem Auftrag des Verteilers (sensor.verteiler, Attribut
#   delta2.auftrag supply/storage; V19: bis 0 %, wenn danach die Sonne kommt, sonst haelt sie 30 %) -- nur wenn der Plan
#   <= 30 min alt ist und status/delta2_status OK sind. Sonst, und ohne die Datei, der alte Weg ueber die Empfehlung.
#   Offline -> storage wie bisher. Die Grenzen min/max stellt er NICHT (Betreiber: 0 / 100 am 25.09.); er schaltet nur den Modus.
#   Rueckweg: rm ~/ecoflow_ost_manager/VERTEILER_OK
# v2 (26.09.2026, LADEGRENZE_V1, Betreiber: "soll ja nicht auf 100% stehen dauerhaft - nur bei erneutem bedarf halt rechtzeitig
#   hoch"; Ruhe 70 %): mit ~/ecoflow_ost_manager/LADEGRENZE_OK stellt er die Ladegrenze (Rolle d2.ladegrenze) auf
#   delta2.ladegrenze des Verteilers (70 oder 100; V21 D2_LADEGRENZE_V1) -- nur online, nur bei Abweichung, mit Nachlese;
#   Plan alt/kaputt -> er stellt nichts (der letzte Wert bleibt). Damit ist er EIN Schreiber auch fuer die Ladegrenze;
#   min_discharge_level (0) und die Ausgangsleistung bleiben Handwerte. Log ~/ecoflow_ost_manager/ladegrenze.csv.
#   Rueckweg: rm ~/ecoflow_ost_manager/LADEGRENZE_OK (der Wert bleibt stehen, von Hand: 70 oder 100)
# v2.1 (26.09.2026, NACHLESE_V1): Nachlese mit bis zu drei Versuchen (2 / 5 / 10 s nach dem Schreiben) statt einem nach 2 s --
#   die EcoFlow-Cloud meldet den neuen Wert spaeter (26.09. 12:55: ja->70, nach 2 s noch 100, am Geraet dann 70 = ABWEICHUNG
#   im Log, obwohl es wirkte). Kein zweites Schreiben. Log-Text: 'ok' / 'ok nach Versuch n' / 'ABWEICHUNG: <wert>'.
# v3 (04.10.2026, LIVE_V1, Betreiber: "die regel fuer den ecoflow sollte heissen liefern wenns sonst ausm netz kommt -- bzw. preislich
#   sinnvoll ... weil er bis morgen frueh sonst sicherlich nicht gebraucht wird"): mit --live (Cron jede Minute) liefert die Delta 2
#   SOFORT, wenn das Haus 2 min lang ueber 150 W aus dem Netz zieht -- aber nur die Menge, die der Plan bis zur naechsten
#   PV-Nachladung NICHT fuer seine teuersten Netz-Viertel braucht (frei_kwh - geplante Viertel x Leistung/4). Stopp: Freimenge
#   verbraucht, Untergrenze des Plans, 3 min Einspeisung ueber 200 W (fruehestens nach 5 min), Geraet offline oder Plan alt.
#   Er bleibt der EINE Schreiber: der Live-Lauf und der 15-min-Lauf teilen ~/ecoflow_ost_manager/live.json; solange Live aktiv
#   und frisch ist (<= 3 min), haelt auch der 15-min-Lauf 'supply'. SCHARF nur mit ~/ecoflow_ost_manager/LIVE_OK (des Betreibers Akt),
#   sonst rechnet Live im Schatten mit (Log live.csv). Rueckweg: rm ~/ecoflow_ost_manager/LIVE_OK (+ Crontab-Zeile raus).
# Liest sensor.ecoflow_ost_empfehlung (laden/entladen/halten) -> Ziel-Modus fuer
# den Modus (Rolle d2.modus). Eigene Waechter, fail-safe = Reserve schonen (storage).
# EW8_D2_NORMAL_V1 (v3.19, 21.11.2026; fest seit v3.21 EW8_ABBAU_V1): die Empfehlung entscheidet nichts mehr -- ohne guten Plan gilt der Normalzustand des Katalogs
#   (stellwege.d2.normal: speichern, Abgabeleistung 800 W); sie steht im 15-min-Lauf nur noch als Zeuge in log.csv (Spalte empfehlung) und im MQTT-Attribut.   # EW8_D2_NORMAL_V1
#
# SCHREIBT NUR mit --scharf UND ~/ecoflow_ost_manager/SCHARF_OK (des Betreibers Freigabe).
#   ACHTUNG: Vor SCHARF_OK den Schreibweg beweisen: ~/wp/bin/python ~/ecoflow_ost_probe.py --noop
# EIN Schreiber auf dem Ecoflow-select. Beruehrt NIE BYD/batcontrol (liest nur die Empfehlung).
#
# Aufruf: ~/wp/bin/python ~/ecoflow_ost_manager.py            (einmal, Ausgabe)
#         ~/wp/bin/python ~/ecoflow_ost_manager.py --cron     (still, Cron 3-59/15)
#         ~/wp/bin/python ~/ecoflow_ost_manager.py --selftest (reine Logik, kein HA)
# ~/.wp_env: HASS_URL HASS_TOKEN [MQTT_USER MQTT_PASS MQTT_HOST]
import os, sys, csv, json, time, math, datetime as dt
sys.path.append(os.path.expanduser('~'))
from basis import ha as basis_ha, plan, publish, zugang   # EF_BASIS_V1 (v3.9, b1510f): Zugang, HA, Plan-Frische, MQTT
from basis import anlage as basis_anlage   # ROLLEN_EF_V1 (nur B)
def _e(schluessel):   # ROLLEN_EF_V1 (nur B): Schluessel -> entity_id aus ~/anlage (Zielbild E1); Rolle fehlt am Standort -> None (Lesen scheitert wie bei einem toten Sensor)
    try:   # ROLLEN_EF_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_EF_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_EF_V1 (nur B)
        return None   # ROLLEN_EF_V1 (nur B)

HOME = os.path.expanduser('~')
DIR = os.path.join(HOME, 'ecoflow_ost_manager'); os.makedirs(DIR, exist_ok=True)
SCHARF_OK = os.path.join(DIR, 'SCHARF_OK')
SEL = _e('d2.modus')
EMP = _e('aus.ecoflow_empfehlung')
STATUS = _e('d2.status')
MODES = {'laden': 'Prioritize power storage',
         'entladen': 'Prioritize power supply',
         'halten': 'Prioritize power storage'}
FAILSAFE = 'Prioritize power storage'      # Reserve schonen: nie ungewollt entladen
VERT = _e('aus.verteiler')
VERTEILER_OK = os.path.join(DIR, 'VERTEILER_OK')
VERT_MAX_MIN = 30.0                        # wie Z3/Z4: aelter -> der alte Weg
VERT_AUFTRAG = {'supply': 'Prioritize power supply', 'storage': 'Prioritize power storage'}
LADEGRENZE = _e('d2.ladegrenze')   # v2 LADEGRENZE_V1
LADEGRENZE_OK = os.path.join(DIR, 'LADEGRENZE_OK')
LG_ERLAUBT = (70.0, 100.0)                  # Betreiber 26.09.: Ruhe 70 %, Bedarf 100 %
CRON = '--cron' in sys.argv
# v3 LIVE_V1
LIVE_OK = os.path.join(DIR, 'LIVE_OK')
LIVE_JSON = os.path.join(DIR, 'live.json')
NETZ = _e('netz.w')          # W, + = Bezug (ANLAGE: Hausanschluss)
D2_SOC = _e('d2.soc')             # SoC-Wahrheit (ANLAGE; ostfassade_battery_charge meldet nachts 0)
D2_PW = _e('d2.last_w') # Ausgangsleistung, Handwert 800 W (derselbe Leser wie der Verteiler)
D2_KAP_KWH = 1.024                                     # = Z5_D2_KAP_KWH im Verteiler (Datenblatt 1024 Wh)
LIVE_START_W, LIVE_START_N = 150.0, 2                  # Bezug > 150 W in 2 Minuten hintereinander
LIVE_STOP_W, LIVE_STOP_N, LIVE_MIN_LAUF = 200.0, 3, 5.0   # Einspeisung > 200 W in 3 Minuten, fruehestens nach 5 min
LIVE_FRISCH_S = 180.0                                  # so lange gilt ein Live-Zustand fuer den 15-min-Lauf
# v3.1 LIVE_V2 (04.10.2026, Betreiber: "das wird aus den schaltzeiten kommen weil der gen24 ja traege ist ... induktionsplatte taktet"):
# ein Netzbezug zaehlt nur, wenn der Hausakku in dem Moment NICHT liefern kann oder darf -- am Maximum, vom Auto-Deckel begrenzt,
# 'Avoid Discharge' oder an der harten Grenze. Die Regelpausen des Gen24 loesen nichts mehr aus. Stopp zusaetzlich, wenn der BYD
# 3 min lang wieder 1 kW Luft hat (mindestens 5 min Lauf). BYD unlesbar -> kann (konservativ: Live startet nicht).
BYD_W = _e('akku.w_evcc')                    # W, + = Entladung (gemessen 15.09., REGELN_TECHNIK Paragraf 11.38)
BYD_SOC = _e('akku.soc')
BYD_MOD = _e('aus.byd_manager_modus')
BYD_MAX_W = 8500.0                                     # gemessen 04.10.: 9.040-9.054 W Dauer bei 11 kW Auto -> ab 8,5 kW 'am Maximum'
BYD_LUFT_W = 1000.0                                    # so viel Luft braucht er, bevor die Delta 2 wieder aufhoert
# v3.4 SCHREIBFEHLER_V1 (05.10.2026, Review R-03, Muster byd_manager v1.8): scharfe 15-min-Laeufe in Folge, in denen das Schreiben
# scheiterte (Modus oder Ladegrenze: FEHLER, Nachlese-ABWEICHUNG, Modus-Ziel nicht unter den Optionen) -> Attribute
# schreibfehler_folge (der Waechter in HA meldet ab 2), schreibfehler_letzter, schreibfehler_seit; Zustand
# ~/ecoflow_ost_manager/schreibfehler.json. Der Live-Lauf zaehlt nicht mit: er schreibt nur beim Wechsel, und weicht der Modus
# danach ab, schreibt der naechste 15-min-Lauf nach -- dessen Fehler zaehlen.
# v3.5 PREIS_HALT_V1 (09.10.2026, Betreiber: "jeder ct zaehlt"): 09.10. 16:04 lieferte Live 0,70 kWh in ein Viertel zu 23 ct, in dem der
# BYD auf Wunsch des Verteilers hielt (GRENZE 0 W: der Strom ist abends 27-31 ct wert). Ein Entlade-Fenster mit Quelle '(Verteiler)' ist
# ein Halten fuer spaeter, kein Limit: Live startet dann nicht und gibt ab, wenn es laeuft; wann die Delta 2 liefert, entscheidet der
# Plan (z5_delta2: die teuersten Viertel mit Netz). Auto-Deckel und Maximum wie bisher.
TAKT_MINUTE = 1   # TAKT_V1 (09.10.2026): der 15-min-Lauf laeuft 1-59/15 (vorher 3-59/15), eine Minute nach dem byd_manager (0-59/15)
# v3.7 NETZLADEN_HALT_V1 (11.10.2026, Betreiber: "ecoflow regel jetzt, sonst vergessen wirs"): laedt der BYD auf Wunsch des Verteilers V52
# aus dem Netz (CHARGE_MIN in 'wuerde' des byd_manager v1.9, Lauf <= 15 min alt), ist der Netzbezug gewollt und billig -- Live startet
# nicht und gibt ab, wenn es laeuft (wie PREIS_HALT). Sonst lieferte die Delta 2 nachts zum billigsten Preis, oft an der harten Grenze.
NETZLADEN_HALT = True   # Rueckweg: sed -i 's/^NETZLADEN_HALT = True/NETZLADEN_HALT = False/' ~/ecoflow_ost_manager.py
SCHREIBFEHLER = True   # Rueckweg (alles wie v3.3): sed -i 's/^SCHREIBFEHLER = True/SCHREIBFEHLER = False/' ~/ecoflow_ost_manager.py
D2_UNTERGRENZE_TOT = True   # D2_UNTERGRENZE_TOT_V1 (v3.18): ohne lesbare delta2.untergrenze kein Live (tot ist nie 0). Rueckweg: sed -i 's/^D2_UNTERGRENZE_TOT = True/D2_UNTERGRENZE_TOT = False/' ~/ecoflow_ost_manager.py
# v3.8 D2_LEISTUNG_V1 (12.10.2026, Betreiber: "er kann nur 600 W ... dass er dann schon vorher gedaempft, also geringer als der aktuelle
# Hausverbrauch mitschiebt ... sonst schieben wirs bloss wieder anteilig in den BYD"): der PowerStream speist im Liefer-Modus genau
# die Liefer-Leistung (Rolle d2.last_w; 0..800 W, Stufe 100, bis v3.7 Handwert 800). Er wird der EINE Schreiber auch dafuer:
# liefern nach Plan -> delta2.leistung_w des Verteilers (V59: nie ueber Netz/Haushalt des Viertels, 100-W-Stufen); liefern Live -> der
# Netzbezug beim Start, abgerundet (nie mehr als das Haus zieht); speichern, ohne Plan, Plan ohne Leistung -> 800 W (der Handwert: tags
# drosselt nichts den Balkon). Beim Wechsel auf liefern zuerst die Leistung, dann der Modus. Nur online, nur bei Abweichung, mit
# Nachlese; Fehler zaehlen im Schreibfehler-Zaehler. SCHARF nur mit ~/ecoflow_ost_manager/LEISTUNG_OK (des Betreibers Akt), sonst Schatten
# (Log leistung.csv). Rueckweg: rm ~/ecoflow_ost_manager/LEISTUNG_OK (+ von Hand 800 W) . ganz: sed -i 's/^LEISTUNG = True/LEISTUNG = False/'
LEISTUNG = True
LEISTUNG_OK = os.path.join(DIR, 'LEISTUNG_OK')
D2_PW_RUHE, D2_PW_STUFE, D2_PW_MAX = 800.0, 100.0, 800.0   # gemessen 12.10.: Handwert 800, Stufe 100, max 800
# v3.11 VIERTEL_AUFTRAG_V1 (05.11.2026, Review 05.10. K-12, Verteiler V98 D2_NAECHSTES_V1): der Lauf um :01 las den Plan von :51 und
# stellte bis zur Kette um :06 den Auftrag des abgelaufenen Viertels ein (~5 min je Wechsel liefern/speichern). Der Verteiler V98 gibt
# delta2.naechstes = {t, auftrag, leistung_w} fuer das Viertel nach seinem laufenden; ist t das laufende Viertel dieses Laufs, gelten
# dessen Auftrag und Leistung (Modus, Leistung und 'Plan liefert ohnehin' im Live-Lauf), sonst wie v3.10 'auftrag'/'leistung_w'.
# Frische und Status des Plans wie bisher. Sichtbar: 'warum' endet auf '(Viertel HH:MM)'.
# Fest seit v3.12 (SCHALTER_ABBAU_V2 (V102), abgenommen 08.11. 15:46).


def d2_jetzt(a, jetzt):
    """v3.11 VIERTEL_AUFTRAG_V1: -> (auftrag, leistung_w, wo) fuer das laufende Viertel aus frischen Verteiler-Attributen a. Traegt
    delta2.naechstes das laufende Viertel (der Plan stammt aus dem Viertel davor), gelten dessen Werte (wo = 'Viertel HH:MM'), sonst
    delta2.auftrag/leistung_w wie v3.10 (wo = ''). Rein, wirft nie."""
    d2 = a.get('delta2') if isinstance(a, dict) and isinstance(a.get('delta2'), dict) else {}
    if jetzt is not None:
        try:
            n_ = d2.get('naechstes')
            if isinstance(n_, dict) and n_.get('auftrag') in VERT_AUFTRAG:
                jq = jetzt.replace(minute=jetzt.minute - jetzt.minute % 15, second=0, microsecond=0)
                if dt.datetime.fromisoformat(str(n_.get('t'))) == jq:
                    return n_['auftrag'], n_.get('leistung_w'), 'Viertel %s' % jq.strftime('%H:%M')
        except (TypeError, ValueError, AttributeError):
            pass
    return d2.get('auftrag'), d2.get('leistung_w'), ''


VERSION = 'v3.23'   # SCHREIB_URL_V1 (07.12.2026, Buendel e4412d): Dienst-Aufrufe an SCHREIB_URL, wenn gesetzt (App: Schreibtor); ohne die Umgebung wie v3.22 . SCHALTER_FEST_EF_V1 (06.12.2026, Aufraeumen 3, Buendel e3912f): PREIS_HALT und D2_BOOL_KEINE_ZAHL fest (Abnahme erledigt, EcoFlow log.csv) -- Entscheidung wie v3.21 (Syntaxbaum), Rueckweg ein --zurueck . v3.21 EW8_ABBAU_V1 (22.11.2026, Bau-Auftrag 07.12. Nr. 6, Buendel e1312b; EW8 an der Delta 2 abgenommen im Echtfall 22.11. 16:16 und --live 16:15-16:21), Schalter D2_NORMAL fest: ohne guten Plan bzw. gute Absicht gilt immer der Normalzustand des Katalogs -- die Wege, die mit Schalter aus auf ... (gekuerzt e3812d; weitere Marken: TEST_SPERRE_V1, STELLWEG_TEST_V1, EW8_D2_NORMAL_V1, EW7_NIEDRIG_V1, D2_UNTERGRENZE_TOT_V1, ABSICHT_D2_V1, TREIBER_D2_V1, ABSICHT_V1, MANAGER_MITSCHNITT_V1, FENSTER_BIS_V1, OHNE_DING_V1, ROLLEN_EF_V1, SCHALTER_ABBAU_V2, VIERTEL_AUFTRAG_V1, FENSTER_LESER_V1, EF_BASIS_V1; die ganze Geschichte: ~/.ein/repo git log und LIESMICH)
def say(s=''):
    if not CRON:
        print(s)


def creds():
    return zugang.umgebung()


def ziel_modus(emp_state, status_state):
    """Empfehlung + Geraetestatus -> Ziel-Modus. Unbekannt/offline -> FAILSAFE (storage)."""
    if (status_state or '').lower() not in ('online', 'on'):
        return FAILSAFE, 'geraet offline -> fail-safe'
    key = (emp_state or '').lower()
    if key not in MODES:
        return FAILSAFE, 'empfehlung unklar (%r) -> fail-safe' % emp_state
    return MODES[key], 'empfehlung=%s' % key


def _verteiler_frisch(v, jetzt):
    """v2: -> (Attribute, None) wenn der Plan frisch und OK ist, sonst (None, Grund). Gilt fuer Auftrag und Ladegrenze."""
    if isinstance(v, dict) and '_d2_absicht' in v:   # ABSICHT_D2_V1: der Absicht-Weg ohne gute Absicht -- der Weg 'Verteiler fehlt', Grund 'Absicht: ...'
        return None, 'Absicht: %s' % v['_d2_absicht']   # ABSICHT_D2_V1
    if not v:
        return None, 'Verteiler fehlt'
    a = v.get('attributes') or {}
    try:
        alter = plan.alter_min(str(a.get('stand')), jetzt)
    except Exception:
        return None, 'Verteiler ohne lesbaren stand (%r)' % a.get('stand')
    if not plan.frisch(alter, VERT_MAX_MIN):
        return None, 'Verteiler %.0f min alt' % alter
    if not plan.status_ok(a.get('status', '')):
        return None, 'Verteiler-Status %s' % str(a.get('status'))[:40]
    if not plan.status_ok(a.get('delta2_status', '')):
        return None, 'delta2_status %s' % str(a.get('delta2_status'))[:40]
    return a, None


def ziel_aus_verteiler(v, jetzt):
    """VERTEILER_AUFTRAG_V1: sensor.verteiler (dict aus /api/states) -> (Ziel-Modus oder None, Grund). None = alter Weg."""
    a, g = _verteiler_frisch(v, jetzt)
    if a is None:
        return None, g
    auf, _lw, wo = d2_jetzt(a, jetzt)   # v3.11 VIERTEL_AUFTRAG_V1: das laufende Viertel
    if auf not in VERT_AUFTRAG:
        return None, 'Verteiler-Auftrag unklar (%r)' % auf
    return VERT_AUFTRAG[auf], 'verteiler=%s%s' % (auf, (' (%s)' % wo) if wo else '')


def ladegrenze_aus_verteiler(v, jetzt):
    """v2 LADEGRENZE_V1: -> (Soll 70/100 oder None, Grund). None = nichts stellen (der letzte Wert bleibt)."""
    a, g = _verteiler_frisch(v, jetzt)
    if a is None:
        return None, g
    d2 = a.get('delta2') if isinstance(a.get('delta2'), dict) else {}
    if d2_bool(d2.get('ladegrenze')):   # EW7_NIEDRIG_V1: True/False ist keine Ladegrenze -- wie unlesbar (float(True) waere 1.0)
        return None, 'Ladegrenze fehlt (%r)' % d2.get('ladegrenze')   # EW7_NIEDRIG_V1
    try:
        lg = float(d2.get('ladegrenze'))
    except (TypeError, ValueError):
        return None, 'Ladegrenze fehlt (%r)' % d2.get('ladegrenze')
    if lg not in LG_ERLAUBT:
        return None, 'Ladegrenze %r nicht erlaubt' % lg
    return lg, 'verteiler=%d' % lg


def lg_entscheid(soll, ist, online, scharf):
    """v2: -> (schreiben?, Text). Rein, testbar."""
    if soll is None:
        return False, 'nein (kein Soll)'
    if not online:
        return False, 'nein (offline)'
    try:
        if float(ist) == soll:
            return False, 'nein (deckt sich)'
    except (TypeError, ValueError):
        pass
    if not scharf:
        return False, 'schatten'
    return True, 'ja'


def live_frei_kwh(a, p_w, jetzt=None):
    """v3: was der Plan bis zur naechsten PV-Nachladung NICHT braucht -> (kWh, Grund). a = frische Verteiler-Attribute.
    v3.8: mit plan_kwh des Verteilers (V59, die Viertel haben je eigene Leistung) diese Menge, sonst Viertel x Leistung wie v3.7."""
    d2 = a.get('delta2') if isinstance(a.get('delta2'), dict) else {}
    try:
        frei = float(d2.get('frei_kwh'))
        if LEISTUNG and d2.get('plan_kwh') is not None:
            bedarf = max(0.0, float(d2.get('plan_kwh')))
        else:
            bedarf = len(d2.get('viertel') or []) * max(0.0, float(p_w)) / 1000.0 * 0.25
    except (TypeError, ValueError):
        return 0.0, 'delta2 ohne frei_kwh/Leistung'
    if d2_jetzt(a, jetzt)[0] == 'supply':   # v3.11 VIERTEL_AUFTRAG_V1: der Auftrag des laufenden Viertels
        return 0.0, 'Plan liefert ohnehin'
    return max(0.0, frei - bedarf), 'frei %.2f - Plan %.2f kWh' % (frei, bedarf)


def byd_fenster(b):
    """FENSTER_LESER_V1 (v3.10): -> {'art', 'leistung_w', 'verteiler', 'herkunft'} aus dem Feld 'fenster' des byd_manager
    (v1.12); fehlt das Feld oder ist es unbrauchbar, wie v3.9 aus dem Text 'wuerde' (herkunft 'text')."""
    f = b.get('fenster')
    if isinstance(f, dict) and f.get('art') in ('normal', 'entlade_max', 'lade_max', 'frei', 'netzladen') and isinstance(f.get('verteiler'), bool):
        try:
            lw = None if f.get('leistung_w') is None else int(f.get('leistung_w'))
            return {'art': f['art'], 'leistung_w': lw, 'verteiler': f['verteiler'], 'herkunft': 'feld'}
        except (TypeError, ValueError):
            pass
    import re as _re
    t = str(b.get('wuerde') or '')
    m = _re.search(r'DISCHARGE_MAX Power=(\d+)', t)
    if 'CHARGE_MIN' in t:
        return {'art': 'netzladen', 'leistung_w': None, 'verteiler': True, 'herkunft': 'text'}
    if m:
        return {'art': 'entlade_max', 'leistung_w': int(m.group(1)), 'verteiler': '(Verteiler)' in t, 'herkunft': 'text'}
    return {'art': 'frei', 'leistung_w': None, 'verteiler': False, 'herkunft': 'text'}


def fenster_rest_min(b):
    """FENSTER_BIS_V1 (v3.15): -> Minuten vom byd-Lauf (b['lauf'], ISO) bis zum Ende seines Fensters (Feld fenster.bis 'HH:MM' am Tag des Laufs),
    None ohne gueltiges Feld: kein Feld (byd aelter), kein Lauf, bis nicht HH:MM oder nicht nach dem Lauf (der byd laesst ein Fenster nie ueber
    Mitternacht stehen, MITTERNACHT_STEHT_V1). None -> die Regel von v3.14 (min(60, revert_min))."""
    import re as _re
    f = b.get('fenster')
    if not (isinstance(f, dict) and isinstance(f.get('bis'), str) and _re.fullmatch(r'([01]\d|2[0-3]):[0-5]\d', f['bis'])):
        return None
    try:
        lauf = dt.datetime.fromisoformat(str(b.get('lauf')))
    except (TypeError, ValueError):
        return None
    ende = lauf.replace(hour=int(f['bis'][:2]), minute=int(f['bis'][3:]), second=0, microsecond=0)
    rest = (ende - lauf).total_seconds() / 60.0
    return rest if rest > 0 else None


def byd_grenze(b, hart_pct):
    """v3.1 LIVE_V2: -> (Grenze_W oder None, Grund). Grenze = so viel darf der BYD gerade hoechstens liefern; None = unlesbar.
    b = {'w', 'soc', 'modus', 'deckel_w', 'sperre_art'}."""
    try:
        w = float(b.get('w')); soc = float(b.get('soc'))
    except (TypeError, ValueError):
        return None, 'BYD unlesbar'
    if str(b.get('modus')) == 'Avoid Discharge':
        return 0.0, 'BYD haelt (Avoid Discharge)'
    fe = byd_fenster(b)   # FENSTER_LESER_V1 (v3.10)
    if NETZLADEN_HALT and fe['art'] == 'netzladen':   # v3.7 NETZLADEN_HALT_V1: vor der harten Grenze (nachts oft leer)
        try:
            _alt_nl = float(b.get('alter_min'))
        except (TypeError, ValueError):
            _alt_nl = None
        if _alt_nl is not None and 0 <= _alt_nl <= 15.0:
            return 0.0, 'BYD laedt aus dem Netz fuer teurere Viertel (Plan)'
    if soc <= float(hart_pct) + 1.0:
        return 0.0, 'BYD an der harten Grenze %.0f %%' % float(hart_pct)
    if str(b.get('sperre_art') or '').startswith('deckel'):
        try:
            return min(BYD_MAX_W, float(b.get('deckel_w'))), 'BYD vom Auto-Deckel begrenzt'
        except (TypeError, ValueError):
            pass
    # v3.2 LIVE_V3: jedes Entlade-Fenster am Gen24 (Auto-Deckel, Entlade-Grenze des Verteilers) steht in 'wuerde' des byd_manager;
    # es gilt nur, solange sein Lauf juenger ist als das Fenster lebt (revert_min, hoechstens 60 min).
    try:
        alt = float(b.get('alter_min')); rv = float(b.get('revert_min') or 20)
    except (TypeError, ValueError):
        alt, rv = None, 20.0
    rest = fenster_rest_min(b) if fe['herkunft'] == 'feld' else None   # FENSTER_BIS_V1 (v3.15): das Ende aus fenster.bis
    gilt = alt is not None and (0 <= alt < rest if rest is not None else 0 <= alt <= min(60.0, rv))
    if fe['art'] == 'entlade_max' and fe['leistung_w'] is not None and gilt:   # FENSTER_LESER_V1
        if fe['verteiler']:   # v3.5 PREIS_HALT_V1 . SCHALTER_FEST_EF_V1 (v3.22): fest
            return min(BYD_MAX_W, float(fe['leistung_w'])), 'BYD haelt fuer teurere Viertel (Verteiler-Fenster %d W)' % fe['leistung_w']
        return min(BYD_MAX_W, float(fe['leistung_w'])), 'BYD-Fenster %d W' % fe['leistung_w']
    return BYD_MAX_W, 'BYD frei'


def live_entscheid(z, netz_w, soc, a, online, p_w, t, byd=None):
    """v3 LIVE_V1: -> (aktiv, Grund, neuer Zustand). Rein, testbar. a = frische Verteiler-Attribute oder None.
    v3.1 LIVE_V2: byd = {'w', 'soc', 'modus', 'deckel_w', 'sperre_art'} -- Bezug zaehlt nur, wenn der BYD an seiner Grenze ist."""
    z = dict(z or {}); aktiv = bool(z.get('aktiv'))
    try:
        hart = float(((a or {}).get('auto_frei') or {}).get('auto_hart_pct', 5.0))
    except (TypeError, ValueError, AttributeError):
        hart = 5.0
    if d2_hart_bool(a):   # EW7_NIEDRIG_V1: True/False ist keine harte Grenze -- 5 % wie bei unlesbar (float(True) waere 1 %, float(False) 0 %)
        hart = 5.0   # EW7_NIEDRIG_V1
    gr, gg = byd_grenze(byd or {}, hart)
    try:
        bw = float((byd or {}).get('w'))
    except (TypeError, ValueError):
        bw = None
    preis_halt = str(gg).startswith('BYD haelt fuer teurere') or str(gg).startswith('BYD laedt aus dem Netz')   # v3.5 PREIS_HALT_V1 . v3.7 NETZLADEN_HALT_V1
    am_limit = gr is not None and bw is not None and bw >= gr - 300.0 and not preis_halt
    luft = gr is not None and bw is not None and bw <= gr - BYD_LUFT_W
    z['n_bezug'] = (int(z.get('n_bezug', 0)) + 1) if (netz_w is not None and netz_w > LIVE_START_W and am_limit) else 0
    z['n_luft'] = (int(z.get('n_luft', 0)) + 1) if luft else 0
    z['n_einsp'] = (int(z.get('n_einsp', 0)) + 1) if (netz_w is not None and netz_w < -LIVE_STOP_W) else 0
    z['letzt'] = t
    def aus(g):
        z.update(aktiv=False, grund=g); return False, g, z
    if not online:
        return aus('Geraet offline')
    if a is None:
        return aus('Plan alt oder kaputt')
    if netz_w is None or soc is None:
        return aus('Netz oder Ladestand unlesbar')
    if d2_unter_tot(a) is not None:   # D2_UNTERGRENZE_TOT_V1: tot ist nie 0 -- ohne lesbare Untergrenze startet Live nicht und ein laufendes gibt ab (Grundzustand speichern)
        return aus(d2_unter_tot(a))   # D2_UNTERGRENZE_TOT_V1
    unter = float((a.get('delta2') or {}).get('untergrenze', 0) or 0) if isinstance(a.get('delta2'), dict) else 0.0
    if aktiv:
        ab = max(0.0, float(z.get('soc_start', soc)) - soc) / 100.0 * D2_KAP_KWH
        lauf = (t - float(z.get('seit', t))) / 60.0
        if ab >= float(z.get('budget', 0)) - 0.02:
            return aus('Freimenge verbraucht (%.2f kWh)' % ab)
        if preis_halt:   # v3.5 PREIS_HALT_V1
            return aus('%s -- die Delta 2 haelt mit, der Plan entscheidet' % gg)
        if soc <= unter + 1.0:
            return aus('Untergrenze %.0f %% erreicht' % unter)
        if z['n_einsp'] >= LIVE_STOP_N and lauf >= LIVE_MIN_LAUF:
            return aus('Einspeisung -- nicht mehr noetig')
        if z['n_luft'] >= LIVE_STOP_N and lauf >= LIVE_MIN_LAUF:
            return aus('Hausakku hat wieder Luft (%s)' % gg)
        g = 'liefert seit %.0f min, %.2f von %.2f kWh' % (lauf, ab, float(z.get('budget', 0)))
        z['grund'] = g
        return True, g, z
    frei, fg = live_frei_kwh(a, p_w, dt.datetime.fromtimestamp(t).astimezone())   # v3.11: das Viertel dieses Laufs
    if z['n_bezug'] < LIVE_START_N:
        return aus(('kein Netzbezug am Akku-Limit (%s; %s)' % (gg, fg)) if (netz_w or 0) > LIVE_START_W else ('kein Netzbezug (%s)' % fg))
    if frei < 0.05:
        return aus('Netzbezug, aber nichts frei (%s)' % fg)
    if soc <= unter + 1.0:
        return aus('Netzbezug, aber an der Untergrenze %.0f %%' % unter)
    z.update(aktiv=True, seit=t, soc_start=soc, budget=round(frei, 3))
    g = 'Netzbezug %.0f W, %s -- liefert bis %.2f kWh (%s)' % (netz_w, 'BYD am Maximum' if gg == 'BYD frei' else gg, frei, fg)
    z['grund'] = g
    return True, g, z


def pw_stufe(w):
    """v3.8 D2_LEISTUNG_V1: W -> 100-W-Stufe, abgerundet, D2_PW_STUFE..D2_PW_MAX; None bei unlesbar oder < 100 W. Rein."""
    try:
        w = float(w)
    except (TypeError, ValueError):
        return None
    if w != w or w < D2_PW_STUFE:
        return None
    return min(D2_PW_MAX, math.floor(w / D2_PW_STUFE + 1e-9) * D2_PW_STUFE)


def leistung_soll(ziel, quelle, a, live_aktiv, jetzt=None):
    """v3.8 D2_LEISTUNG_V1: der 15-min-Lauf -> (Soll W oder None, Grund). None = nicht stellen (Live stellt selbst). Rein."""
    if live_aktiv:
        return None, 'Live stellt die Leistung'
    if quelle == 'normal':   # EW8_D2_NORMAL_V1 EW8_ABBAU_V1: ohne guten Plan die Abgabeleistung des Normalzustands (Katalog; Referenzstandort 800 W)
        return d2_normal_pw()   # EW8_D2_NORMAL_V1
    if ziel != VERT_AUFTRAG['supply']:
        return D2_PW_RUHE, 'speichern -> %d W' % D2_PW_RUHE
    if quelle != 'verteiler' or a is None:
        return D2_PW_RUHE, 'liefern ohne Plan -> %d W' % D2_PW_RUHE
    lw_ = d2_jetzt(a, jetzt)[1]   # v3.11 VIERTEL_AUFTRAG_V1: die Leistung des laufenden Viertels
    st = pw_stufe(lw_)
    if st is None:
        return D2_PW_RUHE, 'Plan ohne Leistung (%r) -> %d W' % (lw_, D2_PW_RUHE)
    return st, 'verteiler=%d W' % st


def live_frisch(z, t):
    """v3: Live-Zustand, den der 15-min-Lauf respektiert -> True nur, wenn aktiv und <= LIVE_FRISCH_S alt."""
    try:
        return bool(z.get('aktiv')) and 0 <= t - float(z.get('letzt', 0)) <= LIVE_FRISCH_S
    except (TypeError, ValueError, AttributeError):
        return False


SCHREIB_URL = True   # SCHREIB_URL_V1 (v3.23, 07.12.2026, Buendel e4412d, RESTPLAN P3 A3): mit der Umgebung SCHREIB_URL gehen NUR die Dienst-Aufrufe (POST /api/services/...) dorthin (in der App: das Schreibtor), gelesen wird weiter ueber HASS_URL; ohne die Umgebung (Rechner) wie v3.22. Rueckweg: sed -i 's/^SCHREIB_URL = True/SCHREIB_URL = False/' ~/ecoflow_ost_manager.py
def api(E, path, payload=None):
    """EF_BASIS_V1: REST ueber basis.ha (Content-Type nur mit Koerper); Fehler wie bisher als urllib-Ausnahme"""
    if SCHREIB_URL and payload is not None and str(path).startswith('/api/services/') and str((E or {}).get('SCHREIB_URL') or '').strip():   # SCHREIB_URL_V1
        E = dict(E, HASS_URL=str(E['SCHREIB_URL']).strip())   # SCHREIB_URL_V1: derselbe Platzhalter-Zugang, nur die Adresse des Schreibtors
    return basis_ha.HA(*zugang.ha_zugang(env=E), timeout=30).json(path, payload)


def waehle(emp_state, status_state, vert, jetzt, vert_ok):
    """v1: -> (Ziel-Modus, warum, quelle). Offline -> FAILSAFE; mit VERTEILER_OK der frische Auftrag, sonst der Normalzustand (EW8_ABBAU_V1: die Empfehlung entscheidet nie)."""
    ziel, warum = ziel_modus(emp_state, status_state)
    if not vert_ok or ziel == FAILSAFE and warum.startswith('geraet offline'):
        if not (ziel == FAILSAFE and warum.startswith('geraet offline')):   # EW8_D2_NORMAL_V1 EW8_ABBAU_V1: Weg 1 -- der Verteiler ist nicht freigegeben (offline bleibt fail-safe, Schutzregel)
            return d2_normal_wahl('Verteiler nicht freigegeben (VERTEILER_OK fehlt)')   # EW8_D2_NORMAL_V1
        return ziel, warum, 'empfehlung'
    zv, gv = ziel_aus_verteiler(vert, jetzt)
    if zv is None:
        return d2_normal_wahl(gv)   # EW8_D2_NORMAL_V1 EW8_ABBAU_V1: Weg 2 -- kein guter Plan (gv nennt den Grund): der Normalzustand, nie die Empfehlung
    return zv, gv, 'verteiler'


def nachlese(E, eid, passt, warte=(2, 3, 5)):
    """v2.1 NACHLESE_V1: liest eid bis zu dreimal (nach 2, 5, 10 s) und haelt beim ersten passenden Wert an. -> (wert, versuch)"""
    wert, n = None, 0
    for n, w in enumerate(warte, 1):
        time.sleep(w)
        wert = {s['entity_id']: s for s in api(E, '/api/states')}.get(eid, {}).get('state')
        if passt(wert):
            break
    return wert, n


def _gleich_zahl(soll):
    def f(v):
        try:
            return float(v) == float(soll)
        except (TypeError, ValueError):
            return False
    return f


def _text_nachlese(passt_, wert, n):
    return ('ok' if n == 1 else 'ok nach Versuch %d' % n) if passt_ else 'ABWEICHUNG: %s' % wert


def schreibbefund(geschrieben, lg_geschrieben, pw_geschrieben=''):
    """v3.4 SCHREIBFEHLER_V1: die beiden Schreib-Texte des 15-min-Laufs (Spalte geschrieben, ladegrenze_geschrieben) -> Befund,
    '' = kein Schreibfehler. Rein, testbar. Befund: FEHLER (Ausnahme beim Schreiben oder in der Nachlese), ABWEICHUNG (die
    Nachlese sah den Wert auch im 3. Versuch nicht), beim Modus 'nein' (Abweichung, aber das Ziel steht nicht unter den Optionen
    des select -- er kann nicht schreiben). Kein Befund: 'ja->.. (ok..)', 'nein (deckt sich)', 'nein (kein Soll)', 'nein (offline)',
    'schatten'."""
    teile = []
    for name, g in (('Modus', geschrieben), ('Ladegrenze', lg_geschrieben), ('Leistung', pw_geschrieben)):   # v3.8
        g = str(g or '')
        if g.startswith('FEHLER') or 'ABWEICHUNG' in g:
            teile.append('%s: %s' % (name, g))
        elif name == 'Modus' and g == 'nein':
            teile.append('Modus: nein (Ziel nicht unter den Optionen des select)')
    return ' . '.join(teile)


def schreibfehler_folge(pfad, betrieb, befund, jetzt):
    """v3.4 SCHREIBFEHLER_V1 (05.10.2026, Review R-03), Semantik wie byd_manager v1.8 (der Waechter liest beide gleich): scharfe
    Laeufe in Folge mit Schreibbefund (schreibbefund()). Ein scharfer Lauf ohne Befund setzt auf 0, ein nicht scharfer Lauf laesst
    den Stand (und schreibt nichts). Zustand atomar in pfad. -> (folge, letzter_fehler, seit). Wirft nie: ist die Datei kaputt,
    zaehlt er ab 0 neu."""
    try:
        z = json.load(open(pfad))
        folge, letzter, seit = int(z.get('folge', 0)), str(z.get('letzter') or '-'), z.get('seit')
    except Exception:
        folge, letzter, seit = 0, '-', None
    if betrieb != 'scharf':
        return folge, letzter, seit
    g = str(befund or '')
    if g:
        folge += 1; letzter = g[:160]; seit = seit or jetzt.isoformat(timespec='seconds')
    else:
        folge, seit = 0, None
    try:
        tmp = pfad + '.tmp'
        with open(tmp, 'w') as f_:
            json.dump({'folge': folge, 'letzter': letzter, 'seit': seit, 'stand': jetzt.isoformat(timespec='seconds')}, f_)
        os.replace(tmp, pfad)
    except Exception:
        pass
    return folge, letzter, seit

TEST_SPERRE = True   # TEST_SPERRE_V1 (22.11.2026, EW10 Teil b, Buendel e1212a): waehrend eines Stellweg-Tests (werkzeug/stellweg_test.py) stellt dieser Manager nichts. Rueckweg: sed -i 's/^TEST_SPERRE = True/TEST_SPERRE = False/' ~/ecoflow_ost_manager.py
TEST_SPERRE_MAX_MIN = 15   # TEST_SPERRE_V1: so weit darf bis hoechstens voraus liegen -- der Waechter meldet einen stillen Manager erst nach lxc_max_min 45 min (Kanal TREIBER_MAX_MIN 45, MQTT expire_after 40 min)
TEST_SPERRE_FASSUNG = 'STELLWEG_TEST_V1'   # TEST_SPERRE_V1: die Fassung der Datei ~/treiber/<stellweg>/test.json
def test_sperre_wort(v):   # TEST_SPERRE_V1
    # TEST_SPERRE_V1: ein Wert aus der Datei nur als kurzes Wort im Grund (Buchstaben, Ziffern, _ -- nie ein fremder Text im Log)
    return ''.join(c_ for c_ in str(v) if c_.isascii() and (c_.isalnum() or c_ == '_'))[:20] or '-'   # TEST_SPERRE_V1
def test_sperre(stellweg, ordner, jetzt=None):   # TEST_SPERRE_V1
    # TEST_SPERRE_V1: -> (gilt, text). Gilt die Datei <ordner>/test.json (lesbar, Fassung, dieser Stellweg, bis mit Zone in der Zukunft UND hoechstens
    # TEST_SPERRE_V1: TEST_SPERRE_MAX_MIN voraus): (True, 'TEST: Stellweg-Test laeuft bis HH:MM -- nichts gestellt'). Keine Datei: (False, None). Sonst
    # TEST_SPERRE_V1: (False, 'Test-Datei ignoriert: <grund>') -- der Lauf geht wie ohne Datei, der Grund steht in seiner Begruendung. Wirft nie.
    pfad = os.path.join(ordner, 'test.json')   # TEST_SPERRE_V1
    try:   # TEST_SPERRE_V1
        if not os.path.lexists(pfad):   # TEST_SPERRE_V1
            return False, None   # TEST_SPERRE_V1
        with open(pfad) as f_:   # TEST_SPERRE_V1
            t_ = json.load(f_)   # TEST_SPERRE_V1
        if not isinstance(t_, dict):   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: kein Objekt'   # TEST_SPERRE_V1
        if t_.get('fassung') != TEST_SPERRE_FASSUNG:   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: fremde Fassung (%s)' % test_sperre_wort(t_.get('fassung'))   # TEST_SPERRE_V1
        if t_.get('stellweg') != stellweg:   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: falscher Stellweg (%s)' % test_sperre_wort(t_.get('stellweg'))   # TEST_SPERRE_V1
        if not isinstance(t_.get('bis'), str):   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: bis fehlt oder ist kein Text'   # TEST_SPERRE_V1
        bis_ = dt.datetime.fromisoformat(t_['bis'])   # TEST_SPERRE_V1
        if bis_.tzinfo is None or bis_.utcoffset() is None:   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: bis ohne Zeitzone'   # TEST_SPERRE_V1
        rest_s = (bis_ - (jetzt or dt.datetime.now(dt.timezone.utc))).total_seconds()   # TEST_SPERRE_V1
        hm_ = bis_.astimezone().strftime('%H:%M')   # TEST_SPERRE_V1
        if rest_s <= 0:   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: abgelaufen (bis %s)' % hm_   # TEST_SPERRE_V1
        if rest_s > TEST_SPERRE_MAX_MIN * 60:   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: bis %s liegt mehr als %d min voraus' % (hm_, TEST_SPERRE_MAX_MIN)   # TEST_SPERRE_V1
        return True, 'TEST: Stellweg-Test laeuft bis %s -- nichts gestellt' % hm_   # TEST_SPERRE_V1
    except Exception as e_:   # TEST_SPERRE_V1
        return False, 'Test-Datei ignoriert: unlesbar (%s)' % type(e_).__name__   # TEST_SPERRE_V1
def test_sperre_selftest():   # TEST_SPERRE_V1
    # TEST_SPERRE_V1: die Lagen der Datei -- nur in einem Wegwerf-Ordner, nie ~/treiber
    import tempfile as _tf, shutil as _sh   # TEST_SPERRE_V1
    ok_ = [True]   # TEST_SPERRE_V1
    def chk_(n, c):   # TEST_SPERRE_V1
        print('  [%s] TEST_SPERRE: %s' % ('ok' if c else 'FEHLER', n)); ok_[0] = ok_[0] and bool(c)   # TEST_SPERRE_V1
    d_ = _tf.mkdtemp(prefix='ts_')   # TEST_SPERRE_V1
    try:   # TEST_SPERRE_V1
        j_ = dt.datetime(2026, 11, 22, 12, 0, tzinfo=dt.timezone.utc)   # TEST_SPERRE_V1
        p_ = os.path.join(d_, 'test.json')   # TEST_SPERRE_V1
        def leg(o, roh=None):   # TEST_SPERRE_V1
            with open(p_, 'w') as f_:   # TEST_SPERRE_V1
                f_.write(roh if roh is not None else json.dumps(o))   # TEST_SPERRE_V1
        def t(min_, sw='d2', **k):   # TEST_SPERRE_V1
            o = {'fassung': TEST_SPERRE_FASSUNG, 'stellweg': sw, 'von': j_.isoformat(), 'bis': (j_ + dt.timedelta(minutes=min_)).isoformat(), 'pid': 1, 'steller': 'eigen'}   # TEST_SPERRE_V1
            o.update(k); return o   # TEST_SPERRE_V1
        chk_('keine Datei -> (False, None)', test_sperre('d2', d_, j_) == (False, None))   # TEST_SPERRE_V1
        leg(t(12)); g_ = test_sperre('d2', d_, j_)   # TEST_SPERRE_V1
        chk_('gueltig 12 min -> TEST-Zeile %r' % (g_,), g_[0] is True and g_[1] == 'TEST: Stellweg-Test laeuft bis %s -- nichts gestellt' % (j_ + dt.timedelta(minutes=12)).astimezone().strftime('%H:%M'))   # TEST_SPERRE_V1
        leg(t(15)); chk_('genau 15 min voraus -> gilt', test_sperre('d2', d_, j_)[0] is True)   # TEST_SPERRE_V1
        leg(t(15.02)); g_ = test_sperre('d2', d_, j_)   # TEST_SPERRE_V1
        chk_('15 min + 1 s voraus -> ignoriert (zu weit) %r' % (g_,), g_[0] is False and 'mehr als 15 min voraus' in g_[1])   # TEST_SPERRE_V1
        leg(t(240)); chk_('4 h voraus -> ignoriert', test_sperre('d2', d_, j_)[0] is False)   # TEST_SPERRE_V1
        leg(t(0)); g_ = test_sperre('d2', d_, j_)   # TEST_SPERRE_V1
        chk_('bis = jetzt -> abgelaufen %r' % (g_,), g_[0] is False and 'abgelaufen' in g_[1])   # TEST_SPERRE_V1
        leg(t(-30)); chk_('vor 30 min -> abgelaufen', test_sperre('d2', d_, j_)[1].startswith('Test-Datei ignoriert: abgelaufen'))   # TEST_SPERRE_V1
        leg(None, '{kaputt'); g_ = test_sperre('d2', d_, j_)   # TEST_SPERRE_V1
        chk_('kaputtes JSON -> unlesbar %r' % (g_,), g_[0] is False and g_[1].startswith('Test-Datei ignoriert: unlesbar'))   # TEST_SPERRE_V1
        leg([1, 2]); chk_('kein Objekt -> ignoriert', test_sperre('d2', d_, j_) == (False, 'Test-Datei ignoriert: kein Objekt'))   # TEST_SPERRE_V1
        leg(t(5, sw='anders rc=2 ;x')); g_ = test_sperre('d2', d_, j_)   # TEST_SPERRE_V1
        chk_('falscher Stellweg -> ignoriert, Wert nur als Wort %r' % (g_,), g_ == (False, 'Test-Datei ignoriert: falscher Stellweg (andersrc2x)'))   # TEST_SPERRE_V1
        leg(t(5, fassung='STELLWEG_TEST_V0')); chk_('fremde Fassung -> ignoriert', 'fremde Fassung' in test_sperre('d2', d_, j_)[1])   # TEST_SPERRE_V1
        leg(t(5, bis='2026-11-22T12:05:00')); chk_('bis ohne Zone -> ignoriert', test_sperre('d2', d_, j_) == (False, 'Test-Datei ignoriert: bis ohne Zeitzone'))   # TEST_SPERRE_V1
        leg(t(5, bis=True)); chk_('bis bool -> ignoriert', 'kein Text' in test_sperre('d2', d_, j_)[1])   # TEST_SPERRE_V1
        leg(t(5, bis='morgen')); chk_('bis kein Zeitpunkt -> unlesbar', test_sperre('d2', d_, j_)[1].startswith('Test-Datei ignoriert: unlesbar'))   # TEST_SPERRE_V1
        os.remove(p_); os.mkdir(p_)   # TEST_SPERRE_V1
        chk_('test.json ist ein Ordner -> unlesbar, wirft nicht', test_sperre('d2', d_, j_)[1].startswith('Test-Datei ignoriert: unlesbar'))   # TEST_SPERRE_V1
        chk_('Ordner fehlt -> (False, None)', test_sperre('d2', os.path.join(d_, 'fehlt'), j_) == (False, None))   # TEST_SPERRE_V1
    finally:   # TEST_SPERRE_V1
        _sh.rmtree(d_, ignore_errors=True)   # TEST_SPERRE_V1
    return ok_[0]   # TEST_SPERRE_V1
TEST_GRUND = {'text': None}   # TEST_SPERRE_V1: der Grund einer Test-Datei, die nicht gilt (main setzt ihn, beide Laeufe haengen ihn an ihren Grund)
OHNE_DING_TEXT = 'AUS: kein Zusatzakku an diesem Standort'   # OHNE_DING_V1 (v3.14)


def ohne_ding():   # OHNE_DING_V1 (v3.14, Block U2a)
    """OHNE_DING_V1: -> die AUS-Zeile, wenn der Standort keinen Zusatzakku hat (Baustein d2 aus oder kein Ding am Platz zusatzakku), sonst None.
    Gefragt wird der Standort (basis.anlage.hat und hat_platz, dieselbe Frage wie im Verteiler), nie HA. Wirft nie: ein unlesbarer Standort ist
    nie 'kein Ding' -- dann der heutige Weg (fail-safe storage an den Rollen)."""
    try:
        if not basis_anlage.hat_platz('zusatzakku'):   # zuerst der Platz: fehlerhafte dinge werfen hier -> nie 'kein Ding'
            return OHNE_DING_TEXT + ' (Platz zusatzakku leer)'
        return None if basis_anlage.hat('d2') else OHNE_DING_TEXT + ' (Baustein d2 aus)'
    except Exception:
        return None


def d2_ordner():   # ABSICHT_D2_V1
    # ABSICHT_D2_V1: ~/treiber/d2 (Marker, Kanal); zeigt DIR in einen Wegwerf-Ordner (der Selbsttest, auch sein main() von Ende zu Ende), dann dorthin -- nie ~/treiber
    if DIR != os.path.join(HOME, 'ecoflow_ost_manager'):   # ABSICHT_D2_V1
        return os.path.join(DIR, 'treiber_d2')   # ABSICHT_D2_V1
    return os.path.join(HOME, 'treiber', 'd2')   # ABSICHT_D2_V1
def d2_absicht_pfad():   # ABSICHT_D2_V1
    # ABSICHT_D2_V1: ~/verteiler/absicht.json; im Selbsttest (DIR umgelenkt) eine Datei dort, die es nicht gibt -- nie die echte Absicht
    if DIR != os.path.join(HOME, 'ecoflow_ost_manager'):   # ABSICHT_D2_V1
        return os.path.join(DIR, 'treiber_d2', 'absicht.json')   # ABSICHT_D2_V1
    return os.path.join(HOME, 'verteiler', 'absicht.json')   # ABSICHT_D2_V1
def d2_quelle(v_s, jetzt, scharf=None, ordner=None, absicht_pfad=None, gereicht=None, live=False):   # ABSICHT_D2_V1
    # ABSICHT_D2_V1: Dreifach-Sperre: (a) Aufruf scharf (--scharf UND ~/ecoflow_ost_manager/SCHARF_OK), (b) Marker ~/treiber/d2/SCHARF_OK, (c) Steller eigen laut
    # ABSICHT_D2_V1: basis.anlage.stellweg('d2'). Alle drei: vert = {'attributes': attrs} aus der Absicht (basis.treiber_d2); ohne gute Absicht {'_d2_absicht': grund}
    # ABSICHT_D2_V1: (der Weg 'Verteiler fehlt' von v3.16, Grund 'Absicht: ...' -- nie still der Sensor). Fehlt eines: der Sensor wie v3.16, die Absicht im Schatten.
    # ABSICHT_D2_V1: Ein Fehler hier wirft nie: mit Marker (und scharf) Rueckfall 'Absicht: Fehler im d2-Weg (...)', ohne der Sensor.
    q = {'scharf': False, 'live': bool(live), 'jetzt': jetzt, 'v_s': v_s, 'v_a': None, 'grund_a': None, 'marker': None, 'steller': None, 'weg': 'sensor', 'fehler': None,   # ABSICHT_D2_V1
         'vert': v_s, 'status': None, 'kanal': None, 'gleich': None}   # ABSICHT_D2_V1
    try:   # ABSICHT_D2_V1
        if scharf is None:   # ABSICHT_D2_V1
            scharf = '--scharf' in sys.argv and os.path.exists(SCHARF_OK)   # ABSICHT_D2_V1
        q['scharf'] = bool(scharf)   # ABSICHT_D2_V1
        q['marker'] = os.path.exists(os.path.join(ordner or d2_ordner(), 'SCHARF_OK'))   # ABSICHT_D2_V1
        from basis import treiber_d2 as _td   # ABSICHT_D2_V1
        q['steller'] = _td.steller(basis_anlage, gereicht)[0]   # ABSICHT_D2_V1
        at_, q['grund_a'] = _td.attribute_aus_absicht(jetzt, absicht_pfad or d2_absicht_pfad())   # ABSICHT_D2_V1
        q['v_a'] = {'attributes': at_} if at_ is not None else {'_d2_absicht': q['grund_a']}   # ABSICHT_D2_V1
        if q['scharf'] and q['marker'] and q['steller'] == 'eigen':   # ABSICHT_D2_V1
            q['weg'] = 'absicht'   # ABSICHT_D2_V1
    except Exception as ex_:   # ABSICHT_D2_V1
        q['fehler'] = ('%s: %s' % (type(ex_).__name__, ex_))[:120]   # ABSICHT_D2_V1
        q['grund_a'] = 'Fehler im d2-Weg (%s)' % q['fehler']   # ABSICHT_D2_V1
        q['v_a'] = {'_d2_absicht': q['grund_a']}   # ABSICHT_D2_V1
        if q['scharf'] and q['marker']:   # ABSICHT_D2_V1
            q['weg'] = 'absicht'   # ABSICHT_D2_V1
    if q['weg'] == 'absicht':   # ABSICHT_D2_V1
        q['vert'] = q['v_a']   # ABSICHT_D2_V1
    return q   # ABSICHT_D2_V1
def d2_entscheidung(vert, emp_state, status_state, jetzt, vert_ok, live_aktiv, j_lg):   # ABSICHT_D2_V1
    # ABSICHT_D2_V1: die Entscheidung des 15-min-Laufs aus einer Quelle, rein, mit denselben Funktionen wie main: Ziel-Modus, warum, quelle, Ladegrenze, Leistung
    z_, w_, q_ = waehle(emp_state, status_state, vert, jetzt, vert_ok)   # ABSICHT_D2_V1
    if live_aktiv and q_ == 'verteiler':   # ABSICHT_D2_V1
        z_, w_ = VERT_AUFTRAG['supply'], 'live'   # ABSICHT_D2_V1
    a_, _g = _verteiler_frisch(vert, jetzt)   # ABSICHT_D2_V1
    pw_ = leistung_soll(z_, q_, a_, live_aktiv, jetzt) if LEISTUNG else (None, '')   # ABSICHT_D2_V1
    return {'ziel': z_, 'warum': w_, 'quelle': q_, 'lg': tuple(ladegrenze_aus_verteiler(vert, j_lg)), 'pw': tuple(pw_)}   # ABSICHT_D2_V1
def d2_gleich(e1, e2):   # ABSICHT_D2_V1
    # ABSICHT_D2_V1: dieselbe Entscheidung: Ziel-Modus und Quelle, warum (nur mit Plan -- im Rueckfall nennt jeder Weg seinen eigenen Grund), Ladegrenze (Soll und, wenn
    # ABSICHT_D2_V1: es eins gibt, Grund), Leistung (Soll und Grund); im Live-Lauf aktiv und Grund
    if not isinstance(e1, dict) or not isinstance(e2, dict):   # ABSICHT_D2_V1
        return False   # ABSICHT_D2_V1
    if 'aktiv' in e1 or 'aktiv' in e2:   # ABSICHT_D2_V1
        return e1.get('aktiv') == e2.get('aktiv') and e1.get('grund') == e2.get('grund')   # ABSICHT_D2_V1
    return (e1['ziel'] == e2['ziel'] and e1['quelle'] == e2['quelle'] and (e1['quelle'] != 'verteiler' or e1['warum'] == e2['warum'])   # ABSICHT_D2_V1
            and e1['lg'][0] == e2['lg'][0] and (e1['lg'][0] is None or e1['lg'][1] == e2['lg'][1]) and e1['pw'] == e2['pw'])   # ABSICHT_D2_V1
def d2_kurz(e):   # ABSICHT_D2_V1
    try:   # ABSICHT_D2_V1
        if not isinstance(e, dict) or not e.get('frisch'):   # ABSICHT_D2_V1
            return '-'   # ABSICHT_D2_V1
        if 'aktiv' in e:   # ABSICHT_D2_V1
            return '%s: %s' % ('aktiv' if e['aktiv'] else 'aus', str(e.get('grund'))[:80])   # ABSICHT_D2_V1
        f_ = lambda v, u: '-' if v is None else '%.0f%s' % (float(v), u)   # ABSICHT_D2_V1
        au_ = 'liefern' if e['ziel'] == VERT_AUFTRAG['supply'] else 'speichern'   # ABSICHT_D2_V1
        if e['warum'] == 'live':   # ABSICHT_D2_V1
            au_ += ' (Live)'   # ABSICHT_D2_V1
        elif e['quelle'] != 'verteiler':   # ABSICHT_D2_V1
            au_ += ' (%s)' % e['quelle']   # ABSICHT_D2_V1
        return '%s, Leistung %s, Ladegrenze %s' % (au_, f_(e['pw'][0], ' W'), f_(e['lg'][0], ' %'))   # ABSICHT_D2_V1
    except Exception:   # ABSICHT_D2_V1
        return '?'   # ABSICHT_D2_V1
def d2_status(q, e_a, e_s):   # ABSICHT_D2_V1
    # ABSICHT_D2_V1 EW8_ABBAU_V1: Status des Laufs: 'OK: Delta 2 aus der Absicht (...; Sensor ..., gleich|ANDERS)', 'RUECKFALL: <grund> -- Normalzustand: speichern, <n> W', 'SCHATTEN: ...'
    q['gleich'] = bool(d2_gleich(e_a, e_s))   # ABSICHT_D2_V1
    gl_ = 'gleich' if q['gleich'] else 'ANDERS'   # ABSICHT_D2_V1
    ka_, ks_ = d2_kurz(e_a), d2_kurz(e_s)   # ABSICHT_D2_V1
    rf_ = _verteiler_frisch(q.get('v_a'), q.get('jetzt'))[1]   # ABSICHT_D2_V1
    if q.get('weg') == 'absicht':   # ABSICHT_D2_V1
        if (e_a or {}).get('frisch'):   # ABSICHT_D2_V1
            q['status'] = 'OK: Delta 2 aus der Absicht (%s; Sensor %s, %s)' % (ka_, ks_, gl_)   # ABSICHT_D2_V1
        else:   # ABSICHT_D2_V1
            q['status'] = 'RUECKFALL: %s -- %s' % (str(rf_)[:200], d2_normal_kurz())   # EW8_D2_NORMAL_V1 EW8_ABBAU_V1: ohne gute Absicht rechnet niemand mehr selbst -- es gilt der Normalzustand
    else:   # ABSICHT_D2_V1
        wa_ = 'Aufruf nicht scharf' if not q.get('scharf') else ('Marker fehlt' if not q.get('marker') else 'Steller %s' % q.get('steller'))   # ABSICHT_D2_V1
        q['status'] = 'SCHATTEN: Absicht %s, Sensor %s, %s (%s)' % (ka_, ks_, gl_, wa_)   # ABSICHT_D2_V1
        if not (e_a or {}).get('frisch'):   # ABSICHT_D2_V1
            q['status'] += ' -- %s' % str(rf_)[:120]   # ABSICHT_D2_V1
    return q['status']   # ABSICHT_D2_V1
def d2_abschluss15(q, real, emp_state, status_state, jetzt, vert_ok, live_aktiv, j_lg, ordner=None):   # ABSICHT_D2_V1
    # ABSICHT_D2_V1: 15-min-Lauf: der andere Weg im Schatten (dieselben uebrigen Eingaenge), Status, und je Lauf mit Aufruf scharf der Fehlerkanal ~/treiber/d2/kanal.json
    # ABSICHT_D2_V1: (basis.treiber_d2.kanal_schreiben: atomar, echter Zeitstempel). Ohne scharf kein Kanal. Wirft nie.
    try:   # ABSICHT_D2_V1
        e_r = dict(real, frisch=_verteiler_frisch(q['vert'], jetzt)[0] is not None)   # ABSICHT_D2_V1
        anderer_ = q['v_s'] if q['weg'] == 'absicht' else q['v_a']   # ABSICHT_D2_V1
        e_o = d2_entscheidung(anderer_, emp_state, status_state, jetzt, vert_ok, live_aktiv, j_lg)   # ABSICHT_D2_V1
        e_o['frisch'] = _verteiler_frisch(anderer_, jetzt)[0] is not None   # ABSICHT_D2_V1
        e_a, e_s = (e_r, e_o) if q['weg'] == 'absicht' else (e_o, e_r)   # ABSICHT_D2_V1
        q['e_a'], q['e_s'] = e_a, e_s   # ABSICHT_D2_V1
        d2_status(q, e_a, e_s)   # ABSICHT_D2_V1
        if q.get('scharf'):   # ABSICHT_D2_V1
            from basis import treiber_d2 as _td   # ABSICHT_D2_V1
            q['kanal'] = _td.kanal_schreiben({'status': q['status'], 'betrieb': 'scharf' if q.get('weg') == 'absicht' else 'schatten', 'weg': q.get('weg'),   # ABSICHT_D2_V1
                                              'gleich': q['gleich'], 'marker': q.get('marker'), 'steller': q.get('steller'), 'fehler': q.get('fehler'),   # ABSICHT_D2_V1
                                              'grund_a': q.get('grund_a'), 'grund_s': _verteiler_frisch(q.get('v_s'), jetzt)[1]}, ordner or d2_ordner()) or 'ok'   # ABSICHT_D2_V1
    except Exception as ex_:   # ABSICHT_D2_V1
        try:   # ABSICHT_D2_V1
            q['kanal'] = ('FEHLER %s: %s' % (type(ex_).__name__, ex_))[:120]   # ABSICHT_D2_V1
            if q.get('scharf'):   # ABSICHT_D2_V1
                d_ = ordner or d2_ordner()   # ABSICHT_D2_V1
                os.makedirs(d_, exist_ok=True)   # ABSICHT_D2_V1
                with open(os.path.join(d_, '.kanal.json.neu'), 'w') as f_:   # ABSICHT_D2_V1
                    json.dump({'fassung': 'TREIBER_D2_V1', 'stellweg': 'd2', 'stand': dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec='seconds'),   # ABSICHT_D2_V1
                               'status': 'FEHLER: Kanal nur Minimalform (%s); Lauf: %s' % (q['kanal'][:80], str(q.get('status'))[:160]),   # ABSICHT_D2_V1
                               'sensor': {'state': 'FEHLER: Kanal nur Minimalform'}}, f_)   # ABSICHT_D2_V1
                os.replace(os.path.join(d_, '.kanal.json.neu'), os.path.join(d_, 'kanal.json'))   # ABSICHT_D2_V1
        except Exception:   # ABSICHT_D2_V1
            pass   # ABSICHT_D2_V1
def d2_live_entscheid(q, z, netz_w, soc, a, online, p_w, t, byd=None):   # ABSICHT_D2_V1
    # ABSICHT_D2_V1: Minuten-Lauf: live_entscheid aus der Quelle des Laufs (a kommt schon aus ihr) -- wie v3.16; dazu der andere Weg im Schatten (live_entscheid ist rein,
    # ABSICHT_D2_V1: z wird kopiert) und der Status fuer den Mitschnitt. Kein Kanal. Der Schatten wirft nie.
    r_ = live_entscheid(z, netz_w, soc, a, online, p_w, t, byd)   # ABSICHT_D2_V1
    try:   # ABSICHT_D2_V1
        anderer_ = q['v_s'] if q['weg'] == 'absicht' else q['v_a']   # ABSICHT_D2_V1
        a2_, _g = _verteiler_frisch(anderer_, q['jetzt'])   # ABSICHT_D2_V1
        r2_ = live_entscheid(z, netz_w, soc, a2_, online, p_w, t, byd)   # ABSICHT_D2_V1
        e_r = {'aktiv': r_[0], 'grund': r_[1], 'frisch': a is not None}   # ABSICHT_D2_V1
        e_o = {'aktiv': r2_[0], 'grund': r2_[1], 'frisch': a2_ is not None}   # ABSICHT_D2_V1
        e_a, e_s = (e_r, e_o) if q['weg'] == 'absicht' else (e_o, e_r)   # ABSICHT_D2_V1
        q['e_a'], q['e_s'] = e_a, e_s   # ABSICHT_D2_V1
        d2_status(q, e_a, e_s)   # ABSICHT_D2_V1
    except Exception as ex_:   # ABSICHT_D2_V1
        try:   # ABSICHT_D2_V1
            q['kanal'] = ('FEHLER %s: %s' % (type(ex_).__name__, ex_))[:120]   # ABSICHT_D2_V1
        except Exception:   # ABSICHT_D2_V1
            pass   # ABSICHT_D2_V1
    return r_   # ABSICHT_D2_V1
def d2_mm(q):   # ABSICHT_D2_V1
    # ABSICHT_D2_V1: ausgang.d2 im Mitschnitt (15 min und --live): {status, weg (absicht|sensor), marker, kanal, gleich}
    try:   # ABSICHT_D2_V1
        return dict((k_, q.get(k_)) for k_ in ('status', 'weg', 'marker', 'kanal', 'gleich'))   # ABSICHT_D2_V1
    except Exception:   # ABSICHT_D2_V1
        return None   # ABSICHT_D2_V1
def d2_grund_text(g):   # EW7_NIEDRIG_V1
    # EW7_NIEDRIG_V1: der Plan-Text fuer die Delta 2 aus dem Attribut grund der Quelle (Sensor oder Absicht) -> Text fuer '[Verteiler] ...' (hoechstens 160 Zeichen).
    # EW7_NIEDRIG_V1: Kein Text (grund kein Objekt, delta2 fehlt oder ist None) -> '' -- bis v3.17 gab None den Text 'None' (die Absicht traegt den Grund None in Zeile 0,
    # EW7_NIEDRIG_V1: wenn sensor.verteiler keinen hat; der Sensor-Weg schrieb dann ''). Jeder andere Wert wie v3.17: str(wert)[:160]. Rein, wirft nie.
    x_ = g.get('delta2') if isinstance(g, dict) else None   # EW7_NIEDRIG_V1
    return '' if x_ is None else str(x_)[:160]   # EW7_NIEDRIG_V1
def d2_bool(v):   # EW7_NIEDRIG_V1
    # EW7_NIEDRIG_V1: True, wenn v ein bool ist und der Schalter steht -- der Aufrufer behandelt den Wert dann wie unlesbar (nie als 1/0)
    return isinstance(v, bool)   # EW7_NIEDRIG_V1 . SCHALTER_FEST_EF_V1 (v3.22): fest
def d2_hart_bool(a):   # EW7_NIEDRIG_V1
    # EW7_NIEDRIG_V1: traegt auto_frei.auto_hart_pct der frischen Attribute a ein bool? Wirft nie (a None, auto_frei kein Objekt -> False: dann gilt die Rechnung von v3.17).
    try:   # EW7_NIEDRIG_V1
        return d2_bool(((a or {}).get('auto_frei') or {}).get('auto_hart_pct'))   # EW7_NIEDRIG_V1
    except AttributeError:   # EW7_NIEDRIG_V1
        return False   # EW7_NIEDRIG_V1
def d2_unter_tot(a):   # D2_UNTERGRENZE_TOT_V1
    # D2_UNTERGRENZE_TOT_V1: -> None, wenn delta2.untergrenze der frischen Attribute a (Sensor: delta2.untergrenze, Absicht: Stellweg-Zusatz untergrenze_pct) eine
    # D2_UNTERGRENZE_TOT_V1: Zahl 0..100 ist (bool nie) oder der Schalter aus ist; sonst der Grund fuer Live aus. Bis v3.17 galt fehlend/None als 0 (Live durfte bis
    # D2_UNTERGRENZE_TOT_V1: leer liefern), ein Text warf. Rein, wirft nie.
    if not D2_UNTERGRENZE_TOT:   # D2_UNTERGRENZE_TOT_V1
        return None   # D2_UNTERGRENZE_TOT_V1
    try:   # D2_UNTERGRENZE_TOT_V1
        d_ = a.get('delta2')   # D2_UNTERGRENZE_TOT_V1
        if not isinstance(d_, dict) or 'untergrenze' not in d_:   # D2_UNTERGRENZE_TOT_V1
            return 'Untergrenze fehlt im Plan -- Live aus'   # D2_UNTERGRENZE_TOT_V1
        u_ = d_['untergrenze']   # D2_UNTERGRENZE_TOT_V1
        if isinstance(u_, bool) or not isinstance(u_, (int, float)) or not 0.0 <= u_ <= 100.0:   # D2_UNTERGRENZE_TOT_V1: nan faellt am Vergleich
            return 'Untergrenze unlesbar (%s) -- Live aus' % repr(u_)[:30]   # D2_UNTERGRENZE_TOT_V1
        return None   # D2_UNTERGRENZE_TOT_V1
    except Exception as ex_:   # D2_UNTERGRENZE_TOT_V1
        return 'Untergrenze unlesbar (%s) -- Live aus' % type(ex_).__name__   # D2_UNTERGRENZE_TOT_V1
def d2_normal(gereicht=None):   # EW8_D2_NORMAL_V1
    # EW8_D2_NORMAL_V1: der Normalzustand der Delta 2 ohne guten Plan -> (Ziel-Modus, Abgabeleistung W, Hinweis oder None). Quelle ist der Katalog ueber
    # basis.anlage.stellweg('d2')['normal'] {wort, zusatz {entladeleistung_w}} (gereicht: nur der Selbsttest). Betreiber 21.11.: ohne guten Plan IMMER speichern --   # EW8_D2_NORMAL_V1
    # darum stellt nur das Wort 'halten' (= speichern) den Katalog-Wert; jedes andere Wort, ein nicht lesbarer Katalog oder Standort und eine Leistung, die keine   # EW8_D2_NORMAL_V1
    # 100-W-Stufe in 100..800 ist (bool nie), geben den harmlosen Grundzustand speichern mit D2_PW_RUHE (800 W) und den Grund als Hinweis. Nie liefern. Wirft nie.   # EW8_D2_NORMAL_V1
    try:   # EW8_D2_NORMAL_V1
        n_ = (gereicht if gereicht is not None else basis_anlage.stellweg('d2'))['normal']   # EW8_D2_NORMAL_V1
        if n_['wort'] != 'halten':   # EW8_D2_NORMAL_V1
            return FAILSAFE, D2_PW_RUHE, 'Katalog-Normalzustand %s ist nicht speichern -- Grundzustand speichern %d W' % (repr(n_['wort'])[:24], D2_PW_RUHE)   # EW8_D2_NORMAL_V1
        p_ = (n_.get('zusatz') or {}).get('entladeleistung_w')   # EW8_D2_NORMAL_V1
        if isinstance(p_, bool) or not isinstance(p_, (int, float)) or pw_stufe(p_) != p_:   # EW8_D2_NORMAL_V1
            return FAILSAFE, D2_PW_RUHE, 'Katalog-Normalzustand ohne gueltige Abgabeleistung (%s) -- %d W' % (repr(p_)[:24], D2_PW_RUHE)   # EW8_D2_NORMAL_V1
        return FAILSAFE, float(p_), None   # EW8_D2_NORMAL_V1
    except Exception as ex_:   # EW8_D2_NORMAL_V1
        return FAILSAFE, D2_PW_RUHE, 'Katalog-Normalzustand nicht lesbar (%s) -- Grundzustand speichern %d W' % (('%s: %s' % (type(ex_).__name__, ex_))[:80], D2_PW_RUHE)   # EW8_D2_NORMAL_V1
def d2_normal_wahl(grund):   # EW8_D2_NORMAL_V1
    # EW8_D2_NORMAL_V1: -> (Ziel-Modus, warum, 'normal') fuer waehle(): 'Normalzustand: speichern[ [Hinweis]] (kein guter Plan: <grund>)'
    z_, _p, h_ = d2_normal()   # EW8_D2_NORMAL_V1
    return z_, 'Normalzustand: speichern%s (kein guter Plan: %s)' % ((' [%s]' % h_) if h_ else '', grund), 'normal'   # EW8_D2_NORMAL_V1
def d2_normal_pw():   # EW8_D2_NORMAL_V1
    # EW8_D2_NORMAL_V1: -> (Soll W, Grund) fuer leistung_soll(): die Abgabeleistung des Normalzustands
    _z, p_, h_ = d2_normal()   # EW8_D2_NORMAL_V1
    return p_, 'Normalzustand -> %d W%s' % (p_, (' [%s]' % h_) if h_ else '')   # EW8_D2_NORMAL_V1
def d2_normal_kurz():   # EW8_D2_NORMAL_V1
    # EW8_D2_NORMAL_V1: -> 'Normalzustand: speichern, 800 W[ [Hinweis]]' fuer den Fehlerkanal
    _z, p_, h_ = d2_normal()   # EW8_D2_NORMAL_V1
    return 'Normalzustand: speichern, %d W%s' % (p_, (' [%s]' % h_) if h_ else '')   # EW8_D2_NORMAL_V1
def d2_normal_log(warum, vert_ok):   # EW8_D2_NORMAL_V1
    # EW8_D2_NORMAL_V1: warum von d2_normal_wahl -> Spalte grund in log.csv. Mit VERTEILER_OK '[Rueckfall: <grund, 60 Zeichen>] Normalzustand: speichern[ [Hinweis]]'
    # (das Praefix zaehlt werkzeug/eingang.py klasse_eco weiter als Lauf ohne guten Plan), ohne VERTEILER_OK der ganze Text ohne Praefix (wie bisher die Empfehlung).   # EW8_D2_NORMAL_V1
    w_ = str(warum)   # EW8_D2_NORMAL_V1
    if not vert_ok or ' (kein guter Plan: ' not in w_:   # EW8_D2_NORMAL_V1
        return w_[:220]   # EW8_D2_NORMAL_V1
    k_, g_ = w_.split(' (kein guter Plan: ', 1)   # EW8_D2_NORMAL_V1
    return '[Rueckfall: %s] %s' % ((g_[:-1] if g_.endswith(')') else g_)[:60], k_)   # EW8_D2_NORMAL_V1
def ew8_selftest():   # EW8_D2_NORMAL_V1
    # EW8_D2_NORMAL_V1: ohne guten Plan der Normalzustand des Katalogs, nie die Empfehlung -- reine Funktionen, der Katalog wird gereicht (basis_anlage.stellweg umgelenkt und zurueck)
    print('== SELFTEST EW8 Delta 2 Normalzustand (EW8_D2_NORMAL_V1) ==')
    ok_ = [True]   # EW8_D2_NORMAL_V1
    def chk(n, c):   # EW8_D2_NORMAL_V1
        print('  [%s] EW8: %s' % ('ok' if c else 'FEHLER', n)); ok_[0] = ok_[0] and bool(c)   # EW8_D2_NORMAL_V1
    _f0 = basis_anlage.stellweg   # EW8_D2_NORMAL_V1
    _sw = lambda wort='halten', **zus: {'name': 'd2', 'platz': 'zusatzakku', 'steller': 'eigen', 'normal': {'wort': wort, 'zusatz': dict(zus), 'text': 'x'}, 'schutz': []}   # EW8_D2_NORMAL_V1
    _kat = [_sw(entladeleistung_w=800)]   # EW8_D2_NORMAL_V1
    def _stell(name):   # EW8_D2_NORMAL_V1
        if isinstance(_kat[0], Exception):   # EW8_D2_NORMAL_V1
            raise _kat[0]   # EW8_D2_NORMAL_V1
        return _kat[0]   # EW8_D2_NORMAL_V1
    STO_, SUP_ = VERT_AUFTRAG['storage'], VERT_AUFTRAG['supply']   # EW8_D2_NORMAL_V1
    try:   # EW8_D2_NORMAL_V1
        basis_anlage.stellweg = _stell   # EW8_D2_NORMAL_V1
        chk('Katalog halten/800 -> speichern, 800 W, kein Hinweis', d2_normal() == (STO_, 800.0, None) and FAILSAFE == STO_)   # EW8_D2_NORMAL_V1
        chk('Katalog halten/600 -> speichern, 600 W (die Leistung kommt aus dem Katalog)', d2_normal(_sw(entladeleistung_w=600)) == (STO_, 600.0, None)   # EW8_D2_NORMAL_V1
            and d2_normal(_sw(entladeleistung_w=100.0)) == (STO_, 100.0, None))   # EW8_D2_NORMAL_V1
        _un = [d2_normal(x_) for x_ in (_sw(), _sw(entladeleistung_w=True), _sw(entladeleistung_w='800'), _sw(entladeleistung_w=850), _sw(entladeleistung_w=0),   # EW8_D2_NORMAL_V1
                                        _sw(entladeleistung_w=float('nan')), _sw(entladeleistung_w=-100), _sw(entladeleistung_w=250), _sw(entladeleistung_w=None))]   # EW8_D2_NORMAL_V1
        chk('Leistung fehlt, bool, Text, 850, 0, nan, negativ, 250, None -> speichern 800 W mit Grund (%s)' % str(_un[1][2])[:50],   # EW8_D2_NORMAL_V1
            all(x_[:2] == (STO_, 800.0) and str(x_[2]).startswith('Katalog-Normalzustand ohne gueltige Abgabeleistung (') for x_ in _un))   # EW8_D2_NORMAL_V1
        _fr = d2_normal(_sw('frei', entladeleistung_w=600))   # EW8_D2_NORMAL_V1
        chk('Katalog-Wort frei (liefern) -> trotzdem speichern 800 W mit Grund, nie liefern (%s)' % str(_fr[2])[:44],   # EW8_D2_NORMAL_V1
            _fr[:2] == (STO_, 800.0) and str(_fr[2]).startswith("Katalog-Normalzustand 'frei' ist nicht speichern") and d2_normal(_sw('unveraendert'))[:2] == (STO_, 800.0))   # EW8_D2_NORMAL_V1
        _ka = [d2_normal(x_) for x_ in ({}, {'normal': None}, {'normal': {}}, {'normal': {'wort': 'halten', 'zusatz': 5}}, 'text', [1])]   # EW8_D2_NORMAL_V1
        chk('Stellweg ohne normal, normal None/leer, zusatz keine Tabelle, kein Objekt -> speichern 800 W mit Grund, wirft nie',   # EW8_D2_NORMAL_V1
            all(x_[:2] == (STO_, 800.0) and isinstance(x_[2], str) and x_[2].startswith('Katalog-Normalzustand ') for x_ in _ka))   # EW8_D2_NORMAL_V1
        _kat[0] = KeyError('anlage: unbekannter Stellweg')   # EW8_D2_NORMAL_V1
        chk('Katalog wirft (KeyError) -> speichern 800 W, Grund nennt den Fehler (%s)' % str(d2_normal()[2])[:60],   # EW8_D2_NORMAL_V1
            d2_normal()[:2] == (STO_, 800.0) and str(d2_normal()[2]).startswith('Katalog-Normalzustand nicht lesbar (KeyError'))   # EW8_D2_NORMAL_V1
        _wk = waehle('entladen', 'online', None, None, True)   # EW8_D2_NORMAL_V1
        chk('Katalog wirft: waehle -> speichern, warum und Kanal-Text nennen den Hinweis (%s)' % _wk[1][:40], _wk[0] == STO_ and _wk[2] == 'normal'   # EW8_D2_NORMAL_V1
            and _wk[1].startswith('Normalzustand: speichern [Katalog-Normalzustand nicht lesbar (KeyError') and _wk[1].endswith(' (kein guter Plan: Verteiler fehlt)')   # EW8_D2_NORMAL_V1
            and d2_normal_kurz().startswith('Normalzustand: speichern, 800 W [Katalog-Normalzustand nicht lesbar') and d2_normal_pw()[0] == 800.0   # EW8_D2_NORMAL_V1
            and d2_normal_log(_wk[1], True).startswith('[Rueckfall: Verteiler fehlt] Normalzustand: speichern [Katalog'))   # EW8_D2_NORMAL_V1
        _kat[0] = _sw(entladeleistung_w=800)   # EW8_D2_NORMAL_V1
        j = dt.datetime(2026, 11, 21, 21, 7).astimezone()   # EW8_D2_NORMAL_V1
        def v(auf='supply', alter=5, status='OK', d2s='OK', stand=None, **d2):   # EW8_D2_NORMAL_V1
            return {'attributes': {'stand': stand or (j - dt.timedelta(minutes=alter)).isoformat(), 'status': status, 'delta2_status': d2s,   # EW8_D2_NORMAL_V1
                                   'delta2': dict({'auftrag': auf, 'leistung_w': 600.0, 'ladegrenze': 100, 'untergrenze': 30.0, 'frei_kwh': 0.6, 'plan_kwh': 0.1}, **d2)}}   # EW8_D2_NORMAL_V1
        WEGE = (('VERTEILER_OK fehlt', v(), False, 'Verteiler nicht freigegeben (VERTEILER_OK fehlt)'), ('Verteiler fehlt', None, True, 'Verteiler fehlt'),   # EW8_D2_NORMAL_V1
                ('Verteiler leer', {}, True, 'Verteiler fehlt'), ('Verteiler 40 min alt', v(alter=40), True, 'Verteiler 40 min alt'),   # EW8_D2_NORMAL_V1
                ('Verteiler aus der Zukunft', v(alter=-10), True, 'Verteiler -10 min alt'), ('stand unlesbar', v(stand='gestern'), True, "Verteiler ohne lesbaren stand ('gestern')"),   # EW8_D2_NORMAL_V1
                ('Status FEHLER', v(status='FEHLER: x'), True, 'Verteiler-Status FEHLER: x'), ('delta2_status AUSFALL', v(d2s='AUSFALL: y'), True, 'delta2_status AUSFALL: y'),   # EW8_D2_NORMAL_V1
                ('Auftrag unklar', v('quatsch'), True, "Verteiler-Auftrag unklar ('quatsch')"),   # EW8_D2_NORMAL_V1
                ('Absicht abgelehnt', {'_d2_absicht': 'Absicht alt (40 min, Grenze 30)'}, True, 'Absicht: Absicht alt (40 min, Grenze 30)'),   # EW8_D2_NORMAL_V1
                ('Fehler im d2-Weg', {'_d2_absicht': 'Fehler im d2-Weg (RuntimeError: x)'}, True, 'Absicht: Fehler im d2-Weg (RuntimeError: x)'))   # EW8_D2_NORMAL_V1
        EMPF = ('entladen', 'laden', 'halten', 'quatsch', None, '')   # EW8_D2_NORMAL_V1
        for n_, v_, vo_, g_ in WEGE:   # EW8_D2_NORMAL_V1
            r_ = [waehle(e_, 'online', v_, j, vo_) for e_ in EMPF]   # EW8_D2_NORMAL_V1
            chk('ohne guten Plan (%s): speichern, quelle normal, der Grund steht da -- gleich bei jeder Empfehlung (auch entladen)' % n_,   # EW8_D2_NORMAL_V1
                all(x_ == (STO_, 'Normalzustand: speichern (kein guter Plan: %s)' % g_, 'normal') for x_ in r_))   # EW8_D2_NORMAL_V1
        chk('Regel fest (kein Schalter mehr): in keinem dieser Wege entscheidet die Empfehlung -- quelle normal, speichern, auch bei entladen',   # EW8_ABBAU_V1
            'D2_NORMAL' not in globals() and all(waehle(e_, 'online', v_, j, vo_)[::2] == (STO_, 'normal') for _n, v_, vo_, _g in WEGE for e_ in EMPF))   # EW8_ABBAU_V1
        _off0 = [(FAILSAFE, 'geraet offline -> fail-safe', 'empfehlung')] * (len(EMPF) * 12)   # EW8_ABBAU_V1: offline wie v3.18 (vorher mit Schalter aus gemessen)
        _gut0 = [waehle(e_, 'online', v_, j, True) for e_ in EMPF for v_ in (v(), v('storage'), v(naechstes={'t': j.replace(minute=0, second=0, microsecond=0).isoformat(), 'auftrag': 'storage'}))]   # EW8_ABBAU_V1
        _lg0 = [ladegrenze_aus_verteiler(v_, j) for _n, v_, _vo, _g in WEGE]   # EW8_ABBAU_V1: die Ladegrenze kennt den Schalter nicht
        chk('offline bleibt die Schutzregel: fail-safe speichern, Text und quelle wie v3.18 (auch ohne VERTEILER_OK, auch ohne Plan)',   # EW8_D2_NORMAL_V1
            [waehle(e_, s_, v_, j, vo_) for e_ in EMPF for s_ in ('offline', None, 'unavailable') for v_ in (v(), None) for vo_ in (True, False)] == _off0   # EW8_D2_NORMAL_V1
            and all(x_ == (FAILSAFE, 'geraet offline -> fail-safe', 'empfehlung') for x_ in _off0))   # EW8_D2_NORMAL_V1
        chk('mit gutem Plan alles wie v3.18 (liefern, speichern, naechstes), bei jeder Empfehlung',   # EW8_D2_NORMAL_V1
            [waehle(e_, 'online', v_, j, True) for e_ in EMPF for v_ in (v(), v('storage'), v(naechstes={'t': j.replace(minute=0, second=0, microsecond=0).isoformat(), 'auftrag': 'storage'}))] == _gut0   # EW8_D2_NORMAL_V1
            and _gut0[0] == (SUP_, 'verteiler=supply', 'verteiler') and _gut0[1] == (STO_, 'verteiler=storage', 'verteiler') and _gut0[2][0] == STO_)   # EW8_D2_NORMAL_V1
        chk('Leistung ohne guten Plan: die des Katalogs (800 W), Grund Normalzustand; Live stellt weiter selbst',   # EW8_D2_NORMAL_V1
            leistung_soll(STO_, 'normal', None, False, j) == (800.0, 'Normalzustand -> 800 W') and leistung_soll(STO_, 'normal', None, True, j) == (None, 'Live stellt die Leistung'))   # EW8_D2_NORMAL_V1
        _kat[0] = _sw(entladeleistung_w=600)   # EW8_D2_NORMAL_V1
        chk('Leistung ohne guten Plan mit Katalog 600 W -> 600 W; mit Katalog-Fehler 800 W mit Grund',   # EW8_D2_NORMAL_V1
            leistung_soll(STO_, 'normal', None, False, j) == (600.0, 'Normalzustand -> 600 W') and d2_normal_kurz() == 'Normalzustand: speichern, 600 W'   # EW8_D2_NORMAL_V1
            and leistung_soll(STO_, 'normal', None, False, j) != leistung_soll(STO_, 'empfehlung', None, False, j))   # EW8_D2_NORMAL_V1
        _kat[0] = _sw(entladeleistung_w=True)   # EW8_D2_NORMAL_V1
        chk('Leistung im Katalog bool -> 800 W, der Grund steht am Soll', leistung_soll(STO_, 'normal', None, False, j)[0] == 800.0   # EW8_D2_NORMAL_V1
            and leistung_soll(STO_, 'normal', None, False, j)[1].startswith('Normalzustand -> 800 W [Katalog-Normalzustand ohne gueltige Abgabeleistung (True)'))   # EW8_D2_NORMAL_V1
        _kat[0] = _sw(entladeleistung_w=800)   # EW8_D2_NORMAL_V1
        chk('Leistung mit Plan und im Offline-Weg wie v3.18', leistung_soll(SUP_, 'verteiler', v()['attributes'], False, j) == (600.0, 'verteiler=600 W')   # EW8_D2_NORMAL_V1
            and leistung_soll(STO_, 'empfehlung', None, False, j) == (800.0, 'speichern -> 800 W') and leistung_soll(STO_, 'verteiler', v('storage')['attributes'], False, j) == (800.0, 'speichern -> 800 W'))   # EW8_D2_NORMAL_V1
        chk('Ladegrenze ohne guten Plan: kein Soll, nichts stellen (wie v3.18, jeder Weg)', [ladegrenze_aus_verteiler(v_, j) for _n, v_, _vo, _g in WEGE] == _lg0   # EW8_D2_NORMAL_V1
            and all(x_[0] is None for (n_, _v, _vo, _g), x_ in zip(WEGE, _lg0) if n_ not in ('VERTEILER_OK fehlt', 'Auftrag unklar')) and lg_entscheid(None, '100', True, True) == (False, 'nein (kein Soll)'))   # EW8_D2_NORMAL_V1
        chk('Plan frisch, nur der Auftrag unklar bzw. VERTEILER_OK fehlt: Modus Normalzustand, die Ladegrenze kommt weiter aus dem Plan (wie v3.18)',   # EW8_D2_NORMAL_V1
            dict(zip([w_[0] for w_ in WEGE], _lg0))['Auftrag unklar'] == (100.0, 'verteiler=100') and dict(zip([w_[0] for w_ in WEGE], _lg0))['VERTEILER_OK fehlt'] == (100.0, 'verteiler=100'))   # EW8_D2_NORMAL_V1
        _lz = {'aktiv': True, 'n_bezug': 3, 'n_luft': 0, 'n_einsp': 0, 'seit': 1000.0, 'soc_start': 85.0, 'budget': 0.5}   # EW8_D2_NORMAL_V1
        _byd = {'w': 8600.0, 'soc': 60.0, 'modus': 'Discharge Allowed'}   # EW8_D2_NORMAL_V1
        chk('Live ohne guten Plan: startet nicht und gibt ab (Plan alt oder kaputt), auch bei Netzbezug am Akku-Limit',   # EW8_D2_NORMAL_V1
            live_entscheid({'aktiv': False, 'n_bezug': 5}, 900.0, 80.0, None, True, 800.0, 2000.0, _byd)[:2] == (False, 'Plan alt oder kaputt')   # EW8_D2_NORMAL_V1
            and live_entscheid(_lz, 900.0, 80.0, None, True, 800.0, 2000.0, _byd)[:2] == (False, 'Plan alt oder kaputt')   # EW8_D2_NORMAL_V1
            and all(_verteiler_frisch(v_, j)[0] is None for n_, v_, _vo, _g in WEGE if n_ not in ('VERTEILER_OK fehlt', 'Auftrag unklar')))   # EW8_D2_NORMAL_V1
        chk('Log-Grund: mit VERTEILER_OK Praefix [Rueckfall: <grund, 60 Zeichen>] + Normalzustand, ohne der ganze Text; fremder Text bleibt',   # EW8_D2_NORMAL_V1
            d2_normal_log('Normalzustand: speichern (kein guter Plan: Absicht: Absicht alt (40 min, Grenze 30))', True) == '[Rueckfall: Absicht: Absicht alt (40 min, Grenze 30)] Normalzustand: speichern'   # EW8_D2_NORMAL_V1
            and d2_normal_log('Normalzustand: speichern (kein guter Plan: %s)' % ('x' * 90), True) == '[Rueckfall: %s] Normalzustand: speichern' % ('x' * 60)   # EW8_D2_NORMAL_V1
            and d2_normal_log('Normalzustand: speichern (kein guter Plan: Verteiler nicht freigegeben (VERTEILER_OK fehlt))', False) == 'Normalzustand: speichern (kein guter Plan: Verteiler nicht freigegeben (VERTEILER_OK fehlt))'   # EW8_D2_NORMAL_V1
            and d2_normal_log('etwas anderes', True) == 'etwas anderes' and d2_normal_log(None, True) == 'None')   # EW8_D2_NORMAL_V1
        _qa = {'weg': 'absicht', 'scharf': True, 'marker': True, 'steller': 'eigen', 'jetzt': j, 'v_a': {'_d2_absicht': 'Absicht alt (40 min, Grenze 30)'}, 'v_s': v()}   # EW8_D2_NORMAL_V1
        _ea = dict(d2_entscheidung(_qa['v_a'], 'entladen', 'online', j, True, False, j), frisch=False)   # EW8_D2_NORMAL_V1
        _es = dict(d2_entscheidung(_qa['v_s'], 'entladen', 'online', j, True, False, j), frisch=True)   # EW8_D2_NORMAL_V1
        chk('Entscheidung ohne gute Absicht (Empfehlung entladen): speichern, quelle normal, Leistung 800 W Normalzustand, keine Ladegrenze',   # EW8_D2_NORMAL_V1
            _ea['ziel'] == STO_ and _ea['quelle'] == 'normal' and _ea['pw'] == (800.0, 'Normalzustand -> 800 W') and _ea['lg'] == (None, 'Absicht: Absicht alt (40 min, Grenze 30)')   # EW8_D2_NORMAL_V1
            and _es['ziel'] == SUP_ and not d2_gleich(_ea, _es))   # EW8_D2_NORMAL_V1
        _st = d2_status(dict(_qa), _ea, _es)   # EW8_D2_NORMAL_V1
        chk('Kanal ohne gute Absicht: RUECKFALL: Absicht: <grund> -- Normalzustand: speichern, 800 W (%s)' % _st[-44:],   # EW8_D2_NORMAL_V1
            _st == 'RUECKFALL: Absicht: Absicht alt (40 min, Grenze 30) -- Normalzustand: speichern, 800 W' and d2_kurz(dict(_ea, frisch=True)) == 'speichern (normal), Leistung 800 W, Ladegrenze -')   # EW8_D2_NORMAL_V1
        chk('Regel fest: der Kanal ohne gute Absicht nennt nie die eigene Rechnung, die Entscheidung liefert nie (Empfehlung entladen), kein Schalter D2_NORMAL',   # EW8_ABBAU_V1
            'eigene Rechnung' not in d2_status(dict(_qa), _ea, _es) and _ea['ziel'] == STO_ and _ea['quelle'] == 'normal' and 'D2_NORMAL' not in globals())   # EW8_ABBAU_V1
        basis_anlage.stellweg = _f0   # EW8_D2_NORMAL_V1
        _echt = d2_normal()   # EW8_D2_NORMAL_V1
        chk('der Katalog dieses Standorts: %s' % ('speichern, %d W' % _echt[1] if _echt[2] is None else 'Hinweis: %s' % _echt[2][:70]), _echt[0] == STO_ and 100.0 <= _echt[1] <= 800.0)   # EW8_D2_NORMAL_V1
    finally:   # EW8_D2_NORMAL_V1
        basis_anlage.stellweg = _f0   # EW8_D2_NORMAL_V1
    print('SELFTEST EW8 %s' % ('BESTANDEN' if ok_[0] else 'FEHLGESCHLAGEN'))   # EW8_D2_NORMAL_V1
    return ok_[0]   # EW8_D2_NORMAL_V1
def ew7n_selftest():   # EW7_NIEDRIG_V1
    # EW7_NIEDRIG_V1: Text ohne Grund und bool an Ladegrenze/auto_hart_pct -- auf beiden Wegen; nur in Wegwerf-Ordnern
    print('== SELFTEST EW7 NIEDRIG (EW7_NIEDRIG_V1, D2_UNTERGRENZE_TOT_V1) ==')   # EW7_NIEDRIG_V1
    ok_ = [True]   # EW7_NIEDRIG_V1
    def chk(n, c):   # EW7_NIEDRIG_V1
        print('  [%s] EW7N: %s' % ('ok' if c else 'FEHLER', n)); ok_[0] = ok_[0] and bool(c)   # EW7_NIEDRIG_V1
    import tempfile as _tf, shutil as _sh   # EW7_NIEDRIG_V1
    _d = _tf.mkdtemp(prefix='ef_ew7n_')   # EW7_NIEDRIG_V1
    _u0 = globals()['D2_UNTERGRENZE_TOT']   # D2_UNTERGRENZE_TOT_V1
    try:   # EW7_NIEDRIG_V1
        chk('Regel fest: kein Schalter D2_BOOL_KEINE_ZAHL im Modul (v3.22, bool ist nie ein Zahlwert)', 'D2_BOOL_KEINE_ZAHL' not in globals() and d2_bool(True) and d2_bool(False) and not d2_bool(1) and not d2_bool(None))   # SCHALTER_FEST_EF_V1
        _alt = lambda g_: str(g_.get('delta2', '') if isinstance(g_, dict) else '')[:160]   # EW7_NIEDRIG_V1: der Ausdruck von v3.17
        chk('Text: ohne grund, grund {}, grund kein Objekt -> leer (wie v3.17)', [d2_grund_text(x_) for x_ in (None, {}, 'x', ['delta2'], {'waerme': 'y'})] == [''] * 5   # EW7_NIEDRIG_V1
            and [_alt(x_) for x_ in (None, {}, 'x', ['delta2'], {'waerme': 'y'})] == [''] * 5)   # EW7_NIEDRIG_V1
        chk('Text: grund.delta2 None -> leer, nie None (v3.17: None)', d2_grund_text({'delta2': None}) == '' and _alt({'delta2': None}) == 'None')   # EW7_NIEDRIG_V1
        chk('Text: jeder andere Wert wie v3.17 (Text, 200 Zeichen -> 160, Zahl, leer, False, Liste)',   # EW7_NIEDRIG_V1
            all(d2_grund_text({'delta2': x_}) == _alt({'delta2': x_}) for x_ in ('Plan: liefern', 'x' * 200, 5, 0, '', False, ['a'], {'b': 1}))   # EW7_NIEDRIG_V1
            and len(d2_grund_text({'delta2': 'x' * 200})) == 160)   # EW7_NIEDRIG_V1
        _t = dt.datetime(2026, 11, 20, 18, 7, 30).astimezone()   # EW7_NIEDRIG_V1
        _q0 = _t.replace(minute=0, second=0, microsecond=0)   # EW7_NIEDRIG_V1
        _q2 = (_q0 + dt.timedelta(minutes=30)).isoformat(timespec='minutes')   # EW7_NIEDRIG_V1
        def _va(grund=None, hart=20.0, **kw):   # EW7_NIEDRIG_V1
            d_ = {'auftrag': 'supply', 'leistung_w': 600.0, 'ladegrenze': 100, 'plan_kwh': 0.2, 'frei_kwh': 0.6, 'untergrenze': 30.0, 'viertel': [_q2]}   # EW7_NIEDRIG_V1
            d_.update(kw)   # EW7_NIEDRIG_V1
            a_ = {'stand': (_t - dt.timedelta(minutes=3)).isoformat(timespec='seconds'), 'status': 'OK', 'delta2_status': 'OK', 'delta2': d_,   # EW7_NIEDRIG_V1
                  'auto_frei': {'auto_hart_pct': hart}}   # EW7_NIEDRIG_V1
            if grund is not None:   # EW7_NIEDRIG_V1
                a_['grund'] = grund   # EW7_NIEDRIG_V1
            return {'state': 'OK', 'attributes': a_}   # EW7_NIEDRIG_V1
        from basis import treiber_d2 as _td   # EW7_NIEDRIG_V1
        _ab = _td.ab_d2_laden()   # EW7_NIEDRIG_V1
        _sw = {'name': 'd2', 'platz': 'zusatzakku', 'steller': 'eigen', 'normal': {'wort': 'halten', 'zusatz': {'entladeleistung_w': 800}}, 'schutz': []}   # EW7_NIEDRIG_V1
        _abp, _od = os.path.join(_d, 'absicht.json'), os.path.join(_d, 'treiber', 'd2')   # EW7_NIEDRIG_V1
        os.makedirs(_od); open(os.path.join(_od, 'SCHARF_OK'), 'w').close()   # EW7_NIEDRIG_V1
        def _wege(v):   # EW7_NIEDRIG_V1: -> (vert des Sensor-Wegs, vert des Absicht-Wegs) fuer dieselben Attribute
            with open(_abp, 'w') as f_:   # EW7_NIEDRIG_V1
                json.dump(_td.absicht_aus_attr(v['attributes'], _ab, _q0), f_)   # EW7_NIEDRIG_V1
            q_ = d2_quelle(v, _t, True, _od, _abp, _sw)   # EW7_NIEDRIG_V1
            return v, (q_['vert'] if q_['weg'] == 'absicht' and 'attributes' in (q_['vert'] or {}) else None)   # EW7_NIEDRIG_V1
        _gt = lambda v_: '[Verteiler] ' + d2_grund_text(((v_ or {}).get('attributes') or {}).get('grund'))   # EW7_NIEDRIG_V1: wie main()
        for name, gr_ in (('ohne grund', None), ('grund ohne delta2', {'waerme': 'x'}), ('grund.delta2 None', {'delta2': None})):   # EW7_NIEDRIG_V1
            vs_, va_ = _wege(_va(grund=gr_))   # EW7_NIEDRIG_V1
            chk('Text %s: Sensor-Weg und Absicht-Weg beide [Verteiler] + leer (die Absicht traegt grund.delta2 None)' % name, va_ is not None   # EW7_NIEDRIG_V1
                and va_['attributes'].get('grund') == {'delta2': None} and _gt(vs_) == _gt(va_) == '[Verteiler] ')   # EW7_NIEDRIG_V1
        vs_, va_ = _wege(_va(grund={'delta2': 'Plan: liefern 18:00-18:30'}))   # EW7_NIEDRIG_V1
        chk('Text mit Grund: beide Wege den Plan-Text', _gt(vs_) == _gt(va_) == '[Verteiler] Plan: liefern 18:00-18:30')   # EW7_NIEDRIG_V1
        # EW7_NIEDRIG_V1: bool an der Ladegrenze
        for b_ in (True, False):   # EW7_NIEDRIG_V1
            vs_, va_ = _wege(_va(ladegrenze=b_))   # EW7_NIEDRIG_V1
            chk('Ladegrenze %r: beide Wege nichts stellen, Grund Ladegrenze fehlt (%r)' % (b_, b_), va_ is not None   # EW7_NIEDRIG_V1
                and ladegrenze_aus_verteiler(vs_, _t) == ladegrenze_aus_verteiler(va_, _t) == (None, 'Ladegrenze fehlt (%r)' % b_))   # EW7_NIEDRIG_V1
        chk('Ladegrenze 70, 100.0, 1 (Zahl), None, Text: wie v3.17', [ladegrenze_aus_verteiler(_va(ladegrenze=x_), _t) for x_ in (70, 100.0, 1, None, 'x')] == [   # EW7_NIEDRIG_V1
            (70.0, 'verteiler=70'), (100.0, 'verteiler=100'), (None, 'Ladegrenze 1.0 nicht erlaubt'), (None, 'Ladegrenze fehlt (None)'), (None, "Ladegrenze fehlt ('x')")])   # EW7_NIEDRIG_V1
        # EW7_NIEDRIG_V1: bool an auto_hart_pct -- BYD bei 5,5 %: mit 5 % an der harten Grenze, mit 1 % (True) oder 0 % (False) nicht
        _z = {'aktiv': False, 'n_bezug': 1, 'n_luft': 0, 'n_einsp': 0}   # EW7_NIEDRIG_V1
        _byd = {'w': 2000.0, 'soc': 5.5, 'modus': 'Discharge Allowed', 'fenster': {'art': 'frei', 'leistung_w': None, 'verteiler': False}, 'alter_min': 3.0}   # EW7_NIEDRIG_V1
        _le = lambda v_: live_entscheid(dict(_z), 500.0, 80.0, _verteiler_frisch(v_, _t)[0], True, 800.0, 1600.0, _byd)[:2]   # EW7_NIEDRIG_V1
        _v5 = _va(hart=5.0, auftrag='storage')   # EW7_NIEDRIG_V1
        _soll = _le(_v5)   # EW7_NIEDRIG_V1
        chk('auto_hart_pct 5.0: BYD an der harten Grenze 5 %% -> Live startet (%s)' % _soll[1][:50], _soll[0] is True and 'BYD an der harten Grenze 5 %' in _soll[1])   # EW7_NIEDRIG_V1
        for b_ in (True, False):   # EW7_NIEDRIG_V1
            vs_, va_ = _wege(_va(hart=b_, auftrag='storage'))   # EW7_NIEDRIG_V1
            chk('auto_hart_pct %r: beide Wege wie 5 %% (unlesbar), nie %d %%' % (b_, int(b_)), va_ is not None   # EW7_NIEDRIG_V1
                and va_['attributes']['auto_frei'] == {'auto_hart_pct': b_} and _le(vs_) == _le(va_) == _soll)   # EW7_NIEDRIG_V1
        chk('auto_hart_pct 20.0, None, Text, fehlt, auto_frei kein Objekt: wie v3.17 (20 %, sonst 5 %), wirft nicht',   # EW7_NIEDRIG_V1
            'harten Grenze 20 %' in live_entscheid(dict(_z), 500.0, 80.0, _verteiler_frisch(_va(hart=20.0, auftrag='storage'), _t)[0], True, 800.0, 1600.0, dict(_byd, soc=20.5))[1]   # EW7_NIEDRIG_V1
            and _le(_va(hart=None, auftrag='storage')) == _soll and _le(_va(hart='x', auftrag='storage')) == _soll   # EW7_NIEDRIG_V1
            and live_entscheid(dict(_z), 500.0, 80.0, {'delta2': {'auftrag': 'storage', 'frei_kwh': 0.6, 'plan_kwh': 0.2, 'untergrenze': 30.0}}, True, 800.0, 1600.0, _byd)[:2] == _soll   # EW7_NIEDRIG_V1
            and live_entscheid(dict(_z), 500.0, 80.0, {'auto_frei': 'x', 'delta2': {'auftrag': 'storage', 'frei_kwh': 0.6, 'plan_kwh': 0.2, 'untergrenze': 30.0}}, True, 800.0, 1600.0, _byd)[:2] == _soll   # EW7_NIEDRIG_V1
            and d2_hart_bool(None) is False and d2_hart_bool({'auto_frei': 'x'}) is False and d2_hart_bool({'auto_frei': {'auto_hart_pct': 1}}) is False)   # EW7_NIEDRIG_V1
        # D2_UNTERGRENZE_TOT_V1: ohne lesbare Untergrenze kein Live -- Start und laufendes Live, beide Wege
        globals()['D2_UNTERGRENZE_TOT'] = True   # D2_UNTERGRENZE_TOT_V1
        _bf = dict(_byd, w=8600.0, soc=60.0)   # D2_UNTERGRENZE_TOT_V1: BYD am Maximum
        _zl = {'aktiv': True, 'seit': 1000.0, 'soc_start': 85.0, 'budget': 1.0, 'n_bezug': 3, 'n_luft': 0, 'n_einsp': 0}   # D2_UNTERGRENZE_TOT_V1
        _st = lambda v_: live_entscheid(dict(_z), 500.0, 80.0, _verteiler_frisch(v_, _t)[0], True, 800.0, 1600.0, _bf)[:2]   # D2_UNTERGRENZE_TOT_V1: Start
        _lf = lambda v_: live_entscheid(dict(_zl), 500.0, 80.0, _verteiler_frisch(v_, _t)[0], True, 800.0, 1600.0, _bf)[:2]   # D2_UNTERGRENZE_TOT_V1: laeuft
        def _ohne_u(**kw):   # D2_UNTERGRENZE_TOT_V1
            v_ = _va(auftrag='storage', **kw); del v_['attributes']['delta2']['untergrenze']; return v_   # D2_UNTERGRENZE_TOT_V1
        _g30 = (_st(_va(auftrag='storage')), _lf(_va(auftrag='storage')))   # D2_UNTERGRENZE_TOT_V1
        chk('Untergrenze 30.0 und 0: Live startet und laeuft wie v3.17 (%s)' % _g30[0][1][:40], _g30[0][0] is True and _g30[1][0] is True   # D2_UNTERGRENZE_TOT_V1
            and _st(_va(auftrag='storage', untergrenze=0))[0] is True and _lf(_va(auftrag='storage', untergrenze=0))[0] is True and d2_unter_tot(_va()['attributes']) is None)   # D2_UNTERGRENZE_TOT_V1
        vs_, va_ = _wege(_ohne_u())   # D2_UNTERGRENZE_TOT_V1
        chk('Untergrenze fehlt: beide Wege -- Live startet nicht, laufendes gibt ab, Grund genannt (die Absicht traegt kein untergrenze_pct)', va_ is not None   # D2_UNTERGRENZE_TOT_V1
            and 'untergrenze' not in va_['attributes']['delta2'] and _st(vs_) == _st(va_) == _lf(vs_) == _lf(va_) == (False, 'Untergrenze fehlt im Plan -- Live aus'))   # D2_UNTERGRENZE_TOT_V1
        for x_ in (None, True, False, '30', float('nan'), -1, 100.5, [30]):   # D2_UNTERGRENZE_TOT_V1
            v_ = _va(auftrag='storage', untergrenze=x_)   # D2_UNTERGRENZE_TOT_V1
            chk('Untergrenze %r: Live startet nicht, laufendes gibt ab, wirft nicht (%s)' % (x_, _st(v_)[1][:44]), _st(v_)[0] is False and _lf(v_)[0] is False   # D2_UNTERGRENZE_TOT_V1
                and _st(v_)[1].startswith('Untergrenze unlesbar (') and _st(v_)[1].endswith(' -- Live aus') and _lf(v_)[1] == _st(v_)[1])   # D2_UNTERGRENZE_TOT_V1
        chk('delta2 kein Objekt / Attribute kaputt: Grund, wirft nicht', d2_unter_tot({'delta2': None}) == 'Untergrenze fehlt im Plan -- Live aus'   # D2_UNTERGRENZE_TOT_V1
            and str(d2_unter_tot(None)).startswith('Untergrenze unlesbar (') and live_entscheid(dict(_zl), 500.0, 80.0, {'delta2': None}, True, 800.0, 1600.0, _bf)[:2]   # D2_UNTERGRENZE_TOT_V1
            == (False, 'Untergrenze fehlt im Plan -- Live aus'))   # D2_UNTERGRENZE_TOT_V1
        chk('Reihenfolge: offline, Plan alt, Netz unlesbar nennen weiter ihren Grund', live_entscheid(dict(_zl), 500.0, 80.0, _ohne_u()['attributes'], False, 800.0, 1600.0, _bf)[1] == 'Geraet offline'   # D2_UNTERGRENZE_TOT_V1
            and live_entscheid(dict(_zl), 500.0, 80.0, None, True, 800.0, 1600.0, _bf)[1] == 'Plan alt oder kaputt'   # D2_UNTERGRENZE_TOT_V1
            and live_entscheid(dict(_zl), None, 80.0, _ohne_u()['attributes'], True, 800.0, 1600.0, _bf)[1] == 'Netz oder Ladestand unlesbar')   # D2_UNTERGRENZE_TOT_V1
        globals()['D2_UNTERGRENZE_TOT'] = False   # D2_UNTERGRENZE_TOT_V1
        chk('Schalter D2_UNTERGRENZE_TOT aus: fehlt/None gilt wieder als 0 (Live startet und laeuft wie v3.17)', _st(_ohne_u()) == _g30[0] and _lf(_ohne_u())[0] is True   # D2_UNTERGRENZE_TOT_V1
            and _lf(_va(auftrag='storage', untergrenze=None))[0] is True and d2_unter_tot(None) is None)   # D2_UNTERGRENZE_TOT_V1
    finally:   # EW7_NIEDRIG_V1
        globals()['D2_UNTERGRENZE_TOT'] = _u0   # D2_UNTERGRENZE_TOT_V1
        _sh.rmtree(_d, ignore_errors=True)   # EW7_NIEDRIG_V1
    print('SELFTEST EW7 NIEDRIG %s' % ('BESTANDEN' if ok_[0] else 'FEHLGESCHLAGEN'))   # EW7_NIEDRIG_V1
    return ok_[0]   # EW7_NIEDRIG_V1
def d2_selftest():   # ABSICHT_D2_V1
    # ABSICHT_D2_V1: die neue Quelle je Lage -- nur in Wegwerf-Ordnern, nie ~/treiber
    print('== SELFTEST Delta 2 aus der Absicht (ABSICHT_D2_V1) ==')
    ok_ = [True]   # ABSICHT_D2_V1
    def chk(n, c):   # ABSICHT_D2_V1
        print('  [%s] D2: %s' % ('ok' if c else 'FEHLER', n)); ok_[0] = ok_[0] and bool(c)   # ABSICHT_D2_V1
    import tempfile as _tf, shutil as _sh, io as _io, contextlib as _cl   # ABSICHT_D2_V1
    _d = _tf.mkdtemp(prefix='ef_d2_')   # ABSICHT_D2_V1
    from basis import treiber_d2 as _td   # ABSICHT_D2_V1
    _f0 = _td.attribute_aus_absicht   # ABSICHT_D2_V1
    try:   # ABSICHT_D2_V1
        _pu = _io.StringIO()   # ABSICHT_D2_V1
        with _cl.redirect_stdout(_pu):   # ABSICHT_D2_V1
            _r = _td.selbsttest()   # ABSICHT_D2_V1
        chk('basis/treiber_d2.py Selbsttest: %s' % (_pu.getvalue().strip().splitlines() or ['-'])[-1], _r)   # ABSICHT_D2_V1
        _ab = _td.ab_d2_laden()   # ABSICHT_D2_V1
        _t = dt.datetime(2026, 11, 20, 18, 7, 30).astimezone()   # ABSICHT_D2_V1
        _q0 = _t.replace(minute=0, second=0, microsecond=0)   # ABSICHT_D2_V1
        _q1 = (_q0 + dt.timedelta(minutes=15)).isoformat(timespec='minutes')   # ABSICHT_D2_V1
        _sw = {'name': 'd2', 'platz': 'zusatzakku', 'steller': 'eigen', 'normal': {'wort': 'halten', 'zusatz': {'entladeleistung_w': 800}}, 'schutz': []}   # ABSICHT_D2_V1
        _abp, _od = os.path.join(_d, 'absicht.json'), os.path.join(_d, 'treiber', 'd2')   # ABSICHT_D2_V1
        _kj, _mk = os.path.join(_od, 'kanal.json'), os.path.join(_od, 'SCHARF_OK')   # ABSICHT_D2_V1
        def _va(**kw):   # ABSICHT_D2_V1
            d_ = {'auftrag': 'supply', 'leistung_w': 600.0, 'naechstes': {'t': _q1, 'auftrag': 'supply', 'leistung_w': 500.0}, 'ladegrenze': 100, 'plan_kwh': 0.2,   # ABSICHT_D2_V1
                  'frei_kwh': 0.6, 'untergrenze': 30.0, 'viertel': [_q1]}   # ABSICHT_D2_V1
            d_.update(kw)   # ABSICHT_D2_V1
            return {'state': 'OK', 'attributes': {'stand': (_t - dt.timedelta(minutes=3)).isoformat(timespec='seconds'), 'status': 'OK', 'delta2_status': 'OK', 'delta2': d_,   # ABSICHT_D2_V1
                                                  'grund': {'delta2': 'Plan: liefern 18:00-18:30'}, 'auto_frei': {'auto_hart_pct': 20.0}}}   # ABSICHT_D2_V1
        def _leg(v, **kw):   # ABSICHT_D2_V1
            a_ = _td.absicht_aus_attr(v['attributes'], _ab, _q0, **dict((k_, w_) for k_, w_ in kw.items() if k_ != 'wort0'))   # ABSICHT_D2_V1
            if kw.get('wort0'):   # ABSICHT_D2_V1
                a_['stellwege']['d2']['zeilen'][0]['wort'] = kw['wort0']   # ABSICHT_D2_V1
            with open(_abp, 'w') as f_:   # ABSICHT_D2_V1
                json.dump(a_, f_)   # ABSICHT_D2_V1
        def _l15(v_s, scharf, sw=_sw, emp='halten', st='online', la=False):   # ABSICHT_D2_V1
            q = d2_quelle(v_s, _t, scharf, _od, _abp, sw)   # ABSICHT_D2_V1
            real = d2_entscheidung(q['vert'], emp, st, _t, True, la, _t)   # ABSICHT_D2_V1
            d2_abschluss15(q, real, emp, st, _t, True, la, _t, _od)   # ABSICHT_D2_V1
            return q, real   # ABSICHT_D2_V1
        def _kanal():   # ABSICHT_D2_V1
            return json.load(open(_kj))['status'] if os.path.exists(_kj) else None   # ABSICHT_D2_V1
        A = _va()   # ABSICHT_D2_V1
        _es = d2_entscheidung(A, 'halten', 'online', _t, True, False, _t)   # ABSICHT_D2_V1
        _leg(A)   # ABSICHT_D2_V1
        q, e = _l15(A, True)   # ABSICHT_D2_V1
        chk('ohne Marker, scharf -> Sensor, Kanal SCHATTEN gleich (%s)' % q['status'][:70], q['weg'] == 'sensor' and e == _es and e['quelle'] == 'verteiler'   # ABSICHT_D2_V1
            and q['status'] == 'SCHATTEN: Absicht liefern, Leistung 600 W, Ladegrenze 100 %, Sensor liefern, Leistung 600 W, Ladegrenze 100 %, gleich (Marker fehlt)'   # ABSICHT_D2_V1
            and _kanal() == q['status'] and q['kanal'] == 'ok')   # ABSICHT_D2_V1
        os.makedirs(_od, exist_ok=True); open(_mk, 'w').close()   # ABSICHT_D2_V1
        q, e = _l15(A, True)   # ABSICHT_D2_V1
        chk('Marker, scharf, Steller eigen -> Absicht: Entscheidung wie der Sensor (%s)' % q['status'][:50], q['weg'] == 'absicht' and e == _es   # ABSICHT_D2_V1
            and q['vert'] == {'attributes': _td.auszug(A['attributes'])} and q['status'].startswith('OK: Delta 2 aus der Absicht (liefern, Leistung 600 W, Ladegrenze 100 %; Sensor ')   # ABSICHT_D2_V1
            and q['status'].endswith(', gleich)') and _kanal() == q['status'])   # ABSICHT_D2_V1
        chk('Mitschnitt: ausgang.d2 {status, weg, marker, kanal, gleich}', d2_mm(q) == {'status': q['status'], 'weg': 'absicht', 'marker': True, 'kanal': 'ok', 'gleich': True})   # ABSICHT_D2_V1
        for name, va_, emp_, st_, la_, wort_ in (('speichert', _va(auftrag='storage', naechstes={'t': _q1, 'auftrag': 'storage'}), 'entladen', 'online', False, 'speichern'),   # ABSICHT_D2_V1
                                                 ('Ladegrenze 70', _va(ladegrenze=70), 'halten', 'online', False, 'Ladegrenze 70 %'),   # ABSICHT_D2_V1
                                                 ('Leistung None', _va(leistung_w=None), 'halten', 'online', False, 'Leistung 800 W'),   # ABSICHT_D2_V1
                                                 ('offline', A, 'halten', 'offline', False, 'speichern (empfehlung)'),   # ABSICHT_D2_V1
                                                 ('Live aktiv', _va(auftrag='storage'), 'halten', 'online', True, 'liefern (Live)')):   # ABSICHT_D2_V1
            _leg(va_)   # ABSICHT_D2_V1
            q, e = _l15(va_, True, emp=emp_, st=st_, la=la_)   # ABSICHT_D2_V1
            chk('Marker, %s -> wie der Sensor (%s)' % (name, q['status'][:60]), q['weg'] == 'absicht' and e == d2_entscheidung(va_, emp_, st_, _t, True, la_, _t)   # ABSICHT_D2_V1
                and q['gleich'] and wort_ in q['status'])   # ABSICHT_D2_V1
        _leg(A)   # ABSICHT_D2_V1
        os.remove(_kj)   # ABSICHT_D2_V1
        q, e = _l15(A, False)   # ABSICHT_D2_V1
        chk('Marker, Aufruf nicht scharf -> Sensor, kein Kanal', q['weg'] == 'sensor' and e == _es and q['status'].endswith('(Aufruf nicht scharf)') and _kanal() is None   # ABSICHT_D2_V1
            and q.get('kanal') is None)   # ABSICHT_D2_V1
        q, e = _l15(A, True, dict(_sw, steller='niemand'))   # ABSICHT_D2_V1
        chk('Marker, Steller niemand -> Sensor, SCHATTEN (Steller niemand)', q['weg'] == 'sensor' and e == _es and q['status'].endswith('(Steller niemand)'))   # ABSICHT_D2_V1
        for name, kw, praefix in (('Absicht 40 min alt', dict(stand=(_t - dt.timedelta(minutes=40)).isoformat()), 'Absicht: Absicht alt (40 min'),   # ABSICHT_D2_V1
                                  ('Absicht 10 min Zukunft', dict(stand=(_t + dt.timedelta(minutes=10)).isoformat()), 'Absicht: Absicht-Zeitstempel 10 min in der Zukunft'),   # ABSICHT_D2_V1
                                  ('Absicht FEHLER', dict(status='FEHLER: Plan nicht OK'), 'Absicht: Absicht meldet FEHLER'),   # ABSICHT_D2_V1
                                  ('plan_status nicht OK', dict(plan_status='FEHLER: 3 Regelverletzungen'), 'Absicht: Plan der Absicht meldet FEHLER'),   # ABSICHT_D2_V1
                                  ('ohne Stellweg', dict(ohne_sw=True), 'Absicht: fehlt: Stellweg d2'),   # ABSICHT_D2_V1
                                  ('Wort falsch', dict(wort0='laden'), "Absicht: Zeile 1 von 2: Wort 'laden'")):   # ABSICHT_D2_V1
            _leg(A, **kw)   # ABSICHT_D2_V1
            q, e = _l15(A, True)   # ABSICHT_D2_V1
            chk('Marker, %s -> Rueckfall: Normalzustand speichern, keine Ladegrenze, RUECKFALL (%s)' % (name, e['warum'][:44]), e['quelle'] == 'normal' and str(e['lg'][1]).startswith(praefix)   # ABSICHT_D2_V1 EW8_ABBAU_V1
                and e['lg'][0] is None and e['warum'] == d2_normal_wahl(e['lg'][1])[1] and e['pw'] == d2_normal_pw() and e['ziel'] == FAILSAFE   # ABSICHT_D2_V1 EW8_ABBAU_V1
                and q['status'] == 'RUECKFALL: %s -- %s' % (e['lg'][1], d2_normal_kurz()) and _kanal() == q['status'])   # ABSICHT_D2_V1 EW8_ABBAU_V1
        _leg(A)   # ABSICHT_D2_V1
        q, e = _l15(None, True)   # ABSICHT_D2_V1
        chk('Marker, HA kennt sensor.verteiler nicht, Datei frisch -> Entscheidung aus der Absicht, ANDERS (%s)' % q['status'][-30:], e == _es and q['status'].startswith('OK: ')   # ABSICHT_D2_V1
            and q['status'].endswith('Sensor -, ANDERS)'))   # ABSICHT_D2_V1
        _leg(_va(auftrag='storage', naechstes={'t': _q1, 'auftrag': 'storage'})); os.remove(_mk)   # ABSICHT_D2_V1
        q, e = _l15(A, True)   # ABSICHT_D2_V1
        chk('ohne Marker, Absicht speichert, Sensor liefert -> Sensor, SCHATTEN ANDERS', e == _es and q['status'].endswith(', ANDERS (Marker fehlt)') and not q['gleich'])   # ABSICHT_D2_V1
        open(_mk, 'w').close()   # ABSICHT_D2_V1
        # ABSICHT_D2_V1: Live-Lauf: live_entscheid aus der Quelle, der andere Weg im Schatten
        _z = {'aktiv': True, 'seit': 1000.0, 'soc_start': 85.0, 'budget': 1.0, 'n_bezug': 3, 'n_luft': 0, 'n_einsp': 0}   # ABSICHT_D2_V1
        _byd = {'w': 8600.0, 'soc': 20.5, 'modus': 'Discharge Allowed', 'fenster': {'art': 'frei', 'leistung_w': None, 'verteiler': False}, 'alter_min': 3.0}   # ABSICHT_D2_V1
        _leg(A)   # ABSICHT_D2_V1
        q = d2_quelle(A, _t, True, _od, _abp, _sw, live=True)   # ABSICHT_D2_V1
        r_ = d2_live_entscheid(q, dict(_z), 500.0, 30.5, _verteiler_frisch(q['vert'], _t)[0], True, 800.0, 1600.0, _byd)   # ABSICHT_D2_V1
        chk('Live, Marker: Untergrenze 30 %% erreicht aus der Absicht, gleich (%s)' % r_[1], q['weg'] == 'absicht' and r_[:2] == (False, 'Untergrenze 30 % erreicht')   # ABSICHT_D2_V1
            and q['gleich'] and q['status'].startswith('OK: Delta 2 aus der Absicht (aus: Untergrenze') and q.get('kanal') is None)   # ABSICHT_D2_V1
        _vsp = _va(auftrag='storage', naechstes={'t': _q1, 'auftrag': 'storage'})   # ABSICHT_D2_V1
        _leg(_vsp)   # ABSICHT_D2_V1
        q = d2_quelle(_vsp, _t, True, _od, _abp, _sw, live=True)   # ABSICHT_D2_V1
        r_ = d2_live_entscheid(q, {'aktiv': False, 'n_bezug': 1}, 500.0, 80.0, _verteiler_frisch(q['vert'], _t)[0], True, 800.0, 1600.0, _byd)   # ABSICHT_D2_V1
        chk('Live, Marker: auto_hart_pct 20 aus der Absicht, BYD an der harten Grenze (%s)' % r_[1][:60], r_[0] and 'BYD an der harten Grenze 20 %' in r_[1] and q['gleich'])   # ABSICHT_D2_V1
        _leg(A, stand=(_t - dt.timedelta(minutes=40)).isoformat())   # ABSICHT_D2_V1
        q = d2_quelle(A, _t, True, _od, _abp, _sw, live=True)   # ABSICHT_D2_V1
        r_ = d2_live_entscheid(q, dict(_z), 500.0, 80.0, _verteiler_frisch(q['vert'], _t)[0], True, 800.0, 1600.0, _byd)   # ABSICHT_D2_V1
        chk('Live, Marker, Absicht alt -> Plan alt oder kaputt, RUECKFALL', r_[:2] == (False, 'Plan alt oder kaputt') and q['status'].startswith('RUECKFALL: Absicht: Absicht alt'))   # ABSICHT_D2_V1
        def _wirft(*a_, **k_):   # ABSICHT_D2_V1
            raise RuntimeError('gestellt')   # ABSICHT_D2_V1
        _td.attribute_aus_absicht = _wirft   # ABSICHT_D2_V1
        q, e = _l15(A, True)   # ABSICHT_D2_V1
        chk('Marker, neuer Weg wirft -> Rueckfall: Normalzustand (%s)' % e['warum'][:50], e['quelle'] == 'normal' and e['warum'].startswith('Normalzustand: speichern') and ' (kein guter Plan: Absicht: Fehler im d2-Weg (RuntimeError' in e['warum']   # ABSICHT_D2_V1 EW8_ABBAU_V1
            and q['status'].startswith('RUECKFALL: Absicht: Fehler'))   # ABSICHT_D2_V1
        os.remove(_mk)   # ABSICHT_D2_V1
        q, e = _l15(A, True)   # ABSICHT_D2_V1
        chk('ohne Marker, neuer Weg wirft -> Sensor', e == _es and q['weg'] == 'sensor' and 'Fehler im d2-Weg' in q['status'])   # ABSICHT_D2_V1
        _td.attribute_aus_absicht = _f0   # ABSICHT_D2_V1
        q2 = dict(q, status='OK: x'); d2_abschluss15(q2, e, 'halten', 'online', _t, True, False, _t, os.path.join(_kj, 'x'))   # ABSICHT_D2_V1
        chk('Kanal unschreibbar -> wirft nicht (%s)' % str(q2.get('kanal'))[:40], bool(q2.get('kanal')) and q2.get('kanal') != 'ok')   # ABSICHT_D2_V1
        chk('kaputter Zustand wirft nie', d2_abschluss15({}, {}, None, None, _t, True, False, _t, _od) is None and d2_mm(None) is None   # ABSICHT_D2_V1
            and d2_quelle(A, None, True, _od, _abp, _sw)['vert'] == A and d2_kurz(None) == '-')   # ABSICHT_D2_V1
    finally:   # ABSICHT_D2_V1
        _td.attribute_aus_absicht = _f0   # ABSICHT_D2_V1
        _sh.rmtree(_d, ignore_errors=True)   # ABSICHT_D2_V1
    print('SELFTEST Delta 2 %s' % ('BESTANDEN' if ok_[0] else 'FEHLGESCHLAGEN'))   # ABSICHT_D2_V1
    return ok_[0]   # ABSICHT_D2_V1
def schreib_url_selftest():   # SCHREIB_URL_V1
    # SCHREIB_URL_V1: wohin api() geht -- basis.ha.HA durch eine Attrappe ersetzt, die nur die Adresse merkt (kein Netz)
    ok_ = [True]   # SCHREIB_URL_V1
    def chk_(n, c):   # SCHREIB_URL_V1
        print('  [%s] SCHREIB_URL: %s' % ('ok' if c else 'FEHLER', n)); ok_[0] = ok_[0] and bool(c)   # SCHREIB_URL_V1
    wohin = []   # SCHREIB_URL_V1
    class _HA(object):   # SCHREIB_URL_V1
        def __init__(self, url, tok, timeout=None):   # SCHREIB_URL_V1
            self.url = url   # SCHREIB_URL_V1
        def json(self, path, payload=None):   # SCHREIB_URL_V1
            wohin.append((self.url, path, payload is not None)); return {}   # SCHREIB_URL_V1
    alt_ = (basis_ha.HA, globals()['SCHREIB_URL'])   # SCHREIB_URL_V1
    basis_ha.HA = _HA   # SCHREIB_URL_V1
    try:   # SCHREIB_URL_V1
        E_ = {'HASS_URL': 'http://lesen.invalid:1', 'HASS_TOKEN': 'x', 'SCHREIB_URL': 'http://schreiben.invalid:2'}   # SCHREIB_URL_V1
        api(E_, '/api/services/select/select_option', {'entity_id': 'select.x', 'option': 'o'}); api(E_, '/api/states'); api(E_, '/api/states/sensor.x')   # SCHREIB_URL_V1
        api(E_, '/api/states/sensor.y', {'state': 1})   # SCHREIB_URL_V1: ein POST, der kein Dienst ist, bleibt am Lesen (es gibt keinen -- Gegenprobe)
        chk_('Dienst an SCHREIB_URL, Lesen und jeder andere Pfad an HASS_URL %r' % (wohin,), [w_[0] for w_ in wohin] == ['http://schreiben.invalid:2', 'http://lesen.invalid:1', 'http://lesen.invalid:1', 'http://lesen.invalid:1'])   # SCHREIB_URL_V1
        del wohin[:]; E2_ = dict(E_, SCHREIB_URL='  ')   # SCHREIB_URL_V1
        api(E2_, '/api/services/number/set_value', {'entity_id': 'number.x', 'value': 1}); api(dict(E_, SCHREIB_URL=None), '/api/services/number/set_value', {'entity_id': 'number.x', 'value': 1})   # SCHREIB_URL_V1
        api({'HASS_URL': 'http://lesen.invalid:1', 'HASS_TOKEN': 'x'}, '/api/services/number/set_value', {'entity_id': 'number.x', 'value': 1})   # SCHREIB_URL_V1
        chk_('ohne (leer, None, fehlt) alles an HASS_URL wie v3.22', [w_[0] for w_ in wohin] == ['http://lesen.invalid:1'] * 3)   # SCHREIB_URL_V1
        del wohin[:]; globals()['SCHREIB_URL'] = False   # SCHREIB_URL_V1
        api(E_, '/api/services/select/select_option', {'entity_id': 'select.x', 'option': 'o'})   # SCHREIB_URL_V1
        chk_('Schalter aus: auch mit Umgebung an HASS_URL (Rueckweg)', [w_[0] for w_ in wohin] == ['http://lesen.invalid:1'])   # SCHREIB_URL_V1
        chk_('E bleibt unveraendert (Kopie)', E_['HASS_URL'] == 'http://lesen.invalid:1')   # SCHREIB_URL_V1
    finally:   # SCHREIB_URL_V1
        basis_ha.HA, globals()['SCHREIB_URL'] = alt_   # SCHREIB_URL_V1
    return ok_[0]   # SCHREIB_URL_V1
def selftest():
    print('== SELFTEST ecoflow_ost_manager %s ==' % VERSION); ok = True
    _ut0 = globals()['D2_UNTERGRENZE_TOT']; globals()['D2_UNTERGRENZE_TOT'] = False   # D2_UNTERGRENZE_TOT_V1: der Bestand bis v3.17 stellt Plaene ohne delta2.untergrenze (fehlend = 0) -- er laeuft mit Schalter aus, der Block EW7 NIEDRIG prueft die Regel
    def chk(n, c):
        nonlocal ok; print('  [%s] %s' % ('ok' if c else 'FEHLER', n)); ok = ok and c
    chk('laden -> storage', ziel_modus('laden', 'online')[0] == 'Prioritize power storage')
    chk('entladen -> supply', ziel_modus('entladen', 'online')[0] == 'Prioritize power supply')
    chk('halten -> storage', ziel_modus('halten', 'online')[0] == 'Prioritize power storage')
    chk('offline -> fail-safe storage', ziel_modus('entladen', 'offline')[0] == FAILSAFE)
    chk('unbekannt -> fail-safe storage', ziel_modus('quatsch', 'online')[0] == FAILSAFE)
    j = dt.datetime(2026, 9, 25, 21, 0).astimezone()
    def v(auf='supply', alter=5, status='OK', d2s='OK', stand=None):
        return {'attributes': {'stand': stand or (j - dt.timedelta(minutes=alter)).isoformat(), 'status': status,
                               'delta2_status': d2s, 'delta2': {'auftrag': auf}}}
    chk('Verteiler supply -> supply', ziel_aus_verteiler(v(), j)[0] == 'Prioritize power supply')
    chk('Verteiler storage -> storage', ziel_aus_verteiler(v('storage'), j)[0] == 'Prioritize power storage')
    chk('Verteiler 31 min alt -> alter Weg', ziel_aus_verteiler(v(alter=31), j)[0] is None)
    chk('Verteiler aus der Zukunft -> alter Weg', ziel_aus_verteiler(v(alter=-10), j)[0] is None)
    chk('Verteiler-Status FEHLER -> alter Weg', ziel_aus_verteiler(v(status='FEHLER: x'), j)[0] is None)
    chk('delta2_status AUSFALL -> alter Weg', ziel_aus_verteiler(v(d2s='AUSFALL: y'), j)[0] is None)
    chk('Auftrag unklar -> alter Weg', ziel_aus_verteiler(v('quatsch'), j)[0] is None)
    chk('stand kaputt -> alter Weg', ziel_aus_verteiler(v(stand='gestern'), j)[0] is None)
    chk('Verteiler fehlt -> alter Weg', ziel_aus_verteiler(None, j)[0] is None and ziel_aus_verteiler({}, j)[0] is None)
    chk('offline schlaegt den Verteiler', waehle('entladen', 'offline', v(), j, True)[0] == FAILSAFE)
    chk('mit VERTEILER_OK folgt er dem Verteiler, nicht der Empfehlung', waehle('laden', 'online', v(), j, True)[0] == 'Prioritize power supply')
    chk('ohne VERTEILER_OK die Empfehlung', waehle('laden', 'online', v(), j, False)[0] == 'Prioritize power storage')
    chk('Verteiler alt -> Normalzustand speichern (nie die Empfehlung entladen), Grund nennt das Alter', waehle('entladen', 'online', v(alter=40), j, True)   # EW8_ABBAU_V1
        == d2_normal_wahl('Verteiler 40 min alt') and waehle('entladen', 'online', v(alter=40), j, True)[0] == 'Prioritize power storage')   # EW8_ABBAU_V1
    def v2(lg=100, **k):
        x = v(**k); x['attributes']['delta2']['ladegrenze'] = lg; return x
    chk('v2: Ladegrenze 100 aus dem Plan', ladegrenze_aus_verteiler(v2(100), j)[0] == 100.0)
    chk('v2: Ladegrenze 70 aus dem Plan', ladegrenze_aus_verteiler(v2(70), j)[0] == 70.0)
    chk('v2: Ladegrenze 85 -> nicht erlaubt, nichts stellen', ladegrenze_aus_verteiler(v2(85), j)[0] is None)
    chk('v2: Ladegrenze fehlt (V20) -> nichts stellen', ladegrenze_aus_verteiler(v(), j)[0] is None)
    chk('v2: Plan 31 min alt -> nichts stellen', ladegrenze_aus_verteiler(v2(100, alter=31), j)[0] is None)
    chk('v2: Verteiler-Status FEHLER -> nichts stellen', ladegrenze_aus_verteiler(v2(100, status='FEHLER: x'), j)[0] is None)
    chk('v2: schreiben nur online, scharf und bei Abweichung', lg_entscheid(100.0, '70', True, True)[0]
        and not lg_entscheid(100.0, '100.0', True, True)[0] and not lg_entscheid(100.0, '70', False, True)[0]
        and lg_entscheid(100.0, '70', True, False) == (False, 'schatten') and not lg_entscheid(None, '70', True, True)[0])
    chk('v2: Ist unlesbar + online + scharf -> schreiben', lg_entscheid(70.0, 'unavailable', True, True)[0])
    # v2.1 NACHLESE_V1: die Cloud meldet spaet -- hoechstens drei Lesungen, kein zweites Schreiben
    global api
    _api, _sl, _n = api, time.sleep, {'lesen': 0, 'schreiben': 0}
    def _stub(E_, p, payload=None):
        if payload is not None:
            _n['schreiben'] += 1
            return {}
        _n['lesen'] += 1
        return [{'entity_id': LADEGRENZE, 'state': next(_w)}, {'entity_id': SEL, 'state': 'Prioritize power supply'}]
    api, time.sleep = _stub, (lambda s: None)
    try:
        _w = iter(['100', '100', '70.0'])
        w_, n_ = nachlese(None, LADEGRENZE, _gleich_zahl(70))
        chk('v2.1: Cloud spaet -> ok im 3. Versuch', w_ == '70.0' and n_ == 3 and _text_nachlese(True, w_, n_) == 'ok nach Versuch 3')
        _w = iter(['70'] * 3)
        w_, n_ = nachlese(None, LADEGRENZE, _gleich_zahl(70))
        chk('v2.1: sofort da -> ok, eine Lesung', n_ == 1 and _text_nachlese(True, w_, n_) == 'ok')
        _w = iter(['100'] * 3)
        w_, n_ = nachlese(None, LADEGRENZE, _gleich_zahl(70))
        chk('v2.1: dreimal alt -> ABWEICHUNG mit Wert', n_ == 3 and _text_nachlese(False, w_, n_) == 'ABWEICHUNG: 100')
        _w = iter(['x'] * 3)
        w_, n_ = nachlese(None, SEL, lambda v: v == 'Prioritize power supply')
        chk('v2.1: Modus-Nachlese', n_ == 1 and w_ == 'Prioritize power supply')
        chk('v2.1: kein zweites Schreiben in der Nachlese', _n['schreiben'] == 0 and _n['lesen'] == 8)
    finally:
        api, time.sleep = _api, _sl
    # v3 LIVE_V1: der Abend 04.10. (Plan ohne Netz, 0,73 kWh frei, Schnell-Ladung zieht 650 W)
    a0 = v('storage')['attributes']; a0['delta2'].update(frei_kwh=0.727, viertel=[], untergrenze=0.0)
    t0 = 1_000_000.0
    LIM = {'w': 9050.0, 'soc': 85.0, 'modus': 'Discharge Allowed'}   # v3.1: der Fall 04.10. 17:25 -- BYD am Maximum
    _le = globals()['live_entscheid']
    def live_entscheid(z, n, s, a, o, p, t, byd=LIM):
        return _le(z, n, s, a, o, p, t, byd)
    ak, g, z = live_entscheid({}, 650.0, 71.0, a0, True, 800, t0)
    chk('v3: erste Minute Bezug -> noch nicht (2 min)', not ak and z['n_bezug'] == 1)
    ak, g, z = live_entscheid(z, 696.0, 71.0, a0, True, 800, t0 + 60)
    chk('v3: zweite Minute Bezug, Plan braucht nichts -> liefert 0,73 kWh', ak and abs(z['budget'] - 0.727) < 1e-9)
    ak, g, z2 = live_entscheid(z, 10.0, 60.0, a0, True, 800, t0 + 600)
    chk('v3: laeuft, 0,11 kWh ab -> bleibt', ak)
    ak, g, z3 = live_entscheid(z2, 10.0, 0.0, a0, True, 800, t0 + 1800)
    chk('v3: Freimenge verbraucht -> aus', not ak and 'Freimenge' in g)
    zz = z
    for k in range(3):
        ak, g, zz = live_entscheid(zz, -500.0, 70.0, a0, True, 800, t0 + 120 + 60 * k)
    chk('v3: 3 min Einspeisung, aber erst 4 min Lauf -> bleibt (Mindestlauf)', ak)
    ak, g, zz = live_entscheid(zz, -500.0, 70.0, a0, True, 800, t0 + 360)
    chk('v3: Einspeisung und 5 min Lauf -> aus', not ak and 'Einspeisung' in g)
    a1 = v('storage')['attributes']; a1['delta2'].update(frei_kwh=0.6, viertel=['a', 'b', 'c'], untergrenze=0.0)
    ak, g, z = live_entscheid({'n_bezug': 5}, 700.0, 60.0, a1, True, 800, t0)
    chk('v3: Plan braucht 3 Viertel x 0,2 = 0,6 kWh fuers teurere -> nichts frei', not ak and 'nichts frei' in g)
    a2 = v('storage')['attributes']; a2['delta2'].update(frei_kwh=0.9, viertel=['a'], untergrenze=0.0)
    ak, g, z = live_entscheid({'n_bezug': 5}, 700.0, 80.0, a2, True, 800, t0)
    chk('v3: 0,9 frei, Plan braucht 0,2 -> liefert 0,7', ak and abs(z['budget'] - 0.7) < 1e-9)
    chk('v3: offline -> aus', not live_entscheid(dict(z), 700.0, 80.0, a2, False, 800, t0)[0])
    chk('v3: Plan alt -> aus', not live_entscheid(dict(z), 700.0, 80.0, None, True, 800, t0)[0])
    a3 = v('storage')['attributes']; a3['delta2'].update(frei_kwh=0.5, viertel=[], untergrenze=30.0)
    chk('v3: an der Untergrenze -> startet nicht', not live_entscheid({'n_bezug': 5}, 700.0, 30.5, a3, True, 800, t0)[0])
    a4 = v('supply')['attributes']; a4['delta2'].update(frei_kwh=0.9, viertel=['x'], untergrenze=0.0)
    chk('v3: Plan liefert ohnehin -> Live startet nicht', not live_entscheid({'n_bezug': 5}, 700.0, 80.0, a4, True, 800, t0)[0])
    chk('v3: Live frisch nur aktiv und <= 3 min', live_frisch({'aktiv': True, 'letzt': t0}, t0 + 170)
        and not live_frisch({'aktiv': True, 'letzt': t0}, t0 + 200) and not live_frisch({'aktiv': False, 'letzt': t0}, t0) and not live_frisch({}, t0))
    # v3.1 LIVE_V2: die Induktion 04.10. 17:49 -- 187 W Bezug, BYD regelt nach, hat aber Luft -> kein Start
    FREI = {'w': 1500.0, 'soc': 80.0, 'modus': 'Discharge Allowed'}
    ak, g, z = _le({}, 187.0, 71.0, a0, True, 800, t0, FREI); ak, g, z = _le(z, 400.0, 71.0, a0, True, 800, t0 + 60, FREI)
    chk('v3.1: Bezug, aber BYD hat Luft (Regelpause) -> kein Start', not ak and z['n_bezug'] == 0 and 'Akku-Limit' in g)
    ak, g, z = _le({'n_bezug': 1}, 900.0, 71.0, a0, True, 800, t0, {'w': 0.0, 'soc': 60.0, 'modus': 'Avoid Discharge'})
    chk('v3.1: BYD haelt (Avoid Discharge) + Bezug -> Start', ak and 'haelt' in g)
    ak, g, z = _le({'n_bezug': 1}, 900.0, 71.0, a0, True, 800, t0, {'w': 0.0, 'soc': 5.5, 'modus': 'Discharge Allowed'})
    chk('v3.1: BYD an der harten Grenze + Bezug -> Start', ak and 'harten Grenze' in g)
    ak, g, z = _le({'n_bezug': 1}, 900.0, 71.0, a0, True, 800, t0, {'w': 4100.0, 'soc': 60.0, 'modus': 'Discharge Allowed', 'deckel_w': 4200.0, 'sperre_art': 'deckel 4200 W (frei ...)'})
    chk('v3.1: BYD am Auto-Deckel + Bezug -> Start', ak and 'Deckel' in g)
    ak, g, z = _le({'n_bezug': 5}, 900.0, 71.0, a0, True, 800, t0, {'w': None, 'soc': 60.0, 'modus': 'Discharge Allowed'})
    chk('v3.1: BYD unlesbar -> kein Start', not ak)
    zz = dict(_le({'n_bezug': 1}, 900.0, 71.0, a0, True, 800, t0, LIM)[2])
    for k in range(3):
        ak, g, zz = _le(zz, 20.0, 70.0, a0, True, 800, t0 + 60 * (k + 3), FREI)
    chk('v3.1: Hausakku hat 3 min wieder Luft, 5 min Lauf -> aus', not ak and 'Luft' in g)
    # v3.2 LIVE_V3: Entlade-Grenze des Verteilers (Z4B) als Fenster am Gen24
    GR = {'w': 1180.0, 'soc': 40.0, 'modus': 'Discharge Allowed', 'wuerde': 'TOU DISCHARGE_MAX Power=1200 (Auto-Deckel) bis 21:20 (Revert 20 min)', 'revert_min': 20, 'alter_min': 4.0}   # v3.5: Fenster-Regel am Auto-Deckel
    ak, g, z = _le({'n_bezug': 1}, 600.0, 71.0, a0, True, 800, t0, GR)
    chk('v3.2: Verteiler-Grenze 1200 W am Gen24, BYD liefert 1180, Bezug -> Start', ak and 'Fenster 1200' in g)
    chk('v3.2: dasselbe Fenster, Lauf 30 min alt (Fenster verfallen) -> kein Start', not _le({'n_bezug': 1}, 600.0, 71.0, a0, True, 800, t0, dict(GR, alter_min=30.0))[0])
    chk('v3.2: Fenster, aber BYD weit darunter (Luft) -> kein Start', not _le({'n_bezug': 1}, 600.0, 71.0, a0, True, 800, t0, dict(GR, w=100.0))[0])
    # v3.5 PREIS_HALT_V1: der Fall 09.10. 16:04 -- Verteiler haelt (GRENZE 0 W), Hohe Last zieht 4,3 kW Netz
    GV = dict(GR, w=0.0, wuerde='TOU DISCHARGE_MAX Power=0 (Verteiler) bis 16:22 (Revert 20 min)')
    ak, g, _z = _le({'n_bezug': 1}, 4281.0, 32.0, a0, True, 800, t0, GV)
    chk('v3.5: 09.10. 16:04 -- BYD haelt fuer teurere Viertel (Verteiler 0 W), 4,3 kW Netz -> kein Start', not ak and _z['n_bezug'] == 0 and 'teurere' in g)
    ak, g, _z = _le({'n_bezug': 1}, 600.0, 71.0, a0, True, 800, t0, dict(GR, wuerde=GR['wuerde'].replace('Auto-Deckel', 'Verteiler')))
    chk('v3.5: Teilhalten (Verteiler 1200 W, BYD liefert 1180) -> kein Start (der Plan legt die Delta 2 in die teuersten Viertel)', not ak)
    ak, g, _z = _le({'aktiv': True, 'seit': t0 - 600, 'soc_start': 80.0, 'budget': 0.7, 'n_bezug': 3}, 2000.0, 79.0, a0, True, 800, t0, GV)
    chk('v3.5: Live laeuft (BYD war am Maximum), dann haelt der Verteiler -> Live gibt ab', not ak and 'haelt mit' in g)
    chk('v3.22: Regel PREIS_HALT fest -- kein Schalter im Modul, nicht unter MM_SCHALTER', 'PREIS_HALT' not in globals() and 'PREIS_HALT' not in MM_SCHALTER)   # SCHALTER_FEST_EF_V1
    # v3.7 NETZLADEN_HALT_V1: nachts, Akku an der harten Grenze, der Plan laedt aus dem Netz
    NL = {'w': -4500.0, 'soc': 5.5, 'modus': 'Discharge Allowed', 'wuerde': 'TOU CHARGE_MIN 4500 W (Netz 1.10 kWh zu 25.0 ct) bis 02:15 (Netzladung)', 'revert_min': 20, 'alter_min': 3.0}
    ak, g, _z = _le({'n_bezug': 1}, 4900.0, 71.0, a0, True, 800, t0, dict(NL, w=0.0))
    chk('v3.7: Netzladung (CHARGE_MIN, 3 min alt, BYD im Anlauf 0 W) + Bezug an der harten Grenze -> kein Start', not ak and _z['n_bezug'] == 0 and 'aus dem Netz' in g)
    ak, g, _z = _le({'aktiv': True, 'seit': t0 - 600, 'soc_start': 80.0, 'budget': 0.7, 'n_bezug': 3}, 4900.0, 79.0, a0, True, 800, t0, NL)
    chk('v3.7: Live laeuft, dann beginnt die Netzladung -> Live gibt ab', not ak and 'aus dem Netz' in g)
    ak, g, _z = _le({'n_bezug': 1}, 900.0, 71.0, a0, True, 800, t0, dict(NL, w=0.0, alter_min=30.0))
    chk('v3.7: CHARGE_MIN, aber Lauf 30 min alt (Fenster verfallen) -> wie bisher harte Grenze -> Start', ak and 'harten Grenze' in g)
    globals()['NETZLADEN_HALT'] = False
    ak, g, _z = _le({'n_bezug': 1}, 900.0, 71.0, a0, True, 800, t0, dict(NL, w=0.0))
    globals()['NETZLADEN_HALT'] = True
    chk('v3.7: Rueckweg NETZLADEN_HALT = False -> Start wie v3.6 (harte Grenze; der Mutant beisst)', ak and 'harten Grenze' in g)
    # v3.4 SCHREIBFEHLER_V1 (Review R-03): Befund aus beiden Schreib-Texten (gebaut mit _text_nachlese), Zaehler wie byd_manager v1.8
    _SUP = VERT_AUFTRAG['supply']
    _ok_m = 'ja->%s (%s)' % (_SUP, _text_nachlese(True, _SUP, 1))
    _ok3 = 'ja->%s (%s)' % (FAILSAFE, _text_nachlese(True, FAILSAFE, 3))
    _ab_m = 'ja->%s (%s)' % (_SUP, _text_nachlese(False, FAILSAFE, 3))
    _ab_l = 'ja->%d (%s)' % (100.0, _text_nachlese(False, '70', 3))
    chk('v3.4: ok / ok nach Versuch / deckt sich / kein Soll / offline / schatten -> kein Befund',
        schreibbefund(_ok_m, 'nein (deckt sich)') == '' and schreibbefund(_ok3, 'ja->70 (ok)') == ''
        and schreibbefund('nein (deckt sich)', 'nein (kein Soll)') == '' and schreibbefund('nein (deckt sich)', 'nein (offline)') == ''
        and schreibbefund('schatten', 'schatten') == '' and schreibbefund('', None) == '')
    chk('v3.4: Modus FEHLER -> Befund', schreibbefund('FEHLER:HTTP Error 500', 'nein (deckt sich)') == 'Modus: FEHLER:HTTP Error 500')
    chk('v3.4: Ladegrenze FEHLER allein -> Befund', schreibbefund('nein (deckt sich)', 'FEHLER:HTTP Error 401') == 'Ladegrenze: FEHLER:HTTP Error 401')
    chk('v3.4: Nachlese-ABWEICHUNG Modus -> Befund', schreibbefund(_ab_m, 'nein (deckt sich)') == 'Modus: ' + _ab_m)
    chk('v3.4: Nachlese-ABWEICHUNG Ladegrenze allein -> Befund', schreibbefund('nein (deckt sich)', _ab_l) == 'Ladegrenze: ja->100 (ABWEICHUNG: 70)')
    chk('v3.4: Abweichung, Modus-Ziel nicht unter den Optionen (nein) -> Befund', schreibbefund('nein', 'nein (deckt sich)').startswith('Modus: nein (Ziel'))
    chk('v3.4: beide -> beide im Text', schreibbefund('FEHLER:x', _ab_l) == 'Modus: FEHLER:x . Ladegrenze: ' + _ab_l)
    import tempfile as _tf34, shutil as _sh34
    _d34 = _tf34.mkdtemp(); _p34 = os.path.join(_d34, 'schreibfehler.json')
    try:
        _r = [schreibfehler_folge(_p34, b_, schreibbefund(g_, l_), j + dt.timedelta(minutes=15 * i_))[0] for i_, (b_, g_, l_) in enumerate(
            [('scharf', _ok_m, 'nein (deckt sich)'), ('scharf', 'FEHLER:HTTP Error 500', 'nein (deckt sich)'), ('schatten', 'schatten', 'schatten'),
             ('scharf', 'nein (deckt sich)', _ab_l), ('scharf', 'nein (deckt sich)', 'nein (kein Soll)')])]
        chk('v3.4 Schreibfehler: ok 0 -> Modus FEHLER 1 -> Schatten haelt 1 -> Ladegrenze ABWEICHUNG 2 -> ok 0', _r == [0, 1, 1, 2, 0])
        schreibfehler_folge(_p34, 'scharf', 'Ladegrenze: FEHLER:y', j)
        _f, _l, _s = schreibfehler_folge(_p34, 'scharf', 'Modus: FEHLER:z', j + dt.timedelta(minutes=15))
        chk('v3.4 Schreibfehler: seit = erster Fehler der Folge (Format wie byd, [11:16] = HH:MM), letzter = juengster Befund',
            _f == 2 and _l == 'Modus: FEHLER:z' and _s == j.isoformat(timespec='seconds') and _s[11:16] == '21:00')
        _vor = open(_p34).read()
        chk('v3.4 Schreibfehler: nicht scharf -> Stand bleibt, auch mit Befund; Datei unberuehrt',
            schreibfehler_folge(_p34, 'schatten', 'Modus: FEHLER:w', j + dt.timedelta(minutes=30)) == (2, 'Modus: FEHLER:z', _s) and open(_p34).read() == _vor)
        chk('v3.4 Schreibfehler: scharf ohne Befund -> 0, seit leer, letzter bleibt stehen (wie byd)',
            schreibfehler_folge(_p34, 'scharf', '', j + dt.timedelta(minutes=45)) == (0, 'Modus: FEHLER:z', None))
        _lang = schreibbefund('FEHLER:' + 'x' * 300, '')
        chk('v3.4 Schreibfehler: letzter auf 160 Zeichen gekuerzt (wie byd)', len(_lang) > 160 and schreibfehler_folge(_p34, 'scharf', _lang, j)[1] == _lang[:160])
        _r = []
        for _kaputt in ('kaputt', '[]', '{"folge": "x"}', ''):
            open(_p34, 'w').write(_kaputt)
            try:
                _r.append(schreibfehler_folge(_p34, 'scharf', 'Modus: FEHLER:x', j))
            except Exception as _ex:
                _r.append(('Ausnahme', str(_ex)))
        chk('v3.4 Schreibfehler: kaputte Zustandsdatei -> neu ab 0, kein Absturz', _r == [(1, 'Modus: FEHLER:x', j.isoformat(timespec='seconds'))] * 4)
        os.remove(_p34)
        chk('v3.4 Schreibfehler: Zustandsdatei fehlt -> 0; nicht scharf legt keine an',
            schreibfehler_folge(_p34, 'schatten', 'Modus: FEHLER:x', j) == (0, '-', None) and not os.path.exists(_p34))
    finally:
        _sh34.rmtree(_d34, ignore_errors=True)
    # v3.8 D2_LEISTUNG_V1 -- rein
    chk('v3.8: pw_stufe 480 -> 400 . 99 -> None . 1200 -> 800 . 800 -> 800 . x -> None . nan -> None',
        pw_stufe(480) == 400.0 and pw_stufe(99) is None and pw_stufe(1200) == 800.0 and pw_stufe(800) == 800.0 and pw_stufe('x') is None and pw_stufe(float('nan')) is None)
    _a38 = {'delta2': {'leistung_w': 300.0}}
    chk('v3.8: leistung_soll -- Live / speichern / ohne Plan / Plan 300 / Plan 50 / Plan kaputt',
        leistung_soll(VERT_AUFTRAG['supply'], 'verteiler', _a38, True)[0] is None
        and leistung_soll(VERT_AUFTRAG['storage'], 'verteiler', _a38, False)[0] == 800.0
        and leistung_soll(VERT_AUFTRAG['supply'], 'empfehlung', _a38, False)[0] == 800.0
        and leistung_soll(VERT_AUFTRAG['supply'], 'verteiler', _a38, False)[0] == 300.0
        and leistung_soll(VERT_AUFTRAG['supply'], 'verteiler', {'delta2': {'leistung_w': 50.0}}, False)[0] == 800.0
        and leistung_soll(VERT_AUFTRAG['supply'], 'verteiler', {'delta2': 'kaputt'}, False)[0] == 800.0)
    chk('v3.8: live_frei_kwh mit plan_kwh 0,2 -> 0,4 frei; ohne plan_kwh wie v3.7 (6 Viertel x 800 W = 1,2 -> 0)',
        abs(live_frei_kwh({'delta2': {'frei_kwh': 0.6, 'plan_kwh': 0.2, 'viertel': ['x'] * 6}}, 800.0)[0] - 0.4) < 1e-9
        and live_frei_kwh({'delta2': {'frei_kwh': 0.6, 'viertel': ['x'] * 6}}, 800.0)[0] == 0.0)
    # v3.11 VIERTEL_AUFTRAG_V1 -- rein, feste Uhr: Lauf 21:01:30, Plan von 20:51 (naechstes = 21:00)
    j11 = dt.datetime(2026, 11, 5, 21, 1, 30).astimezone(); q11 = j11.replace(minute=0, second=0)
    def v11(auf='storage', n_auf='supply', n_t=None, n_lw=300.0, roh=None):
        d_ = {'auftrag': auf, 'leistung_w': None, 'frei_kwh': 0.6, 'plan_kwh': 0.2}
        if roh is not None:
            d_['naechstes'] = roh
        elif n_auf is not None:
            d_['naechstes'] = dict({'t': n_t or q11.isoformat(timespec='minutes'), 'auftrag': n_auf}, **({'leistung_w': n_lw} if n_lw is not None else {}))
        return {'attributes': {'stand': (j11 - dt.timedelta(minutes=10)).isoformat(), 'status': 'OK', 'delta2_status': 'OK', 'delta2': d_}}
    _z11 = ziel_aus_verteiler(v11(), j11)
    chk('v3.11: Plan von :51 speichert, naechstes (21:00) liefert -> um 21:01 liefern, Grund nennt das Viertel', _z11 == (VERT_AUFTRAG['supply'], 'verteiler=supply (Viertel 21:00)'))
    chk('v3.11: naechstes ist das Viertel danach (Plan vom laufenden Viertel) -> auftrag wie v3.10',
        ziel_aus_verteiler(v11(n_t=(q11 + dt.timedelta(minutes=15)).isoformat(timespec='minutes')), j11) == (VERT_AUFTRAG['storage'], 'verteiler=storage'))
    chk('v3.11: ohne naechstes (Verteiler V97) -> wie v3.10', ziel_aus_verteiler(v11(n_auf=None), j11) == (VERT_AUFTRAG['storage'], 'verteiler=storage'))
    chk('v3.11: naechstes kaputt (Auftrag, Zeit, Typ, None) -> wie v3.10, wirft nicht',
        all(ziel_aus_verteiler(x_, j11) == (VERT_AUFTRAG['storage'], 'verteiler=storage')
            for x_ in (v11(n_auf='quatsch'), v11(n_t='gestern'), v11(roh='kaputt'), v11(roh={'t': None, 'auftrag': 'supply'}), v11(roh=[1, 2]))))
    chk('v3.11: dasselbe Viertel in UTC geschrieben -> zaehlt', ziel_aus_verteiler(v11(n_t=q11.astimezone(dt.timezone.utc).isoformat()), j11)[0] == VERT_AUFTRAG['supply'])
    chk('v3.11: naechstes speichert, Plan liefert jetzt -> um 21:01 speichern', ziel_aus_verteiler(v11(auf='supply', n_auf='storage'), j11)[0] == VERT_AUFTRAG['storage'])
    _a11 = v11()['attributes']
    chk('v3.11: Leistung des laufenden Viertels 300 W; ohne Uhr wie v3.10 (Plan ohne Leistung -> 800)',
        leistung_soll(VERT_AUFTRAG['supply'], 'verteiler', _a11, False, j11) == (300.0, 'verteiler=300 W')
        and leistung_soll(VERT_AUFTRAG['supply'], 'verteiler', _a11, False)[0] == 800.0)
    chk('v3.11: Live -- naechstes liefert im laufenden Viertel -> Plan liefert ohnehin; liefert erst danach -> frei - plan',
        live_frei_kwh(_a11, 800.0, j11) == (0.0, 'Plan liefert ohnehin')
        and abs(live_frei_kwh(v11(n_t=(q11 + dt.timedelta(minutes=15)).isoformat(timespec='minutes'))['attributes'], 800.0, j11)[0] - 0.4) < 1e-9
        and abs(live_frei_kwh(v11(auf='supply', n_auf='storage')['attributes'], 800.0, j11)[0] - 0.4) < 1e-9)
    _byd11 = {'w': 0.0, 'soc': 5.5, 'modus': 'Discharge Allowed'}
    _l11 = live_entscheid({'n_bezug': 1}, 480.0, 64.0, _a11, True, 800.0, j11.timestamp(), _byd11)
    _l11b = live_entscheid({'n_bezug': 1}, 480.0, 64.0, v11(n_t=(q11 + dt.timedelta(minutes=15)).isoformat(timespec='minutes'))['attributes'], True, 800.0, j11.timestamp(), _byd11)
    chk('v3.11: live_entscheid nimmt das Viertel seines Laufs -- liefert der Plan jetzt, startet Live nicht; sonst Budget 0,4',
        _l11[0] is False and 'Plan liefert ohnehin' in _l11[1] and _l11b[0] is True and abs(_l11b[2]['budget'] - 0.4) < 1e-9)
    chk('v3.12: VIERTEL_AUFTRAG fest (kein Schalter mehr)', 'VIERTEL_AUFTRAG' not in globals())
    chk('v3.8: schreibbefund kennt die Leistung', schreibbefund('nein (deckt sich)', 'nein (deckt sich)', 'ja->300 (ABWEICHUNG: 800)') == 'Leistung: ja->300 (ABWEICHUNG: 800)'
        and schreibbefund('nein (deckt sich)', '', 'schatten') == '')
    # v3.4: main() von Ende zu Ende -- HA und MQTT sind Attrappen, alle Pfade unter DIR zeigen in ein Temp-Verzeichnis (Verdrahtung + Rueckweg)
    import types as _ty34, io as _io34, contextlib as _cx34
    _k33 = ['empfehlung', 'ist_modus', 'abweichung', 'geschrieben', 'grund', 'quelle', 'warum', 'ladegrenze_ist', 'ladegrenze_soll',
            'ladegrenze_geschrieben', 'live_aktiv', 'live_grund', 'live_schatten', 'lauf']   # die Attribute von v3.3, in dieser Reihenfolge
    _d0 = DIR
    _pf34 = {k_: v_ for k_, v_ in globals().items() if k_ == 'DIR' or (isinstance(v_, str) and v_.startswith(_d0 + os.sep))}
    _alt34 = dict(_pf34, SCHREIBFEHLER=SCHREIBFEHLER, CRON=CRON, creds=creds, LEISTUNG=LEISTUNG)
    _argv34, _sl34, _api34 = sys.argv, time.sleep, api
    _mod34 = {k_: sys.modules.get(k_) for k_ in ('paho', 'paho.mqtt', 'paho.mqtt.client')}
    _e = _tf34.mkdtemp(); _pub, _ha, _calls = [], {}, []   # v3.8: _calls = Reihenfolge der Schreibvorgaenge
    class _Cl(object):   # MQTT-Attrappe: merkt sich nur, was publiziert wuerde
        def __init__(self, *a, **k): pass
        def __getattr__(self, n): return lambda *a, **k: None
        def publish(self, topic, payload, retain=False): _pub.append((topic, payload))
    def _ha_api(E_, p, payload=None):   # HA-Attrappe: Zustaende aus _ha; ein Schreiben wirft oder wirkt je nach Szenario
        if payload is not None:
            k_ = 'm' if p.endswith('/select/select_option') else ('p' if payload.get('entity_id') == D2_PW else 'l')   # v3.8
            _calls.append((k_, payload.get('option', payload.get('value'))))
            if _ha.get(k_ + '_wirft'):
                raise RuntimeError(_ha[k_ + '_wirft'])
            if _ha.get(k_ + '_nimmt', True):
                _ha.update(ist=payload['option']) if k_ == 'm' else (_ha.update(pw=str(payload['value'])) if k_ == 'p' else _ha.update(lg=str(payload['value'])))
            return []
        jt = dt.datetime.now().astimezone()
        _d2 = {'auftrag': _ha.get('auf', 'supply'), 'ladegrenze': 100}
        _d2.update(_ha.get('d2x', {}))   # v3.8: leistung_w, frei_kwh, plan_kwh
        _st = [{'entity_id': SEL, 'state': _ha['ist'], 'attributes': {'options': _ha.get('opt', [FAILSAFE, _SUP])}},
                {'entity_id': EMP, 'state': 'laden', 'attributes': {'grund': 'Stub'}}, {'entity_id': STATUS, 'state': 'online'},
                {'entity_id': LADEGRENZE, 'state': _ha['lg']}, {'entity_id': D2_PW, 'state': _ha.get('pw', '800.0')},
                {'entity_id': VERT, 'state': 'OK', 'attributes': {'stand': (jt - dt.timedelta(minutes=5)).isoformat(), 'status': 'OK',
                 'delta2_status': 'OK', 'delta2': _d2, 'auto_frei': {'auto_hart_pct': 5.0}}}] + _ha.get('extra', [])
        if p.startswith('/api/states/'):   # v3.8: der Live-Lauf liest einzeln
            return next((x_ for x_ in _st if x_['entity_id'] == p[len('/api/states/'):]), {})
        if True:
            return _st
        return [{'entity_id': SEL, 'state': _ha['ist'], 'attributes': {'options': _ha.get('opt', [FAILSAFE, _SUP])}},
                {'entity_id': EMP, 'state': 'laden', 'attributes': {'grund': 'Stub'}}, {'entity_id': STATUS, 'state': 'online'},
                {'entity_id': LADEGRENZE, 'state': _ha['lg']},
                {'entity_id': VERT, 'state': 'OK', 'attributes': {'stand': (jt - dt.timedelta(minutes=5)).isoformat(), 'status': 'OK',
                 'delta2_status': 'OK', 'delta2': {'auftrag': 'supply', 'ladegrenze': 100}}}]
    def _lauf(scharf=True, **ha):   # ein 15-min-Lauf -> (publizierte Attribute, Ausgabe)
        _ha.clear(); _ha.update(ist=FAILSAFE, lg='100'); _ha.update(ha); del _pub[:]
        sys.argv = ['ecoflow_ost_manager.py'] + (['--scharf'] if scharf else [])
        _o = _io34.StringIO()
        with _cx34.redirect_stdout(_o):
            main()
        return json.loads([p_ for t_, p_ in _pub if t_ == 'ecoflow_ost_manager/attr'][-1]), _o.getvalue()
    try:
        _m3 = _ty34.ModuleType('paho.mqtt.client'); _m3.Client = _Cl; _m3.CallbackAPIVersion = _ty34.SimpleNamespace(VERSION2=2)
        _m2 = _ty34.ModuleType('paho.mqtt'); _m2.client = _m3; _m1 = _ty34.ModuleType('paho'); _m1.mqtt = _m2
        sys.modules.update({'paho': _m1, 'paho.mqtt': _m2, 'paho.mqtt.client': _m3})
        globals().update({k_: _e + v_[len(_d0):] for k_, v_ in _pf34.items()})
        globals().update(SCHREIBFEHLER=True, LEISTUNG=False, CRON=False, creds=lambda: {'HASS_URL': 'http://stub.invalid', 'HASS_TOKEN': '-',
                                                                        'MQTT_USER': 'stub', 'MQTT_HOST': 'stub.invalid', 'MQTT_PORT': '1'})
        api, time.sleep = _ha_api, (lambda s: None)
        if not (DIR == _e and all(globals()[k_].startswith(_e) for k_ in _pf34)):
            raise RuntimeError('Pfade nicht umgelenkt')
        for _fn in ('SCHARF_OK', 'VERTEILER_OK', 'LADEGRENZE_OK'):
            open(os.path.join(_e, _fn), 'w').close()
        _sf = os.path.join(_e, 'schreibfehler.json')
        _a = [_lauf()[0], _lauf(m_wirft='HTTP Error 500: Stub')[0]]
        _vor = open(_sf).read()
        _a.append(_lauf(False, m_wirft='HTTP Error 500: Stub')[0])
        _nach = open(_sf).read()
        _a += [_lauf(ist=_SUP, lg='70', l_nimmt=False)[0], _lauf(ist=_SUP)[0]]
        chk('v3.4 main(): ok 0 -> Modus FEHLER 1 -> Schatten haelt 1 -> Ladegrenze ABWEICHUNG 2 -> ok 0',
            [x_['schreibfehler_folge'] for x_ in _a] == [0, 1, 1, 2, 0])
        chk('v3.4 main(): Befund aus geschrieben (FEHLER) und ladegrenze_geschrieben (ABWEICHUNG)',
            _a[1]['geschrieben'] == 'FEHLER:HTTP Error 500: Stub' and _a[1]['schreibfehler_letzter'] == 'Modus: FEHLER:HTTP Error 500: Stub'
            and _a[3]['ladegrenze_geschrieben'] == 'ja->100 (ABWEICHUNG: 70)' and _a[3]['schreibfehler_letzter'] == 'Ladegrenze: ja->100 (ABWEICHUNG: 70)')
        _s = str(_a[1]['schreibfehler_seit'])
        chk('v3.4 main(): seit = erster Fehler der Folge (mit Offset), nach ok leer; der Schatten-Lauf schreibt die Datei nicht',
            _a[2]['schreibfehler_seit'] == _a[3]['schreibfehler_seit'] == _s and len(_s) == 25 and _s[10] == 'T' and _s[13] == _s[16] == ':'
            and _s[19] in '+-' and _a[4]['schreibfehler_seit'] is None and _a[0]['schreibfehler_letzter'] == '-' and _vor == _nach)
        _b = [_lauf(ist=_SUP, lg='70', l_wirft='HTTP Error 401: Stub')[0], _lauf(m_nimmt=False)[0], _lauf(opt=[])[0], _lauf(m_wirft='y' * 300)[0]]
        chk('v3.4 main(): Ladegrenze FEHLER allein 1 -> Modus-Nachlese ABWEICHUNG 2 -> Ziel nicht waehlbar 3 -> langer FEHLER 4 (160 Zeichen)',
            [x_['schreibfehler_folge'] for x_ in _b] == [1, 2, 3, 4] and _b[0]['schreibfehler_letzter'] == 'Ladegrenze: FEHLER:HTTP Error 401: Stub'
            and _b[1]['schreibfehler_letzter'] == 'Modus: ja->%s (ABWEICHUNG: %s)' % (_SUP, FAILSAFE) and _b[2]['geschrieben'] == 'nein'
            and _b[2]['schreibfehler_letzter'].startswith('Modus: nein (Ziel') and len(_b[3]['schreibfehler_letzter']) == 160)
        open(_sf, 'w').write('{kaputt')
        chk('v3.4 main(): kaputte Zustandsdatei -> neu ab 0 (hier 1), kein Absturz', _lauf(m_wirft='z')[0]['schreibfehler_folge'] == 1)
        os.remove(_sf); globals()['SCHREIBFEHLER'] = False
        _af, _of = _lauf(m_wirft='HTTP Error 500: Stub'); _ohne = not os.path.exists(_sf)
        globals()['SCHREIBFEHLER'] = True
        _at, _ot = _lauf(m_wirft='HTTP Error 500: Stub')
        _csv = [list(csv.reader(open(os.path.join(_e, n_)))) for n_ in ('log.csv', 'ladegrenze.csv')]
        chk('v3.4 Rueckweg SCHREIBFEHLER = False: Attribute wie v3.3 (Namen, Reihenfolge), keine Zustandsdatei, keine Ausgabezeile',
            list(_af) == _k33 and _ohne and 'Schreibfehler' not in _of
            and list(_at) == _k33[:-1] + ['schreibfehler_folge', 'schreibfehler_letzter', 'schreibfehler_seit', 'lauf'])
        chk('v3.4 Rueckweg: dieselben Werte, dieselbe Ausgabe, dieselben CSV-Zeilen wie mit Zaehler (ohne Zeitstempel); CSV-Koepfe wie v3.3',
            {k_: v_ for k_, v_ in _af.items() if k_ != 'lauf'} == {k_: v_ for k_, v_ in _at.items() if k_ in _k33[:-1]}
            and _of.splitlines()[1:] == [z_ for z_ in _ot.splitlines()[1:] if not z_.startswith('Schreibfehler:')]
            and len(_ot.splitlines()) == len(_of.splitlines()) + 1 and all(t_[-1][1:] == t_[-2][1:] for t_ in _csv)
            and _csv[0][0] == ['ts', 'empfehlung', 'grund', 'ist_modus', 'ziel_modus', 'abweichung', 'geschrieben']
            and _csv[1][0] == ['ts', 'ist', 'soll', 'geschrieben', 'grund'])
        # ---------------- v3.8 D2_LEISTUNG_V1 von Ende zu Ende ----------------
        globals()['LEISTUNG'] = True
        open(os.path.join(_e, 'LEISTUNG_OK'), 'w').close()
        def _l38(**ha):
            del _calls[:]; a_, o_ = _lauf(**ha); return a_, o_, list(_calls)
        os.path.exists(_sf) and os.remove(_sf)   # v3.8: eigener Zaehlerstand
        _r1 = _l38(ist=FAILSAFE, pw='800.0', d2x={'leistung_w': 300.0})
        chk('v3.8: liefern nach Plan 300 W -> erst Leistung 300, dann Modus liefern; Attribute nennen es',
            _r1[2] == [('p', 300.0), ('m', _SUP)] and _r1[0]['leistung_soll'] == 300.0 and _r1[0]['leistung_geschrieben'] == 'ja->300 (ok)'
            and _r1[0]['schreibfehler_folge'] == 0 and 'Leistung:   ist 800.0 . soll 300.0' in _r1[1])
        _r2 = _l38(ist=_SUP, pw='300.0', auf='storage')
        chk('v3.8: speichern -> erst der Modus, dann 800 W zurueck', _r2[2] == [('m', FAILSAFE), ('p', 800.0)] and _r2[0]['leistung_soll'] == 800.0)
        _r3 = _l38(ist=_SUP, pw='800.0')
        chk('v3.8: liefern, Plan ohne Leistung -> 800 W (wie v3.7), deckt sich, kein Schreiben', _r3[2] == [] and _r3[0]['leistung_geschrieben'] == 'nein (deckt sich)'
            and _r3[0]['leistung_soll'] == 800.0)
        _r4 = _l38(ist=_SUP, pw='800.0', d2x={'leistung_w': 400.0}, p_wirft='HTTP Error 500: Stub')
        chk('v3.8: Leistung FEHLER -> Schreibfehler-Zaehler 1, Befund nennt die Leistung', _r4[0]['schreibfehler_folge'] == 1
            and _r4[0]['schreibfehler_letzter'] == 'Leistung: FEHLER:HTTP Error 500: Stub')
        _r4b = _l38(ist=_SUP, pw='800.0', d2x={'leistung_w': 450.0})
        chk('v3.8: 450 W im Plan -> 400 (abgerundet, nie ueber der Last); Zaehler wieder 0', _r4b[2] == [('p', 400.0)] and _r4b[0]['schreibfehler_folge'] == 0)
        for _v11 in range(2):   # v3.11 VIERTEL_AUFTRAG_V1 von Ende zu Ende; eine Viertelgrenze mitten im Lauf -> einmal neu
            _q0 = dt.datetime.now().astimezone(); _q0 = _q0.replace(minute=_q0.minute - _q0.minute % 15, second=0, microsecond=0)
            _r11 = _l38(ist=FAILSAFE, pw='800.0', auf='storage', d2x={'naechstes': {'t': _q0.isoformat(timespec='minutes'), 'auftrag': 'supply', 'leistung_w': 300.0}})
            _r11b = _l38(ist=FAILSAFE, pw='800.0', auf='storage', d2x={'naechstes': {'t': (_q0 + dt.timedelta(minutes=15)).isoformat(timespec='minutes'), 'auftrag': 'supply', 'leistung_w': 300.0}})
            _q1 = dt.datetime.now().astimezone(); _q1 = _q1.replace(minute=_q1.minute - _q1.minute % 15, second=0, microsecond=0)
            if _q1 == _q0:
                break
        chk('v3.11 main(): Plan speichert, naechstes = laufendes Viertel liefert 300 W -> erst Leistung 300, dann liefern; warum nennt das Viertel',
            _r11[2] == [('p', 300.0), ('m', _SUP)] and _r11[0]['leistung_soll'] == 300.0 and _r11[0]['warum'] == 'verteiler=supply (Viertel %s)' % _q0.strftime('%H:%M')
            and str(_r11[0]['grund']).startswith('[Verteiler] Viertel %s: liefern (Auftrag aus dem Plan' % _q0.strftime('%H:%M')))
        chk('v3.11 main(): naechstes ist erst das Viertel danach -> bleibt speichern, nichts geschrieben, grund wie v3.10', _r11b[2] == [] and _r11b[0]['warum'] == 'verteiler=storage'
            and str(_r11b[0]['grund']).startswith('[Verteiler]') and 'dieses Viertel' not in str(_r11b[0]['grund']))
        os.remove(os.path.join(_e, 'LEISTUNG_OK'))
        _r5 = _l38(ist=_SUP, pw='800.0', d2x={'leistung_w': 300.0})
        chk('v3.8: ohne LEISTUNG_OK -> Schatten, kein Schreiben der Leistung', _r5[2] == [] and _r5[0]['leistung_geschrieben'] == 'schatten'
            and '(LEISTUNG_OK fehlt)' in _r5[1])
        _csv38 = list(csv.reader(open(os.path.join(_e, 'leistung.csv'))))
        chk('v3.8: leistung.csv mit Kopf und je Lauf einer Zeile', _csv38[0] == ['ts', 'ist', 'soll', 'geschrieben', 'grund'] and len(_csv38) == 7 + 2 * (_v11 + 1))
        globals()['LEISTUNG'] = False
        _r6 = _l38(ist=FAILSAFE, pw='800.0', d2x={'leistung_w': 300.0})
        chk('v3.8 Rueckweg LEISTUNG = False: keine Leistungs-Attribute, kein Schreiben der Leistung, keine Ausgabezeile',
            not any(k_.startswith('leistung') for k_ in _r6[0]) and ('p', 300.0) not in _r6[2] and 'Leistung:   ist' not in _r6[1])
        globals()['LEISTUNG'] = True
        # Live von Ende zu Ende: BYD an der harten Grenze, 480 W Netz in der 2. Minute -> 400 W, dann liefern
        open(os.path.join(_e, 'LEISTUNG_OK'), 'w').close(); open(os.path.join(_e, 'LIVE_OK'), 'w').close()
        _ex = [{'entity_id': NETZ, 'state': '480'}, {'entity_id': D2_SOC, 'state': '64'}, {'entity_id': BYD_W, 'state': '0'},
               {'entity_id': BYD_SOC, 'state': '5.5'}, {'entity_id': BYD_MOD, 'state': 'Discharge Allowed', 'attributes': {}}]
        def _live38(**ha):
            _ha.clear(); _ha.update(ist=FAILSAFE, lg='100', pw='800.0', auf='storage', d2x={'frei_kwh': 0.6, 'plan_kwh': 0.2, 'viertel': ['x'] * 6},
                                    extra=_ex); _ha.update(ha); del _calls[:]
            json.dump({'n_bezug': 1, 'aktiv': False}, open(os.path.join(_e, 'live.json'), 'w'))
            sys.argv = ['ecoflow_ost_manager.py', '--scharf', '--live']
            _o = _io34.StringIO()
            with _cx34.redirect_stdout(_o):
                live_lauf()
            return json.load(open(os.path.join(_e, 'live.json'))), list(_calls), list(csv.reader(open(os.path.join(_e, 'live.csv'))))[-1]
        _L1 = _live38()
        chk('v3.8 Live: Start an der harten Grenze -> erst Leistung 400 (480 W Netz abgerundet), dann liefern; Budget = frei - plan_kwh',
            _L1[0]['aktiv'] and _L1[1] == [('p', 400.0), ('m', _SUP)] and _L1[0]['leistung_w'] == 400.0 and abs(_L1[0]['budget'] - 0.4) < 1e-9
            and 'Leistung 400.0 W: ja->400 (ok)' in _L1[2][4])
        _L2 = _live38(pw='400.0')
        chk('v3.8 Live: Leistung steht schon -> nur der Modus', _L2[1] == [('m', _SUP)] and 'Leistung 400.0 W: nein (deckt sich)' in _L2[2][4])
        os.remove(os.path.join(_e, 'LEISTUNG_OK'))
        _L3 = _live38()
        chk('v3.8 Live ohne LEISTUNG_OK: Modus wie v3.7, Leistung nur im Schatten', _L3[1] == [('m', _SUP)] and 'schatten' in _L3[2][4])
        globals()['LEISTUNG'] = False
        _L4 = _live38()
        chk('v3.8 Live Rueckweg LEISTUNG = False: wie v3.7 (nur Modus, Budget frei - Viertel x 800 W / 4 = 0)', _L4[1] == [] and not _L4[0]['aktiv']
            and 'nichts frei' in _L4[0]['grund'])
        globals()['LEISTUNG'] = True
    except Exception as _ex34:
        chk('v3.4 main() von Ende zu Ende: Ausnahme %s: %s' % (type(_ex34).__name__, _ex34), False)
    finally:
        globals().update(_alt34); api = _api34; sys.argv, time.sleep = _argv34, _sl34
        for k_, m_ in _mod34.items():
            if m_ is None:
                sys.modules.pop(k_, None)
            else:
                sys.modules[k_] = m_
        _sh34.rmtree(_e, ignore_errors=True)
    # --- FENSTER_LESER_V1 (v3.10): aus dem Feld dieselbe Grenze wie v3.9 aus dem Text; ohne Feld der Text ---
    import itertools as _it
    _paare = [('TOU DISCHARGE_MAX Power=1200 (Auto-Deckel) bis 21:20 (Revert 20 min)', {'art': 'entlade_max', 'leistung_w': 1200, 'bis': '21:20', 'verteiler': False, 'quelle': 'Auto-Deckel'}),
              ('TOU DISCHARGE_MAX Power=0 (Verteiler) bis 16:22 (Revert 20 min)', {'art': 'entlade_max', 'leistung_w': 0, 'bis': '16:22', 'verteiler': True, 'quelle': 'Verteiler'}),
              ('TOU DISCHARGE_MAX Power=1791 (Verteiler) bis 17:20 (Revert 20 min)', {'art': 'entlade_max', 'leistung_w': 1791, 'bis': '17:20', 'verteiler': True, 'quelle': 'Verteiler'}),
              ('TOU DISCHARGE_MAX Power=0 (Auto-Sperre F1) + CHARGE_MAX 2000 W', {'art': 'entlade_max', 'leistung_w': 0, 'bis': '18:20', 'verteiler': False, 'quelle': 'Auto-Sperre F1'}),
              ('TOU DISCHARGE_MAX Power=0 bis 18:20 (Revert 20 min)', {'art': 'entlade_max', 'leistung_w': 0, 'bis': '18:20', 'verteiler': False, 'quelle': 'Avoid Discharge'}),
              ('TOU CHARGE_MIN 4500 W (Netz 1.10 kWh zu 25.0 ct) bis 02:15 (Netzladung)', {'art': 'netzladen', 'leistung_w': 4500, 'bis': '02:15', 'verteiler': True, 'quelle': 'Netzladung'}),
              ('TOU CHARGE_MAX 2700 W bis 12:35 (Revert 20 min)', {'art': 'lade_max', 'leistung_w': 2700, 'bis': '12:35', 'verteiler': False, 'quelle': 'Drossel'}),
              ('Fenster loeschen / frei (Discharge Allowed)', {'art': 'frei', 'leistung_w': None, 'bis': None, 'verteiler': False, 'quelle': None}),
              ('alle TOU-Fenster loeschen (Gen24-Normalbetrieb)', {'art': 'normal', 'leistung_w': None, 'bis': None, 'verteiler': False, 'quelle': None})]
    _n = 0; _falsch = []
    for (_t, _f), _alt, _rv, _soc, _mo, _sa, _w in _it.product(_paare, [None, 0.0, 3.0, 14.0, 18.0, 40.0, 70.0, -2.0], [20, 60, None],
                                                             [40.0, 5.5], ['Discharge Allowed', 'Avoid Discharge'],
                                                             [None, 'deckel 1500 W (Auto)'], [1180.0, 'x']):
        _b = {'w': _w, 'soc': _soc, 'modus': _mo, 'deckel_w': 1500, 'sperre_art': _sa, 'revert_min': _rv, 'alter_min': _alt}
        for _nh in (True, False):
            _alt_nh = NETZLADEN_HALT
            try:
                globals()['NETZLADEN_HALT'] = _nh
                _r_text = byd_grenze(dict(_b, wuerde=_t), 5.0)
                _r_feld = byd_grenze(dict(_b, wuerde='', fenster=_f), 5.0)
            finally:
                globals()['NETZLADEN_HALT'] = _alt_nh
            _n += 1
            if _r_text != _r_feld:
                _falsch.append((_t, _alt, _rv, _soc, _mo, _sa, _w, _nh, _r_text, _r_feld))
    chk('v3.10 FENSTER_LESER: Feld gibt in allen %d Faellen dieselbe Grenze und denselben Grund wie v3.9 aus dem Text' % _n, not _falsch)
    if _falsch:
        print('    erster Unterschied: %s' % (_falsch[0],))
    _b = {'w': 1180.0, 'soc': 40.0, 'modus': 'Discharge Allowed', 'revert_min': 20, 'alter_min': 4.0}
    chk('v3.10 FENSTER_LESER: das Feld gewinnt gegen den Text (Feld frei, Text Fenster 0 W -> frei)',
        byd_grenze(dict(_b, wuerde='TOU DISCHARGE_MAX Power=0 (Verteiler) bis 16:22', fenster=_paare[7][1]), 5.0) == (BYD_MAX_W, 'BYD frei'))
    chk('v3.10 FENSTER_LESER: ohne Feld (byd v1.11) der Text wie v3.9',
        byd_fenster(dict(_b, wuerde=_paare[1][0]))['herkunft'] == 'text' and byd_grenze(dict(_b, wuerde=_paare[1][0]), 5.0)[0] == 0.0)
    chk('v3.10 FENSTER_LESER: kaputtes Feld (Art unbekannt, Leistung Text) -> Text',
        byd_fenster(dict(_b, wuerde=_paare[0][0], fenster={'art': 'zauber'}))['herkunft'] == 'text'
        and byd_fenster(dict(_b, wuerde=_paare[0][0], fenster={'art': 'entlade_max', 'leistung_w': 'x'}))['leistung_w'] == 1200)
    chk('v3.10 FENSTER_LESER: verteiler kein bool ("true", 1) -> der Text entscheidet, nicht False',
        byd_fenster({'wuerde': _paare[1][0], 'fenster': {'art': 'entlade_max', 'leistung_w': 0, 'verteiler': 'true'}}) == {'art': 'entlade_max', 'leistung_w': 0, 'verteiler': True, 'herkunft': 'text'}
        and byd_fenster({'wuerde': _paare[1][0], 'fenster': {'art': 'entlade_max', 'leistung_w': 0, 'verteiler': 1}})['herkunft'] == 'text')
    # FENSTER_BIS_V1 (v3.15): das Ende aus fenster.bis; ohne gueltiges Feld min(60, revert_min) wie v3.14
    _fb = {'w': 1180.0, 'soc': 40.0, 'modus': 'Discharge Allowed', 'revert_min': 20, 'lauf': '2026-11-20T18:06:00+01:00'}
    _f0 = {'art': 'entlade_max', 'leistung_w': 0, 'bis': '19:06', 'verteiler': True, 'quelle': 'Verteiler'}
    chk('v3.15 FENSTER_BIS: Rest bis 19:06 nach einem Lauf um 18:06 = 60 min', fenster_rest_min(dict(_fb, fenster=_f0)) == 60.0)
    chk('v3.15 FENSTER_BIS: Lauf 45 min alt, bis in 15 min -> das Fenster haelt (v3.14: frei nach 20 min)',
        byd_grenze(dict(_fb, fenster=_f0, alter_min=45.0), 5.0)[0] == 0.0 and byd_grenze(dict(_fb, fenster=_f0, alter_min=45.0, lauf=None), 5.0) == (BYD_MAX_W, 'BYD frei'))
    chk('v3.15 FENSTER_BIS: bis erreicht -> frei, auch wenn der Lauf juenger als revert_min ist',
        byd_grenze(dict(_fb, fenster=dict(_f0, bis='18:16'), alter_min=10.0), 5.0) == (BYD_MAX_W, 'BYD frei') and byd_grenze(dict(_fb, fenster=dict(_f0, bis='18:16'), alter_min=9.0), 5.0)[0] == 0.0)
    chk('v3.15 FENSTER_BIS: ueber 60 min haelt das Fenster bis bis (Totmann 240) -- v3.14 hoechstens 60 min',
        byd_grenze(dict(_fb, fenster=dict(_f0, bis='21:00'), alter_min=90.0, revert_min=240), 5.0)[0] == 0.0)
    for _x, _txt in ((dict(_f0, bis=None), 'ohne bis'), (dict(_f0, bis='7:30'), 'bis nicht HH:MM'), (dict(_f0, bis='25:00'), 'bis keine Uhrzeit'), (dict(_f0, bis='18:06'), 'bis = Lauf'), (dict(_f0, bis='17:00'), 'bis vor dem Lauf')):
        chk('v3.15 FENSTER_BIS: %s -> Regel v3.14 (min(60, revert_min))' % _txt,
            fenster_rest_min(dict(_fb, fenster=_x)) is None and byd_grenze(dict(_fb, fenster=_x, alter_min=19.0), 5.0)[0] == 0.0 and byd_grenze(dict(_fb, fenster=_x, alter_min=21.0), 5.0) == (BYD_MAX_W, 'BYD frei'))
    for _l, _txt in ((None, 'ohne Lauf'), ('gestern', 'Lauf kein Zeitpunkt'), (17, 'Lauf eine Zahl')):
        chk('v3.15 FENSTER_BIS: %s -> Regel v3.14' % _txt, fenster_rest_min(dict(_fb, fenster=_f0, lauf=_l)) is None and byd_grenze(dict(_fb, fenster=_f0, lauf=_l, alter_min=21.0), 5.0) == (BYD_MAX_W, 'BYD frei'))
    chk('v3.15 FENSTER_BIS: Fenster aus dem Text (byd aelter) -> Regel v3.14, auch mit Lauf',
        byd_grenze(dict(_fb, wuerde='TOU DISCHARGE_MAX Power=0 (Verteiler) bis 19:06 (Revert 20 min)', alter_min=21.0), 5.0) == (BYD_MAX_W, 'BYD frei'))
    chk('v3.15 FENSTER_BIS: Lauf in der Zukunft (alter_min < 0) -> nie ein Fenster', byd_grenze(dict(_fb, fenster=_f0, alter_min=-2.0), 5.0) == (BYD_MAX_W, 'BYD frei'))
    chk('v3.15 FENSTER_BIS: Lade-Fenster (lade_max) mit bis -> nie eine Entlade-Grenze', byd_grenze(dict(_fb, fenster=dict(_f0, art='lade_max', leistung_w=2700), alter_min=5.0), 5.0) == (BYD_MAX_W, 'BYD frei'))
    # OHNE_DING_V1 (v3.14, Block U2a): die eine Stelle fragt den Standort, nie HA; ein unlesbarer Standort ist nie 'kein Ding'
    _hp0, _h0 = basis_anlage.hat_platz, basis_anlage.hat
    try:
        basis_anlage.hat_platz = lambda p_: True; basis_anlage.hat = lambda b_: True
        chk('v3.14 OHNE_DING: Ding am Platz zusatzakku -> None (der heutige Weg)', ohne_ding() is None)
        basis_anlage.hat_platz = lambda p_: p_ != 'zusatzakku'
        chk('v3.14 OHNE_DING: kein Ding am Platz zusatzakku -> AUS-Zeile %r' % (ohne_ding(),), str(ohne_ding()).startswith('AUS: kein ') and 'an diesem Standort' in str(ohne_ding()))
        def _wirft_v(p_):
            raise ValueError('dinge fehlerhaft')
        def _wirft_k(p_):
            raise KeyError(p_)
        def _wirft_f(p_):
            raise FileNotFoundError(p_)
        for _w in (_wirft_v, _wirft_k, _wirft_f):
            basis_anlage.hat_platz = _w
            chk('v3.14 OHNE_DING: Standort unlesbar (%s) -> None, nie kein Ding' % _w.__name__, ohne_ding() is None)
        _gefragt = []
        basis_anlage.hat_platz = lambda p_: _gefragt.append(p_) or True
        ohne_ding()
        chk('v3.14 OHNE_DING: gefragt wird genau der Platz zusatzakku %s' % (_gefragt,), _gefragt == ['zusatzakku'])
        basis_anlage.hat_platz = lambda p_: True; basis_anlage.hat = lambda b_: b_ != 'd2'
        chk('v3.14 OHNE_DING: Baustein d2 aus, Ding am Platz -> AUS-Zeile %r' % (ohne_ding(),), str(ohne_ding()).startswith('AUS: kein Zusatzakku') and 'd2' in str(ohne_ding()))
        _gb = []
        basis_anlage.hat = lambda b_: _gb.append(b_) or True
        ohne_ding()
        chk('v3.14 OHNE_DING: gefragt wird genau der Baustein d2 %s' % (_gb,), _gb == ['d2'])
        basis_anlage.hat = _wirft_v
        chk('v3.14 OHNE_DING: Baustein unlesbar -> None, nie kein Ding', ohne_ding() is None)
    finally:
        basis_anlage.hat_platz, basis_anlage.hat = _hp0, _h0
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 -- Selbsttest des Mitschnitts (schreibt nur in einen Wegwerf-Ordner, nie in ~/ecoflow_ost_manager) ----
    import tempfile as _tf_mm, shutil as _sh_mm, gzip as _gz_mm
    _mm_d = _tf_mm.mkdtemp(prefix='mm_selbsttest_')
    try:
        _mm_o = {'state': '1'}; _mm_n0 = len(_MM['g']); _mm_gm = mm_merke_g(lambda e_: _mm_o)
        chk('MM: mm_merke_g gibt die Rueckgabe unveraendert (dasselbe Objekt) weiter und merkt (eid, Rueckgabe)',
            _mm_gm('sensor.x') is _mm_o and _MM['g'][_mm_n0:] == [('sensor.x', _mm_o)] and _mm_o == {'state': '1'})
        del _MM['g'][_mm_n0:]
        _mm_q = {'aktiv': True}; mm_merke('mm_probe', _mm_q); _mm_q['aktiv'] = False
        chk('MM: mm_merke haelt eine Kopie (spaetere Aenderung am Original bleibt draussen); mm_abschluss schreibt im Selbsttest nie',
            _MM.pop('mm_probe') == {'aktiv': True} and mm_abschluss() == 'aus')
        _mm_s = mm_sauber({'HASS_' + 'TOK' + 'EN': 'x', 'MQTT_' + 'PASSWORD': 'y', 'a': 'Bear' + 'er abcdefghijkl', 'f': float('nan'), 'm': {2, 1}, 'l': 'x' * 2500})
        chk('MM: mm_sauber -- Zugangs-Schluessel und Bearer-Text ***, nan als Text, Menge als Liste, lange Texte gekuerzt',
            _mm_s['HASS_' + 'TOK' + 'EN'] == '***' and _mm_s['MQTT_' + 'PASSWORD'] == '***' and _mm_s['a'] == '***' and _mm_s['f'] == 'nan'
            and _mm_s['m'] == [1, 2] and _mm_s['l'].endswith('...(2500)'))
        _mm_j = dt.datetime(2026, 11, 21, 17, 46, 30).astimezone()
        _mm_v = {'state': '1', 'attributes': {'stand': (_mm_j - dt.timedelta(minutes=10)).isoformat(), 'status': 'OK', 'delta2_status': 'OK', 'grund': {'delta2': 'x'},
                 'auto_frei': {'auto_hart_pct': 7.0, 'b': 1}, 'delta2': {'auftrag': 'supply', 'leistung_w': 600.0, 'viertel': ['a', 'b', 'c'], 'frei_kwh': 0.5, 'gleich': 1}}}
        _mm_z = mm_zustand('aus.verteiler', _mm_v, _mm_j)
        chk('MM: Verteiler kurz -- delta2 ohne die Liste (viertel_n 3), alter_min 10, auto_hart_pct, nichts Ungelesenes',
            _mm_z['delta2'] == {'auftrag': 'supply', 'leistung_w': 600.0, 'frei_kwh': 0.5, 'viertel_n': 3} and _mm_z['alter_min'] == 10.0
            and _mm_z['auto_hart_pct'] == 7.0 and 'grund' not in _mm_z and mm_zustand('aus.verteiler', {}, _mm_j) is None
            and 'leistung_w' not in mm_zustand('aus.verteiler', _mm_v, _mm_j, True)['delta2'])
        chk('MM: quelle 15 min wie das Praefix in log.csv (Live, Verteiler, Rueckfall, Empfehlung)',
            [mm_quelle(x_, False, []) for x_ in ({'warum': 'live', 'quelle': 'verteiler'}, {'warum': 'verteiler=supply', 'quelle': 'verteiler', 'grund': '[Verteiler] x'},
                                                {'quelle': 'empfehlung', 'grund': '[Rueckfall: Verteiler 40 min alt] y'}, {'quelle': 'empfehlung', 'grund': 'y'})]
            == ['live', 'verteiler', 'rueckfall', 'empfehlung'])
        chk('MM: quelle --live -- live, beim Abschalten die Wahl des Modus',
            [mm_quelle(x_, True, m_) for x_, m_ in (({'aktiv': True, 'war': False}, []), ({'aktiv': False, 'war': False}, []), ({'aktiv': False, 'war': True, '_q': 'verteiler'}, []),
                                                    ({'aktiv': False, 'war': True, '_q': 'empfehlung'}, ['VERTEILER_OK']), ({'aktiv': False, 'war': True, '_q': 'empfehlung'}, []))]
            == ['live', 'live', 'verteiler', 'rueckfall', 'empfehlung'])
        _mm_L = {'_jetzt0': _mm_j, 'S': {}, 'ziel': VERT_AUFTRAG['supply'], 'warum': 'verteiler=supply', 'quelle': 'verteiler', 'grund': '[Verteiler] x',
                 'abweichung': True, 'geschrieben': 'schatten', 'pw_soll': 600.0, 'pw_grund': 'verteiler=600 W', 'pw_geschrieben': 'schatten',
                 'lg_soll': None, 'lg_grund': 'Ladegrenze fehlt', 'lg_geschrieben': 'nein (kein Soll)', 'E': {'HASS_' + 'TOK' + 'EN': 'geheim'}}
        _mm_a = mm_main(_mm_L)
        chk('MM: 15 min -- liefern: erst die Leistung, dann der Modus; ohne Soll kein Dienst; E nie im Mitschnitt',
            [x_[:3] for x_ in _mm_a[2]['dienste']] == [['number.set_value', 'd2.last_w', 600.0], ['select_option', 'd2.modus', VERT_AUFTRAG['supply']]]
            and _mm_a[2]['quelle'] == 'verteiler' and 'geheim' not in json.dumps(_mm_a, default=str))
        _mm_b = mm_main({'_ohne_ding': None, 'E': {}}, 'SystemExit')
        chk('MM: 15 min mit ABBRUCH -> nur ende und Lage, kein ha', _mm_b[2]['ende'] == 'ausnahme: SystemExit' and 'ha' not in _mm_b[1] and _mm_b[2]['dienste'] == [])
        _mm_t = [mm_schreiben(_mm_d, _mm_j, VERSION, ['--cron'], {'x': 1}, {'y': 2}) for _ in range(2)]
        _mm_f = os.path.join(_mm_d, 'M_20261121.jsonl'); _mm_r = [json.loads(z_) for z_ in open(_mm_f)]
        chk('MM: mm_schreiben haengt je Aufruf eine Zeile an (fassung, manager, version, lauf, args, eingang, ausgang)',
            all(str(t_).startswith('OK ') for t_ in _mm_t) and len(_mm_r) == 2 and sorted(_mm_r[0]) == ['args', 'ausgang', 'eingang', 'fassung', 'lauf', 'manager', 'version']
            and _mm_r[0]['manager'] == 'ecoflow_ost_manager' and _mm_r[0]['version'] == VERSION)
        open(os.path.join(_mm_d, 'M_20261001.jsonl'), 'w').write('{}\n')
        mm_schreiben(_mm_d, _mm_j + dt.timedelta(days=1), VERSION, [], {}, {})
        chk('MM: neuer Tag -> der alte gepackt (.jsonl.gz, Inhalt gleich), aelter als 45 Tage geloescht',
            sorted(os.listdir(_mm_d)) == ['M_20261121.jsonl.gz', 'M_20261122.jsonl'] and len(_gz_mm.open(_mm_f + '.gz').read().splitlines()) == 2)
        chk('MM: mm_schreiben wirft nie (Ordner ist eine Datei) -> FEHLER-Text', str(mm_schreiben(_mm_f + '.gz', _mm_j, VERSION, [], {}, {})).startswith('FEHLER '))
    finally:
        _sh_mm.rmtree(_mm_d, ignore_errors=True)
# ---- MM_ENDE ----
    ok = d2_selftest() and ok   # ABSICHT_D2_V1: Block Delta 2 aus der Absicht
    globals()['D2_UNTERGRENZE_TOT'] = _ut0   # D2_UNTERGRENZE_TOT_V1
    ok = ew7n_selftest() and ok   # EW7_NIEDRIG_V1: Block Text ohne Grund und bool, D2_UNTERGRENZE_TOT_V1
    ok = ew8_selftest() and ok   # EW8_D2_NORMAL_V1: Block Normalzustand ohne guten Plan
    ok = test_sperre_selftest() and ok   # TEST_SPERRE_V1
    ok = schreib_url_selftest() and ok   # SCHREIB_URL_V1
    print('SELFTEST %s' % ('BESTANDEN' if ok else 'FEHLGESCHLAGEN')); sys.exit(0 if ok else 1)


def live_lauf():
    """v3 LIVE_V1: der Minuten-Lauf. Schreibt den Modus nur bei einem Wechsel des Live-Zustands und nur scharf (LIVE_OK)."""
    basis_anlage.umkehren()   # ein kaputtes umkehren bricht hier laut ab, statt in g() als 'Geraet offline' zu enden (Zweitpruefer e2311b)
    if CRON and dt.datetime.now().minute % 15 == TAKT_MINUTE:   # der 15-min-Lauf schreibt zuerst, dann liest Live seinen Stand (TAKT_V1)
        time.sleep(40)
    E = creds(); jetzt = dt.datetime.now().astimezone(); t = time.time()
    def g(eid):
        try:
            return basis_anlage.umkehren_zustand(eid, api(E, '/api/states/' + eid))   # UMKEHREN_V1 (ANLAGE_V8): umgekehrte Messwandler des Standorts -- hier, wo die Werte hereinkommen
        except Exception:
            return {}
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 -- Stelle 1: je Lesung eid und Rueckgabe merken ----
    g = mm_merke_g(g)
# ---- MM_ENDE ----
    def zahl(x):
        try:
            return float(x.get('state'))
        except (TypeError, ValueError, AttributeError):
            return None
    sel, vert = g(SEL), g(VERT)
    _D2L = d2_quelle(vert, jetzt, live=True)   # ABSICHT_D2_V1: Quelle der Attribute (Dreifach-Sperre), wirft nie
    vert = _D2L['vert']   # ABSICHT_D2_V1
    online = (g(STATUS).get('state') or '').lower() in ('online', 'on')
    a, ag = _verteiler_frisch(vert, jetzt)
    try:
        z = json.load(open(LIVE_JSON))
    except Exception:
        z = {}
    war = bool(z.get('aktiv'))
    _bm = g(BYD_MOD); _ba = _bm.get('attributes') or {}
    try:   # v3.2 LIVE_V3: Alter des byd_manager-Laufs fuer sein Entlade-Fenster
        _alt = (jetzt - dt.datetime.fromisoformat(str(_ba.get('lauf')))).total_seconds() / 60.0
    except Exception:
        _alt = None
    byd = {'w': zahl(g(BYD_W)), 'soc': zahl(g(BYD_SOC)), 'modus': _bm.get('state'),
           'deckel_w': _ba.get('auto_deckel_w'), 'sperre_art': _ba.get('sperre_art'),   # v3.1 LIVE_V2
           'wuerde': _ba.get('wuerde'), 'fenster': _ba.get('fenster'), 'revert_min': _ba.get('revert_min'), 'alter_min': _alt, 'lauf': _ba.get('lauf')}   # FENSTER_LESER_V1; FENSTER_BIS_V1: der Lauf fuer fenster.bis
    _netz = zahl(g(NETZ)); _pw_ist = g(D2_PW).get('state')
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 -- Stelle 2: live.json wie gelesen ----
    mm_merke('live_json', z)
# ---- MM_ENDE ----
    aktiv, grund, z = d2_live_entscheid(_D2L, z, _netz, zahl(g(D2_SOC)), a, online, zahl({'state': _pw_ist}) or 800.0, t, byd)   # ABSICHT_D2_V1
    scharf = ('--scharf' in sys.argv) and os.path.exists(SCHARF_OK) and os.path.exists(LIVE_OK)
    ist = sel.get('state'); geschrieben = ''; pw_txt = ''
    if aktiv != war:
        if aktiv:
            ziel = VERT_AUFTRAG['supply']
            if LEISTUNG:   # v3.8 D2_LEISTUNG_V1: erst die Leistung (der Netzbezug, abgerundet), dann der Modus
                _pw = pw_stufe(_netz); z['leistung_w'] = _pw
                _ja, pw_txt = lg_entscheid(_pw, _pw_ist, online, scharf and os.path.exists(LEISTUNG_OK))
                if _ja:
                    try:
                        api(E, '/api/services/number/set_value', {'entity_id': D2_PW, 'value': _pw})
                        _n, _v = nachlese(E, D2_PW, _gleich_zahl(_pw))
                        pw_txt = 'ja->%d (%s)' % (_pw, _text_nachlese(_gleich_zahl(_pw)(_n), _n, _v))
                    except Exception as ex:
                        pw_txt = 'FEHLER:%s' % str(ex)[:80]
                pw_txt = ' . Leistung %s W: %s' % (_pw, pw_txt)
        else:
            ziel, _w, _q = waehle(None, 'online' if online else 'offline', vert, jetzt, os.path.exists(VERTEILER_OK))   # EW8_D2_NORMAL_V1 EW8_ABBAU_V1: der Minuten-Lauf fragt die Empfehlung nicht mehr ab
        if not scharf:
            geschrieben = 'schatten (-> %s)' % ziel
        elif ist == ziel:
            geschrieben = 'nein (deckt sich)'
        else:
            try:
                api(E, '/api/services/select/select_option', {'entity_id': SEL, 'option': ziel})
                neu, n_ = nachlese(E, SEL, lambda v_: v_ == ziel)
                geschrieben = 'ja->%s (%s)' % (ziel, _text_nachlese(neu == ziel, neu, n_))
            except Exception as ex:
                geschrieben = 'FEHLER:%s' % str(ex)[:80]
        lf = os.path.join(DIR, 'live.csv'); erst = not os.path.exists(lf)
        with open(lf, 'a', newline='') as f:
            w = csv.writer(f)
            if erst:
                w.writerow(['ts', 'aktiv', 'grund', 'ist', 'geschrieben'])
            w.writerow([jetzt.isoformat(timespec='seconds'), int(aktiv), grund, ist, geschrieben + pw_txt])
    z['byd_fenster'] = byd_fenster(byd)['herkunft']   # FENSTER_LESER_V1: 'feld' (byd v1.12) oder 'text' (Rueckfall, byd aelter)
    if not scharf:   # im Schatten haelt der 15-min-Lauf nichts fest
        z['schatten'] = True
    else:
        z.pop('schatten', None)
    tmp = LIVE_JSON + '.neu'
    with open(tmp, 'w') as f:
        json.dump(z, f)
    os.replace(tmp, LIVE_JSON)
    say('LIVE %s: %s . %s . %s' % (jetzt.strftime('%H:%M:%S'), 'aktiv' if aktiv else 'aus', grund, geschrieben or '-'))
    if TEST_GRUND.get('text'):   # TEST_SPERRE_V1: Test-Datei ignoriert -- im Minuten-Lauf nur eine Zeile der Ausgabe (Grund, live.json und Mitschnitt bleiben; der 15-min-Lauf traegt ihn in log.csv und MQTT)
        say('  [%s]' % TEST_GRUND['text'])   # TEST_SPERRE_V1
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 -- Stelle 3: Ende des Live-Laufs ----
    mm_ende('live', locals())
# ---- MM_ENDE ----


def main():
    if '--selftest' in sys.argv:
        selftest()
    _ohne_ding = ohne_ding()   # OHNE_DING_V1 (v3.14): die eine Stelle, vor dem 15-min- und dem --live-Lauf -- ohne Zusatzakku kein Lesen, kein Schreiben, keine Meldung, rc 0
    if _ohne_ding:
        say('%s -- ecoflow_ost_manager %s: nichts gelesen, nichts geschrieben, nichts gemeldet' % (_ohne_ding, VERSION)); return
    _test = test_sperre('d2', d2_ordner()) if TEST_SPERRE else (False, None)   # TEST_SPERRE_V1: gleich nach 'Ding/Stellweg da', vor dem 15-min- und dem --live-Lauf
    if _test[0]:   # TEST_SPERRE_V1: ein Stellweg-Test laeuft -- nichts lesen, nichts schreiben, nichts melden, rc 0 (return: der Mitschnitt schreibt ohne mm_ende keine Zeile)
        print(_test[1]); sys.stdout.flush(); return   # TEST_SPERRE_V1: die eine Zeile, auch mit --cron (cron.log)
    TEST_GRUND['text'] = _test[1]   # TEST_SPERRE_V1
    if '--live' in sys.argv:   # v3 LIVE_V1
        live_lauf(); return
    E = creds()
    try:
        S = {s['entity_id']: s for s in api(E, '/api/states')}
    except Exception as ex:
        raise SystemExit('ABBRUCH: HA nicht erreichbar: %s' % ex)
    emp = S.get(EMP, {}); sel = S.get(SEL, {})
    emp_state = emp.get('state'); grund = emp.get('attributes', {}).get('grund', '')
    ist_modus = sel.get('state')
    _jetzt0 = dt.datetime.now().astimezone()   # v3.11: eine Uhr fuer Modus und Leistung (dasselbe Viertel)
    _D2 = d2_quelle(S.get(VERT), _jetzt0)   # ABSICHT_D2_V1: Quelle der Attribute (Dreifach-Sperre), wirft nie
    ziel, warum, quelle = waehle(emp_state, S.get(STATUS, {}).get('state'), _D2['vert'], _jetzt0,   # ABSICHT_D2_V1
                                 os.path.exists(VERTEILER_OK))   # v1 VERTEILER_AUFTRAG_V1
    if quelle == 'verteiler':
        _g = ((_D2['vert'] or {}).get('attributes') or {}).get('grund')   # ABSICHT_D2_V1
        grund = '[Verteiler] ' + d2_grund_text(_g)   # EW7_NIEDRIG_V1
        if '(Viertel ' in warum:   # v3.11 (Zweitpruefer): der Plan-Text gilt seinem Viertel 0 -- fuer das laufende spricht delta2.naechstes
            grund = '[Verteiler] %s: %s (Auftrag aus dem Plan fuer dieses Viertel; der Plan-Text gilt dem Viertel davor)' % (
                warum[warum.index('(Viertel ') + 1:].rstrip(')'), 'liefern' if ziel == VERT_AUFTRAG['supply'] else 'speichern')
    elif quelle == 'normal':   # EW8_D2_NORMAL_V1: ohne guten Plan steht der Normalzustand im Log (mit VERTEILER_OK hinter dem Praefix [Rueckfall: <grund>]); der Grund-Text der Empfehlung faellt
        grund = d2_normal_log(warum, os.path.exists(VERTEILER_OK))   # EW8_D2_NORMAL_V1
    elif os.path.exists(VERTEILER_OK):   # der Rueckfall ist sichtbar (Fehlerkanal): Log-Spalte grund und MQTT warum
        grund = '[Rueckfall: %s] %s' % (warum.split(' -> ')[0][:60], grund)
    try:   # v3 LIVE_V1: ein frischer, scharfer Live-Zustand haelt 'supply' -- der 15-min-Lauf dreht ihn nicht zurueck
        _lz = json.load(open(LIVE_JSON))
    except Exception:
        _lz = {}
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 -- Stelle 4: die Uhr von live_frisch ----
    _t_lf = time.time()
# ---- MM_ENDE ----
    live_aktiv = live_frisch(_lz, _t_lf) and not _lz.get('schatten')   # MANAGER_MITSCHNITT_V1: Uhr benannt (Ausnahme 1)
    if live_aktiv and quelle == 'verteiler':   # nie gegen offline/Rueckfall (dann gilt der alte Weg)
        ziel, warum, grund = VERT_AUFTRAG['supply'], 'live', '[Live] ' + str(_lz.get('grund', ''))[:150]
    abweichung = (ist_modus != ziel)
    scharf = ('--scharf' in sys.argv) and os.path.exists(SCHARF_OK)
    pw_ist = S.get(D2_PW, {}).get('state'); pw_soll, pw_grund, pw_geschrieben = None, '', ''
    def _pw_lauf():   # v3.8 D2_LEISTUNG_V1
        _jt = _jetzt0; _a_frisch, _ = _verteiler_frisch(_D2['vert'], _jt)   # ABSICHT_D2_V1
        soll, grund_ = leistung_soll(ziel, quelle, _a_frisch, live_aktiv, _jt)   # v3.11: Leistung des laufenden Viertels
        _on = (S.get(STATUS, {}).get('state') or '').lower() in ('online', 'on')
        ja, txt = lg_entscheid(soll, pw_ist, _on, scharf and os.path.exists(LEISTUNG_OK))
        if ja:
            try:
                api(E, '/api/services/number/set_value', {'entity_id': D2_PW, 'value': soll})
                neu_, n_ = nachlese(E, D2_PW, _gleich_zahl(soll))
                txt = 'ja->%d (%s)' % (soll, _text_nachlese(_gleich_zahl(soll)(neu_), neu_, n_))
            except Exception as ex:
                txt = 'FEHLER:%s' % ex
        return soll, grund_, txt
    if LEISTUNG and ziel == VERT_AUFTRAG['supply']:
        pw_soll, pw_grund, pw_geschrieben = _pw_lauf()
    geschrieben = ''
    if scharf and abweichung and ziel in sel.get('attributes', {}).get('options', []):
        try:
            api(E, '/api/services/select/select_option', {'entity_id': SEL, 'option': ziel})
            neu, n_ = nachlese(E, SEL, lambda v: v == ziel)   # v2.1 NACHLESE_V1
            geschrieben = 'ja->%s (%s)' % (ziel, _text_nachlese(neu == ziel, neu, n_))
        except Exception as ex:
            geschrieben = 'FEHLER:%s' % ex
    else:
        geschrieben = 'schatten' if not scharf else ('nein (deckt sich)' if not abweichung else 'nein')
    if LEISTUNG and ziel != VERT_AUFTRAG['supply']:   # v3.8: speichern -> erst der Modus, dann die Leistung zurueck
        pw_soll, pw_grund, pw_geschrieben = _pw_lauf()
    if LEISTUNG:
        _pwf = os.path.join(DIR, 'leistung.csv'); _pw_erst = not os.path.exists(_pwf)
        with open(_pwf, 'a', newline='') as f:
            w = csv.writer(f)
            if _pw_erst:
                w.writerow(['ts', 'ist', 'soll', 'geschrieben', 'grund'])
            w.writerow([dt.datetime.now().isoformat(), pw_ist, pw_soll if pw_soll is not None else '', pw_geschrieben, pw_grund])

    # v2 LADEGRENZE_V1: die Ladegrenze folgt dem Plan (70 Ruhe / 100 Bedarf)
    lg_ist = S.get(LADEGRENZE, {}).get('state')
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 -- Stelle 5: die Uhr der Ladegrenze ----
    _j_lg = dt.datetime.now().astimezone()
# ---- MM_ENDE ----
    lg_soll, lg_grund = ladegrenze_aus_verteiler(_D2['vert'], _j_lg)   # MANAGER_MITSCHNITT_V1: Uhr benannt (Ausnahme 2) . ABSICHT_D2_V1
    lg_online = (S.get(STATUS, {}).get('state') or '').lower() in ('online', 'on')
    lg_ja, lg_geschrieben = lg_entscheid(lg_soll, lg_ist, lg_online, scharf and os.path.exists(LADEGRENZE_OK))
    if lg_ja:
        try:
            api(E, '/api/services/number/set_value', {'entity_id': LADEGRENZE, 'value': lg_soll})
            lg_neu, n_ = nachlese(E, LADEGRENZE, _gleich_zahl(lg_soll))   # v2.1 NACHLESE_V1
            lg_geschrieben = 'ja->%d (%s)' % (lg_soll, _text_nachlese(_gleich_zahl(lg_soll)(lg_neu), lg_neu, n_))
        except Exception as ex:
            lg_geschrieben = 'FEHLER:%s' % ex
    lgf = os.path.join(DIR, 'ladegrenze.csv'); lg_erst = not os.path.exists(lgf)
    with open(lgf, 'a', newline='') as f:
        w = csv.writer(f)
        if lg_erst:
            w.writerow(['ts', 'ist', 'soll', 'geschrieben', 'grund'])
        w.writerow([dt.datetime.now().isoformat(), lg_ist, lg_soll if lg_soll is not None else '', lg_geschrieben, lg_grund])
    if TEST_GRUND.get('text'):   # TEST_SPERRE_V1: Test-Datei ignoriert -- der Grund (Ausgabe, log.csv, MQTT) nennt es
        grund = '%s [%s]' % (grund, TEST_GRUND['text'])   # TEST_SPERRE_V1
    say('== ecoflow_ost_manager %s ==' % dt.datetime.now().strftime('%d.%m. %H:%M'))
    say('Empfehlung: %s (%s)' % (emp_state, grund))
    say('Ist-Modus:  %s' % ist_modus)
    say('Ziel-Modus: %s   [%s]   Abweichung: %s' % (ziel, warum, 'JA' if abweichung else 'nein'))
    say('Schreiben:  %s%s' % (geschrieben, '' if scharf else '   (SCHATTEN - --scharf+SCHARF_OK noetig)'))
    say('Ladegrenze: ist %s . soll %s [%s] . %s%s' % (lg_ist, lg_soll, lg_grund, lg_geschrieben, '' if os.path.exists(LADEGRENZE_OK) else '   (LADEGRENZE_OK fehlt)'))
    if LEISTUNG:
        say('Leistung:   ist %s . soll %s [%s] . %s%s' % (pw_ist, pw_soll, pw_grund, pw_geschrieben, '' if os.path.exists(LEISTUNG_OK) else '   (LEISTUNG_OK fehlt)'))

    logf = os.path.join(DIR, 'log.csv'); neu = not os.path.exists(logf)
    with open(logf, 'a', newline='') as f:
        w = csv.writer(f)
        if neu:
            w.writerow(['ts', 'empfehlung', 'grund', 'ist_modus', 'ziel_modus', 'abweichung', 'geschrieben'])
        w.writerow([dt.datetime.now().isoformat(), emp_state, grund, ist_modus, ziel,
                    int(abweichung), geschrieben])

    sf_attr = {}   # v3.4 SCHREIBFEHLER_V1 -- leer mit SCHREIBFEHLER = False: Attribute und Ausgabe wie v3.3
    if SCHREIBFEHLER:   # nach beiden CSV-Zeilen: die Zeugen stehen, bevor der Zaehler laeuft
        sf_folge, sf_letzter, sf_seit = schreibfehler_folge(os.path.join(DIR, 'schreibfehler.json'), 'scharf' if scharf else 'schatten',
                                                           schreibbefund(geschrieben, lg_geschrieben, pw_geschrieben), dt.datetime.now().astimezone())
        sf_attr = {'schreibfehler_folge': sf_folge, 'schreibfehler_letzter': sf_letzter, 'schreibfehler_seit': sf_seit}
        say('Schreibfehler: %d in Folge%s . letzter: %s' % (sf_folge, (' seit %s' % str(sf_seit)[11:16]) if sf_seit else '', sf_letzter))

    E2 = E
    if E2.get('MQTT_USER'):
        try:
            base = {'state_topic': 'ecoflow_ost_manager/state', 'json_attributes_topic': 'ecoflow_ost_manager/attr',
                    'expire_after': 2400, 'device': {'identifiers': ['ecoflow_ost_manager'],
                    'name': 'Ecoflow-Ost Manager', 'manufacturer': 'LXC107'}}
            cfg = dict(base, name='Ecoflow-Ost Ziel-Modus', unique_id='ecoflow_ost_manager_modus',
                       object_id='ecoflow_ost_manager_modus', value_template='{{ value_json.ziel }}')
            publish.mqtt_senden(E2, [
                ('homeassistant/sensor/ecoflow_ost_manager/modus/config', json.dumps(cfg), True),
                ('ecoflow_ost_manager/state', json.dumps({'ziel': ziel}), True),
                ('ecoflow_ost_manager/attr', json.dumps({
                'empfehlung': emp_state, 'ist_modus': ist_modus, 'abweichung': abweichung,
                'geschrieben': geschrieben, 'grund': grund, 'quelle': quelle, 'warum': warum,
                'ladegrenze_ist': lg_ist, 'ladegrenze_soll': lg_soll, 'ladegrenze_geschrieben': lg_geschrieben,
                'live_aktiv': live_aktiv, 'live_grund': _lz.get('grund'), 'live_schatten': bool(_lz.get('schatten')),   # v3 LIVE_V1
                **sf_attr,   # v3.4 SCHREIBFEHLER_V1: schreibfehler_folge/_letzter/_seit (leer mit SCHREIBFEHLER = False)
                **({'leistung_ist': pw_ist, 'leistung_soll': pw_soll, 'leistung_geschrieben': pw_geschrieben} if LEISTUNG else {}),   # v3.8
                'lauf': dt.datetime.now().astimezone().isoformat()}), True)])   # LAUF_TZ_V1 (Review R-11): mit Offset, sonst 25.10. 02:xx Schein-Befund
            say('MQTT: sensor.ecoflow_ost_manager_modus publiziert.')
        except Exception as ex:
            say('MQTT fehlgeschlagen (Datei-Log lief): %s' % ex)
    d2_abschluss15(_D2, {'ziel': ziel, 'warum': warum, 'quelle': quelle, 'lg': (lg_soll, lg_grund), 'pw': (pw_soll, pw_grund)}, emp_state, S.get(STATUS, {}).get('state'), _jetzt0, os.path.exists(VERTEILER_OK), live_aktiv, _j_lg)   # ABSICHT_D2_V1: der andere Weg im Schatten, Status, Kanal (nur scharf), wirft nie
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 -- Stelle 6: Ende des 15-min-Laufs ----
    mm_ende('15min', locals())
# ---- MM_ENDE ----


# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 (EW1 T2, 21.11.2026) -- Eingaenge und Geschriebenes je Lauf; nur ein Anhang, wirft nie, druckt nie ----
# Referenz der Hauptsitzung V1.2 (Funde der Helfer und Zweitpruefer: Schluessel in Wortteilen pruefen -- MQTT_PASS ja, engpass_kwh nein; ein
# abgeschlossener Tag wird an seine .gz ANGEHAENGT, nie ersetzt; packen nur, wer die Tagesdatei fuer sich umbenennen konnte): woertlich uebernehmen (nur MM_MANAGER anpassen); die Funktionen sind in allen drei Managern gleich.
MM_FASSUNG = 'MANAGER_MITSCHNITT_V1'
MM_MANAGER = 'ecoflow_ost_manager'      # ANPASSEN: byd_manager | deckel_manager | ecoflow_ost_manager
MM_TAGE = 45                    # Aufbewahrung wie der Eingangs-Mitschnitt des Verteilers (MITSCHNITT_TAGE in vt_02)
MM_MAX_B = 40000                # groesser wird eine Zeile nie (Schutz der Platte); dann 'gekuerzt': true und nur die Schluessel
MM_GEHEIM_WORT = ('tok' + 'en', 'pa' + 'ss', 'pass' + 'wort', 'pass' + 'word', 'pass' + 'wd', 'pw' + 'd', 'secr' + 'et', 'bear' + 'er', 'authori' + 'zation', 'api' + 'key', 'credent' + 'ial', 'credent' + 'ials')   # ganze Wortteile eines Schluessels


def mm_sauber(o, tiefe=0):
    """-> o nur aus JSON-Typen. Ein Schluessel, der nach Zugangsdaten aussieht, traegt '***'; eine Zeichenkette mit 'Bearer ' oder laenger
    als 2000 Zeichen wird '***' bzw. gekuerzt; tiefer als 8 Ebenen: der Typname. Wirft nie."""
    try:
        if tiefe > 8:
            return '<%s>' % type(o).__name__
        if isinstance(o, dict):
            d = {}
            for k, v in o.items():
                ks = str(k)
                kl = ks.lower(); teile_ = [x for x in ''.join(c if c.isalnum() else ' ' for c in kl).split() if x]
                geheim = any(x in MM_GEHEIM_WORT for x in teile_) or ('api' in teile_ and 'key' in teile_) or any(x.endswith('tok' + 'en') or x.startswith('pass' + 'w') for x in teile_)
                d[ks] = '***' if geheim else mm_sauber(v, tiefe + 1)
            return d
        if isinstance(o, (list, tuple, set, frozenset)):
            return [mm_sauber(v, tiefe + 1) for v in (sorted(o, key=str) if isinstance(o, (set, frozenset)) else o)]
        if isinstance(o, bool) or o is None or isinstance(o, int):
            return o
        if isinstance(o, float):
            return o if o == o and o not in (float('inf'), float('-inf')) else str(o)
        if isinstance(o, str):
            if ('Bear' + 'er ') in o:
                return '***'
            return o if len(o) <= 2000 else o[:2000] + '...(%d)' % len(o)
        if hasattr(o, 'isoformat'):
            return o.isoformat()
        return str(o)[:200]
    except Exception:
        return '<unlesbar>'


def mm_schreiben(ordner, lauf, version, args, eingang, ausgang):
    """Haengt EINE Zeile an <ordner>/M_<YYYYmmdd>.jsonl: {fassung, manager, version, lauf, args, eingang, ausgang}. lauf = datetime des Laufs
    (mit Zeitzone). Aeltere Tagesdateien werden gepackt (.jsonl.gz), Dateien aelter als MM_TAGE geloescht (Vergleich am Dateinamen).
    -> Statuswort ('OK ...' | 'FEHLER ...'); wirft nie, druckt nie."""
    try:
        import gzip as _gz, json as _js, os as _os
        _os.makedirs(ordner, exist_ok=True)
        tag = lauf.strftime('%Y%m%d')
        z = {'fassung': MM_FASSUNG, 'manager': MM_MANAGER, 'version': version, 'lauf': lauf.isoformat(), 'args': mm_sauber(args),
             'eingang': mm_sauber(eingang), 'ausgang': mm_sauber(ausgang)}
        b = (_js.dumps(z, ensure_ascii=True, sort_keys=True, separators=(',', ':')) + '\n').encode('ascii')
        if len(b) > MM_MAX_B:
            z['eingang'] = {'gekuerzt': True, 'schluessel': sorted(z['eingang'])[:200] if isinstance(z['eingang'], dict) else None, 'bytes': len(b)}
            b = (_js.dumps(z, ensure_ascii=True, sort_keys=True, separators=(',', ':')) + '\n').encode('ascii')
            if len(b) > MM_MAX_B:
                z['ausgang'] = {'gekuerzt': True}
                b = (_js.dumps(z, ensure_ascii=True, sort_keys=True, separators=(',', ':')) + '\n').encode('ascii')
        fd = _os.open(_os.path.join(ordner, 'M_%s.jsonl' % tag), _os.O_WRONLY | _os.O_CREAT | _os.O_APPEND, 0o600)
        try:
            _os.write(fd, b)
        finally:
            _os.close(fd)
        import datetime as _dt
        grenze = (lauf - _dt.timedelta(days=MM_TAGE)).strftime('%Y%m%d')
        for f in sorted(_os.listdir(ordner)):
            if not (f.startswith('M_') and len(f) >= 10 and f[2:10].isdigit() and '.jsonl' in f):   # nur die eigenen Tagesdateien und ihre Zwischendateien
                continue
            p = _os.path.join(ordner, f)
            if f[2:10] < grenze:
                _os.remove(p)
            elif f.endswith('.jsonl') and f[2:10] < tag:   # ein abgeschlossener Tag: packen (einmal je Tag, ~50 ms)
                meins = '%s.pack%d' % (p, _os.getpid())
                try:
                    _os.rename(p, meins)   # nur EIN Prozess packt diese Datei (der andere findet sie nicht mehr)
                except OSError:
                    continue
                with open(meins, 'rb') as q:
                    roh = q.read()
                with open(p + '.gz', 'ab') as w:   # anhaengen: eine spaete Zeile des alten Tages ersetzt nie, was schon gepackt ist
                    w.write(_gz.compress(roh))
                _os.remove(meins)
        return 'OK %d B' % len(b)
    except Exception as e_:
        return ('FEHLER %s: %s' % (type(e_).__name__, e_))[:160]
# ---- MM_ENDE ----
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 ecoflow_ost_manager (EW1 T2, 21.11.2026) -- die Merker: ausdruecklich, an gezaehlten Stellen ----


# Je Lauf (15 min und --live) EINE Zeile nach ~/ecoflow_ost_manager/mitschnitt/M_<YYYYmmdd>.jsonl (mm_schreiben oben). Kein Beobachter, kein
# Rahmen-Zugriff: der Lauf ruft an 7 gezaehlten Stellen (je ein MM-Block oder eine benannte Ausnahme, mm_gate_ecoflow.py T1) einen Merker:
#   live_lauf: g = mm_merke_g(g) (je Lesung eid und Rueckgabe) . mm_merke('live_json', z) vor live_entscheid . mm_ende('live', locals()) am Ende;
#   main:      _t_lf (Uhr von live_frisch) und _j_lg (Uhr der Ladegrenze) benannt . mm_ende('15min', locals()) am Ende;
#   Aufruf:    try: main() / finally: mm_abschluss() -- schreibt die Zeile, auch nach ABBRUCH oder Ausnahme (dann traegt sie nur, was bis
#              dahin gemerkt war: ausgang.gemerkt 'bis zur Ausnahme').
# Die Merker lesen und kopieren nur, geben unveraendert zurueck, werfen nie (try/except Exception), drucken nie und lesen E (Zugangsdaten) nie.
# Keine Zeile: --selftest, ohne Ding (kein mm_ende, keine Ausnahme), MM_AN = False. Rueckweg: ein --zurueck (v3.15).
MM_AN = True
MM_ORDNER = os.path.join(DIR, 'mitschnitt')
MM_MARKEN = ('SCHARF_OK', 'VERTEILER_OK', 'LADEGRENZE_OK', 'LEISTUNG_OK', 'LIVE_OK')
MM_SCHALTER = ('LEISTUNG', 'NETZLADEN_HALT', 'SCHREIBFEHLER')   # SCHALTER_FEST_EF_V1 (v3.22): PREIS_HALT fest -- war nie aus, schalter_aus bleibt gleich
MM_D2 = ('auftrag', 'leistung_w', 'naechstes', 'plan_kwh', 'ladegrenze', 'frei_kwh', 'untergrenze')   # was der Manager aus delta2 liest; viertel als viertel_n
MM_D2_LIVE = ('auftrag', 'naechstes', 'plan_kwh', 'frei_kwh', 'untergrenze')                         # davon der Live-Lauf
MM_BYD = ('auto_deckel_w', 'sperre_art', 'wuerde', 'fenster', 'revert_min', 'lauf')                   # was der Live-Lauf vom byd_manager liest
MM_LIVE_JSON = ('aktiv', 'n_bezug', 'n_luft', 'n_einsp', 'seit', 'soc_start', 'budget')                 # was live_entscheid aus live.json liest
MM_HA_15 = ('aus.ecoflow_empfehlung', 'd2.modus', 'd2.status', 'aus.verteiler', 'd2.last_w', 'd2.ladegrenze')   # was der 15-min-Lauf aus S nimmt
_MM = {'g': []}   # was die Merker waehrend eines Laufs festhalten


def mm_rollen():
    """-> [(Rollen-Schluessel, entity_id oder None)] der elf Rollen, die dieser Manager liest."""
    return [('d2.modus', SEL), ('aus.ecoflow_empfehlung', EMP), ('d2.status', STATUS), ('aus.verteiler', VERT), ('d2.ladegrenze', LADEGRENZE),
            ('netz.w', NETZ), ('d2.soc', D2_SOC), ('d2.last_w', D2_PW), ('akku.w_evcc', BYD_W), ('akku.soc', BYD_SOC), ('aus.byd_manager_modus', BYD_MOD)]


def mm_merke_g(g):
    """Merker am Live-Lauf: -> g, das je Aufruf (eid, Rueckgabe) in _MM['g'] festhaelt und die Rueckgabe UNVERAENDERT weitergibt. Wirft nie
    selbst (kann der Merker nicht gebaut werden: g wie es war)."""
    try:
        def g_mm(eid):
            r = g(eid)
            try:
                _MM['g'].append((eid, r))
            except Exception:
                pass
            return r
        return g_mm
    except Exception:
        return g


def mm_merke(name, wert):
    """Merker: eine flache Kopie von wert unter name (live.json wie gelesen, bevor live_entscheid rechnet). Aendert nichts, wirft nie."""
    try:
        _MM[name] = dict(wert) if isinstance(wert, dict) else wert
    except Exception:
        pass


def mm_zustand(rolle, s, jetzt=None, live=False):
    """ein HA-Zustand -> kurz: {'s': state} und nur die Attribute, die der Manager liest (Verteiler: stand, status, delta2_status, delta2 ohne die
    Liste viertel (nur viertel_n), auto_hart_pct, im 15-min-Lauf dazu alter_min; byd_manager: MM_BYD ohne leere Werte; select: options und
    Empfehlung: grund nur im 15-min-Lauf). None, wenn nichts gelesen wurde ({} = 404, unlesbar oder Rolle ohne Entity). Wirft nie."""
    try:
        if not isinstance(s, dict) or not s:
            return None
        a = s.get('attributes') if isinstance(s.get('attributes'), dict) else {}
        z = {'s': s.get('state')}
        if rolle == 'aus.verteiler':
            for k in ('stand', 'status', 'delta2_status'):
                z[k] = a.get(k)
            d2 = a.get('delta2')
            if isinstance(d2, dict):
                z['delta2'] = dict((k, d2.get(k)) for k in (MM_D2_LIVE if live else MM_D2) if k in d2)
                if live and isinstance(d2.get('naechstes'), dict):   # der Live-Lauf liest vom naechsten Viertel nur t und auftrag
                    z['delta2']['naechstes'] = dict((k, v) for k, v in d2['naechstes'].items() if k in ('t', 'auftrag'))
                try:
                    z['delta2']['viertel_n'] = len(d2.get('viertel') or [])
                except TypeError:
                    z['delta2']['viertel_n'] = '<%s>' % type(d2.get('viertel')).__name__
            else:
                z['delta2'] = d2
            af = a.get('auto_frei')
            if isinstance(af, dict) and 'auto_hart_pct' in af:
                z['auto_hart_pct'] = af.get('auto_hart_pct')
            if not live:
                try:
                    z['alter_min'] = round(plan.alter_min(str(a.get('stand')), jetzt), 2)
                except Exception:
                    z['alter_min'] = None
        elif rolle == 'd2.modus' and not live:
            z['options'] = a.get('options')
        elif rolle == 'aus.ecoflow_empfehlung' and not live:
            z['grund'] = a.get('grund')
        elif rolle == 'aus.byd_manager_modus':   # ohne leere Werte (.get gibt dasselbe None); wuerde nur, wenn das Feld fenster nicht traegt
            for k in MM_BYD:
                if a.get(k) is not None:
                    z[k] = a.get(k)
            if isinstance(z.get('fenster'), dict):
                z['fenster'] = dict((k, v) for k, v in z['fenster'].items() if v is not None and k != 'quelle')   # quelle liest dieser Manager nicht
            if byd_fenster({'fenster': a.get('fenster')})['herkunft'] == 'feld':
                z.pop('wuerde', None)
        return z
    except Exception:
        return '<unlesbar>'


def mm_lage():
    """-> (Marken in ~/ecoflow_ost_manager, die da sind; Schalter, die aus sind) -- gelesen am Ende des Laufs."""
    return [k for k in MM_MARKEN if os.path.exists(os.path.join(DIR, k))], [k for k in MM_SCHALTER if not globals().get(k)]


def mm_quelle(L, live, marken):
    """-> genau einer von 'verteiler' | 'rueckfall' | 'live' | 'empfehlung' (bis v3.15 nur als Praefix im Log-Feld grund). 15 min: wie das Praefix in
    log.csv -- [Live] (warum 'live'), [Verteiler] (quelle 'verteiler'), [Rueckfall: ..], ohne Praefix = Empfehlung. --live: 'live', ausser der Lauf
    schaltet Live ab und waehlt dabei den Modus (waehle): dann 'verteiler', sonst 'rueckfall' mit VERTEILER_OK, sonst 'empfehlung'."""
    if live:
        if L.get('aktiv') or L.get('aktiv') == L.get('war') or '_q' not in L:
            return 'live'
        if L.get('_q') == 'verteiler':
            return 'verteiler'
        return 'rueckfall' if 'VERTEILER_OK' in marken else 'empfehlung'
    if L.get('warum') == 'live':
        return 'live'
    if L.get('quelle') == 'verteiler':
        return 'verteiler'
    return 'rueckfall' if str(L.get('grund') or '').startswith('[Rueckfall: ') else 'empfehlung'


def mm_dienst(dienst, rolle, wert, ergebnis):
    """-> [dienst, Rolle, Wert, Ergebnis] oder None: aufgenommen wird, was geschrieben, versucht (FEHLER) oder im Schatten waere ('schatten');
    'nein (...)' (nichts zu tun) nicht -- in beiden Laeufen gleich."""
    e = str(ergebnis or '')
    if wert is None or not e or e.startswith('nein'):
        return None
    return [dienst, rolle, wert, e]


def mm_main(L, fehler=None):
    """main() (15-min-Lauf) -> (lauf, eingang, ausgang) aus den lokalen Namen L (nur die hier genannten; nie E)."""
    lauf = L.get('_jetzt0') if isinstance(L.get('_jetzt0'), dt.datetime) else dt.datetime.now().astimezone()
    marken, schalter_aus = mm_lage()
    ein = {'art': '15min', 'marken': marken}
    if schalter_aus:
        ein['schalter_aus'] = schalter_aus
    S = L.get('S')
    if isinstance(S, dict):
        ein['ha'] = dict((k, mm_zustand(k, S.get(e) if e is not None else None, lauf)) for k, e in mm_rollen() if k in MM_HA_15)
    lz = L.get('_lz')
    if isinstance(lz, dict):
        ein['live_json'] = dict((k, lz.get(k)) for k in ('aktiv', 'letzt', 'schatten') if k in lz)
    j_lg = L.get('_j_lg')
    ein['uhr'] = {'live_frisch_t': L.get('_t_lf'), 'ladegrenze': j_lg.isoformat() if hasattr(j_lg, 'isoformat') else None}
    aus = {'ende': ('ausnahme: %s' % fehler) if fehler else 'ok'}
    if fehler:
        aus['gemerkt'] = 'bis zur Ausnahme'
    ziel = L.get('ziel')
    if 'ziel' in L:
        aus.update(ziel=ziel, warum=L.get('warum'), quelle=mm_quelle(L, False, marken), grund=L.get('grund'), ist=L.get('ist_modus'),
                   abweichung=L.get('abweichung'), scharf=L.get('scharf'), live_aktiv=L.get('live_aktiv'))
    d = []
    x = mm_dienst('select_option', 'd2.modus', ziel, L.get('geschrieben')) if L.get('abweichung') else None
    if x:   # 'nein' allein = Ziel nicht unter den Optionen: nicht geschrieben
        d.append(x)
    if 'pw_geschrieben' in L:
        aus['leistung'] = {'soll': L.get('pw_soll'), 'grund': L.get('pw_grund'), 'geschrieben': L.get('pw_geschrieben')}
        x = mm_dienst('number.set_value', 'd2.last_w', L.get('pw_soll'), L.get('pw_geschrieben'))
        if x and ziel == VERT_AUFTRAG['supply']:   # liefern: erst die Leistung, dann der Modus (wie main)
            d.insert(0, x)
        elif x:
            d.append(x)
    if 'lg_geschrieben' in L:
        aus['ladegrenze'] = {'soll': L.get('lg_soll'), 'grund': L.get('lg_grund'), 'geschrieben': L.get('lg_geschrieben')}
        x = mm_dienst('number.set_value', 'd2.ladegrenze', L.get('lg_soll'), L.get('lg_geschrieben'))
        if x:
            d.append(x)
    aus['dienste'] = d
    aus['dateien'] = [n for n, k in (('leistung.csv', '_pwf'), ('ladegrenze.csv', 'lgf'), ('log.csv', 'logf')) if k in L]
    if 'sf_folge' in L:
        aus['schreibfehler'] = [L.get('sf_folge'), L.get('sf_letzter'), L.get('sf_seit')]
        if L.get('scharf'):
            aus['dateien'].append('schreibfehler.json')
    if 'ziel' in L:
        aus['mqtt'] = 'base' in L   # versucht: ecoflow_ost_manager/state {ziel} und .../attr (nur mit MQTT_USER)
    aus['d2'] = d2_mm(L.get('_D2'))   # ABSICHT_D2_V1: ausgang.d2 {status, weg, marker, kanal, gleich}
    return lauf, ein, aus


def mm_live(L, fehler=None):
    """live_lauf() -> (lauf, eingang, ausgang) aus den lokalen Namen L und dem, was mm_merke_g / mm_merke festhielten."""
    jetzt = L.get('jetzt') if isinstance(L.get('jetzt'), dt.datetime) else dt.datetime.now().astimezone()
    marken, schalter_aus = mm_lage()
    rollen = {}
    for k, e in mm_rollen():
        if e is not None:
            rollen.setdefault(e, []).append(k)   # zwei Rollen auf einer Entity: beide
    ha = {}
    for eid, s in _MM.get('g') or []:
        for k in rollen.get(eid, ['?']):
            ha[k] = mm_zustand(k, s, jetzt, True)
    ein = {'art': 'live', 't': L.get('t'), 'ha': ha, 'marken': marken}
    if schalter_aus:
        ein['schalter_aus'] = schalter_aus
    vor = _MM.get('live_json')
    if isinstance(vor, dict):   # nur was live_entscheid liest; das Alter des byd-Laufs rechnet sich aus seinem lauf und der Uhr dieses Laufs
        ein['live_json'] = dict((k, vor[k]) for k in MM_LIVE_JSON if k in vor)
    elif vor is not None:
        ein['live_json'] = vor
    aus = {'ende': ('ausnahme: %s' % fehler) if fehler else 'ok'}
    if fehler:
        aus['gemerkt'] = 'bis zur Ausnahme'
    aus.update(aktiv=L.get('aktiv'), war=L.get('war'), grund=L.get('grund'), quelle=mm_quelle(L, True, marken), scharf=L.get('scharf'))
    if 'ziel' in L:
        aus['ziel'] = L.get('ziel')
    d = []
    if 'aktiv' in L and L.get('aktiv') != L.get('war'):
        if L.get('aktiv') and '_pw' in L:   # pw_txt = ' . Leistung <W> W: <Ergebnis>' -> nur das Ergebnis, wie im 15-min-Lauf
            pt = str(L.get('pw_txt') or '')
            x = mm_dienst('number.set_value', 'd2.last_w', L.get('_pw'), pt.split(' W: ', 1)[1] if ' W: ' in pt else pt)
            if x:
                d.append(x)
        x = mm_dienst('select_option', 'd2.modus', L.get('ziel'), L.get('geschrieben')) if 'ziel' in L else None
        if x:
            d.append(x)
    aus['dienste'] = d
    nach = L.get('z')
    if isinstance(nach, dict) and isinstance(vor, dict):
        aus['live_json'] = dict((k, nach.get(k)) for k in sorted(nach) if (k not in vor or nach.get(k) != vor.get(k))
                                and not (k == 'grund' and nach.get(k) == aus['grund']) and not (k == 'letzt' and nach.get(k) == L.get('t')))   # letzt = t
        weg = sorted(k for k in vor if k not in nach)
        if weg:
            aus['live_json_weg'] = weg
    aus['dateien'] = [n for n, k in (('live.csv', 'lf'), ('live.json', 'tmp')) if k in L]
    aus['d2'] = d2_mm(L.get('_D2L'))   # ABSICHT_D2_V1: ausgang.d2 {status, weg, marker, kanal, gleich}
    return jetzt, ein, aus


def mm_ende(art, L):
    """Merker am Ende von live_lauf() bzw. main(): baut die Zeile aus den lokalen Namen L (nur die genannten, kopiert) und haelt sie fuer
    mm_abschluss. Wirft nie, druckt nie."""
    try:
        _MM['ende'] = (mm_live if art == 'live' else mm_main)(L)
    except Exception as e_:
        _MM['status'] = ('FEHLER %s: %s' % (type(e_).__name__, e_))[:160]


def mm_abschluss():
    """im finally um main(): schreibt die EINE Zeile des Laufs. Ohne mm_ende und ohne Ausnahme (ohne Ding) keine Zeile; mit --selftest nie.
    Nach einer Ausnahme (auch ABBRUCH) eine Zeile mit ende 'ausnahme: <Typ>' aus dem, was bis dahin gemerkt war. -> Status; wirft nie."""
    try:
        if not MM_AN or '--selftest' in sys.argv:
            return 'aus'
        fehler = sys.exc_info()[0]
        e = _MM.get('ende')
        if fehler is not None:
            e = (mm_live if '--live' in sys.argv else mm_main)({}, getattr(fehler, '__name__', 'Ausnahme'))
        elif e is None:
            return 'keine Zeile'
        _MM['status'] = mm_schreiben(MM_ORDNER, e[0], VERSION, sys.argv[1:], e[1], e[2])
        return _MM['status']
    except Exception as e_:
        return ('FEHLER %s: %s' % (type(e_).__name__, e_))[:160]


# ---- MM_ENDE ----
if __name__ == '__main__':
    try:   # MANAGER_MITSCHNITT_V1 (Ausnahme 3): die Zeile des Laufs, auch nach ABBRUCH/Ausnahme
        main()
    finally:
        mm_abschluss()
