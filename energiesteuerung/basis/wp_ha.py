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
  mindestlauf          ein angehobener Lauf haelt min_lauf_min (schutz.min_lauf_min, sonst MIN_LAUF_MIN_VORGABE; ohne frische Absicht hoechstens
                       MIN_LAUF_OHNE_ABSICHT_MIN): gesperrt/normal davor -> ABGELEHNT mit Uhrzeit, ausser der Netz-Stopp ist faellig.
  totmann_schalter     gilt_bis vorbei -> Grundwerte (nach dem Mindestlauf); der Herzschlag je Wert (schutz.ablauf_s, Vorgabe 900 s) wie am Akku.
Waechter (WP_WAECHTER_V1): Integrations-Werte laufen nie von selbst ab -- anheben und sperren nur, solange <ordner>/waechter.json frisch ist und
  wp WP_SCHUTZ_V1 traegt (die Integration stellt ohne App jede eigene Entity auf ihren Grundwert, GESICHT WP_SCHUTZ_V1); sonst ABGELEHNT.
NETZ_NIE_V1 (24.12.2026, HAUSREGELN Luecke 3): wo der Plan die Waermepumpe sperrt, wenn er sie nicht freigibt (Puffer da, Ziel netz_fuer_wp nicht grundbedarf), genuegen die
  Grundwerte nach dem Netz-Stopp nicht: sie regelte selbst und naehme den Strom weiter aus dem Netz. Dort folgt auf den Netz-Stopp sperren -- frueher als min_lauf_min nach dem
  Start stehen so lange die Grundwerte (der Verdichter laeuft zu Ende) -- und nach der Sperre startet sie erst wieder nach schutz.pause_min (MIN_PAUSE_MIN_VORGABE). Ebenso
  sperrt sie, waehrend ein Start auf Sonne wartet (sonst stuende dort der Grundwert, wenn vorher nichts gesperrt war). netz_erlaubt oder ohne Griff sperren: wie bisher.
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
NETZ_NIE = True   # NETZ_NIE_V1. Rueckweg: sed -i 's/^NETZ_NIE = True/NETZ_NIE = False/' basis/wp_ha.py -> nach dem Netz-Stopp gelten wieder die Grundwerte
NETZ_QUELLE = 'Netz-Stopp'
LAST_QUELLE = 'Hausanschluss'   # ANSCHLUSS_LAST_V1
EIGEN_HOECHSTENS_W = 4000.0   # mehr rechnet die App einer Waermepumpe ohne Angabe und ohne Zaehler nicht als eigenen Verbrauch an
LAST_VERSUCH_S = 7200.0   # so lange haelt die Grenze am Hausanschluss sie hoechstens am Stueck: dann darf sie anlaufen, vielleicht zieht sie weniger als angegeben
START_GILT_S = 180.0   # so lange gilt ein beschlossener Start: Sperre loesen, ansagen, anheben im Minutentakt
AUFNAHME_W_VORGABE = 2000.0   # ANSCHLUSS_LAST_V1: ohne die Angabe Aufnahme im Lauf
TOL = 1e-6
WP_GRENZE = True   # WP_GRENZE_V1 (22.12.2026): plus geht hoechstens bis an die Grenze des Geraets. Rueckweg: sed -i 's/^WP_GRENZE = True/WP_GRENZE = False/' basis/wp_ha.py -> ragt es darueber, wird abgelehnt


def ist_wp_ha(g):
    sch = (g or {}).get('schalten') if isinstance((g or {}).get('schalten'), dict) else {}
    return sch.get('art') == ART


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


def netz_w(W, eid, faktor, jetzt):
    """-> (W mit > 0 Bezug, None) | (None, grund). Einheit nach unit_of_measurement (W, kW, MW; ohne: W), Alter aus last_reported/last_updated
    (toter Wert gilt nie als 0). Rein."""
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
    u = (z.get('attributes') or {}).get('unit_of_measurement') or 'W'
    if u != 'W':
        try:
            from basis import norm
            w = norm.umrechnen(w, u, 'W')
        except Exception:
            return None, 'Netzleistung %s: Einheit %s nicht in W umrechenbar' % (eid, u)
    return w * (faktor or 1), None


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

        def _min_lauf_s(self):
            ml = _zahl((self.g.get('schutz') or {}).get('min_lauf_min'))
            if isinstance((self.g.get('schutz') or {}).get('min_lauf_min'), dict):
                ml = _zahl(self.g['schutz']['min_lauf_min'].get('vorgabe'))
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
            w, gn = netz_w(self._werte, self.rollen.get('netz'), getattr(self, 'faktor_netz', None) or 1, t)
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

        def sperre_steht(self, basis, stellt_hier):
            """haelt die App die Waermepumpe gerade gesperrt? Jede Setzung von sperren steht am Geraet, mindestens eine davon von uns -- auch solange ein Start wartet, die Hand pausiert oder
            ein Lauf misslingt. Leser: motor/waechter.py (WAERME_FEHLT_V1). Wirft nie."""
            try:
                Z = soll_werte(self.G, 'sperren', self._werte, basis)[0]
                return all(_gleich(ak.ist_wert(self._werte, e), x) for e, x in Z.items()) and bool(set(Z) & set(stellt_hier or {}))
            except Exception:
                return False

        def am_geraet_aus(self, stellt_hier):
            """GERAET_AUS_V1 (P1-B33): hat jemand anders die Waermepumpe am Geraet ausgeschaltet? Jede Setzung von sperren steht, keine davon ist von uns. Nur mit festen
            Werten (eine um 5 Grad tiefere Soll-Temperatur ist kein Aus) und nur, wo die App sie nicht selbst mit anheben wieder einschaltet. Wirft nie."""
            try:
                L = self.G.get('sperren') or []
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
                return bool(self._fremd) or not self._werte or any(ak.ist_wert(self._werte, ak.schluessel(s)) in ak.UNLESBAR for s in self.G.get('sperren') or [])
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
            self._heizt_nicht = None   # Text, wenn nicht angehoben wird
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

        def _betriebsart(self):
            e = (self.g.get('schalten') or {}).get('entity')
            return _state(self._werte, e) if isinstance(self._werte, dict) else None

        def lesen(self, zustand):
            r = Basis.lesen(self, zustand)
            b = self._betriebsart()
            if not WP_HA or self.G_fehler or b in ak.UNLESBAR:
                return r
            self._aus = b == 'off'
            self._heizt_nicht = None if b in HEIZT_T else 'Thermostat ist aus -- die App stellt nichts' if self._aus else 'Thermostat heizt gerade nicht -- eigene Soll-Temperatur'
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


def _selbsttest_netz_nie(chk):   # NETZ_NIE_V1: wo der Plan sperrt, folgt auf den Netz-Stopp die Sperre, nicht der Grundwert
    import shutil
    T = tempfile.mkdtemp()

    class Haus(_Anlage):
        z, puffer = 'nie', True

        def ziel(self, _n):
            return self.z

        def hat_platz(self, _p):
            return self.puffer
    n_, F = [0], {'netz_erlaubt': False}
    try:
        def neu(netz, geraet=None, **k):
            n_[0] += 1
            p = Probelauf(os.path.join(T, str(n_[0])), geraet=geraet, netz_w=netz)
            p.an = Haus()
            for a, b in k.items():
                setattr(p.an, a, b)
            return p
        netz = lambda p, x: p.h.setze('sensor.t_netz', x, unit_of_measurement='W')
        modus, soll_c = lambda p: p.h.z['select.t_modus']['state'], lambda p: p.h.z['climate.t_wp']['attributes']['temperature']

        def bis(p, wert, wort='frei', zusatz=F, hoechstens=90):   # Minuten, bis der Schalter so steht
            for i in range(1, hoechstens + 1):
                p.minuten(1, wort, zusatz)
                if modus(p) == wert:
                    return i
        p = neu(-3000); p.minuten(40, 'frei', F); netz(p, 800); a = bis(p, 'standby')
        chk('NETZ_NIE: nach dem Mindestlauf kommt Strom aus dem Netz -> nach zwei Minuten nicht mehr angehoben, gleich danach gesperrt (%s min)' % a, a in (3, 4) and soll_c(p) == 21.0)
        netz(p, -3000); k = p.minuten(5, 'frei', F); b = bis(p, 'auto')
        chk('NETZ_NIE: die Sonne ist sofort zurueck -> erst nach 30 min Pause wieder frei (%s, %s min)' % (k['status'][:60], b), 'Pause bis' in k['status'] and k.get('sperre_steht') is True and b is not None and 23 <= b <= 27)
        p.minuten(3, 'frei', F); chk('NETZ_NIE: ... und dann laeuft sie an', soll_c(p) == 24.0)
        p = neu(-3000); p.minuten(5, 'frei', F); netz(p, 800); p.minuten(4, 'frei', F); vor = (soll_c(p), modus(p)); k = p.minuten(1, 'gesperrt'); vor2 = modus(p); a = bis(p, 'standby')
        chk('NETZ_NIE: im Mindestlauf nur nicht mehr angehoben, auch der Plan sperrt nicht vorher (%s, %s, noch %s min)' % (vor, k['status'][:50], a), vor == (21.0, 'auto') and vor2 == 'auto' and 'Mindestlauf' in k['status'] and a is not None and 18 <= a <= 24)
        def nach_test(geraet=None, vor=64, sonne=False, wort='frei', test=True, aus=30, p=None):   # TEST_LAUF_V1: aus = Minuten Pause im Test -> (Minuten vom Freigeben bis zur Sperre, Status davor)
            p = p or neu(-3000, geraet=geraet); p.minuten(vor, 'frei', F); tj = os.path.join(p.tr, 'sg_ready', 'test.json')
            for i in range(aus if test else 0):
                rahmen.atomar(tj, {'fassung': 'STELLWEG_TEST_V1', 'stellweg': 'sg_ready', 'bis': rahmen.iso(dt.datetime.fromtimestamp(p.h.t + 660, dt.timezone.utc))})
                if i == 0:
                    p.h.setze('select.t_modus', 'standby', options=['auto', 'standby'])
                p.minuten(1, 'frei', F)
            if test:
                p.h.setze('select.t_modus', 'auto', options=['auto', 'standby']); os.remove(tj)
            if not sonne:
                netz(p, 800)
            return bis(p, 'standby', wort), p
        L_ = [(v, w_, x, nach_test(vor=v, wort=w_, sonne=x)[0]) for v in (60, 64, 68, 71, 73) for w_, x in (('frei', False), ('gesperrt', False), ('gesperrt', True))]
        chk('TEST_LAUF_V1: nach dem Schalt-Test (aus, Pause, wieder frei) haelt weder Netzstrom noch der Plan sie vor dem Mindestlauf an (%s)' % [x[3] for x in L_], all(x[3] is not None and 30 <= x[3] <= 46 for x in L_))
        for an_ in ('off', 'on'):
            g_ = _geraet(); g_['schalten']['griffe'] = {'anheben': [{'entity': 'select.t_modus', 'wert': 'auto'}], 'sperren': [{'entity': 'select.t_modus', 'wert': 'standby'}]}
            p = neu(-3000, geraet=g_); p.h.setze('select.t_modus', 'auto' if an_ == 'on' else 'standby', options=['auto', 'standby'])
            a_ = nach_test(p=p)[0]
            chk('TEST_LAUF_V1: ein Schalter, vorher %s: Netzstrom haelt sie danach an wie sonst auch (%s)' % (an_, a_), a_ is not None and (a_ == 3 if an_ == 'off' else 30 <= a_ <= 46))
            p = neu(-3000, geraet=g_); p.h.setze('select.t_modus', 'auto' if an_ == 'on' else 'standby', options=['auto', 'standby'])
            a_ = nach_test(p=p, sonne=True)[0]
            chk('TEST_LAUF_V1: ein Schalter, vorher %s, die Sonne scheint: sie laeuft nach dem Test einfach weiter (%s)' % (an_, a_), a_ is None)
        a_, p = nach_test(sonne=True)
        chk('TEST_LAUF_V1: scheint die Sonne weiter, laeuft sie nach Plan weiter, und spaeter gilt der Test nicht mehr (%s)' % a_, a_ is None and soll_c(p) == 24.0 and bis(p, 'standby', 'gesperrt') <= 16)
        for z_ in ('nie', 'nach_preis', 'grundbedarf'):
            p = neu(-3000, z=z_); p.minuten(5, 'frei', F); netz(p, 800); a_ = bis(p, 'standby', 'gesperrt')
            chk('LAUF_BLEIBT_V1: %s, nach fuenf Minuten Wolke, und der Plan sperrt im selben Augenblick -> nicht mehr angehoben, gesperrt erst nach dem Mindestlauf (%s min)' % (z_, a_), a_ is not None and 22 <= a_ <= 27)
        chk('TEST_LAUF_V1: ohne Test bleibt es bei der alten Regel (%s)' % nach_test(test=False)[0], nach_test(test=False)[0] in (3, 4))
        for f_, x_ in ((F, 800), (dict(F, schwelle_w=1879), 2000)):   # LAUF_KLAR_V1 (Haus last, 24.12.2026: "Startet noch nicht: -2000 W uebrig" an der laufenden Pumpe)
            p = neu(-3000); p.minuten(5, 'frei', f_); netz(p, x_); k = p.minuten(6, 'frei', f_)
            chk('LAUF_KLAR_V1: der Verdichter laeuft nach dem Netz-Stopp zu Ende -> der Grund sagt Mindestlauf, nicht Start wartet (%s)' % k['status'][:90],
                (soll_c(p), modus(p)) == (21.0, 'auto') and k['status'].startswith('ABGELEHNT: Mindestlauf: frei erst ab'))
        p = neu(-3000); p.minuten(5, 'frei', F); netz(p, 800); p.minuten(4, 'frei', F); netz(p, -3000); p.minuten(4, 'frei', F); vor = soll_c(p); netz(p, 800); a = bis(p, 'standby')
        chk('NETZ_NIE: die Sonne kommt im Mindestlauf zurueck -> gleich wieder angehoben, ohne Pause, und er zaehlt ab dem ersten Start (%s, %s min)' % (vor, a), vor == 24.0 and a is not None and 14 <= a <= 20)
        p = neu(500); a = bis(p, 'standby'); k = p.minuten(60, 'frei', F); netz(p, -3000); b = bis(p, 'auto')
        chk('NETZ_NIE: ein Start wartet auf Sonne -> gesperrt statt Grundwert, ohne Pause frei, sobald sie da ist (%s, %s min)' % (a, b), a in (1, 2) and k.get('sperre_steht') is True and b == 1)
        p = neu(-3000); p.minuten(40, 'frei', F); p.h.z['sensor.t_netz']['state'] = 'unavailable'; a = bis(p, 'standby')
        chk('NETZ_NIE: Netzleistung nicht lesbar -> gesperrt (%s min)' % a, a in (1, 2))
        p = neu(500, z='nach_preis'); a = bis(p, 'standby'); p.minuten(3, 'frei', {'netz_erlaubt': True})
        chk('NETZ_NIE: nach Preis ebenso, aber mit erlaubtem Netzstrom laeuft sie', a in (1, 2) and modus(p) == 'auto' and soll_c(p) == 24.0)
        for t_, k_ in (('Grundbedarf', {'z': 'grundbedarf'}), ('ohne Puffer', {'puffer': False}), ('ohne Griff sperren', {'geraet': _geraet(False)})):
            p = neu(-3000, **k_); p.minuten(40, 'frei', F); netz(p, 800); p.minuten(20, 'frei', F)
            chk('NETZ_NIE: %s -> der Grundwert wie bisher' % t_, (modus(p), soll_c(p)) == ('auto', 21.0))
        p = neu(500); p.minuten(5, 'frei', F); p.minuten(1, 'frei', F, schutz=False)
        chk('NETZ_NIE: ohne Schutz in Home Assistant haelt keine Sperre', modus(p) == 'auto')
        p = neu(-3000); p.h.setze('select.t_modus', 'standby', options=['auto', 'standby']); netz(p, 500); k = p.minuten(20, 'frei', F)
        chk('NETZ_NIE: der Mensch hat sie ausgeschaltet -> bleibt seine Stellung (%s)' % k.get('wort'), k.get('wort') == 'aus' and not k['stellt_hier'])
        S = {'schalter': NETZ_NIE}
        try:
            globals()['NETZ_NIE'] = False; p = neu(500); p.minuten(10, 'frei', F); S['aus'] = modus(p)
        finally:
            globals()['NETZ_NIE'] = S['schalter']
        chk('NETZ_NIE: Rueckweg', S['aus'] == 'auto')
    finally:
        shutil.rmtree(T, ignore_errors=True)


