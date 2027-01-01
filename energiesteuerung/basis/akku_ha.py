# -*- coding: ascii -*-
"""basis.akku_ha -- AKKU_HA_V1 (20.12.2026, Paket nach 28, Bauform doku claude/BAU_2026-12-70_AKKU_HA.md): der Hausakku eines fremden Standorts
ueber die Entities seiner Hersteller-Integration in Home Assistant (number, select, switch) -- Steller ha_profil am Stellweg hausakku.

Ein Geraet (anlage.json dinge[].geraet, Fassung GERAET_V1) mit schalten.art 'akku' und stellweg 'hausakku'. Der Geraete-Treiber
(basis/treiber_geraet.py --alle) fuehrt es wie jedes Geraet mit Steller ha_profil (App, Stellweg-Test, Schreibtor, Schutz ohne App), nur die
Regel ist hier: das Wort der Absicht (ABSICHT_V1 hausakku: frei | halten | nicht_laden | laden mit den Zusaetzen entladen_max_w, laden_max_w,
ladeleistung_w) wird in GRIFFE uebersetzt. Ein Griff ist eine Faehigkeit des Geraets, eine Liste von Setzungen {entity, wert[, einheit, nenn_w,
spannung_v]} -- wert eine feste Zahl/Option/on|off oder '$w' (die Leistung der Zeile in W, in die Einheit der Entity umgerechnet):
  halten           entladen_max_w == 0     (Entladen sperren: Entladegrenze 0, Modus 'hold', Min-SoC hoch ...)
  entladen_grenze  entladen_max_w  > 0     ($w = Entladegrenze)
  nicht_laden      laden_max_w == 0        (Laden sperren)
  laden_grenze     laden_max_w  > 0        ($w = Ladegrenze)
  netzladen        ladeleistung_w          ($w = Ladeleistung aus dem Netz; Modus + Leistung)
Fehlt der noetige Griff, lehnt der Treiber die Zeile ab (Rahmen: ABGELEHNT, Normalzustand) -- nie ein stiller Ersatz; der Verteiler (V152
AKKU_KANN_V1) plant nur, was die Griffe koennen. Zwei aktive Griffe mit verschiedenem Ziel an derselben Entity: abgelehnt.
Normalzustand 'frei': jede Entity, die wir gestellt haben, geht auf ihren Grundwert (basis) zurueck -- den Wert, der vor unserer ersten Aenderung
stand (je Entity einmal gemerkt, im Zustand und in der Ablage akku_basis.json). Eine Entity, die wir nie gestellt haben, fassen wir nie an.
Einheit von '$w' (AKKU_EINHEIT_V1): die Einheit der Setzung, sonst unit_of_measurement der Entity; beide da und verschieden -> abgelehnt.
  W, kW, MW ueber basis.norm.umrechnen; '%' = Anteil der Nennleistung (nenn_w der Setzung, Pflicht); 'A' = W / spannung_v (Pflicht).
  Gerundet zur sicheren Seite: abgerundet auf step (Vorgabe 1), gegen min/max der Entity: unter min oder ueber max -> abgelehnt (nie gekappt).
Hand: steht an einer von uns gestellten Entity ein anderer Wert als unserer (und nicht der gerade verlangte), vergisst der Treiber diese
  Entity (ihr Wert ist jetzt der des Menschen) und meldet Hand -> der Rahmen pausiert hand_pause_s (schutz.hand_min, Vorgabe 15 min).
Herzschlag (HERZSCHLAG_V1 wie TREIBER_ENTITY): jeder gestellte Nicht-Grundwert traegt bis = jetzt + ablauf_s (schutz.ablauf_s, Vorgabe 900 s),
  je Lauf erneuert; Laufluecke -> Nachsorge stellt den Grundwert, dieselbe Zeile stellt danach nicht wieder. MOTOR_STOPP_V1, TEST_SPERRE_V1,
  RUECKZUG_V1 (mit Karenz) und FREMD_HA_V1 (ha_regel) wie der Geraete-Treiber.
GRIFF_MODUS_V1 (22.12.2026): ein Text an climate/water_heater ist die Betriebsart (Zustand, set_hvac_mode/set_operation_mode), eine Zahl die Soll-Temperatur.
  Beides an derselben Entity traegt eigene Merker: der Schluessel der Betriebsart ist '<entity>@modus' (schluessel, eid_von); nur fuer die Waermepumpe.
KNOPF_V1 (22.12.2026, Sofar ueber SolaX-Modbus: ohne "Update" nimmt der Wechselrichter die Zahlen nicht): eine Setzung {entity: button.x, wert: 'press'} wird nach
  jeder geaenderten Zahl desselben Griffs gedrueckt, vor der Betriebsart und auch beim Zurueckstellen. Ein offener Druck steht im Zustand (g_knopf) und wird nachgeholt.
SPAET_V1 (22.12.2026, Homevolt, SolarEdge): eine Einstellung, die erst nach dem Umschalten eines Nachbarn im selben Griff da ist (Auswahl, Schalter = Oeffner), ist
  vorher kein Fehler, wenn der Oeffner in der Liste VOR ihr steht. Gestellt wird dann Schritt fuer Schritt, jeder bestaetigt; zurueck in umgekehrter Reihenfolge, der Oeffner zuletzt. Geht es SPAET_AUF_S lang
  nicht, geht der Oeffner fuer SPAET_SPERRE_S zurueck (Status FEHLER). Was vorher keinen Wert hatte ('unknown'), hat keinen Grundwert und bleibt stehen.
WIRKUNG_V1 (22.12.2026): steht 'halten' oder 'nicht_laden' WIRKUNG_NACH_S lang und die gemessene Leistung des Akkus (Rollen akku.entlade_w, akku.lade_w) folgt
  nicht, ist der Status FEHLER -- ein Griff, der nichts tut, faellt auf.
Schutz des Stellwegs (Katalog hausakku): netzladen_gesperrt_bei_wp (Rolle wp.sg4 'on' oder unlesbar), _bei_auto (Rolle auto.laedt 'on' oder
  unlesbar), _ohne_ladestand (Rolle akku.soc fehlt oder keine Zahl) -- nur fuer Zeilen mit ladeleistung_w; totmann_je_fenster im Geraet.
Schutz ohne App (Integration, GESICHT AKKU_SCHUTZ_V1): der Kanal traegt basis {entity: Grundwert} und stellt_hier {entity: Wert} unserer
  Nicht-Grundwerte -- schweigt die App, stellt die Integration jede noch stehende Entity auf ihren Grundwert.
Schreibreihenfolge: erst die Ruecknahmen (in umgekehrter Griff-Reihenfolge), dann die neuen Werte in Griff-Reihenfolge (Leistung vor Modus).
Schalter AKKU (Rueckweg: sed -i 's/^AKKU = True/AKKU = False/' basis/akku_ha.py -> ein Geraet mit art akku endet mit FEHLER, stellt nichts).
Aufruf: python3 -B ~/basis/akku_ha.py --selbsttest | --mutanten     (ohne Netz, nur Temp-Ordner)
"""
import datetime as dt
import itertools
import json
import math
import os
import re
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from basis import anschluss   # noqa: E402
from basis import treiber as rahmen   # noqa: E402

FASSUNG = 'AKKU_HA_V1'
AKKU = True
ART = 'akku'
STELLWEG = 'hausakku'
GRIFFE = ('halten', 'entladen_grenze', 'nicht_laden', 'laden_grenze', 'netzladen')
ZUSAETZE = ('entladen_max_w', 'laden_max_w', 'ladeleistung_w')
AUSKUNFT = ('auto_budget_kwh', 'auto_hart_pct', 'auto_status', 'auto_stand', 'auto_soc_pct', 'auto_version')   # Stellweg-Zusatz: nur Auskunft
DOMAINS = {'number': 'zahl', 'input_number': 'zahl', 'select': 'auswahl', 'input_select': 'auswahl', 'switch': 'schalter', 'input_boolean': 'schalter'}
ABLAUF_S_VORGABE = 900.0
HAND_PAUSE_S_VORGABE = 900.0
ZURUECK_WARTE_S = 10.0
TOL = 1e-6
BASIS_DATEI = 'akku_basis.json'
BASIS_FASSUNG = 'AKKU_BASIS_V1'
ROLLEN = (('soc', 'akku.soc'), ('wp', 'wp.sg4'), ('auto', 'auto.laedt'))
ROLLEN_NETZ = (('netz', 'netz.w'), ('lade', 'akku.lade_w'), ('entlade', 'akku.entlade_w'))   # ANSCHLUSS_V1: nur gelesen, wenn der Standort eine Grenze am Hausanschluss hat
ROLLEN_MESS = (('entladen', 'akku.entlade_w'), ('laden', 'akku.lade_w'))   # WIRKUNG_V1
WAECHTER_PFLICHT = True   # AKKU_WAECHTER_V1: Netzladen nur, solange <ordner>/waechter.json frisch ist und akku AKKU_SCHUTZ_V1 traegt (die Integration stellt
# ohne App jede eigene Entity auf ihren Grundwert). Rueckweg: sed -i 's/^WAECHTER_PFLICHT = True/WAECHTER_PFLICHT = False/' basis/akku_ha.py -- nie ohne Grund:
# ohne Waechter bliebe ein Netzladen nach einem Ausfall der App stehen (number-Entities laufen nie von selbst ab).
WAECHTER_FRISCH_S = 180.0   # wie treiber_evcc: die Integration fragt je 30 s, der Motor schreibt hoechstens je 60 s
WAECHTER_AKKU = 'AKKU_SCHUTZ_V1'
MODUS = '@modus'   # GRIFF_MODUS_V1
MODUS_DIENST = {'climate': ('set_hvac_mode', 'hvac_mode', 'hvac_modes'), 'water_heater': ('set_operation_mode', 'operation_mode', 'operation_list')}   # (Dienst, Feld, Attribut der Auswahl)
KNOPF_DOMAINS = ('button', 'input_button')   # KNOPF_V1
KNOPF_WERT = 'press'
DRUCK_LESEN = True   # DRUCK_LESEN_V1 (Sofar am WLAN-Stick LSE-3): der Knopf meldet einen Fehler, obwohl der Befehl im Geraet ankam. Traegt seine Setzung nachlesen_s, zeigen die Zahlen
# daneben nach dieser Zeit wieder, was im Geraet steht: steht dort das Verlangte, gilt der Druck; sonst gehen Zahlen und Druck noch einmal hinaus. Vorher wechselt die Betriebsart nie.
# Rueckweg: sed -i 's/^DRUCK_LESEN = True/DRUCK_LESEN = False/' basis/akku_ha.py -- dann zaehlt nur ein Druck ohne Fehler
GERAET_RUECKFALL = True   # GERAET_RUECKFALL_V1 (Sungrow, Externes EMS): eine Setzung mit ablauf true ist die Laufzeit der Betriebsart davor -- laeuft sie ab, geht das Geraet von selbst in den
# Normalbetrieb, auch wenn App, Home Assistant und Rechner tot sind. Sie wird gesendet und alle erneuern_s Sekunden erneuert, nie verglichen, nie gemerkt, nie zurueckgestellt.
# Rueckweg: in der Einrichtung unter Konfigurieren die Einstellungen selbst waehlen; GERAET_RUECKFALL = False lehnt solche Griffe ab
ABLAUF_VERSUCH_S = 17.0   # so lange wird die erste Laufzeit nach dem Umschalten versucht: die Integration nimmt sie erst, wenn sie die neue Betriebsart gelesen hat, das Geraet gibt 20 s
ABLAUF_SPERRE_S = 900.0
EIGEN_KANAL = True   # EIGEN_KANAL_V1: fehlen zustand.json und akku_basis.json, nennt der eigene letzte Bericht (kanal.json), was von uns steht. Rueckweg: sed -i 's/^EIGEN_KANAL = True/EIGEN_KANAL = False/' basis/akku_ha.py -- dann gilt der stehende Wert wieder als fremd
SPAET = True   # SPAET_V1. Rueckweg: sed -i 's/^SPAET = True/SPAET = False/' basis/akku_ha.py -- dann ist jede unlesbare Einstellung ein Fehler
SPAET_S = 11.0          # so lange wartet ein Lauf insgesamt auf die Schritte
SPAET_AUF_S = 300.0     # so lange darf ein Oeffner offen stehen, ohne dass der Rest folgt
SPAET_SPERRE_S = 900.0
LADEGRENZE_RUHIG = True   # LADEGRENZE_RUHIG_V1 (25.12.2026): die Ladegrenze folgt nicht jeder kleinen Aenderung des Plans -- manche Wechselrichter schreiben jede Einstellung in ihren
# dauerhaften Speicher (Sofar: typisch 100000-mal). Rauf ab 300 W und 10 %, runter ab 500 W und 30 %; auf 0, auf frei und neben Netzladen immer (seit LADEGRENZE_HALT_V1 aber fruehestens nach 30 min). Rueckweg: sed -i 's/^LADEGRENZE_RUHIG = True/LADEGRENZE_RUHIG = False/' basis/akku_ha.py
RUHIG_RAUF, RUHIG_RUNTER = (300.0, 0.1), (500.0, 0.3)   # (W, Anteil der stehenden Grenze); rauf enger: zu wenig Laden kostet an einer Einspeisegrenze Strom, zu viel nur ein wenig Schonung
RUHIG_HALT_S = 1800.0   # LADEGRENZE_HALT_V1 (26.12.2026): so lange steht eine Ladegrenze mindestens. Mit wechselnden Wolken aendert jeder Plan seine Meinung (300 W, gesperrt, frei): am sonnigen Junitag
# 57 Wechsel am Geraet. Netzladen, alles beim Entladen und jeder Rueckzug auf den Grundwert gelten weiter sofort. Rueckweg: sed -i 's/^RUHIG_HALT_S = 1800.0/RUHIG_HALT_S = 0.0/' basis/akku_ha.py
NIE_GESTELLT_S = 600.0  # ein Grundwert ohne angekommene Sendung wird so lange nach dem letzten Versuch vergessen (sonst ueberschreibt er spaeter einen Wert des Menschen)
EIGEN_MERK = True   # EIGEN_MERK_V1 (01.01.2027, frischer Blick 16 und 17): steht an einer Einstellung ploetzlich ein fremder Wert, vergisst die App nicht mehr, was sie dort gestellt hatte und
# was vorher galt. Steht ihr Wert wieder da (Home Assistant zeigte kurz den alten Zustand; ein Thermostat mit Tag- und Nachtprogramm ist wieder im ersten), ist es ihrer, mit dem alten
# Grundwert. Vorher galt der eigene Wert dann als der des Menschen: eine ausgeschaltete Waermepumpe blieb fuer immer aus, und "um 5 Grad absenken" zog jeden Tag weitere 5 Grad ab.
# Rueckweg: sed -i 's/^EIGEN_MERK = True/EIGEN_MERK = False/' basis/akku_ha.py, dazu an Thermostaten mit Zeitprogramm HAND_EIN = False in basis/wp_ha.py
EIGEN_LANG_S = 8 * 86400.0   # so lange gilt unsere Zahl im anderen Zeitprogramm des Geraets: auch in einem, das nur einmal in der Woche laeuft
EIGEN_PAARE = 8
HAND_LUECKE_S = 900.0
FACH_NAME, FACH_NICHT, FACH_WAHL, FACH_N = 'program(me|m)?(_name|_mode)?$', 'next|last|prev|default|start|end', 'preset ', 12   # so heisst das Attribut mit dem laufenden Zeitprogramm
FACH_HAND = 'manu|hold|overrid|forced|tempor|veto|none'   # so heisst das Programm, in das ein Geraet wechselt, wenn jemand stellt, und das manchmal das normale ist: aus ihm allein folgt nicht, dass die Temperatur haelt
FACH_KURZ_S, FACH_RUHE_S, FACH_UHR_MIN, FACH_WERTE = 600.0, 300.0, 30, 6   # so schnell zeigt Home Assistant, was wir gestellt haben; so lange zeigt es nach einem Wechsel hoechstens noch den Wert des vorigen Programms
WIRKUNG = True   # WIRKUNG_V1. Rueckweg: sed -i 's/^WIRKUNG = True/WIRKUNG = False/' basis/akku_ha.py
WIRKUNG_NACH_S = 300.0   # so lange steht der Griff mindestens, bevor die Messung zaehlt
WIRKUNG_W = 300.0        # darunter gilt der Akku als ruhig (Ruheverbrauch, Regelabweichung)
WIRKUNG_ALT_S = 300.0    # aelter gemeldet zaehlt die Messung nicht
UNLESBAR = ('unavailable', 'unknown', '', None)
SOLL_DOMAINS = ('climate', 'water_heater')   # GRIFF_SOLL_V1 (WP_HA_V1): Soll-Temperatur als Zahl (Attribut temperature, Dienst set_temperature) -- nur
# fuer Griffe der Waermepumpe (basis/wp_ha.py); griffe() des Akkus kennt sie nicht (DOMAINS), lesen und schreiben koennen sie hier fuer beide.


