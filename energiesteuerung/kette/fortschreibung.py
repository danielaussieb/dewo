#!/usr/bin/env python3
"""fortschreibung.py - der Rechenkern des Waermemodells (B2.6).

Schreibt den Pufferbestand ueber die Planachse fort und macht daraus eine Zahl:
wie lange der Puffer ohne Nachlegen traegt. FS_WP_V2 (14.10.2026): der WP-Vorschlag
(zweiter Lauf mit fester COP 4,23 und 1550 W) ist gestrichen -- die WP plant der
Verteiler mit Kennlinie und Guetegrad; seit 13.10. lief der Vorschlag nicht mehr.

Spezifikation: claude/FORTSCHREIBUNG_SPEZIFIKATION.md
Reiner Rechenkern - KEIN Netz, KEIN MQTT, KEIN Schreibpfad. Rueckweg: rm.

  python3 fortschreibung.py --selftest     alle Pruefungen inkl. Gegenproben
  python3 fortschreibung.py --demo         ein Winterbeispiel zum Ansehen

Alle Terme sind gemessen; neu ist die Zusammensetzung. Drei Zahlen sind
BESCHLUSS und nicht Messung - sie tragen unten das Wort BESCHLUSS im Kommentar.
"""

import sys
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# Konstanten - Herkunft steht an jeder Zeile
# ---------------------------------------------------------------------------

KWH_JE_K     = 1.547   # je Fuehlerzone, 1333 L * 1,16 Wh/(l*K)  [gemessen, Helfer]
PUFFER_BASIS = 23.0    # Grad C, ab hier zaehlt Waerme als nutzbar [gemessen, Helfer]
ZONEN        = 3       # ETA-Dreiklang

STEH_ANKER_KWH_H = 0.71   # bei 56 C   [gemessen, n=37, Sommer 50-70 C]
STEH_ANKER_T     = 56.0
STEH_ANKER_TAUS  = 20.6   # Median-Aussentemperatur der Ankerklasse [gemessen]
T_BEZUG          = 20.0   # BESCHLUSS - Heizraum-Median Winter 20,9 C, n=552

ABBRAND_KWH_H   = 12.7   # Netto-Anstieg, median [gemessen, 89 Abbraende]
ABBRAND_DAUER_H = 6.0    # Median-Dauer          [gemessen, 89 Abbraende]
ABGAS_AN_C      = 80.0   # liegt in der Luecke P70=41 / P80=208 [gemessen]

SOLAR_KWH_H     = 0.7    # median Zufluss bei warmem Kollektor [gemessen, 70 h]
KOLLEKTOR_AN_C  = 40.0

# --- SOLARTERM_V1 (28.08.2026) - Kollektorbilanz mit Verlustschwelle --------
# Geeicht an 43 reinen Sommertagen, 669 Tagstunden (SOLAREICH_V1, MASTER 81,
# Spez 2.4.5). P und Q sind gegen den PUFFER-Zufluss geeicht, nicht gegen den
# Bruttoertrag: der WW-Vorrang steckt IMPLIZIT in ihnen. Deshalb wird WW hier
# NICHT noch einmal abgezogen - wer das taete, zaehlte zweimal (Spez 2.4.6).
SOLAR_P                = 6.700   # kWh_th je kWh/m2 GTI  [gemessen; = A_eff*ETA0]
SOLAR_Q                = 0.0300  # kWh/(h*K)             [gemessen; K_V = 30,0 W/K]
SOLAR_DT_UNTEN         = 9.03    # K, Puffermitte minus untere Zone [gemessen, Median]
# GESETZT, nicht gefittet (Spez 2.4.6): ohne ihn ueberschaetzt der Term an
# schwachen Tagen um 28,3 % der Bandbreite des Holzsignals, mit ihm um 3,3 %.
# Der freie WW-Fit waere physikalisch unmoeglich gewesen (opt. Wirkungsgrad
# 0,889 gegen 0,77 im Datenblatt, Falle 16). Widerlegt durch einen lebenden
# WW-Fuehler unten - dann wird gegen Brutto geeicht und er entfaellt ersatzlos.
SOLAR_ABSCHLAG_KWH_TAG = 6.0     # kWh_th je Kalendertag

BAND_P75 = 73.4   # frueh   [gemessen, 90 Anheizvorgaenge]
BAND_MED = 24.6   # State
BAND_P25 = 1.2    # spaet

GELEGENHEIT_VON = 7    # BESCHLUSS (Betreiber, 29.07.) - Fenster 07-20 Uhr
GELEGENHEIT_BIS = 20

WOCHENTAG = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So']

# Nur der Selbsttest setzt hier etwas hinein. Eine Gegenprobe, die nicht beisst,
# ist ein Test zu wenig - nicht ein Fehler weniger (L119).
_MUT = set()


# ---------------------------------------------------------------------------
# Bestand <-> Temperatur
# ---------------------------------------------------------------------------

