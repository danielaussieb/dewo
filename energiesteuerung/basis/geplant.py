# -*- coding: ascii -*-
"""basis.geplant -- GEPLANT_V1 (23.12.2026, Nutzer 23.12.: "ist es dann automatisch fuer alles, was eingeplant wird durch die App, so sichtbar, dass das direkt so
verknuepft ist und nicht extra gebaut werden muss").

Die EINE Liste "was ist wann eingeplant". Sie entsteht aus dem fertigen Plan und steht als Feld geplant in plan_anzeige.json (zeitstrahl.py); der Zeitplan der Seite
(basis/baender.py) zeigt genau sie. Ein neues Geraet braucht hier nichts: Jedes Geraet, das die App stellt, hat eine Absicht, und deren Zeilen stehen hier.
  bilden(P, reihen, absicht, dinge, jetzt) -> {fassung, liste [...], unbekannt [...]}, rein, wirft nie bei kaputten Teilen eines Geraets
  Eintrag: {ding, stellweg, platz, name, fenster [[von, bis, was], ...], bedarf, vorschlag, statt}   Zeiten in Sekunden seit 1970
  was: laeuft (am Holz: es brennt schon) | laedt | versorgt | anheizen (Bitte an den Menschen) | starten (guter Zeitpunkt) | senkt (Heizung abgesenkt)
  bedarf: der Plan nennt keine Uhrzeit, die App entscheidet jedes Viertel neu . vorschlag: nur ein Rat, nichts Eingeplantes
  fuellungen: nur am Holz und nur, wenn der Verteiler es sagt (HOLZ_ZWEI_V1): 2 = beim naechsten Anheizen zwei Fuellungen nacheinander
  statt: gilt nur, solange die App diesen Stellweg nicht stellt; sonst steht dort ihr eigener Lauf (ob sie stellt, weiss erst baender.py)
Quellen, in dieser Folge: Reihen des Plans je Platz (REIHEN) . Ladepunkte . was der Verteiler je Geraet weiter voraus weiss (attr.geplant_geraete, vt_11) .
Absicht je Stellweg, auch ihre Absenkung im Urlaub . angemeldete und empfohlene Haushaltsgeraete (attr.geraete) . Buchungen (attr.buchung).
unbekannt: Reihen des Plans, die hier niemand einordnet -- geplant_gate.py wird dann rot, die Seite bleibt, wie sie ist."""
import datetime as dt
import math
import re
import sys
import unicodedata

FASSUNG = 'GEPLANT_V1'
VIERTEL = 900
LOHNT_EUR = 0.05       # erst ab diesem Vorteil nennt die Seite einen guten Zeitpunkt
JETZT_S = 2 * VIERTEL  # so weit traegt eine Zeile, die nur "jetzt" meint (GERAET_ZWEI_VIERTEL_V1)
# Reihe der Anzeige -> Platz des Geraets, was es dann tut, ab welchem Wert
REIHEN = (('wp_laeuft', 'waermepumpe', 'laeuft', 0.5), ('heizstab', 'heizstab', 'laeuft', 0.05), ('auto', 'auto', 'laedt', 0.05), ('solar', 'solarthermie', 'laeuft', 0.5),
          ('holz', 'holzkessel', 'anheizen', 0.5), ('netzladen', 'hausakku', 'laedt', 0.05))
REIHE_WEG = {'netzladen': 'hausakku'}   # dieser Stellweg fuehrt die Reihe aus: stellt ihn die App nicht, wird daraus nichts
# jede Reihe der Plan-Datei ist eingeordnet: steckt in REIHEN (Name dort) oder ist kein Geraet (None)
PLAN_REIHEN = dict({k: None for k in ('pv', 'haushalt', 'netz', 'export', 'bedarf', 'tier2', 'erwartet', 'live', 'ww_strom', 'heiz_strom', 'wp_strom', 'wwstrom', 'heizstrom', 'floor_eff', 'unten', 'puffer', 'puffer_oben', 'soc', 'defizit',
                                      'ww_c', 'zusatzakku', 'akku_ein', 'akku_aus',   # was der Zusatzakku liefert, steht in geplant_geraete; der Ladestand und die Leistung des Hausakkus stehen als Kurve im Diagramm
                                      'ww_holz', 'ww_solar', 'ww_abbrand', 'ww_puffer', 'wp_th', 'wp_akku', 'wp_netz', 'auto_pv', 'auto_akku', 'auto_netz')},   # Teile einer Reihe, die selbst dasteht
                   wp_el='wp_laeuft', wp_an='wp_laeuft', ohm='heizstab', holz='holz', solar='solar', auto='auto', netzladen='netzladen')
