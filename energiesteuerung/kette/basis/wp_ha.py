# -*- coding: ascii -*-
"""basis.wp_ha -- WP_HA_V1 (21.12.2026, Paket 29, Bauform doku claude/BAU_2026-12-71_WP_HERSTELLER.md): die Waermepumpe eines fremden Standorts
ueber die Entities ihrer Hersteller-Integration in Home Assistant (ViCare, HeishaMon, MELCloud, Luxtronik, Stiebel ISG, EMS-ESP, myUplink, Modbus
...) -- Steller ha_profil am Stellweg sg_ready, ohne SG-Ready-Kontakt.

Ein Geraet (anlage.json dinge[].geraet, Fassung GERAET_V1) mit schalten.art 'wp' und stellweg 'sg_ready'. Der Geraete-Treiber
(basis/treiber_geraet.py --alle, WP_WEICHE_V1) fuehrt es wie jedes Geraet mit Steller ha_profil (App, Schreibtor, Schutz ohne App). Die Mechanik
der Werte (Grundwert je Entity, Hand, Herzschlag, Ablage, Nachsorge, Rueckzug) ist die der Griffe des Hausakkus (basis/akku_ha.py AKKU_HA_V1,
Klasse AkkuTeil) -- hier stehen nur die Woerter der Waermepumpe und ihr Schutz. Die Ablage heisst wie dort akku_basis.json (Schreibtor und
Integration lesen dieselbe Form).

Griffe (schalten.griffe {griff: [setzung]}):
  anheben   Wort frei (Pflicht)       die Waermepumpe heizt mehr: Heizkurve verschieben, Soll anheben, Betriebsart Komfort, Anforderung an ...
  leistung  Wort frei (optional)      WP_LEISTUNG_V1: eine Zahl, die der Waermepumpe ihre elektrische Leistung vorgibt (Setzung {entity, wert '$w', einheit W|kW|%,
                                      bei % nenn_w), dazu anheben. Zusaetze der Zeile: leistung_w (Plan), leistung_min_w, leistung_max_w. Im Lauf ohne netz_erlaubt
                                      folgt sie der Sonne (leistung_ziel): bei Netzbezug sofort herunter, bei Einspeisung hoechstens alle LEISTUNG_HOCH_S herauf;
                                      der Netz-Stopp wartet, solange sie noch herunter kann. Mit netz_erlaubt oder ohne die Zusaetze gilt der Grundwert.
  sperren   Wort gesperrt (optional)  die Waermepumpe heizt nicht: Betriebsart Standby/Aus, Anforderung aus; ohne Griff gilt gesperrt wie normal
Eine Setzung: {entity, wert} (fester Wert: Zahl an number/input_number/climate/water_heater, Option an select/input_select, on|off an
switch/input_boolean, GRIFF_MODUS_V1: ein Text an climate/water_heater ist ihre Betriebsart, z. B. 'off') oder {entity, plus: K} (nur an einer Zahl: Grundwert + K, abgerundet auf den Schritt der Entity; ragt
das ueber ihr min/max, gilt der letzte Schritt davor (WP_GRENZE_V1), steht sie schon dort: abgelehnt; ein fester wert ausserhalb: abgelehnt). climate und water_heater stellen die Soll-Temperatur (Attribut temperature, Dienst set_temperature).
Woerter des Stellwegs sg_ready (wie TREIBER_HA_V3 SgReadyGeraet, fuer den Kontakt gebaut):
  frei      -> anheben. Zusaetze: netz_erlaubt (True = kein Netz-Stopp), schwelle_w (Start nur bei gemessener Einspeisung >= schwelle_w; ohne
               nur ohne Netzbezug ueber STOPP_NETZ_W), gilt_bis (danach normal, kein neuer Start), anhebung (Auskunft), stopp_akku_zuerst (nur
               False passt). Auskunft: startschranke_c, akku_untergrenze_pct.
  gesperrt  -> sperren (ohne Griff: Grundwerte).  normal -> Grundwerte (die Waermepumpe regelt selbst).
Schutz (Katalog stellwege.sg_ready.schutz), nur in die harmlose Richtung:
  stopp_bei_netzbezug  angehoben, Wort frei ohne netz_erlaubt, Netzbezug (Rolle netz.w, > 0 Bezug) ueber STOPP_NETZ_W seit STOPP_NETZ_DAUER_S,
                       oder Netzwert unlesbar/aelter als NETZ_MAX_ALTER_S -> Grundwerte. Ein Start wartet ebenso (ABGELEHNT 'Start wartet').
  mindestlauf          ein angehobener Lauf haelt min_lauf_min (das Laengere aus schutz.min_lauf_min und der Angabe zum Haus, LAUF_ANGABE_V1, sonst MIN_LAUF_MIN_VORGABE; ohne frische Absicht hoechstens
                       MIN_LAUF_OHNE_ABSICHT_MIN): gesperrt/normal davor -> ABGELEHNT mit Uhrzeit, ausser der Netz-Stopp ist faellig.
  totmann_schalter     gilt_bis vorbei -> Grundwerte (nach dem Mindestlauf); der Herzschlag je Wert (schutz.ablauf_s, Vorgabe 900 s) wie am Akku.
Waechter (WP_WAECHTER_V1): Integrations-Werte laufen nie von selbst ab -- anheben und sperren nur, solange <ordner>/waechter.json frisch ist und
  wp WP_SCHUTZ_V1 traegt (die Integration stellt ohne App jede eigene Entity auf ihren Grundwert, GESICHT WP_SCHUTZ_V1); sonst ABGELEHNT.
NETZ_NIE_V1 (24.12.2026, HAUSREGELN Luecke 3): wo der Plan die Waermepumpe sperrt, wenn er sie nicht freigibt (Puffer da, Ziel netz_fuer_wp nicht grundbedarf), genuegen die
  Grundwerte nach dem Netz-Stopp nicht: sie regelte selbst und naehme den Strom weiter aus dem Netz. Dort folgt auf den Netz-Stopp sperren -- frueher als min_lauf_min nach dem
  Start stehen so lange die Grundwerte (der Verdichter laeuft zu Ende) -- und nach der Sperre startet sie erst wieder nach der Mindestpause (schutz.pause_min oder Angabe, MIN_PAUSE_MIN_VORGABE). Ebenso
  sperrt sie, waehrend ein Start auf Sonne wartet (sonst stuende dort der Grundwert, wenn vorher nichts gesperrt war). netz_erlaubt oder ohne Griff sperren: wie bisher.
Der Mensch: schaltet er die gesperrte Waermepumpe ein oder stellt sie waermer, bleibt es HAND_EIN_MIN dabei (HAND_EIN_V1), jeder andere Griff gilt hand_min. Steht danach wieder da, was
  die App gestellt hatte, ist es wieder ihres (EIGEN_MERK_V1, akku_ha.py). Ein Schalter, der ihr den Strom nimmt, sperrt sie bei Frost nicht (FROST_STROM_V1).
Ausfall: geht die App, stellt Home Assistant die Grundwerte zurueck. Geht der ganze Rechner, stellt niemand etwas: eine gesperrte Waermepumpe bleibt gesperrt, bis er wieder laeuft
  oder jemand sie am Geraet einschaltet; Einrichtung und Handbuch sagen das (RECHNER_AUS_V1).
fail-safe: der Grundzustand (Grundwerte) -- die Waermepumpe regelt selbst. Ein Standort mit Ziel netz_fuer_wp nie braucht den Griff sperren
  (anlage.pruefe), sonst ist das Ziel dort nicht durchsetzbar.
THERMOSTAT_V1 (STROMHEIZUNG_V1, 22.12.2026): dieselbe Mechanik fuer eine elektrische Heizung mit eigenem Thermostat (schalten.art 'thermostat', eine
  climate-Entity, Stellweg ding_<id>, mehrere je Haus): Wort vorladen -> Soll-Temperatur = Grundwert + waerme.plus_k, jedes andere Wort und keine
  Absicht -> Grundwert. Netzbezug ist erlaubt (kein Netz-Stopp). Steht das Thermostat auf off, stellt die App nichts; angehoben wird nur, wenn es heizt.
  Der Not-Aus gilt (Grundwert). Waechterpflicht wie oben.
Schalter WP_HA (Rueckweg: sed -i 's/^WP_HA = True/WP_HA = False/' basis/wp_ha.py -> ein Geraet mit art wp endet mit FEHLER, stellt nichts).
Aufruf: python3 -B ~/basis/wp_ha.py --selbsttest | --mutanten     (ohne Netz, nur Temp-Ordner)
"""
import datetime as dt
import json
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from basis import treiber as rahmen   # noqa: E402
from basis import akku_ha as ak   # noqa: E402

FASSUNG = 'WP_HA_V1'
WP_HA = True
ART = 'wp'
STELLWEG = 'sg_ready'
GRIFFE = ('anheben', 'sperren', 'leistung')
WOERTER = ('frei', 'gesperrt', 'normal')
AUS = ('gesperrt', 'normal')
ART_T = 'thermostat'   # THERMOSTAT_V1
WOERTER_T = ('frei', 'gern', 'aus', 'normal', 'vorladen', 'absenken')   # nur vorladen hebt an; absenken (URLAUB_ALLE_V1, Zusatz wert): im Urlaub hoechstens so warm
HEIZT_T = ('heat', 'auto', 'heat_cool')   # Betriebsarten, in denen eine hoehere Soll-Temperatur mehr heizt
ZUSAETZE = ['schwelle_w', 'netz_erlaubt', 'stopp_akku_zuerst', 'gilt_bis', 'anhebung', 'leistung_w', 'leistung_min_w', 'leistung_max_w', 'leistung_akku_w']
AUSKUNFT = ['startschranke_c', 'akku_untergrenze_pct']
AM_GERAET_AUS = 'steht auf aus, das war nicht die App -- die App schaltet nicht wieder ein'   # GERAET_AUS_V1 (Klartext: basis/geraet_satz.py)
SCHUTZ = ('stopp_bei_netzbezug', 'mindestlauf', 'totmann_schalter')
DOMAINS = dict(ak.DOMAINS, climate='zahl', water_heater='zahl')   # GRIFF_SOLL_V1: Soll-Temperatur als Zahl
STOPP_NETZ_W = 100.0          # wie TREIBER_HA_V3
STOPP_NETZ_DAUER_S = 120.0
NETZ_MAX_ALTER_S = 600.0
NETZ_STEHT_S = 3600.0   # FUEHLER_REGT_V1 (01.01.2027, frischer Blick 3): am Hausanschluss aendert sich immer etwas. Steht der Wert so lange, haengt der Zaehler, auch wenn er weiter gemeldet wird. Rueckweg: 1e9, auch in basis/treiber_ha.py
MIN_LAUF_MIN_VORGABE = 30.0
MIN_LAUF_OHNE_ABSICHT_MIN = 30.0
ABLAUF_S_VORGABE = 900.0
HAND_PAUSE_S_VORGABE = 900.0
WAECHTER_PFLICHT = True   # WP_WAECHTER_V1. Rueckweg: sed -i 's/^WAECHTER_PFLICHT = True/WAECHTER_PFLICHT = False/' basis/wp_ha.py -- nie ohne Grund
WAECHTER_WP = 'WP_SCHUTZ_V1'
WAECHTER_MODUS = 'MODUS_SCHUTZ_V1'   # GRIFF_MODUS_V1: waechter.json modus
ANGEHOBEN_GENAU = True   # ANGEHOBEN_GENAU_V1 (Zweitpruefer 20.12.): angehoben nur mit dem Wert von anheben. Rueckweg: sed -i 's/^ANGEHOBEN_GENAU = True/ANGEHOBEN_GENAU = False/' basis/wp_ha.py
ROLLEN = (('netz', 'netz.w'), ('eigen', 'wp.el_w'), ('entlade', 'akku.entlade_w'))
LEISTUNG = True   # WP_LEISTUNG_V1. Rueckweg: sed -i 's/^LEISTUNG = True/LEISTUNG = False/' basis/wp_ha.py -> die Leistung bleibt auf dem Grundwert
LEISTUNG_HOCH_S = 300.0       # so lange braucht ein Verdichter, bis er der neuen Vorgabe folgt. Gesetzt, nicht gemessen
LEISTUNG_WIRKT_S = 120.0      # so lange braucht eine kleinere Vorgabe, bis sie am Netzzaehler ankommt. Gesetzt, nicht gemessen
LEISTUNG_LUFT_W = 50.0        # so viel Einspeisung bleibt stehen
LEISTUNG_STUFE_W = 100.0      # kleinere Aenderungen lohnen kein Schreiben
LEISTUNG_RASTER_W = 300.0     # so weit darf der gemeldete Wert neben dem gesendeten liegen (Geraete runden) und gilt trotzdem als unserer
LEISTUNG_RASTER_ANTEIL = 0.15  # und hoechstens so viel ihrer groessten Leistung: bei einer kleinen Pumpe sind 300 W schon eine Hand
LEISTUNG_OHNE_ANGABE_W = 2060.0   # ohne Angabe ihrer Groesse und ohne eigenen Stromzaehler: die Referenz-Pumpe des Plans, nicht das Ende der Zahl
LEISTUNG_UNTERWEGS_S = 600.0  # so lange kann eine gesendete Zahl noch ankommen und gilt als unsere
LEISTUNG_NOCHMAL_S = 180.0    # solange wartet ein spaet meldendes Geraet, bevor dieselbe Zahl noch einmal gesendet wird
LEISTUNG_NETZ_MAX_S = 900.0   # so lange darf der Netz-Stopp hoechstens auf die kleinere Leistung warten
MIN_PAUSE_MIN_VORGABE = 30.0
LAUF_ANGABE = True   # LAUF_ANGABE_V1 (01.01.2027, frischer Blick 30): wie lange sie mindestens laeuft und danach aus bleibt, sagt das Haus (Kennwerte min_lauf_min, min_pause_min am Platz waermepumpe)
# oder das Geraet (schutz), es gilt das Laengere wie im Plan (vt_01 geraet_schutz); eine Pause von 0 im Geraet war nie eine Antwort, sie stand in der Vorlage. Vorher las der Treiber nur das
# Geraet und startete den Verdichter nach einer Wolke nach drei Minuten wieder. Rueckweg: sed -i 's/^LAUF_ANGABE = True/LAUF_ANGABE = False/' basis/wp_ha.py
HAND_EIN = True   # HAND_EIN_V1 (01.01.2027, frischer Blick 28): schaltet jemand die gesperrte Waermepumpe ein, bleibt es HAND_EIN_MIN dabei (im Geraet schutz.hand_ein_min). Vorher sperrte
# die App sie nach einer Viertelstunde wieder, jedes Mal. Rueckweg: sed -i 's/^HAND_EIN = True/HAND_EIN = False/' basis/wp_ha.py
HAND_EIN_MIN = 240.0
HAND_EIN_N = 3   # so oft am Tag; danach gilt wieder die kurze Pause: schaltet ein anderes Programm sie jedes Mal ein, liefe sie sonst fast den ganzen Tag mit Netzstrom
FROST_STROM = True   # FROST_STROM_V1 (01.01.2027, frischer Blick 29): ein Schalter, der ihr den Strom nimmt (Geraet schutz.strom_weg, die Einrichtung fragt danach), sperrt sie bei Frost nicht:
# ohne Strom arbeitet auch ihr eigener Frostschutz nicht. Dann gelten die Grundwerte, sie regelt selbst. Rueckweg: sed -i 's/^FROST_STROM = True/FROST_STROM = False/' basis/wp_ha.py
FROST_AB_C, FROST_BIS_C = 3.0, 5.0   # ab hier nicht mehr, wieder ab da (sonst schaltete sie an der Grenze hin und her)
AUSSEN_MAX_ALTER_S = 3 * 3600.0
WETTER_MAX_ALTER_S = 72 * 3600.0
NETZ_NIE = True   # NETZ_NIE_V1. Rueckweg: sed -i 's/^NETZ_NIE = True/NETZ_NIE = False/' basis/wp_ha.py -> nach dem Netz-Stopp gelten wieder die Grundwerte
NETZ_QUELLE = 'Netz-Stopp'
LAST_QUELLE = 'Hausanschluss'   # ANSCHLUSS_LAST_V1
EIGEN_HOECHSTENS_W = 4000.0   # mehr rechnet die App einer Waermepumpe ohne Angabe und ohne Zaehler nicht als eigenen Verbrauch an
LAST_VERSUCH_S = 7200.0   # so lange haelt die Grenze am Hausanschluss sie hoechstens am Stueck: dann darf sie anlaufen, vielleicht zieht sie weniger als angegeben
START_GILT_S = 180.0   # so lange gilt ein beschlossener Start: Sperre loesen, ansagen, anheben im Minutentakt
AUFNAHME_W_VORGABE = 2000.0   # ANSCHLUSS_LAST_V1: ohne die Angabe Aufnahme im Lauf
TOL = 1e-6
WP_GRENZE = True   # WP_GRENZE_V1 (22.12.2026): plus geht hoechstens bis an die Grenze des Geraets. Rueckweg: sed -i 's/^WP_GRENZE = True/WP_GRENZE = False/' basis/wp_ha.py -> ragt es darueber, wird abgelehnt


