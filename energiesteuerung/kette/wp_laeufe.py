#!/usr/bin/env python3
# -*- coding: ascii -*-
"""wp_laeufe.py -- LAEUFE_V1 (23.09.2026) -- das Lauf-Protokoll der WP, fuer Betreiber in Klartext.

  Betreiber 23.09.: "mach weiter - am besten sind fuer mich dann sichtbar aber keine begriffe wie tier 2 oder so".
  Je beendetem WP-Lauf (SG4 an -> aus) eine Zeile: Start, Ende, Dauer, Verdichter-Minuten, Puffer unten (ISG) Start -> hoechster
  Wert, WPM-Ziel, Dreiklang Start -> Ende, Akku Start -> Ende (kWh), Netzbezug im Lauf, Stopp-Art (weich/hart aus den Zaehlern
  STOPPZAEHLER_V1) und der nachgerechnete Stopp-Grund aus den Messwerten 5 s vor dem Stopp. Den Sonnenstand rechnet das Skript
  selbst (HA zeichnet sun.sun elevation nicht auf -- die Nachlese in bau_stopplan.py lag daran falsch), Ort aus /api/config.

  Anzeige: sensor.wp_letzter_lauf -- State = Klartext des letzten Laufs (oder "laeuft seit ..."), Attribute laeufe (die
  letzten 10), heute, status (Fehlerkanal, unabhaengig vom Betrieb). Der Verlauf des Sensors in HA zeigt jeden Lauf als Zeile.
  REST-gepostet -> nach einem HA-Neustart bis zum naechsten Lauf (15 min) weg; jeder Lauf postet neu.
  Zustand ~/wp_laeufe/laeufe.json (atomar, letzte 60 Laeufe) + ~/wp_laeufe/laeufe.csv (je neuem Lauf eine Zeile).
  READ ONLY am Aktor: schreibt nur den eigenen Sensor. Kein Leser im Regelkreis.

  . ~/.wp_env && ~/wp/bin/python -B ~/wp_laeufe.py                 Dry-Run: zeigt, schreibt nichts
  . ~/.wp_env && ~/wp/bin/python -B ~/wp_laeufe.py --apply         Zustand + Sensor schreiben
  . ~/.wp_env && ~/wp/bin/python -B ~/wp_laeufe.py --apply --cron  still (Cron 9-59/15)
  ~/wp/bin/python -B ~/wp_laeufe.py --selftest
rc 0 ok . 1 Abbruch . 2 Status FEHLER (Sensor trotzdem geschrieben)
V2 (23.09.2026): 'Waechter' heisst im Projekt der Systemcheck -- ein Stopp ohne Zaehler kommt vom Heartbeat oder von Hand.
  Jede Zeile traegt ihre Version; Zeilen einer aelteren Fassung im 30-h-Fenster werden neu gerechnet (CSV nur fuer neue Laeufe).
V3 (24.09.2026): (a) die Stopp-Gruende von STOPZIEL_V3 (scharf 24.09. 16:47:13): 'Ruecklauf am Ziel' (ISG-Ruecklauf >= Ziel - 1 K)
  und 'WP satt' (Verdichter aus, spaeter als 30 min nach SG4 an). (b) Strom und Waerme je Lauf: Strom = Integral des 3EM
  (sensor.wp_leistung_gemessen) von SG4 an bis aus; Waerme = Pufferinhalt 30 min nach dem Stopp minus 5 min vor dem Start plus
  Stehverlust 0,71 kWh/h (STAND 1.2) -- ein Richtwert: Heizkreise und Solar sind nicht herausgerechnet, die Laufminuten der
  Heizkreispumpen stehen daneben. Eine Zeile ist erst 'final', wenn 30 min nach dem Stopp vergangen sind; bis dahin wird sie je
  Lauf neu gerechnet ('Waerme folgt'). Final -> eine Zeile in ~/wp_laeufe/energie.csv (laeufe.csv bleibt unveraendert im Aufbau).
V4 (24.09.2026): unter 2 h Verdichterzeit keine Waermezahl (Anzeige 'Lauf zu kurz fuer eine Waermezahl', waerme_je_kwh leer);
  gemessen: der 32-min-Lauf vom 23.09. ergab 16,6 kWh aus 1,38 kWh -- Schichtung, nicht Energie (Div. 230).
V5 (27.09.2026, Div. 278, SATT_TEXT_V1): die Stopp-Gruende von STOPZIEL_V4 (scharf 26.09. 19:58:36). Die Vorlage stoppt am
  gelernten Satt-Punkt: Ruecklauf >= satt_ruecklauf_c (sensor.modell, 55..62 C) oder WP satt; das WPM-Ziel liest sie nicht mehr
  (es folgt unter SG4 der Heizkurve, Falle 37). Ab dann: Klausel 'ruecklauf' = 'Ruecklauf am Satt-Punkt (x C, gelernt y C)' mit
  dem Wert, den sensor.modell zur Stoppzeit trug (History mit Attributen); fehlt er, keine Klausel (die Vorlage stoppt dann nur
  an 'WP satt'). Die Klausel 'ziel' (unten >= WPM-Ziel - 2 K) entfaellt ab STOPZIEL_V4. Vorher gerechnete Stopps unveraendert.
  Den Klausel-Namen 'ruecklauf' liest der Kern (modell.py, Laufbilanz) -- er bleibt.
V6 (27.09.2026, Div. 280/277, SATT5_TEXT_V1): die Klausel 'WP satt' nach STOPZIEL_V5. Ab dessen Scharfschaltung zaehlt als satt:
  der Verdichter ging in der Sitzung aus, mind. 2 min nach SG4 an (V4: 30 min -- der 17-min-Lauf 27.09. 12:58 hing 3 h), oder
  Verdichter und SG4 standen beim Stopp beide >= 20 min unveraendert (Pegel-Rueckfall der Vorlage). Den Zeitpunkt liest das
  Skript seit V10 aus der Konstante STOPZIEL5_STEMPEL (Quelle: die Rueckweg-Datei des Patches mit Schluessel 'stopziel5',
  Feld 'stempel', Ortszeit; bis V9 dort gelesen, fehlte sie, galt V4). Vorher gerechnete Stopps unveraendert. Den schnellen Stopp macht die Steuerung (SATT_STOPP_V1,
  Verdichter 5 min aus -> Zaehler weich), die Klausel ist dieselbe. Nach einem Rueckbau auf V4 rechnet der Text weiter nach V5
  (nur Anzeige; die Rueckweg-Datei ist zugleich der Rueckbau-Eingang).
V7 (28.09.2026, Div. 264 Schritt 2, HEIZKREIS_ABZUG_V1): die Waerme je Lauf mit den Kern-Werten statt 0,71 kWh/h flach.
  Waerme = Pufferinhalt nach - vor + Stehverlust + Hauskreis: Stehverlust = K_STEH x (T_mittel - 20) je h, T_mittel = 23 +
  Dreiklang/4,641 (Mittel aus vor und nach, die Form der Fortschreibung und des Kerns); Hauskreis = Nachtrate x Pumpenminuten
  im Fenster. Beides aus ~/modell/parameter.json (modell.py: k_steh_kwh_h_k, hk_haus_nacht_kwh_h), je nur mit Status OK und
  in den Schranken des Kerns. Das Kern-Modell gilt nur mit BEIDEN Werten: K_STEH allein (0,53 statt 0,71 kWh/h bei 56 C)
  machte die Waerme kleiner, obwohl die Kreis-Entnahme fehlt -- dann rechnet V7 wie V6 (0,71 flach). So schaltet der Kern
  um, sobald er den Hauskreis kennt (n >= 5), ohne neuen Einbau. Grenzen: die Nachtrate ist tags zu klein (der Kreis
  faehrt nachts abgesenkt), der NG-Kreis ist nicht messbar (nur seine Minuten), Solar und Holz sind nicht herausgerechnet.
  Neu je Zeile hk_haus_kwh und waerme_modell (welches Modell, mit n); energie.csv bekommt die zwei Spalten hinten -- der
  alte Kopf wird beim ersten Schreiben einmal nachgezogen (Kopie .bak_<stempel>_kopf_v6, alte Zeilen um zwei leere Felder
  verlaengert); ein fremder Kopf -> nichts angehaengt, Status FEHLER. laeufe.csv und der Sensor bleiben, wie sie waren.
V8 (05.10.2026, Review M-05, DELLE_3H_V1): die Waerme 3 h nach dem Stopp statt 30 min. In den ersten 30 min faellt der
  Dreiklang nach jedem Lauf um 6,5-10,7 kWh, ohne dass so viel abfliessen kann (Schichtung, Div. 230/252); gemessen 05.10.
  (sc43 --probe, Stehverlust zurueckgerechnet): -10,3 / -13,7 / -14,4 / -14,6 kWh bei +30/60/90/120 min, danach hebt Solar.
  3 h ist dieselbe Ruhezeit wie die Abgleich-Sperre des Verteilers und die Platz-Eichung des Kerns (eine Regel). Faellt in
  das Fenster ein neuer Lauf, gibt es keine Waermezahl ('Folgelauf im Fenster'). Zeilen bis V7 in energie.csv tragen den
  30-min-Wert -- der Kern nimmt sie fuer den Guetegrad nicht (modell.py GUETE_3H_V1). Widerlegt, wenn ein Lauf ohne Solar,
  Holz und NG-Kreis zwischen 2 und 3 h nach dem Stopp deutlich mehr verliert als Stehverlust und Hauskreis.
V9 (12.10.2026, Div. 295, WAERME_ISG_V1): die Waerme, die der Lauf ZEIGT, ist die gemessene der ISG statt der Waermezahl des
  Puffers (die misst beim Laden die Schichtung: 11.10. 17 statt 57 kWh). isg_waerme_kwh = der Waermezaehler der WP (Rolle wp.waerme_heizen_kwh)
  75 min nach dem Stopp minus beim Start (die ISG schreibt stuendlich, 1 kWh); gueltig nur ohne Folgelauf darin und mit
  ISG-Strom/3EM 0,6..1,1 (sonst zaehlte die ISG nicht -- bis 08.10. so, Falle 32). Dieselbe Regel wie der Kern (modell.py
  GUETE_ISG_V1). Text 'Strom x kWh -> Waerme y kWh (xz)' ohne '~', vorher 'Waerme folgt', ohne gueltigen Wert 'Waerme nicht
  gezaehlt'. heute.waerme_kwh = Summe der ISG-Waerme; heute.strom_kwh und netz_kwh zaehlen den laufenden Lauf mit (der
  Sonnenanteil der Anzeige stand sonst im Lauf auf 0). Die Waermezahl des Puffers bleibt als Rohwert in energie.csv (Kopf
  unveraendert). Rueckweg sed -i 's/^WAERME_ISG = True/WAERME_ISG = False/' ~/wp_laeufe.py
"""
# ROLLEN_WL_V1 (10.11.2026, e1011d, OPTIMIEREN 4 Schritt 3 = Zielbild E1): die Entities der Lauf-Chronik ueber Rollen aus ~/anlage
#   (Katalog V7 der Nacht); fehlt eine Rolle am Standort, fragt die Chronik eine Entity, die es nicht gibt (wie ein toter Sensor). Rechnung gleich.
# ZUSTAND_URL_V1 (09.12.2026, Buendel e5412b, Vertrag SCHNITT_47 A2; Rueckweg ein --zurueck e5412b): steht in der Umgebung ZUSTAND_URL (nur in der
#   App, nur in einem Lauf, dessen Schreiber frei ist: das Schreibtor), geht das POST /api/states/<eid> von HA.post_state dorthin; gelesen
#   wird weiter ueber HASS_URL. Ohne ZUSTAND_URL (Rechner, Schatten der App) Byte fuer Byte wie vorher. Wie basis/ha.py ZUSTAND_URL_V1.
import argparse, csv, datetime as dt, json, math, os, shutil, sys, time
from basis import anlage as basis_anlage   # ROLLEN_WL_V1 (nur B)
def _rolle(schluessel):   # ROLLEN_WL_V1 (nur B): Schluessel -> entity_id aus ~/anlage; Rolle fehlt am Standort -> eine Entity, die es nicht gibt (Lesen scheitert wie bei einem toten Sensor)
    try:   # ROLLEN_WL_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_WL_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_WL_V1 (nur B)
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLEN_WL_V1 (nur B)

VERSION = 'LAEUFE_V12'   # V12 DECKE_KLAUSEL_V1 (17.12.2026, Paket 17 Punkt 2): DECKE_EINE an (folgt dem Treiber TREIBER_GERAET_V7 WP_DECKE_EINE); ein harter Stopp an der Decke des frischen Plans (unter der Einstellung: die gelernte Decke band) traegt die Klausel decke_plan -- der Satt-Lerner (modell.py DECKE_ZENSIERT_V1) fuehrt ihn als zensierten Fall; Text und Grund unveraendert . V11 BILANZ_WEG_V1 (10.11.2026, e1011l, Div. 350): die Klausel 'Tagesprognose negativ, Akku lieferte' und ihre Lesung sensor.energiebilanz_rest entfallen -- den Helfer gibt es in HA seit 13./14.10. nicht mehr, die Klausel konnte nie mehr erscheinen (gelesen wurde 0,0); nur Text, keine Steuerung
OUTDIR = os.path.expanduser('~/wp_laeufe')
SENSOR = _rolle('aus.wp_letzter_lauf')
RUECK_H = 30.0
MAX_ATTR = 10
MAX_DATEI = 60
STOPPLAN_AB = dt.datetime(2026, 9, 23, 19, 27, 2, tzinfo=dt.timezone(dt.timedelta(hours=2)))   # STOPPLAN_V1 scharf
STOPZIEL3_AB = dt.datetime(2026, 9, 24, 16, 47, 13, tzinfo=dt.timezone(dt.timedelta(hours=2)))  # STOPZIEL_V3 scharf
STOPZIEL4_AB = dt.datetime(2026, 9, 26, 19, 58, 36, tzinfo=dt.timezone(dt.timedelta(hours=2)))  # V5: STOPZIEL_V4 scharf
SATT_RL_MIN, SATT_RL_MAX = 55.0, 62.0   # V5: dieselben Grenzen wie die Stopp-Vorlage STOPZIEL_V4
SATT_MIN = 30              # STOPZIEL_V3: Verdichter aus, spaeter als 30 min nach SG4 an
SATT5_FLANKE_S = 120       # V6 STOPZIEL_V5: Aus-Flanke mind. 2 min nach SG4 an
SATT5_PEGEL_S = 1200       # V6 STOPZIEL_V5: Verdichter und SG4 beide >= 20 min unveraendert
VOR_MIN, NACH_MIN = 5, 180  # Pufferinhalt vor dem Start / nach dem Stopp (V8: 3 h, ruhige Schichtung wie Verteiler und Kern)
STEHVERLUST_KWH_H = 0.71   # STAND 1.2, Anker bei 55-57 C
MIN_VERD_WAERME = 60       # V4: unter 2 h Verdichterzeit misst der Dreiklang Schichtung, keine Energie (23.09.: 32 min -> 'x12,0')
KERN_PFAD = '~/modell/parameter.json'   # V7: K_STEH und Hauskreis aus dem Kern (modell.py, Div. 264)
K_STEH_GRENZEN, HK_GRENZEN = (0.005, 0.05), (0.05, 10.0)   # V7: dieselben Schranken wie der Kern (modell.py HK)
T_ZAEHL_C, KWH_JE_K, T_BEZUG_C = 23.0, 4.641 * basis_anlage.puffer_faktor(), 20.0   # V7: T_mittel = 23 + kWh/4,641, Bezug 20 C (FORTSCHREIBUNG 2.3); PUFFER_LITER_V1: x Groesse des Puffers (Angabe volumen_l, sonst genau 1)

