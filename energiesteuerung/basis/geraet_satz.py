#!/usr/bin/env python3
# -*- coding: ascii -*-
"""geraet_satz.py -- GERAET_SATZ_V1 (14.12.2026, Paket 11): die Regel eines Geraets als EIN SATZ zum Gegenlesen.

Auftrag (Planungsdokument Paket 11): "Am Ende steht die Regel als EIN SATZ zum Gegenlesen ... Der Satz wird aus den Parametern gebildet und
steht auf der Kachel im Fenster -- wer ihn liest, weiss, was eingestellt ist." Klartext ohne Fachwort, dieselben Woerter wie klartext.py
(PV-Ueberschuss, Akku-Untergrenze, Plan, Puffer).

Rein: kein HA, keine Uhr, kein Netz, nur Standardbibliothek. Wirft nie.

    satz(geraet, werte=None) -> str

geraet = der Block `geraet` eines Dings (GERAET_V1, ein/claude/GERAET_V1.md par. 2; WP: WP_GERAET.md par. 1) -- so, wie der Aufrufer ihn
gemischt hat (Vorlage + Standort). werte = {entity: state} (state als Text/Zahl oder {state, attributes}); damit setzt ein Verweis
{entity, attribut, vorgabe} den aktuellen Wert ein, sonst die vorgabe, sonst das Wort 'einstellbar'.
Ein bis drei kurze Saetze: (1) was das Geraet erreichen will und woraus es laufen darf (ziel, woraus), (2) seine Grenzen (Mindestlauf,
Pause, Starts, Zeitfenster, Tagesmenge; WP: Schluss bei Netzbezug oder Akku an der Untergrenze), (3) was es nie tut (Freigabe-Schalter
und Sperren mit ihrem Text). Eine unbekannte ziel.art oder ein kaputter Block -> ein kurzer Rueckfallsatz.
Ausgabe mit echten Umlauten; der Quelltext ist ASCII (Umlaute als \\u-Escapes).

Aufruf: python3 -B basis/geraet_satz.py --selbsttest | --mutanten | --zeige [ANLAGE_JSON]
"""
import json
import math
import os
import sys

FASSUNG = 'GERAET_SATZ_V1'

AE, OE, UE, SZ = '\u00e4', '\u00f6', '\u00fc', '\u00df'
GRAD_C = '\u00b0C'
STRICH = '\u2013'
EINSTELLBAR = 'einstellbar'
NAME_MAX = 60
NAME_SONST = 'Das Ger' + AE + 't'
UEBERSCHUSS = 'PV-' + '\u00dc' + 'berschuss'
RUECKFALL = '%s folgt einer eigenen Regel, die sich noch nicht in einem Satz sagen l' + AE + 'sst.'
UNLESBAR = ('', 'unknown', 'unavailable', 'none', 'None')


# ---- Werte ------------------------------------------------------------------------------------------------------------------------------
def _zahl(x):
    """Zahl (endlich, kein bool) oder None."""
    if isinstance(x, bool) or x is None:
        return None
    if isinstance(x, str):
        if x.strip() in UNLESBAR:
            return None
    try:
        v = float(x)
    except (TypeError, ValueError, OverflowError):
        return None
    return v if math.isfinite(v) else None


def _ist_verweis(v):
    return isinstance(v, dict) and 'entity' in v and ('vorgabe' in v or 'attribut' in v)


def _aus_werten(v, werte):
    """Verweis -> der rohe Wert aus werte (state oder Attribut) oder None."""
    if not isinstance(werte, dict):
        return None
    e = v.get('entity')
    if not isinstance(e, str) or e not in werte:
        return None
    s = werte[e]
    a = v.get('attribut')
    if isinstance(s, dict):
        return (s.get('attributes') or {}).get(a) if a else s.get('state')
    return None if a else s


def wert(v, werte=None):
    """Zahl oder Verweis -> Zahl oder None (None = einstellbar). Verweis: aktueller Wert aus werte, sonst vorgabe."""
    if _ist_verweis(v):
        z = _zahl(_aus_werten(v, werte))
        return z if z is not None else _zahl(v.get('vorgabe'))
    return _zahl(v)


def zahl_text(x):
    """23.0 -> '23', 0.5 -> '0,5', -100 -> '-100' (eine Nachkommastelle, Komma)."""
    r = round(x, 1)
    if r == int(r):
        return '%d' % int(r)
    return ('%.1f' % r).replace('.', ',')


def _mit(x, einheit):
    return EINSTELLBAR if x is None else '%s %s' % (zahl_text(x), einheit) if einheit else zahl_text(x)


