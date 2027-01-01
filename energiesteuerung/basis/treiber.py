# -*- coding: ascii -*-
"""basis.treiber -- TREIBER_RAHMEN_V4 (WP_ANHALTEN_V1, 03.12.2026, Buendel e3412c; Rueckweg ein --zurueck e3412c); davor TREIBER_RAHMEN_V3 (SPERRE_V1, 01.12.2026, S4B); vorher TREIBER_RAHMEN_V2 (EW2 par. 2, T2; Sitzung EW1-4, 14.11.2026; V2 nach dem Gegner: Handpause je Stellweg,
Stellweg-Zusaetze, fehlender Stellweg, plan_status, Heilung, Marker vor jedem Schreiben): der Rahmen, den jeder Geraete-Treiber nutzt.

Er liest die Absicht (ABSICHT_V1, ~/verteiler/absicht.json), kennt je Stellweg Steller, Normalzustand, Schutzregeln und hand_pause_s
(STELLER_V1, ueber basis.anlage.stellweg(name) oder vom Aufrufer gereicht) und fuehrt je Lauf genau diese Kette:
  Geraet lesen -> Soll (frische, gute Absicht: status UND plan_status OK, hoechstens FRISCH_MIN alt; sonst Normalzustand; FEHLT der
  Stellweg in einer guten Absicht, wird gar nicht gestellt) -> Steller niemand/fremd: nie schreiben -> eigener Modus ohne Frist
  (frist_tot): FEHLER und Heilung, nie OK -> zweiter Schreiber: STOPP -> Handvorrang (Geraet meldet 'hand' oder Ist != zuletzt
  Geschriebenes): PAUSE fuer hand_pause_s (Vorgabe 900 s), auch wenn das Geraet inzwischen zurueckfaellt -> Faehigkeit fuer Wort,
  Zeilen- UND Stellweg-Zusaetze (was der Treiber nicht kann, lehnt er ab und meldet es; reine Auskunft wird gemeldet; nie ein stiller
  Ersatz) -> Schutzregeln (auf einer Kopie; nur zum Normalzustand hin, gemeldet) -> nur bei Abweichung schreiben (Marker unmittelbar
  davor noch einmal) -> zuruecklesen -> Ergebnis in den Fehlerkanal.
Fehlerkanal: <ordner>/<stellweg>/kanal.json je Lauf, atomar, mit echtem Zeitstempel, auch im Schatten; Feld 'sensor' {state, attributes}
fuer einen spaeteren Sensor; laesst er sich nicht schreiben, wird ein Minimal-Kanal (Status, Zeit, Fehler) nachgeschoben.
Zustand: <ordner>/<stellweg>/zustand.json (am Ende jedes Laufs gesichert). Sperre je Geraet: flock <ordner>/sperre_<geraet>.lock.
Scharf nur hinter der Dreifach-Sperre: (1) Aufruf mit scharf (--scharf), (2) Marker-Datei <ordner>/<stellweg>/SCHARF_OK (Akt des Nutzers),
(3) der Standort nennt genau diesen Treiber als Steller. Fehlt eines, rechnet der Lauf und meldet 'wuerde schreiben'.
NICHT_SCHARF_V1 (24.11.2026, S4 Teil A1, ANLAGE_V19): dazu (4) der Stellweg steht nicht in nicht_scharf des Standorts (basis.anlage.nicht_scharf(),
bzw. gereicht['nicht_scharf'] = Grund) -- ein Stellweg ohne bestandenen Test oder mit zweitem Schreiber schreibt nie, auch mit Marker, auch nicht
im geordneten Beenden. Ein unlesbarer Eintrag gilt als nicht scharf (fail-safe); ein Standort ohne die Funktion (alte anlage.py) als ohne Eintrag.
Nur lauf() und beenden(); stellweg_holen() bleibt unveraendert (die Manager am Referenzstandort lesen es).
Geraete-Schnittstelle: treiber, sperre_name, faehigkeiten() -> {'woerter', 'zusaetze', 'auskunft', 'nicht_verfuegbar'},
  pruefe(wort, zusatz), lesen(zustand) -> {'ok', 'fehler', 'wort', 'roh', 'zweiter', 'hand', 'frist_tot', 'stellbar', 'grund', 'hinweise'},
  abweichung(soll, ist, zustand), schreiben(soll, ist, zustand), zuruecklesen(soll, zustand), beenden(zustand); wahlweise heilen(zustand),
  zeitgrenze(s) (Gesamt-Zeitgrenze je Lauf) und das Attribut speichern (vom Rahmen gesetzt: sichert den Zustand sofort).
SPERRE_V1 (TREIBER_RAHMEN_V3, 01.12.2026, S4B, Buendel e3212a): der Schutz des Motors. sperre_lesen(home=None) liest ~/motor/not_aus.json
(NOT_AUS_V1; liegt sie, ist Not-Aus aktiv; kaputt, fremde Fassung oder Symlink = aktiv, fail-safe) und ~/motor/scharf.json (SCHARF_V1; ein Stellweg mit
"scharf": false ist aus; kaputt oder fremde Fassung = ALLE aus) -> {'not_aus', 'aus', 'alle_aus', 'eintraege'}; wirft nie. Den Ordner ersetzt nur
im Selbsttest/Gate die Umgebung TREIBER_MOTOR_ORDNER (und nur ohne home). absicht_lesen() fragt ZUERST den Not-Aus: aktiv -> (None, 'Not-Aus seit
HH:MM (von X)' bzw. 'Not-Aus (Datei unlesbar)'); danach die Pruefungen von V2 unveraendert. Gilt die Absicht und ist ein Stellweg aus (oder alle),
kommt eine TIEFE KOPIE zurueck, in der jeder betroffene Stellweg der Absicht den Status 'NICHT SCHARF: aus seit HH:MM (von X)' bzw. 'NICHT SCHARF:
<grund>' traegt (Zeilen bleiben) -- jeder Leser stellt dann seinen Normalzustand (seit EW8). Ohne die zwei Dateien ist die Rueckgabe dasselbe
Objekt wie in V2. Die Woerter NOT_AUS_TEXT und NICHT_SCHARF_TEXT liest platte.py im Kanal der Manager.
WP_ANHALTEN_V1 (TREIBER_RAHMEN_V4, 03.12.2026, Buendel e3412c, Nutzer 03.12. ~10:35 'so wie vorgeschlagen'): die Waermepumpe anhalten. wp_anhalten_lesen(home=None)
liest ~/motor/wp_anhalten.json (WP_ANHALTEN_V1 {fassung, seit, von, rolle Admin|Nutzer}; Eigentuemer motor.py, eine EIGENE Datei neben not_aus.json:
die Akku-Leser pruefen dort die Fassung NOT_AUS_V1 -- ein Bereich in derselben Datei hiesse fuer jeden alten Leser 'kaputt = Akku-Not-Aus') ->
None (Datei fehlt: wie vor e3412c) | {'seit', 'von', 'rolle', 'grund', 'kaputt'}; kaputt, fremde Fassung, Symlink, zu gross, ohne seit/von oder
mit einer anderen Rolle = angehalten mit kaputt True (fail-safe: WP aus). Wirft nie. Leser: der Verteiler (V134 WP_ANHALTEN_V1: plant die WP aus),
platte.py (Zeuge: nur eine kaputte Datei ist ein Befund), motor.py (eigener Leser, gleicher Vertrag; sperre_gate W). absicht_lesen und
sperre_lesen bleiben, wie sie sind: die Akku-Stellwege sieht die WP-Sperre nicht.
Wirft nie aus lauf()/beenden(). Nur Standardbibliothek, Python >= 3.9.
Selbsttest (ohne Geraet, ohne Netz, schreibt nur in einen Temp-Ordner): python3 -B ~/basis/treiber.py --selbsttest
"""
import copy
import datetime as _dt
import errno
import fcntl
import json
import os
import re
import shutil
import sys
import tempfile
import time

