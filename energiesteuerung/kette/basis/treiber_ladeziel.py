# -*- coding: ascii -*-
"""basis.treiber_ladeziel -- TREIBER_LADEZIEL_V1 (EW5, Auftrag BAU_2026-11-28_RESTE_EW5, 16.11.2026): der Ladeziel-Wunsch aus der Absicht.

Der erste Stellweg, der die Absicht (ABSICHT_V1, ~/verteiler/absicht.json) ueber den Rahmen basis.treiber liest. Der Schreiber bleibt die
Ladeziel-Politik in deckel_manager.py (politik_lauf): sie fragt hier nur nach der QUELLE ihres Wunsches -- alles danach (alte Politik als
Rueckfall, Hand-Sperre bis 06:00, Absenk-Guard, Entprellung, Slider, Manager-Kern, Gen24-Werkzeug) bleibt bei ihr, Wort fuer Wort.

wunsch_aus_absicht(jetzt, ...) -> (stufe|None, grund, info): liest ueber basis.treiber (absicht_lesen: Fassung, echter Zeitstempel, Frische
  30 min, nicht mehr als 5 min in der Zukunft, status UND plan_status OK; stellweg_holen('ladeziel'): wer stellt; soll_aus_absicht: Stellweg-
  Status OK, die Zeile fuer jetzt). Gilt nur mit Steller eigen. Zeile: Wort frei, Zusatz ladeziel_pct als Zahl oder Text (Typen werden nicht
  vorausgesetzt, Falle 33; bool -> None) in STUFEN. Der Grund im Erfolg hat GENAU die Form von deckel_manager.z4_wunsch (Leser: kurzgrund,
  MQTT deckel_politik/attr, werkzeug/eingang.py, ein/claude/eingang_gate.py, rueckblick_gleich.py); die Kennlinie steht nicht in der
  Absicht -- sie kommt aus den Attributen von sensor.verteiler (vom Aufrufer gereicht), sonst '?'. Gruende ohne Wunsch beginnen mit
  einem Praefix aus werkzeug/eingang.py DP_RUECKFALL (die Zaehlung erkennt sie als Rueckfall wie die Gruende von z4_wunsch).
quelle(jetzt, scharf, sensor_w, sensor_g, ...) -> (wunsch, grund, info): die Dreifach-Sperre -- nur mit scharf (Aufruf scharf UND Marker
  ~/treiber/ladeziel/SCHARF_OK, das prueft der Aufrufer) UND Steller eigen gilt die Absicht; sonst bleibt der Wunsch des Sensors, und die
  Absicht laeuft im Schatten mit (gleich|ANDERS). info['status'] ist die Zeile fuer den Fehlerkanal: 'OK: ...', 'SCHATTEN: ...',
  'RUECKFALL: ...'.
kanal_schreiben(info, ordner) -- Fehlerkanal <ordner>/kanal.json je Lauf (Muster basis.treiber._kanal: atomar, echter Zeitstempel, Feld
  sensor, Minimalform bei Fehler). Wirft nie.
Nur Standardbibliothek und basis.treiber. Selbsttest (ohne Netz, nur Temp-Ordner): python3 -B ~/basis/treiber_ladeziel.py --selbsttest
"""
import datetime as _dt
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from basis import treiber as T   # noqa: E402

FASSUNG = 'TREIBER_LADEZIEL_V1'
STELLWEG = 'ladeziel'
STUFEN = (40, 50, 60, 70, 80, 90, 100)                                                   # = deckel_manager.Z4_STUFEN (der Aufrufer reicht seine); 50 und 60: AKKU_MITTE_V1, 40: AKKU_STARK_V1
KURZ = {40: 'genug Sonne', 50: 'genug Sonne', 60: 'genug Sonne', 70: 'reichlich Vorrat', 80: 'normal', 90: 'wenig Luft', 100: 'Netzbezug geplant'}   # = deckel_manager.Z4_KURZ (der Aufrufer reicht seine)
GRUND_FORM = 'Verteiler: Ladeziel %d - %s (Netz 48 h je Stufe %s kWh)'                     # = die Form aus deckel_manager.z4_wunsch


