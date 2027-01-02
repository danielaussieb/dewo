#!/usr/bin/env python3
"""verteiler.py -- Einstiegspunkt des Verteilers (TEILER_V1, 16.10.2026, UMBAU_PLAN S5.0-5.3).

Der Code steht in ~/verteiler_teile/v80/vt_NN_*.py und laeuft hier in EINEM Namensraum, in der Reihenfolge von _VT_TEILE (wie
die alte Datei von oben nach unten). Hier stehen: Importe, VERSION, die Schalter bis V67 (Rueckweg je Schalter: sed -i auf DIESE Datei; die Schalter ab V68
stehen bei ihrem Code im Teil, die Rueckweg-Zeile dort: RAUM_VORSCHAU vt_01,
WEITSICHT MITTE SUCHE2 HOLZ_BRUTTO PREIS_GETRENNT BRUECKE_MAX STOPP_PLATZ NETZ_WP STOPP_PLATZ2 vt_02, Z4_WAERME vt_03, ATTR_SCHLANK FEST_ANZEIGE vt_05, FEST_LAEUFT_AB vt_06, HK_AUS_ZEIGEN AKKU_VOR_WP AUFHEIZ_V3 HOLZ_HAUS vt_02, STERNE EINSCHALTEN vt_07, AUFHEIZ_HALT vt_02, SCHICHT_START vt_02, D2_PERSPEKTIVE vt_03, D2_GRUND_STATUS D2_SPITZE_GRUND vt_03, B2_TOLERANZ vt_01), main(). Selbsttest und Attrappe: verteiler_test.py im selben Ordner (nur mit --selftest geladen). Der alte Kopf mit der
Aenderungschronik: KOPF.md dort. Jede Fassung hat ihren Ordner; der Tausch ist ein mv dieser Datei. Aufruf wie bisher:
--apply, --cron, --probe, --selftest, --ohne-tibber.
"""
import os, sys, json, time, math, csv, argparse, datetime as dt
_VT_START = time.time()   # PLAN_FRIST_V1: ab hier laeuft die Frist (auch das Laden der Teile zaehlt)
from zoneinfo import ZoneInfo
import importlib.machinery as _vt_iml   # VORAB_V1
import importlib.util as _vt_ilu   # ANLAGE_ROLLEN_V1 (V103): Rollen statt Namen -- ent('<schluessel>') aus basis/anlage.py neben dieser Datei
def _vt_absicht_fehler(grund, version=None):   # ABSICHT_FEHLER_V1 (V129, 28.11.2026, Buendel e0312c)
    """ABSICHT_FEHLER_V1: die Absicht eines scharfen Laufs, der ohne Plan endet (Lade-Fehler, unbekanntes Ziel, jeder FEHLER-Weg von main): status FEHLER,
    echter Zeitstempel, keine Stellwege -- sie ueberschreibt die alte, nie bleibt eine alte OK-Absicht bis zu ihrer Frist liegen (Leser: status UND
    plan_status OK UND frisch, sonst Normalzustand; basis/treiber.py absicht_lesen). Dieselben Felder wie absicht_bilden (vt_08). -> dict, wirft nie."""
    g_ = str(grund).replace('\n', ' ')
    return {'fassung': 'ABSICHT_V1', 'verteiler': version, 'stand': dt.datetime.now(ZoneInfo('Europe/Berlin')).isoformat(timespec='seconds'),
            'status': ('FEHLER: kein Plan -- %s' % g_)[:200], 'plan_status': ('FEHLER: %s' % g_)[:200], 'stellwege': {}}


def _vt_absicht_fehler_schreiben(grund, version=None, anlage=None):   # ABSICHT_FEHLER_V1 (V129)
    """ABSICHT_FEHLER_V1 ohne die Teile (sie liessen sich nicht laden, oder basis/anlage.py fehlt): wie absicht_ausgeben (vt_08) -- ~/verteiler/absicht.json
    atomar und der eigene Sensor unavailable (Entity aus dem Katalog, ohne Katalog nur die Datei; HASS_URL/HASS_TOKEN aus der Umgebung). -> eine Zeile,
    wirft nie."""
    teile = []; ab = _vt_absicht_fehler(grund, version)
    try:
        pf = os.path.join(os.path.expanduser('~'), 'verteiler', 'absicht.json')
        with open(pf + '.neu', 'w', encoding='utf-8') as fh:
            json.dump(ab, fh, ensure_ascii=True, sort_keys=True); fh.write('\n'); fh.flush(); os.fsync(fh.fileno())
        os.replace(pf + '.neu', pf)
        teile.append('absicht.json %d B' % os.path.getsize(pf))
    except Exception as e_:
        teile.append(('Datei FEHLER %s: %s' % (type(e_).__name__, e_))[:120])
    try:
        import urllib.request
        eid = (anlage.katalog()['eintraege'].get('aus.absicht') or {}).get('eid') if anlage is not None else None
        url = os.environ.get('HASS_URL', '').rstrip('/'); tok = os.environ.get('HASS_TOKEN', '')
        if not (eid and url and tok):
            raise RuntimeError('HASS_URL/HASS_TOKEN oder aus.absicht im Katalog fehlt')
        body = json.dumps({'state': 'unavailable', 'attributes': dict(ab, friendly_name='Absicht (Verteiler)', icon='mdi:directions-fork')}).encode()
        rq = urllib.request.Request((str(os.environ.get('ZUSTAND_URL') or '').strip().rstrip('/') or url) + '/api/states/' + eid, data=body, method='POST', headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})   # ZUSTAND_URL_V1 (V138): auch der Fehlerweg schreibt ueber das Schreibtor der App, sonst die eigene Adresse
        with urllib.request.urlopen(rq, timeout=20) as r_:
            r_.read(); teile.append('%s HTTP %s' % (eid, r_.status))
    except Exception as e_:
        teile.append(('Sensor FEHLER %s: %s' % (type(e_).__name__, e_))[:120])
    return ' . '.join(teile)


NEUSTART_ABSICHT = True   # NEUSTART_ABSICHT_V1 (26.12.2026): Rueckweg sed -i 's/^NEUSTART_ABSICHT = True/NEUSTART_ABSICHT = False/' ~/verteiler.py -- jeder Lauf ohne Plan ueberschreibt die Absicht
NEUSTART_ABSICHT_S = 600.0       # so lange nach dem Start von Home Assistant fehlen noch Werte
NEUSTART_ABSICHT_MIN = 30.0      # aelter gilt sie auch den Treibern nicht mehr (basis/treiber.py FRISCH_MIN): bleibt Home Assistant weg, geht alles in die Grundstellung wie bisher


def ha_jung(jetzt_s, seit):
    """NEUSTART_ABSICHT_V1: ist Home Assistant erst so kurz da, dass noch Werte fehlen? seit: Unix-Sekunden oder None (unbekannt: nein). Wirft nie."""
    try:
        return NEUSTART_ABSICHT and 0 <= jetzt_s - float(seit) < NEUSTART_ABSICHT_S
    except (TypeError, ValueError):
        return False