FASSUNG = 'TREIBER_RAHMEN_V4'   # WP_ANHALTEN_V1 (V3: ohne WP-Sperre; V2: ohne Schutz des Motors)
ABSICHT_FASSUNG = 'ABSICHT_V1'
FRISCH_MIN = 30.0          # ABSICHT_V1: Frische-Regel der Leser
ZUKUNFT_MIN = 5.0          # ein Stand mehr als 5 min in der Zukunft ist kein echter Zeitstempel -> gilt nicht
WEG_AB_MIN = 10            # RUECKKEHR_V1: so lange ohne Lauf heisst 'die Steuerung war aus' (ein Lauf kommt jede Minute)
HAND_PAUSE_S = 900.0       # Vorgabe, wenn der Stellweg kein hand_pause_s nennt (Betriebsentscheidung des Nutzers, offen) [BEREINIGT_V1]
FREMD_GERAET = True        # FREMD_GERAET_V1 (31.12.2026): eine Automation stellte eine Warmwasser-Waermepumpe zurueck, sobald die App sie einschaltete; die App schaltete jede Minute dagegen und
                           # sagte nichts. Jeder Treiber merkt sich jetzt, wie oft etwas anderes seinen Wert gleich wieder verstellt (fremd_merken), der Waechter meldet es (Feld fremd im Kanal).
                           # Rueckweg: sed -i 's/^FREMD_GERAET = True/FREMD_GERAET = False/' basis/treiber.py
FREMD_SCHNELL_S = 300.0    # so bald nach unserem Stellen zurueckgestellt: kein Abschalttimer im Geraet (NACHLADEN_V1 kennt die ab 5 min) und kaum ein Mensch, wenn es sich wiederholt
FREMD_N = 3                # so oft in FREMD_FENSTER_S, dann stellen zwei dasselbe Geraet. Geschaltet wird danach genau wie vorher: eine Ruhezeit war gebaut und fiel wieder weg (31.12.2026), denn
                           # in ihr gehoerte ein laufendes Geraet niemandem, auch nicht dem Not-Aus, und nach einer Funkstoerung blieb es eine Stunde kalt
FREMD_FENSTER_S = 6 * 3600.0
FREMD_GUT_S = 600.0        # steht unser Wert so lange (oder doppelt so lange, wie er bisher hielt), ist es vorbei
SPERRE_WARTE_S = 20.0      # so lange wartet ein Lauf auf die Geraete-Sperre, dann Ausfall dieses Laufs (gemeldet)
LAUF_MAX_S = 300.0         # Gesamt-Zeitgrenze je Lauf (an das Geraet gereicht)
KANN_FRISCH_S = 3600.0     # ENDE_KANN_V1: so lange gilt nach dem Ende, was das Geraet zuletzt konnte (wie im evcc-Treiber)
STELLER = ('eigen', 'evcc', 'ha_profil', 'niemand')
MARKER = 'SCHARF_OK'
_OK = re.compile(r'^OK\b')
NOT_AUS_TEXT = 'Not-Aus'               # SPERRE_V1: steht im Grund jeder Rueckgabe im Not-Aus (platte.py liest es im Kanal)
NICHT_SCHARF_TEXT = 'NICHT SCHARF'     # SPERRE_V1: Status-Anfang eines Stellwegs, der aus ist (platte.py liest es im Kanal)
NOT_AUS_FASSUNG = 'NOT_AUS_V1'         # SPERRE_V1: ~/motor/not_aus.json (Eigentuemer motor.py)
SCHARF_FASSUNG = 'SCHARF_V1'           # SPERRE_V1: ~/motor/scharf.json (Eigentuemer motor.py)
MOTOR_ORDNER_ENV = 'TREIBER_MOTOR_ORDNER'   # SPERRE_V1: ersetzt ~/motor (nur Selbsttest und Gates, nur ohne home)
SPERRE_MAX_BYTES = 64 * 1024           # SPERRE_V1: groesser = kaputt (fail-safe)
NUR_ZEIGEN = 'nur_zeigen'              # NUR_ZEIGEN_V1: Feld art in not_aus.json -- das ganze Haus samt Waermepumpe, der Plan rechnet weiter
WP_DATEI = 'wp_anhalten.json'          # WP_ANHALTEN_V1: ~/motor/wp_anhalten.json (Eigentuemer motor.py)
WP_FASSUNG = 'WP_ANHALTEN_V1'          # WP_ANHALTEN_V1
WP_ROLLEN = ('Admin', 'Nutzer')        # WP_ANHALTEN_V1: wer angehalten hat, als Rolle (der Verteiler nennt sie im Status)
WP_TEXT = 'Waermepumpe angehalten'     # WP_ANHALTEN_V1: Anfang jedes Grunds


def ordner_std():
    return os.path.join(os.path.expanduser('~'), 'treiber')


def absicht_std():
    return os.path.join(os.path.expanduser('~'), 'verteiler', 'absicht.json')


def jetzt():
    return _dt.datetime.now(_dt.timezone.utc).astimezone()


def iso(t):
    return t.isoformat(timespec='seconds')


def parse_iso(s):
    """-> datetime mit Zeitzone; ohne Zeitzone oder unlesbar: ValueError"""
    if not isinstance(s, str):
        raise ValueError('kein Zeitstempel: %r' % (s,))
    t = _dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
    if t.tzinfo is None:
        raise ValueError('Zeitstempel ohne Zeitzone: %s' % s)
    return t


def fehler_text(ex, n=160):
    return ('%s: %s' % (type(ex).__name__, ex)).replace('\n', ' ')[:n]


def ist_ok(s):
    return isinstance(s, str) and bool(_OK.match(s))


def atomar(pfad, obj, rechte=None):
    """JSON atomar schreiben; rechte (z. B. 0o644) gelten schon vor dem Umbenennen, am offenen Deskriptor -- nie ueber den Pfad (er kann ein Verweis geworden sein)"""
    d = os.path.dirname(os.path.abspath(pfad))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.' + os.path.basename(pfad) + '.', suffix='.tmp', dir=d)
    try:
        with os.fdopen(fd, 'w', encoding='ascii') as f:
            json.dump(obj, f, ensure_ascii=True, sort_keys=True, indent=1)
            if rechte is not None:
                os.fchmod(f.fileno(), rechte)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, pfad)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def json_lesen(pfad):
    """-> (obj, '') oder (None, grund)"""
    try:
        with open(pfad, encoding='utf-8') as f:
            return json.load(f), ''
    except FileNotFoundError:
        return None, 'Datei fehlt'
    except Exception as e:
        return None, fehler_text(e)


# ---------------- Schutz des Motors (SPERRE_V1) ----------------
def motor_ordner(home=None):   # SPERRE_V1
    """der Ordner mit not_aus.json und scharf.json: <home>/motor; ohne home ~/motor oder TREIBER_MOTOR_ORDNER (Selbsttest, Gates)"""
    if home is None:
        e = os.environ.get(MOTOR_ORDNER_ENV)
        if e:
            return e
        home = os.path.expanduser('~')
    return os.path.join(home, 'motor')


def _sperre_json(pfad):   # SPERRE_V1
    """-> (obj, '') | (None, 'fehlt') | (None, 'kaputt'); jeder andere Lesefehler als 'fehlt' ist kaputt (fail-safe); ein Symlink (auch ein toter)
    ist kaputt, nie 'fehlt' (Nachbesserung e3212a)"""
    if os.path.islink(pfad):   # SPERRE_V1 (Nachbesserung)
        return None, 'kaputt'
    try:
        with open(pfad, 'rb') as f:
            roh = f.read(SPERRE_MAX_BYTES + 1)
    except FileNotFoundError:
        return None, 'fehlt'
    except Exception:
        return None, 'kaputt'
    if len(roh) > SPERRE_MAX_BYTES:
        return None, 'kaputt'
    try:
        return json.loads(roh.decode('utf-8')), ''
    except Exception:
        return None, 'kaputt'


def _sperre_hhmm(s):   # SPERRE_V1
    try:
        return parse_iso(s).strftime('%H:%M')
    except Exception:
        return None


def _sperre_von(v):   # SPERRE_V1
    return ' '.join(v.split())[:60] if isinstance(v, str) and v.strip() else None