def bestand_aus_t(temperaturen):
    """kWh aus den drei Zonentemperaturen - dieselbe Vorschrift wie der Helfer."""
    return sum(max(t - PUFFER_BASIS, 0.0) * KWH_JE_K for t in temperaturen)


def t_aus_bestand(kwh):
    """Energieaequivalente Mitteltemperatur. Umkehrung von bestand_aus_t bei
    gleicher Temperatur in allen drei Zonen. Fuer den Stehverlust ist das
    richtige Mass die mittlere Uebertemperatur, nicht die oberste Zone."""
    return PUFFER_BASIS + kwh / (ZONEN * KWH_JE_K)


# ---------------------------------------------------------------------------
# Stehverlust - drei Bezugsformen, jede an denselben Messpunkt verankert
# ---------------------------------------------------------------------------

def _k_steh(form):
    if form == 'fest20':
        return STEH_ANKER_KWH_H / (STEH_ANKER_T - T_BEZUG)
    if form == 'ursprung':
        return STEH_ANKER_KWH_H / STEH_ANKER_T
    if form == 'aussen':
        return STEH_ANKER_KWH_H / (STEH_ANKER_T - STEH_ANKER_TAUS)
    raise ValueError('unbekannte Stehverlust-Form: %r' % (form,))


def stehverlust(t_puffer, form='fest20', t_aussen=None):
    """kWh/h. Immer >= 0 - eine negative Form waere ein Beweis zu schmaler
    Daten, nicht ein physikalischer Befund (L131)."""
    if form == 'fest20':
        dt = t_puffer - T_BEZUG
    elif form == 'ursprung':
        dt = t_puffer
    elif form == 'aussen':
        if t_aussen is None:
            raise ValueError('Form "aussen" braucht t_aussen')
        dt = t_puffer - t_aussen
    else:
        raise ValueError('unbekannte Stehverlust-Form: %r' % (form,))
    if 'kein_clamp' not in _MUT:
        dt = max(0.0, dt)
    return _k_steh(form) * dt


# ---------------------------------------------------------------------------
# Die Fortschreibung
# ---------------------------------------------------------------------------

