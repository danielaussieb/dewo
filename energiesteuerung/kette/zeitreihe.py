#!/usr/bin/env python
# zeitreihe.py - DER STUNDEN-KERN (Schicht 2) + Baseline-Simulator (Schicht 3, Baseline).
# Plan: claude/ENERGIE_ORCHESTRIERUNG_PLAN.md (P1) + claude/AMPEL_V4_STUNDEN_KONZEPT.md
# Probe-verifiziert 20.07.: Tibber 24+24 Slots / LTS grundlast 167 h/Woche / Deckel 80 eingerastet.
#
# Baut die kanonische 48h-Tabelle  PV(h) x Last(h) x Preis(h) x WP(h) x Batterie-Constraints
# und simuliert sie vorwaerts. Ergebnisse: Datei + Log IMMER, MQTT-Sensoren wenn Creds da.
#
# PV(h)-Quelle, dreistufig (Auto-Detect, wird geloggt):
#   1. HA-WS energy/solar_forecast (die Kurve des Energie-Dashboards, wh je Stunde)
#   2. evcc REST /api/tariff/solar (wenn EVCC_URL in ~/.wp_env)
#   3. Formfallback: Rest-/Morgen-kWh sonnenstandsgeformt verteilt (grob, wird markiert)
#
# Aufruf:   ~/wp/bin/python ~/zeitreihe.py            (einmal, mit Ausgabe)
#           ~/wp/bin/python ~/zeitreihe.py --cron     (still, fuer Cron */15)
#           ~/wp/bin/python ~/zeitreihe.py --selftest (synthetischer Rechen-Check, kein HA)
#           --profil-neu   Lastprofil neu rechnen (sonst 1x/Tag automatisch)
#           --no-mqtt      MQTT auch bei vorhandenen Creds ueberspringen
# Cron:     */15 * * * *  ~/wp/bin/python ~/zeitreihe.py --cron >> ~/zeitreihe/cron.log 2>&1
# ~/.wp_env: HASS_URL HASS_TOKEN TIBBER_TOKEN  [MQTT_USER MQTT_PASS MQTT_HOST] [EVCC_URL]
#
# REINE ANZEIGE/PLANUNG - schaltet nichts (Schicht-4-Exekutoren bleiben souveraen).
# ROLLEN_ZR_V1 (10.11.2026, e1011a, OPTIMIEREN 4 Schritt 3 = Zielbild E1): die Entities ueber Rollen aus ~/anlage (Katalog V7 der Nacht);
#   fehlt eine Rolle am Standort, fragt der Kern eine Entity, die es nicht gibt (wie ein toter Sensor: der Vorgabewert der Stelle,
#   in MUST der Abbruch). sun.sun bleibt fest: HAs eigene Sonnen-Entity, an jedem Standort gleich benannt, kein Geraet. Rechnung gleich.
# ZR_DING_V1 (12.11.2026, Block U8a Zulieferer): ein Standort ohne Ding am Platz hausakku hat keinen Hausakku -- Groesse null statt Abbruch.
#   MUST fragt dann weder Ladezustand noch Floor des Hausakkus (bis hier: ABBRUCH, kein Plan, nach 45 min stand die ganze Kette); die
#   Simulation rechnet mit Kapazitaet 0 (soc 0, floor 0, deckel 100, eta 1: nichts geht hinein, nichts heraus). Ein unlesbarer Standort
#   oder einer, an dem pruefe() etwas meldet, ist nie 'ohne Hausakku' (MUST wie vorher, tot ist nicht fehlend). Die Felder, die der
#   Verteiler liest (zeiten, pv_w, last_w, preis, guete, tage, profil_kw, publiziert_um), haengen nicht am Akku. Referenzstandort: Rechnung gleich.
#   Speicher ohne Platz rechnet die Simulation nicht mit (nur Anzeige; der Verteiler rechnet sie selbst). Rueckweg: ein --zurueck.
# KALTSTART_ZR_V1 (14.11.2026, EW3 par. 3 T3): ein NEUER Standort (hier lag nie ein gemessenes Lastprofil, ~/zeitreihe/lastprofil.json fehlt)
#   mit weniger als PROFIL_MIN_ZEILEN = 100 Stunden Langzeitstatistik (bis hier ABBRUCH, kein Plan) rechnet das Lastprofil aus der ANGABE DES
#   STANDORTS: Kennwert grundlast_w (W) oder jahresverbrauch_kwh (kWh im Jahr -> kWh x 1000 / 8760 W) am Ding am Platz netz (anlage.json).
#   Je Schluessel (Wochenende, Stunde) mit n gemessenen Stunden gilt Anteil gemessen = n / (n + STARTPROFIL_N0), der Rest ist die Angabe;
#   ab 100 Zeilen gemessen, Schluessel ohne Messung dann die Angabe statt 450 W (nur mit Angabe; ohne Angabe wie vorher). War das Profil
#   hier schon einmal gemessen, ist die Lastquelle tot oder tragen die Zeilen keinen Wert: FEHLER, rc 1, kein Plan wie vorher (tot ist nie
#   'fehlt'). Ohne gueltige Angabe ebenso. Status: Attribut last_quelle des Plan-Sensors ('OK: gemessen' | 'OK: gemessen, k von 48 ...' |
#   'ZU WENIG: Startprofil ...') und je Kaltstart-Lauf eine Zeile HINWEIS im Fehlerkanal (cron.log). Rueckweg: ein --zurueck.
#   KALT_WEITER_V1 (23.12.2026, unten) loest davon ab: 'schon gemessen', tote Lastquelle und Zeilen ohne Wert halten den Plan nicht mehr an.
# PREIS_FEST_ZR_V1 (23.11.2026, EW3 T1 "Preis ohne Tibber", Verteiler V125 PREIS_FEST_V1): ein Standort OHNE die Rolle preis.tibber und MIT dem Kennwert
#   bezug_ct_kwh am Ding am Platz netz (Katalog V22, basis.anlage.kennwert) rechnet die Preisreihe mit diesem festen Tarif (ct -> EUR/kWh, jede Stunde und
#   jedes Viertel des Horizonts gleich), ohne die Tibber-API zu fragen und ohne Fehlerzeile; preis_quelle 'FESTER TARIF x ct/kWh (Angabe des Standorts)'.
#   Mit der Rolle (Referenzstandort) oder ohne Kennwert wie bisher (Tibber direkt, sonst 'FALLBACK 0.30' mit Fehlerzeile); ein kaputter Kennwert oder ein unlesbarer
#   Standort ebenso, der Grund steht in der Fehlerzeile. Die Leser der Reihe (byd_manager, ecoflow_ost_manager, Verteiler) bleiben. Rueckweg: ein --zurueck.
# MUST_BEFUND_ZR_V1 (23.11.2026, EW3 T1, Nachbesserung Zweitpruefer B2): ein Standort, an dem pruefe() etwas meldet, gilt nie als 'ohne Hausakku' (ZR_DING_V1)
#   und bricht am MUST ab -- seit ANLAGE_V15 auch bei einem Kennwert-Befund am Platz netz (ausserhalb, keine Zahl, unbekannter Name). Der Abbruch nennt
#   jetzt die Zahl der Befunde und den ersten ('-- der Standort meldet n Befund(e) (pruefe), zuerst: ...'). Ohne Befund (Referenzstandort) zeichengleich wie bisher.
# OHNE_VORLAGE_ZR_V1 (23.11.2026, EW3 T2 "Prognose-Summen und Vorlagen-Reste aus den Rollen"): eine Referenzstandort-Vorlage (Katalog-Gruppe ableitung) fehlt
#   nur, wenn der Standort sie nennt (anlage.json ohne_vorlage) UND Home Assistant sie nicht kennt (nicht in /api/states, das HTTP 404 des Verteilers,
#   FEHLT_STANDORT_V1). Dann: akku.floor_effektiv faellt aus MUST (bis hier ABBRUCH, kein Plan) und der Floor ist die Hardware-Grenze 5 % (derselbe
#   Ersatz wie der Verteiler, P['haus_floor_hw_pct']); akku.deckel_effektiv -> 100 % (kein Deckel); bad.ueberschuss_frei_mittel_w -> 0 W (kein
#   Jetzt-Ueberschuss, nur Anzeige 'frei bis'); Floor und Deckel nur mit Hausakku (ohne ihn gilt die Groesse null von ZR_DING_V1). Prognose-Summen: ist die Summen-Rolle (pv.prognose_morgen_kwh, pv.prognose_heute_kwh) am Standort
#   NICHT zugeordnet, aber die Listen-Rolle je Dach, gilt die Summe der Liste (ein toter Eintrag = tot wie eine tote Summe: der Vorgabewert der
#   Stelle wie bisher). pv.prognose_rest_kwh hat keine Liste: wie bisher. Jeder Ersatz steht im Status: Attribut ohne_vorlage im Plan und im
#   Plan-Sensor (nur wenn es einen gibt; Referenzstandort ohne Eintrag zeichengleich). Tot (Entity da, Wert unavailable) ist nie 'fehlt': wie bisher.
#   Rueckweg: ein --zurueck e0112b.
# PROGNOSE_REST_ZR_V1 (28.11.2026, Buendel e0312c, Katalog V25: pv.prognose_rest_kwh ist Pflicht nur ohne Stundenprognose): zeitreihe.py liest den Rest
#   nur im Formfallback (Stufe 3 von pv_serie) -- also nur, wenn es KEINE Stundenprognose gibt; einen Ersatz aus der Stundenprognose gibt es hier darum
#   nie (der Verteiler rechnet ihn, PROGNOSE_REST_V1). Ohne Rolle am PV-Ding bleibt der Rest dort 0 wie bisher (PV heute ab jetzt 0: die vorsichtige Seite),
#   der Status sagt es jetzt (ohne_vorlage 'PV-Prognose Rest heute 0 (keine Rolle, keine Stundenprognose)'). Rolle da (Referenzstandort): zeichengleich.
#   Rueckweg: ein --zurueck e0312c.
# FLOOR_KENNWERT_ZR_V1 (16.11.2026, Buendel e0412a, basis/anlage.py ANLAGE_V18, Katalog V26): fehlt akku.floor_effektiv erklaert (OHNE_VORLAGE_ZR_V1), ist der
#   Floor nicht mehr die Hardware-Grenze 5 %, sondern basis.anlage.floor_ohne_vorlage() -- derselbe Wert wie Verteiler und byd_manager: der Kennwert floor_pct
#   am Hausakku, ohne ihn 15 %. Status 'Floor x % (Angabe des Standorts | Vorgabe)'. Vorlage da oder tot (Referenzstandort): unveraendert. Rueckweg: ein --zurueck e0412a.
# SCHATTEN_REST_V1 (04.12.2026, Buendel e3612b, Vertrag S9 Stufe 2 'Zulieferer im Schatten'): mit der Umgebung ES_SCHATTEN=1 (setzt nur die App, auf dem
#   Rechner nie) kein MQTT -- weder Import noch Verbindung --, sondern ~/schatten_rest.py als Client: dieselben Nachrichten, beim disconnect je Sensor
#   POST /api/states/<eid> an HASS_URL (das Lesetor der App) mit genau dem Zustand und den Attributen, die HA aus ihnen bildet. Ohne ES_SCHATTEN
#   zeichengleich (Gleich-Gate ein/claude/zulieferer_schatten_gleich.py). Rueckweg: ein --zurueck e3612b.
#   Nacharbeit (Zweitpruefung): im Schatten endet eine gescheiterte Ablage (Tor weg, HTTP 500, SchattenFehler) mit rc 1 statt 0.
# SCHATTEN_PREIS_V1 (04.12.2026, e3612b, Entscheid der Hauptsitzung: die App bekommt keinen Tibber-Zugang): im Schatten holt _hole die Preise nicht
#   per GraphQL, sondern aus dem HA-Sensor der Rolle preis.tibber (den auch der Verteiler liest; aus /api/states dieses Laufs, ueber das Tor) --
#   schatten_rest.preise_aus_ha baut daraus dieselbe Liste (Zeit, EUR/kWh). Fehlt er, ist er alt oder leer: Fallback 0,30 wie ohne Tibber, der Grund
#   steht in preis_quelle und in der Fehlerzeile. Ohne ES_SCHATTEN: GraphQL zeichengleich.
# MELDEN_APP_V1 (09.12.2026, Buendel e5512a, Vertrag SCHNITT_48 1a): mit ES_SCHATTEN=1 UND ES_MELDET=1 (setzt nur die App, wenn sie die Kette selbst
#   meldet) geht der MQTT-Block den echten Weg per paho statt in die Ablage des Lesetors; Zugang nur aus der Umgebung (MQTT_HOST und MQTT_USER -- fehlt
#   einer: keine Vorgabe-Adresse, FEHLER-Zeile, rc 1); ein gescheitertes Senden ist rc 1 wie die Ablage im Schatten. Preise bleiben SCHATTEN_PREIS_V1.
#   Ohne ES_MELDET (und ES_MELDET ohne ES_SCHATTEN) zeichengleich (Gleich-Gate ein/claude/melden_gleich.py). Rueckweg: ein --zurueck e5512a.

import os, sys, json, math, csv, glob, hashlib, time, datetime as dt
import requests
from basis import anlage as basis_anlage   # ROLLEN_ZR_V1 (nur B)
def _rolle(schluessel):   # ROLLEN_ZR_V1 (nur B): Schluessel -> entity_id aus ~/anlage; Rolle fehlt am Standort -> eine Entity, die es nicht gibt (Lesen scheitert wie bei einem toten Sensor)
    try:   # ROLLEN_ZR_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_ZR_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_ZR_V1 (nur B)
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLEN_ZR_V1 (nur B)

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
HOME = os.path.expanduser('~')
DIR = os.path.join(HOME, 'zeitreihe')
os.makedirs(DIR, exist_ok=True)
# --- G15_MAXCHARGE_V1 (28.07.2026) ---
# Gen24-Ladeleistung, GEMESSEN in Block 1 (MASTER 14.1), zwei unabhaengige Quellen:
#   Fronius Solar.net hoechstes 1-h-Mittel 8001,66 W | evcc 15-min-Mittel 8001,97 W
#   -> harte Grenze 8000 W.
# Vorher stand hier ein num()-Default von 6000 W hinter
# number.batcontrol_inverter_0_max_pv_charge_rate. batcontrol ist seit dem Cutover
# 24.07. abgeschaltet, alle drei Entities liefern HTTP 404 - der Default war also der
# wirksame Wert, ohne dass es irgendwo sichtbar wurde (L78, Falle 9).
# NICHT auf den Drossel-Sensor des byd_manager zeigen: Ringschluss, der Simulator
# wuerde seine eigene Entscheidung von vor 15 min ueber 48 h fortschreiben.
MAX_CHARGE_W = 8000.0
# VOLL_AB_WEG_V1 (16.12.2026, Bau 3 C2, STELLSCHRAUBEN DOPPELT Nr. 8): Peak-Shaving (PS_LIMIT_W -1 = aus, PS_BIS_STUNDE 15) ist weg --
# der Zweig in simuliere() wurde nie betreten (batcontrol tot seit 24.07.); batt traegt ps_limit_w/ps_bis_stunde nicht mehr (kein Leser).
# Rueckweg: ein --zurueck (Buendel).
# --- /G15_MAXCHARGE_V1 ---
CRON = '--cron' in sys.argv
def say(s=''):
    if not CRON:
        print(s)

# --- CRONFEHLER_V1 (30.07.2026) ---
# Die Funktion say ist im --cron-Modus STILL. Am 30.07. blieben deshalb sechs
# gescheiterte MQTT-Publishes 90 Minuten lang unsichtbar: kein Alarm, keine
# Logzeile, und auf der Front standen plausible Zahlen von 17:00 Uhr.
# Chronik Paragraph 7.2, L156.
# Die Funktion fehler schreibt IMMER auf stderr - der Cron leitet mit 2>&1 nach
# ~/zeitreihe/cron.log um, ein Handlauf sieht es direkt im Terminal.
# Bewusst OHNE Klammern im Kommentartext: sonst zaehlen die Kontrollzahlen des
# Patchers ihre eigene Erklaerung mit (L143).
# Der Lauf-Kopf datiert jede Zeile dazwischen: cron.log hatte 1926 Zeilen und
# KEINE EINZIGE mit Uhrzeit, damit war der Zeitpunkt eines Fehlers nicht belegbar.
def _uhr():
    return dt.datetime.now().astimezone().isoformat(timespec='seconds')
def fehler(s=''):
    sys.stderr.write('%s FEHLER %s\n' % (_uhr(), s))
    sys.stderr.flush()
sys.stderr.write('%s ==== zeitreihe.py Lauf (%s) ====\n'
                 % (_uhr(), 'cron' if CRON else 'hand'))
sys.stderr.flush()
# --- /CRONFEHLER_V1 ---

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

E = creds()
LOKAL = dt.datetime.now().astimezone().tzinfo
UTC = dt.timezone.utc
HORIZONT = 48
# --- M12_UTC_V1 (06.10.2026, Review M-12 Rest 2): jede Zeit traegt den Versatz IHRES Augenblicks in Europe/Berlin.
#     Bis hier trug jede Zeit den festen Versatz des Laufs: nach der Zeitumstellung stand jede Stunde eine Stunde daneben --
#     Lastprofil, Tage, Wochentag, Ausgabe. Feste Versaetze je Zeit rechnen weiter in echter Zeit, Schluessel bleiben eindeutig.
#     Fehlt die Zonendatenbank, rechnet ort wie vorher mit dem Versatz des Laufs, und cron.log sagt es.
try:
    from zoneinfo import ZoneInfo
    BERLIN = ZoneInfo('Europe/Berlin')
except Exception as _zex:
    BERLIN = None
    fehler('M12_UTC_V1: Zone Europe/Berlin fehlt -- fester Versatz des Laufs wie vorher: %s' % _zex)
def ort(t):
    if BERLIN is None:
        return t.astimezone(LOKAL)
    t = t.astimezone(BERLIN)
    return t.replace(tzinfo=dt.timezone(t.utcoffset()))
def zeiten_ab(t0, n, schritt_min=60):
    return [ort(t0 + dt.timedelta(minutes=schritt_min * i)) for i in range(n)]
# --- /M12_UTC_V1 ---

# ============================================================================
# Simulator-Kern (pure Funktion -> selftestbar ohne HA)
# ============================================================================
def simuliere(reihe, batt, dt_h=1.0):
    """reihe: Liste Dicts {t, pv_w, last_w, wp_w, preis}. batt: soc/floor/deckel/kap/eta/
    verfuegbar/max_charge_w. Ergaenzt die Reihe in-place und
    liefert Kennzahlen. Pool P = nutzbare kWh OBERHALB Floor (AC-Sicht, entladen x faktor).
    KERN_FAKTOR_V1 (30.09.2026): der Pool rechnet mit dem Entladefaktor des Kerns (batt['faktor'], wie der
    Verteiler: kap_plan = kap x faktor); ohne 'faktor' wie bisher mit eta. Laden bleibt x eta."""
    kap, eta = batt['kap'], batt['eta']
    fk = batt.get('faktor', eta)
    p_max = max(0.0, (min(batt['deckel'], batt.get('lade_deckel', 100.0)) - batt['floor'])) / 100.0 * kap * fk   # lade_deckel (AKKU_LADEGRENZE_V1): bis dahin wird geladen; was beim Start darueber steht, wird verbraucht, aber nicht nachgeladen
    P = max(0.0, min(batt['soc'] - batt['floor'], batt['deckel'] - batt['floor'])) / 100.0 * kap * fk
    grid = 0.0; kosten = 0.0; p_min = P; engpass = None; voll_um = None
    for r in reihe:
        net_kwh = (r['pv_w'] - r['last_w'] - r['wp_w']) / 1000.0 * dt_h   # VIERTEL_V1: Schritt in h
        if net_kwh >= 0:
            cap_w = batt['max_charge_w']
            lade = min(net_kwh, cap_w / 1000.0 * dt_h)
            frei = max(0.0, p_max - P)
            gespeichert = min(lade * eta, frei)
            P += gespeichert
            r['export_kwh'] = round(net_kwh - (gespeichert / eta if eta > 0 else 0), 3)
            r['grid_kwh'] = 0.0
            if voll_um is None and P >= p_max - 1e-6 and p_max > 0:
                voll_um = r['t']
        else:
            bedarf = -net_kwh
            aus_batt = min(bedarf, P) if batt['verfuegbar'] else 0.0
            P -= aus_batt
            r['grid_kwh'] = round(bedarf - aus_batt, 3)
            r['export_kwh'] = 0.0
            grid += r['grid_kwh']
            kosten += r['grid_kwh'] * r['preis']
        r['pool_kwh'] = round(P, 2)
        if P < p_min:
            p_min = P; engpass = r['t']
    return {'budget_kwh': round(p_min, 2), 'engpass': engpass, 'grid_kwh': round(grid, 2),
            'kosten_eur': round(kosten, 2), 'voll_um': voll_um, 'pool_max': round(p_max, 2)}

# --- VIERTEL_V1 (21.09.2026, MASTER Div. 216): Tibber rechnet in Vierteln ab. ---
def preis_raster(roh):
    """roh: Liste (t, preis), t zeitzonenbewusst -> (stunde, viertel, schritt_min).
    stunde = Mittel der Viertel je voller Stunde (gemessen 21.09.: der Tibber-Stundenwert
    IST dieses Mittel, max 0,01 ct). Liefert die API Stunden, traegt jedes Viertel den
    Stundenwert. Zeitpunkte ausserhalb des 15-min-Rasters werden verworfen, nicht geraten."""
    roh = sorted(roh)
    schritt = min(((b[0] - a[0]).total_seconds() / 60.0 for a, b in zip(roh, roh[1:])), default=60.0)
    je_h = {}
    for t, p in roh:
        if t.minute % 15 or t.second or t.microsecond:
            continue
        je_h.setdefault(t.replace(minute=0), []).append((t, p))
    stunde, viertel = {}, {}
    for th, lst in je_h.items():
        stunde[th] = sum(p for _, p in lst) / len(lst)
        if schritt >= 60.0:
            for k in range(4):
                viertel[th + dt.timedelta(minutes=15 * k)] = lst[0][1]
        else:
            for t, p in lst:
                viertel[t] = p
    return stunde, viertel, schritt
# --- /VIERTEL_V1 ---

# ============================================================================
# BUDGET v2 (21.07., Beschluss Betreiber): Familien-Budget per RE-SIMULATION ab jetzt.
# Export-Stunden gratis, Voll-Ladung waescht weg - beides folgt aus der Physik der
# Simulation, keine Sonderregeln. Annahme: Zusatzlast laeuft in 2-kW-Bloecken ab jetzt.
# ============================================================================
def _resim(reihe, batt, extra_w, stunden_n):
    """Frische Kopie der Basis-Reihe mit Zusatzlast in den ersten stunden_n Stunden."""
    kopie = [{'t': r['t'], 'pv_w': r['pv_w'],
              'last_w': r['last_w'] + (extra_w if i < stunden_n else 0.0),
              'wp_w': r['wp_w'], 'preis': r['preis']} for i, r in enumerate(reihe)]
    return simuliere(kopie, dict(batt))

def budget_ab_jetzt(reihe, batt, basis_grid, zusatz_w=2000.0, max_kwh=40.0):
    """Groesstes Zusatz-Paket [kWh] ab JETZT (zusatz_w-Bloecke), das KEINEN
    zusaetzlichen Netzbezug im Horizont erzeugt. Binaersuche, 14 Iterationen."""
    lo, hi = 0.0, max_kwh
    for _ in range(14):
        mitte = (lo + hi) / 2.0
        n = max(1, int(round(mitte / (zusatz_w / 1000.0))))
        if _resim(reihe, batt, zusatz_w, n)['grid_kwh'] <= basis_grid + 1e-6:
            lo = mitte
        else:
            hi = mitte
    return round(lo, 1)

def tage_aus_pv(pv_wh, jetzt, quelle, profil, tage_max=8):
    """SAUNA_WOCHE_V1: -> (tage {'JJJJ-MM-TT': [24 x kW]}, status, profil_kw {'werktag'|'wochenende': [24 x kW]}). Wirft nie.
    pv_wh: {Stunde (zeitzonenbewusst, lokal): Wh}. Nur ab heute 00:00, hoechstens tage_max Tage; der Formfallback zaehlt nicht."""
    tage, status = {}, 'OK'
    try:
        h0 = jetzt.replace(hour=0, minute=0, second=0, microsecond=0)
        if str(quelle).startswith('FALLBACK'):
            status = 'AUS: PV-Quelle %s' % quelle
        else:
            for t in sorted(pv_wh):
                if t.date() < h0.date() or (t.date() - h0.date()).days >= tage_max:   # M12_UTC_V1: der Tag der Ortszeit
                    continue
                tage.setdefault(t.strftime('%Y-%m-%d'), [0.0] * 24)[t.hour] = round(pv_wh[t] / 1000.0, 2)
            if not tage:
                status = 'AUS: keine PV-Stunden ab heute (%s)' % quelle
    except Exception as ex:
        tage, status = {}, ('FEHLER: %s' % ex)[:120]
    try:
        pk = {'werktag': [round(profil.get((False, h), 450.0) / 1000.0, 3) for h in range(24)],
              'wochenende': [round(profil.get((True, h), 450.0) / 1000.0, 3) for h in range(24)]}
    except Exception as ex:
        pk, status = None, ('FEHLER profil: %s' % ex)[:120]
    return tage, status, pk

PV_TAGE_MAX = 8   # PV_KURVE_ZR_V1


def pv_auffuellen(agg, quelle, ersatz, jetzt, tage_max=PV_TAGE_MAX, name='eigene Prognose'):
    """PV_KURVE_ZR_V1: ganze Tage hinter dem letzten Tag von agg (bis heute + tage_max - 1) aus ersatz -> (agg, quelle). Rein, wirft nie."""
    try:
        if not agg or not ersatz:
            return agg, quelle
        letzt = max(t.date() for t in agg)
        ende = jetzt.date() + dt.timedelta(days=tage_max - 1)
        dazu = {t: wh for t, wh in ersatz.items() if letzt < t.date() <= ende}
        if not dazu:
            return agg, quelle
        neu = dict(agg)
        neu.update(dazu)
        return neu, '%s + %s ab %s' % (quelle, name, min(t.date() for t in dazu).isoformat())
    except Exception:
        return agg, quelle


def pv_ganze_tage(agg, letzt):
    """PV_WAHL_V1: die Tage von agg, die lueckenlos an den Tag letzt anschliessen; ein letzter Tag, der bei Sonne abbricht (letzter Wert ueber 5 % der Spitze vor
    21 Uhr), zaehlt nicht -- ein halber Tag saehe im Plan wie Regen aus. Rein."""
    T = {}
    for t, wh in agg.items():
        T.setdefault(t.date(), {})[t] = wh
    if T:
        d = max(T); h = max(T[d])
        if h.hour < 21 and T[d][h] > 0.05 * max(agg.values()):
            del T[d]
    out, d = {}, letzt + dt.timedelta(days=1)
    while d in T:
        out.update(T[d]); d += dt.timedelta(days=1)
    return out


