"""waermekern.py (WAERMEKERN_V1) -- der neue Waermeplaner: Bruecke zu waermekern.c und die Eingaenge aus E.

Rechnet nur, schaltet nichts. eingang(E, jetzt, P) -> Lage des Hauses fuer den Kern (Puffer, Boiler, Holz, Sonne, Hausakku; 72 h in Vierteln),
planen(e) -> Fahrplan fuer Waermepumpe und Feuer. Ohne passende Bibliothek oder in einer Lage, die der Kern noch nicht kennt, kommt Nicht(grund);
der Aufrufer behaelt dann seinen bisherigen Plan. Kein numpy, keine Pakete."""
import base64, ctypes as C, datetime as dt, importlib.util, math, os, platform, tempfile, time, zlib

NM, MM, SM, HZ, M = 400, 16, 16, 288, 12
NW = 40   # Stuetzstellen fuer den Wert der Waerme am Ende
_d, _i = C.c_double, C.c_int
STUFEN = ((24, 250, .05), (6, 500, .05), (2, 1500, .03))   # viele kurze Anlaeufe, nur die besten weiter (gemessen: eine lange Suche bleibt stecken)


class Nicht(Exception):
    """Der neue Planer rechnet diese Lage nicht; der Text sagt, warum."""


class Ein(C.Structure):   # dieselbe Reihenfolge wie Ein in waermekern.c, groesse() prueft es beim Laden
    _fields_ = ([(x, _i) for x in 'N M S FQ wp0 nah minlauf sparen'.split()]
                + [(x, _d) for x in 'c vb QF PTH WWB KW rk PEL_FC hlz start ww fvv res_eur fehl_eur hand_eur bkorr kap lo lade gib eta ent soc0 ew exportct notct netzauf b0'.split()]
                + [('feuer0', _i), ('muss', _i), ('t0', _d * MM)] + [(x, _d * NM) for x in 'T PV tmin vor pr'.split()]
                + [('fok', _i * NM), ('bed', _d * NM * SM), ('g', _d * NM * SM), ('gew', _d * SM), ('pvf', _d * SM), ('art', _i), ('netzladen', _i)]
                + [(x, _d) for x in 'dkost tbn el ziel wm'.split()]
                + [('zu_', _i * NM), ('stufen', _i), ('fbh', _i), ('inv', _d * 9), ('DD', _d * 3), ('BB', _d * 3), ('WW_', _d * 3), ('GG', _d * 3), ('gewi', _d * NM)]
                + [(x, _d) for x in 'K_ qmax soll hi'.split()] + [('ende', _d * 3), ('dt', _d), ('wpnetz', _d), ('decke', _d), ('zapf', _d * NM), ('res', _d * NM), ('resan', _i)] + [(x, _d) for x in 'PA PB GU VI C0 C1'.split()] + [('tq', _d * NM), ('steh', _d), ('tu', _d), ('wert', _d * NW), ('dw', _d), ('luft', _d), ('nach', _i), ('fnach', _d * NM), ('fmit', _d * NM), ('frueh', _d), ('eigen', _d), ('heute', _i), ('stab', _d), ('stabg', _d), ('stabp', _i)])


STEH_C, STEH_ANTEIL = 20., .00425   # Verlust des Puffers im Stehen je Stunde und Grad ueber 20 C, Anteil am Inhalt: gemessen am Referenzstandort, gilt ohne Angabe des Waermeplans
ANFANG = {'bedarf': 1.2, 'puffer': .8, 'zapf': 1.}   # vorsichtig: das Haus braucht mehr, der Puffer haelt weniger, als die Angaben sagen


_L = None


def _aus_text():
    """Die uebersetzte Bibliothek liegt als Text in waermekern_so.py: so geht sie denselben Weg wie jeder andere Code der App. Geladen wird sie aus dem Arbeitsspeicher, sonst aus einer
    Datei, die danach gleich wieder weg ist."""
    art = {'aarch64': 'arm64', 'arm64': 'arm64', 'x86_64': 'pc', 'amd64': 'pc'}.get(platform.machine().lower()); p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'basis', 'waermekern_so.py')
    if not art: raise Nicht('kein Kern fuer %s' % platform.machine())
    try: s = importlib.util.spec_from_file_location('waermekern_so', p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); b = zlib.decompress(base64.b64decode(m.KERN[art]))
    except Exception as e: raise Nicht('Kern fehlt: %s' % type(e).__name__)
    fd = None
    try: fd = os.memfd_create('waermekern'); os.write(fd, b); return C.CDLL('/proc/self/fd/%d' % fd)
    except (OSError, AttributeError): pass
    finally:
        if fd is not None: os.close(fd)
    fd, q = tempfile.mkstemp(suffix='.so')
    try:
        with os.fdopen(fd, 'wb') as f: f.write(b)
        return C.CDLL(q)
    finally: os.unlink(q)


def laden(pfad=None):
    """-> die Bibliothek fuer diesen Rechner oder Nicht."""
    global _L
    if _L is not None and pfad is None: return _L
    p = pfad or os.environ.get('WAERMEKERN')
    try: L = C.CDLL(p) if p else _aus_text(); g = L.groesse()
    except (OSError, AttributeError) as e: raise Nicht('Kern laedt nicht: %s' % str(e)[:80])
    if g != C.sizeof(Ein): raise Nicht('Kern passt nicht zur Bruecke (%d statt %d)' % (g, C.sizeof(Ein)))
    L.suche.restype = L.verlauf.restype = _d; L.suche.argtypes = [C.c_void_p] * 3 + [_i, _i, C.c_uint64, _d, C.c_void_p]; L.verlauf.argtypes = [C.c_void_p] * 6
    L.umzug.argtypes = [_d]; L.umzug(.5); _L = L; return L


def _suche(e, plaene, ne, saat, T):
    n = e.N; plaene = [([1] * e.muss + list(p[0])[e.muss:], p[1]) for p in plaene] if e.muss else plaene; w = (C.c_uint8 * (n * len(plaene)))(*[x for p in plaene for x in p[0]]); f = (C.c_uint8 * (n * len(plaene)))(*[x for p in plaene for x in p[1]]); inf = (C.c_int64 * 3)()
    z = laden().suche(C.byref(e), w, f, len(plaene), ne, saat, T, inf); return z, list(w[:n]), list(f[:n])


FRISCH = 3   # nur einige Anlaeufe beginnen beim vorigen Plan: sonst schleppt die Suche einen ueberholten Plan von Lauf zu Lauf mit (ein Januartag: 7 EUR daneben)


