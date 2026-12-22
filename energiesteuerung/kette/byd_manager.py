#!/usr/bin/env python
# byd_manager.py v1 - S4-Exekutor fuer die BYD (Schatten-Default, Schreibpfad hinter Dreifach-Sperre).
# Spec: claude/BYD_MANAGER_SPEC.md + ENERGIE_ORCHESTRIERUNG_PLAN.md Paragraf 7
#       + claude/KONZEPT_REVIEW_LUECKEN_2026-07-20.md (A1/F2).
#
# WAS ER TUT (v1 = v0.1 + Schreibpfad):
#   - alles aus v0.1: Plan lesen, Pool-Zuteilung (teuerste Defizit-Stunden zuerst),
#     Ladedrossel, F1-Auto-Sperre (bufferSoc-soft), CSV, MQTT
#   - NEU: kann die Entscheidung auf den Gen24 SCHREIBEN (TOU) - aber NUR hinter der
#     SPERRE:  (1) --scharf gesetzt
#              (2) Freigabe-Datei ~/byd_manager/SCHARF_OK existiert (Betreiber, Cutover)
#     Fehlt eine der zwei -> Lauf verhaelt sich exakt wie Schatten (schreibt nichts). Die dritte Sperre
#     ('batcontrol tot') ist mit K07_BC_WEG_V1 (v1.15) raus: batcontrol ist seit DIV180_V1 (30.09.) abgebaut.
#
# F2-RESILIENZ (Totmann statt Langzeit-Fenster):
#   - JEDES Restriktions-Fenster wird geschrieben mit End = jetzt + revert_min
#     (input_number.byd_revert_min, Default 20, geclampt 5..60) UND Weekdays = NUR HEUTE.
#     Stirbt der Manager, verfaellt die Sperre am End von selbst und wiederholt sich nie
#     (falscher Wochentag) -> Gen24 faellt in Eigenverbrauchs-Optimierung zurueck.
#     Ein lebender Manager schreibt alle 15 min frisch nach.
#   - Gen24 nicht erreichbar -> Zyklus skippen, Fehler loggen; die alten Fenster verfallen
#     per Revert von selbst (Ersatz fuer batcontrols resilient_wrapper/outage_tolerance).
#   - Jeder Eingangsfehler (Plan alt, Sensor tot) -> NORMALBETRIEB = Fenster loeschen.
#   - Manager-Tod in HA sichtbar: MQTT expire_after 40 min + byd_alarm.yaml (Push Pixel 6).
#   - EW8_HAUSAKKU_NORMAL_V1 (v1.25): mit der Marke VERTEILER_OK, aber ohne Wunsch des Verteilers (kein guter Plan) stellt nicht mehr die eigene Rechnung (Preis-Halten, Proportional-Drossel),   # EW8_HAUSAKKU_NORMAL_V1
#     sondern der Normalzustand des Katalogs (stellwege.hausakku.normal: frei = leere TOU-Liste); kein Teil des Plans zaehlt dann, auch nicht sein Auto-Budget: laedt das Auto, gilt die Auto-Sperre F1.   # EW8_HAUSAKKU_NORMAL_V1
#     Fest seit v1.27 (EW8_ABBAU_V1, Echtfall 22.11.2026): kein Schalter mehr, der Aus-Weg (v1.24: die eigene Rechnung stellt ohne guten Plan) ist abgebaut.   # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1
#
# SAVE/RESTORE-ONCE (V2-Muster):
#   - Die ERSTE scharfe Schreibaktion sichert vorher TOU + EM-Keys nach
#     ~/byd_manager/gen24_original.json (einmalig).
#   - --restore schreibt diese Sicherung zurueck - der Rueckweg.
#
# EM/NETZLADEN: v1 schreibt NIE EM-Keys (Sommer hart gesperrt; Winter-Ausbau C1-C7).
#   Spread-Kandidaten werden nur geloggt. EM-Keys werden aber mitgesichert (Restore-Sicherheit).
#
# Aufruf:  ~/wp/bin/python ~/byd_manager.py             (einmal, mit Ausgabe; Schatten)
#          ~/wp/bin/python ~/byd_manager.py --cron      (still, fuer Cron; Schatten)
#          ~/wp/bin/python ~/byd_manager.py --cron --scharf   (Cutover-Zustand; schreibt nur
#                                                              mit SCHARF_OK)
#          ~/wp/bin/python ~/byd_manager.py --selftest  (synthetisch, ohne HA/Gen24)
#          ~/wp/bin/python ~/byd_manager.py --restore   (gen24_original.json zurueckschreiben)
#          --no-mqtt   MQTT ueberspringen
# Cron:    7-59/15 * * * *  ~/wp/bin/python ~/byd_manager.py --cron >> ~/byd_manager/cron.log 2>&1
#          (Cutover-Schritt: '--scharf' in der Cron-Zeile ergaenzen + touch ~/byd_manager/SCHARF_OK)
# ~/.wp_env: HASS_URL HASS_TOKEN GEN24_PASSWORD [GEN24_USER GEN24_HOST MQTT_USER MQTT_PASS MQTT_HOST]
import os, sys, csv, json, glob, datetime as dt
sys.path.append(os.path.expanduser('~'))
from basis import gen24 as basis_gen24, ha as basis_ha, plan, publish, zugang   # BYD_BASIS_V1 (v1.11, b1510f)
from basis import anlage as basis_anlage   # ROLLEN_BM_V1 (nur B)
try:
    from zoneinfo import ZoneInfo
    LOKAL = ZoneInfo('Europe/Berlin')
except Exception:
    LOKAL = None
HOME = os.path.expanduser('~')
DIR = os.path.join(HOME, 'byd_manager')
os.makedirs(DIR, exist_ok=True)
ZR_DIR = os.path.join(HOME, 'zeitreihe')
VERSION = 'v1.28'   # SCHALTER_FEST_BM_V1 (06.12.2026, Aufraeumen 3, Buendel e3912f): TOTMANN_DYN fest (Abnahme erledigt, byd log.csv 06.11.-06.12.) -- Fenster wie v1.27 (Syntaxbaum), Rueckweg ein --zurueck . v1.27 EW8_ABBAU_V1 (22.11.2026, Bau-Auftrag 07.12. Nr. 6, Buendel e1312b; EW8 am Hausakku abgenommen im Echtfall 22.11. 16:12-16:21), Schalter EW8_HAUSAKKU_NORMAL fest: mit der Marke VERTEILER_OK, aber ohne Wunsch des Verteilers gilt immer der Normalzustand des Katalogs -- der Aus-Weg (v1.24: die eigene ... (gekuerzt e3812d; weitere Marken: TEST_SPERRE_V1, STELLWEG_TEST_V1, EW8_HAUSAKKU_NORMAL_V1, ABSICHT_HAUSAKKU_V1, TREIBER_HAUSAKKU_V1, ABSICHT_V1, FLOOR_KENNWERT_BM_V1, ANLAGE_V18, MANAGER_MITSCHNITT_V1, STELLWEG_BM_V1, OHNE_DING_V1, NETZLADEN_BLOCK_V1, LADEFAKTOR_FEST_V1, BAUSTEIN_BM_V1, TOTMANN_DYN_V1, MITTERNACHT_STEHT_V1, K07_BC_WEG_V1, TOU_FEST_V1, ROLLEN_BM_V1, TOU_NUR_AENDERUNG_V1, HA_FANG_V1, FENSTER_FELD_V1, BYD_BASIS_V1, VOLL_HORIZONT_BM_V1, GEN24_SPERRE_V1, VOLL_HORIZONT_V1, NETZLADEN_BM_V1, VERTEILER_HALTEN_V1, SCHREIBFEHLER_V1, DECKEL_DAUER_V1, KERN_FAKTOR_V1, OHNE_REGLER_V1, VERTEILER_V32, Z4B_LESER_V1, HAUS_FLOOR_BM_V1, GUETE_QUELLE_V1, BYD_MQTT_V2; die ganze Geschichte: ~/.ein/repo git log und LIESMICH)
VOLL_HORIZONT_BM = True     # VOLL_HORIZONT_BM_V1: Rueckweg sed -i 's/^VOLL_HORIZONT_BM = True/VOLL_HORIZONT_BM = False/' ~/byd_manager.py (Horizont bis zur naechsten PV-Ladung wie v1.9)
GEN24_SPERRE = os.path.join(os.path.expanduser('~'), 'gen24.lock')   # GEN24_SPERRE_V1: dieselbe Datei nimmt deckel_manager (gen24_soc_set/backup_set) und die Crontab (06:15/06:20/06:25)
GEN24_SPERRE_S = 45          # so lange wartet ein Schreiber; danach Skip wie ein Gen24-Fehler (Revert heilt)
PLAN_MAX_ALTER_MIN = 40      # aelter -> "kein Plan" -> Normalbetrieb (Fenster loeschen)
REVERT_DEFAULT = 20          # min; input_number.byd_revert_min ueberstimmt (Clamp 5..60)
SCHARF_OK_DATEI = os.path.join(DIR, 'SCHARF_OK')
ORIGINAL_DATEI = os.path.join(DIR, 'gen24_original.json')
EM_KEYS = ['HYB_EM_MODE', 'HYB_EM_POWER', 'HYB_EVU_CHARGEFROMGRID']   # nur Sicherung/Restore
STILL = '--cron' in sys.argv
SCHARF_FLAG = '--scharf' in sys.argv
def say(s=''):
    if not STILL:
        print(s)
def creds():
    return zugang.umgebung()
E = creds()
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 (EW1 T2, 21.11.2026) -- Eingaenge und Geschriebenes je Lauf; nur ein Anhang, wirft nie, druckt nie ----
# Referenz der Hauptsitzung V1.2 (Funde der Helfer und Zweitpruefer: Schluessel in Wortteilen pruefen -- MQTT_PASS ja, engpass_kwh nein; ein
# abgeschlossener Tag wird an seine .gz ANGEHAENGT, nie ersetzt; packen nur, wer die Tagesdatei fuer sich umbenennen konnte): woertlich uebernehmen (nur MM_MANAGER anpassen); die Funktionen sind in allen drei Managern gleich.
MM_FASSUNG = 'MANAGER_MITSCHNITT_V1'
MM_MANAGER = 'byd_manager'      # ANPASSEN: byd_manager | deckel_manager | ecoflow_ost_manager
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
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 byd (EW1 T2) -- Sammel-Variable und die Bauer von eingang/ausgang; lesen nur, was der Lauf schon hat ----
MM_SAMMEL = {}   # was der Lauf nur innerhalb einer Funktion liest oder bekommt (Gen24-Lesungen, MQTT-Ergebnis, Restore) -- nur gemerkt, nie gelesen
MM_ROLLEN = ('akku.soc', 'akku.floor_effektiv', 'akku.deckel_effektiv', 'regler.byd_kapazitaet_nutzbar', 'regler.byd_wirkungsgrad',
             'auto.laedt', 'auto.w', 'akku.w_evcc', 'auto.puffer_soc', 'regler.byd_revert_min', 'wp.sg4',
             'aus.verteiler', 'regler.pv_guete_p25', 'auto.rest_dauer', 'auto.rest_kwh')   # jede _e()-Rolle des Laufs (Gate mm_gate_byd: gleich)
MM_ATTRIBUTE = {'akku.floor_effektiv': ('gen24_min_gelesen', 'notstrom_gelesen'),                  # haus_floor
                'aus.verteiler': ('version', 'status', 'stand', 'z4b_viertel_status')}            # verteiler_wunsch
MM_AUTO_FREI = ('auto_version', 'auto_fehler', 'auto_frei_kwh', 'stand', 'soc_byd')               # auto_deckel
MM_MARKEN = ('SCHARF_OK', 'HAUS5_OK', 'VERTEILER_OK', 'VIERTEL_OK', 'AUTO_DECKEL_OK', 'ENTLADE_OK', 'NETZLADEN_OK')
MM_SCHALTER = ('VOLL_HORIZONT_BM', 'TOTMANN_EUR', 'TOTMANN_STUFEN', 'NETZLADEN_BLOCK', 'NETZLADEN_BLOCK_VIERTEL',   # SCHALTER_FEST_BM_V1: TOTMANN_DYN steht in MM_FEST
               'NETZLADEN_TOL_W', 'NETZLADEN_TOL_ANTEIL', 'TOU_REST_MIN', 'PLAN_MAX_ALTER_MIN', 'REVERT_DEFAULT', 'LADEFAKTOR')
MM_FEST = (('EW8_HAUSAKKU_NORMAL', True), ('TOTMANN_DYN', True))   # SCHALTER_FEST_BM_V1 (v1.28): TOTMANN_DYN fest, steht wie bisher unter eingang.schalter (true) . EW8_ABBAU_V1 (v1.27): die Regel ist fest an und steht weiter unter eingang.schalter (bis v1.26 der Schalter des Laufs) -- alte und neue Zeilen tragen denselben Wert; mm_gate_byd G5 und jede Nachrechnung mit v1.26 lesen ihn wie bisher
MM_ENTSCHEIDUNG = ('MODUS', 'BEGR', 'GEDECKT', 'UNGEDECKT', 'DROSSEL', 'DROSSEL_INFO', 'VOLL_UM', 'WINTER_HINWEIS', 'F_MARGE', 'F_INFO',
                   'BAND', 'VQ_MODUS', 'VQ_BEGR', 'VQ_GRUND', 'VQ_BETRIEB', 'VT_WUNSCH', 'VT_GRUND', 'VT_AKTIV', 'VT_BETRIEB',
                   'AUTO_SPERRE', 'SPERRE_ART', 'AD_W', 'AD_GRUND', 'AD_FENSTER_W', 'AD_BETRIEB', 'EVCC_TOT', 'AUTO_DAUER_MIN',
                   'ER_W', 'ER_GRUND', 'ER_BETRIEB', 'DM_QUELLE', 'NL_BETRIEB', 'NL_GRUND', 'TM_MIN', 'TM_GRUND', 'RISIKO_W',
                   'SOC', 'FLOOR_EFF', 'FLOOR', 'FLOOR_QUELLE', 'DECKEL', 'KAP', 'ETA', 'FAKTOR', 'FAKTOR_QUELLE', 'POOL', 'FREI_KWH',
                   'AUTO_LAEDT', 'AUTO_W', 'BYD_ENTLAEDT_W', 'BUFFER_SOC', 'HAT_AUTO', 'REVERT_MIN', 'SG4_AN',
                   'FEHLER', 'PLAN_PROBLEM', 'PLAN_ALTER', 'VERFUEGBAR')


def mm_merke(teil, **werte):
    """Merkt schon gelesene Werte unter MM_SAMMEL[teil] (Referenzen, keine Kopie; mm_sauber macht beim Schreiben JSON daraus). Wirft nie."""
    try:
        MM_SAMMEL.setdefault(teil, {}).update(werte)
    except Exception:
        pass


def mm_datei(pfad):
    """Inhalt einer kleinen Zustandsdatei (JSON) so, wie sie jetzt liegt: dict/Wert, {'fehlt': True} oder {'unlesbar': ..}. Wirft nie."""
    try:
        if not os.path.exists(pfad):
            return {'fehlt': True}
        with open(pfad) as f_:
            roh = f_.read()
        try:
            return json.loads(roh)
        except Exception:
            return {'unlesbar': roh[:200]}
    except Exception as ex:
        return {'unlesbar': type(ex).__name__}


def mm_zeilen(zeilen, ab=None, n=None):
    """Planzeilen kompakt [t, pv_w, last_w, preis] (die vier Felder, die entscheide/viertel_reihe lesen). ab: nur t >= ab und
    hoechstens n davon (wie viertel_reihe); eine Zeile, die sich nicht lesen laesst, bleibt immer drin (sie wirft auch im Lauf)."""
    out, n_gut = [], 0
    for r in zeilen or []:
        try:
            z = [r['t'], r['pv_w'], r['last_w'], r['preis']]
            if ab is not None:
                [float(x) for x in z[1:]]
                if dt.datetime.fromisoformat(z[0]) < ab:
                    continue
                if n is not None and n_gut >= n:
                    continue
            n_gut += 1
            out.append(z)
        except Exception:
            out.append(mm_sauber(r))
    return out


def mm_eingang():
    """-> dict der Eingaenge dieses Laufs: benutzte HA-Zustaende je Rolle (nach umkehren_zustaende, wie der Lauf sie las), die benutzten
    Planfelder, Faktor, Marken, Standort, Schalter, Betriebsart, Gen24-Lesungen. Liest nur, was der Lauf schon hat (ausser den Marken:
    os.path.exists am Lauf-Ende). Wirft nie."""
    g = globals(); e = {}
    try:
        jetzt = g.get('JETZT')
        jq = jetzt.replace(minute=jetzt.minute - jetzt.minute % 15, second=0, microsecond=0) if jetzt is not None else None
        e['jetzt'] = jetzt
        ha = {}
        for k in MM_ROLLEN:
            try:
                eid = _e(k)
                z = (g.get('S') or {}).get(eid) if eid else None
                d = {'eid': eid, 'da': z is not None}
                if z is not None:
                    d['state'] = z.get('state')
                    at = z.get('attributes') or {}
                    for a in MM_ATTRIBUTE.get(k, ()):
                        if a in at:
                            d.setdefault('attr', {})[a] = at[a]
                    if k == 'aus.verteiler':
                        zv = at.get('z4b_viertel')
                        if isinstance(zv, list):
                            fen = []
                            for x in zv:
                                try:
                                    tx = dt.datetime.fromisoformat(x['t'])
                                    if not (jq <= tx <= jq + dt.timedelta(minutes=30)):
                                        continue
                                except Exception:
                                    pass
                                fen.append(x)
                            d.setdefault('attr', {})['z4b_viertel'] = fen   # nur jq .. jq+30 min (Netzladen-Block reicht hoechstens 2 Viertel)
                            d['z4b_viertel_n'] = len(zv)
                        elif 'z4b_viertel' in at:
                            d.setdefault('attr', {})['z4b_viertel'] = zv
                        af = at.get('auto_frei')
                        if isinstance(af, dict):
                            d.setdefault('attr', {})['auto_frei'] = dict((a, af[a]) for a in MM_AUTO_FREI if a in af)
                        elif 'auto_frei' in at:
                            d.setdefault('attr', {})['auto_frei'] = af
                ha[k] = d
            except Exception as ex:
                ha[k] = {'fehler': type(ex).__name__}
        e['ha'] = ha
        p = g.get('PLAN')
        pl = {'alter_min': g.get('PLAN_ALTER'), 'problem': g.get('PLAN_PROBLEM'), 'da': isinstance(p, dict)}
        if isinstance(p, dict):
            pl['ts'] = p.get('ts')
            pl['reihe'] = mm_zeilen((p.get('reihe') or [])[:24])
            pl['voll_um'] = (p.get('kennzahlen') or {}).get('voll_um')
            pl['preis_aufloesung'] = p.get('preis_aufloesung')
            pl['viertel_status'] = p.get('viertel_status')
            pl['viertel'] = mm_zeilen(p.get('viertel'), ab=jq, n=96) if jq is not None else None
        e['plan'] = pl
        e['faktor'] = {'wert': g.get('FAKTOR'), 'quelle': g.get('FAKTOR_QUELLE')}
        mk = dict(MM_SAMMEL.get('marken') or {})   # so, wie der Lauf sie gelesen hat (ungelesene fehlen)
        if SCHARF_FLAG and 'BETRIEB' in g:
            mk['SCHARF_OK'] = g.get('BETRIEB') == 'scharf'   # gelesen nur mit --scharf; scharf <=> SCHARF_OK da
        e['marken'] = mk
        e['marken_ende'] = dict((m, os.path.exists(os.path.join(DIR, m))) for m in MM_MARKEN)   # zum Vergleich: Stand am Lauf-Ende
        if 'dateien_vorher' in MM_SAMMEL:
            e['dateien_vorher'] = MM_SAMMEL['dateien_vorher']
        e['standort'] = {'hat_auto': g.get('HAT_AUTO')}
        e['schalter'] = dict([(s, g.get(s)) for s in MM_SCHALTER if s in g] + list(MM_FEST))   # EW8_ABBAU_V1: dazu die feste Regel (MM_FEST)
        e['betrieb'] = {'scharf_flag': SCHARF_FLAG, 'cron': STILL, 'no_mqtt': '--no-mqtt' in sys.argv, 'mqtt_zugang': bool(E.get('MQTT_USER'))}
        if 'gen24' in MM_SAMMEL:
            e['gen24'] = MM_SAMMEL['gen24']
    except Exception as ex:
        e['fehler'] = '%s: %s' % (type(ex).__name__, str(ex)[:120])
    return e


def mm_ausgang():
    """-> dict des Geschriebenen bzw. dessen, was der Lauf schreiben wuerde: Entscheidung, Gen24-Fenster (Payload), MQTT, Zustandsdateien.
    Wirft nie."""
    g = globals(); a = {}
    try:
        a['entscheidung'] = dict((n, g[n]) for n in MM_ENTSCHEIDUNG if n in g)
        a['entscheidung']['auto_deckel_rest'] = getattr(auto_deckel, 'rest', None)
        for n in ('GEDECKT', 'UNGEDECKT'):   # nur die Zeiten (die Zeilen stehen im Plan des Eingangs; spart bis 4 kB je Zeile)
            if n in a['entscheidung']:
                a['entscheidung'][n] = [x.get('t') if isinstance(x, dict) else x for x in (a['entscheidung'][n] or [])]
        a['gen24'] = {'betrieb': g.get('BETRIEB'), 'payload': {'timeofuse': g.get('FENSTER')}, 'wuerde': g.get('WUERDE'),
                      'fenster_feld': g.get('FENSTER_FELD'), 'geschrieben': g.get('GESCHRIEBEN')}
        mq = {'status': (MM_SAMMEL.get('mqtt') or {}).get('status') or (
            'fehlgeschlagen' if (E.get('MQTT_USER') and '--no-mqtt' not in sys.argv) else 'aus (keine Zugangsdaten oder --no-mqtt)')}
        if isinstance(g.get('_nachr'), list):
            mq['topics'] = [x[0] for x in g['_nachr']]
            for t_, txt_, _r in g['_nachr']:
                if t_ in ('byd_manager/state', 'byd_manager/attr'):
                    mq[t_.split('/')[1]] = json.loads(txt_)
        a['mqtt'] = mq
        d = {'log_csv': 'eine Zeile angehaengt',
             'schreibfehler': {'folge': g.get('SF_FOLGE'), 'letzter': g.get('SF_LETZTER'), 'seit': g.get('SF_SEIT')},
             'gen24_original_da': os.path.exists(ORIGINAL_DATEI)}
        try:
            with open(TOU_LETZT_DATEI) as f_:
                d['tou_letzt'] = json.load(f_)
        except Exception:
            d['tou_letzt'] = None
        a['dateien'] = d
        a['hausakku'] = hausakku_mm(g.get('_HA'))   # ABSICHT_HAUSAKKU_V1: ausgang.hausakku {status, weg, marker, kanal, gleich}
    except Exception as ex:
        a['fehler'] = '%s: %s' % (type(ex).__name__, str(ex)[:120])
    return a


def mm_lauf_ende(eingang_fn, ausgang_fn, lauf=None):
    """Der Anhang am Lauf-Ende: EINE Zeile nach ~/byd_manager/mitschnitt/. Wirft nie; druckt nur bei Fehler und nur ohne --cron eine Zeile."""
    try:
        st_ = mm_schreiben(os.path.join(DIR, 'mitschnitt'), lauf or dt.datetime.now(LOKAL), VERSION, sys.argv[1:], eingang_fn(), ausgang_fn())
        if not str(st_).startswith('OK'):
            say('Mitschnitt: %s' % str(st_)[:160])
        return st_
    except Exception as ex:
        try:
            say('Mitschnitt: FEHLER %s' % type(ex).__name__)
        except Exception:
            pass
        return 'FEHLER %s' % type(ex).__name__
# ---- MM_ENDE ----
# ============================================================================
# KERN 1: Pool-Zuteilung - teuerste Defizit-Stunden zuerst (rein, testbar; wie v0.1)
# ============================================================================
def haus_floor(floor_eff, fa, scharf):
    """HAUS_FLOOR_BM_V1 (25.09.2026, Betreiber: "haushalt darf runter auf 5%"): der Pool des Haushalts reicht bis zur HARTEN
    Grenze (5 %, Gen24-min, Notstrom -- dieselbe Quelle wie AUTO_FREI_V1 im entlade_regler), nicht bis
    sensor.batterie_floor_effektiv: darin steckt wp_akku_reserve, die Reserve des Hauses GEGEN die WP. Bis v1.2 hielt
    entscheide() bei Pool 0 den BYD per Avoid Discharge an floor_effektiv fest, und das Haus zog Netz, statt seine Reserve
    zu nutzen (nie aufgefallen: in 14 Sommernaechten nie unter 29 %). Scharf nur mit ~/byd_manager/HAUS5_OK.
    -> (floor %, quelle). Jeder Zweifel -> floor_effektiv (die alte, vorsichtige Zahl)."""
    if not scharf:
        return floor_eff, 'floor_effektiv (HAUS5_OK fehlt)'
    try:
        hart = max([5.0] + [float((fa or {})[k]) for k in ('gen24_min_gelesen', 'notstrom_gelesen')])
    except Exception as ex:
        return floor_eff, 'floor_effektiv (harte Grenze unlesbar: %s)' % str(ex)[:60]
    if not 5.0 <= hart <= floor_eff:
        return floor_eff, 'floor_effektiv (harte Grenze %.1f ausserhalb 5..%.1f)' % (hart, floor_eff)
    return hart, 'hart %.0f %% statt %.0f (HAUS5_OK)' % (hart, floor_eff)


def floor_ohne_vorlage_bm(S_, eid):
    """FLOOR_KENNWERT_BM_V1 (v1.23): fehlt die Floor-Vorlage erklaert -- der Standort nennt akku.floor_effektiv in ohne_vorlage UND /api/states (S_) kennt
    die Entity eid nicht -- -> basis.anlage.floor_ohne_vorlage() = (Wert, Quelle), eine Wahrheit mit zeitreihe.py und Verteiler; sonst None (wie v1.22).
    Wirft nie (ein kaputter Eintrag ohne_vorlage -> None: tot oder unklar ist nie 'fehlt')."""
    try:
        if eid is None or eid in S_ or 'akku.floor_effektiv' not in basis_anlage.ohne_vorlage():
            return None
        return basis_anlage.floor_ohne_vorlage()
    except Exception:
        return None


gen24_sperre_nehmen = basis_gen24.sperre_nehmen   # GEN24_SPERRE_V1, jetzt in ~/basis/gen24.py (BYD_BASIS_V1)


def entscheide(stunden, pool_kwh, jetzt_t, f, dt_h=1.0, frei_kwh=0.0):
    """stunden: Liste {t(datetime), pv_w, last_w, preis}. pool_kwh: verfuegbare AC-kWh
    ueber Floor. Liefert (modus_jetzt, begruendung, gedeckt, ungedeckt).
    Regel (batcontrol-Heuristik auf unseren Daten): der Pool gehoert den TEUERSTEN
    Defizit-Stunden der naechsten 24 h. Ist die AKTUELLE Stunde ein Defizit und
    NICHT zugeteilt -> Avoid Discharge (halten fuer teurere Stunden spaeter)."""
    # --- DIV88_HORIZONT_V2 (13.08.2026) -----------------------------------------------
    # Der Pool von JETZT gehoert nur den Stunden VOR der naechsten PV-Auffuellung; was
    # danach kommt, deckt die Sonne. Die Zahlen stehen in DERSELBEN reihe --
    # drossel_proportional() liest genau diese Spalte (pv_w - last_w).
    # Kein Ueberschuss in Sicht (Winter, tote Prognose) -> horizont = Ende -> altes Verhalten.
    # GUETE_QUELLE_V1 (02.09.2026): f kommt HEREIN (marge_faktor() im Hauptpfad), kein Literal.
    # Vorher stand hier das Literal 1.3 (wie byd_ladefaktor; > 1/0.864 = 1.16 deckt den Roundtrip ab).
    _f = f
    # VOLL_HORIZONT_BM_V1 (11.10.2026, wie Verteiler VOLL_HORIZONT_V1 V47): gehaltener Strom verliert seinen Wert erst, wenn der
    # Akku ueberliefe -- die PV muss den Pool UND den freien Platz bis zum Ladeziel fuellen (frei_kwh); bei vollem Akku wie vorher.
    _ziel = (pool_kwh + (max(0.0, float(frei_kwh or 0.0)) if VOLL_HORIZONT_BM else 0.0)) * _f
    _kum = 0.0
    _hor = len(stunden) - 1
    for _i, _s in enumerate(stunden):
        _kum += max(0.0, (_s['pv_w'] - _s['last_w']) / 1000.0) * dt_h   # VIERTEL_BM_V1
        if _kum >= _ziel:
            _hor = _i
            break
    entscheide.horizont_info = (_hor, len(stunden), round(_kum, 2))
    stunden = stunden[:_hor + 1]
    # --- Ende DIV88_HORIZONT_V2 -------------------------------------------------------
    defizite = []
    for s in stunden:
        bedarf = (s['last_w'] - s['pv_w']) / 1000.0 * dt_h   # VIERTEL_BM_V1: Schritt in h
        if bedarf > 0.05 * dt_h:
            defizite.append({'t': s['t'], 'bedarf': bedarf, 'preis': s['preis']})
    rest = pool_kwh
    gedeckt, ungedeckt = [], []
    for d in sorted(defizite, key=lambda x: -x['preis']):
        if rest >= d['bedarf'] * 0.5:            # halbe Deckung zaehlt (Randstunden)
            gedeckt.append(d); rest -= min(rest, d['bedarf'])
        else:
            ungedeckt.append(d)
    jetzt_def = next((d for d in defizite if d['t'] == jetzt_t), None)
    if jetzt_def is None:
        return ('Discharge Allowed', 'kein Defizit jetzt (PV deckt Last)', gedeckt, ungedeckt)
    if any(d['t'] == jetzt_t for d in gedeckt):
        return ('Discharge Allowed',
                'Defizit jetzt (%.1f kWh, %.3f EUR) gehoert zu den teuersten gedeckten Stunden'
                % (jetzt_def['bedarf'], jetzt_def['preis']), gedeckt, ungedeckt)
    teurer = [d for d in gedeckt if d['preis'] > jetzt_def['preis']]
    return ('Avoid Discharge',
            'Pool (%.1f kWh) reicht nicht - %d teurere Stunden brauchen ihn (bis %.3f EUR)'
            % (pool_kwh, len(teurer), max((d['preis'] for d in teurer), default=0)),
            gedeckt, ungedeckt)
def marge_faktor(band, eta, ausfall):
    """GUETE_QUELLE_V1 (02.09.2026): EINE Prognose-Marge fuer PV-Horizont und Ladedrossel.
    band = P25 des Verhaeltnisses Ist/Prognose (input_number.pv_guete_p25, MASTER 103),
    eta = Roundtrip AC/DC. f = 1 / (band * eta): so viel PROGNOSTIZIERTER Ueberschuss ist
    noetig, damit der Pool REAL wieder voll wird. Unlesbar oder ausserhalb 0.5..1.2 ->
    ausfall (= byd_ladefaktor, ein Helfer, kein Literal). Geclampt 1..3 wie LADEFAKTOR."""
    try:
        b = float(band); e = float(eta)
    except (TypeError, ValueError):
        b, e = -1.0, -1.0
    if 0.5 <= b <= 1.2 and 0.5 <= e <= 1.0:
        f = max(1.0, min(3.0, 1.0 / (b * e)))
        return f, 'Marge %.2f = 1/(Band %.2f x eta %.3f)' % (f, b, e)
    return ausfall, 'Marge %.2f aus byd_ladefaktor (Band unlesbar: %s)' % (ausfall, band)
def drossel_proportional(soc, deckel, kap, reihe, faktor):
    """BATTERIE-POLITIK v1.1 (Betreiber 21.07.): Ladeleistung PROPORTIONAL zum Ueberschuss.
    Rest x f wird auf den prognostizierten Gesamt-Ueberschuss verteilt -> der Mittagspeak
    laedt am meisten (netzdienlich), voll erst wenn der Ueberschuss auslaeuft (kurze
    Voll-Standzeit), Wolkeneinbruch lockert die Drossel von selbst (15-min-Neurechnung).
    Liefert (watt|None, klartext)."""
    rest_dc = max(0.0, (deckel - soc)) / 100.0 * kap
    if rest_dc < 0.4:   # FENSTER-SCHNITT v1.1.1: Totband ~2 SoC-Schritte (1 % = 0,2 kWh)
        return None, 'praktisch voll - keine Drossel'
    s = 0.0
    jetzt_ueb = 0.0
    luecke = 0
    for i, r in enumerate(reihe):
        ueb = max(0.0, (r['pv_w'] - r['last_w']) / 1000.0)
        if i == 0:
            jetzt_ueb = ueb
        if ueb <= 0.05:
            luecke += 1
            if luecke >= 3:
                break        # Fenster-Ende: die Nacht trennt heute von morgen
            continue
        luecke = 0
        s += ueb
    if s <= 0.05 or jetzt_ueb <= 0.05:
        return None, 'kein Ueberschuss-Fenster - keine Drossel'
    anteil = min(1.0, rest_dc * faktor / s)
    if anteil >= 0.999:
        return None, 'Prognose knapp (Rest x f >= Ueberschuss) - ungedrosselt laden'
    w = max(300.0, round(anteil * jetzt_ueb * 1000.0 / 100.0) * 100.0)
    info = ('Laden proportional: Rest %.1f kWh x f%.1f auf %.1f kWh Prognose-Ueberschuss'
            ' -> %d%% vom Ueberschuss' % (rest_dc, faktor, s, round(anteil * 100)))
    return w, info