def ordner_std():
    return os.path.join(T.ordner_std(), STELLWEG)


def marker_pfad(ordner=None):
    return os.path.join(ordner or ordner_std(), T.MARKER)


def stufe_lesen(v, stufen=STUFEN):
    """-> (stufe, '') oder (None, grund). Zahl oder Text; bool, unlesbar oder nicht in stufen -> None."""
    if isinstance(v, bool):
        return None, 'deckel_wunsch (Absicht) unlesbar (%r)' % (v,)
    try:
        f = float(str(v).strip())
    except ValueError:
        return None, 'deckel_wunsch (Absicht) unlesbar (%r)' % (v,)
    if f not in stufen:
        return None, 'deckel_wunsch (Absicht) %r nicht in %s' % (v, tuple(stufen))
    return int(f), ''


def kennlinie_text(attr):
    """die Kennlinie aus den Attributen von sensor.verteiler wie in z4_wunsch, sonst '?'"""
    try:
        kl = attr.get('deckel_kennlinie')
        return ' '.join('%s:%s' % (k, kl[k]) for k in sorted(kl, key=float))
    except Exception:
        return '?'


def _grund_absicht(g):
    """Grund von absicht_lesen -> Grund mit DP_RUECKFALL-Praefix"""
    g = str(g)
    if g.startswith('Absicht alt') or 'in der Zukunft' in g:
        return 'Verteiler-Stand der %s' % g
    if g.startswith('Absicht ohne echten Zeitstempel'):
        return 'Verteiler: stand unlesbar (%s)' % g
    if g.startswith('Absicht meldet') or g.startswith('Plan der Absicht meldet'):
        return 'Verteiler meldet (%s)' % g
    return 'Verteiler nicht lesbar: %s' % g


def _grund_zeile(g, fehlt):
    g = str(g)
    if fehlt or g.startswith('keine Zeile'):
        return 'deckel_wunsch fehlt in der Absicht (%s)' % g
    return 'Verteiler z4_status (Absicht) %s' % g


def wunsch_aus_absicht(jetzt, absicht_pfad=None, anlage_mod=None, verteiler_attr=None, gereicht=None, stufen=STUFEN, kurz=KURZ):
    """-> (stufe|None, grund, info). Wirft nie."""
    info = {'steller': None, 'absicht': None, 'zeile': None, 'roh': None, 'kennlinie': None}
    try:
        sw, sg = T.stellweg_holen(STELLWEG, gereicht=gereicht, anlage_mod=anlage_mod)
        if sw is None:
            return None, 'Steller nicht lesbar: %s' % sg, info
        info['steller'] = sw['steller']
        if sw['steller'] != 'eigen':
            return None, 'Steller %s: das Ladeziel stellt nicht die eigene Politik' % sw['steller'], info
        pfad = absicht_pfad or T.absicht_std()
        a, ag = T.absicht_lesen(pfad, jetzt)
        info['absicht'] = ag
        if a is None:
            return None, _grund_absicht(ag), info
        soll, zg, fehlt = T.soll_aus_absicht(a, STELLWEG, jetzt)
        info['zeile'] = zg
        if soll is None:
            return None, _grund_zeile(zg, fehlt), info
        if soll['wort'] != 'frei':
            return None, 'deckel_wunsch (Absicht): Wort %r statt frei' % (str(soll['wort'])[:20],), info
        v = soll['zusatz'].get('ladeziel_pct')
        info['roh'] = repr(v)[:40]
        st, g = stufe_lesen(v, stufen)
        if st is None:
            return None, g, info
        kt = kennlinie_text(verteiler_attr)
        info['kennlinie'] = 'Sensor' if kt != '?' else '?'
        return st, GRUND_FORM % (st, kurz[st], kt), info
    except Exception as e:
        return None, 'Verteiler nicht lesbar: Absicht-Fehler %s' % T.fehler_text(e, 80), info


def _w(x):
    return '-' if x is None else str(x)


