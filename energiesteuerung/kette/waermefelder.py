#!/usr/bin/env python
# waermefelder.py - B2.5 Schattenbau. Rechnet die WAERMEFELDER auf der Zeitachse von
# PLAN48 und legt sie DANEBEN. Fasst zeitreihe.py NICHT an.
#
#   t_aussen[]          Grad C  je Stunde   (Open-Meteo, Stunde 0 gegen Messung geprueft)
#   ghi[]               W/m2    je Stunde   (Open-Meteo shortwave_radiation)
#                       M12_ZEIT_V1: Mittel ueber [t, t+1) = Open-Meteo-Stempel t+1
#   waermebedarf_kwh[]  kWh_th  je Stunde   (B2-Gerade, verteilt ueber die Temperaturdifferenz)
#   puffer_t / ww_t     Grad C  Startzustand + nachgerechneter Bestand
#   quelle / guete                          (welche Quelle, wie sicher)
#
# Aufruf auf LXC 107:   . ~/.wp_env && ~/wp/bin/python ~/waermefelder.py
#   --selftest   prueft die Rechenlogik gegen Attrappen, fragt nichts ab
#   --json PFAD  Ergebnis zusaetzlich als JSON ablegen
# Ohne Flag = DRY RUN: liest, rechnet, zeigt. Publiziert NICHTS, schreibt nichts ins System.
# ROLLEN_WF_V1 (09.11.2026, w0911, OPTIMIEREN 4 Schritt 3 = Zielbild E1): die Entities des Waermeplans ueber Rollen aus ~/anlage
#   (Katalog V6); fehlt eine Rolle am Standort, fragt der Plan eine Entity, die es nicht gibt (HTTP 404 = toter Sensor) und nimmt seinen
#   Rueckfall. Rechnung gleich.
# WF_DING_V1 (13.11.2026, Block U8b Zulieferer): der Waermeplan traegt jeden Standort -- Groesse null statt Abbruch.
#   Ohne Ding am Platz puffer hat der Plan keinen Leser (der Verteiler rechnet dort mit Groesse null): 'AUS: kein Puffer an diesem
#   Standort', rc 0, keine Frage an HA, keine Datei, nichts publiziert (bis hier: ABBRUCH an jedem Standort ohne Puffer, in der Kette
#   alle 15 min 'waermefelder rc=1' im Takt-Log). Ohne Ding am Platz aussen keine Abnahme der Stunde 0 (keine Messung: die Prognose
#   gilt ungeprueft; bis hier ABBRUCH, kein Waermeplan, der Verteiler ohne Plan). Ohne Ding am Platz pv keine Frage nach der Guete
#   (None; bis hier ABBRUCH, ha() wirft SystemExit am 'weichen' except vorbei). Ein unlesbarer Standort oder einer, an dem pruefe()
#   etwas meldet, ist nie 'ohne' (wie vorher; tot ist nicht fehlend). Referenzstandort: alle Plaetze besetzt, Rechnung gleich. Rueckweg: ein --zurueck.
# WF_OHNE_PUFFER_V1 (14.11.2026, EW4 par. 4 T3; Fassung nach WF_DING_V1): ohne Ding am Platz puffer, aber MIT einem Ding am Platz haus
#   (Waermespeicher mit Heizkreis) rechnet der Plan den Waermebedarf der 48 Planstunden aus einem einfachen Modell: Verlust je Kelvin
#   [kW/K] x (Haus-Normal - Aussentemperatur der Prognose-Stunde), nie negativ. Der Verlust je Kelvin ist eine ANGABE DES STANDORTS:
#   Kennwert verlust_kw_k am Ding am Platz haus (eine Zahl 0,01..5 kW/K, sonst ungueltig). Der gelernte Wert des Lerners Haus
#   (sensor.modell haus_kw_k) geht vor, wenn er gilt (HAUS_KERN an und Status OK, dieselbe Pruefung wie haus_kern_wert; heute haengt
#   der Lerner selbst am Puffer, dann gilt die Angabe). Fehlen Angabe und Lernwert: 'AUS: kein Puffer an diesem Standort -- ohne Puffer:
#   kein Verlust je Kelvin angegeben ...', rc 0, keine Reihe, nichts publiziert (kein Code-Wert). Haus-Normal: der Regler
#   haus_mittel_normal_c (17..24 C), sonst HAUS_T_REF mit Grund. Ohne Ding am Platz aussen gilt die Prognose der Stunde 0 ungeprueft
#   (wie WF_DING_V1); ein toter Aussenfuehler steht als Ausfall da (WF_FUEHLER_TOT_V1), eine fehlende Prognose bricht ab (ABBRUCH-Zeile, kein
#   Traceback). Attribute wie der Waermeplan mit Puffer, soweit sie ohne Puffer Sinn haben: lauf, zeiten, t_aussen, ghi, waermebedarf_kwh,
#   stehverlust_kwh / solar_kwh / abbrand_kwh (je 48 x 0,0: Groesse null wie dinge_null im Verteiler), quelle, bedarf_48h_kwh,
#   bedarf_24h_kwh, bedarf_haus_48h_kwh, bedarf_quelle (nennt die Quelle des Verlusts), wetter_*, publiziert_um; OHNE puffer_t,
#   puffer_kwh, ww_t, guete. Kein Kniff des Puffers (ETA-Pumpe, Fenster, Nachladen, NG-Kreis, Fortschreibung). Mit Puffer (Referenzstandort)
#   wird der Zweig nie betreten. Rueckweg: ein --zurueck, oder nur die Regel: sed -i 's/^WF_OHNE_PUFFER = True/WF_OHNE_PUFFER = False/' ~/waermefelder.py
# WF_ANGABE_V1 (22.12.2026, Hausbild Schritt 2, V156): der Waermeplan MIT Puffer an jedem Haus. Der Plan mit Puffer verlangte die drei Regler der
#   Heizgerade (wp_bedarf_gerade_a/_b, wp_heizgrenze; Gruppe eigen, nur am Referenzstandort): jedes andere Haus mit Puffer bekam 'ABBRUCH: B2-Schraube
#   nicht lesbar' -- keinen Waermeplan und damit keinen Plan. Jetzt: erklaert der Standort die Vorlage puffer.inhalt_kwh als fehlend (ohne_vorlage) UND
#   kennt HA einen der drei Regler nicht (HTTP 404), rechnet derselbe Lauf wie ohne Puffer (WF_OHNE_PUFFER_V1), dazu der Puffer: Inhalt aus seinen
#   Fuehlern mal Groesse (Kennwert volumen_l, puffer_faktor), Stehverlust im selben Verhaeltnis, Solar aus Flaeche, Neigung und Richtung (Kennwerte der
#   Solarthermie, sonst 10 m2 / 45 Grad / Sued), laufender Abbrand (Abgasfuehler; Kennwerte ladung_kwh, brenn_h). Hausbedarf: verlust_kw_k, sonst
#   heizwaerme_kwh_jahr / (24 h x 3500 Gradtage), sonst -- nur mit Puffer -- 0,25 kW je Kelvin mit Hinweis im Sensor (ohne Zahl stuende der ganze Plan).
#   An Tagen ueber der Heizgrenze (Tagesmittel, Kennwert heizgrenze_c, sonst 15 C) kein Bedarf: dieselbe Zaehlung wie die Gradtage. Neu auch ohne
#   Puffer: Folgetage (weit_tage) und Schnee. Referenzstandort: ohne_vorlage leer -> keine Frage mehr als vorher, Rechnung gleich.
#   Rueckweg: sed -i 's/^WF_ANGABE = True/WF_ANGABE = False/' ~/waermefelder.py
# OHNE_VORLAGE_WF_V1 (23.11.2026, EW3 T2 "Vorlagen-Reste aus den Rollen"): die Messung der Stunde 0 liest die Referenzstandort-Vorlage aussen.ehrlich_c
#   (sensor.wp_aussentemperatur_ehrlich: in Referenzstandort der ETA-Fuehler, ersatzweise die ISG). Fehlt sie ERKLAERT (anlage.json ohne_vorlage nennt sie UND
#   HA antwortet HTTP 404, FEHLT_STANDORT_V1), gilt die Rolle aussen.kessel_c direkt (der Fuehler am Platz aussen, ohne Auswahl zwischen zwei
#   Fuehlern); ist auch sie tot oder fehlt: ABBRUCH wie bisher. Nicht erklaert, tot oder unlesbar: ABBRUCH wie bisher (tot ist nie 'fehlt').
#   Der Ersatz steht im Status: Zeile 'ohne Vorlage: ...' und Attribut ohne_vorlage (nur mit Ersatz; Referenzstandort zeichengleich). Rueckweg: ein --zurueck e0112b.
# SCHATTEN_REST_V1 (04.12.2026, Buendel e3612b, Vertrag S9 Stufe 2 'Zulieferer im Schatten'): mit der Umgebung ES_SCHATTEN=1 (setzt nur die App, auf dem
#   Rechner nie) publiziert --publish nicht ueber MQTT -- weder Import noch Verbindung --, sondern ueber ~/schatten_rest.py: dieselben drei Nachrichten,
#   beim disconnect POST /api/states/<eid> an HASS_URL (das Lesetor der App) mit genau dem Zustand und den Attributen, die HA aus ihnen bildet (beide
#   Publish-Stellen: mit und ohne Puffer; eine gescheiterte Ablage wirft wie ein toter Broker, rc 1). Riegel (Nacharbeit): eta_lesen fragt im Schatten nie
#   die ETA -- ohne frischen Zwischenstand gilt derselbe Weg wie 'Geraet nicht erreichbar' auf dem Rechner. Ohne ES_SCHATTEN zeichengleich (Gleich-Gate ein/claude/zulieferer_schatten_gleich.py). Rueckweg: ein --zurueck e3612b.
# MELDEN_APP_V1 (09.12.2026, Buendel e5512a, Vertrag SCHNITT_48 1a): mit ES_SCHATTEN=1 UND ES_MELDET=1 (setzt nur die App, wenn sie die Kette selbst
#   meldet) publizieren beide Stellen (mit und ohne Puffer) per paho statt in die Ablage des Lesetors; Zugang nur aus der Umgebung (MQTT_HOST und
#   MQTT_USER -- fehlt einer: keine Vorgabe-Adresse, ABBRUCH, rc 1); ein gescheitertes Senden wirft wie auf dem Rechner (rc 1). Der Riegel in eta_lesen
#   gilt nur im Schatten OHNE ES_MELDET: meldet die App, ist sie die einzige Kette und fragt die ETA selbst (der Zwischenstand ~/waermefelder_eta.json
#   wird ihr eigener); erreicht sie das Geraet nicht, derselbe Weg wie auf dem Rechner. Ohne ES_MELDET (und ES_MELDET ohne ES_SCHATTEN) zeichengleich
#   (Gleich-Gate ein/claude/melden_gleich.py). Rueckweg: ein --zurueck e5512a.

import math, os, sys, json, datetime as dt
_SCHATTEN = os.environ.get('ES_SCHATTEN') == '1'   # SCHATTEN_REST_V1: nur die App setzt es
def meldet(umg=None):   # MELDEN_APP_V1: meldet die App selbst? Nur ES_SCHATTEN=1 UND ES_MELDET=1 (genau '1'); ES_MELDET allein gilt nicht
    u = os.environ if umg is None else umg   # MELDEN_APP_V1
    return u.get('ES_SCHATTEN') == '1' and u.get('ES_MELDET') == '1'   # MELDEN_APP_V1
def melden_fehlt(umg=None):   # MELDEN_APP_V1: '' wenn MQTT_HOST und MQTT_USER in der Umgebung stehen, sonst der Grund (nie eine Vorgabe-Adresse)
    u = os.environ if umg is None else umg   # MELDEN_APP_V1
    f = [k for k in ('MQTT_HOST', 'MQTT_USER') if not str(u.get(k) or '').strip()]   # MELDEN_APP_V1
    return ('MELDEN_APP_V1: ES_MELDET ohne %s in der Umgebung -- keine Vorgabe-Adresse, nichts gesendet' % ' und '.join(f)) if f else ''   # MELDEN_APP_V1
_MELDET = meldet()   # MELDEN_APP_V1: die App meldet (MQTT per paho statt Ablage beim Tor)
_UEBER_TOR = _MELDET and os.environ.get('ES_MELDEWEG') == 'tor'   # MELDEWEG_V1 (Paket 46): das Haus hat keinen MQTT-Broker -- dieselben Zustaende durch das Schreibtor der App
def melden_pruefen(umg=None):   # MELDEN_APP_V1: vor jedem paho-Weg -- meldet die App ohne Zugang in der Umgebung: ABBRUCH (rc 1), nie die Vorgabe-Adresse
    if _MELDET and melden_fehlt(umg):   # MELDEN_APP_V1
        raise SystemExit('ABBRUCH: ' + melden_fehlt(umg))   # MELDEN_APP_V1
if os.path.dirname(os.path.abspath(__file__)) not in sys.path:   # ROLLEN_WF_V1 (nur B): geladen per Datei (winterprobe) liegt ~/basis sonst nicht im Suchpfad
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # ROLLEN_WF_V1 (nur B)
from basis import anlage as basis_anlage   # ROLLEN_WF_V1 (nur B)
from basis import brenndauer   # BRENNDAUER_V1
from basis import puffer_schaetzer as PS   # PUFFER_BILD_V1
from basis import heizlerner, lernregel   # HEIZ_LERNER_V1
from basis import norm as basis_norm   # FUEHLER_ECHT_V1
def _rolle(schluessel):   # ROLLEN_WF_V1 (nur B): Schluessel -> entity_id aus ~/anlage; Rolle fehlt am Standort -> eine Entity, die es nicht gibt (HTTP 404 wie ein toter Sensor)
    try:   # ROLLEN_WF_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_WF_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_WF_V1 (nur B)
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLEN_WF_V1 (nur B)
def _ohne(platz):   # WF_DING_V1: kein Ding an diesem Platz -- nur an einem lesbaren Standort ohne Befund von pruefe(), sonst nie (wie vorher)
    try:   # WF_DING_V1
        return not basis_anlage.pruefe() and not basis_anlage.hat_platz(platz)   # WF_DING_V1
    except Exception:   # WF_DING_V1
        return False   # WF_DING_V1

ARGS = sys.argv[1:]
HOME = os.path.expanduser('~')

# ---- Festwerte, alle mit Herkunft ------------------------------------------------
HEIZGRENZE = 16.3          # SELBSTTEST-Wert -- LIVE aus input_number.wp_heizgrenze (B2_QUELLE_V1 08.09.2026, Block hinter def zahl). Herkunft der Zahl: B2_V2 27.08.2026, Zyklus-Knick 16,25 aus der Winterbilanz, MASTER 77; vorher 15.3
B2_A, B2_B = 111.0, 6.55   # SELBSTTEST-Werte -- LIVE aus input_number.wp_bedarf_gerade_a/_b (B2_QUELLE_V1). Bedarf = A - B*T [kWh/Tag]; Herkunft: B2_V2 27.08.2026, R2 0,72, 203 Laeufe, +-25 % je Klasse; vorher 80.7, 5.26
KWH_JE_K = 1.547           # je Puffer-Fuehlerzone: 1333 L * 1,16 Wh/(l*K) [gemessen aus dem Helfer]
PUFFER_BASIS = 23.0        # Grad C, ab hier zaehlt Waerme als nutzbar
GUETE_P25 = None           # GUETE_QUELLE_V1 (02.09.2026): kein Literal mehr.
#   Der Wert kommt im LIVE-Pfad aus input_number.pv_guete_p25 (die EINE
#   Quelle, MASTER 13b.8). Hier None, damit --selftest nichts abfragt.
ETA_PUFFER = [_rolle('puffer.oben_c'), _rolle('puffer.mitte_c'), _rolle('puffer.unten_c')]
ETA_WW = _rolle('ww.eta_c')
T_LIVE = _rolle('aussen.ehrlich_c')
# HK_MODELL_V1 (07.10.2026, Betreiber: 'ists nicht richtig dass der verteiler selbst weiss ... wann welcher abnehmer grad laeuft'):
#   Der Hausbedarf fliesst nur, wenn die ETA-Hauspumpe laeuft. Der ETA schaltet sie nach einer GEDAEMPFTEN Aussentemperatur
#   (Dauerbetrieb, Heizgrenze 17): Fit 10.-28.09. tau 6 h, an unter 15,5, aus ueber 17,5 C -> 97 % der Viertel; Pruefung
#   29.09.-07.10. (nicht in der Eichung) 92 %. Gemessen in Ruhefenstern ohne WP/Solar/Holz: Pumpe aus -> Hausentnahme 0,0 kWh/h
#   (n 116), Pumpe an -> 1,0 kWh/h (Median, n 32). Die alte Verteilung legte den Tagesbedarf auf die kalten Nachtstunden,
#   in denen die Pumpe im Herbst steht. Menge je Pumpenstunde = die B2-Gerade je Stunde: (A - B*t)/24 -- im Winter (Pumpe
#   durchgehend, alle Stunden unter der Heizgrenze) ergibt das genau die alte Tagessumme.
#   Die Prognose ist kaelter als der eigene Fuehler, auf den B2 und der ETA geeicht sind: gemessen 10.09.-07.10. (Open-Meteo-
#   Archiv gegen ETA-Fuehler, 658 Stunden) Median +2,0 K, nachts +2,5..+3,2, mittags +0,1..+0,3 -> HK_VERSATZ je Ortsstunde.
#   Rueckweg: HK_MODELL = False (Bedarf wie vorher).
HK_MODELL = True
HK_PUMPE = _rolle('hk.pumpe')
HK_AUSSEN = _rolle('aussen.kessel_c')
HK_TAU_H, HK_EIN_C, HK_AUS_C = 6.0, 15.5, 17.5
HK_VERSATZ = (3.2, 3.1, 2.8, 2.8, 2.6, 2.5, 2.5, 2.4, 1.7, 1.0, 0.4, 0.1, 0.2, 0.2, 0.3, 0.3, 0.6, 0.9, 2.0, 2.6, 2.8, 2.8, 2.7, 2.8)
# HK_FENSTER_V1 (01.11.2026, b0111a, Betreiber 31.10. 21:29 'ja wir probieren A'): die Heizzeiten der ETA (Haus-Heizkreis) im Plan.
#   Ausserhalb der Zeitfenster laeuft der Kreis im Absenkbetrieb: Vorlauf = Kurve - 'Vorlauf Absenkung'; die ETA schaltet die Pumpe
#   ab, wenn das unter 'Aus bei Heizkurve unter' faellt ('bei niedriger Heizkurve: Abschalten') oder die gedaempfte Aussentemperatur
#   ueber der 'Heizgrenze fuer Absenken' liegt. Gelesen per REST von der ETA (nur GET; 30 Anfragen, ~0,2 s je Anfrage gemessen
#   SR3110F), nur wenn der Zwischenstand aelter als HK_F_FRISCH_S ist, hoechstens HK_F_BUDGET_S und in der Kette nur bis
#   HK_F_KETTE_ENDE_S nach dem Start des Laufs (der Takt bricht den Waermeplan nach 25 s ab, STAND 3.13); sonst der
#   Zwischenstand ~/waermefelder_eta.json (frisch HK_F_FRISCH_S, Rueckfall bis HK_F_ALT_S); ohne beides: ohne Fenster wie bisher
#   (die Pumpe laeuft nach der Aussentemperatur), Grund in hk_fenster. URIs gemessen SR3110F 31.10.2026 (Menue der ETA, 309 Objekte).
#   Rueckweg: sed -i 's/^HK_FENSTER = True/HK_FENSTER = False/' ~/waermefelder.py
HK_FENSTER = True
# ETA_UMGEBUNG_V1 (10.12.2026, A7/U4, Code der Kette oeffentlich): die Adresse des Kessels steht nicht mehr im Code. Sie kommt aus der Umgebung
#   ETA_URL (die App setzt sie aus eta.json im Konfigurationsordner), sonst aus ~/.wp_env (Rechner). Fehlt sie: keine Anfrage, derselbe Weg
#   wie 'Geraet nicht erreichbar' (Zwischenstand bis HK_F_ALT_S, danach ohne Fenster). Am Referenzstandort ist es dieselbe Adresse wie vorher.
ETA_URL = (os.environ.get('ETA_URL') or '').strip().rstrip('/')   # ETA_UMGEBUNG_V1
HK_F_TAGE = ((1082, 1083, 1084), (1086, 1087, 1088), (1090, 1091, 1092), (1094, 1095, 1096),
             (1098, 1099, 1100), (1102, 1103, 1104), (1106, 1107, 1108))   # Montag..Sonntag, je drei Zeitfenster
HK_F_SLOT = '/120/10102/12113/0/%d'
HK_F_URI = (('heizzeiten', '/120/10102/12113/0/0'), ('auto', '/120/10102/0/0/12126'), ('absenkung', '/120/10102/0/0/12107'),
            ('aus_unter', '/120/10102/0/0/12168'), ('niedrig', '/120/10102/0/0/14052'), ('hg_absenken', '/120/10102/0/0/12097'),
            ('p10', '/120/10102/0/0/12103'), ('p_10', '/120/10102/0/0/12104'), ('vmax', '/120/10102/0/0/12108'))
HK_F_CACHE = os.path.expanduser('~') + '/waermefelder_eta.json'
HK_F_FRISCH_S, HK_F_ALT_S, HK_F_BUDGET_S = 3 * 3600, 24 * 3600, 12.0
HK_F_KETTE_ENDE_S, HK_F_MIN_S = 18.0, 3.0   # Kette: Lesen endet 18 s nach dem Start (+ <= 5 s einer laufenden Anfrage < 25 s); unter 3 s Rest nicht anfangen
import time as _hk_time
HK_F_T0 = _hk_time.time()                   # Start des Laufs (Import), Bezug fuer HK_F_KETTE_ENDE_S
HK_SCHIEBER_EID = _rolle('hk.schieber_stellwert')
HK_VL_K_JE_PCT = 1.45 / 20.0   # Schieber: 1 Stufe = 20 % = 1,45 K Vorlauf (gemessen 09.09.)
HK_RAUM_C = 21.0               # fuer den Anteil, wenn die Pumpe abgesenkt weiterlaeuft: (Vorlauf abgesenkt - Raum) / (Vorlauf - Raum)
HK_LEITUNG_KW = 0.5            # GEBAEUDE_V1: die Nahwaermeleitung verliert ~0,45-0,6 kW, solange die Hauspumpe laeuft -- steht sie, faellt das weg
# HAUS_NACHLADEN_V1 (01.11.2026, b0111a, Betreiber 31.10. 20:53 'ja das geht alles gerne'): der Hausbedarf in zwei Teilen -- der Verlust
#   (HAUS_KW_K x (20 - t) je Pumpenstunde, Regler) und das Nachladen des Hauses als Speicher. Fehlbetrag d [K] gegen normal: jetzt
#   gemessen (Mittel aller Raeume = Abluft der Lueftung, Betreiber 31.10.: 'ja sollte so sein'; normal = Regler
#   input_number.haus_mittel_normal_c, gesetzt aus dem Median vor dem Urlaub), dazu in Stunden, in denen die ETA absenkt, was dem Haus
#   fehlt (Bedarf x (1 - Anteil), ohne die Leitung, wenn die Pumpe steht) / HAUS_NACH_C. Laeuft die Pumpe, kommt zusaetzlich
#   HAUS_NACH_K x d (hoechstens HAUS_NACH_MAX_KW) -- so viel mehr gibt die Fussbodenheizung an ein kaelteres Haus ab. Gemessen 30./31.10.:
#   Vorheiz-Nacht >= 4,6 kW aus dem Puffer bei ~3 K unter normal (der Plan rechnete 3,4; K >= 0,57). [C, K gesetzt; widerlegt, wenn die Puffer-
#   Entnahme nach einer Absenk-Nacht oder nach dem Urlaub mehr als 30 % neben dem Plan liegt.] Regler unlesbar/nicht gesetzt oder
#   Raumtemperatur fehlt -> kein gemessener Fehlbetrag (die Fenster-Rechnung bleibt), Grund in hk_fenster.
#   Rueckweg: sed -i 's/^HAUS_NACHLADEN = True/HAUS_NACHLADEN = False/' ~/waermefelder.py
HAUS_NACHLADEN = True
HAUS_MITTEL_EID = _rolle('haus.mittel_c')
HAUS_MITTEL_OHNE = 'kein Fuehler fuer die Haustemperatur eingerichtet'   # OHNE_ABLUFT_V1: wie vt_01_basis.py -- ohne die Rolle keine Abfrage
# ABBRAND_UHR_V1 (01.11.2026, b0111e; M0111C 01.11.: Abbrand seit 12:33, der Plan um 13:36 legte 4,9 h ab 13:00 -- Ende 17:56 statt
#   18:33): der Kern rechnet den laufenden Abbrand ab jetzt (Bestand, Reichweite), die Leser (Verteiler stunde_zu_viertel, Zeitstrahl)
#   legen abbrand_kwh aber auf die Uhrstunde ab Stunde 0 (PLAN48-Beginn, vor jetzt). Darum geht abbrand_kwh ab dem Beginn von Stunde 0
#   hinaus (Rest + jetzt - Stunde 0), der Kern selbst bleibt ab jetzt; rechnet der Kern anders als Rate x Anteil, bleibt seine Reihe.
#   Brennt der Kessel laenger als die Median-Dauer (Abgas noch ueber ABGAS_AN_C), bleibt ein Viertel Rest, statt den Abbrand zu vergessen.
#   Rueckweg: sed -i 's/^ABBRAND_UHR = True/ABBRAND_UHR = False/' ~/waermefelder.py
ABBRAND_UHR = True
ABBRAND_REST_MIN_H = 0.25
# BRENNDAUER_V1 (30.12.2026, Div. 329): wie schnell eine Kesselfuellung ihre Waerme abgibt, misst der Waermeplan an jedem Feuer (basis/brenndauer.py) und
#   rechnet ab dem dritten damit, wenn die Menge je Fuellung (ladung_kwh) angegeben ist, sonst und vorher mit der Angabe brenn_h, ohne sie mit 6 h. Gemessen an 25 Feuern im Dezember: 74 kWh in 3,0 h statt 12,7 kWh/h
#   ueber 6 h; waehrend es brannte, zaehlte der Plan bis zu 54 kWh, die nicht mehr kamen, und sagte das naechste Feuer im Mittel 16 h zu spaet an.
#   brenn_gemessen_h im Sensor sagt es dem Verteiler (er rechnet geplante Feuer genauso). Gelernt wird nur in Laeufen mit --publish.
#   Rueckweg: sed -i 's/^BRENNDAUER = True/BRENNDAUER = False/' ~/waermefelder.py
BRENNDAUER = True
# WETTER_SPEICHER_V1 (02.11.2026, b0211w, Div. 332): Open-Meteo antwortete am 02.11. zwischen 14:21 und 16:36 sechsmal HTTP 503
#   (ueberlastet), der Waermeplan brach jedes Mal ab, um 16:36 verwarf der Verteiler den 45 min alten Waermeplan: 15 min ohne Plan,
#   BYD-Manager und Auto-Deckel im Rueckfall. Jetzt landet jede gute Antwort (7 Tage statt 4), die die Planstunden abdeckt, in
#   WETTER_DATEI; scheitert Open-Meteo oder ist die frische Antwort luckenhaft, rechnet der Lauf mit der gespeicherten Antwort
#   DERSELBEN Abfrage weiter, solange sie die 48 Planstunden abdeckt (sonst bricht auf_achse ab wie bisher) -- mit 7 Tagen rund
#   5 Tage. Die Sonne aus dem Speicher gilt nur bis WETTER_SOLAR_MAX_H (danach Solarterm 0: keine erfundene Sonne, Spez 2.4.1),
#   die Temperatur bis zum Ende der Abdeckung. Attribute wetter_quelle (live / Speicher), wetter_stand, wetter_alter_h,
#   wetter_reicht_bis, wetter_solar, wetter_grund. Rueckweg: sed -i 's/^WETTER_SPEICHER = True/WETTER_SPEICHER = False/' ~/waermefelder.py
#   (dann 4 Tage, kein Speicher, wie vorher).
WETTER_SPEICHER = True
WETTER_DATEI = os.path.expanduser('~') + '/waermefelder_om.json'
WETTER_TAGE = 7
WETTER_SOLAR_MAX_H = 24.0
HAUS_NORMAL_EID = _rolle('regler.haus_mittel_normal_c')
HAUS_NORMAL_MIN, HAUS_NORMAL_MAX = 17.0, 24.0   # Regler-Minimum 15 = 'nicht gesetzt'
HAUS_NACH_C = 60.0         # kWh je K: das Haus als Ganzes (GEBAEUDE_V1: Masse 66-70; Nacht 18./19.10. ohne Pufferwaerme 0,3 K in 10 h ~ 64 kWh/K)
HAUS_NACH_K = 0.8          # kW je K Fehlbetrag: Mehrabgabe der Fussbodenheizung an ein kaelteres Haus
HAUS_NACH_MAX_KW = 4.0
HAUS_NACH_TOTBAND_K = 0.3  # gemessener Fehlbetrag erst ab 0,3 K (Schwankung der Abluft)
HAUS_MITTEL_ALT_MIN = 1440  # aelter -> nicht gewertet (last_reported, sonst last_updated; die Abluft meldet nur Aenderungen, 0,1 K, Pausen ueber 3 h gemessen)
# NG_KREIS_V1 (13.10.2026, Betreiber: "sauber den echten bedarf aller heizkreise verlaesslich abbildet"): der Nebengebaeude-Kreis
#   als eigener Term neben dem Hauskreis. Pumpe nach gedaempfter Aussentemperatur am eigenen Fuehler (ETA-Heizgrenze 8 C):
#   erster Start 13.10. 03:51 bei live 6,2 C -- gedaempft mit tau 3,5 h genau 8,0 C (tau 6 h gaebe 9,3); Hysterese 1 K
#   [Annahme, der Kern prueft sie an jeder NG-Nacht]. Waerme je Pumpenstunde = Nennheizlast des ETA-Kreises (live, 4,0 kW)
#   x (15 - T) / (15 + 14) (Normaussentemperatur Referenzstandort -14 C), mal Kern-Faktor (modell ng_kreis_kwh_h, sobald der Kern
#   n >= 5 NG-Naechte hat; bis dahin 1,0). KEINE Doppelzaehlung: die B2-Gerade enthaelt den NG-Kreis als Wintermittel
#   (BEANTWORTET 05.10., Review M-13) -- der Hausteil ist B2 minus NG x Winteranteil f(T_Tag) = (9 - T_Tag) / 2 auf 0..1, am
#   TAGESMITTEL wie die B2 selbst (sie ist gegen das Tagesmittel gefittet; stuendlich zoege eine kalte Nacht den Anteil ab, bevor
#   die NG-Pumpe ueberhaupt anspringt). Im Frost
#   (beide Pumpen an) bleibt die Summe = B2; dazwischen folgt sie der echten NG-Pumpe. Rueckweg: NG_KREIS = False.
NG_KREIS = True
NG_PUMPE = _rolle('ng.pumpe')
NG_NENN = _rolle('ng.nennheizlast_w')
NG_TAU_H, NG_EIN_C, NG_AUS_C = 3.5, 8.0, 9.0
NG_NENN_KW, NG_T_REF, NG_T_NORM = 4.0, 15.0, -14.0
NG_F_LO, NG_F_HI = 7.0, 9.0
NG_FAKTOR_T = 5.0          # Bezugstemperatur, an der der Kern-Wert (kWh je Pumpenstunde) in einen Faktor umgerechnet wird
# NG_AUFHEIZ_V1 (13.10.2026, Betreiber 10:53: "nebengebaeude zieht saftig weg"): nach einer Pause zieht der Kreis erst den Estrich
#   warm. Nacht 12./13.: Puffer-Abfall vor dem NG-Start (00-03:30) 3,9 kWh/h, danach (04-09:30) 8,8 kWh/h -> NG ~4,9 kWh je
#   Pumpenstunde bei ~5,5 C, die Nennheizlast-Gerade sagt 1,3 (x3,7; beide Zahlen tragen den Dreiklang-Fehler). Dauerhaft kann es
#   nicht so viel sein: der Winter 25/26 lief mit NG-Kreis bei ~100 kWh/Tag (Puffer-Bilanz, B2-Herleitung), x3 gaebe ~160. Also ein
#   Zuschlag, der mit den Pumpenstunden abklingt: Faktor 1 + (NG_AUFHEIZ_MAX - 1) x (1 - h / NG_AUFHEIZ_H), h = Pumpenstunden der
#   letzten 72 h plus die geplanten bis zur Stunde. 80 m2 Estrich, ~8 K anheben ~ 30-60 kWh -- 24 h Abklingen bei x3 sind ~30 kWh
#   mehr. [Annahme; widerlegt, wenn der Kern nach dem Abklingen deutlich mehr als die Gerade misst.] Rueckweg: NG_AUFHEIZ_MAX = 1.0.
NG_AUFHEIZ_MAX, NG_AUFHEIZ_H = 3.0, 24.0
# NG_V2 (31.10.2026, Div. 326): Pumpe und Menge des NG-Kreises aus der Messung einer Urlaubswoche
#   Pumpe (Betreiber 14.10.: aus erst, wenn das NG-Soll unter 12 C faellt): das Soll folgt der ETA-Kurve durch 14 C bei +10 und
#   30 C bei -10 (des Betreibers Bild 31.10., live aus den zwei ETA-Stuetzpunkten) auf der gedaempften Aussentemperatur; gemessen
#   ueber 770 Viertel: Soll - (22 - 0,8 g) Median +0,03 K, mittlere Abweichung 0,04 K bei tau 20 h (3,5 h: 0,64 K) -> NG_TAU2_H.
#   Die Pumpe lief die ganze Woche (gedaempft bis ~12 C); der alte Plan hatte sie 10 von 48 h (Heizgrenze 8 C).
#   Menge: Mischer zu, solange das Soll unter dem Ruhe-Vorlauf liegt (NG-Vorlauf Median 16,6 C bei Soll 13-15 C) -> Leerlauf
#   0,15 kWh je Pumpenstunde (Median 6 Urlaubsnaechte, Puffer-Abfall minus K_STEH; Kern 0,16). Darueber oeffnet der
#   Mischer: + k x (Soll - Ruhe-Vorlauf), k so, dass bei -14 C die ETA-Nennheizlast herauskommt (4 kW: k 0,23 kW/K Soll).
#   [Annahme fuer den Heizteil; widerlegt, wenn der Kern in kalten NG-Naechten > 1,5 x oder < 0,5 x dieser Gerade misst.]
#   Die Kern-Klemme max(0,5, ...) entfaellt. Rueckweg: NG_V2 = False (alles wie NG_KREIS_V1).
NG_V2 = True
NG_TAU2_H = 20.0
NG_P1_ENT = _rolle('ng.kurve_a')     # Stuetzpunkt +10 C (14)
NG_P2_ENT = _rolle('ng.kurve_b')   # Stuetzpunkt -10 C (30)
NG_P1_C, NG_P2_C, NG_VMAX_C = 14.0, 30.0, 45.0
NG_SOLL_AUS_C, NG_HYST_K = 17.0, 0.5   # NG_FENSTER_V1: Festwert = ETA 'Aus bei Heizkurve unter' seit b0211n (vorher 12)
NG_LEER_KWH, NG_V_RUHE_C = 0.15, 16.6
# NG_FENSTER_V1 (02.11.2026, b0211n; Betreiber 21:16 '1. ja 2. ja 3. ja fenster was energetisch ideal ist', Fenster 08-18 Claude):
#   der NG-Kreis heizt nur im Zeitfenster der ETA (Auto-Taste Ein), ausserhalb Absenken (Vorlauf - Absenkung); die ETA schaltet die
#   Pumpe ab, wenn der (abgesenkte) Vorlauf unter 'Aus bei Heizkurve unter' faellt (17 C: nur, wenn der Mischer auch oeffnet).
#   Gelesen im selben ETA-Lauf wie HK_FENSTER (10 Anfragen mehr, eigener Fehlerweg: faellt der NG-Teil aus, bleibt das
#   Haus-Fenster); der Plan nimmt den Zwischenstand ~/waermefelder_eta.json (Schluessel 'ng'), liest selbst nicht. Ohne NG-Werte:
#   Schwelle NG_SOLL_AUS_C, ohne Fenster (Pumpe nach der Kurve wie NG_V2). Gestellt wird die ETA nur mit ~/werkzeug/eta_ng.py.
#   Rueckweg nur die Regel: sed -i 's/^NG_FENSTER = True/NG_FENSTER = False/' ~/waermefelder.py
NG_FENSTER = True
NG_F_URI = (('ng_auto', '/120/10101/0/0/12126'), ('ng_absenkung', '/120/10101/0/0/12107'), ('ng_aus_unter', '/120/10101/0/0/12168'))
NG_F_SLOT = '/120/10101/12113/0/%d'
NG_F_TAGE = (1082, 1086, 1090, 1094, 1098, 1102, 1106)   # Zeitfenster 1 Montag..Sonntag (SR3110F); 2 und 3 haelt eta_ng.py leer
# HAUS_ETA_V1 (14.10.2026): der Hauskreis zieht je Pumpenstunde H x (20 C - t) statt B2/24. Gemessen 12.10. 21:00 -> 14.10. 08:50
#   (Puffer 114,7 -> -5,9 kWh, WP 50 kWh aus der ISG, kein Holz, NG-Mischer zu): 170 kWh in 35,8 h = 4,8 kWh/h bei ~9 C aussen;
#   B2/24 gab 2,1, die Kern-Rate 1,0 (milde Septembernaechte, ohne Temperatur). Startwert H = ETA-Auslegung 12,6 kW bei -14 C
#   (des Betreibers Parametrierung, 45 W/m2 x 280 m2) = 0,371 kW/K -> bei 9 C 4,1 kWh/h. [gesetzt; die erste Heizwoche liegt wegen des
#   Aufheizens der Gebaeudemasse eher hoch -- widerlegt, wenn die Puffer-Nacht des Kerns ueber 5 Naechte > 1,3 x oder < 0,7 x Plan zeigt]
#   Rueckweg: sed -i 's/^HAUS_ETA = True/HAUS_ETA = False/' ~/waermefelder.py -- B2/24 und NG-Winteranteil wie bis 13.10.
HAUS_ETA = True
HAUS_KW_K, HAUS_T_REF = 12.6 / 34.0, 20.0
HAUS_ETA_KW_K = HAUS_KW_K   # die Auslegung als Rueckfall, wenn der Kern noch nicht misst
# HAUS_KERN_V1 (14.10.2026): Kern V20 misst haus_kw_k aus den Puffer-Naechten; ab Status OK (n >= 5) gilt sein Wert, 0,15..0,8.
#   Rueckweg: sed -i 's/^HAUS_KERN = True/HAUS_KERN = False/' ~/waermefelder.py -- immer die ETA-Auslegung
HAUS_KERN = False
# HAUS_REGLER_V1 (31.10.2026, b3110e): der Rueckfall des Hausbedarfs ist des Betreibers Regler input_number.haus_waermeverlust_kw_k
#   (Paket gebaeude.yaml) statt der festen ETA-Eingabe 12,6 kW / 34 K = 0,371. Startwert 0,371 (Betreiber 28.10. A: die Auslegung
#   bleibt, bis der Kern n >= 5 misst); der Wert ist eine Betriebsentscheidung am Regler. Zum Vergleich (GEBAEUDE.md): Bauplaene
#   2014/15 -> Huelle 0,255 kW/K, + Nahwaermeleitung ~0,5 kW = ~0,28 ab Puffer im Beharrungszustand; Winterbilanz 25/26 ~0,27
#   gleichwertig bei 3 C; Nacht 30./31.10. (Estrich kalt) Plan 31 gegen gemessen ~33 kWh mit 0,371.
#   Der Kern (HAUS_KERN, ab n >= 5) geht weiter vor. Regler unlesbar oder ausserhalb HAUS_REGLER_MIN..MAX (das Minimum 0,15 des
#   Helfers = 'nicht gesetzt') -> die ETA-Auslegung mit Grund. [gesetzt; widerlegt, wenn die Kern-Tagesbilanz n >= 5 ausserhalb
#   0,22-0,34 kW/K liegt]  Rueckweg: sed -i 's/^HAUS_REGLER = True/HAUS_REGLER = False/' ~/waermefelder.py
HAUS_REGLER = True
HAUS_REGLER_EID = _rolle('regler.haus_waermeverlust_kw_k')
HAUS_REGLER_MIN, HAUS_REGLER_MAX = 0.20, 0.50


def haus_regler_wert(state):
    """HAUS_REGLER_V1: Zustand des Reglers -> (kW/K, Quelle). Ohne gueltigen Wert die ETA-Auslegung mit Grund. Rein, wirft nie."""
    if not HAUS_REGLER:
        return HAUS_ETA_KW_K, 'ETA-Auslegung (HAUS_REGLER aus)'
    try:
        v = float(state)
    except (TypeError, ValueError):
        return HAUS_ETA_KW_K, 'ETA-Auslegung (Regler: %s)' % str(state)[:30]
    if not (HAUS_REGLER_MIN <= v <= HAUS_REGLER_MAX):
        return HAUS_ETA_KW_K, 'ETA-Auslegung (Regler %.3f ausserhalb %.2f..%.2f)' % (v, HAUS_REGLER_MIN, HAUS_REGLER_MAX)
    return v, 'Gebaeude-Regler %.3f' % v


def haus_kern_wert(attrs, rueck=None):
    """HAUS_KERN_V1: Attribute von sensor.modell -> (kW/K, Quelle). Ohne OK-Wert der Rueckfall (HAUS_REGLER_V1: rueck = (Wert,
    Quelle) aus dem Regler; ohne rueck die ETA-Auslegung). Rein, wirft nie."""
    rw, rq = rueck if rueck else (HAUS_ETA_KW_K, 'ETA-Auslegung')
    if not HAUS_KERN:
        return rw, '%s (HAUS_KERN aus)' % rq
    try:
        w = attrs.get('haus_kw_k'); s = str(attrs.get('haus_kw_k_status') or '')
        if w is not None and s.startswith('OK') and 0.15 <= float(w) <= 0.8:
            return float(w), 'Kern n %s' % attrs.get('haus_kw_k_n')
        return rw, '%s (Kern: %s)' % (rq, s[:50] or 'kein Wert')
    except Exception as e:
        return rw, '%s (Kern unlesbar: %s)' % (rq, str(e)[:40])
# FS_WP_V2 (14.10.2026): der WP-Vorschlag der Fortschreibung (zweiter Lauf mit fester COP 4,23 und 1550 W) ist gestrichen --
#   seit FS_WP_V1 (13.10.) aus und ohne Leser; die WP plant der Verteiler mit seiner Kennlinie und dem Guetegrad.
#   Rueckweg: die Sicherung ~/waermefelder.py.bak_20261014_vor_b1410d (mit ~/fortschreibung.py.bak_20261014_vor_b1410d).
PLAN = _rolle('aus.zeitreihe_plan_48h')
BESTAND_GEGEN = _rolle('puffer.inhalt_kwh')
# SOLARTERM_V1 (28.08.2026): die Kollektorebene. 5 Junkers-Flachkollektoren,
# 12 m2 brutto / ~11 m2 Apertur, aufgestaendert ~70 Grad Sued [Betreiber, 28.08.].
# Open-Meteo-Konvention: azimuth 0 = SUED, -90 Ost, +90 West.
SOLAR_TILT, SOLAR_AZIMUT = 70, 0
# TOLERANZ_V6 (30.07.2026, gemessen mit ~/prognose_zuordnung.py, 14 Tage):
# Diese Schranke faengt NUR groben Unsinn - falscher Standort, Einheiten-
# fehler, kaputte Antwort. Einen Stundenversatz kann sie nicht fangen:
# die Differenz Prognose minus Fuehler besteht fast vollstaendig aus einem
# systematischen Offset (Median |Abw| 1,70 K = Median Offset -1,70 K), und
# eine um 1 h verschobene Zuordnung liegt bei ~1,8 K statt ~1,7 K. Bei
# jeder Schwelle, die den Normalbetrieb durchlaesst, kommen 96-100 % der
# verschobenen Stunden mit durch - auch ueber Fenster von 3, 6 und 12 h.
# Mit 2,0 K brachen 39,5 % der Cron-Laeufe ab, meist 03-07 Uhr, und zwei
# Ausfaelle hintereinander toeten den Sensor (expire_after 2400).
# Der Offset hat einen Tagesgang -3,0 K (06 Uhr) bis -0,6 K (16 Uhr).
# Verdacht: Fuehler unterm Vordach, Wand strahlt nachts nach. HYPOTHESE.
# Beschluss Betreiber 30.07.: diese Groessenordnung ist fuer den Waermeplan
# ohne Belang und darf den Lauf nicht toeten. Divergenz 62.
T0_TOLERANZ_K = 15.0        # Abnahme: Prognosestunde 0 gegen die Messung
# M12_ZEIT_V1 (06.10.2026) - Review M-12, Zeitachse der Open-Meteo-Werte.
#   STRAHLUNG_VORSTUNDE: Open-Meteo-Strahlung ist das Mittel der VORSTUNDE (Doku:
#     "average of the preceding hour"), der Plan beschriftet den BEGINN der Stunde.
#     An: die Stunde [t, t+1) bekommt den Wert mit Stempel t+1. temperature_2m ist ein
#     Momentanwert ("Instant") und bleibt auf ihrem Stempel.
#   SOMMERZEIT_TAGE: Planstunde und Open-Meteo-Wert treffen sich ueber den ABSOLUTEN
#     Zeitpunkt, nicht ueber die Uhrzeit. Open-Meteo stempelt eine Antwort mit EINEM
#     Offset (dem beim Abruf, utc_offset_seconds), PLAN48 jede Stunde mit ihrem echten.
#     Ueber die Uhrzeit verrutschte an den Umstellungstagen alles hinter der Umstellung
#     um 1 h, und im Herbst fielen die beiden 02:00-Stunden zusammen.
#   Rueckweg: beide False = Zuordnung wie vor M12 (--selftest vergleicht das mit der
#   eingefrorenen alten Fassung).
STRAHLUNG_VORSTUNDE = True
SOMMERZEIT_TAGE = True


# ---- Rechenlogik (ohne Netz, damit pruefbar) -------------------------------------
def tagesbedarf(t_mittel):
    """B2-Heizgerade. Oberhalb der Heizgrenze ist der Bedarf null, nicht negativ."""
    if t_mittel >= HEIZGRENZE:
        return 0.0
    return max(0.0, B2_A - B2_B * t_mittel)


def dt_gekappt(t):
    """Heizwirksame Temperaturdifferenz. Stunden ueber der Heizgrenze zaehlen null -
    ein Haus gewinnt keine Waerme zurueck, wenn es draussen warm ist."""
    return max(0.0, HEIZGRENZE - t)


def summe_dt_tag(temperaturen_des_tages):
    """Normierungsgroesse: Summe der gekappten dT ueber ALLE 24 Stunden des Tages.
    ACHTUNG: NICHT 24 * (HEIZGRENZE - Tagesmittel) verwenden. Das arithmetische Tagesmittel
    rechnet warme Stunden mit NEGATIVEM dT herein, die gekappte Stundenreihe aber nicht -
    an einem Uebergangstag (tags ueber, nachts unter der Heizgrenze) faellt die Summe
    dadurch zu klein aus und der Bedarf wird ueberschaetzt."""
    return sum(dt_gekappt(t) for t in temperaturen_des_tages)


def bedarf_stunde(t_h, t_tagesmittel, sum_dt):
    """Stundenbedarf aus dem Tagesbedarf, verteilt ueber die heizwirksame Differenz.
    Der Transmissionsverlust eines Hauses ist proportional zu dT - deshalb wird NICHT
    gleichmaessig verteilt. Die Normierung kommt aus den vollen 24 Stunden des Tages,
    auch wenn der 48-h-Horizont den Tag anschneidet."""
    if sum_dt <= 0 or t_tagesmittel >= HEIZGRENZE:
        return 0.0
    return tagesbedarf(t_tagesmittel) * dt_gekappt(t_h) / sum_dt


def bestand_kwh(temperaturen):
    """Puffer-Waermeinhalt aus dem ETA-Dreiklang. Je Zone ab PUFFER_BASIS."""
    return sum(max(t - PUFFER_BASIS, 0.0) * KWH_JE_K for t in temperaturen)


def naiv(iso):
    """PLAN48 liefert '2026-07-29T11:00:00+02:00', Open-Meteo '2026-07-29T11:00'.
    Beide auf lokale naive Stunde bringen - sonst trifft kein Schluessel den anderen."""
    d = dt.datetime.fromisoformat(iso)
    if d.tzinfo is not None:
        d = d.replace(tzinfo=None)
    return d.replace(minute=0, second=0, microsecond=0)


def auf_achse(achse, quelle, name, schluessel=None):
    """Werte der Quelle auf die Stundenachse legen. KEIN stiller Fallback: fehlt eine
    Stunde, bricht es ab und sagt welche - eine Luecke im Plan waere sonst eine Null.
    M12_ZEIT_V1: schluessel = plan_schluessel(...) ordnet ueber den Zeitpunkt zu;
    ohne ihn wie bisher ueber die Uhrzeit (naiv)."""
    aus, fehlt = [], []
    if schluessel is None:
        schluessel = [naiv(iso) for iso in achse]
    for k in schluessel:
        if k in quelle:
            aus.append(quelle[k])
        else:
            fehlt.append(k.strftime('%d.%m %H:%M'))
    if fehlt:
        raise SystemExit('ABBRUCH: %s deckt %d der %d Planstunden nicht ab.\n'
                         '  Erste fehlende: %s' % (name, len(fehlt), len(achse), fehlt[:5]))
    return aus


# ---- M12_ZEIT_V1 (06.10.2026): Zeitachse der Open-Meteo-Werte ----------------------
# Netzfrei und vor dem Selbsttest, damit --selftest genau diese Stellen rechnet. Belege:
#  - Open-Meteo-Doku (open-meteo.com/en/docs): shortwave_radiation, direct_radiation,
#    diffuse_radiation, global_tilted_irradiance ... "average of the preceding hour";
#    temperature_2m "Instant"; *_instant = Strahlung zum Stempel.
#  - Open-Meteo-Maintainer (GitHub open-meteo, Issues 488, 1545, 1764, Diskussion 1798):
#    EIN Offset fuer die ganze Antwort, aufgeloest zum Zeitpunkt des Abrufs, keine
#    Sommerzeit-Umstellung darin; jeder Tag der Antwort hat 24 Stunden - auch im Archiv.
OM_VORSTUNDE = ('shortwave_radiation', 'direct_radiation', 'diffuse_radiation',
                'direct_normal_irradiance', 'global_tilted_irradiance',
                'terrestrial_radiation')
STUNDE = dt.timedelta(hours=1)


def om_versatz(antwort):
    """Der EINE Offset, mit dem Open-Meteo diese Antwort gestempelt hat. Fehlt er: None,
    dann bleibt die Zuordnung ueber die Uhrzeit wie vor M12 (om_felder sagt es an)."""
    s = antwort.get('utc_offset_seconds')
    if isinstance(s, bool) or not isinstance(s, (int, float)):
        return None
    return dt.timedelta(seconds=s)


def om_schluessel(zeiten, versatz, tz):
    """Open-Meteo-Stempel -> Schluessel im festen Rahmen der Antwort (naive Zeit = UTC +
    versatz). Im belegten Format ist das die Identitaet. Kaeme die Antwort doch in echter
    Ortszeit (Herbst 02:00 doppelt, Fruehjahr 02:00 fehlt), liest zoneinfo sie, die
    Wiederholung als zweite Stunde (fold=1). Ergibt keine Lesart eine lueckenlose
    Stundenfolge, bleibt es bei der Uhrzeit wie vor M12 - mit Hinweis, ohne Abbruch.
    -> (schluessel, versatz); versatz None = kein Rahmen, BEIDE Seiten ueber die Uhrzeit."""
    roh = [naiv(t) for t in zeiten]
    if versatz is None or all(b - a == STUNDE for a, b in zip(roh, roh[1:])):
        return roh, versatz
    try:
        from zoneinfo import ZoneInfo
        zone, aus, gesehen = ZoneInfo(tz), [], set()
        for n in roh:
            u = n.replace(tzinfo=zone, fold=1 if n in gesehen else 0)
            gesehen.add(n)
            aus.append(u.astimezone(dt.timezone.utc).replace(tzinfo=None) + versatz)
    except Exception as ex:
        print('Hinweis M12: Ortszeit %s nicht lesbar (%s) - Zuordnung ueber die Uhrzeit.'
              % (tz, ex))
        return roh, None
    if all(b - a == STUNDE for a, b in zip(aus, aus[1:])):
        return aus, versatz
    print('Hinweis M12: Open-Meteo-Zeitachse ist weder ein fester Offset noch Ortszeit %s'
          ' - Zuordnung ueber die Uhrzeit wie vor M12.' % tz)
    return roh, None


def vorstunde_auf_beginn(reihe):
    """Strahlung: der Open-Meteo-Wert mit Stempel t ist das Mittel ueber [t-1h, t). Der
    Plan beschriftet den BEGINN der Stunde (fortschreibung.py Z276-277), also bekommt die
    Stunde [t, t+1) den Wert mit Stempel t+1. Die Schluessel liegen im festen Rahmen der
    Antwort, t+1 ist dort immer genau die naechste Stunde.
    HORIZONTENDE: die letzte Stunde der Antwort hat keinen Nachfolger und bleibt LEER -
    kein gehaltener Wert, keine erfundene Null; auf_achse meldet sie wie jede Luecke.
    Der Live-Pfad erreicht sie nicht: der Plan braucht hoechstens den Stempel Tag 2
    23:00, die Antwort (forecast_days=4, seit WETTER_SPEICHER_V1 7) reicht bis Tag 3 (6) 23:00."""
    return {k - STUNDE: v for k, v in reihe.items()}


def om_felder(antwort, tz, felder):
    """Die EINE Stelle, an der Open-Meteo-Stundenwerte ihre Schluessel bekommen (Live-
    Pfad und --winter). Temperatur bleibt auf ihrem Stempel, Strahlung (OM_VORSTUNDE)
    wandert auf den Stundenbeginn. -> ({feld: {schluessel: wert}}, versatz)"""
    h = antwort.get('hourly', {})
    versatz = om_versatz(antwort) if SOMMERZEIT_TAGE else None
    if SOMMERZEIT_TAGE and versatz is None:
        print('Hinweis M12: utc_offset_seconds fehlt - Zuordnung ueber die Uhrzeit wie vor M12.')
    k, versatz = om_schluessel(h.get('time', []), versatz, tz)
    aus = {}
    for f in felder:
        r = {a: v for a, v in zip(k, h.get(f, [])) if v is not None}
        aus[f] = vorstunde_auf_beginn(r) if (STRAHLUNG_VORSTUNDE and f in OM_VORSTUNDE) else r
    return aus, versatz



# ---------------- WEITBLICK_V1 (19.12.2026, Thread D, Betreiber 19.12. 15:28/15:30: ein gemeinsamer Horizont ueber mehrere Tage, mit Temperatur und Schnee) ----------------
# Der Waermeplan holt seit WETTER_SPEICHER_V1 7 Tage Open-Meteo, rechnete aber nur 48 h. Jetzt legt er zwei Dinge fuer den gemeinsamen Weitblick
# des Verteilers (vt_10_weitblick) in den Sensor, beide aus DERSELBEN Antwort (ein Abruf, kein neuer Rufer):
#  - weit_tage {'JJJJ-MM-TT': {'t': Tagesmittel, 'bedarf_kwh': Waermebedarf}} fuer heute bis +6: der Bedarf ist die B2-Heizgerade des
#    Tagesmittels (tagesbedarf, dieselbe Rechnung wie die 48 h) mal dem Verhaeltnis 'Bedarf 48 h des Plans / B2-Bedarf derselben 48 h'
#    (so traegt jeder Folgetag Pumpenfenster, Haus-Kern und NG-Kreis im selben Mass wie der Plan; Verhaeltnis 1 ohne B2-Bedarf).
#  - weit_schnee: je Tag 24 Zeichen fuer Module unter Schnee ('0' bedeckt = Faktor rest 0,1, '1' frei), zwei Fassungen: 'h' (Start 00:00 wie die
#    Schneehoehe sagt: >= 1 cm am Boden = bedeckt) und 'h_frei' (frei ab der laufenden Stunde, nur kuenftiger Neuschnee); der Verteiler waehlt nach
#    der Messung von heute. Stunden in echter Ortszeit (Umstellungstage), Neuschnee auf den Beginn der Stunde (Vorstunden-Summe). Neu bedeckt
#    ab 0,3 cm Neuschnee je Stunde bei hoechstens +1 C; frei nach 6 Schmelzpunkten (1 je K ueber 0 und Stunde, 1 je 100 W/m2 auf der
#    Modulebene und Stunde) oder wenn der Boden schneefrei ist (fruehestens 6 h nach dem letzten Neuschnee). Nur Tage mit einem Faktor < 1 stehen drin, ohne Schnee ist es {}.
#  Gesetzt, nicht gemessen: die Schmelz- und Schneegrenzen. Widerlegt, wenn an einem Tag mit h < 1 die PV mehr als die Haelfte der
#  Rohprognose liefert (Kanal: pv_faktor.heute_status gegen schnee.status im Verteiler), oder umgekehrt bei h = 1 unter einem Fuenftel.
#  Wirft nie: ein Fehler -> weit_status FEHLER, alle anderen Felder wie V vorher. Rueckweg: WEITBLICK = False (kein Feld, die Abfrage bleibt).
WEITBLICK = True
WEIT_TAGE = 7                  # heute + 6 (so weit die Antwort reicht, WETTER_TAGE)
SCHNEE_BODEN_M = 0.01          # ab so viel Schnee am Boden gelten die Module zu Beginn als bedeckt (Fassung 'h')
SCHNEE_NEU_CM = 0.3            # Neuschnee je Stunde, der die Module bedeckt ...
SCHNEE_T_MAX_C = 1.0           # ... bei hoechstens dieser Temperatur
SCHMELZ_K = 1.0                # Schmelzpunkte je K ueber 0 und Stunde
SCHMELZ_G = 0.01               # Schmelzpunkte je W/m2 Modulebene und Stunde (100 W/m2 x 1 h = 1)
SCHMELZ_SCHWELLE = 6.0         # so viele Schmelzpunkte, dann sind die Module frei
SCHNEE_REST = 0.1              # PV-Faktor bedeckter Module (Raender, duenne Stellen)
SCHNEE_BODEN_NACH_H = 6        # der schneefreie Boden gibt die Module erst so viele Stunden nach dem letzten Neuschnee frei (die Schneehoehe des Modells hinkt)


def schnee_decke(stunden, T, G, SF, SD, start=None):
    """WEITBLICK_V1: PV-Faktor je Stunde fuer Module unter Schnee. stunden: Schluessel in Zeitfolge; T (C), G (W/m2 Modulebene),
    SF (Neuschnee cm), SD (Schneehoehe m) je Schluessel (fehlt ein Wert: 0 bzw. kein Schnee). start: True/False oder None = aus SD
    der ersten Stunde. -> {schluessel: faktor}. Rein."""
    aus = {}
    if not stunden:
        return aus
    bedeckt = (float(SD.get(stunden[0]) or 0.0) >= SCHNEE_BODEN_M) if start is None else bool(start)
    punkte = 0.0; seit_neu = 99
    for k in stunden:
        t = float(T.get(k) if T.get(k) is not None else 0.0)
        seit_neu += 1
        if float(SF.get(k) or 0.0) >= SCHNEE_NEU_CM and t <= SCHNEE_T_MAX_C:
            bedeckt = True; punkte = 0.0; seit_neu = 0
        elif bedeckt:
            punkte += max(0.0, t) * SCHMELZ_K + max(0.0, float(G.get(k) or 0.0)) * SCHMELZ_G
            if punkte >= SCHMELZ_SCHWELLE or (seit_neu >= SCHNEE_BODEN_NACH_H and SD.get(k) is not None and float(SD[k]) < SCHNEE_BODEN_M / 2.0):
                bedeckt = False; punkte = 0.0
        aus[k] = SCHNEE_REST if bedeckt else 1.0
    return aus


def weit_felder(omj, tz, tag_q, bedarf, bedarf_b2, jetzt, je_tag=None):
    """WEITBLICK_V1 -> {'weit_tage', 'weit_schnee', 'weit_status'} aus der Open-Meteo-Antwort (dieselbe wie die 48 h). jetzt: zeitbewusst
    (die Ortszeit der Tage kommt aus tz, nicht aus der Uhr des Rechners). weit_schnee knapp: je Tag 24 Zeichen, '0' bedeckt (Faktor rest), '1' frei.
    Die Stunden der Antwort (fester Versatz) werden ueber UTC in die echte Ortsstunde von tz gelegt (Umstellungstage). Wirft nie.
    je_tag (WF_ANGABE_V1): Tagesmittel -> Bedarf des Tages an einem Standort ohne B2-Gerade (sonst tagesbedarf x Verhaeltnis der 48 h)."""
    try:
        if not WEITBLICK:
            return {}
        from zoneinfo import ZoneInfo
        zone = ZoneInfo(tz)
        jl = jetzt.astimezone(zone); heute = jl.date()
        b2 = sum(bedarf_b2 or [])
        vh = (sum(bedarf) / b2) if b2 > 1.0 else 1.0
        tage = {}
        for k in range(WEIT_TAGE):
            d = (heute + dt.timedelta(days=k)).isoformat()
            if tag_q.get(d) is None:
                continue
            tm = float(tag_q[d])
            tage[d] = {'t': round(tm, 1), 'bedarf_kwh': round(tagesbedarf(tm) * vh if je_tag is None else je_tag(tm), 1)}
        f, versatz = om_felder(omj, tz, ('temperature_2m', 'global_tilted_irradiance', 'snow_depth'))
        f['snowfall'] = vorstunde_auf_beginn(om_felder(omj, tz, ('snowfall',))[0]['snowfall'])   # Neuschnee ist die Summe der Vorstunde (wie die Strahlung)

        def ort(k):   # Schluessel im Rahmen der Antwort -> echte Ortszeit in tz
            if versatz is None:
                return k.replace(tzinfo=zone)
            return (k - versatz).replace(tzinfo=dt.timezone.utc).astimezone(zone)
        st = sorted(k for k in f['temperature_2m'] if heute <= ort(k).date() < heute + dt.timedelta(days=WEIT_TAGE))
        sch = {}
        if st and (any(f['snowfall'].get(k) for k in st) or any(f['snow_depth'].get(k) for k in st)):
            ab = jl.replace(minute=0, second=0, microsecond=0)
            for nm, s0, ks in (('h', None, st), ('h_frei', False, [k for k in st if ort(k) >= ab])):   # h_frei: frei JETZT (gemessen), nur kuenftiger Neuschnee
                fk = schnee_decke(ks, f['temperature_2m'], f['global_tilted_irradiance'], f['snowfall'], f['snow_depth'], s0)
                je = {}
                for k in ks:
                    o = ort(k)
                    je.setdefault(o.date().isoformat(), ['1'] * 24)[o.hour] = '0' if fk[k] < 1.0 else '1'
                sch[nm] = {d_: ''.join(v_) for d_, v_ in je.items() if '0' in v_}
            sch['start'] = 'bedeckt' if float(f['snow_depth'].get(st[0]) or 0.0) >= SCHNEE_BODEN_M else 'frei'
            sch['rest'] = SCHNEE_REST
            if not sch['h'] and not sch['h_frei']:
                sch = {}
        return {'weit_tage': tage, 'weit_schnee': sch,
                'weit_status': 'OK: %d Tage (Bedarf x %.2f)%s' % (len(tage), vh, (' . Schnee %d Tage' % len(sch.get('h') or {})) if sch else ' . kein Schnee')}
    except Exception as ex:
        return {'weit_status': ('FEHLER: %s: %s' % (type(ex).__name__, ex))[:120]}


# ---------------- WETTER_UEBERALL_V1 (26.12.2026, Betreiber 26.12. 10:57: 'wetter ist das automatisch bei jedem standort sauber mit drin?') ----------------
#  - Der Waermeplan laeuft an JEDEM Standort, ohne Puffer und ohne Heizung als reines Wetter (Bedarf 0): Schnee auf den Modulen (weit_schnee, Leser vt_01),
#    Aussentemperatur fuer Autofahrten (GA_WETTER_V1), Wetterzeile der Startseite. Bis dahin nur, wo eine elektrische Heizung oder ein eigenes Auto stand.
#  - wetter: {'jetzt_c', 'stand', 'tage': [{'tag', 'zustand', 'tmax', 'tmin', 'regen_mm', 'regen_prob'}, ...]} ab heute, aus DERSELBEN Antwort. 'zustand' sind die
#    Wetterwoerter von Home Assistant. Vorher kannte die Kopfzeile nur eine Vorlage des Referenzstandorts.
#  Rueckweg: WETTER_UEBERALL = False (nur die Haeuser von vorher), WETTER_TAFEL = False (kein Feld, die alte Abfrage).
WETTER_UEBERALL = True
WETTER_TAFEL = True
WETTER_TAG_FELDER = ',temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,weather_code'
WETTER_WORT = {0: 'sunny', 1: 'sunny', 2: 'partlycloudy', 3: 'cloudy', 45: 'fog', 48: 'fog', 65: 'pouring', 82: 'pouring', 66: 'snowy-rainy', 67: 'snowy-rainy',
               95: 'lightning', 96: 'lightning-rainy', 99: 'lightning-rainy', **{k: 'rainy' for k in (51, 53, 55, 56, 57, 61, 63, 80, 81)}, **{k: 'snowy' for k in (71, 73, 75, 77, 85, 86)}}
WETTER_NASS_MM = 0.5           # der Code eines Tages nennt sein schlimmstes Wetter: Regen unter so viel mm am ganzen Tag ist 'cloudy'


def wetter_tafel(omj, tz, jetzt, t_jetzt, stand):
    """WETTER_UEBERALL_V1 -> {'wetter': {...}} fuer die Anzeige, {} ohne brauchbaren Tag. Jeder Wert darf None sein (nicht geliefert). jetzt: zeitbewusst. Wirft nie."""
    try:
        if not WETTER_TAFEL:
            return {}
        from zoneinfo import ZoneInfo
        d = omj.get('daily') or {}; heute = jetzt.astimezone(ZoneInfo(tz)).date().isoformat()

        def z(feld, i, st):
            v = d.get(feld) or []
            v = v[i] if i < len(v) else None
            return (round(float(v), st) if st else round(v)) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None
        tage = []
        for i, tag in enumerate(d.get('time') or []):
            if str(tag) < heute:
                continue
            code, mm = z('weather_code', i, 0), z('precipitation_sum', i, 1)
            wort = WETTER_WORT.get(code)
            if wort in ('rainy', 'pouring') and mm is not None and mm < WETTER_NASS_MM:
                wort = 'cloudy'
            x = {'tag': str(tag), 'zustand': wort, 'tmax': z('temperature_2m_max', i, 1), 'tmin': z('temperature_2m_min', i, 1), 'regen_mm': mm, 'regen_prob': z('precipitation_probability_max', i, 0)}
            if x['tmax'] is not None or x['zustand'] is not None:
                tage.append(x)
        return {'wetter': {'jetzt_c': round(float(t_jetzt), 1) if t_jetzt is not None else None, 'stand': stand, 'tage': tage[:WEIT_TAGE]}} if tage else {}
    except Exception as ex:
        print('WETTER_UEBERALL_V1: keine Wetterzeile (%s: %s)' % (type(ex).__name__, str(ex)[:100]))
        return {}


def plan_schluessel(achse, versatz, tz):
    """Planstunde -> Schluessel im Rahmen der Open-Meteo-Antwort, ueber den ABSOLUTEN
    Zeitpunkt. PLAN48 traegt den Offset je Stunde ('2026-10-25T02:00:00+01:00'), damit
    sind die doppelte Herbst- und die fehlende Fruehjahrsstunde eindeutig. Eine Stunde
    ohne Offset gilt als Ortszeit tz (Wiederholung = zweite, fold=1).
    versatz None, oder Ortszeit nicht lesbar: wie vor M12 ueber die Uhrzeit (naiv)."""
    if versatz is None:
        return [naiv(x) for x in achse]
    aus, gesehen = [], set()
    try:
        for iso in achse:
            d = dt.datetime.fromisoformat(iso)
            if d.tzinfo is None:
                from zoneinfo import ZoneInfo
                n = d
                d = d.replace(tzinfo=ZoneInfo(tz), fold=1 if n in gesehen else 0)
                gesehen.add(n)
            u = d.astimezone(dt.timezone.utc).replace(tzinfo=None) + versatz
            aus.append(u.replace(minute=0, second=0, microsecond=0))
    except Exception as ex:
        print('Hinweis M12: Planachse nicht ueber den Zeitpunkt lesbar (%s) - Zuordnung'
              ' ueber die Uhrzeit wie vor M12.' % ex)
        return [naiv(x) for x in achse]
    return aus


def bedarf_vektor(plan_k, t_aussen, T_Q, TAG_Q):
    """Schritt 5 des Live-Laufs, Rechenweg unveraendert - nur hierher verlegt, damit
    --selftest ihn an den Umstellungstagen rechnet. Tagesmittel UND Normierung kommen
    aus den vollen Tagen der Open-Meteo-Antwort, nicht aus den angeschnittenen
    Planstunden. M12_ZEIT_V1: plan_k liegt im Rahmen der Antwort; dort hat jeder volle
    Tag 24 Stunden, auch am 25.10. und am 28.03. Die Ortstage mit 25/23 Stunden gibt es
    nur auf der Planachse, und deren Stunden landen einzeln auf ihrem Zeitpunkt. Die
    24-Pruefung faengt deshalb nur noch eine wirklich unvollstaendige Antwort."""
    TAGSTUNDEN, SUM_DT = {}, {}
    for k, v in T_Q.items():
        d = k.strftime('%Y-%m-%d')
        TAGSTUNDEN[d] = TAGSTUNDEN.get(d, 0) + 1
        SUM_DT[d] = SUM_DT.get(d, 0.0) + dt_gekappt(v)
    bedarf, tage = [], {}
    for k, t in zip(plan_k, t_aussen):
        d = k.strftime('%Y-%m-%d')
        tm = TAG_Q.get(d)
        if tm is None:
            raise SystemExit('ABBRUCH: kein Tagesmittel fuer %s.' % d)
        if TAGSTUNDEN.get(d, 0) != 24:
            raise SystemExit('ABBRUCH: fuer %s liefert Open-Meteo %d statt 24 Stunden - die\n'
                             '  Normierung des Tagesgangs waere dann falsch.'
                             % (d, TAGSTUNDEN.get(d, 0)))
        tage[d] = tm
        bedarf.append(round(bedarf_stunde(t, tm, SUM_DT[d]), 3))
    return bedarf, tage


# ---- HK_MODELL_V1: Hausbedarf aus dem Pumpenmodell (rein, ohne Netz) ----------------
def hk_daempfe(reihe, bis, tau_h=None):
    """Gedaempfte Temperatur zur Zeit bis aus einer Stufenreihe [(datetime, Grad)], aufsteigend; der Wert gilt bis zum naechsten
    Stempel. Exakte Exponential-Daempfung je Stufe. -> None ohne Werte."""
    import math
    tau_h = tau_h or HK_TAU_H
    r = [(t, v) for t, v in reihe if t <= bis]
    if not r:
        return None
    g = r[0][1]
    for (t, v), nxt in zip(r, [x[0] for x in r[1:]] + [bis]):
        h = max(0.0, (nxt - t).total_seconds() / 3600.0)
        g = v + (g - v) * math.exp(-h / tau_h)
    return g


def hk_pumpe_plan(g0, an0, t_stunden, tau_h=None):
    """Pumpe je Planstunde: Stunde 0 = der Zustand jetzt (an0), danach je Stunde daempfen und mit Hysterese schalten.
    -> (pumpe[0/1], gedaempft[])."""
    import math
    tau_h = tau_h or HK_TAU_H
    k = math.exp(-1.0 / tau_h)
    g, an = g0, 1 if an0 else 0
    pumpe, gl = [an], [round(g, 2)]
    for t in t_stunden[:-1]:
        g = t + (g - t) * k
        if g < HK_EIN_C:
            an = 1
        elif g > HK_AUS_C:
            an = 0
        pumpe.append(an); gl.append(round(g, 2))
    return pumpe, gl


def haus_stunde(t):
    """HAUS_ETA_V1: Waerme des Hauskreises je Pumpenstunde [kWh] -- H x (20 - t); ohne Schalter die B2-Gerade / 24."""
    return HAUS_KW_K * max(0.0, HAUS_T_REF - t) if HAUS_ETA else max(0.0, B2_A - B2_B * t) / 24.0


def hk_bedarf(t_korr, pumpe):
    """kWh je Stunde: der Hauskreis je Stunde bei der korrigierten Temperatur, nur bei laufender Pumpe (HAUS_ETA_V1)."""
    return [round(p * haus_stunde(t), 3) for t, p in zip(t_korr, pumpe)]


def eta_zahl(sv):
    """HK_FENSTER_V1: strValue der ETA ('12,0', '20', '-3,5') -> float; ValueError sonst."""
    return float(str(sv).strip().split()[0].replace(',', '.'))


def eta_slot(sv):
    """HK_FENSTER_V1: Zeitfenster '05:00 - 22:00' -> (300, 1320) Minuten; '00:00 - 00:00' (leer) -> None; ValueError sonst."""
    a, b = [x.strip() for x in str(sv).split('-')]
    m = [int(x.split(':')[0]) * 60 + int(x.split(':')[1]) for x in (a, b)]
    if not (0 <= m[0] <= 1440 and 0 <= m[1] <= 1440):
        raise ValueError('Zeitfenster %r ausserhalb 00:00..24:00' % sv)
    return None if m[1] <= m[0] else (m[0], m[1])


def hk_fenster_absenk(achse_iso, slots):
    """HK_FENSTER_V1: -> je Planstunde True, wenn ihre Mitte ausserhalb aller Zeitfenster ihres Wochentags liegt (Ortszeit der Achse).
    slots: 7 Listen (Montag..Sonntag) mit (von, bis) in Minuten oder None."""
    out = []
    for a in achse_iso:
        d = dt.datetime.fromisoformat(a)
        m = d.hour * 60 + d.minute + 30
        out.append(not any(s is not None and s[0] <= m < s[1] for s in slots[d.weekday()]))
    return out


def hk_fenster_anteil(g, pumpe, absenk, par, schieber_pct):
    """HK_FENSTER_V1: Anteil des Normalbedarfs je Stunde (0..1). Normal = die Pumpe nach der Aussentemperatur (pumpe); abgesenkt:
    Vorlauf = Kurve(g) + Schieber - Absenkung, aus unter 'Aus bei Heizkurve unter' (bei 'Abschalten') oder ueber der Heizgrenze fuer
    Absenken, sonst (Vorlauf abgesenkt - Raum) / (Vorlauf - Raum)."""
    sk = schieber_pct * HK_VL_K_JE_PCT; f = []
    for gg, p, ab in zip(g, pumpe, absenk):
        if not p or not ab:
            f.append(1.0 if p else 0.0); continue
        vl = min(par['vmax'], par['p10'] + (par['p_10'] - par['p10']) * (10.0 - gg) / 20.0 + sk)
        vla = vl - par['absenkung']
        if gg > par['hg_absenken'] or (str(par.get('niedrig')) == 'Abschalten' and vla < par['aus_unter']):
            f.append(0.0)
        else:
            f.append(round(max(0.01, min(1.0, (vla - HK_RAUM_C) / max(0.1, vl - HK_RAUM_C))), 3))   # laeuft die Pumpe, zaehlt sie als an (Leitung)
    return f


def haus_speicher(base, pumpe, anteil, d0, c=None, k=None, emax=None, leit=None):
    """HAUS_NACHLADEN_V1: das Haus als Speicher. base = Bedarf je Pumpenstunde [kWh], pumpe = Normalbetrieb 0/1, anteil = was die
    ETA davon liefert (0..1), d0 = Fehlbetrag jetzt [K]. Je Stunde: fehlt etwas (Pumpe normal an, Anteil < 1), waechst d um
    (base x (1 - Anteil) - Leitung, wenn die Pumpe steht) / c; laeuft die Pumpe (Anteil > 0), kommt min(emax, k x d) dazu und d sinkt.
    -> (Mehr je Stunde [kWh], d je Stunde [K]). Rein."""
    c = c or HAUS_NACH_C; k = HAUS_NACH_K if k is None else k; emax = HAUS_NACH_MAX_KW if emax is None else emax
    leit = HK_LEITUNG_KW if leit is None else leit
    d = max(0.0, d0); mehr, dl = [], []
    for b, p, a in zip(base, pumpe, anteil):
        if p and a < 1.0:
            d += max(0.0, b * (1.0 - a) - (leit if a <= 0.0 else 0.0)) / c
        e = 0.0
        if a > 0.0 and d > 0.0:
            e = min(emax, k * d, d * c)
            d -= e / c
        mehr.append(round(e, 3)); dl.append(round(d, 3))
    return mehr, dl


def haus_fehl_k(mittel_state, mittel_alter_min, normal_state):
    """HAUS_NACHLADEN_V1: gemessener Fehlbetrag [K] -> (d0, Grund). Rein, wirft nie."""
    try:
        n = float(normal_state)
    except (TypeError, ValueError):
        return 0.0, 'normal unlesbar (%s)' % str(normal_state)[:20]
    if not (HAUS_NORMAL_MIN <= n <= HAUS_NORMAL_MAX):
        return 0.0, 'normal nicht gesetzt (%.1f)' % n
    try:
        m = float(mittel_state)
    except (TypeError, ValueError):
        return 0.0, 'Raumtemperatur fehlt'
    if not (5.0 <= m <= 35.0):
        return 0.0, 'Raumtemperatur %.1f C unplausibel' % m
    if mittel_alter_min is not None and mittel_alter_min > HAUS_MITTEL_ALT_MIN:
        return 0.0, 'Raumtemperatur %.0f min alt' % mittel_alter_min
    d = max(0.0, n - m - HAUS_NACH_TOTBAND_K)
    return round(d, 2), 'Haus %.1f C, normal %.1f C' % (m, n)


def hk_fenster_text(achse_iso, anteil, pumpe):
    """HK_FENSTER_V1: die Stunden, in denen die ETA die Pumpe abschaltet, als Spannen 'TT. HH-HH' (hoechstens drei)."""
    sp = []; a0 = None
    for i, (a, f, p) in enumerate(zip(achse_iso, anteil, pumpe)):
        aus = bool(p) and f <= 0.0
        if aus and a0 is None:
            a0 = i
        if (not aus or i == len(anteil) - 1) and a0 is not None:
            e = i if not aus else i + 1
            d0 = dt.datetime.fromisoformat(achse_iso[a0]); d1 = d0 + dt.timedelta(hours=e - a0)
            sp.append('%s-%s' % (d0.strftime('%d. %H'), d1.strftime('%H'))); a0 = None
    return ', '.join(sp[:3]) if sp else 'keine'


def pumpe_plan(g0, an0, t_stunden, tau_h, ein_c, aus_c):
    """NG_KREIS_V1: wie hk_pumpe_plan, mit eigener Zeitkonstante und Schwellen. -> (pumpe[0/1], gedaempft[])."""
    import math
    k = math.exp(-1.0 / tau_h)
    g, an = g0, 1 if an0 else 0
    pumpe, gl = [an], [round(g, 2)]
    for t in t_stunden[:-1]:
        g = t + (g - t) * k
        if g < ein_c:
            an = 1
        elif g > aus_c:
            an = 0
        pumpe.append(an); gl.append(round(g, 2))
    return pumpe, gl


def ng_kw(t, nenn_kw=None):
    """NG_KREIS_V1: Waerme je Pumpenstunde [kWh] bei Aussentemperatur t (Nennheizlast-Gerade, 0 ab NG_T_REF)."""
    n = NG_NENN_KW if nenn_kw is None else nenn_kw
    return max(0.0, n * (NG_T_REF - t) / (NG_T_REF - NG_T_NORM))


def ng_winteranteil(t):
    """Laufanteil des NG-Kreises, mit dem er in der B2-Gerade steckt: 1 unter NG_F_LO, 0 ueber NG_F_HI, linear dazwischen."""
    return max(0.0, min(1.0, (NG_F_HI - t) / (NG_F_HI - NG_F_LO)))


def ng_aufheiz(h_vorher, p_ng):
    """NG_AUFHEIZ_V1: Faktor je Planstunde -- 1 + (MAX - 1) x (1 - h/H), h = Pumpenstunden der letzten 72 h + geplante davor."""
    out, h = [], float(h_vorher)
    for pn in p_ng:
        out.append(round(1.0 + (NG_AUFHEIZ_MAX - 1.0) * max(0.0, 1.0 - h / NG_AUFHEIZ_H), 3))
        h += pn
    return out


def ng_soll(t, p1=NG_P1_C, p2=NG_P2_C):
    """NG_V2: Vorlauf-Soll der ETA-Kurve bei gedaempfter Aussentemperatur t (Gerade durch +10/p1 und -10/p2, Deckel VMAX)."""
    return min(NG_VMAX_C, p1 + (p2 - p1) * (10.0 - t) / 20.0)


def ng_aus_grenze(p1=NG_P1_C, p2=NG_P2_C, aus=None):
    """NG_V2: gedaempfte Aussentemperatur, ueber der das Soll unter aus (Vorgabe NG_SOLL_AUS_C) faellt (Pumpe aus)."""
    aus = NG_SOLL_AUS_C if aus is None else aus
    return 10.0 - 20.0 * (aus - p1) / (p2 - p1)


def ng_stunde_v2(g, p1=NG_P1_C, p2=NG_P2_C, nenn_kw=None, heiz_f=1.0):
    """NG_V2: Waerme je Pumpenstunde [kWh] -- Leerlauf, dazu der Heizteil, sobald das Soll den Ruhe-Vorlauf uebersteigt."""
    n = NG_NENN_KW if nenn_kw is None else nenn_kw
    k = max(0.0, n - NG_LEER_KWH) / max(1.0, ng_soll(NG_T_NORM, p1, p2) - NG_V_RUHE_C)
    return NG_LEER_KWH + heiz_f * k * max(0.0, ng_soll(g, p1, p2) - NG_V_RUHE_C)


def ng_punkte(lies):
    """NG_V2: die zwei Stuetzpunkte live (lies(entity) -> str); unlesbar oder unplausibel -> Festwerte mit Grund."""
    try:
        p1, p2 = float(lies(NG_P1_ENT)), float(lies(NG_P2_ENT))
        if not (5.0 <= p1 < p2 <= 60.0):
            raise ValueError('Stuetzpunkte %.1f/%.1f unplausibel' % (p1, p2))
        return p1, p2, 'Kurve ETA %.0f/%.0f' % (p1, p2)
    except Exception as e:
        return NG_P1_C, NG_P2_C, 'Kurve %.0f/%.0f (Festwert: %s)' % (NG_P1_C, NG_P2_C, str(e)[:50])


def ng_fenster_par(holen=None):
    """NG_FENSTER_V1: Schwelle, Absenkung und Zeitfenster des NG-Kreises aus dem ETA-Zwischenstand (liest die ETA nicht selbst).
    -> ({'aus', 'absenk', 'slots' (7 Listen fuer hk_fenster_absenk) oder None}, Text). Wirft nie."""
    fest = {'aus': NG_SOLL_AUS_C, 'absenk': None, 'slots': None}
    if not NG_FENSTER:
        return fest, 'NG ohne Fenster (Schalter aus), aus unter %.0f C (Festwert)' % NG_SOLL_AUS_C
    try:
        holen = holen or eta_fenster_holen
        fp, fq = holen(budget=0.0)
        ng = (fp or {}).get('ng')
        if not ng:
            raise ValueError((fp or {}).get('ng_fehler') or 'keine NG-Werte (%s)' % fq)
        aus = float(ng['ng_aus_unter'])
        if not 5.0 <= aus <= 40.0:
            raise ValueError('aus unter %.1f C ausserhalb 5..40' % aus)
        if str(ng.get('ng_auto')) != 'Ein':
            return {'aus': aus, 'absenk': None, 'slots': None}, 'NG ohne Fenster: Auto %s, aus unter %.0f C (%s)' % (ng.get('ng_auto'), aus, fq)
        absk = float(ng['ng_absenkung'])
        if not 0.0 <= absk <= 50.0 or len(ng['ng_slots']) != 7:
            raise ValueError('Absenkung %.1f K oder %d Tage unplausibel' % (absk, len(ng['ng_slots'])))
        slots = [[tuple(x)] if x else [] for x in ng['ng_slots']]
        t0 = ' '.join('%02d:%02d-%02d:%02d' % (x[0] // 60, x[0] % 60, x[1] // 60, x[1] % 60) for x in slots[dt.datetime.now().weekday()]) or 'keins'
        return {'aus': aus, 'absenk': absk, 'slots': slots}, 'NG-Fenster %s, Absenkung %.0f K, aus unter %.0f C (%s)' % (t0, absk, aus, fq)
    except Exception as e:
        return fest, 'NG ohne Fenster: %s, aus unter %.0f C (Festwert)' % (str(e)[:60], NG_SOLL_AUS_C)


def ng_fenster_pumpe(ng_g, absenk, p1, p2, aus, absenkung):
    """NG_FENSTER_V1: NG-Pumpe je Stunde -- im Zeitfenster an, wenn das Soll >= aus; ausserhalb, wenn Soll - Absenkung >= aus."""
    return [1 if ng_soll(g, p1, p2) - (absenkung if ab else 0.0) >= aus else 0 for g, ab in zip(ng_g, absenk)]


def pumpen_stunden(reihe, von, bis):
    """Stunden mit Zustand 'Ein' zwischen von und bis aus einer Stufenreihe [(datetime, 'Ein'/'Aus')], aufsteigend."""
    r = sorted(reihe); h = 0.0
    for (t, z), nxt in zip(r, [x[0] for x in r[1:]] + [bis]):
        a, b = max(t, von), min(nxt, bis)
        if z == 'Ein' and b > a:
            h += (b - a).total_seconds() / 3600.0
    return h


def hk_bedarf_v2(t_korr, p_haus, p_ng, nenn_kw=None, faktor=1.0, t_tag=None):
    """NG_KREIS_V1: -> (gesamt, haus, ng) je Stunde [kWh]. Haus = (B2/24 - NG-Winteranteil) bei laufender Hauspumpe,
    NG = Waerme je Pumpenstunde x Kern-Faktor bei laufender NG-Pumpe. Die Winteranteile ziehen den unskalierten Wert ab --
    die B2 enthaelt, was sie im Winter gemessen hat. t_tag: Tagesmittel je Stunde fuer den Winteranteil (fehlt -> t)."""
    ges, haus, ng = [], [], []
    tt = t_tag if t_tag is not None else t_korr
    fk = faktor if isinstance(faktor, list) else [faktor] * len(t_korr)
    for t, td, ph, pn, faktor in zip(t_korr, tt, p_haus, p_ng, fk):
        b2 = max(0.0, B2_A - B2_B * t) / 24.0
        h = ph * (haus_stunde(t) if HAUS_ETA else max(0.0, b2 - ng_winteranteil(td) * ng_kw(t, nenn_kw)))   # HAUS_ETA_V1: ohne NG-Anteil (die Auslegung ist nur das Haus)
        n = pn * ng_kw(t, nenn_kw) * faktor
        haus.append(round(h, 3)); ng.append(round(n, 3)); ges.append(round(h + n, 3))
    return ges, haus, ng


def tagesmittel_je_stunde(achse_iso, t):
    """NG_KREIS_V1: je Stunde das Mittel aller Planstunden desselben Ortstages (angeschnittene Tage: ihre Stunden im Plan)."""
    d = [a[:10] for a in achse_iso]; m = {}
    for k, v in zip(d, t):
        m.setdefault(k, []).append(v)
    return [round(sum(m[k]) / len(m[k]), 2) for k in d]


def hk_korrigiert(achse_iso, t_aussen):
    """Prognose -> eigener Fuehler: + HK_VERSATZ der Ortsstunde (die Achse traegt ihren Versatz im Stempel)."""
    return [round(t + HK_VERSATZ[dt.datetime.fromisoformat(a).hour], 2) for a, t in zip(achse_iso, t_aussen)]


# ---- Selbsttest -------------------------------------------------------------------
def selftest():
    global HAUS_ETA, NG_FENSTER
    NG_FENSTER = True   # NG_FENSTER_V1: die Faelle brauchen den Schalter an (der Rueckweg-sed darf den Selbsttest nicht roeten)
    _haus_alt = HAUS_ETA; HAUS_ETA = False   # HAUS_ETA_V1: die Altfaelle pruefen die B2-Rechnung, die neuen Faelle am Ende
    ok = [True]

    def chk(n, b):
        print('  [%s] %s' % ('ok' if b else 'FEHLER', n))
        ok[0] = ok[0] and b

    print('== SELFTEST waermefelder (fragt nichts ab) ==')
    chk('B2 bei 0 Grad = 111 kWh (B2_V2)', abs(tagesbedarf(0.0) - 111.0) < 1e-9)
    chk('B2 bei -5 Grad = 143,75 kWh (B2_V2)', abs(tagesbedarf(-5.0) - 143.75) < 0.01)
    chk('ueber der Heizgrenze ist der Bedarf 0', tagesbedarf(20.0) == 0.0)
    chk('an der Heizgrenze ist der Bedarf 0', tagesbedarf(HEIZGRENZE) == 0.0)

    def tagesreihe(temps):
        """Hilfsgroessen wie im Hauptlauf: Mittel und Normierung aus 24 Stunden."""
        return sum(temps) / len(temps), summe_dt_tag(temps)

    # Konstruktionsprobe 1: konstante Temperatur reproduziert die Tagessumme
    t = -5.0
    m, s_dt = tagesreihe([t] * 24)
    s = sum(bedarf_stunde(t, m, s_dt) for _ in range(24))
    chk('24 h konstant -> Tagessumme', abs(s - tagesbedarf(t)) < 1e-9)

    # Konstruktionsprobe 2: Tagesgang, kalte Stunden tragen mehr - Summe bleibt exakt
    reihe = [-10.0] * 12 + [0.0] * 12
    m, s_dt = tagesreihe(reihe)
    werte = [bedarf_stunde(x, m, s_dt) for x in reihe]
    chk('kalte Stunde > warme Stunde', werte[0] > werte[12])
    chk('Tagesgang erhaelt die Summe', abs(sum(werte) - tagesbedarf(m)) < 1e-9)
    chk('Gegenprobe: nicht gleichverteilt',
        abs(werte[0] - tagesbedarf(m) / 24.0) > 0.1)

    # DER FALL, DER DIE ERSTE FASSUNG WIDERLEGT HAT: Uebergangstag mit Stunden ueber
    # der Heizgrenze. Mit Normierung auf 24*(Heizgrenze-Tagesmittel) kam hier eine um
    # 23 % zu hohe Tagessumme heraus (bei Heizgrenze 15,3; bei 16,3 sind es 16 % -- B2_V2, Schwelle 1,1).
    warm = [20.0] * 12 + [-10.0] * 12
    m2, s_dt2 = tagesreihe(warm)
    w2 = [bedarf_stunde(x, m2, s_dt2) for x in warm]
    chk('warme Stunde traegt 0, nicht negativ', w2[0] == 0.0 and min(w2) >= 0.0)
    chk('Uebergangstag: Summe bleibt die Tagessumme',
        abs(sum(w2) - tagesbedarf(m2)) < 1e-9)
    chk('Gegenprobe: die falsche Normierung waere hier zu gross',
        sum(tagesbedarf(m2) / 24.0 * dt_gekappt(x) / (HEIZGRENZE - m2) for x in warm)
        > tagesbedarf(m2) * 1.1)   # B2_V2: Faktor (Hg+10)/(2*(Hg-5)) = 1,164 bei Hg 16,3

    # Sommerfall: kein Bedarf, und keine Division durch null
    m3, s_dt3 = tagesreihe([22.0] * 24)
    chk('Sommertag -> alles 0 ohne Division durch null',
        all(bedarf_stunde(x, m3, s_dt3) == 0.0 for x in (18.0, 25.0)))

    # Bestand
    chk('Bestand bei 23 Grad = 0', bestand_kwh([23.0, 23.0, 23.0]) == 0.0)
    chk('Bestand unter der Basis wird nicht negativ', bestand_kwh([10.0, 10.0, 10.0]) == 0.0)
    b = bestand_kwh([60.6, 59.8, 51.1])
    chk('Bestand aus echten Fuehlerwerten (~158 kWh)', 150.0 < b < 165.0)

    # Zeitachse
    chk('Offset wird abgestreift',
        naiv('2026-07-29T11:00:00+02:00') == dt.datetime(2026, 7, 29, 11, 0))
    chk('naive Zeit bleibt', naiv('2026-07-29T11:00') == dt.datetime(2026, 7, 29, 11, 0))
    chk('Minuten werden auf die Stunde gelegt',
        naiv('2026-07-29T11:37:00+02:00') == dt.datetime(2026, 7, 29, 11, 0))

    achse = ['2026-07-29T11:00:00+02:00', '2026-07-29T12:00:00+02:00']
    q = {dt.datetime(2026, 7, 29, 11, 0): 21.0, dt.datetime(2026, 7, 29, 12, 0): 22.0}
    chk('vollstaendige Achse wird abgebildet', auf_achse(achse, q, 'test') == [21.0, 22.0])
    grund = ''
    try:
        auf_achse(achse, {dt.datetime(2026, 7, 29, 11, 0): 21.0}, 'test')
        chk('Luecke -> Abbruch', False)
    except SystemExit as ex:
        grund = str(ex)
        chk('Luecke -> Abbruch', True)
    chk('Abbruchgrund nennt die fehlende Stunde',
        'ABBRUCH' in grund and '29.07 12:00' in grund)

    selftest_m12(chk)
    selftest_weitblick(chk)   # WEITBLICK_V1
    selftest_wetter(chk)   # WETTER_UEBERALL_V1
    # ---- OM_URL_V1: die Abfrage selbst (vorher baute sie nur der Live-Pfad) ----
    global WEITBLICK
    _wb = WEITBLICK
    try:
        for WEITBLICK in (True, False):
            try:
                u = om_url(52.52, 13.4, 'Europe/Berlin')
            except Exception as ex:
                u = 'FEHLER %s: %s' % (type(ex).__name__, ex)
            chk('OM_URL_V1: Abfrage mit WEITBLICK=%s baut (Koordinaten, Felder, Neigung, Zeitzone, Tage)' % WEITBLICK,
                u.startswith('https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.40&hourly=temperature_2m,shortwave_radiation,global_tilted_irradiance')
                and ((',snowfall,snow_depth&daily=' in u) == WEITBLICK)
                and ('&tilt=%d&azimuth=%d' % (SOLAR_TILT, SOLAR_AZIMUT)) in u
                and '&timezone=Europe%2FBerlin&forecast_days=' in u and '%' not in u.replace('%2F', ''))
    finally:
        WEITBLICK = _wb
    # ---- ORT_GRUND_V1: der Ort geht nur auf rund einen Kilometer genau hinaus ----
    import re as _re, tempfile as _tf
    _grob = lambda u: _re.findall(r'(?:latitude|longitude)=(-?[0-9]+\.[0-9]*)(?=&)', u)
    _arch = []
    _om_get = globals()['om_get']
    globals()['om_get'] = lambda u, was='': _arch.append(u) or (_ for _ in ()).throw(SystemExit('Probe'))
    try:
        om_holen('https://archive-api.open-meteo.com/v1/archive', 51.123456, -7.987654, 'Europe/Berlin', 'start_date=x')
    except SystemExit:
        pass
    finally:
        globals()['om_get'] = _om_get
    chk('ORT_GRUND_V1: Vorhersage und Archiv nennen den Ort mit zwei Nachkommastellen (%s)' % _arch, [_grob(u) for u in [om_url(51.123456, -7.987654, 'Europe/Berlin')] + _arch] == [['51.12', '-7.99']] * 2)
    with _tf.TemporaryDirectory() as _d:
        _f = os.path.join(_d, 'om.json'); _u = om_url(51.123456, 13.987654, 'Europe/Berlin'); _alt = _u.replace('51.12&', '51.1235&').replace('13.99&', '13.9877&')
        _jz = dt.datetime.now().astimezone()
        json.dump({'version': 'WETTER_SPEICHER_V1', 'url': _alt, 'abruf': _jz.isoformat(), 'antwort': {'hourly': {'time': ['2026-12-25T00:00']}, 'utc_offset_seconds': 3600}}, open(_f, 'w'))

        def _tot(u, was):
            raise SystemExit('aus')
        try:
            _r = om_mit_speicher(_u, _tot, _f, _jz)[2]['wetter_quelle']
        except SystemExit as ex:
            _r = str(ex)
        chk('ORT_GRUND_V1: der Speicher mit dem genauen Ort gilt nach dem Umstellen weiter, auch wenn Open-Meteo gerade ausfaellt (%s)' % _r, _r == 'Speicher')
        _s = json.load(open(_f))
        chk('ORT_GRUND_V1: danach steht der genaue Ort nicht mehr in der Datei, die Abrufzeit bleibt', _s['url'] == _u and _s['abruf'] == _jz.isoformat() and os.listdir(_d) == ['om.json'])
        try:
            _r = om_mit_speicher(om_url(51.14, 13.99, 'Europe/Berlin'), _tot, _f, _jz)[2]['wetter_quelle']
        except SystemExit as ex:
            _r = str(ex)
        chk('ORT_GRUND_V1: das Wetter eines anderen Orts gilt nicht (%s)' % _r, 'anderen Abfrage' in _r)
    # ---- HK_MODELL_V1 ----
    import math
    z0 = dt.datetime(2026, 10, 7, 12, 0, tzinfo=dt.timezone.utc)
    chk('HK: 36 h konstant 10 C -> gedaempft 10,0', abs(hk_daempfe([(z0 - dt.timedelta(hours=36), 10.0)], z0) - 10.0) < 1e-9)
    gs = hk_daempfe([(z0 - dt.timedelta(hours=36), 20.0), (z0 - dt.timedelta(hours=6), 10.0)], z0)
    chk('HK: Sprung 20 -> 10 C vor 6 h (tau 6 h) -> 10 + 10/e = 13,68', abs(gs - (10.0 + 10.0 * math.exp(-1.0))) < 1e-6)
    chk('HK: keine Werte -> None', hk_daempfe([], z0) is None)
    p1, g1 = hk_pumpe_plan(18.0, 0, [12.0] * 10)
    soll_an = next(h for h in range(1, 10) if 12.0 + 6.0 * math.exp(-h / 6.0) < 15.5)
    chk('HK: warm (18) und aus, dann 12 C -> an ab Stunde %d (gedaempft unter 15,5)' % soll_an, p1 == [0] * soll_an + [1] * (10 - soll_an))
    p2, _ = hk_pumpe_plan(16.5, 1, [16.5] * 24)
    chk('HK: Hysterese -- an bei 16,5 C bleibt an (aus erst ueber 17,5)', p2 == [1] * 24)
    p3, _ = hk_pumpe_plan(16.5, 0, [16.5] * 24)
    chk('HK: Hysterese -- aus bei 16,5 C bleibt aus (an erst unter 15,5)', p3 == [0] * 24)
    chk('HK: Bedarf Pumpe aus = 0 . Pumpe an bei 13 C = (111 - 6,55*13)/24 = 1,077',
        hk_bedarf([13.0, 13.0], [0, 1]) == [0.0, round((111.0 - 6.55 * 13.0) / 24.0, 3)])
    tw = [-2.0 + 4.0 * math.sin(h / 24.0 * 2 * math.pi) for h in range(24)]
    chk('HK: Winter (Pumpe durch, alle Stunden unter der Heizgrenze) -> Tagessumme = alte B2 aus dem Tagesmittel',
        abs(sum(hk_bedarf(tw, [1] * 24)) - tagesbedarf(sum(tw) / 24.0)) < 0.02)
    ax = ['2026-10-07T03:00:00+02:00', '2026-10-07T12:00:00+02:00']
    chk('HK: Versatz Ortsstunde 03 -> +2,8 K, 12 -> +0,2 K', hk_korrigiert(ax, [10.0, 10.0]) == [12.8, 10.2])
    # Fall 06./07.10.: Nacht 22-06 Uhr, Prognose 11,5-13 C; gemessen: Pumpe aus bis ~03 Uhr, dann an (ETA-Reihe 07.10.)
    tn = [13.0, 12.6, 12.2, 12.0, 11.8, 11.6, 11.5, 11.5]
    axn = ['2026-10-06T%02d:00:00+02:00' % h for h in (22, 23)] + ['2026-10-07T%02d:00:00+02:00' % h for h in range(6)]
    pn, gn = hk_pumpe_plan(16.2, 0, hk_korrigiert(axn, tn))
    bn = sum(hk_bedarf(hk_korrigiert(axn, tn), pn))
    chk('HK: Fall 06./07.10. -- gedaempft 16,2 und aus: 22-01 Uhr aus, ab ~03 Uhr an (gemessen ab 03 Uhr), Nacht %.1f kWh statt ~7 (alt)' % bn,
        pn[:4] == [0, 0, 0, 0] and pn[-2:] == [1, 1] and bn < 3.0)
    # ---- NG_KREIS_V1 ----
    chk('NG: Waerme je Pumpenstunde bei 5 C = 4 x 10/29 = 1,379 . bei 15 C = 0 . bei -14 C = 4,0',
        abs(ng_kw(5.0) - 4.0 * 10.0 / 29.0) < 1e-9 and ng_kw(15.0) == 0.0 and abs(ng_kw(-14.0) - 4.0) < 1e-9)
    chk('NG: Winteranteil 6 C = 1 . 8 C = 0,5 . 10 C = 0', ng_winteranteil(6.0) == 1.0 and abs(ng_winteranteil(8.0) - 0.5) < 1e-9 and ng_winteranteil(10.0) == 0.0)
    gF, hF, nF = hk_bedarf_v2([0.0] * 24, [1] * 24, [1] * 24)
    chk('NG: Frost 0 C, beide Pumpen an -> Summe = B2/24 je Stunde (keine Doppelzaehlung), NG-Teil 2,07 kWh/h',
        all(abs(g - round(tagesbedarf(0.0) / 24.0, 3)) <= 0.002 for g in gF) and abs(nF[0] - round(ng_kw(0.0), 3)) < 1e-9)
    gM, hM, nM = hk_bedarf_v2([12.0], [1], [0])
    chk('NG: mild 12 C, NG-Pumpe aus -> Summe = B2/24 (Winteranteil 0)', abs(gM[0] - round(max(0.0, B2_A - B2_B * 12.0) / 24.0, 3)) < 1e-9 and nM == [0.0])
    gU, hU, nU = hk_bedarf_v2([8.0], [1], [1])
    soll_u = max(0.0, B2_A - B2_B * 8.0) / 24.0 - 0.5 * ng_kw(8.0) + ng_kw(8.0)
    chk('NG: 8 C, beide an -> B2/24 - 0,5 x NG + NG = %.3f' % soll_u, abs(gU[0] - soll_u) < 0.002)
    g0F, _, _ = hk_bedarf_v2([6.0], [1], [0], t_tag=[6.0])
    chk('NG: 6 C, NG-Pumpe aus -> Summe kleiner als B2/24 (NG steckt in B2, laeuft aber nicht)', g0F[0] < max(0.0, B2_A - B2_B * 6.0) / 24.0 - 1.0)
    gK, _, nK = hk_bedarf_v2([5.0], [1], [1], faktor=2.0)
    chk('NG: Kern-Faktor 2 verdoppelt nur den NG-Teil', abs(nK[0] - 2 * round(ng_kw(5.0), 3)) < 0.002)
    fA = ng_aufheiz(0.0, [1] * 30)
    chk('NG: Aufheizen nach Pause -- Faktor 3,0 . nach 12 Pumpenstunden 2,0 . ab 24 h 1,0', fA[0] == 3.0 and fA[12] == 2.0 and fA[24] == 1.0 and fA[29] == 1.0)
    chk('NG: Aufheizen -- 30 Pumpenstunden in den letzten 72 h -> kein Zuschlag; Pumpe aus -> Faktor bleibt stehen', ng_aufheiz(30.0, [1, 1]) == [1.0, 1.0] and ng_aufheiz(0.0, [0, 0, 1]) == [3.0, 3.0, 3.0])
    gL, _, nL = hk_bedarf_v2([5.0, 5.0], [1, 1], [1, 1], faktor=[3.0, 1.0])
    chk('NG: Faktor je Stunde (Liste) wirkt je Stunde', abs(nL[0] - 3 * round(ng_kw(5.0), 3)) < 0.003 and abs(nL[1] - round(ng_kw(5.0), 3)) < 0.002)
    z1 = dt.datetime(2026, 10, 13, 12, 0, tzinfo=dt.timezone.utc)
    rP = [(z1 - dt.timedelta(hours=80), 'Aus'), (z1 - dt.timedelta(hours=8), 'Ein'), (z1 - dt.timedelta(hours=2), 'Aus'), (z1 - dt.timedelta(hours=1), 'Ein')]
    chk('NG: Pumpenstunden aus der Reihe (6 h + 1 h in 72 h)', abs(pumpen_stunden(rP, z1 - dt.timedelta(hours=72), z1) - 7.0) < 1e-9)
    _src = open(os.path.abspath(__file__), encoding='utf-8').read()
    chk('FS_WP_V2: kein zweiter Fortschreibungs-Lauf mehr (ein FS.lauf im Hauptlauf, einer in puffer_felder (WF_ANGABE_V1), kein mit_wp, kein WP-Feld in FS_ERG)',
        _src.count('FS.' + 'lauf(') == 2 and _src.count('fs_ohne = FS.' + 'lauf(') == 1 and ('mit_' + 'wp=') not in _src and ("'wp_" + "kwh_th'") not in _src)
    chk('NG: Rueckweg-Gleichheit -- NG-Pumpe nie an und Winteranteil 0 (mild) = hk_bedarf', hk_bedarf_v2([13.0, 14.0], [1, 1], [0, 0])[0] == hk_bedarf([13.0, 14.0], [1, 1]))
    # Nacht 12./13.10.: gemessene ETA-Temperatur 21:00..09:00, gedaempft (tau 3,5) um 21:00 12,64 C, NG-Pumpe aus; gemessen an ab 03:51
    tN = [10.0, 9.2, 8.6, 8.0, 7.4, 6.9, 6.5, 6.1, 5.8, 5.3, 5.0, 5.0, 5.9]
    pN, _ = pumpe_plan(12.64, 0, tN, NG_TAU_H, NG_EIN_C, NG_AUS_C)
    an_h = (21 + pN.index(1)) % 24 if 1 in pN else None
    chk('NG: Nacht 12./13.10. -- Pumpe an ab %s Uhr (gemessen 03:51; stuendlich gerechnet hoechstens 1 h spaeter)' % an_h, an_h in (4, 5))
    p_hysA, _ = pumpe_plan(8.5, 1, [8.5] * 12, NG_TAU_H, NG_EIN_C, NG_AUS_C)
    p_hysB, _ = pumpe_plan(8.5, 0, [8.5] * 12, NG_TAU_H, NG_EIN_C, NG_AUS_C)
    chk('NG: Hysterese 8,0/9,0 -- bei 8,5 C bleibt an an und aus aus', p_hysA == [1] * 12 and p_hysB == [0] * 12)
    gT, _, _ = hk_bedarf_v2([6.0], [1], [0], t_tag=[12.0])
    chk('NG: Winteranteil am Tagesmittel -- kalte Stunde 6 C an einem milden Tag (12 C) zieht nichts ab', abs(gT[0] - round(max(0.0, B2_A - B2_B * 6.0) / 24.0, 3)) < 1e-9)
    axT = ['2026-10-12T22:00:00+02:00', '2026-10-12T23:00:00+02:00', '2026-10-13T00:00:00+02:00', '2026-10-13T01:00:00+02:00']
    chk('NG: Tagesmittel je Stunde je Ortstag', tagesmittel_je_stunde(axT, [10.0, 8.0, 6.0, 4.0]) == [9.0, 9.0, 5.0, 5.0])
    # ---- NG_V2 (Div. 326) ----
    chk('NG_V2: Soll 14 C bei +10, 30 C bei -10, 22 C bei 0, Deckel 45', ng_soll(10.0) == 14.0 and ng_soll(-10.0) == 30.0 and abs(ng_soll(0.0) - 22.0) < 1e-9 and ng_soll(-40.0) == 45.0)
    _ga = ng_aus_grenze(aus=12.0)   # die gemessene Urlaubswoche lief mit 'aus unter 12' (vor b0211n)
    chk('NG_V2: Pumpe aus ueber 12,5 C gedaempft (dort Soll 12)', abs(_ga - 12.5) < 1e-9 and abs(ng_soll(_ga) - 12.0) < 1e-9)
    pW, _ = pumpe_plan(10.0, 1, [11.7] * 48, NG_TAU2_H, _ga - NG_HYST_K, _ga)
    pO, _ = pumpe_plan(10.0, 1, [11.7] * 48, NG_TAU_H, NG_EIN_C, NG_AUS_C)
    chk('NG_V2: Urlaubswoche (gedaempft 10, live 11,7 C) -> Pumpe 48 von 48 h wie gemessen; Gegenprobe alt %d h' % sum(pO), pW == [1] * 48 and sum(pO) < 5)
    pA, _ = pumpe_plan(12.2, 1, [12.2] * 12, NG_TAU2_H, _ga - NG_HYST_K, _ga)
    pB, _ = pumpe_plan(12.2, 0, [12.2] * 12, NG_TAU2_H, _ga - NG_HYST_K, _ga)
    pC, _ = pumpe_plan(14.0, 1, [15.0] * 12, NG_TAU2_H, _ga - NG_HYST_K, _ga)
    chk('NG_V2: Hysterese 12,0/12,5 -- bei 12,2 bleibt an an und aus aus; warm (14 -> 15 C) aus', pA == [1] * 12 and pB == [0] * 12 and pC[1:] == [0] * 11)
    chk('NG_V2: Leerlauf 0,15 bei 10 C (Soll 14 unter Ruhe-Vorlauf 16,6) . -14 C = Nennheizlast 4,0', abs(ng_stunde_v2(10.0) - 0.15) < 1e-9 and abs(ng_stunde_v2(-14.0) - 4.0) < 1e-9)
    _tm = 10.0 - 20.0 * (NG_V_RUHE_C - NG_P1_C) / (NG_P2_C - NG_P1_C)
    chk('NG_V2: stetig am Mischer-Punkt (%.2f C), darunter steigend' % _tm, abs(ng_stunde_v2(_tm) - 0.15) < 1e-9 and ng_stunde_v2(_tm - 1.0) > 0.15 and ng_stunde_v2(0.0) > ng_stunde_v2(5.0) > 0.15)
    chk('NG_V2: Aufheiz-Zuschlag nur auf den Heizteil', abs(ng_stunde_v2(10.0, heiz_f=3.0) - 0.15) < 1e-9 and abs(ng_stunde_v2(0.0, heiz_f=2.0) - 0.15 - 2 * (ng_stunde_v2(0.0) - 0.15)) < 1e-9)
    chk('NG_V2: Stuetzpunkte live; unlesbar oder verdreht -> Festwert 14/30', ng_punkte(lambda e: {NG_P1_ENT: '16', NG_P2_ENT: '32'}[e])[:2] == (16.0, 32.0) and ng_punkte(lambda e: 'unavailable')[:2] == (14.0, 30.0) and ng_punkte(lambda e: {NG_P1_ENT: '30', NG_P2_ENT: '14'}[e])[:2] == (14.0, 30.0))
    _ma = [10.9, 10.7, 10.4, 10.1, 9.8, 9.7, 10.0, 10.5, 10.8, 11.0, 11.2, 11.6, 12.0, 12.2, 12.3, 12.3, 12.2, 12.1, 11.4, 10.8, 10.2, 9.4, 8.5, 8.0, 7.5, 6.8, 6.3, 6.0, 5.8, 5.4, 5.3, 5.2, 5.6, 6.8, 8.2, 9.9, 11.1, 12.0, 12.4, 12.4, 12.3, 12.1, 11.9, 11.8, 11.7, 11.6, 11.5, 11.2, 11.0, 11.0, 10.9, 10.7, 10.6, 10.5, 10.4, 10.2, 10.2, 10.2, 10.4, 10.5, 10.6, 10.7, 10.9, 10.7, 10.6, 10.5, 10.2, 10.1, 9.9, 9.9, 9.8, 9.7, 9.7, 9.7, 9.7, 9.7, 9.6, 9.6, 9.6, 9.6, 9.8, 10.0, 10.4, 11.2]
    _ms = [13.8, 13.8, 13.8, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.7, 13.8, 13.8, 13.8, 13.9, 13.9, 13.9, 13.9, 14.0, 14.0, 14.0, 14.0, 14.0, 14.0]
    def _abw(tau):
        _, gg = pumpe_plan(_ma[0], 1, _ma, tau, 0.0, 99.0)
        return sum(abs(s - ng_soll(g)) for s, g in zip(_ms, gg[48:])) / len(_ms)
    chk('NG_V2: Daempfung am gemessenen NG-Soll 30./31.10. -- tau %.0f h mittl. Abw. %.3f K (unter 0,1); Gegenprobe 3,5 h %.3f K' % (NG_TAU2_H, _abw(NG_TAU2_H), _abw(NG_TAU_H)), _abw(NG_TAU2_H) < 0.1 and _abw(NG_TAU_H) > 0.2)
    _s48 = sum(pn * ng_stunde_v2(10.0) for pn in pW)
    _alt48 = sum(pn * ng_kw(10.0) * 0.5 for pn in pO)
    chk('NG_V2: 48 h bei 10 C -> %.1f kWh (gemessen ~7; altes Modell %.1f)' % (_s48, _alt48), abs(_s48 - 7.2) < 1e-9)
    # ---- NG_FENSTER_V1 (b0211n) ----
    chk('NG_FENSTER_V1: Festwert der Schwelle 17 (ETA seit b0211n), Kurve 10/37 -> aus ueber %.2f C gedaempft' % ng_aus_grenze(10.0, 37.0),
        NG_SOLL_AUS_C == 17.0 and abs(ng_aus_grenze(10.0, 37.0) - (10.0 - 20.0 * 7.0 / 27.0)) < 1e-9 and abs(ng_aus_grenze(10.0, 37.0, 12.0) - (10.0 - 20.0 * 2.0 / 27.0)) < 1e-9)
    _gw = [8.0, 4.0, 0.0, -5.0, -7.0, -12.0]
    chk('NG_FENSTER_V1: im Fenster an ab Soll 17 (8 C aus, 4 C an); abgesenkt 15 K erst unter ~-6 C an',
        ng_fenster_pumpe(_gw, [False] * 6, 10.0, 37.0, 17.0, 15.0) == [0, 1, 1, 1, 1, 1]
        and ng_fenster_pumpe(_gw, [True] * 6, 10.0, 37.0, 17.0, 15.0) == [0, 0, 0, 0, 1, 1])
    _ach = ['2026-11-02T07:00:00+01:00', '2026-11-02T08:00:00+01:00', '2026-11-02T17:00:00+01:00', '2026-11-02T18:00:00+01:00', '2026-11-08T12:00:00+01:00']
    chk('NG_FENSTER_V1: Fenster 08-18 an Stunden-Mitten (07 ab, 08 und 17 im Fenster, 18 ab, Sonntag 12 im Fenster)',
        hk_fenster_absenk(_ach, [[(480, 1080)]] * 7) == [True, False, False, True, False])
    _cng = {'ng': {'ng_auto': 'Ein', 'ng_absenkung': 15.0, 'ng_aus_unter': 17.0, 'ng_slots': [[480, 1080]] * 7}}
    _pa, _qa = ng_fenster_par(lambda budget=None: (_cng, 'Zwischenstand 5 min'))
    chk('NG_FENSTER_V1: Zwischenstand Auto Ein -> 08:00-18:00, 15 K, 17 C', _pa == {'aus': 17.0, 'absenk': 15.0, 'slots': [[(480, 1080)]] * 7}
        and '08:00-18:00' in _qa and 'Absenkung 15 K' in _qa)
    _pb, _qb = ng_fenster_par(lambda budget=None: ({'ng': dict(_cng['ng'], ng_auto='Aus')}, 'x'))
    _pc, _qc = ng_fenster_par(lambda budget=None: ({'slots': [], 'ng_fehler': 'ETA HTTP 503 fuer /120/10101/0/0/12126'}, 'x'))
    _pd, _qd = ng_fenster_par(lambda budget=None: (None, 'ETA unlesbar (y), ohne Fenster'))
    _pe5, _ = ng_fenster_par(lambda budget=None: ({'ng': dict(_cng['ng'], ng_aus_unter=99.0)}, 'x'))
    _pf, _ = ng_fenster_par(lambda budget=None: 1 / 0)
    chk('NG_FENSTER_V1: Auto Aus -> ohne Fenster mit gelesener Schwelle; ng_fehler, kein Zwischenstand, Schwelle 99, Fehler -> Festwert ohne Fenster',
        _pb == {'aus': 17.0, 'absenk': None, 'slots': None} and _pc['slots'] is None and 'HTTP 503' in _qc and _pd['slots'] is None
        and 'ohne Fenster' in _qd and _pe5 == {'aus': NG_SOLL_AUS_C, 'absenk': None, 'slots': None} and _pf['slots'] is None)
    _ph, _ = ng_fenster_par(lambda budget=None: ({'ng': dict(_cng['ng'], ng_slots=[[480, 1080]] * 6 + [None])}, 'x'))
    chk('NG_FENSTER_V1: ein leerer Tag (Sonntag ohne Fenster) bleibt leer, die anderen 08-18', _ph['slots'] is not None and _ph['slots'][6] == [] and _ph['slots'][0] == [(480, 1080)])
    _ng_alt = NG_FENSTER
    try:
        NG_FENSTER = False
        _pg, _qg = ng_fenster_par(lambda budget=None: (_cng, 'x'))
    finally:
        NG_FENSTER = _ng_alt
    chk('NG_FENSTER_V1: Schalter aus -> ohne Fenster, Festwert (Gegenprobe zur Wirkung)', _pg['slots'] is None and 'Schalter aus' in _qg)
    # ---- HAUS_ETA_V1 ----
    HAUS_ETA = True
    chk('HAUS: 9 C -> 0,371 x 11 = 4,08 kWh je Pumpenstunde . 20 C und 25 C -> 0 . -14 C -> 12,6', abs(haus_stunde(9.0) - 12.6 / 34.0 * 11.0) < 1e-9 and haus_stunde(20.0) == 0.0 and haus_stunde(25.0) == 0.0 and abs(haus_stunde(-14.0) - 12.6) < 1e-9)
    gH, hH, nH = hk_bedarf_v2([9.0, 9.0], [1, 0], [0, 0])
    chk('HAUS: Hauspumpe an 4,08 . aus 0 (in hk_bedarf_v2)', abs(gH[0] - round(haus_stunde(9.0), 3)) < 1e-9 and gH[1] == 0.0)
    gN, hN, nN = hk_bedarf_v2([5.0], [1], [1])
    chk('HAUS: NG kommt obendrauf, ohne Abzug eines Winteranteils (die Auslegung ist nur das Haus)', abs(hN[0] - round(haus_stunde(5.0), 3)) < 1e-9 and abs(gN[0] - hN[0] - nN[0]) < 1e-9 and nN[0] > 0)
    chk('HAUS: hk_bedarf (Rueckfall ohne NG-Term) rechnet dasselbe Haus', hk_bedarf([9.0], [1]) == [round(haus_stunde(9.0), 3)])
    # Fall 12./14.10.: 35,8 h, ETA aussen ~9,4 C im Mittel, Hauspumpe durch -> gemessen 170,6 kWh (inkl. Stehverlust ~0,2 kWh/h)
    m_neu = haus_stunde(9.4) * 35.8 + 0.2 * 35.8
    HAUS_ETA = False
    m_alt = haus_stunde(9.4) * 35.8 + 0.2 * 35.8
    chk('HAUS: Fall 12./14.10. -- neu %.0f kWh gegen gemessen 170,6 innerhalb 25 %%; Gegenprobe B2 %.0f kWh liegt ausserhalb (beisst)' % (m_neu, m_alt), abs(m_neu / 170.6 - 1.0) <= 0.25 and abs(m_alt / 170.6 - 1.0) > 0.25)
    chk('HAUS: Schalter aus -> wieder B2/24 (Rueckweg eine Zeile)', abs(haus_stunde(9.0) - (B2_A - B2_B * 9.0) / 24.0) < 1e-9)
    HAUS_ETA = _haus_alt
    chk('HAUS: Schalter in der Datei an', HAUS_ETA is True)
    # ---- HAUS_KERN_V1 ---- (14.10. b1410d: die Tests schalten selbst; der Stand in der Datei ist eine Betriebsentscheidung)
    global HAUS_KERN
    _kern_alt = HAUS_KERN; HAUS_KERN = True
    chk('KERN: OK 0,42 n 6 -> 0,42 vom Kern', haus_kern_wert({'haus_kw_k': 0.42, 'haus_kw_k_status': 'OK', 'haus_kw_k_n': 6}) == (0.42, 'Kern n 6'))
    chk('KERN: ZU WENIG / ausserhalb 0,15..0,8 / Text / fehlt -> ETA 0,371',
        all(abs(haus_kern_wert(a_)[0] - 12.6 / 34.0) < 1e-9 and haus_kern_wert(a_)[1].startswith('ETA') for a_ in (
            {'haus_kw_k': None, 'haus_kw_k_status': 'ZU WENIG: 2'}, {'haus_kw_k': 0.95, 'haus_kw_k_status': 'OK'}, {'haus_kw_k': 'x', 'haus_kw_k_status': 'OK'}, {})))
    chk('KERN: Gegenprobe -- der Wert wird wirklich gelesen (0,30 != 0,371)', haus_kern_wert({'haus_kw_k': 0.30, 'haus_kw_k_status': 'OK (geklemmt)', 'haus_kw_k_n': 9})[0] == 0.30)
    HAUS_KERN = False
    chk('KERN: Schalter aus -> immer die ETA-Auslegung, auch bei OK-Wert (Gegenprobe zur Wirkung)',
        haus_kern_wert({'haus_kw_k': 0.42, 'haus_kw_k_status': 'OK', 'haus_kw_k_n': 6}) == (12.6 / 34.0, 'ETA-Auslegung (HAUS_KERN aus)'))
    HAUS_KERN = _kern_alt
    chk('KERN: Schalter in der Datei ist ein Wahrheitswert (Stand: %s)' % HAUS_KERN, HAUS_KERN in (True, False))
    # ---- HAUS_REGLER_V1 ---- (31.10.2026, b3110e)
    global HAUS_REGLER
    _rg_alt = HAUS_REGLER; HAUS_REGLER = True
    chk('REGLER: 0.28 -> 0,28 Gebaeude-Regler', haus_regler_wert('0.28') == (0.28, 'Gebaeude-Regler 0.280'))
    chk('REGLER: Minimum 0,15 (nicht gesetzt), 0,6, unavailable, None -> ETA 0,371 mit Grund',
        all(abs(haus_regler_wert(v_)[0] - 12.6 / 34.0) < 1e-9 and haus_regler_wert(v_)[1].startswith('ETA-Auslegung (Regler') for v_ in ('0.15', '0.6', 'unavailable', None)))
    chk('REGLER: Grenzen 0,20 und 0,50 gelten', haus_regler_wert('0.2')[0] == 0.2 and haus_regler_wert('0.5')[0] == 0.5)
    _kalt2 = HAUS_KERN; HAUS_KERN = False
    chk('REGLER: Kern aus -> der Regler-Wert gilt (Gegenprobe: ohne rueck die ETA)',
        haus_kern_wert({}, haus_regler_wert('0.28')) == (0.28, 'Gebaeude-Regler 0.280 (HAUS_KERN aus)') and abs(haus_kern_wert({})[0] - 12.6 / 34.0) < 1e-9)
    HAUS_KERN = True
    chk('REGLER: Kern OK geht vor dem Regler, Kern ZU WENIG -> Regler',
        haus_kern_wert({'haus_kw_k': 0.31, 'haus_kw_k_status': 'OK', 'haus_kw_k_n': 7}, (0.28, 'Gebaeude-Regler 0.280'))[0] == 0.31
        and haus_kern_wert({'haus_kw_k': None, 'haus_kw_k_status': 'ZU WENIG: 2'}, (0.28, 'Gebaeude-Regler 0.280')) == (0.28, 'Gebaeude-Regler 0.280 (Kern: ZU WENIG: 2)'))
    HAUS_KERN = _kalt2
    HAUS_REGLER = False
    chk('REGLER: Schalter aus -> ETA, auch bei gueltigem Regler (Gegenprobe zur Wirkung)', haus_regler_wert('0.28') == (12.6 / 34.0, 'ETA-Auslegung (HAUS_REGLER aus)'))
    HAUS_REGLER = _rg_alt
    chk('REGLER: Schalter in der Datei an, Bereich 0,20..0,50, Regler-Entity', HAUS_REGLER is True and (HAUS_REGLER_MIN, HAUS_REGLER_MAX) == (0.20, 0.50) and HAUS_REGLER_EID == 'input_number.haus_waermeverlust_kw_k')
    # ---- HK_FENSTER_V1 + HAUS_NACHLADEN_V1 ---- (01.11.2026, b0111a)
    def chk3(n, b, i=''):
        chk(n if b else '%s -- %s' % (n, str(i)[:160]), b)
    chk3('FENSTER: ETA-Zahlen 12,0 / 20 / -3,5 und Zeitfenster', eta_zahl('12,0') == 12.0 and eta_zahl('20') == 20.0 and eta_zahl('-3,5') == -3.5
        and eta_slot('05:00 - 22:00') == (300, 1320) and eta_slot('00:00 - 24:00') == (0, 1440) and eta_slot('00:00 - 00:00') is None)
    try:
        eta_slot('25:00 - 26:00'); _bad = False
    except ValueError:
        _bad = True
    chk3('FENSTER: Zeitfenster ausserhalb 00:00..24:00 -> ValueError', _bad)
    _sl = [[(300, 1320), None, None] for _ in range(7)]
    _ax = ['2026-11-01T%02d:00:00+01:00' % h for h in range(24)] + ['2026-11-02T%02d:00:00+01:00' % h for h in range(24)]
    _ab = hk_fenster_absenk(_ax, _sl)
    chk3('FENSTER: Heizen 05-22 -> abgesenkt 22-05 (Stunden 0-4, 22-23), 7 + 7 von 48', _ab[:5] == [True] * 5 and _ab[5] is False and _ab[21] is False and _ab[22] is True and sum(_ab) == 14)
    _sl2 = [list(x) for x in _sl]; _sl2[6] = [(0, 1440), None, None]   # Sonntag 01.11. ganztags Heizen
    _ab2 = hk_fenster_absenk(_ax, _sl2)
    chk3('FENSTER: Wochentag zaehlt (Sonntag 00-24 Heizen, Montag 05-22) -> nur Montag abgesenkt', sum(_ab2[:24]) == 0 and sum(_ab2[24:]) == 7)
    _par = {'p10': 26.0, 'p_10': 35.0, 'vmax': 40.0, 'absenkung': 20.0, 'aus_unter': 19.0, 'niedrig': 'Abschalten', 'hg_absenken': 12.0}
    _fa = hk_fenster_anteil([10.0, 0.0, -10.0, -20.0], [1, 1, 1, 1], [True] * 4, _par, 10.0)
    chk3('FENSTER: Absenkung 20 K, aus unter 19 -> Pumpe aus bei 10 / 0 / -10 C, bei -20 C laeuft sie (Kurve 40 (Deckel) - 20 = 20)', _fa[:3] == [0.0, 0.0, 0.0] and _fa[3] == 0.01, _fa)
    _fa4 = hk_fenster_anteil([10.0, 10.0], [1, 0], [False, True], _par, 10.0)
    chk3('FENSTER: im Zeitfenster Anteil 1, Pumpe nach Aussentemperatur aus -> 0 (auch abgesenkt)', _fa4 == [1.0, 0.0], _fa4)
    _fa5 = hk_fenster_anteil([0.0], [1], [True], dict(_par, absenkung=4.0), 10.0)
    chk3('FENSTER: heutige Absenkung 4 K -> Pumpe laeuft abgesenkt bei 0 C (Anteil (27,2 - 21) / (31,2 - 21) = 0,61)', abs(_fa5[0] - 0.608) < 0.01, _fa5)
    _fa6 = hk_fenster_anteil([13.0], [1], [True], dict(_par, absenkung=4.0), 10.0)
    chk3('FENSTER: ueber der Heizgrenze fuer Absenken (13 > 12) -> aus', _fa6 == [0.0], _fa6)
    _fa7 = hk_fenster_anteil([0.0], [1], [True], dict(_par, niedrig='Vorlauf Min halten'), 10.0)
    chk3('FENSTER: Vorlauf Min halten -> nicht aus (Anteil 0,01, Pumpe laeuft); Text der Spannen', _fa7 == [0.01] and hk_fenster_text(['2026-11-01T22:00:00+01:00'], [0.0], [1]) == '01. 22-23'
        and hk_fenster_text(_ax, [0.0 if x else 1.0 for x in _ab], [1] * 48) == '01. 00-05, 01. 22-05, 02. 22-00', (_fa7, hk_fenster_text(_ax, [0.0 if x else 1.0 for x in _ab], [1] * 48)))
    _b = [3.0] * 10; _p = [1] * 10; _a = [1.0] * 2 + [0.0] * 3 + [1.0] * 5
    _m, _d = haus_speicher(_b, _p, _a, 0.0, c=30.0, k=0.8, emax=4.0, leit=0.5)
    _owed = 3 * (3.0 - 0.5)
    chk3('NACHLADEN: 3 h aus (je 3,0 - Leitung 0,5) -> Fehlbetrag 0,25 K, danach je Stunde k x d, Summe nie ueber dem Fehlbetrag', abs(_d[4] - _owed / 30.0) < 1e-3 and _m[:5] == [0.0] * 5 and _m[5] > 0 and sum(_m) <= _owed + 1e-9, (_m, _d))
    _m2, _d2 = haus_speicher([3.0] * 48, [1] * 48, [1.0] * 48, 1.0, c=30.0, k=0.8, emax=4.0, leit=0.5)
    chk3('NACHLADEN: 1 K gemessen, Pumpe laeuft -> 0,8 kWh in Stunde 0, in 48 h %.1f von 30 kWh' % sum(_m2), abs(_m2[0] - 0.8) < 1e-9 and 20.0 < sum(_m2) < 30.0, sum(_m2))
    _m3, _d3 = haus_speicher([3.0] * 5, [0] * 5, [0.0] * 5, 1.0, c=30.0, k=0.8, emax=4.0, leit=0.5)
    chk3('NACHLADEN: Pumpe nach Aussentemperatur aus -> nichts nach, Fehlbetrag bleibt', _m3 == [0.0] * 5 and _d3[-1] == 1.0)
    _m4, _ = haus_speicher([3.0] * 5, [1] * 5, [1.0] * 5, 0.0)
    _m6, _ = haus_speicher([3.0] * 3, [1] * 3, [1.0] * 3, 10.0, c=30.0, k=0.8, emax=4.0, leit=0.5)
    chk3('NACHLADEN: 10 K Fehlbetrag -> hoechstens 4,0 kW je Stunde (Deckel)', _m6[0] == 4.0, _m6)
    chk3('NACHLADEN: ohne Fehlbetrag und ohne Absenken -> 0 (= wie bisher)', _m4 == [0.0] * 5)
    chk3('NACHLADEN: Fehlbetrag 21,5 normal / 20,0 Abluft -> 1,2 K (Totband 0,3); normal 15 (nicht gesetzt), unlesbar, Abluft alt -> 0 mit Grund',
        haus_fehl_k('20.0', 5, '21.5')[0] == 1.2 and haus_fehl_k('20.0', 5, '15.0') == (0.0, 'normal nicht gesetzt (15.0)')
        and haus_fehl_k('20.0', 5, 'unknown')[0] == 0.0 and haus_fehl_k('unavailable', 5, '21.5')[0] == 0.0 and haus_fehl_k('20.0', 1500, '21.5')[1].startswith('Raumtemperatur 1500') and haus_fehl_k('unavailable', 5, '21.5')[1] == 'Raumtemperatur fehlt'
        and haus_fehl_k('20.0', 600, '21.5')[0] == 1.2)
    chk3('NACHLADEN: Haus waermer als normal -> 0', haus_fehl_k('22.0', 5, '21.5')[0] == 0.0)
    chk3('FENSTER: Budget in der Kette 18 s ab Start (2 s -> 12, 10 s -> 8, 17 s -> 1, 30 s -> 0), ausserhalb 12',
        (hk_f_budget(2.0, True), hk_f_budget(10.0, True), hk_f_budget(17.0, True), hk_f_budget(30.0, True), hk_f_budget(50.0, False)) == (12.0, 8.0, 1.0, 0.0, 12.0)
        and HK_F_MIN_S == 3.0, (hk_f_budget(2.0, True), hk_f_budget(10.0, True), hk_f_budget(17.0, True)))
    chk3('FENSTER/NACHLADEN: Schalter in der Datei an, URIs Mo 1082 .. So 1106, Leitung 0,5 kW, C 60, K 0,8',
        HK_FENSTER is True and HAUS_NACHLADEN is True and HK_F_TAGE[0][0] == 1082 and HK_F_TAGE[6][0] == 1106 and HK_LEITUNG_KW == 0.5 and HAUS_NACH_C == 60.0 and HAUS_NACH_K == 0.8)
    global HK_F_CACHE, eta_lesen, requests, ETA_URL
    _eta_alt = ETA_URL; ETA_URL = 'http://192.0.2.26:8080'   # ETA_UMGEBUNG_V1: Beispieladresse (RFC 5737) fuer die Attrappen
    _ax2 = ['2026-11-01T%02d:00:00+01:00' % h for h in range(20, 24)] + ['2026-11-02T%02d:00:00+01:00' % h for h in range(0, 24)] + ['2026-11-03T%02d:00:00+01:00' % h for h in range(0, 20)]
    _t2 = [10.0] * 48; _g2 = [10.0] * 48; _p2 = [1] * 48
    _fp = dict(_par, heizzeiten='Ein', auto='Ein', slots=[[[300, 1320], None, None] for _ in range(7)])
    def _lies(st):
        def f(pfad):
            for k, v in st.items():
                if pfad.endswith(k):
                    if isinstance(v, Exception):
                        raise v
                    return v
            raise SystemExit('ABBRUCH: HTTP 404 fuer %s' % pfad)
        return f
    _jz = dt.datetime.now(dt.timezone.utc).isoformat()
    _st = {HK_SCHIEBER_EID: {'state': '10.0'}, HAUS_MITTEL_EID: {'state': '20.0', 'last_updated': _jz}, HAUS_NORMAL_EID: {'state': '21.5'}}
    _an, _me, _q = hk_fenster_live(_ax2, _t2, _g2, _p2, lies=_lies(_st), holen=lambda schreiben: (_fp, 'test'), ww={}, schreiben=False)
    _haus = sum(haus_stunde(t) * a for t, a in zip(_t2, _an)) + sum(_me)
    chk3('LIVE: Fenster 05-22 ab So 20:00 -> Pumpe aus 22-05 (14 von 48 h), Nachladen > 0, Text ohne RUECKFALL', sum(1 for a in _an if a == 0.0) == 14 and sum(_me) > 0 and 'RUECKFALL' not in ' . '.join(_q) and '05:00-22:00' in _q[0], (_q, sum(_me)))
    chk3('LIVE: Bedarf mit Fenster %.1f kWh < ohne %.1f (Leitung steht, der Rest kommt spaeter)' % (_haus, sum(haus_stunde(t) for t in _t2)), _haus < sum(haus_stunde(t) for t in _t2))
    _an2, _me2, _q2 = hk_fenster_live(_ax2, _t2, _g2, _p2, lies=_lies(dict(_st, **{HAUS_NORMAL_EID: SystemExit('ABBRUCH: HTTP 404')})), holen=lambda schreiben: (None, 'ETA unlesbar (x), ohne Fenster'), ww={}, schreiben=False)
    chk3('LIVE: ETA unlesbar und Regler fehlt -> Anteil = Pumpe, Mehr 0 (= wie bisher), Gruende im Text', _an2 == [1.0] * 48 and _me2 == [0.0] * 48 and 'ETA unlesbar' in _q2[0] and 'ohne Messung' in _q2[1], _q2)
    _an3, _me3, _q3 = hk_fenster_live(_ax2, _t2, _g2, _p2, lies=_lies(_st), holen=lambda schreiben: (dict(_fp, heizzeiten='Aus'), 'test'), ww={}, schreiben=False)
    chk3('LIVE: Heizzeiten Aus bei Auto Ein (nachts, ein Zustand) -> Fenster gilt (HK_F_AUTO_V1)', sum(1 for a in _an3 if a == 0.0) == 14 and _q3[0].startswith('Fenster'), _q3)
    _an3b, _me3b, _q3b = hk_fenster_live(_ax2, _t2, _g2, _p2, lies=_lies(_st), holen=lambda schreiben: (dict(_fp, auto='Aus'), 'test'), ww={}, schreiben=False)
    chk3('LIVE: Auto Aus (Dauer-Heizen) -> ohne Fenster', _an3b == [1.0] * 48 and _q3b[0].startswith('ohne Fenster'), _q3b)
    _an4, _me4, _q4 = hk_fenster_live(_ax2, _t2, _g2, _p2, lies=_lies(_st), holen=lambda schreiben: ({'heizzeiten': 'Ein', 'auto': 'Ein', 'slots': []}, 'kaputt'), ww={}, schreiben=False)
    chk3('LIVE: kaputter Zwischenstand -> RUECKFALL, Anteil = Pumpe, Mehr 0', _an4 == [1.0] * 48 and _me4 == [0.0] * 48 and _q4[-1].startswith('RUECKFALL'), _q4)
    _alt10h = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=30)).isoformat()
    _an9, _me9, _q9 = hk_fenster_live(_ax2, _t2, _g2, _p2, lies=_lies(dict(_st, **{HAUS_MITTEL_EID: {'state': '20.0', 'last_updated': _alt10h, 'last_reported': _jz}})),
                                      holen=lambda schreiben: (_fp, 'test'), ww={}, schreiben=False)
    chk3('LIVE: Abluft 30 h ohne Aenderung, last_reported frisch -> Fehlbetrag 1,2 K gezaehlt', 'jetzt 1.20 K' in _q9[-1], _q9)
    _hm0, _gefragt = HAUS_MITTEL_EID, []; globals()['HAUS_MITTEL_EID'] = 'sensor.rolle_fehlt_haus_mittel_c'   # OHNE_ABLUFT_V1
    try:
        _an10, _me10, _q10 = hk_fenster_live(_ax2, _t2, _g2, _p2, lies=lambda p: (_gefragt.append(p), _lies(_st)(p))[1], holen=lambda schreiben: (_fp, 'test'), ww={}, schreiben=False)
    finally:
        globals()['HAUS_MITTEL_EID'] = _hm0
    chk3('LIVE: ohne Fuehler fuer die Haustemperatur keine Abfrage, Klartext statt HTTP 404, kein Fehlbetrag', _q10[-1].endswith('(jetzt 0.00 K: ohne Messung: %s)' % HAUS_MITTEL_OHNE)
         and not any('rolle_fehlt' in p for p in _gefragt) and 'RUECKFALL' not in ' . '.join(_q10), (_q10, _gefragt))
    _an5, _me5, _q5 = hk_fenster_live(_ax2, _t2, _g2, _p2, lies=_lies(_st), holen=lambda schreiben: (dict(_fp, slots=[[[0, 1440], None, None] for _ in range(7)]), 'heute'), ww={}, schreiben=False)
    _me5b, _ = haus_speicher([haus_stunde(t) for t in _t2], _p2, [1.0] * 48, 1.2)
    chk3('LIVE: heutige ETA (00-24 Heizen) -> keine Absenkung; Nachladen nur aus dem gemessenen Fehlbetrag 1,2 K', _an5 == [1.0] * 48 and _me5 == _me5b, (_q5, sum(_me5)))
    _alt_c, _alt_l = HK_F_CACHE, eta_lesen
    import tempfile as _tf, time as _tm
    _td = _tf.mkdtemp(); HK_F_CACHE = _td + '/eta.json'
    try:
        eta_lesen = lambda budget_s=None: {'stand': 'neu'}
        _r1 = eta_fenster_holen(schreiben=False)
        chk3('CACHE: ohne Zwischenstand, ETA lesbar, ohne Schreiben -> gelesen, keine Datei', _r1[0] == {'stand': 'neu'} and _r1[1].startswith('ETA gelesen') and not os.path.exists(HK_F_CACHE), _r1)
        _r2 = eta_fenster_holen(schreiben=True)
        chk3('CACHE: mit Schreiben -> Datei angelegt', _r2[0] == {'stand': 'neu'} and json.load(open(HK_F_CACHE)) == {'stand': 'neu'}, _r2)
        eta_lesen = lambda budget_s=None: {'stand': 'NOCHMAL'}
        _r3 = eta_fenster_holen(schreiben=True)
        chk3('CACHE: frisch -> Zwischenstand, ETA nicht gefragt', _r3[0] == {'stand': 'neu'} and _r3[1].startswith('Zwischenstand'), _r3)
        def _wirf(budget_s=None): raise RuntimeError('ETA zu langsam')
        eta_lesen = _wirf
        _r4 = eta_fenster_holen(schreiben=True, jetzt=_tm.time() + 5 * 3600)
        chk3('CACHE: 5 h alt, ETA unlesbar -> alter Zwischenstand mit Grund', _r4[0] == {'stand': 'neu'} and 'Zwischenstand 5 h' in _r4[1], _r4)
        _r5 = eta_fenster_holen(schreiben=True, jetzt=_tm.time() + 30 * 3600)
        chk3('CACHE: 30 h alt, ETA unlesbar -> ohne Fenster', _r5[0] is None and 'ohne Fenster' in _r5[1], _r5)
        eta_lesen = lambda budget_s=None: {'stand': 'LANGSAM', 'b': budget_s}
        _r6 = eta_fenster_holen(schreiben=True, jetzt=_tm.time() + 5 * 3600, budget=1.0)
        chk3('CACHE: 5 h alt, in der Kette nur 1 s Rest -> ETA nicht gefragt, alter Zwischenstand', _r6[0] == {'stand': 'neu'} and 'keine Zeit' in _r6[1], _r6)
        _r7 = eta_fenster_holen(schreiben=False, jetzt=_tm.time() + 5 * 3600, budget=7.5)
        chk3('CACHE: 5 h alt, 7,5 s Rest -> ETA mit diesem Budget gelesen', _r7[0] == {'stand': 'LANGSAM', 'b': 7.5}, _r7)
    finally:
        HK_F_CACHE, eta_lesen = _alt_c, _alt_l
        for _f in os.listdir(_td):
            os.remove(os.path.join(_td, _f))
        os.rmdir(_td)
    _req_alt = requests
    try:
        _xml = {'/120/10102/12113/0/0': 'Ein', '/120/10102/0/0/12126': 'Ein', '/120/10102/0/0/12107': '20', '/120/10102/0/0/12168': '19',
                '/120/10102/0/0/14052': 'Abschalten', '/120/10102/0/0/12097': '12,0', '/120/10102/0/0/12103': '26', '/120/10102/0/0/12104': '35', '/120/10102/0/0/12108': '40'}
        class _Rx:
            def __init__(s, sv, code=200):
                s.status_code = code
                s.content = ('<?xml version="1.0"?><eta version="1.0" xmlns="http://www.eta.co.at/rest/v1"><value uri="x" strValue="%s" unit="" decPlaces="0" scaleFactor="10" advTextOffset="0">0</value></eta>' % sv).encode()
        def _g(u, timeout=None):
            k = u.split('/user/var', 1)[1]
            if k in _xml:
                return _Rx(_xml[k])
            n = int(k.rsplit('/', 1)[1])
            return _Rx('05:00 - 22:00' if (n - 1082) % 4 == 0 else '00:00 - 00:00')
        requests = type('RQ', (), {'get': staticmethod(_g)})
        _pe = eta_lesen()
        chk3('ETA-XML: Werte und 7 x 3 Zeitfenster gelesen (Namensraum, Komma)', _pe['absenkung'] == 20.0 and _pe['hg_absenken'] == 12.0 and _pe['niedrig'] == 'Abschalten'
             and _pe['slots'][0] == [(300, 1320), None, None] and _pe['slots'][6] == [(300, 1320), None, None] and len(_pe['slots']) == 7, _pe)
        requests = type('RQ', (), {'get': staticmethod(lambda u, timeout=None: _Rx('x', 503))})
        try:
            eta_lesen(); _w = 'wirft nicht'
        except RuntimeError as _e:
            _w = str(_e)
        chk3('ETA-XML: HTTP 503 -> RuntimeError mit Grund', _w.startswith('ETA HTTP 503'), _w)
        _xml.update({'/120/10101/0/0/12126': 'Ein', '/120/10101/0/0/12107': '15', '/120/10101/0/0/12168': '17'})
        def _gng(u, timeout=None):
            if '/120/10101/12113/0/' in u:
                return _Rx('08:00 - 18:00')
            return _g(u, timeout)
        requests = type('RQ', (), {'get': staticmethod(_gng)})
        _pe = eta_lesen()
        chk3('NG_FENSTER_V1: ETA-XML NG-Teil (Auto Ein, 15 K, 17 C, 7 x 08:00-18:00), Haus unveraendert',
             _pe.get('ng') == {'ng_auto': 'Ein', 'ng_absenkung': 15.0, 'ng_aus_unter': 17.0, 'ng_slots': [(480, 1080)] * 7}
             and _pe['absenkung'] == 20.0 and 'ng_fehler' not in _pe, _pe)
        requests = type('RQ', (), {'get': staticmethod(lambda u, timeout=None: _Rx('x', 503) if '/120/10101/' in u else _gng(u, timeout))})
        _pe = eta_lesen()
        chk3('NG_FENSTER_V1: NG-Teil HTTP 503 -> Haus-Werte bleiben, ng_fehler mit Grund', 'ng' not in _pe and str(_pe.get('ng_fehler')).startswith('ETA HTTP 503')
             and _pe['absenkung'] == 20.0 and len(_pe['slots']) == 7, _pe)
    finally:
        requests = _req_alt
    # ---- b1510c: ABGAS_QUOTE_V1 und KETTE_OM_V1 -- die zwei Funktionen stehen hinter dem Netzteil; der Test greift sie
    #      aus der eigenen Datei (ast) und laesst sie mit Attrappen laufen (fragt nichts ab)
    import ast as _ast
    _q = open(os.path.abspath(__file__), encoding='utf-8').read()
    _fn = {n.name: n for n in _ast.parse(_q).body if isinstance(n, _ast.FunctionDef) and n.name in ('om_get', '_fs_abbrand_rest_h', 'abbrand_uhr', 'zahl', 'holz_brennt')}
    chk('b1510c/b0111e: om_get, _fs_abbrand_rest_h, abbrand_uhr, zahl, holz_brennt in der Datei', len(_fn) == 5)
    if len(_fn) == 5:
        class _R:
            def __init__(s, c): s.status_code, s.text = c, 'x'
        for _arg, _soll in ((['--publish', '--kette'], ((3, 5), 3)), (['--publish'], (60, 60))):
            _log = {'to': [], 'sl': []}

            def _get(u, timeout=None, _l=_log):
                _l['to'].append(timeout); return _R(503 if len(_l['to']) == 1 else 200)

            class _Zeit:
                @staticmethod
                def sleep(s, _l=_log): _l['sl'].append(s)
            _ns = {'ARGS': _arg, 'requests': type('M', (), {'get': staticmethod(_get)}), '__builtins__': __builtins__}
            exec(compile(_ast.Module(body=[_fn['om_get']], type_ignores=[]), 'om_get', 'exec'), _ns)
            _alt = sys.modules.get('time'); sys.modules['time'] = _Zeit
            try:
                _r = _ns['om_get']('http://om', 'OM-Test')
            finally:
                sys.modules['time'] = _alt
            chk('KETTE_OM_V1 %s: je Versuch %s s, Pause %s s, zweiter Versuch OK' % (' '.join(_arg), _soll[0], _soll[1]),
                _r.status_code == 200 and _log['to'] == [_soll[0], _soll[0]] and _log['sl'] == [_soll[1]])
        _pf = []

        def _ha(pfad):
            _pf.append(pfad)
            if '+' in pfad:
                raise RuntimeError('HTTP 400 (HA liest + als Leerzeichen)')
            _j = dt.datetime.now(dt.timezone.utc)
            return [[{'state': '40', 'last_changed': (_j - dt.timedelta(hours=2)).isoformat()},
                     {'state': '150', 'last_changed': (_j - dt.timedelta(hours=1)).isoformat()}]]
        _fs = type('FS', (), {'ABBRAND_DAUER_H': 4.0, 'ABGAS_AN_C': 80.0})
        _ns = {'ha': _ha, 'FS': _fs, 'FS_ABGAS': 'sensor.abgas', 'dt': dt, '__builtins__': __builtins__, 'ABBRAND_UHR': True, 'ABBRAND_REST_MIN_H': 0.25}
        exec(compile(_ast.Module(body=[_fn['_fs_abbrand_rest_h']], type_ignores=[]), 'abbrand', 'exec'), _ns)
        try:
            _rest = _ns['_fs_abbrand_rest_h']()
        except Exception as _ex:
            _rest = 'wirft %s' % _ex
        chk('ABGAS_QUOTE_V1: Abfrage ohne +, Zeiten gequotet (%%2B), Abbrand seit 2 h -> Rest 2 h (%s)' % _rest,
            len(_pf) == 1 and '+' not in _pf[0] and _pf[0].count('%2B') == 2 and isinstance(_rest, float) and abs(_rest - 2.0) < 0.01)
        # ABBRAND_UHR_V1 (b0111e): Boden ein Viertel, solange der Kessel laenger brennt als die Median-Dauer
        for _seit, _uhr, _soll, _nm in ((4.5, True, 0.25, 'seit 4,5 h (Dauer 4) -> Rest 0,25 h'), (None, True, 0.25, 'im ganzen Fenster heiss -> Rest 0,25 h'),
                                        (4.5, False, 0.0, 'Schalter aus: seit 4,5 h -> 0'), (None, False, 0.0, 'Schalter aus: im ganzen Fenster heiss -> 0'),
                                        (3.9, True, 0.25, 'seit 3,9 h (Dauer 4) -> Rest 0,1 h, Boden 0,25 h'), (1.0, True, 3.0, 'seit 1 h (Dauer 4) -> Rest 3 h')):
            def _ha2(pfad, _s=_seit):
                _j = dt.datetime.now(dt.timezone.utc)
                if _s is None:
                    return [[{'state': '150', 'last_changed': (_j - dt.timedelta(hours=7)).isoformat()}, {'state': '160', 'last_changed': (_j - dt.timedelta(hours=1)).isoformat()}]]
                return [[{'state': '40', 'last_changed': (_j - dt.timedelta(hours=_s)).isoformat()}, {'state': '150', 'last_changed': (_j - dt.timedelta(hours=_s - 0.1)).isoformat()}]]
            _ns2 = dict(_ns, ha=_ha2, ABBRAND_UHR=_uhr)
            exec(compile(_ast.Module(body=[_fn['_fs_abbrand_rest_h']], type_ignores=[]), 'abbrand', 'exec'), _ns2)
            _r2 = _ns2['_fs_abbrand_rest_h']()
            chk('ABBRAND_UHR_V1: %s (%.3f)' % (_nm, _r2), abs(_r2 - _soll) < 0.01)
        # KESSEL_V1: ohne Abgastemperatur sagt der Zustand des Kessels, ob es brennt; mit ihr zaehlt nur sie
        class _RF(Exception):
            pass

        def _kfall(abgas, melder, seit=2.0, reihe=None):
            def _ha3(pfad):
                _j = dt.datetime.now(dt.timezone.utc)
                x = 'gas' if 'sensor.abgas' in pfad else 'melder' if 'binary_sensor.brennt' in pfad else None
                w = abgas if x == 'gas' else melder
                if w is None:
                    raise RuntimeError('HTTP 404')
                if '/history/' not in pfad:
                    return {'state': str(w)}
                if reihe:
                    return [[{'state': s_, 'last_changed': (_j - dt.timedelta(hours=h_)).isoformat()} for h_, s_ in reihe]]
                kalt = '20' if x == 'gas' else 'off'
                return [[{'state': kalt, 'last_changed': (_j - dt.timedelta(hours=seit)).isoformat()}, {'state': str(w), 'last_changed': (_j - dt.timedelta(hours=seit - 0.1)).isoformat()}]]

            def _ent(k):
                if melder is None:
                    raise _RF(k)
                return 'binary_sensor.brennt'
            _n = dict(_ns, ha=_ha3, print=lambda *a: None, basis_anlage=type('B', (), {'ent': staticmethod(_ent)}))
            exec(compile(_ast.Module(body=[_fn[f_] for f_ in ('zahl', '_fs_abbrand_rest_h', 'holz_brennt')], type_ignores=[]), 'kessel', 'exec'), _n)
            b, r = _n['holz_brennt'](4.0)
            return b, round(r, 1)
        for _was, _a, _soll in (('Abgas 150 brennt', (150, None), (True, 2.0)), ('Abgas 30 brennt nicht, auch wenn der Zustand an sagt', (30, 'on'), (False, 0.0)), ('ohne Abgas, Zustand an', (None, 'on'), (True, 2.1)),
                                ('ohne Abgas, Zustand aus', (None, 'off'), (False, 0.0)), ('Abgas nicht verfuegbar, Zustand an', ('unavailable', 'on'), (True, 2.1)),
                                ('beides unbekannt', ('unknown', 'unavailable'), (None, 0.0)), ('beides fehlt', (None, None), (None, 0.0))):
            _ist = _kfall(*_a)
            chk('KESSEL_V1: %s (%s)' % (_was, _ist), _ist == _soll)
        for _was, _r3, _soll in (('abends angeheizt, vorher lange aus', [(8, 'off'), (1, 'on')], 3.0), ('Tuer kurz auf', [(8, 'off'), (3, 'on'), (0.1, 'off'), (0.05, 'on')], 1.0),
                                 ('nach einer Stunde Pause ein neuer Abbrand', [(8, 'off'), (3, 'on'), (2, 'off'), (1, 'on')], 3.0), ('ein Aussetzer zaehlt nicht', [(8, 'off'), (2, 'on'), (1.5, 'unavailable'), (0.5, 'on')], 2.0),
                                 ('aus, Aussetzer, an', [(8, 'off'), (2, 'unavailable'), (1, 'on')], 3.0), ('brennt laenger als das Fenster', [(8, 'on')], ABBRAND_REST_MIN_H), ('eben erst an', [(8, 'off')], 4.0), ('eben wieder an, Tuer war kurz auf', [(8, 'off'), (3, 'on'), (0.1, 'off')], 1.0), ('kein Verlauf', [(1, 'unknown')], ABBRAND_REST_MIN_H)):
            _ist = _kfall(None, 'on', reihe=_r3)
            chk('KESSEL_V1: Zustand, %s (%s)' % (_was, _ist), _ist == (True, round(_soll, 1)))
        _nsu = {'dt': dt, '__builtins__': __builtins__, 'ABBRAND_UHR': True}
        exec(compile(_ast.Module(body=[_fn['abbrand_uhr']], type_ignores=[]), 'abbrand_uhr', 'exec'), _nsu)
        _au = _nsu['abbrand_uhr']
        _j0 = dt.datetime(2026, 11, 1, 12, 36, tzinfo=dt.timezone.utc)
        _ach = [(dt.datetime(2026, 11, 1, 12, 0, tzinfo=dt.timezone.utc) + dt.timedelta(hours=k)).astimezone(dt.timezone(dt.timedelta(hours=1))).isoformat() for k in range(48)]
        _kern = [12.7 * max(0.0, min(1.0, 4.932 - k)) for k in range(48)]
        _r, _v = _au(_kern, True, 4.932, _ach, 12.7, jetzt=_j0)
        chk('ABBRAND_UHR_V1: Rest 4,932 h ab 13:36, Stunde 0 = 13:00 -> fuenf volle Stunden + 0,532 (Versatz 0,6 h)',
            _v == 0.6 and _r[:5] == [12.7] * 5 and abs(_r[5] - 6.756) < 0.002 and _r[6:] == [0.0] * 42 and abs(sum(_r) - 12.7 * 5.532) < 0.01)
        chk('ABBRAND_UHR_V1: Summe ab jetzt bleibt der Kern (Uhr-Reihe minus vergangene 0,6 h von Stunde 0)', abs(sum(_r) - 0.6 * 12.7 - sum(_kern)) < 0.01)
        _r, _v = _au(_kern, False, 4.932, _ach, 12.7, jetzt=_j0)
        chk('ABBRAND_UHR_V1: brennt nicht -> Kern-Reihe', _v is None and _r == [round(x, 3) for x in _kern])
        _r, _v = _au(_kern, True, 4.932, [x[:19] for x in _ach], 12.7, jetzt=_j0)
        chk('ABBRAND_UHR_V1: Achse ohne Offset -> Kern-Reihe', _v is None and _r == [round(x, 3) for x in _kern])
        _kd = list(_kern); _kd[2] = 5.0
        _r, _v = _au(_kd, True, 4.932, _ach, 12.7, jetzt=_j0)
        chk('ABBRAND_UHR_V1: Kern rechnet anders (Deckel) -> Kern-Reihe', _v is None and _r == [round(x, 3) for x in _kd])
        _r, _v = _au(_kern, True, 4.932, _ach, 12.7, jetzt=dt.datetime(2026, 11, 1, 11, 50, tzinfo=dt.timezone.utc))
        chk('ABBRAND_UHR_V1: jetzt vor Stunde 0 -> Versatz 0, Kern-Reihe', _v == 0.0 and _r == [round(x, 3) for x in _kern])
        _nsu['ABBRAND_UHR'] = False
        _r, _v = _au(_kern, True, 4.932, _ach, 12.7, jetzt=_j0)
        chk('ABBRAND_UHR_V1: Schalter aus -> Kern-Reihe', _v is None and _r == [round(x, 3) for x in _kern])
        chk('ABBRAND_UHR_V1: abbrand_kwh im Plan kommt aus abbrand_uhr (genau ein Aufruf, Ausgabe _ab_uhr)',
            _q.count("'abbrand" + "_kwh': _ab_uhr,") == 1 and _q.count('abbrand_uhr(' + 'fs_ohne[') == 1 and _q.count("'abbrand" + "_kwh': [round(") == 0)
    # ---- b0211w: WETTER_SPEICHER_V1 -- om_mit_speicher, wetter_merken, wetter_reicht_bis aus der eigenen Datei, mit Attrappen (fragt nichts ab, schreibt nur in ein Temp-Verzeichnis)
    import ast as _ast2, tempfile as _tf, shutil as _sh
    _q2 = open(os.path.abspath(__file__), encoding='utf-8').read()
    _fw = [n for n in _ast2.parse(_q2).body if isinstance(n, _ast2.FunctionDef) and n.name in ('om_mit_speicher', 'wetter_merken', 'wetter_reicht_bis', 'om_ort_grob', 'wetter_ort_grob')]
    chk('WETTER_SPEICHER_V1: om_mit_speicher, wetter_merken, wetter_reicht_bis in der Datei', len(_fw) == 5)
    chk('WETTER_SPEICHER_V1: der Hauptlauf holt ueber om_mit_speicher (Abruf + Rueckgriff), nicht mehr direkt ueber om_get; Proben nur ohne --publish',
        _q2.count('= om_mit_speicher(' + 'OM, holen=_om_holen)') == 2 and _q2.count("om = om_get(" + "OM, 'Open-Meteo')") == 0
        and _q2.count("raise SystemExit('ABBRUCH: --ohne-om nur ohne " + "--publish.')") == 1 and _q2.count("raise SystemExit('ABBRUCH: --om-luecke nur ohne " + "--publish.')") == 1)
    _i_for = _q2.find('    for _ow in (1, ' + '2):'); _i_mk = _q2.find("WETTER_INFO['wetter_grund'] = wetter_merken(" + 'OM, omj, ')
    chk('WETTER_SPEICHER_V1: gespeichert wird genau einmal, erst nach der Auswertung (Abdeckung, Stunde 0, Tagesmittel)',
        _q2.count('= wetter_merken(' + 'OM, omj, ') == 1 and 0 < _i_for < _i_mk and _q2.find("ghi = auf_achse(achse, G_Q", _i_for) < _i_mk and 0 < _q2.find("bedarf, tage = bedarf_vektor(PLAN_K", _i_for) < _i_mk)
    chk('WETTER_SPEICHER_V1: forecast_days aus WETTER_TAGE (7), 4 nur mit Schalter aus',
        _q2.count("'&timezone=%s&forecast_days=" + "%d'") == 1 and _q2.count("'&timezone=%s&forecast_days=" + "4'") == 0 and WETTER_TAGE == 7)
    chk('WETTER_SPEICHER_V1: keine alte Sonne -- Solarterm aus ab WETTER_SOLAR_MAX_H (24 h)',
        _q2.count("WETTER_INFO.get('wetter_alter_h', 0.0) > WETTER_" + "SOLAR_MAX_H:") == 1 and WETTER_SOLAR_MAX_H == 24.0)
    chk('WETTER_SPEICHER_V1: die Attribute gehen in ERGEBNIS', _q2.count('ERGEBNIS.update(' + 'WETTER_INFO)') == 1)
    if len(_fw) == 3:
        _dir = _tf.mkdtemp(prefix='wf_om_')
        _dat = os.path.join(_dir, 'om.json')
        _tz1 = dt.timezone(dt.timedelta(hours=1))
        _j0 = dt.datetime(2026, 11, 2, 15, 51, tzinfo=_tz1)
        _ant = {'utc_offset_seconds': 3600, 'hourly': {'time': ['2026-11-02T00:00', '2026-11-08T23:00'], 'temperature_2m': [5.0, 6.0]}}

        class _R2:
            def __init__(s, j): s._j = j
            def json(s):
                if isinstance(s._j, Exception):
                    raise s._j
                return s._j

        def _gut(u, was): return _R2(_ant)

        def _weg(u, was): raise SystemExit('ABBRUCH: Open-Meteo nach zwei Versuchen nicht nutzbar.')

        def _ns(an=True):
            _n = {'dt': dt, 'json': json, 'os': os, 'om_get': None, 'WETTER_SPEICHER': an, 'WETTER_DATEI': _dat, '__builtins__': __builtins__}
            exec(compile(_ast2.Module(body=_fw, type_ignores=[]), 'wetter', 'exec'), _n)
            return _n
        _n1 = _ns(); _f, _mk = _n1['om_mit_speicher'], _n1['wetter_merken']

        def _abbruch(fn, *a, **k):
            try:
                fn(*a, **k)
                return 'kein Abbruch'
            except SystemExit as _e:
                return 'SystemExit: ' + str(_e)
            except Exception as _e:
                return 'Absturz %s' % type(_e).__name__
        try:
            _a, _ab, _i = _f('http://om/7', holen=_gut, datei=_dat, jetzt=_j0)
            chk('WETTER_SPEICHER_V1: live -> Antwort, Abruf naiv, reicht bis Ende - 48 h (%s), schreibt selbst nichts' % _i['wetter_reicht_bis'],
                _a == _ant and _ab == dt.datetime(2026, 11, 2, 15, 51) and _i['wetter_quelle'] == 'live'
                and _i['wetter_reicht_bis'] == '2026-11-06T23:00+01:00' and not os.path.exists(_dat))
            _g = _mk('http://om/7', _ant, _i['wetter_stand'], datei=_dat)
            _s = json.load(open(_dat)) if os.path.exists(_dat) else {}
            chk('WETTER_SPEICHER_V1: wetter_merken speichert Abfrage, Antwort, Abruf atomar (keine Temp-Datei)',
                _g == '' and _s.get('url') == 'http://om/7' and _s.get('antwort') == _ant and _s.get('abruf') == '2026-11-02T15:51+01:00'
                and os.listdir(_dir) == ['om.json'])
            _j1 = _j0 + dt.timedelta(hours=26, minutes=30)
            _r = _f('http://om/7', holen=_weg, datei=_dat, jetzt=_j1) if os.path.exists(_dat) else (None, None, {})
            chk('WETTER_SPEICHER_V1: 503 -> gespeicherte Antwort, Abruf 15:51, 26,5 h alt, Grund steht drin',
                _r[0] == _ant and _r[1] == _j0.astimezone().replace(tzinfo=None) and _r[2].get('wetter_quelle') == 'Speicher'
                and _r[2].get('wetter_alter_h') == 26.5 and _r[2].get('wetter_stand') == '2026-11-02T15:51+01:00' and 'zwei Versuchen' in _r[2].get('wetter_grund', ''))
            for _h, _nm in ((lambda u, w: _R2(ValueError('kein JSON')), 'HTTP 200 mit kaputtem JSON'), (lambda u, w: _R2({'hourly': {}}), 'Antwort ohne Zeitachse')):
                _x = _abbruch(_f, 'http://om/7', holen=_h, datei=_dat, jetzt=_j1)
                _r = _f('http://om/7', holen=_h, datei=_dat, jetzt=_j1) if _x == 'kein Abbruch' else (None, None, {})
                chk('WETTER_SPEICHER_V1: %s -> gespeicherte Antwort' % _nm, _r[2].get('wetter_quelle') == 'Speicher' and _r[0] == _ant)
            for _u, _d, _nm, _w in (('http://om/ANDERS', _dat, 'fremde Abfrage', 'anderen Abfrage'), ('http://om/7', os.path.join(_dir, 'fehlt.json'), 'kein Speicher', 'kein Wetter-Speicher')):
                _x = _abbruch(_f, _u, holen=_weg, datei=_d, jetzt=_j1)
                chk('WETTER_SPEICHER_V1: %s -> ABBRUCH mit beiden Gruenden (%s)' % (_nm, _x[12:80]), _x.startswith('SystemExit: ABBRUCH: Open-Meteo') and _w in _x)
            _kd = os.path.join(_dir, 'kaputt.json')
            for _inh, _nm in (('null', 'null'), ('[1, 2]', 'Liste'), ('{"url": "http://om/7", "antwort": %s}' % json.dumps(_ant), 'ohne abruf'),
                              ('{"url": "http://om/7", "abruf": "2026-11-02T15:51", "antwort": %s}' % json.dumps(_ant), 'abruf ohne Zeitzone'),
                              ('{"url": "http://om/7", "abruf": "gestern", "antwort": %s}' % json.dumps(_ant), 'abruf unlesbar'),
                              ('{"url": "http://om/7", "abruf": "2026-11-09T00:00+01:00", "antwort": %s}' % json.dumps(_ant), 'abruf in der Zukunft'),
                              ('{"url": "http://om/7", "abruf": "2026-11-02T15:51+01:00", "antwort": {"hourly": {}}}', 'Antwort ohne Zeitachse'),
                              ('{"url": "http://om/7"', 'abgeschnitten')):
                open(_kd, 'w').write(_inh)
                _x = _abbruch(_f, 'http://om/7', holen=_weg, datei=_kd, jetzt=_j1)
                chk('WETTER_SPEICHER_V1: Speicher %s -> ABBRUCH-Zeile, kein Absturz (%s)' % (_nm, _x[-50:]), _x.startswith('SystemExit: ABBRUCH: Open-Meteo') and 'Wetter-Speicher' in _x)
            _n0 = _ns(an=False)
            _x = _abbruch(_n0['om_mit_speicher'], 'http://om/7', holen=_weg, datei=_dat, jetzt=_j1)
            _m0 = os.path.getmtime(_dat)
            _g0 = _n0['wetter_merken']('http://om/7', {'x': 1}, '2026-11-03T18:21+01:00', datei=_dat)
            chk('WETTER_SPEICHER_V1: Schalter aus -> Abbruch wie bisher, wetter_merken schreibt nichts',
                _x == 'SystemExit: ABBRUCH: Open-Meteo nach zwei Versuchen nicht nutzbar.' and _g0 == '' and os.path.getmtime(_dat) == _m0
                and json.load(open(_dat)).get('antwort') == _ant)
            _g = _mk('http://om/7', _ant, '2026-11-03T18:21+01:00', datei=os.path.join(_dir, 'gibtsnicht', 'om.json'))
            chk('WETTER_SPEICHER_V1: Speichern scheitert -> Grund zurueck, keine Temp-Datei', _g.startswith('Speichern fehlgeschlagen') and not os.path.exists(os.path.join(_dir, 'gibtsnicht')))
            chk('WETTER_SPEICHER_V1: reicht_bis ohne Versatz oder Zeitachse -> None', _n1['wetter_reicht_bis']({'hourly': {'time': ['2026-11-02T00:00']}}) is None and _n1['wetter_reicht_bis']({}) is None)
        except Exception as _e:
            chk('WETTER_SPEICHER_V1: Selbsttest ohne Absturz (%s: %s)' % (type(_e).__name__, _e), False)
        finally:
            _sh.rmtree(_dir, ignore_errors=True)
    # WF_OHNE_PUFFER_V1 (14.11.2026): der Zweig ohne Puffer -- reine Rechnung (die Laeufe prueft ein/claude/wf_ohne_puffer.py)
    _hz = [(dt.datetime(2026, 12, 28, 11, tzinfo=dt.timezone(dt.timedelta(hours=1))) + dt.timedelta(hours=i)).isoformat() for i in range(48)]   # HEIZPAUSE_V1
    _hr = heizpause_reihe([5.0] * 48, _hz, [['20:00', '03:00']])
    chk('HEIZPAUSE_V1: in der Pause nichts, die Summe des Tages bleibt, danach gleichmaessig mehr', sum(_hr[9:16]) == 0.0 and abs(sum(_hr) - 240.0) < 0.05 and len(set(_hr)) == 2 and abs(max(_hr) - 5.0 * 24 / 17) < 0.001)
    chk('HEIZPAUSE_V1: ohne Pause unveraendert, an warmen Tagen wird nichts nachgeholt', heizpause_reihe([5.0, 0.0] * 24, _hz, []) == [5.0, 0.0] * 24 and heizpause_reihe([0.0] * 48, _hz, [['20:00', '03:00']]) == [0.0] * 48
        and heizpause_reihe([5.0] * 13 + [0.0] * 35, _hz, [['20:00', '03:00']], [False] * 13 + [True] * 35)[13:] == [0.0] * 35)
    _hd = [0.0 if (11 + i) % 24 in (13, 14, 15) else 5.0 for i in range(48)]
    chk('HEIZPAUSE_V1: ist es nur mittags warm, geht nichts verloren', abs(sum(heizpause_reihe(_hd, _hz, [['20:00', '03:00']])) - sum(_hd)) < 0.05)
    chk('HEIZPAUSE_V1: kurze Pausen', all(abs(sum(heizpause_reihe([5.0] * 48, _hz, p)) - 240.0) < 0.1 for p in ([['20:30', '21:30']], [['20:30', '21:30'], ['02:30', '03:30']])))
    _hm = heizpause_reihe([5.0] * 48, _hz, [['20:30', '03:00'], ['11:00', '11:15']])
    chk('HEIZPAUSE_V1: mehrere Zeiten und halbe Stunden, die Summe bleibt', abs(sum(_hm) - 240.0) < 0.1 and 0 < _hm[9] < _hm[8] and 0 < _hm[0] < _hm[1] and _hm[10:16] == [0.0] * 6)
    try:
        heizpause_reihe([5.0] * 48, _hz, [['00:00', '12:00'], ['12:00', '00:00']]); _hl = False
    except ValueError:
        _hl = True
    chk('HEIZPAUSE_V1: den ganzen Tag gibt es nicht', _hl)
    chk('WF_OHNE_PUFFER_V1: Reihe = Verlust x (Normal - t), nie negativ', ohne_puffer_reihe([10.0, 25.0, -3.0], 0.25, 21.4) == [2.85, 0.0, 6.1])
    _bf0 = basis_anlage.pruefe   # BEFUND_WF_V1: der Abbruch-Zusatz ohne und mit Befund (pruefe gestellt, danach zurueck)
    try:
        basis_anlage.pruefe = lambda: []; _bf1 = _wf_befund()
        basis_anlage.pruefe = lambda: ['Ding haus: Kennwert verlust_kw_k = 371 -- eine Zahl von 0.01 bis 5 kW/K am Platz haus', 'zweiter']; _bf2 = _wf_befund()
    finally:
        basis_anlage.pruefe = _bf0
    chk('BEFUND_WF_V1: ohne Befund kein Zusatz (zeichengleich), mit Befund Zahl und erster Befund', _bf1 == '' and _bf2 == ' -- der Standort meldet 2 Befund(e) (pruefe), zuerst: Ding haus: Kennwert verlust_kw_k = 371 -- eine Zahl von 0.01 bis 5 kW/K am Platz haus')
    try:
        ohne_puffer_reihe([5.0, None], 0.25, 21.4); _op_l = False
    except ValueError:
        _op_l = True
    chk('WF_OHNE_PUFFER_V1: eine fehlende Stunde ist nie 0 (keine Reihe)', _op_l)
    _op_h = {'id': 't_haus', 'art': 'waermespeicher', 'platz': 'haus', 'kennwerte': {VERLUST_KENNWERT: 0.25}}
    chk('WF_OHNE_PUFFER_V1: Angabe des Standorts am Ding am Platz haus', verlust_angabe([_op_h])[0] == 0.25 and 'Angabe des Standorts' in verlust_angabe([_op_h])[1])
    chk('WF_OHNE_PUFFER_V1: ohne Kennwert, W/K statt kW/K oder Text keine Zahl (kein Code-Wert)',
        all(verlust_angabe([dict(_op_h, kennwerte=k_)])[0] is None for k_ in ({}, {VERLUST_KENNWERT: 371}, {VERLUST_KENNWERT: '0.25'})))
    # MELDEN_APP_V1 (e5512a): Weiche, Zugang, Riegel und die zwei Publish-Stellen (die Laeufe mit paho- und HTTP-Attrappe faehrt ein/claude/melden_gleich.py)
    global _SCHATTEN, _MELDET, creds
    chk('MELDEN_APP_V1: meldet nur mit ES_SCHATTEN=1 UND ES_MELDET=1 (ES_MELDET allein, 0, ja: nicht)',
        [meldet(u_) for u_ in ({}, {'ES_MELDET': '1'}, {'ES_SCHATTEN': '1'}, {'ES_SCHATTEN': '1', 'ES_MELDET': '1'},
                               {'ES_SCHATTEN': '1', 'ES_MELDET': 'ja'}, {'ES_SCHATTEN': '0', 'ES_MELDET': '1'})] == [False, False, False, True, False, False])
    chk('MELDEN_APP_V1: Zugang nur aus der Umgebung -- ohne MQTT_HOST oder MQTT_USER (auch leer) ein Grund, nie eine Vorgabe-Adresse',
        melden_fehlt({'MQTT_HOST': 'h', 'MQTT_USER': 'u'}) == '' and 'ohne MQTT_HOST in' in melden_fehlt({'MQTT_USER': 'u'})
        and 'ohne MQTT_USER in' in melden_fehlt({'MQTT_HOST': 'h', 'MQTT_USER': ' '}) and 'ohne MQTT_HOST und MQTT_USER in' in melden_fehlt({}))
    _m0 = (_SCHATTEN, _MELDET, requests); _gefragt = []; _er = {}; _zp = []
    class _Rq:
        @staticmethod
        def get(u_, timeout=None):
            _gefragt.append(u_)
            raise RuntimeError('ETA-Attrappe: nicht erreichbar')
    try:
        requests = _Rq
        for _s, _m in ((True, False), (True, True), (False, False)):
            _SCHATTEN, _MELDET = _s, _m; del _gefragt[:]
            try:
                eta_lesen(5.0); _er[(_s, _m)] = ('ohne Fehler', len(_gefragt))
            except Exception as _e:
                _er[(_s, _m)] = (str(_e), len(_gefragt))
        for _m, _u in ((False, {}), (True, {'MQTT_HOST': 'h', 'MQTT_USER': 'u'}), (True, {'MQTT_USER': 'u'})):
            _MELDET = _m
            try:
                melden_pruefen(_u); _zp.append('weiter')
            except SystemExit as _x:
                _zp.append(str(_x.code)[:40])
        _c0 = creds   # ETA_UMGEBUNG_V1: ohne Adresse keine Anfrage; die Adresse aus ~/.wp_env, wenn die Umgebung keine traegt
        try:
            _SCHATTEN, _MELDET = False, False; ETA_URL = ''; creds = lambda: {}; del _gefragt[:]
            try:
                eta_lesen(5.0); _eo = 'ohne Fehler'
            except Exception as _e:
                _eo = str(_e)
            _eo = (_eo, len(_gefragt)); creds = lambda: {'ETA_URL': ' http://192.0.2.27:80/ '}; del _gefragt[:]
            try:
                eta_lesen(5.0)
            except Exception:
                pass
            _ew = list(_gefragt)
        finally:
            creds, ETA_URL = _c0, _eta_alt
    finally:
        _SCHATTEN, _MELDET, requests = _m0
    chk('ETA_UMGEBUNG_V1: ohne ETA_URL (Umgebung und ~/.wp_env) keine Anfrage, Grund im Text; aus ~/.wp_env die Adresse ohne Leerraum und /',
        _eo == ('ETA: ohne ETA_URL (Umgebung oder ~/.wp_env) keine Adresse des Kessels', 0) and len(_ew) == 1 and _ew[0].startswith('http://192.0.2.27:80/user/var/'))
    chk('ETA_UMGEBUNG_V1: keine feste Adresse des Kessels im Code', 'ETA_URL = (os.environ.get(' in open(os.path.abspath(__file__), encoding='utf-8').read())
    import ast as _ast   # ETA_UMGEBUNG_V1: der Ausdruck der Modulzeile ETA_URL mit einer Attrappen-Umgebung
    _q = open(os.path.abspath(__file__), encoding='utf-8').read()
    _ez = [s_.value for s_ in _ast.parse(_q).body if isinstance(s_, _ast.Assign) and any(isinstance(z_, _ast.Name) and z_.id == 'ETA_URL' for z_ in s_.targets)]
    def _eta_aus(env_):
        class _Os: environ = env_
        return eval(compile(_ast.Expression(_ez[0]), 'ETA_URL', 'eval'), {'os': _Os})
    chk('ETA_UMGEBUNG_V1: Umgebung ETA_URL ohne Leerraum und / am Ende; fehlt sie, leer', len(_ez) == 1
        and _eta_aus({'ETA_URL': ' http://192.0.2.28:8080/ '}) == 'http://192.0.2.28:8080' and _eta_aus({}) == '' and _eta_aus({'ETA_URL': ''}) == '')
    from basis.publish import mqtt_ziele as _mz   # MQTT_HOST_AUS_HASS_V1
    chk('MQTT_HOST_AUS_HASS_V1: beide Verbindungen zum Broker ueber mqtt_host %s' % (_mz(_q),), _mz(_q) == (2, []))
    chk('MELDEN_APP_V1: Riegel in eta_lesen nur im Schatten ohne ES_MELDET (keine Anfrage); meldet die App, fragt sie die ETA wie der Rechner %s' % _er,
        _er[(True, False)] == ('Schatten: keine Anfrage an die ETA', 0) and _er[(True, True)] == _er[(False, False)] == ('ETA-Attrappe: nicht erreichbar', 1))
    chk('MELDEN_APP_V1: vor paho -- ohne ES_MELDET und mit Zugang weiter, meldend ohne MQTT_HOST ABBRUCH (rc 1) %s' % _zp,
        _zp == ['weiter', 'weiter', 'ABBRUCH: MELDEN_APP_V1: ES_MELDET ohne M'])
    _q = open(os.path.abspath(__file__), encoding='utf-8').read(); _g = 'melden_pruefen()   # MELDEN_APP_V1: meldet die App ohne Zugang -- ABBRUCH, nie die Vorgabe-Adresse'
    chk('MELDEN_APP_V1: beide Publish-Stellen -- Ablage nur ohne ES_MELDET, vor jedem Import von paho die Pruefung des Zugangs',
        _q.count('if _SCHATTEN and (not ' + '_MELDET or _UEBER_TOR):   # SCHATTEN_REST_V1: kein paho') == 2
        and all(_q.count(_i + _g + chr(10) + _i + 'import paho.mqtt.client as mqtt' + chr(10)) == 1 for _i in (' ' * 8, ' ' * 12)))
    selftest_angabe(chk)
    selftest_fuehler_tot(chk)
    selftest_heizlerner(chk)
    selftest_brenndauer(chk)
    print('SELFTEST %s' % ('BESTANDEN' if ok[0] else 'FEHLGESCHLAGEN'))
    sys.exit(0 if ok[0] else 1)



def selftest_fuehler_tot(chk):
    """WF_FUEHLER_TOT_V1: ein toter Aussen- oder Pufferfuehler wird ersetzt und genannt. Fragt nichts ab."""
    global HOME, ha, aussen_ist, WF_FUEHLER_TOT, _rolle
    chk('WF_FUEHLER_TOT: ein toter Pufferfuehler aus den uebrigen (Mitte: Mittel von oben und unten; oben, unten: die Mitte)', [puffer_ersatz(w_) for w_ in ([60.0, None, 40.0], [None, 50.0, 40.0], [60.0, 50.0, None], [60.0, None, None], [None, None, 40.0], [None] * 3)]
        == [[60.0, 50.0, 40.0], [50.0, 50.0, 40.0], [60.0, 50.0, 50.0], [60.0] * 3, [40.0] * 3, None])
    chk('WF_FUEHLER_TOT: oben tot -> der letzte echte Abstand (62 gegen 35), nach 3 h der halbe, nach 6 h keiner; faellt die Mitte, faellt oben mit',
        [puffer_ersatz([None, m_, 30.0], [62.0, 35.0, 30.0], h_)[0] for m_, h_ in ((35.0, 0.0), (35.0, 3.0), (35.0, 6.0), (35.0, 90.0), (33.0, 0.0))] == [62.0, 48.5, 35.0, 35.0, 60.0])
    chk('WF_FUEHLER_TOT: oben und Mitte tot, unten tot, Mitte tot -> dito; lebende Fuehler gelten immer', puffer_ersatz([None, None, 31.0], [60.0, 58.0, 35.0], 0.0) == [56.0, 54.0, 31.0]
        and puffer_ersatz([60.0, 58.0, None], [60.0, 58.0, 35.0], 0.0) == [60.0, 58.0, 35.0] and puffer_ersatz([60.0, None, 40.0], [60.0, 58.0, 40.0], 0.0) == [60.0, 58.0, 40.0])
    alt = ha, aussen_ist, WF_FUEHLER_TOT, list(FUEHLER_TOT), _rolle; Z = {'o': '60', 'm': '50', 'u': '40'}

    def _text(f, *a):
        try:
            return f(*a)
        except SystemExit as x:
            return 'SystemExit ' + str(x)
    try:
        def ha(pfad):
            z = Z[pfad.rsplit('/', 1)[-1]]
            if z is None:
                raise SystemExit('ABBRUCH: HTTP 404')
            return z if isinstance(z, dict) else {'state': z}

        def _rolle(k):
            return 'plan'
        Z['plan'] = None; del FUEHLER_TOT[:]
        chk('WF_FUEHLER_TOT: leben alle, gelten sie, kein Ausfall', puffer_lesen(['o', 'm', 'u'])[0] == [60.0, 50.0, 40.0] and puffer_lesen(['o', 'm', 'u'])[1]['t'] == [60.0, 50.0, 40.0] and not FUEHLER_TOT)
        erg = []
        for z in ('unavailable', None, 'Text', '-127', '0', '0.0'):
            del FUEHLER_TOT[:]; Z['u'] = z; erg.append((puffer_lesen(['o', 'm', 'u'])[0], list(FUEHLER_TOT)))
        chk('WF_FUEHLER_TOT: unten tot, weg, kein Wert, -127 oder 0 Grad -> die Mitte, der Ausfall mit Namen %s' % erg[:1], all(e == ([60.0, 50.0, 50.0], ['Pufferf\u00fchler unten liefert nichts, es gelten die \u00fcbrigen']) for e in erg))
        erg = []   # FUEHLER_ECHT_V1: 85 Grad ist ein Fehlerwert, den es auch wirklich gibt; unten, wo oben 60 ist, gibt es ihn nicht
        for o_, m_, u_ in (('60', '50', '85'), ('60', '50', '75'), ('60', '50', '75.1'), ('30', 'unavailable', '65'), ('unavailable', None, '65')):
            del FUEHLER_TOT[:]; Z.update(o=o_, m=m_, u=u_); erg.append((puffer_lesen(['o', 'm', 'u'])[0], len(FUEHLER_TOT), any('oben und unten vertauscht' in t_ for t_ in FUEHLER_TOT)))
        chk('FUEHLER_ECHT_V1: unten viel waermer als oben zaehlt nicht und wird genannt; bis 15 K und ohne Werte darueber gilt er %s' % erg,
            erg == [([60.0, 50.0, 50.0], 1, True), ([60.0, 50.0, 75.0], 0, False), ([60.0, 50.0, 50.0], 1, True), ([30.0, 30.0, 30.0], 2, True), ([65.0, 65.0, 65.0], 1, False)])
        Z.update(o='60', m='50', u='40')
        um = lambda h_: (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=h_)).isoformat(timespec='seconds'); erg = []
        for e_ in ({'um': um(0), 't': [62.0, 50.0, 40.0]}, {'um': um(3), 't': [62.0, 50.0, 40.0]}, {'um': um(-2), 't': [62.0, 50.0, 40.0]}, {'um': 'x', 't': [1]}, None):
            Z.update(o='unavailable', u='40', plan={'attributes': {'puffer_echt': e_}}); erg.append(puffer_lesen(['o', 'm', 'u']))
        chk('WF_FUEHLER_TOT: der eigene letzte Plan traegt die letzten echten Werte weiter; aus der Zukunft, kaputt oder ohne -> nur die uebrigen %s' % [e_[0][0] for e_ in erg],
            [round(e_[0][0]) for e_ in erg] == [62, 56, 50, 50, 50] and erg[1][1]['t'] == [62.0, 50.0, 40.0] and abs((dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(erg[1][1]['um'])).total_seconds() / 3600.0 - 3.0) < 0.1 and erg[2][1] is None)
        Z.update(o='unavailable', m=None, u='unavailable'); t = _text(puffer_lesen, ['o', 'm', 'u'])
        chk('WF_FUEHLER_TOT: alle tot -> ABBRUCH, nichts erfunden', str(t).startswith('SystemExit ABBRUCH'))
        import tempfile; alt_h = HOME; erg = []   # FUEHLER_STEHT_V1: was der Verteiler als haengend gemerkt hat, zaehlt nicht, solange es dieselbe Zahl zeigt
        with tempfile.TemporaryDirectory() as td_:
            HOME = td_; os.makedirs(os.path.join(td_, 'verteiler')); seit_ = dt.datetime(2027, 1, 1, 6, 30).timestamp()
            for st_, e_ in (({}, None), ({'u': 40.0}, None), ({'u': 40.0}, {'um': um(0), 't': [60.0, 50.0, 40.0]}), ({'u': 41.0}, None), ({'o': 60.0, 'm': 50.0, 'u': 40.0}, None)):
                del FUEHLER_TOT[:]; Z.update(o='60', m='50', u='40', plan={'attributes': {'puffer_echt': e_}}); open(os.path.join(td_, 'verteiler', 'puffer_bild.json'), 'w').write(json.dumps({'steht': {k_: [v_, seit_] for k_, v_ in st_.items()}}))
                t = _text(puffer_lesen, ['o', 'm', 'u']); erg.append((t[:58] if isinstance(t, str) else t[0], list(FUEHLER_TOT)))
        HOME = alt_h; Z['u'] = 'unavailable'; ein_ = ([60.0, 50.0, 50.0], ['Pufferf\u00fchler unten zeigt seit 01.01. 06:30 immer 40 \u00b0C, obwohl W\u00e4rme abflie\u00dft, er z\u00e4hlt nicht'])
        chk('FUEHLER_STEHT_V1: einer haengt -> er zaehlt nicht, auch nicht ueber den letzten Plan, und wird genannt; alle -> ABBRUCH; zeigt er etwas anderes, gilt er %s' % erg,
            erg == [([60.0, 50.0, 40.0], []), ein_, ein_, ([60.0, 50.0, 40.0], []), ('SystemExit ABBRUCH: o meldet immer nur 60 Grad C', [])])
        Z.update(o='60', m='50'); WF_FUEHLER_TOT = False; t = _text(puffer_lesen, ['o', 'm', 'u']); WF_FUEHLER_TOT = True
        chk('WF_FUEHLER_TOT: Schalter aus -> ABBRUCH wie vorher', str(t).startswith('SystemExit ABBRUCH'))
        erg = []
        for w in (3.0, SystemExit('ABBRUCH: x steht auf "unavailable"'), ValueError('x'), 85.0):
            del FUEHLER_TOT[:]

            def aussen_ist(w=w):
                if isinstance(w, BaseException):
                    raise w
                return w
            erg.append((aussen_geprueft(1.0), len(FUEHLER_TOT)))
        chk('WF_FUEHLER_TOT: draussen gilt der Fuehler; tot oder 85 Grad im Winter -> die Vorhersage, der Ausfall genannt %s' % erg, erg == [(3.0, 0), (1.0, 1), (1.0, 1), (1.0, 1)])
    finally:
        ha, aussen_ist, WF_FUEHLER_TOT = alt[:3]; FUEHLER_TOT[:] = alt[3]; _rolle = alt[4]


def selftest_angabe(chk):
    """WF_ANGABE_V1: Waermebedarf aus der Heizwaerme im Jahr, Heizgrenze, Solar und Regler eines fremden Standorts. Fragt nichts ab."""
    global basis_anlage, ha, _ohne, _rolle, _zugang
    H_ = lambda **kw: [{'platz': 'haus', 'id': 'h', 'kennwerte': kw}]
    v, t = verlust_angabe(H_(heizwaerme_kwh_jahr=21000))
    chk('WF_ANGABE: 21000 kWh im Jahr = 0,25 kW/K, Quelle genannt', abs(v - 0.25) < 1e-12 and '21000 kWh' in t)
    chk('WF_ANGABE: der Verlust je Kelvin geht der Heizwaerme vor', verlust_angabe(H_(heizwaerme_kwh_jahr=21000, verlust_kw_k=0.1))[0] == 0.1)
    chk('WF_ANGABE: Heizwaerme als Text, 0 oder unsinnig gross -> keine Zahl, der Grund genannt', all(verlust_angabe(H_(heizwaerme_kwh_jahr=x))[0] is None and 'ungueltig' in verlust_angabe(H_(heizwaerme_kwh_jahr=x))[1] for x in ('21000', 0, 1e7, True)))
    chk('WF_ANGABE: ohne beides keine Zahl', verlust_angabe(H_())[0] is None)
    chk('WF_ANGABE: was die Einrichtung annimmt (500 bis 500000 kWh), rechnet der Plan auch', abs(verlust_angabe(H_(heizwaerme_kwh_jahr=500))[0] - 500 / 84000.0) < 1e-12 and verlust_angabe(H_(heizwaerme_kwh_jahr=500000))[0] > 5.9 and verlust_angabe(H_(heizwaerme_kwh_jahr=499))[0] is None)
    ax = ['2026-04-01T%02d:00+02:00' % h for h in (22, 23)] + ['2026-04-02T00:00+02:00', '2026-04-03T00:00+02:00']
    w = warme_tage(ax, {'2026-04-01': 14.9, '2026-04-02': 15.0}, 15.0)
    chk('WF_ANGABE: Heizgrenze je Kalendertag, ohne Tagesmittel wird geheizt', w == [False, False, True, False])
    chk('WF_ANGABE: am warmen Tag kein Bedarf, am kalten wie ohne Heizgrenze', ohne_puffer_reihe([5.0] * 4, 0.2, 20.0, w) == [3.0, 3.0, 0.0, 3.0] and ohne_puffer_reihe([5.0] * 4, 0.2, 20.0) == [3.0] * 4)
    chk('WF_ANGABE: Neigung und Richtung in der Abfrage; ohne sie die des Referenzstandorts', '&tilt=30&azimuth=-90&' in om_url(52, 13, 'Europe/Berlin', 30, -90) and '&tilt=%d&azimuth=%d&' % (SOLAR_TILT, SOLAR_AZIMUT) in om_url(52, 13, 'Europe/Berlin'))
    vor = basis_anlage.HAUS_WUNSCH[0]
    chk('HAUS_WUNSCH: ohne Angabe die 20 Grad der Gradtagzahl, 1,5 Grad waermer gewuenscht 1,5 Grad mehr, kaelter weniger', [normal_wunsch(vor + x, 'Angabe des Standorts (Kennwert x)') for x in (0.0, 1.5, -2.0)] == [20.0, 21.5, 18.0])
    chk('HAUS_WUNSCH: ein gemessener Bedarf enthaelt die Raumtemperatur schon', normal_wunsch(vor + 2, 'der Messung an der Waermepumpe (x 0.2)') == normal_wunsch(vor + 2, 'der bestaetigten Messung (x 0.2)') == 20.0)
    chk('HAUS_WUNSCH: der Verbrauch im Jahr auch', normal_wunsch(vor - 2, verlust_angabe([{'platz': 'haus', 'id': 'h', 'kennwerte': {'heizwaerme_kwh_jahr': 21000}}])[1]) == 20.0)
    alt = basis_anlage, ha, _ohne, _rolle, _zugang
    try:
        A = {}; ov = ['puffer.inhalt_kwh']; bef = []; gefragt = []; antwort = {}

        class _B:
            def angabe(s, p, n, sonst=None): return A.get(n, sonst)
            def ohne_vorlage(s): return ov
            def pruefe(s): return bef
        basis_anlage = _B(); _ohne = lambda p: False; _rolle = lambda k: k; _zugang = lambda: None

        def ha(pfad):
            gefragt.append(pfad)
            if antwort.get('aus'):
                raise SystemExit('ABBRUCH: %s fuer %s' % (antwort['aus'], pfad))
            return {'state': '1'}
        chk('WF_ANGABE: Solar ohne Angabe -> Vorgabe, im Text genannt', solar_angabe()[:3] == (10.0, 45.0, 0.0) and 'bitte eintragen' in solar_angabe()[3])
        A.update(flaeche_m2=8.0, neigung_grad=30.0, richtung_grad=90.0)
        chk('WF_ANGABE: Solar nach Osten -> Azimut -90', solar_angabe()[:3] == (8.0, 30.0, -90.0) and 'Vorgabe' not in solar_angabe()[3])
        _ohne = lambda p: p == 'solarthermie'
        chk('WF_ANGABE: ohne Solarthermie keine', solar_angabe() is None)
        chk('WF_ANGABE: Regler da -> der Plan des Referenzstandorts', b2_regler_fehlen() is False and len(gefragt) == 3)
        antwort['aus'] = 'HTTP 404'
        chk('WF_ANGABE: Regler gibt es nicht (404), Standort erklaert -> aus Angaben', b2_regler_fehlen() is True)
        antwort['aus'] = 'HTTP 500'
        chk('WF_ANGABE: Regler tot (500) -> nie "fehlt"', b2_regler_fehlen() is False)
        antwort['aus'] = 'HTTP 404'; ov = []; del gefragt[:]
        chk('WF_ANGABE: Referenzstandort (nichts erklaert fehlend): keine Frage an HA, 404 bleibt ein Fehler', b2_regler_fehlen() is False and not gefragt)
        ov = ['puffer.inhalt_kwh']; bef = ['ein Befund']
        chk('WF_ANGABE: Standort mit Befund -> nie "fehlt"', b2_regler_fehlen() is False)
    finally:
        basis_anlage, ha, _ohne, _rolle, _zugang = alt


def selftest_brenndauer(chk):
    """BRENNDAUER_V1: Lernen und Lesen an einem Merkblatt im Wegwerf-Ordner (die ganzen Laeufe prueft ein/claude/brenndauer_gate.py). Fragt nichts ab."""
    import tempfile
    global HOME, FS, BRENNDAUER
    alt = HOME, globals().get('FS'), BRENNDAUER
    try:
        with tempfile.TemporaryDirectory() as heim:
            HOME = heim; FS = type('FS', (), {'ABBRAND_KWH_H': 12.7, 'ABBRAND_DAUER_H': 6.0}); p = os.path.join(heim, brenndauer.REL)
            brenn_lernen(None, 20.0, True)
            chk('BRENNDAUER_V1: sieht kein Fuehler das Feuer, entsteht keine Datei, es gilt die Vorgabe', not os.path.exists(p) and brenn_messung() == (6.0, 'Vorgabe', False))
            brenn_lernen(True, 20.0, False)
            chk('BRENNDAUER_V1: ein Trockenlauf schreibt nichts', not os.path.exists(p))
            brenn_lernen(False, 20.0, True); brenn_lernen(True, 20.0, True); l_ = brenndauer.lesen(heim).get('laeuft') or {}
            chk('BRENNDAUER_V1: mit --publish beginnt ein Feuer, schon das erste zaehlt', l_.get('start') == 20.0 and 'halb' not in l_)
            brenndauer.schreiben(heim, {'fassung': brenndauer.FASSUNG, 'feuer': [{'h': 3.0, 'kwh': 84.0}] * 3})
            chk('BRENNDAUER_V1: drei Feuer gemessen, die Messung geht der Angabe vor', brenn_messung(76.2, 0.0, 6.0) == (2.75, 'gemessen an 3 Feuern', True) and brenn_messung(60.0, 2.0, 5.0)[0] == 2.0)
            with open(os.path.join(heim, heizlerner.AUSNAHME_REL), 'w') as f:
                json.dump({'fassung': 'LERN_AUSNAHME_V1', 'werte': {'alles': {'aus': {'um': 'x'}}}}, f)
            chk('BRENNDAUER_V1: Lernen angehalten -> wieder die Angabe', brenn_messung(76.2, 0.0, 6.0) == (6.0, 'Angabe', False))
            w_ = [60.0, 50.0, 40.0]; chk('BRENNDAUER_V1: aus dem Ersatzwert eines toten Fuehlers wird nichts gelernt', (brenn_inhalt(9.0, w_, {'t': w_}), brenn_inhalt(9.0, [60.0, 50.0, 41.0], {'t': w_}), brenn_inhalt(9.0, w_, None)) == (9.0, None, None))
            vor = open(p).read(); brenn_lernen(True, 20.0, True)
            chk('BRENNDAUER_V1: Lernen angehalten -> das Merkblatt bleibt stehen', open(p).read() == vor)
            os.remove(os.path.join(heim, heizlerner.AUSNAHME_REL)); BRENNDAUER = False
            chk('BRENNDAUER_V1: Rueckweg -> wieder die Angabe, ohne sie 6 h', brenn_messung(76.2, 0.0, 5.0)[:2] == (5.0, 'Angabe') and brenn_messung(76.2)[0] == 6.0)
            BRENNDAUER = True; os.remove(p); os.mkdir(p)
            brenn_lernen(True, 20.0, True)
            chk('BRENNDAUER_V1: ein Fehler beim Schreiben kostet nie den Waermeplan', brenn_messung()[0] == 6.0)
    finally:
        HOME, FS, BRENNDAUER = alt


def selftest_heizlerner(chk):
    """HEIZ_LERNER_V1: der Weg vom Rohwert zum Plan in einem Wegwerf-Heim. Fragt nichts ab."""
    global basis_anlage, HOME, HEIZ_LERNER
    import csv, json, tempfile
    alt = basis_anlage, HOME, HEIZ_LERNER
    D = [{'id': 'h', 'platz': 'haus', 'kennwerte': {}}, {'id': 'w', 'platz': 'waermepumpe', 'kennwerte': {'cop': 4.0}}]

    class _B:
        def dinge(s): return D
        def standort(s): return {}
        def puffer_faktor(s): return 1.0
    jetzt = dt.datetime(2026, 12, 1, 8, 0); tag = lambda i: (jetzt.date() - dt.timedelta(days=i)).isoformat()
    om = {'hourly': {'time': ['%sT%02d:00' % (tag(0), h) for h in range(24)], 'temperature_2m': [3.0] * 24}}
    try:
        with tempfile.TemporaryDirectory() as heim:
            basis_anlage, HOME = _B(), heim
            r = heiz_lerner(0.2, 'Angabe', True, om, jetzt, False)
            chk('HEIZ_LERNER: erster Lauf ohne Messung -> die Angabe; ein Trockenlauf schreibt nichts', r[:2] == (0.2, 'Angabe') and r[2]['n'] == 0 and not os.listdir(heim))
            heiz_lerner(0.2, 'Angabe', True, om, jetzt, True)
            R = heizlerner.rahmen_lesen(heim)
            chk('HEIZ_LERNER: mit --publish liegt der Rahmen samt Temperatur von heute', R['temp'] == {tag(0): [3.0] * 24} and R['angabe'] == 0.2 and R['geschaetzt'] is True)
            R['temp'] = {tag(i): [2.0 + i % 7] * 24 for i in range(1, 31)}; heizlerner.rahmen_schreiben(heim, R); os.makedirs(os.path.join(heim, 'modell'))
            with open(os.path.join(heim, heizlerner.ROH_REL), 'w', newline='') as f:
                w = csv.DictWriter(f, heizlerner.KOPF_ROH); w.writeheader()
                for i in range(30, 0, -1):
                    w.writerow({'datum': tag(i), 'quelle': 'strom', 'menge_kwh': 0.3 * 24 * (18 - i % 7) / 4 * (1 + .03 * (i % 3 - 1)), 'stunden': 24, 'holz': 0, 'solar_min': 0})
            r = heiz_lerner(0.2, 'Angabe', True, om, jetzt, False)
            chk('HEIZ_LERNER: 30 Tage gemessen -> Vorschlag, der Plan rechnet ohne Ja weiter mit der Angabe', r[0] == 0.2 and 23000 <= r[2]['vorschlag_kwh_jahr'] <= 27000)
            with open(os.path.join(heim, heizlerner.AUSNAHME_REL), 'w') as f:
                json.dump({'fassung': 'LERN_AUSNAHME_V1', 'werte': {'heizbedarf': {'ja': {'wert': 0.3, 'bei': 0.2, 'um': tag(1)}}}}, f)   # so schreibt es der Motor (lernkarte.py)
            r = heiz_lerner(0.2, 'Angabe', True, om, jetzt, False)
            chk('HEIZ_LERNER: nach dem Ja plant er mit der Messung und sagt es', abs(r[0] - 0.3) < 0.01 and 'bestaetigten Messung' in r[1] and r[2]['angenommen'])
            HEIZ_LERNER = False
            chk('HEIZ_LERNER: Rueckweg -> allein die Angabe', heiz_lerner(0.2, 'Angabe', True, om, jetzt, True) == (0.2, 'Angabe', None))
            HEIZ_LERNER = True; D[1]['kennwerte'] = {'speicher': 'ww'}
            chk('HEIZ_LERNER: die Waermepumpe macht nur Warmwasser -> kein Lerner', heiz_lerner(0.2, 'Angabe', True, om, jetzt, True) == (0.2, 'Angabe', None))
            D[1]['kennwerte'] = None
            chk('HEIZ_LERNER: ein Fehler darin -> die Angabe, der Lauf geht weiter', heiz_lerner(0.2, 'Angabe', True, {'hourly': 5}, jetzt, True)[0] == 0.2)
    finally:
        basis_anlage, HOME, HEIZ_LERNER = alt


def selftest_wetter(chk):
    """WETTER_UEBERALL_V1: die Wetterzeile, rein; der alte Vorrat nach der neuen Abfrage; die Abfrage selbst"""
    J = dt.datetime(2026, 12, 25, 23, 30, tzinfo=dt.timezone.utc)   # 26.12. 00:30 Ortszeit: gestern faellt weg
    T = ['2026-12-25', '2026-12-26', '2026-12-27', '2026-12-28', '2026-12-29']
    om = {'daily': {'time': T, 'temperature_2m_max': [1.0, 10.44, 7.4, None, 0.0], 'temperature_2m_min': [0.0, 6.6, 3.2, None, -4.0], 'precipitation_sum': [0.0, 0.2, 12.0, 1.0, 3.0],
                    'precipitation_probability_max': [0, 3, 90, None, 70], 'weather_code': [0, 61, 65, None, 73]}}
    w = wetter_tafel(om, 'Europe/Berlin', J, 6.44, 'S').get('wetter') or {}
    t = w.get('tage') or [{}] * 3
    chk('WETTER_UEBERALL_V1: ab heute (Ortszeit), ein Tag ohne Werte fehlt, jetzt und Stand dabei', [x.get('tag') for x in t] == [T[1], T[2], T[4]] and w['jetzt_c'] == 6.4 and w['stand'] == 'S')
    chk('WETTER_UEBERALL_V1: 0,2 mm am ganzen Tag ist bewoelkt, 12 mm Starkregen, Schnee', [x['zustand'] for x in t] == ['cloudy', 'pouring', 'snowy'])
    chk('WETTER_UEBERALL_V1: Werte je Tag', t[0] == {'tag': T[1], 'zustand': 'cloudy', 'tmax': 10.4, 'tmin': 6.6, 'regen_mm': 0.2, 'regen_prob': 3})
    alt = {'daily': {'time': T, 'temperature_2m_mean': [1.0] * 5}}
    chk('WETTER_UEBERALL_V1: Antwort ohne die Tagesfelder, leer oder kaputt -> kein Feld, wirft nie', [wetter_tafel(x, 'Europe/Berlin', J, 1.0, 'S') for x in (alt, {}, None, {'daily': 5})] == [{}] * 4)
    chk('WETTER_UEBERALL_V1: unbekannter Code -> kein Wort, die Werte bleiben',
        wetter_tafel({'daily': {'time': [T[1]], 'temperature_2m_max': [5.0], 'weather_code': [42]}}, 'Europe/Berlin', J, None, 'S')['wetter']
        == {'jetzt_c': None, 'stand': 'S', 'tage': [{'tag': T[1], 'zustand': None, 'tmax': 5.0, 'tmin': None, 'regen_mm': None, 'regen_prob': None}]})
    u = om_url(52, 13, 'Europe/Berlin'); chk('WETTER_UEBERALL_V1: eine Abfrage mit den Tagesfeldern', u.count(WETTER_TAG_FELDER) == 1 and '&daily=temperature_2m_mean,' in u)
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'om.json'); jz = dt.datetime.now().astimezone()

        def tot(*a):
            raise SystemExit('weg')

        def geht(uu):
            json.dump({'version': 'WETTER_SPEICHER_V1', 'url': uu, 'abruf': jz.isoformat(), 'antwort': {'hourly': {'time': ['2026-12-26T00:00']}}}, open(f, 'w'))
            try:
                return om_mit_speicher(u, tot, f, jz)[2]['wetter_quelle']
            except SystemExit:
                return 'nein'
        chk('WETTER_UEBERALL_V1: der Vorrat von vor den Tagesfeldern traegt weiter, ein anderer Ort nie', [geht(x) for x in (u, u.replace(WETTER_TAG_FELDER, ''), u.replace('=52.00', '=53.00').replace(WETTER_TAG_FELDER, ''))]
            == ['Speicher', 'Speicher', 'nein'])


def selftest_weitblick(chk):
    """WEITBLICK_V1: Schneedecke und Folgetage, rein (keine Abfrage)."""
    _chk = chk
    chk = lambda n, b, i=None: _chk(n if b else '%s -- %s' % (n, str(i)[:200]), b)   # mit Befund im Namen, wenn es reisst
    D = lambda h: dt.datetime(2026, 12, 20, 0) + dt.timedelta(hours=h)
    st = [D(h) for h in range(48)]
    T0 = {k: -3.0 for k in st}; G0 = {k: 0.0 for k in st}; SF0 = {k: 0.0 for k in st}; SD0 = {k: 0.05 for k in st}
    f = schnee_decke(st, T0, G0, SF0, SD0)
    chk('WEITBLICK_V1: Schnee am Boden, Frost, keine Sonne -> bedeckt (0,1) die ganzen 48 h', set(f.values()) == {SCHNEE_REST})
    G1 = dict(G0); G1.update({D(h): 400.0 for h in (10, 11, 12)})
    f = schnee_decke(st, T0, G1, SF0, SD0)
    chk('WEITBLICK_V1: Sonne 400 W/m2 bei Frost -> frei nach 2 Stunden (8 Punkte >= 6), vorher bedeckt',
        f[D(9)] == SCHNEE_REST and f[D(10)] == SCHNEE_REST and f[D(11)] == 1.0 and f[D(30)] == 1.0)
    SF1 = dict(SF0); SF1[D(20)] = 2.0
    f = schnee_decke(st, T0, G1, SF1, SD0)
    chk('WEITBLICK_V1: Neuschnee 2 cm bei Frost am Abend -> wieder bedeckt bis zum Ende (keine Sonne mehr)', f[D(19)] == 1.0 and f[D(20)] == SCHNEE_REST and f[D(47)] == SCHNEE_REST)
    T2 = dict(T0); T2[D(21)] = 3.0
    SF2 = dict(SF1); SF2[D(21)] = 1.0
    f = schnee_decke(st, T2, G1, SF2, SD0)
    chk('WEITBLICK_V1: Schneefall bei +3 C bedeckt nicht neu (Regen/Matsch), die Decke von 20 Uhr taut 3 Punkte an', f[D(21)] == SCHNEE_REST)
    f = schnee_decke(st, T0, G0, SF0, SD0, start=False)
    chk('WEITBLICK_V1: Fassung h_frei: Start frei, ohne Neuschnee frei', set(f.values()) == {1.0})
    SD3 = {k: 0.0 for k in st}
    f = schnee_decke(st, T0, G0, SF0, SD3)
    chk('WEITBLICK_V1: ohne Schnee am Boden -> frei', set(f.values()) == {1.0})
    SD4 = dict(SD0); SD4.update({D(h): 0.0 for h in range(30, 48)})
    f = schnee_decke(st, T0, G0, SF0, SD4)
    chk('WEITBLICK_V1: Boden schneefrei -> Module frei, auch ohne Schmelzpunkte', f[D(29)] == SCHNEE_REST and f[D(30)] == 1.0)
    chk('WEITBLICK_V1: leere Stundenliste -> {}', schnee_decke([], {}, {}, {}, {}) == {})
    # weit_felder auf einer Attrappe der Antwort (Ortszeit, Versatz +1 h)
    zs = ['2026-12-20T%02d:00' % h for h in range(24)] + ['2026-12-21T%02d:00' % h for h in range(24)]
    om = {'utc_offset_seconds': 3600, 'hourly': {'time': zs, 'temperature_2m': [-2.0] * 48, 'global_tilted_irradiance': [0.0] * 48,
                                                    'snowfall': [0.0] * 30 + [1.0] + [0.0] * 17, 'snow_depth': [0.0] * 48}}
    J = dt.datetime(2026, 12, 20, 0, 30, tzinfo=dt.timezone(dt.timedelta(hours=1)))
    w = weit_felder(om, 'Europe/Berlin', {'2026-12-20': -2.0, '2026-12-21': 10.0, '2026-12-22': 2.0}, [10.0] * 4, [5.0] * 4, J)
    chk('WEITBLICK_V1: Folgetage = B2 x Verhaeltnis Plan/B2 (2,0), alle Tage der Antwort (%s)' % w.get('weit_status'),
        w['weit_tage']['2026-12-20']['bedarf_kwh'] == round(tagesbedarf(-2.0) * 2.0, 1) and w['weit_tage']['2026-12-21']['bedarf_kwh'] == round(tagesbedarf(10.0) * 2.0, 1)
        and set(w['weit_tage']) == {'2026-12-20', '2026-12-21', '2026-12-22'} and w['weit_status'].startswith('OK'))
    chk('WEITBLICK_V1: Neuschnee-Summe mit Stempel 06:00 (Vorstunde) -> bedeckt ab 5 Uhr, Boden 0 gibt frei erst nach 6 h (11 Uhr), der 20. fehlt, Start frei, knapp als Zeichen',
        set(w['weit_schnee']['h']) == {'2026-12-21'} and w['weit_schnee']['h']['2026-12-21'] == '1' * 5 + '0' * 6 + '1' * 13
        and w['weit_schnee']['h_frei'] == w['weit_schnee']['h'] and w['weit_schnee']['start'] == 'frei' and w['weit_schnee']['rest'] == SCHNEE_REST, w.get('weit_schnee'))
    omb = dict(om, hourly=dict(om['hourly'], snow_depth=[0.05] * 48, snowfall=[0.0] * 48))
    J2 = dt.datetime(2026, 12, 20, 10, 15, tzinfo=dt.timezone(dt.timedelta(hours=1)))
    wb = weit_felder(omb, 'Europe/Berlin', {'2026-12-20': -2.0}, [10.0], [10.0], J2)
    chk('WEITBLICK_V1: Schnee liegt, Frost, keine Sonne: h bedeckt ab 00:00, h_frei (jetzt gemessen frei) ohne Neuschnee leer',
        wb['weit_schnee']['h']['2026-12-20'] == '0' * 24 and wb['weit_schnee']['h_frei'] == {} and wb['weit_schnee']['start'] == 'bedeckt', wb.get('weit_schnee'))
    omu = {'utc_offset_seconds': 7200, 'hourly': {'time': ['2026-10-25T%02d:00' % h for h in range(24)], 'temperature_2m': [-2.0] * 24, 'global_tilted_irradiance': [0.0] * 24,
                                                     'snowfall': [0.0] * 11 + [1.0] + [0.0] * 12, 'snow_depth': [0.0] * 10 + [0.05] * 14}}
    wu = weit_felder(omu, 'Europe/Berlin', {}, [1.0], [1.0], dt.datetime(2026, 10, 25, 0, 5, tzinfo=dt.timezone.utc))
    chk('WEITBLICK_V1: Umstelltag (Antwort mit Sommerzeit-Versatz): Neuschnee-Stempel 11:00 -> Beginn 10:00 (+2) = 09:00 Ortszeit (+1) -- die Ortsstunde aus UTC, nicht die Uhrzeit',
        (wu.get('weit_schnee') or {}).get('h', {}).get('2026-10-25', '')[:10] == '1' * 9 + '0', wu)
    om2 = dict(om, hourly=dict(om['hourly'], snowfall=[0.0] * 48))
    w2 = weit_felder(om2, 'Europe/Berlin', {'2026-12-20': -2.0}, [10.0], [0.0], J)
    chk('WEITBLICK_V1: ohne Schnee weit_schnee {}, ohne B2-Bedarf Verhaeltnis 1', w2['weit_schnee'] == {} and w2['weit_tage']['2026-12-20']['bedarf_kwh'] == round(tagesbedarf(-2.0), 1))
    chk('WEITBLICK_V1: kaputte Antwort -> FEHLER, wirft nie', weit_felder(None, 'Europe/Berlin', {}, [], [], J).get('weit_status', '').startswith('FEHLER'))

def selftest_m12(chk):
    """M12_ZEIT_V1: Zeitachse. Attrappen im BELEGTEN Open-Meteo-Format (EIN Offset fuer
    die ganze Antwort, 24 h je Tag) und - fuer die Robustheit - in echter Ortszeit. Jeder
    Wert verraet seinen UTC-Zeitpunkt: eine verrutschte Zuordnung faellt als falscher
    Wert auf. Prueft beide Flag-Stellungen, egal wie sie oben in der Datei stehen."""
    global STRAHLUNG_VORSTUNDE, SOMMERZEIT_TAGE
    vorher = (STRAHLUNG_VORSTUNDE, SOMMERZEIT_TAGE)
    print('  -- M12_ZEIT_V1 (in der Datei: STRAHLUNG_VORSTUNDE=%s, SOMMERZEIT_TAGE=%s)'
          % vorher)
    try:
        from zoneinfo import ZoneInfo
        BER = ZoneInfo('Europe/Berlin')
    except Exception as ex:
        chk('M12 zoneinfo Europe/Berlin lesbar (%s)' % ex, False)
        return
    utc, TZN = dt.timezone.utc, 'Europe/Berlin'
    FELDER = ('temperature_2m', 'shortwave_radiation', 'global_tilted_irradiance')
    U0 = dt.datetime(2026, 1, 1, tzinfo=utc)

    def T(u):      # eindeutig ueber 500 h, immer unter der Heizgrenze
        return round(-5.0 + 0.01 * (int((u - U0).total_seconds()) // 3600 % 500), 2)

    def G(u):      # eindeutig
        return 1000.0 + int((u - U0).total_seconds()) // 3600

    def om(us, stempel, versatz_h):
        zeiten, tage = [stempel(u) for u in us], {}
        for z, u in zip(zeiten, us):
            tage.setdefault(z[:10], []).append(T(u))
        return {'utc_offset_seconds': versatz_h * 3600,
                'hourly': {'time': zeiten, 'temperature_2m': [T(u) for u in us],
                           'shortwave_radiation': [G(u) for u in us],
                           'global_tilted_irradiance': [G(u) + 5000.0 for u in us]},
                'daily': {'time': sorted(tage),
                          'temperature_2m_mean': [sum(tage[d]) / len(tage[d])
                                                  for d in sorted(tage)]}}

    def fest(tag, vh, n=96):
        """Belegtes Format: ab 00:00 im Offset des Abrufs, lueckenlos, 24 h je Tag."""
        v = dt.timedelta(hours=vh)
        a = dt.datetime.strptime(tag, '%Y-%m-%d').replace(tzinfo=utc) - v
        return om([a + i * STUNDE for i in range(n)],
                  lambda u: (u + v).strftime('%Y-%m-%dT%H:%M'), vh)

    def ortszeit(tag, vh, tage=4):
        """Gegenannahme: echte Ortszeit, Herbst 02:00 doppelt, Fruehjahr 02:00 fehlt."""
        a = dt.datetime.strptime(tag, '%Y-%m-%d').replace(tzinfo=BER).astimezone(utc)
        e = (dt.datetime.strptime(tag, '%Y-%m-%d')
             + dt.timedelta(days=tage)).replace(tzinfo=BER).astimezone(utc)
        return om([a + i * STUNDE for i in range(int((e - a).total_seconds()) // 3600)],
                  lambda u: u.astimezone(BER).strftime('%Y-%m-%dT%H:%M'), vh)

    def plan(start, n=48):
        """PLAN48-Achse wie '2026-10-25T02:00:00+01:00': echter Offset je Stunde."""
        us = [start + i * STUNDE for i in range(n)]
        return [u.astimezone(BER).isoformat() for u in us], us

    def kette(antwort, achse):
        """Der Live-Weg: om_felder -> plan_schluessel -> auf_achse -> bedarf_vektor."""
        q, v = om_felder(antwort, TZN, FELDER)
        pk = plan_schluessel(achse, v, TZN)
        w = [auf_achse(achse, q[f], f, pk) for f in FELDER]
        tq = dict(zip(antwort['daily']['time'], antwort['daily']['temperature_2m_mean']))
        return w + list(bedarf_vektor(pk, w[0], q['temperature_2m'], tq))

    def kette_alt(antwort, achse):
        """ORAKEL: die Fassung vor M12, eingefroren (alte Z104-116, 301-304, 727-774)."""
        hh, w = antwort.get('hourly', {}), []
        for f in FELDER:
            q = {naiv(t): v for t, v in zip(hh.get('time', []), hh.get(f, []))
                 if v is not None}
            fehlt = [naiv(i).strftime('%d.%m %H:%M') for i in achse if naiv(i) not in q]
            if fehlt:
                raise SystemExit('ABBRUCH: %s deckt %d der %d Planstunden nicht ab.\n'
                                 '  Erste fehlende: %s'
                                 % (f, len(fehlt), len(achse), fehlt[:5]))
            w.append([q[naiv(i)] for i in achse])
        TQ = {naiv(t): v for t, v in zip(hh.get('time', []), hh.get('temperature_2m', []))
              if v is not None}
        tq = dict(zip(antwort['daily']['time'], antwort['daily']['temperature_2m_mean']))
        std, sdt, bed, tage = {}, {}, [], {}
        for k, v in TQ.items():
            d = k.strftime('%Y-%m-%d')
            std[d] = std.get(d, 0) + 1
            sdt[d] = sdt.get(d, 0.0) + dt_gekappt(v)
        for iso, t in zip(achse, w[0]):
            d = naiv(iso).strftime('%Y-%m-%d')
            if tq.get(d) is None:
                raise SystemExit('ABBRUCH: kein Tagesmittel fuer %s.' % d)
            if std.get(d, 0) != 24:
                raise SystemExit('ABBRUCH: fuer %s liefert Open-Meteo %d statt 24 Stunden - '
                                 'die\n  Normierung des Tagesgangs waere dann falsch.'
                                 % (d, std.get(d, 0)))
            tage[d] = tq[d]
            bed.append(round(bedarf_stunde(t, tq[d], sdt[d]), 3))
        return w + [bed, tage]

    def lauf(f, antwort, achse):
        try:
            return ('ok', f(antwort, achse))
        except SystemExit as ex:
            return ('ABBRUCH', str(ex))

    try:
        STRAHLUNG_VORSTUNDE = SOMMERZEIT_TAGE = True
        # (1) Normaltag 06.10.2026 mit dem Review-Beleg: Stempel 11-16 Uhr = 371/457/502/
        #     495/441/351 W/m2, Sonnenmittag 12:54 MESZ.
        a1 = fest('2026-10-06', 2)
        beleg = {11: 371.0, 12: 457.0, 13: 502.0, 14: 495.0, 15: 441.0, 16: 351.0}
        for i, z in enumerate(a1['hourly']['time']):
            if z[:10] == '2026-10-06':
                a1['hourly']['shortwave_radiation'][i] = beleg.get(int(z[11:13]), 0.0)
        p1, u1 = plan(dt.datetime(2026, 10, 6, 6, tzinfo=utc))          # ab 08:00 MESZ
        r1 = kette(a1, p1)
        h1 = dict((iso[11:13], i) for i, iso in enumerate(p1) if iso[:10] == '2026-10-06')
        chk('M12 Strahlung: Stunde 12-13 traegt den Wert mit Stempel 13:00 (502 W/m2)',
            r1[1][h1['12']] == 502.0)
        chk('M12 Strahlung: 10..15 Uhr = 371/457/502/495/441/351, Maximum in 12-13 '
            '(Sonnenmittag 12:54)', [r1[1][h1[h]] for h in ('10', '11', '12', '13', '14', '15')]
            == [371.0, 457.0, 502.0, 495.0, 441.0, 351.0])
        chk('M12 Temperatur bleibt auf ihrem Stempel: 12:00 -> Stempel 12:00',
            r1[0][h1['12']] == T(u1[h1['12']]))
        chk('M12 GTI wandert wie GHI: 12:00 -> Stempel 13:00',
            r1[2][h1['12']] == G(u1[h1['12']] + STUNDE) + 5000.0)
        alt1 = kette_alt(a1, p1)
        chk('M12 Normaltag: Temperatur und Bedarf gleich, Strahlung genau 1 h frueher',
            r1[0] == alt1[0] and r1[3] == alt1[3] and r1[1][:-1] == alt1[1][1:]
            and r1[2][:-1] == alt1[2][1:])

        # (2) Horizontende: die letzte Stunde der Antwort hat keinen Nachfolger
        s1 = om_felder(a1, TZN, FELDER)[0]
        letzte = naiv(a1['hourly']['time'][-1])
        chk('M12 Horizontende: letzte Stunde bei der Strahlung leer, Temperatur da',
            letzte not in s1['shortwave_radiation']
            and letzte not in s1['global_tilted_irradiance'] and letzte in s1['temperature_2m'])
        p_rand = plan(dt.datetime(2026, 10, 7, 22, tzinfo=utc))[0]     # bis 09.10. 23:00
        r_rand = lauf(kette, a1, p_rand)
        chk('M12 Horizontende: auf_achse meldet die Stunde, statt einen Wert zu halten',
            r_rand[0] == 'ABBRUCH' and 'shortwave_radiation deckt 1 der 48' in r_rand[1]
            and '09.10 23:00' in r_rand[1])

        # (3) Umstellungstage im belegten Format (Abruf vor der Umstellung)
        faelle, TAGE = [], (
            ('Herbst 25.10.2026', '2026-10-24', 2, dt.datetime(2026, 10, 24, 18, tzinfo=utc),
             '2026-10-25', 25),
            ('Fruehjahr 28.03.2027', '2027-03-27', 1, dt.datetime(2027, 3, 27, 19, tzinfo=utc),
             '2027-03-28', 23))
        for name, tag, vh, start, lokal, n_lokal in TAGE:
            a = fest(tag, vh)
            p, us = plan(start)
            faelle.append((name + ' fest', a, p))
            r = lauf(kette, a, p)
            ok_ = r[0] == 'ok'
            ta, gh, gt, be, tg = r[1] if ok_ else ([], [], [], [], {})
            idx = [i for i, iso in enumerate(p) if iso[:10] == lokal]
            chk('M12 %s: %d Ortsstunden, kein Abbruch, keine ueberschrieben' % (name, n_lokal),
                ok_ and len(idx) == n_lokal and len(be) == 48
                and len(set(ta[i] for i in idx)) == n_lokal)
            chk('M12 %s: jede Planstunde traegt den Wert ihres Zeitpunkts' % name,
                ok_ and ta == [T(u) for u in us] and gh == [G(u + STUNDE) for u in us]
                and gt == [G(u + STUNDE) + 5000.0 for u in us])
            rahmen = [(u + dt.timedelta(hours=vh)).strftime('%Y-%m-%d') for u in us]
            s = sum(b for b, d in zip(be, rahmen) if d == lokal)
            chk('M12 %s: Tagessumme = Tagesbedarf, jede Stunde genau einmal' % name,
                ok_ and abs(s - tagesbedarf(tg.get(lokal, 99.0))) < 0.02)
            ralt = lauf(kette_alt, a, p)
            chk('M12 %s: Orakel (vor M12) zeigt den Befund - kein Abbruch, Stunden verrutscht'
                % name, ralt[0] == 'ok' and ralt[1][0] != [T(u) for u in us])
        p_h = faelle[0][2]
        chk('M12 Planachse ohne Offset: Ortszeit, die zweite 02:00 ist die zweite (fold=1)',
            plan_schluessel([x[:19] for x in p_h], dt.timedelta(hours=2), TZN)
            == plan_schluessel(p_h, dt.timedelta(hours=2), TZN))

        # (4) Robustheit: kaeme Open-Meteo doch in echter Ortszeit (Herbst 02:00 doppelt,
        #     Fruehjahr 02:00 fehlt) - zoneinfo liest es, nichts kollabiert, kein Abbruch.
        for name, tag, vh, start, lokal, n_lokal in TAGE:
            a = ortszeit(tag, vh)
            p, us = plan(start)
            faelle.append((name + ' Ortszeit', a, p))
            n_tag = sum(1 for z in a['hourly']['time'] if z[:10] == lokal)
            r = lauf(kette, a, p)
            chk('M12 Ortszeit-Format %s: %d Stempel am Tag, kein Abbruch, jede Stunde richtig'
                % (name, n_lokal), n_tag == n_lokal and r[0] == 'ok'
                and r[1][0] == [T(u) for u in us] and r[1][1] == [G(u + STUNDE) for u in us])
        ralt = lauf(kette_alt, faelle[-1][1], faelle[-1][2])
        chk('M12 Orakel: vor M12 bricht der 28.03. im Ortszeit-Format ab (Befund 4)',
            ralt[0] == 'ABBRUCH' and '23 statt 24' in ralt[1])
        # Weder fester Offset noch Ortszeit (Luecke ohne Umstellung): kein Rahmen, BEIDE
        # Seiten ueber die Uhrzeit wie vor M12 - Hinweis statt Abbruch, nichts gemischt.
        ax = fest('2026-10-24', 2)
        for f in ('time',) + FELDER:
            del ax['hourly'][f][90:92]          # 27.10. 18-19 Uhr, ausserhalb des Plans
        rx, rx_alt = lauf(kette, ax, p_h), lauf(kette_alt, ax, p_h)
        chk('M12 unbekannte Zeitachse (Herbst): kein Rahmen, Temperatur und Bedarf wie vor M12',
            om_felder(ax, TZN, FELDER)[1] is None and rx[0] == 'ok'
            and rx[1][0] == rx_alt[1][0] and rx[1][3] == rx_alt[1][3])

        # (5) Flags aus = Fassung vor M12, auf denselben Attrappen (der Rueckweg)
        STRAHLUNG_VORSTUNDE = SOMMERZEIT_TAGE = False
        for name, a, p in [('Normaltag', a1, p1), ('Horizontende', a1, p_rand)] + faelle:
            chk('M12 Flags aus = Fassung vor M12: %s' % name,
                lauf(kette, a, p) == lauf(kette_alt, a, p))
    finally:
        STRAHLUNG_VORSTUNDE, SOMMERZEIT_TAGE = vorher



# ---- Ab hier Netz ------------------------------------------------------------------
import requests


def creds():
    d = dict(os.environ)
    fp = HOME + '/.wp_env'
    if os.path.exists(fp):
        for raw in open(fp, encoding='utf-8', errors='replace'):
            line = raw.strip().lstrip(chr(0xFEFF))
            if not line or line.startswith('#') or '=' not in line:
                continue
            if line.startswith('export '):
                line = line[7:]
            k, v = line.split('=', 1)
            d.setdefault(k.strip(), v.strip().strip('"').strip("'").rstrip('\r'))
    return d


AUSSETZER = True   # AUSSETZER_V1 (24.12.2026): zweite Frage und letzter Zustand (hoechstens 20 min alt) vom Lesetor der App, basis/lesetor.py fest(). Rueckweg: False
HA_ALTER, HA_WEG = {}, [False]   # Pfad -> Alter in Sekunden, wo es der letzte Zustand war; HA antwortet gar nicht mehr


def ha_noch_da():
    """AUSSETZER_V1: vor dem Veroeffentlichen -- aus lauter fehlenden Werten wird kein Waermeplan"""
    if HA_WEG[0]:
        raise SystemExit('ABBRUCH: Home Assistant antwortet nicht. Nichts publiziert.')


def ha(pfad):
    if HA_WEG[0]:
        raise SystemExit('ABBRUCH: Home Assistant antwortet nicht (%s)' % pfad)
    r = requests.get(URL + pfad, headers=dict(H, **{'X-Lesetor-Letzt': '1200' if pfad.startswith('/api/states/') else '0'}) if AUSSETZER else H, timeout=30)
    k = (getattr(r, 'headers', None) or {}) if AUSSETZER else {}
    if k.get('X-Lesetor-Weg'):
        HA_WEG[0] = True
    if k.get('X-Lesetor-Alter-S'):
        HA_ALTER[pfad] = int(k['X-Lesetor-Alter-S'])
    if r.status_code != 200:
        raise SystemExit('ABBRUCH: HTTP %s fuer %s' % (r.status_code, pfad))
    return r.json()


def hk_f_budget(vergangen_s, kette):
    """HK_FENSTER_V1: Zeit fuer das Lesen der ETA [s]. In der Kette bis HK_F_KETTE_ENDE_S nach dem Start des Laufs, hoechstens
    HK_F_BUDGET_S; ausserhalb der Kette HK_F_BUDGET_S. Rein."""
    if not kette:
        return HK_F_BUDGET_S
    return round(max(0.0, min(HK_F_BUDGET_S, HK_F_KETTE_ENDE_S - vergangen_s)), 2)


def eta_lesen(budget_s=None):
    """HK_FENSTER_V1: Heizzeiten und Absenk-Werte des Haus-Heizkreises per REST (nur GET). -> dict; wirft bei Fehler/Zeit."""
    import time as _t, xml.etree.ElementTree as _ET
    if _SCHATTEN and not _MELDET:   # SCHATTEN_REST_V1 (Nacharbeit B3, Riegel): im Schatten nie eine Anfrage an das Geraet -- ohne frischen Zwischenstand (wert vom Rechner); MELDEN_APP_V1: nur ohne ES_MELDET -- meldet die App, fragt sie die ETA selbst
        raise RuntimeError('Schatten: keine Anfrage an die ETA')   # SCHATTEN_REST_V1: derselbe Weg wie 'Geraet nicht erreichbar', der Grund steht im Text
    eta_url = ETA_URL or str(creds().get('ETA_URL') or '').strip().rstrip('/')   # ETA_UMGEBUNG_V1: Umgebung, sonst ~/.wp_env
    if not eta_url:   # ETA_UMGEBUNG_V1: ohne Adresse keine Anfrage -- der Weg wie 'Geraet nicht erreichbar', der Grund steht im Text
        raise RuntimeError('ETA: ohne ETA_URL (Umgebung oder ~/.wp_env) keine Adresse des Kessels')   # ETA_UMGEBUNG_V1
    budget_s = HK_F_BUDGET_S if budget_s is None else budget_s
    t0 = _t.time(); to = (2, 3) if '--kette' in ARGS else (5, 10)
    def sv(uri):
        if _t.time() - t0 > budget_s:
            raise RuntimeError('ETA zu langsam (> %.0f s)' % budget_s)
        r = requests.get(eta_url + '/user/var' + uri, timeout=to)   # ETA_UMGEBUNG_V1
        if r.status_code != 200:
            raise RuntimeError('ETA HTTP %s fuer %s' % (r.status_code, uri))
        x = _ET.fromstring(r.content)
        for e in x.iter():
            if e.tag.split('}')[-1] == 'value':
                return e.get('strValue')
        raise RuntimeError('ETA ohne Wert fuer %s' % uri)
    par = {}
    for k, u in HK_F_URI:
        v = sv(u)
        par[k] = v if k in ('heizzeiten', 'auto', 'niedrig') else eta_zahl(v)
    par['slots'] = [[eta_slot(sv(HK_F_SLOT % n)) for n in tag] for tag in HK_F_TAGE]
    if NG_FENSTER:   # NG_FENSTER_V1: eigener Fehlerweg, das Haus-Fenster bleibt
        try:
            if _t.time() - t0 > budget_s - HK_F_MIN_S:
                raise RuntimeError('keine Zeit fuer den NG-Teil (%.1f s von %.0f s verbraucht)' % (_t.time() - t0, budget_s))
            ng = {}
            for k, u in NG_F_URI:
                v = sv(u)
                ng[k] = v if k == 'ng_auto' else eta_zahl(v)
            ng['ng_slots'] = [eta_slot(sv(NG_F_SLOT % n)) for n in NG_F_TAGE]
            par['ng'] = ng
        except Exception as e:
            par['ng_fehler'] = str(e)[:80]
    par['stand'] = dt.datetime.now().astimezone().isoformat(timespec='seconds')
    par['dauer_s'] = round(_t.time() - t0, 1)
    return par


def eta_fenster_holen(schreiben=False, jetzt=None, budget=None):
    """HK_FENSTER_V1: frischer Zwischenstand, sonst ETA lesen (bei schreiben: Zwischenstand sichern), sonst alter Zwischenstand
    bis HK_F_ALT_S. -> (par oder None, Grund)."""
    import time as _t
    budget = hk_f_budget(_t.time() - HK_F_T0, '--kette' in ARGS) if budget is None else budget
    jetzt = jetzt or _t.time()
    alt = None
    try:
        alt = json.load(open(HK_F_CACHE))
        a_s = jetzt - os.path.getmtime(HK_F_CACHE)
        if a_s <= HK_F_FRISCH_S:
            return alt, 'Zwischenstand %.0f min' % (a_s / 60.0)
    except Exception:
        alt = None; a_s = None
    try:
        if budget < HK_F_MIN_S:
            raise RuntimeError('keine Zeit im Lauf (%.1f s Rest)' % budget)
        par = eta_lesen(budget)
        if schreiben:
            tmp = HK_F_CACHE + '.tmp'
            with open(tmp, 'w') as f:
                json.dump(par, f)
            os.replace(tmp, HK_F_CACHE)
        return par, 'ETA gelesen (%.1f s)' % float(par.get('dauer_s', -1.0))
    except Exception as e:
        if alt is not None and a_s is not None and a_s <= HK_F_ALT_S:
            return alt, 'ETA unlesbar (%s), Zwischenstand %.0f h' % (str(e)[:40], a_s / 3600.0)
        return None, 'ETA unlesbar (%s), ohne Fenster' % str(e)[:60]


def hk_fenster_live(achse, t_korr, hk_g, hk_pumpe, lies=None, holen=None, ww=None, schreiben=None):
    """HK_FENSTER_V1 + HAUS_NACHLADEN_V1 im Lauf: was die ETA im Absenkbetrieb liefert und was das Haus danach nachholt.
    -> (Anteil je Stunde 0..1, Mehr je Stunde [kWh], Texte). Wirft nie: jeder Fehler -> Anteil = Pumpe, Mehr 0, 'RUECKFALL ...'."""
    lies = lies or ha; holen = holen or eta_fenster_holen
    anteil = [1.0 if p else 0.0 for p in hk_pumpe]; mehr = [0.0] * len(hk_pumpe); q = []
    if not (HK_FENSTER or HAUS_NACHLADEN):
        return anteil, mehr, ['aus']
    try:
        ww = _was_waere() if ww is None else ww
        if HK_FENSTER:
            fp, fpq = holen(schreiben=('--publish' in ARGS) if schreiben is None else schreiben)
            if ww.get('fenster'):
                fp = dict(fp or {}, **ww['fenster']); fpq = 'WAS-WAERE ' + ww['fenster_txt']
            if fp and str(fp.get('auto')) == 'Ein':   # HK_F_AUTO_V1 02.11.: 'Heizzeiten' ist ein Zustand (Ein im Zeitfenster, Aus ausserhalb, M0211A) -- es entscheidet die Auto-Taste
                try:
                    sp = float(lies('/api/states/' + HK_SCHIEBER_EID)['state'])
                except (Exception, SystemExit):
                    sp = 0.0
                anteil = hk_fenster_anteil(hk_g, hk_pumpe, hk_fenster_absenk(achse, fp['slots']), fp, sp)
                heute = fp['slots'][dt.datetime.fromisoformat(achse[0]).weekday()] or []
                q.append('Fenster %s: Absenkung %.0f K, aus unter %.0f C, Pumpe aus %s (%s)' % (
                    ' '.join('%02d:%02d-%02d:%02d' % (x[0] // 60, x[0] % 60, x[1] // 60, x[1] % 60) for x in heute if x) or 'keins',
                    fp['absenkung'], fp['aus_unter'], hk_fenster_text(achse, anteil, hk_pumpe), fpq))
            elif fp:
                q.append('ohne Fenster: Heizzeiten %s, Auto %s (%s)' % (fp.get('heizzeiten'), fp.get('auto'), fpq))
            else:
                q.append(fpq)
        d0, dq = 0.0, 'Nachladen aus'
        if HAUS_NACHLADEN:
            try:
                if HAUS_MITTEL_EID.startswith('sensor.rolle_fehlt_'):   # OHNE_ABLUFT_V1: vorher eine Abfrage ins Leere und 'ABBRUCH: HTTP 404 ...' im Text
                    raise LookupError(HAUS_MITTEL_OHNE)
                ms = lies('/api/states/' + HAUS_MITTEL_EID)
                _lu = ms.get('last_reported') or ms.get('last_updated')
                ma = ((dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(_lu.replace('Z', '+00:00'))).total_seconds() / 60.0
                      if _lu else None)
                ns_ = ww.get('normal') if ww.get('normal') is not None else lies('/api/states/' + HAUS_NORMAL_EID).get('state')
                d0, dq = haus_fehl_k(ms.get('state'), ma, ns_)
            except (Exception, SystemExit) as e:
                d0, dq = 0.0, 'ohne Messung: %s' % str(e)[:60]
        mehr, _d = haus_speicher([haus_stunde(t) for t in t_korr], hk_pumpe, anteil, d0)
        q.append('Nachladen %.1f kWh in 48 h (jetzt %.2f K: %s)' % (sum(mehr), d0, dq))
    except (Exception, SystemExit) as e:
        anteil = [1.0 if p else 0.0 for p in hk_pumpe]; mehr = [0.0] * len(hk_pumpe)
        q.append('RUECKFALL ohne Fenster/Nachladen: %s' % str(e)[:80])
    return anteil, mehr, q


OHNE_VORLAGE = []   # OHNE_VORLAGE_WF_V1: die Ersatzwerte dieses Laufs (Text); Referenzstandort: leer


def aussen_ist():   # OHNE_VORLAGE_WF_V1
    """Die gemessene Aussentemperatur der Stunde 0: die Vorlage aussen.ehrlich_c; fehlt sie erklaert (ohne_vorlage UND HTTP 404), die Rolle
    aussen.kessel_c direkt. Sonst der ABBRUCH von zahl() wie bisher."""
    try:
        return zahl(T_LIVE)
    except SystemExit as e:
        try:
            erklaert = 'HTTP 404' in str(e) and 'aussen.ehrlich_c' in basis_anlage.ohne_vorlage()
        except Exception:
            erklaert = False
        if not erklaert:
            raise
    v = zahl(HK_AUSSEN)
    if 'Aussentemperatur aus der Rolle aussen.kessel_c' not in OHNE_VORLAGE:   # N3 (Zweitpruefer e0112b): die Wetter-Wiederholung ruft aussen_ist() ein zweites Mal
        OHNE_VORLAGE.append('Aussentemperatur aus der Rolle aussen.kessel_c')
    print('ohne Vorlage: Aussentemperatur aus der Rolle aussen.kessel_c (%s)' % HK_AUSSEN)
    return v


# WF_FUEHLER_TOT_V1 (22.12.2026, Probe der Gesamtpruefung, Fund B10): faellt an einem Haus aus Angaben der Aussenfuehler oder ein Pufferfuehler aus, gab es gar keinen Plan, auch nicht fuer
# Akku und Auto; ein Haus, das diesen Fuehler nie hatte, wurde geplant. Jetzt gelten dieselben Ersatzwerte wie dort: draussen die Vorhersage (mit ihr rechnet der Plan ohnehin, der Fuehler
# prueft sie nur), im Puffer die uebrigen Fuehler und sechs Stunden lang ausklingend der letzte echte Abstand (Attribut puffer_echt). Der Ausfall steht im Attribut fuehler_tot, der Verteiler nennt ihn als AUSFALL. Tot sind alle Pufferfuehler: ABBRUCH wie bisher. Der Weg des
# Referenzstandorts (main mit den Reglern der Heizgerade) bleibt beim ABBRUCH. Rueckweg: WF_FUEHLER_TOT = False.
WF_FUEHLER_TOT = True
FUEHLER_TOT = []


def fuehler_tot(text):
    if text not in FUEHLER_TOT:
        FUEHLER_TOT.append(text)
    print('AUSFALL: ' + text)


def aussen_geprueft(t0):
    """WF_FUEHLER_TOT_V1: die gemessene Aussentemperatur fuer die Abnahme der Stunde 0; liefert der Fuehler nichts oder Unsinn, die Vorhersage t0."""
    try:
        t = aussen_ist()
        if not WF_FUEHLER_TOT or abs(t - t0) <= T0_TOLERANZ_K:
            return t
        fuehler_tot('Au\u00dfenf\u00fchler zeigt %.0f \u00b0C, es gilt die Vorhersage (%.0f \u00b0C)' % (t, t0))
    except (SystemExit, ValueError, TypeError) as e:
        if not WF_FUEHLER_TOT:
            raise
        fuehler_tot('Au\u00dfenf\u00fchler liefert nichts, es gilt die Vorhersage'); print('  Grund: %s' % str(e)[:160])
    return t0


PUFFER_ECHT_H = 6.0   # so lange zaehlt nach dem Ausfall eines Pufferfuehlers noch der letzte echte Abstand zu den uebrigen (linear ausklingend)


def puffer_ersatz(w, echt=None, alter_h=None):
    """WF_FUEHLER_TOT_V1: [oben, mitte, unten], None = tot -> dieselbe Liste ohne Luecken aus den uebrigen; None, wenn keiner lebt. echt = die letzten drei
    Werte, als alle lebten, alter_h ihr Alter: der letzte Abstand klingt ueber PUFFER_ECHT_H aus. Ohne ihn galt ein oben heisser Puffer nach dem Ausfall des oberen
    Fuehlers sofort als kalt, und die Waermepumpe lief aus dem Netz an (Zweitpruefer 22.12.). Rein."""
    def fuellen(o, m, u):
        if m is None:
            m = (o + u) / 2.0 if o is not None and u is not None else o if o is not None else u
        return [m if o is None else o, m, m if u is None else u]
    if all(x is None for x in w):
        return None
    r = fuellen(*w)
    if echt is None or alter_h is None or not 0.0 <= alter_h < PUFFER_ECHT_H:
        return r
    a = fuellen(*[None if x is None else y for x, y in zip(w, echt)])
    return [x if x is not None else y + (e - z) * (1.0 - alter_h / PUFFER_ECHT_H) for x, y, e, z in zip(w, r, echt, a)]


def puffer_echt_lesen():
    """WF_FUEHLER_TOT_V1: aus dem eigenen letzten Waermeplan (Attribut puffer_echt) -> ({'um', 't'}, Alter in Stunden) oder (None, None). Wirft nie."""
    try:
        e = ha('/api/states/' + _rolle('aus.waermeplan_48h'))['attributes']['puffer_echt']
        t = [float(x) for x in e['t']]; h = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(e['um'])).total_seconds() / 3600.0
        if len(t) == 3 and all(-20.0 < x < 120.0 for x in t) and h > -0.1:
            return {'um': e['um'], 't': t}, max(0.0, h)
    except (Exception, SystemExit):
        pass
    return None, None


WASSER_AB_C = 1.0   # NULL_AUSSETZER_V1 (28.12.2026): Wasser im Haus hat nie 0 Grad, so meldet sich ein ausgefallener Fuehler


PUFFER_TOT = []   # PUFFER_BILD_V1: welche der drei puffer_lesen zuletzt ersetzt hat


def fuehler_haengt(eid, c):
    """FUEHLER_STEHT_V1 -> seit wann dieser Pufferfuehler auf c haengt (Zeit in s), None: er lebt. Gemerkt hat es der Verteiler (puffer_bild), der die Waermemengen kennt. Wirft nie."""
    try:
        with open(os.path.join(HOME, 'verteiler', 'puffer_bild.json')) as fh: return PS.haengt_seit(json.load(fh), eid, c)
    except Exception: return None


def puffer_lesen(eids):
    """WF_FUEHLER_TOT_V1: die drei Pufferfuehler -> (Werte, puffer_echt fuer den Sensor); ein toter wird aus den uebrigen ersetzt und gemeldet, sind alle tot: ABBRUCH (zahl)."""
    w, fehler, haengt = [], None, []; del PUFFER_TOT[:]
    for e in eids:
        try:
            v = zahl(e)
            still = fuehler_haengt(e, v)   # FUEHLER_STEHT_V1
            if still is not None: haengt.append((('oben', 'Mitte', 'unten')[len(w)], v, still))
            w.append(v if WASSER_AB_C <= v < 120.0 and still is None else None)   # NULL_AUSSETZER_V1
            if w[-1] is None:
                fehler = fehler or SystemExit('ABBRUCH: %s meldet %s%.0f Grad C' % (e, 'immer nur ' if still is not None else '', v))
        except (SystemExit, ValueError, TypeError) as x:
            fehler = fehler or x; w.append(None)
    heiss = not basis_norm.unten_echt(w[2], w[:2])   # FUEHLER_ECHT_V1
    if heiss:
        fuehler_tot('Pufferf\u00fchler unten zeigt %.0f \u00b0C und damit viel mehr als oben, er z\u00e4hlt nicht. Sind oben und unten vertauscht?' % w[2])
        fehler = fehler or SystemExit('ABBRUCH: %s ist viel waermer als oben' % eids[2]); w[2] = None
    PUFFER_TOT.extend(n for n, v in zip(('oben', 'mitte', 'unten'), w) if v is None)   # PUFFER_BILD_V1
    if fehler is None:
        alt_ = max([HA_ALTER.get('/api/states/' + e, 0) for e in eids])   # AUSSETZER_V1: gemessen wurde der Abstand mit dem aeltesten der drei
        return w, {'um': (dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=alt_)).isoformat(timespec='seconds'), 't': w}
    echt, h = puffer_echt_lesen() if WF_FUEHLER_TOT and not haengt else (None, None)   # FUEHLER_STEHT_V1: der letzte Abstand enthielte die haengende Zahl
    r = puffer_ersatz(w, echt and echt['t'], h)
    if r is None or not WF_FUEHLER_TOT:
        raise fehler if isinstance(fehler, SystemExit) else SystemExit('ABBRUCH: Pufferfuehler unlesbar (%s)' % str(fehler)[:80])
    for n, v, seit in haengt:
        fuehler_tot('Pufferf\u00fchler %s zeigt seit %s immer %.0f \u00b0C, obwohl W\u00e4rme abflie\u00dft, er z\u00e4hlt nicht' % (n, dt.datetime.fromtimestamp(seit).strftime('%d.%m. %H:%M'), v))
    tot = [n for n, v in zip(('oben', 'Mitte', 'unten'), w) if v is None and not (heiss and n == 'unten') and n not in [x[0] for x in haengt]]
    if tot:
        fuehler_tot('Pufferf\u00fchler %s liefert nichts, es gelten die \u00fcbrigen' % ' und '.join(tot))
    return [round(x, 1) for x in r], echt


PUFFER_VON = []   # PUFFER_BILD_V1: die Sensoren zu puffer_fuehler, in derselben Reihe: steht dieser Plan, liest der Verteiler sie selbst


def puffer_fuehler(p_t, tot=()):
    """PUFFER_BILD_V1: alle Fuehler, die es am Puffer wirklich gibt -> [[Hoehe (0 = ganz oben, 1 = ganz unten), Grad C], ...] von oben nach unten. p_t = oben, Mitte, unten, wie puffer_lesen sie nannte;
    ein ersetzter (tot oder am Standort derselbe Sensor wie ein anderer) zaehlt nicht mit, die freiwilligen dazwischen kommen dazu. Die Hoehen: Angabe am Puffer oder gleichmaessig. Wirft nie; None: nicht zu sagen."""
    del PUFFER_VON[:]
    try:
        eid = {n: None for n in PS.HOEHE}; wert = dict(zip(('oben', 'mitte', 'unten'), p_t)); eid.update(zip(('oben', 'mitte', 'unten'), ETA_PUFFER))
        z = basis_anlage.standort().get('zuordnung') or {}
        wo = lambda n: n if z.get('puffer.%s_c' % n) else next((m for m in PS.HOEHE if z.get('puffer.%s_c' % m) == eid[n]), n)   # wo der Sensor wirklich sitzt
        nb, ges = {}, set()
        for n in ('oben', 'unten', 'mitte'):
            if eid[n] is not None and eid[n] not in ges and n not in tot and wert.get(n) is not None: ges.add(eid[n]); nb[wo(n)] = wert[n]
        for n in ('oben_mitte', 'mitte_unten'):
            if z.get('puffer.%s_c' % n):
                try:
                    v = zahl(z['puffer.%s_c' % n])
                    ob = [t for m, t in nb.items() if PS.HOEHE[m] < PS.HOEHE[n]]; un = [t for m, t in nb.items() if PS.HOEHE[m] > PS.HOEHE[n]]
                    if not WASSER_AB_C <= v < 120.0 or fuehler_haengt(z['puffer.%s_c' % n], v) is not None: continue
                    if basis_norm.unten_echt(v, ob) and basis_norm.unten_echt(max(un, default=None), [v]): eid[n], wert[n] = z['puffer.%s_c' % n], v
                    else: fuehler_tot('Einer der Pufferf\u00fchler misst wohl falsch: Der weitere F\u00fchler zwischen %s zeigt %.0f \u00b0C, das passt nicht zu den anderen. Er z\u00e4hlt nicht mit' % ('oben und Mitte' if n == 'oben_mitte' else 'Mitte und unten', v))
                except (SystemExit, ValueError, TypeError): pass
        F, da = [], set()
        for n in ('oben', 'unten', 'mitte', 'oben_mitte', 'mitte_unten'):   # derselbe Sensor fuer mehrere Hoehen: er sitzt dort, wo ihn der Standort eingetragen hat
            e = eid[n]; eigen = n if z.get('puffer.%s_c' % n) else next((m for m in PS.HOEHE if z.get('puffer.%s_c' % m) == e), n)
            if e is None or e in da or n in tot or wert.get(eigen, wert.get(n)) is None: continue
            h = basis_anlage.angabe('puffer', 'hoehe_%s_pct' % eigen); da.add(e); F.append((PS.HOEHE[eigen], None if h is None else 1.0 - h / 100.0, round(wert[n], 1), e))
        F.sort(key=lambda x: x[0]); F = sorted((round(h, 3), t, e) for h, (_v, _a, t, e) in zip(PS.hoehen([(x[0], x[1]) for x in F]), F))
        PUFFER_VON.extend(e for _h, _t, e in F); return [[h, t] for h, t, _e in F] or None
    except Exception as x:
        print('PUFFER_BILD_V1: Fuehler nicht zu ordnen (%s)' % str(x)[:120]); return None


def bestand_fuehler(p_t, F):
    """PUFFER_BILD_V1: Inhalt des Puffers in kWh am Referenz-Puffer: wie bestand_kwh; mit mehr als drei Fuehlern oder eingetragenen Hoehen zaehlt jeder fuer sein Stueck."""
    if F and (len(F) > 3 or any(basis_anlage.angabe('puffer', 'hoehe_%s_pct' % n) is not None for n in ('oben', 'oben_mitte', 'mitte', 'mitte_unten', 'unten'))):
        return 3.0 * KWH_JE_K * sum(a * max(0.0, t - PUFFER_BASIS) for a, (_h, t) in zip(PS.anteile([h for h, _t in F]), F))
    return bestand_kwh(p_t)


def zahl(eid):
    s = ha('/api/states/' + eid)['state']
    if s in ('unknown', 'unavailable', 'none', ''):
        raise SystemExit('ABBRUCH: %s steht auf "%s" - kein Ersatzwert wird geraten.' % (eid, s))
    return float(s)


# --- B2_QUELLE_V1 (08.09.2026): die Heizgerade kommt in JEDEM Modulpfad (Cron, Dry-Run, --winter)
#     aus den drei Helfern; die Festwerte oben tragen nur noch den --selftest, der nichts abfragt.
#     Unlesbar oder ausserhalb des Geltungsbereichs -> ABBRUCH ohne Publish (die Bauform dieser
#     Datei, wie beim PLAN48-Alter): kein Literal im Ausfall (Falle 19). Den Helfer selbst
#     meldet der Waechter (V16). Steht hier, weil der --winter-Zweig (Z330 ff.) die Gerade
#     VOR der Guete-Quelle aufruft -- gemessen am Syntaxbaum, patch_b2q.py.
def _b2_helfer(eid, lo, hi):
    try:
        v = float(ha('/api/states/' + eid)['state'])
    except (SystemExit, Exception) as e:
        raise SystemExit('ABBRUCH: B2-Schraube %s nicht lesbar (%s). Nichts publiziert.' % (eid, e))
    if not (lo <= v <= hi):
        raise SystemExit('ABBRUCH: B2-Schraube %s = %s ausserhalb %s..%s. Nichts publiziert.' % (eid, v, lo, hi))
    return v
def om_url(lat, lon, tz, neigung=None, azimut=None):
    """OM_URL_V1 (20.12.2026, Befund live seit 19.12. 21:37: mit WEITBLICK_V1 band das % nur an die letzten zwei Literale -> TypeError,
    kein Waermeplan, kein Plan): die Abfrage an Open-Meteo als EINE Zeichenkette, erst dann formatiert. --selftest baut sie mit
    WEITBLICK an und aus. Rueckweg: ein --zurueck mit dem Buendel."""
    felder = 'temperature_2m,shortwave_radiation,global_tilted_irradiance' + (',snowfall,snow_depth' if WEITBLICK else '')   # WEITBLICK_V1: Schnee aus demselben Abruf
    return ('https://api.open-meteo.com/v1/forecast?latitude=%.2f&longitude=%.2f'   # ORT_GRUND_V1: nach aussen nur auf rund einen Kilometer, wie basis/pv_ersatz.py
            '&hourly=%s'
            '&daily=temperature_2m_mean%s&tilt=%d&azimuth=%d'
            '&timezone=%s&forecast_days=%d'
            % (lat, lon, felder, WETTER_TAG_FELDER if WETTER_TAFEL else '', SOLAR_TILT if neigung is None else neigung, SOLAR_AZIMUT if azimut is None else azimut, tz.replace('/', '%2F'), WETTER_TAGE if WETTER_SPEICHER else 4))


def om_get(u, was='Open-Meteo'):
    """OM_RETRY_V5: DIE EINE Abrufstelle fuer Open-Meteo. Zwei Versuche mit
    60 s Abstand, jeder Fehlschlag nennt seinen Grund, danach harter Abbruch.

    Vorher gab es ZWEI Abrufe mit zwei eigenen Abbruechen: hier in om_holen
    (nur --winter, Aufrufer Zeile 316) und auf Modulebene (der LIVE-Pfad).
    MODUS_V4 hat den Retry in die falsche der beiden gebaut - byte-exakt
    gegriffen, aber ohne zu pruefen, wer sie aufruft. Divergenz 61."""
    import time as _zeit
    # KETTE_OM_V1 (15.10.2026, b1510c, Div. 297): in der Kette (takt.py, Zeitgrenze 25 s) je Versuch 3 s Verbindung + 5 s
    #   Lesen und 3 s Pause: 2 x 8 + 3 = 19 s, dazu der ganze uebrige Lauf (M1 f: Median 0,4 s, p95 1,2 s) < 25 s. Mit 60/60 s
    #   kam jeder Open-Meteo-Fehler als TIMEOUT an (13./14.10. drei Mal), der Plan blieb 15 min alt.
    #   Ausserhalb der Kette (Handlauf, --winter) unveraendert 60/60 s (OM_RETRY_V5).
    _to, _pause = ((3, 5), 3) if '--kette' in ARGS else (60, 60)
    for _versuch in (1, 2):
        try:
            r = requests.get(u, timeout=_to)
        except Exception as ex:
            print('  %s Versuch %d: nicht erreichbar (%s)' % (was, _versuch, ex))
        else:
            if r.status_code == 200:
                if _versuch > 1:
                    print('  %s Versuch %d: OK' % (was, _versuch))
                return r
            print('  %s Versuch %d: HTTP %s %s'
                  % (was, _versuch, r.status_code, r.text[:120]))
        if _versuch == 1:
            print('  ... %d s warten, dann ein zweiter Versuch (Divergenz 61)' % _pause)
            _zeit.sleep(_pause)
    raise SystemExit('ABBRUCH: %s nach zwei Versuchen nicht nutzbar.' % was)


def wetter_reicht_bis(j):
    """WETTER_SPEICHER_V1: bis zu welchem Laufbeginn deckt diese Antwort die 48 Planstunden (die Strahlung braucht den Stempel
    t+48, M12_ZEIT_V1) -> ISO mit Versatz, None ohne Zeitachse oder Versatz."""
    try:
        _z = (j.get('hourly') or {}).get('time') or []
        _v = dt.timezone(dt.timedelta(seconds=int(j.get('utc_offset_seconds'))))
        return (dt.datetime.fromisoformat(_z[-1]).replace(tzinfo=_v) - dt.timedelta(hours=48)).isoformat(timespec='minutes')
    except (TypeError, ValueError, IndexError, AttributeError):
        return None


def om_ort_grob(u):
    """ORT_GRUND_V1: eine Abfrage mit genauem Ort -> dieselbe mit zwei Nachkommastellen"""
    import re as _re   # der Selbsttest faehrt diese Funktion allein
    return _re.sub(r'(latitude|longitude)=(-?[0-9.]+)', lambda m: '%s=%.2f' % (m.group(1), float(m.group(2))), u)


def wetter_ort_grob(datei):
    """ORT_GRUND_V1: im Wetter-Speicher aelterer Fassungen steht die Abfrage mit genauem Ort, und die Datei geht in den Protokoll-Download. Sie bekommt die grobe
    Adresse; die Vorhersage und ihre Abrufzeit bleiben, sie gilt damit weiter, wenn Open-Meteo gerade ausfaellt. Wirft nie."""
    try:
        with open(datei) as f:
            s = json.load(f)
        g = om_ort_grob(s['url'])
        if g == s['url']:
            return
    except (OSError, ValueError, TypeError, KeyError):   # kein oder kaputter Speicher: das sagt om_mit_speicher
        return
    tmp = '%s.%d.tmp' % (datei, os.getpid())
    try:
        with open(tmp, 'w') as f:
            json.dump(dict(s, url=g), f)
        os.replace(tmp, datei)
    except OSError as ex:
        print('ORT_GRUND_V1: Wetter-Speicher nicht umgeschrieben (%s)' % ex)
        try:
            os.remove(tmp)
        except OSError:
            pass


def om_mit_speicher(u, holen=None, datei=None, jetzt=None):
    """WETTER_SPEICHER_V1: Open-Meteo ueber om_get. Scheitert der Abruf (SystemExit aus om_get, kaputtes JSON, keine
    Zeitachse), gilt die gespeicherte Antwort -- nur fuer genau dieselbe Abfrage (u). Kein, fremder oder kaputter Speicher
    -> SystemExit mit beiden Gruenden. Schreibt nur einen genauen Ort grob (wetter_ort_grob); die Antwort merkt sich wetter_merken, wenn sie die Planstunden deckt.
    -> (antwort, abruf naiv in Ortszeit, info-dict fuer den Sensor)."""
    holen = holen or om_get
    datei = datei or WETTER_DATEI
    jetzt = jetzt or dt.datetime.now().astimezone()
    wetter_ort_grob(datei)   # ORT_GRUND_V1
    try:
        j = holen(u, 'Open-Meteo').json()
        if not isinstance(j, dict) or not (j.get('hourly') or {}).get('time'):
            raise ValueError('Antwort ohne hourly.time')
    except (Exception, SystemExit) as ex:
        grund = str(ex).strip()[:160]
        if not WETTER_SPEICHER:
            raise
        try:
            with open(datei) as f:
                s = json.load(f)
        except (OSError, ValueError) as ex2:
            raise SystemExit('%s -- kein Wetter-Speicher (%s)' % (grund, str(ex2)[:80]))
        try:
            if not isinstance(s, dict):
                raise ValueError('kein Objekt')
            if s.get('url') not in (u, u.replace(WETTER_TAG_FELDER, '')):   # WETTER_UEBERALL_V1: ein Vorrat von vor den Tagesfeldern traegt weiter, nur ohne Wetterzeile
                raise SystemExit('%s -- der Wetter-Speicher gehoert zu einer anderen Abfrage' % grund)
            a = s.get('antwort')
            ab = dt.datetime.fromisoformat(s['abruf'])
            if not isinstance(a, dict) or not (a.get('hourly') or {}).get('time') or ab.tzinfo is None:
                raise ValueError('Antwort oder Abrufzeit unbrauchbar')
            alter_h = (jetzt - ab).total_seconds() / 3600.0
            if alter_h < -0.1:
                raise ValueError('Abrufzeit %s liegt in der Zukunft' % s['abruf'])
        except SystemExit:
            raise
        except Exception as ex3:
            raise SystemExit('%s -- der Wetter-Speicher ist kaputt (%s: %s)' % (grund, type(ex3).__name__, str(ex3)[:80]))
        print('WETTER_SPEICHER_V1: Open-Meteo nicht nutzbar -- rechne mit der gespeicherten Vorhersage von %s (%.1f h alt)'
              % (ab.strftime('%d.%m. %H:%M'), alter_h))
        return a, ab.astimezone().replace(tzinfo=None), {
            'wetter_quelle': 'Speicher', 'wetter_stand': ab.isoformat(timespec='minutes'), 'wetter_alter_h': round(max(alter_h, 0.0), 1),
            'wetter_reicht_bis': wetter_reicht_bis(a), 'wetter_solar': 'ja', 'wetter_grund': grund}
    return j, jetzt.replace(tzinfo=None), {'wetter_quelle': 'live', 'wetter_stand': jetzt.isoformat(timespec='minutes'), 'wetter_alter_h': 0.0,
                                           'wetter_reicht_bis': wetter_reicht_bis(j), 'wetter_solar': 'ja', 'wetter_grund': ''}


def wetter_merken(u, j, stand, datei=None):
    """WETTER_SPEICHER_V1: eine Antwort, die die Planstunden abgedeckt hat, atomar speichern (Temp-Datei je Prozess).
    -> '' oder der Grund, warum es nicht ging (der Lauf rechnet trotzdem weiter)."""
    datei = datei or WETTER_DATEI
    if not WETTER_SPEICHER:
        return ''
    tmp = '%s.%d.tmp' % (datei, os.getpid())
    try:
        with open(tmp, 'w') as f:
            json.dump({'version': 'WETTER_SPEICHER_V1', 'url': u, 'abruf': stand, 'antwort': j}, f)
        os.replace(tmp, datei)
        return ''
    except (OSError, TypeError, ValueError) as ex:
        print('WETTER_SPEICHER_V1: Speichern fehlgeschlagen (%s) -- der Lauf rechnet live weiter' % ex)
        try:
            os.remove(tmp)
        except OSError:
            pass
        return 'Speichern fehlgeschlagen: %s' % str(ex)[:80]


def om_holen(basis, lat, lon, tz, extra):
    u = ('%s?latitude=%.2f&longitude=%.2f&hourly=temperature_2m,shortwave_radiation'   # ORT_GRUND_V1
         '&daily=temperature_2m_mean&timezone=%s&%s'
         % (basis, lat, lon, tz.replace('/', '%2F'), extra))
    # OM_RETRY_V5: der Retry lebt jetzt in om_get - eine Stelle, nicht zwei.
    r = om_get(u, 'Open-Meteo Archiv')
    j = r.json()
    d = j.get('daily', {})
    # M12_ZEIT_V1: dieselbe Stelle wie im Live-Pfad (om_felder). Das Archiv stempelt
    # ebenfalls mit EINEM Offset - dem beim Abruf, nicht dem des Fensters: ein Januar-
    # fenster, im Sommer abgefragt, kommt in UTC+2. Der Versatz geht als viertes Feld
    # mit hinaus, damit die Influx-Reihen in denselben Rahmen kommen.
    q, versatz = om_felder(j, tz, ('temperature_2m', 'shortwave_radiation'))
    return (q['temperature_2m'], q['shortwave_radiation'],
            {a: b for a, b in zip(d.get('time', []), d.get('temperature_2m_mean', []))
             if b is not None},
            versatz)


def tagesnormierung(T_Q):
    """Je Kalendertag: Stundenzahl und Summe der gekappten dT ueber ALLE 24 Stunden."""
    std, sdt = {}, {}
    for k, v in T_Q.items():
        d = k.strftime('%Y-%m-%d')
        std[d] = std.get(d, 0) + 1
        sdt[d] = sdt.get(d, 0.0) + dt_gekappt(v)
    return std, sdt


def bedarfstabelle(T_Q):
    """{datetime: Grad C} -> {tag: (mittel, summe, nacht_kwh_h, mittag_kwh_h)}.
    Das Tagesmittel wird aus den 24 Stundenwerten DERSELBEN Quelle gebildet - nur so
    sind zwei Temperaturquellen ueberhaupt vergleichbar. Unvollstaendige Tage fallen raus."""
    std, sdt = tagesnormierung(T_Q)
    aus = {}
    for d in sorted(std):
        if std[d] != 24:
            continue
        temps = {k.hour: v for k, v in T_Q.items() if k.strftime('%Y-%m-%d') == d}
        tm = sum(temps.values()) / 24.0
        w = {h: bedarf_stunde(t, tm, sdt[d]) for h, t in temps.items()}
        aus[d] = (tm, sum(w.values()),
                  sum(w[h] for h in range(0, 7)) / 7.0,
                  sum(w[h] for h in range(11, 16)) / 5.0)
    return aus


def _fs_iso(t):
    return t.isoformat(timespec='minutes') if t is not None else None


def _fs_abbrand_rest_h(dauer_h=None, melder=None):
    """Wie lange brennt der Kessel schon? Aus der History, nicht geraten.
    Nur der LAUFENDE Abbrand wird fortgeschrieben, und nie laenger als die
    Median-Dauer. REST-History immer MIT end_time (L38).
    melder (KESSEL_V1): der an/aus-Zustand des Kessels statt der Abgastemperatur. Er schreibt nur bei einem Wechsel, darum zaehlt der Beginn von 'on', nicht das
    letzte 'off'; kurz aus (Tuer auf zum Nachlegen, unter einer halben Stunde) ist derselbe Abbrand."""
    jetzt = dt.datetime.now(dt.timezone.utc)
    dauer_h = FS.ABBRAND_DAUER_H if dauer_h is None else dauer_h   # WF_ANGABE_V1: Kennwert brenn_h des Kessels
    start = jetzt - dt.timedelta(hours=dauer_h * 2.0)
    # ABGAS_QUOTE_V1 (15.10.2026, b1510c, Div. 299): beide Zeiten gequotet wie Z. 1421/1477 -- unquotiert liest HA das '+'
    #   in '+00:00' als Leerzeichen und antwortet 400 (M1 d 15.10.: unquotiert 400 / 0 Punkte, gequotet 200 / 40 Punkte);
    #   bis hierher war der Abbrand im Plan deshalb immer 0.
    import urllib.parse as _upa
    reihe = ha('/api/history/period/%s?filter_entity_id=%s&end_time=%s'
               % (_upa.quote(start.isoformat()), melder or FS_ABGAS, _upa.quote(jetzt.isoformat())))
    pkte = reihe[0] if reihe else []
    letzte_kalt = aus_ = None
    zeit = lambda s: dt.datetime.fromisoformat(str(s).replace('Z', '+00:00'))
    for p_ in pkte:
        if melder:
            t_ = p_.get('last_changed') or p_.get('last_updated')
            if p_.get('state') == 'off':
                aus_ = aus_ or t_
            elif p_.get('state') == 'on' and t_:
                if letzte_kalt is None or aus_ and (zeit(t_) - zeit(aus_)).total_seconds() >= 1800.0:
                    letzte_kalt = t_
                aus_ = None
            continue
        try:
            v = float(p_['state'])
        except (KeyError, TypeError, ValueError):
            continue
        if v < FS.ABGAS_AN_C:
            letzte_kalt = p_.get('last_changed') or p_.get('last_updated')
    boden = ABBRAND_REST_MIN_H if ABBRAND_UHR else 0.0   # ABBRAND_UHR_V1: brennt er laenger als die Median-Dauer, bleibt ein Viertel
    if melder and aus_ and (letzte_kalt is None or (jetzt - zeit(aus_)).total_seconds() >= 1800.0):
        return dauer_h      # eben angegangen, der Verlauf weiss es noch nicht
    if not letzte_kalt:
        return boden        # brennt laenger als das Fenster
    kalt = zeit(letzte_kalt)
    gelaufen = (jetzt - kalt).total_seconds() / 3600.0
    return max(boden, dauer_h - gelaufen)


def holz_brennt(dauer):
    """KESSEL_V1: -> (brennt, Rest in Stunden). Die Abgastemperatur geht vor; ohne sie (keine Rolle, nicht lesbar) sagt es der Zustand des Kessels
    (Rolle kessel.brennt). Weiss es keiner: None, der Plan rechnet ohne Abbrand, gemeldet. Wirft nie."""
    try:
        brennt = zahl(FS_ABGAS) > FS.ABGAS_AN_C
        return brennt, _fs_abbrand_rest_h(dauer) if brennt else 0.0
    except (Exception, SystemExit) as ex:
        grund = str(ex)[:120]
    try:
        melder = basis_anlage.ent('kessel.brennt')
        z = ha('/api/states/' + melder)['state']
        if z not in ('on', 'off'):
            raise ValueError('%s steht auf "%s"' % (melder, z))
        return z == 'on', _fs_abbrand_rest_h(dauer, melder) if z == 'on' else 0.0
    except (Exception, SystemExit) as ex:
        print('Abgas nicht lesbar, Abbrand = 0. %s; Zustand des Kessels: %s' % (grund, str(ex)[:120]))
        return None, 0.0


def _brenn_aus():
    return lernregel.lern_aus((heizlerner._json(os.path.join(HOME, heizlerner.AUSNAHME_REL)) or {}).get('werte'), 'alles')


def brenn_messung(ladung_kwh=None, haus_kwh_h=0.0, angabe_h=None):
    """BRENNDAUER_V1: -> (Stunden je Fuellung, Text, gemessen True/False). Wirft nie: ohne Messung die Angabe, ohne sie die Vorgabe; so auch, wenn der Mensch
    das Lernen angehalten hat (Karte, 'alles'); das Merkblatt bleibt dann stehen."""
    menge = FS.ABBRAND_KWH_H * FS.ABBRAND_DAUER_H if ladung_kwh is None else ladung_kwh
    try:
        return brenndauer.dauer(brenndauer.lesen(HOME) if BRENNDAUER and not _brenn_aus() else {}, menge, angabe_h, FS.ABBRAND_DAUER_H, 0.0 if ladung_kwh is None else haus_kwh_h, ladung_kwh is not None)
    except Exception as ex:
        print('BRENNDAUER_V1: Merkblatt nicht benutzt (%s: %s).' % (type(ex).__name__, str(ex)[:120]))
        return brenndauer.dauer({}, menge, angabe_h, FS.ABBRAND_DAUER_H)


def brenn_inhalt(best, werte, echt):
    """BRENNDAUER_V1: Inhalt des Puffers zum Lernen, None sobald puffer_lesen einen toten Fuehler ersetzt hat (dann sind die Werte nicht die gemessenen)."""
    return best if echt and echt.get('t') is werte else None


def brenn_lernen(brennt, inhalt_kwh, schreiben):
    """BRENNDAUER_V1: ein Lauf mehr im Merkblatt; brennt None (kein Fuehler lesbar) lernt nichts. Ein Fehler hier kostet nie den Waermeplan."""
    if not (BRENNDAUER and schreiben):
        return
    try:
        if _brenn_aus():
            return
        alt = brenndauer.lesen(HOME); neu = brenndauer.fortschreiben(alt, brennt, inhalt_kwh, dt.datetime.now(dt.timezone.utc))
        if neu != alt and (alt or neu['feuer'] or 'laeuft' in neu or 'kalt' in neu):   # im Haus ohne Kessel (brennt None) entsteht keine Datei
            brenndauer.schreiben(HOME, neu)
    except Exception as ex:
        print('BRENNDAUER_V1: Merkblatt nicht fortgeschrieben (%s: %s).' % (type(ex).__name__, str(ex)[:120]))


def abbrand_uhr(kern, brennt, rest_h, achse, kwh_h, jetzt=None):
    """ABBRAND_UHR_V1: abbrand_kwh fuer die Leser auf der Uhr -- Stunde k = [achse[k], achse[k] + 1 h). Die Kern-Reihe (ab jetzt) bleibt,
    wenn der Schalter aus ist, nichts brennt, die Achse keinen Offset traegt oder der Kern anders rechnet als Rate x Anteil.
    -> (Reihe, Versatz in h oder None)."""
    k0 = [round(x, 3) for x in kern]
    if not (ABBRAND_UHR and brennt and rest_h > 0 and achse):
        return k0, None
    erw = [round(kwh_h * max(0.0, min(1.0, rest_h - k)), 3) for k in range(len(kern))]
    if any(abs(a - b) > 0.01 for a, b in zip(k0, erw)):
        return k0, None
    try:
        h0 = dt.datetime.fromisoformat(str(achse[0]))
    except ValueError:
        return k0, None
    if h0.tzinfo is None:
        return k0, None
    v = max(0.0, ((jetzt or dt.datetime.now(dt.timezone.utc)) - h0).total_seconds() / 3600.0)
    return [round(kwh_h * max(0.0, min(1.0, rest_h + v - k)), 3) for k in range(len(kern))], round(v, 3)


def vorbereiten():
    """S7 (17.10.2026): Zugang, B2-Gerade, Kopfzeile -- was vor der Rechnung laeuft; auch fuer ~/werkzeug/winterprobe.py."""
    global B2_A, B2_B, E, H, HEIZGRENZE, TOK, URL, ex


    E = creds()
    try:
        URL = E['HASS_URL'].rstrip('/')
        TOK = E['HASS_TOKEN']
    except KeyError as ex:
        raise SystemExit('ABBRUCH: %s fehlt in ~/.wp_env.' % ex)
    H = {'Authorization': 'Bearer ' + TOK}
    if '--selftest' not in ARGS:
        B2_A = _b2_helfer(_rolle('regler.wp_bedarf_gerade_a'), 50.0, 200.0)
        B2_B = _b2_helfer(_rolle('regler.wp_bedarf_gerade_b'), 2.0, 12.0)
        HEIZGRENZE = _b2_helfer(_rolle('regler.wp_heizgrenze'), 10.0, 20.0)
        print('B2-Gerade = %.2f - %.3f * t, Heizgrenze %.1f  [aus input_number.wp_bedarf_gerade_a/_b, wp_heizgrenze]'
              % (B2_A, B2_B, HEIZGRENZE))


    # MODUS_V4: die Kopfzeile MUSS den Modus pruefen. Bis zum 30.07. druckte sie in
    # jedem Lauf "DRY RUN, publiziert nichts" - auch bei --publish, also in jedem
    # Cron-Lauf. Am 29.07. wurde daraus die falsche Erklaerung "das war ein
    # Handstart"; richtig war ein Cron-Lauf, der an Open-Meteo 503 scheiterte.
    print('== waermefelder (%s)  %s =='
          % ('PUBLISH - schreibt den eigenen MQTT-Sensor' if '--publish' in ARGS
             else 'DRY RUN, publiziert nichts',
             dt.datetime.now().strftime('%d.%m.%Y %H:%M')))


def _was_waere():
    """HK_FENSTER_V1/HAUS_NACHLADEN_V1: --was-waere 'FENSTER=05:00-22:00,ABSENKUNG=20,NORMAL=21.3' -- nur im Trockenlauf
    (mit --publish ABBRUCH). -> dict mit fenster (Teil-Parameter), fenster_txt, normal."""
    if '--was-waere' not in ARGS:
        return {}
    if '--publish' in ARGS:
        raise SystemExit('ABBRUCH: --was-waere nur ohne --publish.')
    spec = dict(x.split('=', 1) for x in ARGS[ARGS.index('--was-waere') + 1].split(',') if '=' in x)
    out = {'fenster_txt': ARGS[ARGS.index('--was-waere') + 1]}
    f = {}
    if 'FENSTER' in spec:
        sl = eta_slot(spec['FENSTER'].replace('-', ' - ', 1))
        f['slots'] = [[sl, None, None] for _ in range(7)]; f['heizzeiten'] = 'Ein'; f['auto'] = 'Ein'
    if 'ABSENKUNG' in spec:
        f['absenkung'] = float(spec['ABSENKUNG'])
    if f:
        out['fenster'] = f
    if 'NORMAL' in spec:
        out['normal'] = float(spec['NORMAL'])
    if 'KWK' in spec:
        out['kwk'] = float(spec['KWK'])
    return out


# ---- WF_OHNE_PUFFER_V1 (14.11.2026): der Waermeplan ohne Puffer, mit Gebaeude (Kopf oben) ----------------------------------------
WF_OHNE_PUFFER = True
VERLUST_KENNWERT = 'verlust_kw_k'                  # Kennwert am Ding am Platz haus [kW/K], eine Angabe des Standorts
VERLUST_MIN_KW_K, VERLUST_MAX_KW_K = 0.01, 5.0     # ausserhalb: ungueltig (ein Einheitenfehler W/K statt kW/K faellt auf)
# WF_ANGABE_V1 (Kopf oben) -- alles gesetzt, nicht gemessen; widerlegt, wenn der Puffer eines Hauses den Bedarf des Plans dauerhaft um mehr als die Haelfte verfehlt
WF_ANGABE = True
HEIZWAERME_KENNWERT = 'heizwaerme_kwh_jahr'        # Kennwert am Haus: die Zahl, die ein Bewohner kennt (Abrechnung, Liter, Raummeter)
HEIZPAUSE_KENNWERT = 'heizpause'   # HEIZPAUSE_V1: Zeiten, in denen der Heizkreis des Hauses steht
HEIZWAERME_GRENZEN = (500.0, 500000.0)               # dieselben Grenzen wie im Katalog: was die Einrichtung annimmt, rechnet der Plan auch
GRADTAGE_JAHR_KD = 3500.0                          # Gradtagzahl 20/15 eines ueblichen Jahres in Deutschland [K x Tage]
VERLUST_VORGABE_KW_K = 0.25                        # uebliches Einfamilienhaus: 21.000 kWh im Jahr
# HAUS_WUNSCH_V1 (24.12.2026, Hausregel 'Wunschtemperatur'): die 20 Grad der Gradtagzahl 20/15 sind das ganze Haus samt kuehler Raeume, Sonne und Bewohnern; im Wohnraum gehoeren dazu die 22 Grad
# der Vorgabe (basis.anlage.HAUS_WUNSCH, dieselbe Zahl wie im Verteiler). Wer es dort 1 Grad waermer will, braucht im ganzen Haus 1 Grad mehr. Ohne Angabe rechnet der Plan wie vorher.
HAUS_WUNSCH = True                                 # Rueckweg False: 20 Grad in jedem Haus
HEIZGRENZE_VORGABE_C = 15.0                        # Tagesmittel, ab dem die Heizung aus bleibt (die 15 der Gradtagzahl)
PUFFER_MAX_VORGABE_C = 80.0                        # heisser macht die Sonne den Puffer nicht (Angabe max_c am Puffer; dieselbe Vorgabe wie PUFFER_MAX_C im Verteiler)
SOLAR_REF_M2 = 11.0                                # Apertur der Kollektoren, an denen fortschreibung.SOLAR_P/_Q geeicht sind
SOLAR_VORGABE = (10.0, 45.0, 180.0)                # Flaeche m2, Neigung, Himmelsrichtung ohne Angabe


def ohne_puffer_mit_haus():
    """WF_OHNE_PUFFER_V1: ein Ding am Platz haus? Gerufen nur, wenn _ohne('puffer') schon gilt (lesbarer Standort ohne Befund). Wirft nie."""
    try:
        return bool(WF_OHNE_PUFFER and basis_anlage.hat_platz('haus'))
    except Exception:
        return False


def verlust_angabe(speicher):
    """WF_OHNE_PUFFER_V1: die Waermespeicher des Standorts (dinge('waermespeicher')) -> (kW/K oder None, Text). Rein, wirft nie."""
    try:
        d = [x for x in speicher if x.get('platz') == 'haus']
        if len(d) != 1:
            return None, 'am Platz haus %d Dinge statt eines' % len(d)
        kw = d[0].get('kennwerte') or {}
        if VERLUST_KENNWERT not in kw and WF_ANGABE and HEIZWAERME_KENNWERT in kw:   # WF_ANGABE_V1: aus der Heizwaerme des Jahres
            w = kw[HEIZWAERME_KENNWERT]
            v = w / (24.0 * GRADTAGE_JAHR_KD) if isinstance(w, (int, float)) and not isinstance(w, bool) else float('nan')
            if not (HEIZWAERME_GRENZEN[0] - 1e-6 <= v * 24.0 * GRADTAGE_JAHR_KD <= HEIZWAERME_GRENZEN[1] + 1e-6):
                return None, 'Heizwaerme im Jahr ungueltig (Kennwert %s am Ding %s = %r)' % (HEIZWAERME_KENNWERT, d[0].get('id'), w)
            return v, 'Heizwaerme im Jahr %.0f kWh (Kennwert %s am Ding %s)' % (w, HEIZWAERME_KENNWERT, d[0].get('id'))
        if VERLUST_KENNWERT not in kw:
            return None, 'kein Verlust je Kelvin angegeben (Kennwert %s am Ding %s am Platz haus fehlt)' % (VERLUST_KENNWERT, d[0].get('id'))
        v = kw[VERLUST_KENNWERT]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or not (VERLUST_MIN_KW_K <= v <= VERLUST_MAX_KW_K):
            return None, 'Verlust je Kelvin ungueltig (Kennwert %s am Ding %s = %r, erwartet eine Zahl %.2f..%.1f kW/K)' % (
                VERLUST_KENNWERT, d[0].get('id'), v, VERLUST_MIN_KW_K, VERLUST_MAX_KW_K)
        return float(v), 'Angabe des Standorts (Kennwert %s am Ding %s)' % (VERLUST_KENNWERT, d[0].get('id'))
    except Exception as e:
        return None, 'Angabe unlesbar (%s: %s)' % (type(e).__name__, str(e)[:60])


def b2_regler_fehlen():
    """WF_ANGABE_V1: gibt es die drei Regler der Heizgerade hier erklaert nicht? Der Standort nennt die Vorlage puffer.inhalt_kwh als fehlend UND HA
    antwortet auf mindestens einen Regler mit HTTP 404. Ohne die Erklaerung (Referenzstandort) keine Frage an HA. Ein toter Regler ist nie 'fehlt'."""
    try:
        if not WF_ANGABE or 'puffer.inhalt_kwh' not in basis_anlage.ohne_vorlage() or basis_anlage.pruefe():
            return False
    except Exception:
        return False
    _zugang()
    for k in ('regler.wp_bedarf_gerade_a', 'regler.wp_bedarf_gerade_b', 'regler.wp_heizgrenze'):
        try:
            ha('/api/states/' + _rolle(k))
        except SystemExit as e:
            if 'HTTP 404' in str(e):
                return True
    return False


def normal_wunsch(wunsch_c, quelle):
    """HAUS_WUNSCH_V1: die Bezugstemperatur der Reihe an einem Haus ohne Regler: HAUS_T_REF, verschoben um das, was die Wunschtemperatur neben der Vorgabe liegt. quelle = woher der Verlust je
    Kelvin kommt: was an der Waermepumpe gemessen ist ('der Messung ...', 'der bestaetigten Messung ...') und was die Bewohner im Jahr verbraucht haben ('Heizwaerme im Jahr ...'), enthaelt ihre
    Raumtemperatur schon. Rein."""
    return HAUS_T_REF if quelle.startswith(('der ', 'Heizwaerme im Jahr')) else HAUS_T_REF + wunsch_c - basis_anlage.HAUS_WUNSCH[0]


def warme_tage(achse, tag_q, grenze_c):
    """WF_ANGABE_V1: je Planstunde True, wenn das Tagesmittel ihres Kalendertags (Ortszeit der Achse) an der Heizgrenze oder darueber liegt. Ohne Tagesmittel False. Rein."""
    return [tag_q.get(str(z)[:10]) is not None and float(tag_q[str(z)[:10]]) >= grenze_c for z in achse]


def solar_angabe():
    """WF_ANGABE_V1: -> (Flaeche m2, Neigung, Azimut nach Open-Meteo (0 Sued, -90 Ost, +90 West), Text) der Solarthermie des Standorts; None ohne Solarthermie."""
    if _ohne('solarthermie'):
        return None
    w = [basis_anlage.angabe('solarthermie', k) for k in ('flaeche_m2', 'neigung_grad', 'richtung_grad')]
    fl, ne, ri = [v if a is None else a for a, v in zip(w, SOLAR_VORGABE)]
    return fl, ne, ri - 180.0, '%.0f m2, Neigung %.0f, Richtung %.0f Grad%s' % (fl, ne, ri, ' (Vorgabe, bitte eintragen)' if None in w else '')


def puffer_felder(achse, t_aussen, bedarf, gti, sol):
    """WF_ANGABE_V1: die Felder des Puffers -- Inhalt, Stehverlust, Solar, laufender Abbrand (Rechenkern fortschreibung.lauf mit den Groessen dieses
    Standorts). Alle Pufferfuehler tot: ABBRUCH (zahl), einer: WF_FUEHLER_TOT_V1. gti: W/m2 je Stunde auf der Kollektorebene oder None. -> dict fuer den Sensor."""
    global FS, FS_ABGAS
    if HOME not in sys.path:
        sys.path.insert(0, HOME)
    import fortschreibung as FS
    f = basis_anlage.puffer_faktor()
    p_t, echt = puffer_lesen(ETA_PUFFER)   # WF_FUEHLER_TOT_V1
    fue = puffer_fuehler(p_t, PUFFER_TOT); best = bestand_fuehler(p_t, fue) * f   # PUFFER_BILD_V1
    FS_ABGAS = _rolle('kessel.abgas_c')
    ladung = basis_anlage.angabe('holzkessel', 'ladung_kwh')
    dauer, dauer_q, gemessen = brenn_messung(ladung, sum(bedarf[:24]) / 24.0, basis_anlage.angabe('holzkessel', 'brenn_h'))   # BRENNDAUER_V1
    if ladung is None:
        rate = FS.ABBRAND_KWH_H * FS.ABBRAND_DAUER_H / dauer
    else:   # brutto -> netto wie der Verteiler (HOLZ_ANGABE_V1)
        rate = max(0.25 * ladung / dauer, ladung / dauer - sum(bedarf[:24]) / 24.0)
    brennt, rest = False, 0.0
    if not _ohne('holzkessel'):
        brennt, rest = holz_brennt(dauer)   # KESSEL_V1
        brenn_lernen(brennt, brenn_inhalt(best, p_t, echt), '--publish' in ARGS)
    zeiten = [naiv(x) for x in achse]
    g = [x / 1000.0 for x in gti] if (sol and gti) else None
    ab = basis_anlage.angabe('solarthermie', 'ww_abschlag_kwh_tag', FS.SOLAR_ABSCHLAG_KWH_TAG)
    l = FS.lauf(best, bedarf, t_aussen=t_aussen, abbrand_rest_h=rest, gti_kwh=g, solar_tage=[d.toordinal() for d in zeiten], groesse=f,
                solar_groesse=(sol[0] / SOLAR_REF_M2) if sol else 1.0, solar_abschlag=ab, abbrand_kwh_h=rate, max_c=basis_anlage.angabe('puffer', 'max_c', PUFFER_MAX_VORGABE_C))
    ab_uhr, ab_v = abbrand_uhr(l['abbrand'], brennt, rest, achse, rate)
    rw = FS.reichweite([b / f for b in l['bestand']], zeiten)
    gel = FS.letzte_gelegenheit(zeiten, rw['von'])
    return {'puffer_t': p_t, 'puffer_fuehler': fue, 'puffer_fuehler_von': list(PUFFER_VON), 'puffer_echt': echt, 'puffer_kwh': round(best, 2), 'puffer_quelle': 'aus den Fuehlern, Groesse x %.2f' % f, 'bestand_kwh': [round(x, 2) for x in l['bestand']],
            'stehverlust_kwh': [round(x, 3) for x in l['stehverlust']], 'solar_kwh': [round(x, 3) for x in l['solar']],
            'solar_brutto_kwh': [round(x, 3) for x in l['solar_brutto']], 'solar_abschlag_kwh': [round(x, 3) for x in l['solar_abschlag']],
            'solar_unten_c': [round(x, 1) for x in l['solar_unten_c']], 'solar_verlust_kwh_k': round(FS.SOLAR_Q * ((sol[0] / SOLAR_REF_M2) if sol else 1.0), 4),   # SOLAR_BOILER_V1: der Verteiler rechnet damit nach, was gegen einen waermeren Boiler uebrig bleibt
            'solar_quelle': 'aus' if not sol else ('gti ' + sol[3]) if g else 'aus (keine Einstrahlung in der Antwort)',
            'abbrand_kwh': ab_uhr, 'abbrand_laeuft': bool(brennt), 'abbrand_rest_h': round(rest, 2), 'brenn_gemessen_h': dauer if gemessen else None, 'brenn_quelle': '%.2f h, %s' % (dauer, dauer_q),
            'abbrand_uhr': ('ab Stunde 0 + %.2f h' % ab_v) if ab_v is not None else 'wie der Kern (ab jetzt)',
            'reichweite_h': rw['h'], 'reichweite_offen': bool(rw['offen']), 'reichweite_von': _fs_iso(rw['von']), 'reichweite_bis': _fs_iso(rw['bis']),
            'letzte_gelegenheit': _fs_iso(gel), 'holz_text': FS.holz_text(rw, gel) if not _ohne('holzkessel') else ''}


def ohne_puffer_reihe(t_aussen, kw_k, normal_c, warm=None):
    """WF_OHNE_PUFFER_V1: kWh je Stunde = kw_k x max(0, normal_c - t). Ein fehlender Wert ist nie 0: ValueError. warm (WF_ANGABE_V1): je Stunde True = Tag
    ueber der Heizgrenze, kein Bedarf. Rein."""
    r = []
    for i, t in enumerate(t_aussen):
        if isinstance(t, bool) or not isinstance(t, (int, float)) or t != t or abs(t) == float('inf'):
            raise ValueError('Aussentemperatur der Stunde %d fehlt (%r)' % (i, t))
        r.append(0.0 if warm and warm[i] else round(kw_k * max(0.0, normal_c - t), 3))
    return r


def heizpause_reihe(bedarf, achse, pausen, warm=None):
    """HEIZPAUSE_V1 (28.12.2026): in diesen Zeiten (Ortszeit, [["20:00", "03:00"], ...], auch ueber Mitternacht) steht der Heizkreis und das Haus holt sich nichts
    aus dem Puffer. Der Bedarf gilt je Tag (Angabe wie Messung enthalten die Pause schon), deshalb verschwindet nichts: was in der Pause fehlt, holt das Haus danach,
    gleichmaessig bis zur naechsten Pause. Was vor der Achse lag, steht fuer den ersten Tag wie der erste Tag der Achse. An warmen Tagen (warm je Stunde,
    wie ohne_puffer_reihe) gibt es nichts nachzuholen; ist es nur mittags warm, bleibt der Rest stehen. Ohne Pausen unveraendert. Ein ungueltiges Fenster: ValueError. Rein."""
    if not pausen:
        return list(bedarf)
    zu = set()
    for von, bis in pausen:
        a, b = (int(x[:2]) * 60 + int(x[3:]) for x in (von, bis))
        if a == b or not (0 <= a < 1440 and 0 <= b < 1440):
            raise ValueError('Heizpause %s bis %s ist kein Fenster' % (von, bis))
        zu.update(m % 1440 for m in range(a, b if b > a else b + 1440))
    if len(zu) >= 1440:
        raise ValueError('Heizpause ueber den ganzen Tag')
    offen = []
    for z in achse:
        t = dt.datetime.fromisoformat(z)
        m = t.hour * 60 + t.minute
        offen.append(sum((m + k) % 1440 not in zu for k in range(60)) / 60.0)
    n = min(24, len(bedarf))   # ein Tag Anlauf davor: was seit der letzten Pause noch fehlt
    d, o = list(bedarf[:n]) + list(bedarf), offen[:n] + offen
    w = list(warm[:n]) + list(warm) if warm else [False] * len(d)
    r, schuld = [], 0.0
    for i, x in enumerate(d):
        schuld = 0.0 if w[i] else schuld + x * (1.0 - o[i])
        frei, ganz = 0.0, False
        for j in range(i, i + 24):
            y = o[j if j < len(o) else j - 24]
            if y == 0.0 or ganz and y < 1.0:   # die naechste Pause, auch eine kurze innerhalb der Stunde
                break
            frei, ganz = frei + y, y == 1.0
        ab = schuld * o[i] / max(frei, o[i]) if o[i] > 0 else 0.0
        schuld -= ab
        r.append(round(x * o[i] + ab, 3))
    return r[n:]


def wp_heizt_haus():
    """VORGABE_OHNE_PUFFER_V1 (22.12.2026, BAU_2026-12-81): heizt ohne Puffer eine Waermepumpe das Haus? Dann fehlte ohne Angabe ihr ganzer Strom im Plan, und
    das uebliche Haus gilt wie mit Puffer. -> True, False (sie heizt nur das Warmwasser) oder None (keine Waermepumpe, unlesbar). Wirft nie."""
    try:
        haus = next((str(d['id']) for d in basis_anlage.dinge('waermespeicher') if d['platz'] == 'haus'), None)
        wp = next((d for d in basis_anlage.dinge('waermeerzeuger') if d['platz'] == 'waermepumpe'), None)
        if haus is None or wp is None:
            return None
        return haus in [x.strip() for x in str((wp['kennwerte'] or {}).get('speicher', haus)).split(',')]
    except Exception:
        return None


# HEIZ_LERNER_V1 (22.12.2026, BAU_2026-12-81 Par. 6): heizt eine Waermepumpe dieses Haus, plant der Waermeplan aus Angaben mit dem gemessenen Heizbedarf, soweit
# basis/lernregel.py ihn freigibt (von selbst hoechstens 15 % mehr als die Angabe und nur bei offenem Netz-Tor, das noch niemand misst; sonst erst nach dem Ja
# des Menschen). Der Plan mit den
# Reglern des Referenzstandorts (main) kennt das nicht. Rueckweg: HEIZ_LERNER = False -- wieder allein die Angabe.
HEIZ_LERNER = True


def heiz_lerner(kw_k, text, geschaetzt, omj, jetzt, schreiben):
    """-> (kW/K fuer den Plan, Text, Feld fuer den Sensor oder None). Legt mit schreiben den Rahmen dieses Laufs ab. Wirft nie: im Zweifel die Angabe."""
    if not HEIZ_LERNER:
        return kw_k, text, None
    try:
        if not heizlerner.wp_am_haus(basis_anlage.dinge()):
            return kw_k, text, None
        h = omj.get('hourly') or {}
        rahmen = heizlerner.rahmen_neu(heizlerner.rahmen_lesen(HOME), kw_k, text, geschaetzt,
                                       heizlerner.rechnung(basis_anlage.dinge(), (basis_anlage.standort().get('ziele') or {}).get('wp_quelle'), basis_anlage.puffer_faktor()),
                                       list(zip(h.get('time') or [], h.get('temperature_2m') or [])), jetzt)
        if schreiben:
            heizlerner.rahmen_schreiben(HOME, rahmen)
        e = heizlerner.auswerten(HOME, jetzt.date(), rahmen)
        feld = {k: e[k] for k in ('zustand', 'n', 'letzter', 'angabe', 'angenommen', 'kwh_jahr', 'messwert_kwh_jahr', 'vorschlag_kwh_jahr')}
        print('Heizbedarf: %s, %d Tage, Angabe %.3f, Plan %.3f kW/K%s' % (e['zustand'], e['n'], kw_k, e['wert'], ', Vorschlag %d kWh im Jahr' % e['vorschlag_kwh_jahr'] if e['vorschlag'] else ''))
        if abs(e['wert'] - kw_k) < 1e-4:
            return kw_k, text, feld
        return e['wert'], '%s (%s %.3f)' % ('der bestaetigten Messung' if e['angenommen'] else 'der Messung an der Waermepumpe', text[:80], kw_k), feld
    except Exception as ex:
        print('Heizbedarf nicht ausgewertet, es gilt die Angabe (%s: %s)' % (type(ex).__name__, str(ex)[:120]))
        return kw_k, text, {'zustand': 'fehler', 'grund': type(ex).__name__}


def nur_wetter():
    """STROMHEIZUNG_PLAN_V1 (22.12.2026, BAU_2026-12-88): hat der Standort eine elektrische Heizung (geraet.waerme) oder einen elektrischen Heizkoerper? Dann braucht der Verteiler die
    Aussentemperatur auch ohne zentrale Heizung: ein Waermeplan mit Bedarf 0. WETTER_UEBERALL_V1: jeder Standort braucht das Wetter. Wirft nie."""
    if WETTER_UEBERALL:
        return True
    try:
        from basis import stromheizung
        return bool(stromheizung.geraete(basis_anlage)) or any((d.get('geraet') or {}).get('vorlage') == 'heizkoerper_elektrisch' for d in basis_anlage.dinge()) or basis_anlage.hat_platz('auto') and basis_anlage.stellweg('evcc_rahmen').get('steller') == 'eigen'   # HEIZKOERPER_FREMD_V1: vt_09 heizkoerper_wetter; GA_WETTER_V1: vt_15 rechnet die Fahrten der Autos nach der Aussentemperatur
    except Exception:
        return False


def ohne_puffer_lauf(mit_puffer=False, wetter=False):
    """WF_OHNE_PUFFER_V1: der Waermeplan ohne Puffer, mit Gebaeude -- Angabe/Lernwert, Prognose, Reihe, --json, --publish.
    mit_puffer (WF_ANGABE_V1): derselbe Lauf an einem Haus mit Puffer ohne die Regler des Referenzstandorts, dazu puffer_felder().
    Ohne Verlust je Kelvin: mit Puffer oder mit Heizungs-Waermepumpe das uebliche Haus, sonst AUS (rc 0, nichts publiziert). Fehlende Prognose, alter Plan: ABBRUCH wie der Plan mit Puffer; ein toter Fuehler: WF_FUEHLER_TOT_V1."""
    global E, ERGEBNIS, H, TOK, URL
    wetter = wetter or (not mit_puffer and wp_heizt_haus() is False and nur_wetter())   # STROMHEIZUNG_PLAN_V1
    if not wetter and not mit_puffer and wp_heizt_haus() is False:   # VORGABE_OHNE_PUFFER_V1: der Verteiler buchte den Bedarf des Hauses sonst als Strom dieser Waermepumpe
        print('AUS: kein Puffer an diesem Standort, die Waermepumpe heizt nur das Warmwasser -- kein Waermeplan, nichts publiziert')
        return
    kw_k, kq = (0.0, 'keiner zentralen Heizung (nur Wetter)') if wetter else verlust_angabe(basis_anlage.dinge('waermespeicher'))
    geschaetzt, lq = False, 'der Lernwert gilt nicht (HAUS_KERN aus)'
    if HAUS_KERN and not wetter:   # der gelernte Wert geht vor, wenn er gilt (dieselbe Pruefung wie mit Puffer)
        _zugang()
        try:
            _kl, _ql = haus_kern_wert(ha('/api/states/' + _rolle('aus.modell')).get('attributes') or {}, (kw_k, kq))
        except (Exception, SystemExit) as _e:
            _kl, _ql = kw_k, '%s (Lerner unlesbar: %s)' % (kq, str(_e)[:40])
        if _ql.startswith('Kern n'):
            kw_k, kq = _kl, 'gelernt (Lerner Haus, %s)' % _ql
        else:
            lq = 'Lerner Haus: %s' % _ql[len(kq):].strip(' ()')[:60]
    if kw_k is None and (mit_puffer or wp_heizt_haus()):   # WF_ANGABE_V1: ohne Zahl fuer das Haus stuende der ganze Plan (Akku, Auto, Haushalt) -- uebliches Haus, sichtbar im Sensor; VORGABE_OHNE_PUFFER_V1
        kw_k = VERLUST_VORGABE_KW_K
        kq = 'einem ueblichen Haus angenommen (%s)' % kq[:120]
        geschaetzt = True
        OHNE_VORLAGE.append('Waermebedarf des Hauses geschaetzt, bitte die Heizwaerme im Jahr eintragen')
    if kw_k is None and nur_wetter():   # STROMHEIZUNG_PLAN_V1: ohne Angabe zum Haus trotzdem das Wetter
        wetter, kw_k, kq = True, 0.0, 'keiner Angabe (nur Wetter)'
    if kw_k is None:
        print('AUS: kein Puffer an diesem Standort -- ohne Puffer: %s und kein gelernter Wert (%s) -- kein Waermeplan, keine erfundene Reihe, '
              'nichts publiziert' % (kq, lq))
        return
    if not HAUS_KERN or wetter:
        _zugang()
    print('== waermefelder %s (%s)  %s ==' % ('mit Puffer aus Angaben' if mit_puffer else 'ohne Puffer', 'PUBLISH - schreibt den eigenen MQTT-Sensor' if '--publish' in ARGS else 'DRY RUN, publiziert nichts',
                                                    dt.datetime.now().strftime('%d.%m.%Y %H:%M')))
    plan = ha('/api/states/' + PLAN)['attributes']
    achse = plan.get('zeiten') or []
    if len(achse) != 48:
        raise SystemExit('ABBRUCH: PLAN48 liefert %d Zeitpunkte statt 48.' % len(achse))
    cfg = ha('/api/config')
    lat, lon, tz = cfg.get('latitude'), cfg.get('longitude'), cfg.get('time_zone', 'Europe/Berlin')
    if lat is None or lon is None or not (lat or lon):   # ORT_ZEIGEN_V1: 0/0 heisst in Home Assistant 'nicht eingetragen' -- nie das Wetter vor Westafrika
        raise SystemExit('ABBRUCH: /api/config liefert keine Koordinaten.')
    sol = solar_angabe() if mit_puffer else None   # WF_ANGABE_V1
    u = om_url(lat, lon, tz, *((sol[1], sol[2]) if sol else ()))   # dieselbe Abfrage wie mit Puffer (seit WF_ANGABE_V1 dieselbe Funktion: auch Schnee)
    try:
        omj, _abruf, wi = om_mit_speicher(u)
    except SystemExit as _ex:
        raise SystemExit('ABBRUCH: ohne Puffer: keine Aussentemperatur-Prognose (%s) -- keine Reihe, nichts publiziert.' % str(_ex).strip()[:200])
    for _ow in (1, 2):   # wie mit Puffer: besteht die frische Antwort Abdeckung oder Stunde 0 nicht, einmal mit dem Speicher
        try:
            _om, _vs = om_felder(omj, tz, ('temperature_2m', 'shortwave_radiation', 'global_tilted_irradiance'))
            _pk = plan_schluessel(achse, _vs, tz)
            t_aussen = auf_achse(achse, _om['temperature_2m'], 'Open-Meteo temperature_2m', _pk)
            ghi = auf_achse(achse, _om['shortwave_radiation'], 'Open-Meteo shortwave_radiation', _pk)
            _dd = omj.get('daily') or {}; tag_q = {d_: v_ for d_, v_ in zip(_dd.get('time') or [], _dd.get('temperature_2m_mean') or []) if v_ is not None}   # WF_ANGABE_V1
            ohne_aussen = _ohne('aussen')   # wie WF_DING_V1: ohne Ding am Platz aussen gilt die Prognose der Stunde 0 ungeprueft
            if ohne_aussen:
                print('Abnahme Stunde 0: ohne Aussenfuehler an diesem Standort (kein Ding am Platz aussen) -- die Prognose gilt ungeprueft')
            t_ist = t_aussen[0] if ohne_aussen else aussen_geprueft(t_aussen[0])   # WF_FUEHLER_TOT_V1: tot ist ein Ausfall mit Namen, kein ABBRUCH; OHNE_VORLAGE_WF_V1
            abw = abs(t_aussen[0] - t_ist)
            print('Abnahme Stunde 0: Prognose %.1f gegen Messung %.1f Grad C -> Abweichung %.1f K' % (t_aussen[0], t_ist, abw))
            if abw > T0_TOLERANZ_K:
                raise SystemExit('ABBRUCH: Abweichung %.1f K ueber der Toleranz von %.1f K.' % (abw, T0_TOLERANZ_K))
            break
        except SystemExit as _ex:
            if _ow == 2 or not WETTER_SPEICHER or wi.get('wetter_quelle') != 'live':
                raise
            print('WETTER_SPEICHER_V1: die frische Antwort ist unbrauchbar (%s) -- nehme die gespeicherte' % str(_ex).strip()[:120])

            def _holen(u_, was, _g=str(_ex).strip()[:160]):
                raise SystemExit(_g)
            omj, _abruf, wi = om_mit_speicher(u, holen=_holen)
    if wi.get('wetter_quelle') == 'live':
        wi['wetter_grund'] = wetter_merken(u, omj, wi['wetter_stand'])
    wunsch = None
    try:
        normal = float(ha('/api/states/' + HAUS_NORMAL_EID)['state'])
        if not (HAUS_NORMAL_MIN <= normal <= HAUS_NORMAL_MAX):
            raise ValueError('%.1f ausserhalb %.0f..%.0f' % (normal, HAUS_NORMAL_MIN, HAUS_NORMAL_MAX))
        nq = 'Regler haus_mittel_normal_c'
    except (Exception, SystemExit) as _e:
        ohne_regler = 'HTTP 404' in str(_e)
        normal, nq = HAUS_T_REF, 'Vorgabe' if mit_puffer and ohne_regler else 'HAUS_T_REF (Regler: %s)' % str(_e).strip()[:50]
        if HAUS_WUNSCH and ohne_regler:   # HAUS_WUNSCH_V1: diesen Regler gibt es nur am Referenzstandort
            wunsch = basis_anlage.haus_wunsch()['normal']
    try:
        grenze = basis_anlage.angabe('haus', 'heizgrenze_c', HEIZGRENZE_VORGABE_C) if WF_ANGABE else 99.0   # WF_ANGABE_V1
        from zoneinfo import ZoneInfo
        kw_k, kq, heiz = (kw_k, kq, None) if wetter else heiz_lerner(kw_k, kq, geschaetzt, omj, dt.datetime.now(ZoneInfo(tz)), '--publish' in ARGS)   # HEIZ_LERNER_V1
        if wunsch is not None and normal_wunsch(wunsch, kq) != normal:
            normal, nq = normal_wunsch(wunsch, kq), 'der Wunschtemperatur %.1f C' % wunsch
        warm = warme_tage(achse, tag_q, grenze)
        bedarf = ohne_puffer_reihe(t_aussen, kw_k, normal, warm)
        pausen = next((d['kennwerte'].get(HEIZPAUSE_KENNWERT) or [] for d in basis_anlage.dinge('waermespeicher') if d['platz'] == 'haus'), []) if mit_puffer else []
        bedarf = heizpause_reihe(bedarf, achse, pausen, warm)   # HEIZPAUSE_V1
    except ValueError as _e:
        raise SystemExit('ABBRUCH: %s -- keine Reihe, nichts publiziert.' % _e)
    null = [0.0] * 48
    ERGEBNIS = {'lauf': plan.get('lauf'), 'zeiten': achse, 't_aussen': t_aussen, 'ghi': ghi, 'waermebedarf_kwh': bedarf,
                'stehverlust_kwh': list(null), 'solar_kwh': list(null), 'abbrand_kwh': list(null), 'quelle': 'open-meteo',
                'bedarf_48h_kwh': round(sum(bedarf), 1), 'bedarf_24h_kwh': round(sum(bedarf[:24]), 1), 'bedarf_haus_48h_kwh': round(sum(bedarf), 1), 'bedarf_bezug_c': round(normal, 2),   # URLAUB_WUNSCH_V1: der Verteiler zieht die Absenkung im Urlaub von derselben Temperatur ab
                'bedarf_quelle': ('%s, Verlust je Kelvin %.3f kW/K aus %s x (Haus-Normal %.1f C aus %s - Aussentemperatur '
                                  'der Prognose), nie negativ%s' % ('WF_ANGABE_V1: mit Puffer aus Angaben' if mit_puffer else 'WF_OHNE_PUFFER_V1: ohne Puffer', kw_k, kq, normal, nq,
                                                                    ', %d h ueber der Heizgrenze %.0f C ohne Bedarf' % (sum(warm), grenze) if any(warm) else '') + (', Heizpause %s' % ' und '.join('-'.join(x) for x in pausen) if pausen else ''))[:300]}
    if heiz:   # HEIZ_LERNER_V1
        ERGEBNIS['heizbedarf'] = heiz
    if mit_puffer:   # WF_ANGABE_V1: ohne lesbare Einstrahlung kein Solar (keine erfundene Sonne), alles andere rechnet
        gti = None
        if sol and not (wi.get('wetter_quelle') == 'Speicher' and wi.get('wetter_alter_h', 0.0) > WETTER_SOLAR_MAX_H):
            try:
                gti = auf_achse(achse, _om['global_tilted_irradiance'], 'Open-Meteo global_tilted_irradiance', _pk)
            except (Exception, SystemExit) as _e:
                print('Einstrahlung nicht nutzbar, Solar = 0. %s' % str(_e)[:120])
        ERGEBNIS.update(puffer_felder(achse, t_aussen, bedarf, gti, sol))
    ERGEBNIS.update(weit_felder(omj, tz, tag_q, bedarf, None, dt.datetime.now(dt.timezone.utc), lambda tm: 0.0 if tm >= grenze else 24.0 * kw_k * max(0.0, normal - tm)) if WF_ANGABE else {})   # WEITBLICK_V1, wirft nie
    ERGEBNIS.update(wi)
    ERGEBNIS.update(wetter_tafel(omj, tz, dt.datetime.now(dt.timezone.utc), t_aussen[0], wi.get('wetter_stand')))   # WETTER_UEBERALL_V1, wirft nie
    if OHNE_VORLAGE:   # OHNE_VORLAGE_WF_V1: nur mit Ersatz
        ERGEBNIS['ohne_vorlage'] = '; '.join(OHNE_VORLAGE)
    if FUEHLER_TOT:   # WF_FUEHLER_TOT_V1
        ERGEBNIS['fuehler_tot'] = '; '.join(FUEHLER_TOT)
    ERGEBNIS['publiziert_um'] = dt.datetime.now().astimezone().isoformat(timespec='seconds')
    print(ERGEBNIS['bedarf_quelle'])
    print('Summe Waermebedarf ueber 48 h: %.1f kWh_th (24 h: %.1f) | groesster Stundenwert %.3f' % (sum(bedarf), sum(bedarf[:24]), max(bedarf)))
    if '--json' in ARGS:
        p = ARGS[ARGS.index('--json') + 1]
        open(p, 'w').write(json.dumps(ERGEBNIS, indent=1))
        print('JSON: %s' % p)
    if '--publish' not in ARGS:
        print('DRY RUN - es wurde nichts publiziert und nichts im System geaendert.')
        return
    ha_noch_da()
    alt_min = 9999   # wie mit Puffer: ein alter Plan darf keine frischen Felder vortaeuschen
    try:
        _l = dt.datetime.fromisoformat(plan.get('lauf'))
        alt_min = (dt.datetime.now(_l.tzinfo) - _l).total_seconds() / 60.0
    except (TypeError, ValueError):
        pass
    if alt_min > 60:
        raise SystemExit('ABBRUCH: PLAN48 ist %.0f min alt (Grenze 60). Nichts publiziert.' % alt_min)
    if _SCHATTEN and (not _MELDET or _UEBER_TOR):   # SCHATTEN_REST_V1: kein paho, keine Verbindung -- der Client legt beim disconnect beim Tor ab; MELDEN_APP_V1: nur ohne ES_MELDET; MELDEWEG_V1: oder ohne MQTT-Broker durch das Schreibtor
        import schatten_rest as mqtt   # SCHATTEN_REST_V1
        cl = mqtt.Client()   # SCHATTEN_REST_V1
        host = cl.ziel   # SCHATTEN_REST_V1: die Zeile 'PUBLISH: Broker ...' nennt das Tor
    else:   # SCHATTEN_REST_V1: der Rechner wie bisher
        melden_pruefen()   # MELDEN_APP_V1: meldet die App ohne Zugang -- ABBRUCH, nie die Vorgabe-Adresse
        import paho.mqtt.client as mqtt
        try:
            cl = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        except AttributeError:
            cl = mqtt.Client()
        if E.get('MQTT_USER'):
            cl.username_pw_set(E['MQTT_USER'], E.get('MQTT_PASS', ''))
        from basis.publish import mqtt_host   # MQTT_HOST_AUS_HASS_V1 (A7): ohne MQTT_HOST der Host von HASS_URL, nie eine feste Adresse
        host = mqtt_host(E)   # MQTT_HOST_AUS_HASS_V1
        cl.connect(host, int(E.get('MQTT_PORT', 1883)), 30)
    cl.loop_start()
    uid = 'waermeplan_48h'   # derselbe Sensor wie mit Puffer (Katalog aus.waermeplan_48h)
    cfg = {'name': 'Waermeplan 48h', 'unique_id': 'waermefelder_' + uid,
           'state_topic': 'waermefelder/state', 'json_attributes_topic': 'waermefelder/attr',
           'unit_of_measurement': 'kWh', 'state_class': 'measurement',
           'value_template': '{{ value_json.bedarf_48h_kwh }}', 'expire_after': 2400,
           'device': {'identifiers': ['waermefelder'], 'name': 'Waermefelder (B2.5 Schatten)', 'manufacturer': 'LXC107'}}
    cl.publish('homeassistant/sensor/waermefelder/%s/config' % uid, json.dumps(cfg), retain=True)
    cl.publish('waermefelder/state', json.dumps({'bedarf_48h_kwh': ERGEBNIS['bedarf_48h_kwh']}), retain=True)
    cl.publish('waermefelder/attr', json.dumps(ERGEBNIS), retain=True)
    cl.loop_stop()
    cl.disconnect()
    print('PUBLISH: Broker %s | 3 Topics retained geschrieben | State %.1f kWh_th ueber 48 h' % (host, ERGEBNIS['bedarf_48h_kwh']))


def _zugang():
    """WF_OHNE_PUFFER_V1: Zugang zu HA wie vorbereiten(), ohne die Regler der B2-Gerade (die gibt es ohne Puffer nicht)."""
    global E, H, TOK, URL
    E = creds()
    try:
        URL = E['HASS_URL'].rstrip('/')
        TOK = E['HASS_TOKEN']
    except KeyError as ex:
        raise SystemExit('ABBRUCH: %s fehlt in ~/.wp_env.' % ex)
    H = {'Authorization': 'Bearer ' + TOK}


# --- BEFUND_WF_V1 (27.11.2026, EW4 T2 Nachbesserung, Muster MUST_BEFUND_ZR_V1 aus zeitreihe.py) ---
# Ein Standort, an dem basis.anlage.pruefe() etwas meldet (seit Katalog V24 auch ein Kennwert verlust_kw_k ausserhalb oder keine Zahl), gilt nie als
# 'ohne Puffer' (WF_DING_V1) und laeuft in den Plan mit Puffer -- dort brach er an der ersten fehlenden Referenzstandort-Entity ab (z. B. 'B2-Schraube ... nicht
# lesbar') statt am wahren Grund. Jetzt haengt jeder ABBRUCH des Laufs an einem solchen Standort den ersten Befund an ('-- der Standort meldet n
# Befund(e) (pruefe), zuerst: ...'). Eine AUS-Zeile gibt es dort nicht (sie setzt einen Standort ohne Befund voraus). Ohne Befund (Referenzstandort) zeichengleich.
# Rueckweg: ein --zurueck e0212b.
def _wf_befund():
    """BEFUND_WF_V1: -> '' ohne Befund (der Abbruch-Text bleibt zeichengleich), sonst ' -- der Standort meldet n Befund(e) (pruefe), zuerst: ...'. Wirft nie."""
    try:
        _b = basis_anlage.pruefe()
        return (' -- der Standort meldet %d Befund(e) (pruefe), zuerst: %s' % (len(_b), str(_b[0])[:160])) if _b else ''
    except Exception as _ex:
        return ' -- Standort unlesbar: %s' % str(_ex)[:120]
# --- /BEFUND_WF_V1 ---


def main():
    """S7 (17.10.2026): der Lauf, der bis S7 auf Modulebene stand -- Selbsttest, vorbereiten(), Plan, Fortschreibung, Ausgabe."""
    global ERGEBNIS, FS, FS_ABGAS, FS_ERG, FS_KOLLEKTOR, GTI_Q, GUETE_P25, G_Q, HAUS_KW_K, HK_INFO, LAT, LON, OM, OM_ABRUF
    global OM_VERSATZ, PLAN_K, TAG_Q, TZ, T_Q, UID, _an0, _aq, _bh, _bn, _bv1, _e, _ex, _fa, _fk, _fl, _fq, _g, _g0, _gn, _gti_w
    global _h, _h72, _hkq, _hp, _jetzt, _kr, _nan0, _nenn, _nennq, _nq, _nz, _om, _pq, _pz, _r, _rp, _up, _x, abw, achse, alt_min
    global bedarf, bedarf_alt, best, best_ist, cfg, cl, d_best, dd, ex, fs_ab_txt, fs_brennt, fs_gel, fs_gti, fs_gti_alter_min
    global fs_ohne, fs_rest, fs_rw, fs_sol_txt, fs_solar, fs_solar_quelle, fs_tage, fs_txt, fs_zeiten, ghi, hk_g, hk_pumpe, host
    global i, iso, lauf, mqtt, ng_g, ng_pumpe, om, omj, p, p_t, plan, t_aussen, t_ist, t_korr, tage, ww_t
    if '--selftest' in ARGS:
        selftest()
    if '--eta-lesen' in ARGS:   # HK_FENSTER_V1: den Zwischenstand der ETA-Heizzeiten auffrischen (nach dem Schreiben an der ETA), ohne HA
        _pe = eta_lesen(30.0)
        print('ETA gelesen in %.1f s (Haus 30, NG 10 Anfragen; in der Kette hoechstens %.0f s)' % (_pe['dauer_s'], HK_F_BUDGET_S))
        _tmp = HK_F_CACHE + '.tmp'
        with open(_tmp, 'w') as _f:
            json.dump(_pe, _f)
        os.replace(_tmp, HK_F_CACHE)
        print('ETA-LESEN OK: %s' % json.dumps(_pe, ensure_ascii=True))
        return
    if _ohne('puffer') and ohne_puffer_mit_haus():   # WF_OHNE_PUFFER_V1: ohne Puffer, mit Gebaeude -- Waermebedarf aus Verlust je Kelvin (sonst AUS wie unten)
        return ohne_puffer_lauf()   # WF_OHNE_PUFFER_V1
    if _ohne('puffer') and nur_wetter():   # STROMHEIZUNG_PLAN_V1
        return ohne_puffer_lauf(wetter=True)
    if _ohne('puffer'):   # nur noch mit WETTER_UEBERALL = False -- WF_DING_V1: ohne Puffer hat der Waermeplan keinen Leser -- keine Frage an HA, keine Datei, nichts publiziert, rc 0
        print('AUS: kein Puffer an diesem Standort -- kein Waermeplan (der Verteiler rechnet ohne Puffer mit Groesse null), nichts gefragt, nichts publiziert')   # WF_DING_V1
        return   # WF_DING_V1
    if b2_regler_fehlen():   # WF_ANGABE_V1: Haus mit Puffer ohne die Regler des Referenzstandorts
        return ohne_puffer_lauf(True)
    vorbereiten()
    # Die Winterprobe (--winter) steht seit S7 in ~/werkzeug/winterprobe.py (gleicher Aufruf dort).
    if '--winter' in ARGS:
        raise SystemExit('ABBRUCH: --winter steht seit S7 in ~/werkzeug/winterprobe.py: ~/wp/bin/python -B ~/werkzeug/winterprobe.py --winter START TAGE')

    # 1) Zeitachse aus PLAN48 - nicht selbst erfinden
    plan = ha('/api/states/' + PLAN)['attributes']
    # --- GUETE_QUELLE_V1: das P25-Band aus dem Helfer, nicht aus einem Literal.
    # WEICH, weil guete hier nur ANGEZEIGT wird (Z1021 ERGEBNIS, Z773 Konsole):
    # unlesbar oder unplausibel -> None statt Abbruch des ganzen Laufs.
    try:
        if _ohne('pv'):   # WF_DING_V1: ohne PV kein Regler der Guete -- keine Frage an HA (ha() wirft SystemExit, das except unten faengt nur Exception)
            raise ValueError('keine PV an diesem Standort')   # WF_DING_V1
        _g = float(ha('/api/states/' + _rolle('regler.pv_guete_p25'))['state'])
        GUETE_P25 = _g if 0.5 <= _g <= 1.2 else None
    except (Exception, SystemExit):   # GUETE_VORGABE_V1: ein Haus ohne diesen Regler -- ha() bricht mit SystemExit ab, der Wert ist hier nur Anzeige
        GUETE_P25 = None
    print('guete = %s  [input_number.pv_guete_p25]'
          % ('%.3f' % GUETE_P25 if GUETE_P25 is not None else 'NICHT LESBAR'))
    achse = plan.get('zeiten') or []
    if len(achse) != 48:
        raise SystemExit('ABBRUCH: PLAN48 liefert %d Zeitpunkte statt 48.' % len(achse))
    print('Achse: %s .. %s  (%d Stunden, Lauf %s)'
          % (achse[0][:16], achse[-1][:16], len(achse), plan.get('lauf', '?')[:16]))

    # 2) Standort aus HA, nicht eintippen
    cfg = ha('/api/config')
    LAT, LON = cfg.get('latitude'), cfg.get('longitude')
    TZ = cfg.get('time_zone', 'Europe/Berlin')
    if LAT is None or LON is None or not (LAT or LON):   # ORT_ZEIGEN_V1
        raise SystemExit('ABBRUCH: /api/config liefert keine Koordinaten.')
    print('Standort aus HA: %.2f / %.2f  Zeitzone %s' % (LAT, LON, TZ))

    # 3) Open-Meteo: Temperatur, Einstrahlung und das echte Tagesmittel in einem Aufruf
    OM = om_url(LAT, LON, TZ)   # OM_URL_V1: eine Funktion, die --selftest mitrechnet
    # OM_RETRY_V5: DIES ist der Live-Pfad - hier haette der Retry von Anfang an
    # hingehoert. om_holen() betritt der Normalbetrieb nie (nur --winter).
    # SOLARTERM_V1: global_tilted_irradiance kommt aus DEMSELBEN Aufruf wie
    # t_aussen und ghi - eine Groesse, ein Feld, eine Konvention (Spez 2.4.3).
    # Gemessen am ECHTEN Endpunkt 28.08.: 96 Stundenwerte, 0 Luecken, W/m2.
    om = None   # WETTER_SPEICHER_V1: om_mit_speicher holt (om_get); bei einem Ausfall die gespeicherte Antwort
    _om_holen = None
    if '--ohne-om' in ARGS:   # WETTER_SPEICHER_V1: Probe des Speicher-Wegs am echten System, nur im Trockenlauf
        if '--publish' in ARGS:
            raise SystemExit('ABBRUCH: --ohne-om nur ohne --publish.')

        def _om_holen(u, was):
            raise SystemExit('ABBRUCH: %s mit --ohne-om nicht gefragt (Probe).' % was)
    omj, OM_ABRUF, WETTER_INFO = om_mit_speicher(OM, holen=_om_holen)
    if '--om-luecke' in ARGS:   # WETTER_SPEICHER_V1: Probe -- die frische Antwort ohne Temperaturen (Luecke), nur im Trockenlauf
        if '--publish' in ARGS:
            raise SystemExit('ABBRUCH: --om-luecke nur ohne --publish.')
        omj = dict(omj, hourly=dict(omj.get('hourly') or {}, temperature_2m=[None] * len((omj.get('hourly') or {}).get('time') or [])))
    for _ow in (1, 2):   # WETTER_SPEICHER_V1: besteht die frische Antwort Abdeckung, Stunde 0 oder Tagesmittel nicht, einmal mit dem Speicher
        try:
            # M12_ZEIT_V1: Schluessel (Rahmen der Antwort) und Strahlungsstempel an EINER Stelle,
            # om_felder() oben. SOLARTERM_V1 bleibt: defensiv mit .get - fehlt das Feld in der
            # Antwort, bleibt GTI_Q leer und der Solarzweig faellt sauber auf "aus". Ein KeyError
            # HIER wuerde den ganzen Lauf toeten, denn hier greift das except des Anbaus noch nicht.
            _om, OM_VERSATZ = om_felder(omj, TZ, ('temperature_2m', 'shortwave_radiation',
                                                  'global_tilted_irradiance'))
            T_Q, G_Q, GTI_Q = (_om['temperature_2m'], _om['shortwave_radiation'],
                               _om['global_tilted_irradiance'])
            PLAN_K = plan_schluessel(achse, OM_VERSATZ, TZ)   # Planstunden im Rahmen der Antwort
            dd = omj.get('daily', {})
            TAG_Q = {d: v for d, v in zip(dd.get('time', []), dd.get('temperature_2m_mean', []))
                     if v is not None}
            print('Open-Meteo: %d Stundenwerte, %d Tagesmittel' % (len(T_Q), len(TAG_Q)))

            t_aussen = auf_achse(achse, T_Q, 'Open-Meteo temperature_2m', PLAN_K)
            ghi = auf_achse(achse, G_Q, 'Open-Meteo shortwave_radiation', PLAN_K)

            # 4) ABNAHME 1 - die Prognose muss zur Messung passen, sonst ist die Quelle falsch
            _oa = _ohne('aussen')   # WF_DING_V1: ohne Ding am Platz aussen keine Messung -- die Prognose der Stunde 0 gilt ungeprueft (Abweichung 0)
            if _oa:   # WF_DING_V1
                print('Abnahme Stunde 0: ohne Aussenfuehler an diesem Standort (kein Ding am Platz aussen) -- die Prognose gilt ungeprueft')   # WF_DING_V1
            t_ist = t_aussen[0] if _oa else aussen_ist()   # WF_DING_V1; OHNE_VORLAGE_WF_V1
            abw = abs(t_aussen[0] - t_ist)
            print('Abnahme Stunde 0: Prognose %.1f gegen Messung %.1f Grad C -> Abweichung %.1f K'
                  % (t_aussen[0], t_ist, abw))
            if abw > T0_TOLERANZ_K:
                raise SystemExit('ABBRUCH: Abweichung %.1f K ueber der Toleranz von %.1f K.\n'
                                 '  Entweder stimmt der Standort nicht, die Zeitzone nicht, oder die\n'
                                 '  Zuordnung der Stunden ist verschoben. Eine schoene Zahl waere hier\n'
                                 '  schlimmer als keine.' % (abw, T0_TOLERANZ_K))

            # 5) Waermebedarf je Stunde. Tagesmittel UND Normierung kommen aus den vollen 24
            #    Stunden des Kalendertages, nicht aus den angeschnittenen Planstunden.
            #    M12_ZEIT_V1: Rechnung unveraendert nach bedarf_vektor() verlegt (Selbsttest).
            bedarf, tage = bedarf_vektor(PLAN_K, t_aussen, T_Q, TAG_Q)
            BEDARF_B2 = list(bedarf)   # WEITBLICK_V1: der B2-Bedarf der 48 h (Bezug fuer die Folgetage)
            break
        except SystemExit as _ex:
            if _ow == 2 or not WETTER_SPEICHER or WETTER_INFO.get('wetter_quelle') != 'live':
                raise
            print('WETTER_SPEICHER_V1: die frische Antwort ist unbrauchbar (%s) -- nehme die gespeicherte' % str(_ex).strip()[:120])

            def _om_holen(u, was, _g=str(_ex).strip()[:160]):
                raise SystemExit(_g)
            omj, OM_ABRUF, WETTER_INFO = om_mit_speicher(OM, holen=_om_holen)
    if WETTER_INFO.get('wetter_quelle') == 'live':
        WETTER_INFO['wetter_grund'] = wetter_merken(OM, omj, WETTER_INFO['wetter_stand'])
    # HK_MODELL_V1: Bedarf nur bei laufender ETA-Hauspumpe, Prognose auf den eigenen Fuehler. Fehler -> der alte Bedarf (oben), Grund im Sensor.
    HK_INFO = {'bedarf_quelle': 'B2-Tagesgang (HK_MODELL aus)'}
    if HK_MODELL:
        try:
            import urllib.parse as _up
            _jetzt = dt.datetime.now(dt.timezone.utc)
            _h = ha('/api/history/period/%s?filter_entity_id=%s&end_time=%s&minimal_response&no_attributes' % (
                _up.quote((_jetzt - dt.timedelta(hours=36)).isoformat()), HK_AUSSEN, _up.quote(_jetzt.isoformat())))
            _r = []
            for _x in (_h[0] if _h else []):
                try:
                    _r.append((dt.datetime.fromisoformat(_x['last_changed'].replace('Z', '+00:00')), float(_x['state'])))
                except (ValueError, KeyError, TypeError):
                    pass
            if len(_r) < 6:
                raise ValueError('Aussenfuehler-History hat nur %d Werte' % len(_r))
            _g0 = hk_daempfe(sorted(_r), _jetzt)
            _pz = ha('/api/states/' + HK_PUMPE)['state']
            _an0 = {'Ein': 1, 'Aus': 0}.get(_pz)
            _pq = 'Pumpe %s' % _pz
            if _an0 is None:
                _an0 = 1 if _g0 < (HK_EIN_C + HK_AUS_C) / 2 else 0
                _pq = 'Pumpe unlesbar (%s), aus gedaempft %.1f C angenommen %s' % (_pz, _g0, 'an' if _an0 else 'aus')
            t_korr = hk_korrigiert(achse, t_aussen)
            hk_pumpe, hk_g = hk_pumpe_plan(_g0, _an0, t_korr)
            _hkq = 'ETA-Auslegung'
            if HAUS_ETA:   # HAUS_KERN_V1: der gemessene Wert vor der Rechnung; HAUS_REGLER_V1: des Betreibers Regler als Rueckfall
                _hr = (HAUS_ETA_KW_K, 'ETA-Auslegung')
                if HAUS_REGLER:
                    try:
                        _hr = haus_regler_wert(ha('/api/states/' + HAUS_REGLER_EID).get('state'))
                    except (Exception, SystemExit) as _e:
                        _hr = (HAUS_ETA_KW_K, 'ETA-Auslegung (Regler unlesbar: %s)' % str(_e)[:40])
                try:
                    HAUS_KW_K, _hkq = haus_kern_wert(ha('/api/states/' + _rolle('aus.modell')).get('attributes') or {}, _hr)
                except (Exception, SystemExit) as _e:
                    HAUS_KW_K, _hkq = _hr[0], '%s (Kern unlesbar: %s)' % (_hr[1], str(_e)[:40])
                if _was_waere().get('kwk'):
                    HAUS_KW_K, _hkq = _was_waere()['kwk'], 'WAS-WAERE %.3f' % _was_waere()['kwk']
            bedarf_alt = bedarf
            hk_anteil, hk_mehr, _fen_q = hk_fenster_live(achse, t_korr, hk_g, hk_pumpe)   # HK_FENSTER_V1 + HAUS_NACHLADEN_V1, wirft nie
            bedarf = [round(b + m, 3) for b, m in zip(hk_bedarf(t_korr, hk_anteil), hk_mehr)]
            HK_INFO = {'bedarf_quelle': 'HK_MODELL_V1: %s, gedaempft %.1f C, Pumpe %d von 48 h, %s am eigenen Fuehler' % (_pq, _g0, sum(1 for f in hk_anteil if f > 0), ('Haus %.3f kW/K unter %.0f C (%s, HAUS_ETA_V1)' % (HAUS_KW_K, HAUS_T_REF, _hkq)) if HAUS_ETA else 'B2 je Stunde'),
                       'hk_pumpe': [1 if f > 0 else 0 for f in hk_anteil], 'bedarf_alt_48h_kwh': round(sum(bedarf_alt), 1),
                       'hk_fenster': (' . '.join(_fen_q) or 'aus')[:240], 'bedarf_nachlade_48h_kwh': round(sum(hk_mehr), 1)}
            print('HK_FENSTER_V1/HAUS_NACHLADEN_V1: %s' % HK_INFO['hk_fenster'])
            print('HK_MODELL_V1: %s . Bedarf 48 h %.1f kWh (alt %.1f)' % (HK_INFO['bedarf_quelle'], sum(bedarf), sum(bedarf_alt)))
            if NG_KREIS:   # NG_KREIS_V1: eigener Fehlerweg -- faellt der NG-Term aus, bleibt der Hausbedarf von HK_MODELL_V1
                try:
                    _gn = hk_daempfe(sorted(_r), _jetzt, NG_TAU_H)
                    _nz = ha('/api/states/' + NG_PUMPE)['state']
                    _nan0 = {'Ein': 1, 'Aus': 0}.get(_nz)
                    _nq = 'NG-Pumpe %s' % _nz
                    if _nan0 is None:
                        _nan0 = 1 if _gn < (NG_EIN_C + NG_AUS_C) / 2 else 0
                        _nq = 'NG-Pumpe unlesbar (%s), aus gedaempft %.1f C angenommen %s' % (_nz, _gn, 'an' if _nan0 else 'aus')
                    try:
                        _nenn = float(ha('/api/states/' + NG_NENN)['state']) / 1000.0
                        if not 1.0 <= _nenn <= 20.0:
                            raise ValueError('Nennheizlast %.1f kW ausserhalb 1..20' % _nenn)
                        _nennq = 'Nennheizlast ETA %.1f kW' % _nenn
                    except Exception as _e:
                        _nenn = NG_NENN_KW; _nennq = 'Nennheizlast %.1f kW (Festwert: %s)' % (NG_NENN_KW, str(_e)[:60])
                    _fk, _fq = 1.0, 'Kern-Faktor 1,0 (Kern hat noch keine NG-Rate)'
                    try:
                        _kr = ha('/api/states/' + _rolle('aus.modell'))['attributes'].get('ng_kreis_kwh_h')
                        if _kr is not None:
                            _fk = max(0.5, min(3.0, float(_kr) / ng_kw(NG_FAKTOR_T, _nenn)))
                            _fq = 'Kern-Faktor %.2f (Kern %.2f kWh je Pumpenstunde bei %.0f C)' % (_fk, float(_kr), NG_FAKTOR_T)
                    except Exception as _e:
                        _fq = 'Kern-Faktor 1,0 (Kern unlesbar: %s)' % str(_e)[:60]
                    if NG_V2 and HAUS_ETA:   # NG_V2: Kurve und Daempfung der ETA, Pumpe aus unter Soll 12
                        _p1, _p2, _pkq = ng_punkte(lambda e: ha('/api/states/' + e)['state'])
                        try:
                            _h2 = ha('/api/history/period/%s?filter_entity_id=%s&end_time=%s&minimal_response&no_attributes' % (
                                _up.quote((_jetzt - dt.timedelta(hours=72)).isoformat()), HK_AUSSEN, _up.quote(_jetzt.isoformat())))
                            _r2 = []
                            for _x in (_h2[0] if _h2 else []):
                                try:
                                    _r2.append((dt.datetime.fromisoformat(_x['last_changed'].replace('Z', '+00:00')), float(_x['state'])))
                                except (ValueError, KeyError, TypeError):
                                    pass
                            if len(_r2) < 6:
                                raise ValueError('nur %d Werte' % len(_r2))
                            _r2q = '72 h'
                        except Exception as _e:
                            _r2, _r2q = _r, '36 h (72 h unlesbar: %s)' % str(_e)[:40]
                        _gn = hk_daempfe(sorted(_r2), _jetzt, NG_TAU2_H)
                        _ngp, _ngfq = ng_fenster_par()   # NG_FENSTER_V1: Schwelle, Absenkung, Zeitfenster aus dem ETA-Zwischenstand
                        if _nq.startswith('NG-Pumpe unlesbar'):
                            _nan0 = 1 if _gn <= ng_aus_grenze(_p1, _p2, _ngp['aus']) else 0
                            _nq = 'NG-Pumpe unlesbar (%s), aus gedaempft %.1f C angenommen %s' % (_nz, _gn, 'an' if _nan0 else 'aus')
                        _ga = ng_aus_grenze(_p1, _p2, _ngp['aus'])
                        ng_pumpe, ng_g = pumpe_plan(_gn, _nan0, t_korr, NG_TAU2_H, _ga - NG_HYST_K, _ga)
                        if _ngp['slots'] is not None:   # NG_FENSTER_V1: im Fenster nach der Kurve, ausserhalb abgesenkt
                            ng_pumpe = ng_fenster_pumpe(ng_g, hk_fenster_absenk(achse, _ngp['slots']), _p1, _p2, _ngp['aus'], _ngp['absenk'])
                            if not _nq.startswith('NG-Pumpe unlesbar'):
                                ng_pumpe[0] = _nan0   # die laufende Stunde: der gemessene Zustand
                        HK_INFO['ng_fenster'] = _ngfq[:110]   # Attribut klein halten (Waermeplan-Sensor)
                        print('NG_FENSTER_V1: %s . Pumpe %d von %d h' % (_ngfq, sum(ng_pumpe), len(ng_pumpe)))
                    else:
                        ng_pumpe, ng_g = pumpe_plan(_gn, _nan0, t_korr, NG_TAU_H, NG_EIN_C, NG_AUS_C)
                    try:   # NG_AUFHEIZ_V1: Pumpenstunden der letzten 72 h
                        _hp = ha('/api/history/period/%s?filter_entity_id=%s&end_time=%s&minimal_response&no_attributes' % (
                            _up.quote((_jetzt - dt.timedelta(hours=72)).isoformat()), NG_PUMPE, _up.quote(_jetzt.isoformat())))
                        _rp = [(dt.datetime.fromisoformat(x['last_changed'].replace('Z', '+00:00')), x['state']) for x in (_hp[0] if _hp else []) if 'last_changed' in x]
                        if not _rp:
                            raise ValueError('NG-Pumpe ohne History')
                        _h72 = pumpen_stunden(_rp, _jetzt - dt.timedelta(hours=72), _jetzt)
                        _aq = 'Aufheizen: %.1f Pumpenstunden in 72 h' % _h72
                    except Exception as _e:
                        _h72 = NG_AUFHEIZ_H; _aq = 'Aufheizen aus (History unlesbar: %s)' % str(_e)[:50]
                    _fa = ng_aufheiz(_h72, ng_pumpe)
                    _fl = [round(min(4.0, _fk * x), 3) for x in _fa]
                    _bv1 = bedarf
                    bedarf, _bh, _bn = hk_bedarf_v2(t_korr, hk_anteil, ng_pumpe, _nenn, _fl, tagesmittel_je_stunde(achse, t_korr))
                    _bh = [round(h + m, 3) for h, m in zip(_bh, hk_mehr)]; bedarf = [round(b + m, 3) for b, m in zip(bedarf, hk_mehr)]   # HAUS_NACHLADEN_V1
                    _fq = '%s . %s, Faktor jetzt %.2f' % (_fq, _aq, _fl[0])
                    if NG_V2 and HAUS_ETA:   # NG_V2: Menge Leerlauf + Heizteil; der Aufheiz-Zuschlag wirkt nur auf den Heizteil
                        _bn = [round(pn * ng_stunde_v2(g, _p1, _p2, _nenn, fa), 3) for pn, g, fa in zip(ng_pumpe, ng_g, _fa)]
                        bedarf = [round(h + n, 3) for h, n in zip(_bh, _bn)]
                        try:
                            _krs = '%.2f' % float(_kr)
                        except Exception:
                            _krs = '-'
                        _nq = '%s, aus ueber %.1f C (Daempfung aus %s)' % (_nq, _ga, _r2q)
                        _fq = '%s . Leerlauf %.2f kWh/h, Soll jetzt %.1f C . %s . Kern %s kWh je Pumpenstunde (nur Anzeige)' % (
                            _pkq, NG_LEER_KWH, ng_soll(_gn, _p1, _p2), _aq, _krs)
                    HK_INFO.update({'ng_pumpe': ng_pumpe, 'bedarf_haus_48h_kwh': round(sum(_bh), 1), 'bedarf_ng_48h_kwh': round(sum(_bn), 1),
                                    'bedarf_v1_48h_kwh': round(sum(_bv1), 1),
                                    'ng_quelle': ('%s: %s, gedaempft %.1f C (tau %.1f h), Pumpe %d von 48 h . %s . %s'
                                                  % ('NG_V2' if (NG_V2 and HAUS_ETA) else 'NG_KREIS_V1', _nq, _gn, NG_TAU2_H if (NG_V2 and HAUS_ETA) else NG_TAU_H, sum(ng_pumpe), _nennq, _fq))[:300]})
                    print('NG: %s . Bedarf 48 h %.1f kWh (Haus %.1f, NG %.1f; ohne NG-Term %.1f)' % (
                        HK_INFO['ng_quelle'], sum(bedarf), sum(_bh), sum(_bn), sum(_bv1)))
                except (Exception, SystemExit) as _ex:
                    HK_INFO['ng_quelle'] = ('Rueckfall ohne NG-Term: %s' % _ex)[:160]
                    print('NG_KREIS_V1 RUECKFALL: %s' % _ex)
        except (Exception, SystemExit) as _ex:
            HK_INFO = {'bedarf_quelle': ('Rueckfall B2-Tagesgang: %s' % _ex)[:160]}
            print('HK_MODELL_V1 RUECKFALL: %s' % _ex)

    # 6) Startzustand Puffer und WW
    p_t = [zahl(e) for e in ETA_PUFFER]
    if min(p_t) < WASSER_AB_C:
        raise SystemExit('ABBRUCH: ein Pufferfuehler meldet %.0f Grad C' % min(p_t))   # NULL_AUSSETZER_V1: wie ein Fuehler, der gar nichts meldet
    fue = puffer_fuehler(p_t); best = bestand_fuehler(p_t, fue)   # PUFFER_BILD_V1
    try:
        ww_t = zahl(ETA_WW)
        if ww_t < WASSER_AB_C:
            raise SystemExit('%s meldet %.0f Grad C' % (ETA_WW, ww_t))   # NULL_AUSSETZER_V1
    except SystemExit as ex:
        ww_t = None
        print('Hinweis WW: %s' % ex)

    # 7) ABNAHME 2 - nachgerechneter Bestand gegen den Helfer
    try:
        best_ist = zahl(BESTAND_GEGEN)
        d_best = abs(best - best_ist)
        print('Abnahme Bestand: nachgerechnet %.1f gegen Helfer %.1f kWh -> Differenz %.2f kWh'
              % (best, best_ist, d_best))
        if d_best > 1.0:
            print('  !! ueber 1 kWh Differenz - die Rechenvorschrift oder die Fuehlerwahl')
            print('     stimmt nicht mit dem Helfer ueberein. NICHT weiterverwenden, bis geklaert.')
    except SystemExit as ex:
        print('Abnahme Bestand nicht moeglich: %s' % ex)

    # 8) Ausgabe
    print()
    print('Startzustand:  Puffer oben %.1f / mitte %.1f / unten %.1f Grad C  = %.1f kWh'
          % (p_t[0], p_t[1], p_t[2], best))
    print('               WW %s' % ('%.1f Grad C' % ww_t if ww_t is not None else 'nicht lesbar'))
    print('Tagesmittel:   %s' % '  '.join('%s %.1f C -> %.0f kWh/Tag'
                                          % (d[5:], tm, tagesbedarf(tm))
                                          for d, tm in sorted(tage.items())))
    print('quelle = open-meteo | guete = %s  [aus input_number.pv_guete_p25]'
          % ('%.2f' % GUETE_P25 if GUETE_P25 is not None else 'nicht lesbar'))
    print()
    print('  Stunde        t_aussen   ghi   bedarf_kwh')
    for i, iso in enumerate(achse):
        if i % 3 and i not in (0, 47):
            continue
        print('  %s   %6.1f %5.0f %8.3f' % (iso[5:16], t_aussen[i], ghi[i], bedarf[i]))
    print('  (jede dritte Stunde gezeigt - der volle Vektor steht im JSON)')
    print()
    print('Summe Waermebedarf ueber 48 h: %.1f kWh_th' % sum(bedarf))
    print('Groesster Stundenwert: %.3f kWh_th | kleinster: %.3f' % (max(bedarf), min(bedarf)))

    # ---------------------------------------------------------------- FORTSCHREIBUNG_V1
    # Reichweite des Puffers ueber die Planachse. Der Rechenkern steht in
    # ~/fortschreibung.py (43 Pruefungen, 4 beissende Gegenproben); hier stehen nur
    # die Live-Werte, der Aufruf und die Ausgabe.
    #
    # GRUNDREGEL DIESES ANBAUS: er darf den Wirt nicht gefaehrden. Faellt ein
    # Live-Wert aus, entfaellt NUR der WP-Vorschlag - nie der Bedarfsvektor, der
    # seit dem 29.07. im Schatten laeuft. Deshalb wird jeder zahl()-Aufruf gefangen,
    # obwohl zahl() bewusst hart abbricht: sein Abbruch ist fuer den Aufrufer
    # gedacht, der ohne den Wert nichts kann - dieser hier kann.
    FS_ABGAS = _rolle('kessel.abgas_c')
    FS_KOLLEKTOR = _rolle('solar.kollektor_c')
    FS_ERG = {}
    FS = None
    try:
        if HOME not in sys.path:
            sys.path.insert(0, HOME)
        import fortschreibung as FS
    except ImportError as ex:
        print('Fortschreibung: ~/fortschreibung.py nicht importierbar (%s).' % ex)
        print('                Die Reichweite entfaellt, alles andere rechnet weiter.')


    if FS is not None:
        try:
            fs_zeiten = [naiv(x) for x in achse]
            if not fs_zeiten or not hasattr(fs_zeiten[0], 'hour'):
                raise ValueError('naiv() liefert kein datetime: %r' % (fs_zeiten[:1],))

            # --- laufender Abbrand ------------------------------------------------
            fs_rest = 0.0
            fs_brennt = None
            _bl = basis_anlage.angabe('holzkessel', 'ladung_kwh'); _bh = sum(bedarf[:24]) / 24.0
            fs_dauer, fs_dauer_q, fs_gemessen = brenn_messung(_bl, _bh)   # BRENNDAUER_V1: ohne Messung oder ohne ladung_kwh hier wie bisher 12,7 kWh/h ueber 6 h
            fs_rate = FS.ABBRAND_KWH_H if not fs_gemessen else max(0.25 * _bl / fs_dauer, _bl / fs_dauer - _bh)
            try:
                fs_brennt = zahl(FS_ABGAS) > FS.ABGAS_AN_C
                if fs_brennt:
                    fs_rest = _fs_abbrand_rest_h(fs_dauer)
            except SystemExit as ex:
                print('Fortschreibung: Abgas nicht lesbar, Abbrand = 0. %s' % ex)
            brenn_lernen(fs_brennt, best, '--publish' in ARGS)

            # --- Solarthermie: SOLARTERM_V1, Kollektorbilanz mit Verlustschwelle --
            # Der alte Term (Kollektor > 40 C -> 0,7 kWh in Stunde 0) ist widerlegt:
            # gemessen sind im Hochsommer 23,4 kWh/Tag in den Puffer (MASTER 79/81).
            # Er bleibt als Parameter im Kern, wird hier aber nicht mehr benutzt -
            # fs_solar bleibt 0,0, den Zufluss rechnet jetzt gti.
            #
            # 🔴 Der GTI-Vektor wird HIER gebaut, nicht auf Modulebene neben ghi:
            # auf_achse() bricht bei einer Luecke mit SystemExit ab (Z107-109), und
            # auf Modulebene risse das den Wirt mit - samt Bedarfsvektor. Hier faengt
            # ihn das except weiter unten. Der Anbau darf den Wirt nicht gefaehrden.
            fs_solar = 0.0
            fs_gti = None
            fs_tage = None
            fs_solar_quelle = 'aus'
            fs_gti_alter_min = None
            try:
                if not GTI_Q:
                    raise ValueError('global_tilted_irradiance fehlt in der Antwort')
                if WETTER_INFO.get('wetter_quelle') == 'Speicher' and WETTER_INFO.get('wetter_alter_h', 0.0) > WETTER_SOLAR_MAX_H:
                    WETTER_INFO['wetter_solar'] = 'aus (Speicher %.0f h alt, Grenze %.0f h)' % (WETTER_INFO.get('wetter_alter_h'), WETTER_SOLAR_MAX_H)
                    raise ValueError('WETTER_SPEICHER_V1: Sonne aus dem Speicher ist %.0f h alt (Grenze %.0f h) -- keine alte Sonne im Plan'
                                     % (WETTER_INFO.get('wetter_alter_h'), WETTER_SOLAR_MAX_H))
                # M12_ZEIT_V1: GTI_Q traegt schon den Stundenbeginn (om_felder) - die
                # Planstunde [t, t+1) bekommt das Mittel ueber genau diese Stunde.
                _gti_w = auf_achse(achse, GTI_Q, 'Open-Meteo global_tilted_irradiance',
                                   PLAN_K)
                # W/m2 -> kWh/m2/h. GENAU EINE Stelle. Dieselbe Umrechnung rechnet
                # die Eichsonde (~/sonde_solar_eich.py Z104), gegen die P und Q
                # geeicht sind - Eichung und Laufzeit in derselben Einheit.
                fs_gti = [x / 1000.0 for x in _gti_w]
                # Kalendertag je Stunde: der Abschlag gilt JE TAG, und ein 48-h-Lauf
                # deckt drei angebrochene Tage ab.
                fs_tage = [d.toordinal() for d in fs_zeiten]
                fs_solar_quelle = 'gti'
                fs_gti_alter_min = round((dt.datetime.now() - OM_ABRUF).total_seconds()
                                         / 60.0, 1)
            except (Exception, SystemExit) as ex:
                # KEIN Median-Ersatz, kein Rueckfall auf den alten Term: eine
                # erfundene Sonne hebt die Reichweite in der GEFAEHRLICHEN Richtung
                # (Spez 2.4.1 und 5). Der Term ist dann 0 - und sagt es im Statusfeld
                # solar_quelle, nicht nur in diesem print (Divergenz 99).
                fs_gti = None
                fs_tage = None
                fs_solar = 0.0
                fs_solar_quelle = 'aus'
                print('Fortschreibung: GTI nicht nutzbar, Solarterm = 0. %s: %s'
                      % (type(ex).__name__, ex))

            # --- der eine Lauf (FS_WP_V2: der WP-Vorschlag ist gestrichen) ---------
            fs_ohne = FS.lauf(best, bedarf, t_aussen=t_aussen,
                              abbrand_rest_h=fs_rest, solar_erste_stunde=fs_solar,
                              gti_kwh=fs_gti, solar_tage=fs_tage, abbrand_kwh_h=fs_rate)
            fs_rw = FS.reichweite(fs_ohne['bestand'], fs_zeiten)
            fs_gel = FS.letzte_gelegenheit(fs_zeiten, fs_rw['von'])
            fs_txt = FS.holz_text(fs_rw, fs_gel)

            # --- Ausgabe ----------------------------------------------------------
            print()
            print('Fortschreibung:  Start %.1f kWh = %.1f Grad C mittlere '
                  'Puffertemperatur' % (best, FS.t_aus_bestand(best)))
            print('                 Stehverlust %.1f kWh ueber 48 h  '
                  '[Modell, 50-70 C gestuetzt, T_BEZUG %.1f]'
                  % (sum(fs_ohne['stehverlust']), FS.T_BEZUG))
            if fs_brennt and fs_rest > 0.0:
                fs_ab_txt = 'laeuft, noch %.1f h' % fs_rest
            elif fs_brennt:
                fs_ab_txt = ('laeuft, aber Restdauer nicht ermittelbar - '
                             'Zufluss 0, nicht geraten')
            else:
                fs_ab_txt = 'aus'
            # SOLARTERM_V1: eine 0 muss deutbar sein - brutto und Abschlag stehen
            # daneben, und die Quelle sagt, ob der Term ueberhaupt gerechnet hat.
            if fs_solar_quelle == 'gti':
                fs_sol_txt = ('%.1f kWh in den Puffer (brutto %.1f - Abschlag %.1f) '
                              '[gti, %s min alt]'
                              % (sum(fs_ohne['solar']), sum(fs_ohne['solar_brutto']),
                                 sum(fs_ohne['solar_abschlag']), fs_gti_alter_min))
            else:
                fs_sol_txt = '0,0 kWh - GTI nicht nutzbar [quelle %s]' % fs_solar_quelle
            print('                 Abbrand %s | Solar %s' % (fs_ab_txt, fs_sol_txt))
            print('                 Reichweite ohne WP: State %d h, Band %d bis %d h'
                  % (fs_rw['h'], fs_rw['h_frueh'], fs_rw['h_spaet']))
            print('  %s' % fs_txt)

            _ab_uhr, _ab_v = abbrand_uhr(fs_ohne['abbrand'], fs_brennt, fs_rest, achse, fs_rate)   # ABBRAND_UHR_V1
            FS_ERG = {
                'bestand_kwh': [round(x, 2) for x in fs_ohne['bestand']],
                'stehverlust_kwh': [round(x, 3) for x in fs_ohne['stehverlust']],
                'solar_kwh': [round(x, 3) for x in fs_ohne['solar']],
                'abbrand_kwh': _ab_uhr,
                'abbrand_laeuft': bool(fs_brennt),
                'abbrand_rest_h': round(fs_rest, 2), 'brenn_gemessen_h': fs_dauer if fs_gemessen else None, 'brenn_quelle': '%.2f h, %s' % (fs_dauer, fs_dauer_q),
                'abbrand_uhr': ('ab Stunde 0 + %.2f h' % _ab_v) if _ab_v is not None else 'wie der Kern (ab jetzt)',
                'reichweite_h': fs_rw['h'],
                'reichweite_offen': bool(fs_rw['offen']),
                'reichweite_von': _fs_iso(fs_rw['von']),
                'reichweite_bis': _fs_iso(fs_rw['bis']),
                'letzte_gelegenheit': _fs_iso(fs_gel),
                'holz_text': fs_txt,
                'steh_bezug_c': FS.T_BEZUG,
                # SOLARTERM_V1 - ohne solar_brutto_kwh ist eine 0 in solar_kwh nicht
                # deutbar (Spez 4). solar_quelle und gti_alter_min sind der
                # Fehlerkanal des Solarzweigs (Divergenz 99): ein STATUSFELD im
                # Sensor, nicht ein print in ein Log, das jeder Lauf ueberschreibt.
                # ⚠️ Das Feld heisst solar_abschlag_kwh und NICHT solar_ww_kwh: der
                # WW-Vorrang steckt bereits implizit in P und Q, weil gegen den
                # Puffer geeicht wurde (Spez 2.4.6). Wer es als WW-Term liest,
                # zaehlt zweimal.
                'solar_brutto_kwh': [round(x, 3) for x in fs_ohne['solar_brutto']],
                'solar_abschlag_kwh': [round(x, 3) for x in fs_ohne['solar_abschlag']],
                'solar_unten_c': [round(x, 1) for x in fs_ohne['solar_unten_c']], 'solar_verlust_kwh_k': round(FS.SOLAR_Q, 4),   # SOLAR_BOILER_V1: der Verteiler rechnet damit nach, was gegen einen waermeren Boiler uebrig bleibt
                'solar_quelle': fs_solar_quelle,
                'gti_alter_min': fs_gti_alter_min,
            }
        except (Exception, SystemExit) as ex:
            # SystemExit MUSS mitgefangen werden: ha() und zahl() brechen so ab,
            # und SystemExit erbt von BaseException, nicht von Exception. Ohne
            # diesen Zusatz koennte ein HTTP-Fehler in der History-Abfrage den
            # ganzen Cron-Lauf toeten - und mit ihm den Bedarfsvektor, der seit
            # dem 29.07. im Schatten laeuft. Der Anbau darf den Wirt nicht
            # gefaehrden.
            FS_ERG = {}
            print('Fortschreibung: FEHLGESCHLAGEN (%s: %s). Die Waermefelder sind '
                  'davon unberuehrt.' % (type(ex).__name__, ex))


    ERGEBNIS = {'lauf': plan.get('lauf'), 'zeiten': achse, 't_aussen': t_aussen, 'ghi': ghi,
                'waermebedarf_kwh': bedarf, 'puffer_t': p_t, 'puffer_fuehler': fue, 'puffer_fuehler_von': list(PUFFER_VON), 'puffer_kwh': round(best, 2),
                'ww_t': ww_t, 'quelle': 'open-meteo', 'guete': GUETE_P25,
                'bedarf_48h_kwh': round(sum(bedarf), 1), 'bedarf_24h_kwh': round(sum(bedarf[:24]), 1)}   # NG_KREIS_V1: bedarf_24h_kwh = sensor.wp_bedarf_heute_kwh
    ERGEBNIS.update(HK_INFO)   # HK_MODELL_V1: bedarf_quelle, hk_pumpe (48 x 0/1), bedarf_alt_48h_kwh
    ERGEBNIS.update(FS_ERG)
    if FUEHLER_TOT: ERGEBNIS['fuehler_tot'] = '; '.join(FUEHLER_TOT)   # WF_FUEHLER_TOT_V1, PUFFER_BILD_V1: auch hier
    if OHNE_VORLAGE:   # OHNE_VORLAGE_WF_V1: nur mit Ersatz
        ERGEBNIS['ohne_vorlage'] = '; '.join(OHNE_VORLAGE)
    ERGEBNIS.update(weit_felder(omj, TZ, TAG_Q, bedarf, BEDARF_B2, dt.datetime.now(dt.timezone.utc)))   # WEITBLICK_V1: Folgetage und Schnee, wirft nie
    ERGEBNIS.update(WETTER_INFO)   # WETTER_SPEICHER_V1: wetter_quelle, wetter_stand, wetter_alter_h, wetter_reicht_bis, wetter_solar, wetter_grund
    ERGEBNIS.update(wetter_tafel(omj, TZ, dt.datetime.now(dt.timezone.utc), t_aussen[0], WETTER_INFO.get('wetter_stand')))   # WETTER_UEBERALL_V1, wirft nie
    # --- WFZEIT_V1 (30.07.2026) ---
    # Der Sensor konnte sein eigenes Alter nicht ausweisen. Das Feld lauf stammt aus
    # PLAN48 und ist dort auf die volle Stunde gerundet - ein 45 Minuten alter Wert
    # sah aus wie ein frischer. Am 30.07. stand deshalb ein eingefrorener Sensor
    # 90 Minuten unbemerkt auf der Front (Chronik Paragraph 7.2, L156), und
    # expire_after hat den Fall nicht gefangen (Ursache offen).
    # Die Zeile steht hinter dem update, damit sie in BEIDEN Ausgaengen landet:
    # im MQTT-Attribut-Topic und in der JSON-Datei.
    ERGEBNIS['publiziert_um'] = dt.datetime.now().astimezone().isoformat(timespec='seconds')
    # --- /WFZEIT_V1 ---   # FORTSCHREIBUNG_V1 - leeres Dict, wenn sie ausfiel

    if '--json' in ARGS:
        p = ARGS[ARGS.index('--json') + 1]
        open(p, 'w').write(json.dumps(ERGEBNIS, indent=1))
        print('JSON: %s' % p)

    # ---------------------------------------------------------------- Schattenbetrieb
    # Publiziert einen EIGENEN Sensor. Ueberschreibt nichts, schaltet nichts, fasst
    # zeitreihe.py nicht an. Ruckweg: leere retained Nachricht auf das Discovery-Topic.
    if '--publish' in ARGS:
        # Fail-safe: ein alter Plan darf keine frischen Felder vortaeuschen.
        ha_noch_da()
        alt_min = 9999
        try:
            lauf = dt.datetime.fromisoformat(plan.get('lauf'))
            alt_min = (dt.datetime.now(lauf.tzinfo) - lauf).total_seconds() / 60.0
        except (TypeError, ValueError):
            pass
        if alt_min > 60:
            raise SystemExit('ABBRUCH: PLAN48 ist %.0f min alt (Grenze 60). Nichts publiziert -\n'
                             '  lieber kein Sensor als ein Sensor mit alter Zeitachse.' % alt_min)
        print()
        print('PUBLISH: PLAN48 ist %.0f min alt, im Rahmen.' % alt_min)
        if _SCHATTEN and (not _MELDET or _UEBER_TOR):   # SCHATTEN_REST_V1: kein paho, keine Verbindung -- der Client legt beim disconnect beim Tor ab; MELDEN_APP_V1: nur ohne ES_MELDET; MELDEWEG_V1: oder ohne MQTT-Broker durch das Schreibtor
            import schatten_rest as mqtt   # SCHATTEN_REST_V1
            cl = mqtt.Client()   # SCHATTEN_REST_V1
            host = cl.ziel   # SCHATTEN_REST_V1: die Zeile 'Broker ...' nennt das Tor
            print('  SCHATTEN_REST_V1: kein MQTT, Ablage beim Tor')   # SCHATTEN_REST_V1
        else:   # SCHATTEN_REST_V1: der Rechner wie bisher
            melden_pruefen()   # MELDEN_APP_V1: meldet die App ohne Zugang -- ABBRUCH, nie die Vorgabe-Adresse
            import paho.mqtt.client as mqtt
            try:
                cl = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
                print('  paho API VERSION2')
            except AttributeError:
                cl = mqtt.Client()
                print('  paho Alt-API (vor 2.0)')
            if E.get('MQTT_USER'):
                cl.username_pw_set(E['MQTT_USER'], E.get('MQTT_PASS', ''))
            from basis.publish import mqtt_host   # MQTT_HOST_AUS_HASS_V1 (A7): ohne MQTT_HOST der Host von HASS_URL, nie eine feste Adresse
            host = mqtt_host(E)   # MQTT_HOST_AUS_HASS_V1
            cl.connect(host, int(E.get('MQTT_PORT', 1883)), 30)
        cl.loop_start()
        UID = 'waermeplan_48h'
        cfg = {'name': 'Waermeplan 48h', 'unique_id': 'waermefelder_' + UID,
               'state_topic': 'waermefelder/state', 'json_attributes_topic': 'waermefelder/attr',
               'unit_of_measurement': 'kWh', 'state_class': 'measurement',
               'value_template': '{{ value_json.bedarf_48h_kwh }}', 'expire_after': 2400,
               'device': {'identifiers': ['waermefelder'], 'name': 'Waermefelder (B2.5 Schatten)',
                          'manufacturer': 'LXC107'}}
        cl.publish('homeassistant/sensor/waermefelder/%s/config' % UID,
                   json.dumps(cfg), retain=True)
        cl.publish('waermefelder/state',
                   json.dumps({'bedarf_48h_kwh': ERGEBNIS['bedarf_48h_kwh']}), retain=True)
        cl.publish('waermefelder/attr', json.dumps(ERGEBNIS), retain=True)
        cl.loop_stop()
        cl.disconnect()
        print('  Broker %s | 3 Topics retained geschrieben' % host)
        print('  State: %.1f kWh_th ueber 48 h' % ERGEBNIS['bedarf_48h_kwh'])
        print()
        print('  ABNAHME - die entity_id wird GEMESSEN, nicht geraten (Falle 5):')
        print('    Device "Waermefelder (B2.5 Schatten)" + Name "Waermeplan 48h"')
        print('    Erwartung: sensor.waermefelder_b2_5_schatten_waermeplan_48h')
        print('    Pruefen in den Entwicklerwerkzeugen: existiert die Entity, hat')
        print('    waermebedarf_kwh 48 Werte, ist lauf frisch?')
        print()
        print('  RUECKWEG (Prosa, nicht ausfuehren, solange der Sensor gewollt ist):')
        print('    eine LEERE retained Nachricht auf')
        print('    homeassistant/sensor/waermefelder/%s/config' % UID)
        print('    entfernt die Discovery, danach verschwindet die Entity aus HA.')
    else:
        print()
        print('DRY RUN - es wurde nichts publiziert und nichts im System geaendert.')
        print('  Mit --publish wird ein EIGENER Sensor angelegt (nichts ueberschrieben).')


if __name__ == '__main__':
    try:   # BEFUND_WF_V1: ein ABBRUCH an einem Standort mit Befund nennt den ersten Befund (ohne Befund zeichengleich)
        main()
    except SystemExit as _sx:   # BEFUND_WF_V1
        if isinstance(_sx.code, str) and _sx.code.startswith('ABBRUCH'):
            raise SystemExit(_sx.code + _wf_befund())
        raise