def _zahl(v):
    if isinstance(v, bool) or v is None:
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _state(W, eid):
    z = (W or {}).get(eid)
    return z.get('state') if isinstance(z, dict) else None


def _attr(W, eid, a):
    z = (W or {}).get(eid)
    return ((z.get('attributes') or {}) if isinstance(z, dict) else {}).get(a)


def eid_von(k):
    """GRIFF_MODUS_V1: Schluessel -> entity_id"""
    return str(k).split('@', 1)[0]


def ist_modus(k):
    return isinstance(k, str) and k.endswith(MODUS)


def ist_knopf(eid):
    return isinstance(eid, str) and eid.split('.', 1)[0] in KNOPF_DOMAINS


def schluessel(s):
    """GRIFF_MODUS_V1: der Schluessel einer Setzung -- die Entity, an climate/water_heater mit einem Text die Betriebsart"""
    e, w = s['entity'], s.get('wert')
    return e + MODUS if e.split('.', 1)[0] in SOLL_DOMAINS and isinstance(w, str) and _zahl(w) is None else e


def domain_art(eid):
    if ist_modus(eid):   # GRIFF_MODUS_V1
        return 'auswahl' if eid.split('.', 1)[0] in SOLL_DOMAINS else None
    return DOMAINS.get(str(eid).split('.', 1)[0]) if isinstance(eid, str) and '.' in eid else None


# ---------------- rein: Griffe ----------------
def griffe(g):
    """-> (griffe {name: [setzung]}, fehler [text]) aus schalten.griffe; rein. Eine Setzung: entity mit bekannter Domain, wert (Zahl, Text oder
    '$w'), '$w' nur an einer Zahl-Entity; an einem Schalter wert 'on'|'off'. Eine Entity in zwei Griffen ist erlaubt (Fronius: Grenze 0 und
    Grenze $w), Konflikte prueft erst soll_werte."""
    sch = (g or {}).get('schalten') or {}
    roh = sch.get('griffe')
    F, G = [], {}
    if not isinstance(roh, dict) or not roh:
        return {}, ['schalten.griffe fehlt oder leer']
    for n, L in roh.items():
        if n not in GRIFFE:
            F.append('Griff %s unbekannt (kennt: %s)' % (n, ', '.join(GRIFFE)))
            continue
        if not isinstance(L, list) or not L:
            F.append('Griff %s: keine Setzungen' % n)
            continue
        ok = []
        for s in L:
            if not isinstance(s, dict) or not isinstance(s.get('entity'), str):
                F.append('Griff %s: Setzung ohne entity' % n)
                continue
            a = domain_art(s['entity'])
            w = s.get('wert')
            if ist_knopf(s['entity']):   # KNOPF_V1
                if w == KNOPF_WERT:
                    ok.append(dict(s))
                else:
                    F.append('Griff %s: %s braucht %s' % (n, s['entity'], KNOPF_WERT))
            elif a is None:
                F.append('Griff %s: %s -- Domain nicht stellbar' % (n, s['entity']))
            elif w == '$w' and a != 'zahl':
                F.append('Griff %s: $w nur an einer Zahl (%s)' % (n, s['entity']))
            elif w == '$w' and n in ('halten', 'nicht_laden'):
                F.append('Griff %s: braucht einen festen Wert, kein $w' % n)
            elif w != '$w' and a == 'zahl' and _zahl(w) is None:
                F.append('Griff %s: %s braucht eine Zahl' % (n, s['entity']))
            elif a == 'schalter' and w not in ('on', 'off'):
                F.append('Griff %s: %s braucht on oder off' % (n, s['entity']))
            elif a == 'auswahl' and (not isinstance(w, str) or not w):
                F.append('Griff %s: %s braucht eine Option' % (n, s['entity']))
            elif s.get('minus') is not None and not (s['minus'] is True and w == '$w' and n == 'netzladen'):   # GRIFF_MINUS_V1
                F.append('Griff %s: minus nur an $w von netzladen' % n)
            elif w == '$w' and s.get('einheit') == '%' and not (_zahl(s.get('nenn_w')) or 0) > 0:
                F.append('Griff %s: Einheit %% braucht nenn_w > 0' % n)
            elif w == '$w' and s.get('einheit') == 'A' and not (_zahl(s.get('spannung_v')) or 0) > 0:
                F.append('Griff %s: Einheit A braucht spannung_v > 0' % n)
            else:
                ok.append(dict(s))
        if ok and all(ist_knopf(s['entity']) for s in ok):
            F.append('Griff %s: nur ein Knopf -- er hat keinen Zustand' % n)   # KNOPF_V1
        elif ok and len(ok) == len(L):
            A = [s for s in ok if s.get('ablauf')]
            if A:   # GERAET_RUECKFALL_V1: sie haengt an der Betriebsart davor und ist selbst kein Ziel
                a_ = A[0]
                if not GERAET_RUECKFALL or len(A) > 1 or ok[-1] is not a_ or len(ok) < 2 or domain_art(a_['entity']) != 'zahl' or a_['wert'] == '$w' or domain_art(ok[-2]['entity']) not in ('auswahl', 'schalter') \
                        or not 0 < (_zahl(a_.get('erneuern_s')) or 0) < _zahl(a_['wert']):
                    F.append('Griff %s: %s mit ablauf muss als letzte nach einer Betriebsart stehen, mit erneuern_s unter ihrem Wert' % (n, a_['entity']))
                    continue
                ok = ok[:-2] + [dict(ok[-2], nachlauf=a_)]
            G[n] = ok
    if n_netz_ohne_w(G):
        F.append('Griff netzladen: keine Setzung mit $w (die Ladeleistung ginge verloren)')
        G.pop('netzladen', None)
    return G, F


def n_netz_ohne_w(G):
    return 'netzladen' in G and not any(s.get('wert') == '$w' for s in G['netzladen'])


def entities(G):
    """alle Entities der Griffe in Griff-Reihenfolge (GRIFFE, dann Setzung), ohne Doppel. GRIFF_SOLL_V1: danach die Griffe, die GRIFFE nicht kennt
    (Waermepumpe: anheben, sperren), in ihrer Reihenfolge."""
    out = []
    for n in list(GRIFFE) + [k for k in G if k not in GRIFFE]:
        for s in G.get(n) or []:
            k = schluessel(s)
            if k not in out and not ist_knopf(k):
                out.append(k)
    return out


def knoepfe(G):
    """KNOPF_V1: {Zahl-Entity: [Knopf]} -- die Knoepfe der Griffe, in denen diese Zahl steht"""
    out = {}
    for L in G.values():
        kn = [s['entity'] for s in L if ist_knopf(s['entity'])]
        for s in L if kn else ():
            if domain_art(schluessel(s)) == 'zahl':
                out.setdefault(schluessel(s), []).extend(x for x in kn if x not in out.get(schluessel(s), []))
    return out


def nachlauf(G, teile):
    """GERAET_RUECKFALL_V1: [(Betriebsart, Setzung der Laufzeit)] der Griffe teile"""
    return [(schluessel(s), s['nachlauf']) for n in teile for s in G.get(n) or [] if s.get('nachlauf')]


DRUCK_DOCH_S = 1800.0   # DRUCK_LESEN_V1: faellt der Stick beim Nachlesen aus, zeigt die Zahl den gewuenschten Wert weiter; so lange nach dem Annehmen zaehlt ihr Sprung auf den Wert vor unserem Schreiben als "kam nicht an"


def nachlesen_s(G, k):
    """DRUCK_LESEN_V1: so lange nach einem Druck mit Fehler zeigen die Zahlen neben dem Knopf k wieder den Wert aus dem Geraet; 0 = das tun sie nie"""
    return max([_zahl(s.get('nachlesen_s')) or 0.0 for L in G.values() for s in L if s['entity'] == k] + [0.0]) if DRUCK_LESEN else 0.0


def oeffner(G, k):
    """SPAET_V1: die Nachbarn (Auswahl, Schalter, Betriebsart), die im selben Griff VOR k stehen -- die Reihenfolge der Setzungen sagt, was zuerst sein muss;
    eine Leistung, die vor ihrer Betriebsart steht, haengt nicht an ihr."""
    out = []
    for L in G.values():
        ks = [schluessel(s) for s in L]
        if k in ks:
            out += [x for x in ks[:ks.index(k)] if x not in out and domain_art(x) in ('auswahl', 'schalter')]
    if not ist_modus(k) and k.split('.', 1)[0] in SOLL_DOMAINS and k + MODUS in entities(G) and k + MODUS not in out:
        out.append(k + MODUS)   # GRIFF_MODUS_V1: aus -> manche Geraete zeigen keine Soll-Temperatur
    return out


def kann(g):
    """AKKU_KANN_V1: die Faehigkeiten des Geraets (Namen der gueltigen Griffe) -- dieselbe Liste liest der Verteiler (vt_08 V152)."""
    return [n for n in GRIFFE if n in griffe(g)[0]]


def teile_der_zeile(zusatz):
    """-> ([(griff, w|None)], fehler) aus dem Zusatz der Zeile (rein)"""
    T, F = [], []
    for k in sorted(zusatz or {}):
        v = zusatz[k]
        if k not in ZUSAETZE:
            continue
        if v is None:
            continue
        x = _zahl(v)
        if x is None or x < 0:
            F.append('%s=%r ist keine Leistung >= 0' % (k, v))
            continue
        if k == 'entladen_max_w':
            T.append(('halten', None) if x == 0 else ('entladen_grenze', x))
        elif k == 'laden_max_w':
            T.append(('nicht_laden', None) if x == 0 else ('laden_grenze', x))
        elif x > 0:
            T.append(('netzladen', x))
    return T, F


def ruhige_grenze(alt, neu):
    """LADEGRENZE_RUHIG_V1: (stehende, verlangte) Ladegrenze in W -> die Grenze, die gilt. Rein."""
    if not LADEGRENZE_RUHIG or alt is None or neu == 0:
        return neu
    w, a = RUHIG_RAUF if neu > alt else RUHIG_RUNTER
    return neu if abs(neu - alt) >= max(w, a * alt) else alt


def ladeziel_erreicht(soll):
    """LADEGRENZE_HALT_V1: sperrt der Plan das Laden, weil der Akku am Ladeziel ist? Der Grund beginnt dann mit "Ladeziel ... erreicht" (vt_04 z4b_drossel; so liest ihn auch stelljournal). Rein, wirft nie."""
    g = (soll or {}).get('grund')
    return isinstance(g, dict) and re.match(r'Ladeziel \d+ % erreicht', str(g.get('laden'))) is not None


def grenze_steht(alt, neu, um, jetzt):
    """LADEGRENZE_HALT_V1: steht die Ladegrenze alt (W, None = frei) noch zu kurz, um schon auf neu zu wechseln? um: letzter Wechsel (Unixzeit oder None). Rein."""
    return RUHIG_HALT_S > 0 and alt != neu and um is not None and 0 <= jetzt - um < RUHIG_HALT_S


def oeffner_alle(G):
    return set(x for k in entities(G) for x in oeffner(G, k))


def wirkung(teile, W, rollen, faktoren, jetzt):
    """WIRKUNG_V1: -> (art, Text): 'folgt', 'folgt_nicht' oder None (nicht zu sagen: nicht gemessen, zu alt, keine Leistung). Rein. Ein Akku mit einem Wert fuer
    beide Richtungen: der Faktor der Rolle macht daraus Abgabe bzw. Aufnahme > 0."""
    offen = None
    for griff, rolle, tut in (('halten', 'entladen', 'gibt weiter Strom ab'), ('nicht_laden', 'laden', 'laedt weiter'), ('netzladen', 'entladen', 'gibt Strom ab, statt zu laden')):   # GRIFF_MINUS_V1: netzladen
        if griff not in teile:
            continue
        e = (rollen or {}).get(rolle)
        z = (W or {}).get(e)
        w = _zahl((z or {}).get('state')) if isinstance(z, dict) else None
        if w is None:
            offen = 'Leistung des Akkus nicht gemessen'
            continue
        u = (z.get('attributes') or {}).get('unit_of_measurement') or 'W'
        try:
            from basis import norm
            w = w if u == 'W' else norm.umrechnen(w, u, 'W')
            st = max(rahmen.parse_iso(z[k]).timestamp() for k in ('last_reported', 'last_updated') if z.get(k))
        except Exception:
            offen = 'Leistung des Akkus nicht lesbar'
            continue
        if jetzt - st > WIRKUNG_ALT_S:
            offen = 'Leistung des Akkus seit %.0f s nicht gemeldet' % (jetzt - st)
            continue
        w *= (faktoren or {}).get(rolle) or 1
        if w > WIRKUNG_W:
            return 'folgt_nicht', 'der Akku %s (%.0f W), obwohl die Einstellung steht' % (tut, w)
    return (None, offen) if offen else ('folgt', None)


def einheit_wert(w, s, W):
    """AKKU_EINHEIT_V1: Leistung w (W) -> Wert in der Einheit der Entity, abgerundet auf step, gegen min/max. -> (wert, None) | (None, grund)"""
    eid = s['entity']
    eu, ue = s.get('einheit'), _attr(W, eid, 'unit_of_measurement')
    if eu and ue and eu != ue:
        try:
            from basis import norm
            gleich = norm.einheit(eu) == norm.einheit(ue)
        except Exception:
            gleich = False
        if not gleich:
            return None, '%s: Einheit der Setzung %s, die Entity sagt %s' % (eid, eu, ue)
    u = eu or ue
    if not u:
        return None, '%s: keine Einheit (weder Setzung noch Entity)' % eid
    if u == '%':
        nw = _zahl(s.get('nenn_w'))
        if not nw or nw <= 0:
            return None, '%s: %% ohne nenn_w' % eid
        x = w / nw * 100.0
    elif u == 'A':
        sv = _zahl(s.get('spannung_v'))
        if not sv or sv <= 0:
            return None, '%s: A ohne spannung_v' % eid
        x = w / sv
    else:
        try:
            from basis import norm
            x = norm.umrechnen(w, 'W', u)
        except Exception as e:
            return None, '%s: Einheit %s nicht umrechenbar (%s)' % (eid, u, str(e)[:60])
    st = _zahl(_attr(W, eid, 'step')) or 1.0
    st = st if st > 0 else 1.0
    lo, hi = _zahl(_attr(W, eid, 'min')), _zahl(_attr(W, eid, 'max'))
    x = math.floor(x / st + 1e-9) * st
    x = round(x, 6)
    if s.get('minus') is True and x:   # GRIFF_MINUS_V1: bei diesem Akku laden negative Werte
        x = -x
    if lo is not None and x < lo - TOL:
        return None, '%s: %s %s unter dem Minimum %s' % (eid, x, u, lo)
    if hi is not None and x > hi + TOL:
        return None, '%s: %s %s ueber dem Maximum %s' % (eid, x, u, hi)
    return x, None


def soll_werte(G, zusatz, W):
    """-> (ziele {entity: wert}, reihe [entity], teile [griff], fehler|None). Rein. Leerer Zusatz (frei) -> keine Ziele."""
    T, F = teile_der_zeile(zusatz)
    if F:
        return {}, [], [], '; '.join(F)
    Z, R, teile, weich = {}, [], [], {}
    for n, w in T:
        if n not in G:
            return {}, [], [], 'Faehigkeit %s fehlt am Geraet (kann: %s)' % (n, ', '.join(x for x in GRIFFE if x in G) or 'nichts')
        teile.append(n)
        for s in G[n]:
            if ist_knopf(s['entity']):   # KNOPF_V1: gedrueckt wird beim Schreiben
                continue
            eid = schluessel(s)
            if s.get('wert') == '$w':
                v, gr = einheit_wert(w, s, W)
                if gr:
                    return {}, [], [], gr
            elif domain_art(eid) == 'zahl':
                v = _zahl(s['wert'])
            else:
                v = s['wert']
            we = s.get('weich') is True   # WEICH_V1: "die andere Richtung ganz frei" -- gibt nach, wenn ein zweiter Griff dort begrenzt
            if eid in Z and not _gleich(Z[eid], v):
                if we:
                    continue
                if not weich.get(eid):
                    return {}, [], [], '%s: zwei Griffe wollen %s und %s' % (eid, Z[eid], v)
            if eid not in Z:
                R.append(eid)
            Z[eid], weich[eid] = v, we and weich.get(eid, True)
    return Z, R, teile, None


