#!/usr/bin/env python3
# takt.py -- TAKT_V2 Teil 1 (11.10.2026): die Entscheidungskette in EINEM Ablauf.
# Betreiber 10.10.: "Zeitreihe -> Waermeplan -> Verteiler -> BYD -> EcoFlow" nacheinander statt ueber Minuten-Abstaende.
# Gemessen 11.10. 14:52-15:51 (~/takt/messung_1011.csv): zeitreihe 1,8-2,3 s . waermefelder 0,5-1,3 . verteiler 10,3-11,5
#   . byd_manager 1,5 . ecoflow 1,3 -> Kette ~17 s. Vorher liefen byd/EcoFlow im Viertel erst 9 min NACH dem Verteiler (:15/:16).
# Warum :06 und nicht :00: der Verteiler nimmt die gemessene Last (LAST_LIVE_V1) nur aus dem LAUFENDEN Viertel und erst ab
#   3 min (Fenster nie ueber die Grenze -- Phantom am Buchungsende, Review 10.10.); die Regel "5 von 6 min" ist auf 6 min gemessen
#   (SONDE_LASTLIVE_V1). Ein Lauf um :00 haette nie einen Startwert. Die Grenze bedienen weiter byd :00 und EcoFlow :01 aus dem
#   Plan von :51 (GRENZ_FREIGABE_V1, "gilt ab") -- unveraendert.
# Ablauf: jeder Schritt mit eigener Zeitgrenze und seinem bisherigen Log (gleiche Umleitung wie die alte Cron-Zeile).
#   Scheitert ein Vorlaeufer, laufen byd und EcoFlow trotzdem (eigene Frischepruefung, Plan <= 30 min) -- nie schlechter als vorher.
#   byd: wartet, solange ein byd_manager --scharf laeuft (Auto-Wecker), hoechstens BYD_WARTE_S.
#   EcoFlow: unter ~/takt/ecoflow.lock -- dieselbe Sperre nimmt der Minuten-Lauf (--live, flock in der Crontab): nie zwei
#   Schreiber auf dem Modus gleichzeitig.
# Fehlerkanal: ~/takt/kette.csv je Schritt (rc, Dauer), ~/takt/kette_status.txt je Lauf; Abweichung -> EINE Zeile auf stdout
#   (Cron: ~/takt/cron.log, am guten Tag 0 B). Die Schritte behalten ihre eigenen Kanaele (sensor.verteiler status usw.).
# Aufruf:  takt.py --cron          (Cron 6-59/15)
#          takt.py --trocken       zeigt die Schritte, ruft nichts
#          takt.py --selftest      gestellte Schritte in einem Temp-Ordner, ohne HA
#          takt.py --abweichung   Teil 2 (Cron 7-14,22-29,37-44,52-59): Last ueber dem Plan -> Kette sofort, s. ABWEICHUNG unten
#          takt.py --gegenprobe VERTEILER.py   Kopplung an den Verteiler (Konstanten, Startwert an Zufallsreihen)
# ROLLEN_TK_V1 (10.11.2026, e1011b, OPTIMIEREN 4 Schritt 3 = Zielbild E1): die drei Entities des Abweichungs-Pfads (Last, SG4, Verdichter)
#   ueber Rollen aus ~/anlage, aufgeloest erst an der Stelle, die sie liest (_rolle) -- die Kette (--cron) laedt ~/basis weiterhin nie.
#   Vorher die Konstanten LIVE_E und EREIGNIS_E (sie lebten zur Importzeit); Verhalten gleich (Gate mit eingesetzten Konstanten).
#          takt.py --crontab-abw ALT NEU   haengt die Abweichungs-Zeile hinter die takt-Zeile
#          takt.py --crontab-neu ALT NEU   schreibt aus ALT (crontab -l) die neue Crontab nach NEU, bricht ab, wenn eine
#                                  der vier erwarteten Zeilen nicht genau einmal da ist
# Rueckweg: crontab ~/takt/crontab_vor_b1011v.txt   (takt.py aendert keine andere Datei)
# TAKT_V2 Teil 2 (11.10.2026, b1011w): ABWEICHUNG. Rueckweg: crontab ~/takt/crontab_vor_b1011w.txt
# KETTE_NACHHOLEN_V1 (03.12.2026, Buendel e3412b, Div. 261 / Abnahme e1312a): eine gescheiterte Kette wird nachgeholt, sobald HA wieder
#   laeuft und die Eingaenge der Kette da sind. Gemessen 01.12.: HA-Neustart 13:20:10, die Kette 13:21:02 lief in den Start (zeitreihe, waermefelder, verteiler rc=1), der
#   Verteiler schrieb sensor.verteiler 'kein Plan' -- rest_wiederkehr sah ihn als da; erst die Kette 13:36 brachte einen Plan (15 min ohne).
#   Ort: der Pfad --abweichung (Minute 7-14 im Viertel). Regel s. NACHHOLEN unten. Rueckweg: ein --zurueck e3412b;
#   nur die Regel: sed -i 's/^NACHHOLEN = True/NACHHOLEN = False/' ~/takt/takt.py
# STELLER_ORT_TAKT_V1 (TAKT_V2.7, 08.12.2026, Buendel e5112b, RESTPLAN P4-B, vor der Uebergabe der Gen24-Gruppe): die zwei Ausfuehrer der Kette laufen
#   nur noch, wenn der Rechner der Steller ist -- byd_manager nur mit ~/byd_manager/SCHARF_OK, ecoflow nur mit ~/ecoflow_ost_manager/SCHARF_OK (die
#   Freigabe-Datei, die bei der Uebergabe an die App ins Archiv geht: e4512c d2, e5112c hausakku). Ohne sie: Zeile AUSGELASSEN in kette.csv, kein
#   Fehler, der Status zaehlt nur die Schritte, die laufen sollen. Vorher lief der Manager ohne Marker weiter (stellt nichts, schrieb aber sein Log,
#   seinen Mitschnitt und ueber MQTT Zustand und Attribute seines Sensors -- ein zweiter Schreiber neben dem Manager der App). Liegt die Freigabe
#   wieder (ein --zurueck), laeuft der Schritt wieder. Rueckweg: ein --zurueck e5112b; nur die Regel: sed -i 's/^STELLER_ORT_TAKT = True/STELLER_ORT_TAKT = False/' ~/takt/takt.py
# APP_AUFTRAG_V1 (TAKT_V2.8, 09.12.2026, Buendel e5512a, SCHNITT_48 Abschnitt 3, Paket 2 U2; Rueckweg ein --zurueck e5512a): takt.py laeuft auch in der App
#   (Nutzer der Kette, HOME = Kettenheim), erkennbar NUR an ES_IN_APP=1 in der Umgebung. Dort gilt:
#   - --cron verweigert (rc 2, eine Zeile 'in der App startet start.py die Kette'); es wird nichts angelegt.
#   - --abweichung entscheidet wie V2.7 (Nachholen, Last, Ereignis; dieselben Dateien unter ~/takt), aber kette() startet NIE einen Prozess: es
#     schreibt atomar ~/takt/kette_auftrag.json (KETTE_AUFTRAG) {"fassung": "KETTE_AUFTRAG_V1", "um": <iso, Sekunden, mit Versatz>, "art":
#     "abweichung"|"nachholen", "grund": <Text, hoechstens 300 Zeichen>} und gilt als gelaufen: abweichung.csv traegt als Ergebnis 'Auftrag an die
#     App', abw_status die Zeile wie V2.7. kette.csv und kette_status.txt schreibt takt.py in der App NIE -- die App faehrt die Kette danach selbst
#     und schreibt kette_status.txt im Format unten, damit nachholen() sie liest wie auf dem Rechner. kette() ohne Auftrag (in der App): kein
#     Prozess, (False, [], FEHLER-Text).
#   - Dauerfehler-Bremse des Nachholens: takt.py sieht das Ergebnis der App-Kette erst im naechsten Lauf. Es setzt die Bremse dann, wenn in einem
#     Viertel zwei Auftraege 'nachholen' lagen und der juengste Kettenstatus aus DIESEM Viertel, nach dem zweiten Auftrag begonnen, FEHLER sagt --
#     wie V2.7 nach einem gescheiterten zweiten Nachlauf. Eine OK-Zeile loest sie wie bisher.
#   Ohne ES_IN_APP (Rechner) Byte fuer Byte wie V2.7 (Gate ein/claude/takt_app_gleich.py).
# FORMAT ~/takt/kette_status.txt (STATUS; geschrieben von kette() bzw. in der App von der App, gelesen von kette_stand() -> nachholen()): genau eine Zeile
#   mit '\n', atomar (erst <pfad>.neu, dann os.replace):
#     '<start> <OK|FEHLER> <n_ok>/<n> <dauer> s[ . <fehler>]...'          Beispiel: '2026-12-01T13:21:02+01:00 FEHLER 2/5 3.6 s . zeitreihe rc=1 . verteiler rc=1'
#   <start>   Beginn des Kettenlaufs, datetime.isoformat(timespec='seconds') MIT Versatz (Ortszeit)
#   OK|FEHLER OK genau dann, wenn kein Schritt einen Fehler hat (ein ausgelassener Schritt ist keiner)
#   <n_ok>    Zahl der Schritte mit rc 0;  <n>  Zahl der Schritte, die laufen sollten (ohne AUSGELASSEN)
#   <dauer>   Sekunden '%.1f' vom Start bis zum Ende der Kette, danach ein Leerzeichen und 's'
#   <fehler>  je Fehler in Schritt-Reihenfolge ' . ' + '<name> rc=<rc>' (rc != 0: Zahl, TIMEOUT oder FEHLER) bzw. '<name> belegt' (byd_manager, ecoflow);
#             <name> aus zeitreihe, waermefelder, verteiler, byd_manager, ecoflow
#   kette_stand(): nur die erste Zeile; Teile an ' . ', der Kopf an Leerraum; Kopf[1] nicht OK/FEHLER -> unlesbar (kein Nachholen); Ende = start + dauer.
#   nach_fehler(): nur 'zeitreihe rc=...' und 'verteiler rc=...' loesen ein Nachholen aus. Regulaerer Ausdruck: KETTE_STATUS_RE.
# ROLLEN_NACH_V1 (TAKT_V2.9, 10.12.2026, A7/U4, Code der Kette oeffentlich): die vier Eingaenge des Nachholens (NACH_EINGAENGE) sind Rollen des
#   Katalogs statt fester Entities des Referenzstandorts; aufgeloest erst in ha_bereit() ueber _rolle() (wie ROLLEN_TK_V1). Am Referenzstandort
#   loesen sie auf dieselben vier Entities auf wie V2.8 (Gate takt_nachholen_gate.py G6 loest sie ueber die anlage.json des Baums auf).
#   Die Testdaten des Selbsttests tragen neutrale Namen (sensor.test_*). Sonst wie V2.8.
import os, sys, csv, json, time, fcntl, subprocess, datetime as dt
import urllib.request, urllib.parse

VERSION = 'TAKT_V2.9'   # .9 = ROLLEN_NACH_V1 (A7): die Eingaenge des Nachholens als Rollen . .8 = APP_AUFTRAG_V1 (e5512a): mit ES_IN_APP=1 --cron verweigert, kette() legt nur den Auftrag an die App ab (~/takt/kette_auftrag.json) . .7 = STELLER_ORT_TAKT_V1 (e5112b): byd_manager und ecoflow nur, wenn der Rechner der Steller ist (Freigabe-Datei liegt) . .6 = KETTE_NACHHOLEN_V1 (e3412b): gescheiterte Kette (zeitreihe/verteiler rc != 0) hoechstens zweimal je Viertel nachholen, sobald HA RUNNING meldet und die Eingaenge der Kette da sind; Gegenprobe: LAST_LIVE ist seit V114 ein Tupel (Auto-Felder), geprueft wird nur noch "kein Schalter auf False" . .5 = EREIGNIS_V1 (b0811b): ein WP-Wechsel (SG4, Verdichter) gegen den Plan loest die Kette aus wie die Last . .1 = + ABWEICHUNG (Teil 2) . .2 = KETTE_OM_V1 (b1510c) . .3 = LOG_FEHLER_V1 + Zugang/HA aus ~/basis (b1810a) . .4 = Gegenprobe liest die V80-Verteiler ohne Schalter (b3110a)
HOME = os.path.expanduser('~')
PY = os.path.join(HOME, 'wp', 'bin', 'python')
DIR = os.path.join(HOME, 'takt')
LOCK_ECO = os.path.join(DIR, 'ecoflow.lock')
LOCK_KETTE = os.path.join(DIR, 'kette.lock')   # nie zwei Ketten zugleich (regulaer :06 und Abweichung)
KETTE_CSV = os.path.join(DIR, 'kette.csv')
STATUS = os.path.join(DIR, 'kette_status.txt')
KETTE_AUFTRAG = os.path.join(DIR, 'kette_auftrag.json')   # APP_AUFTRAG_V1: schreibt takt.py in der App, liest und entfernt die App
AUFTRAG_FASSUNG = 'KETTE_AUFTRAG_V1'   # APP_AUFTRAG_V1
AUFTRAG_ERGEBNIS = 'Auftrag an die App'   # APP_AUFTRAG_V1: Ergebnis in abweichung.csv
AUFTRAG_GRUND_MAX = 300   # APP_AUFTRAG_V1: Zeichen; die App liest hoechstens 4096 B
KETTE_STATUS_RE = r'^(\S+) (OK|FEHLER) (\d+)/(\d+) (\d+\.\d) s((?: \. [^.]+)*)$'   # APP_AUFTRAG_V1: das Format von kette_status.txt (Kopf)
CSV_MAX_B = 300000          # danach die juengsten CSV_HALTEN Zeilen behalten (~6 Tage)
CSV_HALTEN = 3000
BYD_WARTE_S = 60.0
ECO_WARTE_S = 60.0          # Minuten-Lauf haelt die Sperre 0,3 s (in Minute :01 bis 40 s -- die Kette laeuft :06)
TAKT_CRON = '6-59/15'       # Kopplung: LIVE_MIN_MIN 3 / LIVE_ROBUST_JE 6 im Verteiler (s. Kopf)


def schritte(h=HOME, py=PY):
    """(name, argv, log, modus, timeout_s, ausfuehrer). modus 'a' anhaengen, 'w' ueberschreiben (wie die alte Zeile)."""
    return [
        ('zeitreihe', [py, h + '/zeitreihe.py', '--cron'], h + '/zeitreihe/cron.log', 'a', 40, False),
        ('waermefelder', [py, '-u', h + '/waermefelder.py', '--publish', '--kette'], h + '/waermefelder.log', 'w', 25, False),
        ('verteiler', [py, '-B', h + '/verteiler.py', '--apply', '--cron'], h + '/verteiler/cron.log', 'a', 90, False),
        ('byd_manager', [py, h + '/byd_manager.py', '--scharf', '--cron'], h + '/byd_manager/cron.log', 'a', 180, True),
        ('ecoflow', [py, h + '/ecoflow_ost_manager.py', '--scharf', '--cron'], h + '/ecoflow_ost_manager/cron.log', 'a', 120, True),
    ]
# Warum 25 s fuer waermefelder: der Verteiler rechnet bei einem Haenger mit dem Waermeplan von vor 15 min, statt die ganze
# Kette aufzuhalten. KETTE_OM_V1 (15.10., b1510c, Div. 297): mit --kette fragt er Open-Meteo je Versuch 3 s Verbindung + 5 s
# Lesen mit 3 s Pause (2 x 8 + 3 = 19 s, der Rest des Laufs p95 1,2 s) statt 60/60 s -- vorher wurde jeder Fehler ein TIMEOUT. -u: das Log ist bei einem
# Abbruch vollstaendig; ein TIMEOUT eines ueberschriebenen Logs ('w') bleibt als <log>.timeout liegen (der naechste Lauf
# ueberschreibt sonst den Beleg). LOG_FEHLER_V1 (b1810a, 17.10.: zwei waermefelder rc=1 ohne Beleg): ebenso bleibt ein
# ueberschriebenes Log eines Schritts mit rc != 0 als <log>.fehler liegen (der juengste Fehler; ein spaeterer ueberschreibt ihn).


STELLER_ORT_TAKT = True   # STELLER_ORT_TAKT_V1. Rueckweg: sed -i 's/^STELLER_ORT_TAKT = True/STELLER_ORT_TAKT = False/' ~/takt/takt.py
STELLER_FREIGABE = {'byd_manager': 'byd_manager/SCHARF_OK', 'ecoflow': 'ecoflow_ost_manager/SCHARF_OK'}   # STELLER_ORT_TAKT_V1: wie motor.py FREIGABE (hausakku, d2)
AUSGELASSEN = 'AUSGELASSEN'   # STELLER_ORT_TAKT_V1: rc-Spalte von kette.csv fuer einen Schritt, den die App stellt


def stellt_rechner(name, h=HOME):
    """STELLER_ORT_TAKT_V1: soll der Schritt auf dem Rechner laufen? Ein Ausfuehrer nur, wenn seine Freigabe-Datei liegt (lexists: ein
    Verweis zaehlt wie eine Datei -- im Zweifel laeuft der Schritt, der Manager prueft selbst weiter). Alle anderen Schritte: immer."""
    rel = STELLER_FREIGABE.get(name)
    if rel is None or not STELLER_ORT_TAKT:
        return True
    return os.path.lexists(os.path.join(h, rel))


def in_app():
    """APP_AUFTRAG_V1: laeuft takt.py in der App? Nur ES_IN_APP=1 (wie basis.zugang.in_der_app; die Kette laedt ~/basis nie)."""
    return os.environ.get('ES_IN_APP') == '1'