def absicht_bleibt(pfad, ha, jetzt_s, seit=None):
    """NEUSTART_ABSICHT_V1: faellt ein Neustart von Home Assistant in den Lauf, gibt es keinen Plan -- die FEHLER-Absicht stellte dann alle Geraete fuer 1 bis 3 Minuten in die
    Grundstellung und gleich wieder zurueck (Waermepumpe aus und an). In diesem einen Fall bleibt die letzte gute Absicht liegen, mit ihrem alten Zeitstempel. -> Grund oder
    None (ueberschreiben wie bisher). seit: seit wann HA verbunden ist (Unix-Sekunden, von der App; auch nach einem Neustart nur der App). Nie die Absicht einer Anlage, die sich
    seither geaendert hat. Stellwege, deren Zeilen frueher enden, gehen frueher als nach 30 min in die Grundstellung. Wirft nie."""
    try:
        with open(pfad, encoding='utf-8') as fh:
            a = json.load(fh)
        t_ = dt.datetime.fromisoformat(str(a['stand']))
        gut = all(str(a.get(k_)) == 'OK' or str(a.get(k_)).startswith('OK ') for k_ in ('status', 'plan_status')) and t_.tzinfo is not None
        if not NEUSTART_ABSICHT or not gut or not -300.0 <= jetzt_s - t_.timestamp() <= NEUSTART_ABSICHT_MIN * 60:
            return None
        if os.path.getmtime(os.path.join(_VT_ANLAGE.ordner(), 'anlage.json')) >= t_.timestamp():
            return None
        if getattr(ha, 'weg', False) is True:
            return 'Home Assistant antwortet nicht'
        if ha_jung(jetzt_s, seit):
            return 'Home Assistant ist gerade erst gestartet'
        try:
            x = ha.r.get(ha.url + '/api/config', headers=ha.h, timeout=5)
            if x.status_code >= 500:
                return 'Home Assistant antwortet nicht'
            return 'Home Assistant startet gerade' if x.status_code == 200 and str(x.json().get('state') or 'RUNNING') != 'RUNNING' else None
        except ha.r.exceptions.RequestException:
            return 'Home Assistant antwortet nicht'
    except Exception:
        return None


def absicht_blind(pfad, neu, ha, jetzt_s, seit=None):
    """NEUSTART_ABSICHT_V1: gleich nach dem Start von Home Assistant antwortet es schon, Geraete fehlen aber noch. Der Plan daraus steht auf OK und stellte sie doch um (Akku halten ->
    frei, Waermepumpe gesperrt). Fehlt in der neuen Absicht etwas, das in der letzten guten noch da war, bleibt die alte liegen, und der Lauf endet mit rc 2: die Kette laeuft bald noch einmal.
    -> was fehlt, oder None. Was schon vorher fehlte, aendert nichts. Wirft nie."""
    try:
        if not absicht_bleibt(pfad, ha, jetzt_s, seit):
            return None
        with open(pfad, encoding='utf-8') as fh:
            alt = json.load(fh)
        ok_ = lambda x: isinstance(x, dict) and str(x.get('status')).startswith('OK')
        def fehlt_(a):   # die Teile des Status, die einen Ausfall nennen, ohne Zahlen
            t_ = ''.join(c_ for c_ in str(a.get('plan_status')) if not c_.isdigit()).replace(' . ', ' \u00b7 ').replace('; ', ' \u00b7 AUSFALL: ').replace('unknown', 'unavailable')
            return [x.strip() for x in t_.split(' \u00b7 ') if 'AUSFALL' in x or x.strip().startswith('Der Ladestand ')]
        if not ok_(neu):
            return 'Plan nicht OK'
        weg_ = [n_ for n_, s_ in (alt.get('stellwege') or {}).items() if ok_(s_) and not ok_((neu.get('stellwege') or {}).get(n_))]
        return (', '.join(weg_ + [x for x in fehlt_(neu) if x not in fehlt_(alt)]))[:160] or None
    except Exception:
        return None


_VT_HEIM = os.path.dirname(os.path.realpath(globals().get('__file__') or os.path.join(os.path.expanduser('~'), 'verteiler.py')))
_VT_ANLAGE_PY = next((p_ for p_ in (os.path.join(_VT_HEIM, 'basis', 'anlage.py'), os.path.join(os.path.expanduser('~'), 'basis', 'anlage.py')) if os.path.isfile(p_)), None)
try:   # ABSICHT_FEHLER_V1 (V129): ohne basis/anlage.py endet der scharfe Lauf ohne Plan -- die Absicht sagt FEHLER (nur die Datei: ohne Katalog keine Entity)
    if _VT_ANLAGE_PY is None:
        raise FileNotFoundError('basis/anlage.py fehlt neben %s und in ~/basis -- ohne sie kennt der Verteiler keine Entity' % _VT_HEIM)
    _vt_sp = _vt_ilu.spec_from_file_location('vt_anlage', _VT_ANLAGE_PY); _VT_ANLAGE = _vt_ilu.module_from_spec(_vt_sp); _vt_sp.loader.exec_module(_VT_ANLAGE)
except Exception as _vt_ae:   # ABSICHT_FEHLER_V1
    if __name__ == '__main__' and '--apply' in sys.argv:
        print('Absicht FEHLER: %s' % _vt_absicht_fehler_schreiben('basis/anlage.py: %s' % _vt_ae), file=sys.stderr)
    raise
def ent_o(schluessel):   # DINGE_NULL_V1 (V110): wie ent(), aber None statt RolleFehlt -- fuer Konstanten auf Modulebene; ein Standort ohne dieses Ding laedt den Verteiler trotzdem, der Leser der Konstante faellt auf seinen Rueckfall (ein unbekannter Schluessel bleibt ein KeyError)
    try:
        return _VT_ANLAGE.ent(schluessel)
    except _VT_ANLAGE.RolleFehlt:   # None nur, wenn am Platz der Rolle kein Ding steht; ein vorhandenes Ding ohne seine Rolle bleibt der Abbruch von V109
        try:
            pl_ = (_VT_ANLAGE.katalog()['eintraege'].get(schluessel) or {}).get('platz')
            ohne_ = isinstance(pl_, str) and not _VT_ANLAGE.hat_platz(pl_)
        except ValueError:   # fehlerhafte dinge: main meldet sie ueber dinge_fehlen() als FEHLER
            return None
        if ohne_ or getattr(_VT_ANLAGE, 'fehlt_hier', lambda _k: False)(schluessel):   # FEHLT_HIER_V1: der Standort sagt ausdruecklich, dass es diese Rolle nicht gibt (und der Katalog, dass der Plan ohne sie rechnet)
            return None
        raise
hat_platz = lambda n: _VT_ANLAGE.hat_platz(n)   # DINGE_NULL_V1 (V110): steht an diesem Platz ein Ding? erst beim Aufruf aufgeloest; fehlerhafte dinge werfen (ValueError) -> FEHLER, kein Plan
ent = _VT_ANLAGE.ent; hat = lambda n: _VT_ANLAGE.hat(n)   # ANLAGE_BAUSTEINE_V1 (V106): hat('auto'|'d2'|'netzladen'), erst beim Aufruf aufgeloest (liegt beim Tausch einen Augenblick noch anlage.py V1, faellt der Fehler in die try-Bloecke: AUSFALL bzw. Netzladen FEHLER). Katalog und Zuordnung aus anlage/ neben diesem basis/ (live ~/anlage), kein sys.path-Eingriff

VERSION = 'VERTEILER_V191'   # V191 (02.01.2027, Paket 79, auf V190): Eine Zeit fuers Holz (HOLZ_EINE_ZEIT_V1), Solarwaerme ins Warmwasser ohne Angabe (SOLAR_BIS_FEHLT_V1), Autos im Modus smart (SPAET_SMART_V1), Strompreis bei Ausfall (HAUSPREIS_WEG_V1)
# V190 (01.01.2027, Paket 78, auf V189): Neuer Waermeplaner drei Tage voraus, vt_17 (WAERMEPLANER_V1); Reserve mit der gemessenen Sonne (SONNE_JETZT_V1), Akku nachts fuer den Haushalt (AKKU_FUER_HAUS_V1), Grenze des Heizstabs aus dem Geraet (HEIZSTAB_GRENZE_V1); haengende Fuehler an Puffer und Boiler (FUEHLER_STEHT_V1, WW_STEHT_V1)
# aeltere Fassungen: ein/claude/geschichte/verteiler.md
# aeltere Fassungen: ein/claude/geschichte/verteiler.md
# aeltere Fassungen: ein/claude/geschichte/verteiler.md