def _minute(t):
    d = dt.datetime.fromtimestamp(t)
    return d.hour * 60 + d.minute


def _um_die_zeit(t, u):
    return min(abs(_minute(t) - u), 1440 - abs(_minute(t) - u)) <= FACH_UHR_MIN


def _tiefer(a, b):
    a, b = _zahl(a), _zahl(b)
    return a is not None and b is not None and a < b


def _gleich(a, b):
    x, y = _zahl(a), _zahl(b)
    if x is not None and y is not None:
        return abs(x - y) <= TOL
    return str(a) == str(b)


def ist_wert(W, eid):
    """der Wert der Entity in der Form, in der wir ihn stellen (Zahl fuer number, Text sonst); None = unlesbar"""
    if str(eid).split('.', 1)[0] in SOLL_DOMAINS and not ist_modus(eid):   # GRIFF_SOLL_V1: die Soll-Temperatur (Attribut), der Zustand ist die Betriebsart
        return None if _state(W, eid) in UNLESBAR else _zahl(_attr(W, eid, 'temperature'))
    s = _state(W, eid)
    if s in UNLESBAR:
        return None
    if domain_art(eid) == 'zahl':
        return _zahl(s)
    return str(s)


def dienst_fuer(eid, wert):
    """-> (domain, dienst, daten)"""
    dom = eid.split('.', 1)[0]
    if ist_modus(eid):   # GRIFF_MODUS_V1
        dn, feld, _a = MODUS_DIENST[dom]
        return dom, dn, {'entity_id': eid_von(eid), feld: wert}
    if dom in SOLL_DOMAINS:   # GRIFF_SOLL_V1
        return dom, 'set_temperature', {'entity_id': eid, 'temperature': wert}
    a = DOMAINS[dom]
    if a == 'zahl':
        return dom, 'set_value', {'entity_id': eid, 'value': wert}
    if a == 'auswahl':
        return dom, 'select_option', {'entity_id': eid, 'option': wert}
    return dom, 'turn_on' if wert == 'on' else 'turn_off', {'entity_id': eid}


def akku_waechter(ordner, jetzt):
    """AKKU_WAECHTER_V1: -> (frisch, grund). <ordner>/waechter.json {fassung WAERME_WAECHTER_V1, stand, akku AKKU_SCHUTZ_V1} hoechstens
    WAECHTER_FRISCH_S alt; nie ueber einen Verweis. Wirft nie."""
    p = os.path.join(ordner or '', 'waechter.json')
    try:
        if not ordner or not os.path.lexists(p):
            return False, 'der Waechter in Home Assistant hat sich nie gemeldet'
        if os.path.islink(p):
            return False, 'waechter.json ist ein Verweis'
        with open(p, encoding='ascii') as f:
            d = json.loads(f.read(4096))
        if not isinstance(d, dict) or d.get('fassung') != 'WAERME_WAECHTER_V1' or not isinstance(d.get('stand'), str):
            return False, 'waechter.json: fremde Fassung'
        if d.get('akku') != WAECHTER_AKKU:
            return False, 'die Integration schuetzt den Akku nicht (ohne %s)' % WAECHTER_AKKU
        a = jetzt - dt.datetime.fromisoformat(d['stand']).timestamp()
        if not -60 <= a <= WAECHTER_FRISCH_S:
            return False, 'der Waechter in Home Assistant meldet sich seit %.0f s nicht' % a
        return True, None
    except Exception as e:   # noqa: BLE001
        return False, 'waechter.json unlesbar (%s)' % type(e).__name__


def leistung_w(W, eid, faktor, t):
    """ANSCHLUSS_V1: -> W oder None (nicht zugeordnet, unlesbar, zu alt, fremde Einheit). Ein Leser mit der Waermepumpe (basis/wp_ha.netz_w)."""
    from basis import wp_ha
    return wp_ha.netz_w(W, eid, faktor, t)[0]


def schutz_netzladen(werte, rollen, soll, max_kw=None, netz=None, lade=None, laeuft=False, entlade=None, merk=None, t=0.0):
    """-> {name: (greift, text)} fuer die Netzlade-Regeln; greift nur fuer eine Zeile mit ladeleistung_w > 0. ab max_kw: ANSCHLUSS_V1 (rein bis auf merk)"""
    netz_an = (_zahl((soll or {}).get('zusatz', {}).get('ladeleistung_w')) or 0) > 0
    out = {}
    for name, rolle, an_text in (('netzladen_gesperrt_bei_wp', 'wp', 'die Waermepumpe ist freigegeben'), ('netzladen_gesperrt_bei_auto', 'auto', 'das Auto laedt')):
        eid = (rollen or {}).get(rolle)
        if not netz_an:
            out[name] = (False, 'kein Netzladen')
        elif eid is None:
            out[name] = (False, 'Rolle nicht zugeordnet')
        else:
            st = _state(werte, eid)
            out[name] = (True, an_text) if st == 'on' else ((True, '%s unlesbar (%s)' % (eid, st)) if st in UNLESBAR else (False, '%s %s' % (eid, st)))
    eid = (rollen or {}).get('soc')
    if not netz_an:
        out['netzladen_gesperrt_ohne_ladestand'] = (False, 'kein Netzladen')
    elif eid is None or _zahl(_state(werte, eid)) is None:
        out['netzladen_gesperrt_ohne_ladestand'] = (True, 'Ladestand nicht lesbar')
    else:
        out['netzladen_gesperrt_ohne_ladestand'] = (False, 'Ladestand %s %%' % _state(werte, eid))
    if not netz_an:
        out['netzladen_gesperrt_bei_netzgrenze'] = (False, 'kein Netzladen')
    else:
        out['netzladen_gesperrt_bei_netzgrenze'] = anschluss.akku_urteil({} if merk is None else merk, t, max_kw, _zahl(soll['zusatz']['ladeleistung_w']), netz, lade, laeuft, entlade)   # ANSCHLUSS_V1
    out['totmann_je_fenster'] = (False, 'im Geraet (Herzschlag je Wert)')
    return out