def sperre_lesen(home=None):   # SPERRE_V1
    """-> {'not_aus': None | {'seit', 'von', 'grund'}, 'aus': {stellweg: grund}, 'alle_aus': None | grund, 'eintraege': {stellweg: {'seit',
    'von', 'grund'}}} (eintraege: die Felder von scharf.json je Stellweg, der aus ist -- fuer platte.py und motor.py). Wirft nie; was nicht
    lesbar ist, sperrt (Not-Aus-Datei kaputt: Not-Aus aktiv; scharf-Datei kaputt: alle aus)."""
    r = {'not_aus': None, 'aus': {}, 'alle_aus': None, 'eintraege': {}}
    try:
        d = motor_ordner(home)
        n, g = _sperre_json(os.path.join(d, 'not_aus.json'))
        if g != 'fehlt':
            hm = _sperre_hhmm(n.get('seit')) if isinstance(n, dict) else None
            von = _sperre_von(n.get('von')) if isinstance(n, dict) else None
            if isinstance(n, dict) and n.get('fassung') == NOT_AUS_FASSUNG and hm and von:
                r['not_aus'] = {'seit': n['seit'], 'von': von, 'grund': '%s seit %s (von %s)' % (NOT_AUS_TEXT, hm, von)}
                if n.get('art') == NUR_ZEIGEN:   # NUR_ZEIGEN_V1: der Grund beginnt weiter mit Not-Aus (platte.py und waechter lesen das Wort)
                    r['not_aus'].update(art=NUR_ZEIGEN, grund='%s, nur zeigen seit %s (von %s)' % (NOT_AUS_TEXT, hm, von))
            else:
                r['not_aus'] = {'seit': None, 'von': None, 'grund': 'Not-Aus-Datei unlesbar', 'art': NUR_ZEIGEN}   # im Zweifel das Groessere: auch die Waermepumpe laesst los
        s, g = _sperre_json(os.path.join(d, 'scharf.json'))
        if g != 'fehlt':
            sws = s.get('stellwege') if isinstance(s, dict) and s.get('fassung') == SCHARF_FASSUNG else None
            if not isinstance(sws, dict) or any(not isinstance(e, dict) or not isinstance(e.get('scharf'), bool) for e in sws.values()):
                r['alle_aus'] = 'scharf-Datei unlesbar'
            else:
                for name, e in sws.items():
                    if e['scharf'] is False:
                        hm, von = _sperre_hhmm(e.get('seit')), _sperre_von(e.get('von'))
                        r['aus'][name] = 'aus seit %s (von %s)' % (hm or '?', von or '?')
                        r['eintraege'][name] = {'seit': e.get('seit') if hm else None, 'von': von,
                                                'grund': ' '.join(e['grund'].split())[:160] if isinstance(e.get('grund'), str) else ''}
    except Exception as e:
        return {'not_aus': {'seit': None, 'von': None, 'grund': 'Sperre nicht lesbar (%s)' % fehler_text(e, 80), 'art': NUR_ZEIGEN}, 'aus': {},
                'alle_aus': 'Sperre nicht lesbar', 'eintraege': {}}
    return r


def not_aus_grund(na):   # SPERRE_V1
    """der Grund, den absicht_lesen im Not-Aus nennt"""
    return na['grund'] if na.get('seit') is not None else '%s (Datei unlesbar)' % NOT_AUS_TEXT


def sperre_anwenden(a, sp):   # SPERRE_V1
    """gute Absicht a + sperre_lesen() -> a selbst (kein Stellweg der Absicht ist aus) oder eine TIEFE KOPIE, in der jeder Stellweg der Absicht,
    der aus ist (alle bei alle_aus), den Status 'NICHT SCHARF: <grund>' traegt; Zeilen und alles andere bleiben."""
    sws = a['stellwege']
    betr = sorted(sws) if sp.get('alle_aus') else sorted(n for n in sp.get('aus') or {} if n in sws)
    if not betr:
        return a
    k = copy.deepcopy(a)
    for n in betr:
        if isinstance(k['stellwege'][n], dict):
            k['stellwege'][n]['status'] = '%s: %s' % (NICHT_SCHARF_TEXT, sp.get('alle_aus') or sp['aus'][n])
    return k


def nur_zeigen_wp(sp, home=None):   # NUR_ZEIGEN_V1
    """sperre_lesen() -> der Grund, warum die App die Waermepumpe jetzt loslaesst, sonst None. Der gewoehnliche Not-Aus trifft sie nie (WP_NOT_AUS_V1). Hat ein Mensch
    sie eigens angehalten, bleibt sie das: loslassen hiesse an manchen Haeusern, dass sie wieder heizt."""
    na = (sp or {}).get('not_aus') or {}
    return na.get('grund') if na.get('art') == NUR_ZEIGEN and wp_anhalten_lesen(home) is None else None


def wp_anhalten_lesen(home=None):   # WP_ANHALTEN_V1
    """-> None (keine Datei: die WP folgt dem Plan wie vor e3412c) | {'seit', 'von', 'rolle', 'grund', 'kaputt'}. Liegt die Datei, ist die WP angehalten;
    ist sie unlesbar (kaputt, fremde Fassung, Symlink, zu gross, seit ohne Zone, von leer, Rolle unbekannt), auch -- kaputt True, seit/von/rolle None,
    grund 'Waermepumpe angehalten (Datei unlesbar)' (fail-safe: WP aus). Den Ordner ersetzt wie bei sperre_lesen nur ohne home die Umgebung
    TREIBER_MOTOR_ORDNER. Wirft nie."""
    try:
        n, g = _sperre_json(os.path.join(motor_ordner(home), WP_DATEI))
        if g == 'fehlt':
            return None
        hm = _sperre_hhmm(n.get('seit')) if isinstance(n, dict) else None
        von = _sperre_von(n.get('von')) if isinstance(n, dict) else None
        if isinstance(n, dict) and n.get('fassung') == WP_FASSUNG and hm and von and n.get('rolle') in WP_ROLLEN:
            return {'seit': n['seit'], 'von': von, 'rolle': n['rolle'], 'grund': '%s (seit %s, von %s)' % (WP_TEXT, hm, n['rolle']), 'kaputt': False}
    except Exception:
        pass
    return {'seit': None, 'von': None, 'rolle': None, 'grund': '%s (Datei unlesbar)' % WP_TEXT, 'kaputt': True}


# ---------------- Absicht ----------------
def absicht_lesen(pfad, t):
    """-> (absicht, grund); absicht None, wenn sie nicht gilt (Not-Aus, fehlt, kaputt, falsche Fassung, alt, Zukunft, status/plan_status nicht
    OK). SPERRE_V1: Not-Aus zuerst; ein Stellweg, der aus ist, kommt in einer tiefen Kopie mit Status NICHT SCHARF."""
    sp = sperre_lesen()   # SPERRE_V1
    if sp['not_aus'] is not None:   # SPERRE_V1
        return None, not_aus_grund(sp['not_aus'])   # SPERRE_V1
    a, g = json_lesen(pfad)
    if a is None:
        return None, 'keine Absicht (%s)' % g
    if not isinstance(a, dict):
        return None, 'Absicht ist kein Objekt'
    if a.get('fassung') != ABSICHT_FASSUNG:
        return None, 'Absicht hat Fassung %r statt %s' % (a.get('fassung'), ABSICHT_FASSUNG)
    try:
        stand = parse_iso(a.get('stand'))
    except Exception as e:
        return None, 'Absicht ohne echten Zeitstempel (%s)' % fehler_text(e, 80)
    alter = (t - stand).total_seconds() / 60.0
    if alter > FRISCH_MIN:
        return None, 'Absicht alt (%.0f min, Grenze %.0f)' % (alter, FRISCH_MIN)
    if alter < -ZUKUNFT_MIN:
        return None, 'Absicht-Zeitstempel %.0f min in der Zukunft' % -alter
    if not ist_ok(a.get('status')):
        return None, 'Absicht meldet %s' % str(a.get('status'))[:80]
    if not ist_ok(a.get('plan_status')):
        return None, 'Plan der Absicht meldet %s' % str(a.get('plan_status'))[:80]
    if not isinstance(a.get('stellwege'), dict):
        return None, 'Absicht ohne stellwege'
    a = sperre_anwenden(a, sp)   # SPERRE_V1
    return a, 'Absicht frisch (%.0f min)' % max(alter, 0.0)


def wort_regel_hausakku(z):
    """ABSICHT_V1 Wort-Regel hausakku (feste Reihenfolge)"""
    if z.get('ladeleistung_w') is not None:
        return 'laden'
    if z.get('entladen_max_w') == 0:
        return 'halten'
    if z.get('laden_max_w') == 0:
        return 'nicht_laden'
    return 'frei'


