# -*- coding: ascii -*-
"""basis.treiber_hausakku -- TREIBER_HAUSAKKU_V1 (EW6, Auftrag BAU_2026-11-29_EW6, 18.11.2026, Buendel e0512b): der Hausakku-Wunsch aus der Absicht.

Der zweite Stellweg auf dem Rahmen basis.treiber (nach dem Ladeziel, TREIBER_LADEZIEL_V1). Der Schreiber bleibt byd_manager.py (v1.24
ABSICHT_HAUSAKKU_V1): er fragt hier nur nach der QUELLE der Attribute, aus denen er heute verteiler_wunsch und auto_deckel rechnet -- alles
danach (halten_entscheid, Drossel, entlade_kombi, netzladen_entscheid, totmann_min, fenster_bauen, tou_steht, Gen24) bleibt bei ihm.
Grundsatz: Quelle tauschen, Kette behalten.

attribute_aus_absicht(t, pfad=None) -> (va|None, grund): liest ueber basis.treiber.absicht_lesen (Fassung ABSICHT_V1, echter Zeitstempel,
  30 min frisch, hoechstens 5 min Zukunft, status UND plan_status ^OK), holt den Stellweg hausakku (fehlt er in einer guten Absicht: None,
  Grund 'fehlt: ...'), prueft den Stellweg-Status ^OK und jede Zeile (ab/bis lesbar mit Zone, bis = ab + 15 min, Wort = Wort-Regel
  basis.treiber.wort_regel_hausakku(zusatz), Zusaetze nur entladen_max_w/laden_max_w/ladeleistung_w und Zahl -- bool nie --, Grund mit
  laden und entladen, wahlweise netzladen) und den Stellweg-Zusatz (nur die sechs Auto-Felder, die Zahl-Felder Zahl oder None). Daraus
  genau die Attribut-Form von sensor.verteiler, die byd_manager.verteiler_wunsch und auto_deckel lesen -- die Umkehr von vt_08_absicht._ab_hausakku:
    version <- verteiler, status <- plan_status, stand <- stand, z4b_viertel_status <- Stellweg-Status,
    z4b_viertel je Zeile {t <- ab, drossel_w <- laden_max_w, grenze_w <- entladen_max_w, [netzladen_w <- ladeleistung_w], drossel_grund <-
    grund.laden, grenze_grund <- grund.entladen, [netzladen_grund <- grund.netzladen]} (die eckigen nur, wenn da),
    auto_frei (nur mit Auto-Feldern) {auto_frei_kwh <- auto_budget_kwh, auto_hart_pct, auto_fehler <- auto_status, stand <- auto_stand,
    soc_byd <- auto_soc_pct, auto_version} (je nur, wenn da).
  Wirft nie.
steller(anlage_mod=None, gereicht=None) -> (steller|None, grund): wer stellt hausakku (basis.treiber.stellweg_holen, STELLER_V1).
kanal_schreiben(info, ordner=None) -> '' | Fehlertext: Fehlerkanal <ordner>/kanal.json (Muster basis.treiber._kanal: atomar, echter
  Zeitstempel, Feld sensor, Minimalform bei Fehler). Wirft nie.
ab_hausakku_laden(root=None) -> _ab_hausakku der aktiven Verteiler-Fassung (per Syntaxbaum, ohne den Verteiler zu importieren) -- fuer
  Selbsttests und Gates.
Nur Standardbibliothek und basis.treiber.
Aufrufe: python3 -B ~/basis/treiber_hausakku.py --selbsttest   (ohne Netz, nur Temp-Ordner)
         python3 -B ~/basis/treiber_hausakku.py --probe        (lesend: die Absicht von jetzt und wer stellt; schreibt nie; rc 0, ausser
                                                                 das Modul selbst wirft)
Rueckweg: ein --zurueck e0512b (die Datei geht weg; byd_manager v1.23 kennt sie nicht).
"""
import ast
import copy
import datetime as _dt
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from basis import treiber as T   # noqa: E402