# ---- Teile ------------------------------------------------------------------------------------------------------------------------------
def _d(x):
    return x if isinstance(x, dict) else {}


def _l(x):
    return x if isinstance(x, list) else []


def _text(x):
    return x.strip() if isinstance(x, str) and x.strip() else None


def _name(g):
    n = _text(g.get('name'))
    return n[:NAME_MAX] if n else NAME_SONST


def _gruppe_name(gr, sonst):
    i = _text(_d(gr).get('id'))
    return (i.replace('_', ' ')[:1].upper() + i.replace('_', ' ')[1:]) if i else sonst


def _freigabe(g):
    """woraus -> (Satzteil 'wenn der Plan es will oder bei X' oder None, immer, Ueberschuss-Teil oder None)."""
    wo = _d(g.get('woraus'))
    gern = _d(wo.get('gern'))
    immer = _d(wo.get('noetig')).get('immer') is True
    bits = []
    if gern.get('absicht') is True:
        bits.append('wenn der Plan es will')
    for b in _l(gern.get('wenn')):
        bits.append('bei ' + (_text(_d(b).get('text')) or 'einer weiteren Bedingung'))
    f = ' oder '.join(bits) if bits else None
    ue = gern.get('ueberschuss')
    ut = None
    if isinstance(ue, dict):
        ein = [w for w in (_zahl(x) for x in _l(ue.get('ein_w'))) if w is not None]
        ut = 'nur mit %s ab %s' % (UEBERSCHUSS, _mit(ein[0], 'W')) if ein else 'nur mit ' + UEBERSCHUSS
    return f, immer, ut


def _wann(f, immer, ut):
    """-> ', wenn der Plan es will -- nur mit PV-Ueberschuss ab 500 W' (Anhang an den Hauptsatz)."""
    if immer:
        return ', immer'
    s = ', ' + f if f else ''
    if ut:
        s += (' %s %s' % (STRICH, ut)) if f else ', ' + ut
    if not f and not ut:
        s = ' (ohne Freigabe l' + AE + 'uft es nie)'
    return s


def _temperatur_halten(g, z, werte, N):
    solls = []
    fu = _l(z.get('fuehler'))
    for gr in fu:
        e0 = (_l(_d(gr).get('entities')) or [None])[0]
        s = _d(e0).get('soll') if isinstance(e0, dict) and 'soll' in e0 else z.get('soll')
        solls.append(wert(s, werte))
    if not fu:
        solls.append(wert(z.get('soll'), werte))
    einzeln = []
    for s in solls:
        if s not in einzeln:
            einzeln.append(s)
    if all(s is None for s in einzeln):
        t = 'eine einstellbare Temperatur'
    else:
        t = ' bzw. '.join(_mit(s, GRAD_C) for s in einzeln)
    f, immer, ut = _freigabe(g)
    vor = ''
    if _d(_d(g.get('woraus')).get('gern')).get('absicht') is True and 'plus_k' in z:
        p = wert(z.get('plus_k'), werte)
        if p is None:
            vor = ' (beim Vorladen h' + OE + 'her, einstellbar)'
        elif p > 0:
            vor = (' (beim Vorladen %s)' % _mit(einzeln[0] + p, GRAD_C)) if len(einzeln) == 1 and einzeln[0] is not None \
                else ' (beim Vorladen %s Grad mehr)' % zahl_text(p)
    return '%s h%slt %s%s%s.' % (N, AE, t, vor, _wann(f, immer, ut))


def _bis(x):
    return ('bis ' + _mit(x, GRAD_C)) if x is not None else 'bis zur einstellbaren Grenze'


def _waerme_verschieben(g, z, werte, N):
    q, zz = _gruppe_name(z.get('quelle'), 'Quelle'), _gruppe_name(z.get('ziel'), 'Ziel')
    h = _d(z.get('hoechstens'))
    hn, hg = wert(h.get('noetig'), werte), wert(h.get('gern'), werte)
    gg = _l(h.get('gern_gueltig'))
    gern_aus = hg is not None and len(gg) == 2 and _zahl(gg[0]) is not None and _zahl(gg[1]) is not None and not _zahl(gg[0]) <= hg <= _zahl(gg[1])
    f, immer, ut = _freigabe(g)
    teile = []
    if immer:
        teile.append('immer ' + _bis(hn))
    if f and not gern_aus:
        teile.append('%s %s' % (f, _bis(hg)))
    elif f and not immer:
        teile.append('%s %s' % (f, _bis(hn)))
    if not teile:
        teile.append('ohne Freigabe l' + AE + 'uft es nie')
    gf = wert(z.get('gefaelle_min_k'), werte)
    u = ('nur bei mindestens %s Grad Unterschied' % zahl_text(gf)) if gf is not None else 'nur bei einstellbarem Unterschied'
    if ut:
        u += ', ' + ut
    return '%s bringt W%srme von %s nach %s: %s %s %s.' % (N, AE, q, zz, ', '.join(teile), STRICH, u)


