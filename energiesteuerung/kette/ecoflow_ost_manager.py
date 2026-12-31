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


def __getattr__(name):   # PRUEFTEIL_V1: der Selbsttest liegt in basis/pruef/ecoflow_ost_manager_teil.py und kommt erst, wenn jemand ihn braucht
    if name not in ('selftest', 'test_sperre_selftest', 'ew8_selftest', 'ew7n_selftest', 'd2_selftest'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'basis', 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'ecoflow_ost_manager', name)


def main():
    if '--selftest' in sys.argv:
        __getattr__('selftest')()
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
