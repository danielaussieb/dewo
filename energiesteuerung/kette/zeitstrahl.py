#!/usr/bin/env python3
"""zeitstrahl.py -- ZEITSTRAHL_V4 (07.10.2026; V1 06.10.2026). Daten fuer die View 'zeitachse' (Blick 2, blick2.py BLICK2_V6).

MESSUNG_WEG_V1 (V20, 28.12.2026, Altlasten): der gemessene Teil (Verlauf von gut zwanzig Entities je Lauf, Reihen i_* und p_* am
sensor.zeitstrahl) ist weg -- er war fuer das alte Dashboard, das es seit Paket 65 nicht mehr gibt. Die Seite liest den Verlauf selbst; dieses
Skript schreibt nur noch den Plan der Seite (plan_anzeige.json) und den Sensor mit Stand, Status und Fehler (Leser: Waechter). Was unten zu den
Fassungen V2 bis V10 ueber i_*, p_* und die Messung steht, ist Geschichte.
Akku % im Plan = soc_kWh / (nutzbar x entlade_faktor) wie VERTEILER kap_plan.

  . ~/.wp_env && ~/wp/bin/python -B ~/zeitstrahl.py            Trockenlauf: rechnen und zeigen
  . ~/.wp_env && ~/wp/bin/python -B ~/zeitstrahl.py --apply    sensor.zeitstrahl schreiben
  Cron 8-59/15: ... --apply --cron >> ~/zeitstrahl.log 2>&1   (still; nur Fehler landen im Log)
  ~/wp/bin/python -B ~/zeitstrahl.py --selftest
V2 (06.10.2026 abends, Betreiber: 'was fuer ein Haushaltsgeraet angenommen wird ... detaillierte Info beim Rueberhalten'): i_gd = welche
Plug-Geraete je Viertel liefen (Kuerzel G T W X R), p_gr = warum die WP im Plan steht oder laeuft (ein Zeichen je Viertel, GRUND),
erw = die erwarteten Geraete-Einsaetze aus dem Plan (Name, Start epoch, kWh, Wahrscheinlichkeit %).
V3 (06./07.10.2026 Nacht, Betreiber: 'wo der Akku gesperrt ist ... wegen Tibber-Preis', 'Heizkreise ... sichtbar?', 'was richtig
schickes, uebersichtliches'): i_ct/p_ct Strompreis ct je Viertel (Ist: Tibber-Sensor, Plan: preis_ct des Verteilers, p_ctq 1 = echter
Preis, 0 = wiederholt/geschaetzt) . i_ak/i_akw/i_dr: was der byd_manager je Viertel WIRKLICH an den Gen24 geschrieben hat, aus seinem
Protokoll ~/byd_manager/log.csv (nur betrieb 'scharf' und Schreiben ohne FEHLER/WARNUNG): i_ak '-' frei, 'P' Entlade-Grenze des
Verteilers (Preis: Akku fuer teurere Viertel aufheben), 'K' Auto (Sperre/Deckel), 'H' eigene Heuristik des Managers (Avoid Discharge,
Rueckfall ohne Verteiler), '?' unbekannt; i_akw die DISCHARGE_MAX-Leistung W (0 = gesperrt), i_dr die CHARGE_MAX-Leistung W (Ladung
gedrosselt). Der Zustand von sensor.byd_manager_modus taugt dafuer nicht: mit VERTEILER_OK meldet er 'Discharge Allowed', das Halten
steckt im DISCHARGE_MAX-Fenster (Pruefer 07.10.). ak_status sagt, ob das Protokoll lesbar war . grenze = die Entlade-Grenze des Plans
fuer die naechsten Viertel (attr.z4b_viertel, grenze_w; weiter voraus rechnet der Verteiler kein Halten) . i_hh/i_hn Heizkreispumpe
Haus/Nebengebaeude (ETA, 'Ein') . i_ta/p_ta Aussentemperatur (ETA bzw. Waermeplan, C) . i_pvp die PV-Erwartung des Plans von vor 24 h
fuer die gemessene Strecke (Prognose gegen Ist) . tage, wp_peak, akku_reicht entfallen (die Karte las sie nie) . ueber der Groessen-
grenze fallen erst die verzichtbaren Felder (gekuerzt), dann FEHLER . Zweitpruefung 07.10.: ein Lauf ohne Wirkung ('?') ueberschreibt
im selben Viertel keinen wirksamen . ak_b = was der byd_manager fuer das laufende Viertel b WIRKLICH geschrieben hat (sein Lauf um
b+2 min nahm den Plan davor; die Karte zeigt fuer b das statt der Plan-Grenze) . die Plan-Grenze nur, wenn der Manager sie nehmen
wuerde (status und z4b_viertel_status OK) . ein Plan aelter als 2 h -> nur die Messung, plan_alt_min sagt wie alt (die Karte
zeigt es rot), statt die ganze Karte auf FEHLER zu setzen.
V4 (07.10.2026, Betreiber: 'solarthermie ist unten jetzt exakt mit start der wp angenommen - vorher liefert sie ja auch'): der
Plan-Streifen Solar zeigt wie links die Solarpumpe, wann der Kollektor liefert -- aus dem Waermeplan solar_brutto_kwh (die Stunde, die
das Viertel enthaelt, / 4 > 0,05 kWh). Bisher kam er aus dem Puffer-Zufluss des Plans (netto: die Fortschreibung legt den
Tagesabschlag 6 kWh -- erst WW, dann Puffer -- auf die ersten Solarstunden) und begann erst, wenn der Abschlag verbraucht war.
p_solw = 1, wo der Kollektor laut Plan liefert, der Puffer aber nichts bekommt (laut Modell erst ins Warmwasser; die Karte sagt es im
Infokasten). Netto an und brutto aus (zwei Laeufe des Waermeplans) zaehlt als 'liefert'. Ohne brutto (Feld fehlt, Waermeplan nicht
lesbar, Stunde hinter seinem Horizont) gilt fuer das Viertel netto wie in V3; sol_quelle sagt, wie viele Plan-Viertel aus brutto kamen.
V6 (30.10.2026, Betreiber 18:29: 'das diagramm zeigt trotzdem weiterhin dauerhaft als wuerde der haus heizkreis als naechstes angehen'):
p_hh ist dort 0, wo der Plan des Verteilers den Hauskreis abgesenkt stehen laesst (Plan-Attribut hk_aus, VERTEILER_V84 HK_AUS_ZEIGEN_V1) --
dieselbe Wahrheit, mit der der Plan rechnet; sonst wie V5 die Pumpen-Vorhersage des Waermeplans. Ohne Feld oder kaputt: wie V5.
V7 (01.11.2026, Betreiber 13:37: 'der holzkessel ist jetzt schon ne weile an, der plan sieht das zwar tut aber nicht aufgreifen wie lange er noch
brennt'): der Plan-Streifen Holz zeigt auch den LAUFENDEN Abbrand, so lange der Waermeplan ihn fortschreibt (abbrand_kwh je Stunde, dieselbe
Wahrheit, mit der der Verteiler rechnet) -- bisher nur die geplanten Ladungen (reihen.holz). In der letzten, angebrochenen Stunde die Viertel
bis zum Ende (Anteil = kWh der Stunde / groesste Stunde). Ohne Feld oder Waermeplan: wie V6.
V10 (03.12.2026, Buendel e3412f, Betreiber 03.12. 13:02; Rueckweg: ein --zurueck e3412f): AKKU_HALTEN_ANZEIGE_V1 -- plan_anzeige.json traegt
zusaetzlich akku_halten (gemessen: dieselben Codes wie i_ak/ak_b aus dem Protokoll des byd_manager, Plan: dieselbe Entlade-Grenze wie
grenze) und die Plan-Reihe untergrenze (dieselbe Zahl wie p_res), damit die Seite Strom + Waerme wie das alte Bild schraffiert, wo der Akku
haelt. PV_OHNE_ZUSATZAKKU_V1 -- die Mess-PV ohne die Abgabe des Zusatzakkus: hat der Standort die Rolle d2.batterie_w (> 0 gibt ab) und ein
Ding am Platz pv_zusatzakku (der Zusatzakku speist ueber den Wechselrichter seiner PV, dessen Leistung pv.w als Summe enthaelt), ist
PV = max(0, pv.w - Abgabe), Abgabe = max(0, d2.batterie_w); was abgezogen wird, zaehlt zur Akku-Leistung (Haus bleibt gleich). Tot -> PV wie
bisher. Der Plan ist nicht betroffen.
V11 (03.12.2026, Buendel e3512b, Betreiber 03.12. 17:44 'die ganze geplante Haltezeit, nicht nur 4 Viertel'; Rueckweg: ein --zurueck e3512b):
AKKU_HALTEN_WEIT_V1 -- akku_halten.plan in plan_anzeige.json traegt die Entlade-Grenze des Plans ueber den ganzen Horizont: fuer die Viertel
von attr.z4b_viertel (das, was der byd_manager nimmt) wie V10 die Grenze von dort, fuer jedes spaetere Viertel der Eintrag aus halten.liste der
Plan-Datei ([[t, W], ...] -- je Viertel, in dem der rollende Plan des Verteilers (halten_im_plan) haelt, W = seine Entlade-Grenze). Der Satz
'weiter voraus rechnet der Verteiler kein Halten' (V3) stimmt seit HALTEN_IM_PLAN_V1 (Verteiler 09.10.) nicht mehr: er rechnet es, schreibt
aber bis V134 nur die Summe (halten: status, viertel, kwh, erstes) -- ohne halten.liste bleibt plan wie V10 (die 4 Viertel). Nur wenn der Plan
gilt (dieselbe Bedingung wie grenze: status und z4b_viertel_status OK, Plan nicht alt); eine kaputte Liste (ein Eintrag ohne Zeit oder mit
negativer/fehlender Leistung) zaehlt ganz nicht. akku_halten.plan_quelle sagt, woher plan kommt (Fehlerkanal). sensor.zeitstrahl (auch grenze)
rechnet Byte fuer Byte wie V10; die Seite (zeitstrahl.js V2) zeichnet jede Laenge von plan (je Eintrag ein Viertel), Fassung des Feldes bleibt.
V12 (07./08.12.2026, Buendel e4912a, Betreiber 07.12. 20:59 'Puffer waere in Prozent hilfreicher', 'Netzbezug, waehrend aus dem Netz der Akku
geladen wird, ist als solcher nicht zu erkennen'; Rueckweg: ein --zurueck e4912a): NETZLADEN_ANZEIGE_V1 -- plan_anzeige.json traegt die Plan-Reihe
netzladen (kW = reihen.netzladen der Plan-Datei x 4, AC-kWh je Viertel, NETZLADEN_V1 des Verteilers; ist in netz enthalten), art flaeche; fehlt die
Reihe in der Plan-Datei (aelterer Verteiler), fehlt sie auch hier. PUFFER_VOLL_V1 -- Feld puffer_voll {fassung, voll_kwh, leer_kwh, quelle}: voll =
attr.decke_kwh des Plans (die Decke, bis zu der der Verteiler die Waermepumpe den Puffer laden laesst: stopp_kwh 'satt' vom Kern, sonst der
Rueckfall; quelle = attr.decke_quelle), leer = 0 kWh (der Bezug von puffer.inhalt_kwh; darunter zeigt die Seite 0 %). Ohne Zahl > 0 kein Feld
(die Seite zeigt dann kWh wie bisher). sensor.zeitstrahl und plan_reihen unveraendert (Byte fuer Byte wie V11).
Wirft nie im --apply-Lauf: Fehler -> sensor.zeitstrahl Zustand FEHLER mit Grund (die Karte zeigt ihn). rc 0 ok, 1 Fehler.
"""
import csv, datetime as dt, glob, io, json, os, re, sys

sys.path.append(os.path.expanduser('~'))
from basis import ha as basis_ha, zugang  # noqa: E402
# ROLLEN_ZS_V1 (10.11.2026, e1011g, OPTIMIEREN 4 Schritt 3 = Zielbild E1): die Entities des Zeitstrahls ueber Rollen aus ~/anlage;
#   fehlt eine Rolle am Standort (z. B. ein Geraet), liest der Zeitstrahl eine Entity, die es nicht gibt (wie ein toter Sensor).
from basis import anlage as basis_anlage   # ROLLEN_ZS_V1 (nur B)
from basis import geplant as basis_geplant   # GEPLANT_V1
from basis import gemeinsam_text as basis_gemeinsam_text   # GEMEINSAM_TEXT_V1
from basis import plan_sicher as basis_plan_sicher   # PLAN_SICHER_V1
from basis.akku_protokoll import ak_zeile, akku_protokoll   # RUECKBLICK_GANZ_V1: auch der Motor liest das Protokoll (vergangene Tage)
from basis.geraet_satz import name_klar, grund_teil   # NAME_KLAR_V1, KANAL_KLAR_V1
def _rolle(schluessel):   # ROLLEN_ZS_V1 (nur B): Schluessel -> entity_id aus ~/anlage; Rolle fehlt am Standort -> eine Entity, die es nicht gibt (Lesen scheitert wie bei einem toten Sensor)
    try:   # ROLLEN_ZS_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_ZS_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_ZS_V1 (nur B)
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLEN_ZS_V1 (nur B)

VERSION = 'ZEITSTRAHL_V24'   # V24 (Paket 72, 31.12.2026): WAERME_WEG_ANZEIGE_V1. V23 (Paket 70, 30.12.2026): PREIS_ART_V1. V22 PREIS_ART_V1 (30.12.2026): plan_anzeige.json nennt die Zeiten, in denen der Plan den letzten bekannten Preistag wiederholt. V22 (Paket 69, 30.12.2026): STROM_WAERME_V1. V21 (Paket 68, 29.12.2026): PLAN_SICHER_V1, WW_QUELLE_V1. V20 MESSUNG_WEG_V1 (28.12.2026): ohne den gemessenen Teil des alten Dashboards. V19 GEPLANT_V1 (23.12.2026): plan_anzeige.json traegt die eine Liste alles Eingeplanten (Feld geplant, basis/geplant.py). V18 ZEITSTRAHL_KLAR_V1 (22.12.2026): plan_anzeige.json traegt zusaetzlich die Plan-Reihen akku_leistung (kW, > 0 gibt ab, < 0 laedt; aus akku_aus - akku_ein) und einspeisung (kW, aus export) sowie preis_geschaetzt_ab (ab da gibt es keinen Boersenpreis, der Plan rechnet mit einer Annahme); sensor.zeitstrahl sonst Byte fuer Byte wie V17. V17 DASHBOARD_SCHEMA_V1 (22.12.2026): HEIZSTAB_ANZEIGE_V1 (Plan-Reihe heizstab) und nur Stellwege, die das Haus haben kann. V16 PREIS_EINHEIT_V1 (20.12.2026, Hausakku ueber HA-Entities, Preis-Fix): der Preis der Rolle nach der Einheit der Entity in ct (ct bleibt ct, auch klein oder negativ); ohne Einheit zwischen -3 und 3 EUR. V15 WW_SPUR_V1 (20.12.2026, Thread Warmwasser): Plan-Reihe warmwasser (Grad C) aus der Verteiler-Reihe ww_c, nur wo es sie gibt; V14 LADEPUNKTE_ANZEIGE_V1 (19.12.2026, Paket 20c: je Auto-Ladepunkt eine Plan-Reihe auf der Seite); V13 STELLER_ANZEIGE_V1 (08.12.2026, Buendel e5112b, RESTPLAN P4-B; Rueckweg ein --zurueck e5112b bzw. sed -i 's/^STELLER_ANZEIGE = True/STELLER_ANZEIGE = False/' ~/zeitstrahl.py): die Absicht je Stellweg in plan_anzeige.json nimmt fuer einen Stellweg, den laut ~/platte/steller.json (platte.py PLATTE_V13 STELLER_DATEI_V1, hoechstens 20 min alt) die App stellt, deren Kanal und scharf/angehalten statt des stehenden Kanals auf dem Rechner ('Kanal des Treibers N min alt'); fehlt die Datei (in der App immer), ist sie alt oder fremd: der eigene Kanal wie V12; sensor.zeitstrahl Byte fuer Byte wie V12 . NETZLADEN_ANZEIGE_V1 + PUFFER_VOLL_V1 (07./08.12.2026, Buendel e4912a, Betreiber 07.12. 20:59; Rueckweg ein --zurueck e4912a): plan_anzeige.json traegt zusaetzlich die Plan-Reihe netzladen (kW, Netzbezug, der den Akku laedt) und das Feld puffer_voll (voll_kwh = attr.decke_kwh des Plans, leer_kwh 0); sensor.zeitstrahl Byte fuer Byte wie V11 . AKKU_HALTEN_WEIT_V1 (03.12.2026, Buendel e3512b, Betreiber 03.12. 17:44; Rueckweg ein --zurueck e3512b): akku_halten.plan ueber die ganze geplante Haltezeit (attr.z4b_viertel, dahinter halten.liste der Plan-Datei), sensor.zeitstrahl wie V10 . AKKU_HALTEN_ANZEIGE_V1 + PV_OHNE_ZUSATZAKKU_V1 (03.12.2026, Buendel e3412f, Betreiber 03.12. 13:02; Rueckweg ein --zurueck e3412f): plan_anzeige.json mit akku_halten und untergrenze; Mess-PV ohne die Abgabe des Zusatzakkus . PLAN_ANZEIGE_V1 (01.12.2026, Buendel e3112b = e1912c, Betreiber 01.12.: 'motor plan vorschau kommt noch nicht?'): jeder Lauf mit --apply schreibt zusaetzlich ~/zeitstrahl/plan_anzeige.json -- der Plan ab dem laufenden Viertel als Reihen der neuen Seite (dieselben Zahlen wie p_*, aus plan_reihen) und die Absicht je Stellweg aus ~/verteiler/absicht.json (Wort, Zeitraum, Grund, scharf = der Treiber sagt es in seinem Kanal ~/treiber/<stellweg>/kanal.json, letzter Stellweg-Test); der Motor liefert die Datei unter /api/v1/plan aus. Ein Fehler dort kippt sensor.zeitstrahl nie (die Datei sagt ok false mit Grund) . VERBRAUCHER_LISTE_V1 (13.11.2026, Block U3a): die Geraete mit Leistung kommen aus den Dingen der Art verbraucher (Rolle w, Kennwert kurz = Buchstabe; Reihenfolge des Standorts) statt aus fuenf festen Rollen; ein fehlerhafter Standort -> Attribut verbraucher_fehler, keine Geraete . ZS_ABBRAND_V1 (01.11.2026, b0111c): der Plan-Streifen Holz auch fuer den laufenden Abbrand (Waermeplan abbrand_kwh) . ZS_HK_AUS_V1 (30.10.2026, b3010c): die Haus-Leiste im Plan aus, wo der Verteiler den Hauskreis abgesenkt stehen laesst (attr hk_aus, V84) . ZS_PUMPE_V1 (19.10.2026): p_hh/p_hn -- die Heizkreispumpen laut Waermeplan
EID = _rolle('aus.zeitstrahl')
SCHRITT = 900                 # ein Viertel
VOR_H = 24
E_WPLAN = _rolle('aus.waermeplan_48h')   # V3: zeiten + t_aussen (Stunde); V4: + solar_brutto_kwh (Stunde)
BM_LOG = os.path.expanduser('~/byd_manager/log.csv')   # V3: ein Lauf je Viertel (2-59/15), was geschrieben wurde
PLAN_MAX_ALTER_S = 7200   # V3 (Pruefer): ein Plan aelter als 2 h -> FEHLER statt einer leeren Zukunft
PLAN_GLOB = os.path.expanduser('~/verteiler/plan_*.json')


