#!/usr/bin/env python3
# auto_wecker.py -- AUTO_WECKER_V1 (04.10.2026; ROLLE_AUTO_V1 10.12.2026, A7: Rolle auto.laedt statt festem Namen; Rueckweg ein --zurueck). Betreiber: "haette gedacht dass der verteiler das schon mitbekommt".
# Der byd_manager laeuft im 15-min-Takt (Cron 2-59/15); eine Ladung von 10 min (04.10. 17:21-17:31) lief ganz dazwischen,
# der Auto-Deckel kam nie zum Zug. Dieser Wecker SCHREIBT NICHTS: er ruft den byd_manager (den einzigen Gen24-Schreiber)
# zusaetzlich auf -- sofort, wenn evcc mit dem Laden beginnt oder aufhoert, und alle 5 min, solange das Auto laedt.
# Nie parallel zum Cron-Lauf (Minute 2 je Viertel wird uebersprungen, ein laufender byd_manager auch -- dann naechste Minute).
# evcc tot/unlesbar -> nichts (der 15-min-Lauf behandelt 'evcc tot' selbst).
# Aufruf: Cron * * * * *  ~/wp/bin/python -B ~/auto_wecker.py --cron   . Probe ohne --cron: zeigt nur, was er taete.
#         --selftest: die Entscheidung an gestellten Faellen.
# Rueckweg: Crontab-Zeile raus (der Wecker hat keinen Zustand ausser ~/auto_wecker/zustand.json).
import os, sys, json, csv, time, subprocess, datetime as dt

sys.path.append(os.path.expanduser('~'))
from basis import ha, zugang
from basis import anlage   # ROLLE_AUTO_V1 (A7, 10.12.2026): die Ladung des Autos ueber die Rolle auto.laedt, kein fester Name

HOME = os.path.expanduser('~')
DIR = os.path.join(HOME, 'auto_wecker'); ZUST = os.path.join(DIR, 'zustand.json'); LOG = os.path.join(DIR, 'log.csv')
BM = os.path.join(HOME, 'byd_manager.py'); PY = sys.executable if str(os.environ.get('GEN24_TOR') or '').strip() else os.path.join(HOME, 'wp', 'bin', 'python')   # WECKER_TOR_V1 (V3, e4812d): in der App (GEN24_TOR) gibt es ~/wp nicht -- derselbe Interpreter; ohne GEN24_TOR wie V2
TAKT_MIN = 5.0          # waehrend der Ladung alle 5 min ein Lauf
CRON_MINUTE = 0         # TAKT_V1 (09.10.2026): byd_manager-Cron 0-59/15 (vorher 2-59/15) -- diese Minute je Viertel laeuft er ohnehin
VERSION = 'AUTO_WECKER_V3'   # V3 WECKER_TOR_V1 (07.12.2026, Buendel e4812d): Interpreter in der App; V2.1 (b1510e): Zugang und HA aus ~/basis; Entscheidung und Ausgabe unveraendert


def entscheid(laedt, zust, jetzt_ts, minute):
    """-> (anstossen?, grund, neuer_zustand). laedt: True/False/None (None = evcc unlesbar)."""
    z = dict(zust or {})
    if laedt is None:
        return False, 'evcc unlesbar -- nichts', z
    alt = z.get('laedt'); letzt = float(z.get('letzter_lauf', 0) or 0)
    if minute % 15 == CRON_MINUTE:   # der Cron-Lauf kommt jetzt ohnehin und sieht denselben Zustand
        z.update(laedt=laedt, letzter_lauf=jetzt_ts)
        return False, 'Cron-Minute -- der 15-min-Lauf kommt', z
    if alt is not None and alt != laedt:
        z.update(laedt=laedt, letzter_lauf=jetzt_ts)
        return True, 'Ladung %s' % ('beginnt' if laedt else 'endet'), z
    if laedt and (jetzt_ts - letzt) >= TAKT_MIN * 60 - 5:
        z.update(laedt=laedt, letzter_lauf=jetzt_ts)
        return True, 'Ladung laeuft -- Takt %d min' % TAKT_MIN, z
    z['laedt'] = laedt
    return False, 'nichts', z


def laedt_lesen(ent=None, hole=None):
    """ROLLE_AUTO_V1: -> True/False/None (None = unbekannt: Rolle fehlt oder unbekannt, evcc tot). ent/hole nur fuer den Selbsttest."""
    try:
        eid = (ent or anlage.ent)('auto.laedt')   # ROLLE_AUTO_V1: Rolle fehlt oder unbekannt -> Ausnahme -> laedt unbekannt (wie evcc tot)
        s = (hole or (lambda p_: ha.HA(*zugang.ha_zugang(env=zugang.umgebung()), timeout=20).json(p_)))('/api/states/' + eid)['state']
        return True if s == 'on' else (False if s == 'off' else None)
    except Exception:
        return None


