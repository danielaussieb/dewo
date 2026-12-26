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
WIRKUNG = True   # WIRKUNG_V1. Rueckweg: sed -i 's/^WIRKUNG = True/WIRKUNG = False/' basis/akku_ha.py
WIRKUNG_NACH_S = 300.0   # so lange steht der Griff mindestens, bevor die Messung zaehlt
WIRKUNG_W = 300.0        # darunter gilt der Akku als ruhig (Ruheverbrauch, Regelabweichung)
WIRKUNG_ALT_S = 300.0    # aelter gemeldet zaehlt die Messung nicht
UNLESBAR = ('unavailable', 'unknown', '', None)
SOLL_DOMAINS = ('climate', 'water_heater')   # GRIFF_SOLL_V1 (WP_HA_V1): Soll-Temperatur als Zahl (Attribut temperature, Dienst set_temperature) -- nur
# fuer Griffe der Waermepumpe (basis/wp_ha.py); griffe() des Akkus kennt sie nicht (DOMAINS), lesen und schreiben koennen sie hier fuer beide.


def ist_akku(g):
    sch = (g or {}).get('schalten') if isinstance((g or {}).get('schalten'), dict) else {}
    return sch.get('art') == ART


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
    for griff, rolle, tut in (('halten', 'entladen', 'gibt weiter Strom ab'), ('nicht_laden', 'laden', 'laedt weiter')):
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

        def _reset(self):
            tg.GeraetTeil._reset(self)
            self.G, self.G_fehler = griffe(self.g)
            self._ziele, self._reihe, self._teile, self._soll_fehler, self._erneuern = {}, [], [], None, set()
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
            """GRIFF_MODUS_V1: die Soll-Temperatur, solange wir die Betriebsart derselben Entity halten"""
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
            self._ablage_sync()
            self._ok = True
            return {'ok': True, 'wort': (zustand.get('zuletzt') or {}).get('wort'), 'roh': {'ist': self.ist_kurz()}, 'zweiter': None,
                    'hand': hand, 'frist_tot': None, 'stellbar': self._fremd is None, 'grund': self._fremd, 'hinweise': hin}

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
            zurueck = self._reihe_zurueck(zustand, [e for e in reversed(entities(self.G)) if e in ziel and e not in self._reihe and not _gleich(ist_wert(self._werte, e), ziel[e])])
            neu = [e for e in self._reihe if not _gleich(ist_wert(self._werte, e), ziel[e])]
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
        T = [x for x in dev._teile if x in ('halten', 'nicht_laden')] if str(erg.get('status')).startswith('OK') and erg.get('betrieb') == 'scharf' else []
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
            erg['meldungen'].append('WIRKUNG: die gewaehlte Einstellung haelt den Akku nicht an -- unter Konfigurieren eine andere waehlen')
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


