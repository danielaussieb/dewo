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

FASSUNG = 'GERAET_SATZ_V31'   # V31 (Paket 78, 01.01.2027): AKKU_ZUERST_V1. V30 (Paket 77, 01.01.2027): STECKER_AUS_V1, SMART_STEHT_V1, URLAUB_STILL_V1, FUEHLER_REGT_V1. V29 (Paket 76, 31.12.2026): Foerderrichtung in Laiensprache. V28 (Paket 72, 31.12.2026): THERMOSTAT_SPERRE_V1. V27 (Paket 70, 30.12.2026): EINGESCHALTET_V1. V26 (Paket 67, 29.12.2026): HEIZSTAB_FREIGABE_V1. V25 (Paket 63, 27.12.2026): Elektroheizung. V24 (Paket 62, 26.12.2026): SMARTSTART_V1. V23 (Paket 61): VORAUS_FEHLT_V1. V22 (Paket 60): RUHE_AUSFALL_V1. V21 (Paket 58): WARMWASSER_PLAN_V1. V20 (Paket 55, 25.12.2026): ROHFEHLER_V1 (kein "Regel des Geraets" mehr, wenn der Grund unbekannt ist). V19 (Paket 53, 25.12.2026): EVCC_FENSTER_V1 (Saetze der Waermepumpe ueber evcc), FRIST_KURZ_V1 (drei Fristen am Tag kurz genannt), KONTAKT_EINZELN_V1, GERAET_RUECKFALL_V1. V18 (Paket 52, 24.12.2026): ANSAGE_TEXT_V1 (derselbe Satz fuer Start und neuen Wert). V17 (Paket 51, 24.12.2026): PUMPE_ERWARTET_V1 (wann die Umwaelzpumpe laeuft), FRIST_LUECKE_V1. V16 (Paket 50, 24.12.2026): GEMEINSAM_TEXT_V1 (ein fertiger Satz ersetzt den Grund), SATZ_WERT_V1 (die Untergrenze des Akkus steht als Mindestwert da). V15 (Paket 49, 24.12.2026): NUR_ZEIGEN_V1. V14 (Paket 48, 24.12.2026): FRIST_SATZ_V1 (der Satz nennt die Fristen je Tageszeit), Gruende im Urlaub und bei jetzt starten. V13 (Paket 48, 24.12.2026): BEDINGUNG_KLAR_V1 (kurze Texte von Bedingungen und Orte als Satz). V12 (Paket 47, 24.12.2026): START_ANGESAGT_V1 (Start der Waermepumpe ueber evcc wird angesagt). SATZ_V11 STROMHEIZUNG_V1 (22.12.2026): Nachtspeicher, Heizung mit Raumfuehler, Thermostat; WP_LEISTUNG_V1 (23.12.2026): die Leistung der Waermepumpe folgt der Sonne. SATZ_V10 NAME_KLAR_V1 (22.12.2026, Paket 44): Namen mit Umlauten, eine Stelle fuer alle Anzeigen; SATZ_V9 GEPLANT_FRAGEN_V1 (22.12.2026): wo die Steuerung nur die Startzeit plant (Start planen, Fernstart) oder nur empfiehlt, nennt der Satz keine Zeitfenster und Grenzen -- der Treiber haelt dort nie eine ein; Freigabe aus heisst dort: sie mischt sich nicht ein. SATZ_V8 LEISTUNG_V1 (21.12.2026, Paket nach 38): Satz und Klartext fuer die stufenlose Leistung, Netz und Hausakku als Gegenrechnung; SATZ_V7 WP_HA_V1 (20.12.2026, Paket 29): Satz fuer die Waermepumpe ueber Griffe (anheben/sperren); SATZ_V6 AKKU_HA_V1 (20.12.2026, Paket nach 28): Satz fuer ziel absicht (Hausakku ueber die Griffe seiner Integration); SATZ_V5 HAUSHALT_START_V1 (20.12.2026): Satz fuer modus fernstart, Start erkennen, Klartext der Fernstart-Gruende; SATZ_V4 BETRIEBSART_V1 (20.12.2026, Paket 24): ein Satz zu den Betriebsarten; SATZ_V3 KLARTEXT_PROBE_V1 (17.12.2026, Bau 3 Nacht); SATZ_V2 GRUND_KLARTEXT_V1 (15.12.2026, Paket 13); V1 (14.12.2026, Paket 11)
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
    return '%s darf heizen, solange die App ihn nicht sperrt. Sie sperrt ihn, solange Auto oder W\u00e4rmepumpe den Sonnenstrom brauchen, und im Urlaub bis kurz vor der R\u00fcckkehr%s. Ohne Plan bleibt er freigegeben. F\u00e4llt Home Assistant aus, w\u00e4hrend er gesperrt ist, bleibt er gesperrt, bis es wieder l\u00e4uft.' % (
        N, '' if _d(g.get('schutz')).get('akku_zuerst') is False or not _d(g.get('leistung')).get('messung') else ', und wenn er dem Hausakku den Strom wegnimmt, solange das Wasser warm genug ist')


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
    if (q, zz) == ('Quelle', 'Ziel'):   # ohne Orte heissen sie nach ihrer Aufgabe, wie die Fragen der Einrichtung
        return '%s bringt W%srme von der warmen zur kalten Seite: %s %s %s.' % (N, AE, ', '.join(teile), STRICH, u)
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
    (r'gesperrt: der Akku kommt zuerst', 'gesperrt: der Akku kommt zuerst'),   # AKKU_ZUERST_V1
    (r'darf heizen, der Wechselrichter regelt', 'darf heizen, der Wechselrichter regelt'),   # HEIZSTAB_FREIGABE_V1
    (r'laedt nach Plan', 'l' + AE + 'dt nach Plan'),   # WARMWASSER_PLAN_V1, vier Zeilen
    (r'bleibt an', 'bleibt an'),
    (r'heizt gegen Legionellen bis ' + GRUND_N + ' Grad', 'heizt gegen Legionellen bis {1} ' + GRAD_C),
    (r'Wasser ' + GRUND_N + r' Grad -- heizt bis ' + GRUND_N + ' Grad', 'das Wasser hat nur noch {1} ' + GRAD_C + ' ' + STRICH + ' heizt bis {2} ' + GRAD_C),
    (r'Urlaub: Fuehler liefert keine Temperatur -- bleibt aus', 'bleibt aus: niemand ist da, und der F' + UE + 'hler meldet keine Temperatur'),
    (r'Fuehler liefert keine Temperatur -- wartet', 'bleibt aus: der F' + UE + 'hler meldet gerade keine Temperatur, nach zehn Minuten heizt sie trotzdem'),
    (r'Fuehler liefert keine Temperatur -- bleibt an', 'bleibt an: der F' + UE + 'hler meldet keine Temperatur'),
    (r'Fuehler liefert keine Temperatur -- heizt nicht hoeher', 'heizt nicht h\u00f6her: der F' + UE + 'hler meldet keine Temperatur'),
    (r'Fuehler ruehrt sich nicht -- heizt nicht hoeher', 'heizt nicht h\u00f6her: der F' + UE + 'hler zeigt seit Stunden denselben Wert'),   # FUEHLER_REGT_V1
    (r'heizt auf ' + GRUND_N + ' Grad', 'heizt auf {1} ' + GRAD_C),
    (r'heizt auf ' + GRUND_N + r' Grad \(Urlaub\)', 'Urlaub: heizt nur bis {1} ' + GRAD_C),   # URLAUB_ALLE_V1
    (r'Urlaub: Soll-Temperatur auf ' + GRUND_N + ' Grad gesenkt', 'Urlaub: eingestellte Temperatur auf {1} ' + GRAD_C + ' gesenkt'),
    (r'heizt vor auf ' + GRUND_N + ' Grad', 'g' + UE + 'nstige Stunde ' + STRICH + ' heizt vor auf {1} ' + GRAD_C),
    (r'Raumfuehler ruehrt sich nicht -- heizt nicht', 'heizt nicht: der F' + UE + 'hler im Raum zeigt seit Stunden denselben Wert'),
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
    (r'aus: Netzleistung steht seit ueber (\d+) min still', 'aus: die Netzleistung zeigt seit ' + UE + 'ber {1} Minuten denselben Wert'),   # FUEHLER_REGT_V1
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
    (r'Sperrschalter nicht lesbar: (.+) -- wartet bis sp(?:ae|' + AE + r')testens (\d\d:\d\d)', 'Sperrschalter nicht lesbar ' + STRICH + ' wartet, startet sp' + AE + 'testens um {2} Uhr'),
    (r'Sperrschalter nicht lesbar: .*', 'der Sperrschalter ist nicht lesbar ' + STRICH + ' es gilt die eigene Soll-Temperatur'),
    (r'Sperre unlesbar .*', 'eine Sperre ist nicht lesbar ' + STRICH + ' es gilt die eigene Soll-Temperatur'),
    (r'aus von Hand: (.+) -- startet nicht', 'Sperrschalter steht auf Aus ' + STRICH + ' startet erst, wenn er wieder auf An steht'),   # SPERR_WARTET_V1
    (r'gesperrt: (.+) -- startet nicht', 'gesperrt ({1}) ' + STRICH + ' startet erst danach'),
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
    (r'\w+: Hand ruht, bleibt aus', 'die Steckdose ist von Hand aus ' + STRICH + ' sie bleibt aus, bis du sie wieder einschaltest'),   # STECKER_AUS_V1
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
    (r'eingeschaltet, wartet auf SmartStart', 'Ger' + AE + 't eingeschaltet ' + STRICH + ' die App startet jetzt das gew' + AE + 'hlte Programm'),   # SMART_EIN_V1
    (r'auf SmartStart bis ' + GRUND_HM + r' eingestellt, die App kann es gerade nicht starten', 'auf SmartStart eingestellt ' + STRICH + ' ist am Ger' + AE + 't Start gedr' + UE + 'ckt, startet es sp' + AE + 'testens um {1} Uhr selbst; fr' + UE + 'her starten kann die App es gerade nicht'),   # SMART_STEHT_V1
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
    (r'sperren nicht stellbar: Frost \(.*ihr Strom aus, nicht durch die App.*', 'am Schalter ist ihr Strom aus ' + STRICH + ' bei Frost arbeitet dann auch ihr Frostschutz nicht'),
    (r'sperren nicht stellbar: Frost \(draussen ' + GRUND_N + r' Grad\), .*', 'drau' + SZ + 'en {1} ' + GRAD_C + ' ' + STRICH + ' sie beh' + AE + 'lt ihren Strom, sonst fiele ihr Frostschutz aus'),   # FROST_STROM_V1
    (r'sperren nicht stellbar: Frost \(.*', 'Au' + SZ + 'entemperatur unbekannt ' + STRICH + ' sie beh' + AE + 'lt ihren Strom, damit ihr Frostschutz arbeiten kann'),
    (r'gesperrt ohne Griff sperren -- .*', 'der Plan braucht sie gerade nicht ' + STRICH + ' sie arbeitet von selbst'),
    (r'(?:ABGELEHNT|frei nicht mehr stellbar|sperren nicht stellbar|nicht stellbar): .*', 'l' + AE + 'sst sich gerade nicht wie geplant stellen'),
    (r'Laufzeit \S+ wird nach dem Umschalten nicht bedienbar -- naechster Versuch in (\d+) min', 'das Ger' + AE + 't nimmt die Laufzeit nicht an ' + STRICH + ' n' + AE + 'chster Versuch in {1} Minuten, unter Konfigurieren geht es auch ohne'),   # GERAET_RUECKFALL_V1
    (r'\S+ wird nach dem Umschalten nicht bedienbar -- naechster Versuch in (\d+) min', 'das Ger' + AE + 't nimmt den Wert nicht an ' + STRICH + ' n' + AE + 'chster Versuch in {1} Minuten'),
    (r'von Hand eingeschaltet -- gilt bis ' + GRUND_HM, 'von Hand eingeschaltet ' + STRICH + ' dabei bleibt es bis {1} Uhr, dann gilt wieder der Plan'),   # HAND_EIN_V1
    (r'von Hand hoeher gestellt -- gilt bis ' + GRUND_HM, 'von Hand h\u00f6her gestellt ' + STRICH + ' dabei bleibt es bis {1} Uhr, dann gilt wieder der Plan'),
    (r'von Hand verstellt -- gilt bis ' + GRUND_HM, 'von Hand verstellt ' + STRICH + ' die Steuerung wartet bis {1} Uhr'),   # HAND_BIS_V1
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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/geraet_satz_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest', 'mutanten', 'MUTANTEN'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'geraet_satz', name)


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(__getattr__('selbsttest')())
    if '--mutanten' in sys.argv:
        sys.exit(__getattr__('mutanten')())
    if '--zeige' in sys.argv:
        i = sys.argv.index('--zeige')
        p = sys.argv[i + 1] if len(sys.argv) > i + 1 else os.path.join(WURZEL, 'anlage', 'anlage.json')
        for d in _l(_d(json.load(open(p, encoding='utf-8'))).get('dinge')):
            if isinstance(_d(d).get('geraet'), dict):
                print(satz(d['geraet']).encode('ascii', 'backslashreplace').decode())
        sys.exit(0)
    print(__doc__)
    sys.exit(2)
