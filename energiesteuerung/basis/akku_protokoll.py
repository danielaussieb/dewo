# -*- coding: ascii -*-
"""basis.akku_protokoll -- was der byd_manager je Viertelstunde am Hausakku geschrieben hat (sein Protokoll log.csv). Zwei Leser: zeitstrahl.py fuer die letzten
24 Stunden, motor/motor.py fuer einen vergangenen Tag (RUECKBLICK_GANZ_V1, 29.12.2026). Codes: '-' frei, 'P' Preis, 'K' Auto, 'H' Rueckfall des Managers, '?' unbekannt.
Liest nur, wirft nie."""
import csv
import datetime as dt
import io
import os
import re

SCHRITT = 900
RAND_S, BLOCK_B = 3600, 32768
LOG_TAIL_B = 600000   # V3: nur das Ende der Datei lesen (26 h x 4 Laeufe x ~1 kB)
AK_FENSTER = re.compile(r'(DISCHARGE_MAX|CHARGE_MAX) P=(\d+)')


def ak_zeile(betrieb, wuerde, geschrieben):
    """V3: ein Lauf des byd_manager -> (code, entlade_w|None, drossel_w|None). Es gilt nur, was scharf und ohne FEHLER/WARNUNG
    geschrieben wurde ('TOU: ...' bzw. 'TOU geleert'); sonst '?'. Den Grund liefert die Klammer in wuerde (dieselbe Fensterliste)."""
    g = str(geschrieben or '')
    if betrieb != 'scharf' or not (g.startswith('TOU: ') or g.startswith('TOU geleert')):
        return '?', None, None
    ent = dro = None
    for typ, w in AK_FENSTER.findall(g):
        if typ == 'DISCHARGE_MAX':
            ent = int(w)
        else:
            dro = int(w)
    if ent is None:
        return '-', None, dro
    u = str(wuerde or '')
    if '(Auto-Sperre' in u or '(Auto-Deckel)' in u:
        return 'K', ent, dro
    return ('P' if ('(Verteiler)' in u or '(Entlade-Regler)' in u) else 'H'), ent, dro


