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

VERSION = 'ZEITSTRAHL_V25'   # V25 (Paket 75, 31.12.2026): PUFFER_BILD_V1. V24 (Paket 72, 31.12.2026): WAERME_WEG_ANZEIGE_V1. V23 (Paket 70, 30.12.2026): PREIS_ART_V1. V22 PREIS_ART_V1 (30.12.2026): plan_anzeige.json nennt die Zeiten, in denen der Plan den letzten bekannten Preistag wiederholt. V22 (Paket 69, 30.12.2026): STROM_WAERME_V1. V21 (Paket 68, 29.12.2026): PLAN_SICHER_V1, WW_QUELLE_V1. V20 MESSUNG_WEG_V1 (28.12.2026): ohne den gemessenen Teil des alten Dashboards. V19 GEPLANT_V1 (23.12.2026): plan_anzeige.json traegt die eine Liste alles Eingeplanten (Feld geplant, basis/geplant.py). V18 ZEITSTRAHL_KLAR_V1 (22.12.2026): plan_anzeige.json traegt zusaetzlich die Plan-Reihen akku_leistung (kW, > 0 gibt ab, < 0 laedt; aus akku_aus - akku_ein) und einspeisung (kW, aus export) sowie preis_geschaetzt_ab (ab da gibt es keinen Boersenpreis, der Plan rechnet mit einer Annahme); sensor.zeitstrahl sonst Byte fuer Byte wie V17. V17 DASHBOARD_SCHEMA_V1 (22.12.2026): HEIZSTAB_ANZEIGE_V1 (Plan-Reihe heizstab) und nur Stellwege, die das Haus haben kann. V16 PREIS_EINHEIT_V1 (20.12.2026, Hausakku ueber HA-Entities, Preis-Fix): der Preis der Rolle nach der Einheit der Entity in ct (ct bleibt ct, auch klein oder negativ); ohne Einheit zwischen -3 und 3 EUR. V15 WW_SPUR_V1 (20.12.2026, Thread Warmwasser): Plan-Reihe warmwasser (Grad C) aus der Verteiler-Reihe ww_c, nur wo es sie gibt; V14 LADEPUNKTE_ANZEIGE_V1 (19.12.2026, Paket 20c: je Auto-Ladepunkt eine Plan-Reihe auf der Seite); V13 STELLER_ANZEIGE_V1 (08.12.2026, Buendel e5112b, RESTPLAN P4-B; Rueckweg ein --zurueck e5112b bzw. sed -i 's/^STELLER_ANZEIGE = True/STELLER_ANZEIGE = False/' ~/zeitstrahl.py): die Absicht je Stellweg in plan_anzeige.json nimmt fuer einen Stellweg, den laut ~/platte/steller.json (platte.py PLATTE_V13 STELLER_DATEI_V1, hoechstens 20 min alt) die App stellt, deren Kanal und scharf/angehalten statt des stehenden Kanals auf dem Rechner ('Kanal des Treibers N min alt'); fehlt die Datei (in der App immer), ist sie alt oder fremd: der eigene Kanal wie V12; sensor.zeitstrahl Byte fuer Byte wie V12 . NETZLADEN_ANZEIGE_V1 + PUFFER_VOLL_V1 (07./08.12.2026, Buendel e4912a, Betreiber 07.12. 20:59; Rueckweg ein --zurueck e4912a): plan_anzeige.json traegt zusaetzlich die Plan-Reihe netzladen (kW, Netzbezug, der den Akku laedt) und das Feld puffer_voll (voll_kwh = attr.decke_kwh des Plans, leer_kwh 0); sensor.zeitstrahl Byte fuer Byte wie V11 . AKKU_HALTEN_WEIT_V1 (03.12.2026, Buendel e3512b, Betreiber 03.12. 17:44; Rueckweg ein --zurueck e3512b): akku_halten.plan ueber die ganze geplante Haltezeit (attr.z4b_viertel, dahinter halten.liste der Plan-Datei), sensor.zeitstrahl wie V10 . AKKU_HALTEN_ANZEIGE_V1 + PV_OHNE_ZUSATZAKKU_V1 (03.12.2026, Buendel e3412f, Betreiber 03.12. 13:02; Rueckweg ein --zurueck e3412f): plan_anzeige.json mit akku_halten und untergrenze; Mess-PV ohne die Abgabe des Zusatzakkus . PLAN_ANZEIGE_V1 (01.12.2026, Buendel e3112b = e1912c, Betreiber 01.12.: 'motor plan vorschau kommt noch nicht?'): jeder Lauf mit --apply schreibt zusaetzlich ~/zeitstrahl/plan_anzeige.json -- der Plan ab dem laufenden Viertel als Reihen der neuen Seite (dieselben Zahlen wie p_*, aus plan_reihen) und die Absicht je Stellweg aus ~/verteiler/absicht.json (Wort, Zeitraum, Grund, scharf = der Treiber sagt es in seinem Kanal ~/treiber/<stellweg>/kanal.json, letzter Stellweg-Test); der Motor liefert die Datei unter /api/v1/plan aus. Ein Fehler dort kippt sensor.zeitstrahl nie (die Datei sagt ok false mit Grund) . VERBRAUCHER_LISTE_V1 (13.11.2026, Block U3a): die Geraete mit Leistung kommen aus den Dingen der Art verbraucher (Rolle w, Kennwert kurz = Buchstabe; Reihenfolge des Standorts) statt aus fuenf festen Rollen; ein fehlerhafter Standort -> Attribut verbraucher_fehler, keine Geraete . ZS_ABBRAND_V1 (01.11.2026, b0111c): der Plan-Streifen Holz auch fuer den laufenden Abbrand (Waermeplan abbrand_kwh) . ZS_HK_AUS_V1 (30.10.2026, b3010c): die Haus-Leiste im Plan aus, wo der Verteiler den Hauskreis abgesenkt stehen laesst (attr hk_aus, V84) . ZS_PUMPE_V1 (19.10.2026): p_hh/p_hn -- die Heizkreispumpen laut Waermeplan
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