_zahl, _state, _attr, _gleich = ak._zahl, ak._state, ak._attr, ak._gleich


def domain_art(eid):
    if ak.ist_modus(eid):   # GRIFF_MODUS_V1
        return ak.domain_art(eid)
    return DOMAINS.get(str(eid).split('.', 1)[0]) if isinstance(eid, str) and '.' in eid else None


def _grenzen(W, eid):
    """-> (min, max, step) der Zahl-Entity: number (min/max/step) bzw. climate/water_heater (min_temp/max_temp/target_temp_step, Schritt 0,5)"""
    if str(eid).split('.', 1)[0] in ak.SOLL_DOMAINS:
        return _zahl(_attr(W, eid, 'min_temp')), _zahl(_attr(W, eid, 'max_temp')), _zahl(_attr(W, eid, 'target_temp_step')) or 0.5
    return _zahl(_attr(W, eid, 'min')), _zahl(_attr(W, eid, 'max')), _zahl(_attr(W, eid, 'step')) or 1.0


# ---------------- rein: Griffe ----------------
def griffe(g):
    """-> (griffe {name: [setzung]}, fehler [text]) aus schalten.griffe; rein. anheben ist Pflicht. Eine Setzung: entity mit bekannter Domain und
    entweder wert (fest) oder plus (Zahl, nur an einer Zahl-Entity). Eine Entity darf in beiden Griffen stehen (anheben +3 K, sperren 5 Grad C)."""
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
        ok, ents = [], set()
        for s in L:
            if not isinstance(s, dict) or not isinstance(s.get('entity'), str):
                F.append('Griff %s: Setzung ohne entity' % n)
                continue
            k = ak.schluessel(s)   # GRIFF_MODUS_V1
            a = domain_art(k)
            w, p = s.get('wert'), s.get('plus')
            if a is None:
                F.append('Griff %s: %s -- Domain nicht stellbar' % (n, s['entity']))
            elif n == 'leistung' or w == '$w':   # WP_LEISTUNG_V1
                if n != 'leistung' or w != '$w' or a != 'zahl' or s['entity'].split('.', 1)[0] in ak.SOLL_DOMAINS or 'plus' in s or len(L) != 1:
                    F.append('Griff leistung: genau eine Zahl mit wert $w, und $w nur dort (%s)' % s['entity'])
                elif s.get('einheit') not in ('W', 'kW', '%') or (s['einheit'] == '%' and not (_zahl(s.get('nenn_w')) or 0) > 0):
                    F.append('Griff leistung: Einheit W, kW oder % (mit nenn_w)')
                else:
                    ok.append(dict(s))
                    ents.add(s['entity'])
            elif k in ents:
                F.append('Griff %s: %s zweimal' % (n, s['entity']))
            elif ('wert' in s) == ('plus' in s):
                F.append('Griff %s: %s braucht genau eins von wert oder plus' % (n, s['entity']))
            elif 'plus' in s and (a != 'zahl' or _zahl(p) is None or _zahl(p) == 0):
                F.append('Griff %s: plus nur an einer Zahl, als Zahl ungleich 0 (%s)' % (n, s['entity']))
            elif 'wert' in s and a == 'zahl' and _zahl(w) is None:
                F.append('Griff %s: %s braucht eine Zahl' % (n, s['entity']))
            elif 'wert' in s and a == 'schalter' and w not in ('on', 'off'):
                F.append('Griff %s: %s braucht on oder off' % (n, s['entity']))
            elif 'wert' in s and a == 'auswahl' and (not isinstance(w, str) or not w):
                F.append('Griff %s: %s braucht eine Option' % (n, s['entity']))
            else:
                ok.append(dict(s))
                ents.add(k)
        if ok and len(ok) == len(L):
            G[n] = ok
    if 'leistung' in G and G['leistung'][0]['entity'] in [s['entity'] for n in ('anheben', 'sperren') for s in G.get(n) or []]:
        F.append('Griff leistung: %s steht auch in einem anderen Griff' % G.pop('leistung')[0]['entity'])
    if 'anheben' not in G and not any(x.startswith('Griff anheben') for x in F):
        F.append('Griff anheben fehlt (Pflicht)')
    return G, F


def griffe_thermostat(g):
    """THERMOSTAT_V1: -> (griffe, fehler) wie griffe(): der eine Griff anheben aus schalten.entity und waerme.plus_k"""
    e, p = ((g or {}).get('schalten') or {}).get('entity'), _zahl(((g or {}).get('waerme') or {}).get('plus_k'))
    if not isinstance(e, str) or not e.startswith('climate.') or p is None or p <= 0:
        return {}, ['schalten.entity (climate.*) oder waerme.plus_k fehlt']
    return {'anheben': [{'entity': e, 'plus': p}]}, []


def strom_weg(g):
    """FROST_STROM_V1: die Schalter, die der Waermepumpe beim Sperren den Strom nehmen: schutz.strom_weg {Schalter: hat sie dann noch Strom? ja | nein | unklar} aus der
    Einrichtung -> Menge der Schalter ohne 'ja'; nie gefragt: leer"""
    x = ((g or {}).get('schutz') or {}).get('strom_weg')
    return set(e for e, a in x.items() if a != 'ja') if isinstance(x, dict) else set()


def kann(g):
    """die Faehigkeiten des Geraets (Namen der gueltigen Griffe, Reihenfolge GRIFFE)"""
    G = griffe(g)[0]
    return [n for n in GRIFFE if n in G]


def soll_werte(G, griff, W, basis):
    """-> (ziele {entity: wert}, reihe [entity], fehler|None) fuer einen Griff. Rein. basis {entity: Grundwert} (der Merker; fehlt er, gilt der
    Wert jetzt). plus: Grundwert + K, abgerundet auf den Schritt (zur Grundwert-Seite hin), WP_GRENZE_V1 (22.12.2026, Heizkurve
    -5 bis 5 auf -1: minus 5 lehnte die Sperre ganz ab): ueber min/max hinaus nur bis zum letzten Schritt davor; ohne Platz fuer einen Schritt abgelehnt."""
    if griff not in G:
        return {}, [], 'Faehigkeit %s fehlt am Geraet (kann: %s)' % (griff, ', '.join(x for x in GRIFFE if x in G) or 'nichts')
    Z, R = {}, []
    for s in G[griff]:
        eid = ak.schluessel(s)
        if 'plus' in s:
            b = _zahl((basis or {}).get(eid))
            b = ak.ist_wert(W, eid) if b is None else b
            if b is None:
                return {}, [], '%s: %s' % (eid, 'keine Soll-Temperatur in dieser Betriebsart (%s)' % str((W.get(eid) or {}).get('state'))[:20] if eid.split('.', 1)[0] in ak.SOLL_DOMAINS and (W.get(eid) or {}).get('state') not in ak.UNLESBAR else 'Grundwert unlesbar')
            lo, hi, st = _grenzen(W, eid)
            st = st if st > 0 else 1.0
            k = float(s['plus']) / st
            k = math.floor(k + 1e-9) if k > 0 else math.ceil(k - 1e-9)
            if k == 0:
                return {}, [], '%s: plus %s kleiner als der Schritt %s' % (eid, s['plus'], st)
            if WP_GRENZE and k > 0 and hi is not None and b + k * st > hi + TOL:
                k = math.floor((hi - b) / st + 1e-9)
                if k <= 0:
                    return {}, [], '%s: steht mit %s schon am Maximum %s' % (eid, b, hi)
            elif WP_GRENZE and k < 0 and lo is not None and b + k * st < lo - TOL:
                k = math.ceil((lo - b) / st - 1e-9)
                if k >= 0:
                    return {}, [], '%s: steht mit %s schon am Minimum %s' % (eid, b, lo)
            v = round(b + k * st, 6)
        elif domain_art(eid) == 'zahl':
            v = _zahl(s['wert'])
            lo, hi, _st = _grenzen(W, eid)
        else:
            v, lo, hi = s['wert'], None, None
        if lo is not None and v < lo - TOL:
            return {}, [], '%s: %s unter dem Minimum %s' % (eid, v, lo)
        if hi is not None and v > hi + TOL:
            return {}, [], '%s: %s ueber dem Maximum %s' % (eid, v, hi)
        if domain_art(eid) == 'auswahl':
            o = _attr(W, eid, ak.MODUS_DIENST[eid.split('.', 1)[0]][2] if ak.ist_modus(eid) else 'options')
            if isinstance(o, list) and v not in o:
                return {}, [], '%s: Option %s gibt es nicht (%s)' % (eid, v, ', '.join(str(x) for x in o)[:80])
        Z[eid] = v
        R.append(eid)
    return Z, R, None


def leistung_ziel(plan, lo, hi, netz, eigen, letzt, alter, entlade=0.0, akku=0.0):
    """WP_LEISTUNG_V1: die Leistung, die der Waermepumpe jetzt vorgegeben wird (W). Rein. plan, lo, hi aus der Zeile; netz W (> 0 Bezug, None unlesbar); eigen ihre
    gemessene Aufnahme (None: die letzte Vorgabe); letzt die letzte Vorgabe dieses Laufs (None: Start), alter ihre Dauer in s; entlade W aus dem Hausakku, akku W, die der Plan ihr aus dem Akku gibt."""
    if letzt is None:   # Start: der Plan, aber nicht mehr, als gerade da ist
        return min(hi, max(lo, plan if netz is None else min(plan, (eigen or 0.0) - netz + akku)))
    bleibt = min(hi, max(lo, letzt))
    if netz is None:
        return bleibt
    e = letzt if eigen is None else eigen   # gemessen: Aufnahme minus Bezug traegt die Sonne, auch solange sie einer kleineren Vorgabe noch nachlaeuft
    if netz > LEISTUNG_LUFT_W:
        z = max(lo, min(bleibt, e - netz))
        if eigen is None and alter < LEISTUNG_WIRKT_S:   # ohne ihren Zaehler erst sehen, was die letzte Vorgabe brachte: derselbe Bezug zaehlt nicht zweimal
            return bleibt
        return z if bleibt - z >= LEISTUNG_LUFT_W or z <= lo else bleibt
    if alter < LEISTUNG_HOCH_S:
        return bleibt
    z = min(hi, max(lo, e - netz - max(0.0, entlade - akku) - LEISTUNG_LUFT_W))   # was der Akku ueber den Plan hinaus gibt, ist keine Sonne
    return z if abs(z - letzt) >= LEISTUNG_STUFE_W else bleibt


def leistung_wert(s, w, W):
    """WP_LEISTUNG_V1: W -> der Wert der Entity (abgerundet auf ihren Schritt, in ihren Grenzen), None = ihre Einheit ist eine andere. Rein."""
    eid = s['entity']
    lo, hi, st = _grenzen(W, eid)
    st = st if st > 0 else 1.0
    u = _attr(W, eid, 'unit_of_measurement')
    if u and u != s['einheit']:
        return None
    x = {'W': w, 'kW': w / 1000.0, '%': w / float(s.get('nenn_w') or 1) * 100.0}[s['einheit']]
    x = round(math.floor(x / st + 1e-9) * st, 6)
    return lo if lo is not None and x < lo else hi if hi is not None and x > hi else x