def _bedingung_wahr(b, werte):
    """einfache Bedingung (== / !=) -> True/False, unlesbar oder anderes op -> None."""
    b = _d(b)
    if not isinstance(werte, dict) or b.get('entity') not in werte or b.get('op') not in ('==', '!='):
        return None
    s = werte[b['entity']]
    s = s.get('state') if isinstance(s, dict) else s
    if s is None or str(s) in UNLESBAR:
        return None
    gleich = str(s).lower() == str(b.get('wert')).lower()
    return gleich if b['op'] == '==' else not gleich


def _sollwert(g, z, werte, N):
    sch = _d(g.get('schalten'))
    b = _l(sch.get('bereich'))
    lo, hi = (_zahl(b[0]), _zahl(b[1])) if len(b) == 2 else (None, None)
    br = (' zwischen %s und %s' % (zahl_text(lo), zahl_text(hi))) if lo is not None and hi is not None else ''
    plan = ' nach Plan' if _d(_d(g.get('woraus')).get('gern')).get('absicht') is True else ''
    s = ['%s stellt einen Wert%s%s, sonst gilt der Grundwert.' % (N, br, plan)]
    if isinstance(z.get('basis_auto'), dict):
        w = _bedingung_wahr(z['basis_auto'], werte)
        s.append('Der Grundwert folgt dem Plan.' if w is True else 'Der Grundwert bleibt, wie er ist.' if w is False
                 else 'Ob der Grundwert dem Plan folgt, ist ' + EINSTELLBAR + '.')
    return ' '.join(s)


def _speicher(g, z, werte, N):
    w = _d(z.get('w'))
    ziel = (' bis ' + _mit(wert(w['puffer_ziel_temp'], werte), GRAD_C).replace(EINSTELLBAR, 'zur einstellbaren Grenze')) if 'puffer_ziel_temp' in w else ''
    f, immer, ut = _freigabe(g)
    return '%s l%sdt den Puffer%s%s.' % (N, AE, ziel, _wann(f, immer, ut))


def _einmal(g, z, werte, N):
    fb = _text(z.get('fertig_bis'))
    k = wert(z.get('kwh'), werte)
    s = '%s: die Steuerung sucht die beste Startzeit' % N
    if fb:
        s += ', fertig bis %s Uhr' % fb
    if k is not None:
        s += ' (etwa %s)' % _mit(k, 'kWh')
    if _d(g.get('schalten')).get('art') == 'empfehlung':
        s += ' %s sie empfiehlt nur und schaltet nicht selbst' % STRICH
    return s + '.'


def _ueberschuss(g, z, werte, N):
    f, immer, ut = _freigabe(g)
    return '%s l%suft%s.' % (N, AE, _wann(f, immer, ut))


ZIEL_ART = {'temperatur_halten': _temperatur_halten, 'waerme_verschieben': _waerme_verschieben, 'sollwert': _sollwert,
            'speicher': _speicher, 'einmal': _einmal, 'ueberschuss': _ueberschuss}


