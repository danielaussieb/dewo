#!/usr/bin/env python3
# -*- coding: ascii -*-
"""geraet_satz.py -- SATZ_V3 KLARTEXT_PROBE_V1 (17.12.2026, Bau 3 Nacht, Befund 16.12. 20:27: bei abgelehnter Probe stand "Test laeuft (Stufe 1);
Pause bis 20:30 Uhr"): probe_klartext(probe) -> ein Klartext je Phase des Selbsttests (wartet, laeuft, endet, fertig, abgelehnt; abgelehnt nennt
den Grund in Klartext); grund_klartext kennt dazu die Gruende 'Probe abgelehnt -- <Grund>' ("Test abgelehnt: <Klartext>") und 'Probe wartet --
Pause bis HH:MM' des Treibers TREIBER_GERAET_V6. Alles andere wortgleich wie V2. Schalter KLARTEXT_PROBE (Rueckweg sed ... False: wie V2).
geraet_satz.py -- SATZ_V2 GRUND_KLARTEXT_V1 (15.12.2026, Paket 13 Bau 2b Strang D, Vertrag BAU2B_V1 par. 0 E7 und par. 4): der Satz kennt den
Modus des Haushaltsgeraets (ziel.modus empfehlung | start_planen | ueberschuss), die Anmeldung (satz(geraet, werte, anmeldung)) und die Quellen des
GERAET_V2 (woraus.gern/noetig akku_bis_pct, netz_bis_ct); ohne diese Felder ist jeder Satz wortgleich wie V1. grund_klartext(grund, geraet) -> str
macht aus dem Grund des Treibers (Kanal grund) Klartext aus EINER Tabelle (GRUENDE: Muster -> Text); der Grund wird an '; ' in Teile getrennt,
jeder Teil braucht einen Eintrag; ein Teil ohne Eintrag zeigt 'Regel des Ger\u00e4ts' (nie den rohen Text). Gate: ein/claude/klartext_gate.py.
Fruehere Fassung:
geraet_satz.py -- GERAET_SATZ_V1 (14.12.2026, Paket 11): die Regel eines Geraets als EIN SATZ zum Gegenlesen.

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

FASSUNG = 'GERAET_SATZ_V28'   # V28 (Paket 72, 31.12.2026): THERMOSTAT_SPERRE_V1. V27 (Paket 70, 30.12.2026): EINGESCHALTET_V1. V26 (Paket 67, 29.12.2026): HEIZSTAB_FREIGABE_V1. V25 (Paket 63, 27.12.2026): Elektroheizung. V24 (Paket 62, 26.12.2026): SMARTSTART_V1. V23 (Paket 61): VORAUS_FEHLT_V1. V22 (Paket 60): RUHE_AUSFALL_V1. V21 (Paket 58): WARMWASSER_PLAN_V1. V20 (Paket 55, 25.12.2026): ROHFEHLER_V1 (kein "Regel des Geraets" mehr, wenn der Grund unbekannt ist). V19 (Paket 53, 25.12.2026): EVCC_FENSTER_V1 (Saetze der Waermepumpe ueber evcc), FRIST_KURZ_V1 (drei Fristen am Tag kurz genannt), KONTAKT_EINZELN_V1, GERAET_RUECKFALL_V1. V18 (Paket 52, 24.12.2026): ANSAGE_TEXT_V1 (derselbe Satz fuer Start und neuen Wert). V17 (Paket 51, 24.12.2026): PUMPE_ERWARTET_V1 (wann die Umwaelzpumpe laeuft), FRIST_LUECKE_V1. V16 (Paket 50, 24.12.2026): GEMEINSAM_TEXT_V1 (ein fertiger Satz ersetzt den Grund), SATZ_WERT_V1 (die Untergrenze des Akkus steht als Mindestwert da). V15 (Paket 49, 24.12.2026): NUR_ZEIGEN_V1. V14 (Paket 48, 24.12.2026): FRIST_SATZ_V1 (der Satz nennt die Fristen je Tageszeit), Gruende im Urlaub und bei jetzt starten. V13 (Paket 48, 24.12.2026): BEDINGUNG_KLAR_V1 (kurze Texte von Bedingungen und Orte als Satz). V12 (Paket 47, 24.12.2026): START_ANGESAGT_V1 (Start der Waermepumpe ueber evcc wird angesagt). SATZ_V11 STROMHEIZUNG_V1 (22.12.2026): Nachtspeicher, Heizung mit Raumfuehler, Thermostat; WP_LEISTUNG_V1 (23.12.2026): die Leistung der Waermepumpe folgt der Sonne. SATZ_V10 NAME_KLAR_V1 (22.12.2026, Paket 44): Namen mit Umlauten, eine Stelle fuer alle Anzeigen; SATZ_V9 GEPLANT_FRAGEN_V1 (22.12.2026): wo die Steuerung nur die Startzeit plant (Start planen, Fernstart) oder nur empfiehlt, nennt der Satz keine Zeitfenster und Grenzen -- der Treiber haelt dort nie eine ein; Freigabe aus heisst dort: sie mischt sich nicht ein. SATZ_V8 LEISTUNG_V1 (21.12.2026, Paket nach 38): Satz und Klartext fuer die stufenlose Leistung, Netz und Hausakku als Gegenrechnung; SATZ_V7 WP_HA_V1 (20.12.2026, Paket 29): Satz fuer die Waermepumpe ueber Griffe (anheben/sperren); SATZ_V6 AKKU_HA_V1 (20.12.2026, Paket nach 28): Satz fuer ziel absicht (Hausakku ueber die Griffe seiner Integration); SATZ_V5 HAUSHALT_START_V1 (20.12.2026): Satz fuer modus fernstart, Start erkennen, Klartext der Fernstart-Gruende; SATZ_V4 BETRIEBSART_V1 (20.12.2026, Paket 24): ein Satz zu den Betriebsarten; SATZ_V3 KLARTEXT_PROBE_V1 (17.12.2026, Bau 3 Nacht); SATZ_V2 GRUND_KLARTEXT_V1 (15.12.2026, Paket 13); V1 (14.12.2026, Paket 11)
SATZ_V5 = True   # SATZ_V5 HAUSHALT_START_V1: Satz und Klartext fuer modus fernstart und Start erkennen. Rueckweg: sed -i 's/^SATZ_V5 = True/SATZ_V5 = False/' basis/geraet_satz.py
SATZ_V2 = True   # SATZ_V2 (Paket 13). Rueckweg: sed -i 's/^SATZ_V2 = True/SATZ_V2 = False/' basis/geraet_satz.py (Satz wie V1; grund_klartext bleibt)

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
    return EINSTELLBAR if x is None else '1 Minute' if einheit == 'Minuten' and x == 1 else '%s %s' % (zahl_text(x), einheit) if einheit else zahl_text(x)


# ---- Teile ------------------------------------------------------------------------------------------------------------------------------
def _d(x):
    return x if isinstance(x, dict) else {}


def _l(x):
    return x if isinstance(x, list) else []


def _text(x):
    return x.strip() if isinstance(x, str) and x.strip() else None


WORTE = (('koerper', 'k\u00f6rper'), ('Waerme', 'W\u00e4rme'), ('waerme', 'w\u00e4rme'), ('Luefter', 'L\u00fcfter'), ('luefter', 'l\u00fcfter'),
         ('gebaeude', 'geb\u00e4ude'), ('spueler', 'sp\u00fcler'))   # Namen, die die App frueher selbst ohne Umlaut vergeben hat


def name_klar(n):   # NAME_KLAR_V1: der Name, wie ihn ein Mensch liest -- ueberall von hier (Zeitband, Journal, Schalt-Test, Sensoren, Meldungen)
    n = str(n or '').strip()
    for a, b in WORTE:
        n = n.replace(a, b)
    return n


# BEDINGUNG_KLAR_V1 (F3): kurze Texte, die an schon eingerichteten Haeusern in der Anlage stehen, liest der Mensch ausgeschrieben. Nur die Anzeige: der Text in der Anlage bleibt,
# denn an ihm erkennt die Einrichtung die Bedingung wieder.
BEDINGUNG_KLAR = (('Tor vermutet', 'Tor vermutlich offen'), ('Kreis heizt', 'Heizkreis l\u00e4uft'))
BEDINGUNG_WENN = {'Kreis heizt': 'wenn der Heizkreis l\u00e4uft'}
ORT_KLAR = {'Heizraum': ('vom Heizraum', 'in den Heizraum'), 'Heizungsraum': ('vom Heizungsraum', 'in den Heizungsraum'), 'Keller': ('vom Keller', 'in den Keller'),
            'Technikraum': ('vom Technikraum', 'in den Technikraum'), 'Garage': ('von der Garage', 'in die Garage'), 'Garagen': ('von den Garagen', 'in die Garagen'),
            'Werkstatt': ('von der Werkstatt', 'in die Werkstatt'), 'Wohnzimmer': ('vom Wohnzimmer', 'ins Wohnzimmer'), 'Bad': ('vom Bad', 'ins Bad'), 'Haus': ('vom Haus', 'ins Haus')}


def bedingung_klar(t):
    """Text einer Bedingung oder Freigabe -> wie ein Mensch ihn liest; unbekannte Texte unveraendert. Rein."""
    t = str(t or '').strip()
    if t.endswith(' Manager aus'):   # Name des frueheren Schalters
        return 'Automatik aus'
    for a, b in BEDINGUNG_KLAR:
        t = t.replace(a, b)
    return t


def bedingung_wenn(t):
    """Text einer Bedingung -> Satzteil 'wenn ...' oder 'bei ...'. Rein."""
    t = str(t or '').strip()
    return BEDINGUNG_WENN.get(t) or 'bei ' + (bedingung_klar(t) or 'einer weiteren Bedingung')


def _name(g):
    n = name_klar(_text(g.get('name')))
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
        bits.append(bedingung_wenn(_text(_d(b).get('text'))))
    if SATZ_V2:   # SATZ_V2: die Quellen des GERAET_V2 (nur mit den Feldern)
        bits += _quellen_bits(gern)
        if not immer:
            nb = _quellen_bits(_d(wo.get('noetig')))
            bits += [b for b in nb if b not in bits]
    if len(bits) == 1 and bits[0].startswith('aus dem Netz, ') and not isinstance(gern.get('ueberschuss'), dict):   # nur der Preis gibt es frei
        bits = [bits[0][len('aus dem Netz, '):]]
    f = ' oder '.join(bits) if bits else None
    ue = gern.get('ueberschuss')
    ut = None
    if isinstance(ue, dict):
        ein = [w for w in (_zahl(x) for x in _l(ue.get('ein_w'))) if w is not None]
        K, le = _l(_d(g.get('schalten')).get('kontakte')), [_zahl(x) for x in _l(_d(g.get('leistung')).get('w'))]
        if ein and ue.get('bezug_zaehlt') is True and len(K) == len(le) == len(ein) and None not in le and len({str(_d(k).get('ziel')) for k in K}) > 1:   # KONTAKT_EINZELN_V1 (treiber_geraet.py): der kleinste laeuft allein schon ab dem, was er selbst braucht
            ein[0] = max(min(le), ein[0] - (max(le) - min(le)))
        ut = 'nur mit %s ab %s' % (UEBERSCHUSS, _mit(ein[0], 'W')) if ein else 'nur mit ' + UEBERSCHUSS
    return f, immer, ut


def _quellen_bits(st):   # SATZ_V2: 'auch aus dem Akku bis 80 %', 'auch aus dem Netz bis 25 ct'
    b = []
    if st.get('akku_bis_pct') is not None:
        x = wert(st.get('akku_bis_pct'))
        b.append('aus dem Akku, solange er %s geladen ist' % ('mindestens %s %%' % zahl_text(x) if x is not None else 'ausreichend'))
    if st.get('netz_bis_ct') is not None:
        x = wert(st.get('netz_bis_ct'))
        b.append('aus dem Netz, solange der Strom h%schstens %s kostet' % (OE, '%s ct' % zahl_text(x) if x is not None else 'einen einstellbaren Preis'))
    return b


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


def _freigabe_satz(g, N):   # HEIZSTAB_FREIGABE_V1: die App gibt nur frei oder sperrt; None = anders
    if g.get('vorlage') != 'heizstab_freigabe':
        return None
    return '%s darf heizen, solange die App ihn nicht sperrt. Sie sperrt ihn, solange Auto oder W\u00e4rmepumpe den Sonnenstrom brauchen, und im Urlaub bis kurz vor der R\u00fcckkehr. Ohne Plan bleibt er freigegeben. F\u00e4llt Home Assistant aus, w\u00e4hrend er gesperrt ist, bleibt er gesperrt, bis es wieder l\u00e4uft.' % N


def _waerme_satz(g, z, werte, N):   # SATZ_V11 STROMHEIZUNG_V1: elektrische Heizungen (Block waerme); None = keine
    w = _d(g.get('waerme'))
    p = _zahl(w.get('plus_k'))
    if w.get('bauart') == 'speicher':
        s = '%s l%sdt nach Plan in den g%snstigen Stunden. Ohne Plan bleibt der Strom an' % (N, AE, UE)
        L = [x for x in _l(w.get('laden')) if isinstance(x, list) and len(x) == 2 and all(isinstance(y, str) for y in x)]
        return s + ('. Strom zum Laden kommt nur ' + ' und '.join('von %s bis %s Uhr' % (a, b) for a, b in L) if L else '') + '.'
    if w.get('bauart') != 'raum':
        return None
    if _d(g.get('schalten')).get('art') == 'thermostat':
        return '%s h%slt die am Thermostat eingestellte Temperatur. In g%snstigen Stunden stellt die Steuerung sie %s h%sher.' % (N, AE, UE, _mit(p, GRAD_C) if p else 'etwas', OE)
    t = wert(z.get('soll'), werte)
    return '%s h%slt %s im Raum. In g%snstigen Stunden heizt sie %s vor.' % (
        N, AE, _mit(t, GRAD_C) if t is not None else 'eine einstellbare Temperatur', UE, ('bis ' + _mit(t + p, GRAD_C)) if p and t is not None else 'etwas')


def _wasser_satz(g, z, werte, N):   # SATZ_V20 WARMWASSER_PLAN_V1: Warmwasser mit eigenem Speicher (Block wasser); None = keins
    w = _d(g.get('wasser'))
    e, k = _zahl(w.get('eigen_c')), _zahl(w.get('eigen_k'))
    if not w or e is None:
        return None
    h = _zahl(w.get('hoch_c')) or wert(z.get('soll'), werte)
    womit = 'mit Sonne und mit Netzstrom in den billigsten Stunden' if w.get('netz') is not False else 'nur mit Sonne'
    if _d(g.get('schalten')).get('normal') == 'an':   # Elektroboiler: gesperrt wird nur mit Temperatur
        s = '%s heizt %s' % (N, womit) + ('' if h is None else ', h%schstens bis %s' % (OE, _mit(h, GRAD_C)))
        s += '. F%sllt das Wasser auf %s, heizt er sofort. Ohne Plan bleibt er an' % (AE, _mit(e - (k if k is not None else 5.0), GRAD_C))
    elif ruhe_aus(g) and not _l(z.get('fuehler')):   # RUHE_AUSFALL_V1: ohne Temperatur gibt es hier nichts zu planen
        s = '%s heizt das Wasser so weit, wie es am Ger%st eingestellt ist' % (N, AE)
    else:
        s = '%s h%slt %s %s. Auf Vorrat heizt sie %s' % (N, AE, 'das Wasser mit der App bei' if ruhe_aus(g) else 'selbst', _mit(e, GRAD_C), womit) + ('' if h is None else ', bis %s' % _mit(h, GRAD_C))
    L = [x for x in _l(w.get('warm')) if isinstance(x, list) and len(x) == 2 and all(isinstance(y, str) for y in x)]
    if L and _zahl(w.get('warm_c')) is not None:
        s += '. Warm mit %s %s' % (_mit(w['warm_c'], GRAD_C), ' und '.join('von %s bis %s Uhr' % (a, b) for a, b in L))
    y = _d(w.get('hygiene'))
    if y:
        s += '. Gegen Legionellen sp%stestens alle %s Tage %s Minuten auf %s' % (AE, zahl_text(y.get('alle_tage')), zahl_text(y.get('halten_min')), _mit(y.get('c'), GRAD_C))
    return s + '.'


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


ELEKTROHEIZUNG = ('heizkoerper_elektrisch', 'stromheizung_raum', 'stromheizung_thermostat', 'nachtspeicher')   # ELEKTROHEIZUNG_V1: diese Vorlagen heizen einen Raum mit Strom


def ist_elektroheizung(g):
    """ELEKTROHEIZUNG_V1: ist dieses Geraet eine elektrische Raumheizung? Nach der Vorlage, nie nach dem Namen. Rein."""
    return _d(g).get('vorlage') in ELEKTROHEIZUNG


OHNE_PLANSIGNAL = ('umwaelzpumpe',)   # PUMPE_ERWARTET_V1: fuer diese Vorlagen hat der Verteiler keine Regel (vt_09 _GT_REGEL), er sagt immer 'frei'; geraete_kette.py haelt die Liste gegen ihn


def _plan_schweigt(g):
    """PUMPE_ERWARTET_V1: 'wenn der Plan es will' kommt bei diesem Geraet nie vor. Mit PV-Ueberschuss schon: dann gilt die Regel des eigenen Schalters."""
    return g.get('vorlage') in OHNE_PLANSIGNAL and not isinstance(_d(_d(g.get('woraus')).get('gern')).get('ueberschuss'), dict)


def _ohne_plan(g):
    """dasselbe Geraet ohne die Freigabe durch den Plan"""
    wo = _d(g.get('woraus'))
    return dict(g, woraus=dict(wo, gern=dict(_d(wo.get('gern')), absicht=False)))


def erwartung(g):
    """PUMPE_ERWARTET_V1 (A9, 24.12.2026): wann ein Geraet laeuft, das der Plan nicht nach Uhrzeit fuehrt, sondern die Temperatur -> ein bis zwei Saetze oder None. Im Zeitplan stand dort nur 'nach Bedarf'.
    Haengt eine Grenze an einem Regler, steht keine Zahl da: der eingestellte Wert ist hier nicht bekannt. Wirft nie."""
    try:
        z = _d(g.get('ziel'))
        if z.get('art') != 'waerme_verschieben' or g.get('vorlage') not in OHNE_PLANSIGNAL:   # wo der Plan eine Regel hat (Abwaerme-Luefter), entscheidet wirklich er jedes Viertel
            return None
        fest = lambda v: None if isinstance(v, dict) and v.get('entity') else wert(v)
        h, q, zz = _d(z.get('hoechstens')), _text(_d(z.get('quelle')).get('id')), _text(_d(z.get('ziel')).get('id'))
        hn, hg, gf = fest(h.get('noetig')), fest(h.get('gern')), fest(z.get('gefaelle_min_k'))
        f, immer, ut = _freigabe(_ohne_plan(g))
        warm, kalt = ('die warme Seite', 'die kalte Seite') if (q, zz) == ('quelle', 'ziel') else (_gruppe_name(z.get('quelle'), 'Quelle'), _gruppe_name(z.get('ziel'), 'Ziel'))   # wie die Fragen der Einrichtung
        w = 'wenn %s unter %s liegt und %s %s w%srmer ist' % (kalt, _mit(hn, GRAD_C) if hn is not None else 'der eingestellten Temperatur', warm, 'mindestens %s Grad' % zahl_text(gf) if gf is not None else 'genug', AE)
        womit = [x for x in ('mit genug ' + UEBERSCHUSS if ut else None, f) if x]
        if not immer and not womit:
            return 'L%suft so nie: Es wartet auf den Plan, der f%sr diese Ger%steart keine Zeiten vorgibt. Unter \u201eWenn n%stig, auch ohne Plan laufen\u201c l%sst es sich freigeben.' % (AE, UE, AE, OE, AE)
        bis = ' Bis %s %s.' % (_mit(hg, GRAD_C) if hg is not None else 'zur h%sheren Grenze' % OE, ' oder '.join(womit)) if womit and (hg is None or hn is None or hg > hn) else ''
        return 'L%suft, %s%s.%s' % (AE, w, '' if immer else ', ' + ' oder '.join(womit), bis)
    except Exception:   # noqa: BLE001 -- Anzeige: nie werfen
        return None


def voraus_fehlt(g):
    """VORAUS_FEHLT_V1 (26.12.2026, Echtfall zweites Haus): plant die App dieses Geraet nur nach dem Ueberschuss, obwohl sie es vorausplanen koennte? Das ist die Warmwasser-Waermepumpe von vor Paket 58: ihr
    fehlt der Block wasser (die Angaben zum Speicher). -> bool. Wirft nie."""
    g = _d(g)
    return g.get('vorlage') == 'ww_waermepumpe' and not isinstance(g.get('wasser'), dict) and _d(g.get('schalten')).get('art') not in (None, 'empfehlung')


def _waerme_verschieben(g, z, werte, N):
    q, zz = _gruppe_name(z.get('quelle'), 'Quelle'), _gruppe_name(z.get('ziel'), 'Ziel')
    g = _ohne_plan(g) if _plan_schweigt(g) else g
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
    return '%s bringt W%srme %s %s: %s %s %s.' % (N, AE, ORT_KLAR.get(q, ('von ' + q,))[0], ORT_KLAR.get(zz, ('', 'nach ' + zz))[1], ', '.join(teile), STRICH, u)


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
    if SATZ_V2 and z.get('modus') == 'start_planen':
        return _einmal_planen(g, z, werte, N)
    if SATZ_V2 and z.get('modus') == 'ueberschuss':
        return _ueberschuss(g, z, werte, N)
    if SATZ_V5 and z.get('modus') == 'fernstart':
        return _einmal_fernstart(g, z, werte, N)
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


def _uhr(v, werte):   # SATZ_V2: 'HH:MM' (Text, Verweis auf ein input_datetime oder ISO) -> 'HH:MM' oder None
    x = v
    if _ist_verweis(v):
        r = _aus_werten(v, werte)
        x = r if isinstance(r, str) and r.strip() not in UNLESBAR else v.get('vorgabe')
    x = _text(x)
    if not x:
        return None
    if 'T' in x:
        x = x.split('T', 1)[1]
    p = x.split(':')
    return '%s:%s' % (p[0][-2:].zfill(2), p[1][:2]) if len(p) >= 2 and p[0][-2:].isdigit() and p[1][:2].isdigit() else None


def _fertig_bis(z, werte):   # FRIST_SATZ_V1: ', fertig bis 12:00 Uhr'; mit Regeln je Tageszeit nennt der Satz sie: es gilt nicht die eine feste Uhrzeit
    R = z.get('fertig_regeln') if isinstance(z.get('fertig_regeln'), list) else []
    L = sorted((_uhr(_d(r).get('ab'), None) or '', _uhr(_d(r).get('bis'), None) or '') for r in R)
    if L and all(a and b for a, b in L):
        B = sorted({b for _a, b in L})
        if len(B) > 1 and (len(L) > 2 or all(b == L[(i + 1) % len(L)][0] for i, (_a, b) in enumerate(L))):   # FRIST_KURZ_V1: schliessen die Regeln aneinander an, gilt immer die naechste ihrer Uhrzeiten
            luecke = any(b != L[(i + 1) % len(L)][0] for i, (_a, b) in enumerate(L))
            return ', fertig bis %s oder %s Uhr (%s)' % (', '.join(B[:-1]), B[-1], 'je nachdem, wann es startbereit ist' if luecke else 'was zuerst kommt')
        return ', fertig ' + ', '.join('bis %s Uhr (startbereit ab %s Uhr)' % (b, a) for a, b in L)
    fb = _uhr(z.get('fertig_bis'), werte)
    return ', fertig bis %s Uhr' % fb if fb else ''


def _start_zeiten(z):   # START_ZEITEN_V1: ' Die Steuerung startet es nur 07:00 bis 21:00 Uhr.'
    S = z.get('start_zeiten') if isinstance(z.get('start_zeiten'), list) else []
    return ' Die Steuerung startet es nur %s Uhr.' % ' und '.join('%s bis %s' % (p[0], p[1]) for p in S) if S else ''


def _einmal_planen(g, z, werte, N):   # SATZ_V2: modus start_planen (E3)
    k = wert(z.get('kwh'), werte)
    s = '%s: nach der Anmeldung h%slt die Steuerung den Stecker aus und schaltet zur g%snstigsten Zeit ein' % (N, AE, UE) + _fertig_bis(z, werte)
    if k is not None:
        s += ' (etwa %s)' % _mit(k, 'kWh')
    if SATZ_V5 and z.get('start_erkennen') is True:
        return s + '. Von Hand gestartet: die Steuerung schaltet den Stecker kurz aus und zur g%snstigsten Zeit wieder ein.' % UE + _start_zeiten(z)
    return s + '. Ohne Anmeldung bleibt der Stecker an.' + _start_zeiten(z)


def _einmal_fernstart(g, z, werte, N):   # SATZ_V5 HAUSHALT_START_V1: modus fernstart
    k = wert(z.get('kwh'), werte)
    s = '%s: Programm w%shlen und Fernstart am Ger%st einschalten %s die Steuerung startet es zur g%snstigsten Zeit' % (N, AE, AE, STRICH, UE) + _fertig_bis(z, werte)
    if k is not None:
        s += ' (etwa %s)' % _mit(k, 'kWh')
    return s + '.' + _start_zeiten(z)


def _anmeldung_satz(g, anmeldung):   # SATZ_V2: die laufende Anmeldung als eigener Satz
    if not (SATZ_V2 and isinstance(anmeldung, dict)) or _d(g.get('ziel')).get('modus') not in (('start_planen', 'fernstart') if SATZ_V5 else ('start_planen',)):
        return None
    fb = _uhr(anmeldung.get('fertig_bis'), None) or _uhr(anmeldung.get('frist'), None) or (None if _d(g.get('ziel')).get('fertig_regeln') else _uhr(_d(g.get('ziel')).get('fertig_bis'), None))
    return 'Angemeldet%s.' % ((', fertig bis %s Uhr' % fb) if fb else '')


def _ueberschuss(g, z, werte, N):
    f, immer, ut = _freigabe(g)
    return '%s l%suft%s.' % (N, AE, _wann(f, immer, ut))


def _frist(g, z, werte, N):   # FRIST_V1 (19.12.2026): Aufgabe mit Frist
    n = wert(z.get('alle_tage'), werte)
    d = wert(z.get('dauer_min'), werte)
    k = wert(z.get('kwh'), werte)
    fb = _uhr(z.get('fertig_bis'), werte)
    s = '%s l%suft sp%stestens alle %s Tage einmal' % (N, AE, AE, zahl_text(n) if n is not None else EINSTELLBAR)
    if d is not None:
        s += ' %s' % (_mit(d / 60.0, 'Stunden') if d >= 60 else _mit(d, 'Minuten'))
    if k is not None:
        s += ' (etwa %s)' % _mit(k, 'kWh')
    ft = wert(z.get('frueh_tage'), werte)
    if ft is not None:   # mehr als die Spanne gilt als die Spanne (der Plan nimmt das kleinere)
        s += ', fr%shestens nach %s Tagen' % (UE, zahl_text(min(ft, n) if n is not None else ft))
    s += '. Die Steuerung legt den Lauf auf die sonnigsten Stunden der n%schsten Tage' % AE
    if fb:
        s += ', am f%slligen Tag bis %s Uhr' % (AE, fb)
    ec = wert(z.get('erledigt_c'), werte)
    if z.get('fuehler') and ec is not None:
        hm = wert(z.get('halten_min'), werte)   # LEGIO_NACHWEIS_V1
        s += '. Zeigt der F%shler %s%s, z%shlt das auch ohne Lauf als erledigt' % (UE, _mit(hm, 'Minuten') + ' lang ' if hm else '', _mit(ec, GRAD_C), AE)
    return s + '.'


_AKKU_WORT = (('halten', 'Ladung halten'), ('entladen_grenze', 'Entladen begrenzen'), ('nicht_laden', 'nicht laden'),
              ('laden_grenze', 'Laden begrenzen'), ('netzladen', 'aus dem Netz laden'))


def _absicht(g, z, werte, N):
    """SATZ_V6 AKKU_HA_V1: der Hausakku folgt dem Plan mit den Griffen, die er hat. SATZ_V7 WP_HA_V1: die Waermepumpe ueber Griffe (schalten art wp)."""
    G = _d(_d(g.get('schalten')).get('griffe'))
    if _d(g.get('schalten')).get('art') == 'wp':   # SATZ_V7 WP_HA_V1
        return ('%s wird bei PV-\u00dcberschuss nach Plan angehoben%s%s; sonst gelten ihre eigenen Einstellungen.'
                % (N, ', ihre Leistung folgt der Sonne' + (',' if _l(G.get('sperren')) else '') if _l(G.get('leistung')) else '',   # WP_LEISTUNG_V1
                   ' und gesperrt, wenn sie keinen Netzstrom nehmen soll' if _l(G.get('sperren')) else ''))
    w = [t for k, t in _AKKU_WORT if _l(G.get(k))]
    if not w:
        return '%s folgt dem Plan, soweit seine Einstellungen in Home Assistant es erlauben; sonst gilt der Grundwert.' % N
    return '%s folgt dem Plan: %s, wenn es sich lohnt; sonst gilt der Grundwert.' % (N, ', '.join(w[:-1]) + (' oder ' if len(w) > 1 else '') + w[-1])


ZIEL_ART = {'temperatur_halten': _temperatur_halten, 'waerme_verschieben': _waerme_verschieben, 'sollwert': _sollwert,
            'speicher': _speicher, 'einmal': _einmal, 'ueberschuss': _ueberschuss, 'frist': _frist, 'absicht': _absicht}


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
    if g.get('vorlage') == 'heizstab_freigabe':   # er laeuft nicht am Stueck, das regelt der Wechselrichter
        ml = wert(sz.get('min_lauf_min'), werte); t = ['nach dem Freigeben bleibt er mindestens %s frei' % _mit(ml, 'Minuten')] if ml else []   # die Pause haelt hier nie auf (treiber_geraet.py TAKT_NORMAL_AN_V1)
    elif pa:
        t.append(('danach mindestens %s Pause' if t else 'zwischen zwei L' + AE + 'ufen mindestens %s Pause') % _mit(pa, 'Minuten'))
    st = wert(sz.get('starts_tag'), werte)
    if st:
        t.append('h' + OE + 'chstens %s Starts am Tag' % zahl_text(st))
    zf = [x for x in _l(sz.get('zeitfenster')) if isinstance(x, list) and len(x) == 2 and all(isinstance(y, str) for y in x)]
    dr = wert(_d(g.get('woraus')).get('draussen_unter_c'), werte)
    if dr is not None:   # DRAUSSEN_V1
        t.append('heizt nur, wenn es drau' + SZ + 'en im Tagesmittel k' + AE + 'lter ist als %s' % _mit(dr, GRAD_C))
    if zf:
        t.append('nur ' + ' und '.join('von %s bis %s Uhr' % (a, b) for a, b in zf))
    bud = _d(g.get('woraus')).get('budget')
    if isinstance(bud, dict):
        mx, mv = wert(bud.get('max_kwh'), werte), wert(bud.get('max_kwh_vorladen'), werte)
        s = 'h' + OE + 'chstens %s am Tag' % (_mit(mx, 'kWh') if mx is not None else 'eine einstellbare Menge')
        if 'max_kwh_vorladen' in bud and mv != mx:
            s += ' (beim Vorladen %s)' % _mit(mv, 'kWh')
        t.append(s)
    elif z.get('budget_kwh_tag') is not None and 'speicher' not in z:   # leer = ohne Grenze; den Ladeschalter eines Speichers fuehrt der Plan, dort gilt keine Tagesmenge
        bk = wert(z['budget_kwh_tag'], werte)
        t.append('h' + OE + 'chstens %s am Tag' % (_mit(bk, 'kWh') if bk is not None else 'eine einstellbare Menge'))
    if z.get('art') == 'speicher':
        w = _d(z.get('w'))
        sb = []
        if 'stop_netzbezug' in w:
            sn = wert(w['stop_netzbezug'], werte)
            sb.append(('mehr als %s aus dem Netz' % _mit(sn, 'W')) if sn is not None else 'einstellbarem Netzbezug')
        if 'akku_reserve' in w:
            ar = wert(w['akku_reserve'], werte)
            sb.append('Akku unter der Untergrenze (mindestens %s)' % _mit(ar, '%'))
        if sb:
            t.append('Schluss bei ' + ' oder '.join(sb))
    if not t:
        return None
    s = ', '.join(t)
    return s[:1].upper() + s[1:] + '.'


def _nie(g, nur_zeit=False):
    """-> 'Nie bei: A, B.' (Freigabe-Schalter und Sperren mit ihrem Text) oder None. nur_zeit: dort laeuft das Geraet dann wie ohne Steuerung."""
    sz = _d(g.get('schutz'))
    t = []
    if isinstance(sz.get('freigabe'), dict):
        t.append(bedingung_klar(_text(sz['freigabe'].get('text'))) or 'Freigabe aus')
    for s in _l(sz.get('sperren')):
        x = bedingung_klar(_text(_d(s).get('text'))) or 'gesperrt'
        if x not in t:
            t.append(x)
    return (('Die Steuerung mischt sich nicht ein bei: %s.' if nur_zeit else 'Nie bei: %s.') % ', '.join(t)) if t else None


AUS_WORTE = ('off', 'aus', 'standby', 'stand-by', 'stand by', 'disabled', 'deaktiviert')


def ruhe_aus(g, sch=None):
    """RUHE_AUS_V1: heizt diese Warmwasser-Waermepumpe in ihrer gewohnten Betriebsart gar nicht? sch: der Block schalten, falls g ihn nicht mehr traegt (Treiber). Rein."""
    s = _d(sch if sch is not None else _d(g).get('schalten'))
    return _d(g).get('vorlage') == 'ww_waermepumpe' and s.get('art') == 'betriebsart' and str(s.get('normal') or '').strip().lower() in AUS_WORTE


def ruhe_grenzen(w, soll, h):
    """RUHE_AUS_V1: -> (so kalt darf es werden, bis hierhin heizt die App dann) | (None, None). w: der Block wasser oder None; soll, h: Wunschtemperatur und Abstand des Geraets. Eine Regel fuer Treiber und Satz."""
    e, k = _zahl(_d(w).get('eigen_c')), _zahl(_d(w).get('eigen_k'))
    if e is not None:
        return e - (k if k is not None else 5.0), e
    s, h = _zahl(soll), _zahl(h)
    return (None, None) if s is None else (s - max(1.0, min(10.0, 5.0 if h is None else h)), s)


def _ruhe_satz(g, werte):
    if not ruhe_aus(g):
        return ''
    z = _d(g.get('ziel')); u = ruhe_grenzen(g.get('wasser'), wert(z.get('soll'), werte), wert(z.get('hysterese_k'), werte))[0]
    S = _l(_d(g.get('schalten')).get('stufen')); an = _text(_d(S[0] if S else None).get('wert')) or 'Laden'; n = _text(_d(g.get('schalten')).get('normal'))
    if u is None or not _l(z.get('fuehler')):   # so rechnet es der Treiber: ohne Temperatur bleibt die erste Stufe an
        s = 'In \u201e%s\u201c heizt sie nicht. Ohne Temperatur-F%shler im Speicher l%ssst die App sie darum immer auf \u201e%s\u201c; mit einem F%shler plant sie voraus.' % (n, UE, AE, an, UE)
    else:
        s = 'In \u201e%s\u201c heizt sie nicht. Unter %s heizt darum die App, auch ohne Sonne.' % (n, _mit(u, GRAD_C))
    return s + ' F%sllt die App aus, stellt Home Assistant sie auf \u201e%s\u201c; dann heizt sie bis zu der Temperatur, die am Ger%st eingestellt ist. Ohne Automatik bleibt sie auf \u201e%s\u201c.' % (AE, an, AE, n)   # RUHE_AUSFALL_V1


def _betriebsart_satz(g):   # BETRIEBSART_V1 (SATZ_V4): welche Betriebsart gilt wann
    sch = _d(g.get('schalten'))
    if sch.get('art') != 'betriebsart':
        return ''
    S = [_text(_d(x).get('wert')) for x in _l(sch.get('stufen')) if _text(_d(x).get('wert'))]
    n = _text(sch.get('normal'))
    if not S or not n:
        return ''
    st = ('\u201e%s\u201c' % S[0]) if len(S) == 1 else ', bei mehr \u00dcberschuss '.join('\u201e%s\u201c' % x for x in S)
    return 'Daf%sr stellt die Steuerung die Betriebsart auf %s; sonst gilt \u201e%s\u201c.' % (UE, st, n)


def _leistung_satz(g):   # LEISTUNG_V1 (SATZ_V8): die Leistung folgt dem Ueberschuss
    if _d(g.get('schalten')).get('art') != 'leistung':
        return ''
    w = _zahl(_d(g.get('leistung')).get('w'))
    return 'Die Leistung folgt dem %s%s.' % (UEBERSCHUSS, ', h%schstens %s' % (OE, _mit(w, 'W')) if w is not None and w > 0 else '')


def satz(geraet, werte=None, anmeldung=None):
    """GERAET_SATZ_V1/SATZ_V2: Block geraet (+ werte {entity: state}, + anmeldung {seit, fertig_bis} des Motors) -> ein bis vier kurze Saetze.
    Wirft nie."""
    g = geraet if isinstance(geraet, dict) else {}
    N = _name(g)
    try:
        z = _d(g.get('ziel'))
        fn = ZIEL_ART.get(z.get('art'))
        if fn is None:
            return RUECKFALL % N
        nur_zeit = z.get('modus') in ('start_planen', 'fernstart')   # GEPLANT_FRAGEN_V1
        grenzen = [None, _nie(g, True)] if nur_zeit else [] if _d(g.get('schalten')).get('art') == 'empfehlung' else [_grenzen(g, werte), _nie(g)]
        teile = [_freigabe_satz(g, N) or _waerme_satz(g, z, werte, N) or _wasser_satz(g, z, werte, N) or fn(g, z, werte, N), _betriebsart_satz(g), _ruhe_satz(g, werte), _leistung_satz(g)] + grenzen + [_anmeldung_satz(g, anmeldung)]
        return ' '.join(x for x in teile if x)
    except Exception:   # noqa: BLE001 -- Anzeige: nie werfen
        return RUECKFALL % N


# ---- GRUND_KLARTEXT_V1 (E7): der Grund des Treibers als Klartext aus EINER Tabelle ------------------------------------------------------
GRUND_SONST = 'Genauer Grund nicht bekannt'
L_, F_ = 'l' + AE + 'uft', 'f' + UE + 'r'
WP_ = 'W' + AE + 'rmepumpe'
GRUND_N = r'(-?[\d.]+|None)'
GRUND_HM = r'(\d\d:\d\d)'
STOPP_NACH = r'(?: -- unterbricht Folge \w+)?'


def _gz(x):
    """Zahl im Grund ('12.5', '-100.0') -> deutsch ('12,5', '-100'); anderes unveraendert."""
    v = _zahl(x)
    return zahl_text(v) if v is not None else bedingung_klar(x)


# (Muster eines Teils (ganz), Text) -- Text mit {1}.. fuer die Gruppen (Zahlen deutsch), '' = der Teil wird nicht gezeigt (nur Auskunft)
GRUENDE = [
    # -- jede Regel (Schalter)
    (r'laeuft \(gern, Stufe (\d+)\)', L_ + ' nach Plan (Stufe {1})'),
    (r'laeuft \(noetig, Stufe (\d+)\)', L_ + ', weil es n' + OE + 'tig ist (Stufe {1})'),
    # -- Heizen mit Strom (STROMHEIZUNG_V1)
    (r'Speicherheizung laedt nach Plan', 'l' + AE + 'dt nach Plan'),
    (r'Speicherheizung bleibt an', 'bleibt an'),
    (r'darf heizen, der Wechselrichter regelt', 'darf heizen, der Wechselrichter regelt'),   # HEIZSTAB_FREIGABE_V1
    (r'laedt nach Plan', 'l' + AE + 'dt nach Plan'),   # WARMWASSER_PLAN_V1, vier Zeilen
    (r'bleibt an', 'bleibt an'),
    (r'heizt gegen Legionellen bis ' + GRUND_N + ' Grad', 'heizt gegen Legionellen bis {1} ' + GRAD_C),
    (r'Wasser ' + GRUND_N + r' Grad -- heizt bis ' + GRUND_N + ' Grad', 'das Wasser hat nur noch {1} ' + GRAD_C + ' ' + STRICH + ' heizt bis {2} ' + GRAD_C),
    (r'Fuehler liefert keine Temperatur -- wartet', 'bleibt aus: der F' + UE + 'hler meldet gerade keine Temperatur, nach zehn Minuten heizt sie trotzdem'),
    (r'Fuehler liefert keine Temperatur -- bleibt an', 'bleibt an: der F' + UE + 'hler meldet keine Temperatur'),
    (r'Fuehler liefert keine Temperatur -- heizt nicht hoeher', 'heizt nicht h\u00f6her: der F' + UE + 'hler meldet keine Temperatur'),
    (r'heizt auf ' + GRUND_N + ' Grad', 'heizt auf {1} ' + GRAD_C),
    (r'heizt auf ' + GRUND_N + r' Grad \(Urlaub\)', 'Urlaub: heizt nur bis {1} ' + GRAD_C),   # URLAUB_ALLE_V1
    (r'Urlaub: Soll-Temperatur auf ' + GRUND_N + ' Grad gesenkt', 'Urlaub: eingestellte Temperatur auf {1} ' + GRAD_C + ' gesenkt'),
    (r'heizt vor auf ' + GRUND_N + ' Grad', 'g' + UE + 'nstige Stunde ' + STRICH + ' heizt vor auf {1} ' + GRAD_C),
    (r'Raumfuehler liefert keine Temperatur -- heizt nicht', 'heizt nicht: der F' + UE + 'hler im Raum meldet keine Temperatur'),
    (r'Soll-Temperatur angehoben: ' + GRUND_N + r' \+ ' + GRUND_N + ' Grad', 'g' + UE + 'nstige Stunde ' + STRICH + ' heizt vor, eingestellt {1} ' + GRAD_C + ' plus {2} ' + GRAD_C),
    (r'eigene Soll-Temperatur', 'es gilt die am Thermostat eingestellte Temperatur'),
    (r'keine frische Absicht -- eigene Soll-Temperatur', 'kein aktueller Plan ' + STRICH + ' es gilt die am Thermostat eingestellte Temperatur'),
    (r'Thermostat ist aus -- die App stellt nichts', 'das Thermostat ist aus ' + STRICH + ' die Steuerung l' + AE + 'sst es in Ruhe'),
    (r'Thermostat heizt gerade nicht -- eigene Soll-Temperatur', 'das Thermostat heizt gerade nicht ' + STRICH + ' die Steuerung wartet'),
    (r'steht auf aus, das war nicht die App -- die App schaltet nicht wieder ein', 'steht auf aus, das war nicht die App ' + STRICH + ' sie schaltet nicht wieder ein'),   # GERAET_AUS_V1
    (r'Soll-Temperatur von Hand verstellt -- die App wartet', 'von Hand verstellt ' + STRICH + ' die Steuerung wartet'),
    (r'Soll-Temperatur verstellt, waehrend die App aus war -- die App wartet', 'umgestellt, w' + AE + 'hrend die Steuerung aus war ' + STRICH + ' die Steuerung wartet'),   # RUECKKEHR_V1
    (r'Anheben (?:wartet|nicht mehr stellbar.*) -- eigene Soll-Temperatur', 'Vorheizen geht gerade nicht ' + STRICH + ' es gilt die am Thermostat eingestellte Temperatur'),
    # -- stufenlose Leistung und eigener Verbrauch (LEISTUNG_V1, BEZUG_V1)
    (r'laeuft \(gern, (\d+) W\)', L_ + ' mit {1} W'),
    (r'laeuft \(noetig, (\d+) W\)', L_ + ', weil es n' + OE + 'tig ist, mit {1} W'),
    (r'Leistung (\d+) W', 'jetzt {1} W'),
    (r'Leistung (\d+) W von Hand -- das Geraet ruht', 'von Hand auf {1} W gestellt ' + STRICH + ' die Steuerung wartet'),
    (r'aus: Netzleistung unlesbar', 'Aus: die Netzleistung ist nicht lesbar'),
    (r'aus: Netzleistung aelter als (\d+) min', 'aus: die Netzleistung ist ' + AE + 'lter als {1} Minuten'),
    (r'aus: Entladung des Hausakkus unlesbar', 'Aus: die Leistung des Hausakkus ist nicht lesbar'),
    (r'aus: Entladung von (.+) unlesbar', 'Aus: die Leistung von {1} ist nicht lesbar'),
    (r'aus: Entladeleistung von (.+) fehlt in der Einrichtung', 'Aus: f' + UE + 'r {1} fehlt in der Einrichtung die Entladeleistung'),
    (r'aus: Einheit von \S+ fehlt', 'Aus: die Leistung hat in Home Assistant gerade keine Einheit (W, kW oder %)'),
    (r'wartet auf Sonne \(Ueberschuss None W\)', 'wartet auf ' + UEBERSCHUSS),
    (r'wartet auf Sonne \(Ueberschuss ' + GRUND_N + r' W\)', 'wartet auf ' + UEBERSCHUSS + ' (jetzt {1} W)'),
    (r'Plan: aus \(drau' + SZ + r'en im Mittel (-?[\d,]+) ' + GRAD_C + r', geheizt wird unter (-?[\d,]+) ' + GRAD_C + r'\)', 'bleibt aus: drau' + SZ + 'en im Mittel {1} ' + GRAD_C + ', geheizt wird unter {2} ' + GRAD_C),   # DRAUSSEN_V1, vor der allgemeinen Zeile
    (r'Plan: aus(?: \(.*\))?', 'der Plan braucht es gerade nicht'),
    (r'keine Freigabe der Stufe gern', 'der Plan braucht es gerade nicht'),
    (r'keine frische Absicht -- Aussentemperatur unbekannt', 'kein aktueller Plan ' + STRICH + ' heizt nicht, weil die Au' + SZ + 'entemperatur fehlt'),   # DRAUSSEN_V1
    (r'keine frische Absicht -- Normalzustand', 'kein aktueller Plan ' + STRICH + ' Grundzustand'),
    (r'warm genug oder ohne Temperatur-Bezug', 'warm genug'),
    (r'kein Bedarf: Ziel ' + GRUND_N + r' \(.*\)', 'kein Bedarf (Ziel {1} ' + GRAD_C + ')'),
    (r'Gefaelle ' + GRUND_N + r' K unter ' + GRUND_N + r' K', 'zu wenig Temperaturunterschied ({1} statt mindestens {2} Grad)'),
    (r'Tagesbudget erschoepft \(' + GRUND_N + '/' + GRUND_N + r' kWh\)', 'Tagesmenge erreicht ({1} von {2} kWh)'),
    (r'ausserhalb der Zeitfenster', 'au' + SZ + 'erhalb der erlaubten Zeit'),
    (r'aus von Hand: (.+) -- eigene Soll-Temperatur', 'Steuerung von Hand aus ({1}) ' + STRICH + ' es gilt die eigene Soll-Temperatur'),   # THERMOSTAT_SPERRE_V1
    (r'gesperrt: (.+) -- eigene Soll-Temperatur', 'gesperrt ({1}) ' + STRICH + ' es gilt die eigene Soll-Temperatur'),
    (r'Sperrschalter nicht lesbar: .*', 'der Sperrschalter ist nicht lesbar ' + STRICH + ' es gilt die eigene Soll-Temperatur'),
    (r'Sperre unlesbar .*', 'eine Sperre ist nicht lesbar ' + STRICH + ' es gilt die eigene Soll-Temperatur'),
    (r'aus von Hand: (.+) -- Normalzustand \(an\)', 'Steuerung von Hand aus ({1}) ' + STRICH + ' das Ger' + AE + 't bleibt an'),
    (r'aus von Hand: (.+)', 'Steuerung von Hand aus ({1})'),
    (r'gesperrt: (.+) -- startet erst wieder in den erlaubten Zeiten', 'gesperrt ({1}) ' + STRICH + ' startet erst wieder in den erlaubten Zeiten'),   # START_ZEITEN_V1
    (r'gesperrt: (.+) -- Normalzustand \(an\)', 'gesperrt ({1}) ' + STRICH + ' das Ger' + AE + 't bleibt an'),
    (r'gesperrt: (.+)', 'gesperrt ({1})'),
    (r'\w+ unlesbar', 'ein Temperaturf' + UE + 'hler ist nicht lesbar'),
    (r'FEHLER: Geraet nicht lesbar.*', 'das Ger' + AE + 't antwortet nicht ' + STRICH + ' die App kann gerade nichts stellen'),   # NICHTS_GESTELLT_V1: wo nichts geschrieben wurde, weiss die App nicht, wie es steht
    (r'FEHLER: Schreiben: .*', 'der Befehl kam nicht an ' + STRICH + ' die App versucht es wieder'),
    (r'FEHLER: .* -- (?:nichts geschrieben|stellt nichts)', 'Fehler ' + STRICH + ' die App stellt gerade nichts'),
    (r'FEHLER: .*', 'Fehler in der Regel ' + STRICH + ' das Ger' + AE + 't steht im Grundzustand'),
    (r'Regel: .* -- keine Entscheidung', 'Fehler in der Regel ' + STRICH + ' keine Entscheidung'),
    (r'Herzschlag: Ablauf vorbei.*', 'Steuerung war unterbrochen ' + STRICH + ' zur' + UE + 'ck im Grundzustand'),
    (r'die Zeile ab .* hat der Ablauf schon beendet.*', 'Steuerung war unterbrochen ' + STRICH + ' wartet auf den n' + AE + 'chsten Plan'),
    (r'Motor .* -- nur der Normalzustand', 'Steuerung angehalten ' + STRICH + ' nur der Grundzustand'),
    # -- Teile hinter dem Grund (je Kontakt)
    (r'\w+: Hand ruht', 'von Hand gestellt'),
    (r'von Hand ausgeschaltet -- die App wartet', 'von Hand ausgeschaltet ' + STRICH + ' die Steuerung wartet'),
    (r'Plan abgelehnt -- die App stellt nichts', 'Fehler ' + STRICH + ' die App kann den Plan hier nicht ausf' + UE + 'hren'),
    (r'\w+: unlesbar', 'ein Schalter ist nicht lesbar'),
    (r'\w+: Mindestlauf bis ' + GRUND_HM, L_ + ' mindestens bis {1} Uhr'),
    (r'\w+: Mindestpause bis ' + GRUND_HM, 'Pause bis {1} Uhr'),
    (r'\w+: \d+ Starts heute', 'genug Starts ' + F_ + ' heute'),
    # -- Probe (Selbsttest des Geraets)
    (r'Probe: Stufe (\d+) trotz Sperre \((.+)\)', 'Test ' + L_ + ' (Stufe {1}) trotz Sperre ({2})'),
    (r'Probe: Stufe (\d+)', 'Test ' + L_ + ' (Stufe {1})'),
    (r'Probe: Basis ' + GRUND_N + r' [+-]?' + GRUND_N + r' -> ' + GRUND_N, 'Test ' + L_ + ' (Wert {3})'),
    (r'Probe: Start ohne Startbedingung.*', 'Test: die ' + WP_ + ' startet'),
    (r'Probe vorbei: Folge aus.*', 'Test vorbei: die ' + WP_ + ' wird ausgeschaltet'),
    (r'Probe vorbei: Mindestlauf bis ' + GRUND_HM, 'Test vorbei: ' + L_ + ' noch bis {1} Uhr (Mindestlaufzeit)'),
    (r'Probe wartet -- Hand: .*', 'Test wartet: von Hand gestellt'),
    (r'Probe wartet -- Pause bis ' + GRUND_HM, 'Test wartet: Pause bis {1} Uhr'),   # KLARTEXT_PROBE_V1 (TREIBER_GERAET_V6 PROBE_PAUSE_V1)
    # -- Zahl mit Grundwert (Heizkurve)
    (r'an der Basis ' + GRUND_N + r'(?: \(ohne frische Absicht\))?', 'Grundwert {1}'),
    (r'zurueck auf die Basis ' + GRUND_N + r'.*', 'zur' + UE + 'ck auf den Grundwert {1}'),
    (r'Anhebung: Basis ' + GRUND_N + r' \+ ' + GRUND_N, 'angehoben: Grundwert {1} plus {2}'),
    (r'Urlaub mit Anhebung: Basis ' + GRUND_N + r' \+ ' + GRUND_N, 'Urlaub, angehoben: Grundwert {1} plus {2}'),
    (r'Urlaub: abgesenkt auf ' + GRUND_N, 'Urlaub: abgesenkt auf {1}'),
    (r'Basis automatisch: ' + GRUND_N + r' -> ' + GRUND_N, 'Grundwert folgt dem Plan: {1} ' + '\u2192' + ' {2}'),
    (r'Hand: .* -- Pause bis zum Normalzustand', 'von Hand verstellt ' + STRICH + ' Pause bis zum Grundzustand'),
    (r'Hand vorbei: .*', 'von Hand verstellt ' + STRICH + ' der Wert bleibt'),
    # -- Waermepumpe
    (r'Ruhe \(Start \w+, Stopp \w+, Freigabe \w+\)', 'die ' + WP_ + ' ruht'),
    (r'WP laeuft \(Start \w+, Stopp \w+, Freigabe \w+\)', 'die ' + WP_ + ' ' + L_),
    (r'Start: Startbedingung seit .*', 'die ' + WP_ + ' startet'),
    (r'(?:Start|Heartbeat A) faellig, aber .* -- nur harmlos', 'f' + AE + 'llig, aber die Steuerung ist angehalten'),
    (r'Heartbeat A: .*', 'die ' + WP_ + ' ' + L_ + ' ' + STRICH + ' Einstellungen werden gehalten'),
    (r'Heartbeat B: .*', 'die ' + WP_ + ' ruht ' + STRICH + ' Einstellungen werden gehalten'),
    (r'Heartbeat C: .*', 'die ' + WP_ + ' wird ausgeschaltet (nachgeholt)'),
    (r'Heartbeat: Totmann nachladen.*', 'die ' + WP_ + ' ' + L_),
    (r'Heartbeat: nichts zu tun', 'die ' + WP_ + ': nichts zu tun'),
    (r'ISG-Pruefung: .*', 'die ' + WP_ + ': Einstellungen werden nachgestellt'),
    (r'Folge \w+ laeuft \(Schritt (\d+)\)', 'die ' + WP_ + ' schaltet (Schritt {1})'),
    (r'Stopp hart: Puffer .*' + STOPP_NACH, 'die ' + WP_ + ' geht aus: Puffer voll'),
    (r'Stopp hart: Akku .*' + STOPP_NACH, 'die ' + WP_ + ' geht aus: Akku an der Untergrenze'),
    (r'Stopp weich: .*' + STOPP_NACH, 'die ' + WP_ + ' geht aus: kein eigener Strom mehr'),
    (r'Stopp satt: .*' + STOPP_NACH, 'die ' + WP_ + ' geht aus: Puffer warm genug'),
    (r'Zweig C sofort: .*', 'die ' + WP_ + ' geht aus: Steuerung von Hand aus'),
    (r'Folge \w+ verworfen .*', ''),
    (r'Folge ein \(begonnen .*\) aelter als .*', ''),
    (r'satt nicht erfuellt .*', ''),
    (r'Akku reicht nicht fuer den Mindestlauf.*', 'der Akku reicht nicht ' + F_ + ' die Mindestlaufzeit'),
    (r'Akku-Kapazitaet unlesbar', 'die Gr' + OE + SZ + 'e des Akkus ist nicht lesbar'),
    (r'Akku unter der Reserve', 'Akku unter der Untergrenze'),
    (r'Akku-Ladestand unlesbar', 'Akku-Ladestand nicht lesbar'),
    # -- Haushaltsgeraet start_planen (EINMAL_V1)
    (r'keine Anmeldung -- Normalzustand \(an\)', 'nicht angemeldet ' + STRICH + ' Stecker an'),
    (r'wartet auf den Start ' + GRUND_HM, 'wartet auf den Start um {1} Uhr'),
    (r'wartet auf den Start', 'wartet auf den Start'),
    (r'bis ' + GRUND_HM + ' nicht mehr zu schaffen -- wartet auf die naechste Frist', 'bis {1} Uhr nicht mehr zu schaffen ' + STRICH + ' nimmt gleich die n' + AE + 'chste Frist'),   # FRIST_LUECKE_V1
    (r'wartet auf den Plan', 'angemeldet ' + STRICH + ' die Startzeit wird gerechnet'),
    (r'Plan ohne Startzeit -- Normalzustand \(an\)', 'keine Startzeit im Plan ' + STRICH + ' Stecker an'),
    (r'kein frischer Plan -- Normalzustand \(an\)', 'kein aktueller Plan ' + STRICH + ' Stecker an'),
    (r'Start nach Plan', 'startet jetzt (g' + UE + 'nstigste Zeit)'),
    (r'Frist: Start spaetestens ' + GRUND_HM + ' fuer fertig bis ' + GRUND_HM, 'startet jetzt, damit es bis {2} Uhr fertig ist'),
    (r'Frist: Start sofort', 'startet jetzt'),   # GRUND_SOFORT_V1
    (r'laeuft seit ' + GRUND_HM + r' \(von Hand gestartet\)', L_ + ' seit {1} Uhr (von Hand gestartet)'),
    (r'laeuft seit ' + GRUND_HM, L_ + ' seit {1} Uhr'),
    (r'fertig(?:: .*)? -- Normalzustand \(an\)', 'fertig ' + STRICH + ' Stecker an'),
    (r'Leistung unlesbar -- fertig nicht erkennbar', 'Leistung nicht lesbar ' + STRICH + ' das Ende ist nicht erkennbar'),
    # -- Haushaltsgeraet fernstart / Start erkennen (HAUSHALT_START_V1, TREIBER_GERAET_V8)
    (r'keine Anmeldung -- Normalzustand', 'nicht angemeldet'),
    (r'Empfehlung: beste Startzeit ((?:morgen |am \d\d\.\d\d\. )?\d\d:\d\d), fertig bis ((?:morgen |am \d\d\.\d\d\. )?\d\d:\d\d)', 'beste Startzeit {1} Uhr, fertig bis {2} Uhr ' + STRICH + ' du startest selbst'),   # EMPFEHLUNG_PLAN_V1
    (r'Empfehlung: jetzt starten, fertig bis ((?:morgen |am \d\d\.\d\d\. )?\d\d:\d\d)', 'am besten jetzt starten, fertig bis {1} Uhr ' + STRICH + ' du startest selbst'),
    (r'Empfehlung: keine Startzeit, Angaben zum Geraet nicht lesbar', 'keine Startzeit: bitte Energie, Dauer und ' + '\u201e' + 'fertig bis' + '\u201c' + ' in der Einrichtung pr' + UE + 'fen'),
    (r'Empfehlung: beste Startzeit ' + GRUND_HM, 'beste Startzeit {1} Uhr ' + STRICH + ' du startest selbst'),
    (r'Empfehlung: noch keine Startzeit im Plan', 'gerade keine Startzeit ' + STRICH + ' sie kommt mit dem n' + AE + 'chsten Plan'),
    (r'keine Anmeldung -- laeuft ohne Steuerung \(Normalzustand(?: \(an\))?\)', L_ + ' ohne Steuerung'),
    (r'Leistung unlesbar, Start nicht erkennbar', 'Leistung nicht lesbar ' + STRICH + ' Start nicht erkennbar'),
    (r'Schwelle fuer den Start unlesbar, Start nicht erkennbar', 'Schwelle nicht lesbar ' + STRICH + ' Start nicht erkennbar'),
    (r'fertig(?: \(.*\))? -- Normalzustand', 'fertig'),
    (r'kein frischer Plan -- wartet auf den zuletzt geplanten Start ' + GRUND_HM, 'wartet auf den Plan ' + STRICH + ' startet um {1} Uhr'),
    (r'(?:kein frischer Plan|Plan ohne Startzeit) -- wartet bis spaetestens ' + GRUND_HM, 'wartet auf den Plan ' + STRICH + ' startet sp' + AE + 'testens um {1} Uhr'),
    (r'Start erkannt(?: \(' + GRUND_N + r' W\))? -- wird angemeldet', 'von Hand gestartet ' + STRICH + ' die Steuerung ' + UE + 'bernimmt'),
    (r'Start gedrueckt -- wartet auf den Anlauf \(.*\)', 'Start gesendet ' + STRICH + ' wartet, bis das Ger' + AE + 't anl' + AE + 'uft'),
    (r'gedrueckt um ' + GRUND_HM + ' -- wartet auf den Anlauf', 'Start um {1} Uhr gesendet'),
    (r'Fernstart \d+-mal gedrueckt, Geraet startet nicht -- bitte am Geraet starten', 'Ger' + AE + 't startet nicht ' + STRICH + ' bitte am Ger' + AE + 't starten'),
    (r'nicht gestartet: Geraet nicht mehr startbereit -- .*', 'nicht gestartet: Ger' + AE + 't nicht mehr startbereit ' + STRICH + ' bitte Programm w' + AE + 'hlen und Fernstart einschalten'),
    (r'Frist ' + GRUND_HM + r' erreicht, Geraet nicht startbereit -- .*', 'm' + UE + 'sste jetzt starten, ist aber nicht startbereit ' + STRICH + ' bitte am Ger' + AE + 't starten'),
    (r'eben uebernommen -- startet fruehestens in einer Minute', 'eben ' + UE + 'bernommen ' + STRICH + ' startet gleich, am Ger' + AE + 't l' + AE + 'sst sich noch umw' + AE + 'hlen'),
    (r'wartet -- die App startet es nur (\d\d:\d\d bis \d\d:\d\d(?: und \d\d:\d\d bis \d\d:\d\d)*) Uhr', 'wartet ' + STRICH + ' die App startet das Ger' + AE + 't nur von {1} Uhr'),   # START_ZEITEN_V1
    (r'wartet -- Geraet nicht startbereit: .*', 'nicht startbereit ' + STRICH + ' Programm w' + AE + 'hlen und Fernstart am Ger' + AE + 't einschalten'),
    # -- Fernstart mit Programm und Wecken (FS_PROGRAMM_V1, VERPASST_V1)
    (r'Start gesendet um ' + GRUND_HM + r' -- wartet auf den Anlauf \(.*\)', 'Start um {1} Uhr gesendet ' + STRICH + ' wartet, bis das Ger' + AE + 't anl' + AE + 'uft'),
    (r'Start um ' + GRUND_HM + r' gesendet, kein Lauf gesehen -- bitte am Geraet nachsehen \(.*\)', 'Start um {1} Uhr gesendet, aber kein Lauf zu sehen ' + STRICH + ' bitte am Ger' + AE + 't nachsehen'),
    (r'Start um ' + GRUND_HM + ' gesendet, kein Lauf gesehen -- beendet', 'Anmeldung beendet'),
    (r'Start um ' + GRUND_HM + ' blieb ohne Lauf', 'der Start um {1} Uhr hat nicht geklappt ' + STRICH + ' bitte am Ger' + AE + 't nachsehen'),
    (r'bis ' + GRUND_HM + ' nicht gestartet, die App konnte in der Zeit nicht', 'bis {1} Uhr nicht gestartet, die App konnte in der Zeit nicht starten'),
    (r'bis ' + GRUND_HM + ' nicht gestartet, Geraet war nicht startbereit', 'bis {1} Uhr nicht gestartet, das Ger' + AE + 't war nicht startbereit'),
    (r'Frist ' + GRUND_HM + ' vorbei -- Anmeldung beendet', 'Anmeldung beendet'),
    (r'geweckt um ' + GRUND_HM + ' -- wartet auf das Geraet', 'Ger' + AE + 't um {1} Uhr eingeschaltet'),
    (r'Geraet laesst sich nicht wecken \(\d+-mal versucht\) -- bitte am Geraet starten', 'Ger' + AE + 't l' + AE + 'sst sich nicht einschalten ' + STRICH + ' bitte am Ger' + AE + 't starten'),
    (r'wieder ab der naechsten Wahl am Geraet', 'geplant wird wieder ab der n' + AE + 'chsten Wahl am Ger' + AE + 't'),
    (r'am Geraet neu eingestellt -- wartet auf den Plan', 'am Ger' + AE + 't neu eingestellt ' + STRICH + ' wartet auf den Plan'),   # SMARTSTART_V1
    (r'startbereit, aber es wartet noch nicht auf SmartStart', 'das Programm ist gew' + AE + 'hlt, das Ger' + AE + 't wartet aber noch nicht auf die App ' + STRICH + ' bitte dort SmartGrid einschalten, beim Programm SmartStart mit der sp' + AE + 'testen Zeit w' + AE + 'hlen und Start dr' + UE + 'cken, oder T' + UE + 'r schlie' + SZ + 'en und Fernstart einschalten'),   # SMARTSTART_V1
    (r'startbereit, aber sein Start-Knopf ist gesperrt', 'das Ger' + AE + 't ist startbereit, l' + AE + 'sst sich so aber nicht aus der Ferne starten ' + STRICH + ' bitte T' + UE + 'r schlie' + SZ + 'en und Fernstart am Ger' + AE + 't einschalten; ist beides schon so, unter Konfigurieren nachsehen, was noch fehlt'),   # KNOPF_ZU_V1
    (r'zeigt nur sein Standardprogramm', 'das Standardprogramm steht am Ger' + AE + 't; soll es geplant laufen, bitte hier anmelden'),
    # -- Quellen Akku und Netz (QUELLEN_V1)
    (r'Quelle Akku: ' + GRUND_N + ' % ab ' + GRUND_N + ' %', 'aus dem Akku ({1} %, ab {2} %)'),
    (r'Quelle Netz: ' + GRUND_N + ' ct bis ' + GRUND_N + ' ct', 'aus dem Netz ({1} ct, bis {2} ct)'),
    (r'Akku als Quelle aus: Ladestand unlesbar', 'Akku-Ladestand nicht lesbar'),
    (r'Akku als Quelle aus: Untergrenze des Hauses unlesbar', 'Akku-Untergrenze nicht lesbar'),
    (r'Akku als Quelle aus: Grenze unlesbar', 'Einstellung ' + '\u201e' + 'aus dem Akku bis' + '\u201c' + ' nicht lesbar'),
    (r'Akku unter ' + GRUND_N + ' %', 'Akku unter {1} %'),
    (r'Netz als Quelle aus: Strompreis unlesbar', 'Strompreis nicht lesbar'),
    (r'Netz als Quelle aus: Ziel wenig Netzstrom', 'kein Netzstrom (Ziel: wenig Netzstrom)'),
    (r'Netz als Quelle aus: Grenze unlesbar', 'Einstellung ' + '\u201e' + 'aus dem Netz bis' + '\u201c' + ' nicht lesbar'),
    (r'Strompreis ' + GRUND_N + ' ct ueber ' + GRUND_N + ' ct', 'Strompreis {1} ct ' + UE + 'ber {2} ct'),
    # -- Waermepumpe und Hausakku ueber Home Assistant (ABSICHT_KLAR_V1, P1-B35: basis/wp_ha.py, basis/akku_ha.py); 'Absicht: <Griff>' trennt grund_teile
    (r'Absicht: anheben', 'W' + AE + 'rme angehoben'),
    (r'Absicht: sperren', 'angehalten'),
    (r'Absicht: Leistung ' + GRUND_N + r' W(?: -- .*)?', 'mit {1} W'),
    (r'Absicht: Leistung nicht lesbar.*', 'Leistung nicht lesbar'),
    (r'Absicht: frei', 'der Akku arbeitet von selbst'),
    (r'Absicht: halten', 'h' + AE + 'lt den Strom ' + F_ + ' sp' + AE + 'ter zur' + UE + 'ck'),
    (r'Absicht: entladen_grenze', 'gibt nur begrenzt Strom ab'),
    (r'Absicht: nicht_laden', 'l' + AE + 'dt gerade nicht weiter'),
    (r'Absicht: laden_grenze', 'l' + AE + 'dt nur begrenzt'),
    (r'Absicht: netzladen', 'l' + AE + 'dt aus dem Netz'),
    (r'Normalzustand(?: \((?:Absicht|ohne Absicht)\))?', 'die App greift gerade nicht ein'),
    (r'Normalzustand \(Schutz stopp_bei_netzbezug\)', 'angehalten: zu viel Strom aus dem Netz oder Netzleistung nicht lesbar'),
    (r'Normalzustand \(Schutz netzladen_gesperrt_bei_wp\)', 'kein Laden aus dem Netz, solange die ' + WP_ + ' ' + L_),
    (r'Normalzustand \(Schutz netzladen_gesperrt_bei_auto\)', 'kein Laden aus dem Netz, solange das Auto l' + AE + 'dt'),
    (r'Normalzustand \(Schutz netzladen_gesperrt_ohne_ladestand\)', 'kein Laden aus dem Netz: Akku-Ladestand nicht lesbar'),
    (r'Normalzustand \(Schutz netzladen_gesperrt_bei_netzgrenze\)', 'kein Laden aus dem Netz: der Hausanschluss ist ausgelastet'),
    (r'Normalzustand \(Schutz totmann_\w+\)', 'kein aktueller Plan ' + STRICH + ' Grundzustand'),
    (r'Normalzustand \(.*\)', 'eine Schutzregel h' + AE + 'lt den Grundzustand'),
    (r'Hausanschluss ausgelastet: Pause bis ' + GRUND_HM, 'Pause bis {1} Uhr, der Hausanschluss ist ausgelastet'),   # ANSCHLUSS_LAST_V1
    (r'Hausanschluss: Start wartet, frei sind ' + GRUND_N + ' kW, noetig ' + GRUND_N + ' kW', 'wartet, bis am Hausanschluss genug frei ist (frei {1} kW, n' + OE + 'tig {2} kW)'),
    (r'Netz-Stopp: (?:Start wartet: )?Netzleistung nicht lesbar.*', 'gesperrt: die Netzleistung ist nicht lesbar'),   # NETZ_NIE_V1
    (r'Netz-Stopp: (?:Start wartet: )?Netzbezug ' + GRUND_N + ' W.*', 'gesperrt: {1} W aus dem Netz'),
    (r'Netz-Stopp: .*', 'gesperrt: ohne Netzstrom reicht es gerade nicht'),
    (r'ABGELEHNT: Start wartet: Pause bis ' + GRUND_HM + '.*', 'Pause bis {1} Uhr'),
    (r'(?:ABGELEHNT: |frei nicht mehr stellbar: )Start wartet: Netzbezug ' + GRUND_N + ' W ueber ' + GRUND_N + ' W.*', 'startet noch nicht: {1} W aus dem Netz, erlaubt sind {2} W'),
    (r'(?:ABGELEHNT: |frei nicht mehr stellbar: )Start wartet: Einspeisung -\d+ W unter der Schwelle ' + GRUND_N + ' W.*', 'startet noch nicht: 0 W ' + UE + 'brig, n' + OE + 'tig sind {1} W'),   # LAUF_KLAR_V1: das Haus nimmt Strom aus dem Netz
    (r'(?:ABGELEHNT: |frei nicht mehr stellbar: )Start wartet: Einspeisung ' + GRUND_N + ' W unter der Schwelle ' + GRUND_N + ' W.*', 'startet noch nicht: {1} W ' + UE + 'brig, n' + OE + 'tig sind {2} W'),
    (r'ABGELEHNT: Start wartet: angesagt, .*', 'startet in ein bis zwei Minuten'),   # START_ANGESAGT_V1
    (r'(?:Start|Neuer Wert) angesagt, .*', 'wird in wenigen Minuten umgestellt'),   # GERAET_ANGESAGT_V1
    (r'(?:ABGELEHNT: |frei nicht mehr stellbar: )Start wartet: .*', 'startet noch nicht: die Netzleistung ist nicht lesbar'),
    (r'ABGELEHNT: Mindestlauf: \w+ erst ab ' + GRUND_HM + '.*', L_ + ' noch bis {1} Uhr (Mindestlaufzeit)'),
    (r'(?:ABGELEHNT|frei nicht mehr stellbar|sperren nicht stellbar|nicht stellbar): .*nur mit dem Waechter in Home Assistant.*', 'wartet auf die Schutz-Automatik in Home Assistant'),
    (r'frei nicht mehr stellbar: die Waermepumpe wird erst wieder eingeschaltet.*', 'wird gerade wieder eingeschaltet'),
    (r'gesperrt ohne Griff sperren -- .*', 'der Plan braucht sie gerade nicht ' + STRICH + ' sie arbeitet von selbst'),
    (r'(?:ABGELEHNT|frei nicht mehr stellbar|sperren nicht stellbar|nicht stellbar): .*', 'l' + AE + 'sst sich gerade nicht wie geplant stellen'),
    (r'Laufzeit \S+ wird nach dem Umschalten nicht bedienbar -- naechster Versuch in (\d+) min', 'das Ger' + AE + 't nimmt die Laufzeit nicht an ' + STRICH + ' n' + AE + 'chster Versuch in {1} Minuten, unter Konfigurieren geht es auch ohne'),   # GERAET_RUECKFALL_V1
    (r'\S+ wird nach dem Umschalten nicht bedienbar -- naechster Versuch in (\d+) min', 'das Ger' + AE + 't nimmt den Wert nicht an ' + STRICH + ' n' + AE + 'chster Versuch in {1} Minuten'),
    (r'PAUSE: Handvorrang -- .*', 'von Hand verstellt ' + STRICH + ' die Steuerung wartet'),
    (r'PAUSE: die Steuerung war .* aus, in der Zeit wurde das Geraet umgestellt', 'umgestellt, w' + AE + 'hrend die Steuerung aus war'),
    (r'sie wartet noch -- .*', 'die Steuerung wartet'),
    (r'(?:SCHUTZ: )?Herzschlag: Ablauf vorbei.*', 'die Steuerung war unterbrochen ' + STRICH + ' zur' + UE + 'ck auf den Grundwert'),
    (r'die Zeile ab \S+ hat der Ablauf schon beendet -- .*', 'die Steuerung war unterbrochen ' + STRICH + ' weiter mit dem n' + AE + 'chsten Schritt des Plans'),
    (r'(?:STOPP: )?FREMD: .*', 'die App stellt hier gerade nicht: etwas anderes ist zust' + AE + 'ndig'),
    (r'Stellweg \S+ meldet FEHLER.*', 'der Plan konnte daf' + UE + 'r gerade nichts rechnen ' + STRICH + ' so lange stellt die App es auf normal'),   # TEIL_FEHLT_V1
    (r'NICHT GESTELLT: Stellweg sg_ready fehlt in der Absicht.*', 'im Plan steht sie gerade nicht ' + STRICH + ' die App steuert sie so lange nicht'),
    # -- Waermepumpe ueber evcc (EVCC_FENSTER_V1; die Texte stehen in basis/treiber_evcc.py EvccWaerme)
    (r'evcc: evcc regelt den Waerme-Ladepunkt \d+ selbst .*', 'gerade regelt evcc sie selbst ' + STRICH + ' damit die App sie steuert, dort bitte auf Aus stellen'),
    (r'evcc: evcc-Optimierer .*', 'der Optimierer von evcc steuert sie ' + STRICH + ' bitte dort ausschalten'),
    (r'evcc: Aenderungen von aussen.*', 'etwas anderes verstellt sie in evcc ' + STRICH + ' eine Automation oder jemand von Hand'),
    (r'evcc: in evcc stehen (\d+) Waermeerzeuger, .*', 'in evcc stehen {1} W' + AE + 'rmeerzeuger ' + STRICH + ' bitte in der Einrichtung w' + AE + 'hlen, welcher die ' + WP_ + ' ist'),
    (r'evcc: in evcc heissen zwei Waermeerzeuger (".*"), .*', 'in evcc hei' + SZ + 'en zwei W' + AE + 'rmeerzeuger {1} ' + STRICH + ' bitte dort verschieden benennen'),
    (r'evcc: in evcc fehlt der Waermeerzeuger (".*"), .*', 'in evcc fehlt der W' + AE + 'rmeerzeuger {1} ' + STRICH + ' bitte in der Einrichtung w' + AE + 'hlen'),
    (r'evcc: in evcc heisst der Waermeerzeuger jetzt (".*"), .*', 'in evcc hei' + SZ + 't der W' + AE + 'rmeerzeuger jetzt {1} ' + STRICH + ' bitte in der Einrichtung w' + AE + 'hlen'),
    (r'evcc: (".*") ist in evcc deaktiviert, .*', '{1} ist in evcc deaktiviert ' + STRICH + ' bitte dort aktivieren oder in der Einrichtung w' + AE + 'hlen'),
    (r'evcc: (?:bitte jedem Waermeerzeuger in evcc einen eigenen Namen geben|in evcc hat der Waermeerzeuger keinen Namen), .*', 'bitte jedem W' + AE + 'rmeerzeuger in evcc einen eigenen Namen geben, dann in der Einrichtung w' + AE + 'hlen'),
    (r'evcc: bitte den laufenden Waermeerzeuger in evcc ausschalten, .*', 'bitte den laufenden W' + AE + 'rmeerzeuger in evcc ausschalten, vermutlich hat ihn die App eingeschaltet'),
    (r'evcc: (?:kein Waerme-Ladepunkt in evcc|Ladepunkt \d+ ist kein Waerme-Ladepunkt.*)', 'in evcc ist keine ' + WP_ + ' eingerichtet'),
    (r'evcc: (?:evcc nicht erreichbar.*|evcc /api/state.*|evcc meldet noch nicht.*|(?!(?:Value|Key|Type|Attribute)Error|Schreiben|Zuruecklesen|Beenden|Rahmen|Normalzustand|Geraete)[A-Z]\w+: .*)', 'gerade antwortet evcc nicht'),
    (r'evcc: .*', 'gerade nimmt evcc die Vorgabe nicht an'),
    (r'(?:STOPP: )?TEST: Stellweg-Test laeuft bis (\d\d:\d\d).*', 'der Schalt-Test l' + AE + 'uft ' + STRICH + ' sp' + AE + 'testens ab {1} Uhr regelt die App wieder selbst'),   # NOCH_EINMAL_V1: der Test am scharfen Geraet
]
_GRUENDE_RE = None


def _gruende_re():
    global _GRUENDE_RE
    if _GRUENDE_RE is None:
        import re
        _GRUENDE_RE = [(re.compile(m + r'\Z'), t) for m, t in GRUENDE]
    return _GRUENDE_RE


def grund_teil(teil):
    """GRUND_KLARTEXT_V1: ein Teil des Grunds -> (Klartext | '' (Auskunft, nicht gezeigt), True) oder (None, False) ohne Eintrag."""
    for rx, t in _gruende_re():
        m = rx.match(teil)
        if m:
            return (t.format(None, *[_gz(x) if x is not None else '' for x in m.groups()]) if t else ''), True
    return None, False


def grund_teile(grund):
    """GRUND_KLARTEXT_V1: der Grund an '; ' getrennt, nur ausserhalb von Klammern (ein Teil darf '; ' in Klammern tragen)."""
    out, tiefe, a = [], 0, 0
    for i, c in enumerate(grund):
        if c == '(':
            tiefe += 1
        elif c == ')':
            tiefe = max(0, tiefe - 1)
        elif tiefe == 0 and grund.startswith('; ', i):
            out.append(grund[a:i])
            a = i + 2
    out.append(grund[a:])
    return [y for x in out for y in _absicht_teile(x.strip())]


def _absicht_teile(teil):
    """ABSICHT_KLAR_V1: 'Absicht ab 12:00: halten, nicht_laden' -> ['Absicht: halten', 'Absicht: nicht_laden'] (je Griff ein Eintrag); anderes unveraendert"""
    if not (teil.startswith('Absicht ab ') and teil[16:18] == ': '):
        return [teil]
    was, strich, hin = teil[18:].partition(' -- ')
    L = ['Absicht: ' + x for x in was.split(', ')]
    L[-1] += strich + hin
    return L


KLARTEXT_PROBE = True   # KLARTEXT_PROBE_V1 (SATZ_V3). Rueckweg: sed -i 's/^KLARTEXT_PROBE = True/KLARTEXT_PROBE = False/' basis/geraet_satz.py
PROBE_AB = 'Probe abgelehnt -- '
PROBE_TEXT = {'wartet': 'Test wartet', 'laeuft': 'Test ' + L_, 'endet': 'Test vorbei ' + STRICH + ' zur' + UE + 'ck nach der Regel',
              'fertig': 'Test fertig ' + STRICH + ' das Ger' + AE + 't folgt wieder der Regel', 'abgelehnt': 'Test abgelehnt'}


def probe_klartext(probe):
    """KLARTEXT_PROBE_V1: Feld probe des Kanals ({phase, grund, warten_bis, ...}) -> ein Klartext je Phase oder None (keine Probe). wartet nennt
    das Ende der Pause, abgelehnt den Grund in Klartext (grund_klartext ohne den Teil 'Probe abgelehnt --'). Rein, wirft nie."""
    try:
        if not KLARTEXT_PROBE or not isinstance(probe, dict):
            return None
        ph = probe.get('phase')
        if ph not in PROBE_TEXT:
            return None
        gr = probe.get('grund') if isinstance(probe.get('grund'), str) else ''
        if ph == 'wartet':
            hm = str(probe.get('warten_bis') or '')[11:16]
            return PROBE_TEXT['wartet'] + (': Pause bis %s Uhr' % hm if len(hm) == 5 and hm[2] == ':' else '')
        if ph == 'abgelehnt':
            g = gr[len(PROBE_AB):] if gr.startswith(PROBE_AB) else gr
            k = grund_klartext(g) if g.strip() else ''
            return PROBE_TEXT['abgelehnt'] + (': ' + k if k and k != GRUND_SONST else '')
        return PROBE_TEXT[ph]
    except Exception:   # noqa: BLE001 -- Anzeige: nie werfen
        return None


def grund_klartext(grund, geraet=None, plan=None, fertig=None):
    """GRUND_KLARTEXT_V1 (E7): Grund des Treibers -> Klartext (Teile an '; ' getrennt, je ein Eintrag der Tabelle GRUENDE). Ein Teil ohne Eintrag
    zeigt 'Regel des Geraets' (nie roh). Wirft nie. geraet: der Block (fuer kuenftige Eintraege mit dem Namen; heute nicht gebraucht).
    plan (ABSICHT_KLAR_V1): warum der Plan das will, schon Klartext -- steht dahinter, wenn der Grund die Absicht ist."""
    try:
        if not isinstance(grund, str) or not grund.strip():
            return GRUND_SONST
        out = []
        fertig = fertig.strip().rstrip('.') if isinstance(fertig, str) and grund.startswith('Absicht ab ') else None   # GEMEINSAM_TEXT_V1: ein ganzer Satz sagt schon, was und warum
        if fertig:
            out.append(fertig)
            plan = None
        for teil in grund_teile(grund):
            teil = teil.strip()
            if fertig and teil.startswith('Absicht: '):
                continue
            if KLARTEXT_PROBE and teil.startswith(PROBE_AB):   # KLARTEXT_PROBE_V1: 'Probe abgelehnt -- <Grund der Regel>'
                t, ok = grund_teil(teil[len(PROBE_AB):].strip())
                t = PROBE_TEXT['abgelehnt'] + (': ' + t if ok and t else '')
                ok = True
            else:
                t, ok = grund_teil(teil)
            t = GRUND_SONST if not ok else t
            if t and t not in out:
                out.append(t)
        s = '; '.join(out) or GRUND_SONST
        if isinstance(plan, str) and plan.strip() and GRUND_SONST not in out and grund.startswith(('Absicht ab ', 'Normalzustand (Absicht)')):
            s += ': ' + plan.strip()
        return s[:1].upper() + s[1:]
    except Exception:   # noqa: BLE001 -- Anzeige: nie werfen
        return GRUND_SONST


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
                            'mindestens 30 Minuten Pause, Schluss bei mehr als 100 W aus dem Netz oder Akku unter der Untergrenze (mindestens 15 %). Nie bei: {freigabe}.',
    'luefter_abwaerme': '{name} bringt W\u00e4rme {quelle} {ziel}: immer bis zur einstellbaren Grenze, wenn der Plan es will oder {wenn0} '
                        'bis zur einstellbaren Grenze \u2013 nur bei einstellbarem Unterschied. Nie bei: {freigabe}, {sperre0}, {sperre1}.',
    'heizkurve': '{name} stellt einen Wert zwischen -100 und 100 nach Plan, sonst gilt der Grundwert. Ob der Grundwert dem Plan folgt, ist einstellbar.',
}


# Vorlagen des Katalogs mit festem Satz (nur Woerter des Katalogs, kein Standort)
ERWARTET_VORLAGE = {
    'umwaelzpumpe': 'Ladepumpe bringt W\u00e4rme von Quelle nach Ziel: immer bis 52 \u00b0C \u2013 nur bei '
                    'mindestens 5 Grad Unterschied. L\u00e4uft mindestens 5 Minuten am St\u00fcck, danach mindestens 5 Minuten Pause.',
    'haushaltsgeraet_stecker': 'Haushaltsger\u00e4t: die Steuerung sucht die beste Startzeit, fertig bis 18:00 Uhr (etwa 1 kWh) \u2013 sie empfiehlt nur '
                               'und schaltet nicht selbst.',
    'heizstab_freigabe': 'Heizstab mit eigenem Regler darf heizen, solange die App ihn nicht sperrt. Sie sperrt ihn, solange Auto oder W\u00e4rmepumpe den Sonnenstrom brauchen, und im Urlaub bis kurz vor der R\u00fcckkehr. Ohne Plan bleibt er freigegeben. '
                         'F\u00e4llt Home Assistant aus, w\u00e4hrend er gesperrt ist, bleibt er gesperrt, bis es wieder l\u00e4uft. Nach dem Freigeben bleibt er mindestens 30 Minuten frei.',
    'nachtspeicher': 'Nachtspeicherheizung l\u00e4dt nach Plan in den g\u00fcnstigen Stunden. Ohne Plan bleibt der Strom an. L\u00e4uft mindestens 10 Minuten am St\u00fcck, '
                     'danach mindestens 10 Minuten Pause.',
    'stromheizung_raum': 'Stromheizung h\u00e4lt 20 \u00b0C im Raum. In g\u00fcnstigen Stunden heizt sie bis 21,5 \u00b0C vor. L\u00e4uft mindestens 5 Minuten am St\u00fcck, '
                         'danach mindestens 5 Minuten Pause.',
    'stromheizung_thermostat': 'Stromheizung h\u00e4lt die am Thermostat eingestellte Temperatur. In g\u00fcnstigen Stunden stellt die Steuerung sie 1,5 \u00b0C h\u00f6her.',
    'pool_entfeuchter': 'Entfeuchter l\u00e4uft, wenn der Plan es will \u2013 nur mit PV-\u00dcberschuss ab 600 W. L\u00e4uft mindestens 15 Minuten am '
                        'St\u00fcck, danach mindestens 10 Minuten Pause, h\u00f6chstens 6 kWh am Tag.',
}


def _platzhalter(g):
    sz, z = _d(g.get('schutz')), _d(g.get('ziel'))
    p = {'name': _name(g), 'freigabe': bedingung_klar(_text(_d(sz.get('freigabe')).get('text'))) or ''}
    q, zz = _gruppe_name(z.get('quelle'), 'Quelle'), _gruppe_name(z.get('ziel'), 'Ziel')
    p.update(quelle=ORT_KLAR.get(q, ('von ' + q,))[0], ziel=ORT_KLAR.get(zz, ('', 'nach ' + zz))[1])
    for i, s in enumerate(_l(sz.get('sperren'))):
        p['sperre%d' % i] = bedingung_klar(_text(_d(s).get('text'))) or ''
    for i, b in enumerate(_l(_d(_d(g.get('woraus')).get('gern')).get('wenn'))):
        p['wenn%d' % i] = bedingung_wenn(_text(_d(b).get('text')))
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
    for md_, art_, soll_ in (('start_planen', 'schalter', ' Die Steuerung mischt sich nicht ein bei: A.'), ('fernstart', 'fernstart', ' Die Steuerung mischt sich nicht ein bei: A.'), (None, 'empfehlung', '')):
        sz_ = satz({'name': 'X', 'schalten': {'art': art_}, 'ziel': dict({'art': 'einmal', 'fertig_bis': '18:00'}, **({'modus': md_} if md_ else {})), 'woraus': {'gern': {'absicht': True}},
                    'schutz': {'pause_min': 5, 'min_lauf_min': 10, 'zeitfenster': [['08:00', '18:00']], 'freigabe': {'text': 'A'}}})
        pr('08:00' not in sz_ and 'Pause' not in sz_ and 'Nie bei' not in sz_ and sz_.endswith(soll_), 'GEPLANT_FRAGEN_V1 %s: keine Grenzen, die niemand einhaelt: %s' % (md_ or art_, sz_))
    pr(zahl_text(23.0) == '23' and zahl_text(0.5) == '0,5' and zahl_text(-100) == '-100' and zahl_text(2.25) in ('2,2', '2,3'), 'Zahlen deutsch')
    # (4b) STROMHEIZUNG_V1: Saetze mit Verweis und Ladezeit, jeder Grund des Treibers im Klartext
    wb_ = {'name': 'Boiler', 'schalten': {'art': 'schalter', 'normal': 'an'}, 'ziel': {'art': 'absicht'}, 'wasser': {'eigen_c': 55, 'eigen_k': 5, 'hoch_c': 65, 'netz': True}}
    pr(satz(wb_) == 'Boiler heizt mit Sonne und mit Netzstrom in den billigsten Stunden, h\u00f6chstens bis 65 \u00b0C. F\u00e4llt das Wasser auf 50 \u00b0C, heizt er sofort. Ohne Plan bleibt er an.', 'SATZ_V20 Boiler: ' + satz(wb_))
    ww_ = {'name': 'Warmwasser', 'schalten': {'art': 'schalter', 'normal': 'aus'}, 'ziel': {'art': 'temperatur_halten', 'soll': 55}, 'wasser': {'eigen_c': 48, 'netz': False, 'warm': [['06:00', '08:00']], 'warm_c': 45, 'hygiene': {'c': 60, 'halten_min': 60, 'alle_tage': 7}}}
    pr(satz(ww_) == 'Warmwasser h\u00e4lt selbst 48 \u00b0C. Auf Vorrat heizt sie nur mit Sonne, bis 55 \u00b0C. Warm mit 45 \u00b0C von 06:00 bis 08:00 Uhr. Gegen Legionellen sp\u00e4testens alle 7 Tage 60 Minuten auf 60 \u00b0C.', 'SATZ_V20 Waermepumpe: ' + satz(ww_))
    for roh, soll in (('laedt nach Plan', 'L\u00e4dt nach Plan'), ('heizt gegen Legionellen bis 61.5 Grad', 'Heizt gegen Legionellen bis 61,5 \u00b0C'), ('bleibt an', 'Bleibt an'),
                      ('Wasser 49.8 Grad -- heizt bis 55 Grad', 'Das Wasser hat nur noch 49,8 \u00b0C \u2013 heizt bis 55 \u00b0C'), ('Fuehler liefert keine Temperatur -- heizt nicht hoeher', 'Heizt nicht h\u00f6her: der F\u00fchler meldet keine Temperatur'), ('Fuehler liefert keine Temperatur -- bleibt an', 'Bleibt an: der F\u00fchler meldet keine Temperatur'),
                      ('Fuehler liefert keine Temperatur -- wartet', 'Bleibt aus: der F\u00fchler meldet gerade keine Temperatur, nach zehn Minuten heizt sie trotzdem')):
        pr(grund_klartext(roh) == soll, 'SATZ_V20 Grund %s -> %s' % (roh, grund_klartext(roh)))
    pr(grund_klartext('Plan: aus (drau\u00dfen im Mittel 17,4 \u00b0C, geheizt wird unter 15 \u00b0C)') == 'Bleibt aus: drau\u00dfen im Mittel 17,4 \u00b0C, geheizt wird unter 15 \u00b0C' and grund_klartext('keine frische Absicht -- Aussentemperatur unbekannt') == 'Kein aktueller Plan \u2013 heizt nicht, weil die Au\u00dfentemperatur fehlt', 'DRAUSSEN_V1 Gruende')
    da_ = {'name': 'Bad', 'ziel': {'art': 'ueberschuss'}, 'schalten': {'art': 'schalter'}, 'woraus': {'draussen_unter_c': 16.9}}
    pr(satz(da_).endswith('Heizt nur, wenn es drau\u00dfen im Tagesmittel k\u00e4lter ist als 16,9 \u00b0C.') and 'drau' not in satz(dict(da_, woraus={'draussen_unter_c': None})), 'DRAUSSEN_V1 Satz: ' + satz(da_))
    pr([ist_elektroheizung(x_) for x_ in ({'vorlage': 'heizkoerper_elektrisch'}, {'vorlage': 'stromheizung_thermostat'}, {'vorlage': 'heizstab_ww'}, {'name': 'Heizung'}, None)] == [True, True, False, False, False], 'ELEKTROHEIZUNG_V1')
    sr_ = {'name': 'Bad', 'schalten': {'art': 'schalter'}, 'ziel': {'art': 'temperatur_halten', 'soll': {'entity': 'input_number.t', 'vorgabe': 20}}, 'waerme': {'bauart': 'raum', 'plus_k': 2}}
    pr(satz(sr_, {'input_number.t': '22'}) == 'Bad h\u00e4lt 22 \u00b0C im Raum. In g\u00fcnstigen Stunden heizt sie bis 24 \u00b0C vor.', 'Raum mit Soll aus Home Assistant: ' + satz(sr_, {'input_number.t': '22'}))
    s_ = satz({'name': 'S', 'ziel': {'art': 'absicht'}, 'waerme': {'bauart': 'speicher', 'laden': [['22:00', '06:00'], ['13:00', '15:00']]}})
    pr(s_.endswith('Strom zum Laden kommt nur von 22:00 bis 06:00 Uhr und von 13:00 bis 15:00 Uhr.'), 'Nachtspeicher mit Ladezeiten: ' + s_)
    for gr_, soll_ in (('heizt auf 20.0 Grad; h: Mindestpause bis 11:05', 'Heizt auf 20 \u00b0C; Pause bis 11:05 Uhr'), ('heizt vor auf 21.5 Grad', 'G\u00fcnstige Stunde \u2013 heizt vor auf 21,5 \u00b0C'),
                       ('Empfehlung: beste Startzeit 03:45, fertig bis 18:00', 'Beste Startzeit 03:45 Uhr, fertig bis 18:00 Uhr \u2013 du startest selbst'), ('Empfehlung: noch keine Startzeit im Plan', 'Gerade keine Startzeit \u2013 sie kommt mit dem n\u00e4chsten Plan'), ('Empfehlung: beste Startzeit morgen 03:45, fertig bis 18:00', 'Beste Startzeit morgen 03:45 Uhr, fertig bis 18:00 Uhr \u2013 du startest selbst'),
                       ('Empfehlung: jetzt starten, fertig bis morgen 18:00', 'Am besten jetzt starten, fertig bis morgen 18:00 Uhr \u2013 du startest selbst'), ('Empfehlung: beste Startzeit 16:30, fertig bis am 25.12. 09:00', 'Beste Startzeit 16:30 Uhr, fertig bis am 25.12. 09:00 Uhr \u2013 du startest selbst'),
                       ('Raumfuehler liefert keine Temperatur -- heizt nicht', 'Heizt nicht: der F\u00fchler im Raum meldet keine Temperatur'), ('Speicherheizung bleibt an', 'Bleibt an'), ('Speicherheizung laedt nach Plan', 'L\u00e4dt nach Plan'),
                       ('Soll-Temperatur angehoben: 21.0 + 1.5 Grad', 'G\u00fcnstige Stunde \u2013 heizt vor, eingestellt 21 \u00b0C plus 1,5 \u00b0C'), ('eigene Soll-Temperatur', 'Es gilt die am Thermostat eingestellte Temperatur'),
                       ('heizt auf 14.0 Grad (Urlaub)', 'Urlaub: heizt nur bis 14 \u00b0C'), ('Urlaub: Soll-Temperatur auf 14.5 Grad gesenkt', 'Urlaub: eingestellte Temperatur auf 14,5 \u00b0C gesenkt')):
        pr(grund_klartext(gr_) == soll_, 'Grund: ' + grund_klartext(gr_))
    for gr_, soll_ in (('FEHLER: Geraet nicht lesbar: unlesbar: switch.sg -- nichts geschrieben', 'Das Ger\u00e4t antwortet nicht \u2013 die App kann gerade nichts stellen'),   # NICHTS_GESTELLT_V1
                       ('von Hand ausgeschaltet -- die App wartet', 'Von Hand ausgeschaltet \u2013 die Steuerung wartet'), ('Plan abgelehnt -- die App stellt nichts', 'Fehler \u2013 die App kann den Plan hier nicht ausf\u00fchren'),
                       ('FEHLER: Schreiben: switch.sg: OSError: HTTP 500', 'Der Befehl kam nicht an \u2013 die App versucht es wieder'), ('FEHLER: Standort: ValueError: x -- stellt nichts', 'Fehler \u2013 die App stellt gerade nichts'),
                       ('FEHLER: Regel: ValueError: x', 'Fehler in der Regel \u2013 das Ger\u00e4t steht im Grundzustand')):
        pr(grund_klartext(gr_) == soll_, 'NICHTS_GESTELLT_V1: ' + grund_klartext(gr_))
    for gr_ in ('keine frische Absicht -- eigene Soll-Temperatur', 'Thermostat ist aus -- die App stellt nichts', 'Thermostat heizt gerade nicht -- eigene Soll-Temperatur', 'Soll-Temperatur von Hand verstellt -- die App wartet', 'Soll-Temperatur verstellt, waehrend die App aus war -- die App wartet',
                'Anheben wartet -- eigene Soll-Temperatur', 'Anheben nicht mehr stellbar (x) -- eigene Soll-Temperatur'):
        pr(GRUND_SONST not in grund_klartext(gr_), 'Grund: ' + grund_klartext(gr_))
    # (5) SATZ_V2: Modus, Anmeldung, Quellen
    hg = json.loads(json.dumps(_d(_d(VL.get('haushaltsgeraet_stecker')).get('vorschlag')))) or {'name': 'Haushaltsger\u00e4t', 'ziel': {'art': 'einmal'}}
    hg['ziel'] = dict(_d(hg.get('ziel')), art='einmal', fertig_bis='18:00', kwh=1.0)
    hg['schalten'] = {'art': 'schalter', 'normal': 'an', 'kontakte': [{'id': 'k', 'entity': 'switch.test_k'}]}
    s_ = satz(dict(hg, ziel=dict(hg['ziel'], modus='start_planen')))
    pr(s_ == 'Haushaltsger\u00e4t: nach der Anmeldung h\u00e4lt die Steuerung den Stecker aus und schaltet zur g\u00fcnstigsten Zeit ein, fertig bis 18:00 Uhr '
       '(etwa 1 kWh). Ohne Anmeldung bleibt der Stecker an.', 'SATZ_V2 start_planen: ' + s_)
    s_ = satz(dict(hg, ziel=dict(hg['ziel'], modus='start_planen')), None, {'seit': '2026-12-15T10:00:00+01:00', 'fertig_bis': '2026-12-15T16:30:00+01:00'})
    pr(s_.endswith('Ohne Anmeldung bleibt der Stecker an. Angemeldet, fertig bis 16:30 Uhr.'), 'SATZ_V2 mit Anmeldung: ' + s_)
    s_ = satz(dict(hg, ziel=dict(hg['ziel'], modus='start_planen', fertig_bis={'entity': 'input_datetime.test_fb', 'vorgabe': '17:00'})), {'input_datetime.test_fb': '19:15:00'})
    pr('fertig bis 19:15 Uhr' in s_, 'SATZ_V2 fertig_bis als Verweis (input_datetime) -> 19:15')
    s_ = satz(dict(hg, ziel=dict(hg['ziel'], modus='ueberschuss'), woraus={'gern': {'absicht': False, 'ueberschuss': {'ein_w': [150]}}}))
    pr(s_ == 'Haushaltsger\u00e4t l\u00e4uft, nur mit PV-\u00dcberschuss ab 150 W.', 'SATZ_V2 modus ueberschuss: ' + s_)
    s_ = satz(dict(hg, ziel=dict(hg['ziel'], modus='empfehlung'), schalten={'art': 'empfehlung'}))
    pr(s_ == ERWARTET_VORLAGE['haushaltsgeraet_stecker'], 'SATZ_V2 modus empfehlung: wie V1')
    gq = {'name': 'Q', 'ziel': {'art': 'ueberschuss'}, 'woraus': {'gern': {'absicht': True, 'akku_bis_pct': 80, 'netz_bis_ct': {'entity': 'input_number.test_ct', 'vorgabe': 25}}}}
    s_ = satz(gq)
    pr(s_ == 'Q l\u00e4uft, wenn der Plan es will oder aus dem Akku, solange er mindestens 80 % geladen ist oder aus dem Netz, solange der Strom h\u00f6chstens 25 ct kostet.',
       'SATZ_V2 Quellen Akku und Netz: ' + s_)
    gq2 = {'name': 'Q', 'ziel': {'art': 'ueberschuss'}, 'woraus': {'noetig': {'akku_bis_pct': 50}, 'gern': {'absicht': True, 'akku_bis_pct': None, 'netz_bis_ct': None}}}
    pr(satz(gq2) == 'Q l\u00e4uft, wenn der Plan es will oder aus dem Akku, solange er mindestens 50 % geladen ist.', 'SATZ_V2 Quelle unter noetig, null zaehlt nicht')
    if KT is not None:
        pr(all(KT.schoen(x) == x for x in (satz(gq), satz(dict(hg, ziel=dict(hg['ziel'], modus='start_planen'))))), 'SATZ_V2: Woerter wie klartext.py')
    # (6) GRUND_KLARTEXT_V1
    for roh, soll in (('wartet auf den Start 14:15', 'Wartet auf den Start um 14:15 Uhr'),
                      ('laeuft (gern, Stufe 2); Quelle Akku: 85.0 % ab 80 %', 'L\u00e4uft nach Plan (Stufe 2); aus dem Akku (85 %, ab 80 %)'),
                      ('Probe: Start ohne Startbedingung (Verdichter aus seit 120 min, Puffer 5.0 <= 12.0, Akku 60 %; Untergrenze unlesbar -- nur die Reserve 15 % zaehlt)',
                       'Test: die W\u00e4rmepumpe startet'),
                      ('Stopp hart: Puffer 13.0 kWh ueber der Decke 12.0 seit 61 s -- unterbricht Folge isg_nach', 'Die W\u00e4rmepumpe geht aus: Puffer voll'),
                      ('Ruhe (Start aus, Stopp aus, Freigabe aus); Folge isg_nach verworfen (Kontakt off) -- Lauf-Werte nur bei laufender WP', 'Die W\u00e4rmepumpe ruht'),
                      ('Akku reicht nicht fuer den Mindestlauf (1.0 kWh ueber der Reserve, 45 min brauchen 1.4 kWh)', 'Der Akku reicht nicht f\u00fcr die Mindestlaufzeit'),
                      ('gibt es nicht', GRUND_SONST), ('laeuft (gern, Stufe 1); unbekannter Teil', 'L\u00e4uft nach Plan (Stufe 1); ' + GRUND_SONST),
                      (None, GRUND_SONST), ('', GRUND_SONST)):
        ist = grund_klartext(roh, {})
        pr(ist == soll, 'GRUND_KLARTEXT %r -> %s' % (str(roh)[:50], ist))
    pr(grund_teile('a (x; y); b') == ['a (x; y)', 'b'], 'GRUND_KLARTEXT Teile nur ausserhalb von Klammern')
    pr(grund_klartext(_Boese()) == GRUND_SONST, 'GRUND_KLARTEXT wirft nie')
    pr(grund_klartext('Absicht ab 14:00: halten, nicht_laden', None, 'x', 'Der Akku spart bis 17 Uhr Strom auf.') == 'Der Akku spart bis 17 Uhr Strom auf' and grund_klartext('Normalzustand', None, None, 'Der Akku ist leer.') == 'Die App greift gerade nicht ein',
       'GEMEINSAM_TEXT_V1: der fertige Satz ersetzt den alten Grund, nur wenn die Absicht gestellt ist')
    for gr_, pl_, soll_ in (('Absicht ab 14:00: halten', None, 'H\u00e4lt den Strom f\u00fcr sp\u00e4ter zur\u00fcck'), ('Absicht ab 14:00: halten, nicht_laden', None, 'H\u00e4lt den Strom f\u00fcr sp\u00e4ter zur\u00fcck; l\u00e4dt gerade nicht weiter'),
                            ('Absicht ab 14:00: sperren', 'Puffer voll', 'Angehalten: Puffer voll'), ('Absicht ab 14:00: anheben, Leistung 900 W -- die Waermepumpe nimmt 900.0 nicht an (x)', 'Haus braucht W\u00e4rme', 'W\u00e4rme angehoben; mit 900 W: Haus braucht W\u00e4rme'),
                            ('ABGELEHNT: Start wartet: angesagt, Home Assistant sichert ihn gleich ab (Absicht) -- nichts geschrieben', 'Puffer voll', 'Startet in ein bis zwei Minuten'),
                            ('Start angesagt, Home Assistant sichert ihn gleich ab', 'Puffer voll', 'Wird in wenigen Minuten umgestellt'), ('Neuer Wert angesagt, Home Assistant sichert ihn gleich ab', 'Puffer voll', 'Wird in wenigen Minuten umgestellt'),   # ANSAGE_TEXT_V1
                            ('ABGELEHNT: Start wartet: Einspeisung -2000 W unter der Schwelle 1879 W (Absicht) -- nichts geschrieben', 'Puffer voll', 'Startet noch nicht: 0 W \u00fcbrig, n\u00f6tig sind 1879 W'),
                            ('ABGELEHNT: Mindestlauf: frei erst ab 14:54 (nach dem Netz-Stopp) (Absicht) -- nichts geschrieben', None, 'L\u00e4uft noch bis 14:54 Uhr (Mindestlaufzeit)'),
                            ('ABGELEHNT: Start wartet: Einspeisung 800 W unter der Schwelle 1000 W (Absicht) -- nichts geschrieben', 'Puffer voll', 'Startet noch nicht: 800 W \u00fcbrig, n\u00f6tig sind 1000 W'),
                            ('ABGELEHNT: Mindestlauf: gesperrt erst ab 14:28 (Lauf seit 17 min, Mindestlauf 30 min) (Absicht) -- nichts geschrieben', None, 'L\u00e4uft noch bis 14:28 Uhr (Mindestlaufzeit)'),
                            ('Absicht ab 14:00: sperren', 'Puffer voll.', 'Angehalten: Puffer voll.'),
                            ('Netz-Stopp: Start wartet: Netzbezug 800 W ueber 100 W', 'Puffer voll', 'Gesperrt: 800 W aus dem Netz'), ('Netz-Stopp: Netzbezug 640 W seit 120 s (Schwelle 100 W, 120 s)', None, 'Gesperrt: 640 W aus dem Netz'),
                            ('Hausanschluss ausgelastet: Pause bis 18:05', None, 'Pause bis 18:05 Uhr, der Hausanschluss ist ausgelastet'),
                            ('Hausanschluss: Start wartet, frei sind 1.2 kW, noetig 3.0 kW', None, 'Wartet, bis am Hausanschluss genug frei ist (frei 1,2 kW, n\u00f6tig 3 kW)'),
                            ('Netz-Stopp: Start wartet: Netzleistung nicht lesbar (Netzleistung sensor.x: unavailable)', None, 'Gesperrt: die Netzleistung ist nicht lesbar'),
                            ('Netz-Stopp: Start wartet: Einspeisung 200 W unter der Schwelle 900 W', None, 'Gesperrt: ohne Netzstrom reicht es gerade nicht'),
                            ('ABGELEHNT: Start wartet: Pause bis 12:16 nach dem Netz-Stopp (Absicht) -- nichts geschrieben', 'Puffer voll', 'Pause bis 12:16 Uhr'),
                            ('ABGELEHNT: Mindestlauf: gesperrt erst ab 11:33 (nach dem Netz-Stopp) (Absicht) -- nichts geschrieben', None, 'L\u00e4uft noch bis 11:33 Uhr (Mindestlaufzeit)'),
                            ('Normalzustand', 'x', 'Die App greift gerade nicht ein'), ('Absicht ab 14:00: neu', 'Puffer voll', GRUND_SONST)):   # ABSICHT_KLAR_V1
        pr(grund_klartext(gr_, None, pl_) == soll_, 'ABSICHT_KLAR_V1: ' + grund_klartext(gr_, None, pl_))
    # (7) KLARTEXT_PROBE_V1 (SATZ_V3): Gruende des Treibers V6 und je Phase ein Klartext
    for roh, soll in (('Probe abgelehnt -- schalter: Mindestpause bis 20:30', 'Test abgelehnt: Pause bis 20:30 Uhr'),
                      ('aus von Hand: Freigabe aus -- eigene Soll-Temperatur', 'Steuerung von Hand aus (Freigabe aus) \u2013 es gilt die eigene Soll-Temperatur'),
                      ('gesperrt: Fenster offen -- eigene Soll-Temperatur', 'Gesperrt (Fenster offen) \u2013 es gilt die eigene Soll-Temperatur'),
                      ('Sperrschalter nicht lesbar: x ohne Wert -- eigene Soll-Temperatur', 'Der Sperrschalter ist nicht lesbar \u2013 es gilt die eigene Soll-Temperatur'),
                      ('Sperre unlesbar (KeyError) -- eigene Soll-Temperatur', 'Eine Sperre ist nicht lesbar \u2013 es gilt die eigene Soll-Temperatur'),
                      ('Probe abgelehnt -- aus von Hand: Freigabe aus', 'Test abgelehnt: Steuerung von Hand aus (Freigabe aus)'),
                      ('Probe abgelehnt -- gesperrt: Puffer zu kalt; luefter: Mindestlauf bis 20:41', 'Test abgelehnt: gesperrt (Puffer zu kalt); l\u00e4uft mindestens bis 20:41 Uhr'),
                      ('Probe wartet -- Pause bis 20:30', 'Test wartet: Pause bis 20:30 Uhr'),
                      ('Probe: Stufe 1', 'Test l\u00e4uft (Stufe 1)')):
        ist = grund_klartext(roh, {})
        pr(ist == soll, 'KLARTEXT_PROBE grund %r -> %s' % (roh[:50], ist))
    for pb, soll in (({'phase': 'wartet', 'warten_bis': '2026-12-16T20:30:00+01:00', 'grund': 'Probe wartet -- Pause bis 20:30'}, 'Test wartet: Pause bis 20:30 Uhr'),
                     ({'phase': 'laeuft', 'grund': 'Probe: Stufe 1'}, 'Test l\u00e4uft'),
                     ({'phase': 'endet', 'grund': 'Frist vorbei -- Rueckweg'}, 'Test vorbei \u2013 zur\u00fcck nach der Regel'),
                     ({'phase': 'fertig', 'grund': 'x'}, 'Test fertig \u2013 das Ger\u00e4t folgt wieder der Regel'),
                     ({'phase': 'abgelehnt', 'grund': 'schalter: Mindestpause bis 20:30'}, 'Test abgelehnt: Pause bis 20:30 Uhr'),
                     ({'phase': 'abgelehnt', 'grund': 'der Treiber darf nicht stellen: Marker fehlt'}, 'Test abgelehnt'),
                     ({'phase': 'abgelehnt', 'grund': 'Freigabe aus: Freigabe aus'}, 'Test abgelehnt'),
                     ({'phase': 'xyz'}, None), (None, None), ('kaputt', None)):
        ist = probe_klartext(pb)
        pr(ist == soll, 'KLARTEXT_PROBE probe_klartext %r -> %r' % (str(pb)[:60], ist))
    # (8) SATZ_V5 HAUSHALT_START_V1: die Gruende des Treibers V8 (Fernstart, Start erkennen) -> Klartext, nie 'Regel des Geraets'
    for roh, soll in (('keine Anmeldung -- Normalzustand', 'Nicht angemeldet'),
                      ('keine Anmeldung -- laeuft ohne Steuerung (Normalzustand (an))', 'L\u00e4uft ohne Steuerung'),
                      ('keine Anmeldung -- laeuft ohne Steuerung (Normalzustand)', 'L\u00e4uft ohne Steuerung'),
                      ('keine Anmeldung -- Normalzustand (an); Leistung unlesbar, Start nicht erkennbar', 'Nicht angemeldet \u2013 Stecker an; Leistung nicht lesbar \u2013 Start nicht erkennbar'),
                      ('Stellweg sg_ready meldet FEHLER: sg_ready nicht gerechnet (Programmfehler)', 'Der Plan konnte daf\u00fcr gerade nichts rechnen \u2013 so lange stellt die App es auf normal'),
                      ('STOPP: TEST: Stellweg-Test laeuft bis 14:24 -- nichts gestellt -- stellt nicht', 'Der Schalt-Test l\u00e4uft \u2013 sp\u00e4testens ab 14:24 Uhr regelt die App wieder selbst'),
                      ('Start erkannt (1450 W) -- wird angemeldet', 'Von Hand gestartet \u2013 die Steuerung \u00fcbernimmt'),
                      ('Start erkannt -- wird angemeldet', 'Von Hand gestartet \u2013 die Steuerung \u00fcbernimmt'),
                      ('Start gedrueckt -- wartet auf den Anlauf (Status programmed)', 'Start gesendet \u2013 wartet, bis das Ger\u00e4t anl\u00e4uft'),
                      ('Frist: Start sofort', 'Startet jetzt'),
                      ('Start nach Plan; gedrueckt um 13:05 -- wartet auf den Anlauf', 'Startet jetzt (g\u00fcnstigste Zeit); Start um 13:05 Uhr gesendet'),
                      ('Fernstart 2-mal gedrueckt, Geraet startet nicht -- bitte am Geraet starten', 'Ger\u00e4t startet nicht \u2013 bitte am Ger\u00e4t starten'),
                      ('nicht gestartet: Geraet nicht mehr startbereit -- bitte Programm waehlen und Fernstart einschalten (Status off)',
                       'Nicht gestartet: Ger\u00e4t nicht mehr startbereit \u2013 bitte Programm w\u00e4hlen und Fernstart einschalten'),
                      ('Frist 16:00 erreicht, Geraet nicht startbereit -- bitte am Geraet starten (Start-Knopf nicht bereit)',
                       'M\u00fcsste jetzt starten, ist aber nicht startbereit \u2013 bitte am Ger\u00e4t starten'),
                      ('bis 18:00 nicht mehr zu schaffen -- wartet auf die naechste Frist', 'Bis 18:00 Uhr nicht mehr zu schaffen \u2013 nimmt gleich die n\u00e4chste Frist'),
                      ('eben uebernommen -- startet fruehestens in einer Minute', 'Eben \u00fcbernommen \u2013 startet gleich, am Ger\u00e4t l\u00e4sst sich noch umw\u00e4hlen'),
                      ('wartet -- die App startet es nur 11:00 bis 13:00 und 20:00 bis 06:00 Uhr', 'Wartet \u2013 die App startet das Ger\u00e4t nur von 11:00 bis 13:00 und 20:00 bis 06:00 Uhr'),
                      ('gesperrt: Tor vermutet -- startet erst wieder in den erlaubten Zeiten', 'Gesperrt (Tor vermutlich offen) \u2013 startet erst wieder in den erlaubten Zeiten'),
                      ('wartet -- Geraet nicht startbereit: Programm waehlen und Fernstart am Geraet einschalten (Status off)',
                       'Nicht startbereit \u2013 Programm w\u00e4hlen und Fernstart am Ger\u00e4t einschalten'),
                      ('Start gesendet um 02:11 -- wartet auf den Anlauf (Status off)', 'Start um 02:11 Uhr gesendet \u2013 wartet, bis das Ger\u00e4t anl\u00e4uft'),
                      ('Start um 02:11 gesendet, kein Lauf gesehen -- bitte am Geraet nachsehen (Status off)',
                       'Start um 02:11 Uhr gesendet, aber kein Lauf zu sehen \u2013 bitte am Ger\u00e4t nachsehen'),
                      ('Start um 02:11 gesendet, kein Lauf gesehen -- beendet; Start um 02:11 blieb ohne Lauf',
                       'Anmeldung beendet; der Start um 02:11 Uhr hat nicht geklappt \u2013 bitte am Ger\u00e4t nachsehen'),
                      ('Frist 15:00 vorbei -- Anmeldung beendet; bis 15:00 nicht gestartet, Geraet war nicht startbereit',
                       'Anmeldung beendet; bis 15:00 Uhr nicht gestartet, das Ger\u00e4t war nicht startbereit'),
                      ('Start nach Plan; geweckt um 02:10 -- wartet auf das Geraet', 'Startet jetzt (g\u00fcnstigste Zeit); Ger\u00e4t um 02:10 Uhr eingeschaltet'),
                      ('Geraet laesst sich nicht wecken (2-mal versucht) -- bitte am Geraet starten', 'Ger\u00e4t l\u00e4sst sich nicht einschalten \u2013 bitte am Ger\u00e4t starten'),
                      ('keine Anmeldung -- Normalzustand; startbereit, aber sein Start-Knopf ist gesperrt',
                       'Nicht angemeldet; das Ger\u00e4t ist startbereit, l\u00e4sst sich so aber nicht aus der Ferne starten \u2013 bitte T\u00fcr schlie\u00dfen und Fernstart am Ger\u00e4t einschalten; ist beides schon so, unter Konfigurieren nachsehen, was noch fehlt'),
                      ('keine Anmeldung -- Normalzustand; zeigt nur sein Standardprogramm',
                       'Nicht angemeldet; das Standardprogramm steht am Ger\u00e4t; soll es geplant laufen, bitte hier anmelden'),
                      ('keine Anmeldung -- Normalzustand; wieder ab der naechsten Wahl am Geraet', 'Nicht angemeldet; geplant wird wieder ab der n\u00e4chsten Wahl am Ger\u00e4t'),
                      ('fertig -- Normalzustand; bis 12:00 nicht gestartet, die App konnte in der Zeit nicht', 'Fertig; bis 12:00 Uhr nicht gestartet, die App konnte in der Zeit nicht starten'),
                      ('fertig -- Normalzustand', 'Fertig')):
        ist = grund_klartext(roh, {})
        pr(ist == soll, 'SATZ_V5 grund %r -> %s' % (roh[:50], ist))
    fs_g = {'name': 'Geschirrsp\u00fcler', 'schalten': {'art': 'fernstart'}, 'ziel': {'art': 'einmal', 'modus': 'fernstart', 'fertig_bis': '17:00', 'kwh': 1.0}}
    st_ = satz(fs_g)
    pr('Fernstart am Ger\u00e4t einschalten' in st_ and '17:00' in st_ and 'Stecker' not in st_, 'SATZ_V5 Satz fernstart nennt Fernstart und Frist, keinen Stecker (%s)' % st_)
    fr_ = [{'ab': '18:00', 'bis': '06:00'}, {'ab': '06:00', 'bis': '12:00'}]
    fm_ = lambda R_, m_='fernstart': satz(dict(fs_g, ziel=dict(fs_g['ziel'], modus=m_, fertig_regeln=R_)))   # noqa: E731
    pr(all(', fertig bis 12:00 Uhr (startbereit ab 06:00 Uhr), bis 06:00 Uhr (startbereit ab 18:00 Uhr) (etwa 1 kWh)' in fm_(fr_, m_) and '17:00' not in fm_(fr_, m_) for m_ in ('fernstart', 'start_planen'))
       and 'fertig bis 12:00 Uhr' in fm_(fr_[1:]) and all('fertig bis 17:00 Uhr' in fm_(x_) for x_ in ([], None, [{'ab': 'x', 'bis': '06:00'}], ['x'])), 'FRIST_SATZ_V1 Fristen je Tageszeit im Satz: %s' % fm_(fr_))
    dr_ = [{'ab': '06:00', 'bis': '12:00'}, {'ab': '12:00', 'bis': '18:00'}, {'ab': '18:00', 'bis': '06:00'}]
    pr(all(', fertig bis 06:00, 12:00 oder 18:00 Uhr (was zuerst kommt) (etwa 1 kWh)' in fm_(dr_, m_) and len(fm_(dr_, m_)) < 220 for m_ in ('fernstart', 'start_planen'))
       and ', fertig bis 06:00 oder 18:00 Uhr (was zuerst kommt)' in fm_([{'ab': '06:00', 'bis': '18:00'}, {'ab': '18:00', 'bis': '06:00'}])
       and ', fertig bis 06:00, 12:00 oder 17:00 Uhr (je nachdem, wann es startbereit ist)' in fm_([dr_[0], dict(dr_[1], bis='17:00'), dr_[2]]), 'FRIST_KURZ_V1 drei Fristen: ein kurzer Satz (%s)' % fm_(dr_))
    pr([_anmeldung_satz(dict(fs_g, ziel=dict(fs_g['ziel'], fertig_regeln=fr_)), x_) for x_ in ({}, {'frist': '2026-12-24T06:00:00+01:00'})] == ['Angemeldet.', 'Angemeldet, fertig bis 06:00 Uhr.'],
       'FRIST_SATZ_V1 mit Regeln nennt die Anmeldung nie die feste Uhrzeit')
    pr(_anmeldung_satz(fs_g, {'fertig_bis': '2026-12-20T17:00:00+01:00'}) == 'Angemeldet, fertig bis 17:00 Uhr.', 'SATZ_V5 Anmeldung auch bei fernstart')
    se_ = satz({'name': 'Trockner', 'schalten': {'art': 'schalter'}, 'ziel': {'art': 'einmal', 'modus': 'start_planen', 'fertig_bis': '18:00', 'start_erkennen': True}})
    pr('Von Hand gestartet' in se_, 'SATZ_V5 start_erkennen im Satz (%s)' % se_)
    ra_ = lambda n_, **k: dict({'name': 'W', 'vorlage': 'ww_waermepumpe', 'schalten': {'art': 'betriebsart', 'normal': n_, 'stufen': [{'id': 'wp', 'wert': 'heat_pump'}]}, 'leistung': {'w': [600]}, 'woraus': {'gern': {'absicht': True}},
        'ziel': {'art': 'temperatur_halten', 'fuehler': [{'id': 'w', 'entities': ['sensor.t']}], 'soll': 55, 'hysterese_k': 12}}, **k)
    r_ = [satz(x_) for x_ in (ra_('off'), ra_('off', wasser={'eigen_c': 50, 'eigen_k': 5}), ra_('off', wasser={'eigen_c': 50}, ziel={'art': 'absicht'}), ra_('eco'), ra_('off', vorlage='x'))]
    pr('In \u201eoff\u201c heizt sie nicht. Unter 45 \u00b0C heizt darum die App, auch ohne Sonne. F' + AE + 'llt die App aus, stellt Home Assistant sie auf \u201eheat_pump\u201c;' in r_[0] and 'Unter 45' in r_[1] and 'selbst 50' not in r_[1]
       and 'l' + AE + 'sst die App sie darum immer auf \u201eheat_pump\u201c; mit einem F' in r_[2] and 'Auf Vorrat' not in r_[2] and 'Auf Vorrat' in r_[1] and 'auch ohne Sonne' not in r_[2] and all(x_.endswith('Ohne Automatik bleibt sie auf \u201eoff\u201c.') for x_ in r_[:3]) and not [x_ for x_ in r_[3:] if 'heizt sie nicht' in x_],
       'RUHE_AUS_V1, RUHE_AUSFALL_V1 der Satz sagt, wer das Wasser warm h' + AE + 'lt, mit der App und ohne sie (%s)' % r_[:3])
    pr([ruhe_grenzen(None, 55, h_) for h_ in (12, 5, 0, None)] == [(45, 55), (50, 55), (54, 55), (50, 55)] and ruhe_grenzen({'eigen_c': 48, 'eigen_k': 4}, 60, 9) == (44, 48) and ruhe_grenzen(None, None, 5) == (None, None), 'RUHE_AUS_V1 Grenzen')
    # PUMPE_ERWARTET_V1 (A9): was der Zeitplan ueber ein Geraet sagt, das der Temperatur folgt
    up_ = lambda **k: {'vorlage': k.pop('vorlage', 'umwaelzpumpe'), 'name': 'U', 'ziel': dict({'art': 'waerme_verschieben', 'quelle': {'id': 'quelle'}, 'ziel': {'id': 'ziel'}, 'gefaelle_min_k': 5,
        'hoechstens': {'noetig': {'entity': None, 'vorgabe': 45}, 'gern': {'entity': None, 'vorgabe': 55}}}, **k.pop('ziel', {})),
        'woraus': {'noetig': {'immer': k.pop('immer', True)}, 'gern': dict({'absicht': True, 'wenn': [], 'ueberschuss': None}, **k)}}
    kalt_ = 'L' + AE + 'uft, wenn die kalte Seite unter 45 \u00b0C liegt und die warme Seite mindestens 5 Grad w' + AE + 'rmer ist'
    zk_ = lambda b_, z_: _freigabe({'schalten': {'kontakte': [{'ziel': 'u'}, {'ziel': z_}]}, 'leistung': {'w': [500, 1500]}, 'woraus': {'gern': {'ueberschuss': {'ein_w': [1650, 2200], 'bezug_zaehlt': b_}}}})[2]   # noqa: E731
    pr([zk_(*x_).split(' ab ')[1] for x_ in ((True, 'o'), (True, 'u'), (None, 'o'))] == [_mit(650, 'W'), _mit(1650, 'W'), _mit(1650, 'W')],
       'KONTAKT_EINZELN_V1 zwei Schalter mit eigenem Fuehler: der Satz nennt, ab wann der kleinere laeuft (%s)' % zk_(True, 'o'))
    ue_ = {'ein_w': [40], 'aus_w': [28], 'bezug_zaehlt': True}
    pr(erwartung(up_()) == kalt_ + '.', 'PUMPE_ERWARTET_V1 die Temperaturen, bei denen sie laeuft: %s' % erwartung(up_()))
    pr(erwartung(up_(ueberschuss=ue_)) == kalt_ + '. Bis 55 \u00b0C mit genug ' + UEBERSCHUSS + '.', 'PUMPE_ERWARTET_V1 mit Ueberschuss auch hoeher: %s' % erwartung(up_(ueberschuss=ue_)))
    pr(erwartung(up_(immer=False, ueberschuss=ue_)) == kalt_ + ', mit genug ' + UEBERSCHUSS + '. Bis 55 \u00b0C mit genug ' + UEBERSCHUSS + '.', 'PUMPE_ERWARTET_V1 nur mit Ueberschuss')
    pr(erwartung(up_(immer=False)).startswith('L' + AE + 'uft so nie: ') and 'ohne Freigabe l' + AE + 'uft es nie' in satz(up_(immer=False)), 'PUMPE_ERWARTET_V1 nur nach Plan heisst nie, denn der Plan sagt ihr nichts: %s' % satz(up_(immer=False)))
    r_ = erwartung(up_(ziel={'hoechstens': {'noetig': {'entity': 'input_number.t', 'vorgabe': 45}, 'gern': None}, 'gefaelle_min_k': {'entity': 'input_number.g', 'vorgabe': None}}))
    pr('unter der eingestellten Temperatur liegt' in r_ and 'genug w' + AE + 'rmer' in r_ and '45' not in r_, 'PUMPE_ERWARTET_V1 haengt die Grenze an einem Regler, steht keine Vorgabe da: %s' % r_)
    pr(erwartung(up_(ziel={'quelle': {'id': 'heizraum'}})).startswith('L' + AE + 'uft, wenn Ziel unter'), 'PUMPE_ERWARTET_V1 eigene Namen der Seiten')
    pr(all(erwartung(x) is None for x in (None, {}, {'vorlage': 'umwaelzpumpe', 'ziel': {'art': 'temperatur_halten'}}, 5, up_(vorlage='luefter_abwaerme'))), 'PUMPE_ERWARTET_V1 sonst nichts')
    pr('wenn der Plan es will' not in satz(up_()) and 'wenn der Plan es will bis 55' in satz(up_(ueberschuss=ue_)) and 'wenn der Plan es will bis 55' in satz(up_(vorlage='luefter_abwaerme')),
       'PUMPE_ERWARTET_V1 der Satz verspricht den Plan nur, wo er etwas sagt: %s' % satz(up_()))
    gl_ = {'name': 'L', 'ziel': {'art': 'waerme_verschieben', 'quelle': {'id': 'heizraum'}, 'ziel': {'id': 'dachboden'}, 'hoechstens': {'gern': 16}, 'gefaelle_min_k': 4},
           'woraus': {'gern': {'wenn': [{'text': 'Kreis heizt'}, {'text': 'Fest'}]}}, 'schutz': {'freigabe': {'text': 'X Manager aus'}, 'sperren': [{'text': 'Tor vermutet'}, {'text': 'Frost'}]}}
    pr(satz(gl_) == 'L bringt W\u00e4rme vom Heizraum nach Dachboden: wenn der Heizkreis l\u00e4uft oder bei Fest bis 16 \u00b0C \u2013 nur bei mindestens 4 Grad Unterschied. '
       'Nie bei: Automatik aus, Tor vermutlich offen, Frost.', 'BEDINGUNG_KLAR_V1 Satz: %s' % satz(gl_))
    k_ = grund_klartext('Laufzeit number.x_hb wird nach dem Umschalten nicht bedienbar -- naechster Versuch in 6 min')
    pr('Laufzeit' in k_ and '6 Minuten' in k_ and 'Konfigurieren' in k_, 'GERAET_RUECKFALL_V1 Grund: %s' % k_)
    pr(grund_klartext('gesperrt: Tor vermutet') == 'Gesperrt (Tor vermutlich offen)', 'BEDINGUNG_KLAR_V1 Grund: %s' % grund_klartext('gesperrt: Tor vermutet'))
    pr(all(isinstance(m, str) and isinstance(t, str) for m, t in GRUENDE) and len(set(m for m, _t in GRUENDE)) == len(GRUENDE), 'GRUENDE: eine Tabelle, jedes Muster einmal')
    sb_ = satz({'name': 'WW', 'ziel': {'art': 'temperatur_halten', 'fuehler': [], 'soll': 55, 'hysterese_k': 5},
                'schalten': {'art': 'betriebsart', 'normal': 'eco', 'stufen': [{'id': 'wp', 'wert': 'heat_pump'}, {'id': 'hs', 'wert': 'electric'}]}})
    pr('Betriebsart auf \u201eheat_pump\u201c, bei mehr \u00dcberschuss \u201eelectric\u201c; sonst gilt \u201eeco\u201c.' in sb_, 'SATZ_V4 Betriebsarten im Satz: %s' % sb_)
    pr('Betriebsart' not in satz({'name': 'WW', 'ziel': {'art': 'temperatur_halten', 'fuehler': [], 'soll': 55, 'hysterese_k': 5}, 'schalten': {'art': 'betriebsart', 'normal': 'eco', 'stufen': []}}),
       'SATZ_V4 ohne Stufen kein Satz zu Betriebsarten')
    s_ = satz({'name': 'Warmwasser', 'ziel': {'art': 'frist', 'alle_tage': 7, 'dauer_min': 120, 'kwh': 3, 'fertig_bis': '17:00'}, 'schalten': {'art': 'schalter'}})
    pr('alle 7 Tage' in s_ and '2 Stunden' in s_ and '3 kWh' in s_ and '17:00' in s_ and 'sonnigsten' in s_, 'FRIST_V1: Satz der Aufgabe mit Frist: %s' % s_)
    s_ = satz({'name': 'X', 'ziel': {'art': 'frist', 'alle_tage': {'entity': 'input_number.t', 'vorgabe': 3}, 'dauer_min': 30, 'kwh': 1, 'fertig_bis': '12:00'}}, {'input_number.t': '5'})
    pr('alle 5 Tage' in s_ and '30 Minuten' in s_, 'FRIST_V1: Verweis setzt den aktuellen Wert ein: %s' % s_)
    s_ = satz({'name': 'L', 'ziel': {'art': 'frist', 'alle_tage': 7, 'frueh_tage': 4, 'dauer_min': 120, 'kwh': 3, 'fertig_bis': '17:00', 'fuehler': 'sensor.ww', 'erledigt_c': 67}})
    pr('nach 4 Tagen' in s_ and '67' in s_ and 'erledigt' in s_ and 'sensor.' not in s_, 'FRIST_TEMP_V1: Satz mit fruehestens und Fuehler: %s' % s_)
    s_ = satz({'name': 'L', 'ziel': {'art': 'frist', 'alle_tage': 7, 'frueh_tage': 10, 'dauer_min': 120, 'kwh': 3, 'fertig_bis': '17:00'}})
    pr('nach 7 Tagen' in s_ and 'nach 10' not in s_, 'FRIST_TEMP_V1: fruehestens ueber der Spanne -> die Spanne im Satz: %s' % s_)
    gw_ = {'name': 'W\u00e4rmepumpe', 'ziel': {'art': 'absicht'}, 'schalten': {'art': 'wp', 'griffe': {'anheben': [{'entity': 'climate.t', 'plus': 3}]}}}
    s_ = satz(gw_)
    pr('angehoben' in s_ and 'gesperrt' not in s_ and 'Ladung' not in s_ and 'climate.' not in s_, 'SATZ_V7 WP_HA_V1: Waermepumpe nur anheben: %s' % s_)
    gw_['schalten']['griffe']['sperren'] = [{'entity': 'climate.t', 'plus': -5}]
    s_ = satz(gw_)
    pr('angehoben' in s_ and 'gesperrt' in s_ and 'Netzstrom' in s_, 'SATZ_V7 WP_HA_V1: Waermepumpe mit sperren: %s' % s_)
    gw_['schalten']['griffe']['leistung'] = [{'entity': 'number.t', 'wert': '$w', 'einheit': 'W'}]
    s2_ = satz(gw_)
    pr('Leistung' not in s_ and 'angehoben, ihre Leistung folgt der Sonne, und gesperrt' in s2_, 'SATZ_V11 WP_LEISTUNG_V1: %s' % s2_)
    gl_ = {'name': 'Heizstab', 'ziel': {'art': 'ueberschuss'}, 'schalten': {'art': 'leistung', 'entity': 'number.x'}, 'leistung': {'art': 'stufenlos', 'w': 3500}}
    s_ = satz(gl_)
    pr(s_.endswith('Die Leistung folgt dem PV-\u00dcberschuss, h\u00f6chstens 3500 W.') and 'number.' not in s_, 'SATZ_V8 LEISTUNG_V1: Satz der stufenlosen Leistung: %s' % s_)
    gl_['schalten'] = {'art': 'schalter'}
    pr('folgt dem' not in satz(gl_), 'SATZ_V8 ein Schalter bekommt den Satz nicht')
    for gr_, t_ in (('laeuft (gern, 1450 W)', 'L\u00e4uft mit 1450 W'), ('leistung: Mindestlauf bis 12:30; Leistung 0 W', 'L\u00e4uft mindestens bis 12:30 Uhr; jetzt 0 W'),
                    ('Probe: Stufe 1; Leistung 100 W', 'Test l\u00e4uft (Stufe 1); jetzt 100 W'), ('aus: Netzleistung unlesbar', 'Aus: die Netzleistung ist nicht lesbar'),
                    ('aus: Netzleistung aelter als 15 min', 'Aus: die Netzleistung ist \u00e4lter als 15 Minuten'),
                    ('aus: Entladung des Hausakkus unlesbar', 'Aus: die Leistung des Hausakkus ist nicht lesbar'),
                    ('aus: Entladung von Zusatzakku unlesbar', 'Aus: die Leistung von Zusatzakku ist nicht lesbar'),
                    ('aus: Entladeleistung von Hausakku fehlt in der Einrichtung', 'Aus: f\u00fcr Hausakku fehlt in der Einrichtung die Entladeleistung'),
                    ('aus: Einheit von number.stab fehlt', 'Aus: die Leistung hat in Home Assistant gerade keine Einheit (W, kW oder %)')):
        pr(grund_klartext(gr_, gl_) == t_, 'SATZ_V8 Klartext %s -> %s' % (gr_, grund_klartext(gr_, gl_)))
    print('SELBSTTEST %s: %d ok / %d FEHL' % (FASSUNG, ok, fehl))
    return 0 if fehl == 0 else 1


MUTANTEN = [
    ("    if dr is not None:   # DRAUSSEN_V1", '    if False:', 'DRAUSSEN_V1: die Grenze fehlt im Satz'),
    ("_d(g).get('vorlage') in ELEKTROHEIZUNG", "'heiz' in str(g).lower()", 'ELEKTROHEIZUNG_V1: nach dem Namen'),
    ("(r'FEHLER: Geraet nicht lesbar.*',", "(r'FEHLER: Geraet nie lesbar.*',", 'NICHTS_GESTELLT_V1: nicht erreichbar heisst Grundzustand'),
    (' or _wasser_satz(g, z, werte, N) or fn(', ' or fn(', 'SATZ_V20: Warmwasser wie ein Schalter'),
    ("    y = _d(w.get('hygiene'))\n", "    y = {}\n", 'SATZ_V20: Legionellen fehlen im Satz'),
    ("    if _d(g.get('schalten')).get('normal') == 'an':   # Elektroboiler", "    if False:   # Elektroboiler", 'SATZ_V20: Boiler wie die Waermepumpe'),
    ("    (r'laedt nach Plan', 'l' + AE + 'dt nach Plan'),   # WARMWASSER_PLAN_V1, vier Zeilen\n", '', 'SATZ_V20: Grund laedt nach Plan'),
    ('_waerme_satz(g, z, werte, N) or _wasser', '_wasser', 'SATZ_V11: Heizung wie ein Schalter'),
    ("    if _d(g.get('schalten')).get('art') == 'thermostat':\n", '    if False:\n', 'SATZ_V11: Thermostat wie der Raumfuehler'),
    ("('bis ' + _mit(t + p, GRAD_C))", "('bis ' + _mit(p, GRAD_C))", 'SATZ_V11: Vorheizen bis Soll plus'),
    ("[None, _nie(g, True)] if nur_zeit else", "[_grenzen(g, werte), _nie(g)] if nur_zeit else", 'V9: Zeitfenster am geplanten Start'),
    ("[] if _d(g.get('schalten')).get('art') == 'empfehlung' else", "", 'V9: Grenzen an der Empfehlung'),   # GERAET_SATZ_V1: jede Regel absichtlich kaputt -> --selbsttest rot (Lauf: --mutanten)
    ("    if _d(g.get('schalten')).get('art') != 'leistung':\n        return ''", "    if False:\n        return ''", 'SATZ_V8: jedes Geraet bekommt den Satz der stufenlosen Leistung'),
    ("', h%schstens %s' % (OE, _mit(w, 'W')) if w is not None", "'' if w is not None", 'SATZ_V8: hoechste Leistung fehlt'),
    (" if _l(G.get('leistung')) else '',   # WP_LEISTUNG_V1", " if False else '',   # WP_LEISTUNG_V1", 'SATZ_V11: Leistung folgt der Sonne'),
    ("    if _d(g.get('schalten')).get('art') == 'wp':   # SATZ_V7 WP_HA_V1", "    if False:   # SATZ_V7 WP_HA_V1", 'SATZ_V7: Waermepumpe ueber Griffe'),
    ("' und gesperrt, wenn sie keinen Netzstrom nehmen soll' if _l(G.get('sperren')) else ''", "' und gesperrt, wenn sie keinen Netzstrom nehmen soll' if _l(G.get('anheben')) else ''", 'SATZ_V7: sperren nur mit Griff'),
    ("    if SATZ_V2 and z.get('modus') == 'start_planen':\n", "    if False:\n", 'SATZ_V2 start_planen ohne eigenen Satz'),
    ("    return 'Angemeldet%s.' %", "    return None and 'Angemeldet%s.' %", 'SATZ_V2 Anmeldung fehlt im Satz'),
    ("        bits += _quellen_bits(gern)\n", "        pass\n", 'SATZ_V2 Quellen fehlen im Satz'),
    ("            t = GRUND_SONST if not ok else t\n", "            t = teil if not ok else t\n", 'GRUND_KLARTEXT Rueckfall zeigt den rohen Grund'),
    ("            if KLARTEXT_PROBE and teil.startswith(PROBE_AB):", "            if False:", 'KLARTEXT_PROBE_V1 abgelehnt im Grund'),
    ("        if ph == 'wartet':\n            hm", "        if False:\n            hm", 'KLARTEXT_PROBE_V1 wartet nennt die Pause'),
    ("        if ph == 'abgelehnt':\n            g = ", "        if False:\n            g = ", 'KLARTEXT_PROBE_V1 abgelehnt nennt den Grund'),
    ("            return (t.format(None, *[_gz(x)", "            return (t.format(None, *[str(x)", 'GRUND_KLARTEXT Zahlen nicht deutsch'),
    ("        elif tiefe == 0 and grund.startswith('; ', i):", "        elif grund.startswith('; ', i):", 'GRUND_KLARTEXT trennt in Klammern'),
    ("        z = _zahl(_aus_werten(v, werte))\n", "        z = None\n", 'werte werden nie eingesetzt'),
    ("        return z if z is not None else _zahl(v.get('vorgabe'))", "        return z", 'ohne werte keine Vorgabe'),
    ("        return '%d' % int(r)\n    return ('%.1f' % r).replace('.', ',')", "        return '%d' % int(r)\n    return '%.1f' % r", 'Dezimalpunkt statt Komma'),
    ("        elif p > 0:\n", "        elif p < 0:\n", 'Vorladen faellt weg'),
    ("    for s in _l(sz.get('sperren')):\n", "    for s in _l(sz.get('sperren'))[:1]:\n", 'nur die erste Sperre'),
    ("else bedingung_klar(x)\n", "else str(x)\n", 'BEDINGUNG_KLAR_V1: Grund roh'),
    ("    return BEDINGUNG_WENN.get(t) or 'bei '", "    return 'bei '", 'BEDINGUNG_KLAR_V1: bei Heizkreis laeuft'),
    ("    if t.endswith(' Manager aus'):", "    if False:", 'BEDINGUNG_KLAR_V1: Name des alten Schalters'),
    ("        t.append(bedingung_klar(_text(sz['freigabe'].get('text'))) or 'Freigabe aus')", "        pass", 'Freigabe-Schalter fehlt im Satz'),
    ("            return RUECKFALL % N\n", "            fn = _ueberschuss\n", 'unbekannte Art ohne Rueckfall'),
    ("    except Exception:   # noqa: BLE001 -- Anzeige: nie werfen\n        return RUECKFALL % N",
     "    except ValueError:   # noqa: BLE001 -- Anzeige: nie werfen\n        return RUECKFALL % N", 'wirft bei kaputtem Block'),
    ("    return n[:NAME_MAX] if n else NAME_SONST", "    return n if n else NAME_SONST", 'Name ungekuerzt'),
    ("            t.append('l' + AE + 'uft mindestens %s am St' % _mit(ml, 'Minuten') + UE + 'ck')", "            pass", 'Mindestlauf fehlt'),
    ("        ut = 'nur mit %s ab %s' % (UEBERSCHUSS, _mit(ein[0], 'W')) if ein else 'nur mit ' + UEBERSCHUSS",
     "        ut = 'nur mit Ueberschuss'", 'Wort nicht aus der Wortliste'),
    ("        if 'akku_reserve' in w:\n", "        if 'akku_reserve' in z:\n", 'WP: Akku-Untergrenze fehlt'),
    ("        teile.append('immer ' + _bis(hn))", "        teile.append('immer ' + _bis(hg))", 'Waerme verschieben: falsche Grenze'),
    ("    g = _ohne_plan(g) if _plan_schweigt(g) else g\n", "", 'PUMPE_ERWARTET_V1: der Satz verspricht den Plan'),
    ("isinstance(v, dict) and v.get('entity') else wert(v)", "False else wert(v)", 'PUMPE_ERWARTET_V1: Vorgabe statt Regler'),
    ("        if not immer and not womit:\n", "        if False:\n", 'PUMPE_ERWARTET_V1: laeuft nie bleibt ungesagt'),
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