def quelle(jetzt, scharf, sensor_w, sensor_g, verteiler_attr=None, absicht_pfad=None, anlage_mod=None, gereicht=None, stufen=STUFEN, kurz=KURZ):
    """Dreifach-Sperre: scharf (Aufruf scharf UND Marker, vom Aufrufer) UND Steller eigen -> der Wunsch aus der Absicht; sonst der Wunsch des
    Sensors unveraendert und die Absicht im Schatten. -> (wunsch, grund, info); info traegt status, weg, absicht_w/_g, sensor_w/_g, gleich."""
    w, g, i = wunsch_aus_absicht(jetzt, absicht_pfad, anlage_mod, verteiler_attr, gereicht, stufen, kurz)
    gleich = (w == sensor_w) and (w is None or g == sensor_g)
    info = {'fassung': FASSUNG, 'absicht_w': w, 'absicht_g': g, 'sensor_w': sensor_w, 'sensor_g': sensor_g, 'gleich': gleich,
            'steller': i.get('steller'), 'absicht': i.get('absicht'), 'zeile': i.get('zeile'), 'roh': i.get('roh'), 'kennlinie': i.get('kennlinie')}
    if scharf and i.get('steller') == 'eigen':
        info['weg'], info['betrieb'] = 'absicht', 'scharf'
        if w is not None:
            info['status'] = 'OK: Ladeziel %d aus der Absicht (%s; Sensor %s, %s)' % (w, i.get('absicht'), _w(sensor_w), 'gleich' if gleich else 'ANDERS')
        else:
            info['status'] = 'RUECKFALL: %s -- alte Politik' % g
        return w, g, info
    info['weg'], info['betrieb'] = 'sensor', 'schatten'
    warum = 'Marker fehlt' if not scharf else 'Steller %s' % _w(i.get('steller'))
    info['status'] = 'SCHATTEN: Absicht %s, Sensor %s, %s (%s)' % (_w(w), _w(sensor_w), 'gleich' if gleich else 'ANDERS', warum)
    if w is None:
        info['status'] += ' -- %s' % g[:120]
    return sensor_w, sensor_g, info


def kanal_schreiben(info, ordner=None):
    """Fehlerkanal <ordner>/kanal.json (Muster basis.treiber._kanal). Wirft nie; -> '' oder der Fehlertext."""
    try:
        d = ordner or ordner_std()
        st = str(info.get('status') or 'FEHLER: kein Status')
        erg = {'fassung': FASSUNG, 'stellweg': STELLWEG, 'treiber': 'deckel_manager (Ladeziel-Politik)', 'betrieb': info.get('betrieb') or ('scharf' if st.startswith(('OK', 'RUECKFALL')) else 'schatten'),
               'stand': T.iso(T.jetzt()), 'status': st[:300],
               'soll': ({'wort': 'frei', 'zusatz': {'ladeziel_pct': info.get('absicht_w')}} if info.get('absicht_w') is not None else None),
               'ist': None, 'geschrieben': None, 'wuerde_schreiben': None,
               'meldungen': [str(info.get(k))[:200] for k in ('absicht_g', 'sensor_g', 'absicht', 'zeile') if info.get(k)],
               'weg': info.get('weg'), 'absicht_w': info.get('absicht_w'), 'sensor_w': info.get('sensor_w'), 'gleich': info.get('gleich'),
               'steller': info.get('steller'), 'roh': info.get('roh'), 'kennlinie': info.get('kennlinie')}
        T._kanal(d, erg)
        return erg.get('kanal_fehler') or ''
    except Exception as e:
        return T.fehler_text(e)


# ---------------------------------------------------------------- Selbsttest
def _absicht(pfad, t, pct=80, status='OK', plan_status='OK', sw_status='OK', wort='frei', ohne_zeile=False, ohne_sw=False, ab=None, stand=None,
             fassung='ABSICHT_V1'):
    zeilen = [] if ohne_zeile else [{'ab': T.iso(ab or (t - _dt.timedelta(minutes=10))), 'bis': None, 'wort': wort, 'zusatz': {'ladeziel_pct': pct},
                                     'grund': 'x'}]
    sw = {} if ohne_sw else {'ladeziel': {'platz': 'hausakku', 'status': sw_status, 'zeilen': zeilen}}
    a = {'fassung': fassung, 'verteiler': 'VERTEILER_V129', 'stand': stand or T.iso(t - _dt.timedelta(minutes=4)), 'status': status,
         'plan_status': plan_status, 'stellwege': sw}
    with open(pfad, 'w', encoding='ascii') as f:
        json.dump(a, f, ensure_ascii=True, sort_keys=True)