# ============================================================================
# KERN 2: TOU-Fensterbau mit Totmann (rein, testbar) - NEU in v1
# ============================================================================
WOCHENTAGE = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']   # datetime.weekday()-Reihenfolge
def _fenster(typ, power, jetzt, revert_min):
    """EIN TOU-Fenster im Gen24-Format (Vorlage: Live-Lesung gen24_tou_nooptest 21.07.).
    TOTMANN: End = jetzt + revert_min (Mitternacht-Clamp 23:59), Weekdays = NUR heute.
    -> verfaellt von selbst, wiederholt sich nie. Lebende Manager schreiben frisch nach."""
    ende_dt = jetzt + dt.timedelta(minutes=revert_min)
    ende = '23:59' if ende_dt.date() != jetzt.date() else ende_dt.strftime('%H:%M')
    return {'Active': True,
            'Power': int(power),
            'ScheduleType': typ,
            'TimeTable': {'Start': jetzt.strftime('%H:%M'), 'End': ende},
            'Weekdays': {tag: (i == jetzt.weekday()) for i, tag in enumerate(WOCHENTAGE)}}
def fenster_bauen(modus, auto_sperre, drossel, jetzt, revert_min, auto_deckel_w=None):
    """Modus -> TOU-Fensterliste (batcontrol-Mapping, MIT):
    NORMALBETRIEB/frei -> []  ·  Avoid Discharge / F1-Sperre -> DISCHARGE_MAX Power=0
    Limit Battery Charge -> CHARGE_MAX Power=Drossel. Sperre+Drossel koennen koexistieren."""
    if 'NORMALBETRIEB' in modus:
        return []
    fenster = []
    if auto_sperre or modus == 'Avoid Discharge':
        fenster.append(_fenster('DISCHARGE_MAX', 0, jetzt, revert_min))
    elif auto_deckel_w is not None:                  # AUTO_DECKEL_V1: Leistung statt Sperre
        fenster.append(_fenster('DISCHARGE_MAX', auto_deckel_w, jetzt, revert_min))
    if drossel and modus != 'Avoid Discharge' and auto_deckel_w is None:   # AUTO_DECKEL_V1: nie zwei Fenster
        fenster.append(_fenster('CHARGE_MAX', drossel, jetzt, revert_min))
    return fenster