# ---------------- das Geraet ----------------
def _teil_klasse():
    from basis import treiber_geraet as tg

    class AkkuTeil(tg.GeraetTeil):
        """der Hausakku ueber Griffe (Rahmen-Schnittstelle basis.treiber)"""
        fremd_im_rahmen = True   # FREMD_GERAET_V1: die Hand meldet er nur dem Rahmen; Waermepumpe und Thermostat (basis/wp_ha.py) erben es

        def _reset(self):
            tg.GeraetTeil._reset(self)
            self.G, self.G_fehler = griffe(self.g)
            self._ziele, self._reihe, self._teile, self._soll_fehler, self._erneuern, self._unruhig = {}, [], [], None, set(), set()
            self._schutz_grund = None
            self.rollen = getattr(self, 'rollen', None) or {}
            self.max_kw = getattr(self, 'max_kw', None)   # ANSCHLUSS_V1

        def art(self):
            return ART

        def ablauf_s(self):
            return _zahl((self.g.get('schutz') or {}).get('ablauf_s')) or ABLAUF_S_VORGABE

        def schreib_entities(self):
            return entities(self.G)

        def _merk_entities(self):
            """NOT_RUECKZUG_V1: die Entities mit eigenem Merker, die (nach einer Aenderung der Griffe) keinem Griff mehr gehoeren"""
            M = self._z.get('g_akku') if isinstance(getattr(self, '_z', None), dict) and isinstance(self._z.get('g_akku'), dict) else {}
            return [e for e in M if isinstance(e, str) and e not in entities(self.G)]

        def werte_lesen(self):
            W = {}
            for e in entities(self.G) + self._merk_entities() + [x for x in self.rollen.values() if x]:
                self._frist()
                z = self.ha.zustand(eid_von(e))
                if isinstance(z, dict):
                    W[e] = z
            for e in sorted(set(x for L in knoepfe(self.G).values() for x in L)):   # KNOPF_V1
                self._frist()
                z = self.ha.zustand(e)
                if isinstance(z, dict):
                    W[e] = z
            return W

        def _haelt(self, M, k):
            """SPAET_V1: steht am Schluessel k gerade ein von uns gestellter Nicht-Grundwert?"""
            m = M.get(k)
            return isinstance(m, dict) and m.get('geschrieben') is not None and not _gleich(m.get('geschrieben'), m.get('basis')) \
                and _gleich(ist_wert(self._werte, k), m.get('geschrieben'))

        def _ruht(self, M, k):
            """GRIFF_MODUS_V1: die Soll-Temperatur, solange wir die Betriebsart derselben Entity halten, oder solange ihre Anzeige noch nicht zusammenpasst (_anzeige_ruhig)"""
            if k in self._unruhig:
                return True
            aus = [s.get('wert') for s in self.G.get('sperren') or [] if schluessel(s) == k + MODUS]   # nur das Ausschalten: neben einer Betriebsart zum Anheben zaehlt die Hand
            return not ist_modus(k) and k.split('.', 1)[0] in SOLL_DOMAINS and self._haelt(M, k + MODUS) and any(_gleich(M[k + MODUS].get('geschrieben'), w) for w in aus)

        def _offen(self, k):
            """SPAET_V1: stehen alle Oeffner des Schluessels k so, wie ein Griff sie vor k stellt -- egal, wer sie gestellt hat? Einer allein genuegt nicht (Homevolt:
            die Leistung braucht den lokalen Modus UND die Betriebsart)."""
            for L in self.G.values():
                ks = [schluessel(s) for s in L]
                O = [s for s in (L[:ks.index(k)] if k in ks else ()) if domain_art(schluessel(s)) in ('auswahl', 'schalter')]
                if O and all(_gleich(ist_wert(self._werte, schluessel(s)), s.get('wert')) for s in O):
                    return True
            return False

        def _spaet_ok(self, zustand, k):
            """SPAET_V1: der unlesbare Schluessel k ist kein Fehler -- ein Oeffner ist lesbar und steht nicht schon laenger als SPAET_AUF_S offen"""
            if not SPAET:
                return False
            O = [x for x in oeffner(self.G, k) if ist_wert(self._werte, x) is not None]
            if not O:
                return False
            if not ist_modus(k) and k + MODUS in O and _state(self._werte, k) not in UNLESBAR:   # die Betriebsart ist lesbar, nur die Soll-Temperatur nicht
                return True
            M = self._M(zustand)
            m = M.get(k)
            return not (isinstance(m, dict) and 'basis' in m and m.get('geschrieben') is not None and self._offen(k))   # war schon da, der Oeffner steht noch: jetzt ist sie tot

        def _knopf(self, zustand):
            K = zustand.get('g_knopf')
            if not isinstance(K, dict):
                K = zustand['g_knopf'] = {}
            return K

        def _druck(self, zustand):
            """DRUCK_LESEN_V1: {Knopf: {seit, soll {Zahl: Wert}}} -- gedrueckt, das Geraet meldete einen Fehler, nachgelesen ist noch nicht"""
            D = zustand.get('g_druck')
            if not isinstance(D, dict):
                D = zustand['g_druck'] = {}
            for e in [e for e, d in D.items() if e not in self._knopf(zustand) or not isinstance(d, dict) or _zahl(d.get('seit')) is None or not isinstance(d.get('soll'), dict)]:
                D.pop(e)
            return D

        def faehigkeiten(self):
            w = ['frei'] + [x for x, n in (('halten', 'halten'), ('nicht_laden', 'nicht_laden'), ('laden', 'netzladen')) if n in self.G]
            return {'woerter': w, 'zusaetze': list(ZUSAETZE), 'auskunft': list(AUSKUNFT),
                    'nicht_verfuegbar': [n for n in GRIFFE if n not in self.G]}

        def pruefe(self, wort, zusatz):
            if self.G_fehler:
                return 'Griffe fehlerhaft: %s' % '; '.join(self.G_fehler)[:200]
            _z, _r, _t, f = soll_werte(self.G, zusatz, self._werte)
            if not f and WAECHTER_PFLICHT and (_zahl((zusatz or {}).get('ladeleistung_w')) or 0) > 0:   # AKKU_WAECHTER_V1: sichtbar als ABGELEHNT
                ok_w, gw = akku_waechter(os.path.dirname(self.ablage) if getattr(self, 'ablage', None) else None, self.uhr())
                f = None if ok_w else 'Netzladen nur mit dem Waechter in Home Assistant: %s' % gw
            if f and self._unsere_nicht_normal(self._z if isinstance(getattr(self, '_z', None), dict) else {}):   # AKKU_NEIN_V1, auch WAECHTER_WEG_V1 (wie FREI_NEIN_V1 der Waermepumpe): von uns steht noch etwas -- nicht ablehnen, entscheiden stellt den Grundwert
                return None
            return f

        def _laedt_schon(self, soll):
            """ANSCHLUSS_V1: stehen die Griffe schon auf der verlangten Ladung?"""
            Z, _r, _t, f = soll_werte(self.G, soll.get('zusatz') or {}, self._werte)
            return not f and bool(Z) and all(_gleich(ist_wert(self._werte, e), v) for e, v in Z.items())

        def schutz(self):
            def regel(name):
                def f(soll, _lage):
                    t, F = self.uhr(), getattr(self, 'faktoren', None) or {}
                    if name != 'netzladen_gesperrt_bei_netzgrenze':   # nur diese Regel fuehrt den Merker, einmal je Lauf
                        return schutz_netzladen(self._werte, self.rollen, soll)[name]
                    netz, lade, entlade = (None, None, None) if self.max_kw is None else (leistung_w(self._werte, self.rollen.get(k), F.get(k), t) for k in ('netz', 'lade', 'entlade'))
                    laeuft = self.max_kw is not None and self._laedt_schon(soll)
                    merk = {} if self.max_kw is None or getattr(self, '_z', None) is None else self._z.setdefault('g_netz', {})   # zustand.json: bis, um, w
                    return schutz_netzladen(self._werte, self.rollen, soll, self.max_kw, netz, lade, laeuft, entlade, merk, t)[name]
                return f
            return dict((n, regel(n)) for n in ('netzladen_gesperrt_bei_wp', 'netzladen_gesperrt_bei_auto', 'netzladen_gesperrt_ohne_ladestand',
                                                 'netzladen_gesperrt_bei_netzgrenze', 'totmann_je_fenster'))

        def ist_kurz(self):
            return dict((e, _state(self._werte, e)) for e in entities(self.G))

        # --- Merker je Entity: zustand['g_akku'][eid] = {basis, geschrieben, bis, verlangt, wand} ---
        def _M(self, zustand):
            M = zustand.get('g_akku')
            if not isinstance(M, dict):
                M = zustand['g_akku'] = {}
            return M

        def _ablage_lesen(self):
            if not self.ablage:
                return {}
            p = os.path.join(self.ablage, BASIS_DATEI)
            if os.path.islink(p):
                return {}
            d, _g = rahmen.json_lesen(p)
            if not isinstance(d, dict) or d.get('fassung') != BASIS_FASSUNG or not isinstance(d.get('basis'), dict):
                return {}
            gs = d.get('geschrieben') if isinstance(d.get('geschrieben'), dict) else {}   # ABLAGE_GESCHRIEBEN_V1
            return dict((e, (b, gs.get(e))) for e, b in d['basis'].items())

        def _ablage_retten(self, zustand):
            """EIGEN_KANAL_V1: Merkdatei und Ablage sind beide weg (ein leerer, aber vorhandener Merker heisst: es steht nichts von uns). Was der letzte Bericht als von
            uns gestellt nennt, kommt mit seinem Grundwert zurueck in die Ablage -- vor dem ersten Lesen, denn dieser Lauf ueberschreibt den Bericht, auch wenn das
            Geraet gerade nicht antwortet. Ob der Wert noch steht oder ein Mensch ihn geaendert hat, entscheidet danach lesen() wie immer. -> Zahl der Werte"""
            if not EIGEN_KANAL or not self.ablage or isinstance(zustand.get('g_akku'), dict) or self._ablage_lesen():
                return 0
            p, k = os.path.join(self.ablage, BASIS_DATEI), rahmen.json_lesen(os.path.join(self.ablage, 'kanal.json'))[0]
            hier, B = ((k.get(x) if isinstance(k.get(x), dict) else {}) for x in ('stellt_hier', 'basis')) if isinstance(k, dict) else ({}, {})
            E = dict((e, v) for e, v in hier.items() if v is not None and B.get(e) is not None and not _gleich(v, B[e]))
            if E and not os.path.islink(p):
                rahmen.atomar(p, {'fassung': BASIS_FASSUNG, 'basis': dict((e, B[e]) for e in E), 'geschrieben': dict((e, [v]) for e, v in E.items())})
            return len(E)

        def _ablage_sync(self, _zz=None):
            if not self.ablage:
                return
            M = self._M(self._z) if isinstance(self._z, dict) else {}
            B = dict((e, m['basis']) for e, m in M.items() if isinstance(m, dict) and 'basis' in m)
            GS = dict((e, self._ablage_werte(e, m)) for e, m in M.items() if isinstance(m, dict) and 'basis' in m and self._ablage_werte(e, m))
            p = os.path.join(self.ablage, BASIS_DATEI)
            if B:   # ABLAGE_GESCHRIEBEN_V1 (Zweitpruefer 6): dazu der zuletzt von uns geschriebene/verlangte Wert -- nach Zustandsverlust erkennt das die Hand
                rahmen.atomar(p, dict({'fassung': BASIS_FASSUNG, 'basis': B}, **({'geschrieben': GS} if GS else {})))
            elif os.path.exists(p) and not os.path.islink(p):
                os.remove(p)

        def lesen(self, zustand):
            self._reset()
            self._z = zustand
            t = self._jetzt = self.uhr()
            self._ablage_retten(zustand)   # EIGEN_KANAL_V1
            if tg.te.TEST_SPERRE and self.ablage:   # TEST_SPERRE_V1
                gilt, text = tg.te.test_sperre(self.name, self.ablage, dt.datetime.fromtimestamp(t, dt.timezone.utc))
                if gilt:
                    return {'ok': True, 'wort': None, 'roh': {'test': text}, 'zweiter': None, 'hand': None, 'frist_tot': None, 'stellbar': False,
                            'grund': text, 'hinweise': []}
            if not AKKU:
                return {'ok': False, 'fehler': 'AKKU aus (Schalter) -- stellt nichts'}
            kaputt = 'Griffe: %s' % '; '.join(self.G_fehler or ['keine'])[:200] if (self.G_fehler or not self.G) else None
            try:
                self._werte = self.werte_lesen()
                self._fremd = self.fremd_grund()
            except Exception as e:
                return {'ok': False, 'fehler': 'HA: %s' % rahmen.fehler_text(e, 140)}
            fehlt = [e for e in entities(self.G) if ist_wert(self._werte, e) is None and not self._spaet_ok(zustand, e)]
            fehlt += [e for e in sorted(set(x for L in knoepfe(self.G).values() for x in L)) if _state(self._werte, e) in (None, 'unavailable')]   # KNOPF_V1: 'unknown' = nie gedrueckt
            self._motor = tg.te.motor_grund(t, self.motor_ordner)   # MOTOR_STOPP_V1
            self._eigen_pause(zustand, t, not (kaputt or fehlt))
            if kaputt or fehlt:   # NOT_RUECKZUG_V1 (Zweitpruefer 1): stellt nichts Neues -- aber was von uns lesbar noch steht, geht nach dem Ablauf zurueck
                self._not_ablauf(zustand, t)
                return {'ok': False, 'fehler': kaputt or 'unlesbar: %s' % ', '.join(fehlt)[:200]}
            M = self._M(zustand)
            hin, hand = [], None
            for e in [e for e in self._knopf(zustand) if not any(e in L for L in knoepfe(self.G).values())]:   # KNOPF_V1: der Knopf gehoert keinem Griff mehr
                zustand['g_knopf'].pop(e, None)
            for e in list(M):   # Merker von Entities, die keinem Griff mehr gehoeren: vergessen (der Standort aenderte die Griffe)
                if (e not in entities(self.G) and not self._merk_behalten(e)) or not isinstance(M[e], dict):
                    M.pop(e, None)
                    hin.append('Merker %s vergessen (gehoert keinem Griff mehr)' % e)
            if not M:   # Zustand verloren: die Grundwerte aus der Ablage -- der Wert gilt als unserer, ohne Ablauf (die Nachsorge stellt ihn zurueck)
                for e, (b, gs) in self._ablage_lesen().items():
                    m_ = self._ablage_merker(e, b, gs)
                    if m_:
                        M[e] = m_
                        hin.append('Grundwert %s=%s aus %s gemerkt' % (e, b, BASIS_DATEI))
                        continue
                    if e in entities(self.G) and not _gleich(ist_wert(self._werte, e), b):
                        if isinstance(gs, list) and gs and not any(self._angekommen(e, ist_wert(self._werte, e), x) for x in gs):   # ABLAGE_GESCHRIEBEN_V1: nicht unser Wert -- die Hand gilt
                            hand = hand or 'Hand: %s steht auf %s, zuletzt geschrieben %s' % (e, ist_wert(self._werte, e), gs)
                            continue
                        M[e] = {'basis': b, 'geschrieben': ist_wert(self._werte, e), 'bis': None}
                        hin.append('Grundwert %s=%s aus %s uebernommen' % (e, b, BASIS_DATEI))
            # WAECHTER_WEG_V1: faellt der Waechter waehrend eines Netzladens aus, geht der Akku auf den Grundwert -- auch in Laeufen, die der Rahmen vor pruefe beendet
            # (unbekannter Zusatz, Handpause); ohne das hielte der Herzschlag die Ladung am Leben. entscheiden gibt eine Zeile ohne Netzladen frei.
            # Nach einer Handpause leert der Rahmen 'zuletzt': dann gilt der eigene Merker weiter, solange noch ein Wert von uns steht.
            zl_ = zustand.get('zuletzt')
            if (_zahl(((zl_ or {}).get('zusatz') or {}).get('ladeleistung_w')) or 0) > 0:
                zustand['netz_lud'] = True
            elif zl_ or not M:
                zustand.pop('netz_lud', None)
            lud = zustand.get('netz_lud') is True
            ohne_w = lud and WAECHTER_PFLICHT and not akku_waechter(os.path.dirname(self.ablage) if getattr(self, 'ablage', None) else None, t)[0]
            self._nur_waechter = True
            self._programme(zustand, t, hin)
            for e, m in list(M.items()):
                ist = ist_wert(self._werte, e)
                if ist is None and self._merk_behalten(e):   # WP_LEISTUNG_V1: ihr Merker wartet, bis sie wieder lesbar ist
                    continue
                if ist is None:   # SPAET_V1: gerade nicht lesbar -- der Merker bleibt, solange wir den Oeffner halten, sonst gehoert sie wieder dem Geraet
                    if ist_modus(e) or e.split('.', 1)[0] not in SOLL_DOMAINS:   # eine Soll-Temperatur kommt mit der Betriebsart wieder, mit unserem Wert: ihr Grundwert bleibt gemerkt
                        weg = not self._offen(e)
                    else:
                        weg = False
                    if weg:
                        M.pop(e, None)
                        hin.append('%s: mit dem Umschalten wieder dem Geraet ueberlassen' % e)
                    continue
                if self._ruht(M, e):   # aus: was sie als Soll zeigt, ist kein Wert (Aquarea: der Ist-Wert) -- weder Hand noch Ablauf
                    if m.get('bis') is not None:
                        m['bis'] = t + self.ablauf_s()
                    continue
                self._nachfuehren(e, m, ist)
                v = m.get('verlangt')
                if v is not None and _gleich(ist, v) and not _gleich(m.get('geschrieben'), v):   # eigene Sendung bestaetigt (spaet)
                    self._bestaetigt(m, v, _zahl(m.get('wand')))
                    hin.append('%s: eigene Sendung bestaetigt (spaet)' % e)
                    if 'basis' in m and _gleich(v, m['basis']):   # zurueck auf dem Grundwert: nicht mehr unseres
                        M.pop(e, None)
                        continue
                g = m.get('geschrieben')
                if g is None and 'basis' in m and not m.get('raus') and not _gleich(ist, m['basis']):   # nie gesendet, und der Wert ist ein anderer: der Mensch
                    M.pop(e, None)
                    self._grenze_weg(zustand, e)
                    continue
                if g is None and 'basis' in m and _gleich(ist, m['basis']) and t - (_zahl(m.get('wand')) or 0) >= NIE_GESTELLT_S:   # nie angekommen und lange nicht mehr verlangt
                    M.pop(e, None)
                    continue
                if (g is not None or self._sicher_fremd(e, m, ist)) and not _gleich(ist, g) and not (v is not None and _gleich(ist, v)):
                    if self._fremd:   # FREMD_REIN_V1: waehrend die HA-Regel stellt, keine Hand -- unsere Merker sind hinfaellig
                        M.pop(e, None)
                        self._grenze_weg(zustand, e)
                        hin.append('FREMD: %s steht auf %s -- eigener Merker vergessen' % (e, ist))
                        continue
                    if 'basis' in m and _gleich(ist, m['basis']) and self._selbst_zurueck(zustand, e, t):   # GERAET_RUECKFALL_V1: die Laufzeit im Geraet ist abgelaufen -- keine Hand
                        M.pop(e, None)
                        self._grenze_weg(zustand, e)
                        hin.append('%s: Laufzeit abgelaufen, das Geraet ist von selbst im Normalbetrieb' % e)
                        continue
                    if any(e in d['soll'] for d in self._druck(zustand).values()) or self._druck_doch_nicht(zustand, e, ist, t):   # DRUCK_LESEN_V1: der Befehl kam nicht an, die Zahl zeigt wieder den Wert aus dem Geraet -- keine Hand
                        m.pop('geschrieben', None)
                        m['bis'] = None
                        hin.append('%s: der Befehl kam nicht im Geraet an' % e)
                        continue
                    w_ = self._wieder_unser(zustand, e, ist, t)   # EIGEN_MERK_V1: ein Wert, den wir hier schon gestellt hatten
                    wie_ = self._eigen_merken(zustand, e, m, t)
                    if w_ is not None:
                        self._eigen_zurueck(zustand, e, w_, t, hin)
                        continue
                    self._hand_war(zustand, e, m, ist, t, wie_)
                    hand = hand or 'Hand: %s steht auf %s, zuletzt geschrieben %s' % (e, ist, g)
                    M.pop(e, None)   # der Wert des Menschen gilt -- der Grundwert entsteht neu beim naechsten eigenen Griff
                    self._grenze_weg(zustand, e)
                    continue
                if g is not None and 'basis' in m and _gleich(ist, g) and not _gleich(g, m.get('basis')) and not self._fremd:   # HERZSCHLAG_V1
                    bis = _zahl(m.get('bis'))
                    if bis is not None and bis >= t and not ohne_w:
                        m['bis'] = t + self.ablauf_s()
                    else:
                        self._nur_waechter = self._nur_waechter and bis is not None and bis >= t
                        self._abgelaufen.append(e)
            self._eigen_suchen(zustand, t, hin)
            self._ablage_sync()
            self._ok = True
            return {'ok': True, 'wort': (zustand.get('zuletzt') or {}).get('wort'), 'roh': {'ist': self.ist_kurz()}, 'zweiter': None,
                    'hand': hand, 'frist_tot': None, 'stellbar': self._fremd is None, 'grund': self._fremd, 'hinweise': hin}

        # --- EIGEN_MERK_V1: zustand['g_eigen'][eid] = {hand um, paare [[Grundwert, unser Wert, um, Fach]] fuer die laufende Handpause, und fuer eine Soll-Temperatur mit Zeitprogrammen:
        #     fach zuletzt gesehenes Programm, seh [Fach, Temperatur], die zuletzt zusammenpassten, anders: seit wann die Anzeige davon abweicht, prog {Fach: {frei: Wert ohne uns, um [Minute des Tages]: begann ohne uns, unser: [[Wert, zuletzt dort, Grundwert]]}}, sand: was wir gerade gestellt haben
        #     [[Wert, um, Fach dabei, Grundwert, gezaehlt]], haelt: die Temperatur bleibt in dem Programm, in dem sie gestellt wird (None: noch nicht gesehen),
        #     mit {Fach: [Minute des Tages]}: begann, als wir stellten, vor: die Temperatur, die beim letzten Programmwechsel dastand, eigene: hat jedes Programm seine eigene Temperatur? (fehlt: noch nicht gesehen)};
        #     in prog je Fach ausserdem frag: unsere Zahl stand dort, als es zum ersten Mal begann, vielleicht war es zufaellig seine eigene ---
        def _eigen_hier(self, e):
            return EIGEN_MERK and not self._fremd and e not in self._folgt() and (domain_art(e) in ('zahl', 'auswahl', 'schalter') or e.split('.', 1)[0] in SOLL_DOMAINS)

        def _eigen_pause(self, zustand, t, lesbar):
            """die Handpause ist vorbei, oder die App war so lange weg, dass inzwischen ein Mensch gestellt haben kann: was damals verdraengt wurde, gilt nicht mehr als unseres"""
            for y in (zustand.get('g_eigen') or {}).values():
                if y.get('hand') is not None:
                    y['hand'] = t if zustand.get('hand_seit') and 0 <= t - y['hand'] <= HAND_LUECKE_S else None
                if y.get('hand') is None and lesbar:
                    y['paare'] = []

        def _fach(self, e):
            """zu welchem Zeitprogramm die Soll-Temperatur gerade gehoert (ViCare: active_vicare_program), sonst zu welcher Voreinstellung; None: das Geraet nennt keins"""
            if ist_modus(e) or e.split('.', 1)[0] not in SOLL_DOMAINS:
                return None
            at = (self._werte.get(e) or {}).get('attributes') or {}
            x = '|'.join(at[k] for k in sorted(at) if isinstance(at[k], str) and re.search(FACH_NAME, k, re.I) and not re.search(FACH_NICHT, k, re.I))
            if not x and isinstance(at.get('preset_mode'), str):
                x = FACH_WAHL + at['preset_mode']
            return x or None

        def _prog(self, F, fach):
            P = F.setdefault('prog', {})
            P[fach] = P.pop(fach, None) or {'frei': None, 'unser': []}
            if len(P) > FACH_N:
                P.pop(next(iter(P)))
            return P[fach]

        def _dort(self, F, fach, w, t, b):
            p = self._prog(F, fach)
            p['unser'] = ([x for x in p['unser'] if not _gleich(x[0], w)] + [[w, t, b]])[-FACH_WERTE:]

        def _gesendet(self, zustand, e, w, b):
            """gerade an e gestellt: das Geraet speichert es in dem Programm, das in dieser Minute gilt. Meist dem, das wir zuletzt gesehen haben"""
            fach, t = self._fach(e), self.uhr()
            if fach is None or b is None or not self._eigen_hier(e):
                return
            F = zustand.setdefault('g_eigen', {}).setdefault(e, {})
            F['sand'] = ([x for x in F.get('sand') or [] if t - x[1] <= 3 * FACH_KURZ_S and not (_gleich(x[0], w) and x[2] == fach)] + [[w, t, fach, b, False]])[-FACH_WERTE:]
            if not _gleich(w, b):
                self._dort(F, fach, w, t, b)

        def _anzeige_ruhig(self, F, fach, ist, t):
            """Temperatur und Programm kommen nicht immer zugleich: wechselt nur eins von beiden, gehoeren sie vielleicht noch nicht zusammen. Dann FACH_RUHE_S lang weder stellen noch daraus lernen,
            ausser die neue Temperatur ist die, die wir gerade gestellt haben"""
            a = F.get('seh')
            if a and (a[0] == fach) != _gleich(a[1], ist) and not (a[0] == fach and any(_gleich(x[0], ist) and 0 <= t - x[1] <= FACH_KURZ_S for x in F.get('sand') or [])):
                if 0 <= t - F.setdefault('anders', t) < FACH_RUHE_S:
                    return False
            F.pop('anders', None)
            if a and a[0] != fach:
                F['vor'] = a[1]
            F['seh'] = [fach, ist]
            return True

        def _programme(self, zustand, t, hin):
            """vor der Handerkennung: steht in dem Programm, das jetzt gilt, eine Zahl von uns, bekommt sie den Grundwert dieses Programms. Manche Geraete wechseln in ein eigenes,
            sobald jemand stellt (haelt False): dort steht immer der letzte Wert, auch der des Menschen, und das Programm sagt nichts"""
            M, self._unruhig = self._M(zustand), set()
            for e in entities(self.G):
                ist, fach = ist_wert(self._werte, e), self._fach(e)
                if ist is None or fach is None or not self._eigen_hier(e) or self._ruht(M, e):
                    continue
                F = zustand.setdefault('g_eigen', {}).setdefault(e, {})
                if not self._anzeige_ruhig(F, fach, ist, t):
                    self._unruhig.add(e)
                    continue
                neu, p, m, mit = F.get('fach') not in (None, fach), self._prog(F, fach), M.get(e), F.setdefault('mit', {})
                F['sand'] = S = [x for x in F.get('sand') or [] if 0 <= t - x[1] <= 3 * FACH_KURZ_S]
                hand = bool(re.search(FACH_HAND, fach, re.I))
                s = next((x for x in reversed(S) if _gleich(x[0], ist) and t - x[1] <= FACH_KURZ_S), None)   # gerade erst gestellt
                if s is not None and s[2] != fach and not s[4]:
                    s[4], mit[fach] = True, (mit.get(fach) or [])[-3:] + [_minute(t)]
                    if any(not _um_die_zeit(t, u) for u in mit[fach]):   # zu verschiedenen Zeiten: nicht die Uhr, unser Stellen beginnt es
                        F['haelt'] = False
                if neu and s is None:
                    p['um'] = (p.get('um') or [])[-3:] + [_minute(t)]
                if len(mit) > 1 or fach not in mit and not hand and any(x[2] == fach and _gleich(x[0], ist) and t - x[1] >= FACH_KURZ_S for x in S):   # zwei verschiedene: das war die Uhr
                    F['haelt'], F['mit'] = True, {}
                haelt, b = F.get('haelt'), None
                if neu and s is None and F.get('vor') is not None:   # hat jedes Programm seine eigene Temperatur? Ja, wenn sie mit ihm wechselt. Nein, wenn die alte stehen bleibt und dort nie jemand diese gestellt hat
                    if not _gleich(F['vor'], ist):
                        F['eigene'] = True
                    elif p['frei'] is not None and not _gleich(p['frei'], ist) and not any(_gleich(x[0], ist) for x in p['unser']):
                        if m and _gleich(ist, m.get('geschrieben')) and F.get('eigene', not fach.startswith(FACH_WAHL)) and any(_gleich(x[0], m['basis']) for q in F['prog'].values() for x in q['unser']):
                            b = p['frei']   # wir hielten unsere Zahl im anderen schon fuer seine eigene
                        F['eigene'] = False
                eigene = F.get('eigene', haelt is False or not fach.startswith(FACH_WAHL))
                for q in F['prog'].values() if haelt and eigene else ():
                    w = q.pop('frag', None)
                    if w is not None:   # es war doch seine eigene: was wir seither dorthin gestellt haben, ist unser
                        q['unser'], q['frei'] = q['unser'] + ([] if q['frei'] is None else [[q['frei'], t, w]]), w
                if b is not None:
                    pass
                elif s is not None and (haelt is False or s[2] == fach):
                    if not _gleich(ist, s[3]) and not (m and any(_gleich(ist, x) for x in (m.get('geschrieben'), m.get('verlangt')))):
                        b = s[3]   # Home Assistant zeigte dazwischen noch einmal etwas Altes
                elif s is not None:   # gestellt, waehrend das Programm wechselte
                    b = s[3]
                    if eigene and p['frei'] is not None and (haelt or not hand and (any(_um_die_zeit(t, u) for u in p.get('um') or []) or not p.get('um') and _tiefer(b, p['frei']))):   # noch nicht gesehen, ob es haelt: im Zweifel waermer
                        b = p['frei']
                elif eigene and haelt is False and neu and F['fach'] and fach not in mit and m and _gleich(ist, m.get('geschrieben')):
                    b = ist   # was wir stellen, steht nur in dem Programm, das dabei beginnt: hier ist es seine eigene
                elif eigene and neu and any(_gleich(x[0], ist) and 0 <= t - x[1] <= EIGEN_LANG_S for x in p['unser']):
                    x = next(x for x in p['unser'] if _gleich(x[0], ist))
                    if haelt or p['frei'] is not None and fach not in mit and (m or not hand or fach.endswith('none')) or _tiefer(ist, x[2]):
                        b = x[2] if p['frei'] is None else p['frei']
                elif neu and m and m.get('verlangt') is not None and p['frei'] is not None and _gleich(ist, p['frei']):
                    M.pop(e)   # unser Auftrag ging noch ans alte Programm, das neue zeigt seinen eigenen Wert: von dem aus neu stellen
                elif eigene and neu and F['fach'] and (haelt or fach not in mit and _gleich(ist, p['frei'])) and m and _gleich(ist, m.get('geschrieben')) and not any(_gleich(x[0], ist) for x in p['unser']):
                    b = ist   # dieselbe Zahl, aber die eigene des Programms: unsere steht im anderen
                if b is None:
                    if m and _gleich(ist, m.get('geschrieben')) and not _gleich(ist, m['basis']):
                        if p['frei'] is None and (haelt is None or not eigene) and _tiefer(m['basis'], ist):   # nie ohne uns gesehen, und unsere Zahl bleibt stehen:
                            p['frag'] = ist   # vielleicht ist es seine eigene, zufaellig dieselbe
                        if not _gleich(ist, p['frei']) and not any(_gleich(x[0], ist) for x in p['unser']):   # gestellt, als niemand das Programm nannte, oder von einer aelteren Fassung
                            self._dort(F, fach, ist, t, m['basis'])
                    continue
                if not (m and _gleich(ist, m.get('geschrieben')) and m.get('verlangt') is None):
                    self._eigen_zurueck(zustand, e, [b, ist], t, hin)
                M[e]['basis'] = b
                if _gleich(b, ist):
                    M.pop(e)

        def _eigen_merken(self, zustand, e, m, t):
            """ein fremder Wert hat unseren verdraengt -> 'fach' (im Geraet gilt jetzt ein anderes Programm, in seinem eigenen steht unsere Zahl noch), 'wahl' (ebenso, aber die
            Voreinstellung waehlt meist ein Mensch) oder 'hand'"""
            b, fach = m.get('basis'), self._fach(e)
            if not self._eigen_hier(e) or b is None:
                return 'hand'
            F = zustand.setdefault('g_eigen', {}).setdefault(e, {})
            if F.get('haelt') and fach is not None and fach != F.get('fach'):
                return 'wahl' if fach.startswith(FACH_WAHL) else 'fach'
            for g in (m.get('geschrieben'), m.get('verlangt')):
                if g is not None and not _gleich(g, b):
                    F['paare'] = ([x for x in F.get('paare') or [] if not _gleich(x[1], g)] + [[b, g, t, F.get('fach')]])[-EIGEN_PAARE:]
            return 'hand'

        def _wieder_unser(self, zustand, e, ist, t):
            """-> das Paar, wenn ist ein Wert ist, den wir hier gestellt hatten und den jetzt niemand sonst gestellt haben kann, sonst None: solange der Griff gilt, der ihn verdraengt hat
            (Home Assistant zeigte kurz den alten Zustand, oder der Mensch nimmt ihn zurueck)"""
            if not self._eigen_hier(e):
                return None
            F = (zustand.get('g_eigen') or {}).get(e) or {}
            return next((x for x in reversed(F.get('paare') or []) if _gleich(ist, x[1]) and x[3] in (None, self._fach(e))), None)

        def _eigen_zurueck(self, zustand, e, x, t, hin):
            """der Merker ist wieder da; war sie der Grund fuer die Handpause, ist die vorbei"""
            E = zustand['g_eigen']
            E[e]['paare'] = [y for y in E[e].get('paare') or [] if y is not x]
            self._M(zustand)[e] = {'basis': x[0], 'geschrieben': x[1], 'bis': t + self.ablauf_s()}
            hin.append('%s steht wieder auf unserem Wert %s (Grundwert %s)' % (e, x[1], x[0]))
            if E[e].pop('hand', None) is not None and not any(y.get('hand') is not None for y in E.values()):
                for k in ('hand_seit', 'hand_grund', 'hand_weg_min'):
                    zustand.pop(k, None)

        def _hand_war(self, zustand, e, _m, _ist, t, _wie):
            if self._eigen_hier(e):
                zustand.setdefault('g_eigen', {}).setdefault(e, {})['hand'] = t

        def _eigen_suchen(self, zustand, t, hin):
            """Entities ohne Merker: steht dort unser Wert von vorhin? Sonst ist er der eigene des Programms, das gerade gilt"""
            M = self._M(zustand)
            for e in entities(self.G):
                ist, fach = ist_wert(self._werte, e), self._fach(e)
                if ist is None or not self._eigen_hier(e) or self._ruht(M, e):
                    continue
                x = self._wieder_unser(zustand, e, ist, t) if e not in M else None
                F = (zustand.get('g_eigen') or {}).get(e) or {}
                if x is None and fach is not None:
                    F = zustand.setdefault('g_eigen', {}).setdefault(e, {})
                    p = self._prog(F, fach)
                    y = next((y for y in p['unser'] if _gleich(y[0], ist) and not _gleich(p['frei'], ist)), None)
                    if e in M:
                        if y is not None:
                            y[1] = t
                    elif y is None or t - y[1] > HAND_LUECKE_S:
                        if not _gleich(ist, p['frei']) and not any(_gleich(x_[0], ist) for x_ in F.get('sand') or []):   # das war ein Mensch
                            p.pop('frag', None)
                        p['frei'], p['unser'] = ist, [y for y in p['unser'] if t - y[1] <= HAND_LUECKE_S]
                    elif _tiefer(ist, y[2]):   # eben noch unsere Zahl, schon zurueckgestellt, und sie steht wieder da
                        x = [y[2], ist]
                if x is not None:
                    self._eigen_zurueck(zustand, e, x, t, hin)   # traegt danach wieder einen Merker
                if fach != F.get('fach') and (F or fach is not None):
                    F['fach'] = fach or ''
                    if e not in M:   # im Programm, das jetzt wieder gilt, steht etwas anderes als unsere Zahl
                        F['paare'] = [y for y in F.get('paare') or [] if y[3] != fach]

        # --- Haken fuer Unterklassen (WP_LEISTUNG_V1): eine Zahl, die jede Minute folgt, an Geraeten, die runden oder spaet melden; hier: genau ---
        def _merk_behalten(self, _eid):
            return False

        def _ablage_werte(self, _eid, m):
            return [x for x in (m.get('geschrieben'), m.get('verlangt')) if x is not None]

        def _ablage_merker(self, _eid, _basis, _gs):
            return None

        def _steht(self, M, eid, ist, ziel):
            """steht die Entity auf ziel? Zurueck auf den Grundwert zaehlt nur genau, und der Grundwert selbst ist nie eine angekommene Vorgabe"""
            m = M.get(eid) or {}
            return _gleich(ist, ziel) or ('basis' in m and not _gleich(ziel, m['basis']) and not _gleich(ist, m['basis']) and self._angekommen(eid, ist, ziel))

        def _nachfuehren(self, _eid, _m, _ist):
            pass

        def _angekommen(self, _eid, ist, ziel):
            return _gleich(ist, ziel)

        def _darf_warten(self, _eid, _m, _ziel):
            return False

        def _sicher_fremd(self, _eid, _m, _ist):
            """gesendet, nie angekommen, und jetzt steht ein dritter Wert: ist das sicher der Mensch?"""
            return False

        def _not_ablauf(self, zustand, t):
            """NOT_RUECKZUG_V1: Griffe kaputt oder eine Entity unlesbar -- eigene, lesbar noch stehende Nicht-Grundwerte, deren Ablauf vorbei ist (oder ohne
            Ablauf), kommen in _abgelaufen; die Nachsorge (Herzschlag) stellt sie auf den Grundwert. Merker bleiben, nichts wird vergessen."""
            if self._fremd:
                return
            M = self._M(zustand)
            for e, m in list(M.items()):
                if not isinstance(m, dict) or 'basis' not in m:
                    continue
                ist = ist_wert(self._werte, e)
                if ist is not None:
                    self._nachfuehren(e, m, ist)
                g = m.get('geschrieben')
                if ist is None or g is None or not _gleich(ist, g) or _gleich(g, m.get('basis')):
                    continue
                bis = _zahl(m.get('bis'))
                if bis is None or bis < t:
                    self._abgelaufen.append(e)
            self._ok = True

        def _bestaetigt(self, m, ziel, wand=None):
            m['geschrieben'] = ziel
            m.pop('verlangt', None)
            m.pop('wand', None)
            if _gleich(ziel, m.get('basis')):
                m['bis'] = None
            else:
                m['bis'] = (self.uhr() if wand is None else min(self.uhr(), wand)) + self.ablauf_s()

        def _normal_ziele(self, zustand):
            M = self._M(zustand)
            return dict((e, m['basis']) for e, m in M.items() if 'basis' in m and ist_wert(self._werte, e) is not None and not self._ruht(M, e)
                        and not _gleich(ist_wert(self._werte, e), m['basis']))   # SPAET_V1: was gerade nicht lesbar ist, wartet

        def entscheiden(self, soll, zustand):
            grund, teile, nein, ruhig = None, [], None, None
            if self._abgelaufen and getattr(self, '_nur_waechter', False) and (soll or {}).get('quelle') == 'Absicht' and (_zahl((soll.get('zusatz') or {}).get('ladeleistung_w')) or 0) <= 0:
                self._abgelaufen = []   # nur der Waechter fehlt, und diese Zeile laedt nicht aus dem Netz: sie gilt gleich
            if _zahl(zustand.get('g_lade_w')) is not None and not self._grenze_unsere(zustand):
                self._grenze_weg(zustand)   # LADEGRENZE_HALT_V1: nach dem Beenden oder dem Probelauf haelt nichts
            if soll and soll.get('quelle') == 'Absicht':
                voll = ladeziel_erreicht(soll)
                zus, ruhig = self._ruhig(zustand, soll.get('zusatz') or {}, voll)
                Z, R, teile, f = soll_werte(self.G, zus, self._werte)
                if f and ruhig and ruhig.get('laden_steht'):   # LADEGRENZE_HALT_V1: die stehende Grenze vertraegt sich nicht mit dem, was die neue Zeile sonst will -- der Plan geht vor
                    zustand.pop('g_lade_um', None)
                    zus, ruhig = self._ruhig(zustand, soll.get('zusatz') or {}, voll)
                    Z, R, teile, f = soll_werte(self.G, zus, self._werte)
                if not f and WAECHTER_PFLICHT and (_zahl((soll.get('zusatz') or {}).get('ladeleistung_w')) or 0) > 0:   # AKKU_WAECHTER_V1
                    ok_w, gw = akku_waechter(os.path.dirname(self.ablage) if getattr(self, 'ablage', None) else None, self.uhr())
                    if not ok_w:
                        f = 'Netzladen nur mit dem Waechter in Home Assistant: %s' % gw
                if f:
                    Z, R, teile, grund = {}, [], [], 'nicht stellbar: %s -- Normalzustand' % f
                    nein = grund
                else:
                    grund = 'Absicht ab %s: %s' % (str(soll.get('ab'))[11:16], ', '.join(teile) or 'frei')
            else:
                Z, R = {}, []
                q_ = (soll or {}).get('quelle') or 'ohne Absicht'
                grund = q_ if q_.startswith('Normalzustand') else 'Normalzustand (%s)' % q_   # P1-C18: nie 'Normalzustand (Normalzustand)'
            schutz = None
            if self._motor:
                schutz = '%s -- nur der Normalzustand' % self._motor
            elif self._abgelaufen:
                schutz = 'Herzschlag: Ablauf vorbei (Laufluecke) -- zurueck auf den Grundwert'
                if self._zeile is not None and Z:
                    zustand['g_sperr_zeile'] = self._zeile
            elif self._zeile is not None and self._zeile == zustand.get('g_sperr_zeile') and Z:
                schutz = 'die Zeile ab %s hat der Ablauf schon beendet -- kein neuer Wert aus derselben Zeile' % self._zeile
            schutz = schutz or self._spaet_sperre(zustand, Z)
            self._schutz_grund = schutz or nein
            if schutz:
                Z, R, teile, grund = {}, [], [], schutz
            if not Z and (schutz or nein or (soll or {}).get('quelle') != 'Absicht'):   # LADEGRENZE_HALT_V1: zurueck auf den Grundwert -- keine Grenze steht mehr
                zustand.pop('g_lade_w', None)
                zustand.pop('g_lade_um', None)
                ruhig = None
            N = self._normal_ziele(zustand)
            ziele = dict(N)
            ziele.update(Z)
            self._ziele, self._reihe, self._teile = ziele, R, teile
            self._E = {'soll': dict(ziele), 'grund': grund, 'stufe': len(teile), 'teile': dict({'griffe': list(teile)}, **(ruhig or {})), 'zustand': {}, 'fehler': False}
            return self._E

        def _grenze_weg(self, zustand, eid=None):
            """LADEGRENZE_HALT_V1: keine Grenze steht mehr. eid: nur, wenn die Entity zu den Griffen des Ladens gehoert -- der Mensch, das Geraet selbst oder die HA-Regel hat sie verstellt."""
            if eid is None or any(eid == schluessel(s_) for n_ in ('nicht_laden', 'laden_grenze') for s_ in self.G.get(n_) or []):
                zustand.pop('g_lade_w', None)
                zustand.pop('g_lade_um', None)

        def _grenze_unsere(self, zustand):
            """LADEGRENZE_HALT_V1: halten darf nur, was wirklich am Geraet gilt: eine Entity des Ladens traegt unseren Merker, oder die Werte der Grenze stehen dort (sie kann gleich dem Grundwert sein)"""
            M = self._M(zustand)
            if any(schluessel(s_) in M for n_ in ('nicht_laden', 'laden_grenze') for s_ in self.G.get(n_) or []):
                return True
            Z, _r, _t, f = soll_werte(self.G, {'laden_max_w': _zahl(zustand.get('g_lade_w'))}, self._werte)
            return not f and bool(Z) and all(self._steht(M, e, ist_wert(self._werte, e), v) for e, v in Z.items())

        def _ruhig(self, zustand, zusatz, voll=False):
            """LADEGRENZE_RUHIG_V1: -> (Zusatz mit der Grenze, die gilt, None | beide Zahlen fuer den Kanal). Merkt sie im Zustand (g_lade_w, fehlt = frei; g_lade_um = letzter Wechsel);
            ein zweiter Aufruf im selben Lauf gibt dasselbe. LADEGRENZE_HALT_V1: gewechselt wird fruehestens nach RUHIG_HALT_S, auch auf 0 und auf frei;
            voll = das Ladeziel ist erreicht: dann gilt die Sperre sofort, sonst luede er noch eine halbe Stunde darueber (gemessen bis zehn Punkte)."""
            neu, alt, t = _zahl(zusatz.get('laden_max_w')), _zahl(zustand.get('g_lade_w')), self.uhr()
            if (neu is None and zusatz.get('laden_max_w') is not None) or (neu is not None and neu < 0) or (_zahl(zusatz.get('ladeleistung_w')) or 0) > 0:
                zustand.pop('g_lade_w', None)   # neben Netzladen gilt keine Ruhe, und danach gilt die naechste Grenze sofort
                zustand.pop('g_lade_um', None)
                return zusatz, None
            w = None if neu is None else ruhige_grenze(alt, neu)
            steht = not (voll and w == 0) and grenze_steht(alt, w, _zahl(zustand.get('g_lade_um')), t)
            if steht:
                w = alt
            elif w != alt:
                zustand['g_lade_um'] = t
            zustand['g_lade_w'] = w
            if w is None:
                zustand.pop('g_lade_w')   # frei
            if w == neu:
                return zusatz, None
            zus = dict(zusatz, laden_max_w=w)
            if w is None:
                zus.pop('laden_max_w')
            return zus, dict({'laden_w': w, 'laden_plan_w': neu}, **({'laden_steht': True} if steht else {}))

        def _spaet_sperre(self, zustand, Z):
            """SPAET_V1: -> Grund, solange der letzte Versuch gescheitert ist (dann gelten die Grundwerte), sonst None"""
            P = zustand.get('g_spaet') if isinstance(zustand.get('g_spaet'), dict) else {}
            b = _zahl(P.get('sperre_bis'))
            if Z and b is not None and self.uhr() < b:
                return '%s wird nach dem Umschalten nicht bedienbar -- naechster Versuch in %.0f min' % (P.get('was') or 'eine Einstellung', (b - self.uhr()) / 60.0 + 0.5)
            return None

        def _reihe_zurueck(self, zustand, L):
            """SPAET_V1: Ruecknahmen in umgekehrter Schreibfolge (nr, nur Schritt-fuer-Schritt gestellte), sonst umgekehrte Griff-Reihenfolge"""
            M = self._M(zustand)
            return sorted(L, key=lambda e: -(((M.get(e) or {}).get('nr')) or 0))

        def abweichung(self, soll, ist, zustand):
            E = self.entscheiden(soll, zustand)
            M = self._M(zustand)
            ziel = E['soll']
            zurueck = self._reihe_zurueck(zustand, [e for e in list(reversed(entities(self.G))) + self._merk_entities() if e in ziel and e not in self._reihe and not _gleich(ist_wert(self._werte, e), ziel[e])])
            neu = [e for e in self._reihe if not _gleich(ist_wert(self._werte, e), ziel[e]) and e not in self._unruhig]
            GE = zustand.get('g_erneuert') if isinstance(zustand.get('g_erneuert'), dict) else {}
            self._erneuern = set(schluessel(s) for n in self._teile for s in self.G.get(n) or [] if _zahl(s.get('erneuern_s')) and schluessel(s) not in neu   # ERNEUERN_V1: der Befehl laeuft im Geraet ab
                                 and self.uhr() - (_zahl(GE.get(schluessel(s))) or 0) >= _zahl(s['erneuern_s']))
            neu += [e for e in self._reihe if e in self._erneuern]
            self._diff = [(e, ziel[e]) for e in zurueck + neu]
            P = zustand.get('g_spaet')
            if not self._diff and isinstance(P, dict) and P.pop('seit', None) is not None and not P.get('sperre_bis'):   # der Rest ist doch noch angekommen: die Uhr beginnt neu
                zustand.pop('g_spaet', None)
            for k in [k for k in self._nachlauf_stand(zustand) if k not in [x for x, _s in nachlauf(self.G, self._teile)] and k not in M]:   # GERAET_RUECKFALL_V1: vorbei und zurueck
                self._nachlauf_stand(zustand).pop(k)
            return bool(self._diff) or bool(self._knopf(zustand)) or bool(self._nachlauf_faellig(zustand))   # KNOPF_V1: ein offener Druck wird nachgeholt

        def _senden(self, eid, ziel, gesendet):
            self._frist()
            self._vor_dienst()   # FREMD_HA_V1: vor JEDEM schreibenden Dienst
            dom, dn, daten = dienst_fuer(eid, ziel)
            a = self.ha.dienst(dom, dn, daten)
            gesendet.append({'dienst': '%s.%s' % (dom, dn), 'daten': dict(daten), 'antwort': str(a or '')[:60]})

        def _druecken(self, zustand, gesendet):
            """KNOPF_V1: die offenen Knoepfe druecken; der Merker faellt erst nach dem Druck"""
            K, D, NN = self._knopf(zustand), self._druck(zustand), zustand.setdefault('g_druck_n', {})
            for e in sorted(K):
                self._frist()
                d, dom = D.get(e), e.split('.', 1)[0]
                if d is not None:   # DRUCK_LESEN_V1
                    rest = d['seit'] + nachlesen_s(self.G, e) - self.uhr()
                    if rest > 0:
                        raise RuntimeError('Befehl mit Fehler beantwortet%s, in %.0f min wird nachgelesen' % ('' if (_zahl(NN.get(e)) or 0) < 3 else ' (%d-mal, Verbindung pruefen)' % NN[e], math.ceil(rest / 60.0)))
                    falsch = [(x, z) for x, z in d['soll'].items() if not _gleich(ist_wert(self._werte, x), z)]
                    if not falsch:   # im Geraet steht das Verlangte: er kam an
                        o = zustand.setdefault('g_druck_ok', {}).get(e) or {}
                        zustand['g_druck_ok'][e] = {'um': self.uhr(), 'soll': d['soll'], 'vor': d.get('vor') or {}, 'n': o.get('n', 0) if self.uhr() - (_zahl(o.get('um')) or 0) < 2 * DRUCK_DOCH_S else 0}
                        for q in (D, K, NN):
                            q.pop(e, None)
                        continue
                    for x, z in falsch:   # die Zahl traegt wieder den alten Wert -- ein Druck allein schriebe den
                        self._senden(x, z, gesendet)
                self._vor_dienst()
                try:
                    a = self.ha.dienst(dom, 'press', {'entity_id': e})
                except Exception as x_:   # noqa: BLE001
                    if (_zahl(getattr(x_, 'code', None)) or 0) >= 500 and nachlesen_s(self.G, e) > 0:   # HA sagt: das Geraet antwortete nicht richtig. Ein 4xx oder keine Verbindung zu HA: nichts ging hinaus
                        NN[e] = int(_zahl(NN.get(e)) or 0) + 1
                        so = d['soll'] if d is not None else self._druck_soll(zustand, e)
                        D[e] = {'seit': self.uhr(), 'soll': so, 'vor': d.get('vor') or {} if d is not None else {x: (self._M(zustand).get(x) or {}).get('vor') for x in so}}
                        self.speichern()
                        raise RuntimeError('Befehl mit Fehler beantwortet, wird nachgelesen')
                    raise
                gesendet.append({'dienst': '%s.press' % dom, 'daten': {'entity_id': e}, 'antwort': str(a or '')[:60]})
                for q in (D, K, NN):
                    q.pop(e, None)
            self.speichern()

        def _nachlauf_stand(self, zustand):
            """GERAET_RUECKFALL_V1: {Betriebsart: {zuletzt (letzte angenommene Laufzeit), ablauf_s, umgeschaltet, n (Fehlschlaege in Folge)}}"""
            N = zustand.get('g_nachlauf')
            if not isinstance(N, dict):
                N = zustand['g_nachlauf'] = {}
            return N

        def _selbst_zurueck(self, zustand, e, t):
            """GERAET_RUECKFALL_V1: gehoert e zu einem Griff, dessen Laufzeit im Geraet abgelaufen ist (oder nie ankam)? Steht dann der Grundwert da, war es das Geraet"""
            for n, L in self.G.items():
                for k, _s in nachlauf(self.G, [n]) if any(schluessel(s) == e for s in L if not ist_knopf(s['entity'])) else ():
                    q = self._nachlauf_stand(zustand).get(k)
                    if isinstance(q, dict) and _zahl(q.get('umgeschaltet')) is not None and (_zahl(q.get('zuletzt')) is None or t >= q['zuletzt'] + (_zahl(q.get('ablauf_s')) or 0)):
                        return True
            return False

        def _nachlauf_faellig(self, zustand):
            N, M, t, r = self._nachlauf_stand(zustand), self._M(zustand), self.uhr(), []
            for k, s in nachlauf(self.G, self._teile):
                m = M.get(k) or {}
                if not _gleich(m.get('geschrieben') if m.get('verlangt') is None else m['verlangt'], self._ziele.get(k)):   # noch nicht von uns umgeschaltet
                    continue
                q = N.get(k) if isinstance(N.get(k), dict) else {}
                if _zahl(q.get('zuletzt')) is None or t - q['zuletzt'] >= _zahl(s['erneuern_s']):
                    r.append((k, s))
            return r

        def _nachlauf_senden(self, zustand, gesendet):
            """GERAET_RUECKFALL_V1: die Laufzeit nach der Betriebsart senden bzw. erneuern. Nach dem Umschalten gibt das Geraet nur Sekunden, darum gleich und mit Wiederholung;
            kommt sie zweimal nicht an, geht der Griff zurueck (nie still ohne Laufzeit weiterladen)"""
            for k, s in self._nachlauf_faellig(zustand):
                q = self._nachlauf_stand(zustand).setdefault(k, {})
                q.setdefault('umgeschaltet', self.uhr())
                q['ablauf_s'] = _zahl(s['wert'])
                self.speichern()
                t0 = self.mono()
                while True:
                    try:
                        z = self.ha.zustand(s['entity'])
                        if not isinstance(z, dict) or z.get('state') == 'unavailable':
                            raise RuntimeError('%s nicht lesbar' % s['entity'])
                        self._senden(s['entity'], _zahl(s['wert']), gesendet)
                        q.update(zuletzt=self.uhr(), n=0)
                        break
                    except Exception as x:   # noqa: BLE001
                        if self.mono() - t0 >= ABLAUF_VERSUCH_S:
                            q['n'] = int(_zahl(q.get('n')) or 0) + 1
                            if q['n'] >= 2 and (_zahl(q.get('zuletzt')) is None or self.uhr() - q['zuletzt'] >= 2 * _zahl(s['erneuern_s'])):
                                zustand['g_spaet'] = {'sperre_bis': self.uhr() + ABLAUF_SPERRE_S, 'was': 'Laufzeit %s' % s['entity']}
                            raise RuntimeError('Laufzeit: %s' % rahmen.fehler_text(x, 80))
                        self._warte(1.0)

        def _nachlauf_zuletzt(self, zustand, gesendet, F):
            try:
                self._nachlauf_senden(zustand, gesendet)
            except Exception as x:   # noqa: BLE001
                F.append(rahmen.fehler_text(x, 120))

        def _druck_doch_nicht(self, zustand, e, ist, t):
            """DRUCK_LESEN_V1 (Gegenleser 24.12.2026): angenommen, obwohl seither nichts gelesen wurde (Stick weg)? Dann springt die Zahl spaeter genau auf den Wert vor unserem Schreiben.
            Hoechstens zweimal in Folge -- stellt ihn der Mensch immer wieder so, ist es seine Hand"""
            for q in (zustand.get('g_druck_ok') or {}).values():
                vor = q['vor'].get(e)
                if vor is not None and _gleich(ist, vor) and not _gleich(ist, q['soll'].get(e)) and t - q['um'] <= DRUCK_DOCH_S and q['n'] < 2:
                    q['vor'].pop(e)
                    if not q.get('gezaehlt'):
                        q['n'], q['gezaehlt'] = q['n'] + 1, True
                    return True
            return False

        def _druck_soll(self, zustand, knopf):
            """DRUCK_LESEN_V1: was die Zahlen neben diesem Knopf nach dem Druck im Geraet zeigen muessen"""
            M, r = self._M(zustand), {}
            for e in [e for e, L in knoepfe(self.G).items() if knopf in L]:
                m = M.get(e) or {}
                w = m.get('verlangt') if m.get('verlangt') is not None else m.get('geschrieben')
                r[e] = ist_wert(self._werte, e) if w is None else w
            return r

        def _setzen(self, zustand, eid, ziel, gesendet, zurueck=False):
            """eine Entity stellen: Grundwert merken (nur wenn sie einen hat), Knopf vormerken, senden"""
            M, K = self._M(zustand), self._knopf(zustand)
            m = M.setdefault(eid, {})
            vor = ist_wert(self._werte, eid)
            if 'basis' not in m and vor is not None:
                m['basis'] = vor   # der Grundwert: der Wert vor unserer ersten Aenderung
            m['verlangt'], m['wand'] = ziel, self.uhr()
            self._gesendet(zustand, eid, ziel, m.get('basis'))
            kn = knoepfe(self.G).get(eid) or []
            if any(nachlesen_s(self.G, x) for x in kn):   # DRUCK_LESEN_V1
                m['vor'] = vor
            if K and domain_art(eid) != 'zahl' and not zurueck:   # KNOPF_V1: erst uebernehmen, dann die Betriebsart; zurueck haelt ein Knopf nichts auf
                self._druecken(zustand, gesendet)
            for x in kn:
                K[x] = self.uhr()
                self._druck(zustand).pop(x, None)   # DRUCK_LESEN_V1: ein neuer Wert braucht einen neuen Druck
            self._ablage_sync()
            self.speichern()
            self._senden(eid, ziel, gesendet)
            if nachlauf(self.G, self.G) and not zurueck and any(k == eid for k, _s in nachlauf(self.G, self._teile)):   # GERAET_RUECKFALL_V1: neu umgeschaltet, die Laufzeit beginnt neu
                self._nachlauf_stand(zustand)[eid] = {'umgeschaltet': self.uhr(), 'n': _zahl((self._nachlauf_stand(zustand).get(eid) or {}).get('n')) or 0}
            m['raus'] = True   # angenommen; ob er steht, sagt das Zuruecklesen
            if any(schluessel(s) == eid and s.get('erneuern_s') for L in self.G.values() for s in L):   # ERNEUERN_V1: erst wenn HA ihn angenommen hat
                zustand.setdefault('g_erneuert', {})[eid] = self.uhr()

        def _zurueck(self, zustand, L, gesendet, t0=None):
            """ZURUECK_EINZELN_V1 (Zweitpruefer A4, A5): jede Ruecknahme fuer sich -- was scheitert oder nicht folgt, haelt die anderen nicht auf. t0: Schritt fuer Schritt
            bestaetigt. -> (gesendete [(k, ziel)], offene [(k, ziel)], Fehler [Text])"""
            M, gut, offen, F = self._M(zustand), [], [], []
            for eid, ziel in L:
                try:
                    if t0 is not None:
                        z = self.ha.zustand(eid_von(eid))
                        if isinstance(z, dict):
                            self._werte[eid] = z
                        if ist_wert(self._werte, eid) is None:   # mit dem Oeffner schon weg: der Merker wartet, bis sie wieder da ist
                            continue
                    if t0 is None or not _gleich(ist_wert(self._werte, eid), ziel):
                        self._setzen(zustand, eid, ziel, gesendet, zurueck=True)
                    if t0 is not None and not self._warten_auf(M, eid, ziel, t0):
                        offen.append((eid, ziel))
                        continue
                    gut.append((eid, ziel))
                except Exception as x:   # noqa: BLE001
                    offen.append((eid, ziel))
                    F.append('%s: %s' % (eid, rahmen.fehler_text(x, 80)))
            return gut, offen, F

        def _druecken_zuletzt(self, zustand, gesendet, F):
            if self._knopf(zustand):   # KNOPF_V1
                try:
                    self._druecken(zustand, gesendet)
                except Exception as x:   # noqa: BLE001 -- der Druck bleibt gemerkt
                    F.append('Knopf: %s' % rahmen.fehler_text(x, 80))

        def _neu_gestellt(self, zustand):
            """GERAET_ANGESAGT_V1, WERT_ANGESAGT_V1: was die Griffe neu oder anders stellen"""
            from basis import treiber_geraet as tg_
            H, M, r = self.stellt_hier(zustand), self._M(zustand), []
            self._wechsel = [d_[0] for d_ in self._diff if d_[0] in self._reihe and d_[0] in H and d_[0] not in self._erneuern]   # ein anderer Wert an einer Entity, die schon von uns steht (Netzladen -> halten)
            if self._wechsel and not tg_.WERT_ANGESAGT:
                return []
            self._wechsel = [e for e in self._wechsel if e not in self._folgt()]
            for d_ in self._diff:
                e, ist = d_[0], ist_wert(self._werte, d_[0])
                b = (M.get(e) or {}).get('basis', ist)
                if e in self._reihe and (e not in H or e in self._wechsel) and ist is not None and not _gleich(d_[1], b):
                    r.append((d_, e, d_[1], b))
            return r

        def _folgt(self):
            return getattr(self, 'folgt', None) or []

        def _ansage_halten(self, N):
            """die Griffe warten als Ganzes (ihre Reihenfolge zaehlt), Ruecknahmen und ein offener Druck gehen hinaus. Wechselt dabei eine Entity, die schon von uns steht, warten
            auch die Ruecknahmen: bis dahin gilt der alte Griff ganz, nie halb. Was jede Minute folgt oder nur aufgefrischt wird, geht weiter hinaus."""
            H = self.stellt_hier(self._z)
            weiter = [e for e in list(self._folgt()) + list(self._erneuern) if e in H]
            self._diff = [d_ for d_ in self._diff if d_[0] in weiter or (d_[0] not in self._reihe and not self._wechsel)]
            return bool(self._diff) or bool(self._knopf(self._z))

        def schreiben(self, soll, ist, zustand):
            gesendet = []
            Z = [x for x in self._diff if x[0] not in self._reihe]
            N = [x for x in self._diff if x[0] in self._reihe]
            if N and (_zahl((soll.get('zusatz') or {}).get('ladeleistung_w')) or 0) > 0:   # NETZ_VORHER_V1 (Zweitpruefer 3 C2): vor dem Senden gemerkt -- geht die Antwort verloren, weiss der
                zustand['netz_lud'], zustand['zuletzt'] = True, None                       # naechste Lauf trotzdem, dass hier Netzladen steht; die letzte bestaetigte Zeile gilt nicht mehr
            aus = any(ist_modus(e) and any(x == eid_von(e) for x, _z in Z) for e, _z in N)   # GRIFF_MODUS_V1: erst die Soll-Temperatur zurueck und bestaetigt, dann ausschalten
            if aus or any(ist_wert(self._werte, e) is None for e in entities(self.G)) or any((m or {}).get('nr') for m in self._M(zustand).values() if isinstance(m, dict)):
                return self._schritte(zustand, gesendet, Z, N)   # SPAET_V1
            _gut, _offen, F = self._zurueck(zustand, Z, gesendet)
            try:
                for eid, ziel in N:
                    self._setzen(zustand, eid, ziel, gesendet)
            except Exception as x:   # noqa: BLE001
                F.append(rahmen.fehler_text(x, 120))
            else:
                self._druecken_zuletzt(zustand, gesendet, F)
            self._nachlauf_zuletzt(zustand, gesendet, F)
            self._ablage_sync()
            if F:
                return {'ok': False, 'gesendet': gesendet, 'fehler': '; '.join(F)[:240]}
            return {'ok': True, 'gesendet': gesendet}

        def _schritte(self, zustand, gesendet, Z, N):
            """SPAET_V1: einzeln stellen, jeden Schritt bestaetigt; was gerade nicht lesbar ist, kommt an die Reihe, sobald der Oeffner davor steht. Ohne
            Wert ('unknown') gestellt wird erst, wenn alles andere steht. _diff traegt danach nur noch, was offen ist."""
            t0, M, offen = self.mono(), self._M(zustand), list(N)
            _gut, rest, F = self._zurueck(zustand, Z, gesendet, t0)
            nr = max([int(_zahl(m.get('nr')) or 0) for m in M.values() if isinstance(m, dict)] + [0])
            while offen:
                self._frist()
                dran = None
                for eid, ziel in offen:
                    if ist_wert(self._werte, eid) is None or eid in oeffner_alle(self.G):
                        z = self.ha.zustand(eid_von(eid))
                        if isinstance(z, dict):
                            self._werte[eid] = z
                    if ist_wert(self._werte, eid) is not None:
                        dran = (eid, ziel)
                        break
                if dran is None and all(_state(self._werte, e) == 'unknown' for e, _z in offen):   # da, aber ohne Wert: stellen geht, zurueck nicht
                    dran = offen[0]
                if dran is not None:
                    eid, ziel = dran
                    if eid in self._erneuern or not _gleich(ist_wert(self._werte, eid), ziel):
                        self._erneuern.discard(eid)
                        nr += 1
                        self._setzen(zustand, eid, ziel, gesendet)
                        M[eid].setdefault('nr', nr)
                        fest = self._warten_auf(M, eid, ziel, t0)
                        if not fest:
                            break
                    offen.remove(dran)
                    continue
                if self.mono() - t0 >= SPAET_S:
                    break
                self._warte(0.5)
            self._diff = rest + offen
            self._druecken_zuletzt(zustand, gesendet, F)
            self._nachlauf_zuletzt(zustand, gesendet, F)
            P = zustand.get('g_spaet') if isinstance(zustand.get('g_spaet'), dict) else {}
            if not offen:
                if (_zahl(P.get('sperre_bis')) or 0) <= self.uhr():   # die Sperre ueberlebt das Zurueckstellen
                    zustand.pop('g_spaet', None)
                self._ablage_sync()
                if rest or F:
                    return {'ok': False, 'gesendet': gesendet, 'fehler': ('zurueck: %s -- wird wiederholt' % ('; '.join(F) or ', '.join(eid_von(e) for e, _z in rest) + ' nicht auf dem Grundwert'))[:240]}
                return {'ok': True, 'gesendet': gesendet}
            P.setdefault('seit', self.uhr())
            P['was'] = ', '.join(eid_von(e) for e, _z in offen)[:200]
            if self.uhr() - P['seit'] >= SPAET_AUF_S:
                P.update(sperre_bis=self.uhr() + SPAET_SPERRE_S)
                P.pop('seit', None)
            zustand['g_spaet'] = P
            self._ablage_sync()
            return {'ok': False, 'gesendet': gesendet, 'fehler': '%s nach dem Umschalten noch nicht bedienbar oder nicht auf dem Soll -- wird wiederholt' % P['was']}

        def _warten_auf(self, M, eid, ziel, t0):
            while True:
                z = self.ha.zustand(eid_von(eid))
                if isinstance(z, dict):
                    self._werte[eid] = z
                if self._steht(M, eid, ist_wert(self._werte, eid), ziel):
                    m = M.setdefault(eid, {})
                    self._bestaetigt(m, ziel, _zahl(m.get('wand')))
                    if 'basis' in m and _gleich(ziel, m['basis']):
                        M.pop(eid, None)
                    return True
                if self.mono() - t0 >= SPAET_S:
                    return self._darf_warten(eid, M.get(eid) or {}, ziel)
                self._frist()
                self._warte(0.5)

        def zuruecklesen(self, soll, zustand):
            t0 = self.mono()
            M = self._M(zustand)
            offen = list(self._diff)
            while offen:
                self._frist()
                rest = []
                for eid, ziel in offen:
                    z = self.ha.zustand(eid_von(eid))
                    W1 = {eid: z} if isinstance(z, dict) else {}
                    if ist_wert(W1, eid) is None and (M.get(eid) or {}).get('nr') and _gleich(ziel, M[eid].get('basis')):   # SPAET_V1: zurueckgestellt, der Oeffner ist schon wieder zu
                        M.pop(eid, None)
                    elif self._steht(M, eid, ist_wert(W1, eid), ziel):
                        m = M.setdefault(eid, {})
                        self._bestaetigt(m, ziel, _zahl(m.get('wand')))
                        if _gleich(ziel, m.get('basis')):
                            M.pop(eid, None)   # zurueck auf dem Grundwert: vergessen
                        if isinstance(z, dict):
                            self._werte[eid] = z
                    else:
                        rest.append((eid, ziel))
                offen = rest
                if offen and self.mono() - t0 >= ZURUECK_WARTE_S:
                    self._ablage_sync()
                    if all(self._darf_warten(x[0], M.get(x[0]) or {}, x[1]) for x in offen):
                        return {'ok': True, 'hinweise': ['%s noch nicht bestaetigt' % ', '.join(x[0] for x in offen)]}
                    return {'ok': False, 'fehler': '%s nach %.0f s nicht auf dem Soll -- wird wiederholt' % (', '.join(x[0] for x in offen), self.mono() - t0)}
                if offen:
                    self._warte(0.5)
            if not any('basis' in m for m in M.values() if isinstance(m, dict)):   # SPAET_V1: alles zurueck -- was nie einen Grundwert hatte, ist nicht mehr unseres
                M.clear()
            self._ablage_sync()
            return {'ok': True, 'hinweise': ['bestaetigt nach %.1f s' % (self.mono() - t0)]}

        def _unsere_nicht_normal(self, zustand):
            M = zustand.get('g_akku') if isinstance(zustand.get('g_akku'), dict) else {}
            r = []
            for e in list(reversed(entities(self.G))) + list(reversed(self._merk_entities())):   # NOT_RUECKZUG_V1: auch Merker ohne Griff
                m = M.get(e)
                if not isinstance(m, dict) or 'basis' not in m:
                    continue
                ist = ist_wert(self._werte, e) if self._werte else None
                if ist is not None:
                    self._nachfuehren(e, m, ist)
                g, b = m.get('geschrieben'), m.get('basis')
                if g is not None and _gleich(ist, g) and not _gleich(g, b):
                    r.append((e, b, None))
            r = sorted(r, key=lambda x: -(M[x[0]].get('nr') or 0))   # SPAET_V1: umgekehrte Schreibfolge
            return r + [(x, KNOPF_WERT, None) for x in sorted(zustand.get('g_knopf') if isinstance(zustand.get('g_knopf'), dict) else {})]   # KNOPF_V1: ein offener Druck ist noch nicht zurueck

        def _normal_stellen(self, zustand, liste, grund):
            gesendet = []
            self._z = zustand   # die Ablage folgt diesem Zustand (Nachsorge: GeraetTeil.nachsorge ruft danach _ablage_sync)
            M = self._M(zustand)
            gut, _offen, F = self._zurueck(zustand, [(e, z_) for e, z_, _k in liste if not ist_knopf(e)], gesendet)
            self._druecken_zuletzt(zustand, gesendet, F)
            del M
            self._diff = gut
            self._rueck_fehler = '; '.join(F)[:160] or None
            r = self.zuruecklesen(None, zustand) if gut else {'ok': True}
            return bool(r.get('ok')) and not F, gesendet

        def beenden(self, zustand):
            try:
                self._reset()
                self._z = zustand
                self._werte = self.werte_lesen()
                L = self._unsere_nicht_normal(zustand)
                if not L:
                    return {'ok': True, 'gesendet': [], 'text': 'nichts von uns gestellt'}
                gesendet = []
                M = self._M(zustand)
                gut, _offen, F = self._zurueck(zustand, [(e, z_) for e, z_, _k in L if not ist_knopf(e)], gesendet)
                for eid, ziel in gut:   # BEENDEN_BESTAETIGT_V1: der Merker faellt erst, wenn sie auf dem Grundwert steht -- sonst gaelte nach dem Neustart unser Wert als Grundwert
                    try:
                        z = self.ha.zustand(eid_von(eid))
                    except Exception:   # noqa: BLE001 -- nicht lesbar: der Merker bleibt
                        continue
                    if isinstance(z, dict):
                        self._werte[eid] = z
                        if _gleich(ist_wert(self._werte, eid), ziel):
                            M.pop(eid, None)
                self._druecken_zuletzt(zustand, gesendet, F)
                self._ablage_sync()
                if F:
                    return {'ok': False, 'fehler': 'Beenden: %s' % '; '.join(F)[:200], 'gesendet': gesendet}
                return {'ok': True, 'gesendet': gesendet}
            except Exception as e:
                return {'ok': False, 'fehler': 'Beenden: %s' % rahmen.fehler_text(e, 100), 'gesendet': []}

        def ablauf(self, zustand):
            M = zustand.get('g_akku') if isinstance(zustand.get('g_akku'), dict) else {}
            B = [_zahl(m.get('bis')) for m in M.values() if isinstance(m, dict) and not _gleich(m.get('geschrieben'), m.get('basis'))]
            B = [b for b in B if b is not None]
            return min(B) if B else None

        def stellt_hier(self, zustand):
            return dict((e, ist_wert(self._werte, e)) for e, _b, _k in self._unsere_nicht_normal(zustand) if not ist_knopf(e))

        def basis_kanal(self, zustand):
            M = zustand.get('g_akku') if isinstance(zustand.get('g_akku'), dict) else {}
            return dict((e, m['basis']) for e, m in M.items() if isinstance(m, dict) and 'basis' in m)

    return AkkuTeil