def auftrag_schreiben(art, grund, pfad=None):
    """APP_AUFTRAG_V1: der Auftrag an die App statt eines Kettenlaufs -- ~/takt/kette_auftrag.json atomar (.neu, fsync, os.replace). -> (ok, zeilen, txt)
    wie kette(); startet nie einen Prozess, wirft nie."""
    pfad = pfad or KETTE_AUFTRAG
    try:
        a = {'fassung': AUFTRAG_FASSUNG, 'um': dt.datetime.now().astimezone().isoformat(timespec='seconds'), 'art': str(art),
             'grund': str(grund)[:AUFTRAG_GRUND_MAX]}
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        tmp = pfad + '.neu'
        with open(tmp, 'w') as f:
            f.write(json.dumps(a, ensure_ascii=True) + '\n'); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, pfad)
        return True, [('auftrag', 'AUFTRAG', 0.0, art)], '%s (%s): %s' % (AUFTRAG_ERGEBNIS, art, str(grund)[:80])
    except Exception as ex:
        return False, [], ('FEHLER %s: %s: %s' % (AUFTRAG_ERGEBNIS, type(ex).__name__, ex))[:160]


def byd_laeuft():
    r = subprocess.run(['pgrep', '-f', 'byd_manager.py --scharf'], capture_output=True, text=True)
    return r.returncode == 0


def warte_bis_frei(pruef, max_s, schlaf=1.0):
    """-> gewartete Sekunden (oder None, wenn nach max_s noch belegt)."""
    t0 = time.time()
    while pruef():
        if time.time() - t0 >= max_s:
            return None
        time.sleep(schlaf)
    return round(time.time() - t0, 1)


def sperre(pfad, max_s):
    """fcntl.flock -- dieselbe Sperre wie flock(1) in der Crontab. -> offene Datei oder None."""
    f = open(pfad, 'a')
    t0 = time.time()
    while True:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return f
        except BlockingIOError:
            if time.time() - t0 >= max_s:
                f.close()
                return None
            time.sleep(0.2)


def ein_schritt(argv, log, modus, timeout_s, cwd):
    t0 = time.time()
    with open(log, modus) as f:
        try:
            rc = subprocess.run(argv, stdout=f, stderr=subprocess.STDOUT, timeout=timeout_s, cwd=cwd).returncode
        except subprocess.TimeoutExpired:
            rc = 'TIMEOUT'
            f.write('\n[%s] %s: nach %d s abgebrochen\n' % (VERSION, dt.datetime.now().isoformat(timespec='seconds'), timeout_s))
    if modus == 'w' and rc != 0:
        try:
            import shutil
            shutil.copyfile(log, log + ('.timeout' if rc == 'TIMEOUT' else '.fehler'))
        except OSError:
            pass
    return rc, round(time.time() - t0, 1)


def kette(liste, csv_pfad, status_pfad, lock_eco, cwd, byd_belegt=byd_laeuft, warte=(BYD_WARTE_S, ECO_WARTE_S), stellt=None, auftrag=None):
    """Laeuft alle Schritte nacheinander. -> (ok, zeilen). Wirft nicht wegen eines Schritts. stellt (STELLER_ORT_TAKT_V1): Funktion
    name -> bool; False = der Schritt wird ausgelassen (die App stellt), kein Fehler. Ohne stellt laufen alle (Selbsttest, alte Aufrufer).
    auftrag (APP_AUFTRAG_V1): (art, grund) -- nur in der App (ES_IN_APP=1) gelesen: dann kein Prozess, nur der Auftrag an die App."""
    if in_app():   # APP_AUFTRAG_V1: in der App startet kette() nie einen Prozess und schreibt weder kette.csv noch kette_status.txt
        if auftrag is None:   # APP_AUFTRAG_V1
            return False, [], 'FEHLER: in der App startet start.py die Kette (kette() ohne Auftrag)'   # APP_AUFTRAG_V1
        return auftrag_schreiben(auftrag[0], auftrag[1])   # APP_AUFTRAG_V1
    start = dt.datetime.now().astimezone()
    zeilen, fehler = [], []
    for name, argv, log, modus, tmo, ausf in liste:
        hinweis = ''
        if stellt is not None and not stellt(name):   # STELLER_ORT_TAKT_V1: vor jedem Warten -- ein ausgelassener Schritt haelt nichts auf
            zeilen.append((name, AUSGELASSEN, 0.0, 'ausgelassen: stellt die App (~/%s liegt nicht)' % STELLER_FREIGABE.get(name, '?')))
            continue
        if name == 'byd_manager':
            w = warte_bis_frei(byd_belegt, warte[0])
            if w is None:
                zeilen.append((name, 'BELEGT', 0.0, 'byd_manager lief %d s weiter' % warte[0])); fehler.append(name + ' belegt')
                continue
            hinweis = ('gewartet %.0f s' % w) if w else ''
        lk = None
        if name == 'ecoflow':
            lk = sperre(lock_eco, warte[1])
            if lk is None:
                zeilen.append((name, 'BELEGT', 0.0, 'Sperre %d s belegt' % warte[1])); fehler.append(name + ' belegt')
                continue
        try:
            rc, d = ein_schritt(argv, log, modus, tmo, cwd)
        except Exception as ex:
            rc, d = 'FEHLER', 0.0; hinweis = ('%s: %s' % (type(ex).__name__, ex))[:80]
        finally:
            if lk is not None:
                lk.close()
        zeilen.append((name, rc, d, hinweis))
        if rc != 0:
            fehler.append('%s rc=%s' % (name, rc))
    dauer = round((dt.datetime.now().astimezone() - start).total_seconds(), 1)
    neu = not os.path.exists(csv_pfad)
    with open(csv_pfad, 'a', newline='') as f:
        w = csv.writer(f)
        if neu:
            w.writerow(['start', 'schritt', 'rc', 'dauer_s', 'hinweis'])
        for z in zeilen:
            w.writerow([start.isoformat(timespec='seconds')] + list(z))
    kuerzen(csv_pfad)
    txt = '%s %s %d/%d %.1f s%s' % (start.isoformat(timespec='seconds'), 'OK' if not fehler else 'FEHLER',
                                    sum(1 for z in zeilen if z[1] == 0), sum(1 for z in zeilen if z[1] != AUSGELASSEN), dauer,   # STELLER_ORT_TAKT_V1: ohne die ausgelassenen
                                    (' . ' + ' . '.join(fehler)) if fehler else '')
    tmp = status_pfad + '.neu'
    with open(tmp, 'w') as f:
        f.write(txt + '\n')
    os.replace(tmp, status_pfad)
    return not fehler, zeilen, txt


def kuerzen(pfad, max_b=CSV_MAX_B, halten=CSV_HALTEN):
    try:
        if os.path.getsize(pfad) <= max_b:
            return False
        z = open(pfad).read().splitlines()
        tmp = pfad + '.neu'
        with open(tmp, 'w') as f:
            f.write('\n'.join([z[0]] + z[-halten:]) + '\n')
        os.replace(tmp, pfad)
        return True
    except Exception:
        return False


# ---- Crontab: vier Zeilen raus bzw. umgebaut, eine neu ----
ALT_ZEILEN = {
    'zeitreihe': '*/15 * * * * ~/wp/bin/python ~/zeitreihe.py --cron >> ~/zeitreihe/cron.log 2>&1',
    'waermefelder': '5-59/15 * * * * . ~/.wp_env && ~/wp/bin/python ~/waermefelder.py --publish > ~/waermefelder.log 2>&1',
    'verteiler': '6-59/15 * * * * . ~/.wp_env && ~/wp/bin/python -B ~/verteiler.py --apply --cron >> ~/verteiler/cron.log 2>&1',
    'live': '* * * * * ~/wp/bin/python ~/ecoflow_ost_manager.py --scharf --cron --live >> ~/ecoflow_ost_manager/cron.log 2>&1; echo $? > ~/puls/ecoflow_live',
}
NEU_LIVE = '* * * * * flock -w 55 ~/takt/ecoflow.lock ~/wp/bin/python ~/ecoflow_ost_manager.py --scharf --cron --live >> ~/ecoflow_ost_manager/cron.log 2>&1; echo $? > ~/puls/ecoflow_live'
NEU_TAKT = TAKT_CRON + ' * * * * . ~/.wp_env && ~/wp/bin/python -B ~/takt/takt.py --cron >> ~/takt/cron.log 2>&1'


def crontab_neu(alt_text):
    """-> (neuer Text, None) oder (None, Grund). Vergleich ueber die Woerter (Leerzeichen/Tabs egal), jede Zeile genau einmal."""
    zeilen = alt_text.splitlines()
    norm = lambda s: ' '.join(s.split())
    wo = {}
    for k, z in ALT_ZEILEN.items():
        idx = [i for i, x in enumerate(zeilen) if norm(x) == norm(z)]
        if len(idx) != 1:
            return None, '%s: %d Treffer statt 1' % (k, len(idx))
        wo[k] = idx[0]
    if any('takt/takt.py' in x for x in zeilen):
        return None, 'takt.py steht schon in der Crontab'
    raus = {wo['zeitreihe'], wo['waermefelder']}
    aus = []
    for i, x in enumerate(zeilen):
        if i in raus:
            continue
        if i == wo['verteiler']:
            aus.append(NEU_TAKT)
        elif i == wo['live']:
            aus.append(NEU_LIVE)
        else:
            aus.append(x)
    return '\n'.join(aus) + '\n', None


def zaehle_aktiv(text):
    return sum(1 for x in text.splitlines() if x.strip() and not x.lstrip().startswith('#'))


# ---------------------------------------------------------------- ABWEICHUNG (Teil 2)
# Betreiber 10.10.: "weichen Last ... >= 3 min deutlich von der Annahme des Viertels ab, rechnet die Kette sofort, hoechstens alle
# 5 min". Gebaut fuer die LAST (das Normalverhalten ist gemessen: SONDE_LASTLIVE_V1 11.10., Regel "5 von 6 min" ~4 Ausloesungen
# je Tag, 6 von 6 Abenden >= 2 kWh erkannt); PV und Ladestand folgen nach einer eigenen Sonde (REGELN 11.110).
# Regel = die des Verteilers (LAST_LIVE_V1 + LIVE_ROBUST_V1, ab V54 Fenster die letzten 6 min im laufenden Viertel):
#   Startwert r ueber [max(Viertelanfang, jetzt - 6 min), jetzt], volle Minuten, der Wert, den alle bis auf eine je 6 erreichen.
#   Ausloesen, wenn r >= plan_kw + 0,3 kW (ueber dem Plan, wie LIVE_SCHWELLE_KW) UND r >= gemessen_kw des letzten Laufs + 0,3 kW
#   (neu seit dem letzten Plan -- ein bekannter Ueberschuss loest nicht noch einmal aus). Nur nach oben (Betreiber 09.10.).
#   Nur Minute 7-14 je Viertel und nur mit einem Plan aus DIESEM Viertel (plan_kw gilt fuer das Viertel); hoechstens alle 5 min.
# Kanal: ~/takt/abw_status.txt je Lauf (eine Zeile), ~/takt/abweichung.csv je Ausloesung mit dem Urteil des neuen Plans
#   (last_live status) -- "Last wie im Plan" danach waere ein Fehlausloeser. Fehler -> stdout nur beim Wechsel des Fehlertexts.
ABW_FENSTER_MIN = 6.0                         # = verteiler.LIVE_FENSTER_MIN ab V54
ABW_MIN_MIN = 3.0                             # = LIVE_MIN_MIN
ABW_DECKUNG = 0.6                             # = LIVE_DECKUNG
ABW_ROBUST_JE, ABW_ROBUST_MIN_N = 6, 3        # = LIVE_ROBUST_JE, LIVE_ROBUST_MIN_N
ABW_MAX_ALTER_MIN = 10.0                      # = LIVE_MAX_ALTER_MIN
ABW_SCHWELLE_KW = 0.3                         # = LIVE_SCHWELLE_KW
ABW_ABSTAND_S = 300 - 5                       # hoechstens alle 5 min
ABW_MINUTEN = range(7, 15)                    # Minute im Viertel (Kette :06 ist dann fertig; :14 endet vor der Grenze)
ABW_CRON = '7-14,22-29,37-44,52-59'
# EREIGNIS_V1 (08.11.2026, b0811b; Vergleich mit dem evcc-Optimierer, der bei Ereignissen neu rechnet): im selben Fenster und mit derselben Sperre
#   wie die Last loest auch ein WP-Ereignis die Kette aus -- SG4 oder der Verdichter haben NACH dem Plan dieses Viertels gewechselt, und zwar
#   gegen das, was der Plan fuer das laufende Viertel vorhatte (wp_an). Gemessen 25.10.-08.11. (EV0811): 56 Ereignisse, Median 5,5 min bis zum
#   naechsten Plan; der erste Plan danach lag bei der WP 5 von 31 falsch (sonst 13 von 1405), Akku |d| Median 0,23 kWh (sonst 0,03). Obergrenze
#   der Wirkung < 4 EUR/Monat; Messung danach mit derselben Auswertung (abweichung.csv des Verteilers), Grund 'Ereignis' in ~/takt/abweichung.csv.
#   Rueckweg: sed -i 's/^EREIGNIS = True/EREIGNIS = False/' ~/takt/takt.py
EREIGNIS = True
ABW_CSV = os.path.join(DIR, 'abweichung.csv')
ABW_STATUS = os.path.join(DIR, 'abw_status.txt')
ABW_ZUST = os.path.join(DIR, 'abw_zustand.json')
PLAN_DIR = os.path.join(HOME, 'verteiler')


def iso_t(s):
    t = dt.datetime.fromisoformat(str(s).replace('Z', '+00:00'))
    return t if t.tzinfo else t.astimezone()


def floor_q(t):
    return t.replace(minute=t.minute - t.minute % 15, second=0, microsecond=0)


def stufen_mittel(r, a, b):
    """wie verteiler.stufen_mittel: Stufenreihe -> (Zeitmittel ueber die gedeckte Zeit, Deckung)."""
    s = 0.0; d = 0.0
    for (t, v), (n_, _) in zip(r, r[1:] + [(b, None)]):
        try:
            x = float(v)
        except (TypeError, ValueError):
            continue
        t0 = max(t, a); t1 = min(n_, b)
        if t1 > t0:
            s += x * (t1 - t0).total_seconds(); d += (t1 - t0).total_seconds()
    ges = (b - a).total_seconds()
    return (s / d if d > 0 else None), (d / ges if ges > 0 else 0.0)


def minuten_werte(r, a, b):
    out = []; m0 = a
    while m0 + dt.timedelta(minutes=1) <= b:
        m1 = m0 + dt.timedelta(minutes=1)
        x, d = stufen_mittel(r, m0, m1)
        if x is not None and d > 0.999:
            out.append(x)
        m0 = m1
    return out