def _selbsttest_last(chk):   # ANSCHLUSS_LAST_V1: die Grenze am Hausanschluss an der Waermepumpe und am Thermostaten
    import shutil
    from basis import anschluss
    T = tempfile.mkdtemp()

    class Haus(_Anlage):
        z, puffer, kw = 'grundbedarf', True, 10.0

        def ziel(self, _n):
            return self.z

        def hat_platz(self, _p):
            return self.puffer

        def einstellung(self, _k):
            return self.kw, 'app'

        def faktor(self, _r):
            return 1

        def kennwert(self, _p, n):
            return {'aufnahme_kw': 3.0}.get(n)
    n_, F = [0], {'netz_erlaubt': True}
    try:
        def neu(netz, geraet=None, **k):
            n_[0] += 1
            p = Probelauf(os.path.join(T, str(n_[0])), geraet=geraet, netz_w=netz)
            p.an = Haus()
            for a, b in k.items():
                setattr(p.an, a, b)
            return p
        netz = lambda p, x: p.h.setze('sensor.t_netz', x, unit_of_measurement='W')
        modus, soll_c = lambda p: p.h.z['select.t_modus']['state'], lambda p: p.h.z['climate.t_wp']['attributes']['temperature']

        def bis(p, wort, x, hoechstens=60):
            for i in range(1, hoechstens + 1):
                k = p.minuten(1, wort, F)
                if x(p):
                    return i, k
            return None, k
        sperrt, laeuft = lambda p: modus(p) == 'standby', lambda p: soll_c(p) == 24.0
        p = neu(9000); p.minuten(5, 'frei', F); k = p.minuten(1, 'frei', F)
        chk('ANSCHLUSS_LAST: 9 kW im Haus, 3 kW dazu waeren zu viel -> der Start wartet, sie bleibt auf dem Grundwert (%s)' % k.get('grund'),
            (modus(p), soll_c(p)) == ('auto', 21.0) and 'Hausanschluss' in str(k.get('grund')))
        netz(p, 6000); a = bis(p, 'frei', laeuft)[0]
        chk('ANSCHLUSS_LAST: ... passt sie hinein, laeuft sie an (%s min)' % a, a == 1)
        p.minuten(5, 'frei', F); netz(p, 11500); a, k = bis(p, 'frei', sperrt)
        chk('ANSCHLUSS_LAST: 11,5 kW im Haus -> nach gut einer Minute gesperrt, auch im Mindestlauf, wenn sonst nichts geht (%s min, %s)' % (a, k.get('grund')),
            a in (2, 3) and soll_c(p) == 21.0 and 'Hausanschluss ausgelastet' in str(k.get('grund')))
        netz(p, 500); a, k = bis(p, 'frei', laeuft)
        chk('ANSCHLUSS_LAST: danach eine Viertelstunde Pause (%s min)' % a, a in (15, 16, 17) and modus(p) == 'auto')
        p = neu(500); p.minuten(3, 'frei', F); netz(p, 11500); a = bis(p, 'gesperrt', sperrt)[0]
        chk('ANSCHLUSS_LAST: will der Plan sie ohnehin sperren, bleibt es dabei (%s min)' % a, a in (1, 2, 3))
        p = neu(11500)
        for a in range(1, 6):
            p.minuten(1, 'frei', {'netz_erlaubt': False})
            if sperrt(p):
                break
        chk('ANSCHLUSS_LAST: auch waehrend ihr Start auf Sonne wartet, laeuft sie auf dem Grundwert von selbst -> gesperrt (%s min)' % a, sperrt(p) and a in (2, 3))
        p = neu(11500); a, k = bis(p, 'normal', sperrt)
        chk('ANSCHLUSS_LAST: auch auf dem Grundwert regelt sie selbst -> gesperrt (%s min)' % a, a in (2, 3))
        p = neu(500, z='nie'); p.minuten(3, 'frei', F); netz(p, 11500); bis(p, 'frei', sperrt); netz(p, -5000); a = bis(p, 'frei', laeuft)[0]
        chk('ANSCHLUSS_LAST: wo der Plan sperrt, gilt die Pause der Waermepumpe von 30 min (%s min)' % a, a in (30, 31, 32))
        # ab dem Loesen der Sperre zieht sie selbst Strom; w = was sie dann zieht, haus = alles andere
        def lebt(p, minuten, wort, zus, haus, w=3000.0):
            s_ = ''
            for i in range(minuten):
                x = haus(i) if callable(haus) else haus
                netz(p, x + (0.0 if sperrt(p) else w))
                p.minuten(1, wort, zus)
                s_ += '-' if sperrt(p) else 'A' if laeuft(p) else 'g'
            return s_
        N = {'netz_erlaubt': False, 'schwelle_w': 2500}
        from basis import treiber_geraet as tg
        tg.ANSAGE = True   # mit der Minute zwischen Ansage und Anheben, um die es hier geht
        p = neu(500, z='nie', kw=0); lebt(p, 20, 'gesperrt', {}, 500.0); a = lebt(p, 60, 'frei', N, -3500.0)
        chk('NETZ_NIE: zieht sie schon Strom, bevor sie angehoben ist, zaehlt das nicht gegen ihren eigenen Start (%s)' % a, a == 'g' + 'A' * 59)
        p = neu(9500, z='nie'); lebt(p, 20, 'gesperrt', {}, 6500.0); a = lebt(p, 40, 'frei', F, 6500.0)
        chk('ANSCHLUSS_LAST: ... und am Hausanschluss auch nicht: 6,5 + 3 kW passen (%s)' % a, a.endswith('A' * 30))
        gm = _geraet(False); gm['schalten']['griffe'] = {'anheben': [{'entity': 'climate.t_wp', 'plus': 3}], 'sperren': [{'entity': 'climate.t_wp', 'wert': 'off'}]}
        aus_ = lambda p: p.h.z['climate.t_wp']['state'] == 'off'

        def lebt_m(p, minuten, wort, zus, haus):
            s_ = ''
            for i in range(minuten):
                netz(p, haus + (0.0 if aus_(p) else 3000.0)); p.minuten(1, wort, zus)
                s_ += '-' if aus_(p) else 'A' if laeuft(p) else 'g'
            return s_
        for zus, haus, kw in ((N, -3500.0, 0), (F, 6500.0, 10.0)):
            p = neu(500, geraet=gm, z='nie', kw=kw); p.h.z['climate.t_wp']['attributes']['hvac_modes'] = ['off', 'heat']; lebt_m(p, 20, 'gesperrt', {}, haus); a = lebt_m(p, 40, 'frei', zus, haus)
            chk('NETZ_NIE/ANSCHLUSS_LAST: gesperrt ueber die Betriebsart, erst einschalten, dann anheben: ein Anlauf (%s kW Grenze, %s)' % (kw, a), a == 'gg' + 'A' * 38)
        p = neu(500, z='nie', kw=0); lebt(p, 20, 'gesperrt', {}, 500.0); lebt(p, 1, 'frei', N, -3500.0); a = lebt(p, 70, 'frei', N, 1500.0)
        chk('NETZ_NIE: Wolke gleich nach dem Beschluss: nicht angehoben, Mindestlauf zu Ende, dann gesperrt (%s)' % a, 'A' not in a and 26 <= a.index('-') <= 31 and set(a[a.index('-'):]) == {'-'})
        p = neu(500, z='nie', kw=0); lebt(p, 20, 'gesperrt', {}, 500.0); a = ''.join(lebt(p, 1, 'frei', N, -7000.0 if i % 11 == 0 else 1500.0) for i in range(120))
        chk('NETZ_NIE: alle elf Minuten kurz Sonne: der Mindestlauf beginnt nicht jedes Mal neu, gesperrt wird trotzdem (%s)' % a, a.count('-') >= 50 and 'g' * 34 not in a)
        p = neu(500, z='nie', kw=0); lebt(p, 20, 'gesperrt', {}, 500.0); lebt(p, 1, 'frei', N, -3500.0); lebt(p, 90, 'normal', {}, 500.0); lebt(p, 3, 'frei', N, 500.0); a = lebt(p, 6, 'frei', N, -6000.0)
        chk('NETZ_NIE: ein alter Beschluss zaehlt nach einer anderen Vorgabe nicht mehr (%s)' % a, a.endswith('AA'))
        p = neu(500, z='nach_preis'); lebt(p, 5, 'frei', F, 500.0); lebt(p, 6, 'frei', F, 12000.0); lebt(p, 130, 'gesperrt', {}, 9000.0); a = lebt(p, 20, 'frei', F, 9000.0)
        chk('ANSCHLUSS_LAST: nach einer Sperre des Plans gilt die Grenze sofort wieder (%s)' % a, set(a) == {'-'})
        p = neu(500, z='nie', kw=0); lebt(p, 20, 'gesperrt', {}, 500.0); p.h.klebt.add('climate.t_wp'); a = lebt(p, 60, 'frei', N, -3500.0)
        chk('NETZ_NIE: nimmt sie das Anheben nicht an, taktet sie trotzdem nicht (%s)' % a, a.count('g-') <= 1)
        p = neu(500); lebt(p, 5, 'normal', {}, 500.0); lebt(p, 6, 'normal', {}, 12000.0); da = sperrt(p); a = lebt(p, 20, 'frei', N, 500.0)
        chk('ANSCHLUSS_LAST: beim Ziel grundbedarf endet die Sperre mit der Pause, auch wenn der Plan auf Sonne wartet (%s)' % a, da and a.endswith('ggg'))
        p = neu(500); lebt(p, 5, 'normal', {}, 500.0); lebt(p, 6, 'normal', {}, 12000.0); a = lebt(p, 180, 'normal', {}, 7500.0, 1000.0)
        chk('ANSCHLUSS_LAST: nach zwei Stunden darf sie anlaufen; zieht sie weniger als angegeben, laeuft sie weiter (%s)' % a, 110 <= a.index('g') <= 121 and set(a[a.index('g'):]) == {'g'})
        tg.ANSAGE = False
        for z_, wort, zus in (('grundbedarf', 'normal', {}), ('grundbedarf', 'frei', F), ('nie', 'frei', F)):
            p = neu(500, z=z_); lebt(p, 5, wort, zus, 500.0); a = lebt(p, 100, wort, zus, 11500.0); b = lebt(p, 40, wort, zus, 500.0)
            chk('ANSCHLUSS_LAST: hundert Minuten 11,5 kW im Haus (%s, %s): sie taktet nicht, danach laeuft sie wieder (%s %s)' % (z_, wort, a, b),
                '-' in a[:4] and set(a[4:]) == {'-'} and set(b[-5:]) <= {'g', 'A'} and '-' not in b[-5:])
        g_ = _geraet(False); g_['schalten']['griffe'] = {'anheben': [{'entity': 'select.t_modus', 'wert': 'auto'}], 'sperren': [{'entity': 'select.t_modus', 'wert': 'standby'}]}
        p = neu(500, geraet=g_, z='nie', kw=0); lebt(p, 5, 'frei', N, 500.0); a = lebt(p, 20, 'frei', N, -3500.0); b = lebt(p, 40, 'frei', N, 0.0)
        chk('NETZ_NIE: kennt sie nur ein und aus, laeuft sie bei Sonne durch und bei Netzstrom ihren Mindestlauf zu Ende (%s %s)' % (a, b),
            a.endswith('g' * 17) and 8 <= b.index('-') <= 14 and set(b[b.index('-'):]) == {'-'})
        p = neu(500, geraet=g_, z='nie', kw=0); lebt(p, 5, 'frei', N, 500.0); a = lebt(p, 70, 'frei', N, -3500.0)
        chk('NETZ_NIE: ... auch laenger als der Mindestlauf: was sie selbst zieht, haelt sie bei Sonne nicht an (%s)' % a, a.endswith('g' * 67))
        p = neu(500, geraet=g_); p.minuten(8, 'frei', F)
        j_ = anschluss._last_lesen(os.path.join(p.tr, 'sg_ready', anschluss.LAST_DATEI))
        chk('ANSCHLUSS_LAST: steht sie schon, haelt sie den anderen nicht ewig Platz frei (%s W)' % j_.get('w'), j_.get('w') == 0)
        p = neu(9000, z='nie'); p.minuten(4, 'frei', F)
        chk('ANSCHLUSS_LAST: ... und ein wartender Start heisst gesperrt', sperrt(p))
        p = neu(500, geraet=_geraet(False)); p.minuten(3, 'frei', F); da = laeuft(p); netz(p, 11500); a = bis(p, 'frei', lambda q: soll_c(q) == 21.0)[0]
        chk('ANSCHLUSS_LAST: ohne den Griff sperren endet die Anhebung (%s min)' % a, da and a in (2, 3))
        p = neu('unavailable'); a = bis(p, 'frei', laeuft)[0]
        chk('ANSCHLUSS_LAST: Zaehler tot -> die Grenze haelt sie nicht an (%s min)' % a, a == 1)
        p = neu(500); p.minuten(3, 'frei', F); netz(p, 11500)
        d_ = os.path.join(p.tr, 'ding_heizstab'); os.makedirs(d_)
        for _ in range(8):   # ein Heizstab laeuft daneben: er ist zuerst dran
            anschluss._last_schreiben(os.path.join(d_, anschluss.LAST_DATEI), {'um': p.h.t + 60, 'an': True, 'kann': True, 'w': 3000, 'rang': anschluss.RANG_GERAET})
            p.minuten(1, 'frei', F)
        chk('ANSCHLUSS_LAST: laeuft daneben ein Heizstab, ist der zuerst dran', laeuft(p) and modus(p) == 'auto')
        # Vorrang (wp_lang2.py des Zweitpruefers): 6 kW Infrarot laufen schon, die Grenze ist 10 kW, das Haus zieht 2 kW
        for z_ in ('nie', 'grundbedarf'):
            p = neu(8000, z=z_); lebt(p, 3, 'gesperrt', {}, 8000.0); ir, s_ = True, ''
            for i in range(60):
                netz(p, 2000.0 + 6000.0 * ir + 3000.0 * laeuft(p))
                u = anschluss.last_urteil(p.tr, 'ding_ir', anschluss.RANG_HEIZUNG, p.h.t + 30, 10.0, 2000.0 + 6000.0 * ir + 3000.0 * laeuft(p), ir, 6000.0, True)
                ir = not u['ab'] and (ir or anschluss.last_passt(u, 6000.0) is None)
                p.minuten(1, 'frei', F)
                s_ += '+' if laeuft(p) and ir else 'W' if laeuft(p) else 'i' if ir else '-'
            chk('ANSCHLUSS_LAST: laeuft eine Stromheizung schon, weicht sie der Waermepumpe (%s, %s)' % (z_, s_), 'W' in s_[:6] and set(s_[6:]) == {'W'})
        p = neu(500, z='nie'); lebt(p, 3, 'gesperrt', {}, 8000.0); a = lebt(p, 140, 'frei', F, 8000.0)
        chk('ANSCHLUSS_LAST: auch ein Start, der von Anfang an wartet, bekommt nach zwei Stunden einen Versuch (%s)' % a, 115 <= a.find('A') + 1 <= 125)
        lebt(p, 3, 'gesperrt', {}, 500.0); lebt(p, 6, 'frei', N, 9000.0); j_ = anschluss._last_lesen(os.path.join(p.tr, 'sg_ready', anschluss.LAST_DATEI))
        chk('ANSCHLUSS_LAST: fehlt ihr die Sonne, haelt sie niemandem Platz frei (%s)' % j_.get('will'), p.h.t - (j_.get('will') or 0) > 240)
        p = neu(500); lebt(p, 5, 'normal', {}, 500.0); lebt(p, 22, 'normal', {}, 12000.0); lebt(p, 6, 'frei', N, 9000.0); j_ = anschluss._last_lesen(os.path.join(p.tr, 'sg_ready', anschluss.LAST_DATEI))
        chk('ANSCHLUSS_LAST: beim Ziel grundbedarf will sie auch ohne Sonne wieder auf den Grundwert, dafuer bleibt Platz frei (%s)' % j_, sperrt(p) and p.h.t - (j_.get('will') or 0) < 90 and j_.get('will_w') == 3000)
        anschluss.LAST = False
        p = neu(11500); p.minuten(6, 'frei', F)
        chk('ANSCHLUSS_LAST: Rueckweg LAST = False -> wie ohne Grenze, keine Datei', laeuft(p) and not os.path.exists(os.path.join(p.tr, 'sg_ready', anschluss.LAST_DATEI)))
        anschluss.LAST = True
        p = neu(11500); p.an.kw = 0; p.minuten(6, 'frei', F)
        chk('ANSCHLUSS_LAST: ohne Eintrag wie bisher, keine Datei', laeuft(p) and not os.path.exists(os.path.join(p.tr, 'sg_ready', anschluss.LAST_DATEI)))
    finally:
        shutil.rmtree(T, ignore_errors=True)