SW_EIGEN = {'name': 'ladeziel', 'platz': 'hausakku', 'steller': 'eigen', 'normal': {'wort': 'unveraendert', 'zusatz': {}}, 'schutz': []}


def selbsttest():
    print('== SELBSTTEST %s ==' % FASSUNG)
    n = [0, 0]

    def ck(name, c):
        n[0 if c else 1] += 1
        print('  [%s] %s' % ('ok' if c else 'FEHL', name))

    td = tempfile.mkdtemp(prefix='treiber_ladeziel_st_')
    try:
        tz = _dt.timezone(_dt.timedelta(hours=1))
        t = _dt.datetime(2026, 11, 16, 10, 10, 5, tzinfo=tz)
        p = os.path.join(td, 'absicht.json')
        kl = {'deckel_kennlinie': {'100': 0.0, '70': 0.4, '80': 0.1, '90': 0.0}}
        w = lambda **k: wunsch_aus_absicht(t, p, gereicht=dict(SW_EIGEN, **k.pop('sw', {})), verteiler_attr=k.pop('attr', kl), **k)
        _absicht(p, t)
        r = w()
        ck('Absicht OK 80 -> 80, Grund genau die Form von z4_wunsch (%r)' % r[1], r[0] == 80 and r[1] == 'Verteiler: Ladeziel 80 - normal (Netz 48 h je Stufe 70:0.4 80:0.1 90:0.0 100:0.0 kWh)')
        r = w(attr=None)
        ck('Sensor unlesbar -> Stufe aus der Absicht, Kennlinie ? (%r)' % r[1], r[0] == 80 and r[1].endswith('je Stufe ? kWh)'))
        ck('Kennlinie kaputt -> ?', w(attr={'deckel_kennlinie': {'x': 1}})[1].endswith('je Stufe ? kWh)'))
        for v, soll in ((70, 70), ('90', 90), (100.0, 100), (' 80 ', 80), (75, None), (True, None), (False, None), (None, None), ('nan', None),
                        ('x', None), (1, None), ([80], None)):
            _absicht(p, t, pct=v)
            r = w()
            ck('ladeziel_pct %r -> %r (%s)' % (v, soll, r[1][:50]), r[0] == soll and (soll is not None or r[1].startswith('deckel_wunsch')))
        _absicht(p, t, pct=100)
        ck('100 -> Wort Netzbezug geplant', 'Netzbezug geplant' in w()[1])
        fall = (('alt 31 min', dict(stand=T.iso(t - _dt.timedelta(minutes=31))), 'Verteiler-Stand '),
                ('genau 30 min gilt', dict(stand=T.iso(t - _dt.timedelta(minutes=30))), None),
                ('Zukunft 6 min', dict(stand=T.iso(t + _dt.timedelta(minutes=6))), 'Verteiler-Stand '),
                ('Zukunft 5 min gilt', dict(stand=T.iso(t + _dt.timedelta(minutes=5)), ab=t - _dt.timedelta(minutes=1)), None),
                ('stand ohne Zone', dict(stand='2026-11-16T10:06:00'), 'Verteiler: stand unlesbar'),
                ('status FEHLER', dict(status='FEHLER: kein Plan -- x'), 'Verteiler meldet '),
                ('plan_status FEHLER', dict(plan_status='FEHLER: 3 Regelverletzungen'), 'Verteiler meldet '),
                ('Stellweg-Status AUSFALL', dict(sw_status='AUSFALL: Kennlinie'), 'Verteiler z4_status '),
                ('ohne Zeile', dict(ohne_zeile=True), 'deckel_wunsch '),
                ('ohne Stellweg', dict(ohne_sw=True), 'deckel_wunsch '),
                ('Zeile erst ab spaeter', dict(ab=t + _dt.timedelta(minutes=5)), 'deckel_wunsch '),
                ('Wort halten', dict(wort='halten'), 'deckel_wunsch '),
                ('Fassung ABSICHT_V2', dict(fassung='ABSICHT_V2'), 'Verteiler nicht lesbar: '))
        for name, kw, praefix in fall:
            _absicht(p, t, **kw)
            r = w()
            ck('%s -> %s (%s)' % (name, praefix or '80', r[1][:70]), (r[0] is None and r[1].startswith(praefix)) if praefix else r[0] == 80)
        os.remove(p)
        ck('Datei fehlt -> None, Verteiler nicht lesbar', w()[0] is None and w()[1].startswith('Verteiler nicht lesbar: keine Absicht'))
        open(p, 'w').write('{kaputt')
        ck('Datei kaputt -> None', w()[0] is None and w()[1].startswith('Verteiler nicht lesbar: '))
        _absicht(p, t)
        r = w(sw={'steller': 'niemand'})
        ck('Steller niemand -> None, Grund Steller (%s)' % r[1][:40], r[0] is None and r[1].startswith('Steller niemand') and r[2]['steller'] == 'niemand')
        r = w(sw={'steller': 'kaputt'})
        ck('Steller unbekannt -> None', r[0] is None and r[1].startswith('Steller '))
        r = wunsch_aus_absicht(t.replace(tzinfo=None), p, gereicht=SW_EIGEN)
        ck('jetzt ohne Zone -> None, wirft nicht (%s)' % r[1][:60], r[0] is None and r[1].startswith('Verteiler nicht lesbar: Absicht-Fehler'))
        r = wunsch_aus_absicht(t, p, gereicht=SW_EIGEN, stufen=(70, 80, 90, 100, 110))
        ck('stufen und kurz kommen vom Aufrufer', r[0] == 80 and wunsch_aus_absicht(t, p, gereicht=SW_EIGEN, kurz={80: 'Probe'})[1].startswith('Verteiler: Ladeziel 80 - Probe'))
        # Familien: jeder Grund ohne Wunsch beginnt mit einem DP_RUECKFALL-Praefix von werkzeug/eingang.py (oder 'Steller')
        dp = ('Verteiler: keine Attribute', 'Verteiler meldet ', 'Verteiler z4_status ', 'Verteiler: stand unlesbar', 'Verteiler-Stand ', 'deckel_wunsch ',
              'Verteiler nicht lesbar: ')
        g_all = [_grund_absicht(x) for x in ('keine Absicht (Datei fehlt)', 'Absicht ist kein Objekt', 'Absicht hat Fassung 1 statt ABSICHT_V1',
                                             'Absicht ohne echten Zeitstempel (x)', 'Absicht alt (40 min, Grenze 30)', 'Absicht-Zeitstempel 9 min in der Zukunft',
                                             'Absicht meldet FEHLER', 'Plan der Absicht meldet FEHLER', 'Absicht ohne stellwege')]
        g_all += [_grund_zeile(x, f) for x, f in (('Stellweg ladeziel fehlt in der Absicht', True), ('Stellweg ladeziel meldet X', False),
                                                  ('keine Zeile fuer jetzt (0 Zeilen)', False), ('Zeile unlesbar (x)', False))]
        ck('jeder Grund ohne Wunsch traegt ein DP_RUECKFALL-Praefix (%d)' % len(g_all), all(x.startswith(dp) for x in g_all))
        # quelle: Dreifach-Sperre
        _absicht(p, t, pct=90)
        sg = 'Verteiler: Ladeziel 90 - wenig Luft (Netz 48 h je Stufe 70:0.4 80:0.1 90:0.0 100:0.0 kWh)'
        q = quelle(t, True, 90, sg, kl, p, gereicht=SW_EIGEN)
        ck('scharf + eigen + gleich -> Absicht, OK (%s)' % q[2]['status'][:60], q[:2] == (90, sg) and q[2]['weg'] == 'absicht' and q[2]['status'].startswith('OK: Ladeziel 90') and q[2]['gleich'])
        q = quelle(t, True, None, 'Verteiler nicht lesbar: HTTP 404', None, p, gereicht=SW_EIGEN)
        ck('scharf, Sensor 404, Datei frisch -> 90 aus der Absicht mit Kennlinie ?', q[0] == 90 and q[1].endswith('? kWh)') and 'ANDERS' in q[2]['status'])
        q = quelle(t, False, 80, 'S', kl, p, gereicht=SW_EIGEN)
        ck('ohne Marker -> Sensor bleibt, SCHATTEN ANDERS (%s)' % q[2]['status'][:60], q[:2] == (80, 'S') and q[2]['status'].startswith('SCHATTEN: Absicht 90, Sensor 80, ANDERS (Marker fehlt)'))
        q = quelle(t, False, 90, sg, kl, p, gereicht=SW_EIGEN)
        ck('ohne Marker, gleiche Lage -> SCHATTEN gleich', q[:2] == (90, sg) and q[2]['status'] == 'SCHATTEN: Absicht 90, Sensor 90, gleich (Marker fehlt)')
        q = quelle(t, True, 90, sg, kl, p, gereicht=dict(SW_EIGEN, steller='niemand'))
        ck('scharf, Steller niemand -> Sensor, SCHATTEN (Steller niemand)', q[:2] == (90, sg) and q[2]['weg'] == 'sensor' and '(Steller niemand)' in q[2]['status'])
        _absicht(p, t, status='FEHLER: kein Plan -- x')
        q = quelle(t, True, 90, sg, kl, p, gereicht=SW_EIGEN)
        ck('scharf, Absicht FEHLER -> None, RUECKFALL (%s)' % q[2]['status'][:50], q[0] is None and q[1].startswith('Verteiler meldet ') and q[2]['status'].startswith('RUECKFALL: Verteiler meldet'))
        q = quelle(t, False, None, 'Verteiler meldet x', kl, p, gereicht=SW_EIGEN)
        ck('Schatten, beide ohne Wunsch -> gleich', q[2]['gleich'] and 'gleich' in q[2]['status'] and q[0] is None)
        # Kanal
        kd = os.path.join(td, 'treiber', 'ladeziel')
        _absicht(p, t, pct=90)
        q = quelle(t, False, 90, sg, kl, p, gereicht=SW_EIGEN)
        f = kanal_schreiben(q[2], kd)
        k = json.load(open(os.path.join(kd, 'kanal.json')))
        st_k = T.parse_iso(k['stand'])
        ck('Kanal: atomar geschrieben, Status SCHATTEN gleich, echter Zeitstempel, Feld sensor (%s)' % (f or 'ok'),
           not f and k['status'] == q[2]['status'] and abs((st_k - T.jetzt()).total_seconds()) < 60 and k['sensor']['state'] == k['status']
           and k['fassung'] == FASSUNG and sorted(os.listdir(kd)) == ['kanal.json'])
        f2 = kanal_schreiben({'status': 'OK: x'}, os.path.join(kd, 'kanal.json', 'x'))   # ein Ordner, der eine Datei ist (auch als root unschreibbar)
        ck('Kanal unschreibbar -> wirft nicht, Fehlertext (%s)' % f2[:40], bool(f2) and json.load(open(os.path.join(kd, 'kanal.json')))['status'] == q[2]['status'])
        ck('Kanal mit kaputtem info wirft nicht', isinstance(kanal_schreiben(None, kd), str))
        ck('Marker liegt unter ~/treiber/ladeziel/SCHARF_OK', marker_pfad().endswith(os.path.join('treiber', 'ladeziel', 'SCHARF_OK')))
    finally:
        shutil.rmtree(td, ignore_errors=True)
    print('SELBSTTEST %s %d ok / %d FEHL' % (FASSUNG, n[0], n[1]))
    return n[1] == 0


if __name__ == '__main__':
    if '--selbsttest' in sys.argv or '--selftest' in sys.argv:
        sys.exit(0 if selbsttest() else 1)
    print(__doc__)
