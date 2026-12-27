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


def hand_pause_s(sw):
    return float(sw.get('hand_pause_s', HAND_PAUSE_S))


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
    pause = hand_pause_s(sw)
    zl = zustand.get('zuletzt')
    ist_wort = ist.get('wort')
    neu_hand = ist.get('hand') or (zl and ist_wort is not None and ist_wort != zl.get('wort')
                                   and 'Geraet steht auf %s, zuletzt geschrieben %s' % (ist_wort, zl.get('wort')))
    if neu_hand and not zustand.get('hand_seit'):
        zustand['hand_seit'] = iso(t)
        zustand['hand_grund'] = str(neu_hand)[:160]
        zustand['hand_weg_min'] = _weg_min(d, t)   # RUECKKEHR_V1
    if zustand.get('hand_seit'):
        dauer = (t - parse_iso(zustand['hand_seit'])).total_seconds()
        if dauer < pause:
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


# ---------------- Selbsttest ----------------
class _Attrappe(object):
    """ein Geraet ohne Ablauf: ein Wert, den der Rahmen stellt; zaehlt Schreibvorgaenge"""
    treiber = 'eigen'
    sperre_name = 'attrappe'

    def __init__(self, woerter=('frei', 'halten'), zusaetze=('entladen_max_w',)):
        self.wert, self.schreib, self.woerter, self.zusaetze = None, 0, list(woerter), list(zusaetze)
        self.lesefehler, self.schreibfehler, self.zweiter, self.zurueck_ok = False, False, None, True
        self.auskunft, self.frist_tot, self.hand, self.geheilt, self.unspeicherbar = [], None, None, 0, False

    def faehigkeiten(self):
        return {'woerter': self.woerter, 'zusaetze': self.zusaetze, 'auskunft': self.auskunft, 'nicht_verfuegbar': []}

    def pruefe(self, wort, zusatz):
        return None

    def lesen(self, zustand):
        if self.lesefehler:
            raise IOError('weg')
        return {'ok': True, 'wort': self.wert, 'zweiter': self.zweiter, 'stellbar': True, 'hand': self.hand, 'frist_tot': self.frist_tot,
                'roh': object() if self.unspeicherbar else None}

    def heilen(self, zustand):
        self.geheilt += 1
        self.frist_tot = None
        return {'ok': True, 'gesendet': ['heilen'], 'text': 'geloescht'}

    def abweichung(self, soll, ist, zustand):
        return ist.get('wort') != soll['wort']

    def schreiben(self, soll, ist, zustand):
        if self.schreibfehler:
            raise IOError('kaputt')
        self.schreib += 1
        self.wert = soll['wort']
        return {'ok': True, 'gesendet': [soll['wort']]}

    def zuruecklesen(self, soll, zustand):
        return {'ok': self.zurueck_ok and self.wert == soll['wort'], 'fehler': 'weicht ab'}

    def beenden(self, zustand):
        self.wert = None
        return {'ok': True, 'gesendet': ['beenden']}


def _absicht(pfad, t, zeilen, status='OK', fassung=ABSICHT_FASSUNG, name='hausakku', sw_status='OK', plan_status='OK', sw_zusatz=None, ohne=False):
    sws = {} if ohne else {name: {'platz': 'hausakku', 'status': sw_status, 'zeilen': zeilen}}
    if sw_zusatz is not None and not ohne:
        sws[name]['zusatz'] = sw_zusatz
    atomar(pfad, {'fassung': fassung, 'verteiler': 'VERTEILER_V124', 'stand': iso(t), 'status': status, 'plan_status': plan_status,
                  'stellwege': sws})


def _zeile(t, minuten, wort, zusatz=None):
    return {'ab': iso(t - _dt.timedelta(minutes=1)), 'bis': iso(t + _dt.timedelta(minutes=minuten)), 'wort': wort, 'zusatz': zusatz or {}}