# --- LERN_BUCHUNG_V1 (11.10.2026, Betreiber: "Angemeldetes raus" aus dem Lernen) ---
# Die Stunden einer angemeldeten hohen Last zaehlen nicht ins Lastprofil: der Plan rechnet sie aus der Anmeldung (zusatz_last des
# Verteilers), im Profil zaehlten sie doppelt. Die Fenster haelt der Kern dauerhaft in ~/modell/buchung.csv (LERN_BUCHUNG_V1,
# MODELL_V14; der Recorder haelt den Schalter-Verlauf nur ~15 Tage). Fehlt die Datei oder ist sie unlesbar: Profil wie vorher,
# der Grund steht in PROFIL_META. Nicht Angemeldetes bleibt drin (Median je Stunde).
# LERN_BUCHUNG_V1 fest seit SCHALTER_FEST_ZR_V1 (06.12.2026, Aufraeumen 3; Rueckweg ein --zurueck)
BUCHUNG_DATEI = os.path.join(HOME, 'modell', 'buchung.csv')
PROFIL_VERSION = 'TAG_STUNDEN_V1'   # vorher LERN_AUSNAHME_V1, URLAUB_LERN_V1, LERN_BUCHUNG_V1
BUCHUNG_MIN_S = 900   # eine Stunde faellt weg, wenn sie mindestens 15 min mit einem Fenster ueberlappt

def buchung_lesen(pfad=None):
    """-> ([(an_epoch, aus_epoch)], signatur, hinweis). Wirft nie."""
    p = pfad or BUCHUNG_DATEI
    try:
        if not os.path.exists(p):
            return [], 'keine', 'ohne Buchungs-Reihe'
        roh = open(p, 'rb').read()
        import hashlib
        sig = hashlib.md5(roh).hexdigest()[:12]
        fw = []
        for r in csv.DictReader(roh.decode('utf-8').splitlines()):
            try:
                a = dt.datetime.fromisoformat(r['an']).timestamp(); b = dt.datetime.fromisoformat(r['aus']).timestamp()
            except Exception:
                continue
            if b > a:
                fw.append((a, b))
        return sorted(fw), sig, ''
    except Exception as e:
        return [], 'fehler', ('Buchungen unlesbar: %s' % e)[:80]

def stunde_gebucht(t0, fenster, min_s=BUCHUNG_MIN_S):
    """True, wenn die Stunde [t0, t0 + 1 h) (epoch) mindestens min_s Sekunden mit einem Fenster ueberlappt. Rein."""
    return any(min(t0 + 3600, b) - max(t0, a) >= min_s for a, b in fenster)
# --- /LERN_BUCHUNG_V1 ---

# --- URLAUB_LERN_V1 (28.10.2026, Betreiber 26.10.: "ob ... nach dem urlaub das bekannte strom und waermeprofil weiterlaeuft und
# nicht schon veraltet ... ist") ---
# Die Stunden eines Urlaubs (Absenkbeginn bis Ankunft + 12 h; der Kern fuehrt ~/modell/urlaub.csv, MODELL_V24) zaehlen nicht ins
# Lastprofil -- der Plan rechnet den Urlaub selbst (Verteiler URLAUB_HAUS_V1), danach soll das Profil der Alltag sein. Bleiben
# fuer eine (Wochenende, Stunde) weniger als URLAUB_MIN_WERTE Werte, gilt fuer sie der Median mit den Urlaubsstunden (ein langer
# Urlaub leert das Profil nie). Widerlegt, wenn der Haushalt nach einer Rueckkehr tagelang unter dem Plan liegt.
# URLAUB_LERN_V1 fest seit SCHALTER_FEST_ZR_V1 (06.12.2026, Aufraeumen 3; Rueckweg ein --zurueck)
URLAUB_DATEI = os.path.join(HOME, 'modell', 'urlaub.csv')
URLAUB_NACH_S = 12 * 3600   # = Kern URLAUB['nach_h']
URLAUB_MIN_WERTE = 3

def urlaub_lesen(pfad=None):
    """-> ([(an_epoch, ende_epoch + 12 h)], signatur, hinweis). Wirft nie."""
    p = pfad or URLAUB_DATEI
    try:
        if not os.path.exists(p):
            return [], 'keine', ''
        roh = open(p, 'rb').read()
        import hashlib
        sig = hashlib.md5(roh).hexdigest()[:12]
        fw = []
        for r in csv.DictReader(roh.decode('utf-8').splitlines()):
            try:
                a = dt.datetime.fromisoformat(r['an']).timestamp(); b = dt.datetime.fromisoformat(r['ende']).timestamp() + URLAUB_NACH_S
            except Exception:
                continue
            if b > a:
                fw.append((a, b))
        return sorted(fw), sig, ''
    except Exception as e:
        return [], 'fehler', ('Urlaub unlesbar: %s' % e)[:80]

# --- LERN_AUSNAHME_V1 (22.12.2026, Nutzer 22.12. 11:29: einen Tag vom Lernen ausnehmen und das zuruecknehmen) ---
# ~/verteiler/lern_ausnahmen.json (schreibt der Motor, POST /api/v1/lernen): die Stunden eines ausgenommenen Tages zaehlen wie Urlaub nicht ins
# Lastprofil; auch wenn fuer eine (Wochenende, Stunde) nur ein anderer Wert bleibt. Die Messung selbst bleibt.
AUSNAHME_DATEI = os.path.join(HOME, 'verteiler', 'lern_ausnahmen.json')

def ausnahme_tage(pfad=None):
    """-> (Menge 'JJJJ-MM-TT', signatur). Fehlt oder kaputt: (leer, 'keine'). Wirft nie."""
    try:
        with open(pfad or AUSNAHME_DATEI, encoding='utf-8') as f:
            d = json.load(f)
        t = {str(x) for x in d['tage']} if d.get('fassung') == 'LERN_AUSNAHME_V1' else set()
    except Exception:
        return set(), 'keine'
    return t, (','.join(sorted(t)) or 'keine')

def tage_summe(roh):
    """[(Tag, W, ohne, Stunde)] -> [{d, kwh, h, ohne_h, w}] je Tag: der gemessene Verbrauch ungekuerzt, h gemessene Stunden, ohne_h davon hohe Last oder Urlaub.
    TAG_STUNDEN_V1 (27.12.2026): w je Ortsstunde die Wh (null = nicht gemessen), fuer den angetippten Tag der Karte; die doppelte Stunde der Zeitumstellung zaehlt zusammen. Rein."""
    d = {}
    for tag, w, ohne, std in roh:
        x = d.setdefault(tag, [0.0, 0, 0, [None] * 24])
        x[0] += w / 1000.0; x[1] += 1; x[2] += 1 if ohne else 0
        x[3][std] = int(round(w)) + (x[3][std] or 0)
    return [{'d': k, 'kwh': round(x[0], 2), 'h': x[1], 'ohne_h': x[2], 'w': x[3]} for k, x in sorted(d.items())]
# --- /LERN_AUSNAHME_V1 ---

# LAST_HOCH_V1 (23.12.2026, Gegenprobe zu BAU_2026-12-84): bis hier war jede Stunde bei 2500 W gekappt (Schutz vor Ausreissern). Ein Haus mit Durchlauferhitzer oder Stromheizung
#   plante damit in seinen starken Stunden zu wenig Verbrauch. Ueber die Kappe geht das Profil jetzt so weit, wie es zwei Drittel der Werte tragen: der Wert am unteren Drittel
#   (ab PROFIL_HOCH_N Werten). Eine Sauna nur samstags oder ein Auto an jedem zweiten Tag hebt es nicht. PROFIL_MAX_W: mehr glauben die Leser im Verteiler nicht (8 kW, sonst
#   verwerfen sie das ganze Profil). Am Referenzstandort liegt kein Schluessel ueber 1,5 kW: gleich. Misst niemand das Laden
#   des Hausakkus, zaehlt es in der Grundlast als Verbrauch (AKKU_FEHLT_V1); in der Statistik von vor dieser Fassung steckt auch eine zweite Wallbox (WEITERE_LADEPUNKTE_V1).
#   Darum bleibt jede Stunde vor hoch_ab wie bisher gekappt: hoch_ab steht in lastprofil.json und ist der Tag dieser Fassung oder der letzte ohne Messung des Ladens. Ein Haus mit
#   echtem hohem Verbrauch bekommt ihn also nach rund zwei Wochen ganz. Rueckweg: PROFIL_HOCH_N = 10 ** 9.
PROFIL_KAPPE_W = 2500.0
PROFIL_HOCH_N = 5
PROFIL_MAX_W = 8000.0

def laden_ungemessen():
    """LAST_HOCH_V1: True, wenn das Laden des Hausakkus im gemessenen Hausverbrauch steckt (dieselbe Bedingung wie akku_fehlt 'Laden'/'Leistung' in grundlast.py). Wirft nie."""
    def da(lese, k):
        try:
            return bool(lese(k))
        except basis_anlage.RolleFehlt:
            return False
    try:
        return basis_anlage.hat_platz('hausakku') is True and not (da(basis_anlage.liste, 'pv.ac_w') or da(basis_anlage.ent, 'akku.w_evcc') or da(basis_anlage.ent, 'akku.lade_w'))
    except Exception:
        return False

def profil_datei(pfad):
    """PROFIL_HEIL_V1 (23.12.2026): lastprofil.json als dict. Fehlt sie, ist sie leer oder abgerissen (Stromausfall beim Schreiben) -> {}, das Profil wird neu gerechnet.
    Vorher warf hier jeder Lauf, bis die Datei 26 h alt war: so lange kein Plan. Wirft nie."""
    try:
        with open(pfad, encoding='utf-8') as f:
            d = json.load(f)
        ok = isinstance(d, dict) and isinstance(d.get('meta'), str) and all(isinstance(v, (int, float)) and len(json.loads(k)) == 2 for k, v in d['profil'].items())
        return d if ok else {}
    except Exception:
        return {}

def hoch_ab(alt, ungemessen, jetzt):
    """LAST_HOCH_V1, rein: ab wann (Epoch) eine Stunde ueber PROFIL_KAPPE_W zaehlen darf. alt: was in lastprofil.json steht (fehlt, kaputt oder aus der Zukunft -> jetzt)."""
    ok = isinstance(alt, (int, float)) and not isinstance(alt, bool) and 0 < alt <= jetzt
    return jetzt if ungemessen or not ok else alt

def im_median(werte):
    """[(schluessel, W, urlaub: False, True oder 'hand')] -> ({schluessel: [Index in werte]}, was profil_rechnen in den Median nimmt, sortiert die Schluessel mit Rueckfall). Rein."""
    alle, ohne = {}, {}
    for i, (k, _w, u) in enumerate(werte):
        alle.setdefault(k, []).append(i)
        if not u:
            ohne.setdefault(k, []).append(i)
    rueck = []
    for k, vals in alle.items():
        v = ohne.get(k) or []
        if len(v) < URLAUB_MIN_WERTE and len(v) < len(vals):
            v = [i for i in vals if werte[i][2] != 'hand'] or vals; rueck.append(k)   # LERN_AUSNAHME_V1: von Hand Ausgenommenes nur, wenn es sonst nichts gibt
        alle[k] = v
    return alle, sorted(rueck)

