#!/usr/bin/env python3
# DECKEL_ZEUGE_V4 -- LXC 107, Cron 11-59/15. Bruecke LXC 107 -> HA fuer zwei Waechter-Pruefpunkte (MASTER 124, V15).
# V3 STELLER_ZEUGE_V1 (08.12.2026, Buendel e5112b, RESTPLAN P4-B; Rueckweg ein --zurueck e5112b bzw.
#   sed -i 's/^STELLER_ZEUGE = True/STELLER_ZEUGE = False/' ~/deckel_zeuge.py = V2): stellt laut ~/platte/steller.json (platte.py PLATTE_V13,
#   hoechstens 20 min alt) die App das Ladeziel, stehen die zwei CSVs dieses Rechners still -- V2 zaehlte dann weiter 'heute' aus stehenden Dateien
#   und meldete OK (am Tag der Uebergabe blieben die Zahlen des Vormittags stehen). V3 schreibt dann die drei Zahlen 0 (auf diesem Rechner lief
#   kein Manager) und den Text '<Stempel> | OK | App stellt das Ladeziel: ...' -- der Waechter liest weiter Alter und ' | OK'. Was in der App
#   schiefgeht, meldet ihr Kanal (platte.py (g), Regel treiber_kanal); rc=1/rc=2 und Pausen der App zaehlt bis zu einem App-Buendel niemand.
#   Datei fehlt, alt, fremd oder Ort Rechner: wie V2.
# V4 STELLER_ZEUGE_V2 (08.12.2026, Buendel e5112c; Fund des Zweitpruefers an V3; Rueckweg ein --zurueck e5112c): der OK-Zweig 'App stellt' nur,
#   wenn die App das Ladeziel SCHARF meldet (steller.json app.ladeziel.scharf is True) -- V3 schrieb ihn schon bei 'eingerichtet', auch wenn dann
#   niemand stellte. Drei Lagen, wenn der Ort laut platte die App ist: scharf -> '<Stempel> | OK | App stellt das Ladeziel: ...'; angehalten
#   (gesperrt is True: Akku-Steuerung angehalten bzw. nicht nach Plan, das meldet die Seite) -> '<Stempel> | OK | Ladeziel in der App angehalten
#   ...'; sonst (eingerichtet, nicht scharf, nicht angehalten -- und der Rechner stellt auch nicht, sonst waere der Ort Rechner, platte V14)
#   -> '<Stempel> | STEHT: das Ladeziel stellt niemand ...' OHNE ' | OK': die Waechter-Regel deckel_zeuge macht daraus den Befund 'Deckel-Zeuge
#   meldet: ...'. Zahlen in allen drei Lagen 0 (auf diesem Rechner lief kein Manager). Der Grund der App geht ohne '|' in den Text.
#
# Liest READ ONLY zwei CSVs und schreibt VIER Helfer, sonst nichts:
#   input_number.deckel_rc1_heute      rc=1 in ~/deckel_manager/log.csv, heute
#   input_number.deckel_rc2_heute      rc=2 dito
#   input_number.deckel_pausen_heute   "pausiert" in ~/deckel_politik/log.csv, heute
#   input_text.deckel_zeuge            "<ISO-Zeitstempel> | OK"  oder  "... | FEHLER: <grund>"
#
# Ohne Flag = Dry-Run. --apply = schreibt. --selftest -> ~/pruef/deckel_zeuge_test.py (Weiche).
# FEHLERKANAL  Laesst sich eine CSV nicht lesen, werden die ZAHLEN NICHT angefasst (eine 0 waere eine Luege) -- nur der
#              Zeitstempel-Text traegt dann FEHLER. Der Waechter prueft zuerst das Alter dieses Textes: friert der Cron
#              ein, stehen die Zahlen still und saehen gesund aus (Falle 18).
# ZUGANG       basis.zugang: Umgebung vor /root/.wp_env (V1: Datei vor Umgebung; im Cron gleich, die Zeile laedt die Datei).
#              /root/.wp_env bleibt der Maschinen-Zeuge (Div. 75).
# RUECKWEG     cp -p ~/archiv/deckel_zeuge.py.bak_<stempel>_vor_b1510a ~/deckel_zeuge.py  (der Installer druckt die Zeile)
# ZEUGE_APP_V1 (09.12.2026, Buendel e5412b, Vertrag SCHNITT_47 A2; Rueckweg ein --zurueck e5412b): laeuft der Zeuge in der App (ES_IN_APP=1, setzt
#   start.py), sind ~/deckel_manager/log.csv und ~/deckel_politik/log.csv die EIGENEN Logs der App (ihr deckel_manager schreibt sie) und es gibt
#   kein platte.py: dann zaehlt der Zeuge immer aus den lokalen CSVs wie auf dem Rechner (die Lage aus ~/platte/steller.json gilt dort nicht).
#   Ohne ES_IN_APP=1 (Rechner) Byte fuer Byte wie V4. Die CSVs liest der Zeuge nur (basis.datei.csv_dicts), er schreibt oder kuerzt sie nie.
import os
import sys

