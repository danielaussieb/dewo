# -*- coding: ascii -*-
"""basis/uebernahme.py -- UEBERNAHME_V1 (19.12.2026, Paket 20a P1): die Regel des Uebernehmens (Entwurf der Einrichtung -> Standort) als eine
Quelle fuer den Rechner und die App. Die Funktionen uebernehmen, nicht_scharf_bauen, bestanden_tests, stellen_im_entwurf, stellen_entities,
_form und die Klasse EntwurfAbgelehnt sind woertlich die aus werkzeug/einrichtung.py (EINRICHTUNG_V14/UEBERNEHMEN_V7) -- das Gate
uebernahme_gleich (ein/claude/uebernahme_gleich.py) vergleicht sie Knoten fuer Knoten (AST), dazu die Konstanten. Neu nur
uebernehmen_app(): der Weg der App ohne Rechner (Motor POST /api/v1/standort aktion entwurf_uebernehmen): Basis + Entwurf -> neue Basis mit
nicht_scharf, rein bis auf das Lesen der Testberichte; geschrieben wird im Motor (Sicherung, atomar, merge_app, pruefe).
Aufruf: python3 -B basis/uebernahme.py --selbsttest -> letzte Zeile 'UEBERNAHME_SELBSTTEST n ok / m FEHL'.
"""
import copy
import json
import os
import re

VERSION = 'UEBERNAHME_V5'   # V5 (VON_VORN_V1, 26.12.2026): von_vorn. V4 (HAUSBILD_V1, 22.12.2026): nur_gezeigt. V3 (KENNWERT_WEG_V1, 22.12.2026): kennwerte_geaendert. V2 (FEHLT_HIER_V1, ANTWORTEN_V1, NORM_UEBERNEHMEN_V1, 21.12.2026): fehlt_hier, antworten, normierung
ENTWURF_STRENG = True
TEST_FASSUNG = 'STELLWEG_TEST_V1'
TEST_TAGE = 30
STELLER_TEXT = {'eigen': 'Die App', 'evcc': 'evcc', 'niemand': 'Niemand, nur messen'}
OHNE_TEST_GRUND = 'ohne bestandenen Stellweg-Test (Steller %s)'
KEIN_TEST_GRUND = 'f\u00fcr den Steller %s gibt es keinen Stellweg-Test'
STELLEN_ART = 'entity'
STELLEN_VOR = 'ding_'
STELLEN_STELLER = 'ha_profil'
STELLEN_STELLER_TEXT = 'Die App, \u00fcber Home Assistant'
GLEICH_MIT_EINRICHTUNG = ('ENTWURF_STRENG', 'TEST_FASSUNG', 'TEST_TAGE', 'STELLER_TEXT', 'OHNE_TEST_GRUND', 'KEIN_TEST_GRUND', 'STELLEN_ART',
                          'STELLEN_VOR', 'STELLEN_STELLER', 'ZIEL_VORGABE_GLEICH', 'STELLEN_STELLER_TEXT')
FUNKTIONEN_WIE_EINRICHTUNG = ('stellen_im_entwurf', 'stellen_entities', 'nicht_scharf_bauen', 'bestanden_tests', '_form', 'EntwurfAbgelehnt', 'uebernehmen')

def stellen_im_entwurf(S):
    """EINRICHTUNG_V14: die Stellwege je Geraet im Standort/Entwurf S -> {name ding_<id>: (Text des Dings, Eintrag stellweg, Steller)} fuer jedes Ding
    mit einem Eintrag stellweg (Steller = Eintrag stellwege, sonst niemand). Rein."""
    SW = S.get('stellwege') if isinstance(S.get('stellwege'), dict) else {}
    R = {}
    for d in S.get('dinge') or []:
        if isinstance(d, dict) and isinstance(d.get('stellweg'), dict) and isinstance(d.get('id'), str):
            n = STELLEN_VOR + d['id']
            R[n] = (str(d.get('text') or '').strip() or 'Ger\u00e4t', d['stellweg'], SW.get(n, 'niemand'))
    return R


def stellen_entities(S):
    """UEBERNEHMEN_V7 TEST_ENTITY_V1: -> {ding_<id>: Entity} der Stellwege je Geraet im Standort/Entwurf S. Rein."""
    return {n: b.get('entity') for n, (_t, b, _s) in stellen_im_entwurf(S).items()}


def nicht_scharf_bauen(KAT, ns0, nse, sw_alt, sw_neu, bestanden, ent_alt=None, ent_neu=None):
    """UEBERNEHMEN_V6 NICHT_SCHARF_V1: der Eintrag nicht_scharf des neuen Standorts -> (NS, Unterschiede). Rein. Je Stellweg des Katalogs mit einem Steller
    ausser niemand am neuen Standort (sw_neu): (1) steht er im Entwurf (nse, Frage nach dem zweiten Schreiber) -> dessen Grund; (2) stellt er schon heute mit
    demselben Steller und ist dort nicht 'nicht scharf' (sw_alt, ns0) -> bleibt, wie er ist (scharf wurde er auf dem Weg von heute); (3) kein Stellweg-Test fuer
    diesen Steller (Katalog test) -> KEIN_TEST_GRUND; (4) kein bestandener Test (bestanden = {(stellweg, steller)}) -> OHNE_TEST_GRUND. Ein Steller None
    (unlesbar) zaehlt nicht -- pruefe() nennt ihn."""
    KS = KAT.get('stellwege') if isinstance(KAT.get('stellwege'), dict) else {}
    if ns0 is not None and not isinstance(ns0, dict):   # Zweitpruefer e1812b: ein kaputter Eintrag zaehlt streng -- kein Stellweg gilt als bisher scharf
        ns0 = {a_: 'Eintrag nicht_scharf kaputt' for a_ in KS}
    ns0 = ns0 if isinstance(ns0, dict) else {}
    nse = nse if isinstance(nse, dict) else {}
    NS = {}
    SA = KAT.get('stellweg_arten') if isinstance(KAT.get('stellweg_arten'), dict) else {}   # UEBERNEHMEN_V7 STELLEN_FRAGE_V1: dazu die Stellwege je Geraet (ding_<id>)
    dn = sorted(a for a in (sw_neu or {}) if isinstance(a, str) and a.startswith(STELLEN_VOR) and a not in KS)
    sw_alt = {k_: v_ for k_, v_ in (sw_alt or {}).items() if k_ not in dn or ((ent_alt or {}).get(k_) is not None and (ent_alt or {}).get(k_) == (ent_neu or {}).get(k_))}   # TEST_ENTITY_V1: 'stellt schon heute' gilt fuer einen Stellweg je Geraet nur mit derselben Entity (ent_alt, ent_neu = stellen_entities)
    for a in sorted(KS) + dn:
        st = (sw_neu or {}).get(a)
        if st is None or st == 'niemand':
            continue
        g = nse.get(a)
        if isinstance(g, str) and g.strip():
            NS[a] = g; continue
        if (sw_alt or {}).get(a) == st and a not in ns0:
            continue
        xa = KS[a] if a in KS else SA.get(STELLEN_ART)
        t = xa.get('test') if isinstance(xa, dict) else None
        tx = STELLEN_STELLER_TEXT if a in dn and st == STELLEN_STELLER else STELLER_TEXT.get(st, st)
        if not isinstance(t, list) or st not in t:
            NS[a] = KEIN_TEST_GRUND % tx
        elif (a, st) not in (bestanden or set()):
            NS[a] = OHNE_TEST_GRUND % tx
    U = [('nicht scharf dazu' if a not in ns0 else 'nicht scharf anders', a) for a in sorted(NS) if str(ns0.get(a)).replace('Diese Steuerung', 'Die App') != NS[a]]   # derselbe Grund im Wortlaut vor V33
    U += [('nicht scharf weg', a) for a in sorted(ns0) if a not in NS]
    return NS, U


def bestanden_tests(home, jetzt, entities=None):
    """UEBERNEHMEN_V6: -> {(stellweg, steller)} der bestandenen Stellweg-Tests in ~/einrichtung/stellweg_test (derselbe Vertrag wie stellweg_fehlt)."""
    import glob
    gut = set()
    for q in sorted(glob.glob(os.path.join(home, 'einrichtung', 'stellweg_test', '*.json'))):
        try:
            if os.path.islink(q) or not os.path.isfile(q):
                continue
            alter = jetzt - os.stat(q).st_mtime
            B = json.loads(open(q, 'rb').read().decode('utf-8'))
        except (OSError, ValueError):
            continue
        if (isinstance(B, dict) and B.get('fassung') == TEST_FASSUNG and B.get('ergebnis') == 'bestanden' and isinstance(B.get('stellweg'), str)
                and isinstance(B.get('steller'), str) and -300 <= alter <= TEST_TAGE * 86400):
            if B['stellweg'].startswith(STELLEN_VOR) and (not isinstance(entities, dict) or not isinstance(B.get('entity'), str) or B['entity'] != entities.get(B['stellweg'])):
                continue   # TEST_ENTITY_V1 (Zweitpruefer e5912c SOLL 2): ein Stellweg je Geraet ist nur mit der Entity getestet, die er heute traegt
            gut.add((B['stellweg'], B['steller']))
    return gut


def _form(x):
    """ABLEHN_TEXT_V1: die JSON-Form eines Werts im Klartext (fuer Ablehnungen; nie der Wert selbst)"""
    if x is None:
        return 'leer (null)'
    if isinstance(x, bool):
        return 'ein Wahrheitswert (true/false)'
    if isinstance(x, (int, float)):
        return 'eine Zahl'
    if isinstance(x, str):
        return 'ein Text'
    if isinstance(x, list):
        return 'eine Liste'
    if isinstance(x, dict):
        return 'ein Objekt'
    return 'kein JSON-Wert'


class EntwurfAbgelehnt(ValueError):
    """ENTWURF_STRENG_V1 (UEBERNEHMEN_V4): der Entwurf traegt etwas, das das Uebernehmen nicht nehmen kann -- abgelehnt (CLI rc 1), nie still weggelassen."""


