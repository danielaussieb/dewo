# -*- coding: ascii -*-
"""basis.pv_streuung -- PV_STREUUNG_V1 (24.12.2026, E322, BAU 104 Schritt 7, der Risikofaktor des Betreibers): wie weit kann die Sonne an einem Tag neben der Vorhersage liegen?

  streuung(tage_kwh, klar_kwh=None, heute=None, rest_kwh=None, breite=None) -> {Datum: Streuung in kWh}

Klarer Himmel und ganz trueber Himmel sind gut vorhersagbar, wechselnde Bewoelkung nicht. Mit C = Ertrag des wolkenlosen Tags, F = Vorhersage, k = F / C:

  Streuung = C x (GRUND + WECHSEL x k x (1 - k))

GEMESSEN an der Referenzanlage, Vortagsprognose gegen Ertrag, 164 Tage Juli bis Dezember 2026: mittlerer Fehler / C je Viertel der Tage nach k(1-k): 0,09 0,09 0,12 0,18.
Verglichen mit der Streuung von vier Wettermodellen und mit Spruengen der Prognose (12 Orte, 90 Tage; Referenzanlage 85 Tage): fuer die Prognose der eigenen Anlage sagt k(1-k) den
Fehler am besten voraus (Rangkorrelation 0,45 gegen 0,13 und 0,25) und braucht keinen weiteren Dienst. Der Fehler waechst nur bis etwa 16 Stunden Abstand, danach kaum
(1 h: 0,53, 4 h: 0,61, 16 bis 96 h: 1, 144 h: 1,08 des Vortagsfehlers) -- darum gilt fuer morgen bis in sieben Tagen fast dasselbe und nur heute weniger.

Woher C kommt, in dieser Reihenfolge; keine Angabe ist Pflicht:
  1. klar_kwh: Zahl, {Datum: kWh} oder zwoelf Monatswerte (E['pv_band']['klar_kwh_monat'], was der Lernkern an dieser Anlage gemessen hat)
  2. sonst der hoechste Tag der Vorhersage, mit dem Sonnenstand auf den Tag umgerechnet und um LUFT angehoben: in einer trueben Woche ist auch der hellste Tag nicht wolkenlos
C ist nie kleiner als die Vorhersage selbst. Nur Standardbibliothek, rein (keine Uhr, kein Netz), wirft nie: Unlesbares faellt weg, der Tag fehlt dann im Ergebnis (kein Risiko bekannt).
"""
import datetime as _dt
import math

FASSUNG = 'PV_STREUUNG_V1'
GRUND = 0.06          # x C: auch der klare Tag (Dunst, Nebel) und der truebe
WECHSEL = 0.56        # x C x k(1-k): am groessten bei halb bedecktem Himmel (0,14 x C)
LUFT = 1.3            # ohne gemessenen klaren Tag: so weit liegt er ueber dem besten vorhergesagten
HEUTE = 0.6           # der Rest des laufenden Tages
FERN = 1.08           # ab dem sechsten Tag
BREITE = 50.0


def _zahl(x):
    if isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) and v >= 0 else None


def _datum(x):
    if isinstance(x, _dt.datetime):
        return x.date()
    if isinstance(x, _dt.date):
        return x
    try:
        return _dt.date.fromisoformat(str(x)[:10])
    except ValueError:
        return None


def _hoch(tag, breite):
    """Tagessumme der Sonne ausserhalb der Lufthuelle (nur das Verhaeltnis zweier Tage zaehlt); nie null (Polarnacht)."""
    b = math.radians(max(-66.0, min(66.0, breite))); d = math.radians(23.45) * math.sin(2 * math.pi * (284 + tag.timetuple().tm_yday) / 365.0)
    w = math.acos(max(-1.0, min(1.0, -math.tan(b) * math.tan(d))))
    return max(0.01, math.cos(b) * math.cos(d) * math.sin(w) + w * math.sin(b) * math.sin(d))


def _monat(L, tag):
    """zwoelf Monatswerte, je zur Monatsmitte, dazwischen linear; ein Monat ohne Wert gilt als unbekannt"""
    m = tag.month - 1; f = (tag.day - 15) / 30.0; n = (m + (1 if f >= 0 else -1)) % 12; a, b = _zahl(L[m]), _zahl(L[n])
    if not a:
        return None
    return a if not b else a + (b - a) * min(1.0, abs(f))


def klarer_tag(tage, klar_kwh=None, breite=None):
    """{Datum: Vorhersage kWh} -> {Datum: Ertrag des wolkenlosen Tags kWh}"""
    br = _zahl(abs(breite)) if isinstance(breite, (int, float)) and not isinstance(breite, bool) else None; br = BREITE if br is None else br * (1 if breite >= 0 else -1)
    best = max([f / _hoch(t, br) for t, f in tage.items()] or [0.0]); o = {}; fest = _zahl(klar_kwh)
    for t, f in tage.items():
        c = None
        if isinstance(klar_kwh, dict): c = _zahl(klar_kwh.get(t.isoformat(), klar_kwh.get(t)))
        elif isinstance(klar_kwh, (list, tuple)) and len(klar_kwh) == 12: c = _monat(klar_kwh, t)
        elif fest: c = fest
        o[t] = max(f, c) if c else max(f, LUFT * best * _hoch(t, br))
    return o