def _grenzen(g, werte):
    """-> Satz der Grenzen oder None."""
    sz = _d(g.get('schutz'))
    z = _d(g.get('ziel'))
    t = []
    if 'min_lauf_min' in sz:
        ml = wert(sz.get('min_lauf_min'), werte)
        if ml is None and _ist_verweis(sz.get('min_lauf_min')):
            t.append('l' + AE + 'uft eine einstellbare Mindestzeit')
        elif ml:
            t.append('l' + AE + 'uft mindestens %s am St' % _mit(ml, 'Minuten') + UE + 'ck')
    pa = wert(sz.get('pause_min'), werte)
    if pa:
        t.append(('danach mindestens %s Pause' if t else 'zwischen zwei L' + AE + 'ufen mindestens %s Pause') % _mit(pa, 'Minuten'))
    st = wert(sz.get('starts_tag'), werte)
    if st:
        t.append('h' + OE + 'chstens %s Starts am Tag' % zahl_text(st))
    zf = [x for x in _l(sz.get('zeitfenster')) if isinstance(x, list) and len(x) == 2 and all(isinstance(y, str) for y in x)]
    if zf:
        t.append('nur ' + ' und '.join('von %s bis %s Uhr' % (a, b) for a, b in zf))
    bud = _d(g.get('woraus')).get('budget')
    if isinstance(bud, dict):
        mx, mv = wert(bud.get('max_kwh'), werte), wert(bud.get('max_kwh_vorladen'), werte)
        s = 'h' + OE + 'chstens %s am Tag' % (_mit(mx, 'kWh') if mx is not None else 'eine einstellbare Menge')
        if 'max_kwh_vorladen' in bud and mv != mx:
            s += ' (beim Vorladen %s)' % _mit(mv, 'kWh')
        t.append(s)
    elif 'budget_kwh_tag' in z:
        bk = wert(z.get('budget_kwh_tag'), werte)
        t.append('h' + OE + 'chstens %s am Tag' % (_mit(bk, 'kWh') if bk is not None else 'eine einstellbare Menge'))
    if z.get('art') == 'speicher':
        w = _d(z.get('w'))
        sb = []
        if 'stop_netzbezug' in w:
            sn = wert(w['stop_netzbezug'], werte)
            sb.append(('mehr als %s aus dem Netz' % _mit(sn, 'W')) if sn is not None else 'einstellbarem Netzbezug')
        if 'akku_reserve' in w:
            ar = wert(w['akku_reserve'], werte)
            sb.append('Akku unter der Untergrenze (%s)' % _mit(ar, '%'))
        if sb:
            t.append('Schluss bei ' + ' oder '.join(sb))
    if not t:
        return None
    s = ', '.join(t)
    return s[:1].upper() + s[1:] + '.'


def _nie(g):
    """-> 'Nie bei: A, B.' (Freigabe-Schalter und Sperren mit ihrem Text) oder None."""
    sz = _d(g.get('schutz'))
    t = []
    if isinstance(sz.get('freigabe'), dict):
        t.append(_text(sz['freigabe'].get('text')) or 'Freigabe aus')
    for s in _l(sz.get('sperren')):
        x = _text(_d(s).get('text')) or 'gesperrt'
        if x not in t:
            t.append(x)
    return ('Nie bei: %s.' % ', '.join(t)) if t else None


def satz(geraet, werte=None):
    """GERAET_SATZ_V1: Block geraet (+ werte {entity: state}) -> ein bis drei kurze Saetze. Wirft nie."""
    g = geraet if isinstance(geraet, dict) else {}
    N = _name(g)
    try:
        z = _d(g.get('ziel'))
        fn = ZIEL_ART.get(z.get('art'))
        if fn is None:
            return RUECKFALL % N
        teile = [fn(g, z, werte, N), _grenzen(g, werte), _nie(g)]
        return ' '.join(x for x in teile if x)
    except Exception:   # noqa: BLE001 -- Anzeige: nie werfen
        return RUECKFALL % N


# ---- Selbsttest ---------------------------------------------------------------------------------------------------------------------------
HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)

# Die vier Geraete des Referenzstandorts (anlage/anlage.json), erkannt an der Vorlage; erwartet OHNE werte (also mit den Vorgaben).
# Platzhalter aus dem Block selbst (der Code ist oeffentlich: kein Name, kein Text, keine Entity des Standorts hier):
#   {name} geraet.name, {freigabe} schutz.freigabe.text, {sperre0..} schutz.sperren[i].text, {wenn0} woraus.gern.wenn[0].text,
#   {quelle}/{ziel} die Gruppen von ziel.quelle/ziel.ziel (id, gross geschrieben).
ERWARTET = {
    'heizkoerper_elektrisch': '{name} h\u00e4lt 23 \u00b0C (beim Vorladen 26 \u00b0C), wenn der Plan es will \u2013 nur mit PV-\u00dcberschuss ab 500 W. '
                              'H\u00f6chstens 3 kWh am Tag (beim Vorladen 8 kWh). Nie bei: {freigabe}.',
    'waermepumpe_speicher': '{name} l\u00e4dt den Puffer bis 50 \u00b0C, wenn der Plan es will. L\u00e4uft mindestens 45 Minuten am St\u00fcck, danach '
                            'mindestens 30 Minuten Pause, Schluss bei mehr als 100 W aus dem Netz oder Akku unter der Untergrenze (15 %). Nie bei: {freigabe}.',
    'luefter_abwaerme': '{name} bringt W\u00e4rme von {quelle} nach {ziel}: immer bis zur einstellbaren Grenze, wenn der Plan es will oder bei {wenn0} '
                        'bis zur einstellbaren Grenze \u2013 nur bei einstellbarem Unterschied. Nie bei: {freigabe}, {sperre0}, {sperre1}.',
    'heizkurve': '{name} stellt einen Wert zwischen -100 und 100 nach Plan, sonst gilt der Grundwert. Ob der Grundwert dem Plan folgt, ist einstellbar.',
}