def wp_waechter(ordner, jetzt, modus=False):
    """WP_WAECHTER_V1: -> (frisch, grund). <ordner>/waechter.json {fassung WAERME_WAECHTER_V1, stand, wp WP_SCHUTZ_V1} hoechstens
    ak.WAECHTER_FRISCH_S alt; nie ueber einen Verweis. Wirft nie."""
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
        if d.get('wp') != WAECHTER_WP:
            return False, 'die Integration schuetzt die Waermepumpe nicht (ohne %s)' % WAECHTER_WP
        if modus and d.get('modus') != WAECHTER_MODUS:   # GRIFF_MODUS_V1: die Integration muss auch eine Betriebsart zurueckstellen koennen
            return False, 'die Integration kann die Betriebsart nicht zurueckstellen (ohne %s) -- Integration aktualisieren' % WAECHTER_MODUS
        a = jetzt - dt.datetime.fromisoformat(d['stand']).timestamp()
        if not -60 <= a <= ak.WAECHTER_FRISCH_S:
            return False, 'der Waechter in Home Assistant meldet sich seit %.0f s nicht' % a
        return True, None
    except Exception as e:   # noqa: BLE001
        return False, 'waechter.json unlesbar (%s)' % type(e).__name__


def netz_w(W, eid, faktor, jetzt, steht_s=None):
    """-> (W mit > 0 Bezug, None) | (None, grund). Einheit nach unit_of_measurement (W, kW, MW; ohne: W), Alter aus last_reported/last_updated
    (toter Wert gilt nie als 0). steht_s: so lange darf der Wert derselbe sein (nur am Hausanschluss; ein Akku steht stundenlang auf 0). Rein."""
    if not eid:
        return None, 'Rolle netz.w hier nicht zugeordnet'
    z = (W or {}).get(eid)
    if not isinstance(z, dict):
        return None, 'Netzleistung %s fehlt in HA' % eid
    w = _zahl(z.get('state'))
    if w is None:
        return None, 'Netzleistung %s: %s' % (eid, str(z.get('state'))[:20])
    st = []
    for k in ('last_reported', 'last_updated'):
        try:
            st.append(rahmen.parse_iso(z.get(k)).timestamp())
        except Exception:
            pass
    if not st:
        return None, 'Netzleistung %s ohne Zeitstempel' % eid
    alter = jetzt - max(st)
    if alter > NETZ_MAX_ALTER_S:
        return None, 'Netzleistung %s seit %.0f s ohne Meldung (Grenze %.0f s)' % (eid, alter, NETZ_MAX_ALTER_S)
    if steht_s is not None and jetzt - st[-1] > steht_s:
        return None, 'Netzleistung %s seit %.0f s auf demselben Wert' % (eid, jetzt - st[-1])
    u = (z.get('attributes') or {}).get('unit_of_measurement') or 'W'
    if u != 'W':
        try:
            from basis import norm
            w = norm.umrechnen(w, u, 'W')
        except Exception:
            return None, 'Netzleistung %s: Einheit %s nicht in W umrechenbar' % (eid, u)
    return w * (faktor or 1), None


def draussen_c(W, eid, jetzt, datei=None):
    """FROST_STROM_V1: -> die Aussentemperatur, im Zweifel die kleinere aus Fuehler (Rolle aussen.kessel_c) und Vorhersage dieser Stunde (waermefelder_om.json), None ohne beides. Wirft nie."""
    x = []
    z = (W or {}).get(eid) if eid else None
    c = _zahl(z.get('state')) if isinstance(z, dict) else None
    if c is not None:
        try:
            um = max(rahmen.parse_iso(z[k]).timestamp() for k in ('last_reported', 'last_updated') if z.get(k))
            if jetzt - um <= AUSSEN_MAX_ALTER_S:
                if str((z.get('attributes') or {}).get('unit_of_measurement')).endswith('F'):
                    c = (c - 32.0) / 1.8
                x.append(c)
        except Exception:   # noqa: BLE001
            pass
    try:
        with open(datei or os.path.join(os.path.expanduser('~'), 'waermefelder_om.json'), encoding='utf-8') as f:
            d = json.load(f)
        if jetzt - rahmen.parse_iso(d['abruf']).timestamp() <= WETTER_MAX_ALTER_S:
            h = d['antwort']['hourly']
            s = dt.datetime.fromtimestamp(jetzt + float(d['antwort'].get('utc_offset_seconds') or 0), dt.timezone.utc).strftime('%Y-%m-%dT%H:00')
            x.append(float(h['temperature_2m'][h['time'].index(s)]))
    except Exception:   # noqa: BLE001
        pass
    return min(x) if x else None


