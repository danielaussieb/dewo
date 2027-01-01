#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.lernregel -- LERNREGEL_V1 (22.12.2026, BAU_2026-12-84 Par. 2): wann ein gelernter Wert gelten darf. Fuer jede Groesse, die "Messung = Wert x Mass"
ist (Heizwaerme = kW je Kelvin x Gradstunden). Rein, Standardbibliothek, wirft nicht bei leeren oder krummen Faellen.

nachspielen(faelle, start, heute) rechnet jede Nacht alles neu, vom ersten Fall an, Tag fuer Tag und jeden Fall erst vorhergesagt, dann angesehen. Es gibt darum
keinen Zustand, der kaputtgehen oder haengen bleiben kann, und ein zurueckgenommener Tag wirkt rueckwirkend.
  1 Startwert         ohne Beweis gilt er, immer.
  2 Richtung          von selbst nur von grenzen[0] bis grenzen[1] mal Startwert, je Tag hoechstens schritt davon. Alles andere ist ein VORSCHLAG fuer den Menschen.
  3 Beweis            an mindestens beweis_n der letzten fenster Faelle war die Vorhersage besser als mit dem Startwert, im Mittel ueber beweis_se Standardfehler.
                      Ueber die letzten beweis_n Faelle schlechter: sofort Startwert.
  4 Verfall           verfall_t Tage ohne Fall: Startwert.
  5 Sprung            sprung_n Faelle in Folge weit neben dem Bisherigen: sperre_t Tage Startwert, und die App fragt nach.
  6 Tor               eines fuer alle Lernwerte (netz_tor): von selbst gilt etwas nur, solange der Netzzaehler zeigt, dass der Plan mit den Startwerten insgesamt zu mutig
                      war. Zu: Startwert, im Hintergrund wird weiter gelernt und dem Menschen vorgeschlagen.
  7 Aussetzen         von aussen gesetzt (Vergleichshaus: der Wert hat geschadet): Startwert bis zu einem Tag oder bis ein Mensch ihn freigibt.