def soll_aus_absicht(a, name, t):
    """-> (soll, grund, fehlt); soll None -> Normalzustand (grund sagt warum); fehlt True -> der Stellweg fehlt in der guten Absicht
    (der Standort hat an seinem Platz kein Ding): gar nicht stellen."""
    if name not in a['stellwege']:
        return None, 'Stellweg %s fehlt in der Absicht (kein Ding an seinem Platz)' % name, True
    sw = a['stellwege'][name]
    if not isinstance(sw, dict):
        return None, 'Stellweg %s in der Absicht kaputt' % name, False
    if not ist_ok(sw.get('status')):
        return None, 'Stellweg %s meldet %s' % (name, str(sw.get('status'))[:80]), False
    zeilen = sw.get('zeilen')
    if not isinstance(zeilen, list):
        return None, 'Stellweg %s ohne zeilen' % name, False
    szus = sw.get('zusatz') or {}
    if not isinstance(szus, dict):
        return None, 'Stellweg %s: zusatz kaputt' % name, False
    treffer = None
    for z in zeilen:
        try:
            ab = parse_iso(z['ab'])
            bis = None if z.get('bis') is None else parse_iso(z['bis'])
        except Exception as e:
            return None, 'Zeile unlesbar (%s)' % fehler_text(e, 80), False
        if ab <= t and (bis is None or t < bis):
            treffer = z
    if treffer is None:
        return None, 'keine Zeile fuer jetzt (%d Zeilen)' % len(zeilen), False
    wort = treffer.get('wort')
    zusatz = treffer.get('zusatz') or {}
    if not isinstance(wort, str) or not isinstance(zusatz, dict):
        return None, 'Zeile ohne Wort oder Zusatz', False
    if name == 'hausakku' and wort != wort_regel_hausakku(zusatz):
        return None, 'Wort %s passt nicht zu den Zusaetzen (Wort-Regel: %s)' % (wort, wort_regel_hausakku(zusatz)), False
    return {'wort': wort, 'zusatz': dict(zusatz), 'quelle': 'Absicht', 'ab': treffer.get('ab'), 'bis': treffer.get('bis'),
            'grund': treffer.get('grund'), 'stellweg_zusatz': dict(szus),
            **({'satz': treffer['satz']} if isinstance(treffer.get('satz'), str) else {})}, 'Zeile ab %s' % treffer.get('ab'), False


# ---------------- wer stellt (STELLER_V1) ----------------
def nicht_scharf_holen(name, gereicht=None, anlage_mod=None):
    """NICHT_SCHARF_V1: -> None (der Stellweg darf scharf sein) oder der Grund, warum an ihm niemand schreibt. Wirft nie. Auch mit gereichtem
    Stellweg (--wer-stellt) wird der Standort gefragt -- das Strengere gilt (Zweitpruefer e1812b); dort sperrt nur ein Eintrag oder ein kaputter
    Eintrag (ValueError), ein fehlender oder nicht ladbarer Standort nicht (der Aufrufer reicht ja selbst, wer stellt)."""
    if gereicht is not None:
        v = gereicht.get('nicht_scharf') if isinstance(gereicht, dict) else None
        if v is not None and v is not False:
            return v if isinstance(v, str) and v.strip() else 'nicht scharf (gereicht: %r)' % (v,)
        try:
            if anlage_mod is None:
                sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                from basis import anlage as anlage_mod
            f = getattr(anlage_mod, 'nicht_scharf', None)
            N = f() if f is not None else {}
        except ValueError as e:
            return 'Eintrag nicht_scharf nicht lesbar: %s' % fehler_text(e, 100)
        except Exception:
            return None
        if not isinstance(N, dict) or name not in N:
            return None
        g = N.get(name)
        return g if isinstance(g, str) and g.strip() else 'nicht scharf'
    try:
        if anlage_mod is None:
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from basis import anlage as anlage_mod
        f = getattr(anlage_mod, 'nicht_scharf', None)
    except Exception as e:
        return 'Standort nicht lesbar: %s' % fehler_text(e, 100)
    if f is None:   # ein Standort-Modul vor ANLAGE_V19 kennt keinen Eintrag
        return None
    try:
        N = f()
    except Exception as e:
        return 'Eintrag nicht_scharf nicht lesbar: %s' % fehler_text(e, 100)
    if not isinstance(N, dict):
        return 'Eintrag nicht_scharf kein Objekt'
    if name not in N:
        return None
    g = N.get(name)
    return g if isinstance(g, str) and g.strip() else 'nicht scharf'   # ein Eintrag ohne brauchbaren Grund sperrt trotzdem (Zweitpruefer e1812b)


def stellweg_holen(name, gereicht=None, anlage_mod=None):
    """-> (stellweg, grund); stellweg None -> es wird nichts gestellt."""
    if gereicht is not None:
        sw = gereicht
    else:
        try:
            if anlage_mod is None:
                sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                from basis import anlage as anlage_mod
            f = anlage_mod.stellweg
        except AttributeError:
            return None, "Standort kennt 'wer stellt' noch nicht (basis.anlage.stellweg fehlt)"
        except Exception as e:
            return None, 'Standort nicht lesbar: %s' % fehler_text(e, 100)
        try:
            sw = f(name)
        except Exception as e:
            return None, 'Standort: %s' % fehler_text(e, 100)
    if not isinstance(sw, dict):
        return None, 'wer stellt: kein Objekt'
    if sw.get('name') != name:
        return None, 'wer stellt: Name %r statt %r' % (sw.get('name'), name)
    if sw.get('steller') not in STELLER:
        return None, 'wer stellt: Steller %r unbekannt' % (sw.get('steller'),)
    n = sw.get('normal')
    if not isinstance(n, dict) or not isinstance(n.get('wort'), str) or not isinstance(n.get('zusatz', {}), dict):
        return None, 'wer stellt: Normalzustand fehlt oder kaputt'
    sch = sw.get('schutz', [])
    if not isinstance(sch, list) or any(not isinstance(s, dict) or not isinstance(s.get('name'), str) for s in sch):
        return None, 'wer stellt: Schutzregeln kaputt'
    hp = sw.get('hand_pause_s', HAND_PAUSE_S)
    if isinstance(hp, bool) or not isinstance(hp, (int, float)) or hp < 0:
        return None, 'wer stellt: hand_pause_s kaputt (%r)' % (hp,)
    return sw, 'Steller %s' % sw['steller']


def _loslassen(name, geraet, zustand, erg, darf, d, pause=False):
    """PREISGRENZE_V1, STOPP_ZURUECK_V1: stellt der Treiber gerade nicht, nimmt er zurueck, was ohne ihn weiterwirkt. pause: nur die kurze Pause nach einem Handgriff. Wirft nie."""
    if not hasattr(geraet, 'loslassen') or not darf or not _marker_noch(d):
        return
    try:
        w = geraet.loslassen(zustand, pause)
    except Exception as e:
        w = {'ok': False, 'gesendet': False, 'fehler': fehler_text(e)}
    if w is None:
        return
    _journal(name, geraet, d, None)   # STELLJOURNAL_V1
    erg['schreiben'] = w   # STOPP_ZURUECK_V1: die Seite zeigt, was hinausging (motor.py evcc_fenster)
    erg['geschrieben'] = bool(w.get('gesendet'))
    if not w.get('ok') and not pause and not str(erg['status']).startswith('STOPP'):   # ein STOPP wird ohnehin gemeldet, die anderen Gruende nicht: dort stuende unser Wert still weiter
        erg['status'] = 'FEHLER: nicht zurueckgenommen: %s (%s)' % (w.get('fehler'), erg['status'])
    erg['meldungen'].append('zurueckgenommen: %s' % w.get('text') if w.get('ok') else 'nicht zurueckgenommen: %s' % w.get('fehler'))


def fremd_programm(z):
    """FREMD_GERAET_V1: nennt Home Assistant am Zustand z als Ausloeser etwas in Home Assistant (context.parent_id: eine Automation oder ein Skript hat reagiert)? Ein Mensch, ein Timer im Geraet
    und eine Automation nach der Uhr haben keinen."""
    return bool(((z if isinstance(z, dict) else {}).get('context') or {}).get('parent_id'))


