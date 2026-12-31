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


def __getattr__(name):   # PRUEFTEIL_V1: der Selbsttest liegt in basis/pruef/fortschreibung_teil.py und kommt erst, wenn jemand ihn braucht
    if name not in ('selftest',):
        raise AttributeError(name)
    import os
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'basis', 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'fortschreibung', name)


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--selftest' in a:
        sys.exit(__getattr__('selftest')())
    if '--demo' in a:
        sys.exit(demo())
    print(__doc__)
    sys.exit(0)