def robust_wert(werte):
    if not werte:
        return None
    n = len(werte); aus = max(1, -(-n // ABW_ROBUST_JE)) if n >= ABW_ROBUST_JE else 1
    return sorted(werte)[min(aus, n - 1)]


def startwert(hist, jetzt, fak=1.0):
    """-> (kW oder None, Grund). Dieselbe Rechnung wie verteiler.lese_last_live."""
    a = max(floor_q(jetzt), jetzt - dt.timedelta(minutes=ABW_FENSTER_MIN))
    if (jetzt - a).total_seconds() / 60.0 < ABW_MIN_MIN:
        return None, 'Viertel zu jung'
    m, deck = stufen_mittel(hist, a, jetzt)
    if m is None or deck < ABW_DECKUNG:
        return None, 'nur %.0f %% gedeckt' % (deck * 100.0)
    mw = minuten_werte(hist, a, jetzt)
    if len(mw) >= ABW_ROBUST_MIN_N:
        m = robust_wert(mw)
    return m * fak / 1000.0, 'OK'


def jung_plan(plan_dir=PLAN_DIR):
    """juengste ~/verteiler/plan_*.json -> (stand, last_live dict) oder (None, Grund). attr ist der ungekuerzte Satz."""
    try:
        n = sorted(x for x in os.listdir(plan_dir) if x.startswith('plan_') and x.endswith('.json') and not x.startswith('plan_2999'))
        if not n:
            return None, 'keine Plan-Datei'
        d = json.load(open(os.path.join(plan_dir, n[-1])))
        return iso_t(d['stand']), ((d.get('attr') or {}).get('last_live') or {})
    except Exception as ex:
        return None, ('Plan unlesbar: %s' % ex)[:80]


def plan_wp0(plan_dir=None):
    """EREIGNIS_V1: was der juengste Plan fuer sein erstes Viertel vorhatte -> (stand, 0/1) oder (None, None). Wirft nie."""
    plan_dir = plan_dir or PLAN_DIR
    try:
        n = sorted(x for x in os.listdir(plan_dir) if x.startswith('plan_') and x.endswith('.json') and not x.startswith('plan_2999'))
        d = json.load(open(os.path.join(plan_dir, n[-1])))
        st = iso_t(d['stand'])
    except Exception:
        return None, None
    try:   # Zweitpruefer b0811b K3: ohne wp_an -> None = jeder Wechsel loest aus (nicht still aus)
        return st, int((d.get('reihen') or {}).get('wp_an')[0])
    except Exception:
        return st, None


def ereignis_entscheid(jetzt, stand, wp_plan, zust, letzt_ts):
    """EREIGNIS_V1, rein. zust = [(kurz, state, last_changed datetime)]. -> (ausloesen, grund). Dieselben Tore wie die Last (Minute,
    Plan aus diesem Viertel, 5 min Sperre); ausgeloest wird, wenn ein Eingang nach dem Plan auf on/off gewechselt hat und nicht dem Plan
    entspricht (wp_plan 0/1; ohne wp_plan: jeder Wechsel)."""
    if (jetzt.minute % 15) not in ABW_MINUTEN:
        return False, 'Minute %d im Viertel' % (jetzt.minute % 15)
    if stand is None or floor_q(stand) != floor_q(jetzt):
        return False, 'kein Plan aus diesem Viertel'
    if letzt_ts is not None and jetzt.timestamp() - letzt_ts < ABW_ABSTAND_S:
        return False, 'letzte Ausloesung vor %.0f s' % (jetzt.timestamp() - letzt_ts)
    for k, s, lc in zust:
        if s in ('on', 'off') and lc is not None and stand < lc <= jetzt and (wp_plan is None or (1 if s == 'on' else 0) != wp_plan):
            return True, 'Ereignis: %s %s um %s, Plan %s sah die WP %s' % (k, s, lc.astimezone(stand.tzinfo).strftime('%H:%M:%S'), stand.strftime('%H:%M'),
                                                                        {1: 'an', 0: 'aus'}.get(wp_plan, '?'))
    return False, 'kein Ereignis gegen den Plan %s' % stand.strftime('%H:%M')


def lies_ereignisse():
    """EREIGNIS_V1 -> ([(kurz, state, last_changed)], fehler oder ''). Je Entity einzeln (Zweitpruefer b0811b M1: eine umbenannte darf die
    andere nicht mitnehmen); was nicht lesbar ist, steht im Fehlertext."""
    url, tok = ha_env(); z = []; f = []
    for k, eid in (('SG4', _rolle('wp.sg4')), ('Verdichter', _rolle('wp.verdichter'))):   # die Rollen liest der Verteiler genauso
        try:
            st = ha_get(url, tok, '/api/states/' + eid)
            z.append((k, st.get('state'), iso_t(st['last_changed']) if st.get('last_changed') else None))
        except Exception as ex:
            f.append('%s: %s' % (eid, str(ex)[:60]))
    return z, ' . '.join(f)


def abw_entscheid(jetzt, stand, ll, r, letzt_ts):
    """Reine Entscheidung. -> (ausloesen, grund)."""
    if (jetzt.minute % 15) not in ABW_MINUTEN:
        return False, 'Minute %d im Viertel' % (jetzt.minute % 15)
    if stand is None or floor_q(stand) != floor_q(jetzt):
        return False, 'kein Plan aus diesem Viertel'
    if letzt_ts is not None and jetzt.timestamp() - letzt_ts < ABW_ABSTAND_S:
        return False, 'letzte Ausloesung vor %.0f s' % (jetzt.timestamp() - letzt_ts)
    try:
        pk = float(ll.get('plan_kw')); gk = float(ll.get('gemessen_kw'))
    except (TypeError, ValueError, AttributeError):
        return False, 'Plan ohne Live-Wert (%s)' % str((ll or {}).get('status'))[:50]
    if r is None:
        return False, 'kein Startwert'
    if r - pk >= ABW_SCHWELLE_KW and r - gk >= ABW_SCHWELLE_KW:
        return True, 'Last %.2f kW: %.2f ueber Plan %.2f, %.2f ueber dem letzten Lauf (%.2f)' % (r, r - pk, pk, r - gk, gk)
    return False, 'Last %.2f kW (Plan %.2f, letzter Lauf %.2f)' % (r, pk, gk)


def _rolle(schluessel):   # ROLLEN_TK_V1 (nur B): Schluessel -> entity_id aus ~/anlage, erst beim Aufruf (nur der Abweichungs-Pfad; die Kette laedt ~/basis nicht); Rolle fehlt am Standort -> eine Entity, die es nicht gibt (HTTP 404 wie ein toter Sensor)
    _h = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # ROLLEN_TK_V1 (nur B): der Ordner ueber takt/ (live ~)
    if _h not in sys.path:   # ROLLEN_TK_V1 (nur B)
        sys.path.append(_h)   # ROLLEN_TK_V1 (nur B)
    from basis import anlage as basis_anlage   # ROLLEN_TK_V1 (nur B)
    try:   # ROLLEN_TK_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_TK_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_TK_V1 (nur B)
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLEN_TK_V1 (nur B)


def _basis():
    """~/basis erst hier laden (nur der Abweichungs-Pfad braucht HA): ein Fehler in der Bibliothek trifft nie die Kette."""
    if HOME not in sys.path:
        sys.path.append(HOME)
    from basis import zugang
    from basis.ha import HA
    return zugang, HA


def ha_env():
    """b1810a: basis.zugang (Umgebung vor ~/.wp_env, in der Datei der letzte Eintrag). Im Cron gleich: die Zeile laedt die Datei."""
    zugang, _HA = _basis()
    return zugang.ha_zugang()


def ha_get(url, tok, pfad):
    _z, HA = _basis()
    return HA(url, tok, timeout=20).json(pfad)


def lies_last(jetzt):
    """-> (Stufenreihe, Faktor W->W, Grund oder None). Wie verteiler.HA.history (gleiche Parameter)."""
    url, tok = ha_env()
    st = ha_get(url, tok, '/api/states/' + _rolle('haus.grundlast_kw'))   # = verteiler.LIVE_E
    fak = 1000.0 if str((st.get('attributes') or {}).get('unit_of_measurement')) == 'kW' else 1.0
    zl = st.get('last_reported') or st.get('last_updated')
    if zl and (jetzt - iso_t(zl)).total_seconds() / 60.0 > ABW_MAX_ALTER_MIN:
        return None, fak, '%s meldet seit %.0f min nichts' % (_rolle('haus.grundlast_kw'), (jetzt - iso_t(zl)).total_seconds() / 60.0)
    a = max(floor_q(jetzt), jetzt - dt.timedelta(minutes=ABW_FENSTER_MIN))
    z = lambda t: t.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    q = urllib.parse.urlencode({'filter_entity_id': _rolle('haus.grundlast_kw'), 'end_time': z(jetzt), 'minimal_response': '', 'no_attributes': ''})
    j = ha_get(url, tok, '/api/history/period/%s?%s' % (z(a), q))
    return [(max(iso_t(p['last_changed']), a), p['state']) for p in (j[0] if j else [])], fak, None


# ---------------------------------------------------------------- KETTE_NACHHOLEN_V1 (e3412b)
# Regel: im Abweichungs-Fenster (Minute 7-14) -- ist der juengste Kettenlauf (~/takt/kette_status.txt, Format unveraendert) aus DIESEM
#   Viertel FEHLER mit rc != 0 bei zeitreihe oder verteiler (auch TIMEOUT), gibt es keinen Plan, der NACH dieser Kette entstand
#   (jung_plan: rest_wiederkehr kann ihn schon gebracht haben), meldet HA GET /api/config mit 200 UND state RUNNING und sind die
#   Eingaenge der Kette da (NACH_EINGAENGE je GET 200), dann laeuft die Kette neu (unter ~/takt/kette.lock, ohne Warten: belegt ->
#   naechste Minute). Hoechstens NACH_VERSUCHE je Viertel, der zweite fruehestens NACH_ABSTAND_S nach dem ersten (Merker 'nachhol'
#   in ~/takt/abw_zustand.json, geschrieben VOR der Kette: stirbt der Prozess mitten im Nachlauf, zaehlt der Versuch). Eine Zeile
#   'Kette nachgeholt: ...' auf stdout (~/takt/cron.log). Fehlt ein Eingang, HA nicht RUNNING oder die Sperre belegt: kein Versuch verbraucht.
# Warum RUNNING und nicht nur 200: HA beantwortet die REST-API schon waehrend STARTING (die Integrationen laden noch, MQTT-Sensoren
#   fehlen). Warum die Eingaenge: am 01.12. kamen sensor.modell, tibber_preise, kaelte_voraus erst 13:24 durch rest_wiederkehr (404 bis
#   dahin), der Kern-Plan per MQTT-Discovery mit Verzug -- ein Nachlauf in der ersten RUNNING-Minute waere daran gescheitert.
#   NACH_EINGAENGE = die Rollen der ZIELE von rest_wiederkehr.py ohne die Ausgabe der Kette (aus.verteiler; er stand 01.12. als 'kein Plan' da) und
#   ohne aus.zeitstrahl (liest die Kette nicht). Feste Liste von Rollen (ROLLEN_NACH_V1), das Gate (takt_nachholen_gate.py G6) loest sie auf und vergleicht mit ZIELE.
# Warum nur zeitreihe/verteiler: ohne sie gibt es keinen neuen Plan. waermefelder allein (Open-Meteo, 17.10. zweimal) rechnet der
#   Verteiler mit dem Waermeplan von vor 15 min; byd/EcoFlow BELEGT ist eine Sperre, kein Fehler, den ein zweiter Lauf behebt.
# Dauerfehler-Bremse: scheitert auch der zweite Nachlauf eines Viertels (auch per Ausnahme), gibt es keinen weiteren -- nicht in diesem
#   Viertel und nicht in den folgenden --, bis ein Kettenlauf wieder OK meldet (Merker 'nachhol_bremse'). Ein Dauerfehler (Influx, ein
#   Fehler im Verteiler) kostet so zwei Zusatzlaeufe statt bis zu zwei je Viertel (192 je Tag: Open-Meteo, Influx, GEN24-Schreiben).
#   Widerlegt, wenn ein Neustart-Fall vorkommt, in dem beide Nachlaeufe scheitern und ein dritter vor der naechsten :06 den Plan gebracht haette.
# byd_manager und ecoflow laufen im Nachlauf mit wie in jeder Abweichungs-Kette: eigene Frischepruefung (Plan <= 30 min, sonst
#   Normalzustand), byd wartet auf einen laufenden --scharf, EcoFlow unter ~/takt/ecoflow.lock -- ein Lauf mehr schreibt nichts
#   Schlechteres als der regulaere. Die Abweichungs-Regeln (ABW_ABSTAND_S, letzt_ts, abweichung.csv) bleiben unberuehrt; in der Minute
#   eines Nachlaufs prueft die Abweichung nicht (nie zwei Ketten in einer Minute), ab der naechsten Minute wieder.
NACHHOLEN = True
NACH_SCHRITTE = ('zeitreihe', 'verteiler')
NACH_EINGAENGE = ('preis.tibber', 'aus.kaelte_voraus', 'aus.zeitreihe_plan_48h', 'aus.modell')   # ROLLEN_NACH_V1: Rollen, aufgeloest in ha_bereit()
NACH_VERSUCHE = 2
NACH_ABSTAND_S = 180


def kette_stand(pfad=None):
    """KETTE_NACHHOLEN_V1: erste Zeile von kette_status.txt -> (start, ok, [fehler], ende = start + Dauer) oder (None, None, [], None)
    wenn nicht lesbar. Wirft nie."""
    try:
        with open(pfad or STATUS) as f:
            z = f.readline().strip()
        teile = z.split(' . ')
        kopf = teile[0].split()
        if kopf[1] not in ('OK', 'FEHLER'):
            return None, None, [], None
        st = iso_t(kopf[0])
        try:
            ende = st + dt.timedelta(seconds=float(kopf[3]))
        except (IndexError, ValueError):
            ende = st
        return st, kopf[1] == 'OK', [x.strip() for x in teile[1:]], ende
    except Exception:
        return None, None, [], None


def nach_fehler(fehl):
    """KETTE_NACHHOLEN_V1: die Fehler der Kette, die einen Nachlauf rechtfertigen (zeitreihe/verteiler mit rc != 0, auch TIMEOUT)."""
    return [x for x in fehl if x.split(' ')[0] in NACH_SCHRITTE and ' rc=' in x]


def _minute(t):
    return t.replace(second=0, microsecond=0)


def nachhol_entscheid(jetzt, stand, zust, plan_stand=None):
    """KETTE_NACHHOLEN_V1, rein. stand = kette_stand(), plan_stand = Stand des juengsten Plans. -> (HA fragen und nachholen?, Grund).
    Die HA-Pruefung macht der Aufrufer."""
    if (jetzt.minute % 15) not in ABW_MINUTEN:
        return False, 'Minute %d im Viertel' % (jetzt.minute % 15)
    start, ok, fehl, ende = stand
    if start is None:
        return False, 'Kettenstatus nicht lesbar'
    if floor_q(start) != floor_q(jetzt):
        return False, 'kein Kettenlauf in diesem Viertel'
    if ok:
        return False, 'Kette OK'
    rel = nach_fehler(fehl)
    if not rel:
        return False, 'Kette FEHLER ohne %s' % '/'.join(NACH_SCHRITTE)
    if plan_stand is not None and _minute(plan_stand) > _minute(ende or start):   # der Stand ist minutengenau: ein Plan der gescheiterten Kette liegt nie danach
        return False, 'Plan %s ist juenger als die gescheiterte Kette' % plan_stand.strftime('%H:%M')
    nh = zust.get('nachhol') or {}
    if nh.get('q') == floor_q(jetzt).isoformat():
        if int(nh.get('n') or 0) >= NACH_VERSUCHE:
            return False, 'in diesem Viertel schon %d-mal nachgeholt' % int(nh.get('n') or 0)
        if jetzt.timestamp() - float(nh.get('ts') or 0) < NACH_ABSTAND_S:
            return False, 'zweiter Versuch fruehestens %d s nach dem ersten' % NACH_ABSTAND_S
    if zust.get('nachhol_bremse'):
        return False, 'gebremst seit dem gescheiterten Nachlauf %s, bis eine Kette OK meldet' % str(zust.get('nachhol_bremse'))[11:16]
    return True, 'Kette %s gescheitert (%s)' % (start.strftime('%H:%M:%S'), ', '.join(rel))


def ha_bereit():
    """KETTE_NACHHOLEN_V1: GET /api/config (Zugang wie der Abweichungs-Pfad) mit 200 und state RUNNING, dann je Eingang der Kette
    GET /api/states/<entity> mit 200. -> (True, '') oder (False, Grund). Wirft nie."""
    try:
        url, tok = ha_env()
        k = ha_get(url, tok, '/api/config')
        st = (k or {}).get('state')
        if st != 'RUNNING':
            return False, 'HA %s' % st
        fehlt = []
        for e in [_rolle(r_) for r_ in NACH_EINGAENGE]:   # ROLLEN_NACH_V1
            try:
                ha_get(url, tok, '/api/states/' + e)
            except Exception as ex:
                fehlt.append('%s (%s)' % (e, str(getattr(ex, 'code', '') or type(ex).__name__)))
        if fehlt:
            return False, ('Eingang fehlt: ' + ', '.join(fehlt))[:160]
        return True, ''
    except Exception as ex:
        return False, ('HA: %s: %s' % (type(ex).__name__, ex))[:100]


def zust_schreiben(zust):
    """KETTE_NACHHOLEN_V1: ~/takt/abw_zustand.json atomar (wie am Ende von abweichung_lauf)."""
    tmp = ABW_ZUST + '.neu'
    with open(tmp, 'w') as f:
        json.dump(zust, f)
    os.replace(tmp, ABW_ZUST)


def nachholen(jetzt, zust):
    """KETTE_NACHHOLEN_V1 -> (gelaufen, Text fuer abw_status oder ''). Aendert zust (nachhol, nachhol_bremse). Wirft nie."""
    try:
        stand = kette_stand()
        if in_app() and not zust.get('nachhol_bremse') and stand[1] is False and stand[0] is not None:   # APP_AUFTRAG_V1: die Bremse nach dem Ergebnis der App-Kette
            nh_ = zust.get('nachhol') or {}   # APP_AUFTRAG_V1
            if int(nh_.get('n') or 0) >= NACH_VERSUCHE and nh_.get('q') == floor_q(stand[0]).isoformat() and stand[0].timestamp() >= int(float(nh_.get('ts') or 0)):   # APP_AUFTRAG_V1
                zust['nachhol_bremse'] = stand[0].isoformat(timespec='seconds')   # APP_AUFTRAG_V1: wie V2.7 nach dem gescheiterten zweiten Nachlauf
        if stand[1] is True and zust.get('nachhol_bremse'):
            zust.pop('nachhol_bremse', None)   # eine Kette meldet wieder OK: die Bremse ist los
        zeigen = stand[1] is False and floor_q(stand[0]) == floor_q(jetzt) and bool(nach_fehler(stand[2]))
        if not zeigen:   # am guten Tag: kein Plan gelesen, keine HA-Frage, kein Text (abw_status wie V2.5)
            return False, ''
        ja, grund = nachhol_entscheid(jetzt, stand, zust, jung_plan()[0])
        if not ja:
            return False, 'Nachholen: ' + grund
        bereit, warum = ha_bereit()
        if not bereit:
            return False, 'Nachholen wartet: %s' % warum
        lk = sperre(LOCK_KETTE, 0)
        if lk is None:
            return False, 'Nachholen wartet: Kette belegt'
        g = False
        try:
            nh = zust.get('nachhol') or {}
            n = int(nh.get('n') or 0) + 1 if nh.get('q') == floor_q(jetzt).isoformat() else 1
            zust['nachhol'] = {'q': floor_q(jetzt).isoformat(), 'n': n, 'ts': jetzt.timestamp()}
            zust_schreiben(zust)   # vor der Kette: ein Abbruch mitten im Nachlauf verbraucht den Versuch
            g, z, txt = kette(schritte(), KETTE_CSV, STATUS, LOCK_ECO, HOME, stellt=stellt_rechner, auftrag=('nachholen', grund))   # APP_AUFTRAG_V1: auftrag nur in der App
        finally:
            lk.close()
            if not g and (zust.get('nachhol') or {}).get('n', 0) >= NACH_VERSUCHE:   # auch bei einer Ausnahme
                zust['nachhol_bremse'] = jetzt.isoformat(timespec='seconds')
        s2, ll2 = jung_plan()
        t = 'Kette nachgeholt (Versuch %d): %s . %s . juengster Plan %s' % (n, grund, txt, s2.strftime('%H:%M') if s2 is not None else '?')
        print('%s %s %s' % (VERSION, jetzt.isoformat(timespec='seconds'), t))
        return True, t
    except Exception as ex:
        return False, ('Nachholen FEHLER %s: %s' % (type(ex).__name__, ex))[:160]


def abweichung_lauf(jetzt=None):
    jetzt = jetzt or dt.datetime.now().astimezone()
    try:
        zust = json.load(open(ABW_ZUST))
    except Exception:
        zust = {}
    nh_an, nh_text = nachholen(jetzt, zust) if NACHHOLEN else (False, '')   # KETTE_NACHHOLEN_V1
    if nh_text.startswith('Nachholen FEHLER') and zust.get('nachhol_fehler') != nh_text[:40]:   # KETTE_NACHHOLEN_V1: einmal je Fehlertext
        print('%s %s %s' % (VERSION, jetzt.isoformat(timespec='seconds'), nh_text))
    if nh_text.startswith('Nachholen FEHLER'):   # KETTE_NACHHOLEN_V1
        zust['nachhol_fehler'] = nh_text[:40]   # KETTE_NACHHOLEN_V1
    else:   # KETTE_NACHHOLEN_V1
        zust.pop('nachhol_fehler', None)   # KETTE_NACHHOLEN_V1
    if nh_an:   # KETTE_NACHHOLEN_V1: in der Minute des Nachlaufs keine Abweichung (nie zwei Ketten in einer Minute), ab der naechsten wieder
        tmp = ABW_ZUST + '.neu'   # KETTE_NACHHOLEN_V1
        json.dump(zust, open(tmp, 'w')); os.replace(tmp, ABW_ZUST)   # KETTE_NACHHOLEN_V1
        tmp = ABW_STATUS + '.neu'   # KETTE_NACHHOLEN_V1
        with open(tmp, 'w') as f:   # KETTE_NACHHOLEN_V1
            f.write('%s NACHGEHOLT %s\n' % (jetzt.isoformat(timespec='seconds'), nh_text))   # KETTE_NACHHOLEN_V1
        os.replace(tmp, ABW_STATUS)   # KETTE_NACHHOLEN_V1
        return False, nh_text   # KETTE_NACHHOLEN_V1
    fehler = None; r = None
    stand, ll = jung_plan()
    if stand is None:
        fehler, ll = ll, {}
    vorab, vgrund = abw_entscheid(jetzt, stand, ll, 99.0, zust.get('letzt_ts'))   # billige Pruefungen vor der HA-Abfrage
    if vorab or vgrund.startswith('Last'):
        try:
            hist, fak, warum = lies_last(jetzt)
            if warum:
                fehler = warum
            else:
                r, sw = startwert(hist, jetzt, fak)
                if r is None:
                    fehler = 'Startwert: ' + sw
        except Exception as ex:
            fehler = ('HA: %s: %s' % (type(ex).__name__, ex))[:120]
    an, grund = abw_entscheid(jetzt, stand, ll, r, zust.get('letzt_ts')) if (vorab or vgrund.startswith('Last')) else (False, vgrund)
    if fehler and not an:
        grund = 'FEHLER ' + fehler
    if EREIGNIS and not an:   # EREIGNIS_V1: die Last hat nicht ausgeloest -- ein WP-Wechsel gegen den Plan?
        s_e, wp0 = plan_wp0()
        if s_e is not None and stand is not None and s_e == stand and ereignis_entscheid(jetzt, stand, wp0, [], zust.get('letzt_ts'))[1].startswith('kein Ereignis'):
            f_e = ''
            try:   # die Tore (Minute, Viertel, Sperre) sind offen -- erst dann zwei Zustaende aus HA
                z_e, f_e = lies_ereignisse()
                an_e, g_e = ereignis_entscheid(jetzt, stand, wp0, z_e, zust.get('letzt_ts'))
            except Exception as ex:
                an_e, g_e, f_e = False, '', ('%s: %s' % (type(ex).__name__, ex))[:100]
            if an_e:
                an, grund = True, g_e
            elif f_e and not grund.startswith('FEHLER'):   # Zweitpruefer b0811b M1: sichtbar in abw_status und einmal in cron.log
                grund = ('FEHLER Ereignis nicht lesbar: %s' % f_e)[:160]
    ergebnis = ''
    if an:
        zust['letzt_ts'] = jetzt.timestamp()
        lk = sperre(LOCK_KETTE, 0)
        if lk is None:
            ergebnis = 'Kette belegt'
        else:
            try:
                g, z, txt = kette(schritte(), KETTE_CSV, STATUS, LOCK_ECO, HOME, stellt=stellt_rechner, auftrag=('abweichung', grund))   # APP_AUFTRAG_V1: auftrag nur in der App
            finally:
                lk.close()
            s2, ll2 = jung_plan()
            ergebnis = '%s . neuer Plan %s: %s' % ('OK' if g else 'FEHLER', s2.strftime('%H:%M') if s2 else '?', str((ll2 or {}).get('status') or ll2)[:60])
            if not g:
                print('%s Abweichung %s' % (VERSION, txt))
            if in_app():   # APP_AUFTRAG_V1: die App faehrt die Kette erst danach -- hier gibt es noch keinen neuen Plan
                ergebnis = AUFTRAG_ERGEBNIS if g else txt[:80]   # APP_AUFTRAG_V1
        neu = not os.path.exists(ABW_CSV)
        with open(ABW_CSV, 'a', newline='') as f:
            w = csv.writer(f)
            if neu:
                w.writerow(['ts', 'last_kw', 'plan_kw', 'letzt_kw', 'grund', 'ergebnis'])
            w.writerow([jetzt.isoformat(timespec='seconds'), round(r, 2) if r is not None else '', ll.get('plan_kw'), ll.get('gemessen_kw'), grund, ergebnis])
        kuerzen(ABW_CSV)
    if grund.startswith('FEHLER') and zust.get('fehler') != grund[:40]:
        print('%s %s Abweichung %s' % (VERSION, jetzt.isoformat(timespec='seconds'), grund))
    zust['fehler'] = grund[:40] if grund.startswith('FEHLER') else None
    tmp = ABW_ZUST + '.neu'
    json.dump(zust, open(tmp, 'w')); os.replace(tmp, ABW_ZUST)
    tmp = ABW_STATUS + '.neu'
    with open(tmp, 'w') as f:
        f.write('%s %s %s%s%s\n' % (jetzt.isoformat(timespec='seconds'), 'AUSGELOEST' if an else 'ruhig', grund, (' . ' + ergebnis) if ergebnis else '',
                                    (' . ' + nh_text) if nh_text else ''))   # KETTE_NACHHOLEN_V1: nh_text nur, wenn die Kette dieses Viertels gescheitert ist
    os.replace(tmp, ABW_STATUS)
    return an, grund


def gegenprobe(pfad):
    """Kopplung an den Verteiler: Konstanten gleich und Startwert = verteiler.lese_last_live an 400 Zufallsreihen. -> ok"""
    import importlib.util, random
    alt_argv = sys.argv; sys.argv = ['verteiler']
    try:
        sp = importlib.util.spec_from_file_location('vt_gegenprobe', pfad); vt = importlib.util.module_from_spec(sp); sp.loader.exec_module(vt)
    finally:
        sys.argv = alt_argv
    ok = True
    def chk(n, c, x=''):
        nonlocal ok
        print('  [%s] %s%s' % ('ok' if c else 'FEHLER', n, (' -- %s' % (x,)) if not c else '')); ok = ok and bool(c)
    paare = [('LIVE_E', _rolle('haus.grundlast_kw')), ('LIVE_FENSTER_MIN', ABW_FENSTER_MIN), ('LIVE_MIN_MIN', ABW_MIN_MIN), ('LIVE_DECKUNG', ABW_DECKUNG),
             ('LIVE_ROBUST_JE', ABW_ROBUST_JE), ('LIVE_ROBUST_MIN_N', ABW_ROBUST_MIN_N), ('LIVE_MAX_ALTER_MIN', ABW_MAX_ALTER_MIN),
             ('LIVE_SCHWELLE_KW', ABW_SCHWELLE_KW)]
    for k, v in paare:
        chk('Konstante %s = %s' % (k, v), getattr(vt, k, None) == v, getattr(vt, k, None))
    chk('Verteiler LAST_LIVE und LIVE_ROBUST nicht abgeschaltet (seit V80 ohne Schalter = an)', getattr(vt, 'LAST_LIVE', True) is not False and getattr(vt, 'LIVE_ROBUST', True) is not False,
        (getattr(vt, 'LAST_LIVE', None), getattr(vt, 'LIVE_ROBUST', None)))   # b3110a: V80 nahm die Schalter heraus; KETTE_NACHHOLEN_V1: seit V114 heisst LAST_LIVE das Tupel der Auto-Felder (vt_03) -- vorher stand die Probe hier rot
    rnd = random.Random(1011); gleich = 0; n = 0; ab = []
    for i in range(400):
        q0 = vt.floor_q(vt.now_tz()) - dt.timedelta(minutes=15 * rnd.randint(1, 50))
        j = q0 + dt.timedelta(minutes=rnd.choice([3, 4, 6, 7, 9, 11, 13, 14]), seconds=rnd.randint(0, 59))
        r = [(q0 - dt.timedelta(minutes=20), str(rnd.randint(200, 900)))]
        t = q0
        while t < j:
            t += dt.timedelta(seconds=rnd.randint(5, 150))
            r.append((t, str(rnd.choice([rnd.randint(200, 900), rnd.randint(2000, 5000)]))))
        if rnd.random() < 0.1:
            r = [x for x in r if x[0] > q0 + dt.timedelta(minutes=2)]   # Luecke am Anfang
        class _H:
            def state(s, e): return {'state': '1', 'attributes': {'unit_of_measurement': 'W'}, 'last_reported': j.isoformat()}
            def history(s, e, a, b): return [(max(tt, a), v) for tt, v in r if tt <= b]
        E_ = {}
        vt.lese_last_live(_H(), E_, j)
        mine = startwert([(max(tt, max(floor_q(j), j - dt.timedelta(minutes=ABW_FENSTER_MIN))), v) for tt, v in r if tt <= j], j)[0]
        n += 1
        if (E_.get('live_kw') is None and mine is None) or (E_.get('live_kw') is not None and mine is not None and abs(E_['live_kw'] - mine) < 1e-9):
            gleich += 1
        elif len(ab) < 3:
            ab.append((j.strftime('%H:%M:%S'), E_.get('live_kw'), mine, E_.get('live_status')))
    chk('Startwert = verteiler.lese_last_live in %d von %d Zufallsreihen' % (gleich, n), gleich == n, ab)
    # Gegenprobe der Probe: mit dem alten Fenster (15 min) muss sie beissen
    vt.LIVE_FENSTER_MIN = 15.0; diff = 0
    rnd = random.Random(7)
    for i in range(100):
        q0 = vt.floor_q(vt.now_tz()) - dt.timedelta(minutes=15 * rnd.randint(1, 50)); j = q0 + dt.timedelta(minutes=12)
        r = [(q0 - dt.timedelta(minutes=20), '400'), (q0 + dt.timedelta(minutes=rnd.randint(1, 6)), '4000')]
        class _H2:
            def state(s, e): return {'state': '1', 'attributes': {'unit_of_measurement': 'W'}, 'last_reported': j.isoformat()}
            def history(s, e, a, b): return [(max(tt, a), v) for tt, v in r]
        E_ = {}; vt.lese_last_live(_H2(), E_, j)
        mine = startwert([(max(tt, j - dt.timedelta(minutes=6)), v) for tt, v in r], j)[0]
        diff += abs((E_.get('live_kw') or 0) - (mine or 0)) > 1e-9
    chk('Gegenprobe: mit 15-min-Fenster weicht der Verteiler ab (%d von 100)' % diff, diff > 0)
    print('GEGENPROBE %s gegen %s %s' % (VERSION, getattr(vt, 'VERSION', '?'), 'BESTANDEN' if ok else 'FEHLGESCHLAGEN'))
    return ok


NEU_ABW = ABW_CRON + ' * * * * . ~/.wp_env && ~/wp/bin/python -B ~/takt/takt.py --abweichung >> ~/takt/cron.log 2>&1'


def crontab_abw(alt_text):
    """-> (neu, None) oder (None, Grund): die Abweichungs-Zeile direkt hinter die takt-Zeile (genau einmal da)."""
    zeilen = alt_text.splitlines()
    idx = [i for i, x in enumerate(zeilen) if ' '.join(x.split()) == ' '.join(NEU_TAKT.split())]
    if len(idx) != 1:
        return None, 'takt-Zeile %d-mal statt 1' % len(idx)
    if any('--abweichung' in x for x in zeilen):
        return None, 'Abweichungs-Zeile steht schon da'
    return '\n'.join(zeilen[:idx[0] + 1] + [NEU_ABW] + zeilen[idx[0] + 1:]) + '\n', None


# ---------------------------------------------------------------- Selbsttest
def selftest():
    import tempfile, shutil, threading
    _app0 = os.environ.pop('ES_IN_APP', None)   # APP_AUFTRAG_V1: die Faelle bis V2.7 rechnen wie auf dem Rechner; die App-Faelle setzen es selbst
    ok = True
    def chk(n, c, extra=''):
        nonlocal ok
        print('  [%s] %s%s' % ('ok' if c else 'FEHLER', n, (' -- %s' % (extra,)) if not c and extra != '' else ''))
        ok = ok and bool(c)
    t = tempfile.mkdtemp(prefix='takt_st_')
    try:
        py = sys.executable
        def skript(name, code):
            p = os.path.join(t, name + '.py')
            open(p, 'w').write('import sys, time, os\n' + code + '\n')
            return p
        reihe = os.path.join(t, 'reihe.txt')
        def merk(n):
            return 'open(%r, "a").write(%r + chr(10))' % (reihe, n)
        for n in ('zeitreihe', 'waermefelder', 'verteiler', 'byd_manager', 'ecoflow'):
            os.makedirs(os.path.join(t, n), exist_ok=True)
        def L(n, codes):
            return [(k, [py, skript(k, merk(k) + '\n' + codes.get(k, 'print("lauf %s")' % k))], os.path.join(t, k, 'cron.log'),
                     'w' if k == 'waermefelder' else 'a', 2 if k == 'waermefelder' else 5, k in ('byd_manager', 'ecoflow'))
                    for k in ('zeitreihe', 'waermefelder', 'verteiler', 'byd_manager', 'ecoflow')]
        cp, sp, lk = os.path.join(t, 'kette.csv'), os.path.join(t, 'status.txt'), os.path.join(t, 'eco.lock')
        frei = lambda: False
        # 1 alles gut: Reihenfolge, rc, Status
        g, z, txt = kette(L(1, {}), cp, sp, lk, t, frei, (2, 2))
        chk('alle 5 rc 0 -> OK', g and [x[1] for x in z] == [0] * 5, z)
        chk('Reihenfolge zeitreihe -> waermefelder -> verteiler -> byd -> ecoflow',
            open(reihe).read().split() == ['zeitreihe', 'waermefelder', 'verteiler', 'byd_manager', 'ecoflow'])
        chk('Status "OK 5/5"', ' OK 5/5 ' in open(sp).read(), open(sp).read())
        chk('kette.csv Kopf + 5 Zeilen', len(open(cp).read().splitlines()) == 6)
        chk('Log anhaengen (verteiler) bzw. ueberschreiben (waermefelder)',
            open(os.path.join(t, 'verteiler', 'cron.log')).read().count('lauf verteiler') == 1)
        kette(L(1, {}), cp, sp, lk, t, frei, (2, 2))
        chk('zweiter Lauf: verteiler-Log 2 Zeilen, waermefelder-Log 1', open(os.path.join(t, 'verteiler', 'cron.log')).read().count('lauf verteiler') == 2
            and open(os.path.join(t, 'waermefelder', 'cron.log')).read().count('lauf waermefelder') == 1)
        # 2 Verteiler scheitert -> Ausfuehrer laufen trotzdem
        open(reihe, 'w').close()
        g, z, txt = kette(L(2, {'verteiler': 'sys.exit(3)'}), cp, sp, lk, t, frei, (2, 2))
        chk('verteiler rc 3 -> byd und ecoflow laufen trotzdem', not g and open(reihe).read().split()[-2:] == ['byd_manager', 'ecoflow'], z)
        chk('Status nennt "verteiler rc=3"', 'FEHLER 4/5' in txt and 'verteiler rc=3' in txt, txt)
        # 3 waermefelder haengt -> nach Zeitgrenze abgebrochen, Kette laeuft weiter
        open(reihe, 'w').close(); t0 = time.time()
        g, z, txt = kette(L(3, {'waermefelder': 'time.sleep(30)'}), cp, sp, lk, t, frei, (2, 2))
        chk('waermefelder 30 s -> TIMEOUT nach 2 s, Rest laeuft', z[1][1] == 'TIMEOUT' and time.time() - t0 < 15
            and open(reihe).read().split()[-3:] == ['verteiler', 'byd_manager', 'ecoflow'], (z, time.time() - t0))
        chk('Timeout steht im Log des Schritts', 'abgebrochen' in open(os.path.join(t, 'waermefelder', 'cron.log')).read())
        chk('KETTE_OM_V1: Timeout eines w-Logs bleibt als .timeout liegen', os.path.exists(os.path.join(t, 'waermefelder', 'cron.log.timeout'))
            and 'abgebrochen' in open(os.path.join(t, 'waermefelder', 'cron.log.timeout')).read())
        chk('KETTE_OM_V1 Gegenprobe: kein .timeout fuer ein a-Log', not os.path.exists(os.path.join(t, 'verteiler', 'cron.log.timeout')))
        # 3b LOG_FEHLER_V1 (b1810a): ein ueberschriebenes Log mit rc != 0 bleibt als .fehler liegen
        wf = os.path.join(t, 'waermefelder', 'cron.log')
        kette(L(3, {'waermefelder': 'print("ABBRUCH: Open-Meteo 503"); sys.exit(1)', 'verteiler': 'print("v kaputt"); sys.exit(2)'}), cp, sp, lk, t, frei, (2, 2))
        chk('LOG_FEHLER_V1: waermefelder rc 1 -> cron.log.fehler mit dem Grund', os.path.exists(wf + '.fehler')
            and 'Open-Meteo 503' in open(wf + '.fehler').read())
        chk('LOG_FEHLER_V1 Gegenprobe: kein .fehler fuer ein a-Log (verteiler rc 2)', not os.path.exists(os.path.join(t, 'verteiler', 'cron.log.fehler')))
        kette(L(3, {}), cp, sp, lk, t, frei, (2, 2))
        chk('LOG_FEHLER_V1: ein guter Lauf danach laesst den Beleg liegen, das Log selbst ist neu',
            'Open-Meteo 503' in open(wf + '.fehler').read() and 'Open-Meteo 503' not in open(wf).read())
        # 4 byd belegt (Auto-Wecker) -> warten, dann laufen; dauerhaft belegt -> BELEGT, ecoflow laeuft
        n = {'k': 0}
        def zweimal():
            n['k'] += 1; return n['k'] <= 2
        g, z, txt = kette(L(4, {}), cp, sp, lk, t, zweimal, (5, 2))
        chk('byd zweimal belegt -> gewartet, dann rc 0', z[3][1] == 0 and 'gewartet' in z[3][3], z[3])
        open(reihe, 'w').close()
        g, z, txt = kette(L(4, {}), cp, sp, lk, t, lambda: True, (1.5, 2))
        chk('byd dauerhaft belegt -> BELEGT, ecoflow laeuft', z[3][1] == 'BELEGT' and 'byd_manager' not in open(reihe).read().split()
            and open(reihe).read().split()[-1] == 'ecoflow' and not g, z)
        # 5 EcoFlow-Sperre: ein Halter (wie flock -w in der Crontab) -> die Kette wartet; halt er laenger -> BELEGT
        f = open(lk, 'a'); fcntl.flock(f, fcntl.LOCK_EX)
        threading.Timer(1.0, f.close).start(); t0 = time.time()
        g, z, txt = kette(L(5, {}), cp, sp, lk, t, frei, (2, 3))
        chk('Sperre 1 s gehalten -> ecoflow wartet und laeuft', z[4][1] == 0 and time.time() - t0 >= 1.0, (z[4], time.time() - t0))
        f = open(lk, 'a'); fcntl.flock(f, fcntl.LOCK_EX)
        g, z, txt = kette(L(5, {}), cp, sp, lk, t, frei, (2, 1))
        f.close()
        chk('Sperre dauerhaft -> ecoflow BELEGT, Status FEHLER', z[4][1] == 'BELEGT' and 'ecoflow belegt' in txt, z[4])
        # Gegenprobe: die Sperre der Kette sperrt flock(1) wirklich (gleiche Systemsperre)
        f = sperre(lk, 1)
        r = subprocess.run(['flock', '-w', '0.5', lk, 'true'])
        f.close()
        r2 = subprocess.run(['flock', '-w', '0.5', lk, 'true'])
        chk('flock(1) sieht die Sperre der Kette (rc 1), danach frei (rc 0)', r.returncode == 1 and r2.returncode == 0, (r.returncode, r2.returncode))
        # 6 CSV kuerzen
        p = os.path.join(t, 'gross.csv')
        open(p, 'w').write('kopf\n' + ''.join('zeile %06d\n' % i for i in range(50000)))
        chk('kuerzen: Kopf + juengste 3000', kuerzen(p, 1000, 3000) and open(p).read().splitlines()[0] == 'kopf'
            and len(open(p).read().splitlines()) == 3001 and open(p).read().splitlines()[-1] == 'zeile 049999')
        chk('kuerzen: kleine Datei bleibt', not kuerzen(cp))
        # 6b STELLER_ORT_TAKT_V1: ein Ausfuehrer laeuft nur, wenn der Rechner der Steller ist (Freigabe-Datei liegt)
        hs = os.path.join(t, 'heim_steller'); os.makedirs(os.path.join(hs, 'byd_manager')); os.makedirs(os.path.join(hs, 'ecoflow_ost_manager'))
        st_ = lambda n: stellt_rechner(n, hs)
        chk('Steller: ohne Freigabe-Dateien stellt der Rechner weder byd noch ecoflow, alle anderen Schritte immer',
            [st_(n) for n in ('zeitreihe', 'waermefelder', 'verteiler', 'byd_manager', 'ecoflow')] == [True, True, True, False, False])
        open(reihe, 'w').close()
        g, z, txt = kette(L(6, {}), cp, sp, lk, t, lambda: True, (1.5, 2), stellt=st_)
        chk('Steller: beide ausgelassen -> OK 3/3, zwei Zeilen AUSGELASSEN ohne Fehler, kein Warten auf byd (belegt) und keine Sperre',
            g and [x[1] for x in z] == [0, 0, 0, AUSGELASSEN, AUSGELASSEN] and ' OK 3/3 ' in txt and 'belegt' not in txt
            and open(reihe).read().split() == ['zeitreihe', 'waermefelder', 'verteiler'] and 'stellt die App' in z[3][3] and 'byd_manager/SCHARF_OK' in z[3][3], (z, txt))
        chk('Steller: kette_stand liest den Status mit ausgelassenen Schritten (OK, keine Fehler)', kette_stand(sp)[1] is True and kette_stand(sp)[2] == [])
        chk('Steller: kette.csv traegt die ausgelassenen Schritte', open(cp).read().count(',AUSGELASSEN,') >= 2)
        open(os.path.join(hs, 'byd_manager', 'SCHARF_OK'), 'w').close()
        open(reihe, 'w').close()
        g, z, txt = kette(L(6, {}), cp, sp, lk, t, frei, (2, 2), stellt=st_)
        chk('Steller: nur byd-Freigabe da (d2 in der App) -> byd laeuft, ecoflow ausgelassen, OK 4/4',
            g and [x[1] for x in z] == [0, 0, 0, 0, AUSGELASSEN] and ' OK 4/4 ' in txt and open(reihe).read().split()[-1] == 'byd_manager', (z, txt))
        open(os.path.join(hs, 'ecoflow_ost_manager', 'SCHARF_OK'), 'w').close()
        open(reihe, 'w').close()
        g, z, txt = kette(L(6, {}), cp, sp, lk, t, frei, (2, 2), stellt=st_)
        chk('Steller: beide Freigaben da (Rueckweg) -> alle 5 laufen wie vorher', g and [x[1] for x in z] == [0] * 5 and ' OK 5/5 ' in txt, (z, txt))
        os.remove(os.path.join(hs, 'byd_manager', 'SCHARF_OK')); os.symlink('/nirgends', os.path.join(hs, 'byd_manager', 'SCHARF_OK'))
        chk('Steller: Freigabe als toter Verweis zaehlt wie eine Datei (im Zweifel laeuft der Schritt)', st_('byd_manager') is True)
        os.remove(os.path.join(hs, 'byd_manager', 'SCHARF_OK'))
        open(reihe, 'w').close()
        g, z, txt = kette(L(6, {'verteiler': 'sys.exit(3)'}), cp, sp, lk, t, frei, (2, 2), stellt=st_)
        chk('Steller: verteiler rc 3, byd ausgelassen -> FEHLER 3/4, ecoflow laeuft trotzdem', not g and ' FEHLER 3/4 ' in txt and z[3][1] == AUSGELASSEN and z[4][1] == 0, (z, txt))
        globals()['STELLER_ORT_TAKT'] = False
        try:
            chk('Steller: Schalter aus -> wie V2.6 (jeder Schritt laeuft, auch ohne Freigabe)', st_('byd_manager') is True and st_('ecoflow') is True)
        finally:
            globals()['STELLER_ORT_TAKT'] = True
        chk('Steller: Freigabe-Tabelle = die zwei Ausfuehrer der Kette', sorted(STELLER_FREIGABE) == sorted(x[0] for x in schritte() if x[5]))
        import inspect
        chk('Steller: die drei echten Aufrufe der Kette fragen stellt_rechner', inspect.getsource(sys.modules[__name__]).count('LOCK_ECO, HOME, stellt=stellt_rechner') >= 3)   # APP_AUFTRAG_V1: ohne ')' -- zwei Aufrufe tragen dahinter den Auftrag
        def kette_mutant_s(liste):   # Mutant: laesst nie aus (= V2.6)
            return kette(liste, cp, sp, lk, t, frei, (2, 2), stellt=lambda n: True)
        os.remove(os.path.join(hs, 'ecoflow_ost_manager', 'SCHARF_OK'))
        open(reihe, 'w').close(); kette_mutant_s(L(6, {}))
        chk('Mutant (laesst nie aus) faellt durch den Fall ohne Freigaben', open(reihe).read().split()[-2:] == ['byd_manager', 'ecoflow'] and not st_('byd_manager'))
        # 7 die echten Schritte: Pfade und Umleitungen wie die alten Cron-Zeilen
        s = {x[0]: x for x in schritte('/root', '/root/wp/bin/python')}
        chk('echte Schritte: 5 in der Reihenfolge', [x[0] for x in schritte()] == ['zeitreihe', 'waermefelder', 'verteiler', 'byd_manager', 'ecoflow'])
        chk('verteiler mit -B --apply --cron, Log anhaengen', s['verteiler'][1] == ['/root/wp/bin/python', '-B', '/root/verteiler.py', '--apply', '--cron']
            and s['verteiler'][2:4] == ('/root/verteiler/cron.log', 'a'))
        chk('waermefelder -u --publish --kette, Log ueberschreiben', s['waermefelder'][1][1:] == ['-u', '/root/waermefelder.py', '--publish', '--kette'] and s['waermefelder'][3] == 'w')
        chk('byd wie Cron und Auto-Wecker (--scharf --cron -> pgrep des Weckers sieht ihn)', ' '.join(s['byd_manager'][1]).endswith('byd_manager.py --scharf --cron'))
        chk('ecoflow 15-min-Lauf ohne --live', s['ecoflow'][1][1:] == ['/root/ecoflow_ost_manager.py', '--scharf', '--cron'])
        chk('Summe der Zeitgrenzen < 10 min', sum(x[4] for x in schritte()) < 600)
        # 8 Crontab an der echten Vorlage (11.10. 14:51, 23 Zeilen)
        echt = ECHT_CRONTAB
        neu, warum = crontab_neu(echt)
        chk('Crontab: Umbau gelingt', neu is not None, warum)
        if neu:
            chk('Crontab: 23 -> 21 aktive Zeilen', zaehle_aktiv(echt) == 23 and zaehle_aktiv(neu) == 21, (zaehle_aktiv(echt), zaehle_aktiv(neu)))
            chk('Crontab: zeitreihe/waermefelder/verteiler nicht mehr direkt', not any(w in neu for w in ('~/zeitreihe.py', '~/waermefelder.py', '~/verteiler.py')))
            chk('Crontab: takt 6-59/15 genau einmal', neu.count('~/takt/takt.py --cron') == 1 and NEU_TAKT in neu.splitlines())
            chk('Crontab: Live mit flock, Puls bleibt', NEU_LIVE in neu.splitlines() and neu.count('--live') == 1)
            chk('Crontab: byd 0-59/15 und EcoFlow 1-59/15 unveraendert',
                '0-59/15 * * * *  ~/wp/bin/python ~/byd_manager.py --scharf --cron >> ~/byd_manager/cron.log 2>&1' in neu.splitlines()
                and '1-59/15 * * * * ~/wp/bin/python ~/ecoflow_ost_manager.py --scharf --cron >> ~/ecoflow_ost_manager/cron.log 2>&1' in neu.splitlines())
            chk('Crontab: uebrige 18 Zeilen byte-gleich und in Reihenfolge',
                [x for x in neu.splitlines() if x not in (NEU_TAKT, NEU_LIVE)]
                == [x for x in echt.splitlines() if ' '.join(x.split()) not in [' '.join(v.split()) for v in ALT_ZEILEN.values()]])
            chk('Crontab: zweiter Umbau verweigert', crontab_neu(neu)[0] is None)
        chk('Crontab: fehlt eine Zeile -> Abbruch', crontab_neu(echt.replace('--publish', '--publishX'))[0] is None)
        chk('Crontab: doppelte Zeile -> Abbruch', crontab_neu(echt + ALT_ZEILEN['verteiler'] + '\n')[0] is None)
        chk('Crontab: Tab statt Leerzeichen -> trotzdem erkannt', crontab_neu(echt.replace(ALT_ZEILEN['zeitreihe'], ALT_ZEILEN['zeitreihe'].replace(' ~/zeitreihe.py', '\t~/zeitreihe.py')))[0] is not None)
        # 9 ABWEICHUNG: Regel wie der Verteiler (Faelle aus dessen Selbsttest v51, Lauf :06)
        tz = dt.timezone(dt.timedelta(hours=2))
        j6 = dt.datetime(2026, 10, 11, 17, 6, tzinfo=tz); a6 = floor_q(j6); mi = lambda k: a6 + dt.timedelta(minutes=k)
        sw = lambda r, j=j6, f=1.0: startwert(r, j, f)[0]
        chk('Startwert Herdplatte 3 von 6 min 2,4 kW -> 0,4', abs(sw([(mi(-20), '400'), (mi(1), '2400'), (mi(4), '400')]) - 0.4) < 1e-9)
        chk('Startwert 4 von 6 hoch -> 0,4', abs(sw([(mi(-20), '400'), (mi(2), '2400')]) - 0.4) < 1e-9)
        chk('Startwert 5 von 6 hoch (Abend 10.10.) -> 4,0', abs(sw([(mi(-20), '400'), (mi(1), '4000')]) - 4.0) < 1e-9)
        chk('Startwert schwankend -> zweitkleinste 3,7', abs(sw([(mi(k), str(v)) for k, v in enumerate([4500, 3500, 4200, 3900, 4400, 3700])]) - 3.7) < 1e-9)
        chk('Startwert Einheit kW', abs(sw([(mi(-20), '0.4'), (mi(1), '4.0')], j6, 1000.0) - 4.0) < 1e-9)
        j12 = a6 + dt.timedelta(minutes=12)
        chk('Startwert :12 sieht nur die letzten 6 min (Last ab :06 -> 4,0)', abs(sw([(mi(-20), '400'), (mi(6), '4000')], j12) - 4.0) < 1e-9)
        chk('Startwert :12, Last ab :08 (4 von 6) -> 0,4', abs(sw([(mi(-20), '400'), (mi(8), '4000')], j12) - 0.4) < 1e-9)
        chk('Startwert nie ueber die Grenze: :02 -> zu jung', startwert([(mi(-20), '4000')], a6 + dt.timedelta(minutes=2))[0] is None)
        chk('Startwert Luecke -> keiner', startwert([(mi(5), '4000')], j6)[0] is None)
        # Entscheidung
        st9 = a6 + dt.timedelta(minutes=6); ll = {'status': 'OK: Last wie im Plan', 'plan_kw': 0.8, 'gemessen_kw': 0.9}
        e = lambda j, r, s=st9, l=ll, lt=None: abw_entscheid(j, s, l, r, lt)
        j9 = a6 + dt.timedelta(minutes=9)
        chk('Abw: Last 3,0 bei Plan 0,8 / letzt 0,9 -> AUSLOESEN', e(j9, 3.0)[0], e(j9, 3.0))
        chk('Abw: Last 1,0 -> ruhig', not e(j9, 1.0)[0])
        chk('Abw: knapp unter 0,3 ueber Plan -> ruhig', not e(j9, 1.09)[0])
        chk('Abw: bekannter Ueberschuss (letzter Lauf 2,9) -> ruhig', not e(j9, 3.0, l=dict(ll, gemessen_kw=2.9))[0])
        chk('Abw: nur nach oben (Last 0,1 bei Plan 2,0) -> ruhig', not e(j9, 0.1, l=dict(ll, plan_kw=2.0, gemessen_kw=0.1))[0])
        chk('Abw: Minute 5 im Viertel -> ruhig', not e(a6 + dt.timedelta(minutes=5), 3.0)[0])
        chk('Abw: Minute 14 darf', e(a6 + dt.timedelta(minutes=14), 3.0)[0])
        chk('Abw: Plan aus dem vorigen Viertel -> ruhig', not e(j9, 3.0, s=a6 - dt.timedelta(minutes=9))[0])
        chk('Abw: letzte Ausloesung vor 4 min -> ruhig, vor 5 min -> darf',
            not e(j9, 3.0, lt=j9.timestamp() - 240)[0] and e(j9, 3.0, lt=j9.timestamp() - 300)[0])
        chk('Abw: Plan ohne plan_kw (Viertel zu jung) -> ruhig', not e(j9, 3.0, l={'status': 'OK: Viertel erst 2 min alt'})[0])
        chk('Abw: kein Startwert -> ruhig', not e(j9, None)[0])
        # jung_plan: juengste Datei, ungekuerzter attr-Satz, plan_2999 (Selbsttest-Datei) zaehlt nicht
        pd_ = os.path.join(t, 'vt'); os.makedirs(pd_)
        json.dump({'stand': '2026-10-11T17:06+02:00', 'attr': {'last_live': ll}}, open(os.path.join(pd_, 'plan_20261011_1706.json'), 'w'))
        json.dump({'stand': '2026-10-11T16:51+02:00', 'attr': {}}, open(os.path.join(pd_, 'plan_20261011_1651.json'), 'w'))
        json.dump({'stand': '2999-12-31T23:45+01:00', 'attr': {}}, open(os.path.join(pd_, 'plan_29991231_2345.json'), 'w'))
        s9, l9 = jung_plan(pd_)
        chk('jung_plan: 17:06 mit last_live, plan_2999 uebersprungen', s9 == st9 and l9 == ll, (s9, l9))
        chk('jung_plan: leerer Ordner -> Grund', jung_plan(t + '/gibtsnicht')[0] is None)
        # von Ende zu Ende mit gestellter HA und gestellter Kette
        g0 = dict(globals())
        try:
            aufrufe = []
            globals().update(ABW_CSV=os.path.join(t, 'abw.csv'), ABW_STATUS=os.path.join(t, 'abw_status.txt'), ABW_ZUST=os.path.join(t, 'abw_z.json'),
                             LOCK_KETTE=os.path.join(t, 'k.lock'), KETTE_CSV=cp, STATUS=sp, PLAN_DIR=pd_,
                             jung_plan=lambda d=pd_: g0['jung_plan'](d),
                             lies_last=lambda j: ([(mi(-20), '400'), (mi(2), '3000')], 1.0, None),
                             kette=lambda *a_, **k_: (aufrufe.append(1) or (True, [], 'OK 5/5')))
            an1, g1 = abweichung_lauf(j9); st1 = open(ABW_STATUS).read()
            an2, g2 = abweichung_lauf(j9 + dt.timedelta(minutes=1))
            chk('E2E: :09 loest aus, Kette 1x, CSV-Zeile, Status AUSGELOEST', an1 and aufrufe == [1] and len(open(ABW_CSV).read().splitlines()) == 2
                and ' AUSGELOEST ' in st1 and 'neuer Plan 17:06' in st1, (an1, g1, st1))
            chk('E2E: :10 gesperrt (5 min)', not an2 and 'letzte Ausloesung' in g2 and aufrufe == [1], g2)
            globals()['lies_last'] = lambda j: (_ for _ in ()).throw(OSError('HA weg'))
            an3, g3 = abweichung_lauf(j9 + dt.timedelta(minutes=5))
            chk('E2E: HA weg -> ruhig mit FEHLER im Status, keine Kette', not an3 and g3.startswith('FEHLER HA') and aufrufe == [1], g3)
            f = open(LOCK_KETTE, 'a'); fcntl.flock(f, fcntl.LOCK_EX)
            globals()['lies_last'] = lambda j: ([(mi(-20), '400'), (mi(2), '3000')], 1.0, None)
            json.dump({}, open(ABW_ZUST, 'w'))
            an4, g4 = abweichung_lauf(j9 + dt.timedelta(minutes=5))
            f.close()
            chk('E2E: Kette belegt -> keine zweite Kette, Ergebnis "Kette belegt"', aufrufe == [1] and 'Kette belegt' in open(ABW_CSV).read(), open(ABW_CSV).read()[-80:])
            json.dump({}, open(ABW_ZUST, 'w'))
            an5, g5 = abweichung_lauf(a6 + dt.timedelta(minutes=5))
            chk('E2E: Minute 5 -> ruhig ohne HA-Abfrage', not an5 and g5.startswith('Minute'), g5)
        finally:
            for k_ in ('ABW_CSV', 'ABW_STATUS', 'ABW_ZUST', 'LOCK_KETTE', 'KETTE_CSV', 'STATUS', 'PLAN_DIR', 'jung_plan', 'lies_last', 'kette'):
                globals()[k_] = g0[k_]
        # EREIGNIS_V1: rein, dann von Ende zu Ende
        sek = lambda m_, s_=0: a6 + dt.timedelta(minutes=m_, seconds=s_)
        ee = lambda j, z, wp=1, s=st9, lt=None: ereignis_entscheid(j, s, wp, z, lt)
        chk('Ereignis: SG4 off um :08 nach dem Plan :06, Plan WP an -> AUSLOESEN', ee(j9, [('SG4', 'off', sek(8))])[0], ee(j9, [('SG4', 'off', sek(8))]))
        chk('Ereignis: Verdichter off um :08:30, Plan WP an -> AUSLOESEN', ee(j9, [('SG4', 'on', sek(2)), ('Verdichter', 'off', sek(8, 30))])[0])
        chk('Ereignis: SG4 on um :08, Plan WP an (so geplant) -> ruhig', not ee(j9, [('SG4', 'on', sek(8))])[0])
        chk('Ereignis: SG4 off um :05 (vor dem Plan :06) -> ruhig', not ee(j9, [('SG4', 'off', sek(5))])[0])
        chk('Ereignis: SG4 unavailable um :08 -> ruhig', not ee(j9, [('SG4', 'unavailable', sek(8))])[0])
        chk('Ereignis: Minute 5 -> ruhig, Minute 14 darf', not ee(sek(5), [('SG4', 'off', sek(4))], s=sek(3))[0] and ee(sek(14), [('SG4', 'off', sek(13))])[0])
        chk('Ereignis: letzte Ausloesung vor 4 min -> ruhig, vor 5 min -> darf', not ee(j9, [('SG4', 'off', sek(8))], lt=j9.timestamp() - 240)[0]
            and ee(j9, [('SG4', 'off', sek(8))], lt=j9.timestamp() - 300)[0])
        chk('Ereignis: Plan ohne wp_an (None) -> jeder Wechsel loest aus', ee(j9, [('SG4', 'on', sek(8))], wp=None)[0])
        chk('Ereignis: Plan aus dem vorigen Viertel -> ruhig', not ee(j9, [('SG4', 'off', sek(8))], s=a6 - dt.timedelta(minutes=9))[0])
        chk('Ereignis: Zeitstempel in der Zukunft (nach jetzt) -> ruhig', not ee(j9, [('SG4', 'off', sek(10))])[0])
        pe_ = os.path.join(t, 've'); os.makedirs(pe_)
        json.dump({'stand': st9.isoformat(timespec='minutes'), 'reihen': {'wp_an': [1, 1, 0]}, 'attr': {'last_live': ll}}, open(os.path.join(pe_, 'plan_20261011_1706.json'), 'w'))
        chk('plan_wp0: Stand und wp_an[0] aus der juengsten Plan-Datei', plan_wp0(pe_) == (st9, 1), plan_wp0(pe_))
        chk('plan_wp0: Plan ohne Reihen -> (Stand, None) = jeder Wechsel (Zweitpruefer K3), ohne Datei (None, None)', plan_wp0(pd_) == (st9, None)
            and plan_wp0(t + '/gibtsnicht') == (None, None), plan_wp0(pd_))
        chk('Ereignis: Uhrzeit im Grund in Ortszeit, auch wenn HA UTC liefert (Zweitpruefer K4)', '17:08:00' in ee(j9, [('SG4', 'off', sek(8).astimezone(dt.timezone.utc))])[1],
            ee(j9, [('SG4', 'off', sek(8).astimezone(dt.timezone.utc))]))
        g0 = dict(globals())
        try:
            aufrufe = []; ha_rufe = []
            globals().update(ABW_CSV=os.path.join(t, 'abw_e.csv'), ABW_STATUS=os.path.join(t, 'abw_e_status.txt'), ABW_ZUST=os.path.join(t, 'abw_e_z.json'),
                             LOCK_KETTE=os.path.join(t, 'ke.lock'), KETTE_CSV=cp, STATUS=sp, PLAN_DIR=pe_,
                             jung_plan=lambda d=pe_: g0['jung_plan'](d),
                             lies_last=lambda j: ([(mi(-20), '400')], 1.0, None),
                             lies_ereignisse=lambda: (ha_rufe.append(1) or ([('SG4', 'off', sek(8)), ('Verdichter', 'off', sek(8, 20))], '')),
                             kette=lambda *a_, **k_: (aufrufe.append(1) or (True, [], 'OK 5/5')))
            an1, g1 = abweichung_lauf(j9); st1 = open(ABW_STATUS).read(); c1 = open(ABW_CSV).read()
            an2, g2 = abweichung_lauf(j9 + dt.timedelta(minutes=1))
            chk('E2E Ereignis: Last ruhig, SG4 off gegen den Plan -> Kette 1x, CSV-Zeile ohne Last, Status AUSGELOEST Ereignis', an1 and aufrufe == [1]
                and g1.startswith('Ereignis: SG4 off') and ' AUSGELOEST Ereignis' in st1 and len(c1.splitlines()) == 2 and c1.splitlines()[1].split(',')[1] == '0.4', (an1, g1, c1))
            chk('E2E Ereignis: eine Minute spaeter gesperrt (5 min), keine zweite Kette', not an2 and aufrufe == [1], g2)
            json.dump({}, open(ABW_ZUST, 'w')); n0 = len(ha_rufe)
            an3, g3 = abweichung_lauf(sek(5))
            chk('E2E Ereignis: Minute 5 -> ruhig ohne HA-Abfrage fuer das Ereignis', not an3 and len(ha_rufe) == n0 and aufrufe == [1], g3)
            globals()['lies_ereignisse'] = lambda: (_ for _ in ()).throw(OSError('HA weg'))
            an4, g4 = abweichung_lauf(j9)
            chk('E2E Ereignis: HA weg beim Ereignis -> ruhig, keine Kette, FEHLER im Status (Zweitpruefer M1)', not an4 and aufrufe == [1]
                and g4.startswith('FEHLER Ereignis nicht lesbar: OSError') and ' ruhig FEHLER Ereignis' in open(ABW_STATUS).read(), g4)
            globals()['lies_ereignisse'] = lambda: ([('SG4', 'on', sek(2))], 'binary_sensor.x: HTTP 404')
            json.dump({}, open(ABW_ZUST, 'w'))
            an4b, g4b = abweichung_lauf(j9)
            chk('E2E Ereignis: eine Entity 404, die andere ohne Ereignis -> ruhig, FEHLER mit dem Namen', not an4b and 'HTTP 404' in g4b and g4b.startswith('FEHLER'), g4b)
            globals()['lies_ereignisse'] = lambda: ([('SG4', 'off', sek(8))], 'binary_sensor.x: HTTP 404')
            json.dump({}, open(ABW_ZUST, 'w'))
            an4c, g4c = abweichung_lauf(j9)
            chk('E2E Ereignis: eine Entity 404, die andere mit Ereignis -> Kette (die lesbare traegt)', an4c and aufrufe == [1, 1] and g4c.startswith('Ereignis: SG4 off'), g4c)
            globals()['lies_ereignisse'] = lambda: ([('SG4', 'off', sek(8))], '')
            globals()['lies_last'] = lambda j: (_ for _ in ()).throw(OSError('HA-History weg'))
            json.dump({}, open(ABW_ZUST, 'w'))
            an6, g6 = abweichung_lauf(j9 + dt.timedelta(minutes=2)); c6 = open(ABW_CSV).read().splitlines()[-1]
            chk('E2E Ereignis: Last nicht lesbar, Ereignis lesbar -> Kette, CSV-Zeile mit leerer Last (wirft nicht)', an6 and aufrufe == [1, 1, 1]
                and c6.split(',')[1] == '', (g6, c6))
            globals()['lies_last'] = lambda j: ([(mi(-20), '400')], 1.0, None)
            globals()['EREIGNIS'] = False
            json.dump({}, open(ABW_ZUST, 'w'))
            an5, g5 = abweichung_lauf(j9)
            chk('E2E Ereignis: Schalter aus -> ruhig wie V2.4', not an5 and aufrufe == [1, 1, 1] and g5.startswith('Last'), g5)
        finally:
            for k_ in ('ABW_CSV', 'ABW_STATUS', 'ABW_ZUST', 'LOCK_KETTE', 'KETTE_CSV', 'STATUS', 'PLAN_DIR', 'jung_plan', 'lies_last', 'lies_ereignisse', 'kette', 'EREIGNIS'):
                globals()[k_] = g0[k_]
        chk('EREIGNIS in der Datei an, zwei Eingaenge (SG4, Verdichter)', EREIGNIS is True and [k_ for k_, e_ in (('SG4', 'switch.test_sg4'), ('Verdichter', 'binary_sensor.test_verdichter'))] == ['SG4', 'Verdichter'])
        # KETTE_NACHHOLEN_V1 (e3412b): die reine Regel
        kz = lambda m_, s_=0: a6 + dt.timedelta(minutes=m_, seconds=s_)
        st_f = (kz(6, 2), False, ['zeitreihe rc=1', 'waermefelder rc=1', 'verteiler rc=1'], kz(6, 5.6))
        ne = lambda j, s=st_f, z=None, ps=None: nachhol_entscheid(j, s, z or {}, ps)
        q6 = a6.isoformat()
        chk('Nachholen: Kette :06 FEHLER bei zeitreihe/verteiler, Minute 7 -> ja', ne(kz(7))[0], ne(kz(7)))
        chk('Nachholen: Minute 14 ja, Minute 5 und 15 nein', ne(kz(14))[0] and not ne(kz(5))[0] and not ne(kz(15))[0])
        chk('Nachholen: Kette OK -> nein', not ne(kz(8), (kz(6, 2), True, [], kz(6, 9)))[0])
        chk('Nachholen: nur waermefelder rc=1 bzw. byd/ecoflow belegt -> nein', not ne(kz(8), (kz(6, 2), False, ['waermefelder rc=1'], kz(6, 9)))[0]
            and not ne(kz(8), (kz(6, 2), False, ['byd_manager belegt', 'ecoflow belegt'], kz(6, 9)))[0])
        chk('Nachholen: verteiler rc=TIMEOUT -> ja, zeitreihe allein -> ja', ne(kz(8), (kz(6, 2), False, ['verteiler rc=TIMEOUT'], kz(7, 40)))[0]
            and ne(kz(8), (kz(6, 2), False, ['zeitreihe rc=1'], kz(6, 9)))[0])
        chk('Nachholen: Kettenlauf aus dem vorigen Viertel -> nein', not ne(kz(8), (kz(-9), False, ['verteiler rc=1'], kz(-9, 9)))[0])
        chk('Nachholen: Status nicht lesbar -> nein', not ne(kz(8), (None, None, [], None))[0])
        chk('Nachholen: Plan nach der gescheiterten Kette (:08, rest_wiederkehr) -> nein; Plan derselben Minute :06 oder von :51 -> ja',
            not ne(kz(9), ps=kz(8))[0] and ne(kz(9), ps=kz(6))[0] and ne(kz(9), ps=kz(-9))[0], (ne(kz(9), ps=kz(8)), ne(kz(9), ps=kz(6))))
        chk('Nachholen: zwei Versuche in diesem Viertel -> nein; zwei im vorigen -> ja', not ne(kz(12), z={'nachhol': {'q': q6, 'n': 2, 'ts': kz(7).timestamp()}})[0]
            and ne(kz(12), z={'nachhol': {'q': (a6 - dt.timedelta(minutes=15)).isoformat(), 'n': 2, 'ts': kz(-5).timestamp()}})[0])
        chk('Nachholen: zweiter Versuch 2 min nach dem ersten -> nein, nach 3 min -> ja', not ne(kz(9), z={'nachhol': {'q': q6, 'n': 1, 'ts': kz(7).timestamp()}})[0]
            and ne(kz(10), z={'nachhol': {'q': q6, 'n': 1, 'ts': kz(7).timestamp()}})[0])
        chk('Nachholen: Bremse nach gescheitertem Nachlauf -> nein', not ne(kz(8), z={'nachhol_bremse': kz(7).isoformat()})[0])
        chk('Nachholen: NACH_EINGAENGE = vier Rollen (ROLLEN_NACH_V1), zwei Versuche, 180 s', NACH_EINGAENGE == ('preis.tibber', 'aus.kaelte_voraus', 'aus.zeitreihe_plan_48h', 'aus.modell')
            and NACH_VERSUCHE == 2 and NACH_ABSTAND_S == 180)
        # kette_stand: die echte Zeile vom 01.12. und das Format, das kette() schreibt
        p_ = os.path.join(t, 'ks.txt')
        open(p_, 'w').write('2026-12-01T13:21:02+01:00 FEHLER 2/5 3.6 s . zeitreihe rc=1 . waermefelder rc=1 . verteiler rc=1\n')
        ks = kette_stand(p_); t01 = iso_t('2026-12-01T13:21:02+01:00')
        chk('kette_stand: Zeile 01.12. 13:21 -> FEHLER mit drei rc, Ende 13:21:05.6', ks == (t01, False, ['zeitreihe rc=1', 'waermefelder rc=1', 'verteiler rc=1'],
                                                                                         t01 + dt.timedelta(seconds=3.6)), ks)
        chk('Nachholen: Fall 01.12. -> 13:22 ja (Plan 13:06), mit Plan 13:24 aus rest_wiederkehr nein, 13:37 nein',
            nachhol_entscheid(iso_t('2026-12-01T13:22:00+01:00'), ks, {}, iso_t('2026-12-01T13:06+01:00'))[0]
            and not nachhol_entscheid(iso_t('2026-12-01T13:25:00+01:00'), ks, {}, iso_t('2026-12-01T13:24+01:00'))[0]
            and not nachhol_entscheid(iso_t('2026-12-01T13:37:00+01:00'), ks, {})[0])
        kette(L(9, {'verteiler': 'sys.exit(1)'}), cp, p_, lk, t, frei, (2, 2)); ks2 = kette_stand(p_)
        chk('kette_stand liest, was kette() schreibt (verteiler rc=1, Ende >= Start)', ks2[1] is False and ks2[2] == ['verteiler rc=1'] and ks2[0] is not None
            and ks2[3] >= ks2[0], ks2)
        kette(L(9, {}), cp, p_, lk, t, frei, (2, 2)); ks3 = kette_stand(p_)
        chk('kette_stand: OK-Zeile', ks3[1] is True and ks3[2] == [], ks3)
        open(p_, 'w').write('kaputt\n')
        chk('kette_stand: fehlende oder kaputte Datei -> (None, None, [], None)', kette_stand(t + '/gibtsnicht') == (None, None, [], None)
            and kette_stand(p_) == (None, None, [], None))
        # KETTE_NACHHOLEN_V1 von Ende zu Ende: gestellte HA (/api/config, Eingaenge), gestellte Kette, echte Sperre
        import io, contextlib, urllib.error
        g0 = dict(globals())
        try:
            aufrufe = []; ha_rufe = []; ha_ = {'st': None, 'fehlt': set()}; kz_ = {'j': None, 'ok': False, 'wirf': False}; gesperrt = []; vorab = []
            pn_ = os.path.join(t, 'vn'); os.makedirs(pn_)
            json.dump({'stand': kz(-9).isoformat(timespec='minutes'), 'attr': {'last_live': ll}}, open(os.path.join(pn_, 'plan_20261011_1651.json'), 'w'))
            kst = os.path.join(t, 'kn_status.txt'); klk = os.path.join(t, 'kn.lock')
            def ha_get_(url, tok, pfad):
                ha_rufe.append(pfad)
                if ha_['st'] is None:
                    raise OSError('Connection refused')
                if pfad == '/api/config':
                    return {'state': ha_['st'], 'version': '2026.11.2'}
                if pfad.split('/')[-1] in ha_['fehlt']:
                    raise urllib.error.HTTPError(url + pfad, 404, 'Not Found', None, None)
                return {'state': 'ok'}
            def kette_(*a_, **k_):
                aufrufe.append(kz_['j'])
                try:   # der Merker steht schon VOR der Kette in der Datei
                    vorab.append((json.load(open(ABW_ZUST)).get('nachhol') or {}).get('n'))
                except Exception:
                    vorab.append(None)
                f_ = open(klk, 'a')
                try:   # die Kette laeuft unter kette.lock
                    fcntl.flock(f_, fcntl.LOCK_EX | fcntl.LOCK_NB); gesperrt.append(False)
                except BlockingIOError:
                    gesperrt.append(True)
                f_.close()
                if kz_['wirf']:
                    raise OSError('Platte voll')
                schreib(kz_['j'], kz_['ok'])
                return kz_['ok'], [], ('OK 5/5' if kz_['ok'] else 'FEHLER 4/5 . verteiler rc=1')
            def schreib(j, ok_, rest=' . verteiler rc=1'):
                open(kst, 'w').write('%s %s %s 9.0 s%s\n' % (j.isoformat(timespec='seconds'), 'OK' if ok_ else 'FEHLER', '5/5' if ok_ else '4/5', '' if ok_ else rest))
            globals().update(ABW_CSV=os.path.join(t, 'abw_n.csv'), ABW_STATUS=os.path.join(t, 'abw_n_status.txt'), ABW_ZUST=os.path.join(t, 'abw_n_z.json'),
                             LOCK_KETTE=klk, KETTE_CSV=cp, STATUS=kst, PLAN_DIR=pn_, jung_plan=lambda d=pn_: g0['jung_plan'](d),
                             lies_last=lambda j: ([(mi(-20), '400')], 1.0, None), lies_ereignisse=lambda: ([], ''),
                             ha_env=lambda: ('http://attrappe', 'x'), ha_get=ha_get_, kette=kette_,
                             _rolle=lambda s_: 'sensor.test_' + s_.replace('.', '_'))   # ROLLEN_NACH_V1: Rollen ohne Standort
            def lauf_(j):
                b_ = io.StringIO()
                with contextlib.redirect_stdout(b_):
                    an_, g_ = abweichung_lauf(j)
                return an_, g_, b_.getvalue(), open(ABW_STATUS).read(), json.load(open(ABW_ZUST))
            schreib(kz(6, 2), False, ' . zeitreihe rc=1 . waermefelder rc=1 . verteiler rc=1')
            r0 = lauf_(kz(7))
            chk('E2E Nachholen: HA tot -> keine Kette, kein Versuch, Status "Nachholen wartet: HA"', aufrufe == [] and ha_rufe == ['/api/config']
                and 'Nachholen wartet: HA: OSError' in r0[3] and 'nachhol' not in r0[4] and r0[2] == '', r0)
            ha_['st'] = 'STARTING'; r1 = lauf_(kz(8))
            chk('E2E Nachholen: HA antwortet 200, aber STARTING -> keine Kette, kein Versuch', aufrufe == [] and 'wartet: HA STARTING' in r1[3] and 'nachhol' not in r1[4], r1)
            ha_['st'] = 'RUNNING'; ha_['fehlt'] = {'sensor.test_preis_tibber', 'sensor.test_aus_modell'}; r1b = lauf_(kz(8))
            chk('E2E Nachholen: RUNNING, aber tibber_preise und modell 404 (01.12. bis 13:24) -> keine Kette, kein Versuch, beide im Status',
                aufrufe == [] and 'Eingang fehlt: sensor.test_preis_tibber (404), sensor.test_aus_modell (404)' in r1b[3] and 'nachhol' not in r1b[4]
                and all(('/api/states/' + _rolle(e_)) in ha_rufe for e_ in NACH_EINGAENGE), r1b)
            ha_['fehlt'] = set()
            f = open(klk, 'a'); fcntl.flock(f, fcntl.LOCK_EX)
            r2 = lauf_(kz(9)); f.close()
            chk('E2E Nachholen: Sperre belegt -> keine Kette, kein Versuch (naechste Minute)', aufrufe == [] and 'wartet: Kette belegt' in r2[3] and 'nachhol' not in r2[4], r2)
            kz_['j'] = kz(10); r3 = lauf_(kz(10))
            chk('E2E Nachholen: alles da -> Kette 1x unter kette.lock, Merker VOR der Kette in der Datei, Zeile im Log, Status NACHGEHOLT',
                aufrufe == [kz(10)] and gesperrt == [True] and vorab == [1]
                and r3[2].count('Kette nachgeholt (Versuch 1): Kette 17:06:02 gescheitert (zeitreihe rc=1, verteiler rc=1)') == 1
                and len(r3[2].splitlines()) == 1 and ' NACHGEHOLT Kette nachgeholt' in r3[3] and (r3[4].get('nachhol') or {}).get('q') == q6
                and r3[4]['nachhol'].get('n') == 1, (r3, vorab))
            chk('E2E Nachholen: erster Nachlauf gescheitert -> noch keine Bremse; Abweichung unberuehrt (kein letzt_ts, keine abweichung.csv)',
                'nachhol_bremse' not in r3[4] and 'letzt_ts' not in r3[4] and not os.path.exists(ABW_CSV), r3[4])
            n_ha = len(ha_rufe); r4 = lauf_(kz(11))
            chk('E2E Nachholen: eine Minute spaeter -> kein zweiter Versuch (3 min Abstand), keine HA-Frage', aufrufe == [kz(10)] and len(ha_rufe) == n_ha
                and 'fruehestens 180 s' in r4[3] and r4[2] == '', r4)
            kz_['j'] = kz(13); r4b = lauf_(kz(13))
            chk('E2E Nachholen: :13 zweiter Versuch, gescheitert -> Bremse', aufrufe == [kz(10), kz(13)] and vorab == [1, 2] and r4b[4]['nachhol'].get('n') == 2
                and bool(r4b[4].get('nachhol_bremse')) and 'Versuch 2' in r4b[2], r4b)
            n_ha = len(ha_rufe); r4c = lauf_(kz(14))
            chk('E2E Nachholen: :14 -> kein dritter Versuch, keine HA-Frage', aufrufe == [kz(10), kz(13)] and len(ha_rufe) == n_ha
                and 'schon 2-mal nachgeholt' in r4c[3], r4c)
            schreib(kz(21, 2), False); r5 = lauf_(kz(22))
            chk('E2E Nachholen: naechstes Viertel wieder FEHLER, Bremse -> kein Lauf, keine HA-Frage', aufrufe == [kz(10), kz(13)] and len(ha_rufe) == n_ha
                and 'gebremst' in r5[3], r5)
            schreib(kz(36, 2), True); r6 = lauf_(kz(37))
            chk('E2E Nachholen: Kette OK -> Bremse los, kein Lauf, keine HA-Frage, Status ohne Nachholen-Text', aufrufe == [kz(10), kz(13)] and len(ha_rufe) == n_ha
                and 'nachhol_bremse' not in r6[4] and 'Nachholen' not in r6[3], r6)
            schreib(kz(37, 30), False); kz_['j'] = kz(38); kz_['ok'] = True; r7 = lauf_(kz(38))
            chk('E2E Nachholen: Abweichungs-Kette :37 gescheitert, Bremse los -> Nachlauf :38 OK, keine Bremse', aufrufe == [kz(10), kz(13), kz(38)]
                and 'nachhol_bremse' not in r7[4] and r7[4]['nachhol'] == {'q': kz(30).isoformat(), 'n': 1, 'ts': kz(38).timestamp()} and 'Kette nachgeholt' in r7[2], r7)
            schreib(kz(51, 30), False); pj_ = os.path.join(pn_, 'plan_20261011_1753.json')
            json.dump({'stand': kz(53).isoformat(timespec='minutes'), 'attr': {'last_live': ll}}, open(pj_, 'w')); n_ha = len(ha_rufe); r7b = lauf_(kz(54))
            os.remove(pj_)
            chk('E2E Nachholen: Plan 17:53 juenger als die gescheiterte Kette 17:51 (rest_wiederkehr) -> kein Lauf, keine HA-Frage',
                aufrufe == [kz(10), kz(13), kz(38)] and len(ha_rufe) == n_ha and 'Plan 17:53 ist juenger' in r7b[3], r7b)
            schreib(kz(66, 2), True); r8 = lauf_(kz(67))
            chk('E2E Nachholen: guter Tag (Kette OK) -> keine HA-Frage, kein Text, zust ohne nachhol_fehler', len(ha_rufe) == n_ha and aufrufe == [kz(10), kz(13), kz(38)]
                and 'Nachholen' not in r8[3] and 'nachhol_fehler' not in r8[4], r8)
            schreib(kz(81, 2), False, ' . waermefelder rc=1'); r8b = lauf_(kz(82))
            chk('E2E Nachholen: Kette nur an waermefelder gescheitert -> kein Lauf, keine HA-Frage, Status ohne Nachholen-Text', len(ha_rufe) == n_ha
                and aufrufe == [kz(10), kz(13), kz(38)] and 'Nachholen' not in r8b[3], r8b)
            schreib(kz(96, 2), False); globals()['NACHHOLEN'] = False; r9 = lauf_(kz(97))
            chk('E2E Nachholen: Schalter aus -> kein Lauf, keine HA-Frage (wie V2.5)', len(ha_rufe) == n_ha and aufrufe == [kz(10), kz(13), kz(38)] and 'Nachholen' not in r9[3], r9)
            globals()['NACHHOLEN'] = True; kz_['wirf'] = True; kz_['j'] = kz(98); r10 = lauf_(kz(98))
            chk('E2E Nachholen: Ausnahme im Nachlauf -> abweichung_lauf wirft nicht, FEHLER im Log und im Status, Merker dieses Viertels gesetzt',
                'Nachholen FEHLER OSError' in r10[2] and 'Nachholen FEHLER OSError' in r10[3] and r10[4].get('nachhol_fehler')
                and (r10[4].get('nachhol') or {}).get('q') == kz(90).isoformat() and r10[4]['nachhol'].get('n') == 1 and 'nachhol_bremse' not in r10[4], r10)
            kz_['j'] = kz(101); r11 = lauf_(kz(101))
            chk('E2E Nachholen: zweite Ausnahme 3 min spaeter -> Bremse auch ohne Rueckkehr der Kette; im Log nicht noch einmal', r11[2] == ''
                and 'Nachholen FEHLER OSError' in r11[3] and r11[4]['nachhol'].get('n') == 2 and bool(r11[4].get('nachhol_bremse')), r11)
        finally:
            for k_ in ('ABW_CSV', 'ABW_STATUS', 'ABW_ZUST', 'LOCK_KETTE', 'KETTE_CSV', 'STATUS', 'PLAN_DIR', 'jung_plan', 'lies_last', 'lies_ereignisse',
                       'ha_env', 'ha_get', 'kette', 'NACHHOLEN', '_rolle'):
                globals()[k_] = g0[k_]
        chk('NACHHOLEN in der Datei an, Schritte zeitreihe und verteiler', NACHHOLEN is True and NACH_SCHRITTE == ('zeitreihe', 'verteiler')
            and all(x in [s_[0] for s_ in schritte()] for x in NACH_SCHRITTE))
        # Mutant: ohne "neu seit dem letzten Lauf" loest ein bekannter Ueberschuss alle 5 min neu aus
        mut = lambda r, l: r - float(l['plan_kw']) >= ABW_SCHWELLE_KW
        chk('Mutant ohne letzt-Pruefung loest beim bekannten Ueberschuss aus (unsere Regel nicht)', mut(3.0, dict(ll, gemessen_kw=2.9)) and not e(j9, 3.0, l=dict(ll, gemessen_kw=2.9))[0])
        # Crontab Teil 2
        n1, _ = crontab_neu(ECHT_CRONTAB); n2, w2 = crontab_abw(n1)
        chk('Crontab Teil 2: 21 -> 22, Abweichung direkt hinter takt', n2 is not None and zaehle_aktiv(n2) == 22
            and n2.splitlines()[n2.splitlines().index(NEU_TAKT) + 1] == NEU_ABW, w2)
        chk('Crontab Teil 2: zweimal verweigert, ohne takt-Zeile verweigert', crontab_abw(n2)[0] is None and crontab_abw(ECHT_CRONTAB)[0] is None)
        chk('Crontab Teil 2: Cron-Minuten = ABW_MINUTEN', sorted({m % 15 for p in ABW_CRON.split(',') for m in range(int(p.split('-')[0]), int(p.split('-')[1]) + 1)}) == list(ABW_MINUTEN))
        # Mutant: ohne Ausfuehrer-Fortsetzung (Abbruch beim ersten Fehler) muss Fall 2 beissen
        def kette_mutant(liste):
            for name, argv, log, modus, tmo, ausf in liste:
                rc, d = ein_schritt(argv, log, modus, tmo, t)
                if rc != 0:
                    return False
            return True
        open(reihe, 'w').close()
        kette_mutant(L(2, {'verteiler': 'sys.exit(3)'}))
        chk('Mutant (Abbruch beim ersten Fehler) faellt durch Fall 2', 'byd_manager' not in open(reihe).read().split())
        # APP_AUFTRAG_V1 (V2.8, e5512a): nur mit ES_IN_APP=1 -- kette() startet keinen Prozess, legt den Auftrag an die App ab; --cron verweigert
        import re, io, contextlib
        ap_ = os.path.join(t, 'app'); os.makedirs(ap_); fuenf = ['zeitreihe', 'waermefelder', 'verteiler', 'byd_manager', 'ecoflow']
        open(sp, 'w').write('2026-10-11T17:06:02+02:00 FEHLER 4/5 9.0 s . verteiler rc=1\n')
        g0 = dict(globals())
        try:
            globals()['KETTE_AUFTRAG'] = ka = os.path.join(ap_, 'kette_auftrag.json')
            os.environ['ES_IN_APP'] = '0'; open(reihe, 'w').close()
            g_, z_, txt_ = kette(L(10, {}), cp, sp, lk, t, frei, (2, 2), auftrag=('abweichung', 'x'))
            chk('App: ES_IN_APP=0 -> wie V2.7 (alle 5 laufen, Status geschrieben, kein Auftrag)', g_ and open(reihe).read().split() == fuenf and ' OK 5/5 ' in open(sp).read()
                and not os.path.exists(ka), (z_, txt_))
            os.environ['ES_IN_APP'] = '1'; c0, s0 = open(cp).read(), open(sp).read(); open(reihe, 'w').close(); t0_ = time.time()
            g1, z1, txt1 = kette(L(10, {}), cp, sp, lk, t, frei, (2, 2), stellt=lambda n: True, auftrag=('abweichung', 'Last 3,0 kW ' + 'x' * 400))
            a1 = json.loads(open(ka).read())
            chk('App: kette() startet keinen Prozess, schreibt weder kette.csv noch kette_status.txt und gilt als gelaufen', g1 and open(reihe).read() == ''
                and open(cp).read() == c0 and open(sp).read() == s0 and z1 == [('auftrag', 'AUFTRAG', 0.0, 'abweichung')]
                and txt1.startswith('Auftrag an die App (abweichung): Last 3,0 kW'), (g1, z1, txt1))
            chk('App: Auftrag = genau fassung/um/art/grund, KETTE_AUFTRAG_V1, art abweichung, grund 300 Zeichen, um jetzt mit Versatz, atomar, < 4096 B',
                list(a1) == ['fassung', 'um', 'art', 'grund'] and a1['fassung'] == 'KETTE_AUFTRAG_V1' and a1['art'] == 'abweichung' and len(a1['grund']) == 300
                and a1['grund'].startswith('Last 3,0 kW') and iso_t(a1['um']).utcoffset() is not None and '+' in a1['um'][10:] + '+' and abs(iso_t(a1['um']).timestamp() - t0_) < 60
                and not os.path.exists(ka + '.neu') and open(ka).read().endswith('}\n') and os.path.getsize(ka) < 4096, a1)
            os.remove(ka)
            g2, z2, txt2 = kette(L(10, {}), cp, sp, lk, t, frei, (2, 2))
            chk('App: kette() ohne Auftrag -> kein Prozess, kein Auftrag, FEHLER', not g2 and z2 == [] and txt2.startswith('FEHLER') and open(reihe).read() == ''
                and not os.path.exists(ka), txt2)
            # von Ende zu Ende: Abweichung (Last) in der App -- die echte kette(), gestellte Schritte, gestellte HA
            ast_ = os.path.join(ap_, 'kette_status.txt')
            globals().update(ABW_CSV=os.path.join(ap_, 'abw.csv'), ABW_STATUS=os.path.join(ap_, 'abw_status.txt'), ABW_ZUST=os.path.join(ap_, 'abw_z.json'),
                             LOCK_KETTE=os.path.join(ap_, 'k.lock'), KETTE_CSV=os.path.join(ap_, 'kette.csv'), STATUS=ast_, PLAN_DIR=pd_,
                             jung_plan=lambda d=pd_: g0['jung_plan'](d), lies_last=lambda j: ([(mi(-20), '400'), (mi(2), '3000')], 1.0, None),
                             lies_ereignisse=lambda: ([], ''), schritte=lambda h=HOME, py=PY: L(10, {}),
                             ha_env=lambda: ('http://attrappe', 'x'), ha_get=lambda u_, k_, p_: ({'state': 'RUNNING'} if p_ == '/api/config' else {'state': 'ok'}))
            open(reihe, 'w').close()
            an_, gr_ = abweichung_lauf(j9); a2 = json.loads(open(ka).read()); c2 = list(csv.reader(open(ABW_CSV)))
            chk('App E2E Abweichung: loest aus wie V2.7, kein Prozess, Auftrag abweichung mit dem Grund, abweichung.csv Ergebnis "Auftrag an die App", kein kette.csv/Status',
                an_ and gr_.startswith('Last 3.00 kW') and open(reihe).read() == '' and a2['art'] == 'abweichung' and a2['grund'] == gr_ and c2[-1][-1] == 'Auftrag an die App'
                and ' AUSGELOEST Last' in open(ABW_STATUS).read() and open(ABW_STATUS).read().rstrip().endswith(' . Auftrag an die App')
                and not os.path.exists(KETTE_CSV) and not os.path.exists(ast_), (an_, gr_, c2[-1], open(ABW_STATUS).read()))
            # von Ende zu Ende: Nachholen in der App -- die App schreibt kette_status.txt im Format von kette()
            os.remove(ka); json.dump({}, open(ABW_ZUST, 'w')); globals()['lies_last'] = lambda j: ([(mi(-20), '400')], 1.0, None)
            def app_status(j, ok_):
                open(ast_, 'w').write('%s %s %s 9.0 s%s\n' % (j.isoformat(timespec='seconds'), 'OK' if ok_ else 'FEHLER', '5/5' if ok_ else '4/5', '' if ok_ else ' . verteiler rc=1'))
            def lauf_(j):
                b_ = io.StringIO()
                with contextlib.redirect_stdout(b_):
                    an__, g__ = abweichung_lauf(j)
                return an__, g__, b_.getvalue(), open(ABW_STATUS).read(), json.load(open(ABW_ZUST))
            app_status(kz(6, 2), False); r1 = lauf_(kz(10)); a3 = json.loads(open(ka).read())
            chk('App E2E Nachholen: Kette der App :06 gescheitert -> Auftrag nachholen (Versuch 1) mit dem Grund, kein Prozess, Merker n 1, Status NACHGEHOLT',
                a3['art'] == 'nachholen' and a3['grund'] == 'Kette 17:06:02 gescheitert (verteiler rc=1)' and open(reihe).read() == '' and r1[4]['nachhol']['n'] == 1
                and ' NACHGEHOLT Kette nachgeholt (Versuch 1)' in r1[3] and 'Auftrag an die App (nachholen)' in r1[3] and r1[2].count('Kette nachgeholt') == 1, (a3, r1))
            app_status(kz(10, 55), False); os.remove(ka); r2 = lauf_(kz(13)); a4 = json.loads(open(ka).read()) if os.path.exists(ka) else None
            app_status(kz(13, 55), False); os.remove(ka); r3 = lauf_(kz(14))
            chk('App E2E Nachholen: zweiter Auftrag :13, dessen Kette scheitert -> :14 Bremse gesetzt, kein dritter Auftrag (wie V2.7 nach dem zweiten Nachlauf)',
                a4 is not None and a4['art'] == 'nachholen' and r2[4]['nachhol']['n'] == 2 and 'nachhol_bremse' not in r2[4] and bool(r3[4].get('nachhol_bremse'))
                and not os.path.exists(ka), (r2[4], r3[4], r3[3]))
            app_status(kz(21, 2), False); r4 = lauf_(kz(22)); app_status(kz(36, 2), True); r5 = lauf_(kz(37))
            chk('App E2E Nachholen: gebremst im naechsten Viertel (kein Auftrag), eine OK-Zeile der App loest die Bremse', not os.path.exists(ka) and 'gebremst' in r4[3]
                and 'nachhol_bremse' not in r5[4], (r4[3], r5[4]))
            zg_ = {'nachhol': {'q': kz(0).isoformat(), 'n': 2, 'ts': kz(13).timestamp()}}; app_status(kz(21, 2), False)
            with contextlib.redirect_stdout(io.StringIO()):
                nh_g = nachholen(kz(22), zg_)
            chk('App Gegenprobe Bremse: zwei Auftraege im vorigen Viertel, gescheitert ist erst die Kette DIESES Viertels -> keine Bremse, Auftrag',
                nh_g[0] and 'nachhol_bremse' not in zg_ and json.loads(open(ka).read())['art'] == 'nachholen', (nh_g, zg_))
            os.remove(ka); zg2 = {'nachhol': {'q': kz(15).isoformat(), 'n': 2, 'ts': kz(18).timestamp()}}; app_status(kz(16, 2), False)
            with contextlib.redirect_stdout(io.StringIO()):
                nachholen(kz(19), zg2)
            chk('App Gegenprobe Bremse (Zweitpruefer e5512a SOLL 2): der zweite Auftrag liegt, die App ist ihre Kette noch nicht gefahren (Status aelter als der Auftrag) -> keine Bremse',
                'nachhol_bremse' not in zg2, zg2)
        finally:
            for k_ in ('KETTE_AUFTRAG', 'ABW_CSV', 'ABW_STATUS', 'ABW_ZUST', 'LOCK_KETTE', 'KETTE_CSV', 'STATUS', 'PLAN_DIR', 'jung_plan', 'lies_last', 'lies_ereignisse',
                       'schritte', 'ha_env', 'ha_get'):
                globals()[k_] = g0[k_]
            os.environ.pop('ES_IN_APP', None)
        hh_ = os.path.join(t, 'heim_app'); os.makedirs(hh_)
        rc_ = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), '--cron'], capture_output=True, text=True, timeout=60, cwd=hh_,
                             env={'PATH': os.environ.get('PATH', ''), 'HOME': hh_, 'ES_IN_APP': '1', 'LANG': 'C.UTF-8'})
        chk('App: --cron mit ES_IN_APP=1 -> rc 2, eine Zeile "in der App startet start.py die Kette", nichts angelegt', rc_.returncode == 2
            and 'in der App startet start.py die Kette' in rc_.stdout and len(rc_.stdout.splitlines()) == 1 and os.listdir(hh_) == [], (rc_.returncode, rc_.stdout, rc_.stderr[-200:], os.listdir(hh_)))
        kette(L(11, {'verteiler': 'sys.exit(1)'}), cp, sp, lk, t, frei, (2, 2), stellt=lambda n: n != 'ecoflow'); z1_ = open(sp).read()
        kette(L(11, {}), cp, sp, lk, t, lambda: True, (1.5, 2)); z2_ = open(sp).read()
        bsp_ = [x_.split("Beispiel: '", 1)[1].rstrip().rstrip("'") for x_ in open(os.path.abspath(__file__)).read().splitlines() if x_.startswith('#     ') and "Beispiel: '" in x_]
        chk('Format kette_status.txt: was kette() schreibt (Fehler, ausgelassen, belegt) und das Beispiel im Kopf passen auf KETTE_STATUS_RE und kette_stand liest sie',
            all(re.match(KETTE_STATUS_RE, x_.rstrip('\n')) for x_ in (z1_, z2_) + tuple(bsp_)) and len(bsp_) == 1 and z1_.endswith('\n') and len(z1_.splitlines()) == 1
            and ' FEHLER 3/4 ' in z1_ and z1_.rstrip().endswith(' . verteiler rc=1') and 'byd_manager belegt' in z2_
            and kette_stand(sp)[1] is False and not re.match(KETTE_STATUS_RE, '2026-10-11T17:06:02+02:00 KAPUTT 4/5 9.0 s'), (z1_, z2_, bsp_))
    finally:
        shutil.rmtree(t, ignore_errors=True)
        if _app0 is not None:   # APP_AUFTRAG_V1: die Umgebung des Aufrufers zurueck
            os.environ['ES_IN_APP'] = _app0
    print('SELFTEST %s %s' % (VERSION, 'BESTANDEN' if ok else 'FEHLGESCHLAGEN'))
    return ok