# HOLZ_BRENNT_V1 (Paket 77, 01.01.2027): in der Reihe holz der Anzeige steckt neben dem Holz, das der Plan verlangt, auch das Feuer, das gerade noch brennt. Beides hiess anheizen: war es
# eben ausgegangen, bat die Seite bis zum naechsten Plan, sofort wieder anzuheizen. Gebeten wird nur um das Holz des Plans, das laufende Feuer laeuft.
# Rueckweg: sed -i 's/^HOLZ_BRENNT = True/HOLZ_BRENNT = False/' basis/geplant.py
HOLZ_BRENNT = True
HOLZ_KWH = 0.01   # ab so viel im Viertel verlangt der Plan Holz (wie zeitstrahl.py plan_reihen)
PLATZ_WEGE = ('hausakku', 'ladeziel', 'd2', 'sg_ready', 'auto', 'evcc_rahmen')   # ihr Fahrplan steht in den Reihen und im Lieferplan, die Absicht nennt nur die naechsten Viertel
TUN = ('laeuft', 'laedt', 'versorgt', 'anheizen', 'starten', 'senkt')   # dafuer hat die Seite ein Wort und eine Farbe; alles andere heisst dort laeuft
RUHE = ('', 'none', 'aus', 'frei', 'normal', 'halten', 'gesperrt', 'nicht_laden', 'rahmen')   # diese Woerter planen nichts ein; jedes andere, auch ein neues, steht im Zeitplan


def _zahl(x):
    if isinstance(x, bool):
        return None
    try:
        f = float(x)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError, OverflowError):
        return None


def _sek(s):
    """ISO mit Zone oder Sekunden -> Sekunden oder None"""
    if isinstance(s, (int, float)):
        return _zahl(s)
    try:
        t = dt.datetime.fromisoformat(s)
        return t.timestamp() if t.tzinfo is not None else None
    except (TypeError, ValueError):
        return None


def falten(s):
    s = str(s).lower()
    for a, b in (('\u00e4', 'ae'), ('\u00f6', 'oe'), ('\u00fc', 'ue'), ('\u00df', 'ss')):
        s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]', '', s)


def ohne_punkte(s):
    """ae, oe, ue mit Punkten wie in einer Entity-Id von Home Assistant: nur der Buchstabe"""
    return ''.join(c for c in unicodedata.normalize('NFKD', str(s)) if not unicodedata.combining(c))


def _dict(x):
    return x if isinstance(x, dict) else {}


def _liste(x):
    return x if isinstance(x, list) else []


def fenster(P, was, ab=0.5):
    """[[t, Wert], ...] im Viertelraster (Folge beliebig) -> [[von, bis, was], ...] der zusammenhaengenden Viertel ab der Schwelle"""
    W = [(_zahl(p[0]), _zahl(p[1])) for p in _liste(P) if isinstance(p, (list, tuple)) and len(p) == 2]
    return vereinen([[t, t + VIERTEL, was] for t, v in W if t is not None and v is not None and v >= ab])


def holz_fenster(P, F):
    """HOLZ_BRENNT_V1: die Viertel der Reihe holz -> anheizen, wo der Plan Holz verlangt, sonst laeuft (es brennt schon). Nennt der Plan seine Reihe nicht, bleibt alles anheizen"""
    Z, H = _liste(_dict(P).get('zeiten')), _dict(_dict(P).get('reihen')).get('holz')
    if not HOLZ_BRENNT or not isinstance(H, list) or not H or len(H) != len(Z):
        return F
    will = {_sek(z) for z, v in zip(Z, H) if (_zahl(v) or 0.0) > HOLZ_KWH}
    return vereinen([[t, t + VIERTEL, w if t in will else 'laeuft'] for a, b, w in F for t in range(a, b, VIERTEL)])


def vereinen(F):
    """ueberlappende und aneinander grenzende Fenster derselben Art werden eines"""
    out = []
    for a, b, w in sorted(F, key=lambda f: (f[2], f[0])):
        if out and out[-1][2] == w and a <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], int(b))
        else:
            out.append([int(a), int(b), w])
    return sorted(out)


def _paare(L, was):
    """[[ab, bis] | [ab, bis, was], ...] in ISO -> Fenster"""
    F = [(_sek(x[0]), _sek(x[1]), x[2] if len(x) > 2 else was) for x in _liste(L) if isinstance(x, (list, tuple)) and len(x) >= 2]
    return vereinen([[a, b, w] for a, b, w in F if a is not None and b is not None and a < b])


def aus_absicht(d, was='laeuft'):
    """die Zeilen eines Stellwegs -> (Fenster, bedarf). Eine Zeile mit Start und Ende im Zusatz meint diesen Lauf; Zeilen, die nur das laufende und das naechste
    Viertel nennen, sind kein Fahrplan: dort entscheidet die App jedes Viertel neu (bedarf). Reicht auch nur eine Zeile weiter, ist es einer. Eine Absenkung mit
    Anfang und Ende im Zusatz (Urlaub) steht schon Tage vorher da."""
    Z = [z for z in _liste(d.get('zeilen')) if isinstance(z, dict)]
    ab0 = min((x for x in (_sek(z.get('ab')) for z in Z) if x is not None), default=None)
    weit = max((x for x in (_sek(z.get('bis')) for z in Z) if x is not None), default=None)
    F, senkt, lauf = [], [], False
    for z in Z:
        u = _dict(_dict(z.get('zusatz')).get('absenken'))
        a, b = _sek(u.get('ab')), _sek(u.get('bis'))
        if a is not None and b is not None and a < b:
            senkt.append([a, b, 'senkt'])
        if str(z.get('wort')).lower() in RUHE + ('absenken',):
            continue
        s, e = _sek(_dict(z.get('zusatz')).get('start')), _sek(_dict(z.get('zusatz')).get('ende'))
        if s is not None and e is not None and s < e:
            F.append([s, e, was]); lauf = True
            continue
        a, b = _sek(z.get('ab')), _sek(z.get('bis'))
        if a is not None and b is not None and a < b:
            F.append([a, b, was])
    if not lauf and ab0 is not None and (weit or 0) <= ab0 + JETZT_S:
        return vereinen(senkt), any(str(z.get('wort')).lower() not in RUHE + ('absenken',) or z.get('wort') == 'frei' for z in Z)
    return vereinen(F + senkt), False


