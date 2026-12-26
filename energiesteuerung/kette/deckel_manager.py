#!/usr/bin/env python
# deckel_manager.py v4 - Regler fuer ALLE DREI Gen24-Batteriegrenzen aus dem Dashboard:
#   min (BAT_M0_SOC_MIN) . max (BAT_M0_SOC_MAX) . reserve (HYB_BACKUP_RESERVED, Notstrom).
# v1 = nur max . v2 = min+max . v3 = + Notstromreserve (Schreibpfad bewiesen 26.07.).
# MUSTER: byd_voll_ab - Cron-Einschuss liest die HA-Ziel-Slider und wirkt; KEIN Daemon.
# EIN SCHREIBER: schreibt den Gen24 NUR ueber die geprueften Werkzeuge (Guards, Nachlese,
#   HA-Sync liegen DORT): ~/gen24_soc_set.py fuer min/max, ~/gen24_backup_set.py fuer reserve.
#   Aendern sich min UND max, gehen sie in EINEM Aufruf raus. Gruppierung geschieht je Werkzeug.
# REGEL 1: BAT_M0_SOC_MIN/MAX liegen in einem anderen Register als byd_managers TOU-Fenster;
#   batcontrol ist abgebaut (DIV180); der INTERLOCK dafuer ist mit v4.5 weg, die Log-Spalte 'batcontrol' bleibt (gleicher Kopf), Wert '-'.
# POLITIK (bewusst asymmetrisch!):
#   max: Sommer-Schonwert 80, MORGEN-REVERT taeglich ab 06:00 (kurze Voll-Standzeit, LFP).
#        HANDENDE_V1 (05.10.2026): ein Handwert haelt bis 06:00, dann rechnet die Ladeziel-Politik
#        im selben Lauf vom Handwert aus; 80 nur noch als Rueckfall ohne gueltigen Politik-Wert.
#   min:     KEIN Auto-Revert (set-and-hold) - saisonale Hand-Politik.
#   reserve: KEIN Auto-Revert. NOTSTROMRESERVE (Enwitec). Ein Automatismus, der sie heimlich
#        absenkt, nimmt Betreiber im Blackout den Strom -> NIE prognosegetrieben.
# ACHTUNG MODELL: eine erhoehte Reserve wirkt wie ein zweiter Floor. Sie MUSS in
#   batterie_modell.yaml in die max()-Liste von batterie_floor_effektiv, sonst rechnet
#   byd_manager mit einem zu grossen Pool.
# LOGIK je Grenze: (a) Init: last_applied:=Ist, Slider:=Ist, kein Write · (b) Hand-Adoption:
#   Gen24 von Hand verstellt -> Slider zieht nach · (c) Revert (nur max) · (d) Edge-Apply.
# Aufruf:  ~/wp/bin/python ~/deckel_manager.py            (einmal, mit Ausgabe)
#          ~/wp/bin/python ~/deckel_manager.py --cron      (still, fuer Cron */5)
#          ~/wp/bin/python ~/deckel_manager.py --selftest  (synthetisch, ohne HA/Gen24)
#          ~/wp/bin/python ~/deckel_manager.py --dry-run   (entscheidet + zeigt, schreibt NICHT)
# ~/.wp_env: HASS_URL HASS_TOKEN (GEN24_* nutzt das Tool)
# v4 (29.09.2026, POLITIK_IM_MANAGER_V1): die Ladeziel-Politik (bis dahin ~/deckel_politik.py, Cron 9-59/15)
#   laeuft hier mit, alle 15 min vor dem Lesen der Slider (Block POLITIK_IM_MANAGER_V1 unten).
#   --politik erzwingt ihren Lauf; --selftest prueft Manager und Politik.
import os, sys, json, csv, subprocess, datetime as dt
try:
    from zoneinfo import ZoneInfo
    LOKAL = ZoneInfo('Europe/Berlin')
except Exception:
    LOKAL = None
HOME = os.path.expanduser('~')
sys.path.append(HOME)
from basis import datei, ha as basis_ha, plan, publish, zugang   # STATE_ATOMAR_V1 (v4.4): datei . DECKEL_BASIS_V1 (v4.3, b1510f): Zugang, HA, Plan-Frische, MQTT
from basis import anlage as basis_anlage   # ROLLEN_DM_V1 (nur B)
def _e(schluessel):   # ROLLEN_DM_V1 (nur B): Schluessel -> entity_id aus ~/anlage (Zielbild E1); Rolle fehlt am Standort -> None (Lesen scheitert wie bei einem toten Sensor)
    try:   # ROLLEN_DM_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_DM_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_DM_V1 (nur B)
        return None   # ROLLEN_DM_V1 (nur B)
DIR = os.path.join(HOME, 'deckel_manager')
os.makedirs(DIR, exist_ok=True)
STATE = os.path.join(DIR, 'state.json')
TOOL_SOC = os.path.join(HOME, 'gen24_soc_set.py')
TOOL_BACKUP = os.path.join(HOME, 'gen24_backup_set.py')
VERSION = 'v4.16'   # Paket 61 (26.12.2026): Akku schonen in Stufen. v4.15: AKKU_MITTE_V1 (25.12.2026, Paket 57): Ladeziel 50 und 60, liegt der Ladestand darueber, geht es in Stufen herunter (absenk_guard). v4.14: KANAL_ERGEBNIS_V1 (08.12.2026, RESTPLAN P4-B, Buendel e5112c): der Fehlerkanal ~/treiber/ladeziel/kanal.json traegt das Ergebnis des letzten Schreibversuchs am Gen24 (min, max, Reserve) -- scheitert ein Werkzeug (rc ungleich 0, Ausnahme, Lauf abgebrochen), steht der Status auf 'FEHLER: Schreiben ...' mit Zeit und Grund, bis ein Versuch gelingt oder ein Lauf nichts zu stellen hat, WEIL der in HA gespiegelte Ist dem Wunsch gleicht (Spiegel nach dem Versuch gemeldet, die Politik will in diesem Lauf den Slider-Wert: 'erledigt: Ist = Wunsch'); jeder andere Lauf ohne Schreiben laesst ihn stehen (~/treiber/ladeziel/schreiben.json). Gestellt wird wie v4.13: jede neue Zeile traegt die Marke, ohne sie und mit der alten VERSION-Zeile ist die Datei v4.13 Byte fuer Byte. Rueckweg: ein --zurueck . v4.13 EW8_LADEZIEL_ABBAU_V1 (03.12.2026, Abbau EW8 am Ladeziel, Buendel e3412a): der Schalter EW8_LADEZIEL_NORMAL ist fest (seine Zeile faellt), der Rueckfall-Weg 'mit der Marke Z4_OK und ohne guten Wunsch stellt die alte Politik' faellt weg -- ohne guten Wunsch gilt immer der Normalzustand des Katalogs ... (gekuerzt e3812d; weitere Marken: TEST_SPERRE_V1, STELLWEG_TEST_V1, EW8_LADEZIEL_NORMAL_V1, HANDENDE_V1, ABSICHT_LADEZIEL_V1, MANAGER_MITSCHNITT_V1, STELLWEG_DM_V1, OHNE_DING_V1, ROLLEN_DM_V1, K07_BC_WEG_V1, STATE_ATOMAR_V1, DECKEL_BASIS_V1, GEN24_SPERRE_V1; die ganze Geschichte: ~/.ein/repo git log und LIESMICH)

GEN24_SPERRE = os.path.join(HOME, 'gen24.lock')   # GEN24_SPERRE_V1 (Review S-11): dieselbe Sperre wie byd_manager v1.10 und die Crontab
GEN24_SPERRE_S = 45


def tool_aufruf(tool, targs, py=None):
    """GEN24_SPERRE_V1: das Werkzeug laeuft unter flock(1) auf ~/gen24.lock; belegt nach 45 s -> rc 1, last_applied bleibt,
    der naechste Lauf (5 min) versucht es wieder."""
    return ['flock', '-w', str(GEN24_SPERRE_S), GEN24_SPERRE, py or sys.executable, tool] + list(targs) + ['--apply']

REVERT_HOUR = 6        # ab dieser Stunde einmal/Tag Revert (nur fuer Grenzen mit baseline)
# DIV180_V1 (30.09.2026): batcontrol ist abgebaut; die Entity select.batcontrol_batcontrol_mode gibt es nicht (OFFEN Div. 180).

# Grenzen-Katalog. lo/hi = Guards des Tools (min 0..60, max 20..100). baseline=None -> kein Revert.
ORDER = ['min', 'max', 'reserve']
GRENZEN = {
    'min':     {'ziel': _e('regler.gen24_soc_min_ziel'), 'ist': _e('regler.gen24_soc_min'),
                'lo': 0,  'hi': 60,  'baseline': None, 'tool': TOOL_SOC,    'arg': '--min'},
    'max':     {'ziel': _e('regler.gen24_soc_max_ziel'), 'ist': _e('regler.gen24_soc_max'),
                'lo': 20, 'hi': 100, 'baseline': 80,   'tool': TOOL_SOC,    'arg': '--max'},
    'reserve': {'ziel': _e('regler.gen24_backup_reserve_ziel'),
                'ist':  _e('regler.gen24_backup_reserve'),
                'lo': 5,  'hi': 95,  'baseline': None, 'tool': TOOL_BACKUP, 'arg': '--reserve'},
}

STILL = '--cron' in sys.argv
DRY = '--dry-run' in sys.argv

def say(s=''):
    if not STILL:
        print(s)

# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 (EW1 T2, 21.11.2026) -- Eingaenge und Geschriebenes je Lauf; nur ein Anhang, wirft nie, druckt nie ----
# Referenz der Hauptsitzung V1.2 (Funde der Helfer und Zweitpruefer: Schluessel in Wortteilen pruefen -- MQTT_PASS ja, engpass_kwh nein; ein
# abgeschlossener Tag wird an seine .gz ANGEHAENGT, nie ersetzt; packen nur, wer die Tagesdatei fuer sich umbenennen konnte): woertlich uebernehmen (nur MM_MANAGER anpassen); die Funktionen sind in allen drei Managern gleich.
MM_FASSUNG = 'MANAGER_MITSCHNITT_V1'
MM_MANAGER = 'deckel_manager'   # ANPASSEN: byd_manager | deckel_manager | ecoflow_ost_manager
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

# ---- Ladeziel-Politik (POLITIK_IM_MANAGER_V1): Konstanten wie in deckel_politik.py v1.3 ----
P_DIR = os.path.join(HOME, 'deckel_politik')
os.makedirs(P_DIR, exist_ok=True)
P_STATE = os.path.join(P_DIR, 'state.json')
P_LOG = os.path.join(P_DIR, 'log.csv')
P_VERSION = 'v1.4 (im deckel_manager v4)'
PLAN = _e('aus.zeitreihe_plan_48h')
SLIDER = _e('regler.gen24_soc_max_ziel')
SOC = _e('akku.soc')
STANDARD = 80
BAND_LO, BAND_HI = 70, 100
PLAN_MAX_MIN = 60          # aelterer Plan -> nichts tun
# Hand-Sperre: gilt bis zum naechsten Morgen-Revert (06:00), nicht nach Stunden.
NETZ_GRENZE = 0.2          # kWh geplanter Netzbezug, ab dem aufgestockt wird
VERTEILER = _e('aus.verteiler')   # Z4_WUNSCH_V1
Z4_OK = os.path.join(P_DIR, 'Z4_OK')
Z4_MAX_MIN = 30            # Verteiler laeuft 6-59/15; aelter = zwei Laeufe verpasst (STAND 3.2)
LZ_ORDNER = os.path.join(HOME, 'treiber', 'ladeziel')   # ABSICHT_LADEZIEL_V1: Ordner des Stellwegs ladeziel im Rahmen (Marker SCHARF_OK, Fehlerkanal kanal.json)

def naechster_revert(jetzt):
    """Handbetrieb gilt bis zum naechsten 06:00 - dann uebernimmt die Politik (HANDENDE_V1),
    der Revert auf den Standard nur als Rueckfall. Eine Frist statt zwei."""
    z = jetzt.replace(hour=6, minute=0, second=0, microsecond=0)
    return z + dt.timedelta(days=1) if jetzt >= z else z

def politik(engpass_kwh, netz_kwh):
    """Reine Entscheidung: liefert (ziel_prozent, grund). Testbar ohne HA."""
    if engpass_kwh is None:
        return None, 'kein Engpasswert im Plan'
    if netz_kwh is not None and netz_kwh > NETZ_GRENZE:
        return 100, 'Netzbezug geplant (%.1f kWh) - Vorrat aufstocken' % netz_kwh
    if engpass_kwh < 1.0:
        return 100, 'Akku wird knapp (%.1f kWh ueber der Reserve)' % engpass_kwh
    if engpass_kwh < 3.0:
        return 90, 'wenig Luft (%.1f kWh ueber der Reserve)' % engpass_kwh
    if engpass_kwh < 5.0:
        return STANDARD, 'normal (%.1f kWh ueber der Reserve)' % engpass_kwh
    return BAND_LO, 'reichlich Vorrat (%.1f kWh) - Akku stuende sonst nur oben' % engpass_kwh

STUFEN = (70, 80, 90, 100)     # FIXPUNKT_V1 (Div. 158): die Kandidaten der Kennlinie
Z4_STUFEN = (40, 50, 60) + STUFEN   # AKKU_MITTE_V1, AKKU_STARK_V1 (40): was der Verteiler wuenschen darf; die eigene Politik (politik, fixpunkt) bleibt bei STUFEN


def kennlinie(p):
    """FIXPUNKT_V1: holt E(s) und N(s) aus den Plan-Attributen (zeitreihe.py KENNLINIE_V1).
    Liefert (None, grund), wenn die Kennlinie fehlt, unvollstaendig ist oder ihr Status
    nicht OK meldet -- der Aufrufer rechnet dann den alten Weg MIT sichtbarem Grund.
    Eigene float-Wandlung statt zahl(): zahl() ist erst nach dem Selftest-Block definiert,
    diese Funktion muss auch dort laufen (Regelwerk 7.20, Modulpfade)."""
    def _f(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return None
    if not isinstance(p, dict):
        return None, 'Kennlinie: keine Plan-Attribute'
    st = p.get('kennlinie_status')
    if st != 'OK':
        return None, 'Kennlinie meldet %r' % (st,)
    k = {}
    for s in STUFEN:
        e, n = _f(p.get('engpass_%d' % s)), _f(p.get('netz_%d' % s))
        if e is None or n is None:
            return None, 'Kennlinie unvollstaendig (engpass_%d/netz_%d)' % (s, s)
        k[s] = (e, n)
    return k, ''


def fixpunkt(k):
    """Kleinste Stufe s, die sich selbst traegt: politik(E(s), N(s)) <= s.
    E(s) und N(s) sind kontrafaktisch -- was WAERE der Engpass-/Netzwert, wenn s gaelte.
    Damit entscheidet die Politik nicht mehr auf einer Groesse, die von ihrer eigenen
    Entscheidung abhaengt (Div. 158, Regelwerk 7.19). Reine Entscheidung, ohne HA testbar.
    Der Schluss-return ist bauartbedingt unerreichbar, solange BAND_HI == STUFEN[-1]:
    er steht als Schranke da, nicht als Pfad (Regelwerk 11.7, keine Buchhaltung als Probe)."""
    for s in STUFEN:
        e, n = k[s]
        z, g = politik(e, n)
        if z is None:
            return None, g
        if z <= s:
            return s, g
    return STUFEN[-1], 'keine Stufe traegt sich selbst - oberste gewaehlt'


def entscheide(engpass_kwh, netz_kwh, p):
    """Der EINE Eingang der Politik. Fixpunkt, wenn die Kennlinie da ist; sonst der alte
    Weg, mit dem Grund davor -- kein stiller Fallback. ENTPRELL_V1 bleibt unberuehrt und
    laeuft unveraendert dahinter (es faengt echtes Rauschen, der Fixpunkt die Rueckkopplung)."""
    k, warum = kennlinie(p)
    if k is None:
        z, g = politik(engpass_kwh, netz_kwh)
        return z, ('%s | %s' % (warum, g)) if warum else g
    return fixpunkt(k)


Z4_KURZ = {40: 'genug Sonne', 50: 'genug Sonne', 60: 'genug Sonne', 70: 'reichlich Vorrat', 80: 'normal', 90: 'wenig Luft', 100: 'Netzbezug geplant'}


def z4_wunsch(a, jetzt):
    """Z4_WUNSCH_V1: (stufe, grund) aus den Attributen von sensor.verteiler, sonst (None, warum).
    Typen werden nicht vorausgesetzt (Falle 33): Zahl oder Text zaehlt; bool scheitert an float('True').
    Das Stufenwort im Grund haelt den Kacheltext (kurzgrund) im bisherigen Wertebereich."""
    if not isinstance(a, dict):
        return None, 'Verteiler: keine Attribute'
    st = str(a.get('status') or '')
    if not st.startswith('OK'):
        return None, 'Verteiler meldet %r' % st[:60]
    zs = str(a.get('z4_status') or '')
    if not plan.status_ok(zs):
        return None, 'Verteiler z4_status %r' % zs[:60]
    try:
        alter = plan.alter_min(a.get('stand'), jetzt)
    except (TypeError, ValueError):
        return None, 'Verteiler: stand unlesbar (%r)' % (a.get('stand'),)
    if not plan.frisch(alter, Z4_MAX_MIN):
        return None, 'Verteiler-Stand %d min alt (Grenze %d)' % (alter, Z4_MAX_MIN)
    w = a.get('deckel_wunsch')
    try:
        wf = float(str(w).strip())
    except ValueError:
        return None, 'deckel_wunsch unlesbar (%r)' % (w,)
    if wf not in Z4_STUFEN:
        return None, 'deckel_wunsch %r nicht in %s' % (w, Z4_STUFEN)
    stufe = int(wf)
    kl = a.get('deckel_kennlinie')
    try:
        kt = ' '.join('%s:%s' % (k, kl[k]) for k in sorted(kl, key=float))
    except Exception:
        kt = '?'
    return stufe, 'Verteiler: Ladeziel %d - %s (Netz 48 h je Stufe %s kWh)' % (
        stufe, Z4_KURZ[stufe], kt)


def ladeziel_quelle(lz, jetzt, scharf, z4_w, z4_g, ordner=None, absicht_pfad=None, gereicht=None):   # ABSICHT_LADEZIEL_V1: die Quelle des Ladeziel-Wunsches -> (Z4_W, Z4_G); wirft nie
    lz['gefragt'] = True   # ABSICHT_LADEZIEL_V1
    try:   # ABSICHT_LADEZIEL_V1: Dreifach-Sperre -- scharf (kein Dry-Run) UND Marker hier, Steller eigen prueft basis.treiber_ladeziel.quelle
        lz['marker'] = os.path.exists(os.path.join(ordner or LZ_ORDNER, 'SCHARF_OK'))   # ABSICHT_LADEZIEL_V1: des Betreibers Akt, nie im Buendel
        from basis import treiber_ladeziel as _tl   # ABSICHT_LADEZIEL_V1: erst hier -- fehlt die Datei, faellt nur dieser Weg aus
        w_, g_, lz['info'] = _tl.quelle(jetzt, bool(scharf and lz['marker']), z4_w, z4_g, lz.get('attr'), absicht_pfad, basis_anlage, gereicht, Z4_STUFEN, Z4_KURZ)   # ABSICHT_LADEZIEL_V1
        lz['status'] = lz['info']['status']   # ABSICHT_LADEZIEL_V1
        return w_, g_   # ABSICHT_LADEZIEL_V1
    except Exception as ex_:   # ABSICHT_LADEZIEL_V1: ein Fehler im neuen Weg -- scharf: Rueckfall alte Politik mit Grund; sonst der Sensor wie bisher
        f_ = ('%s: %s' % (type(ex_).__name__, ex_))[:80]   # ABSICHT_LADEZIEL_V1
        if scharf and lz.get('marker'):   # ABSICHT_LADEZIEL_V1
            lz['status'] = 'RUECKFALL: Fehler im Ladeziel-Weg (%s) -- alte Politik' % f_   # ABSICHT_LADEZIEL_V1
            return None, 'Verteiler nicht lesbar: Absicht-Fehler %s' % f_   # ABSICHT_LADEZIEL_V1
        lz['status'] = 'SCHATTEN: FEHLER im Ladeziel-Weg (%s), Sensor %s' % (f_, z4_w)   # ABSICHT_LADEZIEL_V1
        return z4_w, z4_g   # ABSICHT_LADEZIEL_V1


def ladeziel_kanal(lz, scharf, grund, ordner=None):   # ABSICHT_LADEZIEL_V1: Zeile '  Absicht: ...' und je scharfem Politik-Lauf der Fehlerkanal; wirft nie
    try:   # ABSICHT_LADEZIEL_V1
        if not lz.get('gefragt'):   # ABSICHT_LADEZIEL_V1: die alte Politik hatte kein Ziel -- die Quelle wurde nicht gefragt (wie bisher der Sensor)
            lz['marker'] = os.path.exists(os.path.join(ordner or LZ_ORDNER, 'SCHARF_OK'))   # ABSICHT_LADEZIEL_V1
            lz['status'] = '%s: nicht gefragt -- die Politik hat in diesem Lauf kein Ziel (%s)' % ('RUECKFALL' if scharf and lz['marker'] else 'SCHATTEN', str(grund)[:120])   # ABSICHT_LADEZIEL_V1
        say('  Absicht: %s' % lz.get('status'))   # ABSICHT_LADEZIEL_V1
        if scharf:   # ABSICHT_LADEZIEL_V1: ein Dry-Run hinterlaesst keine Zeile (wie Log und MQTT)
            from basis import treiber_ladeziel as _tl   # ABSICHT_LADEZIEL_V1
            lz['kanal'] = _tl.kanal_schreiben(dict(lz.get('info') or {}, status=lz.get('status')), ordner or LZ_ORDNER) or 'ok'   # ABSICHT_LADEZIEL_V1
    except Exception as ex_:   # ABSICHT_LADEZIEL_V1: auch ohne basis/treiber_ladeziel.py bleibt der Kanal nicht still alt
        lz['kanal'] = ('FEHLER %s: %s' % (type(ex_).__name__, ex_))[:120]   # ABSICHT_LADEZIEL_V1
        try:   # ABSICHT_LADEZIEL_V1
            if scharf:   # ABSICHT_LADEZIEL_V1
                os.makedirs(ordner or LZ_ORDNER, exist_ok=True)   # ABSICHT_LADEZIEL_V1
                datei.atomar_schreiben(os.path.join(ordner or LZ_ORDNER, 'kanal.json'), json.dumps({'fassung': 'TREIBER_LADEZIEL_V1', 'stellweg': 'ladeziel', 'stand': dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec='seconds'), 'status': 'FEHLER: Kanal nur Minimalform (%s); Lauf: %s' % (lz['kanal'][:80], str(lz.get('status'))[:160])}, indent=1))   # ABSICHT_LADEZIEL_V1
        except Exception:   # ABSICHT_LADEZIEL_V1
            pass   # ABSICHT_LADEZIEL_V1


