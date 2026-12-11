# kern_faktor.py -- KERN_FAKTOR_V1 (30.09.2026, OFFEN Par. 4): EIN Leser fuer den Entladefaktor des Kerns.
# Der Faktor = kWh an der Steckdose je 100 Punkte BYD-Anzeige / nutzbare Kapazitaet, gelernt von modell.py
# (~/modell/parameter.json, Parameter entlade_faktor). Der Verteiler rechnet seit V20 damit (kap_plan);
# zeitreihe.py und byd_manager.py rechneten den Pool bis hierher mit kap x byd_wirkungsgrad (0,864).
# Dieselbe Regel wie verteiler.lese_entlade_faktor(): Status OK, hoechstens 72 h alt, 0,70..1,00 --
# sonst Rueckfall auf eta (byd_wirkungsgrad). Wirft nie. Kein Netz, kein HA: importierbar und testbar.
import json, os, datetime as dt

VERSION = 'KERN_FAKTOR_V1'
PFAD = os.path.join(os.path.expanduser('~'), 'modell', 'parameter.json')
MAX_H = 72.0
LO, HI = 0.70, 1.00


def lese_entlade_faktor(eta, pfad=None, jetzt=None):
    """-> (faktor, quelle). Rueckfall = eta mit Grund in der Quelle."""
    pfad = pfad or PFAD
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    try:
        with open(pfad) as fh:
            d = json.load(fh)
        p_ = (d.get('parameter') or {}).get('entlade_faktor') or {}
        if not str(p_.get('status', '')).startswith('OK'):
            raise ValueError('Lerner-Status %s' % str(p_.get('status'))[:60])
        f_ = float(p_.get('wert'))
        alter = (jetzt - dt.datetime.fromisoformat(d['stand'])).total_seconds() / 3600.0
        if alter > MAX_H:
            raise ValueError('Lerner %.0f h alt' % alter)
        if not LO <= f_ <= HI:
            raise ValueError('Faktor %.3f ausserhalb %.2f..%.2f' % (f_, LO, HI))
        return f_, 'OK: %.3f gelernt (n %s, Stand %s)' % (f_, p_.get('n'), str(d['stand'])[:16])
    except Exception as e:
        return eta, 'Rueckfall %.3f = byd_wirkungsgrad: %s' % (eta, str(e)[:80])


def selftest():
    import tempfile, shutil
    ok = True
    def chk(n, c):
        nonlocal ok
        print('  [%s] %s' % ('ok' if c else 'FEHLER', n)); ok = ok and c
    td = tempfile.mkdtemp(prefix='kf_')
    try:
        j = dt.datetime(2026, 9, 30, 12, 0, tzinfo=dt.timezone.utc)
        def mk(st, w, h=0, name='p.json'):
            p = os.path.join(td, name)
            with open(p, 'w') as fh:
                json.dump({'stand': (j - dt.timedelta(hours=h)).isoformat(),
                           'parameter': {'entlade_faktor': {'status': st, 'wert': w, 'n': 14}}}, fh)
            return p
        f, q = lese_entlade_faktor(0.864, mk('OK', 0.885), j)
        chk('OK -> gelernter Wert', f == 0.885 and q.startswith('OK'))
        for name, p in (('alt', mk('OK', 0.885, 80)), ('Status', mk('FEHLER', 0.885)), ('zu klein', mk('OK', 0.6)),
                        ('zu gross', mk('OK', 1.2)), ('fehlt', os.path.join(td, 'nix.json'))):
            f, q = lese_entlade_faktor(0.864, p, j)
            chk('%s -> Rueckfall eta' % name, f == 0.864 and q.startswith('Rueckfall'))
        with open(os.path.join(td, 'kaputt.json'), 'w') as fh:
            fh.write('x{')
        f, q = lese_entlade_faktor(0.864, os.path.join(td, 'kaputt.json'), j)
        chk('kaputtes JSON -> Rueckfall eta', f == 0.864)
    finally:
        shutil.rmtree(td, ignore_errors=True)
    print('SELBSTTEST %s: %s' % (VERSION, 'BESTANDEN' if ok else 'FEHLER'))
    return ok


if __name__ == '__main__':
    import sys
    sys.exit(0 if selftest() else 1)