E_SG4 = _rolle('wp.sg4')
E_VERD = _rolle('wp.verdichter')
E_HART = _rolle('zaehler.wp_stopp_hart')
E_WEICH = _rolle('zaehler.wp_stopp_weich')
E_NETZ = _rolle('netz.w')
E_LAD = _rolle('akku.lade_w')
E_ENTL = _rolle('akku.entlade_w')
E_SOC = _rolle('akku.soc')
E_RES = _rolle('akku.floor_wp')
E_OHM = _rolle('heizstab.w')
E_STOPNETZ = _rolle('regler.wp_stop_netzbezug')
E_PB = _rolle('wp.puffer_c')
E_PZ = _rolle('wp.puffer_soll_c')
E_SGST = _rolle('wp.sg_zustand')
E_DREI = _rolle('puffer.inhalt_kwh')
E_DECKE = _rolle('regler.wp_puffer_stopp_kwh')
E_RESERVE = _rolle('regler.wp_akku_reserve')
E_VT = _rolle('aus.verteiler')
E_RL = _rolle('wp.ruecklauf_c')
E_PEL = _rolle('wp.leistung_gemessen_w')
E_HK_HAUS = _rolle('hk.pumpe')
E_HK_NG = _rolle('ng.pumpe')
E_MODELL = _rolle('aus.modell')   # V5: satt_ruecklauf_c, den die Stopp-Vorlage liest
E_ISG_W = _rolle('wp.waerme_heizen_kwh')   # V9 WAERME_ISG_V1
E_ISG_S = _rolle('wp.strom_heizen_kwh')
WAERME_ISG = True   # V9 (12.10.2026): Rueckweg sed -i 's/^WAERME_ISG = True/WAERME_ISG = False/' ~/wp_laeufe.py -- Text und heute wie V8
DECKE_EINE = True   # DECKE_EINE_V1 (16.12.2026, Bau 3 C1): die Decke im Stopp-Grund ist die des Treibers -- min(Einstellung, attr decke_kwh des frischen Plans). Rueckweg sed -i 's/^DECKE_EINE = True/DECKE_EINE = False/' ~/wp_laeufe.py -- nur die Einstellung wie V9
#   (V12, 17.12.2026: wieder an -- folgt dem Treiber TREIBER_GERAET_V7 WP_DECKE_EINE; DECKE_RATSCHE_V1 hatte beide aus, bis der Lerner zensiert)
DECKE_KLAUSEL = True   # DECKE_KLAUSEL_V1 (V12): harter Stopp, Dreiklang ueber der Decke des frischen Plans und diese unter der Einstellung (die gelernte Decke
#   band, nicht die des Betreibers) -> Klausel 'decke_plan' (nur in klauseln; Grund und Text unveraendert). Leser: modell.py DECKE_ZENSIERT_V1 (zensierter
#   Satt-Fall). Rueckweg sed -i 's/^DECKE_KLAUSEL = True/DECKE_KLAUSEL = False/' ~/wp_laeufe.py (keine Klausel: der Lerner sieht keine Decke-Stopps)
AKKU_TOT = True   # AKKU_TOT_V1 (06.11.2026, Review Anzeige): ein toter BYD-Ladezustand ist kein Wert (vorher 0 % -> 'Akku-Reserve erreicht (0 % ...)'); harter Stopp bei toter Akku-Quelle sagt 'Akku-Quelle tot'. Rueckweg sed -i 's/^AKKU_TOT = True/AKKU_TOT = False/' ~/wp_laeufe.py
ISG_NACH_MIN, ISG_Q = 75, (0.6, 1.1)   # V9: wie modell.py GUETE isg_nach_min / isg_strom_q
DETAIL = [E_VERD, E_HART, E_WEICH, E_NETZ, E_LAD, E_ENTL, E_SOC, E_RES, E_OHM, E_STOPNETZ, E_PB, E_PZ, E_SGST, E_DREI,
          E_DECKE, E_RESERVE, E_RL]
ENERGIE = [E_PEL, E_HK_HAUS, E_HK_NG, E_ISG_W, E_ISG_S]
TOT = ('unavailable', 'unknown', '', None)

GRAD = '\u00b0C'
STRICH = '\u2013'
PUNKT = ' \u00b7 '
TAGE = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So']


# ---------------- Hilfen ----------------
def zeit(s):
    return dt.datetime.fromisoformat(str(s).replace('Z', '+00:00')).astimezone()


def iso(t):
    return t.isoformat(timespec='seconds') if t else None


def zahl(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def de(x, n=1):
    """deutsches Zahlformat"""
    return ('%.*f' % (n, x)).replace('.', ',')


def bei(serie, t):
    """Zustand, der zum Zeitpunkt t galt (serie = [(t, state, attrs)] aufsteigend)"""
    w = None
    for tt, s, a in serie:
        if tt <= t:
            w = (s, a)
        else:
            break
    return w


def wert(serie, t):
    w = bei(serie, t)
    return zahl(w[0]) if w else None


def integral_kwh(serie, a, b, nur_positiv=True):
    """Stufenfunktion W ueber [a, b] -> kWh"""
    if not serie or b <= a:
        return 0.0
    s = 0.0
    punkte = [(a, wert(serie, a))] + [(tt, zahl(st)) for tt, st, _ in serie if a < tt < b]
    for k, (tt, v) in enumerate(punkte):
        t2 = punkte[k + 1][0] if k + 1 < len(punkte) else b
        if v is None:
            continue
        if nur_positiv:
            v = max(0.0, v)
        s += v * (t2 - tt).total_seconds() / 3600.0 / 1000.0
    return s


def an_minuten(serie, a, b, an_wert='on'):
    if not serie or b <= a:
        return 0.0
    s = 0.0
    w0 = bei(serie, a)
    punkte = [(a, w0[0] if w0 else None)] + [(tt, st) for tt, st, _ in serie if a < tt < b]
    for k, (tt, st) in enumerate(punkte):
        t2 = punkte[k + 1][0] if k + 1 < len(punkte) else b
        if st == an_wert:
            s += (t2 - tt).total_seconds() / 60.0
    return s


def luecke_min(serie, a, b):
    """Minuten ohne Zahl (unavailable/unknown) oder vor dem ersten Punkt in [a, b]"""
    if b <= a:
        return 0.0
    punkte = [(a, wert(serie, a))] + [(tt, zahl(st)) for tt, st, _ in serie if a < tt < b]
    return sum(((punkte[k + 1][0] if k + 1 < len(punkte) else b) - tt).total_seconds() / 60.0
               for k, (tt, v) in enumerate(punkte) if v is None)


def verdichter_aus_seit(serie, t):
    """steht der Verdichter zum Zeitpunkt t: seit wann (Zeit des letzten Wechsels auf off); sonst None"""
    seit, vor = None, None
    for tt, st, _ in serie:
        if tt > t:
            break
        if st == 'off' and vor != 'off':
            seit = tt
        elif st != 'off':
            seit = None
        vor = st
    return seit


def satt_rl_bei(md, t):
    """V5: satt_ruecklauf_c, den sensor.modell zum Zeitpunkt t trug (md = [(t, state, attrs)]), nur 55..62 C wie die
    Vorlage; sonst None."""
    w = bei(md or [], t)
    x = zahl((w[1] or {}).get('satt_ruecklauf_c')) if w else None
    return x if (x is not None and SATT_RL_MIN <= x <= SATT_RL_MAX) else None


_AB5 = {}


# STOPZIEL5_FEST_V1 (15.10.2026, b1510c, Div. 298): die Scharfschaltzeit von STOPZIEL_V5 als Konstante mit Quelle --
#   ~/rueckweg_wptpl_20260927_170633.json (4.390 B, md5 4c288fd46584d444a864e50b2dea7a00), Feld 'stempel', Ortszeit; die
#   einzige der 15 Rueckweg-Dateien mit Schluessel 'stopziel5' (M1 e und grep 15.10.). Die Datei-Suche lag seit dem
#   Aufraeumen 02.10. ins Leere (Datei im Archiv) -> Klausel 'satt' fehlte; H1 holte die Datei 15.10. 08:40 zurueck.
STOPZIEL5_STEMPEL = '20260927_170633'


def stopziel5_ab():
    if 'wert' not in _AB5:
        _AB5['wert'] = dt.datetime.strptime(STOPZIEL5_STEMPEL, '%Y%m%d_%H%M%S').astimezone()
    return _AB5['wert']


def kern_heizkreis_lesen(pfad):
    """V7: K_STEH und Hauskreis-Nachtrate aus ~/modell/parameter.json -> dict k_steh, k_n, k_status, hk, hk_n, hk_status,
    stand, grund. Ein Wert gilt nur mit Status 'OK...' und in den Schranken des Kerns, sonst None. Wirft nicht."""
    r = {'k_steh': None, 'k_n': None, 'k_status': None, 'hk': None, 'hk_n': None, 'hk_status': None, 'stand': None, 'grund': None}
    try:
        d = json.load(open(os.path.expanduser(pfad)))
        p = d.get('parameter') or {}
        r['stand'] = d.get('stand')
    except Exception as e:
        r['grund'] = 'Kern unlesbar: %s' % type(e).__name__
        return r
    for key, feld, (lo, hi) in (('k_steh_kwh_h_k', 'k', K_STEH_GRENZEN), ('hk_haus_nacht_kwh_h', 'hk', HK_GRENZEN)):
        x = p.get(key) if isinstance(p.get(key), dict) else {}
        w, st = zahl(x.get('wert')), (str(x.get('status')) if x else 'fehlt im Kern')
        r[feld + '_status'] = st[:80]
        if st.startswith('OK') and w is not None and lo <= w <= hi:
            r['k_steh' if feld == 'k' else 'hk'], r[feld + '_n'] = w, x.get('n')
        elif st.startswith('OK'):
            r[feld + '_status'] = ('Wert %s ausserhalb %s..%s' % (x.get('wert'), lo, hi))[:80]
    return r


def waerme_modell(kh):
    """V7: (k_steh, hauskreis, text). Das Kern-Modell nur mit BEIDEN Werten; sonst (None, None, Grund) = wie V6. Rein."""
    kh = kh or {}
    k, r = kh.get('k_steh'), kh.get('hk')
    if k is not None and r is not None:
        return k, r, 'Kern: K_STEH %.4f (n %s) + Hauskreis %.2f kWh/h (n %s)' % (k, kh.get('k_n'), r, kh.get('hk_n'))
    if kh.get('grund'):
        g = kh['grund']
    elif k is None:
        g = 'K_STEH %s' % (kh.get('k_status') or 'fehlt')
    else:
        g = 'Hauskreis %s' % (kh.get('hk_status') or 'fehlt')
    return None, None, 'fest 0.71 kWh/h, ohne Hauskreis (%s)' % g[:90]


def ist_satt(an, seit, tx):
    """V6: die Satt-Klausel der Vorlage, die zur Stoppzeit tx galt (V3/V4: Aus-Flanke >= 30 min nach SG4 an; V5 s. oben)"""
    if an is None or seit is None:
        return False
    ab5 = stopziel5_ab()
    if ab5 is not None and tx >= ab5:
        return (seit >= an + dt.timedelta(seconds=SATT5_FLANKE_S)
                or (tx - seit >= dt.timedelta(seconds=SATT5_PEGEL_S) and tx - an >= dt.timedelta(seconds=SATT5_PEGEL_S)))
    return seit >= an + dt.timedelta(minutes=SATT_MIN)


def sonnenhoehe(t, lat, lon):
    """Sonnenhoehe in Grad (NOAA-Naeherung, geometrisch, +/- 0,5 Grad) -- HA zeichnet elevation nicht auf"""
    u = t.astimezone(dt.timezone.utc)
    doy = u.timetuple().tm_yday
    h = u.hour + u.minute / 60.0 + u.second / 3600.0
    g = 2 * math.pi / 365.0 * (doy - 1 + (h - 12) / 24.0)
    d = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g)
         - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    eq = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    ha = math.radians((h * 60.0 + eq + 4.0 * lon) / 4.0 - 180.0)
    la = math.radians(lat)
    return math.degrees(math.asin(math.sin(la) * math.sin(d) + math.cos(la) * math.cos(d) * math.cos(ha)))


# ---------------- HA ----------------
class HA:
    def __init__(self):
        self.url = os.environ.get('HASS_URL', '').rstrip('/')
        self.tok = os.environ.get('HASS_TOKEN', '')
        if not self.url or not self.tok:
            raise RuntimeError('HASS_URL/HASS_TOKEN fehlen -- . ~/.wp_env vergessen?')
        import requests
        self.r = requests
        self.h = {'Authorization': 'Bearer ' + self.tok, 'Content-Type': 'application/json'}

    def get(self, pfad, params=None, timeout=60):
        x = self.r.get(self.url + pfad, headers=self.h, params=params, timeout=timeout)
        if x.status_code != 200:
            raise RuntimeError('%s: HTTP %s' % (pfad[:60], x.status_code))
        return x.json()

    def state(self, eid):
        return self.get('/api/states/' + eid, timeout=20)

    def history(self, ids, t0, t1, attrs=False):
        Z = '%Y-%m-%dT%H:%M:%SZ'; utc = dt.timezone.utc
        q = {'filter_entity_id': ','.join(ids), 'end_time': t1.astimezone(utc).strftime(Z), 'significant_changes_only': '0'}
        if not attrs:
            q.update({'minimal_response': '', 'no_attributes': ''})
        S = {e: [] for e in ids}
        for l in self.get('/api/history/period/' + t0.astimezone(utc).strftime(Z), q, timeout=120):
            if not l:
                continue
            e = l[0]['entity_id']
            S[e] = [(zeit(x.get('last_updated') or x['last_changed']) if attrs else zeit(x['last_changed']), x.get('state'), x.get('attributes') or {})
                    for x in l]
        return basis_anlage.umkehren_reihen(S)   # UMKEHREN_V1 (ANLAGE_V8): umgekehrte Messwandler des Standorts -- hier, wo die Werte hereinkommen

    def post_state(self, eid, state, attrs):
        z = str(os.environ.get('ZUSTAND_URL') or '').strip().rstrip('/')   # ZUSTAND_URL_V1: das Schreibtor der App, sonst die eigene Adresse
        x = self.r.post((z or self.url) + '/api/states/' + eid, headers=self.h, timeout=20, data=json.dumps({'state': state, 'attributes': attrs}))
        if x.status_code not in (200, 201):
            raise RuntimeError('POST %s: HTTP %s %s' % (eid, x.status_code, x.text[:120]))
        return x.status_code