FASSUNG = 'TREIBER_HAUSAKKU_V1'
STELLWEG = 'hausakku'
VIERTEL = _dt.timedelta(minutes=15)
ZEILE_ZUSATZ = (('laden_max_w', 'drossel_w'), ('entladen_max_w', 'grenze_w'), ('ladeleistung_w', 'netzladen_w'))   # Absicht -> Attribut (vt_08 _ab_hausakku)
GRUND = (('laden', 'drossel_grund'), ('entladen', 'grenze_grund'), ('netzladen', 'netzladen_grund'))
AUTO_FELDER = (('auto_budget_kwh', 'auto_frei_kwh'), ('auto_hart_pct', 'auto_hart_pct'), ('auto_status', 'auto_fehler'), ('auto_stand', 'stand'),
               ('auto_soc_pct', 'soc_byd'), ('auto_version', 'auto_version'))   # Stellweg-Zusatz -> auto_frei (dieselbe Liste wie _ab_hausakku)
AUTO_ZAHL = ('auto_budget_kwh', 'auto_hart_pct', 'auto_soc_pct')


def ordner_std():
    return os.path.join(T.ordner_std(), STELLWEG)


def marker_pfad(ordner=None):
    return os.path.join(ordner or ordner_std(), T.MARKER)


def _zahl(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _zeile(z):
    """eine Zeile des Stellwegs -> (Eintrag von z4b_viertel, '') oder (None, grund)"""
    if not isinstance(z, dict):
        return None, 'kein Objekt'
    try:
        ab = T.parse_iso(z.get('ab'))
        bis = T.parse_iso(z.get('bis'))
    except Exception as e:
        return None, 'ab/bis unlesbar (%s)' % T.fehler_text(e, 80)
    if bis - ab != VIERTEL:
        return None, 'bis %s ist nicht ab %s + 15 min' % (str(z.get('bis'))[:30], str(z.get('ab'))[:30])
    zs = z.get('zusatz')
    if not isinstance(zs, dict):
        return None, 'zusatz kaputt (%s)' % type(zs).__name__
    unbek = sorted(str(k) for k in zs if k not in [a for a, _ in ZEILE_ZUSATZ])
    if unbek:
        return None, 'Zusatz unbekannt: %s' % ', '.join(unbek)[:80]
    for k, v in zs.items():
        if not _zahl(v):
            return None, 'Zusatz %s keine Zahl (%r)' % (k, v)
    soll = T.wort_regel_hausakku(zs)
    if z.get('wort') != soll:
        return None, 'Wort %r passt nicht zu den Zusaetzen (Wort-Regel: %s)' % (str(z.get('wort'))[:20], soll)
    g = z.get('grund')
    if not isinstance(g, dict) or 'laden' not in g or 'entladen' not in g:
        return None, 'Grund ohne laden/entladen (%s)' % type(g).__name__
    unbek = sorted(str(k) for k in g if k not in [a for a, _ in GRUND])
    if unbek:
        return None, 'Grund unbekannt: %s' % ', '.join(unbek)[:80]
    e = {'t': z['ab'], 'drossel_w': zs.get('laden_max_w'), 'grenze_w': zs.get('entladen_max_w'), 'drossel_grund': g['laden'], 'grenze_grund': g['entladen']}
    if 'ladeleistung_w' in zs:
        e['netzladen_w'] = zs['ladeleistung_w']
    if 'netzladen' in g:
        e['netzladen_grund'] = g['netzladen']
    return e, ''


def attribute_aus(a):
    """a = eine gute Absicht (absicht_lesen) -> (va|None, grund). Wirft nie."""
    try:
        sws = a.get('stellwege')
        if not isinstance(sws, dict):
            return None, 'Absicht ohne stellwege'
        if STELLWEG not in sws:
            return None, 'fehlt: Stellweg hausakku nicht in der Absicht (kein Ding an seinem Platz)'
        sw = sws[STELLWEG]
        if not isinstance(sw, dict):
            return None, 'Stellweg hausakku kaputt (kein Objekt)'
        if not T.ist_ok(sw.get('status')):
            return None, 'Stellweg hausakku meldet %s' % str(sw.get('status'))[:80]
        zeilen = sw.get('zeilen')
        if not isinstance(zeilen, list):
            return None, 'Stellweg hausakku ohne zeilen'
        L = []
        for i, z in enumerate(zeilen):
            e, g = _zeile(z)
            if e is None:
                return None, 'Zeile %d von %d: %s' % (i + 1, len(zeilen), g)
            L.append(e)
        va = {'version': a.get('verteiler'), 'status': a.get('plan_status'), 'stand': a.get('stand'), 'z4b_viertel_status': sw.get('status'),
              'z4b_viertel': L}
        if 'zusatz' in sw:
            zs = sw['zusatz']
            if not isinstance(zs, dict):
                return None, 'Stellweg-Zusatz kaputt (%s)' % type(zs).__name__
            unbek = sorted(str(k) for k in zs if k not in [n for n, _ in AUTO_FELDER])
            if unbek:
                return None, 'Stellweg-Zusatz unbekannt: %s' % ', '.join(unbek)[:80]
            for n in AUTO_ZAHL:
                if n in zs and zs[n] is not None and not _zahl(zs[n]):
                    return None, 'Stellweg-Zusatz %s keine Zahl (%r)' % (n, zs[n])
            af = dict((alt, zs[neu]) for neu, alt in AUTO_FELDER if neu in zs)
            if af:
                va['auto_frei'] = af
        return va, '%d Zeilen%s' % (len(L), ', Auto' if 'auto_frei' in va else '')
    except Exception as e:
        return None, 'Absicht-Fehler %s' % T.fehler_text(e, 100)


def attribute_aus_absicht(t, pfad=None):
    """-> (va|None, grund). t = jetzt mit Zeitzone. Wirft nie."""
    try:
        a, g = T.absicht_lesen(pfad or T.absicht_std(), t)
        if a is None:
            return None, g
        va, g2 = attribute_aus(a)
        if va is None:
            return None, g2
        return va, '%s, %s' % (g, g2)
    except Exception as e:
        return None, 'Absicht-Fehler %s' % T.fehler_text(e, 100)


def steller(anlage_mod=None, gereicht=None):
    """-> (steller|None, grund). Wirft nie."""
    try:
        sw, g = T.stellweg_holen(STELLWEG, gereicht=gereicht, anlage_mod=anlage_mod)
        return (sw['steller'] if sw else None), g
    except Exception as e:
        return None, 'Steller nicht lesbar: %s' % T.fehler_text(e, 100)


def kanal_schreiben(info, ordner=None):
    """Fehlerkanal <ordner>/kanal.json (Muster basis.treiber._kanal). Wirft nie; -> '' oder der Fehlertext."""
    try:
        d = ordner or ordner_std()
        st = str(info.get('status') or 'FEHLER: kein Status')
        erg = {'fassung': FASSUNG, 'stellweg': STELLWEG, 'treiber': 'byd_manager (Hausakku)',
               'betrieb': info.get('betrieb') or ('scharf' if st.startswith(('OK', 'RUECKFALL')) else 'schatten'),
               'stand': T.iso(T.jetzt()), 'status': st[:300], 'soll': None, 'ist': None, 'geschrieben': None, 'wuerde_schreiben': None,
               'meldungen': [str(info.get(k))[:200] for k in ('grund_a', 'grund_s', 'fehler') if info.get(k)],
               'weg': info.get('weg'), 'gleich': info.get('gleich'), 'marker': info.get('marker'), 'steller': info.get('steller')}
        T._kanal(d, erg)
        return erg.get('kanal_fehler') or ''
    except Exception as e:
        return T.fehler_text(e)


# ---------------------------------------------------------------- _ab_hausakku der aktiven Fassung (Selbsttest, Gates)
def ab_hausakku_laden(root=None):
    """-> die Funktion _ab_hausakku(E, out, a) aus <root>/verteiler_teile/<aktiv>/vt_08_absicht.py (aktiv = _VT_ORDNER in verteiler.py), mit
    _ab_plus15 daneben und iso aus vt_01_basis.py -- per Syntaxbaum, ohne den Verteiler zu importieren. Wirft, wenn etwas fehlt."""
    root = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    vt = ast.parse(open(os.path.join(root, 'verteiler.py'), encoding='utf-8').read())
    ordner = None
    for k in vt.body:
        if isinstance(k, ast.Assign) and any(isinstance(x, ast.Name) and x.id == '_VT_ORDNER' for x in k.targets):
            konst = [c.value for c in ast.walk(k.value) if isinstance(c, ast.Constant) and isinstance(c.value, str)]
            ordner = konst[-1] if konst else None
    if not ordner:
        raise ValueError('verteiler.py: _VT_ORDNER nicht gefunden')
    tdir = os.path.join(root, 'verteiler_teile', ordner)
    body = []
    for datei, namen in (('vt_01_basis.py', ('_fest', 'echt_plus', 'iso')), ('vt_08_absicht.py', ('_ab_plus15', '_ab_akku_kann', '_ab_hausakku'))):
        t = ast.parse(open(os.path.join(tdir, datei), encoding='utf-8').read())
        gef = [k for k in t.body if isinstance(k, ast.FunctionDef) and k.name in namen]
        if sorted(k.name for k in gef) != sorted(namen):
            raise ValueError('%s: %s nicht gefunden' % (datei, namen))
        body += gef
    ns = {'dt': _dt, 'TZ': __import__('zoneinfo').ZoneInfo('Europe/Berlin'), '_AB_KANN': False}   # AKKU_KANN_V1: der Steller im Selbsttest ist der eigene (alle Griffe)
    exec(compile(ast.Module(body=body, type_ignores=[]), os.path.join(tdir, 'vt_08_absicht.py'), 'exec'), ns)
    return ns['_ab_hausakku']


def absicht_aus_attr(va, ab_fn, **kw):
    """eine Absicht, wie absicht_bilden (vt_08) sie aus den Attributen va macht (nur der Stellweg hausakku): Kopf fassung ABSICHT_V1, verteiler =
    va.version, stand = va.stand, status OK, plan_status = va.status. kw: Felder des Kopfs ueberschreiben, ohne_sw, sw (Stellweg ersetzen)."""
    a = {'fassung': 'ABSICHT_V1', 'verteiler': va.get('version'), 'stand': va.get('stand'), 'status': 'OK', 'plan_status': va.get('status'),
         'stellwege': {STELLWEG: json.loads(json.dumps(ab_fn(None, None, va)))}}
    for k in ('fassung', 'verteiler', 'stand', 'status', 'plan_status'):
        if k in kw:
            a[k] = kw[k]
    if kw.get('ohne_sw'):
        a['stellwege'] = {}
    if 'sw' in kw:
        a['stellwege'][STELLWEG] = kw['sw']
    return a


# ---------------------------------------------------------------- Selbsttest
def _schreib(p, a):
    with open(p, 'w', encoding='ascii') as f:
        json.dump(a, f, ensure_ascii=True, sort_keys=True)


def _attr(t, zeilen, auto=None, **kw):
    tz = t.tzinfo
    jq = t.replace(minute=t.minute - t.minute % 15, second=0, microsecond=0)
    zv = []
    for i, x in enumerate(zeilen):
        e = {'t': (jq + VIERTEL * i).astimezone(tz).isoformat(timespec='minutes'), 'drossel_w': x[0], 'grenze_w': x[1], 'drossel_grund': 'Drossel %d' % i,
             'grenze_grund': 'Grenze %d' % i}
        if len(x) > 2 and x[2] is not None:
            e['netzladen_w'] = x[2]
        if len(x) > 3:
            e['netzladen_grund'] = x[3]
        zv.append(e)
    va = {'version': 'VERTEILER_V130', 'status': 'OK', 'stand': (t - _dt.timedelta(minutes=4)).isoformat(timespec='seconds'), 'z4b_viertel_status': 'OK',
          'z4b_viertel': zv}
    if auto is not None:
        va['auto_frei'] = auto
    va.update(kw)
    return va


SW_EIGEN = {'name': 'hausakku', 'platz': 'hausakku', 'steller': 'eigen', 'normal': {'wort': 'frei', 'zusatz': {}}, 'schutz': []}


def selbsttest():
    print('== SELBSTTEST %s ==' % FASSUNG)
    n = [0, 0]

    def ck(name, c):
        n[0 if c else 1] += 1
        print('  [%s] %s' % ('ok' if c else 'FEHL', name))

    td = tempfile.mkdtemp(prefix='treiber_hausakku_st_')
    try:
        try:
            ab = ab_hausakku_laden()
            ck('_ab_hausakku der aktiven Verteiler-Fassung geladen (Syntaxbaum)', callable(ab))
        except Exception as e:
            ck('_ab_hausakku der aktiven Verteiler-Fassung geladen: %s' % T.fehler_text(e, 100), False)
            return False
        tz = _dt.timezone(_dt.timedelta(hours=1))
        t = _dt.datetime(2026, 11, 18, 10, 10, 5, tzinfo=tz)
        p = os.path.join(td, 'absicht.json')
        AUTO6 = {'auto_version': 'AUTO_FREI_V1', 'auto_fehler': 'OK', 'auto_frei_kwh': 2.5, 'auto_hart_pct': 20.0,
                 'stand': (t - _dt.timedelta(minutes=2)).isoformat(timespec='seconds'), 'soc_byd': 46}
        # Rundreise: Attribute -> _ab_hausakku -> Absicht -> attribute_aus_absicht = Attribute (die Felder, die byd_manager liest)
        faelle = (
            ('frei', [(None, None)] * 4, None),
            ('halten (Grenze 0)', [(None, 0.0), (None, 0)], None),
            ('Drossel', [(1500.0, None), (0.0, None), (800, None)], None),
            ('Grenze > 0', [(None, 800.0), (1500.0, 600.0)], None),
            ('Netzladen-Folge (3 Viertel, dann frei)', [(None, None, 3000.0, 'billig'), (None, None, 3000.0, 'billig'), (None, None, 2900, 'billig'), (None, None)], None),
            ('Netzladen-Grund ohne Leistung', [(None, None, None, 'Grund ohne Leistung')], None),
            ('Auto laedt mit Budget (6 Felder)', [(None, 800.0)], AUTO6),
            ('Auto ohne auto_hart_pct, Budget None, FEHLER', [(None, None)], {'auto_version': 'AUTO_FREI_V1', 'auto_fehler': 'AUSNAHME x', 'auto_frei_kwh': None,
                                                                           'stand': t.isoformat(timespec='seconds'), 'soc_byd': None}),
            ('leere Liste', [], AUTO6),
        )
        for name, zl, auto in faelle:
            va = _attr(t, zl, auto)
            _schreib(p, absicht_aus_attr(va, ab))
            r, g = attribute_aus_absicht(t, p)
            ck('Rundreise %s -> gleich (%s)' % (name, g[:60]), r == va)
        va = _attr(t, [(None, None)], {})
        _schreib(p, absicht_aus_attr(va, ab))
        r, g = attribute_aus_absicht(t, p)
        ck('Rundreise auto_frei {} -> ohne auto_frei (auto_deckel liest beides als "ohne AUTO_FREI")', r is not None and 'auto_frei' not in r
           and dict(r, auto_frei={}) == va)
        va = _attr(t, [(None, None)], 'kein dict')
        _schreib(p, absicht_aus_attr(va, ab))
        r, g = attribute_aus_absicht(t, p)
        ck('Rundreise auto_frei kein dict -> ohne auto_frei (wie _ab_hausakku)', r is not None and 'auto_frei' not in r)
        va = _attr(t, [(None, None)], z4b_viertel=None)
        _schreib(p, absicht_aus_attr(va, ab))
        r, g = attribute_aus_absicht(t, p)
        ck('Rundreise z4b_viertel None -> leere Liste', r is not None and r['z4b_viertel'] == [])
        # Ablehnungen, je eine
        va0 = _attr(t, [(1500.0, 800.0), (None, 0.0)], AUTO6)
        a0 = absicht_aus_attr(va0, ab)
        sw0 = a0['stellwege'][STELLWEG]

        def sw_mit(**kw):
            s = copy.deepcopy(sw0)
            for k, v in kw.items():
                if k.startswith('z0_'):
                    s['zeilen'][0][k[3:]] = v
                elif k.startswith('zz_'):
                    s['zeilen'][0]['zusatz'][k[3:]] = v
                elif k.startswith('zg_'):
                    s['zeilen'][0]['grund'][k[3:]] = v
                elif k.startswith('sz_'):
                    s['zusatz'][k[3:]] = v
                else:
                    s[k] = v
            return s
        nein = (
            ('Absicht alt 31 min', dict(stand=(t - _dt.timedelta(minutes=31)).isoformat()), 'Absicht alt'),
            ('Zukunft 6 min', dict(stand=(t + _dt.timedelta(minutes=6)).isoformat()), 'in der Zukunft'),
            ('stand ohne Zone', dict(stand='2026-11-18T10:06:00'), 'ohne echten Zeitstempel'),
            ('Fassung ABSICHT_V2', dict(fassung='ABSICHT_V2'), 'Fassung'),
            ('status FEHLER', dict(status='FEHLER: kein Plan -- x'), 'Absicht meldet'),
            ('plan_status FEHLER', dict(plan_status='FEHLER: 3 Regelverletzungen'), 'Plan der Absicht meldet'),
            ('plan_status OKx (nicht ^OK\\b)', dict(plan_status='OKx'), 'Plan der Absicht meldet'),
            ('ohne Stellweg hausakku', dict(ohne_sw=True), 'fehlt'),
            ('Stellweg kein Objekt', dict(sw=['x']), 'kaputt'),
            ('Stellweg-Status AUSFALL', dict(sw=sw_mit(status='AUSFALL: byd_manager nicht lesbar')), 'meldet AUSFALL'),
            ('Stellweg-Status None', dict(sw=sw_mit(status='None')), 'meldet None'),
            ('zeilen kein list', dict(sw=sw_mit(zeilen={'a': 1})), 'ohne zeilen'),
            ('Zeile kein Objekt', dict(sw=sw_mit(zeilen=['x'])), 'kein Objekt'),
            ('ab unlesbar', dict(sw=sw_mit(z0_ab='kaputt')), 'ab/bis unlesbar'),
            ('ab ohne Zone', dict(sw=sw_mit(z0_ab='2026-11-18T10:00')), 'ab/bis unlesbar'),
            ('bis None', dict(sw=sw_mit(z0_bis=None)), 'ab/bis unlesbar'),
            ('bis = ab + 30 min', dict(sw=sw_mit(z0_bis=(t + _dt.timedelta(minutes=20)).isoformat(timespec='minutes'))), 'nicht ab'),
            ('Wort falsch (halten bei Drossel)', dict(sw=sw_mit(z0_wort='halten')), 'Wort '),
            ('Wort fehlt', dict(sw=sw_mit(z0_wort=None)), 'Wort '),
            ('Wort frei bei Grenze 0 (Regel: halten)', dict(sw=sw_mit(zz_entladen_max_w=0)), 'Wort '),
            ('zusatz kein dict', dict(sw=sw_mit(z0_zusatz=None)), 'zusatz kaputt'),
            ('Zusatz unbekannt', dict(sw=sw_mit(zz_entladeleistung_w=5)), 'Zusatz unbekannt'),
            ('Zusatz bool', dict(sw=sw_mit(zz_laden_max_w=True)), 'keine Zahl'),
            ('Zusatz Text', dict(sw=sw_mit(zz_laden_max_w='1500')), 'keine Zahl'),
            ('Zusatz None', dict(sw=sw_mit(zz_laden_max_w=None)), 'keine Zahl'),
            ('Grund kein dict', dict(sw=sw_mit(z0_grund='x')), 'Grund ohne'),
            ('Grund ohne entladen', dict(sw=dict(sw_mit(), zeilen=[dict(sw0['zeilen'][0], grund={'laden': 'x'})] + sw0['zeilen'][1:])), 'Grund ohne'),
            ('Grund unbekannt', dict(sw=sw_mit(zg_anders='x')), 'Grund unbekannt'),
            ('Stellweg-Zusatz kein dict', dict(sw=sw_mit(zusatz=[1])), 'Stellweg-Zusatz kaputt'),
            ('Stellweg-Zusatz unbekannt', dict(sw=sw_mit(sz_auto_knapp_um='x')), 'Stellweg-Zusatz unbekannt'),
            ('auto_budget_kwh bool', dict(sw=sw_mit(sz_auto_budget_kwh=False)), 'keine Zahl'),
            ('auto_soc_pct Text', dict(sw=sw_mit(sz_auto_soc_pct='46')), 'keine Zahl'),
        )
        for name, kw, wort in nein:
            _schreib(p, absicht_aus_attr(va0, ab, **kw))
            r, g = attribute_aus_absicht(t, p)
            ck('Ablehnung %s -> None (%s)' % (name, g[:70]), r is None and wort in g)
        for name, kw in (('genau 30 min alt gilt', dict(stand=(t - _dt.timedelta(minutes=30)).isoformat())),
                         ('5 min Zukunft gilt', dict(stand=(t + _dt.timedelta(minutes=5)).isoformat())),
                         ('Stellweg-Status OK mit Text gilt', dict(sw=sw_mit(status='OK: 96 Viertel'))),
                         ('Auto-Zahl None gilt', dict(sw=sw_mit(sz_auto_budget_kwh=None)))):
            _schreib(p, absicht_aus_attr(va0, ab, **kw))
            r, g = attribute_aus_absicht(t, p)
            ck('%s -> Attribute (%s)' % (name, g[:50]), r is not None)
        os.remove(p)
        r, g = attribute_aus_absicht(t, p)
        ck('Datei fehlt -> None (%s)' % g[:40], r is None and g.startswith('keine Absicht'))
        open(p, 'w').write('{kaputt')
        r, g = attribute_aus_absicht(t, p)
        ck('Datei kaputt -> None (%s)' % g[:40], r is None and g.startswith('keine Absicht'))
        _schreib(p, a0)
        r, g = attribute_aus_absicht(t.replace(tzinfo=None), p)
        ck('jetzt ohne Zone -> None, wirft nicht (%s)' % g[:50], r is None and g.startswith('Absicht-Fehler'))
        r, g = attribute_aus(None)
        ck('attribute_aus(None) wirft nicht', r is None and g.startswith('Absicht-Fehler'))
        # Steller
        ck('Steller eigen (gereicht)', steller(gereicht=SW_EIGEN)[0] == 'eigen')
        ck('Steller niemand (gereicht)', steller(gereicht=dict(SW_EIGEN, steller='niemand'))[0] == 'niemand')
        ck('Steller kaputt -> None', steller(gereicht=dict(SW_EIGEN, steller='kaputt'))[0] is None)
        ck('Steller: falscher Stellweg -> None', steller(gereicht=dict(SW_EIGEN, name='ladeziel'))[0] is None)

        class _Wirft:
            def stellweg(self, n):
                raise RuntimeError('gestellt')
        ck('Steller: Standort wirft -> None, wirft nicht', steller(anlage_mod=_Wirft())[0] is None)
        # Kanal
        kd = os.path.join(td, 'treiber', 'hausakku')
        f = kanal_schreiben({'status': 'SCHATTEN: Absicht x, Sensor x, gleich (Marker fehlt)', 'weg': 'sensor', 'gleich': True, 'grund_a': 'g'}, kd)
        k = json.load(open(os.path.join(kd, 'kanal.json')))
        st_k = T.parse_iso(k['stand'])
        ck('Kanal: atomar, Status, echter Zeitstempel, Feld sensor, betrieb schatten (%s)' % (f or 'ok'),
           not f and k['status'].startswith('SCHATTEN: ') and abs((st_k - T.jetzt()).total_seconds()) < 60 and k['sensor']['state'] == k['status']
           and k['fassung'] == FASSUNG and k['betrieb'] == 'schatten' and sorted(os.listdir(kd)) == ['kanal.json'])
        f2 = kanal_schreiben({'status': 'OK: x'}, os.path.join(kd, 'kanal.json', 'x'))
        ck('Kanal unschreibbar -> wirft nicht, Fehlertext (%s)' % f2[:40], bool(f2) and json.load(open(os.path.join(kd, 'kanal.json')))['status'] == k['status'])
        ck('Kanal mit kaputtem info wirft nicht', isinstance(kanal_schreiben(None, kd), str))
        ck('Marker liegt unter ~/treiber/hausakku/SCHARF_OK', marker_pfad().endswith(os.path.join('treiber', 'hausakku', 'SCHARF_OK')))
        ck('ASCII: diese Datei', open(os.path.abspath(__file__), 'rb').read().isascii())
    finally:
        shutil.rmtree(td, ignore_errors=True)
    print('SELBSTTEST %s %d ok / %d FEHL' % (FASSUNG, n[0], n[1]))
    return n[1] == 0


def probe():
    """lesend: die Absicht von jetzt und wer stellt. Schreibt nie."""
    t = T.jetzt()
    va, g = attribute_aus_absicht(t)
    sw, sg = steller()
    mk = os.path.exists(marker_pfad())
    print('PROBE %s: Absicht %s (%s) . Steller %s . Marker %s' % (FASSUNG, 'lesbar' if va is not None else 'nicht lesbar', g[:160], sw, 'da' if mk else 'fehlt'))
    return 0


if __name__ == '__main__':
    if '--selbsttest' in sys.argv or '--selftest' in sys.argv:
        sys.exit(0 if selbsttest() else 1)
    if '--probe' in sys.argv:
        sys.exit(probe())
    print(__doc__)