ECHT_CRONTAB = r'''*/5 * * * * /root/wp/bin/python /root/poll_guard.py >> /root/poll_guard.log 2>&1; echo $? > ~/puls/poll_guard
15 6 * * * . ~/.wp_env; ~/wp/bin/python ~/byd_fronius_poll.py --apply >> ~/byd_poll.log 2>&1; echo $? > ~/puls/byd_fronius_poll
7 * * * * . $HOME/.wp_env && $HOME/wp/bin/python $HOME/tibber_peak_poll.py --apply >> $HOME/tibber_peak_poll.log 2>&1; echo $? > ~/puls/tibber_peak_poll
* * * * * . $HOME/.wp_env && $HOME/wp/bin/python $HOME/analyse/formel_log.py >> $HOME/formel_log.out 2>&1; echo $? > ~/puls/formel_log
* * * * * . $HOME/.wp_env && $HOME/wp/bin/python $HOME/analyse/wp_betrieb_log.py --apply >> $HOME/analyse/wp_betrieb_log.err 2>&1; echo $? > ~/puls/wp_betrieb_log
*/15 * * * * ~/wp/bin/python ~/zeitreihe.py --cron >> ~/zeitreihe/cron.log 2>&1
20 6 * * * ~/wp/bin/python ~/gen24_config_poll.py --apply >> ~/gen24_poll.log 2>&1; echo $? > ~/puls/gen24_config_poll
0-59/15 * * * *  ~/wp/bin/python ~/byd_manager.py --scharf --cron >> ~/byd_manager/cron.log 2>&1
1-59/15 * * * * ~/wp/bin/python ~/ecoflow_ost_manager.py --scharf --cron >> ~/ecoflow_ost_manager/cron.log 2>&1
*/5 * * * *  ~/wp/bin/python ~/deckel_manager.py --cron >> ~/deckel_manager/cron.log 2>&1
25 6 * * *  ~/wp/bin/python ~/gen24_backup_set.py --read >> ~/deckel_manager/backup_read.log 2>&1; echo $? > ~/puls/gen24_backup_set
5-59/15 * * * * . ~/.wp_env && ~/wp/bin/python ~/waermefelder.py --publish > ~/waermefelder.log 2>&1
11-59/15 * * * * . /root/.wp_env && /root/wp/bin/python -B /root/deckel_zeuge.py --apply >> /root/deckel_zeuge.log 2>&1
13-59/15 * * * * . ~/.wp_env && ~/wp/bin/python -u -B ~/cockpit_publisher.py --apply --cron --nur-influx >> ~/cockpit_publisher/cron.log 2>&1
*/20 * * * * . ~/.wp_env && ~/wp/bin/python -u -B ~/kaelte_voraus.py --apply > /dev/null 2>> ~/kaelte_voraus.log
6-59/15 * * * * . ~/.wp_env && ~/wp/bin/python -B ~/verteiler.py --apply --cron >> ~/verteiler/cron.log 2>&1
4-59/5 * * * * . ~/.wp_env && ~/wp/bin/python -B ~/rest_wiederkehr.py --apply --cron >> ~/rest_wiederkehr.log 2>&1; echo $? > ~/puls/rest_wiederkehr
9-59/15 * * * * . ~/.wp_env && ~/wp/bin/python -B ~/wp_laeufe.py --apply --cron >> ~/wp_laeufe/cron.log 2>&1
*/5 * * * * . ~/.wp_env && ~/wp/bin/python -B ~/platte.py --apply --cron >> ~/platte/cron.log 2>&1
25 9 * * * . $HOME/.wp_env && $HOME/wp/bin/python -B $HOME/modell.py --cron >> $HOME/modell/cron.log 2>&1
* * * * * . ~/.wp_env && ~/wp/bin/python -B ~/auto_wecker.py --cron >> ~/auto_wecker/cron.log 2>&1; echo $? > ~/puls/auto_wecker
* * * * * ~/wp/bin/python ~/ecoflow_ost_manager.py --scharf --cron --live >> ~/ecoflow_ost_manager/cron.log 2>&1; echo $? > ~/puls/ecoflow_live
8-59/15 * * * * . ~/.wp_env && ~/wp/bin/python -B ~/zeitstrahl.py --apply --cron >> ~/zeitstrahl.log 2>&1
'''