def _namen(d):
    """wie der Plan ein Haushaltsgeraet nennen kann: Name seines Profils, des Geraets oder des Dings"""
    g = _dict(d.get('geraet'))
    return {falten(x) for x in (_dict(g.get('ziel')).get('profil'), _dict(d.get('kennwerte')).get('name'), g.get('name'), d.get('name'), d.get('text'), d.get('id')) if isinstance(x, str) and x}


LADEN_WORT = re.compile('evcc|chargepower|charger|ladeleistung|ladepunkt|ladestation|ladesaeule|wallbox|evse')   # daran ist ein blosser Messpunkt als Wallbox zu erkennen ("Garage" allein heisst auch der Kuehlschrank dort)


def _entities(d):
    return [falten(e) for r in _dict(d.get('rollen')).values() for e in ([r] if isinstance(r, str) else r if isinstance(r, list) else [_dict(r).get('entity_id')] + _liste(_dict(r).get('entity_ids'))) if e]


def _ladepunkte(P, reihen, dinge):
    """ab zwei Ladepunkten: [(Ding | None, Name, Punkte)]; [] ohne -- dann steht die Summe am Auto. Ist keiner dem Auto des Hauses zuzuordnen, zeigt dessen Zeile die Summe.
    WALLBOX_MESSUNG_V1: steht der andere Ladepunkt schon als Geraet mit Leistungsmessung da, ist das seine Zeile (sonst stuende er zweimal im Zeitplan: einmal gemessen, einmal geplant)."""
    L = [(r.get('titel') or r['name'], r.get('punkte')) for r in _liste(reihen) if str(_dict(r).get('name')).startswith('ladepunkt_')]
    A = [d for d in dinge if d.get('platz') == 'auto']
    if len(L) < 2 or not A:
        return []
    N = [falten(t) for t, _p in L]
    ha = {falten(t): falten(ohne_punkte(t)) for t, _p in L}   # Home Assistant macht aus "Tuer" mit Umlaut "tur"
    passt = lambda n, E: any(len(x) > 2 and any(x in e for e in E) for x in {n, ha[n]})

    def zuordnen(alle, offen):
        z = {}
        for i in offen:   # heisst ein anderer Ladepunkt genauer (Garage links neben Garage) und passt auch, ist er gemeint
            T = [k for k, E in enumerate(alle) if passt(N[i], E) and not any(N[i] != m and N[i] in m and passt(m, E) for m in N)]
            if len(T) == 1 and T[0] not in z.values():
                z[i] = T[0]
        return z
    je = zuordnen([_entities(d) for d in A], range(len(L)))
    if not je:
        return []
    frei, rest = [k for k in range(len(A)) if k not in je.values()], [i for i in range(len(L)) if i not in je]
    if len(frei) == 1 and len(rest) == 1:   # ein Auto und ein Ladepunkt bleiben: sie gehoeren zusammen
        je[rest[0]] = frei[0]
    V = [d for d in dinge if d.get('art') == 'verbraucher' and not d.get('geraet') and LADEN_WORT.search(' '.join(_worte(d)))]
    mess = zuordnen([_worte(d) for d in V], [i for i in range(len(L)) if i not in je])
    return [(A[je[i]] if i in je else V[mess[i]] if i in mess else None, t, p) for i, (t, p) in enumerate(L)]


def _worte(d):
    """wie ein Messpunkt heissen kann: seine Entities und sein Name, gefaltet"""
    return _entities(d) + [falten(x) for x in (d.get('text'), d.get('name')) if isinstance(x, str)]