def fremd_merken(zustand, t, seit, programm=False, pause_s=0.0, wer=''):
    """FREMD_GERAET_V1: etwas anderes hat verstellt, was die App vor seit Sekunden gestellt hat (t: Epoche). Gezaehlt wird, was gleich danach kommt oder sicher ein Programm war;
    mehrere Kontakte (wer) in einem Lauf zaehlen einmal."""
    if not FREMD_GERAET or seit is None or seit < 0 or not (programm or seit < FREMD_SCHNELL_S):   # unter 0: der Wert stand schon vorher so, unserer kam nie an
        return
    f = _fremd_stand(zustand, t, pause_s)
    if not f['log'] or t - f['log'][-1][0] >= 1.0:
        f['log'] = (f['log'] + [[round(t, 1), round(seit, 1), wer]])[-10:]
    f.update(ab=f['ab'] if f['ab'] is not None else f['log'][0][0], an=f['an'] or len(f['log']) >= FREMD_N)
    zustand['g_fremd_stellt'] = f


def _fremd_stand(zustand, t, pause_s=0.0):
    """der Merker ohne das, was zu lange her ist. Wer nach einer Hand lange wartet (pause_s), braucht fuer dieselbe Zahl von Versuchen laenger. an: einmal erkannt, gilt es, solange noch zwei
    im Fenster stehen (sonst kaeme und ginge die Meldung, wenn der andere nur alle zwei bis drei Stunden stellt)"""
    f = zustand.get('g_fremd_stellt')
    f = f if isinstance(f, dict) else {}
    zahl = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)   # noqa: E731
    fenster = max(FREMD_FENSTER_S, (FREMD_N + 0.5) * (pause_s or 0.0))
    log = [x for x in (f.get('log') if isinstance(f.get('log'), list) else []) if isinstance(x, list) and len(x) == 3 and zahl(x[0]) and zahl(x[1]) and 0 <= t - x[0] < fenster]
    return {'log': log, 'ab': f.get('ab') if log and zahl(f.get('ab')) and 1e9 < f['ab'] <= t else log[0][0] if log else None, 'an': len(log) >= FREMD_N or f.get('an') is True and len(log) >= 2}


def fremd_steht(zustand, t, seit, pause_s=0.0, wer=''):
    """FREMD_GERAET_V1: unser Wert steht seit seit Sekunden unveraendert -> haelt er deutlich laenger als bisher, ist der andere weg und die Zaehlung vergessen"""
    f = _fremd_stand(zustand, t, pause_s)
    hier = [2 * x[1] for x in f['log'] if x[2] == wer]
    if hier and seit is not None and seit >= max(hier + [FREMD_GUT_S]):
        f['log'] = [x for x in f['log'] if x[2] != wer]
        zustand['g_fremd_stellt'] = dict(f, ab=f['log'][0][0] if f['log'] else None)


def fremd_lage(zustand, t, pause_s=0.0):
    """FREMD_GERAET_V1 -> {n, seit, zuletzt} fuer den Kanal, wenn zwei dasselbe Geraet stellen, sonst None"""
    f = _fremd_stand(zustand, t, pause_s)
    um = lambda x: iso(_dt.datetime.fromtimestamp(x, _dt.timezone.utc).astimezone())   # noqa: E731
    return {'n': len(f['log']), 'seit': um(f['ab']), 'zuletzt': um(f['log'][-1][0])} if FREMD_GERAET and f['an'] else None


def hand_pause_s(sw):
    return float(sw.get('hand_pause_s', HAND_PAUSE_S))


def hand_gilt_s(geraet, zustand, sw):
    """HAND_EIN_V1: so lange gilt dieser Griff des Menschen; ein Geraet darf mehr geben (wp_ha.py: wer die gesperrte Waermepumpe einschaltet, will es warm haben). Wirft nie."""
    p = hand_pause_s(sw)
    try:
        return max(p, float(geraet.hand_gilt_s(zustand, p))) if hasattr(geraet, 'hand_gilt_s') else p
    except Exception:   # noqa: BLE001
        return p


def normal_soll(sw, grund):
    n = sw['normal']
    return {'wort': n['wort'], 'zusatz': dict(n.get('zusatz') or {}), 'quelle': 'Normalzustand', 'grund': grund, 'text': n.get('text'),
            'stellweg_zusatz': {}}


def pruefe_faehig(geraet, soll):
    """-> (None | Grund der Ablehnung, Meldungen). Wort, Zusaetze der Zeile und des Stellwegs: was der Treiber nicht stellt und nicht als
    reine Auskunft kennt, wird abgelehnt."""
    f = geraet.faehigkeiten() or {}
    mel = []
    if soll['wort'] not in (f.get('woerter') or []):
        return 'Wort %s kann der Treiber %s hier nicht (kann: %s)' % (soll['wort'], geraet.treiber, ', '.join(f.get('woerter') or []) or 'nichts'), mel
    zus = f.get('zusaetze') or []
    fremd = sorted(k for k in soll['zusatz'] if k not in zus)
    if fremd:
        return 'Zusatz %s (Zeile) kann der Treiber %s nicht' % (', '.join(fremd), geraet.treiber), mel
    szus = soll.get('stellweg_zusatz') or {}
    ausk = sorted(k for k in szus if k not in zus and k in (f.get('auskunft') or []))
    fremd = sorted(k for k in szus if k not in zus and k not in (f.get('auskunft') or []))
    if fremd:
        return 'Zusatz %s (Stellweg) kann der Treiber %s nicht' % (', '.join(fremd), geraet.treiber), mel
    if ausk:
        mel.append('Stellweg-Zusatz nur Auskunft, nicht gestellt: %s' % ', '.join(ausk))
    gesamt = dict((k, v) for k, v in szus.items() if k in zus)
    gesamt.update(soll['zusatz'])
    return geraet.pruefe(soll['wort'], gesamt), mel


def schutz_anwenden(sw, soll, schutz_impl, lage):
    """Schutzregeln duerfen nur zum Normalzustand hin abweichen; sie bekommen eine Kopie. -> (soll, meldungen)"""
    mel = []
    for s in sw.get('schutz') or []:
        impl = (schutz_impl or {}).get(s['name'])
        if impl is None:
            greift, text = True, 'Schutzregel %s ist diesem Treiber unbekannt -- Normalzustand' % s['name']
        else:
            try:
                greift, text = impl(copy.deepcopy(soll), copy.deepcopy(lage))
            except Exception as e:
                greift, text = True, 'Schutzregel %s gescheitert (%s) -- Normalzustand' % (s['name'], fehler_text(e, 80))
        if greift and soll.get('quelle') != 'Normalzustand':
            soll = normal_soll(sw, 'Schutz %s: %s' % (s['name'], text))
            soll['quelle'] = 'Normalzustand (Schutz %s)' % s['name']
            mel.append('Schutz %s greift: %s' % (s['name'], text))
        elif greift:
            mel.append('Schutz %s greift (schon Normalzustand): %s' % (s['name'], text))
    return soll, mel


# ---------------- Sperre je Geraet ----------------
class Sperre(object):
    def __init__(self, pfad, warte_s=None):
        self.pfad, self.warte_s, self.fd = pfad, SPERRE_WARTE_S if warte_s is None else warte_s, None
        self.grund = ''

    def nehmen(self):
        os.makedirs(os.path.dirname(self.pfad), exist_ok=True)
        self.fd = os.open(self.pfad, os.O_RDWR | os.O_CREAT, 0o600)
        ende = time.monotonic() + self.warte_s
        while True:
            try:
                fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return True
            except OSError as e:
                belegt = e.errno in (errno.EAGAIN, errno.EACCES)
                if not belegt or time.monotonic() >= ende:
                    self.grund = 'belegt' if belegt else 'flock-Fehler %s' % errno.errorcode.get(e.errno, e.errno)
                    os.close(self.fd)
                    self.fd = None
                    return False
                time.sleep(0.2)

    def lassen(self):
        if self.fd is not None:
            try:
                fcntl.flock(self.fd, fcntl.LOCK_UN)
            finally:
                os.close(self.fd)
                self.fd = None


# ---------------- Lauf ----------------
UNLESBAR = 'FEHLER: Geraet nicht lesbar'