def ladeziel_selftest():   # ABSICHT_LADEZIEL_V1: die neue Quelle je Lage -- nur in Wegwerf-Ordnern, nie ~/treiber
    print('== SELFTEST Ladeziel aus der Absicht (ABSICHT_LADEZIEL_V1) ==')   # ABSICHT_LADEZIEL_V1
    ok_ = [True]   # ABSICHT_LADEZIEL_V1
    def chk(n, c):   # ABSICHT_LADEZIEL_V1
        print('  [%s] %s' % ('ok' if c else 'FEHLER', n)); ok_[0] = ok_[0] and bool(c)   # ABSICHT_LADEZIEL_V1
    import tempfile as _tf, shutil as _sh, io as _io, contextlib as _cl   # ABSICHT_LADEZIEL_V1
    from basis import treiber_ladeziel as _tl   # ABSICHT_LADEZIEL_V1
    _pu = _io.StringIO()   # ABSICHT_LADEZIEL_V1
    with _cl.redirect_stdout(_pu):   # ABSICHT_LADEZIEL_V1
        _r = _tl.selbsttest()   # ABSICHT_LADEZIEL_V1
    chk('basis/treiber_ladeziel.py Selbsttest: %s' % (_pu.getvalue().strip().splitlines() or ['-'])[-1], _r)   # ABSICHT_LADEZIEL_V1
    _d = _tf.mkdtemp(prefix='deckel_lz_')   # ABSICHT_LADEZIEL_V1
    _q0 = _tl.quelle   # ABSICHT_LADEZIEL_V1
    try:   # ABSICHT_LADEZIEL_V1
        _t = dt.datetime(2026, 11, 16, 10, 10, 5, tzinfo=dt.timezone(dt.timedelta(hours=1)))   # ABSICHT_LADEZIEL_V1
        _ab, _od = os.path.join(_d, 'absicht.json'), os.path.join(_d, 'treiber', 'ladeziel')   # ABSICHT_LADEZIEL_V1
        _kj, _mk = os.path.join(_od, 'kanal.json'), os.path.join(_od, 'SCHARF_OK')   # ABSICHT_LADEZIEL_V1
        _va = {'status': 'OK', 'z4_status': 'OK', 'stand': (_t - dt.timedelta(minutes=4)).isoformat(), 'deckel_wunsch': 80,   # ABSICHT_LADEZIEL_V1
               'deckel_kennlinie': {'70': 0.4, '80': 0.1, '90': 0.0, '100': 0.0}}   # ABSICHT_LADEZIEL_V1
        _w80, _g80 = z4_wunsch(_va, _t)   # ABSICHT_LADEZIEL_V1
        _w90, _g90 = z4_wunsch(dict(_va, deckel_wunsch=90), _t)   # ABSICHT_LADEZIEL_V1
        _tl._absicht(_ab, _t, pct=90)   # ABSICHT_LADEZIEL_V1
        _sw = _tl.SW_EIGEN   # ABSICHT_LADEZIEL_V1
        _lz = {'attr': _va}   # ABSICHT_LADEZIEL_V1
        chk('LZ ohne Marker -> der Sensor bleibt (80), Schatten ANDERS', ladeziel_quelle(_lz, _t, True, _w80, _g80, _od, _ab, _sw) == (_w80, _g80)   # ABSICHT_LADEZIEL_V1
            and _lz['status'].startswith('SCHATTEN: Absicht 90, Sensor 80, ANDERS (Marker fehlt)') and not os.path.exists(_od))   # ABSICHT_LADEZIEL_V1
        ladeziel_kanal(_lz, True, 'x', _od)   # ABSICHT_LADEZIEL_V1
        chk('LZ Kanal je scharfem Lauf: Status = Zeile, echter Zeitstempel (%s)' % _lz.get('kanal'), json.load(open(_kj))['status'] == _lz['status']   # ABSICHT_LADEZIEL_V1
            and abs((dt.datetime.fromisoformat(json.load(open(_kj))['stand']) - dt.datetime.now(dt.timezone.utc)).total_seconds()) < 60)   # ABSICHT_LADEZIEL_V1
        open(_mk, 'w').close()   # ABSICHT_LADEZIEL_V1
        _lz = {'attr': _va}   # ABSICHT_LADEZIEL_V1
        chk('LZ Marker, scharf -> 90 aus der Absicht, Grund byte-gleich mit z4_wunsch', ladeziel_quelle(_lz, _t, True, _w80, _g80, _od, _ab, _sw) == (_w90, _g90)   # ABSICHT_LADEZIEL_V1
            and _lz['status'].startswith('OK: Ladeziel 90 aus der Absicht'))   # ABSICHT_LADEZIEL_V1
        _tl._absicht(_ab, _t, pct=50); chk('AKKU_MITTE_V1 LZ Marker, scharf -> 50 aus der Absicht gilt', ladeziel_quelle({'attr': _va}, _t, True, _w80, _g80, _od, _ab, _sw)[0] == 50); _tl._absicht(_ab, _t, pct=90)
        os.remove(_kj); _lz = {'attr': _va}   # ABSICHT_LADEZIEL_V1
        _r = ladeziel_quelle(_lz, _t, False, _w80, _g80, _od, _ab, _sw); ladeziel_kanal(_lz, False, 'x', _od)   # ABSICHT_LADEZIEL_V1
        chk('LZ Marker, Dry-Run -> der Sensor (Aufruf nicht scharf), kein Kanal', _r == (_w80, _g80) and _lz['status'].startswith('SCHATTEN') and not os.path.exists(_kj))   # ABSICHT_LADEZIEL_V1
        _lz = {}   # ABSICHT_LADEZIEL_V1
        chk('LZ Marker, HA kennt sensor.verteiler nicht, Datei frisch -> 90, Kennlinie ?', ladeziel_quelle(_lz, _t, True, None, 'Verteiler nicht lesbar: 404', _od, _ab, _sw)   # ABSICHT_LADEZIEL_V1
            == (90, _g90.split(' (Netz')[0] + ' (Netz 48 h je Stufe ? kWh)'))   # ABSICHT_LADEZIEL_V1
        _lz = {'attr': _va}   # ABSICHT_LADEZIEL_V1
        _r = ladeziel_quelle(_lz, _t, True, _w80, _g80, _od, _ab, dict(_sw, steller='niemand'))   # ABSICHT_LADEZIEL_V1
        chk('LZ Marker, Steller niemand -> der Sensor, Schatten', _r == (_w80, _g80) and '(Steller niemand)' in _lz['status'])   # ABSICHT_LADEZIEL_V1
        _tl._absicht(_ab, _t, pct=90, stand=(_t - dt.timedelta(minutes=40)).isoformat())   # ABSICHT_LADEZIEL_V1
        _lz = {'attr': _va}   # ABSICHT_LADEZIEL_V1
        _r = ladeziel_quelle(_lz, _t, True, _w80, _g80, _od, _ab, _sw)   # ABSICHT_LADEZIEL_V1
        chk('LZ Marker, Absicht 40 min alt -> kein Wunsch, Rueckfall-Grund %r' % _r[1][:40], _r[0] is None and _r[1].startswith('Verteiler-Stand ') and _lz['status'].startswith('RUECKFALL: '))   # ABSICHT_LADEZIEL_V1
        def _wirft(*a_, **k_):   # ABSICHT_LADEZIEL_V1
            raise RuntimeError('gestellt')   # ABSICHT_LADEZIEL_V1
        _tl.quelle = _wirft   # ABSICHT_LADEZIEL_V1
        _lz = {'attr': _va}; _r = ladeziel_quelle(_lz, _t, True, _w80, _g80, _od, _ab, _sw)   # ABSICHT_LADEZIEL_V1
        chk('LZ Marker, neuer Weg wirft -> kein Wunsch, Grund %r (alte Politik)' % _r[1][:44], _r == (None, 'Verteiler nicht lesbar: Absicht-Fehler RuntimeError: gestellt') and _lz['status'].startswith('RUECKFALL: Fehler'))   # ABSICHT_LADEZIEL_V1
        os.remove(_mk); _lz = {'attr': _va}   # ABSICHT_LADEZIEL_V1
        chk('LZ ohne Marker, neuer Weg wirft -> der Sensor', ladeziel_quelle(_lz, _t, True, _w80, _g80, _od, _ab, _sw) == (_w80, _g80) and _lz['status'].startswith('SCHATTEN: FEHLER'))   # ABSICHT_LADEZIEL_V1
        _tl.quelle = _q0   # ABSICHT_LADEZIEL_V1
        _lz = {}; ladeziel_kanal(_lz, True, 'Plan ist 70 min alt (>60) - nichts tun', _od)   # ABSICHT_LADEZIEL_V1
        chk('LZ ohne Ziel der Politik -> Kanal SCHATTEN nicht gefragt', json.load(open(_kj))['status'].startswith('SCHATTEN: nicht gefragt'))   # ABSICHT_LADEZIEL_V1
        open(_mk, 'w').close(); _lz = {}; ladeziel_kanal(_lz, True, 'Plan ist 70 min alt', _od)   # ABSICHT_LADEZIEL_V1
        chk('LZ ohne Ziel, Marker -> Kanal RUECKFALL nicht gefragt', json.load(open(_kj))['status'].startswith('RUECKFALL: nicht gefragt'))   # ABSICHT_LADEZIEL_V1
        _lz = {'status': 'OK: x', 'gefragt': True}; ladeziel_kanal(_lz, True, 'x', os.path.join(_kj, 'x'))   # ABSICHT_LADEZIEL_V1
        chk('LZ Kanal unschreibbar -> wirft nicht (%s)' % str(_lz.get('kanal'))[:40], str(_lz.get('kanal')).startswith(('Not', 'FEHLER', 'File')))   # ABSICHT_LADEZIEL_V1
        _nz = ladeziel_normal('Verteiler meldet x', None, _sw)   # EW8_LADEZIEL_NORMAL_V1
        chk('EW8 Normalzustand unveraendert -> Grund %r' % _nz, _nz == 'Verteiler meldet x | Normalzustand: Ladeziel bleibt (kein guter Plan)' and kurzgrund(_nz) == 'bleibt ohne Plan')   # EW8_LADEZIEL_NORMAL_V1
        _lz = {'status': 'RUECKFALL: Verteiler meldet x -- alte Politik'}; ladeziel_normal('Verteiler meldet x', _lz, _sw)   # EW8_LADEZIEL_NORMAL_V1
        chk('EW8 Kanal: RUECKFALL nennt den Normalzustand, nie die alte Politik (%s)' % _lz['status'], _lz['status'] == 'RUECKFALL: Verteiler meldet x -- ' + LZ_NORMAL_TEXT and _lz['normal'] == LZ_NORMAL_TEXT)   # EW8_LADEZIEL_NORMAL_V1
        _lz = {'status': 'SCHATTEN: Absicht -, Sensor -, gleich (Marker fehlt) -- x'}; ladeziel_normal('x', _lz, _sw)   # EW8_LADEZIEL_NORMAL_V1
        chk('EW8 Kanal: SCHATTEN bekommt den Zusatz', _lz['status'].startswith('SCHATTEN: ') and _lz['status'].endswith(' -- ' + LZ_NORMAL_TEXT))   # EW8_LADEZIEL_NORMAL_V1
        for _nn, _ng in (('fehlt', dict((k_, v_) for k_, v_ in _sw.items() if k_ != 'normal')), ('kein Objekt', dict(_sw, normal='unveraendert')), ('Wort keine Zeichenkette', dict(_sw, normal={'wort': 1, 'zusatz': {}})),   # EW8_LADEZIEL_NORMAL_V1
                         ('Stellweg kein Objekt', 'x'), ('Name falsch', dict(_sw, name='hausakku'))):   # EW8_LADEZIEL_NORMAL_V1
            _nz = ladeziel_normal('U', None, _ng)   # EW8_LADEZIEL_NORMAL_V1
            chk('EW8 Normalzustand %s -> nichts stellen, mit Grund %r' % (_nn, _nz[:70]), _nz.startswith('U | Normalzustand nicht lesbar (') and _nz.endswith('): Ladeziel bleibt; nichts gestellt') and kurzgrund(_nz) == 'bleibt ohne Plan')   # EW8_LADEZIEL_NORMAL_V1
        _nz = ladeziel_normal('U', None, dict(_sw, normal={'wort': 'frei', 'zusatz': {}}))   # EW8_LADEZIEL_NORMAL_V1
        chk('EW8 Normalzustand mit fremdem Wort -> nichts stellen, mit Grund %r' % _nz, _nz == "U | Normalzustand 'frei' unbekannt: Ladeziel bleibt; nichts gestellt")   # EW8_LADEZIEL_NORMAL_V1
        _h0 = basis_anlage.stellweg   # EW8_LADEZIEL_NORMAL_V1
        try:   # EW8_LADEZIEL_NORMAL_V1
            def _swf(n_):   # EW8_LADEZIEL_NORMAL_V1
                raise KeyError('stellwege')   # EW8_LADEZIEL_NORMAL_V1
            basis_anlage.stellweg = _swf   # EW8_LADEZIEL_NORMAL_V1
            _nz = ladeziel_normal('U')   # EW8_LADEZIEL_NORMAL_V1
            chk('EW8 Katalog ohne stellwege -> nichts stellen, wirft nicht (%r)' % _nz[:60], _nz.startswith('U | Normalzustand nicht lesbar (Standort: '))   # EW8_LADEZIEL_NORMAL_V1
        finally:   # EW8_LADEZIEL_NORMAL_V1
            basis_anlage.stellweg = _h0   # EW8_LADEZIEL_NORMAL_V1
        chk('EW8 Kacheltext: Ursache ohne Plan der Zeitreihe bleibt vorn', kurzgrund('Plan ist 70 min alt (>60) - nichts tun | ' + LZ_NORMAL_TEXT) == 'Plan veraltet' and kurzgrund('Datenfehler: x | ' + LZ_NORMAL_TEXT) == 'keine Daten'   # EW8_LADEZIEL_NORMAL_V1
            and kurzgrund('Handbetrieb - Automatik pausiert bis 06:00') == 'von Hand' and 'pausiert' not in LZ_NORMAL_TEXT and ',' not in LZ_NORMAL_TEXT)   # EW8_LADEZIEL_NORMAL_V1
        _hs = {'zuletzt': 80}; _hr = hand_ende_normal(_hs, 100.0, '2026-11-16T06:00:00+01:00', None, None)   # EW8_LADEZIEL_NORMAL_V1
        chk('EW8 Hand-Ende ohne Ziel: Handwert 100 gilt als gestellt (%r), danach keine neue Sperre und kein Morgen-Revert' % _hr, _hr == 'Hand-Sperre vorbei; Handwert 100 bleibt' and _hs['zuletzt'] == 100.0   # EW8_LADEZIEL_NORMAL_V1
            and hand_sperre(dict(_hs), 100.0, None, _t) == (None, None) and revert_politik(dict(_hs, politik_lauf=_t.isoformat()), 100, _t, True) is True)   # EW8_LADEZIEL_NORMAL_V1
        _hs = {'zuletzt': 80}; _hr = hand_ende_normal(_hs, 70.0, 'x', None, None)   # EW8_LADEZIEL_NORMAL_V1
        chk('EW8 Hand-Ende ohne Ziel: Handwert 70 bleibt, der naechste Lauf sperrt nicht neu; ein Wunsch 100 gilt danach', _hs['zuletzt'] == 70.0 and hand_sperre(dict(_hs), 70.0, None, _t) == (None, None)   # EW8_LADEZIEL_NORMAL_V1
            and hand_sperre(dict(_hs), 70.0, 100, _t) == (100, None) and hand_sperre({'zuletzt': 80}, 70.0, None, _t)[1].startswith('Slider steht von Hand'))   # EW8_LADEZIEL_NORMAL_V1
        chk('EW8 Hand-Ende: nichts ohne abgelaufene Sperre, bei laufender Sperre, mit Ziel, mit Sperr-Text, ohne Slider', all(hand_ende_normal(dict(a_[0]), *a_[1:]) is None and a_[0].get('zuletzt') == 80 for a_ in (   # EW8_LADEZIEL_NORMAL_V1
            ({'zuletzt': 80}, 100.0, None, None, None), ({'zuletzt': 80, 'latch_bis': 'x'}, 100.0, 'x', None, None), ({'zuletzt': 80}, 100.0, 'x', 90, None),   # EW8_LADEZIEL_NORMAL_V1
            ({'zuletzt': 80}, 100.0, 'x', None, 'Handbetrieb - x'), ({'zuletzt': 80}, None, 'x', None, None))) and hand_ende_normal(None, 100.0, 'x', None, None) is None)   # EW8_LADEZIEL_NORMAL_V1
        chk('EW8 Hand-Ende: Zusatz ohne Komma und ohne pausiert, Kacheltext bleibt', kurzgrund('U | ' + LZ_NORMAL_TEXT + ' | Hand-Sperre vorbei; Handwert 100 bleibt') == 'bleibt ohne Plan'   # EW8_LADEZIEL_NORMAL_V1
            and kurzgrund('Plan ist 70 min alt (>60) - nichts tun | ' + LZ_NORMAL_TEXT + ' | Hand-Sperre vorbei; Handwert 70 bleibt') == 'Plan veraltet')   # EW8_LADEZIEL_NORMAL_V1
        chk('EW8 Regel fest (kein Schalter im Modul), Text ASCII und hoechstens 60 Zeichen', 'EW8_LADEZIEL_NORMAL' not in globals() and len(LZ_NORMAL_TEXT) <= 60 and LZ_NORMAL_TEXT.isascii())   # EW8_LADEZIEL_NORMAL_V1 EW8_LADEZIEL_ABBAU_V1
    finally:   # ABSICHT_LADEZIEL_V1
        _tl.quelle = _q0   # ABSICHT_LADEZIEL_V1
        _sh.rmtree(_d, ignore_errors=True)   # ABSICHT_LADEZIEL_V1
    print('SELFTEST Ladeziel %s' % ('BESTANDEN' if ok_[0] else 'FEHLGESCHLAGEN'))   # ABSICHT_LADEZIEL_V1
    return ok_[0]   # ABSICHT_LADEZIEL_V1


LZ_NORMAL_TEXT = 'Normalzustand: Ladeziel bleibt (kein guter Plan)'   # EW8_LADEZIEL_NORMAL_V1: der Teil des Grundes hinter der Ursache (Kacheltext 'bleibt ohne Plan')
def ladeziel_normal(ursache, lz=None, gereicht=None):   # EW8_LADEZIEL_NORMAL_V1: -> der Grund '<Ursache> | <Normalzustand>'; der Aufrufer stellt in jedem Fall NICHTS (ziel None); wirft nie
    try:   # EW8_LADEZIEL_NORMAL_V1: der Normalzustand steht im Katalog (stellwege.ladeziel.normal), gelesen wie im Rahmen (basis.treiber.stellweg_holen)
        from basis import treiber as _tr   # EW8_LADEZIEL_NORMAL_V1
        sw_, sg_ = _tr.stellweg_holen('ladeziel', gereicht=gereicht, anlage_mod=basis_anlage)   # EW8_LADEZIEL_NORMAL_V1
        wort_ = None if sw_ is None else sw_['normal']['wort']   # EW8_LADEZIEL_NORMAL_V1
    except Exception as ex_:   # EW8_LADEZIEL_NORMAL_V1
        wort_, sg_ = None, '%s: %s' % (type(ex_).__name__, ex_)   # EW8_LADEZIEL_NORMAL_V1
    if wort_ == 'unveraendert':   # EW8_LADEZIEL_NORMAL_V1: das eine Wort, das dieser Stellweg als Normalzustand kann -- nichts schreiben
        text_ = LZ_NORMAL_TEXT   # EW8_LADEZIEL_NORMAL_V1
    elif wort_ is None:   # EW8_LADEZIEL_NORMAL_V1: fehlt oder unlesbar -- harmlos: nichts schreiben, mit Grund
        text_ = 'Normalzustand nicht lesbar (%s): Ladeziel bleibt; nichts gestellt' % str(sg_)[:80]   # EW8_LADEZIEL_NORMAL_V1
    else:   # EW8_LADEZIEL_NORMAL_V1: ein Wort, das die Ladeziel-Politik nicht stellen kann -- ebenfalls nichts schreiben, mit Grund
        text_ = 'Normalzustand %r unbekannt: Ladeziel bleibt; nichts gestellt' % (str(wort_)[:20],)   # EW8_LADEZIEL_NORMAL_V1
    try:   # EW8_LADEZIEL_NORMAL_V1: der Fehlerkanal sagt, was jetzt gilt (nie mehr 'alte Politik')
        if isinstance(lz, dict):   # EW8_LADEZIEL_NORMAL_V1
            lz['normal'] = text_   # EW8_LADEZIEL_NORMAL_V1
            if lz.get('status'):   # EW8_LADEZIEL_NORMAL_V1: 'RUECKFALL: <Ursache> -- alte Politik' -> 'RUECKFALL: <Ursache> -- Normalzustand: ...'; ein SCHATTEN-Status bekommt den Zusatz
                s_ = str(lz['status'])   # EW8_LADEZIEL_NORMAL_V1
                lz['status'] = (s_[:-len(' -- alte Politik')] if s_.endswith(' -- alte Politik') else s_) + ' -- ' + text_   # EW8_LADEZIEL_NORMAL_V1
    except Exception:   # EW8_LADEZIEL_NORMAL_V1
        pass   # EW8_LADEZIEL_NORMAL_V1
    return '%s | %s' % (ursache, text_)   # EW8_LADEZIEL_NORMAL_V1
def hand_ende_normal(st, slider, lb_vor, ziel, hg):   # EW8_LADEZIEL_NORMAL_V1: endet die Hand-Sperre in einem Lauf ohne Ziel (Normalzustand), bleibt der Handwert stehen und gilt als gestellt -> Zusatz zum Grund oder None; wirft nie
    try:   # EW8_LADEZIEL_NORMAL_V1: dieselbe Uebernahme wie in hand_sperre mit Politik-Wert (st['zuletzt'] = slider) -- so setzt der naechste Lauf keine neue Sperre und der Morgen-Revert entfaellt (revert_politik)
        if lb_vor and 'latch_bis' not in st and ziel is None and hg is None and slider is not None:   # EW8_LADEZIEL_NORMAL_V1: Sperre in DIESEM Lauf abgelaufen, kein Ziel, Slider lesbar
            st['zuletzt'] = slider   # EW8_LADEZIEL_NORMAL_V1: Hand-Ende ohne guten Wunsch -- der Handwert bleibt (Normalzustand unveraendert)
            return 'Hand-Sperre vorbei; Handwert %g bleibt' % slider   # EW8_LADEZIEL_NORMAL_V1
    except Exception:   # EW8_LADEZIEL_NORMAL_V1
        pass   # EW8_LADEZIEL_NORMAL_V1
    return None   # EW8_LADEZIEL_NORMAL_V1