def selbsttest():
    ok, fehl = [0], []

    def chk(text, bed):
        if bed:
            ok[0] += 1
        else:
            fehl.append(text)
            print('FEHL ' + text)

    tmp = tempfile.mkdtemp(prefix='treiber_st_')
    env_alt = os.environ.get(MOTOR_ORDNER_ENV)   # SPERRE_V1: der Selbsttest sieht nie die echten Dateien des Motors
    os.environ[MOTOR_ORDNER_ENV] = os.path.join(tmp, 'motor_leer')
    try:
        t0 = _dt.datetime(2026, 11, 22, 10, 0, tzinfo=_dt.timezone(_dt.timedelta(hours=1)))
        ap = os.path.join(tmp, 'absicht.json')
        sw = {'name': 'hausakku', 'platz': 'hausakku', 'steller': 'eigen', 'normal': {'wort': 'frei', 'zusatz': {}, 'text': 'Normal'},
              'schutz': []}

        def neu(steller='eigen', marker=True, schutz=None):
            o = tempfile.mkdtemp(dir=tmp)
            if marker:
                os.makedirs(os.path.join(o, 'hausakku'))
                open(os.path.join(o, 'hausakku', MARKER), 'w').close()
            s = dict(sw, steller=steller, schutz=schutz or [])
            return o, s

        # 1 frische Absicht -> halten geschrieben, zurueckgelesen, Kanal
        _absicht(ap, t0, [_zeile(t0, 14, 'halten', {'entladen_max_w': 0})])
        g = _Attrappe(); o, s = neu()
        e = lauf('hausakku', g, True, s, None, o, ap, t0)
        chk('frische Absicht: halten geschrieben (%s)' % e['status'], e['status'].startswith('OK: halten geschrieben') and g.schreib == 1)
        k, _ = json_lesen(os.path.join(o, 'hausakku', 'kanal.json'))
        chk('Kanal mit echtem Zeitstempel und Sensorfeld', k and parse_iso(k['stand']) == t0 and k['sensor']['state'].startswith('OK'))
        # STELLJOURNAL_V1: ein Geraet mit gestellt schreibt mit, je Lauf hoechstens einmal; ohne gestellt nichts
        from basis import stelljournal as sj_
        chk('STELLJOURNAL_V1 ohne gestellt: kein Journal', not os.path.exists(os.path.join(o, 'hausakku', sj_.DATEI)))
        for ok_ in (True, False):
            gj = _Attrappe(); oj, sj2 = neu()
            gj.zurueck_ok = ok_
            gj.gestellt = [{'ziel': 'batteryMode', 'feld': 'batteriemodus', 'vorher': 'normal', 'gesetzt': 'hold', 'fehler': None}, {'ziel': 'x', 'feld': 'prio', 'vorher': 1, 'gesetzt': 1, 'fehler': None}]
            lauf('hausakku', gj, True, sj2, None, oj, ap, t0)
            lauf('hausakku', gj, True, sj2, None, oj, ap, t0)
            zj = sj_.lesen([os.path.join(oj, 'hausakku', sj_.DATEI)])
            chk('STELLJOURNAL_V1 gestellt -> ein Eintrag, nachgelesen nur nach gutem Zuruecklesen (%s)' % zj, [(x_['ziel'], x_['weg'], x_['ok'], x_.get('gelesen')) for x_ in zj] == [
                ('batteryMode', 'evcc', ok_, 'hold' if ok_ else None)])
        # 2 keine Abweichung -> kein Schreiben
        e = lauf('hausakku', g, True, s, None, o, ap, t0 + _dt.timedelta(minutes=1))
        chk('ohne Abweichung kein Schreiben (%s)' % e['status'], g.schreib == 1 and e['status'].startswith('OK: steht'))
        # 3 alte Absicht -> Normalzustand
        _absicht(ap, t0 - _dt.timedelta(minutes=31), [_zeile(t0, 14, 'halten', {'entladen_max_w': 0})])
        e = lauf('hausakku', g, True, s, None, o, ap, t0 + _dt.timedelta(minutes=2))
        chk('alte Absicht (31 min) -> Normalzustand frei (%s)' % e['status'], g.wert == 'frei' and e['soll']['quelle'] == 'Normalzustand'
            and 'alt' in e['absicht'])
        _absicht(ap, t0 - _dt.timedelta(minutes=29), [_zeile(t0, 14, 'halten', {'entladen_max_w': 0})])
        e = lauf('hausakku', g, True, s, None, o, ap, t0)
        chk('29 min alte Absicht gilt noch', g.wert == 'halten')
        # 4 Zukunft, Fassung, Status FEHLER, Stellweg-Status -> Normalzustand
        for text, kw in (('Zukunft', {'tt': t0 + _dt.timedelta(minutes=6)}), ('Fassung', {'fassung': 'ABSICHT_V0'}),
                         ('Status FEHLER', {'status': 'FEHLER: x'}), ('Stellweg-Status', {'sw_status': 'FEHLER: y'}),
                         ('plan_status FEHLER', {'plan_status': 'FEHLER: Plan alt'}), ('Status OKAY (kein OK)', {'status': 'OKAY kaputt'})):
            g2 = _Attrappe(); o2, s2 = neu()
            tt = kw.pop('tt', t0)
            _absicht(ap, tt, [_zeile(t0, 14, 'halten', {'entladen_max_w': 0})], **kw)
            e = lauf('hausakku', g2, True, s2, None, o2, ap, t0)
            chk('%s -> Normalzustand (%s)' % (text, e['soll'] and e['soll']['quelle']), g2.wert == 'frei' and e['soll']['quelle'] == 'Normalzustand')
        # 5 Zeilenwahl nach Zeit
        g3 = _Attrappe(); o3, s3 = neu()
        _absicht(ap, t0, [{'ab': iso(t0 - _dt.timedelta(minutes=15)), 'bis': iso(t0), 'wort': 'halten', 'zusatz': {'entladen_max_w': 0}},
                          {'ab': iso(t0), 'bis': iso(t0 + _dt.timedelta(minutes=15)), 'wort': 'frei', 'zusatz': {}}])
        e = lauf('hausakku', g3, True, s3, None, o3, ap, t0 + _dt.timedelta(minutes=1))
        chk('Zeile des laufenden Viertels gilt', g3.wert == 'frei' and e['soll']['quelle'] == 'Absicht')
        # 6 Wort-Regel hausakku verletzt -> Normalzustand mit Meldung
        g4 = _Attrappe(); o4, s4 = neu()
        _absicht(ap, t0, [_zeile(t0, 14, 'halten', {'entladen_max_w': 500})])
        e = lauf('hausakku', g4, True, s4, None, o4, ap, t0)
        chk('Wort-Regel verletzt -> Normalzustand, gemeldet', g4.wert == 'frei' and any('Wort-Regel' in m for m in e['meldungen']))
        # 7 Handvorrang
        _absicht(ap, t0, [_zeile(t0, 60, 'halten', {'entladen_max_w': 0})])
        g5 = _Attrappe(); o5, s5 = neu()
        lauf('hausakku', g5, True, s5, None, o5, ap, t0)
        g5.wert = 'frei'      # jemand stellt von Hand
        e = lauf('hausakku', g5, True, s5, None, o5, ap, t0 + _dt.timedelta(minutes=1))
        chk('Handvorrang -> Pause, nichts geschrieben (%s)' % e['status'], e['status'].startswith('PAUSE: Handvorrang') and g5.wert == 'frei' and g5.schreib == 1)
        for weg_, soll_ in ((9, 'PAUSE: Handvorrang'), (25, 'PAUSE: die Steuerung war 25 min aus')):   # RUECKKEHR_V1
            g7 = _Attrappe(); o7, s7 = neu()
            t7 = t0 + _dt.timedelta(minutes=weg_)
            lauf('hausakku', g7, True, s7, None, o7, ap, t0)
            g7.wert = 'frei'
            e1 = lauf('hausakku', g7, True, s7, None, o7, ap, t7)
            e2 = lauf('hausakku', g7, True, s7, None, o7, ap, t7 + _dt.timedelta(minutes=1))
            chk('RUECKKEHR_V1: %d min weg, dann anders vorgefunden (%s)' % (weg_, e2['status']), all(x_['status'].startswith(soll_) for x_ in (e1, e2)) and g7.schreib == 1 and e2.get('weg_min') == (25 if weg_ > 9 else None))
        g5.wert = 'halten'    # die Hand gibt das Geraet zurueck: Pause gilt trotzdem weiter
        e = lauf('hausakku', g5, True, s5, None, o5, ap, t0 + _dt.timedelta(minutes=14))
        chk('Handvorrang haelt nach 14 min (Vorgabe 900 s), auch wenn das Geraet zurueckfaellt', e['status'].startswith('PAUSE') and g5.schreib == 1)
        g5.wert = 'frei'
        _absicht(ap, t0 + _dt.timedelta(minutes=17), [_zeile(t0 + _dt.timedelta(minutes=17), 60, 'halten', {'entladen_max_w': 0})])
        e = lauf('hausakku', g5, True, s5, None, o5, ap, t0 + _dt.timedelta(minutes=17))
        chk('nach der Handpause wird wieder gestellt (%s)' % e['status'], g5.wert == 'halten' and g5.schreib == 2)
        _absicht(ap, t0, [_zeile(t0, 14, 'halten', {'entladen_max_w': 0})])
        # 8 Dreifach-Sperre
        for text, steller, marker, scharf in (('ohne Marker', 'eigen', False, True), ('ohne --scharf', 'eigen', True, False),
                                               ('Steller niemand', 'niemand', True, True), ('Steller fremd', 'ha_profil', True, True)):
            g6 = _Attrappe(); o6, s6 = neu(steller, marker)
            e = lauf('hausakku', g6, scharf, s6, None, o6, ap, t0)
            chk('%s -> nichts geschrieben (%s)' % (text, e['status']), g6.schreib == 0 and e['betrieb'] == 'schatten')
        g6 = _Attrappe(); o6, s6 = neu('eigen', False)
        e = lauf('hausakku', g6, True, s6, None, o6, ap, t0)
        chk('ohne Marker: meldet wuerde schreiben', e['wuerde_schreiben'] and e['status'].startswith('SCHATTEN: wuerde halten'))
        k, _ = json_lesen(os.path.join(o6, 'hausakku', 'kanal.json'))
        chk('Fehlerkanal auch im Schatten', k is not None and k['betrieb'] == 'schatten')
        g6 = _Attrappe(); o6, s6 = neu('niemand', True)
        e = lauf('hausakku', g6, True, s6, None, o6, ap, t0)
        chk('Steller niemand -> Empfehlung', e['status'].startswith('EMPFEHLUNG') and e['soll']['wort'] == 'halten')
        # 8b NICHT_SCHARF_V1: vierte Sperre -- nicht scharf schreibt nie, auch mit Aufruf, Marker und passendem Steller
        g6 = _Attrappe(); o6, s6 = neu('eigen', True)
        e = lauf('hausakku', g6, True, dict(s6, nicht_scharf='kein Stellweg-Test'), None, o6, ap, t0)
        chk('nicht scharf (gereicht) -> nichts geschrieben, Grund im Status (%s)' % e['status'], g6.schreib == 0 and e['betrieb'] == 'schatten'
            and e['wuerde_schreiben'] and 'nicht scharf: kein Stellweg-Test' in e['status'] and e['sperre'].get('nicht_scharf') == 'kein Stellweg-Test')
        g6 = _Attrappe(); o6, s6 = neu('eigen', True)
        e = lauf('hausakku', g6, True, dict(s6, nicht_scharf=False), None, o6, ap, t0)
        chk('nicht_scharf False -> schreibt wie vorher, Sperre ohne Feld', g6.schreib == 1 and 'nicht_scharf' not in e['sperre'])

        class _A19(object):
            def __init__(self, N=None, wirf=None):
                self.N, self.wirf = N, wirf

            def stellweg(self, n):
                return dict(sw, name=n)

            def nicht_scharf(self):
                if self.wirf:
                    raise ValueError(self.wirf)
                return dict(self.N or {})

        class _A18(object):
            def stellweg(self, n):
                return dict(sw, name=n)
        for text, mod, soll_schreib in (('Standort nennt hausakku', _A19({'hausakku': 'zweiter Schreiber'}), 0), ('Standort nennt einen anderen', _A19({'sg_ready': 'x'}), 1),
                                        ('Eintrag unlesbar -> nicht scharf', _A19(wirf='kaputt'), 0), ('Standort ohne nicht_scharf() (vor V19)', _A18(), 1)):
            g6 = _Attrappe(); o6, _s6 = neu('eigen', True)
            e = lauf('hausakku', g6, True, None, None, o6, ap, t0, anlage_mod=mod)
            chk('%s -> %d geschrieben (%s)' % (text, soll_schreib, e['status']), g6.schreib == soll_schreib)
        o6, _s6 = neu('eigen', True)
        b6 = beenden('hausakku', _Attrappe(), True, dict(sw, nicht_scharf='zweiter Schreiber'), o6, t0)
        chk('beenden: nicht scharf -> Schatten, nichts zurueckgenommen (%s)' % b6.get('status'), str(b6.get('status')).startswith('BEENDET: Schatten') and 'nicht scharf' in str(b6.get('status')))
        chk('nicht_scharf_holen ohne Eintrag (gereicht ohne Feld) -> None', nicht_scharf_holen('hausakku', dict(sw), anlage_mod=_A19()) is None)
        g6 = _Attrappe(); o6, s6 = neu('eigen', True)
        e = lauf('hausakku', g6, True, dict(s6), None, o6, ap, t0, anlage_mod=_A19({'hausakku': 'zweiter Schreiber'}))
        chk('gereicht ohne Feld, Standort nennt hausakku -> nichts geschrieben (das Strengere gilt)', g6.schreib == 0 and 'nicht scharf: zweiter Schreiber' in e['status'])
        g6 = _Attrappe(); o6, s6 = neu('eigen', True)
        e = lauf('hausakku', g6, True, dict(s6), None, o6, ap, t0, anlage_mod=_A19(wirf='kaputt'))
        chk('gereicht ohne Feld, Standort-Eintrag kaputt -> nichts geschrieben', g6.schreib == 0)
        chk('Standort-Eintrag ohne Grund (None) sperrt trotzdem', nicht_scharf_holen('hausakku', anlage_mod=_A19({'hausakku': None})) == 'nicht scharf')
        o6, _s6 = neu('eigen', True)
        b6 = beenden('hausakku', _Attrappe(), True, dict(sw), o6, t0, anlage_mod=_A19({'hausakku': 'x'}))
        chk('beenden gereicht, Standort nicht scharf -> nichts zurueckgenommen', str(b6.get('status')).startswith('BEENDET: Schatten'))
        # 9 Faehigkeit: Wort/Zusatz nicht koennen -> abgelehnt, kein Ersatz
        g7 = _Attrappe(woerter=('frei',)); o7, s7 = neu()
        e = lauf('hausakku', g7, True, s7, None, o7, ap, t0)
        chk('Wort nicht koennen -> ABGELEHNT, nichts geschrieben', e['status'].startswith('ABGELEHNT') and g7.schreib == 0)
        g7 = _Attrappe(zusaetze=()); o7, s7 = neu()
        e = lauf('hausakku', g7, True, s7, None, o7, ap, t0)
        chk('Zusatz nicht koennen -> ABGELEHNT', e['status'].startswith('ABGELEHNT') and g7.schreib == 0)
        # 10 Schutzregel -> Normalzustand, gemeldet; unbekannte Regel -> Normalzustand
        g8 = _Attrappe(); o8, s8 = neu(schutz=[{'name': 'netzladen_gesperrt_bei_auto', 'text': 't'}])
        e = lauf('hausakku', g8, True, s8, {'netzladen_gesperrt_bei_auto': lambda soll, lage: (True, 'Auto laedt')}, o8, ap, t0)
        chk('Schutz greift -> Normalzustand frei, gemeldet', g8.wert == 'frei' and any('Schutz' in m for m in e['meldungen']))
        g8 = _Attrappe(); o8, s8 = neu(schutz=[{'name': 'netzladen_gesperrt_bei_auto', 'text': 't'}])
        e = lauf('hausakku', g8, True, s8, {'netzladen_gesperrt_bei_auto': lambda soll, lage: (False, '')}, o8, ap, t0)
        chk('Schutz greift nicht -> Absicht', g8.wert == 'halten')
        g8 = _Attrappe(); o8, s8 = neu(schutz=[{'name': 'unbekannt_x', 'text': 't'}])
        e = lauf('hausakku', g8, True, s8, {}, o8, ap, t0)
        chk('unbekannte Schutzregel -> Normalzustand', g8.wert == 'frei')
        # 11 zweiter Schreiber, Lesefehler, Schreibfehler, Zuruecklesen
        g9 = _Attrappe(); g9.zweiter = 'fremd'; o9, s9 = neu()
        e = lauf('hausakku', g9, True, s9, None, o9, ap, t0)
        chk('zweiter Schreiber -> STOPP, nichts geschrieben', e['status'].startswith('STOPP') and g9.schreib == 0)
        g9 = _Attrappe(); g9.lesefehler = True; o9, s9 = neu()
        e = lauf('hausakku', g9, True, s9, None, o9, ap, t0)
        chk('Lesefehler -> FEHLER im Kanal, kein Absturz', e['status'].startswith('FEHLER: Geraet nicht lesbar') and g9.schreib == 0)
        s_ = lambda m: lauf('hausakku', g9, True, s9, None, o9, ap, t0 + _dt.timedelta(minutes=m)).get('unlesbar_seit')
        chk('UNLESBAR_SEIT_V1 der Beginn bleibt stehen, solange das Geraet schweigt', e.get('unlesbar_seit') == iso(t0) and s_(1) == iso(t0) and s_(5) == iso(t0))
        chk('UNLESBAR_SEIT_V1 lief lange keiner, zaehlt es neu', s_(5 + WEG_AB_MIN) == iso(t0 + _dt.timedelta(minutes=5 + WEG_AB_MIN)))
        g9.lesefehler = False
        chk('UNLESBAR_SEIT_V1 lesbar: kein Beginn', s_(16) is None)
        k9 = os.path.join(o9, 'hausakku', 'kanal.json')
        atomar(k9, dict(json_lesen(k9)[0], status='OK: x', wort='laeuft', stufe=2, grund='g'))
        g9.lesefehler = True
        v_ = [lauf('hausakku', g9, True, s9, None, o9, ap, t0 + _dt.timedelta(minutes=16)).get('vorher') for _i in range(2)]
        chk('UNLESBAR_SEIT_V1 was es davor tat, bleibt stehen', v_ == [{'wort': 'laeuft', 'stufe': 2, 'grund': 'g'}] * 2)
        chk('UNLESBAR_SEIT_V1 nach langem Stillstand gilt auch das Vorher nicht mehr', lauf('hausakku', g9, True, s9, None, o9, ap, t0 + _dt.timedelta(minutes=60)).get('vorher') is None)
        atomar(k9, dict(json_lesen(k9)[0], status='PAUSE: Handvorrang', stand=iso(t0 + _dt.timedelta(minutes=61)), wort='aus', stufe=0, grund='h', unlesbar_seit=None))
        k_ = json_lesen(k9)[0]; k_.pop('unlesbar_seit'); atomar(k9, k_)
        chk('UNLESBAR_SEIT_V1 auch nach einer Pause', (lauf('hausakku', g9, True, s9, None, o9, ap, t0 + _dt.timedelta(minutes=62)).get('vorher') or {}).get('grund') == 'h')
        g9.lesefehler = False
        s_(16)
        g9.lesefehler = True
        chk('UNLESBAR_SEIT_V1 danach beginnt es neu', s_(17) == iso(t0 + _dt.timedelta(minutes=17)))
        g9 = _Attrappe(); g9.schreibfehler = True; o9, s9 = neu()
        e = lauf('hausakku', g9, True, s9, None, o9, ap, t0)
        chk('Schreibfehler -> FEHLER, kein Absturz', e['status'].startswith('FEHLER: Schreiben'))
        g9 = _Attrappe(); g9.zurueck_ok = False; o9, s9 = neu()
        e = lauf('hausakku', g9, True, s9, None, o9, ap, t0)
        chk('Zuruecklesen falsch -> FEHLER', e['status'].startswith('FEHLER: Zuruecklesen'))
        # 12 wer stellt: Standort ohne stellweg(), kaputte Angaben
        class _Ohne(object):
            pass
        r, gr = stellweg_holen('hausakku', None, _Ohne())
        chk("Standort ohne stellweg() -> 'wer stellt' unbekannt", r is None and "wer stellt' noch nicht" in gr)
        g10 = _Attrappe(); o10, _s = neu()
        e = lauf('hausakku', g10, True, None, None, o10, ap, t0, anlage_mod=_Ohne())
        chk('ohne wer stellt -> FEHLER, stellt nichts', e['status'].startswith('FEHLER') and g10.schreib == 0)
        for kaputt in ({'name': 'hausakku', 'steller': 'jeder', 'normal': {'wort': 'frei'}}, {'name': 'x', 'steller': 'eigen', 'normal': {'wort': 'frei'}},
                       {'name': 'hausakku', 'steller': 'eigen'}):
            chk('wer stellt kaputt -> None (%s)' % sorted(kaputt), stellweg_holen('hausakku', kaputt)[0] is None)
        # 13 Sperre je Geraet
        g11 = _Attrappe(); o11, s11 = neu()
        fremd = Sperre(os.path.join(o11, 'sperre_attrappe.lock'))
        chk('Sperre genommen', fremd.nehmen())
        global SPERRE_WARTE_S
        alt_w, SPERRE_WARTE_S = SPERRE_WARTE_S, 0.3
        try:
            e = lauf('hausakku', g11, True, s11, None, o11, ap, t0)
        finally:
            SPERRE_WARTE_S = alt_w
            fremd.lassen()
        chk('Sperre belegt -> FEHLER, nichts geschrieben (%s)' % e['status'], 'Sperre belegt' in e['status'] and g11.schreib == 0)
        # 14 Beenden nur scharf
        g12 = _Attrappe(); o12, s12 = neu()
        lauf('hausakku', g12, True, s12, None, o12, ap, t0)
        e = beenden('hausakku', g12, False, s12, o12, t0)
        chk('Beenden im Schatten nimmt nichts zurueck', g12.wert == 'halten' and e['status'].startswith('BEENDET: Schatten'))
        e = beenden('hausakku', g12, True, s12, o12, t0)
        chk('Beenden scharf nimmt zurueck', g12.wert is None and e['status'] == 'BEENDET: zurueckgenommen')
        # 16 Stellweg fehlt in guter Absicht -> gar nicht stellen
        _absicht(ap, t0, [], ohne=True)
        g13 = _Attrappe(); g13.wert = 'halten'; o13, s13 = neu()
        e = lauf('hausakku', g13, True, s13, None, o13, ap, t0)
        chk('Stellweg fehlt in der Absicht -> NICHT GESTELLT, nichts geschrieben (%s)' % e['status'], e['status'].startswith('NICHT GESTELLT') and g13.schreib == 0)
        # 17 Zeile ausserhalb ab/bis gilt nicht (auch hinter der laufenden)
        g14 = _Attrappe(); o14, s14 = neu()
        _absicht(ap, t0, [{'ab': iso(t0 - _dt.timedelta(minutes=30)), 'bis': iso(t0 - _dt.timedelta(minutes=15)), 'wort': 'halten', 'zusatz': {'entladen_max_w': 0}}])
        e = lauf('hausakku', g14, True, s14, None, o14, ap, t0)
        chk('nur abgelaufene Zeile -> Normalzustand', g14.wert == 'frei' and e['soll']['quelle'] == 'Normalzustand')
        g14 = _Attrappe(); o14, s14 = neu()
        _absicht(ap, t0, [{'ab': iso(t0 - _dt.timedelta(minutes=1)), 'bis': iso(t0 + _dt.timedelta(minutes=14)), 'wort': 'frei', 'zusatz': {}},
                          {'ab': iso(t0 - _dt.timedelta(minutes=30)), 'bis': iso(t0 - _dt.timedelta(minutes=15)), 'wort': 'halten', 'zusatz': {'entladen_max_w': 0}}])
        e = lauf('hausakku', g14, True, s14, None, o14, ap, t0)
        chk('abgelaufene Zeile hinter der laufenden gilt nicht', g14.wert == 'frei' and e['soll']['quelle'] == 'Absicht')
        # 18 Zusaetze am Stellweg: nicht koennen -> ABGELEHNT; Auskunft -> gemeldet
        g15 = _Attrappe(); o15, s15 = neu()
        _absicht(ap, t0, [_zeile(t0, 14, 'halten', {'entladen_max_w': 0})], sw_zusatz={'ladeziel_pct': 80})
        e = lauf('hausakku', g15, True, s15, None, o15, ap, t0)
        chk('Stellweg-Zusatz nicht koennen -> ABGELEHNT (%s)' % e['status'], e['status'].startswith('ABGELEHNT') and 'Stellweg' in e['status'] and g15.schreib == 0)
        g15 = _Attrappe(); g15.auskunft = ['auto_budget_kwh']; o15, s15 = neu()
        _absicht(ap, t0, [_zeile(t0, 14, 'halten', {'entladen_max_w': 0})], sw_zusatz={'auto_budget_kwh': 3.5})
        e = lauf('hausakku', g15, True, s15, None, o15, ap, t0)
        chk('Stellweg-Zusatz als Auskunft -> geschrieben und gemeldet', g15.wert == 'halten' and any('Auskunft' in m for m in e['meldungen']))
        _absicht(ap, t0, [_zeile(t0, 14, 'halten', {'entladen_max_w': 0})])
        # 19 beenden ohne Marker / bei fremdem Steller -> nichts
        g16 = _Attrappe(); o16, s16 = neu()
        lauf('hausakku', g16, True, s16, None, o16, ap, t0)
        os.remove(os.path.join(o16, 'hausakku', MARKER))
        e = beenden('hausakku', g16, True, s16, o16, t0)
        chk('beenden ohne Marker nimmt nichts zurueck', g16.wert == 'halten' and e['status'].startswith('BEENDET: Schatten'))
        g16 = _Attrappe(); o16, s16 = neu()
        lauf('hausakku', g16, True, s16, None, o16, ap, t0)
        e = beenden('hausakku', g16, True, dict(s16, steller='ha_profil'), o16, t0)
        chk('beenden bei fremdem Steller nimmt nichts zurueck', g16.wert == 'halten' and e['status'].startswith('BEENDET: Schatten'))
        # 20 Marker verschwindet waehrend des Laufs -> nicht schreiben
        g17 = _Attrappe(); o17, s17 = neu()
        _les = g17.lesen
        def _lesen_weg(z, _o=o17, _l=_les):
            os.remove(os.path.join(_o, 'hausakku', MARKER))
            return _l(z)
        g17.lesen = _lesen_weg
        e = lauf('hausakku', g17, True, s17, None, o17, ap, t0)
        chk('Marker waehrend des Laufs weg -> nichts geschrieben (%s)' % e['status'], g17.schreib == 0 and e['status'].startswith('SCHATTEN'))
        # 21 Schutzregel aendert das Soll an Ort und Stelle -> wirkungslos
        _absicht(ap, t0, [_zeile(t0, 14, 'frei')])
        g18 = _Attrappe(); o18, s18 = neu(schutz=[{'name': 'boese', 'text': 't'}])
        def _boese(soll, lage):
            soll['wort'] = 'halten'
            soll['zusatz']['entladen_max_w'] = 0
            return False, ''
        e = lauf('hausakku', g18, True, s18, {'boese': _boese}, o18, ap, t0)
        chk('Schutzregel kann das Soll nicht an Ort und Stelle aendern', g18.wert == 'frei')
        # 22 eigener Modus ohne Frist (frist_tot): FEHLER, Heilung nur scharf, nie OK
        _absicht(ap, t0, [_zeile(t0, 14, 'halten', {'entladen_max_w': 0})])
        g19 = _Attrappe(); g19.frist_tot = 'Frist tot'; o19, s19 = neu()
        e = lauf('hausakku', g19, True, s19, None, o19, ap, t0)
        chk('frist_tot scharf -> FEHLER mit Heilung (%s)' % e['status'], e['status'].startswith('FEHLER: Frist tot -- Heilung gelungen') and g19.geheilt == 1)
        g19 = _Attrappe(); g19.frist_tot = 'Frist tot'; o19, s19 = neu(marker=False)
        e = lauf('hausakku', g19, True, s19, None, o19, ap, t0)
        chk('frist_tot im Schatten -> FEHLER ohne Heilung', e['status'].startswith('FEHLER') and g19.geheilt == 0)
        # 23 Hand vom Geraet gemeldet + hand_pause_s des Stellwegs
        g20 = _Attrappe(); g20.hand = 'fremd'; o20, s20 = neu()
        s20['hand_pause_s'] = 120
        e = lauf('hausakku', g20, True, s20, None, o20, ap, t0)
        chk('Geraet meldet Hand -> PAUSE', e['status'].startswith('PAUSE') and g20.schreib == 0)
        g20.hand = None
        e = lauf('hausakku', g20, True, s20, None, o20, ap, t0 + _dt.timedelta(seconds=100))
        chk('PAUSE gilt nach 100 s weiter (hand_pause_s 120)', e['status'].startswith('PAUSE') and g20.schreib == 0)
        e = lauf('hausakku', g20, True, s20, None, o20, ap, t0 + _dt.timedelta(seconds=125))
        chk('nach hand_pause_s wird gestellt', g20.schreib == 1)
        chk('hand_pause_s kaputt -> wer stellt kaputt', stellweg_holen('hausakku', dict(sw, hand_pause_s='x'))[0] is None)
        # 24 Fehlerkanal: nicht speicherbares Ist -> Minimal-Kanal
        g21 = _Attrappe(); g21.unspeicherbar = True; o21, s21 = neu()
        e = lauf('hausakku', g21, True, s21, None, o21, ap, t0)
        k, _ = json_lesen(os.path.join(o21, 'hausakku', 'kanal.json'))
        chk('Kanal veraltet nicht still (Minimalform)', k is not None and k['stand'] == iso(t0) and 'Minimalform' in k['status'])
        # 15 Wort-Regel
        chk('Wort-Regel', [wort_regel_hausakku(z) for z in ({'ladeleistung_w': 1, 'entladen_max_w': 0}, {'entladen_max_w': 0}, {'laden_max_w': 0}, {})]
            == ['laden', 'halten', 'nicht_laden', 'frei'])
        _selbsttest_sperre(chk, tmp, t0, ap, neu)   # SPERRE_V1
        _selbsttest_wp(chk, tmp, t0, ap)   # WP_ANHALTEN_V1
    finally:
        if env_alt is None:   # SPERRE_V1
            os.environ.pop(MOTOR_ORDNER_ENV, None)
        else:
            os.environ[MOTOR_ORDNER_ENV] = env_alt
        shutil.rmtree(tmp, ignore_errors=True)
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 1 if fehl else 0