def profil_rechnen(werte):
    """[(schluessel, W, urlaub: False, True oder 'hand')] -> (profil {schluessel: Median}, Anzahl ausgelassener Urlaubsstunden, Schluessel mit Rueckfall).
    Ohne Urlaubsstunden = LERN_BUCHUNG_V1. Rein."""
    alle, rueck = im_median(werte); profil = {}
    for k, N in alle.items():
        v = sorted(werte[i][1] for i in N)
        m = min(v[len(v) // 2], PROFIL_KAPPE_W)   # Median = robust
        if len(v) >= PROFIL_HOCH_N:   # LAST_HOCH_V1
            m = max(m, min(v[len(v) // 3], PROFIL_MAX_W))
        profil[k] = round(m, 0)
    return profil, sum(1 for _k, _w, u in werte if u), rueck
# --- /URLAUB_LERN_V1 ---

# --- KALTSTART_ZR_V1 (14.11.2026, EW3 par. 3 T3; Kopf oben) ---
# PROFIL_MIN_ZEILEN: unter dieser Zahl Stunden Langzeitstatistik brach der Kern bis hier ab -- nur dort kann das Startprofil greifen.
# STARTPROFIL_N0 = 3 = URLAUB_MIN_WERTE: ab drei Werten traut der Kern einem Median je Schluessel schon heute; mit drei gemessenen Stunden
#   zaehlt die Messung halb, mit neun drei Viertel. Widerlegt, wenn ein neuer Standort in den ersten Tagen deutlich neben dem Plan liegt.
# Merker 'schon gemessen' = PROFIL_DATEI liegt da: sie entsteht nur auf dem gemessenen Weg (der Kaltstart schreibt sie nie), liegt auf LXC
#   (ein HA-Neustart beruehrt sie nicht) und bleibt nach Ablauf des Caches stehen (26 h ist nur die Frische, die Datei wird ueberschrieben,
#   nie geloescht). Referenzstandort traegt sie schon. Widerlegt, wenn jemand ~/zeitreihe leert -- dann gilt der Standort wieder als neu.
# KALT_WEITER_V1 (23.12.2026, Gesamtpruefung P1-C20): eine Luecke in der Messung haelt den Plan nicht mehr an. Vorher gab es keinen Plan, solange an einem neuen Haus die
#   Lastquelle aussetzte (Netz und Wechselrichter ergeben laenger als 5 min zusammen einen negativen Verbrauch), und an jedem Haus bis zu vier Tage lang keinen, wenn Home
#   Assistant seine Datenbank neu anlegte. Jetzt gilt: das zuletzt gemessene Lastprofil (lastprofil.json, gleich wie alt), ohne eines die Angabe mit dem bisher Gemessenen.
#   Antwortet der Verlauf von Home Assistant gar nicht, gilt das gemessene Profil ebenso; ohne eines bricht der Lauf ab wie vorher. Der Status bleibt 'ZU WENIG' und nennt
#   den Grund. Steht QUELLE_TOT_TEXT oder VERLAUF_TEXT darin, sagt es der Waechter auch an einem fremden Haus (h_lastprofil): sofort, wenn das Lernen gerade aussetzt, und an
#   jedem Haus, wenn der juengste Messwert (Feld bis in lastprofil.json) aelter ist als LUECKE_TAGE oder das Profil aelter als PROFIL_ALT_TAGE -- ein altes Profil gilt
#   nie unbemerkt. In einer Luecke ersetzt ein duenneres Profil nie das volle. Rueckweg: ein --zurueck.
QUELLE_TOT_TEXT = 'Verbrauch nicht gemessen'
VERLAUF_TEXT = 'Verlauf fehlt'
PROFIL_ALT_TAGE = 14.0   # so lange nichts Neues gelernt: gesagt wird es auch, wenn einzelne Werte kommen (nach einer neuen Datenbank dauert es vier Tage)
LUECKE_TAGE = 3.0   # der Cache haelt 26 h, eine neue Datenbank hat nach ein bis zwei Stunden den ersten Wert
PROFIL_MIN_ZEILEN = 100
ANGABE_N0 = 12.0   # ANGABE_NACH_V1: so viele gemessene Stunden wiegt die Angabe des Standorts
STARTPROFIL_N0 = 3.0
ANGABE_BEREICH = {'grundlast_w': (50.0, 5000.0), 'jahresverbrauch_kwh': (500.0, 50000.0)}
LAST_MITTEL = None   # ANGABE_NACH_V1: [mittlere Last in W, Stunden], gemessen ab einem vollen Tag; lastprofil() setzt es
LAST_OHNE = None   # ABZUG_AB_V1: {Geraet: [Werktag, Wochenende]}, je Tagesstunde '1', wenn das benutzte Lastprofil seinen Strom nicht mehr enthaelt (ohne_rechnen); None ohne solches Geraet
ABZUG_LUECKE_S = 2 * 3600.0
VOR_SPAETER = False   # VORGESCHICHTE_V1: der Verlauf antwortete nicht, bald noch einmal fragen
VOR_VERWORFEN = False   # VORGESCHICHTE_V1: die eigenen Stunden widersprechen dem Verlauf
LAST_QUELLE = 'OK: gemessen'   # das Attribut last_quelle des Plan-Sensors (Status der Lastreihe); kaltstart()/angabe_fuellen() setzen es

def _angabe_gut(v, lo, hi):
    try:
        return not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(v) and v > 0 and lo <= v <= hi
    except (OverflowError, TypeError, ValueError):
        return False

def angabe_aus_kennwerte(dinge):
    """[Ding] -> (mittlere Last in W | None, Text). Die Angabe steht als Kennwert am Ding am Platz netz; beide Kennwerte gueltig ->
    grundlast_w gilt (der Text nennt beide und ob sie sich widersprechen). Eine ungueltige Angabe gilt nie (auch nicht neben einer gueltigen). Rein."""
    kw = {}
    for d in dinge:
        if d.get('platz') != 'netz':
            continue
        for k in sorted(ANGABE_BEREICH):
            if k in (d.get('kennwerte') or {}):
                kw.setdefault(k, []).append(d['kennwerte'][k])
    if not kw:
        return None, 'keine Angabe'
    werte = {}
    for k in sorted(kw):
        if len(kw[k]) != 1:
            return None, 'Angabe %s steht %d mal am Platz netz' % (k, len(kw[k]))
        v = kw[k][0]; lo, hi = ANGABE_BEREICH[k]
        if not _angabe_gut(v, lo, hi):
            return None, ('Angabe unsinnig: %s = %s (Zahl von %g bis %g)' % (k, repr(v)[:20], lo, hi))[:120]
        werte[k] = float(v)
    jw = werte['jahresverbrauch_kwh'] * 1000.0 / 8760.0 if 'jahresverbrauch_kwh' in werte else None
    if 'grundlast_w' in werte:
        g = werte['grundlast_w']; t = 'grundlast_w %g W' % g
        if jw is not None:
            t += ' (gilt vor jahresverbrauch_kwh %g kWh im Jahr = %.0f W%s)' % (werte['jahresverbrauch_kwh'], jw,
                                                                                ', die beiden Angaben widersprechen sich' if abs(jw - g) > 0.2 * g else '')
        return g, t
    return jw, 'jahresverbrauch_kwh %g kWh im Jahr = %.0f W' % (werte['jahresverbrauch_kwh'], jw)

def angabe_lesen():
    """-> (W | None, Text) aus dem Standort. Ein Standort, an dem pruefe() etwas meldet oder der unlesbar ist, hat keine Angabe. Wirft nie."""
    try:
        if basis_anlage.pruefe():
            return None, 'der Standort meldet Befunde (pruefe) -- seine Angabe gilt nicht'
        return angabe_aus_kennwerte(basis_anlage.dinge())
    except Exception as ex:
        return None, ('Standort unlesbar: %s' % ex)[:120]

def startprofil_mischen(profil, n_je, angabe_w, n0=STARTPROFIL_N0):
    """profil {schluessel: Median W}, n_je {schluessel: gemessene Stunden}, Angabe in W -> {schluessel: W} fuer alle 48 Schluessel:
    Anteil gemessen = n / (n + n0), der Rest die Angabe; ohne Messung die Angabe. Rein."""
    out = {}
    for we in (False, True):
        for h in range(24):
            k = (we, h); n = n_je.get(k, 0); m = profil.get(k)
            if m is None or n <= 0:
                out[k] = round(angabe_w, 0)
            else:
                a = n / (n + n0)
                out[k] = round(a * m + (1.0 - a) * angabe_w, 0)
    return out

def mittel_tag(werte):
    """[(schluessel, W, urlaub)] -> [mittlere Last in W, Stunden] je Tagesstunde gemittelt, dann ueber den Tag, ohne Urlaub; None, solange eine Tagesstunde fehlt. Rein."""
    je = {}
    for (_we, h), w, u in werte:
        if not u:
            je.setdefault(h, []).append(w)
    if len(je) < 24:
        return None
    return [round(sum(sum(x) / len(x) for x in je.values()) / 24.0, 1), sum(len(x) for x in je.values())]

def angabe_nachziehen(angabe_w, mittel):
    """ANGABE_NACH_V1 (27.12.2026, Echtfall zweites Haus: angegeben 270 W, gemessen im ersten Tag 575 W; der Plan sah den Akku zwei Tage lang viel zu voll): ab einem vollen Tag Messung zieht das
    gemessene Mittel (mittel_tag) die Angabe nach, Anteil gemessen n / (n + ANGABE_N0). Rein."""
    if not mittel:
        return angabe_w
    a = mittel[1] / (mittel[1] + ANGABE_N0)
    return a * mittel[0] + (1.0 - a) * angabe_w

def nachgezogen(w, txt):
    """-> (die Angabe, mit LAST_MITTEL nachgezogen, der Text dazu)."""
    n = angabe_nachziehen(w, LAST_MITTEL)
    return (n, '%s, mit dem Gemessenen nachgezogen auf %d W' % (txt, round(n))) if abs(n - w) >= 1.0 else (w, txt)

def _kurz(x):
    return hashlib.md5(json.dumps(x, sort_keys=True, default=str).encode('utf-8')).hexdigest()[:10]

def _abschnitte(x, ab):
    """die Abschnitte [[von, bis], ..] eines Merkers, die nach ab enden; was keiner ist (Datei beschaedigt), faellt weg. Rein."""
    gut = lambda y: isinstance(y, (list, tuple)) and len(y) == 2 and all(isinstance(z, (int, float)) and not isinstance(z, bool) for z in y)
    return [list(y) for y in (x if isinstance(x, list) else ()) if gut(y) and y[1] > ab]

def abzug_merken(alt, G, da, jetzt, bekannt=frozenset):
    """ABZUG_AB_V1 (27.12.2026): seit wann zieht grundlast.py den Strom eines Geraets vom Hausverbrauch ab? alt {Schluessel: [[von, bis], ..]} (Epoche), G = grundlast.geraete_abgezogen(), da(Entity) -> meldet sie sich?
    Schweigt der Zaehler laenger als ABZUG_LUECKE_S, steckt der Strom so lange wieder im Hausverbrauch: ein neuer Abschnitt. Der Schluessel traegt die Zaehler (gekuerzt: eine Kennung kann eine Adresse enthalten).
    Aendern sie sich, entscheidet bekannt() -> {_kurz(Entity)} der Sensoren, die sich melden: misst der alte noch, war es der falsche, und der Strom steckt noch im Lastprofil; schweigt er oder war es ein Schalter, wurde er
    umbenannt, getauscht oder kam der Zaehler dazu, und es gilt weiter, was war. Rein."""
    neu = {}
    for i, E, schon in G:
        h = [_kurz(e) for e in E]; k = i + '|' + ','.join(h); I = _abschnitte(alt.get(k), jetzt - 22 * 86400)
        if k not in alt:
            for a in alt:
                if a.split('|')[0] == i and not (set(a.split('|')[-1].split(',')) - set(h)) & set(bekannt()):
                    I = _abschnitte(alt[a], jetzt - 22 * 86400)
        if schon:
            I = [[0.0, jetzt]]
        elif all(da(e) for e in E):
            if I and jetzt - I[-1][1] <= ABZUG_LUECKE_S:
                I[-1][1] = jetzt
            else:
                I.append([jetzt, jetzt])
        neu[k] = I
    return neu

def ohne_rechnen(M, werte, zeiten):
    """ABZUG_AB_V1 -> {Geraet: [Werktag, Wochenende]}, je 24 Zeichen, eines je Tagesstunde: '1', wenn sein Strom nicht mehr im Lastprofil steckt, der Plan ihn also dazurechnen muss. Das Profil ist der Median je
    (Wochenende, Stunde): er ist heraus, sobald unter den Stunden, die darin zaehlen (im_median: ohne Urlaub), die mit Abzug in der Mehrzahl sind. werte wie bei profil_rechnen, zeiten [(Epoche, aus dem Verlauf
    gerechnet)] dazu: dort fehlen diese Geraete von selbst. Fehlt eine Stunde einer Tagesart ganz, gilt die der anderen, sonst ob gerade abgezogen wird. Rein."""
    A = im_median(werte)[0]; r = {}
    for k, I in M.items():
        mit = lambda t, vor: vor or any(a <= t and t + 3600 <= b + 900 for a, b in I)
        x = {q: '01'[2 * sum(1 for i in N if mit(*zeiten[i])) > len(N)] for q, N in A.items()}
        r[k.split('|')[0]] = [''.join(x.get((we, h)) or x.get((not we, h)) or '01'[bool(I)] for h in range(24)) for we in (False, True)]
    return r

def abzug_stand():
    """ABZUG_AB_V1 -> die Merker aus abzug.json, auf jetzt gebracht und wieder geschrieben; {} ohne solches Geraet. Wirft nie."""
    try:
        import grundlast
        G = grundlast.geraete_abgezogen(grundlast.standort_lesen().get('schon') or ())
        if not G:
            return {}
        try:
            with open(ABZUG_DATEI, encoding='utf-8') as f:
                alt = json.load(f)['je']
        except (OSError, ValueError, KeyError, TypeError):
            alt = {}
        M = abzug_merken(alt if isinstance(alt, dict) else {}, G, lambda e: (S.get(e) or {}).get('state') not in (None, 'unavailable', 'unknown'), dt.datetime.now().timestamp(), lambda: {_kurz(e) for e, z in S.items() if e.startswith('sensor.') and z.get('state') not in (None, 'unavailable', 'unknown')})
        try:
            with open(ABZUG_DATEI + '.neu', 'w', encoding='utf-8') as f:
                json.dump({'fassung': 'ABZUG_AB_V1', 'je': M}, f); f.flush(); os.fsync(f.fileno())
            os.replace(ABZUG_DATEI + '.neu', ABZUG_DATEI)
        except OSError as x:   # Platte voll oder nur lesbar: dieser Lauf weiss es trotzdem
            sys.stderr.write('%s HINWEIS ABZUG_AB_V1: Merker nicht geschrieben (%s)\n' % (_uhr(), type(x).__name__))
        return M
    except Exception as x:   # noqa: BLE001 -- dann zaehlt der Plan die Geraete wie frueher ab dem elften Tag
        sys.stderr.write('%s HINWEIS ABZUG_AB_V1: kein Merker (%s)\n' % (_uhr(), type(x).__name__))
        return {}

def sonne_hoch(ts, lat, lon):
    """hoechste Sonnenhoehe der Stunde ab ts (Epoche) in Grad, auf etwa ein Grad: der Verlauf von Home Assistant kennt sie nicht. Rein."""
    h = -90.0
    for x in (ts, ts + 1800, ts + 3600):
        u = dt.datetime.fromtimestamp(x, UTC); n = u.timetuple().tm_yday; b = 2 * math.pi * (n - 81) / 364.0
        zeit_ = u.hour + u.minute / 60.0 + lon / 15.0 + (9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)) / 60.0
        de, la, w = math.radians(23.45 * math.sin(b)), math.radians(lat), math.radians(15.0 * (zeit_ - 12.0))
        h = max(h, math.degrees(math.asin(math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) * math.cos(w))))
    return h

VOR_FRIST_S = 20.0    # so lange nach der ersten Frage an die Statistik darf noch einmal gefragt werden
VOR_MIN_H = 48        # VORGESCHICHTE_V1: erst ab zwei Tagen Vorgeschichte
VOR_JUNG_S = 3 * 3600.0   # solange die eigenen Stunden zur Gegenprobe fehlen (oder der Verlauf nicht antwortete), gilt das Profil nur so lange
VOR_FERTIG_TAGE = 14  # so viele eigene Tage im Profil, dann braucht es keine Vorgeschichte mehr; davor holt sie nach, was beim ersten Mal nicht ging
VOR_PROBE_H = 6       # so viele eigene Stunden pruefen sie, sobald es sie gibt
def vorgeschichte_rechnen(stat, S_, spec, einheit, erst, eigen, ort_=None, sonne=()):
    """VORGESCHICHTE_V1: stat {Entity: {Stunde (Epoche): Mittel}} + S_ (grundlast.standort_lesen) -> [{'start': ms, 'mean': W}] vor der ersten eigenen Stunde erst: der Hausverbrauch, wie ihn grundlast.py jede
    Minute rechnet, aus den Stundenmitteln von Netz, Sonne, Akku und den Geraeten, die er abzieht. Eine Stunde, in der etwas fehlt, faellt weg. eigen {Stunde: W} ist die Gegenprobe: weicht die
    Rechnung dort ueber die Haelfte der Zeit ab, gilt nichts davon -> None. sonne = [Entity der PV]: ein Wechselrichter schweigt nachts, aber an einem Tag ganz ohne Wert von ihm wurde er noch
    nicht aufgezeichnet, der Tag faellt weg. Rein."""
    import grundlast
    from basis import norm as _norm

    tag = lambda t: ort(dt.datetime.fromtimestamp(t, UTC)).date()
    hell = [{tag(t) for t, x in (stat.get(e) or {}).items() if x is not None} for e in sonne]

    def stunde(t):
        if any(tag(t) not in h for h in hell):
            return None
        um = dt.datetime.fromtimestamp(t + 1800, UTC).isoformat()
        Z = {e: {'entity_id': e, 'state': repr(float(x[t])), 'attributes': einheit.get(e) or {}, 'last_updated': um, 'last_reported': um, 'last_changed': um} for e, x in stat.items() if x.get(t) is not None}
        Z.update({e: z for e, z in _norm.zustaende_dazu(Z, spec).items() if z.get('state') not in ('unavailable', 'unknown', None)})
        if ort_:
            g = sonne_hoch(t, *ort_); Z['sun.sun'] = {'state': 'above_horizon' if g > -1.0 else 'below_horizon', 'attributes': {'elevation': g}}
        r = grundlast.rechne(S_, basis_anlage.umkehren_zustaende(Z), dt.datetime.fromtimestamp(t, UTC)); s = str(r.get('status') or '')
        if r['w'] is not None and r['w'] < grundlast.BILANZ_LEER_W and not S_.get('zusatzakku') and (grundlast.akku_w(S_, Z) or 0) >= grundlast.ORT_AB_W:
            return None   # BILANZ_V1: der Akku speist, und im Haus bliebe nichts -- die Stunde sagt nichts ueber den Verbrauch
        return None if r['w'] is None or 'AUSFALL' in s or 'SPITZE' in s else float(r['w'])
    alle = sorted({t for x in stat.values() for t in x})
    vor = [(t, w) for t, w in ((t, stunde(t)) for t in alle if t < erst) if w is not None]
    if len(vor) < VOR_MIN_H:
        return []
    ab = sorted(abs(w - eigen[t]) - max(100.0, 0.25 * eigen[t]) for t, w in ((t, stunde(t)) for t in sorted(eigen)[1:]) if w is not None)
    if len(ab) >= VOR_PROBE_H and ab[len(ab) // 2] > 0:
        return None
    return [{'start': t * 1000.0, 'mean': w} for t, w in vor]

def n_im_median(werte):
    """[(schluessel, W, urlaub)] -> {schluessel: Zahl der Stunden, die profil_rechnen in den Median nimmt} (ohne Urlaub, ausser es blieben
    weniger als URLAUB_MIN_WERTE). Rein."""
    alle, ohne = {}, {}
    for k, _w, u in werte:
        alle[k] = alle.get(k, 0) + 1
        if not u:
            ohne[k] = ohne.get(k, 0) + 1
    return {k: (ohne.get(k, 0) if (ohne.get(k, 0) >= URLAUB_MIN_WERTE or ohne.get(k, 0) == n) else n) for k, n in alle.items()}

def _kein_profil(grund):
    global LAST_QUELLE
    LAST_QUELLE = 'FEHLER: kein Lastprofil: ' + grund
    fehler('KALTSTART_ZR_V1 %s -- kein Plan' % LAST_QUELLE)
    sys.exit(1)

def _bis(d, pfad):
    """KALT_WEITER_V1: Epoch des juengsten Messwerts in lastprofil.json (Feld bis; eine Datei von vorher: ihre eigene Zeit) oder None. Wirft nie."""
    try:
        return float(d['bis']) if _angabe_gut(d.get('bis'), 0.0, dt.datetime.now().timestamp() + 3600) else os.path.getmtime(pfad)
    except OSError:
        return None

def luecke_text(letzt, sofort=False):
    """KALT_WEITER_V1: '' oder warum gerade nichts gelernt wird. letzt: Epoch des juengsten Messwerts; sofort: nicht erst nach LUECKE_TAGE."""
    if not (sofort or letzt and dt.datetime.now().timestamp() - letzt > LUECKE_TAGE * 86400):
        return ''
    return '%s (%s) . ' % (QUELLE_TOT_TEXT, PROFIL_QUELLE) if st(PROFIL_QUELLE) is None else VERLAUF_TEXT + ' . '

def profil_status(vorweg, bis, grund=''):
    """KALT_WEITER_V1: das gemessene Profil gilt weiter -> Status und Zeile im Fehlerkanal."""
    global LAST_QUELLE
    vom = ort(dt.datetime.fromtimestamp(bis, UTC)).strftime('%d.%m.%Y') if bis else '?'
    LAST_QUELLE = 'ZU WENIG: %sdas Lastprofil vom %s gilt weiter%s' % (vorweg, vom, grund and ' . ' + grund)
    sys.stderr.write('%s HINWEIS KALT_WEITER_V1 %s\n' % (_uhr(), LAST_QUELLE))
    return LAST_QUELLE

def profil_weiter(vorweg, letzt, grund):
    """KALT_WEITER_V1: -> (profil, meta) aus dem zuletzt gemessenen Lastprofil oder None (keines da oder kaputt). letzt: juengster Messwert der Statistik oder None."""
    global LAST_OHNE, LAST_MITTEL
    d = profil_datei(PROFIL_DATEI)
    p = {tuple(json.loads(k)): float(v) for k, v in (d.get('profil') or {}).items() if _angabe_gut(v, 0.0, PROFIL_MAX_W)}
    if not p:
        return None
    LAST_MITTEL = d.get('mittel'); LAST_OHNE = (d.get('ohne') or {}) if os.path.exists(os.path.join(os.path.dirname(PROFIL_DATEI), 'abzug.json')) else None   # ABZUG_AB_V1: was dieses Profil enthaelt, nicht was die Statistik von jetzt sagt
    bis = _bis(d, PROFIL_DATEI) or 0
    alt_ = dt.datetime.now().timestamp() - bis > PROFIL_ALT_TAGE * 86400
    return p, '%s, KALT_WEITER_V1: %s' % (PROFIL_QUELLE, profil_status(vorweg or luecke_text(max(bis, letzt or 0), sofort=alt_), bis, grund))

def kaltstart(profil, werte, rows, letzt=None):
    """Weniger als PROFIL_MIN_ZEILEN Stunden Langzeitstatistik -> (profil, meta): das zuletzt gemessene Lastprofil (KALT_WEITER_V1), an einem neuen Standort die
    Angabe, gleitend durch das Gemessene ersetzt. Ohne beides Status im Fehlerkanal, rc 1, kein Plan (die Reihe wird nicht erfunden)."""
    global LAST_QUELLE
    n_zeilen = sum(1 for r in rows if r.get('mean') is not None); vorweg = ''
    if st(PROFIL_QUELLE) is None or rows and not n_zeilen:
        vorweg = '%s (%s) . ' % (QUELLE_TOT_TEXT, PROFIL_QUELLE)
    vom_verlauf = bool(VOR_VERWORFEN and profil_datei(PROFIL_DATEI).get('vor_h'))   # das alte Profil stammt aus dem Verlauf, den die eigenen Stunden gerade widerlegt haben: dann lieber die Angabe
    w, txt = angabe_lesen() if vom_verlauf else (None, '')
    w_ = profil_weiter(vorweg, letzt, 'die Langzeitstatistik hat nur %d Stunden (gemessen ab %d)' % (n_zeilen, PROFIL_MIN_ZEILEN)) if w is None else None
    if w_:
        return w_
    w, txt = (w, txt) if vom_verlauf else angabe_lesen()
    if w is None:
        if txt == 'keine Angabe':
            _kein_profil('weder Historie (%d Stunden Langzeitstatistik, gemessen ab %d) noch Angabe des Standorts (Kennwert grundlast_w oder '
                         'jahresverbrauch_kwh am Ding am Platz netz)' % (n_zeilen, PROFIL_MIN_ZEILEN))
        _kein_profil('zu wenig Historie (%d Stunden Langzeitstatistik, gemessen ab %d) und die Angabe des Standorts gilt nicht: %s' % (
            n_zeilen, PROFIL_MIN_ZEILEN, txt))
    n_je = n_im_median(werte)
    w, txt = nachgezogen(w, txt)
    p = startprofil_mischen(profil, n_je, w)
    n_gem = sum(1 for k in p if n_je.get(k) and k in profil)
    LAST_QUELLE = ('ZU WENIG: %sStartprofil aus der Angabe des Standorts (%s), %d von 48 Schluesseln teils gemessen (%d Stunden Langzeitstatistik, '
                   'Anteil gemessen n / (n + %g), ab %d Stunden gemessen)' % (vorweg, txt, n_gem, n_zeilen, STARTPROFIL_N0, PROFIL_MIN_ZEILEN))
    sys.stderr.write('%s HINWEIS KALTSTART_ZR_V1 %s\n' % (_uhr(), LAST_QUELLE))
    return p, '%s, KALTSTART_ZR_V1: %s' % (PROFIL_QUELLE, LAST_QUELLE)

def angabe_fuellen(profil, meta):
    """Gemessenes Profil: Schluessel ohne Messung bekommen die gueltige Angabe des Standorts statt 450 W. Alle 48 belegt (Referenzstandort) oder
    keine gueltige Angabe -> unveraendert (bei 48 wird die Angabe gar nicht gelesen)."""
    global LAST_QUELLE
    fehlt = [(we, h) for we in (False, True) for h in range(24) if (we, h) not in profil]
    if not fehlt:
        return profil, meta
    w, txt = angabe_lesen()
    if w is None:
        return profil, meta
    w, txt = nachgezogen(w, txt)
    p = dict(profil)
    for k in fehlt:
        p[k] = round(w, 0)
    LAST_QUELLE = ('%s, ' % LAST_QUELLE if LAST_QUELLE.startswith('ZU WENIG') else 'OK: gemessen, ') + (   # KALT_WEITER_V1: der Grund bleibt stehen
        '%d von 48 Schluesseln aus der Angabe des Standorts (%s), bis sie gemessen sind' % (len(fehlt), txt))
    return p, '%s, KALTSTART_ZR_V1: %s' % (meta, LAST_QUELLE)
# --- /KALTSTART_ZR_V1 ---

# --- PREIS_FEST_ZR_V1 (23.11.2026, EW3 T1; Kopf oben) ---
def tarif_fest_lesen():
    """-> (EUR/kWh | None, Text). Der feste Tarif des Standorts: nur ohne Rolle preis.tibber und mit Kennwert bezug_ct_kwh am Platz netz. Wirft nie."""
    try:
        basis_anlage.ent('preis.tibber')
        return None, 'Rolle preis.tibber zugeordnet'
    except basis_anlage.RolleFehlt:
        pass
    except Exception as ex:
        return None, ('Standort unlesbar: %s' % ex)[:120]
    try:
        ct = basis_anlage.kennwert('netz', 'bezug_ct_kwh')
    except Exception as ex:
        return None, ('Kennwert bezug_ct_kwh unbrauchbar: %s' % ex)[:160]
    if ct is None:
        return None, 'kein Kennwert bezug_ct_kwh am Platz netz'
    return ct / 100.0, 'FESTER TARIF %g ct/kWh (Angabe des Standorts)' % ct
# --- /PREIS_FEST_ZR_V1 ---

# --- MUST_BEFUND_ZR_V1 (23.11.2026, EW3 T1 Nachbesserung; Kopf oben) ---
def _must_befund():
    """-> '' ohne Befund (der Abbruch-Text bleibt zeichengleich), sonst ' -- der Standort meldet n Befund(e) (pruefe), zuerst: ...'. Wirft nie."""
    try:
        _b = basis_anlage.pruefe()
        return (' -- der Standort meldet %d Befund(e) (pruefe), zuerst: %s' % (len(_b), str(_b[0])[:160])) if _b else ''
    except Exception as _ex:
        return ' -- Standort unlesbar: %s' % str(_ex)[:120]
# --- /MUST_BEFUND_ZR_V1 ---

# --- OHNE_VORLAGE_ZR_V1 (23.11.2026, EW3 T2; Kopf oben) ---
OHNE_VORLAGE = []   # die Ersatzwerte dieses Laufs (Text); Referenzstandort: leer
_HAUS_FLOOR_HW_PCT = 5.0   # derselbe Ersatz wie der Verteiler ohne die Vorlage (vt_01 P['haus_floor_hw_pct'], Gen24 SOC_MIN 5, Notstrom 5)


def vorlage_fehlt_hier(schluessel, S_):
    """True nur, wenn der Standort die Vorlage nennt (ohne_vorlage) UND HA sie nicht kennt (S_ = /api/states). Wirft nie (kaputt -> False)."""
    try:
        return basis_anlage.ent(schluessel) not in S_ and schluessel in basis_anlage.ohne_vorlage()
    except Exception:
        return False


def vorlage_zahl(schluessel, vorgabe, ersatz, text, gilt=True):
    """Die Vorlage wie bisher (num mit dem Vorgabewert der Stelle); nur wenn sie erklaert fehlt (und gilt: ohne Hausakku gelten Floor und Deckel
    nicht, die Groesse null von ZR_DING_V1 ersetzt sie), der Ersatz -- und der Text in OHNE_VORLAGE."""
    if gilt and vorlage_fehlt_hier(schluessel, S):
        OHNE_VORLAGE.append(text)
        return ersatz
    return num(_rolle(schluessel), vorgabe)


def prognose_summe(summe, liste, vorgabe, merken=True):
    """Die Summen-Rolle wie bisher; ist sie NICHT zugeordnet und die Listen-Rolle je Dach schon: die Summe der Liste (ein toter Eintrag -> vorgabe,
    wie eine tote Summe). -> Zahl."""
    try:
        basis_anlage.ent(summe)
        return num(_rolle(summe), vorgabe)
    except basis_anlage.RolleFehlt:
        pass
    except Exception:
        return num(_rolle(summe), vorgabe)
    try:
        L = basis_anlage.liste(liste)
    except Exception:
        return num(_rolle(summe), vorgabe)
    w = [num(e_, None) for e_ in L]
    if not L or any(x is None for x in w):
        return vorgabe
    if merken:
        OHNE_VORLAGE.append('%s = Summe der %d Werte je Dach' % (summe, len(L)))
    return sum(w)

def _rest_ohne_rolle():   # PROGNOSE_REST_ZR_V1: True nur, wenn am PV-Ding die Rolle pv.prognose_rest_kwh nicht zugeordnet ist (ohne PV-Ding nie; wirft nie; kaputt -> False)
    try:
        basis_anlage.ent('pv.prognose_rest_kwh')
        return False
    except basis_anlage.RolleFehlt:
        try:
            return basis_anlage.hat_platz('pv')
        except Exception:
            return False
    except Exception:
        return False
# --- /OHNE_VORLAGE_ZR_V1 ---

def selftest():
    t0 = dt.datetime(2026, 7, 20, 6, 0, tzinfo=LOKAL)
    reihe = []
    for i in range(HORIZONT):
        t = t0 + dt.timedelta(hours=i)
        pv = max(0.0, math.sin((t.hour - 5) / 16.0 * math.pi)) * 8000 if 5 <= t.hour <= 21 else 0.0
        reihe.append({'t': t, 'pv_w': pv, 'last_w': 400.0, 'wp_w': 0.0, 'preis': 0.25})
    batt = {'soc': 50.0, 'floor': 15.0, 'deckel': 80.0, 'kap': 19.68, 'eta': 0.864,
            'verfuegbar': True, 'max_charge_w': MAX_CHARGE_W}
    k = simuliere(reihe, batt)
    ok = True
    def chk(name, cond):
        nonlocal ok
        print('  [%s] %s' % ('ok' if cond else 'FEHLER', name)); ok = ok and cond
    print('== SELFTEST ==')
    from basis.publish import mqtt_ziele as _mz   # MQTT_HOST_AUS_HASS_V1
    _mzr = _mz(open(os.path.abspath(__file__), encoding='utf-8').read())
    chk('MQTT_HOST_AUS_HASS_V1: die Verbindung zum Broker ueber mqtt_host %s' % (_mzr,), _mzr == (1, []))
    chk('Budget > 0', k['budget_kwh'] > 0)
    chk('Pool nie ueber Deckel', all(r['pool_kwh'] <= k['pool_max'] + 1e-6 for r in reihe))
    chk('kein Netz am Sonnentag', k['grid_kwh'] < 3.0)
    # --- G15_PSPROBE_V1 (28.07.2026) --- (VOLL_AB_WEG_V1: die Probe des Peak-Shaving-Zweigs ist mit dem Zweig weg)
    # Der LIVE-Fall bekommt zum ersten Mal eine eigene Probe: die Ladedrossel muss
    # wirken. Mit 500 W statt MAX_CHARGE_W muss der Akku deutlich spaeter voll werden -
    # sonst ist cap_w in simuliere() wirkungslos oder invertiert.
    b_lo = dict(batt, max_charge_w=500.0)
    r_lo = [dict(r) for r in reihe]
    k_lo = simuliere(r_lo, b_lo)
    chk('Ladedrossel wirkt: 500 W fuellt spaeter als %d W' % int(MAX_CHARGE_W),
        k['voll_um'] is not None
        and (k_lo['voll_um'] is None or k['voll_um'] < k_lo['voll_um']))
    # --- /G15_PSPROBE_V1 ---
    chk('nachts Export 0', all(r['export_kwh'] == 0 for r in reihe if r['pv_w'] == 0))
    b2 = dict(batt, verfuegbar=False)
    r2 = [dict(r) for r in reihe]
    k2 = simuliere(r2, b2)
    chk('nicht verfuegbar -> mehr Netz', k2['grid_kwh'] > k['grid_kwh'])
    # --- SAUNA_WOCHE_V1: Tage aus der PV-Kurve
    _pv = {t0 + dt.timedelta(hours=i): 1000.0 * (i % 24) for i in range(-30, 24 * 9)}
    _tg, _ts, _pk = tage_aus_pv(_pv, t0, 'energy/solar_forecast', {(False, 5): 300.0, (True, 5): 700.0})
    _k = sorted(_tg)
    chk('Tage: ab heute, hoechstens 8, je 24 Stunden, Wert je Stunde in kW', _ts == 'OK' and len(_k) == 8 and _k[0] == t0.strftime('%Y-%m-%d')
        and all(len(_tg[d]) == 24 for d in _k))
    _d1 = t0 + dt.timedelta(days=1)
    chk('Tage: Stunde 10 morgen = Wert der Kurve an dieser Stunde', _tg[_d1.strftime('%Y-%m-%d')][10] == round(_pv[_d1.replace(hour=10)] / 1000.0, 2))
    chk('Tage: gestern fehlt', (t0 - dt.timedelta(days=1)).strftime('%Y-%m-%d') not in _tg)
    chk('Profil: werktag/wochenende je 24, Default 0,45', _pk['werktag'][5] == 0.3 and _pk['wochenende'][5] == 0.7 and _pk['werktag'][0] == 0.45 and len(_pk['wochenende']) == 24)
    chk('Formfallback -> AUS, keine Tage', tage_aus_pv(_pv, t0, 'FALLBACK-form (grob!)', {})[:2] == ({}, 'AUS: PV-Quelle FALLBACK-form (grob!)'))
    chk('leer -> AUS', tage_aus_pv({}, t0, 'energy/solar_forecast', {})[1].startswith('AUS'))
    chk('kaputt -> FEHLER, wirft nicht', tage_aus_pv({'x': 1}, t0, 'energy/solar_forecast', {})[1].startswith('FEHLER'))
    # --- PV_KURVE_ZR_V1: Auffuellen hinter dem Horizont der Quelle mit der eigenen Prognose
    _h0 = t0.replace(hour=0)
    _q2 = {_h0 + dt.timedelta(hours=i): 500.0 for i in range(48)}            # Dienst: heute + morgen
    _er = {_h0 + dt.timedelta(hours=i): 100.0 for i in range(24 * 9)}        # eigene: 9 Tage
    _a, _qq = pv_auffuellen(_q2, 'energy/solar_forecast', _er, t0)
    chk('Auffuellen: Dienst-Tage bleiben, ab Tag 3 die eigene, hoechstens 8 Tage', _a[_h0 + dt.timedelta(hours=30)] == 500.0
        and _a[_h0 + dt.timedelta(hours=50)] == 100.0 and max(_a).date() == (_h0 + dt.timedelta(days=7)).date() and len(_a) == 24 * 8
        and _qq == 'energy/solar_forecast + eigene Prognose ab %s' % (_h0 + dt.timedelta(days=2)).date().isoformat())
    _gt = lambda tage, bis=24, wh=100.0: {_h0 + dt.timedelta(days=_d, hours=_h): wh for _d in tage for _h in range(24 if _d != max(tage) else bis)}
    chk('PV_WAHL_V1 ganze Tage: ein letzter halber Tag und Tage hinter einer Luecke zaehlen nicht, ein bei Sonnenuntergang endender schon',
        sorted({t.date() for t in pv_ganze_tage(_gt((0, 1, 2, 3), 12), _h0.date())}) == [(_h0 + dt.timedelta(days=_d)).date() for _d in (1, 2)]
        and sorted({t.date() for t in pv_ganze_tage(_gt((0, 1, 3)), _h0.date())}) == [(_h0 + dt.timedelta(days=1)).date()]
        and len(pv_ganze_tage(dict(_gt((0, 1), 17), **{}) | {_h0 + dt.timedelta(days=1, hours=17): 0.0}, _h0.date())) == 18 and pv_ganze_tage({}, _h0.date()) == {})
    chk('Auffuellen: ohne eigene Prognose unveraendert (Referenzstandort)', pv_auffuellen(_q2, 'energy/solar_forecast', {}, t0) == (_q2, 'energy/solar_forecast'))
    _q8 = {_h0 + dt.timedelta(hours=i): 500.0 for i in range(24 * 8)}
    chk('Auffuellen: Dienst mit 8 Tagen -> nichts dazu', pv_auffuellen(_q8, 'x', _er, t0) == (_q8, 'x'))
    # --- KERN_FAKTOR_V1: ohne 'faktor' rechnet der Pool mit eta (wie bisher); mit faktor skaliert nur der Pool, Laden bleibt x eta
    r3 = [dict(r) for r in reihe]; k3 = simuliere(r3, dict(batt, faktor=batt['eta']))
    chk('Kern-Faktor = eta -> identisch zu ohne Faktor', k3 == k and all(a_['pool_kwh'] == b_['pool_kwh'] for a_, b_ in zip(r3, reihe)))
    r4 = [dict(r) for r in reihe]; k4 = simuliere(r4, dict(batt, faktor=0.885))
    chk('Kern-Faktor 0,885 -> pool_max = (deckel-floor) x kap x 0,885', abs(k4['pool_max'] - round(0.65 * 19.68 * 0.885, 2)) < 0.006)
    r5 = [dict(r) for r in reihe]; k5 = simuliere(r5, dict(batt, faktor=0.80))
    chk('kleinerer Faktor -> Budget nie groesser', k5['budget_kwh'] <= k4['budget_kwh'] and k5['pool_max'] < k4['pool_max'])
    # --- AKKU_LADEGRENZE_V1: 97 % bei Grenze 90: der Start zaehlt ganz, nachgeladen wird nur bis 90
    _bl = dict(batt, soc=97.0, floor=10.0, deckel=97.0, lade_deckel=90.0, kap=10.0, eta=1.0, faktor=1.0)
    _rl = [{'t': t0 + dt.timedelta(hours=i), 'pv_w': p_, 'last_w': l_, 'wp_w': 0.0, 'preis': 0.3} for i, (p_, l_) in enumerate(((1000.0, 0.0), (0.0, 2000.0), (3000.0, 0.0), (3000.0, 0.0)))]
    simuliere(_rl, _bl)
    chk('Ladegrenze: ueber ihr laedt nichts nach, der echte Stand gilt, danach nur bis zur Grenze', [r['pool_kwh'] for r in _rl] == [8.7, 6.7, 8.0, 8.0] and _rl[0]['export_kwh'] == 1.0)
    # --- VIERTEL_V1: dieselbe Reihe in Vierteln trifft je Stunde exakt die Stundenreihe
    #     (stundenkonstante Eingaenge); der Preis-Raster rechnet Viertel und Stunden richtig.
    _rq = [{'t': r['t'] + dt.timedelta(minutes=15 * _k), 'pv_w': r['pv_w'], 'last_w': r['last_w'],
            'wp_w': r['wp_w'], 'preis': r['preis']} for r in reihe for _k in range(4)]
    _kq = simuliere(_rq, dict(batt), 0.25)
    chk('Viertel == Stunde: Netz, Export, Pool je Stunde',
        all(abs(sum(x['grid_kwh'] for x in _rq[4 * i:4 * i + 4]) - r['grid_kwh']) <= 0.003
            and abs(sum(x['export_kwh'] for x in _rq[4 * i:4 * i + 4]) - r['export_kwh']) <= 0.003
            and abs(_rq[4 * i + 3]['pool_kwh'] - r['pool_kwh']) <= 0.011 for i, r in enumerate(reihe)))
    chk('Viertel == Stunde: Budget und Netz 48h', abs(_kq['budget_kwh'] - k['budget_kwh']) <= 0.011
        and abs(_kq['grid_kwh'] - k['grid_kwh']) <= 0.05)
    _rf = [{'t': x['t'], 'pv_w': x['pv_w'], 'last_w': x['last_w'], 'wp_w': x['wp_w'], 'preis': x['preis']}
           for x in _rq]
    simuliere(_rf, dict(batt))
    chk('Gegenprobe beisst: Viertel mit Schritt 1 h weichen ab',
        abs(sum(x['export_kwh'] for x in _rf) - sum(r['export_kwh'] for r in reihe)) > 0.05)
    _z = dt.datetime(2026, 9, 21, 17, 0, tzinfo=LOKAL)
    _st, _vi, _sc = preis_raster([(_z + dt.timedelta(minutes=15 * i), p) for i, p in
                                  enumerate([0.199, 0.252, 0.333, 0.414, 0.40, 0.40, 0.40, 0.40])])
    chk('Preis-Raster Viertel: Stunde = Mittel, Viertel einzeln',
        _sc == 15.0 and abs(_st[_z] - 0.2995) < 1e-9 and len(_vi) == 8
        and abs(_vi[_z + dt.timedelta(minutes=45)] - 0.414) < 1e-9)
    _st2, _vi2, _sc2 = preis_raster([(_z, 0.30), (_z + dt.timedelta(hours=1), 0.40)])
    chk('Preis-Raster Stunden: jedes Viertel traegt den Stundenwert',
        _sc2 == 60.0 and len(_vi2) == 8 and _vi2[_z + dt.timedelta(minutes=30)] == 0.30)
    _rp = [{'t': x['t'], 'pv_w': x['pv_w'] * 0.83, 'last_w': x['last_w'], 'wp_w': x['wp_w'],
            'preis': x['preis']} for x in _rq]
    simuliere(_rp, dict(batt), 0.25)
    chk('VIERTEL_V2: vorsichtige PV -- Pool nie hoeher, Netz nie kleiner als mit der Prognose',
        all(p['pool_kwh'] <= q['pool_kwh'] + 1e-9 and p['grid_kwh'] >= q['grid_kwh'] - 1e-9
            for p, q in zip(_rp, _rq)) and any(p['pool_kwh'] < q['pool_kwh'] for p, q in zip(_rp, _rq)))
    # --- /VIERTEL_V1
    # --- M12_UTC_V1: die Stunden ueber die Zeitumstellung
    if BERLIN is not None:
        _u = dt.datetime(2026, 10, 24, 20, 0, tzinfo=UTC)
        _s = zeiten_ab(ort(_u), 12)
        chk('M12: 25.10. ab 22:00 -- 02 Uhr zweimal, Versatz +02 dann +01, je 1 h, 12 eindeutige Zeiten',
            [x.hour for x in _s] == [22, 23, 0, 1, 2, 2, 3, 4, 5, 6, 7, 8] and _s[4].utcoffset() == dt.timedelta(hours=2)
            and _s[5].utcoffset() == dt.timedelta(hours=1) and all(b_ - a_ == dt.timedelta(hours=1) for a_, b_ in zip(_s, _s[1:]))
            and len(set(x.isoformat() for x in _s)) == 12 and _s[5].isoformat() == '2026-10-25T02:00:00+01:00')
        _alt = [ort(_u) + dt.timedelta(hours=i) for i in range(12)]
        chk('M12: Gegenprobe beisst -- der feste Versatz des Laufs zeigt nach der Umstellung 03 statt 02', _alt[5].hour == 3)
        chk('M12: Schluessel aus verschiedenen Wegen treffen sich', {ort(_u + dt.timedelta(hours=5)): 7}.get(_s[5]) == 7
            and {_s[5]: 7}.get(ort(dt.datetime.fromisoformat('2026-10-25T01:00:00+00:00'))) == 7)
        _m = zeiten_ab(ort(dt.datetime(2027, 3, 27, 22, 0, tzinfo=UTC)), 6)
        chk('M12: 28.03. ab 23:00 -- 02 Uhr fehlt', [x.hour for x in _m] == [23, 0, 1, 3, 4, 5])
        _q = zeiten_ab(ort(_u), 48, 15)
        chk('M12: Viertel ueber die Umstellung -- 48 eindeutig, je 900 s', len(set(_q)) == 48 and all((b_ - a_).total_seconds() == 900 for a_, b_ in zip(_q, _q[1:])))
        _pv = {x: 1000.0 * (x.hour + 1) for x in zeiten_ab(ort(dt.datetime(2026, 10, 24, 22, 0, tzinfo=UTC)), 25)}
        _tg = tage_aus_pv(_pv, ort(dt.datetime(2026, 10, 25, 9, 0, tzinfo=UTC)), 'energy/solar_forecast', {})[0]
        chk('M12: Tage am 25.10. -- 00 Uhr gehoert dazu, 18 Uhr ist 18 Uhr Ortszeit', '2026-10-25' in _tg and _tg['2026-10-25'][18] == 19.0
            and _tg['2026-10-25'][0] == 1.0 and _tg['2026-10-25'][23] == 24.0 and '2026-10-24' not in _tg)
    # LERN_BUCHUNG_V1
    import tempfile, shutil
    _td = tempfile.mkdtemp()
    try:
        _p = os.path.join(_td, 'buchung.csv')
        with open(_p, 'w', newline='') as fh:
            fh.write('an,aus,schalter,quelle\r\n2026-10-10T09:00:12+02:00,2026-10-10T15:00:40+02:00,input_boolean.hohe_last_2,HA-Verlauf\r\n'
                     'kaputt,2026-10-10T15:00:00+02:00,x,y\r\n')
        _fw, _sig, _h = buchung_lesen(_p)
        chk('Buchung: ein lesbares Fenster, die kaputte Zeile faellt weg, Signatur', len(_fw) == 1 and len(_sig) == 12 and _h == '')
        _h9 = dt.datetime(2026, 10, 10, 9, 0, tzinfo=dt.timezone(dt.timedelta(hours=2))).timestamp()
        _g = [stunde_gebucht(_h9 + i * 3600, _fw) for i in range(-1, 8)]
        chk('Buchung: 09-14 Uhr gebucht, 08 und 15 Uhr nicht (15:00:40 = 40 s)', _g == [False, True, True, True, True, True, True, False, False])
        chk('Buchung: fehlt die Datei -> keine Fenster, Hinweis', buchung_lesen(os.path.join(_td, 'nie.csv'))[0] == [] and buchung_lesen(os.path.join(_td, 'nie.csv'))[1] == 'keine')
        with open(_p, 'wb') as fh:
            fh.write(b'\xff\xfe\x00kaputt')
        chk('Buchung: unlesbare Datei -> keine Fenster, Grund, kein Absturz', buchung_lesen(_p)[1] == 'fehler' and buchung_lesen(_p)[0] == [])
        # URLAUB_LERN_V1
        _pa = os.path.join(_td, 'aus.json')   # LERN_AUSNAHME_V1
        chk('Ausnahme: fehlt die Datei -> keine Tage', ausnahme_tage(_pa) == (set(), 'keine'))
        for _x in ('{', '[]', '{"fassung": "LERN_AUSNAHME_V1"}', '{"fassung": "X", "tage": {"2026-12-01": {}}}'):
            open(_pa, 'w').write(_x)
            chk('Ausnahme: kaputte oder fremde Datei -> keine Tage', ausnahme_tage(_pa) == (set(), 'keine'))
        open(_pa, 'w').write('{"fassung": "LERN_AUSNAHME_V1", "tage": {"2026-12-02": {}, "2026-12-01": {}}}')
        _w = [('a', 500.0, False), ('a', 700.0, False), ('a', 2300.0, 'hand'), ('b', 900.0, 'hand'), ('c', 1.0, True), ('c', 2.0, 'hand')]
        chk('Ausnahme: wirkt auch bei wenigen Werten, nur ohne jeden anderen zaehlt sie mit', profil_rechnen(_w)[0] == {'a': 700.0, 'b': 900.0, 'c': 1.0})
        chk('Ausnahme: Tage und Signatur', ausnahme_tage(_pa) == ({'2026-12-01', '2026-12-02'}, '2026-12-01,2026-12-02'))
        chk('Ausnahme: Verbrauch je Tag', [{k: v for k, v in x.items() if k != 'w'} for x in tage_summe([('b', 500.0, True, 0), ('a', 1000.0, False, 7), ('b', 3000.0, False, 1)])] == [{'d': 'a', 'kwh': 1.0, 'h': 1, 'ohne_h': 0}, {'d': 'b', 'kwh': 3.5, 'h': 2, 'ohne_h': 1}])
        chk('Tag-Stunden: je Ortsstunde, nicht gemessen ist null, die doppelte Stunde zaehlt zusammen', tage_summe([('a', 100.4, False, 2), ('a', 200.0, False, 2), ('a', 0.0, False, 3)])[0]['w'] == [None, None, 300, 0] + [None] * 20)
        _pu = os.path.join(_td, 'urlaub.csv')
        with open(_pu, 'w', newline='') as fh:
            fh.write('bis,an,ende,quelle,stand\r\n2026-10-24T12:00:00+01:00,2026-10-17T04:00:00+02:00,2026-10-24T12:00:00+01:00,Saat,x\r\n'
                     'kaputt,x,y,z,w\r\n')
        _uf, _us, _uh = urlaub_lesen(_pu)
        chk('Urlaub: ein Fenster bis Ankunft + 12 h (25.10. 00:00), kaputte Zeile faellt weg', len(_uf) == 1 and len(_us) == 12 and _uh == ''
            and _uf[0][1] == dt.datetime(2026, 10, 25, 0, 0, tzinfo=dt.timezone(dt.timedelta(hours=1))).timestamp())
        chk('Urlaub: fehlt die Datei -> keine Fenster, kein Hinweis', urlaub_lesen(os.path.join(_td, 'nie.csv'))[:2] == ([], 'keine'))
        _K = (True, 12)
        _w = [(_K, 600.0, False)] * 3 + [(_K, 450.0, True)] * 4 + [((False, 3), 400.0, False)]
        _p, _nu, _r = profil_rechnen(_w)
        chk('Urlaub: Wochenende 12 Uhr ohne Urlaubsstunden 600 statt 450, 4 h ausgelassen', _p[_K] == 600.0 and _nu == 4 and _r == [])
        _p2, _n2, _r2 = profil_rechnen([(_K, 600.0, False)] * 2 + [(_K, 450.0, True)] * 4)
        chk('Urlaub: nur 2 Alltagswerte -> Median mit Urlaub, Schluessel genannt', _p2[_K] == 450.0 and _r2 == [_K])
        chk('Urlaub: ohne Urlaubsstunden = LERN_BUCHUNG_V1 (Median aller)', profil_rechnen([(_K, x, False) for x in (500.0, 700.0, 600.0)])[0] == {_K: 600.0})
        _ph = lambda *w_: profil_rechnen([(_K, float(x), False) for x in w_])[0][_K]   # LAST_HOCH_V1
        chk('Last hoch: vier von sechs Wochenendwerten um 4 kW -> 4000 statt 2500 W', _ph(400, 500, 4000, 4100, 4200, 4300) == 4000.0)
        chk('Last hoch: drei von sechs (Sauna nur samstags) -> die Kappe', _ph(400, 500, 600, 5900, 6000, 6100) == 2500.0)
        chk('Last hoch: ein und zwei Ausreisser von fuenf zaehlen nicht', _ph(500, 600, 550, 580, 23e6) == 580.0 and _ph(500, 600, 550, 9e6, 23e6) == 600.0)
        chk('Last hoch: unter fuenf Werten bleibt die Kappe', _ph(4000, 4000, 4000, 4000) == 2500.0 and _ph(400, 7000) == 2500.0)
        chk('Last hoch: mehr als 8 kW steht nie im Profil', _ph(*[23e6] * 9) == 8000.0)
        chk('Last hoch: unter der Kappe gilt der Median, nie das untere Drittel', _ph(100, 200, 300, 900, 1000, 1100, 1200) == 900.0)
        chk('Last hoch: hoch_ab bleibt stehen, sonst ab jetzt', [hoch_ab(100.0, False, 900.0), hoch_ab(100.0, True, 900.0)] == [100.0, 900.0]
            and all(hoch_ab(x_, False, 900.0) == 900.0 for x_ in (None, 'x', True, 0, -5, 901.0, float('nan'), [1])))
        # das echte lastprofil() mit gestellter Statistik: 21 Tage lang jede Stunde 6 kW
        _q = open(os.path.abspath(__file__), encoding='utf-8').read(); _q = _q[_q.index('\ndef lastprofil():'):_q.index('\nPROFIL, PROFIL_META = lastprofil()')]
        _ab0 = {}   # ABZUG_AB_V1
        _vor0 = lambda *_r: []   # VORGESCHICHTE_V1
        _jz = dt.datetime.now().timestamp(); _pf = os.path.join(_td, 'lastprofil.json')
        def _lp(ab_, ungem):
            if ab_ is None:
                if os.path.exists(_pf): os.remove(_pf)
            else:
                with open(_pf, 'w') as f_: f_.write(ab_ if isinstance(ab_, str) else json.dumps({'hoch_ab': _jz - ab_ * 86400, 'meta': 'm', 'profil': {'[true, 1]': 1.0}}))
            g_ = dict(globals(), vorgeschichte=_vor0, abzug_stand=lambda: _ab0, rollen_sig=lambda: 'r', PROFIL_DATEI=_pf, PROFIL_QUELLE='sensor.q', laden_ungemessen=lambda: ungem, buchung_lesen=lambda: ([], '', ''), urlaub_lesen=lambda: ([], '', ''), ausnahme_tage=lambda: (set(), ''),
                      ws_call=lambda m_, z_: {'sensor.q': [{'start': (_jz - h_ * 3600) * 1000, 'mean': 6000.0} for h_ in range(504, 0, -1)]})
            exec(_q, g_)
            return set(g_['lastprofil']()[0].values()), json.load(open(_pf))['hoch_ab']
        _l1, _l2, _l3, _l4 = _lp(None, False), _lp(30, False), _lp(30, True), _lp(2, False)
        chk('Last hoch: Statistik von vor dieser Fassung bleibt gekappt, hoch_ab ist heute', _l1[0] == {2500.0} and abs(_l1[1] - _jz) < 60)
        chk('Last hoch: seit 30 Tagen -> 6 kW, hoch_ab bleibt', _l2[0] == {6000.0} and abs(_l2[1] - _jz + 30 * 86400) < 1)
        chk('Last hoch: misst niemand das Laden -> gekappt, hoch_ab wandert mit', _l3[0] == {2500.0} and abs(_l3[1] - _jz) < 60)
        chk('Last hoch: erst seit zwei Tagen -> noch gekappt', _l4[0] == {2500.0})
        def _heil(x_):
            try:
                return _lp(x_, False)[0] == {2500.0} and not os.path.exists(_pf + '.neu')
            except Exception:
                return False
        _gut = json.dumps({'version': PROFIL_VERSION, 'buchung_sig': '//', 'meta': 'm', 'profil': {'[true, 1]': 7.0}})
        chk('Lastprofil: leere, abgerissene oder fremde Datei -> neu gerechnet statt kein Plan', all(_heil(x_) for x_ in ('', '{"meta": "x", "pro', '[]', _gut.replace('[true, 1]', 'x'), _gut.replace('7.0', 'null'), _gut.replace('"m"', '1'))))
        with open(_pf, 'w') as f_: f_.write(_gut)
        _g = dict(globals(), vorgeschichte=_vor0, abzug_stand=lambda: _ab0, rollen_sig=lambda: 'r', PROFIL_DATEI=_pf, laden_ungemessen=lambda: False, buchung_lesen=lambda: ([], '', ''), urlaub_lesen=lambda: ([], '', ''), ausnahme_tage=lambda: (set(), ''))
        exec(_q, _g)
        chk('Lastprofil: frische ganze Datei kommt aus dem Cache', _g['lastprofil']() == ({(True, 1): 7.0}, 'm (cache)'))
        # KALT_WEITER_V1: das echte lastprofil() samt kaltstart() und angabe_fuellen(), wenn die Statistik fehlt, die Quelle aussetzt oder der Verlauf nicht antwortet
        def _kw(n_, tot, alt, mean=300.0, angabe=600.0, wirft=None, seit_h=0, kopf=None, tage=40, verw=False):
            def _ws(m_, zeit=30):
                g_['frist'] = zeit
                if wirft:
                    raise wirft
                return {'sensor.q': [{'start': (_jz - (h_ + seit_h) * 3600) * 1000, 'mean': mean} for h_ in range(n_, 0, -1)]}
            if alt is None:
                if os.path.exists(_pf): os.remove(_pf)
            else:
                with open(_pf, 'w') as f_: json.dump(dict({'version': 'alt', 'meta': 'm', 'profil': alt}, **(kopf or {})), f_)
                os.utime(_pf, (_jz - tage * 86400,) * 2)
            _da = lambda: (open(_pf).read(), os.path.getmtime(_pf)) if os.path.exists(_pf) else None
            v_ = _da()
            g_ = dict(globals(), vorgeschichte=_vor0, abzug_stand=lambda: _ab0, rollen_sig=lambda: 'r', PROFIL_DATEI=_pf, PROFIL_QUELLE='sensor.q', laden_ungemessen=lambda: False, buchung_lesen=lambda: ([], '', ''), urlaub_lesen=lambda: ([], '', ''),
                      ausnahme_tage=lambda: (set(), ''), ws_call=_ws, st=lambda e_, d_=None: d_ if tot else '300', fehler=lambda t_: None,
                      angabe_lesen=lambda: (angabe, 'grundlast_w' if angabe else 'keine Angabe'), LAST_QUELLE='OK: gemessen', VOR_VERWORFEN=verw)
            exec(_kq, g_)
            try:
                p_, m_ = g_['angabe_fuellen'](*g_['lastprofil']())
            except SystemExit:
                p_, m_ = None, None
            return p_, g_['LAST_QUELLE'], m_, _da() == v_, g_.get('frist')
        _kq = open(os.path.abspath(__file__), encoding='utf-8').read(); _kq = _kq[_kq.index('\ndef _kein_profil('):_kq.index('\n# --- /KALTSTART_ZR_V1 ---')] + _q
        _alt = {json.dumps([we_, h_]): 200.0 + h_ for we_ in (False, True) for h_ in range(24)}; _altp = {(we_, h_): 200.0 + h_ for we_ in (False, True) for h_ in range(24)}
        _vom = ort(dt.datetime.fromtimestamp(_jz - 40 * 86400, UTC)).strftime('%d.%m.%Y')
        _k = _kw(0, True, None)
        chk('Kaltstart weiter: Quelle tot, noch nichts gemessen -> die Angabe, Status nennt es', set(_k[0].values()) == {600.0} and len(_k[0]) == 48 and _k[3]
            and _k[1].startswith('ZU WENIG: Verbrauch nicht gemessen (sensor.q) . Startprofil aus der Angabe') and _k[1] in _k[2])
        _k, _k2 = _kw(48, True, None), _kw(48, False, None)
        chk('Kaltstart weiter: Quelle tot nach 48 Stunden -> dieselbe Mischung wie mit lebender Quelle', _k[0] == _k2[0] and len(set(_k[0].values())) > 1 and _k2[1].startswith('ZU WENIG: Startprofil') and _k[1] == _k2[1].replace('ZU WENIG: ', 'ZU WENIG: Verbrauch nicht gemessen (sensor.q) . '))
        _k = [_kw(12, False, _alt, angabe=a_, kopf={'vor_h': v_}, verw=True, tage=2) for v_, a_ in ((0, 600.0), (0, None), (474, 600.0), (474, None))]
        chk('Kaltstart weiter: Verlauf verworfen -> ein ganz gemessenes Profil gilt weiter, eines aus dem Verlauf nur ohne Angabe (nie ohne Plan)', _k[0][0] == _k[1][0] == _k[3][0] == _altp and all('gilt weiter' in _k[i_][1] for i_ in (0, 1, 3))
            and 'Startprofil aus der Angabe' in _k[2][1] and _kw(12, False, None, angabe=None, verw=True)[0] is None)
        _k = _kw(50, False, None, mean=None)
        _k2, _k3 = _kw(400, False, _alt, mean=None), _kw(400, False, _alt, mean=None, tage=2)
        chk('Kaltstart weiter: Zeilen ohne einen Wert -> die Angabe oder das alte Profil, das nie leer ueberschrieben wird', set(_k[0].values()) == {600.0} and 'Verbrauch nicht gemessen' in _k[1]
            and _k2[0] == _k3[0] == _altp and _k2[3] and all('Verbrauch nicht gemessen' in x_[1] and 'nur 0 Stunden' in x_[1] for x_ in (_k2, _k3)))
        _vor5 = {'bis': _jz - 5 * 86400}; _k = _kw(30, False, _alt, kopf=_vor5)
        chk('Kaltstart weiter: Datenbank neu, Profil schon gemessen -> es gilt weiter, Datei und ihre Zeit bleiben', _k[0] == _altp and _k[3] and _k[1] == 'ZU WENIG: das Lastprofil vom %s gilt weiter . die Langzeitstatistik hat nur 30 Stunden (gemessen ab 100)' % ort(dt.datetime.fromtimestamp(_jz - 5 * 86400, UTC)).strftime('%d.%m.%Y') and _k[1] in _k[2])
        _k, _k2 = _kw(90, False, _alt, kopf={'bis': _jz - 15 * 86400}), _kw(90, False, _alt, kopf={'bis': _jz + 9e7}, tage=1)
        chk('Kaltstart weiter: seit zwei Wochen nichts gelernt, obwohl Werte kommen -> der Status sagt es; eine Zeit in der Zukunft zaehlt nicht', _k[1].startswith('ZU WENIG: Verlauf fehlt . das Lastprofil vom ')
            and _k2[1].startswith('ZU WENIG: das Lastprofil vom %s gilt weiter' % ort(dt.datetime.fromtimestamp(_jz - 86400, UTC)).strftime('%d.%m.%Y')))
        _vor0 = lambda *_r: [{'start': (_jz - (h_ + 30) * 3600) * 1000, 'mean': 700.0} for h_ in range(450, 0, -1)]
        _k = _kw(30, False, None); _kd = json.load(open(_pf)); _vor0 = lambda *_r: []
        chk('VORGESCHICHTE_V1: mit 450 Stunden davor gilt am zweiten Tag das gemessene Profil statt der Angabe; die Datei nennt sie', set(_k[0].values()) == {700.0} and _k[1] == 'OK: gemessen' and _kd['vor_h'] == 450 and _kd['rollen'] == 'r' and _kd['vor_bald'] is False and _kd['ohne'] is None)
        _k = _kw(0, True, _alt)
        chk('Kaltstart weiter: Quelle tot, Profil schon gemessen -> es gilt weiter', _k[0] == _altp and _k[1].startswith('ZU WENIG: Verbrauch nicht gemessen (sensor.q) . das Lastprofil vom %s gilt weiter . die Langzeit' % _vom))
        _k, _k2, _k3 = _kw(0, False, _alt), _kw(0, False, _alt, tage=2), _kw(0, False, _alt, tage=2, kopf={'bis': _jz - 17 * 86400})
        chk('Kaltstart weiter: seit Tagen kein neuer Wert -> der Status sagt es, nicht am ersten Tag', _k[1].startswith('ZU WENIG: Verlauf fehlt . das Lastprofil vom ' + _vom) and _k2[1].startswith('ZU WENIG: das Lastprofil')
            and _k3[1].startswith('ZU WENIG: Verlauf fehlt . das Lastprofil vom ' + ort(dt.datetime.fromtimestamp(_jz - 17 * 86400, UTC)).strftime('%d.%m.%Y')))
        _k = _kw(30, False, {k_: v_ for k_, v_ in _alt.items() if json.loads(k_)[1] > 3}, kopf=_vor5)
        chk('Kaltstart weiter: Luecken im alten Profil fuellt die Angabe, der Grund bleibt', _k[0] == {k_: v_ if k_[1] > 3 else 600.0 for k_, v_ in _altp.items()} and _k[1].startswith('ZU WENIG: das Lastprofil vom ') and '8 von 48' in _k[1])
        _k = _kw(30, False, dict(_alt, **{'[true, 5]': 9e9, '[true, 6]': -5.0}))
        chk('Kaltstart weiter: unsinnige Werte im alten Profil zaehlen nicht', _k[0][(True, 5)] == _k[0][(True, 6)] == 600.0 and _k[0][(True, 7)] == 207.0)
        _k, _k2, _k3 = _kw(0, False, _alt, wirft=RuntimeError('WS: unknown_command'), tage=2), _kw(0, True, _alt, wirft=TimeoutError('zu langsam')), _kw(30, False, _alt)
        chk('Kaltstart weiter: der Verlauf antwortet nicht -> das alte Profil gilt, nach 15 s', _k[0] == _altp and _k[3] and _k[1].startswith('ZU WENIG: Verlauf fehlt . das Lastprofil vom ') and 'antwortet nicht (WS: unknown_command)' in _k[1]
            and _k2[0] == _altp and _k2[1].startswith('ZU WENIG: Verbrauch nicht gemessen (sensor.q) . das Lastprofil') and 'zu langsam' in _k2[1] and _k[4] == _k3[4] == 15)
        try:
            _kw(0, False, None, wirft=RuntimeError('WS: unknown_command')); _k = None
        except RuntimeError as ex_:
            _k = str(ex_)
        chk('Kaltstart weiter: der Verlauf antwortet nicht und nichts gemessen -> Abbruch mit dem Grund', _k == 'WS: unknown_command')
        chk('Kaltstart weiter: weder Profil noch Angabe -> kein Plan', _kw(0, True, None, angabe=None)[0] is None and _kw(30, False, None, angabe=None)[1].startswith('FEHLER: kein Lastprofil: weder Historie (30 Stunden'))
        _k = _kw(100, True, None)
        chk('Kaltstart weiter: ab 100 Stunden gemessen, auch wenn die Quelle gerade tot ist', _k[1].startswith('OK: gemessen') and abs(json.load(open(_pf))['bis'] - _jz + 3600) < 1 and _k[4] == 30)
        _fr = {'version': PROFIL_VERSION, 'buchung_sig': '//'}
        _k, _k2, _k3 = _kw(400, True, None, seit_h=96), _kw(400, False, None, seit_h=96), _kw(400, False, None, seit_h=48)
        chk('Kaltstart weiter: volle Statistik, aber seit vier Tagen kein neuer Wert -> der Status sagt es', _k[1].startswith('ZU WENIG: Verbrauch nicht gemessen (sensor.q) . das Lastprofil vom ') and _k2[1].startswith('ZU WENIG: Verlauf fehlt . ')
            and _k3[1] == 'OK: gemessen' and _k[0] == _k3[0] and len(_k[0]) == 48)
        _vier = next(x_ for x_ in range(120, 330) if not any(ort(dt.datetime.fromtimestamp(_jz - (x_ + y_) * 3600, UTC)).weekday() > 4 for y_ in range(1, 102)))   # 101 Stunden nur Montag bis Freitag
        _k, _k2 = _kw(101, True, _alt, seit_h=_vier, tage=6), _kw(101, True, None, seit_h=_vier)
        chk('Kaltstart weiter: in einer Luecke ersetzt ein duennes Profil nie das volle', _k[0] == _altp and _k[3] and _k[1].startswith('ZU WENIG: Verbrauch nicht gemessen (sensor.q) . das Lastprofil vom ') and _k2[0][(True, 5)] == 600.0 and _k2[0][(False, 5)] == 300.0)
        _k = [_kw(0, False, _alt, tage=_t, kopf=dict(_fr, **_x)) for _t, _x in ((0.5, {}), (0.5, {'bis': _jz - 2 * 86400}), (0.5, {'bis': _jz - 3.2 * 86400}), (2, {'bis': _jz - 2 * 86400}))]
        chk('Kaltstart weiter: der Cache gilt 26 h, auch eine Datei von vorher, aber nie in einer Luecke', [x_[1][:23] for x_ in _k[:3]] == ['OK: gemessen', 'OK: gemessen', 'ZU WENIG: Verlauf fehlt'] and [x_[4] for x_ in _k] == [None, None, 15, 15])
        _k = _kw(400, False, _alt, tage=0.5, kopf=dict(_fr, bis=_jz - 4 * 86400))
        chk('Kaltstart weiter: kommen wieder Werte, ist die Meldung sofort weg', _k[1] == 'OK: gemessen' and set(_k[0].values()) == {300.0})
        _b0 = basis_anlage.hat_platz, basis_anlage.ent, basis_anlage.liste
        def _lu(da_, akku_=True):
            def _f(k_):
                if k_ not in da_:
                    raise basis_anlage.RolleFehlt(k_)
                return da_[k_]
            basis_anlage.hat_platz, basis_anlage.ent, basis_anlage.liste = (lambda p_: akku_ if p_ == 'hausakku' else None), _f, _f
            return laden_ungemessen()
        try:
            chk('Last hoch: Laden des Akkus misst niemand -> ja', _lu({}) and _lu({'akku.entlade_w': 'sensor.a'}) and _lu({'pv.ac_w': []}))
            chk('Last hoch: Laden gemessen (eigener Wert, evcc, Wechselrichter) oder kein Akku -> nein', not any((_lu({'akku.lade_w': 'sensor.b'}), _lu({'akku.w_evcc': 'sensor.c'}), _lu({'pv.ac_w': ['sensor.d']}), _lu({}, False))))
            basis_anlage.hat_platz = lambda p_: {}['weg']
            chk('Last hoch: kaputte Zuordnung wirft nicht', laden_ungemessen() is False)
        finally:
            basis_anlage.hat_platz, basis_anlage.ent, basis_anlage.liste = _b0
        chk('Last hoch: Kappe je Wert oder am Median ist dasselbe', all(min(sorted(x_)[len(x_) // 2], 2500.0) == sorted(min(y_, 2500.0) for y_ in x_)[len(x_) // 2] for x_ in ([100, 2600, 2400], [2600, 2700], [2500, 2501, 1, 9999])))
        _h = dt.datetime(2026, 10, 17, 3, 0, tzinfo=dt.timezone(dt.timedelta(hours=2))).timestamp()
        chk('Urlaub: 17.10. 03 Uhr Alltag, 04 Uhr Urlaub; 24.10. 23 Uhr noch Urlaub, 25.10. 00 Uhr Alltag',
            [stunde_gebucht(_h, _uf), stunde_gebucht(_h + 3600, _uf)] == [False, True]
            and [stunde_gebucht(_uf[0][1] - 3600, _uf), stunde_gebucht(_uf[0][1], _uf)] == [True, False])
    finally:
        shutil.rmtree(_td, ignore_errors=True)
    # KALTSTART_ZR_V1
    _a = lambda kw_: angabe_aus_kennwerte([{'platz': 'netz', 'kennwerte': kw_}])
    chk('Kaltstart: grundlast_w 600 -> 600 W', _a({'grundlast_w': 600})[0] == 600.0)
    chk('Kaltstart: jahresverbrauch_kwh 4380 -> 500 W (kWh x 1000 / 8760)', _a({'jahresverbrauch_kwh': 4380})[0] == 500.0)
    chk('Kaltstart: beide gueltig -> grundlast_w gilt, der Text sagt es und meldet den Widerspruch', _a({'grundlast_w': 700, 'jahresverbrauch_kwh': 4380})[0] == 700.0
        and 'gilt vor jahresverbrauch_kwh' in _a({'grundlast_w': 700, 'jahresverbrauch_kwh': 4380})[1]
        and 'widersprechen' in _a({'grundlast_w': 600, 'jahresverbrauch_kwh': 20000})[1] and 'widersprechen' not in _a({'grundlast_w': 500, 'jahresverbrauch_kwh': 4380})[1])
    chk('Kaltstart: unsinnig (Bereich, Text, Wahrheitswert, 0, nan, riesig, eine von zwei) -> keine Angabe, Grund genannt',
        all(_a(kw_)[0] is None and _a(kw_)[1].startswith('Angabe unsinnig') for kw_ in (
            {'grundlast_w': 49}, {'grundlast_w': 5001}, {'grundlast_w': '600'}, {'grundlast_w': True}, {'grundlast_w': 0}, {'grundlast_w': 10 ** 400},
            {'grundlast_w': float('nan')}, {'jahresverbrauch_kwh': 499}, {'jahresverbrauch_kwh': 50001}, {'grundlast_w': 600, 'jahresverbrauch_kwh': 10})))
    chk('Kaltstart: Grenzen gelten (50 W, 5000 W, 500 kWh, 50000 kWh)', _a({'grundlast_w': 50})[0] == 50.0 and _a({'grundlast_w': 5000.0})[0] == 5000.0
        and _a({'jahresverbrauch_kwh': 500})[0] is not None and _a({'jahresverbrauch_kwh': 50000})[0] is not None)
    chk('Kaltstart: ohne Angabe -> keine', _a({})[:2] == (None, 'keine Angabe') and angabe_aus_kennwerte([])[0] is None)
    chk('Kaltstart: eine Angabe an einem anderen Ding zaehlt nicht', angabe_aus_kennwerte([{'platz': None, 'kennwerte': {'grundlast_w': 600}}])[0] is None)
    _m = startprofil_mischen({(False, 5): 900.0}, {(False, 5): 3}, 600.0)
    chk('Kaltstart: 48 Schluessel; n 3 -> halb gemessen (750), ohne Messung die Angabe', len(_m) == 48 and _m[(False, 5)] == 750.0 and _m[(True, 5)] == 600.0)
    chk('Kaltstart: der Anteil gemessen waechst mit n (1 -> 675, 9 -> 825)', startprofil_mischen({(False, 5): 900.0}, {(False, 5): 1}, 600.0)[(False, 5)] == 675.0
        and startprofil_mischen({(False, 5): 900.0}, {(False, 5): 9}, 600.0)[(False, 5)] == 825.0)
    _tw = lambda h, w, u=False: ((False, h), w, u)
    _t1 = [_tw(h, 900.0 if 11 <= h < 16 else 500.0) for h in range(24)]; _mw = (5 * 900.0 + 19 * 500.0) / 24.0
    chk('ANGABE_NACH_V1: ab einem vollen Tag zieht das gemessene Mittel die Angabe nach (24 h -> zwei Drittel), davor nicht', abs(angabe_nachziehen(270.0, mittel_tag(_t1)) - (2 * _mw + 270.0) / 3.0) < 0.1
        and mittel_tag(_t1[:23]) is None and mittel_tag([]) is None and angabe_nachziehen(270.0, None) == 270.0)
    chk('ANGABE_NACH_V1: je Tagesstunde gemittelt (die doppelte Nacht wiegt nicht doppelt), Urlaub zaehlt nicht', abs(angabe_nachziehen(270.0, mittel_tag(_t1 + [_tw(h, 500.0) for h in range(8)])) - (32 * _mw + 12 * 270.0) / 44.0) < 0.1
        and mittel_tag([_tw(h, 100.0, True) for h in range(24)]) is None and mittel_tag(_t1 + [_tw(h, 90.0, True) for h in range(24)]) == mittel_tag(_t1))
    _K5 = (False, 5)
    chk('Kaltstart: n zaehlt die Stunden im Median (3 Alltag + 4 Urlaub -> 3; 2 Alltag + 4 Urlaub -> 6)',
        n_im_median([(_K5, 1.0, False)] * 3 + [(_K5, 1.0, True)] * 4) == {_K5: 3} and n_im_median([(_K5, 1.0, False)] * 2 + [(_K5, 1.0, True)] * 4) == {_K5: 6})
    import grundlast as _glz
    import tempfile
    # ABZUG_AB_V1: _mo ist Montag, der 4. Januar 2027, 0 Uhr UTC
    _mo = 1799020800.0; _kb = 'b|' + _kurz('sensor.b'); _kc = 'b|' + _kurz('sensor.c'); _GA = [('b', ['sensor.b'], False)]; _A1 = abzug_merken({}, _GA, lambda e: True, _mo); _A2 = abzug_merken(_A1, _GA, lambda e: True, _mo + 3600); _A3 = abzug_merken(_A2, _GA, lambda e: False, _mo + 7200)
    chk('ABZUG_AB_V1: seit wann abgezogen wird; eine kurze Luecke zaehlt nicht, eine lange beginnt neu, ein berichtigter Zaehler auch, Altes faellt weg', _A1 == {_kb: [[_mo, _mo]]} and _A2 == {_kb: [[_mo, _mo + 3600]]} and _A3 == _A2
        and abzug_merken(_A2, _GA, lambda e: True, _mo + 90000)[_kb] == [[_mo, _mo + 3600], [_mo + 90000, _mo + 90000]] and abzug_merken(_A2, [('b', ['sensor.c'], False)], lambda e: False, _mo + 3600, lambda: {_kurz('sensor.b')}) == {_kc: []}
        and abzug_merken(_A2, _GA, lambda e: False, _mo + 23 * 86400) == {_kb: []})
    chk('ABZUG_AB_V1: was am Platz des Geraets (Heizstab) schon immer abgezogen wird, gilt von Anfang an', abzug_merken({}, [('b', ['sensor.b'], True)], lambda e: False, _mo) == {_kb: [[0.0, _mo]]})
    _st = lambda a, b: [_mo + 3600.0 * h for h in range(a, b)]; _I = lambda a, b=1000: {_kb: [[_mo + 3600.0 * a, _mo + 3600.0 * b]]}
    chk('ABZUG_AB_V1: umbenannt oder getauscht (den alten Zaehler gibt es nicht mehr): es gilt weiter; an einem anderen Geraet nicht', abzug_merken(_A2, [('b', ['sensor.c'], False)], lambda e: True, _mo + 4000, lambda: {_kurz('sensor.c')}) == {_kc: [[_mo, _mo + 4000]]}
        and abzug_merken(_A2, [('c', ['sensor.c'], False)], lambda e: False, _mo + 4000, lambda: set()) == {'c|' + _kurz('sensor.c'): []})
    _A5 = {'b|' + _kurz('p1') + ',' + _kurz('p2'): [[_mo, _mo + 3600]]}; chk('ABZUG_AB_V1: von drei Phasen gab es zwei schon: kommt eine dazu, ist der alte Zaehler nicht weg und nicht falsch', list(abzug_merken(_A5, [('b', ['p1', 'p2', 'p3'], False)], lambda e: True, _mo + 4000, lambda: {_kurz(e) for e in ('p1', 'p2', 'p3')}).values()) == [[[_mo, _mo + 4000]]])
    chk('ABZUG_AB_V1: ein beschaedigter Merker heilt', [abzug_merken({_kb: x_}, _GA, lambda e: True, _mo)[_kb] for x_ in ('x', [[None, None]], [['a', 1]], [3], {}, None, [[_mo - 60, _mo - 30], 'y'])] == [[[_mo, _mo]]] * 6 + [[[_mo - 60, _mo]]])
    def _or(I_, T_, vor=(), url=()):   # je Stunde ein Wert, die Tagesstunden in UTC
        Q_ = [(t, True) for t in vor] + [(t, False) for t in T_]; U_ = [dt.datetime.fromtimestamp(t, UTC) for t, _v in Q_]
        return ohne_rechnen(I_, [((u.weekday() >= 5, u.hour), 300.0, t in url) for u, (t, _v) in zip(U_, Q_)], Q_)['b']
    _ja, _ne = '1' * 24, '0' * 24
    chk('ABZUG_AB_V1: heraus ist der Strom, sobald in einer Tagesstunde mehr Werte mit als ohne Abzug liegen (Beginn nach einem Tag, eine angefangene Stunde zaehlt nicht)', [_or(_I(24), _st(0, n))[0] for n in (24, 48, 53, 72)] == [_ne, _ne, '1' * 5 + '0' * 19, _ja]
        and _or(_I(24.5), _st(0, 72))[0] == '0' + '1' * 23 and _or(_I(24, 71.7), _st(0, 72))[0] == _ja[1:] + '0' and _or(_I(24, 71.8), _st(0, 72))[0] == _ja)
    chk('ABZUG_AB_V1: Werktag und Wochenende je fuer sich (ein Wochenende ohne Abzug darin haelt nur das Wochenende auf)', _or(_I(170), _st(96, 216)) == ['00' + '1' * 22, _ne] and _or(_I(168), _st(96, 504)) == [_ja, _ja] and _or(_I(168), _st(96, 264)) == [_ja, _ne] and _or(_I(48), _st(0, 90)) == [_ne, _ne])
    chk('ABZUG_AB_V1: ohne eine eigene Stunde zaehlt das Geraet sofort, wenn abgezogen wird; die Vorgeschichte kommt ohne es', _or(_I(0), []) == [_ja, _ja] and _or({_kb: []}, []) == [_ne, _ne] and _or(_I(30), _st(0, 30), _st(-400, 0)) == [_ja, _ja])
    chk('ABZUG_AB_V1: war der Zaehler die laengere Zeit tot, steckt der Strom wieder darin', _or({_kb: [[_mo, _mo + 36000.0], [_mo + 90 * 3600.0, _mo + 96 * 3600.0]]}, _st(0, 96))[0] == _ne)
    chk('ABZUG_AB_V1: Urlaub zaehlt nicht mit (vier Tage Alltag mit dem Geraet im Hausverbrauch, dann elf Tage Urlaub mit Abzug): der Strom steckt noch darin', _or(_I(96), _st(0, 360), url=set(_st(96, 360)))[0] == _ne and _or(_I(96), _st(0, 360))[0] == _ja)
    chk('ABZUG_AB_V1: nach 14 von 21 Tagen ist er zu jeder Wochenstunde heraus, nach drei Tagen zu keiner', all(_or(_I(336 + s_ - 168), _st(s_, s_ + 504)) == [_ja, _ja] and _or(_I(432 + s_), _st(s_, s_ + 504)) == [_ne, _ne] for s_ in range(168)))
    _az = globals(); _aa = {n_: _az.get(n_) for n_ in ('ABZUG_DATEI', 'S')}; _ga, _sl = _glz.geraete_abgezogen, _glz.standort_lesen
    try:
        with tempfile.TemporaryDirectory() as _ad:
            _az.update(ABZUG_DATEI=os.path.join(_ad, 'abzug.json'), S={'sensor.b': {'state': '5'}}); _glz.standort_lesen = lambda: {}; _glz.geraete_abgezogen = lambda s_: list(_GA); _a1 = abzug_stand(); _a2 = abzug_stand(); _dt = open(_az['ABZUG_DATEI']).read()
            _az['S'] = {'sensor.c': {'state': '5'}}; _glz.geraete_abgezogen = lambda s_: [('b', ['sensor.c'], False)]; _a3 = abzug_stand(); _az['S'] = {'sensor.b': {'state': '5'}, 'sensor.c': {'state': '5'}}; _glz.geraete_abgezogen = lambda s_: list(_GA); _a4 = abzug_stand()
            _az['S'] = {'sensor.b': {'state': 'unavailable'}, 'sensor.c': {'state': '5'}}; _glz.geraete_abgezogen = lambda s_: [('b', ['sensor.c'], False)]; _a7 = abzug_stand(); _az['S'] = {'switch.b': {'state': 'on'}, 'sensor.c': {'state': '5'}}
            open(_az['ABZUG_DATEI'], 'w').write(json.dumps({'je': {'b|' + _kurz('switch.b'): [[_mo, dt.datetime.now().timestamp()]]}})); _a8 = abzug_stand(); _glz.geraete_abgezogen = lambda s_: list(_GA); _az['S'] = {'sensor.b': {'state': '5'}}
            open(_az['ABZUG_DATEI'], 'w').write('{"je": {"' + _kb + '": "x"}}'); _a5 = abzug_stand(); _az['ABZUG_DATEI'] = os.path.join(_ad, 'fehlt', 'abzug.json'); _a9 = abzug_stand(); _glz.geraete_abgezogen = lambda s_: []; _a6 = abzug_stand()
        chk('ABZUG_AB_V1: der Merker auf der Platte: bleibt, geht mit einem umbenannten Zaehler mit, auch wenn der alte noch als stumm dasteht oder ein Schalter war, beginnt beim berichtigten neu, heilt, gilt auch, wenn er sich nicht schreiben laesst, nennt keine Entity; ohne solches Geraet keiner',
            _a2[_kb][0][0] == _a1[_kb][0][0] == _a3[_kc][0][0] < _a4[_kb][0][0] and _a5[_kb][0][0] >= _a4[_kb][0][0] and _a7[_kc][0][0] == _a4[_kb][0][0] and _a8[_kc][0][0] == _mo and len(_a9[_kb]) == 1 and _a6 == {} and 'sensor' not in _dt and json.loads(_dt)['je'] == _a2)
    finally:
        _az.update(_aa); _glz.geraete_abgezogen, _glz.standort_lesen = _ga, _sl
    # VORGESCHICHTE_V1: 21 Tage Stundenmittel, wie Home Assistant sie vor der App aufgezeichnet hat -- Haus 300 W, mittags 1500 W; dazu Sonne, Akku (eine Leistung mit Vorzeichen in kW, normiert),
    # Auto (kW), Warmwasser-Waermepumpe am eigenen Zaehler; das Netz ist, was uebrig bleibt
    import grundlast as _gl
    from basis import warmwasser as _wwv
    _t0v = 1766700000 // 86400 * 86400 - 21 * 86400; _T = [_t0v + 3600 * i for i in range(504)]; _hv = lambda t: 1500.0 if 11 <= t // 3600 % 24 < 14 else 300.0
    _pvv = lambda t: 2000.0 if 9 <= t // 3600 % 24 < 14 else 0.0; _akv = lambda t: -0.8 if _pvv(t) else 0.25; _auv = lambda t: 11.0 if t // 3600 % 60 == 20 else 0.0; _wpv = lambda t: 500.0 if t // 3600 % 24 in (12, 13, 14) else 8.0
    _nzv = lambda t: _hv(t) + _wpv(t) + 1000.0 * (_auv(t) - _akv(t)) - _pvv(t)
    _stv = {n: {t: f(t) for t in _T} for n, f in (('sensor.nz', _nzv), ('sensor.pv', _pvv), ('sensor.ak', _akv), ('sensor.au', _auv), ('sensor.wp', _wpv))}
    _ehv = {n: {'unit_of_measurement': u} for n, u in (('sensor.nz', 'W'), ('sensor.pv', 'W'), ('sensor.ak', 'kW'), ('sensor.au', 'kW'), ('sensor.wp', 'W'))}
    _kv = basis_anlage.katalog()['eintraege']; _spv = {'sensor.es_norm_akku_%s_w' % x: ('akku.%s_w' % x, {'quelle': 'sensor.ak', 'nur': n}, _kv['akku.%s_w' % x]) for x, n in (('lade', 'minus'), ('entlade', 'plus'))}
    _Sv = {'netz': 'sensor.nz', 'ac': None, 'pv': 'sensor.pv', 'akku_aus': 'sensor.es_norm_akku_entlade_w', 'akku_ein': 'sensor.es_norm_akku_lade_w', 'akku_netto': None, 'sonne': 'sun.sun', 'abzug': [('auto.w', 'sensor.au', 1000.0)]}
    _wg = _wwv.geraete; _wwv.geraete = lambda a: [{'id': 'w', 'name': 'w', 'messung': ['sensor.wp'], 'kontakte': [], 'thermostat': None}]; _um = basis_anlage.umkehren_zustaende; basis_anlage.umkehren_zustaende = lambda Z: Z
    try:
        _erst = _T[480]; _vr = lambda st_=None, S_=None, eig=None, ort_=None, sonne_=('sensor.pv',): vorgeschichte_rechnen(st_ or _stv, S_ or _Sv, _spv, _ehv, _erst, eig or {}, ort_, sonne_); _soll = [(t * 1000.0, _hv(t)) for t in _T[:480]]
        _v = _vr(); chk('VORGESCHICHTE_V1: aus Netz, Sonne, Akku, Auto und Warmwasser wird Stunde fuer Stunde der Hausverbrauch, nur vor der ersten eigenen', [(r['start'], r['mean']) for r in _v] == _soll)
        _p = profil_rechnen([((False, int(r['start'] // 3600000 % 24)), r['mean'], False) for r in _v])[0]; chk('VORGESCHICHTE_V1: das Lastprofil kennt den Mittag am ersten Tag', _p[(False, 12)] == 1500.0 and _p[(False, 3)] == 300.0)
        _ohne = lambda n, weg: dict(_stv, **{n: {t: x for t, x in _stv[n].items() if not weg(t)}})
        chk('VORGESCHICHTE_V1: fehlt in einer Stunde ein Zaehler, faellt sie weg; fehlt er ganz oder sind es keine zwei Tage, gibt es keine', len(_vr(_ohne('sensor.wp', lambda t: t % 86400 == 0))) == 460 and _vr(_ohne('sensor.wp', lambda t: True)) == []
            and _vr(_ohne('sensor.ak', lambda t: True)) == [] and _vr({n: {t: x for t, x in d.items() if t >= _T[433]} for n, d in _stv.items()}) == [])
        chk('VORGESCHICHTE_V1: die eigenen Stunden sind die Gegenprobe (steckt das Warmwasser noch darin, gilt sie; ein falsches Vorzeichen am Akku verwirft alles)', len(_vr(eig={t: _hv(t) + _wpv(t) for t in _T[480:]})) == 480
            and _vr(dict(_stv, **{'sensor.ak': {t: -2 * x for t, x in _stv['sensor.ak'].items()}}), eig={t: _hv(t) for t in _T[480:]}) is None)
        _still = _ohne('sensor.pv', lambda t: not _pvv(t)); chk('VORGESCHICHTE_V1: meldet der Wechselrichter nachts nichts, zaehlt er dann 0, bei Sonne fehlt die Stunde',
            [(r['start'], r['mean']) for r in _vr(_still, ort_=(52.0, 13.0))] == [x for x in _soll if _pvv(x[0] / 1000) or sonne_hoch(x[0] / 1000, 52.0, 13.0) < _gl.DAEMMERUNG_GRAD] and len(_vr(_still, ort_=(52.0, 13.0))) > 400 and len(_vr(_still)) == 100)
        _spaet = _vr(_ohne('sensor.pv', lambda t: not _pvv(t) or t < _T[300]), ort_=(52.0, 13.0))
        chk('VORGESCHICHTE_V1: wurde der Wechselrichter erst spaeter aufgezeichnet, zaehlt kein Tag davor (sonst 0 W am Mittag)', len(_spaet) > 100 and all(r['start'] / 1000 >= _T[287] for r in _spaet) and _vr(_ohne('sensor.pv', lambda t: True), ort_=(52.0, 13.0)) == [])
        chk('VORGESCHICHTE_V1: Sonnenhoehe auf zwei Grad (Sommer und Winter mittags, Mitternacht)', all(abs(sonne_hoch(dt.datetime(2026, m_, 21, h_, 40, tzinfo=UTC).timestamp(), 52.0, 13.0) - g_) < 2.0 for m_, h_, g_ in ((6, 10, 61.4), (12, 10, 14.6), (12, 22, -60.8))))
    finally:
        _wwv.geraete = _wg; basis_anlage.umkehren_zustaende = _um
    # PREIS_FEST_ZR_V1
    _e0, _k0 = basis_anlage.ent, getattr(basis_anlage, 'kennwert', None)
    def _rf(s_):
        raise basis_anlage.RolleFehlt('anlage: Rolle preis.tibber ist hier nicht zugeordnet')
    def _kaputt(p_, n_):
        raise ValueError('anlage: Kennwert bezug_ct_kwh = 0.3 -- eine Zahl von 5 bis 200 ct/kWh am Platz netz')
    try:
        basis_anlage.ent = _rf; basis_anlage.kennwert = lambda p_, n_: 32.5
        _f = tarif_fest_lesen()
        chk('fester Tarif: ohne Rolle mit Kennwert 32,5 ct -> 0,325 EUR/kWh und der Text', abs(_f[0] - 0.325) < 1e-12 and _f[1] == 'FESTER TARIF 32.5 ct/kWh (Angabe des Standorts)')
        basis_anlage.kennwert = lambda p_, n_: None
        chk('fester Tarif: ohne Rolle ohne Kennwert -> wie bisher (Tibber, sonst FALLBACK)', tarif_fest_lesen() == (None, 'kein Kennwert bezug_ct_kwh am Platz netz'))
        basis_anlage.kennwert = _kaputt
        chk('fester Tarif: kaputter Kennwert -> wie bisher, der Grund im Text', tarif_fest_lesen()[0] is None and 'unbrauchbar' in tarif_fest_lesen()[1])
        basis_anlage.ent = lambda s_: 'sensor.test_preise'; basis_anlage.kennwert = lambda p_, n_: 32.5
        chk('fester Tarif: mit Rolle (Referenzstandort) Tibber wie bisher, auch neben einem Kennwert', tarif_fest_lesen() == (None, 'Rolle preis.tibber zugeordnet'))
    finally:
        basis_anlage.ent, basis_anlage.kennwert = _e0, _k0
    _p0 = basis_anlage.pruefe   # MUST_BEFUND_ZR_V1
    def _wirft():
        raise ValueError('anlage: dinge fehlerhaft')
    try:
        basis_anlage.pruefe = lambda: []
        _m0 = _must_befund()
        basis_anlage.pruefe = lambda: ['Ding t_netz: Kennwert grundlast_w = 10 -- eine Zahl von 50 bis 5000 W am Platz netz', 'zweiter']
        _m1 = _must_befund()
        basis_anlage.pruefe = _wirft
        _m2 = _must_befund()
        chk('MUST-Abbruch: ohne Befund kein Zusatz (Text zeichengleich), mit Befund Zahl und erster Befund, unlesbar der Grund -- wirft nie',
            _m0 == '' and _m1 == ' -- der Standort meldet 2 Befund(e) (pruefe), zuerst: Ding t_netz: Kennwert grundlast_w = 10 -- eine Zahl von 50 bis 5000 W am Platz netz'
            and _m2 == ' -- Standort unlesbar: anlage: dinge fehlerhaft')
    finally:
        basis_anlage.pruefe = _p0
    try:
        _kw = ((basis_anlage.katalog().get('plaetze') or {}).get('netz') or {}).get('kennwerte') or {}
        chk('Katalog: die Bereiche von grundlast_w und jahresverbrauch_kwh am Platz netz = ANGABE_BEREICH (eine Wahrheit)',
            not _kw or all(tuple(float(x) for x in _kw[k_]['bereich']) == ANGABE_BEREICH[k_] for k_ in ANGABE_BEREICH))
    except Exception as _ex:
        chk('Katalog lesbar fuer den Bereichs-Vergleich (%s)' % _ex, False)
    # OHNE_VORLAGE_ZR_V1
    global S
    _g0 = {k_: getattr(basis_anlage, k_) for k_ in ('ent', 'liste', 'ohne_vorlage')}
    _S0 = globals().get('S'); _n0 = globals().get('num')
    def _num_t(e_, d_):   # wie num()/st() unten (die stehen hinter dem Selbsttest): tot/unbekannt -> der Vorgabewert
        try:
            v_ = S[e_]['state']
            return float(d_ if v_ in ('unknown', 'unavailable', 'none', '') else v_)
        except (KeyError, TypeError, ValueError):
            return d_
    globals()['num'] = _num_t
    def _rf(s_):
        raise basis_anlage.RolleFehlt('anlage: Rolle %s ist hier nicht zugeordnet' % s_)
    try:
        S = {'sensor.d1': {'state': '1.5'}, 'sensor.d2': {'state': '2.25'}, 'sensor.d3': {'state': 'unavailable'}, 'sensor.summe': {'state': '9'},
             'sensor.floor_tot': {'state': 'unavailable'}}
        basis_anlage.ent = lambda s_: {'akku.floor_effektiv': 'sensor.floor_x', 'pv.prognose_morgen_kwh': 'sensor.summe'}.get(s_, 'sensor.x')
        basis_anlage.ohne_vorlage = lambda: ['akku.floor_effektiv']
        del OHNE_VORLAGE[:]
        chk('ohne Vorlage: genannt und nicht in HA -> der Ersatz 5 % und der Text', vorlage_zahl('akku.floor_effektiv', 15.0, 5.0, 'T') == 5.0 and OHNE_VORLAGE == ['T'])
        basis_anlage.ohne_vorlage = lambda: []
        chk('ohne Vorlage: nicht genannt -> wie bisher (Vorgabe der Stelle), kein Text', vorlage_zahl('akku.floor_effektiv', 15.0, 5.0, 'U') == 15.0 and OHNE_VORLAGE == ['T'])
        basis_anlage.ohne_vorlage = lambda: ['akku.floor_effektiv']
        basis_anlage.ent = lambda s_: 'sensor.floor_tot'
        chk('ohne Vorlage: genannt, aber in HA da und tot -> wie bisher (tot ist nie fehlt)', vorlage_zahl('akku.floor_effektiv', 15.0, 5.0, 'V') == 15.0 and OHNE_VORLAGE == ['T'])
        def _ovk():
            raise ValueError('kaputt')
        basis_anlage.ohne_vorlage = _ovk; basis_anlage.ent = lambda s_: 'sensor.floor_x'
        chk('ohne Vorlage: kaputter Eintrag -> nie fehlt', not vorlage_fehlt_hier('akku.floor_effektiv', S))
        _fo = basis_anlage.floor_ohne_vorlage()   # FLOOR_KENNWERT_ZR_V1
        chk('ohne Vorlage: der Floor-Ersatz kommt aus basis.anlage (eine Wahrheit mit Verteiler und byd_manager; Vorgabe 15 %%) %s' % (_fo,),
            basis_anlage.FLOOR_VORGABE_PCT == 15.0 and isinstance(_fo, tuple) and isinstance(_fo[0], float) and 5.0 <= _fo[0] <= 50.0)
        del OHNE_VORLAGE[:]
        basis_anlage.ent = lambda s_: 'sensor.summe'; basis_anlage.liste = lambda s_: ['sensor.d1', 'sensor.d2']
        chk('Prognose-Summe: Summen-Rolle zugeordnet -> sie (Referenzstandort), auch neben einer Liste', prognose_summe('pv.prognose_morgen_kwh', 'pv.prognose_morgen_daecher_kwh', 0.0) == 9.0 and OHNE_VORLAGE == [])
        basis_anlage.ent = _rf
        chk('Prognose-Summe: ohne Summen-Rolle mit Liste -> Summe der Liste und der Text',
            prognose_summe('pv.prognose_morgen_kwh', 'pv.prognose_morgen_daecher_kwh', 0.0) == 3.75 and OHNE_VORLAGE == ['pv.prognose_morgen_kwh = Summe der 2 Werte je Dach'])
        basis_anlage.liste = lambda s_: ['sensor.d1', 'sensor.d3']
        chk('Prognose-Summe: ein toter Eintrag der Liste -> die Vorgabe (tot wie eine tote Summe), kein Text',
            prognose_summe('pv.prognose_morgen_kwh', 'pv.prognose_morgen_daecher_kwh', 0.0) == 0.0 and len(OHNE_VORLAGE) == 1)
        basis_anlage.liste = _rf
        chk('Prognose-Summe: weder Summe noch Liste -> wie bisher (die Vorgabe)', prognose_summe('pv.prognose_morgen_kwh', 'pv.prognose_morgen_daecher_kwh', 0.0) == 0.0 and len(OHNE_VORLAGE) == 1)
        basis_anlage.liste = lambda s_: []
        chk('Prognose-Summe: leere Liste -> die Vorgabe', prognose_summe('pv.prognose_morgen_kwh', 'pv.prognose_morgen_daecher_kwh', 0.0) == 0.0 and len(OHNE_VORLAGE) == 1)
        def _ke(s_):   # PROGNOSE_REST_ZR_V1
            raise ValueError('kaputt')
        _hp0 = basis_anlage.hat_platz
        try:
            basis_anlage.hat_platz = lambda p_: True; basis_anlage.ent = _rf; _ro1 = _rest_ohne_rolle()
            basis_anlage.hat_platz = lambda p_: False; _ro4 = _rest_ohne_rolle()
            basis_anlage.hat_platz = lambda p_: True; basis_anlage.ent = lambda s_: 'sensor.rest'; _ro2 = _rest_ohne_rolle()
            basis_anlage.ent = _ke; _ro3 = _rest_ohne_rolle()
        finally:
            basis_anlage.hat_platz = _hp0
        chk('PROGNOSE_REST_ZR_V1: rest ohne Rolle am PV-Ding erkannt; zugeordnet, ohne PV-Ding oder kaputter Standort nicht', _ro1 is True and _ro2 is False and _ro3 is False and _ro4 is False)
    finally:
        for k_, v_ in _g0.items():
            setattr(basis_anlage, k_, v_)
        S = _S0; del OHNE_VORLAGE[:]
        if _n0 is None:
            globals().pop('num', None)
        else:
            globals()['num'] = _n0
    # MELDEN_APP_V1 (e5512a): die Weiche und der Zugang (die Laeufe mit paho- und HTTP-Attrappe faehrt ein/claude/melden_gleich.py)
    chk('MELDEN_APP_V1: meldet nur mit ES_SCHATTEN=1 UND ES_MELDET=1 (ES_MELDET allein, 0, ja: nicht)',
        [meldet(u_) for u_ in ({}, {'ES_MELDET': '1'}, {'ES_SCHATTEN': '1'}, {'ES_SCHATTEN': '1', 'ES_MELDET': '1'},
                               {'ES_SCHATTEN': '1', 'ES_MELDET': 'ja'}, {'ES_SCHATTEN': '0', 'ES_MELDET': '1'})] == [False, False, False, True, False, False])
    chk('MELDEN_APP_V1: Zugang nur aus der Umgebung -- ohne MQTT_HOST oder MQTT_USER (auch leer) ein Grund, nie eine Vorgabe-Adresse',
        melden_fehlt({'MQTT_HOST': 'h', 'MQTT_USER': 'u'}) == '' and 'ohne MQTT_HOST in' in melden_fehlt({'MQTT_USER': 'u'})
        and 'ohne MQTT_USER in' in melden_fehlt({'MQTT_HOST': 'h', 'MQTT_USER': ' '}) and 'ohne MQTT_HOST und MQTT_USER in' in melden_fehlt({}))
    _q = open(os.path.abspath(__file__), encoding='utf-8').read().split('if _SCHATTEN and (not ' + '_MELDET or _UEBER_TOR):')
    chk('MELDEN_APP_V1: MQTT-Block -- Ablage nur ohne ES_MELDET, sonst paho; ohne Zugang wirft er vor dem Import von paho, der Schluss gibt rc 1',
        len(_q) == 2 and -1 < _q[1].find('raise RuntimeError(' + 'melden_fehlt())') < _q[1].find('import paho.mqtt.client') < _q[1].find('(Nacharbeit B1)')
        and 0 < _q[1].find('sys.exit(1)', _q[1].find('(Nacharbeit B1)')) - _q[1].find('(Nacharbeit B1)') < 200)
    print('Budget=%s kWh, Netz=%s kWh, voll um %s' % (k['budget_kwh'], k['grid_kwh'], k['voll_um']))
    sys.exit(0 if ok else 1)

if '--selftest' in sys.argv:
    selftest()

# ============================================================================
# HA-Zugriff
# ============================================================================
try:
    URL = E['HASS_URL'].rstrip('/'); TOKEN = E['HASS_TOKEN']
except KeyError as ex:
    raise SystemExit('ABBRUCH: %s fehlt in ~/.wp_env.' % ex)
H = {'Authorization': 'Bearer ' + TOKEN}

S = {s['entity_id']: s for s in requests.get(URL + '/api/states', headers=dict(H, **{'X-Lesetor-Letzt': '0'}), timeout=60).json()}
def _ohne_hausakku():   # ZR_DING_V1: kein Ding am Platz hausakku -- nur an einem lesbaren Standort ohne Befund, sonst nie (MUST wie vorher)
    try:   # ZR_DING_V1
        return not basis_anlage.pruefe() and not basis_anlage.hat_platz('hausakku')   # ZR_DING_V1
    except Exception:   # ZR_DING_V1
        return False   # ZR_DING_V1
OHNE_HAUSAKKU = _ohne_hausakku()   # ZR_DING_V1
MUST = ([] if OHNE_HAUSAKKU else [_rolle('akku.floor_effektiv')]) + [   # AKKU_BLIND_ZR_V1: der Ladestand fehlt hier, ein Akku ohne ihn ist kein Abbruch (BATT)
          # ZR_DING_V1
        _rolle('haus.grundlast_kw'), 'sun.sun']
if not OHNE_HAUSAKKU and vorlage_fehlt_hier('akku.floor_effektiv', S):   # OHNE_VORLAGE_ZR_V1: erklaert fehlend -> nicht in MUST, der Floor ist die Hardware-Grenze (BATT)
    MUST.remove(_rolle('akku.floor_effektiv'))
fehl = [m for m in MUST if m not in S]
if fehl:
    raise SystemExit('ABBRUCH - Gegenprobe verletzt: %s%s' % (fehl, _must_befund()))   # MUST_BEFUND_ZR_V1: der Abbruch nennt den Befund des Standorts (ohne Befund zeichengleich)

def st(e, default=None):
    try:
        v = S[e]['state']
        return default if v in ('unknown', 'unavailable', 'none', '') else v
    except KeyError:
        return default

PV_GUETE_VORGABE = 0.83   # GUETE_VORGABE_V1 (28.12.2026): so viel der Prognose kommt an drei von vier Tagen (gemessen, n = 20), wo kein Regler etwas anderes sagt


def num(e, default):
    try:
        return float(st(e, default))
    except (TypeError, ValueError):
        return default

def ws_call(msg, zeit=30):
    import websocket
    ws = websocket.create_connection(URL.replace('http', 'ws', 1) + '/api/websocket', timeout=zeit)
    r = lambda: json.loads(ws.recv())
    r(); ws.send(json.dumps({'type': 'auth', 'access_token': TOKEN}))
    if r().get('type') != 'auth_ok':
        raise RuntimeError('WS-Auth fehlgeschlagen')
    msg = dict(msg); msg['id'] = 1
    ws.send(json.dumps(msg))
    res = r(); ws.close()
    if not res.get('success', True):
        raise RuntimeError('WS: %s' % res.get('error'))
    return res.get('result')

JETZT = ort(dt.datetime.now(UTC)).replace(minute=0, second=0, microsecond=0)   # M12_UTC_V1
STUNDEN = zeiten_ab(JETZT, HORIZONT)

# ============================================================================
# PV(h) - dreistufig
# ============================================================================
PV_KURVE_ZR = True   # PV_KURVE_ZR_V1 (20.12.2026, Luecke F1-F3, BAU_2026-12-70_PREIS_PV): nach Stufe 1 (Energie-Dashboard) die Kurve der Rolle
                     # pv.prognose_kurve (basis/pv_quelle.py: Open-Meteo Solar, Solcast, evcc, auch normiert), nach evcc die eigene Prognose der App
                     # (sensor.es_pv_ersatz, PV_ERSATZ_APP_V1); hinter dem Horizont der gewaehlten Quelle fuellt die eigene Prognose die ganzen
                     # Tage bis PV_TAGE_MAX auf (Herkunft in PV_QUELLE). Ohne Rolle und ohne eigene Prognose (Referenzstandort): zeichengleich.
                     # Rueckweg: sed -i 's/^PV_KURVE_ZR = True/PV_KURVE_ZR = False/' zeitreihe.py
PV_ERSATZ_EID = 'sensor.es_pv_ersatz'
PV_EVCC_EID = 'sensor.es_pv_evcc'   # PV_EVCC_KURVE_V1 (22.12.2026): die Solar-Prognose von evcc, von der App ins Lesetor gelegt (basis/evcc_quelle.py); waehlbar wie jede andere
PV_WAHL = True   # PV_WAHL_V1 (22.12.2026, Betreiber: die mitgebrachte Prognose oder eine eigene Entity frei waehlen): traegt der Standort die Rolle pv.prognose_kurve,
                 # gilt sie ZUERST (auch sensor.es_pv_ersatz = die Prognose der App), vor Energie-Dashboard und evcc; faellt sie aus, geht es weiter wie ohne Rolle.
                 # Reicht sie nicht bis PV_TAGE_MAX, fuellen die eigene Prognose, dann Energie-Dashboard und evcc die ganzen Tage dahinter auf. Ohne Rolle (Referenzstandort)
                 # zeichengleich. Rueckweg: sed -i 's/^PV_WAHL = True/PV_WAHL = False/' zeitreihe.py (dann steht das Energie-Dashboard vor der Rolle)


def _kurve_aus(eid):
    """PV_KURVE_ZR_V1: Zustand eid aus S -> ({Stunde lokal: Wh}, Form) oder ({}, Grund). Wirft nie."""
    try:
        from basis import pv_quelle as _pq
        _tz = LOKAL if BERLIN is None else BERLIN
        r = _pq.kurve(S.get(eid), _tz)
        if r['form'] is None:
            return {}, r['grund']
        # DECKUNG_V1: nur gedeckte, zusammenhaengende Ortstage ab heute -- eine Luecke wird nie 0 Wh im Plan
        wh = _pq.ganze_tage(r, dt.datetime.now(UTC), _tz, PV_TAGE_MAX)   # echte Zeit: JETZT ist auf die Stunde abgerundet, evcc beginnt am Viertel
        if not wh:
            return {}, '%s deckt heute nicht' % r['form']
        _h = min(wh)   # PV_EVCC_KURVE_V1: beginnt die Quelle mitten in der Stunde (evcc: ab jetzt), auf die volle Stunde hochrechnen -- der Plan liest Wh je Stunde als mittlere W
        _g = sum(max(0.0, min(b_, _h + 3600.0) - max(a_, _h)) for a_, b_ in r['deckung'])
        if 0.0 < _g < 3600.0:
            wh[_h] = wh[_h] * 3600.0 / _g
        return {ort(dt.datetime.fromtimestamp(h, UTC)): x for h, x in wh.items()}, r['form']
    except Exception as ex:
        return {}, 'pv_quelle: %s' % type(ex).__name__


def _pv_dashboard():
    """1) Energy-Dashboard-Kurve (wh je Stunde, ueber alle Forecast-Eintraege summiert) -> {Stunde: Wh} oder {}. Wirft nie."""
    try:
        res = ws_call({'type': 'energy/solar_forecast'})
        agg = {}
        for entry in (res or {}).values():
            for iso, wh in (entry.get('wh_hours') or {}).items():
                t = ort(dt.datetime.fromisoformat(iso.replace('Z', '+00:00')))   # M12_UTC_V1
                t = t.replace(minute=0, second=0, microsecond=0)
                agg[t] = agg.get(t, 0.0) + float(wh)
        return agg
    except Exception as ex:
        fehler('  PV-Quelle 1 (energy/solar_forecast): %s' % ex)
        return {}


def _pv_rolle():
    """PV_KURVE_ZR_V1: 1b) die Kurve der Rolle pv.prognose_kurve -> ({Stunde: Wh}, Quelle) oder ({}, ''). Wirft nie."""
    try:
        _e = basis_anlage.ent('pv.prognose_kurve')
    except (basis_anlage.RolleFehlt, KeyError):
        return {}, ''
    _k, _f = _kurve_aus(_e)
    if not _k and _e == PV_EVCC_EID and E.get('EVCC_URL'):   # PV_EVCC_KURVE_V1: ausserhalb der App legt niemand die Entity ab -- evcc selbst fragen
        _k = _pv_evcc()
    if _k:
        return _k, {PV_ERSATZ_EID: 'eigene Prognose (Open-Meteo, Daecher des Standorts)', PV_EVCC_EID: 'Solar-Prognose von evcc'}.get(_e, 'Rolle pv.prognose_kurve (%s)' % _f)
    fehler('  PV-Quelle 1b (pv.prognose_kurve %s): %s' % (_e, _f))
    return {}, ''


def _pv_evcc():
    """2) evcc -> {Stunde: Wh} oder {}. Wirft nie."""
    if not E.get('EVCC_URL'):   # PV_EVCC_KURVE_V1: in der App tragen die Skripte die Adresse nicht, dort liegt die Reihe im Lesetor (fehlt sie: {} wie vorher)
        return _kurve_aus(PV_EVCC_EID)[0] if PV_KURVE_ZR else {}
    try:
        r = requests.get(E['EVCC_URL'].rstrip('/') + '/api/tariff/solar', timeout=15).json()
        rates = (r.get('result') or r).get('rates') or []
        agg = {}
        for x in rates:
            t = ort(dt.datetime.fromisoformat(x['start'].replace('Z', '+00:00')))   # M12_UTC_V1
            t = t.replace(minute=0, second=0, microsecond=0)
            w = float(x.get('value', x.get('price', 0)))
            agg.setdefault(t, []).append(w)
        return {t: (sum(v) / len(v)) for t, v in agg.items()}
    except Exception as ex:
        fehler('  PV-Quelle 2 (evcc): %s' % ex)
        return {}


PV_LETZTE = True   # PV_LETZTE_V1 (22.12.2026, Gesamtpruefung Paket 1): fehlt die Prognose fuer einen Tag des Plans, stand dort still 0 kWh Sonne. Jetzt der letzte brauchbare
                   # Stand (DIR/pv_letzte.json), sonst das Mittel der bekannten Tage; was ersetzt ist, steht im Attribut pv_ersatz (basis/pv_letzte.py). Mit lebender
                   # Prognose bis zum Plan-Ende (Referenzstandort): zeichengleich. Rueckweg: sed -i 's/^PV_LETZTE = True/PV_LETZTE = False/' zeitreihe.py
PV_ERSATZ_Z = None
PV_FEHLT = []      # die Tage, deren Wert im Formfallback keine Prognose ist (Sensor tot oder keine Rolle)


def pv_serie_ganz():
    """PV_LETZTE_V1: pv_serie(), Luecken ersetzt und genannt -> (agg, Quelle). Wirft nie."""
    global PV_ERSATZ_Z
    agg, quelle = pv_serie()
    try:
        if not PV_LETZTE or not basis_anlage.hat_platz('pv'):
            return agg, quelle
        from basis import pv_letzte as _pl
        _pf = os.path.join(DIR, 'pv_letzte.json')
        try:
            with open(_pf, encoding='utf-8') as f:
                alt = json.load(f)
        except (OSError, ValueError):   # noch keiner oder kaputt
            alt = None
        jetzt = ort(dt.datetime.now(UTC))
        try:   # andere Module oder eine andere Prognose: der alte Stand gilt nicht mehr
            from basis import pv_faktor as _pfk
            kenn = _pfk.schluessel(basis_anlage.standort())
        except Exception:
            kenn = None
        if isinstance(alt, dict) and alt.get('kennung', kenn) != kenn:
            alt = None
        neu, PV_ERSATZ_Z = _pl.ersetzen(alt, agg, STUNDEN, jetzt, PV_FEHLT, [JETZT.date()] if _rest_ohne_rolle() and JETZT.date() + dt.timedelta(days=1) not in PV_FEHLT else ())
        if PV_ERSATZ_Z:
            fehler('  PV-Prognose: %s' % PV_ERSATZ_Z['text'])
            if PV_ERSATZ_Z['art'] == 'ausfall':
                quelle = ('%s + ' % quelle if any(t.date() not in PV_FEHLT for t in agg) else '') + 'Ersatz: letzter Stand oder Mittel (%s)' % ', '.join(PV_ERSATZ_Z['tage'])
            if sum(x for t, x in neu.items() if t.date() == JETZT.date()) > 0:   # heute ist jetzt ersetzt
                OHNE_VORLAGE[:] = [x for x in OHNE_VORLAGE if not x.startswith('PV-Prognose Rest heute 0')]
        echt = {t: x for t, x in agg.items() if t.date() not in PV_FEHLT}
        stand = dict(_pl.merken(alt, echt, jetzt, PV_ERSATZ_Z), kennung=kenn)   # gemerkt wird nur, was eine Quelle sagt (auch Tagessummen in grober Form), nie der Ersatz
        if stand != alt:
            with open(_pf + '.neu', 'w', encoding='utf-8') as f:
                json.dump(stand, f)
            os.replace(_pf + '.neu', _pf)
        return neu, quelle
    except Exception as ex:
        fehler('  PV-Prognose, letzter Stand: %s: %s' % (type(ex).__name__, ex))
        return agg, quelle


def pv_serie():
    _ers = _kurve_aus(PV_ERSATZ_EID)[0] if PV_KURVE_ZR else {}   # PV_KURVE_ZR_V1
    if PV_KURVE_ZR and PV_WAHL:   # PV_WAHL_V1: was der Standort gewaehlt hat, zuerst
        _k, _q = _pv_rolle()
        if _k:
            _k, _q = pv_auffuellen(_k, _q, _ers, JETZT)
            if max(t.date() for t in _k) < JETZT.date() + dt.timedelta(days=PV_TAGE_MAX - 1):
                for _n, _f in (('energy/solar_forecast', _pv_dashboard), ('evcc/tariff-solar', _pv_evcc)):
                    _d = _f()
                    if _d:   # evcc nur, wenn das Energie-Dashboard nichts hat (sonst wartet jeder Lauf auf ein ausgeschaltetes evcc)
                        _k, _q = pv_auffuellen(_k, _q, pv_ganze_tage(_d, max(t.date() for t in _k)), JETZT, name=_n)
                        break
            return _k, _q
    agg = _pv_dashboard()
    if agg:
        return pv_auffuellen(agg, 'energy/solar_forecast', _ers, JETZT)   # PV_KURVE_ZR_V1: ohne eigene Prognose unveraendert
    if PV_KURVE_ZR and not PV_WAHL:   # PV_KURVE_ZR_V1
        _k, _q = _pv_rolle()
        if _k:
            return pv_auffuellen(_k, _q, _ers, JETZT)
    agg = _pv_evcc()
    if agg:
        return pv_auffuellen(agg, 'evcc/tariff-solar', _ers, JETZT)   # PV_KURVE_ZR_V1
    if _ers:   # PV_KURVE_ZR_V1: 2b) die eigene Prognose der App (Open-Meteo-Strahlung auf die Daecher des Standorts)
        return dict(_ers), 'eigene Prognose (Open-Meteo, Daecher des Standorts)'
    # 3) Formfallback: Rest heute + morgen sonnenstandsgeformt
    rest = num(_rolle('pv.prognose_rest_kwh'), None if PV_LETZTE else 0.0)   # PV_LETZTE_V1: tot ist nicht 0
    if rest is None:
        rest = 0.0; PV_FEHLT.append(JETZT.date())
    if _rest_ohne_rolle():   # PROGNOSE_REST_ZR_V1: ohne Rolle und ohne Stundenprognose kein Ersatz -- Rest heute 0 wie bisher, der Status sagt es
        OHNE_VORLAGE.append('PV-Prognose Rest heute 0 (keine Rolle, keine Stundenprognose)')
    morgen = prognose_summe('pv.prognose_morgen_kwh', 'pv.prognose_morgen_daecher_kwh', None if PV_LETZTE else 0.0)   # PV_LETZTE_V1. OHNE_VORLAGE_ZR_V1: ohne Summen-Rolle die Summe je Dach
    if morgen is None:
        morgen = 0.0; PV_FEHLT.append(JETZT.date() + dt.timedelta(days=1))
    att = S['sun.sun']['attributes']
    setz = ort(dt.datetime.fromisoformat(att['next_setting']))   # M12_UTC_V1
    aufg = ort(dt.datetime.fromisoformat(att['next_rising']))
    if setz > aufg:
        aufg2 = aufg; setz = setz if setz.date() == JETZT.date() else setz - dt.timedelta(days=1)
    def form(t, a, s):
        if not (a <= t < s):
            return 0.0
        x = (t - a).total_seconds() / max(1.0, (s - a).total_seconds())
        return math.sin(x * math.pi) ** 1.5
    agg = {}
    heute_stunden = [t for t in STUNDEN if t.date() == JETZT.date() and t >= JETZT]
    tag = (setz - aufg) if setz > aufg else dt.timedelta(days=1) - (aufg - setz)
    s_h = setz if setz.date() == JETZT.date() else JETZT; a_h = s_h - tag
    gew = {t: form(t, a_h, s_h) for t in heute_stunden}
    tot = sum(gew.values()) or 1.0
    for t in heute_stunden:
        agg[t] = rest * 1000.0 * gew[t] / tot
    a_m = aufg if aufg.date() > JETZT.date() else aufg + dt.timedelta(days=1)
    s_m = a_m + tag
    morgen_stunden = [t for t in STUNDEN if t.date() == a_m.date()]
    gew = {t: form(t, a_m, s_m) for t in morgen_stunden}
    tot = sum(gew.values()) or 1.0
    for t in morgen_stunden:
        agg[t] = morgen * 1000.0 * gew[t] / tot
    return agg, 'FALLBACK-form (grob!)'

PV_WH, PV_QUELLE = pv_serie_ganz()

# ============================================================================
# Preis(h) - Tibber direkt
# ============================================================================
def preis_serie():
    # VIERTEL_V1: erst die Viertel (so rechnet Tibber ab). Lehnt die API die Aufloesung ab,
    # laeuft die bisherige Stundenabfrage - der Stundenplan ist dann derselbe wie vorher.
    _fest, _fest_txt = tarif_fest_lesen()   # PREIS_FEST_ZR_V1: ohne Rolle preis.tibber mit Kennwert der feste Tarif -- keine Frage an Tibber, keine Fehlerzeile
    if _fest is not None:
        return ({_t: _fest for _t in STUNDEN}, _fest_txt, {_t + dt.timedelta(minutes=15 * _k): _fest for _t in STUNDEN for _k in range(4)}, 'FESTER TARIF')
    def _hole(arg):
        if _SCHATTEN:   # SCHATTEN_PREIS_V1: kein Tibber-Zugang in der App -- der Sensor aus HA (ueber das Tor), dieselbe Liste
            import schatten_rest   # SCHATTEN_PREIS_V1
            return schatten_rest.preise_aus_ha(arg, S.get(_rolle('preis.tibber')), _rolle('preis.tibber'), ort, BERLIN or LOKAL)   # SCHATTEN_PREIS_V1
        else:   # SCHATTEN_PREIS_V1: der Rechner wie bisher
            q = ('{viewer{homes{currentSubscription{priceInfo%s{'
                 'today{total startsAt} tomorrow{total startsAt}}}}}}' % arg)
            r = requests.post('https://api.tibber.com/v1-beta/gql', json={'query': q},
                              headers={'Authorization': 'Bearer ' + E['TIBBER_TOKEN']}, timeout=20).json()
            if r.get('errors') and not (r.get('data') or {}).get('viewer'):
                raise RuntimeError('GraphQL %s' % str(r.get('errors'))[:160])
            slots = []
            for h_ in r['data']['viewer']['homes']:
                pi = (h_.get('currentSubscription') or {}).get('priceInfo') or {}
                slots = (pi.get('today') or []) + (pi.get('tomorrow') or [])
                if slots:
                    break
            return [(ort(dt.datetime.fromisoformat(s_['startsAt'])), float(s_['total']))   # M12_UTC_V1
                    for s_ in slots]
    try:
        aufl = 'viertel'
        try:
            roh = _hole('(resolution: QUARTER_HOURLY)')
        except Exception as ex:
            fehler('  Tibber-Viertel abgelehnt -> Stundenabfrage: %s' % ex)
            roh, aufl = _hole(''), 'stunde (Viertel abgelehnt)'
        out, viertel, schritt = preis_raster(roh)
        if aufl == 'viertel' and schritt >= 60.0:
            aufl = 'stunde (API lieferte %d-min-Slots)' % int(schritt)
        return out, 'tibber-api (%d Slots)' % len(out), viertel, aufl
    except Exception as ex:
        fehler('  Tibber: %s -> Fallback 30 ct%s' % (ex, '' if _fest_txt == 'Rolle preis.tibber zugeordnet' else ' (fester Tarif: %s)' % _fest_txt))   # PREIS_FEST_ZR_V1: warum nicht der feste Tarif
        if _SCHATTEN:   # SCHATTEN_PREIS_V1: der Grund steht im Plan (preis_quelle)
            return {}, ('FALLBACK 0.30 (%s)' % ex)[:200], {}, 'FALLBACK'   # SCHATTEN_PREIS_V1
        return {}, 'FALLBACK 0.30', {}, 'FALLBACK'

PREIS, PREIS_QUELLE, PREIS_Q, PREIS_AUFL = preis_serie()
PREIS_MITTEL = (sum(PREIS.values()) / len(PREIS)) if PREIS else 0.30
PREIS_SCHAETZUNG = True   # PREIS_PROGNOSE_ZR_V1 (22.12.2026, BAU_2026-12-70_PREIS_PV Abschn. 6): hinter den bekannten Preisen dieselbe Schaetzung wie der Verteiler (V159):
                          # die Vorhersage der App (basis/preis_prognose.py), ohne sie der letzte bekannte Tag. Bis hierher stand dort der flache Mittelwert.
                          # Rueckweg: sed -i 's/^PREIS_SCHAETZUNG = True/PREIS_SCHAETZUNG = False/' zeitreihe.py


def _preis_schaetzung():
    """-> (Funktion Viertel -> EUR/kWh, Herkunft). Wirft nie; ohne bekannte Viertel der Mittelwert wie bisher."""
    mittel = (lambda t: PREIS_MITTEL), 'Mittelwert'
    if not PREIS_SCHAETZUNG:
        return mittel
    try:
        from basis import preis_prognose as _pp
        pg = {} if _fest_tarif() else _pp.lesen(S.get(_pp.EID), dt.datetime.now(UTC))
        hb = {} if PREIS_Q or _fest_tarif() else _pp.haus_lesen(S.get(_pp.EID), dt.datetime.now(UTC))
        if not (PREIS_Q or hb or _fest_tarif()):   # der Sensor lebt, sein Abruf ist aber zu alt fuer preis_serie: seine Preise stehen trotzdem fest
            e_ = _pp.echte(S.get(_rolle('preis.tibber')), dt.datetime.now(UTC), BERLIN or LOKAL)
            hb = (_pp.haus_gemerkt({'eid': 0, 'preise': list(e_.items())}, 0, dt.datetime.now(UTC)) or ({},))[0]
    except Exception:
        pg, hb = {}, {}
    bekannt = PREIS_Q or {ort(dt.datetime.fromtimestamp(s, UTC)): w / 100.0 for s, w in (hb or pg).items()}   # HAUSPREIS_WEG_V1 (02.01.2027): schweigt die Quelle des Hauses ganz, gelten ihre
    if not bekannt:                                                                                         # letzten Preise und dahinter der umgerechnete Boersenpreis; ohne beides der Mittelwert
        return mittel
    letzter = max(t.date() for t in bekannt)
    tag = sorted(((t.hour * 60 + t.minute, p) for t, p in bekannt.items() if t.date() == letzter))
    if len(tag) < 92:   # der letzte Tag ist nicht ganz bekannt: je Tageszeit der juengste Preis
        tag = sorted({t.hour * 60 + t.minute: p for t, p in sorted(bekannt.items())}.items())

    def f(t):
        x = hb.get(int(t.timestamp()), pg.get(int(t.timestamp())))
        if x is not None:
            return x / 100.0
        m = t.hour * 60 + t.minute
        return min(tag, key=lambda y: abs(y[0] - m))[1]
    return f, 'Vorhersage' if pg else 'letzter bekannter Tag wiederholt'


def _fest_tarif():
    return tarif_fest_lesen()[0] is not None


PREIS_SCHAETZ, PREIS_SCHAETZ_Q = _preis_schaetzung()


def preis_std(t):
    """der bekannte Stundenpreis, sonst das Mittel der geschaetzten Viertel"""
    return PREIS[t] if t in PREIS else sum(PREIS_SCHAETZ(t + dt.timedelta(minutes=15 * k)) for k in range(4)) / 4.0


def preis_vtl(t, th):
    """der bekannte Viertelpreis, sonst der bekannte Stundenpreis, sonst die Schaetzung"""
    return PREIS_Q[t] if PREIS_Q.get(t) is not None else PREIS[th] if th in PREIS else PREIS_SCHAETZ(t)

# ============================================================================
# Last(h) - Stundenprofil aus Langzeitstatistik (Cache 1 Tag)
# ============================================================================
PROFIL_DATEI = os.path.join(DIR, 'lastprofil.json')
ABZUG_DATEI = os.path.join(DIR, 'abzug.json')   # ABZUG_AB_V1
PROFIL_QUELLE = _rolle('haus.grundlast_kw')   # _stabil ab ~14 Tagen Historie umstellen

def rollen_sig():
    """VORGESCHICHTE_V1: woraus der Hausverbrauch gerechnet wird, als Text: aendert sich eine Rolle, gilt die alte Vorgeschichte nicht mehr. Wirft nie."""
    try:
        import grundlast
        from basis import norm as _norm
        S_ = grundlast.standort_lesen()
        return _kurz([S_.get(k) for k in ('netz', 'pv', 'akku_aus', 'akku_ein', 'akku_netto', 'ac', 'abzug')] + (['akku_draussen'] if S_.get('akku_draussen') else []) + [grundlast.geraete_lesen(True), [w['entity'] for w in grundlast.ladepunkte_gemerkt()], sorted(basis_anlage.umkehr_eids()),
                      {e: (k, f) for e, (k, f, _x) in _norm.spec_aus(basis_anlage.standort(), basis_anlage.katalog()).items()}])   # auch Einheit, Vorzeichen und ein neuer Ladepunkt
    except Exception:   # noqa: BLE001
        return ''

def vorgeschichte(rows, t0_=None):
    """VORGESCHICHTE_V1 (27.12.2026, Echtfall zweites Haus: am zweiten Tag kannte die App nur Abend und Nacht, plante mit 6 statt 14 kWh und sah den Akku bei 49 %, er kam auf 11 %): Home Assistant hat
    Netz, Sonne und Akku meist schon Wochen vor der App aufgezeichnet. Fehlen dem Lastprofil Tage, rechnet sie den Hausverbrauch davor aus dieser Statistik. Nur mit allen noetigen Zaehlern;
    eine Waermepumpe ohne Stromzaehler oder ein Heizgeraet, das nur am Schalter zu erkennen ist, kann niemand herausrechnen. t0_ = seit wann (monotonic) auf die Statistik gewartet wird.
    -> Zeilen wie die Statistik oder []. Wirft nie."""
    global VOR_VERWORFEN, VOR_SPAETER
    try:
        import grundlast
        from basis import norm as _norm
        std_ = lambda r: int(r['start'] / 1000 if isinstance(r['start'], (int, float)) else dt.datetime.fromisoformat(str(r['start']).replace('Z', '+00:00')).timestamp()) // 3600 * 3600
        eigen = {std_(r): float(r['mean']) for r in rows if r.get('mean') is not None}
        jetzt = int(dt.datetime.now(UTC).timestamp()) // 3600 * 3600; ab_ = jetzt - 21 * 86400; erst = min(eigen) if eigen else jetzt
        d_ = profil_datei(PROFIL_DATEI)
        if erst - ab_ < 86400 or d_.get('profil') and not d_.get('vor_h') and len(d_.get('tage') or ()) >= VOR_FERTIG_TAGE:   # voll, oder es gibt schon ein ganz gemessenes Profil aus zwei Wochen: eine spaetere Luecke fuellt niemand mit Gerechnetem
            return []
        S_ = grundlast.standort_lesen(); W = [w['entity'] for w in grundlast.ladepunkte_gemerkt()] if S_.get('auto_evcc') else []
        if S_.get('wp_schaetz') or not all(W) or set(grundlast.geraete_lesen()) - set(grundlast.geraete_lesen(True)):
            return []
        if S_.get('auto_evcc') and len(eigen) < VOR_PROBE_H and not any(os.path.exists(p) for p in (grundlast.autos_datei(), grundlast.ladepunkte_datei())):
            raise LookupError('evcc hat noch nicht geantwortet')   # evcc hat noch nie geantwortet: ein zweiter Ladepunkt zaehlte als Haushalt; nach ein paar Stunden zieht ihn auch die Grundlast nicht ab
        S_ = dict(S_, sonne='sun.sun', abzug=list(S_['abzug']) + [('weitere', e, 1.0) for e in W])
        E_ = [e for e in [S_[k] for k in ('netz', 'pv', 'akku_aus', 'akku_ein', 'akku_netto')] + list(S_['ac'] or []) + [x for _n, e, _f in S_['abzug'] for x in (e if isinstance(e, list) else [e])] + grundlast.geraete_lesen(True) if e]
        spec = _norm.spec_aus(basis_anlage.standort(), basis_anlage.katalog()); roh, _n = _norm.verlauf_eids(E_, spec)
        rest = VOR_FRIST_S - (time.monotonic() - t0_ if t0_ is not None else 0.0)   # der Plan hat 40 s: antwortet Home Assistant langsam, geht es ohne
        if rest < 3.0:
            raise TimeoutError
        res = ws_call({'type': 'recorder/statistics_during_period', 'start_time': dt.datetime.fromtimestamp(ab_, UTC).isoformat(), 'period': 'hour', 'statistic_ids': roh, 'types': ['mean']}, min(10.0, rest)) or {}
        stat = {e: {std_(r): r['mean'] for r in res.get(e) or [] if r.get('mean') is not None} for e in roh}
        einheit = {e: (S.get(e) or {}).get('attributes') or {} for e in roh}
        genannt = {q for _k, f, _x in spec.values() if isinstance(f, dict) and f.get('einheit') for q in _norm.quellen(f)}   # die Einrichtung nennt die Einheit selbst
        if any(stat[e] and e not in genannt and not einheit[e].get('unit_of_measurement') for e in roh):
            raise LookupError('die Einheit eines Zaehlers fehlt noch')   # kurz nach einem Neustart: ohne sie gaelten kW als W
        z = (S.get('zone.home') or {}).get('attributes') or {}; ort_ = (float(z['latitude']), float(z['longitude'])) if 'latitude' in z and 'longitude' in z else None
        V = vorgeschichte_rechnen(stat, S_, spec, einheit, erst, eigen, ort_, _norm.verlauf_eids([e for e in [S_['pv']] + list(S_['ac'] or []) if e], spec)[0])
        if V is None:
            VOR_VERWORFEN = True; V = []; sys.stderr.write('%s HINWEIS VORGESCHICHTE_V1: verworfen, der Verlauf passt nicht zu den eigenen Stunden\n' % _uhr())
        if V:
            sys.stderr.write('%s HINWEIS VORGESCHICHTE_V1: %d Stunden Hausverbrauch aus dem Verlauf von Home Assistant gerechnet\n' % (_uhr(), len(V)))
        return V
    except Exception as x:   # noqa: BLE001 -- ohne Vorgeschichte gilt, was gemessen ist
        VOR_SPAETER = True
        sys.stderr.write('%s HINWEIS VORGESCHICHTE_V1: keine (%s)\n' % (_uhr(), x if type(x) is LookupError else type(x).__name__))
        return []

def lastprofil():
    global LAST_OHNE, LAST_MITTEL
    fenster, b_sig, b_hinweis = buchung_lesen()   # LERN_BUCHUNG_V1: eine neue Buchung rechnet das Profil im naechsten Lauf neu
    u_fenster, u_sig, u_hinweis = urlaub_lesen()   # URLAUB_LERN_V1: ein neues Urlaubsfenster ebenso
    a_tage, a_sig = ausnahme_tage()   # LERN_AUSNAHME_V1
    M_ = abzug_stand()
    b_sig = '%s/%s/%s%s' % (b_sig, u_sig, a_sig, '/' + ';'.join(sorted(M_)) if M_ else '')   # ABZUG_AB_V1: ein neues Geraet oder ein anderer Zaehler rechnet das Profil neu
    d = profil_datei(PROFIL_DATEI)
    ab = hoch_ab(d.get('hoch_ab'), laden_ungemessen(), dt.datetime.now().timestamp())   # LAST_HOCH_V1
    if '--profil-neu' not in sys.argv and os.path.exists(PROFIL_DATEI):
        alter = (dt.datetime.now() - dt.datetime.fromtimestamp(os.path.getmtime(PROFIL_DATEI))).total_seconds()
        if alter < (VOR_JUNG_S if d.get('vor_bald') else 26 * 3600) and (not d.get('vor_h') or d.get('rollen') == rollen_sig()):   # VORGESCHICHTE_V1: bis die eigenen Stunden sie pruefen, und nach einer berichtigten Rolle, bald neu
            if d.get('version') == PROFIL_VERSION and d.get('buchung_sig') == b_sig and not luecke_text(_bis(d, PROFIL_DATEI)):   # KALT_WEITER_V1: in einer Luecke jedes Mal nachsehen
                LAST_MITTEL = d.get('mittel'); LAST_OHNE = (d.get('ohne') or {}) if M_ else None
                return {tuple(json.loads(k)): v for k, v in d['profil'].items()}, d['meta'] + ' (cache)'
    start = (dt.datetime.now(UTC) - dt.timedelta(days=21)).isoformat(); t0_ = time.monotonic()
    try:
        res = ws_call({'type': 'recorder/statistics_during_period', 'start_time': start,
                       'period': 'hour', 'statistic_ids': [PROFIL_QUELLE]}, 15 if d else 30)   # KALT_WEITER_V1: liegt ein Profil da, bleibt nach dem Warten Zeit fuer den Plan (Grenze 40 s)
    except Exception as ex:   # KALT_WEITER_V1: die Datenbank von Home Assistant antwortet nicht (Umbau, Schaden, Recorder aus)
        w_ = profil_weiter(luecke_text(None, sofort=True), None, 'die Statistik antwortet nicht (%s)' % str(ex)[:80])
        if w_ is None:
            raise
        return w_
    rows = (res or {}).get(PROFIL_QUELLE, [])
    V_ = vorgeschichte(rows, t0_); n_vor = len(V_); rows = V_ + rows; n_eigen = 0
    werte = []; zeiten_ = []; n_gebucht = 0; roh_ = []; n_aus = 0; letzt = 0.0
    for i_, r in enumerate(rows):
        ts = r.get('start')
        t = ort(dt.datetime.fromtimestamp(ts / 1000, UTC) if isinstance(ts, (int, float))
                else dt.datetime.fromisoformat(str(ts).replace('Z', '+00:00')))   # M12_UTC_V1: Profil nach der Ortsstunde jeder Zeile
        m = r.get('mean')
        if m is None:
            continue
        letzt = max(letzt, t.timestamp())   # KALT_WEITER_V1
        if i_ >= n_vor:
            n_eigen += 1
        tag_ = t.date().isoformat(); geb_ = bool(fenster) and stunde_gebucht(t.timestamp(), fenster); url_ = bool(u_fenster) and stunde_gebucht(t.timestamp(), u_fenster)
        roh_.append((tag_, float(m), geb_ or url_, t.hour))   # LERN_AUSNAHME_V1: je Tag fuer die Anzeige
        if geb_:   # LERN_BUCHUNG_V1
            n_gebucht += 1
            continue
        aus_ = tag_ in a_tage; n_aus += 1 if aus_ and not url_ else 0
        m = max(float(m) if t.timestamp() >= ab else min(float(m), PROFIL_KAPPE_W), 80.0)   # LAST_HOCH_V1: den Rest kappt profil_rechnen
        werte.append(((t.weekday() >= 5, t.hour), m, 'hand' if aus_ else url_)); zeiten_.append((t.timestamp(), i_ < n_vor))   # URLAUB_LERN_V1, LERN_AUSNAHME_V1; ABZUG_AB_V1
    profil, n_urlaub, rueck = profil_rechnen(werte); LAST_MITTEL = mittel_tag(werte)
    LAST_OHNE = ohne_rechnen(M_, werte, zeiten_) if M_ else None   # ABZUG_AB_V1
    if len(roh_) < PROFIL_MIN_ZEILEN:   # KALTSTART_ZR_V1: kein Cache (n waechst je Lauf); gezaehlt werden Stunden mit einem Wert
        return kaltstart(profil, werte, rows, letzt)
    luecke_ = luecke_text(letzt)   # KALT_WEITER_V1
    if luecke_ and len(d.get('profil') or {}) > len(profil):   # am Rand des Fensters bleiben nur einzelne Wochentage uebrig: das volle Profil nicht durch ein duennes ersetzen
        w_ = profil_weiter(luecke_, letzt, '')
        if w_:
            return w_
    meta = '%s, 21d LTS, %d Zeilen, Median je (WE,Stunde), ohne %d h angemeldeter Last%s' % (
        PROFIL_QUELLE, len(rows), n_gebucht, (' (%s)' % b_hinweis) if b_hinweis else '')
    if n_aus:   # LERN_AUSNAHME_V1
        meta += ', ohne %d h von Hand ausgenommen' % n_aus
    if u_fenster or u_hinweis:
        meta += ', ohne %d h Urlaub%s%s' % (n_urlaub - n_aus, (' (%d Stunden mit Urlaub, zu wenig Alltag)' % len(rueck)) if rueck else '',
                                             (' (%s)' % u_hinweis) if u_hinweis else '')
    with open(PROFIL_DATEI + '.neu', 'w') as f:   # PROFIL_HEIL_V1
        json.dump({'meta': meta, 'version': PROFIL_VERSION, 'buchung_sig': b_sig, 'profil': {json.dumps(list(k)): v for k, v in profil.items()},
                   'tage': tage_summe(roh_), 'hoch_ab': ab, 'bis': letzt, 'mittel': LAST_MITTEL, 'ohne': LAST_OHNE, 'vor_h': n_vor, 'vor_bald': VOR_SPAETER or 0 < n_vor and n_eigen <= VOR_PROBE_H + 1, 'rollen': rollen_sig() if n_vor else None}, f)   # LAST_HOCH_V1: hoch_ab; KALT_WEITER_V1: bis
        f.flush(); os.fsync(f.fileno())
    os.replace(PROFIL_DATEI + '.neu', PROFIL_DATEI)
    if luecke_:
        profil_status(luecke_, letzt)
    return profil, meta

PROFIL, PROFIL_META = lastprofil()
PROFIL, PROFIL_META = angabe_fuellen(PROFIL, PROFIL_META)   # KALTSTART_ZR_V1: Schluessel ohne Messung -> die Angabe statt 450 W (nur mit Angabe)
def last_w(t):
    return PROFIL.get((t.weekday() >= 5, t.hour), 450.0)

# ============================================================================
# WP(h) - Sommer 0; Winter-Hook (Ziel-Laufstunden ins Mittagsfenster) folgt im Herbst
# ============================================================================
def wp_w(t):
    return 0.0   # TODO Herbst: wp_ziel_laufstunden x P_el in Sonnenfenster verteilen

# ============================================================================
# Batterie-Constraints (geteiltes Modell + batcontrol)
# ============================================================================
_FLOOR_OV = basis_anlage.floor_ohne_vorlage()   # FLOOR_KENNWERT_ZR_V1: (Wert, Quelle), wirft nie -- gilt nur, wenn die Vorlage erklaert fehlt (vorlage_zahl)
BATT = {
    'soc': num(_rolle('akku.soc'), 50.0),
    'floor': vorlage_zahl('akku.floor_effektiv', 15.0, _FLOOR_OV[0], 'Floor %g %% (%s)' % _FLOOR_OV, not OHNE_HAUSAKKU),   # OHNE_VORLAGE_ZR_V1; FLOOR_KENNWERT_ZR_V1: der Ersatz aus basis.anlage (vorher _HAUS_FLOOR_HW_PCT 5 %)
    'deckel': vorlage_zahl('akku.deckel_effektiv', 100.0, 100.0, 'Deckel 100 % (kein Deckel)', not OHNE_HAUSAKKU),   # OHNE_VORLAGE_ZR_V1
    'kap': basis_anlage.regler_angabe('regler.byd_kapazitaet_nutzbar') or num(_rolle('regler.byd_kapazitaet_nutzbar'), 19.68),   # REGLER_ANGABE_V1: die Angabe des Standorts vor dem Regler
    'eta': (basis_anlage.regler_angabe('regler.byd_wirkungsgrad') or num(_rolle('regler.byd_wirkungsgrad'), 86.4)) / 100.0,   # REGLER_ANGABE_V1
    'verfuegbar': True,   # KERN_FAKTOR_V1: binary_sensor.batterie_verfuegbar stand seit BATTERIE_MODELL_V3 fest auf an (batcontrol weg); Feld bleibt fuer Log und simuliere()
    'max_charge_w': basis_anlage.angabe('hausakku', 'lade_kw', MAX_CHARGE_W / 1000.0) * 1000.0,   # REGLER_ANGABE_V1: ohne Angabe MAX_CHARGE_W
}
if not OHNE_HAUSAKKU:   # AKKU_LADEGRENZE_V1: die Ladegrenze, die der Standort angibt
    BATT['lade_deckel'] = basis_anlage.angabe('hausakku', 'ladegrenze_pct', 100.0)
    BATT['deckel'] = min(BATT['deckel'], max(BATT['soc'], BATT['lade_deckel']))   # steht er darueber, gilt der echte Stand
if not OHNE_HAUSAKKU and not 0.0 <= num(_rolle('akku.soc'), -1.0) <= 100.0:   # AKKU_BLIND_ZR_V1 (Paket 46): ohne Ladestand keine freie Energie statt still 50 %
    BATT['soc'] = BATT['floor']; say('Ladestand des Hausakkus fehlt: gerechnet ohne freien Akkustrom')
if OHNE_HAUSAKKU:   # ZR_DING_V1: Groesse null -- Kapazitaet 0, die Simulation reicht PV und Last durch
    BATT.update(soc=0.0, floor=0.0, deckel=100.0, kap=0.0, eta=1.0)   # ZR_DING_V1
try:   # KERN_FAKTOR_V1: derselbe Faktor wie im Verteiler (kap_plan); fehlt das Modul, rechnet der Pool wie vorher mit eta
    from kern_faktor import lese_entlade_faktor as _lef
    BATT['faktor'], BATT['faktor_quelle'] = _lef(BATT['eta'])
except Exception as _kf_ex:
    BATT['faktor'], BATT['faktor_quelle'] = BATT['eta'], 'Rueckfall eta: kern_faktor nicht ladbar (%s)' % str(_kf_ex)[:60]
    fehler('  KERN_FAKTOR: %s' % BATT['faktor_quelle'])

# ============================================================================
# Tabelle bauen + simulieren
# ============================================================================
REIHE = []
for t in STUNDEN:
    REIHE.append({'t': t,
                  'pv_w': round(PV_WH.get(t, 0.0), 0),
                  'last_w': last_w(t),
                  'wp_w': wp_w(t),
                  'preis': preis_std(t)})
K = simuliere(REIHE, BATT)

# --- VIERTEL_V1 (21.09.2026, MASTER Div. 216): der Plan im Abrechnungsraster, SCHATTEN.
#     Dieselbe simuliere() mit dt_h 0,25 auf 192 Vierteln; PV und Last stundenkonstant,
#     Preise echte Viertel. Invariante: die Stundensumme trifft die Stundenreihe exakt,
#     viertel_status traegt sie. Liest noch niemand; Ausfall -> AUSFALL im Status, der
#     Stundenplan laeuft unveraendert weiter.
VQ_REIHE, VQ_STATUS, VQ_KOSTEN, VQ_BAND = [], 'AUS', None, None   # VIERTEL_V2: + VQ_BAND
try:
    _vq = []
    for _i in range(HORIZONT * 4):
        _t = ort(JETZT + dt.timedelta(minutes=15 * _i))   # M12_UTC_V1
        _th = _t.replace(minute=0, second=0, microsecond=0)
        _p = PREIS_Q.get(_t)
        _vq.append({'t': _t, 'pv_w': round(PV_WH.get(_th, 0.0), 0), 'last_w': last_w(_t),
                    'wp_w': wp_w(_t), 'preis': preis_vtl(_t, _th),
                    'echt': _p is not None})
    simuliere(_vq, BATT, 0.25)
    _abw = []
    for _h, _r in enumerate(REIHE):
        _q4 = _vq[4 * _h:4 * _h + 4]
        if (abs(sum(_x['grid_kwh'] for _x in _q4) - _r['grid_kwh']) > 0.003
                or abs(sum(_x['export_kwh'] for _x in _q4) - _r['export_kwh']) > 0.003
                or abs(_q4[-1]['pool_kwh'] - _r['pool_kwh']) > 0.011):
            _abw.append(_r['t'].strftime('%d.%H'))
    # --- VIERTEL_V2: die AUSGABE beginnt am laufenden Viertel (der Lauf steht auf der
    #     Viertelgrenze, der Ladestand ist der von jetzt), zweimal gerechnet: mit der
    #     PV-Prognose und mit der vorsichtigen PV (x pv_guete_p25, das Band, das byd_manager
    #     und floor_politik schon nutzen). Die Invariante oben bleibt auf der Stundenachse.
    _jq = ort(dt.datetime.now(UTC)).replace(second=0, microsecond=0)   # M12_UTC_V1
    _jq = _jq.replace(minute=_jq.minute - _jq.minute % 15)
    _vo = []
    for _i in range(HORIZONT * 4):
        _t = ort(_jq + dt.timedelta(minutes=15 * _i))   # M12_UTC_V1
        _th = _t.replace(minute=0, second=0, microsecond=0)
        _p = PREIS_Q.get(_t)
        _vo.append({'t': _t, 'pv_w': round(PV_WH.get(_th, 0.0), 0), 'last_w': last_w(_t),
                    'wp_w': wp_w(_t), 'preis': preis_vtl(_t, _th),
                    'echt': _p is not None})
    simuliere(_vo, BATT, 0.25)
    VQ_BAND = num(_rolle('regler.pv_guete_p25'), PV_GUETE_VORGABE)
    _vp = None
    if VQ_BAND is not None and 0.5 <= VQ_BAND <= 1.2:
        _vp = [dict(_x, pv_w=_x['pv_w'] * VQ_BAND) for _x in _vo]
        simuliere(_vp, BATT, 0.25)
    VQ_KOSTEN = round(sum(_x['grid_kwh'] * _x['preis'] for _x in _vo), 2)
    VQ_STATUS = ('OK %d/%d Viertel mit Preis (%s) . p25 %s' % (
        sum(1 for _x in _vo if _x['echt']), len(_vo), PREIS_AUFL,
        ('%.2f' % VQ_BAND) if _vp else 'FEHLT')
        if not _abw else 'ABWEICHUNG Stunde %s' % ','.join(_abw[:6]))
    VQ_REIHE = [{'t': _x['t'].isoformat(), 'pv_w': _x['pv_w'], 'last_w': _x['last_w'],
                 'preis': _x['preis'], 'pool_kwh': _x['pool_kwh'], 'grid_kwh': _x['grid_kwh'],
                 'export_kwh': _x['export_kwh'],
                 'pool_p25': _vp[_n]['pool_kwh'] if _vp else None,
                 'grid_p25': _vp[_n]['grid_kwh'] if _vp else None} for _n, _x in enumerate(_vo)]
    say('Viertel (Schatten, %s): %s . Netzkosten 48h %.2f EUR (Stundenrechnung %.2f)'
        % (PREIS_AUFL, VQ_STATUS, VQ_KOSTEN, K['kosten_eur']))
    if _abw:
        fehler('VIERTEL_V1: %s' % VQ_STATUS)
except Exception as _vex:
    VQ_REIHE, VQ_STATUS, VQ_KOSTEN = [], 'AUSFALL: %s' % _vex, None
    fehler('VIERTEL_V1 ausgefallen (Stundenplan laeuft unveraendert weiter): %s' % _vex)
# --- /VIERTEL_V1 ---

# --- BLOCK3_PREIS_V1 (30.07.2026): Preisschilder, OHNE Rueckwirkung auf die Bilanz.
# Laeuft NACH simuliere(). Faellt es aus, laeuft der Plan unveraendert weiter -
# aber der Ausfall steht als preis_status im Sensor, er ist nicht still.
try:
    from preisschild import preisfelder
    PF = preisfelder(REIHE, BATT,
                     preis_bis=(max(PREIS).isoformat() if PREIS else None),
                     preis_quelle=PREIS_QUELLE,
                     guete=VQ_BAND)   # GUETE_QUELLE_V1
    for _i, _r in enumerate(REIHE):
        _r['preis_wp'] = PF['preis_wp'][_i]
except Exception as _pex:
    PF = {'preis_wp': [], 'preis_tier1': None, 'guete': None, 'preis_bis': None,
          'preis_quelle': PREIS_QUELLE, 'preis_status': 'AUSFALL: %s' % _pex}
    say('Preisschild fehlgeschlagen (Plan laeuft unveraendert weiter): %s' % _pex)

# Jetzt-Dimension (Dimension A): geglaetteter Ueberschuss + "frei bis"
JETZT_FREI_W = vorlage_zahl('bad.ueberschuss_frei_mittel_w', 0.0, 0.0, 'kein Jetzt-Ueberschuss (0 W)')   # OHNE_VORLAGE_ZR_V1
if OHNE_VORLAGE:   # OHNE_VORLAGE_ZR_V1: jeder Ersatz steht im Status
    say('ohne Vorlage: %s' % '; '.join(OHNE_VORLAGE))
SCHWELLE_W = 500.0
FREI_BIS = None
if JETZT_FREI_W > SCHWELLE_W:
    for r in REIHE:
        if r['pv_w'] - r['last_w'] - r['wp_w'] < SCHWELLE_W:
            FREI_BIS = r['t']; break

# BUDGET v2: Re-Simulation ab jetzt (s. Helfer oben). Alte Kennzahl bleibt als
# engpass_min_kwh sichtbar (tiefster Punkt der 48h-Kurve, nur noch Anzeige).
K['engpass_min_kwh'] = K['budget_kwh']
# --- KENNLINIE_V1 (08.09.2026, Div. 158): Engpass E(s) und Netzbezug N(s) je Deckel-Kandidat,
#     kontrafaktisch auf KOPIEN der Reihe (simuliere() schreibt pool/grid/export in die Zeilen).
#     SCHATTEN: deckel_politik.py liest die Felder noch nicht. Ausfall -> kennlinie_status.
KENNLINIE_STUFEN = (70, 80, 90, 100)
try:
    _klE, _klN = {}, {}
    for _s in KENNLINIE_STUFEN:
        _kb = dict(BATT); _kb['deckel'] = float(_s)
        _kr = [dict(_r) for _r in REIHE]
        _klE[_s] = simuliere(_kr, _kb)['budget_kwh']
        _klN[_s] = round(sum((_r.get('grid_kwh') or 0.0) for _r in _kr[:48]), 3)
    _kn0 = round(sum((_r.get('grid_kwh') or 0.0) for _r in REIHE[:48]), 3)
    _kst = 'OK'
    if any(_klE[_a] > _klE[_b] for _a, _b in zip(KENNLINIE_STUFEN, KENNLINIE_STUFEN[1:])):
        _kst = 'WARNUNG: E(s) nicht monoton'
    elif any(_klN[_a] + 0.05 < _klN[_b] for _a, _b in zip(KENNLINIE_STUFEN, KENNLINIE_STUFEN[1:])):
        _kst = 'WARNUNG: N(s) nicht monoton'
    elif BATT['deckel'] in _klE and (_klE[BATT['deckel']] != K['engpass_min_kwh'] or _klN[BATT['deckel']] != _kn0):
        _kst = 'WARNUNG: Kennlinie bei Deckel %g (%s/%s) ungleich Plan (%s/%s)' % (
            BATT['deckel'], _klE[BATT['deckel']], _klN[BATT['deckel']], K['engpass_min_kwh'], _kn0)
    for _s in KENNLINIE_STUFEN:
        K['engpass_%d' % _s] = _klE[_s]; K['netz_%d' % _s] = _klN[_s]
    K['kennlinie_status'] = _kst
    _kcsv = os.path.join(DIR, 'kennlinie.csv')
    _kneu = not os.path.exists(_kcsv)
    with open(_kcsv, 'a', newline='') as _kf:
        _kw = csv.writer(_kf)
        if _kneu:
            _kw.writerow(['ts', 'deckel', 'soc', 'floor', 'engpass_min_kwh', 'netz_kwh']
                         + ['engpass_%d' % _s for _s in KENNLINIE_STUFEN]
                         + ['netz_%d' % _s for _s in KENNLINIE_STUFEN] + ['status'])
        _kw.writerow([_uhr(), BATT['deckel'], BATT['soc'], BATT['floor'], K['engpass_min_kwh'], _kn0]
                     + [_klE[_s] for _s in KENNLINIE_STUFEN] + [_klN[_s] for _s in KENNLINIE_STUFEN] + [_kst])
except Exception as _kex:
    K['kennlinie_status'] = 'AUSFALL: %s' % _kex
    fehler('KENNLINIE_V1 ausgefallen (Plan laeuft unveraendert weiter): %s' % _kex)
K['budget_kwh'] = budget_ab_jetzt(REIHE, BATT, K['grid_kwh'])

# ============================================================================
# Ausgabe + Logging (Plan-vs-Ist ab Tag 1)
# ============================================================================
fmt = lambda t: t.strftime('%a %H:%M') if t else '-'
say('== zeitreihe %s ==' % JETZT.strftime('%d.%m. %H:%M'))
say('PV-Quelle: %s | Preis: %s | Profil: %s' % (PV_QUELLE, PREIS_QUELLE, PROFIL_META))
say('Batterie: SoC %.0f%% Floor %.0f Deckel %.0f verfuegbar=%s'
    % (BATT['soc'], BATT['floor'], BATT['deckel'], BATT['verfuegbar']))
say('Pool-Faktor: %.3f (%s)' % (BATT['faktor'], BATT['faktor_quelle']))   # KERN_FAKTOR_V1
say('JETZT frei: %.0f W%s' % (JETZT_FREI_W, (' (bis ~%s)' % fmt(FREI_BIS)) if FREI_BIS else ''))
say('Verschiebe-Budget: %.1f kWh (Engpass %s) | Netz 48h: %.1f kWh ~ %.2f EUR | voll um %s'
    % (K['budget_kwh'], fmt(K['engpass']), K['grid_kwh'], K['kosten_eur'], fmt(K['voll_um'])))
say(); say('  %-9s %6s %6s %6s %6s %7s %7s' % ('Stunde', 'PV W', 'Last W', 'Preis', 'Pool', 'Netz', 'Export'))
for r in REIHE[:14]:
    say('  %-9s %6.0f %6.0f %6.3f %6.2f %7.2f %7.2f'
        % (r['t'].strftime('%a %H:%M'), r['pv_w'], r['last_w'], r['preis'],
           r['pool_kwh'], r['grid_kwh'], r['export_kwh']))

plan = {'ts': JETZT.isoformat(), 'pv_quelle': PV_QUELLE, 'preis_quelle': PREIS_QUELLE,
        'profil': PROFIL_META, 'batt': BATT, 'kennzahlen':
        {k: (v.isoformat() if isinstance(v, dt.datetime) else v) for k, v in K.items()},
        'jetzt_frei_w': JETZT_FREI_W,
        **({'ohne_vorlage': '; '.join(OHNE_VORLAGE)} if OHNE_VORLAGE else {}),   # OHNE_VORLAGE_ZR_V1: nur mit Ersatz (Referenzstandort zeichengleich)
        **({'pv_ersatz': PV_ERSATZ_Z} if PV_ERSATZ_Z else {}),   # PV_LETZTE_V1: nur, wenn etwas ersetzt ist
        'frei_bis': FREI_BIS.isoformat() if FREI_BIS else None,
        'preis_bis': PF['preis_bis'], 'preis_tier1': PF['preis_tier1'],
        'guete': PF['guete'], 'preis_status': PF['preis_status'],
        'preis_aufloesung': PREIS_AUFL, 'viertel_status': VQ_STATUS,   # VIERTEL_V1
        **({'preis_schaetzung': PREIS_SCHAETZ_Q} if PREIS_SCHAETZUNG else {}),   # PREIS_PROGNOSE_ZR_V1: woher die Preise hinter preis_bis kommen
        'kosten_viertel_eur': VQ_KOSTEN, 'viertel': VQ_REIHE, 'viertel_band': VQ_BAND,   # VIERTEL_V2
        'reihe': [{'t': r['t'].isoformat(), 'pv_w': r['pv_w'], 'last_w': r['last_w'],
                   'preis': r['preis'], 'pool_kwh': r['pool_kwh'], 'grid_kwh': r['grid_kwh'],
                   'export_kwh': r['export_kwh'],
                   'preis_wp': r.get('preis_wp')} for r in REIHE]}
with open(os.path.join(DIR, 'plan_%s.json' % JETZT.strftime('%Y%m%d_%H%M')), 'w') as f:
    json.dump(plan, f)
alte = sorted(glob.glob(os.path.join(DIR, 'plan_*.json')))
for f_ in alte[:-400]:
    os.remove(f_)

def _prog_heute_log():   # OHNE_VORLAGE_ZR_V1: die Summe heute fuers Log -- zugeordnet wie bisher (Text), sonst die Summe je Dach
    try:
        basis_anlage.ent('pv.prognose_heute_kwh')
        return st(_rolle('pv.prognose_heute_kwh'), '')
    except basis_anlage.RolleFehlt:
        v_ = prognose_summe('pv.prognose_heute_kwh', 'pv.prognose_heute_daecher_kwh', None, merken=False)
        return '' if v_ is None else round(v_, 3)
    except Exception:
        return st(_rolle('pv.prognose_heute_kwh'), '')
logdatei = os.path.join(DIR, 'log.csv')
neu = not os.path.exists(logdatei)
with open(logdatei, 'a', newline='') as f:
    w = csv.writer(f)
    if neu:
        w.writerow(['ts', 'pv_quelle', 'soc', 'floor', 'deckel', 'verfuegbar', 'budget_kwh',
                    'jetzt_frei_w', 'grid_48h_kwh', 'kosten_eur', 'pv_ist_tag_kwh', 'pv_prog_heute_kwh'])
    w.writerow([JETZT.isoformat(), PV_QUELLE, BATT['soc'], BATT['floor'], BATT['deckel'],
                BATT['verfuegbar'], K['budget_kwh'], round(JETZT_FREI_W, 0), K['grid_kwh'],
                K['kosten_eur'], st(_rolle('pv.heute_kwh'), ''), _prog_heute_log()])

# ============================================================================
# MQTT (optional; Discovery wie batcontrol; expire_after macht Sensor-Tod sichtbar)
# ============================================================================
if (E.get('MQTT_USER') or _SCHATTEN) and '--no-mqtt' not in sys.argv:   # SCHATTEN_REST_V1: im Schatten ohne MQTT-Zugang
    try:
        if _SCHATTEN and (not _MELDET or _UEBER_TOR):   # SCHATTEN_REST_V1: kein paho, keine Verbindung -- der Client legt beim disconnect beim Tor ab; MELDEN_APP_V1: nur ohne ES_MELDET; MELDEWEG_V1: oder ohne MQTT-Broker durch das Schreibtor
            import schatten_rest as mqtt   # SCHATTEN_REST_V1
            cl = mqtt.Client()   # SCHATTEN_REST_V1
        else:   # SCHATTEN_REST_V1: der Rechner wie bisher
            if _MELDET and melden_fehlt():   # MELDEN_APP_V1: die App meldet ohne Zugang in der Umgebung -- nie die Vorgabe-Adresse (except: rc 1)
                raise RuntimeError(melden_fehlt())   # MELDEN_APP_V1
            import paho.mqtt.client as mqtt
            try:
                cl = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
            except Exception:
                cl = mqtt.Client()
            cl.username_pw_set(E['MQTT_USER'], E.get('MQTT_PASS', ''))
            from basis.publish import mqtt_host   # MQTT_HOST_AUS_HASS_V1 (A7): ohne MQTT_HOST der Host von HASS_URL, nie eine feste Adresse
            cl.connect(mqtt_host(E), int(E.get('MQTT_PORT', '1883')), 10)   # MQTT_HOST_AUS_HASS_V1
        cl.loop_start()
        basis = {'state_topic': 'zeitreihe/state', 'json_attributes_topic': 'zeitreihe/attr',
                 'expire_after': 2400, 'device': {'identifiers': ['zeitreihe'],
                 'name': 'Zeitreihe (Stunden-Kern)', 'manufacturer': 'LXC107'}}
        # --- K04_ZR_V1 (06.10.2026, Review K-04): die drei Sensoren Verschiebe-Budget, Jetzt frei und Netz 48h hatten keinen Leser
        #     (Leser-Pruefung 06.10.; der einzige Verweis, drei Eintraege der Registry groessen_v1, geht mit). Leere retained
        #     Nachrichten nehmen sie aus HA und vom Broker; jeder Lauf wiederholt das, ohne Wirkung, wenn sie schon weg sind.
        for uid in ('verschiebe_budget', 'jetzt_frei', 'netz_48h'):
            cl.publish('homeassistant/sensor/zeitreihe/%s/config' % uid, '', retain=True)
        cl.publish('zeitreihe/state', '', retain=True)
        cl.publish('zeitreihe/attr', '', retain=True)
        # --- /K04_ZR_V1 ---
        # PLAN48 v1: 4. Sensor - der 48h-Plan als Serien-Attribute (Dashboard-Popup 'plan').
        # Eigene Topics (plan_state/plan), damit die Listen NICHT an den 3 Bestands-Sensoren
        # haengen. Quelle: die von diesem Lauf geschriebene juengste plan_*.json.
        try:
            _zd = os.path.join(os.path.expanduser('~'), 'zeitreihe')
            _pn = sorted(f for f in os.listdir(_zd)
                         if f.startswith('plan_') and f.endswith('.json'))[-1]
            with open(os.path.join(_zd, _pn)) as _pf:
                _pl = json.load(_pf)
            _re = (_pl.get('reihe') or [])[:48]
            _kz = _pl.get('kennzahlen') or {}
            _ns = sum(1 for _r in _re if (_r.get('grid_kwh') or 0) > 0.001)
            # PLAN48 v1.1 (Reifung 21.07.): Ist-Pool + "wieder voll" (Sim-Start-Artefakt weg)
            _bt = _pl.get('batt') or {}
            _pool_jetzt = max(0.0, min((_bt.get('soc', 0) - _bt.get('floor', 0)),
                                       (_bt.get('deckel', 100) - _bt.get('floor', 0)))
                              ) / 100.0 * _bt.get('kap', 19.68) * _bt.get('faktor', _bt.get('eta', 0.864))   # KERN_FAKTOR_V1
            _pmax = _kz.get('pool_max') or 0
            _wv = None
            _unter = _pool_jetzt < _pmax - 0.5
            for _r in _re:
                _pk = _r.get('pool_kwh')
                if _pk is None:
                    continue
                if _unter and _pk >= _pmax - 0.05:
                    _wv = _r.get('t')
                    break
                if _pk < _pmax - 0.5:
                    _unter = True
            _cfgp = dict(basis, name='Zeitreihe Plan 48h', unique_id='zeitreihe_plan_48h',
                         state_topic='zeitreihe/plan_state', json_attributes_topic='zeitreihe/plan',
                         unit_of_measurement='h', value_template='{{ value_json.netz_stunden }}')
            cl.publish('homeassistant/sensor/zeitreihe/plan_48h/config', json.dumps(_cfgp), retain=True)
            # PREISRANG_V2 (Div. 169): Lage des Sommerfensters aus PV-Kurve, Preis als Tiebreaker.
            # Schreibt KEINE Steuergroesse - nur zwei Felder in den Plan. Leere Liste = altes Fenster.
            _rang = []
            _rang_tag = None
            _rang_status = 'OK'
            try:
                _pst = _pl.get('preis_status')
                _pb = _pl.get('preis_bis')
                if _pst != 'ok':
                    _rang_status = 'AUS: preis_status=%s' % (_pst,)
                elif not _pb or not _re:
                    _rang_status = 'AUS: preis_bis oder reihe leer'
                else:
                    _heute = (_re[0].get('t') or '')[:10]
                    _rang_tag = _heute
                    _kand = []
                    for _r in _re:
                        _tt = _r.get('t') or ''
                        if _tt[:10] != _heute or _tt > _pb:
                            continue
                        if _r.get('pv_w') is None or _r.get('preis') is None:
                            continue
                        if float(_r['pv_w']) <= 0:
                            continue
                        _kand.append((-float(_r['pv_w']), float(_r['preis']), int(_tt[11:13])))
                    if not _kand:
                        _rang_status = 'AUS: keine Kandidatenstunde heute'
                    else:
                        _kand.sort()
                        _rang = [_x[2] for _x in _kand]
            except Exception as _rex:
                _rang = []
                _rang_tag = None
                _rang_status = 'FEHLER: %s' % (_rex,)
            # SAUNA_WOCHE_V1 (30.09.2026, Betreiber: Sauna-Wochenblick): die PV-Prognose je Tag und Stunde ueber den 48-h-Plan
            # hinaus (so weit energy/solar_forecast reicht, hoechstens 8 Tage ab heute) und das Lastprofil je (Wochenende, Stunde).
            # Liest der Verteiler (Sauna je Tag nach dem Plan-Ende); steuert nichts.
            _tage, _tage_status, _profil_kw = tage_aus_pv(PV_WH, JETZT, PV_QUELLE, PROFIL)
            cl.publish('zeitreihe/plan_state', json.dumps({'netz_stunden': _ns}), retain=True)
            cl.publish('zeitreihe/plan', json.dumps({
                'wp_rang': _rang,
                'wp_rang_tag': _rang_tag,
                'wp_rang_status': _rang_status,
                'zeiten': [_r.get('t') for _r in _re],
                'pv_w': [_r.get('pv_w') for _r in _re],
                'last_w': [_r.get('last_w') for _r in _re],
                'preis': [_r.get('preis') for _r in _re],
                'pool_kwh': [_r.get('pool_kwh') for _r in _re],
                'grid_kwh': [_r.get('grid_kwh') for _r in _re],
                'export_kwh': [_r.get('export_kwh') for _r in _re],
                'preis_wp': [_r.get('preis_wp') for _r in _re],
                'preis_bis': _pl.get('preis_bis'),
                'preis_tier1': _pl.get('preis_tier1'),
                'guete': _pl.get('guete'),
                'preis_status': _pl.get('preis_status'),
                'preis_quelle': _pl.get('preis_quelle'),
                'preis_aufloesung': _pl.get('preis_aufloesung'),   # VIERTEL_V1
                **({'preis_schaetzung': _pl['preis_schaetzung']} if _pl.get('preis_schaetzung') else {}),   # PREIS_PROGNOSE_ZR_V1
                'viertel_status': _pl.get('viertel_status'),
                'kosten_viertel_eur': _pl.get('kosten_viertel_eur'),
                'voll_um': _kz.get('voll_um'), 'engpass': _kz.get('engpass'),
                'wieder_voll': _wv, 'pool_jetzt': round(_pool_jetzt, 2),
                'engpass_min_kwh': _kz.get('engpass_min_kwh'),
                'engpass_70': _kz.get('engpass_70'), 'engpass_80': _kz.get('engpass_80'),   # KENNLINIE_V1
                'engpass_90': _kz.get('engpass_90'), 'engpass_100': _kz.get('engpass_100'),
                'netz_70': _kz.get('netz_70'), 'netz_80': _kz.get('netz_80'),
                'netz_90': _kz.get('netz_90'), 'netz_100': _kz.get('netz_100'),
                'kennlinie_status': _kz.get('kennlinie_status'),
                'budget_kwh': _kz.get('budget_kwh'), 'pool_max': _kz.get('pool_max'),
                'frei_bis': _pl.get('frei_bis'),
                'tage': _tage, 'tage_status': _tage_status, 'profil_kw': _profil_kw, **({} if LAST_OHNE is None else {'last_ohne': LAST_OHNE}),   # SAUNA_WOCHE_V1; ABZUG_AB_V1
                'last_quelle': LAST_QUELLE,   # KALTSTART_ZR_V1: Status der Lastreihe, woraus sie stammt (guete bleibt die PV-Guete)
                **({'ohne_vorlage': _pl['ohne_vorlage']} if _pl.get('ohne_vorlage') else {}),   # OHNE_VORLAGE_ZR_V1: nur mit Ersatz
                **({'pv_ersatz': _pl['pv_ersatz']} if _pl.get('pv_ersatz') else {}),   # PV_LETZTE_V1
                'quelle_datei': _pn, 'lauf': JETZT.isoformat(), 'publiziert_um': _uhr()}), retain=True)
        except Exception as _ex:
            fehler('PLAN48-Publish fehlgeschlagen (3 Bestands-Sensoren liefen trotzdem): %s' % _ex)
        import time as _t; _t.sleep(1)
        cl.loop_stop(); cl.disconnect()
        say(); say('MQTT: Plan 48h publiziert, die drei alten Sensoren entfernt (K04_ZR_V1).')
    except Exception as ex:
        fehler('MQTT fehlgeschlagen (Datei-Log lief trotzdem): %s' % ex)
        if _SCHATTEN:   # SCHATTEN_REST_V1 (Nacharbeit B1): im Schatten ist die Ablage die einzige Ausgabe -- gescheitert (Tor weg, HTTP 500, SchattenFehler) = rc 1
            sys.exit(1)   # SCHATTEN_REST_V1
else:
    say(); say('MQTT: keine Creds/--no-mqtt -> nur Datei-Log (~/zeitreihe/).')