def ha(pfad, daten=None):
    """ZEITSTRAHL_V4.1 (b1510e): Zugang und REST aus ~/basis; Content-Type nur noch mit Koerper"""
    try:
        c = basis_ha.HA(*zugang.ha_zugang(), timeout=60)
    except zugang.ZugangFehlt:
        raise RuntimeError('HASS_URL/HASS_TOKEN fehlen -- vorher . ~/.wp_env')
    return json.loads(c.anfrage(pfad, daten) or 'null')


def zahl(s):
    try:
        v = float(s)
        return v if v == v else None
    except (TypeError, ValueError):
        return 1.0 if s in ('on', 'Ein') else (0.0 if s in ('off', 'Aus') else None)   # V3: ETA-Pumpen 'Ein'/'Aus'


def brennt_laut_plan(ab_plan, ab_max, z):
    """V7 ZS_ABBRAND_V1: brennt der laufende Abbrand im Viertel z (iso) laut Waermeplan? In der angebrochenen letzten Stunde nur die Viertel
    vor ihrem Ende (Anteil = kWh der Stunde / ab_max)."""
    if not ab_plan or not ab_max:
        return False
    a_ = ab_plan(z)
    if a_ is None or a_ <= 0.05:
        return False
    return (dt.datetime.fromisoformat(z).minute // 15) * 0.25 < a_ / ab_max - 1e-9


def plan_reihen(P, kap_nutzbar, sol_plan=None, ab_plan=None, ab_max=None):
    """V4: sol_plan = Funktion iso-Viertel -> Kollektor brutto kWh der Stunde (None: kein Wert) oder None. V7: ab_plan/ab_max = der laufende
    Abbrand laut Waermeplan (brennt_laut_plan)."""
    Rp = P['reihen']; A = P.get('attr') or {}
    ct = P.get('preis_ct') or []; ctq = P.get('preis_quelle') or []
    kap = kap_nutzbar * float(A.get('entlade_faktor') or 1.0) if kap_nutzbar else None   # ohne Groesse des Hausakkus keine Akku-Kurve
    if A.get('akku_blind') and not any(Rp['soc']): kap = None   # AKKU_BLIND_ANZEIGE_V1: ohne Ladestand keine Akku-Kurve im Plan (sonst stuende dort 0 %)
    ohne_w = bool(A.get('waerme_weg'))   # WAERME_WEG_ANZEIGE_V1: ohne die Werte der Heizung keine Kurve des Puffers (sonst staende dort 0 kWh)
    n = len(P['zeiten']); R = {k: [] for k in ('pv', 'haus', 'ger', 'wp', 'auto', 'bez', 'soc', 'res', 'puf', 'wp_an', 'sol', 'holz', 'ct', 'ctq', 'ww', 'wws', 'hzs')}
    erw = Rp.get('erwartet') or [0.0] * n
    wws, hzs = [Rp[k] if isinstance(Rp.get(k), list) and len(Rp[k]) == n else None for k in ('ww_strom', 'heiz_strom')]   # STROM_WAERME_V1: Warmwasser und Elektroheizung stecken im Haushalt des Plans, die Seite zeigt sie fuer sich
    wps = Rp['wp_strom'] if isinstance(Rp.get('wp_strom'), list) and len(Rp['wp_strom']) == n else [0.0] * n   # WP_STROM_V1: ebenso der Grundbedarf einer Waermepumpe ohne Puffer
    for i in range(n):
        for k, v in (('pv', Rp['pv'][i] * 4), ('haus', max(0.0, (Rp['haushalt'][i] - erw[i] - (wws[i] if wws else 0.0) - (hzs[i] if hzs else 0.0) - wps[i]) * 4)), ('ger', erw[i] * 4),
                     ('wws', wws[i] * 4 if wws else None), ('hzs', hzs[i] * 4 if hzs else None),
                     ('wp', (Rp['wp_el'][i] + wps[i]) * 4), ('auto', (Rp.get('auto') or [0.0] * n)[i] * 4), ('bez', Rp['netz'][i] * 4),
                     ('soc', Rp['soc'][i] / kap * 100.0 if kap else None), ('res', Rp['floor_eff'][i] / kap * 100.0 if kap else None),
                     ('puf', None if ohne_w else Rp['puffer'][i]), ('wp_an', Rp['wp_an'][i]),
                     ('holz', 1 if (Rp['holz'][i] > 0.01 or brennt_laut_plan(ab_plan, ab_max, P['zeiten'][i])) else 0)):
            R[k].append(v)
        netto = Rp['solar'][i] > 0.05   # Zufluss in den Puffer laut Plan (kWh im Viertel)
        sb = sol_plan(P['zeiten'][i]) if sol_plan else None   # V4: Kollektor brutto, kWh in der Stunde des Viertels
        sol = netto or (sb is not None and sb / 4.0 > 0.05)
        R['sol'].append(1 if sol else 0)
        R['ct'].append(ct[i] if i < len(ct) and isinstance(ct[i], (int, float)) else None)
        _ww = Rp.get('ww_c')   # WW_SPUR_V1 (V15): das Warmwasser im Plan (Grad C), nur wo der Verteiler die Reihe liefert
        R['ww'].append(round(float(_ww[i]), 1) if isinstance(_ww, list) and i < len(_ww) and isinstance(_ww[i], (int, float)) else None)
        R['ctq'].append(1 if (i < len(ctq) and ctq[i] in ('heute', 'morgen', 'spaeter')) else 0)
    return R, kap


def aus_waermeplan(wpl, feld):
    """V3/V4: Waermeplan-Attribute {zeiten, <feld>} (Stunde) -> Funktion iso-Viertel -> Wert der Stunde, die das Viertel enthaelt
    (None ohne Zahl oder hinter dem Horizont). Fehlt das Feld oder ist es leer -> None (der Leser hat seinen Rueckfall)."""
    if not wpl or not wpl.get('zeiten') or not wpl.get(feld) or not isinstance(wpl.get(feld), list):
        return None
    tab = {}
    for z, t in zip(wpl['zeiten'], wpl[feld]):
        try:
            tab[int(dt.datetime.fromisoformat(z).timestamp()) // 3600] = float(t)
        except (TypeError, ValueError):
            pass
    return lambda iso: tab.get(int(dt.datetime.fromisoformat(iso).timestamp()) // 3600)


def ak_fenster(b):
    """V3: die Viertel, fuer die das Protokoll gelesen wird: die Messstrecke [a, b) und das laufende Viertel b (-> ak_b)."""
    return b - VOR_H * 3600, b + SCHRITT


def plan_mit_waerme(P, kap_nutzbar, wpl):
    """V9: plan_reihen mit Solar (brutto) und laufendem Abbrand aus dem Waermeplan -- vorher Zeilen in bauen(), unveraendert."""
    sb = aus_waermeplan(wpl, 'solar_brutto_kwh')   # V4
    ab = aus_waermeplan(wpl, 'abbrand_kwh')   # V7 ZS_ABBRAND_V1: der laufende Abbrand je Stunde
    _abz = []
    for x in ((wpl or {}).get('abbrand_kwh') or []) if ab else []:
        try:
            _abz.append(float(x))
        except (TypeError, ValueError):
            pass
    ab_max = max(_abz) if _abz and max(_abz) > 0.05 else None
    return plan_reihen(P, kap_nutzbar, sb, ab, ab_max)


# ---- V9 PLAN_ANZEIGE_V1: der Plan fuer die Seite Strom + Waerme (Motor /api/v1/plan) ----
PA_DATEI = os.path.expanduser('~/zeitstrahl/plan_anzeige.json')
PA_FASSUNG = 'PLAN_ANZEIGE_V1'
PA_ABSICHT = os.path.expanduser('~/verteiler/absicht.json')
PA_TREIBER = os.path.expanduser('~/treiber')
PA_TESTS = os.path.expanduser('~/einrichtung/stellweg_test')
PA_KATALOG = os.path.expanduser('~/anlage/katalog.json')
# Reihe der Seite (zeitstrahl.js REIHEN) <- Schluessel von plan_reihen, Einheit, Art
PA_REIHEN = (('pv', 'pv', 'kW', 'flaeche'), ('haus', 'haus', 'kW', 'linie'), ('geraete', 'ger', 'kW', 'linie'), ('wp', 'wp', 'kW', 'linie'),
             ('auto', 'auto', 'kW', 'linie'), ('netz', 'bez', 'kW', 'linie'), ('akku', 'soc', '%', 'linie'), ('puffer', 'puf', 'kWh', 'linie'),
             ('preis', 'ct', 'ct', 'stufe'), ('wp_laeuft', 'wp_an', '', 'band'), ('solar', 'sol', '', 'band'), ('holz', 'holz', '', 'band'),
             ('untergrenze', 'res', '%', 'linie'), ('wwstrom', 'wws', 'kW', 'linie'), ('heizstrom', 'hzs', 'kW', 'linie'), ('warmwasser', 'ww', '\u00b0C', 'linie'))   # WW_SPUR_V1 (V15)   # AKKU_HALTEN_ANZEIGE_V1 (V10): Akku-Untergrenze im Plan = p_res (floor_eff / Kapazitaet)
PA_HALTEN = 'AKKU_HALTEN_ANZEIGE_V1'
PA_PUFFER_VOLL = 'PUFFER_VOLL_V1'   # V12: Feld puffer_voll der Plan-Datei der Seite


def pa_akku_halten(ak, a, b, grenze, n_i=None, plan_quelle=None):
    """AKKU_HALTEN_ANZEIGE_V1 (V10): -> Feld akku_halten fuer die Seite, aus denselben Daten wie das alte Bild (i_ak/i_akw/ak_b und grenze).
    ak = akku_protokoll(..., *ak_fenster(b)) (Messstrecke [a, b) und das laufende Viertel b) oder None; grenze = att['grenze'] ([epoch, W]).
    gemessen: ein Zeichen je Viertel ab a ('P' Preis, 'K' Auto, 'H' Rueckfall des Managers, '-' frei, '?' unbekannt -- '?' heisst nie haelt),
    gemessen_w: DISCHARGE_MAX in W (0 = gesperrt, > 0 = begrenzt) oder None; plan: [[epoch, W], ...] die Entlade-Grenze des Plans."""
    n_i = (b - a) // SCHRITT if n_i is None else n_i
    if not ak:
        ak = (['?'] * (n_i + 1), [None] * (n_i + 1), [None] * (n_i + 1), 'FEHLT: nicht gelesen')
    codes = ''.join(c if c in 'PKH-' else '?' for c in ak[0][:n_i + 1])
    ws = [None if w is None else int(w) for w in ak[1][:n_i + 1]]
    plan = []
    for z in grenze if isinstance(grenze, list) else []:
        try:
            plan.append([int(z[0]), int(z[1])])
        except (TypeError, ValueError, IndexError):
            pass
    d = {'fassung': PA_HALTEN, 'schritt': SCHRITT, 'ab': int(a), 'gemessen': codes, 'gemessen_w': ws, 'plan': plan, 'status': str(ak[3])[:120]}
    if plan_quelle is not None:   # AKKU_HALTEN_WEIT_V1 (V11): woher plan kommt (grenze = halten_weit(...)[0])
        d['plan_quelle'] = str(plan_quelle)[:120]
    return d


def grenze_gilt(A, alt_min):   # AKKU_HALTEN_WEIT_V1 (V11): die Plan-Grenze nur, wo der Manager sie nehmen wuerde (V3-Bedingung, unveraendert)
    return str(A.get('status') or '').startswith('OK') and str(A.get('z4b_viertel_status') or '').startswith('OK') and not alt_min


HALTEN_ECHT = True   # HALTEN_ECHT_V1 (23.12.2026). Rueckweg: sed -i 's/^HALTEN_ECHT = True/HALTEN_ECHT = False/' zeitstrahl.py


def _gibt_ab(P):
    """HALTEN_ECHT_V1: -> {epoch: kWh, die der Plan in diesem Viertel aus dem Hausakku nimmt}. Wirft nie: ohne diese Reihe {}."""
    try:
        return dict((int(dt.datetime.fromisoformat(t).timestamp()), float(v)) for t, v in zip(P['zeiten'], P['reihen']['akku_aus']) if v is not None)
    except (TypeError, ValueError, KeyError, AttributeError):
        return {}


def halten_weit(P, grenze, alt_min):
    """AKKU_HALTEN_WEIT_V1 (V11): -> (plan, plan_quelle). plan = [[epoch, W], ...] nach Zeit: die Grenze aus attr.z4b_viertel (grenze, wie V10)
    fuer deren Viertel, dahinter halten.liste der Plan-Datei (je Viertel, in dem der rollende Plan haelt, [t ISO, W]). Plan gilt nicht -> [];
    ohne/kaputte Liste -> grenze wie V10. Rechnet nichts nach: nimmt, was der Verteiler schreibt. Rein, wirft nie."""
    g4 = []
    for z in grenze if isinstance(grenze, list) else []:
        try:
            g4.append([int(z[0]), int(z[1])])
        except (TypeError, ValueError, IndexError):
            pass
    A = P.get('attr') if isinstance(P, dict) and isinstance(P.get('attr'), dict) else {}
    if not grenze_gilt(A, alt_min):
        return g4, 'Plan gilt nicht (Status, z4b_viertel_status oder Alter)'
    h = P.get('halten')
    if not isinstance(h, dict) or 'liste' not in h:
        return g4, 'nur z4b_viertel: die Plan-Datei traegt keine halten.liste'
    if not str(h.get('status') or '').startswith('OK'):
        return g4, ('nur z4b_viertel: halten %s' % h.get('status'))[:120]
    weit = []
    try:
        if not isinstance(h['liste'], list):
            raise ValueError('keine Liste')
        for e in h['liste']:
            w = e[1]
            if isinstance(w, bool) or not isinstance(w, (int, float)) or not w >= 0 or w == float('inf'):
                raise ValueError('Leistung %r' % (w,))
            weit.append([int(dt.datetime.fromisoformat(e[0]).timestamp()), int(round(float(w)))])
    except (TypeError, ValueError, IndexError, KeyError, AttributeError, OverflowError) as e_:
        return g4, ('nur z4b_viertel: halten.liste kaputt (%s)' % e_)[:120]
    gedeckt = set()   # die Viertel, die z4b_viertel traegt (auch frei): dort gilt, was der Manager nimmt
    for z in (A.get('z4b_viertel') or []) if isinstance(A.get('z4b_viertel'), list) else []:
        try:
            gedeckt.add(int(dt.datetime.fromisoformat(z['t']).timestamp()))
        except (TypeError, ValueError, KeyError, AttributeError):
            pass
    ab_ = _gibt_ab(P) if HALTEN_ECHT else {}   # die Liste entsteht vor dem Netzladen: laedt der Plan danach nach, gibt der Akku in manchem dieser Viertel doch ab, dann haelt er nicht
    dazu = {t: w for t, w in weit if t not in gedeckt and ab_.get(t, 0.0) <= w * SCHRITT / 3.6e6 + 0.005}
    plan = sorted(g4 + [[t, w] for t, w in dazu.items()])
    return plan, 'z4b_viertel %d + halten.liste %d Viertel' % (len(g4), len(dazu))


def akku_halten_feld(ak, att, P):   # AKKU_HALTEN_WEIT_V1 (V11): das Feld akku_halten aus Protokoll, Sensor-Attributen (a, b, grenze, plan_alt_min) und Plan-Datei
    pw, pq = halten_weit(P, att.get('grenze'), att.get('plan_alt_min'))
    if ak and str(ak[3]).startswith('FEHLT') and not os.path.exists(BM_LOG) and pa_fremd():   # DASHBOARD_SCHEMA_V1: das Protokoll gibt es nur am Referenzstandort
        ak = tuple(ak[:3]) + ('OK: ohne Protokoll an diesem Standort',)
    return pa_akku_halten(ak, att['a'], att['b'], pw, None, pq)


def pa_zeile(zeilen, t):
    """die Zeile einer Absicht, die den Zeitpunkt t (epoch s) enthaelt (bis None = offen bis zur naechsten Zeile); sonst die naechste kuenftige; sonst None"""
    zs = []
    for z in zeilen or []:
        try:
            zs.append((dt.datetime.fromisoformat(z['ab']).timestamp(), dt.datetime.fromisoformat(z['bis']).timestamp() if z.get('bis') else None, z))
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    zs.sort(key=lambda x: x[0])
    for k, (a_, b_, z) in enumerate(zs):
        ende = b_ if b_ is not None else (zs[k + 1][0] if k + 1 < len(zs) else float('inf'))
        if a_ <= t < ende:
            return z
    kuenftig = [x for x in zs if x[0] > t]
    return kuenftig[0][2] if kuenftig else None


PA_ZUSATZ = (('ladeziel_pct', 'bis %d %%'), ('entladeleistung_w', '%d W'), ('ladeleistung_w', 'Laden %d W'), ('laden_max_w', 'Laden max. %d W'),
             ('entladen_max_w', 'Entladen max. %d W'), ('leistung_w', 'Leistung %d W'), ('schwelle_w', 'Schwelle %d W'), ('stufe', 'Stufe %s'))


def pa_wort(z):
    """Wort der Zeile ohne Unterstrich, dazu hoechstens zwei Zusaetze als Klartext (z. B. Ladeziel 'frei . bis 70 %')"""
    w = str(z.get('wort') or '').replace('_', ' ')
    zs = z.get('zusatz') if isinstance(z.get('zusatz'), dict) else {}
    teile = []
    for k, fmt in PA_ZUSATZ:
        v = zs.get(k)
        if isinstance(v, bool) or v is None:
            continue
        try:
            teile.append(fmt % (round(v) if '%d' in fmt else v))
        except (TypeError, ValueError):
            continue
    return ' \u00b7 '.join([w] + teile[:2]) if w else ' \u00b7 '.join(teile[:2])


PA_KANAL_MAX_S = 45 * 60   # wie platte.py TREIBER_MAX_MIN: so alt darf der Kanal eines Treibers sein


STELLER_ANZEIGE = True   # STELLER_ANZEIGE_V1 (V13). Rueckweg: sed -i 's/^STELLER_ANZEIGE = True/STELLER_ANZEIGE = False/' ~/zeitstrahl.py (= V12)
PA_STELLER = os.path.expanduser('~/platte/steller.json')   # STELLER_ANZEIGE_V1: schreibt platte.py je Lauf (alle 5 min), nur auf dem Rechner
PA_STELLER_FASSUNG = 'STELLER_DATEI_V1'
PA_STELLER_MAX_S = 20 * 60   # STELLER_ANZEIGE_V1: aelter -> der eigene Kanal wie V12 (platte steht dann, das meldet der Waechter)


def pa_steller(t, pfad=None):
    """STELLER_ANZEIGE_V1 (V13): -> {stellweg: {scharf, gesperrt, grund, kanal}} fuer die Stellwege, die laut ~/platte/steller.json die App stellt.
    Datei fehlt (in der App immer), fremde Fassung, kaputt, aelter als PA_STELLER_MAX_S oder mehr als 5 min in der Zukunft: {} -- dann gilt fuer
    jeden Stellweg der Kanal im eigenen Ordner wie V12. Wirft nie."""
    if not STELLER_ANZEIGE:
        return {}
    try:
        with open(pfad or PA_STELLER) as f:
            d = json.loads(f.read(262144))
        if not isinstance(d, dict) or d.get('fassung') != PA_STELLER_FASSUNG or not isinstance(d.get('orte'), dict) or not isinstance(d.get('app'), dict):
            return {}
        alter = t - dt.datetime.fromisoformat(str(d.get('stand'))).timestamp()
        if alter > PA_STELLER_MAX_S or alter < -300:
            return {}
        return {sw: e for sw, e in d['app'].items() if d['orte'].get(sw) == 'app' and isinstance(e, dict)}
    except Exception:   # noqa: BLE001
        return {}


PA_NICHTS_DA = 'Hier ist noch nichts eingerichtet, das die App stellen kann.'
PA_NICHT_EINGERICHTET = 'schaltet hier noch nicht: die App schl\u00e4gt es nur vor und stellt nichts'   # DASHBOARD_SCHEMA_V1


def pa_fremd():
    """DASHBOARD_SCHEMA_V1: ein Standort ohne die Vorlagen des Referenzstandorts (anlage.json ohne_vorlage) hat keinen bisherigen Weg neben der App;
    ein Stellweg ohne Treiber ist dort einfach nicht eingerichtet. Unlesbarer Standort -> False (Satz wie bisher)."""
    try:
        return bool(basis_anlage.ohne_vorlage())
    except Exception:   # noqa: BLE001
        return False


def pa_kanal(stellweg, t, ordner=None, steller=None):
    """der Fehlerkanal des Treibers ~/treiber/<stellweg>/kanal.json (die Manager schreiben ihn je Lauf): -> ('scharf', None) wenn er frisch ist,
    betrieb scharf und Status OK; sonst (Wort, Grund) -- 'kein Treiber', 'Schatten', 'Rueckfall', 'Kanal alt' bzw. 'Kanal nicht lesbar'.
    STELLER_ANZEIGE_V1 (V13): steht der Stellweg in steller (pa_steller: die App stellt ihn), gilt ihr Eintrag -- scharf nur, wenn die App scharf
    meldet UND ihr Kanal frisch, scharf und OK ist; angehalten bzw. eingerichtet ohne zu stellen mit ihrem Grund."""
    a = (steller or {}).get(stellweg)
    if a is not None:
        if a.get('scharf') is not True:
            g_ = str(a.get('grund') or 'ohne Grund')
            if a.get('gesperrt') is True:
                return 'Rueckfall', ('in der App angehalten (%s)' % g_)[:160]
            return 'Schatten', ('in der App eingerichtet, stellt aber nicht: %s' % g_)[:160]
        k = a.get('kanal')
        if not isinstance(k, dict):
            return 'Schatten', 'die App meldet noch keinen Kanal des Treibers'
        try:
            return _pa_kanal_urteil(k, t)
        except Exception as e:   # noqa: BLE001
            return 'Kanal nicht lesbar', ('Kanal der App nicht lesbar (%s)' % type(e).__name__)[:80]
    d_ = os.path.join(ordner or PA_TREIBER, stellweg)
    if not os.path.isdir(d_):
        return 'kein Treiber', PA_NICHT_EINGERICHTET if pa_fremd() else 'kein Treiber liest diese Vorgabe (bisheriger Weg)'
    try:
        with open(os.path.join(d_, 'kanal.json')) as f:
            k = json.load(f)
        return _pa_kanal_urteil(k, t)
    except FileNotFoundError:
        return 'Schatten', 'Treiber ohne Kanal (nicht scharf)'
    except Exception as e:   # noqa: BLE001
        return 'Kanal nicht lesbar', ('Kanal nicht lesbar (%s)' % type(e).__name__)[:80]


def _pa_kanal_urteil(k, t):
    """STELLER_ANZEIGE_V1: das Urteil ueber einen gelesenen Kanal (Datei auf dem Rechner oder Eintrag der App) -- die Zeilen von V12. Wirft bei einem
    Kanal ohne lesbaren Stand (der Aufrufer macht daraus 'Kanal nicht lesbar')."""
    st, alter = str(k.get('status') or ''), t - dt.datetime.fromisoformat(str(k.get('stand'))).timestamp()
    if alter > PA_KANAL_MAX_S:
        return 'Kanal alt', 'letzte R\u00fcckmeldung vor %d min' % (alter // 60)
    if k.get('betrieb') != 'scharf':
        return 'Schatten', 'Schatten: der Treiber rechnet mit, stellt aber nicht'
    if st.startswith('OK'):
        return 'scharf', None
    if st.startswith('RUECKFALL'):
        return 'Rueckfall', ('R\u00fcckfall: ' + st.split(':', 1)[-1].strip())[:160]
    t_, ok_ = grund_teil(st.split(';', 1)[0].strip()) if st.startswith('PAUSE') else (None, False)   # KANAL_KLAR_V1: der Klartext, den es dafuer schon gibt, statt eines abgeschnittenen Rohtexts
    return 'Kanal', (t_[:1].upper() + t_[1:] if ok_ and t_ else 'Treiber meldet: ' + st)[:160]


def pa_grund(g):
    if isinstance(g, dict):
        return ' \u00b7 '.join(str(v) for v in g.values() if v not in (None, ''))[:200]
    return '' if g is None else str(g)[:200]


def pa_test(stellweg, ordner=None):
    """der juengste Bericht von werkzeug/stellweg_test.py fuer diesen Stellweg: 'bestanden 22.11.' bzw. sein Ergebnis; ohne Bericht 'keiner'"""
    try:
        namen = sorted(n for n in os.listdir(ordner or PA_TESTS) if n.endswith('_%s_bericht.json' % stellweg))
    except OSError:
        return 'keiner'
    if not namen:
        return 'keiner'
    try:
        with open(os.path.join(ordner or PA_TESTS, namen[-1])) as f:
            d = json.load(f)
        am = dt.datetime.fromisoformat(str(d.get('geprueft_am'))).strftime('%d.%m.')
        return ('%s %s' % (d.get('ergebnis') or 'ohne Ergebnis', am))[:80]
    except Exception as e:   # noqa: BLE001 -- ein kaputter Bericht steht als solcher da, nie als 'keiner'
        return ('Bericht nicht lesbar (%s)' % type(e).__name__)[:80]


def pa_absicht(t, absicht=None, katalog=None, treiber=None, tests=None, steller=None):
    """-> (Liste je Stellweg fuer die Seite, Satz oder None). scharf nur, wenn der Treiber des Stellwegs es selbst sagt: sein Kanal frisch,
    betrieb scharf, Status OK (pa_kanal) -- nie aus Marker-Dateien geraten. Absicht aelter als 30 min (so lange nehmen die Treiber sie) -> leer mit Satz."""
    if absicht is None:
        try:
            with open(PA_ABSICHT) as f:
                absicht = json.load(f)
        except FileNotFoundError:
            return [], 'keine Absicht (Datei fehlt)'
        except ValueError as e:
            return [], ('Absicht nicht lesbar (%s)' % e)[:120]
    if not isinstance(absicht, dict) or not isinstance(absicht.get('stellwege', {}), dict):
        return [], 'Absicht in unbekannter Form'
    if not str(absicht.get('status', '')).startswith('OK'):
        return [], ('Absicht: %s' % absicht.get('status'))[:120]
    try:
        if t - dt.datetime.fromisoformat(str(absicht.get('stand'))).timestamp() > 1800:
            return [], 'Absicht alt (Stand %s)' % absicht.get('stand')
    except ValueError:
        return [], 'Absicht ohne Zeitstempel'
    sw_kat = (katalog or {}).get('stellwege') or {}
    if steller is None:   # STELLER_ANZEIGE_V1 (V13): im echten Lauf (ohne gestellten Treiber-Ordner) einmal ~/platte/steller.json
        steller = pa_steller(t) if treiber is None else {}
    out = []
    for sw, d in sorted((absicht.get('stellwege') or {}).items()):
        d = d if isinstance(d, dict) else {}
        z = pa_zeile(d.get('zeilen'), t) or {}
        kw, kg = pa_kanal(sw, t, treiber, steller)
        if kw == 'kein Treiber' and sw in PA_NUR_WP and not pa_hat_platz('waermepumpe'):
            continue   # DASHBOARD_SCHEMA_V1: ohne Waermepumpe gibt es nichts anzuheben, solange niemand den Stellweg eingerichtet hat
        g = z.get('satz') or pa_grund(z.get('grund')) or ('Status: %s' % d.get('status') if not str(d.get('status', 'OK')).startswith('OK') else '')
        out.append({'stellweg': sw, 'anzeige': ((sw_kat.get(sw) or {}).get('text') or pa_dingname(sw) or sw)[:80], 'wort': pa_wort(z), 'scharf': kw == 'scharf',
                    'ab': z.get('ab'), 'bis': z.get('bis'), 'test': pa_test(sw, tests), 'grund': ((kg + ' \u00b7 ' if kg else '') + g)[:200]})
    if not out and pa_fremd():
        return [], PA_NICHTS_DA
    return out, None


# LADEPUNKTE_ANZEIGE_V1 (ZEITSTRAHL_V14, 19.12.2026, Paket 20c evcc voll): der Verteiler V144 (LADEPUNKTE_V1) legt ab zwei Auto-Ladepunkten je Ladepunkt
# die Reihe auto_lp<nr> (kWh je Viertel, Summe = auto) in die Plan-Datei und nennt im Attribut ladepunkte je Ladepunkt nr, titel, reihe. Die Seite
# bekommt je Ladepunkt eine Reihe {'name': 'ladepunkt_<nr>', 'titel': <Titel in evcc>, 'einheit': 'kW', 'art': 'linie', 'punkte'}; 'auto' bleibt die
# Summe. Ohne Ladepunkte (ein Auto, Referenzstandort) keine neue Reihe -- die Seite wie V13. Rueckweg: sed -i 's/^LADEPUNKTE_ANZEIGE = True/
# LADEPUNKTE_ANZEIGE = False/' ~/zeitstrahl.py
LADEPUNKTE_ANZEIGE = True


PA_NUR_WP = ('heizkurve', 'sg_ready')   # DASHBOARD_SCHEMA_V1: Stellwege der Waermepumpe


def pa_hat_platz(platz):
    """DASHBOARD_SCHEMA_V1: hat das Haus ein Ding an diesem Platz? Ein unlesbarer Standort -> True (dann laesst die Seite nichts weg)."""
    try:
        return bool(basis_anlage.hat_platz(platz))
    except Exception:   # noqa: BLE001
        return True


def pa_dingname(sw):
    """DASHBOARD_SCHEMA_V1: ein Geraet des Standorts (Stellweg ding_<id>) heisst wie in der Einrichtung, nicht wie seine Kennung; None ohne."""
    try:
        if sw.startswith('ding_'):
            for d in basis_anlage.dinge():
                if d.get('id') == sw[5:]:
                    return str((d.get('geraet') or {}).get('name') or d.get('name') or '') or None
    except Exception:   # noqa: BLE001
        pass
    return None


def pa_ladepunkte(P, q0, k0):
    """LADEPUNKTE_ANZEIGE_V1: -> [Reihe je Ladepunkt] aus P['reihen']['auto_lp<nr>'] und P['attr']['ladepunkte']; [] ohne. Wirft nie."""
    out = []
    try:
        R = P.get('reihen') or {}
        for e in (P.get('attr') or {}).get('ladepunkte') or []:
            if not isinstance(e, dict) or not isinstance(e.get('nr'), int) or not e.get('reihe'):
                continue
            w = R.get('auto_lp%d' % e['nr'])
            if not isinstance(w, list):
                continue
            pk = [[q0 + (k0 + i) * 900, round(float(v) * 4.0, 3) if isinstance(v, (int, float)) and not isinstance(v, bool) else None] for i, v in enumerate(w[k0:])]
            if any(x[1] is not None for x in pk):
                out.append({'name': 'ladepunkt_%d' % e['nr'], 'titel': str(e.get('titel') or 'Ladepunkt %d' % e['nr'])[:40], 'einheit': 'kW', 'art': 'linie', 'punkte': pk})
    except Exception:
        return []
    return out


def pa_akku_netz(R, q0, k0):
    """ZEITSTRAHL_KLAR_V1 (V18): Akku-Leistung (kW, > 0 gibt ab, < 0 laedt) und Einspeisung (kW) aus den kWh je Viertel des Plans. Vorher rechnete
    die Seite die Akku-Leistung aus der Bilanz und hielt eingespeisten Strom fuer Laden."""
    def kw(v):
        return float(v) * 4.0 if isinstance(v, (int, float)) and not isinstance(v, bool) else None
    aus = []
    ein, ab, ex = R.get('akku_ein'), R.get('akku_aus'), R.get('export')
    if isinstance(ein, list) and isinstance(ab, list):
        pk = [[q0 + (k0 + i) * 900, None if kw(x) is None or kw(y) is None else round(kw(y) - kw(x), 3)] for i, (x, y) in enumerate(zip(ein[k0:], ab[k0:]))]
        if any(p[1] is not None for p in pk):
            aus.append({'name': 'akku_leistung', 'einheit': 'kW', 'art': 'linie', 'punkte': pk})
    if isinstance(ex, list):
        pk = [[q0 + (k0 + i) * 900, None if kw(x) is None else round(kw(x), 3)] for i, x in enumerate(ex[k0:])]
        if any(p[1] is not None for p in pk):
            aus.append({'name': 'einspeisung', 'einheit': 'kW', 'art': 'flaeche', 'punkte': pk})
    return aus


PA_WW_QUELLE = 'WW_QUELLE_V1'
WW_QUELLE_AB = 0.05   # kWh im Viertel; darunter heizt die Quelle nicht (dieselbe Schwelle wie die Sonne im Puffer)


WW_QUELLE_STEIGT_K = 0.05   # K im Viertel; Waermepumpe und Puffer stehen nur, wo das Warmwasser waermer wird (sonst haelt es warm: sie gleichen laufend aus)


def pa_ww_quelle(R, b, k0, n, heizt=None):
    """WW_QUELLE_V1: woraus der Plan das Warmwasser je Viertel heizt -> {'fassung', 'ab', 'schritt', 'viertel'} oder None. Es zaehlt die Quelle mit den meisten kWh im Viertel:
    h geplantes Holz, b laufendes Feuer, s Sonne, e Heizstab, p aus dem Puffer, w Waermepumpe; - keine. Die Waermepumpe hat keine eigene Reihe (wp_th heizt auch den Puffer): ihr
    Anteil ist, was die anderen am Anstieg nicht erklaeren. heizt = attr.warmwasser.heizt des Verteilers {'wer', 'kwh_je_k', 'start_c'} (ein Heizstab im Puffer steht nicht darin)."""
    ww = R.get('ww_c'); heizt = heizt if isinstance(heizt, dict) else {}; wer = heizt.get('wer') if isinstance(heizt.get('wer'), (list, tuple)) else ()
    if not isinstance(ww, list):
        return None
    zahl_ = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None
    z = lambda r, i: (zahl_(r[i]) or 0.0) if isinstance(r, list) and 0 <= i < len(r) else 0.0
    rr = [(c, R.get(k)) for c, k in (('h', 'ww_holz'), ('b', 'ww_abbrand'), ('s', 'ww_solar'))] + ([('e', R.get('ohm'))] if 'heizstab' in wer else [])
    kk = zahl_(heizt.get('kwh_je_k')) or 0.0; aus = ''
    for i in range(k0, n):
        vor = zahl_(ww[i - 1] if i else heizt.get('start_c')) if i < len(ww) else None
        k = zahl_(ww[i]) - vor if vor is not None and zahl_(ww[i]) is not None else 0.0
        l = [(z(r, i), c) for c, r in rr]
        if k > WW_QUELLE_STEIGT_K:
            if 'puffer' in wer: l.append((z(R.get('ww_puffer'), i), 'p'))
            if 'waermepumpe' in wer and z(R.get('wp_th'), i) > 0.0: l.append((min(z(R.get('wp_th'), i), k * kk - sum(x[0] for x in l)), 'w'))
        w, c = max(l, key=lambda x: x[0])
        aus += c if w > WW_QUELLE_AB else '-'
    return {'fassung': PA_WW_QUELLE, 'ab': b, 'schritt': SCHRITT, 'viertel': aus} if aus.strip('-') else None


def pa_wiederholt(quelle, q0, k0):
    """PREIS_ART_V1: [[von, bis], ...] (unix), wo der Plan mangels Vorhersage die Preise des letzten bekannten Tages wiederholt, ab Viertel k0"""
    out = []
    for i in range(k0, len(quelle)):
        if quelle[i] == 'wiederholt':
            t = q0 + i * 900
            if out and out[-1][1] == t:
                out[-1][1] = t + 900
            else:
                out.append([t, t + 900])
    return out


def plan_anzeige(P, Pl, jetzt, absicht_liste, absicht_satz, quelle=None, akku_halten=None, absicht=None, dinge=None, sicher=None):
    """-> PLAN_V1 fuer die Seite: Reihen ab dem laufenden Viertel ([epoch s, Wert]), Absicht je Stellweg. Rein (Selbsttest ohne Dateien).
    V10 AKKU_HALTEN_ANZEIGE_V1: akku_halten (pa_akku_halten) steht, wenn gegeben, als eigenes Feld daneben (der Motor reicht die Datei ganz durch)."""
    b = int(jetzt.timestamp()) // SCHRITT * SCHRITT
    q0 = int(dt.datetime.fromisoformat(P['zeiten'][0]).timestamp())
    roh = {'schnittstelle': 1, 'fassung': PA_FASSUNG, 'zeitstrahl': VERSION, 'geschrieben': jetzt.astimezone().isoformat(timespec='seconds'),
           'um': P.get('stand'), 'quelle': quelle}
    if b - q0 > PLAN_MAX_ALTER_S:
        return dict(roh, ok=False, grund='Plan veraltet (seit %s, %d min)' % (P.get('stand'), (b - q0) // 60))
    k0 = max(0, (b - q0) // 900)
    reihen = []
    for name, k, einheit, art in PA_REIHEN:
        w = Pl.get(k) or []
        pk = [[q0 + (k0 + i) * 900, None if v is None else round(float(v), 3)] for i, v in enumerate(w[k0:])]
        if any(x[1] is not None for x in pk):
            reihen.append({'name': name, 'einheit': einheit, 'art': art, 'punkte': pk})
    nl = (P.get('reihen') or {}).get('netzladen')   # NETZLADEN_ANZEIGE_V1 (V12): Netzbezug, der den Akku laedt (AC-kWh je Viertel -> kW)
    if isinstance(nl, list):
        pk = [[q0 + (k0 + i) * 900, round(float(v) * 4.0, 3) if isinstance(v, (int, float)) and not isinstance(v, bool) else None] for i, v in enumerate(nl[k0:])]
        if any(x[1] is not None for x in pk):
            reihen.append({'name': 'netzladen', 'einheit': 'kW', 'art': 'flaeche', 'punkte': pk})
    hs = (P.get('reihen') or {}).get('ohm')   # HEIZSTAB_ANZEIGE_V1 (V17): der Heizstab im Plan (kWh je Viertel -> kW), nur an einem Haus mit Heizstab
    if isinstance(hs, list) and pa_hat_platz('heizstab'):
        pk = [[q0 + (k0 + i) * 900, round(float(v) * 4.0, 3) if isinstance(v, (int, float)) and not isinstance(v, bool) else None] for i, v in enumerate(hs[k0:])]
        if any(x[1] is not None for x in pk):
            reihen.append({'name': 'heizstab', 'einheit': 'kW', 'art': 'linie', 'punkte': pk})
    reihen.extend(pa_akku_netz(P.get('reihen') or {}, q0, k0))   # ZEITSTRAHL_KLAR_V1 (V18)
    if LADEPUNKTE_ANZEIGE:   # LADEPUNKTE_ANZEIGE_V1 (V14): ab zwei Auto-Ladepunkten je Ladepunkt eine Reihe (Plan, kW), Name in evcc als titel
        reihen.extend(pa_ladepunkte(P, q0, k0))
    roh.update(ok=True, reihen=reihen, absicht=absicht_liste)
    try:
        roh['geplant'] = basis_geplant.bilden(P, reihen, absicht, dinge, jetzt.timestamp())   # GEPLANT_V1: die Seite zeigt genau diese Liste
    except Exception as e:   # noqa: BLE001 -- der Plan der Seite haengt nie an der Liste; ohne sie nimmt basis/baender.py die Reihen
        print('FEHLER geplant: %s: %s' % (type(e).__name__, e), file=sys.stderr)
    ge = next((q0 + i * 900 for i, v in enumerate(Pl.get('ctq') or []) if i >= k0 and not v), None)   # ZEITSTRAHL_KLAR_V1: ab hier ist der Preis angenommen
    if ge is not None:
        roh['preis_geschaetzt_ab'] = ge
        if ge > q0 + k0 * 900 or (P.get('preis_quelle') or [])[k0:k0 + 1] == ['prognose'] and not any(Pl['ctq'][k0:]):   # PREIS_ART_V1: dort gibt es keine Vorhersage. Ist schon das laufende Viertel nicht bekannt und auch nicht vorhergesagt (oder kommen danach noch echte Preise), fehlt der Preis des Hauses (PREIS_OHNE_V1: alte Preise oder eine Annahme): kein Feld, die Seite sagt 'geschaetzt'
            roh['preis_wiederholt'] = pa_wiederholt(P.get('preis_quelle') or [], q0, k0)
    A_ = P.get('attr') or {}
    dk = A_.get('decke_kwh')   # PUFFER_VOLL_V1 (V12): voll = die Decke des Puffers im Plan, leer = 0 kWh
    if isinstance(dk, (int, float)) and not isinstance(dk, bool) and dk > 0 and not A_.get('waerme_weg'):
        roh['puffer_voll'] = {'fassung': PA_PUFFER_VOLL, 'voll_kwh': round(float(dk), 1), 'leer_kwh': 0.0, 'quelle': str(A_.get('decke_quelle') or '')[:120]}
    ge_ = P.get('gemeinsam') or A_.get('gemeinsam')   # GEMEINSAM_TEXT_V1: die gemeinsame Rechnung; die Saetze stehen schon in der Absicht, hier nur Ergebnis und Rueckfall
    if isinstance(ge_, dict):
        roh['gemeinsam'] = dict(ge_)
        hw_ = basis_gemeinsam_text.hinweis(ge_)
        if hw_:
            roh['gemeinsam']['hinweis'] = hw_
            if not ge_.get('stand') and isinstance(ge_.get('waerme'), dict): roh['gemeinsam']['stand'] = ge_['waerme'].get('stand')   # WAERME_MELDEN_V1: ohne Hausakku traegt nur die Waerme ein Alter
    if A_.get('akku_blind'):   # AKKU_BLIND_ANZEIGE_V1 (V19, Paket 46): der Plan rechnet ohne den Hausakku -- die Seite sagt es ueber dem Diagramm
        roh['hinweis'] = str(A_['akku_blind'])[:200] + '.'
    if A_.get('waerme_weg'):   # WAERME_WEG_ANZEIGE_V1 (Paket 72): er rechnet ohne die Heizung
        roh['hinweis'] = ' '.join(x_ for x_ in (roh.get('hinweis'), str(A_['waerme_weg'])[:200] + '.') if x_)
    if isinstance(A_.get('urlaub'), dict):   # URLAUB_ALLE_V1 (Paket 48): die Karte Urlaub sagt, was der Plan daraus macht
        roh['urlaub'] = dict(A_['urlaub'], warmwasser=isinstance(A_.get('warmwasser'), dict))
        if isinstance(roh['urlaub'].get('geraete'), list):   # Namen, wie sie ueberall auf der Seite stehen
            roh['urlaub']['geraete'] = [[name_klar(x[0])] + list(x[1:]) for x in roh['urlaub']['geraete'] if isinstance(x, (list, tuple)) and x]
    if isinstance(A_.get('verbrauch_an'), list):   # VORHABEN_V1: was von "Grosser Verbrauch geplant" im Plan steht
        roh['verbrauch'] = A_['verbrauch_an']
    if isinstance(A_.get('wp_netz'), dict) and A_['wp_netz'].get('aktiv'):   # VORHABEN_V1: was der Plan aus "Kein Holz bis" macht
        roh['holzpause'] = dict({k: A_['wp_netz'].get(k) for k in ('aktiv', 'bis', 'reicht', 'luecke_ab', 'kwh_48h')}, wp=not dinge or any(isinstance(d_, dict) and d_.get('platz') == 'waermepumpe' for d_ in dinge))
    if isinstance(A_.get('warmwasser_karte'), list):   # WW_KARTE_V1 (Paket 58): die Karte Warmwasser zeigt je Geraet Verlauf, Laeufe, Legionellen und den gelernten Verbrauch
        N_ = {str(d_.get('id')): d_.get('name') or d_.get('text') for d_ in dinge or [] if isinstance(d_, dict)}
        roh['wasser'] = [dict(x, name=N_.get(str(x.get('ding'))) or x.get('name') or name_klar(str(x.get('ding')))) for x in A_['warmwasser_karte'] if isinstance(x, dict)]
    if akku_halten is not None:   # AKKU_HALTEN_ANZEIGE_V1
        roh['akku_halten'] = akku_halten
    si_ = basis_plan_sicher.anzeige(sicher, P.get('stand'), b, max(0, len(P['zeiten']) - k0))   # PLAN_SICHER_V1: nur zu genau diesem Plan; ohne das Feld blasst die Seite nach der Entfernung
    if si_:
        roh['sicher'] = si_
    wq_ = pa_ww_quelle(P.get('reihen') or {}, b, k0, len(P['zeiten']), (A_.get('warmwasser') or {}).get('heizt') if isinstance(A_.get('warmwasser'), dict) else None)   # WW_QUELLE_V1
    if wq_:
        roh['ww_quelle'] = wq_
    if absicht_satz:
        roh['absicht_satz'] = absicht_satz
    return roh


def pa_geplant_ein(absicht_liste):
    """GEPLANT_V1: -> (absicht.json oder None, Dinge des Standorts oder []). Nur eine Absicht, die pa_absicht gelten laesst (frisch, Status OK). Wirft nie."""
    ab, di = None, []
    try:
        if absicht_liste:
            with open(PA_ABSICHT) as f:
                ab = json.load(f)
    except Exception:   # noqa: BLE001
        ab = None
    try:
        di = basis_anlage.dinge()
    except Exception:   # noqa: BLE001 -- ohne lesbaren Standort heissen die Eintraege nach ihrer Kennung
        pass
    return ab, di


def pa_schreiben(d, pfad=None):
    pfad = pfad or PA_DATEI
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    tmp = pfad + '.neu'
    with open(tmp, 'w', encoding='ascii') as f:
        json.dump(d, f, ensure_ascii=True, separators=(',', ':'))
    os.replace(tmp, pfad)


def bauen(P, jetzt, ak=None):
    """-> Attribute fuer sensor.zeitstrahl. Rein (Selbsttest ohne HA). ak = akku_protokoll(...) oder None."""
    b = int(jetzt.timestamp()) // SCHRITT * SCHRITT
    q0 = int(dt.datetime.fromisoformat(P['zeiten'][0]).timestamp())
    alt_min = (b - q0) // 60 if b - q0 > PLAN_MAX_ALTER_S else None   # aelter: der Sensor sagt wie alt, die Seite zeigt keinen Plan
    A = P.get('attr') or {}
    att = {'version': VERSION, 'stand': jetzt.astimezone().isoformat(timespec='minutes'), 'plan_stand': P.get('stand'),
           'a': b - VOR_H * 3600, 'b': b, 'schritt': SCHRITT, 'plan_alt_min': alt_min, 'ak_status': ak[3] if ak else 'FEHLT: nicht gelesen',
           'grenze': [], 'friendly_name': 'Zeitstrahl', 'icon': 'mdi:chart-timeline-variant-shimmer'}
    ok_ = grenze_gilt(A, alt_min)   # AKKU_HALTEN_WEIT_V1 (V11): dieselbe Bedingung an einer Stelle
    for z in (A.get('z4b_viertel') or [])[:4] if ok_ else []:   # V3: die Entlade-Grenze des Plans, nur wo der Manager sie nehmen wuerde
        try:
            if z.get('grenze_w') is not None:
                att['grenze'].append([int(dt.datetime.fromisoformat(z['t']).timestamp()), int(round(float(z['grenze_w'])))])
        except (TypeError, ValueError, KeyError):
            pass
    return att


def neuester_plan(dateien):
    """[(pfad, mtime)] -> der neueste nach mtime statt Dateiname (die doppelte Stunde am 25.10. sortiert nach Namen falsch) oder None."""
    return max(dateien, key=lambda x: x[1])[0] if dateien else None


def lauf(apply):
    jetzt = dt.datetime.now(dt.timezone.utc)
    try:
        b = int(jetzt.timestamp()) // SCHRITT * SCHRITT
        neu = neuester_plan([(p, os.path.getmtime(p)) for p in glob.glob(PLAN_GLOB)])
        if not neu:
            raise RuntimeError('keine Plan-Datei in ~/verteiler')
        P = json.load(open(neu))
        kap = basis_anlage.akku_kap(lambda e: zahl((ha('/api/states/' + e) or {}).get('state')))   # REGLER_ANGABE_V1: Angabe des Standorts > Regler
        try:
            wpl = (ha('/api/states/' + E_WPLAN) or {}).get('attributes')
        except Exception:
            wpl = None
        ak = akku_protokoll(BM_LOG, *ak_fenster(b))   # V3: was der byd_manager je Viertel geschrieben hat, dazu das laufende
        att = bauen(P, jetzt, ak)
        st = 'OK'
        if '--cron' not in sys.argv:
            pw_, pq_ = halten_weit(P, att['grenze'], att['plan_alt_min'])   # wirft nie
            print('%s . %s . %s%s . Akku-Protokoll %s . Akku haelt im Plan: %d Viertel, %s' % (VERSION, att['stand'], os.path.basename(neu),
                  ' ALT %d min' % att['plan_alt_min'] if att['plan_alt_min'] else '', att['ak_status'], len(pw_), pq_))
    except Exception as e:
        st, att = 'FEHLER', {'version': VERSION, 'stand': jetzt.astimezone().isoformat(timespec='minutes'),
                             'fehler': ('%s: %s' % (type(e).__name__, e))[:200], 'friendly_name': 'Zeitstrahl'}
        print('FEHLER', att['fehler'], file=sys.stderr)
    if apply:   # V9 PLAN_ANZEIGE_V1: die Datei fuer die Seite -- ein Fehler hier kippt den Sensor nie
        try:
            if st == 'OK':
                try:
                    with open(PA_KATALOG) as f_:
                        kat_ = json.load(f_)
                except Exception:   # noqa: BLE001 -- ohne die Datei daneben gilt der Katalog des Standorts (sonst stehen Kennungen statt Namen da)
                    try:
                        kat_ = basis_anlage.katalog()
                    except Exception:   # noqa: BLE001
                        kat_ = {}
                Pl_, _k = plan_mit_waerme(P, kap, wpl)
                al_, as_ = pa_absicht(jetzt.timestamp(), katalog=kat_)
                try:   # AKKU_HALTEN_ANZEIGE_V1: ein Fehler hier kostet nur das Feld (die Seite zeichnet dann wie V9)
                    ah_ = akku_halten_feld(ak, att, P)   # AKKU_HALTEN_WEIT_V1 (V11): die ganze geplante Haltezeit
                except Exception as e_:   # noqa: BLE001
                    ah_ = None
                    print('FEHLER akku_halten: %s: %s' % (type(e_).__name__, e_), file=sys.stderr)
                pa_schreiben(plan_anzeige(P, Pl_, jetzt, al_, as_, os.path.basename(neu), ah_, *pa_geplant_ein(al_), sicher=basis_plan_sicher.lesen(os.path.dirname(neu))))
            else:
                pa_schreiben({'schnittstelle': 1, 'fassung': PA_FASSUNG, 'zeitstrahl': VERSION, 'ok': False,
                              'geschrieben': jetzt.astimezone().isoformat(timespec='seconds'), 'grund': ('Zeitstrahl: %s' % att.get('fehler'))[:200]})
        except Exception as e:   # noqa: BLE001
            print('FEHLER plan_anzeige: %s: %s' % (type(e).__name__, e), file=sys.stderr)
        try:
            ha('/api/states/' + EID, {'state': st, 'attributes': att})
            if '--cron' not in sys.argv:
                print('GESCHRIEBEN', EID, st)
        except Exception as e:
            print('FEHLER beim Schreiben: %s' % e, file=sys.stderr)
            return 1
    else:
        print('TROCKENLAUF -- nichts geschrieben')
    return 0 if st == 'OK' else 1


def selftest():
    import tempfile
    ok = fehl = 0

    def chk(n, c, i=''):
        nonlocal ok, fehl
        ok += bool(c); fehl += not c
        print('  %s %s %s' % ('ok  ' if c else 'FEHL', n, str(i)[:140]))
    TZ = dt.timezone(dt.timedelta(hours=2))
    jetzt = dt.datetime(2026, 10, 6, 20, 52, tzinfo=TZ)
    b = int(jetzt.timestamp()) // SCHRITT * SCHRITT; a = b - VOR_H * 3600
    iso = lambda t: dt.datetime.fromtimestamp(t, TZ).isoformat(timespec='minutes')
    # ---- Plan: zwei Viertel vor b (k0 = 2), alle Reihen steigend ----
    n = 192; K0 = 2; q0 = b - K0 * 900
    P = {'stand': iso(q0 + 360), 'zeiten': [iso(q0 + 900 * i) for i in range(n)], 'preis_ct': [float(i) for i in range(n)],
         'preis_quelle': ['heute'] * 99 + ['spaeter'] + ['wiederholt'] * (n - 100),
         'reihen': {'pv': [0.05 * i for i in range(n)], 'haushalt': [0.2 + 0.01 * i for i in range(n)], 'erwartet': [0.05] * n, 'wp_el': [0.0] * n,
                    'auto': [0.0] * n, 'netz': [0.0] * n, 'soc': [8.57 + 0.1 * i for i in range(n)], 'floor_eff': [1.0] * n,
                    'puffer': [100.0 + i for i in range(n)], 'wp_an': [0] * 10 + [1] * 8 + [0] * (n - 18), 'solar': [0.0] * n, 'holz': [0.0] * n},
         'grund_wp': ['Peak: wartet auf die Mittagsspitze ab 11:00 (Lauf ~90 min, spaetestens 12:00)'] * 5 + [''] * (n - 5),
         'attr': {'entlade_faktor': 0.871, 'decke_kwh': 161.0, 'deckel_kwh': 12.0, 'wp_start_um': 'x', 'status': 'OK', 'z4b_viertel_status': 'OK',
                  'z4b_viertel': [{'t': iso(q0 + 900 * k), 'grenze_w': g, 'drossel_w': None} for k, g in enumerate((None, 300.0, 0.0, None))]}}
    att = bauen(P, jetzt)
    Pl0, kap0 = plan_mit_waerme(P, 19.68, None)
    chk('Plan-Reihen: PV 0,05 x 2 x 4 = 0,4 kW, Puffer 102, Preis 2 ct', abs(Pl0['pv'][2] - 0.4) < 1e-9 and Pl0['puf'][2] == 102.0 and Pl0['ct'][2] == 2.0, (Pl0['pv'][2], Pl0['puf'][2], Pl0['ct'][2]))
    chk('Plan-Akku % = soc / (nutzbar x Faktor): 8,77 / 17,14 -> 51 %', round(Pl0['soc'][2]) == 51 and round(kap0, 2) == 17.14, Pl0['soc'][2])
    chk('ohne Groesse des Hausakkus: keine Akku-Kurve, keine Untergrenze, wirft nicht', set(plan_mit_waerme(P, None, None)[0]['soc'] + plan_mit_waerme(P, None, None)[0]['res']) == {None})
    chk('Plan Haus = (haushalt - erwartet) x 4 = (0,22 - 0,05) x 4 = 0,68; Geraete 0,2', abs(Pl0['haus'][2] - 0.68) < 1e-9 and abs(Pl0['ger'][2] - 0.2) < 1e-9, Pl0['haus'][2])
    chk('WP-Lauf im Plan: Viertel 10..17', Pl0['wp_an'][9:19] == [0] + [1] * 8 + [0], Pl0['wp_an'][:20])
    chk('echte Preise 100 (heute und spaeter)', Pl0['ctq'] == [1] * 100 + [0] * (n - 100), sum(Pl0['ctq']))
    chk('Protokoll-Fenster: Messstrecke und das laufende Viertel b', ak_fenster(b) == (a, b + 900))
    chk('Plan-Grenze nur wo grenze_w gesetzt: 300 W und 0 W', att['grenze'] == [[q0 + 900, 300], [q0 + 1800, 0]], att['grenze'])
    Pg = json.loads(json.dumps(P)); Pg['attr']['z4b_viertel_status'] = 'FEHLER: x'; Ps = json.loads(json.dumps(P)); Ps['attr']['status'] = 'AUSFALL: y'
    chk('Plan-Grenze nicht, wenn der Manager sie nicht naehme (z4b_viertel_status / status nicht OK)', bauen(Pg, jetzt)['grenze'] == [] and bauen(Ps, jetzt)['grenze'] == [])
    h0 = q0 // 3600 * 3600
    wpl = {'zeiten': [iso(h0 + 3600 * h) for h in range(48)]}
    z_ = lambda P_, k, w=None: ''.join(str(x) for x in plan_mit_waerme(P_, 19.68, w)[0][k][K0:])   # Band der Seite ab jetzt (k0 = 2)
    # ---- V4 Solar: Kollektor brutto (Waermeplan, Stunde) gegen den Puffer-Zufluss netto (Plan, Viertel) ----
    # Viertel i: 20:15 + 15 min x i (k0 = 2 -> Stelle i - 2); Stunde hh ab 20:00: 1 ab i 3, 2 ab i 7, 3 ab i 11, 4 ab i 15, 5 ab i 19
    P4 = json.loads(json.dumps(P)); P4['reihen']['solar'] = [0.3 if (15 <= i <= 18 or i == 20) else 0.0 for i in range(n)]
    br = [0.0, 0.2, 0.24, 2.0, 2.0] + [0.0] * 43   # 0,2 kWh/h = 0,05 je Viertel: nicht darueber; 0,24 -> 0,06
    chk('V4 Solar brutto: liefert ab Stunde 2 (0,24 kWh), Stunde 1 (0,2) noch nicht, netto ohne brutto zaehlt mit', z_(P4, 'sol', dict(wpl, solar_brutto_kwh=br))[:20] == '00000111111111111010', z_(P4, 'sol', dict(wpl, solar_brutto_kwh=br))[:20])
    chk('V4 Waermeplan ohne solar_brutto_kwh, mit leerer Liste oder gar keiner: netto', {z_(P4, 'sol', w_)[:20] for w_ in (wpl, None, dict(wpl, solar_brutto_kwh=[]))} == {'00000000000001111010'})
    chk('V4 Stunden 3 und 4 ohne Zahl (None, Text): diese 8 Viertel netto, der Rest brutto', z_(P4, 'sol', dict(wpl, solar_brutto_kwh=br[:3] + [None, 'x'] + br[5:]))[:20] == '00000111100001111010')
    # ---- V7 ZS_ABBRAND_V1: laufender Abbrand laut Waermeplan (Stunde ab 20:00; Plan-Viertel 20:15 + 15 min x i, k0 = 2 -> Stelle 0 = 20:45) ----
    ab_ = lambda P_, w_: z_(P_, 'holz', dict(wpl, abbrand_kwh=w_))
    a17 = ab_(P4, [12.7, 12.7, 6.35] + [0.0] * 45)
    chk('V7 laufender Abbrand: Stunde 20 (20:45) und 21 ganz, Stunde 22 halb (22:00, 22:15), danach aus', a17 == '1' * 7 + '0' * (n - K0 - 7), a17[:12])
    P8 = json.loads(json.dumps(P4)); P8['reihen']['holz'] = [2.0 if 30 <= i < 34 else 0.0 for i in range(n)]
    a18 = ab_(P8, [12.7, 12.7, 6.35] + [0.0] * 45)
    chk('V7 laufend und geplant zusammen: der Abbrand vorn, die Ladung an Stelle 28..31', a18[:9] == '111111100' and a18[28:32] == '1111' and a18.count('1') == 7 + 4, a18[:34])
    a19 = z_(P8, 'holz', wpl)
    chk('V7 ohne abbrand_kwh (oder ohne Waermeplan): nur die geplante Ladung', a19[28:32] == '1111' and a19.count('1') == 4 and z_(P8, 'holz') == a19, a19[:34])
    chk('V7 Stunden ohne Zahl (None, Text) brennen nicht, wirft nicht; 3,175 = ein Viertel', ab_(P4, [12.7, None, 'x', 3.175] + [0.0] * 44)[:14] == '1' + '0000' + '0000' + '1000' + '0')
    chk('V7 Abbrand ueberall 0 -> nichts', set(ab_(P4, [0.0] * 48)) == {'0'})
    chk('V7 Anteil gegen die groesste Stunde (8 kWh, nicht 12,7): Stunde 22 mit 6 kWh = 3 Viertel', ab_(P4, [8.0, 8.0, 6.0] + [0.0] * 45)[:9] == '111111110')
    chk('V7 Rest unter 0,05 kWh in einer Stunde zaehlt nicht', set(ab_(P4, [12.7, 12.7, 0.03] + [0.0] * 45)[5:]) == {'0'})
    chk('V7 brennt_laut_plan: ohne Funktion oder ohne Hoechstwert nie', not brennt_laut_plan(None, 12.7, P4['zeiten'][3]) and not brennt_laut_plan(lambda z: 12.7, None, P4['zeiten'][3]))
    # ---- Plan zu alt / kaputt ----
    Pa = json.loads(json.dumps(P)); Pa['zeiten'] = [iso(b - 3 * 3600 + 900 * i) for i in range(n)]
    aa = bauen(Pa, jetzt)
    chk('Plan 3 h alt -> plan_alt_min 180, keine Grenze; Plan 1 h alt -> normal', aa['plan_alt_min'] == 180 and aa['grenze'] == [] and att['plan_alt_min'] is None, aa['plan_alt_min'])
    try:
        bauen({'zeiten': []}, jetzt); chk('kaputter Plan wirft (der --apply-Lauf meldet FEHLER)', False)
    except Exception as e:
        chk('kaputter Plan wirft (der --apply-Lauf meldet FEHLER)', True, type(e).__name__)
    # ---- Akku-Protokoll (byd_manager log.csv): Texte wie im byd_manager gebaut ----
    KOPF = ['ts', 'betrieb', 'modus_plan', 'wuerde', 'geschrieben', 'begruendung', 'drossel_w', 'revert_min', 'auto_laedt', 'auto_w',
            'byd_entlaedt_w_bei_ladung', 'sperre_art', 'interlock', 'soc', 'floor', 'deckel', 'pool_kwh', 'verfuegbar', 'batcontrol_modus',
            'batcontrol_blocked', 'abweichung', 'plan_alter_min', 'fehler']
    W_V = 'TOU DISCHARGE_MAX Power=%d (%s) bis %s (Revert %d min)'
    G_ = lambda *f: 'TOU: ' + ' + '.join('%s P=%d %s-%s' % x for x in f)
    faelle = [   # Viertel, betrieb, wuerde, geschrieben, (code, entlade, drossel)
        (0, 'scharf', W_V % (0, 'Verteiler', '20:52', 20), G_(('DISCHARGE_MAX', 0, '20:32', '20:52')), ('P', 0, None)),
        (1, 'scharf', 'TOU DISCHARGE_MAX Power=0 (Auto-Sperre F1) + CHARGE_MAX 600 W', G_(('DISCHARGE_MAX', 0, '20:47', '21:07'), ('CHARGE_MAX', 600, '20:47', '21:07')), ('K', 0, 600)),
        (2, 'scharf', 'Fenster loeschen / frei (Discharge Allowed)', 'TOU geleert (Normalbetrieb/frei)', ('-', None, None)),
        (3, 'schatten', W_V % (0, 'Verteiler', '21:37', 20), '-', ('?', None, None)),
        (4, 'scharf', W_V % (0, 'Verteiler', '21:52', 20), 'FEHLER: POST HTTP 500 - Skip (Revert heilt)', ('?', None, None)),
        (5, 'scharf', 'TOU DISCHARGE_MAX Power=0 bis 22:22 (Revert 20 min)', G_(('DISCHARGE_MAX', 0, '22:02', '22:22')), ('H', 0, None)),
        (6, 'scharf', 'TOU CHARGE_MAX 800 W bis 22:37 (Revert 20 min)', G_(('CHARGE_MAX', 800, '22:17', '22:37')), ('-', None, 800)),
        (7, 'scharf', W_V % (300, 'Verteiler', '22:52', 20), G_(('DISCHARGE_MAX', 300, '22:32', '22:52')), ('P', 300, None)),
        (8, 'scharf', W_V % (1500, 'Auto-Deckel', '23:07', 20), G_(('DISCHARGE_MAX', 1500, '22:47', '23:07')), ('K', 1500, None)),
        (9, 'scharf-blockiert-interlock', 'TOU DISCHARGE_MAX Power=0 bis 23:22 (Revert 20 min)', '-', ('?', None, None)),
        (10, 'scharf', W_V % (0, 'Verteiler', '23:37', 20), 'WARNUNG: Nachlese weicht ab nach 3 Versuchen (0 vs 1) SOLL DISCHARGE_MAX/0 IST LEER - beobachten', ('?', None, None)),
        (11, 'schatten', W_V % (0, 'Verteiler', '23:52', 20), G_(('DISCHARGE_MAX', 0, '23:32', '23:52')), ('?', None, None))]
    chk('ak_zeile: alle Faelle', all(ak_zeile(bt, w, g) == r for _, bt, w, g, r in faelle), [(k, ak_zeile(bt, w, g)) for k, bt, w, g, r in faelle if ak_zeile(bt, w, g) != r])
    with tempfile.TemporaryDirectory() as td:
        pf = os.path.join(td, 'log.csv')
        with open(pf, 'w', newline='') as f:
            w = csv.writer(f); w.writerow(KOPF)
            w.writerow([dt.datetime.fromtimestamp(a - 900 + 120, TZ).isoformat(), 'scharf', 'x', W_V % (0, 'Verteiler', 'x', 20), G_(('DISCHARGE_MAX', 0, 'x', 'y'))] + [''] * 18)   # vor a
            for k, bt, wu, g, r in faelle:
                t = a + 900 * (10 + k) + 125
                w.writerow([dt.datetime.fromtimestamp(t, TZ).isoformat(timespec='microseconds'), bt, 'Discharge Allowed', wu, g,
                            'Grund mit Komma, "Zitat" und ; Semikolon', '', 20, 0, 0, 0, '', 'frei - batcontrol tot/gestoppt', 55.0, 30, 70, 5.1, 1, '-', '-', 'nein', 3, ''])
            w.writerow([dt.datetime.fromtimestamp(a + 900 * 30 + 125, TZ).isoformat(), 'scharf', 'x', W_V % (0, 'Verteiler', 'x', 20), G_(('DISCHARGE_MAX', 0, 'x', 'y'))] + [''] * 18)
            w.writerow([dt.datetime.fromtimestamp(a + 900 * 30 + 600, TZ).isoformat(), 'scharf', 'x', 'frei', 'TOU geleert (Normalbetrieb/frei)'] + [''] * 18)   # spaeter, selbes Viertel
            w.writerow([dt.datetime.fromtimestamp(a + 900 * 40 + 125, TZ).isoformat(), 'scharf', 'x', W_V % (0, 'Verteiler', 'x', 20), G_(('DISCHARGE_MAX', 0, 'x', 'y'))] + [''] * 18)
            w.writerow([dt.datetime.fromtimestamp(a + 900 * 40 + 540, TZ).isoformat(), 'schatten', 'x', W_V % (0, 'Verteiler', 'x', 20), '-'] + [''] * 18)   # Schatten danach
            w.writerow([dt.datetime.fromtimestamp(a + 900 * 41 + 125, TZ).isoformat(), 'scharf', 'x', W_V % (0, 'Verteiler', 'x', 20), G_(('DISCHARGE_MAX', 0, 'x', 'y'))] + [''] * 18)
            w.writerow([dt.datetime.fromtimestamp(a + 900 * 41 + 420, TZ).isoformat(), 'scharf', 'x', W_V % (0, 'Verteiler', 'x', 20), 'FEHLER: Gen24-Login fehlgeschlagen - Skip (Revert heilt)'] + [''] * 18)
            w.writerow([dt.datetime.fromtimestamp(a + 900 * 50 + 125, dt.timezone.utc).isoformat(), 'scharf', 'x', W_V % (1200, 'Auto-Deckel', 'x', 20), G_(('DISCHARGE_MAX', 1200, 'x', 'y'))] + [''] * 18)   # UTC-Versatz
            w.writerow([dt.datetime.fromtimestamp(a + 900 * 60 + 125, TZ).isoformat(), 'scharf'])   # kurze Zeile
            w.writerow([dt.datetime.fromtimestamp(b + 125, TZ).isoformat(), 'scharf', 'x', W_V % (0, 'Verteiler', 'x', 20), G_(('DISCHARGE_MAX', 0, 'x', 'y'))] + [''] * 18)   # ab b
        c, e, d, st = akku_protokoll(pf, a, b)
        soll = ''.join(r[0] for *_, r in faelle)
        chk('Protokoll: Viertel 10..21 wie ak_zeile, davor/danach ?, ab b nicht', ''.join(c[10:22]) == soll and c[:10] == ['?'] * 10 and c[22:30] == ['?'] * 8
            and len(c) == 96 and st == 'OK: %d Laeufe' % (len(faelle) + 7), (''.join(c), st))
        chk('Protokoll: ein spaeterer Lauf ohne Wirkung (Schatten, FEHLER) loescht das Fenster im selben Viertel nicht', c[40] == 'P' and c[41] == 'P', (c[40], c[41]))
        chk('Protokoll: Zeitstempel mit UTC-Versatz landet im richtigen Viertel; kurze Zeile faellt still raus', c[50] == 'K' and e[50] == 1200 and c[60] == '?', (c[49:52], c[60]))
        c3, e3, _, _ = akku_protokoll(pf, *ak_fenster(b))
        chk('Protokoll mit dem laufenden Viertel b (P, 0 W): 97 Viertel', len(c3) == 97 and (c3[96], e3[96]) == ('P', 0), c3[90:])
        chk('Protokoll: Leistungen Entladen/Drossel je Viertel', e[10] == 0 and e[17] == 300 and e[18] == 1500 and d[11] == 600 and d[16] == 800 and e[12] is None, (e[10:21], d[10:21]))
        chk('Protokoll: zwei Laeufe im selben Viertel -> der spaetere (frei)', c[30] == '-', c[30])
        gr_ = os.path.getsize(pf)
        c2, _, _, st2 = akku_protokoll(pf, a, b, tail=gr_ - 1500)   # schneidet mitten in eine Zeile
        chk('Protokoll-Ende: angeschnittene Zeile faellt raus, der Rest wie oben', ''.join(c2[10:22]).endswith(soll[-4:]) and c2[30] == '-' and ''.join(c2[10:13]) == '???'
            and st2.startswith('OK'), (''.join(c2[10:22]), st2))
        chk('Protokoll fehlt -> alles ?, Status FEHLT', akku_protokoll(os.path.join(td, 'nix.csv'), a, b)[3].startswith('FEHLT') and set(akku_protokoll(os.path.join(td, 'nix.csv'), a, b)[0]) == {'?'})
        with open(os.path.join(td, 'k.csv'), 'w') as f:
            f.write('ts,betrieb,modus\n2026-10-06T20:02:00+02:00,scharf,x\n')
        chk('Protokoll mit fremdem Kopf -> FEHLER, alles ?', akku_protokoll(os.path.join(td, 'k.csv'), a, b)[3].startswith('FEHLER'))
        with open(os.path.join(td, 'g.csv'), 'w', newline='') as f:
            w = csv.writer(f); w.writerow(KOPF); w.writerow([iso(a + 900 * 5 + 125), 'scharf', 'x', 'y', G_(('DISCHARGE_MAX', 0, 'x', 'y'))] + [''] * 18)
            w.writerow([iso(a + 900 * 6 + 125), 'scharf', 'x', 'y' * 140000, 'TOU geleert (Normalbetrieb/frei)'] + [''] * 18)   # Feld ueber der csv-Grenze
        cg = akku_protokoll(os.path.join(td, 'g.csv'), a, b)
        chk('Protokoll mit kaputter Zeile (csv.Error) -> FEHLER, alles ? (nie halb)', cg[3].startswith('FEHLER: Error') and set(cg[0]) == {'?'}, cg[3][:60])
        chk('Sensor: ak_status aus dem Protokoll, ohne eines FEHLT', bauen(P, jetzt, (c, e, d, st))['ak_status'] == st and att['ak_status'].startswith('FEHLT'))
    # ---- Planwahl ----
    dat = [('/v/plan_20261025_0215.json', 1000.0), ('/v/plan_20261025_0200.json', 2000.0), ('/v/plan_20261024_0100.json', 500.0)]
    chk('Planwahl: der neueste nach mtime (nicht Name); leer -> None', neuester_plan(dat) == '/v/plan_20261025_0200.json' and neuester_plan([]) is None)
    # ---- V9 PLAN_ANZEIGE_V1 ----
    Pz = {'stand': '2026-10-06T20:51+02:00', 'zeiten': [iso(b - 900 + i * 900) for i in range(8)],
          'reihen': {k: [0.25 * i for i in range(8)] for k in ('pv', 'haushalt', 'netz', 'wp_el', 'solar', 'holz', 'floor_eff', 'puffer', 'soc', 'wp_an')},
          'preis_ct': [30.0 + i for i in range(8)], 'preis_quelle': ['heute'] * 8, 'grund_wp': [''] * 8, 'attr': {'entlade_faktor': 1.0}}
    Plz, _kz = plan_mit_waerme(Pz, 10.0, None)
    pa = plan_anzeige(Pz, Plz, jetzt, [], None, 'plan_x.json')
    r_ = {r['name']: r for r in pa.get('reihen', [])}
    chk('PLAN_ANZEIGE: ok, Schnittstelle 1, um = Plan-Stand, die Reihen der Seite', pa['ok'] is True and pa['schnittstelle'] == 1 and pa['um'] == Pz['stand']
        and set(r_) >= {'pv', 'haus', 'wp', 'netz', 'akku', 'puffer', 'preis', 'wp_laeuft'}, sorted(r_))
    Pzw = dict(Pz, reihen=dict(Pz['reihen'], ww_c=[48.0 + 0.5 * i for i in range(8)])); Plw, _ = plan_mit_waerme(Pzw, 10.0, None)
    rw_ = {r['name']: r for r in plan_anzeige(Pzw, Plw, jetzt, [], None, 'plan_x.json').get('reihen', [])}
    chk('V15 WW_SPUR_V1: Reihe warmwasser in Grad C aus ww_c des Verteilers, ohne ww_c keine', 'warmwasser' not in r_ and rw_.get('warmwasser', {}).get('einheit') == '\u00b0C'
        and rw_['warmwasser']['punkte'][0][1] == 48.5, sorted(rw_))
    chk('PLAN_ANZEIGE: ab dem laufenden Viertel (der Plan beginnt ein Viertel frueher), Punkt = [epoch s, dieselbe Zahl wie plan_reihen]',
        r_['pv']['punkte'][0] == [b, round(Plz['pv'][1], 3)] and len(r_['pv']['punkte']) == 7 and r_['preis']['punkte'][0][1] == 31.0
        and r_['akku']['punkte'][0][1] == round(Plz['soc'][1], 3) and r_['pv']['einheit'] == 'kW' and r_['preis']['art'] == 'stufe', r_['pv']['punkte'][:2])
    chk('PLAN_ANZEIGE: Plan aelter als 2 h -> ok false mit Grund, keine Reihen', plan_anzeige(dict(Pz, zeiten=[iso(b - 3 * 3600 + i * 900) for i in range(8)]), Plz, jetzt, [], None)['ok'] is False)
    with tempfile.TemporaryDirectory() as td:
        def kanal_(sw_, **k_):
            os.makedirs(os.path.join(td, 'tr', sw_), exist_ok=True)
            with open(os.path.join(td, 'tr', sw_, 'kanal.json'), 'w') as f_:
                json.dump(dict({'betrieb': 'scharf', 'status': 'OK: Absicht gestellt', 'stand': iso(b)}, **k_), f_)
        kanal_('hausakku')
        kanal_('d2', status='RUECKFALL: Absicht alt (40 min) -- eigene Rechnung')
        kanal_('ladeziel', betrieb='schatten')
        os.makedirs(os.path.join(td, 'te'))
        with open(os.path.join(td, 'te', '20261122_101500_d2_bericht.json'), 'w') as f_:
            json.dump({'ergebnis': 'bestanden', 'geprueft_am': '2026-11-22T10:15:00+01:00'}, f_)
        with open(os.path.join(td, 'te', '20261120_101500_d2_bericht.json'), 'w') as f_:
            json.dump({'ergebnis': 'BEFUND WIRKUNG FEHLT', 'geprueft_am': '2026-11-20T10:15:00+01:00'}, f_)
        AB = {'status': 'OK', 'stand': iso(b), 'stellwege': {
            'hausakku': {'status': 'OK', 'zeilen': [{'ab': iso(b - 900), 'bis': iso(b), 'wort': 'frei', 'grund': {}},
                                                   {'ab': iso(b), 'bis': iso(b + 900), 'wort': 'nicht_laden', 'zusatz': {'laden_max_w': 0}, 'grund': {'laden': 'Deckel', 'entladen': None}}]},
            'ladeziel': {'status': 'OK', 'zeilen': [{'ab': iso(b - 1800), 'bis': None, 'wort': 'frei', 'zusatz': {'ladeziel_pct': 70}, 'grund': 'Deckel'}]},
            'd2': {'status': 'OK', 'zeilen': [{'ab': iso(b + 1800), 'bis': iso(b + 2700), 'wort': 'halten', 'grund': 'PV morgen'}]},
            'sg_ready': {'status': 'OK', 'zeilen': []}}}
        al, asz = pa_absicht(b + 60, AB, {'stellwege': {'hausakku': {'text': 'Hausakku: Fenster'}}}, os.path.join(td, 'tr'), os.path.join(td, 'te'))
        a_ = {x['stellweg']: x for x in al}
        chk('PLAN_ANZEIGE Absicht: die Zeile von jetzt, Wort ohne Unterstrich mit Zusatz, Grund aus dem dict, scharf = Kanal frisch/scharf/OK', asz is None
            and a_['hausakku']['wort'] == 'nicht laden \u00b7 Laden max. 0 W' and a_['hausakku']['grund'] == 'Deckel' and a_['hausakku']['scharf'] is True
            and a_['hausakku']['anzeige'] == 'Hausakku: Fenster' and a_['hausakku']['ab'] == iso(b), a_['hausakku'])
        al0_, _x = pa_absicht(b, AB, None, os.path.join(td, 'tr'), os.path.join(td, 'te'))
        chk('PLAN_ANZEIGE Absicht: genau am Viertelanfang die Zeile dieses Viertels (nicht die davor, nicht keine)',
            {x_['stellweg']: x_ for x_ in al0_}['hausakku']['ab'] == iso(b), al0_[:1])
        chk('PLAN_ANZEIGE Absicht: Kanal im Rueckfall -> nicht scharf mit Grund; keine Zeile jetzt -> die naechste; Test = juengster Bericht',
            a_['d2']['scharf'] is False and a_['d2']['grund'].startswith('R\u00fcckfall: Absicht alt') and a_['d2']['ab'] == iso(b + 1800)
            and a_['d2']['test'] == 'bestanden 22.11.', a_['d2'])
        chk('PLAN_ANZEIGE Absicht: bis offen gilt weiter (Ladeziel mit Prozent); Kanal Schatten -> nicht scharf', a_['ladeziel']['wort'] == 'frei \u00b7 bis 70 %'
            and a_['ladeziel']['scharf'] is False and a_['ladeziel']['grund'].startswith('Schatten'), a_['ladeziel'])
        chk('PLAN_ANZEIGE Absicht: ohne Treiber nicht scharf mit Satz, ohne Zeilen leer, ohne Bericht Test keiner', a_['sg_ready']['scharf'] is False and a_['sg_ready']['wort'] == ''
            and a_['sg_ready']['test'] == 'keiner' and a_['sg_ready']['grund'].startswith('kein Treiber'), a_['sg_ready'])
        kanal_('hausakku', stand=iso(b - 3600))
        _h0, _o0, _d1 = basis_anlage.hat_platz, basis_anlage.ohne_vorlage, basis_anlage.dinge   # DASHBOARD_SCHEMA_V1 (V17)
        try:
            ABw = {'status': 'OK', 'stand': iso(b), 'stellwege': dict(AB['stellwege'], heizkurve={'status': 'OK', 'zeilen': []}, sg_ready={'status': 'OK', 'zeilen': []})}
            wege_ = lambda: {x_['stellweg']: x_ for x_ in pa_absicht(b + 60, ABw, None, os.path.join(td, 'tr2'), os.path.join(td, 'te'))[0]}
            basis_anlage.ohne_vorlage = lambda: []
            basis_anlage.hat_platz = lambda p_: True
            v17a = wege_()
            basis_anlage.ohne_vorlage = lambda: ['haus.ac_bus_w']
            v17b = wege_()
            basis_anlage.hat_platz = lambda p_: p_ != 'waermepumpe'
            v17c = wege_(); kanal_('heizkurve'); v17d = {x_['stellweg'] for x_ in pa_absicht(b + 60, ABw, None, os.path.join(td, 'tr'), os.path.join(td, 'te'))[0]}
            ABl = dict(ABw, stellwege={'heizkurve': {'status': 'OK', 'zeilen': []}})
            v17f = pa_absicht(b + 60, ABl, None, os.path.join(td, 'tr2'), os.path.join(td, 'te'))
            basis_anlage.ohne_vorlage = lambda: []
            v17g = pa_absicht(b + 60, dict(ABl, stellwege={}), None, os.path.join(td, 'tr2'), os.path.join(td, 'te'))
            basis_anlage.dinge = lambda *a_: [{'id': 'xx', 'name': 'Ding', 'geraet': {'name': 'Fall-Name'}}, {'id': 'zz', 'name': 'Nur Ding'}]
            v17h = [x_['anzeige'] for x_ in pa_absicht(b + 60, dict(ABl, stellwege={k_: {'status': 'OK', 'zeilen': []} for k_ in ('ding_xx', 'ding_yy', 'ding_zz')}), None,
                                                       os.path.join(td, 'tr2'), os.path.join(td, 'te'))[0]]
            def wirft_(*_a): raise ValueError('Standort kaputt')
            basis_anlage.hat_platz = basis_anlage.ohne_vorlage = wirft_
            v17e = wege_()
        finally:
            basis_anlage.hat_platz, basis_anlage.ohne_vorlage, basis_anlage.dinge = _h0, _o0, _d1
        chk('V17 Absicht: ohne Treiber am Referenzstandort der Satz wie bisher, an einem fremden Haus "nicht eingerichtet"',
            all('kein Treiber liest diese Vorgabe (bisheriger Weg)' in x_['grund'] for x_ in v17a.values()) and set(v17b) == set(v17a) == set(ABw['stellwege'])
            and all(x_['grund'].startswith(PA_NICHT_EINGERICHTET) and x_['scharf'] is False for x_ in v17b.values()), v17b)
        chk('V17 Absicht: ohne Waermepumpe stehen Heizkurve und SG-Ready nicht da, ausser jemand hat den Stellweg eingerichtet',
            set(v17c) == set(ABw['stellwege']) - {'heizkurve', 'sg_ready'} and 'heizkurve' in v17d and 'sg_ready' not in v17d, (sorted(v17c), sorted(v17d)))
        chk('V17 Absicht: bleibt an einem fremden Haus nichts uebrig, steht ein Satz da; am Referenzstandort wie bisher nichts', v17f == ([], PA_NICHTS_DA) and v17g == ([], None), (v17f, v17g))
        chk('V17 Absicht: ein Geraet heisst wie in der Einrichtung, ein unbekanntes behaelt seine Kennung', v17h == ['Fall-Name', 'ding_yy', 'Nur Ding'], v17h)
        chk('V17 Absicht: Standort nicht lesbar -> nichts faellt weg, Satz wie bisher', set(v17e) == set(ABw['stellwege']) and v17e == v17a)
        chk('PLAN_ANZEIGE Absicht: Kanal aelter als 45 min -> nicht scharf', pa_absicht(b + 60, AB, None, os.path.join(td, 'tr'))[0][1]['scharf'] is False)
        # STELLER_ANZEIGE_V1 (V13): stellt die App (~/platte/steller.json), gilt ihr Kanal statt des stehenden auf dem Rechner
        t13 = b + 60
        k13 = {'status': 'OK: aus der Absicht', 'stand': iso(b), 'betrieb': 'scharf'}

        def st13(app, orte=None, stand=None, fassung='STELLER_DATEI_V1'):
            pf13 = os.path.join(td, 'steller.json')
            with open(pf13, 'w') as f_:
                json.dump({'fassung': fassung, 'stand': iso(b) if stand is None else stand, 'orte': orte or {k_: 'app' for k_ in app}, 'app_status': 'OK', 'app': app}, f_)
            return pa_steller(t13, pf13)
        tr13 = os.path.join(td, 'tr')
        s13 = st13({'hausakku': {'scharf': True, 'gesperrt': False, 'grund': None, 'kanal': k13}})
        chk('STELLER_ANZEIGE: Hausakku in der App scharf, Kanal der App frisch und OK -> scharf, obwohl der Kanal auf dem Rechner 60 min alt ist',
            pa_kanal('hausakku', t13, tr13, s13) == ('scharf', None) and pa_kanal('hausakku', t13, tr13)[0] == 'Kanal alt'
            and {x_['stellweg']: x_ for x_ in pa_absicht(t13, AB, None, tr13, None, s13)[0]}['hausakku']['scharf'] is True, s13)
        chk('STELLER_ANZEIGE: nur der genannte Stellweg -- d2 und Ladeziel weiter aus dem eigenen Ordner',
            pa_kanal('d2', t13, tr13, s13)[0] == 'Rueckfall' and pa_kanal('ladeziel', t13, tr13, s13)[0] == 'Schatten')
        s13 = st13({'hausakku': {'scharf': False, 'gesperrt': False, 'grund': 'Rechner: Takt der Gruppe', 'kanal': k13}})
        chk('STELLER_ANZEIGE: App eingerichtet, stellt nicht -> Schatten mit ihrem Grund (nie scharf trotz Kanal OK)',
            pa_kanal('hausakku', t13, tr13, s13) == ('Schatten', 'in der App eingerichtet, stellt aber nicht: Rechner: Takt der Gruppe'))
        s13 = st13({'hausakku': {'scharf': False, 'gesperrt': True, 'grund': 'Not-Aus seit 09:40', 'kanal': k13}})
        chk('STELLER_ANZEIGE: App angehalten -> Rueckfall mit Grund', pa_kanal('hausakku', t13, tr13, s13) == ('Rueckfall', 'in der App angehalten (Not-Aus seit 09:40)'))
        s13 = st13({'hausakku': {'scharf': True, 'gesperrt': False, 'grund': None, 'kanal': dict(k13, stand=iso(b - 3600))}})
        chk('STELLER_ANZEIGE: Kanal der App 61 min alt -> Kanal alt', pa_kanal('hausakku', t13, tr13, s13)[0] == 'Kanal alt')
        s13 = st13({'hausakku': {'scharf': True, 'gesperrt': False, 'grund': None, 'kanal': dict(k13, status='RUECKFALL: Geraet offline -- Normalzustand')}})
        chk('STELLER_ANZEIGE: Kanal der App im Rueckfall -> Rueckfall mit Grund', pa_kanal('hausakku', t13, tr13, s13)[0] == 'Rueckfall' and 'offline' in pa_kanal('hausakku', t13, tr13, s13)[1])
        s13 = [pa_kanal('hausakku', t13, tr13, st13({'hausakku': {'scharf': True, 'gesperrt': False, 'grund': None, 'kanal': dict(k13, status=x_)}})) for x_ in (
            'PAUSE: die Steuerung war 13 min aus, in der Zeit wurde das Geraet umgestellt; evcc steht auf Reserve 0 W', 'FEHLER: x_y')]
        chk('KANAL_KLAR_V1: eine Pause steht im Klartext, Unbekanntes wie bisher', s13 == [('Kanal', 'Umgestellt, w\u00e4hrend die Steuerung aus war'), ('Kanal', 'Treiber meldet: FEHLER: x_y')], s13)
        s13 = st13({'hausakku': {'scharf': True, 'gesperrt': False, 'grund': None, 'kanal': None}})
        chk('STELLER_ANZEIGE: App scharf ohne Kanal -> Schatten; Kanal ohne Stand -> nicht lesbar', pa_kanal('hausakku', t13, tr13, s13)[0] == 'Schatten'
            and pa_kanal('hausakku', t13, tr13, {'hausakku': {'scharf': True, 'kanal': {'status': 'OK'}}})[0] == 'Kanal nicht lesbar')
        s13 = st13({'hausakku': {'scharf': 'true', 'gesperrt': False, 'grund': None, 'kanal': k13}})
        chk('STELLER_ANZEIGE: scharf als Text -> nicht scharf', pa_kanal('hausakku', t13, tr13, s13)[0] == 'Schatten')
        ok13 = {'hausakku': {'scharf': True, 'gesperrt': False, 'grund': None, 'kanal': k13}}
        chk('STELLER_ANZEIGE Gegenproben: Datei 21 min alt, 6 min in der Zukunft, fremde Fassung, Ort rechner, kaputt, fehlt -> {} (eigener Kanal wie V12)',
            st13(ok13, stand=iso(b + 60 - 21 * 60)) == {} and st13(ok13, stand=iso(b + 60 + 360)) == {} and st13(ok13, fassung='X') == {}
            and st13(ok13, orte={'hausakku': 'rechner'}) == {} and st13(ok13, stand='gestern') == {} and pa_steller(t13, os.path.join(td, 'nix.json')) == {}
            and st13(ok13, stand=iso(b + 60 - 19 * 60)) == ok13)
        g13 = globals()
        g13['STELLER_ANZEIGE'] = False
        try:
            chk('STELLER_ANZEIGE: Schalter aus -> {} (= V12)', st13(ok13) == {})
        finally:
            g13['STELLER_ANZEIGE'] = True
        chk('STELLER_ANZEIGE: mit gestelltem Treiber-Ordner liest pa_absicht die Datei des Rechners nie (Selbsttest ohne ~/platte)',
            {x_['stellweg']: x_ for x_ in pa_absicht(t13, AB, None, tr13)[0]}['hausakku']['scharf'] is False)
        chk('PLAN_ANZEIGE Absicht: Status nicht OK -> keine Stellwege, Satz mit dem Status', pa_absicht(b, {'status': 'FEHLER: Plan nicht OK'}) == ([], 'Absicht: FEHLER: Plan nicht OK'))
        chk('PLAN_ANZEIGE Absicht: aelter als 30 min -> keine Stellwege, Satz', pa_absicht(b + 2400, AB)[0] == [] and 'alt' in pa_absicht(b + 2400, AB)[1])
        chk('PLAN_ANZEIGE Absicht: als Liste -> Satz statt Ausnahme', pa_absicht(b, []) == ([], 'Absicht in unbekannter Form'))
        pf = os.path.join(td, 'za', 'plan_anzeige.json')
        pa_schreiben(dict(pa, absicht=al), pf)
        with open(pf, 'rb') as f_:
            roh_ = f_.read()
        chk('PLAN_ANZEIGE: Datei atomar, reines ASCII, JSON gleich', all(c_ < 128 for c_ in roh_) and json.loads(roh_) == json.loads(json.dumps(dict(pa, absicht=al)))
            and not os.path.exists(pf + '.neu'), len(roh_))
    # ---- V10 AKKU_HALTEN_ANZEIGE_V1 ----
    akx = (['?'] * 88 + ['P', 'P', 'K', '-', 'H', '?', 'P', 'P', 'P'], [None] * 88 + [0, 300, 0, None, 0, None, 0, 0, 0], [None] * 97, 'OK: 9 Laeufe')
    ah = pa_akku_halten(akx, a, b, [[b + 900, 0], [b + 1800, 300], ['x']])
    chk('V10 akku_halten: Codes wie i_ak + ak_b (97 Zeichen ab a), Watt je Viertel, Plan = grenze, kaputte Grenze faellt raus',
        ah['gemessen'] == '?' * 88 + 'PPK-H?PPP' and ah['gemessen_w'][89] == 300 and ah['gemessen_w'][93] is None and ah['ab'] == a and ah['schritt'] == 900
        and ah['plan'] == [[b + 900, 0], [b + 1800, 300]] and ah['fassung'] == 'AKKU_HALTEN_ANZEIGE_V1' and ah['status'] == 'OK: 9 Laeufe', ah['gemessen'][86:])
    ahx = pa_akku_halten((['Z', 'P'] + ['?'] * 95, [None] * 97, [None] * 97, 'OK'), a, b, None)
    chk('V10 akku_halten: fremdes Zeichen -> ? (nie haelt); ohne Protokoll alles ?, Status FEHLT; ohne Grenze leerer Plan',
        ahx['gemessen'][:2] == '?P' and set(pa_akku_halten(None, a, b, [])['gemessen']) == {'?'} and pa_akku_halten(None, a, b, [])['status'].startswith('FEHLT')
        and ahx['plan'] == [] and len(pa_akku_halten(None, a, b, [])['gemessen']) == 97)
    a_h = bauen(P, jetzt, akx)
    ah2 = pa_akku_halten(akx, a_h['a'], a_h['b'], a_h['grenze'])
    chk('V10 akku_halten: Plan = grenze des Sensors', ah2['plan'] == a_h['grenze'] == [[q0 + 900, 300], [q0 + 1800, 0]], ah2['plan'])
    pah = plan_anzeige(Pz, Plz, jetzt, [], None, 'plan_x.json', ah2)
    rh_ = {r['name']: r for r in pah['reihen']}
    chk('V10 plan_anzeige: Feld akku_halten, Plan-Reihe untergrenze (% = p_res), Fassung PLAN_ANZEIGE_V1 bleibt (der Motor prueft sie)',
        pah['akku_halten'] == ah2 and pah['fassung'] == 'PLAN_ANZEIGE_V1' and rh_['untergrenze']['einheit'] == '%' and rh_['untergrenze']['punkte'][0] == [b, round(Plz['res'][1], 3)],
        rh_.get('untergrenze', {}).get('punkte', [])[:2])
    pbl = plan_anzeige(dict(Pz, attr=dict(Pz.get('attr') or {}, akku_blind='Der Ladestand des Hausakkus fehlt, der Plan rechnet solange ohne ihn')), Plz, jetzt, [], None)
    ge_ = {'status': 'RUECKFALL', 'grund': 'Zeit reicht nicht', 'stand': '2026-12-24T14:30:00+01:00'}
    pg_ = [plan_anzeige(dict(Pz, attr=dict(Pz.get('attr') or {}, gemeinsam=x_)), Plz, jetzt, [], None).get('gemeinsam') for x_ in (ge_, dict(ge_, status='OK'), 'x', None)]
    chk('GEMEINSAM_TEXT_V1: Rueckfall traegt einen Satz und den Stand, sonst nur das Feld', pg_[0].get('hinweis', '').endswith(' statt gemeinsam: Zeit reicht nicht.') and pg_[0]['stand'] == ge_['stand'] and 'hinweis' not in pg_[1]
        and pg_[2:] == [None, None] and 'hinweis' not in ge_)
    Ps_ = dict(Pz, stand='2026-10-06T12:07+02:00'); q0_ = int(dt.datetime.fromisoformat(Pz['zeiten'][0]).timestamp()) // 900; si_ = {'fassung': basis_plan_sicher.FASSUNG, 'status': 'OK', 'plan': Ps_['stand'], 'q': q0_, 'stufen': {'strom': '210' * 80, 'waerme': '2' * 240}, 'klammer': {'z': '012' * 80, 'lernt': 0, 'traf': [94, None]}}
    sn_ = plan_anzeige(Ps_, Plz, jetzt, [], None, sicher=si_).get('sicher') or {}
    chk('PLAN_SICHER_V1: die Stufen beginnen mit dem laufenden Viertel und reichen so weit wie der Plan', sn_.get('ab') == b and sn_.get('strom') == ('210' * 80)[b // 900 - q0_:][:len(Pz['zeiten']) - (b // 900 - q0_)] and len(sn_['strom']) == len(sn_['waerme']), sn_)
    chk('SICHER_KLAMMER_V1: die Klammern kommen mit, gleich lang wie die Stufen', (sn_.get('klammer') or {}).get('z') == ('012' * 80)[b // 900 - q0_:][:len(sn_['strom'])] and sn_['klammer']['traf'] == [94, None], sn_.get('klammer'))
    chk('PLAN_SICHER_V1: Stufen eines anderen Plans, ein Fehler und keine Datei: kein Feld', not any('sicher' in plan_anzeige(Ps_, Plz, jetzt, [], None, sicher=x_) for x_ in (dict(si_, plan='x'), dict(si_, status='FEHLER: Zeit'), None, 'x')))
    nz_ = len(Pz['zeiten']); wr_ = dict(Pz['reihen'], ww_c=[50.0] * nz_, ww_holz=[0.0, 4.0] + [0.11] * (nz_ - 2), ww_solar=[0.2, 0.2] + [0.04] * (nz_ - 2))
    wq_ = plan_anzeige(dict(Pz, reihen=wr_), Plz, jetzt, [], None).get('ww_quelle') or {}
    chk('WW_QUELLE_V1: je Viertel die staerkste Quelle, ab dem laufenden Viertel; auch, wo sie nur warm haelt', wq_.get('ab') == b and wq_.get('viertel') == ('sh' + 'h' * (nz_ - 2))[b // 900 - q0_:], wq_)
    chk('WW_QUELLE_V1: ein laufendes Feuer ist kein geplantes', set(pa_ww_quelle({'ww_c': [1], 'ww_abbrand': [2.0], 'ww_holz': [0.0]}, b, 0, 1)['viertel']) == {'b'})
    qv_ = lambda R_, *h_, **k_: (pa_ww_quelle(R_, b, 0, 4, dict({'wer': h_, 'kwh_je_k': 0.6, 'start_c': 48.0}, **k_)) or {}).get('viertel')
    rw_ = {'ww_c': [50.0, 53.0, 53.0, 52.8], 'wp_th': [2.0, 2.0, 2.0, 0.0], 'ohm': [0.0, 0.0, 0.5, 0.0], 'ww_puffer': [1.3, 1.9, 0.1, 0.0]}; so_ = dict(rw_, ww_solar=[0.06] * 4)
    chk('WW_QUELLE_V1: Heizstab, Waermepumpe und Puffer nur, wo sie das Warmwasser heizen, auch im ersten Viertel', [qv_(rw_), qv_(rw_, 'heizstab'), qv_(rw_, 'waermepumpe'), qv_(rw_, 'puffer'), qv_(dict(rw_, wp_th=[0.0] * 4), 'waermepumpe'), qv_(rw_, 'waermepumpe', start_c=None)]
        == [None, '--e-', 'ww--', 'pp--', None, '-w--'], [qv_(rw_, 'heizstab'), qv_(rw_, 'waermepumpe'), qv_(rw_, 'puffer')])
    chk('WW_QUELLE_V1: ein Rest Sonne oder Heizstab verdeckt Waermepumpe und Puffer nicht, viel Sonne zaehlt vor der laufenden Waermepumpe', [qv_(so_, 'waermepumpe'), qv_(so_, 'puffer'), qv_(dict(rw_, ohm=[0.06] * 4), 'waermepumpe', 'heizstab'), qv_(dict(rw_, ww_solar=[1.0, 1.5, 0.0, 0.0]), 'waermepumpe')] == ['wwss', 'ppss', 'wwee', 'ss--'])
    chk('WW_QUELLE_V1: kaputte Angaben behaupten nichts', [pa_ww_quelle(rw_, b, 0, 4, x_) for x_ in (None, 7, 'puffer', ['puffer'], {'wer': 'x'}, {'wer': ['waermepumpe'], 'kwh_je_k': None})] == [None] * 6)
    chk('WW_QUELLE_V1: das Feld des Verteilers kommt an', (plan_anzeige(dict(Pz, reihen=dict(Pz['reihen'], ww_c=[50.0 + i for i in range(nz_)], ww_puffer=[1.0] * nz_), attr=dict(Pz.get('attr') or {}, warmwasser={'heizt': {'wer': ['puffer']}})), Plz, jetzt, [], None).get('ww_quelle') or {}).get('viertel') == 'p' * (nz_ - (b // 900 - q0_)))
    chk('WW_QUELLE_V1: nichts heizt oder keine Reihe: kein Feld', pa_ww_quelle(dict(wr_, ww_holz=[0.05] * nz_, ww_solar=[0.0] * nz_), b, 0, nz_) is None and 'ww_quelle' not in plan_anzeige(Pz, Plz, jetzt, [], None))
    pw_ = plan_anzeige(dict(Pz, attr=dict(Pz.get('attr') or {}, gemeinsam={'status': 'AUS', 'grund': 'kein Hausakku', 'waerme': dict(ge_)})), Plz, jetzt, [], None).get('gemeinsam')
    chk('WAERME_MELDEN_V1: faellt nur die Rechnung der Waerme aus, steht auch das samt Alter ueber dem Bild', 'W\u00e4rme' in pw_.get('hinweis', '') and pw_['stand'] == ge_['stand'], pw_)
    ga_ = {'stand': jetzt.isoformat(), 'status': 'OK', 'stellwege': {n_: {'status': 'OK', 'zeilen': [{'ab': jetzt.isoformat(), 'bis': None, 'wort': 'halten', 'zusatz': {}, 'grund': 'roh x_y', **({'satz': 'Der Akku ist leer.'} if n_ == 'd2' else {})}]} for n_ in ('d2', 'hausakku')}}
    chk('GEMEINSAM_TEXT_V1: der Satz ersetzt den Grund, ohne ihn bleibt der alte', [x_['grund'].split(' \u00b7 ')[-1] for x_ in pa_absicht(jetzt.timestamp() + 1, ga_, None, '/nichts', '/nichts')[0]] == ['Der Akku ist leer.', 'roh x_y'])
    Pbl = dict(Pz, attr=dict(Pz.get('attr') or {}, akku_blind='x'), reihen=dict(Pz['reihen'], soc=[0.0] * len(Pz['zeiten'])))
    chk('AKKU_BLIND_ANZEIGE_V1: ohne Ladestand keine Akku-Kurve; mit Ladestand 0 % bleibt sie', all(v is None for v in plan_mit_waerme(Pbl, 19.68, None)[0]['soc']) and plan_mit_waerme(dict(Pbl, attr=Pz.get('attr')), 19.68, None)[0]['soc'][0] == 0.0)
    chk('AKKU_BLIND_ANZEIGE_V1: fehlt der Ladestand, traegt die Plan-Datei den Satz mit Punkt; sonst kein Feld', pbl.get('hinweis') == 'Der Ladestand des Hausakkus fehlt, der Plan rechnet solange ohne ihn.' and 'hinweis' not in plan_anzeige(Pz, Plz, jetzt, [], None), pbl.get('hinweis'))
    ws_ = 'Die Werte der Heizung fehlen, der Plan rechnet solange ohne sie'; pw2_ = [dict(Pz, attr=dict(Pz.get('attr') or {}, decke_kwh=100.0, waerme_weg=w_, akku_blind=x_)) for w_, x_ in ((ws_, None), (ws_, 'Der Akku fehlt'), (None, None))]
    chk('WAERME_WEG_ANZEIGE_V1: ohne die Werte der Heizung keine Kurve und keine volle Linie des Puffers, darueber der Satz; mit dem Hausakku zusammen beide Saetze',
        [all(v is None for v in plan_mit_waerme(p_, 19.68, None)[0]['puf']) for p_ in pw2_] == [True, True, False]
        and [(x_.get('hinweis'), 'puffer_voll' in x_) for x_ in (plan_anzeige(p_, Plz, jetzt, [], None) for p_ in pw2_)] == [(ws_ + '.', False), ('Der Akku fehlt. ' + ws_ + '.', False), (None, True)])
    ul_ = plan_anzeige(dict(Pz, attr=dict(Pz.get('attr') or {}, urlaub={'aktiv': True, 'geraete': [['Bad-Heizkoerper', 'aus'], ['Pumpe', 'weiter'], None]})), Plz, jetzt, [], None).get('urlaub')
    vh_ = [plan_anzeige(dict(Pz, attr=dict(Pz.get('attr') or {}, verbrauch_an=[['x', 'y', 4.0, 12.0, 0]], wp_netz={'aktiv': an_, 'bis': 'z', 'reicht': False, 'luecke_ab': '07.10. 04:00', 'grund': 'g'})), Plz, jetzt, [], None, dinge=d_)
           for an_, d_ in ((True, [{'id': 'k', 'platz': 'holzkessel'}]), (True, [{'id': 'w', 'platz': 'waermepumpe'}]), (False, []))]
    chk('VORHABEN_V1: grosser Verbrauch und Holzpause fuer die Karten; ohne Waermepumpe steht es dabei; nicht aktiv: kein Feld', [x_['verbrauch'] for x_ in vh_] == [[['x', 'y', 4.0, 12.0, 0]]] * 3
        and vh_[0]['holzpause'] == {'aktiv': True, 'bis': 'z', 'reicht': False, 'luecke_ab': '07.10. 04:00', 'kwh_48h': None, 'wp': False} and vh_[1]['holzpause']['wp'] is True and 'holzpause' not in vh_[2], vh_[0].get('holzpause'))
    wk_ = plan_anzeige(dict(Pz, attr=dict(Pz.get('attr') or {}, warmwasser_karte=[{'ding': 'b', 't_c': 50}, {'ding': 'zweiter_boiler', 'name': 'Bad'}])), Plz, jetzt, [], None, dinge=[{'id': 'b', 'name': 'Boiler oben'}]).get('wasser')
    chk('WW_KARTE_V1: die Karte Warmwasser nennt die Geraete, wie sie heissen; ohne solches Geraet kein Feld', [x_['name'] for x_ in wk_] == ['Boiler oben', 'Bad'] and wk_[0]['t_c'] == 50 and 'wasser' not in plan_anzeige(Pz, Plz, jetzt, [], None), wk_)
    chk('URLAUB_ALLE_V1: die Karte nennt die Geraete, wie sie ueberall auf der Seite heissen', ul_ == {'aktiv': True, 'geraete': [['Bad-Heizk\u00f6rper', 'aus'], ['Pumpe', 'weiter']], 'warmwasser': isinstance((Pz.get('attr') or {}).get('warmwasser'), dict)}, ul_)
    chk('V10 plan_anzeige ohne akku_halten: kein Feld (wie V9)', 'akku_halten' not in plan_anzeige(Pz, Plz, jetzt, [], None))
    json.dumps(pah, ensure_ascii=True).encode('ascii')
    # ---- V11 AKKU_HALTEN_WEIT_V1: die ganze geplante Haltezeit (z4b_viertel, dahinter halten.liste) ----
    g_ = a_h['grenze']   # [[q0 + 900, 300], [q0 + 1800, 0]] aus z4b_viertel (q0 .. q0 + 2700; q0 und q0 + 2700 frei)
    PL = json.loads(json.dumps(P))
    PL['halten'] = {'status': 'OK', 'viertel': 5, 'kwh': 1.0, 'erstes': iso(q0 + 900),
                    'liste': [[iso(q0 + 900), 0], [iso(q0 + 2700), 0], [iso(q0 + 3600), 0], [iso(q0 + 4500), 300.4], [iso(q0 + 900 * 100), 0]]}
    pw, pq = halten_weit(PL, g_, None)
    chk('V11 Halten ueber 4 Viertel hinaus: z4b_viertel fuer seine Viertel (300 W statt 0, frei bleibt frei), dahinter halten.liste (W gerundet), nach Zeit',
        pw == [[q0 + 900, 300], [q0 + 1800, 0], [q0 + 3600, 0], [q0 + 4500, 300], [q0 + 90000, 0]] and pq == 'z4b_viertel 2 + halten.liste 3 Viertel', (pw, pq))
    Pn = json.loads(json.dumps(PL)); Pn['attr']['z4b_viertel_status'] = 'FEHLER: x'
    Ps = json.loads(json.dumps(PL)); Ps['attr']['status'] = 'AUSFALL: y'
    r_n, r_s, r_a = halten_weit(Pn, bauen(Pn, jetzt)['grenze'], None), halten_weit(Ps, bauen(Ps, jetzt)['grenze'], None), halten_weit(PL, [], 30)
    chk('V11 Plan gilt nicht (z4b_viertel_status, status, Plan alt): kein Halten im Plan, Quelle sagt es',
        r_n[0] == [] and r_s[0] == [] and r_a[0] == [] and all(r_[1].startswith('Plan gilt nicht') for r_ in (r_n, r_s, r_a)), (r_n, r_s, r_a))
    Pg = json.loads(json.dumps(PL)); Pg['reihen'] = dict(Pg.get('reihen') or {}, akku_aus=[0.1 if t == iso(q0 + 3600) else 0.075 if t == iso(q0 + 4500) else 0.0 for t in Pg['zeiten']])
    chk('HALTEN_ECHT_V1 gibt der Akku im Plan mehr ab als die Grenze, steht dort kein Halten (0,1 kWh bei 0 W); 75 Wh bei 300 W bleiben',
        halten_weit(Pg, g_, None)[0] == [[q0 + 900, 300], [q0 + 1800, 0], [q0 + 4500, 300], [q0 + 90000, 0]] and halten_weit(dict(PL, reihen=None), g_, None)[0] == pw, halten_weit(Pg, g_, None))
    P0 = json.loads(json.dumps(P)); P0.pop('halten', None)
    P1 = json.loads(json.dumps(PL)); del P1['halten']['liste']   # V134: nur die Summe
    P2 = json.loads(json.dumps(PL)); P2['halten']['status'] = 'FEHLER: z -- Plan chronologisch wie V44'
    r0, r1, r2 = halten_weit(P0, g_, None), halten_weit(P1, g_, None), halten_weit(P2, g_, None)
    chk('V11 ohne halten / ohne liste (Verteiler V134) / halten FEHLER: plan = grenze wie V10',
        r0[0] == r1[0] == r2[0] == g_ and 'keine halten.liste' in r0[1] and 'keine halten.liste' in r1[1] and 'FEHLER' in r2[1], (r0, r1, r2))
    kap_ = []
    for e_ in ([iso(q0 + 3600), None], [iso(q0 + 3600), -1], ['x', 0], [iso(q0 + 3600)], [iso(q0 + 3600), True], 'xy', [None, 0], [iso(q0 + 3600), float('nan')]):
        Pk = json.loads(json.dumps(PL)); Pk['halten']['liste'] = Pk['halten']['liste'] + [e_]
        kap_.append(halten_weit(Pk, g_, None))
    Pk = json.loads(json.dumps(PL)); Pk['halten']['liste'] = {'a': 1}; kap_.append(halten_weit(Pk, g_, None))
    chk('V11 kaputte halten.liste (ein Eintrag ohne Leistung, negativ, ohne Zeit, kein Paar, keine Liste): ganz nicht, plan = grenze, Quelle kaputt',
        all(r_[0] == g_ and 'kaputt' in r_[1] for r_ in kap_), [r_[1][:50] for r_ in kap_ if r_[0] != g_ or 'kaputt' not in r_[1]][:3])
    PW = json.loads(json.dumps(P)); PW['halten'] = {'status': 'OK', 'viertel': 188, 'kwh': 9.0, 'erstes': iso(q0 + 3600), 'liste': [[iso(q0 + 900 * k), 0] for k in range(4, n)]}
    rw = halten_weit(PW, g_, None)
    chk('V11 Halten ueber den ganzen Horizont (188 Viertel hinter z4b_viertel): plan 190 Eintraege bis zum letzten Viertel',
        len(rw[0]) == 190 and rw[0][-1] == [q0 + 900 * (n - 1), 0] and rw[0][:2] == g_, (len(rw[0]), rw[1]))
    x10_, x11_ = json.dumps(bauen(P0, jetzt, akx), sort_keys=True), json.dumps(bauen(PW, jetzt, akx), sort_keys=True)
    chk('V11 sensor.zeitstrahl unberuehrt: Attribute mit und ohne halten.liste Byte fuer Byte gleich, grenze 4 Viertel wie V10', x10_ == x11_ and json.loads(x11_)['grenze'] == g_)
    ahw = akku_halten_feld(akx, bauen(PW, jetzt, akx), PW)
    pahw = plan_anzeige(Pz, Plz, jetzt, [], None, 'plan_x.json', ahw)
    chk('V11 plan_anzeige: akku_halten.plan lang, Fassung AKKU_HALTEN_ANZEIGE_V1 bleibt (die Seite V2 prueft sie), plan_quelle; ohne Quelle Feld wie V10',
        pahw['akku_halten']['plan'] == rw[0] and pahw['akku_halten']['fassung'] == 'AKKU_HALTEN_ANZEIGE_V1' and pahw['akku_halten']['plan_quelle'] == rw[1]
        and 'plan_quelle' not in ah2 and sorted(ahw) == sorted(list(ah2) + ['plan_quelle']), sorted(ahw))
    json.dumps(pahw, ensure_ascii=True).encode('ascii')
    # ---- V12 NETZLADEN_ANZEIGE_V1 + PUFFER_VOLL_V1 ----
    r11_ = {r['name'] for r in pa['reihen']}
    chk('V12 ohne netzladen in der Plan-Datei: keine Reihe netzladen, ohne decke_kwh kein Feld puffer_voll (wie V11)', 'netzladen' not in r11_ and 'puffer_voll' not in pa, sorted(r11_))
    Pn = json.loads(json.dumps(Pz)); Pn['reihen']['netzladen'] = [0.0, 0.0, 0.3125, 0.25, None, 0.0, 0.0, 0.1]
    Pn['attr'].update(decke_kwh=161.15, decke_quelle='Kern: 161.2 kWh satt gelernt')
    Pln, _kn = plan_mit_waerme(Pn, 10.0, None)
    pn = plan_anzeige(Pn, Pln, jetzt, [], None, 'plan_x.json')
    rn = {r['name']: r for r in pn['reihen']}
    chk('V12 netzladen: kW = kWh je Viertel x 4, ab dem laufenden Viertel (wie pv), None bleibt None, art flaeche, Einheit kW',
        'netzladen' in rn and rn['netzladen']['punkte'][:4] == [[b, 0.0], [b + 900, 1.25], [b + 1800, 1.0], [b + 2700, None]] and len(rn['netzladen']['punkte']) == 7
        and rn['netzladen']['art'] == 'flaeche' and rn['netzladen']['einheit'] == 'kW' and rn['netzladen']['punkte'][0][0] == rn['pv']['punkte'][0][0], rn.get('netzladen'))
    Pe = json.loads(json.dumps(Pz)); Pe['reihen']['akku_ein'] = [0.0, 0.0, 0.25, 0.0, None, 0.0, 0.0, 0.0]; Pe['reihen']['akku_aus'] = [0.0, 0.1, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]; Pe['reihen']['export'] = [0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0, 0.0]
    pe = plan_anzeige(Pe, Pln, jetzt, [], None); re_ = {r['name']: r['punkte'] for r in pe['reihen']}; ke_ = (b - int(dt.datetime.fromisoformat(Pe['zeiten'][0]).timestamp())) // 900
    chk('V18 akku_leistung = (aus - ein) x 4 (> 0 gibt ab), einspeisung = export x 4, ab dem laufenden Viertel, None bleibt None',
        re_['akku_leistung'] == [[b + i * 900, v] for i, v in enumerate([0.0, 0.4, -1.0, 0.0, None, 0.0, 0.0, 0.0][ke_:])] and re_['einspeisung'][:3 - ke_][-1] == [b + (2 - ke_) * 900, 2.0], (ke_, re_['akku_leistung'], re_['einspeisung']))
    chk('V18 ohne diese Reihen im Plan: keine Reihe, kein Fehler', pa_akku_netz({}, 0, 0) == [] and pa_akku_netz({'akku_ein': 'x', 'akku_aus': [1], 'export': [None]}, 0, 0) == [])
    Pg = dict(Pln, ctq=[1] * (ke_ + 3) + [0] * 5); pg = plan_anzeige(Pe, Pg, jetzt, [], None)
    chk('V18 preis_geschaetzt_ab = erstes Viertel ohne Boersenpreis; alles echt: kein Feld', pg.get('preis_geschaetzt_ab') == b + 3 * 900 and 'preis_geschaetzt_ab' not in plan_anzeige(Pe, dict(Pln, ctq=[1] * 200), jetzt, [], None), pg.get('preis_geschaetzt_ab'))
    Pq = dict(Pe, preis_quelle=['heute'] * (ke_ + 3) + ['wiederholt'] * 2 + ['prognose'] * 2 + ['wiederholt']); wh_ = plan_anzeige(Pq, Pg, jetzt, [], None).get('preis_wiederholt')
    chk('PREIS_ART_V1: je Stueck ohne Vorhersage [von, bis]; alles Vorhersage: leere Liste; alles echt: kein Feld', wh_ == [[b + 3 * 900, b + 5 * 900], [b + 7 * 900, b + 8 * 900]]
        and plan_anzeige(dict(Pe, preis_quelle=['prognose'] * 20), Pg, jetzt, [], None).get('preis_wiederholt') == [] and 'preis_wiederholt' not in plan_anzeige(Pe, dict(Pln, ctq=[1] * 200), jetzt, [], None), wh_)
    pw_ = plan_anzeige(dict(Pe, preis_quelle=['wiederholt'] * 20), dict(Pln, ctq=[0] * 20), jetzt, [], None)
    chk('PREIS_ART_V1: fehlt schon der Preis von jetzt, ist es keine Wiederholung vom Vortag: nur geschaetzt', pw_.get('preis_geschaetzt_ab') == b and 'preis_wiederholt' not in pw_, pw_.get('preis_wiederholt'))
    pw_ = plan_anzeige(dict(Pe, preis_quelle=['prognose'] * 20), dict(Pln, ctq=[0] * 20), jetzt, [], None)
    chk('PREIS_ART_V1: folgen auf die Vorhersage noch echte Preise, bleibt es bei geschaetzt', 'preis_wiederholt' not in plan_anzeige(dict(Pe, preis_quelle=['prognose'] * 4 + ['heute'] * 16), dict(Pln, ctq=[0] * 4 + [1] * 16), jetzt, [], None))
    chk('PREIS_ART_V1: gilt schon jetzt die Vorhersage, heisst sie auch so', pw_.get('preis_geschaetzt_ab') == b and pw_.get('preis_wiederholt') == [], pw_.get('preis_wiederholt'))
    chk('V12 puffer_voll: voll = attr.decke_kwh (gerundet 0,1), leer 0, Quelle aus decke_quelle, Fassung PUFFER_VOLL_V1',
        pn.get('puffer_voll') == {'fassung': 'PUFFER_VOLL_V1', 'voll_kwh': 161.2, 'leer_kwh': 0.0, 'quelle': 'Kern: 161.2 kWh satt gelernt'}, pn.get('puffer_voll'))
    chk('V12 die anderen Reihen gleich V11 (netzladen geht nicht in plan_reihen)', [r for r in pn['reihen'] if r['name'] != 'netzladen'] == pa['reihen'] and Pln == Plz)
    for dk_ in (0, -5.0, None, '161', True):
        Pd = json.loads(json.dumps(Pn)); Pd['attr']['decke_kwh'] = dk_
        chk('V12 puffer_voll: decke_kwh %r -> kein Feld' % (dk_,), 'puffer_voll' not in plan_anzeige(Pd, Pln, jetzt, [], None))
    Pk = json.loads(json.dumps(Pn)); Pk['reihen']['netzladen'] = 'kaputt'
    chk('V12 netzladen kein Liste -> keine Reihe, kein Fehler', 'netzladen' not in {r['name'] for r in plan_anzeige(Pk, Pln, jetzt, [], None)['reihen']})
    json.dumps(pn, ensure_ascii=True).encode('ascii')
    # ---- V14 LADEPUNKTE_ANZEIGE_V1 ----
    chk('V14 ohne Ladepunkte: keine Reihe ladepunkt_* (wie V13)', not any(r['name'].startswith('ladepunkt_') for r in pn['reihen']))
    Pl2 = json.loads(json.dumps(Pn)); Pl2['reihen']['auto_lp1'] = [0.0, 0.0, 2.75, 2.75, 0.0, 0.0, 0.0, 0.0]; Pl2['reihen']['auto_lp2'] = [0.0, 0.0, 0.0, 1.0, 1.025, None, 0.0, 0.0]
    Pl2['attr']['ladepunkte'] = [{'nr': 1, 'titel': 'Carport', 'reihe': 'auto_lp1'}, {'nr': 2, 'titel': 'Garage', 'reihe': 'auto_lp2'}, {'nr': 3, 'titel': 'ohne', 'reihe': None}]
    pl2 = plan_anzeige(Pl2, Pln, jetzt, [], None, 'plan_x.json')
    rl = {r['name']: r for r in pl2['reihen']}
    chk('V14 je Ladepunkt eine Reihe (kW = kWh x 4, ab dem laufenden Viertel wie pv), Titel aus evcc, ohne Reihe keine',
        sorted(k for k in rl if k.startswith('ladepunkt_')) == ['ladepunkt_1', 'ladepunkt_2'] and rl['ladepunkt_1']['punkte'][:3] == [[b, 0.0], [b + 900, 11.0], [b + 1800, 11.0]]
        and rl['ladepunkt_2']['punkte'][3] == [b + 2700, 4.1] and rl['ladepunkt_2']['punkte'][4] == [b + 3600, None] and rl['ladepunkt_1']['titel'] == 'Carport'
        and rl['ladepunkt_1']['punkte'][0][0] == rl['pv']['punkte'][0][0], rl.get('ladepunkt_1'))
    chk('V14 die anderen Reihen gleich', [r for r in pl2['reihen'] if not r['name'].startswith('ladepunkt_')] == pn['reihen'])
    Pk2 = json.loads(json.dumps(Pl2)); Pk2['attr']['ladepunkte'] = 'kaputt'
    chk('V14 kaputtes Attribut -> keine Reihe, kein Fehler', not any(r['name'].startswith('ladepunkt_') for r in plan_anzeige(Pk2, Pln, jetzt, [], None)['reihen']))
    # ---- V17 DASHBOARD_SCHEMA_V1 ----
    Ph = json.loads(json.dumps(Pn)); Ph['reihen']['ohm'] = [0.0, 0.5, 0.875, None, 0.0, 0.0, 0.0, 0.0]
    h0_, o0_ = basis_anlage.hat_platz, basis_anlage.ohne_vorlage
    try:
        basis_anlage.hat_platz = lambda p_: p_ == 'heizstab'
        ph = plan_anzeige(Ph, Pln, jetzt, [], None, 'plan_x.json'); rh = {r['name']: r for r in ph['reihen']}
        basis_anlage.hat_platz = lambda p_: False
        ph0 = plan_anzeige(Ph, Pln, jetzt, [], None, 'plan_x.json')
        akF = (['?'], [None], [None], 'FEHLT: x')
        stand_ = []
        for v_ in ([], ['haus.ac_bus_w']):
            basis_anlage.ohne_vorlage = lambda v_=v_: v_
            bm_, globals()['BM_LOG'] = BM_LOG, '/gibt/es/nicht.csv'
            try:
                stand_.append(str((akku_halten_feld(akF, {'a': b, 'b': b, 'n_ist': 0}, Ph) or {}).get('status')))
            finally:
                globals()['BM_LOG'] = bm_
    finally:
        basis_anlage.hat_platz, basis_anlage.ohne_vorlage = h0_, o0_
    chk('V17 Heizstab: Reihe heizstab (kW = kWh je Viertel x 4, ab dem laufenden Viertel), None bleibt None',
        rh.get('heizstab', {}).get('punkte', [])[:3] == [[b, 2.0], [b + 900, 3.5], [b + 1800, None]] and rh['heizstab']['einheit'] == 'kW', rh.get('heizstab'))
    chk('V17 Heizstab: ein Haus ohne Heizstab bekommt keine Reihe, die anderen Reihen sind gleich',
        ph0['reihen'] == pn['reihen'] and [r for r in ph['reihen'] if r['name'] != 'heizstab'] == pn['reihen'])
    chk('V17 Akku-Protokoll: fehlt es am Referenzstandort, bleibt es ein Fehler; an einem fremden Haus gibt es keins', stand_[0].startswith('FEHLT') and stand_[1].startswith('OK'), stand_)
    # ---- STROM_WAERME_V1: Warmwasser und Elektroheizung stehen fuer sich, der Haushalt ohne sie; dieselbe Einteilung im Anlagenmodell ----
    Ps = json.loads(json.dumps(Pn)); n_ = len(Ps['zeiten']); Ps['reihen'].update(haushalt=[0.5] * n_, ww_strom=[0.2] * n_, heiz_strom=[0.05] * n_)
    rs, r0 = ({r['name']: r['punkte'] for r in plan_anzeige(x_, plan_mit_waerme(x_, 10.0, None)[0], jetzt, [], None, 'plan_x.json')['reihen']} for x_ in (Ps, dict(Ps, reihen={k: v for k, v in Ps['reihen'].items() if k not in ('ww_strom', 'heiz_strom')})))
    chk('STROM_WAERME_V1 eigene Reihen in kW, der Haushalt um genau diesen Strom kleiner', [rs[k][1][1] for k in ('wwstrom', 'heizstrom')] == [0.8, 0.2] and abs(r0['haus'][1][1] - rs['haus'][1][1] - 1.0) < 1e-6, [rs.get('wwstrom'), rs['haus'][:2], r0['haus'][:2]])
    chk('STROM_WAERME_V1 ohne solche Geraete keine Reihe, der Rest gleich', 'wwstrom' not in r0 and 'heizstrom' not in r0 and {k: v for k, v in rs.items() if k not in ('wwstrom', 'heizstrom', 'haus')} == {k: v for k, v in r0.items() if k != 'haus'})
    Pw = dict(Ps, reihen=dict({k: v for k, v in Ps['reihen'].items() if k not in ('ww_strom', 'heiz_strom')}, wp_strom=[0.3] * n_))   # WP_STROM_V1
    rw = {r['name']: r['punkte'] for r in plan_anzeige(x_, plan_mit_waerme(x_, 10.0, None)[0], jetzt, [], None, 'plan_x.json')['reihen']} if (x_ := Pw) else {}
    chk('WP_STROM_V1 der Grundbedarf der Waermepumpe ohne Puffer steht bei der Waermepumpe, nicht im Haushalt; alles andere gleich', abs(rw['wp'][1][1] - r0['wp'][1][1] - 1.2) < 1e-6 and abs(r0['haus'][1][1] - rw['haus'][1][1] - 1.2) < 1e-6
        and {k: v for k, v in rw.items() if k not in ('wp', 'haus')} == {k: v for k, v in r0.items() if k not in ('wp', 'haus')}, [rw['wp'][:2], r0['wp'][:2], rw['haus'][:2], r0['haus'][:2]])
    from basis import akku_protokoll as ap_
    import contextlib
    with contextlib.redirect_stdout(io.StringIO()) as aus_: ap_ok = ap_.selbsttest()
    chk('RUECKBLICK_GANZ_V1 das Akku-Protokoll je Tag', ap_ok, aus_.getvalue()[-300:])
    print('SELBSTTEST %s: %d ok / %d FEHL' % (VERSION, ok, fehl))
    return 0 if fehl == 0 else 1


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    sys.exit(lauf('--apply' in sys.argv))