# VORGABE_GLEICH_V1 (24.12.2026): fehlt eines dieser Ziele, rechnet die App mit der Vorgabe; steht sie danach ausdruecklich da, aendert sich nichts. Ohne wp_quelle: das
# lesen grundlast.py und der Heizlerner ohne die Vorgabe
ZIEL_VORGABE_GLEICH = ('optimierung', 'netz_fuer_wp', 'preis_prognose', 'akku_laden', 'akku_zellart', 'heizkurve_selbst')


def uebernehmen(S0, SE, KAT):
    """UEBERNEHMEN_V1: Standort S0 (anlage.json) + Entwurf SE -> (Standort S, Unterschiede [(art, schluessel)]). Rein. Regel: Kopf (--uebernehmen)."""
    import copy
    K = KAT['eintraege']
    pf = {(e.get('platz'), e.get('feld')): k for k, e in K.items() if e.get('gruppe') == 'rolle' and e.get('platz')}
    PLE = {d['platz']: d for d in SE.get('dinge') or [] if isinstance(d, dict) and d.get('platz')}
    dp = [p for p in PLE if sum(1 for d in SE.get('dinge') or [] if isinstance(d, dict) and d.get('platz') == p) > 1]
    if dp:   # V2 (Nacht 8 Fund 10): nie still der letzte
        raise ValueError('Entwurf: Platz doppelt: %s' % ', '.join(sorted(dp)))
    if ENTWURF_STRENG:   # ENTWURF_STRENG_V1: falsche Form wird abgelehnt, nie still uebergangen
        if 'ohne_vorlage' in SE and not (isinstance(SE['ohne_vorlage'], list) and all(isinstance(k_, str) for k_ in SE['ohne_vorlage'])):
            ov_ = SE['ohne_vorlage']   # ABLEHN_TEXT_V1: die Form im Klartext
            raise EntwurfAbgelehnt('Entwurf: ohne_vorlage %s -- erwartet ist eine Liste von Katalog-Schluesseln (Texte); abgelehnt, nie still uebergangen' % (
                ('ist eine Liste, aber Eintrag %d ist %s' % next((i_ + 1, _form(k_)) for i_, k_ in enumerate(ov_) if not isinstance(k_, str)))
                if isinstance(ov_, list) else 'ist %s' % _form(ov_)))
        if 'stellwege' in SE and not isinstance(SE['stellwege'], dict):
            raise EntwurfAbgelehnt('Entwurf: stellwege ist %s -- erwartet ist ein Objekt {stellweg: steller}; abgelehnt, nie still uebergangen' % _form(SE['stellwege']))
        if 'nicht_scharf' in SE and not (isinstance(SE['nicht_scharf'], dict) and all(isinstance(v_, str) and v_.strip() for v_ in SE['nicht_scharf'].values())):   # UEBERNEHMEN_V6
            raise EntwurfAbgelehnt('Entwurf: nicht_scharf ist %s -- erwartet ist ein Objekt {stellweg: Grund}; abgelehnt, nie still uebergangen' % _form(SE['nicht_scharf']))
        if SE.get('kennwerte_geaendert') is not None and not (isinstance(SE['kennwerte_geaendert'], dict) and all(isinstance(p_, str) and isinstance(L_, list) and all(isinstance(k_, str) for k_ in L_) for p_, L_ in SE['kennwerte_geaendert'].items())):   # KENNWERT_WEG_V1
            raise EntwurfAbgelehnt('Entwurf: kennwerte_geaendert ist %s -- erwartet ist ein Objekt {platz: [kennwert]}; abgelehnt, nie still uebergangen' % _form(SE['kennwerte_geaendert']))
    kwg = SE['kennwerte_geaendert'] if isinstance(SE.get('kennwerte_geaendert'), dict) else {}
    U, D = [], []
    da = set()
    idmap = {}   # UEBERNEHMEN_V7 STELLEN_FRAGE_V1: id des Dings im Entwurf -> id am Standort (der Name ding_<id> folgt ihr)

    def _stellweg_an(n_, e_):
        if n_.get('stellweg') != e_['stellweg']:
            U.append(('Stellweg am Geraet dazu' if 'stellweg' not in n_ else 'Stellweg am Geraet anders', n_.get('id'))); n_['stellweg'] = copy.deepcopy(e_['stellweg'])
        idmap[e_.get('id')] = n_.get('id')
    kwk = lambda p_: ((KAT.get('plaetze') or {}).get(p_) or {}).get('kennwerte') if isinstance(((KAT.get('plaetze') or {}).get(p_) or {}).get('kennwerte'), dict) else {}   # V3: die Kennwerte, die der Katalog am Platz kennt
    for d in S0.get('dinge') or []:
        p = d.get('platz')
        if not p:
            D.append(copy.deepcopy(d)); continue
        if p not in PLE:
            U.append(('Platz weg', p))
            U += [('Kennwert weg', '%s.%s' % (p, k)) for k in sorted(d.get('kennwerte') or {})]
            continue
        n = copy.deepcopy(d); e = PLE[p]; da.add(p)
        n['rollen'] = copy.deepcopy(e.get('rollen') or {})
        for f in sorted(set(d.get('rollen') or {}) | set(n['rollen'])):
            a_, b_ = (d.get('rollen') or {}).get(f), n['rollen'].get(f)
            if a_ != b_:
                U.append(('Rolle dazu' if a_ is None else ('Rolle weg' if b_ is None else 'Rolle anders'), pf.get((p, f), '%s/%s' % (p, f))))
        if (e.get('kennwerte') or {}).get('schaltbar') is True and (n.get('kennwerte') or {}).get('schaltbar') is not True:
            n.setdefault('kennwerte', {})['schaltbar'] = True; U.append(('Kennwert dazu', '%s.schaltbar' % p))
        for kn in sorted(k_ for k_ in (e.get('kennwerte') or {}) if k_ in kwk(p)):   # V3: ein Kennwert des Katalogs aus dem Entwurf kommt dazu bzw. aendert sich; was der Entwurf nicht nennt, bleibt
            if kn not in (n.get('kennwerte') or {}) or n['kennwerte'][kn] != e['kennwerte'][kn]:
                U.append(('Kennwert dazu' if kn not in (n.get('kennwerte') or {}) else 'Kennwert anders', '%s.%s' % (p, kn)))
                n.setdefault('kennwerte', {})[kn] = copy.deepcopy(e['kennwerte'][kn])
        for kn in sorted(k_ for k_ in set(kwg.get(p) or ()) if k_ in kwk(p) and k_ not in (e.get('kennwerte') or {}) and k_ in (n.get('kennwerte') or {})):   # KENNWERT_WEG_V1: Neu konfigurieren hat ihn geaendert und nennt ihn nicht mehr -> er faellt
            del n['kennwerte'][kn]; U.append(('Kennwert weg', '%s.%s' % (p, kn)))
        if ENTWURF_STRENG:   # ENTWURF_STRENG_V1: ein Kennwert des Entwurfs, den das Uebernehmen nicht nimmt und der vom Standort abweicht, ginge still verloren
            weg_ = [k_ for k_ in sorted(e.get('kennwerte') or {}, key=str) if k_ not in kwk(p) and not (k_ == 'schaltbar' and e['kennwerte'][k_] is True)
                    and (k_ not in (d.get('kennwerte') or {}) or d['kennwerte'][k_] != e['kennwerte'][k_])]
            if weg_:
                raise EntwurfAbgelehnt('Entwurf: Kennwert %s kennt der Katalog am Platz nicht -- abgelehnt, nie still weggelassen' % ', '.join('%s: %s' % (p, k_) for k_ in weg_))
        if isinstance(e.get('stellweg'), dict):   # UEBERNEHMEN_V7: was der Entwurf nicht nennt, bleibt
            _stellweg_an(n, e)
        if isinstance(e.get('geraet'), dict) and any((n.get('geraet') or {}).get(k_) != v_ for k_, v_ in e['geraet'].items()):   # GERAET_PLATZ_V1 (22.12.2026, Zweitpr\u00fcfer am echten Motor): womit die App Akku oder W\u00e4rmepumpe stellt, kam nur beim ersten Mal an; danach blieb das alte oder gar keins
            alt_ = n.get('geraet') if isinstance(n.get('geraet'), dict) and n['geraet'].get('vorlage') == e['geraet'].get('vorlage') else {}
            U.append(('Geraet am Platz dazu' if not n.get('geraet') else 'Geraet am Platz anders', p)); n['geraet'] = dict(copy.deepcopy(alt_), **copy.deepcopy(e['geraet']))
        D.append(n)
    for p, e in PLE.items():
        if p not in da and not any(x.get('platz') == p for x in S0.get('dinge') or []):
            n = copy.deepcopy(e); i, j = n.get('id') or p, 2   # V2 (Nacht 8 Fund 11): die id bleibt eindeutig
            while n.get('id') in {x.get('id') for x in D} or not n.get('id'):
                n['id'] = '%s_%d' % (i, j); j += 1
            D.append(n); U.append(('Platz dazu', p))
            U += [('Rolle dazu', pf.get((p, f), '%s/%s' % (p, f))) for f in sorted(e.get('rollen') or {})]
            U += [('Kennwert dazu', '%s.%s' % (p, k_)) for k_ in sorted(e.get('kennwerte') or {})]   # V3: jede Aenderung steht in der Liste
            if isinstance(e.get('stellweg'), dict):   # UEBERNEHMEN_V7
                idmap[e.get('id')] = n['id']; U.append(('Stellweg am Geraet dazu', n['id']))
    alle = {x for d in D for v in (d.get('rollen') or {}).values() for x in (v if isinstance(v, list) else [v])}
    ids = {d.get('id') for d in D}
    for e in SE.get('dinge') or []:
        if not isinstance(e, dict) or e.get('platz'):
            continue
        w = (e.get('rollen') or {}).get('w')
        if w and w in alle and isinstance(e.get('stellweg'), dict):   # UEBERNEHMEN_V7: das Geraet steht schon am Standort -- sein Stellweg geht an dieses Ding
            z_ = next((d_ for d_ in D if (d_.get('rollen') or {}).get('w') == w), None)
            if z_ is None:
                raise EntwurfAbgelehnt('Entwurf: ein Stellweg am Geraet haengt an einer Leistung, die am Standort kein Geraet traegt -- abgelehnt, nie still weggelassen')
            _stellweg_an(z_, e)
        if not w or w in alle:
            continue
        n = copy.deepcopy(e); i, j = n.get('id') or 'geraet', 2
        while n.get('id') in ids or not n.get('id'):
            n['id'] = '%s_%d' % (i, j); j += 1
        ids.add(n['id']); alle.add(w); D.append(n); U.append(('Geraet ohne Platz dazu', n['id']))
        if isinstance(e.get('stellweg'), dict):   # UEBERNEHMEN_V7
            idmap[e.get('id')] = n['id']; U.append(('Stellweg am Geraet dazu', n['id']))
    S = copy.deepcopy(S0); S['dinge'] = D
    if S.get('entwurf') is not False:   # V2 (Nacht 8 Fund 12): nur die Marke true faellt, ein ausdrueckliches false bleibt
        S.pop('entwurf', None)
    for k in ('bausteine', 'ziele'):
        if isinstance(SE.get(k), dict) and SE[k] != S0.get(k):
            U += [('%s anders' % k.capitalize().rstrip('e'), x) for x in sorted(set(SE[k]) | set(S0.get(k) or {})) if SE[k].get(x) != (S0.get(k) or {}).get(x)
                  and not (k == 'ziele' and x in ZIEL_VORGABE_GLEICH and x not in (S0.get(k) or {}) and SE[k].get(x) == ((KAT.get('ziele') or {}).get(x) or {}).get('vorgabe'))]   # VORGABE_GLEICH_V1
            S[k] = copy.deepcopy(SE[k])
    # NORM_UEBERNEHMEN_V1: Vorzeichen und Umrechnung gehoeren zur Entity. Was der Entwurf nennt, gilt; vom Standort bleibt nur, wessen Entity dieselbe ist
    ent_ = lambda st, k_: next(((d_.get('rollen') or {}).get((K.get(k_) or {}).get('feld')) for d_ in st or [] if isinstance(d_, dict) and d_.get('platz') and d_.get('platz') == (K.get(k_) or {}).get('platz')), None)
    um = sorted(set(SE.get('umkehren') or []) | {x for x in S0.get('umkehren') or [] if ent_(S0.get('dinge'), x) == ent_(D, x)})
    if um != sorted(S0.get('umkehren') or []):
        U += [('umkehren dazu', x) for x in um if x not in (S0.get('umkehren') or [])] + [('umkehren weg', x) for x in sorted(S0.get('umkehren') or []) if x not in um]
        if um:
            S['umkehren'] = um
        else:
            S.pop('umkehren', None)
    no0, noe = S0.get('normierung'), SE.get('normierung')
    if ENTWURF_STRENG and noe is not None and not (isinstance(noe, dict) and all(isinstance(k_, str) and isinstance(f_, dict) for k_, f_ in noe.items())):
        raise EntwurfAbgelehnt('Entwurf: normierung ist %s -- erwartet ist ein Objekt {rolle: form}; abgelehnt, nie still uebergangen' % _form(noe))
    no0 = no0 if isinstance(no0, dict) else {}; noe = noe if isinstance(noe, dict) else {}
    no_ = {k_: f_ for k_, f_ in no0.items() if k_ not in noe and ent_(S0.get('dinge'), k_) == ent_(D, k_)}
    for k_, f_ in noe.items():
        no_[k_] = copy.deepcopy(f_)
        war_ = no0[k_].get('quelle') if isinstance(no0.get(k_), dict) and no0[k_].get('umkehren') is True else (ent_(S0.get('dinge'), k_) if k_ in (S0.get('umkehren') or []) else None)
        if war_ is not None and war_ == f_.get('quelle') and 'umkehren' not in f_:   # RICHTUNG_V1: sagt der Entwurf es selbst, gilt das -- derselbe Zaehler: sein Vorzeichen bleibt gedreht (auch wenn er jetzt in kW misst)
            no_[k_]['umkehren'] = True
    if no_ != no0:
        U += [('Umrechnung dazu' if k_ not in no0 else ('Umrechnung weg' if k_ not in no_ else 'Umrechnung anders'), k_) for k_ in sorted(set(no0) | set(no_)) if no0.get(k_) != no_.get(k_)]
        if no_:
            S['normierung'] = no_
        else:
            S.pop('normierung', None)
    # V3 stellwege: je Stellweg mit Frage (adapter mit Baustein und stellwege.<name> im Katalog) sagt der Entwurf mit Baustein und Eintrag, wer stellt -- kein
    #    Eintrag dort heisst Vorgabe oder niemand, ein Eintrag des Standorts faellt dann (genannt); Eintraege anderer Stellwege bleiben
    sw0, swe = S0.get('stellwege'), SE.get('stellwege')
    if isinstance(swe, dict) and idmap:   # UEBERNEHMEN_V7: ding_<id im Entwurf> -> ding_<id am Standort>
        swe = {(STELLEN_VOR + idmap[a_[len(STELLEN_VOR):]]) if isinstance(a_, str) and a_.startswith(STELLEN_VOR) and a_[len(STELLEN_VOR):] in idmap else a_: v_ for a_, v_ in swe.items()}
    if (sw0 is None or isinstance(sw0, dict)) and (swe is None or isinstance(swe, dict)):
        AD = KAT.get('adapter') if isinstance(KAT.get('adapter'), dict) else {}
        KS = KAT.get('stellwege') if isinstance(KAT.get('stellwege'), dict) else {}
        gefragt = {a for a, x in AD.items() if isinstance(x, dict) and x.get('baustein') is not None and a in KS} if isinstance(SE.get('bausteine'), dict) else set()
        pl0, pl = ({d.get('platz') for d in x if isinstance(d, dict)} for x in (S0.get('dinge') or [], S.get('dinge') or []))
        fort = {a for a, x in KS.items() if isinstance(x, dict) and x.get('platz') in pl0 - pl}   # TEIL_WEG_V1 (27.12.2026, Durchgang ohne Vorwissen): faellt das Teil weg, stellt dort niemand mehr
        id0, id1 = ({d.get('id') for d in x if isinstance(d, dict)} for x in (S0.get('dinge') or [], S.get('dinge') or []))
        fort |= {STELLEN_VOR + i for i in id0 - id1 if isinstance(i, str)}   # auch das Geraet mit eigenem Stellweg: sonst lehnt pruefe() die ganze Uebernahme ab
        sw = dict(sw0 or {})
        for a in sorted(set(sw0 or {}) | set(swe or {})):
            if a in (swe or {}):
                if a not in sw or sw[a] != swe[a]:
                    U.append(('Stellweg dazu' if a not in sw else 'Stellweg anders', a)); sw[a] = copy.deepcopy(swe[a])
            elif a in gefragt or a in fort:
                U.append(('Stellweg weg', a)); sw.pop(a)
        if sw != (sw0 or {}):
            if sw:
                S['stellwege'] = sw
            else:
                S.pop('stellwege', None)
    # V3 ohne_vorlage: Standort und Entwurf zusammen (eine erklaerte Vorlage, die es inzwischen gibt, wird einfach wieder gelesen -- nie still verloren)
    ov0, ove = S0.get('ohne_vorlage'), SE.get('ohne_vorlage')
    if (ov0 is None or isinstance(ov0, list)) and isinstance(ove, list):
        neu_ = sorted({k_ for k_ in ove if isinstance(k_, str) and k_ not in (ov0 or [])})
        if neu_:
            U += [('ohne_vorlage dazu', k_) for k_ in neu_]
            S['ohne_vorlage'] = list(ov0 or []) + neu_
    fh0, fhe = S0.get('fehlt_hier'), SE.get('fehlt_hier')   # FEHLT_HIER_V1: was es hier nicht gibt -- Entwurf und Standort zusammen, solange der Platz steht und die Rolle leer ist
    if ENTWURF_STRENG and fhe is not None and not (isinstance(fhe, list) and all(isinstance(k_, str) for k_ in fhe)):
        raise EntwurfAbgelehnt('Entwurf: fehlt_hier ist %s -- erwartet ist eine Liste von Katalog-Schluesseln (Texte); abgelehnt, nie still uebergangen' % _form(fhe))
    dp_ = {d.get('platz'): d for d in D if d.get('platz')}
    fh_ = {k_ for k_ in set(fh0 if isinstance(fh0, list) else []) | set(fhe or []) if isinstance(k_, str) and (K.get(k_) or {}).get('platz') in dp_
           and not (dp_[K[k_]['platz']].get('rollen') or {}).get(K[k_].get('feld'))}
    # vom Standort bleibt nur, ohne was der neue Standort noch rechnet (der Puffer faellt weg: sein Fuehler an der Waermepumpe auch) -- sonst lehnte pruefe() ab
    wert_ = lambda k_: (dp_.get((K.get(k_) or {}).get('platz')) or {}).get('rollen', {}).get((K.get(k_) or {}).get('feld'))
    fh_ = sorted(k_ for k_ in fh_ if k_ in (fhe or []) or ((K[k_].get('pflicht_mit_platz') is None or K[k_]['pflicht_mit_platz'] in dp_) and isinstance(K[k_].get('fehlt'), dict)
                 and (K[k_]['fehlt'].get('ohne_platz') is None or any(wert_(y_) for y_ in K[k_]['fehlt'].get('ersatz') or []))))
    if fh_ != (fh0 or []):
        U += [('fehlt hier dazu', k_) for k_ in fh_ if k_ not in (fh0 or [])] + [('fehlt hier weg', k_) for k_ in (fh0 or []) if k_ not in fh_]
        if fh_:
            S['fehlt_hier'] = fh_
        else:
            S.pop('fehlt_hier', None)
    if SE.get('antworten') != S0.get('antworten'):   # ANTWORTEN_V1: die Antworten gehoeren zum Entwurf -- nennt er keine, sind die alten ueberholt
        if ENTWURF_STRENG and SE.get('antworten') is not None and not (isinstance(SE['antworten'], dict) and all(isinstance(a_, str) and isinstance(w_, str) for a_, w_ in SE['antworten'].items())):
            raise EntwurfAbgelehnt('Entwurf: antworten ist %s -- erwartet ist ein Objekt {frage: antwort} (Texte); abgelehnt, nie still uebergangen' % _form(SE['antworten']))
        U.append(('Antworten anders', 'antworten'))
        if SE.get('antworten'):
            S['antworten'] = copy.deepcopy(SE['antworten'])
        else:
            S.pop('antworten', None)
    if SE.get('nur_gezeigt') != S0.get('nur_gezeigt'):   # HAUSBILD_V1: was die App nur zeigt, gehoert zum Entwurf (wie die Antworten); die Form der Eintraege prueft pruefe()
        if ENTWURF_STRENG and SE.get('nur_gezeigt') is not None and not (isinstance(SE['nur_gezeigt'], list) and all(isinstance(x_, dict) for x_ in SE['nur_gezeigt'])):
            raise EntwurfAbgelehnt('Entwurf: nur_gezeigt ist %s -- erwartet ist eine Liste von Eintraegen; abgelehnt, nie still uebergangen' % _form(SE['nur_gezeigt']))
        U.append(('Nur gezeigt anders', 'nur_gezeigt'))
        if SE.get('nur_gezeigt'):
            S['nur_gezeigt'] = copy.deepcopy(SE['nur_gezeigt'])
        else:
            S.pop('nur_gezeigt', None)
    if 'stellen_sperre' in SE and SE['stellen_sperre'] != S0.get('stellen_sperre'):   # UEBERNEHMEN_V7 STELLEN_SPERRE_V1: der Stand der Geraeteliste aus dem Dialog; die Form prueft pruefe()
        U.append(('Sperre gegen zwei Schreiber dazu' if 'stellen_sperre' not in S0 else 'Sperre gegen zwei Schreiber anders', 'stellen_sperre')); S['stellen_sperre'] = copy.deepcopy(SE['stellen_sperre'])
    return S, U