LERNER ist das Verzeichnis aller Lerner, deren Wert der Plan liest: je Groesse genau einer (Regel 7 der BAU 84; zwei Lerner auf derselben Groesse rechneten im Modell 37 von
60 Haeusern dauerhaft schlechter). ein/claude/lerner_gate.py haelt es gegen den Code. lern_aus(): der Mensch hat das Lernen angehalten, einzeln oder ganz."""
import datetime as dt
import math

FASSUNG = 'LERNREGEL_V1'
REGEL = {'grenzen': (1.0, 1.15), 'schritt': 0.05, 'fenster': 21, 'fenster_t': 60, 'wert_n': 5, 'beweis_n': 10, 'beweis_se': 2.0, 'verfall_t': 7,
         'sprung_n': 4, 'sprung': (0.67, 1.5), 'sperre_t': 60, 'vorschlag_n': 21, 'vorschlag_ab': 0.10, 'vorschlag_q': 0.75}   # vorschlag_q: nach unten schlaegt er nicht die Mitte vor, sondern was an drei von vier Tagen gereicht haette


# Lernwerte, die ohne Ja des Menschen wirken duerfen (BAU 84 Regel 3). Bevor hier der erste steht: seine vorsichtige Richtung am echten Verteiler gemessen, und das Tor
# rechnet gegen den Plan mit STARTWERTEN. Heute kennt es nur den Plan mit den geltenden Werten (haus_plan, wp_plan); wirkt ein Lernwert von selbst, ginge das Tor mit
# seinem Erfolg wieder zu. Dafuer braucht jeder Plan den Bedarf mit Startwerten (Spalte bedarf_start in zeugnis.KOPF_ROH) und der Kipp-Test diese Tor-Regel. lerner_gate prueft es.
# Dazu: zwei Wechselrichter, von denen nur einer auf null regelt, erkennt kein Zaehler (Pruefer 22.12.: Tor 18 von 18 falsch offen). Solche Haeuser brauchen eine Angabe in der Anlage.
VON_SELBST = frozenset()

# Lerner: (Groesse, die er beschreibt; Zeile der Lernkarte oder None; wo er entsteht). Ein zweiter Lerner auf derselben Groesse braucht in ENTWEDER ein Paar, das nie zusammen gilt.
LERNER = {
    'lastprofil': ('Verbrauch des Haushalts je Stunde', 'verbrauch', 'zeitreihe.py'),
    'haushalt': ('Laeufe der Haushaltsgeraete', 'geraete', 'modell.py'),
    'last_nachlauf': ('Dauer hoher Last', 'alles', 'modell.py'),   # keine eigene Zeile: haelt nur 'alles' an
    'pv_faktor': ('PV-Ertrag gegen Prognose', 'sonne', 'basis/pv_faktor.py'),
    'pv_schatten': ('Verteilung des PV-Ertrags ueber den Tag', 'sonne', 'basis/pv_schatten.py'),
    'pv_band': ('Streuung des PV-Ertrags', 'sonne', 'lernen.py'),
    'entlade_faktor': ('nutzbarer Anteil des Hausakkus', 'akku', 'modell.py'),
    'guetegrad': ('Leistungszahl der Waermepumpe', 'wp', 'modell.py'),
    'satt_ruecklauf_c': ('Ruecklauf, wenn die Waermepumpe satt ist', 'puffer', 'modell.py'),
    'satt_unten_c': ('Puffer unten, wenn die Waermepumpe satt ist', 'puffer', 'modell.py'),
    'satt_puffer_kwh': ('Inhalt des vollen Puffers', 'puffer', 'modell.py'),
    'platz_faktor': ('Platz bis zum vollen Puffer', 'puffer', 'modell.py'),
    'raum_tau_h': ('Auskuehlen des Hauses', 'haus', 'modell.py'),
    'haus_kw_k': ('Heizbedarf des Hauses', 'heizbedarf', 'modell.py'),
    'heizbedarf': ('Heizbedarf des Hauses', 'heizbedarf', 'modell.py'),
    'ng_kreis_kwh_h': ('Heizbedarf des Nebengebaeudes', 'heizbedarf', 'modell.py'),
    'profile': ('Stromverlauf der Haushaltsgeraete', None, 'modell.py'),
    'ruheverlust': ('Ruheverlust der Speicher', 'alles', 'verteiler.py'),
    'ladungen': ('Groesse der Autoladungen', 'alles', 'verteiler.py'),
    'fahrten': ('Fahrten der Autos', 'alles', 'verteiler.py'),   # GEMEINSAM_AUTO (vt_15): Abfahrt, Ankunft und Verbrauch je Wochentag
    'stromheizung': ('Heizbedarf der Raeume mit elektrischer Heizung', 'alles', 'basis/stromheizung.py'),   # je Geraet, nur mit Leistungsmessung
    'brenndauer': ('Dauer einer Kesselfuellung', 'alles', 'basis/brenndauer.py'),   # nur mit Abgasfuehler oder Zustand des Kessels
    'warmwasser': ('Warmwasserverbrauch', 'alles', 'basis/warmwasser.py'),   # je Geraet, nur mit Leistungsmessung
    'waermeplaner': ('Bedarf, Puffer und Warmwasser im Waermeplaner', 'alles', 'basis/waermekern.py'),   # Faktoren zu den Angaben, nur im neuen Waermeplaner
    'preis_prognose': ('Boersenpreis hinter dem bekannten Ende', None, 'basis/preis_prognose.py')}
ENTWEDER = (('haus_kw_k', 'heizbedarf'),)   # modell.py hb_aus(): wo haus_kw_k misst, ist heizbedarf aus
# modell.py misst sie, der Plan rechnet nicht damit
NUR_MESSUNG = ('k_steh_kwh_h_k', 'hk_haus_nacht_kwh_h', 'haushalt_abw_kwh', 'puffer_morgen', 'zeugnis', 'kosten', 'buchung', 'urlaub', 'wp_strom', 'ladeziel')
ANHALTEN = ('alles', 'sonne', 'akku', 'wp', 'puffer', 'heizbedarf', 'haus')   # Zeilen der Karte, deren Lernen der Mensch anhalten kann. Der Hausverbrauch nicht: er ist die Messung selbst
AUS_STATUS = 'AUS: von Hand angehalten'


def lern_aus(werte, name):
    """werte aus lern_ausnahmen.json: hat der Mensch das Lernen dieses Werts angehalten, einzeln oder ueber 'alles'?"""
    W = werte if isinstance(werte, dict) else {}
    return any(bool((W.get(k) if isinstance(W.get(k), dict) else {}).get('aus')) for k in ('alles', name))


def _zahl(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None


def median_gewichtet(P, q=0.5):
    """[(wert, gewicht)] -> der Wert, bei dem der Anteil q des Gewichts erreicht ist."""
    P = sorted(P)
    halb, s = sum(g for _w, g in P) * q, 0.0
    for w, g in P:
        s += g
        if s >= halb:
            return w
    return None


def faelle_lesen(F):
    """[{'d': 'JJJJ-MM-TT', 'x': Mass, 'y': Messung}] -> [(date, x, y)] nach Datum, je Tag einer; Unlesbares faellt weg."""
    aus = {}
    for f in F or []:
        try:
            d, x, y = dt.date.fromisoformat(str(f['d'])[:10]), _zahl(f['x']), _zahl(f['y'])
        except (KeyError, TypeError, ValueError):
            continue
        if x is not None and y is not None and x > 0 and y >= 0:
            aus[d] = (d, x, y)
    return [aus[d] for d in sorted(aus)]


def _beweis(D, R):
    """D: Vorsprung je Fall (Fehler mit Startwert minus Fehler mit Lernwert), aelteste zuerst -> (bewiesen, schlechter)."""
    n = len(D)
    if n < R['beweis_n']:
        return False, False
    if sum(D[-R['beweis_n']:]) < 0:
        return False, True
    m = sum(D) / n
    se = math.sqrt(sum((x - m) ** 2 for x in D) / (n - 1) / n)
    return m > 0 and m > R['beweis_se'] * se, False


TOR_N = (21, 14)   # Fenster und Mindestzahl der gezaehlten Tage
TOR_KWH = 0.3      # so viel muss je Tag gefehlt haben, damit es aufgeht: darunter ist es ein Fehler der Zaehler, kein Mehrbedarf


def netz_tor(d_kwh, n_max=TOR_N[0], n_min=TOR_N[1]):
    """d_kwh: je heilem Tag (kein Urlaub, keine Luecke), aelteste zuerst: gemessener Bedarf am Netz minus Bedarf laut Plan mit Startwerten, in kWh (Bezug - Einspeisung -
    Akkuladung + Akkuentladung gegen Haushalt + Heizstrom - PV). -> True (offen) | False. Auf ueber 1 Standardfehler und ueber TOR_KWH, zu erst bei 0 oder darunter. Rein."""
    D, offen = [x for x in (_zahl(v) for v in d_kwh or []) if x is not None], False
    for i in range(n_min, len(D) + 1):
        F = D[max(0, i - n_max):i]
        m = sum(F) / len(F)
        se = math.sqrt(sum((x - m) ** 2 for x in F) / (len(F) - 1) / len(F))
        offen = m > (0.0 if offen else max(se, TOR_KWH))
    return offen


def _ausgesetzt(a, heute):
    """{'bis': 'JJJJ-MM-TT' oder None (bis ein Mensch freigibt), 'grund'} -> gilt das heute? Ein unlesbares Datum gilt weiter (vorsichtig)."""
    if not isinstance(a, dict):
        return False
    try:
        return a.get('bis') is None or heute < dt.date.fromisoformat(str(a['bis'])[:10])
    except ValueError:
        return True


def nachspielen(faelle, start, heute, regel=None, tor=True, ausgesetzt=None):
    """-> {'wert': gilt heute, 'start', 'messwert' (ungebremst, None unter wert_n Faellen), 'zustand', 'n', 'letzter', 'vorschlag' (Wert oder None), 'sperre_bis'}.
    zustand: gilt | lernt | startwert | verfallen | gesperrt | schlechter | tor_zu | ausgesetzt. tor: netz_tor() oder False, solange niemand es misst."""
    R = dict(REGEL, **(regel or {}))
    lo, hi = R['grenzen'][0] * start, R['grenzen'][1] * start
    F = [f for f in faelle_lesen(faelle) if f[0] < heute]
    frei, zustand, sperre, neu_ab = start, 'lernt', None, 0
    VK, VM, mess, wahl = [], [], None, None   # Vorsprung des gebremsten und des ungebremsten Werts; Fall-Fenster
    for i, (d, x, y) in enumerate(F):
        alt = [f for f in F[neu_ab:i] if (d - f[0]).days <= R['fenster_t']][-R['fenster']:]
        if i and (d - F[i - 1][0]).days > R['verfall_t']:
            frei, zustand = start, 'verfallen'
        if sperre and d >= sperre:
            sperre = None
        if len(alt) >= R['wert_n']:
            m = median_gewichtet([(b / a, a) for _d, a, b in alt])
            k = min(max(m, lo), hi)
            e = abs(y - start * x)
            VK.append((d, e - abs(y - k * x)))
            VM.append((d, e - abs(y - m * x)))
        letzte = F[max(neu_ab, i + 1 - R['sprung_n']):i + 1]
        davor = [f for f in F[neu_ab:i + 1 - R['sprung_n']] if (d - f[0]).days <= R['fenster_t']][-R['fenster']:]
        if len(letzte) == R['sprung_n'] and len(davor) >= R['wert_n']:
            m0 = median_gewichtet([(b / a, a) for _d, a, b in davor])
            q = [b / a / m0 for _d, a, b in letzte] if m0 else []
            if q and (min(q) > R['sprung'][1] or max(q) < R['sprung'][0]):
                sperre, neu_ab, VK, VM = d + dt.timedelta(days=R['sperre_t']), i + 1 - R['sprung_n'], [], []   # von vorn mit dem, was der Zaehler jetzt sagt
        VK, VM = ([v for v in V if (d - v[0]).days <= R['fenster_t']][-R['fenster']:] for V in (VK, VM))
        fen = [f for f in F[neu_ab:i + 1] if (d - f[0]).days <= R['fenster_t']][-R['fenster']:]
        mess = median_gewichtet([(b / a, a) for _d, a, b in fen]) if len(fen) >= R['wert_n'] else None
        gut, schlecht = _beweis([v for _d, v in VK], R)
        if sperre:
            frei, zustand = start, 'gesperrt'
        elif schlecht:
            frei, zustand = start, 'schlechter'
        elif gut and mess is not None:
            ziel = min(max(mess, lo), hi)
            frei += min(max(ziel - frei, -R['schritt'] * start), R['schritt'] * start)
            zustand = 'gilt'
        else:
            frei, zustand = start, 'lernt'
    letzter = F[-1][0] if F else None
    n = len([f for f in F[neu_ab:] if (heute - f[0]).days <= R['fenster_t']][-R['fenster']:])
    if letzter is None:
        zustand = 'startwert'
    elif (heute - letzter).days > R['verfall_t']:
        frei, zustand = start, 'verfallen'
    vor = None
    if mess is not None and zustand not in ('verfallen', 'gesperrt') and n >= R['vorschlag_n'] and abs(mess / start - 1.0) > R['vorschlag_ab'] and not (tor and lo <= mess <= hi):
        if _beweis([v for _d, v in VM], R)[0]:
            vor = mess if mess > start else median_gewichtet([(b / a, a) for _d, a, b in fen], R['vorschlag_q'])
            vor = None if abs(vor / start - 1.0) <= R['vorschlag_ab'] else vor
    if zustand == 'gilt' and not tor:
        frei, zustand = start, 'tor_zu'
    if _ausgesetzt(ausgesetzt, heute):
        frei, zustand, vor = start, 'ausgesetzt', None
    if zustand == 'gilt' and abs(frei / start - 1.0) < 0.005:
        zustand = 'startwert'
    return {'wert': frei, 'start': start, 'messwert': mess, 'zustand': zustand, 'n': n, 'letzter': letzter.isoformat() if letzter else None, 'vorschlag': vor,
            'sperre_bis': sperre.isoformat() if sperre and heute < sperre else None}


def selbsttest():
    ok, fehl = [0], []

    def ck(b, t):
        if b:
            ok[0] += 1
        else:
            fehl.append(t); print('  [FEHL] %s' % t)
    T0 = dt.date(2026, 10, 1)
    r = [0.9, 1.1, 1.0, 1.04, 0.95, 1.02, 0.98]

    def F(w, n=40, ab=0):   # n Tage mit dem wahren Wert w(i), etwas Rauschen
        w = w if callable(w) else (lambda i, w=w: w)
        return [{'d': (T0 + dt.timedelta(days=ab + i)).isoformat(), 'x': 200.0 + 60 * r[i % 7], 'y': w(i) * (200.0 + 60 * r[i % 7]) * r[(i * 3) % 7]} for i in range(n)]
    H = T0 + dt.timedelta(days=40)
    N = lambda f, s=0.2, h=H, tor=True, ausgesetzt=None, **k: nachspielen(f, s, h, k, tor, ausgesetzt)
    ck(N([]) == {'wert': 0.2, 'start': 0.2, 'messwert': None, 'zustand': 'startwert', 'n': 0, 'letzter': None, 'vorschlag': None, 'sperre_bis': None}, 'ohne Faelle der Startwert')
    x = N(F(0.2)); ck(x['wert'] == 0.2 or abs(x['wert'] / 0.2 - 1) < 0.02, 'Start richtig: bleibt %s' % x); ck(x['vorschlag'] is None, 'Start richtig: kein Vorschlag')
    x = N(F(0.22)); ck(x['zustand'] == 'gilt' and abs(x['wert'] - 0.22) < 0.004 and x['vorschlag'] is None, '10 Prozent mehr: gilt von selbst %s' % x)
    x = N(F(0.30)); ck(abs(x['wert'] - 0.23) < 1e-9 and abs(x['vorschlag'] - 0.30) < 0.01, '50 Prozent mehr: bis zur Grenze, der Rest als Vorschlag %s' % x)
    x = N(F(0.30), tor=False); ck(x['wert'] == 0.2 and x['zustand'] == 'tor_zu' and abs(x['vorschlag'] - 0.30) < 0.01, 'Tor zu: Startwert, der Vorschlag bleibt %s' % x)
    x = N(F(0.226), tor=False); ck(x['wert'] == 0.2 and x['vorschlag'], 'Tor zu: auch 13 Prozent mehr nur als Vorschlag %s' % x)
    ck([N(F(0.30), ausgesetzt=a)['zustand'] for a in (None, {'bis': None}, {'bis': '2026-11-11'}, {'bis': '2026-11-10'}, {'bis': 'x'})] == ['gilt', 'ausgesetzt', 'ausgesetzt', 'gilt', 'ausgesetzt'], 'ausgesetzt')
    ck([netz_tor(d) for d in ([], [1, 2] * 6, [1, 2] * 7, [-1, 1.1] * 10, [1, 2] * 7 + [-1, 0] * 7, [1, 2] * 7 + [-9] * 12, [-1, -2] * 9, [0.2, 0.25] * 10, [0.3, 0.4] * 10)] == [False, False, True, False, True, False, False, False, True], 'Netz-Tor: 14 Tage, auf ueber 1 Standardfehler und 0,3 kWh, zu unter 0')
    x = N(F(0.14)); ck(x['wert'] == 0.2 and 0.14 < x['vorschlag'] < 0.16, '30 Prozent weniger: nur Vorschlag %s' % x)
    x = N(F(0.19)); ck(x['wert'] == 0.2 and x['vorschlag'] is None, '5 Prozent weniger: nichts')
    ck(N(F(0.30, 9), h=T0 + dt.timedelta(days=9))['wert'] == 0.2, 'vor 10 Vergleichen kein Beweis')
    W = [nachspielen(F(0.30), 0.2, T0 + dt.timedelta(days=i))['wert'] for i in range(41)]
    ck(max(b - a for a, b in zip(W, W[1:])) <= 0.05 * 0.2 + 1e-9 and W[-1] > 0.2, 'hoechstens 0,05 je Tag')
    ck(N(F(0.22), h=H + dt.timedelta(days=6))['zustand'] == 'gilt' and N(F(0.22), h=H + dt.timedelta(days=7))['wert'] == 0.2 and N(F(0.22), h=H + dt.timedelta(days=30))['zustand'] == 'verfallen', 'Verfall nach 7 Tagen')
    x = N(F(lambda i: 0.21 if i < 30 else 0.42)); ck(x['zustand'] == 'gesperrt' and x['wert'] == 0.2 and x['sperre_bis'] and x['vorschlag'] is None, 'Sprung nach oben %s' % x)
    x = N(F(lambda i: 0.21 if i < 30 else 0.10)); ck(x['zustand'] == 'gesperrt' and x['wert'] == 0.2, 'Sprung nach unten %s' % x)
    x = N(F(lambda i: 0.21 if i < 30 else 0.30, 110), h=T0 + dt.timedelta(days=110)); ck(x['zustand'] == 'gilt', 'unter dem Sprung-Mass geht es weiter %s' % x)
    x = N(F(lambda i: 0.21 if i < 30 else 0.42, 110), h=T0 + dt.timedelta(days=110)); ck(x['zustand'] == 'gilt' and x['sperre_bis'] is None and abs(x['vorschlag'] - 0.42) < 0.02, 'nach der Sperre von vorn, mit Vorschlag %s' % x)
    f = F(0.22); f[20]['y'] *= 1000; ck(abs(N(f)['wert'] - 0.22) < 0.005, 'ein Ausreisser mal 1000 bewegt nichts %s' % N(f))
    x = N(F(lambda i: 0.23 if i < 25 else 0.17)); ck(x['wert'] == 0.2, 'war gut, traf dann schlechter: Startwert %s' % x)
    ck(N(F(0.22) + [{'d': 'x'}, None, {'d': '2026-10-05', 'x': float('nan'), 'y': 1}, {'d': '2026-10-06', 'x': 0, 'y': 1}])['zustand'] == 'gilt', 'krumme Faelle stoeren nicht')
    ck(N(F(0.22) + F(0.4, 5, 41))['wert'] == N(F(0.22))['wert'], 'Faelle ab heute zaehlen nicht')
    ck(N(F(0.14), grenzen=(0.5, 1.15))['wert'] < 0.15, 'Gegenprobe: mit weiten Grenzen ginge er nach unten')
    ck(N(list(reversed(F(0.22)))) == N(F(0.22)), 'Reihenfolge egal')
    ck([lern_aus(w, 'akku') for w in (None, {}, {'akku': {'aus': {'um': 'x'}}}, {'wp': {'aus': {'um': 'x'}}}, {'alles': {'aus': {'um': 'x'}}}, {'akku': {'ja': {}}}, {'akku': 5})] == [False, False, True, False, True, False, False], 'Lernen angehalten: einzeln, ganz')
    ck({z for _g, z, _w in LERNER.values()} - {None} - set(ANHALTEN) == {'verbrauch', 'geraete'}, 'jede Zeile der Karte laesst sich anhalten, ausser Hausverbrauch und Geraeten (die nimmt man einzeln aus)')
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