def _selbsttest_sperre(chk):   # WAERME_FEHLT_V1: das Feld sperre_steht im Kanal, an jedem Zustand des echten Treibers
    import copy
    import shutil
    T = tempfile.mkdtemp()
    try:
        neu = lambda name, **k: Probelauf(os.path.join(T, name), **k)
        steht = lambda k: (k or {}).get('sperre_steht')
        p = neu('a')
        chk('SPERRE: geschrieben, nach 1 min, nach 20 min', [steht(p.minuten(n, 'gesperrt')) for n in (1, 1, 20)] == [True] * 3 and p.h.z['select.t_modus']['state'] == 'standby')
        k = p.minuten(1, 'gesperrt')
        chk('WORT_WAHR_V1: gesperrt heisst in der Anzeige gesperrt, nicht laeuft (%s, Stufe %s)' % (k.get('wort'), k.get('stufe')), k.get('wort') == 'gesperrt' and k.get('stufe') == 1)
        k = p.minuten(1, 'frei', {'netz_erlaubt': False})
        chk('SPERRE: der Plan gibt frei, aber der Start wartet auf Sonne: der Sperrwert steht noch, und das steht da (%s)' % k['status'][:60], steht(k) is True and p.h.z['select.t_modus']['state'] == 'standby')
        k = p.minuten(3, 'frei', {'netz_erlaubt': True})
        chk('SPERRE: frei mit Netz -> nein', steht(k) is False and 'wort' not in k and p.h.z['select.t_modus']['state'] == 'auto')
        p.h.setze('sensor.t_netz', -800, unit_of_measurement='W'); k = p.minuten(1, 'gesperrt')
        chk('SPERRE: der Mindestlauf haelt sie an -> nein (%s)' % k['status'][:40], steht(k) is False)
        p.minuten(45, 'gesperrt'); k = p.minuten(1, 'gesperrt', schutz=False)
        chk('SPERRE: ohne Schutz in Home Assistant stellt er den Grundwert -> nein, auch wenn das Wort der Zeile gesperrt bleibt', steht(k) is False and (k.get('absicht_soll') or {}).get('wort') == 'gesperrt' and p.h.z['select.t_modus']['state'] == 'auto')
        p.minuten(3, 'gesperrt'); p.h.setze('select.t_modus', 'auto', options=['auto', 'standby']); k = p.minuten(1, 'gesperrt')
        chk('SPERRE: der Mensch schaltet sie wieder ein -> nein (%s)' % k['status'][:40], steht(k) is False)
        p = neu('b'); p.h.setze('select.t_modus', 'standby', options=['auto', 'standby'])
        chk('SPERRE: der Mensch hat sie selbst auf Bereitschaft gestellt: nicht die App', steht(p.minuten(20, 'gesperrt')) is False)
        # GERAET_AUS_V1 (P1-B33)
        aus = lambda k: (k.get('am_geraet_aus'), k.get('wort'))
        q = neu('aus1'); k0 = q.minuten(40, 'frei', {'netz_erlaubt': True}); q.h.setze('select.t_modus', 'standby', options=['auto', 'standby'])
        k1 = q.minuten(1, 'frei', {'netz_erlaubt': True}); k2 = q.minuten(59, 'frei', {'netz_erlaubt': True})
        chk('AUS: am Geraet ausgeschaltet, der Plan will sie: aus statt laeuft, seit der ersten Minute, nicht wieder eingeschaltet (%s, %s)' % (aus(k1), aus(k2)),
            aus(k0) == (None, None) and k1.get('stufe') == 1 and aus(k1) == aus(k2) == (k1['stand'], 'aus') and k2['grund'] == AM_GERAET_AUS and q.h.z['select.t_modus']['state'] == 'standby')
        q.h.setze('select.t_modus', 'auto', options=['auto', 'standby']); k = q.minuten(1, 'frei', {'netz_erlaubt': True})
        chk('AUS: wieder ein -> weg (%s)' % (aus(k),), aus(k) == (None, None))
        q.h.z['select.t_modus']['state'] = 'unavailable'
        chk('AUS: nicht lesbar -> nein', aus(q.minuten(1, 'frei', {'netz_erlaubt': True}))[0] is None)
        # WP_GERAET_AUS_V1 (Leser: Verteiler V166)
        merk = lambda k: (k.get('am_geraet_aus'), k.get('geraet_aus_merk'))
        q = neu('merk1'); q.minuten(40, 'frei', {'netz_erlaubt': True}); q.h.setze('select.t_modus', 'standby', options=['auto', 'standby'])
        s0 = q.minuten(1, 'normal')['stand']; k1 = q.minuten(40, 'normal'); q.h.z['select.t_modus']['state'] = 'unavailable'; k2 = q.minuten(5, 'normal')
        q.h.setze('select.t_modus', 'standby', options=['auto', 'standby']); k3 = q.minuten(1, 'normal')
        chk('AUS_MERK: kurz nicht lesbar -> der Plan weiss es weiter, seit bleibt (%s, %s, %s)' % (merk(k1), merk(k2), merk(k3)), merk(k1) == merk(k3) == (s0, None) and merk(k2) == (None, s0))
        q.h.setze('select.t_modus', 'auto', options=['auto', 'standby']); k = q.minuten(3, 'normal')
        chk('AUS_MERK: der Mensch schaltet sie ein -> weg, und normal schaltet sie nicht wieder aus (%s)' % (merk(k),), merk(k) == (None, None) and q.h.z['select.t_modus']['state'] == 'auto')
        q = neu('merk2', geraet=dict(_geraet(), ha_regel=['input_boolean.t_regel'])); q.h.setze('input_boolean.t_regel', 'off'); q.minuten(3, 'gesperrt')
        q.h.setze('input_boolean.t_regel', 'on'); k = q.minuten(3, 'gesperrt')
        chk('AUS_MERK: unsere Sperre steht, dann stellt eine Regel in HA -> nicht am Geraet aus (%s, %s)' % (merk(k), k['status'][:30]), merk(k) == (None, None) and q.h.z['select.t_modus']['state'] == 'standby')
        q = neu('ruhe'); k = q.minuten(3, 'frei', plan=False)
        chk('GRUND: ohne Plan steht der Normalzustand nur einmal da (%s)' % k.get('grund'), str(k.get('grund')).count('Normalzustand') == 1)
        def weg(q, *f):   # EIGEN_KANAL_V1: die Merkdateien gehen mitten in der Sperre verloren
            for x in f:
                if os.path.exists(os.path.join(q.tr, 'sg_ready', x)):
                    os.remove(os.path.join(q.tr, 'sg_ready', x))
        BEIDE, frei_ = ('zustand.json', ak.BASIS_DATEI), lambda q, n: q.minuten(n, 'frei', {'netz_erlaubt': True})
        modus, stand_ = lambda q: q.h.z['select.t_modus']['state'], lambda q, v: q.h.setze('select.t_modus', v, options=['auto', 'standby'])
        for n_, f_ in (('v1', BEIDE[:1]), ('v2', BEIDE)):
            q = neu(n_); q.minuten(5, 'gesperrt'); vor = modus(q); weg(q, *f_); k = frei_(q, 2)
            chk('VERLOREN: %s weg -> die eigene Sperre geht auf, kein Aus am Geraet (%s, %s)' % (' und '.join(f_), modus(q), k['status'][:50]),
                vor == 'standby' and modus(q) == 'auto' and aus(k)[0] is None)
        q = neu('v3'); q.minuten(5, 'gesperrt'); weg(q, *BEIDE); q.minuten(1, 'gesperrt'); k = q.minuten(20, 'gesperrt')
        chk('VERLOREN: der Plan sperrt weiter -> wieder unsere Sperre (%s, %s)' % (modus(q), k['status'][:50]), modus(q) == 'standby' and steht(k) is True)
        frei_(q, 2); chk('VERLOREN: ... und sie geht mit dem Plan wieder auf', modus(q) == 'auto')
        q = neu('v4'); q.minuten(5, 'gesperrt'); weg(q, *BEIDE); q.h.z['select.t_modus']['state'] = 'unavailable'; q.minuten(3, 'gesperrt'); stand_(q, 'standby'); frei_(q, 2)
        chk('VERLOREN: das Geraet antwortet gerade nicht -> danach geht die eigene Sperre trotzdem auf (%s)' % modus(q), modus(q) == 'auto')
        q = neu('v5'); stand_(q, 'standby'); q.minuten(5, 'gesperrt'); weg(q, *BEIDE); k = frei_(q, 40)
        chk('VERLOREN: eine fremde Sperre bleibt stehen (%s)' % (aus(k),), modus(q) == 'standby' and aus(k)[1] == 'aus')
        q = neu('v6'); q.minuten(5, 'gesperrt'); frei_(q, 3); vor = modus(q); stand_(q, 'standby'); q.minuten(1, 'normal'); weg(q, *BEIDE); k = frei_(q, 40)
        chk('VERLOREN: nach unserer Sperre sperrte ein Mensch -> bleibt stehen', vor == 'auto' and modus(q) == 'standby' and aus(k)[1] == 'aus')
        for n_, t_ in (('v7', '{'), ('v8', '[]'), ('v9', '{"stellt_hier": 5, "basis": {"select.t_modus": "auto"}}'), ('v10', '{"stellt_hier": {"select.t_modus": "standby"}}')):
            q = neu(n_); q.minuten(5, 'gesperrt'); weg(q, *BEIDE); open(os.path.join(q.tr, 'sg_ready', 'kanal.json'), 'w').write(t_); k = frei_(q, 2)
            chk('VERLOREN: Bericht ohne Auskunft (%s) -> kein Absturz, nichts geraten' % t_[:30], modus(q) == 'standby' and not k['status'].startswith('FEHLER'))
        q = neu('aus2'); k = q.minuten(5, 'gesperrt')
        chk('AUS: unsere Sperre ist kein Aus am Geraet (%s)' % (aus(k),), aus(k) == (None, 'gesperrt'))
        ga = copy.deepcopy(_geraet()); ga['schalten']['griffe']['sperren'] = [{'entity': 'climate.t_wp', 'plus': -5}]
        q = neu('aus3', geraet=ga); q.h.setze('climate.t_wp', 'heat', temperature=10, min_temp=10, max_temp=30, target_temp_step=0.5, current_temperature=20.5)
        chk('AUS: tief gestellt ist nicht aus', aus(q.minuten(3, 'normal'))[0] is None)
        ga['schalten']['griffe']['sperren'] = [{'entity': 'select.t_modus', 'wert': 'standby'}, {'entity': 'switch.t_haupt', 'wert': 'off'}]
        q = neu('aus4', geraet=ga); q.h.setze('switch.t_haupt', 'on'); q.h.setze('select.t_modus', 'standby', options=['auto', 'standby'])
        chk('AUS: nur eine von zwei Stellungen -> nein', aus(q.minuten(3, 'normal'))[0] is None)
        ga['schalten']['griffe'] = {'anheben': [{'entity': 'switch.t_haupt', 'wert': 'on'}], 'sperren': [{'entity': 'switch.t_haupt', 'wert': 'off'}]}
        q = neu('aus5', geraet=ga); q.h.setze('switch.t_haupt', 'off')
        chk('AUS: ein Schalter, den die App zum Laufen einschaltet: aus ist sein Normalzustand', aus(q.minuten(3, 'normal'))[0] is None)
        p = neu('c', geraet=_geraet(False), netz_w=-3000); k = [p.minuten(3, 'gesperrt'), p.minuten(3, 'frei', {'netz_erlaubt': True})]
        chk('SPERRE: ohne Griff sperren -> nein, auch nicht, wenn sie anhebt (%s)' % k[1]['stellt_hier'], [steht(x) for x in k] == [False, False] and bool(k[1]['stellt_hier']))
        g = copy.deepcopy(_geraet()); g['schalten']['griffe']['sperren'] = [{'entity': 'climate.t_wp', 'plus': -5}]
        p = neu('d', geraet=g); chk('SPERRE: abgesenkt um 5 Grad', steht(p.minuten(3, 'gesperrt')) is True and p.h.z['climate.t_wp']['attributes']['temperature'] == 16)
        g['schalten']['griffe']['sperren'].append({'entity': 'select.t_modus', 'wert': 'standby'}); p = neu('e', geraet=g); p.minuten(3, 'gesperrt')
        p.h.setze('climate.t_wp', 'heat', temperature=21, min_temp=10, max_temp=30, target_temp_step=0.5, current_temperature=20.5)
        chk('SPERRE: steht nur eine von zwei Setzungen, heizt sie noch', steht(p.minuten(1, 'gesperrt')) is False)
        p = neu('h', geraet=g); p.h.setze('select.t_modus', 'standby', options=['auto', 'standby'])
        chk('SPERRE: eine der zwei Setzungen stand schon, die andere stellte die App', steht(p.minuten(3, 'gesperrt')) is True and p.h.z['climate.t_wp']['attributes']['temperature'] == 16)
        p = neu('f'); p.minuten(3, 'gesperrt'); p.h.z['select.t_modus']['state'] = 'unavailable'
        chk('SPERRE: am Geraet nicht lesbar -> nein', steht(p.minuten(1, 'gesperrt')) is False)
        p = neu('i'); p.minuten(3, 'gesperrt')

        def wirft(*_a, **_k):
            raise IOError('HTTP 500')
        p.h.dienst = wirft; k = p.minuten(1, 'frei', {'netz_erlaubt': True})
        chk('SPERRE: die Freigabe kommt am Geraet nicht an, die Sperre steht noch (%s)' % k['status'][:50], k['status'].startswith('FEHLER') and steht(k) is True)
        def halt(q, n, wort='normal', datei=True, **k):   # WP_STEHT_V1
            f_ = os.path.join(q.mo, rahmen.WP_DATEI)
            if datei:
                rahmen.atomar(f_, {'fassung': rahmen.WP_FASSUNG, 'seit': '2026-12-31T10:00:00+01:00', 'von': 'Jo', 'rolle': 'Nutzer'})
            elif os.path.exists(f_):
                os.remove(f_)
            return q.minuten(n, wort, **k)
        p = neu('w1'); k = [halt(p, 1, w_) for w_ in ('normal', 'frei')]
        chk('ANHALTEN: der Plan sagt normal oder frei, angehalten geht vor (%s)' % k[0]['status'][:40], [steht(x) for x in k] == [True, True] and p.h.z['select.t_modus']['state'] == 'standby')
        k = halt(p, 60, plan=False)
        chk('ANHALTEN: ohne frischen Plan bleibt sie stehen (%s)' % k['status'][:40], steht(k) is True and 'angehalten' in str(k.get('absicht')))
        k = halt(p, 2, datei=False); chk('ANHALTEN: wieder nach Plan -> Grundwert', steht(k) is False and p.h.z['select.t_modus']['state'] == 'auto')
        p = neu('w2', netz_w=-3000); p.minuten(3, 'frei'); k = halt(p, 1)
        chk('ANHALTEN: ein Lauf endet erst nach dem Mindestlauf (%s)' % k['status'][:50], 'Mindestlauf' in k['status'] and steht(k) is False)
        chk('ANHALTEN: ... danach steht sie', steht(halt(p, 40)) is True)
        p = neu('w3', geraet=_geraet(False)); k = halt(p, 3)
        chk('ANHALTEN: ohne Griff sperren kann die App sie nicht anhalten, und der Kanal sagt es (%s)' % k['status'][:60], steht(k) is False and not k['stellt_hier'])
        p = neu('g', geraet=dict(_geraet(), ha_regel=['input_boolean.t_regel'])); p.h.setze('input_boolean.t_regel', 'off')
        da = steht(p.minuten(3, 'gesperrt')); p.h.setze('input_boolean.t_regel', 'on'); k = p.minuten(1, 'gesperrt')
        chk('SPERRE: eine Regel in Home Assistant uebernimmt -> nein (%s)' % k['status'][:50], da is True and steht(k) is False and p.h.z['select.t_modus']['state'] == 'standby')
    finally:
        shutil.rmtree(T, ignore_errors=True)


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
    G, F = griffe(_geraet())
    chk('Griffe gueltig (%s)' % F, not F and sorted(G) == ['anheben', 'sperren'])
    chk('kann(): anheben, sperren', kann(_geraet()) == ['anheben', 'sperren'] and kann(_geraet(False)) == ['anheben'])
    gb = _geraet()
    gb['schalten']['griffe'] = {'sperren': [{'entity': 'select.t_modus', 'plus': 1}], 'xyz': [{'entity': 'number.t', 'wert': 1}]}
    G2, F2 = griffe(gb)
    chk('plus an select, unbekannter Griff, anheben fehlt -> drei Fehler (%s)' % F2, len(F2) == 3 and not G2 and any('Pflicht' in x for x in F2))
    gb['schalten']['griffe'] = {'anheben': [{'entity': 'climate.t_wp', 'plus': 3, 'wert': 24}]}
    chk('wert und plus zugleich -> Fehler', 'anheben' not in griffe(gb)[0])
    gb['schalten']['griffe'] = {'anheben': [{'entity': 'sensor.t', 'wert': 1}]}
    chk('sensor nicht stellbar -> Fehler', 'anheben' not in griffe(gb)[0])
    W = _welt(1e9)
    Wz = dict((e, W.zustand(e)) for e in W.z)
    Z, R, f = soll_werte(G, 'anheben', Wz, {})
    chk('anheben: climate 21 + 3 = 24, water_heater 55 (%s)' % Z, f is None and Z == {'climate.t_wp': 24.0, 'water_heater.t_ww': 55.0} and R == ['climate.t_wp', 'water_heater.t_ww'])
    chk('plus rechnet vom Grundwert (Merker 20), nicht vom Wert jetzt', soll_werte(G, 'anheben', Wz, {'climate.t_wp': 20.0})[0]['climate.t_wp'] == 23.0)
    Gs = {'anheben': [{'entity': 'climate.t_wp', 'plus': 1.2}]}
    chk('plus 1,2 bei Schritt 0,5 -> 1,0 (abgerundet) -> 22', soll_werte(Gs, 'anheben', Wz, {})[0] == {'climate.t_wp': 22.0})
    Gn = {'anheben': [{'entity': 'climate.t_wp', 'plus': -2.7}]}
    chk('plus -2,7 -> -2,5 (zum Grundwert hin) -> 18,5', soll_werte(Gn, 'anheben', Wz, {})[0] == {'climate.t_wp': 18.5})
    chk('fester Wert 40 ueber max_temp 30 -> abgelehnt', 'Maximum' in str(soll_werte({'anheben': [{'entity': 'climate.t_wp', 'wert': 40}]}, 'anheben', Wz, {})[2]))
    kurve = lambda st, plus, schritt=1, b=None: soll_werte({'sperren': [{'entity': 'number.k', 'plus': plus}]}, 'sperren', {'number.k': {'state': str(st), 'attributes': {'min': -5, 'max': 5, 'step': schritt}}}, b or {})
    chk('WP_GRENZE_V1: Heizkurve -5 bis 5 auf -1, minus 5 -> -5; auf 3, plus 3 -> 5; auf 0 -> -5', [kurve(-1, -5)[0], kurve(3, 3)[0], kurve(0, -5)[0]] == [{'number.k': -5.0}, {'number.k': 5.0}, {'number.k': -5.0}])
    chk('WP_GRENZE_V1: der Schritt der Entity gilt auch an der Grenze (0,5 -> 4,5 bzw. -4,5)', [kurve(0.5, 9, 2)[0], kurve(-0.5, -9, 2)[0]] == [{'number.k': 4.5}, {'number.k': -4.5}])
    chk('WP_GRENZE_V1: schon an der Grenze -> abgelehnt', 'Maximum' in str(kurve(5, 3)[2]) and 'Minimum' in str(kurve(-5, -5)[2]) and 'Maximum' in str(kurve(4.5, 3)[2]))
    chk('WP_GRENZE_V1: vom Grundwert gerechnet, nicht vom gesperrten Wert', kurve(-5, -5, b={'number.k': -1})[0] == {'number.k': -5.0})
    chk('plus 0,3 unter dem Schritt -> abgelehnt', 'Schritt' in str(soll_werte({'anheben': [{'entity': 'climate.t_wp', 'plus': 0.3}]}, 'anheben', Wz, {})[2]))
    ohne_t = {'climate.t_wp': {'state': 'auto', 'attributes': {'temperature': None, 'min_temp': 16, 'max_temp': 30}}}
    ot_ = [str(soll_werte({'anheben': [{'entity': e_, 'plus': 3}]}, 'anheben', W_, {})[2]) for e_, W_ in (('climate.t_wp', ohne_t), ('climate.t_wp', {'climate.t_wp': {'state': 'unavailable', 'attributes': {}}}), ('number.k', {'number.k': {'state': 'x'}}))]
    chk('GRIFF_OHNE_SOLL_V1 Automatik ohne Soll-Temperatur: der Bericht nennt den Grund (%s)' % ot_, 'keine Soll-Temperatur' in ot_[0] and 'auto' in ot_[0] and all('Grundwert unlesbar' in x for x in ot_[1:]))
    chk('Option, die es nicht gibt -> abgelehnt', 'Option' in str(soll_werte({'sperren': [{'entity': 'select.t_modus', 'wert': 'aus'}]}, 'sperren', Wz, {})[2]))
    Wk = dict(Wz)
    Wk['sensor.t_netz'] = dict(Wk['sensor.t_netz'], state='0.5', attributes={'unit_of_measurement': 'kW'})
    chk('netz_w: 0,5 kW -> 500 W', netz_w(Wk, 'sensor.t_netz', 1, 1e9)[0] == 500.0)
    chk('netz_w: Faktor -1 kehrt um', netz_w(Wk, 'sensor.t_netz', -1, 1e9)[0] == -500.0)
    chk('netz_w: 700 s alt -> unlesbar', netz_w(Wk, 'sensor.t_netz', 1, 1e9 + 700)[0] is None)
    Wk['sensor.t_netz'] = dict(Wk['sensor.t_netz'], state='unavailable')
    chk('netz_w: unavailable -> unlesbar (nie 0)', netz_w(Wk, 'sensor.t_netz', 1, 1e9)[0] is None)
    chk('netz_w: Rolle fehlt -> unlesbar', netz_w(Wk, None, 1, 1e9)[0] is None)
    # --- WP_LEISTUNG_V1, rein ---
    def gl(*L, **k):
        x = _geraet()
        x['schalten']['griffe']['leistung'] = list(L)
        x['schalten']['griffe'].update(k)
        return griffe(x)
    lw = {'entity': 'number.t_leistung', 'wert': '$w', 'einheit': 'W'}
    chk('Leistung: Zahl mit $w in W ist gueltig, kann() nennt sie', gl(lw)[1] == [] and gl(lw)[0].get('leistung') == [lw] and gl(dict(lw, einheit='%', nenn_w=3000))[1] == [])
    schlecht = [gl(dict(lw, wert=5)), gl(dict(lw, einheit='A')), gl(dict(lw, einheit='%')), gl(dict(lw, entity='climate.t_wp')), gl(dict(lw, entity='select.x')),
                gl(lw, dict(lw, entity='number.y')), gl(lw, sperren=[{'entity': 'number.t_leistung', 'wert': 0}])]
    chk('Leistung: fester Wert, A, %% ohne Nennleistung, climate, select, zwei Zahlen, auch in sperren -> je Fehler, kein Griff (%s)' % [x[1] for x in schlecht],
        all(x[1] and 'leistung' not in x[0] for x in schlecht))
    chk('$w in anheben -> Fehler', any('$w nur dort' in x for x in gl(anheben=[lw])[1]))
    Z_ = leistung_ziel
    chk('Leistung Start: Planwert, begrenzt auf kleinste und groesste und auf das, was gerade da ist', [Z_(p_, 600, 2000, -900, None, None, 0) for p_ in (700, 100, 9000)] == [700, 600, 900]
        and Z_(9000, 600, 2000, None, None, None, 0) == 2000 and Z_(2000, 600, 2000, -900, None, None, 0, 0, 500) == 1400 and Z_(2000, 600, 2000, -200, 1000, None, 0) == 1200)
    chk('Leistung: 400 W Bezug -> sofort 400 herunter, nie unter die kleinste', Z_(1500, 600, 2000, 400, 1500, 1500, 10) == 1100 and Z_(1500, 600, 2000, 1500, 1500, 1500, 10) == 600)
    chk('Leistung: Bezug, WP laeuft der kleineren Vorgabe noch nach -> derselbe Bezug zaehlt nicht zweimal (gemessen 1900, Bezug 400, Vorgabe 1500 -> 1500)', Z_(1500, 600, 2000, 400, 1900, 1500, 10) == 1500
        and Z_(1500, 600, 2000, 400, None, 1500, 10) == 1500 and Z_(1500, 600, 2000, 400, None, 1500, 120) == 1100)
    chk('Leistung: Bezug, eine Aenderung unter 50 W wird nicht geschrieben, die kleinste schon', Z_(1500, 600, 2000, 60, 1520, 1500, 10) == 1500 and Z_(1500, 600, 2000, 90, 680, 630, 10) == 600)
    chk('Leistung: Bezug, WP nimmt weniger als vorgegeben -> vom Gemessenen gerechnet', Z_(1500, 600, 2000, 200, 1000, 1500, 10) == 800)
    chk('Leistung: Einspeisung 900 -> erst nach 300 s herauf, 50 W bleiben', Z_(700, 600, 2000, -900, 700, 700, 299) == 700 and Z_(700, 600, 2000, -900, 700, 700, 300) == 1550)
    chk('Leistung: was der Hausakku ueber den Plan hinaus abgibt, ist keine Sonne', Z_(700, 600, 2000, -900, 700, 700, 300, 900) == 700 and Z_(700, 600, 2000, -900, 700, 700, 300, 900, 500) == 1150)
    chk('Leistung: Aenderung unter 100 W bleibt liegen', Z_(700, 600, 2000, -140, 700, 700, 900) == 700 and Z_(700, 600, 2000, -150, 700, 700, 900) == 800)
    chk('Leistung: ausgeglichen, Plan will mehr -> bleibt, der Plan ist keine Sonne; aus dem Akku nur, was der Plan vorsieht; Netz unlesbar -> bleibt', Z_(1500, 600, 2000, -20, 700, 700, 900) == 700
        and Z_(2000, 600, 2000, 0, 2000, 2000, 900, 800) == 1150 and Z_(2000, 600, 2000, 0, 2000, 2000, 900, 800, 800) == 2000 and Z_(1500, 600, 2000, None, 700, 700, 900) == 700)
    chk('Leistung: neue Grenzen gelten sofort', Z_(1500, 800, 2000, -20, 700, 700, 10) == 800 and Z_(1500, 600, 1000, -20, 1500, 1500, 10) == 1000)
    We = {'number.x': {'state': '1', 'attributes': {'min': 20, 'max': 100, 'step': 5, 'unit_of_measurement': '%'}}, 'number.k': {'state': '1', 'attributes': {'min': 0, 'max': 3, 'step': 0.1, 'unit_of_measurement': 'kW'}}}
    sx, sk = {'entity': 'number.x', 'einheit': '%', 'nenn_w': 2000}, {'entity': 'number.k', 'einheit': 'kW'}
    chk('Leistung: W -> % der Nennleistung und kW, abgerundet, in den Grenzen der Entity', [leistung_wert(sx, w_, We) for w_ in (1290, 100, 9000)] == [60, 20, 100] and [leistung_wert(sk, w_, We) for w_ in (1290, 9000)] == [1.2, 3])
    chk('Leistung: Entity in anderer Einheit -> nicht stellen', leistung_wert(dict(sk, einheit='W'), 1000, We) is None)
    # --- Lauf ---
    tmp = tempfile.mkdtemp(prefix='wp_ha_')
    mo = os.path.join(tmp, 'motor')
    os.makedirs(os.path.join(mo, 'lauf'))
    os.environ[rahmen.MOTOR_ORDNER_ENV] = mo
    tr = os.path.join(tmp, 'treiber')
    ap = os.path.join(tmp, 'absicht.json')
    wj = os.path.join(tr, 'waechter.json')
    t0 = 1798714800.0 + 60
    h = _welt(t0)
    an = _Anlage()
    g = _geraet()
    os.makedirs(os.path.join(tr, 'sg_ready'))
    open(os.path.join(tr, 'sg_ready', rahmen.MARKER), 'w').close()
    tg_alt = (tg.motor_scharf_grund, tg.motor_sofort)
    tg.motor_scharf_grund = lambda n, wp=False: None
    tg.motor_sofort = lambda n, wp=False: False

    def frisch(wp=WAECHTER_WP, alt_s=0):
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone())})
        if wp is not False:
            rahmen.atomar(wj, dict({'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen.iso(dt.datetime.fromtimestamp(h.t - alt_s, dt.timezone.utc).astimezone())},
                                   **({'wp': wp} if wp else {})))

    def lauf_(wort=None, zusatz=None, scharf=True, geraet=None):
        if wort:
            _absicht(ap, h.t, wort, zusatz)
        dev = WpHaTeil(h, geraet or g, 'sg_ready', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr, motor_ordner=mo)
        e = lauf(geraet or g, h, scharf, tr, ap, dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone(), an, teil=dev)
        return e

    def T(eid):
        return h.z[eid]['attributes'].get('temperature') if eid.split('.')[0] in ak.SOLL_DOMAINS else h.z[eid]['state']
    try:
        frisch(wp=False)
        n = len(h.log)
        e = lauf_('frei')
        chk('frei ohne waechter.json -> ABGELEHNT, nichts gesendet (%s)' % e['status'], str(e['status']).startswith('ABGELEHNT') and 'Waechter' in e['status']
            and len(h.log) == n)
        frisch(wp='')
        chk('waechter.json ohne wp -> nein', not wp_waechter(tr, h.t)[0] and WAECHTER_WP in wp_waechter(tr, h.t)[1])
        frisch(alt_s=300)
        chk('waechter.json 300 s alt -> nein', not wp_waechter(tr, h.t)[0])
        frisch()
        chk('waechter frisch mit wp -> ja', wp_waechter(tr, h.t) == (True, None))
        h.setze('sensor.t_netz', 500, unit_of_measurement='W')
        e = lauf_('frei')
        chk('Start bei Netzbezug 500 W -> ABGELEHNT Start wartet (%s)' % e['status'], 'Start wartet' in str(e['status']) and len(h.log) == n)
        e = lauf_('frei', {'netz_erlaubt': True, 'anhebung': True})
        chk('netz_erlaubt: Start trotz Bezug (%s)' % e['status'], T('climate.t_wp') == 24.0)
        e = lauf_('normal')
        chk('normal waehrend Mindestlauf -> ABGELEHNT mit Uhrzeit (%s)' % e['status'], 'Mindestlauf' in str(e['status']) and T('climate.t_wp') == 24.0)
        h.alt['sensor.t_netz'] = 700
        e = lauf_('frei')
        chk('angehoben, Netzwert 700 s alt, ohne netz_erlaubt -> Stopp sofort (toter Wert) (%s)' % e['status'], T('climate.t_wp') == 21.0
            and 'stopp_bei_netzbezug' in ' '.join(e['meldungen']))
        h.alt.clear()
        h.setze('sensor.t_netz', -800, unit_of_measurement='W')
        e = lauf_('frei', {'schwelle_w': 1000})
        chk('schwelle_w 1000 bei 800 W Einspeisung -> Start wartet', 'Schwelle' in str(e['status']) and T('climate.t_wp') == 21.0)
        e = lauf_('frei', {'schwelle_w': 500})
        chk('Start aus Einspeisung: climate 24, water_heater 55 (%s)' % e['status'], str(e['status']).startswith('OK') and T('climate.t_wp') == 24.0
            and T('water_heater.t_ww') == 55.0)
        chk('Dienst set_temperature mit temperature', any(x[1] == 'set_temperature' and '"temperature": 24.0' in x[2] for x in h.log))
        chk('Kanal: art wp, kann, basis und stellt_hier (%s %s)' % (e.get('basis'), e.get('stellt_hier')), e.get('art') == 'wp' and e.get('kann') == ['anheben', 'sperren']
            and e.get('basis') == {'climate.t_wp': 21.0, 'water_heater.t_ww': 48.0} and e.get('stellt_hier') == {'climate.t_wp': 24.0, 'water_heater.t_ww': 55.0}
            and e.get('fassung_wp') == FASSUNG)
        kj = json.load(open(os.path.join(tr, 'sg_ready', 'kanal.json')))
        chk('kanal.json traegt art wp und basis', kj.get('art') == 'wp' and kj.get('basis') == e.get('basis'))
        n = len(h.log)
        e = lauf_('frei', {'schwelle_w': 500})
        chk('zweiter Lauf: steht, nichts gesendet; schwelle gilt nur beim Start', str(e['status']).startswith('OK: steht') and len(h.log) == n)
        h.setze('sensor.t_netz', 600, unit_of_measurement='W')
        h.schlaf(60)
        frisch()
        e = lauf_('frei')
        chk('Bezug 600 W seit 0 s -> haelt noch', T('climate.t_wp') == 24.0)
        h.schlaf(100)
        frisch()
        e = lauf_('frei')
        chk('Bezug seit 100 s (< 120 s) -> haelt noch', T('climate.t_wp') == 24.0)
        h.schlaf(30)
        frisch()
        e = lauf_('frei')
        chk('Bezug seit 130 s -> Stopp trotz Mindestlauf: Grundwerte 21/48 (%s)' % e['status'], T('climate.t_wp') == 21.0 and T('water_heater.t_ww') == 48.0
            and e.get('stellt_hier') == {})
        h.setze('sensor.t_netz', -900, unit_of_measurement='W')
        h.schlaf(60)
        frisch()
        e = lauf_('frei')
        chk('wieder Einspeisung -> neuer Start', T('climate.t_wp') == 24.0)
        for i in range(3):
            h.schlaf(500)
            frisch()
            e = lauf_('normal')
        chk('Mindestlauf 30 min: nach 25 min noch angehoben (%s)' % e['status'], T('climate.t_wp') == 24.0 and 'Mindestlauf' in str(e['status']))
        h.schlaf(400)
        frisch()
        e = lauf_('normal')
        chk('nach 31 min: normal -> Grundwerte (%s)' % e['status'], T('climate.t_wp') == 21.0 and T('water_heater.t_ww') == 48.0)
        e = lauf_('gesperrt')
        chk('gesperrt: Modus standby (%s)' % e['status'], T('select.t_modus') == 'standby' and T('climate.t_wp') == 21.0)
        rahmen.atomar(ap, dict(json.load(open(ap)), stellwege={}))
        e = lauf_()
        n = len(h.log)
        e2 = lauf_()
        chk('FEHLT_FREI_V1: fehlt die Waermepumpe in der guten Absicht, endet die Sperre; danach geht nichts mehr hinaus (%s)' % e['status'],
            T('select.t_modus') == 'auto' and e.get('stellt_hier') == {} and str(e2['status']).startswith('OK') and len(h.log) == n)
        e = lauf_('gesperrt')
        e = lauf_('frei')
        chk('frei nach gesperrt: Modus zurueck auf auto, anheben (%s)' % e['status'], T('select.t_modus') == 'auto' and T('climate.t_wp') == 24.0)
        frisch(wp='')
        e = lauf_('frei')
        chk('FREI_NEIN_V1: angehoben, Waechter ohne wp -> Grundwerte, Status sagt es (%s)' % e['status'], T('climate.t_wp') == 21.0
            and str(e['status']).startswith('OK: Normalzustand -- frei nicht mehr stellbar'))
        e = lauf_('gesperrt')
        chk('gesperrt ohne Waechter -> Grundwerte, nie standby (%s)' % e['status'], T('select.t_modus') == 'auto')
        frisch()
        e = lauf_('frei', {'netz_erlaubt': True})
        chk('Vorlage: angehoben', T('climate.t_wp') == 24.0)
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': False, 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone())})
        e = lauf_('normal')
        chk('Motor steht im Mindestlauf -> Grundwerte im Lauf selbst, Mindestlauf haelt nicht (%s)' % e['status'], T('climate.t_wp') == 21.0
            and str(e['status']).startswith('OK: Normalzustand -- Motor'))
        h.schlaf(2000)
        frisch()
        gb_ = rahmen.iso(dt.datetime.fromtimestamp(h.t + 600, dt.timezone.utc).astimezone())
        e = lauf_('frei', {'gilt_bis': gb_, 'netz_erlaubt': True})
        chk('gilt_bis in 10 min: angehoben', T('climate.t_wp') == 24.0)
        for i in range(4):
            h.schlaf(500)
            frisch()
            e = lauf_('frei', {'gilt_bis': gb_, 'netz_erlaubt': True})
            if i == 1:   # Zweitpruefer: nach 1000 s ist gilt_bis (600 s) vorbei, der Mindestlauf (30 min) noch nicht
                chk('gilt_bis vorbei, Mindestlauf haelt, kein Fehler (%s)' % e['status'], T('climate.t_wp') == 24.0 and str(e['status']).startswith('OK'))
        chk('gilt_bis vorbei und Mindestlauf um -> totmann_schalter: Grundwerte (%s)' % e['meldungen'][-1:], T('climate.t_wp') == 21.0
            and 'totmann_schalter' in ' '.join(e['meldungen']))
        h.schlaf(900)
        frisch()
        e = lauf_('frei', {'netz_erlaubt': True})
        h.z['climate.t_wp']['attributes']['temperature'] = 22.0
        n = len(h.log)
        e = lauf_('frei', {'netz_erlaubt': True})
        chk('Hand: 22 statt 24 -> PAUSE, nichts gesendet (%s)' % e['status'], str(e['status']).startswith('PAUSE') and len(h.log) == n)
        h.z['climate.t_wp']['attributes']['temperature'] = 21.0
        for i in range(4):   # die Handpause (900 s) in Laeufen je 240 s -- der Herzschlag des Warmwassers lebt weiter
            h.schlaf(240)
            frisch()
            e = lauf_('frei', {'netz_erlaubt': True})
        chk('nach der Handpause: anheben vom Grundwert des Menschen (21 + 3) (%s %s)' % (e['status'], T('climate.t_wp')), T('climate.t_wp') == 24.0)
        h.schlaf(60)
        frisch()
        e = lauf_('gesperrt', geraet=_geraet(False))
        chk('gesperrt ohne Griff sperren (Mindestlauf um? nein: 1 min) -> ABGELEHNT Mindestlauf (%s)' % e['status'], 'Mindestlauf' in str(e['status']))
        n = len(h.log)
        for i in range(4):
            h.schlaf(500)
            frisch()
            e = lauf_('gesperrt', geraet=_geraet(False))
        chk('gesperrt ohne Griff sperren -> Grundwerte, nicht abgelehnt, nie ein anderer Wert gesendet (%s)' % e['status'],
            str(e['status']).startswith('OK: Normalzustand -- gesperrt ohne Griff') and T('select.t_modus') == 'auto' and T('climate.t_wp') == 21.0
            and T('water_heater.t_ww') == 48.0 and all(json.loads(x[2]).get('temperature') in (21.0, 48.0) for x in h.log[n:]))
        # Zweitpruefer 20.12.: die Ausnahmen vom Mindestlauf und eine Entity in beiden Griffen
        h.schlaf(2000)
        frisch()
        e = lauf_('frei', {'netz_erlaubt': True})
        frisch(wp='')
        e = lauf_('normal')
        chk('Mindestlauf haelt nicht ohne Waechter: normal -> Grundwerte (%s)' % e['status'], T('climate.t_wp') == 21.0)
        g60 = _geraet()
        g60['schutz']['min_lauf_min'] = 60
        h.schlaf(2000)
        frisch()
        e = lauf_('frei', {'netz_erlaubt': True}, geraet=g60)
        h.schlaf(500)
        frisch()
        e = lauf_('normal', geraet=g60)
        chk('min_lauf_min 60 aus dem Geraet: nach 8 min ABGELEHNT bis zur Uhrzeit (%s)' % e['status'], 'Mindestlauf 60 min' in str(e['status']) and T('climate.t_wp') == 24.0)
        h.schlaf(1000)
        frisch()
        e = lauf_('normal', geraet=g60)
        chk('Laufluecke (Herzschlag abgelaufen) im Mindestlauf: normal -> Grundwerte, nicht abgelehnt (%s)' % e['status'], T('climate.t_wp') == 21.0 and 'ABGELEHNT' not in str(e['status']))
        gs = _geraet()
        gs['schalten']['griffe'] = {'anheben': [{'entity': 'climate.t_wp', 'plus': 3}], 'sperren': [{'entity': 'climate.t_wp', 'plus': -5}]}
        h.schlaf(2000)
        frisch()
        e = lauf_('gesperrt', geraet=gs)
        chk('eine Entity in beiden Griffen: gesperrt = 16 (%s)' % e['status'], T('climate.t_wp') == 16.0)
        h.setze('sensor.t_netz', 2500, unit_of_measurement='W')
        h.schlaf(60)
        frisch()
        e = lauf_('frei', geraet=gs)
        chk('ANGEHOBEN_GENAU_V1: gesperrter Wert ist keine Anhebung -> Start bei 2500 W Bezug wartet (%s)' % e['status'], 'Start wartet' in str(e['status'])
            and T('climate.t_wp') == 16.0)
        h.schlaf(60)
        frisch()
        e = lauf_('normal', geraet=gs)
        chk('ANGEHOBEN_GENAU_V1: normal nach gesperrt ohne Mindestlauf -> Grundwert 21 (%s)' % e['status'], T('climate.t_wp') == 21.0)
        # --- WP_LEISTUNG_V1, ganzer Lauf ---
        gz = _geraet()
        gz['schalten']['griffe']['leistung'] = [{'entity': 'number.t_leistung', 'wert': '$w', 'einheit': 'W'}]
        gz['zugang'] = dict(gz.get('zugang') or {})
        h.setze('number.t_leistung', 3000, min=300, max=3000, step=10, unit_of_measurement='W')
        zl = {'leistung_w': 900, 'leistung_min_w': 600, 'leistung_max_w': 2000}

        def takt(netz, sek=60, wort='frei', z=zl):
            h.schlaf(sek)
            frisch()
            h.setze('sensor.t_netz', netz, unit_of_measurement='W')
            return lauf_(wort, z, geraet=gz)

        def L_():
            return _zahl(T('number.t_leistung'))
        e = takt(-1000, 2000)
        chk('Leistung: Start mit dem Planwert 900, dazu anheben (%s)' % e['status'], L_() == 900 and T('climate.t_wp') == 24.0 and 'Leistung 900 W' in str(e.get('grund')))
        chk('Leistung steht vor dem Anheben im Protokoll, Grundwert 3000 im Kanal', [x[1] for x in h.log[-3:]][0] == 'set_value' and e['basis'].get('number.t_leistung') == 3000.0 and e.get('folgt') == ['number.t_leistung'])
        e = takt(-700, 120)
        chk('Leistung: Einspeisung nach 2 min -> bleibt', L_() == 900)
        e = takt(-700, 200)
        chk('Leistung: Einspeisung nach 5 min -> 900 + 700 - 50 = 1550 (%s)' % L_(), L_() == 1550)
        e = takt(500)
        chk('Leistung: Bezug 500, die Vorgabe ist eine Minute alt -> noch 1550', L_() == 1550)
        e = takt(500)
        chk('Leistung: Bezug 500 nach zwei Minuten -> 1050 (%s)' % L_(), L_() == 1050 and T('climate.t_wp') == 24.0)
        e = takt(900, 120)
        chk('Leistung: Bezug 900 -> kleinste 600', L_() == 600)
        e = takt(900, 150)
        chk('Netz-Stopp wartet, solange die kleinere Leistung noch nicht wirken kann (%s)' % e['status'], T('climate.t_wp') == 24.0)
        e = takt(900, 200)
        chk('Bezug trotz kleinster Leistung -> Stopp, Leistung zurueck auf den Grundwert (%s)' % e['status'], T('climate.t_wp') == 21.0 and L_() == 3000.0)
        h.setze('sensor.t_netz', -1000, unit_of_measurement='W')
        zg = dict(zl, leistung_w=2000, leistung_min_w=100)
        e = takt(-1000, 2000, z=zg)
        for i in range(12):   # ein Verbraucher im Haus waechst mit: die Leistung sinkt je Lauf, der Bezug hoert aber nie auf
            e = takt(STOPP_NETZ_W + 20, 100, z=zg)
            if T('climate.t_wp') == 21.0:
                break
        chk('Dauerbezug bei noch senkbarer Leistung -> Stopp nach hoechstens 15 min (%d Laeufe)' % (i + 1), T('climate.t_wp') == 21.0 and 7 <= i + 1 <= 11)
        e = takt(-1000, 2000)
        h.alt['sensor.t_netz'] = 700
        h.schlaf(60)
        frisch()
        e = lauf_('frei', zl, geraet=gz)
        chk('toter Netzwert -> Stopp sofort, auch mit senkbarer Leistung', T('climate.t_wp') == 21.0 and L_() == 3000.0)
        h.alt.clear()
        e = takt(-1000, 2000)
        chk('Leistung: neuer Lauf beginnt beim Planwert, nicht bei der Vorgabe des letzten', L_() == 900)
        e = takt(-1000, 60, z=dict(zl, netz_erlaubt=True))
        chk('Leistung: netz_erlaubt -> Grundwert, WP bleibt angehoben (%s)' % L_(), L_() == 3000.0 and T('climate.t_wp') == 24.0)
        e = takt(-1000, 60, z={})
        chk('Leistung: Zeile ohne Leistung -> Grundwert', L_() == 3000.0 and T('climate.t_wp') == 24.0)
        e = takt(-1000, 60, z=dict(zl, leistung_w='viel'))
        chk('Leistung: Zusatz ist keine Zahl -> Grundwerte, Status sagt es (%s)' % e['status'], 'leistung_w' in str(e['status']) and T('climate.t_wp') == 21.0)
        e = takt(-1000, 2000)
        for i in range(4):
            e = takt(-1000, 500)
        e = takt(-1000, 60, wort='gesperrt')
        chk('gesperrt: Leistung zurueck auf dem Grundwert', L_() == 3000.0 and T('select.t_modus') == 'standby')
        for i in range(4):
            e = takt(-1000, 500, wort='normal')
        chk('Leistung an einem Geraet ohne den Griff -> nichts gestellt', lauf_('frei', zl, geraet=g) and L_() == 3000.0 and T('climate.t_wp') == 24.0)
        for i in range(5):
            h.schlaf(500)
            frisch()
            lauf_('normal', geraet=g)
        dv = WpHaTeil(h, g, 'sg_ready', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr, motor_ordner=mo)

        def steht(gesch, setz, grund=45.0, ist=None, zu=None):
            dv.G = {'anheben': [dict(setz, entity='number.k')], 'sperren': [dict(zu or {'plus': -5}, entity='number.k')]}
            dv._werte = {'number.k': {'state': str(gesch if ist is None else ist), 'attributes': {'min': 20, 'max': 47, 'step': 1}}}
            return dv._angehoben({'g_akku': {'number.k': {'geschrieben': gesch, 'basis': grund}}})
        chk('WP_GRENZE_V1: gehoben bis 48, danach max 47 -> bleibt eine Anhebung (sonst griffe der Netz-Stopp nicht)', steht(48.0, {'plus': 5}) and steht(50.0, {'plus': 5}) and steht(41.0, {'plus': -5}))
        chk('WP_GRENZE_V1: gesperrter Wert, Grundwert, mehr als plus und Hand sind keine', not any([steht(40.0, {'plus': 5}), steht(45.0, {'plus': 5}), steht(51.0, {'plus': 5}), steht(48.0, {'plus': 5}, ist=49), steht(39.0, {'plus': -5}), steht(46.0, {'plus': -5})]))
        chk('ANGEHOBEN_GENAU_V1: gesperrt fest 40, Grundwert 38, plus 5 -> 40 ist gesperrt, 41 und 43 sind angehoben (auch andersherum und mit sperren plus)', not steht(40.0, {'plus': 5}, 38.0, zu={'wert': 40})
            and steht(41.0, {'plus': 5}, 38.0, zu={'wert': 40}) and steht(43.0, {'plus': 5}, 38.0, zu={'wert': 40}) and not steht(40.0, {'plus': -5}, 42.0, zu={'wert': 40})
            and not steht(40.0, {'plus': 5}, 38.0, zu={'plus': 2}) and steht(43.0, {'plus': 5}, 38.0, zu={'plus': 2}))
        chk('ANGEHOBEN_GENAU_V1: fester Wert von anheben', steht(46.0, {'wert': 46}) and not steht(40.0, {'wert': 46}))
        h.setze('sensor.t_netz', -800, unit_of_measurement='W')
        n = len(h.log)
        e = lauf_('frei', {'netz_erlaubt': True}, scharf=False)
        chk('ohne --scharf: Schatten, nichts gesendet', str(e['status']).startswith('SCHATTEN') and len(h.log) == n)
        an.st = 'eigen'
        e = lauf_('frei', {'netz_erlaubt': True})
        chk('Steller eigen (Kontakt): FREMD, nichts gesendet', str(e['status']).startswith('FREMD') and len(h.log) == n)
        an.st = 'ha_profil'
        gx = _geraet()
        gx['stellweg'] = 'hausakku'
        e = lauf(gx, h, True, tr, ap, dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone(), an)
        chk('Stellweg nicht sg_ready -> FEHLER, stellt nichts', str(e['status']).startswith('FEHLER') and len(h.log) == n)
        # --- GRIFF_MODUS_V1: sperren ueber "Ausschalten" am Thermostat (Panasonic-Cloud, SmartThings) ---
        class _HaAus(_Ha):
            """Aquarea: ausgeschaltet zeigt der Thermostat als Minimum, Maximum und Soll die Ist-Temperatur"""
            def zustand(self, eid):
                z = _Ha.zustand(self, eid)
                if eid == 'climate.t_wp' and isinstance(z, dict) and z['state'] == 'off':
                    z['attributes'] = dict(z['attributes'], temperature=33, min_temp=33, max_temp=33)
                return z
        an.st = 'ha_profil'
        hx = _HaAus(h.t)
        hx.setze('climate.t_wp', 'heat', temperature=21, min_temp=10, max_temp=30, target_temp_step=1, hvac_modes=['off', 'heat', 'cool'])
        hx.setze('sensor.t_netz', -800, unit_of_measurement='W')
        gm = _geraet()
        gm['schalten']['griffe'] = {'anheben': [{'entity': 'climate.t_wp', 'plus': 3}], 'sperren': [{'entity': 'climate.t_wp', 'wert': 'off'}]}
        trm = tempfile.mkdtemp(prefix='wp_modus_', dir=tmp)
        os.makedirs(os.path.join(trm, 'sg_ready'))
        open(os.path.join(trm, 'sg_ready', rahmen.MARKER), 'w').close()

        def modus_lauf(wort, zus=None, modus=True, nach=60):
            hx.t += nach
            _absicht(ap, hx.t, wort, zus)
            rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'um': rahmen.iso(dt.datetime.fromtimestamp(hx.t, dt.timezone.utc).astimezone())})
            w = {'fassung': 'WAERME_WAECHTER_V1', 'wp': WAECHTER_WP, 'stand': rahmen.iso(dt.datetime.fromtimestamp(hx.t, dt.timezone.utc).astimezone())}
            if modus:
                w['modus'] = WAECHTER_MODUS
            rahmen.atomar(os.path.join(trm, 'waechter.json'), w)
            n0 = len(hx.log)
            dv = WpHaTeil(hx, gm, 'sg_ready', uhr=hx.uhr, schlaf=hx.schlaf, mono=hx.uhr, motor_ordner=mo)
            e_ = lauf(gm, hx, True, trm, ap, dt.datetime.fromtimestamp(hx.t, dt.timezone.utc).astimezone(), an, teil=dv)
            return e_, [(x[1], json.loads(x[2]).get('hvac_mode', json.loads(x[2]).get('temperature'))) for x in hx.log[n0:]]
        e, L = modus_lauf('gesperrt', modus=False)
        chk('GRIFF_MODUS_V1: ohne neuen Waechter wird nichts ausgeschaltet (%s %s)' % (e['status'], L), L == [] and WAECHTER_MODUS in e['status'] and hx.z['climate.t_wp']['state'] == 'heat')
        e, L = modus_lauf('gesperrt')
        chk('GRIFF_MODUS_V1: gesperrt schaltet aus (%s %s)' % (e['status'], L), str(e['status']).startswith('OK') and L == [('set_hvac_mode', 'off')])
        chk('GRIFF_MODUS_V1: Grundwert ist die Betriebsart, eigener Schluessel (%s)' % e.get('basis'), e.get('basis') == {'climate.t_wp@modus': 'heat'})
        e, L = modus_lauf('frei', {'netz_erlaubt': True})
        chk('GRIFF_MODUS_V1: frei -- erst nur einschalten (%s)' % L, L == [('set_hvac_mode', 'heat')])
        e, L = modus_lauf('frei', {'netz_erlaubt': True})
        chk('GRIFF_MODUS_V1: im naechsten Lauf angehoben, vom echten Soll aus (%s)' % L, L == [('set_temperature', 24)])
        e, L = modus_lauf('normal', nach=3600)
        chk('GRIFF_MODUS_V1: normal stellt die 21 zurueck (%s)' % L, L == [('set_temperature', 21)] and hx.z['climate.t_wp']['state'] == 'heat')
        chk('GRIFF_MODUS_V1: eine Betriebsart, die das Geraet nicht hat, ist ein Fehler',
            soll_werte({'sperren': [{'entity': 'climate.t_wp', 'wert': 'standby'}]}, 'sperren', {'climate.t_wp@modus': hx.zustand('climate.t_wp')}, {})[2] is not None)
        # Funde der Zweitpruefung: angehoben -> ausschalten; Soll kurz nicht gemeldet; Betriebsart zum Anheben
        for _i in range(35):   # ueber den Mindestlauf
            modus_lauf('frei', {'netz_erlaubt': True})
        e, L = modus_lauf('gesperrt')
        chk('GRIFF_MODUS_V1: angehoben, dann gesperrt -- erst die 21 zurueck, dann aus, keine Hand (%s %s)' % (e['status'], L), str(e['status']).startswith('OK') and L == [('set_temperature', 21), ('set_hvac_mode', 'off')])
        e, L = modus_lauf('gesperrt')
        chk('GRIFF_MODUS_V1: die Soll-Temperatur eines ausgeschalteten Geraets ist keine Hand (%s %s)' % (e['status'], L), str(e['status']).startswith('OK') and L == [])
        modus_lauf('normal', nach=3600)
        chk('GRIFF_MODUS_V1: danach heizt sie wieder mit 21', hx.z['climate.t_wp']['state'] == 'heat' and hx.z['climate.t_wp']['attributes']['temperature'] == 21)
        SO = []
        for i in range(3):
            hx.z['climate.t_wp']['attributes']['temperature'] = SO[-1] if SO else 21
            modus_lauf('frei', {'netz_erlaubt': True})
            SO.append(hx.z['climate.t_wp']['attributes']['temperature'])
            hx.z['climate.t_wp']['attributes']['temperature'] = None
            modus_lauf('frei', {'netz_erlaubt': True})
        hx.z['climate.t_wp']['attributes']['temperature'] = SO[-1]
        e, L = modus_lauf('normal', nach=3600)
        chk('GRIFF_MODUS_V1: fehlt die Soll-Temperatur zwischendurch, schaukelt sie sich nicht hoch (%s, zurueck %s)' % (SO, L), SO == [24, 24, 24] and hx.z['climate.t_wp']['attributes']['temperature'] == 21)
        gm['schalten']['griffe'] = {'anheben': [{'entity': 'climate.t_wp', 'wert': 'cool'}, {'entity': 'climate.t_wp', 'plus': 3}], 'sperren': [{'entity': 'climate.t_wp', 'wert': 'off'}]}
        for _i in range(3):
            modus_lauf('frei', {'netz_erlaubt': True})
        hx.z['climate.t_wp']['attributes']['temperature'] = 18
        e, L = modus_lauf('frei', {'netz_erlaubt': True})
        chk('GRIFF_MODUS_V1: neben einer Betriebsart zum Anheben zaehlt die Hand an der Soll-Temperatur (%s %s)' % (e['status'], L), 'Hand' in str(e['status']) and L == [])
        hx.z['climate.t_wp']['attributes']['temperature'] = 21
        hx.z['climate.t_wp']['state'] = 'heat'
        modus_lauf('normal', nach=3600)
        gm['schalten']['griffe'] = {'anheben': [{'entity': 'climate.t_wp', 'wert': 'cool'}], 'sperren': [{'entity': 'climate.t_wp', 'wert': 'off'}]}
        LL = [modus_lauf('frei', {'netz_erlaubt': True})[1] for _i in range(4)]
        chk('GRIFF_MODUS_V1: eine Betriebsart zum Anheben bleibt stehen, kein Hin und Her (%s)' % LL, LL == [[('set_hvac_mode', 'cool')], [], [], []])
        modus_lauf('normal', nach=3600)
        dev = WpHaTeil(h, g, 'sg_ready')
        chk('Faehigkeiten: frei/gesperrt/normal, Zusaetze wie SG-Ready', dev.faehigkeiten()['woerter'] == ['frei', 'gesperrt', 'normal']
            and 'schwelle_w' in dev.faehigkeiten()['zusaetze'] and 'startschranke_c' in dev.faehigkeiten()['auskunft'])
    finally:
        tg.motor_scharf_grund, tg.motor_sofort = tg_alt
        os.environ.pop(rahmen.MOTOR_ORDNER_ENV, None)
    _selbsttest_leistung(chk)   # WP_LEISTUNG_V1: Geraete, die runden, spaet melden, ablehnen
    _selbsttest_thermostat(chk)   # THERMOSTAT_V1
    _selbsttest_sperre(chk)   # WAERME_FEHLT_V1
    _selbsttest_netz_nie(chk)   # NETZ_NIE_V1
    from basis import anschluss as anschluss_
    anschluss_.mit_last(_selbsttest_last, chk)   # ANSCHLUSS_LAST_V1
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