sys.path.append(os.path.expanduser('~'))       # ~/basis (ein Job in ~ findet sie schon ueber sys.path[0])
from basis import datei, zeit, zugang          # noqa: E402
from basis.ha import HA                        # noqa: E402
# ROLLEN_KL_V1 (10.11.2026, e1011e, OPTIMIEREN 4 Schritt 3 = Zielbild E1): Entity-Namen ueber Rollen aus ~/anlage; Verhalten gleich.
from basis import anlage as basis_anlage   # ROLLEN_KL_V1 (nur B)
def _rolle(schluessel):   # ROLLEN_KL_V1 (nur B): Schluessel -> entity_id aus ~/anlage; Rolle fehlt am Standort -> eine Entity, die es nicht gibt (Lesen scheitert wie bei einem toten Sensor)
    try:   # ROLLEN_KL_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_KL_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_KL_V1 (nur B)
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLEN_KL_V1 (nur B)

VERSION = 'DECKEL_ZEUGE_V4'
MGR = os.path.expanduser('~/deckel_manager/log.csv')
POL = os.path.expanduser('~/deckel_politik/log.csv')
WP_ENV = '/root/.wp_env'
TXT = _rolle('aus.deckel_zeuge')
NUM = {'rc1': _rolle('aus.deckel_rc1_heute'),
       'rc2': _rolle('aus.deckel_rc2_heute'),
       'pausen': _rolle('aus.deckel_pausen_heute')}
TEXT_MAX = 120          # input_text max
STELLER_ZEUGE = True    # STELLER_ZEUGE_V1 (V3). Rueckweg: sed -i 's/^STELLER_ZEUGE = True/STELLER_ZEUGE = False/' ~/deckel_zeuge.py
STELLER_DATEI = os.path.expanduser('~/platte/steller.json')   # STELLER_ZEUGE_V1: schreibt platte.py je Lauf (alle 5 min)
STELLER_FASSUNG = 'STELLER_DATEI_V1'
STELLER_MAX_S = 20 * 60
STELLER_SW = 'ladeziel'  # beide CSVs schreibt deckel_manager.py (Manager und Politik) -- der Stellweg Ladeziel
APP_TEXT = 'OK | App stellt das Ladeziel: rc und Pausen zaehlt hier niemand'
HALT_TEXT = 'OK | Ladeziel in der App angehalten: es stellt gerade niemand'
NIEMAND_TEXT = 'STEHT: das Ladeziel stellt niemand -- App nicht scharf: '
GRUND_MAX = 36          # so viel vom Grund der App passt hinter NIEMAND_TEXT in TEXT_MAX


def steller_lage(jetzt_ts, pfad=None):
    """STELLER_ZEUGE_V2 (V4): wer stellt laut der Datei von platte.py das Ladeziel? -> (lage, grund):
      ('rechner', None)   Datei fehlt, unlesbar, fremde Fassung, aelter als STELLER_MAX_S (oder mehr als 5 min voraus), Ort nicht 'app' -- wie V2
      ('app', None)       Ort 'app' und app.ladeziel.scharf is True
      ('angehalten', g)   Ort 'app', nicht scharf, app.ladeziel.gesperrt is True
      ('niemand', g)      Ort 'app', nicht scharf, nicht angehalten (auch: der Eintrag der App fehlt oder ist kein Objekt)
    g = Grund der App ohne '|' und Zeilenumbruch, hoechstens GRUND_MAX Zeichen. Wirft nie."""
    if not STELLER_ZEUGE:
        return 'rechner', None
    try:
        import datetime as _dt
        import json as _json
        with open(pfad or STELLER_DATEI) as f:
            d = _json.loads(f.read(262144))
        if not isinstance(d, dict) or d.get('fassung') != STELLER_FASSUNG or not isinstance(d.get('orte'), dict):
            return 'rechner', None
        alter = jetzt_ts - _dt.datetime.fromisoformat(str(d.get('stand'))).timestamp()
        if not (-300 <= alter <= STELLER_MAX_S and d['orte'].get(STELLER_SW) == 'app'):
            return 'rechner', None
        a = d['app'].get(STELLER_SW) if isinstance(d.get('app'), dict) else None
        if not isinstance(a, dict):
            return 'niemand', 'Eintrag der App fehlt'
        if a.get('scharf') is True:
            return 'app', None
        g = ' '.join(str(a.get('grund') or 'ohne Grund').replace('|', '/').split())[:GRUND_MAX].strip()
        return ('angehalten' if a.get('gesperrt') is True else 'niemand'), g
    except Exception:
        return 'rechner', None


def rc_aus(text):
    """rc-Code aus der Spalte 'ergebnis' von deckel_manager/log.csv (der schlimmste zuerst)."""
    t = (text or '').strip()
    for k in ('rc=2', 'rc 2', 'rc=1', 'rc 1', 'rc=0', 'rc 0'):
        if k in t:
            return k.replace(' ', '=')
    return ''