# -- UEBERNAHME_V1: der Weg der App (neu; alles darueber ist woertlich einrichtung.py) --------------------------------------------------------
EIGEN_NAME = 'Eigener Standort'
LEER_VERSION = 'UEBERNAHME_V1'


def ist_pruefstandort(S):
    """wie start.py t4_art: der Pruefstandort heisst 'Pruefstandort...' (er rechnet und stellt nie)."""
    return isinstance(S, dict) and str(S.get('standort') or '').startswith('Pruefstandort')


def leerer_standort(SE=None):
    """S0 an einem fremden Ort ohne eigenen Standort: kein Ding, kein Baustein, kein Ziel. Der Name kommt aus dem Entwurf (nie 'Pruefstandort...')."""
    n = SE.get('standort') if isinstance(SE, dict) else None
    n = n.strip()[:80] if isinstance(n, str) and n.strip() and not n.strip().startswith('Pruefstandort') else EIGEN_NAME
    return {'version': LEER_VERSION, 'standort': n, 'dinge': [], 'bausteine': {}, 'ziele': {}}


def geraet_wechsel(KAT, S0, S, sw_alt, sw_neu, evcc_bisher=None):
    """GERAET_PLATZ_V1, rein: -> (neu, alt). neu = die Stellwege, die S ueber Einstellungen in Home Assistant stellt, mit einem anderen Geraet am Platz als S0: ihr Stellweg-Test
    galt dem alten. alt = die, die S0 so stellte und S mit einem anderen Geraet oder gar nicht mehr: dort kann noch ein eigener Wert stehen.
    evcc_bisher(stellweg) -> wie der Eintrag in evcc heisst, den die App dort ohne Wahl schon schaltet, oder None: nennt S genau ihn, ist es dasselbe Geraet."""
    G = lambda X: {d['platz']: {k: w for k, w in d['geraet'].items() if k in ('vorlage', 'schalten')} for d in X.get('dinge') or [] if isinstance(d, dict) and d.get('platz') and isinstance(d.get('geraet'), dict)}
    a, b = G(S0), G(S)
    P = {n: x.get('platz') for n, x in (KAT.get('stellwege') or {}).items() if isinstance(x, dict) and STELLEN_STELLER in (x.get('steller') or ())}
    an = lambda sw, n: (sw or {}).get(n) == STELLEN_STELLER
    N = lambda X: {d['platz']: d['kennwerte']['evcc_name'] for d in X.get('dinge') or [] if isinstance(d, dict) and d.get('platz') and (d.get('kennwerte') or {}).get('evcc_name')}
    x, y = N(S0), N(S)   # EVCC_WELCHER_V1 (24.12.2026): ein anderer Eintrag in evcc ist ein anderes Geraet; ausschalten kann der Treiber den bisherigen dort selbst
    war = lambda n, p: x.get(p) or (evcc_bisher(n) if evcc_bisher and (sw_alt or {}).get(n) == 'evcc' else None)
    ev = [n for n, p in P.items() if (sw_neu or {}).get(n) == 'evcc' and p in y and war(n, p) != y[p]]
    return (sorted(ev + [n for n, p in P.items() if an(sw_neu, n) and p in b and a.get(p) != b[p]]),
            [n for n, p in sorted(P.items()) if an(sw_alt, n) and p in a and (a[p] != b.get(p) or not an(sw_neu, n))])