class _HaTraege(_Ha):
    """number.t_leistung rundet auf rund_w und meldet eine neue Zahl erst nach spaet_s"""
    rund_w, spaet_s = 0.0, 0.0

    def zustand(self, eid):
        for x in list(getattr(self, 'kommt', [])):
            if x[0] <= self.t:
                self.kommt.remove(x)
                self.z[x[1]]['state'] = x[2]
        return _Ha.zustand(self, eid)

    def dienst(self, domain, dienst, daten):
        eid = daten.get('entity_id')
        if domain != 'number' or eid != 'number.t_leistung':
            return _Ha.dienst(self, domain, dienst, daten)
        vor = self.z[eid]['state']
        r = _Ha.dienst(self, domain, dienst, daten)
        neu = self.z[eid]['state']
        if self.rund_w and neu != vor:
            neu = str(round(float(neu) / self.rund_w) * self.rund_w)
        self.z[eid]['state'] = vor if self.spaet_s else neu
        if self.spaet_s:
            self.kommt = getattr(self, 'kommt', []) + [(self.t + self.spaet_s, eid, neu)]
        return r


def _selbsttest_leistung(chk):   # WP_LEISTUNG_V1
    from basis import treiber_geraet as tg
    tg_alt = tg.motor_scharf_grund, tg.motor_sofort
    tg.motor_scharf_grund, tg.motor_sofort = (lambda n, wp=False: None), (lambda n, wp=False: False)

    class Welt(object):
        """eine frische Anlage: takt() = eine Minute, T() = Soll-Temperatur, L() = Zahl der Leistung"""

        def __init__(self, grund=3000, rund=0, spaet=0, anheben=None, ohne=False):
            tmp = tempfile.mkdtemp(prefix='wp_ha_l_')
            self.mo, self.tr, self.ap = (os.path.join(tmp, x) for x in ('motor', 'treiber', 'absicht.json'))
            os.makedirs(os.path.join(self.mo, 'lauf'))
            os.makedirs(os.path.join(self.tr, 'sg_ready'))
            open(os.path.join(self.tr, 'sg_ready', rahmen.MARKER), 'w').close()
            self.h = _HaTraege(1798714800.0 + 60)
            self.h.z.update(_welt(0).z)
            self.h.rund_w, self.h.spaet_s = rund, spaet
            self.h.setze('number.t_leistung', grund, min=300, max=3000, step=10, unit_of_measurement='W')
            self.h.setze('switch.t_immer', 'on')
            self.g = _geraet()
            if not ohne:
                self.g['schalten']['griffe']['leistung'] = [{'entity': 'number.t_leistung', 'wert': '$w', 'einheit': 'W'}]
            if anheben:
                self.g['schalten']['griffe']['anheben'] = anheben
            self.z = {'leistung_w': 900, 'leistung_min_w': 600, 'leistung_max_w': 2000}

        def takt(self, netz, sek=60, wort='frei', z=None, vorher=None, motor=True):
            self.h.schlaf(sek)
            jetzt_ = rahmen.iso(dt.datetime.fromtimestamp(self.h.t, dt.timezone.utc).astimezone())
            rahmen.atomar(os.path.join(self.mo, 'lauf', 'zustand.json'), {'laeuft': True, 'um': jetzt_})
            rahmen.atomar(os.path.join(self.tr, 'waechter.json'), {'fassung': 'WAERME_WAECHTER_V1', 'stand': jetzt_, 'wp': WAECHTER_WP})
            self.h.setze('sensor.t_netz', netz, unit_of_measurement='W')
            _absicht(self.ap, self.h.t, wort, self.z if z is None else z)
            os.environ[rahmen.MOTOR_ORDNER_ENV] = self.mo
            dev = WpHaTeil(self.h, self.g, 'sg_ready', uhr=self.h.uhr, schlaf=self.h.schlaf, mono=self.h.uhr, motor_ordner=self.mo)
            self.e = lauf(self.g, self.h, True, self.tr, self.ap, dt.datetime.fromtimestamp(self.h.t, dt.timezone.utc).astimezone(), _Anlage(), teil=dev)
            return self.e

        def aus(self):
            """ausgeschaltet: der Rahmen stellt zurueck (beenden)"""
            dev = WpHaTeil(self.h, self.g, 'sg_ready', uhr=self.h.uhr, schlaf=self.h.schlaf, mono=self.h.uhr, motor_ordner=self.mo)
            dev.ablage = os.path.join(self.tr, 'sg_ready')
            return rahmen.beenden('sg_ready', dev, True, None, self.tr, dt.datetime.fromtimestamp(self.h.t, dt.timezone.utc).astimezone(), _Anlage())

        def T(self):
            return self.h.z['climate.t_wp']['attributes']['temperature']

        def L(self):
            return _zahl(self.h.z['number.t_leistung']['state'])

        def sendungen(self):
            return [json.loads(x[2])['value'] for x in self.h.log if x[1] == 'set_value' and 't_leistung' in x[2]]
    try:
        tg.ANSAGE = True   # GERAET_ANGESAGT_V1: die Sonne wechselt, die Leistung folgt ihr schon vor dem Start; die Frage der Integration liegt je 20 s nach dem Lauf
        w = Welt(grund=2800)
        r_, E_ = [], ['climate.t_wp', 'number.t_leistung', 'water_heater.t_ww']
        for netz_ in (-900, -1000, -1130):
            w.takt(netz_, 40, z=dict(w.z, leistung_w=-netz_)); n = len(w.h.log); w.h.schlaf(20); r_.append((n, w.T(), sorted(w.e['stellt_hier']), w.e['grund'] == tg.ANSAGE_GRUND))
        tg.ANSAGE = False
        chk('LEISTUNG_ANGESAGT: die Leistung aendert sich jede Minute, gestartet wird trotzdem im naechsten Lauf (%s)' % r_, r_[0] == (0, 21.0, E_, True) and r_[1][1:] == (24.0, E_, False))
        tg.ANSAGE = True
        w = Welt(anheben=[{'entity': 'climate.t_wp', 'plus': 3}])
        w.g['schalten']['griffe']['sperren'] = [{'entity': 'climate.t_wp', 'wert': 15}, {'entity': 'select.t_modus', 'wert': 'standby'}]
        r_ = []
        for wort_ in ['frei'] * 40 + ['gesperrt']:   # der Mindestlauf ist um
            w.takt(-2000, 40, wort=wort_); w.h.schlaf(20); r_.append((w.T(), w.h.z['select.t_modus']['state'], w.e['status'][:30]))
        r2_ = []
        for wort_ in ['gesperrt'] * 60 + ['frei'] * 4:
            w.takt(-2000, 40, wort=wort_); w.h.schlaf(20); r2_.append((w.T(), w.h.z['select.t_modus']['state'], w.e.get('angesagt')))
        d_ = w.h.dienst
        w.h.dienst = lambda *a_: []   # angenommen, das Geraet meldet noch nichts
        for wort_ in ['frei'] * 40 + ['gesperrt']:
            w.takt(-2000, 40, wort=wort_); w.h.schlaf(20)
        w.h.dienst = d_
        tg.ANSAGE = False
        chk('WERT_ANGESAGT_V1 sperren -> anheben an derselben Entity: erst angesagt, dann ganz, nie halb (%s)' % r2_[-4:], r2_[-5:] == [(15.0, 'standby', None), (15.0, 'standby', {'climate.t_wp': 24.0})] + [(24.0, 'auto', None)] * 3)
        chk('WERT_ANGESAGT_V1 anheben -> sperren wartet nicht, steht aber im selben Lauf im Bericht (%s %s)' % (w.e.get('stellt_hier'), w.e.get('angesagt')), (w.e.get('stellt_hier') or {}).get('climate.t_wp') == 24.0 and w.e.get('angesagt') == {'climate.t_wp': 15.0})
        chk('GERAET_ANGESAGT_V1 anheben -> sperren an derselben Entity: sofort und ganz, nie halb (%s)' % (r_[:2] + r_[-2:]), [x[:2] for x in r_[:2] + r_[-2:]] == [(21.0, 'auto'), (24.0, 'auto'), (24.0, 'auto'), (15.0, 'standby')])
        w = Welt(grund=2800, rund=400)
        w.takt(-1000, 2000)
        r_ = [w.L()]
        for i in range(8):
            w.takt(-900 if i < 5 else -20, 100)
            r_.append(w.L())
        chk('LEISTUNG_TRAEGE rundet auf 400 W: folgt weiter der Sonne, Grundwert bleibt 2800 im Kanal (%s)' % r_, r_[0] == 800 and max(r_) >= 1600 and w.e['basis'].get('number.t_leistung') == 2800.0 and w.T() == 24.0)
        n = len(w.sendungen())
        for i in range(10):
            w.takt(-20)
        chk('LEISTUNG_TRAEGE gerundet angekommen -> nicht neu gesendet (%d, %d)' % (n, len(w.sendungen()) - n), len(w.sendungen()) == n and n <= 3)
        w.takt(-1000, 2000, wort='normal')
        chk('LEISTUNG_TRAEGE rundet: Rueckzug stellt den Grundwert 2800 (%s)' % w.L(), w.L() == 2800 and w.T() == 21.0)

        w = Welt(spaet=45)
        w.takt(-1000, 2000)
        r_, st_ = [], [str(w.e['status'])[:6]]
        for i in range(14):
            w.takt(-900 if i < 9 else -20)
            r_.append(w.L())
            st_.append(str(w.e['status'])[:6])
        chk('LEISTUNG_TRAEGE meldet 45 s spaeter: WP laeuft, folgt der Sonne, keine Hand (%s)' % r_, r_[0] == 900 and r_[-1] > 1500 and not [x for x in st_ if x[:2] != 'OK'] and w.T() == 24.0 and w.e['basis'].get('number.t_leistung') == 3000.0)
        for i in range(3):
            w.takt(-20, 1000, wort='normal')
        chk('LEISTUNG_TRAEGE meldet spaeter: Rueckzug stellt den Grundwert (%s)' % w.L(), w.L() == 3000 and w.T() == 21.0)

        w = Welt(spaet=400)
        w.takt(-1000, 2000)
        r_, st_ = [], []
        for i in range(20):
            w.takt(-900 if i < 8 else -20)
            r_.append(w.L())
            st_.append(str(w.e['status'])[:6])
        chk('LEISTUNG_TRAEGE meldet erst, wenn schon die naechste Zahl gesendet ist: keine Hand (%s %s)' % (r_, sorted(set(st_))), 900 in r_ and r_[-1] > 1500 and st_[-1][:2] == 'OK' and 'PAUSE:' not in st_ and w.e['basis'].get('number.t_leistung') == 3000.0)

        w = Welt()
        w.h.klebt.add('number.t_leistung')
        for i in range(12):
            w.takt(-1000, 2000 if not i else 60)
        n = len(w.sendungen())
        chk('LEISTUNG nimmt keine Zahl an: gesendet hoechstens alle drei Minuten (%d in 12), WP bleibt angehoben, Grund sagt es (%s)' % (n, w.e.get('grund')), 2 <= n <= 6 and w.T() == 24.0 and 'nicht an' in str(w.e.get('grund')))

        w = Welt()
        w.takt(-1000, 2000)
        w.h.setze('climate.t_wp', 'heat', temperature=22.5, min_temp=10, max_temp=30, target_temp_step=0.5, current_temperature=20.5)
        w.takt(-1000)
        w.takt(-1000)
        r_ = []
        for i in range(70):
            w.takt(500)
            r_.append(w.L())
        i = r_.index(3000) if 3000 in r_ else None
        chk('LEISTUNG Hand an der Soll-Temperatur: die kleine Leistung bleibt danach nicht stehen (nach %s min, %s)' % (i, w.T()), i is not None and i <= 62 and w.L() == 3000 and w.T() == 22.5)

        w = Welt(spaet=200)
        w.takt(-1000, 2000)
        r_ = []
        for i, n_ in enumerate([-20] * 6 + [-1500] + [3000] * 3 + [-20] * 12):   # 2000 kommt erst an, als schon wieder 600 gesendet ist
            w.takt(n_)
            r_.append((w.L(), str(w.e['status'])[:6]))
        chk('LEISTUNG_TRAEGE eine ueberholte Zahl von uns kommt spaet an: keine Hand (%s)' % r_, 2000 in [x[0] for x in r_] and r_[-1] == (600, 'OK: st') and 'PAUSE:' not in [x[1] for x in r_]
            and w.e['basis'].get('number.t_leistung') == 3000.0)

        w = Welt(spaet=90)
        w.z = {'leistung_w': 2800, 'leistung_min_w': 600, 'leistung_max_w': 3000}
        w.takt(-5000, 2000)
        r_ = []
        for i in range(6):
            w.takt(-20)
            r_.append((w.L(), str(w.e['status'])[:6]))
        b = w.e['basis'].get('number.t_leistung')
        for i in range(40):
            w.takt(-20, 60, wort='normal')
        chk('LEISTUNG_TRAEGE Vorgabe nahe am Grundwert, spaet gemeldet: keine Hand, Grundwert bleibt (%s %s %s)' % (r_, b, w.L()), r_[-1][0] == 2800 and 'PAUSE:' not in [x[1] for x in r_] and b == 3000 and w.L() == 3000)

        w = Welt(rund=1000)   # 2800 wird 3000, der Grundwert
        w.z = {'leistung_w': 2800, 'leistung_min_w': 600, 'leistung_max_w': 3000}
        w.takt(-5000, 2000)
        st_ = []
        for i in range(12):
            w.takt(-20)
            st_.append(str(w.e['status'])[:6])
        chk('LEISTUNG_TRAEGE auf den Grundwert gerundet: keine Hand, danach Ruhe (%s, %d)' % (st_, len(w.sendungen())), 'PAUSE:' not in st_ and st_[-1] == 'OK: st' and len(w.sendungen()) <= 3)

        w = Welt(rund=1000)
        w.z = {'leistung_w': 2000, 'leistung_min_w': 600, 'leistung_max_w': 3000}
        w.takt(-5000, 2000)
        st_ = [w.L()]
        for i in range(12):
            w.takt(-850 if i < 6 else -20)
            st_.append((w.L(), str(w.e['status'])[:6]))
        chk('LEISTUNG_TRAEGE mitten im Lauf auf den Grundwert gerundet: keine Hand (%s)' % st_, st_[0] == 2000 and st_[-1] == (3000, 'OK: st') and 'PAUSE:' not in [x[1] for x in st_[1:]])

        # dritter Pruefer 23.12.2026: Neustart, bevor das Geraet den Grundwert meldet; eigene Ruecknahme kommt spaet; eigene Grenze des Geraets; Hand
        def laeuft(**k):
            w = Welt(**k)
            w.takt(-1000, 2000)
            for i in range(12):
                w.takt(-700 if i < 7 else -20)
            return w
        for nach in (5, 30):
            w = laeuft(spaet=45)
            lief = w.L()
            w.aus()
            w.takt(-1000, nach)
            w.takt(-1000)
            b = w.e['basis'].get('number.t_leistung')
            for i in range(40):
                w.takt(-20, wort='normal')
            chk('BEENDEN_BESTAETIGT_V1 Neustart nach %d s: der Grundwert bleibt (lief %s, %s, %s)' % (nach, lief, b, w.L()), lief != 3000 and b == 3000 and w.L() == 3000)
        w = laeuft()
        w.aus()
        chk('BEENDEN_BESTAETIGT_V1 bestaetigt: nichts bleibt gemerkt', not (rahmen.json_lesen(os.path.join(w.tr, 'sg_ready', 'zustand.json'))[0] or {}).get('g_akku'))

        w = laeuft(spaet=90)
        w.aus()
        st_ = []
        for i in range(8):
            w.takt(-1000)
            st_.append(str(w.e['status'])[:6])
        for i in range(40):
            w.takt(-20, wort='normal')
        chk('LEISTUNG aus und gleich wieder an, spaet gemeldet: der eigene Grundwert ist keine Hand (%s %s)' % (st_, w.L()), 'PAUSE:' not in st_ and w.L() == 3000)

        w = Welt()
        w.takt(-1000, 2000, z=dict(w.z, leistung_w=1500))
        dienst_ = w.h.dienst

        def unten(domain, dn, daten):   # geht nicht unter 1200 W, sagt es aber nicht
            return dienst_(domain, dn, dict(daten, value=max(1200, daten['value'])) if domain == 'number' else daten)
        w.h.dienst = unten
        st_ = []
        for i in range(30):
            w.takt(1200)
            st_.append(str(w.e['status'])[:6])
        chk('LEISTUNG eigene Grenze des Geraets ist keine Hand, bei Bezug endet die Anhebung (%s %s %s)' % (sorted(set(st_)), w.L(), w.T()), 'PAUSE:' not in st_ and w.L() == 3000 and w.T() == 21.0)

        w = Welt(spaet=240)   # dieselbe Grenze gleich bei der ersten Zahl, und die Meldung kommt nach vier Minuten
        dienst_ = w.h.dienst
        w.h.dienst = unten
        st_ = []
        for i in range(60):
            w.takt(-1000 if i == 0 else -20, 2000 if i == 0 else 60, wort='frei' if i < 30 else 'normal')
            st_.append(str(w.e['status'])[:6])
        chk('LEISTUNG erste Meldung spaet und an der Grenze des Geraets: keine Hand, Grundwert bleibt (%s %s)' % (sorted(set(st_)), w.L()), 'PAUSE:' not in st_ and w.L() == 3000)

        w = Welt(spaet=330)   # die Meldung gehoert zur ersten Zahl, inzwischen ist eine andere gesendet
        dienst_, soll_ = w.h.dienst, []

        def unten_(domain, dn, daten):
            if domain == 'number':
                soll_.append(daten['value'])
            return unten(domain, dn, daten)
        w.h.dienst = unten_
        st_ = []
        for i in range(60):
            w.takt((-300, -300, -2500, -2500, 300, 300)[min(i // 2, 5)], 2000 if i == 0 else 60, wort='frei' if i < 22 else 'normal', z=dict(w.z, leistung_w=2000))
            st_.append(str(w.e['status'])[:6])
        chk('LEISTUNG spaete Meldung zu einer frueheren Zahl: keine Hand, Grundwert bleibt (%s %s %s)' % (soll_[:3], sorted(set(st_)), w.L()), soll_[0] < 1200 < soll_[2] and 'PAUSE:' not in st_ and w.L() == 3000)

        w = Welt()   # faehrt nur 100 W je Minute nach
        dienst_, soll_ = w.h.dienst, []

        def rampe(domain, dn, daten):
            if domain != 'number':
                return dienst_(domain, dn, daten)
            soll_[:] = [daten['value']]
            return []
        w.h.dienst = rampe
        st_ = []
        for i in range(70):
            if soll_:
                i_ = w.L()
                w.h.z['number.t_leistung']['state'] = str(i_ + max(-100, min(100, soll_[0] - i_)))
            w.takt(-1000 if i == 0 else -20, 2000 if i == 0 else 60, wort='frei' if i < 35 else 'normal')
            st_.append(str(w.e['status'])[:6])
        chk('LEISTUNG faehrt langsam nach: keine Hand, Grundwert bleibt (%s %s)' % (sorted(set(st_)), w.L()), 'PAUSE:' not in st_ and w.L() == 3000)

        w = Welt()
        w.h.klebt.add('number.t_leistung')
        w.takt(-1000, 2000)
        for i in range(20):
            w.takt(-20)
        w.h.z['number.t_leistung']['state'] = '2500'
        w.h.klebt.clear()
        for i in range(40):
            w.takt(-20, wort='normal' if i > 4 else 'frei')
        chk('LEISTUNG nie angekommen, dann stellt der Mensch 2500: sein Wert bleibt (%s)' % w.L(), w.L() == 2500)

        w = laeuft()
        for i in range(12):
            w.takt(-20)
        g_ = w.L()
        w.h.z['number.t_leistung']['state'] = str(g_ - 200)
        w.takt(-20)
        chk('LEISTUNG laengst angekommen, dann 200 W daneben: das ist der Mensch (%s)' % w.e['status'][:20], str(w.e['status']).startswith('PAUSE') and w.L() == g_ - 200)

        def wirft(w):
            alt_ = w.h.dienst

            def dienst(domain, dienst_, daten):
                if daten.get('entity_id') == 'number.t_leistung':
                    w.h.log.append((domain, dienst_, json.dumps(daten)))
                    raise IOError('HTTP 500')
                return alt_(domain, dienst_, daten)
            w.h.dienst = dienst
        w = Welt()
        w.takt(-1000, 2000)
        wirft(w)
        for i in range(30):
            w.takt(1500)
            if w.T() == 21.0:
                break
        a = i, w.T(), str(w.e['status'])
        chk('LEISTUNG der Dienst der Zahl wirft: die Anhebung geht trotzdem zurueck, der Fehler steht im Status (%s)' % (a,), a[0] <= 16 and a[1] == 21.0 and a[2].startswith('FEHLER') and '500' in a[2])
        w = Welt()
        w.takt(-1000, 2000)
        wirft(w)
        z_ = rahmen.json_lesen(os.path.join(w.tr, 'sg_ready', 'zustand.json'))[0]
        dev = WpHaTeil(w.h, w.g, 'sg_ready', uhr=w.h.uhr, schlaf=w.h.schlaf, mono=w.h.uhr, motor_ordner=w.mo)
        e = dev.beenden(z_)
        chk('LEISTUNG Beenden, der Dienst der Zahl wirft: Temperatur zurueck, nicht ok, der Grundwert bleibt gemerkt (%s)' % e, w.T() == 21.0 and e['ok'] is False and z_['g_akku']['number.t_leistung']['basis'] == 3000.0)

        for unlesbar in (True, False):   # Zustand verloren, waehrend die Zahl unlesbar bzw. die erste Sendung noch unterwegs ist
            w = Welt(spaet=0 if unlesbar else 150)
            w.takt(-1000, 2000)
            if unlesbar:
                w.h.z['number.t_leistung']['state'] = 'unavailable'
                w.takt(-1000)
            a = w.e['stellt_hier'].get('number.t_leistung')
            os.remove(os.path.join(w.tr, 'sg_ready', 'zustand.json'))
            w.takt(-1000)
            if unlesbar:
                w.h.z['number.t_leistung']['state'] = '900'
            for i in range(60):
                w.takt(-20, 60, wort='normal')
            chk('LEISTUNG Zustand verloren, Zahl %s: Grundwert kommt aus der Ablage zurueck, der Schutz kennt die Zahl (%s, %s)' % ('unlesbar' if unlesbar else 'unterwegs', w.L(), a), w.L() == 3000 and a == 900)

        w = Welt(grund=1000)
        w.h.z['number.t_leistung']['attributes']['max'] = 1000
        w.z = {'leistung_w': 450, 'leistung_min_w': 300, 'leistung_max_w': 1000}
        w.takt(-460, 2000)
        w.takt(-20)
        w.h.z['number.t_leistung']['state'] = '700'
        w.takt(-20)
        a = str(w.e['status'])[:6]
        w = Welt()
        for n_ in (-1000, -900, -900):
            w.takt(n_, 2000 if n_ == -1000 else 400)
        for i in range(12):
            w.takt(-20)
        b = w.L()
        w.h.z['number.t_leistung']['state'] = '900'
        w.takt(-20)
        chk('LEISTUNG Hand: an einer kleinen Pumpe 250 W daneben, an einer grossen eine lange ueberholte Zahl (%s, %s, %s)' % (a, b, str(w.e['status'])[:6]), a == 'PAUSE:' and b > 1200 and str(w.e['status'])[:6] == 'PAUSE:')

        w = Welt()
        w.h.klebt.add('number.t_leistung')
        for i in range(90):
            w.takt(-1000, 2000 if not i else 60)
        a = len(w.sendungen())
        for i in range(60):
            w.takt(-1000)
        chk('LEISTUNG nimmt nie eine Zahl an: bald nur noch alle Viertelstunde versucht (%d in der letzten Stunde)' % (len(w.sendungen()) - a), 1 <= len(w.sendungen()) - a <= 5)

        w = Welt(anheben=[{'entity': 'climate.t_wp', 'plus': 3}])
        w.h.klebt.add('climate.t_wp')
        w.takt(-1000, 2000)
        a = w.L()
        for _ in range(5):   # ein beschlossener Start gilt drei Minuten (START_GILT_S)
            w.takt(800)
        chk('LEISTUNG Anheben wird nicht angenommen: die kleine Leistung bleibt nicht stehen, waehrend der Start wartet (%s, %s)' % (a, w.L()), a == 900 and w.L() == 3000)

        w = Welt(anheben=[{'entity': 'switch.t_immer', 'wert': 'on'}])
        w.takt(-1000, 2000)
        r_ = [w.L()]
        w.takt(500, 130)
        r_.append(w.L())
        for i in range(4):
            w.takt(900, 200)
        chk('LEISTUNG anheben steht schon auf seinem Wert: folgt und stoppt trotzdem (%s, %s)' % (r_, w.L()), r_ == [900, 600] and w.L() == 3000)

        w = Welt()
        zs = dict(w.z, schwelle_w=2000, leistung_w=2000)
        w.takt(-900, 2000, z=zs)
        chk('LEISTUNG Start genuegt die Sonne fuer die kleinste Leistung (Schwelle 2000, da sind 900): %s' % w.L(), w.T() == 24.0 and w.L() == 900)
        w = Welt()
        w.takt(-500, 2000, z=zs)
        a = w.T()
        w = Welt(ohne=True)
        w.takt(-900, 2000, z=zs)
        chk('LEISTUNG unter der kleinsten kein Start, ohne die Zahl gilt die volle Schwelle', a == 21.0 and w.T() == 21.0)

        w = Welt()
        w.takt(-1000, 2000)
        w.h.z['number.t_leistung']['state'] = 'unavailable'
        w.takt(-1000)
        a = w.T(), 'nicht lesbar' in str(w.e.get('grund'))
        for i in range(8):
            w.takt(-1000, 500, wort='gesperrt')
        b = w.h.z['select.t_modus']['state']
        w.h.z['number.t_leistung']['state'] = '900'
        w.takt(-1000, 60, wort='gesperrt')
        chk('LEISTUNG nicht lesbar: Anheben und Sperren gehen weiter, danach Grundwert (%s %s %s)' % (a, b, w.L()), a == (24.0, True) and b == 'standby' and w.L() == 3000)
        w = Welt()
        w.takt(-5000, 2000, z={'leistung_w': 1800, 'leistung_min_w': 600})
        a = w.L()
        w.takt(-900, 400, z={'leistung_w': 1800, 'leistung_min_w': 600})
        chk('LEISTUNG Plan kennt die volle Leistung nicht -> ohne ihren Zaehler hoechstens die Referenz-Pumpe (%s, %s)' % (a, w.L()), a == 1800 and w.L() == 2060)
    finally:
        tg.motor_scharf_grund, tg.motor_sofort = tg_alt
        os.environ.pop(rahmen.MOTOR_ORDNER_ENV, None)


def _selbsttest_thermostat(chk):   # THERMOSTAT_V1
    from basis import treiber_geraet as tg
    tmp = tempfile.mkdtemp(prefix='wp_ha_t_')
    mo, tr, ap = (os.path.join(tmp, x) for x in ('motor', 'treiber', 'absicht.json'))
    os.makedirs(os.path.join(mo, 'lauf'))
    os.environ[rahmen.MOTOR_ORDNER_ENV] = mo
    h = _Ha(1798714800.0 + 60)
    GG, aus_ = {}, {}
    for i in ('bad', 'flur'):
        GG[i] = {'fassung': 'GERAET_V1', 'id': i, 'stellweg': 'ding_' + i, 'name': i, 'schalten': {'art': 'thermostat', 'entity': 'climate.t_' + i, 'normal': 'frei', 'profil': None},
                 'ziel': {'art': 'absicht'}, 'schutz': {'ablauf_s': 600, 'min_lauf_min': 0, 'hand_min': 60}, 'waerme': {'bauart': 'raum', 'kw': 2, 'plus_k': 1.5}}
        h.setze('climate.t_' + i, 'heat', temperature=21 if i == 'bad' else 18, min_temp=5, max_temp=30, target_temp_step=0.5)
        os.makedirs(os.path.join(tr, 'ding_' + i))
        open(os.path.join(tr, 'ding_' + i, rahmen.MARKER), 'w').close()

    class An(_Anlage):
        def stellweg(self, name):
            return {'name': name, 'platz': None, 'steller': self.st, 'normal': {'wort': 'normal', 'zusatz': {}, 'text': 'x'}, 'schutz': [{'name': 'herzschlag', 'text': 'x'}, {'name': 'fremder_wert', 'text': 'x'}]}
    an = An()
    alt_ = tg.motor_scharf_grund, tg.motor_sofort
    tg.motor_scharf_grund = lambda n, wp=False: None if wp else aus_.get('grund')
    tg.motor_sofort = lambda n, wp=False: bool(aus_.get('grund')) and not wp

    def lauf_(worte=None, minuten=1, wp=WAECHTER_WP, plan=True, wert=None):
        """alle Thermostate, je Minute einmal -> (Soll bad, Soll flur)"""
        for _ in range(minuten):
            t = dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone()
            rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'um': rahmen.iso(t)})
            rahmen.atomar(os.path.join(tr, 'waechter.json'), dict({'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen.iso(t)}, **({'wp': wp} if wp else {})))
            Z = dict({'bauart': 'raum', 'inhalt_pct': 0, 'kw': 2.0}, **({} if wert is None else {'wert': wert}))
            sw = dict(('ding_' + i, {'platz': None, 'status': 'OK', 'zusatz': dict(Z, rang=20), 'zeilen': [{'ab': rahmen.iso(t - dt.timedelta(minutes=1)), 'bis': rahmen.iso(t + dt.timedelta(minutes=20)),
                                                                                                         'wort': w, 'zusatz': Z, 'grund': {'text': 'test'}}]}) for i, w in (worte or {}).items())
            rahmen.atomar(ap, {'fassung': rahmen.ABSICHT_FASSUNG, 'verteiler': 'TEST', 'stand': rahmen.iso(t if plan else t - dt.timedelta(hours=9)), 'status': 'OK', 'plan_status': 'OK', 'stellwege': sw})
            for i, g in GG.items():
                dev = tg.teil_neu(h, g, 'ding_' + i, uhr=h.uhr, schlaf=lambda s_: None, mono=h.uhr, motor_ordner=mo)
                K[i] = tg.geraet_lauf(g, h, True, tr, ap, t, an, list(GG.values()), dev)
            h.t += 60
        return T()

    def T():
        return tuple(h.z['climate.t_' + i]['attributes'].get('temperature') for i in ('bad', 'flur'))
    K = {}
    try:
        r_ = [lauf_({'bad': 'vorladen', 'flur': 'frei'}), K['bad']['grund'], K['flur']['grund'], lauf_({'bad': 'vorladen', 'flur': 'vorladen'}), lauf_({'bad': 'frei', 'flur': 'vorladen'}), lauf_({'bad': 'gern', 'flur': 'aus'})]
        chk('TH1 zwei Thermostate zugleich: vorladen hebt um 1,5 an, frei/gern/aus -> Grundwert (%s)' % r_, r_ == [(22.5, 18), 'Soll-Temperatur angehoben: 21.0 + 1.5 Grad', 'eigene Soll-Temperatur', (22.5, 19.5), (21.0, 19.5), (21.0, 18.0)])
        chk('TH2 nur set_temperature an der eigenen Entity, ohne Netzwert, Art thermostat (%s)' % K['bad']['status'], set(x[:2] for x in h.log) == {('climate', 'set_temperature')} and K['bad']['art'] == 'thermostat')
        lauf_({'bad': 'vorladen'}, 30); r_ = [T(), K['bad']['stellt_hier'], K['bad']['basis'], lauf_({}), K['bad']['grund']]
        chk('TH3 Herzschlag haelt ueber 30 min, vom Grundwert statt immer hoeher; ohne Absicht -> Grundwert (%s)' % r_,
            r_ == [(22.5, 18.0), {'climate.t_bad': 22.5}, {'climate.t_bad': 21.0}, (21.0, 18.0), 'keine frische Absicht -- eigene Soll-Temperatur'])
        lauf_({'bad': 'vorladen'}); r_ = lauf_({'bad': 'vorladen'}, plan=False)
        chk('TH4 alter Plan -> Grundwert (%s)' % (r_,), r_[0] == 21.0)
        lauf_({'bad': 'vorladen'}); h.z['climate.t_bad']['attributes']['temperature'] = 19.0
        r_ = [lauf_({'bad': 'vorladen'}, 55), K['bad']['status'][:5], K['bad']['grund'], lauf_({'bad': 'vorladen'}, 10), lauf_({'bad': 'frei'})]
        chk('TH5 von Hand 19 gilt eine Stunde, danach ist 19 der Grundwert (%s)' % r_, r_ == [(19.0, 18.0), 'PAUSE', 'Soll-Temperatur von Hand verstellt -- die App wartet', (20.5, 18.0), (19.0, 18.0)])
        n = len(h.log); h.z['climate.t_bad']['state'] = 'off'; r_ = [lauf_({'bad': 'vorladen'}, 3), K['bad']['grund'], K['bad']['status'][:19]]
        chk('TH6 Thermostat aus wird nie angehoben und nie gestellt (%s)' % r_, r_ == [(19.0, 18.0), 'Thermostat ist aus -- die App stellt nichts', 'OK: Normalzustand --'[:19]] and len(h.log) == n)
        h.z['climate.t_bad']['state'] = 'heat'; lauf_({'bad': 'vorladen'}); n = len(h.log)
        h.z['climate.t_bad'].update(state='off', attributes=dict(h.z['climate.t_bad']['attributes'], temperature=None)); lauf_({'bad': 'vorladen'}, 20)
        r_ = [K['bad']['status'][:3], K['bad']['stellt_hier'], len(h.log) - n]
        h.z['climate.t_bad'].update(state='heat', attributes=dict(h.z['climate.t_bad']['attributes'], temperature=20.5)); r_.append(lauf_({'bad': 'frei'}))
        chk('TH7 angehoben, dann ausgeschaltet (ohne Soll-Temperatur): kein Fehler, nichts gestellt; wieder an -> Grundwert (%s)' % r_, r_ == ['OK:', {}, 0, (19.0, 18.0)])
        h.z['climate.t_bad']['state'] = 'cool'; r_ = [lauf_({'bad': 'vorladen'}), K['bad']['grund']]
        chk('TH8 beim Kuehlen nie angehoben (%s)' % r_, r_ == [(19.0, 18.0), 'Thermostat heizt gerade nicht -- eigene Soll-Temperatur'])
        h.z['climate.t_bad']['state'] = 'heat'; lauf_({'bad': 'vorladen'}); h.z['climate.t_bad']['state'] = 'cool'; r_ = lauf_({'bad': 'vorladen'})
        chk('TH8b angehoben, dann auf Kuehlen gestellt -> Grundwert (%s)' % (r_,), r_[0] == 19.0)
        h.z['climate.t_bad']['state'] = 'heat'; r_ = [lauf_({'bad': 'vorladen'}, wp=''), K['bad']['status'][:9], K['bad']['grund'], lauf_({'bad': 'vorladen'}), lauf_({'bad': 'vorladen'}, wp='')]
        chk('TH9 ohne den Schutz in Home Assistant nie angehoben; faellt er weg -> Grundwert (%s)' % r_, r_ == [(19.0, 18.0), 'ABGELEHNT', 'Anheben wartet -- eigene Soll-Temperatur', (20.5, 18.0), (19.0, 18.0)])
        lauf_({'bad': 'vorladen'}); aus_['grund'] = 'Not-Aus'; r_ = lauf_({'bad': 'vorladen'}); aus_.clear()
        chk('TH10 Not-Aus -> Grundwert (%s)' % K['bad']['status'], r_[0] == 19.0 and 'RUECKZUG' in K['bad']['status'])
        lauf_({'bad': 'vorladen'}); h.z['climate.t_bad']['state'] = 'off'; n = len(h.log); aus_['grund'] = 'Not-Aus'; lauf_({'bad': 'vorladen'}); aus_.clear()
        dev = ThermostatTeil(h, GG['bad'], 'ding_bad', uhr=h.uhr)
        chk('TH11 aus: auch Not-Aus und Beenden schalten es nicht ein', len(h.log) == n and dev.beenden({'g_akku': {'climate.t_bad': {'basis': 19.0, 'geschrieben': 20.5}}})['gesendet'] == [] and len(h.log) == n)
        h.z['climate.t_bad']['state'] = 'heat'; lauf_({'bad': 'frei'}); lauf_({'bad': 'vorladen'}); h.t += 1200; r_ = lauf_({'bad': 'vorladen'})
        chk('TH12 nach 20 min ohne Lauf erst zurueck auf den Grundwert (%s)' % K['bad']['status'], r_[0] == 19.0)
        r_ = [lauf_({'bad': 'absenken', 'flur': 'absenken'}, wert=14.0), K['bad']['grund'], lauf_({'bad': 'absenken'}, 5, wert=14.2)[0], lauf_({'bad': 'vorladen'})[0], lauf_({'bad': 'absenken'}, wert=14.0)[0], lauf_({'bad': 'frei', 'flur': 'frei'})]
        chk('TH17 URLAUB_ALLE_V1: absenken -> 14 Grad, auf den Schritt aufgerundet, von dort anheben und zurueck auf den Grundwert (%s)' % r_, r_ == [(14.0, 14.0), 'Urlaub: Soll-Temperatur auf 14.0 Grad gesenkt', 14.5, 20.5, 14.0, (19.0, 18.0)])
        h.z['climate.t_bad']['attributes']['min_temp'] = 16; r_ = [lauf_({'bad': 'absenken'}, wert=14.0)[0], lauf_({'bad': 'absenken'}, plan=False, wert=14.0)[0], lauf_({'bad': 'absenken'}, wert=25.0)[0], K['bad']['grund'], lauf_({'bad': 'absenken'})[0], lauf_({'bad': 'absenken'}, wert=2.0)[0]]
        chk('TH18 absenken nie unter das Minimum des Geraets, nie ueber den Grundwert, ohne frischen Plan oder ohne gueltigen Wert die eigene Soll-Temperatur (%s)' % r_, r_ == [16.0, 19.0, 19.0, 'eigene Soll-Temperatur', 19.0, 19.0])
        lauf_({'bad': 'absenken'}, wert=16.0); h.z['climate.t_bad']['attributes']['temperature'] = 21.0; r_ = [lauf_({'bad': 'absenken'}, 5, wert=16.0)[0], K['bad']['status'][:5]]
        chk('TH19 im Urlaub von Hand hochgedreht: bleibt so (%s)' % r_, r_ == [21.0, 'PAUSE'])
        h.z['climate.t_bad']['attributes'].update(temperature=19.0, min_temp=5); lauf_({'bad': 'frei'}, 70)
        lauf_({'bad': 'vorladen'}); z_, _g = rahmen.json_lesen(os.path.join(tr, 'ding_bad', 'zustand.json')); r_ = dev.beenden(z_)
        chk('TH13 Beenden -> Grundwert (%s)' % (T(),), T()[0] == 19.0 and r_['ok'])
        h.z['climate.t_bad']['state'] = 'unavailable'; lauf_({'bad': 'vorladen'})
        chk('TH14 nicht erreichbar -> FEHLER, nichts gestellt (%s)' % K['bad']['status'], K['bad']['status'].startswith('FEHLER'))
        h.z['climate.t_bad']['state'] = 'heat'; lauf_({'bad': 'frei'}, 70); lauf_({'bad': 'vorladen'}, 2); h.t += 1560; h.z['climate.t_bad']['attributes']['temperature'] = 17.0; lauf_({'bad': 'vorladen'}, 2)
        chk('TH15 RUECKKEHR_V1: umgestellt, waehrend die App aus war: Pause wie sonst, aber nicht von Hand genannt (%s . %s)' % (K['bad']['status'], K['bad']['grund']), K['bad']['status'].startswith('PAUSE: die Steuerung war 2')
            and 'Hand' not in K['bad']['status'] and K['bad']['grund'] == 'Soll-Temperatur verstellt, waehrend die App aus war -- die App wartet' and T()[0] == 17.0)
        chk('TH15 ohne plus_k oder an einem Schalter -> Fehler; der Teil der Waermepumpe ist kein Thermostat', griffe_thermostat({'schalten': {'entity': 'climate.t'}})[1] and griffe_thermostat({'schalten': {'entity': 'switch.t'}, 'waerme': {'plus_k': 1}})[1]
            and not ist_teil(dev) and ist_thermostat_teil(dev) and not ist_thermostat_teil(WpHaTeil(h, _geraet(), 'sg_ready')))
        h.z['climate.t_bad']['attributes']['temperature'] = 19.0; lauf_({'bad': 'frei'}, 70); tg.ANSAGE = True; n = len(h.log)
        r_ = [lauf_({'bad': 'vorladen'})[0], K['bad']['stellt_hier'], K['bad']['basis'], K['bad']['grund'], len(h.log) - n, lauf_({'bad': 'vorladen'})[0], K['bad']['stellt_hier'], lauf_({'bad': 'frei'})[0]]; tg.ANSAGE = False
        chk('TH20 GERAET_ANGESAGT_V1: erst angesagt (Wert und Grundwert im Bericht), dann angehoben, zurueck sofort (%s)' % r_, r_ == [19.0, {'climate.t_bad': 20.5}, {'climate.t_bad': 19.0}, tg.ANSAGE_GRUND, 0, 20.5, {'climate.t_bad': 20.5}, 19.0])
        e = lauf(dict(GG['bad'], stellweg='sg_ready'), h, True, tr, ap, None, an)
        chk('TH16 am Stellweg der Waermepumpe -> FEHLER (%s)' % e['status'], e['status'].startswith('FEHLER') and 'eigenen Stellweg' in e['status'] and e['art'] == 'thermostat')
    finally:
        tg.motor_scharf_grund, tg.motor_sofort = alt_
        os.environ.pop(rahmen.MOTOR_ORDNER_ENV, None)


def mutanten():
    """jede Mutante muss mindestens einen Selbsttest-Fall kippen"""
    import subprocess
    quelle = open(os.path.abspath(__file__)).read()
    M = [('Hausanschluss: wer wartet, sagt es nicht', "            anschluss.last_will(", "            (lambda *_a: None)("),
         ('Hausanschluss: ein wartender Start bekommt nie einen Versuch', "                self._P().setdefault('last_sperre', t)", "                pass"),
         ('Hausanschluss: nie aus', "            if u['ab']:\n                text = u['text']", "            if False:\n                text = u['text']"),
         ('Hausanschluss: eigener Start zaehlt gegen sich', "            return um is not None and 0 <= self.uhr() - um <= START_GILT_S", "            return False"),
         ('Hausanschluss: taktet bei langer Last', "            elif seit is not None and not versuch and sperrbar", "            elif False and sperrbar"),
         ('Hausanschluss: haelt ewig Platz frei', " and not nein and not self._start_laeuft() and not self._anheben_steht():", " and not nein and not self._start_laeuft():"),
         ('Netz nie: ein und aus ohne Mindestlauf', " or self._P().get('frei_ein') is True and", " or False and"),
         ('Netz nie: erst einschalten gilt als Nein', "            if soll.get('wort') != 'frei' or self._frei_nein and not self._erst_an:", "            if soll.get('wort') != 'frei' or self._frei_nein:"),
         ('Netz nie: Wolke zaehlt im Start nicht', "            return w - max(0.0, e)", "            return -1e6"),
         ('Netz nie: abgebrochener Start ohne Pause', "            elif _zahl(P.get('los_um')) is not None:", "            elif False:"),
         ('Hausanschluss: Sperre ueberlebt die Pause', "            if f and f.startswith('Start wartet') and self._P().get('last_sperre') and", "            if False and"),
         ('Hausanschluss: kein Versuch nach zwei Stunden', "            versuch = seit is not None and not 0 <= t - seit < LAST_VERSUCH_S", "            versuch = False"),
         ('Netz nie: jeder Beschluss beginnt den Mindestlauf neu', "P.setdefault('los_um', P['netz_stopp']['lauf'] if self._nie_rest() > 0 else t)", "P['los_um'] = t"),
         ('Netz nie: alter Beschluss bleibt haengen', "                if soll.get('wort') != 'frei':\n                    P.pop('los_um', None)", "                pass"),
         ('Hausanschluss: Sperre des Plans zaehlt mit', " or soll.get('quelle') == 'Absicht':   # sperrt der Plan selbst", ":   # sperrt der Plan selbst"),
         ('Hausanschluss: Start wartet nicht', "                text, w_ = None if versuch else anschluss.last_passt(u, w), w\n                if text is None:", "                text = None\n                if text is None:"),
         ('Hausanschluss: ein wartender Start haelt die Regel auf', "            if self._last_ab():   # ANSCHLUSS_LAST_V1: vor", "            if False:   # ANSCHLUSS_LAST_V1: vor"),
         ('Hausanschluss: ohne ihre Mindestpause', "                    self._P()['netz_stopp'] = {'um': t, 'lauf': 0.0}", "                    pass"),
         ('Netz nie: Grundwert statt Sperre', "            if stopp and self._nie_kann():", "            if False:"),
         ('Netz nie: ein Start wartet auf dem Grundwert', "f.startswith('Start wartet') and self._nie_kann()", "False and self._nie_kann()"),
         ('Netz nie: ohne Mindestlauf', "            return rest if 0 < rest <= self._min_lauf_s() else 0.0", "            return 0.0"),
         ('Netz nie: der Plan sperrt im Mindestlauf', "                if wort == 'gesperrt' and not self._an and self._nie_rest() > 0", "                if False and self._nie_rest() > 0"),
         ('Netz nie: neuer Mindestlauf bei Sonne', "            if self._nie_rest() > 0:   # NETZ", "            if False:   # NETZ"),
         ('Netz nie: keine Pause', "            if not self._an and self._nie_kann() and self._nie_pause() is not None:", "            if False:"),
         ('Netz nie: auch bei Grundbedarf', " in ('nie', 'nach_preis') and bool(", " and bool("),
         ('Netz nie: nur bei nie', " in ('nie', 'nach_preis') and bool(", " == 'nie' and bool("),
         ('Netz nie: auch ohne Puffer', " and bool(anlage_mod.hat_platz('puffer'))", ""),
         ('Sperre bleibt ohne Schutz', " or self._waechter_grund() and self._sperre_von_uns()):", "):"),
         ('Netz nie: sperrt ueber den Menschen', "self._nie_rest() <= 0 and not self._gesperrt_steht():", "self._nie_rest() <= 0:"),
         ('Am Geraet aus: auch unsere Sperre', " and not set(Z) & set(stellt_hier or {})", ""),
         ('Am Geraet aus: eine Setzung genuegt', "return all(_gleich(ak.ist_wert(self._werte, e), x) for e, x in Z.items()) and not", "return any(_gleich(ak.ist_wert(self._werte, e), x) for e, x in Z.items()) and not"),
         ('Am Geraet aus: auch abgesenkt', "if not L or len(Z) != len(L) or", "if not L or"),
         ('Am Geraet aus: auch, wo anheben sie einschaltet', " or set(Z) & set(ak.schluessel(s) for s in self.G.get('anheben') or [])", ""),
         ('Am Geraet aus: seit jeder Minute neu', "(alt_ if isinstance(alt_, str) and alt_ else rahmen.iso(t))", "rahmen.iso(t)"),
         ('AUS_MERK: nicht lesbar vergisst es', "alt_ if not aus_ and isinstance(alt_, str) and dev.aus_unklar() else None", "None"),
         ('AUS: eine Regel in HA stellt, unsere Sperre gilt als aus', "                if self._fremd:   # eine Regel in HA stellt gerade: unsere", "                if False:   # eine Regel in HA stellt gerade: unsere"),
         ('Anzeige: gesperrt heisst laeuft', "                erg['wort'] = 'gesperrt'\n", "                pass\n"),
         ('Anzeige: immer gesperrt', "if erg['sperre_steht'] is True:", "if True:"),
         ('Sperre: eine Setzung genuegt', "return all(_gleich(ak.ist_wert(self._werte, e), x) for e, x in Z.items()) and bool(", "return any(_gleich(ak.ist_wert(self._werte, e), x) for e, x in Z.items()) and bool("),
         ('Sperre: auch von Menschenhand', " and bool(set(Z) & set(stellt_hier or {}))", ""),
         ('Sperre: ein misslungener Lauf zaehlt nicht', "= dev.sperre_steht(erg.get('basis'), erg.get('stellt_hier'))", "= not str(erg.get('status')).startswith('FEHLER') and dev.sperre_steht(erg.get('basis'), erg.get('stellt_hier'))"),
         ('Sperre: jede Setzung muss von uns sein', "bool(set(Z) & set(stellt_hier or {}))", "set(Z) <= set(stellt_hier or {})"),
         ('Sperre: das Wort der Zeile genuegt', "= dev.sperre_steht(erg.get('basis'), erg.get('stellt_hier'))", "= (erg.get('absicht_soll') or {}).get('wort') == 'gesperrt'"),
         ('Thermostat: frei hebt an', "wort == 'vorladen' and not self._heizt_nicht", "wort is not None and not self._heizt_nicht"),
         ('Thermostat: Absenken unter das Minimum', 'x if lo is None else max(x, lo)', 'x'),
         ('Thermostat: Absenken ueber den Grundwert', 'return round(x, 3) if x < b - TOL else None', 'return round(x, 3)'),
         ('Thermostat aus wird angehoben', "None if b in HEIZT_T else", "None if True else"),
         ('Thermostat aus wird gestellt', "            self._aus = b == 'off'", "            self._aus = False"),
         ('Thermostat aus ist ein Fehler', "            if self._aus and not r.get('ok') and", "            if False and"),
         ('Thermostat: Not-Aus gilt nicht', "tg.motor_scharf_grund(name, not th)", "tg.motor_scharf_grund(name, True)"),
         ('Thermostat: Schutz egal', "[2] or self._waechter_grund()\n", "[2]\n"),
         ('Thermostat: Schutz faellt weg, bleibt oben', "                self._frei_nein = f\n                return None\n            return f\n\n        def _waechter_grund(self):\n            g =", "                return None\n            return f\n\n        def _waechter_grund(self):\n            g ="),
         ('Thermostat: fehlt im Plan, bleibt oben', "    dev.fehlt_normal = True ", "    dev.fehlt_normal = not th "),
         ('FEHLT_FREI_V1 aus', "    dev.fehlt_normal = True ", "    dev.fehlt_normal = th "),
         ('Thermostat: Beenden schaltet ein', "if self._ist_aus() else Basis.beenden", "if False else Basis.beenden"),
         ('Thermostat: Nachsorge schaltet ein', "return erg if self._aus else Basis.nachsorge", "return erg if False else Basis.nachsorge"),
         ('Thermostat: Zusaetze abgelehnt', " + list(tg.WAERME_ZUSAETZE)", ""),
         ('LAUF_KLAR_V1 Start wartet an der laufenden Pumpe', "if f and self._nie_kann() and self._nie_rest() > 0 and", "if False and"),
         ('TEST_LAUF_V1 der Test zaehlt nicht als neuer Lauf', "                    self._P()['test_aus'] = True\n", "                    pass\n"),
         ('TEST_LAUF_V1 Laufluecke nach dem Test', "                    m['bis'] = t + self.ablauf_s()\n            try:", "                    pass\n            try:"),
         ('LAUF_BLEIBT_V1 Wolke und Plan sperren zusammen sofort', "            if self._sperrt_zu_frueh(soll):", "            if False:"),
         ('Thermostat am Stellweg der Waermepumpe', "        if th and not name.startswith('ding_'):", "        if False:"),
         ('plus aufgerundet', 'k = math.floor(k + 1e-9) if k > 0 else math.ceil(k - 1e-9)', 'k = math.ceil(k - 1e-9) if k > 0 else math.floor(k + 1e-9)'),
         ('plus vom Wert jetzt', "            b = _zahl((basis or {}).get(eid))\n", "            b = None\n"),
         ('Kappen statt Ablehnen', "            return {}, [], '%s: %s ueber dem Maximum %s' % (eid, v, hi)", "            v = hi"),
         ('Anhebung an der alten Grenze', "(b < g <= b + k + TOL if k > 0 else b + k - TOL <= g < b)", "g == b + k"),
         ('gesperrter Wert als Anhebung', "(b < g <= b + k + TOL if k > 0 else b + k - TOL <= g < b)", "True"),
         ('gesperrter Wert zwischen Grundwert und plus', " and not _gleich(g, self._gesperrter_wert(k_, b)):", ":"),
         ('Anhebung nach unten', "(b < g <= b + k + TOL if k > 0 else b + k - TOL <= g < b)", "b < g <= b + abs(k)"),
         ('fester Wert egal', "                    elif _gleich(m.get('geschrieben'), s.get('wert')):", "                    else:"),
         ('Grenze oben', "            if WP_GRENZE and k > 0 and hi", "            if False and hi"),
         ('Grenze unten', "            elif WP_GRENZE and k < 0 and lo", "            elif False and lo"),
         ('Schritt an der Grenze', "                k = math.floor((hi - b) / st + 1e-9)", "                k = (hi - b) / st"),
         ('Schritt an der unteren Grenze', "                k = math.ceil((lo - b) / st - 1e-9)", "                k = (lo - b) / st"),
         ('schon oben', "                if k <= 0:", "                if False:"),
         ('schon unten', "                if k >= 0:", "                if False:"),
         ('Netz-Stopp aus', "            if self._netz_faellig:\n                return True, self._netz_faellig", "            if False:\n                return True, self._netz_faellig"),
         ('Netz-Dauer 0', "if t - seit >= STOPP_NETZ_DAUER_S and not self", "if not self"),
         ('toter Netzwert gilt als 0', "            self._netz_faellig = 'Netzleistung nicht lesbar (%s) -- toter Wert gilt nie als 0' % gn", "            self._netz_faellig = None"),
         ('Netz-Alter egal', "    if alter > NETZ_MAX_ALTER_S:", "    if False:"),
         ('Start ohne Netz-Sperre', "            if not self._an and zusatz.get('netz_erlaubt') is not True:", "            if False:"),
         ('Mindestlauf aus', "                if rest > 0 and not (self._netz_faellig", "                if False and not (self._netz_faellig"),
         ('Mindestlauf schlaegt Netz-Stopp', "                if rest > 0 and not (self._netz_faellig or self._motor", "                if rest > 0 and not (self._motor"),
         ('Mindestlauf schlaegt Motor-Stopp', "not (self._netz_faellig or self._motor or self._abgelaufen", "not (self._netz_faellig or self._abgelaufen"),
         ('Waechter ohne wp', "        if d.get('wp') != WAECHTER_WP:", "        if False:"),
         ('Waechter alt', "        if not -60 <= a <= ak.WAECHTER_FRISCH_S:", "        if not -60 <= a:"),
         ('Waechter nie gefragt', "            wg = self._waechter_grund()\n            if wg:\n                return wg", "            wg = None\n            if wg:\n                return wg"),
         ('FREI_NEIN aus (Anhebung bleibt)', "            f = self._frei_grund(zusatz)\n            if f and (self._an or self._leistung_steht(self._z or {}) or self._waechter_grund() and self._sperre_von_uns()):   # auch eine kleine Leistung bleibt nicht stehen, waehrend der Start wartet\n                self._frei_nein = f\n                return None", "            f = self._frei_grund(zusatz)\n            if False:\n                return None"),
         ('WP_STEHT_V1: angehalten zaehlt nicht', "return (a, ga) if w is None else", "return (a, ga) if True else"),
         ('sperren ohne Waechter', "wort == 'gesperrt' and 'sperren' in self.G and self._waechter_grund():", "wort == 'gesperrt' and False:"),
         ('gilt_bis aus', "            return True, 'Freigabe gilt_bis %s vorbei' % self._gilt_bis", "            return False, 'Freigabe gilt_bis %s vorbei' % self._gilt_bis"),
         ('GRIFF_OHNE_SOLL_V1 Grund fehlt', "if eid.split('.', 1)[0] in ak.SOLL_DOMAINS and", "if False and"),
         ('gesperrt ohne Griff hebt an', "                    grund = grund_wert = 'gesperrt ohne Griff sperren", "                    Z, R, _f = soll_werte(self.G, 'anheben', self._werte, {})\n                    grund = grund_wert = 'gesperrt ohne Griff sperren"),
         ('Stellweg egal', "        if not th and name != STELLWEG:", "        if False:"),
         ('angehoben ungenau (gesperrter Wert)', "                    if not ANGEHOBEN_GENAU:\n                        return True", "                    if True:\n                        return True"),
         ('Mindestlauf schlaegt fehlenden Waechter', "self._netz_faellig or self._motor or self._abgelaufen or self._waechter_grund()):", "self._netz_faellig or self._motor or self._abgelaufen):"),
         ('Mindestlauf schlaegt Laufluecke', "self._netz_faellig or self._motor or self._abgelaufen or self._waechter_grund()", "self._netz_faellig or self._motor or self._waechter_grund()"),
         ('gilt_bis schlaegt Mindestlauf', "            if rest > 0:\n                return False, 'gilt_bis vorbei", "            if False:\n                return False, 'gilt_bis vorbei"),
         ('min_lauf_min des Geraets egal', "            s = (ml if ml is not None and ml > 0 else MIN_LAUF_MIN_VORGABE) * 60.0", "            s = MIN_LAUF_MIN_VORGABE * 60.0"),
         ('GRIFF_MODUS_V1 Waechter egal', "        if modus and d.get('modus') != WAECHTER_MODUS:", "        if False:"),
         ('GRIFF_MODUS_V1 jede Betriebsart gilt als aus', " and k in aus and _gleich(M[k].get('geschrieben'), aus[k]) for k in M)", " for k in M)"),
         ('GRIFF_MODUS_V1 aus und anheben zugleich', "            return any(ak.ist_modus(k) and self._haelt(M, k) and k in aus and _gleich(M[k].get('geschrieben'), aus[k]) for k in M)", "            return False"),
         ('Leistung: Rampe egal', "    if alter < LEISTUNG_HOCH_S:", "    if False:"),
         ('Leistung: Akku zaehlt als Sonne', "max(0.0, entlade - akku) - LEISTUNG_LUFT_W", "0.0 - LEISTUNG_LUFT_W"),
         ('Leistung: Plan-Akku egal', "max(0.0, entlade - akku) - LEISTUNG_LUFT_W", "max(0.0, entlade) - LEISTUNG_LUFT_W"),
         ('Leistung: Bezug senkt nicht', "        z = max(lo, min(bleibt, e - netz))", "        z = bleibt"),
         ('Leistung: kleinste egal', "        z = max(lo, min(bleibt, e - netz))", "        z = min(bleibt, e - netz)"),
         ('Leistung: Bezug zweimal gezaehlt', "    e = letzt if eigen is None else eigen ", "    e = letzt if eigen is None else min(eigen, letzt) "),
         ('Leistung: ohne Zaehler zweimal gezaehlt', "        if eigen is None and alter < LEISTUNG_WIRKT_S:", "        if False:"),
         ('Leistung: Start ohne Sonne voll', "plan if netz is None else min(plan, (eigen or 0.0) - netz + akku)", "plan"),
         ('Leistung: Start ohne Plan-Akku', "(eigen or 0.0) - netz + akku)", "(eigen or 0.0) - netz)"),
         ('Leistung: Plan als Untergrenze', "    z = min(hi, max(lo, e - netz - max(", "    z = min(hi, max(lo, plan, e - netz - max("),
         ('Leistung: kleinste Schritte nach unten', "        return z if bleibt - z >= LEISTUNG_LUFT_W or z <= lo else bleibt", "        return z"),
         ('Leistung: kleinste bleibt liegen', "        return z if bleibt - z >= LEISTUNG_LUFT_W or z <= lo else bleibt", "        return z if bleibt - z >= LEISTUNG_LUFT_W else bleibt"),
         ('Leistung: Schwelle haengt am Planwert', "                    sw_ = max(0.0, sw_ - max(", "                    sw_ = max(sw_, sw_ - max("),
         ('Leistung: gerundeter Wert ist Hand', "            je_w = {'W': 1.0, 'kW': 0.001, '%'", "            return _gleich(a, b)\n            je_w = {'W': 1.0, 'kW': 0.001, '%'"),
         ('Leistung: nur die letzte Sendung zaehlt', "            unsere = [x for x, um in m.get('sendungen') or [] if", "            unsere = [x for x, um in (m.get('sendungen') or [])[-1:] if"),
         ('Leistung: spaete Meldung ist ein Fehler', "        def _darf_warten(self, eid, m, _ziel):\n            return ", "        def _darf_warten(self, eid, m, _ziel):\n            return False and "),
         ('Leistung: jede Minute neu gesendet', "                if da or t - (_zahl(m.get('um')) or 0.0) < LEISTUNG_NOCHMAL_S:", "                if False:"),
         ('Leistung: Ablehnung stumm', "                self._leistung_hin = 'die Waermepumpe nimmt", "                _egal = 'die Waermepumpe nimmt"),
         ('Leistung: kleine Leistung bleibt ohne Anheben', "            if f and (self._an or self._leistung_steht(self._z or {}) or", "            if f and (self._an or"),
         ('Leistung: anheben steht schon, kein Lauf', "            if self._leistung_steht(zustand):", "            if False:"),
         ('Leistung: unlesbar haelt alles auf', "if 'leistung' in self.G and ak.ist_wert(W, self.G['leistung'][0]['entity']) is None:", "if False:"),
         ('Leistung: unlesbar verliert den Grundwert', "            return eid == getattr(self, '_leistung_weg', None)", "            return False"),
         ('Leistung: eigene Grenze gilt als Hand', " or self._begrenzt(m, ist):", ":"),
         ('Leistung: erste spaete Meldung gilt als Hand', "LEISTUNG_NETZ_MAX_S, self._taub_seit()\n", "LEISTUNG_NOCHMAL_S, self._taub_seit()\n"),
         ('Leistung: spaete Meldung nur zur letzten Zahl', "                Q += [x for x, _um in", "                Q += [x for x, _um in () and"),
         ('Leistung: langsames Nachfahren gilt als Hand', ", _zahl(m.get('begrenzt')) or 0.0)", ", 0.0)"),
         ('Leistung: Hand am tauben Geraet uebersehen', "            return self._l_setzung(eid) is not None and bool(m.get('raus'))", "            return False and bool(m.get('raus'))"),
         ('Leistung: Naehe zur alten Zahl ohne Frist', " if self.uhr() - um < LEISTUNG_UNTERWEGS_S]\n            if any(", "]\n            if any("),
         ('Leistung: Ruecknahme zaehlt nicht als Sendung', "            if self._l_setzung(eid) is not None:   # jede Sendung", "            if self._l_setzung(eid) is not None and not zurueck:   # jede Sendung"),
         ('Leistung: Grundwert gilt als angekommen', "            if any(self._angekommen(eid, ist, x) for x in unsere)", "            if not _gleich(ist, m['basis']) and any(self._angekommen(eid, ist, x) for x in unsere)"),
         ('Leistung: Zustand verloren, Grundwert auch', "            return {'basis': basis, 'sendungen': [[x,", "            return None and {'basis': basis, 'sendungen': [[x,"),
         ('Leistung: Schutz kennt sie unterwegs nicht', "and (ist is None or self._unterwegs(m, ist)):", "and False:"),
         ('Leistung: Raster egal bei kleiner Pumpe', "min(LEISTUNG_RASTER_W * je_w, LEISTUNG_RASTER_ANTEIL * hi)", "LEISTUNG_RASTER_W * je_w"),
         ('Leistung: ohne Angabe bis zum Ende der Zahl', "                    hi = min(hi, LEISTUNG_OHNE_ANGABE_W)", "                    pass"),
         ('Leistung: versucht es ewig', "            if zu >= LEISTUNG_NETZ_MAX_S and", "            if False and"),
         ('Leistung: auf den Grundwert gerundet, nie Ruhe', " or t - (_zahl(m.get('seit')) or t) >= LEISTUNG_NOCHMAL_S)   # auch", ")   # auch"),
         ('WERT_ANGESAGT_V1 auch das Sperren wartet', "            return bool(self._wechsel) and 'sperren' in self._teile", "            return False"),
         ('WERT_ANGESAGT_V1 auch das Anheben wartet nicht', "            return bool(self._wechsel) and 'sperren' in self._teile", "            return bool(self._wechsel)"),
         ('Leistung: folgt fehlt im Kanal', "            return [s] if s else []", "            return []"),
         ('Leistung: Plan ohne Obergrenze', "            if LEISTUNG and 'leistung' in self.G and hi is None and plan is not None:", "            if False:"),
         ('Leistung: Messwert egal', "    e = letzt if eigen is None else eigen ", "    e = letzt "),
         ('Leistung: Stufe egal', "abs(z - letzt) >= LEISTUNG_STUFE_W", "True"),
         ('Leistung: fremde Einheit', "    if u and u != s['einheit']:", "    if False:"),
         ('Leistung: aufgerundet', "    x = round(math.floor(x / st + 1e-9) * st, 6)", "    x = round(math.ceil(x / st - 1e-9) * st, 6)"),
         ('Leistung: Entity-Grenze', "    return lo if lo is not None and x < lo else hi if hi is not None and x > hi else x", "    return x"),
         ('Leistung: Stopp wartet nie', "and not self._leistung_wartet(seit) else None)", "else None)"),
         ('Leistung: Stopp wartet ewig', " or self._jetzt - seit >= LEISTUNG_NETZ_MAX_S:", ":"),
         ('Leistung: Wirkzeit egal', "and self._jetzt - ab < LEISTUNG_HOCH_S))", "and False))"),
         ('Leistung: auch mit Netzerlaubnis', " or zusatz.get('netz_erlaubt') is True:\n                P.pop('leistung', None)", ":\n                P.pop('leistung', None)"),
         ('Leistung: Merker bleibt nach dem Lauf', "                P.pop('lauf_start', None)\n                P.pop('leistung', None)\n", "                P.pop('lauf_start', None)\n"),
         ('Leistung: Zusatz ungeprueft', "                if zusatz.get(k) is not None and (_zahl(zusatz[k]) is None or _zahl(zusatz[k]) < 0):", "                if False:"),
         ('Leistung: zwei Griffe an einer Zahl', "    if 'leistung' in G and G['leistung'][0]['entity'] in", "    if False and G['leistung'][0]['entity'] in"),
         ('Netz-Faktor ignoriert', "    return w * (faktor or 1), None", "    return w, None")]
    M = [('Kontrolle (unveraendert, darf nicht kippen)', "FASSUNG = 'WP_HA_V1'", "FASSUNG = 'WP_HA_V1'")] + M
    gekippt, kontrolle = 0, False
    kopf, rumpf = quelle.split('\n# ---------------- Selbsttest ----------------', 1)
    here = os.path.dirname(os.path.abspath(__file__))
    for n, a, b in M:
        if kopf.count(a) != 1:
            print('  FEHL Mutante %s: Stelle nicht eindeutig (%d)' % (n, kopf.count(a)))
            continue
        d = tempfile.mkdtemp(prefix='wp_mut_')
        os.makedirs(os.path.join(d, 'basis'))
        for f in os.listdir(here):
            if f.endswith('.py') and f != 'wp_ha.py':
                os.symlink(os.path.join(here, f), os.path.join(d, 'basis', f))
        open(os.path.join(d, 'basis', 'wp_ha.py'), 'w').write(kopf.replace(a, b) + '\n# ---------------- Selbsttest ----------------' + rumpf)
        r = subprocess.run([sys.executable, '-B', os.path.join(d, 'basis', 'wp_ha.py'), '--selbsttest'], capture_output=True, text=True, timeout=300)
        kipp = r.returncode != 0
        if a == b:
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