def _unlesbar_merken(d, erg):
    """UNLESBAR_SEIT_V1: seit wann antwortet das Geraet ohne Unterbrechung nicht, und was tat es davor? Nach einem Neustart von Home Assistant fehlen seine Werte ein paar Minuten; die
    Anzeige braucht beides, um das von einem Ausfall zu unterscheiden. Lief dazwischen WEG_AB_MIN lang keiner, zaehlt es neu. Wirft nie."""
    if not str(erg.get('status')).startswith(UNLESBAR):
        return
    seit, vor = erg.get('stand'), None
    try:
        k, _g = json_lesen(os.path.join(d, 'kanal.json'))
        if (parse_iso(erg['stand']) - parse_iso(k['stand'])).total_seconds() < WEG_AB_MIN * 60:
            vor = k.get('vorher') if 'unlesbar_seit' in k else {x: k.get(x) for x in ('wort', 'stufe', 'grund')} if not str(k.get('status')).startswith('FEHLER') else None
            if parse_iso(k['unlesbar_seit']) <= parse_iso(erg['stand']):
                seit = k['unlesbar_seit']
    except Exception:   # noqa: BLE001 -- vorher lesbar, kein Kanal oder von einer aelteren Fassung: es beginnt jetzt
        pass
    erg.update(unlesbar_seit=seit, vorher=vor)


def _kanal(d, erg):
    """Fehlerkanal: unabhaengig vom Betriebsmodus, echter Zeitstempel, Feld sensor fuer einen spaeteren Sensor. Veraltet nie still:
    scheitert das Schreiben, wird ein Minimal-Kanal nachgeschoben."""
    _unlesbar_merken(d, erg)
    erg['sensor'] = {'state': str(erg.get('status'))[:250],
                     'attributes': {'stellweg': erg.get('stellweg'), 'treiber': erg.get('treiber'), 'betrieb': erg.get('betrieb'),
                                    'stand': erg.get('stand'), 'soll': (erg.get('soll') or {}).get('wort'),
                                    'ist': (erg.get('ist') or {}).get('wort'), 'geschrieben': erg.get('geschrieben'),
                                    'wuerde_schreiben': erg.get('wuerde_schreiben'), 'meldungen': erg.get('meldungen')[:10],
                                    'fassung': FASSUNG}}
    try:
        atomar(os.path.join(d, 'kanal.json'), erg)
    except Exception as e:
        erg['kanal_fehler'] = fehler_text(e)
        try:
            atomar(os.path.join(d, 'kanal.json'), {'fassung': FASSUNG, 'stellweg': str(erg.get('stellweg')), 'stand': str(erg.get('stand')),
                                                   'status': 'FEHLER: Kanal nur Minimalform (%s); Lauf: %s' % (erg['kanal_fehler'][:80], str(erg.get('status'))[:160]),
                                                   'sensor': {'state': 'FEHLER: Kanal nur Minimalform', 'attributes': {'stand': str(erg.get('stand'))}}})
        except Exception as e2:
            erg['kanal_fehler'] += ' / Minimal: ' + fehler_text(e2, 60)


def _sauber_name(s):
    return ''.join(c if c.isalnum() or c in '-_' else '_' for c in str(s))[:60] or 'geraet'


def lauf(name, geraet, scharf=False, gereicht=None, schutz_impl=None, ordner=None, absicht_pfad=None, t=None, lage=None, anlage_mod=None):
    """Ein Lauf fuer einen Stellweg. -> Ergebnis (wie im Fehlerkanal). Wirft nie."""
    ordner = ordner or ordner_std()
    t = t or jetzt()
    d = os.path.join(ordner, _sauber_name(name))
    erg = {'fassung': FASSUNG, 'stellweg': name, 'treiber': getattr(geraet, 'treiber', '?'), 'stand': iso(t), 'betrieb': 'schatten',
           'status': None, 'meldungen': [], 'soll': None, 'ist': None, 'geschrieben': False, 'wuerde_schreiben': False}
    try:
        _lauf(name, geraet, scharf, gereicht, schutz_impl, ordner, d, absicht_pfad or absicht_std(), t, lage, anlage_mod, erg)
    except Exception as e:
        erg['status'] = 'FEHLER: Rahmen: %s' % fehler_text(e)
    _kanal(d, erg)
    return erg


def _lauf(name, geraet, scharf, gereicht, schutz_impl, ordner, d, absicht_pfad, t, lage, anlage_mod, erg):
    os.makedirs(d, exist_ok=True)
    sw, g = stellweg_holen(name, gereicht, anlage_mod)
    if sw is None:
        erg['status'] = 'FEHLER: %s -- stellt nichts' % g
        return
    erg['steller'] = sw['steller']
    marker = os.path.exists(os.path.join(d, MARKER))
    steller_ok = sw['steller'] == geraet.treiber
    ns = nicht_scharf_holen(name, gereicht, anlage_mod)   # NICHT_SCHARF_V1
    darf = bool(scharf) and marker and steller_ok and ns is None      # Dreifach-Sperre + NICHT_SCHARF_V1
    erg['sperre'] = {'scharf_aufruf': bool(scharf), 'marker': marker, 'steller_passt': steller_ok}
    if ns is not None:   # NICHT_SCHARF_V1: nur dann ein Feld mehr (ohne Eintrag ist die Form wie vorher)
        erg['sperre']['nicht_scharf'] = ns
    erg['betrieb'] = 'scharf' if darf else 'schatten'
    sp = Sperre(os.path.join(ordner, 'sperre_%s.lock' % _sauber_name(geraet.sperre_name)))
    if not sp.nehmen():
        erg['status'] = 'FEHLER: Geraete-Sperre %s (%s) -- dieser Lauf stellt nichts' % (sp.grund, geraet.sperre_name)
        return
    try:
        if hasattr(geraet, 'zeitgrenze'):
            geraet.zeitgrenze(LAUF_MAX_S)
        _kette(name, geraet, sw, darf, schutz_impl, d, absicht_pfad, t, lage, erg)
    finally:
        if hasattr(geraet, 'zeitgrenze'):
            geraet.zeitgrenze(None)
        sp.lassen()


def journal_zeilen(j, sw, test=None):
    """STELLJOURNAL_V1: -> f(Liste geraet.gestellt, nachgelesen True|False|None = nicht versucht) schreibt je Feld einen Eintrag. Nur Geraete mit gestellt (evcc); was ueber das
    Schreibtor geht, schreibt das Tor. Wirft nie."""
    def f(L, gelesen):
        try:
            for x in L or []:
                fe = x.get('fehler') or ('evcc zeigt den neuen Wert nicht' if gelesen is False and not x.get('frei') else None)
                i = j.eintrag(sw, 'evcc', x['ziel'], x['feld'], x['vorher'], x['gesetzt'], ok=fe is None, fehler=fe, name=x.get('name'), test=test)
                if gelesen and fe is None:
                    j.gelesen(i, x['gesetzt'])
        except Exception:   # noqa: BLE001 -- nie ein Grund, dass ein Lauf scheitert
            pass
    return f


def _journal(name, geraet, d, absicht_pfad, zurueck=None):
    try:
        L = getattr(geraet, 'gestellt', None)
        if L:
            from basis import stelljournal as sj
            journal_zeilen(sj.Journal(d, absicht=absicht_pfad), name)(L, None if zurueck is None else bool(zurueck.get('ok')))
            geraet.gestellt = []
    except Exception:   # noqa: BLE001
        pass


def _marker_noch(d):
    return os.path.exists(os.path.join(d, MARKER))


def _kette(name, geraet, sw, darf, schutz_impl, d, absicht_pfad, t, lage, erg):
    zpfad = os.path.join(d, 'zustand.json')
    zustand, _g = json_lesen(zpfad)
    if not isinstance(zustand, dict):
        zustand = {}
    try:
        geraet.speichern = lambda: atomar(zpfad, zustand)
    except Exception:
        pass
    try:
        _glieder(name, geraet, sw, darf, schutz_impl, d, absicht_pfad, t, lage, erg, zustand)
    finally:
        atomar(zpfad, zustand)


def _weg_min(d, t):
    """RUECKKEHR_V1 (P5-C1): wie viele Minuten lief vor diesem Lauf keiner? Unter WEG_AB_MIN: None. War die App weg, stellt der Schutz in Home Assistant das Geraet zurueck --
    das ist keine Hand, und der Text darf es nicht so nennen. Das Warten bleibt gleich. Wirft nie."""
    try:
        k, _g = json_lesen(os.path.join(d, 'kanal.json'))
        m = (t - parse_iso(k['stand'])).total_seconds() / 60.0
        return int(m) if m >= WEG_AB_MIN else None
    except Exception:   # noqa: BLE001 -- unbekannt: wie bisher
        return None