# ---------------- Schalter (E1 = A: alle hier, in der Reihenfolge der alten Datei) ----------------
# V143 SCHALTER_ABBAU_V4: PLAN_SPIEGEL, PLATZ_FAKTOR, SOLAR_PLAN, PEAK_MITTEL, PEAK_HALTEN, D2_DAEMPF, D2_SPITZE, AUTO_LADUNG, SAUNA_ANTEILIG fest (Rueckweg ein --zurueck e7412c).
PLATZ_VOLL = True     # PLATZ_VOLL_V1 (14.10.2026): Rueckweg sed -i 's/^PLATZ_VOLL = True/PLATZ_VOLL = False/' ~/verteiler.py -- rmax wieder Decke - Holz-Grenze wie V61
HOLZ_LADUNG = True    # HOLZ_LADUNG_V1 (18.10.2026): Rueckweg sed -i 's/^HOLZ_LADUNG = True/HOLZ_LADUNG = False/' ~/verteiler.py -- Holz fuellt je Viertel die Luecke wie V67
TRAEG = True          # TRAEG_V1 (14.10.2026): Rueckweg sed -i 's/^TRAEG = True/TRAEG = False/' ~/verteiler.py -- Holz sofort unter der Grenze wie V61
PV_HEUTE = True         # PV_HEUTE_V1 (15.10.2026): Rueckweg sed -i 's/^PV_HEUTE = True/PV_HEUTE = False/' ~/verteiler.py -- Plan-PV heute ohne den gemessenen Tag (wie V62)
PEAK_AN = True          # WP_PEAK_V1 (06.10.2026): Rueckweg sed -i 's/^PEAK_AN = True/PEAK_AN = False/' ~/verteiler.py -- Tier-1-Start sofort (wie V39)
PEAK_OPT = True         # PEAK_OPT_V1 (07.10.2026): Rueckweg sed -i 's/^PEAK_OPT = True/PEAK_OPT = False/' ~/verteiler.py -- der Optimierer darf vor die Spitze ziehen (wie V41)
HALTEN_IM_PLAN = True   # HALTEN_IM_PLAN_V1 (09.10.2026): Rueckweg sed -i 's/^HALTEN_IM_PLAN = True/HALTEN_IM_PLAN = False/' ~/verteiler.py -- Plan-Reihen chronologisch, Grenze wie V44
VOLL_HORIZONT = True    # VOLL_HORIZONT_V1 (10.10.2026): der Vorrat im Akku zaehlt bis zum naechsten Vollwerden im Plan, nicht bis zur naechsten PV-Ladung (Rueckweg sed -i 's/^VOLL_HORIZONT = True/VOLL_HORIZONT = False/' ~/verteiler.py -- Bloecke bis zur naechsten Ladung, Delta 2 bis zum naechsten PV-Ueberschuss wie V46)
ATTR_BUDGET = True      # ATTR_BUDGET_V1 (10.10.2026): Reihen gerundet nach HA, Ventil mit Liste ATTR_WEG (Rueckweg sed -i 's/^ATTR_BUDGET = True/ATTR_BUDGET = False/' ~/verteiler.py -- Reihen ungerundet, Ventil wie V47)
Z4_MORGEN_LEER = True
Z4_HOLZ = True
Z4_VERSICHERUNG = True
D2_STANDBY = True             # D2_STANDBY_V1 (17.10.2026): Rueckweg sed -i 's/^D2_STANDBY = True/D2_STANDBY = False/' ~/verteiler.py -- Liefer-Viertel ohne Ruheverlust wie V66

# ---------------- die Teile: EIN Namensraum, alte Reihenfolge ----------------
_VT_TEILE = ('vt_01_basis', 'vt_02_wasserfall', 'vt_03_ausgabe_z3_z4_z5', 'vt_04_z4b_text_abweichung', 'vt_05_geraete', 'vt_06_last_haushalt', 'vt_07_sterne', 'vt_08_absicht', 'vt_09_geraete', 'vt_10_weitblick', 'vt_11_geplant', 'vt_12_gemeinsam', 'vt_13_gemeinsam_waerme', 'vt_14_gemeinsam_geraete', 'vt_15_gemeinsam_auto', 'vt_16_gemeinsam_fahrplan', 'vt_17_waermeplaner')
_VT_ORDNER = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'verteiler_teile', 'v191')
_VT_PRUEF = os.path.join(_VT_ORDNER, 'verteiler_test.py')
_VT_LADEFEHLER = None   # ENTWURF_STATUS_V1 (V123): ein Teil, der sich nicht laden laesst (Entwurf, kaputter Standort), wird als Lauf gemeldet, nie nur als Traceback
try:
    for _vt_teil in _VT_TEILE:
        _vt_pfad = os.path.join(_VT_ORDNER, _vt_teil + '.py')
        if os.environ.get('ES_VORAB'):   # VORAB_V1: nur in der App -- der dort schon uebersetzte Code; passt er nicht zur Quelle, uebersetzt Python sie wie sonst
            exec(_vt_iml.SourceFileLoader(_vt_teil, _vt_pfad).get_code(_vt_teil), globals())
            continue
        with open(_vt_pfad, encoding='utf-8') as _vt_datei:
            exec(compile(_vt_datei.read(), _vt_pfad, 'exec'), globals())
except Exception as _vt_e:   # ENTWURF_STATUS_V1: als Modul (Gates, Tests) wie bisher der Fehler; als Programm meldet main_ladefehler()
    if __name__ != '__main__':
        raise
    _VT_LADEFEHLER = _vt_e


def selftest_leer():
    """SELBSTTEST_LEER_V1 (30.12.2026): der Selbsttest laeuft in einem eigenen Prozess mit leerem HOME. Er prueft das Programm, nicht das Haus: an einem Rechner in Betrieb las er sonst
    gelernte Werte (modell/parameter.json), Anmeldungen und Handgriffe mit und konnte dort rot sein, wo er am Pruefstand gruen war. Das echte Geraete-Profil prueft er weiter. -> Rueckgabewert"""
    import subprocess, tempfile, shutil
    _td = tempfile.mkdtemp(prefix='vt_leer_')
    try:
        return subprocess.run([sys.executable, '-B', os.path.realpath(__file__)] + sys.argv[1:], env=dict(os.environ, HOME=_td, VT_LEER=_td, VT_PROFIL_ECHT=PROFIL_PFAD)).returncode
    finally:
        shutil.rmtree(_td, ignore_errors=True)


def selftest():
    """laedt verteiler_test.py aus dem Teile-Ordner in diesen Namensraum (ersetzt dabei diesen Namen), ruft dessen selftest()."""
    with open(_VT_PRUEF, encoding='utf-8') as _vt_datei:
        exec(compile(_vt_datei.read(), _VT_PRUEF, 'exec'), globals())
    _vt_z0 = _VT_ANLAGE.ziel   # SELBSTTEST_ZIEL_V1 (V128, E8): der Selbsttest prueft die Rechnung mit Ziel nie -- er faellt an einem Standort mit grundbedarf nicht
    def _vt_zw(n_, _z=_vt_z0):
        return 'nie' if n_ == 'netz_fuer_wp' else _z(n_)
    _vt_zw.selbsttest_ziel = True
    _VT_ANLAGE.ziel = _vt_zw   # SELBSTTEST_ZIEL_V1
    try:
        return globals()['selftest']()
    finally:
        _VT_ANLAGE.ziel = _vt_z0