def bilden(P, reihen, absicht, dinge, jetzt):
    """P = die Plan-Datei des Verteilers; reihen = die Reihen der Anzeige ({name, punkte [[s, Wert]]}); absicht = absicht.json oder None; dinge = Dinge des Standorts."""
    A = _dict(_dict(P).get('attr'))
    D = [d for d in _liste(dinge) if isinstance(d, dict)]
    R = {r['name']: r.get('punkte') for r in _liste(reihen) if isinstance(r, dict) and isinstance(r.get('name'), str)}
    out = []

    def dazu(F, ding=None, stellweg=None, platz=None, name=None, bedarf=False, vorschlag=False, statt=None, fuellungen=None):
        F = [[f[0], f[1], f[2] if f[2] in TUN else 'laeuft'] for f in F if f[1] > jetzt]
        if F or bedarf:
            out.append({'ding': (ding or {}).get('id'), 'stellweg': stellweg, 'platz': platz if platz is not None else (ding or {}).get('platz'),
                        'name': str(name or _dict((ding or {}).get('geraet')).get('name') or (ding or {}).get('name') or (ding or {}).get('text') or stellweg or platz or 'Ger\u00e4t')[:60],
                        'fenster': F, 'bedarf': bool(bedarf and not F), 'vorschlag': bool(vorschlag), 'statt': statt, **({'fuellungen': 2} if fuellungen == 2 else {})})

    lp = _ladepunkte(P, reihen, D)
    for d, t, p in lp:
        dazu(fenster(p, 'laedt', 0.05), ding=d, name=None if d else t)
    for n, platz, was, ab in REIHEN:
        if n == 'auto' and lp:
            continue
        # WP_STROM_V1: sagt der Plan selbst, wann sie laeuft, gilt das; der Strom einer Waermepumpe ohne Puffer steht auch da, wenn sie von sich aus heizt
        F = fenster(R.get(n), was, ab) or (fenster(R.get('wp'), was, 0.05) if n == 'wp_laeuft' and not _liste(R.get(n)) else [])
        dazu(holz_fenster(P, F) if n == 'holz' else F, platz=platz, stellweg=REIHE_WEG.get(n), fuellungen=_dict(A.get('holz_ladung')).get('fuellungen') if n == 'holz' else None)
    weiter = {}   # was der Verteiler ueber die naechsten zwei Viertel hinaus weiss, je Stellweg oder Ding
    for k, e in enumerate(_liste(_dict(A.get('geplant_geraete')).get('liste'))):
        if isinstance(e, dict):
            weiter[e.get('stellweg') or (k, e.get('ding'))] = e
    if not any(e.get('platz') == 'zusatzakku' for e in weiter.values()):   # ein Plan vor V166: die ersten acht Viertel
        dazu(vereinen([[t, t + VIERTEL, 'versorgt'] for t in (_sek(x) for x in _liste(_dict(A.get('delta2')).get('viertel'))) if t is not None]), platz='zusatzakku')
    je_id = {d.get('id'): d for d in D}
    fertig, kaputt, namen = {}, {}, set()
    S = _dict(_dict(absicht).get('stellwege'))
    for sw in sorted(S):
        d = _dict(S[sw])
        ding = je_id.get(sw[5:]) if sw.startswith('ding_') else None
        w = weiter.pop(sw, None)
        if not str(d.get('status', 'OK')).startswith('OK'):
            kaputt[(ding or {}).get('id')] = sw
            continue
        if sw in PLATZ_WEGE:
            continue
        F, bedarf = aus_absicht(d)
        if w is not None:   # der ganze Fahrplan; ist er leer, bleibt nach Bedarf nur stehen, wo die Absicht das Geraet gerade will (ein Heizstab nimmt auch Ueberschuss, den der Plan nicht kennt)
            F, bedarf = _paare(w.get('fenster'), w.get('was') or 'laeuft'), bedarf and any(str(_dict(z).get('wort')).lower() not in RUHE for z in _liste(d.get('zeilen')))
        if _dict(_dict((ding or {}).get('geraet')).get('ziel')).get('art') in ('einmal', 'frist'):
            bedarf = False   # wartet auf eine Anmeldung oder auf seine Frist
        dazu(F, ding=ding, stellweg=sw, platz=d.get('platz'), bedarf=bedarf)
        if F and ding:
            fertig[ding.get('id')] = sw
    wer = lambda n: next(iter(sorted((d for d in D if falten(n) in _namen(d)), key=lambda d: (d.get('id') not in fertig, d.get('id') in kaputt, not d.get('geraet')))), None)   # von zweien gleichen Namens das, das die App stellt
    for e in weiter.values():
        dazu(_paare(e.get('fenster'), e.get('was') or 'laeuft'), ding=je_id.get(e.get('ding')), stellweg=e.get('stellweg'), platz=e.get('platz'))
    for n, g in _dict(A.get('geraete')).items():
        ding, g = wer(n), _dict(g)
        an = g.get('angemeldet') is True
        if not (an or (_zahl(g.get('ersparnis_eur')) or 0) >= LOHNT_EUR):
            continue
        F = _paare([[g.get('start'), g.get('ende')]], 'laeuft' if an else 'starten')
        dazu(F, ding=ding, name=n, vorschlag=not an, statt=fertig.get((ding or {}).get('id')) or (kaputt.get(ding.get('id')) if an and ding else None))   # meldet das Geraet, das die App stellt, einen Fehler, wird aus der Anmeldung nichts
        if F and an:
            namen.add(n)
    for n, b in _dict(A.get('buchung')).items():
        if n not in namen:
            dazu(_paare([[_dict(b).get('von'), _dict(b).get('bis')]], 'laeuft'), ding=wer(n), name=n, statt=fertig.get((wer(n) or {}).get('id')))
    unbekannt = sorted(k for k, v in _dict(_dict(P).get('reihen')).items() if k not in PLAN_REIHEN and not re.match(r'auto_lp\d+$', str(k)))
    return {'fassung': FASSUNG, 'liste': out, 'unbekannt': unbekannt}