def _glieder(name, geraet, sw, darf, schutz_impl, d, absicht_pfad, t, lage, erg, zustand):
    mel = erg['meldungen']
    vor = zustand.pop('g_ansage', None) if hasattr(geraet, 'ansagen') else None   # GERAET_ANGESAGT_V1: gilt nur, wenn schon der Lauf davor angesagt hat -- sonst stand es zuletzt nicht im Bericht
    if isinstance(vor, dict):   # fiel ein Lauf aus (Geraet nicht lesbar, der Plan wollte kurz nicht): neu ansagen, aber die Hoechstdauer laeuft weiter
        zustand['g_ansage'] = dict((e_, dict(a_, seit=None)) for e_, a_ in vor.items() if isinstance(a_, dict))
    # 1. Geraet lesen
    try:
        ist = geraet.lesen(zustand)
    except Exception as e:
        ist = {'ok': False, 'fehler': fehler_text(e)}
    erg['ist'] = ist
    if not ist.get('ok'):
        erg['status'] = 'FEHLER: Geraet nicht lesbar: %s -- nichts geschrieben' % ist.get('fehler')
        if ist.get('faehigkeiten'):   # EVCC_NETZLADEN_V1: ein Aussetzer nimmt dem Plan nicht, was das Geraet eben noch konnte
            erg['faehigkeiten'] = ist['faehigkeiten']
        return
    mel.extend(ist.get('hinweise') or [])
    erg['faehigkeiten'] = ist.get('faehigkeiten') or geraet.faehigkeiten()
    fp_ = getattr(geraet, 'fremd_pause_s', None) or hand_pause_s(sw)
    if getattr(geraet, 'fremd_im_rahmen', False):   # FREMD_GERAET_V1: Hausakku, Waermepumpe und Thermostat ueber ihre Entities -- sie melden die Hand nur hierher
        ab_ = zustand.get('g_wort_ab') if zustand.get('zuletzt') and not zustand.get('hand_seit') else None
        ab_ = t.timestamp() - ab_ if isinstance(ab_, (int, float)) else None
        if ist.get('hand'):   # nach einer Laufluecke (WEG_AB_MIN) ist ab_ laengst zu gross
            fremd_merken(zustand, t.timestamp(), ab_, False, fp_)
        elif not ist.get('hand') and (zustand.get('zuletzt') or {}).get('wort') != sw['normal']['wort']:
            fremd_steht(zustand, t.timestamp(), ab_, fp_)
    fr_ = fremd_lage(zustand, t.timestamp(), fp_)
    if fr_:
        erg['fremd'] = fr_
    # 2. Soll (auch fuer Empfehlung und Meldung)
    a, ga = absicht_lesen(absicht_pfad, t)
    if hasattr(geraet, 'vorrang'):   # WP_STEHT_V1: die angehaltene Waermepumpe geht dem Plan vor
        a, ga = geraet.vorrang(a, ga, t)
    erg['absicht'] = ga
    soll, fehlt = None, False
    if a is not None:
        soll, gs, fehlt = soll_aus_absicht(a, name, t)
        if soll is None:
            mel.append(gs)
            ga = gs
            if getattr(geraet, 'fehlt_normal', False):   # STROMHEIZUNG_V1: eine Heizung regelt weiter, auch wenn der Plan sie nicht nennt -- sonst bliebe sie stehen, wie sie ist
                fehlt = False
    if soll is None and not fehlt:
        soll = normal_soll(sw, ga)
    erg['soll'] = soll
    if sw['steller'] == 'niemand':
        erg['status'] = 'EMPFEHLUNG: Steller niemand -- %s (wird nie geschrieben)' % (soll['wort'] if soll else 'nichts')
        return
    if sw['steller'] != geraet.treiber:
        erg['status'] = 'FREMD: Steller ist %s, nicht %s -- nichts geschrieben' % (sw['steller'], geraet.treiber)
        return
    # 3. eigener Modus ohne Frist (Totmann des Geraets wirkt nicht): FEHLER, Heilung nur scharf; nie OK
    if ist.get('frist_tot'):
        if darf and _marker_noch(d) and hasattr(geraet, 'heilen'):
            try:
                h = geraet.heilen(zustand)
            except Exception as e:
                h = {'ok': False, 'fehler': fehler_text(e)}
            erg['heilen'] = h
            _journal(name, geraet, d, None)   # STELLJOURNAL_V1
            erg['geschrieben'] = bool(h.get('gesendet'))
            erg['status'] = 'FEHLER: %s -- Heilung %s' % (ist['frist_tot'], 'gelungen: ' + str(h.get('text')) if h.get('ok') else 'gescheitert: %s' % h.get('fehler'))
        else:
            erg['status'] = 'FEHLER: %s -- nicht geheilt (Schatten)' % ist['frist_tot']
        return
    # 4. zweiter Schreiber / nicht stellbar
    if ist.get('zweiter'):
        erg['status'] = 'STOPP: zweiter Schreiber: %s -- stellt nicht mehr' % ist['zweiter']
        _loslassen(name, geraet, zustand, erg, darf, d)
        return
    if ist.get('stellbar') is False:
        erg['status'] = 'STOPP: %s -- stellt nicht' % (ist.get('grund') or 'Geraet nicht stellbar')
        _loslassen(name, geraet, zustand, erg, darf, d)
        return
    # 5. Handvorrang: Pause fuer hand_pause_s, gilt weiter, auch wenn das Geraet inzwischen zurueckfaellt
    zl = zustand.get('zuletzt')
    ist_wort = ist.get('wort')
    neu_hand = ist.get('hand') or (zl and ist_wort is not None and ist_wort != zl.get('wort')
                                   and 'Geraet steht auf %s, zuletzt geschrieben %s' % (ist_wort, zl.get('wort')))
    if neu_hand and not zustand.get('hand_seit'):
        zustand['hand_seit'] = iso(t)
        zustand['hand_grund'] = str(neu_hand)[:160]
        zustand['hand_weg_min'] = _weg_min(d, t)   # RUECKKEHR_V1
    if zustand.get('hand_seit'):
        dauer, pause = (t - parse_iso(zustand['hand_seit'])).total_seconds(), hand_gilt_s(geraet, zustand, sw)
        if dauer < pause:
            erg['hand_bis'] = iso(parse_iso(zustand['hand_seit']) + _dt.timedelta(seconds=pause))   # HAND_BIS_V1
            weg = zustand.get('hand_weg_min')
            if weg:
                erg['weg_min'] = weg   # RUECKKEHR_V1: fuer den Grund auf der Seite (wp_ha.py)
            wer = 'Handvorrang' if not weg else 'die Steuerung war %d min aus, in der Zeit wurde das Geraet umgestellt; sie wartet noch' % weg
            erg['status'] = 'PAUSE: %s -- %s (seit %.0f s, Pause %.0f s) -- nichts geschrieben' % (
                wer, re.sub('^Hand: ', '', str(zustand.get('hand_grund'))) if weg else zustand.get('hand_grund'), dauer, pause)
            _loslassen(name, geraet, zustand, erg, darf, d, True)
            return
        mel.append('Handpause vorbei (%.0f s): %s -- Ist uebernommen' % (dauer, zustand.get('hand_grund')))
        zustand['zuletzt'] = None
        zustand.pop('hand_seit', None)
        zustand.pop('hand_grund', None)
        zustand.pop('hand_weg_min', None)
    # 6. Stellweg fehlt in der guten Absicht: gar nicht stellen
    if fehlt:
        erg['status'] = 'NICHT GESTELLT: %s' % ga
        _loslassen(name, geraet, zustand, erg, darf, d)
        return
    # 7. Faehigkeit (nie ein stiller Ersatz)
    nein, fm = pruefe_faehig(geraet, soll)
    mel.extend(fm)
    if nein:
        erg['status'] = 'ABGELEHNT: %s (%s) -- nichts geschrieben' % (nein, soll['quelle'])
        _loslassen(name, geraet, zustand, erg, darf, d)
        return
    # 8. Schutzregeln (nur zum Normalzustand hin)
    soll, sm = schutz_anwenden(sw, soll, schutz_impl, lage)
    mel.extend(sm)
    erg['soll'] = soll
    if sm:
        nein, _fm = pruefe_faehig(geraet, soll)
        if nein:
            erg['status'] = 'FEHLER: Normalzustand nicht stellbar: %s -- nichts geschrieben' % nein
            return
    if hasattr(geraet, 'soll_anpassen'):   # EVCC_NETZLADEN_V1: Ladeziel erreicht -> halten bis zum Ende der Zeile
        soll, am = geraet.soll_anpassen(soll, ist, zustand)
        if am:
            mel.append(am)
            erg['soll'] = soll
    # 9. nur bei Abweichung schreiben
    abw = geraet.abweichung(soll, ist, zustand)
    if not abw:
        erg['status'] = 'OK: steht auf %s (%s)' % (soll['wort'], soll['quelle'])
        return
    if not darf or not _marker_noch(d):
        erg['wuerde_schreiben'] = True
        erg['status'] = 'SCHATTEN: wuerde %s schreiben (%s; Sperre: Aufruf %s, Marker %s, Steller %s%s)' % (
            soll['wort'], soll['quelle'], 'scharf' if erg['sperre']['scharf_aufruf'] else 'ohne --scharf',
            'da' if _marker_noch(d) else 'fehlt', 'passt' if erg['sperre']['steller_passt'] else 'fremd',
            ', nicht scharf: %s' % erg['sperre']['nicht_scharf'] if 'nicht_scharf' in erg['sperre'] else '')   # NICHT_SCHARF_V1
        erg['betrieb'] = 'schatten'
        return
    warte = None
    if hasattr(geraet, 'ansagen'):   # GERAET_ANGESAGT_V1: was neu eingeschaltet wird, erfaehrt der Schutz in Home Assistant vorher; zurueck geht sofort
        try:
            warte, rest = geraet.ansagen(zustand, vor)
        except Exception as e:   # noqa: BLE001 -- im Zweifel stellen wie ohne Ansage
            warte, rest = None, True
            mel.append('Ansage: %s' % fehler_text(e, 100))
        if warte and not rest:
            erg['status'] = 'OK: %s' % warte
            return
    try:
        w = geraet.schreiben(soll, ist, zustand)
    except Exception as e:
        w = {'ok': False, 'fehler': fehler_text(e)}
    erg['schreiben'] = w
    erg['geschrieben'] = bool(w.get('gesendet'))
    if not w.get('ok'):
        erg['status'] = 'FEHLER: Schreiben: %s' % w.get('fehler')
        _journal(name, geraet, d, absicht_pfad)   # STELLJOURNAL_V1
        return
    if not warte:   # GERAET_ANGESAGT_V1: ging nur ein Teil hinaus, steht das neue Wort noch nicht
        if getattr(geraet, 'fremd_im_rahmen', False) and (zustand.get('zuletzt') or {}).get('wort') != soll['wort']:   # FREMD_GERAET_V1: seit wann die App dieses Wort stellt, auch wenn sie die Zahl dazu jede Minute nachfuehrt
            zustand['g_wort_ab'] = t.timestamp()
        zustand['zuletzt'] = {'wort': soll['wort'], 'zusatz': soll['zusatz'], 'zeit': iso(t)}
    # 10. zuruecklesen
    try:
        r = geraet.zuruecklesen(soll, zustand)
    except Exception as e:
        r = {'ok': False, 'fehler': fehler_text(e)}
    erg['zurueck'] = r
    _journal(name, geraet, d, absicht_pfad, r)   # STELLJOURNAL_V1
    mel.extend(r.get('hinweise') or [])
    if not r.get('ok'):
        erg['status'] = 'FEHLER: Zuruecklesen: %s' % r.get('fehler')
        return
    erg['status'] = 'OK: zurueckgestellt; %s' % warte if warte else 'OK: %s geschrieben (%s)' % (soll['wort'], soll['quelle'])