def _selbsttest_sperre(chk, tmp, t0, ap, neu):   # SPERRE_V1
    """Not-Aus, Datei kaputt, scharf aus je Stellweg, alle aus, ohne Dateien = V2 (dasselbe Objekt), alt/Zukunft unveraendert"""
    mo = os.path.join(tmp, 'motor_st')
    os.makedirs(mo)
    os.environ[MOTOR_ORDNER_ENV] = mo
    na_p, sc_p = os.path.join(mo, 'not_aus.json'), os.path.join(mo, 'scharf.json')
    seit = '2026-11-22T09:55:00+01:00'

    def roh(p, text):
        with open(p, 'w', encoding='utf-8') as f:
            f.write(text)

    def weg():
        for p in (na_p, sc_p):
            if os.path.isdir(p):
                shutil.rmtree(p)
            elif os.path.exists(p):
                os.remove(p)
    zl = [_zeile(t0, 14, 'halten', {'entladen_max_w': 0})]
    atomar(ap, {'fassung': ABSICHT_FASSUNG, 'verteiler': 'VERTEILER_V124', 'stand': iso(t0), 'status': 'OK', 'plan_status': 'OK',
                'stellwege': {'hausakku': {'platz': 'hausakku', 'status': 'OK', 'zeilen': zl}, 'd2': {'platz': 'zusatzakku', 'status': 'OK: d2', 'zeilen': []}}})
    datei = json_lesen(ap)[0]
    # ohne Dateien: wie V2
    chk('ohne Dateien: sperre_lesen leer', sperre_lesen() == {'not_aus': None, 'aus': {}, 'alle_aus': None, 'eintraege': {}})
    a, g = absicht_lesen(ap, t0)
    chk('ohne Dateien: Absicht wie die Datei, Grund wie V2 (%s)' % g, a == datei and g == 'Absicht frisch (0 min)')
    chk('ohne Dateien: sperre_anwenden gibt dasselbe Objekt zurueck (keine Kopie)', sperre_anwenden(datei, sperre_lesen()) is datei)
    # Not-Aus
    roh(na_p, json.dumps({'fassung': NOT_AUS_FASSUNG, 'seit': seit, 'von': 'Nutzer'}))
    chk('Not-Aus: absicht_lesen -> None, Grund mit Zeit und Name', absicht_lesen(ap, t0) == (None, 'Not-Aus seit 09:55 (von Nutzer)'))
    chk('Not-Aus: sperre_lesen not_aus', sperre_lesen()['not_aus'] == {'seit': seit, 'von': 'Nutzer', 'grund': 'Not-Aus seit 09:55 (von Nutzer)'})
    g1 = _Attrappe(); o1, s1 = neu()
    e = lauf('hausakku', g1, True, s1, None, o1, ap, t0)
    chk('Not-Aus: der Rahmen stellt den Normalzustand (%s)' % e['status'], g1.wert == 'frei' and e['soll']['quelle'] == 'Normalzustand'
        and e['absicht'] == 'Not-Aus seit 09:55 (von Nutzer)' and NOT_AUS_TEXT in e['soll']['grund'])
    _absicht(ap, t0 - _dt.timedelta(minutes=40), zl)
    chk('Not-Aus vor jeder anderen Pruefung (Absicht alt -> trotzdem der Not-Aus)', absicht_lesen(ap, t0)[1].startswith('Not-Aus seit'))
    atomar(ap, datei)
    for text, inhalt in (('kaputt', '{kaputt'), ('fremde Fassung', json.dumps({'fassung': 'NOT_AUS_V0', 'seit': seit, 'von': 'x'})),
                         ('ohne seit', json.dumps({'fassung': NOT_AUS_FASSUNG, 'von': 'x'})), ('seit ohne Zone', json.dumps({'fassung': NOT_AUS_FASSUNG, 'seit': '2026-11-22T09:55', 'von': 'x'})),
                         ('ohne von', json.dumps({'fassung': NOT_AUS_FASSUNG, 'seit': seit})), ('leer', ''), ('Liste', '[]')):
        roh(na_p, inhalt)
        chk('Not-Aus-Datei %s -> Not-Aus aktiv, Datei unlesbar' % text, absicht_lesen(ap, t0) == (None, 'Not-Aus (Datei unlesbar)')
            and sperre_lesen()['not_aus']['grund'] == 'Not-Aus-Datei unlesbar' and nur_zeigen_wp(sperre_lesen()) is not None)
    weg()
    os.makedirs(na_p)
    chk('Not-Aus-Datei ist ein Ordner -> Not-Aus aktiv', absicht_lesen(ap, t0) == (None, 'Not-Aus (Datei unlesbar)'))
    weg()
    os.symlink(os.path.join(mo, 'gibt_es_nicht.json'), na_p)   # Nachbesserung: ein toter Symlink ist kaputt, nicht 'fehlt'
    chk('Not-Aus-Datei toter Symlink -> Not-Aus aktiv', absicht_lesen(ap, t0) == (None, 'Not-Aus (Datei unlesbar)'))
    os.remove(na_p)
    roh(os.path.join(mo, 'echt.json'), json.dumps({'fassung': NOT_AUS_FASSUNG, 'seit': seit, 'von': 'Nutzer'}))
    os.symlink(os.path.join(mo, 'echt.json'), na_p)
    chk('Not-Aus-Datei Symlink auf eine gute Datei -> Not-Aus aktiv, Datei unlesbar', absicht_lesen(ap, t0) == (None, 'Not-Aus (Datei unlesbar)'))
    os.remove(na_p)
    os.symlink(os.path.join(mo, 'gibt_es_nicht.json'), sc_p)
    chk('scharf-Datei toter Symlink -> alle aus', sperre_lesen()['alle_aus'] == 'scharf-Datei unlesbar')
    os.remove(sc_p)
    os.remove(os.path.join(mo, 'echt.json'))
    roh(na_p, json.dumps({'fassung': NOT_AUS_FASSUNG, 'seit': seit, 'von': 'Nutzer', 'x': 'y' * SPERRE_MAX_BYTES}))
    chk('Not-Aus-Datei zu gross -> Not-Aus aktiv', absicht_lesen(ap, t0) == (None, 'Not-Aus (Datei unlesbar)'))
    weg()
    # scharf aus je Stellweg
    roh(sc_p, json.dumps({'fassung': SCHARF_FASSUNG, 'stellwege': {'hausakku': {'scharf': False, 'seit': seit, 'von': 'Nutzer', 'grund': 'Test'}}}))
    a, g = absicht_lesen(ap, t0)
    chk('hausakku aus: Status NICHT SCHARF, Zeilen bleiben, Grund wie V2 (%s)' % g, g == 'Absicht frisch (0 min)'
        and a['stellwege']['hausakku']['status'] == 'NICHT SCHARF: aus seit 09:55 (von Nutzer)' and a['stellwege']['hausakku']['zeilen'] == zl
        and a['stellwege']['d2'] == datei['stellwege']['d2'] and dict(a, stellwege=None) == dict(datei, stellwege=None))
    chk('hausakku aus: die Datei bleibt unveraendert', json_lesen(ap)[0] == datei)
    chk('hausakku aus: sperre_lesen aus und eintraege', sperre_lesen()['aus'] == {'hausakku': 'aus seit 09:55 (von Nutzer)'}
        and sperre_lesen()['eintraege'] == {'hausakku': {'seit': seit, 'von': 'Nutzer', 'grund': 'Test'}} and sperre_lesen()['alle_aus'] is None)
    k = sperre_anwenden(datei, sperre_lesen())
    chk('tiefe Kopie: nichts der Kopie ist ein Objekt des Originals', k is not datei and k['stellwege'] is not datei['stellwege']
        and k['stellwege']['hausakku']['zeilen'] is not datei['stellwege']['hausakku']['zeilen'] and k['stellwege']['d2'] is not datei['stellwege']['d2']
        and datei['stellwege']['hausakku']['status'] == 'OK')
    g2 = _Attrappe(); o2, s2 = neu()
    e = lauf('hausakku', g2, True, s2, None, o2, ap, t0)
    chk('hausakku aus: der Rahmen stellt den Normalzustand, Meldung NICHT SCHARF (%s)' % e['status'], g2.wert == 'frei'
        and e['soll']['quelle'] == 'Normalzustand' and any('NICHT SCHARF' in m for m in e['meldungen']))
    roh(sc_p, json.dumps({'fassung': SCHARF_FASSUNG, 'stellwege': {'d2': {'scharf': False, 'seit': seit, 'von': 'X'}}}))
    a, g = absicht_lesen(ap, t0)
    chk('d2 aus: nur d2 NICHT SCHARF, hausakku wie die Datei', a['stellwege']['d2']['status'].startswith('NICHT SCHARF: aus seit 09:55')
        and a['stellwege']['hausakku'] == datei['stellwege']['hausakku'])
    for text, inhalt in (('Eintrag scharf true', {'hausakku': {'scharf': True}}), ('anderer Stellweg', {'ladeziel': {'scharf': False, 'seit': seit, 'von': 'x'}}),
                         ('leere Liste', {})):
        roh(sc_p, json.dumps({'fassung': SCHARF_FASSUNG, 'stellwege': inhalt}))
        chk('%s -> Absicht wie die Datei, sperre_anwenden ohne Kopie' % text, absicht_lesen(ap, t0)[0] == datei and sperre_anwenden(datei, sperre_lesen()) is datei)
    roh(sc_p, json.dumps({'fassung': SCHARF_FASSUNG, 'stellwege': {'hausakku': {'scharf': False, 'seit': 'kaputt', 'von': ''}}}))
    chk('Eintrag ohne lesbare Zeit/Name -> trotzdem aus', absicht_lesen(ap, t0)[0]['stellwege']['hausakku']['status'] == 'NICHT SCHARF: aus seit ? (von ?)')
    # alle aus
    for text, inhalt in (('kaputt', '{x'), ('fremde Fassung', json.dumps({'fassung': 'SCHARF_V0', 'stellwege': {}})),
                         ('stellwege keine Liste', json.dumps({'fassung': SCHARF_FASSUNG, 'stellwege': []})),
                         ('scharf kein bool', json.dumps({'fassung': SCHARF_FASSUNG, 'stellwege': {'d2': {'scharf': 'nein'}}})),
                         ('Eintrag kein Objekt', json.dumps({'fassung': SCHARF_FASSUNG, 'stellwege': {'d2': False}}))):
        roh(sc_p, inhalt)
        a, g = absicht_lesen(ap, t0)
        chk('scharf-Datei %s -> alle Stellwege der Absicht NICHT SCHARF' % text, sorted(n for n, s in a['stellwege'].items() if s['status'] == 'NICHT SCHARF: scharf-Datei unlesbar') == ['d2', 'hausakku']
            and sperre_lesen()['alle_aus'] == 'scharf-Datei unlesbar')
    # alt / Zukunft bleiben, Not-Aus und aus zusammen
    roh(sc_p, json.dumps({'fassung': SCHARF_FASSUNG, 'stellwege': {'hausakku': {'scharf': False, 'seit': seit, 'von': 'Nutzer'}}}))
    _absicht(ap, t0 - _dt.timedelta(minutes=40), zl)
    chk('hausakku aus, Absicht alt -> Grund wie V2', absicht_lesen(ap, t0) == (None, 'Absicht alt (40 min, Grenze 30)'))
    _absicht(ap, t0 + _dt.timedelta(minutes=6), zl)
    chk('hausakku aus, Absicht in der Zukunft -> Grund wie V2', absicht_lesen(ap, t0) == (None, 'Absicht-Zeitstempel 6 min in der Zukunft'))
    atomar(ap, datei)
    roh(na_p, json.dumps({'fassung': NOT_AUS_FASSUNG, 'seit': seit, 'von': 'Nutzer'}))
    chk('Not-Aus und aus zusammen -> der Not-Aus', absicht_lesen(ap, t0) == (None, 'Not-Aus seit 09:55 (von Nutzer)'))
    # Ordner: home schlaegt die Umgebung, ohne home die Umgebung
    h2 = os.path.join(tmp, 'heim_st')
    os.makedirs(os.path.join(h2, 'motor'))
    chk('home gereicht: dessen motor-Ordner (leer), nicht die Umgebung', sperre_lesen(h2)['not_aus'] is None and motor_ordner(h2) == os.path.join(h2, 'motor')
        and motor_ordner() == mo)
    weg()
    chk('nach dem Entfernen: wieder wie V2', absicht_lesen(ap, t0) == (datei, 'Absicht frisch (0 min)'))


