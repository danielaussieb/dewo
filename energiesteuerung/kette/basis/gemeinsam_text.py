# -*- coding: ascii -*-
"""basis.gemeinsam_text -- GEMEINSAM_TEXT_V1 (24.12.2026): warum die gemeinsame Rechnung (basis/gemeinsam.py) ein Geraet jetzt so stellt, in einem Satz fuer Laien.

Der Satz entsteht einmal: der Verteiler haengt ihn als Feld satz an die Zeile der Absicht (eintragen, vt_08). Alle Stellen, an denen bisher der Grund
aus der Rechensprache uebersetzt wurde, lesen zuerst dieses Feld: Zeitstrahl und Zeitplan (plan_anzeige.json), Kachel des Geraets (Motor) und Verlauf
(basis/stelljournal.py). Fehlt es, gilt der bisherige Weg. Das Feld grund der Zeile bleibt unberuehrt, die Treiber pruefen es.
  satz(geraet, eintrag)          -> Satz mit Punkt oder None (kein brauchbares jetzt)
  eintragen(stellwege, gemeinsam) -> wie viele Zeilen einen Satz tragen; nur bei status OK und nur, wo das Wort der Zeile zur Entscheidung passt
  hinweis(gemeinsam)             -> ruhiger Satz beim Rueckfall oder None
Arten: spaeter_teurer, jetzt_teuer, jetzt_billig, platz_fuer_sonne, vorrat_reicht, nichts_noetig, leer, voll, reserve, anschluss.
Eintrag je Geraet: {jetzt: frei|halten|laden|liefern, kw, bis, weil: {art, um, ct_jetzt, ct_dann}, sonst_ct}. Alles ausser jetzt darf fehlen; ein Grund, der sich
selbst widerspricht (spaeter teurer, aber der Preis sinkt), faellt weg, die Aussage bleibt. Uhrzeiten stehen in der Zone tz, ohne sie in der, die die Zeit selbst nennt. Wirft nie."""
import datetime as dt
import math
import sys