_KLASSE = []


def AkkuTeil(*a, **k):
    if not _KLASSE:
        _KLASSE.append(_teil_klasse())
    return _KLASSE[0](*a, **k)


def ist_teil(dev):
    return bool(_KLASSE) and isinstance(dev, _KLASSE[0])


def anschluss_holen(anlage_mod=None):
    """ANSCHLUSS_V1: -> (Grenze in kW oder None, {netz, lade, entlade: Vorzeichen-Faktor}). Standort unlesbar -> 0 kW: der Akku laedt dann nicht aus dem Netz. Wirft nie."""
    try:
        if anlage_mod is None:
            from basis import anlage as anlage_mod
        g = anschluss.grenze_kw(anlage_mod)
        return g, ({} if g is None or not hasattr(anlage_mod, 'faktor') else dict((k, anlage_mod.faktor(r)) for k, r in ROLLEN_NETZ))
    except Exception:   # noqa: BLE001
        return 0.0, {}


def rollen_holen(anlage_mod=None, netz=False):
    """-> {soc, wp, auto: entity|None} -- eine Rolle ohne Zuordnung ist None. Wirft nie."""
    out = {}
    try:
        if anlage_mod is None:
            from basis import anlage as anlage_mod
    except Exception:
        anlage_mod = None
    for k, r in ROLLEN + (ROLLEN_NETZ if netz else ()):
        try:
            out[k] = anlage_mod.ent(r) if anlage_mod is not None else None
        except Exception:
            out[k] = None
    return out