def _hhmm(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone().strftime('%H:%M')


# ---------------- das Geraet ----------------
def angehalten_absicht(t, w):
    """WP_STEHT_V1: die Absicht einer angehaltenen Waermepumpe, eine Zeile je Viertel wie im Plan"""
    ab = t.replace(minute=t.minute - t.minute % 15, second=0, microsecond=0)
    return {'fassung': rahmen.ABSICHT_FASSUNG, 'stand': rahmen.iso(t), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {STELLWEG: {'platz': 'waermepumpe', 'status': 'OK', 'zeilen': [
        {'ab': rahmen.iso(ab), 'bis': rahmen.iso(ab + dt.timedelta(minutes=15)), 'wort': 'gesperrt', 'zusatz': {}, 'grund': {'text': w['grund']}}]}}}


def _teil_klasse():
    from basis import treiber_geraet as tg
    Basis = ak._teil_klasse() if not ak._KLASSE else ak._KLASSE[0]

    class WpHaTeil(Basis):
        """die Waermepumpe ueber Griffe (Rahmen-Schnittstelle basis.treiber); die Werte-Mechanik erbt sie vom Hausakku"""

        def _reset(self):
            tg.GeraetTeil._reset(self)
            self.G, self.G_fehler = griffe(self.g)
            self._ziele, self._reihe, self._teile, self._soll_fehler, self._erneuern = {}, [], [], None, set()
            self._schutz_grund = None
            self.rollen = getattr(self, 'rollen', None) or {}
            self._an, self._netz, self._netz_grund, self._netz_faellig = False, None, None, None
            self._leistung_hin = None
            self._nie_grund = None   # NETZ_NIE_V1
            self._frost_grund, self._alle, self._frost_zu = None, None, False   # FROST_STROM_V1: _alle = die Griffe, bevor bei Frost der Schalter herausfaellt; _frost_zu: er steht von uns auf aus
            self._erst_an = False   # dieser Lauf schaltet sie nur wieder ein, angehoben wird im naechsten
            self._last_u = None   # ANSCHLUSS_LAST_V1: das Urteil dieses Laufs
            self._gilt_bis, self._frei_nein = None, None   # _ohne_absicht setzt lauf() vor dem Rahmen (bleibt ueber _reset)

        def art(self):
            return ART

        def werte_lesen(self):
            W = Basis.werte_lesen(self)
            self._leistung_weg = None
            if 'leistung' in self.G and ak.ist_wert(W, self.G['leistung'][0]['entity']) is None:   # eine unlesbare Leistung haelt Anheben und Sperren nicht auf; ihr Merker bleibt
                self._leistung_weg = self.G['leistung'][0]['entity']
                self.G = dict((k, v) for k, v in self.G.items() if k != 'leistung')
            for k, _r in ROLLEN if 'leistung' in self.G or self._leistung_weg else ROLLEN[:1]:
                e = self.rollen.get(k)
                if e and e not in W:
                    self._frist()
                    z = self.ha.zustand(e)
                    if isinstance(z, dict):
                        W[e] = z
            return W

        @property
        def folgt(self):
            s = (self.G.get('leistung') or [{}])[0].get('entity') or getattr(self, '_leistung_weg', None)
            return [s] if s else []

        def _wartet_nie(self, zustand):
            """WERT_ANGESAGT_V1: von angehoben auf gesperrt oder abgesenkt geht es sofort -- sonst zoege sie bis zu zwei Minuten laenger Strom, den es nicht gibt"""
            return bool(self._wechsel) and 'sperren' in self._teile

        # --- die Zahl der Leistung folgt jede Minute; Geraete runden sie oder melden sie spaet ---
        def _l_setzung(self, eid):
            s = (self.G.get('leistung') or [{}])[0]
            return s if s.get('entity') == eid else None

        def _merk_behalten(self, eid):
            return eid == getattr(self, '_leistung_weg', None)

        def _angekommen(self, eid, ist, ziel):
            s = self._l_setzung(eid)
            a, b = _zahl(ist), _zahl(ziel)
            if s is None or a is None or b is None:
                return Basis._angekommen(self, eid, ist, ziel)
            je_w = {'W': 1.0, 'kW': 0.001, '%': 100.0 / float(s.get('nenn_w') or 1)}[s['einheit']]
            _lo, hi, schritt = _grenzen(self._werte, eid)
            tol = LEISTUNG_RASTER_W * je_w if not hi else min(LEISTUNG_RASTER_W * je_w, LEISTUNG_RASTER_ANTEIL * hi)
            return abs(a - b) <= max(tol, schritt) + TOL

        def _nachfuehren(self, eid, m, ist):
            if self._l_setzung(eid) is None or 'basis' not in m or _gleich(ist, m.get('geschrieben')):
                return
            unsere = [x for x, um in m.get('sendungen') or [] if self.uhr() - um < LEISTUNG_UNTERWEGS_S]
            if any(self._angekommen(eid, ist, x) for x in unsere) or self._begrenzt(m, ist):
                m['geschrieben'] = ist   # unsere Zahl, gerundet oder von einer frueheren Sendung -- keine Hand, der Grundwert bleibt
                if m.get('bis') is None:
                    m['bis'] = self.uhr() + self.ablauf_s()

        def _begrenzt(self, m, ist):
            """kurz nach einer neuen Zahl steht sie zwischen der alten und der neuen: das Geraet ist an seiner eigenen Grenze stehen geblieben"""
            alt, neu, i = _zahl(m.get('geschrieben')), _zahl(m.get('letzt')), _zahl(ist)
            Q = [x for x in [neu] if x is not None]
            if alt is None:   # noch nie gefolgt: es kann auch die erste, sehr spaete Meldung sein
                alt, frist, ab = _zahl(m.get('basis')), LEISTUNG_NETZ_MAX_S, self._taub_seit()
                Q += [x for x, _um in m.get('sendungen') or []]   # die Meldung kann zu jeder frueheren Zahl gehoeren
            else:
                frist, ab = LEISTUNG_NOCHMAL_S, max(_zahl(m.get('seit')) or 0.0, _zahl(m.get('begrenzt')) or 0.0)   # faehrt es langsam nach, zaehlt der letzte Schritt
            if None in (alt, neu, i) or not min([alt] + Q) < i < max([alt] + Q) or self.uhr() - ab >= frist:
                return False
            m['begrenzt'] = self.uhr()
            return True

        def _taub_seit(self):
            """seit wann kommt keine Zahl von uns an? (jetzt, wenn unbekannt)"""
            Q = self._P().get('leistung_offen')
            t = _zahl(Q.get('seit')) if isinstance(Q, dict) else None
            return self.uhr() if t is None else t

        def _sicher_fremd(self, eid, m, ist):
            return self._l_setzung(eid) is not None and bool(m.get('raus')) and 'basis' in m and not _gleich(ist, m['basis'])   # was von uns kommt, auch die erste spaete Meldung, hat _nachfuehren schon erkannt

        def _ablage_werte(self, eid, m):
            r = Basis._ablage_werte(self, eid, m)
            return r + [x for x, _um in m.get('sendungen') or [] if x not in r] if eid in self.folgt else r

        def _ablage_merker(self, eid, basis, gs):
            """Zustand verloren, waehrend die Leistung unlesbar oder die erste Sendung noch unterwegs ist: der Grundwert bleibt gemerkt"""
            ist = ak.ist_wert(self._werte, eid)
            fremd = [x for x in gs or [] if not _gleich(x, basis)] if isinstance(gs, list) else []
            if eid not in self.folgt or not fremd or not (ist is None or _gleich(ist, basis)):
                return None
            return {'basis': basis, 'sendungen': [[x, self.uhr()] for x in fremd][-6:], 'um': self.uhr(), 'wand': self.uhr(), 'raus': True}

        def _unterwegs(self, m, ist):
            """steht die Zahl noch (oder wieder) auf dem Grundwert, obwohl eine Sendung von uns noch ankommen kann?"""
            return 'basis' in m and _gleich(ist, m['basis']) and any(not _gleich(x, m['basis']) and self.uhr() - um < LEISTUNG_UNTERWEGS_S for x, um in (m.get('sendungen') or [])[-1:])

        def stellt_hier(self, zustand):
            r = Basis.stellt_hier(self, zustand)
            for e in self.folgt:   # auch solange sie unlesbar oder die Zahl noch unterwegs ist: faellt die App jetzt aus, muss der Schutz sie kennen
                m = (zustand.get('g_akku') or {}).get(e) if isinstance(zustand.get('g_akku'), dict) else None
                ist = ak.ist_wert(self._werte, e)
                x = (m.get('letzt') if m.get('letzt') is not None else m.get('geschrieben') if m.get('geschrieben') is not None else (m.get('sendungen') or [[None]])[-1][0]) if isinstance(m, dict) else None
                if e not in r and x is not None and 'basis' in m and not _gleich(x, m['basis']) and (ist is None or self._unterwegs(m, ist)):
                    r[e] = x
            return r

        def _darf_warten(self, eid, m, _ziel):
            return self._l_setzung(eid) is not None and self.uhr() - (_zahl(m.get('seit')) or self.uhr()) < LEISTUNG_NOCHMAL_S

        def _setzen(self, zustand, eid, ziel, gesendet, zurueck=False):
            if self._l_setzung(eid) is not None:   # jede Sendung zaehlt, auch die der Nachsorge und beim Beenden: kommt sie spaet an, ist sie keine Hand
                m = self._M(zustand).setdefault(eid, {})
                if not _gleich(m.get('letzt'), ziel):
                    m['seit'] = self.uhr()
                m['letzt'], m['um'] = ziel, self.uhr()
                Q = self._P().setdefault('leistung_offen', {'seit': self.uhr()})   # bis eine Zahl ankommt; ueberlebt den Merker
                Q.update(w=ziel, um=self.uhr())
                m['sendungen'] = (list(m.get('sendungen') or []) + [[ziel, self.uhr()]])[-6:]
            return Basis._setzen(self, zustand, eid, ziel, gesendet, zurueck)

        def _leistung(self, zusatz):
            """WP_LEISTUNG_V1: -> (entity, wert) fuer den Griff leistung oder None (dann gilt der Grundwert). Merkt Vorgabe und Uhrzeit, je Lauf einmal gerechnet."""
            P = self._P()
            lo, hi, plan = (_zahl(zusatz.get('leistung_%s' % k)) for k in ('min_w', 'max_w', 'w'))
            if LEISTUNG and 'leistung' in self.G and hi is None and plan is not None:   # der Plan kennt ihre volle Leistung nicht: bis zum Groessten der Zahl
                s_ = self.G['leistung'][0]
                hi = _grenzen(self._werte, s_['entity'])[1]
                hi = 0.0 if hi is None else hi * {'W': 1.0, 'kW': 1000.0, '%': float(s_.get('nenn_w') or 0) / 100.0}[s_['einheit']]
                if netz_w(self._werte, self.rollen.get('eigen'), 1, self._jetzt)[0] is None:   # ohne ihren Zaehler merkte niemand, dass sie laengst voll laeuft
                    hi = min(hi, LEISTUNG_OHNE_ANGABE_W)
                hi = max(plan, lo or 0.0, hi)
            if not LEISTUNG or 'leistung' not in self.G or None in (lo, hi, plan) or not 0 < lo <= hi or zusatz.get('netz_erlaubt') is True:
                P.pop('leistung', None)
                return None
            t, s = self._jetzt, self.G['leistung'][0]
            L = P.get('leistung') if isinstance(P.get('leistung'), dict) else {}
            letzt = _zahl(L.get('w'))
            if letzt is None or L.get('lauf') != t:
                eigen = netz_w(self._werte, self.rollen.get('eigen'), 1, t)[0]
                entlade = netz_w(self._werte, self.rollen.get('entlade'), 1, t)[0]
                w = leistung_ziel(plan, lo, hi, self._netz, eigen, letzt, t - (_zahl(L.get('um')) or t), entlade or 0.0, _zahl(zusatz.get('leistung_akku_w')) or 0.0)
                if letzt is None or abs(w - letzt) >= 1.0:
                    L = {'w': round(w, 1), 'um': t, 'ab': t if letzt is not None and w < letzt else L.get('ab')}
                L = dict(L, min=lo, lauf=t)
            x = leistung_wert(s, L['w'], self._werte)
            if x is None:
                P.pop('leistung', None)
                return None
            P['leistung'] = L
            m = self._M(self._z).get(s['entity']) if isinstance(self._z, dict) else None
            ist = ak.ist_wert(self._werte, s['entity'])
            self._leistung_hin = None
            Q = P.get('leistung_offen') if isinstance(P.get('leistung_offen'), dict) else {}
            zu = t - (_zahl(Q.get('seit')) or t)   # so lange nimmt sie schon nichts an (0: angekommen)
            if zu >= LEISTUNG_NOCHMAL_S and not self._angekommen(s['entity'], ist, Q.get('w')):
                self._leistung_hin = 'die Waermepumpe nimmt %s nicht an (steht auf %s)' % (Q.get('w'), ist)
            if isinstance(m, dict) and _gleich(m.get('letzt'), x) and not _gleich(ist, x):   # schon gesendet: gerundet angekommen -> so lassen; noch nicht da -> erst nach LEISTUNG_NOCHMAL_S wieder
                da = self._angekommen(s['entity'], ist, x) and (not _gleich(ist, m.get('basis')) or t - (_zahl(m.get('seit')) or t) >= LEISTUNG_NOCHMAL_S)   # auch auf den Grundwert gerundet
                if da or t - (_zahl(m.get('um')) or 0.0) < LEISTUNG_NOCHMAL_S:
                    x = ist
            if zu >= LEISTUNG_NETZ_MAX_S and t - (_zahl(Q.get('um')) or 0.0) < LEISTUNG_NETZ_MAX_S:   # nimmt seit einer Viertelstunde nichts an: nur noch alle Viertelstunde versuchen
                x = ist
            return s['entity'], x

        def _leistung_wartet(self, seit):
            """WP_LEISTUNG_V1: kann die Waermepumpe noch herunter oder kam die kleinere Vorgabe gerade erst? Dann wartet der Netz-Stopp."""
            L = self._P().get('leistung')
            if not isinstance(L, dict) or self._jetzt - seit >= LEISTUNG_NETZ_MAX_S:
                return False
            w, lo, ab = _zahl(L.get('w')), _zahl(L.get('min')), _zahl(L.get('ab'))
            return w is not None and lo is not None and (w > lo + 1.0 or (ab is not None and self._jetzt - ab < LEISTUNG_HOCH_S))

        def faehigkeiten(self):
            return {'woerter': list(WOERTER), 'zusaetze': list(ZUSAETZE), 'auskunft': list(AUSKUNFT),
                    'nicht_verfuegbar': [n for n in GRIFFE if n not in self.G]}

        def _P(self):
            z = self._z if isinstance(getattr(self, '_z', None), dict) else {}
            P = z.get('g_wph')
            if not isinstance(P, dict):
                P = z['g_wph'] = {}
            return P

        def _haus_min(self, name, geraet):
            """LAUF_ANGABE_V1: Minuten aus dem Geraet und aus den Angaben zum Haus, das Laengere; None ohne beides"""
            x = [v for v in (geraet, _zahl((getattr(self, 'angaben', None) or {}).get(name)) if LAUF_ANGABE else None) if v is not None and v > 0]
            return max(x) if x else None

        def _min_lauf_s(self):
            ml = _zahl((self.g.get('schutz') or {}).get('min_lauf_min'))
            if isinstance((self.g.get('schutz') or {}).get('min_lauf_min'), dict):
                ml = _zahl(self.g['schutz']['min_lauf_min'].get('vorgabe'))
            ml = self._haus_min('min_lauf_min', ml)
            s = (ml if ml is not None and ml > 0 else MIN_LAUF_MIN_VORGABE) * 60.0
            return min(s, MIN_LAUF_OHNE_ABSICHT_MIN * 60.0) if getattr(self, '_ohne_absicht', False) else s

        def _mindestlauf_rest(self):
            ls = _zahl(self._P().get('lauf_start'))
            if not self._an or ls is None:
                return 0.0
            return max(0.0, ls + self._min_lauf_s() - self.uhr())

        def _nie_kann(self):
            """NETZ_NIE_V1: soll und kann die App sie hier sperren, wenn Strom aus dem Netz kaeme?"""
            return NETZ_NIE and getattr(self, 'haus_sperrt', False) and 'sperren' in self.G and not self._waechter_grund()

        def _start_laeuft(self):
            """ANSCHLUSS_LAST_V1/NETZ_NIE_V1: hat die App den Start eben erst beschlossen? Bis die Anhebung steht (Sperre loesen, ansagen, anheben), vergehen ein bis zwei
            Minuten; zieht die Waermepumpe da schon Strom, spricht der nicht gegen ihren eigenen Start."""
            um = _zahl(self._P().get('start_um'))
            return um is not None and 0 <= self.uhr() - um <= START_GILT_S

        def _ohne_eigenen(self, w):
            """NETZ_NIE_V1: die Netzleistung ohne das, was die Waermepumpe selbst schon zieht, solange ihr eben beschlossener Start noch laeuft: gemessen, sonst wie eingetragen,
            sonst EIGEN_HOECHSTENS_W. Eine groessere Wolke zaehlt also weiter; eine kleinere faengt nach dem Anheben der Netz-Stopp."""
            if w is None or not (self._nie_kann() and self._start_laeuft()):
                return w
            e = netz_w(self._werte, self.rollen.get('eigen'), 1, self._jetzt)[0]
            if e is None:
                e = getattr(self, 'aufnahme_w', None) or EIGEN_HOECHSTENS_W
            return w - max(0.0, e)

        def _anheben_steht(self):
            """stehen die Werte von anheben schon, ohne dass etwas zu stellen waere (Griffe nur ein und aus: der Grundwert ist ein)?"""
            if 'leistung' in self.G and self._P().get('leistung') or self._gesperrt_steht():
                return False
            Z = soll_werte(self.G, 'anheben', self._werte, self.basis_kanal(self._z or {}))[0]
            return bool(Z) and all(_gleich(ak.ist_wert(self._werte, e), v) for e, v in Z.items())

        def _laeuft(self, zustand):
            """laeuft sie nach unserem Willen? Angehoben, oder (NETZ_NIE_V1) freigegeben an einem Geraet, das nur ein und aus kennt: dann gelten Netz-Stopp und Mindestlauf ebenso"""
            return self._angehoben(zustand) or self._P().get('frei_ein') is True and self._nie_kann() and self._anheben_steht()

        def _nie_rest(self):
            """NETZ_NIE_V1: so viele Sekunden laeuft der Verdichter nach dem Netz-Stopp noch zu Ende, bevor gesperrt wird"""
            S = self._P().get('netz_stopp')
            ls = _zahl(S.get('lauf')) if isinstance(S, dict) and S.get('sperrt') is None else None
            rest = 0.0 if ls is None else ls + self._min_lauf_s() - self.uhr()
            return rest if 0 < rest <= self._min_lauf_s() else 0.0   # eine zurueckgestellte Uhr haelt nie laenger

        def _lauf_beginnt(self, P, t):
            if self._nie_rest() > 0:   # NETZ_NIE_V1: die Sonne kam zurueck, bevor gesperrt wurde -- es ist derselbe Lauf
                P.setdefault('lauf_start', P['netz_stopp']['lauf'])
            P.pop('netz_stopp', None)
            P.pop('start_um', None)
            P.pop('los_um', None)
            P.setdefault('lauf_start', t)

        def _test_lauf(self, P, t):
            """TEST_LAUF_V1 (Gegenleser 24.12.2026): "Noch einmal testen" haelt die freigegebene Waermepumpe an und gibt sie nach der Pause wieder frei (WP_STEHT_AN_V1). Das ist ein neuer
            Lauf mit eigenem Mindestlauf, auch wenn die Anhebung die ganze Zeit stand oder danach nur noch der Grundwert steht (Laufluecke nach dem Test)"""
            if 'sperren' in self.G and self._gesperrt_steht():
                P.pop('test_lauf', None)
                P.pop('test_aus', None)   # auch nach dem Test steht sie still: gibt sie spaeter der Plan frei, gelten die gewoehnlichen Regeln
                return
            if P.pop('test_aus', None):
                P['test_lauf'] = t
            um = _zahl(P.get('test_lauf'))
            if um is None:
                return
            if not 0 <= t - um < self._min_lauf_s():
                P.pop('test_lauf')
            elif self._an:
                P['lauf_start'] = max(um, _zahl(P.get('lauf_start')) or um)
            elif not isinstance(P.get('netz_stopp'), dict):
                P['netz_stopp'] = {'um': t, 'lauf': um}

        def _test_sieht(self):
            """TEST_LAUF_V1: solange der Test laeuft, stellt und urteilt der Treiber nicht; er merkt sich nur, dass der Test sie gerade anhaelt, und
            sein Herzschlag laeuft weiter (sonst folgte auf den Test die Nachsorge einer Laufluecke: eine Minute nach dem Freigeben zurueck auf den Grundwert, an einem Schalter also aus)"""
            t = self._jetzt
            for m in (self._z.get('g_akku') or {}).values() if isinstance(self._z.get('g_akku'), dict) else ():
                if isinstance(m, dict) and (_zahl(m.get('bis')) or 0.0) >= t:
                    m['bis'] = t + self.ablauf_s()
            try:
                self._werte = self.werte_lesen()
                if 'sperren' in self.G and self._gesperrt_steht():
                    self._P()['test_aus'] = True
            except Exception:   # noqa: BLE001 -- nicht lesbar: der naechste Lauf in einer Minute sieht es
                pass
            finally:
                self._werte = None

        def _nie_pause(self):
            """NETZ_NIE_V1: bis wann (Epoche) die Pause nach einer Sperre wegen Netzstrom dauert, sonst None"""
            S = self._P().get('netz_stopp')
            ab = _zahl(S.get('sperrt')) if isinstance(S, dict) else None
            m = _zahl((self.g.get('schutz') or {}).get('pause_min'))
            m = self._haus_min('min_pause_min', m) if LAUF_ANGABE else m
            s_ = (m if m is not None and m >= 0 else MIN_PAUSE_MIN_VORGABE) * 60.0
            return ab + s_ if ab is not None and 0 <= self.uhr() - ab < s_ else None

        # --- ANSCHLUSS_LAST_V1 (Regel und Abstimmung mit den anderen Lasten: basis/anschluss.py) ---
        LAST_WORT = 'frei'

        def _last_w(self, zusatz=None):
            """so viel Strom zieht sie im Lauf; stufenlos beginnt sie mit der kleinsten Leistung"""
            m = _zahl((zusatz or {}).get('leistung_min_w')) if LEISTUNG and 'leistung' in self.G else None
            return m if m is not None else getattr(self, 'aufnahme_w', None) or AUFNAHME_W_VORGABE

        def _last_rang(self):
            from basis import anschluss
            return anschluss.RANG_WP

        def _last(self):
            """das Urteil am Hausanschluss, einmal je Lauf; None ohne Grenze"""
            A = getattr(self, 'anschluss', None)
            if A and self.ablage and self._last_u is None:
                from basis import anschluss
                sperrbar = 'sperren' in self.G and not self._waechter_grund()
                steht = sperrbar and not self._an and self._gesperrt_steht()
                self._last_u = anschluss.last_urteil(os.path.dirname(self.ablage), os.path.basename(self.ablage), self._last_rang(), self.uhr(), A['max_kw'], A['netz_w'],
                                                     self._an or sperrbar and not steht, self._last_w() if self._an or self._start_laeuft() else 0.0,   # auf dem Grundwert weiss niemand, ob sie laeuft: an die Reihe kommt sie, wenn sonst nichts genuegt
                                                     True, self._mindestlauf_rest() > 0, A.get('akku_w'))
            return self._last_u

        def _last_ab(self):
            u = self._last()
            return bool(u and u['ab'])

        def _last_soll(self, soll):
            """-> (soll, Meldung): zieht das Haus zu viel, wird sie gesperrt (ohne den Griff sperren endet die Anhebung); ein Start wartet, bis er hineinpasst"""
            from basis import anschluss
            u, t = self._last(), self.uhr()
            seit = _zahl(self._P().get('last_sperre'))
            versuch = seit is not None and not 0 <= t - seit < LAST_VERSUCH_S
            nein = self._frei_nein and not self._erst_an
            sperrbar, w_ = 'sperren' in self.G and not self._waechter_grund(), self._last_w()
            if u['ab']:
                text = u['text']
                if soll.get('wort') == 'gesperrt' or not sperrbar and soll.get('wort') != self.LAST_WORT:
                    return soll, None
                if sperrbar and not (self._gesperrt_steht() and _zahl(self._P().get('last_sperre'))):
                    self._P()['last_sperre'] = t
                if self._nie_kann() and not isinstance(self._P().get('netz_stopp'), dict):   # danach dieselbe Pause wie nach dem Netz-Stopp
                    self._P()['netz_stopp'] = {'um': t, 'lauf': 0.0}
            elif seit is not None and not versuch and sperrbar and soll.get('wort') != 'gesperrt' and self._gesperrt_steht() and anschluss.last_passt(u, self._last_w()):
                text = anschluss.last_passt(u, self._last_w())   # nach der Pause geht sie erst wieder an, wenn sie hineinpasst: sonst taktete sie bei langer Last alle Viertelstunde
            elif soll.get('wort') == self.LAST_WORT and soll.get('quelle') == 'Absicht' and not self._an and not nein and not self._start_laeuft() and not self._anheben_steht():
                w = self._last_w(soll.get('zusatz'))
                text, w_ = None if versuch else anschluss.last_passt(u, w), w
                if text is None:
                    self._P().pop('last_sperre', None)
                    anschluss.last_start(os.path.dirname(self.ablage), os.path.basename(self.ablage), t, w)
                    return soll, None
                self._P().setdefault('last_sperre', t)   # auch dieses Warten endet nach zwei Stunden mit einem Versuch
                sperrbar = self._nie_kann() and self._nie_rest() <= 0
            else:
                if soll.get('wort') != 'gesperrt' or soll.get('quelle') == 'Absicht':   # sperrt der Plan selbst, haelt nicht mehr die Grenze
                    self._P().pop('last_sperre', None)
                return soll, None
            anschluss.last_will(os.path.dirname(self.ablage), os.path.basename(self.ablage), t, w_)   # die Unwichtigeren machen ihr Platz (auch fuer den Grundwert: dort heizt sie von selbst)
            return dict(soll, wort='gesperrt' if sperrbar else 'normal', zusatz={}, quelle=LAST_QUELLE, grund=text), text

        def soll_anpassen(self, soll, ist, zustand):
            soll, mel = self._nie_soll(soll, ist, zustand)
            if self._last() is not None:
                soll, m2 = self._last_soll(soll)
                mel = m2 or mel
            P, t = self._P(), self.uhr()
            if self._last() is None:
                P.pop('last_sperre', None)
            if soll.get('wort') != 'frei' or self._frei_nein and not self._erst_an:
                P.pop('start_um', None); P.pop('frei_ein', None)
                if soll.get('wort') != 'frei':
                    P.pop('los_um', None)
            else:
                P['frei_ein'] = True
                if not self._an and not self._start_laeuft() and not self._anheben_steht():
                    P['start_um'] = t
                    P.setdefault('los_um', P['netz_stopp']['lauf'] if self._nie_rest() > 0 else t)   # derselbe Lauf, auch wenn die Sonne zwischendurch kurz da war
            return soll, mel

        def _sperrt_zu_frueh(self, soll):
            return bool(soll.get('wort') == 'gesperrt' and soll.get('quelle') == 'Absicht' and self._an and self._netz_faellig and self._mindestlauf_rest() > 0
                        and not (self._motor or self._abgelaufen or self._waechter_grund() or self._last_ab()))

        def _nie_soll(self, soll, _ist, _zustand):
            """NETZ_NIE_V1 (Rahmen, nach den Schutzregeln): aus dem Netz-Stopp und aus einem Start, der warten muss, wird 'gesperrt'"""
            P, t = self._P(), self.uhr()
            stopp = soll.get('quelle') == 'Normalzustand (Schutz stopp_bei_netzbezug)'
            if self._sperrt_zu_frueh(soll):   # LAUF_BLEIBT_V1: Wolke und Sperre des Plans zusammen: wie beim Netz-Stopp erst nur nicht mehr anheben, gesperrt nach dem Mindestlauf
                P['netz_stopp'] = {'um': t, 'lauf': _zahl(P.get('lauf_start')) or t}
                text = 'Netz-Stopp: nicht mehr angehoben, gesperrt ab %s (Mindestlauf)' % _hhmm(t + self._nie_rest())
                return dict(soll, wort='normal', zusatz={}, quelle=NETZ_QUELLE, grund=self._netz_faellig), text
            if stopp and self._nie_kann():
                P['netz_stopp'] = {'um': t, 'lauf': _zahl(P.get('lauf_start')) or t}
                rest = self._nie_rest()
                if rest > 0:
                    return soll, 'Netz-Stopp: nicht mehr angehoben, gesperrt ab %s (Mindestlauf)' % _hhmm(t + rest)
            elif not (soll.get('wort') == 'frei' and self._nie_grund):
                return soll, None
            elif _zahl(P.get('los_um')) is not None:   # wir hatten sie freigegeben, angehoben wurde sie nie (Geraet nimmt den Wert nicht an, die Sonne ging): auch das war ein Lauf, mit Mindestlauf und Pause
                P['netz_stopp'] = {'um': t, 'lauf': P.pop('los_um')}
                if self._nie_rest() > 0:
                    return dict(soll, wort='normal', zusatz={}, quelle=NETZ_QUELLE, grund=self._nie_grund), 'Start abgebrochen (%s), gesperrt ab %s (Mindestlauf)' % (self._nie_grund, _hhmm(t + self._nie_rest()))
            g = self._netz_faellig if stopp else self._nie_grund
            return dict(soll, wort='gesperrt', zusatz={}, quelle=NETZ_QUELLE, grund=g), 'gesperrt statt Grundwert: %s' % g

        def _gesperrter_wert(self, eid, basis):
            """der Wert, den der Griff sperren an dieser Entity stellt, oder None"""
            G = {'sperren': [s for s in self.G.get('sperren') or [] if ak.schluessel(s) == eid]}
            return soll_werte(G, 'sperren', self._werte, {eid: basis})[0].get(eid)

        def _leistung_steht(self, zustand):
            """steht an der Zahl der Leistung ein Wert von uns, nicht ihr Grundwert?"""
            s = (self.G.get('leistung') or [None])[0]
            m = (zustand.get('g_akku') or {}).get(s['entity']) if s and isinstance(zustand.get('g_akku'), dict) else None
            return isinstance(m, dict) and 'basis' in m and m.get('geschrieben') is not None and not _gleich(ak.ist_wert(self._werte, s['entity']), m['basis'])

        def _angehoben(self, zustand):
            """steht ein Wert des Griffs anheben, den wir geschrieben haben (nicht der Grundwert)? ANGEHOBEN_GENAU_V1 (Zweitpruefer): nur der Wert, den
            anheben dort stellt -- steht dieselbe Entity auch in sperren, ist ihr gesperrter Wert keine Anhebung (sonst liefe ein Start bei Netzbezug
            an der Start-Sperre vorbei). Bei plus zaehlt jeder geschriebene Wert zwischen Grundwert und Grundwert + plus (die Grenze des Geraets kann sich aendern),
            ausser dem, den sperren dort stellt (Grundwert 38, plus 5, gesperrt fest 40)."""
            if self._leistung_steht(zustand):   # anheben steht schon auf seinem Wert (zum Beispiel ein Schalter, der immer an ist): der Lauf ist an der Leistung zu erkennen
                Z = soll_werte(self.G, 'anheben', self._werte, self.basis_kanal(zustand))[0]
                if Z and all(_gleich(ak.ist_wert(self._werte, e), v) for e, v in Z.items()):
                    return True
            M = zustand.get('g_akku') if isinstance(zustand.get('g_akku'), dict) else {}
            for s in self.G.get('anheben') or []:
                k_ = ak.schluessel(s)
                m = M.get(k_)
                if isinstance(m, dict) and m.get('geschrieben') is not None and not _gleich(m.get('geschrieben'), m.get('basis')) \
                        and _gleich(ak.ist_wert(self._werte, k_), m.get('geschrieben')):
                    if not ANGEHOBEN_GENAU:
                        return True
                    if 'plus' in s:   # WP_GRENZE_V1: gekappt an der Grenze, und die kann sich seither verschoben haben -- zwischen Grundwert und Grundwert + plus
                        g, b, k = _zahl(m.get('geschrieben')), _zahl(m.get('basis')), _zahl(s['plus'])
                        if None not in (g, b, k) and (b < g <= b + k + TOL if k > 0 else b + k - TOL <= g < b) and not _gleich(g, self._gesperrter_wert(k_, b)):
                            return True
                    elif _gleich(m.get('geschrieben'), s.get('wert')):
                        return True
            return False

        def lesen(self, zustand):
            if not zustand.get('hand_seit') and isinstance(zustand.get('g_wph'), dict):
                zustand['g_wph'].pop('hand_ein', None)
            r = Basis.lesen(self, zustand)
            if not WP_HA:
                return {'ok': False, 'fehler': 'WP_HA aus (Schalter) -- stellt nichts'}
            if r.get('ok') and isinstance(r.get('roh'), dict) and r['roh'].get('test'):
                self._test_sieht()
                return r
            if not r.get('ok') or not isinstance(self._werte, dict):
                return r
            t = self._jetzt
            P = self._P()
            M = self._M(zustand)
            self._frost(zustand, P, t)
            for e in self.folgt:   # wieder auf dem Grundwert und keine Sendung mehr unterwegs: vergessen, sonst gaelte der naechste Griff des Menschen als Hand gegen uns
                m, ist_ = M.get(e), ak.ist_wert(self._werte, e)
                if ist_ is not None and not (isinstance(m, dict) and _gleich(ist_, m.get('basis'))) and (m or not self._P().get('leistung')):
                    P.pop('leistung_offen', None)
                if isinstance(m, dict) and _gleich(ist_, m.get('basis')) and t - (_zahl(m.get('um')) or t) > 2 * LEISTUNG_NETZ_MAX_S:
                    M.pop(e)
                    self._ablage_sync()
            self._an = self._laeuft(zustand)
            if self._an:
                self._lauf_beginnt(P, t)
            else:
                S = P.get('netz_stopp')
                if isinstance(S, dict):   # die Pause zaehlt ab der Sperre am Geraet
                    if S.get('sperrt') is None and self._gesperrt_steht():
                        S['sperrt'] = t
                    elif S.get('sperrt') is not None and self._nie_pause() is None:
                        P.pop('netz_stopp')
                P.pop('lauf_start', None)
                P.pop('leistung', None)
            self._test_lauf(P, t)
            w, gn = netz_w(self._werte, self.rollen.get('netz'), getattr(self, 'faktor_netz', None) or 1, t, NETZ_STEHT_S)
            self._netz, self._netz_grund = w, gn
            if w is None:
                P.pop('netz_ueber_seit', None)
                self._netz_faellig = 'Netzleistung nicht lesbar (%s) -- toter Wert gilt nie als 0' % gn
            elif w > STOPP_NETZ_W:
                seit = P.setdefault('netz_ueber_seit', t)
                self._netz_faellig = ('Netzbezug %.0f W seit %.0f s (Schwelle %.0f W, %.0f s)' % (w, t - seit, STOPP_NETZ_W, STOPP_NETZ_DAUER_S)
                                      if t - seit >= STOPP_NETZ_DAUER_S and not self._leistung_wartet(seit) else None)
            else:
                P.pop('netz_ueber_seit', None)
                self._netz_faellig = None
            if not self._an:
                self._netz_faellig = None
            r.setdefault('roh', {})
            if isinstance(r['roh'], dict):
                r['roh'].update({'angehoben': self._an, 'netz_w': w, 'netz_grund': gn, 'lauf_start': P.get('lauf_start')})
            self._ablage_sync()
            return r

        def _frost(self, zustand, P, t):
            """FROST_STROM_V1: bei Frost (oder wenn niemand weiss, wie kalt es ist) faellt der Schalter, der ihr den Strom nimmt, aus dem Griff sperren; steht er von uns auf aus, geht er zurueck"""
            weg, S = strom_weg(self.g), self.G.get('sperren') or []
            L = [s for s in S if ak.schluessel(s) not in weg]
            if not FROST_STROM or len(L) == len(S):
                P.pop('frost', None)
                return
            c = draussen_c(self._werte, self.rollen.get('aussen'), t)
            P['frost'] = c is None or c < FROST_AB_C or P.get('frost') is True and c < FROST_BIS_C
            if P['frost']:
                self._frost_grund = 'Aussentemperatur unbekannt' if c is None else 'draussen %.0f Grad' % c
                M = zustand.get('g_akku') if isinstance(zustand.get('g_akku'), dict) else {}
                zu = [ak.schluessel(s) in M for s in S if s not in L and _gleich(ak.ist_wert(self._werte, ak.schluessel(s)), s.get('wert'))]
                self._frost_zu, self._frost_aus = any(zu), not all(zu)   # von uns ausgeschaltet; von einem Menschen
                self._alle = self.G
                self.G = dict([(k, v) for k, v in self.G.items() if k != 'sperren'] + ([('sperren', L)] if L else []))

        # --- HAND_EIN_V1 ---
        def _hand_war(self, zustand, e, m, ist, t, wie):
            Basis._hand_war(self, zustand, e, m, ist, t, wie)
            g, b = m.get('geschrieben'), m.get('basis')
            if wie == 'fach' or g is None or b is None or not _gleich(g, self._gesperrter_wert(e, b)):   # das Zeitprogramm im Geraet hat gewechselt: kein Wunsch nach Waerme
                return
            zahl, P = domain_art(e) == 'zahl', self._P()
            if not zahl or g < b and ist > g:   # eine Soll-Temperatur: waermer als unsere abgesenkte
                um = [x for x in P.get('hand_ein_um') or [] if 0 <= t - x < 86400.0]
                if len(um) < HAND_EIN_N:
                    P['hand_ein'], P['hand_ein_um'] = 'hoeher gestellt' if zahl else 'eingeschaltet', um + [t]

        def _eigen_zurueck(self, zustand, e, x, t, hin):
            Basis._eigen_zurueck(self, zustand, e, x, t, hin)
            if not zustand.get('hand_seit') and self._P().pop('hand_ein', None) is not None:   # es war keiner, oder er hat es gleich zurueckgenommen: zaehlt nicht
                self._P()['hand_ein_um'] = (self._P().get('hand_ein_um') or [])[:-1]

        @property
        def fremd_pause_s(self):
            return max((self.hand_min() or 0.0) * 60.0, HAND_EIN_MIN * 60.0 if HAND_EIN else 0.0)

        def hand_gilt_s(self, zustand, pause):
            P = zustand.get('g_wph')
            if not HAND_EIN or not isinstance(P, dict) or not P.get('hand_ein') or zustand.get('hand_weg_min') or rahmen.wp_anhalten_lesen() is not None:   # war die App weg, hat der Schutz in Home Assistant sie eingeschaltet; wer sie in der App anhaelt, will die Hand nicht mehr
                return pause
            m = _zahl((self.g.get('schutz') or {}).get('hand_ein_min'))
            return (m if m is not None and m >= 0 else HAND_EIN_MIN) * 60.0

        def sperre_steht(self, basis, stellt_hier):
            """haelt die App die Waermepumpe gerade gesperrt? Jede Setzung von sperren steht am Geraet, mindestens eine davon von uns -- auch solange ein Start wartet, die Hand pausiert oder
            ein Lauf misslingt. Leser: motor/waechter.py (WAERME_FEHLT_V1). Wirft nie."""
            try:
                Z = soll_werte(self._alle or self.G, 'sperren', self._werte, basis)[0]
                return all(_gleich(ak.ist_wert(self._werte, e), x) for e, x in Z.items()) and bool(set(Z) & set(stellt_hier or {}))
            except Exception:
                return False

        def am_geraet_aus(self, stellt_hier):
            """GERAET_AUS_V1 (P1-B33): hat jemand anders die Waermepumpe am Geraet ausgeschaltet? Jede Setzung von sperren steht, keine davon ist von uns. Nur mit festen
            Werten (eine um 5 Grad tiefere Soll-Temperatur ist kein Aus) und nur, wo die App sie nicht selbst mit anheben wieder einschaltet. Wirft nie."""
            try:
                L = (self._alle or self.G).get('sperren') or []
                if self._fremd:   # eine Regel in HA stellt gerade: unsere Merker sind dann leer, der Sperrwert kann von uns sein
                    return False
                Z = dict((ak.schluessel(s), s['wert']) for s in L if 'wert' in s and not (domain_art(ak.schluessel(s)) == 'zahl'))
                if not L or len(Z) != len(L) or set(Z) & set(ak.schluessel(s) for s in self.G.get('anheben') or []):
                    return False
                return all(_gleich(ak.ist_wert(self._werte, e), x) for e, x in Z.items()) and not set(Z) & set(stellt_hier or {})
            except Exception:
                return False

        def aus_unklar(self):
            """laesst sich gerade nicht sagen, ob sie am Geraet aus ist (ein Sperr-Griff unlesbar, oder eine Regel in HA stellt)? Wirft nie."""
            try:
                return bool(self._fremd) or not self._werte or any(ak.ist_wert(self._werte, ak.schluessel(s)) in ak.UNLESBAR for s in (self._alle or self.G).get('sperren') or [])
            except Exception:
                return True

        def pruefe(self, wort, zusatz):
            """ABGELEHNT (nichts geschrieben) nur, wo das harmlos ist: ein Start, der wartet (es steht der Grundwert, nach einer Sperre der Sperrwert: so laeuft sie nicht mit Netzstrom an), und der Mindestlauf eines
            angehobenen Laufs. Was einen stehenden angehobenen Lauf nicht mehr traegt (Waechter weg, Zusatz kaputt, nicht stellbar), lehnt hier
            nicht ab -- entscheiden stellt dann die Grundwerte (FREI_NEIN_V1: nie bleibt eine Anhebung stehen, weil eine Pruefung nein sagt)."""
            if self.G_fehler:
                return 'Griffe fehlerhaft: %s' % '; '.join(self.G_fehler)[:200]
            zusatz = zusatz or {}
            self._frei_nein, self._nie_grund, self._erst_an = None, None, False
            if self._last_ab():   # ANSCHLUSS_LAST_V1: vor dem Mindestlauf; soll_anpassen macht daraus gesperrt oder den Grundwert
                return None if wort in AUS + ('frei',) else 'Wort %s unbekannt' % wort
            if wort in AUS:
                if wort == 'gesperrt' and not self._an and self._nie_rest() > 0 and not (self._motor or self._abgelaufen or self._waechter_grund()):   # NETZ_NIE_V1: nach dem Netz-Stopp laeuft der Verdichter noch zu Ende
                    return 'Mindestlauf: gesperrt erst ab %s (nach dem Netz-Stopp)' % _hhmm(self.uhr() + self._nie_rest())
                rest = self._mindestlauf_rest()
                if rest > 0 and not (self._netz_faellig or self._motor or self._abgelaufen or self._waechter_grund()):
                    return 'Mindestlauf: %s erst ab %s (Lauf seit %.0f min, Mindestlauf %.0f min)' % (
                        wort, _hhmm(self.uhr() + rest), (self.uhr() - float(self._P()['lauf_start'])) / 60.0, self._min_lauf_s() / 60.0)
                return None
            if wort != 'frei':
                return 'Wort %s unbekannt' % wort
            f = self._frei_grund(zusatz)
            if f and (self._an or self._leistung_steht(self._z or {}) or self._waechter_grund() and self._sperre_von_uns()):   # auch eine kleine Leistung bleibt nicht stehen, waehrend der Start wartet
                self._frei_nein = f
                return None
            if f and self._frost_zu:   # FROST_STROM_V1: der Start geht gerade nicht, aber der Schalter steht noch von uns auf aus und muss zurueck
                if self._nie_kann():
                    self._nie_grund = f
                else:
                    self._frei_nein = f
                return None
            if f and f.startswith('Start wartet') and self._P().get('last_sperre') and not self._nie_kann():   # gesperrt hatte die Grenze am Hausanschluss, nicht der Plan: ohne sie gilt der Grundwert
                self._frei_nein = f
                return None
            if f and f.startswith('Start wartet') and self._nie_kann() and self._nie_rest() <= 0 and not self._gesperrt_steht():
                self._nie_grund = f   # NETZ_NIE_V1: sie steht auf dem Grundwert und regelte selbst
                return None
            if f and self._nie_kann() and self._nie_rest() > 0 and f.startswith('Start wartet'):   # LAUF_KLAR_V1: abgelehnt wie bisher, aber sie laeuft ja noch zu Ende, es wartet kein Start
                return 'Mindestlauf: %s erst ab %s (nach dem Netz-Stopp)' % (wort, _hhmm(self.uhr() + self._nie_rest()))
            return f

        def _sperre_von_uns(self):
            z = self._z or {}
            return self.sperre_steht(self.basis_kanal(z), self.stellt_hier(z))   # ohne den Schutz in Home Assistant haelt die App keine Sperre, auch nicht, waehrend ein Start wartet

        def _gesperrt_steht(self):
            """steht jede Setzung von sperren am Geraet (von uns oder von einem Menschen)?"""
            Z = soll_werte(self.G, 'sperren', self._werte, self.basis_kanal(self._z or {}))[0]
            return bool(Z) and all(_gleich(x, ak.ist_wert(self._werte, e)) for e, x in Z.items())

        def _aus_gehalten(self):
            """GRIFF_MODUS_V1: halten wir gerade eine Betriebsart an climate/water_heater (aus)? Dann zeigt sie Soll-Temperatur und Grenzen oft nicht oder falsch
            (Aquarea: Minimum = Maximum = Ist) -- erst wieder einschalten, angehoben wird im Lauf danach."""
            M = self._M(self._z)
            aus = dict((ak.schluessel(s), s.get('wert')) for s in self.G.get('sperren') or [])   # nur was sperren stellt: eine Betriebsart zum Anheben bleibt stehen
            return any(ak.ist_modus(k) and self._haelt(M, k) and k in aus and _gleich(M[k].get('geschrieben'), aus[k]) for k in M)

        def _frei_grund(self, zusatz):
            for k in ('netz_erlaubt', 'stopp_akku_zuerst', 'anhebung'):
                if k in zusatz and not isinstance(zusatz[k], bool):
                    return 'Zusatz %s=%r ist kein ja/nein' % (k, zusatz[k])
            if zusatz.get('stopp_akku_zuerst') is True:
                return 'stopp_akku_zuerst bei frei widerspricht sich'
            if 'gilt_bis' in zusatz:
                try:
                    self._gilt_bis = rahmen.iso(rahmen.parse_iso(zusatz['gilt_bis']))
                except Exception:
                    return 'Zusatz gilt_bis=%r ist kein Zeitstempel mit Zeitzone' % (zusatz['gilt_bis'],)
            for k in ('leistung_w', 'leistung_min_w', 'leistung_max_w', 'leistung_akku_w'):
                if zusatz.get(k) is not None and (_zahl(zusatz[k]) is None or _zahl(zusatz[k]) < 0):
                    return 'Zusatz %s=%r ist keine Leistung >= 0' % (k, zusatz[k])
            sw_ = None
            if 'schwelle_w' in zusatz:
                sw_ = _zahl(zusatz['schwelle_w'])
                if sw_ is None or sw_ < 0:
                    return 'Zusatz schwelle_w=%r ist keine Leistung >= 0' % (zusatz['schwelle_w'],)
            erst_an = self._aus_gehalten()
            _z, _r, f = soll_werte(self.G, 'anheben', self._werte, self.basis_kanal(self._z or {}))
            if f and not erst_an:
                return f
            wg = self._waechter_grund()
            if wg:
                return wg
            if not self._an and self._nie_kann() and self._nie_pause() is not None:
                return 'Start wartet: Pause bis %s nach dem Netz-Stopp' % _hhmm(self._nie_pause())
            if not self._an and zusatz.get('netz_erlaubt') is not True:   # Start-Sperre (harmlos: der Grundwert bleibt)
                w = self._ohne_eigenen(self._netz)
                if w is None:
                    return 'Start wartet: Netzleistung nicht lesbar (%s)' % self._netz_grund
                if sw_ is not None and LEISTUNG and 'leistung' in self.G and None not in (_zahl(zusatz.get('leistung_w')), _zahl(zusatz.get('leistung_min_w'))):   # stufenlos genuegt zum Start die Sonne fuer die kleinste Leistung
                    sw_ = max(0.0, sw_ - max(0.0, _zahl(zusatz['leistung_w']) - _zahl(zusatz['leistung_min_w'])))
                if sw_ is not None and -w < sw_:
                    return 'Start wartet: Einspeisung %.0f W unter der Schwelle %.0f W' % (-w, sw_)
                if sw_ is None and w > STOPP_NETZ_W:
                    return 'Start wartet: Netzbezug %.0f W ueber %.0f W' % (w, STOPP_NETZ_W)
            if erst_an:
                self._erst_an = True
                self._frei_nein = 'die Waermepumpe wird erst wieder eingeschaltet, angehoben im naechsten Lauf'
            return None

        def _waechter_grund(self):
            if not WAECHTER_PFLICHT:
                return None
            ok, g = wp_waechter(os.path.dirname(self.ablage) if getattr(self, 'ablage', None) else None, self.uhr(), any(ak.ist_modus(k) for k in ak.entities(self.G)))
            return None if ok else 'Waermepumpe nur mit dem Waechter in Home Assistant: %s' % g

        def vorrang(self, a, ga, t):
            """WP_STEHT_V1: hat ein Mensch die Waermepumpe angehalten, gilt gesperrt -- gleich im naechsten Lauf und auch, wo der Plan sie nie sperrt (ohne Puffer, Ziel
            grundbedarf) oder gerade keiner da ist. Ohne Griff sperren bleibt es beim Grundwert; dann bietet der Motor das Anhalten nicht an (motor.py _wp_haelt)."""
            w = rahmen.wp_anhalten_lesen()
            return (a, ga) if w is None else (angehalten_absicht(t, w), w['grund'])

        def schutz(self):
            return {'stopp_bei_netzbezug': self._schutz_netz, 'mindestlauf': self._schutz_mindestlauf, 'totmann_schalter': self._schutz_totmann}

        def _schutz_netz(self, soll, _lage):
            if soll.get('wort') != 'frei' or not self._an:
                return False, 'nicht noetig (%s, Wort %s)' % ('angehoben' if self._an else 'Grundwert', soll.get('wort'))
            if (soll.get('zusatz') or {}).get('netz_erlaubt') is True:
                return False, 'Netz erlaubt (Plan)'
            if self._netz_faellig:
                return True, self._netz_faellig
            return False, 'kein Netzbezug ueber %.0f W' % STOPP_NETZ_W

        def _schutz_mindestlauf(self, _soll, _lage):
            return False, 'im Geraet: gesperrt/normal vor dem Ende wartet (ABGELEHNT mit Uhrzeit)'

        def _schutz_totmann(self, soll, _lage):
            if soll.get('wort') != 'frei' or self._gilt_bis is None:
                return False, 'nicht noetig'
            if rahmen.parse_iso(self._gilt_bis).timestamp() > self.uhr():
                return False, 'gilt bis %s' % self._gilt_bis
            rest = self._mindestlauf_rest()
            if rest > 0:
                return False, 'gilt_bis vorbei, Mindestlauf haelt bis %s' % _hhmm(self.uhr() + rest)
            return True, 'Freigabe gilt_bis %s vorbei' % self._gilt_bis

        def entscheiden(self, soll, zustand):
            grund, teile, Z, R = None, [], {}, []
            wort = soll.get('wort') if soll else None
            grund_wert = None   # das Wort der Zeile wird nicht gestellt, sondern die Grundwerte (der Kanal-Status sagt es, AKKU kanal_fertig)
            if soll and soll.get('quelle') == 'Absicht' and wort == 'frei' and self._frei_nein:
                grund = grund_wert = 'frei nicht mehr stellbar: %s -- Grundwerte' % self._frei_nein
            elif soll and soll.get('quelle') == 'Absicht' and wort == 'gesperrt' and 'sperren' in self.G and self._waechter_grund():
                grund = grund_wert = 'sperren nicht stellbar: %s -- Grundwerte' % self._waechter_grund()
            elif soll and (soll.get('quelle') == 'Absicht' and wort in ('frei', 'gesperrt') or soll.get('quelle') in (NETZ_QUELLE, LAST_QUELLE) and wort == 'gesperrt'):   # NETZ_NIE_V1
                griff = 'anheben' if wort == 'frei' else 'sperren'
                if griff in self.G:
                    Z, R, f = soll_werte(self.G, griff, self._werte, self.basis_kanal(zustand))
                    if f:
                        Z, R, grund = {}, [], 'nicht stellbar: %s -- Normalzustand' % f
                        grund_wert = grund
                    else:
                        teile = [griff]
                        grund = 'Absicht ab %s: %s' % (str(soll.get('ab'))[11:16], griff) if soll.get('quelle') == 'Absicht' else '%s: %s' % (NETZ_QUELLE, soll.get('grund')) if soll.get('quelle') == NETZ_QUELLE else soll.get('grund')
                        lw = self._leistung(soll.get('zusatz') or {}) if griff == 'anheben' else None   # WP_LEISTUNG_V1
                        if lw:
                            Z[lw[0]] = lw[1]
                            R.insert(0, lw[0])
                            teile.append('leistung')
                            grund += ', Leistung %.0f W' % self._P()['leistung']['w'] + (' -- %s' % self._leistung_hin if self._leistung_hin else '')
                        elif self._leistung_weg:
                            grund += ', Leistung nicht lesbar (%s)' % self._leistung_weg
                elif self._frost_grund:
                    grund = grund_wert = 'sperren nicht stellbar: Frost (%s), %s -- Grundwerte' % (
                        self._frost_grund, 'am Schalter ist ihr Strom aus, nicht durch die App' if self._frost_aus else 'der Schalter naehme ihr den Strom')
                else:
                    grund = grund_wert = 'gesperrt ohne Griff sperren -- Grundwerte (die Waermepumpe regelt selbst)'
            elif soll and soll.get('quelle') == LAST_QUELLE:   # ANSCHLUSS_LAST_V1
                grund = grund_wert = soll.get('grund')
            else:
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
            self._schutz_grund = schutz or grund_wert
            if schutz:
                Z, R, teile, grund = {}, [], [], schutz
            ziele = dict(self._normal_ziele(zustand))
            ziele.update(Z)
            self._ziele, self._reihe, self._teile = ziele, R, teile
            self._E = {'soll': dict(ziele), 'grund': grund, 'stufe': len(teile), 'teile': {'griffe': list(teile), 'netz_w': self._netz,
                                                                                        'angehoben': self._an}, 'zustand': {}, 'fehler': False}
            return self._E

        def zuruecklesen(self, soll, zustand):
            r = Basis.zuruecklesen(self, soll, zustand)
            self._z = zustand
            if r.get('ok'):
                self._an = self._laeuft(zustand)
                P = self._P()
                if self._an:
                    self._lauf_beginnt(P, self.uhr())
                else:
                    P.pop('lauf_start', None)
            return r

    return WpHaTeil


def _teil_klasse_thermostat():   # THERMOSTAT_V1
    from basis import treiber_geraet as tg
    if not _KLASSE:
        _KLASSE.append(_teil_klasse())
    Basis = _KLASSE[0]

    class ThermostatTeil(Basis):
        """eine Heizung mit eigenem Thermostat: die App hebt nur die Soll-Temperatur an und stellt sie auf den Grundwert zurueck"""

        def _reset(self):
            Basis._reset(self)
            self.G, self.G_fehler = griffe_thermostat(self.g)
            self.rollen = {}
            self._heizt_nicht, self._nur_sperre = None, False   # Text, wenn nicht angehoben wird; nur wegen einer Sperre aus der Einrichtung
            self._aus = False   # off: die App stellt gar nichts
            self._tief = None   # URLAUB_ALLE_V1: die Soll-Temperatur in der Abwesenheit

        LAST_WORT = 'vorladen'

        def _last_w(self, zusatz=None):
            return _zahl((self.g.get('leistung') or {}).get('w')) or 0.0

        def _last_rang(self):
            from basis import anschluss
            return anschluss.RANG_HEIZUNG

        def art(self):
            return ART_T

        def faehigkeiten(self):
            return {'woerter': list(WOERTER_T), 'zusaetze': list(tg.GERAET_ZUSAETZE) + list(tg.WAERME_ZUSAETZE), 'auskunft': list(tg.GERAET_AUSKUNFT), 'nicht_verfuegbar': []}

        def schutz(self):
            return tg.GeraetTeil.schutz(self)

        def _min_lauf_s(self):
            return max(0.0, _zahl((self.g.get('schutz') or {}).get('min_lauf_min')) or 0.0) * 60.0

        def werte_lesen(self):   # THERMOSTAT_SPERRE_V1: auch, was Sperrschalter und Sperren nennen
            W = Basis.werte_lesen(self)
            for e in tg.entities_des_geraets({'schutz': self.g.get('schutz')}):
                if e not in W:
                    self._frist()
                    z = self.ha.zustand(e)
                    if isinstance(z, dict):
                        W[e] = z
            return W

        def _gesperrt(self):
            """THERMOSTAT_SPERRE_V1 (30.12.2026): Sperrschalter und Sperren aus der Einrichtung -> Text oder None. Sie standen dort zur Wahl, und die App hob trotzdem an."""
            sz, t = self.g.get('schutz') or {}, self.uhr()
            fm = _zahl(sz.get('frische_min'))
            try:
                if sz.get('freigabe'):
                    w, u, tx = tg.bedingung(sz['freigabe'], self._werte, t, fm)
                    if not w:
                        return ('Sperrschalter nicht lesbar: %s -- eigene Soll-Temperatur' if u else 'aus von Hand: %s -- eigene Soll-Temperatur') % tx
                for s in sz.get('sperren') or []:
                    w, _u, tx = tg.bedingung(s, self._werte, t, fm)
                    if w:
                        return 'gesperrt: %s -- eigene Soll-Temperatur' % tx
            except tg._Fehler as e:   # noqa: SLF001 -- eine Sperre, die niemand lesen kann, hebt nicht an
                return 'Sperre unlesbar (%s) -- eigene Soll-Temperatur' % str(e)[:80]
            return None

        def _last_soll(self, soll):
            if self._heizt_nicht and soll.get('wort') == self.LAST_WORT:   # THERMOSTAT_SPERRE_V1: wer nicht anhebt, belegt am Hausanschluss keinen Platz und wartet auf keinen
                self._P().pop('last_sperre', None)
                return soll, None
            return Basis._last_soll(self, soll)

        @property
        def fremd_pause_s(self):   # HAND_EIN_V1 gilt nur der Waermepumpe
            return (self.hand_min() or 0.0) * 60.0

        def _betriebsart(self):
            e = (self.g.get('schalten') or {}).get('entity')
            return _state(self._werte, e) if isinstance(self._werte, dict) else None

        def lesen(self, zustand):
            r = Basis.lesen(self, zustand)
            b = self._betriebsart()
            if not WP_HA or self.G_fehler or b in ak.UNLESBAR:
                return r
            self._aus = b == 'off'
            self._nur_sperre = b in HEIZT_T
            self._heizt_nicht = self._gesperrt() if b in HEIZT_T else 'Thermostat ist aus -- die App stellt nichts' if self._aus else 'Thermostat heizt gerade nicht -- eigene Soll-Temperatur'
            if self._aus and not r.get('ok') and ak.ist_wert(self._werte, self.G['anheben'][0]['entity']) is None:   # aus nennen viele keine Soll-Temperatur: kein Fehler, der Merker bleibt
                self._ok = True
                return {'ok': True, 'wort': (zustand.get('zuletzt') or {}).get('wort'), 'roh': {'ist': self.ist_kurz()}, 'zweiter': None, 'hand': None,
                        'frist_tot': None, 'stellbar': self._fremd is None, 'grund': self._fremd, 'hinweise': []}
            return r

        def pruefe(self, wort, zusatz):
            """wie WpHaTeil.pruefe: abgelehnt wird nur, was noch nicht angehoben ist -- sonst gehen die Grundwerte hinaus (FREI_NEIN_V1)"""
            if self.G_fehler:
                return 'Thermostat fehlerhaft: %s' % '; '.join(self.G_fehler)[:200]
            self._frei_nein = None
            if self._heizt_nicht or self._last_ab():
                return None
            if wort != 'vorladen':
                rest = self._mindestlauf_rest()
                if rest > 0 and not (self._motor or self._abgelaufen or self._waechter_grund()):
                    return 'Mindestlauf: %s erst ab %s' % (wort, _hhmm(self.uhr() + rest))
                return None
            f = soll_werte(self.G, 'anheben', self._werte, self.basis_kanal(self._z or {}))[2] or self._waechter_grund()
            if f and self._an:
                self._frei_nein = f
                return None
            return f

        def _waechter_grund(self):
            g = Basis._waechter_grund(self)
            return g.replace('Waermepumpe', 'Soll-Temperatur', 1).replace('die Waermepumpe', 'Thermostate') if g else None

        def _absenken(self, zusatz, zustand):
            """URLAUB_ALLE_V1: die tiefere Soll-Temperatur aus dem Zusatz wert, auf den Schritt des Geraets aufgerundet und nie unter seinem Minimum; None, wenn sie nicht tiefer
            waere als seine eigene oder nicht zu lesen ist (dann bleibt die eigene)."""
            e, x = self.G['anheben'][0]['entity'], tg.absenken_wert(zusatz)
            b = _zahl(self.basis_kanal(zustand).get(e))
            b = ak.ist_wert(self._werte, e) if b is None else b
            if x is None or _zahl(b) is None:
                return None
            lo, _hi, st = _grenzen(self._werte, e)
            st = st if st > 0 else 0.5
            x = math.ceil((x if lo is None else max(x, lo)) / st - 1e-9) * st
            return round(x, 3) if x < b - TOL else None

        def entscheiden(self, soll, zustand):
            plan = bool(soll) and soll.get('quelle') == 'Absicht'
            wort = soll.get('wort') if plan else None
            if wort == 'absenken' and self._nur_sperre:   # THERMOSTAT_SPERRE_V1: die Sperre gilt gegen das Anheben; im Urlaub bleibt es abgesenkt
                self._heizt_nicht = None
            hebt = wort == 'vorladen' and not self._heizt_nicht
            self._tief = self._absenken(soll.get('zusatz') or {}, zustand) if wort == 'absenken' and not self._heizt_nicht else None
            self.G.pop('sperren', None)
            if self._tief is not None:
                self.G['sperren'] = [{'entity': self.G['anheben'][0]['entity'], 'wert': self._tief}]
            E = Basis.entscheiden(self, dict(soll, wort='frei' if hebt else 'gesperrt' if self._tief is not None else 'normal') if plan else soll, zustand)
            if self._aus:
                self._ziele, self._reihe, self._teile = {}, [], []
                E.update(soll={}, stufe=0)
                E['teile']['griffe'] = []
            if self._heizt_nicht:
                self._schutz_grund = E['grund'] = self._heizt_nicht
            elif self._teile and self._tief is not None:
                E['grund'] = 'Urlaub: Soll-Temperatur auf %.1f Grad gesenkt' % self._tief
            elif self._teile:
                e = self._reihe[0]
                b = _zahl(self.basis_kanal(zustand).get(e))
                b = ak.ist_wert(self._werte, e) if b is None else b
                E['grund'] = 'Soll-Temperatur angehoben: %.1f + %.1f Grad' % (b, self._ziele[e] - b)
            elif self._frei_nein:
                E['grund'] = self._schutz_grund = 'Anheben nicht mehr stellbar (%s) -- eigene Soll-Temperatur' % self._frei_nein
            elif not self._schutz_grund:
                E['grund'] = 'eigene Soll-Temperatur' if plan else 'keine frische Absicht -- eigene Soll-Temperatur'
            return E

        def _ist_aus(self):
            try:
                return ((self.ha.zustand((self.g.get('schalten') or {}).get('entity')) or {}).get('state')) == 'off'
            except Exception:   # noqa: BLE001
                return False

        def nachsorge(self, name, erg, d, ordner, rueckzug=False):   # aus bleibt unberuehrt -- der Merker bleibt, zurueckgestellt wird nach dem Einschalten
            return erg if self._aus else Basis.nachsorge(self, name, erg, d, ordner, rueckzug)

        def beenden(self, zustand):
            return {'ok': True, 'gesendet': [], 'text': 'Thermostat ist aus'} if self._ist_aus() else Basis.beenden(self, zustand)

        def stellt_hier(self, zustand):
            return {} if self._aus else Basis.stellt_hier(self, zustand)

    return ThermostatTeil


_KLASSE = []
_KLASSE_T = []


def ThermostatTeil(*a, **k):   # THERMOSTAT_V1
    if not _KLASSE_T:
        _KLASSE_T.append(_teil_klasse_thermostat())
    return _KLASSE_T[0](*a, **k)


def ist_thermostat_teil(dev):
    return bool(_KLASSE_T) and isinstance(dev, _KLASSE_T[0])


def WpHaTeil(*a, **k):
    if not _KLASSE:
        _KLASSE.append(_teil_klasse())
    return _KLASSE[0](*a, **k)


def ist_teil(dev):
    return bool(_KLASSE) and isinstance(dev, _KLASSE[0]) and not ist_thermostat_teil(dev)


def haus_sperrt(anlage_mod=None):
    """NETZ_NIE_V1: sagt der Plan an diesem Standort 'gesperrt', wo er die Waermepumpe nicht freigibt? Wie der Verteiler (ziel_wirksam, _ab_wp_wort). Wirft nie; unklar: nein."""
    try:
        if anlage_mod is None:
            from basis import anlage as anlage_mod
        return anlage_mod.ziel('netz_fuer_wp') in ('nie', 'nach_preis') and bool(anlage_mod.hat_platz('puffer'))
    except Exception:   # noqa: BLE001
        return False


def _aufnahme_w(anlage_mod=None):   # ANSCHLUSS_LAST_V1: elektrische Aufnahme im Lauf in W oder None
    try:
        if anlage_mod is None:
            from basis import anlage as anlage_mod
        x = _zahl(anlage_mod.kennwert('waermepumpe', 'aufnahme_kw'))
        return x * 1000.0 if x and x > 0 else None
    except Exception:   # noqa: BLE001
        return None


def _angaben(anlage_mod=None):   # LAUF_ANGABE_V1
    """-> {min_lauf_min, min_pause_min} aus den Angaben zum Haus; was fehlt oder kaputt ist, fehlt. Wirft nie."""
    r = {}
    for k in ('min_lauf_min', 'min_pause_min'):
        try:
            if anlage_mod is None:
                from basis import anlage as anlage_mod
            x = _zahl(anlage_mod.kennwert('waermepumpe', k))
            if x is not None:
                r[k] = x
        except Exception:   # noqa: BLE001
            pass
    return r


def rollen_holen(anlage_mod=None):
    """-> {netz: entity|None}. Wirft nie."""
    out = {}
    try:
        if anlage_mod is None:
            from basis import anlage as anlage_mod
    except Exception:
        anlage_mod = None
    for k, r in ROLLEN:
        try:
            out[k] = anlage_mod.ent(r) if anlage_mod is not None else None
        except Exception:
            out[k] = None
    return out


def lauf(g, ha, scharf=False, ordner=None, absicht=None, t=None, anlage_mod=None, teil=None, rueckzug=False):
    """WP_HA_V1: ein Lauf fuer die Waermepumpe ueber Griffe (statt treiber_geraet.geraet_lauf): Rahmen-Lauf + Nachsorge + Kanal. Wirft nie.
    THERMOSTAT_V1: ebenso fuer ein Geraet mit schalten.art thermostat."""
    from basis import treiber_geraet as tg
    th = ((g.get('schalten') or {}).get('art')) == ART_T   # THERMOSTAT_V1
    neu, passt, art = (ThermostatTeil, ist_thermostat_teil, ART_T) if th else (WpHaTeil, ist_teil, ART)
    ordner = ordner or rahmen.ordner_std()
    t = t or rahmen.jetzt()
    ap = absicht or rahmen.absicht_std()
    name = g.get('stellweg') or 'ding_%s' % g.get('id')
    d = os.path.join(ordner, rahmen._sauber_name(name))
    if teil is not None and passt(teil):
        dev = teil
    elif teil is not None:
        dev = neu(ha, g, name, uhr=teil.uhr, schlaf=teil.schlaf, mono=teil.mono, motor_ordner=teil.motor_ordner, max_s=teil.max_s)
    else:
        dev = neu(ha, g, name)
    dev.g0 = g
    dev.ablage = d
    dev.rollen = {} if th else rollen_holen(anlage_mod)
    if not th and strom_weg(g):   # FROST_STROM_V1
        try:
            from basis import anlage as an_
            dev.rollen['aussen'] = (anlage_mod or an_).ent('aussen.kessel_c')
        except Exception:   # noqa: BLE001 -- ohne Fuehler gilt die Vorhersage
            pass
    dev.haus_sperrt = not th and haus_sperrt(anlage_mod)
    try:
        dev.faktor_netz = anlage_mod.faktor('netz.w') if anlage_mod is not None and hasattr(anlage_mod, 'faktor') else None
    except Exception:
        dev.faktor_netz = None
    try:
        if th and not name.startswith('ding_'):
            raise ValueError('ein Thermostat hat seinen eigenen Stellweg, nicht %s' % name)
        if not th and name != STELLWEG:
            raise ValueError('eine Waermepumpe ueber Griffe steht am Stellweg %s, nicht %s' % (STELLWEG, name))
        sw = tg.stellweg_des_geraets(name, g, anlage_mod)
    except Exception as e:
        erg = {'fassung': FASSUNG, 'stellweg': name, 'treiber': tg.STELLER, 'stand': rahmen.iso(t), 'betrieb': 'schatten', 'meldungen': [],
               'status': 'FEHLER: Standort: %s -- stellt nichts' % rahmen.fehler_text(e, 120), 'soll': None, 'ist': None, 'geschrieben': False,
               'wuerde_schreiben': False, 'art': art}
        os.makedirs(d, exist_ok=True)
        rahmen._kanal(d, erg)
        return erg
    dev._normal_wort = sw['normal']['wort']
    hm = _zahl((g.get('schutz') or {}).get('hand_min'))
    sw['hand_pause_s'] = hm * 60.0 if hm is not None and hm >= 0 else HAND_PAUSE_S_VORGABE
    motor_aus = tg.motor_scharf_grund(name, not th)   # der Not-Aus laesst nur die Waermepumpe weiterlaufen, ein Thermostat geht auf seinen Grundwert
    dev.motor_sofort = tg.motor_sofort(name, not th)
    if motor_aus:
        sw['nicht_scharf'] = 'Motor: %s' % motor_aus
    a, _ga = rahmen.absicht_lesen(ap, t)
    if not th:
        a, _ga = dev.vorrang(a, _ga, t)   # WP_STEHT_V1
    zl = rahmen.soll_aus_absicht(a, name, t)[0] if a is not None else None
    dev._zeile = zl.get('ab') if zl else None
    dev.fehlt_normal = True   # THERMOSTAT_V1, FEHLT_FREI_V1 (Zweitpruefer 3 C1): fehlt es im Plan, gilt der Grundwert -- sonst bliebe die Waermepumpe gesperrt oder angehoben
    dev.umfeld = {}
    dev.uebernahme = tg._darf_vorab(name, scharf, sw, d, anlage_mod, sw)
    dev._ohne_absicht = zl is None
    dev.anschluss = tg.anschluss_lage(ha, anlage_mod, t) if dev.uebernahme else None   # ANSCHLUSS_LAST_V1
    dev.angaben = _angaben(anlage_mod) if not th else None
    dev.aufnahme_w = _aufnahme_w(anlage_mod) if (dev.anschluss or dev.haus_sperrt) and not th else None
    vor_ = rahmen.json_lesen(os.path.join(d, 'kanal.json'))[0] if not th else None   # GERAET_AUS_V1: seit wann
    erg = rahmen.lauf(name, dev, scharf, sw, dev.schutz(), ordner, ap, t, None, anlage_mod)
    try:
        erg = dev.nachsorge(name, erg, d, ordner, rueckzug)
    except Exception as e:
        erg['status'] = 'FEHLER: Nachsorge: %s (Lauf: %s)' % (rahmen.fehler_text(e, 100), str(erg.get('status'))[:100])
    erg = ak.kanal_fertig(dev, d, erg)
    try:   # die Felder, die fuer die Waermepumpe anders heissen (art, kann) -- derselbe Kanal, einmal neu geschrieben
        erg['art'] = art
        erg['fassung_wp'] = FASSUNG
        if not th:   # WAERME_FEHLT_V1
            erg['sperre_steht'] = dev.sperre_steht(erg.get('basis'), erg.get('stellt_hier'))
            if erg['sperre_steht'] is True:   # WORT_WAHR_V1: das Wort der Anzeige -- aus der Stufe (Zahl der Griffe) wuerde 'laeuft'
                erg['wort'] = 'gesperrt'
            aus_ = dev.am_geraet_aus(erg.get('stellt_hier'))   # GERAET_AUS_V1: Leser Anzeige (motor, gesicht) und motor/waechter.py
            alt_ = vor_.get('am_geraet_aus') if isinstance(vor_, dict) else None
            alt_ = alt_ or (vor_.get('geraet_aus_merk') if isinstance(vor_, dict) else None)
            erg['am_geraet_aus'] = (alt_ if isinstance(alt_, str) and alt_ else rahmen.iso(t)) if aus_ else None
            erg['geraet_aus_merk'] = alt_ if not aus_ and isinstance(alt_, str) and dev.aus_unklar() else None   # sie war aus und ist gerade nicht lesbar: der Plan (WP_GERAET_AUS_V1) laesst sie weiter aus
            if aus_:
                erg['wort'], erg['grund'] = 'aus', AM_GERAET_AUS
        erg.pop('fassung_akku', None)
        erg['kann'] = [n for n in GRIFFE if n in dev.G]
        st_ = str(erg.get('status'))
        if not th and erg.get('hand_bis') and not erg.get('weg_min') and dev._P().get('hand_ein'):   # HAND_EIN_V1
            erg['grund'] = 'von Hand %s -- gilt bis %s' % (dev._P()['hand_ein'], str(erg['hand_bis'])[11:16])
        if th and dev._E is None and st_.startswith(('PAUSE', 'ABGELEHNT')):   # THERMOSTAT_V1: der Grund fuer die Bewohner
            erg['grund'] = ('Soll-Temperatur verstellt, waehrend die App aus war -- die App wartet' if erg.get('weg_min') else 'Soll-Temperatur von Hand verstellt -- die App wartet') if st_.startswith('PAUSE') else 'Anheben wartet -- eigene Soll-Temperatur'
        rahmen._kanal(d, erg)
    except Exception as e:
        erg.setdefault('meldungen', []).append('Kanal WP: %s' % rahmen.fehler_text(e, 100))
    return erg


# ---------------- Selbsttest ----------------
class _Ha(ak._Ha):
    """die HA-Attrappe des Akkus + climate/water_heater.set_temperature (Attribut temperature) + Alter je Entity (alt {eid: s})"""

    def __init__(self, t):
        ak._Ha.__init__(self, t)
        self.alt = {}

    def zustand(self, eid):
        z = ak._Ha.zustand(self, eid)
        if isinstance(z, dict) and eid in self.alt:
            iso_ = dt.datetime.fromtimestamp(self.t - self.alt[eid], dt.timezone.utc).isoformat()
            z['last_changed'] = z['last_updated'] = iso_
        return z

    def dienst(self, domain, dienst, daten):
        if dienst != 'set_temperature':
            return ak._Ha.dienst(self, domain, dienst, daten)
        if self.weg:
            raise ConnectionRefusedError(111, 'Connection refused')
        eid = daten.get('entity_id')
        self.log.append((domain, dienst, json.dumps(daten, sort_keys=True)))
        if eid not in self.z or eid.split('.', 1)[0] != domain or domain not in ak.SOLL_DOMAINS:
            raise IOError('HTTP 400: %s' % eid)
        if eid not in self.klebt:
            self.z[eid]['attributes']['temperature'] = float(daten['temperature'])
        return '[]'


class _Anlage(object):
    def __init__(self, steller='ha_profil', rollen=None):
        self.st = steller
        self.R = rollen if rollen is not None else {'netz.w': 'sensor.t_netz'}

    def stellweg(self, name):
        return {'name': name, 'platz': 'waermepumpe', 'steller': self.st, 'normal': {'wort': 'normal', 'zusatz': {}, 'text': 'normal'},
                'schutz': [{'name': n, 'text': n} for n in SCHUTZ]}

    def nicht_scharf(self):
        return {}

    def ent(self, r):
        if r not in self.R:
            raise KeyError(r)
        return self.R[r]


def _geraet(sperren=True):
    G = {'anheben': [{'entity': 'climate.t_wp', 'plus': 3}, {'entity': 'water_heater.t_ww', 'wert': 55}]}
    if sperren:
        G['sperren'] = [{'entity': 'select.t_modus', 'wert': 'standby'}]
    return {'fassung': 'GERAET_V1', 'id': 'wp', 'stellweg': 'sg_ready', 'name': 'Waermepumpe', 'schalten': {'art': 'wp', 'griffe': G},
            'schutz': {'ablauf_s': 900, 'min_lauf_min': 30}}


def _welt(t):
    h = _Ha(t)
    h.setze('climate.t_wp', 'heat', temperature=21, min_temp=10, max_temp=30, target_temp_step=0.5, current_temperature=20.5)
    h.setze('water_heater.t_ww', 'heat_pump', temperature=48, min_temp=40, max_temp=60)
    h.setze('select.t_modus', 'auto', options=['auto', 'standby'])
    h.setze('sensor.t_netz', -800, unit_of_measurement='W')
    return h


def _absicht(pfad, t, wort, zusatz=None):
    ab = dt.datetime.fromtimestamp(t - (t % 900), dt.timezone.utc).astimezone()
    z = {'ab': rahmen.iso(ab), 'bis': rahmen.iso(ab + dt.timedelta(minutes=15)), 'wort': wort, 'zusatz': zusatz or {}, 'grund': {'text': 'test'}}
    a = {'fassung': rahmen.ABSICHT_FASSUNG, 'verteiler': 'TEST', 'stand': rahmen.iso(dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone()),
         'status': 'OK', 'plan_status': 'OK', 'stellwege': {'sg_ready': {'platz': 'waermepumpe', 'status': 'OK', 'zeilen': [z],
                                                                          'zusatz': {'startschranke_c': 30.0}}}}
    rahmen.atomar(pfad, a)


class Probelauf(object):
    """der echte Treiber an der HA-Attrappe, Minute fuer Minute, mit seiner echten kanal.json: fuer den Selbsttest hier und den der Leser (motor/waechter.py)"""

    def __init__(self, ordner, geraet=None, netz_w=500):
        from basis import treiber_geraet as tg
        self.o, self.g, self.h, self.an, self.tg = ordner, geraet or _geraet(), _welt(1798714860.0), _Anlage(), tg
        self.mo, self.tr = os.path.join(ordner, 'motor'), os.path.join(ordner, 'treiber')
        os.makedirs(os.path.join(self.mo, 'lauf')); os.makedirs(os.path.join(self.tr, 'sg_ready'))
        open(os.path.join(self.tr, 'sg_ready', rahmen.MARKER), 'w').close()
        self.h.setze('sensor.t_netz', netz_w, unit_of_measurement='W')

    def minuten(self, n, wort, zusatz=None, schutz=True, plan=True):
        """n Laeufe im Abstand einer Minute -> der Kanal, wie er nach dem letzten auf der Platte steht"""
        alt, env = (self.tg.motor_scharf_grund, self.tg.motor_sofort), os.environ.get(rahmen.MOTOR_ORDNER_ENV)
        self.tg.motor_scharf_grund, self.tg.motor_sofort = (lambda n_, wp=False: None), (lambda n_, wp=False: False)
        os.environ[rahmen.MOTOR_ORDNER_ENV] = self.mo
        try:
            for _ in range(n):
                self.h.t += 60
                t = dt.datetime.fromtimestamp(self.h.t, dt.timezone.utc).astimezone()
                rahmen.atomar(os.path.join(self.mo, 'lauf', 'zustand.json'), {'laeuft': True, 'um': rahmen.iso(t)})
                wj = os.path.join(self.tr, 'waechter.json')
                if schutz:
                    rahmen.atomar(wj, {'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen.iso(t), 'wp': WAECHTER_WP, 'modus': WAECHTER_MODUS})
                elif os.path.exists(wj):
                    os.remove(wj)
                ap = os.path.join(self.o, 'absicht.json')
                if plan:
                    _absicht(ap, self.h.t, wort, zusatz)
                lauf(self.g, self.h, True, self.tr, ap, t, self.an, teil=WpHaTeil(self.h, self.g, 'sg_ready', uhr=self.h.uhr, schlaf=self.h.schlaf, mono=self.h.uhr, motor_ordner=self.mo))
        finally:
            self.tg.motor_scharf_grund, self.tg.motor_sofort = alt
            os.environ.pop(rahmen.MOTOR_ORDNER_ENV, None)
            if env is not None:
                os.environ[rahmen.MOTOR_ORDNER_ENV] = env
        return rahmen.json_lesen(os.path.join(self.tr, 'sg_ready', 'kanal.json'))[0]


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/wp_ha_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest', 'mutanten'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'wp_ha', name)


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(__getattr__('selbsttest')())
    if '--mutanten' in sys.argv:
        sys.exit(__getattr__('mutanten')())
    print(__doc__)
    sys.exit(2)