def eintraege(plan):
    """aus plan_anzeige.json -> [Eintrag, ...]"""
    return [e for e in _liste(_dict(_dict(plan).get('geplant')).get('liste')) if isinstance(e, dict)]


# ---------------- Selbsttest ----------------
def selbsttest():
    f = []

    def ck(b, t):
        f.append(bool(b)); print('  %s %s' % ('ok  ' if b else 'FEHL', t))
    q = 1797932700
    iso = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat()
    zl = lambda a, b, w, **z: {'ab': iso(q + a * VIERTEL), 'bis': iso(q + b * VIERTEL), 'wort': w, 'zusatz': z}
    D = [{'id': 'wp', 'platz': 'waermepumpe'}, {'id': 'auto', 'platz': 'auto', 'rollen': {'lade_kw': {'entity_id': 'sensor.evcc_carport_charge_power'}}}, {'id': 'gs', 'name': 'Geschirrsp\u00fcler'},
         {'id': 'neu', 'name': 'Neues Ding', 'geraet': {'name': 'Neues Ger\u00e4t'}}, {'id': 'bad', 'name': 'Bad'}, {'id': 'leg', 'name': 'Legionellen'}, {'id': 'sp', 'name': 'Speicherheizung'}]
    re_ = lambda n, *W, **k: dict({'name': n, 'punkte': [[q + i * VIERTEL, w] for i, w in enumerate(W)]}, **k)

    def B(P=None, R=(), S=None, j=q + 10):
        return bilden(P or {}, list(R), None if S is None else {'stellwege': {k: dict({'status': 'OK'}, **v) for k, v in S.items()}}, D, j)
    L = lambda *a, **k: {(e['ding'] or e['name']): e for e in B(*a, **k)['liste'] if not e['statt']}   # hier stellt die App jeden Stellweg
    x = B(R=[re_('wp_laeuft', 0, 1, 1, 0, 1), re_('holz', 0, 0.6), re_('netzladen', 0, 0, 2.0)])['liste']
    ck([(e['platz'], e['fenster']) for e in x] == [('waermepumpe', [[q + 900, q + 2700, 'laeuft'], [q + 3600, q + 4500, 'laeuft']]), ('holzkessel', [[q + 900, q + 1800, 'anheizen']]),
                                                   ('hausakku', [[q + 1800, q + 2700, 'laedt']])], 'Reihen des Plans je Platz: zusammenhaengende Viertel, getrennte Laeufe getrennt')
    ck([[e['fenster'] for e in B(R=r_)['liste']] for r_ in ([re_('wp', 0.8, 0.8), re_('wp_laeuft', 0, 0)], [re_('wp', 0.8, 0)])] == [[], [[[q, q + 900, 'laeuft']]]], 'WP_STROM_V1 heizt sie von sich aus, ist das nicht geplant; ohne die Reihe, wann sie laeuft, gilt ihr Strom')
    ck(fenster([[q + 900, 9.0], [q, 9.0], [q + 5400, 9.0], [q + 1800, 'x']], 'versorgt') == [[q, q + 1800, 'versorgt'], [q + 5400, q + 6300, 'versorgt']], 'Viertel in beliebiger Folge')
    hz_ = lambda *H: [e['fenster'] for e in B({'zeiten': [iso(q + i * VIERTEL) for i in range(6)], 'reihen': {'holz': list(H)}}, R=[re_('holz', 1, 1, 0, 0, 1, 1)])['liste']]
    ck([hz_(0, 0, 0, 0, 9.0, 9.0), hz_(0, 9.0, 0, 0, 0, 0), hz_(9.0, 9.0, 0, 0, 9.0, 9.0), hz_(9.0)] ==
       [[[[q, q + 1800, 'laeuft'], [q + 3600, q + 5400, 'anheizen']]], [[[q, q + 900, 'laeuft'], [q + 900, q + 1800, 'anheizen'], [q + 3600, q + 5400, 'laeuft']]]] + [[[[q, q + 1800, 'anheizen'], [q + 3600, q + 5400, 'anheizen']]]] * 2,
       'HOLZ_BRENNT_V1 gebeten wird nur um Holz, das der Plan verlangt; was noch brennt, laeuft; ohne die Reihe des Plans wie bisher')
    ck([[e.get('fuellungen') for e in B({'attr': {'holz_ladung': h_}}, R=[re_('wp_laeuft', 0, 1), re_('holz', 0, 0.6)])['liste']] for h_ in ({'fuellungen': 2}, {}, None, 7, {'fuellungen': 'x'})] == [[None, 2]] + [[None, None]] * 4,
       'HOLZ_ZWEI_V1 zwei Fuellungen stehen am Holz und nur dort; kaputte Angaben sagen nichts')
    x = L(S={'ding_neu': {'zeilen': [zl(0, 5, 'aus'), zl(5, 9, 'irgendwas')]}})
    ck(x['neu']['fenster'] == [[q + 4500, q + 8100, 'laeuft']] and x['neu']['name'] == 'Neues Ger\u00e4t' and not x['neu']['bedarf'], 'ein neues Geraet mit einem neuen Wort steht von selbst da')
    ck(L(S={'noch_nie_gesehen': {'zeilen': [zl(0, 8, 'gern')]}})['noch_nie_gesehen']['fenster'] == [[q, q + 7200, 'laeuft']], 'auch ein Stellweg ohne Ding')
    x = L(S={'ding_leg': {'zeilen': [zl(0, 40, 'aus', start=iso(q + 36000), ende=iso(q + 43200), frist=iso(q + 90000)), zl(40, 48, 'gern', start=iso(q + 36000), ende=iso(q + 43200))]}})
    ck(x['leg']['fenster'] == [[q + 36000, q + 43200, 'laeuft']], 'Aufgabe mit Frist: Start bis Ende')
    x = L(S={'ding_leg': {'zeilen': [zl(0, 1, 'gern', start=iso(q - 3600), ende=iso(q + 900))]}})
    ck(x['leg']['fenster'] == [[q - 3600, q + 900, 'laeuft']] and not x['leg']['bedarf'], 'im letzten Viertel des Laufs bleibt er stehen')
    x = L(S={'ding_bad': {'zeilen': [zl(0, 2, 'vorladen')]}, 'ding_gs': {'zeilen': [zl(0, 2, 'frei')]}, 'heizkurve': {'platz': 'haus', 'zeilen': [zl(0, 2, 'normal')]}, 'ding_neu': {'status': 'FEHLER: x', 'zeilen': [zl(0, 8, 'gern')]}})
    ck('heizkurve' not in x and 'haus' not in x and x['bad']['bedarf'] and not x['bad']['fenster'] and x['gs']['bedarf'] and 'neu' not in x, 'nur jetzt entschieden: nach Bedarf, kein erfundenes Fenster; ein Fehler plant nichts')
    x = L({'attr': {'geplant_geraete': {'liste': [{'stellweg': 'ding_sp', 'was': 'laedt', 'fenster': [[iso(q + 7200), iso(q + 9000)]]}, {'ding': 'akku2', 'platz': None, 'was': 'versorgt', 'fenster': [[iso(q), iso(q + 900)]]}]}}},
          S={'ding_sp': {'zeilen': [zl(0, 2, 'aus')]}})
    ck(x['sp']['fenster'] == [[q + 7200, q + 9000, 'laedt']] and [e for e in x.values() if e['fenster'][0][2] == 'versorgt'], 'was der Verteiler weiter voraus weiss, gilt vor den zwei Vierteln der Absicht')
    u = {'ab': iso(q + 86400), 'bis': iso(q + 172800), 'wert': -100}
    x = L(S={'heizkurve': {'platz': 'haus', 'zeilen': [zl(0, 2, 'normal', absenken=u)]}})['heizkurve']
    ck(x['fenster'] == [[q + 86400, q + 172800, 'senkt']] and x['platz'] == 'haus', 'Urlaub: die Absenkung steht schon vorher da')
    x = L(S={'heizkurve': {'platz': 'haus', 'zeilen': [zl(0, 2, 'absenken', absenken=dict(u, ab=iso(q - 7200)))]}})['heizkurve']
    ck(x['fenster'] == [[q - 7200, q + 172800, 'senkt']] and not L({'attr': {'urlaub': {'aktiv': True, 'bis': iso(q + 9000)}}}), 'sie bleibt, solange sie laeuft; wo nichts absenkt, steht auch nichts')
    x = L(S={'heizkurve': {'platz': 'haus', 'zeilen': [zl(0, 2, 'anheben', absenken=u)]}})['heizkurve']
    ck(x['fenster'] == [[q + 86400, q + 172800, 'senkt']], 'Anheben fuer jetzt neben einer Absenkung: kein erfundenes Fenster')
    x = L({'attr': {'geraete': {'Geschirrsp\u00fcler': {'start': iso(q + 900), 'ende': iso(q + 9000), 'angemeldet': True}}}}, S={'ding_gs': {'status': 'FEHLER: x', 'zeilen': []}})
    ck(not x, 'angemeldet, aber das Geraet meldet einen Fehler: nichts eingeplant')
    x = L({'attr': {'buchung': {'Speicherheizung': {'von': iso(q), 'bis': iso(q + 27000)}}, 'geplant_geraete': {'liste': [{'platz': 'waermepumpe', 'was': 'laeuft', 'fenster': [[iso(q), iso(q + 900)]]}, {'platz': 'wellenbad', 'was': 'laeuft', 'fenster': [[iso(q), iso(q + 900)]]}]}}},
          S={'ding_sp': {'zeilen': [zl(4, 10, 'gern')]}})
    ck(x['sp']['fenster'] == [[q + 3600, q + 9000, 'laeuft']] and {'waermepumpe', 'wellenbad'} <= {e['platz'] for e in x.values()}, 'eigener Lauf vor der Buchung; zwei Plaetze ohne Ding stehen beide da')
    ck(L(S={'ding_neu': {'zeilen': [zl(0, 2, 'gern'), zl(2, 40, 'aus')]}})['neu']['fenster'] == [[q, q + 1800, 'laeuft']], 'ein Fahrplan behaelt auch die letzte halbe Stunde seines Laufs')
    ck(not L(S={'ding_neu': {'zeilen': [zl(0, 2, 'gesperrt')]}}), 'gesperrt ist nicht nach Bedarf')
    x = L({'attr': {'geplant_geraete': {'liste': [{'stellweg': 'ding_neu', 'ding': 'neu', 'was': 'laeuft', 'fenster': [[iso(q + 3600), iso(q + 7200)]]}]}}}, S={'ding_neu': {'status': 'FEHLER: x', 'zeilen': []}})
    ck(not x, 'ein Geraet mit Fehler zeigt auch keinen Fahrplan')
    g = {'start': iso(q + 900), 'ende': iso(q + 9000), 'angemeldet': False, 'ersparnis_eur': 0.2}
    x = L({'attr': {'geraete': {'Geschirrsp\u00fcler': g, 'Mangel': dict(g, angemeldet=True), 'Trockner': dict(g, ersparnis_eur=0.01)}, 'buchung': {'Sauna': {'von': iso(q), 'bis': iso(q + 7200)}}}})
    ck(x['gs']['vorschlag'] and x['gs']['fenster'][0][2] == 'starten' and x['Mangel']['fenster'][0][2] == 'laeuft' and not x['Mangel']['vorschlag'] and 'Trockner' not in x and x['Sauna']['fenster'],
       'Haushaltsgeraete: Rat, angemeldeter Lauf, kein Rat ohne Vorteil; Buchung')
    x = L({'attr': {'geraete': {'Geschirrsp\u00fcler': dict(g, angemeldet=True)}}}, S={'ding_gs': {'zeilen': [zl(4, 5, 'gern', start=iso(q + 3600), ende=iso(q + 9000))]}})
    ck(x['gs']['fenster'] == [[q + 3600, q + 9000, 'laeuft']], 'was die App selbst startet, gilt vor der Empfehlung')
    au, lp = re_('auto', 11, 11, 0), (re_('ladepunkt_1', 0, 11, 0, titel='Carport'), re_('ladepunkt_2', 11, 0, 0, titel='Garage'))
    x = L(R=(au,) + lp)
    ck(x['auto']['fenster'] == [[q + 900, q + 1800, 'laedt']] and x['Garage']['fenster'] == [[q, q + 900, 'laedt']], 'zweites Auto: jeder Ladepunkt mit seinem Fahrplan')
    x = B(R=(au, lp[1], re_('ladepunkt_3', 11, titel='Hof')))['liste']
    ck([(e['platz'], e['fenster']) for e in x] == [('auto', [[q, q + 1800, 'laedt']])], 'kein Ladepunkt dem Auto zuzuordnen: die Summe, nichts doppelt')
    dm = lambda i, e_, t_: {'id': i, 'art': 'verbraucher', 'platz': None, 'text': t_, 'rollen': {'w': e_}}
    dl = lambda *V: sorted(((e['ding'], e['name'], e['fenster']) for e in bilden({}, [au, *lp], None, D + list(V), q)['liste']), key=str)
    x, w1, w2 = dl(dm('m1', 'sensor.evcc_garage_charge_power', 'Zweite Wallbox')), [('auto', 'Auto', [[q + 900, q + 1800, 'laedt']])], [[q, q + 900, 'laedt']]
    ck([(a, c) for a, _b, c in x] == [('auto', w1[0][2]), ('m1', w2)], 'WALLBOX_MESSUNG_V1: die zweite Wallbox steht als Geraet mit Leistungsmessung da -- eine Zeile, nicht zwei %s' % x)
    x = dl(dm('m1', 'sensor.shelly_3em_power', 'Wallbox Garage'))
    ck([a for a, _b, c in x if c == w2] == ['m1'], 'WALLBOX_MESSUNG_V1: auch am Namen zu erkennen')
    x = dl(dm('m1', 'sensor.garage_kuehlschrank_power', 'Kuehlschrank Garage'), dm('m2', 'sensor.garage_rolladen_leistung', 'Rolladen Garage'))
    ck([(a, b) for a, b, c in x if c == w2] == [(None, 'Garage')], 'WALLBOX_MESSUNG_V1: anderes in der Garage bekommt den Fahrplan nicht %s' % x)
    x = dl(dm('m1', 'sensor.evcc_garage_charge_power', 'A'), dm('m2', 'sensor.wallbox_garage_w', 'B'))
    ck([(a, b) for a, b, c in x if c == w2] == [(None, 'Garage')], 'WALLBOX_MESSUNG_V1: zwei passen -- keiner, nicht der falsche')
    tl = [lp[0], {'name': 'ladepunkt_2', 'titel': 'T\u00fcr', 'punkte': [[q, 11.0]]}, dict(lp[1], name='ladepunkt_3', titel='T\u00fcr links')]; dt_ = lambda *V: {(e['ding'], e['name'] if e['ding'] is None else '') for e in bilden({}, [au, *tl], None, D + list(V), q)['liste'] if e['fenster'] == w2}
    x = [dt_(*V) for V in ((dm('m1', 'sensor.evcc_tur_charge_power', 'A'), dm('m2', 'sensor.evcc_tur_links_charge_power', 'B')), (dm('m1', 'sensor.evcc_tur_charge_power', 'A'),), (dm('m2', 'sensor.evcc_tur_links_charge_power', 'B'),), (dm('m2', 'sensor.wallbox_neu', 'Wallbox T\u00fcr links'),))]
    ck(x == [{('m1', ''), ('m2', '')}, {('m1', ''), (None, 'T\u00fcr links')}, {(None, 'T\u00fcr'), ('m2', '')}, {(None, 'T\u00fcr'), ('m2', '')}], 'WALLBOX_MESSUNG_V1: Umlaut, zwei aehnliche Namen, umbenannte Entity %s' % ascii(x))
    x = dl(dm('m1', 'sensor.evcc_carport_charge_power', 'Wallbox'))
    ck([(a, b) for a, b, c in x if c == w2] == [(None, 'Garage')] and ('auto', w1[0][2]) in [(a, c) for a, _b, c in x] and not any(a == 'm1' for a, _b, _c in x), 'WALLBOX_MESSUNG_V1: was dem Auto gehoert, bleibt beim Auto')
    D2 = [{'id': 'a1', 'platz': 'auto', 'rollen': {'lade_kw': 'sensor.evcc_carport_charge_power'}}, {'id': 'a2', 'platz': 'auto', 'rollen': {'lade_kw': 'sensor.zwei'}}]
    x = [(e['ding'], e['fenster']) for e in bilden({}, [au, *lp], None, D2, q)['liste']]; y = [(e['ding'], e['fenster']) for e in bilden({}, [au, *lp], None, D2[::-1], q)['liste']]
    ck(x == y == [('a1', [[q + 900, q + 1800, 'laedt']]), ('a2', [[q, q + 900, 'laedt']])], 'zwei Autos mit je einer Zeile: jedes bekommt seinen Ladepunkt')
    for g_ in (lp_ := (re_('ladepunkt_1', 11, 0, titel='Garage'), re_('ladepunkt_2', 0, 11, titel='Garage links')), lp_[::-1]):
        x = {e['ding'] or e['name']: e['fenster'] for e in bilden({}, [au, *g_], None, [{'id': 'a1', 'platz': 'auto', 'rollen': {'lade_kw': 'sensor.evcc_garage_links_p'}}], q)['liste']}
        ck(x == {'a1': [[q + 900, q + 1800, 'laedt']], 'Garage': [[q, q + 900, 'laedt']]}, 'Garage und Garage links: der genauere Name gewinnt, in jeder Folge')
    mk = [{'id': 'k7', 'text': 'Kueche', 'geraet': {'name': 'Miele K\u00fcche', 'ziel': {'art': 'einmal', 'profil': 'Geschirrsp\u00fcler'}}}]
    x = bilden({'attr': {'geraete': {'Geschirrsp\u00fcler': dict(g, angemeldet=True)}}}, [], {'stellwege': {'ding_k7': {'zeilen': [zl(4, 5, 'gern', start=iso(q + 3600), ende=iso(q + 9000))]}}}, mk, q)['liste']
    y = bilden({'attr': {'geraete': {'Geschirrsp\u00fcler': dict(g, angemeldet=True)}}}, [], {'stellwege': {'ding_k7': {'zeilen': [zl(4, 5, 'gern', start=iso(q + 3600), ende=iso(q + 9000))]}}}, [{'id': 'mess', 'name': 'Geschirrsp\u00fcler'}] + mk, q)['liste']
    ck([e['statt'] for e in x + y] == [None, 'ding_k7'] * 2, 'die Anmeldung bleibt dahinter stehen, falls die App das Geraet nicht stellt')
    x, y = [[e for e in w_ if not e['statt']] for w_ in (x, y)]
    ck(len(y) == 1 and y[0]['ding'] == 'k7', 'ein Mess-Ding gleichen Namens bekommt den Lauf nicht noch einmal')
    ck(len(x) == 1 and x[0]['ding'] == 'k7', 'dasselbe Haushaltsgeraet unter dem Namen seines Profils steht nicht doppelt')
    ck(B({'reihen': {'pv': [1], 'auto_lp2': [1], 'pool': [1]}})['unbekannt'] == ['pool'], 'eine Reihe, die niemand einordnet, wird genannt')
    ck(L({'attr': {'delta2': {'viertel': [iso(q + 900), iso(q)]}}})['zusatzakku']['fenster'] == [[q, q + 1800, 'versorgt']], 'Zusatzakku aus einem Plan vor V166')
    ck(bilden(None, None, None, None, q)['liste'] == [] and bilden({'attr': 3, 'reihen': []}, [1], {'stellwege': {'a': 1, 'b': {'zeilen': [1, {'ab': 'x'}]}}}, [1], q)['fassung'] == FASSUNG, 'leere und kaputte Eingaben')
    print('SELBSTTEST %s: %d Pruefungen, %d Fehler' % (FASSUNG, len(f), f.count(False)))
    return 1 if False in f else 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