# Vorlagen des Katalogs mit festem Satz (nur Woerter des Katalogs, kein Standort)
ERWARTET_VORLAGE = {
    'umwaelzpumpe': 'Umw\u00e4lzpumpe bringt W\u00e4rme von Quelle nach Ziel: immer bis 45 \u00b0C, wenn der Plan es will bis 55 \u00b0C \u2013 nur bei '
                    'mindestens 5 Grad Unterschied. L\u00e4uft mindestens 5 Minuten am St\u00fcck, danach mindestens 5 Minuten Pause.',
    'haushaltsgeraet_stecker': 'Haushaltsger\u00e4t: die Steuerung sucht die beste Startzeit, fertig bis 18:00 Uhr (etwa 1 kWh) \u2013 sie empfiehlt nur '
                               'und schaltet nicht selbst.',
    'pool_entfeuchter': 'Entfeuchter l\u00e4uft, wenn der Plan es will \u2013 nur mit PV-\u00dcberschuss ab 600 W. L\u00e4uft mindestens 15 Minuten am '
                        'St\u00fcck, danach mindestens 10 Minuten Pause, h\u00f6chstens 6 kWh am Tag.',
}


def _platzhalter(g):
    sz, z = _d(g.get('schutz')), _d(g.get('ziel'))
    p = {'name': _name(g), 'freigabe': _text(_d(sz.get('freigabe')).get('text')) or '', 'quelle': _gruppe_name(z.get('quelle'), 'Quelle'),
         'ziel': _gruppe_name(z.get('ziel'), 'Ziel')}
    for i, s in enumerate(_l(sz.get('sperren'))):
        p['sperre%d' % i] = _text(_d(s).get('text')) or ''
    for i, b in enumerate(_l(_d(_d(g.get('woraus')).get('gern')).get('wenn'))):
        p['wenn%d' % i] = _text(_d(b).get('text')) or ''
    return p