HAUS_CT = 0.   # ct Aufschlag auf Netzstrom des Hauses in den Tagen danach. Den Akku bis zur naechsten Aufladung haelt die Regel des Hauses frei (Untergrenze der Waermepumpe, waermeplaner_rechnen)
VERSATZ = (-144, -96, -24, 24, 96, 144)   # Viertel, um die ein Feuer probeweise verlegt wird


def _nach_bedarf(e, w, unter, vor):
    """Feuer erst, wenn der Puffer mit der Waermepumpe w sonst unter 'unter' kWh faellt: je das letzte erlaubte Viertel davor. Gibt der Suche die richtige Anzahl."""
    n = e.N; f = [0] * n; ab = e.feuer0
    for _ in range(8):
        pu = verlauf(e, w, f)[0]; i = next((k for k in range(ab, n) if (pu[k] - e.KW) * e.rk < unter), None)
        if i is None: break
        j = max(ab, i - vor)
        while j > ab and not e.fok[j]: j -= 1
        if not e.fok[j]: j = next((k for k in range(ab, n) if e.fok[k]), None)
        if j is None: break
        f[j] = 1; ab = j + e.FQ
    return f


def _mit_feuer(e, frisch, vorig, saat, uhr):
    """Suche fuer Haeuser mit Holz. Zwoelf kurze Anlaeufe (beim vorigen Plan, frisch, nach Bedarf), die besten vier laenger; dann um den besten herum gezielt ein Feuer weniger, eines
    mehr, eines verlegt, je kurz nachgebessert, bis nichts mehr hilft. Die Zufallsschritte allein kommen von einer falschen Zahl von Feuern nicht weg. -> (Plaene, vollstaendig)"""
    n = e.N; key = lambda x: x[0]; ueb = frisch[1][0]; B = [(ueb, _nach_bedarf(e, ueb, a, b)) for a, b in ((5, 0), (15, 2), (30, 4), (45, 4))]; P = []; da = set()
    def besser(p, ne, s, T=.05): return min(_suche(e, [(p[1], p[2])], ne, saat * 1000 + s, T), p, key=key)
    for j in range(12):
        P.append(_suche(e, frisch + vorig if j % 4 == 0 else frisch if j % 4 == 1 else [B[j // 2 % 4]], 250, saat * 1000 + j + 1, .05))
        if uhr(): return P, False
    P = sorted(P, key=key)[:4]
    for j, p in enumerate(P):
        P[j] = besser(p, 400, 500 + j)
        if uhr(): return P, False
    for r in range(3):
        P.sort(key=key); b = P[0]; F = [k for k in range(n) if b[2][k]]; L = [F + [k] for k in range(8 + 16 * r, n, 48)]; Z = []
        for k in F: o = [x for x in F if x != k]; L += [o] + [o + [k + d] for d in VERSATZ]
        for j, f in enumerate(L):
            f = [k if 0 <= k < n and e.fok[k] else next((x for x in range(max(0, k), n) if e.fok[x]), None) for k in f]   # nicht erlaubt: das naechste erlaubte Viertel
            if None in f or (s := tuple(sorted(f))) in da: continue
            da.add(s); Z.append(_suche(e, [(b[1], [int(k in f) for k in range(n)])], 80, saat * 1000 + 700 + 200 * r + j, .05))
            if uhr(): return P + Z, False
        P = sorted(P + [besser(p, 400, 600 + 10 * r + j) for j, p in enumerate(sorted(Z, key=key)[:3])], key=key)[:4]
        if uhr(): return P, False
        if P[0][0] > b[0] - .02: break
    return [besser(p, 1500, 650 + j, .03) for j, p in enumerate(P[:2])], True


def planen(e, start=(), saat=1, zeit_s=20.0, stufen=STUFEN):
    """-> (Kosten, Waermepumpe je Viertel, Feuerbeginn je Viertel, vollstaendig). Nach zeit_s gilt der beste Plan bis dahin."""
    t0 = time.monotonic(); n = e.N; nul = [0] * n; ueb = [int(e.g[0][i] > .55 and not e.zu_[i]) for i in range(n)]
    for i in range(n):   # Laeufe unter dem Mindestlauf nicht als Anfang anbieten
        if ueb[i] and not (i and ueb[i - 1]) and not (i + 1 < n and ueb[i + 1]): ueb[i] = 0
    st = [(nul, nul), (ueb, nul)]; frisch = list(st); P = []; voll = True
    for w, f in start:   # der vorige Plan, ohne gesperrte Viertel und ohne Reste unter dem Mindestlauf (ein laufender Lauf darf enden)
        if len(w) != n: continue
        w = [0 if e.zu_[i] else x for i, x in enumerate(w)]; i = 0
        while i < n:
            j = i
            while j < n and w[j]: j += 1
            if 0 < j - i < e.minlauf: w[i:j] = [0] * (j - i)
            i = max(j, i + 1)
        st.append((w, f))
    holz = e.art == 0 and e.QF > 0 and any(e.fok[i] for i in range(n)) and stufen is STUFEN
    if holz: P, voll = _mit_feuer(e, frisch, st[2:], saat, lambda: time.monotonic() - t0 > zeit_s)
    for j in range(0 if holz else stufen[0][0]):
        P.append(_suche(e, frisch if j % FRISCH else st, stufen[0][1], saat * 1000 + j + 1, stufen[0][2]))
        if time.monotonic() - t0 > zeit_s: voll = False; break
    for m, ne, T in stufen[1:] if voll and not holz else ():
        P.sort(key=lambda x: x[0]); Q = []
        for j, p in enumerate(P[:m]):
            if time.monotonic() - t0 > zeit_s: voll = False; Q.append(p); continue
            Q.append(min(_suche(e, [(p[1], p[2])], ne, saat * 1000 + 500 + j, T), p, key=lambda x: x[0]))
        P = Q
    b = min(P, key=lambda x: x[0]); fe = [0] * n; frei = e.feuer0
    for i in range(n):   # Feuerbeginn, solange noch eines brennt, wirkt im Kern nicht: hier faellt er weg
        if b[2][i] and i >= frei: fe[i] = 1; frei = i + e.FQ
    return b[0], b[1], fe, voll


def kosten(e, wp, fe):
    """Was ein fertiger Fahrplan kostet, Sperren zaehlen dabei nicht."""
    n = e.N; f = laden().einmal; f.restype = _d; return f(C.byref(e), (C.c_uint8 * n)(*wp), (C.c_uint8 * n)(*fe), (_d * n)(), None)


def verlauf(e, wp, fe):
    """-> (Puffer-Mittel C, Warmwasser C, Strom der Waermepumpe kWh) je Viertel, Stand am Ende des Viertels."""
    n = e.N; a, b, c = (_d * n)(), (_d * n)(), (_d * n)(); laden().verlauf(C.byref(e), (C.c_uint8 * n)(*wp), (C.c_uint8 * n)(*fe), a, b, c); return list(a), list(b), list(c)


def ruf(e, wp, fe, saat=1, zeit_s=5.):
    """HOLZ_NACH_BEDARF_V1 -> (Kosten, Waermepumpe, Beginn der Feuer) des besten Plans, in dem jemand nachlegt, sobald es noetig ist."""
    alt = list(e.fnach); e.fnach[:] = e.fruf
    try: r = planen(e, [(wp, fe)], saat, zeit_s); return r[0], r[1], feuer(e, r[1])
    finally: e.fnach[:] = alt


def feuer(e, wp, ruf=False):
    """HOLZ_NACH_BEDARF_V1 -> Beginn der Feuer zum Fahrplan wp, wie der Plan sie rechnet; ruf: wie sie kaemen, wenn jemand nachlegt, sobald es noetig ist. Das sagt die App an."""
    n = e.N; alt = list(e.fnach); f = (C.c_uint8 * n)(); a, b, c = (_d * n)(), (_d * n)(), (_d * n)()
    if ruf: e.fnach[:] = e.fruf
    laden().verlauf(C.byref(e), (C.c_uint8 * n)(*wp), f, a, b, c); e.fnach[:] = alt
    return [k for k in range(n) if f[k]]


def _reihe(zeiten, werte, q, teilen):
    """Stundenwerte -> Viertel; hinter dem Ende der Vorhersage gilt dieselbe Stunde des letzten bekannten Tages."""
    W = {int(z.timestamp()) // 3600: float(w) for z, w in zip(zeiten, werte) if w is not None}
    if len(W) < 24: raise Nicht('Vorhersage zu kurz')
    o = []
    for t in q:
        h = t // 3600
        for _ in range(5):
            if h in W: break
            h -= 24
        if h not in W: raise Nicht('Luecke in der Vorhersage')
        o.append(W[h] / teilen)
    return o


def _folgetage(E, q, loc, T, bed, so, pv, la):
    """Hinter dem Ende der Stundenvorhersage (48 h) wiederholt _reihe den letzten Tag. Was die App ueber die Tage danach weiss, gilt hier: die Sonne je Stunde (plan_tage), Temperatur und Bedarf
    des Tages (wf_weit_tage), der Verbrauch nach Werktag oder Wochenende. Fehlt etwas davon, bleibt dafuer die Wiederholung."""
    tage, weit, prof = E.get('plan_tage') or {}, E.get('wf_weit_tage') or {}, E.get('plan_profil_kw') or {}
    ende = [max(int(z.timestamp()) // 3600 for z in E[z_]) for z_ in ('plan_zeiten', 'wf_zeiten')]; n = sum(t // 3600 <= ende[1] for t in q); m = sum(pv[:n]); ks = sum(so[:n]) / m if m > 1. else None
    for k, z in enumerate(loc):
        d, v = z.date().isoformat(), (z.date() - dt.timedelta(days=1)).isoformat(); h = z.hour
        if q[k] // 3600 > ende[0]:
            try: pv[k] = max(0., float(tage[d][h])) / 4
            except (KeyError, IndexError, TypeError, ValueError): pass
            try:
                a, b = (float(prof['wochenende' if x.weekday() >= 5 else 'werktag'][h]) for x in (z.date() - dt.timedelta(days=1), z.date()))
                if a > .05 and b > .05: la[k] *= max(.3, min(3., b / a))
            except (KeyError, IndexError, TypeError, ValueError): pass
        if q[k] // 3600 > ende[1]:
            try: T[k] += float(weit[d]['t']) - float(weit[v]['t'])
            except (KeyError, TypeError, ValueError): pass
            try:
                a, b = float(weit[v]['bedarf_kwh']), max(0., float(weit[d]['bedarf_kwh'])); bed[k] = bed[k] * b / a if a > 1. and b < 3 * a else b / 96
            except (KeyError, TypeError, ValueError): pass
            if ks is not None and d in tage: so[k] = ks * pv[k]


def _schichten(oben, unten, mittel, bild=None):
    """Zwoelf Schichten von oben nach unten: aus dem Bild des Puffers (PUFFER_BILD_V1), sonst aus den Fuehlern oben und unten und dem Inhalt, so dass das Mittel stimmt."""
    try:
        t = bild['t']; g = [round(k * len(t) / M) for k in range(M + 1)]; x = [sum(t[v:b]) / (b - v) for v, b in zip(g, g[1:])]
        if all(0. < v < 120. for v in x): return x
    except (KeyError, TypeError, ValueError, ZeroDivisionError): pass
    oben = max(oben, mittel + .1); unten = min(unten, mittel - .1); a = (mittel - unten) / (oben - unten); p = max(.05, min(20., (1 - a) / a)); x = [((M - 1 - k + .5) / M) ** p for k in range(M)]
    s = sum(x) / M; t = [unten + (oben - unten) * v for v in x]; return [v + mittel - (unten + (oben - unten) * s) for v in t]


STILL_KWH = 4.   # kWh vorhergesagter Bedarf, ueber die er den Abfall des Puffers misst
RUHT_SCHRITTE, RUHT_GROB_K, RUHT_GLEICH_K, RUHT_NACH_S = 4., 2., .05, 7200.   # FUEHLER_RUHT_V1 (02.01.2027, Gegenleser 78), siehe _ruht(); Rueckweg: RUHT_SCHRITTE = 1e9
FEHL_EUR_H = 4.8   # was eine fehlende kWh Waerme kostet, mal den Stunden, die das Haus ueberbruecken darf (Regler): 0,80 EUR bei 6 h
VORRAT_H, VORRAT_NACHT, VORRAT_EUR = .5, .25, .2   # Vorrat ueber der Untergrenze des Hauses: Stunden Bedarf, dazu ein Teil dessen, was es braucht, seit zuletzt jemand haette anzuenden koennen; Preis je kWh, um die eine Senke darunter reicht (einmal je Senke, ihr tiefster Stand)


def ende_wert(v, P, kwh, rest=None):
    """Was eine kWh Waerme nach dem Plan wert ist: der Weitblick v (fester Grundwert bis Holzanteil .8) gehoben auf das, was Holz samt Handgriff hier wirklich kostet. Mit dem Abschlag
    liess der Kern die Waermepumpe in kalten Wochen stehen und heizte spaeter mit Holz nach.
    rest = kWh, die in den Tagen nach dem Plan nicht von der Sonne kommen (je Tag Bedarf gegen das, was die Waermepumpe aus Ueberschuss machen koennte): ab einer halben Ladung spart jede gespeicherte kWh Holz."""
    fest = P.get('opt_waerme_eur_kwh', .08); v = fest if v is None else float(v); oben = .8 * (P['waerme_wert_eur_kwh'] + P['holz_gang_eur'] / 100.); holz = .96 * (P['waerme_wert_eur_kwh'] + P['holz_gang_eur'] / max(1e-9, kwh))
    if rest is not None and kwh > 0 and holz > fest: return fest + (holz - fest) * max(0., min(1., rest / (.5 * kwh)))
    if kwh <= 0 or oben <= fest or holz <= v or v <= fest: return v
    return fest + (holz - fest) * min(1., 3. * (v - fest) / (oben - fest))   # muss in den Tagen danach merklich Holz brennen, spart jede kWh Holz


# ENDWERT_STUNDEN_V1 (31.12.2026): Der Mangel nach dem Plan wird stundenweise gerechnet, nicht aus Tagessummen: auch vor einem sonnigen Tag braucht das Haus Waerme, bis mittags wieder welche kommt.
# Aus Tagessummen war Waerme im Puffer von Maerz bis Mai und im Oktober nur 5 bis 11 ct je kWh wert, gespart hat sie 13 bis 18 (gemessen an Lagen des ganzen Jahres bei bekanntem Wetter, ab Oktober
# mit echter Sonne und echtem Verbrauch). Mit den Tagessummen stand die Waermepumpe an milden Sonnentagen, und der Strom ging ins Netz.
ENDE_HOCH, ENDE_TIEF, ENDE_MITTE, ENDE_BREITE = .88, .55, -.6, .1   # gemessen: was eine kWh drei Tage nach dem Plan wirklich spart
ENDE_ANTEIL = .4   # KNAPP_BEDARF_V1 (01.01.2027): wird in den drei Tagen nach dem Plan wenig Waerme gebraucht, erspart hoechstens dieser Anteil davon ein Feuer (gemessen an 85 Lagen), nicht die .6 einer Ladung.
ENDE_VOLL = 1.8   # Ladungen Bedarf in diesen drei Tagen, ab denen Ueberschuss bis zum ganzen Bedarf gespeichert wird; darunter im Quadrat weniger (gemessen: unter 105 kWh war mehr als 60 im Puffer nichts mehr wert).
# Ohne beides heizte der Kern Anfang September den Puffer voll, obwohl das Haus kaum heizt. Rueckweg ENDE_ANTEIL = 99., ENDE_VOLL = 1e-9
ENDE_SONNE = .5, .8, 1.1   # so viel der vorhergesagten Sonne kommt nach dem Plan: drei gleich wahrscheinliche Faelle. Gemessen
ENDE_UEBER = .01   # EUR je kWh. Ist der Bedarf der drei Tage danach noch nicht gedeckt, gilt Ueberschuss im Puffer so viel mehr als die Einspeisung: gemessen kostet beides gleich viel, und Eigenverbrauch geht vor. Gesetzt


# EIGEN_V1 (31.12.2026): Die Sonne von heute ist da, die von morgen nur vorhergesagt. Laeuft die Waermepumpe heute oder morgen, kostet das oft gleich viel; dann wartete der Kern und speiste heute
# ein (13.10.: 33 kWh). Heute eingespeister Strom zaehlt darum nur mit dem Anteil EIGEN. Rueckweg EIGEN = 1
EIGEN, EIGEN_EUR = .7, .032   # gesetzt; der Vorrang kostet hoechstens EIGEN_EUR je kWh, sonst verschenkte eine alte Anlage mit hoher Verguetung Geld
# HEUTE_VOR_MORGEN_V1 (01.01.2027): Das allein reichte im Fruehjahr nicht. Morgen zu heizen spart rund 3 ct je kWh Strom, weil der warme Puffer eine Nacht weniger auskuehlt, und hob den Vorrang auf:
# am 3. April der Testwelt stand die Waermepumpe den ganzen Tag, 22 kWh gingen ins Netz. Darum zaehlt Strom, den der Plan erst ab morgen einspeist, um MORGEN mehr. EIGEN noch kleiner zu machen half
# genauso, verschob aber auch "heizen oder einspeisen": Anfang September heizte sie 29 kWh Strom in den Puffer, die niemand brauchte. Rueckweg MORGEN = 0
MORGEN, MORGEN_EUR = .2, .023   # gesetzt; zusammen mit EIGEN hoechstens 5,5 ct je kWh
# HOLZ_NACH_BEDARF_V1 (31.12.2026): Stueckholz legt jemand nach, wenn der Puffer leer wird, nicht wenn die App es ansagt (gemessen im Mittel 6,9 h nach der Ansage). Bis dahin durfte die Suche das
# Feuer frei setzen: ein Feuer jetzt oder in acht Stunden kostet gleich viel, also rechnete sie oft mit einem sofort, und die Waermepumpe lief an sonnigen Tagen zu spaet und zu kurz. Jetzt folgt
# jedes Feuer aus dem Stand des Puffers, und die naechsten sechs Stunden zaehlt der Plan auf keines. Rueckweg: NACH_BEDARF = False
NACH_BEDARF = True
# HEIZSTAB_KERN_V1 (31.12.2026): Was der Akku nicht mehr fasst, nimmt der Heizstab von selbst. Ohne ihn hielt der Kern an einem sonnigen Nachmittag die Waermepumpe an, damit frueher
# Holz nachgelegt wird und das Warmwasser nicht unter 42 Grad faellt; der Heizstab hatte es laengst geheizt. Rueckweg: HEIZSTAB = False.
HEIZSTAB = True
# FRUEH_V1 (31.12.2026): Ob die Waermepumpe um 7:45 oder um 9:45 anlaeuft, kostet nach der Vorhersage oft gleich viel. Laeuft sie, kann der Plan sie spaeter abstellen; steht sie, holt sie die Zeit
# nicht nach, wenn mehr Sonne kommt als vorhergesagt. Darum zaehlt jedes Viertel frueher ein wenig. Rueckweg: FRUEH = 0.
FRUEH = 5e-4        # EUR je kWh und Viertel, hoechstens zehn Stunden lang. Gesetzt
NACH_H = 1.         # so viele Stunden Bedarf sind noch nutzbar, wenn jemand nachlegt. Gesetzt
NACH_WARTE = 24     # Viertel. Gesetzt
NACH_ABEND = 8      # in den letzten so vielen Vierteln, in denen noch jemand nachlegt, zaehlt auch die Nacht. Gesetzt


def ende_mangel(tage):
    """-> kWh, die der Puffer am Ende des Plans enthalten muesste, damit die Tage danach ohne Holz auskommen: der groesste aufgelaufene Mangel aus Bedarf und dem, was Sonne und Waermepumpe aus
    Ueberschuss koennen. tage = [(Bedarf, Sonne)] je Stunde ab dem Ende des Plans."""
    c = m = 0.
    for b, f in tage: c += b - f; m = max(m, c)
    return m


def ende_stunden(tage, h, last, sonne, form, kw, bedarf):
    """-> [(Bedarf, Waerme aus Ueberschuss)] je Stunde ab Stunde h des ersten Tages. tage = [(Bedarf, Sonne)] je Tag in kWh Waerme, last = Tagesgang des Bedarfs, sonne und form = je Tag 24 h PV und
    Haushalt in kW: die Waermepumpe (kw) laeuft, wo etwas uebrig ist."""
    r = []; g = sum(last); last = [x / g for x in last] if g > 0 else [1 / 24.] * 24
    for i, (b, f) in enumerate(tage):
        el = [min(kw, max(0., p - l)) for p, l in zip(sonne[i], form[i])]; el = el + [0.] * (24 - len(el)) if sum(el) > 0 else [float(10 <= k < 14) for k in range(24)]; z = sum(el)
        for k in range(24): a = 1. if i else max(0., min(1., k + 1 - h)); r.append((a * bedarf * b * last[k], a * f * el[k] / z))
    return r


def ende_reihe(mangel, tief, hoch, ladung, dw, ueber=0., bis=0., mitte=ENDE_MITTE):
    """-> Wert von 0, dw, 2 dw ... kWh am Ende. Bis der Mangel gedeckt ist, spart jede kWh Holz (hoch), darueber nur den Strom, den die Waermepumpe sonst aus Ueberschuss naehme (tief); dazwischen
    gleitend, weil Holz nur in ganzen Ladungen brennt. mangel = [kWh] je Fall der Sonne, gemittelt. ueber = Mindestwert bis zu bis kWh; mitte = wie weit
    unter dem Mangel (in Ladungen) der Wert faellt."""
    g = lambda x: max(ueber if x < bis else 0., sum(tief + (hoch - tief) / (1. + math.exp(-max(-50., min(50., ((m - x) / ladung - mitte) / ENDE_BREITE)))) for m in mangel) / len(mangel)); w = [0.]
    for i in range(1, NW): w.append(w[-1] + dw * g((i - .5) * dw))
    return w


def stehverlust(E, mit, rk_):
    """-> kWh je Stunde und Grad ueber STEH_C, die der Puffer im Stehen verliert, so wie der Waermeplan sie jetzt ansetzt (mit = mittlere Temperatur des Puffers)."""
    s = E.get('wf_steh') or (); rk = STEH_ANTEIL * rk_
    return max(.5 * rk, min(2.5 * rk, float(s[0]) / (mit - STEH_C))) if s and s[0] is not None and mit > STEH_C + 5 else rk


def wp_waerme(E, P, quelle=None):
    """-> kW Waerme, die die Waermepumpe jetzt liefert, wenn sie laeuft (wp_pel_kw mal wp_cop, hoechstens ihre Obergrenze)."""
    u = E.get('isg_unten_c'); u = 35. if u is None else float(u); v = u + P['wp_vorlauf_ueber_isg_k']; c = (E.get('guetegrad') or .33) * (v + 273.15) / max(1., v - (P['wp_sole_c'] if quelle is None else quelle))
    return min(E.get('wp_pth_max_kw') or 99., (P['wp_pel_a_w'] + P['wp_pel_b_w_k'] * u) / 1000 * max(P['wp_cop_min'], min(P['wp_cop_max'], c)))


def eingang(E, jetzt, P, lern=None, vorlauf=None, luft=None, reserve=None, quelle=None):
    """-> Ein. lern = {'bedarf', 'puffer', 'zapf'} aus lernwerte(): ohne sie der vorsichtige Anfang. Strom und Waerme der Waermepumpe kommen wie im Plan aus ihrer Kennlinie und dem gemessenen Guetegrad.
    vorlauf(T aussen) -> noetiger Vorlauf in C; luft: so viele K waermer muss der Puffer oben sein, damit der Heizkreis alles bekommt (beides sonst aus den Kennwerten P). quelle: Temperatur der Waermequelle je Viertel."""
    if E.get('puffer_kwh') is None or not E.get('puffer_vermessen'): raise Nicht('kein vermessener Puffer')
    ul = E.get('urlaub') or {}
    if ul.get('bis_ts') and float(ul['bis_ts']) > jetzt.timestamp(): raise Nicht('Urlaub: noch der bisherige Plan')
    if E.get('ww_c') is None: raise Nicht('Warmwasser nicht lesbar')
    if E.get('soc_pct') is None: raise Nicht('Hausakku nicht lesbar')
    L = dict(ANFANG, **(lern or {})); e = Ein(); q0 = int(jetzt.timestamp()) // 900 * 900; q = [q0 + 900 * k for k in range(HZ)]; loc = [dt.datetime.fromtimestamp(t, jetzt.tzinfo) for t in q]
    try:   # Ortszeit samt Zeitumstellung, wenn die Zone bekannt ist; jetzt.tzinfo kann ein fester Abstand sein
        from zoneinfo import ZoneInfo
        zn = ZoneInfo(str(E.get('_zone') or os.environ.get('TZ') or 'Europe/Berlin')); loc = [dt.datetime.fromtimestamp(t, zn) for t in q]
    except Exception: pass
    T = _reihe(E['wf_zeiten'], E['wf_t_aussen'], q, 1.); bed = _reihe(E['wf_zeiten'], E['wf_bedarf'], q, 4.); so = _reihe(E['wf_zeiten'], E.get('wf_solar_brutto') or E['wf_solar'], q, 4.)
    la = _reihe(E['plan_zeiten'], E['plan_last_w'], q, 4000.); pv = _reihe(E['plan_zeiten'], E['plan_pv_w'], q, 4000.); zu = [E.get(k) or {} for k in ('zusatz_last', 'erwartet_last', 'live_last')]
    _folgetage(E, q, loc, T, bed, so, pv, la)
    la = [x + sum(z.get(t, 0.) for z in zu) for x, t in zip(la, q)]; pr = _reihe(E['plan_zeiten'], E['plan_preis'], q, .01); vi = {}
    for tag, L_ in ((loc[0].date(), E.get('tib_heute') or ()), (loc[0].date() + dt.timedelta(days=1), E.get('tib_morgen') or ())):
        for x in L_: vi[tag, x['t']] = float(x['ct'])
    pr = [vi.get((z.date(), z.strftime('%H:%M')), p) for z, p in zip(loc, pr)]
    rk, kw = P['puffer_kwh_je_k'], P['holz_t_bezug_c']; mit = kw + E['puffer_kwh'] / rk; ob = (E.get('kurve') or {}).get('oben_c'); un = E.get('isg_unten_c')
    ob = float(ob) if ob is not None else mit + 6.; un = float(un) if un is not None else mit - 6.
    if E.get('puffer_kwh', 0) <= 0: mit = min(mit, (ob + un) / 2)   # unter dem Bezug zaehlt der Inhalt 0, die Fuehler wissen mehr
    st = E.get('stell') or {}; ha = (E.get('holz_aus') or {}).get('bis_ts'); aus = [ha is not None and t < float(ha) for t in q]; ab, bi = st.get('holz_nachlegen_ab_h', 6), st.get('holz_nachlegen_bis_h', 21)
    fq = int(P['holz_ladung_h'] * 4); qf = P['holz_ladung_kwh_h'] * .25; hat = P.get('holz_ladung_max', 0) > 0; abb = _reihe(E['wf_zeiten'], E['wf_abbrand'], q[:96], 1.); fe0 = next((k for k, x in enumerate(abb) if x <= 0), 96); ent = E['entlade_faktor']
    wi = E.get('_weit_info') or {}; zapf = E.get('ww_zapf_h') or [.42] * 24; vb = P['ww_kwh_je_k']; kap = E['kap_kwh']; ew = sum(pr[:96]) / 96
    f = dict(N=HZ, M=M, S=1, FQ=fq, wp0=int(bool(E.get('sg4') and E.get('verdichter'))), nah=96, minlauf=P['wp_min_lauf_viertel'], c=rk * L['puffer'] / M, vb=vb, QF=qf if hat else 0., PTH=E['wp_pth_max_kw'] * .25, WWB=E['ww_solar_bis_c'], KW=kw, rk=rk,
             PEL_FC=1., PA=P['wp_pel_a_w'] / 1000, PB=P['wp_pel_b_w_k'] / 1000, GU=E.get('guetegrad') or .33, VI=P['wp_vorlauf_ueber_isg_k'], C0=P['wp_cop_min'], C1=P['wp_cop_max'], steh=.25 * stehverlust(E, mit, rk) / rk, tu=STEH_C, hlz=P['waerme_wert_eur_kwh'] + P['holz_gang_eur'] / max(1e-9, fq * qf), start=st.get('wp_start_eur', P['wp_start_eur']), ww=ende_wert(E.get('waerme_ende_eur'), P, fq * qf, sum(max(0., L['bedarf'] * b - f) for b, f in E['_weit_tage']) if wi.get('status') == 'OK' and E.get('_weit_tage') else None), fvv=L['puffer'], res_eur=VORRAT_EUR, fehl_eur=min(3., max(.4, FEHL_EUR_H / max(.1, st.get('holz_bruecke_max_h', P.get('holz_bruecke_max_h', 6.))))), luft=P.get('holz_reserve_k', 2.) if luft is None else luft, hand_eur=1.64,
             kap=kap, lo=kap * max(E.get('haus_floor_pct') or 0., 5.) / 100, lade=P['akku_p_max_kw'] / 4, gib=P['akku_entlade_max_kw'] / 4, eta=E['eta'] / ent, ent=ent, soc0=kap * E['soc_pct'] / 100, ew=ew * ent, exportct=P['einspeisung_eur'] * 100, notct=300., netzauf=HAUS_CT,
             b0=E['ww_c'], feuer0=min(fe0, fq), tbn=1e-3 / HZ, wpnetz=200. if any(aus) else -1., decke=max(0., (E.get('stopp_kwh') or 0.) - 2.))
    for k, v in f.items(): setattr(e, k, v)
    for k, v in enumerate(_schichten(ob, un, mit, E.get('puffer_bild'))): e.t0[k] = v
    if wi.get('status') == 'OK' and E.get('_weit_tage') and hat and ENDE_BREITE > 0:
        bh = [0.] * 24; tg = E.get('plan_tage') or {}; pk = E.get('plan_profil_kw') or {}; ds = [loc[0].date() + dt.timedelta(days=3 + i) for i in range(len(E['_weit_tage']))]
        for z_, x in list(zip(E['wf_zeiten'], E['wf_bedarf']))[-24:]: bh[dt.datetime.fromtimestamp(z_.timestamp(), loc[0].tzinfo).hour] += x or 0.
        x = ende_stunden(E['_weit_tage'], loc[0].hour + loc[0].minute / 60., bh, [[float(y or 0.) for y in tg.get(d.isoformat()) or ()] for d in ds], [pk.get('wochenende' if d.weekday() >= 5 else 'werktag') or [0.] * 24 for d in ds], e.PA + 40. * e.PB, L['bedarf'])
        tief = min(.5, P['einspeisung_eur'] / max(1., float(wi.get('cop') or 3.4))); e.dw = 8.; bis = L['bedarf'] * sum(b for b, f in E['_weit_tage'])
        for k, v in enumerate(ende_reihe([ende_mangel([(b, f * a) for b, f in x]) for a in ENDE_SONNE], ENDE_TIEF * tief, ENDE_HOCH * e.hlz, fq * qf, e.dw, tief / max(.5, min(1., e.fvv)) + ENDE_UEBER, bis * min(1., bis / (ENDE_VOLL * fq * qf)), max(ENDE_MITTE, -ENDE_ANTEIL * bis / (fq * qf)))): e.wert[k] = v
    ang = E.get('wp_angehalten') is not None; seit = 0.
    for k in range(HZ):
        e.tq[k] = quelle[k if k < len(quelle) else len(quelle) - 96 + (k - len(quelle)) % 96] if quelle else P['wp_sole_c']; e.T[k] = T[k]; e.PV[k] = 4 * so[k]; e.pr[k] = pr[k]; e.tmin[k] = vorlauf(T[k]) if vorlauf else min(P['holz_vl_max_c'], P['holz_vl_a_c'] - P['holz_vl_b_k'] * T[k])
        e.fok[k] = int(ab <= loc[k].hour < bi and not aus[k]); seit = 0. if e.fok[k] else seit + L['bedarf'] * bed[k]
        e.vor[k] = VORRAT_H * 4 * L['bedarf'] * bed[k] + VORRAT_NACHT * seit
        e.bed[0][k] = L['bedarf'] * bed[k]; e.g[0][k] = pv[k] - la[k]; e.zu_[k] = int(ang); e.zapf[k] = .25 * L['zapf'] * zapf[loc[k].hour]
    if reserve and e.wpnetz < 0:   # was der Akku fuer den Haushalt zurueckhaelt, je Viertel; hinter dem Plan rueckwaerts aus Sonne und Verbrauch, am Ende wie am letzten Tag des Plans
        e.resan = 2; n = len(reserve); fl = min(reserve[1:]); rn = reserve[n - 96 + (HZ - 1 - n) % 96] - fl if HZ > n else 0.; rc = max(0., kap * ent - fl)
        for k in range(HZ - 1, -1, -1):
            if k < n: e.res[k] = reserve[k]; continue
            e.res[k] = fl + rn; d = e.g[0][k]; rn = min(rc, rn + min(-d, e.gib)) if d < 0 else max(0., rn - min(d, e.lade) * e.eta * ent)
    if NACH_BEDARF and hat:
        e.nach = 1; zu = 0.; n = 0
        for k in range(HZ - 1, -1, -1):   # rueckwaerts: was das Haus braucht, solange niemand nachlegt
            b = L['bedarf'] * bed[k]
            if e.fok[k]: n += 1; y = zu * (1. + VORRAT_NACHT) if n <= NACH_ABEND else 0.; e.fnach[k] = NACH_H * 4 * b + y; e.fmit[k] = NACH_H * 4 * max(0., b - e.PTH) + y; e.vor[k] *= k < NACH_WARTE   # VORRAT_TAGS_V1: wo jemand nachlegt, haelt er den Vorrat; gerechnet kostete je nach Schicht im Puffer ein Viertel mehr oder weniger 0,3 EUR, und der Kern schob die Waermepumpe deshalb auf
            else: zu = b + (zu if n == 0 else 0.); n = 0; e.fnach[k] = -1.
        e.fruf = list(e.fnach)
        for k in range(HZ): e.fok[k] = 0
        for k in range(NACH_WARTE): e.fnach[k] = -1.
    if HEIZSTAB and P.get('ohm_p_kw', 0.) > 0:
        hg = E['hs_grenze_c'] if E.get('hs_grenze_c') is not None else P['ohm_grenze_c']; e.stab = .25 * P['ohm_p_kw']; e.stabg = hg if E.get('ww_max_c') is None else min(hg, E['ww_max_c']); e.stabp = int(tuple((E.get('ww_kette') or {}).get('heizstab') or ()) == ('puffer',))
    e.frueh = FRUEH; v = max(1e-9, P['einspeisung_eur']); f = 1. + min(MORGEN, MORGEN_EUR / v); e.exportct *= f; e.eigen = max(EIGEN, 1. - EIGEN_EUR / v) / f; z = loc[0] + dt.timedelta(hours=6); e.heute = sum(1 for x in loc if x.date() <= z.date())   # ab 18 Uhr gehoert morgen dazu
    e.gew[0] = e.pvf[0] = 1.; return e


def _abfall(m, E):
    """-> kWh, die der Puffer nach den Fuehlern je vorhergesagter kWh Bedarf verliert: gemessen ohne Zufuhr, mit zwei Tagen vorsichtigem Anfang."""
    tb = max(1., sum(E['wf_bedarf'][:24])); T = list((m.get('tage') or {}).values()); return (sum(x[0] for x in T) + ANFANG['bedarf'] / ANFANG['puffer'] * 2 * tb) / (sum(x[1] for x in T) + 2 * tb)


def _ruht(m, E, t, P):
    """FUEHLER_RUHT_V1 -> zeigt ein Pufferfuehler so lange dieselbe Zahl, dass ihn schon die Kaelte ringsum um RUHT_SCHRITTE seiner eigenen Schritte haette fallen lassen? Dann haengt er, und aus dem Puffer ist nichts zu
    lernen: Waehrend alle hingen, fiel nichts, und der Sprung danach galt als Verbrauch einer Viertelstunde (Bedarf 1,26 auf 1,40). Haengt nur der untere warm, fehlt seine Waerme im Abfall, und Holz kaeme zu spaet.
    Ein Fuehler im kalten Wasser unten steht zu Recht stundenlang: dort zieht die Umgebung kaum. Irrt sich die Rechnung (sehr dichter Speicher), lernt er nur langsamer. Ohne einzelne Fuehler gilt das Mittel.
    Misst der Fuehler wieder, holt das Bild des Puffers ueber mehrere Laeufe auf: erst RUHT_NACH_S spaeter zaehlt der Abfall wieder (laenger nie, auch wenn die Uhr einmal vorging)."""
    rk = P['puffer_kwh_je_k']; mi = P['holz_t_bezug_c'] + E['puffer_kwh'] / rk; R = m.get('ruht') or {}; h = (t - R.get('t', t)) / 3600; f = stehverlust(E, mi, rk) / rk * h if 0 < h <= 2 / 3 else 0.; N_ = {}
    for x, c in E.get('puffer_fuehler') or ((0., mi),):
        k = '%.2f' % x; c = float(c); a = R.get(k)   # [C, K, die er seither haette fallen muessen, sein kleinster Schritt K]
        N_[k] = [c, 0., RUHT_GROB_K] if a is None else [a[0], a[1] + f * max(0., c - STEH_C), a[2]] if abs(c - a[0]) <= RUHT_GLEICH_K else [c, 0., min(a[2], max(.1, abs(c - a[0])))]
    bis = t + RUHT_NACH_S if any(a[1] >= RUHT_SCHRITTE * a[2] for a in N_.values()) else min(float(R.get('bis', 0.)), t + RUHT_NACH_S); m['ruht'] = dict(N_, t=t, bis=bis); return t < bis


def lernen(m, E, jetzt, P, quelle=None):
    """Ein Schritt je Planlauf. m = Merkblatt (dict fuer JSON, leer am Anfang) -> m.

    Ohne Waermezufuhr zeigt der Abfall des Puffers, was das Haus im Verhaeltnis zur Vorhersage braucht. Eine Ladung (Holz oder Waermepumpe) mit bekannter
    Waerme zeigt, wie viel der Puffer je Grad wirklich fasst. Beides zusammen trennt Bedarf und Puffer. Der Boiler lernt seinen Verbrauch im Tagesmittel."""
    t = jetzt.timestamp(); pu, ww = E.get('puffer_kwh'), None if E.get('ww_ersatz') else E.get('ww_c'); v = m.get('letzt'); wp = bool(E.get('sg4') and E.get('verdichter')); q = int(t) // 3600
    if pu is None or (E.get('urlaub') or {}).get('bis_ts', 0) and float(E['urlaub']['bis_ts']) > t: m.pop('letzt', None); m.pop('ladung', None); return m   # im Urlaub gilt der Verbrauch nicht
    if _ruht(m, E, t, P): m.pop('letzt', None); m.pop('ladung', None); m.pop('fenster', None); return m
    bed = next((float(b) for z, b in zip(E['wf_zeiten'], E['wf_bedarf']) if int(z.timestamp()) // 3600 == q and b is not None), None)
    sonne = max((x or 0. for R_ in (E.get('wf_solar_brutto') or E.get('wf_solar') or (),) for z, x in zip(E['wf_zeiten'], R_) if abs(z.timestamp() + 1800 - t) < 5400), default=0.)   # Solarwaerme der Stunde und ihrer Nachbarn, kW
    tage = m.setdefault('tage', {}); lad = m.setdefault('ladungen', [])
    if v and bed is not None and 0 < t - v['t'] <= 2400:
        h = (t - v['t']) / 3600; b = v['bed'] * h; d = v['pu'] - pu; rk = P['puffer_kwh_je_k']; mi = P['holz_t_bezug_c'] + (v['pu'] + pu) / 2 / rk; vl = stehverlust(E, mi, rk) * max(0., mi - STEH_C) * h; g = tage.setdefault(jetzt.date().isoformat(), [0., 0., 0., 0.])
        zu = d < -.7 or wp or v['wp']; L = m.get('ladung')
        if zu and L is None: L = m['ladung'] = {'von': v['pu'], 'hoch': pu, 't': t, 'bed': 0., 'wp_h': 0., 'wp_q': 0., 'so': 0., 'vl': 0.}
        F = m.get('fenster')   # [Abfall, vorhergesagter Bedarf]: gezaehlt wird ein ganzes Stueck Abfall, nicht jeder Schritt
        if F and (zu or L is not None or sonne > .05): g[0] += F[0]; g[1] += F[1]; m.pop('fenster')   # abgebrochen: so weit gilt es
        if L is not None:   # bis drei Stunden nach der letzten Zufuhr gehoert alles zur Ladung
            L['bed'] += b; L['vl'] += vl; L['wp_h'] += h * v['wp']; L['wp_q'] += h * v['wp'] * (wp_waerme(E, P, quelle) + v.get('kw', wp_waerme(E, P, quelle))) / 2; L['so'] = L.get('so', 0.) + sonne * h
            if zu: L['t'] = t
            if pu > L['hoch']: L['hoch'] = pu; L['bed_hoch'] = L['bed']; L['vl_hoch'] = L['vl']
            if t - L['t'] > 10800:
                q_ = L['wp_q'] if L['wp_h'] > .4 else P['holz_ladung_kwh_h'] * P['holz_ladung_h'] if P.get('holz_ladung_max', 0) > 0 else 0.
                x = (L['hoch'] - L['von'] + _abfall(m, E) * L.get('bed_hoch', L['bed']) + L.get('vl_hoch', L['vl'])) / q_ if q_ else 0.   # alles in kWh, wie die Fuehler sie zeigen
                if (L['wp_h'] < .4 or q_ > 10) and .5 < x < 2.6 and L.get('so', 0.) < .1 * q_: lad.append(round(x, 3)); del lad[:-14]
                m.pop('ladung', None)
        elif sonne > .05: pass   # die Solaranlage heizt mit: der Abfall sagt nichts ueber das Haus
        elif pu > 5 and v['pu'] > 5 and b > 0:
            F = [(F or [0.])[0] + d - vl, (F or [0., 0.])[1] + b]; m['fenster'] = F
            if F[1] >= STILL_KWH:   # faellt der Puffer in dieser Zeit fast nicht, haengt der Fuehler, auch wenn er zittert: so sparsam ist kein Haus
                if F[0] > .2 * F[1]: g[0] += F[0]; g[1] += F[1]
                m.pop('fenster')
        if ww is not None and v.get('ww') is not None and ww <= v['ww'] + .05 and v['ww'] - ww < 15 * h + 1: g[2] += v['ww'] - ww; g[3] += h
        for k in sorted(tage)[:-14]: del tage[k]
    m['letzt'] = {'t': t, 'pu': pu, 'ww': ww, 'bed': bed or 0., 'wp': wp, 'kw': wp_waerme(E, P, quelle)}; return m


def lernwerte(m, E, P):
    """Merkblatt -> Faktoren fuer eingang(); mit wenig Messung nahe am vorsichtigen Anfang."""
    T = list((m.get('tage') or {}).values()); tb = max(1., sum(E['wf_bedarf'][:24])); A = ANFANG; ab, be, k, h = (sum(x[i] for x in T) for i in range(4))
    r = _abfall(m, E); l = sorted(list(m.get('ladungen') or ()) + [1 / A['puffer']] * 3); pu = 1 / l[len(l) // 2]; z = sum(E.get('ww_zapf_h') or [.42] * 24) / 24
    pu = max(.5, min(1.1, pu)); return {'puffer': round(pu, 3), 'bedarf': round(max(.6, min(2., r * pu)), 3), 'zapf': round(max(.2, min(2.5, (k * P['ww_kwh_je_k'] + 48 * z) / max(1e-6, (h + 48) * z))), 3)}