ENTPRELL_N = 2                 # Laeufe in Folge, bevor der Deckel GESENKT wird (Div. 151)
ENTPRELL_MAX_MIN = 40          # aelterer Kandidat verfaellt (Politik laeuft alle 15 min)


def entprellt(ziel, slider, st, jetzt):
    """ENTPRELL_V1: Absenkung erst nach ENTPRELL_N Laeufen in Folge, Hebung immer sofort.
    Liefert (ziel, zusatzgrund) und pflegt st. Reine Entscheidung, testbar ohne HA (Div. 151)."""
    if ziel is None or slider is None or ziel >= slider:
        st['kandidat'], st['kandidat_n'], st['kandidat_ts'] = None, 0, None
        return ziel, ''
    ts = st.get('kandidat_ts')
    frisch = False
    if ts:
        try:
            frisch = (jetzt - dt.datetime.fromisoformat(ts)).total_seconds() <= ENTPRELL_MAX_MIN * 60
        except (ValueError, TypeError):
            frisch = False
    if frisch and st.get('kandidat') == ziel:
        st['kandidat_n'] = int(st.get('kandidat_n') or 0) + 1
    else:
        st['kandidat'], st['kandidat_n'] = ziel, 1
    st['kandidat_ts'] = jetzt.isoformat()
    if st['kandidat_n'] < ENTPRELL_N:
        return None, 'Absenkung auf %d wartet auf Bestaetigung (%d/%d)' % (
            ziel, st['kandidat_n'], ENTPRELL_N)
    st['kandidat'], st['kandidat_n'], st['kandidat_ts'] = None, 0, None
    return ziel, ''

KURZ = [
    ('Datenfehler',       'keine Daten'),
    ('Plan ist',          'Plan veraltet'),
    ('kein Engpasswert',  'keine Daten'),
    ('Normalzustand',     'bleibt ohne Plan'),   # EW8_LADEZIEL_NORMAL_V1: nach den drei Ursachen ohne Plan der Zeitreihe (deren Kacheltext bleibt), vor allem anderen
    ('Handbetrieb',       'von Hand'),
    ('von Hand',          'von Hand'),
    ('wartet auf Bestaetigung', 'Absenkung wartet'),
    ('in Stufen, zuerst', 'geht in Stufen herunter'),   # AKKU_MITTE_V1
    ('Absenkung',         'Absenkung wartet'),
    ('Netzbezug geplant', 'Netzbezug droht'),
    ('wird knapp',        'wird knapp'),
    ('wenig Luft',        'wenig Luft'),
    ('reichlich Vorrat',  'reichlich Vorrat'),
    ('genug Sonne',       'genug Sonne'),   # AKKU_MITTE_V1: Ladeziel 40 bis 60
    ('normal',            'normal'),
]


def kurzgrund(g):
    """Langgrund -> Kacheltext. Reihenfolge = Prioritaet (Sperren schlagen Politik)."""
    t = g or ''
    for muster, kurz in KURZ:
        if muster in t:
            return kurz
    return 'unklar'


P_NACHHOL_MIN = 20


def politik_faellig(jetzt, st):
    """True im Lauf :10/:25/:40/:55 oder wenn der letzte Politik-Lauf laenger als P_NACHHOL_MIN her ist."""
    if jetzt.minute % 15 == 10:
        return True
    try:
        return (jetzt - dt.datetime.fromisoformat(st.get('politik_lauf'))).total_seconds() > P_NACHHOL_MIN * 60
    except (TypeError, ValueError):
        return True


def absenk_guard(ziel, slider, soc):
    """Nie unter den aktuellen Ladestand senken. AKKU_MITTE_V1 (Paket 57): liegt er ueber dem Wunsch, gilt solange die kleinste Stufe, die nicht unter ihm liegt -- sonst bliebe
    der Slider nach jeder 100 oben, denn bis 50 oder 60 faellt der Akku nachts selten. -> (ziel, zusatzgrund)"""
    if ziel is None or slider is None or ziel >= slider or soc is not None and soc <= ziel:
        return ziel, ''
    st = None if soc is None else next((s for s in Z4_STUFEN if ziel < s < slider and s >= soc), None)
    if st is None:
        return None, 'Absenkung auf %d verschoben (SoC %s > Ziel)' % (ziel, soc)
    return st, 'Absenkung auf %d in Stufen, zuerst %d (SoC %s)' % (ziel, st, soc)


def hand_sperre(st, slider, ziel, jetzt):
    """HANDENDE_V1 (05.10.2026, Betreiber: Variante A). Liefert (ziel, grund); grund None = unveraendert.
    Laeuft die Sperre noch: (None, 'Handbetrieb ...'). Ist sie abgelaufen (06:00): Sperre weg, und hat die
    Politik einen Wert, gilt der Handwert als ihr Ausgangspunkt (st['zuletzt'] = slider) -- so entfaellt der
    Revert auf 80 (revert_politik) und die Politik entscheidet selbst (Hebung sofort, Absenkung erst unter dem
    SoC und entprellt). Ohne Politik-Wert bleibt der Revert der Rueckfall. Ein neuer Handwert sperrt bis 06:00."""
    lb = st.get('latch_bis')
    lb_t = None
    if lb:
        try:
            lb_t = dt.datetime.fromisoformat(lb)
        except (TypeError, ValueError):
            lb_t = None
        if lb_t is not None and jetzt < lb_t:
            return None, 'Handbetrieb - Automatik pausiert bis %s' % str(lb)[11:16]
        st.pop('latch_bis', None)
        if ziel is not None and slider is not None:
            st['zuletzt'] = slider
            return ziel, 'Hand-Sperre vorbei, Politik uebernimmt (Handwert %g)' % slider
        return ziel, None
    if slider is not None and st.get('zuletzt') is not None \
            and slider != st['zuletzt'] and slider != STANDARD:
        st['latch_bis'] = naechster_revert(jetzt).isoformat()   # LATCH_MORGEN v1.1
        return None, 'Slider steht von Hand auf %g - Automatik pausiert bis morgen frueh' % slider
    return ziel, None


def hand_ende_faellig(jetzt, st):
    """HANDENDE_V1: die Politik laeuft im ersten Manager-Lauf nach dem Ende der Hand-Sperre (06:00), nicht
    erst um :10 -- sonst stuende bis dahin der Handwert ohne Entscheidung. Wirft nie."""
    try:
        lb = st.get('latch_bis')
        return bool(lb) and jetzt >= dt.datetime.fromisoformat(lb)
    except Exception:
        return False


def politik_selftest():
    print('== SELFTEST Ladeziel-Politik %s ==' % P_VERSION)
    ok = True
    def chk(n, c):
        nonlocal ok
        print('  [%s] %s' % ('ok' if c else 'FEHLER', n)); ok = ok and c
    chk('7.07 kWh -> 70', politik(7.07, 0.0)[0] == 70)
    chk('4.0 kWh -> 80', politik(4.0, 0.0)[0] == 80)
    chk('2.0 kWh -> 90', politik(2.0, 0.0)[0] == 90)
    chk('0.5 kWh -> 100', politik(0.5, 0.0)[0] == 100)
    chk('Netzbezug schlaegt alles', politik(9.0, 1.5)[0] == 100)
    _kl = {'kennlinie_status': 'OK',
           'engpass_70': 3.91, 'engpass_80': 5.62, 'engpass_90': 6.87, 'engpass_100': 6.87,
           'netz_70': 0.0, 'netz_80': 0.0, 'netz_90': 0.0, 'netz_100': 0.0}
    chk('Fixpunkt TRENNT: alter Weg 70, Fixpunkt 80 (08.09. gemessen)',
        politik(5.62, 0.0)[0] == 70 and entscheide(5.62, 0.0, _kl)[0] == 80)
    _flach = dict(_kl, engpass_70=4.48, engpass_80=4.48, engpass_90=4.48, engpass_100=4.48)
    chk('flache Kennlinie -> wie der alte Weg (11.09. gemessen: 80)',
        entscheide(4.48, 0.0, _flach)[0] == politik(4.48, 0.0)[0] == 80)
    _trag = dict(_kl, engpass_70=5.62, engpass_80=7.32, engpass_90=8.04, engpass_100=8.04)
    chk('70 traegt sich selbst -> 70', entscheide(5.62, 0.0, _trag)[0] == 70)
    _netz = dict(_kl, netz_70=1.5, netz_80=1.5, netz_90=1.5, netz_100=1.5)
    chk('Netzzweig schlaegt auch im Fixpunkt durch', entscheide(9.0, 1.5, _netz)[0] == 100)
    _tot = dict(_kl, kennlinie_status='AUSFALL: Testfall')
    chk('Status nicht OK -> alter Weg UND Grund sichtbar',
        entscheide(5.62, 0.0, _tot)[0] == 70 and 'AUSFALL' in entscheide(5.62, 0.0, _tot)[1])
    chk('Feld fehlt -> alter Weg UND Grund sichtbar',
        entscheide(7.07, 0.0, {'kennlinie_status': 'OK', 'engpass_70': 1.0})[0] == 70
        and 'unvollstaendig' in entscheide(7.07, 0.0, {'kennlinie_status': 'OK',
                                                       'engpass_70': 1.0})[1])
    chk('keine Attribute -> alter Weg', entscheide(2.0, 0.0, None)[0] == 90)
    chk('Kennlinie im Band', all(BAND_LO <= fixpunkt({s: (v, 0.0) for s in STUFEN})[0] <= BAND_HI
                                for v in (0.2, 0.9, 2.5, 4.4, 6.0, 12.0)))
    chk('kein Wert -> None', politik(None, 0.0)[0] is None)
    chk('Band eingehalten', all(BAND_LO <= politik(x, 0)[0] <= BAND_HI
                                for x in (0.1, 2, 4, 9, 40)))
    _st = {}
    _t0 = dt.datetime(2026, 9, 4, 7, 9)
    chk('Absenkung wartet im 1. Lauf', entprellt(70, 80, _st, _t0)[0] is None)
    chk('Absenkung kommt im 2. Lauf', entprellt(70, 80, _st, _t0 + dt.timedelta(minutes=15))[0] == 70)
    chk('Hebung sofort', entprellt(100, 80, {}, _t0)[0] == 100)
    chk('Absenk-Guard: unter dem Wunsch, Hebung und ohne Ziel unveraendert', [absenk_guard(*a_) for a_ in ((60, 100, 58.0), (60, 100, 60), (100, 60, 80.0), (None, 100, 80.0), (60, None, 80.0))]
        == [(60, ''), (60, ''), (100, ''), (None, ''), (60, '')])
    chk('Absenk-Guard: darueber in Stufen, nie unter den Ladestand', [absenk_guard(*a_)[0] for a_ in ((60, 100, 80.0), (60, 100, 79.6), (60, 80, 70.4), (60, 80, 70.0), (50, 70, 50.5), (70, 85.0, 71))]
        == [80, 80, None, 70, 60, 80])
    chk('Absenk-Guard: keine Stufe dazwischen oder kein Ladestand -> bleibt', [absenk_guard(*a_) for a_ in ((70, 100, 95.0), (60, 70, 65.0), (60, 100, None))]
        == [(None, 'Absenkung auf %d verschoben (SoC %s > Ziel)' % x_) for x_ in ((70, 95.0), (60, 65.0), (60, None))])
    _st = {}; _sl, _sv = 100, []   # der Akku faellt ueber Nacht von 84 auf 62 %: der Slider folgt, ohne den Ladestand je zu unterschreiten
    for _i in range(12):
        _so = 84.0 - 2 * _i; _z = entprellt(absenk_guard(60, _sl, _so)[0], _sl, _st, _t0 + dt.timedelta(minutes=15 * _i))[0]
        if _z is not None and _z != _sl:
            _sl = _z; _sv.append((_z, _so))
    chk('Absenk-Guard: Kacheltext', kurzgrund(absenk_guard(60, 100, 80.0)[1] + ' | x') == 'geht in Stufen herunter' and kurzgrund('Absenkung auf 80 wartet auf Bestaetigung (1/2) | ' + absenk_guard(60, 100, 80.0)[1]) == kurzgrund(absenk_guard(70, 100, 95.0)[1]) == 'Absenkung wartet')
    with open(os.path.abspath(__file__), encoding='utf-8') as _fh: chk('Absenk-Guard: der Lauf fragt ihn vor der Entprellung', _fh.read().count('\n    ziel, _ag = absenk_guard(ziel, slider, soc)\n') == 1)
    chk('Absenk-Guard mit Entprellung: 100 -> 90 -> 80 -> 70, je Stufe einmal', [x_[0] for x_ in _sv] == [90, 80, 70] and all(z_ >= s_ for z_, s_ in _sv))
    chk('Kandidat verfaellt nach 90 min', entprellt(70, 80, dict(kandidat=70, kandidat_n=1,
        kandidat_ts=_t0.isoformat()), _t0 + dt.timedelta(minutes=90))[0] is None)
    chk('kein Ziel -> unveraendert', entprellt(None, 80, {}, _t0)[0] is None)
    # Z4_WUNSCH_V1 -- echte Attribute vom 25.09. 07:36 (Sammelblock), feste Zone statt LOKAL
    _tz = dt.timezone(dt.timedelta(hours=2))
    _tj = dt.datetime(2026, 9, 25, 7, 39, tzinfo=_tz)
    def z4w(a, t):
        try:
            return z4_wunsch(a, t)
        except Exception as ex:
            return 'ABSTURZ', repr(ex)
    _va = {'status': 'OK \u00b7 Prognose am Ende 2 Viertel fortgeschrieben', 'z4_status': 'OK',
           'stand': '2026-09-25T07:36+02:00', 'deckel_wunsch': 70, 'deckel_ist': 80,
           'deckel_kennlinie': {'70': 0.0, '80': 0.0, '90': 0.0, '100': 0.0}}
    chk('Z4 echte Werte 25.09. -> 70', z4w(_va, _tj)[0] == 70)
    chk('Z4 Grund traegt das Stufenwort', 'reichlich Vorrat' in z4w(_va, _tj)[1])
    chk('Z4 Text "80" -> 80', z4w(dict(_va, deckel_wunsch='80'), _tj)[0] == 80)
    chk('Z4 float 90.0 -> 90', z4w(dict(_va, deckel_wunsch=90.0), _tj)[0] == 90)
    chk('Z4 100 -> 100 mit Netzwort', z4w(dict(_va, deckel_wunsch=100), _tj)[0] == 100
        and 'Netzbezug geplant' in z4w(dict(_va, deckel_wunsch=100), _tj)[1])
    chk('Z4 75 -> None', z4w(dict(_va, deckel_wunsch=75), _tj)[0] is None)
    chk('Z4 bool -> None', z4w(dict(_va, deckel_wunsch=True), _tj)[0] is None)
    chk('Z4 fehlt -> None', z4w(dict(_va, deckel_wunsch=None), _tj)[0] is None)
    chk('Z4 nan -> None', z4w(dict(_va, deckel_wunsch='nan'), _tj)[0] is None)
    chk('Z4 status Fehlertext -> None mit Grund',
        z4w(dict(_va, status='FEHLER: Regelpruefer'), _tj) == (None, "Verteiler meldet 'FEHLER: Regelpruefer'"))
    chk('Z4 z4_status AUSFALL -> None', z4w(dict(_va, z4_status='AUSFALL: x'), _tj)[0] is None)
    chk('Z4 29 min alt -> 70', z4w(_va, _tj + dt.timedelta(minutes=26))[0] == 70)
    chk('Z4 31 min alt -> None', z4w(_va, _tj + dt.timedelta(minutes=28))[0] is None)
    chk('Z4 Stand in der Zukunft -> None', z4w(_va, _tj - dt.timedelta(minutes=30))[0] is None)
    chk('Z4 stand kaputt -> None', z4w(dict(_va, stand='gestern'), _tj)[0] is None)
    chk('Z4 stand ohne Zone -> None', z4w(dict(_va, stand='2026-09-25T07:36'), _tj)[0] is None)
    chk('Z4 keine Attribute -> None', z4w(None, _tj)[0] is None)
    chk('Z4 Kennlinie kaputt -> trotzdem 70', z4w(dict(_va, deckel_kennlinie={'x': 1}), _tj)[0] == 70)
    chk('Z4 jede Stufe hat ein Wort', all(z in Z4_KURZ for z in Z4_STUFEN))
    chk('Z4 40, 50 und 60 -> gelten (AKKU_MITTE_V1, AKKU_STARK_V1), 30 -> None', [z4w(dict(_va, deckel_wunsch=x_), _tj)[0] for x_ in (40, 50, '60', 30)] == [40, 50, 60, None])
    print('SELFTEST Politik %s' % ('BESTANDEN' if ok else 'FEHLGESCHLAGEN'))
    return ok

# ============================================================================
# KERN: reine Entscheidungsfunktionen (testbar, ohne HA/Gen24)
# ============================================================================
def clamp(v, lo, hi):
    try:
        return max(lo, min(hi, int(round(float(v)))))
    except (TypeError, ValueError):
        return None

def plan_grenze(ziel, last_applied, ist, revert_faellig, baseline):
    """Eine Grenze. Liefert (set_ziel|None, apply_wert|None, last_applied_neu, info)."""
    info = []
    set_ziel = None
    if ziel == last_applied and ist is not None and ist != last_applied:
        set_ziel = ist; ziel = ist; last_applied = ist
        info.append('Hand-Adoption -> %g' % ist)
    if revert_faellig and baseline is not None:
        cur = ist if ist is not None else ziel
        if cur > baseline:
            set_ziel = baseline; ziel = baseline
            info.append('Morgen-Revert -> %d' % baseline)
        else:
            info.append('Revert: schon <= %d' % baseline)
    apply_wert = None
    if ziel != last_applied:
        apply_wert = ziel
        info.append('anwenden %g (war %g)' % (ziel, last_applied))
    if not info:
        info.append('nichts')
    return set_ziel, apply_wert, last_applied, '; '.join(info)

def pruefe_paar(apply_min, apply_max, stand_min, stand_max):
    """min<max MUSS gelten (Tool-Guard). Liefert (ok, eff_min, eff_max, meldung)."""
    eff_min = apply_min if apply_min is not None else stand_min
    eff_max = apply_max if apply_max is not None else stand_max
    if eff_min is None or eff_max is None:
        return True, eff_min, eff_max, ''
    if eff_min >= eff_max:
        return False, eff_min, eff_max, ('ABGELEHNT: min %g >= max %g - Slider korrigieren'
                                         % (eff_min, eff_max))
    return True, eff_min, eff_max, ''

def pruefe_reserve(apply_res, stand_res, eff_max):
    """Notstromreserve muss UNTER dem Deckel liegen, sonst ist nichts nutzbar (Tool-Guard)."""
    eff = apply_res if apply_res is not None else stand_res
    if eff is None or eff_max is None:
        return True, ''
    if eff >= eff_max:
        return False, ('ABGELEHNT: Reserve %g >= max %g - nichts nutzbar' % (eff, eff_max))
    return True, ''

def revert_politik(pst, slider, jetzt, z4_da):
    """REVERT_POLITIK_V1 (02.10.2026): True = der Morgen-Revert fuer max entfaellt, weil der Slider der Wert der
    Ladeziel-Politik ist (Z4_OK da, sie hat ihn gesetzt, ihr letzter Lauf <= 40 min her). Ein Handwert (Slider !=
    zuletzt) wird weiter zurueckgesetzt. Anlass 02.10.: Revert 06:00 -> 80, Politik 06:10 -> 100; der Verteiler-Lauf
    06:06 plante mit 80 und wuenschte eine Entlade-Grenze (Netzbezug 06:17-06:32). Wirft nie; im Zweifel Revert."""
    try:
        if not z4_da or slider is None or pst.get('zuletzt') is None:
            return False
        if int(round(float(pst['zuletzt']))) != int(slider):
            return False
        alter = (jetzt - dt.datetime.fromisoformat(pst['politik_lauf'])).total_seconds()
        return 0 <= alter <= 40 * 60
    except Exception:
        return False