def name_weg(KAT, S0, S, sw_neu):
    """VON_VORN_V1, rein: die Stellwege ueber evcc, fuer die in S0 ein bestimmter Eintrag gewaehlt war und in S keiner mehr -> [stellweg]. Ihr Schalt-Test galt dem gewaehlten (auch der Motor raeumt die Berichte danach weg)."""
    N = lambda X, p: next(((d.get('kennwerte') or {}).get('evcc_name') for d in X.get('dinge') or [] if isinstance(d, dict) and d.get('platz') == p), None)
    return sorted(n for n, x in (KAT.get('stellwege') or {}).items() if isinstance(x, dict) and (sw_neu or {}).get(n) == 'evcc' and N(S0, x.get('platz')) and not N(S, x.get('platz')))


def von_vorn(S0, SE, KAT):
    """VON_VORN_V1 (26.12.2026, Echtfall zweites Haus: kein Knopf, um die Einrichtung neu zu beginnen), rein: -> (S0, SE) fuer uebernehmen(), wenn der Entwurf leer begonnen hat ("von_vorn": true).
    Ueber das Haus gilt dann nur, was der Entwurf sagt: Teile, Angaben, Steller, Umrechnungen und "gibt es hier nicht" von frueher gehen nicht mit. Es bleiben die Geraete im Haushalt (ohne Platz oder
    an einem Platz der Art verbraucher) samt ihrem Stellweg, die Sperre gegen zwei Schreiber und alles, was an keinem Platz haengt."""
    PL, KS = KAT.get('plaetze') or {}, KAT.get('stellwege') or {}
    P = {k: (e.get('platz'), e.get('feld')) for k, e in (KAT.get('eintraege') or {}).items() if isinstance(e, dict) and e.get('platz')}

    def fuehler(X, d):   # die Sensoren hinter einem Ding, so wie der Mensch sie gewaehlt hat
        N, R, L = X.get('normierung') if isinstance(X.get('normierung'), dict) else {}, d.get('rollen') or {}, set()
        for f, w in R.items() if isinstance(R, dict) else ():
            n = next((N[k] for k, pf in P.items() if k in N and d.get('platz') and pf == (d['platz'], f)), None)
            n = n if isinstance(n, dict) else {}
            Q = [n['quelle']] if isinstance(n.get('quelle'), str) else n.get('summe') or n.get('paar') or w
            L |= {x for x in (Q if isinstance(Q, (list, tuple)) else [Q]) if isinstance(x, str)}
        return L
    im = [d for d in SE['dinge'] if isinstance(d, dict)]
    da = {d.get('platz') for d in im if d.get('platz')}
    am_platz, belegt = (set().union(*[fuehler(SE, d) for d in L]) for L in ([d for d in im if d.get('platz')], im))

    def bleibt(d):
        if not isinstance(d, dict) or d.get('platz') and (PL.get(d['platz']) or {}).get('art') != 'verbraucher':
            return False
        if d.get('platz') in da:   # der Entwurf nennt es selbst: uebernehmen() fuehrt beide zusammen
            return True
# derselbe Sensor heisst jetzt anders (Waschmaschine statt Geschirrspueler oder Steckdose): es gilt, was der Entwurf sagt, die Liste nennt das alte als weg. Zwei Geraete ohne Platz fuehrt uebernehmen() zusammen
        return not fuehler(S0, d) & (belegt if d.get('platz') else am_platz)
    S = {k: copy.deepcopy(v) for k, v in S0.items() if k not in ('umkehren', 'normierung', 'ohne_vorlage', 'fehlt_hier', 'antworten', 'nur_gezeigt')}
    S['dinge'] = [d for d in S.get('dinge') or [] if bleibt(d)]
    mit = [d for d in S['dinge'] if d.get('platz') and d['platz'] not in da]
    K = {k for k, (p, _f) in P.items() if p in {d['platz'] for d in mit}}   # die Umrechnung gehoert zum Geraet, das bleibt
    N, D = {k: copy.deepcopy(v) for k, v in (S0.get('normierung') or {}).items() if k in K}, [k for k in S0.get('umkehren') or () if k in K]
    S.update(**({'normierung': N} if N else {}), **({'umkehren': D} if D else {}))
    if isinstance(S.get('stellwege'), dict):
        S['stellwege'] = {k: v for k, v in S['stellwege'].items() if k not in KS and (not k.startswith('ding_') or k[5:] in {d.get('id') for d in S['dinge']})}
    E = dict(SE, dinge=list(SE['dinge']) + [copy.deepcopy(d) for d in mit])
    E.update(**({'normierung': dict(copy.deepcopy(N), **(SE.get('normierung') or {}))} if N else {}), **({'umkehren': list(SE.get('umkehren') or ()) + [k for k in D if k not in (SE.get('umkehren') or ())]} if D else {}))
    return S, E