TOTMANN_EUR = 0.50   # so viel darf ein toter Manager je Fenster hoechstens kosten (gesetzt 09.11.; widerlegt: ein Totmann-Fall, der mehr kostete)
TOTMANN_STUFEN = (60, 90, 120, 180, 240)   # min; die Laenge waechst nur, solange das Risiko <= TOTMANN_EUR bleibt
def totmann_min(fenster, reihe, jetzt, pool_kwh, revert_min, auto_laedt):
    """TOTMANN_DYN_V1 (v1.16) -> (Minuten, Grund). Nur fuer reine DISCHARGE_MAX-Fenster ohne ladendes Auto: stirbt der Manager direkt nach
    dem Schreiben, haelt das Fenster den Akku noch L Minuten -- der Haushalt zieht dann Netz statt Akku, hoechstens der Pool ueber der
    Untergrenze. Risiko(L) = min(Pool, Summe je Viertel max(0, Plan-Last - erlaubte Entladung)) x hoechster Plan-Preis in L (vorsichtig:
    die Energie bleibt im Akku und wird spaeter genutzt). L = groesste Stufe mit Risiko <= TOTMANN_EUR, mindestens revert_min. Eine Stufe
    ohne Plan-Stunde, eine andere Fensterart, Auto laedt, kein Plan oder ein Fehler -> revert_min (wie bisher). Rein, wirft nie."""
    try:
        if not fenster or auto_laedt or not reihe:
            return revert_min, 'Revert-Regler'
        if any(f.get('ScheduleType') != 'DISCHARGE_MAX' for f in fenster):
            return revert_min, 'Revert-Regler (Fensterart)'
        erlaubt_kw = max(float(f['Power']) for f in fenster) / 1000.0
        best, risiko_best, ende = revert_min, None, ''
        for L in TOTMANN_STUFEN:
            if L <= revert_min:
                continue
            e_kwh, p_max, ok = 0.0, 0.0, True
            for k in range(int(L // 15)):
                q = jetzt + dt.timedelta(minutes=15 * k)
                h = next((r for r in reihe if r['t'] <= q < r['t'] + dt.timedelta(hours=1)), None)
                if h is None:
                    ok = False
                    break
                e_kwh += max(0.0, float(h['last_w']) / 1000.0 - erlaubt_kw) * 0.25
                p_max = max(p_max, float(h['preis']))
            if not ok:
                ende = 'Plan deckt %d min nicht ab' % L
                break
            risiko = min(max(0.0, float(pool_kwh)), e_kwh) * p_max
            if risiko > TOTMANN_EUR:
                ende = '%d min kosteten %.2f EUR' % (L, risiko)
                break
            best, risiko_best = L, risiko
        if risiko_best is None:
            return revert_min, 'Revert-Regler (%s)' % (ende or 'keine laengere Stufe')   # Zweitpruefer e0911j N2: der wahre Grund
        return best, 'Totmann %d min (toter Manager kostet hoechstens %.2f EUR)' % (best, risiko_best)
    except Exception as ex:
        return revert_min, 'Revert-Regler (Totmann unlesbar: %s)' % type(ex).__name__
NETZLADEN_BLOCK = True      # NETZLADEN_BLOCK_V1 (v1.19, 11.11.2026, Betreiber: 'am stueck', 'sinnlose schreibvorgaenge'): Schalter
NETZLADEN_BLOCK_VIERTEL = 2   # NETZLADEN_BLOCK_V1: ein Netzlade-Fenster reicht bis zum Ende der gleichen Viertel im Wunsch, hoechstens bis zum Ende des naechsten Viertels (Zweitpruefer: ein toter Lauf darf nie in ein neu geplantes WP-Viertel hineinladen, das uebernaechste ist das erste, das ein neuer Plan mit WP belegen kann, ohne dass ein Lauf es sieht)
NETZLADEN_TOL_W, NETZLADEN_TOL_ANTEIL = 300.0, 0.10   # NETZLADEN_BLOCK_V1: so nah gilt eine stehende Netzladeleistung als gleich
def nl_gleich(a, b):
    """NETZLADEN_BLOCK_V1: zwei Netzladeleistungen (W) gleich genug, um ein stehendes Fenster nicht neu zu schreiben? Rein."""
    try:
        a, b = float(a), float(b)
        return abs(a - b) <= max(NETZLADEN_TOL_W, NETZLADEN_TOL_ANTEIL * max(a, b))
    except (TypeError, ValueError):
        return False
TOU_REST_MIN = 17          # ein stehendes Fenster mit weniger Restzeit wird erneuert: es muss den uebernaechsten Lauf erreichen (zwei Laeufe = 15 min, + 2 min Sperre/Laufzeit) -- ein ausgefallener Lauf reisst wie bisher keine Luecke (Zweitpruefer b0811c)
TOU_LETZT_DATEI = os.path.join(DIR, 'tou_letzt.json')   # TOU_NUR_AENDERUNG_V1: wollte der letzte erfolgreiche Lauf leer? (der Wechsel auf frei wird immer einmal geschrieben)
def _hm(t):
    return int(t[:2]) * 60 + int(t[3:5])
def tou_text(fenster):
    return ' + '.join('%s P=%d %s-%s' % (f['ScheduleType'], f['Power'], f['TimeTable']['Start'], f['TimeTable']['End']) for f in fenster)
def tou_steht(soll, ist, jetzt, rest_min=TOU_REST_MIN, vorher_leer=False):
    """TOU_NUR_AENDERUNG_V1 (v1.14): steht auf dem Gen24 schon, was geschrieben wuerde? -> (True, Ergebnistext) / (False, warum).
    Gleich heisst: dieselben Fenster in derselben Reihenfolge, je Fenster alles ausser der Uhrzeit gleich (Art, Leistung, aktiv,
    Wochentage = nur heute), es gilt schon (Start <= jetzt), laeuft noch mindestens rest_min und nicht laenger als das neue (ein
    kuerzerer Revert greift sofort). Damit bleibt der Totmann: stirbt der Manager, endet das Fenster spaetestens revert_min nach dem
    letzten Schreiben. Leer gegen leer ist gleich, aber nur, wenn auch der letzte erfolgreiche Lauf leer wollte (vorher_leer):
    der Wechsel auf frei wird immer geschrieben, eine kurz leere Lesung des Gen24 (NACHLESE_V2) haelt keine Sperre fest. Der Ergebnistext haelt die Form, die zeitstrahl.ak_zeile und die Karte lesen
    ('TOU geleert' / 'TOU: <Art> P=<W> <von>-<bis>'), mit der Uhrzeit, die auf dem Gen24 steht. Wirft nie."""
    try:
        if not isinstance(ist, list) or len(ist) != len(soll):
            return False, 'Anzahl %s statt %d' % (len(ist) if isinstance(ist, list) else '?', len(soll))
        if not soll:
            if not vorher_leer:
                return False, 'Wechsel auf frei'
            return True, 'TOU geleert (stand schon leer - nichts geschrieben)'
        jm = jetzt.hour * 60 + jetzt.minute + jetzt.second / 60.0
        for s_, i_ in zip(soll, ist):
            ohne = ('TimeTable', 'Power') if (NETZLADEN_BLOCK and s_.get('ScheduleType') == 'CHARGE_MIN') else ('TimeTable',)
            if {k: v for k, v in s_.items() if k not in ohne} != {k: v for k, v in i_.items() if k not in ohne}:
                return False, 'Inhalt anders'
            if 'Power' in ohne and not nl_gleich(s_.get('Power'), i_.get('Power')):   # NETZLADEN_BLOCK_V1: Netzladen mit Spielraum
                return False, 'Inhalt anders'
            if _hm(i_['TimeTable']['Start']) > jm:
                return False, 'gilt noch nicht'
            if _hm(i_['TimeTable']['End']) - jm < rest_min and not (i_['TimeTable']['End'] == '23:59' and s_['TimeTable']['End'] == '23:59'):
                return False, 'laeuft in %.0f min ab' % (_hm(i_['TimeTable']['End']) - jm)   # MITTERNACHT_STEHT_V1 (v1.16): bis 23:59 gilt es, weiter geht es erst am neuen Tag
            if _hm(i_['TimeTable']['End']) > _hm(s_['TimeTable']['End']):
                return False, 'steht laenger als gewollt'
        return True, 'TOU: (stand schon, nichts geschrieben) ' + tou_text(ist)
    except Exception as ex:
        return False, 'Vergleich unlesbar (%s)' % type(ex).__name__
def tou_letzt_lesen(pfad=None):
    """TOU_NUR_AENDERUNG_V1: True nur, wenn der letzte erfolgreiche Lauf sicher leer wollte; alles andere (fehlt, kaputt) -> False."""
    try:
        return json.load(open(pfad or TOU_LETZT_DATEI)).get('soll_leer') is True
    except Exception:
        return False
def tou_letzt_merken(soll_leer, pfad=None):
    try:
        p = pfad or TOU_LETZT_DATEI; tmp = '%s.neu%d' % (p, os.getpid())
        with open(tmp, 'w') as f_:
            json.dump({'soll_leer': bool(soll_leer), 'stand': dt.datetime.now(LOKAL).isoformat(timespec='seconds')}, f_)
        os.replace(tmp, p)
    except Exception:
        pass
def clamp_revert(v):
    try:
        return max(5, min(60, int(float(v))))
    except (TypeError, ValueError):
        return REVERT_DEFAULT
def auto_deckel(ea, jetzt, soc, kap, eta, revert_min, max_alter_min=20.0, dauer_min=None):
    """AUTO_DECKEL_V1 (21.09.2026): aus der Freigabe des Entlade-Reglers (AUTO_FREI_V1,
    kWh) eine Leistung fuer DISCHARGE_MAX. Geteilt wird durch die LEBENSDAUER des
    Fensters (revert_min), NICHT durch den Takt: stirbt dieser Manager, gibt das Fenster
    in seiner ganzen Lebenszeit nicht mehr frei, als frei war. Was der Akku seit der
    Rechnung des Reglers schon abgegeben hat, geht vorher ab (SoC-Differenz, dieselbe
    Quelle wie im Regler). Liefert (watt|None, grund). None = keine gueltige Zahl --
    dann gilt F1 wie bisher (der harmlose Zustand fuer das Haus)."""
    try:
        if not ea or ea.get('auto_version') is None:
            return None, 'Freigabe ohne AUTO_FREI (Verteiler alt oder weg)'
        if ea.get('auto_fehler') != 'OK' or ea.get('auto_frei_kwh') is None:
            return None, 'Freigabe: %s' % ea.get('auto_fehler')
        alter = plan.alter_min(ea['stand'], jetzt)
        if not plan.frisch(alter, max_alter_min):
            return None, 'Freigabe %.0f min alt (Grenze %.0f)' % (alter, max_alter_min)
        frei = max(0.0, float(ea['auto_frei_kwh']))
        abzug = 0.0
        if ea.get('soc_byd') is not None and soc >= 0:
            abzug = max(0.0, float(ea['soc_byd']) - soc) / 100.0 * kap * eta
        rest = max(0.0, frei - abzug)
        auto_deckel.rest = rest   # DECKEL_DAUER_V1: fuer die Anzeige (Attribut auto_rest_kwh)
        # DECKEL_DAUER_V1 (04.10.2026): verteilt wird auf die RESTDAUER der Ladung (evcc), hoechstens auf die Lebensdauer des
        # Fensters. Endet die Ladung frueher, bekommt das Auto in dieser Zeit genau rest; was danach im Fenster bleibt, nimmt nur
        # noch das Haus. Untergrenze 3 min gegen Sprungwerte; ohne Dauer wie bisher revert_min. Den Fehler einer zu kurzen
        # Schaetzung begrenzt der Auto-Wecker (alle 5 min ein Lauf, solange das Auto laedt).
        teil = float(revert_min) if dauer_min is None else max(3.0, min(float(revert_min), float(dauer_min)))
        w = rest / (teil / 60.0) * 1000.0
        if dauer_min is not None and teil < revert_min:
            return w, 'frei %.2f kWh, seither %.2f ab, %.2f kWh auf %.0f min (Ladung noch ~%.0f min)' % (frei, abzug, rest, teil, dauer_min)
        return w, 'frei %.2f kWh, seither %.2f ab, %.2f kWh auf %d min' % (frei, abzug, rest, revert_min)
    except Exception as ex:
        return None, 'unlesbar (%s: %s)' % (type(ex).__name__, str(ex)[:60])
# ============================================================================
# SELFTEST (synthetisch, ohne HA/Gen24)
# ============================================================================
def viertel_reihe(plan, jetzt, n=96):
    """VIERTEL_BM_V1 (21.09.2026): die Viertelzeilen des Plans ab dem LAUFENDEN Viertel.
    Nur wenn zeitreihe.py echte Viertel geliefert hat (preis_aufloesung 'viertel') und die
    Invariante stand (viertel_status OK). -> (zeilen, jetzt_viertel, None) oder ([], None, grund)."""
    st_ = str(plan.get('viertel_status') or '')
    if plan.get('preis_aufloesung') != 'viertel' or not st_.startswith('OK'):
        return [], None, 'kein Viertelplan (%s / %s)' % (plan.get('preis_aufloesung'), st_ or '-')
    jq = jetzt.replace(minute=jetzt.minute - jetzt.minute % 15, second=0, microsecond=0)
    zeilen = []
    for r in plan.get('viertel') or []:
        t = dt.datetime.fromisoformat(r['t'])
        if t >= jq:
            zeilen.append({'t': t, 'pv_w': float(r['pv_w']), 'last_w': float(r['last_w']),
                           'preis': float(r['preis'])})
    zeilen = zeilen[:n]
    if len(zeilen) < n - 8 or zeilen[0]['t'] != jq:
        return [], None, 'Viertelplan passt nicht zur Uhr (%d Viertel ab %s)' % (
            len(zeilen), zeilen[0]['t'].strftime('%H:%M') if zeilen else '-')
    return zeilen, jq, None
# regler_grenze() ist mit K07_BC_WEG_V1 (v1.15) raus: seit OHNE_REGLER_V1 (v1.5) rief sie nur noch der Selbsttest.
def entlade_kombi(modus, auto_sperre, ad_fenster_w, er_w, scharf):
    """ENTLADE_BM_V1: Regler-Grenze und Auto-Deckel zu EINER DISCHARGE_MAX-Leistung.
    Die Regler-Grenze wirkt nur scharf (~/byd_manager/ENTLADE_OK) und nur, wo dieser
    Manager selbst 'Discharge Allowed' sagt und keine Auto-Sperre steht -- Avoid Discharge
    und F1 sind strenger und gewinnen. Mit einem Auto-Deckel zusammen gilt die KLEINERE
    Leistung. -> (fenster_w, betrieb, quelle)."""
    if not scharf:
        return ad_fenster_w, 'schatten', 'Auto-Deckel'
    if er_w is None:
        return ad_fenster_w, 'scharf-frei', 'Auto-Deckel'
    if modus != 'Discharge Allowed' or auto_sperre:
        return ad_fenster_w, 'scharf-ueberstimmt (%s%s)' % (
            modus, ', Auto-Sperre' if auto_sperre else ''), 'Auto-Deckel'
    if ad_fenster_w is not None and ad_fenster_w < er_w:
        return ad_fenster_w, 'scharf (Auto-Deckel kleiner)', 'Auto-Deckel'
    return er_w, 'scharf', 'Entlade-Regler'
def verteiler_wunsch(va, jetzt, max_alter_min=30.0):
    """Z4B_LESER_V1 (26.09.2026, Z4 Teil 2, Zielbild B): die Wuensche des Verteilers fuer das LAUFENDE Viertel aus
    sensor.verteiler (Attribut z4b_viertel, VERTEILER_V22 -- der Verteiler rechnet 4 min NACH diesem Manager, also gilt
    hier sein Eintrag fuer das naechste Viertel). Genommen nur, wenn der Plan frisch ist (<= 30 min, wie
    ecoflow_ost_manager), status OK, z4b_viertel_status OK, ein Eintrag fuer genau dieses Viertel da ist und die Werte
    plausibel sind (None = keine Drossel bzw. frei; sonst 0..10000 W). -> (wunsch|None, grund). None = Rueckfall auf die
    eigene Rechnung (drossel_proportional, Entlade-Regler) -- der Stand v1.3."""
    try:
        if not va or not str(va.get('version') or '').startswith('VERTEILER_V'):
            return None, 'Verteiler fehlt'
        if not plan.status_ok(va.get('status')):
            return None, 'Verteiler-Status %s' % str(va.get('status'))[:60]
        alter = plan.alter_min(va['stand'], jetzt)
        if not plan.frisch(alter, max_alter_min):
            return None, 'Plan %.0f min alt (Grenze %.0f)' % (alter, max_alter_min)
        if not plan.status_ok(va.get('z4b_viertel_status')):
            return None, 'Wuensche: %s' % str(va.get('z4b_viertel_status'))[:60]
        jq = jetzt.replace(minute=jetzt.minute - jetzt.minute % 15, second=0, microsecond=0)
        e = next((x for x in (va.get('z4b_viertel') or []) if dt.datetime.fromisoformat(x['t']) == jq), None)
        if e is None:
            return None, 'kein Wunsch fuer %s' % jq.strftime('%H:%M')
        w = {}
        for k in ('drossel_w', 'grenze_w'):
            v = e.get(k)
            if v is not None:
                v = float(v)
                if not (0.0 <= v <= 10000.0):
                    return None, '%s %s W unplausibel' % (k, e.get(k))
            w[k] = v
        v = e.get('netzladen_w')   # NETZLADEN_BM_V1: fehlt der Schluessel (Verteiler < V52), gibt es keine Netzladung
        if v is not None:
            v = float(v)
            if not (0.0 < v <= 10000.0):
                return None, 'netzladen_w %s W unplausibel' % e.get('netzladen_w')
        w['netzladen_w'] = v
        w['netzladen_grund'] = str(e.get('netzladen_grund') or '-')
        w['netzladen_bis'] = None   # NETZLADEN_BLOCK_V1: Ende der Folge gleicher Netzlade-Viertel ab jetzt (fehlt eine Zeit oder Leistung -> nur dieses Viertel)
        if v is not None:
            n_, t_ = 1, jq
            for x in sorted((x for x in (va.get('z4b_viertel') or []) if dt.datetime.fromisoformat(x['t']) > jq), key=lambda x: x['t']):
                tx = dt.datetime.fromisoformat(x['t'])
                if tx != t_ + dt.timedelta(minutes=15) or x.get('netzladen_w') is None or not nl_gleich(v, x.get('netzladen_w')):
                    break
                n_, t_ = n_ + 1, tx
            w['netzladen_bis'] = jq + dt.timedelta(minutes=15 * n_)
        w['drossel_grund'] = str(e.get('drossel_grund') or '-')
        w['grenze_grund'] = str(e.get('grenze_grund') or '-')
        return w, 'Plan %s (%.0f min), Viertel %s' % (str(va['stand'])[11:16], alter, jq.strftime('%H:%M'))
    except Exception as ex:
        return None, 'unlesbar (%s: %s)' % (type(ex).__name__, str(ex)[:60])
def verteiler_betrieb(scharf, wunsch, grund):
    """Z4B_LESER_V1: -> (aktiv, betrieb). Scharf nur mit ~/byd_manager/VERTEILER_OK (des Betreibers Akt, Muster ENTLADE_OK)."""
    if not scharf:
        return False, 'schatten'
    if wunsch is None:
        return False, 'scharf-rueckfall: ' + str(grund)[:80]
    return True, 'scharf'
def auto_dauer_min(laedt, rest_s, rest_kwh, kw):
    """DECKEL_DAUER_V1: Restdauer der Ladung in Minuten aus evcc -- charge_remaining_duration (s), sonst Restenergie / Leistung.
    None, wenn das Auto nicht laedt oder nichts davon lesbar ist (dann wie bisher revert_min)."""
    if not laedt:
        return None
    try:
        if rest_s is not None and float(rest_s) > 0:
            return float(rest_s) / 60.0
        if rest_kwh is not None and kw is not None and float(kw) > 0.5 and float(rest_kwh) > 0:
            return float(rest_kwh) / float(kw) * 60.0
    except (TypeError, ValueError):
        pass
    return None
def halten_entscheid(modus, vt_aktiv, sg4_an):
    """VERTEILER_HALTEN_V1 (05.10.2026, Review Punkt 6 / S-04): 'Avoid Discharge' kommt aus entscheide() auf PLAN48 der zeitreihe,
    deren WP-Spalte 0 ist -- er kennt weder den geplanten WP-Lauf aus dem Akku noch das Auto und schlug bisher die Entlade-Grenze
    des Verteilers (entlade_kombi: Avoid gewinnt). Jetzt: mit VERTEILER_OK und frischem Wunsch entscheidet allein die Grenze des
    Verteilers ueber das Halten (z4b_grenze rechnet dieselbe Preis-Zuteilung auf dem Plan MIT WP und Auto); im Rueckfall gilt die
    eigene Heuristik weiter, ausser bei SG4 an -- Halten hiesse dann: die laufende WP zieht Netz (harte Regel), Entladen nur bis
    zur WP-Untergrenze, die die Stopp-Vorlage durchsetzt. -> (modus, zusatz fuer die Begruendung)."""
    if modus != 'Avoid Discharge':
        return modus, ''
    if vt_aktiv:
        return 'Discharge Allowed', ' [Halten: der Verteiler entscheidet (eigene Heuristik: Avoid Discharge)]'
    if sg4_an:
        return 'Discharge Allowed', ' [Halten aus: WP-Sitzung laeuft (eigene Heuristik: Avoid Discharge)]'
    return modus, ''
def netzladen_entscheid(fenster, wunsch, vt_aktiv, freigabe, sg4_an, auto_laedt, soc, deckel, modus, jetzt, revert_min):
    """NETZLADEN_BM_V1 (11.10.2026): -> (fenster, betrieb, grund). Der Verteiler V52 plant die Netzladung (Preis, Wirkungsgrad,
    Zyklus) und gibt je Viertel netzladen_w = die gesamte Mindest-Ladeleistung. Geschrieben wird CHARGE_MIN mit dieser Leistung,
    Totmann hoechstens 15 min (das Fenster soll nicht ins naechste Viertel reichen); eine Drossel (CHARGE_MAX) faellt dann weg.
    Gesperrt: ohne Wunsch, ohne VERTEILER_OK/frischen Plan, im fail-safe, bei SG4 an (die WP zoege Netz), bei ladendem Auto,
    SoC unlesbar oder >= Deckel - 2. Ohne ~/byd_manager/NETZLADEN_OK nur Schatten. Rein."""
    w = (wunsch or {}).get('netzladen_w') if vt_aktiv else None
    if not w:
        return fenster, 'aus', '-'
    if 'NORMALBETRIEB' in modus:
        return fenster, 'gesperrt', 'fail-safe'
    if sg4_an:
        return fenster, 'gesperrt', 'WP-Sitzung laeuft'
    if auto_laedt:
        return fenster, 'gesperrt', 'Auto laedt'
    if soc < 0 or soc >= deckel - 2.0:
        return fenster, 'gesperrt', 'SoC %.0f %% am Deckel %.0f %%' % (soc, deckel)
    grund = '%.0f W (%s)' % (w, (wunsch or {}).get('netzladen_grund') or '-')
    if not freigabe:
        return fenster, 'schatten', grund
    neu = [f for f in fenster if f.get('ScheduleType') != 'CHARGE_MAX']
    bis = (wunsch or {}).get('netzladen_bis') if NETZLADEN_BLOCK else None
    jq = jetzt.replace(minute=jetzt.minute - jetzt.minute % 15, second=0, microsecond=0)
    if isinstance(bis, dt.datetime) and bis > jetzt:   # NETZLADEN_BLOCK_V1: bis zum Ende der gleichen Viertel, hoechstens bis zum Ende des naechsten Viertels
        ende = min(bis, jq + dt.timedelta(minutes=15 * NETZLADEN_BLOCK_VIERTEL))
        neu.append(_fenster('CHARGE_MIN', w, jetzt, (ende - jetzt).total_seconds() / 60.0))
    else:
        neu.append(_fenster('CHARGE_MIN', w, jetzt, min(revert_min, 15)))
    return neu, 'scharf', grund
def schreibfehler_folge(pfad, betrieb, geschrieben, jetzt):
    """SCHREIBFEHLER_V1 (05.10.2026, Review R-03): scharfe Laeufe in Folge, deren Schreiben mit FEHLER oder WARNUNG endete
    (Login, POST, writeSuccess, Nachlese) -- bisher nur im Attribut geschrieben und im CSV, kein Waechter las es. Ein scharfer
    Lauf ohne Fehler setzt auf 0, ein nicht scharfer Lauf laesst den Stand. Zustand atomar in pfad. -> (folge, letzter_fehler,
    seit). Wirft nie: ist die Datei kaputt, zaehlt er ab 0 neu."""
    try:
        z = json.load(open(pfad))
        folge, letzter, seit = int(z.get('folge', 0)), str(z.get('letzter') or '-'), z.get('seit')
    except Exception:
        folge, letzter, seit = 0, '-', None
    if betrieb != 'scharf':
        return folge, letzter, seit
    g = str(geschrieben or '')
    if g.startswith('FEHLER') or g.startswith('WARNUNG'):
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
def wuerde_und_fenster(modus, auto_sperre, drossel, ad_fenster_w, dm_quelle, fenster, revert_min):
    """FENSTER_FELD_V1 (v1.12): der Klartext 'wuerde' (Log, Anzeige) und das Feld 'fenster' (Leser: ecoflow_ost_manager)
    aus EINER Stelle -- vorher stand nur der Text da, und der EcoFlow-Manager las ihn mit regulaeren Ausdruecken.
    art: normal | entlade_max | lade_max | frei (netzladen setzt netzladen_text_feld); leistung_w int oder None;
    bis 'HH:MM' oder None; verteiler True, wenn die Entlade-Grenze vom Verteiler kommt; quelle wie im Text."""
    bis = fenster[0]['TimeTable']['End'] if fenster else None
    if 'NORMALBETRIEB' in modus:
        return ('alle TOU-Fenster loeschen (Gen24-Normalbetrieb)',
                {'art': 'normal', 'leistung_w': None, 'bis': None, 'verteiler': False, 'quelle': None})
    if auto_sperre:
        return ('TOU DISCHARGE_MAX Power=0 (Auto-Sperre F1)' +
                (' + CHARGE_MAX %.0f W' % drossel if (drossel and modus != 'Avoid Discharge') else ''),
                {'art': 'entlade_max', 'leistung_w': 0, 'bis': bis, 'verteiler': False, 'quelle': 'Auto-Sperre F1'})
    if ad_fenster_w is not None and modus != 'Avoid Discharge':    # AUTO_DECKEL_V1
        return ('TOU DISCHARGE_MAX Power=%d (%s) bis %s (Revert %d min)' % (   # ENTLADE_BM_V1
                    int(ad_fenster_w), dm_quelle, bis if fenster else '-', revert_min),
                {'art': 'entlade_max', 'leistung_w': int(ad_fenster_w), 'bis': bis, 'verteiler': dm_quelle == 'Verteiler',
                 'quelle': dm_quelle})
    if modus == 'Avoid Discharge':
        return ('TOU DISCHARGE_MAX Power=0 bis %s (Revert %d min)' % (bis if fenster else '-', revert_min),
                {'art': 'entlade_max', 'leistung_w': 0, 'bis': bis, 'verteiler': False, 'quelle': 'Avoid Discharge'})
    if modus == 'Limit Battery Charge':
        return ('TOU CHARGE_MAX %.0f W bis %s (Revert %d min)' % (drossel or 0, bis if fenster else '-', revert_min),
                {'art': 'lade_max', 'leistung_w': int(round(drossel or 0)), 'bis': bis, 'verteiler': False, 'quelle': 'Drossel'})
    return ('Fenster loeschen / frei (Discharge Allowed)',
            {'art': 'frei', 'leistung_w': None, 'bis': None, 'verteiler': False, 'quelle': None})
def netzladen_text_feld(nl_grund, fenster):
    """FENSTER_FELD_V1: Text und Feld der scharfen Netzladung (CHARGE_MIN als letztes Fenster)."""
    return ('TOU CHARGE_MIN %s bis %s (Netzladung)' % (nl_grund, fenster[-1]['TimeTable']['End']),
            {'art': 'netzladen', 'leistung_w': int(fenster[-1]['Power']), 'bis': fenster[-1]['TimeTable']['End'],
             'verteiler': True, 'quelle': 'Netzladung'})
TEST_SPERRE = True   # TEST_SPERRE_V1 (22.11.2026, EW10 Teil b, Buendel e1212a): waehrend eines Stellweg-Tests (werkzeug/stellweg_test.py) stellt dieser Manager nichts. Rueckweg: sed -i 's/^TEST_SPERRE = True/TEST_SPERRE = False/' ~/byd_manager.py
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
        def t(min_, sw='hausakku', **k):   # TEST_SPERRE_V1
            o = {'fassung': TEST_SPERRE_FASSUNG, 'stellweg': sw, 'von': j_.isoformat(), 'bis': (j_ + dt.timedelta(minutes=min_)).isoformat(), 'pid': 1, 'steller': 'eigen'}   # TEST_SPERRE_V1
            o.update(k); return o   # TEST_SPERRE_V1
        chk_('keine Datei -> (False, None)', test_sperre('hausakku', d_, j_) == (False, None))   # TEST_SPERRE_V1
        leg(t(12)); g_ = test_sperre('hausakku', d_, j_)   # TEST_SPERRE_V1
        chk_('gueltig 12 min -> TEST-Zeile %r' % (g_,), g_[0] is True and g_[1] == 'TEST: Stellweg-Test laeuft bis %s -- nichts gestellt' % (j_ + dt.timedelta(minutes=12)).astimezone().strftime('%H:%M'))   # TEST_SPERRE_V1
        leg(t(15)); chk_('genau 15 min voraus -> gilt', test_sperre('hausakku', d_, j_)[0] is True)   # TEST_SPERRE_V1
        leg(t(15.02)); g_ = test_sperre('hausakku', d_, j_)   # TEST_SPERRE_V1
        chk_('15 min + 1 s voraus -> ignoriert (zu weit) %r' % (g_,), g_[0] is False and 'mehr als 15 min voraus' in g_[1])   # TEST_SPERRE_V1
        leg(t(240)); chk_('4 h voraus -> ignoriert', test_sperre('hausakku', d_, j_)[0] is False)   # TEST_SPERRE_V1
        leg(t(0)); g_ = test_sperre('hausakku', d_, j_)   # TEST_SPERRE_V1
        chk_('bis = jetzt -> abgelaufen %r' % (g_,), g_[0] is False and 'abgelaufen' in g_[1])   # TEST_SPERRE_V1
        leg(t(-30)); chk_('vor 30 min -> abgelaufen', test_sperre('hausakku', d_, j_)[1].startswith('Test-Datei ignoriert: abgelaufen'))   # TEST_SPERRE_V1
        leg(None, '{kaputt'); g_ = test_sperre('hausakku', d_, j_)   # TEST_SPERRE_V1
        chk_('kaputtes JSON -> unlesbar %r' % (g_,), g_[0] is False and g_[1].startswith('Test-Datei ignoriert: unlesbar'))   # TEST_SPERRE_V1
        leg([1, 2]); chk_('kein Objekt -> ignoriert', test_sperre('hausakku', d_, j_) == (False, 'Test-Datei ignoriert: kein Objekt'))   # TEST_SPERRE_V1
        leg(t(5, sw='anders rc=2 ;x')); g_ = test_sperre('hausakku', d_, j_)   # TEST_SPERRE_V1
        chk_('falscher Stellweg -> ignoriert, Wert nur als Wort %r' % (g_,), g_ == (False, 'Test-Datei ignoriert: falscher Stellweg (andersrc2x)'))   # TEST_SPERRE_V1
        leg(t(5, fassung='STELLWEG_TEST_V0')); chk_('fremde Fassung -> ignoriert', 'fremde Fassung' in test_sperre('hausakku', d_, j_)[1])   # TEST_SPERRE_V1
        leg(t(5, bis='2026-11-22T12:05:00')); chk_('bis ohne Zone -> ignoriert', test_sperre('hausakku', d_, j_) == (False, 'Test-Datei ignoriert: bis ohne Zeitzone'))   # TEST_SPERRE_V1
        leg(t(5, bis=True)); chk_('bis bool -> ignoriert', 'kein Text' in test_sperre('hausakku', d_, j_)[1])   # TEST_SPERRE_V1
        leg(t(5, bis='morgen')); chk_('bis kein Zeitpunkt -> unlesbar', test_sperre('hausakku', d_, j_)[1].startswith('Test-Datei ignoriert: unlesbar'))   # TEST_SPERRE_V1
        os.remove(p_); os.mkdir(p_)   # TEST_SPERRE_V1
        chk_('test.json ist ein Ordner -> unlesbar, wirft nicht', test_sperre('hausakku', d_, j_)[1].startswith('Test-Datei ignoriert: unlesbar'))   # TEST_SPERRE_V1
        chk_('Ordner fehlt -> (False, None)', test_sperre('hausakku', os.path.join(d_, 'fehlt'), j_) == (False, None))   # TEST_SPERRE_V1
    finally:   # TEST_SPERRE_V1
        _sh.rmtree(d_, ignore_errors=True)   # TEST_SPERRE_V1
    return ok_[0]   # TEST_SPERRE_V1
OHNE_DING_TEXT = 'AUS: kein Hausakku an diesem Standort (Platz hausakku leer)'   # OHNE_DING_V1 (v1.20)
OHNE_STELLWEG_TEXT = 'AUS: kein Stellweg am Hausakku an diesem Standort (Baustein hausakku aus)'   # STELLWEG_BM_V1 (v1.21)
def ohne_ding():   # OHNE_DING_V1 (v1.20, Block U2a)
    """OHNE_DING_V1: -> OHNE_DING_TEXT, wenn am Platz hausakku kein Ding steht, sonst None. Gefragt wird der Standort (basis.anlage.hat_platz,
    dieselbe Frage wie im Verteiler), nie HA. Wirft nie: ein unlesbarer Standort (fehlerhafte dinge, unbekannter Platz, Datei fehlt) ist nie
    'kein Ding' -- dann der heutige Weg, der an den Rollen fail-safe endet. STELLWEG_BM_V1 (v1.21): steht das Ding da, fragt sie den Baustein hausakku
    (basis.anlage.hat) -- aus -> OHNE_STELLWEG_TEXT; ein Katalog ohne den Baustein wirft KeyError -> None (der heutige Weg)."""
    try:
        if not basis_anlage.hat_platz('hausakku'):
            return OHNE_DING_TEXT
        if basis_anlage.hat('hausakku'):
            return None
        return None if basis_anlage.pruefe() else OHNE_STELLWEG_TEXT   # STELLWEG_BM_V1 (v1.21): aus nur an einem Standort ohne Befund -- ein vertippter oder fehlender Eintrag schaltet nie still ab (Zweitpruefer e2811a)
    except Exception:
        return None
def hausakku_ordner():   # ABSICHT_HAUSAKKU_V1
    return os.path.join(HOME, 'treiber', 'hausakku')   # ABSICHT_HAUSAKKU_V1
def hausakku_quelle(va_s, jetzt, scharf=None, ordner=None, absicht_pfad=None, gereicht=None):   # ABSICHT_HAUSAKKU_V1
    # ABSICHT_HAUSAKKU_V1: Dreifach-Sperre: (a) Aufruf scharf (--scharf UND ~/byd_manager/SCHARF_OK, wie BETRIEB 'scharf'), (b) Marker ~/treiber/hausakku/SCHARF_OK,
    # ABSICHT_HAUSAKKU_V1: (c) Steller eigen (basis.anlage.stellweg('hausakku')). Alle drei: die Attribute kommen aus der Absicht (basis.treiber_hausakku), sonst vom
    # ABSICHT_HAUSAKKU_V1: Sensor wie v1.23 und die Absicht rechnet im Schatten mit. Ein Fehler hier wirft nie: mit Marker (und scharf) Rueckfall, ohne der Sensor.
    ha = {'scharf': False, 'va_s': va_s, 'va_a': None, 'grund_a': None, 'marker': None, 'steller': None, 'weg': 'sensor', 'fehler': None}   # ABSICHT_HAUSAKKU_V1
    try:   # ABSICHT_HAUSAKKU_V1
        if scharf is None:   # ABSICHT_HAUSAKKU_V1
            scharf = '--scharf' in sys.argv and os.path.exists(os.path.join(DIR, 'SCHARF_OK'))   # ABSICHT_HAUSAKKU_V1
        ha['scharf'] = bool(scharf)   # ABSICHT_HAUSAKKU_V1
        ha['marker'] = os.path.exists(os.path.join(ordner or hausakku_ordner(), 'SCHARF_OK'))   # ABSICHT_HAUSAKKU_V1
        from basis import treiber_hausakku as _th   # ABSICHT_HAUSAKKU_V1
        ha['steller'] = _th.steller(basis_anlage, gereicht)[0]   # ABSICHT_HAUSAKKU_V1
        ha['va_a'], ha['grund_a'] = _th.attribute_aus_absicht(jetzt, absicht_pfad or os.path.join(HOME, 'verteiler', 'absicht.json'))   # ABSICHT_HAUSAKKU_V1
        if ha['scharf'] and ha['marker'] and ha['steller'] == 'eigen':   # ABSICHT_HAUSAKKU_V1
            ha['weg'] = 'absicht'   # ABSICHT_HAUSAKKU_V1
    except Exception as ex_:   # ABSICHT_HAUSAKKU_V1
        ha['fehler'] = ('%s: %s' % (type(ex_).__name__, ex_))[:120]   # ABSICHT_HAUSAKKU_V1
        ha['va_a'], ha['grund_a'] = None, 'Fehler im Hausakku-Weg (%s)' % ha['fehler']   # ABSICHT_HAUSAKKU_V1
        if ha['scharf'] and ha['marker']:   # ABSICHT_HAUSAKKU_V1
            ha['weg'] = 'absicht'   # ABSICHT_HAUSAKKU_V1
    return ha   # ABSICHT_HAUSAKKU_V1
def hausakku_wunsch(ha, jetzt):   # ABSICHT_HAUSAKKU_V1
    # ABSICHT_HAUSAKKU_V1: -> (VT_WUNSCH, VT_GRUND) aus der Quelle des Laufs; beide Wege rechnen verteiler_wunsch (der Sensor-Weg genau wie v1.23). Ohne Attribute aus
    # ABSICHT_HAUSAKKU_V1: der Absicht: kein Wunsch, Grund 'Absicht: ...' (Rueckfall auf die eigene Rechnung) -- nie still der Sensor.
    w_s = verteiler_wunsch(ha.get('va_s'), jetzt)   # ABSICHT_HAUSAKKU_V1
    try:   # ABSICHT_HAUSAKKU_V1
        if ha.get('va_a') is not None:   # ABSICHT_HAUSAKKU_V1
            w_a = verteiler_wunsch(ha['va_a'], jetzt)   # ABSICHT_HAUSAKKU_V1
        else:   # ABSICHT_HAUSAKKU_V1
            w_a = (None, 'Absicht: %s' % ha.get('grund_a'))   # ABSICHT_HAUSAKKU_V1
    except Exception as ex_:   # ABSICHT_HAUSAKKU_V1
        w_a = (None, 'Absicht: Fehler im Hausakku-Weg (%s: %s)' % (type(ex_).__name__, str(ex_)[:80]))   # ABSICHT_HAUSAKKU_V1
    ha['vt_s'], ha['vt_a'] = w_s, w_a   # ABSICHT_HAUSAKKU_V1
    return w_a if ha.get('weg') == 'absicht' else w_s   # ABSICHT_HAUSAKKU_V1
def hausakku_auto_frei(ha, af_s):   # ABSICHT_HAUSAKKU_V1
    # ABSICHT_HAUSAKKU_V1: die Freigabe fuers Auto (auto_frei) aus der Quelle des Laufs; im Absicht-Weg ohne Attribute None (auto_deckel faellt auf die F1-Sperre)
    if not isinstance(ha, dict):   # ABSICHT_HAUSAKKU_V1
        return af_s   # ABSICHT_HAUSAKKU_V1
    ha['af_s'] = af_s   # ABSICHT_HAUSAKKU_V1
    if ha.get('weg') != 'absicht':   # ABSICHT_HAUSAKKU_V1
        return af_s   # ABSICHT_HAUSAKKU_V1
    va = ha.get('va_a')   # ABSICHT_HAUSAKKU_V1
    return va.get('auto_frei') if isinstance(va, dict) else None   # ABSICHT_HAUSAKKU_V1
def hausakku_ad(ha, ad, jetzt, soc, kap, eta, revert_min, dauer_min):   # ABSICHT_HAUSAKKU_V1
    # ABSICHT_HAUSAKKU_V1: der andere Weg von auto_deckel im Schatten (dieselben uebrigen Argumente); auto_deckel.rest bleibt der Wert des echten Aufrufs. Wirft nie.
    try:   # ABSICHT_HAUSAKKU_V1
        r0 = getattr(auto_deckel, 'rest', None)   # ABSICHT_HAUSAKKU_V1
        try:   # ABSICHT_HAUSAKKU_V1
            if ha.get('weg') == 'absicht':   # ABSICHT_HAUSAKKU_V1
                ha['ad_a'], ha['ad_s'] = tuple(ad), auto_deckel(ha.get('af_s'), jetzt, soc, kap, eta, revert_min, dauer_min=dauer_min)   # ABSICHT_HAUSAKKU_V1
            else:   # ABSICHT_HAUSAKKU_V1
                ha['ad_s'], ha['ad_a'] = tuple(ad), auto_deckel((ha.get('va_a') or {}).get('auto_frei'), jetzt, soc, kap, eta, revert_min, dauer_min=dauer_min)   # ABSICHT_HAUSAKKU_V1
        finally:   # ABSICHT_HAUSAKKU_V1
            auto_deckel.rest = r0   # ABSICHT_HAUSAKKU_V1
    except Exception as ex_:   # ABSICHT_HAUSAKKU_V1
        try:   # ABSICHT_HAUSAKKU_V1
            ha['ad_fehler'] = ('%s: %s' % (type(ex_).__name__, ex_))[:120]   # ABSICHT_HAUSAKKU_V1
        except Exception:   # ABSICHT_HAUSAKKU_V1
            pass   # ABSICHT_HAUSAKKU_V1
def hausakku_gleich(a, s):   # ABSICHT_HAUSAKKU_V1
    # ABSICHT_HAUSAKKU_V1: (wunsch, grund) gleich: derselbe Wunsch und, wenn es einen gibt, derselbe Grund (Muster treiber_ladeziel.quelle)
    if a is None or s is None:   # ABSICHT_HAUSAKKU_V1
        return a is None and s is None   # ABSICHT_HAUSAKKU_V1
    return a[0] == s[0] and (a[0] is None or a[1] == s[1])   # ABSICHT_HAUSAKKU_V1
def hausakku_kurz(vt, ad):   # ABSICHT_HAUSAKKU_V1
    try:   # ABSICHT_HAUSAKKU_V1
        if not vt or vt[0] is None:   # ABSICHT_HAUSAKKU_V1
            return '-'   # ABSICHT_HAUSAKKU_V1
        f_ = lambda v: '-' if v is None else '%.0f W' % float(v)   # ABSICHT_HAUSAKKU_V1
        s_ = 'Drossel %s, Grenze %s, Netzladen %s' % (f_(vt[0].get('drossel_w')), f_(vt[0].get('grenze_w')), f_(vt[0].get('netzladen_w')))   # ABSICHT_HAUSAKKU_V1
        if ad and ad[0] is not None:   # ABSICHT_HAUSAKKU_V1
            s_ += ', Auto %.0f W' % ad[0]   # ABSICHT_HAUSAKKU_V1
        return s_   # ABSICHT_HAUSAKKU_V1
    except Exception:   # ABSICHT_HAUSAKKU_V1
        return '?'   # ABSICHT_HAUSAKKU_V1
def hausakku_kanal(ha, ordner=None):   # ABSICHT_HAUSAKKU_V1
    # ABSICHT_HAUSAKKU_V1: Status des Laufs ('OK: ...', 'RUECKFALL: ... -- eigene Rechnung', 'SCHATTEN: ...') und je Lauf mit Aufruf scharf der Fehlerkanal
    # ABSICHT_HAUSAKKU_V1: ~/treiber/hausakku/kanal.json (basis.treiber_hausakku.kanal_schreiben: atomar, echter Zeitstempel). Ohne scharf kein Kanal. Wirft nie.
    try:   # ABSICHT_HAUSAKKU_V1
        ha['gleich'] = bool(hausakku_gleich(ha.get('vt_a'), ha.get('vt_s')) and hausakku_gleich(ha.get('ad_a'), ha.get('ad_s')))   # ABSICHT_HAUSAKKU_V1
        gl_ = 'gleich' if ha['gleich'] else 'ANDERS'   # ABSICHT_HAUSAKKU_V1
        ka_, ks_ = hausakku_kurz(ha.get('vt_a'), ha.get('ad_a')), hausakku_kurz(ha.get('vt_s'), ha.get('ad_s'))   # ABSICHT_HAUSAKKU_V1
        va_ = ha.get('vt_a') or (None, 'kein Wunsch')   # ABSICHT_HAUSAKKU_V1
        if ha.get('weg') == 'absicht':   # ABSICHT_HAUSAKKU_V1
            if va_[0] is not None:   # ABSICHT_HAUSAKKU_V1
                ha['status'] = 'OK: Hausakku aus der Absicht (%s; Sensor %s, %s)' % (ka_, ks_, gl_)   # ABSICHT_HAUSAKKU_V1
            else:   # ABSICHT_HAUSAKKU_V1
                ha['status'] = 'RUECKFALL: %s -- eigene Rechnung' % str(va_[1])[:200]   # ABSICHT_HAUSAKKU_V1
        else:   # ABSICHT_HAUSAKKU_V1
            wa_ = 'Aufruf nicht scharf' if not ha.get('scharf') else ('Marker fehlt' if not ha.get('marker') else 'Steller %s' % ha.get('steller'))   # ABSICHT_HAUSAKKU_V1
            ha['status'] = 'SCHATTEN: Absicht %s, Sensor %s, %s (%s)' % (ka_, ks_, gl_, wa_)   # ABSICHT_HAUSAKKU_V1
            if va_[0] is None:   # ABSICHT_HAUSAKKU_V1
                ha['status'] += ' -- %s' % str(va_[1])[:120]   # ABSICHT_HAUSAKKU_V1
        ha['status'] = hausakku_normal_status(ha)   # EW8_HAUSAKKU_NORMAL_V1: im Normalzustand nennt der RUECKFALL-Status, was gilt ('-- Normalzustand: frei' statt '-- eigene Rechnung'); sonst unveraendert
        if ha.get('scharf'):   # ABSICHT_HAUSAKKU_V1
            from basis import treiber_hausakku as _th   # ABSICHT_HAUSAKKU_V1
            ha['kanal'] = _th.kanal_schreiben({'status': ha['status'], 'betrieb': 'scharf' if ha.get('weg') == 'absicht' else 'schatten', 'weg': ha.get('weg'),   # ABSICHT_HAUSAKKU_V1
                                               'gleich': ha['gleich'], 'marker': ha.get('marker'), 'steller': ha.get('steller'), 'fehler': ha.get('fehler'),   # ABSICHT_HAUSAKKU_V1
                                               'grund_a': (ha.get('vt_a') or (None, None))[1], 'grund_s': (ha.get('vt_s') or (None, None))[1]},   # ABSICHT_HAUSAKKU_V1
                                              ordner or hausakku_ordner()) or 'ok'   # ABSICHT_HAUSAKKU_V1
            ha['kanal'] = hausakku_kanal_normal(_th, ha, ordner or hausakku_ordner())   # EW8_HAUSAKKU_NORMAL_V1: das Feld normal im Kanal (nur im Normalzustand; sonst bleibt ha['kanal'])
    except Exception as ex_:   # ABSICHT_HAUSAKKU_V1
        try:   # ABSICHT_HAUSAKKU_V1
            ha['kanal'] = ('FEHLER %s: %s' % (type(ex_).__name__, ex_))[:120]   # ABSICHT_HAUSAKKU_V1
            if ha.get('scharf'):   # ABSICHT_HAUSAKKU_V1
                d_ = ordner or hausakku_ordner()   # ABSICHT_HAUSAKKU_V1
                os.makedirs(d_, exist_ok=True)   # ABSICHT_HAUSAKKU_V1
                with open(os.path.join(d_, '.kanal.json.neu'), 'w') as f_:   # ABSICHT_HAUSAKKU_V1
                    json.dump({'fassung': 'TREIBER_HAUSAKKU_V1', 'stellweg': 'hausakku', 'stand': dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec='seconds'),   # ABSICHT_HAUSAKKU_V1
                               'status': 'FEHLER: Kanal nur Minimalform (%s); Lauf: %s' % (ha['kanal'][:80], str(ha.get('status'))[:160]),   # ABSICHT_HAUSAKKU_V1
                               'sensor': {'state': 'FEHLER: Kanal nur Minimalform'}}, f_)   # ABSICHT_HAUSAKKU_V1
                os.replace(os.path.join(d_, '.kanal.json.neu'), os.path.join(d_, 'kanal.json'))   # ABSICHT_HAUSAKKU_V1
        except Exception:   # ABSICHT_HAUSAKKU_V1
            pass   # ABSICHT_HAUSAKKU_V1
def hausakku_mm(ha):   # ABSICHT_HAUSAKKU_V1
    # ABSICHT_HAUSAKKU_V1 EW8_ABBAU_V1: ausgang.hausakku im Mitschnitt: {status, weg (absicht|sensor), marker, kanal, gleich, normal} -- normal ist der Text des Normalzustands, sonst None (seit v1.25)
    try:   # ABSICHT_HAUSAKKU_V1
        return dict((k_, ha.get(k_)) for k_ in ('status', 'weg', 'marker', 'kanal', 'gleich', 'normal'))   # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1
    except Exception:   # ABSICHT_HAUSAKKU_V1
        return None   # ABSICHT_HAUSAKKU_V1
HA_NORMAL_TEXT = 'Normalzustand: frei'   # EW8_HAUSAKKU_NORMAL_V1: so heisst der Zustand in Begruendung, Kanal und Mitschnitt (Feld normal); ein Hinweis zum Katalog haengt in eckigen Klammern daran
HA_NORMAL_AD_TEXT = 'Normalzustand: kein Auto-Budget ohne guten Plan'   # EW8_HAUSAKKU_NORMAL_V1: der Grund des Auto-Deckels im Normalzustand (dann gilt F1)
def hausakku_normal(gereicht=None):   # EW8_HAUSAKKU_NORMAL_V1
    # EW8_HAUSAKKU_NORMAL_V1: der Normalzustand des Hausakkus ohne guten Plan -> Hinweis (None = der Katalog sagt 'frei'). Gestellt wird in JEDEM Fall frei (keine eigenen Fenster: der
    # EW8_HAUSAKKU_NORMAL_V1: Wechselrichter regelt selbst; die Auto-Sperre F1 liegt als Schutzregel darueber). Quelle ist der Katalog (stellwege.hausakku.normal), gelesen wie im Rahmen und wie
    # EW8_HAUSAKKU_NORMAL_V1: ladeziel_normal (basis.treiber.stellweg_holen; gereicht: nur der Selbsttest). Nur das Wort 'frei' ohne Zusatz ist der benannte Zustand; ein anderes Wort, ein Zusatz,
    # EW8_HAUSAKKU_NORMAL_V1: ein fehlender oder unlesbarer Normalzustand oder Standort geben denselben harmlosen Grundzustand frei und den Grund als Hinweis -- nie ein Fenster aus einem Wort,
    # EW8_HAUSAKKU_NORMAL_V1: das dieser Manager als Normalzustand nicht kennt. Wirft nie; der Hinweis ist ASCII.
    try:   # EW8_HAUSAKKU_NORMAL_V1
        from basis import treiber as _tr   # EW8_HAUSAKKU_NORMAL_V1
        sw_, sg_ = _tr.stellweg_holen('hausakku', gereicht=gereicht, anlage_mod=basis_anlage)   # EW8_HAUSAKKU_NORMAL_V1
        if sw_ is None:   # EW8_HAUSAKKU_NORMAL_V1
            h_ = 'Katalog-Normalzustand nicht lesbar (%s) -- Grundzustand frei' % str(sg_)[:70]   # EW8_HAUSAKKU_NORMAL_V1
        elif sw_['normal']['wort'] != 'frei':   # EW8_HAUSAKKU_NORMAL_V1
            h_ = 'Katalog-Normalzustand %s ist nicht frei -- Grundzustand frei' % repr(sw_['normal']['wort'])[:24]   # EW8_HAUSAKKU_NORMAL_V1
        elif sw_['normal'].get('zusatz'):   # EW8_HAUSAKKU_NORMAL_V1
            h_ = 'Katalog-Normalzustand frei mit Zusatz (%s) -- Grundzustand frei' % ', '.join(sorted(str(k_) for k_ in sw_['normal']['zusatz']))[:40]   # EW8_HAUSAKKU_NORMAL_V1
        else:   # EW8_HAUSAKKU_NORMAL_V1
            return None   # EW8_HAUSAKKU_NORMAL_V1
    except Exception as ex_:   # EW8_HAUSAKKU_NORMAL_V1
        h_ = 'Katalog-Normalzustand nicht lesbar (%s) -- Grundzustand frei' % ('%s: %s' % (type(ex_).__name__, ex_))[:70]   # EW8_HAUSAKKU_NORMAL_V1
    return h_.encode('ascii', 'replace').decode('ascii').replace('[', '(').replace(']', ')')   # EW8_HAUSAKKU_NORMAL_V1
def hausakku_normal_wahl(vt_betrieb, modus, drossel, begr, zusatz='', ha=None, gereicht=None):   # EW8_HAUSAKKU_NORMAL_V1
    # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1: -> (MODUS, DROSSEL, BEGR, normal). Der Weg: VT_BETRIEB beginnt mit 'scharf-rueckfall' (Marke VERTEILER_OK da, kein Wunsch -- aus der Absicht oder,
    # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1: ohne Marker ~/treiber/hausakku/SCHARF_OK, vom Sensor). Sonst (guter Wunsch 'scharf', ohne VERTEILER_OK 'schatten') kommen die Eingaben unveraendert
    # EW8_HAUSAKKU_NORMAL_V1: zurueck und normal ist None. Im Weg: 'Discharge Allowed', keine Drossel; modus/drossel der eigenen Rechnung (entscheide, halten_entscheid, drossel_proportional)
    # EW8_HAUSAKKU_NORMAL_V1: bleiben als ZEUGE in der Begruendung: 'Normalzustand: frei (kein guter Plan)[ [Hinweis zum Katalog]]<zusatz: Floor, Pool-Faktor>[ [eigene Rechnung: ...]]'.
    # EW8_HAUSAKKU_NORMAL_V1: Den Schluss ' [Verteiler-Rueckfall: <grund>]' haengt der Hauptpfad wie bisher an (daran zaehlt werkzeug/eingang.py den Lauf ohne guten Plan). Wirft nie.
    try:   # EW8_HAUSAKKU_NORMAL_V1
        if not str(vt_betrieb).startswith('scharf-rueckfall'):   # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1
            return modus, drossel, begr, None   # EW8_HAUSAKKU_NORMAL_V1
    except Exception:   # EW8_HAUSAKKU_NORMAL_V1
        return modus, drossel, begr, None   # EW8_HAUSAKKU_NORMAL_V1
    text_, zeuge_, zus_ = HA_NORMAL_TEXT, '', ''   # EW8_HAUSAKKU_NORMAL_V1
    try:   # EW8_HAUSAKKU_NORMAL_V1
        h_ = hausakku_normal(gereicht)   # EW8_HAUSAKKU_NORMAL_V1
        if h_:   # EW8_HAUSAKKU_NORMAL_V1
            text_ = '%s [%s]' % (HA_NORMAL_TEXT, h_)   # EW8_HAUSAKKU_NORMAL_V1
        zus_ = str(zusatz or '')   # EW8_HAUSAKKU_NORMAL_V1
        if modus == 'Limit Battery Charge' and drossel:   # EW8_HAUSAKKU_NORMAL_V1
            zeuge_ = ' [eigene Rechnung: Drossel %d W]' % round(float(drossel))   # EW8_HAUSAKKU_NORMAL_V1
        elif modus != 'Discharge Allowed':   # EW8_HAUSAKKU_NORMAL_V1
            zeuge_ = ' [eigene Rechnung: %s]' % str(modus)[:40]   # EW8_HAUSAKKU_NORMAL_V1
    except Exception as ex_:   # EW8_HAUSAKKU_NORMAL_V1
        zeuge_ = ' [eigene Rechnung: unlesbar (%s)]' % type(ex_).__name__   # EW8_HAUSAKKU_NORMAL_V1
    try:   # EW8_HAUSAKKU_NORMAL_V1
        if isinstance(ha, dict):   # EW8_HAUSAKKU_NORMAL_V1
            ha['normal'] = text_   # EW8_HAUSAKKU_NORMAL_V1
    except Exception:   # EW8_HAUSAKKU_NORMAL_V1
        pass   # EW8_HAUSAKKU_NORMAL_V1
    return 'Discharge Allowed', None, '%s (kein guter Plan)%s%s%s' % (HA_NORMAL_TEXT, text_[len(HA_NORMAL_TEXT):], zus_, zeuge_), text_   # EW8_HAUSAKKU_NORMAL_V1
def hausakku_normal_ad(ha, normal, ad_w, ad_grund):   # EW8_HAUSAKKU_NORMAL_V1
    # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1: -> (AD_W, AD_GRUND). Im Normalzustand (normal = der Text aus hausakku_normal_wahl) gibt es KEIN Auto-Budget: ohne guten Plan zaehlt kein Teil
    # EW8_HAUSAKKU_NORMAL_V1: dieses Plans, auch nicht sein auto_frei -- weder aus einer Absicht mit 'kein Wunsch fuer <Viertel>' noch aus einem Sensor mit Verteiler-Status FEHLER. Haette
    # EW8_HAUSAKKU_NORMAL_V1: auto_deckel ein Budget (ad_w nicht None), wird daraus (None, HA_NORMAL_AD_TEXT): der Auto-Deckel ist 'scharf-rueckfall' und es gilt die Auto-Sperre F1 wie seit
    # EW8_HAUSAKKU_NORMAL_V1: Juli (bis v1.24 schlug das Preis-Halten den Deckel; ohne diese Regel stellte der Normalzustand das Deckel-Fenster, wo v1.24 bei 0 W hielt -- Fund des
    # EW8_HAUSAKKU_NORMAL_V1: Zweitpruefers). Hatte auto_deckel schon kein Budget, bleibt sein Grund ('Freigabe ohne AUTO_FREI ...', 'Freigabe NN min alt'). Der Schatten-Vergleich bleibt
    # EW8_HAUSAKKU_NORMAL_V1: ehrlich: der echte Weg traegt das neue Paar, und hat auch der andere Weg keinen Wunsch (er waere ebenso im Normalzustand), verliert auch er sein Budget --
    # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1: 'gleich', wo beide dasselbe stellen. auto_deckel.rest (Anzeige) wird None. Kein Normalzustand: die Eingaben unveraendert. Wirft nie.
    try:   # EW8_HAUSAKKU_NORMAL_V1
        if not normal:   # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1
            return ad_w, ad_grund   # EW8_HAUSAKKU_NORMAL_V1
    except Exception:   # EW8_HAUSAKKU_NORMAL_V1
        return ad_w, ad_grund   # EW8_HAUSAKKU_NORMAL_V1
    ad_ = (None, HA_NORMAL_AD_TEXT)   # EW8_HAUSAKKU_NORMAL_V1
    try:   # EW8_HAUSAKKU_NORMAL_V1
        if isinstance(ha, dict):   # EW8_HAUSAKKU_NORMAL_V1
            echt_, ander_, vt_ander_ = ('ad_a', 'ad_s', 'vt_s') if ha.get('weg') == 'absicht' else ('ad_s', 'ad_a', 'vt_a')   # EW8_HAUSAKKU_NORMAL_V1
            if ad_w is not None:   # EW8_HAUSAKKU_NORMAL_V1
                ha[echt_] = ad_   # EW8_HAUSAKKU_NORMAL_V1
            if ha.get(vt_ander_) is not None and ha[vt_ander_][0] is None and ha.get(ander_) is not None and ha[ander_][0] is not None:   # EW8_HAUSAKKU_NORMAL_V1
                ha[ander_] = ad_   # EW8_HAUSAKKU_NORMAL_V1
        if ad_w is not None:   # EW8_HAUSAKKU_NORMAL_V1
            auto_deckel.rest = None   # EW8_HAUSAKKU_NORMAL_V1
    except Exception:   # EW8_HAUSAKKU_NORMAL_V1
        pass   # EW8_HAUSAKKU_NORMAL_V1
    return ad_ if ad_w is not None else (ad_w, ad_grund)   # EW8_HAUSAKKU_NORMAL_V1
def hausakku_normal_status(ha):   # EW8_HAUSAKKU_NORMAL_V1
    # EW8_HAUSAKKU_NORMAL_V1: -> der Status des Laufs fuer Kanal und Mitschnitt. Im Normalzustand (ha['normal'] gesetzt) nennt ein RUECKFALL-Status, was gilt: 'RUECKFALL: <grund> --
    # EW8_HAUSAKKU_NORMAL_V1: Normalzustand: frei' statt '-- eigene Rechnung' (der Grund wird so gekuerzt, dass das Ende in die 300 Zeichen des Kanals passt). Ein SCHATTEN-Status bleibt: er
    # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1: beschreibt die Absicht, nicht den Weg -- dort sagt es das Feld normal. Sonst (kein Normalzustand) unveraendert. Wirft nie.
    try:   # EW8_HAUSAKKU_NORMAL_V1
        s_, n_ = ha.get('status'), ha.get('normal')   # EW8_HAUSAKKU_NORMAL_V1
        if n_ and isinstance(s_, str) and s_.startswith('RUECKFALL: ') and s_.endswith(' -- eigene Rechnung'):   # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1
            return s_[:-len(' -- eigene Rechnung')][:max(60, 296 - len(str(n_)))] + ' -- ' + str(n_)   # EW8_HAUSAKKU_NORMAL_V1
        return s_   # EW8_HAUSAKKU_NORMAL_V1
    except Exception:   # EW8_HAUSAKKU_NORMAL_V1
        return ha.get('status') if isinstance(ha, dict) else None   # EW8_HAUSAKKU_NORMAL_V1
def hausakku_kanal_normal(th_, ha, d_):   # EW8_HAUSAKKU_NORMAL_V1
    # EW8_HAUSAKKU_NORMAL_V1: -> ha['kanal']. Im Normalzustand bekommt der eben geschriebene Kanal das Feld normal (basis.treiber_hausakku.kanal_schreiben kennt es nicht und bleibt
    # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1: unveraendert): lesen, ergaenzen, atomar zurueck (basis.treiber.atomar, derselbe Zeitstempel). Ausserhalb des Normalzustands oder nach einem
    # EW8_HAUSAKKU_NORMAL_V1: Kanal-Fehler nichts (das Feld fehlt dann = None). Scheitert das Ergaenzen, steht der Grund in ha['kanal'] (Mitschnitt); der Kanal selbst bleibt gueltig. Wirft nie.
    try:   # EW8_HAUSAKKU_NORMAL_V1
        if not (ha.get('normal') and ha.get('kanal') == 'ok'):   # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1
            return ha.get('kanal')   # EW8_HAUSAKKU_NORMAL_V1
        p_ = os.path.join(d_, 'kanal.json')   # EW8_HAUSAKKU_NORMAL_V1
        k_, g_ = th_.T.json_lesen(p_)   # EW8_HAUSAKKU_NORMAL_V1
        if not isinstance(k_, dict):   # EW8_HAUSAKKU_NORMAL_V1
            return ('Feld normal fehlt: Kanal nicht lesbar (%s)' % g_)[:120]   # EW8_HAUSAKKU_NORMAL_V1
        k_['normal'] = str(ha['normal'])   # EW8_HAUSAKKU_NORMAL_V1
        th_.T.atomar(p_, k_)   # EW8_HAUSAKKU_NORMAL_V1
        return ha.get('kanal')   # EW8_HAUSAKKU_NORMAL_V1
    except Exception as ex_:   # EW8_HAUSAKKU_NORMAL_V1
        return ('Feld normal fehlt: %s: %s' % (type(ex_).__name__, ex_))[:120]   # EW8_HAUSAKKU_NORMAL_V1
def hausakku_selftest():   # ABSICHT_HAUSAKKU_V1
    # ABSICHT_HAUSAKKU_V1: die neue Quelle je Lage -- nur in Wegwerf-Ordnern, nie ~/treiber
    print('== SELFTEST Hausakku aus der Absicht (ABSICHT_HAUSAKKU_V1) ==')   # ABSICHT_HAUSAKKU_V1
    ok_ = [True]   # ABSICHT_HAUSAKKU_V1
    def chk(n, c):   # ABSICHT_HAUSAKKU_V1
        print('  [%s] %s' % ('ok' if c else 'FEHLER', n)); ok_[0] = ok_[0] and bool(c)   # ABSICHT_HAUSAKKU_V1
    import tempfile as _tf, shutil as _sh, io as _io, contextlib as _cl   # ABSICHT_HAUSAKKU_V1
    _d = _tf.mkdtemp(prefix='byd_ha_')   # ABSICHT_HAUSAKKU_V1
    from basis import treiber_hausakku as _th   # ABSICHT_HAUSAKKU_V1
    _f0 = _th.attribute_aus_absicht   # ABSICHT_HAUSAKKU_V1
    try:   # ABSICHT_HAUSAKKU_V1
        _pu = _io.StringIO()   # ABSICHT_HAUSAKKU_V1
        with _cl.redirect_stdout(_pu):   # ABSICHT_HAUSAKKU_V1
            _r = _th.selbsttest()   # ABSICHT_HAUSAKKU_V1
        chk('basis/treiber_hausakku.py Selbsttest: %s' % (_pu.getvalue().strip().splitlines() or ['-'])[-1], _r)   # ABSICHT_HAUSAKKU_V1
        _ab = _th.ab_hausakku_laden()   # ABSICHT_HAUSAKKU_V1
        _t = dt.datetime(2026, 11, 18, 18, 7, 30, tzinfo=LOKAL)   # ABSICHT_HAUSAKKU_V1
        _jq = _t.replace(minute=0, second=0, microsecond=0)   # ABSICHT_HAUSAKKU_V1
        _sw = {'name': 'hausakku', 'platz': 'hausakku', 'steller': 'eigen', 'normal': {'wort': 'frei', 'zusatz': {}}, 'schutz': []}   # ABSICHT_HAUSAKKU_V1
        _abp, _od = os.path.join(_d, 'absicht.json'), os.path.join(_d, 'treiber', 'hausakku')   # ABSICHT_HAUSAKKU_V1
        _kj, _mk = os.path.join(_od, 'kanal.json'), os.path.join(_od, 'SCHARF_OK')   # ABSICHT_HAUSAKKU_V1
        def _va(zl, **kw):   # ABSICHT_HAUSAKKU_V1
            zv = [dict({'t': (_jq + dt.timedelta(minutes=15 * i)).isoformat(timespec='minutes'), 'drossel_grund': 'D%d' % i, 'grenze_grund': 'G%d' % i}, **x)   # ABSICHT_HAUSAKKU_V1
                  for i, x in enumerate(zl)]   # ABSICHT_HAUSAKKU_V1
            v = {'version': 'VERTEILER_V130', 'status': 'OK', 'stand': (_t - dt.timedelta(minutes=3)).isoformat(timespec='seconds'), 'z4b_viertel_status': 'OK',   # ABSICHT_HAUSAKKU_V1
                 'z4b_viertel': zv, 'auto_frei': {'auto_version': 'AUTO_FREI_V1', 'auto_fehler': 'OK', 'auto_frei_kwh': 2.5, 'auto_hart_pct': 20.0,   # ABSICHT_HAUSAKKU_V1
                                                  'stand': (_t - dt.timedelta(minutes=2)).isoformat(timespec='seconds'), 'soc_byd': 46}}   # ABSICHT_HAUSAKKU_V1
            v.update(kw)   # ABSICHT_HAUSAKKU_V1
            return v   # ABSICHT_HAUSAKKU_V1
        def _leg(v, **kw):   # ABSICHT_HAUSAKKU_V1
            a_ = _th.absicht_aus_attr(v, _ab, **kw)   # ABSICHT_HAUSAKKU_V1
            if kw.get('wort0'):   # ABSICHT_HAUSAKKU_V1
                a_['stellwege']['hausakku']['zeilen'][0]['wort'] = kw['wort0']   # ABSICHT_HAUSAKKU_V1
            with open(_abp, 'w') as f_:   # ABSICHT_HAUSAKKU_V1
                json.dump(a_, f_)   # ABSICHT_HAUSAKKU_V1
        def _lauf(v_s, scharf, sw=_sw, soc=45.0):   # ABSICHT_HAUSAKKU_V1
            ha = hausakku_quelle(v_s, _t, scharf, _od, _abp, sw)   # ABSICHT_HAUSAKKU_V1
            vt = hausakku_wunsch(ha, _t)   # ABSICHT_HAUSAKKU_V1
            af = hausakku_auto_frei(ha, (v_s or {}).get('auto_frei'))   # ABSICHT_HAUSAKKU_V1
            auto_deckel.rest = None   # ABSICHT_HAUSAKKU_V1
            ad = auto_deckel(af, _t, soc, 19.68, 0.866, 20, dauer_min=10.0)   # ABSICHT_HAUSAKKU_V1
            r_ = auto_deckel.rest   # ABSICHT_HAUSAKKU_V1
            hausakku_ad(ha, ad, _t, soc, 19.68, 0.866, 20, 10.0)   # ABSICHT_HAUSAKKU_V1
            ha['rest_gleich'] = auto_deckel.rest == r_   # ABSICHT_HAUSAKKU_V1
            hausakku_kanal(ha, _od)   # ABSICHT_HAUSAKKU_V1
            return ha, vt, af, ad   # ABSICHT_HAUSAKKU_V1
        def _kanal():   # ABSICHT_HAUSAKKU_V1
            return json.load(open(_kj))['status'] if os.path.exists(_kj) else None   # ABSICHT_HAUSAKKU_V1
        A = _va([{'drossel_w': 1500.0, 'grenze_w': 800.0}, {'drossel_w': None, 'grenze_w': 0.0}, {'drossel_w': None, 'grenze_w': None}])   # ABSICHT_HAUSAKKU_V1
        _vs, _as = verteiler_wunsch(A, _t), auto_deckel(A['auto_frei'], _t, 45.0, 19.68, 0.866, 20, dauer_min=10.0)   # ABSICHT_HAUSAKKU_V1
        _leg(A)   # ABSICHT_HAUSAKKU_V1
        ha, vt, af, ad = _lauf(A, True)   # ABSICHT_HAUSAKKU_V1
        chk('HA ohne Marker, scharf -> Sensor (%s), Kanal SCHATTEN gleich' % ha['status'][:60], ha['weg'] == 'sensor' and vt == _vs and ad == _as   # ABSICHT_HAUSAKKU_V1
            and ha['status'].startswith('SCHATTEN: Absicht Drossel 1500 W, Grenze 800 W, Netzladen -, Auto ') and ha['status'].endswith(', gleich (Marker fehlt)')   # ABSICHT_HAUSAKKU_V1
            and _kanal() == ha['status'] and ha['kanal'] == 'ok')   # ABSICHT_HAUSAKKU_V1
        os.makedirs(_od, exist_ok=True); open(_mk, 'w').close()   # ABSICHT_HAUSAKKU_V1
        ha, vt, af, ad = _lauf(A, True)   # ABSICHT_HAUSAKKU_V1
        chk('HA Marker, scharf, Steller eigen -> Absicht: Wunsch und Grund wie der Sensor (%s)' % ha['status'][:50], ha['weg'] == 'absicht' and vt == _vs   # ABSICHT_HAUSAKKU_V1
            and vt[0] is not None and ha['status'].startswith('OK: Hausakku aus der Absicht (Drossel 1500 W') and ha['status'].endswith(', gleich)') and _kanal() == ha['status'])   # ABSICHT_HAUSAKKU_V1
        chk('HA Auto-Felder: auto_frei aus der Absicht = Attribut, Auto-Deckel gleich, auto_deckel.rest bleibt (%s)' % (ad[1][:40],), af == A['auto_frei']   # ABSICHT_HAUSAKKU_V1
            and ad == _as and ad[0] is not None and ha['rest_gleich'] and ha['ad_s'] == ad)   # ABSICHT_HAUSAKKU_V1
        chk('HA Mitschnitt: ausgang.hausakku {status, weg, marker, kanal, gleich, normal} (guter Wunsch: normal None)', hausakku_mm(ha) == {'status': ha['status'], 'weg': 'absicht', 'marker': True,   # ABSICHT_HAUSAKKU_V1 EW8_ABBAU_V1
            'kanal': 'ok', 'gleich': True, 'normal': None})   # ABSICHT_HAUSAKKU_V1 EW8_ABBAU_V1
        os.remove(_kj)   # ABSICHT_HAUSAKKU_V1
        ha, vt, af, ad = _lauf(A, False)   # ABSICHT_HAUSAKKU_V1
        chk('HA Marker, Aufruf nicht scharf -> Sensor, kein Kanal', ha['weg'] == 'sensor' and vt == _vs and 'Aufruf nicht scharf' in ha['status'] and _kanal() is None   # ABSICHT_HAUSAKKU_V1
            and ha.get('kanal') is None)   # ABSICHT_HAUSAKKU_V1
        ha, vt, af, ad = _lauf(A, True, dict(_sw, steller='niemand'))   # ABSICHT_HAUSAKKU_V1
        chk('HA Marker, Steller niemand -> Sensor, SCHATTEN (Steller niemand)', ha['weg'] == 'sensor' and vt == _vs and ha['status'].endswith('(Steller niemand)'))   # ABSICHT_HAUSAKKU_V1
        for name, kw, praefix in (('Absicht 40 min alt', dict(stand=(_t - dt.timedelta(minutes=40)).isoformat()), 'Absicht: Absicht alt (40 min'),   # ABSICHT_HAUSAKKU_V1
                                  ('Absicht 10 min Zukunft', dict(stand=(_t + dt.timedelta(minutes=10)).isoformat()), 'Absicht: Absicht-Zeitstempel 10 min in der Zukunft'),   # ABSICHT_HAUSAKKU_V1
                                  ('Absicht FEHLER', dict(status='FEHLER: kein Plan -- x'), 'Absicht: Absicht meldet FEHLER'),   # ABSICHT_HAUSAKKU_V1
                                  ('plan_status nicht OK', dict(plan_status='FEHLER: 3 Regelverletzungen'), 'Absicht: Plan der Absicht meldet FEHLER'),   # ABSICHT_HAUSAKKU_V1
                                  ('ohne Stellweg', dict(ohne_sw=True), 'Absicht: fehlt: Stellweg hausakku'),   # ABSICHT_HAUSAKKU_V1
                                  ('Wort falsch', dict(wort0='halten'), "Absicht: Zeile 1 von 3: Wort 'halten'")):   # ABSICHT_HAUSAKKU_V1
            _leg(A, **kw)   # ABSICHT_HAUSAKKU_V1
            ha, vt, af, ad = _lauf(A, True)   # ABSICHT_HAUSAKKU_V1
            chk('HA Marker, %s -> kein Wunsch, Grund %r, Auto-Deckel ohne Freigabe, RUECKFALL' % (name, vt[1][:44]), vt[0] is None and vt[1].startswith(praefix)   # ABSICHT_HAUSAKKU_V1
                and af is None and ad[0] is None and ha['status'] == 'RUECKFALL: %s -- eigene Rechnung' % vt[1][:200] and _kanal() == ha['status'])   # ABSICHT_HAUSAKKU_V1
        _leg(A)   # ABSICHT_HAUSAKKU_V1
        ha, vt, af, ad = _lauf(None, True)   # ABSICHT_HAUSAKKU_V1
        chk('HA Marker, HA kennt sensor.verteiler nicht, Datei frisch -> Wunsch aus der Absicht, ANDERS', vt == _vs and ha['status'].startswith('OK: ')   # ABSICHT_HAUSAKKU_V1
            and ha['status'].endswith('Sensor -, ANDERS)'))   # ABSICHT_HAUSAKKU_V1
        B = _va([{'drossel_w': 1500.0, 'grenze_w': 900.0}, {'drossel_w': None, 'grenze_w': 0.0}, {'drossel_w': None, 'grenze_w': None}])   # ABSICHT_HAUSAKKU_V1
        _leg(B); os.remove(_mk)   # ABSICHT_HAUSAKKU_V1
        ha, vt, af, ad = _lauf(A, True)   # ABSICHT_HAUSAKKU_V1
        chk('HA ohne Marker, Absicht Grenze 900 statt 800 -> Sensor, SCHATTEN ANDERS', vt == _vs and ha['status'].endswith(', ANDERS (Marker fehlt)') and not ha['gleich'])   # ABSICHT_HAUSAKKU_V1
        open(_mk, 'w').close()   # ABSICHT_HAUSAKKU_V1
        N = _va([{'drossel_w': None, 'grenze_w': None, 'netzladen_w': 3000.0, 'netzladen_grund': 'billig'}] * 3 + [{'drossel_w': None, 'grenze_w': None}])   # ABSICHT_HAUSAKKU_V1
        _leg(N)   # ABSICHT_HAUSAKKU_V1
        ha, vt, af, ad = _lauf(N, True)   # ABSICHT_HAUSAKKU_V1
        chk('HA Marker, Netzladen-Folge 3 Viertel -> netzladen_bis 18:45 wie der Sensor', vt == verteiler_wunsch(N, _t) and vt[0]['netzladen_w'] == 3000.0   # ABSICHT_HAUSAKKU_V1
            and vt[0]['netzladen_bis'] == _jq + dt.timedelta(minutes=45) and ha['gleich'])   # ABSICHT_HAUSAKKU_V1
        def _wirft(*a_, **k_):   # ABSICHT_HAUSAKKU_V1
            raise RuntimeError('gestellt')   # ABSICHT_HAUSAKKU_V1
        _th.attribute_aus_absicht = _wirft   # ABSICHT_HAUSAKKU_V1
        ha, vt, af, ad = _lauf(A, True)   # ABSICHT_HAUSAKKU_V1
        chk('HA Marker, neuer Weg wirft -> kein Wunsch, Rueckfall (%s)' % vt[1][:50], vt[0] is None and vt[1].startswith('Absicht: Fehler im Hausakku-Weg (RuntimeError')   # ABSICHT_HAUSAKKU_V1
            and af is None and ha['status'].startswith('RUECKFALL: Absicht: Fehler'))   # ABSICHT_HAUSAKKU_V1
        os.remove(_mk)   # ABSICHT_HAUSAKKU_V1
        ha, vt, af, ad = _lauf(A, True)   # ABSICHT_HAUSAKKU_V1
        chk('HA ohne Marker, neuer Weg wirft -> Sensor', vt == _vs and ha['weg'] == 'sensor' and 'Fehler im Hausakku-Weg' in ha['status'])   # ABSICHT_HAUSAKKU_V1
        _th.attribute_aus_absicht = _f0   # ABSICHT_HAUSAKKU_V1
        ha['status'] = 'OK: x'   # ABSICHT_HAUSAKKU_V1
        _h2 = dict(ha); hausakku_kanal(_h2, os.path.join(_kj, 'x'))   # ABSICHT_HAUSAKKU_V1
        chk('HA Kanal unschreibbar -> wirft nicht (%s)' % str(_h2.get('kanal'))[:40], bool(_h2.get('kanal')) and _h2.get('kanal') != 'ok')   # ABSICHT_HAUSAKKU_V1
        chk('HA kaputter Zustand wirft nie', hausakku_auto_frei(None, 'x') == 'x' and hausakku_ad({}, None, _t, 1, 1, 1, 20, None) is None   # ABSICHT_HAUSAKKU_V1
            and hausakku_kanal(None) is None and hausakku_mm(None) is None)   # ABSICHT_HAUSAKKU_V1
    finally:   # ABSICHT_HAUSAKKU_V1
        _th.attribute_aus_absicht = _f0   # ABSICHT_HAUSAKKU_V1
        _sh.rmtree(_d, ignore_errors=True)   # ABSICHT_HAUSAKKU_V1
    print('SELFTEST Hausakku %s' % ('BESTANDEN' if ok_[0] else 'FEHLGESCHLAGEN'))   # ABSICHT_HAUSAKKU_V1
    return ok_[0]   # ABSICHT_HAUSAKKU_V1
def ew8_selftest():   # EW8_HAUSAKKU_NORMAL_V1
    # EW8_HAUSAKKU_NORMAL_V1: ohne guten Plan der Normalzustand des Katalogs, nie die eigene Rueckfall-Rechnung -- der Katalog wird gereicht bzw. basis_anlage.stellweg umgelenkt (und zurueck); nur Wegwerf-Ordner
    print('== SELFTEST EW8 Hausakku Normalzustand (EW8_HAUSAKKU_NORMAL_V1) ==')   # EW8_HAUSAKKU_NORMAL_V1
    ok_ = [True]   # EW8_HAUSAKKU_NORMAL_V1
    def chk(n, c):   # EW8_HAUSAKKU_NORMAL_V1
        print('  [%s] EW8: %s' % ('ok' if c else 'FEHLER', n)); ok_[0] = ok_[0] and bool(c)   # EW8_HAUSAKKU_NORMAL_V1
    import tempfile as _tf, shutil as _sh   # EW8_HAUSAKKU_NORMAL_V1
    from basis import treiber_hausakku as _th   # EW8_HAUSAKKU_NORMAL_V1
    _f0 = basis_anlage.stellweg   # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1
    _d = _tf.mkdtemp(prefix='byd_ew8_')   # EW8_HAUSAKKU_NORMAL_V1
    _sw = {'name': 'hausakku', 'platz': 'hausakku', 'steller': 'eigen', 'normal': {'wort': 'frei', 'zusatz': {}}, 'schutz': []}   # EW8_HAUSAKKU_NORMAL_V1
    _G = 'Absicht: Absicht alt (40 min, Grenze 30)'   # EW8_HAUSAKKU_NORMAL_V1
    _RF = 'scharf-rueckfall: ' + _G   # EW8_HAUSAKKU_NORMAL_V1
    _NB = HA_NORMAL_TEXT + ' (kein guter Plan)'   # EW8_HAUSAKKU_NORMAL_V1
    try:   # EW8_HAUSAKKU_NORMAL_V1
        chk('Katalog frei ohne Zusatz -> kein Hinweis; der Text %r' % HA_NORMAL_TEXT, hausakku_normal(_sw) is None and hausakku_normal(dict(_sw, normal={'wort': 'frei'})) is None)   # EW8_HAUSAKKU_NORMAL_V1
        for _nn, _ng in (('fehlt', dict((k_, v_) for k_, v_ in _sw.items() if k_ != 'normal')), ('kein Objekt', dict(_sw, normal='frei')), ('Wort keine Zeichenkette', dict(_sw, normal={'wort': 1, 'zusatz': {}})),   # EW8_HAUSAKKU_NORMAL_V1
                         ('Zusatz kein Objekt', dict(_sw, normal={'wort': 'frei', 'zusatz': 5})), ('Stellweg kein Objekt', 'x'), ('Name falsch', dict(_sw, name='ladeziel')), ('Steller unbekannt', dict(_sw, steller='wer'))):   # EW8_HAUSAKKU_NORMAL_V1
            _h = hausakku_normal(_ng)   # EW8_HAUSAKKU_NORMAL_V1
            _w = hausakku_normal_wahl(_RF, 'Avoid Discharge', None, 'B', '', None, _ng)   # EW8_HAUSAKKU_NORMAL_V1
            chk('Normalzustand %s -> Grundzustand frei mit Grund %r' % (_nn, str(_h)[:66]), isinstance(_h, str) and _h.startswith('Katalog-Normalzustand nicht lesbar (wer stellt: ') and _h.endswith(') -- Grundzustand frei')   # EW8_HAUSAKKU_NORMAL_V1
                and _w[:2] == ('Discharge Allowed', None) and _w[3] == '%s [%s]' % (HA_NORMAL_TEXT, _h) and _w[2] == '%s [%s] [eigene Rechnung: Avoid Discharge]' % (_NB, _h))   # EW8_HAUSAKKU_NORMAL_V1
        for _wo in ('halten', 'unveraendert', 'laden', ''):   # EW8_HAUSAKKU_NORMAL_V1
            _h = hausakku_normal(dict(_sw, normal={'wort': _wo, 'zusatz': {}}))   # EW8_HAUSAKKU_NORMAL_V1
            _w = hausakku_normal_wahl(_RF, 'Limit Battery Charge', 600.0, 'B', '', None, dict(_sw, normal={'wort': _wo, 'zusatz': {}}))   # EW8_HAUSAKKU_NORMAL_V1
            chk('fremdes Katalog-Wort %r -> Grundzustand frei, nie ein Fenster (%r)' % (_wo, _h), _h == 'Katalog-Normalzustand %r ist nicht frei -- Grundzustand frei' % _wo and _w[:2] == ('Discharge Allowed', None)   # EW8_HAUSAKKU_NORMAL_V1
                and fenster_bauen(_w[0], False, _w[1], dt.datetime(2026, 11, 21, 12, 7, tzinfo=LOKAL), 20) == [])   # EW8_HAUSAKKU_NORMAL_V1
        _h = hausakku_normal(dict(_sw, normal={'wort': 'frei', 'zusatz': {'laden_max_w': 500, 'entladen_max_w': 0}}))   # EW8_HAUSAKKU_NORMAL_V1
        chk('Katalog frei MIT Zusatz -> Grundzustand frei, der Zusatz stellt nichts (%r)' % _h, _h == 'Katalog-Normalzustand frei mit Zusatz (entladen_max_w, laden_max_w) -- Grundzustand frei')   # EW8_HAUSAKKU_NORMAL_V1
        def _swf(n_):   # EW8_HAUSAKKU_NORMAL_V1
            raise KeyError('stellwege k\xe4se [x]')   # EW8_HAUSAKKU_NORMAL_V1
        basis_anlage.stellweg = _swf   # EW8_HAUSAKKU_NORMAL_V1
        _h = hausakku_normal()   # EW8_HAUSAKKU_NORMAL_V1
        chk('Katalog wirft -> Grundzustand frei, wirft nicht, Hinweis ASCII ohne eckige Klammern (%r)' % _h[:60], _h.startswith('Katalog-Normalzustand nicht lesbar (Standort: ') and _h.endswith(' -- Grundzustand frei')   # EW8_HAUSAKKU_NORMAL_V1
            and _h.isascii() and '[' not in _h and ']' not in _h)   # EW8_HAUSAKKU_NORMAL_V1
        basis_anlage.stellweg = lambda n_: dict(_sw, name=n_)   # EW8_HAUSAKKU_NORMAL_V1
        _t = dt.datetime(2026, 11, 21, 12, 7, 30, tzinfo=LOKAL)   # EW8_HAUSAKKU_NORMAL_V1
        for _m, _dr, _zeuge in (('Avoid Discharge', None, ' [eigene Rechnung: Avoid Discharge]'), ('Avoid Discharge', 700.0, ' [eigene Rechnung: Avoid Discharge]'),   # EW8_HAUSAKKU_NORMAL_V1
                                ('Limit Battery Charge', 600.0, ' [eigene Rechnung: Drossel 600 W]'), ('Discharge Allowed', None, '')):   # EW8_HAUSAKKU_NORMAL_V1
            _ha = {}   # EW8_HAUSAKKU_NORMAL_V1
            _w = hausakku_normal_wahl(_RF, _m, _dr, 'Pool (2.0 kWh) reicht nicht', ' [Floor: x] [Pool-Faktor: y]', _ha)   # EW8_HAUSAKKU_NORMAL_V1
            _fe = fenster_bauen(_w[0], False, _w[1], _t, 20)   # EW8_HAUSAKKU_NORMAL_V1
            chk('Weg ohne Wunsch, eigene Rechnung %s/%s -> frei, keine Drossel, leere TOU-Liste, Zeuge %r' % (_m, _dr, _zeuge), _w == ('Discharge Allowed', None, _NB + ' [Floor: x] [Pool-Faktor: y]' + _zeuge, HA_NORMAL_TEXT)   # EW8_HAUSAKKU_NORMAL_V1
                and _ha == {'normal': HA_NORMAL_TEXT} and _fe == [] and wuerde_und_fenster(_w[0], False, _w[1], None, 'Auto-Deckel', _fe, 20)[0] == 'Fenster loeschen / frei (Discharge Allowed)')   # EW8_HAUSAKKU_NORMAL_V1
        _gr = ('Absicht: keine Absicht (Datei fehlt)', 'Absicht: Absicht meldet FEHLER: kein Plan', 'Absicht: Plan der Absicht meldet FEHLER: 3 Regelverletzungen', 'Absicht: Stellweg hausakku meldet AUSFALL',   # EW8_HAUSAKKU_NORMAL_V1
               'Absicht: fehlt: Stellweg hausakku', "Absicht: Zeile 1 von 3: Wort 'halten'", 'Absicht: Fehler im Hausakku-Weg (ImportError: x)', 'kein Wunsch fuer 12:00', 'Verteiler fehlt',   # EW8_HAUSAKKU_NORMAL_V1
               'Verteiler-Status FEHLER: x', 'Plan 40 min alt (Grenze 30)', 'Wuensche: AUSFALL', 'grenze_w 20000 W unplausibel', 'unlesbar (KeyError: stand)')   # EW8_HAUSAKKU_NORMAL_V1
        _r = [hausakku_normal_wahl(verteiler_betrieb(True, None, g_)[1], 'Avoid Discharge', None, 'B') for g_ in _gr]   # EW8_HAUSAKKU_NORMAL_V1
        chk('jeder der %d Gruende ohne Wunsch (Absicht- und Sensor-Weg) -> derselbe Normalzustand' % len(_gr), all(x_ == ('Discharge Allowed', None, _NB + ' [eigene Rechnung: Avoid Discharge]', HA_NORMAL_TEXT) for x_ in _r))   # EW8_HAUSAKKU_NORMAL_V1
        _b = _r[0][2] + ' [Verteiler-Rueckfall: %s]' % _gr[0]   # EW8_HAUSAKKU_NORMAL_V1
        chk('Begruendung: beginnt mit %r, endet auf den Rueckfall-Grund, nie [Verteiler: (Zaehlung eingang.py klasse_byd)' % _NB, _b.startswith(_NB) and _b.endswith(' [Verteiler-Rueckfall: %s]' % _gr[0])   # EW8_HAUSAKKU_NORMAL_V1
            and ' [Verteiler: ' not in _b and _b.count('[Verteiler') == 1)   # EW8_HAUSAKKU_NORMAL_V1
        _fa = fenster_bauen('Discharge Allowed', True, None, _t, 20)   # EW8_HAUSAKKU_NORMAL_V1
        _w = hausakku_normal_wahl(_RF, 'Limit Battery Charge', 600.0, 'B')   # EW8_HAUSAKKU_NORMAL_V1
        _fn = fenster_bauen(_w[0], True, _w[1], _t, 20)   # EW8_HAUSAKKU_NORMAL_V1
        chk('F1 unter dem bufferSoc (Auto-Sperre): genau DISCHARGE_MAX 0, keine Drossel daneben -- wie v1.24 ohne eigene Drossel', _fn == _fa and [(f_['ScheduleType'], f_['Power']) for f_ in _fn] == [('DISCHARGE_MAX', 0)]   # EW8_HAUSAKKU_NORMAL_V1
            and wuerde_und_fenster(_w[0], True, _w[1], None, 'Auto-Deckel', _fn, 20)[0] == 'TOU DISCHARGE_MAX Power=0 (Auto-Sperre F1)')   # EW8_HAUSAKKU_NORMAL_V1
        chk('F1 ueber dem bufferSoc (keine Sperre): frei, leere Liste', fenster_bauen(_w[0], False, _w[1], _t, 20) == [])   # EW8_HAUSAKKU_NORMAL_V1
        _ha = {}   # EW8_HAUSAKKU_NORMAL_V1
        _in = ('Limit Battery Charge', 600.0, 'D - B')   # EW8_HAUSAKKU_NORMAL_V1
        chk('guter Wunsch (scharf): unberuehrt, kein Feld normal', hausakku_normal_wahl('scharf', _in[0], _in[1], _in[2], ' [Floor: x]', _ha) == _in + (None,) and _ha == {})   # EW8_HAUSAKKU_NORMAL_V1
        chk('ohne VERTEILER_OK (schatten): unberuehrt -- die eigene Kette wie v1.24', hausakku_normal_wahl('schatten', 'Avoid Discharge', None, 'B', '', _ha) == ('Avoid Discharge', None, 'B', None) and _ha == {}   # EW8_HAUSAKKU_NORMAL_V1
            and hausakku_normal_wahl(verteiler_betrieb(False, None, 'Verteiler fehlt')[1], _in[0], _in[1], _in[2]) == _in + (None,))   # EW8_HAUSAKKU_NORMAL_V1
        _ad = (7500.0, 'frei 2.50 kWh, seither 0.00 ab, 2.50 kWh auf 20 min')   # EW8_HAUSAKKU_NORMAL_V1
        _r0 = getattr(auto_deckel, 'rest', None)   # EW8_HAUSAKKU_NORMAL_V1
        try:   # EW8_HAUSAKKU_NORMAL_V1
            auto_deckel.rest = 2.5; _ha = {'weg': 'absicht', 'vt_a': (None, 'kein Wunsch fuer 12:00'), 'vt_s': (None, 'Verteiler-Status FEHLER: x'), 'ad_a': _ad, 'ad_s': _ad}   # EW8_HAUSAKKU_NORMAL_V1
            _an = hausakku_normal_ad(_ha, HA_NORMAL_TEXT, _ad[0], _ad[1])   # EW8_HAUSAKKU_NORMAL_V1
            chk('Auto-Budget im Normalzustand (Absicht mit kein Wunsch, frisches auto_frei): keins -> %r, Anzeige-Rest None; beide Wege ohne Wunsch: der Schatten-Vergleich bleibt gleich' % (_an,),   # EW8_HAUSAKKU_NORMAL_V1
                _an == (None, HA_NORMAL_AD_TEXT) and auto_deckel.rest is None and _ha['ad_a'] == _an and _ha['ad_s'] == _an and hausakku_gleich(_ha['ad_a'], _ha['ad_s']))   # EW8_HAUSAKKU_NORMAL_V1
            _ha = {'weg': 'sensor', 'vt_a': ({'drossel_w': None}, 'Plan'), 'vt_s': (None, 'Verteiler-Status FEHLER: x'), 'ad_a': _ad, 'ad_s': _ad}   # EW8_HAUSAKKU_NORMAL_V1
            _an = hausakku_normal_ad(_ha, HA_NORMAL_TEXT, _ad[0], _ad[1])   # EW8_HAUSAKKU_NORMAL_V1
            chk('Auto-Budget im Normalzustand (Sensor-Weg, Status FEHLER): keins; der andere Weg HAT einen Wunsch und behaelt seinen Deckel -> ANDERS bleibt ANDERS', _an == (None, HA_NORMAL_AD_TEXT)   # EW8_HAUSAKKU_NORMAL_V1
                and _ha['ad_s'] == _an and _ha['ad_a'] == _ad and not hausakku_gleich(_ha['ad_a'], _ha['ad_s']))   # EW8_HAUSAKKU_NORMAL_V1
            _fn = fenster_bauen('Discharge Allowed', True, None, _t, 20, None)   # EW8_HAUSAKKU_NORMAL_V1
            chk('ohne Auto-Budget gilt F1: unter dem bufferSoc DISCHARGE_MAX 0 (nie das Deckel-Fenster), darueber frei', [(f_['ScheduleType'], f_['Power']) for f_ in _fn] == [('DISCHARGE_MAX', 0)]   # EW8_HAUSAKKU_NORMAL_V1
                and fenster_bauen('Discharge Allowed', False, None, _t, 20, None) == [] and entlade_kombi('Discharge Allowed', True, None, None, True)[0] is None)   # EW8_HAUSAKKU_NORMAL_V1
            _oh = (None, 'Freigabe ohne AUTO_FREI (Verteiler alt oder weg)'); auto_deckel.rest = None   # EW8_HAUSAKKU_NORMAL_V1
            _ha = {'weg': 'absicht', 'vt_a': (None, 'Absicht: Absicht alt (40 min, Grenze 30)'), 'vt_s': (None, 'kein Wunsch fuer 12:00'), 'ad_a': _oh, 'ad_s': _ad}   # EW8_HAUSAKKU_NORMAL_V1
            chk('Auto-Deckel hatte schon kein Budget (Absicht alt): sein Grund bleibt; der andere Weg ohne Wunsch verliert sein Budget auch -> gleich', hausakku_normal_ad(_ha, HA_NORMAL_TEXT, _oh[0], _oh[1]) == _oh   # EW8_HAUSAKKU_NORMAL_V1
                and _ha['ad_a'] == _oh and _ha['ad_s'] == (None, HA_NORMAL_AD_TEXT) and hausakku_gleich(_ha['ad_a'], _ha['ad_s']))   # EW8_HAUSAKKU_NORMAL_V1
            auto_deckel.rest = 2.5; _ha = {'weg': 'absicht', 'ad_a': _ad, 'ad_s': _ad}   # EW8_HAUSAKKU_NORMAL_V1
            chk('guter Wunsch (kein Normalzustand): Auto-Deckel unberuehrt, Rest bleibt', hausakku_normal_ad(_ha, None, _ad[0], _ad[1]) == _ad and auto_deckel.rest == 2.5 and _ha == {'weg': 'absicht', 'ad_a': _ad, 'ad_s': _ad})   # EW8_HAUSAKKU_NORMAL_V1
            chk('Regel fest (kein Schalter mehr): im Normalzustand verwirft hausakku_normal_ad ein frisches Budget immer, Anzeige-Rest None', 'EW8_HAUSAKKU_NORMAL' not in globals()   # EW8_ABBAU_V1
                and hausakku_normal_ad(dict(_ha), HA_NORMAL_TEXT, _ad[0], _ad[1]) == (None, HA_NORMAL_AD_TEXT) and auto_deckel.rest is None)   # EW8_ABBAU_V1
            chk('Auto-Budget: kaputte Eingaben werfen nie, im Normalzustand bleibt es bei keinem Budget', hausakku_normal_ad(None, HA_NORMAL_TEXT, 1.0, 'x') == (None, HA_NORMAL_AD_TEXT)   # EW8_HAUSAKKU_NORMAL_V1
                and hausakku_normal_ad({'weg': 'absicht', 'vt_s': 5}, HA_NORMAL_TEXT, 1.0, 'x') == (None, HA_NORMAL_AD_TEXT) and hausakku_normal_ad(5, None, 1.0, 'x') == (1.0, 'x') and HA_NORMAL_AD_TEXT.isascii())   # EW8_HAUSAKKU_NORMAL_V1
        finally:   # EW8_HAUSAKKU_NORMAL_V1
            auto_deckel.rest = _r0   # EW8_HAUSAKKU_NORMAL_V1
        chk('kaputte Eingaben werfen nie und bleiben harmlos', hausakku_normal_wahl(None, 'Avoid Discharge', None, 'B') == ('Avoid Discharge', None, 'B', None)   # EW8_HAUSAKKU_NORMAL_V1
            and hausakku_normal_wahl(_RF, 'Limit Battery Charge', 'x', None, None, 5)[:2] == ('Discharge Allowed', None) and hausakku_normal_status(None) is None and hausakku_kanal_normal(None, None, None).startswith('Feld normal fehlt: '))   # EW8_HAUSAKKU_NORMAL_V1
        # Kanal und Mitschnitt: die echte Quelle im Wegwerf-Ordner (Marker, Absicht 40 min alt)   # EW8_HAUSAKKU_NORMAL_V1
        _ab = _th.ab_hausakku_laden()   # EW8_HAUSAKKU_NORMAL_V1
        _jq = _t.replace(minute=0, second=0, microsecond=0)   # EW8_HAUSAKKU_NORMAL_V1
        _abp, _od = os.path.join(_d, 'absicht.json'), os.path.join(_d, 'treiber', 'hausakku')   # EW8_HAUSAKKU_NORMAL_V1
        _kj, _mk = os.path.join(_od, 'kanal.json'), os.path.join(_od, 'SCHARF_OK')   # EW8_HAUSAKKU_NORMAL_V1
        _A = {'version': 'VERTEILER_V133', 'status': 'OK', 'stand': (_t - dt.timedelta(minutes=3)).isoformat(timespec='seconds'), 'z4b_viertel_status': 'OK',   # EW8_HAUSAKKU_NORMAL_V1
              'z4b_viertel': [{'t': (_jq + dt.timedelta(minutes=15 * i_)).isoformat(timespec='minutes'), 'drossel_w': 1500.0, 'grenze_w': 800.0, 'drossel_grund': 'D', 'grenze_grund': 'G'} for i_ in range(3)]}   # EW8_HAUSAKKU_NORMAL_V1
        def _leg(**kw):   # EW8_HAUSAKKU_NORMAL_V1
            with open(_abp, 'w') as f_:   # EW8_HAUSAKKU_NORMAL_V1
                json.dump(_th.absicht_aus_attr(_A, _ab, **kw), f_)   # EW8_HAUSAKKU_NORMAL_V1
        def _lauf(v_s, modus='Avoid Discharge', drossel=None, vok=True, kat=None):   # EW8_HAUSAKKU_NORMAL_V1
            ha = hausakku_quelle(v_s, _t, True, _od, _abp, _sw)   # EW8_HAUSAKKU_NORMAL_V1
            vt = hausakku_wunsch(ha, _t)   # EW8_HAUSAKKU_NORMAL_V1
            w_ = hausakku_normal_wahl(verteiler_betrieb(vok, vt[0], vt[1])[1], modus, drossel, 'B', '', ha, kat)   # EW8_HAUSAKKU_NORMAL_V1
            hausakku_kanal(ha, _od)   # EW8_HAUSAKKU_NORMAL_V1
            return ha, vt, w_, (json.load(open(_kj)) if os.path.exists(_kj) else None)   # EW8_HAUSAKKU_NORMAL_V1
        os.makedirs(_od, exist_ok=True); open(_mk, 'w').close()   # EW8_HAUSAKKU_NORMAL_V1
        _leg(stand=(_t - dt.timedelta(minutes=40)).isoformat())   # EW8_HAUSAKKU_NORMAL_V1
        ha, vt, w_, k_ = _lauf(_A)   # EW8_HAUSAKKU_NORMAL_V1
        chk('Kanal ohne gute Absicht: RUECKFALL: <grund> -- Normalzustand: frei, Feld normal im Kanal (%s)' % str(ha.get('status'))[-40:], vt[0] is None and ha['status'] == 'RUECKFALL: %s -- %s' % (vt[1], HA_NORMAL_TEXT)   # EW8_HAUSAKKU_NORMAL_V1
            and 'eigene Rechnung' not in ha['status'] and k_['status'] == ha['status'] and k_.get('normal') == HA_NORMAL_TEXT and ha['kanal'] == 'ok' and k_.get('fassung') == 'TREIBER_HAUSAKKU_V1')   # EW8_HAUSAKKU_NORMAL_V1
        chk('Mitschnitt: ausgang.hausakku {status, weg, marker, kanal, gleich, normal}', hausakku_mm(ha) == {'status': ha['status'], 'weg': 'absicht', 'marker': True, 'kanal': 'ok', 'gleich': False, 'normal': HA_NORMAL_TEXT})   # EW8_HAUSAKKU_NORMAL_V1
        ha, vt, w_, k_ = _lauf(_A, kat=dict(_sw, normal={'wort': 'halten', 'zusatz': {}}))   # EW8_HAUSAKKU_NORMAL_V1
        chk('Kanal bei gestoertem Katalog: der Grund in eckigen Klammern (%s)' % str(ha.get('status'))[-70:], ha['status'].endswith(" -- Normalzustand: frei [Katalog-Normalzustand 'halten' ist nicht frei -- Grundzustand frei]")   # EW8_HAUSAKKU_NORMAL_V1
            and k_.get('normal') == ha['normal'] == w_[3] and len(ha['status']) <= 300)   # EW8_HAUSAKKU_NORMAL_V1
        _hl = {'status': 'RUECKFALL: %s -- eigene Rechnung' % ('g' * 200), 'normal': HA_NORMAL_TEXT + ' [Katalog-Normalzustand nicht lesbar (%s) -- Grundzustand frei]' % ('x' * 70)}   # EW8_HAUSAKKU_NORMAL_V1
        _sl = hausakku_normal_status(_hl)   # EW8_HAUSAKKU_NORMAL_V1
        chk('langer Grund und langer Hinweis: der Status passt in 300 Zeichen und endet auf den Normalzustand (%d)' % len(_sl), len(_sl) <= 300 and _sl.endswith(' -- ' + _hl['normal']) and _sl.startswith('RUECKFALL: ggg'))   # EW8_HAUSAKKU_NORMAL_V1
        ha, vt, w_, k_ = _lauf(_A, vok=False)   # EW8_HAUSAKKU_NORMAL_V1
        chk('ohne VERTEILER_OK: Kanal nennt weiter die eigene Rechnung, kein Feld normal', ha['status'] == 'RUECKFALL: %s -- eigene Rechnung' % vt[1] and 'normal' not in k_ and hausakku_mm(ha)['normal'] is None and w_[0] == 'Avoid Discharge')   # EW8_HAUSAKKU_NORMAL_V1
        os.remove(_mk)   # EW8_HAUSAKKU_NORMAL_V1
        ha0, vt0, w0_, k0_ = _lauf(None, vok=False)   # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1: der Status ohne Normalzustand (ohne VERTEILER_OK; bis v1.26 mit Schalter aus)
        ha, vt, w_, k_ = _lauf(None)   # EW8_HAUSAKKU_NORMAL_V1
        chk('Sensor-Weg ohne Marker, sensor.verteiler fehlt: Normalzustand; der SCHATTEN-Status bleibt, das Feld normal sagt es (%s)' % vt[1], ha['weg'] == 'sensor' and vt == (None, 'Verteiler fehlt')   # EW8_HAUSAKKU_NORMAL_V1
            and w_ == ('Discharge Allowed', None, _NB + ' [eigene Rechnung: Avoid Discharge]', HA_NORMAL_TEXT) and ha['status'] == ha0['status'] and ha['status'].startswith('SCHATTEN: ')   # EW8_HAUSAKKU_NORMAL_V1
            and k_['status'] == ha['status'] and k_.get('normal') == HA_NORMAL_TEXT and hausakku_mm(ha)['normal'] == HA_NORMAL_TEXT)   # EW8_HAUSAKKU_NORMAL_V1
        open(_mk, 'w').close(); _leg()   # EW8_HAUSAKKU_NORMAL_V1
        ha, vt, w_, k_ = _lauf(_A, 'Limit Battery Charge', 1500.0)   # EW8_HAUSAKKU_NORMAL_V1
        chk('guter Wunsch aus der Absicht: OK-Status, Entscheidung unberuehrt, kein Feld normal im Kanal, im Mitschnitt None', vt[0] is not None and ha['status'].startswith('OK: Hausakku aus der Absicht (')   # EW8_HAUSAKKU_NORMAL_V1
            and w_ == ('Limit Battery Charge', 1500.0, 'B', None) and 'normal' not in k_ and 'normal' not in ha and hausakku_mm(ha)['normal'] is None and sorted(hausakku_mm(ha)) == ['gleich', 'kanal', 'marker', 'normal', 'status', 'weg'])   # EW8_HAUSAKKU_NORMAL_V1
        _leg(stand=(_t - dt.timedelta(minutes=40)).isoformat())   # EW8_HAUSAKKU_NORMAL_V1
        _h2 = hausakku_quelle(_A, _t, True, _od, _abp, _sw); _v2 = hausakku_wunsch(_h2, _t)   # EW8_HAUSAKKU_NORMAL_V1
        hausakku_normal_wahl(verteiler_betrieb(True, _v2[0], _v2[1])[1], 'Avoid Discharge', None, 'B', '', _h2)   # EW8_HAUSAKKU_NORMAL_V1
        hausakku_kanal(_h2, os.path.join(_kj, 'x'))   # EW8_HAUSAKKU_NORMAL_V1
        chk('Kanal unschreibbar im Normalzustand -> wirft nicht (%s)' % str(_h2.get('kanal'))[:40], bool(_h2.get('kanal')) and _h2.get('kanal') != 'ok' and _h2['status'].endswith(' -- ' + HA_NORMAL_TEXT))   # EW8_HAUSAKKU_NORMAL_V1
        _h3 = {'normal': HA_NORMAL_TEXT, 'kanal': 'ok'}   # EW8_HAUSAKKU_NORMAL_V1
        chk('Feld normal: Kanal-Datei fehlt -> Grund statt ok, wirft nicht (%s)' % hausakku_kanal_normal(_th, _h3, os.path.join(_d, 'leer'))[:50], hausakku_kanal_normal(_th, _h3, os.path.join(_d, 'leer')).startswith('Feld normal fehlt: Kanal nicht lesbar ('))   # EW8_HAUSAKKU_NORMAL_V1
        ha, vt, w_, k_ = _lauf(_A)   # EW8_HAUSAKKU_NORMAL_V1 EW8_ABBAU_V1
        chk('Regel fest: Marke und Absicht alt -> Normalzustand, nie die eigene Rechnung; Kanal und Mitschnitt mit Feld normal; ein RUECKFALL im Normalzustand endet nie auf eigene Rechnung',   # EW8_ABBAU_V1
            w_ == ('Discharge Allowed', None, _NB + ' [eigene Rechnung: Avoid Discharge]', HA_NORMAL_TEXT) and ha['status'] == 'RUECKFALL: %s -- %s' % (vt[1], HA_NORMAL_TEXT)   # EW8_ABBAU_V1
            and k_['status'] == ha['status'] and k_.get('normal') == HA_NORMAL_TEXT and sorted(hausakku_mm(ha)) == ['gleich', 'kanal', 'marker', 'normal', 'status', 'weg']   # EW8_ABBAU_V1
            and hausakku_normal_status({'status': 'RUECKFALL: x -- eigene Rechnung', 'normal': HA_NORMAL_TEXT}) == 'RUECKFALL: x -- ' + HA_NORMAL_TEXT)   # EW8_ABBAU_V1
        chk('Regel fest: kein Schalter EW8_HAUSAKKU_NORMAL im Modul, im Mitschnitt fest true unter schalter (MM_FEST); Texte ASCII', 'EW8_HAUSAKKU_NORMAL' not in globals()   # EW8_ABBAU_V1
            and dict(MM_FEST).get('EW8_HAUSAKKU_NORMAL') is True and 'EW8_HAUSAKKU_NORMAL' not in MM_SCHALTER and HA_NORMAL_TEXT.isascii() and _NB.isascii() and len(HA_NORMAL_TEXT) <= 40)   # EW8_ABBAU_V1
        chk('Regel fest: kein Schalter TOTMANN_DYN im Modul, im Mitschnitt fest true unter schalter (MM_FEST), nicht in MM_SCHALTER', 'TOTMANN_DYN' not in globals()   # SCHALTER_FEST_BM_V1
            and dict(MM_FEST).get('TOTMANN_DYN') is True and 'TOTMANN_DYN' not in MM_SCHALTER and dict(MM_FEST).get('EW8_HAUSAKKU_NORMAL') is True)   # SCHALTER_FEST_BM_V1
    except Exception as ex_:   # EW8_HAUSAKKU_NORMAL_V1
        chk('Block EW8 wirft: %s: %s' % (type(ex_).__name__, str(ex_)[:120]), False)   # EW8_HAUSAKKU_NORMAL_V1
    finally:   # EW8_HAUSAKKU_NORMAL_V1
        basis_anlage.stellweg = _f0   # EW8_HAUSAKKU_NORMAL_V1
        _sh.rmtree(_d, ignore_errors=True)   # EW8_HAUSAKKU_NORMAL_V1
    print('SELFTEST EW8 Hausakku %s' % ('BESTANDEN' if ok_[0] else 'FEHLGESCHLAGEN'))   # EW8_HAUSAKKU_NORMAL_V1
    return ok_[0]   # EW8_HAUSAKKU_NORMAL_V1
def selftest():
    basis = dt.datetime(2026, 7, 20, 18, 0, tzinfo=LOKAL)          # ein Montag
    ok = True
    def chk(name, cond):
        nonlocal ok
        print('  [%s] %s' % ('ok' if cond else 'FEHLER', name)); ok = ok and cond
    print('== SELFTEST byd_manager %s ==' % VERSION)
    # --- Pool-Heuristik (aus v0/v0.1 uebernommen) ---
    st_ = [{'t': basis + dt.timedelta(hours=i),
            'pv_w': 0.0, 'last_w': 800.0,
            'preis': [0.20, 0.38, 0.40, 0.36, 0.22][i] if i < 5 else 0.25}
           for i in range(8)]
    m, b, ged, ung = entscheide(st_, 2.0, basis, 1.3)
    chk('billige Stunde bei knappem Pool -> Avoid Discharge', m == 'Avoid Discharge')
    chk('teuerste Stunden gedeckt', any(d['preis'] == 0.40 for d in ged))
    m2, b2, _, _ = entscheide(st_, 8.0, basis, 1.3)
    chk('grosser Pool -> Discharge Allowed', m2 == 'Discharge Allowed')
    st2 = [dict(s, pv_w=5000.0) for s in st_]
    m3, b3, _, _ = entscheide(st2, 2.0, basis, 1.3)
    chk('PV-Ueberschuss-Stunde -> Discharge Allowed', m3 == 'Discharge Allowed')
    reihe_t = [{'pv_w': p * 1000.0, 'last_w': 500.0}
               for p in [1.5, 2.5, 4.5, 5.5, 4.5, 2.5, 1.0, 0.5]]
    w1, i1 = drossel_proportional(60, 80, 19.68, reihe_t, 1.3)
    chk('sonniger Tag -> proportional gedrosselt (300..2000 W)',
        w1 is not None and 300 <= w1 <= 2000)
    w2, i2 = drossel_proportional(60, 80, 19.68, reihe_t[:2], 1.3)
    chk('knappe Prognose -> ungedrosselt (None)', w2 is None and 'ungedrosselt' in i2)
    w3, i3 = drossel_proportional(80, 80, 19.68, reihe_t, 1.3)
    chk('Batterie voll -> keine Drossel', w3 is None and 'voll' in i3)
    reihe_abend = ([{'pv_w': 1500.0, 'last_w': 500.0}] + [{'pv_w': 0.0, 'last_w': 500.0}] * 4
                   + [{'pv_w': 5500.0, 'last_w': 500.0}] * 3)
    w4, i4 = drossel_proportional(60, 80, 19.68, reihe_abend, 1.3)
    chk('Abend-Restfenster klein -> ungedrosselt (morgen zaehlt NICHT)', w4 is None)
    w5, i5 = drossel_proportional(79, 80, 19.68, reihe_t, 1.3)
    chk('Totband: 1 SoC-Schritt Rest -> praktisch voll', w5 is None and 'praktisch voll' in i5)
    # --- GUETE_QUELLE_V1: Marge aus dem Band ---
    fm, im = marge_faktor(0.83, 0.864, 1.3)
    chk('Band 0.83 x eta 0.864 -> f 1.39 (kein Literal)', abs(fm - 1.3945) < 0.001 and 'Band' in im)
    fa, ia = marge_faktor(-1, 0.864, 1.3)
    chk('Band unlesbar -> Ausfallweg byd_ladefaktor, benannt', fa == 1.3 and 'unlesbar' in ia)
    fb, ib = marge_faktor(1.5, 0.864, 1.3)
    chk('Band ausserhalb 0.5..1.2 -> Ausfallweg', fb == 1.3 and 'unlesbar' in ib)
    fc, ic = marge_faktor(0.5, 0.5, 1.3)
    chk('Rand: Band 0.5 x eta 0.5 -> geclampt auf 3.0', fc == 3.0)
    entscheide(st2, 8.0, basis, 1.0); h10 = entscheide.horizont_info[0]
    entscheide(st2, 8.0, basis, 1.3); h13 = entscheide.horizont_info[0]
    chk('f kommt herein: Horizont f=1.0 -> 2 h, f=1.3 -> 3 h', h10 == 1 and h13 == 2)
    # --- NEU v1: Fensterbau + Totmann ---
    f1 = fenster_bauen('Avoid Discharge', False, None, basis, 20)
    chk('Avoid Discharge -> genau 1 Sperr-Fenster', len(f1) == 1)
    chk('Sperre = DISCHARGE_MAX Power=0',
        f1 and f1[0]['ScheduleType'] == 'DISCHARGE_MAX' and f1[0]['Power'] == 0)
    chk('Totmann: Start 18:00, End 18:20 (jetzt+revert)',
        f1 and f1[0]['TimeTable'] == {'Start': '18:00', 'End': '18:20'})
    chk('Totmann: NUR heutiger Wochentag (Mon) aktiv',
        f1 and f1[0]['Weekdays'].get('Mon') is True
        and sum(1 for v in f1[0]['Weekdays'].values() if v) == 1
        and len(f1[0]['Weekdays']) == 7)
    chk('Fenster Active=True', f1 and f1[0]['Active'] is True)
    spaet = basis.replace(hour=23, minute=50)
    f2 = fenster_bauen('Avoid Discharge', False, None, spaet, 20)
    chk('Mitternacht-Clamp: 23:50+20min -> End 23:59',
        f2 and f2[0]['TimeTable']['End'] == '23:59')
    f3 = fenster_bauen('Discharge Allowed', True, 800.0, basis, 20)
    chk('F1-Sperre + Drossel -> 2 Fenster (DISCHARGE_MAX 0 + CHARGE_MAX 800)',
        len(f3) == 2 and f3[0]['ScheduleType'] == 'DISCHARGE_MAX'
        and f3[1]['ScheduleType'] == 'CHARGE_MAX' and f3[1]['Power'] == 800)
    f4 = fenster_bauen('Limit Battery Charge', False, 536.0, basis, 20)
    chk('Limit Battery Charge -> 1 Drossel-Fenster Power=536',
        len(f4) == 1 and f4[0]['ScheduleType'] == 'CHARGE_MAX' and f4[0]['Power'] == 536)
    chk('NORMALBETRIEB -> leere Liste (Fenster loeschen)',
        fenster_bauen('NORMALBETRIEB (Fenster loeschen)', True, 500.0, basis, 20) == [])
    chk('Discharge Allowed ohne Sperre/Drossel -> leere Liste',
        fenster_bauen('Discharge Allowed', False, None, basis, 20) == [])
    chk('clamp_revert: 3->5, 20->20, 240->60, Unsinn->Default',
        clamp_revert(3) == 5 and clamp_revert(20) == 20 and clamp_revert(240) == 60
        and clamp_revert('x') == REVERT_DEFAULT)
    # --- AUTO_DECKEL_V1 ---
    f5 = fenster_bauen('Discharge Allowed', False, None, basis, 20, 4000.0)
    chk('Auto-Deckel -> 1 Fenster DISCHARGE_MAX Power=4000',
        len(f5) == 1 and f5[0]['ScheduleType'] == 'DISCHARGE_MAX' and f5[0]['Power'] == 4000)
    f6 = fenster_bauen('Limit Battery Charge', False, 900.0, basis, 20, 4000.0)
    chk('Deckel + Drossel -> NIE zwei Fenster, der Deckel gewinnt',
        len(f6) == 1 and f6[0]['ScheduleType'] == 'DISCHARGE_MAX' and f6[0]['Power'] == 4000)
    f7 = fenster_bauen('Avoid Discharge', False, None, basis, 20, 4000.0)
    chk('Avoid Discharge schlaegt den Deckel (Power=0)', len(f7) == 1 and f7[0]['Power'] == 0)
    f8 = fenster_bauen('Discharge Allowed', True, 800.0, basis, 20)
    chk('ohne Deckel unveraendert: F1 + Drossel -> 2 Fenster (Altpfad)', len(f8) == 2)
    chk('NORMALBETRIEB schlaegt auch den Deckel',
        fenster_bauen('NORMALBETRIEB (Fenster loeschen)', False, None, basis, 20, 4000.0) == [])
    ea = {'auto_version': 'AUTO_FREI_V1', 'auto_fehler': 'OK', 'auto_frei_kwh': 2.0,
          'stand': (basis - dt.timedelta(minutes=3)).isoformat(), 'soc_byd': 50.0}
    w, g = auto_deckel(ea, basis, 50.0, 19.68, 0.866, 20)
    chk('2,0 kWh frei auf 20 min -> 6000 W', w is not None and abs(w - 6000.0) < 0.5)
    w, g = auto_deckel(ea, basis, 45.0, 19.68, 0.866, 20)
    chk('seither 5 SoC-Punkte abgegeben -> 3444 W',
        w is not None and abs(w - (2.0 - 0.05 * 19.68 * 0.866) * 3000.0) < 0.5)
    w, g = auto_deckel(ea, basis, 30.0, 19.68, 0.866, 20)
    chk('mehr abgegeben als frei war -> 0 W, nie negativ', w == 0.0)
    w, g = auto_deckel(dict(ea, stand=(basis - dt.timedelta(minutes=30)).isoformat()),
                       basis, 50.0, 19.68, 0.866, 20)
    chk('Freigabe 30 min alt -> keine Zahl (F1 wie bisher)', w is None and 'alt' in g)
    w, g = auto_deckel(dict(ea, auto_fehler='AUSNAHME x', auto_frei_kwh=None), basis, 50.0, 19.68, 0.866, 20)
    chk('Rechenfehler im Regler -> keine Zahl', w is None and 'AUSNAHME' in g)
    w, g = auto_deckel({}, basis, 50.0, 19.68, 0.866, 20)
    chk('Regler ohne AUTO_FREI -> keine Zahl', w is None)
    w, g = auto_deckel({'auto_version': 'AUTO_FREI_V1 (Verteiler)', 'auto_fehler': 'OK', 'auto_frei_kwh': 2.0, 'soc_byd': 50.0,
                        'stand': (basis - dt.timedelta(minutes=11)).strftime('%Y-%m-%dT%H:%M%z')[:-2] + ':00'}, basis, 50.0, 19.68, 0.866, 20)
    chk('v1.5: Freigabe im Format des Verteilers (Stand auf die Minute, 11 min alt) -> 6000 W', w is not None and abs(w - 6000.0) < 0.5)
    w, g = auto_deckel(dict(ea, stand='kaputt'), basis, 50.0, 19.68, 0.866, 20)
    chk('unlesbarer Stand -> keine Zahl, kein Absturz', w is None and 'unlesbar' in g)
    # --- DECKEL_DAUER_V1: auf die Restdauer der Ladung, hoechstens auf revert_min
    w, g = auto_deckel(ea, basis, 50.0, 19.68, 0.866, 20, dauer_min=10.0)
    chk('DECKEL_DAUER_V1: 2,0 kWh, Ladung noch 10 min -> 12000 W (auf 10 statt 20 min)', w is not None and abs(w - 12000.0) < 0.5 and 'noch ~10 min' in g)
    w, g = auto_deckel(ea, basis, 50.0, 19.68, 0.866, 20, dauer_min=45.0)
    chk('DECKEL_DAUER_V1: Ladung laenger als das Fenster -> wie bisher 6000 W', w is not None and abs(w - 6000.0) < 0.5 and 'noch' not in g)
    w, g = auto_deckel(ea, basis, 50.0, 19.68, 0.866, 20, dauer_min=0.5)
    chk('DECKEL_DAUER_V1: Sprungwert 0,5 min -> Untergrenze 3 min (40000 W)', w is not None and abs(w - 40000.0) < 0.5)
    w, g = auto_deckel(ea, basis, 45.0, 19.68, 0.866, 20, dauer_min=10.0)
    chk('DECKEL_DAUER_V1: der Abzug gilt auch mit Dauer, rest fuer die Anzeige', w is not None and abs(w - (2.0 - 0.05 * 19.68 * 0.866) * 6000.0) < 0.5
        and abs(auto_deckel.rest - (2.0 - 0.05 * 19.68 * 0.866)) < 1e-9)
    chk('DECKEL_DAUER_V1: Restdauer aus evcc -- Sekunden vor kWh/kW, Unsinn -> None',
        auto_dauer_min(True, 600, 1.8, 11.0) == 10.0 and abs(auto_dauer_min(True, 0, 1.8, 10.8) - 10.0) < 1e-9
        and auto_dauer_min(False, 600, 1.8, 11.0) is None and auto_dauer_min(True, -1, 1.8, 0.0) is None
        and auto_dauer_min(True, None, None, 11.0) is None)
    # --- VIERTEL_BM_V1: dieselbe Zuteilung im Viertelraster ---
    def _vq(stunden):
        return [dict(s, t=s['t'] + dt.timedelta(minutes=15 * k)) for s in stunden for k in range(4)]
    for _pool in (2.0, 8.0):
        _mh = entscheide(st_, _pool, basis, 1.3)[0]
        _mq = entscheide(_vq(st_), _pool, basis, 1.3, 0.25)[0]
        chk('Viertel == Stunde bei stundengleichen Preisen (Pool %.0f -> %s)' % (_pool, _mh), _mh == _mq)
    chk('Viertel: PV-Ueberschuss -> Discharge Allowed',
        entscheide(_vq(st2), 2.0, basis, 1.3, 0.25)[0] == 'Discharge Allowed')
    entscheide(_vq(st2), 8.0, basis, 1.0, 0.25)
    chk('Viertel: Horizont skaliert (f=1.0 -> 8 Viertel = 2 h)', entscheide.horizont_info[0] == 7)
    _sp = [{'t': basis + dt.timedelta(minutes=15 * i), 'pv_w': 0.0, 'last_w': 800.0,
            'preis': [0.20, 0.45, 0.45, 0.45][i] if i < 4 else 0.25} for i in range(8)]
    _sh = [{'t': basis, 'pv_w': 0.0, 'last_w': 800.0, 'preis': 0.3875},
           {'t': basis + dt.timedelta(hours=1), 'pv_w': 0.0, 'last_w': 800.0, 'preis': 0.25}]
    chk('Sprung in der Stunde: das Stundenmittel gibt 18:00 frei',
        entscheide(_sh, 0.5, basis, 1.3)[0] == 'Discharge Allowed')
    chk('Sprung in der Stunde: das Viertel haelt 18:00 fuer 18:15-18:45',
        entscheide(_sp, 0.5, basis, 1.3, 0.25)[0] == 'Avoid Discharge')
    _pl = {'viertel_status': 'OK 192/192 Viertel mit Preis (viertel)', 'preis_aufloesung': 'viertel',
           'viertel': [{'t': (basis + dt.timedelta(minutes=15 * i)).isoformat(), 'pv_w': 0,
                        'last_w': 500, 'preis': 0.3} for i in range(192)]}
    _z, _j, _g = viertel_reihe(_pl, basis + dt.timedelta(minutes=37))
    chk('viertel_reihe: ab dem laufenden Viertel 18:30, 96 Zeilen',
        _g is None and len(_z) == 96 and _j == basis + dt.timedelta(minutes=30) and _z[0]['t'] == _j)
    _z, _j, _g = viertel_reihe(dict(_pl, preis_aufloesung='stunde (Viertel abgelehnt)'), basis)
    chk('viertel_reihe: keine Viertelpreise -> leer, mit Grund', _z == [] and 'kein Viertelplan' in _g)
    _z, _j, _g = viertel_reihe(dict(_pl, viertel_status='ABWEICHUNG Stunde 21.14'), basis)
    chk('viertel_reihe: Invariante verletzt -> leer, mit Grund', _z == [] and 'ABWEICHUNG' in _g)
    _z, _j, _g = viertel_reihe(_pl, basis - dt.timedelta(hours=1))
    chk('viertel_reihe: Plan passt nicht zur Uhr -> leer, mit Grund', _z == [] and 'passt nicht' in _g)
    # --- ENTLADE_BM_V1
    _jt = basis + dt.timedelta(minutes=2)                        # 18:02, laufendes Viertel 18:00
    chk('Kombi: Schatten laesst den Auto-Deckel wie er ist',
        entlade_kombi('Discharge Allowed', False, None, 200.0, False) == (None, 'schatten', 'Auto-Deckel'))
    chk('Kombi: scharf, Discharge Allowed -> Regler-Grenze',
        entlade_kombi('Discharge Allowed', False, None, 200.0, True) == (200.0, 'scharf', 'Entlade-Regler'))
    chk('Kombi: Avoid Discharge ist strenger und gewinnt',
        entlade_kombi('Avoid Discharge', False, None, 200.0, True)[0] is None)
    chk('Kombi: Auto-Sperre gewinnt', entlade_kombi('Discharge Allowed', True, None, 200.0, True)[0] is None)
    chk('Kombi: mit Auto-Deckel gilt die kleinere Leistung',
        entlade_kombi('Discharge Allowed', False, 150.0, 200.0, True)[0] == 150.0
        and entlade_kombi('Discharge Allowed', False, 900.0, 200.0, True)[0] == 200.0)
    chk('Kombi: die Regler-Grenze wird DISCHARGE_MAX mit genau dieser Leistung',
        fenster_bauen('Discharge Allowed', False, None, _jt, 20,
                      entlade_kombi('Discharge Allowed', False, None, 200.0, True)[0])
        == [_fenster('DISCHARGE_MAX', 200.0, _jt, 20)])
    # --- /ENTLADE_BM_V1
    # --- /VIERTEL_BM_V1
    # --- HAUS_FLOOR_BM_V1 ---
    _fa = {'gen24_min_gelesen': 5.0, 'notstrom_gelesen': 5.0}
    chk('Haus-Floor: ohne HAUS5_OK bleibt floor_effektiv', haus_floor(10.0, _fa, False)[0] == 10.0)
    chk('Haus-Floor: mit HAUS5_OK die harte Grenze 5', haus_floor(10.0, _fa, True)[0] == 5.0)
    chk('Haus-Floor: Notstrom 8 hebt die Grenze', haus_floor(35.0, dict(_fa, notstrom_gelesen=8.0), True)[0] == 8.0)
    chk('Haus-Floor: Attribut fehlt -> floor_effektiv', haus_floor(10.0, {'gen24_min_gelesen': 5.0}, True)[0] == 10.0)
    chk('Haus-Floor: harte Grenze ueber floor_effektiv -> floor_effektiv', haus_floor(10.0, dict(_fa, notstrom_gelesen=20.0), True)[0] == 10.0)
    _nacht = [{'t': basis + dt.timedelta(minutes=15 * i), 'pv_w': 0.0, 'last_w': 400.0, 'preis': 0.40} for i in range(8)]
    _pool = lambda soc, fl: max(0.0, min(soc - fl, 70.0 - fl)) / 100.0 * 19.68 * 0.866
    chk('Haus-Floor: SoC 8 % -- mit floor_effektiv 10 haelt er (Avoid), mit 5 gibt er (Discharge Allowed)',
        entscheide(_nacht, _pool(8.0, 10.0), basis, 1.3, 0.25)[0] == 'Avoid Discharge'
        and entscheide(_nacht, _pool(8.0, 5.0), basis, 1.3, 0.25)[0] == 'Discharge Allowed')
    # --- /HAUS_FLOOR_BM_V1
    # --- FLOOR_KENNWERT_BM_V1 (v1.23) ---
    _ov0, _fo0 = basis_anlage.ohne_vorlage, basis_anlage.floor_ohne_vorlage
    try:
        basis_anlage.floor_ohne_vorlage = lambda: (25.0, 'Angabe des Standorts')
        basis_anlage.ohne_vorlage = lambda: ['akku.floor_effektiv']
        chk('Floor ohne Vorlage: genannt und nicht in HA -> der Wert aus basis.anlage', floor_ohne_vorlage_bm({}, 'sensor.fl') == (25.0, 'Angabe des Standorts'))
        chk('Floor ohne Vorlage: genannt, aber in HA da (auch tot) -> None (wie v1.22)', floor_ohne_vorlage_bm({'sensor.fl': {'state': 'unavailable'}}, 'sensor.fl') is None)
        basis_anlage.ohne_vorlage = lambda: []
        chk('Floor ohne Vorlage: nicht genannt -> None (wie v1.22)', floor_ohne_vorlage_bm({}, 'sensor.fl') is None)
        def _ovk():
            raise ValueError('kaputt')
        basis_anlage.ohne_vorlage = _ovk
        chk('Floor ohne Vorlage: kaputter Eintrag -> None (nie fehlt)', floor_ohne_vorlage_bm({}, 'sensor.fl') is None)
    finally:
        basis_anlage.ohne_vorlage, basis_anlage.floor_ohne_vorlage = _ov0, _fo0
    chk('Floor ohne Vorlage: Vorgabe in basis.anlage 15 %', basis_anlage.FLOOR_VORGABE_PCT == 15.0)
    # --- /FLOOR_KENNWERT_BM_V1
    # --- Z4B_LESER_V1: Wuensche des Verteilers je Viertel ---
    _jv = basis + dt.timedelta(minutes=2)                        # 18:02, laufendes Viertel 18:00; der Verteiler rechnete 17:51
    _vl = [{'t': (basis + dt.timedelta(minutes=15 * k - 15)).isoformat(timespec='minutes'),
            'drossel_w': [None, 900.0, 600.0, None][k], 'grenze_w': [None, None, 0.0, 1200.0][k],
            'drossel_grund': 'Laden proportional k%d' % k, 'grenze_grund': 'frei k%d' % k} for k in range(4)]
    _va = {'version': 'VERTEILER_V22', 'status': 'OK \u00b7 Horizont: 2/2 Viertel gehalten',
           'stand': (basis - dt.timedelta(minutes=9)).isoformat(timespec='minutes'), 'z4b_viertel_status': 'OK', 'z4b_viertel': _vl}
    _w, _g = verteiler_wunsch(_va, _jv)
    chk('Verteiler: 18:02 nimmt den Eintrag 18:00 (k=1 des Plans von 17:51) -> Drossel 900, Grenze frei',
        _w is not None and _w['drossel_w'] == 900.0 and _w['grenze_w'] is None and _w['drossel_grund'] == 'Laden proportional k1')
    _w, _g = verteiler_wunsch(_va, _jv + dt.timedelta(minutes=15))
    chk('Verteiler: 18:17 (Lauf 18:06 fehlt) -> Eintrag 18:15 aus dem Plan von 17:51: Drossel 600, Grenze 0 W',
        _w is not None and _w['drossel_w'] == 600.0 and _w['grenze_w'] == 0.0)
    _w, _g = verteiler_wunsch(_va, basis + dt.timedelta(minutes=22))
    chk('Verteiler: Plan 31 min alt -> Rueckfall mit Grund', _w is None and 'min alt' in _g)
    chk('Verteiler: Status FEHLER -> Rueckfall', verteiler_wunsch(dict(_va, status='FEHLER: x'), _jv)[0] is None)
    chk('Verteiler: Wuensche FEHLER -> Rueckfall', verteiler_wunsch(dict(_va, z4b_viertel_status='FEHLER: y'), _jv)[0] is None)
    _w, _g = verteiler_wunsch(dict(_va, stand=(basis + dt.timedelta(minutes=50)).isoformat(timespec='minutes')), basis + dt.timedelta(minutes=62))
    chk('Verteiler: kein Eintrag fuer das laufende Viertel -> Rueckfall mit Grund', _w is None and 'kein Wunsch fuer 19:00' in _g)
    chk('Verteiler: V21 ohne Wuensche -> Rueckfall',
        verteiler_wunsch(dict(_va, version='VERTEILER_V21', z4b_viertel_status=None, z4b_viertel=None), _jv)[0] is None)
    _vx = [dict(x, drossel_w=12000.0) if x['t'][11:16] == '18:00' else x for x in _vl]
    chk('Verteiler: Drossel 12000 W unplausibel -> Rueckfall', verteiler_wunsch(dict(_va, z4b_viertel=_vx), _jv)[0] is None)
    chk('Verteiler: fehlt / fremde Version / kaputter Stand -> Rueckfall, kein Absturz',
        verteiler_wunsch(None, _jv)[0] is None and verteiler_wunsch(dict(_va, version='ETWAS'), _jv)[0] is None
        and 'unlesbar' in verteiler_wunsch(dict(_va, stand='kaputt'), _jv)[1])
    chk('Verteiler: ohne VERTEILER_OK Schatten, ohne Wunsch Rueckfall, sonst scharf',
        verteiler_betrieb(False, {'x': 1}, 'g') == (False, 'schatten') and verteiler_betrieb(True, None, 'Plan alt')[0] is False
        and verteiler_betrieb(True, None, 'Plan alt')[1].startswith('scharf-rueckfall') and verteiler_betrieb(True, {'x': 1}, 'g') == (True, 'scharf'))
    _wg = verteiler_wunsch(dict(_va, stand=(basis + dt.timedelta(minutes=21)).isoformat(timespec='minutes')), _jv + dt.timedelta(minutes=30))[0]
    chk('Verteiler: die Wunsch-Grenze laeuft durch dieselbe Kombi wie der Regler (Avoid gewinnt, Auto-Deckel kleiner gewinnt)',
        _wg['grenze_w'] == 1200.0 and entlade_kombi('Discharge Allowed', False, None, _wg['grenze_w'], True)[0] == 1200.0
        and entlade_kombi('Avoid Discharge', False, None, _wg['grenze_w'], True)[0] is None
        and entlade_kombi('Discharge Allowed', False, 800.0, _wg['grenze_w'], True)[0] == 800.0)
    # --- /Z4B_LESER_V1
    # --- VERTEILER_HALTEN_V1 + SCHREIBFEHLER_V1 (v1.8, 05.10.2026)
    chk('v1.8: Avoid Discharge mit Verteiler -> Discharge Allowed, die Grenze des Plans gilt (Grund sichtbar)',
        halten_entscheid('Avoid Discharge', True, False)[0] == 'Discharge Allowed' and 'Verteiler' in halten_entscheid('Avoid Discharge', True, False)[1])
    chk('v1.8: Avoid Discharge im Rueckfall bei SG4 an -> Discharge Allowed (die WP soll nicht aus dem Netz laufen)',
        halten_entscheid('Avoid Discharge', False, True) == ('Discharge Allowed', ' [Halten aus: WP-Sitzung laeuft (eigene Heuristik: Avoid Discharge)]'))
    chk('v1.8: Avoid Discharge im Rueckfall bei SG4 aus -> bleibt (alte Heuristik)', halten_entscheid('Avoid Discharge', False, False) == ('Avoid Discharge', ''))
    chk('v1.8: andere Modi bleiben unberuehrt', all(halten_entscheid(m_, v_, s_)[0] == m_ for m_ in ('Discharge Allowed', 'Limit Battery Charge', 'NORMALBETRIEB (Fenster loeschen)')
                                                    for v_ in (True, False) for s_ in (True, False)))
    _mh, _ = halten_entscheid('Avoid Discharge', True, False)
    chk('v1.8: danach greift die Grenze des Verteilers in der Kombi (Gegenprobe: mit Avoid haette sie nicht gewirkt)',
        entlade_kombi(_mh, False, None, 1200.0, True)[0] == 1200.0 and entlade_kombi('Avoid Discharge', False, None, 1200.0, True)[0] is None)
    chk('v1.8: danach ohne Grenze kein Halte-Fenster (Gegenprobe: Avoid baute DISCHARGE_MAX 0)',
        fenster_bauen(_mh, False, None, basis, 20) == [] and fenster_bauen('Avoid Discharge', False, None, basis, 20)[0]['Power'] == 0)
    import tempfile as _tf18, shutil as _sh18
    _d18 = _tf18.mkdtemp(); _p18 = os.path.join(_d18, 'schreibfehler.json')
    try:
        _r = [schreibfehler_folge(_p18, b_, g_, basis + dt.timedelta(minutes=15 * i_))[0] for i_, (b_, g_) in enumerate(
            [('scharf', 'TOU geleert (Normalbetrieb/frei)'), ('scharf', 'FEHLER: Gen24-Login fehlgeschlagen - Skip (Revert heilt)'),
             ('schatten', '-'), ('scharf', 'WARNUNG: Nachlese weicht ab nach 3 Versuchen'), ('scharf', 'TOU: CHARGE_MAX P=600 18:00-18:20')])]
        chk('v1.8 Schreibfehler: ok 0 -> FEHLER 1 -> Schatten haelt 1 -> WARNUNG 2 -> ok 0', _r == [0, 1, 1, 2, 0])
        open(_p18, 'w').write('kaputt')
        chk('v1.8 Schreibfehler: kaputte Zustandsdatei -> neu ab 0, kein Absturz', schreibfehler_folge(_p18, 'scharf', 'FEHLER: x', basis)[0] == 1)
        _f, _l, _s = schreibfehler_folge(_p18, 'scharf', 'FEHLER: POST HTTP 500 - Skip (Revert heilt)', basis + dt.timedelta(minutes=5))
        chk('v1.8 Schreibfehler: letzter Text und seit (erster Fehler der Folge) stehen da', _f == 2 and _l.startswith('FEHLER: POST') and _s == basis.isoformat(timespec='seconds'))
    finally:
        _sh18.rmtree(_d18, ignore_errors=True)
    # --- NETZLADEN_BM_V1 (v1.9, 11.10.2026)
    _vl9 = [{'t': (basis + dt.timedelta(minutes=15 * k)).isoformat(timespec='minutes'), 'drossel_w': None, 'grenze_w': None,
             'drossel_grund': 'frei: Netzladung', 'grenze_grund': 'frei: Netzladung', 'netzladen_w': [3200, None, 4800, None][k],
             'netzladen_grund': 'Netz 0.80 kWh zu 25.0 ct'} for k in range(4)]
    for _e9 in _vl9:
        if _e9['netzladen_w'] is None:
            del _e9['netzladen_w']; del _e9['netzladen_grund']
    _va9 = {'version': 'VERTEILER_V52', 'status': 'OK', 'stand': (basis - dt.timedelta(minutes=9)).isoformat(timespec='minutes'), 'z4b_viertel_status': 'OK', 'z4b_viertel': _vl9}
    _w9, _g9 = verteiler_wunsch(_va9, basis)
    chk('v1.9: Wunsch liest netzladen_w 3200 und den Grund', _w9 is not None and _w9['netzladen_w'] == 3200.0 and _w9['netzladen_grund'].startswith('Netz'))
    _w9b, _ = verteiler_wunsch(_va9, basis + dt.timedelta(minutes=15))
    chk('v1.9: Viertel ohne Schluessel -> netzladen_w None (Verteiler < V52 ebenso)', _w9b is not None and _w9b['netzladen_w'] is None)
    _vx9 = [dict(_vl9[0], netzladen_w=-5)] + _vl9[1:]
    chk('v1.9: netzladen_w -5 unplausibel -> Rueckfall', verteiler_wunsch(dict(_va9, z4b_viertel=_vx9), basis)[0] is None)
    _dr9 = [_fenster('CHARGE_MAX', 600, basis, 20)]
    _f9, _b9, _gr9 = netzladen_entscheid(_dr9, _w9, True, True, False, False, 40.0, 100.0, 'Limit Battery Charge', basis, 20)
    chk('v1.9: scharf -> CHARGE_MIN 3200 W bis 18:15, die Drossel faellt weg',
        _b9 == 'scharf' and len(_f9) == 1 and _f9[0]['ScheduleType'] == 'CHARGE_MIN' and _f9[0]['Power'] == 3200 and _f9[0]['TimeTable'] == {'Start': '18:00', 'End': '18:15'})
    chk('v1.9: ohne NETZLADEN_OK -> Schatten, Fenster unveraendert', netzladen_entscheid(_dr9, _w9, True, False, False, False, 40.0, 100.0, 'Discharge Allowed', basis, 20)[:2] == (_dr9, 'schatten'))
    chk('v1.9: SG4 an -> gesperrt (die WP zoege Netz)', netzladen_entscheid([], _w9, True, True, True, False, 40.0, 100.0, 'Discharge Allowed', basis, 20)[:2] == ([], 'gesperrt'))
    chk('v1.9: Auto laedt -> gesperrt', netzladen_entscheid([], _w9, True, True, False, True, 40.0, 100.0, 'Discharge Allowed', basis, 20)[1] == 'gesperrt')
    chk('v1.9: SoC 69 bei Deckel 70 -> gesperrt; SoC unlesbar -> gesperrt',
        netzladen_entscheid([], _w9, True, True, False, False, 69.0, 70.0, 'Discharge Allowed', basis, 20)[1] == 'gesperrt'
        and netzladen_entscheid([], _w9, True, True, False, False, -1.0, 70.0, 'Discharge Allowed', basis, 20)[1] == 'gesperrt')
    chk('v1.9: fail-safe (NORMALBETRIEB) -> gesperrt, keine Fenster', netzladen_entscheid([], _w9, True, True, False, False, 40.0, 100.0, 'NORMALBETRIEB (Fenster loeschen)', basis, 20)[:2] == ([], 'gesperrt'))
    chk('v1.9: ohne Verteiler (Rueckfall) -> aus', netzladen_entscheid(_dr9, _w9, False, True, False, False, 40.0, 100.0, 'Discharge Allowed', basis, 20)[:2] == (_dr9, 'aus'))
    chk('v1.9: Totmann hoechstens 15 min, auch bei revert 20/60', netzladen_entscheid([], _w9, True, True, False, False, 40.0, 100.0, 'Discharge Allowed', basis, 60)[0][0]['TimeTable']['End'] == '18:15')
    # --- NETZLADEN_BLOCK_V1 (v1.19, 11.11.2026): ein Fenster bis zum Ende gleicher Viertel, Leistung mit Spielraum
    _vlb = [{'t': (basis + dt.timedelta(minutes=15 * k)).isoformat(timespec='minutes'), 'drossel_w': None, 'grenze_w': None, 'drossel_grund': '-', 'grenze_grund': '-',
             'netzladen_w': w_, 'netzladen_grund': 'Netz'} for k, w_ in enumerate([2500, 2600, 2400, 2500])]
    _vab = dict(_va9, z4b_viertel=_vlb)
    _wb, _ = verteiler_wunsch(_vab, basis)
    chk('v1.19: vier gleiche Netzlade-Viertel -> bis 19:00', _wb is not None and _wb['netzladen_bis'] == basis + dt.timedelta(minutes=60))
    _fb = netzladen_entscheid([], _wb, True, True, False, False, 40.0, 100.0, 'Discharge Allowed', basis + dt.timedelta(seconds=40), 30)[0]
    chk('v1.19: Fenster 18:00-18:30 mit 2500 W (hoechstens bis Ende naechstes Viertel)', len(_fb) == 1 and _fb[0]['TimeTable'] == {'Start': '18:00', 'End': '18:30'} and _fb[0]['Power'] == 2500)
    _wb2, _ = verteiler_wunsch(dict(_va9, z4b_viertel=[dict(x) for x in _vlb[:2]] + [dict(_vlb[2], netzladen_w=4000)] + [dict(_vlb[3])]), basis)
    chk('v1.19: dritte Leistung weit anders -> bis 18:30', _wb2['netzladen_bis'] == basis + dt.timedelta(minutes=30))
    _l3 = [dict(x) for x in _vlb]; del _l3[1]['netzladen_w']
    chk('v1.19: Luecke im zweiten Viertel -> nur dieses Viertel (bis 18:15)', verteiler_wunsch(dict(_va9, z4b_viertel=_l3), basis)[0]['netzladen_bis'] == basis + dt.timedelta(minutes=15))
    _l4 = [dict(x) for x in _vlb]; _l4[2]['t'] = (basis + dt.timedelta(minutes=45)).isoformat(timespec='minutes')
    chk('v1.19: Zeit springt -> Folge endet (bis 18:30)', verteiler_wunsch(dict(_va9, z4b_viertel=_l4), basis)[0]['netzladen_bis'] == basis + dt.timedelta(minutes=30))
    chk('v1.19: bis 18:45 um 18:06 -> Fenster bis 18:30 (Ende naechstes Viertel)', netzladen_entscheid([], dict(_wb, netzladen_bis=basis + dt.timedelta(minutes=45)), True, True, False, False, 40.0, 100.0, 'Discharge Allowed', basis + dt.timedelta(minutes=6), 30)[0][0]['TimeTable']['End'] == '18:30')
    chk('v1.19: um 18:21 bis 18:45 -> 18:45', netzladen_entscheid([], dict(_wb, netzladen_bis=basis + dt.timedelta(minutes=45)), True, True, False, False, 40.0, 100.0, 'Discharge Allowed', basis + dt.timedelta(minutes=21), 30)[0][0]['TimeTable']['End'] == '18:45')
    chk('v1.19: Folge bis 20:00 -> trotzdem nur bis 18:30', netzladen_entscheid([], dict(_wb, netzladen_bis=basis + dt.timedelta(minutes=120)), True, True, False, False, 40.0, 100.0, 'Discharge Allowed', basis, 30)[0][0]['TimeTable']['End'] == '18:30')
    chk('v1.19: bis in der Vergangenheit -> wie v1.18 hoechstens 15 min', netzladen_entscheid([], dict(_wb, netzladen_bis=basis - dt.timedelta(minutes=15)), True, True, False, False, 40.0, 100.0, 'Discharge Allowed', basis, 30)[0][0]['TimeTable']['End'] == '18:15')
    chk('v1.19: nur dieses Viertel (bis 18:15) -> bis 18:15', netzladen_entscheid([], dict(_wb, netzladen_bis=basis + dt.timedelta(minutes=15)), True, True, False, False, 40.0, 100.0, 'Discharge Allowed', basis + dt.timedelta(minutes=6), 30)[0][0]['TimeTable']['End'] == '18:15')
    chk('v1.19: ohne bis (alter Wunsch) -> wie v1.18 hoechstens 15 min', netzladen_entscheid([], dict(_wb, netzladen_bis=None), True, True, False, False, 40.0, 100.0, 'Discharge Allowed', basis, 30)[0][0]['TimeTable']['End'] == '18:15')
    _ist = [_fenster('CHARGE_MIN', 2500, basis, 30)]
    _j6 = basis + dt.timedelta(minutes=6)
    chk('v1.19: um 18:06 2700 W gewollt, 2500 W steht bis 18:30 -> nichts schreiben', tou_steht([_fenster('CHARGE_MIN', 2700, _j6, 24)], _ist, _j6)[0])
    chk('v1.19: um 18:06 3200 W gewollt -> schreiben', not tou_steht([_fenster('CHARGE_MIN', 3200, _j6, 24)], _ist, _j6)[0])
    chk('v1.19: um 18:06 nur bis 18:15 gewollt, steht bis 18:30 -> schreiben', not tou_steht([_fenster('CHARGE_MIN', 2500, _j6, 9)], _ist, _j6)[0])
    _j15 = basis + dt.timedelta(minutes=15)
    chk('v1.19: um 18:15 Rest 15 min -> erneuern (ein Schreiben je Viertel statt zwei)', not tou_steht([_fenster('CHARGE_MIN', 2500, _j15, 30)], _ist, _j15)[0])
    chk('v1.19: Spielraum gilt nur fuer Netzladen (DISCHARGE_MAX 0 gegen 200 -> schreiben)', not tou_steht([_fenster('DISCHARGE_MAX', 200, _j6, 54)], [_fenster('DISCHARGE_MAX', 0, basis, 60)], _j6)[0])
    chk('v1.19: nl_gleich 2500/2750 ja, 2500/2900 nein, 5000/5450 ja, Unsinn nein', nl_gleich(2500, 2750) and not nl_gleich(2500, 2900) and nl_gleich(5000, 5450) and not nl_gleich('x', 1))
    # --- VOLL_HORIZONT_BM_V1 (v1.10): Rueckfall haelt bis der Akku voll wuerde ---
    _sv = [{'t': basis + dt.timedelta(hours=i), 'pv_w': 0.0, 'last_w': 800.0, 'preis': 0.20} for i in range(3)] \
        + [{'t': basis + dt.timedelta(hours=3 + i), 'pv_w': 3800.0, 'last_w': 800.0, 'preis': 0.10} for i in range(3)] \
        + [{'t': basis + dt.timedelta(hours=6 + i), 'pv_w': 0.0, 'last_w': 800.0, 'preis': 0.40} for i in range(3)]
    # Pool 2 kWh, PV 3 kWh/h ab Stunde 3: bis zur naechsten Ladung (2 x 1,3 = 2,6 kWh) Horizont Stunde 3 -> die teuren 0,40 danach fehlen,
    # jetzt (0,20) ist das teuerste Defizit -> Allowed. Mit 8 kWh Platz ((2 + 8) x 1,3 = 13 kWh > 9 kWh PV): Horizont = Ende -> die
    # Stunden zu 0,40 kommen in Sicht, jetzt wird gehalten.
    _m0 = entscheide(_sv, 2.0, basis, 1.3)[0]; _h0 = entscheide.horizont_info[0]
    _m1 = entscheide(_sv, 2.0, basis, 1.3, 1.0, 8.0)[0]; _h1 = entscheide.horizont_info[0]
    chk('VOLL_HORIZONT: ohne Platz Horizont an der naechsten PV-Ladung (Stunde 3) -> Allowed', _h0 == 3 and _m0 == 'Discharge Allowed')
    chk('VOLL_HORIZONT: 8 kWh Platz -> Horizont bis Ende, die 0,40-Stunden halten den Pool -> Avoid', _h1 == 8 and _m1 == 'Avoid Discharge')
    chk('VOLL_HORIZONT: frei 0 = Verhalten v1.9 (dieselben Antworten wie ohne Argument)',
        entscheide(st_, 2.0, basis, 1.3, 1.0, 0.0)[0] == entscheide(st_, 2.0, basis, 1.3)[0] and entscheide(st2, 8.0, basis, 1.3, 1.0, 0.0)[0] == entscheide(st2, 8.0, basis, 1.3)[0])
    global VOLL_HORIZONT_BM
    VOLL_HORIZONT_BM = False
    _mr = entscheide(_sv, 2.0, basis, 1.3, 1.0, 8.0)[0]; _hr = entscheide.horizont_info[0]
    VOLL_HORIZONT_BM = True
    chk('VOLL_HORIZONT: Rueckweg-Schalter aus -> wie v1.9 (Mutant beisst)', _hr == 3 and _mr == 'Discharge Allowed')
    # --- GEN24_SPERRE_V1 (v1.10) ---
    import tempfile, fcntl as _fc, time as _tt, subprocess as _sp, shutil as _sh
    _tl = tempfile.mkdtemp(prefix='byd_st_'); _lp = os.path.join(_tl, 'g.lock')
    try:
        _f1, _w1 = gen24_sperre_nehmen(_lp, 1)
        _rc1 = _sp.run(['flock', '-w', '0.5', _lp, 'true']).returncode
        _f2, _w2 = (None, None); _t0 = _tt.time()
        _f2, _w2 = gen24_sperre_nehmen(_lp, 1)
        _dt2 = _tt.time() - _t0
        _f1.close()
        _rc2 = _sp.run(['flock', '-w', '0.5', _lp, 'true']).returncode
        chk('Gen24-Sperre frei -> genommen', _f1 is not None and _w1 is None)
        chk('Gen24-Sperre gehalten -> flock(1) wartet vergeblich (dieselbe Sperre wie deckel_manager und Crontab)', _rc1 == 1)
        chk('Gen24-Sperre gehalten -> zweiter Schreiber nach 1 s FEHLER (zaehlt als Schreibfehler)', _f2 is None and _w2.startswith('FEHLER: Gen24 belegt') and _dt2 >= 1.0, )
        chk('Gen24-Sperre nach dem Schliessen frei', _rc2 == 0)
        _fx, _wx = gen24_sperre_nehmen(os.path.join(_tl, 'gibtsnicht', 'g.lock'), 1)
        chk('Gen24-Sperre nicht oeffenbar -> FEHLER statt Absturz', _fx is None and _wx.startswith('FEHLER: Gen24-Sperre'))
    finally:
        _sh.rmtree(_tl, ignore_errors=True)
    # --- FENSTER_FELD_V1 (v1.12): das Feld sagt in jedem Fall dasselbe wie der Text, so wie ecoflow_ost_manager v3.9 ihn las ---
    import re as _re, itertools as _it
    def _wie_text(t):
        _m = _re.search(r'DISCHARGE_MAX Power=(\d+)', t); _b = _re.search(r' bis (\d\d:\d\d)', t)
        _art = ('netzladen' if 'CHARGE_MIN' in t else 'entlade_max' if _m else 'lade_max' if t.startswith('TOU CHARGE_MAX')
                else 'normal' if t.startswith('alle TOU-Fenster loeschen') else 'frei')
        return (_art, int(_m.group(1)) if _m else None, '(Verteiler)' in t, _b.group(1) if _b else None)
    def _wie_feld(f):
        return (f['art'], f['leistung_w'] if f['art'] == 'entlade_max' else None,
                bool(f['verteiler']) if f['art'] == 'entlade_max' else False, f['bis'] if f['art'] != 'frei' and f['art'] != 'normal' else None)
    _n = 0; _falsch = []
    for _mo, _as, _dr, _ad, _dq in _it.product(['NORMALBETRIEB (frei)', 'Discharge Allowed', 'Avoid Discharge', 'Limit Battery Charge'],
                                              [False, True], [None, 0, 2000.0], [None, 0, 1200.0, 9500.0],
                                              ['Auto-Deckel', 'Verteiler']):
        _fe = fenster_bauen(_mo, _as, _dr, basis, 20, _ad)
        _t, _f = wuerde_und_fenster(_mo, _as, _dr, _ad, _dq, _fe, 20)
        _n += 1
        _wt, _wf = _wie_text(_t), _wie_feld(_f)
        if _wt[3] is None:   # der Text nennt kein Ende (Auto-Sperre F1, leere Fensterliste): das Feld darf es kennen
            _wf = _wf[:3] + (None,)
        if _wt != _wf or set(_f) != {'art', 'leistung_w', 'bis', 'verteiler', 'quelle'}:
            _falsch.append((_mo, _as, _dr, _ad, _dq, _t, _f))
        if _f['art'] in ('entlade_max', 'lade_max') and _f['bis'] != (_fe[0]['TimeTable']['End'] if _fe else None):
            _falsch.append(('bis', _mo, _t, _f))
        _nl = list(_fe) + [_fenster('CHARGE_MIN', 4500, basis, 15)]
        _t2, _f2 = netzladen_text_feld('4500 W (Netz 1.10 kWh zu 25.0 ct)', _nl)
        _n += 1
        if _wie_text(_t2) != _wie_feld(_f2) or _f2['leistung_w'] != 4500 or _f2['bis'] != _nl[-1]['TimeTable']['End']:
            _falsch.append(('netzladen', _mo, _t2, _f2))
    chk('FENSTER_FELD: Feld = Text in allen %d Faellen (Netzladung, Entlade-Grenze mit Leistung, Herkunft Verteiler)' % _n, not _falsch)
    if _falsch:
        print('    erster Unterschied: %s' % (_falsch[0],))
    _t, _f = wuerde_und_fenster('Discharge Allowed', False, None, 0.0, 'Verteiler', fenster_bauen('Discharge Allowed', False, None, basis, 20, 0.0), 20)
    chk('FENSTER_FELD: Halten des Verteilers -> entlade_max 0 W, verteiler, bis 18:20', _f == {'art': 'entlade_max', 'leistung_w': 0, 'bis': '18:20', 'verteiler': True, 'quelle': 'Verteiler'}
        and _t == 'TOU DISCHARGE_MAX Power=0 (Verteiler) bis 18:20 (Revert 20 min)')
    _t, _f = wuerde_und_fenster('Discharge Allowed', False, None, None, 'Auto-Deckel', [], 20)
    chk('FENSTER_FELD: frei -> art frei, Text wie v1.11', _f['art'] == 'frei' and _t == 'Fenster loeschen / frei (Discharge Allowed)')
    chk('FENSTER_FELD: JSON-tauglich (MQTT-Attribut)', json.loads(json.dumps(_f)) == _f)
    # --- TOU_NUR_AENDERUNG_V1 (v1.14): schreiben nur, wenn sich etwas aendert oder das Fenster bald ablaeuft ---
    def _w(typ, p, von, bis, tag=0):
        return {'Active': True, 'Power': p, 'ScheduleType': typ, 'TimeTable': {'Start': von, 'End': bis},
                'Weekdays': {t: (i == tag) for i, t in enumerate(WOCHENTAGE)}}
    _soll = fenster_bauen('Avoid Discharge', False, None, basis, 20)          # DISCHARGE_MAX 0 18:00-18:20, Montag
    _g, _t = tou_steht([], [], basis, vorher_leer=True)
    chk('v1.14: leer gegen leer, vorher leer gewollt -> nichts schreiben, Text beginnt mit TOU geleert', _g and _t.startswith('TOU geleert') and 'nichts geschrieben' in _t)
    chk('v1.14: leer gegen leer, vorher Fenster gewollt (Wechsel auf frei, Gen24 liest kurz leer) -> schreiben', not tou_steht([], [], basis)[0] and not tou_steht([], [], basis, vorher_leer=False)[0])
    import tempfile as _tf
    _tp = os.path.join(_tf.mkdtemp(), 'tl.json')
    _l0 = tou_letzt_lesen(_tp); tou_letzt_merken(True, _tp); _l1 = tou_letzt_lesen(_tp); tou_letzt_merken(False, _tp); _l2 = tou_letzt_lesen(_tp)
    open(_tp, 'w').write('kaputt'); _l3 = tou_letzt_lesen(_tp); open(_tp, 'w').write('{"soll_leer": 1}'); _l4 = tou_letzt_lesen(_tp)
    chk('v1.14: Merker leer: fehlt/kaputt/nicht genau true -> False, sonst wie gemerkt', [_l0, _l1, _l2, _l3, _l4] == [False, True, False, False, False])
    chk('v1.14: frei gewollt, Gen24 hat noch ein Fenster -> schreiben', not tou_steht([], [_w('DISCHARGE_MAX', 0, '17:50', '18:10')], basis)[0])
    _g, _t = tou_steht(_soll, [_w('DISCHARGE_MAX', 0, '17:58', '18:18')], basis)
    chk('v1.14: gleiches Fenster, 18 min Rest -> nichts schreiben, Text mit Gen24-Uhrzeit', _g and _t == 'TOU: (stand schon, nichts geschrieben) DISCHARGE_MAX P=0 17:58-18:18')
    chk('v1.14: Rest genau 17 min -> steht', tou_steht(_soll, [_w('DISCHARGE_MAX', 0, '17:57', '18:17')], basis)[0])
    chk('v1.14: Rest 16 min -> erneuern', not tou_steht(_soll, [_w('DISCHARGE_MAX', 0, '17:56', '18:16')], basis)[0])
    chk('v1.14: Rest 17 min, aber 30 s spaeter im Lauf -> erneuern', not tou_steht(_soll, [_w('DISCHARGE_MAX', 0, '17:57', '18:17')], basis + dt.timedelta(seconds=30))[0])
    chk('v1.14: abgelaufen -> schreiben', not tou_steht(_soll, [_w('DISCHARGE_MAX', 0, '17:30', '17:50')], basis)[0])
    chk('v1.14: andere Leistung -> schreiben', not tou_steht(_soll, [_w('DISCHARGE_MAX', 500, '17:58', '18:18')], basis)[0])
    chk('v1.14: andere Art -> schreiben', not tou_steht(_soll, [_w('CHARGE_MAX', 0, '17:58', '18:18')], basis)[0])
    chk('v1.14: Fenster von gestern (Wochentag) -> schreiben', not tou_steht(_soll, [_w('DISCHARGE_MAX', 0, '17:58', '18:18', tag=6)], basis)[0])
    chk('v1.14: inaktiv -> schreiben', not tou_steht(_soll, [dict(_w('DISCHARGE_MAX', 0, '17:58', '18:18'), Active=False)], basis)[0])
    chk('v1.14: steht laenger als der neue Revert -> schreiben', not tou_steht(fenster_bauen('Avoid Discharge', False, None, basis, 10), [_w('DISCHARGE_MAX', 0, '17:58', '18:18')], basis, rest_min=5)[0])
    chk('v1.14: Start in der Zukunft -> schreiben', not tou_steht(_soll, [_w('DISCHARGE_MAX', 0, '18:01', '18:19')], basis)[0])
    _s2 = fenster_bauen('Discharge Allowed', True, 800, basis, 30)
    chk('v1.14: zwei Fenster gleich -> steht; Reihenfolge vertauscht oder eins fehlt -> schreiben', len(_s2) == 2
        and tou_steht(_s2, [_w('DISCHARGE_MAX', 0, '17:58', '18:28'), _w('CHARGE_MAX', 800, '17:58', '18:28')], basis)[0]
        and not tou_steht(_s2, [_w('CHARGE_MAX', 800, '17:58', '18:28'), _w('DISCHARGE_MAX', 0, '17:58', '18:28')], basis)[0]
        and not tou_steht(_s2, [_w('DISCHARGE_MAX', 0, '17:58', '18:28')], basis)[0])
    _kaputt = [None, 'x', [None], ['x'], [{'Active': True}], [_w('DISCHARGE_MAX', 0, 'kaputt', '18:15')], [dict(_w('DISCHARGE_MAX', 0, '17:55', '18:15'), TimeTable=None)]]
    chk('v1.14: unlesbare Lesung -> schreiben, wirft nie', all(tou_steht(_soll, k_, basis)[0] is False for k_ in _kaputt))
    # Tagessimulation: Cron :00/:15/:30/:45 + Kette :06/:21/:36/:51; wunsch(m) -> 'h' halten / 'f' frei. Je Minute: ein gewolltes
    # Fenster steht (keine Luecke), ein ungewolltes steht hoechstens bis zum ersten erfolgreichen Lauf danach. aus = ausgefallene Laeufe.
    def _sim(wunsch=lambda m: 'h', revert=20, aus=(), tote_ab=None, start=dt.datetime(2026, 7, 20, 6, 0, tzinfo=LOKAL), dauer=720):
        st0, posts, luecke, zuviel, leer_m, w_l = [], 0, [], [], True, None
        for m_ in range(dauer):
            t_ = start + dt.timedelta(minutes=m_)
            lauf = t_.minute % 15 in (0, 6)
            if lauf and m_ not in aus and (tote_ab is None or m_ < tote_ab):
                sl = fenster_bauen('Avoid Discharge' if wunsch(m_) == 'h' else 'NORMALBETRIEB', False, None, t_, revert)
                if not tou_steht(sl, st0, t_, vorher_leer=leer_m)[0]:
                    st0, posts = sl, posts + 1
                leer_m, w_l = not sl, wunsch(m_)
            steht_ = bool(st0) and st0[0]['TimeTable']['Start'] <= t_.strftime('%H:%M') < st0[0]['TimeTable']['End'] and st0[0]['Weekdays'][WOCHENTAGE[t_.weekday()]]
            if wunsch(m_) == 'h' and w_l != 'f' and not steht_ and (tote_ab is None or m_ < tote_ab):   # erst ab dem Lauf, der es will
                luecke.append(m_)
            if wunsch(m_) == 'f' and (w_l != 'h' or (tote_ab is not None and m_ >= tote_ab)) and steht_:
                zuviel.append(m_)
        return posts, luecke, zuviel
    _ein = [m for m in range(720) if m % 15 in (0, 6)]
    _p, _l, _z = _sim()
    chk('v1.14: 12 h halten, 96 Laeufe -> keine Luecke (%d POSTs)' % _p, not _l)
    _bad = [m for m in _ein[1:] if _sim(aus={m})[1]]   # Minute 0: die Simulation beginnt ohne Fenster
    chk('v1.14: halten, jeder einzelne Lauf faellt aus -> nie eine Luecke (wie v1.13)', not _bad, )
    if _bad:
        print('    Luecke bei Ausfall von Minute %s' % _bad[:5])
    _p, _l, _z = _sim(wunsch=lambda m: 'f')
    chk('v1.14: 12 h frei -> 1 POST statt 96 (%d)' % _p, _p <= 1 and not _z)
    _w2 = lambda m: 'h' if ((m + 3) // 60) % 2 == 0 else 'f'   # Wechsel 3 min vor dem Lauf
    _p, _l, _z = _sim(wunsch=_w2)
    _sp = max((len(list(g)) for _, g in __import__('itertools').groupby(enumerate(_z), lambda x: x[1] - x[0])), default=0)
    chk('v1.14: stuendlicher Wechsel halten/frei -> keine Luecke, nach dem Lauf, der frei will, steht kein Fenster mehr (%d POSTs, %d min)' % (_p, _sp), not _l and _sp == 0)
    _p2, _l2, _z2 = _sim(tote_ab=300, wunsch=lambda m: 'f' if m >= 300 else 'h')
    _letzt = max(m for m in _ein if m < 300)
    chk('v1.14: Manager stirbt -> das Fenster endet spaetestens 20 min nach dem letzten Lauf (Totmann, %s..%s)' % (_z2[:1], _z2[-1:]), _z2 and max(_z2) < _letzt + 20 and max(_z2) >= _letzt + 17 - 1)
    _p, _l, _z = _sim(start=dt.datetime(2026, 7, 20, 23, 0, tzinfo=LOKAL), dauer=120)
    chk('v1.14: ueber Mitternacht halten -> Luecke hoechstens die Minute 23:59 wie v1.13 (%s)' % _l, _l in ([], [59]))
    _p, _l, _z = _sim(revert=30)
    chk('v1.14: Revert 30 -> keine Luecke und weniger POSTs als Laeufe (%d von 96)' % _p, not _l and _p < 96)
    # --- TOTMANN_DYN_V1 + MITTERNACHT_STEHT_V1 (v1.16)
    _n = dt.datetime(2026, 11, 8, 20, 0, tzinfo=LOKAL)
    _r = lambda last, preis, n=24, ab=_n: [{'t': ab + dt.timedelta(hours=i), 'last_w': last, 'preis': preis, 'pv_w': 0} for i in range(n)]
    _f0 = fenster_bauen('Avoid Discharge', False, None, _n, 30)
    chk('v1.16: Nacht 08.11. (Pool 0,6 kWh, Last 400 W, 0,668 EUR) -> 240 min', totmann_min(_f0, _r(400, 0.668), _n, 0.6, 30, False)[0] == 240)
    chk('v1.16: Abend mit Pool 8 kWh, Last 1 kW, 0,60 EUR -> Revert 30 (60 min kostete 0,60 EUR)', totmann_min(_f0, _r(1000, 0.60), _n, 8.0, 30, False)[0] == 30)
    chk('v1.16: Pool 2 kWh, Last 1 kW, 0,40 EUR -> 60 min (0,40), nicht 90 (0,60)', totmann_min(_f0, _r(1000, 0.40), _n, 2.0, 30, False)[0] == 60)
    _fg = fenster_bauen('Discharge Allowed', False, None, _n, 30, 800.0)
    chk('v1.16: Entlade-Grenze 800 W bei Last 1 kW zaehlt nur 200 W -> laenger als bei 0 W',
        totmann_min(_fg, _r(1000, 0.40), _n, 2.0, 30, False)[0] == 240 and totmann_min(_f0, _r(1000, 0.40), _n, 2.0, 30, False)[0] == 60)
    chk('v1.16: Auto laedt / Netzladen / Drossel / kein Plan / leer -> Revert-Regler',
        totmann_min(_f0, _r(400, 0.668), _n, 0.6, 30, True)[0] == 30
        and totmann_min(netzladen_entscheid(_f0, {'netzladen_w': 5000}, True, True, False, False, 50, 100, 'Discharge Allowed', _n, 30)[0], _r(400, 0.668), _n, 0.6, 30, False)[0] == 30
        and totmann_min(fenster_bauen('Limit Battery Charge', False, 500, _n, 30), _r(400, 0.668), _n, 0.6, 30, False)[0] == 30
        and totmann_min(_f0, None, _n, 0.6, 30, False)[0] == 30 and totmann_min([], _r(400, 0.668), _n, 0.6, 30, False)[0] == 30)
    chk('v1.16: Plan reicht nur 2 h -> hoechstens 120 min', totmann_min(_f0, _r(400, 0.668, n=2), _n, 0.6, 30, False)[0] == 120)
    _tg = totmann_min(_f0, _r(400, 0.668, ab=_n + dt.timedelta(hours=1)), _n, 0.6, 30, False)
    chk('v1.16: Plan beginnt erst naechste Stunde -> Revert, Grund nennt den Plan %s' % (_tg,), _tg[0] == 30 and 'Plan deckt' in _tg[1])
    _tg = totmann_min(_f0, _r(1000, 0.60), _n, 8.0, 30, False)
    chk('v1.16: zu teuer -> Grund nennt die Kosten %s' % (_tg,), _tg[0] == 30 and 'kosteten 0.60 EUR' in _tg[1])
    chk('v1.16: Revert-Regler 60 ist Untergrenze; kaputte Reihe wirft nicht', totmann_min(_f0, _r(1000, 0.60), _n, 8.0, 60, False)[0] == 60
        and totmann_min(_f0, [{'t': None}], _n, 0.6, 30, False)[0] == 30)
    _f4 = fenster_bauen('Avoid Discharge', False, None, _n, 240)
    chk('v1.16: 240 min ab 20:00 -> Ende 23:59 (Mitternacht-Clamp wie bisher)', _f4[0]['TimeTable']['End'] == '23:59')
    _j = dt.datetime(2026, 11, 8, 23, 45, tzinfo=LOKAL)
    chk('v1.16: um 23:45 steht 20:00-23:59 und der neue will auch 23:59 -> steht (kein POST)', tou_steht(fenster_bauen('Avoid Discharge', False, None, _j, 240), _f4, _j)[0])
    chk('v1.16: um 23:45 andere Leistung -> schreiben', not tou_steht(fenster_bauen('Discharge Allowed', False, None, _j, 240, 300.0), _f4, _j)[0])
    chk('v1.16: um 00:00 neuer Tag -> schreiben (Wochentag)', not tou_steht(fenster_bauen('Avoid Discharge', False, None, _j + dt.timedelta(minutes=15), 240), _f4, _j + dt.timedelta(minutes=15))[0])
    _p30, _l30, _ = _sim(revert=30, start=dt.datetime(2026, 7, 20, 20, 0, tzinfo=LOKAL), dauer=600)
    _p240, _l240, _ = _sim(revert=240, start=dt.datetime(2026, 7, 20, 20, 0, tzinfo=LOKAL), dauer=600)
    chk('v1.16: eine Nacht halten 20-06 Uhr: Totmann 240 statt 30 -> %d statt %d POSTs, Luecke nur 23:59' % (_p240, _p30),
        _p240 <= 6 and _p240 < _p30 and _l240 in ([], [239]) and _l30 in ([], [239]))
    # OHNE_DING_V1 (v1.20, Block U2a): die eine Stelle fragt den Standort, nie HA; ein unlesbarer Standort ist nie 'kein Ding'
    _hp0, _h0 = basis_anlage.hat_platz, basis_anlage.hat
    try:
        basis_anlage.hat_platz = lambda p_: True; basis_anlage.hat = lambda b_: True
        chk('v1.20 OHNE_DING: Ding am Platz hausakku -> None (der heutige Weg)', ohne_ding() is None)
        basis_anlage.hat_platz = lambda p_: p_ != 'hausakku'
        chk('v1.20 OHNE_DING: kein Ding am Platz hausakku -> AUS-Zeile %r' % (ohne_ding(),), str(ohne_ding()).startswith('AUS: kein ') and 'an diesem Standort' in str(ohne_ding()))
        def _wirft_v(p_):
            raise ValueError('dinge fehlerhaft')
        def _wirft_k(p_):
            raise KeyError(p_)
        def _wirft_f(p_):
            raise FileNotFoundError(p_)
        for _w in (_wirft_v, _wirft_k, _wirft_f):
            basis_anlage.hat_platz = _w
            chk('v1.20 OHNE_DING: Standort unlesbar (%s) -> None, nie kein Ding' % _w.__name__, ohne_ding() is None)
        _gefragt = []
        basis_anlage.hat_platz = lambda p_: _gefragt.append(p_) or True
        ohne_ding()
        chk('v1.20 OHNE_DING: gefragt wird genau der Platz hausakku %s' % (_gefragt,), _gefragt == ['hausakku'])
        _pr0 = basis_anlage.pruefe; basis_anlage.pruefe = lambda: []
        basis_anlage.hat_platz = lambda p_: True; basis_anlage.hat = lambda b_: b_ != 'hausakku'
        chk('v1.21 STELLWEG: Ding da, Baustein hausakku aus -> AUS-Zeile %r' % (ohne_ding(),), ohne_ding() == OHNE_STELLWEG_TEXT and str(ohne_ding()).startswith('AUS: kein ') and 'an diesem Standort' in str(ohne_ding()))
        def _wirft_b(b_):
            raise KeyError(b_)
        basis_anlage.hat = _wirft_b
        basis_anlage.hat = lambda b_: b_ != 'hausakku'; basis_anlage.pruefe = lambda: ['Baustein hausakku: 1 statt true/false']
        chk('v1.21 STELLWEG: Baustein nicht an, aber Befund im Standort -> None (nie still aus)', ohne_ding() is None)
        def _wirft_p():
            raise ValueError('dinge fehlerhaft')
        basis_anlage.pruefe = _wirft_p
        chk('v1.21 STELLWEG: pruefe wirft -> None', ohne_ding() is None)
        basis_anlage.pruefe = _pr0; basis_anlage.hat = _wirft_b
        chk('v1.21 STELLWEG: Katalog ohne Baustein hausakku (KeyError) -> None, der heutige Weg', ohne_ding() is None)
        _gefragt_b = []
        basis_anlage.hat = lambda b_: _gefragt_b.append(b_) or True
        _r_b = ohne_ding()
        chk('v1.21 STELLWEG: Baustein an -> None, gefragt genau hausakku %s' % (_gefragt_b,), _r_b is None and _gefragt_b == ['hausakku'])
        basis_anlage.hat_platz = lambda p_: p_ != 'hausakku'; _gefragt_b[:] = []
        chk('v1.21 STELLWEG: ohne Ding zuerst kein Ding, der Baustein ungefragt %s' % (_gefragt_b,), ohne_ding() == OHNE_DING_TEXT and _gefragt_b == [])
    finally:
        basis_anlage.hat_platz, basis_anlage.hat = _hp0, _h0
    ok = hausakku_selftest() and ok   # ABSICHT_HAUSAKKU_V1: Block Hausakku aus der Absicht
    ok = ew8_selftest() and ok   # EW8_HAUSAKKU_NORMAL_V1: Block Normalzustand ohne guten Plan
    ok = test_sperre_selftest() and ok   # TEST_SPERRE_V1
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Selbsttest des Anhangs ----
    import tempfile as _mm_tf, shutil as _mm_sh
    _mm_d = _mm_tf.mkdtemp(prefix='byd_mm_')   # nur im Wegwerf-Ordner, nie in ~/byd_manager
    try:
        _mm_l = dt.datetime(2026, 11, 21, 12, 0, tzinfo=LOKAL)
        _mm_k = 'HASS_' + 'TO' + 'KEN'
        _mm_s = mm_sauber({_mm_k: 'x', 'a': 'Bear' + 'er xyz', 'n': float('nan'), 't': _mm_l, 'm': {2, 1}})
        chk('v1.22 MITSCHNITT: Zugangsdaten-Schluessel und Bearer maskiert, nan/Zeit/Menge als JSON',
            _mm_s.get(_mm_k) == '***' and _mm_s.get('a') == '***' and _mm_s.get('n') == 'nan' and _mm_s.get('t') == _mm_l.isoformat()
            and _mm_s.get('m') == [1, 2])
        _mm_r = mm_schreiben(_mm_d, _mm_l, VERSION, ['--cron'], {'x': 1}, {'y': [1, 2]})
        _mm_f = os.path.join(_mm_d, 'M_20261121.jsonl')
        _mm_z = open(_mm_f).read().splitlines() if os.path.exists(_mm_f) else []
        _mm_j = json.loads(_mm_z[0]) if len(_mm_z) == 1 else {}
        chk('v1.22 MITSCHNITT: eine Zeile, JSON mit fassung/manager/version/lauf/eingang/ausgang (%s)' % _mm_r,
            _mm_r.startswith('OK') and _mm_j.get('fassung') == MM_FASSUNG and _mm_j.get('manager') == 'byd_manager'
            and _mm_j.get('version') == VERSION and _mm_j.get('lauf') == _mm_l.isoformat() and _mm_j.get('eingang') == {'x': 1}
            and _mm_j.get('ausgang') == {'y': [1, 2]})
        _mm_r2 = mm_schreiben(os.path.join(_mm_f, 'unter_einer_datei'), _mm_l, VERSION, [], {}, {})
        chk('v1.22 MITSCHNITT: Ordner nicht anlegbar -> FEHLER-Wort, wirft nie (%s)' % _mm_r2[:40], _mm_r2.startswith('FEHLER'))
        _mm_r3 = mm_schreiben(_mm_d, _mm_l + dt.timedelta(days=1), VERSION, [], dict(('k%03d' % i, 'x' * 150) for i in range(300)), {})
        _mm_j3 = json.loads(open(os.path.join(_mm_d, 'M_20261122.jsonl')).read().splitlines()[0])
        chk('v1.22 MITSCHNITT: zu gross -> gekuerzt (nur Schluessel), der Vortag gepackt (%s)' % _mm_r3,
            _mm_j3.get('eingang', {}).get('gekuerzt') is True and os.path.exists(_mm_f + '.gz') and not os.path.exists(_mm_f))
    finally:
        _mm_sh.rmtree(_mm_d, ignore_errors=True)
    # ---- MM_ENDE ----
    print('SELFTEST %s' % ('BESTANDEN' if ok else 'FEHLGESCHLAGEN'))
    sys.exit(0 if ok else 1)
if '--selftest' in sys.argv:
    selftest()
# ============================================================================
# Gen24-Treiber (Digest-Login/POST/writeSuccess - Muster gen24_*_nooptest, BEWIESEN 20.07.)
# ============================================================================
import requests
GEN24 = basis_gen24.host_aus(E, streng=False)   # GEN24_ADRESSE_V1 (e3312a): GEN24_HOST, sonst Adresse gen24 des Standorts; fehlt beides: None --
#   der erste Gen24-Zugriff scheitert dann laut (KeyError), der Lauf ohne Gen24 (Baustein aus, Selbsttest) geht weiter wie bisher
G_USER = E.get('GEN24_USER', 'customer')
G_PW = basis_gen24.TOR_MARKE if basis_gen24.tor_host(E) is not None else E.get('GEN24_PASSWORD')   # darf im Schatten fehlen . BYD_TOR_V1 (07.12.2026, e4812d, RESTPLAN P4-A2): in der App (GEN24_TOR) meldet das Schreibtor an -- die Marke statt eines Passworts; ohne GEN24_TOR wie bisher
G_SES = requests.Session()
G = basis_gen24.Gen24(GEN24, G_USER, G_PW, timeout=12, sitzung=G_SES)   # BYD_BASIS_V1: Digest aus ~/basis/gen24.py
def digest(method, path, payload=None):
    return G.anfrage(method, path, payload)
def nur_daten(tou_liste):
    """Meta-Keys (_*_meta) rauswerfen - geschrieben werden nur die Datenfelder."""
    saubere = []
    for e in tou_liste:
        d = {}
        for k, v in e.items():
            if k.startswith('_'):
                continue
            if isinstance(v, dict):
                d[k] = {kk: vv for kk, vv in v.items() if not kk.startswith('_')}
            else:
                d[k] = v
        saubere.append(d)
    return saubere
def gen24_save_once():
    """Vor der ERSTEN scharfen Schreibaktion: TOU + EM-Keys einmalig sichern (V2-Muster)."""
    if os.path.exists(ORIGINAL_DATEI):
        return None
    r_tou = digest('GET', '/api/config/timeofuse')
    r_bat = digest('GET', '/api/config/batteries')
    if r_tou.status_code != 200 or r_bat.status_code != 200:
        return 'Save-once fehlgeschlagen (HTTP %d/%d)' % (r_tou.status_code, r_bat.status_code)
    j_bat = r_bat.json()
    with open(ORIGINAL_DATEI, 'w') as f:
        json.dump({'gesichert': dt.datetime.now(LOKAL).isoformat(),
                   'timeofuse': nur_daten(r_tou.json().get('timeofuse', [])),
                   'em': {k: j_bat.get(k) for k in EM_KEYS}}, f, indent=1)
    return None
def gen24_schreiben(fenster):
    """GEN24_SPERRE_V1 (11.10.2026, Review S-11): die Sitzung unter ~/gen24.lock -- byd_manager (Cron, Kette, Wecker),
    gen24_soc_set/gen24_backup_set (deckel_manager) und die Morgen-Leser melden sich nie gleichzeitig am Gen24 an."""
    fh, warum = gen24_sperre_nehmen(GEN24_SPERRE, GEN24_SPERRE_S)
    if fh is None:
        return warum
    try:
        return _gen24_schreiben_gesperrt(fenster)
    finally:
        fh.close()
def _gen24_schreiben_gesperrt(fenster, jetzt=None):
    """TOU-Liste auf den Gen24 schreiben. Liefert Klartext-Ergebnis (kein Raise -
    jeder Fehler ist ein Skip; die alten Fenster verfallen per Revert von selbst).
    TOU_NUR_AENDERUNG_V1 (v1.14): steht schon dasselbe (tou_steht), nur lesen und abmelden."""
    if not G_PW:
        return 'FEHLER: GEN24_PASSWORD fehlt in ~/.wp_env - nichts geschrieben'
    try:
        if digest('GET', '/api/commands/Login').status_code != 200:
            return 'FEHLER: Gen24-Login fehlgeschlagen - Skip (Revert heilt)'
        sf = gen24_save_once()
        if sf:
            return 'FEHLER: %s - nichts geschrieben' % sf
        # TOU_NUR_AENDERUNG_V1 (fest seit v1.15, TOU_FEST_V1): unlesbar oder anders -> Schreiben wie bisher
        r0 = digest('GET', '/api/config/timeofuse')
        try:
            ist0 = nur_daten(r0.json()['timeofuse']) if r0.status_code == 200 else None
        except Exception:
            ist0 = None
        # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Gen24-Lesung vor dem Schreiben; Stand tou_letzt vorher (TOU_NUR_AENDERUNG) ----
        mm_merke('gen24', tou_vorher_http=r0.status_code, tou_vorher=ist0, tou_letzt_vorher=mm_datei(TOU_LETZT_DATEI), vorher_leer=tou_letzt_lesen(),
                 tou_jetzt=jetzt or dt.datetime.now(LOKAL))
        # ---- MM_ENDE ----
        gleich, txt = tou_steht(fenster, ist0, jetzt or dt.datetime.now(LOKAL), vorher_leer=tou_letzt_lesen())
        # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 steht schon dasselbe? ----
        mm_merke('gen24', tou_steht=gleich, tou_steht_text=txt)
        # ---- MM_ENDE ----
        if gleich:
            try:
                digest('GET', '/api/commands/Logout')
            except Exception:
                pass
            return txt
        tou_letzt_merken(False)   # TOU_NUR_AENDERUNG_V1: ab jetzt kann ein Fenster stehen -- 'leer' erst nach geprueftem leeren Schreiben (Zweitpruefer b0811c)
        w = digest('POST', '/api/config/timeofuse', payload={'timeofuse': fenster})
        # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Gen24-Schreiben ----
        mm_merke('gen24', post_http=w.status_code, post_payload={'timeofuse': fenster})
        # ---- MM_ENDE ----
        if w.status_code != 200:
            return 'FEHLER: POST HTTP %d - Skip (Revert heilt)' % w.status_code
        try:
            ok = w.json().get('writeSuccess', [])
        except ValueError:
            ok = []
        # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 writeSuccess ----
        mm_merke('gen24', write_success=ok)
        # ---- MM_ENDE ----
        if 'timeofuse' not in ok:
            return 'FEHLER: writeSuccess ohne timeofuse (%s) - Skip' % ok
        r2 = digest('GET', '/api/config/timeofuse')
        nach = nur_daten(r2.json().get('timeofuse', [])) if r2.status_code == 200 else None
        # NACHLESE_V2 (165): der erste GET trifft den Gen24 mitten im Anlegen der Liste.
        # 223 von 223 Faellen '0 vs 1' hatten ein Vorlauf-Fenster, das noch gelten musste,
        # und lasen trotzdem NICHTS. Zweiter Leseversuch VOR dem Melden -- kein zweiter POST.
        # Der Import steht HIER und nicht im Modulkopf: ein Eingriffsort statt zwei.
        _nl_versuche = 1
        if nach is not None and nach != fenster:
            try:
                import time as _nl_time
            except Exception:
                _nl_time = None
            for _nl_i in range(2):
                if _nl_time is None:
                    break
                _nl_time.sleep(3)
                _nl_versuche += 1
                try:
                    _nl_r = digest('GET', '/api/config/timeofuse')
                    if _nl_r.status_code == 200:
                        nach = nur_daten(_nl_r.json().get('timeofuse', []))
                except Exception:
                    break
                if nach == fenster:
                    break
        # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Gen24-Nachlese ----
        mm_merke('gen24', tou_nachher=nach, nachlese_versuche=_nl_versuche)
        # ---- MM_ENDE ----
        try:
            digest('GET', '/api/commands/Logout')
        except Exception:
            pass
        if nach is not None and nach != fenster:
            _nl_s = ';'.join('%s/%s' % (f.get('ScheduleType'), f.get('Power')) for f in fenster) or 'LEER'
            _nl_i2 = ';'.join('%s/%s' % (f.get('ScheduleType'), f.get('Power')) for f in nach) or 'LEER'
            return 'WARNUNG: Nachlese weicht ab nach %d Versuchen (%d vs %d) SOLL %s IST %s - beobachten' % (
                _nl_versuche, len(nach), len(fenster), _nl_s, _nl_i2)
        tou_letzt_merken(not fenster)   # TOU_NUR_AENDERUNG_V1: nur nach geprueftem Schreiben (FEHLER/WARNUNG -> der naechste Lauf schreibt wieder)
        if not fenster:
            return 'TOU geleert (Normalbetrieb/frei)'
        return 'TOU: ' + tou_text(fenster)
    except requests.exceptions.RequestException as ex:
        return 'FEHLER: Gen24 unerreichbar (%s) - Skip (Revert heilt)' % type(ex).__name__
def restore():
    """--restore: gen24_original.json zurueckschreiben (der Rueckweg beim Cutover-Abbruch)."""
    print('== byd_manager --restore ==')
    if not os.path.exists(ORIGINAL_DATEI):
        raise SystemExit('ABBRUCH: %s existiert nicht - es wurde nie scharf geschrieben.'
                         % ORIGINAL_DATEI)
    # DIV180_V1 (30.09.2026): batcontrol ist abgebaut -- kein Interlock mehr (vorher Abfrage einer Entity, die es nicht gibt).
    with open(ORIGINAL_DATEI) as f:
        orig = json.load(f)
    print('Sicherung vom %s: %d TOU-Fenster, EM=%s'
          % (orig.get('gesichert'), len(orig.get('timeofuse', [])), orig.get('em')))
    fh, warum = gen24_sperre_nehmen(GEN24_SPERRE, 120)   # BYD_BASIS_V1: auch der Rueckweg nur unter ~/gen24.lock
    if fh is None:
        raise SystemExit('ABBRUCH: %s' % warum)
    _restore_gesperrt(orig)
    fh.close()
    print('FERTIG.')
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Lauf-Ende --restore (schreibt den Gen24) ----
    mm_lauf_ende(lambda: {'art': 'restore', 'sicherung': orig, 'betrieb': {'restore': True}}, lambda: {'gen24': MM_SAMMEL.get('restore')})
    # ---- MM_ENDE ----
    sys.exit(0)
def _restore_gesperrt(orig):
    if digest('GET', '/api/commands/Login').status_code != 200:
        raise SystemExit('ABBRUCH: Gen24-Login fehlgeschlagen.')
    w = digest('POST', '/api/config/timeofuse', payload={'timeofuse': orig.get('timeofuse', [])})
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Restore TOU ----
    mm_merke('restore', tou_http=w.status_code, tou_payload={'timeofuse': orig.get('timeofuse', [])})
    # ---- MM_ENDE ----
    print('TOU-Restore -> HTTP %d, writeSuccess: %s' % (w.status_code,
          (w.json().get('writeSuccess') if w.status_code == 200 else '-')))
    em = {k: v for k, v in (orig.get('em') or {}).items() if v is not None}
    if em:
        w2 = digest('POST', '/api/config/batteries', payload=em)
        # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Restore EM ----
        mm_merke('restore', em_http=w2.status_code, em_payload=em)
        # ---- MM_ENDE ----
        print('EM-Restore %s -> HTTP %d, writeSuccess: %s' % (list(em), w2.status_code,
              (w2.json().get('writeSuccess') if w2.status_code == 200 else '-')))
    try:
        digest('GET', '/api/commands/Logout')
    except Exception:
        pass
if '--restore' in sys.argv:
    restore()
_OHNE_DING = ohne_ding()   # OHNE_DING_V1 (v1.20): die eine Stelle -- ohne Hausakku am Platz kein Lesen, kein Schreiben, keine Meldung, rc 0
if _OHNE_DING:
    say('%s -- byd_manager %s: nichts gelesen, nichts geschrieben, nichts gemeldet' % (_OHNE_DING, VERSION))
    sys.exit(0)
_TEST = test_sperre('hausakku', hausakku_ordner()) if TEST_SPERRE else (False, None)   # TEST_SPERRE_V1: gleich nach 'Ding/Stellweg da', vor dem ersten Lesen (HA, Gen24)
if _TEST[0]:   # TEST_SPERRE_V1: ein Stellweg-Test laeuft -- nichts lesen, nichts schreiben, nichts melden, rc 0
    print(_TEST[1]); sys.stdout.flush()   # TEST_SPERRE_V1: die eine Zeile, auch mit --cron (cron.log)
    sys.exit(0)   # TEST_SPERRE_V1
# ============================================================================
# Wahrheiten holen: zeitreihe-Plan + HA (wie v0.1)
# ============================================================================
JETZT = dt.datetime.now(LOKAL)
JETZT_H = JETZT.replace(minute=0, second=0, microsecond=0)
FEHLER = []
def plan_laden():
    dateien = sorted(glob.glob(os.path.join(ZR_DIR, 'plan_*.json')))
    if not dateien:
        return None, None, 'keine plan_*.json in ~/zeitreihe/'
    pfad = dateien[-1]
    alter_min = (dt.datetime.now() - dt.datetime.fromtimestamp(os.path.getmtime(pfad))).total_seconds() / 60.0
    if alter_min > PLAN_MAX_ALTER_MIN:
        return None, alter_min, 'Plan zu alt (%.0f min > %d)' % (alter_min, PLAN_MAX_ALTER_MIN)
    with open(pfad) as f:
        return json.load(f), alter_min, None
PLAN, PLAN_ALTER, PLAN_PROBLEM = plan_laden()
try:
    HA_C = basis_ha.HA(*zugang.ha_zugang(env=E), timeout=60)
except zugang.ZugangFehlt as ex:
    raise SystemExit('ABBRUCH: %s fehlt in ~/.wp_env.' % ex)
try:   # HA_FANG_V1 (05.11.2026, Betreiber 28.10.: 'fangen'): startet HA neu oder antwortet nicht, kein Traceback -- der Lauf hat keine
    # Wahrheit, schreibt nichts und endet mit einer Zeile (rc 1); offene Fenster verfallen per Totmann wie bei 'Gen24 nicht erreichbar'
    S = {s['entity_id']: s for s in HA_C.json('/api/states')}
except Exception as _ha_ex:
    raise SystemExit('ABBRUCH: HA /api/states nicht lesbar (%s: %s) -- %s, nichts geschrieben, offene Fenster verfallen per Totmann'
                     % (type(_ha_ex).__name__, str(_ha_ex)[:120], JETZT.strftime('%d.%m. %H:%M:%S')))
S = basis_anlage.umkehren_zustaende(S)   # UMKEHREN_V1 (ANLAGE_V8): umgekehrte Messwandler des Standorts -- hier, wo die Werte hereinkommen (ausserhalb des try: ein kaputtes umkehren ist kein HA-Fehler)
def _e(schluessel):   # ROLLEN_BM_V1 (nur B)
    """ROLLEN_BM_V1 (v1.15, Zielbild E1): Schluessel -> entity_id aus ~/anlage. Eine Rolle ohne Zuordnung (Geraet fehlt am Standort)   # ROLLEN_BM_V1 (nur B)
    -> None: st()/num() liefern dann ihren Vorgabewert wie bei einem unlesbaren Sensor (SoC -1 -> fail-safe NORMALBETRIEB). Ein   # ROLLEN_BM_V1 (nur B)
    unbekannter Schluessel ist ein Programmierfehler und wirft (KeyError), nie ein stiller Rueckfall."""   # ROLLEN_BM_V1 (nur B)
    try:   # ROLLEN_BM_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_BM_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_BM_V1 (nur B)
        return None   # ROLLEN_BM_V1 (nur B)
def st(e, default=None):
    try:
        v = S[e]['state']
        return default if v in ('unknown', 'unavailable', 'none', '') else v
    except KeyError:
        return default
def num(e, default):
    try:
        return float(st(e, default))
    except (TypeError, ValueError):
        return default
SOC = num(_e('akku.soc'), -1)
FLOOR_OV = floor_ohne_vorlage_bm(S, _e('akku.floor_effektiv'))   # FLOOR_KENNWERT_BM_V1 (v1.23): None, ausser die Vorlage fehlt erklaert
FLOOR_EFF = FLOOR_OV[0] if FLOOR_OV else num(_e('akku.floor_effektiv'), 15.0)   # FLOOR_KENNWERT_BM_V1: sonst wie v1.22
FLOOR, FLOOR_QUELLE = haus_floor(FLOOR_EFF, (S.get(_e('akku.floor_effektiv')) or {}).get('attributes'),   # HAUS_FLOOR_BM_V1
                                 os.path.exists(os.path.join(DIR, 'HAUS5_OK')))
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Marke HAUS5_OK wie gelesen (haus_floor nennt sie genau dann fehlend) ----
mm_merke('marken', HAUS5_OK=FLOOR_QUELLE != 'floor_effektiv (HAUS5_OK fehlt)')
# ---- MM_ENDE ----
if FLOOR_OV:   # FLOOR_KENNWERT_BM_V1 (v1.23): ohne Vorlage gibt es keine harte Grenze aus ihren Attributen -- der Floor des Haushalts ist derselbe Wert
    FLOOR, FLOOR_QUELLE = FLOOR_EFF, 'ohne Vorlage: Floor %g %% (%s)' % FLOOR_OV
DECKEL = num(_e('akku.deckel_effektiv'), 100.0)
KAP = basis_anlage.regler_angabe('regler.byd_kapazitaet_nutzbar') or num(_e('regler.byd_kapazitaet_nutzbar'), 19.68)   # REGLER_ANGABE_V1: die Angabe des Standorts vor dem Regler
ETA = (basis_anlage.regler_angabe('regler.byd_wirkungsgrad') or num(_e('regler.byd_wirkungsgrad'), 86.4)) / 100.0   # REGLER_ANGABE_V1
VERFUEGBAR = True   # KERN_FAKTOR_V1 (30.09.2026): binary_sensor.batterie_verfuegbar stand seit BATTERIE_MODELL_V3 fest auf an (batcontrol weg); Log-Spalte bleibt
try:   # KERN_FAKTOR_V1: der Pool in denselben Einheiten wie der Verteiler (kap_plan = kap x Entladefaktor des Kerns)
    from kern_faktor import lese_entlade_faktor as _lef
    FAKTOR, FAKTOR_QUELLE = _lef(ETA)
except Exception as _kf_ex:
    FAKTOR, FAKTOR_QUELLE = ETA, 'Rueckfall eta: kern_faktor nicht ladbar (%s)' % str(_kf_ex)[:60]
# DIV180_V1 (30.09.2026): batcontrol ist abgebaut; K07_BC_WEG_V1 (v1.15): batcontrol-Modus, Abweichung und Interlock sind raus.
# VOLL_AB_WEG_V1 (16.12.2026, Bau 3 C2, STELLSCHRAUBEN DOPPELT Nr. 8): PS_BIS (Helfer byd_voll_ab, Rueckfall 15) ist weg -- seit der
# BATTERIE-POLITIK v1.1 (21.07.) las ihn keine Entscheidung mehr (nur der Mitschnitt). Rueckweg: ein --zurueck (Buendel).
AUTO_LAEDT = st(_e('auto.laedt'), 'off') == 'on'
AUTO_W = num(_e('auto.w'), 0.0) * 1000.0
BYD_ENTLAEDT_W = max(0.0, num(_e('akku.w_evcc'), 0.0))   # >0 = entlaedt
BUFFER_SOC = num(_e('auto.puffer_soc'), -1)   # evcc bufferSoc in Prozent; -1 = nicht lesbar
HAT_AUTO = basis_anlage.hat('auto')   # BAUSTEIN_BM_V1 (v1.17): Auto mit Wallbox am Standort? ohne Baustein ist evcc nicht tot, sondern nicht da (Zweitpruefer e0911g N6); Rueckweg sed -i "s/^HAT_AUTO = basis_anlage.hat('auto')/HAT_AUTO = True/" ~/byd_manager.py (= v1.16)
REVERT_MIN = clamp_revert(num(_e('regler.byd_revert_min'), REVERT_DEFAULT))
SG4_AN = st(_e('wp.sg4')) == 'on'   # VERTEILER_HALTEN_V1 (v1.8): bei laufender WP-Sitzung kein eigenes Halten
if SOC < 0:
    FEHLER.append('SoC nicht lesbar')
# Z4B_LESER_V1 (26.09.2026): die Wuensche des Verteilers fuer dieses Viertel -- wirkt nur mit ~/byd_manager/VERTEILER_OK
_HA = hausakku_quelle((S.get(_e('aus.verteiler')) or {}).get('attributes'), JETZT)   # ABSICHT_HAUSAKKU_V1: Quelle der Attribute (Dreifach-Sperre), wirft nie
VT_WUNSCH, VT_GRUND = hausakku_wunsch(_HA, JETZT)   # ABSICHT_HAUSAKKU_V1
VT_AKTIV, VT_BETRIEB = verteiler_betrieb(os.path.exists(os.path.join(DIR, 'VERTEILER_OK')), VT_WUNSCH, VT_GRUND)
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Marke VERTEILER_OK wie gelesen (schatten genau ohne Marke) ----
mm_merke('marken', VERTEILER_OK=VT_BETRIEB != 'schatten')
# ---- MM_ENDE ----
# Pool = nutzbare AC-kWh oberhalb Floor (identisch zur zeitreihe-Rechnung; KERN_FAKTOR_V1: x Entladefaktor statt x eta)
POOL = max(0.0, min(SOC - FLOOR, DECKEL - FLOOR)) / 100.0 * KAP * FAKTOR if SOC >= 0 else 0.0
FREI_KWH = max(0.0, DECKEL - SOC) / 100.0 * KAP if SOC >= 0 else 0.0   # VOLL_HORIZONT_BM_V1: Platz bis zum Ladeziel (DC-kWh)
# ============================================================================
# Entscheiden (wie v0.1)
# ============================================================================
MODUS, BEGR = 'Discharge Allowed', 'Normalbetrieb'
GEDECKT = UNGEDECKT = []
DROSSEL = None
VOLL_UM = None
WINTER_HINWEIS = ''
F_MARGE, F_INFO = None, ''          # GUETE_QUELLE_V1
VQ_MODUS, VQ_BEGR, VQ_GRUND, VQ_BETRIEB = None, '', 'nicht gerechnet (fail-safe)', 'schatten'   # VIERTEL_BM_V1
HA_NORMAL, _ew8_zus = None, ''   # EW8_HAUSAKKU_NORMAL_V1: der Text des Normalzustands, wenn er in diesem Lauf gilt (sonst None) . die Zusaetze Floor/Pool-Faktor der Begruendung
if PLAN_PROBLEM or FEHLER:
    MODUS = 'NORMALBETRIEB (Fenster loeschen)'
    BEGR = 'fail-safe: ' + '; '.join([p for p in [PLAN_PROBLEM] + FEHLER if p])
else:
    reihe = []
    for r in PLAN['reihe'][:24]:
        t = dt.datetime.fromisoformat(r['t'])
        reihe.append({'t': t, 'pv_w': r['pv_w'], 'last_w': r['last_w'], 'preis': r['preis']})
    # GUETE_QUELLE_V1 (02.09.2026): EINE Marge fuer Horizont UND Drossel aus dem P25-Band;
    # byd_ladefaktor ist nur noch der Ausfallweg (sein num()-Default 1.3 die letzte Stufe).
    LADEFAKTOR = 1.3   # v1.18 LADEFAKTOR_FEST_V1 (Div. 350): vorher max(1, min(3, num(regler.byd_ladefaktor, 1.3))) -- den Helfer gibt es in HA nicht, num() gab immer 1.3
    BAND = num(_e('regler.pv_guete_p25'), -1)
    F_MARGE, F_INFO = marge_faktor(BAND, ETA, LADEFAKTOR)
    MODUS, BEGR, GEDECKT, UNGEDECKT = entscheide(reihe, POOL, JETZT_H, F_MARGE, 1.0, FREI_KWH)
    BEGR += ' [' + F_INFO + ']'
    _hi = getattr(entscheide, 'horizont_info', None)     # DIV88_HORIZONT_V2
    if _hi and _hi[0] + 1 < _hi[1]:
        BEGR += ' [PV-Horizont %dh, %.1f kWh]' % (_hi[0] + 1, _hi[2])
    # --- VIERTEL_BM_V1 (21.09.2026, MASTER Div. 216): dieselbe Pool-Zuteilung im
    #     Abrechnungsraster -- die teuersten Defizit-VIERTEL bekommen den Pool, entschieden
    #     wird fuer das laufende Viertel. SCHARF nur mit ~/byd_manager/VIERTEL_OK (des Betreibers
    #     Akt, Muster AUTO_DECKEL_OK); ohne die Datei rechnet sie im Schatten mit und haengt
    #     eine Abweichung an die Begruendung. Jeder Fehler -> die Stunde entscheidet wie bisher.
    _vq_scharf = os.path.exists(os.path.join(DIR, 'VIERTEL_OK'))
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Marke VIERTEL_OK wie gelesen ----
    mm_merke('marken', VIERTEL_OK=_vq_scharf)
    # ---- MM_ENDE ----
    try:
        _rq, _jq, _vq_grund = viertel_reihe(PLAN, JETZT)
        if not _rq:
            VQ_GRUND = _vq_grund
            if _vq_scharf:
                VQ_BETRIEB = 'scharf-rueckfall'
        else:
            VQ_MODUS, VQ_BEGR, _vq_ged, _vq_ung = entscheide(_rq, POOL, _jq, F_MARGE, 0.25, FREI_KWH)
            VQ_BEGR = VQ_BEGR.replace('teurere Stunden', 'teurere Viertel').replace(
                'gedeckten Stunden', 'gedeckten Vierteln')
            _hq = getattr(entscheide, 'horizont_info', None)
            if _hq and _hq[0] + 1 < _hq[1]:
                VQ_BEGR += ' [PV-Horizont %.2f h, %.1f kWh]' % ((_hq[0] + 1) / 4.0, _hq[2])
            VQ_GRUND = 'ok'
            if _vq_scharf:
                VQ_BETRIEB = 'scharf'
                _vq_stunde = MODUS
                MODUS, GEDECKT, UNGEDECKT = VQ_MODUS, _vq_ged, _vq_ung
                BEGR = '[Viertel] ' + VQ_BEGR + ' [' + F_INFO + ']'
                if VQ_MODUS != _vq_stunde:
                    BEGR += ' [Stunde: %s]' % _vq_stunde
            elif VQ_MODUS != MODUS:
                BEGR += ' [Viertel: %s]' % VQ_MODUS
    except Exception as _vq_ex:
        VQ_MODUS, VQ_GRUND = None, 'fehler: %s' % str(_vq_ex)[:80]
        if _vq_scharf:
            VQ_BETRIEB = 'scharf-rueckfall'
    # --- /VIERTEL_BM_V1
    _ew8_b0 = BEGR   # EW8_HAUSAKKU_NORMAL_V1: die Begruendung vor den Zusaetzen Floor und Pool-Faktor (die zwei Bloecke darunter haengen nur an)
    if FLOOR != FLOOR_EFF or 'unlesbar' in FLOOR_QUELLE or 'ausserhalb' in FLOOR_QUELLE or 'ohne Vorlage' in FLOOR_QUELLE:   # HAUS_FLOOR_BM_V1: sichtbar, wenn er wirkt oder klemmt; FLOOR_KENNWERT_BM_V1: und der Ersatz
        BEGR += ' [Floor: ' + FLOOR_QUELLE + ']'
    if not FAKTOR_QUELLE.startswith('OK'):   # KERN_FAKTOR_V1: sichtbar, wenn der Pool auf eta zurueckfaellt
        BEGR += ' [Pool-Faktor: ' + FAKTOR_QUELLE[:60] + ']'
    _ew8_zus = BEGR[len(_ew8_b0):]   # EW8_HAUSAKKU_NORMAL_V1: genau die Zusaetze Floor/Pool-Faktor -- sie bleiben im Normalzustand wahr und stehen dort weiter
    vu = (PLAN.get('kennzahlen') or {}).get('voll_um')
    if vu:
        VOLL_UM = dt.datetime.fromisoformat(vu)
    MODUS, _halten_zusatz = halten_entscheid(MODUS, VT_AKTIV, SG4_AN)   # VERTEILER_HALTEN_V1 (v1.8)
    BEGR += _halten_zusatz
    # BATTERIE-POLITIK v1.1 (Betreiber 21.07.): proportional statt 15-Uhr-Ziel (PS_BIS weg seit VOLL_AB_WEG_V1).
    # f = Prognose-Vertrauen -- seit v1.2 F_MARGE aus dem P25-Band.
    DROSSEL, DROSSEL_INFO = drossel_proportional(SOC, DECKEL, KAP, reihe, F_MARGE)
    if VT_AKTIV:   # Z4B_LESER_V1: die Drossel des Plans (kennt WP und Auto) statt der eigenen Rechnung auf PLAN48
        DROSSEL, DROSSEL_INFO = VT_WUNSCH['drossel_w'], VT_WUNSCH['drossel_grund']
    if DROSSEL and MODUS == 'Discharge Allowed':
        MODUS = 'Limit Battery Charge'
        BEGR = DROSSEL_INFO + ' - ' + BEGR
    preise = [s['preis'] for s in reihe]
    if preise and max(preise) - min(preise) >= 0.08:
        WINTER_HINWEIS = ('Netzlade-Kandidat (Spread %.1f ct) - SOMMER: GESPERRT'
                          % ((max(preise) - min(preise)) * 100))
    MODUS, DROSSEL, BEGR, HA_NORMAL = hausakku_normal_wahl(VT_BETRIEB, MODUS, DROSSEL, BEGR, _ew8_zus, _HA)   # EW8_HAUSAKKU_NORMAL_V1: VERTEILER_OK da, aber kein Wunsch -> der Normalzustand des Katalogs statt der eigenen Rechnung (die bleibt Zeuge); sonst unveraendert. F1 folgt unveraendert darunter; der Auto-Deckel bekommt im Normalzustand kein Budget (hausakku_normal_ad)
# F1 Auto-Sperre (Overlay - unabhaengig vom Modus)
# bufferSoc-SOFT (Betreiber 20.07., V2_EVCC_API_REFERENZ): oberhalb des evcc-bufferSoc
# darf die BYD weiter entladen; Fallback ABSOLUT (konservativ) wenn bufferSoc nicht lesbar.
AUTO_SPERRE = AUTO_LAEDT
SPERRE_ART = ''
if AUTO_LAEDT:
    if BUFFER_SOC > 0 and SOC >= 0:
        if SOC > BUFFER_SOC:
            AUTO_SPERRE = False
            SPERRE_ART = 'soft:frei (SoC %.0f > buffer %.0f)' % (SOC, BUFFER_SOC)
        else:
            SPERRE_ART = 'soft:Sperre (SoC %.0f <= buffer %.0f)' % (SOC, BUFFER_SOC)
    else:
        SPERRE_ART = 'absolut (bufferSoc nicht lesbar)'
# AUTO_DECKEL_V1 (21.09.2026) --------------------------------------------------------
# Deckel statt Sperre. SCHARF nur mit ~/byd_manager/AUTO_DECKEL_OK (des Betreibers Akt, Muster
# SCHARF_OK) -- ohne die Datei gilt F1 wie bisher, der Deckel rechnet im Schatten mit.
# Jeder Fehler hier faellt auf F1 zurueck: AUTO_SPERRE/SPERRE_ART werden erst zuletzt gesetzt.
AD_W, AD_GRUND, AD_FENSTER_W, AD_BETRIEB, EVCC_TOT = None, '-', None, 'schatten', False
AUTO_DAUER_MIN = auto_dauer_min(AUTO_LAEDT, st(_e('auto.rest_dauer')),   # DECKEL_DAUER_V1
                                st(_e('auto.rest_kwh')), st(_e('auto.w')))
auto_deckel.rest = None
try:
    _ad_scharf = os.path.exists(os.path.join(DIR, 'AUTO_DECKEL_OK'))
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Marke AUTO_DECKEL_OK wie gelesen ----
    mm_merke('marken', AUTO_DECKEL_OK=_ad_scharf)
    # ---- MM_ENDE ----
    EVCC_TOT = HAT_AUTO and (st(_e('auto.laedt')) is None
                             or st(_e('auto.w')) is None)   # Div. 191: tot ist nicht "kein Auto" . BAUSTEIN_BM_V1: ohne Baustein auto nie tot
    AD_W, AD_GRUND = auto_deckel(   # v1.5 OHNE_REGLER_V1: die Freigabe rechnet der Verteiler (Attribut auto_frei, Schluessel wie der Regler)
        hausakku_auto_frei(_HA, ((S.get(_e('aus.verteiler')) or {}).get('attributes') or {}).get('auto_frei')),   # ABSICHT_HAUSAKKU_V1
        JETZT, SOC, KAP, FAKTOR, REVERT_MIN, dauer_min=AUTO_DAUER_MIN)   # KERN_FAKTOR_V1 . DECKEL_DAUER_V1
    hausakku_ad(_HA, (AD_W, AD_GRUND), JETZT, SOC, KAP, FAKTOR, REVERT_MIN, AUTO_DAUER_MIN)   # ABSICHT_HAUSAKKU_V1: der andere Weg im Schatten, wirft nie
    AD_W, AD_GRUND = hausakku_normal_ad(_HA, HA_NORMAL, AD_W, AD_GRUND)   # EW8_HAUSAKKU_NORMAL_V1: im Normalzustand kein Auto-Budget (auto_frei zaehlt ohne guten Plan nicht) -> Auto-Deckel 'scharf-rueckfall', es gilt F1; sonst unveraendert
    _ad_txt = ('%.0f W' % AD_W) if AD_W is not None else '-'
    if not _ad_scharf:
        if AUTO_LAEDT:
            SPERRE_ART = (SPERRE_ART + ' | Deckel-Schatten ' + _ad_txt + ' (' + AD_GRUND + ')')[:200]
    elif AD_W is None:
        AD_BETRIEB = 'scharf-rueckfall'
        if AUTO_LAEDT:
            SPERRE_ART = (SPERRE_ART + ' | Deckel-Rueckfall: ' + AD_GRUND)[:200]
    else:
        AD_BETRIEB = 'scharf'
        if AUTO_LAEDT or EVCC_TOT:
            _fw = AD_W if AD_W < 9900.0 else None           # darueber: die Geraetegrenze liegt tiefer
            _sa = ('deckel %s (%s%s)' % (_ad_txt if _fw is not None else 'frei', AD_GRUND,
                                          ', evcc tot' if EVCC_TOT else ''))[:200]
            AD_FENSTER_W, AUTO_SPERRE, SPERRE_ART = _fw, False, _sa
except Exception as _ad_ex:
    AD_FENSTER_W, AD_BETRIEB = None, 'fehler: %s' % str(_ad_ex)[:80]
hausakku_kanal(_HA)   # ABSICHT_HAUSAKKU_V1: Status und Fehlerkanal ~/treiber/hausakku/kanal.json (nur Aufruf scharf), wirft nie
# ENTLADE_BM_V1 (21.09.2026) -- Ladekette Stufe B: die Watt-Grenze des Entlade-Reglers.
# SCHARF nur mit ~/byd_manager/ENTLADE_OK (des Betreibers Akt, Muster AUTO_DECKEL_OK). Jeder Fehler
# hier: kein Regler-Fenster, der Auto-Deckel bleibt wie er war.
ER_W, ER_GRUND, ER_BETRIEB, DM_QUELLE = None, '-', 'schatten', 'Auto-Deckel'
try:
    ER_W, ER_GRUND = None, 'Entlade-Regler abgebaut (OHNE_REGLER_V1, 30.09.) -- im Rueckfall kein Regler-Fenster'   # v1.5
    if VT_AKTIV:   # Z4B_LESER_V1: die Grenze des Plans statt der des Entlade-Reglers; die Kombi bleibt dieselbe
        ER_W, ER_GRUND = VT_WUNSCH['grenze_w'], '[Verteiler] ' + VT_WUNSCH['grenze_grund']
    AD_FENSTER_W, ER_BETRIEB, DM_QUELLE = entlade_kombi(
        MODUS, AUTO_SPERRE, AD_FENSTER_W, ER_W, os.path.exists(os.path.join(DIR, 'ENTLADE_OK')))
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Marke ENTLADE_OK wie gelesen (entlade_kombi: schatten genau ohne Marke) ----
    mm_merke('marken', ENTLADE_OK=ER_BETRIEB != 'schatten')
    # ---- MM_ENDE ----
    if DM_QUELLE == 'Entlade-Regler' and VT_AKTIV:
        DM_QUELLE = 'Verteiler'
    if DM_QUELLE in ('Entlade-Regler', 'Verteiler'):
        BEGR = '[%s] GRENZE %.0f W - %s' % ('Verteiler' if DM_QUELLE == 'Verteiler' else 'Regler', ER_W, BEGR)
    elif ER_W is not None and ER_BETRIEB == 'schatten':
        BEGR = BEGR + ' [Regler-Schatten: %.0f W]' % ER_W
except Exception as _er_ex:
    ER_W, ER_BETRIEB, DM_QUELLE = None, 'fehler: %s' % str(_er_ex)[:80], 'Auto-Deckel'
if VT_AKTIV:                                          # Z4B_LESER_V1: sichtbar im Log, nur wenn scharf
    BEGR += ' [Verteiler: %s]' % VT_GRUND
elif VT_BETRIEB.startswith('scharf-rueckfall'):
    BEGR += ' [Verteiler-Rueckfall: %s]' % VT_GRUND
RISIKO_W = BYD_ENTLAEDT_W if (AUTO_LAEDT and BYD_ENTLAEDT_W > 100) else 0.0
# Was tut v1 am Gen24? (Klartext, fuer Log + Sensor)
FENSTER = fenster_bauen(MODUS, AUTO_SPERRE, DROSSEL, JETZT, REVERT_MIN, AD_FENSTER_W)   # AUTO_DECKEL_V1
WUERDE, FENSTER_FELD = wuerde_und_fenster(MODUS, AUTO_SPERRE, DROSSEL, AD_FENSTER_W, DM_QUELLE, FENSTER, REVERT_MIN)   # FENSTER_FELD_V1
# NETZLADEN_BM_V1 (v1.9): der Netzlade-Wunsch des Verteilers -- wirkt nur mit ~/byd_manager/NETZLADEN_OK
NL_BETRIEB, NL_GRUND = 'aus', '-'
try:
    FENSTER, NL_BETRIEB, NL_GRUND = netzladen_entscheid(FENSTER, VT_WUNSCH, VT_AKTIV, os.path.exists(os.path.join(DIR, 'NETZLADEN_OK')),
                                                        SG4_AN, AUTO_LAEDT, SOC, DECKEL, MODUS, JETZT, REVERT_MIN)
    # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Marke NETZLADEN_OK direkt nach dem Lesen (nicht aus dem Ergebnis ableitbar) ----
    mm_merke('marken', NETZLADEN_OK=os.path.exists(os.path.join(DIR, 'NETZLADEN_OK')))
    # ---- MM_ENDE ----
    if NL_BETRIEB == 'scharf':
        WUERDE, FENSTER_FELD = netzladen_text_feld(NL_GRUND, FENSTER)   # FENSTER_FELD_V1
    if NL_BETRIEB != 'aus':
        BEGR = '[Netzladen %s: %s] %s' % (NL_BETRIEB, NL_GRUND, BEGR)
except Exception as _nl_ex:
    NL_BETRIEB, NL_GRUND = 'fehler', str(_nl_ex)[:80]
    BEGR = '[Netzladen fehler: %s] %s' % (NL_GRUND, BEGR)
# TOTMANN_DYN_V1 (v1.16): die Laenge des Totmanns nach dem, was ein toter Manager kosten wuerde
TM_MIN, TM_GRUND = REVERT_MIN, 'Revert-Regler'
try:
    TM_MIN, TM_GRUND = totmann_min(FENSTER, globals().get('reihe') if not (PLAN_PROBLEM or FEHLER) else None, JETZT, POOL, REVERT_MIN,
                                   AUTO_LAEDT or EVCC_TOT or SG4_AN)   # Zweitpruefer e0911j M1: evcc tot ist nicht 'kein Auto' (Div. 191); bei laufender WP kurz
    if TM_MIN != REVERT_MIN:
        FENSTER = fenster_bauen(MODUS, AUTO_SPERRE, DROSSEL, JETZT, TM_MIN, AD_FENSTER_W)
        WUERDE, FENSTER_FELD = wuerde_und_fenster(MODUS, AUTO_SPERRE, DROSSEL, AD_FENSTER_W, DM_QUELLE, FENSTER, TM_MIN)
except Exception as _tm_ex:
    TM_MIN, TM_GRUND = REVERT_MIN, 'Revert-Regler (Totmann unlesbar: %s)' % str(_tm_ex)[:60]
    FENSTER = fenster_bauen(MODUS, AUTO_SPERRE, DROSSEL, JETZT, REVERT_MIN, AD_FENSTER_W) if not any(f.get('ScheduleType') == 'CHARGE_MIN' for f in FENSTER) else FENSTER
# ============================================================================
# SPERRE (--scharf + SCHARF_OK) + Schreiben
# ============================================================================
BETRIEB = 'schatten'
GESCHRIEBEN = '-'
if SCHARF_FLAG:
    if not os.path.exists(SCHARF_OK_DATEI):
        BETRIEB = 'scharf-wartet-freigabe'      # Betreiber: touch ~/byd_manager/SCHARF_OK
    else:
        BETRIEB = 'scharf'
        GESCHRIEBEN = gen24_schreiben(FENSTER)
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Stand schreibfehler.json vor dem Lauf (schreibfehler_folge liest und schreibt ihn) ----
mm_merke('dateien_vorher', schreibfehler=mm_datei(os.path.join(DIR, 'schreibfehler.json')))
# ---- MM_ENDE ----
SF_FOLGE, SF_LETZTER, SF_SEIT = schreibfehler_folge(os.path.join(DIR, 'schreibfehler.json'), BETRIEB, GESCHRIEBEN, JETZT)   # SCHREIBFEHLER_V1 (v1.8)
if _TEST[1]:   # TEST_SPERRE_V1: eine Test-Datei, die nicht gilt, haelt nie an -- ihr Grund steht in der Begruendung (Ausgabe, log.csv, MQTT)
    BEGR = '%s [%s]' % (BEGR, _TEST[1])   # TEST_SPERRE_V1
# ============================================================================
# Ausgabe + Recorder-CSV
# ============================================================================
say('== byd_manager %s [%s]  %s ==' % (VERSION, BETRIEB, JETZT.strftime('%d.%m. %H:%M')))
say('Plan: %s | SoC %.0f%% Floor %.0f Deckel %.0f Pool %.1f kWh verfuegbar=%s | Revert %d min | %s'
    % (('%.0f min alt' % PLAN_ALTER) if PLAN_ALTER is not None else 'FEHLT',
       SOC, FLOOR, DECKEL, POOL, VERFUEGBAR, REVERT_MIN, TM_GRUND))   # TOTMANN_DYN_V1
say('Pool-Faktor: %.3f (%s)' % (FAKTOR, FAKTOR_QUELLE))   # KERN_FAKTOR_V1
say('ENTSCHEIDUNG: %s' % MODUS)
say('  Begruendung: %s' % BEGR)
say('  %s %s' % ('geschrieben:' if BETRIEB == 'scharf' else 'wuerde tun: ',
                 GESCHRIEBEN if BETRIEB == 'scharf' else WUERDE))
if GEDECKT:
    say('  gedeckte Defizit-Stunden: ' + ', '.join(
        '%s(%.3f)' % (d['t'].strftime('%H:%M'), d['preis']) for d in GEDECKT[:6]))
if UNGEDECKT:
    say('  ungedeckt bleiben: ' + ', '.join(
        '%s(%.3f)' % (d['t'].strftime('%H:%M'), d['preis']) for d in UNGEDECKT[:6]))
if AUTO_LAEDT:
    say('  AUTO LAEDT (%.1f kW) -> %s%s' % (AUTO_W / 1000.0, SPERRE_ART or 'Sperre aktiv',
        '; BYD entlaedt REAL %.0f W ins Auto (F1-Risiko bewiesen!)' % RISIKO_W if RISIKO_W else ''))
say('  AUTO-DECKEL [%s]: %s (%s)' % (AD_BETRIEB, ('%.0f W' % AD_W) if AD_W is not None else '-',
                                       AD_GRUND))                       # AUTO_DECKEL_V1
say('  VIERTEL [%s]: %s (%s)' % (VQ_BETRIEB, VQ_MODUS or '-', VQ_GRUND))   # VIERTEL_BM_V1
say('  REGLER [%s]: %s (%s)' % (ER_BETRIEB, ('%.0f W' % ER_W) if ER_W is not None else '-',
                                 ER_GRUND))                       # ENTLADE_BM_V1
say('  VERTEILER [%s]: Drossel %s . Grenze %s (%s)' % (VT_BETRIEB,              # Z4B_LESER_V1
    ('%.0f W' % VT_WUNSCH['drossel_w']) if VT_WUNSCH and VT_WUNSCH['drossel_w'] is not None else '-',
    ('%.0f W' % VT_WUNSCH['grenze_w']) if VT_WUNSCH and VT_WUNSCH['grenze_w'] is not None else 'frei', VT_GRUND))
if HA_NORMAL:   # EW8_HAUSAKKU_NORMAL_V1
    say('  OHNE GUTEN PLAN: %s' % HA_NORMAL)   # EW8_HAUSAKKU_NORMAL_V1
if WINTER_HINWEIS:
    say('  ' + WINTER_HINWEIS)
logdatei = os.path.join(DIR, 'log.csv')
KOPF = ['ts', 'betrieb', 'modus_plan', 'wuerde', 'geschrieben', 'begruendung', 'drossel_w',
        'revert_min', 'auto_laedt', 'auto_w', 'byd_entlaedt_w_bei_ladung', 'sperre_art',
        'interlock', 'soc', 'floor', 'deckel', 'pool_kwh', 'verfuegbar', 'batcontrol_modus',
        'batcontrol_blocked', 'abweichung', 'plan_alter_min', 'fehler']
if os.path.exists(logdatei):                     # Schema-Wechsel -> alte Datei rotieren
    with open(logdatei) as _f:
        _alt = _f.readline().strip().split(',')
    if _alt != KOPF:
        os.rename(logdatei, os.path.join(DIR, 'log_alt_bis_%s.csv'
                                         % JETZT.strftime('%Y%m%d_%H%M')))
neu = not os.path.exists(logdatei)
with open(logdatei, 'a', newline='') as f:
    w = csv.writer(f)
    if neu:
        w.writerow(KOPF)
    w.writerow([JETZT.isoformat(), BETRIEB, MODUS, WUERDE, GESCHRIEBEN, BEGR,
                round(DROSSEL, 0) if DROSSEL else '', TM_MIN,   # TOTMANN_DYN_V1: der Totmann des geschriebenen Fensters
                int(AUTO_LAEDT), round(AUTO_W, 0), round(RISIKO_W, 0), SPERRE_ART, '-',   # K07_BC_WEG_V1: Spalten interlock, batcontrol_*, abweichung bleiben (Kopf gleich), Wert '-'
                SOC, FLOOR, DECKEL, round(POOL, 2), int(VERFUEGBAR), '-', '-',
                '-', round(PLAN_ALTER, 0) if PLAN_ALTER is not None else '',
                PLAN_PROBLEM or ';'.join(FEHLER)])
# ============================================================================
# MQTT (Discovery wie zeitreihe; expire_after 2400 = Watchdog "kein Lauf > 40 min")
# ============================================================================
if E.get('MQTT_USER') and '--no-mqtt' not in sys.argv:
    try:
        _nachr = []
        basis = {'state_topic': 'byd_manager/state', 'json_attributes_topic': 'byd_manager/attr',
                 'expire_after': 2400, 'device': {'identifiers': ['byd_manager'],
                 'name': 'BYD Manager', 'manufacturer': 'LXC107'}}
        defs = [('modus', 'BYD Manager Modus', '{{ value_json.modus }}', None),
                ('drossel', 'BYD Manager Drossel', '{{ value_json.drossel_w | default(0, true) | round(0) }}', 'W'),
                ('pool', 'BYD Manager Pool', '{{ value_json.pool_kwh }}', 'kWh')]
        for uid, name, tpl, unit in defs:
            cfg = dict(basis, name=name, unique_id='byd_manager_' + uid, value_template=tpl)
            if unit:
                cfg['unit_of_measurement'] = unit; cfg['state_class'] = 'measurement'
            _nachr.append(('homeassistant/sensor/byd_manager/%s/config' % uid, json.dumps(cfg), True))
        _nachr.append(('byd_manager/state', json.dumps({'modus': MODUS,
            'drossel_w': (round(DROSSEL, 0) if DROSSEL else 0), 'pool_kwh': round(POOL, 2)}), True))
        _nachr.append(('byd_manager/attr', json.dumps({
            'betrieb': BETRIEB, 'version': VERSION, 'wuerde': WUERDE, 'fenster': FENSTER_FELD,   # FENSTER_FELD_V1
            'geschrieben': GESCHRIEBEN, 'revert_min': TM_MIN, 'revert_regler_min': REVERT_MIN, 'totmann_grund': TM_GRUND, 'begruendung': BEGR,
            'drossel_w': DROSSEL, 'auto_sperre': AUTO_SPERRE, 'auto_w': round(AUTO_W, 0),
            'risiko_byd_ins_auto_w': round(RISIKO_W, 0), 'pool_kwh': round(POOL, 2),
            'sperre_art': SPERRE_ART, 'evcc_buffer_soc': BUFFER_SOC,
            'winter_hinweis': WINTER_HINWEIS,
            'marge_f': (round(F_MARGE, 3) if F_MARGE is not None else None), 'marge_quelle': F_INFO,
            'plan_alter_min': round(PLAN_ALTER, 0) if PLAN_ALTER is not None else None,
            'auto_deckel_w': (round(AD_W, 0) if AD_W is not None else None),   # AUTO_DECKEL_V1
            'auto_deckel_grund': AD_GRUND, 'auto_deckel_betrieb': AD_BETRIEB, 'evcc_tot': EVCC_TOT,
            'auto_laedt': AUTO_LAEDT, 'auto_dauer_min': (round(AUTO_DAUER_MIN, 1) if AUTO_DAUER_MIN is not None else None),   # DECKEL_DAUER_V1
            'auto_rest_kwh': (round(auto_deckel.rest, 3) if getattr(auto_deckel, 'rest', None) is not None else None),
            'auto_soc_bei': SOC, 'auto_kwh_je_pct': round(KAP * FAKTOR / 100.0, 4),
            'viertel_betrieb': VQ_BETRIEB, 'viertel_modus': VQ_MODUS,   # VIERTEL_BM_V1
            'viertel_grund': VQ_GRUND,
            'regler_betrieb': ER_BETRIEB, 'regler_grund': ER_GRUND,   # ENTLADE_BM_V1
            'regler_w': (round(ER_W, 0) if ER_W is not None else None),
            'verteiler_betrieb': VT_BETRIEB, 'verteiler_grund': VT_GRUND,   # Z4B_LESER_V1
            'verteiler_drossel_w': (VT_WUNSCH or {}).get('drossel_w'), 'verteiler_grenze_w': (VT_WUNSCH or {}).get('grenze_w'),
            'schreibfehler_folge': SF_FOLGE, 'schreibfehler_letzter': SF_LETZTER, 'schreibfehler_seit': SF_SEIT,   # SCHREIBFEHLER_V1
            'sg4_an': SG4_AN,   # VERTEILER_HALTEN_V1
            'lauf': JETZT.isoformat()}), True))
        publish.mqtt_senden(E, _nachr)
        # ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 MQTT gesendet ----
        mm_merke('mqtt', status='gesendet')
        # ---- MM_ENDE ----
        say(); say('MQTT: 3 Sensoren publiziert (sensor.byd_manager_*).')   # K07_BC_WEG_V1: abweichung raus
    except Exception as ex:
        say('MQTT fehlgeschlagen (CSV-Log lief trotzdem): %s' % ex)
else:
    say(); say('MQTT: keine Creds/--no-mqtt -> nur CSV-Log (~/byd_manager/).')
# ---- MM_ANFANG: MANAGER_MITSCHNITT_V1 Lauf-Ende (jeder Lauf mit Ding, der entschieden hat: schatten, scharf, wartet, fail-safe) ----
mm_lauf_ende(mm_eingang, mm_ausgang, JETZT)
# ---- MM_ENDE ----