# ============================================================================
# SELFTEST
# ============================================================================
OHNE_DING_TEXT = 'AUS: kein Hausakku an diesem Standort (Platz hausakku leer)'   # OHNE_DING_V1 (v4.7)
TEST_SPERRE = True   # TEST_SPERRE_V1 (22.11.2026, EW10 Teil b, Buendel e1212a): waehrend eines Stellweg-Tests (werkzeug/stellweg_test.py) stellt dieser Manager nichts. Rueckweg: sed -i 's/^TEST_SPERRE = True/TEST_SPERRE = False/' ~/deckel_manager.py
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
        def t(min_, sw='ladeziel', **k):   # TEST_SPERRE_V1
            o = {'fassung': TEST_SPERRE_FASSUNG, 'stellweg': sw, 'von': j_.isoformat(), 'bis': (j_ + dt.timedelta(minutes=min_)).isoformat(), 'pid': 1, 'steller': 'eigen'}   # TEST_SPERRE_V1
            o.update(k); return o   # TEST_SPERRE_V1
        chk_('keine Datei -> (False, None)', test_sperre('ladeziel', d_, j_) == (False, None))   # TEST_SPERRE_V1
        leg(t(12)); g_ = test_sperre('ladeziel', d_, j_)   # TEST_SPERRE_V1
        chk_('gueltig 12 min -> TEST-Zeile %r' % (g_,), g_[0] is True and g_[1] == 'TEST: Stellweg-Test laeuft bis %s -- nichts gestellt' % (j_ + dt.timedelta(minutes=12)).astimezone().strftime('%H:%M'))   # TEST_SPERRE_V1
        leg(t(15)); chk_('genau 15 min voraus -> gilt', test_sperre('ladeziel', d_, j_)[0] is True)   # TEST_SPERRE_V1
        leg(t(15.02)); g_ = test_sperre('ladeziel', d_, j_)   # TEST_SPERRE_V1
        chk_('15 min + 1 s voraus -> ignoriert (zu weit) %r' % (g_,), g_[0] is False and 'mehr als 15 min voraus' in g_[1])   # TEST_SPERRE_V1
        leg(t(240)); chk_('4 h voraus -> ignoriert', test_sperre('ladeziel', d_, j_)[0] is False)   # TEST_SPERRE_V1
        leg(t(0)); g_ = test_sperre('ladeziel', d_, j_)   # TEST_SPERRE_V1
        chk_('bis = jetzt -> abgelaufen %r' % (g_,), g_[0] is False and 'abgelaufen' in g_[1])   # TEST_SPERRE_V1
        leg(t(-30)); chk_('vor 30 min -> abgelaufen', test_sperre('ladeziel', d_, j_)[1].startswith('Test-Datei ignoriert: abgelaufen'))   # TEST_SPERRE_V1
        leg(None, '{kaputt'); g_ = test_sperre('ladeziel', d_, j_)   # TEST_SPERRE_V1
        chk_('kaputtes JSON -> unlesbar %r' % (g_,), g_[0] is False and g_[1].startswith('Test-Datei ignoriert: unlesbar'))   # TEST_SPERRE_V1
        leg([1, 2]); chk_('kein Objekt -> ignoriert', test_sperre('ladeziel', d_, j_) == (False, 'Test-Datei ignoriert: kein Objekt'))   # TEST_SPERRE_V1
        leg(t(5, sw='anders rc=2 ;x')); g_ = test_sperre('ladeziel', d_, j_)   # TEST_SPERRE_V1
        chk_('falscher Stellweg -> ignoriert, Wert nur als Wort %r' % (g_,), g_ == (False, 'Test-Datei ignoriert: falscher Stellweg (andersrc2x)'))   # TEST_SPERRE_V1
        leg(t(5, fassung='STELLWEG_TEST_V0')); chk_('fremde Fassung -> ignoriert', 'fremde Fassung' in test_sperre('ladeziel', d_, j_)[1])   # TEST_SPERRE_V1
        leg(t(5, bis='2026-11-22T12:05:00')); chk_('bis ohne Zone -> ignoriert', test_sperre('ladeziel', d_, j_) == (False, 'Test-Datei ignoriert: bis ohne Zeitzone'))   # TEST_SPERRE_V1
        leg(t(5, bis=True)); chk_('bis bool -> ignoriert', 'kein Text' in test_sperre('ladeziel', d_, j_)[1])   # TEST_SPERRE_V1
        leg(t(5, bis='morgen')); chk_('bis kein Zeitpunkt -> unlesbar', test_sperre('ladeziel', d_, j_)[1].startswith('Test-Datei ignoriert: unlesbar'))   # TEST_SPERRE_V1
        os.remove(p_); os.mkdir(p_)   # TEST_SPERRE_V1
        chk_('test.json ist ein Ordner -> unlesbar, wirft nicht', test_sperre('ladeziel', d_, j_)[1].startswith('Test-Datei ignoriert: unlesbar'))   # TEST_SPERRE_V1
        chk_('Ordner fehlt -> (False, None)', test_sperre('ladeziel', os.path.join(d_, 'fehlt'), j_) == (False, None))   # TEST_SPERRE_V1
    finally:   # TEST_SPERRE_V1
        _sh.rmtree(d_, ignore_errors=True)   # TEST_SPERRE_V1
    return ok_[0]   # TEST_SPERRE_V1
KE_FASSUNG = 'KANAL_ERGEBNIS_V1'   # KANAL_ERGEBNIS_V1: Fassung von ~/treiber/ladeziel/schreiben.json (der letzte Schreibversuch am Gen24: stand, ende, ok, werkzeuge)
KE_DATEI = 'schreiben.json'   # KANAL_ERGEBNIS_V1: neben kanal.json -- den Kanal schreibt die Politik alle 15 min neu, der letzte Versuch muss das ueberleben
KE_LAUF = {'ha': {}, 'politik': None}   # KANAL_ERGEBNIS_V1: dieser Lauf -- je gelesener Entity die Zeit, zu der HA sie zuletzt gemeldet bekam (ke_ha_haken), und (Ziel, Slider) der Politik nach Hand-Sperre, Absenk-Guard und Entprellung
KE_ERLEDIGT = 'erledigt: Ist = Wunsch'   # KANAL_ERGEBNIS_V1: der Abschluss eines stehenden Fehlers ohne neues Schreiben
KE_OFFEN_S = 120   # KANAL_ERGEBNIS_V1: ein Versuch ohne Ergebnis, aelter als das, ist ein abgebrochener Lauf (flock wartet 45 s; die App beendet den Lauf nach 170 s)
def ke_grund(s, n=80):   # KANAL_ERGEBNIS_V1
    # eine Zeile des Werkzeugs fuer den Kanal: druckbares ASCII, keine Adresse, nichts ab einem Zugangswort, hoechstens n Zeichen. Wirft nie.   # KANAL_ERGEBNIS_V1
    try:   # KANAL_ERGEBNIS_V1
        import re as _re   # KANAL_ERGEBNIS_V1
        t_ = ''.join(c_ if 32 <= ord(c_) < 127 else '?' for c_ in ' '.join(str(s).split()))   # KANAL_ERGEBNIS_V1
        t_ = _re.sub(r'[A-Za-z][A-Za-z0-9+.-]*://\S*', '<Adresse>', t_)   # KANAL_ERGEBNIS_V1
        t_ = _re.sub(r'\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?', '<Adresse>', t_)   # KANAL_ERGEBNIS_V1
        i_ = min([t_.lower().find(w_) for w_ in MM_GEHEIM_WORT if w_ in t_.lower()] or [len(t_)])   # KANAL_ERGEBNIS_V1
        return (t_[:i_] + ('***' if i_ < len(t_) else ''))[:n] or '-'   # KANAL_ERGEBNIS_V1
    except Exception:   # KANAL_ERGEBNIS_V1
        return '-'   # KANAL_ERGEBNIS_V1
def ke_lesen(ordner):   # KANAL_ERGEBNIS_V1
    # -> (Versuch, 'ok') | (None, 'fehlt') | (None, 'nicht lesbar (<Art>)'). Liest nur.   # KANAL_ERGEBNIS_V1
    try:   # KANAL_ERGEBNIS_V1
        with open(os.path.join(ordner, KE_DATEI), encoding='utf-8') as f_:   # KANAL_ERGEBNIS_V1
            v_ = json.load(f_)   # KANAL_ERGEBNIS_V1
    except FileNotFoundError:   # KANAL_ERGEBNIS_V1
        return None, 'fehlt'   # KANAL_ERGEBNIS_V1
    except Exception as e_:   # KANAL_ERGEBNIS_V1
        return None, 'nicht lesbar (%s)' % type(e_).__name__   # KANAL_ERGEBNIS_V1
    if not isinstance(v_, dict) or v_.get('fassung') != KE_FASSUNG:   # KANAL_ERGEBNIS_V1
        return None, 'nicht lesbar (fremde Form)'   # KANAL_ERGEBNIS_V1
    return v_, 'ok'   # KANAL_ERGEBNIS_V1
def ke_status(v, wort, jetzt):   # KANAL_ERGEBNIS_V1
    # -> None (kein Versuch bekannt oder der letzte gelang) | '' (ein Versuch laeuft gerade) | 'FEHLER: Schreiben ...' mit der Zeit des Versuchs. Wirft nie.   # KANAL_ERGEBNIS_V1
    try:   # KANAL_ERGEBNIS_V1
        if wort == 'fehlt':   # KANAL_ERGEBNIS_V1
            return None   # KANAL_ERGEBNIS_V1
        if v is None:   # KANAL_ERGEBNIS_V1
            return 'FEHLER: Schreiben am Gen24 -- das Ergebnis des letzten Versuchs ist %s' % wort   # KANAL_ERGEBNIS_V1
        if v.get('ok') is True:   # KANAL_ERGEBNIS_V1
            return None   # KANAL_ERGEBNIS_V1
        if isinstance(v.get('erledigt'), dict) and v['erledigt'].get('grund') == KE_ERLEDIGT and v['erledigt'].get('zu') == v.get('stand'):   # KANAL_ERGEBNIS_V1
            return None   # KANAL_ERGEBNIS_V1
        st_ = dt.datetime.fromisoformat(v.get('stand'))   # KANAL_ERGEBNIS_V1
        wann_ = st_.astimezone(LOKAL).strftime('%d.%m. %H:%M')   # KANAL_ERGEBNIS_V1
        if v.get('ok') is None:   # KANAL_ERGEBNIS_V1
            if abs((jetzt - st_).total_seconds()) < KE_OFFEN_S:   # KANAL_ERGEBNIS_V1
                return ''   # KANAL_ERGEBNIS_V1
            return 'FEHLER: Schreiben am Gen24 ohne Ergebnis seit %s -- der Lauf wurde abgebrochen oder haengt' % wann_   # KANAL_ERGEBNIS_V1
        if v.get('abbruch'):   # KANAL_ERGEBNIS_V1
            return 'FEHLER: Schreiben am Gen24 abgebrochen %s (%s)' % (wann_, test_sperre_wort(v.get('abbruch')))   # KANAL_ERGEBNIS_V1
        wz_ = ['%s rc=%s: %s' % (w_[0], w_[1], w_[2]) for w_ in (v.get('werkzeuge') or []) if w_[1] != 0]   # KANAL_ERGEBNIS_V1
        return ('FEHLER: Schreiben am Gen24 gescheitert %s (%s)' % (wann_, '; '.join(wz_) or 'nicht alle Werkzeuge liefen'))[:280]   # KANAL_ERGEBNIS_V1
    except Exception as e_:   # KANAL_ERGEBNIS_V1
        return 'FEHLER: Schreiben am Gen24 -- das Ergebnis des letzten Versuchs ist nicht lesbar (%s)' % type(e_).__name__   # KANAL_ERGEBNIS_V1
def ke_schreiben(ordner, v):   # KANAL_ERGEBNIS_V1
    os.makedirs(ordner, exist_ok=True)   # KANAL_ERGEBNIS_V1
    datei.atomar_schreiben(os.path.join(ordner, KE_DATEI), json.dumps(v, ensure_ascii=True, sort_keys=True, indent=1))   # KANAL_ERGEBNIS_V1
def ke_kanal(ordner=None, jetzt=None):   # KANAL_ERGEBNIS_V1
    # legt das Ergebnis des letzten Schreibversuchs auf den Kanal: scheiterte er, traegt status den Fehler und status_absicht den Status der Politik;   # KANAL_ERGEBNIS_V1
    # gelang er (oder es gab nie einen), steht wieder der Status der Politik -- Byte fuer Byte, wie sie ihn schrieb. Die Zeit des Kanals (stand) bleibt   # KANAL_ERGEBNIS_V1
    # die der Politik. Ohne Befund und ohne status_absicht wird nichts geschrieben. -> ein Wort ('nichts', 'gesetzt', 'steht', 'zurueck', ...). Wirft nie.   # KANAL_ERGEBNIS_V1
    try:   # KANAL_ERGEBNIS_V1
        o_ = ordner or LZ_ORDNER   # KANAL_ERGEBNIS_V1
        v_, wort_ = ke_lesen(o_)   # KANAL_ERGEBNIS_V1
        f_ = ke_status(v_, wort_, jetzt or dt.datetime.now(dt.timezone.utc))   # KANAL_ERGEBNIS_V1
        if f_ == '':   # KANAL_ERGEBNIS_V1
            return 'laeuft'   # KANAL_ERGEBNIS_V1
        p_ = os.path.join(o_, 'kanal.json')   # KANAL_ERGEBNIS_V1
        try:   # KANAL_ERGEBNIS_V1
            with open(p_, encoding='utf-8') as fh_:   # KANAL_ERGEBNIS_V1
                k_ = json.load(fh_)   # KANAL_ERGEBNIS_V1
        except FileNotFoundError:   # KANAL_ERGEBNIS_V1
            return 'kein Kanal'   # KANAL_ERGEBNIS_V1
        if not isinstance(k_, dict):   # KANAL_ERGEBNIS_V1
            return 'Kanal kein Objekt'   # KANAL_ERGEBNIS_V1
        if f_ is None:   # KANAL_ERGEBNIS_V1
            if 'status_absicht' not in k_:   # KANAL_ERGEBNIS_V1
                return 'nichts'   # KANAL_ERGEBNIS_V1
            k_['status'] = k_.pop('status_absicht')   # KANAL_ERGEBNIS_V1
            k_.pop('schreiben', None)   # KANAL_ERGEBNIS_V1
            w_ = 'zurueck'   # KANAL_ERGEBNIS_V1
        else:   # KANAL_ERGEBNIS_V1
            if k_.get('status') == f_ and 'status_absicht' in k_:   # KANAL_ERGEBNIS_V1
                return 'steht'   # KANAL_ERGEBNIS_V1
            if 'status_absicht' not in k_:   # KANAL_ERGEBNIS_V1
                k_['status_absicht'] = k_.get('status')   # KANAL_ERGEBNIS_V1
            k_['status'] = f_   # KANAL_ERGEBNIS_V1
            k_['schreiben'] = {'stand': (v_ or {}).get('stand'), 'ok': False}   # KANAL_ERGEBNIS_V1
            w_ = 'gesetzt'   # KANAL_ERGEBNIS_V1
        if isinstance(k_.get('sensor'), dict):   # KANAL_ERGEBNIS_V1
            k_['sensor']['state'] = str(k_.get('status'))[:250]   # KANAL_ERGEBNIS_V1
        datei.atomar_schreiben(p_, json.dumps(k_, ensure_ascii=True, sort_keys=True, indent=1))   # KANAL_ERGEBNIS_V1
        return w_   # KANAL_ERGEBNIS_V1
    except Exception as e_:   # KANAL_ERGEBNIS_V1
        return 'FEHLER %s' % type(e_).__name__   # KANAL_ERGEBNIS_V1
def ke_abbruch(ordner, stand, wort):   # KANAL_ERGEBNIS_V1
    # der Lauf endet mit einer Ausnahme, waehrend ein Versuch offen ist: der Versuch gilt als gescheitert (nur das Wort der Ausnahme, nie ihr Text). Wirft nie.   # KANAL_ERGEBNIS_V1
    try:   # KANAL_ERGEBNIS_V1
        v_ = ke_lesen(ordner)[0]   # KANAL_ERGEBNIS_V1
        if v_ is not None and v_.get('ok') is None and v_.get('stand') == stand:   # KANAL_ERGEBNIS_V1
            ke_schreiben(ordner, dict(v_, ok=False, abbruch=str(wort)[:40], ende=dt.datetime.now(dt.timezone.utc).astimezone().isoformat()))   # KANAL_ERGEBNIS_V1
            ke_kanal(ordner)   # KANAL_ERGEBNIS_V1
    except Exception:   # KANAL_ERGEBNIS_V1
        pass   # KANAL_ERGEBNIS_V1
def ke_vor(ordner, erwartet, jetzt=None, grenzen=None):   # KANAL_ERGEBNIS_V1
    # vor dem ersten Werkzeug: der Versuch steht offen in schreiben.json (bricht der Lauf ab, sagt es der naechste); -> stand. Wirft nie.   # KANAL_ERGEBNIS_V1
    try:   # KANAL_ERGEBNIS_V1
        st_ = (jetzt or dt.datetime.now(dt.timezone.utc)).astimezone().isoformat(timespec='seconds')   # KANAL_ERGEBNIS_V1
        ke_schreiben(ordner, {'fassung': KE_FASSUNG, 'stand': st_, 'ende': None, 'ok': None, 'erwartet': int(erwartet), 'werkzeuge': [],   # KANAL_ERGEBNIS_V1
                              'grenzen': [n_ for n_ in ORDER if n_ in (grenzen or ())] or None})   # KANAL_ERGEBNIS_V1
        alt_ = sys.excepthook   # KANAL_ERGEBNIS_V1
        def haken_(typ_, wert_, tb_):   # KANAL_ERGEBNIS_V1
            ke_abbruch(ordner, st_, getattr(typ_, '__name__', '?'))   # KANAL_ERGEBNIS_V1
            alt_(typ_, wert_, tb_)   # KANAL_ERGEBNIS_V1
        sys.excepthook = haken_   # KANAL_ERGEBNIS_V1
        return st_   # KANAL_ERGEBNIS_V1
    except Exception:   # KANAL_ERGEBNIS_V1
        return None   # KANAL_ERGEBNIS_V1
def ke_nach(ordner, stand, erwartet, erg, jetzt=None):   # KANAL_ERGEBNIS_V1
    # nach dem letzten Werkzeug: erg = [(Name, rc, letzte Zeile)] -> ok nur, wenn jedes erwartete Werkzeug lief und rc 0 gab; dann der Kanal. Wirft nie.   # KANAL_ERGEBNIS_V1
    try:   # KANAL_ERGEBNIS_V1
        j_ = (jetzt or dt.datetime.now(dt.timezone.utc)).astimezone().isoformat(timespec='seconds')   # KANAL_ERGEBNIS_V1
        alt_ = ke_lesen(ordner)[0] or {}   # KANAL_ERGEBNIS_V1
        wz_ = [[str(n_)[:40], rc_ if isinstance(rc_, int) and not isinstance(rc_, bool) else str(rc_)[:12], ke_grund(z_)] for n_, rc_, z_ in erg]   # KANAL_ERGEBNIS_V1
        ke_schreiben(ordner, {'fassung': KE_FASSUNG, 'stand': stand or j_, 'ende': (jetzt or dt.datetime.now(dt.timezone.utc)).astimezone().isoformat(), 'ok': bool(wz_) and len(wz_) == erwartet and all(w_[1] == 0 for w_ in wz_),   # KANAL_ERGEBNIS_V1
                              'erwartet': int(erwartet), 'werkzeuge': wz_, 'grenzen': alt_.get('grenzen') if alt_.get('stand') == stand else None})   # KANAL_ERGEBNIS_V1
    except Exception:   # KANAL_ERGEBNIS_V1
        pass   # KANAL_ERGEBNIS_V1
    return ke_kanal(ordner, jetzt)   # KANAL_ERGEBNIS_V1
def ke_ha_haken(c):   # KANAL_ERGEBNIS_V1
    # merkt je gelesenem Zustand /api/states/<Entity>, wann HA ihn zuletzt gemeldet bekam (last_reported, sonst last_updated) -- dieselbe Anfrage, derselbe   # KANAL_ERGEBNIS_V1
    # Rueckgabewert, dieselbe Ausnahme, keine Anfrage mehr; nur ein Eintrag in KE_LAUF['ha'] daneben. Wirft nie.   # KANAL_ERGEBNIS_V1
    try:   # KANAL_ERGEBNIS_V1
        alt_ = c.json   # KANAL_ERGEBNIS_V1
        def json_(pfad, *a_, **k_):   # KANAL_ERGEBNIS_V1
            r_ = alt_(pfad, *a_, **k_)   # KANAL_ERGEBNIS_V1
            try:   # KANAL_ERGEBNIS_V1
                if isinstance(pfad, str) and pfad.startswith('/api/states/') and isinstance(r_, dict):   # KANAL_ERGEBNIS_V1
                    KE_LAUF['ha'][pfad[len('/api/states/'):]] = r_.get('last_reported') or r_.get('last_updated')   # KANAL_ERGEBNIS_V1
            except Exception:   # KANAL_ERGEBNIS_V1
                pass   # KANAL_ERGEBNIS_V1
            return r_   # KANAL_ERGEBNIS_V1
        c.json = json_   # KANAL_ERGEBNIS_V1
    except Exception:   # KANAL_ERGEBNIS_V1
        pass   # KANAL_ERGEBNIS_V1
def ke_erledigt(v, ist_w, ziel_w, anwenden, setz, lauf, kat=None):   # KANAL_ERGEBNIS_V1
    # ist der stehende Fehler v erledigt, ohne dass geschrieben wird? -> (True, {Grenze: Ist}) nur, wenn fuer jede Grenze des gescheiterten Versuchs   # KANAL_ERGEBNIS_V1
    # (ohne Liste: alle drei) gilt: nichts anzuwenden, kein Slider zu setzen, der gelesene Ist = der Wunsch (Slider), und HA bekam diesen Ist NACH dem Ende   # KANAL_ERGEBNIS_V1
    # des Versuchs gemeldet (der Ist ist der Spiegel in HA, nicht das Geraet: nach rc 2 ist das Geraet gesetzt und der Spiegel alt) -- und, geht es um max,   # KANAL_ERGEBNIS_V1
    # die Politik lief in DIESEM Lauf und will genau den Slider-Wert (kein Ziel wegen Hand-Sperre, Absenk-Guard, Entprellung oder Rueckfall: bleibt).   # KANAL_ERGEBNIS_V1
    # Sonst (False, warum nicht). Rechnet nur, wirft nie.   # KANAL_ERGEBNIS_V1
    try:   # KANAL_ERGEBNIS_V1
        gr_ = [n_ for n_ in ORDER if n_ in (v.get('grenzen') or ORDER)] or list(ORDER)   # KANAL_ERGEBNIS_V1
        ende_ = dt.datetime.fromisoformat(v.get('ende') or v.get('stand'))   # KANAL_ERGEBNIS_V1
        for n_ in gr_:   # KANAL_ERGEBNIS_V1
            if anwenden.get(n_) is not None or setz.get(n_) is not None:   # KANAL_ERGEBNIS_V1
                return False, '%s: es ist etwas zu stellen' % n_   # KANAL_ERGEBNIS_V1
            if ist_w.get(n_) is None or ziel_w.get(n_) is None or ist_w[n_] != ziel_w[n_]:   # KANAL_ERGEBNIS_V1
                return False, '%s: Ist %s ungleich Wunsch %s' % (n_, ist_w.get(n_), ziel_w.get(n_))   # KANAL_ERGEBNIS_V1
            z_ = (lauf.get('ha') or {}).get((kat or GRENZEN)[n_]['ist'])   # KANAL_ERGEBNIS_V1
            if not z_ or dt.datetime.fromisoformat(z_) <= ende_:   # KANAL_ERGEBNIS_V1
                return False, '%s: der Spiegel in HA ist nicht nach dem Versuch gemeldet' % n_   # KANAL_ERGEBNIS_V1
        if 'max' in gr_:   # KANAL_ERGEBNIS_V1
            p_ = lauf.get('politik')   # KANAL_ERGEBNIS_V1
            if not (isinstance(p_, tuple) and p_[0] is not None and p_[0] == p_[1] == ziel_w['max']):   # KANAL_ERGEBNIS_V1
                return False, 'max: die Politik hat in diesem Lauf keinen Wunsch gleich dem Slider'   # KANAL_ERGEBNIS_V1
        return True, dict((n_, ist_w[n_]) for n_ in gr_)   # KANAL_ERGEBNIS_V1
    except Exception as e_:   # KANAL_ERGEBNIS_V1
        return False, 'nicht pruefbar (%s)' % type(e_).__name__   # KANAL_ERGEBNIS_V1