def lauf(bestand0, bedarf_kwh, t_aussen=None,
         abbrand_rest_h=0.0, solar_erste_stunde=0.0,
         gti_kwh=None, solar_tage=None, form='fest20',
         groesse=1.0, solar_groesse=1.0, solar_abschlag=None, abbrand_kwh_h=None, max_c=None):
    """Eine Bilanzzeile ueber len(bedarf_kwh) Stunden.

    bestand0            kWh im Puffer jetzt
    bedarf_kwh[]        kWh_th je Stunde, aus waermefelder.py
    t_aussen[]          Grad C je Stunde - nur fuer form='aussen' noetig
    abbrand_rest_h      verbleibende Stunden des LAUFENDEN Abbrands
    solar_erste_stunde  kWh nur fuer Stunde 0, danach 0 - der ALTE Term.
                        Er bleibt, weil drei weitere Leser lauf() aufrufen.
    gti_kwh[]           SOLARTERM_V1: kWh/m2 je Stunde auf der Kollektorebene
                        (global_tilted_irradiance, tilt 70, azimuth 0 = Sued).
                        Ohne diese Liste rechnet lauf() wie bisher.
    solar_tage[]        Kalendertag-Index je Stunde, fuer den Tagesabschlag.
                        Ohne sie gilt der ganze Lauf als EIN Tag.
    groesse, solar_groesse, solar_abschlag, abbrand_kwh_h
                        FS_GROESSE_V1 (22.12.2026): ein anderer Standort als der gemessene --
                        Puffer (Stehverlust, Inhalt je K) und Kollektorflaeche im Verhaeltnis zum
                        Referenzstandort, Tagesabschlag und Nettoanstieg je Stunde Abbrand selbst.
                        Ohne sie (1.0 / None) Bit fuer Bit die Rechnung des Referenzstandorts.
    max_c               ueber diese Temperatur waermt die Sonne den Puffer nicht (der Kollektor
                        steht); solar_brutto bleibt, was er braechte. None: ohne Grenze wie bisher
                        (der grosse Puffer des Referenzstandorts kommt nie so weit).

    Rueckgabe: dict mit den Reihen.
    """
    n = len(bedarf_kwh)
    if t_aussen is not None and len(t_aussen) != n:
        raise ValueError('t_aussen hat %d Werte, bedarf_kwh %d' % (len(t_aussen), n))
    if gti_kwh is not None:
        # Kein stiller Fallback: ohne Aussentemperatur gibt es kein dT, und ohne
        # dT waere der Term eine Gerade - genau die Bauform, die verworfen wurde
        # (Spez 2.4.2). Lieber hart abbrechen als still das Falsche rechnen.
        if len(gti_kwh) != n:
            raise ValueError('gti_kwh hat %d Werte, bedarf_kwh %d' % (len(gti_kwh), n))
        if t_aussen is None:
            raise ValueError('gti_kwh ohne t_aussen: ohne Aussentemperatur kein dT. '
                             'Kein stiller Fallback (Spez 2.4.2 und 5).')
        if solar_tage is not None and len(solar_tage) != n:
            raise ValueError('solar_tage hat %d Werte, bedarf_kwh %d'
                             % (len(solar_tage), n))

    bestand = float(bestand0)
    voll = None if max_c is None else max(0.0, max_c - PUFFER_BASIS) * ZONEN * KWH_JE_K * groesse
    _abschlag_rest = {}
    r = {'bestand': [], 'stehverlust': [], 'abbrand': [], 'solar': [],
         'bedarf': [], 'solar_brutto': [], 'solar_abschlag': [],
         'solar_unten_c': []}   # SOLAR_BOILER_V1: gegen welche Temperatur der Kollektor hier gerechnet ist

    for h in range(n):
        t_p = t_aus_bestand(bestand / groesse)
        steh = stehverlust(t_p, form, t_aussen[h] if t_aussen else None) * groesse

        # --- laufender Abbrand: nie laenger als die Median-Dauer -------------
        if 'kein_abbrand_deckel' in _MUT:
            anteil = 1.0 if abbrand_rest_h > 0 else 0.0
        else:
            anteil = max(0.0, min(1.0, abbrand_rest_h - h))
        abbr = (ABBRAND_KWH_H if abbrand_kwh_h is None else abbrand_kwh_h) * anteil

        # --- Doppelzaehlung: der Abbrand-Anstieg ist NETTO -------------------
        # In Abbrandstunden steckt der Hausabzug bereits in den 12,7 kWh/h.
        if 'kein_doppelschutz' in _MUT:
            bed = bedarf_kwh[h]
        else:
            bed = bedarf_kwh[h] * (1.0 - anteil)

        # --- SOLARTERM_V1: Kollektorbilanz mit Verlustschwelle ---------------
        # Ohne gti_kwh bleibt das ALTE Verhalten - die drei Fremdleser sehen
        # keine Aenderung. t_p ist die energieaequivalente Puffermitte DIESER
        # Stunde: daraus kommt die Rueckkopplung (heisserer Puffer -> weniger
        # Ertrag), und sie ist nicht kosmetisch - sie kostet an einem klaren
        # Augusttag 0,47 kWh.
        if gti_kwh is None:
            sol_brutto = solar_erste_stunde if h == 0 else 0.0
            sol_ab = 0.0
            _unten = SOLAR_DT_UNTEN
        else:
            # Der Kollektor arbeitet gegen den KALTEN Ruecklauf: die Solarwendel
            # sitzt unten, nicht in der Puffermitte.
            _unten = 0.0 if 'solar_dt_mitte' in _MUT else SOLAR_DT_UNTEN
            _dt = 0.0 if 'solar_kein_dt' in _MUT else (t_p - _unten) - t_aussen[h]
            _q = 0.0 if 'solar_kein_verlust' in _MUT else SOLAR_Q
            _roh = (SOLAR_P * gti_kwh[h] - _q * _dt) * solar_groesse
            sol_brutto = _roh if 'solar_kein_max0' in _MUT else max(0.0, _roh)
            # Der Tagesabschlag zehrt an den FRUEHEN Solarstunden. Ein
            # angebrochener Tag traegt ihn voll - das ist die konservative
            # Richtung (Spez 3.1: eine verpasste Gelegenheit kostet mehr).
            _tag = solar_tage[h] if solar_tage is not None else 0
            _ab_tag = 0.0 if 'solar_kein_abschlag' in _MUT else (SOLAR_ABSCHLAG_KWH_TAG if solar_abschlag is None else solar_abschlag)
            if _tag not in _abschlag_rest:
                _abschlag_rest[_tag] = _ab_tag
            sol_ab = min(sol_brutto, _abschlag_rest[_tag])
            _abschlag_rest[_tag] -= sol_ab
        sol = sol_brutto - sol_ab
        if voll is not None:
            sol = min(sol, max(0.0, voll - (bestand - bed - steh + abbr)))

        bestand = bestand - bed - steh + sol + abbr
        if bestand < 0.0:
            bestand = 0.0

        r['bestand'].append(bestand)
        r['stehverlust'].append(steh)
        r['abbrand'].append(abbr)
        r['solar'].append(sol)
        r['solar_brutto'].append(sol_brutto)
        r['solar_abschlag'].append(sol_ab)
        r['solar_unten_c'].append(t_p - _unten)
        r['bedarf'].append(bed)
    return r


# ---------------------------------------------------------------------------
# Reichweite - ein Band, keine Schwelle
# ---------------------------------------------------------------------------

def _erste_unterschreitung(reihe, schwelle):
    """Index der ersten Stunde mit bestand < schwelle, sonst None.
    Keine Interpolation innerhalb der Stunde - das waere Scheingenauigkeit
    neben einem Band von 1,2 bis 73,4 kWh."""
    for i, b in enumerate(reihe):
        if b < schwelle:
            return i
    return None