def selftest():
    ok = True
    def chk(n, c):
        nonlocal ok; print('  [%s] %s' % ('ok' if c else 'FEHLER', n)); ok = ok and c
    t = 1_000_000.0
    chk('Ladung beginnt -> sofort', entscheid(True, {'laedt': False, 'letzter_lauf': t - 600}, t, 21)[0])
    chk('Ladung endet -> sofort', entscheid(False, {'laedt': True, 'letzter_lauf': t - 60}, t, 31)[0])
    chk('laedt, letzter Lauf vor 2 min -> nichts', not entscheid(True, {'laedt': True, 'letzter_lauf': t - 120}, t, 24)[0])
    chk('laedt, letzter Lauf vor 5 min -> Takt', entscheid(True, {'laedt': True, 'letzter_lauf': t - 300}, t, 26)[0])
    chk('kein Auto, lange nichts -> nichts', not entscheid(False, {'laedt': False, 'letzter_lauf': t - 9999}, t, 40)[0])
    a, g, z = entscheid(True, {'laedt': False, 'letzter_lauf': t - 600}, t, 15 + CRON_MINUTE)
    chk('Flanke in der Cron-Minute -> kein Zweitlauf, Zustand nachgezogen', not a and z['laedt'] is True and z['letzter_lauf'] == t)
    chk('erster Lauf ohne Zustand: kein Auto -> nichts, merkt sich den Zustand', entscheid(False, {}, t, 10)[0] is False and entscheid(False, {}, t, 10)[2]['laedt'] is False)
    chk('erster Lauf ohne Zustand, Auto laedt -> anstossen (Takt)', entscheid(True, {}, t, 10)[0] is True)
    rufe = []
    def _hole(p_, w_='on'):
        rufe.append(p_)
        return {'state': w_}
    def _fehlt(k_):
        raise anlage.RolleFehlt(k_)
    chk('ROLLE_AUTO_V1: liest die Entity der Rolle auto.laedt (on -> laedt, off -> nicht, sonst unbekannt)', laedt_lesen(lambda k_: 'binary_sensor.test_' + k_.replace('.', '_'), _hole) is True
        and rufe == ['/api/states/binary_sensor.test_auto_laedt'] and laedt_lesen(lambda k_: 'binary_sensor.x', lambda p_: {'state': 'off'}) is False
        and laedt_lesen(lambda k_: 'binary_sensor.x', lambda p_: {'state': 'unavailable'}) is None)
    chk('ROLLE_AUTO_V1 Gegenprobe: Rolle fehlt -> unbekannt, keine Anfrage', laedt_lesen(_fehlt, _hole) is None and len(rufe) == 1)
    chk('evcc unlesbar -> nichts, Zustand bleibt', entscheid(None, {'laedt': True, 'letzter_lauf': t - 900}, t, 10) == (False, 'evcc unlesbar -- nichts', {'laedt': True, 'letzter_lauf': t - 900}))
    print('SELFTEST %s' % ('BESTANDEN' if ok else 'FEHLGESCHLAGEN')); sys.exit(0 if ok else 1)


def laeuft_schon():
    r = subprocess.run(['pgrep', '-f', 'byd_manager.py --scharf'], capture_output=True, text=True)
    return r.returncode == 0


def main():
    if '--selftest' in sys.argv:
        selftest()
    cron = '--cron' in sys.argv
    os.makedirs(DIR, exist_ok=True)
    laedt = laedt_lesen()   # ROLLE_AUTO_V1
    try:
        zust = json.load(open(ZUST))
    except Exception:
        zust = {}
    jetzt = dt.datetime.now().astimezone()
    an, grund, neu = entscheid(laedt, zust, time.time(), jetzt.minute)
    if an and laeuft_schon():
        an, grund, neu = False, 'byd_manager laeuft gerade -- naechste Minute', zust
    if not cron:
        print('%s %s: laedt=%s -> %s (%s)' % (VERSION, jetzt.strftime('%H:%M:%S'), laedt, 'anstossen' if an else 'nichts', grund))
        return
    rc = ''
    if an:
        with open(os.path.join(HOME, 'byd_manager', 'cron.log'), 'a') as f:
            rc = subprocess.run([PY, BM, '--scharf', '--cron'], stdout=f, stderr=subprocess.STDOUT, timeout=240).returncode
        neue = not os.path.exists(LOG)
        with open(LOG, 'a', newline='') as f:
            w = csv.writer(f)
            if neue:
                w.writerow(['ts', 'laedt', 'grund', 'rc'])
            w.writerow([jetzt.isoformat(timespec='seconds'), laedt, grund, rc])
    tmp = ZUST + '.neu'
    with open(tmp, 'w') as f:
        json.dump(neu, f)
    os.replace(tmp, ZUST)


if __name__ == '__main__':
    main()