# ---------------- Laeufe erkennen ----------------
def laeufe_aus(sg4, t0):
    """-> (fertige [(an, aus)], laeuft_seit). Ein Neustart (unavailable/unknown zwischen zwei 'on') beendet keinen Lauf.
    Ein Lauf, der schon am Fensteranfang lief, hat keinen bekannten Start -> weggelassen."""
    fertig = []; an = None; start_unbekannt = False
    for k, (tt, s, _) in enumerate(sg4):
        if s == 'on':
            if an is None:
                an = tt; start_unbekannt = (k == 0 and tt <= t0 + dt.timedelta(seconds=5))
        elif s in TOT:
            continue
        else:
            if an is not None and not start_unbekannt:
                fertig.append((an, tt))
            an = None; start_unbekannt = False
    return fertig, (an if an is not None and not start_unbekannt else None)


# ---------------- ein Lauf ----------------
def stopp_grund(S, vt, t_aus, ort, zaehler, an=None, md=None):
    """Messwerte 5 s vor dem Stopp -> (art, grund, klauseln). Rechnet die Bedingungen des Stopp-Templates nach (STOPZIEL_V2 +
    STOPPLAN_V1) und die zwei harten Ausloeser der Steuerung. Nur Anzeige -- kein Leser im Regelkreis."""
    tx = t_aus - dt.timedelta(seconds=5)
    v = {e: wert(S.get(e, []), tx) for e in DETAIL}
    roh = {e: (bei(S.get(e, []), tx) or (None,))[0] for e in (E_NETZ, E_LAD, E_ENTL, E_SOC)}
    k = []
    netz, lad, ohm = v[E_NETZ] or 0.0, v[E_LAD] or 0.0, v[E_OHM] or 0.0
    entl, soc = v[E_ENTL] or 0.0, v[E_SOC] or 0.0
    res = v[E_RES] if v[E_RES] is not None else 100.0
    grenze = v[E_STOPNETZ] if v[E_STOPNETZ] is not None else 100.0
    if netz - lad - ohm > grenze:
        k.append(('netz', 'Netzbezug %d W (Grenze %d W)' % (round(netz - lad - ohm), round(grenze))))
    soc_ok = v[E_SOC] is not None or not AKKU_TOT   # AKKU_TOT_V1: ohne Ladezustand keine Akku-Klausel
    if soc_ok and soc < res and entl > 50:
        k.append(('akku', 'Akku an der Grenze f\u00fcrs Haus (%s %% unter %s %%)' % (de(soc, 0), de(res, 0))))
    sg = (bei(S.get(E_SGST, []), tx) or (None,))[0] == '4'
    pb, pz = v[E_PB], v[E_PZ]
    if sg and tx < STOPZIEL4_AB and pb is not None and pz is not None and pz >= 20.0 and pb >= pz - 2.0:   # V5: nicht mehr ab STOPZIEL_V4
        k.append(('ziel', 'Ziel erreicht (unten %s %s, Ziel %s %s)' % (de(pb), GRAD, de(pz, 0), GRAD)))
    if sg and tx >= STOPZIEL3_AB:
        rl = v.get(E_RL)
        if tx >= STOPZIEL4_AB:   # V5 SATT_TEXT_V1: Ruecklauf >= gelernter Satt-Punkt (sensor.modell zur Stoppzeit)
            srl = satt_rl_bei(md, tx)
            if srl is not None and rl is not None and rl >= srl:
                k.append(('ruecklauf', 'R\u00fccklauf am Satt-Punkt (%s %s, gelernt %s %s)' % (de(rl), GRAD, de(srl), GRAD)))
        elif pz is not None and pz >= 20.0 and rl is not None and rl >= pz - 1.0:
            k.append(('ruecklauf', 'R\u00fccklauf am Ziel (%s %s, Ziel %s %s)' % (de(rl), GRAD, de(pz, 0), GRAD)))
        seit = verdichter_aus_seit(S.get(E_VERD, []), tx)
        if ist_satt(an, seit, tx):   # V6: nach der Vorlage, die zur Stoppzeit galt
            k.append(('satt', 'WP satt (Verdichter seit %s aus)' % seit.strftime('%H:%M')))
    elev = sonnenhoehe(tx, ort[0], ort[1]) if ort else None
    plan_an = False
    decke_plan = False   # DECKE_KLAUSEL_V1
    v[E_DECKE] = basis_anlage.regler_angabe('regler.wp_puffer_stopp_kwh', v[E_DECKE])   # REGLER_UMZUG_V1: die Angabe des Hauses vor dem Regler
    w = bei(vt, tx)
    if w and w[1]:
        a = w[1]
        try:
            alter = (tx - zeit(a.get('stand'))).total_seconds() / 60.0
        except Exception:
            alter = 9999
        plan_an = alter <= 30 and str(a.get('status', '')).startswith('OK') and a.get('wp_freigabe') == 'an'
        if DECKE_EINE and alter <= 30 and str(a.get('status', '')).startswith('OK') and a.get('wp_freigabe') in ('an', 'aus'):   # DECKE_EINE_V1: wie der Treiber
            try:
                dk_ = float(a.get('decke_kwh'))
            except (TypeError, ValueError):
                dk_ = None
            if dk_ is not None and dk_ > 0 and (v[E_DECKE] is None or dk_ < v[E_DECKE]):
                v[E_DECKE] = dk_
                decke_plan = True   # DECKE_KLAUSEL_V1: die Decke des Plans (gelernt) band, nicht die Einstellung
    if elev is None:
        k.append(('?', 'Sonnenstand unbekannt (Ort fehlt)'))
    if any(r in TOT for r in roh.values()):
        k.append(('blind', 'Messwerte fehlten'))
    hart = []
    if v[E_DREI] is not None and v[E_DECKE] is not None and v[E_DREI] > v[E_DECKE]:
        hart.append('Puffer an der Decke (%s > %s kWh)' % (de(v[E_DREI], 0), de(v[E_DECKE], 0)))
    if v[E_RESERVE] is not None and soc_ok and soc < v[E_RESERVE] and entl > 50:
        hart.append('Akku-Reserve erreicht (%s %% unter %s %%)' % (de(soc, 0), de(v[E_RESERVE], 0)))
    if AKKU_TOT and not hart:   # AKKU_TOT_V1: kein Ausloeser nachrechenbar und eine Akku-Quelle tot -- der Text nennt die Tatsache, nicht die Ursache
        tot = [n for e, n in ((E_SOC, 'BYD-Ladezustand'), (E_ENTL, 'Fronius-Entladeleistung')) if roh.get(e) in ('unavailable', 'unknown')]
        if tot:
            hart.append('Ausl\u00f6ser nicht nachrechenbar, Akku-Quelle tot (%s ohne Wert)' % ' und '.join(tot))
    art = zaehler
    if art == 'hart':
        grund = ' + '.join(hart) or 'harter Stopp, Ausl\u00f6ser nicht nachrechenbar'
    elif art == 'weich':
        grund = ' + '.join(x[1] for x in k) or 'weicher Stopp, keine Bedingung nachrechenbar'
    else:
        grund = 'vom Heartbeat oder von Hand beendet' + ((' (' + ' + '.join(x[1] for x in k) + ')') if k else '')
    kl = [x[0] for x in k]
    if DECKE_KLAUSEL and art == 'hart' and decke_plan and v[E_DREI] is not None and v[E_DREI] > v[E_DECKE]:   # DECKE_KLAUSEL_V1
        kl.append('decke_plan')
    return art, grund, {'klauseln': kl, 'sonne_grad': round(elev, 1) if elev is not None else None, 'plan_an': plan_an}


def zaehler_art(S, t_aus):
    a, b = t_aus - dt.timedelta(seconds=5), t_aus + dt.timedelta(seconds=90)
    for e, name in ((E_HART, 'hart'), (E_WEICH, 'weich')):
        if any(a <= tt <= b for tt, _, _ in S.get(e, [])[1:]):
            return name
    return 'anders'


def energie(S, an, aus, jetzt=None, kh=None, folge=None):
    """Strom (3EM) im Lauf, Waerme als Richtwert aus dem Pufferinhalt vor/nach dem Lauf + Stehverlust (V3) + Hauskreis (V7:
    mit beiden Kern-Werten K_STEH x (T_mittel - 20) und Nachtrate x Pumpenminuten; sonst wie V3..V6 0,71 kWh/h flach)"""
    a, b = an - dt.timedelta(minutes=VOR_MIN), aus + dt.timedelta(minutes=NACH_MIN)
    final = jetzt is None or jetzt >= b + dt.timedelta(minutes=2)
    pel = S.get(E_PEL, [])
    strom = round(integral_kwh(pel, an, aus), 2) if pel else None
    p0 = wert(S.get(E_DREI, []), a)
    p1 = wert(S.get(E_DREI, []), b) if final else None
    hk = lambda e: int(round(an_minuten(S.get(e, []), a, b, 'Ein'))) if S.get(e) else None
    hk_min = hk(E_HK_HAUS)
    k, r, modell = waerme_modell(kh)
    hkk = None
    if k is not None and p0 is not None:
        em = (p0 + p1) / 2.0 if p1 is not None else p0
        steh = round(max(0.0, k * (T_ZAEHL_C + em / KWH_JE_K - T_BEZUG_C)) * (b - a).total_seconds() / 3600.0, 1)
        if hk_min is not None:
            hkk = round(r * hk_min / 60.0, 1)
        else:
            modell += ', Hauspumpe unlesbar: ohne Hauskreis'
    else:
        steh = round(STEHVERLUST_KWH_H * (b - a).total_seconds() / 3600.0, 1)   # V3..V6, unveraendert
        if k is not None:
            modell = 'fest 0.71 kWh/h, ohne Hauskreis (Pufferinhalt vor dem Lauf unlesbar)'
    waerme = round(p1 - p0 + steh + (hkk or 0.0), 1) if (p0 is not None and p1 is not None) else None
    if folge is not None and folge < b:   # V8: ein neuer Lauf im Fenster -- der Dreiklang danach misst beide
        waerme, final = None, True
        modell = ('Folgelauf im Fenster (%s) -- keine Waermezahl . ' % folge.strftime('%H:%M')) + modell
    je = round(waerme / strom, 2) if (waerme is not None and strom is not None and strom >= 1.0) else None
    iw, ij, ist = isg_waerme(S, an, aus, strom, jetzt, folge)
    return {'isg_waerme_kwh': iw, 'isg_je_kwh': ij, 'isg_status': ist,
            'strom_kwh': strom, 'strom_luecke_min': round(luecke_min(pel, an, aus), 1) if pel else None,
            'puffer_vor_kwh': p0, 'puffer_nach_kwh': p1, 'stehverlust_kwh': steh, 'waerme_kwh': waerme, 'waerme_je_kwh': je,
            'hk_haus_min': hk_min, 'hk_ng_min': hk(E_HK_NG), 'final': final, 'hk_haus_kwh': hkk, 'waerme_modell': modell}


def isg_waerme(S, an, aus, strom, jetzt=None, folge=None):
    """V9 WAERME_ISG_V1: (kWh|None, je kWh Strom|None, status). Zaehlerstand ISG beim Start gegen 75 min nach dem Stopp."""
    bi = aus + dt.timedelta(minutes=ISG_NACH_MIN)
    if jetzt is not None and jetzt < bi + dt.timedelta(minutes=2):
        return None, None, 'folgt'
    if folge is not None and folge < bi:
        return None, None, 'Folgelauf %s im ISG-Fenster' % folge.strftime('%H:%M')
    w0, w1 = wert(S.get(E_ISG_W, []), an), wert(S.get(E_ISG_W, []), bi)
    s0, s1 = wert(S.get(E_ISG_S, []), an), wert(S.get(E_ISG_S, []), bi)
    if None in (w0, w1, s0, s1):
        return None, None, 'ISG-Zaehler unlesbar'
    if strom is None or strom < 0.5:
        return None, None, 'kein 3EM-Strom'
    q = (s1 - s0) / strom
    if not (ISG_Q[0] <= q <= ISG_Q[1]):
        return None, None, 'ISG zaehlte nicht (ISG-Strom/3EM %.2f)' % q
    w = round(w1 - w0, 0)
    return w, (round(w / strom, 2) if strom >= 1.0 else None), 'OK'


def lauf_zeile(S, vt, an, aus, ort, kap, jetzt=None, md=None, kh=None, folge=None):
    vo = {e: wert(S.get(e, []), an + dt.timedelta(seconds=5)) for e in (E_PB, E_DREI, E_SOC)}
    pb_ser = [zahl(s) for tt, s, _ in S.get(E_PB, []) if an <= tt <= aus + dt.timedelta(minutes=3)]
    pz_ser = [zahl(s) for tt, s, _ in S.get(E_PZ, []) if an <= tt <= aus]
    pb_max = max([x for x in pb_ser if x is not None] + ([vo[E_PB]] if vo[E_PB] is not None else []) or [None]) if (pb_ser or vo[E_PB] is not None) else None
    pz = max([x for x in pz_ser if x is not None and x >= 20.0] or [None]) if any(x is not None and x >= 20.0 for x in pz_ser) else None
    soc_e = wert(S.get(E_SOC, []), aus)
    drei_e = wert(S.get(E_DREI, []), aus)
    art, grund, info = stopp_grund(S, vt, aus, ort, zaehler_art(S, aus), an, md)
    z = {'start': iso(an), 'ende': iso(aus), 'dauer_min': int(round((aus - an).total_seconds() / 60.0)),
         'verdichter_min': int(round(an_minuten(S.get(E_VERD, []), an, aus))),
         'unten_start_c': vo[E_PB], 'unten_max_c': pb_max, 'ziel_c': pz,
         'puffer_start_kwh': vo[E_DREI], 'puffer_ende_kwh': drei_e,
         'akku_start_pct': vo[E_SOC], 'akku_ende_pct': soc_e,
         'akku_kwh': round((vo[E_SOC] - soc_e) / 100.0 * kap, 2) if (vo[E_SOC] is not None and soc_e is not None and kap) else None,
         'netz_kwh': round(integral_kwh(S.get(E_NETZ, []), an, aus), 2),
         'stopp_art': art, 'stopp_grund': grund}
    z.update(info)
    z.update(energie(S, an, aus, jetzt, kh, folge))
    z['waerme_kurz'] = z['verdichter_min'] < MIN_VERD_WAERME
    if z['waerme_kurz']:
        z['waerme_je_kwh'] = None
        z['waerme_kwh'] = None
    z['version'] = VERSION
    z['text'] = klartext(z)
    return z


