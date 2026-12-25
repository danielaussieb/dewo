# -*- coding: ascii -*-
"""basis.treiber_d2 -- TREIBER_D2_V1 (EW7, Auftrag BAU_2026-11-30_EW6_SCHARF_EW7, 20.11.2026, Buendel e0612a): die Delta 2 (Zusatzakku) aus der Absicht.

Der dritte Stellweg auf dem Rahmen basis.treiber (nach Ladeziel und Hausakku). Der Schreiber bleibt ecoflow_ost_manager.py (v3.17
ABSICHT_D2_V1): er fragt hier nur nach der QUELLE der Attribute, die er heute aus sensor.verteiler liest (15-min-Lauf: waehle,
ladegrenze_aus_verteiler, leistung_soll; Minuten-Lauf: live_entscheid) -- alles danach bleibt bei ihm. Grundsatz: Quelle tauschen,
Kette behalten.

attribute_aus_absicht(t, pfad=None) -> (attrs|None, grund): liest ueber basis.treiber.absicht_lesen (Fassung ABSICHT_V1, echter Zeitstempel,
  30 min frisch, hoechstens 5 min Zukunft, status UND plan_status ^OK), holt den Stellweg d2 (fehlt er in einer guten Absicht: None, Grund
  'fehlt: ...'), prueft den Stellweg-Status ^OK, hoechstens 2 Zeilen, je Zeile ab/bis lesbar mit Zone, bis = ab + 15 min, Wort frei|halten,
  Zeilen-Zusatz nur entladeleistung_w (Zahl, bool nie), Grund Text oder None, und den Stellweg-Zusatz (nur ladeziel_pct, budget_kwh,
  frei_kwh, untergrenze_pct, viertel). Daraus genau die Attribut-Form von sensor.verteiler, die der EcoFlow liest -- die Umkehr von
  vt_08_absicht._ab_d2 (wie ein/claude/absicht_rueck.rueck, Teil d2):
    stand <- stand, status <- plan_status, delta2_status <- Status des Stellwegs,
    delta2 (nur mit Zeilen, sonst None) {auftrag <- Wort Zeile 0 (frei: supply, halten: storage), leistung_w <- entladeleistung_w Zeile 0,
      [naechstes <- Zeile 1: {t <- ab, auftrag, leistung_w (nur supply)}], ladegrenze <- ladeziel_pct, plan_kwh <- budget_kwh, frei_kwh,
      untergrenze <- untergrenze_pct, viertel (je nur, wenn da)},
    grund {delta2 <- Grund Zeile 0} (nur mit Zeilen; der EcoFlow schreibt ihn in log.csv),
    auto_frei {auto_hart_pct} aus dem Zusatz des Stellwegs hausakku, wenn dort vorhanden -- unabhaengig vom Status des Stellwegs hausakku,
      so wie sensor.verteiler ihn heute traegt; sonst kein Schluessel.
  Wirft nie.
steller(anlage_mod=None, gereicht=None) -> (steller|None, grund): wer stellt d2 (basis.treiber.stellweg_holen, STELLER_V1).
kanal_schreiben(info, ordner=None) -> '' | Fehlertext: Fehlerkanal <ordner>/kanal.json (~/treiber/d2/kanal.json; Muster basis.treiber._kanal:
  atomar, echter Zeitstempel, Feld sensor, Minimalform bei Fehler). Wirft nie.
marker_pfad() -> ~/treiber/d2/SCHARF_OK.
ab_d2_laden(root=None) -> (_ab_d2, _ab_hausakku) der aktiven Verteiler-Fassung (per Syntaxbaum, ohne den Verteiler zu importieren) -- fuer
  Selbsttests und Gates; absicht_aus_attr(a, ab, q0, **kw) baut daraus eine Absicht wie vt_08 absicht_bilden.
Nur Standardbibliothek und basis.treiber.
Aufrufe: python3 -B ~/basis/treiber_d2.py --selbsttest   (ohne Netz, nur Temp-Ordner)
         python3 -B ~/basis/treiber_d2.py --probe        (lesend: die Absicht von jetzt, wer stellt, Marker; schreibt nie; rc 0, ausser das
                                                          Modul selbst wirft)
Rueckweg: ein --zurueck e0612a (die Datei geht weg; ecoflow_ost_manager v3.16 kennt sie nicht).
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

FASSUNG = 'TREIBER_D2_V1'
STELLWEG = 'd2'
VIERTEL = _dt.timedelta(minutes=15)
WORT = {'frei': 'supply', 'halten': 'storage'}   # vt_08 _ab_d2_zeile: supply -> frei, storage -> halten
ZEILE_ZUSATZ = ('entladeleistung_w',)
SW_ZUSATZ = (('ladeziel_pct', 'ladegrenze'), ('budget_kwh', 'plan_kwh'), ('frei_kwh', 'frei_kwh'), ('untergrenze_pct', 'untergrenze'), ('viertel', 'viertel'))   # Absicht -> delta2
MAX_ZEILEN = 2


def ordner_std():
    return os.path.join(T.ordner_std(), STELLWEG)


def marker_pfad(ordner=None):
    return os.path.join(ordner or ordner_std(), T.MARKER)


def _zahl(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _zeile(z):
    """eine Zeile des Stellwegs -> ((auftrag, leistung_w, ab, grund), '') oder (None, grund)"""
    if not isinstance(z, dict):
        return None, 'kein Objekt'
    try:
        ab = T.parse_iso(z.get('ab'))
        bis = T.parse_iso(z.get('bis'))
    except Exception as e:
        return None, 'ab/bis unlesbar (%s)' % T.fehler_text(e, 80)
    if bis - ab != VIERTEL:
        return None, 'bis %s ist nicht ab %s + 15 min' % (str(z.get('bis'))[:30], str(z.get('ab'))[:30])
    if z.get('wort') not in WORT:
        return None, 'Wort %r ist nicht frei|halten' % (str(z.get('wort'))[:20],)
    zs = z.get('zusatz')
    if not isinstance(zs, dict):
        return None, 'zusatz kaputt (%s)' % type(zs).__name__
    unbek = sorted(str(k) for k in zs if k not in ZEILE_ZUSATZ)
    if unbek:
        return None, 'Zusatz unbekannt: %s' % ', '.join(unbek)[:80]
    for k, v in zs.items():
        if not _zahl(v):
            return None, 'Zusatz %s keine Zahl (%r)' % (k, v)
    g = z.get('grund')
    if g is not None and not isinstance(g, str):
        return None, 'Grund kein Text (%s)' % type(g).__name__
    return (WORT[z['wort']], zs.get('entladeleistung_w'), z['ab'], g), ''


def auto_hart(a):
    """-> {'auto_hart_pct': x} aus dem Zusatz des Stellwegs hausakku (wenn dort vorhanden), sonst None. Unabhaengig vom Status des Stellwegs
    hausakku -- so traegt sensor.verteiler auto_frei heute (der EcoFlow liest nur auto_hart_pct). Wirft nie."""
    try:
        hs = (a.get('stellwege') or {}).get('hausakku')
        zs = hs.get('zusatz') if isinstance(hs, dict) else None
        if isinstance(zs, dict) and 'auto_hart_pct' in zs:
            return {'auto_hart_pct': zs['auto_hart_pct']}
    except Exception:
        pass
    return None


def attribute_aus(a):
    """a = eine gute Absicht (absicht_lesen) -> (attrs|None, grund). Wirft nie."""
    try:
        sws = a.get('stellwege')
        if not isinstance(sws, dict):
            return None, 'Absicht ohne stellwege'
        if STELLWEG not in sws:
            return None, 'fehlt: Stellweg d2 nicht in der Absicht (kein Ding an seinem Platz)'
        sw = sws[STELLWEG]
        if not isinstance(sw, dict):
            return None, 'Stellweg d2 kaputt (kein Objekt)'
        if not T.ist_ok(sw.get('status')):
            return None, 'Stellweg d2 meldet %s' % str(sw.get('status'))[:80]
        zeilen = sw.get('zeilen')
        if not isinstance(zeilen, list):
            return None, 'Stellweg d2 ohne zeilen'
        if len(zeilen) > MAX_ZEILEN:
            return None, 'Stellweg d2 mit %d Zeilen (hoechstens %d)' % (len(zeilen), MAX_ZEILEN)
        L = []
        for i, z in enumerate(zeilen):
            e, g = _zeile(z)
            if e is None:
                return None, 'Zeile %d von %d: %s' % (i + 1, len(zeilen), g)
            L.append(e)
        zs = sw.get('zusatz', {})
        if not isinstance(zs, dict):
            return None, 'Stellweg-Zusatz kaputt (%s)' % type(zs).__name__
        unbek = sorted(str(k) for k in zs if k not in [n for n, _ in SW_ZUSATZ])
        if unbek:
            return None, 'Stellweg-Zusatz unbekannt: %s' % ', '.join(unbek)[:80]
        attrs = {'stand': a.get('stand'), 'status': a.get('plan_status'), 'delta2_status': sw.get('status'), 'delta2': None}
        if L:
            auf, lw, _ab0, g0 = L[0]
            d = {'auftrag': auf, 'leistung_w': lw}
            if len(L) > 1:
                auf1, lw1, ab1, _g1 = L[1]
                d['naechstes'] = {'t': ab1, 'auftrag': 'supply', 'leistung_w': lw1} if auf1 == 'supply' else {'t': ab1, 'auftrag': 'storage'}
            for neu, alt in SW_ZUSATZ:
                if neu in zs:
                    d[alt] = zs[neu]
            attrs['delta2'] = d
            attrs['grund'] = {'delta2': g0}
        ah = auto_hart(a)
        if ah is not None:
            attrs['auto_frei'] = ah
        return attrs, '%d Zeilen%s' % (len(L), ', auto_hart_pct' if ah is not None else '')
    except Exception as e:
        return None, 'Absicht-Fehler %s' % T.fehler_text(e, 100)


def attribute_aus_absicht(t, pfad=None):
    """-> (attrs|None, grund). t = jetzt mit Zeitzone. Wirft nie."""
    try:
        a, g = T.absicht_lesen(pfad or T.absicht_std(), t)
        if a is None:
            return None, g
        at, g2 = attribute_aus(a)
        if at is None:
            return None, g2
        return at, '%s, %s' % (g, g2)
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
        erg = {'fassung': FASSUNG, 'stellweg': STELLWEG, 'treiber': 'ecoflow_ost_manager (Delta 2)',
               'betrieb': info.get('betrieb') or ('scharf' if st.startswith(('OK', 'RUECKFALL')) else 'schatten'),
               'stand': T.iso(T.jetzt()), 'status': st[:300], 'soll': None, 'ist': None, 'geschrieben': None, 'wuerde_schreiben': None,
               'meldungen': [str(info.get(k))[:200] for k in ('grund_a', 'grund_s', 'fehler') if info.get(k)],
               'weg': info.get('weg'), 'gleich': info.get('gleich'), 'marker': info.get('marker'), 'steller': info.get('steller')}
        T._kanal(d, erg)
        return erg.get('kanal_fehler') or ''
    except Exception as e:
        return T.fehler_text(e)


# ---------------------------------------------------------------- _ab_d2 der aktiven Fassung (Selbsttest, Gates)
def ab_d2_laden(root=None):
    """-> (_ab_d2, _ab_hausakku) aus <root>/verteiler_teile/<aktiv>/vt_08_absicht.py (aktiv = _VT_ORDNER in verteiler.py), mit _ab_d2_zeile,
    _ab_plus15 und iso aus vt_01_basis.py -- per Syntaxbaum, ohne den Verteiler zu importieren. Wirft, wenn etwas fehlt."""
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
    for datei, namen in (('vt_01_basis.py', ('_fest', 'echt_plus', 'iso')), ('vt_08_absicht.py', ('_ab_plus15', '_ab_akku_kann', '_ab_hausakku', '_ab_d2_zeile', '_ab_d2'))):
        t = ast.parse(open(os.path.join(tdir, datei), encoding='utf-8').read())
        gef = [k for k in t.body if isinstance(k, ast.FunctionDef) and k.name in namen]
        if sorted(k.name for k in gef) != sorted(namen):
            raise ValueError('%s: %s nicht gefunden' % (datei, namen))
        body += gef
    ns = {'dt': _dt, 'TZ': __import__('zoneinfo').ZoneInfo('Europe/Berlin'), '_AB_KANN': False}   # AKKU_KANN_V1: der Steller im Selbsttest ist der eigene (alle Griffe)
    exec(compile(ast.Module(body=body, type_ignores=[]), os.path.join(tdir, 'vt_08_absicht.py'), 'exec'), ns)
    return ns['_ab_d2'], ns['_ab_hausakku']


def absicht_aus_attr(a, ab, q0, **kw):
    """eine Absicht, wie absicht_bilden (vt_08) sie aus den Attributen a macht: Kopf fassung ABSICHT_V1, verteiler V130, stand = a.stand, status OK,
    plan_status = a.status; Stellweg d2 = _ab_d2(a) mit q0 als laufendem Viertel, Stellweg hausakku = _ab_hausakku (ohne Viertel, nur auto_frei).
    ab = (_ab_d2, _ab_hausakku). kw: Felder des Kopfs ueberschreiben, ohne_sw (ohne Stellweg d2), sw (Stellweg d2 ersetzen), ohne_ha."""
    a_d2, a_ha = ab
    sw = {STELLWEG: json.loads(json.dumps(a_d2(None, {'q': [q0]}, a)))}
    if not kw.get('ohne_ha'):
        sw['hausakku'] = json.loads(json.dumps(a_ha(None, None, {'z4b_viertel_status': 'OK', 'z4b_viertel': [], 'auto_frei': a.get('auto_frei')})))
    r = {'fassung': 'ABSICHT_V1', 'verteiler': 'VERTEILER_V130', 'stand': a.get('stand'), 'status': 'OK', 'plan_status': a.get('status'), 'stellwege': sw}
    for k in ('fassung', 'verteiler', 'stand', 'status', 'plan_status'):
        if k in kw:
            r[k] = kw[k]
    if kw.get('ohne_sw'):
        del r['stellwege'][STELLWEG]
    if 'sw' in kw:
        r['stellwege'][STELLWEG] = kw['sw']
    return r


def auszug(a):
    """die Felder von sensor.verteiler, die der EcoFlow liest, in der Form der Umkehr (Selbsttest, Gates)"""
    d = a.get('delta2')
    r = {'stand': a.get('stand'), 'status': a.get('status'), 'delta2_status': str(a.get('delta2_status')), 'delta2': None}
    if isinstance(d, dict):
        x = {'auftrag': d.get('auftrag'), 'leistung_w': d.get('leistung_w')}
        n_ = d.get('naechstes')
        if isinstance(n_, dict):
            x['naechstes'] = {'t': n_.get('t'), 'auftrag': 'supply', 'leistung_w': n_.get('leistung_w')} if n_.get('auftrag') == 'supply' else {'t': n_.get('t'), 'auftrag': 'storage'}
        for _n, k in SW_ZUSATZ:
            if k in d:
                x[k] = d[k]
        r['delta2'] = x
        r['grund'] = {'delta2': (a.get('grund') or {}).get('delta2')}
    af = a.get('auto_frei')
    if isinstance(af, dict) and 'auto_hart_pct' in af:
        r['auto_frei'] = {'auto_hart_pct': af['auto_hart_pct']}
    return r


# ---------------------------------------------------------------- Selbsttest
def _schreib(p, a):
    with open(p, 'w', encoding='ascii') as f:
        json.dump(a, f, ensure_ascii=True, sort_keys=True)


SW_EIGEN = {'name': 'd2', 'platz': 'zusatzakku', 'steller': 'eigen', 'normal': {'wort': 'halten', 'zusatz': {'entladeleistung_w': 800}}, 'schutz': []}


def selbsttest():
    print('== SELBSTTEST %s ==' % FASSUNG)
    n = [0, 0]

    def ck(name, c):
        n[0 if c else 1] += 1
        print('  [%s] %s' % ('ok' if c else 'FEHL', name))

    td = tempfile.mkdtemp(prefix='treiber_d2_st_')
    try:
        try:
            ab = ab_d2_laden()
            ck('_ab_d2 und _ab_hausakku der aktiven Verteiler-Fassung geladen (Syntaxbaum)', callable(ab[0]) and callable(ab[1]))
        except Exception as e:
            ck('_ab_d2 der aktiven Verteiler-Fassung geladen: %s' % T.fehler_text(e, 100), False)
            return False
        tz = _dt.timezone(_dt.timedelta(hours=1))
        t = _dt.datetime(2026, 11, 20, 10, 10, 5, tzinfo=tz)
        q0 = t.replace(minute=t.minute - t.minute % 15, second=0, microsecond=0)
        q1 = (q0 + VIERTEL).isoformat(timespec='minutes')
        p = os.path.join(td, 'absicht.json')

        def attr(d2, **kw):
            a = {'stand': (t - _dt.timedelta(minutes=4)).isoformat(timespec='minutes'), 'status': 'OK ' + chr(183) + ' Prognose fortgeschrieben', 'delta2_status': 'OK',
                 'delta2': d2, 'grund': {'delta2': 'Plan: liefern 10:00-10:30', 'waerme': 'x'}, 'auto_frei': {'auto_hart_pct': 20.0, 'auto_w': 0}}
            a.update(kw)
            return a
        D_L = {'auftrag': 'supply', 'leistung_w': 600.0, 'naechstes': {'t': q1, 'auftrag': 'supply', 'leistung_w': 500.0}, 'ladegrenze': 100, 'plan_kwh': 0.2,
               'frei_kwh': 0.6, 'untergrenze': 30.0, 'viertel': [q1], 'standby_kwh': 0.01}
        faelle = (
            ('liefert (Leistung 600, naechstes liefert 500)', attr(D_L)),
            ('speichert (naechstes speichert)', attr(dict(D_L, auftrag='storage', naechstes={'t': q1, 'auftrag': 'storage'}))),
            ('naechstes liefert', attr(dict(D_L, auftrag='storage', naechstes={'t': q1, 'auftrag': 'supply', 'leistung_w': 300.0}))),
            ('naechstes speichert', attr(dict(D_L, naechstes={'t': q1, 'auftrag': 'storage', 'leistung_w': 600.0}))),
            ('Leistung None, naechstes ohne Leistung', attr(dict(D_L, leistung_w=None, naechstes={'t': q1, 'auftrag': 'supply', 'leistung_w': None}))),
            ('Leistung 800', attr(dict(D_L, leistung_w=800.0))),
            ('Ladegrenze 70', attr(dict(D_L, ladegrenze=70))),
            ('Ladegrenze 100.0', attr(dict(D_L, ladegrenze=100.0))),
            ('Untergrenze 0', attr(dict(D_L, untergrenze=0))),
            ('ohne naechstes, ohne plan_kwh', attr(dict((k, v) for k, v in D_L.items() if k not in ('naechstes', 'plan_kwh')))),
            ('auto_hart_pct 5.0', attr(D_L, auto_frei={'auto_hart_pct': 5.0})),
            ('ohne auto_frei', attr(D_L, auto_frei=None)),
            ('auto_frei ohne auto_hart_pct', attr(D_L, auto_frei={'auto_w': 0})),
            ('delta2 None (leere Liste)', attr(None, delta2_status='AUS: kein Zusatzakku')),
        )
        for name, a in faelle:
            _schreib(p, absicht_aus_attr(a, ab, q0))
            r, g = attribute_aus_absicht(t, p)
            if a['delta2'] is None:   # ohne Zeilen: der Status des Stellwegs ist hier nicht OK -> None (wie der Sensor: delta2_status AUS)
                ck('Rundreise %s -> None (%s)' % (name, g[:60]), r is None and 'Stellweg d2 meldet AUS' in g)
                aa = absicht_aus_attr(a, ab, q0); aa['stellwege'][STELLWEG]['status'] = 'OK'; _schreib(p, aa)
                r, g = attribute_aus_absicht(t, p)
                ck('Rundreise %s mit Status OK -> delta2 None, ohne grund (%s)' % (name, g[:40]), r is not None and r['delta2'] is None and 'grund' not in r)
                continue
            ck('Rundreise %s -> = Auszug der Attribute (%s)' % (name, g[:60]), r == auszug(a))
        r, g = attribute_aus_absicht(t, p)
        a = attr(D_L)
        _schreib(p, absicht_aus_attr(a, ab, q0))
        r, g = attribute_aus_absicht(t, p)
        ck('Rundreise: Leistung 600, naechstes {t, supply, 500}, Ladegrenze 100, Untergrenze 30, auto_hart_pct 20, grund.delta2',
           r['delta2']['leistung_w'] == 600.0 and r['delta2']['naechstes'] == {'t': q1, 'auftrag': 'supply', 'leistung_w': 500.0} and r['delta2']['ladegrenze'] == 100
           and r['delta2']['untergrenze'] == 30.0 and r['auto_frei'] == {'auto_hart_pct': 20.0} and r['grund'] == {'delta2': 'Plan: liefern 10:00-10:30'})
        aa = absicht_aus_attr(a, ab, q0); aa['stellwege']['hausakku']['status'] = 'AUSFALL: byd_manager nicht lesbar'; _schreib(p, aa)
        r, g = attribute_aus_absicht(t, p)
        ck('auto_hart_pct auch bei Stellweg-Status hausakku AUSFALL (wie sensor.verteiler)', r is not None and r['auto_frei'] == {'auto_hart_pct': 20.0})
        _schreib(p, absicht_aus_attr(a, ab, q0, ohne_ha=True))
        r, g = attribute_aus_absicht(t, p)
        ck('ohne Stellweg hausakku -> kein auto_frei (der EcoFlow nimmt 5 %)', r is not None and 'auto_frei' not in r)
        # Ablehnungen, je eine
        a0 = absicht_aus_attr(a, ab, q0)
        sw0 = a0['stellwege'][STELLWEG]

        def sw_mit(**kw):
            s = copy.deepcopy(sw0)
            for k, v in kw.items():
                if k.startswith('z0_'):
                    s['zeilen'][0][k[3:]] = v
                elif k.startswith('z1_'):
                    s['zeilen'][1][k[3:]] = v
                elif k.startswith('zz_'):
                    s['zeilen'][0]['zusatz'][k[3:]] = v
                elif k.startswith('sz_'):
                    s['zusatz'][k[3:]] = v
                else:
                    s[k] = v
            return s
        nein = (
            ('Absicht alt 31 min', dict(stand=(t - _dt.timedelta(minutes=31)).isoformat()), 'Absicht alt'),
            ('Zukunft 6 min', dict(stand=(t + _dt.timedelta(minutes=6)).isoformat()), 'in der Zukunft'),
            ('stand ohne Zone', dict(stand='2026-11-20T10:06:00'), 'ohne echten Zeitstempel'),
            ('Fassung ABSICHT_V2', dict(fassung='ABSICHT_V2'), 'Fassung'),
            ('status FEHLER', dict(status='FEHLER: Plan nicht OK'), 'Absicht meldet'),
            ('plan_status FEHLER', dict(plan_status='FEHLER: 3 Regelverletzungen'), 'Plan der Absicht meldet'),
            ('plan_status OKx (nicht ^OK\\b)', dict(plan_status='OKx'), 'Plan der Absicht meldet'),
            ('ohne Stellweg d2', dict(ohne_sw=True), 'fehlt: Stellweg d2'),
            ('Stellweg kein Objekt', dict(sw=['x']), 'kaputt'),
            ('Stellweg-Status AUSFALL', dict(sw=sw_mit(status='AUSFALL: Delta 2 nicht lesbar')), 'meldet AUSFALL'),
            ('Stellweg-Status None', dict(sw=sw_mit(status='None')), 'meldet None'),
            ('zeilen kein list', dict(sw=sw_mit(zeilen={'a': 1})), 'ohne zeilen'),
            ('3 Zeilen', dict(sw=sw_mit(zeilen=sw0['zeilen'] + [sw0['zeilen'][1]])), 'mit 3 Zeilen'),
            ('Zeile kein Objekt', dict(sw=sw_mit(zeilen=['x'])), 'kein Objekt'),
            ('ab unlesbar', dict(sw=sw_mit(z0_ab='kaputt')), 'ab/bis unlesbar'),
            ('ab ohne Zone', dict(sw=sw_mit(z0_ab='2026-11-20T10:00')), 'ab/bis unlesbar'),
            ('bis None', dict(sw=sw_mit(z0_bis=None)), 'ab/bis unlesbar'),
            ('bis = ab + 20 min', dict(sw=sw_mit(z0_bis=(q0 + _dt.timedelta(minutes=20)).isoformat(timespec='minutes'))), 'nicht ab'),
            ('naechstes ohne t (bis None)', dict(sw=sw_mit(z1_ab=None, z1_bis=None)), 'Zeile 2 von 2: ab/bis unlesbar'),
            ('Wort laden', dict(sw=sw_mit(z0_wort='laden')), 'Wort '),
            ('Wort fehlt', dict(sw=sw_mit(z0_wort=None)), 'Wort '),
            ('Wort falsch in Zeile 2', dict(sw=sw_mit(z1_wort='nicht_laden')), 'Zeile 2 von 2: Wort'),
            ('zusatz kein dict', dict(sw=sw_mit(z0_zusatz=None)), 'zusatz kaputt'),
            ('Zusatz unbekannt', dict(sw=sw_mit(zz_entladen_max_w=5)), 'Zusatz unbekannt'),
            ('Zusatz bool', dict(sw=sw_mit(zz_entladeleistung_w=True)), 'keine Zahl'),
            ('Zusatz Text', dict(sw=sw_mit(zz_entladeleistung_w='600')), 'keine Zahl'),
            ('Zusatz None', dict(sw=sw_mit(zz_entladeleistung_w=None)), 'keine Zahl'),
            ('Grund kein Text', dict(sw=sw_mit(z0_grund={'laden': 'x'})), 'Grund kein Text'),
            ('Stellweg-Zusatz kein dict', dict(sw=sw_mit(zusatz=[1])), 'Stellweg-Zusatz kaputt'),
            ('Stellweg-Zusatz unbekannt', dict(sw=sw_mit(sz_standby_kwh=0.01)), 'Stellweg-Zusatz unbekannt'),
        )
        for name, kw, wort in nein:
            _schreib(p, absicht_aus_attr(a, ab, q0, **kw))
            r, g = attribute_aus_absicht(t, p)
            ck('Ablehnung %s -> None (%s)' % (name, g[:70]), r is None and wort in g)
        for name, kw in (('genau 30 min alt gilt', dict(stand=(t - _dt.timedelta(minutes=30)).isoformat())),
                         ('5 min Zukunft gilt', dict(stand=(t + _dt.timedelta(minutes=5)).isoformat())),
                         ('Stellweg-Status OK mit Text gilt', dict(sw=sw_mit(status='OK: 2 Viertel'))),
                         ('Zusatz ganze Zahl gilt', dict(sw=sw_mit(zz_entladeleistung_w=600))),
                         ('ohne Stellweg-Zusatz gilt (delta2 ohne Felder)', dict(sw=dict((k, v) for k, v in sw0.items() if k != 'zusatz')))):
            _schreib(p, absicht_aus_attr(a, ab, q0, **kw))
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
        ck('Steller ha_profil (gereicht)', steller(gereicht=dict(SW_EIGEN, steller='ha_profil'))[0] == 'ha_profil')
        ck('Steller kaputt -> None', steller(gereicht=dict(SW_EIGEN, steller='kaputt'))[0] is None)
        ck('Steller: falscher Stellweg -> None', steller(gereicht=dict(SW_EIGEN, name='hausakku'))[0] is None)

        class _Wirft:
            def stellweg(self, n):
                raise RuntimeError('gestellt')
        ck('Steller: Standort wirft -> None, wirft nicht', steller(anlage_mod=_Wirft())[0] is None)
        # Kanal
        kd = os.path.join(td, 'treiber', 'd2')
        f = kanal_schreiben({'status': 'SCHATTEN: Absicht x, Sensor x, gleich (Marker fehlt)', 'weg': 'sensor', 'gleich': True, 'grund_a': 'g'}, kd)
        k = json.load(open(os.path.join(kd, 'kanal.json')))
        st_k = T.parse_iso(k['stand'])
        ck('Kanal: atomar, Status, echter Zeitstempel, Feld sensor, betrieb schatten (%s)' % (f or 'ok'),
           not f and k['status'].startswith('SCHATTEN: ') and abs((st_k - T.jetzt()).total_seconds()) < 60 and k['sensor']['state'] == k['status']
           and k['fassung'] == FASSUNG and k['betrieb'] == 'schatten' and sorted(os.listdir(kd)) == ['kanal.json'])
        f2 = kanal_schreiben({'status': 'OK: x'}, os.path.join(kd, 'kanal.json', 'x'))
        ck('Kanal unschreibbar -> wirft nicht, Fehlertext (%s)' % f2[:40], bool(f2) and json.load(open(os.path.join(kd, 'kanal.json')))['status'] == k['status'])
        ck('Kanal mit kaputtem info wirft nicht', isinstance(kanal_schreiben(None, kd), str))
        ck('Marker liegt unter ~/treiber/d2/SCHARF_OK', marker_pfad().endswith(os.path.join('treiber', 'd2', 'SCHARF_OK')))
        ck('ASCII: diese Datei', open(os.path.abspath(__file__), 'rb').read().isascii())
    finally:
        shutil.rmtree(td, ignore_errors=True)
    print('SELBSTTEST %s %d ok / %d FEHL' % (FASSUNG, n[0], n[1]))
    return n[1] == 0


def probe():
    """lesend: die Absicht von jetzt, wer stellt, Marker. Schreibt nie."""
    t = T.jetzt()
    at, g = attribute_aus_absicht(t)
    sw, sg = steller()
    mk = os.path.exists(marker_pfad())
    d = (at or {}).get('delta2') or {}
    print('PROBE %s: Absicht %s (%s) . Auftrag %s, Leistung %s, Ladegrenze %s . Steller %s . Marker %s' % (
        FASSUNG, 'lesbar' if at is not None else 'nicht lesbar', g[:160], d.get('auftrag'), d.get('leistung_w'), d.get('ladegrenze'), sw, 'da' if mk else 'fehlt'))
    return 0


if __name__ == '__main__':
    if '--selbsttest' in sys.argv or '--selftest' in sys.argv:
        sys.exit(0 if selbsttest() else 1)
    if '--probe' in sys.argv:
        sys.exit(probe())
    print(__doc__)