def ke_heilen(ordner, ist_w, ziel_w, anwenden, setz, lauf, jetzt=None, kat=None):   # KANAL_ERGEBNIS_V1
    # ein Lauf, in dem nichts ans Werkzeug geht: steht ein Fehler und ist er erledigt (ke_erledigt), haelt schreiben.json den Abschluss fest (erledigt:   # KANAL_ERGEBNIS_V1
    # stand, zu, grund 'erledigt: Ist = Wunsch', ist) und der Kanal ist wieder der der Politik; sonst bleibt alles, wie es ist. -> ein Wort. Wirft nie.   # KANAL_ERGEBNIS_V1
    try:   # KANAL_ERGEBNIS_V1
        j_ = jetzt or dt.datetime.now(dt.timezone.utc)   # KANAL_ERGEBNIS_V1
        v_, wort_ = ke_lesen(ordner)   # KANAL_ERGEBNIS_V1
        if v_ is None or not ke_status(v_, wort_, j_):   # KANAL_ERGEBNIS_V1
            return 'kein stehender Fehler'   # KANAL_ERGEBNIS_V1
        ja_, was_ = ke_erledigt(v_, ist_w, ziel_w, anwenden, setz, lauf, kat)   # KANAL_ERGEBNIS_V1
        if not ja_:   # KANAL_ERGEBNIS_V1
            return 'bleibt: %s' % was_   # KANAL_ERGEBNIS_V1
        ke_schreiben(ordner, dict(v_, erledigt={'stand': j_.astimezone().isoformat(timespec='seconds'), 'zu': v_.get('stand'), 'grund': KE_ERLEDIGT, 'ist': was_}))   # KANAL_ERGEBNIS_V1
        return 'erledigt: %s' % ke_kanal(ordner, j_)   # KANAL_ERGEBNIS_V1
    except Exception as e_:   # KANAL_ERGEBNIS_V1
        return 'FEHLER %s' % type(e_).__name__   # KANAL_ERGEBNIS_V1
def ke_selftest():   # KANAL_ERGEBNIS_V1
    # die Lagen des Schreib-Ergebnisses auf dem Kanal -- nur in einem Wegwerf-Ordner, nie ~/treiber   # KANAL_ERGEBNIS_V1
    print('== SELFTEST Ergebnis des Schreibens im Kanal (KANAL_ERGEBNIS_V1) ==')
    import tempfile as _tf, shutil as _sh   # KANAL_ERGEBNIS_V1
    from basis import treiber_ladeziel as _tl   # KANAL_ERGEBNIS_V1
    ok_ = [True]   # KANAL_ERGEBNIS_V1
    def chk_(n, c):   # KANAL_ERGEBNIS_V1
        print('  [%s] KANAL_ERGEBNIS: %s' % ('ok' if c else 'FEHLER', n)); ok_[0] = ok_[0] and bool(c)   # KANAL_ERGEBNIS_V1
    d_ = _tf.mkdtemp(prefix='ke_')   # KANAL_ERGEBNIS_V1
    haken_vor_ = sys.excepthook   # KANAL_ERGEBNIS_V1
    try:   # KANAL_ERGEBNIS_V1
        j_ = dt.datetime(2026, 12, 8, 13, 0, tzinfo=dt.timezone.utc)   # KANAL_ERGEBNIS_V1
        pk_, ps_ = os.path.join(d_, 'kanal.json'), os.path.join(d_, KE_DATEI)   # KANAL_ERGEBNIS_V1
        def roh_(p):   # KANAL_ERGEBNIS_V1
            with open(p, 'rb') as f_:   # KANAL_ERGEBNIS_V1
                return f_.read()   # KANAL_ERGEBNIS_V1
        def k_():   # KANAL_ERGEBNIS_V1
            return json.loads(roh_(pk_).decode('ascii'))   # KANAL_ERGEBNIS_V1
        def politik_(status='OK: Ladeziel 100 aus der Absicht (Absicht frisch (4 min); Sensor 100, gleich)'):   # KANAL_ERGEBNIS_V1
            _tl.kanal_schreiben({'status': status}, d_)   # KANAL_ERGEBNIS_V1
            o_ = json.loads(roh_(pk_).decode('ascii')); o_['stand'] = (j_ - dt.timedelta(minutes=10)).isoformat(timespec='seconds')   # ein Kanal, den die Politik vor 10 min schrieb   # KANAL_ERGEBNIS_V1
            datei.atomar_schreiben(pk_, json.dumps(o_, ensure_ascii=True, sort_keys=True, indent=1)); return roh_(pk_)   # KANAL_ERGEBNIS_V1
        def versuch_(erg, erwartet=None, t=None, gr=None):   # KANAL_ERGEBNIS_V1
            return ke_nach(d_, ke_vor(d_, len(erg) if erwartet is None else erwartet, t or j_, grenzen=gr), len(erg) if erwartet is None else erwartet, erg, t or j_)   # KANAL_ERGEBNIS_V1
        SOC, BAK = 'gen24_soc_set.py', 'gen24_backup_set.py'   # KANAL_ERGEBNIS_V1
        chk_('kein Kanal, kein Versuch -> nichts angelegt', ke_kanal(d_, j_) == 'kein Kanal' and os.listdir(d_) == [])   # KANAL_ERGEBNIS_V1
        b0_ = politik_()   # KANAL_ERGEBNIS_V1
        chk_('Kanal der Politik, nie ein Versuch -> nichts, Kanal Byte fuer Byte', ke_kanal(d_, j_) == 'nichts' and roh_(pk_) == b0_ and os.listdir(d_) == ['kanal.json'])   # KANAL_ERGEBNIS_V1
        st_ = ke_vor(d_, 1, j_)   # KANAL_ERGEBNIS_V1
        chk_('Versuch laeuft (offen, jung) -> Kanal unberuehrt', ke_kanal(d_, j_ + dt.timedelta(seconds=KE_OFFEN_S - 1)) == 'laeuft' and roh_(pk_) == b0_ and ke_lesen(d_)[0]['ok'] is None)   # KANAL_ERGEBNIS_V1
        w_ = ke_nach(d_, st_, 1, [(SOC, 1, 'WARNUNG: Nachlese weicht ab nach 5 Versuchen - HA-Sync uebersprungen, bitte pruefen.')], j_)   # KANAL_ERGEBNIS_V1
        s1_ = k_()['status']   # KANAL_ERGEBNIS_V1
        chk_('rc 1 -> Kanal nicht OK, mit Zeit, Werkzeug, rc und Grund %r' % s1_[:150],   # KANAL_ERGEBNIS_V1
             w_ == 'gesetzt' and not _tl.T.ist_ok(s1_) and s1_.startswith('FEHLER: Schreiben am Gen24 gescheitert ') and j_.astimezone(LOKAL).strftime('%d.%m. %H:%M') in s1_   # KANAL_ERGEBNIS_V1
             and SOC + ' rc=1: WARNUNG: Nachlese weicht ab' in s1_ and len(s1_) <= 280)   # KANAL_ERGEBNIS_V1
        chk_('rc 1 -> der Status der Politik steht daneben, stand des Kanals bleibt, sensor.state = status',   # KANAL_ERGEBNIS_V1
             k_()['status_absicht'] == json.loads(b0_.decode())['status'] and k_()['stand'] == json.loads(b0_.decode())['stand'] == (j_ - dt.timedelta(minutes=10)).isoformat(timespec='seconds') and k_()['sensor']['state'] == s1_[:250]   # KANAL_ERGEBNIS_V1
             and k_()['schreiben'] == {'stand': st_, 'ok': False})   # KANAL_ERGEBNIS_V1
        b1_ = roh_(pk_); m1_ = os.stat(pk_).st_mtime_ns   # KANAL_ERGEBNIS_V1
        chk_('derselbe Befund noch einmal -> steht, kein Schreiben', ke_kanal(d_, j_ + dt.timedelta(minutes=5)) == 'steht' and roh_(pk_) == b1_ and os.stat(pk_).st_mtime_ns == m1_)   # KANAL_ERGEBNIS_V1
        politik_('OK: Ladeziel 90 aus der Absicht')   # KANAL_ERGEBNIS_V1
        chk_('die Politik schreibt den Kanal neu (OK), kein Schreiben am Gen24 -> der Fehler des letzten Versuchs steht wieder darauf, mit dessen Zeit',   # KANAL_ERGEBNIS_V1
             ke_kanal(d_, j_ + dt.timedelta(minutes=15)) == 'gesetzt' and k_()['status'] == s1_ and k_()['status_absicht'] == 'OK: Ladeziel 90 aus der Absicht'   # KANAL_ERGEBNIS_V1
             and ke_lesen(d_)[0]['stand'] == st_)   # KANAL_ERGEBNIS_V1
        b2_ = politik_('OK: Ladeziel 90 aus der Absicht'); ke_kanal(d_, j_)   # KANAL_ERGEBNIS_V1
        chk_('naechster Versuch rc 0 -> zurueck: Kanal wieder OK, Byte fuer Byte wie von der Politik',   # KANAL_ERGEBNIS_V1
             versuch_([(SOC, 0, 'OK - Gen24 gesetzt, Modell aktuell.')], t=j_ + dt.timedelta(minutes=20)) == 'zurueck' and roh_(pk_) == b2_ and _tl.T.ist_ok(k_()['status'])   # KANAL_ERGEBNIS_V1
             and ke_lesen(d_)[0]['ok'] is True)   # KANAL_ERGEBNIS_V1
        chk_('danach ohne Versuch -> nichts (bleibt OK)', ke_kanal(d_, j_ + dt.timedelta(minutes=25)) == 'nichts' and roh_(pk_) == b2_)   # KANAL_ERGEBNIS_V1
        chk_('rc 2 -> nicht OK mit rc=2', versuch_([(SOC, 2, 'WARNUNG: HA-Sync fehlgeschlagen (HTTP 500) - Gen24 ist gesetzt, Spiegel nicht.')]) == 'gesetzt' and SOC + ' rc=2: ' in k_()['status'])   # KANAL_ERGEBNIS_V1
        versuch_([(SOC, 0, 'OK')])   # KANAL_ERGEBNIS_V1
        chk_('zwei Werkzeuge, das zweite rc 1 -> nicht OK, genannt ist nur das gescheiterte',   # KANAL_ERGEBNIS_V1
             versuch_([(SOC, 0, 'OK'), (BAK, 1, 'abgelehnt')]) == 'gesetzt' and BAK + ' rc=1: abgelehnt' in k_()['status'] and SOC not in k_()['status'])   # KANAL_ERGEBNIS_V1
        versuch_([(SOC, 0, 'OK')])   # KANAL_ERGEBNIS_V1
        chk_('zwei erwartet, nur eines lief (rc 0) -> nicht OK', versuch_([(SOC, 0, 'OK')], erwartet=2) == 'gesetzt' and 'nicht alle Werkzeuge liefen' in k_()['status'])   # KANAL_ERGEBNIS_V1
        versuch_([(SOC, 0, 'OK')])   # KANAL_ERGEBNIS_V1
        chk_('kein Werkzeug lief -> nicht OK', versuch_([], erwartet=1) == 'gesetzt' and ke_lesen(d_)[0]['ok'] is False)   # KANAL_ERGEBNIS_V1
        versuch_([(SOC, 0, 'OK')])   # KANAL_ERGEBNIS_V1
        chk_('rc kein int (None) -> nicht OK', versuch_([(SOC, None, '-')]) == 'gesetzt' and 'rc=None' in k_()['status'])   # KANAL_ERGEBNIS_V1
        versuch_([(SOC, 0, 'OK')]); b3_ = roh_(pk_)   # KANAL_ERGEBNIS_V1
        st2_ = ke_vor(d_, 1, j_)   # KANAL_ERGEBNIS_V1
        chk_('Versuch ohne Ergebnis, %d s alt -> nicht OK (Lauf abgebrochen oder haengt)' % KE_OFFEN_S,   # KANAL_ERGEBNIS_V1
             ke_kanal(d_, j_ + dt.timedelta(seconds=KE_OFFEN_S)) == 'gesetzt' and k_()['status'].startswith('FEHLER: Schreiben am Gen24 ohne Ergebnis seit ') and k_()['status_absicht'].startswith('OK'))   # KANAL_ERGEBNIS_V1
        ke_abbruch(d_, 'anderer Stand', 'ValueError')   # KANAL_ERGEBNIS_V1
        chk_('Abbruch eines anderen Laufs -> der offene Versuch bleibt offen', ke_lesen(d_)[0]['ok'] is None)   # KANAL_ERGEBNIS_V1
        gerufen_ = []   # KANAL_ERGEBNIS_V1
        sys.excepthook = lambda *a_: gerufen_.append(a_[0].__name__)   # KANAL_ERGEBNIS_V1
        versuch_([(SOC, 0, 'OK')]); st3_ = ke_vor(d_, 1, j_)   # KANAL_ERGEBNIS_V1
        sys.excepthook(FileNotFoundError, FileNotFoundError('flock: Zugangswert nie zeigen'), None)   # KANAL_ERGEBNIS_V1
        chk_('Ausnahme waehrend des Versuchs -> nicht OK mit dem Wort der Ausnahme, nie ihrem Text; der alte Haken laeuft weiter',   # KANAL_ERGEBNIS_V1
             k_()['status'].startswith('FEHLER: Schreiben am Gen24 abgebrochen ') and '(FileNotFoundError)' in k_()['status'] and 'Zugangswert' not in roh_(pk_).decode() + roh_(ps_).decode()   # KANAL_ERGEBNIS_V1
             and gerufen_ == ['FileNotFoundError'] and ke_lesen(d_)[0]['ok'] is False)   # KANAL_ERGEBNIS_V1
        sys.excepthook(KeyError, KeyError('x'), None)   # KANAL_ERGEBNIS_V1
        chk_('Ausnahme nach dem Ende des Versuchs -> aendert nichts mehr', ke_lesen(d_)[0]['abbruch'] == 'FileNotFoundError' and gerufen_ == ['FileNotFoundError', 'KeyError'])   # KANAL_ERGEBNIS_V1
        versuch_([(SOC, 0, 'OK')])   # KANAL_ERGEBNIS_V1
        with open(ps_, 'w') as f_:   # KANAL_ERGEBNIS_V1
            f_.write('{kaputt')   # KANAL_ERGEBNIS_V1
        chk_('schreiben.json unlesbar -> nicht OK (nie still OK)', ke_kanal(d_, j_) == 'gesetzt' and 'nicht lesbar (JSONDecodeError)' in k_()['status'])   # KANAL_ERGEBNIS_V1
        with open(ps_, 'w') as f_:   # KANAL_ERGEBNIS_V1
            json.dump({'fassung': 'ANDERS', 'ok': True}, f_)   # KANAL_ERGEBNIS_V1
        chk_('schreiben.json fremde Fassung -> nicht OK', ke_status(*ke_lesen(d_), j_) == 'FEHLER: Schreiben am Gen24 -- das Ergebnis des letzten Versuchs ist nicht lesbar (fremde Form)')   # KANAL_ERGEBNIS_V1
        chk_("ok nur als echtes True: 'ja', 1, False -> nicht OK; True -> None",   # KANAL_ERGEBNIS_V1
             all(str(ke_status({'fassung': KE_FASSUNG, 'stand': j_.isoformat(), 'ok': o_, 'werkzeuge': []}, 'ok', j_)).startswith('FEHLER: Schreiben') for o_ in ('ja', 1, False))   # KANAL_ERGEBNIS_V1
             and ke_status({'fassung': KE_FASSUNG, 'stand': j_.isoformat(), 'ok': True}, 'ok', j_) is None)   # KANAL_ERGEBNIS_V1
        chk_('stand kein Zeitpunkt -> nicht OK, wirft nicht', ke_status({'fassung': KE_FASSUNG, 'stand': 'gestern', 'ok': False}, 'ok', j_).startswith('FEHLER: Schreiben am Gen24 -- '))   # KANAL_ERGEBNIS_V1
        os.remove(ps_); politik_()   # KANAL_ERGEBNIS_V1
        with open(pk_, 'w') as f_:   # KANAL_ERGEBNIS_V1
            json.dump({'fassung': 'TREIBER_LADEZIEL_V1', 'stellweg': 'ladeziel', 'stand': j_.isoformat(), 'status': 'OK: Minimal'}, f_)   # KANAL_ERGEBNIS_V1
        chk_('Kanal in Minimalform (ohne sensor) -> rc 1 steht darauf, rc 0 nimmt ihn zurueck',   # KANAL_ERGEBNIS_V1
             versuch_([(SOC, 1, '-')]) == 'gesetzt' and k_()['status'].startswith('FEHLER: Schreiben') and versuch_([(SOC, 0, 'OK')]) == 'zurueck' and k_()['status'] == 'OK: Minimal' and 'sensor' not in k_())   # KANAL_ERGEBNIS_V1
        with open(pk_, 'w') as f_:   # KANAL_ERGEBNIS_V1
            f_.write('[1]')   # KANAL_ERGEBNIS_V1
        chk_('Kanal kein Objekt bzw. unlesbar -> bleibt, wie er ist; wirft nicht', versuch_([(SOC, 1, '-')]) == 'Kanal kein Objekt' and roh_(pk_) == b'[1]')   # KANAL_ERGEBNIS_V1
        g_ = ke_grund('POST http://192.0.2.9:80/api?x=1 -> 198.51.100.5:8080 abgelehnt')   # KANAL_ERGEBNIS_V1
        chk_('Grund ohne Adresse %r' % g_, g_ == 'POST <Adresse> -> <Adresse> abgelehnt')   # KANAL_ERGEBNIS_V1
        g_ = ke_grund('Login abgelehnt ' + 'Pass' + 'wort=hunter2 fuer user')   # KANAL_ERGEBNIS_V1
        chk_('Grund endet vor einem Zugangswort %r' % g_, g_ == 'Login abgelehnt ***' and 'hunter2' not in g_)   # KANAL_ERGEBNIS_V1
        chk_('Grund: eine Zeile, druckbar, hoechstens 80 Zeichen; leer -> -', ke_grund('a\n b\tc ' + 'x' * 200) == ('a b c ' + 'x' * 200)[:80] and ke_grund('grün') == 'gr?n' and ke_grund('') == '-' and ke_grund(None) == 'None')   # KANAL_ERGEBNIS_V1
        # --- ein stehender Fehler endet ohne neues Schreiben nur, wenn der Ist dem Wunsch gleicht (erledigt: Ist = Wunsch) ---   # KANAL_ERGEBNIS_V1
        KAT_ = dict((n_, {'ist': 'e.' + n_}) for n_ in ORDER)   # KANAL_ERGEBNIS_V1
        W_ = {'min': 10, 'max': 80.0, 'reserve': 15}   # KANAL_ERGEBNIS_V1
        N_ = dict((n_, None) for n_ in ORDER)   # KANAL_ERGEBNIS_V1
        j2_ = j_ + dt.timedelta(minutes=30)   # KANAL_ERGEBNIS_V1
        def frisch_(*namen, **k):   # KANAL_ERGEBNIS_V1
            return {'ha': dict(('e.' + n_, (j_ + dt.timedelta(seconds=k.get('s', 1))).isoformat()) for n_ in namen), 'politik': k.get('politik', (80, 80.0))}   # KANAL_ERGEBNIS_V1
        def steht_(gr=('max',), erg=None):   # KANAL_ERGEBNIS_V1
            if os.path.exists(ps_):   # KANAL_ERGEBNIS_V1
                os.remove(ps_)   # KANAL_ERGEBNIS_V1
            b_ = politik_()   # KANAL_ERGEBNIS_V1
            versuch_(erg or [(SOC, 1, 'WARNUNG: x')], gr=gr)   # KANAL_ERGEBNIS_V1
            return b_, roh_(pk_), roh_(ps_)   # KANAL_ERGEBNIS_V1
        def heil_(lauf, ist=None, ziel=None, anw=None, setz=None):   # KANAL_ERGEBNIS_V1
            return ke_heilen(d_, dict(W_, **(ist or {})), dict(W_, **(ziel or {})), dict(N_, **(anw or {})), dict(N_, **(setz or {})), lauf, j2_, KAT_)   # KANAL_ERGEBNIS_V1
        b_, bk_, bs_ = steht_()   # KANAL_ERGEBNIS_V1
        r_ = heil_(frisch_('max'))   # KANAL_ERGEBNIS_V1
        s_ = json.loads(roh_(ps_).decode('ascii'))   # KANAL_ERGEBNIS_V1
        chk_('nichts zu schreiben, Ist = Wunsch, Spiegel nach dem Versuch gemeldet, die Politik will den Slider-Wert -> der Fehler endet: Kanal wieder der der Politik (%s)' % r_,   # KANAL_ERGEBNIS_V1
             r_ == 'erledigt: zurueck' and roh_(pk_) == b_ and _tl.T.ist_ok(k_()['status']))   # KANAL_ERGEBNIS_V1
        chk_('schreiben.json haelt den Abschluss fest: Zeit, zu welchem Versuch, %r, der Ist; der Versuch selbst bleibt lesbar (ok false, Werkzeug, rc)' % KE_ERLEDIGT,   # KANAL_ERGEBNIS_V1
             s_['erledigt'] == {'stand': j2_.astimezone().isoformat(timespec='seconds'), 'zu': s_['stand'], 'grund': 'erledigt: Ist = Wunsch', 'ist': {'max': 80.0}}   # KANAL_ERGEBNIS_V1
             and s_['ok'] is False and s_['werkzeuge'][0][:2] == [SOC, 1] and s_['grenzen'] == ['max'])   # KANAL_ERGEBNIS_V1
        chk_('danach: kein stehender Fehler mehr, ein Lauf mehr aendert nichts', heil_(frisch_('max')) == 'kein stehender Fehler' and ke_kanal(d_, j2_) == 'nichts' and roh_(pk_) == b_)   # KANAL_ERGEBNIS_V1
        chk_('ein neuer gescheiterter Versuch nach dem Abschluss steht wieder als Fehler', versuch_([(SOC, 1, '-')], gr=['max']) == 'gesetzt' and 'erledigt' not in ke_lesen(d_)[0])   # KANAL_ERGEBNIS_V1
        for name_, lauf_, kw_ in (   # KANAL_ERGEBNIS_V1
                ('die Politik hat kein Ziel (Entprellung, Hand-Sperre, Absenk-Guard, Rueckfall)', frisch_('max', politik=(None, 80.0)), {}),   # KANAL_ERGEBNIS_V1
                ('die Politik lief in diesem Lauf nicht', frisch_('max', politik=None), {}),   # KANAL_ERGEBNIS_V1
                ('die Politik will einen anderen Wert als den Slider', frisch_('max', politik=(70, 80.0)), {}),   # KANAL_ERGEBNIS_V1
                ('der Spiegel in HA wurde zuletzt VOR dem Versuch gemeldet', frisch_('max', s=-60), {}),   # KANAL_ERGEBNIS_V1
                ('der Spiegel wurde genau zum Ende des Versuchs gemeldet (nicht danach)', frisch_('max', s=0), {}),   # KANAL_ERGEBNIS_V1
                ('HA nennt keine Zeit fuer den Spiegel', frisch_('min'), {}),   # KANAL_ERGEBNIS_V1
                ('die Zeit des Spiegels ist kein Zeitpunkt', {'ha': {'e.max': 'gestern'}, 'politik': (80, 80.0)}, {}),   # KANAL_ERGEBNIS_V1
                ('die Zeit des Spiegels hat keine Zone', {'ha': {'e.max': (j_ + dt.timedelta(hours=3)).replace(tzinfo=None).isoformat()}, 'politik': (80, 80.0)}, {}),   # KANAL_ERGEBNIS_V1
                ('Ist ungleich Wunsch', frisch_('max'), {'ist': {'max': 90.0}}),   # KANAL_ERGEBNIS_V1
                ('Ist nicht lesbar', frisch_('max'), {'ist': {'max': None}}),   # KANAL_ERGEBNIS_V1
                ('etwas waere anzuwenden (z. B. vom Paar-Guard abgelehnt)', frisch_('max'), {'anw': {'max': 80.0}}),   # KANAL_ERGEBNIS_V1
                ('der Slider wird in diesem Lauf nachgezogen (Hand-Adoption)', frisch_('max'), {'setz': {'max': 80.0}})):   # KANAL_ERGEBNIS_V1
            b_, bk_, bs_ = steht_()   # KANAL_ERGEBNIS_V1
            r_ = heil_(lauf_, **kw_)   # KANAL_ERGEBNIS_V1
            chk_('bleibt stehen: %s (%s)' % (name_, r_[:70]), r_.startswith(('bleibt: ', 'FEHLER')) and roh_(pk_) == bk_ and roh_(ps_) == bs_ and ke_kanal(d_, j2_) == 'steht')   # KANAL_ERGEBNIS_V1
        b_, bk_, bs_ = steht_(gr=('reserve',), erg=[(BAK, 1, 'abgelehnt')])   # KANAL_ERGEBNIS_V1
        chk_('Versuch nur an der Reserve: endet ohne die Politik, sobald Ist = Wunsch und der Spiegel der Reserve frisch ist', heil_(frisch_('reserve', politik=None)) == 'erledigt: zurueck' and roh_(pk_) == b_)   # KANAL_ERGEBNIS_V1
        b_, bk_, bs_ = steht_(gr=('reserve',), erg=[(BAK, 1, 'abgelehnt')])   # KANAL_ERGEBNIS_V1
        chk_('Versuch nur an der Reserve: ein frischer Spiegel von max allein reicht nicht', heil_(frisch_('max')).startswith('bleibt: reserve: ') and roh_(pk_) == bk_)   # KANAL_ERGEBNIS_V1
        b_, bk_, bs_ = steht_(gr=None)   # KANAL_ERGEBNIS_V1
        chk_('Versuch ohne Liste der Grenzen: alle drei zaehlen -- nur max frisch bleibt, alle drei frisch endet',   # KANAL_ERGEBNIS_V1
             heil_(frisch_('max')).startswith('bleibt: min: ') and roh_(ps_) == bs_ and heil_(frisch_('min', 'max', 'reserve')) == 'erledigt: zurueck' and roh_(pk_) == b_)   # KANAL_ERGEBNIS_V1
        os.remove(ps_); b_ = politik_(); st4_ = ke_vor(d_, 1, j_, grenzen=['max']); ke_kanal(d_, j_ + dt.timedelta(minutes=5))   # KANAL_ERGEBNIS_V1
        chk_('ein Versuch ohne Ergebnis (Lauf abgebrochen) endet genauso', k_()['status'].startswith('FEHLER: Schreiben am Gen24 ohne Ergebnis') and heil_(frisch_('max')) == 'erledigt: zurueck' and roh_(pk_) == b_)   # KANAL_ERGEBNIS_V1
        s_ = json.loads(roh_(ps_).decode('ascii')); s_['erledigt']['zu'] = 'ein anderer Versuch'   # KANAL_ERGEBNIS_V1
        chk_('ein Abschluss, der zu einem anderen Versuch gehoert, zaehlt nicht', str(ke_status(s_, 'ok', j2_)).startswith('FEHLER: Schreiben am Gen24 ohne Ergebnis'))   # KANAL_ERGEBNIS_V1
        os.remove(ps_); b_ = politik_()   # KANAL_ERGEBNIS_V1
        chk_('kein Versuch bekannt bzw. der letzte gelang -> nichts angelegt, nichts geaendert',   # KANAL_ERGEBNIS_V1
             heil_(frisch_('max')) == 'kein stehender Fehler' and not os.path.exists(ps_) and versuch_([(SOC, 0, 'OK')], gr=['max']) == 'nichts' and heil_(frisch_('max')) == 'kein stehender Fehler' and 'erledigt' not in ke_lesen(d_)[0])   # KANAL_ERGEBNIS_V1
        class Ha_:   # KANAL_ERGEBNIS_V1
            def __init__(s_): s_.n = 0   # KANAL_ERGEBNIS_V1
            def json(s_, pfad, daten=None):   # KANAL_ERGEBNIS_V1
                s_.n += 1   # KANAL_ERGEBNIS_V1
                if pfad.endswith('/tot'):   # KANAL_ERGEBNIS_V1
                    raise OSError('tot')   # KANAL_ERGEBNIS_V1
                return {'state': '80', 'last_updated': 'U', 'last_reported': 'R'} if pfad.endswith('/a') else {'state': '5', 'last_updated': 'U'} if pfad.endswith('/b') else [1]   # KANAL_ERGEBNIS_V1
        h_ = Ha_(); ha_vor_ = dict(KE_LAUF['ha']); KE_LAUF['ha'].clear(); ke_ha_haken(h_)   # KANAL_ERGEBNIS_V1
        try:   # KANAL_ERGEBNIS_V1
            h_.json('/api/states/tot'); wurf_ = False   # KANAL_ERGEBNIS_V1
        except OSError:   # KANAL_ERGEBNIS_V1
            wurf_ = True   # KANAL_ERGEBNIS_V1
        chk_('Haken am HA-Leser: derselbe Rueckgabewert, dieselbe Ausnahme, keine Anfrage mehr; gemerkt last_reported, sonst last_updated, nur fuer /api/states/',   # KANAL_ERGEBNIS_V1
             h_.json('/api/states/a') == {'state': '80', 'last_updated': 'U', 'last_reported': 'R'} and h_.json('/api/states/b', None)['state'] == '5' and h_.json('/api/x') == [1]   # KANAL_ERGEBNIS_V1
             and wurf_ and h_.n == 4 and KE_LAUF['ha'] == {'a': 'R', 'b': 'U'})   # KANAL_ERGEBNIS_V1
        KE_LAUF['ha'].clear(); KE_LAUF['ha'].update(ha_vor_)   # KANAL_ERGEBNIS_V1
        _sh.rmtree(d_, ignore_errors=True)   # KANAL_ERGEBNIS_V1
        chk_('Ordner fehlt -> ke_kanal und ke_abbruch werfen nicht, ke_vor legt ihn an', ke_kanal(d_, j_) == 'kein Kanal' and ke_abbruch(d_, 'x', 'y') is None and ke_vor(d_, 1, j_) is not None and os.path.exists(ps_))   # KANAL_ERGEBNIS_V1
    finally:   # KANAL_ERGEBNIS_V1
        sys.excepthook = haken_vor_   # KANAL_ERGEBNIS_V1
        _sh.rmtree(d_, ignore_errors=True)   # KANAL_ERGEBNIS_V1
    return ok_[0]   # KANAL_ERGEBNIS_V1