def reichweite(reihe, zeiten):
    """Gibt das Band zurueck. zeiten[] sind naive datetime auf der Planachse
    und beschriften den BEGINN der Stunde."""
    n = len(reihe)
    i_frueh = _erste_unterschreitung(reihe, BAND_P75)
    i_med = _erste_unterschreitung(reihe, BAND_MED)
    i_spaet = _erste_unterschreitung(reihe, BAND_P25)
    offen = i_med is None

    def zeit(i):
        if i is None:
            return None
        return zeiten[i] if i < len(zeiten) else None

    return {
        'n': n,
        'h': n if i_med is None else i_med,
        'offen': offen,
        'von': zeit(i_frueh),
        'bis': zeit(i_spaet),
        'h_frueh': n if i_frueh is None else i_frueh,
        'h_spaet': n if i_spaet is None else i_spaet,
    }


def letzte_gelegenheit(zeiten, bis_zeit):
    """Letzte volle Stunde im Fenster 07-20, die vor bis_zeit liegt."""
    if bis_zeit is None:
        return None
    treffer = None
    for t in zeiten:
        if t >= bis_zeit:
            break
        if GELEGENHEIT_VON <= t.hour <= GELEGENHEIT_BIS:
            treffer = t
    return treffer


def _stempel(t):
    return '%s %02d Uhr' % (WOCHENTAG[t.weekday()], t.hour)


def _spanne(rw):
    """Die Spanne als Text. Drei Faelle, und keiner darf still danebengehen:
    ganz jenseits des Horizonts - Anfang bekannt, Ende jenseits - beide bekannt."""
    horizont = 'ueber die naechsten %d Stunden hinaus' % rw['n']
    if rw['von'] is None:
        return horizont
    if rw['bis'] is None:
        return 'bis mindestens %s, spaetestes Ende %s' % (_stempel(rw['von']), horizont)
    return 'bis %s bis %s' % (_stempel(rw['von']), _stempel(rw['bis']))


def holz_text(rw, gelegenheit):
    """Klartext. Eine Spanne, nie eine Schwelle. FS_WP_V2: ohne den Satz zum WP-Vorschlag."""
    if rw['h_frueh'] == 0:
        kern = 'Der Puffer ist bereits im Nachlege-Band.'
    elif rw['von'] is None:
        kern = 'Der Puffer traegt %s.' % _spanne(rw)
    else:
        kern = 'Ohne Nachlegen traegt der Puffer %s.' % _spanne(rw)
    teile = [kern]
    if gelegenheit is not None:
        teile.append('Letzte bequeme Gelegenheit: %s.' % _stempel(gelegenheit))
    teile.append('Danach traegt der Estrich noch einige Stunden - das ist nicht gerechnet.')
    return ' '.join(teile)


# ---------------------------------------------------------------------------
# Selbsttest
# ---------------------------------------------------------------------------

def _achse(n, start=None):
    t0 = start or datetime(2026, 1, 8, 18, 0)
    return [t0 + timedelta(hours=i) for i in range(n)]


def _nah(a, b, tol=1e-6):
    return abs(a - b) <= tol