def beenden(name, geraet, scharf=False, gereicht=None, ordner=None, t=None, anlage_mod=None):
    """Geordnetes Beenden: nur hinter der Dreifach-Sperre ruft es geraet.beenden (z. B. evcc: DELETE). Wirft nie."""
    ordner = ordner or ordner_std()
    t = t or jetzt()
    d = os.path.join(ordner, _sauber_name(name))
    erg = {'fassung': FASSUNG, 'stellweg': name, 'treiber': getattr(geraet, 'treiber', '?'), 'stand': iso(t), 'betrieb': 'schatten',
           'status': None, 'meldungen': [], 'soll': None, 'ist': None, 'geschrieben': False, 'wuerde_schreiben': False}
    try:
        os.makedirs(d, exist_ok=True)
        sw, g = stellweg_holen(name, gereicht, anlage_mod)
        marker_da = os.path.exists(os.path.join(d, MARKER))
        steller_passt = sw is not None and sw['steller'] == geraet.treiber
        ns = nicht_scharf_holen(name, gereicht, anlage_mod)   # NICHT_SCHARF_V1
        darf = bool(scharf) and marker_da and steller_passt and ns is None   # NICHT_SCHARF_V1
        erg['betrieb'] = 'scharf' if darf else 'schatten'
        zpfad = os.path.join(d, 'zustand.json')
        zustand, _g = json_lesen(zpfad)
        if not isinstance(zustand, dict):
            zustand = {}
        if not darf:
            erg['status'] = 'BEENDET: Schatten -- nichts zurueckgenommen' + (' (nicht scharf: %s)' % ns if ns is not None else '')   # NICHT_SCHARF_V1
        else:
            sp = Sperre(os.path.join(ordner, 'sperre_%s.lock' % _sauber_name(geraet.sperre_name)))
            if not sp.nehmen():
                erg['status'] = 'FEHLER: Beenden: Geraete-Sperre %s' % sp.grund
            else:
                try:
                    if hasattr(geraet, 'zeitgrenze'):
                        geraet.zeitgrenze(LAUF_MAX_S)
                    r = geraet.beenden(zustand)
                    erg['beenden'] = r
                    _journal(name, geraet, d, None)   # STELLJOURNAL_V1: ohne Grund aus dem Plan -- der Rueckzug beim Beenden ist keiner
                    zustand['zuletzt'] = None
                    atomar(zpfad, zustand)
                    erg['geschrieben'] = bool(r.get('gesendet'))
                    erg['status'] = 'BEENDET: %s' % ('zurueckgenommen' if r.get('ok') else 'FEHLER: %s' % r.get('fehler'))
                finally:
                    if hasattr(geraet, 'zeitgrenze'):
                        geraet.zeitgrenze(None)
                    sp.lassen()
    except Exception as e:
        erg['status'] = 'FEHLER: Beenden: %s' % fehler_text(e)
    kann = _kann_zuletzt(d, erg['treiber'], t)
    if kann:
        erg['faehigkeiten'] = kann
    _kanal(d, erg)
    return erg


def _kann_zuletzt(d, treiber, t):
    """ENDE_KANN_V1: was das Geraet laut dem Bericht davor kann (hoechstens KANN_FRISCH_S alt, derselbe Treiber), sonst None. Ohne das nennt der letzte Bericht vor
    einem Neustart nichts, und der erste Plan danach haelt einen Akku fuer nicht ladbar, den er eben noch geladen hat. Wirft nie."""
    try:
        k, _g = json_lesen(os.path.join(d, 'kanal.json'))
        if k['treiber'] == treiber and isinstance(k['faehigkeiten'], dict) and 0 <= (t - parse_iso(k['stand'])).total_seconds() <= KANN_FRISCH_S:
            return k['faehigkeiten']
    except Exception:   # noqa: BLE001 -- unbekannt: wie bisher, der Plan nimmt weniger an
        pass
    return None


def _absicht(pfad, t, zeilen, status='OK', fassung=ABSICHT_FASSUNG, name='hausakku', sw_status='OK', plan_status='OK', sw_zusatz=None, ohne=False):
    sws = {} if ohne else {name: {'platz': 'hausakku', 'status': sw_status, 'zeilen': zeilen}}
    if sw_zusatz is not None and not ohne:
        sws[name]['zusatz'] = sw_zusatz
    atomar(pfad, {'fassung': fassung, 'verteiler': 'VERTEILER_V124', 'stand': iso(t), 'status': status, 'plan_status': plan_status,
                  'stellwege': sws})


def _zeile(t, minuten, wort, zusatz=None):
    return {'ab': iso(t - _dt.timedelta(minutes=1)), 'bis': iso(t + _dt.timedelta(minutes=minuten)), 'wort': wort, 'zusatz': zusatz or {}}


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/treiber_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest', '_Attrappe', '_selbsttest_sperre', '_selbsttest_wp'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'treiber', name)


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(__getattr__('selbsttest')())
    print(__doc__)
    sys.exit(2)