def _verweise(x, pfad=''):
    """alle Verweise im Block -> [(pfad, verweis)]"""
    out = []
    if _ist_verweis(x):
        out.append((pfad, x))
    elif isinstance(x, dict):
        for k, v in x.items():
            out += _verweise(v, pfad + '.' + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            out += _verweise(v, pfad + '.' + str(i))
    return out


def selbsttest():
    ok = fehl = 0

    def pr(b, w):
        nonlocal ok, fehl
        ok, fehl = ok + bool(b), fehl + (not b)
        print('%s  %s' % ('ok  ' if b else 'FEHL', str(w).encode('ascii', 'backslashreplace').decode()[:220]))
    try:   # APP_BAUM_V1: per Pfad geladen, kein import -- die Wortliste liegt ausserhalb von basis/ und gehoert nicht ins Paket der App
        import importlib.util as _iu
        _sp = _iu.spec_from_file_location('geraet_satz_klartext', os.path.join(WURZEL, 'klartext.py'))
        KT = _iu.module_from_spec(_sp)
        _sp.loader.exec_module(KT)
    except Exception:   # noqa: BLE001
        KT = None
    pr(KT is not None, 'klartext.py ladbar (Wortliste)')

    # (1) die vier Geraete des Standorts, wortgleich
    try:
        A = json.load(open(os.path.join(WURZEL, 'anlage', 'anlage.json'), encoding='utf-8'))
    except Exception as e:   # noqa: BLE001
        A = None
        pr(False, 'anlage/anlage.json unlesbar: %s' % type(e).__name__)
    gesehen = set()
    for d in _l(_d(A).get('dinge')):
        g = _d(d).get('geraet')
        if not isinstance(g, dict):
            continue
        v = g.get('vorlage')
        gesehen.add(v)
        soll = ERWARTET.get(v)
        ist = satz(g)
        if soll is None:
            pr(False, 'Standort-Geraet mit Vorlage %s ohne erwarteten Satz' % v)
            continue
        soll = soll.format(**_platzhalter(g))
        pr(ist == soll, 'Standort %s: %s' % (v, ist))
        if ist != soll:
            print('      soll: %s' % soll.encode('ascii', 'backslashreplace').decode())
        pr(1 <= ist.count('. ') + 1 <= 3 and ist.endswith('.'), '  %s: ein bis drei Saetze' % v)
        pr(ist.startswith(_name(g)), '  %s: beginnt mit dem Namen' % v)
    pr(gesehen == set(ERWARTET), 'alle vier Standort-Geraete gesehen (%d)' % len(gesehen & set(ERWARTET)))

    # (2) jede Vorlage des Katalogs: wirft nie, kein Rueckfall, Wortliste unveraendert (klartext.schoen idempotent)
    try:
        K = json.load(open(os.path.join(WURZEL, 'anlage', 'katalog.json'), encoding='utf-8'))
    except Exception as e:   # noqa: BLE001
        K = {}
        pr(False, 'anlage/katalog.json unlesbar: %s' % type(e).__name__)
    VL = _d(_d(K).get('geraete_vorlagen'))
    pr(len(VL) >= 9 and set(ERWARTET_VORLAGE) <= set(VL), 'Katalog: %d Vorlagen' % len(VL))
    for n, vl in sorted(VL.items()):
        g = _d(_d(vl).get('vorschlag'))
        try:
            s = satz(g)
            s2 = satz(g, {})
            gut = True
        except Exception as e:   # noqa: BLE001
            s, s2, gut = repr(e), '', False
        pr(gut and s == s2 and s != RUECKFALL % _name(g) and s.startswith(_name(g)), 'Vorlage %s: %s' % (n, s))
        if n in ERWARTET_VORLAGE:
            pr(s == ERWARTET_VORLAGE[n], '  %s: wortgleich' % n)
        if KT is not None:
            pr(KT.schoen(s) == s, '  %s: Woerter wie klartext.py (schoen aendert nichts)' % n)
        pr('  ' not in s and '..' not in s and ' ,' not in s and ' .' not in s, '  %s: kein doppeltes Leerzeichen/Satzzeichen' % n)
        vw = _verweise(g)
        if vw:   # jeder Verweis ohne Vorgabe und ohne werte -> das Wort einstellbar; alle Verweise ohne Vorgabe -> mindestens so oft wie vorher
            g0 = json.loads(json.dumps(g))
            for _p, v in _verweise(g0):
                v['vorgabe'] = None
            s0 = satz(g0)
            pr(s0.count(EINSTELLBAR) >= s.count(EINSTELLBAR) and s0 != RUECKFALL % _name(g), '  %s: Verweise ohne Vorgabe -> %s' % (n, s0))

    # (3) fehlende Felder, kaputte Bloecke: nie werfen, Rueckfall bei unbekannter Art
    for roh, was in [(None, 'None'), ({}, 'leer'), ([], 'Liste'), ({'name': 'X'}, 'ohne ziel'), ({'name': 'X', 'ziel': {'art': 'gibt_es_nicht'}}, 'unbekannte Art'),
                     ({'name': 'X', 'ziel': 'kaputt'}, 'ziel kein Objekt')]:
        s = satz(roh)
        pr(s == RUECKFALL % (_name(roh) if isinstance(roh, dict) else NAME_SONST), 'Rueckfall: %s -> %s' % (was, s))
    for art in sorted(ZIEL_ART):
        for g in ({'ziel': {'art': art}}, {'name': 'X', 'ziel': {'art': art}, 'woraus': None, 'schutz': None},
                  {'name': 'X', 'ziel': {'art': art, 'fuehler': [None, {}], 'w': [], 'quelle': 3, 'hoechstens': 'x', 'soll': {'entity': None, 'vorgabe': None}},
                   'woraus': {'gern': {'wenn': [None], 'ueberschuss': {'ein_w': 'x'}}, 'budget': {}}, 'schutz': {'sperren': [None], 'freigabe': {}, 'zeitfenster': [['a']]}}):
            s = satz(g)
            pr(isinstance(s, str) and s and s != RUECKFALL % _name(g), 'fehlende Felder %s: %s' % (art, s))
    class _Boese:   # float() wirft etwas anderes als TypeError/ValueError -> die Ausnahme kommt bis satz()
        def __float__(self):
            raise RuntimeError('boese')
    pr(satz({'name': 'X', 'ziel': {'art': 'temperatur_halten', 'fuehler': [{'entities': [{'soll': 5}]}]}, 'schutz': {'min_lauf_min': _Boese()}}) == RUECKFALL % 'X',
       'Ausnahme innen -> Rueckfall (wirft nie)')
    pr(satz({'name': ' ', 'ziel': {'art': 'ueberschuss'}}).startswith(NAME_SONST), 'ohne Namen: ' + NAME_SONST)
    pr(satz({'name': 'N' * 99, 'ziel': {'art': 'ueberschuss'}}).startswith('N' * NAME_MAX + ' '), 'Name gekuerzt auf %d' % NAME_MAX)

    # (4) Verweis mit und ohne werte
    sv = {'entity': 'input_number.test_soll', 'attribut': None, 'vorgabe': 21}
    g = {'name': 'T', 'ziel': {'art': 'temperatur_halten', 'soll': sv, 'plus_k': {'entity': 'input_number.test_plus', 'vorgabe': 2}, 'fuehler': [{'id': 'a', 'entities': ['sensor.test_t']}]},
         'woraus': {'gern': {'absicht': True}}, 'schutz': {'min_lauf_min': {'entity': 'input_number.test_lauf', 'vorgabe': None}}}
    s0 = satz(g)
    pr(s0 == 'T h\u00e4lt 21 \u00b0C (beim Vorladen 23 \u00b0C), wenn der Plan es will. L\u00e4uft eine einstellbare Mindestzeit.', 'ohne werte -> Vorgabe, ohne Vorgabe einstellbar: ' + s0)
    s1 = satz(g, {'input_number.test_soll': '22.5', 'input_number.test_plus': 1, 'input_number.test_lauf': {'state': '10', 'attributes': {}}})
    pr(s1 == 'T h\u00e4lt 22,5 \u00b0C (beim Vorladen 23,5 \u00b0C), wenn der Plan es will. L\u00e4uft mindestens 10 Minuten am St\u00fcck.', 'mit werte -> aktueller Wert: ' + s1)
    s2 = satz(g, {'input_number.test_soll': 'unavailable', 'input_number.test_plus': 'unknown', 'input_number.test_lauf': 'nan'})
    pr(s2 == s0, 'werte unlesbar -> Vorgabe: ' + s2)
    g2 = dict(g, ziel=dict(g['ziel'], soll={'entity': 'sensor.test_x', 'attribut': 'soll', 'vorgabe': None}))
    pr('h\u00e4lt 19 \u00b0C' in satz(g2, {'sensor.test_x': {'state': '3', 'attributes': {'soll': 19}}}), 'Verweis mit Attribut aus werte')
    pr('eine einstellbare Temperatur' in satz(g2, {'sensor.test_x': '19'}), 'Verweis mit Attribut, werte ohne Attribute -> einstellbar')
    gk = {'name': 'K', 'ziel': {'art': 'sollwert', 'basis_auto': {'entity': 'input_boolean.test_auto', 'op': '==', 'wert': 'on', 'text': 'x'}},
          'schalten': {'art': 'zahl', 'bereich': [0, 10]}, 'woraus': {'gern': {'absicht': True}}}
    pr(satz(gk, {'input_boolean.test_auto': 'on'}).endswith('Der Grundwert folgt dem Plan.'), 'Bedingung an -> folgt dem Plan')
    pr(satz(gk, {'input_boolean.test_auto': 'off'}).endswith('Der Grundwert bleibt, wie er ist.'), 'Bedingung aus -> bleibt')
    pr(satz(gk, {'input_boolean.test_auto': 'unknown'}).endswith('ist einstellbar.'), 'Bedingung unlesbar -> einstellbar')
    gz = {'name': 'Z', 'ziel': {'art': 'ueberschuss'}, 'woraus': {'gern': {'absicht': False, 'ueberschuss': {'ein_w': [600]}}},
          'schutz': {'pause_min': 5, 'zeitfenster': [['08:00', '18:00'], ['20:00', '22:00']], 'starts_tag': 4, 'sperren': [{'text': 'A'}, {'text': 'A'}, {}]}}
    sz_ = satz(gz)
    pr(sz_ == 'Z l\u00e4uft, nur mit PV-\u00dcberschuss ab 600 W. Zwischen zwei L\u00e4ufen mindestens 5 Minuten Pause, h\u00f6chstens 4 Starts am Tag, '
       'nur von 08:00 bis 18:00 Uhr und von 20:00 bis 22:00 Uhr. Nie bei: A, gesperrt.', 'Pause ohne Mindestlauf, Starts, Zeitfenster, Sperren: ' + sz_)
    pr(zahl_text(23.0) == '23' and zahl_text(0.5) == '0,5' and zahl_text(-100) == '-100' and zahl_text(2.25) in ('2,2', '2,3'), 'Zahlen deutsch')
    print('SELBSTTEST %s: %d ok / %d FEHL' % (FASSUNG, ok, fehl))
    return 0 if fehl == 0 else 1


MUTANTEN = [   # GERAET_SATZ_V1: jede Regel absichtlich kaputt -> --selbsttest rot (Lauf: --mutanten)
    ("        z = _zahl(_aus_werten(v, werte))\n", "        z = None\n", 'werte werden nie eingesetzt'),
    ("        return z if z is not None else _zahl(v.get('vorgabe'))", "        return z", 'ohne werte keine Vorgabe'),
    ("        return '%d' % int(r)\n    return ('%.1f' % r).replace('.', ',')", "        return '%d' % int(r)\n    return '%.1f' % r", 'Dezimalpunkt statt Komma'),
    ("        elif p > 0:\n", "        elif p < 0:\n", 'Vorladen faellt weg'),
    ("    for s in _l(sz.get('sperren')):\n", "    for s in _l(sz.get('sperren'))[:1]:\n", 'nur die erste Sperre'),
    ("        t.append(_text(sz['freigabe'].get('text')) or 'Freigabe aus')", "        pass", 'Freigabe-Schalter fehlt im Satz'),
    ("            return RUECKFALL % N\n", "            fn = _ueberschuss\n", 'unbekannte Art ohne Rueckfall'),
    ("    except Exception:   # noqa: BLE001 -- Anzeige: nie werfen\n        return RUECKFALL % N",
     "    except ValueError:   # noqa: BLE001 -- Anzeige: nie werfen\n        return RUECKFALL % N", 'wirft bei kaputtem Block'),
    ("    return n[:NAME_MAX] if n else NAME_SONST", "    return n if n else NAME_SONST", 'Name ungekuerzt'),
    ("            t.append('l' + AE + 'uft mindestens %s am St' % _mit(ml, 'Minuten') + UE + 'ck')", "            pass", 'Mindestlauf fehlt'),
    ("        ut = 'nur mit %s ab %s' % (UEBERSCHUSS, _mit(ein[0], 'W')) if ein else 'nur mit ' + UEBERSCHUSS",
     "        ut = 'nur mit Ueberschuss'", 'Wort nicht aus der Wortliste'),
    ("        if 'akku_reserve' in w:\n", "        if 'akku_reserve' in z:\n", 'WP: Akku-Untergrenze fehlt'),
    ("        teile.append('immer ' + _bis(hn))", "        teile.append('immer ' + _bis(hg))", 'Waerme verschieben: falsche Grenze'),
    ("    return gleich if b['op'] == '==' else not gleich", "    return not gleich if b['op'] == '==' else gleich", 'Bedingung verdreht'),
]


def mutanten():
    """jede Regel absichtlich kaputt -> der Selbsttest muss rot werden (rc != 0)."""
    import subprocess
    import tempfile
    src = open(os.path.abspath(__file__), encoding='ascii').read()
    kopf = src[:src.index('MUTANTEN = [')]
    rot = schlecht = 0
    for alt, neu, was in MUTANTEN:
        if kopf.count(alt) != 1:
            print('  FEHL Mutant nicht eindeutig (%d): %s' % (kopf.count(alt), was))
            schlecht += 1
            continue
        d = tempfile.mkdtemp(prefix='mut_satz_')
        os.makedirs(os.path.join(d, 'basis'))
        p = os.path.join(d, 'basis', 'geraet_satz.py')
        with open(p, 'w', encoding='ascii') as f:
            f.write(src.replace(alt, neu, 1))
        os.symlink(os.path.join(WURZEL, 'anlage'), os.path.join(d, 'anlage'))
        os.symlink(os.path.join(WURZEL, 'klartext.py'), os.path.join(d, 'klartext.py'))
        r = subprocess.run([sys.executable, '-B', p, '--selbsttest'], capture_output=True, text=True, timeout=120)
        for x in ('basis/geraet_satz.py', 'anlage', 'klartext.py'):
            os.remove(os.path.join(d, x))
        os.rmdir(os.path.join(d, 'basis'))
        os.rmdir(d)
        beisst = r.returncode != 0
        print('  %s %s' % ('rot ' if beisst else 'LEBT', was))
        rot += beisst
        schlecht += 0 if beisst else 1
    print('MUTANTEN %s: %d rot / %d leben' % (FASSUNG, rot, schlecht))
    return 0 if schlecht == 0 else 1


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(selbsttest())
    if '--mutanten' in sys.argv:
        sys.exit(mutanten())
    if '--zeige' in sys.argv:
        i = sys.argv.index('--zeige')
        p = sys.argv[i + 1] if len(sys.argv) > i + 1 else os.path.join(WURZEL, 'anlage', 'anlage.json')
        for d in _l(_d(json.load(open(p, encoding='utf-8'))).get('dinge')):
            if isinstance(_d(d).get('geraet'), dict):
                print(satz(d['geraet']).encode('ascii', 'backslashreplace').decode())
        sys.exit(0)
    print(__doc__)
    sys.exit(2)