def ist_pause(zeile):
    """Eine Politik-Zeile zaehlt als Pause, wenn irgendein Feld 'pausiert' traegt."""
    return any('pausiert' in str(v) for v in zeile.values())


def zaehle(pfad, tag, was):
    """was = 'mgr' oder 'pol' -> dict. Wirft bei unlesbarer oder leerer Datei."""
    rr = datei.csv_dicts(pfad)
    if not rr:
        raise ValueError('leer: ' + pfad)
    tsk = list(rr[0].keys())[0]
    heute = [r for r in rr if (r.get(tsk) or '').startswith(tag)]
    if was == 'mgr':
        return {'laeufe': len(heute),
                'rc1': sum(1 for r in heute if rc_aus(r.get('ergebnis')) == 'rc=1'),
                'rc2': sum(1 for r in heute if rc_aus(r.get('ergebnis')) == 'rc=2')}
    return {'laeufe': len(heute), 'pausen': sum(1 for r in heute if ist_pause(r))}


def selbsttest():
    from pruef.deckel_zeuge_test import pruefe
    return pruefe(sys.modules[__name__])


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if '--selftest' in argv:
        sys.exit(0 if selbsttest() == 0 else 2)

    if not zugang.wp_env_da(WP_ENV):
        print('ABBRUCH: falscher Rechner (kein /root/.wp_env) -- Div. 75')
        sys.exit(1)

    scharf = '--apply' in argv
    jetzt = zeit.jetzt()
    tag = jetzt.date().isoformat()
    stand = jetzt.replace(microsecond=0).isoformat()

    zahlen, grund = None, ''
    lage, grund_app = steller_lage(jetzt.timestamp(), STELLER_DATEI)   # STELLER_ZEUGE_V2 (V4)
    if os.environ.get('ES_IN_APP') == '1':   # ZEUGE_APP_V1: in der App sind die CSVs die eigenen Logs -- immer aus ihnen zaehlen
        lage, grund_app = 'rechner', None   # ZEUGE_APP_V1
    if lage != 'rechner':   # STELLER_ZEUGE_V1 (V3): die CSVs dieses Rechners stehen -- nicht aus ihnen zaehlen
        zahlen = {'rc1': 0, 'rc2': 0, 'pausen': 0}
        if lage == 'app':
            text = '%s | %s' % (stand, APP_TEXT)
            info = 'die App stellt das Ladeziel (~/platte/steller.json: scharf) -- auf diesem Rechner kein Lauf, Zahlen 0'
        elif lage == 'angehalten':
            text = '%s | %s' % (stand, HALT_TEXT)
            info = 'das Ladeziel ist in der App angehalten (%s) -- auf diesem Rechner kein Lauf, Zahlen 0' % grund_app
        else:
            text = ('%s | %s%s' % (stand, NIEMAND_TEXT, grund_app))[:TEXT_MAX]
            info = 'NIEMAND stellt das Ladeziel: in der App eingerichtet, aber nicht scharf (%s) -- der Waechter liest den Text als Befund' % grund_app
    else:
        try:
            m = zaehle(MGR, tag, 'mgr')
            p = zaehle(POL, tag, 'pol')
            zahlen = {'rc1': m['rc1'], 'rc2': m['rc2'], 'pausen': p['pausen']}
            text = '%s | OK' % stand
            info = 'mgr %d Laeufe  rc1 %d  rc2 %d | pol %d Laeufe  pausen %d' % (
                m['laeufe'], m['rc1'], m['rc2'], p['laeufe'], p['pausen'])
        except Exception as e:
            grund = ('%s' % e)[:60].replace('\n', ' ')
            text = '%s | FEHLER: %s' % (stand, grund)
            info = 'CSV nicht lesbar -- Zahlen bleiben unangetastet'

    print('%s  %s' % (VERSION, 'SCHARF' if scharf else 'DRY-RUN'))
    print('  %s' % info)
    print('  %s = %r' % (TXT, text))
    if zahlen:
        for k in ('rc1', 'rc2', 'pausen'):
            print('  %s = %d' % (NUM[k], zahlen[k]))
    if len(text) > TEXT_MAX:
        print('  ABBRUCH: Text laenger als input_text max (%d)' % TEXT_MAX)
        sys.exit(3)
    if not scharf:
        print('  (nichts geschrieben -- ohne --apply)')
        return

    try:
        url, tok = zugang.ha_zugang(zugang.umgebung(WP_ENV))
    except zugang.ZugangFehlt:
        print('ABBRUCH: HASS_URL/HASS_TOKEN fehlen')
        sys.exit(1)
    ha = HA(url, tok, timeout=30)
    if zahlen:
        for k in ('rc1', 'rc2', 'pausen'):
            ha.dienst('input_number', 'set_value', {'entity_id': NUM[k], 'value': zahlen[k]})
    ha.dienst('input_text', 'set_value', {'entity_id': TXT, 'value': text})
    print('  geschrieben.')


if __name__ == '__main__':
    main()