FASSUNG = 'GEMEINSAM_TEXT_V1'
NAME = {'hausakku': 'Der Akku', 'zusatzakku': 'Der Zusatzakku'}
WEG = {'hausakku': 'hausakku', 'd2': 'zusatzakku'}   # Stellweg der Absicht -> Geraet
# (Stellweg, Wort der Zeile) -> Entscheidungen, die dazu passen; alles andere bekommt keinen Satz (nie eine Begruendung fuer etwas, das nicht gestellt wird)
PASST = {('hausakku', 'frei'): ('frei', 'liefern'), ('hausakku', 'halten'): ('halten',), ('hausakku', 'laden'): ('laden',), ('d2', 'frei'): ('frei', 'liefern'), ('d2', 'halten'): ('halten',)}
SPART = (None, 'spaeter_teurer')   # nur bei diesen Gruenden heisst Halten 'spart Strom auf'
ALT_S = 3600   # aelter als das gehoert die Entscheidung nicht zu diesem Plan
TAGE = ('Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag')
MONATE = ('Januar', 'Februar', 'M\u00e4rz', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember')
MAX = 150   # der Verlauf und die Kachel schneiden bei 160


def _zahl(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return None
    return float(x) if math.isfinite(x) else None


def _zeit(x, tz=None):
    try:
        t = x if isinstance(x, dt.datetime) else dt.datetime.fromisoformat(str(x))
        return None if t.tzinfo is None else t if tz is None else t.astimezone(tz)
    except (TypeError, ValueError):
        return None


def _uhr(t, jetzt):
    """'17 Uhr', 'morgen 6 Uhr', 'Freitag 6:30 Uhr'"""
    n = (t.date() - jetzt.date()).days
    if n == 1 and not t.hour and not t.minute:
        return 'Mitternacht'
    tag = '' if n <= 0 else 'morgen ' if n == 1 else TAGE[t.weekday()] + ' ' if n < 7 else '%d. %s ' % (t.day, MONATE[t.month - 1])
    return '%s%d%s Uhr' % (tag, t.hour, ':%02d' % t.minute if t.minute else '')


def _cent(*x):
    """gleich gerundete Preise bekommen eine Stelle mehr, sonst stuende da '19 statt 19'"""
    s = ['%.0f' % v for v in x]
    if len(set(s)) < len(s):
        s = ['%.1f' % v for v in x]
    return [('0' if float(v) == 0 else v).replace('.', ',').replace('-', 'minus ') for v in s]


def _weil(tun, w, um, bis, jetzt):
    """-> (Satzbau, Nebensatz) oder None, wenn der Grund fehlt, unbekannt ist oder nicht zur Entscheidung passt"""
    art, a, b = w.get('art'), _zahl(w.get('ct_jetzt')), _zahl(w.get('ct_dann'))
    if art in ('spaeter_teurer', 'jetzt_teuer') and a is not None and b is not None and round(a, 1) == round(b, 1):
        return None   # kein Unterschied, den man lesen koennte
    if um is None or um == bis:
        dann = 'dann' if bis is not None else 'sp\u00e4ter'
    else:   # 'um 18 Uhr', 'morgen um 7 Uhr', 'am 31. Dezember um 18 Uhr'
        tag, _x, uhr = _uhr(um, jetzt).rpartition(' ')[0].rpartition(' ')
        dann = ' '.join(x for x in ('am' if tag[:1].isdigit() else '', tag, 'um', uhr, 'Uhr') if x) if uhr else 'um Mitternacht'
    if art == 'spaeter_teurer' and tun in ('halten', 'laden'):
        if a is None or b is None:
            return 'weil Strom %s mehr kostet' % dann
        return ('weil Strom %s %s statt %s Cent kostet' if dann in ('dann', 'sp\u00e4ter') else 'weil Strom %s teurer ist (%s statt %s Cent)') % ((dann,) + tuple(_cent(b, a))) if b > a else None
    if art == 'jetzt_teuer' and tun in ('liefern', 'frei'):
        if a is None or b is None:
            return 'weil Strom gerade mehr kostet als sp\u00e4ter' if a is None else 'weil Strom gerade %s Cent kostet' % _cent(a)[0]
        return 'weil Strom gerade %s Cent kostet, %s nur %s' % ((_cent(a, b)[0], dann if dann != 'dann' else 'danach', _cent(a, b)[1])) if a > b else None
    if art == 'jetzt_billig' and tun in ('halten', 'laden'):
        if a is not None and b is not None and b < a:
            return None
        return 'weil Strom gerade g\u00fcnstig ist' if a is None else 'weil Strom gerade nur %s Cent kostet' % _cent(a)[0]
    if art == 'platz_fuer_sonne' and tun in ('halten', 'liefern'):
        return 'damit Platz f\u00fcr Sonnenstrom bleibt'
    if art == 'anschluss' and tun in ('liefern', 'frei'):
        return 'damit das Haus nicht zu viel auf einmal aus dem Netz zieht'
    if art == 'vorrat_reicht' and tun != 'laden':
        return 'der Vorrat reicht'
    if art == 'leer' and tun != 'liefern':
        return 'weil er leer ist' if tun == 'laden' else 'leer'
    if art == 'voll' and tun != 'laden':
        return 'voll'
    if art == 'nichts_noetig' and tun in ('halten', 'frei'):
        return 'ruhe'
    if art == 'reserve':
        return 'reserve'
    return None


def satz(geraet, eintrag, jetzt=None, tz=None):
    """ein Eintrag aus gemeinsam.geraete -> ein kurzer Satz oder None. jetzt: worauf sich 'morgen' bezieht (sonst die Uhr). Wirft nie."""
    try:
        tun = eintrag.get('jetzt')
        if tun not in ('frei', 'halten', 'laden', 'liefern'):
            return None
        w = eintrag.get('weil') if isinstance(eintrag.get('weil'), dict) else {}
        if w.get('art') == 'jetzt_teurer':   # frueheres Wort fuer dasselbe
            w = dict(w, art='jetzt_teuer')
        bis, um = _zeit(eintrag.get('bis'), tz), _zeit(w.get('um'), tz)
        jetzt = _zeit(jetzt, tz) or dt.datetime.now((bis or um).tzinfo if bis or um else tz)
        if bis is not None and bis <= jetzt:
            bis = None
        if um is not None and um <= jetzt:
            um = None
        if tun == 'halten' and w.get('art') == 'spaeter_teurer' and um is not None and bis is not None and um < bis:
            bis = um   # ab da gibt er schon wieder etwas ab, wenn auch begrenzt
        n = NAME.get(geraet, 'Das Ger\u00e4t')
        er = 'es' if n.startswith('Das') else 'er'
        g = _weil(tun, w, um, bis, jetzt)
        b = ' bis ' + _uhr(bis, jetzt) if bis is not None else ''
        if g == 'voll':
            return n + ' ist voll%s.' % (' und gibt Strom ab' if tun == 'liefern' else '')
        if g == 'ruhe':
            return n + ' wird gerade nicht gebraucht.'
        gibt = (_zahl(eintrag.get('kw')) or 0.0) > 0
        if tun == 'frei' and w.get('art') == 'platz_fuer_sonne':   # frei: die Sonne laedt ihn | er gibt ab, weil sie ihn spaeter fuellt und Aufgehobenes keinen Platz mehr haette
            return n + (' versorgt das Haus, damit Platz f\u00fcr Sonnenstrom bleibt.' if gibt else ' nimmt Sonnenstrom auf.')
        if g == 'leer':
            return n + ' ist leer.'
        if g == 'reserve':
            return n + {'laden': ' l\u00e4dt, bis die Reserve wieder da ist.', 'liefern': ' gibt Strom ab, die Reserve bleibt drin.', 'frei': ' versorgt das Haus, die Reserve bleibt drin.',
                        'halten': ' gibt nichts ab, der Rest ist die Reserve.'}[tun]
        if g == 'der Vorrat reicht':
            r = 'der Vorrat reicht' + (' bis ' + _uhr(um, jetzt) if um is not None else '')   # um: dann ist er wieder voll; bis ist nur das Ende dieser Entscheidung
            return n + {'halten': ' wartet, ', 'liefern': ' gibt Strom ab, ', 'frei': ' versorgt das Haus, '}[tun] + r + '.'
        if g is not None and g.startswith('weil er '):
            g = 'weil %s %s' % (er, g[8:])
        if tun == 'halten' and w.get('art') == 'platz_fuer_sonne':
            h = ' wartet%s mit dem Laden' % b
        elif tun == 'halten' and w.get('art') == 'jetzt_billig' and g:
            h = ' gibt%s nichts ab' % b
        else:
            h = {'halten': ' spart%s Strom auf' % b, 'laden': ' l\u00e4dt' + b, 'liefern': ' gibt%s Strom ab' % b, 'frei': ' versorgt das Haus' if gibt or w.get('art') == 'jetzt_teuer' else ' arbeitet von selbst'}[tun]
        s = n + h + (', ' + g if g else '') + '.'
        return s if len(s) <= MAX else n + h + '.'
    except Exception:   # noqa: BLE001 -- eine Begruendung ist nie ein Grund fuer einen Fehler
        return None


def eintragen(stellwege, gemeinsam, tz=None):
    """haengt den Satz an die Zeilen, fuer die er gilt (bis zum Ende der Entscheidung; ohne Ende nur an die erste). Aendert sonst nichts. -> Zahl der Zeilen. Wirft nie."""
    n = 0
    try:
        if not isinstance(gemeinsam, dict) or gemeinsam.get('status') != 'OK':
            return 0
        stand = _zeit(gemeinsam.get('stand'))
        for sw, g in WEG.items():
            e = (gemeinsam.get('geraete') or {}).get(g)
            z_ = (stellwege.get(sw) or {}).get('zeilen') or []
            if not isinstance(e, dict):
                continue
            bis = _zeit(e.get('bis'))
            for i, z in enumerate(z_):
                ab = _zeit(z.get('ab'), tz)
                if ab is None or i and bis is None or bis is not None and ab >= bis or stand is not None and abs((ab - stand).total_seconds()) > ALT_S + i * 900:
                    break   # ab hier gilt eine andere Entscheidung
                if sw == 'hausakku' and z.get('wort') == 'nicht_laden' and (e.get('weil') or {}).get('art') == 'platz_fuer_sonne' and e.get('jetzt') == 'halten':
                    s = satz(g, e, ab, tz)   # gestellt ist genau das: mit dem Laden warten
                elif e.get('jetzt') in PASST.get((sw, z.get('wort')), ()) and not (z.get('wort') == 'frei' and {'entladen_max_w', 'laden_max_w'} & set(z.get('zusatz') or {})):   # frei mit Grenze ist nicht frei
                    s = satz(g, e, ab, tz)
                else:
                    break
                if s is None:
                    break
                z['satz'] = s
                n += 1
    except Exception:   # noqa: BLE001
        pass
    return n


def spart(gemeinsam, geraet):
    """heisst Halten bei diesem Geraet gerade 'spart Strom auf'? Ohne gemeinsame Rechnung ja, wie bisher. Wirft nie."""
    try:
        return gemeinsam.get('status') != 'OK' or gemeinsam['geraete'][geraet]['weil'].get('art') in SPART
    except Exception:   # noqa: BLE001
        return True


def hinweis(gemeinsam):
    """Rueckfall: der bisherige Plan gilt, jedes Geraet einzeln gerechnet. Kein Alarm, nur ein Satz (das Alter setzt die Seite aus stand). Wirft nie."""
    try:
        if not isinstance(gemeinsam, dict):
            return None
        a = [(n, ' '.join(d['grund'].split()).rstrip('.')[:140] if isinstance(d.get('grund'), str) else '') for n, d in (('Akkus', gemeinsam), ('W\u00e4rme', gemeinsam.get('waerme')))
             if isinstance(d, dict) and d.get('status') == 'RUECKFALL']   # WAERME_MELDEN_V1: Akkus und Waerme fallen je fuer sich aus
        if not a:
            return None
        g = a[0][1] if all(x[1] == a[0][1] for x in a) else '; '.join(x[1] for x in a if x[1])
        return 'Die App plant die ' + ' und die '.join(x[0] for x in a) + ' gerade nach den einfachen Regeln statt gemeinsam' + (': ' + g if g else '') + '.'
    except Exception:   # noqa: BLE001
        return None


# ---- Selbsttest ----
def _faelle():
    B = {'bis': '2026-12-24T17:00:00+01:00'}
    P = {'ct_jetzt': 19.2, 'ct_dann': 31.4}
    U = {'um': '2026-12-24T17:00:00+01:00'}
    f = lambda tun, art, w=None, **k: dict(dict(B, jetzt=tun, weil=dict(w or {}, art=art)), **k)
    return (
        ('halten', f('halten', 'spaeter_teurer', dict(P, **U)), 'Der Akku spart bis 17 Uhr Strom auf, weil Strom dann 31 statt 19 Cent kostet.'),
        ('teuer erst nach dem Ende', f('halten', 'spaeter_teurer', dict(P, um='2026-12-24T18:30:00+01:00')), 'Der Akku spart bis 17 Uhr Strom auf, weil Strom um 18:30 Uhr teurer ist (31 statt 19 Cent).'),
        ('teuer erst morgen', f('laden', 'spaeter_teurer', dict(P, um='2026-12-25T07:00:00+01:00')), 'Der Akku l\u00e4dt bis 17 Uhr, weil Strom morgen um 7 Uhr teurer ist (31 statt 19 Cent).'),
        ('bis uebermorgen', f('halten', 'spaeter_teurer', P, bis='2026-12-26T06:15:00+01:00'), 'Der Akku spart bis Samstag 6:15 Uhr Strom auf, weil Strom dann 31 statt 19 Cent kostet.'),
        ('gleich gerundet', f('halten', 'spaeter_teurer', {'ct_jetzt': 19.1, 'ct_dann': 19.4}), 'Der Akku spart bis 17 Uhr Strom auf, weil Strom dann 19,4 statt 19,1 Cent kostet.'),
        ('gleicher Preis: kein Grund', f('halten', 'spaeter_teurer', {'ct_jetzt': 19.11, 'ct_dann': 19.14}), 'Der Akku spart bis 17 Uhr Strom auf.'),
        ('naechste Woche', f('halten', 'spaeter_teurer', dict(P, um='2026-12-31T18:00:00+01:00')), 'Der Akku spart bis 17 Uhr Strom auf, weil Strom am 31. Dezember um 18 Uhr teurer ist (31 statt 19 Cent).'),
        ('ohne Preise', f('halten', 'spaeter_teurer'), 'Der Akku spart bis 17 Uhr Strom auf, weil Strom dann mehr kostet.'),
        ('ohne Zeiten', f('halten', 'spaeter_teurer', P, bis=None), 'Der Akku spart Strom auf, weil Strom sp\u00e4ter 31 statt 19 Cent kostet.'),
        ('Preis sinkt: kein Grund', f('halten', 'spaeter_teurer', {'ct_jetzt': 31.0, 'ct_dann': 19.0}), 'Der Akku spart bis 17 Uhr Strom auf.'),
        ('jetzt billig', f('laden', 'jetzt_billig', P), 'Der Akku l\u00e4dt bis 17 Uhr, weil Strom gerade nur 19 Cent kostet.'),
        ('jetzt billig, haelt', f('halten', 'jetzt_billig', P), 'Der Akku gibt bis 17 Uhr nichts ab, weil Strom gerade nur 19 Cent kostet.'),
        ('Preis unter null', f('laden', 'jetzt_billig', {'ct_jetzt': -2.3}), 'Der Akku l\u00e4dt bis 17 Uhr, weil Strom gerade nur minus 2 Cent kostet.'),
        ('jetzt billig ohne Preis', f('laden', 'jetzt_billig'), 'Der Akku l\u00e4dt bis 17 Uhr, weil Strom gerade g\u00fcnstig ist.'),
        ('billig beim Abgeben: kein Grund', f('liefern', 'jetzt_billig', P), 'Der Akku gibt bis 17 Uhr Strom ab.'),
        ('jetzt teuer', f('liefern', 'jetzt_teuer', {'ct_jetzt': 31.4, 'ct_dann': 19.2, 'um': '2026-12-24T22:00:00+01:00'}), 'Der Akku gibt bis 17 Uhr Strom ab, weil Strom gerade 31 Cent kostet, um 22 Uhr nur 19.'),
        ('Platz', f('halten', 'platz_fuer_sonne'), 'Der Akku wartet bis 17 Uhr mit dem Laden, damit Platz f\u00fcr Sonnenstrom bleibt.'),
        ('Grenze am Hausanschluss', dict(f('frei', 'anschluss'), kw=2.5), 'Der Akku versorgt das Haus, damit das Haus nicht zu viel auf einmal aus dem Netz zieht.'), ('Grenze beim Laden: kein Grund', f('laden', 'anschluss'), 'Der Akku l\u00e4dt bis 17 Uhr.'),
        ('jetzt teurer ohne spaeter', f('liefern', 'jetzt_teuer', {'ct_jetzt': 31.4}), 'Der Akku gibt bis 17 Uhr Strom ab, weil Strom gerade 31 Cent kostet.'),
        ('nichts noetig', f('halten', 'nichts_noetig'), 'Der Akku wird gerade nicht gebraucht.'), ('die Sonne laedt ihn', f('frei', 'platz_fuer_sonne'), 'Der Akku nimmt Sonnenstrom auf.'),
        ('die Sonne koennte ihn fuellen', dict(f('frei', 'platz_fuer_sonne'), kw=0.4), 'Der Akku versorgt das Haus, damit Platz f\u00fcr Sonnenstrom bleibt.'), ('gibt ab ohne Grund', dict(f('frei', None), kw=0.4), 'Der Akku versorgt das Haus.'),
        ('versorgt das Haus', f('frei', 'jetzt_teuer', {'ct_jetzt': 38.7, 'ct_dann': 17.0}), 'Der Akku versorgt das Haus, weil Strom gerade 39 Cent kostet, danach nur 17.'),
        ('frueheres Wort', f('frei', 'jetzt_teurer', {'ct_jetzt': 38.7, 'ct_dann': 17.0}), 'Der Akku versorgt das Haus, weil Strom gerade 39 Cent kostet, danach nur 17.'),
        ('versorgt das Haus, spaeter teurer: kein Grund', f('frei', 'jetzt_teuer', {'ct_jetzt': 34.9, 'ct_dann': 44.7}), 'Der Akku versorgt das Haus.'),
        ('teuer vor dem Ende', f('halten', 'spaeter_teurer', dict(P, um='2026-12-24T16:00:00+01:00')), 'Der Akku spart bis 16 Uhr Strom auf, weil Strom dann 31 statt 19 Cent kostet.'),
        ('Platz, gibt ab', f('liefern', 'platz_fuer_sonne'), 'Der Akku gibt bis 17 Uhr Strom ab, damit Platz f\u00fcr Sonnenstrom bleibt.'),
        ('Vorrat', f('frei', 'vorrat_reicht', {'um': '2026-12-25T07:00:00+01:00'}), 'Der Akku versorgt das Haus, der Vorrat reicht bis morgen 7 Uhr.'),
        ('Vorrat, gibt ab', f('liefern', 'vorrat_reicht'), 'Der Akku gibt Strom ab, der Vorrat reicht.'),
        ('leer', f('halten', 'leer'), 'Der Akku ist leer.'), ('voll', f('frei', 'voll'), 'Der Akku ist voll.'),
        ('leer beim Abgeben: kein Grund', f('liefern', 'leer'), 'Der Akku gibt bis 17 Uhr Strom ab.'),
        ('Mitternacht', f('halten', 'spaeter_teurer', dict(P, um='2026-12-25T00:00:00+01:00'), bis='2026-12-25T00:00:00+01:00'), 'Der Akku spart bis Mitternacht Strom auf, weil Strom dann 31 statt 19 Cent kostet.'),
        ('teuer um Mitternacht', f('laden', 'spaeter_teurer', dict(P, um='2026-12-25T00:00:00+01:00')), 'Der Akku l\u00e4dt bis 17 Uhr, weil Strom um Mitternacht teurer ist (31 statt 19 Cent).'),
        ('leer, laedt', f('laden', 'leer'), 'Der Akku l\u00e4dt bis 17 Uhr, weil er leer ist.'),
        ('Reserve', f('halten', 'reserve'), 'Der Akku gibt nichts ab, der Rest ist die Reserve.'),
        ('Reserve fuellen', f('laden', 'reserve'), 'Der Akku l\u00e4dt, bis die Reserve wieder da ist.'),
        ('nur jetzt', {'jetzt': 'frei'}, 'Der Akku arbeitet von selbst.'),
        ('unbekannte Art', f('halten', 'mondphase'), 'Der Akku spart bis 17 Uhr Strom auf.'),
        ('Zahlen kaputt', f('laden', 'spaeter_teurer', {'ct_jetzt': float('nan'), 'ct_dann': True, 'um': 'x'}, bis=7), 'Der Akku l\u00e4dt, weil Strom sp\u00e4ter mehr kostet.'),
        ('Preis ist keine Zahl', f('halten', 'spaeter_teurer', {'ct_jetzt': 19.0, 'ct_dann': float('inf')}), 'Der Akku spart bis 17 Uhr Strom auf, weil Strom dann mehr kostet.'),
        ('Ende vorbei', f('halten', 'spaeter_teurer', P, bis='2026-12-24T11:00:00+01:00'), 'Der Akku spart Strom auf, weil Strom sp\u00e4ter 31 statt 19 Cent kostet.'),
        ('Platz beim Laden: kein Grund', f('laden', 'platz_fuer_sonne'), 'Der Akku l\u00e4dt bis 17 Uhr.'),
        ('ohne jetzt', {'bis': B['bis']}, None), ('fremdes jetzt', {'jetzt': 'huepfen'}, None), ('kein Objekt', 'x', None), ('nichts', None, None))


def selbsttest():
    bad = [0, 0]

    def ck(ok, name):
        bad[0 if ok else 1] += 1
        print('%s %s' % ('OK  ' if ok else 'FEHL', name))
    j = dt.datetime.fromisoformat('2026-12-24T12:00:00+01:00')
    for name, e, soll in _faelle():
        s = satz('hausakku', e, j)
        ck(s == soll, '%s: %s' % (name, s))
    alle = []
    for tun in ('frei', 'halten', 'laden', 'liefern'):
        for art in ('spaeter_teurer', 'jetzt_teuer', 'jetzt_billig', 'platz_fuer_sonne', 'vorrat_reicht', 'leer', 'voll', 'reserve', 'nichts_noetig', 'anschluss', None):
            for ct in ({}, {'ct_jetzt': 19.0, 'ct_dann': 31.0}, {'ct_jetzt': 31.0, 'ct_dann': 19.0}, {'ct_jetzt': -12.34, 'ct_dann': 131.0}):
                for bis in (None, '2026-12-24T12:00:00+01:00', '2026-12-24T17:15:00+01:00', '2026-12-31T17:15:00+01:00'):
                    for um in (None, '2026-12-24T17:15:00+01:00', '2026-12-30T17:45:00+01:00'):
                        for g in ('hausakku', 'zusatzakku', 'ding_x'):
                            alle.append(satz(g, {'jetzt': tun, 'bis': bis, 'weil': dict(ct, art=art, um=um)}, j))
    ck(all(isinstance(s, str) and s.endswith('.') and len(s) <= MAX and '  ' not in s and 'None' not in s and '_' not in s for s in alle), 'jede Verbindung gibt einen ganzen Satz (%d, laengster %d Zeichen)' % (len(alle), max(map(len, alle))))
    from basis import stelljournal as SJ
    ck(all(SJ.grund_text(s) == s for s in set(alle)), 'der Verlauf und der Zeitplan geben jeden Satz unveraendert weiter')
    try:
        import klartext as KT
        ck(all(KT.schoen(s) == s for s in set(alle)), 'jeder Satz steht schon in der Wortliste (klartext.schoen aendert nichts)')
    except ImportError:
        print('--   klartext.py nicht da, Wortliste nicht geprueft')
    zl = lambda *w: [{'ab': '2026-12-24T%02d:%02d:00+01:00' % (12 + i // 4, i % 4 * 15), 'bis': None, 'wort': x, 'grund': {'laden': 'a', 'entladen': 'b'}} for i, x in enumerate(w)]
    G = lambda e, st='OK': {'status': st, 'geraete': {'hausakku': e, 'zusatzakku': e}}
    H = {'jetzt': 'halten', 'bis': '2026-12-24T12:30:00+01:00', 'weil': {'art': 'leer'}}
    hat = lambda S, sw='hausakku': [('satz' in z) for z in S[sw]['zeilen']]
    S = {'hausakku': {'zeilen': zl('halten', 'halten', 'halten')}, 'd2': {'zeilen': zl('halten', 'frei')}}
    ck(eintragen(S, G(H)) == 3 and hat(S) == [True, True, False] and hat(S, 'd2') == [True, False], 'der Satz steht an den Zeilen bis zum Ende der Entscheidung, nicht dahinter')
    ck(S['hausakku']['zeilen'][0]['grund'] == {'laden': 'a', 'entladen': 'b'} and S['d2']['zeilen'][0]['satz'] == 'Der Zusatzakku ist leer.', 'der Grund der Zeile bleibt, wie ihn die Treiber pruefen')
    S = {'hausakku': {'zeilen': zl('frei', 'halten')}}
    ck(eintragen(S, G(H)) == 0 and hat(S) == [False, False], 'gestellt wird etwas anderes als entschieden: kein Satz')
    S = {'hausakku': {'zeilen': zl('halten', 'halten')}}
    ck(eintragen(S, G(dict(H, bis=None))) == 1 and hat(S) == [True, False], 'ohne Ende gilt der Satz nur fuer die erste Zeile')
    S = {'hausakku': {'zeilen': zl('halten')}}
    ck(eintragen(S, G(H, 'RUECKFALL')) == 0 and eintragen(S, None) == 0 and eintragen(None, G(H)) == 0 and eintragen(S, {'status': 'OK', 'geraete': []}) == 0 and hat(S) == [False], 'Rueckfall, fehlend oder kaputt: der bisherige Grund bleibt')
    ck(hinweis({'status': 'RUECKFALL', 'grund': 'die Rechnung wurde nicht rechtzeitig fertig.'}) == 'Die App plant die Akkus gerade nach den einfachen Regeln statt gemeinsam: die Rechnung wurde nicht rechtzeitig fertig.'
       and hinweis({'status': 'RUECKFALL', 'grund': None}) == 'Die App plant die Akkus gerade nach den einfachen Regeln statt gemeinsam.' and hinweis({'status': 'OK'}) is None and hinweis(None) is None, 'Hinweis nur beim Rueckfall')
    W = lambda st, g=None, **x: hinweis(dict(x, waerme={'status': st, 'grund': g}))
    ck([W('RUECKFALL', 'x', status='OK'), W('RUECKFALL', 'x', status='RUECKFALL', grund='x'), W('RUECKFALL', 'y', status='RUECKFALL', grund='x'), W('WIE_HEUTE', 'x', status='AUS'), W('WIE_HEUTE', 'y', status='RUECKFALL', grund='x')]
       == ['Die App plant die W\u00e4rme gerade nach den einfachen Regeln statt gemeinsam: x.', 'Die App plant die Akkus und die W\u00e4rme gerade nach den einfachen Regeln statt gemeinsam: x.',
           'Die App plant die Akkus und die W\u00e4rme gerade nach den einfachen Regeln statt gemeinsam: x; y.', None, 'Die App plant die Akkus gerade nach den einfachen Regeln statt gemeinsam: x.'], 'die Waerme faellt fuer sich aus, ein gleicher Grund steht einmal')
    from zoneinfo import ZoneInfo
    B_ = ZoneInfo('Europe/Berlin')
    ck(satz('hausakku', {'jetzt': 'halten', 'bis': '2026-12-24T23:30:00+00:00', 'weil': {'art': 'spaeter_teurer'}}, j, B_) == 'Der Akku spart bis morgen 0:30 Uhr Strom auf, weil Strom dann mehr kostet.'
       and satz('hausakku', {'jetzt': 'halten', 'bis': '2026-07-01T15:00:00+00:00'}, '2026-07-01T10:00:00+00:00', B_) == 'Der Akku spart bis 17 Uhr Strom auf.', 'Weltzeit wird Ortszeit, Winter und Sommer')
    W_ = lambda w, e, sw='hausakku', st=None, **x: (lambda S: (eintragen(S, dict(G(e), stand=st)), S[sw]['zeilen'][0].get('satz'))[1])({sw: {'zeilen': [dict(zl(w)[0], zusatz=x)]}})
    E_ = lambda tun, art, **k: {'jetzt': tun, 'bis': '2026-12-24T17:00:00+01:00', 'weil': dict(k, art=art)}
    ck([W_('nicht_laden', E_('halten', 'spaeter_teurer')), W_('nicht_laden', E_('frei', 'vorrat_reicht')), W_('frei', E_('laden', 'jetzt_billig')), W_('halten', E_('laden', 'jetzt_billig'), 'd2'),
        W_('frei', E_('frei', 'vorrat_reicht'), entladen_max_w=1500), W_('frei', E_('frei', 'vorrat_reicht'), laden_max_w=900), W_('frei', E_('frei', 'vorrat_reicht'), st='2026-12-23T01:00:00+01:00')] == [None] * 7,
       'kein Satz, der dem Gestellten widerspricht oder aus einem alten Plan stammt')
    ck([W_('nicht_laden', E_(t_, 'platz_fuer_sonne')) for t_ in ('halten', 'frei', 'liefern')] == ['Der Akku wartet bis 17 Uhr mit dem Laden, damit Platz f\u00fcr Sonnenstrom bleibt.', None, None]
       and W_('frei', E_('frei', 'vorrat_reicht'), st='2026-12-24T11:45:00+01:00') == 'Der Akku versorgt das Haus, der Vorrat reicht.', 'nicht laden heisst: er wartet mit dem Laden')
    ck([spart(G({'weil': {'art': a_}}), 'hausakku') for a_ in ('spaeter_teurer', None, 'leer', 'reserve', 'platz_fuer_sonne')] == [True, True, False, False, False] and spart(None, 'hausakku') and spart(G({'weil': {'art': 'leer'}}, 'RUECKFALL'), 'hausakku'), 'spart Strom auf nur, wenn das der Grund ist')
    print('GEMEINSAM_TEXT %d OK, %d FEHL' % tuple(bad))
    return 1 if bad[1] else 0


MUTANTEN = (   # --mutanten: jede muss den Selbsttest rot machen
    ("sinkender Preis bleibt ein Grund", "if b > a else None", "if True else None"), ("gleicher Preis bleibt ein Grund", "round(a, 1) == round(b, 1)", "False"),
    ("Preise vertauscht", "tuple(_cent(b, a))", "tuple(_cent(a, b))"), ("vergangenes Ende bleibt stehen", "bis is not None and bis <= jetzt", "False"),
    ("Satz fuer etwas anderes als gestellt", "e.get('jetzt') in PASST.get((sw, z.get('wort')), ())", "True"), ("Satz ueber das Ende hinaus", "bis is not None and ab >= bis or", "False or"),
    ("Satz ohne Ende an jeder Zeile", "i and bis is None or", "False or"), ("Satz auch beim Rueckfall", "or gemeinsam.get('status') != 'OK'", ""),
    ("Hinweis auch ohne Rueckfall", "and d.get('status') == 'RUECKFALL'", ""), ("Waerme faellt still aus", ", ('W\\u00e4rme', gemeinsam.get('waerme'))", ","), ("Grund der Zeile ueberschrieben", "z['satz'] = s", "z['satz'] = z['grund'] = s"),
    ("morgen ohne Tag", "'morgen ' if n == 1 else", ""), ("Laden, damit Platz bleibt", "art == 'platz_fuer_sonne' and tun in ('halten', 'liefern')", "art == 'platz_fuer_sonne'"),
    ("Grenze am Anschluss beim Laden", "art == 'anschluss' and tun in ('liefern', 'frei')", "art == 'anschluss'"),
    ("billig beim Abgeben", "art == 'jetzt_billig' and tun in ('halten', 'laden')", "art == 'jetzt_billig'"), ("NaN ist eine Zahl", "math.isfinite(x) else None", "True else None"),
    ("Weltzeit bleibt Weltzeit", "t if tz is None else t.astimezone(tz)", "t"), ("frei mit Grenze gilt als frei", "{'entladen_max_w', 'laden_max_w'} & set(z.get('zusatz') or {})", "False"),
    ("frueheres Wort unbekannt", "w = dict(w, art='jetzt_teuer')", "pass"), ("Ende der Entscheidung als Ende des Vorrats", "_uhr(um, jetzt) if um is not None else '')   #", "_uhr(um or bis, jetzt) if um or bis else '')   #"),
    ("alter Plan", "> ALT_S + i * 900", "> 9e9"), ("spart immer", "in SPART", "is not 0"))


def mutanten():
    import os
    import subprocess
    import tempfile
    s, w, gut = open(__file__, encoding='ascii').read(), os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 0
    kopf, fuss = s.split('\nMUTANTEN = (', 1)
    for name, alt, neu in MUTANTEN:
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, 'm.py')
            open(p, 'w', encoding='ascii').write(kopf.replace(alt, neu) + '\nMUTANTEN = (' + fuss)
            r = subprocess.run([sys.executable, '-B', p, '--selbsttest'], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=w)) if kopf.count(alt) == 1 else None
        rot = r is not None and r.returncode == 1 and 'FEHL' in r.stdout
        gut += rot
        print('%s %s%s' % ('OK  ' if rot else 'FEHL', name, '' if r is not None else ': Anker %d mal' % kopf.count(alt)))
    print('MUTANTEN %d von %d rot' % (gut, len(MUTANTEN)))
    return 0 if gut == len(MUTANTEN) else 1


if __name__ == '__main__':
    import os
    if '--mutanten' in sys.argv:
        sys.exit(mutanten())
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 0)