def selftest():
    p = []

    def pruef(name, ok):
        p.append((name, bool(ok)))

    # --- Bestand <-> Temperatur ---------------------------------------------
    pruef('bestand_aus_t(23,23,23) = 0', _nah(bestand_aus_t([23.0] * 3), 0.0))
    pruef('t_aus_bestand(0) = 23 C', _nah(t_aus_bestand(0.0), 23.0))
    pruef('Hin und zurueck bei 60 C',
          _nah(t_aus_bestand(bestand_aus_t([60.0] * 3)), 60.0, 1e-9))
    pruef('169,7 kWh -> 59,6 C', _nah(t_aus_bestand(169.7), 59.57, 0.02))

    # --- Stehverlust ---------------------------------------------------------
    for form, taus in (('fest20', None), ('ursprung', None), ('aussen', STEH_ANKER_TAUS)):
        pruef('Anker %s: 0,71 kWh/h bei 56 C' % form,
              _nah(stehverlust(STEH_ANKER_T, form, taus), STEH_ANKER_KWH_H, 1e-9))
    pruef('Stehverlust nie negativ (10 C)', stehverlust(10.0, 'fest20') >= 0.0)
    pruef('Stehverlust steigt mit T',
          stehverlust(60.0, 'fest20') > stehverlust(40.0, 'fest20'))

    # --- Monotonie -----------------------------------------------------------
    r = lauf(170.0, [3.0] * 24)
    pruef('ohne Zufluesse faellt der Bestand streng monoton',
          all(r['bestand'][i] > r['bestand'][i + 1] for i in range(len(r['bestand']) - 1)))
    pruef('Bestand nie negativ', all(b >= 0.0 for b in lauf(5.0, [9.0] * 24)['bestand']))

    # --- Doppelzaehlung ------------------------------------------------------
    r = lauf(100.0, [4.0] * 6, abbrand_rest_h=3.0)
    pruef('Abbrandstunde zieht keinen Bedarf ab', _nah(r['bedarf'][0], 0.0))
    pruef('nach dem Abbrand zieht der Bedarf wieder', _nah(r['bedarf'][4], 4.0))
    pruef('Abbrandstunde steigt netto', r['bestand'][0] > 100.0)

    # --- Abbrand-Deckel ------------------------------------------------------
    r = lauf(100.0, [0.0] * 10, abbrand_rest_h=1.0)
    pruef('Abbrand-Deckel: nur 1 Stunde Anstieg',
          _nah(r['abbrand'][0], ABBRAND_KWH_H) and _nah(r['abbrand'][1], 0.0))
    r = lauf(100.0, [4.0] * 4, abbrand_rest_h=0.5)
    pruef('Teilstunde: halber Anstieg', _nah(r['abbrand'][0], ABBRAND_KWH_H * 0.5))
    pruef('Teilstunde: halber Bedarf', _nah(r['bedarf'][0], 2.0))

    # --- Solar: SOLARTERM_V1 (Spez 6.1.1) -------------------------------------
    import math as _m

    def _gti_tag(sp):
        """Attrappe eines Tagesgangs: Sonne 05-19 Uhr, sinusfoermig."""
        return [sp * _m.sin(_m.pi * ((h - 5) / 14.0))
                if 0.0 < (h - 5) / 14.0 < 1.0 else 0.0 for h in range(24)]

    # Die Bestaende kommen aus bestand_aus_t(), nicht aus Literalen: der Test
    # bleibt richtig, wenn PUFFER_BASIS/KWH_JE_K je einmal nachgezogen werden.
    _B56 = bestand_aus_t([56.0] * 3)
    _T20 = [20.0] * 24
    _NULL = [0.0] * 24
    # gerechnet, nicht geraten: Spitze fuer brutto 23,400 kWh bei dT 26,97 K
    _SP_KLAR, _SP_TRUEB, _SP_SCHWACH = 0.5704, 0.1141, 0.2029
    _gk = _gti_tag(_SP_KLAR)

    # T0 - die Attrappe wird selbst gezaehlt, BEVOR sie etwas beweisen darf:
    # ohne echten Tagesgang koennten T2, T3 und T6 gar nicht greifen. Acht
    # distinkte Werte sind das Maximum, weil der Sinus um Mittag symmetrisch ist.
    pruef('Solar T0: Attrappe 24 h, echter Tagesgang, gti nicht konstant',
          len(_gk) == 24 and len(set(round(x, 4) for x in _gk)) >= 6
          and max(_gk) > 0.0 and min(_gk) == 0.0)

    def _tag_lauf(sp, best=None, tage=None, n=24):
        rr = lauf(_B56 if best is None else best, [0.0] * n,
                  t_aussen=_T20 * (n // 24), gti_kwh=_gti_tag(sp) * (n // 24),
                  solar_tage=tage)
        return sum(rr['solar_brutto']), sum(rr['solar']), rr

    r = lauf(_B56, _NULL, t_aussen=_T20, gti_kwh=_NULL)
    pruef('Solar T1: gti = 0 -> brutto 0,0 EXAKT in jeder Stunde',
          all(_nah(x, 0.0) for x in r['solar_brutto']))

    # T2 - gerechnet aus den Eichwerten: gti_min = Q*dT/P
    #      dT 20/30/40/50 K -> 0,0896 / 0,1343 / 0,1791 / 0,2239 kWh/m2/h
    #      Spez 2.4.5 nennt 0,090 / 0,134 / 0,179 / 0,224 - unabhaengig getroffen.
    _ok2 = True
    for _dtv in (20.0, 30.0, 40.0, 50.0):
        _bb = bestand_aus_t([_dtv + 20.0 + SOLAR_DT_UNTEN] * 3)
        _gmin = SOLAR_Q * _dtv / SOLAR_P
        # NUR Stunde 0: ab Stunde 1 hat der Stehverlust den Bestand gesenkt,
        # damit sinkt dT und die Schwelle rutscht unter das Test-gti. Die
        # Attrappe hat genau das gefangen - ein Test ueber drei Stunden waere
        # an der Physik des Wirts gescheitert, nicht am Term.
        _rr = lauf(_bb, [0.0], t_aussen=[20.0], gti_kwh=[_gmin * 0.999])
        _ok2 = _ok2 and _nah(_rr['solar_brutto'][0], 0.0)
    pruef('Solar T2: gti knapp unter der Schwelle Q*dT/P -> brutto 0,0 (vier dT)', _ok2)

    pruef('Solar T3: mehr Einstrahlung liefert nie weniger',
          _tag_lauf(_SP_KLAR)[0] >= _tag_lauf(_SP_KLAR * 0.5)[0])

    # T4 - die Rueckkopplung, STRENG: bei Gleichheit waere sie ausgebaut
    _a40 = _tag_lauf(_SP_KLAR, best=bestand_aus_t([40.0] * 3))[0]
    _a56 = _tag_lauf(_SP_KLAR, best=bestand_aus_t([56.0] * 3))[0]
    _a70 = _tag_lauf(_SP_KLAR, best=bestand_aus_t([70.0] * 3))[0]
    pruef('Solar T4: heisserer Puffer liefert STRIKT weniger (40 > 56 > 70 C)',
          _a40 > _a56 > _a70)

    _, _, _r6 = _tag_lauf(_SP_KLAR)
    pruef('Solar T6: brutto[h] <= P*gti[h] in JEDER Stunde',
          all(b <= SOLAR_P * g + 1e-9 for b, g in zip(_r6['solar_brutto'], _gk)))

    # T7 - der gemessene Median ist 23,4 kWh/Tag ueber ALLE Stunden mit GTI > 0
    #      (Spez 2.4.5), NICHT die 25,2 aus 79: andere Grundgesamtheit.
    #      Mit der Rueckkopplung liefert der Lauf 22,931 - im Band 18,72..28,08.
    _b7 = _tag_lauf(_SP_KLAR)[0]
    pruef('Solar T7: klarer Augusttag im Band 23,4 +-20 % (18,72..28,08)',
          18.72 <= _b7 <= 28.08)

    # T8 - gemessen an trueben Tagen: -0,3 und -1,0 kWh/Tag (79.7 B).
    #      Ein linearer Faktor haette hier 3,2-3,7 kWh ERFUNDEN (Spez 2.4.2).
    pruef('Solar T8: trueber Tag -> brutto unter 1,0 kWh', _tag_lauf(_SP_TRUEB)[0] < 1.0)

    _b9, _n9, _ = _tag_lauf(_SP_KLAR)
    pruef('Solar T9: netto == max(0, brutto - 6,0) und nie negativ',
          _nah(_n9, max(0.0, _b9 - SOLAR_ABSCHLAG_KWH_TAG)) and _n9 >= 0.0)

    # T10 - brutto STRIKT zwischen 0 und dem Abschlag. Ohne das "strikt groesser
    #       0" pruefte der Test nur max(0, ...) und der Abschlag bliebe ungedeckt.
    _b10, _n10, _ = _tag_lauf(_SP_SCHWACH)
    pruef('Solar T10: brutto unter dem Abschlag -> Tag exakt 0',
          0.0 < _b10 < SOLAR_ABSCHLAG_KWH_TAG and _nah(_n10, 0.0))

    # T11 - EINE Stunde bei bekanntem Bestand: die Rueckkopplung darf die
    #       Erwartung nicht verwaschen. Gerechnet: P*gti - Q*((56 - 9,03) - 20).
    _X11 = 0.400
    _SOLL11 = SOLAR_P * _X11 - SOLAR_Q * ((56.0 - SOLAR_DT_UNTEN) - 20.0)
    _r11 = lauf(_B56, [0.0], t_aussen=[20.0], gti_kwh=[_X11])
    pruef('Solar T11: Arbeitspunkt 56/20 C, gti 0,400 -> brutto exakt',
          _nah(_r11['solar_brutto'][0], _SOLL11, 1e-9))

    # T12 - der Abschlag gilt JE KALENDERTAG, nicht einmal je Lauf
    _r12 = lauf(_B56, [0.0] * 48, t_aussen=_T20 * 2, gti_kwh=_gk * 2,
                solar_tage=[0] * 24 + [1] * 24)
    pruef('Solar T12: zwei Tage ziehen 2 x 6,0 kWh ab',
          _nah(sum(_r12['solar_abschlag']), 2 * SOLAR_ABSCHLAG_KWH_TAG))

    # T13 - Rueckwaertskompatibilitaet: ohne gti_kwh das ALTE Verhalten.
    #       Das ist der Test, der die drei Fremdleser schuetzt.
    r = lauf(100.0, [0.0] * 5, solar_erste_stunde=SOLAR_KWH_H)
    pruef('Solar T13: ohne gti_kwh unveraendert - Solar nur in Stunde 0',
          _nah(r['solar'][0], SOLAR_KWH_H) and all(_nah(x, 0.0) for x in r['solar'][1:]))

    try:
        lauf(_B56, _NULL, gti_kwh=_gk)
        pruef('Solar T14: gti ohne t_aussen bricht hart ab', False)
    except ValueError:
        pruef('Solar T14: gti ohne t_aussen bricht hart ab', True)

    # --- FS_WP_V2: der WP-Vorschlag ist gestrichen ----------------------------
    bed = [4.0] * 48
    ohne = lauf(110.0, bed)
    z = _achse(48)
    rw_o = reichweite(ohne['bestand'], z)
    pruef('FS_WP_V2: lauf() liefert keine WP-Reihe und keine Aufnahme mehr',
          not any(k in ohne for k in ('wp' + '_w', 'wp' + '_kwh_th', 'auf' + 'nahme')))
    pruef('FS_WP_V2: keine COP-Konstante mehr im Modul', 'C' + 'OP' not in globals() and 'P_EL' + '_W' not in globals())

    # --- Reichweite und Band -------------------------------------------------
    pruef('Band: von liegt vor bis', rw_o['h_frueh'] <= rw_o['h_spaet'])
    pruef('Band: der State liegt dazwischen',
          rw_o['h_frueh'] <= rw_o['h'] <= rw_o['h_spaet'])
    off = reichweite(lauf(170.0, [0.0] * 48)['bestand'], z)
    pruef('Horizontrand: offen=True und h=48', off['offen'] and off['h'] == 48)
    pruef('Horizontrand: kein None, kein 999', isinstance(off['h'], int))

    # --- Gelegenheit ---------------------------------------------------------
    g = letzte_gelegenheit(z, rw_o['von'])
    pruef('Gelegenheit liegt im Fenster 07-20',
          g is not None and GELEGENHEIT_VON <= g.hour <= GELEGENHEIT_BIS)
    pruef('Gelegenheit liegt vor dem fruehen Bandende', g < rw_o['von'])

    # --- Klartext ------------------------------------------------------------
    txt = holz_text(rw_o, g)
    pruef('Klartext nennt eine Spanne, keine Schwelle',
          ' bis ' in txt and 'Schwelle' not in txt)
    pruef('Klartext nennt den Estrich', 'Estrich' in txt)
    # Der Fall, der vorher still danebenging: Anfang bekannt, Ende jenseits 48 h.
    halb = reichweite(lauf(80.0, [1.4] * 48)['bestand'], z)
    pruef('halb offenes Band: Anfang bekannt, Ende jenseits',
          halb['von'] is not None and halb['bis'] is None)
    t2 = holz_text(halb, None)
    pruef('halb offenes Band: Text nennt Anfang UND Horizont',
          'mindestens' in t2 and 'hinaus' in t2 and 'None' not in t2)
    for probe in (lauf(170.0, [0.0] * 48), lauf(5.0, [9.0] * 48), lauf(80.0, [1.4] * 48)):
        rp = reichweite(probe['bestand'], z)
        pruef('Text ohne None in jedem Bandfall (h_frueh=%d)' % rp['h_frueh'],
              'None' not in holz_text(rp, None))

    # --- Argumentpruefung ----------------------------------------------------
    try:
        lauf(100.0, [1.0] * 5, t_aussen=[0.0] * 4)
        pruef('Laengenpruefung t_aussen greift', False)
    except ValueError:
        pruef('Laengenpruefung t_aussen greift', True)
    try:
        stehverlust(50.0, 'phantasie')
        pruef('unbekannte Form bricht hart ab', False)
    except ValueError:
        pruef('unbekannte Form bricht hart ab', True)

    # --- FS_GROESSE_V1: ein anderer Standort im Verhaeltnis zum gemessenen ----
    _gb = dict(bedarf_kwh=[2.0] * 30, t_aussen=[5.0] * 30, abbrand_rest_h=2.5, gti_kwh=[0.6 if 9 <= h % 24 <= 15 else 0.0 for h in range(30)],
               solar_tage=[h // 24 for h in range(30)])
    _g1 = lauf(100.0, **_gb)
    pruef('Groesse 1 = ohne Angabe, Bit fuer Bit', _g1 == lauf(100.0, groesse=1.0, solar_groesse=1.0, solar_abschlag=SOLAR_ABSCHLAG_KWH_TAG, abbrand_kwh_h=ABBRAND_KWH_H, **_gb))
    _gk = dict(_gb, bedarf_kwh=[0.5] * 30)
    _g4 = lauf(25.0, groesse=0.25, solar_groesse=0.25, solar_abschlag=SOLAR_ABSCHLAG_KWH_TAG * 0.25, abbrand_kwh_h=ABBRAND_KWH_H * 0.25, **_gk)
    pruef('ein Viertel von allem: jede Reihe ein Viertel', all(_nah(x, y / (1.0 if k == 'solar_unten_c' else 4.0), 1e-9) for k in _g1 for x, y in zip(_g4[k], _g1[k])))
    pruef('kleiner Puffer, gleiche Temperatur: Stehverlust im selben Verhaeltnis', _nah(lauf(50.0, [0.0], groesse=0.5)['stehverlust'][0], 0.5 * lauf(100.0, [0.0])['stehverlust'][0], 1e-9))
    pruef('doppelte Flaeche: doppelter Bruttoertrag der ersten Stunde', _nah(lauf(100.0, [0.0], t_aussen=[10.0], gti_kwh=[0.8], solar_groesse=2.0)['solar_brutto'][0],
                                                                       2.0 * lauf(100.0, [0.0], t_aussen=[10.0], gti_kwh=[0.8])['solar_brutto'][0], 1e-9))
    pruef('Abschlag 0: brutto = netto', (lambda r: r['solar'] == r['solar_brutto'] and sum(r['solar_abschlag']) == 0.0)(lauf(100.0, solar_abschlag=0.0, **_gb)))

    _gm = dict(bedarf_kwh=[0.05] * 48, t_aussen=[24.0] * 48, gti_kwh=[0.85 if 8 <= h % 24 <= 17 else 0.0 for h in range(48)], solar_tage=[h // 24 for h in range(48)], groesse=0.125, solar_groesse=0.9)
    _m0, _m1 = lauf(10.0, **_gm), lauf(10.0, max_c=75.0, **_gm)
    _tm = lambda r: max(t_aus_bestand(b / 0.125) for b in r['bestand'])
    pruef('500 l und viel Sonne: hoechstens max_c (ohne die Grenze %.0f C)' % _tm(_m0), _tm(_m0) > 90.0 and 74.0 < _tm(_m1) <= 75.0 + 1e-9 and sum(_m1['solar']) < sum(_m0['solar']))
    pruef('eine Grenze, die nie erreicht wird, aendert nichts', lauf(100.0, max_c=200.0, **_gb) == _g1)

    # --- Gegenproben: sie muessen BEISSEN ------------------------------------
    gegen = []

    def gegenprobe(name, marke, test):
        _MUT.add(marke)
        try:
            gefallen = not test()
        except Exception:
            gefallen = True
        finally:
            _MUT.discard(marke)
        gegen.append((name, gefallen))

    gegenprobe('Doppelschutz ausgebaut -> Test faellt', 'kein_doppelschutz',
               lambda: _nah(lauf(100.0, [4.0] * 6, abbrand_rest_h=3.0)['bedarf'][0], 0.0))
    gegenprobe('Stehverlust-Clamp ausgebaut -> Test faellt', 'kein_clamp',
               lambda: stehverlust(10.0, 'fest20') >= 0.0)
    gegenprobe('Abbrand-Deckel ausgebaut -> Test faellt', 'kein_abbrand_deckel',
               lambda: _nah(lauf(100.0, [0.0] * 10, abbrand_rest_h=1.0)['abbrand'][1], 0.0))

    gegenprobe('Solar G1: max(0,..) ausgebaut -> T1 faellt', 'solar_kein_max0',
               lambda: all(_nah(x, 0.0) for x in
                           lauf(_B56, _NULL, t_aussen=_T20, gti_kwh=_NULL)['solar_brutto']))
    gegenprobe('Solar G2: dT ignoriert -> T4 Antitonie faellt', 'solar_kein_dt',
               lambda: (_tag_lauf(_SP_KLAR, best=bestand_aus_t([40.0] * 3))[0]
                        > _tag_lauf(_SP_KLAR, best=bestand_aus_t([56.0] * 3))[0]
                        > _tag_lauf(_SP_KLAR, best=bestand_aus_t([70.0] * 3))[0]))
    gegenprobe('Solar G3: Verlustterm K_V = 0 -> T8 faellt (die Gerade kommt zurueck)',
               'solar_kein_verlust', lambda: _tag_lauf(_SP_TRUEB)[0] < 1.0)
    gegenprobe('Solar G4: dT auf die Puffermitte statt unten -> T11 faellt',
               'solar_dt_mitte',
               lambda: _nah(lauf(_B56, [0.0], t_aussen=[20.0],
                                 gti_kwh=[_X11])['solar_brutto'][0], _SOLL11, 1e-9))
    gegenprobe('Solar G5: Abschlag entfernt -> T10 faellt', 'solar_kein_abschlag',
               lambda: _nah(_tag_lauf(_SP_SCHWACH)[1], 0.0))

    # --- Ausgabe -------------------------------------------------------------
    schlecht = [n for n, ok in p if not ok]
    stumpf = [n for n, ok in gegen if not ok]
    for n, ok in p:
        if not ok:
            print('  FEHLER  %s' % n)
    for n, ok in gegen:
        if not ok:
            print('  STUMPF  %s' % n)
    print('Selbsttest: %d/%d Pruefungen, %d/%d Gegenproben beissen'
          % (len(p) - len(schlecht), len(p), len(gegen) - len(stumpf), len(gegen)))
    if schlecht or stumpf:
        print('NICHT BESTANDEN')
        return 1
    print('BESTANDEN')
    return 0


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def demo():
    z = _achse(48, datetime(2026, 1, 8, 18, 0))
    bed = [3.2 if (t.hour >= 22 or t.hour < 7) else 3.9 for t in z]
    ohne = lauf(150.0, bed)
    rw_o = reichweite(ohne['bestand'], z)
    g = letzte_gelegenheit(z, rw_o['von'])
    print('Start        %6.1f kWh  =  %.1f C mittlere Puffertemperatur'
          % (150.0, t_aus_bestand(150.0)))
    print('Bedarf 48 h  %6.1f kWh' % sum(bed))
    print('Stehverlust  %6.1f kWh  [Modell, im Bereich 50-70 C gestuetzt]'
          % sum(ohne['stehverlust']))
    print('')
    print('ohne WP      State %2d h   Band %2d bis %2d h' % (rw_o['h'], rw_o['h_frueh'], rw_o['h_spaet']))
    print('')
    print(holz_text(rw_o, g))
    return 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--selftest' in a:
        sys.exit(selftest())
    if '--demo' in a:
        sys.exit(demo())
    print(__doc__)
    sys.exit(0)