def klartext(z):
    an, aus = zeit(z['start']), zeit(z['ende'])
    t = ['%s %s %s%s%s' % (TAGE[an.weekday()], an.strftime('%d.%m.'), an.strftime('%H:%M'), STRICH, aus.strftime('%H:%M')),
         '%d min' % z['dauer_min']]
    if z['unten_start_c'] is not None and z['unten_max_c'] is not None:
        t.append('unten %s \u2192 %s %s%s' % (de(z['unten_start_c'], 0), de(z['unten_max_c'], 0), GRAD,
                                               (' (Ziel %s)' % de(z['ziel_c'], 0)) if z.get('ziel_c') else ''))
    if z['akku_start_pct'] is not None and z['akku_ende_pct'] is not None:
        t.append('Akku %s \u2192 %s %%' % (de(z['akku_start_pct'], 0), de(z['akku_ende_pct'], 0)))
    t.append('Netz %s kWh' % de(z['netz_kwh']))
    if z.get('strom_kwh') is not None and WAERME_ISG:   # V9: die gemessene Waerme der ISG
        if z.get('isg_waerme_kwh') is not None:
            t.append('Strom %s kWh \u2192 W\u00e4rme %s kWh%s' % (de(z['strom_kwh']), de(z['isg_waerme_kwh'], 0),
                                                              (' (\u00d7%s)' % de(z['isg_je_kwh'])) if z.get('isg_je_kwh') else ''))
        elif z.get('isg_status') == 'folgt':
            t.append('Strom %s kWh \u00b7 W\u00e4rme folgt' % de(z['strom_kwh']))
        else:
            t.append('Strom %s kWh \u00b7 W\u00e4rme nicht gez\u00e4hlt' % de(z['strom_kwh']))
    elif z.get('strom_kwh') is not None:
        if z.get('waerme_kurz'):
            t.append('Strom %s kWh \u00b7 Lauf zu kurz f\u00fcr eine W\u00e4rmezahl' % de(z['strom_kwh']))
        elif z.get('waerme_kwh') is not None:
            t.append('Strom %s kWh \u2192 W\u00e4rme \u2248 %s kWh%s' % (de(z['strom_kwh']), de(z['waerme_kwh'], 0),
                                                                     (' (\u00d7%s)' % de(z['waerme_je_kwh'])) if z.get('waerme_je_kwh') else ''))
        else:
            t.append('Strom %s kWh \u00b7 W\u00e4rme folgt' % de(z['strom_kwh']))
    t.append('Ende: %s' % z['stopp_grund'])
    s = PUNKT.join(t)
    return s if len(s) <= 250 else s[:249] + '\u2026'


def laeuft_text(S, an, jetzt):
    pb0, pb1 = wert(S.get(E_PB, []), an + dt.timedelta(seconds=5)), wert(S.get(E_PB, []), jetzt)
    s0, s1 = wert(S.get(E_SOC, []), an + dt.timedelta(seconds=5)), wert(S.get(E_SOC, []), jetzt)
    t = ['l\u00e4uft seit %s' % an.strftime('%H:%M'), '%d min' % int((jetzt - an).total_seconds() / 60)]
    if pb0 is not None and pb1 is not None:
        t.append('unten %s \u2192 %s %s' % (de(pb0, 0), de(pb1, 0), GRAD))
    if s0 is not None and s1 is not None:
        t.append('Akku %s \u2192 %s %%' % (de(s0, 0), de(s1, 0)))
    return PUNKT.join(t)


# ---------------- Zustand ----------------
def lade(pfad):
    try:
        x = json.load(open(pfad))
        return x if isinstance(x, list) else []
    except Exception:
        return []


def schreibe_atomar(pfad, obj):
    tmp = pfad + '.tmp'
    with open(tmp, 'w') as fh:
        json.dump(obj, fh, ensure_ascii=True)
    os.replace(tmp, pfad)


CSV_KOPF = ['start', 'ende', 'dauer_min', 'verdichter_min', 'unten_start_c', 'unten_max_c', 'ziel_c', 'puffer_start_kwh', 'puffer_ende_kwh',
            'akku_start_pct', 'akku_ende_pct', 'akku_kwh', 'netz_kwh', 'stopp_art', 'klauseln', 'sonne_grad', 'plan_an', 'stopp_grund']


def csv_anhaengen(pfad, zeilen):
    neu = not os.path.exists(pfad)
    with open(pfad, 'a', newline='') as fh:
        w = csv.writer(fh, delimiter=';')
        if neu:
            w.writerow(CSV_KOPF)
        for z in zeilen:
            w.writerow([('|'.join(z[k]) if isinstance(z.get(k), list) else z.get(k)) for k in CSV_KOPF])


E_KOPF_V6 = ['start', 'ende', 'strom_kwh', 'strom_luecke_min', 'puffer_vor_kwh', 'puffer_nach_kwh', 'stehverlust_kwh', 'waerme_kwh',
             'waerme_je_kwh', 'hk_haus_min', 'hk_ng_min', 'stopp_art', 'klauseln', 'version']
E_KOPF = E_KOPF_V6 + ['hk_haus_kwh', 'waerme_modell']   # V7: zwei Spalten hinten


def energie_kopf(pfad, stempel):
    """V7: energie.csv mit dem Kopf bis V6 -> Kopf V7, alte Zeilen um zwei leere Felder verlaengert, vorher eine Kopie
    <pfad>.bak_<stempel>_kopf_v6 (atomar ersetzt). -> 'neu' (keine Datei) . 'ok' (Kopf V7) . 'nachgezogen' . 'fremd' (dann
    nichts angefasst: anderer Kopf oder eine alte Zeile ohne 14 Felder)."""
    if not os.path.exists(pfad):
        return 'neu'
    with open(pfad, newline='') as fh:
        zl = list(csv.reader(fh, delimiter=';'))
    if zl and zl[0] == E_KOPF:
        return 'ok'
    if not zl or zl[0] != E_KOPF_V6 or any(len(x) != len(E_KOPF_V6) for x in zl[1:] if x):
        return 'fremd'
    shutil.copy2(pfad, '%s.bak_%s_kopf_v6' % (pfad, stempel))
    tmp = pfad + '.tmp'
    with open(tmp, 'w', newline='') as fh:
        w = csv.writer(fh, delimiter=';')
        w.writerow(E_KOPF)
        for x in zl[1:]:
            if x:
                w.writerow(x + ['', ''])
    os.replace(tmp, pfad)
    return 'nachgezogen'


def energie_anhaengen(pfad, zeilen, stempel=None):
    """finale Zeilen der aktuellen Version, deren Start noch nicht in der Datei steht -> je eine Zeile (idempotent).
    V7: vorher den Kopf nachziehen (energie_kopf); ein fremder Kopf -> -1, nichts angefasst."""
    if energie_kopf(pfad, stempel or dt.datetime.now().strftime('%Y%m%d_%H%M%S')) == 'fremd':
        return -1
    da = set()
    if os.path.exists(pfad):
        with open(pfad, newline='') as fh:
            da = {r[0] for r in csv.reader(fh, delimiter=';') if r}
    neu = [z for z in zeilen if z.get('final') and z.get('version') == VERSION and z['start'] not in da]
    if not neu:
        return 0
    kopf = not os.path.exists(pfad)
    with open(pfad, 'a', newline='') as fh:
        w = csv.writer(fh, delimiter=';')
        if kopf:
            w.writerow(E_KOPF)
        for z in neu:
            w.writerow([('|'.join(z[k]) if isinstance(z.get(k), list) else z.get(k)) for k in E_KOPF])
    return len(neu)


def bekannt_aus(alt):
    """fertig gerechnet = aktuelle Version und final (V2-Zeilen haben kein 'final' und gelten als nicht aktuell)"""
    return {(z['start'], z['ende']) for z in alt if z.get('version') == VERSION and z.get('final', False)}


ATTR_KEYS = ('text', 'start', 'ende', 'dauer_min', 'verdichter_min', 'unten_start_c', 'unten_max_c', 'ziel_c', 'akku_kwh', 'netz_kwh',
             'stopp_art', 'klauseln', 'strom_kwh', 'waerme_kwh', 'waerme_je_kwh', 'isg_waerme_kwh', 'isg_je_kwh')


def attr_laeufe(liste):
    return [dict((k, z.get(k)) for k in ATTR_KEYS) for z in reversed(liste[-MAX_ATTR:])]


def heute(liste, jetzt, lauf=None):
    """V9: lauf = {'strom_kwh', 'netz_kwh'} des laufenden Laufs (zaehlt in strom/netz mit, nicht in laeufe/minuten);
    waerme_kwh = Summe der ISG-Waerme (WAERME_ISG), sonst wie V8 die Waermezahl."""
    d = jetzt.date()
    h = [z for z in liste if zeit(z['start']).date() == d]
    l_ = lauf if (WAERME_ISG and lauf) else {}
    wk = 'isg_waerme_kwh' if WAERME_ISG else 'waerme_kwh'
    return {'laeufe': len(h), 'minuten': sum(z['dauer_min'] for z in h),
            'akku_kwh': round(sum(z['akku_kwh'] or 0.0 for z in h), 1),
            'netz_kwh': round(sum(z['netz_kwh'] or 0.0 for z in h) + (l_.get('netz_kwh') or 0.0), 2),
            'strom_kwh': round(sum(z.get('strom_kwh') or 0.0 for z in h) + (l_.get('strom_kwh') or 0.0), 1),
            'waerme_kwh': round(sum(z.get(wk) or 0.0 for z in h), 0)}


# ---------------- Lauf ----------------
def rechne(ha, jetzt, alt):
    """-> (liste neu, neue Zeilen, laeuft_text, fehler[])"""
    fehler = []
    t0 = jetzt - dt.timedelta(hours=RUECK_H)
    sg4 = ha.history([E_SG4], t0, jetzt)[E_SG4]
    fertig, laeuft = laeufe_aus(sg4, t0)
    try:
        c = ha.get('/api/config', timeout=20); ort = (float(c['latitude']), float(c['longitude']))
    except Exception as e:
        ort = None; fehler.append('Ort: %s' % e)
    kap = basis_anlage.akku_kap(lambda e: zahl(ha.state(e).get('state')))   # REGLER_ANGABE_V1: Angabe des Standorts > Regler
    kh = kern_heizkreis_lesen(KERN_PFAD)   # V7: einmal je Lauf
    bekannt = bekannt_aus(alt)
    neu = []
    starts = sorted([x for x, _ in fertig] + ([laeuft] if laeuft else []))   # V8: der naechste Start nach jedem Stopp
    for an, aus in fertig:
        folge = next((x for x in starts if x > aus), None)
        if (iso(an), iso(aus)) in bekannt:
            continue
        try:
            S = ha.history(DETAIL + ENERGIE, an - dt.timedelta(minutes=VOR_MIN + 5), min(jetzt, aus + dt.timedelta(minutes=NACH_MIN + 3)))
            H = ha.history([E_VT, E_MODELL], aus - dt.timedelta(minutes=35), aus, attrs=True)   # V5: + sensor.modell
            neu.append(lauf_zeile(S, H[E_VT], an, aus, ort, kap, jetzt, H[E_MODELL], kh, folge))
        except Exception as e:
            fehler.append('Lauf %s: %s' % (an.strftime('%d.%m. %H:%M'), str(e)[:80]))
    lt = None
    global LAUF_JETZT
    LAUF_JETZT = None
    if laeuft:
        try:
            S = ha.history([E_PB, E_SOC, E_PEL, E_NETZ], laeuft - dt.timedelta(minutes=2), jetzt)
            lt = laeuft_text(S, laeuft, jetzt)
            if laeuft.date() == jetzt.date():   # V9: der laufende Lauf zaehlt in heute.strom/netz mit
                LAUF_JETZT = {'strom_kwh': round(integral_kwh(S.get(E_PEL, []), laeuft, jetzt), 2),
                              'netz_kwh': round(integral_kwh(S.get(E_NETZ, []), laeuft, jetzt), 2)}
        except Exception as e:
            fehler.append('laufend: %s' % str(e)[:80])
    liste = sorted([z for z in alt if (z['start'], z['ende']) not in {(n['start'], n['ende']) for n in neu}] + neu, key=lambda z: z['start'])
    return liste[-MAX_DATEI:], neu, lt, fehler


LAUF_JETZT = None   # V9: von rechne() gesetzt, von main() an heute() gegeben


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true'); ap.add_argument('--cron', action='store_true'); ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    jetzt = dt.datetime.now().astimezone()
    pfad = os.path.join(OUTDIR, 'laeufe.json')
    ha = HA()
    alt = lade(pfad)
    try:
        liste, neu, lt, fehler = rechne(ha, jetzt, alt)
    except Exception as e:
        liste, neu, lt, fehler = alt, [], None, ['Abbruch: %s' % str(e)[:120]]
    status = 'OK' if not fehler else ('FEHLER: ' + ' . '.join(fehler))[:200]
    letzter = liste[-1] if liste else None
    state = lt or (letzter['text'] if letzter else 'noch kein Lauf protokolliert')
    attrs = {'version': VERSION, 'stand': iso(jetzt), 'status': status, 'laeuft': bool(lt),
             'laeufe': attr_laeufe(liste),
             'heute': heute(liste, jetzt, LAUF_JETZT), 'friendly_name': 'WP letzter Lauf', 'icon': 'mdi:heat-pump-outline'}
    if not a.cron:
        print('%s  %s  %s . status %s' % (VERSION, jetzt.strftime('%d.%m. %H:%M:%S'), 'APPLY' if a.apply else 'Dry-Run', status))
        print('STATE  %s' % state)
        print('HEUTE  %s' % json.dumps(attrs['heute'], ensure_ascii=True))
        print('WAERME %s' % waerme_modell(kern_heizkreis_lesen(KERN_PFAD))[2])
        for z in liste[-MAX_ATTR:]:
            print('LAUF   %s' % z['text'].encode('ascii', 'replace').decode())
            print('       %s . Sonne %s . Plan an %s . Strom %s . Waerme %s (je kWh %s) . HK Haus/NG %s/%s min . final %s . %s' % (
                z['stopp_art'], z.get('sonne_grad'), z.get('plan_an'), z.get('strom_kwh'), z.get('waerme_kwh'), z.get('waerme_je_kwh'),
                z.get('hk_haus_min'), z.get('hk_ng_min'), z.get('final'), z.get('version')))
            if z.get('waerme_modell'):
                print('       Stehverlust %s + Hauskreis %s kWh . %s' % (z.get('stehverlust_kwh'), z.get('hk_haus_kwh'), z.get('waerme_modell')))
        print('NEU    %d Laeufe' % len(neu))
    if a.apply:
        os.makedirs(OUTDIR, exist_ok=True)
        _alt = {(z['start'], z['ende']) for z in alt}
        _csv = [z for z in neu if (z['start'], z['ende']) not in _alt]
        if _csv:
            csv_anhaengen(os.path.join(OUTDIR, 'laeufe.csv'), _csv)
        pe = os.path.join(OUTDIR, 'energie.csv')
        ek = energie_kopf(pe, jetzt.strftime('%Y%m%d_%H%M%S'))   # V7: der alte Kopf wird einmal nachgezogen
        n_e = energie_anhaengen(pe, liste) if ek != 'fremd' else -1
        if n_e < 0:
            status = ('FEHLER: energie.csv hat einen fremden Kopf -- nichts angehaengt' + ('' if status == 'OK' else ' . ' + status))[:200]
            attrs['status'] = status
        schreibe_atomar(pfad, liste)
        rc = ha.post_state(SENSOR, state[:250], attrs)
        if not a.cron:
            print('GESCHRIEBEN %s HTTP %s . %s . energie.csv %s (Kopf %s)' % (SENSOR, rc, pfad, ('+%d' % n_e) if n_e >= 0 else 'nichts angehaengt', ek))
    elif not a.cron:
        print('DRY-RUN -- nichts geschrieben')
    return 0 if status == 'OK' else 2