# ---------------- main ----------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true', help=(ent('aus.verteiler') + ' per REST setzen'))
    ap.add_argument('--cron', action='store_true'); ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--probe', action='store_true', help='V8: rechnen und zeigen, NICHTS schreiben (keine Plan-Datei, kein Log, kein HA)')
    ap.add_argument('--ohne-tibber', action='store_true', help='TIBBER_ZWISCHEN_V1: nur mit --probe -- tut so, als fehle die Entity der Rolle preis.tibber (HTTP 404); PREIS_FEST_V1 (V125): beim Start nicht mehr gefragt')
    args = ap.parse_args()
    if args.ohne_tibber and not args.probe:
        print('--ohne-tibber nur zusammen mit --probe', file=sys.stderr); sys.exit(2)
    if args.probe and (args.apply or args.cron):
        print('ABBRUCH: --probe schreibt nichts und geht nicht mit --apply/--cron'); sys.exit(1)
    if args.selftest:
        if not HOME or os.environ.get('VT_LEER') != HOME:   # SELBSTTEST_LEER_V1
            sys.exit(selftest_leer())
        sys.exit(0 if selftest() else 1)
    KERN_EINMAL[0] = True   # KERN_EINMAL_V1: ab hier liest jeder Kern-Leser denselben Text (ein Lauf = eine Lesung)
    ha = None; status = 'OK'; verletz = []; _TEILE_FEHL.clear(); _t1 = 0.0   # TEIL_FEHLT_V1
    try:
        ha = HA()
        ziel_netz_fuer_wp()   # ZIEL_V1 (V109): ein nicht umgesetztes Ziel wirft -> FEHLER unten, kein Plan
        if args.ohne_tibber:   # TIBBER_ZWISCHEN_V1: der Neustart-Fall am lebenden System, ohne HA anzufassen
            _st0 = ha.state
            def _ohne(eid, _st0=_st0):
                if eid == ent('preis.tibber'): raise RuntimeError((ent('preis.tibber') + ': HTTP 404 (--ohne-tibber)'))
                return _st0(eid)
            ha.state = _ohne
        try: E = lese_eingaenge(ha)
        except Exception as e_w:
            waerme_weg_starten(e_w, ha, _VT_START, __name__ == '__main__' and args.apply and not absicht_bleibt(os.path.join(OUTDIR, 'absicht.json'), ha, time.time(), os.environ.get('ES_HA_SEIT')))   # WAERME_WEG_V1: kommt nur zurueck, wenn es beim Fehler bleibt
            raise
        waerme_weg_setzen(E)   # WAERME_WEG_V1
        geraete_standort_setzen()   # GERAETE_STANDORT_V1 (V115): die Geraete dieses Standorts (Dinge der Art verbraucher mit name); wirft -> FEHLER, kein Plan
        _dn = [p_ for p_ in (E.get('dinge_null') or ()) if not (p_ == 'hausakku' and E.get('akku_blind'))]   # AKKU_BLIND_V1 (V164): ein Akku ohne Ladestand ist da, sein Satz steht in dinge_hinweis
        if E.get('waerme_weg'): _dn = [p_ for p_ in _dn if p_ not in E['waerme_weg_plaetze']]   # WAERME_WEG_V1: die Heizung ist da, nur ihre Werte fehlen
        if _dn: status = 'OK . ohne %s: %s%s' % (', '.join(_dn), DINGE_NULL_TEXT, E.get('dinge_hinweis', ''))   # DINGE_NULL_V1 (V110): kein AUSFALL, kein FEHLER -- der Standort hat diese Dinge nicht
        elif E.get('dinge_hinweis'): status = 'OK' + E['dinge_hinweis']   # WAERME_LISTE_V1 (V116): ein Erzeuger ohne Speicher auch an einem Standort, dem kein Platz fehlt
        if not args.cron: print('DINGE  %s' % E.get('dinge_status'))
        lese_raum(ha, E)   # HOLZ_LADUNG_V1: Wohnhaus kaeltester Fuehler, wirft nie
        lese_haus_mittel(ha, E)   # AUFHEIZ_V3 + BASIS_AUTO_V1 (fest seit V102) + HOLZ_HAUS_V1: Hausmittel (Abluft), Regler normal, Schalter, wirft nie
        holz_haus(E)   # HOLZ_HAUS_V1: Holz am Hausmittel gegen normal - 1 K (vor lese_stellschrauben, das die Grenze zeigt), wirft nie
        lese_stellschrauben(ha, E)   # STELLSCHRAUBEN_V1: des Betreibers Regler, nach lese_raum, wirft nie
        if not args.cron: print('STELL  %s' % E.get('stellschrauben'))
        if NETZ_WP: lese_holz_aus(ha, E)   # NETZ_WP_V1: des Betreibers 'Holz aus bis', wirft nie
        if not args.cron and NETZ_WP: print('HOLZAUS %s . %s' % (E.get('holz_aus'), holz_aus_lage(E, now_tz())[2]))
        lese_urlaub(ha, E)   # URLAUB_V1 (fest seit V105): des Betreibers 'Urlaub bis' mit Notgrenze und Vorheiz-Dauer, wirft nie
        if ESTRICH: lese_estrich(ha, E)   # ESTRICH_SPEICHER_V1: die Raum-Obergrenze, wirft nie
        if not args.cron: print('HAUS   %s' % E.get('haus_mittel_quelle'))
        if not args.cron and HOLZ_HAUS: print('HOLZG  %s' % E.get('holz_quelle'))
        if HOLZ_D_V2 or AUFHEIZ_V2: lese_kurve(ha, E)   # HOLZ_D_V2 + AUFHEIZ_V2: Kurve, Schieber-Basis, Puffer oben, Mischer-Soll, wirft nie
        if not args.cron and isinstance(E.get('kurve'), dict): print('KURVE  %s . aussen gedaempft %s' % (E['kurve'].get('zeile'), E['kurve'].get('t_d0')))
        if not args.cron: print('URLAUB %s . %s' % (E.get('urlaub'), urlaub_lage(E, now_tz())['grund']))
        lese_z5(ha, E)   # V15 (Z5): Auto + Delta 2, wirft nie
        lese_auto_ladung(ha, E)   # V29 AUTO_LADUNG_V1: evcc direkt, wirft nie
        lese_z4b(ha, E)   # V17 (Z4 Teil 2): byd_manager-Ist + Marge, wirft nie
        jetzt = now_tz()
        mitte_ziel_setzen(E, jetzt)   # AKKU_MITTE_V1: an fremden Haeusern das Ladeziel des letzten Laufs, wirft nie
        E['peak_vorher'], E['peak_vorher_info'] = peak_vorher(OUTDIR, jetzt)   # PEAK_MITTEL_V1, wirft nie
        E['vorplan'] = vorplan_lesen(OUTDIR, jetzt, bool(E.get('waerme_weg')))   # GEDAECHTNIS_V1: der Fahrplan des Vorplans, wirft nie (None = frei wie V68)
        E['pv_band'], E['pv_band_status'] = pv_band_lesen(jetzt, aus=lern_aus('sonne'))   # MITTE_V1: das gelernte PV-Band (LERNEN_V1), wirft nie (None = ohne Zukuenfte)
        if not args.cron: print('PEAK   Vorplan: %s' % E['peak_vorher_info'])
        buchungen(ha, E, jetzt)   # V19 SAUNA_A_V1: angemeldete Sauna in den Plan, wirft nie
        hohe_last(ha, E, jetzt)   # HOHE_LAST_V1: des Betreibers Schalter 'Hohe Last' in den Plan, wirft nie
        if not args.cron: print('BUCHUNG %s . Haushalt bis %s' % (E.get('buchung_status'), E.get('haus_floor_quelle')))
        globals()['_FR_HA'] = ha   # APP_ERWARTUNG_V1: die Frist aus HA gilt schon im Plan, nicht erst in der Absicht
        haushalt(ha, E, jetzt)   # V26 HAUSHALT_V1: erwartete Geraete als Reserve in den Plan, wirft nie
        lese_last_live(ha, E, jetzt); live_zuschlag(E, jetzt)   # LAST_LIVE_V1: die gemessene Last als Startwert, einmal je Lauf, wirft nie
        if not args.cron: print('LAST   %s . gemessen %s kW . Nachlauf %s' % (E.get('live_status'), None if E.get('live_kw') is None else round(E['live_kw'], 2), E.get('nachlauf_quelle')))
        if not args.cron: print(haus_zeile(E))
        E['puffer_bild_info'] = puffer_bild(E, jetzt, os.path.join(OUTDIR, 'puffer_bild.json') + ('.ohne' if E.get('waerme_weg') else ''), args.apply and not E.get('waerme_weg'))   # PUFFER_BILD_V1, wirft nie
        if not args.cron: print('PUFFER %s' % json.dumps(E['puffer_bild_info'], ensure_ascii=True))
        try:   # V9: der echte Platz; ein Fehler hier -> Plan wie V8 (Dreiklang), Status im Attribut raum
            E['raum_kwh'], rinfo = raum_fortschreiben(E, jetzt, os.path.join(OUTDIR, 'raum.json') + ('.ohne' if E.get('waerme_weg') else ''), args.apply and not E.get('waerme_weg'))   # WAERME_WEG_V1: der gemerkte Platz im Puffer bleibt, wie er war
        except Exception as e_r:
            rinfo = {'status': ('FEHLER: %s' % e_r)[:160]}
        if not args.cron: print('RAUM   %s' % json.dumps(rinfo, ensure_ascii=True))
        E['raum_bilanz_kwh'] = E.get('raum_kwh')   # PLATZ_FAKTOR_V1 + SOLAR_PLAN_V1, wirft nie
        E['traeg_seit'] = rinfo.get('traeg_seit') if isinstance(rinfo, dict) else None   # TRAEG_V1
        E['platz_faktor'], E['platz_quelle'] = lese_platz_faktor()   # PLATZ_FAKTOR_V1 fest seit V143 (SCHALTER_ABBAU_V4)
        try:
            E['raum_kwh'] = platz_wirksam(E.get('raum_kwh'), rinfo, E['platz_faktor'])
            E['wf_solar_plan'], E['solar_plan_quelle'] = solar_plan(E, rinfo, jetzt)
        except Exception as e_pw:
            E['raum_kwh'] = E['raum_bilanz_kwh']; E['wf_solar_plan'] = None; E['solar_plan_quelle'] = ('FEHLER: %s' % e_pw)[:100]
        E.update(nur_oben_sicht(E, E.get('raum_kwh')))   # NUR_OBEN_V1 (V165): nur ein Fuehler oben im Puffer -- der Plan rechnet mit dem Inhalt aus der Bilanz, wirft nie
        if not args.cron: print('GUETE  %s . %s' % (E.get('guetegrad'), E.get('guetegrad_quelle')))   # V57 GUETE_KERN_V1
        if not args.cron: print('PLATZ  Bilanz %s kWh . Faktor %s (%s) . im Plan %s kWh . Solar %s' % (E['raum_bilanz_kwh'], E['platz_faktor'], E['platz_quelle'], E.get('raum_kwh'), E['solar_plan_quelle']))
        alter = (jetzt - E['plan_stand']).total_seconds() / 60
        if alter > P['plan_max_alter_min']: status = 'FEHLER: PLAN48 %.0f min alt' % alter
        heizkoerper_wetter(ha, E, jetzt)   # HEIZKOERPER_FREMD_V1 (V164): ohne Puffer entscheidet das Wetter, ob der elektrische Heizkoerper gebraucht wird, wirft nie
        stromheizung_einplanen(ha, E, jetzt, bool(args.apply) and not args.probe)   # STROMHEIZUNG_PLAN_V1 (V163): elektrische Heizungen als Last in den Plan, wirft nie
        if E.get('stromheizung_status') and not args.cron: print('STROMHEIZUNG %s' % E['stromheizung_status'].encode('ascii', 'replace').decode())
        for x_ in ('status', 'merken'):   # PUFFER_BILD_V1: auch im Betrieb sichtbar, der Plan steht trotzdem
            if str(E['puffer_bild_info'].get(x_, '')).startswith('FEHLER'): status += ' . Puffer: ' + E['puffer_bild_info'][x_][8:]
        if str(E.get('stromheizung_status', '')).startswith('FEHLER'): status += ' . Stromheizung: ' + E['stromheizung_status'][8:]
        wasser_einplanen(ha, E, jetzt, bool(args.apply) and not args.probe)   # WARMWASSER_PLAN_V1: Warmwasser-Waermepumpe und Elektroboiler, wirft nie
        if E.get('wasser_status') and not args.cron: print('WASSER %s' % E['wasser_status'].encode('ascii', 'replace').decode())
        if str(E.get('wasser_status', '')).startswith('FEHLER'): status += ' . Warmwasser: ' + E['wasser_status'][8:]
        try:   # V32 OHNE_REGLER_V1: die Freigabe fuers Auto aus einem Vorlauf (Haushalt-Reihen), Fehler -> None = 0 fuers Auto
            _t1 = time.time(); _vorlauf = plane(dict(E, auto_frei_kwh=0.0), jetzt); _t1 = time.time() - _t1
            E['auto_frei_kwh'], E['auto_frei_info'] = auto_frei_eigen(E, _vorlauf)
        except Exception as e_af:
            E['auto_frei_kwh'] = None
            E['auto_frei_info'] = {'auto_version': 'AUTO_FREI_V1 (Verteiler)', 'auto_fehler': ('AUSNAHME %s: %s' % (type(e_af).__name__, e_af))[:140],
                                   'auto_frei_kwh': None, 'stand': iso(jetzt), 'soc_byd': E.get('soc_pct')}
        if getattr(ha, 'weg', False): raise RuntimeError(HA_WEG_TEXT)   # AUSSETZER_V1: aus lauter fehlenden Werten wird kein Plan
        if getattr(ha, 'alter', None): E['eingang_ersatz'] = (' . '.join(_LETZT['ersatz']))[:200]   # AUSSETZER_V1: auch was nach lese_eingaenge kam
        _E0 = plan_sicher_eingang(E) if args.apply else None   # PLAN_SICHER_V1
        plan_uhr(E, _VT_START if not (waerme_weg_an() or {}).get('start_s') else min(_VT_START, waerme_weg_an()['start_s']), _t1)   # PLAN_FRIST_V1; WAERME_WEG_V1: der erste Anlauf zaehlt mit
        E['_wk'] = waermeplaner_lesen()   # WAERMEPLANER_V1 (vt_17)
        _tp = time.time(); out = optimiere(E, jetzt); _t2 = time.time(); out = halten_und_laden(E, out); _t3 = time.time(); verletz = pruefe(E, out)
        if verletz and _TEILE_FEHL:   # TEIL_FEHLT_V1: ein Schritt scheiterte, und danach stimmt eine Regel nicht -> der Regelplan ohne die Schritte
            E.pop('_waermeplan', None); out = plane(E, jetzt); out['opt'] = {'status': 'FEHLER: Teil nicht gerechnet, Regelplan', 'zuege': [], 'bewertungen': 0, 'gewinn_eur': 0.0}; out['halten'] = _teil_halten(); out['netzladen'] = _teil_halten(); verletz = pruefe(E, out)
        # V8: Regel + Optimierer (faellt bei Ausnahme auf die Regel); HALTEN_IM_PLAN_V1: danach das Halten in die Reihen
        if E.get('direkt') is not None: teil('direkt_anhebung', lambda: direkt_anhebung(E, out))   # DIREKT_PAAR_V1 (V128): die Anhebung ohne Puffer am fertigen Plan (R bleibt), nur mit dem Paar ohne Puffer
        if args.apply and isinstance(out.get('opt'), dict): out['opt']['mitschnitt'] = teil('mitschnitt', lambda: mitschnitt(E, jetzt, out), 'FEHLER')   # EINGANG_MITSCHNITT_V1, wirft nie
        if args.apply: teil('waermeplaner', lambda: waermeplaner_schreiben(E.get('_wk')))   # WAERMEPLANER_V1
        if verletz: status = 'FEHLER: %d Regelverletzungen im Plan' % len(verletz)
        zeiten = pruefe_zeiten(E, out)   # ZEITEN_PRUEFEN_V1: der Plan steht, der Status sagt es
        if zeiten: status += ' . Selbstpruefung: ' + zeiten[0]
        if out['fehl_pv'] or out['fehl_wf']: status = (status if status != 'OK' else 'OK') + ' . Horizont: %d/%d Viertel gehalten' % (out['fehl_pv'], out['fehl_wf'])
        if str(E.get('haus_floor_quelle', '')).startswith('AUSFALL'): status += ' . Haushalt-Grenze AUSFALL (wie V18)'   # V19
        if E.get('speicher_ausfall'): status += ' . ' + str(E['speicher_ausfall'])   # SPEICHER_FUEHRUNG_V1 (V113): ein toter Speicher ohne Platz (Lieferplan) -- der Plan steht, der Status sagt es
        if out.get('_plane_endet'): status += ' . ' + str(out['_plane_endet'])   # PLANE_ENDET_V1 (V135): der Guertel der Schleife in plane() griff -- der Plan steht, der Status sagt es
        if E.get('waerme_ausfall'): status += ' . ' + str(E['waerme_ausfall'])   # WAERME_LISTE_V1 (V116): ein Waermespeicher ohne Leser oder ein Paar, das der Kern nicht kennt -- der Plan steht, der Status sagt es
        out_a, out_s = teil('haus_anzeige', lambda: haus_anzeige(E, out, jetzt), (out, out))   # V26: Anzeige ohne die eigene Erwartung; V91 ANZEIGE_OHNE_WP_V1: die WP weicht (Haushalt vor WP)
        a = attrs(E, out, status, verletz)
        if isinstance(out.get('anhebung'), dict): a['wp_anhebung'] = anhebung_attr(out)   # DIREKT_PAAR_V1 (V128, E6): ein eigenes Attribut, nie in Last, Akku-, Netz-Plan oder Bilanz
        if not args.cron: print('HOLZ   %s' % json.dumps(a.get('holz_ladung'), ensure_ascii=True))   # HOLZ_LADUNG_V1
        if not args.cron: print('GRENZE %s' % json.dumps(out.get('holz_grenze'), ensure_ascii=True)[:400])   # HOLZ_D_V2: die Holz-Grenze dieses Laufs
        if not args.cron: print('ESTRICH %s' % a.get('estrich'))   # AUFHEIZ_V2: was urlaub.yaml liest
        if not args.cron: print('VORWP  %s . wp_stopp_akku %s / naechste %s' % ((out.get('wp_reserve') or {}).get('vor_wp'), a.get('wp_stopp_akku'), a.get('wp_stopp_akku_naechste')))   # AKKU_VOR_WP_V1/_V2
        a['raum'] = rinfo if not E.get('waerme_weg') else {'status': WAERME_WEG_KURZ}   # V9; WAERME_WEG_V1
        abw, abw_txt = teil('abweichung', lambda: abweichung(E, jetzt, OUTDIR, args.apply), ({'abw_status': 'FEHLER: nicht gerechnet', 'abw_wp_heute': 0, 'abw_soc_max_heute': 0.0}, 'FEHLER'))   # V2: vor schreibe_dateien, wirft nie
        a.update(abw)
        ger, ger_txt = teil('geraete', lambda: geraete(ha, E, out_a, jetzt, out_sauna=out_s), lambda: ({'geraete_status': 'FEHLER: nicht gerechnet'}, 'FEHLER'))   # V3/V26: Anmeldung, wirft nie
        teil('gem_geraete', lambda: gem_geraete_zeigen(E, out, ger))   # GEMEINSAM_GERAETE_V1 (vt_14): dieselben Starts im Popup und an den Stellwegen, wirft nie
        a.update(ger)
        a['sterne'] = teil('sterne', lambda: sterne(E, out_a, out_s, jetzt, ger), {'status': 'FEHLER: nicht gerechnet'})   # STERNE_V1 (V91): frei je Tag und Sterne je Geraet auf den Anzeige-Plaenen, wirft nie; nach HA nur in sensor.verteiler_woche (woche_ha)
        a['weitblick'] = teil('weitblick', lambda: weitblick_ha(weitblick(E, out, jetzt)), {'status': 'FEHLER: nicht gerechnet', 'tage': []})   # WEITBLICK_V1 (V146): die Tage heute bis +6 aus dem fertigen Plan, wirft nie; nach HA nur im Sensor der Woche (woche_ha)
        if not str(a['sterne'].get('status', '')).startswith(('OK: ', 'AUS')): a['geraete_status'] = ger_status_kurz('%s . Sterne FEHLER' % a.get('geraete_status'))   # STERNE_V1: in den Kanal, den der Waechter liest; GER_STATUS_ERSATZ_V1 (V130): der Ersatz-Hinweis bleibt ganz
        z4, z4_txt = teil('z4_deckel', lambda: vorbereitet(lambda: z4_deckel(E, jetzt, OUTDIR, args.apply)), ({'z4_status': 'FEHLER: nicht gerechnet'}, 'FEHLER'))   # V7: Z4-Schatten, wirft nie
        a.update(z4)
        z5, z5_txt = teil('z5_felder', lambda: z5_felder(E, out, jetzt, OUTDIR, args.apply), ({'auto_status': 'FEHLER: nicht gerechnet', 'delta2_status': 'FEHLER: nicht gerechnet'}, 'FEHLER'))   # V15 (Z5): wirft nie
        _g5 = dict(a.get('grund') or {}); _g5.update(z5.pop('_grund', {})); a['grund'] = _g5; a.update(z5)
        z4b, z4b_txt = teil('z4b_felder', lambda: z4b_felder(E, out, jetzt, OUTDIR, args.apply), ({'z4b_status': 'FEHLER: nicht gerechnet', 'z4b': None, 'z4b_viertel': None, 'z4b_viertel_status': 'FEHLER: nicht gerechnet'}, 'FEHLER'))   # V17 (Z4 Teil 2): Schatten, wirft nie
        a.update(z4b)
        # BASIS_AUTO_V1 (fest seit V102): Vorschlag fuer die Schieber-Basis, wirft nie (Proben nur mit --apply); kein Vorschlag, wenn dieser Lauf eine Anhebung beginnt oder nicht OK ist
        _halt = BASIS_HALT_ANHEBUNG if str(a.get('estrich', '')).startswith('an') else (None if str(status).startswith('OK') else 'Plan nicht OK')
        if E.get('waerme_weg'): _halt = 'Werte der Heizung fehlen'   # WAERME_WEG_V1
        _bas, _bas_txt = teil('basis_auto', lambda: basis_auto(E, jetzt, OUTDIR, args.apply, _halt), ({'basis': 'aus: FEHLER', 'basis_soll': None, 'basis_von': None}, 'FEHLER')); a.update(_bas)
        a = teil('texte', lambda: schoen_attrs(dict(a)), a)   # V13: alle Anzeige-Felder einheitlich, vor Datei und HA
        # KLARTEXT_VOLL_V1 (fest seit V101):
        a['text_leck'] = teil('texte', lambda: text_leck(a), '')   # KLARTEXT_VOLL_V1: '' = sauber; der Waechter liest es (Hinweis)
        globals()['_FR_SCHREIBEN'] = bool(args.apply) and not args.probe; globals()['_FR_HA'] = ha   # FRIST_V1 (V147): frist.json nur im echten Lauf, Bestaetigung aus der HA-Geschichte
        ab_ = absicht_bilden(E, out, a)   # ABSICHT_V1 (V124): die Absicht je Stellweg aus dem fertigen Plan (nach schoen_attrs: die Texte, die nach HA gehen), wirft nie
        _fe = absicht_blind(os.path.join(OUTDIR, 'absicht.json'), ab_, ha, time.time(), os.environ.get('ES_HA_SEIT')) if args.apply and not args.probe else None   # NEUSTART_ABSICHT_V1
        if _fe: print('Absicht bleibt: Home Assistant ist gerade erst gestartet, es fehlt noch: %s' % _fe, file=sys.stderr)   # der Plan geht trotzdem nach HA: den Lauf der Waermepumpe haelt er
        if not args.cron: print(absicht_kurz(ab_))
        lo_ = teil('legio_offen', lambda: legio_offen(E, jetzt))   # LEGIO_MELDEN_V1: nur wenn einer aussteht
        if lo_: a['legionellen_offen'] = lo_
        geplant_ = teil('geplant', lambda: geplant_geraete(E, out))   # GEPLANT_GERAETE_V1 (V166): fuer den Zeitplan der Seite, wirft nie; nur in die Plan-Datei, nicht nach HA
        if not args.cron: print('TEXT  Kachel-Grund: %s . text_leck: %s' % (str(a.get('wp_freigabe_grund')).encode('ascii', 'replace').decode()[:120], a['text_leck'] or '-'))
        fehl_ = teile_fehl_liste(jetzt, OUTDIR, bool(args.apply) and not args.probe)   # TEIL_FEHLT_V1: ohne Fehler kein Feld
        if fehl_: a['teile_fehl'] = fehl_
        gesagt_ = set(_TEILE_FEHL); a_ha = ger_ha(a)   # V25: nach HA ohne die langen Geraete-Texte (die Plan-Datei behaelt alles)
        a_ha, a_wo = woche_ha(a_ha)   # V33: die Sauna-Woche in ihren eigenen Sensor
        if ATTR_BUDGET: a_ha = attr_kompakt(a_ha)   # ATTR_BUDGET_V1: Reihen gerundet, nur nach HA
        _ab = ger_attr_grenze(a_ha)   # V24: Recorder-Grenze -- gemessen an dem, was nach HA geht
        if not args.cron: print('Z4 %s . %s' % (z4['z4_status'], z4_txt))
        if not args.cron: print('Z5 %s . %s . %s' % (z5['auto_status'], z5['delta2_status'], z5_txt))
        if not args.cron: print('Z4B %s . %s' % (z4b['z4b_status'], z4b_txt)); print('HALTEN %s' % json.dumps({k_: v_ for k_, v_ in out['halten'].items() if k_ != 'liste'} if isinstance(out.get('halten'), dict) else out.get('halten'), ensure_ascii=True)); print('NETZLADEN %s' % json.dumps(out.get('netzladen'), ensure_ascii=True))
        if not args.cron and z4b.get('z4b'): print('Z4B Drossel: %s' % z4b['z4b']['drossel_grund']); print('Z4B Grenze: %s' % z4b['z4b']['grenze_grund'])
        if not args.cron:   # V22
            print('Z4B Viertel %s: %s' % (z4b.get('z4b_viertel_status'), ' . '.join('%s Drossel %s Grenze %s' % (x['t'][11:16], x['drossel_w'], x['grenze_w'])
                                                                             for x in (z4b.get('z4b_viertel') or []))))
        if not args.cron:
            for _k5 in ('auto', 'delta2'):
                print('Z5 %s: %s' % (_k5, str(_g5.get(_k5)).encode('ascii', 'replace').decode()))
            _d2p = z5.get('delta2')   # V98 D2_NAECHSTES_V1; ohne Delta 2 (nicht lesbar) traegt der Plan kein delta2 -- dann sagt die Zeile das
            print(('D2NAECHST %s . jetzt %s' % (json.dumps(_d2p.get('naechstes'), ensure_ascii=True), _d2p.get('auftrag'))) if isinstance(_d2p, dict)
                  else 'D2NAECHST ohne Delta 2 (%s)' % str(z5.get('delta2_status')).encode('ascii', 'replace').decode()[:100])
        if not args.cron: drucke(E, out, verletz, status); print('ABWEICHUNG %s . %s . heute WP %s Viertel, SoC max %s kWh' % (abw['abw_status'], abw_txt, abw['abw_wp_heute'], abw['abw_soc_max_heute']))
        if not args.cron: print('GERAETE %s . %s' % (ger['geraete_status'], ger_txt))
        if not args.cron:   # V24: je Geraet die Netzfrei-Antwort
            for _g, _v in sorted((ger.get('geraete') or {}).items()):
                print(('  %-16s %-18s %s' % (_g, ('jederzeit' if _v.get('kurz') == chr(0x2713) else _v.get('kurz')), _v.get('netzfrei_text') or _v.get('grund') or '')).encode('ascii', 'replace').decode()[:200])
            print(('ATTRIBUTE ' + ent('aus.verteiler') + ' %d B vor der Grenze -> %d B nach HA (Grenze %d, Recorder 16384) . gekuerzt: %s') % (_ab, attr_bytes(a_ha), GER_ATTR_MAX_B, a_ha.get('attr_gekuerzt') or '-'))
            print(ger_lage_zeile(ger.get('geraete_lage')))   # V25
            print(sterne_zeile(a.get('sterne')))   # STERNE_V1
            if AUFHEIZ_V3: print(('AUFHEIZ %s . estrich %s' % (a.get('aufheiz'), a.get('estrich'))).encode('ascii', 'replace').decode()[:220])   # AUFHEIZ_V3: was das Aufheizen jetzt sagt
            print(('BASIS  %s . basis_soll %s von %s' % (a.get('basis'), a.get('basis_soll'), a.get('basis_von'))).encode('ascii', 'replace').decode()[:220])   # BASIS_AUTO_V1
        if args.probe:
            print('PROBE -- nichts geschrieben (keine Plan-Datei, kein Log, kein HA)'); sys.exit(0 if status.startswith('OK') else 2)
        if E.get('wasser'): a['warmwasser_karte'] = teil('wasser_karte', lambda: wasser_karte(E))   # WW_KARTE_V1: nur in die Plan-Datei
        a['geplant_geraete'] = geplant_; a['rechenzeit'] = plan_zeiten(_t2, _t3)   # PLAN_FRIST_V1
        _kn = plan_knapp(E, a['rechenzeit'], OUTDIR, bool(args.apply))   # PLAN_KNAPP_V1: nur wenn dieser Rechner dauernd knapp ist, sonst kein Feld
        if _kn: a['rechen_knapp'] = a_ha['rechen_knapp'] = _kn
        pf = schreibe_dateien(E, out, a)
        if E.get('tib_quelle') == 'HA' and E.get('tib_roh'):
            teil('merken', lambda: tibber_merken(E['tib_roh']))   # TIBBER_ZWISCHEN_V1: nur das gute Lesen, nie der Zwischenspeicher selbst
        if args.apply: teil('merken', letzt_merken)   # EINGANG_LETZT_V1: nur ein scharfer Lauf merkt sich die frisch gelesenen Werte, wirft nie
        if args.apply: teil('merken', lambda: pv_jetzt_merken(E))   # PV_JETZT_V1: nur ein scharfer Lauf merkt sich PV und Rohprognose, wirft nie
        if args.apply:
            _pst = teil('prognose', lambda: prognose_schreiben(out, jetzt), 'FEHLER')   # PROGNOSE_INFLUX_V1, wirft nie
            if not args.cron: print('PROGNOSE %s' % _pst)
            rc = ha.post_state(ent('aus.verteiler'), round(sum(out['R']['export']), 2), a_ha)   # V25
            if not args.cron: print(('GESCHRIEBEN ' + ent('aus.verteiler') + ' HTTP %s . %s') % (rc, pf))
            try:   # V33: ein Fehler hier laesst den Plan stehen; das Popup zeigt ohne gleichen stand keine Woche
                rw = ha.post_state(WOCHE_EID, len(a_wo.get('woche') or []), a_wo)
                if not args.cron: print('GESCHRIEBEN %s HTTP %s . %d B . %s' % (WOCHE_EID, rw, attr_bytes(a_wo), a_wo.get('woche_status')))
            except Exception as ew:
                print('FEHLER %s: %s' % (WOCHE_EID, ew), file=sys.stderr)
            _abs = absicht_ausgeben(ha, ab_, OUTDIR) if not _fe else 'bleibt'   # ABSICHT_V1 (V124): ~/verteiler/absicht.json und der eigene Sensor, nur ein scharfer Lauf, wirft nie
            if 'FEHLER' in _abs: print('FEHLER Absicht: %s' % _abs, file=sys.stderr)
            elif not args.cron: print('GESCHRIEBEN Absicht %s' % _abs)
            teile_fehl_spaet(gesagt_, jetzt, OUTDIR)   # TEIL_FEHLT_V1
            _ps = plan_sicher(_E0, out, _t3 - _tp, OUTDIR) if not _fe else 'AUS: gleich noch einmal'   # PLAN_SICHER_V1: zuletzt, alles andere ist geschrieben; nur fuer die Anzeige, wirft nie
            if not args.cron or 'FEHLER' in _ps: print('SICHER %s' % _ps, file=sys.stderr if 'FEHLER' in _ps else sys.stdout)
        elif not args.cron:
            print('DRY-RUN -- nichts nach HA geschrieben . Plan-Datei %s' % pf)
        if E.get('waerme_weg') and ha_jung(time.time(), os.environ.get('ES_HA_SEIT')):   # WAERME_WEG_V1: der Plan fuer das uebrige Haus gilt, die Heizung kommt wohl gleich wieder
            print('Home Assistant ist gerade erst gestartet: gleich noch einmal, dann wohl mit der Heizung', file=sys.stderr); _fe = _fe or 'Heizung'
        sys.exit(0 if status.startswith('OK') and not _fe else 2)   # NEUSTART_ABSICHT_V1: rc 2, die App rechnet gleich noch einmal
    except Exception as e:
        if waerme_weg_an():   # WAERME_WEG_V1: auch ohne die Heizung kein Plan -- gemeldet wird, was zuerst fehlte
            print('OHNE HEIZUNG auch kein Plan: %s' % grund_klar(e), file=sys.stderr); e = RuntimeError(waerme_weg_an()['grund'] or str(e))
        msg = 'FEHLER: %s' % grund_klar(e)   # GRUND_KLAR_V1 (V162)
        print(msg, file=sys.stderr)
        _bl = absicht_bleibt(os.path.join(OUTDIR, 'absicht.json'), ha, time.time(), os.environ.get('ES_HA_SEIT')) if args.apply else None   # NEUSTART_ABSICHT_V1: ein Neustart von HA fiel in den Lauf
        if args.apply and ha is not None and not _bl:
            try:
                ha.post_state(ent('aus.verteiler'), 'unavailable', {'version': VERSION, 'stand': iso(now_tz()), 'status': msg[:200], 'friendly_name': 'Verteiler', 'icon': 'mdi:call-split'})
            except Exception as e2:
                print('FEHLER beim Melden: %s' % e2, file=sys.stderr)
        if args.apply:   # ABSICHT_FEHLER_V1 (V129): ein scharfer Lauf ohne Plan ueberschreibt die Absicht mit FEHLER (echter Zeitstempel) -- nie bleibt eine alte OK-Absicht liegen
            print('Absicht bleibt: %s' % _bl if _bl else 'Absicht FEHLER: %s' % absicht_ausgeben(ha, _vt_absicht_fehler(e, VERSION), OUTDIR), file=sys.stderr)
        sys.exit(1)