def puffer_linie(P, puffer):
    """PUFFER_BILD_V1: die Linie des Puffers im Plan, angeschlossen an den Inhalt, den Kachel und Verlauf zeigen. Der Plan beginnt tiefer: Er zaehlt nur, was fuers Haus noch warm genug ist, und zieht einen Teil
    der Unsicherheit ab. Dieser Abstand schmilzt, wie sich der Puffer im Plan bis zur Untergrenze leert ('Holz noetig ab' liegt also da, wo der Plan es sieht), und kommt nicht wieder; ist er gross,
    schmilzt er langsamer, die Linie faellt hoechstens doppelt so steil wie der Plan. Nie mehr als der Inhalt jetzt oder das Meiste im Plan. Fast leer beginnt der Plan hoeher: Dann schmilzt der Abstand, wie sich der Plan bewegt. Ohne Bild: die Reihe selbst."""
    try:
        b = (P.get('attr') or {}).get('puffer_bild'); d = float(b['kwh']) - puffer[0]
        if not d: return puffer
        g = max(0.0, min(float(b.get('grenze_kwh') or 0.0), puffer[0] - max(1.0, abs(d)))); hoch = max([float(b['kwh'])] + list(puffer)); a = 1.0; aus = []
        for p in puffer:
            if d < 0.0: a = min(a, max(0.0, 1.0 - 0.5 * abs(p - puffer[0]) / -d))
            elif puffer[0] - g > 0.1: a = min(a, max(0.0, (p - g) / (puffer[0] - g)))
            aus.append(max(p, min(p + a * d, hoch)) if d > 0.0 else max(0.0, p + a * d))
        return aus
    except (KeyError, TypeError, ValueError, IndexError): return puffer