def uebernehmen_app(basis, SE, KAT, steller_von, bestanden_von, heute=None, evcc_bisher=None):
    """UEBERNAHME_V1: der Weg der App. basis = die Basis der App (anlage_basis.json), SE = der Entwurf (Marke entwurf: true), KAT = Katalog,
    steller_von(S) -> {stellweg: steller|None} (basis.anlage.steller_mit), bestanden_von(entities) -> {(stellweg, steller)} (bestanden_tests am
    Heim des Motors). -> (S, U) wie der Rechner (uebernehmen + nicht_scharf_bauen). Regeln: (1) der Pruefstandort ist nie S0 -- dort beginnt ein
    leerer Standort und dort stellt heute niemand; (2) Uebernehmen stellt nie: jeder Stellweg mit einem Steller ausser niemand ohne bestandenen
    Test steht in nicht_scharf (nicht_scharf_bauen); (3) EntwurfAbgelehnt/ValueError: nichts gebaut. Rein bis auf die zwei Funktionen.
    heute (HEUTE_GILT_V1, 22.12.2026) = die Basis mit den Sensoren, die in der Oberflaeche getauscht sind: gegen sie wird der Entwurf gelesen -- er kommt von dort.
    Gegen die nackte Basis kaeme ein Vorzeichen zurueck, das der Mensch beim Tausch schon weggenommen hat. Ob ein Test noch gilt, misst weiter die Basis."""
    if not isinstance(SE, dict) or SE.get('entwurf') is not True or not isinstance(SE.get('dinge'), list):
        raise EntwurfAbgelehnt('Entwurf: keine Entwurf-Marke ("entwurf": true) oder keine dinge -- abgelehnt')
    if not isinstance(basis, dict):
        raise ValueError('Basis: kein Objekt')
    if basis.get('entwurf') not in (None, False):
        raise ValueError('Basis: traegt selbst eine Entwurf-Marke')
    pruef = ist_pruefstandort(basis)
    if SE.get('von_vorn') not in (None, False, True):   # VON_VORN_V1
        raise EntwurfAbgelehnt('Entwurf: von_vorn ist %s -- erwartet ist true oder false; abgelehnt, nie still uebergangen' % _form(SE['von_vorn']))
    S0 = leerer_standort(SE) if pruef else copy.deepcopy(basis)
    ab, SE_ = S0 if pruef or heute is None else copy.deepcopy(heute), SE
    if SE.get('von_vorn') is True and not pruef:   # verglichen wird unten weiter mit dem, was wirklich lief
        ab, SE_ = von_vorn(ab, SE, KAT)
    S, U = uebernehmen(ab, SE_, KAT)
    sw_alt = {} if pruef else dict(steller_von(S0) or {})
    sw_ns = dict(steller_von(S) or {})
    gn_ = [] if pruef else geraet_wechsel(KAT, S0, S, sw_alt, sw_ns, evcc_bisher)[0]   # GERAET_PLATZ_V1: ein anderes Geraet ist ungeprueft, auch wenn derselbe Steller schon scharf war
    if SE.get('von_vorn') is True and not pruef:   # VON_VORN_V1: war ein bestimmter Eintrag in evcc gewaehlt und jetzt keiner, ist offen, was die App dort schaltet
        gn_ = sorted(set(gn_) | set(name_weg(KAT, S0, S, sw_ns)) | (set(name_weg(KAT, heute, S, sw_ns)) if heute is not None else set()))
    sw_alt = {k_: v_ for k_, v_ in sw_alt.items() if k_ not in gn_}
    NS, U_ns = nicht_scharf_bauen(KAT, None if pruef else S0.get('nicht_scharf'), SE.get('nicht_scharf'), sw_alt, sw_ns,
                                  {(a_, s_) for a_, s_ in bestanden_von(stellen_entities(S)) if a_ not in gn_}, {} if pruef else stellen_entities(S0), stellen_entities(S))
    if NS:
        S['nicht_scharf'] = NS
    else:
        S.pop('nicht_scharf', None)
    return S, U + U_ns


def zaehlen(U):
    """-> [(art, anzahl)] sortiert -- die Antwort nennt Arten und Anzahlen, nie Entities."""
    n = {}
    for art, _k in U:
        n[art] = n.get(art, 0) + 1
    return sorted(n.items())


ZIEL_TEIL = {'netz_fuer_wp': 'waermepumpe', 'wp_quelle': 'waermepumpe', 'akku_laden': 'hausakku', 'akku_zellart': 'hausakku'}   # wozu die Frage gehoert


def einzeln(KAT, vor, nach, sw_vor, sw_nach):
    """UEB_KLARTEXT_V1 (25.12.2026, Nutzer nach dem Uebernehmen: mir ist nicht klar, was uebernommen ist und was nicht), rein: der geltende Standort vorher und nachher ->
    {'anders': [[art, schluessel, alt, neu]], 'gleich': [Teil]}. art: teil, wert (Rolle; Sensoren wie der Mensch sie gewaehlt hat), richtung, umrechnung (Aufschlag, Faktor), angabe, geraet, geraet_mehr (sonst etwas am Geraet), baustein,
    ziel, steller; None = nichts.
    Geht nur an die Oberflaeche dieses Hauses, nie ins Protokoll."""
    K = KAT.get('eintraege') or {}
    pf = {(e.get('platz'), e.get('feld')): k for k, e in K.items() if e.get('gruppe') == 'rolle' and e.get('platz')}
    vor = vor if isinstance(vor, dict) else {}
    fuer = lambda S: [d for d in S.get('dinge') or [] if isinstance(d, dict)]
    A, B = {}, {}
    for d in fuer(vor):
        A[d.get('platz') or 'ding_%s' % d.get('id')] = d
    for d in fuer(nach):
        B[d.get('platz') or 'ding_%s' % d.get('id')] = d
    name = lambda d: str(d.get('text') or d.get('name') or d.get('id') or '')[:80]

    def quelle(S, k, w):
        f = (S.get('normierung') or {}).get(k)
        f = f if isinstance(f, dict) else {}
        L = [f['quelle']] if isinstance(f.get('quelle'), str) else [x for x in f.get('summe') or f.get('paar') or () if isinstance(x, str)]
        L = L or [x for x in (w if isinstance(w, list) else [w]) if isinstance(x, str) and x]
        return sorted(L) or None

    def gedreht(S, k):
        f = (S.get('normierung') or {}).get(k)
        return k in (S.get('umkehren') or ()) or isinstance(f, dict) and f.get('umkehren') is True

    def rechnet(S, k):   # was die Normierung ausser Quelle und Richtung tut; 0, nein und Faktor 1 tun nichts
        f = (S.get('normierung') or {}).get(k)
        return {n: x for n, x in f.items() if n not in ('quelle', 'summe', 'paar', 'umkehren') and x not in (None, False, 0, '') and not (n == 'faktor' and x == 1)} or None if isinstance(f, dict) else None

    def womit(g):
        L, offen = [], [(g or {}).get('schalten')]
        while offen:
            x = offen.pop()
            if isinstance(x, dict):
                L += [x['entity']] if isinstance(x.get('entity'), str) else []
                offen += list(x.values())
            elif isinstance(x, list):
                offen += x
        return sorted(set(L))
    bild = lambda S: {x.get('id') for x in S.get('nur_gezeigt') or () if isinstance(x, dict)}
    ba, bb = bild(vor), bild(nach)
    U, gleich = [], []
    for p in list(A) + [p for p in B if p not in A]:
        a, b = A.get(p), B.get(p)
        if a is None or b is None:
            U.append(['nur_bild', p, a is None, b is None] if p in (ba if a is None else bb) else ['teil', p, None if a is None else name(a), None if b is None else name(b)])
            continue
        n = len(U)
        ra, rb = a.get('rollen') or {}, b.get('rollen') or {}
        for f in sorted(set(ra) | set(rb)):
            k = pf.get((p, f), '%s/%s' % (p, f))
            qa, qb = quelle(vor, k, ra.get(f)), quelle(nach, k, rb.get(f))
            if qa != qb:
                U.append(['wert', k, qa, qb])
            elif qb and gedreht(vor, k) != gedreht(nach, k):
                U.append(['richtung', k, gedreht(vor, k), gedreht(nach, k)])
            elif qb and rechnet(vor, k) != rechnet(nach, k):
                U.append(['umrechnung', k, rechnet(vor, k), rechnet(nach, k)])
        ka, kb = a.get('kennwerte') or {}, b.get('kennwerte') or {}
        U += [['angabe', '%s.%s' % (p, k), ka.get(k), kb.get(k)] for k in sorted(set(ka) | set(kb)) if ka.get(k) != kb.get(k)]
        wa, wb = womit(a.get('geraet')), womit(b.get('geraet'))
        if (a.get('geraet') or {}).get('vorlage') != (b.get('geraet') or {}).get('vorlage') or a.get('stellweg') != b.get('stellweg') or wa != wb:
            U.append(['geraet', p, wa or None, wb or None])   # worueber geschaltet wird: die Entities
        elif (a.get('geraet') or {}) != (b.get('geraet') or {}):
            U.append(['geraet_mehr', p, None, None])
        if p == 'hausakku':   # die anderen Bausteine folgen aus den Teilen und dem Steller
            na, nb = ((S.get('bausteine') or {}).get('netzladen') is True for S in (vor, nach))
            U += [['baustein', 'netzladen', na, nb]] if na != nb else []
        if len(U) == n:
            gleich.append(p)
    ga, gb = ({x.get('id'): name(x) for x in S.get('nur_gezeigt') or () if isinstance(x, dict) and x.get('id') not in A and x.get('id') not in B} for S in (vor, nach))
    U += [['teil', i, ga.get(i), gb.get(i)] for i in sorted({*ga, *gb}, key=str) if (i in ga) != (i in gb)]   # Solarthermie, Pelletkessel ...: die App zeigt sie nur, im Haus sind sie trotzdem neu oder weg
    za, zb = vor.get('ziele') or {}, nach.get('ziele') or {}
    vg = lambda z: ((KAT.get('ziele') or {}).get(z) or {}).get('vorgabe')
    U += [['ziel', z, za.get(z, vg(z)), zb.get(z, vg(z))] for z in sorted(set(za) | set(zb)) if za.get(z, vg(z)) != zb.get(z, vg(z)) and not (z not in zb and ZIEL_TEIL.get(z) in A and ZIEL_TEIL[z] not in B)]   # faellt das Teil weg, gibt es dazu nichts mehr zu waehlen
    st = lambda M, s: (M or {}).get(s) or 'niemand'
    U += [['steller', s, st(sw_vor, s), st(sw_nach, s)] for s in sorted(set(sw_vor or {}) | set(sw_nach or {})) if st(sw_vor, s) != st(sw_nach, s)]
    return {'anders': U, 'gleich': [[p, name(B[p])] for p in gleich]}