def main_ladefehler(e):   # ENTWURF_STATUS_V1 (V123)
    """Die Teile liessen sich nicht laden (z. B. anlage.json traegt "entwurf": standort() wirft schon bei den Konstanten der Teile). Wie der FEHLER-Weg
    von main(): Meldung auf stderr; mit --apply sensor.verteiler unavailable mit Status FEHLER (die Entity aus dem Katalog, die REST-Anfrage ohne
    die Teile). rc 1. Ohne --apply (auch --probe) schreibt nichts."""
    import traceback
    traceback.print_exception(type(e), e, e.__traceback__)   # die Diagnose (Datei, Zeile) bleibt im cron.log; danach die eine Zeile (Zweitpruefer e2811c)
    if os.environ.get('ES_OHNE_PLAETZE') and os.environ.get('ES_OHNE_GRUND'): e = RuntimeError(os.environ['ES_OHNE_GRUND'])   # WAERME_WEG_V1: gemeldet wird, was zuerst fehlte
    msg = ('FEHLER: %s' % e)[:200]
    print(msg, file=sys.stderr)
    if '--apply' not in sys.argv:
        return 1
    try:
        import urllib.request
        eid = (_VT_ANLAGE.katalog()['eintraege'].get('aus.verteiler') or {}).get('eid')
        url = os.environ.get('HASS_URL', '').rstrip('/'); tok = os.environ.get('HASS_TOKEN', '')
        if not (eid and url and tok):
            raise RuntimeError('HASS_URL/HASS_TOKEN oder aus.verteiler im Katalog fehlt')
        body = json.dumps({'state': 'unavailable', 'attributes': {'version': VERSION, 'stand': dt.datetime.now(ZoneInfo('Europe/Berlin')).isoformat(timespec='seconds'),
                                                                  'status': msg, 'friendly_name': 'Verteiler', 'icon': 'mdi:call-split'}}).encode()
        rq = urllib.request.Request((str(os.environ.get('ZUSTAND_URL') or '').strip().rstrip('/') or url) + '/api/states/' + eid, data=body, method='POST', headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})   # ZUSTAND_URL_V1 (V138): auch der Fehlerweg schreibt ueber das Schreibtor der App, sonst die eigene Adresse
        with urllib.request.urlopen(rq, timeout=20) as r_:
            r_.read()
    except Exception as e2:
        print('FEHLER beim Melden: %s' % e2, file=sys.stderr)
    print('Absicht FEHLER: %s' % _vt_absicht_fehler_schreiben(e, VERSION, _VT_ANLAGE), file=sys.stderr)   # ABSICHT_FEHLER_V1 (V129): die Teile fehlen -- Datei und Sensor ohne sie
    return 1

if __name__ == '__main__':
    if _VT_LADEFEHLER is not None:
        sys.exit(main_ladefehler(_VT_LADEFEHLER))
    main()