def _selbsttest_wp(chk, tmp, t0, ap):   # WP_ANHALTEN_V1
    """fehlt = None, gut (Admin/Nutzer), jede Art kaputt = angehalten (kaputt True), home schlaegt die Umgebung, Akku-Leser unberuehrt"""
    mo = os.path.join(tmp, 'motor_wp')
    os.makedirs(mo)
    os.environ[MOTOR_ORDNER_ENV] = mo
    p = os.path.join(mo, WP_DATEI)
    seit = '2026-12-03T10:35:00+01:00'

    def roh(text):
        weg()
        with open(p, 'w', encoding='utf-8') as f:
            f.write(text)

    def weg():
        if os.path.islink(p) or os.path.isfile(p):
            os.remove(p)
        elif os.path.isdir(p):
            shutil.rmtree(p)
    atomar(ap, {'fassung': ABSICHT_FASSUNG, 'verteiler': 'VERTEILER_V134', 'stand': iso(t0), 'status': 'OK', 'plan_status': 'OK',
                'stellwege': {'hausakku': {'platz': 'hausakku', 'status': 'OK', 'zeilen': []}}})
    datei = json_lesen(ap)[0]
    chk('WP: ohne Datei -> None', wp_anhalten_lesen() is None)
    kap = {'seit': None, 'von': None, 'rolle': None, 'grund': 'Waermepumpe angehalten (Datei unlesbar)', 'kaputt': True}
    for rolle in WP_ROLLEN:
        roh(json.dumps({'fassung': WP_FASSUNG, 'seit': seit, 'von': '  Jo   Jo ', 'rolle': rolle}))
        chk('WP: gut (%s) -> angehalten mit seit, von, Rolle im Grund' % rolle, wp_anhalten_lesen() == {'seit': seit, 'von': 'Jo Jo', 'rolle': rolle,
            'grund': 'Waermepumpe angehalten (seit 10:35, von %s)' % rolle, 'kaputt': False})
    chk('WP angehalten: absicht_lesen und sperre_lesen unberuehrt', absicht_lesen(ap, t0) == (datei, 'Absicht frisch (0 min)')
        and sperre_lesen() == {'not_aus': None, 'aus': {}, 'alle_aus': None, 'eintraege': {}})
    for text, inhalt in (('kaputt', '{kaputt'), ('leer', ''), ('Liste', '[]'), ('fremde Fassung', json.dumps({'fassung': 'WP_ANHALTEN_V0', 'seit': seit, 'von': 'x', 'rolle': 'Admin'})),
                         ('Not-Aus-Fassung', json.dumps({'fassung': NOT_AUS_FASSUNG, 'seit': seit, 'von': 'x', 'rolle': 'Admin'})),
                         ('ohne seit', json.dumps({'fassung': WP_FASSUNG, 'von': 'x', 'rolle': 'Admin'})),
                         ('seit ohne Zone', json.dumps({'fassung': WP_FASSUNG, 'seit': '2026-12-03T10:35', 'von': 'x', 'rolle': 'Admin'})),
                         ('von leer', json.dumps({'fassung': WP_FASSUNG, 'seit': seit, 'von': ' ', 'rolle': 'Admin'})),
                         ('ohne Rolle', json.dumps({'fassung': WP_FASSUNG, 'seit': seit, 'von': 'x'})),
                         ('Rolle unbekannt', json.dumps({'fassung': WP_FASSUNG, 'seit': seit, 'von': 'x', 'rolle': 'Gast'})),
                         ('zu gross', json.dumps({'fassung': WP_FASSUNG, 'seit': seit, 'von': 'x', 'rolle': 'Admin', 'x': 'y' * SPERRE_MAX_BYTES}))):
        roh(inhalt)
        chk('WP-Datei %s -> angehalten, kaputt' % text, wp_anhalten_lesen() == kap)
    weg()
    os.makedirs(p)
    chk('WP-Datei ist ein Ordner -> angehalten, kaputt', wp_anhalten_lesen() == kap)
    weg()
    os.symlink(os.path.join(mo, 'gibt_es_nicht.json'), p)
    chk('WP-Datei toter Symlink -> angehalten, kaputt', wp_anhalten_lesen() == kap)
    os.remove(p)
    q = os.path.join(mo, 'echt.json')
    with open(q, 'w') as f:
        f.write(json.dumps({'fassung': WP_FASSUNG, 'seit': seit, 'von': 'x', 'rolle': 'Admin'}))
    os.symlink(q, p)
    chk('WP-Datei Symlink auf eine gute Datei -> angehalten, kaputt', wp_anhalten_lesen() == kap)
    os.remove(p); os.remove(q)
    h2 = os.path.join(tmp, 'heim_wp')
    os.makedirs(os.path.join(h2, 'motor'))
    roh(json.dumps({'fassung': WP_FASSUNG, 'seit': seit, 'von': 'x', 'rolle': 'Nutzer'}))
    chk('WP: home gereicht -> dessen motor-Ordner (leer), nicht die Umgebung', wp_anhalten_lesen(h2) is None and wp_anhalten_lesen()['rolle'] == 'Nutzer')
    weg()
    chk('WP: nach dem Entfernen wieder None', wp_anhalten_lesen() is None)


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(selbsttest())
    print(__doc__)
    sys.exit(2)
