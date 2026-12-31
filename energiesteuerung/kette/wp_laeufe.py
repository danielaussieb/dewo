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


def __getattr__(name):   # PRUEFTEIL_V1: der Selbsttest liegt in basis/pruef/wp_laeufe_teil.py und kommt erst, wenn jemand ihn braucht
    if name not in ('selftest',):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'basis', 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'wp_laeufe', name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true'); ap.add_argument('--cron', action='store_true'); ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return 0 if __getattr__('selftest')() else 1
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


if __name__ == '__main__':
    sys.exit(main())