def main():
    a = sys.argv[1:]
    if '--selftest' in a:
        sys.exit(0 if selftest() else 1)
    if '--crontab-neu' in a:
        i = a.index('--crontab-neu'); alt, ziel = a[i + 1], a[i + 2]
        neu, warum = crontab_neu(open(alt).read())
        if neu is None:
            print('ABBRUCH Crontab: %s' % warum); sys.exit(2)
        open(ziel, 'w').write(neu)
        print('Crontab neu: %d -> %d aktive Zeilen -> %s' % (zaehle_aktiv(open(alt).read()), zaehle_aktiv(neu), ziel)); return
    if '--crontab-abw' in a:
        i = a.index('--crontab-abw'); alt, ziel = a[i + 1], a[i + 2]
        neu, warum = crontab_abw(open(alt).read())
        if neu is None:
            print('ABBRUCH Crontab: %s' % warum); sys.exit(2)
        open(ziel, 'w').write(neu)
        print('Crontab neu: %d -> %d aktive Zeilen -> %s' % (zaehle_aktiv(open(alt).read()), zaehle_aktiv(neu), ziel)); return
    if '--gegenprobe' in a:
        sys.exit(0 if gegenprobe(a[a.index('--gegenprobe') + 1]) else 1)
    if '--abweichung' in a:
        os.makedirs(DIR, exist_ok=True)
        lka = sperre(os.path.join(DIR, 'abweichung.lock'), 0)   # Zweitpruefer b0811b K5: nie zwei Abweichungs-Laeufe zugleich (HA langsam)
        if lka is None:
            return
        try:
            abweichung_lauf()
        finally:
            lka.close()
        return
    if '--trocken' in a:
        for n, argv, log, modus, tmo, ausf in schritte():
            print('%-13s %-3s %3d s  %s  %s %s%s' % (n, 'aus' if ausf else '', tmo, ' '.join(argv), '>>' if modus == 'a' else '>', log,
                                                   '' if stellt_rechner(n) else '   -- AUSGELASSEN: stellt die App (~/%s liegt nicht)' % STELLER_FREIGABE[n]))
        return
    if '--cron' in a and in_app():   # APP_AUFTRAG_V1: in der App nie die Kette des Rechners
        print('%s %s --cron verweigert: in der App startet start.py die Kette' % (VERSION, dt.datetime.now().isoformat(timespec='seconds'))); sys.exit(2)   # APP_AUFTRAG_V1
    if '--cron' not in a:
        print(__doc__ or 'Aufruf: --cron | --trocken | --selftest | --crontab-neu ALT NEU'); sys.exit(2)
    os.makedirs(DIR, exist_ok=True)
    lk = sperre(LOCK_KETTE, 120)   # eine Abweichungs-Kette von :14 ist nach ~20 s fertig
    if lk is None:
        print('%s %s Kette belegt -- regulaerer Lauf entfaellt' % (VERSION, dt.datetime.now().isoformat(timespec='seconds'))); sys.exit(1)
    try:
        g, z, txt = kette(schritte(), KETTE_CSV, STATUS, LOCK_ECO, HOME, stellt=stellt_rechner)
    finally:
        lk.close()
    if not g:
        print('%s %s' % (VERSION, txt))


if __name__ == '__main__':
    main()