def selftest(kat_pfad=None):
    """UEBERNAHME_V1: mit dem Katalog der App (anlage/katalog.json neben basis/) und basis/anlage.py (steller_mit, pruefe_mit)."""
    import importlib.util
    import tempfile
    import time
    ok, fe = 0, []

    def ck(b, t):
        nonlocal ok
        if b:
            ok += 1
        else:
            fe.append(t)
    hier = os.path.dirname(os.path.abspath(__file__))
    kp = kat_pfad or os.path.join(hier, '..', 'anlage', 'katalog.json')
    KAT = json.load(open(kp, encoding='utf-8'))
    sp = importlib.util.spec_from_file_location('ueb_selbst_anlage', os.path.join(hier, 'anlage.py'))
    A = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(A)
    stv = lambda S: A.steller_mit(S, KAT)
    netz = lambda pre: {'id': 'netz', 'art': 'quelle', 'platz': 'netz', 'text': 'Netz', 'kennwerte': {'bezug_ct_kwh': 30}, 'rollen': {'w': 'sensor.%s_netz_w' % pre}}
    dose = {'id': 'dose', 'art': 'verbraucher', 'platz': None, 'text': 'Steckdose', 'kennwerte': {}, 'rollen': {'w': 'sensor.dose_w'},
            'stellweg': {'art': 'entity', 'entity': 'switch.dose', 'woerter': {'aus': 'off', 'an': 'on'}, 'normal': {'wort': 'aus', 'text': 'aus'}, 'ablauf_s': 300,
                         'integration': 'test', 'geraet': 'g1'}}
    P = {'version': 'T', 'standort': 'Pruefstandort der App (Attrappe)', 'dinge': [netz('pruef')], 'bausteine': {b_: False for b_ in KAT.get('bausteine') or {}},
         'nicht_scharf': {'hausakku': 'Attrappe'}}
    SE = {'entwurf': True, 'standort': 'Haus Test', 'dinge': [netz('haus'), dose], 'bausteine': dict(P['bausteine']), 'ziele': {}, 'stellwege': {'ding_dose': 'ha_profil'},
          'stellen_sperre': {'integrationen': [], 'geraete': []}}
    kein = lambda ents: set()
    # 1 Pruefstandort -> leerer Standort, Name aus dem Entwurf, nie 'Pruefstandort', alles nicht scharf
    S, U = uebernehmen_app(P, SE, KAT, stv, kein)
    ck(S['standort'] == 'Haus Test' and not ist_pruefstandort(S) and 'entwurf' not in S, '1 Name aus dem Entwurf, Marke weg %s' % S.get('standort'))
    ck([d['id'] for d in S['dinge']] == ['netz', 'dose'] and all('pruef' not in json.dumps(d) for d in S['dinge']), '1 nichts von der Attrappe bleibt %s' % [d.get('id') for d in S['dinge']])
    ck(S.get('stellwege') == {'ding_dose': 'ha_profil'} and S.get('nicht_scharf') == {'ding_dose': OHNE_TEST_GRUND % STELLEN_STELLER_TEXT}, '1 Steller ohne Test -> nicht scharf %s' % S.get('nicht_scharf'))
    ck(('nicht scharf dazu', 'ding_dose') in U and ('Platz dazu', 'netz') in U and ('Geraet ohne Platz dazu', 'dose') in U, '1 Unterschiede genannt %s' % U)
    ck(A.pruefe_mit(S, KAT) == [], '1 der neue Standort ist heil %s' % A.pruefe_mit(S, KAT)[:2])
    ck(all(v_ in (None, 'niemand') or k_ in S.get('nicht_scharf', {}) for k_, v_ in stv(S).items()), '2 Uebernehmen stellt nie: jeder Steller ausser niemand steht in nicht_scharf %s' % stv(S))
    # 3 mit bestandenem Test (Entity gleich) -> scharf erlaubt; Test einer anderen Entity zaehlt nicht
    S3, _u = uebernehmen_app(P, SE, KAT, stv, lambda ents: {('ding_dose', 'ha_profil')} if ents.get('ding_dose') == 'switch.dose' else set())
    ck('nicht_scharf' not in S3, '3 bestandener Test -> kein nicht_scharf %s' % S3.get('nicht_scharf'))
    with tempfile.TemporaryDirectory() as td:
        q = os.path.join(td, 'einrichtung', 'stellweg_test'); os.makedirs(q)
        json.dump({'fassung': TEST_FASSUNG, 'ergebnis': 'bestanden', 'stellweg': 'ding_dose', 'steller': 'ha_profil', 'entity': 'switch.andere'}, open(os.path.join(q, 'a.json'), 'w'))
        S3b, _u = uebernehmen_app(P, SE, KAT, stv, lambda ents: bestanden_tests(td, time.time(), ents))
        ck(S3b.get('nicht_scharf') == S.get('nicht_scharf'), '3 Test einer anderen Entity zaehlt nicht %s' % S3b.get('nicht_scharf'))
        json.dump({'fassung': TEST_FASSUNG, 'ergebnis': 'bestanden', 'stellweg': 'ding_dose', 'steller': 'ha_profil', 'entity': 'switch.dose'}, open(os.path.join(q, 'a.json'), 'w'))
        S3c, _u = uebernehmen_app(P, SE, KAT, stv, lambda ents: bestanden_tests(td, time.time(), ents))
        ck('nicht_scharf' not in S3c, '3 Bericht am Heim mit derselben Entity -> scharf erlaubt %s' % S3c.get('nicht_scharf'))
    # 4 zweites Uebernehmen auf einen eigenen Standort: der Rechner-Weg (S0 = Basis, sw_alt aus S0)
    E4 = dict(json.loads(json.dumps(SE)), dinge=[netz('haus2'), dose])
    S4, U4 = uebernehmen_app(S3, E4, KAT, stv, kein)
    ck(S4['standort'] == 'Haus Test' and 'nicht_scharf' not in S4 and ('Rolle anders', 'netz.w') in U4,
       '4 eigener Standort: S0 = Basis, ein schon stellender Stellweg bleibt scharf %s %s' % (S4.get('nicht_scharf'), U4))
    # 4z VORGABE_GLEICH_V1: eine ausdruecklich genannte Vorgabe ist keine Aenderung, ein anderer Wert schon; der Wert steht in jedem Fall danach da
    B4z = json.loads(json.dumps(S3)); B4z['ziele'] = {x: w for x, w in (B4z.get('ziele') or {}).items() if x != 'optimierung'}
    z4 = lambda w: uebernehmen_app(B4z, dict(json.loads(json.dumps(E4)), ziele=dict(B4z['ziele'], optimierung=w)), KAT, stv, kein)
    zz_ = [(z4(w)[0]['ziele'].get('optimierung'), [u for u in z4(w)[1] if u[0] == 'Ziel anders']) for w in ('kosten', 'netz')]
    ck(zz_ == [('kosten', []), ('netz', [('Ziel anders', 'optimierung')])], '4z Vorgabe ausdruecklich genannt ist keine Aenderung %s' % zz_)
    S4b, _u = uebernehmen_app(S, E4, KAT, stv, kein)
    ck(S.get('nicht_scharf') is not None and S4b.get('nicht_scharf') == S.get('nicht_scharf'), '4 war nicht scharf -> bleibt nicht scharf %s' % S4b.get('nicht_scharf'))
    B4 = json.loads(json.dumps(S3)); B4['dinge'] = [d_ for d_ in B4['dinge'] if d_.get('id') != 'dose']; B4.pop('stellwege', None)
    S4c, _u = uebernehmen_app(B4, SE, KAT, stv, kein)
    ck(S4c.get('nicht_scharf') == {'ding_dose': OHNE_TEST_GRUND % STELLEN_STELLER_TEXT}, '4 eigener Standort ohne das Geraet, Entwurf bringt es mit Steller -> nicht scharf %s' % S4c.get('nicht_scharf'))
    E4d = json.loads(json.dumps(SE)); E4d['bausteine']['hausakku'] = True
    S4d, _u = uebernehmen_app(B4, E4d, KAT, stv, kein); st4d = stv(S4d).get('hausakku')
    ck(st4d not in (None, 'niemand') and 'hausakku' in (S4d.get('nicht_scharf') or {}), '4 Baustein neu an, sein Stellweg stellt (%s) -> nicht scharf %s' % (st4d, S4d.get('nicht_scharf')))
    # 5 KENNWERT_WEG_V1: ein Kennwert, den der Entwurf nicht nennt, bleibt; steht er in kennwerte_geaendert, faellt er -- nur er, und nie einer, den der Katalog dort nicht kennt
    pv = lambda **k_: {'id': 'pv', 'art': 'erzeuger', 'platz': 'pv', 'text': 'PV', 'kennwerte': k_, 'rollen': {'w': 'sensor.haus_pv_w'}}
    B5 = json.loads(json.dumps(S3)); B5['dinge'].append(pv(pv_wr_kw=8, dach1_kwp=5, dach1_neigung_grad=30, dach1_richtung_grad=0, eigenes=1))
    E5 = dict(json.loads(json.dumps(SE)), dinge=[netz('haus'), dose, pv(dach1_kwp=6)])
    k5 = lambda **k_: (lambda r_: (next(d_ for d_ in r_[0]['dinge'] if d_.get('platz') == 'pv')['kennwerte'], [u_ for u_ in r_[1] if u_[0] == 'Kennwert weg'], r_[0]))(uebernehmen_app(B5, dict(E5, **k_), KAT, stv, kein))
    ck(k5()[0] == {'pv_wr_kw': 8, 'dach1_kwp': 6, 'dach1_neigung_grad': 30, 'dach1_richtung_grad': 0, 'eigenes': 1} and k5()[1] == [], '5 ungenannte Kennwerte bleiben %s' % (k5()[:2],))
    w5 = k5(kennwerte_geaendert={'pv': ['pv_wr_kw', 'dach1_kwp', 'eigenes', 'nie_da'], 'gibt_es_nicht': ['x']})
    ck(w5[0] == {'dach1_kwp': 6, 'dach1_neigung_grad': 30, 'dach1_richtung_grad': 0, 'eigenes': 1} and w5[1] == [('Kennwert weg', 'pv.pv_wr_kw')] and 'kennwerte_geaendert' not in w5[2], '5 der geaenderte, nicht mehr genannte Kennwert faellt %s' % (w5[:2],))
    # 9 GERAET_PLATZ_V1: womit die App ein Teil der Anlage stellt, kommt auch spaeter an; ein anderes Geraet ist ungeprueft
    wp9 = lambda g_=None: dict({'id': 'waermepumpe', 'art': 'waermeerzeuger', 'platz': 'waermepumpe', 'text': 'WP', 'kennwerte': {}, 'rollen': {'laeuft': 'binary_sensor.wp'}}, **({'geraet': g_} if g_ else {}))
    ge9 = lambda n_, **k_: dict({'fassung': 'GERAET_V1', 'vorlage': 'waermepumpe_integration', 'schalten': {'griffe': {'anheben': [{'entity': 'climate.wp', 'plus': n_}]}}}, **k_)
    e9 = lambda g_, st_='ha_profil': dict(json.loads(json.dumps(SE)), dinge=[netz('haus'), dose, wp9(g_)], stellwege=dict({'ding_dose': 'ha_profil'}, **({'sg_ready': st_} if st_ else {})))
    g9 = lambda S_: next(d_ for d_ in S_['dinge'] if d_.get('platz') == 'waermepumpe').get('geraet')
    sg9 = {('sg_ready', 'ha_profil'), ('ding_dose', 'ha_profil')}
    S9, _u = uebernehmen_app(S3, e9(None, None), KAT, stv, kein)
    S9b, U9b = uebernehmen_app(S9, e9(ge9(3)), KAT, stv, lambda ents: sg9)
    ck(g9(S9) is None and g9(S9b) == ge9(3) and ('Geraet am Platz dazu', 'waermepumpe') in U9b and 'sg_ready' in (S9b.get('nicht_scharf') or {}), '9 spaeter dazu: das Geraet kommt an und ist ungeprueft %s %s' % (g9(S9b), S9b.get('nicht_scharf')))
    an9 = dict({k_: v_ for k_, v_ in S9b.items() if k_ != 'nicht_scharf'}, dinge=[wp9(ge9(3, schutz={'min_lauf_min': 25})) if d_.get('platz') == 'waermepumpe' else d_ for d_ in S9b['dinge']])   # wie nach Test und Einschalten
    S9c, U9c = uebernehmen_app(an9, e9(ge9(3)), KAT, stv, lambda ents: sg9)
    S9d, U9d = uebernehmen_app(an9, e9(ge9(2)), KAT, stv, lambda ents: sg9)
    ck(g9(S9c) == ge9(3, schutz={'min_lauf_min': 25}) and 'nicht_scharf' not in S9c and not any('am Platz' in a_ for a_, _k in U9c), '9 dasselbe Geraet: Schutz von Hand und Einschalten bleiben %s' % U9c)
    ck(g9(S9d) == ge9(2, schutz={'min_lauf_min': 25}) and ('Geraet am Platz anders', 'waermepumpe') in U9d and list(S9d.get('nicht_scharf') or {}) == ['sg_ready'], '9 ein anderes Geraet gilt und braucht seinen eigenen Test %s' % S9d.get('nicht_scharf'))
    S9e, _u = uebernehmen_app(an9, e9(None), KAT, stv, kein); S9f, _u = uebernehmen_app(an9, e9(None, 'niemand'), KAT, stv, kein)
    ck(g9(S9e) == g9(an9) and 'nicht_scharf' not in S9e and stv(S9f)['sg_ready'] == 'niemand', '9 nennt der Entwurf keins, bleibt es; niemand heisst niemand')
    ck([geraet_wechsel(KAT, an9, x_, stv(an9), stv(x_)) for x_ in (S9c, S9d, S9e, S9f)] == [([], []), (['sg_ready'], ['sg_ready']), ([], []), ([], ['sg_ready'])], '9 geraet_wechsel')
    n9 = lambda name, st_='evcc': (dict(S9, dinge=[dict(d_, kennwerte=dict(d_.get('kennwerte') or {}, **({'evcc_name': name} if name else {}))) if d_.get('platz') == 'waermepumpe' else d_ for d_ in S9['dinge']]), {'sg_ready': st_})
    ck([geraet_wechsel(KAT, a_[0], b_[0], a_[1], b_[1])[0] for a_, b_ in ((n9('Heizung'), n9('Warmwasser')), (n9(None), n9('Heizung')), (n9('Heizung'), n9('Heizung')), (n9('Heizung'), n9(None)), (n9('Heizung'), n9('Warmwasser', 'niemand')))]
       == [['sg_ready'], ['sg_ready'], [], [], []], '9 EVCC_WELCHER_V1: ein anderer Eintrag in evcc braucht seinen eigenen Test')
    ck([geraet_wechsel(KAT, a_[0], n9('Heizung')[0], a_[1], {'sg_ready': 'evcc'}, lambda n_: t_)[0] for a_, t_ in ((n9(None), 'Heizung'), (n9(None), 'Therme'), (n9(None), None), (n9(None, 'niemand'), 'Heizung'), (n9('Therme'), 'Heizung'))]
       == [[], ['sg_ready'], ['sg_ready'], ['sg_ready'], ['sg_ready']], '9 EVCC_WELCHER_V1: nennt der Entwurf den, den die App ohne Wahl schon schaltet, gilt sein Test weiter; sonst nicht')
    e9e = lambda name: dict(e9(None, 'evcc'), dinge=[dict(d_, kennwerte=dict(d_.get('kennwerte') or {}, evcc_name=name)) if d_.get('platz') == 'waermepumpe' else d_ for d_ in e9(None, 'evcc')['dinge']])
    S9g = {k_: v_ for k_, v_ in uebernehmen_app(S3, e9e('Heizung'), KAT, stv, kein)[0].items() if k_ != 'nicht_scharf'}
    w9 = lambda S_: [d_['kennwerte'].get('evcc_name') for d_ in S_['dinge'] if d_.get('platz') == 'waermepumpe']
    ge_ = lambda ents: {('sg_ready', 'evcc')}
    S9h, S9i, S9j = (uebernehmen_app(S9g, x_, KAT, stv, ge_)[0] for x_ in (e9e('Heizung'), e9e('Warmwasser'), e9(None, 'evcc')))
    S9k, U9k = uebernehmen_app(an9, dict(e9(None, None), dinge=[netz('haus'), dose]), KAT, stv, lambda ents: sg9)
    ck(an9['stellwege'].get('sg_ready') == 'ha_profil' and S9k['stellwege'] == {'ding_dose': 'ha_profil'} and stv(S9k)['sg_ready'] == 'niemand' and ('Stellweg weg', 'sg_ready') in U9k,
       '9 TEIL_WEG_V1: faellt die Waermepumpe weg, stellt dort niemand mehr %s' % [S9k['stellwege'], U9k])
    wm9 = dict(json.loads(json.dumps(dose)), id='waschmaschine', platz='waschmaschine')
    S9m, U9m = uebernehmen_app(dict(an9, dinge=an9['dinge'] + [wm9], stellwege=dict(an9['stellwege'], ding_waschmaschine='ha_profil')), dict(e9(None, None), dinge=[netz('haus'), dose, wp9(None)]), KAT, stv, lambda ents: sg9)
    ck('ding_waschmaschine' not in S9m['stellwege'] and ('Stellweg weg', 'ding_waschmaschine') in U9m and S9m['stellwege'].get('ding_dose') == 'ha_profil', '9 TEIL_WEG_V1: ein Geraet am Platz faellt mit seinem Stellweg %s' % [S9m['stellwege'], U9m])
    ck([w9(x_) for x_ in (S9g, S9h, S9i, S9j)] == [['Heizung'], ['Heizung'], ['Warmwasser'], ['Heizung']] and ['sg_ready' in (x_.get('nicht_scharf') or {}) for x_ in (S9h, S9i, S9j)] == [False, True, False],
       '9 EVCC_WELCHER_V1: die Wahl kommt an, eine andere ist ungeprueft, eine ungenannte bleibt %s' % [x_.get('nicht_scharf') for x_ in (S9h, S9i, S9j)])
    # 6 Ablehnungen aendern nichts
    P0 = json.dumps(P, sort_keys=True); SE0 = json.dumps(SE, sort_keys=True)
    for wie, b_, e_, x_ in (('ohne Marke', P, dict(SE, entwurf=False), EntwurfAbgelehnt), ('ohne dinge', P, dict(SE, dinge=None), EntwurfAbgelehnt),
                            ('kein dict', P, [], EntwurfAbgelehnt), ('stellwege kaputt', P, dict(SE, stellwege=[1]), EntwurfAbgelehnt),
                            ('kennwerte_geaendert Liste', P, dict(SE, kennwerte_geaendert=['x']), EntwurfAbgelehnt), ('kennwerte_geaendert Text', P, dict(SE, kennwerte_geaendert={'pv': 'x'}), EntwurfAbgelehnt),
                            ('Basis mit Marke', dict(P, entwurf=True), SE, ValueError), ('Basis kein dict', None, SE, ValueError)):
        try:
            uebernehmen_app(b_, e_, KAT, stv, kein); ck(False, '6 %s -> keine Ablehnung' % wie)
        except x_:
            ck(True, '')
        except Exception as y_:   # noqa: BLE001
            ck(False, '6 %s -> %s statt %s' % (wie, type(y_).__name__, x_.__name__))
    ck(json.dumps(P, sort_keys=True) == P0 and json.dumps(SE, sort_keys=True) == SE0, '6 Basis und Entwurf bleiben unberuehrt')
    ck(leerer_standort({'standort': 'Pruefstandort X'})['standort'] == EIGEN_NAME and leerer_standort(None)['standort'] == EIGEN_NAME, '7 leerer Standort heisst nie Pruefstandort')
    ck(zaehlen([('a', 1), ('b', 2), ('a', 3)]) == [('a', 2), ('b', 1)], '8 zaehlen')
    z10 = lambda *N: {'dinge': [], 'nur_gezeigt': [{'id': n_, 'name': n_.title(), 'grund': g_} for n_, g_ in N]}
    e10 = lambda a_, b_: einzeln(KAT, a_, b_, {}, {})['anders']
    ck(e10(z10(('pellet', 'x')), z10(('pellet', 'y'), ('solarthermie', 'x'))) == [['teil', 'solarthermie', None, 'Solarthermie']] and e10(z10(('pellet', 'x')), {'dinge': []}) == [['teil', 'pellet', 'Pellet', None]],
       '10 was die App nur zeigt, ist neu oder weg; ein anderer Grund ist keine Aenderung')
    ck([x_[1:] for x_ in e10(z10(('solarthermie', 'x')), {'dinge': [{'id': 'st', 'platz': 'solarthermie', 'text': 'Solarthermie'}]})] == [['solarthermie', True, False]] and e10({'dinge': [{'id': 'st', 'platz': 'solarthermie', 'text': 'Solarthermie'}]}, z10(('solarthermie', 'x'))) == [['nur_bild', 'solarthermie', False, True]],
       '10 NUR_BILD_V1: plant die App es jetzt oder nicht mehr, steht es einmal da, und es faellt nicht weg')
    # 11 VON_VORN_V1: leer begonnen -- vom Haus bleibt nur, was der Entwurf sagt; Geraete im Haushalt und ihr Stellweg bleiben, scharf ist nur, was vorher mit demselben Steller scharf war
    pu = {'id': 'puffer', 'art': 'waermespeicher', 'platz': 'puffer', 'text': 'Puffer', 'kennwerte': {'liter': 800}, 'rollen': {'oben': 'sensor.alt_oben'}}
    gs = {'id': 'geschirrspueler', 'art': 'verbraucher', 'platz': 'geschirrspueler', 'text': 'Geschirrspueler', 'rollen': {'w': 'sensor.gs_w'}}
    B11 = {'version': 'T', 'standort': 'Haus Test', 'bekannt': {'x.y': 1}, 'dinge': [dict(netz('haus'), kennwerte={'bezug_ct_kwh': 30, 'einspeise_ct_kwh': 8}), pu, gs, dose], 'bausteine': dict(P['bausteine']), 'ziele': {'netz_fuer_wp': 'nie'},
           'stellwege': {'ding_dose': 'ha_profil', 'sg_ready': 'evcc'}, 'umkehren': ['netz.w'], 'normierung': {'puffer.oben': {'quelle': 'sensor.alt_f'}}, 'fehlt_hier': ['puffer.unten'], 'antworten': {'hb.puffer': 'ja'},
           'nur_gezeigt': [{'id': 'pellet', 'name': 'Pellet'}], 'ohne_vorlage': ['puffer.mitte']}
    E11 = {'entwurf': True, 'von_vorn': True, 'standort': 'Haus Test', 'dinge': [netz('neu')], 'bausteine': dict(P['bausteine']), 'ziele': {'netz_fuer_wp': 'immer'}, 'antworten': {'hb.puffer': 'nein'}}
    v11 = json.dumps([B11, E11], sort_keys=True)
    S11, _u = uebernehmen_app(B11, E11, KAT, stv, kein)
    ck([d['id'] for d in S11['dinge']] == ['geschirrspueler', 'dose', 'netz'] or sorted(d['id'] for d in S11['dinge']) == ['dose', 'geschirrspueler', 'netz'], '11 Teile von vorn, Geraete bleiben %s' % [d['id'] for d in S11['dinge']])
    n11 = next(d for d in S11['dinge'] if d['id'] == 'netz')
    ck(n11['kennwerte'] == {'bezug_ct_kwh': 30} and n11['rollen'] == {'w': 'sensor.neu_netz_w'}, '11 keine alte Angabe %s' % n11)
    ck(S11['stellwege'] == {'ding_dose': 'ha_profil'} and 'nicht_scharf' not in S11, '11 Steller der Geraete bleiben, die anderen nicht %s' % [S11.get('stellwege'), S11.get('nicht_scharf')])
    ck(not {'umkehren', 'normierung', 'fehlt_hier', 'nur_gezeigt', 'ohne_vorlage', 'von_vorn', 'entwurf'} & set(S11) and S11['antworten'] == {'hb.puffer': 'nein'} and S11['ziele'] == {'netz_fuer_wp': 'immer'} and S11['bekannt'] == {'x.y': 1}, '11 nichts Altes am Haus %s' % sorted(S11))
    ck(json.dumps([B11, E11], sort_keys=True) == v11, '11 Basis und Entwurf bleiben unberuehrt')
    gk = lambda p_, w_: {'id': p_, 'art': 'verbraucher', 'platz': p_, 'text': p_, 'rollen': {'w': w_}}
    nk = {'geschirrspueler.w': {'quelle': 'sensor.gs_kw', 'faktor': 1000}}
    r11 = next(k for k, e in KAT['eintraege'].items() if e.get('platz') == 'geschirrspueler' and e.get('feld') == 'w')
    B12 = dict(B11, dinge=[netz('haus'), gk('geschirrspueler', 'sensor.es_norm_gs'), dose], normierung={r11: nk['geschirrspueler.w'], 'netz.w': {'quelle': 'sensor.alt', 'faktor': 1000}}, umkehren=['netz.w'])
    S13, _u = uebernehmen_app(B12, E11, KAT, stv, kein)
    ck(S13.get('normierung') == {r11: nk['geschirrspueler.w']} and 'umkehren' not in S13, '11 die Umrechnung eines Geraets, das bleibt, bleibt; die des Hauses nicht %s' % S13.get('normierung'))
    S14, _u = uebernehmen_app(dict(B12, normierung={}, umkehren=['netz.w', r11]), E11, KAT, stv, kein)
    ck(S14.get('umkehren') == [r11], '11 auch die Richtung %s' % S14.get('umkehren'))
    S15, _u = uebernehmen_app(B12, dict(E11, dinge=[netz('neu'), gk('waschmaschine', 'sensor.gs_kw')]), KAT, stv, kein)
    ck(sorted(d['id'] for d in S15['dinge']) == ['dose', 'netz', 'waschmaschine'] and not S15.get('normierung'), '11 derselbe Zaehler heisst jetzt anders: nur das neue Geraet %s' % [[d['id'] for d in S15['dinge']], S15.get('normierung')])
    S16, _u = uebernehmen_app(dict(B11, stellwege={'ding_dose': 'ha_profil', 'ding_weg': 'ha_profil'}), E11, KAT, stv, kein)
    ck(S16['stellwege'] == {'ding_dose': 'ha_profil'}, '11 kein Stellweg ohne sein Geraet %s' % S16['stellwege'])
    dg = dict(dose, geraet={'x': 1}, text='Mein Name', kennwerte={'schaltbar': 'ja'})
    S17, _u = uebernehmen_app(dict(B11, dinge=[netz('haus'), dg]), dict(E11, dinge=[netz('neu'), {k_: v_ for k_, v_ in dose.items() if k_ != 'stellweg'}]), KAT, stv, kein)
    S18, _u = uebernehmen_app(dict(B11, dinge=[netz('haus'), dg]), dict(E11, dinge=[netz('neu'), gk('waschmaschine', 'sensor.dose_w')]), KAT, stv, kein)
    d17 = [d for d in S17['dinge'] if d['id'] == 'dose']
    ck(len(S17['dinge']) == 2 and d17[0].get('geraet') == {'x': 1} and d17[0].get('stellweg') and d17[0]['kennwerte'].get('schaltbar') == 'ja' and S17['stellwege'] == {'ding_dose': 'ha_profil'}, '11 ohne Platz wieder genannt: Steuerung und Einstellungen bleiben %s' % S17['dinge'])
    ck(sorted(d['id'] for d in S18['dinge']) == ['netz', 'waschmaschine'] and not S18.get('stellwege'), '11 die Steckdose heisst jetzt Waschmaschine: kein Doppel, kein verwaister Stellweg %s' % [S18['dinge'], S18.get('stellwege')])
    ck(name_weg(KAT, S9g, S9, {'sg_ready': 'evcc'}) == ['sg_ready'] and name_weg(KAT, S9g, S9g, {'sg_ready': 'evcc'}) == [] and name_weg(KAT, S9g, S9, {'sg_ready': 'ha_profil'}) == [], '11 name_weg')
    S9k = uebernehmen_app(S9g, dict(e9(None, 'evcc'), von_vorn=True), KAT, stv, ge_)[0]
    ck(w9(S9k) == [None] and 'sg_ready' in (S9k.get('nicht_scharf') or {}), '11 der gewaehlte Eintrag in evcc fehlt jetzt: erst ein neuer Test %s' % S9k.get('nicht_scharf'))
    ck([x_[1] for x_ in e10({'dinge': [wp9()], 'ziele': {'wp_quelle': 'luft'}}, {'dinge': []})] == ['waermepumpe'], '11 mit dem Teil faellt auch seine Frage weg, ohne eigene Zeile')
    S12, _u = uebernehmen_app(B11, dict(E11, von_vorn=False), KAT, stv, kein)
    ck(next(d for d in S12['dinge'] if d['id'] == 'netz')['kennwerte'].get('einspeise_ct_kwh') == 8 and S12['stellwege'].get('sg_ready') == 'evcc', '11 ohne die Marke bleibt es beim Mischen')
    try:
        uebernehmen_app(B11, dict(E11, von_vorn='ja'), KAT, stv, kein); ck(False, '11 falsche Form nicht abgelehnt')
    except EntwurfAbgelehnt:
        ck(True, '')
    print('UEBERNAHME_SELBSTTEST %d ok / %d FEHL %s' % (ok, len(fe), fe))
    return 0 if not fe else 1


if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['--selbsttest']:
        sys.exit(selftest())
    print('Aufruf: uebernahme.py --selbsttest'); sys.exit(2)