def _geraet_fronius():
    return {'fassung': 'GERAET_V1', 'id': 'akku', 'stellweg': 'hausakku', 'name': 'Hausakku',
            'schalten': {'art': 'akku', 'griffe': {
                'halten': [{'entity': 'number.t_entlade_pct', 'wert': 0}, {'entity': 'switch.t_entlade_begrenzen', 'wert': 'on'}],
                'entladen_grenze': [{'entity': 'number.t_entlade_pct', 'wert': '$w', 'nenn_w': 10000}, {'entity': 'switch.t_entlade_begrenzen', 'wert': 'on'}]}},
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


def _ansage_pruefen(tg, chk, h, tr, ap, lauf_, G_, lebt):
    """GERAET_ANGESAGT_V1 am Hausakku: halten und Netzladen erst ansagen, zurueck sofort; beim Wechsel geht das Alte gleich zurueck"""
    wj, r, t0 = os.path.join(tr, 'waechter.json'), [], h.t
    tg.ANSAGE = True
    try:
        for zus in ({'ladeleistung_w': 3000}, {'ladeleistung_w': 3000}, {'ladeleistung_w': 3000}, {'entladen_max_w': 0}, {'entladen_max_w': 0}, {}):
            rahmen.atomar(wj, {'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen.iso(dt.datetime.fromtimestamp(h.t - 20, dt.timezone.utc).astimezone()), 'akku': WAECHTER_AKKU})
            _absicht(ap, h.t, zus)
            n = len(h.log)
            e, _dev = lauf_()
            r.append((len(h.log) - n, sorted(e.get('stellt_hier') or {}), sorted(e.get('basis') or {}), e.get('grund') in (tg.ANSAGE_GRUND, tg.ANSAGE_WERT), (json.load(open(os.path.join(tr, 'hausakku', 'zustand.json'))).get('zuletzt') or {}).get('wort')))
            h.t += 60
        netz, halt = r[1][1], ['number.t_min_soc']
        chk('GERAET_ANGESAGT_V1 Netzladen: angesagt mit Grundwerten, dann gestellt, dann steht es (%s)' % r[:3], r[0][:4] == (0, netz, netz, True) and len(netz) == 2 and r[1][0] == 2 and r[1][1:4] == (netz, netz, False) and r[2][0] == 0)
        chk('GERAET_ANGESAGT_V1 Wechsel auf halten: Netzladen endet sofort, halten ist angesagt und folgt (%s)' % r[3:5], r[3][0] == 2 and r[3][1] == halt and r[3][3] and r[4][0] == 1 and r[4][1:4] == (halt, halt, False))
        chk('GERAET_ANGESAGT_V1 frei: sofort zurueck (%s)' % (r[5],), r[5][0] == 1 and r[5][1] == [])
        chk('GERAET_ANGESAGT_V1: das Wort der wartenden Zeile gilt noch nicht als gestellt (%s)' % [x[4] for x in r], r[0][4] == 'frei' and r[3][4] == r[2][4])
        # WERT_ANGESAGT_V1: halten und Netzladen stellen dieselbe Auswahl -- ein anderer Wert an einer Entity, die schon von uns steht
        halt = G_['halten']
        G_['halten'] = [{'entity': 'select.t_modus', 'wert': 'halten'}]
        h.z['select.t_modus']['attributes']['options'].append('halten')
        M_, N_ = 'select.t_modus', 'number.t_netz_soll'

        def fahre(L):
            r = []
            for zus in L:
                lebt(h)
                rahmen.atomar(wj, {'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen.iso(dt.datetime.fromtimestamp(h.t - 20, dt.timezone.utc).astimezone()), 'akku': WAECHTER_AKKU})
                _absicht(ap, h.t, zus)
                n = len(h.log)
                e, _dev = lauf_()
                r.append((len(h.log) - n, h.z[M_]['state'], float(h.z[N_]['state']), e.get('stellt_hier'), e.get('angesagt'), e.get('basis')))
                h.t += 60
            return r
        ladet, haelt, frei = {'ladeleistung_w': 3000}, {'entladen_max_w': 0}, {}
        r = fahre([haelt, haelt, ladet, ladet, haelt, haelt, frei])
        B_ = {M_: 'optimiert', N_: 30.0}
        chk('WERT_ANGESAGT_V1 halten -> laden: angesagt neben dem alten Wert, die Leistung wartet mit (%s)' % r[2:4], r[1][1] == 'halten' and r[2] == (0, 'halten', 30.0, {M_: 'halten', N_: 3000.0}, {M_: 'extern'}, B_)
            and r[3] == (2, 'extern', 3000.0, {M_: 'extern', N_: 3000.0}, None, B_))
        chk('WERT_ANGESAGT_V1 laden -> halten: bis dahin gilt das Laden ganz, auch die Leistung geht noch nicht zurueck (%s)' % r[4:6], r[4] == (0, 'extern', 3000.0, {M_: 'extern', N_: 3000.0}, {M_: 'halten'}, B_)
            and r[5][:5] == (2, 'halten', 30.0, {M_: 'halten'}, None))
        chk('WERT_ANGESAGT_V1 frei: sofort zurueck (%s)' % (r[6],), r[6][:5] == (1, 'optimiert', 30.0, {}, None))
        r = fahre([frei, ladet, ladet, haelt, frei])[1:]
        chk('WERT_ANGESAGT_V1 frei, waehrend ein Wechsel wartet: alles sofort zurueck (%s)' % (r[3],), r[2][0] == 0 and r[3][:5] == (2, 'optimiert', 30.0, {}, None))
        tg.WERT_ANGESAGT = False
        r = fahre([frei, haelt, haelt, ladet, frei])[1:]
        tg.WERT_ANGESAGT = True
        chk('WERT_ANGESAGT_V1 Rueckweg: der Wechsel geht sofort hinaus (%s)' % (r[2],), r[2][:5] == (2, 'extern', 3000.0, {M_: 'extern', N_: 3000.0}, None))
        G_['halten'] = halt
        h.z['select.t_modus']['attributes']['options'].remove('halten')
    finally:
        tg.ANSAGE = False
        os.remove(wj)
        h.t = t0
        lebt(h)
        _absicht(ap, h.t, {'ladeleistung_w': 3000})


def selbsttest(mut=None):
    from basis import treiber_geraet as tg
    tg.ANSAGE = False   # GERAET_ANGESAGT_V1: die Wartezeit vor dem Einschalten hat eigene Pruefungen, die anderen fahren ohne sie
    ok, fehl = [0], []

    def chk(text, b):
        if b:
            ok[0] += 1
        else:
            fehl.append(text)
        print('  %s %s' % ('ok  ' if b else 'FEHL', text))
    # --- rein ---
    G, F = griffe(_geraet_victron())
    chk('Griffe Victron gueltig (%s)' % F, not F and sorted(G) == ['halten', 'laden_grenze', 'netzladen', 'nicht_laden'])
    chk('kann() in Griff-Reihenfolge', kann(_geraet_victron()) == ['halten', 'nicht_laden', 'laden_grenze', 'netzladen'])
    gb = _geraet_victron()
    gb['schalten']['griffe']['halten'] = [{'entity': 'number.t_min_soc', 'wert': '$w'}]
    gb['schalten']['griffe']['xyz'] = [{'entity': 'number.t', 'wert': 1}]
    gb['schalten']['griffe']['nicht_laden'] = [{'entity': 'switch.t_kein_laden', 'wert': 1}]
    G2, F2 = griffe(gb)
    chk('Griffe: $w an halten, unbekannter Griff, Schalter ohne on/off -> drei Fehler (%d)' % len(F2), len(F2) == 3 and 'halten' not in G2 and 'nicht_laden' not in G2)
    gn = _geraet_victron()
    gn['schalten']['griffe']['netzladen'] = [{'entity': 'select.t_modus', 'wert': 'extern'}]
    chk('Griff netzladen ohne $w -> Fehler, Griff weg', 'netzladen' not in griffe(gn)[0] and any('netzladen' in x for x in griffe(gn)[1]))
    gu = _geraet_victron()
    gu['schalten']['griffe']['laden_grenze'] = [{'entity': 'number.t_ladestrom', 'wert': '$w', 'einheit': 'A'}]
    chk('Einheit A ohne spannung_v -> Fehler', 'laden_grenze' not in griffe(gu)[0])
    W = _welt(1e9)
    Wz = dict((e, W.zustand(e)) for e in W.z)
    T, Ft = teile_der_zeile({'entladen_max_w': 0, 'laden_max_w': 2500})
    chk('teile_der_zeile: 0 -> halten, 2500 -> laden_grenze', T == [('halten', None), ('laden_grenze', 2500.0)] and not Ft)
    chk('teile_der_zeile: negativ -> Fehler', bool(teile_der_zeile({'laden_max_w': -1})[1]))
    Z, R, te_, f = soll_werte(G, {'laden_max_w': 2575}, Wz)
    chk('A: 2575 W / 50 V = 51,5 A -> abgerundet 51 (%s)' % Z, f is None and Z == {'number.t_ladestrom': 51.0})
    Z, R, te_, f = soll_werte(G, {'ladeleistung_w': 3333}, Wz)
    chk('netzladen: W auf step 10 abgerundet (3330), dann Modus; Reihe Leistung vor Modus (%s %s)' % (Z, R),
        f is None and Z == {'number.t_netz_soll': 3330.0, 'select.t_modus': 'extern'} and R == ['number.t_netz_soll', 'select.t_modus'])
    Z, R, te_, f = soll_werte(G, {'ladeleistung_w': 20000}, Wz)
    chk('ueber dem Maximum -> abgelehnt, nie gekappt (%s)' % f, f is not None and 'Maximum' in f and not Z)
    Z, R, te_, f = soll_werte(G, {'entladen_max_w': 3000}, Wz)
    chk('entladen_grenze fehlt -> abgelehnt mit Namen (%s)' % f, f is not None and 'entladen_grenze' in f)
    Gf = griffe(_geraet_fronius())[0]
    Z, R, te_, f = soll_werte(Gf, {'entladen_max_w': 2345}, Wz)
    chk('%% Nenn: 2345 W von 10000 W = 23 %% (%s)' % Z, f is None and Z == {'number.t_entlade_pct': 23.0, 'switch.t_entlade_begrenzen': 'on'})
    Z, R, te_, f = soll_werte(Gf, {'entladen_max_w': 0}, Wz)
    chk('Fronius halten: 0 %% + Begrenzung an', f is None and Z == {'number.t_entlade_pct': 0.0, 'switch.t_entlade_begrenzen': 'on'})
    Gk = {'halten': [{'entity': 'number.t_entlade_pct', 'wert': 0}], 'nicht_laden': [{'entity': 'number.t_entlade_pct', 'wert': 5}]}
    chk('zwei Griffe, eine Entity, zwei Ziele -> abgelehnt', soll_werte(Gk, {'entladen_max_w': 0, 'laden_max_w': 0}, Wz)[3] is not None)
    Wk = dict(Wz)
    Wk['number.t_netz_soll'] = dict(Wk['number.t_netz_soll'], attributes={'min': 0, 'max': 15, 'step': 0.1, 'unit_of_measurement': 'kW'})
    chk('kW-Entity: 3333 W -> 3,3 kW', soll_werte(G, {'ladeleistung_w': 3333}, Wk)[0].get('number.t_netz_soll') == 3.3)
    Wx = dict(Wz)
    Wx['number.t_ladestrom'] = dict(Wx['number.t_ladestrom'], attributes={'min': 0, 'max': 200, 'unit_of_measurement': 'W'})
    chk('Einheit der Setzung (A) gegen Entity (W) -> abgelehnt', 'Einheit' in str(soll_werte(G, {'laden_max_w': 1000}, Wx)[3]))
    S = schutz_netzladen(Wz, {'soc': 'sensor.t_soc', 'wp': 'switch.t_sg4', 'auto': 'binary_sensor.t_auto'}, {'zusatz': {'ladeleistung_w': 3000}})
    chk('Schutz: WP aus, Auto aus, SoC lesbar -> keiner greift', not any(v[0] for v in S.values()))
    Ws = dict(Wz)
    Ws['switch.t_sg4'] = dict(Ws['switch.t_sg4'], state='on')
    Ws['binary_sensor.t_auto'] = dict(Ws['binary_sensor.t_auto'], state='unavailable')
    Ws['sensor.t_soc'] = dict(Ws['sensor.t_soc'], state='unknown')
    S = schutz_netzladen(Ws, {'soc': 'sensor.t_soc', 'wp': 'switch.t_sg4', 'auto': 'binary_sensor.t_auto'}, {'zusatz': {'ladeleistung_w': 3000}})
    chk('Schutz: WP an, Auto unlesbar, SoC unlesbar -> alle drei greifen', S['netzladen_gesperrt_bei_wp'][0] and S['netzladen_gesperrt_bei_auto'][0]
        and S['netzladen_gesperrt_ohne_ladestand'][0])
    R_ = {'soc': 'sensor.t_soc'}
    def nz(*a): return schutz_netzladen(Wz, R_, {'zusatz': {'ladeleistung_w': 3000}}, *a)['netzladen_gesperrt_bei_netzgrenze'][0]
    chk('ANSCHLUSS_V1: ohne Grenze nie, darueber gesperrt, die eigene Ladung zaehlt nicht doppelt, Bezug unlesbar sperrt', not nz() and nz(10.0, 8000.0, 0.0)
        and not nz(10.0, 8000.0, 3000.0) and not nz(10.0, 6000.0, 0.0) and nz(10.0, None, 0.0))
    chk('Schutz: ohne Netzladen greift nichts', not any(v[0] for v in schutz_netzladen(Ws, {'soc': 'sensor.t_soc'}, {'zusatz': {'entladen_max_w': 0}}).values()))
    # --- Lauf (Rahmen + Nachsorge + Kanal) ---
    tmp = tempfile.mkdtemp(prefix='akku_ha_')
    mo = os.path.join(tmp, 'motor')
    os.makedirs(os.path.join(mo, 'lauf'))
    os.environ[rahmen.MOTOR_ORDNER_ENV] = mo
    tr = os.path.join(tmp, 'treiber')
    ap = os.path.join(tmp, 'absicht.json')

    def motor_lebt(h):
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone())})
    t0 = 1798714800.0 + 60   # eine Viertelstunde + 1 min
    h = _welt(t0)
    motor_lebt(h)
    an = _Anlage()
    g = _geraet_victron()
    os.makedirs(os.path.join(tr, 'hausakku'))
    open(os.path.join(tr, 'hausakku', rahmen.MARKER), 'w').close()
    tg_alt = (tg.motor_scharf_grund, tg.motor_sofort)
    tg.motor_scharf_grund = lambda n, wp=False: None
    tg.motor_sofort = lambda n, wp=False: False

    def lauf_(scharf=True, teil=None, rueckzug=False, anlage=None):
        dev = teil or AkkuTeil(h, g, 'hausakku', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr, motor_ordner=mo)
        return lauf(g, h, scharf, tr, ap, dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone(), anlage or an, teil=dev, rueckzug=rueckzug), dev
    try:
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('halten: min_soc 10 -> 100 geschrieben (%s)' % e['status'], str(e['status']).startswith('OK') and h.z['number.t_min_soc']['state'] == '100.0')
        chk('Kanal: art akku, stellt_hier und basis je Entity (%s %s)' % (e.get('stellt_hier'), e.get('basis')),
            e.get('art') == 'akku' and e.get('stellt_hier') == {'number.t_min_soc': 100.0} and e.get('basis') == {'number.t_min_soc': 10.0})
        chk('Kanal: ablauf = jetzt + 900 s', e.get('ablauf') is not None and abs(rahmen.parse_iso(e['ablauf']).timestamp() - (h.t + 900)) < 2)
        chk('Ablage akku_basis.json traegt den Grundwert', json.load(open(os.path.join(tr, 'hausakku', BASIS_DATEI)))['basis'] == {'number.t_min_soc': 10.0})
        n_log = len(h.log)
        e, dev = lauf_()
        chk('zweiter Lauf: steht schon, nichts gesendet', str(e['status']).startswith('OK: steht') and len(h.log) == n_log)
        _absicht(ap, h.t, {})
        e, dev = lauf_()
        chk('frei: zurueck auf den Grundwert 10, Merker vergessen (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '10.0' and e.get('stellt_hier') == {}
            and e.get('basis') == {} and not os.path.exists(os.path.join(tr, 'hausakku', BASIS_DATEI)))
        _absicht(ap, h.t, {'ladeleistung_w': 3000})
        _ansage_pruefen(tg, chk, h, tr, ap, lauf_, g['schalten']['griffe'], motor_lebt)
        n_log = len(h.log)
        e, dev = lauf_()
        chk('AKKU_WAECHTER_V1: netzladen ohne waechter.json -> ABGELEHNT, nichts gesendet (%s)' % e['status'],
            str(e['status']).startswith('ABGELEHNT') and 'Waechter' in str(e['status']) and len(h.log) == n_log)
        wj = os.path.join(tr, 'waechter.json')

        def waechter(alt_s=0, akku=WAECHTER_AKKU):
            rahmen.atomar(wj, dict({'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen.iso(dt.datetime.fromtimestamp(h.t - alt_s, dt.timezone.utc).astimezone())},
                                   **({'akku': akku} if akku else {})))
        waechter(akku=None)
        chk('AKKU_WAECHTER_V1: waechter.json ohne akku -> kein Netzladen', not akku_waechter(tr, h.t)[0] and 'schuetzt den Akku nicht' in akku_waechter(tr, h.t)[1])
        waechter(alt_s=300)
        chk('AKKU_WAECHTER_V1: waechter.json 300 s alt -> kein Netzladen', not akku_waechter(tr, h.t)[0])
        waechter()
        chk('AKKU_WAECHTER_V1: frisch mit akku -> Netzladen erlaubt', akku_waechter(tr, h.t) == (True, None))
        e, dev = lauf_()
        chk('netzladen: Leistung vor Modus gesendet (%s)' % [x[1] for x in h.log[-2:]], [x[2] for x in h.log[-2:]] == [
            json.dumps({'entity_id': 'number.t_netz_soll', 'value': 3000.0}, sort_keys=True), json.dumps({'entity_id': 'select.t_modus', 'option': 'extern'}, sort_keys=True)])
        _absicht(ap, h.t, {})
        e, dev = lauf_()
        chk('zurueck: erst Modus, dann Leistung (umgekehrt) (%s)' % [x[2][:40] for x in h.log[-2:]],
            'select.t_modus' in h.log[-2][2] and 'number.t_netz_soll' in h.log[-1][2] and h.z['select.t_modus']['state'] == 'optimiert'
            and h.z['number.t_netz_soll']['state'] == '30.0')
        # NOT_RUECKZUG_V1 (Zweitpruefer 1): eine Entity wird unlesbar, waehrend Netzladen steht
        waechter()
        _absicht(ap, h.t, {'ladeleistung_w': 3000})
        e, dev = lauf_()
        chk('NOT_RUECKZUG_V1 Vorlage: netzladen steht (%s)' % e['status'], h.z['number.t_netz_soll']['state'] == '3000.0' and h.z['select.t_modus']['state'] == 'extern')
        h.setze('select.t_modus', 'unavailable', options=['optimiert', 'extern'])
        e, dev = lauf_()
        chk('NOT_RUECKZUG_V1: unlesbar vor dem Ablauf -> FEHLER, Leistung steht noch (%s)' % e['status'], str(e['status']).startswith('FEHLER')
            and h.z['number.t_netz_soll']['state'] == '3000.0')
        h.schlaf(901)
        motor_lebt(h)
        waechter()
        e, dev = lauf_()
        chk('NOT_RUECKZUG_V1: nach dem Ablauf geht die lesbare Leistung auf den Grundwert 30 (%s)' % e['status'], h.z['number.t_netz_soll']['state'] == '30.0')
        h.setze('select.t_modus', 'extern', options=['optimiert', 'extern'])
        _absicht(ap, h.t, {})
        e, dev = lauf_()
        chk('NOT_RUECKZUG_V1: wieder lesbar -> der Modus geht auf seinen Grundwert (%s)' % e['status'], h.z['select.t_modus']['state'] == 'optimiert'
            and h.z['number.t_netz_soll']['state'] == '30.0' and e.get('stellt_hier') == {})
        h.setze('switch.t_sg4', 'on')
        _absicht(ap, h.t, {'ladeleistung_w': 3000})
        e, dev = lauf_()
        chk('Schutz WP: kein Netzladen, Normalzustand (%s)' % e['status'], h.z['select.t_modus']['state'] == 'optimiert' and 'netzladen_gesperrt_bei_wp' in ' '.join(e['meldungen']))
        h.setze('switch.t_sg4', 'off')
        # ANSCHLUSS_V1 durch den ganzen Lauf: Grenze 10 kW, 3 kW verlangt, der Zaehler sendet kW
        for text, max_kw, kw, alt_s, laedt in (('8 kW im Haus: gesperrt', 10, '8.0', 0, False), ('5 kW im Haus: laedt', 10, '5.0', 0, True), ('8 kW Bezug mit der Ladung: laedt weiter', 10, '8.0', 0, True),
                                               ('10,5 kW mit der Ladung: gesperrt', 10, '10.5', 0, False), ('ohne Eintrag: laedt', 0, '10.5', 0, True),
                                               ('Zaehler unlesbar: gesperrt', 10, 'unavailable', 0, False), ('Zaehler eine Stunde alt: gesperrt', 10, '1.0', 3600, False)):
            an_ = _Anlage(max_kw=max_kw); an_.R['netz.w'] = 'sensor.t_netz'
            h.setze('sensor.t_netz', kw, unit_of_measurement='kW')
            h.z['sensor.t_netz']['alt_s'] = alt_s
            if 'weiter' not in text and 'mit der Ladung' not in text:
                h.t += anschluss.HALTE_S + 60   # die Pause nach der Sperre davor ist um
                motor_lebt(h)
            _absicht(ap, h.t, {'ladeleistung_w': 3000})
            waechter()
            e, dev = lauf_(anlage=an_)
            pause_ = (json.load(open(os.path.join(tr, 'hausakku', 'zustand.json'))).get('g_netz') or {}).get('bis', 0) > h.t
            chk('ANSCHLUSS_V1 %s (%s)' % (text, e['status']), pause_ is (text.startswith(('8 kW im', '10,5 kW', 'Zaehler'))) and (h.z['select.t_modus']['state'] == 'extern') is laedt and ('netzladen_gesperrt_bei_netzgrenze' in ' '.join(e['meldungen'])) is (not laedt))
        h.setze('switch.t_sg4', 'off')
        h.t += 120
        motor_lebt(h)
        _absicht(ap, h.t, {'ladeleistung_w': 3000})
        waechter()
        e, dev = lauf_()
        da = h.z['select.t_modus']['state']
        for _i in range(5):
            h.t += 60
            motor_lebt(h)
            e, dev = lauf_()
        chk('WAECHTER_WEG_V1: der Waechter schweigt seit 5 min, das laufende Netzladen endet (%s)' % e['status'], da == 'extern' and h.z['select.t_modus']['state'] == 'optimiert')
        # dasselbe, wenn der Rahmen den Lauf vor pruefe beendet (ein Zusatz, den dieser Treiber nicht kennt)
        h.t += 900
        motor_lebt(h)
        _absicht(ap, h.t, {'ladeleistung_w': 3000})
        waechter()
        e, dev = lauf_()
        da = h.z['select.t_modus']['state']
        _absicht(ap, h.t, {'ladeleistung_w': 3000, 'neu_w': 1})
        for _i in range(5):
            h.t += 60
            motor_lebt(h)
            e, dev = lauf_()
        chk('WAECHTER_WEG_V1: auch mit einer Zeile, die der Rahmen ablehnt, endet es (%s)' % e['status'], da == 'extern' and h.z['select.t_modus']['state'] == 'optimiert')
        # FEHLT_FREI_V1: der Waechter lebt, die gute Absicht nennt den Akku nicht mehr -> gleich zurueck; danach und nach einer Hand fasst der Treiber nichts an
        h.t += 900
        motor_lebt(h)
        _absicht(ap, h.t, {'ladeleistung_w': 3000})
        waechter()
        e, dev = lauf_()
        r_ = [h.z['select.t_modus']['state']]
        rahmen.atomar(ap, dict(json.load(open(ap)), stellwege={}))
        h.t += 60
        motor_lebt(h)
        waechter()
        e, dev = lauf_()
        r_ += [h.z['select.t_modus']['state'], h.z['number.t_netz_soll']['state'], e.get('stellt_hier')]
        h.z['number.t_netz_soll']['state'] = '1200'
        n_log = len(h.log)
        for _i in range(20):
            h.t += 60
            motor_lebt(h)
            waechter()
            rahmen.atomar(ap, dict(json.load(open(ap)), stand=rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone())))
            e, dev = lauf_()
        chk('FEHLT_FREI_V1: fehlt der Akku in der guten Absicht, endet das Netzladen gleich; was der Mensch danach stellt, bleibt (%s, %s)' % (r_, e['status']),
            r_ == ['extern', 'optimiert', '30.0', {}] and len(h.log) == n_log and h.z['number.t_netz_soll']['state'] == '1200')
        h.z['number.t_netz_soll']['state'] = '30.0'
        # dasselbe nach einer Handpause: der Mensch verstellt die Ladeleistung, der Rahmen vergisst danach die letzte Zeile, erst dann schweigt der Waechter
        h.t += 900
        motor_lebt(h)
        _absicht(ap, h.t, {'ladeleistung_w': 3000})
        waechter()
        e, dev = lauf_()
        h.z['number.t_netz_soll']['state'] = '1500'
        for _i in range(28):
            h.t += 60
            motor_lebt(h)
            _absicht(ap, h.t, {'ladeleistung_w': 3000, 'neu_w': 1})
            if _i < 20:
                waechter()
                da = h.z['select.t_modus']['state']
            e, dev = lauf_()
        chk('WAECHTER_WEG_V1: auch nach einer Handpause endet es (%s, %s)' % (da, e['status']), da == 'extern' and h.z['select.t_modus']['state'] == 'optimiert')
        # NETZ_VORHER_V1: das allererste Netzladen kommt an, die Antwort geht verloren; danach lehnt der Rahmen jede Zeile ab und der Waechter schweigt
        h.t += 900
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 0})
        lauf_()
        h.t += 900
        motor_lebt(h)
        _absicht(ap, h.t, {'ladeleistung_w': 3000})
        waechter()
        echt_ = h.dienst

        def ohne_antwort(domain, dienst, daten):
            echt_(domain, dienst, daten)
            if daten.get('option') == 'extern':
                raise IOError('Antwort verloren')
        h.dienst = ohne_antwort
        e, dev = lauf_()
        h.dienst = echt_
        r_ = [str(e['status'])[:6], h.z['select.t_modus']['state']]   # der Grundwert der Leistung: die 1500, die der Mensch oben gestellt hat
        _absicht(ap, h.t, {'ladeleistung_w': 3000, 'neu_w': 1})
        for _i in range(5):
            h.t += 60
            motor_lebt(h)
            e, dev = lauf_()
        chk('NETZ_VORHER_V1: auch ein Netzladen, dessen Antwort verloren ging, endet ohne Waechter (%s, %s)' % (r_, e['status']),
            r_ == ['FEHLER', 'extern'] and h.z['select.t_modus']['state'] == 'optimiert' and h.z['number.t_netz_soll']['state'] == '1500.0')
        # die naechste Zeile haelt nur: sie braucht keinen Waechter und gilt sofort
        h.t += 900 - h.t % 900 + 600
        motor_lebt(h)
        _absicht(ap, h.t, {'ladeleistung_w': 3000})
        waechter()
        e, dev = lauf_()
        da = h.z['select.t_modus']['state']
        h.t += 300
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('WAECHTER_WEG_V1: Wechsel auf halten ohne Waechter gilt sofort (%s)' % e['status'], da == 'extern' and h.z['select.t_modus']['state'] == 'optimiert' and str(e['status']).startswith('OK: halten'))
        h.t += 900
        motor_lebt(h)
        _absicht(ap, h.t, {})
        lauf_()
        h.t += 900   # neue Zeile: aus der alten kommt nach dem Rueckzug kein Wert mehr
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 3000})
        e, dev = lauf_()
        chk('Faehigkeit fehlt (entladen_grenze) -> ABGELEHNT, nichts geschrieben (%s)' % e['status'], str(e['status']).startswith('ABGELEHNT') and not e['geschrieben'])
        # LADEGRENZE_RUHIG_V1: Ladestrom in A bei 50 V, Grundwert 100 A; 0 sperrt hier ueber einen anderen Griff
        def lade_(w, extra=None):
            h.t += 60
            motor_lebt(h)
            _absicht(ap, h.t, {} if w is None else dict({'laden_max_w': w}, **(extra or {})))
            n_ = len(h.log)
            e_, _d = lauf_()
            return h.z['number.t_ladestrom']['state'], len(h.log) - n_, e_
        halt_, globals()['RUHIG_HALT_S'] = RUHIG_HALT_S, 0.0   # erst ohne die halbe Stunde
        L_ = [lade_(w)[:2] for w in (1000, 1200, 1300, 900, 850, 800, 0, 200, 300, None, 200)]
        chk('LADEGRENZE_RUHIG_V1 kleine Aenderungen stellen nichts, grosse, 0 und frei sofort (%s)' % L_, [x[0] for x in L_] ==
            ['20.0', '20.0', '26.0', '26.0', '26.0', '16.0', '100.0', '100.0', '6.0', '100.0', '4.0'] and [x[1] > 0 for x in L_] ==
            [True, False, True, False, False, True, True, False, True, True, True])
        a_, _n, e = lade_(400)
        chk('LADEGRENZE_RUHIG_V1 der Kanal nennt beide Zahlen, der Grund bleibt lesbar (%s %s)' % (e.get('teile'), e.get('grund')), a_ == '4.0'
            and e.get('teile') == {'griffe': ['laden_grenze'], 'laden_w': 200.0, 'laden_plan_w': 400.0} and str(e.get('grund')).endswith(': laden_grenze'))
        chk('LADEGRENZE_RUHIG_V1 Anteil: rauf 10 %, runter 30 % der stehenden Grenze, neben Netzladen nie', ruhige_grenze(5000, 5400) == 5000 and ruhige_grenze(5000, 5500) == 5500
            and ruhige_grenze(5000, 3600) == 5000 and ruhige_grenze(5000, 3500) == 3500 and ruhige_grenze(None, 100) == 100 and ruhige_grenze(400, 0) == 0
            and dev._ruhig({'g_lade_w': 1000.0}, {'laden_max_w': 1100, 'ladeleistung_w': 500}) == ({'laden_max_w': 1100, 'ladeleistung_w': 500}, None))
        lade_(None)
        globals()['RUHIG_HALT_S'] = halt_
        # LADEGRENZE_HALT_V1: jede Minute ein Lauf, der Plan wechselt; am Geraet aendert sich fruehestens nach 30 min etwas
        def lange_(w, n, extra=None):
            return [lade_(w, extra)[:2] for _i in range(n)]
        lange_(None, 30)   # der letzte Wechsel ist lange her
        A_ = lange_(1000, 1) + lange_(0, 10) + lange_(None, 10) + lange_(3000, 9)
        B_ = lange_(3000, 1)
        chk('LADEGRENZE_HALT_V1 eine Grenze steht 30 min, auch gegen 0 und frei, dann gilt der Plan (%s %s)' % (sorted({x[0] for x in A_}), B_), [x[0] for x in A_] == ['20.0'] * 30 and sum(x[1] > 0 for x in A_) == 1 and B_[0][0] == '60.0')
        a_, n_, e = lade_(None)
        chk('LADEGRENZE_HALT_V1 der Kanal sagt, dass sie steht (%s)' % e.get('teile'), a_ == '60.0' and n_ == 0 and e.get('teile') == {'griffe': ['laden_grenze'], 'laden_w': 3000.0, 'laden_plan_w': None, 'laden_steht': True})
        A_ = lange_(None, 29)
        B_ = lange_(0, 29)
        chk('LADEGRENZE_HALT_V1 auch frei steht 30 min (%s)' % sorted({x[0] for x in A_ + B_}), [x[0] for x in A_] == ['60.0'] * 28 + ['100.0'] and [x[1] for x in B_] == [0] * 29)
        a_, n_, e = lade_(0)
        g0_ = list(e.get('teile', {}).get('griffe') or [])
        lade_(None, {'entladen_max_w': 0})
        e = lade_(0, {'entladen_max_w': 0})[2]
        chk('LADEGRENZE_HALT_V1 halten gilt sofort, das gesperrte Laden steht daneben weiter (%s %s)' % (g0_, e.get('teile')), g0_ == ['nicht_laden'] and 'halten' in e['teile']['griffe'])
        st_ = lambda **k: dict({'g_lade_w': 1000.0, 'g_lade_um': h.t - 60}, **k)
        zu_ = [st_(), st_(), st_(g_lade_um=h.t - 1800), st_(g_lade_um=h.t + 60), st_()]
        r_ = [dev._ruhig(z_, w_) for z_, w_ in zip(zu_, ({'laden_max_w': 0}, {}, {'laden_max_w': 0}, {'laden_max_w': 0}, {'laden_max_w': 0, 'ladeleistung_w': 500}))]
        chk('LADEGRENZE_HALT_V1 Netzladen sofort und danach keine Ruhe, die Uhr ging zurueck -> gilt sofort (%s %s)' % (r_, zu_), [x[0].get('laden_max_w') for x in r_] == [1000.0, 1000.0, 0, 0, 0]
            and zu_[4] == {} and zu_[3]['g_lade_um'] == h.t and r_[1][1] == {'laden_w': 1000.0, 'laden_plan_w': None, 'laden_steht': True})
        z_ = st_(g_lade_w=0.0)
        dev.entscheiden({'quelle': 'ohne Absicht'}, z_)
        chk('LADEGRENZE_HALT_V1 ohne Absicht steht keine Grenze mehr (%s)' % z_, 'g_lade_w' not in z_ and 'g_lade_um' not in z_)
        G_alt, dev.G = dev.G, {'halten': [{'entity': 'select.t_modus', 'wert': 'extern'}], 'nicht_laden': [{'entity': 'select.t_modus', 'wert': 'optimiert'}]}
        z_ = st_(g_lade_w=0.0, g_akku={'select.t_modus': {'basis': 'optimiert'}})
        e_ = dev.entscheiden({'quelle': 'Absicht', 'ab': '2026-06-21T12:00:00+02:00', 'zusatz': {'entladen_max_w': 0}}, z_)
        dev.G = G_alt
        chk('LADEGRENZE_HALT_V1 vertraegt sich die stehende Grenze nicht mit dem Plan, geht der Plan vor (%s %s)' % (e_['teile'], e_['grund']), e_['teile'] == {'griffe': ['halten']} and e_['soll'].get('select.t_modus') == 'extern')
        # was nicht (mehr) unser Wert am Geraet ist, haelt nichts; eine unlesbare Grenze verdeckt die alte nicht
        z_ = st_(g_lade_w=0.0)
        e_ = dev.entscheiden({'quelle': 'Absicht', 'ab': '2026-06-21T12:00:00+02:00', 'zusatz': {}}, z_)
        chk('LADEGRENZE_HALT_V1 nach Handeingriff, Beenden oder Probelauf (kein eigener Wert gemerkt) kommt die alte Sperre nicht zurueck (%s %s)' % (e_['teile'], z_), e_['teile'] == {'griffe': []} and 'g_lade_w' not in z_)
        chk('LADEGRENZE_HALT_V1 eine unlesbare Grenze wird nicht von der alten verdeckt', dev._ruhig(st_(), {'laden_max_w': 'abc'}) == ({'laden_max_w': 'abc'}, None))
        zg_ = {'laden': 'Ladeziel 40 % erreicht: morgen f\u00fcllt die Sonne ihn wieder', 'entladen': None}
        L_ = [(dev._ruhig(z_, {'laden_max_w': w_}, ladeziel_erreicht({'grund': g_}))[0].get('laden_max_w'), z_.get('g_lade_um') == h.t) for z_, w_, g_ in
              ((st_(), 0, zg_), (st_(), 0, {'laden': 'Laden spaeter: Platz 3 kWh'}), (st_(), 0, 'Ladeziel 40 %'), (st_(), 3000, zg_), ({'g_lade_um': h.t - 60}, 0, zg_), ({'g_lade_um': h.t - 60}, 0, None))]
        chk('LADEGRENZE_HALT_V1 am Ladeziel wird sofort gesperrt, sonst nicht (%s)' % L_, L_ == [(0, True), (1000.0, False), (1000.0, False), (1000.0, False), (0, True), (None, False)])
        lade_(None); lange_(None, 30); lade_(2000); lade_(None)
        motor_, dev._motor = getattr(dev, '_motor', None), 'Motor steht'
        e_ = dev.entscheiden({'quelle': 'Absicht', 'ab': '2026-06-21T12:00:00+02:00', 'zusatz': {}}, dict(st_(), g_akku={'number.t_ladestrom': {'basis': 100.0}}))
        dev._motor = motor_
        chk('LADEGRENZE_HALT_V1 beim Schutz sagt der Kanal nicht mehr, dass sie steht (%s)' % e_['teile'], e_['teile'] == {'griffe': []})
        globals()['RUHIG_HALT_S'] = 0.0
        lade_(None)
        globals()['RUHIG_HALT_S'] = halt_
        # ein zweites Haus, Minute fuer Minute durch den ganzen Lauf: ein Griff aus zwei Entities (Zahl und Schalter), und eine Grenze gleich dem Grundwert
        def reihe_(griff_, plan_, minuten, hand_=None):
            """plan_(minute) -> laden_max_w oder None; hand_ = {minute: (entity, wert)} -> [(Ladestrom, Schalter, gesendet)] je Minute"""
            h2, d2 = _welt(h.t - h.t % 900), tempfile.mkdtemp(dir=tmp)
            g2 = json.loads(json.dumps(g))
            g2['schalten']['griffe'] = {'laden_grenze': griff_, 'nicht_laden': [{'entity': griff_[0]['entity'], 'wert': 0}] + griff_[1:]}
            os.makedirs(os.path.join(d2, 'treiber', 'hausakku'))
            open(os.path.join(d2, 'treiber', 'hausakku', rahmen.MARKER), 'w').close()
            A2 = []
            for m_ in range(minuten):
                h2.t += 60
                motor_lebt(h2)
                if m_ in (hand_ or {}):
                    h2.z[hand_[m_][0]]['state'] = str(hand_[m_][1])
                w_, n2 = plan_(m_), len(h2.log)
                _absicht(os.path.join(d2, 'absicht.json'), h2.t, {} if w_ is None else {'laden_max_w': w_})
                lauf(g2, h2, True, os.path.join(d2, 'treiber'), os.path.join(d2, 'absicht.json'), dt.datetime.fromtimestamp(h2.t, dt.timezone.utc).astimezone(), an,
                     teil=AkkuTeil(h2, g2, 'hausakku', uhr=h2.uhr, schlaf=h2.schlaf, mono=h2.uhr, motor_ordner=mo))
                A2.append((_zahl(h2.z['number.t_ladestrom']['state']), h2.z['switch.t_entlade_begrenzen']['state'], len(h2.log) - n2))
            motor_lebt(h)
            return A2
        eins_ = [{'entity': 'number.t_ladestrom', 'wert': '$w', 'einheit': 'A', 'spannung_v': 50}]
        zwei_ = eins_ + [{'entity': 'switch.t_entlade_begrenzen', 'wert': 'on'}]
        for was_, wert_ in (('number.t_ladestrom', 80), ('switch.t_entlade_begrenzen', 'off')):
            A_ = reihe_(zwei_, lambda m_: 0 if m_ < 6 else None, 45, {6: (was_, wert_)})
            L_ = [x[:2] for x in A_[7:]]
            chk('LADEGRENZE_HALT_V1 Griff aus zwei Entities: stellt der Mensch eine um (%s), kommt die alte Sperre nicht wieder (%s, %s)' % (was_, A_[5], sorted(set(L_))), A_[5][:2] == (0.0, 'on') and L_[-1][1] == 'off'
                and not any(x == (0.0, 'on') for x in L_) and (was_ != 'number.t_ladestrom' or all(x[0] == 80.0 for x in L_)))
        A_ = reihe_(eins_, lambda m_: 5000 if m_ % 2 else 0, 240)   # Grundwert 100 A = 5000 W
        halte_ = [len(list(g_)) for _k, g_ in itertools.groupby(x[0] for x in A_)]
        chk('LADEGRENZE_HALT_V1 auch eine Grenze gleich dem Grundwert steht 30 min (%d gesendet, %s)' % (sum(x[2] for x in A_), halte_), all(x >= 30 for x in halte_[1:-1]) and len(halte_) >= 7)
        # Hand
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        h.setze('number.t_min_soc', 50, min=5, max=100, step=1, unit_of_measurement='%')
        n_log = len(h.log)
        e, dev = lauf_()
        chk('Hand: 50 statt 100 -> PAUSE, nichts gesendet, Merker weg (%s)' % e['status'], str(e['status']).startswith('PAUSE') and len(h.log) == n_log
            and e.get('stellt_hier') == {} and e.get('basis') == {})
        h.schlaf(901)
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('nach der Handpause: halten stellt wieder, Grundwert = Wert des Menschen (50) (%s)' % e.get('basis'), h.z['number.t_min_soc']['state'] == '100.0'
            and e.get('basis') == {'number.t_min_soc': 50.0})
        # Herzschlag: Laufluecke
        h.schlaf(1000)
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('Laufluecke 1000 s > Ablauf 900 s: zurueck auf 50, Zeile gesperrt (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '50.0')
        e, dev = lauf_()
        chk('dieselbe Zeile stellt nicht wieder (%s)' % e.get('grund'), h.z['number.t_min_soc']['state'] == '50.0' and 'Ablauf' in str(e.get('grund')))
        # Motor-Stopp
        h.schlaf(900)
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('neue Zeile: halten', h.z['number.t_min_soc']['state'] == '100.0')
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': False, 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone())})
        e, dev = lauf_()
        chk('Motor steht: zurueck auf den Grundwert, Status sagt es (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '50.0'
            and str(e['status']).startswith('OK: Normalzustand -- Motor'))
        motor_lebt(h)
        # Rueckzug: Marker weg
        h.schlaf(900)
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        os.remove(os.path.join(tr, 'hausakku', rahmen.MARKER))
        e, dev = lauf_()
        chk('Marker weg: Rueckzug wartet (Karenz), Wert steht noch (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '100.0' and 'RUECKZUG wartet' in str(e['status']))
        h.schlaf(301)
        motor_lebt(h)
        e, dev = lauf_()
        chk('nach der Karenz: Rueckzug auf den Grundwert (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '50.0' and str(e['status']).startswith('RUECKZUG'))
        open(os.path.join(tr, 'hausakku', rahmen.MARKER), 'w').close()
        # Schatten ohne --scharf
        h.schlaf(900)
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 0})
        n_log = len(h.log)
        e, dev = lauf_(scharf=False)
        chk('ohne --scharf: Schatten, nichts gesendet (%s)' % e['status'], str(e['status']).startswith('SCHATTEN') and len(h.log) == n_log)
        # Steller fremd
        an.st = 'eigen'
        e, dev = lauf_()
        chk('Steller eigen: FREMD, nichts gesendet', str(e['status']).startswith('FREMD') and len(h.log) == n_log)
        an.st = 'ha_profil'
        # Zustand verloren: Ablage
        e, dev = lauf_()
        chk('halten (fuer Zustandsverlust)', h.z['number.t_min_soc']['state'] == '100.0')
        os.remove(os.path.join(tr, 'hausakku', 'zustand.json'))
        _absicht(ap, h.t, {})
        e, dev = lauf_()
        chk('Zustand verloren: Grundwert aus der Ablage, frei stellt 50 zurueck (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '50.0')
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('ABLAGE_GESCHRIEBEN_V1: die Ablage traegt den geschriebenen Wert (%s)' % json.load(open(os.path.join(tr, 'hausakku', BASIS_DATEI))).get('geschrieben'),
            json.load(open(os.path.join(tr, 'hausakku', BASIS_DATEI))).get('geschrieben') == {'number.t_min_soc': [100.0]})
        os.remove(os.path.join(tr, 'hausakku', 'zustand.json'))
        h.setze('number.t_min_soc', 70, min=5, max=100, step=1, unit_of_measurement='%')
        n_log = len(h.log)
        _absicht(ap, h.t, {})
        e, dev = lauf_()
        chk('ABLAGE_GESCHRIEBEN_V1: Zustand verloren, ein Mensch stellte 70 -> PAUSE, 70 bleibt (%s)' % e['status'], float(h.z['number.t_min_soc']['state']) == 70.0
            and len(h.log) == n_log and str(e['status']).startswith('PAUSE'))
        h.setze('number.t_min_soc', 50, min=5, max=100, step=1, unit_of_measurement='%')
        h.schlaf(901)
        motor_lebt(h)
        # EIGEN_KANAL_V1: Merkdatei und Ablage weg
        def beide_weg():
            for f_ in ('zustand.json', BASIS_DATEI):
                os.remove(os.path.join(tr, 'hausakku', f_))
        _absicht(ap, h.t, {'entladen_max_w': 0}); lauf_(); beide_weg(); _absicht(ap, h.t, {}); e, dev = lauf_()
        chk('EIGEN_KANAL_V1: Merkdatei und Ablage weg -> der eigene Wert geht zurueck auf 50 (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '50.0')
        _absicht(ap, h.t, {'entladen_max_w': 0}); lauf_(); beide_weg(); h.setze('number.t_min_soc', 70, min=5, max=100, step=1, unit_of_measurement='%')
        _absicht(ap, h.t, {}); e, dev = lauf_()
        chk('EIGEN_KANAL_V1: ... inzwischen stellte ein Mensch 70 -> 70 bleibt (%s)' % e['status'], float(h.z['number.t_min_soc']['state']) == 70.0)
        h.setze('number.t_min_soc', 50, min=5, max=100, step=1, unit_of_measurement='%')
        h.schlaf(901)
        motor_lebt(h)
        # unlesbar
        h.setze('switch.t_kein_laden', 'unavailable')
        e, dev = lauf_()
        chk('eine Griff-Entity unlesbar -> FEHLER, nichts gesendet', str(e['status']).startswith('FEHLER') and 'unlesbar' in str(e['status']))
        h.setze('switch.t_kein_laden', 'off')
        # Beenden
        _absicht(ap, h.t, {'laden_max_w': 0})
        e, dev = lauf_()
        chk('nicht_laden: Schalter an', h.z['switch.t_kein_laden']['state'] == 'on')
        zs = json.load(open(os.path.join(tr, 'hausakku', 'zustand.json')))
        r = dev.beenden(zs)
        rahmen.atomar(os.path.join(tr, 'hausakku', 'zustand.json'), zs)   # wie rahmen.beenden: der Zustand nach dem Beenden
        chk('Beenden: Schalter zurueck auf off', r.get('ok') and h.z['switch.t_kein_laden']['state'] == 'off')
        # klebt: Bestaetigung bleibt aus
        h.klebt.add('number.t_min_soc')
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('Entity folgt nicht -> FEHLER Zuruecklesen (%s)' % e['status'], str(e['status']).startswith('FEHLER: Zuruecklesen'))
        h.klebt.clear()
        chk('Faehigkeiten: Woerter frei, halten, nicht_laden, laden; entladen_grenze nicht verfuegbar',
            dev.faehigkeiten()['woerter'] == ['frei', 'halten', 'nicht_laden', 'laden'] and dev.faehigkeiten()['nicht_verfuegbar'] == ['entladen_grenze'])
        # --- KNOPF_V1 / SPAET_V1 / WIRKUNG_V1: die Wege fremder Akkus durch den ganzen Lauf ---
        class _HaSpaet(_Ha):
            """eine Einstellung ist erst da, wenn eine andere steht: ab {entity: (Oeffner, Wert, Verzug_s)}"""
            ab = {}

            def zustand(self, eid):
                z = _Ha.zustand(self, eid)
                o = self.ab.get(eid)
                if o and isinstance(z, dict):
                    if self.z[o[0]]['state'] != o[1]:
                        self.offen_seit = None
                        z['state'] = 'unavailable'
                    else:
                        self.offen_seit = self.offen_seit or self.t
                        if self.t - self.offen_seit < o[2]:
                            z['state'] = 'unavailable'
                return z

        class _AnlW(_Anlage):
            def ent(self, r):
                if r in ('akku.entlade_w', 'akku.lade_w'):
                    return {'akku.entlade_w': 'sensor.t_ab', 'akku.lade_w': 'sensor.t_auf'}[r]
                return _Anlage.ent(self, r)

        def neu_(griffe, **attr):
            """frische Welt, frischer Stellweg"""
            h_ = _HaSpaet(t0)
            h_.offen_seit = None
            d_ = tempfile.mkdtemp(prefix='akku_w_', dir=tmp)
            os.makedirs(os.path.join(d_, 'hausakku'))
            open(os.path.join(d_, 'hausakku', rahmen.MARKER), 'w').close()
            g_ = {'fassung': 'GERAET_V1', 'id': 'akku', 'stellweg': 'hausakku', 'name': 'Akku', 'schalten': {'art': 'akku', 'griffe': griffe}, 'schutz': {'ablauf_s': 900}}
            an_ = _AnlW()

            def run(woerter, nach=0):
                h_.t += nach
                motor_lebt(h_)
                rahmen.atomar(os.path.join(d_, 'waechter.json'), {'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen.iso(dt.datetime.fromtimestamp(h_.t, dt.timezone.utc).astimezone()), 'akku': WAECHTER_AKKU})
                _absicht(ap, h_.t, woerter)
                n0 = len(h_.log)
                dv = AkkuTeil(h_, g_, 'hausakku', uhr=h_.uhr, schlaf=h_.schlaf, mono=h_.uhr, motor_ordner=mo)
                e_ = lauf(g_, h_, True, d_, ap, dt.datetime.fromtimestamp(h_.t, dt.timezone.utc).astimezone(), an_, teil=dv)
                kurz = []
                for x in h_.log[n0:]:
                    q = json.loads(x[2])
                    kurz.append((q['entity_id'].split('.', 1)[1], q.get('option', q.get('value', x[1]))))
                return e_, kurz
            run.ordner = os.path.join(d_, 'hausakku')
            zu = lambda: json.load(open(os.path.join(d_, 'hausakku', 'zustand.json')))
            return h_, run, zu
        # Sofar ueber SolaX-Modbus: Zahl, Knopf, dann Betriebsart -- zurueck Betriebsart, Zahl, Knopf
        h, run, zu = neu_({'halten': [{'entity': 'number.s_min', 'wert': 0}, {'entity': 'button.s_neu', 'wert': 'press'}, {'entity': 'select.s_art', 'wert': 'passiv'}]})
        h.setze('number.s_min', -5000, min=-9000, max=9000, step=1, unit_of_measurement='W')
        h.setze('button.s_neu', 'unknown')
        h.setze('select.s_art', 'selbst', options=['selbst', 'passiv'])
        e, L = run({'entladen_max_w': 0})
        chk('KNOPF_V1: Zahl, Knopf, dann Betriebsart (%s %s)' % (e['status'], L), str(e['status']).startswith('OK') and L == [('s_min', 0), ('s_neu', 'press'), ('s_art', 'passiv')])
        chk('KNOPF_V1: der Kanal nennt den Knopf, er hat keinen Grundwert (%s %s)' % (e.get('knopf'), e.get('basis')), e.get('knopf') == ['button.s_neu'] and 'button.s_neu' not in e['basis'])
        e, L = run({'entladen_max_w': 0}, 60)
        chk('KNOPF_V1: steht alles, wird nicht noch einmal gedrueckt (%s)' % L, L == [])
        e, L = run({}, 60)
        chk('KNOPF_V1: zurueck -- Betriebsart, Zahl, zuletzt der Knopf (%s)' % L, L == [('s_art', 'selbst'), ('s_min', -5000), ('s_neu', 'press')])
        d_alt = h.dienst
        h.dienst = lambda dom, dn, q: (_ for _ in ()).throw(IOError('HTTP 500')) if dn == 'press' else d_alt(dom, dn, q)
        e, L = run({'entladen_max_w': 0}, 60)
        chk('KNOPF_V1: scheitert der Druck, bleibt er offen (%s)' % zu().get('g_knopf'), 'button.s_neu' in (zu().get('g_knopf') or {}))
        h.dienst = d_alt
        e, L = run({'entladen_max_w': 0}, 60)
        chk('KNOPF_V1: der offene Druck wird nachgeholt (%s %s)' % (L, zu().get('g_knopf')), L[:1] == [('s_neu', 'press')] and not zu().get('g_knopf') and h.z['select.s_art']['state'] == 'passiv')
        h.dienst = lambda dom, dn, q: (_ for _ in ()).throw(IOError('HTTP 500')) if dn == 'press' else d_alt(dom, dn, q)
        run({}, 60)
        offen_ = dict(zu().get('g_knopf') or {})
        h.dienst = d_alt
        e, L = run({}, 60)
        chk('KNOPF_V1: scheitert erst der letzte Druck beim Zurueckstellen, wird allein er nachgeholt (%s %s)' % (offen_, L), 'button.s_neu' in offen_ and L == [('s_neu', 'press')] and not zu().get('g_knopf'))
        h.dienst = lambda dom, dn, q: (_ for _ in ()).throw(IOError('HTTP 500')) if dn == 'press' else d_alt(dom, dn, q)
        h2 = {'halten': [{'entity': 'number.s_min', 'wert': 0}, {'entity': 'button.s_neu', 'wert': 'press'}]}
        hz, runz, zuz = neu_(h2)
        hz.setze('number.s_min', -5000, min=-9000, max=9000, step=1, unit_of_measurement='W')
        hz.setze('button.s_neu', 'unknown')
        dz_ = hz.dienst
        hz.dienst = lambda dom, dn, q: (_ for _ in ()).throw(IOError('HTTP 500')) if dn == 'press' else dz_(dom, dn, q)
        runz({'entladen_max_w': 0})
        offen_ = dict(zuz().get('g_knopf') or {})
        hz.dienst = dz_
        e, L = runz({'entladen_max_w': 0}, 60)
        chk('KNOPF_V1: die Zahl steht schon, nur der Druck fehlt -- er wird nachgeholt (%s %s)' % (offen_, L), 'button.s_neu' in offen_ and L == [('s_neu', 'press')] and not zuz().get('g_knopf'))
        h.dienst = d_alt
        chk('KNOPF_V1: ein Griff nur aus einem Knopf ist keiner', griffe({'schalten': {'art': 'akku', 'griffe': {'halten': [{'entity': 'button.s_neu', 'wert': 'press'}]}}})[0] == {})
        chk('KNOPF_V1: ein Knopf mit anderem Wert als press zaehlt nicht', griffe({'schalten': {'art': 'akku', 'griffe': {'halten': [
            {'entity': 'number.s_min', 'wert': 0}, {'entity': 'button.s_neu', 'wert': 'an'}]}}})[0] == {})
        # DRUCK_LESEN_V1: Sofar am Stick LSE-3 -- jedes Schreiben meldet HTTP 500, auch wenn es ankam; die Zahlen zeigen nach 120 s wieder den Wert aus dem Geraet
        import urllib.error

        def stick(kommt_an, code=500, lesen=300, auswahl=False):
            kn_ = dict({'entity': 'button.s_neu', 'wert': 'press'}, **({'nachlesen_s': lesen} if lesen else {}))
            h_, run_, zu_ = neu_({'halten': [{'entity': 'number.s_min', 'wert': 0}, kn_, {'entity': 'select.s_art', 'wert': 'passiv'}]})
            h_.setze('number.s_min', -5000, min=-9000, max=9000, step=1, unit_of_measurement='W')
            h_.setze('button.s_neu', 'unknown')
            h_.setze('select.s_art', 'selbst', options=['selbst', 'passiv'])
            h_.reg, h_.um, h_.kommt_an, h_.liest = -5000.0, None, kommt_an, True
            alt_z, alt_d = h_.zustand, h_.dienst

            def zustand(eid):
                if h_.um is not None and h_.t - h_.um > 120 and h_.liest:
                    h_.z['number.s_min']['state'], h_.um = str(h_.reg), None
                return alt_z(eid)

            def dienst(dom, dn, q):
                zustand('number.s_min')
                a_ = alt_d(dom, dn, q)
                if dn == 'set_value':
                    h_.um = h_.t
                if dn == 'press' and h_.kommt_an:
                    h_.reg = float(h_.z['number.s_min']['state'])
                if dn == 'press' or (auswahl and dn == 'select_option'):
                    raise urllib.error.HTTPError('http://t', code, 'Fehler', None, None)
                return a_
            h_.zustand, h_.dienst = zustand, dienst
            return h_, run_, zu_

        def fahrt(run_, h_, woerter, n):
            out = []
            for _i in range(n):
                e_, L_ = run_(woerter, 60)
                out.append((str(e_['status']), L_, h_.reg, h_.z['select.s_art']['state']))
            return out
        h, run, zu = stick(True)
        A = fahrt(run, h, {'entladen_max_w': 0}, 9)
        L = [x for a in A for x in a[1]]
        chk('DRUCK_LESEN_V1: Fehler gemeldet, Befehl angekommen -- ein Druck, nach dem Nachlesen die Betriebsart (%s %s)' % (L, A[-1][0]), L == [('s_min', 0), ('s_neu', 'press'), ('s_art', 'passiv')] and A[-1][0].startswith('OK') and not zu().get('g_druck') and not zu().get('g_knopf'))
        chk('DRUCK_LESEN_V1: vor dem Nachlesen bleibt die Betriebsart, und der Bericht sagt es (%s)' % A[2][0], all(a[3] == 'selbst' for a in A[:4]) and 'wird nachgelesen' in A[2][0])
        A = fahrt(run, h, {}, 9)
        L = [x for a in A for x in a[1]]
        chk('DRUCK_LESEN_V1: zurueck -- die Betriebsart sofort, ein Druck, danach Ruhe (%s %s)' % (L, A[-1][0]), L == [('s_art', 'selbst'), ('s_min', -5000), ('s_neu', 'press')] and h.reg == -5000 and A[-1][0].startswith('OK') and not zu().get('g_akku') and not zu().get('g_knopf'))
        h, run, zu = stick(True, auswahl=True)
        A = fahrt(run, h, {'entladen_max_w': 0}, 9)
        chk('DRUCK_LESEN_V1: auch die Betriebsart meldet einen Fehler und steht doch (%s)' % (A[-1],), A[-1][0].startswith('OK') and A[-1][2:] == (0.0, 'passiv') and sum(x[0] == 's_art' for a in A for x in a[1]) == 1)
        h, run, zu = stick(False)
        A = fahrt(run, h, {'entladen_max_w': 0}, 20)
        L = [x for a in A for x in a[1]]
        chk('DRUCK_LESEN_V1: Befehl kam wirklich nicht an -- nie auf passiv, keine Handpause, Zahl und Druck noch einmal (%s %s)' % (L, A[-1][0]), all(a[3] == 'selbst' for a in A) and not any('Hand' in a[0] for a in A)
            and 3 <= L.count(('s_neu', 'press')) <= 7 and L == [('s_min', 0), ('s_neu', 'press')] * L.count(('s_neu', 'press')) and any('Verbindung' in a[0] for a in A))
        h.kommt_an = True
        A = fahrt(run, h, {'entladen_max_w': 0}, 14)
        chk('DRUCK_LESEN_V1: kommt er wieder an, steht der Griff (%s)' % (A[-1],), A[-1][0].startswith('OK') and A[-1][2:] == (0.0, 'passiv') and not zu().get('g_druck_n'))
        h.kommt_an = False
        A = fahrt(run, h, {}, 7)
        h.kommt_an = True
        A += fahrt(run, h, {}, 14)
        chk('DRUCK_LESEN_V1: kam das Zuruecknehmen nicht an, geht der Grundwert noch einmal hinaus (%s %s)' % (h.reg, A[-1][0]), h.reg == -5000 and A[-1][3] == 'selbst' and A[-1][0].startswith('OK') and not zu().get('g_knopf') and not zu().get('g_akku'))
        h, run, zu = stick(False)
        h.liest = False   # der Stick ist ganz weg: nichts kommt an, nichts wird gelesen, die Zahl zeigt den Wunsch weiter
        A = fahrt(run, h, {'entladen_max_w': 0}, 10)
        h.liest = h.kommt_an = True
        B = fahrt(run, h, {'entladen_max_w': 0}, 14)
        chk('DRUCK_LESEN_V1: beim Nachlesen war der Stick weg -- springt die Zahl auf den alten Wert zurueck, geht der Befehl noch einmal hinaus, keine Handpause (%s | %s)' % (A[-1][0], B[-1]),
            A[-1][0].startswith('OK') and not any('Hand' in a[0] for a in B) and B[-1][0].startswith('OK') and B[-1][2:] == (0.0, 'passiv'))
        h, run, zu = stick(True)
        fahrt(run, h, {'entladen_max_w': 0}, 9)
        h.z['number.s_min']['state'], h.reg = '-2000', -2000.0
        A = fahrt(run, h, {'entladen_max_w': 0}, 1)
        chk('DRUCK_LESEN_V1: ein anderer Wert als der von vorher ist die Hand des Menschen (%s)' % A[0][0], 'Hand' in A[0][0])
        h, run, zu = stick(True)
        n_ = 0
        for _i in range(40):
            A = fahrt(run, h, {'entladen_max_w': 0}, 1)
            if 'Hand' in A[0][0]:
                break
            if A[0][0].startswith('OK: steht'):
                h.z['number.s_min']['state'], h.reg, n_ = '-5000', -5000.0, n_ + 1
        chk('DRUCK_LESEN_V1: stellt der Mensch immer wieder den alten Wert, gilt beim dritten Mal seine Hand (%d %s)' % (n_, A[0][0]), n_ == 3 and 'Hand' in A[0][0])
        h, run, zu = stick(True, code=400)
        fahrt(run, h, {'entladen_max_w': 0}, 1)
        chk('DRUCK_LESEN_V1: ein abgelehnter Aufruf (400) wird nicht nachgelesen', not zu().get('g_druck') and 'button.s_neu' in zu()['g_knopf'])
        h, run, zu = stick(True, lesen=0)
        A = fahrt(run, h, {'entladen_max_w': 0}, 9)
        chk('DRUCK_LESEN_V1: ohne nachlesen_s zaehlt nur ein Druck ohne Fehler', all(a[3] == 'selbst' for a in A) and not zu().get('g_druck'))
        # GERAET_RUECKFALL_V1: Sungrow im Externen EMS -- nach dem Umschalten laufen 20 s, die Laufzeit gibt mehr; laeuft sie ab, geht das Geraet selbst in den Eigenverbrauch
        def sungrow(L=None, hb_geht=True, hb_nach=0):
            h_, run_, zu_ = neu_({'netzladen': L or [{'entity': 'number.g_l', 'wert': '$w', 'einheit': 'W'}, {'entity': 'select.g_cmd', 'wert': 'charge'}, {'entity': 'select.g_ems', 'wert': 'external_ems'},
                                                     {'entity': 'number.g_hb', 'wert': 900, 'erneuern_s': 300, 'ablauf': True}]})
            h_.setze('number.g_l', 0, min=0, max=10000, step=1, unit_of_measurement='W')
            h_.setze('number.g_hb', 0, min=1, max=1000, step=1, unit_of_measurement='s')
            h_.setze('select.g_cmd', 'stop', options=['stop', 'charge', 'discharge'])
            h_.setze('select.g_ems', 'self', options=['self', 'forced', 'external_ems'])
            for q_, w_ in (('sensor.t_soc', 50), ('switch.t_sg4', 'off'), ('binary_sensor.t_auto', 'off')):
                h_.setze(q_, w_)
            h_.ende, h_.hb_geht, h_.seit = None, hb_geht, 0
            alt_z, alt_d = h_.zustand, h_.dienst

            def tick():
                if h_.ende is not None and h_.t >= h_.ende:
                    h_.z['select.g_ems']['state'], h_.z['select.g_cmd']['state'], h_.z['number.g_hb']['state'], h_.ende = 'self', 'stop', '0', None
                elif h_.ende is not None:
                    h_.z['number.g_hb']['state'] = str(int(h_.ende - h_.t))

            def zustand(eid):
                tick()
                return alt_z(eid)

            def dienst(dom, dn, q):
                tick()
                e_ = q.get('entity_id')
                if e_ == 'number.g_hb' and (h_.z['select.g_ems']['state'] != 'external_ems' or not h_.hb_geht or h_.t < h_.seit + hb_nach):
                    raise urllib.error.HTTPError('http://t', 500, 'nur im Externen EMS', None, None)
                a_ = alt_d(dom, dn, q)
                if e_ == 'select.g_ems':
                    h_.ende = h_.t + 20 if q['option'] == 'external_ems' else None
                    h_.seit = h_.t
                elif e_ == 'number.g_hb':
                    h_.ende = h_.t + float(q['value'])
                return a_
            h_.zustand, h_.dienst, h_.tick = zustand, dienst, tick
            return h_, run_, zu_

        def strecke(run_, h_, woerter, n):
            out = []
            for _i in range(n):
                e_, L_ = run_(woerter, 60)
                h_.tick()
                out.append((str(e_['status']), L_, h_.z['select.g_ems']['state'] == 'external_ems' and h_.z['select.g_cmd']['state'] == 'charge'))
            return out
        LADEN = {'ladeleistung_w': 3000}
        h, run, zu = sungrow()
        A = strecke(run, h, LADEN, 40)
        hb = sum(x[0] == 'g_hb' for a in A for x in a[1])
        chk('GERAET_RUECKFALL_V1: laedt durch, die Laufzeit wird alle 5 min erneuert, keine Handpause (%d Laeufe laden, %d mal gesendet, %s)' % (sum(a[2] for a in A), hb, A[-1][0]),
            all(a[2] for a in A) and 7 <= hb <= 9 and all(a[0].startswith('OK') for a in A) and [x[0] for x in A[0][1]] == ['g_l', 'g_cmd', 'g_ems', 'g_hb'])
        chk('GERAET_RUECKFALL_V1: die Laufzeit ist kein Wert von uns (%s)' % sorted(zu()['g_akku']), 'number.g_hb' not in zu()['g_akku'] and 'number.g_hb' not in (rahmen.json_lesen(os.path.join(run.ordner, BASIS_DATEI))[0] or {}).get('basis', {'number.g_hb': 0}))
        h.t += 1800
        h.tick()
        chk('GERAET_RUECKFALL_V1: faellt alles aus, endet das Netzladen im Geraet von selbst', h.z['select.g_ems']['state'] == 'self' and h.z['select.g_cmd']['state'] == 'stop')
        e, L = run(LADEN, 60)
        A = strecke(run, h, LADEN, 3)
        chk('GERAET_RUECKFALL_V1: nach der Luecke ohne Handpause weiter (%s | %s)' % (e['status'], A[-1][0]), 'Hand' not in str(e['status']) and not any('Hand' in a[0] for a in A) and A[-1][2])
        A = strecke(run, h, {}, 3)
        chk('GERAET_RUECKFALL_V1: normales Ende -- alles zurueck, die Laufzeit nicht (%s %s)' % (A[0][1], A[-1][0]), [x[0] for x in A[0][1]] == ['g_ems', 'g_cmd', 'g_l'] and A[-1][0].startswith('OK') and not zu().get('g_nachlauf') and not zu().get('g_akku'))
        h, run, zu = sungrow()
        strecke(run, h, LADEN, 4)
        h.z['select.g_ems']['state'], h.ende = 'self', None
        e, L = run(LADEN, 60)
        chk('GERAET_RUECKFALL_V1: stellt der Mensch vor dem Ablauf um, gilt seine Hand (%s %s)' % (e['status'], L), 'Hand' in str(e['status']) and not any(x[0] == 'g_ems' for x in L))
        h, run, zu = sungrow(hb_nach=14)
        A = strecke(run, h, LADEN, 3)
        chk('GERAET_RUECKFALL_V1: nimmt das Geraet die Laufzeit erst Sekunden nach dem Umschalten, wartet der Lauf darauf (%s)' % A[0][0], A[0][0].startswith('OK') and all(a[2] for a in A))
        h, run, zu = sungrow(hb_geht=False)
        A = strecke(run, h, LADEN, 12)
        chk('GERAET_RUECKFALL_V1: kommt die Laufzeit nicht an, FEHLER und nach zwei Versuchen zurueck, keine Handpause (%s | %s)' % (A[0][0], A[-1][0]), 'Laufzeit' in A[0][0] and A[0][0].startswith('FEHLER')
            and sum(x[0] == 'g_ems' and x[1] == 'external_ems' for a in A for x in a[1]) == 2 and not any('Hand' in a[0] for a in A) and zu()['g_spaet'].get('sperre_bis') and h.z['select.g_ems']['state'] == 'self')
        h, run, zu = sungrow()
        A = strecke(run, h, LADEN, 6)
        h.hb_geht = False
        A = strecke(run, h, LADEN, 12)
        chk('GERAET_RUECKFALL_V1: scheitert das Erneuern laenger, geht der Griff geordnet zurueck (%s)' % A[-1][0], any(a[0].startswith('FEHLER') for a in A) and not any('Hand' in a[0] for a in A) and h.z['select.g_ems']['state'] == 'self' and float(h.z['number.g_l']['state']) == 0)
        hb_ = {'entity': 'number.g_hb', 'wert': 900, 'erneuern_s': 300, 'ablauf': True}
        ems_ = {'entity': 'select.g_ems', 'wert': 'external_ems'}
        l_ = {'entity': 'number.g_l', 'wert': '$w', 'einheit': 'W'}
        chk('GERAET_RUECKFALL_V1: falsch gebaute Griffe werden abgelehnt', all(griffe({'schalten': {'art': 'akku', 'griffe': {'netzladen': x}}})[0] == {} for x in (
            [l_, hb_, ems_], [hb_], [ems_, l_, hb_], [l_, ems_, dict(hb_, erneuern_s=900)], [l_, ems_, dict(hb_, erneuern_s=None)])) and griffe({'schalten': {'art': 'akku', 'griffe': {'netzladen': [l_, ems_, hb_]}}})[1] == [])
        # Homevolt: die Betriebsart ist erst nach "Local mode" da
        GH = {'halten': [{'entity': 'switch.v_lokal', 'wert': 'on'}, {'entity': 'select.v_art', 'wert': 'solar'}]}

        def homevolt(verzug, grund='idle'):
            h_, run_, zu_ = neu_(GH)
            h_.setze('switch.v_lokal', 'off')
            h_.setze('select.v_art', grund, options=['idle', 'solar'])
            h_.setze('sensor.t_ab', 0, unit_of_measurement='W')
            h_.setze('sensor.t_auf', 0, unit_of_measurement='W')
            h_.ab = {'select.v_art': ('switch.v_lokal', 'on', verzug)}
            return h_, run_, zu_
        h, run, zu = homevolt(2)
        e, L = run({'entladen_max_w': 0})
        chk('SPAET_V1: erst der Schalter, dann die Betriebsart, ein Lauf (%s %s)' % (e['status'], L), str(e['status']).startswith('OK') and L == [('v_lokal', 'turn_on'), ('v_art', 'solar')])
        chk('SPAET_V1: der Grundwert der spaeten Einstellung ist der, den sie nach dem Umschalten zeigte (%s)' % e.get('basis'), e.get('basis') == {'switch.v_lokal': 'off', 'select.v_art': 'idle'})
        e, L = run({}, 60)
        chk('SPAET_V1: zurueck in umgekehrter Schreibfolge, der Schalter zuletzt (%s)' % L, L == [('v_art', 'idle'), ('v_lokal', 'turn_off')])
        e, L = run({}, 60)
        chk('SPAET_V1: in Ruhe ist die nicht lesbare Betriebsart kein Fehler (%s %s)' % (e['status'], L), str(e['status']).startswith('OK') and L == [])
        chk('SPAET_V1: Oeffner ist nur, was davor steht', oeffner(GH, 'select.v_art') == ['switch.v_lokal'] and oeffner(GH, 'switch.v_lokal') == []
            and oeffner({'halten': list(reversed(GH['halten']))}, 'select.v_art') == [])
        h, run, zu = homevolt(99999)
        e, L = run({'entladen_max_w': 0})
        chk('SPAET_V1: kommt sie nicht, FEHLER statt still (%s)' % e['status'], not str(e['status']).startswith('OK') and L == [('v_lokal', 'turn_on')])
        for _i in range(6):
            e, L = run({'entladen_max_w': 0}, 60)
        chk('SPAET_V1: nach %d s geht der Schalter zurueck und bleibt es (%s)' % (SPAET_AUF_S, zu().get('g_spaet')), h.z['switch.v_lokal']['state'] == 'off'
            and (zu().get('g_spaet') or {}).get('sperre_bis'))
        e, L = run({'entladen_max_w': 0}, 60)
        chk('SPAET_V1: waehrend der Sperre wird nicht geschaltet (%s)' % L, L == [])
        h.ab = {}
        e, L = run({'entladen_max_w': 0}, SPAET_SPERRE_S)
        chk('SPAET_V1: danach der naechste Versuch (%s %s)' % (e['status'], L), str(e['status']).startswith('OK') and ('v_lokal', 'turn_on') in L)
        h, run, zu = homevolt(0, 'unknown')
        e, L = run({'entladen_max_w': 0})
        chk('SPAET_V1: ohne Wert (unknown) gestellt, kein Grundwert erfunden (%s %s)' % (e['status'], e.get('basis')), str(e['status']).startswith('OK') and L[-1] == ('v_art', 'solar')
            and e.get('basis') == {'switch.v_lokal': 'off'})
        e, L = run({}, 60)
        chk('SPAET_V1: was keinen Grundwert hatte, wird nicht zurueckgestellt (%s)' % L, L == [('v_lokal', 'turn_off')] and not zu().get('griffe'))
        h, run, zu = homevolt(0)
        h.ab = {'switch.v_lokal': ('select.v_art', 'nie', 0)}
        e, L = run({'entladen_max_w': 0})
        chk('SPAET_V1: der Oeffner selbst unlesbar -> FEHLER, nichts gestellt (%s)' % e['status'], str(e['status']).startswith('FEHLER') and L == [])
        # WIRKUNG_V1
        h, run, zu = homevolt(0)
        h.ab = {}
        W_ = []
        for i in range(8):
            h.setze('sensor.t_ab', 1.8, unit_of_measurement='kW')
            h.z['sensor.t_ab']['last_updated'] = dt.datetime.fromtimestamp(h.t + (60 if i else 0), dt.timezone.utc).isoformat()
            e, L = run({'entladen_max_w': 0}, 60 if i else 0)
            W_.append(str(e['status']).startswith('FEHLER'))
        chk('WIRKUNG_V1: 1,8 kW trotz halten -> nach 5 min FEHLER, nicht frueher (%s %s)' % (W_, e['status']), W_ == [False] * 5 + [True] * 3 and '1800 W' in e['status'])
        h.setze('sensor.t_ab', 40, unit_of_measurement='W')
        h.z['sensor.t_ab']['last_updated'] = dt.datetime.fromtimestamp(h.t + 60, dt.timezone.utc).isoformat()
        e, L = run({'entladen_max_w': 0}, 60)
        chk('WIRKUNG_V1: folgt er, ist es wieder OK (%s)' % e.get('wirkung'), str(e['status']).startswith('OK') and e['wirkung']['art'] == 'folgt')
        now = h.t
        z_ = lambda w, u='W', alt=0: {'state': str(w), 'attributes': {'unit_of_measurement': u}, 'last_updated': dt.datetime.fromtimestamp(now - alt, dt.timezone.utc).isoformat()}
        w_ = lambda teile, x, f=1: wirkung(teile, {'sensor.p': x}, {'entladen': 'sensor.p', 'laden': 'sensor.p'}, {'entladen': f, 'laden': -f}, now)[0]
        chk('WIRKUNG_V1: alte, tote und fehlende Messung sagt nichts', [w_(['halten'], z_(2000, 'W', 9999)), w_(['halten'], z_('unavailable')), w_(['halten'], None)] == [None] * 3)
        chk('WIRKUNG_V1: ein Wert fuer beide Richtungen -- der Faktor entscheidet', [w_(['halten'], z_(-2000)), w_(['nicht_laden'], z_(-2000)), w_(['halten'], z_(2000)), w_(['halten'], z_(-2000), -1)]
            == ['folgt', 'folgt_nicht', 'folgt_nicht', 'folgt_nicht'])
        chk('WIRKUNG_V1: Ruheverbrauch zaehlt nicht', w_(['halten'], z_(WIRKUNG_W)) == 'folgt')
        chk('WIRKUNG_V1: fehlt die Messung einer Richtung, zaehlt die andere trotzdem', wirkung(['halten', 'nicht_laden'], {'sensor.p': z_(2000)}, {'entladen': 'sensor.x', 'laden': 'sensor.p'}, {}, now)[0] == 'folgt_nicht')
        # --- Funde der Zweitpruefung (Attrappe zp1): Grundwert, Ruecknahme, Ablehnen, Erneuern ---
        W_AT = dict(min=-9000, max=9000, step=1, unit_of_measurement='W')

        def stoert(h_, wenn):
            """Dienste, fuer die wenn(entity, dienst) gilt, enden mit HTTP 500 -> Funktion, die das beendet"""
            alt = h_.dienst
            h_.dienst = lambda dom, dn, q: (_ for _ in ()).throw(IOError('HTTP 500')) if wenn(q['entity_id'], dn) else alt(dom, dn, q)
            return lambda: setattr(h_, 'dienst', alt)
        h, run, zu = neu_({'halten': [{'entity': 'switch.f_an', 'wert': 'on'}, {'entity': 'number.f_ent', 'wert': 0}]})
        h.setze('switch.f_an', 'on')
        h.setze('number.f_ent', 5000, **W_AT)
        run({'entladen_max_w': 0})
        h.setze('number.f_ent', 'unavailable', **W_AT)
        e, L = run({'entladen_max_w': 0}, 60)
        chk('Grundwert: stand der Oeffner schon vorher so, bleibt der Grundwert der kurz fehlenden Zahl gemerkt (%s)' % zu().get('g_akku'), (zu()['g_akku'].get('number.f_ent') or {}).get('basis') == 5000
            and not str(e['status']).startswith('OK'))
        h.setze('number.f_ent', 0, **W_AT)
        run({'entladen_max_w': 0}, 60)
        e, L = run({}, 60)
        chk('Grundwert: danach geht sie auf 5000 zurueck (%s)' % L, L == [('f_ent', 5000)])
        GK = {'halten': [{'entity': 'number.k_min', 'wert': 0}, {'entity': 'number.k_max', 'wert': 9000, 'weich': True}, {'entity': 'button.k_neu', 'wert': 'press'}, {'entity': 'select.k_art', 'wert': 'passiv'}],
              'nicht_laden': [{'entity': 'number.k_min', 'wert': -9000, 'weich': True}, {'entity': 'number.k_max', 'wert': 0}, {'entity': 'button.k_neu', 'wert': 'press'}, {'entity': 'select.k_art', 'wert': 'passiv'}],
              'netzladen': [{'entity': 'number.k_min', 'wert': '$w', 'einheit': 'W'}, {'entity': 'button.k_neu', 'wert': 'press'}, {'entity': 'select.k_art', 'wert': 'passiv'}]}

        def sofar():
            h_, run_, zu_ = neu_(GK)
            h_.setze('number.k_min', -5000, **W_AT)
            h_.setze('number.k_max', 5000, **W_AT)
            h_.setze('button.k_neu', 'unknown')
            h_.setze('select.k_art', 'selbst', options=['selbst', 'passiv'])
            return h_, run_, zu_
        h, run, zu = sofar()
        e, L = run({'entladen_max_w': 0, 'laden_max_w': 0})
        chk('WEICH_V1: halten und nicht_laden zusammen -- beide Grenzen 0 (%s %s)' % (e['status'], L), str(e['status']).startswith('OK') and L[:2] == [('k_min', 0), ('k_max', 0)])
        chk('WEICH_V1: allein gilt die volle Leistung der anderen Richtung', soll_werte(GK, {'entladen_max_w': 0}, dict(h.z))[0]['number.k_max'] == 9000
            and soll_werte(GK, {'laden_max_w': 0}, dict(h.z))[0]['number.k_min'] == -9000)
        hart = json.loads(json.dumps(GK).replace(', "weich": true', ''))
        chk('WEICH_V1: ohne weich bleibt es ein Widerspruch', 'zwei Griffe' in str(soll_werte(hart, {'entladen_max_w': 0, 'laden_max_w': 0}, dict(h.z))[3]))
        # ein gescheiterter Druck haelt die Ruecknahme nicht auf
        # BEENDEN_BESTAETIGT_V1: meldet das Geraet den Grundwert noch nicht, bleibt er gemerkt -- der naechste Start stellt ihn her
        h, run, zu = neu_({'halten': [{'entity': 'number.n_b', 'wert': 0}]})
        h.setze('number.n_b', 4000, **W_AT)
        run({'entladen_max_w': 0})
        zs = zu()
        dv = AkkuTeil(h, {'fassung': 'GERAET_V1', 'id': 'akku', 'stellweg': 'hausakku', 'name': 'Akku', 'schalten': {'art': 'akku', 'griffe': {'halten': [{'entity': 'number.n_b', 'wert': 0}]}}, 'schutz': {'ablauf_s': 900}}, 'hausakku', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr)
        h.klebt.add('number.n_b')
        r = dv.beenden(zs)
        chk('BEENDEN_BESTAETIGT_V1: noch nicht zurueck -> der Grundwert bleibt gemerkt (%s %s)' % (r, zs.get('g_akku')), ((zs.get('g_akku') or {}).get('number.n_b') or {}).get('basis') == 4000)
        h.klebt.clear()
        r = dv.beenden(zs)
        chk('BEENDEN_BESTAETIGT_V1: zurueck -> nichts mehr gemerkt (%s)' % zs.get('g_akku'), float(h.z['number.n_b']['state']) == 4000 and not zs.get('g_akku'))
        h, run, zu = sofar()
        run({'entladen_max_w': 0})
        gut = stoert(h, lambda e_, dn: dn == 'press')
        e, L = run({}, 60)
        chk('ZURUECK_EINZELN_V1: scheitert der Knopf, sind Betriebsart und Zahlen trotzdem zurueck (%s)' % e['status'], h.z['select.k_art']['state'] == 'selbst' and float(h.z['number.k_min']['state']) == -5000
            and not str(e['status']).startswith('OK'))
        e, L = run({}, 60)
        chk('KNOPF_V1: der Kanal nennt den offenen Druck auch, wenn sonst alles zurueck ist (%s)' % e.get('knopf'), e.get('knopf') == ['button.k_neu'] and e.get('stellt_hier') == {})
        gut()
        zs = zu()
        dv = AkkuTeil(h, {'fassung': 'GERAET_V1', 'id': 'akku', 'stellweg': 'hausakku', 'name': 'Akku', 'schalten': {'art': 'akku', 'griffe': GK}, 'schutz': {'ablauf_s': 900}}, 'hausakku', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr, motor_ordner=mo)
        n0, r = len(h.log), dv.beenden(zs)
        chk('KNOPF_V1: Beenden holt den offenen Druck nach (%s)' % r, r.get('ok') and [x[1] for x in h.log[n0:]] == ['press'] and not zs.get('g_knopf'))
        h, run, zu = sofar()
        run({'entladen_max_w': 0})
        gut = stoert(h, lambda e_, dn: dn == 'press')
        halt_, globals()['RUHIG_HALT_S'] = RUHIG_HALT_S, 0.0   # LADEGRENZE_HALT_V1: hier geht es um den Knopf
        run({'laden_max_w': 0}, 60)
        chk('KNOPF_V1: der Druck steht aus (%s)' % zu().get('g_knopf'), bool(zu().get('g_knopf')))
        run({}, 60)
        globals()['RUHIG_HALT_S'] = halt_
        chk('ZURUECK_EINZELN_V1: auch ein schon ausstehender Druck haelt die Betriebsart nicht auf', h.z['select.k_art']['state'] == 'selbst')
        gut()
        e, L = run({}, 60)
        chk('KNOPF_V1: nach der Ruecknahme wird der Druck nachgeholt (%s %s)' % (e['status'], L), L == [('k_neu', 'press')] and not zu().get('g_knopf'))
        # Schritt fuer Schritt: was nicht zurueckgeht, haelt die anderen nicht auf
        h, run, zu = homevolt(0)
        run({'entladen_max_w': 0})
        h.klebt.add('select.v_art')
        e, L = run({}, 60)
        chk('ZURUECK_EINZELN_V1: folgt die Betriebsart nicht, geht der Schalter trotzdem zurueck (%s %s)' % (e['status'], L), h.z['switch.v_lokal']['state'] == 'off' and not str(e['status']).startswith('OK'))
        h, run, zu = homevolt(0)
        run({'entladen_max_w': 0})
        gut = stoert(h, lambda e_, dn: e_ == 'select.v_art')
        e, L = run({}, 60)
        chk('ZURUECK_EINZELN_V1: scheitert ihr Dienst, ebenso (%s)' % e['status'], h.z['switch.v_lokal']['state'] == 'off' and 'HTTP 500' in str(e['status']))
        gut()
        # AKKU_NEIN_V1: was von uns steht, geht zurueck, auch wenn die neue Zeile nicht stellbar ist
        h, run, zu = neu_(hart)
        for q in ('number.k_min', 'number.k_max'):
            h.setze(q, -5000 if q.endswith('min') else 5000, **W_AT)
        h.setze('button.k_neu', 'unknown')
        h.setze('select.k_art', 'selbst', options=['selbst', 'passiv'])
        e, L = run({'entladen_max_w': 0, 'laden_max_w': 0})
        chk('AKKU_NEIN_V1: steht nichts von uns, wird abgelehnt (%s)' % e['status'], str(e['status']).startswith('ABGELEHNT') and L == [])
        run({'entladen_max_w': 0}, 60)
        e, L = run({'entladen_max_w': 0, 'laden_max_w': 0}, 60)
        chk('AKKU_NEIN_V1: steht etwas von uns, geht es zurueck (%s %s)' % (e['status'], L), h.z['select.k_art']['state'] == 'selbst' and float(h.z['number.k_min']['state']) == -5000 and 'zwei Griffe' in json.dumps(e))
        # SPAET_V1: ein alter Fehlversuch zaehlt nicht weiter, wenn der Rest doch noch angekommen ist
        h, run, zu = homevolt(0)
        h.klebt.add('select.v_art')
        run({'entladen_max_w': 0})
        chk('SPAET_V1: der Fehlversuch ist gemerkt (%s)' % zu().get('g_spaet'), (zu().get('g_spaet') or {}).get('seit') is not None)
        h.klebt.clear()
        h.z['select.v_art']['state'] = 'solar'
        run({'entladen_max_w': 0}, 60)
        chk('SPAET_V1: kommt der Rest von selbst an, beginnt die Uhr neu (%s)' % zu().get('g_spaet'), not (zu().get('g_spaet') or {}).get('seit'))
        # nie angekommen: der Grundwert wird vergessen, der Wert des Menschen bleibt
        h, run, zu = neu_({'halten': [{'entity': 'number.n_b', 'wert': 0}]})
        h.setze('number.n_b', 4000, **W_AT)
        gut = stoert(h, lambda e_, dn: True)
        run({'entladen_max_w': 0})
        gut()
        run({}, 60)
        run({}, NIE_GESTELLT_S)
        h.z['number.n_b']['state'] = '2500'
        e, L = run({}, 60)
        chk('Grundwert: nie angekommen -> der Wert des Menschen bleibt (%s %s)' % (L, zu().get('g_akku')), L == [] and float(h.z['number.n_b']['state']) == 2500)
        # gesendet, angenommen, nie gefolgt (raus): auch dann ist der Grundwert nach der Frist vergessen
        h, run, zu = neu_({'halten': [{'entity': 'number.n_b', 'wert': 0}]})
        h.setze('number.n_b', 4000, **W_AT)
        h.klebt.add('number.n_b')
        run({'entladen_max_w': 0})
        h.klebt.clear()
        for _i in range(3):
            run({}, NIE_GESTELLT_S)
        h.z['number.n_b']['state'] = '2500'
        e, L = run({}, 60)
        chk('Grundwert: angenommen, aber nie gefolgt -> nach der Frist bleibt der Wert des Menschen (%s %s)' % (L, zu().get('g_akku')), L == [] and float(h.z['number.n_b']['state']) == 2500)
        # Pruefer 3: ein Oeffner allein beweist nichts; Hand kurz nach dem gescheiterten Senden; Knopf ohne Griff; Fehler des Rueckzugs
        GL = {'halten': [{'entity': 'switch.v_lokal', 'wert': 'on'}, {'entity': 'select.v_art', 'wert': 'solar'}],
              'netzladen': [{'entity': 'switch.v_lokal', 'wert': 'on'}, {'entity': 'select.v_art', 'wert': 'laden'}, {'entity': 'number.v_w', 'wert': '$w', 'einheit': 'W'}]}

        def lokal_an():
            h_, run_, zu_ = neu_(GL)
            h_.setze('switch.v_lokal', 'on')
            h_.setze('select.v_art', 'idle', options=['idle', 'solar', 'laden'])
            h_.setze('number.v_w', 0, **W_AT)
            for q, w in (('sensor.t_soc', 50), ('switch.t_sg4', 'off'), ('binary_sensor.t_auto', 'off')):
                h_.setze(q, w)
            h_.ab = {'number.v_w': ('select.v_art', 'laden', 0)}
            return h_, run_, zu_
        h, run, zu = lokal_an()
        run({'ladeleistung_w': 3000})
        gut = stoert(h, lambda e_, dn: e_ == 'number.v_w')
        run({'entladen_max_w': 0}, 60)
        gut()
        run({'entladen_max_w': 0}, 60)
        e, L = run({'entladen_max_w': 0}, 60)
        chk('SPAET_V1: zwei Oeffner, einer steht schon immer -- nach einem Fehlschlag geht es weiter (%s)' % e['status'], str(e['status']).startswith('OK') and h.z['select.v_art']['state'] == 'solar')
        h, run, zu = lokal_an()
        run({'ladeleistung_w': 3000})
        h.z['select.v_art']['state'] = 'idle'
        e, L = run({'ladeleistung_w': 3000}, 60)
        chk('SPAET_V1: verstellt der Mensch die Betriebsart, ist es Handvorrang und kein Fehler (%s %s)' % (e['status'], L), 'Hand' in str(e['status']) and L == [])
        h, run, zu = neu_({'halten': [{'entity': 'number.n_b', 'wert': 0}]})
        h.setze('number.n_b', 4000, **W_AT)
        gut = stoert(h, lambda e_, dn: True)
        run({'entladen_max_w': 0})
        gut()
        h.z['number.n_b']['state'] = '2500'
        e, L = run({}, 60)
        chk('Grundwert: nie gesendet, der Mensch stellt gleich danach -- sein Wert bleibt (%s)' % L, L == [] and float(h.z['number.n_b']['state']) == 2500)
        h, run, zu = sofar()
        run({'entladen_max_w': 0})
        gut = stoert(h, lambda e_, dn: dn == 'press')
        run({}, 60)
        gut()
        for x_ in GK.values():
            for s_ in x_:
                if s_['entity'] == 'button.k_neu':
                    s_['entity'] = 'button.k_anders'
        h.setze('button.k_anders', 'unknown')
        h.z.pop('button.k_neu')
        e, L = run({}, 60)
        chk('KNOPF_V1: ein offener Druck auf einen Knopf ohne Griff ist vergessen (%s %s)' % (e['status'], zu().get('g_knopf')), str(e['status']).startswith('OK') and not zu().get('g_knopf'))
        h, run, zu = homevolt(0)
        run({'entladen_max_w': 0})
        gut = stoert(h, lambda e_, dn: True)
        os.rename(os.path.join(run.ordner, rahmen.MARKER), os.path.join(run.ordner, 'weg'))
        run({'entladen_max_w': 0}, 60)
        e, L = run({'entladen_max_w': 0}, 400)
        chk('Rueckzug, der ganz scheitert, ist ein FEHLER (%s)' % e['status'], str(e['status']).startswith('FEHLER') and 'HTTP 500' in e['status'])
        gut()
        # ERNEUERN_V1
        h, run, zu = neu_({'netzladen': [{'entity': 'number.e_l', 'wert': '$w', 'einheit': 'W'}, {'entity': 'select.e_cmd', 'wert': 'laden', 'erneuern_s': 900}]})
        h.setze('number.e_l', 0, **W_AT)
        h.setze('select.e_cmd', 'selbst', options=['selbst', 'laden'])
        for q, w in (('sensor.t_soc', 50), ('switch.t_sg4', 'off'), ('binary_sensor.t_auto', 'off')):
            h.setze(q, w)
        LL = [run({'ladeleistung_w': 3000}, 60 if i else 0) for i in range(32)]
        st_, LL = LL[0][0]['status'], [x[1] for x in LL]
        chk('ERNEUERN_V1: der Befehl wird alle 15 min neu gesendet, die Zahl nicht (%s %s)' % (st_, [(i, x) for i, x in enumerate(LL) if x]), [i for i, x in enumerate(LL) if x] == [0, 15, 30] and LL[15] == LL[30] == [('e_cmd', 'laden')])
        gut = stoert(h, lambda e_, dn: e_ == 'select.e_cmd')
        for _i in range(16):
            e, L = run({'ladeleistung_w': 3000}, 60)
        chk('ERNEUERN_V1: scheitert es, steht FEHLER da (%s)' % e['status'], str(e['status']).startswith('FEHLER'))
        gut()
        e, L = run({'ladeleistung_w': 3000}, 60)
        chk('ERNEUERN_V1: und der naechste Lauf holt es nach (%s)' % L, L == [('e_cmd', 'laden')])
        e, L = run({}, 60)
        chk('ERNEUERN_V1: danach zurueck auf den Grundwert (%s)' % L, sorted(L) == [('e_cmd', 'selbst'), ('e_l', 0)])
        e, L = run({}, 1800)
        chk('ERNEUERN_V1: ohne Auftrag wird nichts erneuert (%s)' % L, L == [])
    finally:
        tg.motor_scharf_grund, tg.motor_sofort = tg_alt
        os.environ.pop(rahmen.MOTOR_ORDNER_ENV, None)
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


def mutanten():
    """jede Mutante muss mindestens einen Selbsttest-Fall kippen"""
    import subprocess
    quelle = open(os.path.abspath(__file__)).read()
    M = [('GERAET_ANGESAGT_V1 die Griffe gehen gleich hinaus', "            self._diff = [d_ for d_ in self._diff if d_[0] in weiter or (d_[0] not in self._reihe and not self._wechsel)]\n", ""),
         ('GERAET_ANGESAGT_V1 auch die Ruecknahme wartet', "            self._diff = [d_ for d_ in self._diff if d_[0] in weiter or (d_[0] not in self._reihe and not self._wechsel)]\n            return bool(self._diff) or bool(self._knopf(self._z))", "            return False"),
         ('WERT_ANGESAGT_V1 beim Wechsel geht die Ruecknahme schon hinaus', "(d_[0] not in self._reihe and not self._wechsel)]", "(d_[0] not in self._reihe)]"),
         ('WERT_ANGESAGT_V1 der andere Wert wird nicht angesagt', "(e not in H or e in self._wechsel)", "(e not in H)"),
         ('GERAET_ANGESAGT_V1 der Grundwert fehlt im Bericht', "                erg['basis'].setdefault(e_, b_)", "                pass"),
         ('Eigener Bericht aus', 'EIGEN_KANAL = True   #', 'EIGEN_KANAL = False   #'),
         ('Eigener Bericht: ohne den gestellten Wert', "'geschrieben': dict((e, [v]) for e, v in E.items())})", "})"),
         ('Abrunden -> Aufrunden', 'x = math.floor(x / st + 1e-9) * st', 'x = math.ceil(x / st - 1e-9) * st'),
         ('Kappen statt Ablehnen', "        return None, '%s: %s %s ueber dem Maximum %s' % (eid, x, u, hi)", '        x = hi'),
         ('Reihenfolge zurueck nicht umgekehrt', 'for e in reversed(entities(self.G)) if e in ziel', 'for e in entities(self.G) if e in ziel'),
         ('Hand vergisst nicht', '                    M.pop(e, None)   # der Wert des Menschen gilt', '                    pass   # der Wert des Menschen gilt'),
         ('Herzschlag aus', '                        self._abgelaufen.append(e)\n            self._ablage_sync()', '                        pass\n            self._ablage_sync()'),
         ('Ablage ohne geschrieben', "                        if isinstance(gs, list) and gs and not any(self._angekommen(e, ist_wert(self._werte, e), x) for x in gs):", "                        if False:"),
         ('Not-Rueckzug aus', '                if bis is None or bis < t:\n                    self._abgelaufen.append(e)', '                if False:\n                    self._abgelaufen.append(e)'),
         ('Schutz WP aus', "(True, an_text) if st == 'on' else", "(False, an_text) if st == 'on' else"),
         ('Netzgrenze ohne Gedaechtnis', 'merk, t)[name]', '{}, t)[name]'),
         ('Netzgrenze nicht gereicht', '    dev.max_kw, dev.faktoren = anschluss_holen(anlage_mod)', '    dev.max_kw, dev.faktoren = None, {}'),
         ('Grundwert nicht gemerkt', "                m['basis'] = vor   # der Grundwert", "                m['basis'] = ziel   # der Grundwert"),
         ('Konflikt erlaubt', "            if eid in Z and not _gleich(Z[eid], v):", "            if False:"),
         ('Waechter ohne akku', "        if d.get('akku') != WAECHTER_AKKU:", "        if False:"),
         ('Waechter alt', "        if not -60 <= a <= WAECHTER_FRISCH_S:", "        if not -60 <= a:"),
         ('KNOPF_V1 nie gedrueckt', "                a = self.ha.dienst(dom, 'press', {'entity_id': e})", "                a = ''"),
         ('KNOPF_V1 erst nach der Betriebsart', "            if K and domain_art(eid) != 'zahl' and not zurueck:", "            if False:"),
         ('KNOPF_V1 offener Druck vergessen', "            return bool(self._diff) or bool(self._knopf(zustand))", "            return bool(self._diff)"),
         ('DRUCK_LESEN_V1 Fehler heisst immer gescheitert', "if DRUCK_LESEN else 0.0", "if False else 0.0"),
         ('DRUCK_LESEN_V1 Fehler gilt ungelesen als angekommen', "                    if rest > 0:\n", "                    if False:\n"),
         ('DRUCK_LESEN_V1 falscher Wert gilt als angekommen', "                    if not falsch:   #", "                    if True:   #"),
         ('DRUCK_LESEN_V1 Druck ohne die Zahl', "                        self._senden(x, z, gesendet)\n", "                        pass\n"),
         ('DRUCK_LESEN_V1 auch ein 400 gilt', ">= 500 and nachlesen_s", ">= 400 and nachlesen_s"),
         ('DRUCK_LESEN_V1 Rueckfall der Zahl als Hand', "if any(e in d['soll'] for d in self._druck(zustand).values()) or", "if"),
         ('DRUCK_LESEN_V1 Stick weg beim Nachlesen gilt als Hand', " or self._druck_doch_nicht(zustand, e, ist, t):", ":"),
         ('DRUCK_LESEN_V1 jeder Sprung heisst kam nicht an', "vor is not None and _gleich(ist, vor) and", "vor is not None and"),
         ('DRUCK_LESEN_V1 der Mensch kommt nie zu Wort', " and q['n'] < 2:", ":"),
         ('DRUCK_LESEN_V1 neuer Wert ohne neuen Druck', "                self._druck(zustand).pop(x, None)", "                pass"),
         ('GERAET_RUECKFALL_V1 Laufzeit nie erneuert', "t - q['zuletzt'] >= _zahl(s['erneuern_s'])", "False"),
         ('GERAET_RUECKFALL_V1 jede Minute erneuert', "t - q['zuletzt'] >= _zahl(s['erneuern_s'])", "True"),
         ('GERAET_RUECKFALL_V1 Rueckfall gilt als Hand', "and self._selbst_zurueck(zustand, e, t):", "and False:"),
         ('GERAET_RUECKFALL_V1 die Hand gilt als Rueckfall', "(_zahl(q.get('zuletzt')) is None or t >= q['zuletzt'] + (_zahl(q.get('ablauf_s')) or 0))", "True"),
         ('GERAET_RUECKFALL_V1 Fehler verschluckt', "                F.append(rahmen.fehler_text(x, 120))\n\n        def _druck_doch", "                pass\n\n        def _druck_doch"),
         ('GERAET_RUECKFALL_V1 laedt ohne Laufzeit immer weiter', "                                zustand['g_spaet'] = {'sperre_bis': self.uhr() + ABLAUF_SPERRE_S,", "                                zustand['g_x'] = {'sperre_bis': self.uhr() + ABLAUF_SPERRE_S,"),
         ('GERAET_RUECKFALL_V1 zu kurz auf die Laufzeit gewartet', "ABLAUF_VERSUCH_S = 17.0", "ABLAUF_VERSUCH_S = 8.0"),
         ('GERAET_RUECKFALL_V1 ein Versuch nach dem Umschalten reicht', "                        if self.mono() - t0 >= ABLAUF_VERSUCH_S:", "                        if True:"),
         ('KNOPF_V1 Griff nur aus Knopf', "        if ok and all(ist_knopf(s['entity']) for s in ok):", "        if False:"),
         ('SPAET_V1 aus', "SPAET = True   #", "SPAET = False   #"),
         ('SPAET_V1 Reihenfolge der Setzungen egal', "            out += [x for x in ks[:ks.index(k)] if", "            out += [x for x in ks if x != k and"),
         ('LADEGRENZE_RUHIG_V1 aus', "LADEGRENZE_RUHIG = True   #", "LADEGRENZE_RUHIG = False   #"),
         ('LADEGRENZE_RUHIG_V1 null wartet', "or alt is None or neu == 0:", "or alt is None:"),
         ('LADEGRENZE_RUHIG_V1 frei vergisst nicht', "                zustand.pop('g_lade_w')   # frei", "                zustand['g_lade_w'] = alt   # frei"),
         ('LADEGRENZE_RUHIG_V1 rauf wie runter', "RUHIG_RAUF if neu > alt else RUHIG_RUNTER", "RUHIG_RUNTER"),
         ('LADEGRENZE_HALT_V1 haelt auch, was nicht unser Wert ist', "if _zahl(zustand.get('g_lade_w')) is not None and not self._grenze_unsere(zustand):", "if False:"),
         ('LADEGRENZE_HALT_V1 nach der Hand kommt die Sperre wieder', "gilt -- der Grundwert entsteht neu beim naechsten eigenen Griff\n                    self._grenze_weg(zustand, e)\n", "gilt -- der Grundwert entsteht neu beim naechsten eigenen Griff\n"),
         ('LADEGRENZE_HALT_V1 gleich dem Grundwert haelt sie nicht', "            return not f and bool(Z) and all(self._steht(M, e, ist_wert(self._werte, e), v) for e, v in Z.items())\n\n        def _ruhig", "            return False\n\n        def _ruhig"),
         ('LADEGRENZE_HALT_V1 haelt auch am Ladeziel', "steht = not (voll and w == 0) and grenze", "steht = grenze"),
         ('LADEGRENZE_HALT_V1 eine unlesbare Grenze verdeckt', "if (neu is None and zusatz.get('laden_max_w') is not None) or", "if"),
         ('LADEGRENZE_HALT_V1 der Kanal meldet sie nach dem Schutz weiter', "                ruhig = None\n", "                pass\n"),
         ('LADEGRENZE_HALT_V1 aus', "\nRUHIG_HALT_S = 1800.0", "\nRUHIG_HALT_S = 0.0"),
         ('LADEGRENZE_HALT_V1 zu kurz', "\nRUHIG_HALT_S = 1800.0", "\nRUHIG_HALT_S = 1500.0"),
         ('LADEGRENZE_HALT_V1 zurueckgestellte Uhr haelt ewig', "um is not None and 0 <= jetzt - um <", "um is not None and jetzt - um <"),
         ('LADEGRENZE_HALT_V1 gilt auch neben Netzladen', "                zustand.pop('g_lade_w', None)   # neben Netzladen gilt keine Ruhe, und danach gilt die naechste Grenze sofort\n                zustand.pop('g_lade_um', None)", "                pass"),
         ('LADEGRENZE_HALT_V1 der Widerspruch legt den Akku still', "if f and ruhig and ruhig.get('laden_steht'):", "if False:"),
         ('LADEGRENZE_HALT_V1 ohne Absicht bleibt sie stehen', "            if not Z and (schutz or nein or", "            if False and (schutz or nein or"),
         ('SPAET_V1 ohne Sperre', "            schutz = schutz or self._spaet_sperre(zustand, Z)", "            pass"),
         ('SPAET_V1 Sperre faellt mit dem Zurueckstellen', "                if (_zahl(P.get('sperre_bis')) or 0) <= self.uhr():", "                if True:"),
         ('SPAET_V1 Ruecknahme nicht in Schreibfolge', "            return sorted(L, key=lambda e: -(((M.get(e) or {}).get('nr')) or 0))", "            return sorted(L, key=lambda e: (((M.get(e) or {}).get('nr')) or 0))"),
         ('SPAET_V1 Grundwert erfunden', "            if 'basis' not in m and vor is not None:", "            if 'basis' not in m:"),
         ('WIRKUNG_V1 aus', "WIRKUNG = True   #", "WIRKUNG = False   #"),
         ('WIRKUNG_V1 sofort', "min(t - P['seit'], t - P['nicht_seit']) >= WIRKUNG_NACH_S:", "True:"),
         ('WIRKUNG_V1 Alter egal', "        if jetzt - st > WIRKUNG_ALT_S:", "        if False:"),
         ('WIRKUNG_V1 Richtung egal', "        w *= (faktoren or {}).get(rolle) or 1", "        w = abs(w)"),
         ('WIRKUNG_V1 eine fehlende Richtung beendet', "            offen = 'Leistung des Akkus nicht gemessen'\n            continue", "            return None, 'x'"),
         ('Grundwert geht mit der kurz fehlenden Zahl verloren', "                if O and all(_gleich(", "                if False and all(_gleich("),
         ('SPAET_V1 ein Oeffner genuegt', "                if O and all(_gleich(", "                if O and any(_gleich("),
         ('nie gesendet, Hand gleich danach ueberschrieben', "                if g is None and 'basis' in m and not m.get('raus') and", "                if False and"),
         ('KNOPF_V1 Knopf ohne Griff bleibt offen', "                zustand['g_knopf'].pop(e, None)", "                pass"),
         ('Rueckzug scheitert still', "            self._rueck_fehler = '; '.join(F)[:160] or None", "            self._rueck_fehler = None"),
         ('WEICH_V1 aus', "            we = s.get('weich') is True", "            we = False"),
         ('ZURUECK_EINZELN_V1 Knopf zuerst', "and not zurueck:   # KNOPF_V1", "and True:   # KNOPF_V1"),
         ('ZURUECK_EINZELN_V1 beim ersten Fehler Schluss', "                    F.append('%s: %s' % (eid, rahmen.fehler_text(x, 80)))\n", "                    raise\n"),
         ('KNOPF_V1 offener Druck fehlt im Kanal', " | set(z.get('g_knopf') if isinstance(z.get('g_knopf'), dict) else {}))", ")"),
         ('KNOPF_V1 Beenden ohne offenen Druck', "            return r + [(x, KNOPF_WERT, None) for x in", "            return r + [(x, KNOPF_WERT, None) for x in () and"),
         ('AKKU_NEIN_V1 aus', "            if f and self._unsere_nicht_normal(", "            if False and self._unsere_nicht_normal("),
         ('SPAET_V1 alter Fehlversuch zaehlt weiter', "and P.pop('seit', None) is not None and", "and False and"),
         ('nie angekommener Grundwert bleibt', "                if g is None and 'basis' in m and _gleich(", "                if False and _gleich("),
         ('WAECHTER_WEG_V1 vergisst nach der Handpause', "            elif zl_ or not M:", "            elif True:"),
         ('WAECHTER_WEG_V1 aus', ' and not ohne_w:', ':'),
         ('NETZ_VORHER_V1 erst mit der Antwort', "                zustand['netz_lud'], zustand['zuletzt'] = True, None", "                pass"),
         ('NETZ_VORHER_V1 die alte Zeile loescht den Merker', "                zustand['netz_lud'], zustand['zuletzt'] = True, None", "                zustand['netz_lud'] = True"),
         ('FEHLT_FREI_V1 aus', "    dev.fehlt_normal = True ", "    dev.fehlt_normal = False "),
         ('WAECHTER_WEG_V1 sperrt auch halten', "                self._abgelaufen = []   # nur der Waechter", "                pass   # nur der Waechter"),
         ('BEENDEN_BESTAETIGT_V1 Merker faellt sofort', "                        if _gleich(ist_wert(self._werte, eid), ziel):\n                            M.pop(eid, None)", "                        M.pop(eid, None)"),
         ('ERNEUERN_V1 aus', "            neu += [e for e in self._reihe if e in self._erneuern]", "            pass"),
         ('ERNEUERN_V1 jede Minute', ">= _zahl(s['erneuern_s']))", ">= 0)"),
         ('Netzladen ohne Waechter', "                f = None if ok_w else 'Netzladen nur mit dem Waechter in Home Assistant: %s' % gw", "                f = None")]
    gekippt = 0
    M = [('Kontrolle (unveraendert, darf nicht kippen)', "FASSUNG = 'AKKU_HA_V1'", "FASSUNG = 'AKKU_HA_V1'")] + M
    kopf, rumpf = quelle.split('\ndef mutanten():', 1)   # die Stellen nur im Code vor den Mutanten suchen
    for n, a, b in M:
        if kopf.count(a) != 1:
            print('  FEHL Mutante %s: Stelle nicht eindeutig (%d)' % (n, kopf.count(a)))
            continue
        d = tempfile.mkdtemp(prefix='akku_mut_')
        os.makedirs(os.path.join(d, 'basis'))
        for f in os.listdir(os.path.dirname(os.path.abspath(__file__))):
            if f.endswith('.py') and f != 'akku_ha.py':
                os.symlink(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), os.path.join(d, 'basis', f))
        open(os.path.join(d, 'basis', 'akku_ha.py'), 'w').write(kopf.replace(a, b) + '\ndef mutanten():' + rumpf)
        r = subprocess.run([sys.executable, '-B', os.path.join(d, 'basis', 'akku_ha.py'), '--selbsttest'], capture_output=True, text=True, timeout=300)
        kipp = r.returncode != 0
        if a == b:   # die Kontrolle: die unveraenderte Kopie muss bestehen, sonst beweist kein Kippen etwas
            print('  %s %s' % ('FEHL' if kipp else 'ok  ', n))
            kontrolle = not kipp
            continue
        gekippt += kipp
        print('  %s Mutante %s' % ('ok  ' if kipp else 'FEHL', n))
    print('%s MUTANTEN: %d/%d gekippt, Kontrolle %s' % (FASSUNG, gekippt, len(M) - 1, 'besteht' if kontrolle else 'KIPPT'))
    return 0 if gekippt == len(M) - 1 and kontrolle else 1


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(selbsttest())
    if '--mutanten' in sys.argv:
        sys.exit(mutanten())
    print(__doc__)
    sys.exit(2)