OHNE_STELLWEG_TEXT = 'AUS: kein Stellweg am Hausakku an diesem Standort (Baustein hausakku aus)'   # STELLWEG_DM_V1 (v4.8)
def ohne_ding():   # OHNE_DING_V1 (v4.7, Block U2a)
    """OHNE_DING_V1: -> OHNE_DING_TEXT, wenn am Platz hausakku kein Ding steht, sonst None. Gefragt wird der Standort (basis.anlage.hat_platz,
    dieselbe Frage wie im Verteiler), nie HA. Wirft nie: ein unlesbarer Standort ist nie 'kein Ding' -- dann der heutige Weg."""
    try:
        if not basis_anlage.hat_platz('hausakku'):
            return OHNE_DING_TEXT
        if basis_anlage.hat('hausakku'):
            return None
        return None if basis_anlage.pruefe() else OHNE_STELLWEG_TEXT   # STELLWEG_DM_V1 (v4.8): Baustein aus -> wie ohne Ding, nur ohne Befund im Standort; KeyError (Katalog ohne ihn) -> None
    except Exception:
        return None

def selftest():
    print('== SELFTEST deckel_manager %s ==' % VERSION)
    ok = True
    def chk(name, cond):
        nonlocal ok
        print('  [%s] %s' % ('ok' if cond else 'FEHLER', name)); ok = ok and cond
    B = GRENZEN['max']['baseline']
    # --- max (mit Revert) ---
    s = plan_grenze(80, 80, 80, False, B)
    chk('max unveraendert -> nichts', s[0] is None and s[1] is None)
    s = plan_grenze(100, 80, 80, False, B)
    chk('max Slider 80->100 -> Apply 100', s[1] == 100 and s[0] is None)
    s = plan_grenze(100, 100, 90, False, B)
    chk('max Hand-Verstellung -> Slider zieht auf 90', s[0] == 90 and s[1] is None and s[2] == 90)
    s = plan_grenze(100, 100, 100, True, B)
    chk('max Revert faellig -> Slider 80 + Apply 80', s[0] == 80 and s[1] == 80)
    s = plan_grenze(80, 80, 80, True, B)
    chk('max Revert, schon 80 -> kein Apply', s[1] is None)
    # --- min (OHNE Revert - Notstromreserve!) ---
    s = plan_grenze(30, 5, 5, False, None)
    chk('min Slider 5->30 -> Apply 30', s[1] == 30)
    s = plan_grenze(30, 30, 30, True, None)
    chk('min Revert-Fenster -> KEIN Revert (set-and-hold)', s[0] is None and s[1] is None)
    s = plan_grenze(30, 30, 20, False, None)
    chk('min Hand-Verstellung -> Slider zieht auf 20', s[0] == 20 and s[2] == 20)
    # --- Paar-Guard ---
    o, a, b, m = pruefe_paar(90, None, 5, 80)
    chk('min 90 vs max 80 -> abgelehnt', o is False and 'ABGELEHNT' in m)
    o, a, b, m = pruefe_paar(30, 100, 5, 80)
    chk('min 30 / max 100 -> ok', o is True and a == 30 and b == 100)
    o, a, b, m = pruefe_paar(None, 100, 5, 80)
    chk('nur max geaendert -> ok, eff_min bleibt Stand', o is True and a == 5 and b == 100)
    # --- Reserve (OHNE Revert - Notstrom!) ---
    s = plan_grenze(30, 5, 5, False, None)
    chk('reserve Slider 5->30 -> Apply 30', s[1] == 30)
    s = plan_grenze(30, 30, 30, True, None)
    chk('reserve Revert-Fenster -> KEIN Revert (Notstrom!)', s[0] is None and s[1] is None)
    o, m = pruefe_reserve(95, 5, 95)
    chk('reserve 95 vs max 95 -> abgelehnt', o is False and 'ABGELEHNT' in m)
    o, m = pruefe_reserve(30, 5, 95)
    chk('reserve 30 / max 95 -> ok', o is True)
    chk('clamp reserve: 2->5, 99->95, 30->30', clamp(2, 5, 95) == 5
        and clamp(99, 5, 95) == 95 and clamp(30, 5, 95) == 30)
    # --- Clamps ---
    chk('clamp max: 15->20, 120->100, 87->87', clamp(15, 20, 100) == 20
        and clamp(120, 20, 100) == 100 and clamp(87, 20, 100) == 87)
    chk('clamp min: -5->0, 80->60, 30->30', clamp(-5, 0, 60) == 0
        and clamp(80, 0, 60) == 60 and clamp(30, 0, 60) == 30)
    chk('clamp Unsinn -> None', clamp('x', 0, 60) is None)
    # --- POLITIK_IM_MANAGER_V1: Takt der Politik ---
    _t = dt.datetime(2026, 9, 29, 20, 10)
    chk('Politik faellig :10', politik_faellig(_t, {'politik_lauf': (_t - dt.timedelta(minutes=5)).isoformat()}))
    chk('Politik faellig :55', politik_faellig(_t.replace(minute=55), {'politik_lauf': _t.replace(minute=50).isoformat()}))
    chk('Politik nicht faellig :15 (letzter Lauf :10)', not politik_faellig(_t.replace(minute=15), {'politik_lauf': _t.isoformat()}))
    chk('Politik nicht faellig :30 (20 min her)', not politik_faellig(_t.replace(minute=30), {'politik_lauf': _t.isoformat()}))
    chk('Politik holt nach :35 (25 min her)', politik_faellig(_t.replace(minute=35), {'politik_lauf': _t.isoformat()}))
    chk('Politik ohne Zustand faellig', politik_faellig(_t.replace(minute=15), {}))
    chk('Politik mit kaputtem Zustand faellig', politik_faellig(_t.replace(minute=15), {'politik_lauf': 'gestern'}))
    _tr = dt.datetime(2026, 10, 2, 6, 0, 2)
    _pr = {'zuletzt': 100, 'politik_lauf': '2026-10-02T05:55:01'}
    chk('REVERT_POLITIK_V1: Politik-Wert 100, Lauf 5 min her -> Revert entfaellt', revert_politik(_pr, 100, _tr, True) is True)
    chk('REVERT_POLITIK_V1: Handwert 90 (Politik setzte 100) -> Revert bleibt', revert_politik(_pr, 90, _tr, True) is False)
    chk('REVERT_POLITIK_V1: Politik-Lauf 2 h her -> Revert bleibt', revert_politik(dict(_pr, politik_lauf='2026-10-02T04:00:00'), 100, _tr, True) is False)
    chk('REVERT_POLITIK_V1: ohne Z4_OK -> Revert bleibt', revert_politik(_pr, 100, _tr, False) is False)
    chk('REVERT_POLITIK_V1: kaputter Zustand -> Revert bleibt', revert_politik({'zuletzt': 'x', 'politik_lauf': 'gestern'}, 100, _tr, True) is False
        and revert_politik({}, 100, _tr, True) is False and revert_politik(_pr, None, _tr, True) is False)
    # --- HANDENDE_V1 (05.10.2026) ---
    _tz = dt.timezone(dt.timedelta(hours=2))
    _h6 = dt.datetime(2026, 10, 6, 6, 0, 1, tzinfo=_tz)
    _lb = dt.datetime(2026, 10, 6, 6, 0, tzinfo=_tz).isoformat()
    _s = {'zuletzt': 70, 'latch_bis': _lb}
    chk('HANDENDE: Sperre laeuft 05:55 -> pausiert', hand_sperre(dict(_s), 100, 80, _h6 - dt.timedelta(minutes=5))[0] is None)
    _s = {'zuletzt': 70, 'latch_bis': _lb}
    _r = hand_sperre(_s, 100, 80, _h6)
    chk('HANDENDE: 06:00 Handwert 100, Politik 80 -> Ziel 80, Sperre weg, zuletzt 100',
        _r[0] == 80 and 'latch_bis' not in _s and _s['zuletzt'] == 100 and 'vorbei' in _r[1])
    chk('HANDENDE: danach entfaellt der 80er-Revert (Politik-Lauf jetzt)',
        revert_politik(dict(_s, politik_lauf=_h6.isoformat()), 100, _h6, True) is True)
    _s = {'zuletzt': 70, 'latch_bis': _lb}
    _r = hand_sperre(_s, 100, None, _h6)
    chk('HANDENDE: ohne Politik-Wert -> Sperre weg, zuletzt bleibt, Revert 80 als Rueckfall',
        _r == (None, None) and 'latch_bis' not in _s and _s['zuletzt'] == 70
        and revert_politik(dict(_s, politik_lauf=_h6.isoformat()), 100, _h6, True) is False)
    _s = {'zuletzt': 70}
    _r = hand_sperre(_s, 90, 70, _h6 + dt.timedelta(hours=3))
    chk('HANDENDE: neuer Handwert 90 -> Sperre bis morgen 06:00',
        _r[0] is None and _s.get('latch_bis', '').startswith('2026-10-07T06:00'))
    chk('HANDENDE: kein Handwert -> unveraendert', hand_sperre({'zuletzt': 70}, 70, 80, _h6) == (80, None))
    chk('HANDENDE: Handwert 80 (Standard) sperrt nicht', hand_sperre({'zuletzt': 70}, 80, 70, _h6) == (70, None))
    _s = {'zuletzt': 70, 'latch_bis': 'kaputt'}
    chk('HANDENDE: kaputte Sperre -> wie abgelaufen, kein Absturz',
        hand_sperre(_s, 100, 80, _h6)[0] == 80 and 'latch_bis' not in _s)
    chk('HANDENDE: Politik laeuft 06:00:01 nach Sperr-Ende', hand_ende_faellig(_h6, {'latch_bis': _lb}))
    chk('HANDENDE: nicht 05:55', not hand_ende_faellig(_h6 - dt.timedelta(minutes=5), {'latch_bis': _lb}))
    chk('HANDENDE: ohne Sperre nicht', not hand_ende_faellig(_h6, {}))
    chk('HANDENDE: kaputte Sperre wirft nicht', hand_ende_faellig(_h6, {'latch_bis': 'x'}) is False)
    # --- GEN24_SPERRE_V1 (v4.2) ---
    _ta = tool_aufruf('/root/gen24_soc_set.py', ['--max', '90'], '/root/wp/bin/python')
    chk('GEN24_SPERRE: Werkzeug unter flock -w 45 ~/gen24.lock, Argumente wie vorher',
        _ta == ['flock', '-w', '45', GEN24_SPERRE, '/root/wp/bin/python', '/root/gen24_soc_set.py', '--max', '90', '--apply'] and GEN24_SPERRE.endswith('/gen24.lock'))
    import tempfile as _tf, fcntl as _fc, shutil as _sh
    _d = _tf.mkdtemp(prefix='deckel_st_'); _lp = os.path.join(_d, 'g.lock')
    try:
        _h = open(_lp, 'a'); _fc.flock(_h, _fc.LOCK_EX)
        _r1 = subprocess.run(['flock', '-w', '0.5', _lp, sys.executable, '-c', 'print(1)'], capture_output=True, text=True)
        _h.close()
        _r2 = subprocess.run(['flock', '-w', '0.5', _lp, sys.executable, '-c', 'print(1)'], capture_output=True, text=True)
        chk('GEN24_SPERRE: belegt -> rc 1 ohne Lauf, frei -> rc 0 mit Lauf', _r1.returncode == 1 and _r1.stdout == '' and _r2.returncode == 0 and _r2.stdout.strip() == '1')
    finally:
        _sh.rmtree(_d, ignore_errors=True)
    # --- STATE_ATOMAR_V1 (v4.4, Div. 305) ---
    _src = open(os.path.abspath(__file__), encoding='utf-8').read()
    chk('STATE_ATOMAR: kein json.dump in eine offene Datei, drei atomare Schreibstellen',
        _src.count('json.dump(ST, ' + 'open(') == 0
        and sorted(_z.strip().split('(')[1].split(',')[0] for _z in _src.splitlines()
                   if _z.strip().startswith('datei.atomar_schreiben(') and _z.rstrip().endswith('# STATE_ATOMAR_V1')) == ['P_STATE', 'STATE', 'STATE'])
    _d = _tf.mkdtemp(prefix='deckel_st_'); _sp = os.path.join(_d, 'state.json')
    try:
        datei.atomar_schreiben(_sp, json.dumps({'a': 1}, indent=1))
        _alt_rep = os.replace
        def _kaputt(*_a, **_k):
            raise OSError('gestellt: Abbruch beim Tausch')
        os.replace = _kaputt
        try:
            datei.atomar_schreiben(_sp, json.dumps({'a': 2, 'lang': 'x' * 5000}, indent=1))
            _wurf = False
        except OSError:
            _wurf = True
        finally:
            os.replace = _alt_rep
        chk('STATE_ATOMAR: Abbruch beim Schreiben laesst den alten Stand ganz und keinen Rest',
            _wurf and json.load(open(_sp)) == {'a': 1} and os.listdir(_d) == ['state.json'])
        datei.atomar_schreiben(_sp, json.dumps({'a': 3}, indent=1))
        chk('STATE_ATOMAR: Inhalt byte-gleich wie json.dump(indent=1)', open(_sp).read() == json.dumps({'a': 3}, indent=1))
    finally:
        _sh.rmtree(_d, ignore_errors=True)
    # OHNE_DING_V1 (v4.7, Block U2a): die eine Stelle fragt den Standort, nie HA; ein unlesbarer Standort ist nie 'kein Ding'
    _hp0, _h0 = basis_anlage.hat_platz, basis_anlage.hat
    try:
        basis_anlage.hat_platz = lambda p_: True; basis_anlage.hat = lambda b_: True
        chk('v4.7 OHNE_DING: Ding am Platz hausakku -> None (der heutige Weg)', ohne_ding() is None)
        basis_anlage.hat_platz = lambda p_: p_ != 'hausakku'
        chk('v4.7 OHNE_DING: kein Ding am Platz hausakku -> AUS-Zeile %r' % (ohne_ding(),), str(ohne_ding()).startswith('AUS: kein ') and 'an diesem Standort' in str(ohne_ding()))
        def _wirft_v(p_):
            raise ValueError('dinge fehlerhaft')
        def _wirft_k(p_):
            raise KeyError(p_)
        def _wirft_f(p_):
            raise FileNotFoundError(p_)
        for _w in (_wirft_v, _wirft_k, _wirft_f):
            basis_anlage.hat_platz = _w
            chk('v4.7 OHNE_DING: Standort unlesbar (%s) -> None, nie kein Ding' % _w.__name__, ohne_ding() is None)
        _gefragt = []
        basis_anlage.hat_platz = lambda p_: _gefragt.append(p_) or True
        ohne_ding()
        chk('v4.7 OHNE_DING: gefragt wird genau der Platz hausakku %s' % (_gefragt,), _gefragt == ['hausakku'])
        _pr0 = basis_anlage.pruefe; basis_anlage.pruefe = lambda: []
        basis_anlage.hat_platz = lambda p_: True; basis_anlage.hat = lambda b_: b_ != 'hausakku'
        chk('v4.8 STELLWEG: Ding da, Baustein hausakku aus -> AUS-Zeile %r' % (ohne_ding(),), ohne_ding() == OHNE_STELLWEG_TEXT and str(ohne_ding()).startswith('AUS: kein ') and 'an diesem Standort' in str(ohne_ding()))
        def _wirft_b(b_):
            raise KeyError(b_)
        basis_anlage.hat = _wirft_b
        basis_anlage.hat = lambda b_: b_ != 'hausakku'; basis_anlage.pruefe = lambda: ['Baustein hausakku: 1 statt true/false']
        chk('v4.8 STELLWEG: Baustein nicht an, aber Befund im Standort -> None (nie still aus)', ohne_ding() is None)
        def _wirft_p():
            raise ValueError('dinge fehlerhaft')
        basis_anlage.pruefe = _wirft_p
        chk('v4.8 STELLWEG: pruefe wirft -> None', ohne_ding() is None)
        basis_anlage.pruefe = _pr0; basis_anlage.hat = _wirft_b
        chk('v4.8 STELLWEG: Katalog ohne Baustein hausakku (KeyError) -> None, der heutige Weg', ohne_ding() is None)
        _gefragt_b = []
        basis_anlage.hat = lambda b_: _gefragt_b.append(b_) or True
        _r_b = ohne_ding()
        chk('v4.8 STELLWEG: Baustein an -> None, gefragt genau hausakku %s' % (_gefragt_b,), _r_b is None and _gefragt_b == ['hausakku'])
    finally:
        basis_anlage.hat_platz, basis_anlage.hat = _hp0, _h0
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Selbsttest des Mitschnitts (EW1 T2) -- schreibt nur in einen Wegwerf-Ordner, nie in ~/deckel_manager ----
    _md = _tf.mkdtemp(prefix='deckel_mm_')
    try:
        _gt = 'Bear' + 'er ' + 'x' * 12
        _sa = mm_sauber({'HASS_' + 'TOK' + 'EN': 'abc', 'MQTT_' + 'PASS': 'abc', 'a': [_gt, 1.5, float('nan')], 'b': {'c': dt.datetime(2026, 11, 21, 6, 0)},
                         'engpass_min_kwh': 4.2, 'engpass_70': 3.9})
        chk('MM: Geheimnis-Schluessel und Bearer-Text maskiert, engpass_* bleibt lesbar, nan als Text, Zeit als ISO',
            _sa == {'HASS_' + 'TOK' + 'EN': '***', 'MQTT_' + 'PASS': '***', 'a': ['***', 1.5, 'nan'], 'b': {'c': '2026-11-21T06:00:00'},
                    'engpass_min_kwh': 4.2, 'engpass_70': 3.9})
        _tm = dt.datetime(2026, 11, 21, 6, 0, tzinfo=dt.timezone(dt.timedelta(hours=1)))
        _rm = mm_schreiben(_md, _tm, VERSION, ['--cron'], {'x': 1}, {'y': 2})
        _zl = open(os.path.join(_md, 'M_20261121.jsonl')).read().splitlines()
        _jm = json.loads(_zl[0])
        chk('MM: eine Zeile, gueltiges JSON mit fassung/manager/version/lauf/eingang/ausgang (%s)' % _rm,
            _rm.startswith('OK') and len(_zl) == 1 and _jm['manager'] == 'deckel_manager' and _jm['fassung'] == MM_FASSUNG
            and _jm['version'] == VERSION and _jm['lauf'].startswith('2026-11-21T06:00') and _jm['eingang'] == {'x': 1} and _jm['ausgang'] == {'y': 2})
        open(os.path.join(_md, 'M_20261001.jsonl'), 'w').write('{}\n')
        open(os.path.join(_md, 'M_20261120.jsonl'), 'w').write('{}\n')
        mm_schreiben(_md, _tm, VERSION, [], {}, {})
        chk('MM: Vortag gepackt, aelter als %d Tage geloescht %s' % (MM_TAGE, sorted(os.listdir(_md))),
            sorted(os.listdir(_md)) == ['M_20261120.jsonl.gz', 'M_20261121.jsonl'])
        _rg = mm_schreiben(_md, _tm, VERSION, [], dict((str(_i), 'x' * 1999) for _i in range(25)), {})
        _zg = open(os.path.join(_md, 'M_20261121.jsonl')).read().splitlines()[-1]
        chk('MM: zu grosse Zeile -> gekuerzt, <= %d B (%s)' % (MM_MAX_B, _rg), len(_zg) < MM_MAX_B and json.loads(_zg)['eingang']['gekuerzt'] is True)
        _rf = mm_schreiben(os.path.join(_md, 'M_20261121.jsonl', 'x'), _tm, VERSION, [], {}, {})
        chk('MM: unschreibbarer Ordner -> FEHLER-Wort, wirft nicht (%s)' % _rf[:40], _rf.startswith('FEHLER'))
    finally:
        _sh.rmtree(_md, ignore_errors=True)
    # ---- MM_ENDE ----
    ok = ladeziel_selftest() and ok   # ABSICHT_LADEZIEL_V1
    ok = test_sperre_selftest() and ok   # TEST_SPERRE_V1
    ok = ke_selftest() and ok   # KANAL_ERGEBNIS_V1
    ok = politik_selftest() and ok
    print('SELFTEST %s' % ('BESTANDEN' if ok else 'FEHLGESCHLAGEN'))
    sys.exit(0 if ok else 1)