# ---------------- Selbsttest (Attrappe: der echte Lauf 23.09. 17:53:52 bis 18:26:00 aus der Nachlese) ----------------
def selftest():
    global NACH_MIN, WAERME_ISG, AKKU_TOT
    nach_v8 = NACH_MIN; NACH_MIN = 30   # V8: die Faelle V3..V7 pruefen die Mechanik mit ihrem 30-min-Fenster; V8 am Ende mit 3 h
    isg_alt = WAERME_ISG; WAERME_ISG = False   # V9: die Faelle bis V8 pruefen die Waermezahl; V9 am Ende mit der ISG
    tot_alt = AKKU_TOT; AKKU_TOT = True   # AKKU_TOT_V1: der Selbsttest prueft die neue Regel auch nach dem sed-Rueckweg (Zweitpruefer 06.11.)
    try:
        return _selftest(nach_v8)
    finally:
        NACH_MIN = nach_v8; WAERME_ISG = isg_alt; AKKU_TOT = tot_alt


def _selftest(nach_v8):
    global NACH_MIN
    ok = fehl = 0

    def pr(b, was):
        nonlocal ok, fehl
        ok, fehl = ok + bool(b), fehl + (not b)
        print('%s  %s' % ('ok  ' if b else 'FEHL', was))
    tz = dt.timezone(dt.timedelta(hours=2))
    T = lambda h, m, s=0: dt.datetime(2026, 9, 23, h, m, s, tzinfo=tz)
    L = lambda *p: [(t, str(s), {}) for t, s in p]
    ort = (52.52, 13.4)
    e = sonnenhoehe(T(18, 14), *ort)
    pr(5.5 < e < 8.0 and abs(sonnenhoehe(T(13, 15), *ort) - (90 - 52.52 - 0.1)) < 1.0 and sonnenhoehe(T(22, 0), *ort) < -10,
       'Sonnenhoehe: 18:14 %.1f Grad, Mittag ~38, 22:00 negativ' % e)
    S = {E_VERD: L((T(17, 50), 'off'), (T(17, 55, 32), 'on'), (T(18, 28, 2), 'off')),
         E_HART: L((T(12, 0), '3')), E_WEICH: L((T(12, 0), '0'), (T(18, 26, 0), '1')),
         E_NETZ: L((T(17, 50), '-2530'), (T(17, 58, 52), '-1624'), (T(18, 3, 52), '30.07'), (T(18, 8, 52), '-982'), (T(18, 13, 52), '-333'),
                   (T(18, 18, 52), '0.72'), (T(18, 23, 52), '19.54'), (T(18, 25, 59), '16.77')),
         E_LAD: L((T(17, 50), '0')), E_OHM: L((T(17, 50), '0')),
         E_ENTL: L((T(17, 50), '4.5'), (T(18, 3, 52), '1964'), (T(18, 8, 52), '2.94'), (T(18, 13, 54), '63.1'), (T(18, 18, 52), '2015'), (T(18, 23, 52), '2686')),
         E_SOC: L((T(17, 50), '79.9'), (T(18, 3, 52), '79.8'), (T(18, 18, 52), '79.1'), (T(18, 23, 52), '77.9'), (T(18, 25, 59), '77.3'), (T(18, 29), '76.8')),
         E_RES: L((T(17, 50), '42.2'), (T(18, 3, 52), '47.1'), (T(18, 18, 52), '47.7')),
         E_STOPNETZ: L((T(12, 0), '100.0')),
         E_PB: L((T(17, 50), '37.7'), (T(17, 58, 52), '41.1'), (T(18, 3, 52), '46.2'), (T(18, 8, 52), '48.5'), (T(18, 13, 52), '49.0'), (T(18, 18, 52), '49.7'),
                 (T(18, 25, 59), '50.2'), (T(18, 29), '49.9')),
         E_PZ: L((T(17, 50), '5.0'), (T(17, 55), '60.0'), (T(18, 27), '5.0')),
         E_SGST: L((T(17, 50), '1'), (T(17, 54, 30), '4'), (T(18, 26, 20), '1')),
         E_DREI: L((T(17, 50), '123.4'), (T(18, 3, 52), '135.3'), (T(18, 13, 52), '143.8'), (T(18, 23, 52), '146.0')),
         E_DECKE: L((T(12, 0), '185.0')), E_RESERVE: L((T(12, 0), '20.0'))}
    vt = [(T(18, 6, 20), 'x', {'stand': T(18, 6, 12).isoformat(), 'status': 'OK', 'wp_freigabe': 'an'}),
          (T(18, 21, 20), 'x', {'stand': T(18, 21, 12).isoformat(), 'status': 'OK', 'wp_freigabe': 'an'})]
    an, aus = T(17, 53, 52), T(18, 26, 0)
    z = lauf_zeile(S, vt, an, aus, ort, 19.68)
    pr(z['dauer_min'] == 32 and z['verdichter_min'] == 30 and z['stopp_art'] == 'weich', 'der Lauf 23.09.: 32 min, Verdichter %d min (17:55:32 bis zum Stopp 18:26), weich' % z['verdichter_min'])
    pr(z['klauseln'] == [] and z['stopp_grund'] == 'weicher Stopp, keine Bedingung nachrechenbar', 'V11 Stopp-Grund ohne die Tagesprognose-Klausel (Div. 350): %s' % z['stopp_grund'].encode('ascii', 'replace').decode())
    pr(z['unten_start_c'] == 37.7 and z['unten_max_c'] == 50.2 and z['ziel_c'] == 60.0, 'unten 37,7 -> 50,2, Ziel 60')
    pr(abs(z['akku_kwh'] - (79.9 - 77.3) / 100 * 19.68) < 0.01, 'Akku %.2f kWh = (79,9 - 77,3) %% x 19,68' % z['akku_kwh'])
    nk = integral_kwh(S[E_NETZ], an, aus)
    soll = (30.07 * 5 + 0.72 * 5 + 19.54 * (2 + 7 / 60.) + 16.77 * (1 / 60.)) / 60 / 1000
    pr(abs(nk - soll) < 1e-6 and z['netz_kwh'] == round(nk, 2), 'Netz im Lauf %.4f kWh = nur Bezug, Export zaehlt nicht (SOLL %.4f)' % (nk, soll))
    t = z['text']
    pr(len(t) <= 250 and 'Tier' not in t and '32 min' in t and 'unten 38 \u2192 50' in t and ',' in t, 'Klartext (%d Z): %s' % (len(t), t.encode('ascii', 'replace').decode()))
    # derselbe Lauf NACH STOPPLAN, Plan an -> die Tagesprognose ist kein Grund mehr
    d = dt.timedelta(days=1)
    S2 = {k: [(tt + d, s, a) for tt, s, a in v] for k, v in S.items()}
    vt2 = [(tt + d, s, dict(a, stand=(zeit(a['stand']) + d).isoformat())) for tt, s, a in vt]
    z2 = lauf_zeile(S2, vt2, an + d, aus + d, ort, 19.68)
    pr(z2['klauseln'] == [] and z2['plan_an'] is True, 'nach STOPPLAN mit Plan an: plan_an wahr, keine Klausel (%s)' % z2['stopp_grund'].encode('ascii', 'replace').decode())
    vt3 = [(tt, s, dict(a, wp_freigabe='aus')) for tt, s, a in vt2]
    z3 = lauf_zeile(S2, vt3, an + d, aus + d, ort, 19.68)
    pr(z3['klauseln'] == [] and z3['plan_an'] is False, 'nach STOPPLAN mit Plan aus: plan_an falsch -- die Probe beisst')
    # Ziel erreicht
    Sz = dict(S); Sz[E_PB] = S[E_PB] + L((T(18, 25, 50), '58.3'))
    Sz[E_PB] = sorted(Sz[E_PB], key=lambda x: x[0])
    zz = lauf_zeile(Sz, vt, an, aus, ort, 19.68)
    pr('ziel' in zz['klauseln'] and 'Ziel erreicht' in zz['stopp_grund'], 'ISG 58,3 bei Ziel 60 -> Ziel erreicht')
    # hart: Decke
    Sh = dict(S); Sh[E_HART] = L((T(12, 0), '3'), (T(18, 26, 1), '4')); Sh[E_WEICH] = L((T(12, 0), '0'))
    Sh[E_DREI] = S[E_DREI] + L((T(18, 24, 0), '186.2'))
    zh = lauf_zeile(Sh, vt, an, aus, ort, 19.68)
    pr(zh['stopp_art'] == 'hart' and 'Decke' in zh['stopp_grund'], 'harter Stopp an der Decke: %s' % zh['stopp_grund'])
    # AKKU_TOT_V1: harter Stopp, BYD-Ladezustand tot (Fronius liefert weiter 2686 W)
    global AKKU_TOT
    St = dict(S); St[E_HART] = Sh[E_HART]; St[E_WEICH] = Sh[E_WEICH]
    St[E_SOC] = sorted(S[E_SOC] + L((T(18, 25, 30), 'unavailable')), key=lambda x: x[0])
    zt = lauf_zeile(St, vt, an, aus, ort, 19.68)
    pr(zt['stopp_art'] == 'hart' and zt['stopp_grund'] == 'Ausl\u00f6ser nicht nachrechenbar, Akku-Quelle tot (BYD-Ladezustand ohne Wert)', 'AKKU_TOT_V1 harter Stopp, BYD tot: %s' % zt['stopp_grund'].encode('ascii', 'replace').decode())
    Su = dict(St); Su[E_ENTL] = sorted(S[E_ENTL] + L((T(18, 25, 30), 'unknown')), key=lambda x: x[0])
    zu = lauf_zeile(Su, vt, an, aus, ort, 19.68)
    pr(zu['stopp_grund'] == 'Ausl\u00f6ser nicht nachrechenbar, Akku-Quelle tot (BYD-Ladezustand und Fronius-Entladeleistung ohne Wert)', 'AKKU_TOT_V1 beide tot: %s' % zu['stopp_grund'].encode('ascii', 'replace').decode())
    Sn = dict(St); Sn[E_SOC] = []
    zn = lauf_zeile(Sn, vt, an, aus, ort, 19.68)
    pr('nicht nachrechenbar' in zn['stopp_grund'], 'AKKU_TOT_V1 ohne Verlauf (kein Wert, nicht tot, keine 0 %%): %s' % zn['stopp_grund'].encode('ascii', 'replace').decode())
    pr('Decke' in zh['stopp_grund'] and 'Akku-Quelle' not in zh['stopp_grund'], 'AKKU_TOT_V1 Decke bleibt Decke')
    global DECKE_EINE   # DECKE_EINE_V1: Puffer 170 unter der Einstellung 185, aber ueber der Decke 161 des frischen Plans -> Decke 161
    Sd = dict(Sh); Sd[E_DREI] = S[E_DREI] + L((T(18, 24, 0), '170.4'))
    vtd = [(tt, s_, dict(a_, decke_kwh=161.15)) for tt, s_, a_ in vt]
    _de0 = DECKE_EINE; DECKE_EINE = True   # DECKE_RATSCHE_V1: der Zweig an bleibt geprueft
    zd = lauf_zeile(Sd, vtd, an, aus, ort, 19.68)
    vta = [(tt, s_, dict(a_, decke_kwh=161.15, stand=T(17, 30).isoformat())) for tt, s_, a_ in vt]
    za_ = lauf_zeile(Sd, vta, an, aus, ort, 19.68)
    _de = DECKE_EINE; DECKE_EINE = False
    try:
        zs_ = lauf_zeile(Sd, vtd, an, aus, ort, 19.68)
    finally:
        DECKE_EINE = _de
    DECKE_EINE = _de0
    zr_ = lauf_zeile(Sd, vtd, an, aus, ort, 19.68)
    pr(DECKE_EINE is True and 'Puffer an der Decke (170 > 161 kWh)' in zr_['stopp_grund'],
       'V12 Schalter DECKE_EINE steht an wie im Treiber (WP_DECKE_EINE): Puffer 170 unter der Einstellung 185, ueber der Decke 161 des Plans -> Decke (%s)' % zr_['stopp_grund'])
    # DECKE_KLAUSEL_V1: die Klausel decke_plan nur beim harten Stopp an der Decke des Plans (gelernt band), nie an der Einstellung, nie weich, nie mit altem Plan
    global DECKE_KLAUSEL
    pr(zr_['klauseln'] == ['decke_plan'] and zr_['stopp_grund'] == zd['stopp_grund'], 'DECKE_KLAUSEL_V1 harter Stopp an der Decke des Plans -> Klausel decke_plan, Grund unveraendert (%s)' % zr_['klauseln'])
    pr('decke_plan' not in zh['klauseln'] and 'Decke' in zh['stopp_grund'], 'DECKE_KLAUSEL_V1 harter Stopp an der Einstellung 185 (Plan ohne Decke) -> keine Klausel (%s)' % zh['klauseln'])
    pr('decke_plan' not in za_['klauseln'], 'DECKE_KLAUSEL_V1 Plan 56 min alt -> keine Klausel (%s)' % za_['klauseln'])
    Sdw = dict(Sd); Sdw[E_HART] = L((T(12, 0), '3')); Sdw[E_WEICH] = L((T(12, 0), '0'), (T(18, 26, 1), '1'))
    zw_ = lauf_zeile(Sdw, vtd, an, aus, ort, 19.68)
    pr(zw_['stopp_art'] == 'weich' and 'decke_plan' not in zw_['klauseln'], 'DECKE_KLAUSEL_V1 weicher Stopp ueber der Decke des Plans -> keine Klausel (%s %s)' % (zw_['stopp_art'], zw_['klauseln']))
    vte = [(tt, s_, dict(a_, decke_kwh=190.0)) for tt, s_, a_ in vt]
    Se = dict(Sh)
    ze_ = lauf_zeile(Se, vte, an, aus, ort, 19.68)
    pr('decke_plan' not in ze_['klauseln'] and 'Puffer an der Decke (186 > 185 kWh)' in ze_['stopp_grund'],
       'DECKE_KLAUSEL_V1 Plan-Decke 190 ueber der Einstellung 185 -> die Einstellung band, keine Klausel (%s %s)' % (ze_['klauseln'], ze_['stopp_grund']))
    _dk = DECKE_KLAUSEL; DECKE_KLAUSEL = False
    try:
        zk_ = lauf_zeile(Sd, vtd, an, aus, ort, 19.68)
    finally:
        DECKE_KLAUSEL = _dk
    pr(zk_['klauseln'] == [] and zk_['stopp_grund'] == zr_['stopp_grund'], 'DECKE_KLAUSEL_V1 Schalter aus -> keine Klausel, derselbe Grund (%s)' % zk_['klauseln'])
    pr('Puffer an der Decke (170 > 161 kWh)' in zd['stopp_grund'] and 'Decke' not in za_['stopp_grund'] and 'Decke' not in zs_['stopp_grund'],
       'DECKE_EINE_V1 harter Stopp an der Decke des frischen Plans (%s); Plan 56 min alt bzw. Schalter aus -> Einstellung 185, keine Decke (%s / %s)' % (
           zd['stopp_grund'], za_['stopp_grund'].encode('ascii', 'replace').decode(), zs_['stopp_grund'].encode('ascii', 'replace').decode()))
    Sw = dict(S); Sw[E_SOC] = St[E_SOC]
    zw = lauf_zeile(Sw, vt, an, aus, ort, 19.68)
    pr('akku' not in zw['klauseln'], 'AKKU_TOT_V1 weicher Stopp, BYD tot: keine Akku-Klausel aus 0 %% (%s)' % zw['klauseln'])
    _at = AKKU_TOT; AKKU_TOT = False
    try:
        zg = lauf_zeile(St, vt, an, aus, ort, 19.68)
    finally:
        AKKU_TOT = _at
    pr('Akku-Reserve erreicht (0 %' in zg['stopp_grund'], 'AKKU_TOT_V1 Gegenprobe Schalter aus -> der alte Fehltext (die Probe beisst): %s' % zg['stopp_grund'])
    # anders
    Sa = dict(S); Sa[E_WEICH] = L((T(12, 0), '0'))
    za = lauf_zeile(Sa, vt, an, aus, ort, 19.68)
    pr(za['stopp_art'] == 'anders' and 'Heartbeat' in za['stopp_grund'] and 'W\u00e4chter' not in za['stopp_grund'], 'kein Zaehler -> Heartbeat oder Hand (nicht Waechter)')
    pr(z['version'] == VERSION, 'jede Zeile traegt die Version')
    # Laeufe erkennen: Neustart-Luecke, Start vor dem Fenster, laufend
    t0 = T(10, 0)
    sg = L((T(10, 0), 'on'), (T(10, 30), 'off'), (T(11, 26, 55), 'on'), (T(11, 40), 'unavailable'), (T(11, 41), 'on'), (T(12, 45), 'off'),
           (T(17, 53, 52), 'on'), (T(18, 26), 'off'), (T(20, 0), 'on'))
    f, l = laeufe_aus(sg, t0)
    pr(f == [(T(11, 26, 55), T(12, 45)), (T(17, 53, 52), T(18, 26))] and l == T(20, 0),
       'Laeufe: Start vor dem Fenster weg, Neustart-Luecke verbindet, laufender erkannt (%d fertig)' % len(f))
    # Gegenprobe: ohne Luecken-Regel zerfiele der Mittagslauf
    f2 = [(a_, b_) for a_, b_ in f if a_ != T(11, 26, 55)]
    pr(f2 != f, 'Gegenprobe Laeufe (die Probe beisst)')
    # heute / Zustand / CSV
    import tempfile, shutil
    td = tempfile.mkdtemp()
    try:
        p = os.path.join(td, 'l.json'); schreibe_atomar(p, [z, zz]); x = lade(p)
        pr(len(x) == 2 and not os.path.exists(p + '.tmp'), 'Zustand atomar')
        open(p, 'w').write('{kaputt'); pr(lade(p) == [], 'kaputter Zustand -> leer, wirft nicht')
        c = os.path.join(td, 'l.csv'); csv_anhaengen(c, [z]); csv_anhaengen(c, [zz])
        zl = open(c).read().splitlines()
        pr(len(zl) == 3 and zl[0].startswith('start;ende'), 'CSV: ein Kopf, zwei Zeilen')
    finally:
        shutil.rmtree(td, ignore_errors=True)
    h = heute([z, zh], T(20, 0))
    pr(h['laeufe'] == 2 and h['minuten'] == 64, 'heute: %s' % h)
    json.dumps({'a': [z, z2, zz, zh, za]}, ensure_ascii=True)
    pr(True, 'alles JSON-faehig')
    pr(z.get('strom_kwh') is None and z.get('waerme_kwh') is None and 'Strom' not in z['text'], 'V2-Attrappe ohne 3EM: kein Strom, keine Waerme, Text wie bisher')
    # ---- V3: der echte Lauf 24.09. 11:18:21 bis 17:07:22 (sonde_takt/sonde_o2) ----
    D = lambda h, m, s_=0: dt.datetime(2026, 9, 24, h, m, s_, tzinfo=tz)
    V = {E_VERD: L((D(11, 5), 'off'), (D(11, 20, 50), 'on'), (D(15, 53, 52), 'off'), (D(16, 13, 22), 'on'), (D(16, 24, 52), 'off'),
                   (D(16, 45, 52), 'on'), (D(16, 54, 22), 'off')),
         E_HART: L((D(11, 5), '1')), E_WEICH: L((D(11, 5), '1'), (D(17, 7, 22), '2')),
         E_NETZ: L((D(11, 5), '-500')), E_LAD: L((D(11, 5), '0')), E_OHM: L((D(11, 5), '0')), E_ENTL: L((D(11, 5), '0')),
         E_SOC: L((D(11, 5), '51.6'), (D(17, 0), '77.9')), E_RES: L((D(11, 5), '30')), E_STOPNETZ: L((D(11, 5), '100.0')),
         E_PB: L((D(11, 5), '29.8'), (D(15, 50), '53.5'), (D(17, 0), '53.0')),
         E_PZ: L((D(11, 5), '5.0'), (D(11, 19), '60.0'), (D(17, 8), '5.0')), E_SGST: L((D(11, 5), '1'), (D(11, 18, 40), '4'), (D(17, 7, 40), '1')),
         E_DREI: L((D(11, 5), '106.8'), (D(11, 13), '106.7'), (D(11, 30), '100.7'), (D(16, 29), '159.0'), (D(17, 7), '156.6'), (D(17, 35), '155.0')),
         E_DECKE: L((D(11, 5), '185.0')), E_RESERVE: L((D(11, 5), '20.0')),
         E_RL: L((D(11, 5), '40'), (D(16, 54), '59.1'), (D(17, 0), '50.0'), (D(17, 5), '48.3')),
         E_PEL: L((D(11, 5), '0.0'), (D(11, 20, 50), '2762'), (D(15, 53, 52), '0.0'), (D(16, 13, 22), '2762'), (D(16, 24, 52), '0.0'),
                  (D(16, 45, 52), '2762'), (D(16, 54, 22), '0.0')),
         E_HK_HAUS: L((D(11, 5), 'Aus'), (D(12, 0), 'Ein'), (D(12, 30), 'Aus')), E_HK_NG: L((D(11, 5), 'Aus'))}
    vtV = [(D(17, 6, 5), 'x', {'stand': D(17, 6, 0).isoformat(), 'status': 'OK', 'wp_freigabe': 'aus'})]
    anV, ausV = D(11, 18, 21), D(17, 7, 22)
    zv = lauf_zeile(V, vtV, anV, ausV, ort, 19.68)
    pr(zv['stopp_art'] == 'weich' and zv['klauseln'] == ['satt'] and 'WP satt (Verdichter seit 16:54 aus)' == zv['stopp_grund'],
       'V3 der Lauf 24.09.: %s . Klauseln %s' % (zv['stopp_grund'], zv['klauseln']))
    soll_s = 2.762 * (273 + 11.5 + 8.5) / 60.0
    pr(abs(zv['strom_kwh'] - round(soll_s, 2)) < 0.006 and zv['strom_luecke_min'] == 0.0, 'Strom %.2f kWh = 2762 W x 293 min (SOLL %.2f)' % (zv['strom_kwh'], soll_s))
    soll_w = round(155.0 - 106.7 + round(0.71 * (349 + 1 / 60.0 + 35) / 60.0, 1), 1)
    pr(zv['waerme_kwh'] == soll_w and zv['puffer_vor_kwh'] == 106.7 and zv['puffer_nach_kwh'] == 155.0,
       'Waerme %s kWh = 155,0 - 106,7 + Stehverlust %s (SOLL %s); 5 min vor dem Start, nicht die Anlauf-Delle 100,7' % (zv['waerme_kwh'], zv['stehverlust_kwh'], soll_w))
    pr(zv['waerme_je_kwh'] == round(zv['waerme_kwh'] / zv['strom_kwh'], 2) and zv['hk_haus_min'] == 30 and zv['hk_ng_min'] == 0 and zv['final'] is True,
       'je kWh %s . Heizkreis Haus 30 min, NG 0 . final' % zv['waerme_je_kwh'])
    tv = zv['text']
    pr(len(tv) <= 250 and 'Strom 13,5 kWh' in tv and 'W\u00e4rme \u2248 53 kWh' in tv and 'WP satt' in tv,
       'Klartext V3 (%d Z): %s' % (len(tv), tv.encode('ascii', 'replace').decode()))
    zf = lauf_zeile(V, vtV, anV, ausV, ort, 19.68, ausV + dt.timedelta(minutes=10))
    pr(zf['final'] is False and zf['waerme_kwh'] is None and zf['strom_kwh'] is not None and 'W\u00e4rme folgt' in zf['text'],
       '10 min nach dem Stopp: nicht final, Waerme folgt')
    zf2 = lauf_zeile(V, vtV, anV, ausV, ort, 19.68, ausV + dt.timedelta(minutes=33))
    pr(zf2['final'] is True and zf2['waerme_kwh'] == zv['waerme_kwh'], '33 min nach dem Stopp: final, gleiche Waerme')
    zs = lauf_zeile(V, vtV, D(15, 30), ausV, ort, 19.68)
    pr(zs['waerme_kurz'] is True and zs['waerme_je_kwh'] is None and zs['waerme_kwh'] is None and zs['puffer_nach_kwh'] is not None and 'zu kurz' in zs['text'] and '\u00d7' not in zs['text'],
       'V4: Lauf mit %d min Verdichter, Strom %s kWh -> keine Waermezahl: %s' % (zs['verdichter_min'], zs['strom_kwh'], zs['text'].encode('ascii', 'replace').decode()))
    pr(zv['waerme_kurz'] is False and zv['waerme_je_kwh'] is not None, 'V4: der lange Lauf behaelt seine Waermezahl')
    Vr = dict(V); Vr[E_VERD] = V[E_VERD][:-1]; Vr[E_RL] = L((D(11, 5), '40'), (D(17, 6), '59.2'))
    zr = lauf_zeile(Vr, vtV, anV, ausV, ort, 19.68)
    pr(zr['klauseln'] == ['ruecklauf'] and 'R\u00fccklauf am Ziel (59,2' in zr['stopp_grund'], 'Verdichter an, Ruecklauf 59,2 -> Ruecklauf am Ziel')
    Vr2 = dict(Vr); Vr2[E_RL] = L((D(11, 5), '40'), (D(17, 6), '58.5'))
    zr2 = lauf_zeile(Vr2, vtV, anV, ausV, ort, 19.68)
    pr(zr2['klauseln'] == [], 'Gegenprobe: Verdichter an, Ruecklauf 58,5 (unter Ziel - 1) -> keine Klausel (%s)' % zr2['klauseln'])
    Vk = dict(V); Vk[E_VERD] = L((D(11, 5), 'off'), (D(18, 2), 'on'), (D(18, 22), 'off'))
    Vk[E_SGST] = L((D(11, 5), '1'), (D(18, 0, 20), '4')); Vk[E_WEICH] = L((D(11, 5), '1'), (D(18, 30), '2'))
    zk = lauf_zeile(Vk, vtV, D(18, 0), D(18, 30), ort, 19.68)
    pr('satt' not in zk['klauseln'] and zk['stopp_art'] == 'weich', 'Gegenprobe: Verdichter aus 22 min nach SG4 an (unter 30) -> nicht satt (%s)' % zk['klauseln'])
    Vk2 = dict(Vk); Vk2[E_VERD] = L((D(11, 5), 'off'), (D(18, 2), 'on'), (D(18, 31), 'off')); Vk2[E_WEICH] = L((D(11, 5), '1'), (D(18, 40), '2'))
    zk2 = lauf_zeile(Vk2, vtV, D(18, 0), D(18, 40), ort, 19.68)
    pr(zk2['klauseln'] == ['satt'], 'Gegenstueck: Verdichter aus 31 min nach SG4 an -> satt (%s)' % zk2['klauseln'])
    Vn = dict(V); Vn[E_VERD] = L((D(11, 5), 'off'), (D(12, 0), 'off'))
    zn = lauf_zeile(Vn, vtV, anV, ausV, ort, 19.68)
    pr('satt' not in zn['klauseln'], 'Verdichter lief nie (Wiederholzeile off 12:00) -> nicht satt (%s)' % zn['klauseln'])
    d1 = dt.timedelta(days=-1)
    Vg = {k: [(tt + d1, s_, a_) for tt, s_, a_ in v] for k, v in V.items()}
    zg = lauf_zeile(Vg, [(tt + d1, s_, dict(a_, stand=(zeit(a_['stand']) + d1).isoformat())) for tt, s_, a_ in vtV], anV + d1, ausV + d1, ort, 19.68)
    pr('satt' not in zg['klauseln'] and 'ruecklauf' not in zg['klauseln'], 'vor STOPZIEL_V3 (23.09.): keine V3-Klausel (%s)' % zg['stopp_grund'].encode('ascii', 'replace').decode())
    Vl = dict(V); Vl[E_PEL] = V[E_PEL][:2] + L((D(13, 0), 'unavailable'), (D(13, 10), '2762')) + V[E_PEL][2:]
    zl2 = lauf_zeile(Vl, vtV, anV, ausV, ort, 19.68)
    pr(zl2['strom_luecke_min'] == 10.0 and abs(zl2['strom_kwh'] - (zv['strom_kwh'] - 2.762 * 10 / 60)) < 0.01, '3EM 10 min unavailable: Luecke 10 min ausgewiesen, Strom ohne sie')
    pr(bekannt_aus([zv, zf, dict(zv, version='LAEUFE_V2')]) == {(zv['start'], zv['ende'])}, 'fertig gerechnet: nur final und aktuelle Version')
    al = attr_laeufe([{'text': 'x', 'start': 's', 'ende': 'e', 'dauer_min': 1, 'verdichter_min': 1, 'unten_start_c': 1, 'unten_max_c': 1,
                       'ziel_c': 1, 'akku_kwh': 0, 'netz_kwh': 0, 'stopp_art': 'weich', 'klauseln': []}, zv])
    pr(al[0]['strom_kwh'] == zv['strom_kwh'] and al[1]['strom_kwh'] is None, 'Sensor-Attribute: alte V2-Zeile ohne Energie-Felder wirft nicht')
    hv = heute([zv, zf], D(20, 0))
    pr(hv['laeufe'] == 2 and hv['strom_kwh'] == round(2 * zv['strom_kwh'], 1) and hv['waerme_kwh'] == round(zv['waerme_kwh'], 0), 'heute V3: %s' % hv)
    td = tempfile.mkdtemp()
    try:
        c = os.path.join(td, 'energie.csv')
        n1 = energie_anhaengen(c, [zf, zv]); n2 = energie_anhaengen(c, [zv, zf2]); n3 = energie_anhaengen(c, [dict(zv, version='LAEUFE_V2', start='x')])
        el = open(c).read().splitlines()
        e1 = dict(zip(E_KOPF, el[1].split(';'))) if len(el) > 1 else {}
        pr(n1 == 1 and n2 == 0 and n3 == 0 and len(el) == 2 and el[0].startswith('start;ende;strom_kwh') and len(el[1].split(';')) == len(E_KOPF)
           and e1.get('stopp_art') == 'weich' and e1.get('klauseln') == 'satt',
           'energie.csv: nur final, je Lauf einmal, keine alte Version (%d/%d/%d, %d Zeilen)' % (n1, n2, n3, len(el)))
    finally:
        shutil.rmtree(td, ignore_errors=True)
    json.dumps({'a': [zv, zf, zr, zk, zg, zl2]}, ensure_ascii=True)
    pr(True, 'V3 alles JSON-faehig')
    # ---- V5 SATT_TEXT_V1 (Div. 278): der Lauf 24.09. drei Tage spaeter, also unter STOPZIEL_V4 ----
    d3 = dt.timedelta(days=3)
    V5 = {k: [(tt + d3, s_, a_) for tt, s_, a_ in v] for k, v in V.items()}
    V5[E_VERD] = V5[E_VERD][:-1]   # der Verdichter laeuft beim Stopp
    V5[E_PB] = L((D(11, 5) + d3, '29.8'), (D(17, 0) + d3, '58.5'))   # unten 58,5 >= WPM-Ziel 60 - 2: V3 haette 'ziel' gesagt
    vt5 = [(tt + d3, s_, dict(a_, stand=(zeit(a_['stand']) + d3).isoformat())) for tt, s_, a_ in vtV]
    an5, aus5 = anV + d3, ausV + d3
    md5 = [(D(9, 25) + d3, 'OK', {'satt_ruecklauf_c': 59.4})]
    mit_rl = lambda x: dict(V5, **{E_RL: L((D(11, 5) + d3, '40'), (D(17, 6) + d3, x))})
    z5 = lauf_zeile(mit_rl('59.5'), vt5, an5, aus5, ort, 19.68, None, md5)
    pr(z5['klauseln'] == ['ruecklauf'] and z5['stopp_grund'] == 'R\u00fccklauf am Satt-Punkt (59,5 \u00b0C, gelernt 59,4 \u00b0C)',
       'V5 27.09.: Ruecklauf 59,5 >= gelernt 59,4 -> am Satt-Punkt, keine Ziel-Klausel (%s . %s)' % (z5['klauseln'], z5['stopp_grund'].encode('ascii', 'replace').decode()))
    z5b = lauf_zeile(mit_rl('59.2'), vt5, an5, aus5, ort, 19.68, None, md5)
    pr(z5b['klauseln'] == [], 'V5 Gegenprobe: Ruecklauf 59,2 unter 59,4 -> keine Klausel (V3 haette ruecklauf + ziel gesagt: %s)' % z5b['klauseln'])
    z5c = lauf_zeile(mit_rl('59.5'), vt5, an5, aus5, ort, 19.68, None, [])
    pr(z5c['klauseln'] == [], 'V5: sensor.modell fehlt zur Stoppzeit -> keine Ruecklauf-Klausel (die Vorlage stoppt dann nur an WP satt)')
    z5d = lauf_zeile(mit_rl('59.5'), vt5, an5, aus5, ort, 19.68, None, [(D(9, 25) + d3, 'OK', {'satt_ruecklauf_c': 54.0})])
    pr(z5d['klauseln'] == [], 'V5: gelernter Wert 54 ausserhalb 55..62 -> keine Klausel (wie die Vorlage)')
    z5e = lauf_zeile(mit_rl('59.5'), vt5, an5, aus5, ort, 19.68, None, [(D(9, 25) + d3, 'OK', {'satt_ruecklauf_c': 59.4}), (ausV + d3, 'OK', {'satt_ruecklauf_c': 59.8})])
    pr(z5e['klauseln'] == ['ruecklauf'] and 'gelernt 59,4' in z5e['stopp_grund'], 'V5: der Wert zur Stoppzeit zaehlt, nicht der spaetere')
    V5s = {k: [(tt + d3, s_, a_) for tt, s_, a_ in v] for k, v in V.items()}
    z5s = lauf_zeile(V5s, vt5, an5, aus5, ort, 19.68, None, md5)
    pr(z5s['klauseln'] == ['satt'] and z5s['stopp_grund'] == 'WP satt (Verdichter seit 16:54 aus)', 'V5: WP satt unveraendert (%s)' % z5s['klauseln'])
    d1_ = dt.timedelta(days=1)
    V4s = {k: [(tt - d1_, s_, a_) for tt, s_, a_ in v] for k, v in mit_rl('59.5').items()}
    vt4 = [(tt - d1_, s_, dict(a_, stand=(zeit(a_['stand']) - d1_).isoformat())) for tt, s_, a_ in vt5]
    z4 = lauf_zeile(V4s, vt4, an5 - d1_, aus5 - d1_, ort, 19.68, None, [(tt - d1_, s_, a_) for tt, s_, a_ in md5])
    pr(z4['klauseln'] == ['ziel', 'ruecklauf'] and 'R\u00fccklauf am Ziel (59,5' in z4['stopp_grund'],
       'V5: derselbe Stopp am 26.09. 17:07 (vor STOPZIEL_V4) wird nach V3 gerechnet (%s)' % z4['klauseln'])
    # ---- V6 SATT5_TEXT_V1 (Div. 280): der Lauf 27.09. 12:58:02-~16:xx, WPM satt 13:14:56 (Flanke 17 min nach SG4) ----
    K = lambda h, m, s_=0: dt.datetime(2026, 9, 27, h, m, s_, tzinfo=tz)
    W6 = {E_VERD: L((K(12, 40), 'off'), (K(12, 59, 56), 'on'), (K(13, 14, 56), 'off')),
          E_HART: L((K(12, 40), '1')), E_WEICH: L((K(12, 40), '2'), (K(13, 20, 0), '3')),
          E_NETZ: L((K(12, 40), '-3000')), E_LAD: L((K(12, 40), '0')), E_OHM: L((K(12, 40), '0')), E_ENTL: L((K(12, 40), '0')),
          E_SOC: L((K(12, 40), '90')), E_RES: L((K(12, 40), '20')), E_STOPNETZ: L((K(12, 40), '100.0')),
          E_PB: L((K(12, 40), '50.5'), (K(13, 15), '53.0')), E_PZ: L((K(12, 40), '5.0'), (K(12, 59), '52.2')),
          E_SGST: L((K(12, 40), '1'), (K(12, 58, 56), '4')), E_DREI: L((K(12, 40), '158.0'), (K(13, 16), '161.6')),
          E_DECKE: L((K(12, 40), '185.0')), E_RESERVE: L((K(12, 40), '20.0')), E_RL: L((K(12, 40), '45'), (K(13, 14), '59.3'))}
    vt6 = [(K(13, 6, 20), 'x', {'stand': K(13, 6, 0).isoformat(), 'status': 'OK', 'wp_freigabe': 'aus'})]
    md6 = [(K(9, 25), 'OK', {'satt_ruecklauf_c': 59.4})]
    an6, aus6 = K(12, 58, 2), K(13, 20, 0)
    alt_ab5 = dict(_AB5)
    try:
        _AB5['wert'] = K(13, 0)
        z6 = lauf_zeile(W6, vt6, an6, aus6, ort, 19.68, None, md6)
        pr(z6['stopp_art'] == 'weich' and z6['klauseln'] == ['satt'] and z6['stopp_grund'] == 'WP satt (Verdichter seit 13:14 aus)',
           'V6 27.09.: Flanke 17 min nach SG4, Stopp 13:20 (Ausloeser 5 min) -> WP satt (%s . %s)' % (z6['klauseln'], z6['stopp_grund']))
        _AB5['wert'] = K(14, 0)
        z6b = lauf_zeile(W6, vt6, an6, aus6, ort, 19.68, None, md6)
        pr(z6b['klauseln'] == [], 'V6 Gegenprobe: derselbe Stopp vor der Scharfschaltung von V5 -> nach V4 nicht satt (%s)' % z6b['klauseln'])
        _AB5['wert'] = None
        z6c = lauf_zeile(W6, vt6, an6, aus6, ort, 19.68, None, md6)
        pr(z6c['klauseln'] == [], 'V6: ohne Rueckweg-Datei stopziel5 -> V4 (%s)' % z6c['klauseln'])
        _AB5['wert'] = K(12, 0)
        Wn = dict(W6); Wn[E_VERD] = L((K(12, 40), 'off')); Wn[E_WEICH] = L((K(12, 40), '2'), (K(13, 19, 30), '3'))
        z6d = lauf_zeile(Wn, vt6, an6, K(13, 19, 30), ort, 19.68, None, md6)
        pr(z6d['klauseln'] == ['satt'], 'V6 Pegel: Verdichter nie an, SG4 21 min -> satt (%s)' % z6d['klauseln'])
        z6e = lauf_zeile(Wn, vt6, an6, K(13, 16, 0), ort, 19.68, None, md6)
        pr('satt' not in z6e['klauseln'], 'V6 Pegel-Gegenprobe: SG4 erst 18 min -> nicht satt (%s)' % z6e['klauseln'])
        Wf = dict(W6); Wf[E_VERD] = L((K(12, 40), 'off'), (K(12, 58, 30), 'on'), (K(12, 59, 2), 'off'))
        z6f = lauf_zeile(Wf, vt6, an6, K(13, 8, 0), ort, 19.68, None, md6)
        pr('satt' not in z6f['klauseln'], 'V6: Aus-Flanke 1 min nach SG4, Stopp nach 10 min -> nicht satt (%s)' % z6f['klauseln'])
    finally:
        _AB5.clear(); _AB5.update(alt_ab5)
    _AB5.clear()
    try:
        t5 = stopziel5_ab()
        pr(t5.strftime('%Y-%m-%d %H:%M:%S') == '2026-09-27 17:06:33' and t5.tzinfo is not None,
           'V10 STOPZIEL5_FEST_V1: Scharfschaltung V5 = 27.09. 17:06:33 Ortszeit (%s), ohne Datei' % t5)
    finally:
        _AB5.clear(); _AB5.update(alt_ab5)
    # ---- V7 HEIZKREIS_ABZUG_V1 (Div. 264): Waerme mit K_STEH und Hauskreis aus dem Kern -- der Lauf 24.09. (V, zv) ----
    kh2 = {'k_steh': 0.0146, 'k_n': 7, 'hk': 1.0, 'hk_n': 5}
    z7 = lauf_zeile(V, vtV, anV, ausV, ort, 19.68, None, None, kh2)
    h7 = (349 + 1 / 60.0 + 35) / 60.0
    steh7 = round(0.0146 * (23.0 + (106.7 + 155.0) / 2 / 4.641 - 20.0) * h7, 1)
    soll7 = round(155.0 - 106.7 + steh7 + round(1.0 * 30 / 60.0, 1), 1)
    pr(z7['stehverlust_kwh'] == steh7 == 2.9 and z7['hk_haus_kwh'] == 0.5 and z7['waerme_kwh'] == soll7 == 51.7 and zv['waerme_kwh'] == 52.8,
       'V7 Kern-Modell: Stehverlust %s = K_STEH 0,0146 x (T_mittel 51,2 - 20) x 6,4 h (V6 %s), Hauskreis %s = 1,0 x 30 min -> Waerme %s (V6 %s)'
       % (z7['stehverlust_kwh'], zv['stehverlust_kwh'], z7['hk_haus_kwh'], z7['waerme_kwh'], zv['waerme_kwh']))
    pr(z7['waerme_modell'] == 'Kern: K_STEH 0.0146 (n 7) + Hauskreis 1.00 kWh/h (n 5)' and z7['waerme_je_kwh'] == round(51.7 / zv['strom_kwh'], 2),
       'V7 waerme_modell nennt beide Werte mit n: %s . je kWh %s' % (z7['waerme_modell'], z7['waerme_je_kwh']))
    z7b = lauf_zeile(V, vtV, anV, ausV, ort, 19.68, None, None, {'k_steh': 0.0146, 'k_n': 7, 'hk': None, 'hk_status': 'ZU WENIG: 4 gueltige Faelle (mind. 5)'})
    pr(z7b['waerme_kwh'] == zv['waerme_kwh'] and z7b['stehverlust_kwh'] == zv['stehverlust_kwh'] and z7b['hk_haus_kwh'] is None
       and z7b['waerme_modell'] == 'fest 0.71 kWh/h, ohne Hauskreis (Hauskreis ZU WENIG: 4 gueltige Faelle (mind. 5))',
       'V7 Gegenprobe: K_STEH allein, Hauskreis ZU WENIG -> wie V6 (Waerme %s, Stehverlust %s): %s' % (z7b['waerme_kwh'], z7b['stehverlust_kwh'], z7b['waerme_modell']))
    z7c = lauf_zeile(V, vtV, anV, ausV, ort, 19.68)
    pr(all(z7c[x] == zv[x] for x in ('waerme_kwh', 'stehverlust_kwh', 'waerme_je_kwh', 'hk_haus_min')) and z7c['hk_haus_kwh'] is None
       and z7c['waerme_modell'].startswith('fest 0.71'), 'V7 ohne Kern-Werte (kh fehlt): alle Energie-Felder wie V6')
    Vp = dict(V); del Vp[E_HK_HAUS]
    z7d = lauf_zeile(Vp, vtV, anV, ausV, ort, 19.68, None, None, kh2)
    pr(z7d['hk_haus_kwh'] is None and z7d['waerme_kwh'] == round(155.0 - 106.7 + steh7, 1) == 51.2 and 'Hauspumpe unlesbar' in z7d['waerme_modell'],
       'V7 Hauspumpe unlesbar: Stehverlust nach Kern, kein Hauskreis-Glied (Waerme %s)' % z7d['waerme_kwh'])
    Vw = dict(V); Vw[E_DREI] = [(tt, str(float(s_) + 40.0), a_) for tt, s_, a_ in V[E_DREI]]
    z7e = lauf_zeile(Vw, vtV, anV, ausV, ort, 19.68, None, None, kh2)
    pr(z7e['stehverlust_kwh'] == round(0.0146 * (23.0 + (146.7 + 195.0) / 2 / 4.641 - 20.0) * h7, 1) > z7['stehverlust_kwh'],
       'V7 Gegenprobe: 40 kWh mehr im Puffer -> waermer -> mehr Stehverlust (%s gegen %s)' % (z7e['stehverlust_kwh'], z7['stehverlust_kwh']))
    json.dumps({'a': [z7, z7b, z7c, z7d, z7e]}, ensure_ascii=True)
    td7 = tempfile.mkdtemp()
    try:
        pk = os.path.join(td7, 'parameter.json')
        k0 = kern_heizkreis_lesen(pk)
        par = lambda kw, ks, hw, hs: {'version': 'MODELL_V6', 'stand': '2026-09-28T09:25:40+02:00', 'parameter': {
            'k_steh_kwh_h_k': {'wert': kw, 'n': 7, 'status': ks}, 'hk_haus_nacht_kwh_h': {'wert': hw, 'n': 5, 'status': hs}}}
        json.dump(par(0.0146, 'OK', None, 'ZU WENIG: 4 gueltige Faelle (mind. 5)'), open(pk, 'w'))
        k1 = kern_heizkreis_lesen(pk)
        json.dump(par(0.0146, 'OK (geklemmt: Median 0.004 ausserhalb 0.01..0.05)', 1.02, 'OK'), open(pk, 'w'))
        k2 = kern_heizkreis_lesen(pk)
        json.dump(par(0.2, 'OK', 1.02, 'OK'), open(pk, 'w'))
        k3 = kern_heizkreis_lesen(pk)
        open(pk, 'w').write('{kaputt')
        k4 = kern_heizkreis_lesen(pk)
        pr(k0['k_steh'] is None and k0['hk'] is None and k0['grund'] == 'Kern unlesbar: FileNotFoundError'
           and waerme_modell(k0)[2] == 'fest 0.71 kWh/h, ohne Hauskreis (Kern unlesbar: FileNotFoundError)',
           'V7 Leser: parameter.json fehlt -> keine Werte, Grund im Modell-Text')
        pr(k1['k_steh'] == 0.0146 and k1['k_n'] == 7 and k1['hk'] is None and k1['hk_status'].startswith('ZU WENIG') and waerme_modell(k1)[0] is None,
           'V7 Leser: Hauskreis ZU WENIG (n 4) -> K_STEH gelesen, Modell bleibt V6')
        pr(k2['k_steh'] == 0.0146 and k2['hk'] == 1.02 and k2['hk_n'] == 5 and waerme_modell(k2)[:2] == (0.0146, 1.02),
           'V7 Leser: beide OK (auch "OK (geklemmt ...)") -> Kern-Modell')
        pr(k3['k_steh'] is None and k3['hk'] == 1.02 and waerme_modell(k3)[2] == 'fest 0.71 kWh/h, ohne Hauskreis (K_STEH Wert 0.2 ausserhalb 0.005..0.05)',
           'V7 Leser: K_STEH 0,2 ausserhalb 0,005..0,05 -> verworfen, Modell V6 (%s)' % waerme_modell(k3)[2])
        pr(k4['k_steh'] is None and k4['grund'] == 'Kern unlesbar: JSONDecodeError', 'V7 Leser: kaputte Datei -> wirft nicht (%s)' % k4['grund'])
        json.dump({'version': 'MODELL_V2', 'stand': '2026-09-27T09:25:01+02:00', 'parameter': {'entlade_faktor': {'wert': 0.9, 'status': 'OK'}}}, open(pk, 'w'))
        k5 = kern_heizkreis_lesen(pk)
        pr(k5['k_steh'] is None and k5['hk'] is None and waerme_modell(k5)[2] == 'fest 0.71 kWh/h, ohne Hauskreis (K_STEH fehlt im Kern)',
           'V7 Leser: Kern ohne Heizkreis-Zeilen (MODELL_V2) -> Modell V6 (%s)' % waerme_modell(k5)[2])
        c7 = os.path.join(td7, 'energie.csv')
        alt_z = ['2026-09-24T11:18:21+02:00', '2026-09-24T17:07:22+02:00', '13.49', '0.0', '106.7', '155.0', '4.5', '52.8', '3.91', '30', '0',
                 'weich', 'satt', 'LAEUFE_V4']
        with open(c7, 'w', newline='') as fh:
            w7 = csv.writer(fh, delimiter=';'); w7.writerow(E_KOPF_V6); w7.writerow(alt_z)
        vor7 = open(c7, 'rb').read()
        n7 = energie_anhaengen(c7, [dict(z7, start='2026-09-28T10:00:00+02:00')], '20260928_100000')
        r7 = list(csv.reader(open(c7, newline=''), delimiter=';'))
        b7 = c7 + '.bak_20260928_100000_kopf_v6'
        pr(n7 == 1 and len(r7) == 3 and r7[0] == E_KOPF and r7[1] == alt_z + ['', ''] and os.path.exists(b7) and open(b7, 'rb').read() == vor7
           and open(c7, 'rb').read().startswith(b'start;ende;strom_kwh;') and not os.path.exists(c7 + '.tmp'),
           'V7 energie.csv: Kopf einmal nachgezogen, alte Zeile um zwei leere Felder verlaengert, Kopie byte-gleich')
        e7 = dict(zip(E_KOPF, r7[2]))
        pr(len(r7[2]) == len(E_KOPF) and e7['hk_haus_kwh'] == '0.5' and e7['waerme_kwh'] == '51.7' and e7['waerme_modell'].startswith('Kern: K_STEH 0.0146')
           and e7['version'] == VERSION, 'V7 energie.csv: neue Zeile mit Hauskreis 0,5 und Modell (%s)' % e7['waerme_modell'])
        n7b = energie_anhaengen(c7, [dict(z7, start='2026-09-28T13:00:00+02:00')], '20260928_130000')
        pr(n7b == 1 and energie_kopf(c7, 'x') == 'ok' and not os.path.exists(c7 + '.bak_20260928_130000_kopf_v6') and len(list(csv.reader(open(c7, newline=''), delimiter=';'))) == 4,
           'V7 energie.csv: zweites Schreiben ohne zweite Kopie, Kopf bleibt')
        cf = os.path.join(td7, 'fremd.csv')
        with open(cf, 'w', newline='') as fh:
            csv.writer(fh, delimiter=';').writerows([E_KOPF_V6, alt_z[:13]])
        vorf = open(cf, 'rb').read()
        pr(energie_kopf(cf, 'x') == 'fremd' and energie_anhaengen(cf, [z7], 'x') == -1 and open(cf, 'rb').read() == vorf
           and not any(n_.startswith('fremd.csv.bak') for n_ in os.listdir(td7)),
           'V7 energie.csv: alter Kopf, aber eine Zeile mit 13 Feldern -> fremd, -1, Datei unberuehrt')
    finally:
        shutil.rmtree(td7, ignore_errors=True)
    # ---- V8 DELLE_3H_V1: das Fenster 3 h nach dem Stopp, Folgelauf im Fenster ----
    NACH_MIN = nach_v8
    pr(NACH_MIN == 180, 'V8: NACH_MIN %s (3 h, die Ruhezeit von Verteiler und Kern)' % NACH_MIN)
    V8 = dict(V); V8[E_DREI] = L((D(11, 5), '106.8'), (D(11, 13), '106.7'), (D(11, 30), '100.7'), (D(16, 29), '159.0'), (D(17, 7), '156.6'),
                                 (D(17, 35), '146.0'), (D(18, 30), '144.0'), (D(20, 5), '143.5'))
    z8 = lauf_zeile(V8, vtV, anV, ausV, ort, 19.68)
    soll8 = round(143.5 - 106.7 + round(0.71 * (349 + 1 / 60.0 + 5 + 180) / 60.0, 1), 1)
    pr(z8['puffer_nach_kwh'] == 143.5 and z8['waerme_kwh'] == soll8 and z8['final'] is True,
       'V8: Puffer 3 h nach dem Stopp (143,5, nicht die Delle 146,0 nach 30 min) -> Waerme %s (SOLL %s)' % (z8['waerme_kwh'], soll8))
    z8b = lauf_zeile(V8, vtV, anV, ausV, ort, 19.68, ausV + dt.timedelta(minutes=100))
    pr(z8b['final'] is False and z8b['waerme_kwh'] is None and 'W\u00e4rme folgt' in z8b['text'], 'V8: 100 min nach dem Stopp noch nicht final (Waerme folgt)')
    z8c = lauf_zeile(V8, vtV, anV, ausV, ort, 19.68, ausV + dt.timedelta(minutes=183))
    pr(z8c['final'] is True and z8c['waerme_kwh'] == z8['waerme_kwh'], 'V8: 183 min nach dem Stopp final, gleiche Waerme')
    z8d = lauf_zeile(V8, vtV, anV, ausV, ort, 19.68, None, None, None, ausV + dt.timedelta(minutes=90))
    pr(z8d['final'] is True and z8d['waerme_kwh'] is None and z8d['waerme_je_kwh'] is None and z8d['waerme_modell'].startswith('Folgelauf im Fenster (18:37)'),
       'V8: Folgelauf 90 min nach dem Stopp -> keine Waermezahl, final (%s)' % z8d['waerme_modell'][:60])
    z8e = lauf_zeile(V8, vtV, anV, ausV, ort, 19.68, None, None, None, ausV + dt.timedelta(minutes=200))
    pr(z8e['waerme_kwh'] == z8['waerme_kwh'], 'V8: Folgelauf erst nach dem Fenster -> Waerme wie ohne')
    NACH_MIN = 30; z8g = lauf_zeile(V8, vtV, anV, ausV, ort, 19.68); NACH_MIN = nach_v8
    pr(z8g['puffer_nach_kwh'] == 146.0 and z8g['waerme_kwh'] != z8['waerme_kwh'], 'V8 Gegenprobe: mit 30 min stuende die Delle drin (%s gegen %s)' % (z8g['waerme_kwh'], z8['waerme_kwh']))
    # ---- V9 WAERME_ISG_V1: die gemessene Waerme der ISG (Lauf 24.09. mit gestelltem Zaehler) ----
    global WAERME_ISG, ISG_NACH_MIN
    WAERME_ISG = True
    V9 = dict(V8)
    V9[E_ISG_W] = L((D(11, 0), '1834'), (D(12, 7), '1841'), (D(14, 7), '1856'), (D(16, 7), '1870'), (D(17, 7), '1876'), (D(18, 7), '1880'),
                    (D(19, 7), '1880'))
    V9[E_ISG_S] = L((D(11, 0), '560'), (D(13, 7), '562'), (D(15, 7), '565'), (D(17, 7), '571'), (D(18, 7), '572'))
    z9 = lauf_zeile(V9, vtV, anV, ausV, ort, 19.68)
    j9 = round(46 / z9['strom_kwh'], 2)
    pr(z9['isg_waerme_kwh'] == 46 and z9['isg_je_kwh'] == j9 and z9['isg_status'] == 'OK'
       and ('W\u00e4rme 46 kWh (\u00d7%s)' % de(j9)) in z9['text'] and '\u2248' not in z9['text'],
       'V9: ISG 1880 - 1834 = 46 kWh, x%s, Text ohne ~: %s' % (j9, z9['text'][-70:].encode('ascii', 'replace').decode()))
    pr(z9['waerme_kwh'] == z8['waerme_kwh'], 'V9: die Waermezahl des Puffers bleibt als Rohwert (%s)' % z9['waerme_kwh'])
    z9b = lauf_zeile(V9, vtV, anV, ausV, ort, 19.68, ausV + dt.timedelta(minutes=60))
    pr(z9b['isg_status'] == 'folgt' and 'W\u00e4rme folgt' in z9b['text'], 'V9: 60 min nach dem Stopp -> Waerme folgt')
    z9c = lauf_zeile(V9, vtV, anV, ausV, ort, 19.68, None, None, None, ausV + dt.timedelta(minutes=30))
    pr(z9c['isg_waerme_kwh'] is None and z9c['isg_status'].startswith('Folgelauf') and 'nicht gez\u00e4hlt' in z9c['text'],
       'V9: Folgelauf 30 min nach dem Stopp -> nicht gezaehlt (%s)' % z9c['isg_status'])
    z9d = lauf_zeile(dict(V9, **{E_ISG_S: L((D(11, 0), '560'), (D(19, 0), '560'))}), vtV, anV, ausV, ort, 19.68)
    pr(z9d['isg_waerme_kwh'] is None and 'ISG zaehlte nicht' in z9d['isg_status'], 'V9: ISG-Strom flach (wie bis 08.10.) -> %s' % z9d['isg_status'])
    z9e = lauf_zeile(dict(V9, **{E_ISG_W: []}), vtV, anV, ausV, ort, 19.68)
    pr(z9e['isg_status'] == 'ISG-Zaehler unlesbar' and 'nicht gez\u00e4hlt' in z9e['text'], 'V9: ISG-Zaehler fehlt -> unlesbar')
    h9 = heute([z9], D(20, 0), {'strom_kwh': 3.0, 'netz_kwh': 0.2})
    pr(h9['waerme_kwh'] == 46 and h9['strom_kwh'] == round(z9['strom_kwh'] + 3.0, 1) and h9['netz_kwh'] == round(z9['netz_kwh'] + 0.2, 2) and h9['laeufe'] == 1,
       'V9 heute: ISG-Waerme 46, Strom und Netz mit dem laufenden Lauf: %s' % h9)
    ISG_NACH_MIN = 0; z9g = lauf_zeile(V9, vtV, anV, ausV, ort, 19.68); ISG_NACH_MIN = 75
    pr(z9g['isg_waerme_kwh'] == 42, 'V9 Gegenprobe: Fenster 0 min -> 42 statt 46 (die letzte Stunde fehlt)')
    WAERME_ISG = False
    z9r = lauf_zeile(V9, vtV, anV, ausV, ort, 19.68)
    pr('\u2248' in z9r['text'] and heute([z9], D(20, 0), {'strom_kwh': 3.0})['waerme_kwh'] == round(z9['waerme_kwh'], 0)
       and heute([z9], D(20, 0), {'strom_kwh': 3.0})['strom_kwh'] == round(z9['strom_kwh'], 1),
       'V9 Rueckweg WAERME_ISG False -> Text und heute wie V8')
    WAERME_ISG = True
    # ZUSTAND_URL_V1 (e5412b): post_state schreibt mit ZUSTAND_URL dorthin, ohne an die eigene Adresse; gelesen wird immer ueber HASS_URL
    class _R:   # Attrappe fuer requests: merkt sich die Adressen, ruft nie ein Netz
        def __init__(self):
            self.urls = []
        def post(self, url, **k):
            self.urls.append(('POST', url)); return type('A', (), {'status_code': 200, 'text': ''})()
        def get(self, url, **k):
            self.urls.append(('GET', url)); return type('A', (), {'status_code': 200, 'text': '', 'json': lambda s_: {}})()
    _alt_env = {k: os.environ.get(k) for k in ('ZUSTAND_URL', 'HASS_URL', 'HASS_TOKEN')}
    try:
        os.environ.update({'HASS_URL': 'http://127.0.0.1:1/', 'HASS_TOKEN': 't'})
        for zu, soll in ((None, 'http://127.0.0.1:1/api/states/sensor.x'), ('', 'http://127.0.0.1:1/api/states/sensor.x'),
                         ('  http://127.0.0.1:2/ ', 'http://127.0.0.1:2/api/states/sensor.x')):
            os.environ.pop('ZUSTAND_URL', None)
            if zu is not None:
                os.environ['ZUSTAND_URL'] = zu
            h_ = HA.__new__(HA); h_.url = 'http://127.0.0.1:1'; h_.tok = 't'; h_.h = {}; h_.r = _R()
            try:
                h_.post_state('sensor.x', 's', {}); h_.get('/api/config')
                pr(h_.r.urls == [('POST', soll), ('GET', 'http://127.0.0.1:1/api/config')], 'ZUSTAND_URL_V1 ZUSTAND_URL=%r -> %s' % (zu, h_.r.urls))
            except Exception as e_:
                pr(False, 'ZUSTAND_URL_V1 ZUSTAND_URL=%r wirft %s: %s' % (zu, type(e_).__name__, e_))
    finally:
        for k, v in _alt_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    print('SELBSTTEST %s: %d ok / %d FEHL' % (VERSION, ok, fehl))
    return fehl == 0


if __name__ == '__main__':
    sys.exit(main())