def lauf(g, ha, scharf=False, ordner=None, absicht=None, t=None, anlage_mod=None, teil=None, rueckzug=False):
    """AKKU_HA_V1: ein Lauf fuer das Akku-Geraet (statt treiber_geraet.geraet_lauf): Rahmen-Lauf + Nachsorge + Kanal. Wirft nie."""
    from basis import treiber_geraet as tg
    ordner = ordner or rahmen.ordner_std()
    t = t or rahmen.jetzt()
    ap = absicht or rahmen.absicht_std()
    name = g.get('stellweg') or 'ding_%s' % g.get('id')
    d = os.path.join(ordner, rahmen._sauber_name(name))
    if teil is not None and ist_teil(teil):
        dev = teil
    elif teil is not None:   # ein Teil anderer Art (der Standort wechselte die Art): dieselbe Uhr, dasselbe Budget
        dev = AkkuTeil(ha, g, name, uhr=teil.uhr, schlaf=teil.schlaf, mono=teil.mono, motor_ordner=teil.motor_ordner, max_s=teil.max_s)
    else:
        dev = AkkuTeil(ha, g, name)
    dev.g0 = g
    dev.ablage = d
    dev.max_kw, dev.faktoren = anschluss_holen(anlage_mod)   # ANSCHLUSS_V1
    dev.rollen = rollen_holen(anlage_mod, dev.max_kw is not None)
    try:
        sw = tg.stellweg_des_geraets(name, g, anlage_mod)
    except Exception as e:
        erg = {'fassung': FASSUNG, 'stellweg': name, 'treiber': tg.STELLER, 'stand': rahmen.iso(t), 'betrieb': 'schatten', 'meldungen': [],
               'status': 'FEHLER: Standort: %s -- stellt nichts' % rahmen.fehler_text(e, 120), 'soll': None, 'ist': None, 'geschrieben': False,
               'wuerde_schreiben': False, 'art': ART}
        os.makedirs(d, exist_ok=True)
        rahmen._kanal(d, erg)
        return erg
    dev._normal_wort = sw['normal']['wort']
    hm = _zahl((g.get('schutz') or {}).get('hand_min'))
    sw['hand_pause_s'] = hm * 60.0 if hm is not None and hm >= 0 else HAND_PAUSE_S_VORGABE   # Hand am Akku: Vorgabe 15 min (nie 0)
    motor_aus = tg.motor_scharf_grund(name, False)
    dev.motor_sofort = tg.motor_sofort(name, False)
    if motor_aus:
        sw['nicht_scharf'] = 'Motor: %s' % motor_aus
    a, _ga = rahmen.absicht_lesen(ap, t)
    zl = rahmen.soll_aus_absicht(a, name, t)[0] if a is not None else None
    dev._zeile = zl.get('ab') if zl else None
    dev.fehlt_normal = True   # FEHLT_FREI_V1 (Zweitpruefer 3 C1): nennt eine gute Absicht den Akku nicht, geht zurueck, was die App gestellt hat -- sonst liefe ein Netzladen weiter
    dev.umfeld = {}
    dev.uebernahme = tg._darf_vorab(name, scharf, sw, d, anlage_mod, sw)
    erg = rahmen.lauf(name, dev, scharf, sw, dev.schutz(), ordner, ap, t, None, anlage_mod)
    try:
        erg = dev.nachsorge(name, erg, d, ordner, rueckzug)
    except Exception as e:
        erg['status'] = 'FEHLER: Nachsorge: %s (Lauf: %s)' % (rahmen.fehler_text(e, 100), str(erg.get('status'))[:100])
    return kanal_fertig(dev, d, wirkung_pruefen(dev, d, erg, anlage_mod))


