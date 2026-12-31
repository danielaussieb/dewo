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
    paare = [(k, eid) for k, eid in (('SG4', _rolle('wp.sg4')), ('Verdichter', _rolle('wp.verdichter')))   # die Rollen liest der Verteiler genauso
             if not eid.startswith('sensor.rolle_fehlt_')]   # OHNE_WP_RUHIG_V1: was es an diesem Haus nicht gibt, wird nicht gefragt (sonst dort in jeder Minute zwei Anfragen und FEHLER im Status)
    if not paare:
        return [], ''
    url, tok = ha_env(); z = []; f = []
    for k, eid in paare:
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


def __getattr__(name):   # PRUEFTEIL_V1: der Selbsttest liegt in ../basis/pruef/takt_teil.py und kommt erst, wenn jemand ihn braucht
    if name not in ('selftest',):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'basis', 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'takt', name)


def main():
    a = sys.argv[1:]
    if '--selftest' in a:
        sys.exit(0 if __getattr__('selftest')() else 1)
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