if '--selftest' in sys.argv:
    selftest()
_OHNE_DING = ohne_ding()   # OHNE_DING_V1 (v4.7): die eine Stelle -- ohne Hausakku am Platz kein HA, kein Werkzeug, keine Politik, rc 0
if _OHNE_DING:
    say('%s -- deckel_manager %s: nichts gelesen, nichts geschrieben, nichts gemeldet' % (_OHNE_DING, VERSION))
    sys.exit(0)
_TEST = test_sperre('ladeziel', LZ_ORDNER) if TEST_SPERRE else (False, None)   # TEST_SPERRE_V1: gleich nach 'Ding/Stellweg da', vor dem ersten Lesen (HA, Gen24-Werkzeuge)
if _TEST[0]:   # TEST_SPERRE_V1: ein Stellweg-Test laeuft -- der ganze Lauf haelt still (er stellt am Gen24 auch min und Reserve), rc 0
    print(_TEST[1]); sys.stdout.flush()   # TEST_SPERRE_V1: die eine Zeile, auch mit --cron (cron.log)
    sys.exit(0)   # TEST_SPERRE_V1

# ============================================================================
# LIVE
# ============================================================================
E = zugang.umgebung()
try:
    C = basis_ha.HA(*zugang.ha_zugang(env=E), timeout=30)
except zugang.ZugangFehlt as ex:
    raise SystemExit('ABBRUCH: %s fehlt in ~/.wp_env.' % ex)
ke_ha_haken(C)   # KANAL_ERGEBNIS_V1

def ha_get(ent, default=None):
    try:
        v = C.json('/api/states/' + ent)['state']
        return default if v in ('unknown', 'unavailable', 'none', '') else v
    except Exception:
        return default

def ha_set(ent, val):
    C.anfrage('/api/services/input_number/set_value', {'entity_id': ent, 'value': val})


# ============================================================================
# POLITIK_IM_MANAGER_V1 (29.09.2026): die Ladeziel-Politik, bis hierher ~/deckel_politik.py v1.3
# (Cron 9-59/15). Betreiber 29.09.: "alles in den verteiler oder kern wie es halt sinnvoll ist" --
# der Durchreicher zwischen Planer (Verteiler) und Ausfuehrer (dieser Manager) faellt weg (REGELN 11.90).
# Unveraendert uebernommen: Z4-Wunsch, alte Politik mit Fixpunkt als Rueckfall, Hand-Sperre bis 06:00,
# Absenk-Guard, ENTPRELL_V1, Zustand ~/deckel_politik/state.json, Marke ~/deckel_politik/Z4_OK,
# Log ~/deckel_politik/log.csv (gleicher Kopf; Leser deckel_zeuge.py, groessen_v1.py) und der
# MQTT-Sensor des Deckel-Grunds (gleiche Topics, Attribut 'lauf'; Leser Waechter,
# Kachel, KPI). Takt wie vorher alle 15 min: in dem Manager-Lauf mit Minute :10/:25/:40/:55, eine
# Minute nach dem alten Takt; verpasst -> der naechste Lauf holt nach (P_NACHHOL_MIN).
# Die Politik laeuft VOR dem Lesen der Slider: was sie schreibt, wendet der Manager im selben Lauf an.
# Ein Absturz der Politik haelt den Manager nicht an (Zeile 'Datenfehler: Politik-Absturz ...').
# ============================================================================
def ha_raw(ent):
    return C.json('/api/states/' + ent)


# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Sammelstelle (EW1 T2) -- merkt Gelesenes und Geschriebenes in MM_E; aendert keinen Wert, wirft nie, druckt nie ----
# Nur ha_raw (die Lesestelle der Politik) wird umhuellt: dieselbe Anfrage, derselbe Rueckgabewert, dieselbe Ausnahme -- nur ein Eintrag in
# MM_E daneben (die Verteiler-Attribute stehen sonst in keiner Variablen). Die Werte des Managers stehen in ziel_w/ist_w/setz, das Setzen der
# Politik in geschrieben. Ein Lauf endet mit mm_abschluss('init' | 'normal'); eine Ausnahme bis ganz oben schreibt per atexit 'abbruch'. Die Laeufe davor (Selbsttest, AUS ohne Ding/Stellweg, ABBRUCH
# ohne Zugang) erreichen diese Stelle nie: kein Mitschnitt.
MM_E = {'p_ha': {}, 'set_fehler': {}, 'werkzeug': [], 'fertig': False}
MM_ATTR = ('engpass_min_kwh', 'lauf', 'kennlinie_status', 'status', 'z4_status', 'stand', 'deckel_wunsch', 'deckel_kennlinie') + tuple(
    '%s_%d' % (_mm_a, _mm_s) for _mm_a in ('engpass', 'netz') for _mm_s in STUFEN)
MM_ROLLE = {}   # entity_id -> Katalog-Schluessel (die Rolle, ueber die der Manager sie gefunden hat)
try:
    for _mm_k, _mm_v in (('aus.zeitreihe_plan_48h', PLAN), ('akku.soc', SOC), ('aus.verteiler', VERTEILER),
                         ('regler.gen24_soc_min_ziel', GRENZEN['min']['ziel']), ('regler.gen24_soc_min', GRENZEN['min']['ist']),
                         ('regler.gen24_soc_max_ziel', GRENZEN['max']['ziel']), ('regler.gen24_soc_max', GRENZEN['max']['ist']),
                         ('regler.gen24_backup_reserve_ziel', GRENZEN['reserve']['ziel']), ('regler.gen24_backup_reserve', GRENZEN['reserve']['ist'])):
        if _mm_v is not None and _mm_v not in MM_ROLLE:
            MM_ROLLE[_mm_v] = _mm_k
except Exception:
    pass


def _mm_rolle(ent):
    try:
        return MM_ROLLE.get(ent) or str(ent)
    except Exception:
        return '?'


def _mm_kopie(o):
    try:
        return json.loads(json.dumps(o, default=str))
    except Exception:
        return '<unlesbar>'


def _mm_merke_raw(ent, z, fehler=None):
    """merkt einen Zustand der Politik: state und die benutzten Attribute (MM_ATTR, Texte bis 120 Zeichen), grid_kwh als Zahl und Summe"""
    try:
        if fehler is not None:
            MM_E['p_ha'][_mm_rolle(ent)] = {'fehler': type(fehler).__name__, 'text': str(fehler)[:120]}
            return
        a = z.get('attributes') if isinstance(z, dict) else None
        a = a if isinstance(a, dict) else {}
        w = {}
        for k in MM_ATTR:
            if k in a:
                v = a[k]
                if isinstance(v, str):
                    v = v[:120]
                elif isinstance(v, (dict, list, tuple)) and len(v) > 50:   # ein ungewoehnlich grosser Wert: nur seine Groesse
                    v = {'anzahl': len(v)}
                w[k] = v
        if 'grid_kwh' in a:
            try:
                w['grid_kwh_n'] = len(a['grid_kwh']) if isinstance(a['grid_kwh'], (list, tuple)) else None
                w['grid_kwh_summe'] = round(sum(zahl(x) or 0 for x in (a.get('grid_kwh') or [])), 4)
            except Exception:
                w['grid_kwh_summe'] = '<unlesbar>'
        e = {'state': z.get('state') if isinstance(z, dict) else None}
        if w:
            e['attr'] = w
        MM_E['p_ha'][_mm_rolle(ent)] = e
    except Exception:
        pass


_mm_ha_raw0 = ha_raw


def ha_raw(ent):
    try:
        r = _mm_ha_raw0(ent)
    except Exception as e_:
        _mm_merke_raw(ent, None, e_)
        raise
    _mm_merke_raw(ent, r)
    return r


def mm_abschluss(ende):
    """Der Anhang am Lauf-Ende: baut eingang/ausgang aus MM_E und den Werten des Laufs und haengt EINE Zeile an
    ~/deckel_manager/mitschnitt/M_<YYYYmmdd>.jsonl (mm_schreiben). Wirft nie, druckt nie; Statuswort in MM_E['status']."""
    try:
        MM_E['fertig'] = True
        import hashlib
        g = globals()
        jp = g.get('_JETZT_P')
        jetzt = g.get('JETZT') or jp or dt.datetime.now(LOKAL)
        pl = bool(MM_E.get('p_lief'))
        pv = MM_E.get('p') or {}
        pst0 = g.get('_PST') if isinstance(g.get('_PST'), dict) else {}
        try:
            warum = [w_ for w_, c_ in (('dry-run', DRY), ('--politik', '--politik' in sys.argv), ('Takt', politik_faellig(jp, pst0)),
                                       ('Hand-Ende', hand_ende_faellig(jp, pst0))) if c_]
        except Exception:
            warum = '?'
        va = (MM_E['p_ha'].get('aus.verteiler') or {}).get('attr') or {}
        try:
            z4_alter = round(plan.alter_min(va.get('stand'), jp), 1) if va.get('stand') else None
        except Exception:
            z4_alter = 'unlesbar'
        pst = MM_E.get('p_st') if pl and isinstance(MM_E.get('p_st'), dict) else pst0
        lb = pst.get('latch_bis') if isinstance(pst, dict) else None
        try:
            hs_ja = bool(lb) and jp < dt.datetime.fromisoformat(lb)
        except Exception:
            hs_ja = False
        q = pv.get('QUELLE')
        quelle = None if (not pl or q is None or MM_E.get('p_alt_ziel') is None or pv.get('ziel') is None) else (
            'Verteiler-Wunsch' if q == 'verteiler' else 'alte Politik')   # nur wer das Ziel dieses Laufs gestellt hat; ohne Ziel keine Quelle
        sv = MM_E.get('m_st_vor') if isinstance(MM_E.get('m_st_vor'), dict) else {}
        stm = g.get('ST') if isinstance(g.get('ST'), dict) else {}
        zw, iw, sz, an, inf = (g.get(k_) if isinstance(g.get(k_), dict) else {} for k_ in ('ziel_w', 'ist_w', 'setz', 'anwenden', 'infos'))
        gr = {}
        for n in ORDER:
            gr[n] = {'last_vor': sv.get('last_applied_' + n), 'last_nach': stm.get('last_applied_' + n),
                     'setzen': sz.get(n), 'anwenden': an.get(n), 'info': inf.get(n)}
        init = None
        if ende == 'init':
            init = {n: stm.get('last_applied_' + n) for n in (g.get('init_noetig') or [])}
            hand_ad = dict((n, 'nein') for n in ORDER)
        else:
            hand_ad = dict((n, ('ja' if 'Hand-Adoption' in str(inf.get(n)) else 'nein') if n in inf else None) for n in ORDER)
        m_ha = {}   # die Lesewerte des Managers (nach clamp, wie er sie benutzt) ueber ihre Rollen
        for n in ORDER:
            if n in iw or n in zw:
                m_ha[_mm_rolle(GRENZEN[n]['ist'])] = iw.get(n)
                m_ha[_mm_rolle(GRENZEN[n]['ziel'])] = zw.get(n)
        gs = []   # jedes Slider-Setzen in der Reihenfolge des Laufs: [Rolle, Wert, 'ok' | 'FEHLER <Typ>']
        gw = str(pv.get('geschrieben') or '')
        if pl and (gw.startswith('Slider ') or gw.startswith('FEHLER')):
            gs.append([_mm_rolle(SLIDER), pv.get('ziel'), 'ok' if gw.startswith('Slider ') else 'FEHLER'])
        sf = MM_E.get('set_fehler') or {}
        if not DRY and ende == 'init':
            for n in (g.get('init_noetig') or []):
                if zw.get(n) != stm.get('last_applied_' + n):
                    gs.append([_mm_rolle(GRENZEN[n]['ziel']), stm.get('last_applied_' + n), sf.get('init_' + n, 'ok')])
        elif not DRY and 'ergebnis' in g:
            for n in GRENZEN:
                if sz.get(n) is not None:
                    gs.append([_mm_rolle(GRENZEN[n]['ziel']), sz.get(n), sf.get('lauf_' + n, 'ok')])
        wuerde = None
        if DRY:
            try:
                wuerde = {'setzen': [], 'werkzeug': []}
                if ende == 'init':
                    for n in (g.get('init_noetig') or []):
                        if zw.get(n) != stm.get('last_applied_' + n):
                            wuerde['setzen'].append([_mm_rolle(GRENZEN[n]['ziel']), stm.get('last_applied_' + n)])
                elif ende == 'normal':
                    for n in ORDER:
                        if sz.get(n) is not None:
                            wuerde['setzen'].append([_mm_rolle(GRENZEN[n]['ziel']), sz.get(n)])
                    of = dict((n, v) for n, v in an.items() if v is not None)
                    if not g.get('ok_paar'):
                        of.pop('min', None); of.pop('max', None)
                    if not g.get('ok_res'):
                        of.pop('reserve', None)
                    nt = {}
                    for n in ORDER:
                        if n in of:
                            nt.setdefault(os.path.basename(GRENZEN[n]['tool']), []).extend([GRENZEN[n]['arg'], str(int(of[n]))])
                    wuerde['werkzeug'] = [[k_, v_] for k_, v_ in nt.items()]
            except Exception:
                wuerde = '<unlesbar>'
        dateien = []
        if pl and not DRY:
            dateien += (['deckel_politik/state.json'] if MM_E.get('p_st_geschrieben') is not None else []) + ['deckel_politik/log.csv']
        if not DRY and ende in ('init', 'normal'):
            dateien.append('deckel_manager/state.json')
        if ende == 'normal':
            dateien.append('deckel_manager/log.csv')
        ein = {'betrieb': 'dry' if DRY else 'scharf', 'jetzt_politik': jp,
               'rollen_md5': hashlib.md5(json.dumps(sorted(MM_ROLLE.items())).encode('utf-8')).hexdigest()[:8],
               'politik': {'lief': pl, 'warum': warum, 'st_vor': MM_E.get('p_st_vor') if pl else _mm_kopie(pst0), 'ha': MM_E['p_ha'],
                           'z4_ok': pv.get('z4_ok'), 'z4_alter_min': z4_alter,
                           'werte': dict((k_, pv.get(k_)) for k_ in ('engpass', 'netz', 'alter', 'soc', 'slider'))},
               'manager': {'st_vor': MM_E.get('m_st_vor'), 'ha': m_ha, 'z4_ok': MM_E.get('m_z4_ok'),
                           'p_state_revert': (dict((k_, g['_pst_r'].get(k_)) for k_ in ('zuletzt', 'politik_lauf'))
                                              if isinstance(g.get('_pst_r'), dict) else None)}}
        if ende == 'abbruch':
            try:
                v_ = getattr(sys, 'last_value', None)
                MM_E['abbruch'] = ('%s: %s' % (type(v_).__name__, v_))[:160] if v_ is not None else None
            except Exception:
                pass
        aus = {'ende': ende, 'abbruch': MM_E.get('abbruch'), 'quelle': quelle,
               'hand_sperre': {'aktiv': 'ja' if hs_ja else 'nein', 'bis': lb if hs_ja else None}, 'hand_adoption': hand_ad,
               'politik': ({'ziel': pv.get('ziel'), 'grund': pv.get('grund'), 'geschrieben': pv.get('geschrieben'), 'quelle_roh': q,
                            'z4_wunsch': pv.get('Z4_W'), 'z4_grund': pv.get('Z4_G') if pv.get('Z4_G') and pv.get('Z4_G') not in str(pv.get('grund')) else None,
                            'alt_ziel': MM_E.get('p_alt_ziel'), 'st_nach': MM_E.get('p_st_geschrieben'),
                            'absturz': MM_E.get('p_absturz'), 'mqtt': MM_E.get('mqtt'), 'ladeziel': MM_E.get('p_lz')} if pl else None),   # ABSICHT_LADEZIEL_V1: Feld ladeziel
               'grenzen': gr, 'init': init, 'revert': {'faellig': g.get('revert_faellig'), 'max': g.get('revert_max')},
               'pruefung': {'paar': g.get('ok_paar'), 'reserve': g.get('ok_res'), 'meldung': g.get('meldung')},
               'ergebnis': g.get('ergebnis'), 'gesetzt': gs, 'werkzeug': MM_E['werkzeug'], 'wuerde': wuerde,
               'last_revert_nach': stm.get('last_revert'), 'dateien': dateien}
        if isinstance(aus['politik'], dict):   # klein halten (Lauf alle 5 min): leere Felder fallen weg, die Pflichtfelder bleiben
            aus['politik'] = dict((k_, v_) for k_, v_ in aus['politik'].items() if v_ not in (None, '') or k_ == 'ziel')
        for k_ in ('abbruch', 'init', 'wuerde'):
            if aus.get(k_) is None:
                aus.pop(k_, None)
        MM_E['status'] = mm_schreiben(os.path.join(DIR, 'mitschnitt'), jetzt, VERSION, sys.argv[1:], ein, aus)
    except Exception as e_:
        try:
            MM_E['status'] = 'FEHLER %s' % type(e_).__name__
        except Exception:
            pass


def _mm_notfall():
    try:
        if not MM_E.get('fertig'):
            mm_abschluss('abbruch')
    except Exception:
        pass


try:
    import atexit as _mm_atexit
    _mm_atexit.register(_mm_notfall)
except Exception:
    pass
# ---- MM_ENDE ----