def akku_protokoll(pfad, a, b, tail=LOG_TAIL_B, bereich=None):
    """V3: ~/byd_manager/log.csv -> je Viertel [a, b) (codes, entlade_w, drossel_w, status). Liest nur das Dateiende (oder den bereich [von, bis) in Byte); der Lauf um
    hh:02 gilt fuer das Viertel ab hh:00, zwei Laeufe im selben Viertel: der spaetere. Wirft nie."""
    n = max(0, (b - a) // SCHRITT)
    code, ent, dro = ['?'] * n, [None] * n, [None] * n
    try:
        with open(pfad, 'rb') as f:
            kopf = next(csv.reader([f.readline().decode('utf-8', 'replace').strip('\r\n')]), [])
            f.seek(0, 2); ab = bereich[0] if bereich else max(0, f.tell() - tail); f.seek(ab)
            roh = f.read(bereich[1] - ab if bereich else -1).decode('utf-8', 'replace')
    except OSError as e:
        return code, ent, dro, ('FEHLT: %s' % e)[:120]
    if ab > 0:
        roh = roh.split('\n', 1)[1] if '\n' in roh else ''   # angeschnittene erste Zeile
    try:
        it, ib, iw, ig = kopf.index('ts'), kopf.index('betrieb'), kopf.index('wuerde'), kopf.index('geschrieben')
    except ValueError:
        return code, ent, dro, 'FEHLER: Kopf ohne ts/betrieb/wuerde/geschrieben'
    m = 0
    try:
        for z in csv.reader(io.StringIO(roh)):
            if len(z) <= max(it, ib, iw, ig) or z[it] == 'ts':
                continue
            try:
                i = (int(dt.datetime.fromisoformat(z[it]).timestamp()) - a) // SCHRITT
            except ValueError:
                continue
            if 0 <= i < n:
                r_ = ak_zeile(z[ib], z[iw], z[ig]); m += 1
                if r_[0] != '?' or code[i] == '?':   # ein spaeterer Lauf ohne Wirkung (Schatten, FEHLER) loescht das Fenster nicht
                    code[i], ent[i], dro[i] = r_
    except Exception as e:   # csv.Error, kaputte Zeile: lieber alles unbekannt als halb falsch
        n_ = ['?'] * n
        return n_, [None] * n, [None] * n, ('FEHLER: %s: %s' % (type(e).__name__, e))[:120]
    return code, ent, dro, 'OK: %d Laeufe' % m


def _beginnt(pfad, ab):
    """-> Zeit (s) der ersten ganzen Zeile ab Byte `ab`, None ohne lesbare Zeit"""
    try:
        with open(pfad, 'rb') as f:
            f.seek(ab); f.readline()
            while f.tell() < ab + 65536:   # eine Zeile ohne Zeit (Umbruch in einem Feld) ist kein Grund aufzugeben
                z = f.readline()
                if not z:
                    return None
                try:
                    return dt.datetime.fromisoformat(z.split(b',', 1)[0].decode('ascii')).timestamp()
                except ValueError:
                    continue
    except OSError:
        pass
    return None


def _stelle(pfad, n, t, danach=False):
    """-> Byte, ab dem (danach: bis zu dem) alles zur Zeit t dabei ist, auf BLOCK_B genau"""
    lo, hi = 0, n   # ab lo: aelter als t; ab hi: nicht aelter (oder keine Zeile mehr)
    while hi - lo > BLOCK_B:
        m = (lo + hi) // 2; z = _beginnt(pfad, m)
        if (z < t) if z is not None else danach:   # dahinter keine Zeile mehr: fuer das Ende bis zum Schluss lesen, fuer den Anfang davor bleiben
            lo = m
        else:
            hi = m
    return min(n, hi + BLOCK_B) if danach else lo


def tag(pfad, a, b):
    """RUECKBLICK_GANZ_V1: akku_protokoll fuer einen vergangenen Tag [a, b): nur dieser Teil der Datei -> {schritt, ab, gemessen, gemessen_w, status}
    oder None, wenn das Protokoll ueber diesen Tag nichts sagt (kein solcher Akku, zu lange her)."""
    try:
        n = os.path.getsize(pfad)
    except OSError:
        return None
    if n <= LOG_TAIL_B:
        von, bis = 0, n
    else:   # die Zeilen stehen der Zeit nach: Anfang und Ende des Tages durch Halbieren suchen, so ist es gleich, wie gross die Datei ist
        von, bis = _stelle(pfad, n, a - RAND_S), _stelle(pfad, n, b + RAND_S, True)
    code, ent, _, st = akku_protokoll(pfad, a, b, bereich=(von, bis))
    if set(code) <= {'?'} and st.startswith('OK'):   # ein kaputtes Protokoll sagt die Seite
        return None
    return {'schritt': SCHRITT, 'ab': int(a), 'gemessen': ''.join(code), 'gemessen_w': ent, 'status': st}


def selbsttest():
    import tempfile
    aus = []
    ck = lambda n, ok, x='': aus.append((n, bool(ok), x))
    t0 = 1760000000 // 86400 * 86400
    iso = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat()
    with tempfile.TemporaryDirectory() as td:
        pf = os.path.join(td, 'log.csv')
        ck('ohne Datei None', tag(pf, t0, t0 + 86400) is None)
        with open(pf, 'w', newline='') as f:
            w = csv.writer(f); w.writerow(['ts', 'betrieb', 'wuerde', 'geschrieben', 'begruendung'])
            for k in range(96 * 12):   # zwoelf Tage; am dritten von 10 bis 12 Uhr gesperrt, am vierten von 10 bis 11 Uhr begrenzt
                d_, v = divmod(k, 96)
                g = (0 if d_ == 2 and 40 <= v < 48 else 500 if d_ == 3 and 40 <= v < 44 else None)
                w.writerow([iso(t0 + k * 900 + 125), 'scharf', 'TOU (Verteiler)' if g is not None else 'frei', 'TOU: DISCHARGE_MAX P=%d x-y' % g if g is not None else 'TOU geleert', 'Grund, mit Umbruch\n' + 'x' * 1200])
        n = os.path.getsize(pf)
        d3, d4 = tag(pf, t0 + 2 * 86400, t0 + 3 * 86400), tag(pf, t0 + 3 * 86400, t0 + 4 * 86400)
        ck('Datei groesser als das gelesene Ende', n > 2 * LOG_TAIL_B, n)
        ck('Tag drei: 10 bis 12 Uhr gesperrt, sonst frei', d3 and d3['gemessen'] == '-' * 40 + 'P' * 8 + '-' * 48 and d3['gemessen_w'][40:49] == [0] * 8 + [None] and d3['ab'] == t0 + 2 * 86400, d3)
        ck('Tag vier: nur begrenzt, die Leistung steht dabei', d4 and d4['gemessen'][40:45] == 'PPPP-' and d4['gemessen_w'][40] == 500, d4)
        ck('erster Tag ganz da', (tag(pf, t0, t0 + 86400) or {}).get('gemessen') == '-' * 96)
        gelesen = []; echt = globals()['akku_protokoll']
        try:
            globals()['akku_protokoll'] = lambda p, x, y, bereich: gelesen.append(bereich[1] - bereich[0]) or echt(p, x, y, bereich=bereich)
            alle = [tag(pf, t0 + d * 86400, t0 + (d + 1) * 86400)['gemessen'].count('?') for d in range(12)]
        finally:
            globals()['akku_protokoll'] = echt
        ck('jeder Tag ganz, gelesen nur dieser Tag', alle == [0] * 12 and max(gelesen) < n / 6, (alle, max(gelesen), n))
        z_ = ['ts,betrieb,wuerde,geschrieben,begruendung'] + ['%s,scharf,%s,TOU: DISCHARGE_MAX P=%d x-y,"%s"' % (iso(t0 + k * 900 + 125), 'TOU (Verteiler)', k, 'Umbruch\n' * (60 if k % 50 == 7 else 1) + 'x' * 1100) for k in range(96 * 8)]
        for k in range(97, 96 * 8, 96):   # der erste Lauf jedes Tages steht zwei Zeilen zu frueh, der letzte zwei zu spaet
            z_[k - 3:k + 3] = [z_[k]] + z_[k - 3:k - 1] + z_[k + 1:k + 3] + [z_[k - 1]]
        p2 = os.path.join(td, 'v.csv')
        with open(p2, 'w') as f:
            f.write('\n'.join(z_) + '\n')
        gz = [akku_protokoll(p2, t0 + d * 86400, t0 + (d + 1) * 86400, tail=10 ** 9)[1] for d in range(8)]
        bl = globals()['BLOCK_B']
        try:
            globals()['BLOCK_B'] = 1   # ohne den Spielraum des Blocks: der Rand der Zeit allein muss reichen
            ck('... auch ohne Spielraum beim Suchen', [tag(p2, t0 + d * 86400, t0 + (d + 1) * 86400)['gemessen_w'] for d in range(8)] == gz)
        finally:
            globals()['BLOCK_B'] = bl
        ck('vertauschte Zeilen und lange Umbrueche: gleich dem Lesen der ganzen Datei', [tag(p2, t0 + d * 86400, t0 + (d + 1) * 86400)['gemessen_w'] for d in range(8)] == gz and gz[3] == list(range(288, 384)), gz[3])
        ck('vor dem Protokoll None', tag(pf, t0 - 86400, t0) is None)
        with open(os.path.join(td, 'k.csv'), 'w') as f:
            f.write('a,b\n1,2\n')
        ck('kaputtes Protokoll nennt sich', tag(os.path.join(td, 'k.csv'), t0, t0 + 86400)['status'].startswith('FEHLER'))
        ck('Tag mit 25 Stunden', len(tag(pf, t0, t0 + 90000)['gemessen']) == 100)
    for n_, ok, x in aus:
        print('%s %s%s' % ('ok  ' if ok else 'FEHL', n_, '' if ok else ' -- %s' % (x,)))
    return all(ok for _, ok, _ in aus)


if __name__ == '__main__':
    raise SystemExit(0 if selbsttest() else 1)