def streuung(tage_kwh, klar_kwh=None, heute=None, rest_kwh=None, breite=None):
    """tage_kwh {Datum: kWh des GANZEN Tages} (oder {Datum: [24 Stundenwerte]}, wie E['plan_tage']); heute = Datum des laufenden Tages, rest_kwh = was davon noch kommt.
    -> {Datum (ISO): Streuung kWh} oder {} -- wirft nie."""
    try:
        F = {}
        for d, v in (tage_kwh or {}).items():
            t = _datum(d)
            if isinstance(v, (list, tuple)):
                L = [_zahl(x) for x in v]; v = sum(x for x in L if x is not None) if any(x is not None for x in L) else None
            f = _zahl(v)
            if t is not None and f is not None:
                F[t] = f
        C = klarer_tag(F, klar_kwh, breite); h = _datum(heute) if heute is not None else None; o = {}
        for t, f in sorted(F.items()):
            c = C[t]
            if c <= 0:
                continue
            k = min(1.0, f / c); s = c * (GRUND + WECHSEL * k * (1.0 - k)); r = _zahl(rest_kwh)
            if h is not None and t < h:
                continue
            if h is not None and t == h:
                s *= HEUTE * (min(1.0, r / f) if r is not None and f > 0 else 1.0)
            elif h is not None and (t - h).days >= 6:
                s *= FERN
            o[t.isoformat()] = round(s, 3)
        return o
    except Exception:   # noqa: BLE001 -- ohne Streuung rechnet der Plan wie bisher
        return {}


def selbsttest():
    n = [0, 0]

    def ck(was, gut, zeig=None):
        n[0 if gut else 1] += 1
        if not gut:
            print('FEHL', was, '' if zeig is None else zeig)
    D = lambda i: (_dt.date(2026, 12, 24) + _dt.timedelta(i)).isoformat()
    s = streuung({D(0): 20, D(1): 10, D(2): 2, D(3): 0}, klar_kwh=20)
    ck('klar und trueb wenig, wechselnd am meisten', s[D(1)] > 2 * s[D(0)] and s[D(1)] > 1.7 * s[D(2)] and s[D(0)] > 0, s)
    ck('halb bedeckt: 0,20 x klarer Tag', abs(s[D(1)] - 20 * (.06 + .14)) < 1e-6, s)
    ck('Vorhersage null: der Grundwert bleibt', abs(s[D(3)] - 1.2) < 1e-6, s)
    w = {D(i): v for i, v in enumerate((7.5, 6.2, 5, 4, 8, 6, 7, 6))}; a, b = streuung(w), streuung(w, klar_kwh=24.7)
    ck('truebe Woche ohne klaren Tag: die Streuung ist da, nie 0', all(a[d] > .08 * w[d] for d in w), a)
    ck('mit gemessenem klaren Tag mehr als ohne', all(b[d] >= a[d] for d in w), (a, b))
    m = [23.11] * 5 + [64.51, 105.9, 103.74, 84.06, 70.83, 41.01, 24.73]
    ck('Monatswerte des Lernkerns', 20 < klarer_tag({_dt.date(2026, 12, 24): 5.0}, m)[_dt.date(2026, 12, 24)] < 25)
    ck('ein zu kleiner Monatswert deckelt die Vorhersage nicht', klarer_tag({_dt.date(2026, 4, 20): 80.0}, m)[_dt.date(2026, 4, 20)] == 80.0)
    h = streuung(w, 24.7, heute=D(0), rest_kwh=3.75)
    ck('heute: 0,6 und nur der Rest', abs(h[D(0)] - .6 * .5 * b[D(0)]) < 2e-3 and h[D(1)] == b[D(1)] and abs(h[D(6)] - 1.08 * b[D(6)]) < 2e-3, h)
    ck('vergangene Tage fallen weg', D(-1) not in streuung({D(-1): 5, D(0): 5}, 24, heute=D(0)))
    ck('Stundenwerte wie E plan_tage', streuung({D(0): [0] * 10 + [2.5, 2.5] + [0] * 12}, 20) == streuung({D(0): 5}, 20))
    ck('Datum als date', streuung({_dt.date(2026, 12, 24): 5}, 20) == streuung({D(0): 5}, 20))
    for x in (None, {}, [], 'x', 5, {'x': 5}, {D(0): None}, {D(0): 'n/a'}, {D(0): float('nan')}, {D(0): -3}, {D(0): True}, {D(0): [None] * 24}):
        ck('Unlesbares -> {}', streuung(x) == {}, (x, streuung(x)))
    for k in (None, 0, -1, 'x', [], [1], [None] * 12, [0] * 12, {}, {D(0): None}, float('nan')):
        r = streuung({D(0): 5, D(1): 8}, k, breite=52); ck('klarer Tag unbrauchbar -> Ersatz aus der Vorhersage', len(r) == 2 and all(v > 0 for v in r.values()), (k, r))
    for br in (None, 0, 52, -35, 69, 90, 'x', float('nan'), True):
        r = streuung({D(0): 5, '2027-06-20': 8}, breite=br); ck('jede Breite', len(r) == 2 and all(math.isfinite(v) and 0 < v < 60 for v in r.values()), (br, r))
    ck('null Sonne ueberall -> {}', streuung({D(0): 0, D(1): 0}) == {})
    print('pv_streuung: %d OK, %d FEHL' % tuple(n))
    return n[1] == 0


if __name__ == '__main__':
    import sys
    sys.exit(0 if selbsttest() else 1)