def wirkung_pruefen(dev, d, erg, anlage_mod=None):
    """WIRKUNG_V1: steht ein Griff, der den Akku anhaelt, und die Messung zeigt WIRKUNG_NACH_S lang das Gegenteil -> Status FEHLER. Wirft nie."""
    if not WIRKUNG:
        return erg
    try:
        zp = os.path.join(d, 'zustand.json')
        z, _g = rahmen.json_lesen(zp)
        if not isinstance(z, dict):
            return erg
        T = [x for x in dev._teile if x in ('halten', 'nicht_laden', 'netzladen')] if str(erg.get('status')).startswith('OK') and erg.get('betrieb') == 'scharf' else []
        alt, t = z.get('g_wirkung'), dev.uhr()
        if not T:
            if alt is not None:
                z.pop('g_wirkung')
                rahmen.atomar(zp, z)
            return erg
        P = alt if isinstance(alt, dict) and alt.get('griffe') == T else {'griffe': T, 'seit': t}
        R, FA, W = {}, {}, {}
        for k, ro in ROLLEN_MESS:
            try:
                R[k] = anlage_mod.ent(ro)
                FA[k] = anlage_mod.faktor(ro) if hasattr(anlage_mod, 'faktor') else 1
                W[R[k]] = dev.ha.zustand(R[k])
            except Exception:
                R.setdefault(k, None)
        a, text = wirkung(T, W, R, FA, t)
        if a == 'folgt_nicht':
            P.setdefault('nicht_seit', t)
        else:
            P.pop('nicht_seit', None)
        z['g_wirkung'] = P
        rahmen.atomar(zp, z)
        erg['wirkung'] = {'art': a, 'text': text}
        if a == 'folgt_nicht' and min(t - P['seit'], t - P['nicht_seit']) >= WIRKUNG_NACH_S:
            erg['status'] = 'FEHLER: %s' % text
            erg['meldungen'].append('WIRKUNG: %s' % ('der Akku gibt Strom ab, statt zu laden -- unter Konfigurieren pruefen, ob Betriebsart und Ladeleistung stimmen, und wo danach gefragt wird, ob Plus oder Minus laedt' if 'statt zu laden' in text else 'die gewaehlte Einstellung haelt den Akku nicht an -- unter Konfigurieren eine andere waehlen'))
    except Exception as e:
        erg.setdefault('meldungen', []).append('Wirkung: %s' % rahmen.fehler_text(e, 100))
    return erg