def zahl(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def politik_lauf(JETZT, SCHARF):
    """Ein Lauf der Ladeziel-Politik (vorher deckel_politik.py). Schreibt nur mit SCHARF Slider und
    Zustand; Log und MQTT nur mit SCHARF (ein Dry-Run hinterlaesst keine Zeile)."""
    ST = json.load(open(P_STATE)) if os.path.exists(P_STATE) else {}
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Politik-Eingang (EW1 T2) ----
    try:
        MM_E['p_lief'] = True
        MM_E['p_st_vor'] = _mm_kopie(ST)
    except Exception:
        pass
    # ---- MM_ENDE ----
    grund, ziel, geschrieben = '', None, ''
    p = None
    try:
        p = ha_raw(PLAN)['attributes']
        engpass = zahl(p.get('engpass_min_kwh'))
        netz = sum(zahl(x) or 0 for x in (p.get('grid_kwh') or []))
        lauf = p.get('lauf')
        alter = (JETZT - dt.datetime.fromisoformat(lauf)).total_seconds() / 60 if lauf else 9999
        soc = zahl(ha_raw(SOC)['state'])
        slider = zahl(ha_raw(SLIDER)['state'])
    except Exception as ex:
        engpass = netz = soc = slider = None
        alter = 9999
        grund = 'Datenfehler: %s' % str(ex)[:80]

    if not grund and alter > PLAN_MAX_MIN:
        grund = 'Plan ist %d min alt (>%d) - nichts tun' % (alter, PLAN_MAX_MIN)
    elif not grund:
        ziel, grund = entscheide(engpass, netz, p)
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Ziel der alten Politik (EW1 T2) ----
    try:
        MM_E['p_alt_ziel'] = ziel
    except Exception:
        pass
    # ---- MM_ENDE ----

    # --- Z4_WUNSCH_V1: das Ladeziel aus dem Verteiler; ohne Marke nur mitgerechnet ---
    Z4_W, Z4_G, QUELLE = None, '', 'politik'
    _lz = {}   # ABSICHT_LADEZIEL_V1: Weg des Wunsches in diesem Lauf (Attribute des Sensors fuer die Kennlinie, Status fuer Kanal und Mitschnitt)
    if ziel is not None:
        try:
            _lz['attr'] = ha_raw(VERTEILER)['attributes']   # ABSICHT_LADEZIEL_V1: dieselbe eine Anfrage; die Attribute bleiben fuer die Kennlinie im Grund der Absicht
            Z4_W, Z4_G = z4_wunsch(_lz['attr'], JETZT)   # ABSICHT_LADEZIEL_V1
        except Exception as _ex:
            Z4_W, Z4_G = None, 'Verteiler nicht lesbar: %s' % str(_ex)[:60]
        Z4_W, Z4_G = ladeziel_quelle(_lz, JETZT, SCHARF, Z4_W, Z4_G)   # ABSICHT_LADEZIEL_V1: mit Marker (Dreifach-Sperre) aus der Absicht, sonst unveraendert; Z4_OK bleibt die Bedingung
        if not os.path.exists(Z4_OK):
            QUELLE = 'politik (Z4_OK fehlt)'
        elif Z4_W is not None:
            grund = '%s | alte Politik %s' % (Z4_G, ziel)
            ziel, QUELLE = Z4_W, 'verteiler'
        else:   # EW8_LADEZIEL_NORMAL_V1 EW8_LADEZIEL_ABBAU_V1: Z4_OK da, aber kein Wunsch (Absicht fehlt, alt, FEHLER ...) -- immer der Normalzustand des Katalogs (die alte Politik stellt hier nie mehr)
            ziel, grund, QUELLE = None, ladeziel_normal(Z4_G, _lz), 'normal'   # EW8_LADEZIEL_NORMAL_V1: nichts stellen; Hand-Sperre, Absenk-Guard, Entprellung laufen dahinter wie bei jedem Lauf ohne Ziel
    else:   # EW8_LADEZIEL_NORMAL_V1 EW8_LADEZIEL_ABBAU_V1: ohne Plan der Zeitreihe (Datenfehler, Plan alt, kein Engpasswert) -- schon bisher nichts gestellt; jetzt steht der Normalzustand im Grund
        grund = ladeziel_normal(grund)   # EW8_LADEZIEL_NORMAL_V1: die Ursache bleibt vorn (Zaehlung ohne_ziel, Kacheltext, Kanal 'nicht gefragt')

    # --- Hand-Sperre (HANDENDE_V1) ---
    _lb_vor, _ziel_vor = ST.get('latch_bis'), ziel   # EW8_LADEZIEL_NORMAL_V1: Stand vor der Hand-Sperre (fuer das Hand-Ende ohne guten Wunsch)
    ziel, _hg = hand_sperre(ST, slider, ziel, JETZT)
    if _hg:
        grund = _hg if ziel is None else '%s | %s' % (_hg, grund)
    _he = hand_ende_normal(ST, slider, _lb_vor, ziel, _hg) if _ziel_vor is None else None   # EW8_LADEZIEL_NORMAL_V1 EW8_LADEZIEL_ABBAU_V1: nur wenn schon vor der Sperre kein Ziel da war (Normalzustand bzw. ohne Plan der Zeitreihe)
    if _he:   # EW8_LADEZIEL_NORMAL_V1
        grund = '%s | %s' % (grund, _he)   # EW8_LADEZIEL_NORMAL_V1: die Ursache bleibt vorn, der Normalzustand in der Mitte

    # --- Absenk-Guard: nie unter den aktuellen Ladestand ---
    ziel, _ag = absenk_guard(ziel, slider, soc)
    if _ag:
        grund = '%s | %s' % (_ag, grund)

    try:                                                    # ENTPRELL_V1 (Div. 151)
        ziel, _zg = entprellt(ziel, slider, ST, JETZT)
        if _zg:
            grund = '%s | %s' % (_zg, grund)
    except Exception as _ex:                                 # faellt auf das alte Verhalten zurueck
        grund = 'Entprellung uebersprungen (%s) | %s' % (str(_ex)[:40], grund)
    say('== Ladeziel-Politik %s [%s] %s ==' % (P_VERSION, 'scharf' if SCHARF else 'dry',
                                             JETZT.strftime('%d.%m. %H:%M')))
    say('  Plan %s min alt . Engpass %s kWh . Netz geplant %s kWh . SoC %s . Slider %s'
        % (int(alter) if alter < 9999 else '?', engpass, round(netz, 2) if netz else netz, soc, slider))
    say('  -> %s  (%s)' % (ziel if ziel is not None else 'nichts', grund))
    say('  Z4: Quelle %s . Wunsch %s (%s)' % (QUELLE, Z4_W, Z4_G or '-'))
    ladeziel_kanal(_lz, SCHARF, grund)   # ABSICHT_LADEZIEL_V1: Zeile '  Absicht: ...' und ~/treiber/ladeziel/kanal.json (nur scharf), wirft nie
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Weg des Ladeziel-Wunsches (ABSICHT_LADEZIEL_V1) ----
    try:   # ABSICHT_LADEZIEL_V1
        MM_E['p_lz'] = dict((k_, v_) for k_, v_ in (('status', _lz.get('status')), ('weg', (_lz.get('info') or {}).get('weg')), ('absicht_w', (_lz.get('info') or {}).get('absicht_w')),   # ABSICHT_LADEZIEL_V1
                                                   ('marker', _lz.get('marker')), ('kanal', _lz.get('kanal'))) if v_ is not None)   # ABSICHT_LADEZIEL_V1
    except Exception:   # ABSICHT_LADEZIEL_V1
        pass   # ABSICHT_LADEZIEL_V1
    # ---- MM_ENDE ---- (ABSICHT_LADEZIEL_V1)

    if ziel is not None and slider is not None and ziel != slider:
        if SCHARF:
            try:
                ha_set(SLIDER, ziel)
                ST['zuletzt'] = ziel
                geschrieben = 'Slider %g -> %d' % (slider, ziel)
                say('  ' + geschrieben + ' (der Manager wendet es in diesem Lauf an)')
            except Exception as ex:
                geschrieben = 'FEHLER: %s' % str(ex)[:80]
                say('  ' + geschrieben)
        else:
            geschrieben = 'dry: wuerde %g -> %d setzen' % (slider, ziel)
            say('  ' + geschrieben)
    elif ziel is not None:
        geschrieben = 'steht schon'
    KE_LAUF['politik'] = (ziel, slider)   # KANAL_ERGEBNIS_V1: was die Politik in diesem Lauf will (None: kein Ziel) und der Slider, den sie las

    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Entscheidung der Politik (EW1 T2) ----
    try:
        _mm_l = locals()
        MM_E['p'] = dict((k_, _mm_l.get(k_)) for k_ in ('engpass', 'netz', 'alter', 'soc', 'slider', 'ziel', 'grund', 'geschrieben',
                                                        'QUELLE', 'Z4_W', 'Z4_G', '_hg', '_zg'))
        MM_E['p']['z4_ok'] = os.path.exists(Z4_OK)
        MM_E['p_st'] = _mm_kopie(ST)
    except Exception:
        pass
    # ---- MM_ENDE ----
    if not SCHARF:
        return
    ST['politik_lauf'] = JETZT.isoformat()
    datei.atomar_schreiben(P_STATE, json.dumps(ST, indent=1))   # STATE_ATOMAR_V1
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Politik-Zustand geschrieben (EW1 T2) ----
    try:
        MM_E['p_st_geschrieben'] = _mm_kopie(ST)
    except Exception:
        pass
    # ---- MM_ENDE ----
    politik_log_mqtt(JETZT, engpass, netz, soc, slider, ziel, grund, geschrieben, QUELLE, Z4_W, Z4_G)


def politik_log_mqtt(JETZT, engpass, netz, soc, slider, ziel, grund, geschrieben, QUELLE, Z4_W, Z4_G):
    KOPF = ['ts', 'engpass_kwh', 'netz_kwh', 'soc', 'slider', 'ziel', 'grund', 'ergebnis']
    neu = not os.path.exists(P_LOG)
    with open(P_LOG, 'a', newline='') as f:
        w = csv.writer(f)
        if neu:
            w.writerow(KOPF)
        w.writerow([JETZT.isoformat(), engpass, round(netz, 2) if netz else netz, soc, slider,
                    ziel, grund.replace(',', ';'), geschrieben.replace(',', ';')])
    # MQTT_ANZEIGE v1.2 (unveraendert): der Grund wird sichtbar; den Prozentwert zeigt
    # sensor.batterie_deckel_effektiv. Faellt MQTT aus, ist der Slider trotzdem gestellt.
    try:
        if E.get('MQTT_USER'):
            _cfg = {'state_topic': 'deckel_politik/state',
                    'json_attributes_topic': 'deckel_politik/attr',
                    'expire_after': 3600,
                    'device': {'identifiers': ['deckel_politik'], 'name': 'Deckel-Politik',
                               'manufacturer': 'LXC107'},
                    'name': 'Deckel Grund',
                    'unique_id': 'deckel_politik_grund',
                    'object_id': 'deckel_politik_grund',
                    'icon': 'mdi:battery-arrow-up-outline',
                    'value_template': '{{ value_json.kurz }}'}
            _kurz = kurzgrund(grund)
            publish.mqtt_senden(E, [
                ('homeassistant/sensor/deckel_politik/grund/config', json.dumps(_cfg), True),
                ('deckel_politik/state', json.dumps({'kurz': _kurz}), True),
                ('deckel_politik/attr', json.dumps({
                'ziel': ziel, 'grund': grund, 'ergebnis': geschrieben,
                'engpass_kwh': engpass, 'netz_kwh': round(netz, 2) if netz else netz,
                'soc': soc, 'slider': slider, 'lauf': JETZT.isoformat(),
                'version': P_VERSION, 'quelle': QUELLE, 'z4_wunsch': Z4_W,
                'z4_grund': Z4_G}), True)])
            # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 MQTT gesendet (EW1 T2) ----
            try:
                MM_E['mqtt'] = 'gesendet: %s' % _kurz
            except Exception:
                pass
            # ---- MM_ENDE ----
            say('  MQTT: Grund publiziert -> "%s"' % _kurz)
        else:
            say('  MQTT: kein MQTT_USER in ~/.wp_env - uebersprungen.')
    except Exception as _ex:
        say('  MQTT fehlgeschlagen (Slider-Logik lief normal): %s' % str(_ex)[:120])
        # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 MQTT-Fehler (EW1 T2) ----
        try:
            MM_E['mqtt'] = ('FEHLER %s' % type(_ex).__name__)
        except Exception:
            pass
        # ---- MM_ENDE ----


_JETZT_P = dt.datetime.now(LOKAL)
try:
    _PST = json.load(open(P_STATE)) if os.path.exists(P_STATE) else {}
except Exception:
    _PST = {}
if DRY or '--politik' in sys.argv or politik_faellig(_JETZT_P, _PST) or hand_ende_faellig(_JETZT_P, _PST):
    try:
        politik_lauf(_JETZT_P, not DRY)
    except Exception as _ex:
        say('  Politik-Absturz: %s' % str(_ex)[:200])
        # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Politik-Absturz (EW1 T2) ----
        try:
            MM_E['p_lief'] = True
            MM_E['p_absturz'] = ('%s: %s' % (type(_ex).__name__, _ex))[:200]
        except Exception:
            pass
        # ---- MM_ENDE ----
        if not DRY:
            try:
                politik_log_mqtt(_JETZT_P, None, None, None, None, None,
                                 'Datenfehler: Politik-Absturz %s' % str(_ex)[:80], '', 'politik', None, '')
            except Exception as _ex2:
                say('  Politik-Log fehlgeschlagen: %s' % str(_ex2)[:120])
else:
    say('  Ladeziel-Politik: nicht faellig (Minute :10/:25/:40/:55)')
if not DRY:   # KANAL_ERGEBNIS_V1: die Politik schrieb den Kanal eben neu (oder lief nicht) -- der Status des letzten Schreibversuchs bleibt darauf stehen
    ke_kanal(LZ_ORDNER)   # KANAL_ERGEBNIS_V1


def load_state():
    if os.path.exists(STATE):
        try:
            return json.load(open(STATE))
        except Exception:
            pass
    return {}

JETZT = dt.datetime.now(LOKAL)
ST = load_state()
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Manager-Zustand vor dem Lauf (EW1 T2) ----
try:
    MM_E['m_st_vor'] = _mm_kopie(ST)
    MM_E['m_z4_ok'] = os.path.exists(Z4_OK)   # dieselbe Marke liest der Revert gleich danach
except Exception:
    pass
# ---- MM_ENDE ----
# v1-Altstand (nur 'last_applied' fuer max) sanft uebernehmen
if 'last_applied' in ST and 'last_applied_max' not in ST:
    ST['last_applied_max'] = ST.pop('last_applied')

ist_w, ziel_w = {}, {}
for name, g in GRENZEN.items():
    ist_w[name] = clamp(ha_get(g['ist']), g['lo'], g['hi'])
    ziel_w[name] = clamp(ha_get(g['ziel']), g['lo'], g['hi'])


# --- INIT: fehlt ein Stand, wird er vom Ist geerbt (kein Write) ---
init_noetig = [n for n in GRENZEN if ST.get('last_applied_' + n) is None]
if init_noetig:
    for n in init_noetig:
        g = GRENZEN[n]
        seed = ist_w[n] if ist_w[n] is not None else (ziel_w[n] if ziel_w[n] is not None
                                                      else (g['baseline'] or g['lo']))
        if ziel_w[n] != seed and not DRY:
            try:
                ha_set(g['ziel'], seed)
            except Exception as ex:
                say('Init %s: Slider-Set fehlgeschlagen: %s' % (n, ex))
                # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Init-Setzen fehlgeschlagen (EW1 T2) ----
                try:
                    MM_E['set_fehler']['init_' + n] = 'FEHLER %s' % type(ex).__name__
                except Exception:
                    pass
                # ---- MM_ENDE ----
        ST['last_applied_' + n] = seed
        say('== deckel_manager %s [INIT %s] == last_applied=%s' % (VERSION, n, seed))
    ST['last_revert'] = str(JETZT.date())
    if not DRY:
        datei.atomar_schreiben(STATE, json.dumps(ST, indent=1))   # STATE_ATOMAR_V1
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Anhang am Lauf-Ende Init (EW1 T2) ----
    mm_abschluss('init')
    # ---- MM_ENDE ----
    sys.exit(0)

last_revert = None
try:
    last_revert = dt.date.fromisoformat(ST.get('last_revert', ''))
except Exception:
    pass
revert_faellig = JETZT.hour >= REVERT_HOUR and last_revert != JETZT.date()
try:                                                                       # REVERT_POLITIK_V1
    _pst_r = json.load(open(P_STATE)) if os.path.exists(P_STATE) else {}
except Exception:
    _pst_r = {}
revert_max = revert_faellig and not revert_politik(_pst_r, ziel_w['max'], JETZT, os.path.exists(Z4_OK))

setz, anwenden, infos = {}, {}, {}
for name, g in GRENZEN.items():
    ziel = ziel_w[name] if ziel_w[name] is not None else ST['last_applied_' + name]
    s, a, la, inf = plan_grenze(ziel, ST['last_applied_' + name], ist_w[name],
                                (revert_max if name == 'max' else revert_faellig), g['baseline'])
    if name == 'max' and revert_faellig and not revert_max:
        inf = 'Revert entfaellt: Politik-Wert %s (REVERT_POLITIK_V1); %s' % (ziel_w['max'], inf)
    setz[name], anwenden[name], infos[name] = s, a, inf
    ST['last_applied_' + name] = la

ok_paar, eff_min, eff_max, meldung = pruefe_paar(
    anwenden['min'], anwenden['max'], ST['last_applied_min'], ST['last_applied_max'])
ok_res, meldung_res = pruefe_reserve(anwenden['reserve'], ST['last_applied_reserve'], eff_max)
if meldung_res:
    meldung = (meldung + ' | ' + meldung_res) if meldung else meldung_res

say('== deckel_manager %s [%s]  %s ==' % (VERSION, 'dry' if DRY else 'live',
                                          JETZT.strftime('%d.%m. %H:%M')))
for name in ORDER:
    say('  %-7s: Slider=%s Ist=%s last=%s | %s'
        % (name, ziel_w[name], ist_w[name], ST['last_applied_' + name], infos[name]))
say('  Revert faellig: %s' % revert_faellig)
if meldung:
    say('  ' + meldung)

ergebnis = '-'
if DRY:
    say('DRY-RUN: nichts geschrieben.')
else:
    for name, g in GRENZEN.items():
        if setz[name] is not None:
            try:
                ha_set(g['ziel'], setz[name])
            except Exception as ex:
                say('Slider-Set %s fehlgeschlagen: %s' % (name, ex))
                # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Slider-Setzen fehlgeschlagen (EW1 T2) ----
                try:
                    MM_E['set_fehler']['lauf_' + name] = 'FEHLER %s' % type(ex).__name__
                except Exception:
                    pass
                # ---- MM_ENDE ----
    offen = {n: v for n, v in anwenden.items() if v is not None}
    if not ok_paar:
        offen.pop('min', None); offen.pop('max', None)
    if not ok_res:
        offen.pop('reserve', None)
    if meldung:
        ergebnis = meldung
    if offen:
        teile = []
        nach_tool = {}
        for name in ORDER:
            if name in offen:
                g = GRENZEN[name]
                nach_tool.setdefault(g['tool'], []).extend([g['arg'], str(int(offen[name]))])
        _KE_ST, _KE = ke_vor(LZ_ORDNER, len(nach_tool), grenzen=sorted(offen)), []   # KANAL_ERGEBNIS_V1
        for tool, targs in nach_tool.items():
            r = subprocess.run(tool_aufruf(tool, targs),
                               capture_output=True, text=True)
            teile.append('%s rc=%d: %s' % (os.path.basename(tool), r.returncode,
                                           (r.stdout.strip().splitlines() or ['-'])[-1]))
            _KE.append((os.path.basename(tool), r.returncode, (r.stdout.strip().splitlines() or ['-'])[-1]))   # KANAL_ERGEBNIS_V1
            # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Werkzeug-Aufruf (EW1 T2) ----
            try:
                MM_E['werkzeug'].append([os.path.basename(tool), list(targs), r.returncode, ((r.stdout or '').strip().splitlines() or ['-'])[-1][:160]])
            except Exception:
                pass
            # ---- MM_ENDE ----
            if r.returncode == 0:
                for name in ORDER:
                    if name in offen and GRENZEN[name]['tool'] == tool:
                        ST['last_applied_' + name] = offen[name]
            else:
                say('  STDERR (%s): %s' % (os.path.basename(tool), r.stderr.strip()[:300]))
        ergebnis = ' | '.join(teile) + ((' | ' + meldung) if meldung else '')
        say(ergebnis)
        ke_nach(LZ_ORDNER, _KE_ST, len(nach_tool), _KE)   # KANAL_ERGEBNIS_V1
    if not offen:   # KANAL_ERGEBNIS_V1: nichts geht ans Werkzeug -- gleicht der gelesene Ist dem Wunsch, endet ein stehender Fehler (sonst bleibt er)
        ke_heilen(LZ_ORDNER, ist_w, ziel_w, anwenden, setz, KE_LAUF)   # KANAL_ERGEBNIS_V1
    if revert_faellig:
        ST['last_revert'] = str(JETZT.date())
    datei.atomar_schreiben(STATE, json.dumps(ST, indent=1))   # STATE_ATOMAR_V1

if _TEST[1]:   # TEST_SPERRE_V1: eine Test-Datei, die nicht gilt, haelt nie an -- ihr Grund steht in der Spalte ergebnis (ohne 'rc', der Zeuge zaehlt weiter richtig)
    ergebnis = '%s [%s]' % (ergebnis, _TEST[1])   # TEST_SPERRE_V1
import csv
logf = os.path.join(DIR, 'log.csv')
KOPF = ['ts']
for _n in ORDER:
    KOPF += ['ziel_' + _n, 'ist_' + _n, 'last_' + _n, 'apply_' + _n]
KOPF += ['batcontrol', 'ergebnis'] + ['info_' + _n for _n in ORDER]
if os.path.exists(logf):
    with open(logf) as _f:
        if _f.readline().strip().split(',') != KOPF:
            os.rename(logf, os.path.join(DIR, 'log_alt_bis_%s.csv'
                                         % JETZT.strftime('%Y%m%d_%H%M')))
neu = not os.path.exists(logf)
with open(logf, 'a', newline='') as f:
    w = csv.writer(f)
    if neu:
        w.writerow(KOPF)
    _row = [JETZT.isoformat()]
    for _n in ORDER:
        _row += [ziel_w[_n], ist_w[_n], ST['last_applied_' + _n], anwenden[_n]]
    _row += ['-', ergebnis] + [infos[_n] for _n in ORDER]   # K07_BC_WEG_V1: Spalte batcontrol bleibt (gleicher Kopf), batcontrol ist abgebaut
    w.writerow(_row)
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Anhang am Lauf-Ende (EW1 T2) ----
mm_abschluss('normal')
# ---- MM_ENDE ----