def plan_reihen(P, kap_nutzbar, sol_plan=None, ab_plan=None, ab_max=None):
    """V4: sol_plan = Funktion iso-Viertel -> Kollektor brutto kWh der Stunde (None: kein Wert) oder None. V7: ab_plan/ab_max = der laufende
    Abbrand laut Waermeplan (brennt_laut_plan)."""
    Rp = P['reihen']; A = P.get('attr') or {}
    ct = P.get('preis_ct') or []; ctq = P.get('preis_quelle') or []
    kap = kap_nutzbar * float(A.get('entlade_faktor') or 1.0) if kap_nutzbar else None   # ohne Groesse des Hausakkus keine Akku-Kurve
    if A.get('akku_blind') and not any(Rp['soc']): kap = None   # AKKU_BLIND_ANZEIGE_V1: ohne Ladestand keine Akku-Kurve im Plan (sonst stuende dort 0 %)
    ohne_w = bool(A.get('waerme_weg'))   # WAERME_WEG_ANZEIGE_V1: ohne die Werte der Heizung keine Kurve des Puffers (sonst staende dort 0 kWh)
    n = len(P['zeiten']); R = {k: [] for k in ('pv', 'haus', 'ger', 'wp', 'auto', 'bez', 'soc', 'res', 'puf', 'wp_an', 'sol', 'holz', 'ct', 'ctq', 'ww', 'wws', 'hzs')}
    puf_ = None if ohne_w else puffer_linie(P, Rp['puffer'])
    erw = Rp.get('erwartet') or [0.0] * n
    wws, hzs = [Rp[k] if isinstance(Rp.get(k), list) and len(Rp[k]) == n else None for k in ('ww_strom', 'heiz_strom')]   # STROM_WAERME_V1: Warmwasser und Elektroheizung stecken im Haushalt des Plans, die Seite zeigt sie fuer sich
    wps = Rp['wp_strom'] if isinstance(Rp.get('wp_strom'), list) and len(Rp['wp_strom']) == n else [0.0] * n   # WP_STROM_V1: ebenso der Grundbedarf einer Waermepumpe ohne Puffer
    for i in range(n):
        for k, v in (('pv', Rp['pv'][i] * 4), ('haus', max(0.0, (Rp['haushalt'][i] - erw[i] - (wws[i] if wws else 0.0) - (hzs[i] if hzs else 0.0) - wps[i]) * 4)), ('ger', erw[i] * 4),
                     ('wws', wws[i] * 4 if wws else None), ('hzs', hzs[i] * 4 if hzs else None),
                     ('wp', (Rp['wp_el'][i] + wps[i]) * 4), ('auto', (Rp.get('auto') or [0.0] * n)[i] * 4), ('bez', Rp['netz'][i] * 4),
                     ('soc', Rp['soc'][i] / kap * 100.0 if kap else None), ('res', Rp['floor_eff'][i] / kap * 100.0 if kap else None),
                     ('puf', None if ohne_w else puf_[i]), ('wp_an', Rp['wp_an'][i]),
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
    pb_ = A_.get('puffer_bild')   # PUFFER_BILD_V1: Inhalt, Schichten und Verlauf des Puffers, wie der Plan sie sieht (Kachel und Diagramm zeigen dieselbe Zahl)
    if isinstance(pb_, dict) and isinstance(pb_.get('kwh'), (int, float)) and not A_.get('waerme_weg'):
        roh['puffer_jetzt'] = {k: pb_.get(k) for k in ('kwh', 'unsicher_kwh', 'schichten', 'fuehler', 'verlauf')}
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


def __getattr__(name):   # PRUEFTEIL_V1: der Selbsttest liegt in basis/pruef/zeitstrahl_teil.py und kommt erst, wenn jemand ihn braucht
    if name not in ('selftest',):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'basis', 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'zeitstrahl', name)


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(__getattr__('selftest')())
    sys.exit(lauf('--apply' in sys.argv))