def kanal_fertig(dev, d, erg):
    """Kanal-Felder wie GERAET_V1 par. 4 (grund, stufe, soll, ist, ablauf, stellt_hier) und basis {entity: Grundwert} (AKKU_SCHUTZ_V1). Wirft nie."""
    try:
        z, _g = rahmen.json_lesen(os.path.join(d, 'zustand.json'))
        z = z if isinstance(z, dict) else {}
        if erg.get('geschrieben') and dev._werte:
            for e_ in dev.schreib_entities():
                try:
                    zz_ = dev.ha.zustand(eid_von(e_))
                    if isinstance(zz_, dict):
                        dev._werte[e_] = zz_
                except Exception:
                    pass
        E = dev._E
        erg['art'] = ART
        sg_ = getattr(dev, '_schutz_grund', None)
        if sg_ and str(erg.get('status')).startswith('OK'):   # der Rahmen nennt das Wort der Zeile -- gestellt wurde der Grundwert
            erg['status'] = 'OK: Normalzustand -- %s (%s)' % (sg_[:160], 'Grundwert gestellt' if erg.get('geschrieben') else 'steht schon')
        erg['fassung_akku'] = FASSUNG
        erg['absicht_soll'] = erg.get('soll') if isinstance(erg.get('soll'), dict) and 'wort' in (erg.get('soll') or {}) else erg.get('absicht_soll')
        erg['grund'] = (E or {}).get('grund') if E else (erg.get('status') if not str(erg.get('status')).startswith('OK') else None)
        if erg.get('hand_bis') and not erg.get('weg_min'):   # HAND_BIS_V1: die Seite sagt, wie lange
            erg['grund'] = 'von Hand verstellt -- gilt bis %s' % str(erg['hand_bis'])[11:16]
        erg['stufe'] = (E or {}).get('stufe')
        erg['soll'] = (E or {}).get('soll')
        erg['teile'] = (E or {}).get('teile')
        erg['wuerde'] = bool(erg.get('wuerde_schreiben'))
        erg['ist'] = dev.ist_kurz() if dev._werte else None
        x = None if dev._fremd else dev.ablauf(z)
        erg['ablauf'] = None if x is None else rahmen.iso(dt.datetime.fromtimestamp(x, dt.timezone.utc).astimezone())
        erg['stellt_hier'] = dev.stellt_hier(z) if (dev._werte and not dev._fremd) else {}
        erg['basis'] = dev.basis_kanal(z) if not dev._fremd else {}
        if dev._angesagt and not dev._fremd:   # GERAET_ANGESAGT_V1
            from basis import treiber_geraet as tg_
            tg_.ansage_kanal(dev, erg)
            for e_, (_w, b_) in dev._angesagt.items():
                erg['basis'].setdefault(e_, b_)
        erg['kann'] = [n for n in GRIFFE if n in dev.G]
        kn_ = knoepfe(dev.G)
        erg['knopf'] = sorted(set(x for e_ in erg['stellt_hier'] for x in kn_.get(e_) or []) | set(z.get('g_knopf') if isinstance(z.get('g_knopf'), dict) else {}))   # KNOPF_V1: der Schutz der Integration drueckt sie nach dem Zurueckstellen
        erg['probe'] = None
        erg['einmal'] = None
        if getattr(dev, 'folgt', None):   # WP_LEISTUNG_V1: Entities, die jede Minute eine neue Zahl bekommen (der Schutz ohne App stellt sie von jedem Wert zurueck)
            erg['folgt'] = list(dev.folgt)
    except Exception as e:
        erg.setdefault('meldungen', []).append('Kanal-Felder: %s' % rahmen.fehler_text(e, 100))
    rahmen._kanal(d, erg)
    return erg


# ---------------- Selbsttest ----------------
class _Ha(object):
    """HA-Attrappe: number (min/max/step/unit), select (options), switch; klebt = Entity folgt nicht"""

    def __init__(self, t):
        self.t, self.z, self.log, self.klebt, self.weg = float(t), {}, [], set(), False

    def uhr(self):
        return self.t

    def schlaf(self, s):
        self.t += s

    def setze(self, eid, state, **attr):
        self.z[eid] = {'state': str(state), 'attributes': dict(attr)}

    def zustand(self, eid):
        if self.weg:
            raise ConnectionRefusedError(111, 'Connection refused')
        z = self.z.get(eid)
        if z is None:
            return None
        iso_ = dt.datetime.fromtimestamp(self.t - z.get('alt_s', 0), dt.timezone.utc).isoformat()
        return {'entity_id': eid, 'state': z['state'], 'attributes': json.loads(json.dumps(z['attributes'])), 'last_changed': iso_, 'last_updated': iso_}

    def dienst(self, domain, dienst, daten):
        if self.weg:
            raise ConnectionRefusedError(111, 'Connection refused')
        eid = daten.get('entity_id')
        self.log.append((domain, dienst, json.dumps(daten, sort_keys=True)))
        if eid not in self.z or eid.split('.', 1)[0] != domain:
            raise IOError('HTTP 400: %s' % eid)
        if dienst == 'set_value':
            neu = str(float(daten['value']))
        elif dienst == 'select_option':
            if daten['option'] not in (self.z[eid]['attributes'].get('options') or []):
                raise IOError('HTTP 400: Option %s' % daten['option'])
            neu = daten['option']
        elif dienst in ('turn_on', 'turn_off'):
            neu = 'on' if dienst == 'turn_on' else 'off'
        elif dienst == 'press' and domain in KNOPF_DOMAINS:   # KNOPF_V1
            neu = dt.datetime.fromtimestamp(self.t, dt.timezone.utc).isoformat()
        elif dienst in ('set_hvac_mode', 'set_operation_mode') and MODUS_DIENST.get(domain, (None,))[0] == dienst:   # GRIFF_MODUS_V1
            _dn, feld, at = MODUS_DIENST[domain]
            if daten[feld] not in (self.z[eid]['attributes'].get(at) or []):
                raise IOError('HTTP 400: %s' % daten[feld])
            neu = daten[feld]
        else:
            raise IOError('HTTP 400: Dienst %s' % dienst)
        if eid not in self.klebt:
            self.z[eid]['state'] = neu
        return '[]'


class _Anlage(object):
    def __init__(self, steller='ha_profil', rollen=None, max_kw=0):
        self.st, self.max_kw = steller, max_kw
        self.R = rollen if rollen is not None else {'akku.soc': 'sensor.t_soc', 'wp.sg4': 'switch.t_sg4', 'auto.laedt': 'binary_sensor.t_auto'}

    def stellweg(self, name):
        return {'name': name, 'platz': 'hausakku', 'steller': self.st, 'normal': {'wort': 'frei', 'zusatz': {}, 'text': 'frei'},
                'schutz': [{'name': n, 'text': n} for n in ('netzladen_gesperrt_bei_wp', 'netzladen_gesperrt_bei_auto', 'netzladen_gesperrt_ohne_ladestand',
                                                            'netzladen_gesperrt_bei_netzgrenze', 'totmann_je_fenster')]}

    def einstellung(self, k):
        return {'netz_max_kw': self.max_kw}[k], 'app'

    def nicht_scharf(self):
        return {}

    def ent(self, r):
        if r not in self.R:
            raise KeyError(r)
        return self.R[r]


def _geraet_victron():
    return {'fassung': 'GERAET_V1', 'id': 'akku', 'stellweg': 'hausakku', 'name': 'Hausakku',
            'schalten': {'art': 'akku', 'griffe': {
                'halten': [{'entity': 'number.t_min_soc', 'wert': 100}],
                'nicht_laden': [{'entity': 'switch.t_kein_laden', 'wert': 'on'}],
                'laden_grenze': [{'entity': 'number.t_ladestrom', 'wert': '$w', 'einheit': 'A', 'spannung_v': 50}],
                'netzladen': [{'entity': 'number.t_netz_soll', 'wert': '$w'}, {'entity': 'select.t_modus', 'wert': 'extern'}]}},
            'schutz': {'ablauf_s': 900}}


def _welt(t):
    h = _Ha(t)
    h.setze('number.t_min_soc', 10, min=5, max=100, step=1, unit_of_measurement='%')
    h.setze('switch.t_kein_laden', 'off')
    h.setze('number.t_ladestrom', 100, min=0, max=200, step=1, unit_of_measurement='A')
    h.setze('number.t_netz_soll', 30, min=-15000, max=15000, step=10, unit_of_measurement='W')
    h.setze('select.t_modus', 'optimiert', options=['optimiert', 'extern'])
    h.setze('number.t_entlade_pct', 100, min=-100, max=100, step=1, unit_of_measurement='%')
    h.setze('switch.t_entlade_begrenzen', 'off')
    h.setze('sensor.t_soc', 55, unit_of_measurement='%')
    h.setze('switch.t_sg4', 'off')
    h.setze('binary_sensor.t_auto', 'off')
    return h


def _absicht(pfad, t, zusatz, wort=None, status='OK'):
    ab = dt.datetime.fromtimestamp(t - (t % 900), dt.timezone.utc).astimezone()
    z = {'ab': rahmen.iso(ab), 'bis': rahmen.iso(ab + dt.timedelta(minutes=15)), 'wort': wort or rahmen.wort_regel_hausakku(zusatz), 'zusatz': zusatz,
         'grund': {'laden': 'test', 'entladen': 'test'}}
    a = {'fassung': rahmen.ABSICHT_FASSUNG, 'verteiler': 'TEST', 'stand': rahmen.iso(dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone()),
         'status': 'OK', 'plan_status': 'OK', 'stellwege': {'hausakku': {'platz': 'hausakku', 'status': status, 'zeilen': [z],
                                                                           'zusatz': {'auto_budget_kwh': 1.0}}}}
    rahmen.atomar(pfad, a)


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/akku_ha_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest', 'mutanten'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'akku_ha', name)


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(__getattr__('selbsttest')())
    if '--mutanten' in sys.argv:
        sys.exit(__getattr__('mutanten')())
    print(__doc__)
    sys.exit(2)
