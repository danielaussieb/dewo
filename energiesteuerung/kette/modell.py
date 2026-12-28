#!/usr/bin/env python3
# -*- coding: ascii -*-
"""MODELL_V22 (17.10.2026, Umbau S6 MESSREIHE_V1: ein Rahmen fuer die Reihen ~/modell/*.csv -- lesen, neue Faelle zeigen,
anhaengen --; die abgenommenen Schalter HAUS_KWK/HAUS_TAG und die tote Platz-Eichung V3 sind weg. Logik der Zeilen unveraendert)
auf MODELL_V21 (14.10.2026, HAUS_TAG_V1 + PM_LEER_V1) auf
MODELL_V19 (12.10.2026 abends, PUFFER_MORGEN_V1, Betreiber 12.10.: "ist dabei auch einkalkuliert ob und wann und wenn wie viel
das nebengebaeude zieht wenn die naechte kalt werden? nicht dass wir dann dumm aus der waesche gucken eines morgens und nix mehr
im puffer ist". Die B2 enthaelt den NG-Kreis nur als Mittel (05.10., M-13), seine Schwelle (Heizgrenze 8) nicht. Statt den Kreis
nachzubauen prueft der Kern die Zielgroesse: die Nacht-Entnahme 21-07 Uhr des 17-Uhr-Plans (Reihe puffer) gegen den Dreiklang,
mit den Minuten der NG- und der Hauspumpe. Gueltig ohne Verdichter ab 18 Uhr (der Dreiklang misst nach dem Laden die Schichtung)
und ohne Holz (Abgas < 50 C). PRUEFEN, wenn die Nacht > 5 kWh mehr zog als geplant -> Gesamtstatus und Hinweis (Waechter).
Reihe ~/modell/puffer_morgen.csv; Beobachtung = Median Fehlbetrag, getrennt Naechte mit NG-Pumpe >= 60 min -> Beleg fuer den
NG-Term im Waermeplan. Rueckweg sed -i 's/^PUFFER_MORGEN = True/PUFFER_MORGEN = False/' ~/modell.py) auf
MODELL_V18 (12.10.2026 mittags, GUETE_ISG_V1, Div. 295 Weg B: der Guetegrad je Lauf aus der ISG-Waerme statt der Waermezahl
des Puffers. Gemessen 12.10. (SONDE_ISG_ZAEHLER_V1): die Zaehler Waerme und Strom Heizen der WP (Rollen wp.waerme_heizen_kwh / wp.strom_heizen_kwh) zaehlen
stuendlich (1 kWh, ~:07; Falle 32 galt bis 08.10.: damals ISG-Strom/3EM 0,0..0,2, seit 09.10. 0,81/0,82), Lauf 11.10.: ISG 57 kWh
gegen Waermezahl 17,4 (Dreiklang misst beim Laden die Schichtung). Die ISG zaehlt nur WP-Waerme -> Solar, Holz, NG- und Hauskreis
stoeren nicht mehr. Fall = Lauf mit Verdichter >= 120 min, ISG-Zaehler vor dem Start gegen 75 min nach dem Stopp, kein Folgelauf
darin, ISG-Strom/3EM 0,6..1,1 (sonst zaehlte die ISG nicht), COP = ISG-Waerme / 3EM-Strom. Zeilen tragen 'ISG ...' in
waerme_modell; der Wert zaehlt nur ISG-Zeilen. Rueckweg sed -i 's/^GUETE_ISG = True/GUETE_ISG = False/' ~/modell.py) auf
MODELL_V17 (12.10.2026 morgens, HK_KAPPEN_V1: die Hauskreis-Nacht endet, wo der Fuehler unten unter 27 C faellt, statt
verworfen zu werden -- seit die Hauspumpe nachts durchlaeuft (09./10.10.), zieht der Hauskreis den Puffer bis zum Morgen unter die
Zaehlgrenze, und keine Ein-Nacht wurde mehr gueltig (n 4 seit 25.09.; daran haengen Lauf-Protokoll, Guetegrad, Monats-KPI).
Gueltig ab 3 h Fenster (HK kappen_min_h); verworfene Naechte der letzten 14 Tage werden einmal nachgerechnet (neue Zeile, die alte
bleibt). Rueckweg sed -i 's/^HK_KAPPEN = True/HK_KAPPEN = False/' ~/modell.py) auf
MODELL_V16 (11.10.2026 mittags, HINWEIS_KLARTEXT_V1, Betreiber 11.10. zum Waechter-Hinweis "Kern: PRUEFEN: nacht PRUEFEN: Netz 7,2 kWh
ueber dem Plan -- Nacht 10.-11.: ...": "was soll so eine meldung wieder?" -> "Nachtbilanz ja, Schatten nein": sensor.modell traegt
'hinweis' -- ein Satz fuer die Front je Teil, der nicht OK ist ("Letzte Nacht 7,2 kWh mehr Netz als geplant (12,0 statt 4,8 kWh) --
Last ab 17:30, 7,1 kWh"), leer bei OK. Der State bleibt OK/PRUEFEN fuer die Leser. Rueckweg sed -i 's/^HINWEIS_KLARTEXT = True/
HINWEIS_KLARTEXT = False/' ~/modell.py (kein 'hinweis', der Waechter zeigt wie vorher State und nacht_text)) auf
MODELL_V15 (11.10.2026 mittags, BUCHUNG_AB_V1: ein Fenster 'Hohe Last' ist [max(Schalter an, ab), min(Schalter aus, bis)] mit den
ab/bis-Helfern aus dem HA-Verlauf -- der Schalter geht beim Anmelden an, Tage vor dem 'ab' (live 11.10.: Do 18:17 bis Fr 19:30 und
Do 18:49 bis Sa 15:00 fuer angemeldet Fr 16:00-19:30 und Sa 09:00-15:00; V14 maskierte 179 Viertel statt ~38). Unlesbare Helfer ->
das Schalterfenster wie V14 (vorsichtig). buchung.csv: an/aus = wirksames Fenster, schalter_an = Schluessel; im Verlauf neu gerechnet,
ein Lesefehler ueberschreibt kein ab/bis-Fenster. Sauna-Zeilen, die nur das breite Fenster verworfen hatte, werden wieder gueltig.
Rueckweg sed -i 's/^BUCHUNG_AB = True/BUCHUNG_AB = False/' ~/modell.py) auf
MODELL_V14 (11.10.2026, LERN_BUCHUNG_V1, Betreiber 11.10.: "Angemeldetes raus" aus dem Lernen -- die Fenster 'Hohe Last' landen
dauerhaft in ~/modell/buchung.csv (der Recorder haelt ~15 Tage, das Lastprofil der Zeitreihe schaut 21 zurueck und liest sie),
der Nachlauf laesst ihre Viertel aus, die Nachtbilanz sucht Sauna-Abende ab 6 h vor der Nacht, damit eine Last, die aus einer
Anmeldung heraus weiterlief, nicht als Sauna gilt (10.10. 17:00 "Sauna-Abend 9,2 kWh" am Safttag)) auf
MODELL_V13 (10.10.2026, BUCHUNG_WAHR_V1: eine angemeldete hohe Last ist keine Sauna -- Suche, Korrektur bestehender Zeilen
(gueltig 0, nichts geloescht) und Nachtbilanz; LAST_NACHLAUF_V1: wie lange eine Last ueber dem Profil anhaelt, aus 60 Tagen
Grundlast, Leser Verteiler V47 LAST_LIVE_V1) auf
MODELL_V12 (07.10.2026 abends, PLATZ_AB_V1: der Platz-Faktor zaehlt nur Laeufe, deren Bilanz nach dem Waermeplan mit
Pumpenmodell begann (waermefelder HK_MODELL_V1) -- ein Faktor aus der alten Bilanz wuerde die neue doppelt kuerzen) auf
MODELL_V11 (07.10.2026, PLATZ_REST_V1: der Platz-Faktor misst am Satt-Rest der Verteiler-Bilanz statt am Dreiklang --
Leser Verteiler V44 PLATZ_FAKTOR_V1; die Dreiklang-Reihe platz.csv ist eingefroren) auf
MODELL_V10 + M12_NACHT_V1 (06.10.2026, Review M-12 Rest 3: alle Zeiten mit dem festen Versatz ihres Augenblicks, Fenster
ueber die Wanduhr -- die Nacht der Zeitumstellung hat 17 bzw. 15 h, nicht 16) auf MODELL_V10 (05.10.2026, GUETE_3H_V1: der Guetegrad nur aus Waermezahlen 3 h nach dem Stopp -- LAEUFE_V8 --, Solar und
Holz im ganzen Fenster bis 3 h nach dem Stopp geprueft; Zeilen bis LAEUFE_V7 tragen den 30-min-Wert in der Schichtungs-Delle,
Review M-05) auf MODELL_V9 (30.09.2026, GUETEGRAD_V1 + NG_KREIS_V1: zwei Beobachtungen fuer den Winter, ohne Leser) auf
MODELL_V8 (29.09.2026, PROFILE_V1: der Profil-Lerner ist hierher umgezogen, profil_lerner.py geht) auf
MODELL_V7 (28.09.2026, NACHT_HAUSHALT_V1: die Nachtbilanz Haushalt gegen Haushalt, die Erwartung ausgewiesen) auf
MODELL_V6 (27.09.2026 abends, Haushalt mit Wahrscheinlichkeiten: HAUSHALT_V1, Leser Verteiler V26) auf
MODELL_V5 (27.09.2026 nachmittags, Div. 264: Stehverlust in der Form seines Lesers, der Fortschreibung) auf
MODELL_V4 (27.09.2026 nachmittags, Div. 264: Heizkreis-Waerme als Beobachtung) auf
MODELL_V3 (27.09.2026, Div. 252: Platz-Eichung als Beobachtung) auf MODELL_V2 (26.09.2026 abends, Div. 252/263/276: Lauf-Lerner) auf MODELL_V1 (26.09.2026, Div. 273) -- der EINE Kern fuer Messen und Lernen (Schicht 4 von vier: Planen . Ausfuehren .
Ueberwachen . Messen/Lernen). Betreiber 26.09.: "nicht fuer jedes Problem ein neues Tool ... global gross denken", "eine
saubere uebersichtliche Struktur, auch wenn wir neue Feststellungen haben".

Ein Lauf taeglich 09:25 macht zwei Dinge:
  1 NACHTBILANZ: gestern 17:00 bis heute 09:00, Plan (die Plan-Datei des Verteilers vor 17:00) gegen gemessen --
    Netz, Haus, WP, BYD-Minimum, Delta 2 (geliefert, Minimum, offline). Ersetzt die Nachlese-Bloecke.
  2 EICHUNG: jede Modellzahl nach EINEM Muster -- je Fall messen, nur gueltige Faelle, Median der juengsten 14 (mind. 5),
    feste Schranken, bei Fehlen ein Rueckfall beim Leser. Ergebnis in ~/modell/parameter.json (der Verteiler liest sie).
    Eine neue Frage = eine neue Zeile in PARAMETER, kein neues Werkzeug.
Parameter heute:
  entlade_faktor -- kWh an der Steckdose je Punkt BYD-Anzeige x 100 / Kapazitaet nutzbar. Nacht 23:00-05:00 ohne PV;
    gueltig nur ohne Netzbezug (< 0,1 kWh), Hub > 2 Punkte, Ende > 7 % (unten korrigiert der BYD sprunghaft, 26.09.).
    Delta-2-Lieferung wird abgezogen. Schranken 0,70..1,00. (Vorher akku_faktor.py, AKKU_FAKTOR_V1 -- hierher umgezogen.)
  satt_ruecklauf_c / satt_unten_c / satt_puffer_kwh (V2, LAUF_LERNER_V1) -- der Satt-Punkt der WPM: jeder Verdichter-Aus,
    bei dem SG4 an war und an blieb (die WPM schaltet selbst ab, an ihrem max. Ruecklauf, REGELN 11.88), ist ein Fall; Werte
    = hoechster Ruecklauf / hoechstes ISG unten der letzten 5 min, Dreiklang 30 s vorher. Gueltig ab 5 min Lauf und Ruecklauf
    >= 55 C (darunter Pause oder Stoerung, 23.09. 09:40). Schranken 55..62 / 45..58 / 120..200. Leser: die Stopp-Vorlage
    (STOPZIEL_V4 liest satt_ruecklauf_c aus sensor.modell; fehlt er -> nur 'WP satt'), spaeter der Verteiler (stopp_unten_k).
    V39 DECKE_ZENSIERT_V1: satt_puffer_kwh (Leser: der Verteiler, die Decke des Puffers = min(gelernt, Einstellung)) zaehlt dazu jeden
    harten Stopp an der Decke des Plans als ZENSIERTEN Fall (Klausel decke_plan aus wp_laeufe, Verdichter lief noch: der wahre
    Satt-Punkt liegt bei oder ueber dem Dreiklang am Stopp). Median der juengsten 14 (Satt- und zensierte Faelle) nach Kaplan-Meier;
    nicht bestimmt (mehr als die Haelfte zensiert oben) -> die groesste Zensurgrenze als Untergrenze. Vorher (Ratsche, Chronik 60):
    die Decke schnitt jeden hoeheren Satt-Punkt ab, nur niedrigere blieben -- der Median fiele Lauf fuer Lauf bis zur Klemme.
  LAUFBILANZ (V2): jeder Stopp aus ~/wp_laeufe/laeufe.csv gegen den Satt-Punkt -- nach Satt (die WPM stand schon) . am
    Satt-Punkt (Ruecklauf >= gelernt - 0,3 K) . vor Satt (fehl_kwh = Satt-Puffer - Dreiklang). Tagesfenster wie die
    Nachtbilanz (gestern 09:00 bis heute 09:00); PRUEFEN bei einem Stopp vor Satt durch die Ziel-Klausel (Div. 276), andere
    Stopp-Gruende (Netz, Akku, Prognose, Hand) nur im Text. Reihen ~/modell/satt.csv, ~/modell/stopps.csv.
  platz_faktor (V3, PLATZ_EICHUNG_V1, Div. 252) -- BEOBACHTUNG, noch ohne Leser: je WP-Start der Plan-Platz des Verteilers
    (raum_kwh aus der Plan-Datei vor dem Start = Energiebilanz seit 'voll') gegen den gemessenen Platz bis satt (gelernter
    Satt-Dreiklang satt_puffer_kwh minus Dreiklang 5 min vor dem Start); faktor = gemessen / Plan. Gueltig nur, wenn die Bilanz
    am Satt-Punkt begann (der Stopp davor 'am Satt-Punkt' oder 'nach Satt' und raum.voll_um frueher als 30 min vor ihm), nach
    >= 3 h Stillstand (vorher misst der Dreiklang die Schichtung, Div. 230) und ab 8 kWh Plan-Platz. Schranken 0,5..2,0. Zaehlt
    nicht in den Gesamtstatus (ZU WENIG ist kein Befund), nur ein FEHLER. Reihe ~/modell/platz.csv. Der Dreiklang vor dem Start
    zaehlt eine kalte Bodenschicht mit -- gemessen wird im Dreiklang-Mass, dem Mass des Satt-Punkts.
  k_steh_kwh_h_k / hk_haus_nacht_kwh_h (V4 HEIZKREIS_V1, V5 in der Form des Lesers, Div. 264) -- Leser seit 28.09. das Lauf-
    Protokoll (LAEUFE_V7, nur mit beiden Werten OK):
    je Nacht 22-06 Uhr, in der WP (SG4 und Verdichter aus), Solar (Kollektorpumpe 0), Holz (Abgas < 50 C) und NG-Kreis
    (<= 5 min Ein, Schutzlauf) ruhen, verliert der Puffer nur Stehverlust und Hauskreis. Hauspumpe die ganze Nacht Aus -> Fall
    fuer K_STEH = Dreiklang-Verlust je h / (T_mittel - T_BEZUG) in der Form der Fortschreibung (FORTSCHREIBUNG_SPEZIFIKATION 2.3:
    T_mittel = 23 + kWh / 4,641 energieaequivalent, T_BEZUG 20 C fest -- der Heizraum ist warm, WEIL der Puffer verliert; die
    Fortschreibung rechnet K_STEH 0,019722 = 0,71 kWh/h bei 56 C); die ganze Nacht Ein -> Fall fuer den Hauskreis: Verlust je h
    minus K_STEH x (T_mittel - 20) dieser Nacht (nur mit gelerntem K_STEH). Nachtrate: der Hauskreis faehrt nachts abgesenkt.
    Ungueltig, wenn unten am Ende < 27 C (4 K ueber der Zaehlgrenze 23 C des Dreiklangs; nachts VL 23-24 C -- 21./22.09.:
    0,74 kWh/h bei unten 25,5 C gegen 1,25-1,65 danach; widerlegt, wenn Naechte mit unten 27-30 C systematisch unter denen mit
    > 30 C liegen). Schranken 0,005..0,05 kWh/h/K und 0,05..10 kWh/h. Zaehlt nur mit FEHLER in den Gesamtstatus. Reihe
    ~/modell/heizkreis.csv (Rohwerte, Heizraum nur zur Ansicht; der Hauskreis wird bei jedem Lauf mit dem aktuellen K_STEH neu
    gerechnet). Loest sonde_hk.py (0,86 kWh je Pumpenstunde, 24.09.) ab.
  haushalt (V6 HAUSHALT_V1) -- je Geraet die Faelligkeit (Betreiber 27.09.: "alle wieviel tage oder stunden ... die
    wahrscheinlichkeit steigt, dass es wieder dran ist - unabhaengig der tageszeit"): Ereignisse = Laeufe aus dem Profil-
    Lerner (verbraucher_gelernt.json), binnen 12 h zusammengefasst (zweite Ladung); die Sauna hat keinen Plug -- ihre Abende
    sucht sauna_sitzungen() in Grundlast minus Plugs (Viertelmittel; Aufheizen >= 3 von 5 Vierteln >= 2,5 kW, >= 4 kWh in
    2 h, Start 14-23 Uhr), Reihe ~/modell/sauna.csv, Saat aus den Standort-Daten (STARTWERTE_STANDORT_V1). Je Geraet: die
    juengsten 14 Abstaende + 5 Pseudo-Abstaende aus des Betreibers Startwert der Saison (STARTWERTE, winter = Nov-Feb), Stunden-
    und Wochentagsgewichte, kWh je Einsatz. Die Wahrscheinlichkeit rechnet der Verteiler je Viertel (er kennt jetzt).
    Zaehlt nur mit FEHLER in den Gesamtstatus.
  haushalt_abw_kwh (V7 NACHT_HAUSHALT_V1) -- BEOBACHTUNG, noch ohne Leser: die Nachtbilanz vergleicht Haushalt mit Haushalt.
    Der Plan rechnet Grundlast-Profil (zeitreihe) + erwartete Geraete (Reihe 'erwartet', ab VERTEILER_V26) + Buchung; gemessen
    wird die Grundlast (der Grundlast-Sensor der Vorlage in HA = AC minus WP, Bad, Heizstab, Auto) -- bis V6 stand dort der AC-Bus mit
    WP, Bad-Heizstaeben und Auto (im Winter kein Vergleich; er bleibt als haus_kwh im Attribut). Dazu die Plug-Geraete der Nacht
    und ein Sauna-Abend (dieselbe Suche wie haushalt). Je Nacht eine Zeile ~/modell/nacht.csv (idempotent je Datum); gueltig mit
    gemessener Grundlast und einem Plan mit Reihe 'erwartet'. Wert = Median der juengsten 14 von gemessen minus Plan mit
    Erwartung, daneben ohne (Muster wie alle; Schranken -20..20 nur gegen Rechenfehler). Die Abnahme des Haushalts-Modells
    (REGELN 11.90 d): liegt 'mit' naeher an 0 als 'ohne', traegt die Erwartung. Zaehlt nur mit FEHLER in den Gesamtstatus.
  profile (V8 PROFILE_V1, vorher profil_lerner.py, Cron 03:17) -- je Plug-Geraet der typische echte Lauf aus der Plug-Historie
    (Influx 60 Tage, 1-min-Mittel, Regeln unveraendert) -> ~/verbraucher_gelernt.json. Leser: der Verteiler (ab 3 Laeufen,
    > 72 h alt -> AUSFALL) und die Haushalt-Zeile, die deshalb danach rechnet. Zaehlt nur mit FEHLER in den Gesamtstatus;
    ein Influx-Ausfall laesst die alte Datei stehen.
  guetegrad (V9 GUETEGRAD_V1) -- BEOBACHTUNG, noch ohne Leser: der Guetegrad des WP-Kennfelds je Lauf, in der Form des
    Lesers (verteiler.wp_cop: COP = g x (T_vor + 273,15) / (T_vor - 7,5), T_vor = ISG unten + 6 K). Fall = Zeile aus
    ~/wp_laeufe/energie.csv mit Waermezahl (Verdichter >= 2 h) UND Waerme mit Kern-Heizkreis ('Kern:' in waerme_modell) -- ohne
    den Hauskreis-Abzug ist die Waerme zu klein. ISG unten = Mittel aus Start und Max des Laufs (laeufe.csv). Gueltig nur, wenn
    im Lauf Solar (Kollektorpumpe 0), Holz (Abgas < 50 C) und NG-Kreis (<= 5 min) ruhten: sonst stammt Waerme nicht von der WP
    oder floss ungezaehlt ab. COP 2,0..6,5, Schranken 0,35..0,75 (Helfer 0,55). Die Hauskreis-Rate ist die Nachtrate
    (abgesenkt) -- tags zieht der Kreis mehr, der Guetegrad faellt eher zu klein aus (vorsichtige Richtung). Reihe
    ~/modell/guetegrad.csv, je Lauf eine Zeile, die Reihen des Recorders nur 14 Tage (aeltere Laeufe: gueltig 0).
    Zaehlt nur mit FEHLER in den Gesamtstatus. Leser kommt mit dem naechsten Verteiler-Griff ab n >= 5 (OFFEN).
  ng_kreis_kwh_h (V9 NG_KREIS_V1, Div. 252/264) -- BEOBACHTUNG, noch ohne Leser: der Nebengebaeude-Kreis nachts, kWh je
    Pumpenstunde. Nacht 22-06 Uhr wie heizkreis (WP, Solar, Holz ruhen, Hauspumpe die ganze Nacht gleich), aber der NG-Kreis
    lief >= 60 min: Verlust - K_STEH x dT x h - (Hauspumpe Ein: Hauskreis x h), geteilt durch die NG-Pumpenstunden. Braucht
    K_STEH, bei Hauspumpe Ein auch den Hauskreis (sonst wartet die Nacht). Schranken 0,05..10. Reihe ~/modell/ng_kreis.csv
    (Rohwerte; neu gerechnet mit den aktuellen Kern-Werten). Zaehlt nur mit FEHLER in den Gesamtstatus.
Naechste Zeilen (je bei Anlass): Sauna-Halteleistung.
  Jede Uebernahme loest ihr Skript ab.
Aufruf: ohne Flag = rechnen und zeigen, nichts schreiben . --apply / --cron = schreiben (+ sensor.modell) . --selftest.
Dateien: ~/modell/parameter.json (atomar) . ~/modell/<parameter>.csv (je Fall eine Zeile, waechst ueber den Recorder hinaus).
"""
# ROLLEN_MO_V1 (10.11.2026, e1011c, OPTIMIEREN 4 Schritt 3 = Zielbild E1): die Entities des Kerns ueber Rollen aus ~/anlage (Katalog V7 der Nacht);
#   fehlt eine Rolle am Standort, fragt der Kern eine Entity, die es nicht gibt (wie ein toter Sensor). Selbsttest-Daten behalten feste
#   Namen. Rechnung gleich.
import os, sys, time, io, re, csv, json, glob, math, shutil, bisect, hashlib, tempfile, statistics, unicodedata, datetime as dt, urllib.request as ur, urllib.parse as up
from basis import anlage as basis_anlage   # ROLLEN_MO_V1 (nur B)
from basis import boersenpreis, heizlerner, lernregel, norm as basis_norm, nutzen, zeugnis   # HEIZ_ROH_V1, ZEUGNIS_V1, LERN_AUS_V1, KOSTEN_V1
def _rolle(schluessel):   # ROLLEN_MO_V1 (nur B): Schluessel -> entity_id aus ~/anlage; Rolle fehlt am Standort -> eine Entity, die es nicht gibt (Lesen scheitert wie bei einem toten Sensor)
    try:   # ROLLEN_MO_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_MO_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_MO_V1 (nur B)
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLEN_MO_V1 (nur B)
from zoneinfo import ZoneInfo

VERSION = 'MODELL_V51'   # V51 (Paket 66, 28.12.2026): Heizkurve nachstellen. V50 (Paket 64, 27.12.2026): START_OHNE_ANTWORT_V1 (ein Startbefehl ohne Bestaetigung zaehlt, wenn das Geraet lief), KESSEL_V1. V49 (Paket 63, 27.12.2026): gespart mit Haushaltsgeraeten und Autos (GESTELLT). V48 (Paket 62, 26.12.2026): Ersparnis der App (MITAPP). V47 WP_GEGENPROBE_V1 (23.12.2026, Paket 48): eingetragene Stromaufnahme der Waermepumpe gegen die Messung. V46 AKKU_GEGENPROBE_V1 (23.12.2026, Paket 47): eingetragene Akkugroesse gegen die Messung. V45 KOSTEN_JAHR_V1 (23.12.2026, Paket 46): die gerechneten Tage bleiben (kosten_tage.csv), fuer Monate und Jahr. V44 KOSTEN_V1 (23.12.2026, BAU_2026-12-92): je Viertelstunde des Vortags, was der Strom gekostet hat (kosten.csv, basis/nutzen.py). ZEUGNIS_V1 (22.12.2026, BAU_2026-12-84): je Stunde des Vortags Plan gegen Zaehler (zeugnis.csv, basis/zeugnis.py). V43: HEIZ_ROH_V1 (22.12.2026, BAU_2026-12-81 Par. 6): je Tag die Rohwerte fuer den Heizbedarf eines fremden Hauses (heizbedarf.csv, basis/heizlerner.py); am Referenzstandort aus. V42: LERN_AUSNAHME_V1, GERAET_PAUSE_V1 (22.12.2026): ausgenommene Tage und Geraete zaehlen nicht, ein lange ausgebliebenes Geraet pausiert. V41: QUELLE_LERNER_V1 (20.12.2026, Paket 24): der Guetegrad lernt mit der Quelle des Plans (Ziel wp_quelle; ohne Ziel wie V40). V40: KERN_LERNT_V1 (19.12.2026, Paket 20c): ein Teil, dem nur Daten fehlen, ist kein Befund (er lernt noch). V39: DECKE_ZENSIERT_V1 (17.12.2026, Paket 17 Punkt 2): satt_puffer_kwh fuehrt harte Stopps an der Decke des Plans als zensierte Faelle (wahrer Satt-Punkt >= Dreiklang am Stopp), Median nach Kaplan-Meier -- ohne zensierten Fall im Fenster Byte fuer Byte wie V38; Schalter DECKE_ZENSIERT . MODELL_V38 STARTWERTE_STANDORT_V1 + STARTWERTE_BEFUND_V1 (10.12.2026, A7; kaputte Datei = FEHLER im Status): Startwerte des Haushalts, Saat der Sauna und des Urlaubs aus ~/modell/startwerte.json (ohne Datei: lernt von null, der Status nennt es) . MODELL_V37 MELDEN_APP_V1 (09.12.2026, Buendel e5512a, Vertrag SCHNITT_48 1a): mit ES_SCHATTEN=1 UND ES_MELDET=1 (die App meldet selbst) genau ein POST /api/states/<aus.modell> -- an ZUSTAND_URL (das Schreibtor), wenn gesetzt, sonst an HASS_URL; GETs immer HASS_URL; ein gescheiterter POST ist dann rc 1. SCHATTEN_KEIN_POST_V1 gilt nur ohne ES_MELDET; ohne ES_MELDET (und ES_MELDET ohne ES_SCHATTEN) wie V36. Rueckweg: ein --zurueck e5512a. MODELL_V36 SCHATTEN_KEIN_POST_V1 (im Schatten der App kein POST des Sensors) und CFG_NUR_INFLUX_V1 (08.12.2026, Buendel e5212b, BAU_2026-12-46 N2): die Influx-Konfiguration (~/.influxdbv2/configs) wird nur noch gelesen, wenn die Lese-Stelle basis/reihen.py auf 'influx' steht -- mit 'mitschnitt' (live seit 06.12.) rechnen Geraeteprofile und Nachlauf ohne sie (V35 brach dort ohne die Datei mit FEHLER ab: jede Maschine ohne Influx, auch die App). Rechnung gleich V35. Rueckweg: ein --zurueck e5212b. MODELL_V35 SCHALTER_FEST_V35 (06.12.2026, Aufraeumen 3): HK_KAPPEN, PUFFER_MORGEN, LERN_BUCHUNG, URLAUB_LERN fest (Abnahme-Ernte 06.12., Chronik AUFRAEUMEN3) -- Rechnung wie V34 mit den vier an (Syntaxbaum), Rueckweg ein --zurueck. V34: SCHALTER_FEST_V34 (06.12.2026, Nacht, Aufraeumen 2 B1): GUETE_ISG (Abnahme erledigt 29.10., fuenfter ISG-Lauf) und BUCHUNG_AB (Kern V15, erledigt 08.11.) fest -- Rechnung wie V33 mit beiden an (Syntaxbaum), Rueckweg ein --zurueck. V33: REIHEN_V1 (24.11.2026, Bauplan S2 Teil b): pl_serie und nl_serie lesen ueber die eine Lese-Stelle basis/reihen.py (Schalter QUELLE dort: 'influx' = dieselbe Abfrage wie V32, 'mitschnitt' = Motor-Mitschnitt); Rechnung, Texte und Datei gleich (den Text 'Lernbasis n von 60 Tagen' nimmt ein spaeteres ... (gekuerzt e3812d; weitere Marken: MODELL_V32, NACHLAUF_ROLLE_V1, LAST_NACHLAUF_V1, MODELL_V31, PM_SCHICHT_V1, MODELL_V30, VORLAGE_ERSATZ_MO_V1, KALTSTART_MO_V1, MODELL_V28, EF_FANG_V1, MODELL_V27, STANDORT_FEHLER_V1, MODELL_V26, LERNER_DING_V1, VERBRAUCHER_LISTE_V1, URLAUB_LERN_V1, RAUM_TAU_V1, MESSREIHE_V1, HAUS_TAG_V1, PM_LEER_V1; die ganze Geschichte: ~/.ein/repo git log und LIESMICH)
TZ = ZoneInfo('Europe/Berlin'); UTC = dt.timezone.utc


def fest(t):
    """M12_NACHT_V1: Zeit -> Berliner Ortszeit mit dem FESTEN Versatz dieses Augenblicks. In derselben ZoneInfo rechnet Python
    Abstaende und Vergleiche als Wanduhr: am 25.10. haette die Nacht 17-09 Uhr 16 statt 17 h, ein Stufen-Integral zaehlte die
    doppelte Stunde negativ. Feste Versaetze rechnen immer in echter Zeit; Stunde und Datum bleiben die Ortszeit. Rein."""
    t = t.astimezone(TZ)
    return t.replace(tzinfo=dt.timezone(t.utcoffset()))


def wand(tag, h, mi=0):
    """M12_NACHT_V1: h:mi Wanduhr am Kalendertag tag (Berlin) -> fest(). Rein."""
    return fest(dt.datetime.combine(tag, dt.time(h, mi), tzinfo=TZ))
HOME = os.path.expanduser('~'); DIR = os.path.join(HOME, 'modell'); JS = os.path.join(DIR, 'parameter.json')
E_SOC, E_HAUS, E_NETZ, E_D2 = (_rolle('akku.soc'), _rolle('haus.ac_bus_w'),
                               _rolle('netz.w'), _rolle('d2.batterie_w'))
E_WP, E_D2SOC, E_D2ST = _rolle('wp.aufnahme_w'), _rolle('d2.soc'), _rolle('d2.status')
MUSTER = {'n_ziel': 14, 'n_min': 5}
PARAMETER = {
    'entlade_faktor': {'lo': 0.70, 'hi': 1.00, 'start_h': 23, 'dauer_h': 6, 'tage_zurueck': 14,
                       'netz_max_kwh': 0.1, 'hub_min_pkt': 2.0, 'ende_min_pct': 7.0,
                       'stumm_kwh': 0.1, 'export_max_kwh': 0.3,   # AKKU_GEGENPROBE_V1 (23.12.2026): weniger kWh in der Nacht misst niemand das Entladen; mehr ins Netz -> der Akku versorgte nicht nur das Haus
                       'angabe': (0.55, 1.15), 'angabe_pkt': 100.0, 'angabe_naechte': (5, 30), 'angabe_tage': 45, 'angabe_kwh': 1.5, 'angabe_steht': 0.05, 'blind_h': 0.5,   # ausserhalb passt die angegebene Groesse nicht zur Messung (unten Luft fuer den Eigenverbrauch des Wechselrichters bei kleiner Last); so viele Punkte zusammen, aus so vielen Naechten
                       'alt_csv': os.path.join(HOME, 'akku_faktor', 'naechte.csv')},
}
KOPF_EF = ['datum', 'soc_start', 'soc_ende', 'haus_kwh', 'netz_kwh', 'delta_kwh', 'kwh_je_pkt', 'kap_kwh', 'faktor', 'gueltig', 'grund']
NACHT = {'von_h': 17, 'bis_h': 9, 'netz_warn_kwh': 1.0}
# V2 LAUF_LERNER_V1 -- Satt-Punkt der WPM und Laufbilanz
E_SG4, E_VD, E_RL, E_PB = (_rolle('wp.sg4'), _rolle('wp.verdichter'),
                           _rolle('wp.ruecklauf_c'), _rolle('wp.puffer_c'))
E_PZ, E_DREI, E_TA = (_rolle('wp.puffer_soll_c'), _rolle('puffer.inhalt_kwh'),
                      _rolle('aussen.kessel_c'))
SATT = {'tage_zurueck': 14, 'lauf_min': 5.0, 'rl_min_c': 55.0, 'fenster_min': 5, 'sg4_nach_s': 60, 'am_satt_k': 0.3,
        'grenzen': {'ruecklauf_c': (55.0, 62.0), 'unten_c': (45.0, 58.0), 'puffer_kwh': (120.0, 200.0)},
        'laeufe_csv': os.path.join(HOME, 'wp_laeufe', 'laeufe.csv')}
KOPF_SATT = ['datum', 'verdichter_an', 'lauf_min', 'ruecklauf_c', 'unten_c', 'ziel_wpm_c', 'puffer_kwh', 'aussen_c', 'gueltig', 'grund']
KOPF_STOPP = ['datum', 'start', 'sitzung_min', 'verdichter', 'ruecklauf_c', 'unten_c', 'ziel_wpm_c', 'puffer_kwh', 'klauseln',
              'urteil', 'fehl_kwh']
# DECKE_ZENSIERT_V1 (MODELL_V39, 17.12.2026, Paket 17 Punkt 2, Chronik 60 par. 1 DECKE_RATSCHE_V1): satt_puffer_kwh ist die gelernte Decke des Puffers
#   (Verteiler vt_01 decke_waehlen: min(gelernt, Einstellung); der Treiber stoppt hart an ihr, TREIBER_GERAET_V7 WP_DECKE_EINE). Stoppt der Treiber an
#   der Decke, schaltet die WPM nie selbst ab -- ihr Satt-Punkt liegt bei oder ueber dem Dreiklang am Stopp (rechts-zensiert). Ein zensierter Fall ist
#   eine Zeile der Stopps (stopps.csv) mit Klausel decke_plan (wp_laeufe LAEUFE_V12 DECKE_KLAUSEL_V1: harter Stopp, Dreiklang ueber der Decke des
#   frischen Plans, die unter der Einstellung lag -- also die GELERNTE Decke band), Verdichter beim Stopp an und Dreiklang lesbar. Ein Stopp an der
#   Einstellung (Decke des Betreibers unter der gelernten) zaehlt NICHT: er sagt ueber die WPM nur '>= Einstellung' und zoege den Wert sonst bis zur
#   Einstellung herunter (eine spaeter angehobene Einstellung fande dann eine zu tiefe Decke). Wert: Kaplan-Meier-Median ueber die juengsten n_ziel
#   Faelle (Satt-Faelle + zensierte, nach Zeit); steht S genau auf 0,5, die Mitte bis zum naechsten Wert darueber (ohne Zensur = statistics.median);
#   nicht bestimmt (S bleibt ueber 0,5: mehr als die Haelfte zensiert oben) -> die groesste Zensurgrenze (Untergrenze des Medians). Ein zensierter Fall
#   senkt den Median nie unter den, den man ohne ihn haette (Kaplan-Meier verteilt seine Masse nach oben). Ohne zensierten Fall im Fenster rechnet
#   ergebnis() Byte fuer Byte wie V38. satt_ruecklauf_c und satt_unten_c bleiben wie V38 (nur WPM-Aus).
#   Widerlegt, wenn die Decke an mehreren Tagen hintereinander stoppt und die WPM danach in Ruhe (Einstellung hoch, Decke weg) regelmaessig weit
#   unter dem gelernten Wert satt wird (dann zensiert der Stopp nicht sauber -- etwa weil der Dreiklang am Stopp ueber dem Satt-Dreiklang liegt).
#   Rueckweg: sed -i 's/^DECKE_ZENSIERT = True/DECKE_ZENSIERT = False/' modell.py (satt_puffer_kwh wie V38; dann auch den Treiber zurueck:
#   WP_DECKE_EINE = False in basis/treiber_geraet.py, sonst kehrt die Ratsche zurueck).
DECKE_ZENSIERT = True
DECKE_KLAUSEL = 'decke_plan'   # wp_laeufe.py DECKE_KLAUSEL_V1
# V11 PLATZ_REST_V1 (07.10.2026) -- je WP-Lauf bis satt: Plan-Platz beim Start gegen das, was die Bilanz des Verteilers am
# Verdichter-Aus noch offen hatte. gemessen = Plan - Rest am Aus + Rest nach dem Stopp-Reset (der Verteiler setzt den Platz
# beim Stopp auf 'bis Ziel'); faktor = gemessen / Plan. Der Dreiklang misst die Schichtung, nicht den Inhalt (06./07.10.:
# Dreiklang-Platz 29/31, echt ~16/17 kWh) -- deshalb misst V11 am Satt-Punkt selbst. Mindestens 2 Faelle (n_min), weil der
# Leser den Faktor auf 0,5..1,0 klemmt (Betreiber 07.10.: 'verbindlicher in Griff kriegen').
PLATZ_REST = {'plan_min_kwh': 8.0, 'plan_max_alter_min': 30, 'rest_max_alter_min': 20, 'nach_max_min': 45, 'grenzen': (0.3, 1.5),
              'n_min': 2, 'urteil': ('am Satt-Punkt', 'nach Satt'),
              'ab': '2026-10-08T00:00:00+02:00'}   # PLATZ_AB_V1: Bilanz (voll_um) frueher -> kein Fall
KOPF_PLATZ_REST = ['datum', 'plan_kwh', 'plan_stand', 'verdichter_aus', 'rest_kwh', 'rest_stand', 'rest_aus_kwh', 'rest_nach_kwh',
                   'gemessen_kwh', 'faktor', 'gueltig', 'grund']
_PR_RATE = re.compile(r'Bilanz: ([+-]?[0-9.]+) kWh/h Abfluss, ([0-9.]+) kWh/h WP')
# V4 HEIZKREIS_V1 -- Waerme des Hauskreises und Stehverlust aus dem Puffer, nachts (Div. 264)
E_HKP, E_NGP = (_rolle('hk.pumpe'), _rolle('ng.pumpe'))
E_KP, E_ABG, E_HR = (_rolle('solar.pumpe'), _rolle('kessel.abgas_c'),
                     _rolle('heizraum.c'))
E_PFL = (_rolle('puffer.oben_c'), _rolle('puffer.mitte_c'), _rolle('puffer.unten_c'))
E_VLH, E_T24 = (_rolle('hk.vorlauf_c'), _rolle('aussen.mittel_24h_c'))
HK = {'start_h': 22, 'dauer_h': 8, 'tage_zurueck': 14, 'unten_min_c': 27.0, 'abgas_max_c': 50.0, 'ng_max_min': 5.0, 'dt_min_k': 5.0,
      'grenzen_k_steh': (0.005, 0.05), 'grenzen_hk': (0.05, 10.0),
      't_bezug_c': 20.0, 'kwh_je_k': 4.641, 'k_steh_alt': 0.019722, 'anker_c': 56.0,   # FORTSCHREIBUNG_SPEZIFIKATION 2.3
      'kappen_min_h': 3.0}   # HK_KAPPEN_V1: kuerzestes Fenster bis unten < unten_min_c
KOPF_HK = ['datum', 'pumpe', 'de_kwh', 'stunden', 'kwh_h', 't_puffer_c', 't_heizraum_c', 'dt_k', 'unten_ende_c', 'vl_haus_c', 'aussen24_c',
           'gueltig', 'grund']
# V9 GUETEGRAD_V1 -- Guetegrad je WP-Lauf in der Form des Verteilers (Beobachtung)
GUETE = {'grenzen': (0.25, 0.75),   # V18: ISG misst 0,32/0,35 (09./11.10.) -- 0,35 haette geklemmt
          'cop': (2.0, 6.5), 'vorlauf_k': 6.0, 'sole_c': 7.5, 'abgas_max_c': 50.0, 'ng_max_min': 5.0,
         'tage_zurueck': 14, 'nach_ende_min': 190, 'nach_min': 180, 'laeufe_ab': 8,   # V10 GUETE_3H_V1: Fenster wie LAEUFE_V8
         'energie_csv': os.path.join(HOME, 'wp_laeufe', 'energie.csv'), 'laeufe_csv': os.path.join(HOME, 'wp_laeufe', 'laeufe.csv'),
         'isg_nach_min': 75, 'isg_strom_q': (0.6, 1.1), 'isg_verd_min': 120}   # GUETE_ISG_V1
E_ISG_W, E_ISG_S = _rolle('wp.waerme_heizen_kwh'), _rolle('wp.strom_heizen_kwh')
KOPF_GUETE = ['datum', 'ende', 'cop', 't_isg_c', 't_vor_c', 'carnot', 'guete', 'strom_kwh', 'waerme_modell', 'gueltig', 'grund']
# V9 NG_KREIS_V1 -- der NG-Kreis nachts (Beobachtung)
NG = {'ng_min_fall': 60.0, 'grenzen': (0.05, 10.0)}
KOPF_NG = ['datum', 'pumpe_haus', 'de_kwh', 'stunden', 'dt_k', 'ng_min', 'unten_ende_c', 'aussen24_c', 'gueltig', 'grund']

# V6 HAUSHALT_V1 -- Geraete mit Wahrscheinlichkeiten (Betreiber 27.09.: "alle wieviel tage oder stunden ... die wahrscheinlichkeit
# steigt, dass es wieder dran ist - unabhaengig der tageszeit"). Leser: der Verteiler (V26).
E_GL = _rolle('haus.grundlast_kw')
HAUS = {'luecke_h': 12.0, 'n_ereignisse': 15, 'prior_n': 5, 'prior_sigma': 0.35, 'scan_tage': 3, 'scan_tage_erst': 7,
        'gelernt_pfad': os.path.join(HOME, 'verbraucher_gelernt.json')}
SAUNA_SUCHE = {'start_kw': 1.8, 'heiz_kw': 2.5, 'heiz_n': 3, 'heiz_fenster': 5, 'sitzung_viertel': 8, 'sitzung_kwh': 4.0,
               'ende_kw': 1.0, 'max_viertel': 12, 'von_h': 14, 'bis_h': 23}
KOPF_SAUNA = ['datum', 'start', 'ende', 'kwh_2h', 'heiz_viertel', 'max_kw', 'quelle', 'gueltig', 'grund']
# STARTWERTE_STANDORT_V1 (10.12.2026, A7, Entscheidung des Betreibers: Startwerte und Termine des Haushalts nicht im oeffentlichen Code):
#   des Betreibers Startwerte je Geraet und Saison (STARTWERTE: alle_tage = typischer Abstand, tag = Wochentag 0 Mo .. 6 So, stunden =
#   Startfenster, kwh), die Saat der Sauna-Abende (SAUNA_SAAT: datum, start, ende, kwh_2h, heiz_viertel, max_kw) und die Saat des Urlaubs
#   (URLAUB_SAAT, Zeilen wie KOPF_URLAUB) stehen in der Standort-Datei ~/modell/startwerte.json (Fassung STARTWERTE_V1; in der App im
#   Kettenheim, aus dem Konfigurationsordner). Ohne Datei: keine Startwerte, keine Saat -- der Haushalt lernt von null, der Status nennt es.
#   Mit der Datei rechnet modell wie MODELL_V37 (dieselben Werte, gelesen statt im Code). Leser: param_haushalt, param_urlaub.
STARTWERTE_DATEI = os.path.join(HOME, 'modell', 'startwerte.json')


def startwerte_lesen(pfad=None):
    """STARTWERTE_STANDORT_V1: -> (STARTWERTE, SAUNA_SAAT, URLAUB_SAAT, Hinweis oder None). Fehlt die Datei oder ist sie unbrauchbar: leer
    und ein Hinweis (ohne Wert). stunden als Tupel, Saat-Zeilen der Sauna als Tupel (wie frueher im Code). Wirft nie."""
    p = pfad or STARTWERTE_DATEI
    if not os.path.isfile(p):
        return {}, [], [], 'ohne Startwerte des Standorts (modell/startwerte.json fehlt): der Haushalt lernt von null'
    try:
        with open(p, encoding='utf-8') as fh:
            d = json.loads(fh.read(1048576))
        if not isinstance(d, dict) or d.get('fassung') != 'STARTWERTE_V1':
            raise ValueError('nicht STARTWERTE_V1')
        sw = {}
        for g, s in (d.get('startwerte') or {}).items():
            if not isinstance(g, str) or not isinstance(s, dict):
                raise ValueError('startwerte')
            sw[g] = {}
            for sai, v in s.items():
                if sai not in ('sommer', 'winter') or not isinstance(v, dict) or isinstance(v.get('alle_tage'), bool) \
                        or not isinstance(v.get('alle_tage'), (int, float)) or not v['alle_tage'] > 0:
                    raise ValueError('startwert')
                v = dict(v)
                if 'stunden' in v:
                    if not (isinstance(v['stunden'], list) and len(v['stunden']) == 2 and all(isinstance(x, int) for x in v['stunden'])):
                        raise ValueError('stunden')
                    v['stunden'] = tuple(v['stunden'])
                sw[g][sai] = v
        ss = []
        for z in d.get('sauna_saat') or []:
            if not (isinstance(z, list) and len(z) == 6 and all(isinstance(x, str) for x in z[:3])):
                raise ValueError('sauna_saat')
            ss.append(tuple(z))
        us = []
        for z in d.get('urlaub_saat') or []:
            if not (isinstance(z, dict) and all(isinstance(z.get(k), str) for k in ('bis', 'an', 'ende', 'quelle', 'stand'))):
                raise ValueError('urlaub_saat')
            us.append(dict(z))
        return sw, ss, us, None
    except (OSError, ValueError, UnicodeDecodeError, AttributeError, TypeError) as e:
        return {}, [], [], 'Startwerte des Standorts unbrauchbar (%s): der Haushalt lernt von null' % type(e).__name__


STARTWERTE, SAUNA_SAAT, URLAUB_SAAT, STARTWERTE_HINWEIS = startwerte_lesen()   # STARTWERTE_STANDORT_V1


# V7 NACHT_HAUSHALT_V1 -- die Nachtbilanz Haushalt gegen Haushalt, je Nacht eine Zeile (Leser: keiner, Beobachtung)
KOPF_NACHT = ['datum', 'plan_stand', 'plan_version', 'netz_kwh', 'plan_netz_kwh', 'grundlast_kwh', 'geraete_kwh', 'sauna_kwh',
              'plan_haus_kwh', 'plan_erwartet_kwh', 'plan_ohne_kwh', 'abw_mit_kwh', 'abw_ohne_kwh', 'gueltig', 'grund']
NACHT_ABW = (-20.0, 20.0)   # kWh je Nacht -- keine Eichgroesse, die Schranke faengt nur Rechenfehler


# V8 PROFILE_V1 (29.09.2026) -- der Profil-Lerner als Zeile im Kern (vorher profil_lerner.py, PROFIL_LERNER_V1, Cron 03:17;
# Regeln unveraendert). Betreiber 23.09.: Waschmaschine, Trockner, Waschtrockner, Geschirrspueler haengen an eigenen Plugs.
#   Lauf       = Minuten > an_w, Pausen bis luecke_min gehoeren dazu; >= min_dauer_min, >= min_kwh, <= max_dauer_min
#   typischer Lauf = der ECHTE Lauf, dessen Energie dem Median am naechsten liegt (bei Gleichstand der juengere)
#   Profil     = mittlere Leistung je Viertel ab Laufbeginn, der letzte Eimer anteilig (Bauform verbraucher_profile.json)
# Schreibt ~/verbraucher_gelernt.json (atomar, nur beim Schreiben). Leser: verteiler.profil_lesen (ab 3 Laeufen, > 72 h alt ->
# AUSFALL) und param_haushalt hier (rechnet deshalb danach). Influx-Zugang: ~/.influxdbv2/configs (Block active=true).
PL = {'cfg': os.path.join(HOME, '.influxdbv2', 'configs'), 'bucket': 'homeassistant', 'tage': 60,
      'an_w': 20.0, 'luecke_min': 20, 'min_dauer_min': 10, 'max_dauer_min': 480, 'min_kwh': 0.05, 'max_laeufe_in_datei': 30}


def pl_geraete(ohne=None):   # VERBRAUCHER_LISTE_V1 (V25): vorher die feste Liste PL['geraete'] (Waschmaschine, Waschtrockner, Trockner, Geschirrspueler)
    """-> [(name, object_id)] der gelernten Geraete: jedes Ding der Art verbraucher mit Kennwert name und Rolle w, in der Reihenfolge des Standorts
    (object_id = die Entity ohne Domain, wie Influx sie fuehrt). Wirft, wenn die Dinge des Standorts fehlerhaft sind (param_profile -> FEHLER).
    ohne (Liste): dazu die Namen mit Kennwert name ohne Rolle w, ausser ausser_grundlast (die Sauna hat keinen Plug) -- param_profile meldet sie."""
    r = []
    for d in basis_anlage.dinge('verbraucher'):
        n = (d.get('kennwerte') or {}).get('name'); w = (d.get('rollen') or {}).get('w')
        if isinstance(n, str) and n.strip() and isinstance(w, str) and '.' in w:
            r.append((n, w.split('.', 1)[1]))
        elif ohne is not None and isinstance(n, str) and n.strip() and (d.get('kennwerte') or {}).get('ausser_grundlast') is not True:
            ohne.append(n)   # Nachkorrektur Zweitpruefer: ein Geraet mit name ohne Plug wird nicht gelernt -- nie still
    return r


def sauna_da():
    """SAUNA_DING_V1 (22.12.2026): hat der Standort ein Geraet ohne eigenen Zaehler, das nicht in der Grundlast steckt (Kennwert ausser_grundlast)? Nur dann
    sucht der Kern Sauna-Abende in der Grundlast und fuehrt das Geraet Sauna -- sonst hiesse an einem fremden Haus jeder starke Verbraucher am Abend
    (Auto an der Steckdose, Heizstab) Sauna. Ein unlesbarer Standort (pruefe() meldet etwas, dinge() wirft) ist nie 'ohne': er rechnet wie bisher."""
    try:
        if basis_anlage.pruefe():
            return True
        D = basis_anlage.dinge('verbraucher')
    except Exception:
        return True
    return any((d.get('kennwerte') or {}).get('ausser_grundlast') is True for d in D)


def pl_cfg(cfg_pfad):
    """CFG_NUR_INFLUX_V1: die Influx-Konfiguration nur, wenn die Lese-Stelle der Reihen Influx ist -- sonst None (reihen fragt sie dann nicht).
    Ein ausdruecklich genannter Pfad (Selbsttest) wird immer gelesen."""
    from basis import reihen as basis_reihen
    if cfg_pfad is None and basis_reihen.quelle() != 'influx':
        return None
    return pl_influx_cfg(cfg_pfad or PL['cfg'])


def pl_influx_cfg(pfad):
    bloecke, cur = [], None
    for z in open(pfad, encoding='utf-8'):
        z = z.strip()
        if not z or z.startswith('#'):
            continue
        if z.startswith('[') and z.endswith(']'):
            cur = {}
            bloecke.append(cur)
            continue
        if '=' in z and cur is not None:
            k, v = z.split('=', 1)
            cur[k.strip()] = v.strip().strip('"').strip("'")
    akt = [b for b in bloecke if str(b.get('active', '')).lower() == 'true']
    if len(akt) != 1:
        raise RuntimeError('%d aktive Bloecke in %s (erwartet genau 1)' % (len(akt), pfad))
    for k in ('url', 'token', 'org'):
        if not akt[0].get(k):
            raise RuntimeError('%s fehlt im aktiven Block von %s' % (k, pfad))
    return akt[0]


def pl_csv_lesen(text):
    """Flux-CSV (auch mehrere Tabellen, Annotationen, Leerzeilen) -> [(epoch_s, float|None)] sortiert."""
    out, kopf = [], None
    for zeile in csv.reader(io.StringIO(text)):
        if not zeile or (zeile[0].startswith('#')) or all(not x for x in zeile):
            kopf = None if not zeile or all(not x for x in zeile) else kopf
            continue
        if '_time' in zeile and '_value' in zeile:
            kopf = {n: i for i, n in enumerate(zeile)}
            continue
        if kopf is None:
            continue
        t = dt.datetime.fromisoformat(zeile[kopf['_time']].replace('Z', '+00:00')).timestamp()
        v = zeile[kopf['_value']]
        out.append((t, float(v) if v not in ('', 'null') else None))
    out.sort()
    return out


def pl_serie(cfg, oid, tage=None):
    """REIHEN_V1: 1-min-Mittel ueber die eine Lese-Stelle basis/reihen.py (Schalter QUELLE dort; 'influx' = die Abfrage bis V32)."""
    from basis import reihen as basis_reihen   # REIHEN_V1
    return pl_csv_lesen(basis_reihen.mittel_1m(cfg, oid, tage or PL['tage'], PL['bucket']))


def pl_laeufe(serie, p=PL):
    """1-min-Reihe [(t_ende_s, W)] -> Laeufe [{start, minuten[W], kwh}] (Regeln im Kopf)."""
    pts = [(t, w) for t, w in serie if w is not None]
    aktiv = [i for i, (_t, w) in enumerate(pts) if w > p['an_w']]
    gruppen, g = [], []
    for i in aktiv:
        if g and (pts[i][0] - pts[g[-1]][0]) > (p['luecke_min'] + 1) * 60:
            gruppen.append(g)
            g = []
        g.append(i)
    if g:
        gruppen.append(g)
    out = []
    for g in gruppen:
        a, b = g[0], g[-1]
        w = [x for _t, x in pts[a:b + 1]]
        dauer = (pts[b][0] - pts[a][0]) / 60 + 1
        kwh = sum(w) / 60000.0
        if p['min_dauer_min'] <= dauer <= p['max_dauer_min'] and kwh >= p['min_kwh'] and len(w) == int(round(dauer)):
            out.append({'start': pts[a][0] - 60, 'minuten': w, 'kwh': kwh})
    return out


def pl_profil_15(minuten):
    return [sum(minuten[k:k + 15]) / len(minuten[k:k + 15]) for k in range(0, len(minuten), 15)]


def pl_typischer(lf):
    med = statistics.median(l['kwh'] for l in lf)
    return min(lf, key=lambda l: (round(abs(l['kwh'] - med), 6), -l['start'])), med   # gerundet: Gleichstand ist sonst Gleitkomma-Zufall


def pl_iso(t):
    return dt.datetime.fromtimestamp(t).astimezone().isoformat(timespec='minutes')


def pl_baue(daten, jetzt=None, p=PL):
    """{Name: (oid, [Laeufe])} -> Datei-Inhalt (dict) + Status."""
    geraete, n_ges, leer = {}, 0, []
    for name, (oid, lf) in daten.items():
        if not lf:
            geraete[name] = {'programme': {}, 'quelle': 'sensor.' + oid, 'hinweis': 'keine Laeufe im Fenster'}
            leer.append(name)
            continue
        t, med = pl_typischer(lf)
        kw = [l['kwh'] for l in lf]
        dm = [len(l['minuten']) for l in lf]
        geraete[name] = {'quelle': 'sensor.' + oid, 'programme': {'gelernt': {
            'n_messungen': len(lf), 'energie_kwh': round(t['kwh'], 4), 'dauer_min': float(len(t['minuten'])),
            'energie_median_kwh': round(med, 3), 'energie_min_kwh': round(min(kw), 3), 'energie_max_kwh': round(max(kw), 3),
            'dauer_median_min': float(statistics.median(dm)), 'typischer_lauf': pl_iso(t['start']),
            'profil_W': {'15': [round(x, 2) for x in pl_profil_15(t['minuten'])]},
            'laeufe': [[pl_iso(l['start']), round(l['kwh'], 3), len(l['minuten'])] for l in lf[-p['max_laeufe_in_datei']:]]}}}
        n_ges += len(lf)
    st = ('OK: %d Geraete, %d Laeufe' % (len(daten) - len(leer), n_ges)) + ((' . ohne Laeufe: ' + ', '.join(leer)) if leer else '')
    return {'version': VERSION + '/PROFILE_V1', 'stand': (jetzt or dt.datetime.now().astimezone()).isoformat(timespec='seconds'),
            'fenster_tage': p['tage'], 'regeln': {'an_w': p['an_w'], 'luecke_min': p['luecke_min'], 'min_dauer_min': p['min_dauer_min'],
                                                  'max_dauer_min': p['max_dauer_min'], 'min_kwh': p['min_kwh']},
            'status': st, 'geraete': geraete}, st


def pl_schreiben(inhalt, pfad):
    b = json.dumps(inhalt, ensure_ascii=True, indent=1, sort_keys=True).encode()
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(pfad), prefix='.gelernt_')
    with os.fdopen(fd, 'wb') as f:
        f.write(b)
    os.replace(tmp, pfad)
    zur = open(pfad, 'rb').read()
    return len(zur), hashlib.md5(zur).hexdigest(), zur == b


def pl_eintrag_vorher(pfad, name):
    """KALTSTART_MO_V1: hat die Datei des Profil-Lerners einen Eintrag fuer dieses Geraet (gleich, ob mit Programm)? Ein Geraet bekommt erst
    mit seinem ersten Punkt einen Eintrag; wer einen hat und keine Punkte mehr liefert, ist tot. Datei fehlt -> nein; unlesbar -> ja (nie
    still neu). Wirft nie."""
    if not os.path.exists(pfad):
        return False
    try:
        return name in (json.load(open(pfad)).get('geraete') or {})
    except Exception:
        return True


def param_profile(schreiben, still, pfad=None, cfg_pfad=None, holen=None, jetzt=None):
    """V8 PROFILE_V1 -> {'status', 'text', 'n', 'stand'}. Wirft bei Influx- oder Schreibfehlern (lauf() faengt: FEHLER, die alte
    Datei bleibt stehen). Ohne schreiben: rechnen und zeigen, nichts schreiben."""
    pfad = pfad or HAUS['gelernt_pfad']
    if holen is None:
        cfg = pl_cfg(cfg_pfad)   # CFG_NUR_INFLUX_V1
        holen = lambda oid: pl_serie(cfg, oid)
    daten = {}
    ohne = []
    neu_ = []   # KALTSTART_MO_V1
    for name, oid in pl_geraete(ohne):   # VERBRAUCHER_LISTE_V1 (V25)
        s = holen(oid)
        if not s and pl_eintrag_vorher(pfad, name):   # KALTSTART_MO_V1: mit Eintrag und jetzt ohne Punkte = tote Quelle, FEHLER wie vorher
            raise RuntimeError('Influx liefert fuer %s KEINE Punkte (entity_id/_measurement pruefen)' % oid)
        if not s:   # KALTSTART_MO_V1: ohne Eintrag und ohne Punkt -- neu am Standort, bekommt keinen Eintrag
            neu_.append(oid)
            continue
        daten[name] = (oid, pl_laeufe(s))
    inhalt, st = pl_baue(daten, jetzt)
    if neu_:   # KALTSTART_MO_V1: ZU WENIG statt FEHLER
        st = 'ZU WENIG: noch keine Punkte in Influx fuer %s (neu am Standort; sonst entity_id/_measurement pruefen) . %s' % (', '.join(neu_), st)
    if ohne:   # VERBRAUCHER_LISTE_V1 (Nachkorrektur Zweitpruefer): FEHLER zaehlt im Kern-Status; die anderen Geraete lernen weiter (die Datei wird geschrieben)
        st = 'FEHLER: Verbraucher mit name ohne Rolle w (nicht gelernt): %s . %s' % (', '.join(ohne), st)
    txt = st
    if schreiben and neu_ and not daten:   # KALTSTART_MO_V1: kein Geraet mit einem Punkt -- keine Datei (param_haushalt meldet dann ZU WENIG,
        txt = '%s . nicht geschrieben (noch kein Geraet mit Punkten)' % st   # statt mit den Startwerten von Referenzstandort eine Erwartung zu rechnen)
    elif schreiben:
        n, m, gleich = pl_schreiben(inhalt, pfad)
        if not gleich:
            raise RuntimeError('%s zurueckgelesen UNGLEICH' % os.path.basename(pfad))
        txt = '%s . geschrieben %d B' % (st, n)
    return {'status': 'OK' if st.startswith('OK') else st, 'text': txt,
            'n': sum(len(lf) for _o, lf in daten.values()), 'stand': inhalt['stand']}


# LERN_AUSNAHME_V1 (22.12.2026, Nutzer 22.12. 11:29: einen Tag oder ein Geraet vom Lernen ausnehmen und das zuruecknehmen). Der Motor schreibt
# ~/verteiler/lern_ausnahmen.json (POST /api/v1/lernen); der Ordner verteiler/ ist der eine, den Planer und Kern beide sehen. Ein Fall, dessen datum auf
# einen ausgenommenen Tag faellt, zaehlt in keinem Lerner (ergebnis, ergebnis_zensiert, Nachlauf); ein ausgenommenes Geraet wird nicht mehr erwartet.
# Die Zeugen-Dateien bleiben, wie sie sind: nimmt der Nutzer die Ausnahme zurueck, zaehlt der Fall wieder. Eine Buchung bleibt immer im Plan.
AUSNAHME_DATEI = os.path.join(HOME, 'verteiler', 'lern_ausnahmen.json')
AUSNAHME = {'tage': set(), 'geraete': set(), 'werte': {}, 'ns': None}   # je Lauf gesetzt (ausnahmen_setzen)

def ausnahmen_setzen(pfad=None):
    """liest die Ausnahmen in AUSNAHME; fehlt die Datei oder ist sie kaputt: keine. Wirft nie."""
    AUSNAHME['ns'] = None
    try:
        AUSNAHME['ns'] = os.lstat(pfad or AUSNAHME_DATEI).st_mtime_ns   # vor dem Lesen: die App vergleicht sie und rechnet nach, was waehrend des Laufs kam
        with open(pfad or AUSNAHME_DATEI, encoding='utf-8') as fh:
            d = json.load(fh)
        if d.get('fassung') != 'LERN_AUSNAHME_V1':
            raise ValueError
        AUSNAHME['tage'], AUSNAHME['geraete'] = {str(x) for x in d.get('tage') or ()}, {str(x) for x in d.get('geraete') or ()}
        AUSNAHME['werte'] = d['werte'] if isinstance(d.get('werte'), dict) else {}   # LERN_AUS_V1
    except Exception:
        AUSNAHME['tage'], AUSNAHME['geraete'], AUSNAHME['werte'] = set(), set(), {}
    return AUSNAHME

def lernen_anhalten(par):
    """LERN_AUS_V1 (22.12.2026, BAU_2026-12-84 Regel 10): Lernwerte, die der Mensch angehalten hat (Karte "Was die App gelernt hat"), gelten nicht: wert None und ein
    Status ohne OK, dann rechnet jeder Leser mit seinem Rueckfallwert. Gemessen wird weiter; was gelernt waere, steht in 'gelernt'. Aendert par an Ort und Stelle."""
    for n, p_ in par.items():
        zeile = lernregel.LERNER.get(n, (None, None))[1]
        if isinstance(p_, dict) and zeile in lernregel.ANHALTEN and n != 'heizbedarf' and lernregel.lern_aus(AUSNAHME['werte'], zeile) and p_.get('wert') is not None:
            p_.update({'gelernt': p_['wert'], 'wert': None, 'status': lernregel.AUS_STATUS})   # heizbedarf haelt heizlerner.auswerten() selbst an
    return par

def ausgenommen(z):
    """faellt der Fall z (datum = Tag oder Zeit des Beginns) auf einen ausgenommenen Tag?"""
    return bool(AUSNAHME['tage']) and str(z.get('datum'))[:10] in AUSNAHME['tage']

def ausnahme_fenster():
    """-> [(von, bis)] der ausgenommenen Tage (Ortszeit), fuer Lerner auf Reihen."""
    out = []
    for x in sorted(AUSNAHME['tage']):
        try:
            tag = dt.date.fromisoformat(x)
        except ValueError:
            continue
        out.append((wand(tag, 0), wand(tag + dt.timedelta(days=1), 0)))
    return out


# ---------------- das eine Muster ----------------
def ergebnis(zeilen, lo, hi, feld='faktor', n_min=None):
    """zeilen: Dicts mit datum, <feld>, gueltig -> {wert, status, n, median, spanne, faelle}. Rein, testbar."""
    g = sorted((z for z in zeilen if str(z.get('gueltig')) == '1' and z.get(feld) not in (None, '') and not ausgenommen(z)),   # LERN_AUSNAHME_V1
               key=lambda z: z['datum'], reverse=True)[:MUSTER['n_ziel']]
    ws = [float(z[feld]) for z in g]
    r = {'n': len(ws), 'faelle': [{'datum': z['datum'], feld: round(float(z[feld]), 4)} for z in g]}
    n_min = n_min or MUSTER['n_min']   # PLATZ_REST_V1: ein Parameter darf weniger verlangen, wenn sein Leser klemmt
    if len(ws) < n_min:
        r.update({'wert': None, 'status': 'ZU WENIG: %d gueltige Faelle (mind. %d)' % (len(ws), n_min)})
        return r
    m = statistics.median(ws); k = min(hi, max(lo, m))
    r.update({'wert': round(k, 4), 'median': round(m, 4), 'spanne': [round(min(ws), 4), round(max(ws), 4)],
              'status': 'OK' if k == m else 'OK (geklemmt: Median %.3f ausserhalb %.2f..%.2f)' % (m, lo, hi)})
    return r


def km_median(werte):
    """DECKE_ZENSIERT_V1: werte [(x, zensiert)] -> (Median | None, Untergrenze). Kaplan-Meier fuer rechts-zensierte Werte (zensiert: wahrer Wert >= x;
    bei gleichem x steht ein zensierter Wert noch im Risiko). Median = kleinster Ereigniswert t mit S(t) <= 0,5; steht S dort genau auf 0,5, die Mitte
    zwischen t und dem naechsten Ereignis darueber -- ohne Zensur ist das statistics.median; ohne Ereignis darueber gilt er als nicht bestimmt (Zweitpruefer
    Paket 17 SOLL 7: die kleinste Zensurgrenze darueber konnte ein alter, niedriger Decke-Stopp sein -- ein neuer Decke-Stopp senkte den Wert).
    Nicht bestimmt (S bleibt ueber 0,5) -> (None, groesster Wert: eine Zensurgrenze, Untergrenze des Medians). Rein."""
    xs = sorted(werte, key=lambda w: (w[0], w[1]))
    n = len(xs)
    S = 1.0
    i = 0
    while i < n:
        t = xs[i][0]
        j = i
        while j < n and xs[j][0] == t:
            j += 1
        d = sum(1 for w in xs[i:j] if not w[1])
        if d:
            S *= 1.0 - d / float(n - i)
            if S <= 0.5 + 1e-9:
                if abs(S - 0.5) <= 1e-9:
                    ev = [w[0] for w in xs[j:] if not w[1]]
                    zs = [w[0] for w in xs[j:] if w[1]]
                    if ev:
                        return (t + ev[0]) / 2.0, t
                    if zs:   # DECKE_ZENSIERT_V1 (Zweitpruefer Paket 17 SOLL 7): genau 0,5 ohne Ereignis darueber -- nicht bestimmt, die groesste Zensurgrenze
                        return None, max(zs)
                    return t, t
                return t, t
        i = j
    return None, (xs[-1][0] if xs else None)


def zensierte_faelle(stopps, klausel=None):
    """DECKE_ZENSIERT_V1: Stopps (Zeilen KOPF_STOPP, aus stopps.csv oder bewerte_stopp) -> [{datum, puffer_kwh, gueltig 1, zensiert True}] fuer jeden
    harten Stopp an der Decke des Plans: Klausel decke_plan, Verdichter beim Stopp an, Dreiklang lesbar. Rein."""
    kl = klausel or DECKE_KLAUSEL
    out = []
    for z in stopps or []:
        if kl not in str(z.get('klauseln') or '').split('|') or str(z.get('verdichter')) != 'on':
            continue
        try:
            c = float(z.get('puffer_kwh'))
        except (TypeError, ValueError):
            continue
        if not math.isfinite(c):
            continue
        out.append({'datum': str(z.get('datum')), 'puffer_kwh': c, 'gueltig': 1, 'zensiert': True})
    return out


def ergebnis_zensiert(zeilen, zensiert, lo, hi, feld='puffer_kwh'):
    """DECKE_ZENSIERT_V1: wie ergebnis(), dazu die zensierten Faelle (zensierte_faelle). Die juengsten n_ziel aus beiden (nach Zeit); ist keiner davon
    zensiert -> ergebnis(zeilen, ...) Byte fuer Byte. Sonst Kaplan-Meier (km_median), Klemme wie ergebnis(). Rein, testbar."""
    def zt(z):
        try:
            return dt.datetime.fromisoformat(str(z['datum']))
        except (KeyError, TypeError, ValueError):
            return None
    g = [(zt(z), float(z[feld]), False, z['datum']) for z in zeilen if str(z.get('gueltig')) == '1' and z.get(feld) not in (None, '') and zt(z) is not None and not ausgenommen(z)]
    g += [(zt(z), float(z[feld]), True, z['datum']) for z in (zensiert or []) if zt(z) is not None and not ausgenommen(z)]
    g = sorted(g, key=lambda x: x[0], reverse=True)[:MUSTER['n_ziel']]
    if not any(x[2] for x in g):
        return ergebnis(zeilen, lo, hi, feld)
    nz = sum(1 for x in g if x[2])
    r = {'n': len(g), 'zensiert': nz,
         'faelle': [dict({'datum': x[3], feld: round(x[1], 4)}, **({'zensiert': True} if x[2] else {})) for x in g]}
    if len(g) < MUSTER['n_min']:
        r.update({'wert': None, 'status': 'ZU WENIG: %d gueltige Faelle (mind. %d, davon %d an der Decke)' % (len(g), MUSTER['n_min'], nz)})
        return r
    m, unten = km_median([(x[1], x[2]) for x in g])
    ws = [x[1] for x in g]
    b = m if m is not None else unten
    k = min(hi, max(lo, b))
    z_ = 'zensiert: %d von %d an der Decke%s' % (nz, len(g), '' if m is not None else ', Median nicht bestimmt -- Untergrenze %.1f' % unten)
    r.update({'wert': round(k, 4), 'median': round(m, 4) if m is not None else None, 'untergrenze': round(unten, 4),
              'spanne': [round(min(ws), 4), round(max(ws), 4)],
              'status': ('OK (%s)' % z_) if k == b else 'OK (geklemmt: %.3f ausserhalb %.2f..%.2f; %s)' % (b, lo, hi, z_)})
    return r


def bewerte_ef(s0, s1, haus, netz, d2, kap, p=PARAMETER['entlade_faktor'], ex=0.0):
    """Entladefaktor einer Nacht -> (kwh_je_pkt|None, faktor|None, gueltig 0/1, grund). Rein, testbar."""
    if s0 is None or s1 is None:
        return None, None, 0, 'SoC fehlt'
    if kap is None or kap <= 0:
        return None, None, 0, 'Kapazitaet fehlt'
    hub = s0 - s1
    if hub <= p['hub_min_pkt']:
        return None, None, 0, 'Hub %.1f Punkte zu klein' % hub
    q = (haus - netz - d2) / hub
    f = q * 100.0 / kap
    if netz >= p['netz_max_kwh']:
        return q, f, 0, 'Netz %.2f kWh -- der Akku war nicht allein' % netz
    if s1 <= p['ende_min_pct']:
        return q, f, 0, 'Ende %.1f %% -- unteres Ende springt' % s1
    if q * hub < p['stumm_kwh']:   # AKKU_GEGENPROBE_V1: der Ladestand faellt, am Haus kommt nichts an -- sonst lernte die App hier 0 und der Plan rechnete mit der Untergrenze
        return q, f, 0, 'laut Zaehlern kam nichts heraus (%.2f kWh) -- misst jemand das Entladen des Akkus?' % (q * hub)
    if ex >= p['export_max_kwh']:
        return q, f, 0, 'Einspeisung %.2f kWh -- der Akku gab auch ins Netz' % ex
    return q, f, 1, 'OK'


def ef_angabe(zeilen, kap, p=PARAMETER['entlade_faktor']):
    """AKKU_GEGENPROBE_V1: die gespeicherten Faelle, wie sie heute gelten. (1) Hat der Mensch die Groesse geaendert, ist entweder die Zahl berichtigt (derselbe Akku: der
    Faktor von damals ist falsch, die kWh je Punkt stimmen) oder der Akku ein anderer (der Faktor von damals stimmt). Es gilt, was naeher an 0,9 liegt. Bis 2 %
    Unterschied dieselbe Zeile. (2) Eine Nacht, in der nichts herauskam, zaehlt auch dann nicht, wenn sie vor dieser Regel gespeichert wurde. Rein."""
    out = []
    for z in zeilen:
        q, k, f, e = _f(z.get('kwh_je_pkt')), _f(z.get('kap_kwh')), _f(z.get('faktor')), [_f(z.get(x)) for x in ('haus_kwh', 'netz_kwh', 'delta_kwh')]
        if None not in e and str(z.get('gueltig')) == '1' and e[0] - e[1] - e[2] < p['stumm_kwh']:
            z = dict(z, gueltig=0)
        if None not in (q, k, f) and kap is not None and kap > 0 and abs(k - kap) > 0.02 * kap and abs(q * 100.0 / kap - 0.9) < abs(f - 0.9):
            z = dict(z, faktor=round(q * 100.0 / kap, 4))
        out.append(z)
    return out


def ef_messung(zeilen, kap, heute, p=PARAMETER['entlade_faktor']):
    """AKKU_GEGENPROBE_V1: -> {'akku_kwh': was der volle Akku am Haus gemessen hergibt, 'angabe': passt | zu_gross | zu_klein} oder {} (noch zu wenig). Nicht der Median der
    Faktoren: manche Anzeige springt in 5 Punkten, dann liegt eine kleine Nacht weit daneben, und die Naechte unter hub_min_pkt fehlten einseitig. Hier zaehlen
    zusammen, Summe der kWh durch Summe der Punkte: gueltige Naechte und die mit kleinem Hub, solange der Ladestand nicht einfach steht (Haus verbraucht ueber
    angabe_steht der Groesse). Nur Naechte mit der heutigen Angabe (sonst urteilte sie ueber den alten Akku) und ohne Zusatzakku. Das Urteil muss auch ohne die Nacht mit den
    meisten kWh und ohne die mit den meisten Punkten stehen (ein kaputter Wert). 'zu_gross' erst ab angabe_kwh je Nacht: bei winziger Last frisst der Wechselrichter
    selbst fast die Haelfte. Aelter als angabe_tage zaehlt nichts. Rein."""
    F = []
    for z in sorted(zeilen, key=lambda z: str(z.get('datum')), reverse=True):
        if str(z.get('datum')) < (heute - dt.timedelta(days=p['angabe_tage'])).isoformat():
            break
        s0, s1, haus, netz, d2, k = (_f(z.get(x)) for x in ('soc_start', 'soc_ende', 'haus_kwh', 'netz_kwh', 'delta_kwh', 'kap_kwh'))
        if None in (s0, s1, haus, netz, d2, k) or not kap or abs(k - kap) > 0.02 * kap or abs(d2) >= p['netz_max_kwh'] or ausgenommen(z):
            continue
        e, h = haus - netz - d2, s0 - s1
        klein = str(z.get('grund')).startswith('Hub ') and netz < p['netz_max_kwh'] and s1 > p['ende_min_pct'] and e <= p['angabe_steht'] * kap
        if klein or str(z.get('gueltig')) == '1' and e >= p['stumm_kwh']:
            F.append((e, h))
        if len(F) >= p['angabe_naechte'][1]:
            break
    if len(F) < p['angabe_naechte'][0] or sum(h for _e, h in F) < p['angabe_pkt']:
        return {}
    g = lambda G: sum(e for e, _h in G) * 100.0 / kap / max(1e-9, sum(h for _e, h in G))
    G = [g(F)] + [g([x for i, x in enumerate(F) if i != max(range(len(F)), key=lambda i: F[i][j])]) for j in (0, 1)]
    lo, hi = p['angabe']
    u = 'zu_gross' if max(G) < lo else 'zu_klein' if min(G) > hi else 'passt'
    return {} if u == 'zu_gross' and sum(e for e, _h in F) < p['angabe_kwh'] * len(F) else {'akku_kwh': round(kap * G[0], 1), 'angabe': u}


# ---------------- Zugriff ----------------
class HA:
    def __init__(self):
        u = os.environ['HASS_URL'].rstrip('/')
        self.u = u[:-4] if u.endswith('/api') else u
        self.k = {'Authorization': 'Bearer ' + os.environ['HASS_TOKEN'], 'Content-Type': 'application/json'}
    zeit_s = 120.0   # so lange darf eine Abfrage haengen; ZgHoler kuerzt es auf den Rest seiner Frist
    def get(self, p):
        return json.load(ur.urlopen(ur.Request(self.u + p, headers=dict(self.k, **{'X-Lesetor-Letzt': '0'})), timeout=self.zeit_s))   # AUSSETZER_V1: nur die zweite Frage, gelernt wird nie aus dem letzten Zustand
    def post(self, p, d):
        ur.urlopen(ur.Request(self.u + p, data=json.dumps(d).encode(), headers=self.k, method='POST'), timeout=30).read()
    def delete(self, p):
        ur.urlopen(ur.Request(self.u + p, headers=self.k, method='DELETE'), timeout=30).read()


def _f(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def reihe(ha, e, a, b):
    if e in _OHNE:   # LERNER_DING_V1: die Rolle eines Dings, das es am Standort nicht gibt -- Ruhezustand oder leer, ohne HA
        return _OHNE[e](a)
    e = _VORLAGE_ERSATZ.get(e, (e,))[0]   # VORLAGE_ERSATZ_MO_V1 (e0112f): erklaert fehlende Vorlage -> der Rechner
    z = lambda t: up.quote(t.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ'))
    h = ha.get('/api/history/period/%s?filter_entity_id=%s&end_time=%s&minimal_response&no_attributes' % (z(a), e, z(b)))
    return basis_anlage.umkehren_reihe(e, [(max(fest(dt.datetime.fromisoformat(x['last_changed'])), fest(a)), x['state']) for x in (h[0] if h else [])])   # M12_NACHT_V1; UMKEHREN_V1 (ANLAGE_V8): umgekehrte Messwandler des Standorts -- hier, wo die Werte hereinkommen


def integ(r, a, b, fak, vz=1):
    """Integral der Stufen in kWh; vz=1 positiver, vz=-1 negativer Teil."""
    w = 0.0
    for (t, v), (n, _) in zip(r, r[1:] + [(b, None)]):
        x = _f(v)
        if x is not None:
            w += max(vz * x * fak, 0.0) * (n - t).total_seconds() / 3.6e6
    return w


class Mess:
    def __init__(self, ha):
        self.ha = ha; self._fak = {}
    def fak(self, e):
        if e in _OHNE:   # LERNER_DING_V1: kein Ding, keine Frage nach der Einheit
            return 1.0
        e = _VORLAGE_ERSATZ.get(e, (e,))[0]   # VORLAGE_ERSATZ_MO_V1 (e0112f): die Einheit des Rechners
        if e not in self._fak:
            try:
                self._fak[e] = 1000.0 if self.ha.get('/api/states/' + e)['attributes'].get('unit_of_measurement') == 'kW' else 1.0
            except Exception:
                self._fak[e] = 1.0   # Einheit unlesbar -> W; eine fehlende Entity liefert ohnehin keine Historie
        return self._fak[e]
    def kwh(self, e, a, b, vz=1):
        return integ(reihe(self.ha, e, a, b), a, b, self.fak(e), vz)
    def blind_h(self, e, a, b):
        """Stunden in [a, b], in denen e keine Zahl zeigte (unavailable, unknown) oder gar nichts im Verlauf steht"""
        r = reihe(self.ha, e, a, b)
        return (b - a).total_seconds() / 3600.0 - sum((n - t).total_seconds() for (t, v), (n, _) in zip(r, r[1:] + [(b, None)]) if _f(v) is not None) / 3600.0
    def wert_bei(self, e, t):
        r = [_f(v) for _, v in reihe(self.ha, e, t - dt.timedelta(minutes=30), t) if _f(v) is not None]
        return r[-1] if r else None
    def minimum(self, e, a, b):
        r = [(_f(v), t) for t, v in reihe(self.ha, e, a, b) if _f(v) is not None]
        return min(r) if r else (None, None)


# ---------------- Parameter entlade_faktor ----------------
def messe_ef(m, tag, kap, p=PARAMETER['entlade_faktor']):
    a = wand(tag, p['start_h']); b = fest(a + dt.timedelta(hours=p['dauer_h']))   # M12_NACHT_V1
    s0, s1 = m.wert_bei(E_SOC, a), m.wert_bei(E_SOC, b)
    haus, netz, d2 = m.kwh(E_HAUS, a, b), m.kwh(E_NETZ, a, b), m.kwh(E_D2, a, b)
    q, f, ok, grund = bewerte_ef(s0, s1, haus, netz, d2, kap, p, m.kwh(E_NETZ, a, b, -1))   # AKKU_GEGENPROBE_V1: vz -1 = was ins Netz ging
    if ok or grund.startswith('Hub '):   # ein Wert ohne Zahl zaehlte als 'kein Bezug' bzw. 'kein Verbrauch'
        tot = [n for e, n in ((E_NETZ, 'Netz'), (E_HAUS, 'Hausverbrauch')) if m.blind_h(e, a, b) > p['blind_h']]
        ok, grund = (0, '%s zeitweise nicht gemessen' % ' und '.join(tot)) if tot else (ok, grund)
    r = lambda x: '' if x is None else round(x, 4)
    return {'datum': tag.isoformat(), 'soc_start': r(s0), 'soc_ende': r(s1), 'haus_kwh': r(haus), 'netz_kwh': r(netz),
            'delta_kwh': r(d2), 'kwh_je_pkt': r(q), 'kap_kwh': r(kap), 'faktor': r(f), 'gueltig': ok, 'grund': grund}


def lese_csv(pf, sep=','):
    if not os.path.exists(pf):
        return []
    with open(pf, newline='') as fh:
        return list(csv.DictReader(fh, delimiter=sep))


class Messreihe:
    """MESSREIHE_V1 (S6, 17.10.2026): eine Reihe ~/modell/<name>.csv -- je Fall eine Zeile, die Reihe waechst nur am Ende.
    alt = die Zeilen, da = die schon gerechneten Daten (eine Zeile mit diesem 'datum' wird nicht neu gerechnet; eine Zeile darf
    da selbst einschraenken). zeige() druckt die neuen Faelle (fmt -> Text oder None = still), schreibe() haengt sie an (Kopf nur
    bei neuer Datei). Die Regeln des Musters (gueltig, Median der juengsten 14, Schranken) rechnet ergebnis()."""
    def __init__(self, pf, kopf):
        self.pf, self.kopf = pf, kopf
        self.alt = lese_csv(pf)
        self.da = {z['datum'] for z in self.alt}

    def zeige(self, neu, still, fmt):
        if not still:
            for z in neu:
                s_ = fmt(z)
                if s_ is not None:
                    print(s_)

    def schreibe(self, neu, schreiben):
        if schreiben and neu:
            os.makedirs(os.path.dirname(self.pf), exist_ok=True); erst = not os.path.exists(self.pf) or not os.path.getsize(self.pf)
            with open(self.pf, 'a', newline='') as fh:
                if not erst:   # eine abgerissene letzte Zeile verschmilzt nicht mit der neuen
                    with open(self.pf, 'rb') as fa:
                        fa.seek(-1, 2)
                        if fa.read(1) != b'\n': fh.write('\r\n')
                w = csv.DictWriter(fh, fieldnames=self.kopf)
                if erst: w.writeheader()
                for z in neu: w.writerow(z)


def param_ef(m, jetzt, kap, schreiben, still):
    p = PARAMETER['entlade_faktor']; pf = os.path.join(DIR, 'entlade_faktor.csv')
    if schreiben and not os.path.exists(pf) and os.path.exists(p['alt_csv']):   # Umzug aus akku_faktor.py
        os.makedirs(DIR, exist_ok=True); shutil.copy2(p['alt_csv'], pf)
    mr = Messreihe(pf, KOPF_EF)
    if not mr.alt:   # Umzug aus akku_faktor.py: ohne eigene Reihe die alte lesen
        mr.alt = lese_csv(p['alt_csv']); mr.da = {z['datum'] for z in mr.alt}
    alt, da = mr.alt, mr.da
    neu = []
    for i in range(p['tage_zurueck'], 0, -1):
        tag = (jetzt - dt.timedelta(days=i)).date()
        a = wand(tag, p['start_h'])   # M12_NACHT_V1
        if tag.isoformat() in da or a + dt.timedelta(hours=p['dauer_h']) > jetzt - dt.timedelta(minutes=10):
            continue
        neu.append(messe_ef(m, tag, kap, p))
    r = ergebnis(ef_angabe(alt + neu, kap), p['lo'], p['hi'])
    r.update(ef_messung(alt + neu, kap, jetzt.date(), p))   # AKKU_GEGENPROBE_V1 -- Leser: basis/lernkarte.py
    r.update({'kap_kwh': kap, 'neu': len(neu), 'stand': jetzt.isoformat(timespec='seconds'),
              'text': 'Entladefaktor %s (n %d%s) -- Kapazitaet %s -> wirksam %s kWh' % (
                  r['wert'], r['n'], ', Spanne %s-%s' % tuple(r['spanne']) if r.get('spanne') else '', kap,
                  round(kap * r['wert'], 2) if r['wert'] and kap else '-')})
    mr.zeige(neu, still, lambda z: '  %s  %6s -> %6s  Haus %6s  Netz %6s  Delta %6s  kWh/Pkt %6s  Faktor %6s  %s' % (
        z['datum'], z['soc_start'], z['soc_ende'], z['haus_kwh'], z['netz_kwh'], z['delta_kwh'], z['kwh_je_pkt'], z['faktor'], z['grund']))
    mr.schreibe(neu, schreiben)
    return r


# ---------------- V2: Satt-Punkt der WPM (Lauf-Lerner) und Laufbilanz ----------------
def stufen(r):
    """History-Reihe -> nur echte Wechsel [(t, state)] (die Abfrage wiederholt den Anfangszustand)."""
    out = []
    for t, v in r:
        if not out or out[-1][1] != v:
            out.append((t, v))
    return out


def wert_an(r, t):
    """Stufenwert zur Zeit t (letzter Stempel <= t) oder None. r nach Zeit sortiert."""
    i = bisect.bisect_right([x[0] for x in r], t) - 1
    return r[i][1] if i >= 0 else None


def max_in(r, a, b):
    """groesster Zahlenwert, der in [a, b] galt (der bei a stehende Wert zaehlt mit)."""
    w = [_f(wert_an(r, a))] + [_f(v) for t, v in r if a < t <= b]
    w = [x for x in w if x is not None]
    return max(w) if w else None


def _r(x, n=2):
    return '' if x is None else round(x, n)


def satt_faelle(R, a, b, p=SATT):
    """R: {entity: [(t, state)]}. Jeder Verdichter-Aus in [a, b], bei dem SG4 an war und mindestens sg4_nach_s an blieb
    (die WPM hat selbst abgeschaltet), wird eine Zeile KOPF_SATT. Gueltig: Lauf >= lauf_min, Ruecklauf >= rl_min_c,
    Ruecklauf und unten lesbar. Rein, testbar."""
    vd, sg = stufen(R.get(E_VD, [])), stufen(R.get(E_SG4, []))
    out, an = [], None
    for t, v in vd:
        if v == 'on':
            an = t
            continue
        t_an, an = an, None
        if v != 'off' or t_an is None or not (a <= t <= b):
            continue
        s_vor = wert_an(sg, t - dt.timedelta(seconds=1))
        s_nach = [x for x in sg if t < x[0] <= t + dt.timedelta(seconds=p['sg4_nach_s'])]
        if s_vor != 'on' or any(x[1] != 'on' for x in s_nach):
            continue   # SG4 war aus oder ging gleich danach aus: unser Stopp, kein Satt-Fall
        w0, tv = t - dt.timedelta(minutes=p['fenster_min']), t - dt.timedelta(seconds=30)
        rl, pb = max_in(R.get(E_RL, []), w0, t), max_in(R.get(E_PB, []), w0, t)
        pz, dr, ta = (_f(wert_an(R.get(e, []), tv)) for e in (E_PZ, E_DREI, E_TA))
        lauf = (t - t_an).total_seconds() / 60.0
        if rl is None or pb is None:
            ok, g = 0, 'Ruecklauf oder unten unlesbar'
        elif lauf < p['lauf_min']:
            ok, g = 0, 'Lauf %.1f min -- zu kurz' % lauf
        elif rl < p['rl_min_c']:
            ok, g = 0, 'Ruecklauf %.1f < %.0f C -- Pause oder Stoerung, kein Satt-Punkt' % (rl, p['rl_min_c'])
        else:
            ok, g = 1, 'OK'
        out.append({'datum': t.isoformat(timespec='seconds'), 'verdichter_an': t_an.isoformat(timespec='seconds'),
                    'lauf_min': round(lauf, 1), 'ruecklauf_c': _r(rl), 'unten_c': _r(pb), 'ziel_wpm_c': _r(pz),
                    'puffer_kwh': _r(dr), 'aussen_c': _r(ta), 'gueltig': ok, 'grund': g})
    return out


def bewerte_stopp(z, R, satt, p=SATT):
    """z: Zeile aus laeufe.csv (start, ende, klauseln). satt: {'ruecklauf_c', 'puffer_kwh'} (gelernt oder None).
    -> Zeile KOPF_STOPP; Werte 5 s vor dem Stopp. Rein, testbar."""
    t0, t = dt.datetime.fromisoformat(z['start']), dt.datetime.fromisoformat(z['ende'])
    tx = t - dt.timedelta(seconds=5)
    vd = stufen(R.get(E_VD, []))
    zust = wert_an(vd, tx)
    lief = wert_an(vd, t0) == 'on' or any(v == 'on' for u, v in vd if t0 < u <= tx)
    rl, pb, pz, dr = (_f(wert_an(R.get(e, []), tx)) for e in (E_RL, E_PB, E_PZ, E_DREI))
    srl, spk = satt.get('ruecklauf_c'), satt.get('puffer_kwh')
    fehl = ''
    if zust == 'off':
        u = 'nach Satt' if lief else 'Verdichter lief nicht'
    elif zust != 'on' or rl is None:
        u = 'unklar: Verdichter oder Ruecklauf unlesbar'
    elif srl is None:
        u = 'unklar: Satt-Punkt nicht gelernt'
    elif rl >= srl - p['am_satt_k']:
        u = 'am Satt-Punkt'
    else:
        u = 'vor Satt'
        if spk is not None and dr is not None:
            fehl = round(max(0.0, spk - dr), 1)
    return {'datum': t.isoformat(timespec='seconds'), 'start': t0.isoformat(timespec='seconds'),
            'sitzung_min': round((t - t0).total_seconds() / 60.0), 'verdichter': zust or '', 'ruecklauf_c': _r(rl, 1),
            'unten_c': _r(pb, 1), 'ziel_wpm_c': _r(pz, 1), 'puffer_kwh': _r(dr, 1), 'klauseln': z.get('klauseln') or '',
            'urteil': u, 'fehl_kwh': fehl}


def laufbilanz(stopps, a, b):
    """Stopps mit Ende in [a, b) -> (status, text). PRUEFEN bei einem Stopp vor Satt durch die Ziel-Klausel (ziel oder
    ruecklauf, Div. 276); andere Gruende vor Satt (Netz, Akku, Prognose, Hand) stehen nur im Text. Rein, testbar."""
    s = sorted((x for x in stopps if a <= dt.datetime.fromisoformat(x['datum']) < b), key=lambda x: x['datum'])
    k = lambda x, d=1: ('%.*f' % (d, x)).replace('.', ',')
    tag = (b - dt.timedelta(hours=12)).strftime('%d.%m.')
    if not s:
        return 'OK (kein Lauf)', 'Laeufe %s: kein Stopp' % tag
    zn = lambda u: sum(1 for x in s if x['urteil'] == u)
    ziel = lambda x: bool(set(str(x.get('klauseln') or '').split('|')) & {'ziel', 'ruecklauf'})
    frueh = [x for x in s if x['urteil'] == 'vor Satt' and ziel(x)]
    sonst = [x for x in s if x['urteil'] == 'vor Satt' and not ziel(x)]
    fk = lambda x: (', %s kWh' % k(float(x['fehl_kwh']))) if str(x.get('fehl_kwh')) not in ('', 'None') else ''
    t = 'Laeufe %s: %d %s . am Satt-Punkt %d . nach Satt %d' % (tag, len(s), 'Stopp' if len(s) == 1 else 'Stopps', zn('am Satt-Punkt'), zn('nach Satt'))
    if frueh:
        t += ' . vor Satt am Ziel %d (%s)' % (len(frueh), '; '.join(x['datum'][11:16] + fk(x) for x in frueh))
    if sonst:
        t += ' . vor Satt aus anderem Grund %d (%s)' % (len(sonst), '; '.join('%s %s' % (x['datum'][11:16], x['klauseln'] or '-') for x in sonst))
    rest = len(s) - zn('am Satt-Punkt') - zn('nach Satt') - len(frueh) - len(sonst)
    if rest:
        t += ' . unklar %d' % rest
    if frueh:
        return 'PRUEFEN: Stopp vor Satt am Ziel %s' % ', '.join(x['datum'][11:16] for x in frueh), t
    return 'OK', t


def param_satt(m, jetzt, schreiben, still, laeufe_pfad=None):
    """Satt-Punkt lernen (satt.csv) und die Stopps bewerten (stopps.csv). -> (parameter, stopps_alle)."""
    p = SATT; a = jetzt - dt.timedelta(days=p['tage_zurueck'])
    R = {e: reihe(m.ha, e, a, jetzt) for e in (E_SG4, E_VD, E_RL, E_PB, E_PZ, E_DREI, E_TA)}
    ms, mp = Messreihe(os.path.join(DIR, 'satt.csv'), KOPF_SATT), Messreihe(os.path.join(DIR, 'stopps.csv'), KOPF_STOPP)
    alt = ms.alt
    neu = [z for z in satt_faelle(R, a, jetzt - dt.timedelta(minutes=5)) if z['datum'] not in ms.da]
    alle = alt + neu
    par = {}
    for feld, name in (('ruecklauf_c', 'satt_ruecklauf_c'), ('unten_c', 'satt_unten_c'), ('puffer_kwh', 'satt_puffer_kwh')):
        lo, hi = p['grenzen'][feld]
        r = ergebnis(alle, lo, hi, feld)
        r.update({'neu': len(neu), 'stand': jetzt.isoformat(timespec='seconds')})
        par[name] = r
    ok = lambda n: par[n]['wert'] if str(par[n]['status']).startswith('OK') else None
    satt = {'ruecklauf_c': ok('satt_ruecklauf_c'), 'puffer_kwh': ok('satt_puffer_kwh')}
    salt, sda = mp.alt, mp.da
    lz = lese_csv(laeufe_pfad or p['laeufe_csv'], ';')   # wp_laeufe.py schreibt mit Semikolon
    grenze = jetzt - dt.timedelta(minutes=10)
    sneu = []
    for z in lz:
        try:
            te = dt.datetime.fromisoformat(z['ende'])
        except (KeyError, TypeError, ValueError):
            continue
        if a <= te <= grenze and te.isoformat(timespec='seconds') not in sda:
            sneu.append(bewerte_stopp(z, R, satt))
    ms.zeige(neu, still, lambda z: '  satt %s  Lauf %5s min  Ruecklauf %5s  unten %5s  WPM-Ziel %5s  Puffer %6s kWh  %s' % (
        z['datum'][:16], z['lauf_min'], z['ruecklauf_c'], z['unten_c'], z['ziel_wpm_c'], z['puffer_kwh'], z['grund']))
    mp.zeige(sneu, still, lambda z: '  stopp %s  %3s min  Verdichter %-3s  Ruecklauf %5s  unten %5s  WPM-Ziel %5s  Puffer %6s  %-18s %-15s %s' % (
        z['datum'][:16], z['sitzung_min'], z['verdichter'], z['ruecklauf_c'], z['unten_c'], z['ziel_wpm_c'],
        z['puffer_kwh'], z['klauseln'] or '-', z['urteil'], ('fehlt %s kWh' % z['fehl_kwh']) if z['fehl_kwh'] != '' else ''))
    ms.schreibe(neu, schreiben)
    mp.schreibe(sneu, schreiben)
    if DECKE_ZENSIERT:   # DECKE_ZENSIERT_V1: die Decke lernt mit den Stopps an der Decke (zensiert); die Urteile oben rechnen mit dem Wert ohne sie
        lo, hi = p['grenzen']['puffer_kwh']
        r = ergebnis_zensiert(alle, zensierte_faelle(salt + sneu), lo, hi, 'puffer_kwh')
        r.update({'neu': len(neu), 'stand': jetzt.isoformat(timespec='seconds')})
        par['satt_puffer_kwh'] = r
    return par, salt + sneu, R


# ---------------- Zeit und Plan-Dateien ----------------
def _zeit(x):
    try:
        return dt.datetime.fromisoformat(str(x))
    except (TypeError, ValueError):
        return None


def plan_raum(start, verzeichnis=None, p=PLATZ_REST):
    """-> (raum-dict, plan_stand) aus der juengsten Plan-Datei vor dem Start, hoechstens plan_max_alter_min alt; sonst (None, None)."""
    pf = plan_datei(start, verzeichnis)
    if not pf:
        return None, None
    with open(pf) as fh:
        d = json.load(fh)
    st = _zeit(d.get('stand'))
    r = (d.get('attr') or {}).get('raum')
    if st is None or not isinstance(r, dict) or (start - st).total_seconds() / 60.0 > p['plan_max_alter_min']:
        return None, st
    return r, st


# ---------------- V11 PLATZ_REST_V1: Platz-Faktor am Satt-Rest der Verteiler-Bilanz ----------------
def _plan_lesen(pf):
    with open(pf) as fh:
        d = json.load(fh)
    r = (d.get('attr') or {}).get('raum')
    return _zeit(d.get('stand')), (r if isinstance(r, dict) else None)


def _plan_nach(t, bis, verzeichnis=None):
    """Plan-Dateien mit Stand in (t, bis], nach Zeit sortiert."""
    verzeichnis = verzeichnis or os.path.join(HOME, 'verteiler')
    a, b = 'plan_%s.json' % t.strftime('%Y%m%d_%H%M'), 'plan_%s.json' % bis.strftime('%Y%m%d_%H%M')
    return sorted(x for x in glob.glob(os.path.join(verzeichnis, 'plan_*.json')) if a < os.path.basename(x) <= b)


def rest_fall(start, ende, R, stopps, verzeichnis=None, p=PLATZ_REST):
    """Ein WP-Lauf -> Zeile KOPF_PLATZ_REST. Rein bis auf das Lesen der Plan-Dateien, testbar mit einem Ordner.
    gemessen = Plan-Platz vor dem Start - Rest der Bilanz am Verdichter-Aus + Rest nach dem Stopp-Reset."""
    z = {k: '' for k in KOPF_PLATZ_REST}; z['datum'] = start.isoformat(timespec='seconds'); z['gueltig'] = 0
    def raus(g):
        z['grund'] = g
        return z
    raum, pst = plan_raum(start, verzeichnis, p)
    plan = _f((raum or {}).get('raum_kwh')); z['plan_kwh'] = _r(plan); z['plan_stand'] = pst.isoformat(timespec='minutes') if pst else ''
    if raum is None:
        return raus('kein Plan vor dem Start (Plan-Datei fehlt oder aelter als %d min)' % p['plan_max_alter_min'])
    if 'Bilanz' not in str(raum.get('quelle') or ''):
        return raus('Plan-Platz nicht aus der Bilanz (%s)' % str(raum.get('quelle'))[:40])
    if plan is None or plan < p['plan_min_kwh']:
        return raus('Plan-Platz %s kWh < %.0f' % ('?' if plan is None else '%.1f' % plan, p['plan_min_kwh']))
    if p.get('ab'):   # PLATZ_AB_V1
        voll_ = _zeit(raum.get('voll_um'))
        if voll_ is None or voll_ < _zeit(p['ab']):
            return raus('Bilanz seit %s -- vor dem Waermeplan mit Pumpenmodell (%s)' % (str(raum.get('voll_um'))[:16], p['ab'][:10]))
    st = next((x for x in stopps if str(x.get('start', ''))[:19] == start.isoformat()[:19]), None)
    if st is None or st.get('urteil') not in p['urteil']:
        return raus('Stopp %s -- der Lauf endete nicht satt' % ((st or {}).get('urteil') or 'unbekannt'))
    vd = stufen(R.get(E_VD, []))
    offs = [t for t, v in vd if v == 'off' and start < t <= ende + dt.timedelta(minutes=5)]
    if not offs:
        return raus('Verdichter-Aus im Lauf fehlt')
    t_aus = offs[-1]; z['verdichter_aus'] = t_aus.isoformat(timespec='seconds')
    pf = plan_datei(t_aus, verzeichnis)
    rst, rr = _plan_lesen(pf) if pf else (None, None)
    if rst is None or rr is None or rst < start or (t_aus - rst).total_seconds() / 60.0 > p['rest_max_alter_min']:
        return raus('keine Plan-Datei im Lauf bis %d min vor dem Aus' % p['rest_max_alter_min'])
    z['rest_stand'] = rst.isoformat(timespec='minutes'); z['rest_kwh'] = _r(_f(rr.get('raum_kwh')))
    m_ = _PR_RATE.search(str(rr.get('quelle') or ''))
    if not rr.get('lauf') or m_ is None or _f(rr.get('raum_kwh')) is None:
        return raus('Bilanz am Aus nicht im Lauf (%s)' % str(rr.get('quelle'))[:40])
    ab, zu = float(m_.group(1)), float(m_.group(2))
    rest = _f(rr.get('raum_kwh')) + (ab - zu) * (t_aus - rst).total_seconds() / 3600.0; z['rest_aus_kwh'] = _r(rest)
    nach = None
    for f_ in _plan_nach(t_aus, t_aus + dt.timedelta(minutes=p['nach_max_min']), verzeichnis):
        _, rn = _plan_lesen(f_)
        if rn and str(rn.get('quelle') or '').startswith('Stopp erkannt'):
            nach = _f(rn.get('raum_kwh'))
            break
    if nach is None:
        return raus('kein Stopp-Reset der Bilanz bis %d min nach dem Aus' % p['nach_max_min'])
    z['rest_nach_kwh'] = _r(nach)
    gem = plan - rest + nach; z['gemessen_kwh'] = _r(gem)
    if gem <= 0:
        return raus('gemessen %.1f kWh <= 0' % gem)
    z['faktor'] = _r(gem / plan, 3); z['gueltig'] = 1
    return raus('OK')


def param_platz_rest(jetzt, R, stopps, schreiben, still, laeufe_pfad=None, verzeichnis=None, dirpfad=None, p=None):
    """PLATZ_REST_V1: Faelle (platz_rest.csv) -> Parameter platz_faktor (Muster wie alle, n_min aus PLATZ_REST)."""
    p = p or PLATZ_REST; mr = Messreihe(os.path.join(dirpfad or DIR, 'platz_rest.csv'), KOPF_PLATZ_REST)
    a = jetzt - dt.timedelta(days=SATT['tage_zurueck'])
    alt, da = mr.alt, mr.da
    neu = []
    for z in lese_csv(laeufe_pfad or SATT['laeufe_csv'], ';'):
        t0, t1 = _zeit(z.get('start')), _zeit(z.get('ende'))
        if t0 is None or t1 is None or not (a <= t0 and t1 <= nacht_ende(jetzt)) or t0.isoformat(timespec='seconds') in da:
            continue
        neu.append(rest_fall(t0, t1, R, stopps, verzeichnis, p))
    lo, hi = p['grenzen']
    r = ergebnis(alt + neu, lo, hi, 'faktor', n_min=p['n_min'])
    r.update({'neu': len(neu), 'stand': jetzt.isoformat(timespec='seconds'), 'leser': 'Verteiler V44 (PLATZ_FAKTOR_V1, klemmt 0,5..1,0)',
              'text': 'Platz-Faktor %s (n %d%s) -- echter Platz bis satt je kWh Plan-Platz, am Satt-Rest der Bilanz' % (
                  r['wert'], r['n'], ', Spanne %s-%s' % tuple(r['spanne']) if r.get('spanne') else '')})
    mr.zeige(neu, still, lambda z: '  platz %s  Plan %6s kWh  Rest am Aus %6s  nach Reset %5s  gemessen %6s  Faktor %6s  %s' % (
        z['datum'][:16], z['plan_kwh'], z['rest_aus_kwh'], z['rest_nach_kwh'], z['gemessen_kwh'], z['faktor'], z['grund']))
    mr.schreibe(neu, schreiben)
    return r


# ---------------- V4: Heizkreis-Waerme und Stehverlust (Beobachtung) ----------------
def werte_in(r, a, b):
    """Alle Werte, die in [a, b] galten (der bei a stehende zaehlt mit; fehlt die Reihe: [None])."""
    return [wert_an(r, a)] + [v for t, v in r if a < t <= b]


def minuten_mit(r, a, b, zustand):
    """Minuten in [a, b], in denen die Stufenreihe r den Zustand hatte."""
    s = [(a, wert_an(r, a))] + [(t, v) for t, v in r if a < t < b]
    return sum((n - t).total_seconds() / 60.0 for (t, v), (n, _) in zip(s, s[1:] + [(b, None)]) if v == zustand)


def hk_fall(R, a, b, p=HK, kappen=None):
    """HK_KAPPEN_V1: wie hk_roh; faellt unten vor dem Nachtende unter unten_min_c, endet das Fenster davor (ab kappen_min_h gueltig,
    sonst der Grund mit der Fensterlaenge). Die Grenze schuetzt weiter: im Fenster bleibt unten >= 27 C. Rein, testbar."""
    z = hk_roh(R, a, b, p)
    if not (True if kappen is None else kappen) or z['gueltig'] or 'Zaehlgrenze' not in z['grund']:
        return z
    tc = next((t for t, v in R.get(E_PFL[2], []) if a < t <= b and _f(v) is not None and _f(v) < p['unten_min_c']), None)
    if tc is None or _f(wert_an(R.get(E_PFL[2], []), a)) is None or _f(wert_an(R.get(E_PFL[2], []), a)) < p['unten_min_c']:
        z['grund'] += ' -- Fenster: unten schon am Anfang unter %.0f C' % p['unten_min_c']
        return z
    b2 = tc - dt.timedelta(seconds=1); h = (b2 - a).total_seconds() / 3600.0
    if h < p['kappen_min_h']:
        z['grund'] += ' -- Fenster bis %s nur %.1f h (mind. %.0f h)' % (tc.strftime('%H:%M'), h, p['kappen_min_h'])
        return z
    z2 = hk_roh(R, a, b2, p)
    z2['grund'] = ('OK (Fenster bis %s, %.1f h: dann unten unter %.0f C)' % (tc.strftime('%H:%M'), h, p['unten_min_c'])
                   if z2['gueltig'] else z2['grund'] + ' -- im Fenster bis %s' % tc.strftime('%H:%M'))
    return z2


def hk_roh(R, a, b, p=HK):
    """Eine Nacht [a, b] -> Zeile KOPF_HK. Ruhen WP, Solar, Holz und NG-Kreis, verliert der Puffer nur Stehverlust und Hauskreis:
    Pumpe 'Aus' -> Fall fuer K_STEH, 'Ein' -> Fall fuer den Hauskreis. dT in der Form der Fortschreibung: 23 + kWh/4,641
    (Mittel aus Anfang und Ende) minus T_BEZUG 20. Heizraum nur zur Ansicht. Fehlende Reihen gelten nie als 'aus'. Rein, testbar."""
    g = lambda e, t: _f(wert_an(R.get(e, []), t))
    e0, e1 = g(E_DREI, a), g(E_DREI, b)
    tb = [g(e, b) for e in E_PFL]
    h0, h1 = g(E_HR, a), g(E_HR, b)
    h = (b - a).total_seconds() / 3600.0; mitte = a + (b - a) / 2
    vl = [x for x in (g(E_VLH, a), g(E_VLH, mitte), g(E_VLH, b)) if x is not None]
    pz = set(werte_in(R.get(E_HKP, []), a, b))
    pumpe = 'Ein' if pz == {'Ein'} else 'Aus' if pz == {'Aus'} else 'wechselt'
    hr = (h0 + h1) / 2.0 if None not in (h0, h1) else None
    de = (e0 - e1) if None not in (e0, e1) else None
    tp = 23.0 + (e0 + e1) / 2.0 / p['kwh_je_k'] if de is not None else None
    dtk = (tp - p['t_bezug_c']) if tp is not None else None
    sg, vd = werte_in(R.get(E_SG4, []), a, b), werte_in(R.get(E_VD, []), a, b)
    kp = [_f(v) for v in werte_in(R.get(E_KP, []), a, b)]
    ab = [_f(v) for v in werte_in(R.get(E_ABG, []), a, b)]
    ng, ng_min = werte_in(R.get(E_NGP, []), a, b), minuten_mit(R.get(E_NGP, []), a, b, 'Ein')
    if de is None:
        ok, gr = 0, 'Dreiklang unlesbar'
    elif pumpe == 'wechselt':
        ok, gr = 0, 'Hauspumpe wechselte oder unlesbar (%s)' % ','.join(sorted(str(x) for x in pz))
    elif any(x != 'off' for x in sg):
        ok, gr = 0, 'SG4 an oder unlesbar'
    elif any(x != 'off' for x in vd):
        ok, gr = 0, 'Verdichter lief oder unlesbar'
    elif any(x is None or x > 0 for x in kp):
        ok, gr = 0, 'Solar lief oder Kollektorpumpe unlesbar'
    elif any(x is None for x in ab):
        ok, gr = 0, 'Holz unklar: Abgas unlesbar'
    elif max(ab) >= p['abgas_max_c']:
        ok, gr = 0, 'Holz: Abgas %.0f C' % max(ab)
    elif any(x not in ('Ein', 'Aus') for x in ng) or ng_min > p['ng_max_min']:
        ok, gr = 0, 'NG-Kreis lief %.0f min oder unlesbar' % ng_min
    elif tb[2] is None:
        ok, gr = 0, 'Fuehler unten unlesbar'
    elif tb[2] < p['unten_min_c']:
        ok, gr = 0, 'unten %.1f C am Ende -- zu nah an der Zaehlgrenze 23 C des Dreiklangs' % tb[2]
    elif de <= 0:
        ok, gr = 0, 'Puffer stieg um %.1f kWh -- unbekannte Quelle' % -de
    elif dtk < p['dt_min_k']:
        ok, gr = 0, 'Puffer nur %.1f K ueber %.0f C' % (dtk, p['t_bezug_c'])
    else:
        ok, gr = 1, 'OK'
    return {'datum': a.date().isoformat(), 'pumpe': pumpe, 'de_kwh': _r(de), 'stunden': round(h, 2),
            'kwh_h': _r(de / h if de is not None else None, 4), 't_puffer_c': _r(tp), 't_heizraum_c': _r(hr), 'dt_k': _r(dtk),
            'unten_ende_c': _r(tb[2], 1), 'vl_haus_c': _r(sum(vl) / len(vl) if vl else None, 1), 'aussen24_c': _r(g(E_T24, mitte)),
            'gueltig': ok, 'grund': gr}


def hk_ergebnis(zeilen, p=HK, urlaub=None):
    """Zeilen aus heizkreis.csv -> (k_steh, hk). K_STEH aus den Aus-Naechten (Muster wie alle); der Hauskreis aus den
    Ein-Naechten minus K_STEH x dT dieser Nacht -- nur mit gelerntem K_STEH. Rein, testbar."""
    zeilen, _n_u = urlaub_aus(zeilen, urlaub, p['start_h'], p['dauer_h'], nur=lambda z: z.get('pumpe') == 'Ein')   # URLAUB_LERN_V1: abgesenkt zieht der Hauskreis weniger; K_STEH bleibt Physik
    gz = [z for z in zeilen if str(z.get('gueltig')) == '1' and _f(z.get('kwh_h')) is not None and _f(z.get('dt_k'))]
    rv = ergebnis([{'datum': z['datum'], 'k_steh': _f(z['kwh_h']) / _f(z['dt_k']), 'gueltig': 1} for z in gz if z.get('pumpe') == 'Aus'],
                  p['grenzen_k_steh'][0], p['grenzen_k_steh'][1], 'k_steh')
    ua = rv['wert'] if str(rv['status']).startswith('OK') else None
    ein = [z for z in gz if z.get('pumpe') == 'Ein']
    if ua is None:
        rh = {'wert': None, 'n': 0, 'faelle': [], 'status': 'ZU WENIG: K_STEH noch nicht gelernt (%d Ein-Naechte warten)' % len(ein)}
    else:
        rh = ergebnis([{'datum': z['datum'], 'hk': _f(z['kwh_h']) - ua * _f(z['dt_k']), 'gueltig': 1} for z in ein],
                      p['grenzen_hk'][0], p['grenzen_hk'][1], 'hk')
    return rv, rh


def param_hk(m, jetzt, R, schreiben, still, dirpfad=None, p=HK, urlaub=None):
    """Naechte 22-06 Uhr der letzten tage_zurueck Tage -> heizkreis.csv -> (k_steh_kwh_h_k, hk_haus_nacht_kwh_h).
    Holt nur Reihen, die R nicht schon traegt, und nur, wenn eine Nacht neu ist."""
    mr = Messreihe(os.path.join(dirpfad or DIR, 'heizkreis.csv'), KOPF_HK)
    alt = mr.alt
    # HK_KAPPEN_V1: eine Nacht, die nur an der Zaehlgrenze scheiterte, einmal nachrechnen (ihre Zeilen ohne 'Fenster')
    da = {z['datum'] for z in alt if not (str(z.get('gueltig')) == '0' and 'Zaehlgrenze' in str(z.get('grund'))
                                          and 'Fenster' not in str(z.get('grund')))}
    da |= {z['datum'] for z in alt if 'Fenster' in str(z.get('grund'))}
    a0 = jetzt - dt.timedelta(days=p['tage_zurueck'])
    naechte = []
    for i in range(p['tage_zurueck'], 0, -1):
        tag = (jetzt - dt.timedelta(days=i)).date()
        a = wand(tag, p['start_h']); b = fest(a + dt.timedelta(hours=p['dauer_h']))   # M12_NACHT_V1
        if tag.isoformat() not in da and a >= a0 and b <= jetzt - dt.timedelta(minutes=10):
            naechte.append((a, b))
    neu = []
    if naechte:
        R2 = dict(R)
        for e in (E_DREI, E_SG4, E_VD, E_HKP, E_NGP, E_KP, E_ABG, E_HR, E_VLH, E_T24) + E_PFL:
            if e not in R2:
                R2[e] = reihe(m.ha, e, a0, jetzt)
        neu = [hk_fall(R2, a, b, p) for a, b in naechte]
    rv, rh = hk_ergebnis(alt + neu, p, urlaub=urlaub)
    k = lambda x, d=2: '-' if x is None else ('%.*f' % (d, x)).replace('.', ',')
    dk = p['anker_c'] - p['t_bezug_c']
    txt = 'Hauskreis nachts %s kWh je Pumpenstunde (n %d) . K_STEH %s kWh/h je K ueber %.0f C (n %d; bei %.0f C %s kWh/h, Fortschreibung %s)' % (
        k(rh['wert']), rh['n'], k(rv['wert'], 4), p['t_bezug_c'], rv['n'], p['anker_c'], k(rv['wert'] * dk if rv['wert'] else None),
        k(p['k_steh_alt'] * dk))
    for r in (rv, rh):
        r.update({'neu': len(neu), 'stand': jetzt.isoformat(timespec='seconds'), 'leser': 'wp_laeufe.py LAEUFE_V7 (Waerme je Lauf, nur mit beiden Werten OK)', 'text': txt})
    mr.zeige(neu, still, lambda z: '  hk %s  Pumpe %-8s %6s kWh / %s h = %6s kWh/h  Puffer %5s  Heizraum %5s  dT %5s  unten %5s  VL %5s  t24 %5s  %s' % (
        z['datum'], z['pumpe'], z['de_kwh'], z['stunden'], z['kwh_h'], z['t_puffer_c'], z['t_heizraum_c'], z['dt_k'],
        z['unten_ende_c'], z['vl_haus_c'], z['aussen24_c'], z['grund']))
    mr.schreibe(neu, schreiben)
    return rv, rh


# ---------------- V9: Guetegrad je Lauf und NG-Kreis nachts (Beobachtungen) ----------------
def carnot_form(t_isg, p=GUETE, t_quelle=None):
    """(T_vor, (T_vor + 273,15) / (T_vor - T_quelle)) -- die Form von verteiler.wp_cop ohne Guetegrad (V148 QUELLE_V1: t_quelle wie im Plan,
    ohne sie fest p['sole_c']). Rein."""
    tv = t_isg + p['vorlauf_k']
    return tv, (tv + 273.15) / max(1.0, tv - (p['sole_c'] if t_quelle is None else t_quelle))


# QUELLE_LERNER_V1 (20.12.2026, Paket 24): der Guetegrad lernt mit derselben Quelle, die der Plan rechnet (Verteiler V148 QUELLE_V1, Ziel wp_quelle):
# luft -> die gemessene Aussentemperatur (aussen.ehrlich_c, fehlt die Vorlage erklaert: aussen.kessel_c; sonst die Rolle wp.quelle_c), sole/ansaugluft ->
# die Rolle wp.quelle_c; je Lauf das Mittel im Lauffenster, ausserhalb -30..50 C oder ohne Werte fest p['sole_c'] wie V40. Ohne Ziel wp_quelle
# (Referenzstandort) Byte fuer Byte wie V40. Rueckweg: sed -i 's/^QUELLE_LERNER = True/QUELLE_LERNER = False/' modell.py
QUELLE_LERNER = True
QUELLE_SCHLUESSEL = '_quelle_e'   # in R: die Entity der Quelle dieses Laufs (ihre Reihe steht unter ihr)


def quelle_entity():
    """QUELLE_LERNER_V1: -> die Entity, deren Mittel im Lauf die Quelle ist, oder None (fest)."""
    if not QUELLE_LERNER:
        return None
    try:
        art = basis_anlage.ziel('wp_quelle')
    except Exception:   # Katalog ohne Ziel oder ungueltig: fest, wie der Verteiler
        return None
    try:
        ov = set(basis_anlage.ohne_vorlage())
    except Exception:
        ov = set()
    reihe_ = (['aussen.kessel_c'] if 'aussen.ehrlich_c' in ov else ['aussen.ehrlich_c', 'aussen.kessel_c']) + ['wp.quelle_c'] if art == 'luft' else \
        (['wp.quelle_c'] if art in ('sole', 'ansaugluft') else [])
    for k in reihe_:
        try:
            return basis_anlage.ent(k)
        except basis_anlage.RolleFehlt:
            continue
    return None


def quelle_lauf(R, a, b):
    """QUELLE_LERNER_V1: das zeitgewichtete Mittel der Quelle im Lauf [a, b] aus R (R[QUELLE_SCHLUESSEL] = Entity; Stufenreihe, der bei a stehende
    Wert gilt bis zum naechsten) oder None. Werte ausserhalb -30..50 C zaehlen nicht (ihre Zeit faellt heraus). Rein. (Zweitpruefer 14: zeitgewichtet)"""
    e = R.get(QUELLE_SCHLUESSEL) if isinstance(R, dict) else None
    if not e or a is None or b is None or not b > a:
        return None
    r = R.get(e) or []
    st = [(a, wert_an(r, a))] + [(t, v) for t, v in r if a < t < b]
    su = d = 0.0
    for (t, v), (n, _x) in zip(st, st[1:] + [(b, None)]):
        x = _f(v)
        if x is None or not -30.0 <= x <= 50.0:
            continue
        g = (n - t).total_seconds()
        su, d = su + x * g, d + g
    return su / d if d > 0 else None


def guete_fall(ez, lz, R, p=GUETE):
    """ez: Zeile energie.csv, lz: Zeile laeufe.csv (oder None), R: Reihen Kollektorpumpe/Abgas -> Zeile KOPF_GUETE. Rein."""
    a, b = _zeit(ez.get('start')), _zeit(ez.get('ende'))
    cop, wm = _f(ez.get('waerme_je_kwh')), str(ez.get('waerme_modell') or '')
    ng = _f(ez.get('hk_ng_min'))
    t0, t1 = (_f(lz.get('unten_start_c')), _f(lz.get('unten_max_c'))) if lz else (None, None)
    t_isg = (t0 + t1) / 2.0 if None not in (t0, t1) else None
    tv, ca = carnot_form(t_isg, p, quelle_lauf(R, a, b)) if t_isg is not None else (None, None)   # QUELLE_LERNER_V1
    g = cop / ca if (cop is not None and ca) else None
    ok, gr = 1, 'OK'
    vz = re.match(r'^LAEUFE_V(\d+)$', str(ez.get('version') or ''))
    if a is None or b is None:
        ok, gr = 0, 'Start/Ende unlesbar'
    elif vz and int(vz.group(1)) < p.get('laeufe_ab', 0):
        ok, gr = 0, 'Waerme 30 min nach dem Stopp (%s, Schichtungs-Delle)' % ez.get('version')
    elif cop is None:
        ok, gr = 0, 'keine Waermezahl (Verdichter unter 2 h)'
    elif not wm.startswith('Kern'):
        ok, gr = 0, 'Waerme ohne Kern-Heizkreis (%s)' % (wm[:40] or 'leer')
    elif t_isg is None:
        ok, gr = 0, 'Lauf fehlt in laeufe.csv'
    elif not (p['cop'][0] <= cop <= p['cop'][1]):
        ok, gr = 0, 'COP %.2f unplausibel' % cop
    elif ng is None or ng > p['ng_max_min']:
        ok, gr = 0, 'NG-Kreis lief %s min oder unlesbar' % ('?' if ng is None else '%.0f' % ng)
    else:
        bn = b + dt.timedelta(minutes=p.get('nach_min', 0))   # V10: Solar und Holz bis zum Ende des Waerme-Fensters
        kp = [_f(v) for v in werte_in(R.get(E_KP, []), a, bn)]
        ab = [_f(v) for v in werte_in(R.get(E_ABG, []), a, bn)]
        if any(x is None or x > 0 for x in kp):
            ok, gr = 0, 'Solar lief oder Kollektorpumpe unlesbar'
        elif any(x is None for x in ab):
            ok, gr = 0, 'Holz unklar: Abgas unlesbar'
        elif max(ab) >= p['abgas_max_c']:
            ok, gr = 0, 'Holz: Abgas %.0f C' % max(ab)
    return {'datum': ez.get('start'), 'ende': ez.get('ende'), 'cop': _r(cop), 't_isg_c': _r(t_isg, 1), 't_vor_c': _r(tv, 1),
            'carnot': _r(ca, 4), 'guete': _r(g, 4), 'strom_kwh': ez.get('strom_kwh'), 'waerme_modell': wm[:60], 'gueltig': ok, 'grund': gr}


def guete_isg(ez, lz, R, starts, p=GUETE):
    """GUETE_ISG_V1: Zeile energie.csv + laeufe.csv + ISG-Zaehlerreihen -> Zeile KOPF_GUETE. COP = ISG-Waerme / 3EM-Strom zwischen
    dem Zaehlerstand beim Start und 75 min nach dem Stopp (die ISG schreibt stuendlich). starts: alle Laufstarts. Rein."""
    a, b = _zeit(ez.get('start')), _zeit(ez.get('ende'))
    st = _f(ez.get('strom_kwh')); vd = _f(lz.get('verdichter_min')) if lz else None
    t0, t1 = (_f(lz.get('unten_start_c')), _f(lz.get('unten_max_c'))) if lz else (None, None)
    t_isg = (t0 + t1) / 2.0 if None not in (t0, t1) else None
    tv, ca = carnot_form(t_isg, p, quelle_lauf(R, a, b)) if t_isg is not None else (None, None)   # QUELLE_LERNER_V1
    cop = g = None; wm = 'ISG -'; ok, gr = 0, ''
    if a is None or b is None:
        gr = 'Start/Ende unlesbar'
    elif lz is None or t_isg is None:
        gr = 'Lauf fehlt in laeufe.csv'
    elif st is None or st <= 0:
        gr = 'kein 3EM-Strom'
    elif vd is None or vd < p['isg_verd_min']:
        gr = 'Verdichter %s min unter %d (1-kWh-Raster der ISG)' % ('?' if vd is None else '%.0f' % vd, p['isg_verd_min'])
    else:
        bn = b + dt.timedelta(minutes=p['isg_nach_min'])
        fl = [s_ for s_ in starts if s_ is not None and b < s_ <= bn]
        rw, rs = R.get(E_ISG_W, []), R.get(E_ISG_S, [])
        w0, w1, s0, s1 = _f(wert_an(rw, a)), _f(wert_an(rw, bn)), _f(wert_an(rs, a)), _f(wert_an(rs, bn))
        if fl:
            gr = 'Folgelauf %s im ISG-Fenster' % fl[0].strftime('%H:%M')
        elif None in (w0, w1, s0, s1):
            gr = 'ISG-Zaehler unlesbar'
        else:
            dw, ds = w1 - w0, s1 - s0; q = ds / st; cop = dw / st
            wm = 'ISG %.0f kWh, ISG-Strom %.0f kWh (q %.2f)' % (dw, ds, q)
            if not (p['isg_strom_q'][0] <= q <= p['isg_strom_q'][1]):
                gr = 'ISG-Strom/3EM %.2f ausserhalb %.1f..%.1f (ISG zaehlte nicht)' % (q, p['isg_strom_q'][0], p['isg_strom_q'][1])
            elif not (p['cop'][0] <= cop <= p['cop'][1]):
                gr = 'COP %.2f unplausibel' % cop
            else:
                g = cop / ca; ok, gr = 1, 'OK'
    return {'datum': ez.get('start'), 'ende': ez.get('ende'), 'cop': _r(cop), 't_isg_c': _r(t_isg, 1), 't_vor_c': _r(tv, 1),
            'carnot': _r(ca, 4), 'guete': _r(g, 4), 'strom_kwh': ez.get('strom_kwh'), 'waerme_modell': wm[:60], 'gueltig': ok, 'grund': gr}


def param_guete_isg(m, jetzt, schreiben, still, dirpfad=None, R=None, p=GUETE):
    """GUETE_ISG_V1: energie.csv + laeufe.csv + ISG-Verlauf -> guetegrad.csv (Zeilen 'ISG ...') -> Parameter guetegrad."""
    mr = Messreihe(os.path.join(dirpfad or DIR, 'guetegrad.csv'), KOPF_GUETE)
    alt = mr.alt; da = {z['datum'] for z in alt if str(z.get('waerme_modell') or '').startswith('ISG')}
    ez = lese_csv(p['energie_csv'], ';'); lz = {z.get('start'): z for z in lese_csv(p['laeufe_csv'], ';')}
    starts = sorted({_zeit(x) for x in list(lz) + [z.get('start') for z in ez]} - {None})
    a0 = jetzt - dt.timedelta(days=p['tage_zurueck'])
    neu_e = [z for z in ez if z.get('start') and z['start'] not in da and _zeit(z.get('ende'))
             and _zeit(z['ende']) <= jetzt - dt.timedelta(minutes=p['nach_ende_min'])]
    neu = []
    if neu_e:
        R2 = dict(R or {})
        if m is not None and any(_zeit(z['start']) >= a0 for z in neu_e):
            for e in (E_ISG_W, E_ISG_S):
                if e not in R2:
                    R2[e] = reihe(m.ha, e, a0, jetzt)
            _quelle_holen(m, R2, a0, jetzt)   # QUELLE_LERNER_V1
        for z in neu_e:
            if _zeit(z['start']) < a0:
                f_ = guete_isg(z, lz.get(z['start']), {}, [], p)
                f_.update({'cop': None, 'guete': None, 'waerme_modell': 'ISG -', 'gueltig': 0,
                           'grund': 'aelter als %d Tage -- ISG-Verlauf nicht mehr im Recorder' % p['tage_zurueck']})
            else:
                f_ = guete_isg(z, lz.get(z['start']), R2, starts, p)
            neu.append(f_)
    isg = [z for z in alt + neu if str(z.get('waerme_modell') or '').startswith('ISG')]
    r = ergebnis(isg, p['grenzen'][0], p['grenzen'][1], 'guete')
    k = lambda x, d=2: '-' if x is None else ('%.*f' % (d, x)).replace('.', ',')
    r.update({'neu': len(neu), 'stand': jetzt.isoformat(timespec='seconds'), 'quelle': 'ISG',
              'leser': 'keiner (Beobachtung; Verteiler ab n >= 5 mit dem naechsten Verteiler-Griff)',
              'text': 'Guetegrad %s (n %d) -- je Lauf ISG-Waerme / 3EM-Strom (die ISG zaehlt nur die WP); Helfer 0,55' % (k(r['wert'], 3), r['n'])})
    mr.zeige(neu, still, lambda z: '  guete %s  COP %5s  ISG %5s  Carnot %6s  g %6s  %s . %s' % (
        z['datum'], z['cop'], z['t_isg_c'], z['carnot'], z['guete'], z['waerme_modell'], z['grund']))
    mr.schreibe(neu, schreiben)
    return r


def _quelle_holen(m, R2, a0, jetzt):
    """QUELLE_LERNER_V1: die Reihe der Quelle in R2 (nur, wenn eine gilt und sie noch fehlt); unlesbar -> ohne (fest). Wirft nie."""
    e = R2.get(QUELLE_SCHLUESSEL) or quelle_entity()
    if not e:
        return
    R2[QUELLE_SCHLUESSEL] = e
    if e not in R2:
        try:
            R2[e] = reihe(m.ha, e, a0, jetzt)
        except Exception:   # noqa: BLE001 -- ohne Reihe rechnet der Lauf fest
            R2[e] = []


def param_guete(m, jetzt, schreiben, still, dirpfad=None, R=None, p=GUETE):
    """energie.csv + laeufe.csv -> guetegrad.csv -> Parameter guetegrad. Holt Reihen nur, wenn ein neuer Lauf sie braucht."""
    mr = Messreihe(os.path.join(dirpfad or DIR, 'guetegrad.csv'), KOPF_GUETE)
    alt, da = mr.alt, mr.da
    ez = lese_csv(p['energie_csv'], ';'); lz = {z.get('start'): z for z in lese_csv(p['laeufe_csv'], ';')}
    a0 = jetzt - dt.timedelta(days=p['tage_zurueck'])
    neu_e = [z for z in ez if z.get('start') and z['start'] not in da and _zeit(z.get('ende'))
             and _zeit(z['ende']) <= jetzt - dt.timedelta(minutes=p['nach_ende_min'])]
    neu = []
    if neu_e:
        R2 = dict(R or {})
        braucht = [z for z in neu_e if _zeit(z['start']) >= a0 and _f(z.get('waerme_je_kwh')) is not None
                   and str(z.get('waerme_modell') or '').startswith('Kern')]
        if braucht and m is not None:
            for e in (E_KP, E_ABG):
                if e not in R2:
                    R2[e] = reihe(m.ha, e, a0, jetzt)
            _quelle_holen(m, R2, a0, jetzt)   # QUELLE_LERNER_V1
        for z in neu_e:
            if _zeit(z['start']) < a0 and _f(z.get('waerme_je_kwh')) is not None and str(z.get('waerme_modell') or '').startswith('Kern'):
                f_ = guete_fall(z, lz.get(z['start']), {}, p)
                f_.update({'gueltig': 0, 'grund': 'aelter als %d Tage -- Solar/Holz nicht mehr pruefbar' % p['tage_zurueck']})
            else:
                f_ = guete_fall(z, lz.get(z['start']), R2, p)
            neu.append(f_)
    r = ergebnis(alt + neu, p['grenzen'][0], p['grenzen'][1], 'guete')
    k = lambda x, d=2: '-' if x is None else ('%.*f' % (d, x)).replace('.', ',')
    r.update({'neu': len(neu), 'stand': jetzt.isoformat(timespec='seconds'),
              'leser': 'keiner (Beobachtung; Verteiler ab n >= 5 mit dem naechsten Verteiler-Griff)',
              'text': 'Guetegrad %s (n %d) -- je Lauf ohne Solar, Holz, NG-Kreis, Waerme mit Kern-Heizkreis; Helfer 0,55' % (k(r['wert'], 3), r['n'])})
    mr.zeige(neu, still, lambda z: '  guete %s  COP %5s  ISG %5s  Carnot %6s  g %6s  %s' % (z['datum'], z['cop'], z['t_isg_c'], z['carnot'], z['guete'], z['grund']))
    mr.schreibe(neu, schreiben)
    return r


def ng_fall(R, a, b, p=HK, pn=NG):
    """Eine Nacht [a, b] -> Zeile KOPF_NG: wie hk_fall (WP, Solar, Holz ruhen, Hauspumpe gleich), aber der NG-Kreis lief
    mindestens ng_min_fall Minuten. Rohwerte; die Rate rechnet ng_ergebnis mit den aktuellen Kern-Werten. Rein, testbar."""
    g = lambda e, t: _f(wert_an(R.get(e, []), t))
    e0, e1 = g(E_DREI, a), g(E_DREI, b)
    unten = g(E_PFL[2], b)
    h = (b - a).total_seconds() / 3600.0; mitte = a + (b - a) / 2
    pz = set(werte_in(R.get(E_HKP, []), a, b))
    pumpe = 'Ein' if pz == {'Ein'} else 'Aus' if pz == {'Aus'} else 'wechselt'
    de = (e0 - e1) if None not in (e0, e1) else None
    dtk = 23.0 + (e0 + e1) / 2.0 / p['kwh_je_k'] - p['t_bezug_c'] if de is not None else None
    sg, vd = werte_in(R.get(E_SG4, []), a, b), werte_in(R.get(E_VD, []), a, b)
    kp = [_f(v) for v in werte_in(R.get(E_KP, []), a, b)]
    ab = [_f(v) for v in werte_in(R.get(E_ABG, []), a, b)]
    ng, ng_min = werte_in(R.get(E_NGP, []), a, b), minuten_mit(R.get(E_NGP, []), a, b, 'Ein')
    if de is None:
        ok, gr = 0, 'Dreiklang unlesbar'
    elif any(x not in ('Ein', 'Aus') for x in ng):
        ok, gr = 0, 'NG-Pumpe unlesbar'
    elif ng_min < pn['ng_min_fall']:
        ok, gr = 0, 'NG-Kreis nur %.0f min (mind. %.0f)' % (ng_min, pn['ng_min_fall'])
    elif pumpe == 'wechselt':
        ok, gr = 0, 'Hauspumpe wechselte oder unlesbar (%s)' % ','.join(sorted(str(x) for x in pz))
    elif any(x != 'off' for x in sg):
        ok, gr = 0, 'SG4 an oder unlesbar'
    elif any(x != 'off' for x in vd):
        ok, gr = 0, 'Verdichter lief oder unlesbar'
    elif any(x is None or x > 0 for x in kp):
        ok, gr = 0, 'Solar lief oder Kollektorpumpe unlesbar'
    elif any(x is None for x in ab):
        ok, gr = 0, 'Holz unklar: Abgas unlesbar'
    elif max(ab) >= p['abgas_max_c']:
        ok, gr = 0, 'Holz: Abgas %.0f C' % max(ab)
    elif unten is None:
        ok, gr = 0, 'Fuehler unten unlesbar'
    elif unten < p['unten_min_c']:
        ok, gr = 0, 'unten %.1f C am Ende -- zu nah an der Zaehlgrenze 23 C des Dreiklangs' % unten
    elif de <= 0:
        ok, gr = 0, 'Puffer stieg um %.1f kWh -- unbekannte Quelle' % -de
    elif dtk < p['dt_min_k']:
        ok, gr = 0, 'Puffer nur %.1f K ueber %.0f C' % (dtk, p['t_bezug_c'])
    else:
        ok, gr = 1, 'OK'
    return {'datum': a.date().isoformat(), 'pumpe_haus': pumpe, 'de_kwh': _r(de), 'stunden': round(h, 2), 'dt_k': _r(dtk),
            'ng_min': round(ng_min, 1), 'unten_ende_c': _r(unten, 1), 'aussen24_c': _r(g(E_T24, mitte)), 'gueltig': ok, 'grund': gr}


def ng_ergebnis(zeilen, k_steh, hk, pn=NG):
    """Zeilen aus ng_kreis.csv -> Parameter. rate = (Verlust - K_STEH x dT x h - [Hauskreis x h]) / NG-Stunden. Rein, testbar."""
    gz = [z for z in zeilen if str(z.get('gueltig')) == '1' and None not in (_f(z.get('de_kwh')), _f(z.get('dt_k')),
                                                                         _f(z.get('stunden')), _f(z.get('ng_min')))]
    if k_steh is None:
        return {'wert': None, 'n': 0, 'faelle': [], 'status': 'ZU WENIG: K_STEH noch nicht gelernt (%d Naechte warten)' % len(gz)}
    faelle, warten = [], 0
    for z in gz:
        de, dtk, h, nm = _f(z['de_kwh']), _f(z['dt_k']), _f(z['stunden']), _f(z['ng_min'])
        if z.get('pumpe_haus') == 'Ein' and hk is None:
            warten += 1; continue
        rest = de - k_steh * dtk * h - (hk * h if z.get('pumpe_haus') == 'Ein' else 0.0)
        faelle.append({'datum': z['datum'], 'ng': rest / (nm / 60.0), 'gueltig': 1})
    r = ergebnis(faelle, pn['grenzen'][0], pn['grenzen'][1], 'ng')
    if warten:
        r['status'] = r['status'] + ' (%d Naechte warten auf den Hauskreis)' % warten
    return r


def param_ng(m, jetzt, R, schreiben, still, k_steh, hk, dirpfad=None, p=HK, pn=NG):
    """Naechte wie param_hk -> ng_kreis.csv -> Parameter ng_kreis_kwh_h. Holt Reihen nur, wenn eine Nacht neu ist."""
    mr = Messreihe(os.path.join(dirpfad or DIR, 'ng_kreis.csv'), KOPF_NG)
    alt, da = mr.alt, mr.da
    a0 = jetzt - dt.timedelta(days=p['tage_zurueck'])
    naechte = []
    for i in range(p['tage_zurueck'], 0, -1):
        tag = (jetzt - dt.timedelta(days=i)).date()
        a = wand(tag, p['start_h']); b = fest(a + dt.timedelta(hours=p['dauer_h']))   # M12_NACHT_V1
        if tag.isoformat() not in da and a >= a0 and b <= jetzt - dt.timedelta(minutes=10):
            naechte.append((a, b))
    neu = []
    if naechte:
        R2 = dict(R)
        for e in (E_DREI, E_SG4, E_VD, E_HKP, E_NGP, E_KP, E_ABG, E_T24) + E_PFL:
            if e not in R2:
                R2[e] = reihe(m.ha, e, a0, jetzt)
        neu = [ng_fall(R2, a, b, p, pn) for a, b in naechte]
    r = ng_ergebnis(alt + neu, k_steh, hk, pn)
    k = lambda x, d=2: '-' if x is None else ('%.*f' % (d, x)).replace('.', ',')
    r.update({'neu': len(neu), 'stand': jetzt.isoformat(timespec='seconds'), 'leser': 'keiner (Beobachtung; Waermeplan und B2-Neufit spaeter)',
              'text': 'NG-Kreis nachts %s kWh je Pumpenstunde (n %d)' % (k(r['wert']), r['n'])})
    mr.zeige(neu, still, lambda z: ('  ng %s  Haus %-8s NG %5s min  %6s kWh / %s h  dT %5s  %s' % (
        z['datum'], z['pumpe_haus'], z['ng_min'], z['de_kwh'], z['stunden'], z['dt_k'], z['grund'])) if z['ng_min'] or z['gueltig'] else None)
    mr.schreibe(neu, schreiben)
    return r



# ---------------- V19 PUFFER_MORGEN_V1: die Nacht-Entnahme des Puffers gegen den 17-Uhr-Plan ----------------
PM = {'von_h': 21, 'bis_h': 7, 'tage_zurueck': 7, 'vd_vorlauf_h': 3.0, 'warn_kwh': 5.0, 'ng_min_nacht': 60.0, 'abgas_max_c': HK['abgas_max_c'],
      'grenzen': (-50.0, 50.0), 'drei_min_kwh': 5.0,   # PM_LEER_V1: darunter ist die Entnahme gekappt (13./14.10.: 7,0 -> 0,0)
      'schicht_oben_k': 15.0, 'schicht_rest_k': 2.0}   # PM_SCHICHT_V1: oben faellt >= 15 K, Mitte und unten je <= 2 K -> Sprungschicht
PM_LEER = True   # PM_LEER_V1 (14.10.2026): Rueckweg sed -i 's/^PM_LEER = True/PM_LEER = False/' ~/modell.py -- leere Naechte zaehlen wieder
# PM_SCHICHT_V1 (20.11.2026, Div. 351 a, Buendel e0612b): eine duenne heisse Schicht ueber kaltem Puffer zaehlt im Dreiklang
#   (puffer.inhalt_kwh) als ganzes Drittel; laeuft die Sprungschicht ueber Nacht am oberen Fuehler vorbei, 'verschwindet' Inhalt,
#   der nie da war, und die Nacht meldet PRUEFEN 'Puffer ueber Nacht' am guten Tag. Gemessen (Influx 20.10.-20.11., Fuehler
#   21:00 minus 07:00 in K, fehl in kWh aus puffer_morgen.csv):
#     02.11. oben 18,5 Mitte 0,4 unten 0,8 fehl 3,4 (schon 'Puffer am Ende leer') . 12.11. 33,2 / 0,7 / 1,1 fehl 105,1 .
#     18.11. 25,6 / 1,2 / 0,2 fehl 27,7 (Fehlalarm: die Fussbodenheizung gibt bei ~25 C Vorlauf hoechstens 4,6 kW ab, der
#     Dreiklang zeigte 03-07 Uhr ~9 kW) . alle uebrigen Naechte 21.10.-19.11.: oben hoechstens 10,5 (31.10., dort Mitte 15,3),
#     sonst <= 7,8 . Gegenprobe 15./16./17.11. (bleiben gewertet): oben 7,6 / 3,7 / 4,9, Mitte 1,3 / 6,8 / 2,7, unten
#     3,3 / 0,9 / 0,2, fehl -0,1 / -3,9 / 6,4.
#   Darum: oben faellt um >= schicht_oben_k UND Mitte und unten je um <= schicht_rest_k -> nicht gewertet ('Schichtung: ...').
#   Werte um 21:00 und 07:00 wie die uebrigen Reihen; fehlt einer der sechs -> nicht gewertet ('Pufferfuehler unlesbar'), nie
#   still gueltig. Reihenfolge: nach 'Puffer am Ende leer' und dem Verdichter (beide die tiefere Ursache), vor Holz, Anhebung,
#   Pumpe. Alte CSV-Zeilen tragen oben/Mitte nicht und bleiben, wie sie sind (pm_nachpruefen unveraendert, die CSV ist Zeuge).
#   Widerlegt: eine Nacht mit diesem Kennzeichen, deren gemessene Entnahme zum Plan passt (|fehl| < 5 kWh) -- dann verfaelscht
#   die Schichtung nicht, die Schwelle neu setzen. Gate: ~/ein/claude/pm_schicht_gate.py.
#   Rueckweg sed -i 's/^PM_SCHICHT = True/PM_SCHICHT = False/' ~/modell.py
PM_SCHICHT = True
# PM_ANHEBUNG_V1 (07.11.2026): der Plan rechnet ohne die Anhebung des Haus-Wunsches (Verteiler: Aufheizen +60, Estrich +40, 'Der Plan rechnet
#   ohne die Anhebung') -- eine Nacht mit Anhebung zieht deshalb immer mehr als geplant und meldete PRUEFEN am guten Tag. Gemessen 07.11.:
#   Schieber 40 -> 100 von 03:00 bis ~07:30, der Puffer gab 03-07 Uhr 42,4 kWh ab (danach bei 40 wieder ~3 kWh/h), das Hausmittel stieg
#   21,7 -> 22,0 C; Nacht 05./06.: +26,8 kWh ueber dem Plan, gewertet. Darum: Anhebung (input_boolean.estrich_an, der Schalter von
#   urlaub.yaml) >= anhebung_min in der Nacht -> nicht gewertet. Unlesbar -> gewertet wie V24 (lieber eine Meldung zu viel als keine).
#   Widerlegt: eine Nacht ohne Anhebung zieht weiter > 5 kWh mehr als geplant (dann liegt die Ursache woanders, Div. 296).
#   Rueckweg sed -i 's/^PM_ANHEBUNG = True/PM_ANHEBUNG = False/' ~/modell.py
PM_ANHEBUNG = True
E_EST = _rolle('regler.estrich_an')   # PM_ANHEBUNG_V1: an waehrend jeder Anhebung (urlaub.yaml, Leser auch der Verteiler vt_01)
PM['anhebung_min'] = 30.0
KOPF_PM = ['datum', 'plan_stand', 'plan_von_kwh', 'plan_bis_kwh', 'plan_entnahme_kwh', 'mess_von_kwh', 'mess_bis_kwh',
           'mess_entnahme_kwh', 'fehl_kwh', 'bis_unter_plan_kwh', 'ng_min', 'haus_min', 'unten_bis_c', 'aussen24_c', 'gueltig', 'grund']


def plan_puffer_bei(plan, t):
    """Plan-Datei (dict) -> Pufferinhalt zur Zeit t: Reihe puffer ist der Stand am ENDE ihres Viertels, also der Wert des
    Viertels, das um t - 15 min beginnt. None, wenn der Plan t nicht abdeckt. Rein."""
    try:
        zs = [dt.datetime.fromisoformat(x) for x in plan['zeiten']]; pu = plan['reihen']['puffer']
    except Exception:
        return None
    q = t - dt.timedelta(minutes=15)
    for i, z in enumerate(zs):
        if z == q:
            return _f(pu[i])
    return None


def pm_fall(plan, R, a, b, p=PM):
    """Eine Nacht [a, b] -> Zeile KOPF_PM. fehl_kwh = gemessene Entnahme - geplante (positiv: die Nacht zog mehr als geplant);
    der Startversatz zwischen Plan und Dreiklang faellt heraus. Rein, testbar."""
    g = lambda e, t: _f(wert_an(R.get(e, []), t))
    pv, pb = (plan_puffer_bei(plan, a), plan_puffer_bei(plan, b)) if plan else (None, None)
    mv, mb = g(E_DREI, a), g(E_DREI, b)
    pe = pv - pb if None not in (pv, pb) else None
    me = mv - mb if None not in (mv, mb) else None
    fehl = me - pe if None not in (me, pe) else None
    unter = pb - mb if None not in (pb, mb) else None
    ng = werte_in(R.get(E_NGP, []), a, b); hp = werte_in(R.get(E_HKP, []), a, b)
    ng_min, haus_min = minuten_mit(R.get(E_NGP, []), a, b, 'Ein'), minuten_mit(R.get(E_HKP, []), a, b, 'Ein')
    vd = werte_in(R.get(E_VD, []), a - dt.timedelta(hours=p['vd_vorlauf_h']), b)
    ab = [_f(v) for v in werte_in(R.get(E_ABG, []), a, b)]
    sv = [(g(e, a), g(e, b)) for e in E_PFL]   # PM_SCHICHT_V1: oben, Mitte, unten um 21:00 und 07:00
    sd = tuple(y - x for x, y in sv) if None not in sum(sv, ()) else None   # Aenderung 21 -> 07 in K (negativ: faellt)
    if not plan:
        ok, gr = 0, 'ohne Plan-Datei'
    elif pe is None:
        ok, gr = 0, 'Plan deckt %s-%s nicht' % (a.strftime('%H:%M'), b.strftime('%H:%M'))
    elif me is None:
        ok, gr = 0, 'Dreiklang unlesbar'
    elif PM_LEER and mb < p['drei_min_kwh']:
        ok, gr = 0, 'Puffer am Ende leer (%.1f kWh) -- die Entnahme ist gekappt' % mb
    elif any(x != 'off' for x in vd):
        ok, gr = 0, 'Verdichter lief ab %s oder unlesbar (der Dreiklang misst dann die Schichtung)' % (a - dt.timedelta(hours=p['vd_vorlauf_h'])).strftime('%H:%M')
    elif PM_SCHICHT and sd is None:
        ok, gr = 0, 'Pufferfuehler unlesbar (oben, Mitte oder unten um %s oder %s)' % (a.strftime('%H:%M'), b.strftime('%H:%M'))
    elif PM_SCHICHT and sd[0] <= -p['schicht_oben_k'] and sd[1] >= -p['schicht_rest_k'] and sd[2] >= -p['schicht_rest_k']:
        ok, gr = 0, 'Schichtung: oben %+.1f K, Mitte %+.1f K, unten %+.1f K (der Dreiklang zaehlt die heisse Schicht als ganzes Drittel)' % sd
    elif any(x is None for x in ab):
        ok, gr = 0, 'Holz unklar: Abgas unlesbar'
    elif max(ab) >= p['abgas_max_c']:
        ok, gr = 0, 'Holz: Abgas %.0f C' % max(ab)
    elif PM_ANHEBUNG and minuten_mit(R.get(E_EST, []), a, b, 'on') >= p.get('anhebung_min', 30.0):
        ok, gr = 0, 'Anhebung %.0f min (Aufheizen/Estrich) -- der Plan rechnet ohne' % minuten_mit(R.get(E_EST, []), a, b, 'on')
    elif any(x not in ('Ein', 'Aus') for x in ng + hp):
        ok, gr = 0, 'Pumpe unlesbar (NG oder Haus)'
    else:
        ok, gr = 1, 'OK'
    return {'datum': a.date().isoformat(), 'plan_stand': (plan or {}).get('stand') or '', 'plan_von_kwh': _r(pv, 1), 'plan_bis_kwh': _r(pb, 1),
            'plan_entnahme_kwh': _r(pe, 1), 'mess_von_kwh': _r(mv, 1), 'mess_bis_kwh': _r(mb, 1), 'mess_entnahme_kwh': _r(me, 1),
            'fehl_kwh': _r(fehl, 1), 'bis_unter_plan_kwh': _r(unter, 1), 'ng_min': round(ng_min), 'haus_min': round(haus_min),
            'unten_bis_c': _r(g(E_PFL[2], b), 1), 'aussen24_c': _r(g(E_T24, b), 1), 'gueltig': ok, 'grund': gr}


def pm_urteil(z, p=PM):
    """Zeile -> (status, Klartext ASCII). PRUEFEN nur bei gueltiger Nacht mit fehl > warn_kwh. Rein, testbar."""
    k = lambda x: '-' if _f(x) is None else ('%.1f' % _f(x)).replace('.', ',')
    if not z:
        return 'OK (keine Nacht)', 'Puffer-Nacht: noch keine Zeile'
    t = 'Puffer-Nacht %s: zog %s kWh (Plan %s) . 07:00 %s kWh (Plan %s) . NG-Pumpe %s min, Haus %s min' % (
        str(z.get('datum'))[5:], k(z.get('mess_entnahme_kwh')), k(z.get('plan_entnahme_kwh')), k(z.get('mess_bis_kwh')),
        k(z.get('plan_bis_kwh')), z.get('ng_min'), z.get('haus_min'))
    if str(z.get('gueltig')) != '1':
        return 'OK (nicht gewertet: %s)' % z.get('grund'), t
    f = _f(z.get('fehl_kwh'))
    if f is not None and f > p['warn_kwh']:
        ng = _f(z.get('ng_min')) or 0.0
        return ('PRUEFEN: die Nacht zog %s kWh mehr aus dem Puffer als geplant (%s statt %s kWh%s)' % (
            k(f), k(z.get('mess_entnahme_kwh')), k(z.get('plan_entnahme_kwh')),
            ', NG-Pumpe %d min' % ng if ng >= p['ng_min_nacht'] else '')), t
    return 'OK', t


def pm_nachpruefen(z, p=PM):
    """PM_LEER_V1: eine alte Zeile, die gueltig steht, obwohl der Puffer am Ende leer war -> im Speicher ungueltig (die CSV bleibt
    unveraendert, sie ist eine Zeugenreihe). Rein."""
    mb = _f(z.get('mess_bis_kwh'))
    if PM_LEER and str(z.get('gueltig')) == '1' and mb is not None and mb < p['drei_min_kwh']:
        return dict(z, gueltig='0', grund='Puffer am Ende leer (%.1f kWh) -- die Entnahme ist gekappt (nachgeprueft)' % mb)
    return z


def param_puffer_morgen(m, jetzt, schreiben, still, verzeichnis=None, dirpfad=None, p=PM):
    """Die Nacht vor dem heutigen Morgen -> eine Zeile puffer_morgen.csv (je Datum einmal) -> Status der Nacht und Beobachtung:
    Median fehl_kwh der juengsten 14 gueltigen Naechte, daneben nur Naechte mit NG-Pumpe >= ng_min_nacht. Leser: Gesamtstatus
    und Hinweis (nur PRUEFEN/FEHLER zaehlen); der Median ist Beleg fuer den NG-Term im Waermeplan (noch kein Leser)."""
    mr = Messreihe(os.path.join(dirpfad or DIR, 'puffer_morgen.csv'), KOPF_PM)
    a17, b09 = nacht_fenster(jetzt)
    a = wand(a17.date(), p['von_h']); b = wand(b09.date(), p['bis_h'])
    alt, da = mr.alt, mr.da
    neu = []
    for i in range(p['tage_zurueck'] - 1, -1, -1):   # die fehlenden Naechte der letzten Tage, die juengste zuletzt (erster Lauf: Rueckblick)
        a_ = a - dt.timedelta(days=i); a_ = wand(a_.date(), p['von_h']); b_ = wand(a_.date() + dt.timedelta(days=1), p['bis_h'])
        if a_.date().isoformat() in da:
            continue
        R = {}
        for e in (E_DREI, E_VD, E_ABG, E_NGP, E_HKP, E_PFL[2], E_T24) + ((E_EST,) if PM_ANHEBUNG else ()) + ((E_PFL[0], E_PFL[1]) if PM_SCHICHT else ()):
            R[e] = reihe(m.ha, e, a_ - dt.timedelta(hours=p['vd_vorlauf_h'] + 1), b_)
        pd_ = plan_datei(wand(a_.date(), NACHT['von_h']), verzeichnis)
        plan = None
        if pd_:
            with open(pd_) as fh:
                plan = json.load(fh)
        neu.append(pm_fall(plan, R, a_, b_, p))
    alle = [pm_nachpruefen(z, p) for z in alt] + neu
    heute = next((z for z in reversed(alle) if z['datum'] == a.date().isoformat()), None)
    status, txt = pm_urteil(heute, p)
    r = ergebnis(alle, p['grenzen'][0], p['grenzen'][1], 'fehl_kwh')
    rn = ergebnis([z for z in alle if (_f(z.get('ng_min')) or 0.0) >= p['ng_min_nacht']], p['grenzen'][0], p['grenzen'][1], 'fehl_kwh', n_min=2)
    kk = lambda x: '-' if x is None else ('%+.1f' % x).replace('.', ',')
    r.update({'status': status, 'beob_status': r['status'], 'neu': len(neu), 'stand': jetzt.isoformat(timespec='seconds'),
              'zeile': heute, 'leser': 'Gesamtstatus und Hinweis; Median fuer den NG-Term (noch kein Leser)',
              'ng': {'wert': rn['wert'], 'n': rn['n'], 'status': rn['status']},
              'text': '%s . Mehr-Entnahme Median %s kWh (n %d), NG-Naechte %s (n %d)' % (txt, kk(r['wert']), r['n'], kk(rn['wert']), rn['n'])})
    mr.zeige(neu, still, lambda z: '  puffer %s  Plan %5s -> %5s (%5s)  gemessen %5s -> %5s (%5s)  fehl %5s  NG %4s min  Haus %4s min  %s' % (
        z['datum'], z['plan_von_kwh'], z['plan_bis_kwh'], z['plan_entnahme_kwh'], z['mess_von_kwh'], z['mess_bis_kwh'],
        z['mess_entnahme_kwh'], z['fehl_kwh'], z['ng_min'], z['haus_min'], z['grund']))
    mr.schreibe(neu, schreiben)
    return r


E_NGSOLL = _rolle('ng.mischer_soll_c')
# ---------------- V21 HAUS_TAG_V1: der Hauskreis in kW je K aus der Tagesbilanz 07:00 -> 07:00 ----------------
# 14.10.2026 (Div. 296): das Nachtfenster (V20) mass 0,09-0,13 kW/K, die Tagesbilanzen 0,25-0,4 -- nachts zieht die
# Fussbodenheizung weniger als im Tagesmittel, das den Puffer leert. Je Tag: was den Puffer verlassen hat = Dreiklang(07) -
# Dreiklang(07 + 24 h) + ISG-Waerme (produced_heating, zaehlt nur die WP) - Stehverlust (K_STEH x (T_Puffer - 20) x 24 h, T aus
# den Viertelwerten); geteilt durch die Gradstunden der Hauspumpe (20 C - ETA-aussen, je Viertel mit Pumpe Ein). Gueltig nur
# ohne Holz, ohne nennenswerte Solarthermie (sie heizt den Puffer, ohne gezaehlt zu sein), ohne Verdichter in den 3 h vor beiden
# Enden (der Dreiklang misst sonst die Schichtung), mit Puffer an beiden Enden >= 5 kWh und NG-Mischer-Soll <= 18 C (Mischer
# zu, 14.10. gemessen). Widerlegt, wenn ein sonniger Tag ohne Holz einen kleineren Wert gibt als die truebe Nachbarschaft um
# mehr als ein Drittel (dann zaehlt der Kollektor doch) -- dann kp_max_min senken.
# MESSREIHE_V1 (17.10.2026): HAUS_TAG/HAUS_KWK abgenommen (Kern-Lauf 15.10.) und mit dem Nachtfenster V20 weg; haus_kwk.csv bleibt Zeuge.
HT = {'von_h': 7, 'tage_zurueck': 10, 'vd_vorlauf_h': 3.0, 'abgas_max_c': 50.0, 'drei_min_kwh': 5.0, 'ng_soll_max_c': 18.0,
      'k_steh': 0.0178, 't_ref_c': 20.0, 'gs_min': 40.0, 'kp_max_min': 60.0, 'isg_max_kwh': 250.0,   # k_steh: Kern 01.10. (n 10)
      'grenzen': (0.15, 0.8)}
KOPF_HT = ['datum', 'drei_von_kwh', 'drei_bis_kwh', 'isg_kwh', 'steh_kwh', 'haus_kwh', 'gradstunden', 'haus_kw_k', 'pumpe_h', 'kp_min',
           'ng_soll_max_c', 't_puffer_c', 'aussen_mittel_c', 'gueltig', 'grund']


def ht_fenster(jetzt, p=HT):
    """Der juengste volle Tag 07:00 -> 07:00 Wanduhr: vor heute 07:15 der Tag davor. Rein."""
    j = fest(jetzt); b = wand(j.date(), p['von_h'])
    if j < b + dt.timedelta(minutes=15):
        b = wand(j.date() - dt.timedelta(days=1), p['von_h'])
    return wand(b.date() - dt.timedelta(days=1), p['von_h']), b


def ht_fall(R, a, b, p=HT):
    """Ein Tag [a, b] -> Zeile KOPF_HT. R: {entity: [(t, state)]}. Rein, testbar."""
    g = lambda e, t: _f(wert_an(R.get(e, []), t))
    dv, db = g(E_DREI, a), g(E_DREI, b)
    iv, ib = g(E_ISG_W, a), g(E_ISG_W, b)
    isg = ib - iv if None not in (iv, ib) else None
    vd = werte_in(R.get(E_VD, []), a - dt.timedelta(hours=p['vd_vorlauf_h']), a) + werte_in(R.get(E_VD, []), b - dt.timedelta(hours=p['vd_vorlauf_h']), b)
    ab = [_f(v) for v in werte_in(R.get(E_ABG, []), a, b)]
    kps = [(a, wert_an(R.get(E_KP, []), a))] + [(t, v) for t, v in R.get(E_KP, []) if a < t < b]   # Zahl, > 0 = laeuft (wie hk_roh)
    kp_min = sum((n_ - t).total_seconds() / 60.0 for (t, v), (n_, _) in zip(kps, kps[1:] + [(b, None)]) if (_f(v) or 0.0) > 0)
    ngs = [_f(v) for v in werte_in(R.get(E_NGSOLL, []), a, b)]; ngs_max = max([x for x in ngs if x is not None], default=None)
    h = (b - a).total_seconds() / 3600.0
    gs = 0.0; ta = []; tp = []; ph = 0.0; t_ = a
    while t_ < b:
        x = g(E_TA, t_)
        if x is not None:
            ta.append(x)
        if wert_an(R.get(E_HKP, []), t_) == 'Ein':
            ph += 0.25
            if x is not None:
                gs += max(0.0, p['t_ref_c'] - x) * 0.25
        y = [g(e, t_) for e in E_PFL]
        if None not in y:
            tp.append(sum(y) / 3.0)
        t_ += dt.timedelta(minutes=15)
    t_p = sum(tp) / len(tp) if len(tp) >= 0.9 * h * 4 else None
    steh = p['k_steh'] * max(0.0, t_p - p['t_ref_c']) * h if t_p is not None else None
    haus = dv - db + isg - steh if None not in (dv, db, isg, steh) else None
    if None in (dv, db):
        ok, gr = 0, 'Dreiklang unlesbar'
    elif isg is None or not (0.0 <= isg <= p['isg_max_kwh']):
        ok, gr = 0, 'ISG-Waerme unlesbar oder unplausibel (%s)' % ('-' if isg is None else '%.0f kWh' % isg)
    elif min(dv, db) < p['drei_min_kwh']:
        ok, gr = 0, 'Puffer leer an einem Ende (%.1f / %.1f kWh) -- die Bilanz ist gekappt' % (dv, db)
    elif any(x != 'off' for x in vd):
        ok, gr = 0, 'Verdichter lief in den 3 h vor 07:00 oder unlesbar (der Dreiklang misst dann die Schichtung)'
    elif any(x is None for x in ab) or max(ab) >= p['abgas_max_c']:
        ok, gr = 0, 'Holz oder Abgas unlesbar'
    elif any(_f(x) is None for x in werte_in(R.get(E_KP, []), a, b)):
        ok, gr = 0, 'Kollektorpumpe unlesbar'
    elif kp_min > p['kp_max_min']:
        ok, gr = 0, 'Solarthermie %.0f min (ungezaehlte Waerme im Puffer)' % kp_min
    elif ngs_max is None or ngs_max > p['ng_soll_max_c']:
        ok, gr = 0, 'NG-Kreis zieht (Mischer-Soll bis %s C)' % ('-' if ngs_max is None else '%.1f' % ngs_max)
    elif t_p is None or len(ta) < 0.9 * h * 4:
        ok, gr = 0, 'Puffer- oder Aussenfuehler unlesbar'
    elif gs < p['gs_min']:
        ok, gr = 0, 'zu mild oder Pumpe aus (%.0f Gradstunden)' % gs
    else:
        ok, gr = 1, 'OK'
    hk = haus / gs if ok else None
    return {'datum': a.date().isoformat(), 'drei_von_kwh': _r(dv, 1), 'drei_bis_kwh': _r(db, 1), 'isg_kwh': _r(isg, 1), 'steh_kwh': _r(steh, 2),
            'haus_kwh': _r(haus, 1), 'gradstunden': _r(gs, 1), 'haus_kw_k': _r(hk, 4), 'pumpe_h': _r(ph, 2), 'kp_min': round(kp_min),
            'ng_soll_max_c': _r(ngs_max, 1), 't_puffer_c': _r(t_p, 1), 'aussen_mittel_c': _r(sum(ta) / len(ta) if ta else None, 1),
            'gueltig': ok, 'grund': gr}


def param_haus_tag(m, jetzt, schreiben, still, dirpfad=None, p=HT, urlaub=None):
    """Die Tage der letzten tage_zurueck -> haus_tag.csv (je Datum einmal) -> Median der juengsten 14 gueltigen (mind. 5).
    Leser: sensor.modell haus_kw_k, Waermeplan HAUS_KERN_V1."""
    mr = Messreihe(os.path.join(dirpfad or DIR, 'haus_tag.csv'), KOPF_HT)
    a, b = ht_fenster(jetzt, p)
    alt, da = mr.alt, mr.da
    neu = []
    for i in range(p['tage_zurueck'] - 1, -1, -1):
        a_ = wand((a - dt.timedelta(days=i)).date(), p['von_h']); b_ = wand(a_.date() + dt.timedelta(days=1), p['von_h'])
        if a_.date().isoformat() in da:
            continue
        R = {e: reihe(m.ha, e, a_ - dt.timedelta(hours=p['vd_vorlauf_h'] + 1), b_)
             for e in (E_DREI, E_ISG_W, E_VD, E_ABG, E_KP, E_HKP, E_NGSOLL, E_TA) + tuple(E_PFL)}
        neu.append(ht_fall(R, a_, b_, p))
    r = ergebnis(urlaub_aus(alt + neu, urlaub, p['von_h'], 24)[0], p['grenzen'][0], p['grenzen'][1], 'haus_kw_k')   # URLAUB_LERN_V1
    z = next((x for x in reversed(alt + neu) if x['datum'] == a.date().isoformat()), None)
    kk = lambda x: '-' if x in (None, '') else ('%.3f' % float(x)).replace('.', ',')
    r.update({'neu': len(neu), 'zeile': z, 'quelle': 'Tagesbilanz 07-07 (HAUS_TAG_V1)',
              'text': 'Hauskreis %s kW je K unter 20 C (n %d; Tagesbilanz 07-07, 0,371 = ETA-Auslegung) . Tag %s: %s' % (
                  kk(r.get('wert')), r['n'], (z or {}).get('datum', '-'),
                  ('%s kW/K' % kk(z.get('haus_kw_k'))) if z and str(z.get('gueltig')) == '1' else (z or {}).get('grund', '-'))})
    mr.zeige(neu, still, lambda x: '  tag   %s  Dreiklang %5s -> %5s  ISG %5s  Steh %5s  Haus %6s kWh  Gradstd %6s  Pumpe %5s h  -> %7s kW/K  Solar %4s min  NG-Soll %5s  %s' % (
        x['datum'], x['drei_von_kwh'], x['drei_bis_kwh'], x['isg_kwh'], x['steh_kwh'], x['haus_kwh'], x['gradstunden'],
        x['pumpe_h'], x['haus_kw_k'], x['kp_min'], x['ng_soll_max_c'], x['grund']))
    mr.schreibe(neu, schreiben)
    return r


# ---------------- V43 HEIZ_ROH_V1: Rohwerte fuer den Heizbedarf eines Hauses, dessen Waermeplan aus Angaben rechnet ----------------
# 22.12.2026 (Nutzer 12:24: "Ist das universell?"; BAU_2026-12-81 Par. 6). haus_kw_k oben misst nur den Referenzstandort (Fuehler im Heizkreis). Hier je
# Kalendertag, was jedes Haus mit Heizungs-Waermepumpe hat: Zaehler Waerme Heizen > Zaehler Strom Heizen > Stromaufnahme, dazu Puffer, Holz, Solarthermie,
# Heizstab. Gedeutet wird hier nichts: das tut basis/heizlerner.py mit dem, was der Plan von diesem Haus weiss. Leser: waermefelder.py, lernkarte.py.
# Eine Groesse, ein Lerner: am Referenzstandort (Regler der Heizgerade, puffer.inhalt_kwh nicht in ohne_vorlage) bleibt es bei haus_kw_k.
HEIZ_ROH = True   # Rueckweg: sed -i 's/^HEIZ_ROH = True/HEIZ_ROH = False/' ~/modell.py -- die Reihe wird nicht mehr laenger; ein Ja des Menschen gilt weiter (zurueck: HEIZ_LERNER = False in waermefelder.py)
HB = {'tage_zurueck': 9, 'abgas_c': 50.0, 'pumpe_an': 0.5, 'luecke_h': 2.0, 'zeit_s': 40}   # rund 10 Tage haelt HA den Verlauf; so lange darf ein Nebenfuehler schweigen; so lange misst ein Lauf


def hb_aus():
    """-> None (dieses Haus lernt) oder der Grund. Wirft bei unlesbarem Standort."""
    if not HEIZ_ROH:
        return 'AUS: HEIZ_ROH = False'
    for p_ in ('haus', 'waermepumpe'):
        if _ohne_platz(p_):
            return 'AUS: ohne %s an diesem Standort (Platz leer)' % p_
    if basis_anlage.hat_platz('puffer') and 'puffer.inhalt_kwh' not in basis_anlage.ohne_vorlage():
        return 'AUS: hier lernt haus_kw_k'
    if not heizlerner.wp_am_haus(basis_anlage.dinge()):
        return 'AUS: die Waermepumpe heizt nur das Warmwasser'
    return None


def hb_da(k):
    """Rolle -> entity_id oder None, wenn sie hier fehlt."""
    try:
        return basis_anlage.ent(k)
    except basis_anlage.RolleFehlt:
        return None


def hb_quelle(nur=('waerme', 'strom', 'leistung')):
    """-> (quelle, [entity_id]): waerme | strom | leistung, sonst (None, [])."""
    for q, k in (('waerme', 'wp.waerme_heizen_kwh'), ('strom', 'wp.strom_heizen_kwh')):
        e = hb_da(k) if q in nur else None
        if e:
            return q, [e]
    try:
        l = basis_anlage.liste('wp.el_w')
    except basis_anlage.RolleFehlt:
        l = None
    return ('leistung', list(l)) if l else (None, [])


def hb_mal(m, e, nach):
    """Faktor der Einheit von e auf nach (kWh, W). Ohne Einheit: wie der Katalog. None = eine andere Groesse."""
    try:
        u = (m.ha.get('/api/states/' + e).get('attributes') or {}).get('unit_of_measurement')
    except ur.HTTPError as x:
        if x.code == 404:   # die Entity gibt es nicht mehr: dieses Feld bleibt leer, die anderen nicht
            return None
        raise
    if u is None:
        return 1.0
    f_ = {'MJ': 1 / 3.6, 'GJ': 1000 / 3.6}.get(u) if nach == 'kWh' else None
    try:
        return f_ or basis_norm.umrechnen(1.0, u, nach)
    except ValueError:
        return None


def hb_zaehler(r, a, b):
    """Verlauf eines Zaehlers -> Zuwachs in [a, b) oder None. Faellt er (neuer Tag, neuer Zaehler), beginnt er neu; ein kurzes Loch zaehlt nicht doppelt. Rein."""
    v = [(t, _f(x)) for t, x in r]
    offen = not v or v[-1][1] is None or not math.isfinite(v[-1][1])   # am Tagesende tot: der Rest des Tages fehlt
    v = [(t, x) for t, x in v if x is not None and math.isfinite(x) and t < b]
    if offen or not v or v[0][0] > a + dt.timedelta(hours=1):   # am Tagesanfang unbekannt: der Zuwachs waere zu klein
        return None
    s_, hoch = 0.0, v[0][1]
    for i, (t, x) in enumerate(v[1:], 1):
        if x >= hoch:
            s_ += x - hoch; hoch = x
        elif i + 1 < len(v) and v[i + 1][1] >= hoch:   # ein einzelner Ausreisser nach unten
            continue
        else:
            hoch = x
    return s_


def hb_mit(r, a, b):
    """Verlauf [(Zeit, Zahl oder None)] -> [(Zahl, Stunden)] oder None, wenn er zusammen laenger als luecke_h keine Zahl hatte. Rein."""
    s_ = [(x, max(0.0, (min(n, b) - max(t, a)).total_seconds()) / 3600.0) for (t, x), (n, _) in zip(r, r[1:] + [(b, None)])]
    g = [(x, h) for x, h in s_ if x is not None]
    return g if g and (b - a).total_seconds() / 3600.0 - sum(h for _x, h in g) <= HB['luecke_h'] else None


def hb_leistung(R, a, b):
    """[(Verlauf, Faktor auf W)] je Phase -> (kWh aus der Summe der Betraege, Stunden, in denen alle Phasen eine Zahl hatten). Rein."""
    kwh, std = 0.0, 24.0
    for r, f_ in R:
        h = 0.0
        for (t, x), (n, _) in zip(r, r[1:] + [(b, None)]):
            w = _f(x)
            if w is not None and math.isfinite(w):
                s_ = max(0.0, (min(n, b) - max(t, a)).total_seconds()) / 3600.0
                kwh += abs(w * f_) / 1000.0 * s_; h += s_
        std = min(std, h)
    return kwh, std


def hb_tag(m, tag, q, E):
    """Ein Kalendertag -> Zeile heizlerner.KOPF_ROH. Was hier nicht messbar ist, bleibt leer: dann zaehlt der Tag nicht. Wirft, wenn HA nicht antwortet."""
    a, b = wand(tag, 0), wand(tag + dt.timedelta(days=1), 0)
    z = dict.fromkeys(heizlerner.KOPF_ROH, ''); z.update({'datum': tag.isoformat(), 'quelle': q, 'holz': 0, 'solar_min': 0})
    if q == 'leistung':
        L = [(reihe(m.ha, e, a, b), hb_mal(m, e, 'W')) for e in E]
        if all(f_ is not None for _r, f_ in L):
            w, h = hb_leistung(L, a, b); z.update({'menge_kwh': _r(w, 2), 'stunden': _r(h, 1)})
    else:
        f_ = hb_mal(m, E[0], 'kWh'); w = hb_zaehler(reihe(m.ha, E[0], a, b), a, b)
        if f_ is not None and w is not None:
            z.update({'menge_kwh': _r(w * f_, 2), 'stunden': 24})
    da = lambda p: not _ohne_platz(p)
    zahl_ = lambda e: [(t, _f(x)) for t, x in reihe(m.ha, e, a, b)]
    if da('puffer'):
        F = [[x for x in zahl_(e) if x[1] is not None] for e in (hb_da(k) for k in ('puffer.oben_c', 'puffer.mitte_c', 'puffer.unten_c')) if e]
        if F and all(r and r[0][0] <= a + dt.timedelta(hours=1) for r in F):
            n = len(F)
            mi = [sum(x * (min(u, b) - t).total_seconds() for (t, x), (u, _) in zip(r, r[1:] + [(b, None)])) / (b - r[0][0]).total_seconds() for r in F]
            z.update({'puffer_von_c': _r(sum(r[0][1] for r in F) / n, 2), 'puffer_bis_c': _r(sum(r[-1][1] for r in F) / n, 2), 'puffer_mittel_c': _r(sum(mi) / n, 2)})
    if da('holzkessel'):
        e = hb_da('kessel.abgas_c'); r = hb_mit(zahl_(e), a, b) if e else None
        if r is None and hb_da('kessel.brennt'):   # KESSEL_V1: ohne lesbare Abgastemperatur sagt es der Zustand des Kessels
            r = hb_mit([(t, {'on': HB['abgas_c'], 'off': 0.0}.get(x)) for t, x in reihe(m.ha, hb_da('kessel.brennt'), a, b)], a, b)
        z['holz'] = '' if r is None else int(max(x for x, _h in r) >= HB['abgas_c'])
    if da('solarthermie'):
        e = hb_da('solar.pumpe'); r = hb_mit(zahl_(e), a, b) if e else None
        z['solar_min'] = '' if r is None else _r(sum(h for x, h in r if x > HB['pumpe_an']) * 60.0, 0)
    if da('heizstab'):
        e = hb_da('heizstab.w'); f_ = hb_mal(m, e, 'W') if e else None
        if f_ is not None:
            w, h = hb_leistung([(reihe(m.ha, e, a, b), f_)], a, b)
            z['heizstab_kwh'] = _r(w, 2) if h >= heizlerner.STUNDEN_MIN else ''
    return z


def param_heizbedarf(m, jetzt, schreiben, still, dirpfad=None, heim=None):
    """Die vollen Kalendertage der letzten tage_zurueck, fuer die der Waermeplan eine Aussentemperatur hat -> heizbedarf.csv (je Datum einmal, je Tag
    geschrieben, hoechstens zeit_s lang; der Rest kommt beim naechsten Lauf). Eine andere Quelle beginnt mit dem naechsten Tag."""
    g = hb_aus()
    q, E = hb_quelle() if g is None else (None, [])
    g = g or (None if q else 'AUS: kein Zaehler an der Waermepumpe')
    if g:
        return {'wert': None, 'n': 0, 'status': g, 'text': g}
    temp = (heizlerner.rahmen_lesen(heim or os.path.expanduser('~')) or {}).get('temp') or {}   # ohne Aussentemperatur dieses Tages sagt die Waerme nichts: nicht erst fragen
    mr = Messreihe(os.path.join(dirpfad or DIR, 'heizbedarf.csv'), heizlerner.KOPF_ROH)
    neu, ab_ = [], time.monotonic()
    for i in range(HB['tage_zurueck'], 0, -1):
        t = (fest(jetzt) - dt.timedelta(days=i)).date()
        if t.isoformat() in mr.da or t.isoformat() not in temp:
            continue
        if time.monotonic() - ab_ > HB['zeit_s']:
            break
        neu.append(hb_tag(m, t, q, E))
        mr.schreibe(neu[-1:], schreiben)
    mr.zeige(neu, still, lambda x: '  heiz  %s  %-8s %7s kWh  Puffer %s -> %s  Holz %s  Solar %s min  Stab %s' % tuple(x[k] for k in ('datum', 'quelle', 'menge_kwh', 'puffer_von_c', 'puffer_bis_c', 'holz', 'solar_min', 'heizstab_kwh')))
    n = len(mr.alt) + len(neu)
    return {'wert': None, 'n': n, 'neu': len(neu), 'quelle': q, 'status': 'OK', 'text': 'Heizbedarf: %d Tage gemessen (%s)' % (n, q)}


# ---------------- V47 WP_GEGENPROBE_V1: eingetragene Stromaufnahme der Waermepumpe gegen die Messung ----------------
# 23.12.2026 (Nutzer 22.12. 13:14, BAU_2026-12-84). Der Plan rechnet die Waermepumpe mit einer Leistung aus der Anlage (aufnahme_kw, ohne Angabe WK_VORGABE_KW). Gemessen am
# Verteiler (Haus mit Puffer, 48 h, bau/selbst_besser/echt/viele): halb so gross eingetragen kostet im Januar 0,81 Euro, doppelt so gross im April 0,66 Euro, und im Januar wird das
# Haus 0,3 Grad kaelter. Haeufigster Grund: Heizleistung statt Strom eingetragen. Hier je Kalendertag, was sie im Betrieb wirklich zieht. Der Plan nimmt es nie von
# selbst: die Karte "Was die App gelernt hat" zeigt es, die Angabe aendert der Mensch. Es zaehlen nur kalte Tage: bei mildem Wetter und beim Warmwasser im Sommer zieht eine
# stufenlose viel weniger oder mehr, und wer die Angabe danach aenderte, laege im Winter falsch. Aus: ohne Puffer (dort ist die Angabe nur die Schwelle fuer eigenen Strom), wo
# die App ihr die Leistung selbst vorgibt (sie saehe ihr eigenes Drosseln) und am Referenzstandort (Regler der Heizgerade; dort lernt guetegrad).
WP_GEGENPROBE = True   # Rueckweg: sed -i 's/^WP_GEGENPROBE = True/WP_GEGENPROBE = False/' ~/modell.py
WK = {'tage_zurueck': 9, 'zeit_s': 20, 'stunden': 22.0, 'kalt_c': 5.0,   # so viele Stunden eines Tages muessen gemessen sein; so kalt ist es im Mittel des Tages
      'lauf_h': 1.0, 'lauf_kw': 0.5, 'tief': 0.75, 'tage': (5, 14), 'summe_h': 12.0, 'alt_tage': 60,   # ein Tag zaehlt ab lauf_h; so viele Tage und Stunden braucht ein Urteil; aelter zaehlt nichts
      'angabe': (0.25, 1.8), 'da': (0.6, 2.0), 'stab_kw': 1.3}   # gemessen / Angabe: ausserhalb passt sie nicht. Zu gross: eine reichlich ausgelegte stufenlose zeigt nie ihre volle Leistung, darum so tief.
#                       lauf_kw: mancher Zaehler traegt 200 bis 400 W Dauerlast, das ist kein Verdichter. stab_kw: so viel mehr als die Angabe kann schon ein Heizstab am selben Zaehler sein (die
#                       kleinsten haben 1,5 bis 2 kW), dann kein Urteil; zu klein gibt es also nur bei Angaben unter 1,6 kW, zu gross ab 2,0 kW. Gemessen an 2400 simulierten Haeusern mit richtiger Angabe (bau/
#                       selbst_besser/akku_angabe/wp_welt400.py): 2 falsche Hinweise, mit der Zahl bei -7 Grad eingetragen 7. Der Vergleich mit der mittleren Leistung im Lauf gab an 2000 davon 819.
WK_VORGABE_KW = 2.062   # = grundlast.WP_KW_VORGABE
KOPF_WK = ['datum', 'lauf_kwh', 'lauf_h', 'stunden', 'aussen_c', 'hoch_kw', 'tief_kw']


def wk_plan():
    """-> (kW, angenommen) wie der Plan die Waermepumpe rechnet, oder der Grund, warum es hier nichts zu vergleichen gibt. Welche Speicher der Plan ihr zutraut: dieselbe Regel wie
    grundlast.wp_schaetz_lesen() und der Verteiler (waerme_liste: 'kern')."""
    if not WP_GEGENPROBE:
        return 'AUS: WP_GEGENPROBE = False'
    if _ohne_platz('waermepumpe'):
        return 'AUS: ohne waermepumpe an diesem Standort (Platz leer)'
    if not basis_anlage.hat_platz('puffer'):
        return 'AUS: ohne Puffer rechnet der Plan nicht mit der Leistung'
    if 'puffer.inhalt_kwh' not in basis_anlage.ohne_vorlage():
        return 'AUS: am Referenzstandort lernt guetegrad'
    if basis_anlage.wp_leistung():
        return 'AUS: die App gibt ihr die Leistung vor'
    W = [d for d in basis_anlage.dinge('waermeerzeuger') if d.get('platz') == 'waermepumpe']
    if len(W) != 1:
        return 'AUS: %d Waermepumpen' % len(W)
    k = W[0].get('kennwerte') or {}; P = {str(d['id']): d.get('platz') for d in basis_anlage.dinge('waermespeicher')}
    kette = tuple(P.get(x.strip()) for x in k['speicher'].split(',')) if isinstance(k.get('speicher'), str) else None
    if kette not in (None, ('puffer',), ('warmwasser', 'puffer')):
        return 'AUS: der Plan rechnet diese Waermepumpe nicht'
    kw = _f(k.get('aufnahme_kw'))
    return (kw, False) if kw else (WK_VORGABE_KW, True)


def wk_lauf(V, R, a, b):
    """V: Verlauf 'laeuft' (on/off), R: [(Verlauf, Faktor auf W)] je Phase -> (kWh im Lauf, Stunden im Lauf, Stunden, in denen alles gemessen war, hoch: kW, die sie zusammen
    lauf_h lang erreicht hat, tief: kW, die sie in tief der Laufzeit nicht unterschritten hat). Rein."""
    E = sorted(((max(t, a), i, v) for i, r in enumerate([V] + [r_ for r_, _k in R]) for t, v in r), key=lambda x: x[:2])
    W, kwh, lauf_h, da_h, S = [None] * (len(R) + 1), 0.0, 0.0, 0.0, []
    for (t, i, v), n in zip(E, [e[0] for e in E[1:]] + [b]):
        x = _f(v) if i else {'on': 1.0, 'off': 0.0}.get(str(v))
        W[i] = None if x is None or not math.isfinite(x) else abs(x * R[i - 1][1]) if i else x
        h = max(0.0, (min(n, b) - t).total_seconds()) / 3600.0
        if None in W:
            continue
        da_h += h
        if W[0]:
            kwh += sum(W[1:]) / 1000.0 * h; lauf_h += h; S.append((sum(W[1:]) / 1000.0, h))
    S.sort(reverse=True)

    def stufe(h):   # wie eine Dauerlinie: so viel kW hatte sie zusammen h Stunden lang mindestens
        for kw, dauer in S:
            h -= dauer
            if h <= 1e-9:
                return kw
    return kwh, lauf_h, da_h, stufe(WK['lauf_h']), stufe(WK['tief'] * lauf_h)


def wk_tage(zeilen, heute):
    """Zeilen von wp_strom.csv -> die juengsten Tage, die zaehlen (kalt, ganz gemessen, mit Betrieb): [(hoch, tief, Stunden, Datum)], juengster zuerst. Rein."""
    F = []
    for z in sorted(zeilen, key=lambda z: str(z.get('datum')), reverse=True):
        hoch, tief, h, da, ta = (_f(z.get(x)) for x in ('hoch_kw', 'tief_kw', 'lauf_h', 'stunden', 'aussen_c'))
        if str(z.get('datum')) < (heute - dt.timedelta(days=WK['alt_tage'])).isoformat() or len(F) >= WK['tage'][1]:
            break
        if None not in (hoch, tief, h, da, ta) and h >= WK['lauf_h'] and hoch >= WK['lauf_kw'] and da >= WK['stunden'] and ta <= WK['kalt_c'] and not ausgenommen(z):
            F.append((hoch, tief, h, str(z.get('datum'))[:10]))
    return F


def wk_urteil(F, plan_kw):
    """F: wk_tage() -> {'kw': gemessen im Betrieb, 'angabe': passt | zu_gross | zu_klein, 'faelle': [...]} oder {} (noch zu wenig). Zu gross ist die Angabe erst, wenn auch die
    staerksten Stunden aller Tage weit darunter liegen (sonst traefe es jede stufenlose, die nur wenig zu tun hat), zu klein erst, wenn sie an allen Tagen fast immer weit darueber
    lief, aber nicht so weit, dass es ein Heizstab sein kann; je ein Tag darf anders sein, aber zeigt er sie so stark wie angegeben (da), ist sie nicht zu gross. 'kw' ist genau diese Zahl. Rein."""
    if len(F) < WK['tage'][0] or sum(f[2] for f in F) < WK['summe_h'] or not plan_kw:
        return {}
    hoch, tief = sorted(f[0] for f in F)[-2], sorted(f[1] for f in F)[1]
    lo, hi = (x * plan_kw for x in WK['angabe'])
    da = any(WK['da'][0] <= f[0] / plan_kw <= WK['da'][1] for f in F)
    u = 'zu_gross' if hoch < lo and not da else 'zu_klein' if hi < tief < plan_kw + WK['stab_kw'] else 'passt'; j = 1 if u == 'zu_klein' else 0
    return {'kw': round((hoch, tief)[j], 2), 'angabe': u, 'faelle': [{'datum': f[3], 'kw': round(f[j], 2)} for f in reversed(F)]}


def param_wp_strom(m, jetzt, schreiben, still, dirpfad=None, heim=None):
    """Die vollen Kalendertage der letzten tage_zurueck, fuer die der Waermeplan eine Aussentemperatur hat -> wp_strom.csv (je Datum einmal, hoechstens zeit_s lang) und der
    Vergleich mit dem Plan. Leser: basis/lernkarte.py."""
    p = wk_plan()
    E, v = (None, None) if isinstance(p, str) else (hb_quelle(('leistung',))[1], hb_da('wp.verdichter'))
    temp = (heizlerner.rahmen_lesen(heim or os.path.expanduser('~')) or {}).get('temp')
    g = p if isinstance(p, str) else 'AUS: niemand misst die Leistung der Waermepumpe' if not E else 'AUS: niemand misst, ob die Waermepumpe laeuft' if not v else \
        None if temp else 'AUS: der Waermeplan kennt hier keine Aussentemperatur'   # sie heizt nur Warmwasser, oder der Plan ist noch neu
    if g:
        return {'wert': None, 'n': 0, 'status': g, 'text': g}
    mr = Messreihe(os.path.join(dirpfad or DIR, 'wp_strom.csv'), KOPF_WK)
    neu, ende, grund = [], time.monotonic() + WK['zeit_s'], ''

    def hole(f_, *a_):   # eine haengende Abfrage kostet hoechstens diesen Vergleich, nie den Lauf (er hat fuer alles 300 s)
        m.ha.zeit_s = ende - time.monotonic()
        if m.ha.zeit_s < 0.5:
            raise TimeoutError('die Zeit reicht heute nicht')
        return f_(*a_)
    try:
        for i in range(WK['tage_zurueck'], 0, -1):
            t = (fest(jetzt) - dt.timedelta(days=i)).date(); T = [x for x in map(_f, temp.get(t.isoformat()) or []) if x is not None]
            if t.isoformat() in mr.da or not T:
                continue
            a, b = wand(t, 0), wand(t + dt.timedelta(days=1), 0)
            L = [(hole(reihe, m.ha, e, a, b), hole(hb_mal, m, e, 'W')) for e in E]
            if any(f_ is None for _r2, f_ in L):   # keine Leistung oder gerade nicht da: beim naechsten Lauf wieder
                break
            kwh, lauf_h, da_h, hoch, tief = wk_lauf(hole(reihe, m.ha, v, a, b), L, a, b)
            if not da_h:   # HA hat (noch) keinen Verlauf dieses Tages
                continue
            neu.append({'datum': t.isoformat(), 'lauf_kwh': _r(kwh, 2), 'lauf_h': _r(lauf_h, 2), 'stunden': _r(da_h, 1), 'aussen_c': _r(sum(T) / len(T), 1),
                        'hoch_kw': _r(hoch, 2), 'tief_kw': _r(tief, 2)})
            mr.schreibe(neu[-1:], schreiben)
    except OSError as x:   # Home Assistant antwortet langsam oder gar nicht: Urteil aus den Tagen, die da sind; der Rest morgen
        grund = ' . Verlauf nicht ganz gelesen (%s)' % str(x)[:60]
    finally:
        m.ha.zeit_s = HA.zeit_s
    mr.zeige(neu, still, lambda x: '  wp    %s  im Betrieb %6s h  %6s kWh  staerkste Stunde %s kW, meist ab %s kW  (gemessen %s h, aussen %s C)' % tuple(x[k] for k in ('datum', 'lauf_h', 'lauf_kwh', 'hoch_kw', 'tief_kw', 'stunden', 'aussen_c')))
    F = wk_tage(mr.alt + neu, jetzt.date()); u = wk_urteil(F, p[0])
    return dict({'wert': None, 'n': len(F), 'neu': len(neu), 'plan_kw': round(p[0], 2), 'angenommen': p[1], 'status': 'OK' if u else 'ZU WENIG: %d gueltige Faelle (mind. %d)' % (len(F), WK['tage'][0]),
                 'text': 'Waermepumpe im Betrieb %s kW gemessen, der Plan rechnet mit %s kW%s' % (u.get('kw', '-'), round(p[0], 2), ' (keine Angabe)' if p[1] else '') + grund}, **u)


# ---------------- V44 ZEUGNIS_V1: was der erste Plan des Tages erwartet hat, neben dem, was die Zaehler sagen ----------------
# 22.12.2026 (Nutzer 14:14 und 14:27; BAU_2026-12-83 B, BAU_2026-12-84 Regel 11). Je Stunde des vergangenen Tages eine Zeile zeugnis.KOPF_ROH in
# ~/modell/zeugnis.csv. Gedeutet wird hier nichts: das tut basis/zeugnis.py (Leser: lernkarte.py, heizlerner.py). Stellt nichts, der Plan liest es nicht.
# Netz, Akku und die Lasten ausserhalb der Grundlast kommen aus grundlast.standort_lesen(): was die Grundlast abzieht, geht auch hier vom Bedarf ab.
ZEUGNIS = True   # Rueckweg: sed -i 's/^ZEUGNIS = True/ZEUGNIS = False/' ~/modell.py -- die Datei wird nicht mehr laenger, nach vier Tagen fehlt die Karte
ZG = {'tage_zurueck': 2,      # so weit reichen die Plan-Dateien (200 Stueck)
      'zeit_s': 40, 'fehlt_min': 5.0,
      'steht_w': 50.0, 'steht_min': 90.0}   # wie lernen.py HALTE_AKTIV: ein Wert im Betrieb, der so lange exakt steht, ist ein haengender Zaehler


def zg_leistung(r, f_, a, b, steht=True, schritt=3600.0):
    """Verlauf [(Zeit, Zustand)] und Faktor auf W -> je volle Stunde (oder schritt Sekunden) ab a (positive kWh, negative kWh) oder None (laenger als fehlt_min je Stunde
    unbekannt). Rein."""
    n = int(round((b - a).total_seconds() / schritt))
    if f_ >= 1000.0 and not any(re.search(r'\.\d\d', str(x)) for _t, x in r):   # ein kW-Zaehler mit hoechstens einer Nachkommastelle steht nachts von selbst stundenlang gleich
        steht = False
    pos, neg, da = [0.0] * n, [0.0] * n, [0.0] * n
    for (t, x), (u, _) in zip(r, r[1:] + [(b, None)]):
        w = _f(x)
        if w is None or not math.isfinite(w) or (steht and abs(w * f_) > ZG['steht_w'] and (u - t).total_seconds() > ZG['steht_min'] * 60.0):
            continue
        s0, s1 = max(0.0, (t - a).total_seconds()), min((b - a).total_seconds(), (u - a).total_seconds())
        while s0 < s1:
            i = int(s0 // schritt); e_ = min(s1, (i + 1) * schritt)
            da[i] += e_ - s0
            if w * f_ >= 0:
                pos[i] += w * f_ * (e_ - s0) / 3.6e6
            else:
                neg[i] -= w * f_ * (e_ - s0) / 3.6e6
            s0 = e_
    return [(p, q) if d >= schritt * (1.0 - ZG['fehlt_min'] / 60.0) else None for p, q, d in zip(pos, neg, da)]


def zg_spitze(r, f_, a, b, vz=1.0):
    """wie zg_leistung -> je Stunde (hoechster Wert in kW, wie viele der 12 Proben hoechstens zeugnis.BAND darunter liegen) in Richtung vz oder None. Rein."""
    out, w = [], [(t, _f(x)) for t, x in r]
    for i in range(int(round((b - a).total_seconds() / 3600.0))):
        P = [wert_an(w, a + dt.timedelta(hours=i, minutes=5 * k + 2.5)) for k in range(12)]
        P = [max(0.0, vz * x * f_ / 1000.0) for x in P if x is not None and math.isfinite(x)]
        out.append((max(P), sum(x >= max(P) * (1.0 - zeugnis.BAND) for x in P) if max(P) > 0.05 else 0) if len(P) >= 10 else None)
    return out


def zg_plaene(heute, verzeichnis=None, dirpfad=None, schreiben=True):
    """Der erste Plan von heute und der letzten tage_zurueck Tage -> {Tag: (Name, Stunden)}. Sie werden gemerkt (zeugnis_plan.json): der Verteiler behaelt nur 200 Plaene, ein
    Tag, dessen Zaehler HA heute nicht nennt, laesst sich morgen nur so noch vergleichen."""
    pf = os.path.join(dirpfad or DIR, 'zeugnis_plan.json')
    try:
        with open(pf) as fh:
            alt = json.load(fh)
        alt = {d: (str(v[0]), {int(t): dict(x) for t, x in v[1].items()}) for d, v in alt.items()}
    except (OSError, ValueError, TypeError, AttributeError, IndexError, KeyError):
        alt = {}
    neu = {}
    for i in range(ZG['tage_zurueck'] + 1):
        t = heute - dt.timedelta(days=i)
        name, P = zg_plan(t, verzeichnis)
        if P:
            neu[t.isoformat()] = (name, P)
        elif t.isoformat() in alt:
            neu[t.isoformat()] = alt[t.isoformat()]
    if schreiben and neu != alt:
        os.makedirs(os.path.dirname(pf), exist_ok=True)
        with open(pf + '.tmp', 'w') as fh:
            json.dump(neu, fh)
        os.replace(pf + '.tmp', pf)
    return neu


def zg_plan(tag, verzeichnis=None):
    """Der erste Plan des Tages (Stand 00:xx) -> (Name, {Stunde in s seit 1970: {feld: kWh}}) oder (None, {}). Eine Stunde zaehlt nur mit vier Vierteln."""
    L = sorted(glob.glob(os.path.join(verzeichnis or os.path.join(HOME, 'verteiler'), 'plan_%s_00*.json' % tag.strftime('%Y%m%d'))))
    if not L:
        return None, {}
    with open(L[0]) as fh:
        p = json.load(fh)
    r = p['reihen']; fx = _f(((p.get('attr') or {}).get('pv_faktor') or {}).get('wert')) or 1.0
    je = {}
    for i, x in enumerate(p['zeiten']):
        je.setdefault(int(dt.datetime.fromisoformat(x).timestamp()) // 3600 * 3600, []).append(i)
    s = lambda k, ix: sum(float(r[k][i]) for i in ix) if k in r else 0.0
    out = {}
    for t, ix in je.items():
        if len(ix) == 4:   # die Zuschlaege der Messung um Mitternacht (live) sind keine Prognose, wie in plan_summen
            pv = s('pv', ix)
            out[t] = {'pv_roh': pv / fx, 'pv_plan': pv, 'haus_plan': s('haushalt', ix) - s('live', ix), 'wp_plan': s('wp_el', ix), 'bezug_plan': s('netz', ix), 'einsp_plan': s('export', ix), 'auto_plan': s('auto', ix)}
    return os.path.basename(L[0])[5:-5], out


def zg_quellen():
    """Der Standort -> {Groesse: [Messung, ...]}; [] = gibt es hier nicht (0), None = nicht messbar (leer). Messung: e (entity_id), art plus | minus | netto | betrag
    (welcher Teil der Leistung zaehlt), steht (ein Wert, der im Betrieb lange exakt steht, ist ein haengender Zaehler). soc, pv_ab: entity_id oder None."""
    import grundlast
    S = grundlast.standort_lesen()
    x = lambda e, art='plus', steht=False: {'e': e, 'art': art, 'steht': steht}
    q = lambda e, art='plus', steht=True: [x(e, art, steht)] if e else None
    akku, A = not _ohne_platz('hausakku'), [(n, e) for n, e, _f_ in S['abzug'] if n != 'wp.el_w']
    Q = {'netz': q(S['netz'], 'netto'), 'pv': [] if _ohne_platz('pv') else q(S['pv']), 'haus': q(hb_da('haus.grundlast_kw')),
         # der Akku darf stundenlang gleich stark laden: das ist sein Anschlag, kein haengender Zaehler
         'laden': [] if not akku else q(S['akku_ein'], steht=False) or q(S['akku_netto'], 'minus', False), 'entladen': [] if not akku else q(S['akku_aus'], steht=False) or q(S['akku_netto'], steht=False),
         'wp': [] if _ohne_platz('waermepumpe') else [x(e, 'betrag') for e in S.get('wp_phasen') or []] or None,
         'auto': [] if _ohne_platz('auto') else q(next((e for n, e in A if n == 'auto.w'), None), steht=False),
         'stab': [x(e) for n, e in A if n != 'auto.w'], 'zusatz': [], 'soc': hb_da('akku.soc') if akku else None, 'pv_ab': None}
    if Q['auto'] and S.get('auto_evcc'):   # WEITERE_LADEPUNKTE_V1 (grundlast.py V14): die weiteren Wallboxen an evcc stecken nicht mehr im Verbrauch des Hauses
        W = grundlast.ladepunkte_gemerkt()
        Q['auto'] = None if any(not w['entity'] for w in W) else Q['auto'] + [x(w['entity']) for w in W]   # ohne Zaehler in HA weiss niemand, was dort geladen wurde
    if not _ohne_platz('heizstab') and 'heizstab.w' not in [n for n, _e in A]:
        Q['stab'] = None   # ein Heizstab ohne Messung: niemand weiss, was er sich geholt hat
    for d in basis_anlage.dinge('stromspeicher'):
        R = d.get('rollen') or {}
        if d.get('platz') in ('hausakku', 'auto'):
            continue
        if not isinstance(R.get('netto_w'), str):
            Q['zusatz'] = None
            break
        if d.get('platz') == 'zusatzakku' and basis_anlage.hat_platz('pv_zusatzakku'):   # er laedt aus seiner eigenen PV, das sieht das Hausnetz nicht; und
            Q['pv_ab'] = R['netto_w']                                                      # seine Abgabe steckt in pv.w (lernen.py PV_OHNE_ZUSATZAKKU_V1)
            Q['zusatz'] += [x(R['netto_w'])] + ([dict(x(R['ac_in_w']), mal=-1.0)] if isinstance(R.get('ac_in_w'), str) else [])
        else:
            Q['zusatz'].append(x(R['netto_w'], 'netto'))
    return Q


class ZgSpaet(Exception):
    """HA antwortet zu langsam: das Zeugnis ist nur Anzeige und darf den Lauf nicht aufhalten"""


class ZgHoler:
    """Die Verlaeufe eines Zeitraums aus HA, je Entity einmal geholt -- im selben Lauf auch fuer den naechsten Holer desselben Zeitraums (m.zg_verlauf, gesetzt in lauf()).
    Wirft ZgSpaet, wenn die Frist (time.monotonic) vor einer Abfrage um ist; laenger als ihr Rest haengt auch die einzelne nicht."""
    TEIL = {'plus': lambda v: v[0], 'minus': lambda v: v[1], 'netto': lambda v: v[0] - v[1], 'betrag': lambda v: v[0] + v[1]}

    def __init__(self, m, a, b, frist=None, schritt=3600.0):
        self.m, self.a, self.b, self.frist, self.schritt = m, a, b, frist, schritt
        self.roh = getattr(m, 'zg_verlauf', {}).setdefault((a, b), {})
        self.n = int(round((b - a).total_seconds() / schritt)); self.leer = [None] * self.n

    def rechtzeitig(self):
        if self.frist is None:
            return
        rest = self.frist - time.monotonic()
        if rest <= 0.0:
            raise ZgSpaet('HA antwortet zu langsam, der Tag kommt morgen dran')
        self.m.ha.zeit_s = max(1.0, min(HA.zeit_s, rest))

    def hole(self, e):   # -> (Verlauf, Faktor auf W oder None)
        if e not in self.roh:
            self.rechtzeitig()
            f_ = hb_mal(self.m, e, 'W')
            self.roh[e] = (reihe(self.m.ha, e, self.a, self.b) if f_ is not None else [], f_)
        return self.roh[e]

    def zahlen(self, e):   # -> [(Zeit, Zahl oder None)] ohne Umrechnung (Ladestand)
        if ('zahl', e) not in self.roh:
            self.rechtzeitig()
            self.roh['zahl', e] = [(t, _f(x)) for t, x in reihe(self.m.ha, e, self.a, self.b)]
        return self.roh['zahl', e]

    def fluss(self, e, steht):   # je Schritt (positive kWh, negative kWh) oder None
        r, f_ = self.hole(e)
        return self.leer if f_ is None else zg_leistung(r, f_, self.a, self.b, steht, self.schritt)

    def summe(self, L):   # Messungen aus zg_quellen() -> je Schritt kWh oder None
        if L is None:
            return self.leer
        R = [[None if v is None else self.TEIL[x['art']](v) * x.get('mal', 1.0) for v in self.fluss(x['e'], x['steht'])] for x in L]
        return [None if any(r[i] is None for r in R) else sum(r[i] for r in R) for i in range(self.n)]


def zg_tag(m, tag, Q, plan, frist=None):
    """Ein Kalendertag, sein erster Plan (Name, Stunden) -> ([Zeile zeugnis.KOPF_ROH] je Stunde, [Groessen, die es hier gibt, die aber den ganzen Tag fehlen]).
    Was nicht messbar ist, bleibt leer. Wirft, wenn HA nicht antwortet, und ZgSpaet, wenn die Frist (time.monotonic) vor einer Abfrage um ist."""
    name, P = plan
    a, b = wand(tag, 0), wand(tag + dt.timedelta(days=1), 0)
    H = ZgHoler(m, a, b, frist); n, leer, summe = H.n, H.leer, H.summe

    def spitze(L):
        if not L:
            return leer
        r, f_ = H.hole(L[0]['e'])
        return leer if f_ is None else zg_spitze(r, f_, a, b, -1.0 if L is Q['netz'] or L[0]['art'] == 'minus' else 1.0)
    I = {k + '_ist': summe(Q[k]) for k in ('pv', 'haus', 'wp', 'laden', 'entladen', 'auto', 'stab', 'zusatz')}
    netz = H.fluss(Q['netz'][0]['e'], True) if Q['netz'] else leer
    I['bezug_ist'], I['einsp_ist'] = [v and v[0] for v in netz], [v and v[1] for v in netz]
    if Q['pv_ab'] and Q['pv']:
        I['pv_ist'] = [None if p is None or x is None else max(0.0, p - x[0]) for p, x in zip(I['pv_ist'], H.fluss(Q['pv_ab'], False))]
    ex, la = spitze(Q['netz']), spitze(Q['laden'])
    soc = H.zahlen(Q['soc']) if Q['soc'] else []
    Z = []
    for i in range(n):
        t = a + dt.timedelta(hours=i); p = P.get(int(t.timestamp())) or {}
        z = {'stunde': t.astimezone(TZ).isoformat(timespec='seconds'), 'plan': name, 'soc_ist': _r(wert_an(soc, t + dt.timedelta(hours=1)), 1),
             'einsp_spitze': _r(ex[i] and ex[i][0], 3), 'einsp_dort': '' if ex[i] is None else ex[i][1], 'laden_dort': '' if la[i] is None else la[i][1]}
        z.update({k: _r(p.get(k), 4) for k in zeugnis.PLAN}); z.update({k: _r(I[k][i], 4) for k in zeugnis.IST})
        Z.append(z)
    return Z, [k for k in ('netz', 'pv', 'haus', 'wp', 'laden', 'entladen', 'auto', 'stab', 'zusatz') if Q[k] and all(v is None for v in I[{'netz': 'bezug'}.get(k, k) + '_ist'])]


def param_zeugnis(m, jetzt, schreiben, still, dirpfad=None, verzeichnis=None):
    """Die vollen Kalendertage der letzten tage_zurueck -> zeugnis.csv, jeder Tag einmal; aelter als TAGE_MAX faellt heraus. Ein Tag, dessen erster Plan fehlt, fehlt auch hier.
    Nennt HA eine Groesse den ganzen Tag nicht, wartet der Tag, solange er sich noch holen laesst; ein Tag ganz ohne Zaehler wird nie abgelegt."""
    if not ZEUGNIS:
        return {'wert': None, 'n': 0, 'status': 'AUS: ZEUGNIS = False', 'text': 'AUS'}
    pf = os.path.join(dirpfad or DIR, 'zeugnis.csv')
    heute = fest(jetzt).date()
    alt = [z for z in zeugnis.roh_lesen(pf) if str(z.get('stunde'))[:10] >= (heute - dt.timedelta(days=zeugnis.TAGE_MAX)).isoformat()]
    da = {z['stunde'][:10] for z in alt}
    neu, Q, frist, grund, st = [], None, time.monotonic() + ZG['zeit_s'], [], 'OK'
    PL = zg_plaene(heute, verzeichnis, dirpfad, schreiben)
    for i in range(ZG['tage_zurueck'], 0, -1):
        t = (heute - dt.timedelta(days=i)).isoformat()
        if t in da or t not in PL:
            continue
        try:
            Q = Q or zg_quellen()
            Z, tot = zg_tag(m, heute - dt.timedelta(days=i), Q, PL[t], frist)
        except ZgSpaet as e:
            grund.append(str(e))
            break
        except Exception as e:   # noqa: BLE001 -- was schon gemessen ist, bleibt
            st = 'FEHLER: %s' % (str(e) or type(e).__name__)[:120]
            break
        if tot and (i == 1 or len(tot) == sum(1 for k in Q if k not in ('soc', 'pv_ab') and Q[k])):
            grund.append('%s: %s fehlt den ganzen Tag' % (t, ', '.join(tot)))
            continue
        neu += Z
    if neu and schreiben:
        os.makedirs(os.path.dirname(pf), exist_ok=True)
        with open(pf + '.tmp', 'w', newline='') as fh:
            w = csv.DictWriter(fh, zeugnis.KOPF_ROH, extrasaction='ignore', restval=''); w.writeheader()
            for z in sorted(alt + neu, key=lambda z: z['stunde'][:10]):
                w.writerow(z)
        os.replace(pf + '.tmp', pf)
    T = zeugnis.ordnen(alt + neu); G, tor = zeugnis.guete(T, heute), zeugnis.tor(T, (), heute)
    k = lambda x: ('%.1f' % x).replace('.', ',')
    t_ = '; '.join('%s %s kWh daneben (%s je Tag)' % (n_, k(g['fehler']), k(g['ist'])) for n_, g in G.items())
    return {'wert': None, 'n': len(T), 'neu': len(neu), 'status': st if st != 'OK' or T else 'ZU WENIG: noch kein Tag', 'guete': G, 'tor': tor,
            'text': 'Plan gegen Zaehler: %d Tage%s . Netz-Tor %s (%s kWh je Tag, n %d)%s' % (len(T), ' . ' + t_ if t_ else '', 'offen' if tor['offen'] else 'zu', '-' if tor['mittel'] is None else k(tor['mittel']), tor['n'], ''.join(' . ' + g for g in grund))}


# ---------------- V44 KOSTEN_V1: was der Strom je Viertelstunde des Vortags gekostet hat ----------------
# 23.12.2026 (Nutzer 22.12. 22:54, RECHERCHE_2026-12-74_ENDZIEL Punkt 3, BAU_2026-12-92). Zeilen nutzen.KOPF_ROH in ~/modell/kosten.csv: Zaehler wie das Zeugnis, der Preis
# aus den Plaenen des Verteilers (nur echte Preise, nie die Vorhersage). Gerechnet wird hier nichts: das tut basis/nutzen.py (Leser: motor.py). Stellt nichts, der Plan liest es nicht.
# V45 KOSTEN_JAHR_V1: die von basis/nutzen.py gerechneten Tage bleiben in ~/modell/kosten_tage.csv, auch wenn die Viertelstunden herausfallen (Monate und Jahr auf der Seite).
LADEZIEL_KOSTEN = True   # LADEZIEL_KOSTEN_V1. Rueckweg: sed -i 's/^LADEZIEL_KOSTEN = True/LADEZIEL_KOSTEN = False/' ~/modell.py -- es wird nichts mehr gerechnet, nach drei Tagen ist die Zeile weg
KOSTEN = True   # Rueckweg: sed -i 's/^KOSTEN = True/KOSTEN = False/' ~/modell.py -- es kommt kein Tag mehr dazu
KO = {'schritt_s': 900.0, 'zeit_s': 40, 'dazu_s': 15,   # dazu_s: so viel laenger als das Zeugnis; dessen Verlaeufe sind schon geholt
      'tage_zurueck': 2, 'folgt_t': 2,   # folgt_t: so viele Tage nach dem letzten Stellbefehl gilt ein Geraet noch als gesteuert
      'geraten': ('prognose', 'wiederholt')}   # preis_quelle des Plans, die kein Preis des Versorgers ist


def ko_verguetung(text):
    """Attribut einspeisung_quelle des Plans ('Helfer 0.1050 EUR/kWh', 'Kennwert ... 8 ct/kWh ...', 'RUECKFALL ...') -> [ct/kWh, womit der Plan rechnet, oder None; 1: nur
    angenommen, 0: angegeben]. Rein."""
    t = re.search(r'(\d+(?:\.\d+)?) (EUR|ct)/kWh', str(text or ''))
    return [None if not t else float(t.group(1)) * (100.0 if t.group(2) == 'EUR' else 1.0), int(str(text or '').startswith('RUECKFALL'))]


def ko_null(m):
    """Viertelstunden (Beginn in s seit 1970), fuer die es nichts gibt, weil der Boersenpreis negativ ist (Kennwert netz.einspeisung_null_negativ) -- dieselbe Quelle wie im Plan
    (Verteiler EINSPEISE_WERT_V1). Sie nennt nur heute und morgen: ko_preise merkt es sich. Unbekannt = die normale Verguetung, wie im Plan. Wirft nie."""
    try:
        return boersenpreis.negativ(m.ha.get('/api/states/' + boersenpreis.EID)) if basis_anlage.kennwert('netz', 'einspeisung_null_negativ') == 1 else set()
    except Exception:   # noqa: BLE001 -- alter Katalog, kein Boersenpreis
        return set()


def ko_preise(heute, verzeichnis=None, dirpfad=None, schreiben=True, null=()):
    """-> {Tag: {Beginn der Viertelstunde in s seit 1970: [ct/kWh, Verguetung ct/kWh, 1: angenommen]}} fuer heute und die letzten tage_zurueck Tage. Sie werden gemerkt (kosten_preis.json): der
    Verteiler behaelt nur 200 Plaene, und um Mitternacht nennt der Plan des Vortags den Preis der ersten Viertelstunde. null: aus ko_null(), dort 0 ct Verguetung."""
    pf, vz = os.path.join(dirpfad or DIR, 'kosten_preis.json'), verzeichnis or os.path.join(HOME, 'verteiler')
    try:
        with open(pf) as fh:
            alt = {d: {int(t): [float(v[0]), None if v[1] is None else float(v[1]), int(v[2])] for t, v in P.items()} for d, P in json.load(fh).items()}
    except (OSError, ValueError, TypeError, AttributeError, IndexError, KeyError):
        alt = {}
    neu = {}
    for i in range(KO['tage_zurueck'] + 1):
        t = heute - dt.timedelta(days=i)
        a, b = int(wand(t, 0).timestamp()), int(wand(t + dt.timedelta(days=1), 0).timestamp())
        P = dict(alt.get(t.isoformat(), {}))
        L = lambda d: sorted(glob.glob(os.path.join(vz, 'plan_%s_*.json' % d.strftime('%Y%m%d'))))
        for n in L(t)[:4] + L(t - dt.timedelta(days=1))[-2:]:
            if len(P) >= (b - a) // 900:
                break
            try:
                with open(n) as fh:
                    p = json.load(fh)
                ve = ko_verguetung((p.get('attr') or {}).get('einspeisung_quelle'))
                for x, ct, q in zip(p['zeiten'], p['preis_ct'], p['preis_quelle']):
                    z = int(dt.datetime.fromisoformat(x).timestamp())
                    if a <= z < b and q not in KO['geraten'] and _f(ct) is not None:
                        P.setdefault(z, [float(ct)] + ve)
            except (OSError, ValueError, TypeError, AttributeError, KeyError):   # ein halb geschriebener Plan: der naechste
                continue
        if P:
            neu[t.isoformat()] = {z: [v[0], 0.0, 0] if z in null else v for z, v in P.items()}
    if schreiben and neu != alt:
        os.makedirs(os.path.dirname(pf), exist_ok=True)
        with open(pf + '.tmp', 'w') as fh:
            json.dump(neu, fh)
        os.replace(pf + '.tmp', pf)
    return neu


def ko_stellt(roh, tag):
    """ES_APP_STELLT ({Platz: [Tage, an denen die App ihn stellt]}, von start.py aus dem Stelljournal) -> Buchstaben nutzen.STELLT fuer diesen Tag. Wirft nie."""
    try:
        D = json.loads(roh or '{}')
        return ''.join(z for platz, z in sorted(nutzen.STELLT.items()) if any(0 <= (tag - dt.date.fromisoformat(str(x)[:10])).days <= KO['folgt_t'] for x in D.get(platz) or []))
    except (ValueError, TypeError, AttributeError):
        return ''


def ko_tag(m, tag, Q, P, stellt='', frist=None):
    """Ein Kalendertag, Zaehler Q aus zg_quellen(), Preise P -> ([Zeile nutzen.KOPF_ROH] je Viertelstunde, [Groessen, die es hier gibt, die aber den ganzen Tag fehlen]). Was nicht
    messbar ist, bleibt leer. Wirft wie zg_tag."""
    a, b = wand(tag, 0), wand(tag + dt.timedelta(days=1), 0)
    H = ZgHoler(m, a, b, frist, KO['schritt_s'])
    netz = H.fluss(Q['netz'][0]['e'], True) if Q['netz'] else H.leer
    I = dict({k: H.summe(Q[k]) for k in ('laden', 'entladen', 'wp', 'pv')}, bezug=[v and v[0] for v in netz], einsp=[v and v[1] for v in netz],
             geregelt=H.summe(None if None in (Q['auto'], Q['stab'], Q['zusatz']) else [dict(x, art='betrag', mal=1.0) for x in Q['auto'] + Q['stab'] + Q['zusatz']]))
    soc = H.zahlen(Q['soc']) if Q['soc'] else []
    Z = []
    for i in range(H.n):
        t = a.astimezone(UTC) + dt.timedelta(seconds=KO['schritt_s'] * i)
        pr = P.get(int(t.timestamp())) or [None, None, None]
        Z.append(dict({k: _r(I[k][i], 4) for k in nutzen.FLUSS}, viertel=t.astimezone(TZ).isoformat(timespec='minutes'), preis_ct=_r(pr[0], 3), verg_ct=_r(pr[1], 3), verg_ang=pr[2] or '',
                      soc=_r(wert_an(soc, t + dt.timedelta(seconds=KO['schritt_s'])), 1), stellt=stellt))
    tot = [k for k, n in (('netz', 'bezug'), ('laden', 'laden'), ('entladen', 'entladen'), ('wp', 'wp')) if Q[k] and all(v is None for v in I[n])]
    return Z, tot + (['soc'] if Q['soc'] and all(z['soc'] == '' for z in Z) else [])


def ko_tage(pf, T, heute):
    """V45: die gerechneten Tage aus T (nutzen.ordnen) in kosten_tage.csv neben pf fortschreiben -> Zahl der Tage darin. Aeltere bleiben, wie sie sind. Fehlen hier welche (Lernkern
    zurueckgesetzt, Datei beschaedigt), kommen sie aus der Kopie, die die App weitergegeben hat (ES_APP_KOSTEN_TAGE). Ist die Datei keine mehr, wird sie beiseite gelegt."""
    pt = os.path.join(os.path.dirname(pf), os.path.basename(nutzen.TAG_REL))
    try:
        alt = nutzen.tage_lesen(pt)
    except ValueError:
        os.replace(pt, pt + '.kaputt')
        alt = {}
    try:
        kopie = os.environ.get('ES_APP_KOSTEN_TAGE')
        for d, x in (nutzen.tage_lesen(kopie) if kopie else {}).items():
            if d not in alt or (alt[d]['ohne'] is None and x['ohne'] is not None):
                alt[d] = x
    except (OSError, ValueError):   # dann eben ohne sie
        pass
    D = nutzen.dauer(alt, nutzen.rechnen_mit(T, nutzen.angaben(basis_anlage.kennwert, os.path.dirname(os.path.dirname(pf))), os.path.dirname(pf))[0], heute)
    if D:
        nutzen.tage_schreiben(pt, D)
    return len(D)


def ko_geraete(m, tage, heute, frist, dirpfad=None, schreiben=True, L=None, A=None, H=None):
    """MIT_APP_V1: Strom und Temperatur der Warmwassergeraete je Viertelstunde dieser Tage -> ~/modell/geraete.csv (basis/mitapp.py GERAETE_REL), jeder Tag je Geraet einmal, so lange wie kosten.csv.
    Nur Geraete mit eigener Leistungsmessung und Temperatur, und der Strom je Ladepunkt an evcc, wo die App dort den Rahmen stellen kann ('auto:<Titel>', der des Standorts 'auto:').
    L: warmwasser.lesen, sonst die des Standorts, A: mitapp.ladepunkte, sonst die des Standorts.
    H: gestellt.einmal, sonst die des Standorts: der Strom der Haushaltsgeraete ('lauf:<Geraet>') nur an Tagen, an denen die App sie gestartet hat, und am Tag danach. -> (neue Tage, Zahl der Geraete). Wirft wie zg_tag."""
    from basis import gestellt, mitapp, warmwasser
    L = [{'id': d['id'], 'messung': d['messung'], 'fuehler': d['fuehler']} for d in (warmwasser.geraete(basis_anlage) if L is None else L) if d['messung'] and d['fuehler']]
    L += [{'id': i, 'messung': [e], 'fuehler': None} for i, e in ((mitapp.ladepunkte(basis_anlage)[0] if A is None else A) or {}).items()]
    starts = app_starts(starts_belegt(os.environ.get('ES_APP_STARTS'), os.environ.get('ES_APP_STARTS_OFFEN'), None), os.path.join(dirpfad or DIR, 'app_starts.csv'), schreiben)
    for d in gestellt.einmal(basis_anlage) if H is None else H:
        S = {(t.astimezone(TZ) + dt.timedelta(days=i)).date() for e in d['messung'] for t in starts.get(e, ()) for i in (0, 1)}
        if S and d['messung']:
            L.append({'id': 'lauf:' + d['id'], 'messung': d['messung'][:1], 'fuehler': None, 'tage': S})
    if not L:
        return 0, 0
    pf = os.path.join(dirpfad or DIR, os.path.basename(mitapp.GERAETE_REL))
    try:
        with open(pf, encoding='utf-8', newline='') as fh:
            alt = [z for z in csv.DictReader(fh) if str(z.get('viertel'))[:10] >= (heute - dt.timedelta(days=nutzen.TAGE_MAX)).isoformat()]
    except (OSError, ValueError, csv.Error):
        alt = []
    da, neu, n, spaet = {(z['viertel'][:10], z.get('ding')) for z in alt}, [], 0, None
    try:
        for tag in tage:
            for d in L:
                if (tag.isoformat(), str(d['id'])) in da or tag not in d.get('tage', (tag,)):
                    continue
                a, b = wand(tag, 0), wand(tag + dt.timedelta(days=1), 0)
                h = ZgHoler(m, a, b, frist, KO['schritt_s'])
                kwh = h.summe([{'e': e, 'art': 'plus', 'steht': False} for e in d['messung']])
                T = h.zahlen(d['fuehler']) if d['fuehler'] else {}
                grad = (lambda v: None if v is None else (v - 32.0) / 1.8) if d['fuehler'] and ko_einheit(m, d['fuehler']) in ('\u00b0F', 'F') else lambda v: v
                if (tag == heute - dt.timedelta(days=1)) and (all(x is None for x in kwh) or d['fuehler'] and not T):
                    continue   # vielleicht kommt es noch
                n += 1
                for i in range(h.n):
                    t = a.astimezone(UTC) + dt.timedelta(seconds=KO['schritt_s'] * i)
                    neu.append({'viertel': t.astimezone(TZ).isoformat(timespec='minutes'), 'ding': str(d['id']), 'kwh': _r(kwh[i], 4), 't_c': _r(grad(wert_an(T, t + dt.timedelta(seconds=KO['schritt_s']))), 1) if d['fuehler'] else None})
    except ZgSpaet as e:
        spaet = e
    if neu and schreiben:
        with open(pf + '.tmp', 'w', newline='') as fh:
            w = csv.DictWriter(fh, mitapp.KOPF_GERAETE, extrasaction='ignore', restval=''); w.writeheader()
            for z in sorted(alt + neu, key=lambda z: (z['viertel'][:10], z['ding'])):
                w.writerow(z)
        os.replace(pf + '.tmp', pf)
    if spaet:
        raise spaet
    return n, len(L)


def ko_einheit(m, e):
    try:
        return ((m.ha.get('/api/states/' + e) or {}).get('attributes') or {}).get('unit_of_measurement')
    except Exception:   # noqa: BLE001 -- dann Grad Celsius, wie warmwasser.temperatur
        return None


def param_kosten(m, jetzt, schreiben, still, dirpfad=None, verzeichnis=None, stellt=None):
    """Die vollen Kalendertage der letzten tage_zurueck -> kosten.csv, jeder Tag einmal; aelter als nutzen.TAGE_MAX faellt heraus. Ohne Netzzaehler oder Preis kein Tag. Nennt HA
    sonst eine Groesse den ganzen Tag nicht, wartet der Tag, solange er sich noch holen laesst."""
    if not KOSTEN:
        return {'wert': None, 'n': 0, 'status': 'AUS: KOSTEN = False', 'text': 'AUS'}
    pf = os.path.join(dirpfad or DIR, 'kosten.csv')
    heute = fest(jetzt).date()
    alt = [z for z in nutzen.roh_lesen(pf) if str(z.get('viertel'))[:10] >= (heute - dt.timedelta(days=nutzen.TAGE_MAX)).isoformat()]
    da = {z['viertel'][:10] for z in alt}
    neu, Q, grund, st = [], None, [], 'OK'
    frist = min(time.monotonic() + KO['zeit_s'], getattr(m, 'zg_frist', math.inf) + KO['dazu_s'])   # zusammen mit dem Zeugnis: der Lauf hat nur zwei Minuten
    PR = ko_preise(heute, verzeichnis, dirpfad, schreiben, ko_null(m))
    stellt = os.environ.get('ES_APP_STELLT') if stellt is None else stellt
    for i in range(KO['tage_zurueck'], 0, -1):
        tag = heute - dt.timedelta(days=i); t = tag.isoformat()
        if t in da:
            continue
        if t not in PR:
            grund.append('%s: kein Preis bekannt' % t)
            continue
        try:
            Q = Q or zg_quellen()
            if not Q['netz']:
                grund.append('kein Netzzaehler')
                break
            Z, tot = ko_tag(m, tag, Q, PR[t], ko_stellt(stellt, tag), frist)
        except ZgSpaet as e:
            grund.append(str(e))
            break
        except Exception as e:   # noqa: BLE001 -- was schon gemessen ist, bleibt
            st = 'FEHLER: %s' % (str(e) or type(e).__name__)[:120]
            break
        if tot and (i == 1 or 'netz' in tot):
            grund.append('%s: %s fehlt den ganzen Tag' % (t, ', '.join(tot)))
            continue
        neu += Z
    if neu and schreiben:
        os.makedirs(os.path.dirname(pf), exist_ok=True)
        with open(pf + '.tmp', 'w', newline='') as fh:
            w = csv.DictWriter(fh, nutzen.KOPF_ROH, extrasaction='ignore', restval=''); w.writeheader()
            for z in sorted(alt + neu, key=lambda z: z['viertel'][:10]):
                w.writerow(z)
        os.replace(pf + '.tmp', pf)
    T = nutzen.ordnen(alt + neu); L = nutzen.rechnen({d: T[d] for d in list(T)[-1:]})
    n = None
    if T and schreiben:
        try:
            n = ko_tage(pf, T, heute)
        except OSError as e:
            st = 'FEHLER: %s' % str(e)[:120] if st == 'OK' else st
    try:   # die Warmwassergeraete: nur fuer Tage, die es in kosten.csv gibt
        ko_geraete(m, [t for t in (heute - dt.timedelta(days=i) for i in range(KO['tage_zurueck'], 0, -1)) if t.isoformat() in T], heute, frist, dirpfad, schreiben)
    except ZgSpaet as e:
        grund.append('Warmwasser: %s' % e)
    except Exception as e:   # noqa: BLE001 -- die Kosten selbst stehen schon
        st = 'FEHLER: Warmwasser: %s' % (str(e) or type(e).__name__)[:120] if st == 'OK' else st
    return {'wert': None, 'n': len(T), 'neu': len(neu), 'tage': n, 'status': st if st != 'OK' or T else 'ZU WENIG: noch kein Tag',
            'text': 'Stromkosten: %d Tage%s%s' % (len(T), ''.join(' . %s %.2f EUR' % (x['d'], x['ist']) for x in L), ''.join(' . ' + g for g in grund))}


# ---------------- V23 RAUM_TAU_V1: Zeitkonstante des Wohnhauses aus Naechten ohne Waerme ----------------
# 19.10.2026 (Betreiber B: Holz-Ueberbrueckung aus der Raum-Vorschau, Verteiler RAUM_VORSCHAU_V1). Je Nacht 19 -> 08 Uhr die laengste
# Strecke, in der der Dreiklang zu jeder vollen Stunde unter puffer_max_kwh lag (der Hauskreis liefert kaum), mind. min_h Stunden;
# Fit dT/dt = -(T_raum - T_aussen) / tau durch den Ursprung (wie TAU_MESS_V1, 13.-19.10.: 110..465 h). Ungueltig mit Holz, ohne
# Abfall oder ausserhalb grenzen. Wert = unteres Quartil der juengsten 14 gueltigen (mind. 5): ein fast leerer Puffer liefert noch
# etwas, die grossen tau sind zu gross -- das kleine Quartil ist die vorsichtige Richtung. Leser: Verteiler lese_raum_tau.
# Widerlegt, wenn das Wohnhaus in einer Ueberbrueckung > 0,5 K tiefer faellt als die Vorschau mit diesem tau.
RAUM_TAU = True   # RAUM_TAU_V1: Rueckweg sed -i 's/^RAUM_TAU = True/RAUM_TAU = False/' ~/modell.py -- kein raum_tau_h, der Verteiler rechnet fest
E_RAUM = _rolle('haus.eg_c')   # derselbe Fuehler wie Verteiler P holz_raum_eid (RAUM_GRENZE_V1)
RT = {'von_h': 19, 'bis_h': 8, 'tage_zurueck': 10, 'puffer_max_kwh': 15.0, 'min_h': 3, 'abgas_max_c': 50.0, 'grenzen': (30.0, 1000.0)}
KOPF_RT = ['datum', 'von', 'bis', 'stunden', 'raum_von_c', 'raum_bis_c', 'aussen_min_c', 'aussen_max_c', 'tau_h', 'gueltig', 'grund']


def rt_fenster(jetzt, p=RT):
    """Die juengste volle Nacht von_h -> bis_h Wanduhr: vor heute bis_h + 15 min die Nacht davor. Rein."""
    j = fest(jetzt); b = wand(j.date(), p['bis_h'])
    if j < b + dt.timedelta(minutes=15):
        b = wand(j.date() - dt.timedelta(days=1), p['bis_h'])
    return wand(b.date() - dt.timedelta(days=1), p['von_h']), b


def rt_tau(seg):
    """seg [(t_raum, t_aussen)] stuendlich -> tau_h oder None (kein Abfall). Steigung von dT gegen (T - Ta) durch 0. Rein."""
    xs = [(t0 + t1) / 2 - (a0 + a1) / 2 for (t0, a0), (t1, a1) in zip(seg, seg[1:])]
    ys = [t1 - t0 for (t0, _), (t1, _) in zip(seg, seg[1:])]
    sxx = sum(x * x for x in xs)
    if sxx <= 0:
        return None
    k = sum(x * y for x, y in zip(xs, ys)) / sxx
    return -1.0 / k if k < 0 else None


def rt_fall(R, a, b, p=RT):
    """Eine Nacht [a, b] -> Zeile KOPF_RT. R: {entity: [(t, state)]}. Rein, testbar."""
    g = lambda e, t: _f(wert_an(R.get(e, []), t))
    best = []; cur = []; t_ = a
    while t_ <= b:
        r_, ta_, pu_ = g(E_RAUM, t_), g(E_TA, t_), g(E_DREI, t_)
        if None not in (r_, ta_, pu_) and pu_ < p['puffer_max_kwh']:
            cur.append((t_, r_, ta_))
        else:
            cur = []
        if len(cur) > len(best):
            best = list(cur)
        t_ += dt.timedelta(hours=1)
    ab = [_f(v) for v in werte_in(R.get(E_ABG, []), a, b)]
    h = len(best) - 1 if best else 0
    tau = rt_tau([(r_, ta_) for _, r_, ta_ in best]) if len(best) >= 2 else None
    if any(x is None for x in ab) or (ab and max(ab) >= p['abgas_max_c']):
        ok, gr = 0, 'Holz oder Abgas unlesbar'
    elif h < p['min_h']:
        ok, gr = 0, 'Puffer nicht lange genug leer (%d h unter %.0f kWh)' % (h, p['puffer_max_kwh'])
    elif tau is None:
        ok, gr = 0, 'kein Abfall (Raum stieg oder blieb)'
    elif not (p['grenzen'][0] <= tau <= p['grenzen'][1]):
        ok, gr = 0, 'tau %.0f h ausserhalb %.0f..%.0f' % (tau, p['grenzen'][0], p['grenzen'][1])
    else:
        ok, gr = 1, 'OK'
    return {'datum': a.date().isoformat(), 'von': best[0][0].strftime('%H:%M') if best else '', 'bis': best[-1][0].strftime('%H:%M') if best else '',
            'stunden': h, 'raum_von_c': _r(best[0][1]) if best else '', 'raum_bis_c': _r(best[-1][1]) if best else '',
            'aussen_min_c': _r(min(x[2] for x in best), 1) if best else '', 'aussen_max_c': _r(max(x[2] for x in best), 1) if best else '',
            'tau_h': _r(tau, 1) if tau is not None else '', 'gueltig': ok, 'grund': gr}


def rt_ergebnis(zeilen, p=RT):
    """ergebnis() fuer n und Status; der Wert ist das untere Quartil der gueltigen (vorsichtig). Rein."""
    r = ergebnis(zeilen, p['grenzen'][0], p['grenzen'][1], 'tau_h')
    if r.get('wert') is not None:
        ws = sorted(float(f['tau_h']) for f in r['faelle'])
        r.update({'wert': round(ws[int(0.25 * (len(ws) - 1))], 1), 'status': 'OK', 'regel': 'unteres Quartil'})
    return r


def param_raum_tau(m, jetzt, schreiben, still, dirpfad=None, p=RT):
    """Die Naechte der letzten tage_zurueck -> raum_tau.csv (je Datum einmal) -> unteres Quartil der juengsten 14 gueltigen (mind. 5).
    Leser: Verteiler lese_raum_tau (RAUM_VORSCHAU_V1)."""
    mr = Messreihe(os.path.join(dirpfad or DIR, 'raum_tau.csv'), KOPF_RT)
    a, b = rt_fenster(jetzt, p)
    alt, da = mr.alt, mr.da
    neu = []
    for i in range(p['tage_zurueck'] - 1, -1, -1):
        a_ = wand((a - dt.timedelta(days=i)).date(), p['von_h']); b_ = wand(a_.date() + dt.timedelta(days=1), p['bis_h'])
        if a_.date().isoformat() in da:
            continue
        R = {e: reihe(m.ha, e, a_ - dt.timedelta(hours=1), b_) for e in (E_RAUM, E_TA, E_DREI, E_ABG)}
        neu.append(rt_fall(R, a_, b_, p))
    r = rt_ergebnis(alt + neu, p)
    z = next((x for x in reversed(alt + neu) if x['datum'] == a.date().isoformat()), None)
    r.update({'neu': len(neu), 'zeile': z, 'quelle': 'Naechte ohne Waerme (RAUM_TAU_V1)',
              'text': 'Haus-Zeitkonstante %s h (n %d, unteres Quartil; fest im Verteiler 110) . Nacht %s: %s' % (
                  '-' if r.get('wert') is None else '%.0f' % r['wert'], r['n'], (z or {}).get('datum', '-'),
                  ('tau %s h' % z.get('tau_h')) if z and str(z.get('gueltig')) == '1' else (z or {}).get('grund', '-'))})
    mr.zeige(neu, still, lambda x: '  tau   %s  %s-%s  %2s h  Raum %6s -> %6s  aussen %5s..%5s  tau %7s h  %s' % (
        x['datum'], x['von'], x['bis'], x['stunden'], x['raum_von_c'], x['raum_bis_c'], x['aussen_min_c'], x['aussen_max_c'], x['tau_h'], x['grund']))
    mr.schreibe(neu, schreiben)
    return r


# ---------------- V6: Haushalt mit Wahrscheinlichkeiten (HAUSHALT_V1) ----------------
def ascii_name(g):
    """Geraetename -> ASCII-Schluessel der Startwerte (Umlaut faellt weg: 'Geschirrspueler' mit u-Umlaut -> 'geschirrspuler')."""
    return unicodedata.normalize('NFKD', str(g)).encode('ascii', 'ignore').decode().lower().strip()


def saison(t):
    return 'winter' if t.month in (11, 12, 1, 2) else 'sommer'


def ereignisse(laeufe, luecke_h=HAUS['luecke_h']):
    """Laeufe [(start, kwh)] -> Ereignisse [(start, kwh, n)]: ein Lauf, der weniger als luecke_h nach dem letzten Lauf des
    Ereignisses startet, gehoert dazu (zweite Ladung, Waschtag). Rein, testbar."""
    ev = []
    for t, e in sorted(laeufe, key=lambda x: x[0]):
        if ev and (t - ev[-1][3]).total_seconds() < luecke_h * 3600.0:
            ev[-1][1] += e; ev[-1][2] += 1; ev[-1][3] = t
        else:
            ev.append([t, float(e), 1, t])
    return [(x[0], round(x[1], 4), x[2]) for x in ev]


def prior_stichprobe(alle_tage, n=HAUS['prior_n'], sigma=HAUS['prior_sigma']):
    """des Betreibers Startwert als n Pseudo-Abstaende (Tage): Quantile (k + 0,5) / n einer Lognormalverteilung um alle_tage. Rein."""
    nd = statistics.NormalDist()
    return [round(alle_tage * math.exp(sigma * nd.inv_cdf((k + 0.5) / n)), 3) for k in range(n)]


def gewichte_stunden(starts, fenster, n_prior=HAUS['prior_n']):
    """24 Gewichte, Mittel 1: je gemessener Start 1/2 auf seine Stunde und je 1/4 auf die Nachbarn; das Startfenster (h0, h1)
    zaehlt wie n_prior Starts, gleich verteilt; dazu ein Sockel von 2 %, damit keine Stunde unmoeglich wird. Rein."""
    w = [0.0] * 24
    for t in starts:
        h = t.hour; w[h] += 0.5; w[(h - 1) % 24] += 0.25; w[(h + 1) % 24] += 0.25
    if fenster:
        hs = [h % 24 for h in range(int(fenster[0]), int(fenster[1]))]
        for h in hs:
            w[h] += n_prior / float(len(hs))
    s = sum(w) or 1.0
    w = [x + 0.02 * s / 24.0 for x in w]
    s = sum(w)
    return [round(x * 24.0 / s, 4) for x in w]


def gewichte_tage(starts, tag, n_prior=HAUS['prior_n']):
    """7 Gewichte Mo..So, Mittel 1: je gemessenes Ereignis 1 auf seinen Wochentag; der Startwert zaehlt wie n_prior Ereignisse --
    mit Tag 70 % darauf und der Rest gleich, ohne Tag alles gleich. Rein."""
    w = [0.0] * 7
    for t in starts:
        w[t.weekday()] += 1.0
    for d in range(7):
        w[d] += ((0.7 * n_prior if d == tag else 0.3 * n_prior / 6.0) if tag is not None else n_prior / 7.0)
    s = sum(w)
    return [round(x * 7.0 / s, 4) for x in w]


def pausen_raus(ab, pri=()):
    """GERAET_PAUSE_V1: ein Abstand, der gegen die uebrigen eine Pause war, ist kein Rhythmus und faellt aus der Stichprobe (sonst griffe die naechste
    Pause erst nach der doppelten Zeit). Zwei aehnlich lange bleiben: dann ist es der neue Rhythmus. Rein."""
    ab = list(ab)
    while GERAET_PAUSE and len(ab) + len(pri) > 2 and ab:
        g = max(ab); rest = list(ab) + list(pri); rest.remove(g)
        if g <= pause_grenze(rest):
            break
        ab.remove(g)
    return ab


# APP_START_LERN_V1 (22.12.2026, Paket 44): startet die App ein Haushaltsgeraet selbst, ist die Uhrzeit ihre Wahl, nicht die Gewohnheit des Haushalts. So ein
# Lauf zaehlt weiter fuer Menge, Abstand und 'zuletzt', aber nicht fuer Stunden und Wochentage -- sonst haelt der Plan seine eigene Uhrzeit fuer eine
# Gewohnheit. Die Starts nennt start.py in ES_APP_STARTS {Messung: [ISO]} (aus dem Stelljournal, das nur Wochen haelt); ~/modell/app_starts.csv sammelt sie.
# Ohne Variable und Datei rechnet alles wie vorher. Rueckweg: sed -i 's/^APP_START_LERN = True/APP_START_LERN = False/' ~/modell.py
APP_START_LERN = True
# Grenze: meldet jemand waehrend des Wartens ab, schaltet die App den Stecker wieder ein; ein Lauf gleich danach zaehlt als ihrer.
APP_START = {'vor_min': 15, 'nach_min': 1, 'beleg_s': 180, 'antwort_s': 15}   # so weit darf der Lauf hinter dem Stellbefehl beginnen (das Programm zieht nicht sofort Strom) bzw. davor (nur
                                             # Rundung: begann er frueher, hat ihn jemand am Geraet gestartet, und die App hat ihn nur kurz angehalten)
KOPF_APP_START = ['start', 'quelle']


def _zeile_ganz(pfad):
    with open(pfad, 'rb') as fh:
        fh.seek(-1, os.SEEK_END)
        return fh.read(1) == b'\n'


def app_starts(roh, pfad, schreiben):
    """APP_START_LERN_V1: roh = Text aus ES_APP_STARTS oder None -> {Messung: [Zeit]} aus Datei und roh; Neues haengt an der Datei. Wirft nie."""
    if not APP_START_LERN:
        return {}
    gut = lambda t: isinstance(t, str) and _zeit(t) is not None and _zeit(t).tzinfo is not None
    try:
        Z = [(z.get('start'), z.get('quelle')) for z in lese_csv(pfad)]
    except Exception as e:   # unlesbar: beiseite, die Starts von jetzt gelten trotzdem
        Z = []
        print('app_starts: Datei unlesbar (%s)' % type(e).__name__, file=sys.stderr)
        if schreiben:
            try:
                os.replace(pfad, pfad + '.kaputt')
            except OSError:
                pass
    try:
        d = json.loads(roh) if roh else {}
        neu = sorted({(t, q) for q, L in d.items() for t in L if gut(t)} - set(Z))
        Z += neu
        if schreiben and neu:
            leer = not os.path.exists(pfad) or os.path.getsize(pfad) == 0
            with open(pfad, 'a', newline='') as fh:
                if not leer and not _zeile_ganz(pfad):   # beim Schreiben ging der Strom aus: die halbe Zeile frisst sonst den naechsten Start mit
                    fh.write('\n')
                csv.writer(fh).writerows(([KOPF_APP_START] if leer else []) + [list(x) for x in neu])
    except Exception as e:
        print('app_starts: %s' % type(e).__name__, file=sys.stderr)
    out = {}
    for t, q in Z:
        if gut(t):
            out.setdefault(q, []).append(_zeit(t))
    return out


def starts_belegt(roh, offen, gelernt_pfad):
    """START_OHNE_ANTWORT_V1 (Echtfall 27.12.2026: Home Assistant beendete den Startbefehl mit HTTP 500, das Geraet lief trotzdem an): offen = Text aus ES_APP_STARTS_OFFEN,
    {Messung: [ISO]} der Startbefehle ohne Bestaetigung. Einer zaehlt nur, wenn der Lauf laut Messung (auf die Minute) mit ihm oder bis beleg_s danach begann: spaeter hat ihn
    jemand am Geraet gestartet. Das Journal nennt die Zeit der Antwort, der Befehl ging bis antwort_s (FRIST_HA des Schreibtors) frueher hinaus. Grenze: nur Geraete, deren Laeufe
    param_profile lernt (Name und Messung am Ding); bei anderen fehlt ein solcher Start.
    beleg_s = FS_WIEDER_S des Treibers: erst so lange nach dem letzten Druck sagt die App, dass jemand am Geraet starten soll, und ein Geschirrspueler zieht nach dem Start nicht
    gleich mehr als an_w (27.12.2026: nach 91 s 13 W). Weil der Beginn abgerundet ist, sind es bis zu 59 s mehr. -> roh (Text aus ES_APP_STARTS), um die belegten ergaenzt. Wirft nie."""
    if not offen:
        return roh
    try:
        with open(gelernt_pfad or HAUS['gelernt_pfad'], encoding='utf-8') as fh:
            G = json.load(fh)['geraete'].values()
        d = json.loads(roh) if roh else {}
        for q, L in json.loads(offen).items():
            B = [_zeit(x[0]) for v in G if v.get('quelle') == q for pr in (v.get('programme') or {}).values() for x in pr.get('laeufe') or []]
            for t in L:
                s = _zeit(t); ab = (s - dt.timedelta(seconds=APP_START['antwort_s'])).replace(second=0, microsecond=0)
                if any(b is not None and ab <= b <= s + dt.timedelta(seconds=APP_START['beleg_s']) for b in B):
                    d.setdefault(q, []).append(t)
        return json.dumps(d) if d else roh
    except Exception as e:
        print('app_starts: ohne Beleg (%s)' % type(e).__name__, file=sys.stderr)
        return roh


def von_app(t, starts, p=APP_START):
    """begann der Lauf um t durch einen Stellbefehl der App? Rein."""
    return any(-p['nach_min'] * 60 <= (t - s).total_seconds() <= p['vor_min'] * 60 for s in starts)


def geraet_modell(ev, sw, n_max=HAUS['n_ereignisse'], fenster=None, eigen=None):
    """Ereignisse eines Geraets und des Betreibers Startwert der Saison -> was der Verteiler braucht (eigen = Ereignisse nur aus Laeufen, die jemand im Haus gestartet hat, None = alle; APP_START_LERN_V1): die Stichprobe der Abstaende (die
    juengsten gemessenen + n_prior Pseudo-Abstaende), Stunden- und Wochentagsgewichte, kWh je Einsatz, letzter Einsatz. Rein."""
    alle = sorted(ev); ev = alle[-n_max:]
    ab = [round((b[0] - a[0]).total_seconds() / 86400.0, 3) for a, b in zip(ev, ev[1:])
          if not urlaub_ueber(a[0], b[0], fenster)]   # URLAUB_LERN_V1: ein Abstand ueber den Urlaub ist kein Alltag
    pri = prior_stichprobe(sw['alle_tage']) if sw else []
    ab = pausen_raus(ab, pri)
    frei = [x for x in ev if x[0].date().isoformat() not in AUSNAHME['tage']]   # LERN_AUSNAHME_V1: ein Lauf am ausgenommenen Tag bleibt der letzte, zaehlt aber nicht fuer Menge und Uhrzeit
    uhr = frei if eigen is None else [x for x in sorted(eigen) if x[0].date().isoformat() not in AUSNAHME['tage']][-n_max:]   # APP_START_LERN_V1: Uhrzeit und Wochentag
    stich = sorted(ab + pri)
    kw = [float(e) for _, e, _ in frei if e]
    kw_p = [float(sw['kwh'])] * HAUS['prior_n'] if sw and sw.get('kwh') else []
    n = len(ab)
    q = ('Betreiber' if n == 0 else 'Betreiber + %d gemessene Abstaende' % n) if sw else 'gemessen %d Abstaende' % n
    return {'letztes': ev[-1][0].isoformat(timespec='minutes') if ev else None, 'ereignisse': len(ev), 'n': n,
            'abstaende_tage': ab, 'stichprobe_tage': stich, 'alle_tage': round(statistics.median(stich), 2) if stich else None,
            'startwert': ({'alle_tage': sw['alle_tage'], 'stunden': list(sw.get('stunden') or ()), 'tag': sw.get('tag'),
                           'kwh': sw.get('kwh'), 'quelle': 'Betreiber 27.09.'} if sw else None),
            'stunden_w': None if eigen is not None and not uhr and not (sw or {}).get('stunden')   # nur Starts der App: noch keine Gewohnheit, der Verteiler nimmt 7 bis 21 Uhr
                         else gewichte_stunden([t for t, _, _ in uhr], (sw or {}).get('stunden')),
            'wochentag_w': gewichte_tage([t for t, _, _ in uhr], (sw or {}).get('tag')),
            'kwh': round(statistics.median(kw + kw_p), 3) if (kw or kw_p) else None, 'quelle': q,
            'status': 'OK' if len(stich) >= 2 else 'ZU WENIG: %d Abstaende, kein Startwert' % len(stich)}


# GERAET_PAUSE_V1 (22.12.2026, Nutzer 22.12. 11:29: ein lange ausgebliebenes Geraet pausiert von selbst). Gemessen: die Sauna lief 88 Tage nicht,
# gelernt aus Abstaenden von 6, 14 und 24 Tagen; je laenger sie ausblieb, desto wahrscheinlicher hielt sie der Plan (2,0 kWh in 48 h). Regel: seit dem
# letzten Lauf (ohne Urlaub) mehr als das Dreifache des ueblichen UND das Doppelte des laengsten Abstands, mindestens 14 Tage. Dann erwartet der
# Verteiler das Geraet nicht mehr (er plant nur Status OK); der naechste erkannte Lauf hebt die Pause von selbst auf. Eine Anmeldung gilt immer.
# Widerlegt, wenn ein Geraet pausiert und in der Woche darauf doch laeuft. Rueckweg: sed -i 's/^GERAET_PAUSE = True/GERAET_PAUSE = False/' ~/modell.py
GERAET_PAUSE = True
PAUSE = {'mal_median': 3.0, 'mal_laengster': 2.0, 'min_tage': 14.0}

def pause_grenze(s, p=PAUSE):
    return max(p['mal_median'] * statistics.median(s), p['mal_laengster'] * max(s), p['min_tage'])

def geraet_pause(name, g, jetzt, urlaub=None, p=PAUSE):
    """das Modell g eines Geraets -> sein Status: PAUSE mit Grund (von Hand ausgenommen oder lange ausgeblieben), sonst wie er war. Rein."""
    if name in AUSNAHME['geraete']:
        return 'PAUSE: von Hand ausgenommen'
    t = _zeit(g.get('letztes')); s = g.get('stichprobe_tage') or []
    if not GERAET_PAUSE or not str(g.get('status')).startswith('OK') or t is None or not s:
        return g.get('status')
    weg = sum(max(0.0, (min(jetzt, b) - max(t, a)).total_seconds()) for a, b in urlaub or [])
    tage = ((jetzt - t).total_seconds() - weg) / 86400.0
    if tage > pause_grenze(s, p):
        return 'PAUSE: seit %d Tagen kein Lauf' % int(tage)
    return g.get('status')


def viertel_mittel(r, a, b, fak=1.0):
    """Stufenreihe [(t, state)] -> {Viertelanfang: Mittel in kW} fuer [a, b); ein Viertel, das weniger als die Haelfte
    gedeckt ist, ist None. fak: 1000 fuer kW-Sensoren, sonst 1 (W). Ein Durchlauf. Rein."""
    a, b = fest(a), fest(b)   # M12_NACHT_V1: Raster in echter Zeit, jeder Schluessel mit seiner Ortsstunde
    q0 = a.replace(minute=(a.minute // 15) * 15, second=0, microsecond=0)
    acc = {}
    t = q0
    while t < b:
        acc[fest(t)] = [0.0, 0.0]; t += dt.timedelta(minutes=15)
    pts = [(t_, _f(v)) for t_, v in r]
    for (t, v), (n_, _) in zip(pts, pts[1:] + [(b, None)]):
        if v is None:
            continue
        s = max(t, q0); e = min(n_, b)
        while s < e:
            q = fest(s); q = q.replace(minute=(q.minute // 15) * 15, second=0, microsecond=0)
            qe = min(e, q + dt.timedelta(minutes=15))
            if q in acc:
                d = (qe - s).total_seconds(); acc[q][0] += v * fak * d; acc[q][1] += d
            s = qe
    return {q: (x[0] / x[1] / 1000.0 if x[1] >= 450.0 else None) for q, x in acc.items()}


def sauna_sitzungen(rest, p=SAUNA_SUCHE):
    """rest {Viertelanfang: kW} = Grundlast minus Plug-Geraete -> [(start, ende, kwh_2h, heiz_n, max_kw)]. Regel, gemessen an den
    Sauna-Abenden der Saat und einem gefundenen gegen einen Abend ohne Aufheizen, einen Mittag, den Waschtrockner und einen Vormittag
    (nicht gefunden): Start >= start_kw zwischen von_h und bis_h; unter den ersten heiz_fenster Vierteln mind. heiz_n >= heiz_kw
    (Aufheizen); in sitzung_viertel Vierteln mind. sitzung_kwh; Ende = letztes Viertel >= ende_kw binnen max_viertel. Rein."""
    ks = sorted(k for k, v in rest.items() if v is not None)
    out = []; i = 0
    while i < len(ks):
        k = ks[i]
        if not (p['von_h'] <= k.hour < p['bis_h']) or rest[k] < p['start_kw']:
            i += 1
            continue
        grenze = k + dt.timedelta(minutes=15 * p['sitzung_viertel'])
        fe = [x for x in ks[i:i + p['sitzung_viertel']] if x < grenze]
        heiz = sum(1 for x in fe[:p['heiz_fenster']] if rest[x] >= p['heiz_kw'])
        kwh = sum(max(0.0, rest[x]) for x in fe) * 0.25
        if heiz >= p['heiz_n'] and kwh >= p['sitzung_kwh']:
            ende = k; gm = k + dt.timedelta(minutes=15 * p['max_viertel'])
            for x in ks[i:i + p['max_viertel']]:
                if x >= gm:
                    break
                if rest[x] >= p['ende_kw']:
                    ende = x
            ende += dt.timedelta(minutes=15)
            out.append((k, ende, round(kwh, 2), heiz, round(max(rest[x] for x in fe), 2)))
            while i < len(ks) and ks[i] < ende:
                i += 1
            continue
        i += 1
    return out


def param_haushalt(m, jetzt, schreiben, still, gelernt_pfad=None, dirpfad=None, p=HAUS, urlaub=None):
    """Ereignisse je Geraet (Profil-Lerner fuer die Plugs, sauna.csv fuer die Sauna) -> je Geraet das Modell der Faelligkeit.
    Die Sauna hat keinen Plug: ihre Abende findet die Suche in Grundlast minus Plugs (sauna_sitzungen), ab dem ersten Lauf mit
    der Saat aus dem Influx-Rueckblick. Beobachtung + Leser Verteiler; zaehlt nur mit FEHLER in den Gesamtstatus."""
    if not os.path.exists(gelernt_pfad or p['gelernt_pfad']):   # KALTSTART_MO_V1: der Profil-Lerner hat noch nicht geschrieben (neuer Standort) -- ZU WENIG statt FEHLER
        return {'version': 'HAUSHALT_V1', 'stand': jetzt.isoformat(timespec='seconds'), 'saison': saison(jetzt), 'geraete': {},
                'status': 'ZU WENIG: noch keine gelernten Geraete (%s fehlt) -- der Verteiler plant ohne Erwartung' % os.path.basename(gelernt_pfad or p['gelernt_pfad']),
                'text': 'Haushalt: noch keine gelernten Geraete'}
    mr = Messreihe(os.path.join(dirpfad or DIR, 'sauna.csv'), KOPF_SAUNA); pf = mr.pf; sai = saison(jetzt)
    db = json.load(open(gelernt_pfad or p['gelernt_pfad']))
    laeufe = {}; plugs = {}
    for g, v in sorted((db.get('geraete') or {}).items()):
        L = []
        for pr_ in (v.get('programme') or {}).values():
            for x in pr_.get('laeufe') or []:
                t = _zeit(x[0])
                if t is not None:
                    L.append((t, float(x[1])))
        laeufe[g] = L
        if v.get('quelle'):
            plugs[g] = v['quelle']
    alt = mr.alt
    saat = [] if alt else [dict(zip(KOPF_SAUNA, [str(x) for x in s] + ['Influx-Rueckblick 27.09.', '1', 'OK'])) for s in SAUNA_SAAT]
    neu = []; hinweis = None; hl_verw = []; n_korr = 0
    mit_sauna = sauna_da()   # SAUNA_DING_V1
    if m is not None:
        try:
            b = nacht_ende(jetzt); a = b - dt.timedelta(days=p['scan_tage'] if alt else p['scan_tage_erst'])
            gl = viertel_mittel(reihe(m.ha, E_GL, a, b), a, b, m.fak(E_GL))
            pl = [viertel_mittel(reihe(m.ha, e, a, b), a, b, m.fak(e)) for e in sorted(set(plugs.values()))]
            rest = {k: (v - sum((x.get(k) or 0.0) for x in pl)) if v is not None else None for k, v in gl.items()}
            bek = [_zeit(z.get('start')) for z in alt + saat]
            sitz = sauna_sitzungen(rest) if mit_sauna else []   # SAUNA_DING_V1
            try:   # V13 BUCHUNG_WAHR_V1: eine angemeldete hohe Last ist keine Sauna; Fehler -> wie V12 (ohne Filter), Hinweis
                ak = b - dt.timedelta(days=BUCHUNG['tage_korrektur']); fw = hl_fenster(m, ak, b)
                sitz, verw = hl_filter(sitz, fw)
                alt_k, n_korr = sauna_korrektur(alt, fw, ak)
                if n_korr:
                    alt = alt_k
                for st, en, *_r in verw:
                    hl_verw.append('%s %s-%s' % (st.date().isoformat(), st.strftime('%H:%M'), en.strftime('%H:%M')))
            except Exception as e_b:
                hinweis = ('Buchungen unlesbar: %s' % e_b)[:120]
            for st, en, kwh, hn, mx in sitz:
                if any(t is not None and abs((t - st).total_seconds()) < 7200 for t in bek):
                    continue
                neu.append({'datum': st.date().isoformat(), 'start': st.isoformat(timespec='minutes'), 'ende': en.isoformat(timespec='minutes'),
                            'kwh_2h': kwh, 'heiz_viertel': hn, 'max_kw': mx, 'quelle': 'Grundlast minus Plugs', 'gueltig': 1, 'grund': 'OK'})
        except Exception as e:
            if isinstance(e, ValueError) and str(e).startswith('anlage: '): raise   # STANDORT_FEHLER_V1 (V27): ein Fehler des Standorts ist FEHLER, kein Hinweis
            hinweis = ('Sauna-Suche: %s' % e)[:120]
    zeilen = alt + saat + neu
    sev = sorted((_zeit(z['start']), float(z.get('kwh_2h') or 0.0), 1) for z in zeilen
                 if str(z.get('gueltig')) == '1' and _zeit(z.get('start')) is not None)
    ger = {}; apps = app_starts(starts_belegt(os.environ.get('ES_APP_STARTS'), os.environ.get('ES_APP_STARTS_OFFEN'), gelernt_pfad), os.path.join(dirpfad or DIR, 'app_starts.csv'), schreiben)   # APP_START_LERN_V1
    for g in sorted(laeufe):
        ap_ = apps.get(plugs.get(g)) or (); eig = [x for x in laeufe[g] if not von_app(x[0], ap_)]
        n_app = len(laeufe[g]) - len(eig)
        ger[g] = geraet_modell(ereignisse(laeufe[g]), (STARTWERTE.get(ascii_name(g)) or {}).get(sai), fenster=urlaub, eigen=ereignisse(eig) if n_app else None)
        if n_app:
            ger[g]['von_app'] = n_app
        ger[g]['plug'] = plugs.get(g)
    if mit_sauna:   # SAUNA_DING_V1
        ger['Sauna'] = geraet_modell(sev, (STARTWERTE.get('sauna') or {}).get(sai), fenster=urlaub); ger['Sauna']['plug'] = None   # STARTWERTE_STANDORT_V1: ohne Startwert lernt sie von null
    for g in ger:   # GERAET_PAUSE_V1, LERN_AUSNAHME_V1
        ger[g]['status'] = geraet_pause(g, ger[g], jetzt, urlaub)
    k = lambda x: ('%.1f' % x).replace('.', ',') if isinstance(x, (int, float)) else '-'
    txt = 'Haushalt (%s): ' % sai + ' . '.join('%s alle %s d (%s)' % (ascii_name(g)[:6], k(v['alle_tage']), v['quelle'].split(' ')[0] + (' +%d' % v['n'] if v['n'] and v['startwert'] else ''))
                                              for g, v in sorted(ger.items()))
    r = {'version': 'HAUSHALT_V1', 'stand': jetzt.isoformat(timespec='seconds'), 'saison': sai, 'geraete': ger,
         'sauna_neu': len(neu), 'sauna_korrigiert': n_korr, 'hohe_last_verworfen': hl_verw,
         'status': ('FEHLER: %s' % STARTWERTE_HINWEIS) if str(STARTWERTE_HINWEIS).startswith('Startwerte des Standorts unbrauchbar')   # STARTWERTE_BEFUND_V1: kaputt = Befund
         else ('OK' if not (hinweis or STARTWERTE_HINWEIS) else 'OK (%s)' % '; '.join(x_ for x_ in (STARTWERTE_HINWEIS, hinweis) if x_)),   # STARTWERTE_STANDORT_V1
         'text': txt}
    if not still:
        for g, v in sorted(ger.items()):
            print('  haushalt %-15s letztes %-17s n %2d  alle %5s d  kWh %5s  %s  %s' % (
                ascii_name(g), v['letztes'] or '-', v['n'], v['alle_tage'], v['kwh'], v['quelle'], v['status']))
        for z in neu:
            print('  sauna neu %s %s-%s  %s kWh in 2 h  Heiz %s  max %s kW' % (z['datum'], z['start'][11:16], z['ende'][11:16], z['kwh_2h'], z['heiz_viertel'], z['max_kw']))
        for x in hl_verw:
            print('  sauna verworfen %s (hohe Last angemeldet)' % x)
        if n_korr:
            print('  sauna.csv: %d Zeile(n) gueltig 0 (hohe Last angemeldet)' % n_korr)
        if hinweis:
            print('  HINWEIS %s' % hinweis)
    if schreiben and n_korr and os.path.exists(pf):   # V13: Korrektur -> Datei ganz neu (atomar), vorher Sicherung; geloescht wird nichts
        shutil.copy2(pf, pf + '.bak_%s_v13' % jetzt.strftime('%Y%m%d_%H%M%S'))
        tmp = pf + '.tmp'
        with open(tmp, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=KOPF_SAUNA, extrasaction='ignore'); w.writeheader()
            for z in alt:
                w.writerow(z)
        os.replace(tmp, pf)
    mr.schreibe(saat + neu, schreiben)
    return r


# ---------------- V13 (10.10.2026): Buchungen als Wahrheit, Nachlauf der Last ----------------
# BUCHUNG_WAHR_V1 -- eine angemeldete hohe Last ist keine Sauna. 09.10. 15:30-18:30 (Hohe Last 1, angemeldet 16:00-19:30) stand als
# gueltiger Sauna-Abend in sauna.csv und trieb die Freitags-Sauna hoch; die Nachtbilanz nannte sie "Sauna-Abend 10,6 kWh".
# Regel: eine Sitzung der Sauna-Suche gehoert zur hohen Last, wenn sie in [Schalter an, Schalter aus + 60 min] beginnt oder sie
# ueberlappt; eine Sitzung, die so verworfen wurde, verlaengert das Fenster (die Last lief am Stueck weiter, 10.10.: bis 19:30).
E_HL = (_rolle('regler.hohe_last'), _rolle('regler.hohe_last_2'))
BUCHUNG = {'nachlauf_min': 60, 'tage_korrektur': 14, 'vorlauf_h': 6}

E_HL_ZEIT = {_rolle('regler.hohe_last'): (_rolle('regler.hohe_last_ab'), _rolle('regler.hohe_last_bis')),
             _rolle('regler.hohe_last_2'): (_rolle('regler.hohe_last_2_ab'), _rolle('regler.hohe_last_2_bis'))}   # = Verteiler HL_FENSTER

def hl_zeit(v):
    """BUCHUNG_AB_V1: Zustand eines input_datetime mit Datum und Zeit ('JJJJ-MM-TT HH:MM:SS', Ortszeit) -> datetime | None. Rein."""
    try:
        return fest(dt.datetime.strptime(str(v)[:19], '%Y-%m-%d %H:%M:%S').replace(tzinfo=TZ))
    except (TypeError, ValueError):
        return None

def stand_bei(r, t):
    """Stufenreihe [(t, v)] -> der Wert, der zu t galt (letzte Aenderung <= t), sonst None. Rein."""
    w = None
    for ti, v in r or []:
        if ti <= t:
            w = v
        else:
            break
    return w

def hl_wirksam(an, aus, rab, rbis):
    """BUCHUNG_AB_V1: Schalterfenster [an, aus] -> (von, bis, 'ab/bis') = [max(an, ab), min(aus, bis)] mit den Werten, die kurz vor dem
    Aus galten; ab/bis unlesbar -> (an, aus, 'Schalter'); der Schalter war nie im Fenster an -> None. Rein."""
    t = aus - dt.timedelta(seconds=1)
    ab, bis = hl_zeit(stand_bei(rab, t)), hl_zeit(stand_bei(rbis, t))
    if ab is None or bis is None or bis <= ab:
        return an, aus, 'Schalter'
    v, b_ = max(an, ab), min(aus, bis)
    return (v, b_, 'ab/bis') if b_ > v else None

E_VORHABEN = _rolle('regler.grosser_verbrauch')   # VORHABEN_V1 (28.12.2026): "Grosser Verbrauch geplant", ein Sensor der Integration

def vorhaben_fenster(m, a, b):
    """VORHABEN_V1: -> [(von, bis, schalter, schalter_an, quelle)] wie hl_fenster(mit=True) aus dem Sensor "Grosser Verbrauch geplant": was dort steht oder in den letzten
    Tagen stand, bis b. Den Sensor gibt es erst mit dem ersten Eintrag (404 = nichts angesagt); ein anderer Fehler wirft."""
    try:
        at = (m.ha.get('/api/states/' + E_VORHABEN) or {}).get('attributes') or {}
    except Exception as e:
        if getattr(e, 'code', None) == 404 or 'HTTP 404' in str(e): return []
        raise
    out = []
    for x in [y for k in ('vergangen', 'eintraege') for y in (at.get(k) if isinstance(at.get(k), list) else [])]:
        try:
            v, w = [fest(dt.datetime.fromtimestamp(float(x[k]), TZ)) for k in ('ab', 'bis')]
        except (KeyError, TypeError, ValueError, OverflowError, OSError):
            continue
        w = min(w, fest(b))
        if v < w and w > a: out.append((v, w, E_VORHABEN, v, 'ab/bis'))
    return out

def hl_fenster(m, a, b, mit=False):
    """-> [(von, aus)]: die angemeldeten Fenster 'Hohe Last' in [a, b] (HA-Verlauf; V15: Schalter und ab/bis, hl_wirksam);
    mit=True -> (von, aus, schalter, schalter_an, quelle), fuer ein nie wirksames Fenster (None, None, schalter, schalter_an, ...).
    Wirft bei HA-Fehler am Schalter; ab/bis unlesbar -> das Schalterfenster."""
    out = []
    for e in E_HL:
        r = reihe(m.ha, e, a, b); an = None; roh = []
        for t, v in r:
            if str(v) == 'on' and an is None:
                an = t
            elif str(v) != 'on' and an is not None:
                roh.append((an, t)); an = None
        if an is not None:
            roh.append((an, fest(b)))
        rab = rbis = None
        if roh:
            try:
                rab, rbis = [reihe(m.ha, x, a, b) for x in E_HL_ZEIT[e]]
            except Exception:
                rab = rbis = None
        for an_, aus_ in roh:
            w = hl_wirksam(an_, aus_, rab, rbis)
            out.append((w[0], w[1], e, an_, w[2]) if w else (None, None, e, an_, 'nie im Fenster'))
    out.sort(key=lambda x: (x[3], x[2]))
    return out if mit else sorted((x[0], x[1]) for x in out if x[0] is not None)


# LERN_BUCHUNG_V1 (11.10.2026) -- Betreiber 11.10.: "ob wir wenigstens die angemeldete last aus der grundlast rausgerechnet haben? ...
# wir lernen dazu ... oder wir filtern aus" -> "Angemeldetes raus": was angemeldet ist, steht als Buchung voll im Plan; im Gelernten
# (Lastprofil der Zeitreihe, Nachlauf, Sauna-Suche) zaehlte es doppelt. Nicht Angemeldetes bleibt drin (echtes Verhalten, robust ueber
# den Median). Die Fenster kommen aus dem HA-Verlauf (~15 Tage) und werden hier dauerhaft gehalten -- Leser: Nachlauf (unten) und
# zeitreihe.py lastprofil() (21 Tage).
KOPF_BUCHUNG = ['an', 'aus', 'schalter', 'quelle', 'schalter_an']   # V15: an/aus = wirksames Fenster, schalter_an = Schluessel
BUCHUNG_DATEI = os.path.join(DIR, 'buchung.csv')

def buchung_merken(neu, alt):
    """[(an, aus, schalter)] + Zeilen KOPF_BUCHUNG -> Zeilen: je Schalter und Beginn eine; ein Fenster, das beim letzten Lauf noch
    offen war, bekommt das spaetere Ende. Nichts faellt weg. Rein."""
    d = {}
    for z in alt:
        z = dict(z); z['schalter_an'] = z.get('schalter_an') or z.get('an')   # V14-Zeilen: an war der Schalter
        d[(z.get('schalter'), z['schalter_an'])] = z
    for x in neu:
        an, aus, e = x[0], x[1], x[2]
        if len(x) > 3:   # V15 BUCHUNG_AB_V1: (von, aus, schalter, schalter_an, quelle) -- solange der Verlauf reicht, gilt er
            k = (e, x[3].isoformat(timespec='seconds'))
            if an is None:
                d.pop(k, None); continue
            if x[4] == 'Schalter' and str(d.get(k, {}).get('quelle', '')).endswith('(ab/bis)'):
                continue   # ein Lesefehler an ab/bis ueberschreibt kein gutes Fenster
            d[k] = {'an': an.isoformat(timespec='seconds'), 'aus': aus.isoformat(timespec='seconds'), 'schalter': e,
                    'quelle': 'HA-Verlauf (%s)' % x[4], 'schalter_an': k[1]}
            continue
        k = (e, an.isoformat(timespec='seconds'))
        if k in d:
            a0 = _zeit(d[k].get('aus'))
            if a0 is None or aus > a0:
                d[k]['aus'] = aus.isoformat(timespec='seconds')
        else:
            d[k] = {'an': k[1], 'aus': aus.isoformat(timespec='seconds'), 'schalter': e, 'quelle': 'HA-Verlauf', 'schalter_an': k[1]}
    return sorted(d.values(), key=lambda z: (str(z.get('an')), str(z.get('schalter'))))

def buchung_fenster(zeilen):
    """Zeilen KOPF_BUCHUNG -> [(an, aus)] (nur lesbare, aus > an). Rein."""
    out = []
    for z in zeilen:
        a, b = _zeit(z.get('an')), _zeit(z.get('aus'))
        if a is not None and b is not None and b > a:
            out.append((a, b))
    return sorted(out)

def param_buchung(m, jetzt, schreiben, still, pfad=None, tage=None):
    """LERN_BUCHUNG_V1: Fenster 'Hohe Last' der letzten Tage aus dem HA-Verlauf -> buchung.csv (atomar, nur mit schreiben).
    -> dict(fenster=[(an, aus)], n, neu, status, text). HA unlesbar -> die Datei allein, Hinweis im Status. Wirft nur bei
    einer unlesbaren Datei."""
    p = pfad or BUCHUNG_DATEI; alt = lese_csv(p); hinweis = None
    try:
        neu = hl_fenster(m, jetzt - dt.timedelta(days=tage or BUCHUNG['tage_korrektur']), jetzt, mit=True)
        zeilen = buchung_merken(neu, alt)
    except Exception as e:
        zeilen = alt; hinweis = ('HA-Verlauf unlesbar: %s' % e)[:100]
    try:   # VORHABEN_V1: fuer sich, die Helfer von oben gibt es nur am Referenzstandort
        zeilen = buchung_merken(vorhaben_fenster(m, jetzt - dt.timedelta(days=tage or BUCHUNG['tage_korrektur']), jetzt), zeilen)
    except Exception as e:
        hinweis = hinweis or ('Gro\u00dfer Verbrauch unlesbar: %s' % e)[:100]
    if schreiben and zeilen != alt:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + '.tmp', 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=KOPF_BUCHUNG, extrasaction='ignore'); w.writeheader(); w.writerows(zeilen)
        os.replace(p + '.tmp', p)
    fw = buchung_fenster(zeilen); n_neu = len(zeilen) - len(alt)
    txt = 'Buchungen: %d Fenster hohe Last (%d neu)' % (len(fw), n_neu)
    txt += ', %d aus ab/bis, %.1f h' % (sum(1 for z in zeilen if str(z.get('quelle', '')).endswith('(ab/bis)')), sum((b_ - a_).total_seconds() for a_, b_ in fw) / 3600.0)
    r = {'fenster': fw, 'n': len(fw), 'neu': n_neu, 'status': 'OK' if not hinweis else 'OK (%s)' % hinweis, 'text': txt}
    if not still:
        print('  buchung: %s . %s' % (r['status'], txt))
    return r

def nacht_sitzungen(rest, fenster, a):
    """V14 LERN_BUCHUNG_V1: Sauna-Suche auf rest (ab 6 h vor der Nacht) mit der Kette hl_filter -> (Sauna, hohe Last), je nur
    Sitzungen mit Beginn >= a. Eine Last, die aus einer Anmeldung heraus weiterlief, bleibt hohe Last (10.10.: 09-15 Uhr angemeldet,
    am Stueck bis 19:30; die Nacht ab 17:00 sah vorher nur den Rest und nannte ihn Sauna). Rein."""
    sitz, verw = hl_filter(sauna_sitzungen(rest), fenster)
    return [s_ for s_ in sitz if s_[0] >= a], [s_ for s_ in verw if s_[0] >= a]

def nl_maskieren(serie, fenster):
    """LERN_BUCHUNG_V1: Viertel, die ein angemeldetes Fenster ueberlappen, -> None (zaehlen weder als Fall noch als Nachlauf noch
    im Median). -> (serie, Anzahl). Rein."""
    fw = [(a.timestamp(), b.timestamp()) for a, b in fenster or []]
    out = []; n = 0
    for t, w in serie:
        if w is not None and any(t < b and t + 900 > a for a, b in fw):
            out.append((t, None)); n += 1
        else:
            out.append((t, w))
    return out, n

def hl_filter(sitzungen, fenster, p=BUCHUNG):
    """[(start, ende, ...)] -> (behalten, verworfen). Zeitlich sortiert; eine verworfene Sitzung verlaengert das Fenster. Rein."""
    nl = dt.timedelta(minutes=p['nachlauf_min']); fw = list(fenster); beh, verw = [], []
    for s in sorted(sitzungen, key=lambda x: x[0]):
        st, en = s[0], s[1]
        if any(st < aus + nl and en > an for an, aus in fw):
            verw.append(s); fw.append((st, en))
        else:
            beh.append(s)
    return beh, verw

def sauna_korrektur(zeilen, fenster, ab, p=BUCHUNG):
    """BUCHUNG_WAHR_V1: gueltige Sitzungen aus der Suche ('Grundlast minus Plugs') ab 'ab', die zu einer hohen Last gehoeren -> gueltig 0
    mit Grund. Loescht nichts (Zeugen-Reihe). -> (zeilen neu, Anzahl geaendert). Rein."""
    MARK = 'hohe Last angemeldet (BUCHUNG_WAHR_V1)'
    kand = []
    for i, z in enumerate(zeilen):
        t = _zeit(z.get('start')); e = _zeit(z.get('ende'))
        if t is not None and e is not None and t >= ab and z.get('quelle') == 'Grundlast minus Plugs' and (
                str(z.get('gueltig')) == '1' or z.get('grund') == MARK):   # V15: auch die schon verworfenen pruefen
            kand.append((t, e, i))
    _, verw = hl_filter(kand, fenster, p)
    vi = {i for _t, _e, i in verw}
    neu = [dict(z) for z in zeilen]; n = 0
    for _t, _e, i in kand:
        if i in vi and (str(neu[i].get('gueltig')) != '0' or neu[i].get('grund') != MARK):
            neu[i]['gueltig'] = '0'; neu[i]['grund'] = MARK; n += 1
        elif i not in vi and neu[i].get('grund') == MARK:   # V15 BUCHUNG_AB_V1: nur das breite Schalterfenster hatte sie verworfen
            neu[i]['gueltig'] = '1'; neu[i]['grund'] = 'OK (wieder gueltig: ausserhalb ab/bis, BUCHUNG_AB_V1)'; n += 1
    return neu, n


# URLAUB_LERN_V1 (28.10.2026) -- Betreiber 26.10.: "die frage ist ja bswp. auch ob und dass nach dem urlaub das bekannte strom und
# waermeprofil weiterlaeuft und nicht schon veraltet oder nicht mehr vorhanden ist". Gemessen 28.10. (S2610E): kein Lerner kannte
# den Urlaub -- das Lastprofil der Zeitreihe (21 Tage), die Abstaende der Geraete, der Nachlauf und die Nachtbilanz lernten die
# abgesenkten Tage als Alltag. Regel: was im Urlaub geschah, ist kein Alltag und zaehlt in keinem Lerner; die Zeugen-CSVs bleiben
# unveraendert (gefiltert wird beim Lesen). Fenster = [Absenkbeginn, Ankunft bzw. "Urlaub beenden"] + 12 h Estrich, aus den
# Plan-Dateien des Verteilers (attr.urlaub) dauerhaft in ~/modell/urlaub.csv (die Plan-Dateien reichen ~2 Tage, das Lastprofil 21).
# Leser: Nachlauf, Haushalt (Abstaende), Nachtbilanz, Hauskreis-Tag, Hauskreis-Nacht (Pumpe Ein) hier; zeitreihe.py lastprofil().
# URLAUB_LERN_V1 fest seit MODELL_V35 (Rueckweg ein --zurueck).
# Widerlegt, wenn nach einer Rueckkehr der Haushalt tagelang ueber dem Plan liegt, weil die Wochen VOR dem Urlaub nicht mehr gelten.
URLAUB = {'nach_h': 12.0, 'plan_tage': 3, 'abstand_min_h': 24.0}
KOPF_URLAUB = ['bis', 'an', 'ende', 'quelle', 'stand']
URLAUB_DATEI = os.path.join(DIR, 'urlaub.csv')
# URLAUB_SAAT: die Saat (Zeilen wie KOPF_URLAUB) steht in der Standort-Datei (STARTWERTE_STANDORT_V1, startwerte_lesen); ohne Datei leer.

def urlaub_abgesenkt(stand, u):
    """attr.urlaub eines Plans -> True, wenn das Haus zu 'stand' im Urlaub abgesenkt (oder im Vorheizen) war. Rein."""
    if not isinstance(u, dict) or u.get('aktiv') is not True or _zeit(u.get('bis')) is None:
        return False
    ab = _zeit(u.get('absenken_ab'))
    return ab is None or ab <= stand

def urlaub_merken(plaene, alt):
    """plaene [(stand, attr.urlaub)] + Zeilen KOPF_URLAUB -> Zeilen, je Ankunft ('bis') eine. Beginn = der frueheste abgesenkte Plan;
    Ende = 'bis', ausser ein spaeterer Plan vor 'bis' ist nicht mehr im Urlaub mit diesem 'bis' (beendet) -> dessen Stand.
    Nichts faellt weg. Rein."""
    d = {}
    for z in alt:
        b = _zeit(z.get('bis'))
        if b is not None:
            d[b.isoformat(timespec='seconds')] = dict(z)
    pl = sorted((s, u) for s, u in plaene if s is not None)
    for s, u in pl:
        if not urlaub_abgesenkt(s, u):
            continue
        b = _zeit(u['bis']); k = b.isoformat(timespec='seconds')
        z = d.get(k) or {'bis': k, 'an': s.isoformat(timespec='seconds'), 'ende': k, 'quelle': 'Plan-Dateien (attr.urlaub)', 'stand': ''}
        a0 = _zeit(z.get('an'))
        if a0 is None or s < a0:
            z['an'] = s.isoformat(timespec='seconds')
        s0 = _zeit(z.get('stand'))
        if s0 is None or s > s0:
            z['stand'] = s.isoformat(timespec='seconds')
        d[k] = z
    for k, z in d.items():   # beendet? der erste Plan nach dem letzten abgesenkten, der nicht mehr in diesem Urlaub ist
        b = _zeit(k); la = max((s for s, u in pl if urlaub_abgesenkt(s, u) and _zeit(u['bis']) == b), default=None)
        if la is None:
            continue
        nach = [s for s, u in pl if s > la and not (urlaub_abgesenkt(s, u) and _zeit(u['bis']) == b)]
        e0 = _zeit(z.get('ende'))
        if nach and nach[0] < b and (e0 is None or nach[0] < e0):
            z['ende'] = nach[0].isoformat(timespec='seconds'); z['quelle'] = str(z.get('quelle') or '') + ' . beendet'
    return sorted(d.values(), key=lambda z: str(z.get('an')))

def urlaub_fenster(zeilen, nach_h=URLAUB['nach_h']):
    """Zeilen KOPF_URLAUB -> [(an, ende + nach_h)] (nur lesbare, ende > an). Rein."""
    out = []
    for z in zeilen:
        a, e = _zeit(z.get('an')), _zeit(z.get('ende'))
        if a is not None and e is not None and e > a:
            out.append((a, e + dt.timedelta(hours=nach_h)))
    return sorted(out)

def urlaub_aus(zeilen, fenster, von_h, dauer_h, nur=None):
    """Zeilen einer Reihe (datum = Tag des Fallbeginns) -> Kopien, ein Fall [datum von_h, + dauer_h], der ein Urlaubsfenster beruehrt,
    gueltig '0' mit Grund; die Datei bleibt, wie sie ist. nur(z) -> nur solche Zeilen pruefen. -> (zeilen, Anzahl). Rein."""
    if not fenster:
        return zeilen, 0
    out = []; n = 0
    for z in zeilen:
        try:
            tag = dt.date.fromisoformat(str(z.get('datum'))[:10])
        except ValueError:
            out.append(z); continue
        a = wand(tag, von_h); b = a + dt.timedelta(hours=dauer_h)
        if str(z.get('gueltig')) == '1' and (nur is None or nur(z)) and any(a < fe and b > fa for fa, fe in fenster):
            z = dict(z); z['gueltig'] = '0'; z['grund'] = 'Urlaub (URLAUB_LERN_V1)'; n += 1
        out.append(z)
    return out, n

def urlaub_plaene(verzeichnis=None, tage=URLAUB['plan_tage'], jetzt=None):
    """Plan-Dateien der letzten tage -> [(stand, attr.urlaub)]. Eine unlesbare Datei faellt weg."""
    verzeichnis = verzeichnis or os.path.join(HOME, 'verteiler')
    jetzt = jetzt or fest(dt.datetime.now(TZ))
    grenze = 'plan_%s.json' % (jetzt - dt.timedelta(days=tage)).strftime('%Y%m%d_%H%M')
    out = []
    for pf in sorted(glob.glob(os.path.join(verzeichnis, 'plan_*.json'))):
        if os.path.basename(pf) < grenze:
            continue
        try:
            with open(pf) as fh:
                d_ = json.load(fh)
            out.append((_zeit(d_.get('stand')), (d_.get('attr') or {}).get('urlaub')))
        except Exception:
            continue
    return out

def param_urlaub(jetzt, schreiben, still, pfad=None, verzeichnis=None):
    """URLAUB_LERN_V1: Plan-Dateien -> urlaub.csv (atomar, nur mit schreiben) -> dict(fenster, n, neu, status, text). Ohne Plan-
    Dateien die Datei allein. Wirft nur bei einer unlesbaren Datei."""
    p = pfad or URLAUB_DATEI; alt = lese_csv(p); hinweis = None
    basis = alt if alt else [dict(z) for z in URLAUB_SAAT]
    try:
        zeilen = urlaub_merken(urlaub_plaene(verzeichnis, jetzt=jetzt), basis)
    except Exception as e:
        zeilen = basis; hinweis = ('Plan-Dateien unlesbar: %s' % e)[:100]
    if schreiben and zeilen != alt:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + '.tmp', 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=KOPF_URLAUB, extrasaction='ignore'); w.writeheader(); w.writerows(zeilen)
        os.replace(p + '.tmp', p)
    fw = urlaub_fenster(zeilen)
    txt = 'Urlaub: %d Fenster, %.0f h ohne Lernen (+%.0f h Estrich je Fenster)%s' % (
        len(fw), sum((b_ - a_).total_seconds() for a_, b_ in fw) / 3600.0, URLAUB['nach_h'], '')
    r = {'fenster': fw, 'n': len(fw), 'neu': len(zeilen) - len(alt), 'status': 'OK' if not hinweis else 'OK (%s)' % hinweis, 'text': txt}
    if not still:
        print('  urlaub: %s . %s' % (r['status'], txt))
    return r

def urlaub_ueber(a, b, fenster, min_h=URLAUB['abstand_min_h']):
    """True, wenn zwischen den Laeufen a und b mindestens min_h Urlaub lagen (der Lauf am Morgen der Abreise, im Fenster ab
    Absenkbeginn, ist noch Alltag -- am Abreisetag: Absenken ab 04:00, Geschirrspueler 10:00). Rein."""
    return any((min(b, fe) - max(a, fa)).total_seconds() >= min_h * 3600.0 for fa, fe in fenster or [])
# --- /URLAUB_LERN_V1 ---


# LAST_NACHLAUF_V1 -- wie lange haelt eine Last ueber dem Profil an? Leser: der Verteiler (LAST_LIVE_V1): misst er 15 min lang mehr als
# geplant, rechnet er den Ueberschuss mit dieser Reihe in die naechsten 4 h (vorher exp(-t/1,5 h), gesetzt). Betreiber 26.09.: "das muss
# doch gemessen sein". Fall = ein Viertel mit >= fall_kw ueber dem Median desselben Ortsviertels der letzten 60 Tage; r(h) = Mittel
# ueber alle Faelle von max(0, Ueberschuss nach h Vierteln) / Ueberschuss im Fall. OK ab episoden_min getrennten Episoden.
NACHLAUF = {'tage': 60, 'fall_kw': 1.0, 'viertel': 16, 'episoden_min': 10, 'faelle_min': 30, 'grenzen': (0.0, 1.2),
            'oid': 'hausverbrauch_grundlast'}   # NACHLAUF_ROLLE_V1: gilt nur noch mit NACHLAUF_ROLLE = False (V31); sonst nl_objekt()
# NACHLAUF_ROLLE_V1 (20.11.2026, Buendel e0712b; Zweitpruefer e0112e, LIESMICH 83): seit Katalog V27 zeigt haus.grundlast_kw auf den Rechner
#   (sensor.grundlast_rechner), die Live-Last des Verteilers kommt von dort -- der Nachlauf lernte weiter fest an der HA-Vorlage. Jetzt der
#   Objektname in Influx aus dem Schluessel wie lernen.py _objekt (entity_id ohne Domain). Rolle nicht zugeordnet -> 'ZU WENIG: Rolle ... fehlt
#   am Standort' ohne Influx-Frage (nie still die Konstante); unbekannter Schluessel oder ein Fehler des Standorts wirft (FEHLER im Block).
#   Zu kurze Reihe (Rechner erst seit 13.11.): derselbe Weg wie bei ZU WENIG bisher -- kein Wert, der Verteiler rechnet mit exp(-t/1,5 h);
#   der Status nennt 'Werte seit TT.MM. (n Tage von 60) aus <objekt>'. Kein Rueckfall auf die Vorlage. Rechnung (nachlauf_rechnen) gleich.
#   Rueckweg sed -i 's/^NACHLAUF_ROLLE = True/NACHLAUF_ROLLE = False/' ~/modell.py
NACHLAUF_ROLLE = True


def nl_objekt(p=NACHLAUF):
    """NACHLAUF_ROLLE_V1: -> (Objektname in Influx, None) oder (None, Status mit Grund). Schalter aus: die Konstante p['oid'] wie V31."""
    if not NACHLAUF_ROLLE:
        return p['oid'], None
    try:
        e = basis_anlage.ent('haus.grundlast_kw')   # NACHLAUF_ROLLE_V1: die Groesse des Lastprofils = LIVE_E des Verteilers (vt_01) = HAUS_LEISTUNG in lernen.py
    except basis_anlage.RolleFehlt:
        return None, 'ZU WENIG: Rolle haus.grundlast_kw fehlt am Standort -- kein Nachlauf gemessen'
    return e.split('.', 1)[1], None


def nl_seit(serie, oid, p=NACHLAUF):
    """NACHLAUF_ROLLE_V1: Zusatz zum Status ZU WENIG -- seit wann die Reihe Werte hat. Leere Reihe -> '' (Status 'keine Reihe' wie V31). Rein."""
    if not serie:
        return ''
    t_ = sorted(int(t) for t, w in serie if w is not None)
    if not t_:
        return ' . keine Werte aus %s' % oid
    tage = (max(int(t) for t, _ in serie) - t_[0]) / 86400.0
    return ' . Werte seit %s (%.0f Tage von %d) aus %s' % (dt.datetime.fromtimestamp(t_[0], TZ).strftime('%d.%m.'), tage, p['tage'], oid)


def nl_serie(cfg, oid, tage):
    """15-min-Mittel aus Influx bzw. dem Mitschnitt (REIHEN_V1) -> [(epoch Viertelanfang, W|None)], leere Viertel None."""
    from basis import reihen as basis_reihen   # REIHEN_V1: die eine Lese-Stelle (Schalter QUELLE dort; 'influx' = die Abfrage bis V32)
    return pl_csv_lesen(basis_reihen.mittel_15m(cfg, oid, tage, PL['bucket']))

def nachlauf_rechnen(serie, p=NACHLAUF):
    """[(epoch Viertelanfang, W|None)] -> dict(wert=r[0..viertel-1], n, episoden, status, text). Rein."""
    pts = sorted((int(t), w) for t, w in serie)
    if not pts:
        return {'wert': None, 'n': 0, 'episoden': 0, 'status': 'ZU WENIG: keine Reihe', 'text': 'Nachlauf: keine Reihe'}
    t0 = pts[0][0]; idx = {(t - t0) // 900: w for t, w in pts}
    n_ = max(idx) + 1
    slot = lambda i: dt.datetime.fromtimestamp(t0 + i * 900, TZ).strftime('%H:%M')
    je = {}
    for i in range(n_):
        w = idx.get(i)
        if w is not None:
            je.setdefault(slot(i), []).append(w)
    med = {s: statistics.median(v) for s, v in je.items()}
    ueb = [((idx[i] - med[slot(i)]) / 1000.0) if idx.get(i) is not None else None for i in range(n_)]
    faelle = [i for i in range(n_) if ueb[i] is not None and ueb[i] >= p['fall_kw']]
    epi = sum(1 for k, i in enumerate(faelle) if k == 0 or faelle[k - 1] != i - 1)
    r = []
    for h in range(p['viertel']):
        x = [max(0.0, ueb[i + h]) / ueb[i] for i in faelle if i + h < n_ and ueb[i + h] is not None]
        r.append(round(min(p['grenzen'][1], max(p['grenzen'][0], sum(x) / len(x))), 4) if x else None)
    if r and r[0] is not None:
        r[0] = 1.0
    ok = len(faelle) >= p['faelle_min'] and epi >= p['episoden_min'] and all(x is not None for x in r)
    k = lambda x: ('%.0f' % (x * 100)) if x is not None else '-'
    txt = 'Nachlauf: nach 1 h noch %s %%, nach 2 h %s %%, nach 4 h %s %% (%d Faelle, %d Episoden, %d Tage)' % (
        k(r[4] if len(r) > 4 else None), k(r[8] if len(r) > 8 else None), k(r[-1] if r else None), len(faelle), epi, p['tage'])
    return {'wert': r if ok else None, 'n': len(faelle), 'episoden': epi,
            'status': 'OK' if ok else 'ZU WENIG: %d Faelle, %d Episoden (mind. %d/%d)' % (len(faelle), epi, p['faelle_min'], p['episoden_min']),
            'text': txt}

def param_nachlauf(schreiben, still, holen=None, cfg_pfad=None, p=NACHLAUF, fenster=None):
    """LAST_NACHLAUF_V1: -> Parameter. holen(cfg) ersetzt den Influx-Abruf (Selbsttest). Zaehlt nur mit FEHLER in den Gesamtstatus.
    LERN_BUCHUNG_V1: fenster = angemeldete hohe Last -> diese Viertel zaehlen nicht.
    NACHLAUF_ROLLE_V1: die Reihe aus dem Schluessel haus.grundlast_kw (nl_objekt); ohne Rolle der Grund als Status, ohne Influx-Frage. Mit holen
    wie V31 (der Haken ersetzt den Abruf samt Objekt)."""
    oid, grund = nl_objekt(p) if holen is None else (None, None)   # NACHLAUF_ROLLE_V1
    if grund is not None:   # NACHLAUF_ROLLE_V1: Rolle fehlt -- kein Wert, der Verteiler rechnet mit dem Rueckfall, der Grund steht da
        r = {'wert': None, 'n': 0, 'episoden': 0, 'status': grund, 'text': 'Nachlauf: ' + grund.split(': ', 1)[1]}
        if not still:
            print('  nachlauf: %s . %s' % (r['status'], r['text']))
        return r
    cfg = pl_cfg(cfg_pfad) if holen is None else None   # CFG_NUR_INFLUX_V1
    serie = holen(cfg) if holen is not None else nl_serie(cfg, oid, p['tage'])   # NACHLAUF_ROLLE_V1: oid aus dem Schluessel (Schalter aus: p['oid'])
    seit = nl_seit(serie, oid, p) if NACHLAUF_ROLLE and oid is not None else ''   # NACHLAUF_ROLLE_V1: vor der Maske (die Reihe, wie Influx sie hat)
    woher = ' . Reihe aus %s' % oid if NACHLAUF_ROLLE and oid is not None and serie else ''   # NACHLAUF_ROLLE_V1: der Text nennt die Quelle (leere Antwort: wie V31)
    serie, n_m = nl_maskieren(serie, fenster)
    r = nachlauf_rechnen(serie, p)
    if seit and not str(r['status']).startswith('OK'):   # NACHLAUF_ROLLE_V1: zu kurze Reihe -> der Grund im Status
        r['status'] += seit
    if n_m:
        r['text'] += ' . ohne %d Viertel angemeldeter Last' % n_m
    r['text'] += woher   # NACHLAUF_ROLLE_V1
    if not still:
        print('  nachlauf: %s . %s' % (r['status'], r['text']))
    return r


KERN_LERNT = True   # KERN_LERNT_V1 (19.12.2026, Paket 20d): Rueckweg sed -i 's/^KERN_LERNT = True/KERN_LERNT = False/' ~/modell.py (dann PRUEFEN wie V39)


KERN_LERNT_NIE = ('fehlt', 'keine Reihe')   # KERN_LERNT_V1 (Zweitpruefer 20d B7): eine fehlende Rolle oder Reihe ist ein Befund, kein Lernen


def _lernt(s):
    """KERN_LERNT_V1: ein Teil, dem nur Daten fehlen (ZU WENIG: zu wenige Faelle, noch keine Punkte) -- kein Befund, er lernt noch. Fehlt eine
    Rolle oder die ganze Reihe, bleibt es PRUEFEN (eine Einrichtungsluecke, kein Lernen). Ausfaelle der Quellen meldet der Waechter an den Quellen. Rein."""
    s = str(s)
    return KERN_LERNT and s.startswith('ZU WENIG') and not any(w in s for w in KERN_LERNT_NIE)


def gesamt_status(teile):
    """teile: [(name, status)] -> OK, LERNT: ... (KERN_LERNT_V1: alle nicht guten Teile lernen nur noch -- neuer Standort, der Plan rechnet mit
    Startwerten) oder PRUEFEN: ... (mindestens ein echter Befund; dann wie V39). Rein, testbar."""
    if all(_gut(s_) for _, s_ in teile):
        return 'OK'
    if all(_gut(s_) or _lernt(s_) for _, s_ in teile):
        return 'LERNT: ' + ' . '.join('%s %s' % (n, s_) for n, s_ in teile if not _gut(s_))
    return 'PRUEFEN: ' + ' . '.join('%s %s' % (n, s_) for n, s_ in teile if not _gut(s_))   # LERNER_DING_V1: AUS wie OK


HINWEIS_KLARTEXT = True   # HINWEIS_KLARTEXT_V1 (11.10.2026): Rueckweg sed -i 's/^HINWEIS_KLARTEXT = True/HINWEIS_KLARTEXT = False/' ~/modell.py
_TEIL_NAME = {'entlade_faktor': 'Akku-Entladefaktor', 'satt_ruecklauf_c': 'Satt-Punkt der WP', 'satt_unten_c': 'Satt-Punkt der WP',
              'satt_puffer_kwh': 'Satt-Punkt der WP', 'haushalt': 'Haushalt-Lerner', 'profile': 'Ger\u00e4teprofile',
              'haushalt_abw_kwh': 'Haushaltsabweichung', 'last_nachlauf': 'Nachlauf', 'buchung': 'Buchungen', 'platz_faktor': 'Platz-Faktor',
              'k_steh_kwh_h_k': 'Stehverlust Puffer', 'hk_haus_nacht_kwh_h': 'Heizkreis Haus', 'guetegrad': 'G\u00fctegrad', 'ng_kreis_kwh_h': 'Heizkreis Nebengeb\u00e4ude',
              'puffer_morgen': 'Puffer \u00fcber Nacht', 'urlaub': 'Urlaub-Fenster', 'heizbedarf': 'Heizbedarf', 'wp_strom': 'Strom der W\u00e4rmepumpe'}

def nacht_hinweis(nb):
    """HINWEIS_KLARTEXT_V1: Nachtbilanz -> ein Satz fuer die Front, '' wenn sie OK ist. Rein."""
    if not str(nb.get('status', '')).startswith('PRUEFEN') or nb.get('plan_netz_kwh') is None:
        return ''
    k = lambda x: ('%.1f' % x).replace('.', ',')
    t = 'Letzte Nacht %s kWh mehr Netz als geplant (%s statt %s kWh)' % (k(nb['netz_kwh'] - nb['plan_netz_kwh']), k(nb['netz_kwh']), k(nb['plan_netz_kwh']))
    gr = ['Last ab %s' % str(x).replace(' ', ', ', 1) for x in nb.get('hohe_last') or []] + ['Sauna ab %s' % str(x).replace(' ', ', ', 1) for x in nb.get('sauna') or []]
    gl, ph = nb.get('grundlast_kwh'), nb.get('plan_haus_kwh')
    if not gr and isinstance(gl, (int, float)) and isinstance(ph, (int, float)) and gl - ph > 1.0:
        gr.append('Haus %s kWh \u00fcber dem Plan' % k(gl - ph))
    return t + (' \u2013 ' + ' \u00b7 '.join(gr) if gr else '')

def kern_hinweis(teile, nb):
    """HINWEIS_KLARTEXT_V1: [(name, status)] -> Klartext je Teil, der nicht OK ist (' \u00b7 ' getrennt, <= 250), sonst ''. Rein."""
    import re
    out = []
    for n, s_ in teile:
        if _gut(s_) or _lernt(s_):   # LERNER_DING_V1: ein Lerner ohne Ding meldet nichts; KERN_LERNT_V1: ein lernender Teil auch nicht (kein Befund)
            continue
        if n == 'nacht':
            h = nacht_hinweis(nb) or 'Nachtbilanz: %s' % s_
        elif n == 'puffer_morgen' and str(s_).startswith('PRUEFEN: '):   # V19 PUFFER_MORGEN_V1
            h = 'Puffer \u00fcber Nacht: ' + str(s_)[9:].replace('ae', '\u00e4').replace('ue', '\u00fc')
        elif n == 'lauf':
            m = re.match(r'^PRUEFEN: Stopp vor Satt am Ziel (.+)$', str(s_))
            h = ('WP-Lauf vor dem Satt-Punkt beendet (%s)' % m.group(1)) if m else 'WP-Lauf: %s' % s_
        else:
            h = '%s: %s' % (_TEIL_NAME.get(n, n), s_)
        if h not in out:
            out.append(h)
    return ' \u00b7 '.join(out)[:250]


def nacht_ende(jetzt):
    """Ende des Tagesfensters: heute 09:00, vor 09:15 gestern 09:00 (wie die Nachtbilanz)."""
    j = fest(jetzt); ende = wand(j.date(), NACHT['bis_h'])   # M12_NACHT_V1: der Vortag ueber die Wanduhr
    return wand(j.date() - dt.timedelta(days=1), NACHT['bis_h']) if j < ende + dt.timedelta(minutes=15) else ende


def nacht_fenster(jetzt):
    """M12_NACHT_V1: die Nacht der Nachtbilanz -> (gestern 17:00, heute 09:00) Wanduhr, Laenge echt (16 h, am 25.10. 17, am
    28.03. 15). Rein."""
    b = nacht_ende(jetzt)
    return wand(b.date() - dt.timedelta(days=1), NACHT['von_h']), b


# ---------------- Nachtbilanz ----------------
def plan_datei(vor, verzeichnis=None):
    """Die juengste Plan-Datei des Verteilers mit Stand <= vor (Name plan_YYYYMMDD_HHMM.json)."""
    verzeichnis = verzeichnis or os.path.join(HOME, 'verteiler')
    grenze = 'plan_%s.json' % vor.strftime('%Y%m%d_%H%M')
    k = sorted(x for x in glob.glob(os.path.join(verzeichnis, 'plan_*.json')) if os.path.basename(x) <= grenze)
    return k[-1] if k else None


def plan_summen(pfad, a, b):
    with open(pfad) as fh:
        p = json.load(fh)
    r = p['reihen']; ix = [i for i, x in enumerate(p['zeiten']) if a <= dt.datetime.fromisoformat(x) < b]
    s = lambda k: round(sum(r[k][i] for i in ix), 2) if k in r else None
    live = s('live')   # V13: Verteiler V47 LAST_LIVE_V1 -- der Zuschlag aus der Messung um 16:51 ist keine Prognose, er zaehlt nicht zum Plan-Haushalt
    haus = s('haushalt'); haus = round(haus - live, 2) if haus is not None and live is not None else haus
    return {'stand': p.get('stand'), 'version': p.get('version'), 'netz': s('netz'), 'haus': haus, 'wp': s('wp_el'), 'erwartet': s('erwartet'),
            'live': live, 'viertel': len(ix), 'buchung': list(((p.get('attr') or {}).get('buchung') or {}).keys())}


def nachtbilanz(m, jetzt, verzeichnis=None, gelernt_pfad=None):
    a, b = nacht_fenster(jetzt)   # M12_NACHT_V1
    nb = {'von': a.isoformat(timespec='minutes'), 'bis': b.isoformat(timespec='minutes')}
    nb['netz_kwh'] = round(m.kwh(E_NETZ, a, b), 2); nb['export_kwh'] = round(m.kwh(E_NETZ, a, b, -1), 2)
    nb['haus_kwh'] = round(m.kwh(E_HAUS, a, b), 2); nb['wp_kwh'] = round(m.kwh(E_WP, a, b), 2)
    smin, tmin = m.minimum(E_SOC, a, b); nb['byd_min_pct'] = smin; nb['byd_min_um'] = tmin.strftime('%H:%M') if tmin else None
    nb['d2_geliefert_kwh'] = round(m.kwh(E_D2, a, b), 2)
    dmin, tdm = m.minimum(E_D2SOC, a, b); nb['d2_min_pct'] = dmin; nb['d2_min_um'] = tdm.strftime('%H:%M') if tdm else None
    st = reihe(m.ha, E_D2ST, a, b); off = 0.0
    for (t, v), (n, _) in zip(st, st[1:] + [(b, None)]):
        if str(v).lower() not in ('online', 'on'):
            off += (n - t).total_seconds() / 60.0
    nb['d2_offline_min'] = round(off)
    try:   # V7 NACHT_HAUSHALT_V1: gemessen wie der Plan rechnet -- Grundlast, darin die Plug-Geraete und ein Sauna-Abend
        gr = reihe(m.ha, E_GL, a, b); fg = m.fak(E_GL)
        pr = {e: reihe(m.ha, e, a, b) for e in plug_quellen(gelernt_pfad)}
        nb['grundlast_kwh'] = round(integ(gr, a, b, fg), 2) if gr else None
        nb['geraete_kwh'] = round(sum(integ(r_, a, b, m.fak(e)) for e, r_ in pr.items()), 2)
        a_s = a - dt.timedelta(hours=BUCHUNG['vorlauf_h'])   # V14 LERN_BUCHUNG_V1: Suche ab 6 h vor der Nacht, damit die Kette sieht, was aus einer Anmeldung weiterlief
        gs = reihe(m.ha, E_GL, a_s, b)
        gl = viertel_mittel(gs, a_s, b, fg); pl = [viertel_mittel(reihe(m.ha, e, a_s, b), a_s, b, m.fak(e)) for e in pr]
        rest = {k: (v - sum((x.get(k) or 0.0) for x in pl)) if v is not None else None for k, v in gl.items()}
        try:   # V13 BUCHUNG_WAHR_V1: eine angemeldete hohe Last ist kein Sauna-Abend
            fw_n = hl_fenster(m, a - dt.timedelta(days=1), b)
        except Exception as e_b:
            fw_n = []; nb['buchung_hinweis'] = ('Buchungen unlesbar: %s' % e_b)[:100]
        sitz, verw = nacht_sitzungen(rest, fw_n, a)   # V14: gezaehlt wird nur, was in der Nacht beginnt
        sitz = sitz if sauna_da() else []   # SAUNA_DING_V1
        _e = lambda st, en: sum(max(0.0, rest[k]) * 0.25 for k in rest if st <= k < en and rest[k] is not None)
        ss = [(st, _e(st, en)) for st, en, _, _, _ in sitz]
        nb['sauna'] = ['%s %s kWh' % (st.strftime('%H:%M'), ('%.1f' % e).replace('.', ',')) for st, e in ss]
        nb['sauna_kwh'] = round(sum(e for _, e in ss), 2)
        nb['hohe_last'] = ['%s %s kWh' % (st.strftime('%H:%M'), ('%.1f' % _e(st, en)).replace('.', ',')) for st, en, _, _, _ in verw]
        nb['haus_status'] = 'OK' if gr else 'FEHLER: keine Grundlast-Historie'
    except Exception as e:
        nb.update({'grundlast_kwh': None, 'geraete_kwh': None, 'sauna': [], 'sauna_kwh': None, 'hohe_last': [], 'haus_status': ('FEHLER: %s' % e)[:100]})
    pf = plan_datei(a, verzeichnis)
    if pf:
        ps = plan_summen(pf, a, b)
        nb.update({'plan_stand': ps['stand'], 'plan_netz_kwh': ps['netz'], 'plan_haus_kwh': ps['haus'], 'plan_wp_kwh': ps['wp'], 'plan_live_kwh': ps['live'],
                   'plan_erwartet_kwh': ps['erwartet'], 'plan_version': ps['version'],
                   'buchung': ps['buchung']})
    else:
        nb.update({'plan_stand': None, 'plan_netz_kwh': None, 'plan_haus_kwh': None, 'plan_wp_kwh': None, 'buchung': [],
                   'plan_erwartet_kwh': None, 'plan_version': None})
    nb['plan_ohne_kwh'], nb['abw_mit_kwh'], nb['abw_ohne_kwh'] = haus_abw(nb)   # V7
    nb['status'], nb['text'] = nacht_urteil(nb)
    return nb


def nacht_urteil(nb):
    """-> (status, Klartext). PRUEFEN, wenn das Netz deutlich ueber dem Plan lag. Rein, testbar."""
    k = lambda x, d=1: ('%.*f' % (d, x)).replace('.', ',') if isinstance(x, (int, float)) else '-'
    t = 'Nacht %s.-%s.: Netz %s kWh (Plan %s)' % (nb['von'][8:10], nb['bis'][8:10], k(nb['netz_kwh']), k(nb.get('plan_netz_kwh')))
    pe = nb.get('plan_erwartet_kwh')   # V7: Haushalt gegen Haushalt (gemessen die Grundlast, nicht mehr der AC-Bus)
    t += ' . Haushalt %s kWh (Plan %s%s)' % (k(nb.get('grundlast_kwh')), k(nb.get('plan_haus_kwh')), ', davon erwartet %s' % k(pe) if pe else '')
    if nb.get('geraete_kwh') is not None:
        t += ' . Geraete %s' % k(nb['geraete_kwh'])
    if nb.get('sauna'):
        t += ' . Sauna-Abend %s' % ', '.join(nb['sauna'])
    if nb.get('hohe_last'):   # V13 BUCHUNG_WAHR_V1
        t += ' . hohe Last %s' % ', '.join(nb['hohe_last'])
    if nb.get('byd_min_pct') is not None:
        t += ' . BYD min %s %% um %s' % (k(nb['byd_min_pct'], 0), nb.get('byd_min_um'))
    t += ' . Delta %s kWh geliefert' % k(nb['d2_geliefert_kwh'], 2)
    if nb.get('d2_offline_min'):
        t += ', %d min offline' % nb['d2_offline_min']
    if nb.get('wp_kwh', 0) > 0.05:
        t += ' . WP %s kWh' % k(nb['wp_kwh'])
    if nb.get('buchung'):
        t += ' . gebucht: %s' % ', '.join(nb['buchung'])
    if nb.get('plan_netz_kwh') is None:
        return 'OK (ohne Plan-Datei)', t
    if nb['netz_kwh'] > nb['plan_netz_kwh'] + NACHT['netz_warn_kwh']:
        return 'PRUEFEN: Netz %s kWh ueber dem Plan' % k(nb['netz_kwh'] - nb['plan_netz_kwh']), t
    return 'OK', t


# ---------------- V7: Nachtbilanz Haushalt gegen Haushalt (NACHT_HAUSHALT_V1) ----------------
def plug_quellen(gelernt_pfad=None):
    """Die Plug-Sensoren der Geraete -- dieselbe Quelle wie param_haushalt (quelle im Profil-Lerner)."""
    db = json.load(open(gelernt_pfad or HAUS['gelernt_pfad']))
    return sorted(set(v['quelle'] for v in (db.get('geraete') or {}).values() if v.get('quelle')))


def haus_abw(nb):
    """-> (plan_ohne, gemessen - Plan mit Erwartung, gemessen - Plan ohne). None, wo eine Seite fehlt. Rein, testbar."""
    gl, ph, pe = nb.get('grundlast_kwh'), nb.get('plan_haus_kwh'), nb.get('plan_erwartet_kwh')
    po = round(ph - pe, 2) if None not in (ph, pe) else None
    return (po, round(gl - ph, 2) if None not in (gl, ph) else None, round(gl - po, 2) if None not in (gl, po) else None)


def nacht_zeile(nb):
    """Nachtbilanz -> Zeile KOPF_NACHT. Gueltig nur mit gemessener Grundlast und einem Plan mit Reihe 'erwartet' (ab
    VERTEILER_V26) -- sonst gibt es nichts zu vergleichen. Leere Werte als '' (die CSV-Regel). Rein, testbar."""
    po, am, ao = haus_abw(nb)
    z = {'datum': str(nb.get('von') or '')[:10], 'plan_stand': nb.get('plan_stand'), 'plan_version': nb.get('plan_version'),
         'netz_kwh': nb.get('netz_kwh'), 'plan_netz_kwh': nb.get('plan_netz_kwh'), 'grundlast_kwh': nb.get('grundlast_kwh'),
         'geraete_kwh': nb.get('geraete_kwh'), 'sauna_kwh': nb.get('sauna_kwh'), 'plan_haus_kwh': nb.get('plan_haus_kwh'),
         'plan_erwartet_kwh': nb.get('plan_erwartet_kwh'), 'plan_ohne_kwh': po, 'abw_mit_kwh': am, 'abw_ohne_kwh': ao}
    if nb.get('grundlast_kwh') is None:
        ok, gr = 0, 'Grundlast nicht gemessen (%s)' % nb.get('haus_status')
    elif nb.get('plan_haus_kwh') is None:
        ok, gr = 0, 'ohne Plan-Datei'
    elif nb.get('plan_erwartet_kwh') is None:
        ok, gr = 0, 'Plan ohne Erwartung (%s, vor VERTEILER_V26)' % (nb.get('plan_version') or '-')
    else:
        ok, gr = 1, 'OK'
    z.update({'gueltig': ok, 'grund': gr})
    return {k: ('' if v is None else v) for k, v in z.items()}


def param_nacht(nb, jetzt, schreiben, still, dirpfad=None, urlaub=None):
    """Die Nacht der Nachtbilanz -> eine Zeile nacht.csv (je Datum einmal) -> Beobachtung haushalt_abw_kwh: Median der juengsten
    14 gueltigen Naechte von gemessen minus Plan mit Erwartung, daneben ohne. Leser: keiner (Beobachtung)."""
    mr = Messreihe(os.path.join(dirpfad or DIR, 'nacht.csv'), KOPF_NACHT)
    alt, da = mr.alt, mr.da
    neu = []
    if nb.get('von') and 'plan_haus_kwh' in nb:   # die Nachtbilanz lief (sonst nur ihr FEHLER)
        z = nacht_zeile(nb)
        if z['datum'] and z['datum'] not in da:
            neu.append(z)
    zu, n_u = urlaub_aus(alt + neu, urlaub, NACHT['von_h'], 24 - NACHT['von_h'] + NACHT['bis_h'])   # URLAUB_LERN_V1
    rm = ergebnis(zu, NACHT_ABW[0], NACHT_ABW[1], 'abw_mit_kwh')
    ro = ergebnis(zu, NACHT_ABW[0], NACHT_ABW[1], 'abw_ohne_kwh')
    k = lambda x: '-' if x is None else ('%+.1f' % x).replace('.', ',')
    txt = 'Haushalt nachts gemessen minus Plan: %s kWh mit Erwartung, %s ohne (Median, n %d)' % (k(rm['wert']), k(ro['wert']), rm['n'])
    if n_u:
        txt += ' . ohne %d Urlaubsnaechte' % n_u
    rm.update({'neu': len(neu), 'stand': jetzt.isoformat(timespec='seconds'), 'leser': 'keiner (Beobachtung)', 'text': txt,
               'ohne': {'wert': ro['wert'], 'n': ro['n'], 'spanne': ro.get('spanne'), 'status': ro['status']}})
    mr.zeige(neu, still, lambda z: '  nacht %s  Grundlast %5s  Geraete %5s  Sauna %5s  Plan %5s (erwartet %5s, ohne %5s)  mit %6s  ohne %6s  %s' % (
        z['datum'], z['grundlast_kwh'], z['geraete_kwh'], z['sauna_kwh'], z['plan_haus_kwh'], z['plan_erwartet_kwh'],
        z['plan_ohne_kwh'], z['abw_mit_kwh'], z['abw_ohne_kwh'], z['grund']))
    mr.schreibe(neu, schreiben)
    return rm


# ---------------- LERNER_DING_V1 (12.11.2026, Block U7): Lerner je Ding ----------------
# Jeder Lerner gehoert zu den Dingen an seinen Plaetzen (LERNER_PFLICHT). Steht dort kein Ding, sagt sein Block 'AUS: ohne ...', fragt
# nichts und zaehlt im Gesamtstatus wie OK (_gut); die Leser fallen wie bei jedem Status ohne OK auf ihren Rueckfall. Ein Neben-Ding,
# das ein Lerner nur als Stoerung prueft (Holz, Solar, NG-Kreis, Waermepumpe, Hauskreis-Pumpe, Zusatzakku), ist ohne Ding Groesse null:
# seine Reihe ist der Ruhezustand (RUHE, je Platz und Feld des Katalogs), ohne Frage an HA. Ein vorhandenes, aber totes Ding bleibt
# unlesbar (die Fall-Regeln sind unveraendert: eine fehlende Reihe gilt nie als 'aus'). Ein unlesbarer Standort ist nie 'ohne Ding':
# dann rechnet jeder Lerner wie V25. In Referenzstandort sind alle Plaetze besetzt: _OHNE bleibt leer, kein Block sagt AUS.
# Widerlegt: ein Standort, an dem ein Lerner trotz leerem Platz etwas lernen koennte (dann gehoert der Platz nicht in seine Pflicht).
_OHNE = {}   # entity_id einer Rolle an einem leeren Platz -> Funktion(a) -> Reihe (Ruhezustand oder leer); gefuellt von _ohne_setzen()
_FEHLEN = []   # [frozenset der leeren Plaetze] dieses Laufs; leer = noch nicht gefragt
RUHE = {('holzkessel', 'abgas_c'): '0', ('solarthermie', 'pumpe'): '0', ('nebengebaeude', 'pumpe'): 'Aus', ('nebengebaeude', 'vorlauf_soll_c'): '0',
        ('waermepumpe', 'freigabe'): 'off', ('waermepumpe', 'laeuft'): 'off', ('waermepumpe', 'waerme_kwh'): '0', ('waermepumpe', 'strom_kwh'): '0',
        ('haus', 'pumpe'): 'Aus', ('zusatzakku', 'netto_w'): '0'}   # NETTO_V1 (e3012a): Feld der Rolle d2.batterie_w
LERNER_PFLICHT = {'entlade_faktor': ('hausakku',), 'satt': ('waermepumpe', 'puffer'), 'lauf': ('waermepumpe', 'puffer'),
                  'platz_faktor': ('waermepumpe', 'puffer'), 'guetegrad': ('waermepumpe', 'puffer'), 'k_steh_kwh_h_k': ('puffer',),
                  'hk_haus_nacht_kwh_h': ('puffer', 'haus'), 'ng_kreis_kwh_h': ('puffer', 'nebengebaeude'), 'puffer_morgen': ('puffer',),
                  'haus_kw_k': ('puffer', 'haus', 'aussen'), 'raum_tau_h': ('haus', 'puffer', 'aussen')}


def plaetze_fehlen():
    """LERNER_DING_V1: -> frozenset der Plaetze des Katalogs ohne Ding an diesem Standort, einmal je Lauf gefragt. Ein unlesbarer Standort
    (fehlerhafte dinge, Katalog oder Standort fehlt, pruefe() meldet etwas) -> leer: nie 'ohne Ding', jeder Lerner rechnet wie V25."""
    if not _FEHLEN:
        try:
            pl = basis_anlage.katalog().get('plaetze') or {}
            da = {d.get('platz') for d in basis_anlage.dinge()}
            _FEHLEN.append(frozenset() if basis_anlage.pruefe() else frozenset(p for p in pl if p not in da))   # Nachkorrektur Zweitpruefer: ein Standort mit Fehlern (auch eine alte zuordnung mit verschriebenem Schluessel) ist nie 'ohne Ding'
        except Exception:
            _FEHLEN.append(frozenset())
    return _FEHLEN[0]


def _ohne_platz(platz):
    """LERNER_DING_V1: steht an diesem Platz kein Ding? (unlesbarer Standort: nie)"""
    return platz in plaetze_fehlen()


def _ohne_setzen():
    """LERNER_DING_V1: fragt den Standort neu und fuellt _OHNE fuer diesen Lauf -- jede Rolle des Katalogs an einem leeren Platz liest
    ihren Ruhezustand (RUHE) oder eine leere Reihe, ohne HA zu fragen. -> die leeren Plaetze."""
    del _FEHLEN[:]
    _OHNE.clear()
    f = plaetze_fehlen()
    if f:
        for k, e in sorted(basis_anlage.katalog()['eintraege'].items()):
            if e.get('gruppe') == 'rolle' and e.get('platz') in f and not e.get('liste'):
                z = RUHE.get((e['platz'], e.get('feld')))
                _OHNE[_rolle(k)] = (lambda a, z=z: [(fest(a), z)]) if z is not None else (lambda a: [])
    return f


_PUFFER_REF = (SATT['grenzen']['puffer_kwh'], HK['kwh_je_k'])   # PUFFER_LITER_V1: die Werte des Referenz-Puffers (3990 Liter)


def _puffer_setzen():
    """PUFFER_LITER_V1 (V42): Schranken des Satt-Punkts und Waerme je Kelvin im Verhaeltnis des Puffers dieses Standorts zum Referenz-Puffer
    (basis.anlage puffer_faktor, Angabe volumen_l; ohne Angabe genau 1.0 = Werte wie V41). Einmal je Lauf. -> der Faktor."""
    f = basis_anlage.puffer_faktor()
    SATT['grenzen']['puffer_kwh'] = tuple(x * f for x in _PUFFER_REF[0]); HK['kwh_je_k'] = _PUFFER_REF[1] * f
    return f


def _aus(teil):
    """LERNER_DING_V1: None, wenn alle Plaetze aus LERNER_PFLICHT[teil] besetzt sind (oder der Standort unlesbar ist) -- dann rechnet der
    Lerner. Sonst sein Ergebnis 'AUS: ohne <plaetze> ...' in der Form, die lauf() an dieser Stelle erwartet (satt: drei Parameter, keine
    Stopps, leere Reihen; lauf: Status und Text; k_steh_kwh_h_k: K_STEH und Hauskreis)."""
    f = [p for p in LERNER_PFLICHT[teil] if _ohne_platz(p)]
    if not f:
        return None
    s = 'AUS: ohne %s an diesem Standort (Platz leer)' % ', '.join(f)
    b = lambda: {'wert': None, 'n': 0, 'status': s, 'text': s, 'ng': {}}
    if teil == 'satt':
        return {n: b() for n in ('satt_ruecklauf_c', 'satt_unten_c', 'satt_puffer_kwh')}, [], {}
    if teil == 'lauf':
        return s, s
    if teil == 'k_steh_kwh_h_k':
        return b(), b()
    return b()


def _gut(s):
    """LERNER_DING_V1: ein Status, der nichts meldet -- OK, ein Lerner ohne sein Ding ('AUS: ohne ...') oder von Hand angehalten (LERN_AUS_V1). Rein."""
    return str(s).startswith('OK') or str(s).startswith('AUS: ohne ') or str(s) == lernregel.AUS_STATUS


# ---------------- Lauf ----------------
# VORLAGE_ERSATZ_MO_V1 (23.11.2026, EW3 T2 Kern, Buendel e0112f): zwei Referenzstandort-Vorlagen (Katalog-Gruppe ableitung) liest der Kern nur ueber die History (Entladefaktor,
# Nachtbilanz). Fehlt eine an einem Standort, liefert HA eine leere History und die Integrale waren still 0 kWh. Fehlt sie ERKLAERT (dieselbe Regel wie
# der Verteiler, vt_01 vorlage_fehlt: anlage.json ohne_vorlage nennt den Schluessel UND /api/states antwortet HTTP 404), liest der Kern den Rechner aus
# den Rollen (grundlast.py), der dieselbe Groesse bildet -- nur, wenn der Rechner eine Zahl meldet; der Gesamtstatus nennt den Ersatz
# ('... . ohne Vorlage: ...'). Referenzstandort nennt nichts: _VORLAGE_ERSATZ bleibt leer, jede Zeile rechnet wie vorher; eine tote Vorlage bleibt tot.
ERSATZ_VORLAGE = (('haus.ac_bus_w', 'aus.hausverbrauch_bus', 'Hausverbrauch aus dem Rechner'), ('wp.aufnahme_w', 'aus.wp_aufnahme', 'WP-Aufnahme aus dem Rechner'))
_VORLAGE_ERSATZ = {}   # entity_id der fehlenden Vorlage -> (entity_id des Rechners, Text); gefuellt von _vorlage_setzen()


def _http_404(x):   # VORLAGE_ERSATZ_MO_V1: urllib (HA.get) traegt code 404; andere Zugaenge 'HTTP 404' im Text wie vorlage_fehlt
    return getattr(x, 'code', None) == 404 or 'HTTP 404' in str(x)


def _vorlage_setzen(ha):
    """VORLAGE_ERSATZ_MO_V1: fragt den Standort neu und fuellt _VORLAGE_ERSATZ fuer diesen Lauf. Ersetzt wird nur, was anlage.json ohne_vorlage nennt,
    worauf HA mit HTTP 404 antwortet und dessen Rechner eine Zahl meldet. Ein kaputter Eintrag (ohne_vorlage wirft) ersetzt nichts -- pruefe() nennt ihn.
    Wirft nie. -> die Texte (leer in Referenzstandort)."""
    _VORLAGE_ERSATZ.clear()
    try:
        ov = set(basis_anlage.ohne_vorlage())
    except Exception:
        return []
    for k, q, txt in ERSATZ_VORLAGE:
        if k not in ov:
            continue
        e, eq = _rolle(k), _rolle(q)
        try:
            ha.get('/api/states/' + e)
            continue   # die Vorlage ist da: sie wird gelesen, nie ersetzt
        except Exception as x:
            if not _http_404(x):
                continue   # tot, unlesbar: wie vorher
        try:
            if _f(ha.get('/api/states/' + eq).get('state')) is None:
                continue   # Rechner tot (unavailable/unknown): wie vorher -- nie ein toter Wert als 0 mit Etikett
        except Exception:
            continue   # ohne Rechner kein Ersatz: wie vorher
        _VORLAGE_ERSATZ[e] = (eq, txt)
    return [t for _, t in _VORLAGE_ERSATZ.values()]


def js_schreiben(doc):
    with open(JS + '.tmp', 'w') as fh:
        json.dump(doc, fh)
    os.replace(JS + '.tmp', JS)


def param_ladeziel(m, jetzt, schreiben, still, dirpfad=None, heim=None):
    """LADEZIEL_KOSTEN_V1 (24.12.2026, RECHERCHE_2026-12-77): was das taegliche Ladeziel der Autos gekostet hat -> ladeziel.json (basis/ladeziel.py; Leser: motor.py). Nur Anzeige.
    Liest, was Zeugnis und Kosten eben geschrieben haben, dazu fahrten.json des Verteilers; fragt HA nichts."""
    if not LADEZIEL_KOSTEN:
        return {'wert': None, 'n': 0, 'status': 'AUS: LADEZIEL_KOSTEN = False', 'text': 'AUS'}
    from basis import gemeinsam, ladeziel
    d, h = dirpfad or DIR, heim or HOME
    pf = os.path.join(d, os.path.basename(ladeziel.REL))
    try:
        with open((None if heim else os.environ.get('ES_APP_FAHRTEN')) or os.path.join(h, 'verteiler', 'fahrten.json'), encoding='utf-8') as fh:   # in der App hat der Lernkern ein eigenes Heim
            autos = json.load(fh)['autos']
    except (OSError, ValueError, LookupError, TypeError):
        autos = {}
    if not autos or lernregel.lern_aus(AUSNAHME['werte'], 'alles'):
        return {'wert': None, 'n': 0, 'status': 'ZU WENIG: keine Fahrten bekannt', 'text': 'Ladeziel: nichts zu rechnen'}
    try:
        gemeinsam._paket()
    except ImportError:   # kein Fehler dieses Laufs: dass das Rechenpaket fehlt, sagt der Systemcheck
        return {'wert': None, 'n': 0, 'status': 'AUS: ohne Rechenpaket', 'text': 'Ladeziel: ohne Rechenpaket nicht gerechnet'}
    T, K = zeugnis.ordnen(zeugnis.roh_lesen(os.path.join(d, os.path.basename(zeugnis.ROH_REL)))), nutzen.ordnen(nutzen.roh_lesen(os.path.join(d, 'kosten.csv')))
    neu = ladeziel.nacht(ladeziel.lesen(pf), T, K, autos, ladeziel.hausakku(nutzen.angaben(basis_anlage.kennwert, h)), fest(jetzt).date(), gemeinsam.loese, time.monotonic() + 15.0)
    if schreiben:
        with open(pf + '.tmp', 'w', encoding='utf-8') as fh:
            json.dump(neu, fh, ensure_ascii=True, sort_keys=True); fh.write('\n')
        os.replace(pf + '.tmp', pf)
    return {'wert': None, 'n': len(neu['letzte']), 'status': neu['status'], 'text': 'Ladeziel: %s' % ('; '.join('%.0f %% kosteten in %d Tagen %.2f EUR' % (x['ziel'], x['tage'], x['eur']) for x in neu['letzte'].values()) or neu['status'])}


def zeugnis_kosten(m, jetzt, schreiben, still):
    """V44 ZEUGNIS_V1 (Leser: lernkarte.py, heizlerner.py ueber basis/zeugnis.py) und KOSTEN_V1 (Leser: motor.py ueber basis/nutzen.py) -> (zeugnis, kosten). Nur Anzeige: laufen
    zuletzt, wenn die Lernwerte schon geschrieben sind. Beide lesen dieselben Zaehler, geholt wird einmal, mit gemeinsamer Frist. Wirft nie."""
    m.zg_verlauf, m.zg_frist, m.ha.zeit_s = {}, time.monotonic() + ZG['zeit_s'], KO['dazu_s']
    out = []
    for f, text in ((param_zeugnis, 'Plan gegen Zaehler nicht gemessen'), (param_kosten, 'Stromkosten nicht gemessen')):
        try:
            out.append(f(m, jetzt, schreiben, still))
        except Exception as e:   # noqa: BLE001
            out.append({'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0, 'text': text})
    m.zg_verlauf, m.ha.zeit_s = {}, HA.zeit_s   # Platz frei
    return tuple(out)


def lauf(schreiben, still):
    ha = HA(); m = Mess(ha); jetzt = fest(dt.datetime.now(TZ))   # M12_NACHT_V1
    ausnahmen_setzen()   # LERN_AUSNAHME_V1
    _ohne_setzen()   # LERNER_DING_V1: die leeren Plaetze dieses Standorts, einmal je Lauf
    _puffer_setzen()   # PUFFER_LITER_V1: Groessen nach dem Puffer dieses Standorts, einmal je Lauf
    _ov = _vorlage_setzen(ha)   # VORLAGE_ERSATZ_MO_V1 (e0112f): erklaert fehlende Vorlagen dieses Standorts, einmal je Lauf (Referenzstandort: leer)
    try:   # MODELL_V28 EF_FANG_V1 (Nacht 10 N4, Fund Nacht 8 Nr. 13): ein Fehler beim Entladefaktor kostet seinen Block (FEHLER im Gesamtstatus), nie den ganzen Lauf
        kap = None if _ohne_platz('hausakku') else basis_anlage.akku_kap(lambda e: _f(ha.get('/api/states/' + e)['state']))   # LERNER_DING_V1: ohne Hausakku keine Kapazitaet (V25 brach hier ab); REGLER_ANGABE_V1: Angabe des Standorts > Regler
        ef = _aus('entlade_faktor') or param_ef(m, jetzt, kap, schreiben, still)
    except Exception as e:
        kap = None
        ef = {'wert': None, 'n': 0, 'status': 'FEHLER: %s' % str(e)[:120], 'text': 'Entladefaktor nicht gerechnet'}
    try:
        nb = nachtbilanz(m, jetzt)
    except Exception as e:
        nb = {'status': 'FEHLER: %s' % str(e)[:120], 'text': 'Nachtbilanz nicht gerechnet'}
    try:   # V24 URLAUB_LERN_V1 -- Leser: die Zeilen darunter und zeitreihe.py lastprofil()
        ur_ = param_urlaub(jetzt, schreiben, still)
    except Exception as e:
        ur_ = {'fenster': [], 'n': 0, 'neu': 0, 'status': 'FEHLER: %s' % str(e)[:120], 'text': 'Urlaub nicht gelesen'}
    uf = ur_.get('fenster') or []
    R = None; stopps = []
    try:   # V2 LAUF_LERNER_V1
        sp, stopps, R = _aus('satt') or param_satt(m, jetzt, schreiben, still)
        e_ = nacht_ende(jetzt); lb_s, lb_t = _aus('lauf') or laufbilanz(stopps, e_ - dt.timedelta(days=1), e_)
    except Exception as e:
        sp = {n: {'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0}
              for n in ('satt_ruecklauf_c', 'satt_unten_c', 'satt_puffer_kwh')}
        lb_s, lb_t = 'FEHLER: %s' % str(e)[:120], 'Laufbilanz nicht gerechnet'
    lb = {'status': lb_s, 'text': lb_t}
    try:   # V11 PLATZ_REST_V1 -- Leser Verteiler V44 (V3 PLATZ_EICHUNG_V1 am Dreiklang ist eingefroren, platz.csv bleibt Zeuge)
        if R is None:
            raise RuntimeError('Satt-Teil nicht gerechnet')
        pz = _aus('platz_faktor') or param_platz_rest(jetzt, R, stopps, schreiben, still)
    except Exception as e:
        pz = {'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0, 'text': 'Platz-Eichung nicht gerechnet'}
    try:   # V4 HEIZKREIS_V1 -- Leser seit 28.09. LAEUFE_V7 (nur mit beiden Werten)
        hv, hh = _aus('k_steh_kwh_h_k') or param_hk(m, jetzt, R or {}, schreiben, still, urlaub=uf)
        hh = _aus('hk_haus_nacht_kwh_h') or hh   # LERNER_DING_V1: K_STEH ohne Haus, der Hauskreis nicht
    except Exception as e:
        hv = {'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0, 'text': 'Heizkreis-Waerme nicht gerechnet'}
        hh = dict(hv)
    ok_w = lambda r_: r_.get('wert') if str(r_.get('status')).startswith('OK') else None
    try:   # V9 GUETEGRAD_V1 -- Beobachtung, noch ohne Leser
        gu = _aus('guetegrad') or param_guete_isg(m, jetzt, schreiben, still, R=R)   # V18 GUETE_ISG_V1
    except Exception as e:
        gu = {'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0, 'text': 'Guetegrad nicht gerechnet'}
    try:   # V9 NG_KREIS_V1 -- Beobachtung, noch ohne Leser
        ngk = _aus('ng_kreis_kwh_h') or param_ng(m, jetzt, R or {}, schreiben, still, ok_w(hv), ok_w(hh))
    except Exception as e:
        ngk = {'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0, 'text': 'NG-Kreis nicht gerechnet'}
    try:   # V19 PUFFER_MORGEN_V1 -- Leser Gesamtstatus und Hinweis
        pmo = (_aus('puffer_morgen') or param_puffer_morgen(m, jetzt, schreiben, still))   # SCHALTER_FEST_V35: PUFFER_MORGEN fest
    except Exception as e:
        pmo = {'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0, 'ng': {}, 'text': 'Puffer-Nacht nicht gerechnet'}
    try:   # V21 HAUS_TAG_V1 -- Leser Waermeplan (HAUS_KERN_V1) ab OK
        hkw = _aus('haus_kw_k') or param_haus_tag(m, jetzt, schreiben, still, urlaub=uf)
    except Exception as e:
        hkw = {'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0, 'text': 'Hauskreis kW/K nicht gerechnet'}
    try:   # V43 HEIZ_ROH_V1 -- Leser: waermefelder.py, lernkarte.py ueber basis/heizlerner.py
        hbr = param_heizbedarf(m, jetzt, schreiben, still)
    except Exception as e:
        hbr = {'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0, 'text': 'Heizbedarf nicht gemessen'}
    try:   # V47 WP_GEGENPROBE_V1 -- Leser: basis/lernkarte.py, nie der Plan
        wst = param_wp_strom(m, jetzt, schreiben, still)
    except Exception as e:
        wst = {'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0, 'text': 'Strom der Waermepumpe nicht gemessen'}
    try:   # V23 RAUM_TAU_V1 -- Leser Verteiler (lese_raum_tau) ab OK
        rtau = (_aus('raum_tau_h') or param_raum_tau(m, jetzt, schreiben, still)) if RAUM_TAU else {'wert': None, 'status': 'AUS: RAUM_TAU = False', 'n': 0, 'text': 'AUS'}
    except Exception as e:
        rtau = {'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0, 'text': 'Haus-Zeitkonstante nicht gerechnet'}
    try:   # V8 PROFILE_V1 -- vorher profil_lerner.py; Leser: der Verteiler und die Haushalt-Zeile darunter
        pf = param_profile(schreiben, still)
    except Exception as e:
        pf = {'status': 'FEHLER: %s' % str(e)[:120], 'text': 'Profile nicht gelernt, die alte Datei bleibt', 'n': 0}
    try:   # V6 HAUSHALT_V1 -- Leser: der Verteiler (V26)
        hs = param_haushalt(m, jetzt, schreiben, still, urlaub=uf)
    except Exception as e:
        hs = {'status': 'FEHLER: %s' % str(e)[:120], 'geraete': {}, 'text': 'Haushalt nicht gerechnet'}
    try:   # V14 LERN_BUCHUNG_V1 -- Leser: Nachlauf (unten), zeitreihe.py lastprofil()
        bu = param_buchung(m, jetzt, schreiben, still)
    except Exception as e:
        bu = {'fenster': None, 'n': 0, 'neu': 0, 'status': 'FEHLER: %s' % str(e)[:120], 'text': 'Buchungen nicht gelesen'}
    try:   # V13 LAST_NACHLAUF_V1 -- Leser: der Verteiler (LAST_LIVE_V1)
        nl = param_nachlauf(schreiben, still, fenster=(bu.get('fenster') or []) + uf + ausnahme_fenster())   # V24: Urlaub wie eine Anmeldung; LERN_AUSNAHME_V1
        if uf:
            nl['text'] = nl['text'].replace('angemeldeter Last', 'angemeldeter Last und Urlaub')
    except Exception as e:
        nl = {'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0, 'episoden': 0, 'text': 'Nachlauf nicht gerechnet'}
    try:   # V7 NACHT_HAUSHALT_V1 -- Beobachtung, noch ohne Leser
        nh = param_nacht(nb, jetzt, schreiben, still, urlaub=uf)
    except Exception as e:
        nh = {'wert': None, 'status': 'FEHLER: %s' % str(e)[:120], 'n': 0, 'text': 'Nacht-Haushalt nicht gerechnet'}
    teile = [('entlade_faktor', ef['status'])] + [(n, sp[n]['status']) for n in sorted(sp)] + [('nacht', nb['status']), ('lauf', lb_s)]
    if str(hs['status']).startswith('FEHLER'):   # V6: wie platz -- nur ein Rechenfehler zaehlt
        teile.append(('haushalt', hs['status']))
    if str(pf['status']).startswith('FEHLER'):   # V8: wie platz -- nur ein Fehler zaehlt
        teile.append(('profile', pf['status']))
    if str(nh['status']).startswith('FEHLER'):   # V7: wie platz -- nur ein Rechenfehler zaehlt
        teile.append(('haushalt_abw_kwh', nh['status']))
    if str(nl['status']).startswith('FEHLER'):   # V13: ZU WENIG ist kein Befund, der Verteiler rechnet dann mit dem Rueckfall
        teile.append(('last_nachlauf', nl['status']))
    if str(bu['status']).startswith('FEHLER'):   # V14: nur eine unlesbare Datei zaehlt
        teile.append(('buchung', bu['status']))
    if str(ur_['status']).startswith('FEHLER'):   # V24: nur eine unlesbare Datei zaehlt
        teile.append(('urlaub', ur_['status']))
    if str(pz['status']).startswith('FEHLER'):   # V3: ZU WENIG ist kein Befund, nur ein Rechenfehler zaehlt
        teile.append(('platz_faktor', pz['status']))
    for n_, r_ in (('k_steh_kwh_h_k', hv), ('hk_haus_nacht_kwh_h', hh), ('guetegrad', gu), ('ng_kreis_kwh_h', ngk), ('haus_kw_k', hkw), ('raum_tau_h', rtau), ('heizbedarf', hbr), ('wp_strom', wst)):   # V4/V5/V9, sein Fehler steht in seinem Status und auf der Seite/V20: nur ein Rechenfehler zaehlt
        if str(r_['status']).startswith('FEHLER'):
            teile.append((n_, r_['status']))
    teile.append(('puffer_morgen', pmo['status']))   # V19: PRUEFEN und FEHLER zaehlen
    gesamt = gesamt_status(teile)
    if _ov:   # VORLAGE_ERSATZ_MO_V1: jeder Ersatz steht im Status, nie still (wie der Verteiler 'OK . ohne Vorlage: ...')
        gesamt = '%s . ohne Vorlage: %s' % (gesamt, ', '.join(_ov))
    par = {'entlade_faktor': ef}; par.update(sp); par['platz_faktor'] = pz; par['k_steh_kwh_h_k'] = hv; par['hk_haus_nacht_kwh_h'] = hh; par['haushalt'] = hs; par['profile'] = pf; par['haushalt_abw_kwh'] = nh; par['guetegrad'] = gu; par['ng_kreis_kwh_h'] = ngk; par['puffer_morgen'] = pmo; par['haus_kw_k'] = hkw; par['raum_tau_h'] = rtau; par['last_nachlauf'] = nl; par['buchung'] = {k: bu.get(k) for k in ('n', 'neu', 'status', 'text')}; par['urlaub'] = {k: ur_.get(k) for k in ('n', 'neu', 'status', 'text')}
    if not hbr['status'].startswith('AUS'):   # HEIZ_ROH_V1: am Referenzstandort bleibt parameter.json wie V42
        par['heizbedarf'] = hbr
    if not wst['status'].startswith('AUS'):   # WP_GEGENPROBE_V1: ebenso
        par['wp_strom'] = wst
    lernen_anhalten(par)
    doc = {'version': VERSION, 'stand': jetzt.isoformat(timespec='seconds'), 'status': gesamt,
           'parameter': par, 'nachtbilanz': nb, 'laufbilanz': lb, 'ausnahmen_ns': AUSNAHME['ns']}   # LERN_AUSNAHME_V1
    if _ov:   # VORLAGE_ERSATZ_MO_V1
        doc['ohne_vorlage'] = {e_: q_ for e_, (q_, _t) in _VORLAGE_ERSATZ.items()}
    if not still:
        print('%s . %s . %s' % (VERSION, doc['stand'], gesamt))
        print('  entlade_faktor: %s . %s' % (ef['status'], ef['text']))
        for n in sorted(sp):
            print('  %-17s %s . Wert %s (n %s, Spanne %s)' % (n + ':', sp[n]['status'], sp[n].get('wert'), sp[n].get('n'), sp[n].get('spanne')))
        print('  nachtbilanz:    %s . %s' % (nb['status'], nb['text']))
        if HINWEIS_KLARTEXT:   # V16
            print('  hinweis:        %s' % (kern_hinweis(teile, nb).encode('ascii', 'replace').decode() or '-'))
        print('  laufbilanz:     %s . %s' % (lb_s, lb_t))
        print('  platz_faktor:   %s . %s' % (pz['status'], pz.get('text')))
        print('  heizkreis:      %s / K_STEH %s . %s' % (hh['status'], hv['status'], hh.get('text')))
        print('  profile:        %s . %s' % (pf['status'], pf.get('text')))
        print('  haushalt:       %s . %s' % (hs['status'], hs.get('text')))
        print('  nacht-haushalt: %s . %s' % (nh['status'], nh.get('text')))
        print('  guetegrad:      %s . %s' % (gu['status'], gu.get('text')))
        print('  ng-kreis:       %s . %s' % (ngk['status'], ngk.get('text')))
        print('  puffer-nacht:   %s . %s' % (pmo['status'], pmo.get('text')))
        print('  haus-kw/k:      %s . %s' % (hkw['status'], hkw.get('text')))
        print('  heizbedarf:     %s . %s' % (hbr['status'], hbr.get('text')))
        print('  wp-strom:       %s . %s' % (wst['status'], wst.get('text')))
        print('  raum-tau:       %s . %s' % (rtau['status'], rtau.get('text')))
        print('  nachlauf:       %s . %s' % (nl['status'], nl.get('text')))
        print('  urlaub:         %s . %s' % (ur_['status'], ur_.get('text')))
    if schreiben:
        sw = lambda n: sp[n].get('wert') if str(sp[n]['status']).startswith('OK') else None
        os.makedirs(DIR, exist_ok=True); js_schreiben(doc)
        try:
            sensor_melden(ha, '/api/states/' + _rolle('aus.modell'), {'state': gesamt[:250], 'attributes': {
                'friendly_name': 'Modell (Messen und Lernen)', 'icon': 'mdi:chart-bell-curve', 'version': VERSION, 'stand': doc['stand'],
                'entlade_faktor': ef.get('wert'), 'entlade_status': ef['status'], 'entlade_n': ef['n'], 'entlade_spanne': ef.get('spanne'),
                'kap_kwh': kap, 'kap_wirksam_kwh': round(kap * ef['wert'], 2) if ef.get('wert') and kap else None,
                'nacht': {k: v for k, v in nb.items() if k != 'text'}, 'nacht_text': nb.get('text'), 'nacht_status': nb.get('status'),
                **({'heizbedarf_status': hbr['status'], 'heizbedarf_text': str(hbr.get('text'))[:250]} if not hbr['status'].startswith('AUS') else {}),   # HEIZ_ROH_V1
                **({'hinweis': kern_hinweis(teile, nb)} if HINWEIS_KLARTEXT else {}),   # V16 HINWEIS_KLARTEXT_V1: der Satz fuer den Waechter
                'satt_ruecklauf_c': sw('satt_ruecklauf_c'), 'satt_unten_c': sw('satt_unten_c'), 'satt_puffer_kwh': sw('satt_puffer_kwh'),
                'satt_n': sp['satt_ruecklauf_c'].get('n'), 'satt_status': sp['satt_ruecklauf_c']['status'],
                'lauf_text': lb_t, 'lauf_status': lb_s,
                'platz_faktor': pz.get('wert'), 'platz_n': pz.get('n'), 'platz_status': pz['status'], 'platz_text': pz.get('text'),
                'hk_haus_nacht_kwh_h': hh.get('wert'), 'hk_n': hh.get('n'), 'hk_status': hh['status'], 'hk_text': hh.get('text'),
                'k_steh_kwh_h_k': hv.get('wert'), 'k_steh_n': hv.get('n'), 'k_steh_status': hv['status'],
                'profile_status': pf['status'], 'profile_text': str(pf.get('text'))[:250],
                'haushalt_status': hs['status'], 'haushalt_text': str(hs.get('text'))[:250],
                'haushalt_abw_kwh': nh.get('wert'), 'haushalt_abw_ohne_kwh': (nh.get('ohne') or {}).get('wert'), 'haushalt_abw_n': nh.get('n'),
                'haushalt_abw_status': nh['status'], 'haushalt_abw_text': str(nh.get('text'))[:250],
                'guetegrad': gu.get('wert'), 'guetegrad_n': gu.get('n'), 'guetegrad_status': gu['status'], 'guetegrad_text': str(gu.get('text'))[:250],
                'ng_kreis_kwh_h': ngk.get('wert'), 'ng_n': ngk.get('n'), 'ng_status': ngk['status'], 'ng_text': str(ngk.get('text'))[:250],
                'puffer_morgen_status': pmo['status'], 'puffer_morgen_text': str(pmo.get('text'))[:250],   # V19
                'puffer_morgen_kwh': pmo.get('wert'), 'puffer_morgen_n': pmo.get('n'), 'puffer_morgen_ng_kwh': (pmo.get('ng') or {}).get('wert'),
                'nachlauf_status': nl['status'], 'nachlauf_text': str(nl.get('text'))[:250],
                'haus_kw_k': hkw.get('wert'), 'haus_kw_k_n': hkw.get('n'), 'haus_kw_k_status': hkw['status'], 'haus_kw_k_text': str(hkw.get('text'))[:250],
                'raum_tau_h': rtau.get('wert'), 'raum_tau_n': rtau.get('n'), 'raum_tau_status': rtau['status'], 'raum_tau_text': str(rtau.get('text'))[:250]}})   # V20
        except Exception as e:
            print('HINWEIS: sensor.modell nicht gesetzt: %s' % e, file=sys.stderr)
            if meldet():   # MELDEN_APP_V1: meldet die App, ist ein gescheiterter POST rc 1 (main) -- nie still
                MELDEN_FEHL.append(str(e)[:200])   # MELDEN_APP_V1
    zgn, kos = zeugnis_kosten(m, jetzt, schreiben, still)   # zuletzt: haengt HA hier, sind die Lernwerte des Tages schon geschrieben
    par['zeugnis'] = zgn
    par['kosten'] = kos
    try:
        lzk = param_ladeziel(m, jetzt, schreiben, still)
    except Exception as e:   # noqa: BLE001 -- nur Anzeige
        lzk = {'wert': None, 'n': 0, 'status': 'FEHLER: %s' % type(e).__name__, 'text': 'Ladeziel nicht gerechnet'}   # nie der Text: er koennte eine Fahrzeit nennen
    par['ladeziel'] = lzk
    if not still:
        print('  zeugnis:        %s . %s' % (zgn['status'], zgn.get('text')))
        print('  kosten:         %s . %s' % (kos['status'], kos.get('text')))
        print('  ladeziel:       %s . %s' % (lzk['status'], lzk.get('text')))
    if schreiben:
        js_schreiben(doc)
    return doc


def _startwerte_test():
    """STARTWERTE_STANDORT_V1: erfundene Startwerte und Saaten fuer den Selbsttest (nie die des Standorts)."""
    sw = {'geschirrspuler': {'sommer': {'alle_tage': 1.5, 'stunden': (18, 21)}, 'winter': {'alle_tage': 1.5, 'stunden': (18, 21)}},
          'waschmaschine': {'sommer': {'alle_tage': 6.0, 'tag': 4, 'stunden': (9, 13)}, 'winter': {'alle_tage': 6.0, 'tag': 4, 'stunden': (9, 13)}},
          'waschtrockner': {'sommer': {'alle_tage': 4.0, 'tag': 4, 'stunden': (9, 15)}, 'winter': {'alle_tage': 4.0, 'tag': 4, 'stunden': (9, 15), 'kwh': 2.5}},
          'trockner': {'sommer': {'alle_tage': 12.0, 'stunden': (13, 20)}, 'winter': {'alle_tage': 4.0, 'stunden': (11, 20)}},
          'sauna': {'sommer': {'alle_tage': 9.0, 'stunden': (18, 22)}, 'winter': {'alle_tage': 9.0, 'stunden': (18, 22)}}}
    ss = [('2026-08-06', '2026-08-06T19:30+02:00', '2026-08-06T21:45+02:00', 5.0, 3, 4.0),
          ('2026-08-20', '2026-08-20T19:15+02:00', '2026-08-20T21:30+02:00', 4.9, 4, 4.4),
          ('2026-09-03', '2026-09-03T19:00+02:00', '2026-09-03T21:45+02:00', 5.3, 5, 5.1)]
    us = [{'bis': '2026-10-24T12:00:00+01:00', 'an': '2026-10-17T04:00:00+02:00', 'ende': '2026-10-24T12:00:00+01:00',
           'quelle': 'Saat (Test)', 'stand': '2026-10-21T09:36:00+01:00'}]
    return sw, ss, us


def selftest():
    """STARTWERTE_STANDORT_V1: der Selbsttest rechnet mit erfundenen Startwerten (_startwerte_test), danach wieder die des Standorts."""
    global STARTWERTE, SAUNA_SAAT, URLAUB_SAAT, STARTWERTE_HINWEIS
    alt_ = (STARTWERTE, SAUNA_SAAT, URLAUB_SAAT, STARTWERTE_HINWEIS)
    STARTWERTE, SAUNA_SAAT, URLAUB_SAAT = _startwerte_test(); STARTWERTE_HINWEIS = None
    try:
        return _selftest_kern()
    finally:
        STARTWERTE, SAUNA_SAAT, URLAUB_SAAT, STARTWERTE_HINWEIS = alt_


def _selftest_kern():
    global STARTWERTE, SAUNA_SAAT, URLAUB_SAAT, STARTWERTE_HINWEIS   # STARTWERTE_STANDORT_V1: der Fall ohne Datei setzt sie kurz
    import tempfile
    ok = fehl = 0
    def check(n, c, i=''):
        nonlocal ok, fehl
        if c: ok += 1; print('  ok   ', n, i)
        else: fehl += 1; print('  FEHL ', n, i)
    q, f, g, gr = bewerte_ef(71.0, 59.8, 2.10, 0.06, 0.03, 19.6)
    check('ef: 11.09. -> 0,18 kWh/Pkt, Faktor 0,916, gueltig', g == 1 and abs(q - 0.1795) < 1e-3 and abs(f - q * 100 / 19.6) < 1e-9, '%.4f %.4f' % (q, f))
    check('ef: Netz 1,26 kWh -> ungueltig', bewerte_ef(17.6, 3.6, 2.5, 1.26, 0.47, 19.6)[2] == 0)
    check('ef: Ende unter 7 % -> ungueltig', bewerte_ef(20.0, 6.5, 2.5, 0.0, 0.0, 19.6)[2] == 0)
    check('ef: Hub 1,5 Punkte -> ungueltig', bewerte_ef(50.0, 48.5, 0.3, 0.0, 0.0, 19.6)[2] == 0)
    g46 = bewerte_ef(70.0, 60.0, 0.02, 0.0, 0.0, 10.0); check('ef: AKKU_GEGENPROBE_V1 -- der Ladestand faellt, am Haus kommt nichts an: kein Fall, der Grund fragt nach dem Entladen', g46[2] == 0 and 'Entladen' in g46[3], str(g46))
    check('ef: AKKU_GEGENPROBE_V1 -- 100 statt 10 kWh eingetragen ist kein stummer Akku', bewerte_ef(70.0, 48.0, 2.0, 0.0, 0.0, 100.0)[2] == 1)
    x46 = [bewerte_ef(70.0, 60.0, 0.9, 0.0, 0.0, 10.0, ex=e_)[2] for e_ in (0.0, 0.2, 0.3)]; check('ef: AKKU_GEGENPROBE_V1 -- gibt der Akku nachts auch ins Netz, ist es kein Fall; der Regler um null stoert nicht', x46 == [1, 1, 0], str(x46))
    check('ef: AKKU_GEGENPROBE_V1 -- ein Akku mit der halben Groesse bleibt ein Fall', bewerte_ef(70.0, 60.0, 0.46, 0.0, 0.0, 10.0)[2:] == (1, 'OK') and bewerte_ef(70.0, 60.0, 0.11, 0.0, 0.0, 10.0)[2] == 1)
    def ef46(kap_, wahr_, misst_=True, alt_=(), ex_=0.0, tot_=()):   # Nacht mit 0,45 kW Haushalt, Anzeige in ganzen Prozent, 92 % kommen heraus; der Lerner wie im Lauf
        class M46:
            def wert_bei(self, e, t):
                return round(70.0 - 0.45 * (((t.hour - 23) % 24) + t.minute / 60.0) / (wahr_ * 0.92) * 100.0)
            def blind_h(self, e, a, b):
                return dict(tot_).get(e, 0.0)
            def kwh(self, e, a, b, vz=1):
                return ex_ if (e, vz) == (E_NETZ, -1) else 0.45 * (b - a).total_seconds() / 3600.0 if e == E_HAUS and misst_ else 0.0
        global DIR
        dir_, alt_csv_ = DIR, PARAMETER['entlade_faktor']['alt_csv']; DIR = tempfile.mkdtemp(prefix='ef46_'); PARAMETER['entlade_faktor']['alt_csv'] = os.path.join(DIR, 'nie.csv')
        try:
            if alt_: Messreihe(os.path.join(DIR, 'entlade_faktor.csv'), KOPF_EF).schreibe(list(alt_), True)
            return param_ef(M46(), dt.datetime(2026, 12, 20, 10, 0, tzinfo=TZ), kap_, False, True)
        finally:
            shutil.rmtree(DIR, ignore_errors=True); DIR = dir_; PARAMETER['entlade_faktor']['alt_csv'] = alt_csv_
    w46 = [ef46(10.0, x_) for x_ in (10.0, 5.0, 15.0)]
    check('ef: AKKU_GEGENPROBE_V1 -- Angabe passt / zu gross / zu klein, mit der gemessenen Groesse; der Wert im Plan bleibt in den Schranken', [(r_['angabe'], r_['wert']) for r_ in w46]
          == [('passt', w46[0]['median']), ('zu_gross', 0.7), ('zu_klein', 1.0)] and abs(w46[0]['akku_kwh'] - 9.2) <= 0.3 and abs(w46[1]['akku_kwh'] - 4.6) <= 0.2 and abs(w46[2]['akku_kwh'] - 13.8) <= 0.6, str(w46))
    s46 = ef46(10.0, 10.0, False); check('ef: AKKU_GEGENPROBE_V1 -- niemand misst das Entladen: nichts gelernt, kein Urteil ueber die Angabe', s46['wert'] is None and s46['status'].startswith('ZU WENIG: 0') and 'angabe' not in s46, str(s46))
    check('ef: AKKU_GEGENPROBE_V1 -- nachts ins Netz: der Lerner nimmt die Nacht nicht', ef46(10.0, 10.0, ex_=1.0)['n'] == 0)
    b46 = [ef46(10.0, 10.0, tot_=[(e_, h_)])['n'] for e_, h_ in ((E_NETZ, 0.4), (E_NETZ, 0.6), (E_HAUS, 0.6))]; check('ef: AKKU_GEGENPROBE_V1 -- Netz oder Hausverbrauch nachts laenger ohne Zahl: kein Fall', b46 == [14, 0, 0], str(b46))
    class H46:   # 23:00 bis 5:00, von 1:00 bis 2:30 ohne Zahl
        def get(self, p):
            return [[{'last_changed': '2026-12-10T%s:00+01:00' % h_, 'state': v_} for h_, v_ in (('20:00', '5'), ('23:30', '6'))] + [{'last_changed': '2026-12-11T%s:00+01:00' % h_, 'state': v_} for h_, v_ in (('01:00', 'unavailable'), ('02:30', '7'))]]
    b46 = [Mess(x_).blind_h('sensor.x46', dt.datetime(2026, 12, 10, 23, tzinfo=TZ), dt.datetime(2026, 12, 11, 5, tzinfo=TZ)) for x_ in (H46(), type('L46', (), {'get': lambda self, p: []})())]; check('ef: AKKU_GEGENPROBE_V1 -- Stunden ohne Zahl', b46 == [1.5, 6.0], str(b46))
    z46 = lambda h_, e_, tag_=1, kap_=10.0, **x_: dict({'datum': '2026-11-%02d' % tag_, 'soc_start': 70, 'soc_ende': 70 - h_, 'haus_kwh': e_, 'netz_kwh': 0.0, 'delta_kwh': 0.0, 'kap_kwh': kap_}, **dict(
        zip(('kwh_je_pkt', 'faktor', 'gueltig', 'grund'), bewerte_ef(70.0, 70.0 - h_, e_, 0.0, 0.0, kap_)), **x_))
    n46 = lambda *N_, kap_=10.0: [z46(h_, e_, i_ + 1, kap_, **(x_[0] if x_ else {})) for i_, (h_, e_, *x_) in enumerate(N_)]
    k46 = [ergebnis(ef_angabe(n46(*[(20, 0.92)] * 14), k_), 0.7, 1.0)['wert'] for k_ in (10.0, 5.0)]; check('ef: AKKU_GEGENPROBE_V1 -- Angabe von 10 auf 5 kWh berichtigt: die alten Faelle gelten umgerechnet, sofort 0,92', k46 == [0.7, 0.92] and ef46(5.0, 5.0, False, n46(*[(20, 0.92)] * 14))['wert'] == 0.92, str(k46))
    k46 = [ergebnis(ef_angabe(n46(*[(20, 1.86)] * 14), k_), 0.7, 1.0)['wert'] for k_ in (10.0, 20.0, 12.8, 10.1, 7.0)]; check('ef: AKKU_GEGENPROBE_V1 -- Akku erweitert oder getauscht: der Faktor von damals bleibt', k46 == [0.93] * 5, str(k46))
    k46 = ergebnis(ef_angabe([dict(z_, gueltig='1') for z_ in n46(*[(20, 0.01)] * 14)], 10.0), 0.7, 1.0); check('ef: AKKU_GEGENPROBE_V1 -- frueher gespeicherte Naechte ohne Messung zaehlen nicht mehr', (k46['n'], k46['wert']) == (0, None), str(k46))
    check('ef: AKKU_GEGENPROBE_V1 -- gleiche Angabe (auch 1 % daneben) oder Zeile ohne Rohwert: unveraendert', all(ef_angabe(n46((20, 0.92)), k_) == n46((20, 0.92)) for k_ in (10.0, 10.1, None)) and ef_angabe([{'faktor': 0.8}], 5.0) == [{'faktor': 0.8}])
    T46 = dt.date(2026, 11, 30); m46 = lambda *N_, kap_=10.0, heute_=10.0, am_=T46: ef_messung(n46(*N_, kap_=kap_), heute_, am_).get('angabe')
    G46 = (20, 1.84)   # eine gute Nacht: 9,2 von 10 kWh
    def e46(text, *P_):
        check('ef: AKKU_GEGENPROBE_V1 -- ' + text, all(a_ == b_ for a_, b_ in P_), str(P_))
    e46('fuenf Naechte und zusammen 100 Punkte, sonst kein Urteil', (m46(*[G46] * 5), 'passt'), (m46(*[(35, 1.6)] * 5), 'zu_gross'), (m46(*[(26, 2.4)] * 4), None), (m46(*[(19, 1.75)] * 5), None), (m46(*[(26, 2.4)] * 4 + [(26, 2.6, {'netz_kwh': 0.2, 'gueltig': 0, 'grund': 'Netz'})]), None))
    e46('die Anzeige springt in grossen Schritten: die Naechte zusammen stimmen, auch die ohne Sprung', (m46(*[(10, 0.5), (0, 0.5)] * 14), 'passt'))
    e46('der Ladestand steht, das Haus verbraucht: die Nacht zaehlt nicht', (m46(*[G46] * 11 + [(0, 1.84)] * 4), 'passt'), (m46(*[(8, 0.75)] * 20 + [(0, 0.75)] * 8), 'passt'))
    e46('eine kaputte Nacht macht kein Urteil', (m46((20, 184.0), *[G46] * 9), 'passt'), (m46(*[G46] * 9 + [(20, 184.0)]), 'passt'), (m46(*[(14, 1.29)] * 5 + [(62, 0.63)]), 'passt'), (m46(*[G46] * 6 + [(20, 0.0)] * 6), 'passt'))
    e46('nur Naechte mit der heutigen Angabe', (ef_messung(n46(*[G46] * 14) + n46(*[G46] * 4, kap_=20.0), 20.0, T46), {}), (m46(*[G46] * 6, kap_=10.1), 'passt'), (m46(*[G46] * 6, heute_=None), None))
    t46 = lambda *N_: [dict(z46(h_, e_), datum=(T46 - dt.timedelta(days=t_)).isoformat()) for t_, h_, e_ in N_]
    e46('die juengsten dreissig: ein nachlassender Akku faellt auf', (ef_messung(t46(*[(t_, 20, 1.84) for t_ in range(31, 45)] + [(t_, 35, 1.6) for t_ in range(1, 31)]), 10.0, T46).get('angabe'), 'zu_gross'))
    e46('nach 45 Tagen verfaellt die Nacht', *[(ef_messung(t46(*[(t_ + d_, 35, 1.6) for t_ in range(5)]), 10.0, T46).get('angabe'), x_) for d_, x_ in ((41, 'zu_gross'), (42, None))])
    e46('mit Zusatzakku kein Urteil, bei kleiner Last kein zu gross', (m46(*[(20, 1.84, {'delta_kwh': 0.17})] * 9), None), (m46(*[(30, 1.4)] * 9), None), (m46(*[(5, 0.9)] * 25), 'zu_klein'))
    ausnahmen_46 = AUSNAHME['tage']; AUSNAHME['tage'] = {'2026-11-%02d' % i_ for i_ in range(1, 7)}
    try:
        e46('ein ausgenommener Tag zaehlt auch hier nicht', (m46(*[G46] * 10), None))
    finally:
        AUSNAHME['tage'] = ausnahmen_46
    check('ef: SoC fehlt / Kapazitaet fehlt -> ungueltig', bewerte_ef(None, 40, 2, 0, 0, 19.6)[2] == 0 and bewerte_ef(50, 40, 2, 0, 0, None)[2] == 0)
    z = [{'datum': '2026-09-%02d' % d, 'faktor': x, 'gueltig': 1} for d, x in zip(range(11, 25), (
        0.918, 0.893, 0.904, 0.872, 0.934, 0.940, 0.834, 0.944, 0.945, 0.918, 0.733, 0.873, 0.805, 0.778))]
    r = ergebnis(z, 0.7, 1.0)
    check('Muster: Median der 14, Status OK', r['status'] == 'OK' and abs(r['wert'] - round(statistics.median([x['faktor'] for x in z]), 4)) < 1e-9 and r['n'] == 14)
    r = ergebnis(z + [{'datum': '2026-09-10', 'faktor': 0.5, 'gueltig': 1}, {'datum': '2026-09-26', 'faktor': 0.1, 'gueltig': 0}], 0.7, 1.0)
    check('Muster: nur die juengsten 14 gueltigen', r['n'] == 14 and '2026-09-10' not in [x['datum'] for x in r['faelle']] and r['wert'] > 0.8)
    check('Muster: 4 Faelle -> ZU WENIG, kein Wert', ergebnis(z[:4], 0.7, 1.0)['wert'] is None)
    r = ergebnis([dict(x, faktor=1.3) for x in z], 0.7, 1.0)
    check('Muster: Median 1,3 -> geklemmt 1,00', r['wert'] == 1.0 and 'geklemmt' in r['status'])
    check('Muster: Text aus der CSV wie Zahlen', ergebnis([dict(x, faktor=str(x['faktor']), gueltig='1') for x in z], 0.7, 1.0)['status'] == 'OK')
    nb = {'von': '2026-09-24T17:00', 'bis': '2026-09-26T09:00', 'netz_kwh': 2.6, 'haus_kwh': 14.2, 'wp_kwh': 0.0, 'byd_min_pct': 2.5,
          'byd_min_um': '02:35', 'd2_geliefert_kwh': 0.65, 'd2_offline_min': 71, 'plan_netz_kwh': 0.9, 'plan_haus_kwh': 16.1, 'buchung': ['Sauna']}
    s, t = nacht_urteil(nb)
    check('Nacht: 2,6 gegen Plan 0,9 -> PRUEFEN, Text nennt alles', s.startswith('PRUEFEN') and 'Netz 2,6 kWh (Plan 0,9)' in t and 'Sauna' in t and '71 min offline' in t, t)
    check('Nacht: 1,5 gegen Plan 0,9 -> OK', nacht_urteil(dict(nb, netz_kwh=1.5))[0] == 'OK')
    check('Nacht: ohne Plan-Datei -> OK (ohne Plan-Datei)', nacht_urteil(dict(nb, plan_netz_kwh=None))[0].startswith('OK (ohne'))
    td = tempfile.mkdtemp()
    try:
        for n in ('plan_20260925_1636.json', 'plan_20260925_1651.json', 'plan_20260925_1706.json'):
            open(os.path.join(td, n), 'w').write('{}')
        v = dt.datetime(2026, 9, 25, 17, 0, tzinfo=TZ)
        check('Plan-Datei: die juengste vor 17:00 (16:51, nicht 17:06)', os.path.basename(plan_datei(v, td) or '') == 'plan_20260925_1651.json')
        check('Plan-Datei: keine vorher -> None', plan_datei(dt.datetime(2026, 9, 24, 17, 0, tzinfo=TZ), td) is None)
        zt = [(dt.datetime(2026, 9, 25, 16, 45, tzinfo=TZ) + dt.timedelta(minutes=15 * i)).isoformat() for i in range(80)]
        json.dump({'stand': 'x', 'zeiten': zt, 'reihen': {'netz': [0.1] * 80, 'haushalt': [0.2] * 80, 'wp_el': [0.0] * 80},
                   'attr': {'buchung': {'Sauna': {}}}}, open(os.path.join(td, 'p.json'), 'w'))
        ps = plan_summen(os.path.join(td, 'p.json'), v, v + dt.timedelta(hours=16))
        check('Plan-Summen: 64 Viertel 17-09 Uhr, Netz 6,4, Buchung Sauna', ps['viertel'] == 64 and abs(ps['netz'] - 6.4) < 1e-9 and ps['buchung'] == ['Sauna'])
        check('Plan-Summen: Plan ohne Reihe live (bis V46) -> Haushalt 12,8, live None', abs(ps['haus'] - 12.8) < 1e-9 and ps['live'] is None)
        json.dump({'stand': 'x', 'zeiten': zt, 'reihen': {'netz': [0.1] * 80, 'haushalt': [0.2] * 80, 'wp_el': [0.0] * 80, 'live': [0.05] * 4 + [0.0] * 76},
                   'attr': {}}, open(os.path.join(td, 'p47.json'), 'w'))
        ps47 = plan_summen(os.path.join(td, 'p47.json'), v, v + dt.timedelta(hours=16))
        check('Plan-Summen V13: der Last-Zuschlag (V47 live, 0,15 kWh ab 17:00) zaehlt nicht zum Plan-Haushalt', abs(ps47['haus'] - 12.65) < 1e-9 and abs(ps47['live'] - 0.15) < 1e-9, str(ps47))
    finally:
        shutil.rmtree(td, ignore_errors=True)
    # ---- V2 LAUF_LERNER_V1: Satt-Faelle, Stopp-Urteil, Laufbilanz ----
    T = lambda d, h, mi, s=0: dt.datetime(2026, 9, d, h, mi, s, tzinfo=TZ)
    R = {E_SG4: [(T(24, 11, 18, 21), 'on'), (T(24, 17, 7, 22), 'off'), (T(26, 10, 13, 2), 'on'), (T(26, 13, 56, 56), 'off')],
         E_VD: [(T(24, 11, 20, 50), 'on'), (T(24, 15, 53, 52), 'off'), (T(24, 16, 13, 22), 'on'), (T(24, 16, 16, 0), 'off'),
                (T(24, 16, 45, 52), 'on'), (T(24, 16, 54, 22), 'off'), (T(26, 10, 14, 26), 'on'), (T(26, 13, 58, 56), 'off')],
         E_RL: [(T(24, 15, 20), '59.0'), (T(24, 15, 47), '59.6'), (T(24, 15, 53, 30), '59.2'), (T(24, 15, 55), '59.0'), (T(24, 16, 10), '46.9'),
                (T(24, 16, 15), '52.0'), (T(24, 16, 50), '59.4'), (T(26, 13, 50), '56.7'), (T(26, 13, 55), '57.1'), (T(26, 14, 0), '56.4')],
         E_PB: [(T(24, 15, 0), '53.0'), (T(24, 15, 52), '53.5'), (T(24, 16, 10), '52.5'), (T(24, 16, 50), '53.7'), (T(26, 13, 55), '51.9')],
         E_PZ: [(T(24, 11, 20), '60.0'), (T(26, 13, 55), '56.7'), (T(26, 14, 0), '5.0')],
         E_DREI: [(T(24, 15, 50), '160.7'), (T(24, 16, 50), '159.9'), (T(26, 13, 55), '150.8')],
         E_TA: [(T(24, 15, 0), '16.6')]}
    sf = satt_faelle(R, T(22, 0, 0), T(27, 0, 0))
    check('satt: drei WPM-Aus bei SG4 an, der Aus nach unserem Stopp (26.09. 13:58) zaehlt nicht',
          [z['datum'][5:16] for z in sf] == ['09-24T15:53', '09-24T16:16', '09-24T16:54'], [z['datum'][5:16] for z in sf])
    check('satt: 15:53 -> Ruecklauf 59,6 (Maximum der 5 min), unten 53,5, Puffer 160,7, gueltig',
          sf[0]['ruecklauf_c'] == 59.6 and sf[0]['unten_c'] == 53.5 and sf[0]['puffer_kwh'] == 160.7 and sf[0]['gueltig'] == 1, str(sf[0]))
    check('satt: 16:13-16:16 -> 2,6 min Lauf, ungueltig (zu kurz)', sf[1]['gueltig'] == 0 and 'zu kurz' in sf[1]['grund'], sf[1]['grund'])
    check('satt: 16:54 gueltig mit Ruecklauf 59,4', sf[2]['gueltig'] == 1 and sf[2]['ruecklauf_c'] == 59.4, str(sf[2]))
    Rp = dict(R); Rp[E_RL] = R[E_RL] + [(T(24, 16, 49), '45.8')]; Rp[E_RL] = sorted(Rp[E_RL])
    Rp[E_RL] = [x for x in Rp[E_RL] if x[0] != T(24, 16, 50)]
    check('satt: Ruecklauf 45,8 -> ungueltig (Pause, kein Satt-Punkt)', satt_faelle(Rp, T(24, 16, 30), T(24, 17, 0))[0]['gueltig'] == 0)
    Rs = dict(R); Rs[E_SG4] = R[E_SG4][:1] + [(T(24, 15, 54, 20), 'off'), (T(24, 17, 7, 22), 'off')]
    check('satt: SG4 geht 28 s nach dem Aus aus -> kein Satt-Fall (unser Stopp)', not [z for z in satt_faelle(Rs, T(24, 15, 0), T(24, 16, 0))])
    z26 = {'start': T(26, 10, 13, 2).isoformat(), 'ende': T(26, 13, 56, 56).isoformat(), 'klauseln': 'ruecklauf'}
    st = bewerte_stopp(z26, R, {'ruecklauf_c': 59.4, 'puffer_kwh': 160.7})
    check('stopp: 26.09. 13:56 -> vor Satt, Ruecklauf 57,1, fehlt 9,9 kWh', st['urteil'] == 'vor Satt' and st['ruecklauf_c'] == 57.1 and st['fehl_kwh'] == 9.9, str(st))
    check('stopp: ohne gelernten Satt-Punkt -> unklar', bewerte_stopp(z26, R, {'ruecklauf_c': None, 'puffer_kwh': None})['urteil'].startswith('unklar'))
    check('stopp: Satt-Punkt 57,3 -> am Satt-Punkt (Gegenprobe)', bewerte_stopp(z26, R, {'ruecklauf_c': 57.3, 'puffer_kwh': 160.7})['urteil'] == 'am Satt-Punkt')
    z24 = {'start': T(24, 11, 18, 21).isoformat(), 'ende': T(24, 17, 7, 22).isoformat(), 'klauseln': 'satt'}
    check('stopp: 24.09. 17:07 -> nach Satt (die WPM stand schon)', bewerte_stopp(z24, R, {'ruecklauf_c': 59.4, 'puffer_kwh': 160.7})['urteil'] == 'nach Satt')
    lb = laufbilanz([st, dict(st, datum=T(26, 15, 12).isoformat(), urteil='am Satt-Punkt', klauseln='ziel|ruecklauf', fehl_kwh=''),
                     dict(st, datum=T(26, 16, 26).isoformat(), urteil='vor Satt', klauseln='netz', fehl_kwh=3.0)], T(26, 9, 0), T(27, 9, 0))
    check('lauf: Fruehstopp am Ziel -> PRUEFEN mit Uhrzeit und kWh, Netz-Stopp nur im Text',
          lb[0] == 'PRUEFEN: Stopp vor Satt am Ziel 13:56' and '3 Stopps' in lb[1] and '13:56, 9,9 kWh' in lb[1] and 'anderem Grund 1 (16:26 netz)' in lb[1], ' | '.join(lb))
    check('lauf: nur Netz-Stopp vor Satt -> OK', laufbilanz([dict(st, klauseln='netz')], T(26, 9, 0), T(27, 9, 0))[0] == 'OK')
    check('lauf: kein Stopp im Fenster -> OK (kein Lauf)', laufbilanz([st], T(27, 9, 0), T(28, 9, 0))[0] == 'OK (kein Lauf)')
    td2 = tempfile.mkdtemp()
    try:
        lp = os.path.join(td2, 'laeufe.csv')
        open(lp, 'w').write('start;ende;dauer_min;verdichter_min;unten_start_c;unten_max_c;ziel_c;puffer_start_kwh;puffer_ende_kwh;'
                            'akku_start_pct;akku_ende_pct;akku_kwh;netz_kwh;stopp_art;klauseln;sonne_grad;plan_an;stopp_grund\n'
                            '2026-09-26T10:13:02+02:00;2026-09-26T13:56:56+02:00;224;223;25.9;51.9;60.0;107.3;150.9;10.5;48.5;-7.48;0.01;'
                            'weich;ruecklauf;35.8;True;R\u00fccklauf am Ziel (57,0 \u00b0C, Ziel 56 \u00b0C)\n')
        lz2 = lese_csv(lp, ';')
        check('laeufe.csv (Semikolon, echter Kopf): ende und klauseln lesbar', len(lz2) == 1 and lz2[0]['ende'] == z26['ende'] and lz2[0]['klauseln'] == 'ruecklauf',
              str(lz2[0].get('ende')) if lz2 else '-')
        check('laeufe.csv mit Komma gelesen -> kein ende (Gegenprobe, die Probe beisst)', 'ende' not in (lese_csv(lp) or [{}])[0])
    finally:
        shutil.rmtree(td2, ignore_errors=True)
    check('Fenster: 09:25 -> heute 09:00, 09:05 -> gestern 09:00', nacht_ende(T(27, 9, 25)) == T(27, 9, 0) and nacht_ende(T(27, 9, 5)) == T(26, 9, 0))
    zs = [{'datum': '2026-09-2%dT1%d:00:00+02:00' % (4 + i % 3, i), 'ruecklauf_c': x, 'gueltig': 1} for i, x in enumerate((59.6, 59.4, 59.4, 59.3, 59.4, 59.1, 59.4))]
    rs = ergebnis(zs, 55.0, 62.0, 'ruecklauf_c')
    check('Muster: Satt-Ruecklauf der sieben Aus vom 24./26.09. -> 59,4 (n 7)', rs['wert'] == 59.4 and rs['n'] == 7 and rs['status'] == 'OK', str(rs.get('wert')))
    # ---- plan_raum (V3 PLATZ_EICHUNG_V1 ist weg, die Plan-Datei-Suche dient PLATZ_REST) ----
    raum3 = {'raum_kwh': 45.728, 'quelle': 'Bilanz: +1.39 kWh/h Abfluss, 0.00 kWh/h WP, 0.25 h', 'voll_um': '2026-09-24T14:21+02:00'}
    check('Gesamtstatus: alles OK -> OK; ein PRUEFEN -> PRUEFEN mit Name', gesamt_status([('a', 'OK'), ('b', 'OK (kein Lauf)')]) == 'OK'
          and gesamt_status([('a', 'OK'), ('nacht', 'PRUEFEN: x')]) == 'PRUEFEN: nacht PRUEFEN: x')
    td3 = tempfile.mkdtemp()
    try:
        for n3, st3, rr3 in (('plan_20260926_1006.json', '2026-09-26T10:06+02:00', raum3), ('plan_20260926_1536.json', '2026-09-26T15:36+02:00',
                             dict(raum3, raum_kwh=0.179, voll_um='2026-09-26T15:21+02:00'))):
            json.dump({'stand': st3, 'attr': {'raum': rr3}}, open(os.path.join(td3, n3), 'w'))
        pr1, ps1 = plan_raum(T(26, 10, 13, 2), td3); pr2, ps2 = plan_raum(T(26, 11, 0), td3)
        check('platz: Plan-Datei 7 min vor dem Start gilt, 54 min vor dem Start nicht (Grenze 30 min)', pr1 is not None and pr1['raum_kwh'] == 45.728
              and pr2 is None and ps2 == T(26, 10, 6), '%s / %s' % (pr1 and pr1.get('raum_kwh'), pr2))
        z5 = [{'datum': '2026-09-2%dT10:00:00+02:00' % i, 'faktor': x, 'gueltig': '1'} for i, x in zip(range(1, 6), (1.16, 1.01, 0.95, 1.10, 1.05))]
        r5 = ergebnis(z5, 0.5, 2.0, 'faktor')
        check('platz: fuenf gueltige Faelle -> Median 1,05, OK', r5['status'] == 'OK' and r5['wert'] == 1.05)
    finally:
        shutil.rmtree(td3, ignore_errors=True)
    # ---- V11 PLATZ_REST_V1 -- die echten Laeufe 06.10. und 07.10. (Plan-Dateien des Verteilers, Werte aus r0710) ----
    Z_ = lambda d, h, mi, s=0: dt.datetime(2026, 10, d, h, mi, s, tzinfo=TZ)
    td11 = tempfile.mkdtemp()
    try:
        def pl11(t, raum):
            json.dump({'stand': t.isoformat(timespec='minutes'), 'attr': {'raum': raum}}, open(os.path.join(td11, 'plan_%s.json' % t.strftime('%Y%m%d_%H%M')), 'w'))
        pl11(Z_(6, 9, 6), {'raum_kwh': 30.718, 'lauf': False, 'quelle': 'Bilanz: +1.62 kWh/h Abfluss, 0.00 kWh/h WP, 0.25 h . Solar 0.80 br, Abschl. 6.0 . Abgleich Dreiklang -0.11 kWh (Platz dort 28)'})
        pl11(Z_(6, 10, 36), {'raum_kwh': 18.665, 'lauf': True, 'quelle': 'Bilanz: +1.23 kWh/h Abfluss, 9.50 kWh/h WP, 0.25 h . Solar 3.10 br, Abschl. 0.0'})
        pl11(Z_(6, 10, 51), {'raum_kwh': 2.52, 'lauf': False, 'quelle': 'Stopp erkannt: ISG hoechstens 53.0 C -> Platz 2.5 kWh bis Ziel'})
        pl11(Z_(7, 13, 6), {'raum_kwh': 27.628, 'lauf': False, 'quelle': 'Bilanz: -4.29 kWh/h Abfluss, 0.00 kWh/h WP, 0.25 h . Solar 4.90 br, Abschl. 0.0 . Abgleich Dreiklang +0.16 kWh (Platz dort 31)'})
        pl11(Z_(7, 14, 6), {'raum_kwh': 14.163, 'lauf': True, 'quelle': 'Bilanz: -3.47 kWh/h Abfluss, 9.50 kWh/h WP, 0.25 h . Solar 4.22 br, Abschl. 0.0'})
        pl11(Z_(7, 14, 21), {'raum_kwh': 2.52, 'lauf': False, 'quelle': 'Stopp erkannt: ISG hoechstens 53.0 C -> Platz 2.5 kWh bis Ziel'})
        R11 = {E_VD: [(Z_(6, 9, 15, 27), 'on'), (Z_(6, 9, 35), 'off'), (Z_(6, 9, 43, 57), 'on'), (Z_(6, 10, 43, 27), 'off'),
                      (Z_(7, 13, 15), 'on'), (Z_(7, 14, 11), 'off')]}
        s11 = [{'datum': '2026-10-06T10:48:27+02:00', 'start': '2026-10-06T09:13:08+02:00', 'urteil': 'nach Satt'},
               {'datum': '2026-10-07T14:16:18+02:00', 'start': '2026-10-07T13:13:12+02:00', 'urteil': 'nach Satt'}]
        a6, e6, a7, e7 = Z_(6, 9, 13, 8), Z_(6, 10, 48, 27), Z_(7, 13, 13, 12), Z_(7, 14, 16, 18)
        P11 = dict(PLATZ_REST, ab=None)   # PLATZ_AB_V1: die Faelle 06./07.10. ohne Startdatum rechnen
        f6 = rest_fall(a6, e6, R11, s11, td11, P11)
        check('platz_rest: 06.10. -- Plan 30,7, Rest am Aus 10:43 17,6 (10:36 18,665 - 8,27 kWh/h x 7,5 min), Reset 2,52 -> gemessen 15,6, Faktor 0,508',
              f6['gueltig'] == 1 and f6['rest_aus_kwh'] == 17.64 and f6['gemessen_kwh'] == 15.6 and f6['faktor'] == 0.508 and f6['verdichter_aus'].startswith('2026-10-06T10:43'), str(f6))
        f7 = rest_fall(a7, e7, R11, s11, td11, P11)
        check('platz_rest: 07.10. -- Plan 27,6, Rest am Aus 14:11 13,1, Reset 2,52 -> gemessen 17,07, Faktor 0,618',
              f7['gueltig'] == 1 and f7['rest_aus_kwh'] == 13.08 and f7['gemessen_kwh'] == 17.07 and f7['faktor'] == 0.618, str(f7))
        for nm11, kw11, soll11 in (('Stopp vor Satt', {'stopps': [dict(s11[1], urteil='vor Satt')]}, 'nicht satt'),
                                   ('Stopp unbekannt', {'stopps': []}, 'unbekannt'),
                                   ('Verdichter-Reihe leer', {'R': {E_VD: []}}, 'Verdichter-Aus'),
                                   ('Start ohne Plan davor', {'start': Z_(7, 13, 50)}, 'kein Plan')):
            k11 = {'start': a7, 'R': R11, 'stopps': s11}; k11.update(kw11)
            g11 = rest_fall(k11['start'], e7, k11['R'], k11['stopps'], td11, P11)
            check('platz_rest: %s -> ungueltig, Grund sagt es' % nm11, g11['gueltig'] == 0 and soll11 in g11['grund'], g11['grund'])
        os.remove(os.path.join(td11, 'plan_20261007_1421.json'))
        g11 = rest_fall(a7, e7, R11, s11, td11, P11)
        check('platz_rest: kein Stopp-Reset nach dem Aus -> ungueltig', g11['gueltig'] == 0 and 'Stopp-Reset' in g11['grund'], g11['grund'])
        pl11(Z_(7, 14, 21), {'raum_kwh': 2.52, 'lauf': False, 'quelle': 'Stopp erkannt: ISG hoechstens 53.0 C -> Platz 2.5 kWh bis Ziel'})
        pl11(Z_(7, 14, 6), {'raum_kwh': 0.0, 'lauf': True, 'quelle': 'WP am Ziel (ISG 53.8 >= 53.7 C)'})
        g11 = rest_fall(a7, e7, R11, s11, td11, P11)
        check('platz_rest: Bilanz im Lauf schon auf 0 (WP am Ziel) -> ungueltig, nicht Faktor aus 0', g11['gueltig'] == 0 and 'nicht im Lauf' in g11['grund'], g11['grund'])
        pl11(Z_(7, 14, 6), {'raum_kwh': 14.163, 'lauf': True, 'quelle': 'Bilanz: -3.47 kWh/h Abfluss, 9.50 kWh/h WP, 0.25 h . Solar 4.22 br, Abschl. 0.0'})
        lp11 = os.path.join(td11, 'laeufe.csv')
        open(lp11, 'w').write('start;ende;klauseln\n2026-10-06T09:13:08+02:00;2026-10-06T10:48:27+02:00;satt\n'
                              '2026-10-07T13:13:12+02:00;2026-10-07T14:16:18+02:00;satt\n2026-10-08T09:05:00+02:00;2026-10-08T09:15:00+02:00;satt\n')
        j11 = Z_(8, 9, 25)
        r11 = param_platz_rest(j11, R11, s11, True, True, lp11, td11, td11, P11)
        z11 = lese_csv(os.path.join(td11, 'platz_rest.csv'))
        check('platz_rest: zwei Laeufe, der dritte endet nach 09:00 (Fenster der Laufbilanz, sein Stopp ist noch nicht bewertet) -> zwei Zeilen, n 2, Median 0,563, OK',
              len(z11) == 2 and r11['n'] == 2 and r11['wert'] == 0.563 and r11['status'] == 'OK', '%d Zeilen, %s' % (len(z11), r11))
        r11b = param_platz_rest(j11, R11, s11, True, True, lp11, td11, td11, P11)
        check('platz_rest: zweiter Lauf -> keine neue Zeile (idempotent), derselbe Wert', r11b['neu'] == 0 and r11b['wert'] == 0.563 and len(lese_csv(os.path.join(td11, 'platz_rest.csv'))) == 2)
        check('platz_rest: Gegenprobe -- mit dem Muster-Minimum 5 waeren zwei Faelle ZU WENIG (n_min beisst)',
              ergebnis(z11, 0.3, 1.5, 'faktor')['status'].startswith('ZU WENIG') and ergebnis(z11, 0.3, 1.5, 'faktor', n_min=2)['wert'] == 0.563)
        # PLATZ_AB_V1: mit dem Startdatum zaehlt der 07.10. nicht (Bilanz seit 06.10., alter Waermeplan), eine Bilanz ab 08.10. schon
        h11 = rest_fall(a7, e7, R11, s11, td11)
        check('platz_ab: 07.10. mit Startdatum -> ungueltig, Grund nennt den Waermeplan', h11['gueltig'] == 0 and 'Pumpenmodell' in h11['grund'], h11['grund'])
        pl11(Z_(7, 13, 6), {'raum_kwh': 27.628, 'lauf': False, 'voll_um': '2026-10-08T00:15+02:00', 'quelle': 'Bilanz: -4.29 kWh/h Abfluss, 0.00 kWh/h WP, 0.25 h'})
        h12 = rest_fall(a7, e7, R11, s11, td11)
        check('platz_ab: Gegenprobe -- Bilanz seit nach dem Startdatum -> der Fall zaehlt (Faktor 0,618)', h12['gueltig'] == 1 and h12['faktor'] == 0.618, h12['grund'])
    finally:
        shutil.rmtree(td11, ignore_errors=True)
    # ---- V4 HEIZKREIS_V1 (Div. 264) -- echte Naechte 21./23./26.09. (History 13.-27.09.) ----
    def nacht(d4, e0, e1, ta, tb, h0, h1, pumpe, **ext):
        a4 = T(d4, 22, 0); b4 = a4 + dt.timedelta(hours=8)
        R4 = {E_DREI: [(a4 - dt.timedelta(minutes=3), str(e0)), (b4 - dt.timedelta(minutes=2), str(e1))],
              E_HR: [(a4 - dt.timedelta(minutes=9), str(h0)), (b4 - dt.timedelta(minutes=7), str(h1))],
              E_HKP: [(a4 - dt.timedelta(hours=5), pumpe)], E_NGP: [(a4 - dt.timedelta(days=1), 'Aus')],
              E_SG4: [(a4 - dt.timedelta(hours=6), 'off')], E_VD: [(a4 - dt.timedelta(hours=6), 'off')],
              E_KP: [(a4 - dt.timedelta(hours=3), '0.0')], E_ABG: [(a4 - dt.timedelta(minutes=20), '25.3')],
              E_VLH: [(a4 - dt.timedelta(minutes=5), '23.8')], E_T24: [(a4, '14.02')]}
        for e4, v0, v1 in zip(E_PFL, ta, tb):
            R4[e4] = [(a4 - dt.timedelta(minutes=4), str(v0)), (b4 - dt.timedelta(minutes=1), str(v1))]
        R4.update(ext)
        return R4, a4, b4
    R23, a23, b23 = nacht(23, 121.8, 109.0, (54.8, 54.0, 39.0), (54.4, 53.4, 31.7), 26.5, 26.0, 'Ein')
    h23 = hk_fall(R23, a23, b23)
    check('hk: 23./24.09. Pumpe Ein -> 12,8 kWh / 8 h = 1,6 kWh/h, dT 27,87 (23 + 115,4/4,641 - 20), gueltig', h23['gueltig'] == 1 and h23['pumpe'] == 'Ein'
          and h23['kwh_h'] == 1.6 and h23['dt_k'] == 27.87 and h23['t_puffer_c'] == 47.87 and h23['datum'] == '2026-09-23', str(h23))
    R26, a26, b26 = nacht(26, 144.7, 139.5, (58.2, 57.3, 47.1), (57.8, 56.9, 44.5), 27.0, 26.5, 'Aus')
    h26 = hk_fall(R26, a26, b26)
    check('hk: 26./27.09. Pumpe Aus -> 0,65 kWh/h, dT 33,62, Heizraum 26,75 nur zur Ansicht, gueltig', h26['gueltig'] == 1 and h26['pumpe'] == 'Aus' and h26['kwh_h'] == 0.65
          and h26['dt_k'] == 33.62 and h26['t_heizraum_c'] == 26.75, str(h26))
    R21, a21, b21 = nacht(21, 90.0, 84.1, (52.0, 47.8, 27.4), (51.3, 46.6, 25.5), 26.0, 25.0, 'Ein')
    h21 = hk_fall(R21, a21, b21, kappen=False)
    check('hk: 21./22.09. unten 25,5 am Ende -> ungueltig (Zaehlgrenze)', h21['gueltig'] == 0 and 'Zaehlgrenze' in h21['grund'], h21['grund'])
    # ---- HK_KAPPEN_V1 -- Nacht wie 09./10.10.: Pumpe Ein durch, unten faellt stuendlich, Dreiklang stuendlich ----
    def kurve(d4, unten, drei):
        R4, a4, b4 = nacht(d4, drei[0], drei[-1], (50.0, 48.0, unten[0]), (45.0, 43.0, unten[-1]), 24.0, 23.0, 'Ein')
        R4[E_PFL[2]] = [(a4 - dt.timedelta(minutes=4), str(unten[0]))] + [(a4 + dt.timedelta(hours=i, minutes=3), str(v)) for i, v in enumerate(unten[1:], 1)]
        R4[E_DREI] = [(a4 - dt.timedelta(minutes=3), str(drei[0]))] + [(a4 + dt.timedelta(hours=i, minutes=2), str(v)) for i, v in enumerate(drei[1:], 1)]
        return R4, a4, b4
    R9, a9, b9 = kurve(9, (33.0, 31.0, 29.5, 28.3, 27.4, 26.6, 26.1, 25.9, 25.9), (80.0, 78.8, 77.6, 76.4, 75.2, 74.0, 72.8, 71.6, 70.4))
    k9 = hk_fall(R9, a9, b9)
    check('hk_kappen: 09./10.10. unten < 27 ab 03:03 -> Fenster 22:00-03:03, 5,05 h, 6,0 kWh, gueltig, Grund nennt das Fenster',
          k9['gueltig'] == 1 and k9['stunden'] == 5.05 and k9['de_kwh'] == 6.0 and 'Fenster bis 03:03' in k9['grund'] and k9['pumpe'] == 'Ein', str(k9))
    check('hk_kappen: Rate im Fenster 1,1882 kWh/h (6,0 / 5,0497), Ende des Fensters 27,4 C >= 27', k9['kwh_h'] == 1.1882 and k9['unten_ende_c'] == 27.4, str(k9))
    m9 = hk_fall(R9, a9, b9, kappen=False)
    check('hk_kappen: Mutant ganze Nacht (kappen=False) -> ungueltig, die Probe beisst', m9['gueltig'] == 0 and 'Zaehlgrenze' in m9['grund'] and k9['gueltig'] == 1, m9['grund'])
    R10, a10, b10 = kurve(10, (29.0, 27.8, 26.9, 25.0, 24.0, 23.5, 23.3, 23.2, 23.2), (60.0, 58.6, 57.2, 55.8, 54.4, 53.0, 51.6, 50.2, 48.8))
    k10 = hk_fall(R10, a10, b10)
    check('hk_kappen: unten < 27 schon nach 2 h -> ungueltig, Grund nennt nur 2,0 h', k10['gueltig'] == 0 and 'nur 2.0 h' in k10['grund'] and 'Zaehlgrenze' in k10['grund'], k10['grund'])
    R11_, a11_, b11_ = kurve(11, (26.5, 26.0, 25.0, 24.0, 23.5, 23.3, 23.2, 23.2, 23.2), (40.0, 39, 38, 37, 36, 35, 34, 33, 32))
    k11_ = hk_fall(R11_, a11_, b11_)
    check('hk_kappen: unten schon am Anfang unter 27 -> ungueltig, Grund sagt es', k11_['gueltig'] == 0 and 'am Anfang' in k11_['grund'], k11_['grund'])
    R9s = dict(R9, **{E_SG4: R9[E_SG4] + [(a9 + dt.timedelta(hours=1), 'on')]})
    k9s = hk_fall(R9s, a9, b9)
    check('hk_kappen: SG4 an um 23:00 im Fenster -> ungueltig (die uebrigen Sperren gelten im Fenster)', k9s['gueltig'] == 0 and 'SG4' in k9s['grund'], k9s['grund'])
    R9l = dict(R9, **{E_SG4: R9[E_SG4] + [(a9 + dt.timedelta(hours=6), 'on')]})
    k9l = hk_fall(R9l, a9, b9)
    check('hk_kappen: SG4 erst um 04:00 nach dem Fenster -> die ganze Nacht faellt am SG4 (hk_roh prueft zuerst die Nacht)', k9l['gueltig'] == 0 and 'SG4' in k9l['grund'], k9l['grund'])
    # param_hk: eine nur an der Zaehlgrenze verworfene Nacht wird einmal nachgerechnet, dann nie wieder
    td9 = tempfile.mkdtemp()
    try:
        alt9 = [{'datum': k9['datum'], 'pumpe': 'Ein', 'de_kwh': '9.5', 'stunden': '8.0', 'kwh_h': '1.1875', 't_puffer_c': '', 't_heizraum_c': '',
                 'dt_k': '26.67', 'unten_ende_c': '25.9', 'vl_haus_c': '', 'aussen24_c': '', 'gueltig': '0',
                 'grund': 'unten 25.9 C am Ende -- zu nah an der Zaehlgrenze 23 C des Dreiklangs'}]
        with open(os.path.join(td9, 'heizkreis.csv'), 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=KOPF_HK); w.writeheader(); [w.writerow(z) for z in alt9]
        j9 = b9 + dt.timedelta(hours=4)
        pk = dict(HK, tage_zurueck=1)
        param_hk(None, j9, R9, True, True, td9, pk)
        z9 = lese_csv(os.path.join(td9, 'heizkreis.csv'))
        check('hk_kappen: param_hk rechnet die verworfene Nacht nach -> zweite Zeile desselben Datums, gueltig, die alte bleibt', len(z9) == 2 and z9[0]['gueltig'] == '0' and z9[0]['datum'] == z9[1]['datum']
              and z9[1]['gueltig'] == '1' and 'Fenster' in z9[1]['grund'], str([(z['datum'], z['gueltig'], z['grund'][:40]) for z in z9]))
        param_hk(None, j9, R9, True, True, td9, pk)
        check('hk_kappen: ein zweiter Lauf rechnet nichts mehr nach', len(lese_csv(os.path.join(td9, 'heizkreis.csv'))) == 2, '')
    finally:
        shutil.rmtree(td9, ignore_errors=True)
    m1 = lambda h_, mi: a26 + dt.timedelta(hours=h_, minutes=mi)
    for nm4, ext4, soll4 in (('SG4 an um 01:00', {E_SG4: R26[E_SG4] + [(m1(3, 0), 'on')]}, 'SG4'),
                             ('Verdichter-Reihe fehlt', {E_VD: []}, 'Verdichter'),
                             ('Verdichter an um 03:10', {E_VD: R26[E_VD] + [(m1(5, 10), 'on'), (m1(5, 40), 'off')]}, 'Verdichter'),
                             ('Kollektorpumpe 100 um 05:30', {E_KP: R26[E_KP] + [(m1(7, 30), '100.0')]}, 'Solar'),
                             ('Kollektorpumpe unavailable', {E_KP: R26[E_KP] + [(m1(2, 0), 'unavailable')]}, 'Solar'),
                             ('Abgas 140 C um 03:00 (Holz)', {E_ABG: R26[E_ABG] + [(m1(5, 0), '140.0')]}, 'Holz: Abgas 140'),
                             ('Abgas-Reihe fehlt', {E_ABG: []}, 'Holz unklar'),
                             ('NG-Kreis 30 min Ein', {E_NGP: R26[E_NGP] + [(m1(2, 0), 'Ein'), (m1(2, 30), 'Aus')]}, 'NG-Kreis lief 30'),
                             ('Hauspumpe Ein um 04:36', {E_HKP: R26[E_HKP] + [(m1(6, 36), 'Ein')]}, 'wechselte'),
                             ('Hauspumpe unavailable', {E_HKP: R26[E_HKP] + [(m1(1, 0), 'unavailable'), (m1(1, 2), 'Aus')]}, 'wechselte'),
                             ('Puffer stieg (Holz ohne Abgas-Zeichen)', {E_DREI: [(a26, '139.5'), (b26 - dt.timedelta(minutes=2), '144.7')]}, 'stieg'),
                             ('Fuehler unten fehlt', {E_PFL[2]: []}, 'unten unlesbar')):
        g4 = hk_fall(dict(R26, **ext4), a26, b26)
        check('hk: %s -> ungueltig, Grund sagt es' % nm4, g4['gueltig'] == 0 and soll4 in g4['grund'], g4['grund'])
    g4 = hk_fall(dict(R26, **{E_NGP: R26[E_NGP] + [(m1(2, 0), 'Ein'), (m1(2, 1, ) + dt.timedelta(seconds=30), 'Aus')]}), a26, b26)
    check('hk: NG-Schutzlauf 1,5 min -> bleibt gueltig', g4['gueltig'] == 1, g4['grund'])
    echt = [('2026-09-13', 'Aus', 0.3375, 28.67), ('2026-09-15', 'Aus', 0.6375, 33.56), ('2026-09-16', 'Aus', 0.375, 31.42),
            ('2026-09-17', 'Aus', 0.5375, 32.25), ('2026-09-18', 'Aus', 0.4375, 31.37), ('2026-09-19', 'Aus', 0.425, 29.12),
            ('2026-09-26', 'Aus', 0.65, 33.62), ('2026-09-22', 'Ein', 1.25, 24.68), ('2026-09-23', 'Ein', 1.6, 27.87),
            ('2026-09-24', 'Ein', 1.65, 30.11), ('2026-09-24', 'Ein', 1.4875, 28.33)]
    zh = [{'datum': d4, 'pumpe': p4, 'kwh_h': str(k4), 'dt_k': str(t4), 'gueltig': '1'} for d4, p4, k4, t4 in echt]
    zh += [{'datum': '2026-09-21', 'pumpe': 'Ein', 'kwh_h': '0.7375', 'dt_k': '21.76', 'gueltig': '0'},
           {'datum': '2026-09-14', 'pumpe': 'wechselt', 'kwh_h': '0.5625', 'dt_k': '31.84', 'gueltig': '0'}]
    rv4, rh4 = hk_ergebnis(zh)
    check('hk: sieben Aus-Naechte 13.-26.09. -> K_STEH 0,0146 kWh/h/K (Fortschreibung 0,019722), OK', rv4['status'] == 'OK' and rv4['wert'] == 0.0146 and rv4['n'] == 7,
          '%s %s n %s' % (rv4['wert'], rv4['status'], rv4['n']))
    check('hk: vier Ein-Naechte 22.-24.09. -> ZU WENIG, kein Wert', rh4['wert'] is None and rh4['n'] == 4 and rh4['status'].startswith('ZU WENIG'), rh4['status'])
    rv5, rh5 = hk_ergebnis(zh + [{'datum': '2026-09-27', 'pumpe': 'Ein', 'kwh_h': '1.65', 'dt_k': '30.11', 'gueltig': '1'}])
    check('hk: fuenfte Ein-Nacht (wie 24.09.) -> Median 1,1931 kWh/h, OK', rh5['status'] == 'OK' and rh5['wert'] == 1.1931 and rh5['n'] == 5, str(rh5.get('wert')))
    rv6, rh6 = hk_ergebnis([z for z in zh if z['datum'] not in ('2026-09-13', '2026-09-15', '2026-09-16')])
    check('hk: nur vier Aus-Naechte -> K_STEH ZU WENIG, Hauskreis wartet', rv6['wert'] is None and rh6['wert'] is None
          and 'K_STEH noch nicht gelernt' in rh6['status'], rh6['status'])
    td4 = tempfile.mkdtemp()
    try:
        with open(os.path.join(td4, 'heizkreis.csv'), 'w', newline='') as fh:
            w4 = csv.DictWriter(fh, fieldnames=KOPF_HK); w4.writeheader()
            for z4 in zh:
                if z4['datum'] not in ('2026-09-13', '2026-09-26'):
                    w4.writerow(dict({k: '' for k in KOPF_HK}, **z4))
        p4 = dict(HK, tage_zurueck=1)
        v4, k4 = param_hk(None, T(27, 9, 25), R26, True, True, td4, p4)
        z4 = lese_csv(os.path.join(td4, 'heizkreis.csv'))
        check('hk: Lauf 27.09. 09:25 -> Nacht 26./27. angehaengt, K_STEH n 6 OK, Hauskreis n 4 ZU WENIG, ohne HA-Abfrage',
              v4['neu'] == 1 and z4[-1]['datum'] == '2026-09-26' and z4[-1]['gueltig'] == '1' and v4['n'] == 6 and v4['status'] == 'OK'
              and k4['n'] == 4 and k4['wert'] is None, '%s Zeilen, %s / %s' % (len(z4), v4['status'], k4['status']))
        v4b, k4b = param_hk(None, T(27, 9, 40), R26, True, True, td4, p4)
        check('hk: zweiter Lauf -> keine neue Zeile (idempotent)', v4b['neu'] == 0 and len(lese_csv(os.path.join(td4, 'heizkreis.csv'))) == len(z4))
        v4c, k4c = param_hk(None, T(27, 5, 0), R26, True, True, os.path.join(td4, 'leer'), p4)
        check('hk: vor 06:10 ist die Nacht nicht fertig -> nichts angehaengt', v4c['neu'] == 0 and not os.path.exists(os.path.join(td4, 'leer', 'heizkreis.csv')))
    finally:
        shutil.rmtree(td4, ignore_errors=True)
    # ---------------- V9 GUETEGRAD_V1 und NG_KREIS_V1 ----------------
    tv9, ca9 = carnot_form(42.0)
    check('guete: Form des Verteilers -- ISG 42 -> T_vor 48, Carnot 321,15/40,5', tv9 == 48.0 and abs(ca9 - 321.15 / 40.5) < 1e-12, '%.4f' % ca9)
    try:
        sys.path.insert(0, HOME)
        import importlib.util as _iu9
        _vp9 = os.path.join(HOME, 'verteiler.py')
        if os.path.exists(_vp9):
            _s9 = _iu9.spec_from_file_location('vt9', _vp9); _v9 = _iu9.module_from_spec(_s9); _s9.loader.exec_module(_v9)
            check('guete: gleiche Form wie verteiler.wp_cop (g 0,5 bei ISG 42)', abs(_v9.wp_cop(42.0, 0.5) - 0.5 * ca9) < 1e-9,
                  '%.4f / %.4f' % (_v9.wp_cop(42.0, 0.5), 0.5 * ca9))
        else:
            print('  (verteiler.py fehlt -- Formvergleich uebersprungen)')
    finally:
        if sys.path and sys.path[0] == HOME:
            sys.path.pop(0)
    a9 = T(24, 11, 18); b9 = T(24, 17, 7)
    R9 = {E_KP: [(a9 - dt.timedelta(hours=2), '0.0')], E_ABG: [(a9 - dt.timedelta(minutes=10), '24.0')]}
    ez9 = {'start': a9.isoformat(), 'ende': b9.isoformat(), 'waerme_je_kwh': '4.2', 'hk_ng_min': '0', 'strom_kwh': '13.46',
           'waerme_modell': 'Kern: K_STEH 0.0190 (n 9) + Hauskreis 1.00 kWh/h (n 5)'}
    lz9 = {'start': a9.isoformat(), 'unten_start_c': '29.8', 'unten_max_c': '53.7'}
    f9 = guete_fall(ez9, lz9, R9)
    tv9b, ca9b = carnot_form((29.8 + 53.7) / 2)
    check('guete: sauberer Lauf -> gueltig, g = COP / Carnot', f9['gueltig'] == 1 and abs(f9['guete'] - round(4.2 / ca9b, 4)) < 1e-9, str(f9))
    # QUELLE_LERNER_V1: die Quelle des Laufs aus R (Mittel im Lauffenster); ohne Eintrag fest wie V40
    Rq9 = dict(R9, **{QUELLE_SCHLUESSEL: 'sensor.test_aussen', 'sensor.test_aussen': [(a9 - dt.timedelta(hours=1), '-4.0'), (a9 + dt.timedelta(hours=2), '-2.0'), (b9 + dt.timedelta(hours=1), '9.0')]})
    _tq9 = quelle_lauf(Rq9, a9, b9)
    fq9 = guete_fall(ez9, lz9, Rq9)
    _tq9s = (-4.0 * 7200 + -2.0 * ((b9 - a9).total_seconds() - 7200)) / (b9 - a9).total_seconds()
    check('QUELLE_LERNER: zeitgewichtetes Mittel im Lauf (-4 bis 2 h, dann -2, nach dem Ende nicht)', _tq9 is not None and abs(_tq9 - _tq9s) < 1e-9, str(_tq9))
    check('QUELLE_LERNER: viele Werte kurz vor dem Ende ziehen das Mittel nicht (zeitgewichtet)',
          abs(quelle_lauf(dict(Rq9, **{'sensor.test_aussen': [(a9, '0.0')] + [(b9 - dt.timedelta(seconds=10 * i), '20.0') for i in range(1, 30)]}), a9, b9) - 0.0) < 0.5)
    check('QUELLE_LERNER: Carnot mit der Quelle (wie verteiler.wp_cop mit t_quelle), kalte Quelle: Carnot kleiner, Guetegrad groesser',
          abs(fq9['carnot'] - round(carnot_form((29.8 + 53.7) / 2, GUETE, _tq9s)[1], 4)) < 1e-9 and fq9['guete'] > f9['guete'] and fq9['gueltig'] == 1, str(fq9))
    check('QUELLE_LERNER: ohne Quelle, mit Unsinn (99 C) oder ohne Werte fest wie V40',
          guete_fall(ez9, lz9, dict(R9, **{QUELLE_SCHLUESSEL: 'sensor.x', 'sensor.x': [(a9, '99')]}))['carnot'] == f9['carnot']
          and guete_fall(ez9, lz9, dict(R9, **{QUELLE_SCHLUESSEL: 'sensor.x'}))['carnot'] == f9['carnot'] and quelle_lauf({}, a9, b9) is None)
    _qa9 = globals()['QUELLE_LERNER']
    try:
        globals()['QUELLE_LERNER'] = False
        check('QUELLE_LERNER aus: keine Quelle', quelle_entity() is None)
    finally:
        globals()['QUELLE_LERNER'] = _qa9
    # Zweitpruefer 15: quelle_entity an einem erfundenen Katalog -- welche Rolle je Art, fehlende Vorlage, fehlende Rolle, kaputtes Ziel
    _ba9 = globals()['basis_anlage']

    class _BA9(object):
        RolleFehlt = _ba9.RolleFehlt

        def __init__(self, art, ov=(), da=('aussen.ehrlich_c', 'aussen.kessel_c', 'wp.quelle_c')):
            self.art, self.ov, self.da = art, ov, da

        def ziel(self, n):
            if isinstance(self.art, Exception):
                raise self.art
            return self.art

        def ohne_vorlage(self):
            return list(self.ov)

        def ent(self, k):
            if k not in self.da:
                raise _ba9.RolleFehlt(k)
            return 'sensor.' + k.replace('.', '_')
    try:
        _qe = []
        for _a in (_BA9('luft'), _BA9('luft', ov=('aussen.ehrlich_c',)), _BA9('luft', da=('wp.quelle_c',)), _BA9('sole'), _BA9('ansaugluft'),
                   _BA9('sole', da=()), _BA9(ValueError('kaputt')), _BA9('wasser')):
            globals()['basis_anlage'] = _a
            _qe.append(quelle_entity())
        check('QUELLE_LERNER quelle_entity: luft Aussen, ohne Vorlage Kessel, sonst Quelle; sole/ansaugluft Quelle; fehlt/kaputt/unbekannt None',
              _qe == ['sensor.aussen_ehrlich_c', 'sensor.aussen_kessel_c', 'sensor.wp_quelle_c', 'sensor.wp_quelle_c', 'sensor.wp_quelle_c', None, None, None], str(_qe))
        globals()['basis_anlage'] = _BA9('sole')
        _r9 = globals()['reihe']
        try:
            def _wirft(*_a, **_k):
                raise OSError('weg')
            globals()['reihe'] = _wirft
            _R2 = {}
            _quelle_holen(type('M', (), {'ha': None})(), _R2, a9, b9)
            check('QUELLE_LERNER _quelle_holen: Reihe unlesbar -> leer (der Lauf rechnet fest), wirft nicht',
                  _R2 == {QUELLE_SCHLUESSEL: 'sensor.wp_quelle_c', 'sensor.wp_quelle_c': []}, str(_R2))
        finally:
            globals()['reihe'] = _r9
    finally:
        globals()['basis_anlage'] = _ba9
    check('guete V10: Zeile LAEUFE_V8 und V12 gueltig (Version als Zahl, nicht als Text)', guete_fall(dict(ez9, version='LAEUFE_V8'), lz9, R9)['gueltig'] == 1
          and guete_fall(dict(ez9, version='LAEUFE_V12'), lz9, R9)['gueltig'] == 1)
    check('guete V10 Gegenprobe: Kollektorpumpe 4 h nach dem Stopp (hinter dem Fenster) -> gueltig',
          guete_fall(ez9, lz9, dict(R9, **{E_KP: R9[E_KP] + [(b9 + dt.timedelta(hours=4), '40.0')]}))['gueltig'] == 1)
    for nm9, ez_, lz_, R_, soll9 in (
            ('Waerme ohne Kern-Heizkreis', dict(ez9, waerme_modell='fest 0.71 kWh/h, ohne Hauskreis'), lz9, R9, 'ohne Kern'),
            ('kurzer Lauf ohne Waermezahl', dict(ez9, waerme_je_kwh=''), lz9, R9, 'keine Waermezahl'),
            ('Lauf fehlt in laeufe.csv', ez9, None, R9, 'laeufe.csv'),
            ('COP 7', dict(ez9, waerme_je_kwh='7.0'), lz9, R9, 'unplausibel'),
            ('NG-Kreis 30 min', dict(ez9, hk_ng_min='30'), lz9, R9, 'NG-Kreis lief 30'),
            ('Kollektorpumpe 60 um 13 Uhr', ez9, lz9, dict(R9, **{E_KP: R9[E_KP] + [(T(24, 13, 0), '60.0')]}), 'Solar'),
            ('Kollektorpumpe fehlt', ez9, lz9, dict(R9, **{E_KP: []}), 'Solar'),
            ('Abgas 120 C (Holz)', ez9, lz9, dict(R9, **{E_ABG: R9[E_ABG] + [(T(24, 15, 0), '120.0')]}), 'Holz: Abgas 120'),
            ('V10: Zeile LAEUFE_V7 (30 min nach dem Stopp)', dict(ez9, version='LAEUFE_V7'), lz9, R9, 'Schichtungs-Delle'),
            ('V10: Kollektorpumpe 2 h nach dem Stopp', ez9, lz9, dict(R9, **{E_KP: R9[E_KP] + [(b9 + dt.timedelta(hours=2), '40.0')]}), 'Solar'),
            ('Abgas fehlt', ez9, lz9, dict(R9, **{E_ABG: []}), 'Holz unklar')):
        g9 = guete_fall(ez_, lz_, R_)
        check('guete: %s -> ungueltig, Grund sagt es' % nm9, g9['gueltig'] == 0 and soll9 in g9['grund'], g9['grund'])
    td9 = tempfile.mkdtemp()
    try:
        ep9, lp9 = os.path.join(td9, 'energie.csv'), os.path.join(td9, 'laeufe.csv')
        ek9 = ['start', 'ende', 'strom_kwh', 'waerme_je_kwh', 'hk_ng_min', 'waerme_modell']
        with open(ep9, 'w', newline='') as fh:
            w9 = csv.DictWriter(fh, fieldnames=ek9, delimiter=';'); w9.writeheader()
            w9.writerow({k_: ez9[k_] for k_ in ek9})
            w9.writerow({'start': T(20, 10, 0).isoformat(), 'ende': T(20, 14, 0).isoformat(), 'strom_kwh': '9', 'waerme_je_kwh': '4.0',
                         'hk_ng_min': '0', 'waerme_modell': 'Kern: alt'})
            w9.writerow({'start': T(27, 9, 0).isoformat(), 'ende': T(27, 9, 20).isoformat(), 'strom_kwh': '9', 'waerme_je_kwh': '4.0',
                         'hk_ng_min': '0', 'waerme_modell': 'Kern: zu frisch'})
        with open(lp9, 'w', newline='') as fh:
            w9 = csv.DictWriter(fh, fieldnames=['start', 'unten_start_c', 'unten_max_c'], delimiter=';'); w9.writeheader(); w9.writerow(lz9)
        p9 = dict(GUETE, energie_csv=ep9, laeufe_csv=lp9, tage_zurueck=5)
        r9 = param_guete(None, T(27, 9, 25), True, True, td9, R9, p9)
        z9 = lese_csv(os.path.join(td9, 'guetegrad.csv'))
        check('guete: Lauf 24.09. gueltig, 20.09. aelter als 5 Tage ungueltig, 27.09. 09:20 noch nicht fertig -> 2 Zeilen, n 1 ZU WENIG',
              r9['neu'] == 2 and len(z9) == 2 and [x['gueltig'] for x in z9] == ['1', '0'] and 'aelter' in z9[1]['grund']
              and r9['n'] == 1 and r9['status'].startswith('ZU WENIG'), '%s %s' % ([x['grund'] for x in z9], r9['status']))
        r9b = param_guete(None, T(27, 12, 35), True, True, td9, R9, p9)   # V10: fertig 190 min nach dem Ende (09:20 -> 12:30)
        check('guete: zweiter Lauf -> 27.09. jetzt fertig, 24.09. nicht doppelt', r9b['neu'] == 1 and len(lese_csv(os.path.join(td9, 'guetegrad.csv'))) == 3)
        zg9 = [{'datum': '2026-10-0%d' % i, 'guete': str(x), 'gueltig': '1'} for i, x in zip(range(1, 6), (0.48, 0.51, 0.47, 0.52, 0.50))]
        rg9 = ergebnis(zg9, GUETE['grenzen'][0], GUETE['grenzen'][1], 'guete')
        check('guete: fuenf Laeufe -> Median 0,50, OK', rg9['status'] == 'OK' and rg9['wert'] == 0.5)
        rg9b = ergebnis([dict(z, guete='0.9') for z in zg9], GUETE['grenzen'][0], GUETE['grenzen'][1], 'guete')
        check('guete: Median 0,9 -> geklemmt auf 0,75', rg9b['wert'] == 0.75 and 'geklemmt' in rg9b['status'], rg9b['status'])
    finally:
        shutil.rmtree(td9, ignore_errors=True)
    # ---------------- V18 GUETE_ISG_V1 -- echte ISG-Zaehler 05.-12.10. (Influx, SONDE_ISG_ZAEHLER_V1) ----------------
    def _ri(paare):
        return [(fest(dt.datetime.fromisoformat(t_.replace('Z', '+00:00'))), v_) for t_, v_ in paare]
    RI = {E_ISG_W: _ri([('2026-10-05T06:12:26Z', '1844'), ('2026-10-05T08:07:57Z', '1846'), ('2026-10-05T09:08:27Z', '1847'),
                        ('2026-10-06T08:08:27Z', '1848'), ('2026-10-06T09:07:57Z', '1850'),
                        ('2026-10-07T12:08:18Z', '1851'), ('2026-10-08T09:07:37Z', '1852'), ('2026-10-09T08:08:33Z', '1857'), ('2026-10-09T09:08:03Z', '1864'),
                        ('2026-10-09T10:07:33Z', '1871'), ('2026-10-09T11:08:33Z', '1878'), ('2026-10-09T12:08:03Z', '1885'),
                        ('2026-10-09T13:08:03Z', '1891'), ('2026-10-11T10:07:58Z', '1900'), ('2026-10-11T11:07:28Z', '1907'),
                        ('2026-10-11T12:08:28Z', '1915'), ('2026-10-11T13:07:58Z', '1922'), ('2026-10-11T14:07:28Z', '1929'),
                        ('2026-10-11T15:07:58Z', '1936'), ('2026-10-11T16:07:58Z', '1943'), ('2026-10-11T17:07:28Z', '1948'),
                        ('2026-10-12T09:07:58Z', '1957')]),
          E_ISG_S: _ri([('2026-10-05T06:12:26Z', '564'), ('2026-10-06T08:06:27Z', '565'), ('2026-10-07T12:07:18Z', '566'),
                        ('2026-10-07T13:06:48Z', '567'), ('2026-10-09T08:06:33Z', '568'),
                        ('2026-10-09T09:06:03Z', '570'), ('2026-10-09T10:06:33Z', '573'), ('2026-10-09T11:06:33Z', '575'),
                        ('2026-10-09T12:07:03Z', '577'), ('2026-10-09T13:07:03Z', '579'), ('2026-10-11T10:06:58Z', '581'),
                        ('2026-10-11T11:06:28Z', '582'), ('2026-10-11T12:06:28Z', '584'), ('2026-10-11T13:06:58Z', '585'),
                        ('2026-10-11T14:06:28Z', '587'), ('2026-10-11T15:05:58Z', '589'), ('2026-10-11T16:06:58Z', '591'),
                        ('2026-10-11T17:06:28Z', '592'), ('2026-10-12T09:06:58Z', '593')])}
    e11 = {'start': '2026-10-11T11:06:42+02:00', 'ende': '2026-10-11T18:48:27+02:00', 'strom_kwh': '16.15', 'waerme_je_kwh': '1.08',
           'hk_ng_min': '0', 'waerme_modell': 'fest 0.71 kWh/h, ohne Hauskreis', 'version': 'LAEUFE_V8'}
    l11 = {'start': e11['start'], 'verdichter_min': '457', 'unten_start_c': '22.0', 'unten_max_c': '42.8'}
    e09 = {'start': '2026-10-09T09:28:11+02:00', 'ende': '2026-10-09T15:00:00+02:00', 'strom_kwh': '14.67', 'waerme_je_kwh': '1.4',
           'hk_ng_min': '0', 'waerme_modell': 'fest', 'version': 'LAEUFE_V8'}
    l09 = {'start': e09['start'], 'verdichter_min': '325', 'unten_start_c': '27.0', 'unten_max_c': '52.9'}
    e05 = {'start': '2026-10-05T08:58:04+02:00', 'ende': '2026-10-05T12:29:27+02:00', 'strom_kwh': '9.27', 'waerme_je_kwh': '2.78',
           'hk_ng_min': '0', 'waerme_modell': 'fest', 'version': 'LAEUFE_V7'}
    l05 = {'start': e05['start'], 'verdichter_min': '200', 'unten_start_c': '34.3', 'unten_max_c': '53.7'}
    st18 = [_zeit(x['start']) for x in (e05, e09, e11)]
    f18 = guete_isg(e11, l11, RI, st18)
    _tv18, _ca18 = carnot_form(32.4)
    check('isg: Lauf 11.10. -> 57 kWh / 16,15 kWh = COP 3,53, q 0,80, gueltig, g = COP / Carnot',
          f18['gueltig'] == 1 and f18['cop'] == 3.53 and f18['waerme_modell'].startswith('ISG 57 kWh, ISG-Strom 13 kWh (q 0.80)')
          and f18['guete'] == round(57 / 16.15 / _ca18, 4), str(f18))
    f18b = guete_isg(e09, l09, RI, st18)
    check('isg: Lauf 09.10. -> 39 kWh, ISG-Strom 12 (q 0,82), COP 2,66, gueltig', f18b['gueltig'] == 1 and f18b['cop'] == 2.66
          and f18b['waerme_modell'].startswith('ISG 39 kWh, ISG-Strom 12 kWh (q 0.82)'), str(f18b))
    f18c = guete_isg(e05, l05, RI, st18)
    check('isg: Lauf 05.10. (ISG zaehlte nicht: 1 kWh Strom zu 9,27) -> ungueltig, Grund sagt es',
          f18c['gueltig'] == 0 and 'ISG zaehlte nicht' in f18c['grund'] and f18c['waerme_modell'].startswith('ISG '), str(f18c))
    for nm18, ez_, lz_, R_, st_, soll18 in (
            ('Folgelauf 30 min nach dem Stopp', e11, l11, RI, st18 + [_zeit(e11['ende']) + dt.timedelta(minutes=30)], 'Folgelauf'),
            ('Verdichter 100 min', e11, dict(l11, verdichter_min='100'), RI, st18, 'Verdichter 100 min'),
            ('ISG-Waerme fehlt', e11, l11, {E_ISG_S: RI[E_ISG_S]}, st18, 'unlesbar'),
            ('3EM-Strom fehlt', dict(e11, strom_kwh=''), l11, RI, st18, '3EM'),
            ('Lauf fehlt in laeufe.csv', e11, None, RI, st18, 'laeufe.csv'),
            ('COP 7 (Strom 8)', dict(e11, strom_kwh='8.0'), l11, RI, st18, 'ausserhalb')):
        g18 = guete_isg(ez_, lz_, R_, st_)
        check('isg: %s -> ungueltig, Grund sagt es' % nm18, g18['gueltig'] == 0 and soll18 in g18['grund'], g18['grund'])
    check('isg Gegenprobe: Fenster 0 min nach dem Stopp -> 1943 statt 1948 (die letzte Stunde fehlt)',
          guete_isg(e11, l11, RI, st18, dict(GUETE, isg_nach_min=0))['waerme_modell'].startswith('ISG 52 kWh'))
    td18 = tempfile.mkdtemp()
    try:
        ep18, lp18 = os.path.join(td18, 'energie.csv'), os.path.join(td18, 'laeufe.csv')
        ek18 = ['start', 'ende', 'strom_kwh', 'waerme_je_kwh', 'hk_ng_min', 'waerme_modell', 'version']
        with open(ep18, 'w', newline='') as fh:
            w18 = csv.DictWriter(fh, fieldnames=ek18, delimiter=';'); w18.writeheader()
            w18.writerow(dict(e05, start='2026-09-24T11:18:21+02:00', ende='2026-09-24T17:07:22+02:00'))
            for x in (e05, e09, e11): w18.writerow(x)
        with open(lp18, 'w', newline='') as fh:
            w18 = csv.DictWriter(fh, fieldnames=['start', 'verdichter_min', 'unten_start_c', 'unten_max_c'], delimiter=';'); w18.writeheader()
            for x in (l05, l09, l11): w18.writerow(x)
        with open(os.path.join(td18, 'guetegrad.csv'), 'w', newline='') as fh:   # V17-Zeilen: eine (gestellt) gueltige darf nicht mitzaehlen
            w18 = csv.DictWriter(fh, fieldnames=KOPF_GUETE); w18.writeheader()
            w18.writerow({'datum': e11['start'], 'ende': e11['ende'], 'cop': '1.08', 'guete': '0.6', 'waerme_modell': 'Kern: alt', 'gueltig': '1', 'grund': 'OK'})
        p18 = dict(GUETE, energie_csv=ep18, laeufe_csv=lp18)
        j18 = fest(dt.datetime(2026, 10, 12, 9, 25, tzinfo=TZ))
        r18 = param_guete_isg(None, j18, True, True, td18, RI, p18)
        z18 = [z for z in lese_csv(os.path.join(td18, 'guetegrad.csv')) if z['waerme_modell'].startswith('ISG')]
        check('isg: param -- 4 neue ISG-Zeilen (24.09. zu alt, 05.10. zaehlte nicht, 09./11.10. gueltig), n 2 ZU WENIG, die V17-Zeile zaehlt nicht',
              r18['neu'] == 4 and len(z18) == 4 and [z['gueltig'] for z in z18] == ['0', '0', '1', '1'] and 'aelter' in z18[0]['grund']
              and r18['n'] == 2 and r18['status'].startswith('ZU WENIG') and r18['quelle'] == 'ISG', '%s %s' % ([z['grund'] for z in z18], r18['status']))
        r18b = param_guete_isg(None, j18, True, True, td18, RI, p18)
        check('isg: zweiter Lauf -> nichts neu (idempotent)', r18b['neu'] == 0 and r18b['n'] == 2)
        zg18 = [{'datum': '2026-10-%02d' % i, 'guete': str(x), 'gueltig': '1', 'waerme_modell': 'ISG 50 kWh'} for i, x in zip(range(13, 18), (0.40, 0.42, 0.38, 0.41, 0.39))]
        with open(os.path.join(td18, 'guetegrad.csv'), 'a', newline='') as fh:
            w18 = csv.DictWriter(fh, fieldnames=KOPF_GUETE)
            for z in zg18: w18.writerow(z)
        r18c = param_guete_isg(None, j18, False, True, td18, RI, p18)
        m18 = round(statistics.median([0.40, 0.42, 0.38, 0.41, 0.39, round(57 / 16.15 / _ca18, 4), round(39 / 14.67 / carnot_form(40.0)[1], 4)]), 4)
        check('isg: sieben gueltige ISG-Faelle (09./11.10. + 5 gestellt) -> Median 0,39, OK', r18c['status'] == 'OK' and r18c['wert'] == m18 == 0.39
              and r18c['n'] == 7, '%s %s' % (r18c['status'], r18c.get('wert')))
        r18d = param_guete(None, j18, False, True, td18, RI, p18)
        check('isg Rueckweg: param_guete (V17) zaehlt die ISG-Zeilen nicht als Waermezahl-Faelle -- anderer Wert als ISG',
              r18d.get('wert') != r18c['wert'], str(r18d.get('status')))
    finally:
        shutil.rmtree(td18, ignore_errors=True)
    # NG-Kreis: die Nacht 26./27.09. (R26) mit gestellter NG-Pumpe
    ng26 = {E_NGP: [(a26 - dt.timedelta(days=1), 'Aus'), (m1(1, 0), 'Ein'), (m1(4, 0), 'Aus')]}
    n9 = ng_fall(dict(R26, **ng26), a26, b26)
    check('ng: NG 180 min, Hauspumpe Aus -> gueltig, Rohwerte wie hk', n9['gueltig'] == 1 and n9['ng_min'] == 180.0 and n9['pumpe_haus'] == 'Aus'
          and n9['de_kwh'] == 5.2 and n9['dt_k'] == 33.62, str(n9))
    n9b = ng_fall(R26, a26, b26)
    check('ng: NG aus -> ungueltig (nur 0 min)', n9b['gueltig'] == 0 and 'nur 0 min' in n9b['grund'], n9b['grund'])
    n9c = ng_fall(dict(R26, **{E_NGP: R26[E_NGP] + [(m1(2, 0), 'Ein'), (m1(2, 45), 'Aus')]}), a26, b26)
    check('ng: NG 45 min -> ungueltig (mind. 60)', n9c['gueltig'] == 0 and 'mind. 60' in n9c['grund'], n9c['grund'])
    for nm9, ext9, soll9 in (('Solar', {E_KP: R26[E_KP] + [(m1(7, 30), '100.0')]}, 'Solar'),
                             ('Holz', {E_ABG: R26[E_ABG] + [(m1(5, 0), '140.0')]}, 'Holz'),
                             ('Hauspumpe wechselt', {E_HKP: R26[E_HKP] + [(m1(6, 36), 'Ein')]}, 'wechselte'),
                             ('NG unlesbar', {E_NGP: ng26[E_NGP] + [(m1(5, 0), 'unavailable')]}, 'NG-Pumpe unlesbar')):
        g9 = ng_fall(dict(R26, **dict(ng26, **ext9)), a26, b26)
        check('ng: %s -> ungueltig' % nm9, g9['gueltig'] == 0 and soll9 in g9['grund'], g9['grund'])
    zn9 = [dict(n9, datum='2026-10-%02d' % i, de_kwh=9.2) for i in range(1, 6)]   # gestellt: NG zog 4,1 kWh
    rn9 = ng_ergebnis(zn9, 0.019, None)
    soll_n9 = (9.2 - 0.019 * 33.62 * 8.0) / 3.0
    check('ng: fuenf Aus-Naechte -> (9,2 - 0,019 x 33,62 x 8) / 3 h, OK', rn9['status'] == 'OK' and abs(rn9['wert'] - round(soll_n9, 4)) < 1e-9,
          '%s %s' % (rn9['wert'], rn9['status']))
    zn9e = [dict(z, pumpe_haus='Ein') for z in zn9]
    rn9e = ng_ergebnis(zn9e, 0.019, None)
    check('ng: Hauspumpe Ein ohne Hauskreis -> Naechte warten', rn9e['wert'] is None and '5 Naechte warten' in rn9e['status'], rn9e['status'])
    rn9f = ng_ergebnis(zn9e, 0.019, 0.1)
    check('ng: Hauspumpe Ein mit Hauskreis 0,1 -> Abzug 0,8 kWh', abs(rn9f['wert'] - round((9.2 - 0.019 * 33.62 * 8.0 - 0.8) / 3.0, 4)) < 1e-9, str(rn9f['wert']))
    check('ng: ohne K_STEH -> ZU WENIG', ng_ergebnis(zn9, None, None)['status'].startswith('ZU WENIG: K_STEH'))
    td9n = tempfile.mkdtemp()
    try:
        pn9 = dict(HK, tage_zurueck=1)
        rn = param_ng(None, T(27, 9, 25), dict(R26, **ng26), True, True, 0.019, None, td9n, pn9)
        zn = lese_csv(os.path.join(td9n, 'ng_kreis.csv'))
        check('ng: Lauf 27.09. 09:25 -> Nacht 26./27. angehaengt (gueltig), n 1 ZU WENIG', rn['neu'] == 1 and len(zn) == 1 and zn[0]['gueltig'] == '1'
              and rn['n'] == 1 and rn['status'].startswith('ZU WENIG'), rn['status'])
        rn2 = param_ng(None, T(27, 9, 40), dict(R26, **ng26), True, True, 0.019, None, td9n, pn9)
        check('ng: zweiter Lauf -> keine neue Zeile', rn2['neu'] == 0 and len(lese_csv(os.path.join(td9n, 'ng_kreis.csv'))) == 1)
    finally:
        shutil.rmtree(td9n, ignore_errors=True)
    # ---------------- V6 HAUSHALT_V1 ----------------
    Z = lambda s: dt.datetime.fromisoformat(s)
    D = lambda mo, d, h=12, mi=0: dt.datetime(2026, mo, d, h, mi, tzinfo=TZ)
    wm = [(Z('2026-08-22T21:54+02:00'), 0.423), (Z('2026-08-23T09:14+02:00'), 0.657), (Z('2026-08-23T12:06+02:00'), 0.218),
          (Z('2026-08-29T08:08+02:00'), 0.651), (Z('2026-09-12T08:41+02:00'), 0.702), (Z('2026-09-12T15:17+02:00'), 0.237)]
    ev = ereignisse(wm)
    check('haus: Waschtag 22./23.08. (11,3 h + 2,9 h) = ein Ereignis, 12.09. zwei Ladungen = eins', len(ev) == 3 and ev[0][2] == 3
          and abs(ev[0][1] - 1.298) < 1e-6 and ev[2][2] == 2, str([(e[0].strftime('%d.%m %H:%M'), e[1], e[2]) for e in ev]))
    check('haus: Laeufe 13 h auseinander bleiben zwei Ereignisse', len(ereignisse([(Z('2026-09-06T05:04+02:00'), 0.8), (Z('2026-09-06T19:20+02:00'), 0.7)])) == 2)
    pr_ = prior_stichprobe(10.0)
    check('haus: Startwert 10 Tage -> 5 Pseudo-Abstaende, Median 10, 10 %%-Quantil 6,4', len(pr_) == 5 and pr_[2] == 10.0 and abs(pr_[0] - 6.385) < 0.01
          and pr_ == sorted(pr_), str(pr_))
    ws = gewichte_stunden([Z('2026-09-24T17:00+02:00'), Z('2026-09-08T18:30+02:00')], (17, 21))
    check('haus: Stundengewichte Mittel 1, Abend > Mittag, keine Stunde 0', abs(sum(ws) - 24.0) < 0.01 and ws[18] > 5 * ws[12] and min(ws) > 0, '%s / %s' % (ws[18], ws[12]))
    wt_ = gewichte_tage([Z('2026-09-05T09:00+02:00'), Z('2026-09-12T09:00+02:00')], 5)
    check('haus: Wochentag Sa (Startwert + zwei Samstage) traegt, Mittel 1', abs(sum(wt_) - 7.0) < 0.01 and wt_[5] > 4.0 and wt_[2] < 0.5, str(wt_))
    check('haus: ohne Tag -> alle 1', gewichte_tage([], None) == [1.0] * 7)
    gm = geraet_modell(ereignisse(wm), STARTWERTE['waschmaschine']['sommer'])
    check('haus: Modell WM -- 2 gemessene Abstaende + 5 Pseudo, Quelle Betreiber + 2, letztes 12.09.', gm['n'] == 2 and len(gm['stichprobe_tage']) == 7
          and gm['quelle'] == 'Betreiber + 2 gemessene Abstaende' and gm['letztes'].startswith('2026-09-12T08:41') and gm['status'] == 'OK', str(gm['stichprobe_tage']))
    g0 = geraet_modell([], STARTWERTE['sauna']['winter'])
    check('haus: ohne Ereignis -> nur Betreiber, Status OK, kein letztes', g0['quelle'] == 'Betreiber' and g0['letztes'] is None and g0['status'] == 'OK' and g0['alle_tage'] == 9.0)
    check('haus: ohne Startwert und mit einem Ereignis -> ZU WENIG', geraet_modell(ereignisse(wm[:1]), None)['status'].startswith('ZU WENIG'))
    gw_ = geraet_modell(ereignisse(wm), STARTWERTE['waschtrockner']['winter'])
    check('haus: WT Winter -- kWh zieht Richtung 2,5 (5 x Startwert gegen 3 Ereignisse)', gw_['kwh'] == 2.5, str(gw_['kwh']))
    check('haus: Saison -- Nov/Feb Winter, Okt/Maerz Sommer', saison(D(11, 15)) == 'winter' and saison(D(2, 28)) == 'winter' and saison(D(10, 31)) == 'sommer' and saison(D(3, 1)) == 'sommer')
    # STARTWERTE_STANDORT_V1: die Standort-Datei
    _tds = tempfile.mkdtemp()
    _sv = (STARTWERTE, SAUNA_SAAT, URLAUB_SAAT, STARTWERTE_HINWEIS)
    try:
        _sw, _ss, _us = _startwerte_test()
        _ps = os.path.join(_tds, 'startwerte.json')
        _l0 = startwerte_lesen(_ps)
        check('startwerte: ohne Datei leer, der Hinweis sagt lernt von null', _l0[:3] == ({}, [], []) and 'lernt von null' in _l0[3], str(_l0[3]))
        json.dump({'fassung': 'STARTWERTE_V1', 'startwerte': _sw, 'sauna_saat': _ss, 'urlaub_saat': _us}, open(_ps, 'w'))
        check('startwerte: aus der Datei dieselben Werte wie im Code (stunden und Saat als Tupel), kein Hinweis', startwerte_lesen(_ps) == (_sw, _ss, _us, None))
        _schlecht = (('fremde Fassung', {'fassung': 'X', 'startwerte': _sw}), ('alle_tage 0', {'fassung': 'STARTWERTE_V1', 'startwerte': {'x': {'sommer': {'alle_tage': 0}}}}),
                     ('stunden mit drei Werten', {'fassung': 'STARTWERTE_V1', 'startwerte': {'x': {'winter': {'alle_tage': 2.0, 'stunden': [1, 2, 3]}}}}),
                     ('Saison fremd', {'fassung': 'STARTWERTE_V1', 'startwerte': {'x': {'herbst': {'alle_tage': 2.0}}}}),
                     ('Sauna-Saat kurz', {'fassung': 'STARTWERTE_V1', 'sauna_saat': [['2026-08-06', 'a']]}),
                     ('Urlaub-Saat ohne ende', {'fassung': 'STARTWERTE_V1', 'urlaub_saat': [{'bis': 'a', 'an': 'b', 'quelle': 'c', 'stand': 'd'}]}))
        _er = []
        for _n, _d in _schlecht:
            open(_ps, 'w').write(json.dumps(_d)); _l = startwerte_lesen(_ps)
            _er.append(_l[:3] == ({}, [], []) and 'unbrauchbar' in str(_l[3]))
        open(_ps, 'w').write('{kaputt'); _l = startwerte_lesen(_ps)
        check('startwerte Gegenproben: fremde Fassung, alle_tage 0, stunden zu lang, fremde Saison, Saat kurz, Urlaub ohne ende, kaputtes JSON -> leer mit Hinweis',
              all(_er) and _l[:3] == ({}, [], []) and 'unbrauchbar' in str(_l[3]), str(_er))
        STARTWERTE, SAUNA_SAAT, URLAUB_SAAT, STARTWERTE_HINWEIS = startwerte_lesen(os.path.join(_tds, 'fehlt.json'))
        _gp = os.path.join(_tds, 'gelernt.json')
        json.dump({'stand': '2026-09-27T03:17:03+02:00', 'geraete': {}}, open(_gp, 'w'))
        _h = param_haushalt(None, D(11, 20, 10), False, True, _gp, os.path.join(_tds, 'neu'))
        check('startwerte: ohne Datei rechnet der Haushalt ohne Startwert und ohne Saat, der Status nennt es', _h['status'].startswith('OK (ohne Startwerte des Standorts')
              and _h['geraete']['Sauna']['startwert'] is None and _h['geraete']['Sauna']['ereignisse'] == 0, str(_h['status']))
        STARTWERTE, SAUNA_SAAT, URLAUB_SAAT, STARTWERTE_HINWEIS = startwerte_lesen(_ps)   # die kaputte Datei von oben
        _hk = param_haushalt(None, D(11, 20, 10), False, True, _gp, os.path.join(_tds, 'neu2'))
        # APP_START_LERN_V1
        _ae = [(fest(dt.datetime(2026, 11, d_, h_, 10, tzinfo=TZ)), 1.0 + d_ / 100.0, 1) for d_, h_ in ((2, 19), (4, 19), (6, 19), (8, 3), (10, 3), (12, 3))]
        _ap = {'sensor.wm_w': [(x_[0] - dt.timedelta(minutes=4)).isoformat() for x_ in _ae[3:]] + ['kaputt'], 'sensor.fremd_w': [_ae[0][0].isoformat()]}
        _af = os.path.join(_tds, 'app_starts.csv')
        _a1 = app_starts(json.dumps(_ap), _af, True); _a2 = app_starts(None, _af, True); _a3 = app_starts('{kaputt', _af, True); app_starts(json.dumps(_ap), _af, True)
        check('APP_START_LERN_V1: die Starts bleiben, auch wenn das Journal sie nicht mehr nennt; nichts doppelt, Kaputtes schadet nicht', _a1 == _a2 == _a3
              and len(_a1['sensor.wm_w']) == 3 and len(lese_csv(_af)) == 4, str((_a1, lese_csv(_af))))
        _m0 = geraet_modell(_ae, None); _m1 = geraet_modell(_ae, None, eigen=_ae[:3])
        check('APP_START_LERN_V1: drei Laeufe der App um 03 Uhr machen 03 Uhr nicht zur Gewohnheit, 19 Uhr bleibt; Wochentage nur von eigenen Starts',
              _m0['stunden_w'][3] > 3 and _m1['stunden_w'][3] < 0.1 and _m1['stunden_w'][19] > _m0['stunden_w'][19] and _m1['wochentag_w'] == gewichte_tage([x_[0] for x_ in _ae[:3]], None), str(_m1['stunden_w']))
        check('APP_START_LERN_V1: Menge, Abstand und letzter Lauf bleiben', {k_: v_ for k_, v_ in _m1.items() if k_ not in ('stunden_w', 'wochentag_w')}
              == {k_: v_ for k_, v_ in _m0.items() if k_ not in ('stunden_w', 'wochentag_w')}, str(_m1))
        _m2 = geraet_modell(_ae, None, n_max=3, eigen=_ae[:3])
        check('APP_START_LERN_V1: startet laengst die App, gilt die letzte bekannte Gewohnheit weiter', _m2['ereignisse'] == 3 and _m2['stunden_w'][19] > 5, str(_m2['stunden_w']))
        check('APP_START_LERN_V1: nur Starts der App und kein Startwert -> keine Gewohnheit statt "rund um die Uhr"', geraet_modell(_ae, None, eigen=[])['stunden_w'] is None
              and geraet_modell(_ae, {'stunden': (18, 21), 'alle_tage': 2.0, 'kwh': 1.0}, eigen=[])['stunden_w'] is not None)
        AUSNAHME['tage'] = {'2026-11-02'}
        try:
            _m3 = geraet_modell(_ae, None, eigen=_ae[:3])
        finally:
            AUSNAHME['tage'] = set()
        check('APP_START_LERN_V1: ein ausgenommener Tag bleibt ausgenommen', _m3['wochentag_w'] == gewichte_tage([x_[0] for x_ in _ae[1:3]], None))
        _s0 = _ae[0][0]; _dm = lambda m_: _s0 + dt.timedelta(minutes=m_)
        check('APP_START_LERN_V1: ein Lauf bis 15 min nach dem Befehl ist der App, spaeter nicht; begann er 2 min davor, hat ihn jemand am Geraet gestartet',
              [von_app(_dm(m_), [_s0]) for m_ in (-3, -2, -1, 0, 15, 16)] == [False, False, True, True, True, False])
        for _i, _roh in enumerate((b'', b'start,quelle\n\xff\xfe,x\n')):
            _kf = os.path.join(_tds, 'app_kaputt%d.csv' % _i); open(_kf, 'wb').write(_roh)
            _k1 = app_starts(json.dumps(_ap), _kf, True); app_starts(json.dumps(_ap), _kf, True)
            check('APP_START_LERN_V1: leere oder unlesbare Datei -> die Starts von jetzt gelten, die Datei ist danach heil', len(_k1.get('sensor.wm_w') or ()) == 3 and len(lese_csv(_kf)) == 4
                  and app_starts(None, _kf, False) == _k1, str((_k1, lese_csv(_kf))))
        _hf = os.path.join(_tds, 'app_starts_halb.csv')
        app_starts('{"q": ["2026-11-02T19:00:00+01:00"]}', _hf, True)
        with open(_hf, 'a') as _fh:
            _fh.write('2026-11-0')
        _h1 = app_starts('{"q": ["2026-11-03T19:00:00+01:00"]}', _hf, True)
        check('APP_START_LERN_V1: nach einer halben Zeile geht der naechste Start nicht verloren', _h1 == app_starts(None, _hf, False) and len(_h1.get('q') or []) == 2, str((_h1, lese_csv(_hf))))
        check('APP_START_LERN_V1: eine Zeit ohne Zone faellt weg, kein Abbruch', app_starts('{"q": ["2026-11-02T19:00:00"]}', os.path.join(_tds, 'gibt_es_nicht.csv'), False) == {})
        _gz = os.path.join(_tds, 'gelernt_app.json')
        json.dump({'geraete': {'WM': {'quelle': 'sensor.wm_w', 'programme': {'gelernt': {'laeufe': [[x_[0].isoformat(), x_[1], 60] for x_ in _ae] + [[(_ae[3][0] + dt.timedelta(hours=7)).isoformat(), 1.0, 60]]}}}}}, open(_gz, 'w'))
        os.environ['ES_APP_STARTS'] = json.dumps(_ap)
        try:
            _hz = param_haushalt(None, D(11, 20, 10), False, True, _gz, os.path.join(_tds, 'neu4'))['geraete']['WM']
        finally:
            del os.environ['ES_APP_STARTS']
        check('APP_START_LERN_V1: der Haushalt nimmt die Starts seiner Messung; ein eigener Lauf am selben Tag zaehlt mit seiner Uhrzeit (10 Uhr)', _hz.get('von_app') == 3
              and _hz['stunden_w'][3] < 0.1 and _hz['stunden_w'][10] > 1 and _hz['ereignisse'] == 6, str(_hz))
        _sb = lambda off_, roh_=None, pf_=_gz: starts_belegt(roh_, json.dumps({'sensor.wm_w': off_, 'sensor.fremd': [x_[0].isoformat() for x_ in _ae]}), pf_)
        _se = [(_ae[3][0] + dt.timedelta(seconds=s_)).isoformat() for s_ in (-600, -181, -180, 0, 74, 75, 300)]   # so viele Sekunden nach dem Beginn des Laufs kam der Befehl
        _r = [json.loads(_sb([t_]) or '{}').get('sensor.wm_w') for t_ in _se]
        check('START_OHNE_ANTWORT_V1: ein Startbefehl ohne Bestaetigung zaehlt nur, wenn der Lauf mit ihm oder bis 3 min danach begann; davor und viel spaeter nicht',
              _r == [None, None, [_se[2]], [_se[3]], [_se[4]], None, None], str(_r))
        _r = (_sb(_se[3:4], json.dumps({'sensor.wm_w': ['a']})), _sb(_se[:1], 'roh'), _sb(['x'], 'roh'), _sb(_se[3:4], 'roh', os.path.join(_tds, 'nie.json')), starts_belegt('roh', None, _gz))
        check('START_OHNE_ANTWORT_V1: er kommt zu den bestaetigten; nichts belegt, kaputt oder ohne gelernte Laeufe -> wie ohne ihn', json.loads(_r[0]) == {'sensor.wm_w': ['a', _se[3]]} and _r[2:] == ('roh',) * 3
              and _r[1] == 'roh', str(_r))
        os.environ['ES_APP_STARTS_OFFEN'] = json.dumps({'sensor.wm_w': [_se[3], _se[0]]})
        try:
            _ho = param_haushalt(None, D(11, 20, 10), False, True, _gz, os.path.join(_tds, 'neu6'))['geraete']['WM']
        finally:
            del os.environ['ES_APP_STARTS_OFFEN']
        check('START_OHNE_ANTWORT_V1: der Haushalt rechnet mit ihm', _ho.get('von_app') == 1, str(_ho.get('von_app')))
        check('APP_START_LERN_V1: ohne Starts der App kein neues Feld', 'von_app' not in param_haushalt(None, D(11, 20, 10), False, True, _gz, os.path.join(_tds, 'neu5'))['geraete']['WM'])
        _dg, _pg = basis_anlage.dinge, basis_anlage.pruefe
        try:   # SAUNA_DING_V1
            basis_anlage.pruefe = lambda: []
            basis_anlage.dinge = lambda art=None: [{'id': 'wm', 'kennwerte': {'name': 'Waschmaschine'}, 'rollen': {}}]
            _ho = param_haushalt(None, D(11, 20, 10), False, True, _gp, os.path.join(_tds, 'neu3'))
            basis_anlage.dinge = lambda art=None: [{'id': 's', 'kennwerte': {'name': 'Sauna', 'ausser_grundlast': True}, 'rollen': {}}]
            check('SAUNA_DING_V1: ein Haus ohne Sauna fuehrt keine, mit dem Geraet ohne Zaehler schon', 'Sauna' not in _ho['geraete'] and 'Sauna' not in _ho['text'].title()
                  and sauna_da() is True, str(_ho['geraete']))
            basis_anlage.dinge = lambda art=None: []
            _s0 = sauna_da(); basis_anlage.pruefe = lambda: ['Rolle x: unbekannt']; _s1 = sauna_da()
            check('SAUNA_DING_V1: ein Standort mit Fehlern ist nie ohne Sauna (rechnet wie bisher)', _s0 is False and _s1 is True, str((_s0, _s1)))
        finally:
            basis_anlage.dinge, basis_anlage.pruefe = _dg, _pg
        check('startwerte: kaputte Datei -> Befund im Status (FEHLER, zaehlt im Gesamtstatus), nie OK (...)', _hk['status'].startswith('FEHLER: Startwerte des Standorts unbrauchbar'),
              str(_hk['status']))
    finally:
        STARTWERTE, SAUNA_SAAT, URLAUB_SAAT, STARTWERTE_HINWEIS = _sv
        shutil.rmtree(_tds, ignore_errors=True)
    check('haus: Name mit Umlaut -> Schluessel', ascii_name('Geschirrsp' + chr(252) + 'ler') == 'geschirrspuler' and ascii_name('Sauna') == 'sauna')
    a0 = Z('2026-09-24T18:00+02:00')
    r0 = [(a0, '0'), (Z('2026-09-24T18:07+02:00'), '3000'), (Z('2026-09-24T19:37+02:00'), '0')]
    vm = viertel_mittel(r0, a0, a0 + dt.timedelta(hours=2))
    check('haus: Viertelmittel -- 18:00 1,6 kW, 18:15-19:15 3,0, 19:30 1,4, 19:45 0', abs(vm[a0] - 1.6) < 1e-9 and abs(vm[Z('2026-09-24T18:30+02:00')] - 3.0) < 1e-9
          and abs(vm[Z('2026-09-24T19:30+02:00')] - 1.4) < 1e-9 and vm[Z('2026-09-24T19:45+02:00')] == 0.0, str([round(v, 2) for v in vm.values()]))
    vk = viertel_mittel([(a0, '3')], a0, a0 + dt.timedelta(minutes=30), 1000.0)
    check('haus: kW-Sensor (fak 1000) -> 3,0 kW', abs(vk[a0] - 3.0) < 1e-9)
    check('haus: Luecke -> Viertel None', viertel_mittel([(a0 + dt.timedelta(minutes=10), '500')], a0, a0 + dt.timedelta(minutes=15))[a0] is None)
    def abend(tag, h, m_, werte):
        t = Z('%sT%02d:%02d+02:00' % (tag, h, m_))
        return {t + dt.timedelta(minutes=15 * i): w for i, w in enumerate(werte)}
    rs = {}
    rs.update(abend('2026-09-24', 16, 0, [0.7, 0.5, 0.6, 3.2, 3.6, 3.5, 2.9, 3.6, 1.7, 3.3, 2.3, 3.8, 4.9, 2.4, 0.6, 0.5]))   # Sauna (gemessen)
    rs.update(abend('2026-09-02', 18, 0, [0.7, 3.6, 2.2, 2.0, 2.3, 1.9, 1.9, 1.4, 0.5, 0.5, 2.5, 2.0]))                        # kein Aufheizen
    rs.update(abend('2026-09-26', 10, 0, [0.7, 0.4, 1.9, 2.2, 1.0, 2.9, 2.6, 2.6, 3.4, 1.5, 0.6, 0.7]))                        # vormittags
    rs.update(abend('2026-08-19', 20, 0, [0.5, 1.7, 3.8, 3.6, 3.7, 1.3, 2.2, 1.5, 3.5, 1.3, 2.8, 0.6, 0.5, 0.4]))              # Sauna spaet
    rs.update(abend('2026-09-04', 17, 0, [0.5, 2.2, 2.2, 2.2, 2.2, 2.2, 2.2, 2.2, 2.2, 2.2, 0.5]))                              # 2,2 kW flach (Trocknen/Kochen)
    ss = sauna_sitzungen(rs)
    check('haus: Sauna-Suche -- 19.08. 20:30 und 24.09. 16:45, nicht 02.09. abends, nicht 26.09. vormittags, nicht 2,2 kW flach ohne Aufheizen',
          [(x[0].strftime('%d.%m %H:%M')) for x in ss] == ['19.08 20:30', '24.09 16:45'], str([(x[0].strftime('%d.%m %H:%M'), x[2], x[3]) for x in ss]))
    check('haus: Sauna 24.09. -- Ende 19:30, 6,0 kWh in 2 h, 5 Heiz-Viertel', ss and ss[-1][1].strftime('%H:%M') == '19:30' and abs(ss[-1][2] - 6.025) < 0.006 and ss[-1][3] == 5, str(ss[-1] if ss else None))
    sm = sauna_sitzungen(rs, dict(SAUNA_SUCHE, heiz_n=0, von_h=0, bis_h=24))
    check('haus: Gegenprobe -- ohne Aufheiz- und Zeitregel kommen 26.09. vormittags und der flache Block dazu (die Regeln beissen)', len(sm) >= len(ss) + 2, str(len(sm)))
    sh = sauna_sitzungen(rs, dict(SAUNA_SUCHE, heiz_n=0))
    check('haus: Gegenprobe -- ohne Aufheizregel allein kommt der flache 2,2-kW-Block dazu', len(sh) == len(ss) + 1 and any(x[0].day == 4 for x in sh), str(len(sh)))
    td6 = tempfile.mkdtemp()
    try:
        gp6 = os.path.join(td6, 'gelernt.json')
        json.dump({'stand': '2026-09-27T03:17:03+02:00', 'geraete': {
            'Waschmaschine': {'quelle': 'sensor.wm', 'programme': {'gelernt': {'laeufe': [[t.isoformat(timespec='minutes'), e, 150] for t, e in wm]}}},
            'Geschirrsp' + chr(252) + 'ler': {'quelle': 'sensor.gs', 'programme': {'gelernt': {'laeufe': [['2026-09-%02dT19:00+02:00' % d, 0.8, 100] for d in (20, 21, 23, 24, 26)]}}}}},
            open(gp6, 'w'))
        class MS:   # Messung aus einer Attrappe: Grundlast mit dem Sauna-Abend 24.09., die Plugs still
            class H:
                pass
            ha = H()
            def fak(self, e):
                return 1.0
        rg = [(t, str(w * 1000.0)) for t, w in sorted(abend('2026-09-24', 16, 0, [0.7, 0.5, 0.6, 3.2, 3.6, 3.5, 2.9, 3.6, 1.7, 3.3, 2.3, 3.8, 4.9, 2.4, 0.6, 0.5]).items())]
        glob_reihe = globals()['reihe']
        def reihe_attrappe(ha, e, a, b):
            return [(max(t, a), v) for t, v in rg if a <= t < b] if e == E_GL else [(a, '0')]
        globals()['reihe'] = reihe_attrappe
        try:
            h6 = param_haushalt(MS(), T(28, 9, 30), True, True, gp6, td6)
            z6 = lese_csv(os.path.join(td6, 'sauna.csv'))
            check('haus: erster Lauf -- Saat (3) + Suche findet 24.09. -> sauna.csv 4 Zeilen, Sauna letztes 24.09. 16:45, n 3',
                  len(z6) == 4 and z6[-1]['start'].startswith('2026-09-24T16:45') and h6['geraete']['Sauna']['letztes'].startswith('2026-09-24T16:45')
                  and h6['geraete']['Sauna']['n'] == 3 and h6['sauna_neu'] == 1 and h6['status'] == 'OK', '%d Zeilen, %s' % (len(z6), h6['status']))
            check('haus: Geraete aus dem Lerner, Umlaut-Name bekommt des Betreibers Startwert', h6['geraete']['Geschirrsp' + chr(252) + 'ler']['startwert']['alle_tage'] == 1.5
                  and h6['geraete']['Waschmaschine']['plug'] == 'sensor.wm' and h6['saison'] == 'sommer')
            h6b = param_haushalt(MS(), T(28, 9, 45), True, True, gp6, td6)
            check('haus: zweiter Lauf -- keine neue Zeile (idempotent)', h6b['sauna_neu'] == 0 and len(lese_csv(os.path.join(td6, 'sauna.csv'))) == 4)
            def reihe_buchung(ha, e, a, b):   # V13: am 24.09. war 'Hohe Last' 15:00-20:00 an -- der Abend war keine Sauna
                if e == 'input_boolean.hohe_last':
                    return [(a, 'off'), (Z('2026-09-24T15:00+02:00'), 'on'), (Z('2026-09-24T20:00+02:00'), 'off')]
                return reihe_attrappe(ha, e, a, b)
            globals()['reihe'] = reihe_buchung
            td6k = os.path.join(td6, 'k'); os.makedirs(td6k); shutil.copy2(os.path.join(td6, 'sauna.csv'), os.path.join(td6k, 'sauna.csv'))   # eigene Kopie, die Faelle danach bleiben
            h6k = param_haushalt(MS(), T(28, 10, 0), True, True, gp6, td6k)
            z6k = lese_csv(os.path.join(td6k, 'sauna.csv'))
            bak6 = [x for x in os.listdir(td6k) if x.startswith('sauna.csv.bak_') and x.endswith('_v13')]
            check('buchung: Lauf mit Schalter am 24.09. -> Zeile gueltig 0 (nicht geloescht), Sicherung da, Sauna n 2 statt 3, keine neue Zeile',
                  h6k['sauna_korrigiert'] == 1 and len(z6k) == 4 and z6k[-1]['gueltig'] == '0' and 'hohe Last' in z6k[-1]['grund'] and len(bak6) == 1
                  and h6k['geraete']['Sauna']['n'] == 2 and h6k['sauna_neu'] == 0 and h6k['status'] == 'OK', '%s . %s . %s' % (h6k['sauna_korrigiert'], z6k[-1].get('grund'), bak6))
            h6l = param_haushalt(MS(), T(28, 10, 15), True, True, gp6, td6k)
            check('buchung: zweiter Lauf -- nichts mehr zu korrigieren, keine zweite Sicherung (idempotent)', h6l['sauna_korrigiert'] == 0
                  and len([x for x in os.listdir(td6k) if x.startswith('sauna.csv.bak_')]) == 1 and len(lese_csv(os.path.join(td6k, 'sauna.csv'))) == 4)
            globals()['reihe'] = reihe_attrappe
            def reihe_kaputt(ha, e, a, b):
                raise RuntimeError('HTTP 500')
            globals()['reihe'] = reihe_kaputt
            h6c = param_haushalt(MS(), T(29, 9, 30), False, True, gp6, td6)
            check('haus: HA-Fehler in der Suche -> OK mit Hinweis, Geraete gerechnet', h6c['status'].startswith('OK (Sauna-Suche') and h6c['geraete']['Sauna']['n'] == 3)
            def reihe_standort(ha, e, a, b):   # STANDORT_FEHLER_V1 (V27): umkehren des Standorts kaputt
                raise ValueError('anlage: umkehren fehlerhaft -- x')
            globals()['reihe'] = reihe_standort
            try:
                param_haushalt(MS(), T(29, 9, 45), False, True, gp6, td6); _st27 = 'kein Fehler'
            except ValueError as x27:
                _st27 = str(x27)
            check('haus: Fehler des Standorts in der Suche (umkehren kaputt) -> der Lerner wirft (Gesamtstatus FEHLER), nie OK mit Hinweis', _st27.startswith('anlage: umkehren'), _st27)
        finally:
            globals()['reihe'] = glob_reihe
        h6d = param_haushalt(None, D(11, 20, 10), False, True, gp6, os.path.join(td6, 'neu'))
        check('haus: ohne Messung, November -> Winter-Startwerte, Saat im Speicher (nicht geschrieben)', h6d['saison'] == 'winter'
              and h6d['geraete']['Sauna']['n'] == 2 and not os.path.exists(os.path.join(td6, 'neu', 'sauna.csv')))
    finally:
        shutil.rmtree(td6, ignore_errors=True)
    # ---- V7 NACHT_HAUSHALT_V1: Haushalt gegen Haushalt ----
    nb7 = {'von': '2026-09-28T17:00+02:00', 'bis': '2026-09-29T09:00+02:00', 'netz_kwh': 0.0, 'plan_netz_kwh': 0.0,
           'plan_stand': '2026-09-28T16:51+02:00', 'plan_version': 'VERTEILER_V27', 'grundlast_kwh': 7.4, 'geraete_kwh': 0.9,
           'sauna_kwh': 0.0, 'sauna': [], 'haus_status': 'OK', 'plan_haus_kwh': 7.96, 'plan_erwartet_kwh': 0.82}
    z7 = nacht_zeile(nb7)
    check('nacht-haushalt: ohne Erwartung 7,14; gemessen minus Plan -0,56 mit, +0,26 ohne; gueltig',
          z7['datum'] == '2026-09-28' and z7['plan_ohne_kwh'] == 7.14 and z7['abw_mit_kwh'] == -0.56 and z7['abw_ohne_kwh'] == 0.26
          and z7['gueltig'] == 1 and list(z7) == KOPF_NACHT, str(z7))
    for nm7, kw7, soll7 in (('Plan V24 ohne Reihe erwartet', {'plan_erwartet_kwh': None, 'plan_version': 'VERTEILER_V24'}, 'ohne Erwartung (VERTEILER_V24'),
                            ('Grundlast unlesbar', {'grundlast_kwh': None, 'haus_status': 'FEHLER: HTTP 500'}, 'nicht gemessen (FEHLER: HTTP 500)'),
                            ('ohne Plan-Datei', {'plan_haus_kwh': None, 'plan_erwartet_kwh': None, 'plan_version': None}, 'ohne Plan-Datei')):
        g7 = nacht_zeile(dict(nb7, **kw7))
        check('nacht-haushalt: %s -> ungueltig, Grund sagt es' % nm7, g7['gueltig'] == 0 and soll7 in g7['grund'], g7['grund'])
    g7 = nacht_zeile(dict(nb7, plan_erwartet_kwh=None))
    check('nacht-haushalt: Plan ohne Erwartung -> ohne-Spalten leer (CSV-Regel), mit gerechnet', g7['plan_ohne_kwh'] == '' and g7['abw_ohne_kwh'] == ''
          and g7['abw_mit_kwh'] == -0.56, str(g7))
    s7, t7 = nacht_urteil(dict(nb7, sauna=['18:30 11,0 kWh'], haus_kwh=8.1, wp_kwh=0.0, byd_min_pct=40.0, byd_min_um='07:30',
                               d2_geliefert_kwh=0.0, d2_offline_min=0, buchung=[]))
    check('nacht-haushalt: Text -- Haushalt gegen Plan mit Erwartung, Geraete, Sauna-Abend; der AC-Bus steht nicht mehr drin',
          s7 == 'OK' and 'Haushalt 7,4 kWh (Plan 8,0, davon erwartet 0,8)' in t7 and ' . Geraete 0,9' in t7 and 'Sauna-Abend 18:30 11,0 kWh' in t7
          and ' Haus ' not in t7 and '8,1' not in t7, t7)
    t7b = nacht_urteil(dict(nb7, plan_erwartet_kwh=None, geraete_kwh=None, haus_kwh=8.1, wp_kwh=0.0, d2_geliefert_kwh=0.0, buchung=[]))[1]
    check('nacht-haushalt: Text ohne Erwartung und ohne Geraete -> nur Haushalt (Plan)', 'Haushalt 7,4 kWh (Plan 8,0) . ' in t7b and 'Geraete' not in t7b, t7b)
    td7 = tempfile.mkdtemp()
    try:
        pf7 = os.path.join(td7, 'nacht.csv')
        r71 = param_nacht(nb7, T(29, 9, 25), True, True, td7)
        check('nacht-haushalt: erster Lauf -> nacht.csv 1 Zeile, ZU WENIG (n 1)', len(lese_csv(pf7)) == 1 and r71['neu'] == 1 and r71['n'] == 1
              and r71['status'].startswith('ZU WENIG') and r71['leser'].startswith('keiner'))
        r72 = param_nacht(nb7, T(29, 9, 40), True, True, td7)
        check('nacht-haushalt: dieselbe Nacht noch einmal -> keine neue Zeile (idempotent)', r72['neu'] == 0 and len(lese_csv(pf7)) == 1)
        param_nacht(dict(nb7, von='2026-09-29T17:00+02:00', plan_erwartet_kwh=None, plan_version='VERTEILER_V24'), T(30, 9, 25), True, True, td7)
        for d7, gl7, ph7, pe7 in ((1, 8.0, 7.5, 0.0), (2, 9.0, 8.2, 1.0), (3, 6.5, 7.0, 0.0), (4, 7.2, 7.2, 0.5)):
            param_nacht(dict(nb7, von='2026-10-%02dT17:00+02:00' % d7, grundlast_kwh=gl7, plan_haus_kwh=ph7, plan_erwartet_kwh=pe7), T(29, 9, 25), True, True, td7)
        r75 = param_nacht({'status': 'FEHLER: x', 'text': 'Nachtbilanz nicht gerechnet'}, T(29, 9, 25), True, True, td7)
        check('nacht-haushalt: 6 Zeilen, 5 gueltig -> Median mit 0,0, ohne +0,5 (n 5); der FEHLER-Lauf schreibt nichts',
              len(lese_csv(pf7)) == 6 and r75['neu'] == 0 and r75['n'] == 5 and r75['status'] == 'OK' and r75['wert'] == 0.0
              and r75['ohne']['wert'] == 0.5 and r75['ohne']['n'] == 5 and '+0,0 kWh mit Erwartung, +0,5 ohne (Median, n 5)' in r75['text'],
              '%s %s %s' % (r75['wert'], r75['ohne'], r75['text']))
        # nachtbilanz am gestellten HA: echte Wege reihe/integ/Mess, Plan-Datei mit Reihe 'erwartet', Plugs aus dem Lerner
        zt7 = [(T(28, 16, 45) + dt.timedelta(minutes=15 * i)).isoformat(timespec='minutes') for i in range(192)]
        ew7 = [0.41 if z_[11:16] in ('19:00', '19:15') else 0.0 for z_ in zt7]
        json.dump({'version': 'VERTEILER_V27', 'stand': '2026-09-28T16:51+02:00', 'zeiten': zt7, 'attr': {},
                   'reihen': {'netz': [0.0] * 192, 'haushalt': [0.1 + x for x in ew7], 'erwartet': ew7, 'wp_el': [0.0] * 192}},
                  open(os.path.join(td7, 'plan_20260928_1651.json'), 'w'))
        gp7 = os.path.join(td7, 'gelernt.json')
        json.dump({'geraete': {'Geschirrsp' + chr(252) + 'ler': {'quelle': 'sensor.gs'}, 'Waschmaschine': {'quelle': 'sensor.wm'}}}, open(gp7, 'w'))
        HR7 = {E_GL: [(T(28, 12, 0), '400'), (T(28, 18, 30), '4400'), (T(28, 19, 0), '6400'), (T(28, 19, 30), '4400'), (T(28, 21, 0), '400')],
               'sensor.gs': [(T(28, 12, 0), '0'), (T(28, 19, 0), '2000'), (T(28, 19, 30), '0')]}
        class HA7:
            def __init__(self, reihen, kaputt=()):
                self.r = reihen; self.kaputt = kaputt
            def get(self, p):
                if p.startswith('/api/states/'):
                    return {'state': '0', 'attributes': {'unit_of_measurement': 'W'}}
                e = up.unquote(p.split('filter_entity_id=')[1].split('&')[0])
                if e in self.kaputt:
                    raise RuntimeError('HTTP 500')
                a_ = dt.datetime.fromisoformat(up.unquote(p.split('/api/history/period/')[1].split('?')[0]).replace('Z', '+00:00'))
                pts = [(t, v) for t, v in self.r.get(e, [])]
                vor = [x for x in pts if x[0] <= a_]; nach = [x for x in pts if x[0] > a_]
                pts = ([(a_, vor[-1][1])] if vor else []) + nach
                return [[{'last_changed': t.astimezone(UTC).isoformat(), 'state': v} for t, v in pts]] if pts else []
        nb7m = nachtbilanz(Mess(HA7(HR7)), T(29, 9, 25), td7, gp7)
        check('nacht-haushalt: gestelltes HA -- Grundlast 17,4, Geraete 1,0, Sauna-Abend 18:30 11,0 (Grundlast minus Plugs), Plan 7,22 davon 0,82',
              nb7m['grundlast_kwh'] == 17.4 and nb7m['geraete_kwh'] == 1.0 and nb7m['sauna'] == ['18:30 11,0 kWh'] and nb7m['sauna_kwh'] == 11.0
              and nb7m['plan_haus_kwh'] == 7.22 and nb7m['plan_erwartet_kwh'] == 0.82 and nb7m['plan_ohne_kwh'] == 6.4 and nb7m['abw_mit_kwh'] == 10.18
              and nb7m['abw_ohne_kwh'] == 11.0 and nb7m['haus_status'] == 'OK' and nb7m['plan_version'] == 'VERTEILER_V27' and nb7m['status'] == 'OK',
              str({k_: nb7m.get(k_) for k_ in ('grundlast_kwh', 'geraete_kwh', 'sauna', 'plan_haus_kwh', 'plan_erwartet_kwh', 'abw_mit_kwh', 'haus_status')}))
        _dn, _pn = basis_anlage.dinge, basis_anlage.pruefe
        try:   # SAUNA_DING_V1: dieselbe Nacht an einem Haus ohne Sauna
            basis_anlage.pruefe = lambda: []; basis_anlage.dinge = lambda art=None: []
            nb7o = nachtbilanz(Mess(HA7(HR7)), T(29, 9, 25), td7, gp7)
        finally:
            basis_anlage.dinge, basis_anlage.pruefe = _dn, _pn
        check('SAUNA_DING_V1: Nachtbilanz an einem Haus ohne Sauna nennt keinen Sauna-Abend, die Grundlast bleibt', nb7o['sauna'] == [] and nb7o['sauna_kwh'] == 0
              and nb7o['grundlast_kwh'] == 17.4 and nb7o['haus_status'] == 'OK', str({k_: nb7o.get(k_) for k_ in ('sauna', 'sauna_kwh', 'grundlast_kwh', 'haus_status')}))
        nb7k = nachtbilanz(Mess(HA7(HR7, kaputt=(E_GL,))), T(29, 9, 25), td7, gp7)
        check('nacht-haushalt: Grundlast-Historie kaputt -> haus_status FEHLER, die Nachtbilanz rechnet weiter (Netz, Plan)',
              nb7k['grundlast_kwh'] is None and nb7k['haus_status'].startswith('FEHLER: HTTP 500') and nb7k['status'] == 'OK'
              and nb7k['plan_haus_kwh'] == 7.22 and nb7k['abw_mit_kwh'] is None, nb7k['haus_status'])
        nb7g = nachtbilanz(Mess(HA7(HR7)), T(29, 9, 25), td7, os.path.join(td7, 'fehlt.json'))
        check('nacht-haushalt: Lerner-Datei fehlt -> haus_status FEHLER, kein Absturz', nb7g['haus_status'].startswith('FEHLER') and nb7g['status'] == 'OK')
    finally:
        shutil.rmtree(td7, ignore_errors=True)
    # ---- V8 PROFILE_V1 (Faelle aus dem Selbsttest von profil_lerner.py, unveraendert) ----
    import io as _io
    d8 = tempfile.mkdtemp()
    try:
        c8 = os.path.join(d8, 'configs')
        open(c8, 'w').write('[default]\n  url = "http://x:8086"\n  token = "t"\n  org = "ha"\n  active = true\n[alt]\n  url = "u"\n')
        check('profile: Influx-Block, genau ein aktiver -> gelesen', pl_influx_cfg(c8)['org'] == 'ha')
        open(c8, 'a').write('[zwei]\n url = "u"\n token = "t"\n org = "o"\n active = true\n')
        try:
            pl_influx_cfg(c8); check('profile: zwei aktive Bloecke muessen abbrechen', False)
        except RuntimeError as e8:
            check('profile: zwei aktive Bloecke -> Fehler mit Grund', '2 aktive' in str(e8), str(e8))
        cv = ('#datatype,string,long,dateTime:RFC3339,double\n,result,table,_time,_value\n'
              ',_result,0,2026-09-20T10:01:00Z,1500\n,_result,0,2026-09-20T10:00:00Z,\n\n'
              ',result,table,_time,_value\n,_result,1,2026-09-20T10:02:00Z,12.5\n')
        s8 = pl_csv_lesen(cv)
        check('profile: CSV, zwei Tabellen, Annotation, leerer Wert', len(s8) == 3 and s8[0][1] is None and s8[1][1] == 1500.0 and s8[2][1] == 12.5)
        t0 = 1790000000.0
        w8 = [0.5] * 30 + [2000.0] * 10 + [5.0] * 12 + [100.0] * 60 + [0.5] * 30 + [1800.0] * 20 + [0.5] * 30 + [500.0] * 5 + \
            [0.5] * 30 + [25.0] * 600 + [0.5] * 10
        serie8 = [(t0 + 60 * (i + 1), x) for i, x in enumerate(w8)]
        lf8 = pl_laeufe(serie8)
        e1 = (2000 * 10 + 5 * 12 + 100 * 60) / 60000.0
        check('profile: Pause 12 min gehoert dazu, 5-min-Zucken und 10-h-Standby fallen raus', len(lf8) == 2, str(len(lf8)))
        check('profile: Lauf 1 Energie und 82 min', abs(lf8[0]['kwh'] - e1) < 1e-9 and len(lf8[0]['minuten']) == 82, '%.4f' % lf8[0]['kwh'])
        check('profile: Lauf 1 beginnt am Anfang der ersten aktiven Minute', abs(lf8[0]['start'] - (t0 + 30 * 60)) < 1e-6)
        pr8 = pl_profil_15(lf8[0]['minuten'])
        rest8 = len(lf8[0]['minuten']) - 15 * (len(pr8) - 1)
        e_pr = sum(x * 0.25 / 1000 for x in pr8[:-1]) + pr8[-1] * 0.25 / 1000 * rest8 / 15
        check('profile: letzter Eimer anteilig -> Energie == Lauf', abs(e_pr - lf8[0]['kwh']) < 1e-9, '%.4f' % e_pr)
        lx8 = [{'kwh': k, 'start': i, 'minuten': [1]} for i, k in enumerate([0.4, 0.8, 0.85, 1.2])]
        t8, med8 = pl_typischer(lx8)
        check('profile: typischer Lauf am Median, bei Gleichstand der juengere', abs(med8 - 0.825) < 1e-9 and t8['kwh'] == 0.85, '%.2f' % t8['kwh'])
        inh8, st8 = pl_baue({'A': ('a_leistung', lf8), 'B': ('b_leistung', [])}, dt.datetime(2026, 9, 23, 3, 17).astimezone())
        check('profile: Status nennt Geraete ohne Laeufe', st8.startswith('OK: 1 Geraete, 2 Laeufe') and 'ohne Laeufe: B' in st8, st8)
        z8 = os.path.join(d8, 'g.json')
        n8, m8, gl8 = pl_schreiben(inh8, z8)
        check('profile: atomar geschrieben, zurueckgelesen', gl8 and json.load(open(z8))['geraete']['A']['programme']['gelernt']['n_messungen'] == 2)
        vp8 = os.path.join(HOME, 'verteiler.py')
        if os.path.exists(vp8):
            import importlib.util
            sp8 = importlib.util.spec_from_file_location('vt8', vp8)
            vt8 = importlib.util.module_from_spec(sp8)
            sp8.loader.exec_module(vt8)
            prl8 = vt8.profil_lesen(z8)
            check('profile: verteiler.profil_lesen liest die Datei, Energie gleich, B ohne Programm -> fehler',
                  abs(sum(prl8['A']['kwh']) - prl8['A']['energie_gemessen_kwh']) < 0.001 and prl8['B'].get('fehler'))
        else:
            print('  (verteiler.py fehlt -- Lesbarkeitsprobe uebersprungen)')
        # param_profile mit gestelltem Holen: schreibt nur mit schreiben, leere Reihe -> Fehler
        z8b = os.path.join(d8, 'g2.json')
        r8 = param_profile(False, True, pfad=z8b, holen=lambda oid: serie8, jetzt=dt.datetime(2026, 9, 29, 9, 25).astimezone())
        check('profile: ohne schreiben -> OK, nichts geschrieben', r8['status'] == 'OK' and not os.path.exists(z8b) and r8['n'] == 8, str(r8))
        r8 = param_profile(True, True, pfad=z8b, holen=lambda oid: serie8)
        check('profile: mit schreiben -> Datei da, Text nennt Bytes', r8['status'] == 'OK' and os.path.exists(z8b) and 'geschrieben' in r8['text'], r8['text'])
        try:
            param_profile(True, True, pfad=z8b, holen=lambda oid: [])
            check('profile: leere Reihe muss werfen', False)
        except RuntimeError as e8:
            check('profile: leere Reihe -> Fehler, alte Datei bleibt', 'KEINE Punkte' in str(e8) and os.path.exists(z8b), str(e8)[:60])
        # KALTSTART_MO_V1: neu = kein Eintrag in der Datei. Ohne einen Punkt kein Eintrag; wer einen Eintrag hat und keine Punkte mehr, ist FEHLER.
        _g8 = pl_geraete(); _o8 = _g8[0][1]
        z8n = os.path.join(d8, 'neu.json')
        r8n = param_profile(True, True, pfad=z8n, holen=lambda oid: [])
        check('profile: neu am Standort, kein Geraet mit Punkten -> ZU WENIG, keine Datei', str(r8n['status']).startswith('ZU WENIG')
              and not os.path.exists(z8n) and 'nicht geschrieben' in r8n['text'], str(r8n)[:120])
        r8m = param_profile(True, True, pfad=z8n, holen=lambda oid: serie8 if oid == _o8 else [])
        check('profile: ein Geraet mit Punkten, die anderen neu -> ZU WENIG, Datei nur mit dem einen Eintrag', str(r8m['status']).startswith('ZU WENIG')
              and os.path.exists(z8n) and list(json.load(open(z8n))['geraete']) == [_g8[0][0]], str(r8m)[:120])
        check('profile: danach ein neues weiter ohne Punkte -> ZU WENIG (kein Eintrag)',
              str(param_profile(False, True, pfad=z8n, holen=lambda oid: serie8 if oid == _o8 else [])['status']).startswith('ZU WENIG'))
        def _wurf8(f8):
            try:
                f8(); return 'kein Fehler'
            except Exception as e8n:
                return '%s: %s' % (type(e8n).__name__, e8n)
        _st8 = _wurf8(lambda: param_profile(False, True, pfad=z8n, holen=lambda oid: []))
        check('profile: das Geraet mit Eintrag ohne Punkte -> FEHLER (tote Quelle, wie vorher)', 'KEINE Punkte' in _st8 and _o8 in _st8, _st8[:80])
        # Ablauf des Zweitpruefers: Tag 1 Lauf, Tag 2 nur Standby (Eintrag ohne Programm), Tag 3 keine Punkte -> FEHLER
        z8s = os.path.join(d8, 'stirbt.json'); _sb8 = [(t0 + 60 * (i + 1), 0.5) for i in range(600)]
        r8s1 = param_profile(True, True, pfad=z8s, holen=lambda oid: serie8)
        r8s2 = param_profile(True, True, pfad=z8s, holen=lambda oid: _sb8 if oid == _o8 else serie8)
        _e8 = json.load(open(z8s))['geraete'][_g8[0][0]]
        _st8s = _wurf8(lambda: param_profile(True, True, pfad=z8s, holen=lambda oid: [] if oid == _o8 else serie8))
        check('profile: Tag 1 Lauf, Tag 2 nur Standby (Eintrag ohne Programm), Tag 3 keine Punkte -> FEHLER', r8s1['status'] == 'OK' and r8s2['status'] == 'OK'
              and not _e8.get('programme') and 'KEINE Punkte' in _st8s, (r8s2['status'], _st8s[:60]))
        open(z8s, 'w').write('kaputt')
        _st8k = _wurf8(lambda: param_profile(False, True, pfad=z8s, holen=lambda oid: []))
        check('profile: unlesbare Datei und keine Punkte -> FEHLER (nie still neu)', 'KEINE Punkte' in _st8k, _st8k[:60])
        def _holen_wirft(oid):
            raise ur.URLError('Influx nicht erreichbar')
        _st8w = _wurf8(lambda: param_profile(False, True, pfad=os.path.join(d8, 'nie.json'), holen=_holen_wirft))
        check('profile: Influx-Fehler (holen wirft) -> FEHLER, nie ZU WENIG', 'URLError' in _st8w, _st8w[:60])
        h8n = param_haushalt(None, dt.datetime(2026, 9, 29, 9, 25).astimezone(), False, True, os.path.join(d8, 'fehlt.json'), d8)
        check('haushalt: ohne Datei des Profil-Lerners -> ZU WENIG, keine Geraete, wirft nicht', str(h8n['status']).startswith('ZU WENIG') and h8n['geraete'] == {}, str(h8n)[:100])
        check('profile: Datei reines ASCII', all(ord(ch) < 128 for ch in open(os.path.abspath(__file__), encoding='utf-8').read()))
    finally:
        shutil.rmtree(d8, ignore_errors=True)
    # M12_NACHT_V1: Zeitumstellung -- Fenster ueber die Wanduhr, Integral und Viertel in echter Zeit
    I = dt.datetime.fromisoformat; d = dt.timedelta
    a25, b25 = nacht_fenster(I('2026-10-25T09:25:00+01:00'))
    check('m12: Nacht 24./25.10. 17:00 Sommer- bis 09:00 Winterzeit, 17 h', a25.isoformat() == '2026-10-24T17:00:00+02:00'
          and b25.isoformat() == '2026-10-25T09:00:00+01:00' and b25 - a25 == d(hours=17), '%s %s' % (a25, b25))
    a25z, b25z = nacht_fenster(dt.datetime(2026, 10, 25, 9, 25, tzinfo=TZ))
    check('m12: dieselbe Nacht aus einer ZoneInfo-Zeit', (a25z, b25z) == (a25, b25) and b25z - a25z == d(hours=17))
    a28, b28 = nacht_fenster(I('2027-03-28T09:25:00+02:00'))
    check('m12: Nacht 27./28.03. 17:00 Winter- bis 09:00 Sommerzeit, 15 h', a28.isoformat() == '2027-03-27T17:00:00+01:00' and b28 - a28 == d(hours=15))
    a06, b06 = nacht_fenster(I('2026-10-06T09:25:00+02:00'))
    check('m12: gewoehnliche Nacht 16 h wie bisher', a06.isoformat() == '2026-10-05T17:00:00+02:00' and b06.isoformat() == '2026-10-06T09:00:00+02:00')
    check('m12: vor 09:15 -> die Nacht davor', nacht_ende(I('2026-10-25T09:05:00+01:00')).isoformat() == '2026-10-24T09:00:00+02:00')
    ef25 = fest(wand(dt.date(2026, 10, 24), 23) + d(hours=6)); hk25 = fest(wand(dt.date(2026, 10, 24), 22) + d(hours=8))
    check('m12: ef 23:00 + 6 h echt -> 04:00 Winterzeit, hk 22:00 + 8 h -> 05:00', ef25.isoformat() == '2026-10-25T04:00:00+01:00'
          and hk25.isoformat() == '2026-10-25T05:00:00+01:00')
    class HAz:
        def get(self, p_):
            u0 = dt.datetime(2026, 10, 24, 15, 0, tzinfo=UTC)
            return [[{'last_changed': (u0 + d(minutes=10 * i)).isoformat(), 'state': '1000'} for i in range(17 * 6)]]
    rz = reihe(HAz(), 'sensor.x', a25, b25)
    check('m12: 1000 W ueber die Nacht der Umstellung = 17,0 kWh', abs(integ(rz, a25, b25, 1.0) - 17.0) < 1e-9, '%.4f' % integ(rz, a25, b25, 1.0))
    rw = [(t_.astimezone(TZ), v_) for t_, v_ in rz]
    check('m12: Gegenprobe beisst -- dieselbe Reihe in ZoneInfo (bis V10) zaehlt 16,0 kWh', abs(integ(rw, a25.astimezone(TZ), b25.astimezone(TZ), 1.0) - 16.0) < 1e-9)
    check('m12: die Stufen der Reihe steigen streng in echter Zeit', all(y[0] - x[0] == d(minutes=10) for x, y in zip(rz, rz[1:])))
    va, vb = I('2026-10-25T01:00:00+02:00'), I('2026-10-25T04:00:00+01:00')
    vm = viertel_mittel([(fest(va + d(minutes=5 * i)), '2000') for i in range(48)], va, vb)
    ks = sorted(vm)
    check('m12: Viertel 01:00-04:00 am 25.10. -> 16 (4 h echt), 02 Uhr achtmal, je 2,0 kW', len(ks) == 16 and [k_.hour for k_ in ks] == [1] * 4 + [2] * 8 + [3] * 4
          and all(abs(vm[k_] - 2.0) < 1e-9 for k_ in ks), str([k_.hour for k_ in ks]))
    vm28 = viertel_mittel([(fest(I('2027-03-28T01:00:00+01:00') + d(minutes=5 * i)), '2000') for i in range(24)], I('2027-03-28T01:00:00+01:00'), I('2027-03-28T04:00:00+02:00'))
    check('m12: Viertel 01:00-04:00 am 28.03. -> 8 (2 h echt), 02 Uhr fehlt', [k_.hour for k_ in sorted(vm28)] == [1] * 4 + [3] * 4)
    # ---- V13 BUCHUNG_WAHR_V1 + LAST_NACHLAUF_V1 ----
    Tb = lambda dd, h, mi=0: fest(dt.datetime(2026, 10, dd, h, mi, tzinfo=TZ))
    fw9 = [(Tb(9, 10, 2), Tb(9, 19, 30))]   # Fr: Schalter an 10:02 (Fenster 16:00-19:30), aus 19:30
    s9 = [(Tb(9, 15, 30), Tb(9, 18, 30), 8.55, 5, 6.81)]
    b9, v9 = hl_filter(s9, fw9)
    check('buchung: 09.10. 15:30-18:30 liegt im Schalterfenster -> keine Sauna', b9 == [] and len(v9) == 1, str(v9))
    fw10 = [(Tb(9, 18, 45), Tb(10, 15, 0))]   # Sa: Hohe Last 2 bis 15:00, die Last lief bis 19:30 weiter
    s10 = [(Tb(10, 15, 15), Tb(10, 18, 15), 9.0, 5, 4.4), (Tb(10, 18, 15), Tb(10, 19, 30), 5.0, 3, 5.2)]
    b10, v10 = hl_filter(s10, fw10)
    check('buchung: 10.10. 15:15 (15 min nach dem Aus) und die Folgesitzung 18:15 am Stueck -> beide hohe Last', b10 == [] and len(v10) == 2, str([x[0] for x in v10]))
    s11 = [(Tb(10, 16, 30), Tb(10, 19, 0), 5.5, 4, 4.0)]
    check('buchung: Gegenprobe -- 1,5 h nach dem Aus und ohne Kette -> bleibt Sauna', hl_filter(s11, fw10)[0] == s11)
    check('buchung: Gegenprobe -- ohne Schalterfenster bleibt alles (wie V12)', hl_filter(s9 + s10, []) == (sorted(s9 + s10, key=lambda x: x[0]), []))
    z13 = [{'datum': '2026-09-24', 'start': '2026-09-24T16:45+02:00', 'ende': '2026-09-24T19:30+02:00', 'quelle': 'Grundlast minus Plugs', 'gueltig': '1', 'grund': 'OK'},
           {'datum': '2026-10-09', 'start': '2026-10-09T15:30+02:00', 'ende': '2026-10-09T18:30+02:00', 'quelle': 'Grundlast minus Plugs', 'gueltig': '1', 'grund': 'OK'},
           {'datum': '2026-08-19', 'start': '2026-08-19T20:30+02:00', 'ende': '2026-08-19T22:45+02:00', 'quelle': 'Influx-Rueckblick 27.09.', 'gueltig': '1', 'grund': 'OK'}]
    zk, nk = sauna_korrektur(z13, fw9, Tb(9, 0))
    check('buchung: Korrektur -- 09.10. gueltig 0 mit Grund, 24.09. und die Saat unberuehrt, nichts geloescht', nk == 1 and len(zk) == 3 and zk[1]['gueltig'] == '0'
          and 'hohe Last' in zk[1]['grund'] and zk[0]['gueltig'] == '1' and zk[2] == z13[2] and z13[1]['gueltig'] == '1', str(zk[1]))
    check('buchung: Korrektur nur ab dem Stichtag (Recorder-Fenster)', sauna_korrektur(z13, fw9, Tb(10, 0))[1] == 0)
    class HAb:
        def __init__(s, st): s.st = st
        def get(s, pf):
            if pf.startswith('/api/states/'): raise RuntimeError('HTTP 404')   # VORHABEN_V1: den Sensor gibt es hier nicht
            e = up.unquote(pf.split('filter_entity_id=')[1].split('&')[0])
            return [[{'last_changed': t.astimezone(UTC).isoformat(), 'state': v} for t, v in s.st.get(e, [])]] if e in s.st else []
    class Mb:
        def __init__(s, st): s.ha = HAb(st)
    mb = Mb({'input_boolean.hohe_last': [(Tb(9, 8, 0), 'off'), (Tb(9, 10, 2), 'on'), (Tb(9, 19, 30), 'off')],
             'input_boolean.hohe_last_2': [(Tb(9, 8, 0), 'off'), (Tb(9, 18, 45), 'on')]})
    fwh = hl_fenster(mb, Tb(9, 8, 0), Tb(10, 12, 0))
    check('buchung: Fenster aus dem HA-Verlauf -- Schalter 1 an/aus, Schalter 2 noch an bis zum Ende', fwh == [(Tb(9, 10, 2), Tb(9, 19, 30)), (Tb(9, 18, 45), Tb(10, 12, 0))], str(fwh))
    nb13 = {'von': '2026-10-09T17:00', 'bis': '2026-10-10T09:00', 'netz_kwh': 6.6, 'plan_netz_kwh': 9.2, 'd2_geliefert_kwh': 0.48, 'sauna': [], 'hohe_last': ['15:30 8,6 kWh']}
    check('buchung: Nachtbilanz-Text sagt hohe Last statt Sauna-Abend', 'hohe Last 15:30 8,6 kWh' in nacht_urteil(nb13)[1] and 'Sauna-Abend' not in nacht_urteil(nb13)[1], nacht_urteil(nb13)[1])
    # LAST_NACHLAUF_V1: 60 Tage Grundlast 400 W, zwoelf Episoden je 2 h mit +3 kW -> r(h) = (8 - h) / 8
    t0n = int(dt.datetime(2026, 8, 11, 0, 0, tzinfo=TZ).timestamp())
    ser = [(t0n + i * 900, 400.0) for i in range(60 * 96)]
    for ep in range(12):
        i0 = (ep * 5 + 2) * 96 + 70   # jeder fuenfte Tag ab 17:30
        for k_ in range(8):
            ser[i0 + k_] = (ser[i0 + k_][0], 3400.0)
    rn = nachlauf_rechnen(ser)
    soll = [1.0] + [round(max(0.0, (8 - h) / 8.0), 4) for h in range(1, 16)]
    check('nachlauf: Rechteck 2 h -> r(h) = (8-h)/8, 96 Faelle, 12 Episoden, OK', rn['status'] == 'OK' and rn['n'] == 96 and rn['episoden'] == 12
          and all(abs(a_ - b_) < 1e-9 for a_, b_ in zip(rn['wert'], soll)), '%s . %s' % (rn['wert'][:9], rn['text']))
    rn9 = nachlauf_rechnen([x for x in ser if not (x[0] >= t0n + 37 * 96 * 900)])
    check('nachlauf: 7 Episoden -> ZU WENIG, kein Wert (der Verteiler nimmt den Rueckfall)', rn9['wert'] is None and rn9['status'].startswith('ZU WENIG'), rn9['status'])
    serb = [(t, w + (2000.0 if dt.datetime.fromtimestamp(t, TZ).hour == 18 else 0.0)) for t, w in ser]
    rnb = nachlauf_rechnen(serb)
    check('nachlauf: jeden Tag 18-19 Uhr 2 kW mehr ist Profil, kein Ueberschuss (Median je Ortsviertel) -> dieselben 12 Episoden',
          rnb['episoden'] == 12 and rnb['status'] == 'OK', '%s . %s' % (rnb['episoden'], rnb['status']))
    rnl = nachlauf_rechnen([(t, (None if (t - t0n) // 900 % 96 == 72 else w)) for t, w in ser])
    check('nachlauf: Luecken zaehlen nicht (None), kein Absturz', rnl['status'] == 'OK' and rnl['wert'][0] == 1.0, rnl['text'])
    check('nachlauf: leere Reihe -> ZU WENIG', nachlauf_rechnen([])['status'].startswith('ZU WENIG'))
    pn = param_nachlauf(False, True, holen=lambda c: ser)
    check('nachlauf: Parameter ueber den Abruf-Haken wie im Lauf', pn['status'] == 'OK' and pn['wert'] == rn['wert'])
    selftest_nachlauf_rolle(check, ser, rn, t0n)   # NACHLAUF_ROLLE_V1
    selftest_schatten_post(check)                   # SCHATTEN_KEIN_POST_V1
    selftest_melden_post(check)                     # MELDEN_APP_V1
    # ---- V14 LERN_BUCHUNG_V1 ----
    I14 = lambda x: dt.datetime.fromisoformat(x)
    alt14 = [{'an': '2026-10-08T18:50:00+02:00', 'aus': '2026-10-09T09:00:00+02:00', 'schalter': 'input_boolean.hohe_last_2', 'quelle': 'HA-Verlauf'}]
    neu14 = [(I14('2026-10-08T18:50:00+02:00'), I14('2026-10-10T15:00:00+02:00'), 'input_boolean.hohe_last_2'),
             (I14('2026-10-09T10:02:00+02:00'), I14('2026-10-09T19:30:00+02:00'), 'input_boolean.hohe_last')]
    m14 = buchung_merken(neu14, alt14)
    check('lernbuchung: merken -- offenes Fenster bekommt das spaetere Ende, neues kommt dazu, nichts faellt weg',
          len(m14) == 2 and m14[0]['aus'] == '2026-10-10T15:00:00+02:00' and m14[1]['schalter'] == 'input_boolean.hohe_last' and alt14[0]['aus'] == '2026-10-09T09:00:00+02:00', str(m14))
    check('lernbuchung: merken -- ein frueheres Ende ueberschreibt nicht', buchung_merken([(neu14[0][0], I14('2026-10-09T08:00:00+02:00'), neu14[0][2])], m14)[0]['aus'] == '2026-10-10T15:00:00+02:00')
    check('lernbuchung: merken -- ohne Neues bleiben die Zeilen gleich', buchung_merken([], m14) == m14)
    f14 = buchung_fenster(m14 + [{'an': 'kaputt', 'aus': '2026-10-01T00:00:00+02:00'}, {'an': '2026-10-02T10:00:00+02:00', 'aus': '2026-10-02T09:00:00+02:00'}])
    check('lernbuchung: Fenster -- unlesbare und verdrehte Zeilen fallen weg', f14 == [(I14('2026-10-08T18:50:00+02:00'), I14('2026-10-10T15:00:00+02:00')),
          (I14('2026-10-09T10:02:00+02:00'), I14('2026-10-09T19:30:00+02:00'))], str(f14))
    td14 = tempfile.mkdtemp(); pb = os.path.join(td14, 'buchung.csv')
    try:
        mb14 = Mb({'input_boolean.hohe_last': [(Tb(9, 8, 0), 'off'), (Tb(9, 10, 2), 'on'), (Tb(9, 19, 30), 'off')],
                   'input_boolean.hohe_last_2': [(Tb(9, 8, 0), 'off'), (Tb(9, 18, 45), 'on')]})
        r1 = param_buchung(mb14, Tb(10, 12, 0), True, True, pfad=pb)
        z1 = lese_csv(pb)
        check('lernbuchung: Datei -- zwei Fenster aus dem Verlauf, Schalter 2 offen bis jetzt', r1['n'] == 2 and r1['neu'] == 2 and len(z1) == 2
              and z1[1]['aus'] == Tb(10, 12, 0).isoformat(timespec='seconds') and r1['status'] == 'OK', str(z1))
        mb14.ha.st['input_boolean.hohe_last_2'] = [(Tb(9, 8, 0), 'off'), (Tb(9, 18, 45), 'on'), (Tb(10, 15, 0), 'off')]
        r2 = param_buchung(mb14, Tb(11, 9, 25), True, True, pfad=pb)
        z2 = lese_csv(pb)
        check('lernbuchung: naechster Lauf -- das offene Fenster endet 15:00, keine Zeile doppelt', r2['neu'] == 0 and len(z2) == 2
              and z2[1]['aus'] == Tb(10, 15, 0).isoformat(timespec='seconds'), str(z2))
        class HAx:
            def get(s_, pf): raise RuntimeError('HTTP 502')
        class Mx:
            ha = HAx()
        r3 = param_buchung(Mx(), Tb(11, 9, 25), True, True, pfad=pb)
        check('lernbuchung: HA weg -> die Datei allein, Hinweis, kein FEHLER', r3['n'] == 2 and r3['status'].startswith('OK (HA-Verlauf unlesbar') and lese_csv(pb) == z2, r3['status'])
        class HAv:   # VORHABEN_V1
            def __init__(s_, at): s_.at = at
            def get(s_, pf):
                if pf != '/api/states/' + E_VORHABEN or s_.at is None: raise RuntimeError('HTTP 404')
                return {'state': '1', 'attributes': s_.at}
        class Mv:
            def __init__(s_, at): s_.ha = HAv(at)
        x_ = lambda a_, b_: {'ab': a_.timestamp(), 'bis': b_.timestamp(), 'kw': 5.0}
        vf_ = lambda at: vorhaben_fenster(Mv(at), Tb(1, 0), Tb(11, 9, 25))
        fv_ = vf_({'vergangen': [x_(Tb(8, 12), Tb(8, 14))], 'eintraege': [x_(Tb(11, 8), Tb(11, 12)), x_(Tb(12, 8), Tb(12, 12)), {'ab': 'x'}, None]})
        check('vorhaben: Vergangenes ganz, Laufendes bis jetzt, Kuenftiges und Kaputtes nicht; ohne Sensor nichts', [(v_[0], v_[1]) for v_ in fv_] == [(Tb(8, 12), Tb(8, 14)), (Tb(11, 8), Tb(11, 9, 25))]
              and vf_(None) == [] and vf_({}) == [], str(fv_))
        pv_ = os.path.join(td14, 'v.csv')
        rv_ = [param_buchung(Mv({'eintraege': [x_(Tb(11, 8), Tb(11, 12))], 'vergangen': []}), t_, True, True, pfad=pv_) for t_ in (Tb(11, 9, 25), Tb(11, 10))]
        rv_.append(param_buchung(Mv({'eintraege': [], 'vergangen': [x_(Tb(11, 8), Tb(11, 11))]}), Tb(11, 12), True, True, pfad=pv_))
        check('vorhaben: in der Datei bleibt ein Fenster und folgt dem Ende, auch ohne die Helfer', [z_['n'] for z_ in rv_] == [1, 1, 1] and [z_['fenster'][0][1] for z_ in rv_] == [Tb(11, 9, 25), Tb(11, 10), Tb(11, 11)], str(rv_))
        r4 = param_buchung(mb14, Tb(11, 9, 25), False, True, pfad=os.path.join(td14, 'nie.csv'))
        check('lernbuchung: ohne schreiben keine Datei, die Fenster trotzdem', r4['n'] == 2 and not os.path.exists(os.path.join(td14, 'nie.csv')))
    finally:
        shutil.rmtree(td14, ignore_errors=True)
    # Nachlauf: ein 6-h-Block angemeldeter Last darf die Reihe nicht veraendern
    i6 = 30 * 96 + 36   # Tag 30, 09:00
    ser6 = list(ser)
    for k_ in range(24):
        ser6[i6 + k_] = (ser6[i6 + k_][0], 4900.0)
    fw6 = [(dt.datetime.fromtimestamp(ser6[i6][0], TZ), dt.datetime.fromtimestamp(ser6[i6 + 24][0], TZ))]
    rn6 = nachlauf_rechnen(ser6)
    check('lernbuchung: Gegenprobe -- ohne Maske verschiebt der Block die Reihe (13 Episoden, 4 h hoeher)', rn6['episoden'] == 13 and rn6['wert'][15] > rn['wert'][15], '%s . %s' % (rn6['episoden'], rn6['wert'][15]))
    sm6, nm6 = nl_maskieren(ser6, fw6)
    rm6 = nachlauf_rechnen(sm6)
    check('lernbuchung: mit Maske -- 24 Viertel None, Reihe wie ohne den Block', nm6 == 24 and rm6['wert'] == rn['wert'] and rm6['episoden'] == 12, '%s . %s' % (nm6, rm6['text']))
    pn6 = param_nachlauf(False, True, holen=lambda c: ser6, fenster=fw6)
    check('lernbuchung: Parameter mit Fenstern -- Wert wie ohne Block, Text nennt die Viertel', pn6['wert'] == rn['wert'] and 'ohne 24 Viertel angemeldeter Last' in pn6['text'], pn6['text'])
    check('lernbuchung: ohne Fenster wie V13', param_nachlauf(False, True, holen=lambda c: ser)['wert'] == rn['wert'])
    # Nachtbilanz: die Last lief aus der Anmeldung heraus weiter -> hohe Last, nicht Sauna
    a10 = Tb(10, 17, 0); r10 = {}
    k_ = Tb(10, 11, 0)
    while k_ < Tb(11, 9, 0):
        r10[k_] = 3.5 if Tb(10, 9, 0) <= k_ < Tb(10, 19, 30) else 0.4
        k_ += dt.timedelta(minutes=15)
    fw10n = [(Tb(10, 9, 0), Tb(10, 15, 0))]
    s10n, v10n = nacht_sitzungen(r10, fw10n, a10)
    check('lernbuchung: Nacht 10.10. -- 17:00 aus der Kette = hohe Last, kein Sauna-Abend', s10n == [] and len(v10n) == 1 and v10n[0][0] == a10, '%s . %s' % (s10n, [x[0] for x in v10n]))
    s10m, v10m = nacht_sitzungen({k: v for k, v in r10.items() if k >= a10}, fw10n, a10)
    check('lernbuchung: Gegenprobe -- nur ab 17:00 gesucht (V13) waere es Sauna', len(s10m) == 1 and v10m == [], '%s . %s' % ([x[0] for x in s10m], v10m))
    r10s = {k: (5.0 if Tb(10, 19, 0) <= k < Tb(10, 21, 0) else 0.4) for k in r10}
    check('lernbuchung: Gegenprobe -- eine echte Sauna spaet am Abend bleibt Sauna', len(nacht_sitzungen(r10s, fw10n, a10)[0]) == 1)
    # ---- V16 HINWEIS_KLARTEXT_V1 ----
    nb16 = {'status': 'PRUEFEN: Netz 7,2 kWh ueber dem Plan', 'netz_kwh': 12.0, 'plan_netz_kwh': 4.8, 'grundlast_kwh': 15.4, 'plan_haus_kwh': 10.4,
            'hohe_last': ['17:30 7,1 kWh'], 'sauna': []}
    h16 = kern_hinweis([('entlade_faktor', 'OK'), ('nacht', nb16['status']), ('lauf', 'OK')], nb16)
    check('hinweis: der Fall 11.10. als ein Satz', h16 == 'Letzte Nacht 7,2 kWh mehr Netz als geplant (12,0 statt 4,8 kWh) \u2013 Last ab 17:30, 7,1 kWh', h16.encode('ascii', 'replace').decode())
    check('hinweis: alles OK -> leer', kern_hinweis([('nacht', 'OK'), ('lauf', 'OK')], dict(nb16, status='OK')) == '')
    h16b = kern_hinweis([('nacht', 'PRUEFEN: x'), ('lauf', 'PRUEFEN: Stopp vor Satt am Ziel 13:56'), ('last_nachlauf', 'FEHLER: Influx 500')],
                        dict(nb16, status='PRUEFEN: x', hohe_last=[], grundlast_kwh=16.0, plan_haus_kwh=10.0))
    check('hinweis: ohne Anmeldung das Haus, der Lauf und ein Fehler mit deutschem Namen, ohne PRUEFEN und ohne Teilnamen',
          'Haus 6,0 kWh \u00fcber dem Plan' in h16b and 'WP-Lauf vor dem Satt-Punkt beendet (13:56)' in h16b and 'Nachlauf: FEHLER' in h16b
          and 'PRUEFEN' not in h16b and 'last_nachlauf' not in h16b, h16b.encode('ascii', 'replace').decode())
    check('hinweis: Gegenprobe -- der alte Text haette PRUEFEN und den Teilnamen', 'PRUEFEN' in gesamt_status([('nacht', nb16['status'])]) and 'nacht' in gesamt_status([('nacht', nb16['status'])]))
    # ---- V15 BUCHUNG_AB_V1 ----
    dz = lambda dd, h, mi=0: '2026-10-%02d %02d:%02d:00' % (dd, h, mi)
    check('ab: input_datetime-Zustand -> Ortszeit, Unsinn -> None', hl_zeit(dz(9, 16)) == Tb(9, 16) and hl_zeit('unknown') is None and hl_zeit(None) is None, str(hl_zeit(dz(9, 16))))
    rab1 = [(Tb(8, 12), dz(8, 16)), (Tb(8, 18, 10), dz(9, 16))]; rbis1 = [(Tb(8, 12), dz(8, 19)), (Tb(8, 18, 10), dz(9, 19, 30))]
    check('ab: live 11.10. -- Schalter Do 18:17 bis Fr 19:30, angemeldet Fr 16:00-19:30 -> Fr 16:00-19:30',
          hl_wirksam(Tb(8, 18, 17), Tb(9, 19, 30), rab1, rbis1) == (Tb(9, 16), Tb(9, 19, 30), 'ab/bis'), str(hl_wirksam(Tb(8, 18, 17), Tb(9, 19, 30), rab1, rbis1)))
    check('ab: ab/bis unlesbar -> Schalterfenster wie V14', hl_wirksam(Tb(8, 18, 17), Tb(9, 19, 30), [], None) == (Tb(8, 18, 17), Tb(9, 19, 30), 'Schalter')
          and hl_wirksam(Tb(8, 18, 17), Tb(9, 19, 30), [(Tb(8, 12), 'unknown')], rbis1)[2] == 'Schalter')
    check('ab: Schalter vor dem ab wieder aus -> nie wirksam (None)', hl_wirksam(Tb(8, 18, 17), Tb(9, 8), rab1, rbis1) is None)
    rbis2 = rbis1 + [(Tb(9, 18), dz(9, 21))]
    check('ab: bis waehrend der Anmeldung verlaengert -> der Wert kurz vor dem Aus', hl_wirksam(Tb(8, 18, 17), Tb(9, 21), rab1, rbis2) == (Tb(9, 16), Tb(9, 21), 'ab/bis'))
    st15 = {'input_boolean.hohe_last': [(Tb(8, 12), 'off'), (Tb(8, 18, 17), 'on'), (Tb(9, 19, 30), 'off')],
            'input_boolean.hohe_last_2': [(Tb(8, 12), 'off'), (Tb(8, 18, 49), 'on'), (Tb(10, 15), 'off')],
            'input_datetime.hohe_last_ab': rab1, 'input_datetime.hohe_last_bis': rbis1,
            'input_datetime.hohe_last_2_ab': [(Tb(8, 12), dz(8, 9)), (Tb(8, 18, 45), dz(10, 9))],
            'input_datetime.hohe_last_2_bis': [(Tb(8, 12), dz(8, 12)), (Tb(8, 18, 45), dz(10, 15))]}
    m15 = Mb(st15)
    f15 = hl_fenster(m15, Tb(8, 12), Tb(11, 11))
    check('ab: Fenster aus dem Verlauf -- Fr 16:00-19:30 und Sa 09:00-15:00 (9,5 h statt 66 h)', f15 == [(Tb(9, 16), Tb(9, 19, 30)), (Tb(10, 9), Tb(10, 15))], str(f15))
    z14 = [{'an': Tb(8, 18, 17).isoformat(timespec='seconds'), 'aus': Tb(9, 19, 30).isoformat(timespec='seconds'), 'schalter': 'input_boolean.hohe_last', 'quelle': 'HA-Verlauf'},
           {'an': Tb(8, 18, 49).isoformat(timespec='seconds'), 'aus': Tb(10, 15).isoformat(timespec='seconds'), 'schalter': 'input_boolean.hohe_last_2', 'quelle': 'HA-Verlauf'}]
    mz = buchung_merken(hl_fenster(m15, Tb(8, 12), Tb(11, 11), mit=True), z14)
    check('ab: die zwei V14-Zeilen werden berichtigt, keine doppelt, Schluessel bleibt der Schalter',
          len(mz) == 2 and buchung_fenster(mz) == f15 and [z['schalter_an'] for z in mz] == [z14[0]['an'], z14[1]['an']]
          and all(z['quelle'] == 'HA-Verlauf (ab/bis)' for z in mz), str(mz))
    mf = buchung_merken([(Tb(8, 18, 17), Tb(9, 19, 30), 'input_boolean.hohe_last', Tb(8, 18, 17), 'Schalter')], mz)
    check('ab: ein Lesefehler an ab/bis ueberschreibt das gute Fenster nicht', mf == mz)
    check('ab: nie wirksam -> Zeile faellt weg', len(buchung_merken([(None, None, 'input_boolean.hohe_last', Tb(8, 18, 17), 'nie im Fenster')], mz)) == 1)
    td15 = tempfile.mkdtemp(); pb15 = os.path.join(td15, 'buchung.csv')
    try:
        with open(pb15, 'w', newline='') as fh:
            w_ = csv.DictWriter(fh, fieldnames=['an', 'aus', 'schalter', 'quelle']); w_.writeheader(); w_.writerows(z14)
        r15 = param_buchung(m15, Tb(11, 11), True, True, pfad=pb15, tage=4)
        z15 = lese_csv(pb15)
        check('ab: Datei im Lauf berichtigt -- 2 Fenster, 9,5 h, Kopf mit schalter_an', r15['n'] == 2 and buchung_fenster(z15) == f15 and '9,5 h' in r15['text'].replace('.', ',')
              and 'schalter_an' in z15[0], r15['text'])
        ser15 = [(int(Tb(8, 12).timestamp()) + 900 * i, 500.0) for i in range(4 * 72)]
        nm = nl_maskieren(ser15, r15['fenster'])[1]; nm14 = nl_maskieren(ser15, [(z['an'], z['aus']) for z in [{'an': _zeit(x['an']), 'aus': _zeit(x['aus'])} for x in z14]])[1]
        check('ab: Nachlauf-Maske 38 Viertel, mit den Schalterfenstern (V14, live 11.10.) 179', nm == 38 and nm14 == 179, '%d / %d' % (nm, nm14))
    finally:
        shutil.rmtree(td15, ignore_errors=True)
    zs = [{'datum': '2026-10-08', 'start': Tb(8, 20).isoformat(), 'ende': Tb(8, 22).isoformat(), 'quelle': 'Grundlast minus Plugs', 'gueltig': '0', 'grund': 'hohe Last angemeldet (BUCHUNG_WAHR_V1)'},
          {'datum': '2026-10-09', 'start': Tb(9, 15, 30).isoformat(), 'ende': Tb(9, 18, 30).isoformat(), 'quelle': 'Grundlast minus Plugs', 'gueltig': '0', 'grund': 'hohe Last angemeldet (BUCHUNG_WAHR_V1)'},
          {'datum': '2026-10-07', 'start': Tb(7, 19).isoformat(), 'ende': Tb(7, 21).isoformat(), 'quelle': 'Grundlast minus Plugs', 'gueltig': '0', 'grund': 'anderer Grund'}]
    zk15, nk15 = sauna_korrektur(zs, f15, Tb(7, 0))
    check('ab: Sauna Do 20:00 (nur im Schalterfenster) wieder gueltig, Fr 15:30 bleibt hohe Last, fremder Grund unberuehrt',
          nk15 == 1 and zk15[0]['gueltig'] == '1' and zk15[0]['grund'].startswith('OK (wieder gueltig') and zk15[1]['gueltig'] == '0' and zk15[2] == zs[2], str(zk15[0]))
    check('ab: ein zweiter Lauf aendert nichts mehr', sauna_korrektur(zk15, f15, Tb(7, 0))[1] == 0)

    # ---- V19 PUFFER_MORGEN_V1 ----
    Tp = lambda d, h, mi=0: dt.datetime(2026, 10, d, h, mi, tzinfo=TZ)
    zt19 = [(Tp(12, 16, 45) + dt.timedelta(minutes=15 * i)).isoformat() for i in range(80)]
    pu19 = [150.0 - 0.5 * i for i in range(80)]   # Stand am Ende des Viertels: 21:00 -> i 16 (20:45) = 142,0; 07:00 -> i 56 (06:45) = 122,0
    plan19 = {'stand': '2026-10-12T16:51+02:00', 'zeiten': zt19, 'reihen': {'puffer': pu19}}
    check('pm: Plan-Stand um 21:00 = Ende des Viertels 20:45 (142,0), um 07:00 122,0, ausserhalb None',
          plan_puffer_bei(plan19, Tp(12, 21)) == 142.0 and plan_puffer_bei(plan19, Tp(13, 7)) == 122.0 and plan_puffer_bei(plan19, Tp(14, 7)) is None)
    R19 = {E_DREI: [(Tp(12, 20, 55), '130.0'), (Tp(13, 6, 58), '100.0')], E_VD: [(Tp(12, 17, 15), 'off')],
           E_ABG: [(Tp(12, 12), '30.0')], E_NGP: [(Tp(12, 12), 'Aus'), (Tp(12, 23), 'Ein'), (Tp(13, 6), 'Aus')],
           E_HKP: [(Tp(12, 12), 'Ein')], E_PFL[2]: [(Tp(12, 12), '30.0'), (Tp(13, 6, 50), '28.4')], E_T24: [(Tp(13, 6), '6.2')],
           E_PFL[0]: [(Tp(12, 12), '45.0'), (Tp(13, 3), '43.0')], E_PFL[1]: [(Tp(12, 12), '38.0')]}   # PM_SCHICHT_V1: alle drei Fuehler, keine Sprungschicht
    z19 = pm_fall(plan19, R19, Tp(12, 21), Tp(13, 7))
    check('pm: Plan zieht 20,0, gemessen 30,0 -> fehl 10,0, 07:00 22,0 unter Plan, NG 420 min, Haus 600, gueltig',
          z19['plan_entnahme_kwh'] == 20.0 and z19['mess_entnahme_kwh'] == 30.0 and z19['fehl_kwh'] == 10.0 and z19['bis_unter_plan_kwh'] == 22.0
          and z19['ng_min'] == 420 and z19['haus_min'] == 600 and z19['gueltig'] == 1, str(z19))
    s19, t19 = pm_urteil(z19)
    check('pm: fehl 10 > 5 -> PRUEFEN mit Mengen und NG-Pumpe', s19 == 'PRUEFEN: die Nacht zog 10,0 kWh mehr aus dem Puffer als geplant (30,0 statt 20,0 kWh, NG-Pumpe 420 min)', s19)
    check('pm: Hinweis-Satz fuer die Front', kern_hinweis([('puffer_morgen', s19)], {}) == 'Puffer \u00fcber Nacht: die Nacht zog 10,0 kWh mehr aus dem Puffer als geplant (30,0 statt 20,0 kWh, NG-Pumpe 420 min)',
          kern_hinweis([('puffer_morgen', s19)], {}).encode('ascii', 'replace').decode())
    check('pm: Gegenprobe fehl 4,0 -> OK', pm_urteil(dict(z19, fehl_kwh=4.0))[0] == 'OK')
    check('pm: aus der CSV (Text) wie Zahlen, ohne NG -> PRUEFEN ohne NG-Zusatz', pm_urteil(dict(z19, fehl_kwh='6.5', gueltig='1', ng_min='0'))[0].endswith('statt 20,0 kWh)'))
    check('pm: Verdichter 18:30 -> nicht gewertet, Status OK (...)', pm_fall(plan19, dict(R19, **{E_VD: [(Tp(12, 17), 'off'), (Tp(12, 18, 30), 'on'), (Tp(12, 19), 'off')]}), Tp(12, 21), Tp(13, 7))['gueltig'] == 0
          and pm_urteil(pm_fall(plan19, dict(R19, **{E_VD: [(Tp(12, 18, 30), 'on')]}), Tp(12, 21), Tp(13, 7)))[0].startswith('OK (nicht gewertet: Verdichter'))
    check('pm: Verdichter aus um 17:15 (vor 18:00) -> gueltig (Gegenprobe zum Fenster)', z19['gueltig'] == 1)
    check('pm: Holz (Abgas 120 C um 02:00) -> nicht gewertet', pm_fall(plan19, dict(R19, **{E_ABG: [(Tp(12, 12), '30'), (Tp(13, 2), '120')]}), Tp(12, 21), Tp(13, 7))['grund'] == 'Holz: Abgas 120 C')
    check('pm: ohne Plan / Plan zu kurz / Dreiklang fehlt -> nicht gewertet', pm_fall(None, R19, Tp(12, 21), Tp(13, 7))['grund'] == 'ohne Plan-Datei'
          and pm_fall(dict(plan19, zeiten=zt19[:40], reihen={'puffer': pu19[:40]}), R19, Tp(12, 21), Tp(13, 7))['grund'].startswith('Plan deckt')
          and pm_fall(plan19, dict(R19, **{E_DREI: []}), Tp(12, 21), Tp(13, 7))['grund'] == 'Dreiklang unlesbar')
    check('pm: NG-Pumpe unlesbar -> nicht gewertet', pm_fall(plan19, dict(R19, **{E_NGP: [(Tp(12, 12), 'unavailable')]}), Tp(12, 21), Tp(13, 7))['grund'].startswith('Pumpe unlesbar'))
    # ---- PM_ANHEBUNG_V1 ----
    global PM_ANHEBUNG
    est_an = [(Tp(12, 12), 'off'), (Tp(13, 3), 'on'), (Tp(13, 7, 30), 'off')]   # wie 07.11.: Aufheizen 03:00 bis nach 07:00
    za = pm_fall(plan19, dict(R19, **{E_EST: est_an}), Tp(12, 21), Tp(13, 7))
    check('pm anhebung: Aufheizen 03:00-07:30 -> nicht gewertet, 240 min im Grund, Status OK (nicht gewertet: Anhebung ...)',
          za['gueltig'] == 0 and za['grund'] == 'Anhebung 240 min (Aufheizen/Estrich) -- der Plan rechnet ohne'
          and pm_urteil(za)[0].startswith('OK (nicht gewertet: Anhebung 240 min'), str(za))
    check('pm anhebung: Gegenprobe 20 min an (unter 30) -> gewertet, PRUEFEN bleibt',
          pm_fall(plan19, dict(R19, **{E_EST: [(Tp(12, 12), 'off'), (Tp(13, 6, 40), 'on')]}), Tp(12, 21), Tp(13, 7))['gueltig'] == 1)
    check('pm anhebung: Grenze genau 30 min an -> nicht gewertet (>=)',
          pm_fall(plan19, dict(R19, **{E_EST: [(Tp(12, 12), 'off'), (Tp(13, 6, 30), 'on')]}), Tp(12, 21), Tp(13, 7))['gueltig'] == 0)
    check('pm anhebung: Anhebung nur vor 21:00 (Estrich am Nachmittag) -> gewertet',
          pm_fall(plan19, dict(R19, **{E_EST: [(Tp(12, 14), 'on'), (Tp(12, 20, 50), 'off')]}), Tp(12, 21), Tp(13, 7))['gueltig'] == 1)
    check('pm anhebung: Schalter unlesbar oder Reihe fehlt -> gewertet wie V24 (die Meldung bleibt moeglich)',
          pm_fall(plan19, dict(R19, **{E_EST: [(Tp(12, 12), 'unavailable')]}), Tp(12, 21), Tp(13, 7))['gueltig'] == 1 and z19['gueltig'] == 1)
    check('pm anhebung: Holz geht vor (Grund bleibt Abgas)', pm_fall(plan19, dict(R19, **{E_EST: est_an, E_ABG: [(Tp(12, 12), '30'), (Tp(13, 2), '120')]}), Tp(12, 21), Tp(13, 7))['grund'] == 'Holz: Abgas 120 C')
    PM_ANHEBUNG = False
    try:
        check('pm anhebung: Gegenprobe Schalter aus -> gewertet wie V24', pm_fall(plan19, dict(R19, **{E_EST: est_an}), Tp(12, 21), Tp(13, 7))['gueltig'] == 1)
    finally:
        PM_ANHEBUNG = True
    check('pm anhebung: Schalter an', PM_ANHEBUNG is True)
    selftest_pm_schicht(check, plan19, R19, Tp)   # PM_SCHICHT_V1
    td19 = tempfile.mkdtemp()
    try:
        json.dump(plan19, open(os.path.join(td19, 'plan_20261012_1651.json'), 'w'))
        json.dump(dict(plan19, reihen={'puffer': [0.0] * 80}), open(os.path.join(td19, 'plan_20261012_1706.json'), 'w'))
        _gefragt19 = set()
        class _HA19:
            def get(self, pfad):
                e = up.unquote(pfad.split('filter_entity_id=')[1].split('&')[0]) if 'filter_entity_id=' in pfad else None
                _gefragt19.add(e)
                return [[{'last_changed': t.astimezone(UTC).isoformat(), 'state': v} for t, v in R19.get(e, [])]] if e else {}
        class _M19:
            ha = _HA19()
        r19 = param_puffer_morgen(_M19(), Tp(13, 9, 25), True, True, verzeichnis=td19, dirpfad=td19)
        zz19 = lese_csv(os.path.join(td19, 'puffer_morgen.csv'))
        check('pm: param -- Rueckblick 7 Naechte (06.-12.), die 12./13. aus dem 16:51-Plan (nicht 17:06) zuletzt, Status PRUEFEN aus ihr',
              r19['neu'] == 7 and len(zz19) == 7 and zz19[-1]['datum'] == '2026-10-12' and zz19[-1]['fehl_kwh'] == '10.0' and zz19[0]['datum'] == '2026-10-06'
              and zz19[0]['grund'] == 'ohne Plan-Datei' and r19['status'].startswith('PRUEFEN'), '%s %s' % (r19['status'], zz19[-1] if zz19 else '-'))
        r19b = param_puffer_morgen(_M19(), Tp(13, 12), True, True, verzeichnis=td19, dirpfad=td19)
        check('pm: zweiter Lauf am Tag -> keine neue Zeile, Status bleibt aus der Zeile', r19b['neu'] == 0 and len(lese_csv(os.path.join(td19, 'puffer_morgen.csv'))) == 7
              and r19b['status'] == r19['status'])
        check('pm: Beobachtung ab 5 Naechten, NG ab 2', r19['wert'] is None and 'ZU WENIG' in r19['beob_status'] and r19['ng']['wert'] is None)
        check('pm anhebung: param fragt den Schalter %s ab' % E_EST, E_EST in _gefragt19, str(sorted(x for x in _gefragt19 if x)))
        check('pm schicht: param fragt oben und Mitte ab (%s, %s)' % (E_PFL[0], E_PFL[1]), E_PFL[0] in _gefragt19 and E_PFL[1] in _gefragt19
              and zz19[-1]['gueltig'] == '1', str(sorted(x for x in _gefragt19 if x)))
    finally:
        shutil.rmtree(td19, ignore_errors=True)
    class _HA20:
        def get(self, pfad):
            return [[]]
    class _M20:
        ha = _HA20()
    # ---- V21 HAUS_TAG_V1 ----
    global PM_LEER
    T21 = lambda d_, h_, mi=0: fest(dt.datetime(2026, 10, d_, h_, mi, tzinfo=TZ))
    a21, b21 = T21(11, 7), T21(12, 7)
    def R21(drei=(80.0, 70.0), isg=(1000.0, 1050.0), vd=None, abg=30.0, kp=None, pumpe='Ein', ngs=14.0, ta=10.0, tp=30.0):
        v0 = a21 - dt.timedelta(hours=5)
        return {E_DREI: [(v0, str(drei[0])), (a21 + dt.timedelta(hours=1), '75.0'), (b21 - dt.timedelta(minutes=2), str(drei[1]))],
                E_ISG_W: [(v0, str(isg[0])), (a21 + dt.timedelta(hours=8), str(isg[1]))],
                E_VD: vd or [(v0, 'off')], E_ABG: [(v0, str(abg))], E_KP: kp or [(v0, '0')], E_HKP: [(v0, pumpe)],
                E_NGSOLL: [(v0, str(ngs))], E_TA: [(v0, str(ta))], **{e: [(v0, str(tp))] for e in E_PFL}}
    z21 = ht_fall(R21(), a21, b21)
    soll21 = (10.0 + 50.0 - 0.0178 * 10.0 * 24.0) / 240.0
    check('tag: 80 -> 70 kWh + ISG 50 - Steh 4,27 = 55,73 kWh / 240 Gradstunden = %.4f kW/K' % soll21,
          z21['gueltig'] == 1 and abs(z21['haus_kw_k'] - round(soll21, 4)) < 1e-4 and z21['gradstunden'] == 240.0 and z21['isg_kwh'] == 50.0
          and z21['pumpe_h'] == 24.0, str(z21))
    z21b = ht_fall(R21(drei=(79.6, 71.0), isg=(2000.0, 2057.0)), a21, b21)
    check('tag: Chronik WAERMEBEDARF 11.->12.10. (79,6 -> 71,0 + ISG 57) -> vor dem Stehverlust 65,6 kWh', abs(z21b['haus_kwh'] + z21b['steh_kwh'] - 65.6) < 0.05, str(z21b))
    check('tag: Puffer am Ende leer (14.10.: 0) / am Anfang leer -> ungueltig, die Bilanz ist gekappt',
          ht_fall(R21(drei=(59.2, 0.0)), a21, b21)['gueltig'] == 0 and ht_fall(R21(drei=(3.0, 40.0)), a21, b21)['grund'].startswith('Puffer leer'))
    vd_mittag = [(a21 - dt.timedelta(hours=5), 'off'), (T21(11, 11), 'on'), (T21(11, 15), 'off')]
    vd_frueh = [(a21 - dt.timedelta(hours=5), 'off'), (T21(12, 5), 'on'), (T21(12, 5, 30), 'off')]
    check('tag: Verdichter mittags -> gueltig (die ISG zaehlt ihn); in den 3 h vor 07:00 -> ungueltig (Gegenprobe zum Fenster)',
          ht_fall(R21(vd=vd_mittag), a21, b21)['gueltig'] == 1 and ht_fall(R21(vd=vd_frueh), a21, b21)['gueltig'] == 0)
    kp30 = [(a21 - dt.timedelta(hours=5), '0'), (T21(11, 12), '55'), (T21(11, 12, 30), '0')]
    kp120 = [(a21 - dt.timedelta(hours=5), '0'), (T21(11, 11), '70'), (T21(11, 13), '0')]
    check('tag: Kollektorpumpe 30 min -> gueltig, 120 min -> ungueltig (Solar ungezaehlt)',
          ht_fall(R21(kp=kp30), a21, b21)['gueltig'] == 1 and ht_fall(R21(kp=kp120), a21, b21)['grund'].startswith('Solarthermie 120'))
    check('tag: Kollektorpumpe unlesbar -> ungueltig', ht_fall(R21(kp=[(a21 - dt.timedelta(hours=5), 'unavailable')]), a21, b21)['grund'] == 'Kollektorpumpe unlesbar')
    check('tag: Holz / NG-Soll 22 C / Pumpe aus / ISG fehlt / ISG springt rueckwaerts -> je ungueltig',
          [ht_fall(R21(**k_), a21, b21)['gueltig'] for k_ in ({'abg': 80.0}, {'ngs': 22.0}, {'pumpe': 'Aus'}, {'isg': (None, 1050.0)}, {'isg': (1050.0, 1000.0)})] == [0, 0, 0, 0, 0])
    check('tag: mild 19 C -> zu wenig Gradstunden', ht_fall(R21(ta=19.0), a21, b21)['grund'].startswith('zu mild'))
    check('tag: Fenster 09:25 -> gestern 07 bis heute 07; 07:05 -> der Tag davor',
          ht_fenster(T21(14, 9, 25)) == (T21(13, 7), T21(14, 7)) and ht_fenster(T21(14, 7, 5)) == (T21(12, 7), T21(13, 7)))
    td21 = tempfile.mkdtemp()
    try:
        r21 = param_haus_tag(_M20(), T21(14, 9, 25), True, True, dirpfad=td21)
        check('tag: param ohne Daten -> 10 ungueltige Zeilen in haus_tag.csv, ZU WENIG, kein Wurf', r21['neu'] == 10 and r21['wert'] is None
              and len(lese_csv(os.path.join(td21, 'haus_tag.csv'))) == 10 and r21['quelle'].startswith('Tagesbilanz'))
        check('tag: zweiter Lauf -> keine neue Zeile', param_haus_tag(_M20(), T21(14, 12), True, True, dirpfad=td21)['neu'] == 0)
    finally:
        shutil.rmtree(td21, ignore_errors=True)
    # ---- V43 HEIZ_ROH_V1 ----
    zeit_ = lambda h_, d_=11: fest(dt.datetime(2026, 10, d_, 0, 0, tzinfo=TZ)) + dt.timedelta(hours=h_)
    za_, zb_ = zeit_(0), zeit_(24)
    ck_ = lambda *v_: hb_zaehler([(zeit_(h_), x_) for h_, x_ in v_], za_, zb_)
    check('heiz: Zaehler', [ck_((0, '100'), (9, 'unavailable'), (10, '103'), (20, '107.5')), ck_((0, '5'), (1, '0'), (9, '4')), ck_((0, '100'), (5, '0'), (6, '101')), ck_((3, '100'), (5, '101')), ck_(), ck_((0, 'unknown')), ck_((0, '100'), (10, '105'), (10.1, 'unavailable'))]
          == [7.5, 4.0, 1.0, None, None, None, None], [ck_((0, '100'), (5, '0'), (6, '101'))])
    lp_ = lambda *v_: [(zeit_(h_), x_) for h_, x_ in v_]
    check('heiz: Leistung je Phase als Betrag, Luecken zaehlen nicht', hb_leistung([(lp_((0, '-1000'), (12, '0')), 1.0), (lp_((0, '1'), (6, '0')), 1000.0)], za_, zb_) == (18.0, 24.0)
          and hb_leistung([(lp_((0, '100'), (10, 'unavailable'), (14, '100')), 1.0)], za_, zb_) == (2.0, 20.0) and hb_leistung([([], 1.0)], za_, zb_) == (0.0, 0.0))
    n_ = lambda *v_: [(zeit_(h_), x_) for h_, x_ in v_]
    check('heiz: ein Nebenfuehler darf kurz schweigen, nicht lange', [hb_mit(n_((0, 1.0), (3, None), (4, 2.0)), za_, zb_), hb_mit(n_((0, 1.0), (3, None), (6, 2.0)), za_, zb_), hb_mit([], za_, zb_), hb_mit(n_((5, 1.0)), za_, zb_)] == [[(1.0, 3.0), (2.0, 20.0)], None, None, None])
    class _HA43:
        ein_ = {'zaehler': ('MWh', [(0, '1'), (20, '1.02')]), 'w': ('kW', [(0, '1')]), 'oben': (None, [(0, '50'), (12, '40')]), 'unten': (None, [(0, '30')]), 'gas': (None, [(0, '30'), (8, '140'), (9, '35')]),
                'pumpe': ('%', [(0, '0'), (12, '60'), (14, '0')]), 'stab': ('W', [(0, '500')]), 'an': (None, [(0, 'off'), (9, 'on'), (13, 'off')]), 'aus': (None, [(0, 'off')]), 'fremd': ('bar', [(0, '1')]), 'tot': ('kWh', [])}
        def get(self, p_):
            e_ = p_.split('filter_entity_id=')[1].split('&')[0] if 'history' in p_ else p_.rsplit('/', 1)[1]
            if e_ == 'weg' and 'history' not in p_:
                raise ur.HTTPError(p_, 404, 'x', {}, None)
            u_, v_ = self.ein_.get(e_, (None, []))
            return [[{'last_changed': zeit_(h_).isoformat(), 'state': x_} for h_, x_ in v_]] if 'history' in p_ else {'attributes': {} if u_ is None else {'unit_of_measurement': u_}}
    class _M43:
        ha = _HA43()
    G_ = globals(); alt_ = (hb_da, _ohne_platz, hb_quelle, hb_aus); R43 = {'puffer.oben_c': 'oben', 'puffer.unten_c': 'unten', 'kessel.abgas_c': 'gas', 'solar.pumpe': 'pumpe', 'heizstab.w': 'stab'}
    td43 = tempfile.mkdtemp()
    try:
        G_['hb_da'] = R43.get; G_['_ohne_platz'] = lambda p_: False
        z43 = hb_tag(_M43(), za_.date(), 'strom', ['zaehler'])
        check('heiz: ein Tag mit allem', z43 == {'datum': '2026-10-11', 'quelle': 'strom', 'menge_kwh': 20.0, 'stunden': 24, 'puffer_von_c': 40.0, 'puffer_bis_c': 35.0, 'puffer_mittel_c': 37.5, 'holz': 1, 'solar_min': 120.0, 'heizstab_kwh': 12.0}, z43)
        R43.clear(); z43 = hb_tag(_M43(), za_.date(), 'waerme', ['tot'])
        check('heiz: was es nicht gibt, bleibt leer', [z43[k_] for k_ in ('menge_kwh', 'puffer_von_c', 'holz', 'solar_min', 'heizstab_kwh')] == [''] * 5, z43)
        G_['_ohne_platz'] = lambda p_: p_ != 'haus' and p_ != 'waermepumpe'
        check('heiz: fremde Einheit ist keine Leistung, kW schon', hb_tag(_M43(), za_.date(), 'leistung', ['fremd'])['menge_kwh'] == '' and hb_tag(_M43(), za_.date(), 'leistung', ['w', 'w'])['menge_kwh'] == 48.0)
        G_['_ohne_platz'] = lambda p_: False; h43 = []   # KESSEL_V1
        for r_ in ({'kessel.brennt': 'an'}, {'kessel.brennt': 'aus'}, {'kessel.brennt': 'weg'}, {'kessel.brennt': 'aus', 'kessel.abgas_c': 'gas'}, {'kessel.brennt': 'an', 'kessel.abgas_c': 'weg'}):
            R43.clear(); R43.update(r_); h43.append(hb_tag(_M43(), za_.date(), 'strom', ['zaehler'])['holz'])
        check('heiz: Holz aus dem Zustand des Kessels, wo die Abgastemperatur fehlt; sonst zaehlt sie', h43 == [1, 0, '', 1, 1], h43); R43.clear()
        R43['heizstab.w'] = 'weg'; G_['_ohne_platz'] = lambda p_: False; z43 = hb_tag(_M43(), za_.date(), 'strom', ['zaehler'])
        check('heiz: eine geloeschte Entity (404) laesst nur ihr Feld leer', z43['heizstab_kwh'] == '' and z43['menge_kwh'] == 20.0, z43)
        R43.clear(); G_['_ohne_platz'] = lambda p_: p_ != 'haus' and p_ != 'waermepumpe'
        G_['hb_aus'] = lambda: None; G_['hb_quelle'] = lambda: ('strom', ['zaehler'])
        ph_ = lambda d_: param_heizbedarf(_M43(), T21(d_, 9), True, True, dirpfad=td43, heim=td43)
        check('heiz: ohne Aussentemperatur des Waermeplans keine Frage', ph_(14)['neu'] == 0 and not os.listdir(td43))
        heizlerner.rahmen_schreiben(td43, {'fassung': heizlerner.RAHMEN_FASSUNG, 'angabe': 0.2, 'rechnung': {}, 'temp': {'2026-10-%02d' % d_: [5.0] * 24 for d_ in range(1, 15)}})
        p43, q43 = ph_(14), ph_(15); L43 = lese_csv(os.path.join(td43, 'heizbedarf.csv'))
        check('heiz: neun volle Tage, am naechsten Tag einer mehr, nach Datum', (p43['neu'], q43['neu'], q43['n'], p43['status']) == (9, 1, 10, 'OK') and list(L43[0]) == heizlerner.KOPF_ROH and [z_['datum'] for z_ in L43] == sorted(z_['datum'] for z_ in L43), (p43, q43))
        os.remove(os.path.join(td43, 'heizbedarf.csv')); hz_ = HB['zeit_s']; HB['zeit_s'] = -1
        try:
            check('heiz: ein langsamer Verlauf kostet hoechstens die Zeit des Laufs', ph_(14)['neu'] == 0)
        finally:
            HB['zeit_s'] = hz_
    finally:
        G_['hb_da'], G_['_ohne_platz'], G_['hb_quelle'], G_['hb_aus'] = alt_; shutil.rmtree(td43, ignore_errors=True)
    # ---- V47 WP_GEGENPROBE_V1 ----
    zw_ = lambda h_: fest(dt.datetime(2026, 12, 1, tzinfo=TZ)) + dt.timedelta(hours=h_); lw_ = lambda *P_: [(zw_(h_), w_) for h_, w_ in P_]
    l7 = wk_lauf(lw_((0, 'off'), (6, 'on'), (8, 'off'), (21, 'on')), [(lw_((0, '350'), (6, '1500'), (8, '350'), (20, 'unavailable'), (21, '3000')), 1.0)], zw_(0), zw_(24))
    check('wp-strom: nur der Betrieb zaehlt, auch wenn am Zaehler immer etwas laeuft; tot ist kein Lauf', [round(x_, 3) for x_ in l7] == [12.0, 5.0, 23.0, 3.0, 1.5], l7)
    l7 = wk_lauf(lw_((0, 'on'), (12, 'unknown')), [(lw_((0, '0'), (6, '0.6'), (8, '0')), 1000.0), (lw_((0, '0'), (6, '-600'), (8, '0'), (10, 'unknown')), 1.0)], zw_(0), zw_(24))
    check('wp-strom: Phasen zusammen, kW und W, negativ gemeldet; fehlt eine, zaehlt die Zeit nicht', [round(x_, 3) for x_ in l7] == [2.4, 10.0, 10.0, 1.2, 0.0]
          and wk_lauf(lw_((0, 'unavailable'), (3, 'on')), [(lw_((0, '1000')), 1.0)], zw_(0), zw_(24)) == (21.0, 21.0, 21.0, 1.0, 1.0), l7)
    l7 = [wk_lauf(lw_((0, 'on')), [(lw_((0, '80'), (6, '2000'), (6 + d_, '80'), (12, '1800'), (12 + e_, '80')), 1.0)], zw_(0), zw_(24))[3:] for d_, e_ in ((0.5, 0.5), (0.5, 0.4), (1, 0), (12, 6))]
    check('wp-strom: hoch zaehlt Zeit zusammen, tief ist drei Viertel der Laufzeit; steht als laeuft nur die Betriebsart da, verduennt das hoch nicht', l7 == [(1.8, 0.08), (0.08, 0.08), (2.0, 0.08), (2.0, 0.08)]
          and wk_lauf(lw_((0, 'on')), [(lw_((0, '3000'), (6, '1000')), 1.0)], zw_(0), zw_(24))[4] == 1.0 and [wk_lauf(lw_((0, 'on')), [(lw_((0, '80'), (h_, '1000')), 1.0)], zw_(0), zw_(24))[4] for h_ in (5.9, 6.5)] == [1.0, 0.08] and wk_lauf(lw_((0, 'off')), [(lw_((0, '80')), 1.0)], zw_(0), zw_(24)) == (0.0, 0.0, 24.0, None, None), l7)
    wz_ = lambda *T_, **x_: [dict({'datum': '2026-12-%02d' % (i_ + 1), 'lauf_kwh': '9', 'lauf_h': str(h_), 'stunden': '24.0', 'aussen_c': '2.0', 'hoch_kw': str(max(np_(k_))), 'tief_kw': str(min(np_(k_)))}, **x_) for i_, (k_, h_) in enumerate(T_)]
    np_ = lambda k_: k_ if isinstance(k_, tuple) else (k_,); wu_ = lambda Z_, h_=dt.date(2026, 12, 20), p_=1.0: wk_urteil(wk_tage(Z_, h_), p_).get('angabe'); wg_ = lambda Z_: wu_(Z_, p_=4.0)   # Leistung eines Tages: kW oder (tief, hoch)
    check('wp-strom: passt, zu gross, zu klein', [wg_(wz_(*[(k_, 5)] * 5)) for k_ in (0.6, 0.98, 1.02, 4.0)] + [wu_(wz_(*[(k_, 5)] * 5)) for k_ in (1.0, 1.75, 1.85, 2.25)] == ['zu_gross', 'zu_gross', 'passt', 'passt', 'passt', 'passt', 'zu_klein', 'zu_klein'])
    check('wp-strom: regelt sie herunter, zaehlen fuer zu gross die staerksten Stunden, fuer zu klein die schwachen', [f_(wz_(*[(k_, 20)] * 9)) for f_, k_ in ((wg_, (0.1, 0.98)), (wg_, (0.1, 1.02)), (wu_, (1.75, 2.2)), (wu_, (1.85, 2.9)))] == ['zu_gross', 'passt', 'passt', 'zu_klein'])
    check('wp-strom: so weit darueber kann ein Heizstab am selben Zaehler sein', [wu_(wz_(*[(k_, 5)] * 9), p_=p_) for k_, p_ in ((2.25, 1.0), (2.35, 1.0), (8.0, 1.0), (3.9, 2.0), (1.0, 0.5))] == ['zu_klein', 'passt', 'passt', 'passt', 'zu_klein'])
    check('wp-strom: zieht sie nie so viel wie ein Verdichter, lief sie nicht (nur die Betriebsart steht auf heizen)', [wg_(wz_(*[(k_, 24)] * 9)) for k_ in ((0.3, 0.48), (0.3, 0.52))] == [None, 'zu_gross'] and wg_(wz_(*[(0.3, 24)] * 9 + [(4.0, 24)] * 4)) is None)
    check('wp-strom: vier Tage, zu wenig Stunden, kurze oder halb gemessene Tage, alte Tage, Tage ohne Stufen -> kein Urteil', [wu_(*x_) for x_ in ((wz_(*[(2.0, 5)] * 4),), (wz_(*[(2.0, 2)] * 5),),
          (wz_(*[(2.0, 0.9)] * 14),), (wz_(*[(2.0, 5)] * 9, stunden='21'),), (wz_(*[(2.0, 5)] * 9), dt.date(2027, 2, 15)), (wz_(*[(2.0, 5)] * 9, hoch_kw=''),), (wz_(*[(2.0, 5)] * 9, tief_kw=''),))] == [None] * 7)
    check('wp-strom: milde Tage und Tage ohne Aussentemperatur zaehlen nicht (stufenlos im Fruehjahr, nur Warmwasser im Sommer)', [f_(wz_(*[(k_, 5)] * 9, aussen_c=t_)) for f_, k_, t_ in ((wg_, 0.7, '5.1'), (wu_, 2.0, '18.0'), (wg_, 0.7, ''), (wg_, 0.7, '5.0'))] == [None] * 3 + ['zu_gross']
          and wg_(wz_(*[(0.7, 8)] * 6) + [dict(z_, datum='2026-12-1%d' % i_, aussen_c='9.0') for i_, z_ in enumerate(wz_(*[(4.0, 12)] * 9))]) == 'zu_gross')
    check('wp-strom: ein einzelner Tag (Heizstab, kaputter Wert) macht kein Urteil und verhindert keins', [f_(wz_(*[(k_, 5)] * 5 + [(e_, 5)])) for f_, k_, e_ in ((wg_, 4.0, 0.6), (wu_, 1.0, 90.0), (wg_, 0.7, 90.0), (wu_, 2.0, 0.6))] == ['passt', 'passt', 'zu_gross', 'zu_klein']
          and [f_(wz_(*[(k_, 5)] * 5 + [(e_, 5)] * 2)) for f_, k_, e_ in ((wg_, 0.7, 90.0), (wu_, 2.0, 0.6))] == ['passt'] * 2)
    check('wp-strom: zog sie an einem Tag so viel wie angegeben, ist die Angabe nicht zu gross (Holz heizt, am Zaehler haengt Dauerlast)', [wg_(wz_(*[(0.6, 24)] * 9 + [((0.6, k_), 24)])) for k_ in (2.3, 2.5, 4.0, 7.8, 8.2)] == ['zu_gross'] + ['passt'] * 3 + ['zu_gross'])
    wv_ = lambda Z_, p_: wk_urteil(wk_tage(Z_, dt.date(2026, 12, 20)), p_); w7 = wv_(wz_(*[(9.0, 10)] * 3 + [((2.0, 3.0), 5)] * 14), 1.0); w8 = wv_(wz_(*[((0.1, 0.7), 5), ((0.1, 0.8), 5), ((0.1, 0.9), 5)] * 2), 4.0)
    check('wp-strom: die juengsten 14 Tage, Faelle aelteste zuerst, die Zahl passt zum Urteil', (w7['kw'], len(w7['faelle']), w7['faelle'][0], w7['angabe']) == (2.0, 14, {'datum': '2026-12-04', 'kw': 2.0}, 'zu_klein')
          and (w8['kw'], w8['faelle'][0]['kw'], w8['angabe']) == (0.9, 0.7, 'zu_gross'), (w7, w8))
    G_ = globals(); alt_ = {n_: G_[n_] for n_ in ('_ohne_platz', 'hb_quelle', 'hb_da', 'basis_anlage', 'AUSNAHME')}; td7 = tempfile.mkdtemp(); an7 = {}
    class _BA:
        puffer, ohne, stellt, W = True, ('puffer.inhalt_kwh',), False, [{'platz': 'waermepumpe', 'kennwerte': {'aufnahme_kw': 9.0}}]
        hat_platz = staticmethod(lambda p_: _BA.puffer); ohne_vorlage = staticmethod(lambda: _BA.ohne); wp_leistung = staticmethod(lambda: _BA.stellt); umkehren_reihe = staticmethod(lambda e_, r_: r_)
        dinge = staticmethod(lambda g_: _BA.W + [{'platz': 'holzkessel'}] if g_ == 'waermeerzeuger' else [{'id': 'pu', 'platz': 'puffer'}, {'id': 'ww', 'platz': 'warmwasser'}, {'id': 'hs', 'platz': 'haus'}])
    class _HA7:
        zeit_s = 120.0
        def get(self, p_):
            if 'history' not in p_:
                return {'attributes': {'unit_of_measurement': an7.get('einheit', 'W')}}
            if 'falsch' in p_: return []
            d_ = dt.datetime.fromisoformat(p_.split('period/')[1].split('?')[0].replace('%3A', ':').replace('Z', '+00:00')); an7['n'] = an7.get('n', 0) + 1; an7.setdefault('zeit', []).append(self.zeit_s)
            if an7['n'] == an7.get('haengt'): raise TimeoutError('timed out')
            if (d_ + dt.timedelta(hours=2)).day == an7.get('leer'): return [[]]
            return [[{'last_changed': (d_ + dt.timedelta(hours=h_)).isoformat(), 'state': x_} for h_, x_ in (((0, 'off'), (8, 'on'), (14, 'off')) if 'sensor.v' in p_ else ((0, '230'), (8, '2100'), (14, '230')))]]
    class _M7:
        ha = _HA7()
    try:
        G_['_ohne_platz'] = lambda p_: False; G_['basis_anlage'] = _BA; G_['hb_quelle'] = lambda nur=(): ('leistung', ['sensor.p']) if nur == ('leistung',) else ('strom', ['falsch']); G_['AUSNAHME'] = dict(AUSNAHME, tage=set()); G_['hb_da'] = {'wp.verdichter': 'sensor.v'}.get
        heizlerner.rahmen_schreiben(td7, {'fassung': heizlerner.RAHMEN_FASSUNG, 'angabe': 0.2, 'rechnung': {}, 'temp': {'2026-12-%02d' % d_: [9.0 if d_ == 7 else 1.0, 4.0] * 12 for d_ in range(1, 20) if d_ != 6}})
        p7 = lambda tag_, s_=True: param_wp_strom(_M7(), dt.datetime(2026, 12, tag_, 9, tzinfo=TZ), s_, True, dirpfad=os.path.join(td7, 'm'), heim=td7)
        c7 = p7(14, False); check('wp-strom: ohne Schreiben keine Datei', c7['neu'] == 8 and not os.path.exists(os.path.join(td7, 'm')))
        a7, n7 = p7(14), an7['n']; b7 = p7(15); L7 = lese_csv(os.path.join(td7, 'm', 'wp_strom.csv'))
        check('wp-strom: acht Tage (einer ohne Aussentemperatur), am naechsten einer, der milde zaehlt nicht; 9 kW Heizleistung eingetragen, 2,1 kW Strom gemessen', (a7['neu'], n7, b7['neu'], b7['n'], b7['kw'], b7['plan_kw'], b7['angenommen'], b7['angabe'], b7['status'], b7['wert']) == (8, 32, 1, 8, 2.1, 9.0, False, 'zu_gross', 'OK', None)
              and list(L7[0]) == KOPF_WK and list(L7[0].values()) == ['2026-12-05', '12.6', '6.0', '24.0', '2.5', '2.1', '2.1'], (a7, b7, L7[:1]))
        check('wp-strom: jede Abfrage hat nur den Rest der Zeit, danach gilt wieder die normale Grenze', WK['zeit_s'] >= an7['zeit'][0] > an7['zeit'][1] > an7['zeit'][-3] > 0.5 and _M7.ha.zeit_s == HA.zeit_s, an7)
        z7_ = WK['zeit_s']; WK['zeit_s'] = -1; d7 = p7(16); WK['zeit_s'] = z7_; an7['haengt'] = an7['n'] + 1; e7 = p7(16)
        check('wp-strom: ein langsames Home Assistant kostet nur die fehlenden Tage, nie das Urteil oder den Lauf', [(x_['neu'], x_['angabe'], x_['status'], 'nicht ganz gelesen' in x_['text']) for x_ in (d7, e7)] == [(0, 'zu_gross', 'OK', True)] * 2 and _M7.ha.zeit_s == HA.zeit_s, (d7, e7))
        an7['leer'] = 15; d7 = p7(16); del an7['leer']; check('wp-strom: ein Tag ohne Verlauf wird nicht gespeichert', (d7['neu'], d7['n']) == (0, 8), d7)
        _BA.W = [{'platz': 'waermepumpe', 'kennwerte': {}}]; c7 = p7(15)
        import inspect as in7; l_ = in7.getsource(lauf); check('wp-strom: jeder Lauf misst; wo sie aus ist, bleibt parameter.json, wie es war', l_.count('wst = param_wp_strom(m, jetzt, schreiben, still)') == 1
              and "    if not wst['status'].startswith('AUS'):   # WP_GEGENPROBE_V1: ebenso\n        par['wp_strom'] = wst\n" in l_ and l_.count("par['wp_strom']") == 1)
        check('wp-strom: ohne Angabe gegen die Vorgabe des Plans', (c7['angabe'], c7['plan_kw'], c7['angenommen'], c7['neu']) == ('passt', 2.06, True, 0), c7)
        an7['einheit'] = 'bar'; d7 = p7(16); an7['einheit'] = 'W'
        check('wp-strom: keine Leistung mehr -> der Tag wird nicht gespeichert', d7['neu'] == 0 and p7(16)['neu'] == 1)
        def aus7(**x_):
            alt7 = {k_: getattr(_BA, k_) for k_ in x_}; [setattr(_BA, k_, v_) for k_, v_ in x_.items()]
            try: return p7(16)['status']
            finally: [setattr(_BA, k_, v_) for k_, v_ in alt7.items()]
        w_ = lambda **k_: {'W': [{'platz': 'waermepumpe', 'kennwerte': k_}]}
        check('wp-strom: Referenzstandort, zwei Waermepumpen, ohne Puffer, die App gibt die Leistung vor -> aus', [aus7(**x_)[:9] for x_ in ({'ohne': ()}, {'W': _BA.W * 2}, {'puffer': False}, {'stellt': True})] == ['AUS: am R', 'AUS: 2 Wa', 'AUS: ohne', 'AUS: die '])
        check('wp-strom: nur Waermepumpen, die der Plan rechnet (Speicher wie grundlast.py)', [aus7(**w_(aufnahme_kw=2, speicher=s_))[:3] for s_ in ('pu', 'ww, pu', 'ww', 'hs', 'x')] == ['OK', 'OK', 'AUS', 'AUS', 'AUS'])
        G_['hb_da'] = lambda k_: None; check('wp-strom: niemand sagt, ob sie laeuft -> aus', p7(16)['status'].startswith('AUS: niemand misst, ob'))
        G_['hb_da'] = {'wp.verdichter': 'sensor.v'}.get; os.remove(os.path.join(td7, heizlerner.RAHMEN_REL)); check('wp-strom: ohne Aussentemperatur (nur Warmwasser, Plan noch neu) -> aus, nicht ewig lernend', p7(16)['status'].startswith('AUS: der Waermeplan'))
        G_['hb_quelle'] = lambda nur=(): (None, []); check('wp-strom: niemand misst sie -> aus', p7(16)['status'].startswith('AUS: niemand misst die'))
        G_['AUSNAHME'] = dict(AUSNAHME, tage={'2026-12-%02d' % d_ for d_ in range(1, 12)}); check('wp-strom: ausgenommene Tage zaehlen nicht', wu_(wz_(*[(2.0, 5)] * 14)) is None and wu_(wz_(*[(2.0, 5)] * 16)) == 'zu_klein')
    finally:
        G_.update(alt_); shutil.rmtree(td7, ignore_errors=True)
    # ---- V44 ZEUGNIS_V1 ----
    za4, zb4 = zeit_(0), zeit_(24)
    l4 = zg_leistung(lp_((0, '1000'), (0.5, '-500'), (1, 'unavailable'), (1.05, '40'), (3, '60'), (4, 'x'), (4.5, '1')), 1.0, za4, zb4)
    check('zeugnis: Bezug und Einspeisung getrennt, 3 min tot zaehlt noch, 30 min nicht', l4[0] == (0.5, 0.25) and abs(l4[1][0] - 0.038) < 1e-9 and l4[2] == (0.04, 0.0) and l4[3] == (0.06, 0.0) and l4[4] is None and len(l4) == 24, l4[:6])
    check('zeugnis: ein Zaehler, der im Betrieb zwei Stunden exakt steht, haengt; ein Auto darf das', zg_leistung(lp_((0, '700')), 1.0, za4, zb4) == [None] * 24 and zg_leistung(lp_((0, '700')), 1.0, za4, zb4, False)[23] == (0.7, 0.0) and zg_leistung([], 1.0, za4, zb4) == [None] * 24)
    check('zeugnis: Tag der Umstellung hat 25 Stunden', len(zg_leistung(lp_((0, '1')), 1.0, wand(dt.date(2026, 10, 25), 0), wand(dt.date(2026, 10, 26), 0))) == 25)
    td44 = tempfile.mkdtemp(); alt44 = (G_['hb_da'], G_['_ohne_platz'], G_['zg_quellen'], basis_anlage.dinge, basis_anlage.hat_platz)
    import grundlast as _gl; alt_gl = _gl.standort_lesen
    try:
        vt_ = os.path.join(td44, 'verteiler'); os.makedirs(vt_)
        def pl4_(name_, ab_, n_v, **k_):
            z_ = [(ab_ + dt.timedelta(minutes=15 * i_)).isoformat() for i_ in range(n_v)]
            r_ = dict({'pv': [0.45] * n_v, 'haushalt': [0.15] * n_v, 'live': [0.05] * n_v, 'wp_el': [0.2] * n_v, 'netz': [0.0] * n_v, 'export': [0.1] * n_v}, **k_)
            json.dump({'zeiten': z_, 'reihen': r_, 'attr': {'pv_faktor': {'wert': 0.9}}}, open(os.path.join(vt_, 'plan_%s.json' % name_), 'w'))
        pl4_('20261011_0006', za4, 200, auto=[0.5] * 200); pl4_('20261011_0021', za4 + dt.timedelta(minutes=15), 200, pv=[9.0] * 200); pl4_('20261010_2351', za4, 200, pv=[8.0] * 200)
        n4, p4_ = zg_plan(za4.date(), vt_)
        check('zeugnis: der erste Plan des Tages, PV mit und ohne Faktor, ohne Zuschlag von jetzt', n4 == '20261011_0006' and {k_: round(v_, 3) for k_, v_ in p4_[int(za4.timestamp())].items()} == {'pv_roh': 2.0, 'pv_plan': 1.8, 'haus_plan': 0.4, 'wp_plan': 0.8, 'bezug_plan': 0.0, 'einsp_plan': 0.4, 'auto_plan': 2.0}, p4_[int(za4.timestamp())])
        check('zeugnis: ohne Plan dieses Tages nichts', zg_plan(dt.date(2026, 10, 12), vt_) == (None, {}) and zg_plaene(dt.date(2026, 10, 20), vt_, td44, False) == {})
        pl4_('20261012_0021', zeit_(24.25), 96)
        check('zeugnis: beginnt der Plan 00:15, fehlt die erste Stunde', int(zb4.timestamp()) not in zg_plan(dt.date(2026, 10, 12), vt_)[1] and int(zeit_(25).timestamp()) in zg_plan(dt.date(2026, 10, 12), vt_)[1])
        w4_ = lambda x_: [(h_, str(x_ + h_ % 2)) for h_ in range(24)]   # bewegt sich jede Stunde
        E4 = {'netz': ('W', [(h_, '-300' if h_ % 2 else '-301') for h_ in range(24)]), 'pv': ('kW', [(h_, '1.5' if h_ % 2 else '1.501') for h_ in range(24)]), 'haus': ('kW', [(h_, '0.4' if h_ % 2 else '0.401') for h_ in range(24)]), 'bat': ('W', [(h_, '-200' if h_ % 2 else '-201') for h_ in range(24)]),
              'wp1': ('W', [(0, '-300')]), 'wp2': ('W', [(0, '200')]), 'auto': ('kW', [(0, '0'), (1, '11'), (3, '0')]), 'stab': ('W', [(0, '-3'), (12, '500'), (13, '0')]), 'bad': ('W', [(0, '100')]), 'd2': ('W', [(0, '50'), (12, '-400')]), 'ac': ('W', [(0, '0'), (20, '300')]),
              'soc': ('%', [(0, '40'), (12, '99')]), 'fremd': ('bar', [(0, '1')])}
        class _HA44(_HA43):
            ein_ = E4
        class _M44:
            ha = _HA44()
        P4_ = {'netz', 'pv', 'hausakku', 'waermepumpe', 'auto', 'heizstab', 'zusatzakku', 'pv_zusatzakku'}
        S4_ = {'netz': 'netz', 'pv': 'pv', 'akku_aus': None, 'akku_ein': None, 'akku_netto': 'bat', 'wp_phasen': ['wp1', 'wp2'], 'abzug': [('wp.el_w', ['wp1', 'wp2'], 1.0), ('heizstab.w', 'stab', 1.0), ('auto.w', 'auto', 1000.0), ('verbraucher bad', 'bad', 1.0)]}
        D4_ = [{'platz': 'hausakku', 'rollen': {}}, {'platz': 'auto', 'rollen': {}}, {'platz': 'zusatzakku', 'rollen': {'netto_w': 'd2', 'ac_in_w': 'ac'}}]
        G_['hb_da'] = {'haus.grundlast_kw': 'haus', 'akku.soc': 'soc'}.get; G_['_ohne_platz'] = lambda p_: p_ not in P4_
        _gl.standort_lesen = lambda: S4_; basis_anlage.dinge = lambda art=None: D4_; basis_anlage.hat_platz = lambda p_: p_ in P4_
        t4_ = lambda i_, **k_: {a_: v_ for a_, v_ in zg_tag(_M44(), za4.date(), zg_quellen(), zg_plan(za4.date(), vt_))[0][i_].items() if a_.endswith('_ist')}
        z4 = t4_(1)
        check('zeugnis: eine Stunde mit allem', {k_: (round(v_, 3) if v_ != '' else '') for k_, v_ in z4.items()} == {'soc_ist': 40.0, 'pv_ist': 1.45, 'haus_ist': 0.4, 'wp_ist': 0.5, 'bezug_ist': 0.0, 'einsp_ist': 0.3, 'laden_ist': 0.2, 'entladen_ist': 0.0, 'auto_ist': 11.0, 'stab_ist': 0.1, 'zusatz_ist': 0.05}, z4)
        z4 = t4_(21); check('zeugnis: der Zusatzakku laedt aus eigener PV, nur sein Netzanschluss zaehlt', (z4['zusatz_ist'], z4['pv_ist'], z4['soc_ist'], t4_(12)['stab_ist']) == (-0.3, 1.5, 99.0, 0.6), z4)
        alt_lp = _gl.ladepunkte_gemerkt; erg_lp = []   # WEITERE_LADEPUNKTE_V1
        for ev_, w_ in ((None, 'auto'), (('auto', None), 'auto'), (('auto', None), None)):
            S4_['auto_evcc'] = ev_; _gl.ladepunkte_gemerkt = lambda w_=w_: [{'titel': 'Garage', 'entity': w_}]; erg_lp.append((t4_(1)['auto_ist'], t4_(1)['haus_ist']))
        _gl.ladepunkte_gemerkt = alt_lp; S4_.pop('auto_evcc')
        check('zeugnis: jede Wallbox an evcc zaehlt als Auto; hat eine keinen Zaehler in HA, bleibt das Auto leer', erg_lp == [(11.0, 0.4), (22.0, 0.4), ('', 0.4)], erg_lp)
        P4_.discard('pv_zusatzakku'); check('zeugnis: ohne eigene PV zaehlt sein Laden ganz', (t4_(21)['zusatz_ist'], t4_(1)['pv_ist']) == (-0.4, 1.5)); P4_.add('pv_zusatzakku')
        D4_.append({'platz': None, 'rollen': {'soc': 'x'}}); S4_['abzug'] = [x_ for x_ in S4_['abzug'] if x_[0] != 'heizstab.w']; S4_['wp_phasen'] = None; S4_['netz'] = 'fremd'
        z4 = t4_(5); check('zeugnis: was es gibt, aber niemand misst, bleibt leer', [z4[k_] for k_ in ('zusatz_ist', 'stab_ist', 'wp_ist', 'bezug_ist', 'einsp_ist')] == [''] * 5 and z4['laden_ist'] == 0.2, z4)
        del D4_[2:]; P4_.clear(); P4_.update({'netz', 'pv'}); S4_.update(abzug=[], akku_netto=None, netz='netz')
        z4 = t4_(5); check('zeugnis: was es nicht gibt, ist null', [z4[k_] for k_ in ('zusatz_ist', 'stab_ist', 'wp_ist', 'auto_ist', 'laden_ist', 'entladen_ist', 'soc_ist')] == [0.0] * 6 + [''], z4)
        j4_ = zeit_(24 + 9.4); r4 = param_zeugnis(_M44(), j4_, True, True, dirpfad=td44, verzeichnis=vt_); L4 = lese_csv(os.path.join(td44, 'zeugnis.csv'))
        check('zeugnis: Lauf schreibt den Tag, ein zweiter nichts', (r4['neu'], r4['n'], r4['status'], len(L4), list(L4[0]) == zeugnis.KOPF_ROH) == (24, 1, 'OK', 24, True) and param_zeugnis(_M44(), j4_, True, True, dirpfad=td44, verzeichnis=vt_)['neu'] == 0, r4)
        T4 = zeugnis.ordnen([dict(z_, einsp_dort='3') for z_ in L4])   # hier speist das Haus den ganzen Tag gleich viel ein; das saehe sonst wie eine Einspeisegrenze aus
        d4 = zeugnis.tag_d(T4['2026-10-11'], (1.0, 9.0, True))
        check('zeugnis: gemessener Bedarf gegen Plan ohne Sonnen-Faktor', abs(d4 - 24 * ((-0.3 - 0.0) - (0.4 + 0.8 - 2.0))) < 0.1, d4)
        # die Obergrenzen: eine halbe Stunde an 800 W, dann 500 W; ein Akku, der gleichmaessig laedt
        check('zeugnis: hoechste Einspeisung und wie lange sie dort steht', zg_spitze(lp_((0, '-800'), (0.5, '-500'), (1, '300'), (2, 'x'), (3, '-810'), (3.25, '-800')), 1.0, za4, zb4, -1.0)[:4] == [(0.8, 6), (0.0, 0), None, (0.81, 12)]
              and [L4[1][k_] for k_ in ('einsp_spitze', 'einsp_dort', 'laden_dort')] == ['0.3', '12', ''], L4[1])
        P4_.add('hausakku'); S4_['akku_netto'] = 'bat'; z4 = zg_tag(_M44(), za4.date(), zg_quellen(), zg_plan(za4.date(), vt_))[0][5]
        check('zeugnis: der Akku laedt mit 200 W, zwoelf Proben gleich', (z4['laden_dort'], z4['laden_ist']) == (12, 0.2), z4); P4_.discard('hausakku'); S4_['akku_netto'] = None
        check('zeugnis: 0,1 kW mit einer Nachkommastelle steht nachts lange gleich und haengt doch nicht', zg_leistung(lp_((0, '0.1')), 1000.0, za4, zb4)[5] == (0.1, 0.0) and zg_leistung(lp_((0, '0.10')), 1000.0, za4, zb4)[5] is None)
        # HA schweigt, ist langsam oder faellt aus: der Tag wartet auf morgen, auch wenn der Verteiler den Plan dann schon geloescht hat
        td45 = os.path.join(td44, 'b'); lauf_ = lambda M_, j_, v_: param_zeugnis(M_, j_, True, True, dirpfad=td45, verzeichnis=v_)
        echt_, zs_ = E4['netz'], ZG['zeit_s']; E4['netz'] = ('W', [])
        r5 = lauf_(_M44(), j4_, vt_); E4['netz'] = echt_
        check('zeugnis: der Netzzaehler fehlt den ganzen Tag -> der Tag wartet, der Grund steht da', r5['neu'] == 0 and r5['n'] == 0 and 'netz fehlt den ganzen Tag' in r5['text'], r5)
        ZG['zeit_s'] = -1; r5 = lauf_(_M44(), j4_, vt_); ZG['zeit_s'] = zs_
        check('zeugnis: HA zu langsam -> kein Fehler, der Tag wartet', r5['neu'] == 0 and 'zu langsam' in r5['text'] and not r5['status'].startswith('FEHLER'), r5)
        class _M45:
            class ha:
                @staticmethod
                def get(p_):
                    raise OSError('timed out')
        r5 = lauf_(_M45(), j4_, vt_); check('zeugnis: HA faellt aus -> FEHLER im Status, wirft nicht', r5['status'] == 'FEHLER: timed out' and r5['neu'] == 0, r5)
        r5 = lauf_(_M44(), j4_ + dt.timedelta(days=1), os.path.join(td44, 'leer')); check('zeugnis: am naechsten Tag nachgeholt, mit dem gemerkten Plan', r5['neu'] == 24 and [z_['stunde'][:10] for z_ in lese_csv(os.path.join(td45, 'zeugnis.csv'))] == ['2026-10-11'] * 24, r5)
        E4['netz'] = ('W', []); E4['pv'] = ('kW', []); E4['haus'] = ('kW', []); os.remove(os.path.join(td45, 'zeugnis.csv'))
        r5 = lauf_(_M44(), j4_ + dt.timedelta(days=1), vt_); check('zeugnis: ein Tag ganz ohne Zaehler wird nie abgelegt', r5['neu'] == 0 and not os.path.exists(os.path.join(td45, 'zeugnis.csv')), r5)
        E4['netz'] = echt_; r5 = lauf_(_M44(), j4_ + dt.timedelta(days=1), vt_); check('zeugnis: fehlt am letzten Tag nur ein Teil, zaehlt der Rest', r5['neu'] == 24 and lese_csv(os.path.join(td45, 'zeugnis.csv'))[0]['pv_ist'] == '', r5)
        open(os.path.join(td45, 'zeugnis.csv'), 'wb').write(b'stunde,plan\n' + b'9' * 200000); r5 = lauf_(_M44(), j4_ + dt.timedelta(days=1), vt_); check('zeugnis: eine unlesbare Datei wird neu angelegt', r5['status'] == 'OK' and len(lese_csv(os.path.join(td45, 'zeugnis.csv'))) == 24, r5)
        open(os.path.join(td45, 'zeugnis_plan.json'), 'w').write('[1]'); check('zeugnis: kaputter Plan-Merker wird neu geschrieben', list(zg_plaene(dt.date(2026, 10, 12), vt_, td45)) == ['2026-10-12', '2026-10-11'])
        r4 = param_zeugnis(_M44(), j4_ + dt.timedelta(days=zeugnis.TAGE_MAX + 1), True, True, dirpfad=td44, verzeichnis=vt_)
        check('zeugnis: alte Tage zaehlen nicht mehr', r4['n'] == 0 and r4['status'].startswith('ZU WENIG'), r4)
        ZEUGNIS_ = G_['ZEUGNIS']; G_['ZEUGNIS'] = False
        check('zeugnis: Schalter aus', param_zeugnis(None, j4_, True, True)['status'].startswith('AUS')); G_['ZEUGNIS'] = ZEUGNIS_
        # ---- V44 KOSTEN_V1 ---- derselbe Tag, je Viertelstunde, mit Preis
        check('kosten: Verguetung aus dem Satz des Plans', [ko_verguetung(x_) for x_ in ('Helfer 0.1050 EUR/kWh', 'Kennwert einspeisung_ct_kwh 8 ct/kWh (Angabe des Standorts, Helfer fehlt)', 'RUECKFALL 0.105 EUR/kWh (Helfer: 404)', None, 'x')] == [[10.5, 0], [8.0, 0], [10.5, 1], [None, 0], [None, 0]])
        v5 = zg_leistung(lp_((0, '1000'), (0.5, '-500'), (1, 'x'), (1.02, '40'), (2, 'x'), (2.1, '40')), 1.0, za4, zb4, True, 900.0)
        check('kosten: Viertelstunden, 72 s tot zaehlt noch, 6 min nicht', len(v5) == 96 and v5[:3] == [(0.25, 0.0), (0.25, 0.0), (0.0, 0.125)] and v5[4] is not None and v5[8] is None and v5[9] is not None, v5[:10])
        vk_ = os.path.join(td44, 'kosten'); os.makedirs(vk_); tk_ = os.path.join(td44, 'k')
        def pk_(name_, ab_, ct_, q_='heute', n_v=192, ve_='Helfer 0.1000 EUR/kWh'):
            json.dump({'zeiten': [(ab_ + dt.timedelta(minutes=15 * i_)).isoformat() for i_ in range(n_v)], 'preis_ct': [ct_] * n_v, 'preis_quelle': [q_] * n_v, 'attr': {'einspeisung_quelle': ve_}}, open(os.path.join(vk_, 'plan_%s.json' % name_), 'w'))
        pk_('20261010_2352', za4 - dt.timedelta(minutes=15), 20.0, 'morgen'); pk_('20261011_0007', za4 + dt.timedelta(minutes=15), 30.0); pk_('20261012_0007', zb4, 99.0, 'prognose')
        PR_ = ko_preise(dt.date(2026, 10, 12), vk_, tk_); p5 = PR_.get('2026-10-11') or {}
        check('kosten: der Preis des Tages, die erste Viertelstunde aus dem Plan des Vortags, eine Vorhersage ist kein Preis', {k_: len(v_) for k_, v_ in PR_.items()} == {'2026-10-10': 1, '2026-10-11': 96, '2026-10-12': 96} and 99.0 not in [v_[0] for v_ in PR_['2026-10-12'].values()], {k_: len(v_) for k_, v_ in PR_.items()})
        check('kosten: 96 Viertelstunden mit Preis und Verguetung', len(p5) == 96 and p5[int(za4.timestamp())] == [20.0, 10.0, 0] and p5[int(za4.timestamp()) + 900] == [30.0, 10.0, 0])
        check('kosten: die Preise werden gemerkt, der Verteiler darf seine Plaene loeschen', ko_preise(dt.date(2026, 10, 12), os.path.join(td44, 'leer'), tk_) == PR_)
        z0_ = int(za4.timestamp()); bo_ = {'attributes': {'reihe': [[(za4 + dt.timedelta(hours=h_)).isoformat(), (za4 + dt.timedelta(hours=h_ + 1)).isoformat(), -1.0 if h_ == 12 else 5.0] for h_ in range(24)]}}
        class _M47:
            def __init__(self, x_): self.ha, self.x = self, x_
            def get(self, p_):
                if self.x is None or p_ != '/api/states/sensor.es_boersenpreis': raise RuntimeError('404')
                return self.x
        echt_kw_ = basis_anlage.kennwert; kw_ = {'einspeisung_null_negativ': 1.0}; basis_anlage.kennwert = lambda platz_, name_: kw_.get(name_) if platz_ == 'netz' else echt_kw_(platz_, name_)
        try:
            n1_, n2_ = ko_null(_M47(bo_)), ko_null(_M47(None)); kw_.clear(); n3_ = ko_null(_M47(bo_))
        finally:
            basis_anlage.kennwert = echt_kw_
        check('kosten: negativer Boersenpreis -> diese Viertel ohne Verguetung, nur mit der Angabe des Standorts', n1_ == {z0_ + 12 * 3600 + 900 * i_ for i_ in range(4)} and n2_ == n3_ == set(), (len(n1_), n2_, n3_))
        tk2_ = os.path.join(td44, 'k2'); p6 = ko_preise(dt.date(2026, 10, 12), vk_, tk2_, null=n1_)['2026-10-11']; p7 = ko_preise(dt.date(2026, 10, 12), vk_, tk2_)['2026-10-11']
        check('kosten: dort 0 ct, gemerkt fuer morgen, der Preis bleibt', p6 == p7 and p6[z0_ + 12 * 3600] == [30.0, 0.0, 0] and p6[z0_ + 13 * 3600] == [30.0, 10.0, 0] and sum(1 for v_ in p6.values() if v_[1] == 0.0) == 4, p6.get(z0_ + 12 * 3600))
        check('kosten: gestellt gilt am Tag selbst und zwei Tage danach', [ko_stellt(x_, za4.date()) for x_ in ('{"hausakku": ["2026-10-11"], "waermepumpe": ["2026-10-09"]}', '{"hausakku": ["2026-10-08", "2026-10-12"]}', None, '[1', '{"hausakku": 3}')] == ['AW', '', '', '', ''])
        P4_.update({'hausakku', 'waermepumpe'}); S4_.update(akku_netto='bat', wp_phasen=['wp1', 'wp2'])
        E4['netz'] = ('W', [(h_, '-300' if h_ % 2 else '801') for h_ in range(24)]); st_ = '{"hausakku": ["2026-10-11"]}'
        k5 = lambda M_, j_, **k_: param_kosten(M_, j_, True, True, dirpfad=tk_, verzeichnis=vk_, stellt=st_)
        E4['wp1'] = ('W', []); r5 = k5(_M44(), j4_); E4['wp1'] = ('W', [(0, '-300')])
        check('kosten: ein Zaehler fehlt den ganzen Tag -> der Tag wartet', r5['neu'] == 0 and 'wp fehlt den ganzen Tag' in r5['text'], r5)
        r5 = k5(_M44(), j4_); L5 = lese_csv(os.path.join(tk_, 'kosten.csv')) if r5['neu'] else [{}] * 5
        check('kosten: Lauf schreibt den Tag, ein zweiter nichts', (r5['neu'], r5['n'], r5['status'], list(L5[0]) == nutzen.KOPF_ROH) == (96, 1, 'OK', True) and k5(_M44(), j4_)['neu'] == 0, r5)
        check('kosten: eine Viertelstunde mit allem', L5[0] == {'viertel': '2026-10-11T00:00+02:00', 'preis_ct': '20.0', 'verg_ct': '10.0', 'bezug': '0.2003', 'einsp': '0.0', 'laden': '0.0503', 'entladen': '0.0', 'wp': '0.125', 'pv': '', 'geregelt': '0', 'soc': '40.0', 'verg_ang': '', 'stellt': 'A'}
              and (L5[4]['bezug'], L5[4]['einsp'], L5[4]['preis_ct']) == ('0.0', '0.075', '30.0'), (L5[0], L5[4]))
        gr_ = [ko_tag(_M44(), za4.date(), dict(zg_quellen(), zusatz=x_), p5)[0][0]['geregelt'] for x_ in ([{'e': 'wp1', 'art': 'netto', 'steht': False}], None)]
        check('kosten: was ein zweiter Akku nimmt oder gibt, zaehlt als geregelt; ohne Messung leer', gr_ == [0.075, ''], gr_)
        E4['ww_w'], E4['ww_t'] = ('W', [(h_, '600' if h_ in (3, 4) else '0') for h_ in range(24)]), ('\u00b0F', [(0, '122'), (5, '140')]); tw_ = os.path.join(td44, 'ww'); os.makedirs(tw_)   # MIT_APP_V1
        lw_ = [{'id': 'boiler', 'messung': ['ww_w'], 'fuehler': 'ww_t'}, {'id': 'blind', 'messung': [], 'fuehler': 'ww_t'}, {'id': 'kalt', 'messung': ['ww_w'], 'fuehler': None}]
        w5 = ko_geraete(_M44(), [za4.date()], dt.date(2026, 10, 12), None, tw_, True, lw_); wz_ = lese_csv(os.path.join(tw_, 'geraete.csv'))
        check('geraete.csv: je Viertelstunde Strom und Temperatur in Grad Celsius, nur mit beiden Messungen', w5 == (1, 1) and len(wz_) == 96 and wz_[12] == {'viertel': '2026-10-11T03:00+02:00', 'ding': 'boiler', 'kwh': '0.15', 't_c': '50.0'} and wz_[20]['t_c'] == '60.0' and wz_[0]['viertel'] == L5[0]['viertel'], (w5, wz_[:1], wz_[12:13]))
        check('geraete.csv: ein zweiter Lauf holt den Tag nicht noch einmal, ein neues Geraet kommt dazu', ko_geraete(_M44(), [za4.date()], dt.date(2026, 10, 12), None, tw_, True, lw_) == (0, 1) and ko_geraete(_M44(), [za4.date()], dt.date(2026, 10, 12), None, tw_, True, [dict(lw_[0], id='zwei')]) == (1, 1) and len(lese_csv(os.path.join(tw_, 'geraete.csv'))) == 192)
        E4['ww_w'] = ('W', []); check('geraete.csv: gestern ganz ohne Messung wartet, spaeter bleibt der Tag leer stehen', ko_geraete(_M44(), [za4.date()], dt.date(2026, 10, 12), None, tw_, False, [dict(lw_[0], id='drei')]) == (0, 1) and ko_geraete(_M44(), [za4.date()], dt.date(2026, 10, 13), None, tw_, False, [dict(lw_[0], id='drei')]) == (1, 1))
        try: ko_geraete(_M44(), [za4.date()], dt.date(2026, 10, 13), time.monotonic() - 1.0, tw_, True, [dict(lw_[0], id='vier')]); w5 = None
        except ZgSpaet: w5 = len(lese_csv(os.path.join(tw_, 'geraete.csv')))
        check('geraete.csv: HA zu langsam -> ZgSpaet, die Datei bleibt', w5 == 192, w5)
        E4['hg_w'] = ('W', [(h_, '1200' if h_ == 3 else '0') for h_ in range(24)]); tg_ = os.path.join(td44, 'hg'); os.makedirs(tg_)   # GESTELLT_V1
        hg_ = [{'id': 'spueler', 'name': 'Spueler', 'sw': 'ding_spueler', 'messung': ['hg_w', 'hg_x']}, {'id': 'nie', 'name': 'Nie', 'sw': 'x', 'messung': ['hg_y']}]
        gh_ = lambda t_, heute_: ko_geraete(_M44(), [za4.date() + dt.timedelta(days=t_)], heute_, None, tg_, True, [], {}, hg_)
        alt_ = os.environ.get('ES_APP_STARTS')
        try:
            os.environ['ES_APP_STARTS'] = '{"hg_w": ["2026-10-11T03:00:05+02:00"], "hg_x": ["2026-10-11T03:00:05+02:00"]}'
            w5 = (gh_(-1, dt.date(2026, 10, 12)), gh_(0, dt.date(2026, 10, 12))); wz_ = lese_csv(os.path.join(tg_, 'geraete.csv'))
            os.environ.pop('ES_APP_STARTS'); w6 = gh_(0, dt.date(2026, 10, 12))
        finally:
            os.environ.pop('ES_APP_STARTS', None) if alt_ is None else os.environ.update(ES_APP_STARTS=alt_)
        check('geraete.csv: ein Haushaltsgeraet nur, wo die App es gestartet hat, je Start einmal, und der Start bleibt gemerkt', w5 == ((0, 1), (1, 1)) and w6 == (0, 1) and {z_['ding'] for z_ in wz_} == {'lauf:spueler'} and len(wz_) == 96 and wz_[12]['kwh'] == '0.3' and wz_[16]['kwh'] == '0.0', (w5, w6, wz_[12:13]))
        g5 = nutzen.rechnen(nutzen.ordnen(L5)); i5 = 12 * (0.801 * 0.30 - 0.3 * 0.10) - 0.20025 * 0.10
        check('kosten: gemessen, was der Tag gekostet hat; der Akku ist zu wenig bewegt fuer einen Vergleich', len(g5) == 1 and abs(g5[0]['ist'] - i5) < 0.002 and g5[0]['ohne'] is None, (g5, i5))
        # V45 KOSTEN_JAHR_V1: der gerechnete Tag bleibt
        pt_ = os.path.join(tk_, 'kosten_tage.csv'); t5 = nutzen.tage_lesen(pt_)
        check('kosten_tage: der gerechnete Tag steht darin', list(t5) == ['2026-10-11'] and abs(t5['2026-10-11']['ist'] - g5[0]['ist']) < 1e-4 and r5['tage'] == 1, (t5, r5))
        alt5 = {d_: dict(t5['2026-10-11'], d=d_, ist=7.0) for d_ in ('2024-02-29', '2026-10-11')}; nutzen.tage_schreiben(pt_, alt5); r5 = k5(_M44(), j4_)
        check('kosten_tage: alte Tage bleiben, die Viertelstunden dazu gibt es nicht mehr', [round(x_['ist'], 1) for x_ in nutzen.tage_lesen(pt_).values()] == [7.0, round(i5, 1)] and r5['tage'] == 2, (nutzen.tage_lesen(pt_), r5))
        param_kosten(_M44(), j4_, False, True, dirpfad=tk_, verzeichnis=vk_, stellt=st_); nutzen.tage_schreiben(pt_, alt5); b5 = open(pt_, 'rb').read(); r5 = param_kosten(_M44(), j4_, False, True, dirpfad=tk_, verzeichnis=vk_, stellt=st_)
        check('kosten_tage: ohne schreiben bleibt sie, wie sie ist', open(pt_, 'rb').read() == b5 and r5['tage'] is None, r5)
        open(pt_, 'w').write('kaputt'); r5 = k5(_M44(), j4_)
        check('kosten_tage: ist sie keine mehr, wird sie beiseite gelegt und neu angefangen', list(nutzen.tage_lesen(pt_)) == ['2026-10-11'] and open(pt_ + '.kaputt').read() == 'kaputt' and r5['status'] == 'OK', r5)
        ko5 = os.path.join(td44, 'kopie.csv'); nutzen.tage_schreiben(ko5, {d_: dict(t5['2026-10-11'], d=d_, ist=5.0) for d_ in ('2024-02-28', '2024-02-29')}); os.environ['ES_APP_KOSTEN_TAGE'] = ko5
        try:
            nutzen.tage_schreiben(pt_, alt5); k5(_M44(), j4_); a5 = {d_: round(x_['ist'], 1) for d_, x_ in nutzen.tage_lesen(pt_).items()}
            open(pt_, 'w').write('kaputt'); k5(_M44(), j4_); b5 = list(nutzen.tage_lesen(pt_)); os.remove(pt_); k5(_M44(), j4_); c5 = list(nutzen.tage_lesen(pt_))
            check('kosten_tage: was hier fehlt, kommt aus der Kopie der App, was hier steht, gilt', a5 == {'2024-02-28': 5.0, '2024-02-29': 7.0, '2026-10-11': round(i5, 1)} and b5 == c5 == ['2024-02-28', '2024-02-29', '2026-10-11'], (a5, b5, c5))
            v5 = lambda o_: {'2024-02-29': dict(t5['2026-10-11'], d='2024-02-29', ohne=o_)}; o5 = []
            for hier_, dort_ in ((None, 3.0), (3.0, None), (4.0, 3.0)):
                nutzen.tage_schreiben(pt_, v5(hier_)); nutzen.tage_schreiben(ko5, v5(dort_)); k5(_M44(), j4_); o5.append(nutzen.tage_lesen(pt_)['2024-02-29']['ohne'])
            check('kosten_tage: fehlt hier nur der Vergleich, kommt der Tag auch aus der Kopie, sonst nie', o5 == [3.0, 3.0, 4.0], o5)
            os.remove(pt_); open(ko5, 'w').write('kaputt'); r5 = k5(_M44(), j4_); check('kosten_tage: eine kaputte Kopie stoert nicht', r5['status'] == 'OK' and r5['tage'] == 1 and open(ko5).read() == 'kaputt', r5)
        finally:
            del os.environ['ES_APP_KOSTEN_TAGE']
        os.remove(pt_); os.makedirs(pt_); r5 = k5(_M44(), j4_)
        check('kosten_tage: laesst sie sich nicht lesen, steht das im Status, und niemand schreibt darueber', r5['status'].startswith('FEHLER') and os.path.isdir(pt_) and r5['n'] == 1, r5); os.rmdir(pt_)
        kw5 = []; echt_kw_ = basis_anlage.kennwert; basis_anlage.kennwert = lambda platz_, name_: kw5.append((platz_, name_)) or {'kap_kwh': 10.0}.get(name_)
        try:
            k5(_M44(), j4_)
        finally:
            basis_anlage.kennwert = echt_kw_
        check('kosten_tage: gerechnet mit den Angaben des Standorts zum Hausakku', ('hausakku', 'kap_kwh') in kw5 and nutzen.tage_lesen(pt_)['2026-10-11']['ohne'] is not None, (kw5, nutzen.tage_lesen(pt_)))
        E4['netz'] = ('W', []); os.remove(os.path.join(tk_, 'kosten.csv')); r5 = k5(_M44(), j4_ + dt.timedelta(days=1))
        check('kosten: ohne Netzzaehler nie ein Tag', r5['neu'] == 0 and not os.path.exists(os.path.join(tk_, 'kosten.csv')) and 'netz fehlt' in r5['text'], r5)
        E4['netz'] = echt_; r5 = k5(_M45(), j4_); check('kosten: HA faellt aus -> FEHLER im Status, wirft nicht', r5['status'] == 'FEHLER: timed out', r5)
        r5 = k5(_M44(), j4_ + dt.timedelta(days=9)); check('kosten: ohne Preis kein Tag, der Grund steht da', r5['neu'] == 0 and 'kein Preis bekannt' in r5['text'] and r5['status'].startswith('ZU WENIG'), r5)
        class _Z44:   # zaehlt die Abfragen
            def __init__(self): self.n = 0
            def get(self, p_): self.n += 1; return _HA44().get(p_)
        class _M46:
            def __init__(self): self.ha, self.zg_verlauf = _Z44(), {}
        mz_ = _M46(); zg_tag(mz_, za4.date(), zg_quellen(), zg_plan(za4.date(), vt_)); nz_ = mz_.ha.n; r5 = ko_tag(mz_, za4.date(), zg_quellen(), p5)
        check('kosten: was das Zeugnis geholt hat, holt niemand noch einmal', nz_ > 5 and mz_.ha.n == nz_ and r5 == ko_tag(_M44(), za4.date(), zg_quellen(), p5), (nz_, mz_.ha.n))
        mz_ = _M46(); mz_.zg_frist = time.monotonic() - KO['dazu_s'] - 1; os.remove(os.path.join(tk_, 'kosten.csv')) if os.path.exists(os.path.join(tk_, 'kosten.csv')) else None; r5 = k5(mz_, j4_)
        check('kosten: die Frist gilt fuer Zeugnis und Kosten zusammen', r5['neu'] == 0 and mz_.ha.n == 0 and 'zu langsam' in r5['text'], (r5, mz_.ha.n))
        mz_ = _M46(); H_ = ZgHoler(mz_, za4, zb4, time.monotonic() + 7.0); H_.hole('wp1'); t7_ = mz_.ha.zeit_s; H_.frist += 1000.0; H_.zahlen('bat')
        check('kosten: eine einzelne Abfrage haengt hoechstens so lange, wie die Frist noch laeuft', 5.0 < t7_ <= 7.0 and mz_.ha.zeit_s == HA.zeit_s == 120.0, (t7_, mz_.ha.zeit_s))
        import inspect
        q_ = inspect.getsource(lauf); check('kosten: Zeugnis und Kosten laufen, wenn die Lernwerte geschrieben und gemeldet sind', 0 < q_.index('js_schreiben(doc)') < q_.index('sensor_melden(') < q_.index('zeugnis_kosten(m, jetzt') < q_.rindex('js_schreiben(doc)'))
        zk_ = {k_: G_[k_] for k_ in ('param_zeugnis', 'param_kosten')}; G_['param_zeugnis'] = lambda *a_: 1 / 0; G_['param_kosten'] = lambda *a_: {'status': 'OK'}
        try:
            mz_ = _M46(); mz_.ha.zeit_s = 3.0; r5 = zeugnis_kosten(mz_, j4_, False, True)
        finally:
            G_.update(zk_)
        check('kosten: scheitert das eine, laeuft das andere, danach gilt wieder die normale Zeitgrenze', r5[0]['status'].startswith('FEHLER') and r5[1] == {'status': 'OK'} and mz_.ha.zeit_s == 120.0, r5)
        KOSTEN_ = G_['KOSTEN']; G_['KOSTEN'] = False
        # LADEZIEL_KOSTEN_V1: dieselben Dateien, die Zeugnis und Kosten schreiben; Fahrten vom Verteiler
        from basis import ladeziel as ladeziel_
        lh_ = os.path.join(td44, 'lz'); lm_ = os.path.join(lh_, 'modell'); os.makedirs(os.path.join(lh_, 'verteiler')); os.makedirs(lm_); l0_ = fest(j4_).replace(hour=0, minute=0, second=0, microsecond=0) - dt.timedelta(days=20)
        for n_, K_, Z_ in (('zeugnis.csv', zeugnis.KOPF_ROH, [dict(stunde=(l0_ + dt.timedelta(hours=h_)).isoformat(), bezug_ist=0.4, einsp_ist=2.6 if h_ % 24 in range(10, 15) else 0.0, laden_ist=0.0, entladen_ist=0.0, auto_ist=0.0) for h_ in range(480)]),
                           ('kosten.csv', nutzen.KOPF_ROH, [dict(viertel=(l0_ + dt.timedelta(minutes=15 * h_)).isoformat(), preis_ct=30.0 if h_ % 96 > 19 else 20.0, verg_ct=8.0) for h_ in range(1920)])):
            with open(os.path.join(lm_, n_), 'w', newline='') as f_:
                w_ = csv.DictWriter(f_, K_); w_.writeheader(); w_.writerows(Z_)
        lt_ = lambda d_, h_: (l0_ + dt.timedelta(days=d_, hours=h_)).isoformat(timespec='minutes'); lf_ = os.path.join(lh_, 'verteiler', 'fahrten.json'); la_ = lambda: param_ladeziel(None, j4_, True, True, dirpfad=lm_, heim=lh_)
        check('ladeziel: ohne Fahrten nichts zu rechnen, keine Datei', la_()['status'].startswith('ZU WENIG') and not os.path.exists(os.path.join(lm_, 'ladeziel.json')))
        with open(lf_, 'w') as f_:
            json.dump({'autos': {'db:1': {'seit': lt_(-1, 0), 'fahrten': [{'ab': lt_(d_, 7), 'an': lt_(d_, 17), 'kwh': 6.0} for d_ in range(20) if d_ % 7 < 5], 'ziele': {lt_(d_, 7): [80.0, 1] for d_ in range(20)},
                                          'evcc': {'kap': 60.0, 'kw': 11.0, 'min': 0.0, 'grenze': 80.0, 'akku': False, 'titel': 'Kombi'}}}}, f_)
        from basis import gemeinsam as gem_   # der Pruefort (Rechner vor dem Einspielen) hat das Rechenpaket nicht
        def ohne_():
            raise ImportError('nicht installiert')
        paket_ = gem_._paket; gem_._paket = ohne_
        try: r6 = la_()
        finally: gem_._paket = paket_
        check('ladeziel: ohne Rechenpaket AUS, kein Fehler, keine Datei', r6['status'] == 'AUS: ohne Rechenpaket' and not os.path.exists(os.path.join(lm_, 'ladeziel.json')), r6)
        try: gem_._paket(); mit_ = True
        except ImportError: mit_ = False; print('HINWEIS ladeziel: hier ohne Rechenpaket, der Betrag ist nicht nachgerechnet')
        r6 = la_() if mit_ else {}; d6 = json.load(open(os.path.join(lm_, 'ladeziel.json'))) if r6.get('status') == 'OK' else {}
        if mit_: check('ladeziel: der Lauf schreibt den Betrag, aber weder Fahrzeiten noch den Namen des Autos', r6['n'] == 1 and list(d6['letzte'].values())[0]['eur'] > 0.5 and list(d6['letzte'].values())[0]['tage'] == 20 and 'Kombi' not in json.dumps(d6) + r6['text'] and not re.search(r'\d\d:\d\d', json.dumps(d6) + r6['text']), (r6, d6))
        if mit_: check('ladeziel: der Schluessel verraet den Namen in evcc nicht', list(d6['letzte']) == [ladeziel_.kuerzel('db:1')] and 'db:1' not in json.dumps(d6))
        HOME_, G_['HOME'], G_['DIR'], DIR_ = G_['HOME'], os.path.join(lh_, 'leer'), lm_, G_['DIR']; os.environ['ES_APP_FAHRTEN'] = lf_
        if mit_: os.remove(os.path.join(lm_, 'ladeziel.json'))
        try: r7 = param_ladeziel(None, j4_, True, True); check('ladeziel: in der App liegen die Fahrten in einem anderen Heim', (r7['n'] == 1 and os.path.exists(os.path.join(lm_, 'ladeziel.json'))) if mit_ else r7['status'] == 'AUS: ohne Rechenpaket', r7)
        finally: G_['HOME'], G_['DIR'] = HOME_, DIR_; del os.environ['ES_APP_FAHRTEN']
        G_['LADEZIEL_KOSTEN'] = False; check('ladeziel: Schalter aus', la_()['status'].startswith('AUS')); G_['LADEZIEL_KOSTEN'] = True
        check('kosten: Schalter aus', param_kosten(None, j4_, True, True)['status'].startswith('AUS')); G_['KOSTEN'] = KOSTEN_
    finally:
        G_['hb_da'], G_['_ohne_platz'], G_['zg_quellen'], basis_anlage.dinge, basis_anlage.hat_platz = alt44; _gl.standort_lesen = alt_gl
        shutil.rmtree(td44, ignore_errors=True)
    zz21 = [dict(z21, datum='2026-10-%02d' % d_) for d_ in range(1, 6)]
    check('tag: 5 gueltige Tage -> OK = Median, Grenzen wie V20', ergebnis(zz21, HT['grenzen'][0], HT['grenzen'][1], 'haus_kw_k')['status'] == 'OK')
    # ---- V21 PM_LEER_V1 ----
    zl = pm_fall(plan19, dict(R19, **{E_DREI: [(Tp(12, 20, 55), '7.0'), (Tp(13, 6, 58), '0.0')]}), Tp(12, 21), Tp(13, 7))
    check('pm leer: Puffer am Ende 0,0 -> nicht gewertet (13./14.10. war gueltig)', zl['gueltig'] == 0 and zl['grund'].startswith('Puffer am Ende leer'), str(zl))
    z13 = {'datum': '2026-10-13', 'mess_von_kwh': '7.0', 'mess_bis_kwh': '0.0', 'fehl_kwh': '-1.5', 'gueltig': '1', 'grund': 'OK'}
    z12 = dict(z13, mess_bis_kwh='59.2')
    check('pm leer: die alte CSV-Zeile 13.10. wird im Speicher ungueltig, eine volle bleibt',
          pm_nachpruefen(z13)['gueltig'] == '0' and pm_nachpruefen(z12) == z12 and z13['gueltig'] == '1')
    PM_LEER = False
    try:
        check('pm leer: Gegenprobe Schalter aus -> wie V20 (gewertet)', pm_nachpruefen(z13)['gueltig'] == '1'
              and pm_fall(plan19, dict(R19, **{E_DREI: [(Tp(12, 20, 55), '7.0'), (Tp(13, 6, 58), '0.0')]}), Tp(12, 21), Tp(13, 7))['gueltig'] == 1)
    finally:
        PM_LEER = True
    check('pm leer: Schalter an', PM_LEER is True)
    # ---- V23 RAUM_TAU_V1 ----
    T23 = lambda d_, h_: fest(dt.datetime(2026, 10, d_, h_, 0, tzinfo=TZ))
    a23, b23 = T23(18, 19), T23(19, 8)
    def R23(tau=100.0, puffer=5.0, abg=30.0, steigt=False, ta=5.0):
        v0 = a23 - dt.timedelta(hours=2); rr = []; t_ = 22.0; x_ = a23
        while x_ <= b23:
            rr.append((x_, '%.4f' % t_)); t_ = t_ + 0.05 if steigt else t_ - (t_ - ta) / tau; x_ += dt.timedelta(hours=1)
        return {E_RAUM: [(v0, '22.0')] + rr, E_TA: [(v0, str(ta))], E_DREI: [(v0, str(puffer))], E_ABG: [(v0, str(abg))]}
    z23 = rt_fall(R23(), a23, b23)
    check('tau: Nacht 19-08, Raum faellt mit tau 100 gegen 5 C, Puffer 5 kWh -> tau ~100 aus 13 h, gueltig',
          z23['gueltig'] == 1 and abs(z23['tau_h'] - 100.0) < 2.0 and z23['stunden'] == 13, str(z23))
    check('tau: Gegenprobe tau 40 -> ~40', abs(rt_fall(R23(tau=40.0), a23, b23)['tau_h'] - 40.0) < 2.0)
    check('tau: Puffer 50 kWh / Raum steigt / Holz -> je ungueltig',
          [rt_fall(R23(**k_), a23, b23)['gueltig'] for k_ in ({'puffer': 50.0}, {'steigt': True}, {'abg': 80.0})] == [0, 0, 0])
    check('tau: tau 10 h -> ausserhalb der Grenzen, ungueltig', rt_fall(R23(tau=10.0), a23, b23)['grund'].startswith('tau'))
    check('tau: Fenster 09:00 -> gestern 19 bis heute 08; 08:00 -> die Nacht davor',
          rt_fenster(T23(19, 9)) == (T23(18, 19), T23(19, 8)) and rt_fenster(T23(19, 8)) == (T23(17, 19), T23(18, 8)))
    zz23 = [dict(z23, datum='2026-10-%02d' % d_, tau_h=t_) for d_, t_ in zip(range(1, 6), (500.0, 100.0, 400.0, 200.0, 300.0))]
    r23 = rt_ergebnis(zz23)
    check('tau: 5 gueltige -> OK, Wert = unteres Quartil 200 (Median waere 300)', r23['status'] == 'OK' and r23['wert'] == 200.0 and r23['median'] == 300.0, str(r23.get('wert')))
    check('tau: 4 gueltige -> ZU WENIG, kein Wert', rt_ergebnis(zz23[:4])['wert'] is None)
    td23 = tempfile.mkdtemp()
    try:
        r23p = param_raum_tau(_M20(), T23(19, 9), True, True, dirpfad=td23)
        check('tau: param ohne Daten -> 10 ungueltige Naechte in raum_tau.csv, ZU WENIG, kein Wurf', r23p['neu'] == 10 and r23p['wert'] is None
              and len(lese_csv(os.path.join(td23, 'raum_tau.csv'))) == 10)
        check('tau: zweiter Lauf -> keine neue Zeile', param_raum_tau(_M20(), T23(19, 12), True, True, dirpfad=td23)['neu'] == 0)
    finally:
        shutil.rmtree(td23, ignore_errors=True)
    check('tau: Schalter an', RAUM_TAU is True)
    # ---- S6 MESSREIHE_V1: der Rahmen
    td6 = tempfile.mkdtemp()
    try:
        pf6 = os.path.join(td6, 'unter', 'r.csv'); k6 = ['datum', 'wert', 'gueltig', 'grund']
        m6 = Messreihe(pf6, k6)
        check('reihe: neue Datei -> alt leer, da leer', m6.alt == [] and m6.da == set())
        m6.schreibe([{'datum': '2026-10-01', 'wert': 1.5, 'gueltig': 1, 'grund': 'OK'}], False)
        check('reihe: schreiben aus -> keine Datei', not os.path.exists(pf6))
        m6.schreibe([], True)
        check('reihe: nichts Neues -> keine Datei', not os.path.exists(pf6))
        m6.schreibe([{'datum': '2026-10-01', 'wert': 1.5, 'gueltig': 1, 'grund': 'OK'}], True)
        m6b = Messreihe(pf6, k6); m6b.schreibe([{'datum': '2026-10-02', 'wert': '', 'gueltig': 0, 'grund': 'x, y'}], True)
        b6 = open(pf6, 'rb').read()
        check('reihe: Ordner angelegt, Kopf genau einmal, Zeilen am Ende, CSV-Quoting', b6 == b'datum,wert,gueltig,grund\r\n2026-10-01,1.5,1,OK\r\n2026-10-02,,0,"x, y"\r\n', repr(b6))
        open(pf6 + 'x', 'w').close(); Messreihe(pf6 + 'x', k6).schreibe(m6b.alt, True); open(pf6 + 'x', 'ab').write(b'2026-10-0'); Messreihe(pf6 + 'x', k6).schreibe(m6b.alt, True)
        check('reihe: leere Datei bekommt ihren Kopf, eine abgerissene Zeile bleibt fuer sich', open(pf6 + 'x', 'rb').read() == b'datum,wert,gueltig,grund\r\n2026-10-01,1.5,1,OK\r\n2026-10-0\r\n2026-10-01,1.5,1,OK\r\n')
        m6c = Messreihe(pf6, k6)
        check('reihe: zweites Lesen -> da kennt beide Daten', m6c.da == {'2026-10-01', '2026-10-02'} and len(m6c.alt) == 2)
        bu6 = io.StringIO(); so6 = sys.stdout; sys.stdout = bu6
        try:
            m6c.zeige(m6c.alt, False, lambda z: None if z['gueltig'] == '0' else 'Z ' + z['datum'])
            m6c.zeige(m6c.alt, True, lambda z: 'still ' + z['datum'])
        finally:
            sys.stdout = so6
        check('reihe: zeigen -- None bleibt still, still zeigt nichts', bu6.getvalue() == 'Z 2026-10-01\n', repr(bu6.getvalue()))
    finally:
        shutil.rmtree(td6, ignore_errors=True)
    check('S6: abgenommene Schalter weg, offene da', not any(n_ in globals() for n_ in ('HAUS_KWK', 'HAUS_TAG', 'HW', 'platz_fall', 'param_platz', 'param_haus_kwk'))
          and all(n_ in globals() for n_ in ('PM_LEER', 'PM_ANHEBUNG', 'HINWEIS_KLARTEXT', 'RAUM_TAU'))
          and not any(n_ in globals() for n_ in ('GUETE_ISG', 'BUCHUNG_AB', 'HK_KAPPEN', 'PUFFER_MORGEN', 'LERN_BUCHUNG', 'URLAUB_LERN')))
    # URLAUB_LERN_V1
    _tz1, _tz2 = dt.timezone(dt.timedelta(hours=1)), dt.timezone(dt.timedelta(hours=2))
    _u = lambda s, bis, ab=None: (s, {'aktiv': True, 'bis': bis, **({'absenken_ab': ab} if ab else {})})
    _bis = '2026-10-24T12:00+01:00'
    _pl = [(dt.datetime(2026, 10, 16, 20, 0, tzinfo=_tz2), {'aktiv': False}),
           _u(dt.datetime(2026, 10, 16, 22, 0, tzinfo=_tz2), _bis, '2026-10-17T04:00+02:00'),   # aktiv, aber noch nicht abgesenkt
           _u(dt.datetime(2026, 10, 17, 4, 6, tzinfo=_tz2), _bis), _u(dt.datetime(2026, 10, 21, 9, 36, tzinfo=_tz1), _bis)]
    _z = urlaub_merken(_pl, [])
    check('urlaub: Beginn = erster abgesenkter Plan, Ende = Ankunft, eine Zeile', len(_z) == 1 and _z[0]['an'] == '2026-10-17T04:06:00+02:00'
          and _z[0]['ende'] == '2026-10-24T12:00:00+01:00', str(_z))
    _z2 = urlaub_merken(_pl + [(dt.datetime(2026, 10, 22, 15, 0, tzinfo=_tz1), {'aktiv': False, 'grund': 'vorbei'})], _z)
    check('urlaub: "Urlaub beenden" 22.10. 15:00 -> Ende dort, einmal', _z2[0]['ende'] == '2026-10-22T15:00:00+01:00' and _z2[0]['quelle'].count('beendet') == 1)
    _z3 = urlaub_merken(_pl + [(dt.datetime(2026, 10, 22, 15, 0, tzinfo=_tz1), {'aktiv': False})], _z2)
    check('urlaub: derselbe Lauf noch einmal -> unveraendert', _z3 == _z2)
    _z4 = urlaub_merken([], [dict(z) for z in URLAUB_SAAT])
    check('urlaub: ohne Plan-Dateien bleibt die Saat, Beginn 17.10. 04:00', len(_z4) == 1 and _z4[0]['an'] == '2026-10-17T04:00:00+02:00')
    check('urlaub: alte Plan-Dateien verlieren nichts (Saat + spaeterer Plan -> Beginn bleibt 04:00)',
          urlaub_merken(_pl[-1:], [dict(z) for z in URLAUB_SAAT])[0]['an'] == '2026-10-17T04:00:00+02:00')
    _fw = urlaub_fenster(_z4)
    check('urlaub: Fenster bis Ankunft + 12 h', _fw == [(_zeit('2026-10-17T04:00:00+02:00'), _zeit('2026-10-25T00:00:00+01:00'))], str(_fw))
    check('urlaub: kaputte Zeile faellt weg', urlaub_fenster([{'an': 'x', 'ende': '2026-10-24T12:00+01:00'}]) == [])
    _nz = [{'datum': '2026-10-%02d' % d, 'abw_mit_kwh': w, 'gueltig': '1', 'grund': 'OK'} for d, w in ((13, 0.1), (16, 0.2), (17, -1.1), (20, -0.8), (24, 0.4))]
    _nu, _nn = urlaub_aus(_nz, _fw, NACHT['von_h'], 16)
    check('urlaub: Naechte 16.-24.10. (17->09) im Fenster ungueltig, 13.10. bleibt', [z['gueltig'] for z in _nu] == ['1', '0', '0', '0', '0'] and _nn == 4
          and _nz[1]['gueltig'] == '1', str([z['gueltig'] for z in _nu]))
    check('urlaub: ohne Fenster dieselben Zeilen (V23)', urlaub_aus(_nz, [], 17, 16) == (_nz, 0))
    _hz = [{'datum': '2026-10-18', 'pumpe': 'Aus', 'gueltig': '1'}, {'datum': '2026-10-18', 'pumpe': 'Ein', 'gueltig': '1'}]
    _hu = urlaub_aus(_hz, _fw, HK['start_h'], HK['dauer_h'], nur=lambda z: z.get('pumpe') == 'Ein')[0]
    check('urlaub: Hauskreis nur Pumpe Ein ungueltig, K_STEH (Aus) bleibt', [z['gueltig'] for z in _hu] == ['1', '0'])
    _ev = [(dt.datetime(2026, 10, d, 10, 0, tzinfo=_tz2), 1.0, 1) for d in (11, 13, 15, 17)] + [(dt.datetime(2026, 10, 25, 18, 0, tzinfo=_tz1), 1.0, 1)]
    _g0 = geraet_modell(_ev, None); _g1 = geraet_modell(_ev, None, fenster=_fw)
    check('urlaub: Geraet -- der Abstand 17.10.->25.10. zaehlt nicht, 15.->17.10. (Lauf am Abreisemorgen) schon',
          _g0['n'] == 4 and _g1['abstaende_tage'] == [2.0, 2.0, 2.0] and max(_g0['abstaende_tage']) > 8, '%s / %s' % (_g0['abstaende_tage'], _g1['abstaende_tage']))
    check('urlaub: Geraet ohne Fenster = V23', geraet_modell(_ev, None, fenster=[]) == _g0)
    # GERAET_PAUSE_V1, LERN_AUSNAHME_V1
    _j = fest(dt.datetime(2026, 12, 22, 9, 41, tzinfo=TZ))
    _gs = lambda tage, st, **k: dict({'status': 'OK', 'letztes': (_j - dt.timedelta(days=tage)).isoformat(), 'stichprobe_tage': st}, **k)
    _S = [5.99, 13.927, 23.927]
    check('pause: Sauna nach 88 Tagen', geraet_pause('Sauna', _gs(88, _S), _j) == 'PAUSE: seit 88 Tagen kein Lauf')
    check('pause: Grenze = das Doppelte des laengsten Abstands', geraet_pause('Sauna', _gs(47.8, _S), _j) == 'OK' and geraet_pause('Sauna', _gs(47.9, _S), _j).startswith('PAUSE'))
    check('pause: Trockner nach 17 Tagen laeuft weiter', geraet_pause('Trockner', _gs(16.8, [0.884, 6.259, 13.049, 14.144]), _j) == 'OK')
    check('pause: taegliches Geraet erst nach 14 Tagen', geraet_pause('Spueler', _gs(13.9, [1, 1, 2]), _j) == 'OK' and geraet_pause('Spueler', _gs(14.1, [1, 1, 2]), _j).startswith('PAUSE'))
    check('pause: Urlaub zaehlt nicht mit', geraet_pause('Spueler', _gs(20, [1, 1, 2]), _j, [(_j - dt.timedelta(days=15), _j - dt.timedelta(days=5))]) == 'OK')
    check('pause: ZU WENIG bleibt ZU WENIG', geraet_pause('X', _gs(99, [1], status='ZU WENIG: 1'), _j) == 'ZU WENIG: 1' and geraet_pause('X', {'status': 'OK', 'letztes': None, 'stichprobe_tage': [1, 2]}, _j) == 'OK')
    check('pause: der lange Abstand lehrt nichts, ein neuer Rhythmus schon', pausen_raus(_S + [88.0]) == _S and pausen_raus(_S + [88.0, 90.0]) == _S + [88.0, 90.0] and pausen_raus([1.0, 60.0]) == [1.0, 60.0])
    _td_a = tempfile.mkdtemp(); _pa = os.path.join(_td_a, 'a.json')
    _zf = [{'datum': '2026-12-%02dT10:00:00+01:00' % i_, 'faktor': 0.8 + (0.1 if i_ > 3 else 0.0), 'gueltig': 1} for i_ in range(1, 7)]
    try:
        _w0 = ergebnis(_zf, 0.5, 1.0)
        open(_pa, 'w').write(json.dumps({'fassung': 'LERN_AUSNAHME_V1', 'tage': {'2026-12-06': {}}, 'geraete': {'Ofen': {}}})); ausnahmen_setzen(_pa)
        _w1 = ergebnis(_zf, 0.5, 1.0)
        check('ausnahme: der Tag zaehlt nicht mit', (_w0['n'], _w1['n'], _w1['wert']) == (6, 5, 0.8) and all(not str(f_['datum']).startswith('2026-12-06') for f_ in _w1['faelle']))
        check('ausnahme: auch neben einem zensierten Fall', ergebnis_zensiert([dict(z_, puffer_kwh=160.0) for z_ in _zf], [{'datum': '2026-12-06T12:00:00+01:00', 'puffer_kwh': 170.0}], 100.0, 200.0)['n'] == 5)
        check('ausnahme: Fenster des Tages in Ortszeit', [(a_.isoformat(), (b_ - a_).total_seconds()) for a_, b_ in ausnahme_fenster()] == [('2026-12-06T00:00:00+01:00', 86400.0)])
        _ev6 = [(fest(dt.datetime(2026, 12, d_, 10, tzinfo=TZ)), k_, 1) for d_, k_ in ((2, 1.0), (4, 1.0), (6, 9.0))]; _g6 = geraet_modell(_ev6, None)
        check('ausnahme: ein Lauf am Tag zaehlt nicht fuer die Menge, bleibt aber der letzte', _g6['kwh'] == 1.0 and _g6['letztes'][:10] == '2026-12-06' and _g6['wochentag_w'] == geraet_modell(_ev6[:2], None)['wochentag_w'])
        check('ausnahme: Stand der Datei fuer die App', AUSNAHME['ns'] == os.lstat(_pa).st_mtime_ns)
        check('ausnahme: Geraet von Hand', geraet_pause('Ofen', _gs(1, [1, 2]), _j) == 'PAUSE: von Hand ausgenommen')
        _pw = lambda: {'entlade_faktor': {'status': 'OK', 'wert': 0.8, 'n': 9}, 'satt_puffer_kwh': {'status': 'OK', 'wert': 150.0}, 'platz_faktor': {'status': 'ZU WENIG: 1', 'wert': None}, 'k_steh_kwh_h_k': {'status': 'OK', 'wert': 0.01}, 'haushalt': {'status': 'OK', 'geraete': {}}, 'heizbedarf': {'status': 'OK', 'wert': None}}
        _an = lambda w_: (open(_pa, 'w').write(json.dumps({'fassung': 'LERN_AUSNAHME_V1', 'tage': {}, 'geraete': {}, 'werte': w_})), ausnahmen_setzen(_pa), lernen_anhalten(_pw()))[2]
        check('lernen aus: einzeln, der Rest gilt weiter', _an({'akku': {'aus': {'um': 'x'}}}) == dict(_pw(), entlade_faktor={'status': 'AUS: von Hand angehalten', 'wert': None, 'gelernt': 0.8, 'n': 9}))
        _al = _an({'alles': {'aus': {'um': 'x'}}})
        check('lernen aus: alles, nur was der Plan als Lernwert liest', [_al[k_]['status'][:3] for k_ in ('entlade_faktor', 'satt_puffer_kwh', 'platz_faktor', 'k_steh_kwh_h_k', 'haushalt', 'heizbedarf')] == ['AUS', 'AUS', 'ZU ', 'OK', 'OK', 'OK'], _al)
        check('lernen aus: zurueckgenommen gilt alles wieder', _an({'akku': {}, 'wp': 5}) == _pw() and _an([]) == _pw())
        open(_pa, 'w').write('{'); ausnahmen_setzen(_pa)
        check('ausnahme: kaputte Datei -> keine; zurueckgenommen zaehlt der Tag wieder', (AUSNAHME['tage'], AUSNAHME['geraete']) == (set(), set()) and ergebnis(_zf, 0.5, 1.0) == _w0)
    finally:
        ausnahmen_setzen(os.path.join(_td_a, 'nie')); shutil.rmtree(_td_a)
    _tdu = tempfile.mkdtemp()
    try:
        _vz = os.path.join(_tdu, 'v'); os.makedirs(_vz)
        for s_, u_ in _pl:
            with open(os.path.join(_vz, 'plan_%s.json' % s_.strftime('%Y%m%d_%H%M')), 'w') as fh:
                json.dump({'stand': s_.isoformat(timespec='minutes'), 'attr': {'urlaub': u_}}, fh)
        open(os.path.join(_vz, 'plan_20261021_0951.json'), 'w').write('{kaputt')
        _pu = os.path.join(_tdu, 'urlaub.csv')
        _r = param_urlaub(dt.datetime(2026, 10, 21, 10, 0, tzinfo=_tz1), True, True, pfad=_pu, verzeichnis=_vz)
        _rz = lese_csv(_pu)
        check('urlaub: param -- Datei mit Saat, Beginn 04:00 bleibt, kaputter Plan stoert nicht, Status OK',
              _r['status'] == 'OK' and _r['n'] == 1 and len(_rz) == 1 and _rz[0]['an'] == '2026-10-17T04:00:00+02:00', str(_r))
        _m1 = os.path.getmtime(_pu); _r2 = param_urlaub(dt.datetime(2026, 10, 21, 10, 0, tzinfo=_tz1), True, True, pfad=_pu, verzeichnis=_vz)
        check('urlaub: param zweimal -> Datei unveraendert', _r2['neu'] == 0 and lese_csv(_pu) == _rz)
        _r3 = param_urlaub(dt.datetime(2026, 10, 21, 10, 0, tzinfo=_tz1), True, True, pfad=_pu, verzeichnis=os.path.join(_tdu, 'nie'))
        check('urlaub: ohne Plan-Ordner -> die Datei allein', _r3['n'] == 1 and _r3['status'] == 'OK')
    finally:
        shutil.rmtree(_tdu, ignore_errors=True)
    # ---- VERBRAUCHER_LISTE_V1 (V25): die Geraete des Profil-Lerners aus den Dingen ----
    _d0 = basis_anlage.dinge
    try:
        basis_anlage.dinge = lambda art=None: [{'id': 'a', 'rollen': {'w': 'sensor.a_w'}, 'kennwerte': {'name': 'Spuele'}}, {'id': 'b', 'rollen': {'w': 'sensor.b_w'}, 'kennwerte': {'kurz': 'B'}},
                                               {'id': 'c', 'rollen': {}, 'kennwerte': {'name': 'Ohne Plug'}}, {'id': 'd', 'rollen': {'w': 'sensor.d_w'}, 'kennwerte': {'name': 'Truhe'}}]
        check('Verbraucher: gelernt wird jedes Ding mit Kennwert name und Rolle w (Name, Entity ohne Domain), in der Reihenfolge des Standorts',
              pl_geraete() == [('Spuele', 'a_w'), ('Truhe', 'd_w')], pl_geraete())
        basis_anlage.dinge = lambda art=None: []
        check('Verbraucher: kein Verbraucher -> nichts zu lernen', pl_geraete() == [])
        basis_anlage.dinge = lambda art=None: [{'id': 'g%d' % i_, 'rollen': {'w': 'sensor.g%d_w' % i_}, 'kennwerte': {'name': 'Geraet %d' % i_}} for i_ in range(8)]
        check('Verbraucher: acht Verbraucher mit name -> acht gelernte Geraete', pl_geraete() == [('Geraet %d' % i_, 'g%d_w' % i_) for i_ in range(8)])
        _o = []; basis_anlage.dinge = lambda art=None: [{'id': 'a', 'rollen': {'w': 'sensor.a_w'}, 'kennwerte': {'name': 'Spuele'}}, {'id': 'c', 'rollen': {}, 'kennwerte': {'name': 'Ohne Plug'}},
                                                       {'id': 's', 'rollen': {}, 'kennwerte': {'name': 'Sauna', 'ausser_grundlast': True}}, {'id': 'e', 'rollen': {'w': 'kaputt'}, 'kennwerte': {'name': 'Kein Punkt'}}]
        check('Verbraucher: name ohne Rolle w -> in ohne (ausser ausser_grundlast), in der Reihenfolge des Standorts', pl_geraete(_o) == [('Spuele', 'a_w')] and _o == ['Ohne Plug', 'Kein Punkt'], _o)
        _j = dt.datetime(2026, 9, 29, 9, 25).astimezone(); _s = lambda oid: [(1.0e9 + 60 * i_, 0.0) for i_ in range(3)]
        _r = param_profile(False, True, pfad=os.path.join(os.sep, 'nicht', 'da.json'), holen=_s, jetzt=_j)
        check('Verbraucher: name ohne Rolle w -> FEHLER im Status (zaehlt im Kern), Namen genannt, nie still', str(_r['status']).startswith('FEHLER: Verbraucher mit name ohne Rolle w (nicht gelernt): Ohne Plug, Kein Punkt') and 'Sauna' not in _r['status'], _r)
        basis_anlage.dinge = lambda art=None: [{'id': 'a', 'rollen': {'w': 'sensor.a_w'}, 'kennwerte': {'name': 'Spuele'}}, {'id': 's', 'rollen': {}, 'kennwerte': {'name': 'Sauna', 'ausser_grundlast': True}}]
        _r = param_profile(False, True, pfad=os.path.join(os.sep, 'nicht', 'da.json'), holen=_s, jetzt=_j)
        check('Verbraucher: Sauna (ausser_grundlast) ohne Plug ist kein Fehler', not str(_r['status']).startswith('FEHLER'), _r)
        def _wirft(art=None): raise ValueError('Ding x kaputt')
        basis_anlage.dinge = _wirft
        try:
            param_profile(False, True, holen=lambda oid: []); check('Verbraucher: fehlerhafter Standort muss werfen', False)
        except ValueError as x_:
            check('Verbraucher: ein fehlerhafter Standort wirft im Block profile (lauf -> FEHLER), nie still ohne Geraete', 'Ding x kaputt' in str(x_), str(x_))
    finally:
        basis_anlage.dinge = _d0
    selftest_status_wort(check)
    selftest_u7(check)   # LERNER_DING_V1
    selftest_decke_zensiert(check)   # DECKE_ZENSIERT_V1
    print('SELBSTTEST %s: %d ok / %d FEHL' % (VERSION, ok, fehl))
    return fehl == 0


def selftest_decke_zensiert(check):
    """DECKE_ZENSIERT_V1: Kaplan-Meier, Auswahl der zensierten Stopps, Gleichheit ohne Zensur, die zwei Gegenproben der Ratsche (Folge von Decke-Stopps
    senkt den Wert nie; eine Ratsche mit wahrer WPM: der Wert bleibt am wahren Median -- ohne die zensierten Faelle faellt er) und param_satt mit Schalter.
    Erfundene Zahlen (kein Standort)."""
    T0 = dt.datetime(2026, 12, 1, 12, 0, tzinfo=TZ)
    iso = lambda k: (T0 + dt.timedelta(hours=k)).isoformat(timespec='seconds')
    for xs in ([160.7, 159.9, 150.8], [1.0, 2.0, 3.0, 4.0], [5.0, 1.0, 3.0, 3.0, 9.0, 7.0], [2.0, 2.0, 2.0, 5.0], [4.0]):
        check('DZ1 km_median ohne Zensur = statistics.median %s' % xs, abs(km_median([(x, False) for x in xs])[0] - statistics.median(xs)) < 1e-9,
              km_median([(x, False) for x in xs]))
    check('DZ2 km_median nicht bestimmt (mehr als die Haelfte oben zensiert) -> None, Untergrenze groesste Zensurgrenze',
          km_median([(150.0, False), (152.0, False), (160.0, True), (161.0, True), (163.0, True), (162.0, True)]) == (None, 163.0))
    check('DZ3 km_median S genau 0,5 ohne Ereignis darueber -> nicht bestimmt, Untergrenze die groesste Zensurgrenze (nie die Mitte darunter; SOLL 7)',
          km_median([(150.0, False), (152.0, False), (154.0, False), (160.0, True), (161.0, True), (162.0, True)]) == (None, 162.0))
    _zp7 = [(x, False) for x in (140.0, 142.0, 144.0, 145.0, 146.0, 147.0, 148.8)] + [(x, True) for x in (150.1, 155.0, 158.0, 160.0, 163.0, 165.0, 167.9)]
    check('DZ8 Zweitpruefer SOLL 7: S genau 0,5 ohne Ereignis darueber -> nicht bestimmt, groesste Zensurgrenze (nie eine alte niedrige)', km_median(_zp7) == (None, 167.9), km_median(_zp7))
    ev = [{'datum': iso(k), 'puffer_kwh': 150.0 + (k * 7) % 26, 'gueltig': 1} for k in range(20)] + [{'datum': iso(30), 'puffer_kwh': 170.0, 'gueltig': 0}]
    check('DZ4 ohne zensierten Fall: ergebnis_zensiert = ergebnis (Byte fuer Byte, V38)', ergebnis_zensiert(ev, [], 120.0, 200.0) == ergebnis(ev, 120.0, 200.0, 'puffer_kwh'))
    alt_z = [{'datum': iso(1), 'puffer_kwh': 199.0, 'gueltig': 1, 'zensiert': True}]
    check('DZ5 ein zensierter Fall aelter als die juengsten 14: wie ergebnis', ergebnis_zensiert(ev, alt_z, 120.0, 200.0) == ergebnis(ev, 120.0, 200.0, 'puffer_kwh'))
    st_ = [{'datum': iso(40), 'verdichter': 'on', 'klauseln': 'decke_plan', 'puffer_kwh': '161.4'},
           {'datum': iso(41), 'verdichter': 'on', 'klauseln': 'decke', 'puffer_kwh': '186.0'},
           {'datum': iso(42), 'verdichter': 'off', 'klauseln': 'decke_plan|satt', 'puffer_kwh': '161.0'},
           {'datum': iso(43), 'verdichter': 'on', 'klauseln': 'decke_plan', 'puffer_kwh': ''},
           {'datum': iso(44), 'verdichter': 'on', 'klauseln': 'ruecklauf|decke_plan', 'puffer_kwh': 162.0},
           {'datum': iso(45), 'verdichter': 'on', 'klauseln': 'netz', 'puffer_kwh': '150.0'}]
    zf = zensierte_faelle(st_)
    check('DZ6 zensiert nur: Klausel decke_plan, Verdichter an, Dreiklang lesbar (nie Einstellung, nie WPM schon aus, nie ohne Wert)',
          [(z['datum'], z['puffer_kwh']) for z in zf] == [(iso(40), 161.4), (iso(44), 162.0)] and all(z['zensiert'] for z in zf), zf)
    # Gegenprobe A: eine Folge von Decke-Stopps (jeder zensiert knapp ueber der geltenden Decke) senkt den Wert nie; die juengsten Satt-Faelle sind die
    # hohen (sie fallen zuerst aus dem Fenster). Gewoehnlich gezaehlt (Kontrolle) faellt derselbe Wert -- die Probe ist scharf.
    def folge(zensiert):
        e_ = [{'datum': iso(k), 'puffer_kwh': v, 'gueltig': 1} for k, v in enumerate([178.0, 176.0, 174.0, 172.0, 170.0, 168.0, 166.0, 164.0, 162.0, 160.0,
                                                                                        158.0, 156.0, 154.0, 152.0])]
        z_ = []; w = ergebnis(e_, 120.0, 200.0, 'puffer_kwh')['wert']; s_ = [w]
        for j in range(20):
            c = round(w + 0.3, 1)
            if zensiert:
                z_.append({'datum': iso(14 + j), 'puffer_kwh': c, 'gueltig': 1, 'zensiert': True})
                w = ergebnis_zensiert(e_, z_, 120.0, 200.0)['wert']
            else:
                e_.append({'datum': iso(14 + j), 'puffer_kwh': c, 'gueltig': 1})
                w = ergebnis(e_, 120.0, 200.0, 'puffer_kwh')['wert']
            s_.append(w)
        return s_
    fa, fg = folge(True), folge(False)
    check('DZ7 Gegenprobe: 20 Decke-Stopps hintereinander senken den Wert nie (165 -> %s)' % fa[-1], all(b >= a - 1e-9 for a, b in zip(fa, fa[1:])) and fa[-1] >= fa[0], fa)
    check('DZ8 Kontrolle: dieselben Stopps als gewoehnliche Faelle senken ihn (die Probe beisst)', any(b < a - 1e-9 for a, b in zip(fg, fg[1:])), fg)
    # Gegenprobe B: die Ratsche mit wahrer WPM (Satt-Punkte 150..175, wahrer Median 162,5): die Decke = der gelernte Wert; liegt der wahre Satt-Punkt
    # darueber, stoppt der Treiber an der Decke (zensiert bei Decke + 0,3), sonst schaltet die WPM selbst ab (gewoehnlicher Fall).
    def ratsche(mit):
        v_ = [150.0 + (i * 7) % 26 for i in range(94)]
        e_ = [{'datum': iso(k), 'puffer_kwh': v_[k], 'gueltig': 1} for k in range(14)]
        z_ = []; w = ergebnis(e_, 120.0, 200.0, 'puffer_kwh')['wert']; s_ = [w]
        for k in range(14, 94):
            d_ = min(w, 185.0)
            if v_[k] <= d_:
                e_.append({'datum': iso(k), 'puffer_kwh': v_[k], 'gueltig': 1})
            elif mit:
                z_.append({'datum': iso(k), 'puffer_kwh': round(d_ + 0.3, 1), 'gueltig': 1, 'zensiert': True})
            w = ergebnis_zensiert(e_, z_, 120.0, 200.0)['wert'] if mit else ergebnis(e_, 120.0, 200.0, 'puffer_kwh')['wert']
            s_.append(w)
        return s_
    ra, ro = ratsche(True), ratsche(False)
    check('DZ9 Gegenprobe Ratsche: 80 Laeufe an der eigenen Decke, der Wert bleibt am wahren Median 162,5 (min %s, Ende %s)' % (min(ra), ra[-1]),
          min(ra) >= 159.0 and ra[-1] >= 160.0, ra[::10])
    check('DZ10 Kontrolle: ohne die zensierten Faelle faellt er Lauf fuer Lauf (Ende %s)' % ro[-1], ro[-1] < 155.0, ro[::10])
    r_u = ergebnis_zensiert([{'datum': iso(0), 'puffer_kwh': 150.0, 'gueltig': 1}, {'datum': iso(1), 'puffer_kwh': 152.0, 'gueltig': 1}],
                            [{'datum': iso(2 + k), 'puffer_kwh': 160.0 + k, 'gueltig': 1, 'zensiert': True} for k in range(4)], 120.0, 200.0)
    check('DZ11 nicht bestimmt: Untergrenze 163, Status OK mit Grund, Faelle markiert', r_u['wert'] == 163.0 and r_u['median'] is None and r_u['status'].startswith('OK (zensiert: 4 von 6')
          and 'Untergrenze 163.0' in r_u['status'] and sum(1 for f_ in r_u['faelle'] if f_.get('zensiert')) == 4, r_u)
    r_k = ergebnis_zensiert([], [{'datum': iso(k), 'puffer_kwh': 210.0, 'gueltig': 1, 'zensiert': True} for k in range(5)], 120.0, 200.0)
    check('DZ12 Klemme: alles zensiert bei 210 -> 200, Status geklemmt', r_k['wert'] == 200.0 and r_k['status'].startswith('OK (geklemmt'), r_k)
    r_w = ergebnis_zensiert([], [{'datum': iso(k), 'puffer_kwh': 160.0, 'gueltig': 1, 'zensiert': True} for k in range(4)], 120.0, 200.0)
    check('DZ13 vier Faelle: ZU WENIG wie ergebnis', r_w['wert'] is None and r_w['status'].startswith('ZU WENIG'), r_w)
    # param_satt mit Schalter: Satt-Faelle in satt.csv, Decke-Stopps in stopps.csv (Wegwerf-Ordner), HA-Reihen leer
    global DIR, DECKE_ZENSIERT
    dir_alt, sch_alt, reihe_alt = DIR, DECKE_ZENSIERT, globals()['reihe']
    td = tempfile.mkdtemp(prefix='decke_zensiert_')
    try:
        DIR = td
        globals()['reihe'] = lambda ha, e, a, b: []
        jt = T0 + dt.timedelta(hours=100)
        with open(os.path.join(td, 'satt.csv'), 'w', newline='') as fh:
            w_ = csv.DictWriter(fh, fieldnames=KOPF_SATT); w_.writeheader()
            for k, v in enumerate([178.0, 176.0, 174.0, 172.0, 170.0, 168.0, 166.0, 164.0, 162.0, 160.0, 158.0, 156.0, 154.0, 152.0]):
                w_.writerow({'datum': iso(k), 'puffer_kwh': v, 'ruecklauf_c': 59.0, 'unten_c': 53.0, 'gueltig': 1, 'grund': 'OK'})
        with open(os.path.join(td, 'stopps.csv'), 'w', newline='') as fh:
            w_ = csv.DictWriter(fh, fieldnames=KOPF_STOPP); w_.writeheader()
            for k in range(10):
                w_.writerow({'datum': iso(20 + k), 'verdichter': 'on', 'klauseln': 'decke_plan', 'puffer_kwh': 165.3, 'urteil': 'vor Satt'})
        lp = os.path.join(td, 'laeufe.csv')
        open(lp, 'w').write('start;ende\n')
        DECKE_ZENSIERT = True
        pa, _st, _R = param_satt(type('M', (), {'ha': None})(), jt, False, True, laeufe_pfad=lp)
        DECKE_ZENSIERT = False
        pb, _st2, _R2 = param_satt(type('M', (), {'ha': None})(), jt, False, True, laeufe_pfad=lp)
        check('DZ14 param_satt: Decke-Stopps fuehren den Wert ueber den der Satt-Faelle allein (%s gegen %s), Status nennt sie; Ruecklauf unberuehrt' % (
            pa['satt_puffer_kwh'].get('wert'), pb['satt_puffer_kwh'].get('wert')),
              pa['satt_puffer_kwh'].get('wert') == 165.3 and pb['satt_puffer_kwh'].get('wert') == 165.0 and 'zensiert: 10 von 14' in pa['satt_puffer_kwh']['status']
              and pa['satt_ruecklauf_c'] == pb['satt_ruecklauf_c'] and pa['satt_puffer_kwh'].get('neu') == 0 and pa['satt_puffer_kwh'].get('stand'), pa['satt_puffer_kwh'])
    finally:
        DIR, DECKE_ZENSIERT = dir_alt, sch_alt
        globals()['reihe'] = reihe_alt
        shutil.rmtree(td, ignore_errors=True)


def selftest_pm_schicht(check, plan19, R19, Tp):
    """PM_SCHICHT_V1 (Div. 351 a): Faelle der Sprungschicht an der R19-Nacht (12.10. 21:00 -> 13.10. 07:00, Plan 20,0, gemessen 30,0)."""
    global PM_SCHICHT
    a, b = Tp(12, 21), Tp(13, 7)
    def lage(oben, mitte, unten, **k):   # Fuehler um 21:00 (Stand ab 12:00) und um 07:00 (Stand ab 06:50); None = Reihe leer
        R = dict(R19)
        for e, w in zip(E_PFL, (oben, mitte, unten)):
            R[e] = [] if w is None else [(Tp(12, 12), str(w[0])), (Tp(13, 6, 50), str(w[1]))]
        R.update(k)   # eine Reihe aus k (auch ein Fuehler) geht vor
        return pm_fall(plan19, R, a, b)
    z18 = lage((52.0, 26.4), (30.0, 28.8), (24.0, 23.8))
    check('pm schicht: 18.11.-Lage (oben -25,6, Mitte -1,2, unten -0,2) -> nicht gewertet, Grund Schichtung, Status OK (nicht gewertet: ...)',
          z18['gueltig'] == 0 and z18['grund'] == 'Schichtung: oben -25.6 K, Mitte -1.2 K, unten -0.2 K (der Dreiklang zaehlt die heisse Schicht als ganzes Drittel)'
          and pm_urteil(z18)[0].startswith('OK (nicht gewertet: Schichtung: oben -25.6 K') and z18['fehl_kwh'] == 10.0, str(z18))
    check('pm schicht: 12.11.-Lage (oben -33,2, Mitte -0,7, unten -1,1) -> nicht gewertet', lage((60.0, 26.8), (30.0, 29.3), (24.0, 22.9))['grund'].startswith('Schichtung: oben -33.2 K'))
    z15 = lage((40.0, 32.4), (30.0, 28.7), (26.0, 22.7))
    check('pm schicht: 15.11.-Lage (oben -7,6, Mitte -1,3, unten -3,3) -> gewertet, PRUEFEN bleibt', z15['gueltig'] == 1 and pm_urteil(z15)[0].startswith('PRUEFEN'), str(z15))
    check('pm schicht: 31.10.-Lage (oben -10,5, Mitte -15,3) -> gewertet', lage((50.0, 39.5), (45.0, 29.7), (30.0, 28.0))['gueltig'] == 1)
    check('pm schicht: oben -20, Mitte -5 (die Mitte fiel mit) -> gewertet', lage((50.0, 30.0), (40.0, 35.0), (30.0, 29.5))['gueltig'] == 1)
    check('pm schicht: oben -20, unten -5 (unten fiel mit) -> gewertet', lage((50.0, 30.0), (40.0, 39.5), (30.0, 25.0))['gueltig'] == 1)
    check('pm schicht: Grenze genau oben -15, Mitte -2, unten -2 -> nicht gewertet (>= / <=)', lage((50.0, 35.0), (40.0, 38.0), (30.0, 28.0))['gueltig'] == 0)
    check('pm schicht: Gegenprobe oben -14,5 -> gewertet', lage((50.0, 35.5), (40.0, 39.0), (30.0, 29.0))['gueltig'] == 1)
    check('pm schicht: Mitte steigt (+3) -> zaehlt wie nicht gefallen, nicht gewertet', lage((50.0, 30.0), (35.0, 38.0), (30.0, 30.0))['grund'].startswith('Schichtung: oben -20.0 K, Mitte +3.0 K'))
    fe = [lage(None, (30.0, 29.0), (24.0, 23.8)), lage((52.0, 26.4), None, (24.0, 23.8)), lage((52.0, 26.4), (30.0, 29.0), None),
          lage((40.0, 40.0), (30.0, 30.0), (24.0, 24.0), **{E_PFL[0]: [(Tp(12, 12), '40.0'), (Tp(13, 6, 50), 'unavailable')]}),
          lage((40.0, 40.0), (30.0, 30.0), (24.0, 24.0), **{E_PFL[1]: [(Tp(12, 22), '30.0')]})]
    check('pm schicht: ein Fuehler fehlt (oben / Mitte / unten leer, oben 07:00 unavailable, Mitte erst ab 22:00) -> nie gewertet, Grund Pufferfuehler unlesbar',
          [z['gueltig'] for z in fe] == [0] * 5 and all(z['grund'].startswith('Pufferfuehler unlesbar (oben, Mitte oder unten um 21:00 oder 07:00)') for z in fe), [z['grund'] for z in fe])
    check('pm schicht: Reihenfolge -- Puffer am Ende leer und Verdichter gehen vor, Holz kommt danach',
          lage((52.0, 26.4), (30.0, 28.8), (24.0, 23.8), **{E_DREI: [(Tp(12, 20, 55), '7.0'), (Tp(13, 6, 58), '0.0')]})['grund'].startswith('Puffer am Ende leer')
          and lage((52.0, 26.4), (30.0, 28.8), (24.0, 23.8), **{E_VD: [(Tp(12, 18, 30), 'on')]})['grund'].startswith('Verdichter lief')
          and lage((52.0, 26.4), (30.0, 28.8), (24.0, 23.8), **{E_ABG: [(Tp(12, 12), '30'), (Tp(13, 2), '120')]})['grund'].startswith('Schichtung')
          and lage(None, None, None, **{E_ABG: [(Tp(12, 12), '30'), (Tp(13, 2), '120')]})['grund'].startswith('Pufferfuehler unlesbar'))
    z18alt = {'datum': '2026-11-18', 'mess_von_kwh': '60.0', 'mess_bis_kwh': '17.6', 'fehl_kwh': '27.7', 'gueltig': '1', 'grund': 'OK'}
    check('pm schicht: alte CSV-Zeile (ohne Fuehler oben/Mitte) bleibt, wie sie ist', pm_nachpruefen(dict(z18alt)) == z18alt)
    PM_SCHICHT = False
    try:
        check('pm schicht: Gegenprobe Schalter aus -> wie V30 (18.11.-Lage und fehlender Fuehler gewertet, Zeile gleich bis auf nichts)',
              lage((52.0, 26.4), (30.0, 28.8), (24.0, 23.8)) == dict(z18, gueltig=1, grund='OK') and [z['gueltig'] for z in [lage(None, None, None)]] == [1])
    finally:
        PM_SCHICHT = True
    check('pm schicht: Schalter an', PM_SCHICHT is True)


MELDEN_FEHL = []   # MELDEN_APP_V1 (V37): Gruende gescheiterter POSTs eines meldenden Laufs (lauf) -- main endet dann mit rc 1


def meldet(umg=None):
    """MELDEN_APP_V1 (V37): meldet die App selbst? Nur ES_SCHATTEN=1 UND ES_MELDET=1 (genau '1'); ES_MELDET allein gilt nicht. Gelesen je Aufruf."""
    u = os.environ if umg is None else umg
    return u.get('ES_SCHATTEN') == '1' and u.get('ES_MELDET') == '1'


def sensor_melden(ha, pfad, daten):
    """SCHATTEN_KEIN_POST_V1 (e5212b): im Schatten der App (ES_SCHATTEN=1) meldet der Kern seinen Sensor NICHT -- sein Ergebnis ist parameter.json,
    die App vergleicht die Datei. Ein POST landete dort als Ablage im Lesetor unter der Rolle, die der Kern des Rechners schreibt. -> True gemeldet,
    False ausgelassen. Nur genau der Wert '1' zaehlt (wie ueberall)."""
    if os.environ.get('ES_SCHATTEN') == '1' and not meldet():   # MELDEN_APP_V1: SCHATTEN_KEIN_POST_V1 gilt nur ohne ES_MELDET
        return False
    if meldet():   # MELDEN_APP_V1: die App meldet -- genau ein POST an ZUSTAND_URL (das Schreibtor), wenn gesetzt, sonst an HASS_URL (wie wp_laeufe.py ZUSTAND_URL_V1)
        z = str(os.environ.get('ZUSTAND_URL') or '').strip().rstrip('/')   # MELDEN_APP_V1
        ur.urlopen(ur.Request((z or ha.u) + pfad, data=json.dumps(daten).encode(), headers=ha.k, method='POST'), timeout=30).read()   # MELDEN_APP_V1: wirft
        return True   # MELDEN_APP_V1
    ha.post(pfad, daten)
    return True


def selftest_schatten_post(check):
    """SCHATTEN_KEIN_POST_V1: ohne Schatten genau ein POST mit Pfad und Daten, mit ES_SCHATTEN=1 keiner; '0' und leer sind kein Schatten."""
    class _H:
        def __init__(self):
            self.rufe = []
        def post(self, pfad, daten):
            self.rufe.append((pfad, daten))
    alt = os.environ.get('ES_SCHATTEN')
    try:
        for wert, soll in ((None, 1), ('0', 1), ('', 1), ('1', 0), ('true', 1)):
            if wert is None:
                os.environ.pop('ES_SCHATTEN', None)
            else:
                os.environ['ES_SCHATTEN'] = wert
            h_ = _H()
            r_ = sensor_melden(h_, '/api/states/sensor.x', {'state': 'OK'})
            check('SCHATTEN_KEIN_POST_V1: ES_SCHATTEN=%r -> %d POST' % (wert, soll),
                  len(h_.rufe) == soll and r_ is bool(soll) and (not soll or h_.rufe[0] == ('/api/states/sensor.x', {'state': 'OK'})))
    finally:
        if alt is None:
            os.environ.pop('ES_SCHATTEN', None)
        else:
            os.environ['ES_SCHATTEN'] = alt
    import inspect as _in
    check('SCHATTEN_KEIN_POST_V1: der Lauf meldet nur ueber sensor_melden (kein ha.post mehr im Code)',
          'sensor_melden(ha, ' in _in.getsource(sys.modules[__name__]) and _in.getsource(sys.modules[__name__]).count('ha.post(') == 2)


def selftest_melden_post(check):
    """MELDEN_APP_V1 (V37, e5512a): mit ES_SCHATTEN=1 und ES_MELDET=1 genau ein POST an ZUSTAND_URL (ohne: an die eigene Adresse = HASS_URL), die Methode
    post der HA-Klasse nie; ohne ES_MELDET (oder ES_MELDET ohne ES_SCHATTEN) wie V36, auch mit ZUSTAND_URL; ein gescheiterter POST wirft (lauf: MELDEN_FEHL,
    main: rc 1). Die Laeufe mit HTTP-Attrappe faehrt ein/claude/melden_gleich.py."""
    class _H:
        u, k = 'http://lesetor:1', {'Authorization': 'Bearer t', 'Content-Type': 'application/json'}

        def __init__(self):
            self.rufe = []

        def post(self, pfad, daten):
            self.rufe.append((pfad, daten))
    netz = []; kaputt = [False]

    class _UR:
        Request = ur.Request

        @staticmethod
        def urlopen(rq, timeout=None):
            netz.append((rq.get_method(), rq.full_url, json.loads(rq.data.decode()), rq.get_header('Authorization')))
            if kaputt[0]:
                raise OSError('Tor weg')
            return io.BytesIO(b'{}')
    g_ = globals(); ur0 = g_['ur']; alt = {k_: os.environ.get(k_) for k_ in ('ES_SCHATTEN', 'ES_MELDET', 'ZUSTAND_URL')}

    def setze(**u_):
        for k_ in alt:
            os.environ.pop(k_, None)
        os.environ.update(u_)
    x_ok = ('/api/states/sensor.x', {'state': 'OK'})
    try:
        g_['ur'] = _UR
        for u_, soll_h, soll_n in ((dict(ES_SCHATTEN='1', ES_MELDET='1', ZUSTAND_URL='http://tor:2/'), [], [('POST', 'http://tor:2/api/states/sensor.x', {'state': 'OK'}, 'Bearer t')]),
                                   (dict(ES_SCHATTEN='1', ES_MELDET='1'), [], [('POST', 'http://lesetor:1/api/states/sensor.x', {'state': 'OK'}, 'Bearer t')]),
                                   (dict(ES_SCHATTEN='1', ES_MELDET='0', ZUSTAND_URL='http://tor:2'), [], []),
                                   (dict(ES_SCHATTEN='1', ZUSTAND_URL='http://tor:2'), [], []),
                                   (dict(ES_MELDET='1', ZUSTAND_URL='http://tor:2'), [x_ok], []),
                                   (dict(), [x_ok], [])):
            setze(**u_); del netz[:]; h_ = _H()
            r_ = sensor_melden(h_, '/api/states/sensor.x', {'state': 'OK'})
            check('MELDEN_APP_V1: %s -> HA-Methode %d, Netz %s' % (sorted(u_.items()), len(soll_h), [n_[1] for n_ in soll_n]),
                  h_.rufe == soll_h and netz == soll_n and r_ is bool(soll_h or soll_n))
        setze(ES_SCHATTEN='1', ES_MELDET='1', ZUSTAND_URL='http://tor:2'); kaputt[0] = True
        try:
            sensor_melden(_H(), '/api/states/sensor.x', {'state': 'OK'}); w_ = None
        except OSError as e_:
            w_ = str(e_)
        check('MELDEN_APP_V1: ein gescheiterter POST wirft (nie still)', w_ == 'Tor weg')
    finally:
        g_['ur'] = ur0
        for k_, v_ in alt.items():
            if v_ is None:
                os.environ.pop(k_, None)
            else:
                os.environ[k_] = v_
    lauf0, argv0, erg = g_['lauf'], sys.argv, []
    try:
        for f_ in ([], ['Tor weg']):
            del MELDEN_FEHL[:]
            g_['lauf'] = lambda schreiben, still, f_=f_: (MELDEN_FEHL.extend(f_), {'parameter': {'entlade_faktor': {'status': 'OK'}}})[1]
            sys.argv = ['modell.py', '--cron']
            try:
                main(); erg.append(0)
            except SystemExit as x_:
                erg.append(x_.code)
    finally:
        g_['lauf'] = lauf0; sys.argv = argv0; del MELDEN_FEHL[:]
    check('MELDEN_APP_V1: main rc 0 ohne gescheiterten POST, rc 1 mit (%s)' % erg, erg == [0, 1])


def selftest_nachlauf_rolle(check, ser, rn, t0n):
    """NACHLAUF_ROLLE_V1: Schluessel -> Objekt in Influx, Rolle fehlt, zu kurze Reihe, Schalter aus = V31. Influx und Standort sind Attrappen."""
    global NACHLAUF_ROLLE
    g_ = globals(); _ent0, _cfg0, _nl0 = basis_anlage.ent, g_['pl_influx_cfg'], g_['nl_serie']
    from basis import reihen as _br   # CFG_NUR_INFLUX_V1: die Faelle unten pruefen den Influx-Weg (cfg wird gefragt) -- der Schalter steht dafuer auf 'influx'
    _q0 = _br.QUELLE; _br.QUELLE = 'influx'
    gefragt = []
    def standort(**z):   # Schluessel -> entity_id; ein Wert, der eine Ausnahme ist, wird geworfen
        def ent(s):
            gefragt.append('ent:' + s)
            w = z.get(s, basis_anlage.RolleFehlt('anlage: Rolle %s ist hier nicht zugeordnet' % s))
            if isinstance(w, BaseException):
                raise w
            return w
        basis_anlage.ent = ent
    def influx(reihe):
        g_['pl_influx_cfg'] = lambda pfad: (gefragt.append('cfg'), {'url': 'x', 'token': 'x', 'org': 'x'})[1]
        g_['nl_serie'] = lambda cfg, oid, tage: (gefragt.append('influx:%s:%d' % (oid, tage)), list(reihe))[1]
    kurz = [(t, (w if i >= 53 * 96 else None)) for i, (t, w) in enumerate(ser)]   # nur die letzten 7 Tage mit Werten (eine Episode)
    try:
        standort(**{'haus.grundlast_kw': 'sensor.grundlast_rechner'}); influx(ser); del gefragt[:]
        check('nachlauf rolle: Schluessel haus.grundlast_kw -> Objekt grundlast_rechner (entity_id ohne Domain, wie lernen.py)',
              nl_objekt() == ('grundlast_rechner', None) and gefragt == ['ent:haus.grundlast_kw'], str(gefragt))
        del gefragt[:]; r1 = param_nachlauf(False, True)
        check('nachlauf rolle: Lauf ohne Haken fragt Influx nach dem Objekt des Schluessels, 60 Tage; Rechnung und Status wie V31 (OK, kein Zusatz)',
              gefragt == ['ent:haus.grundlast_kw', 'cfg', 'influx:grundlast_rechner:60'] and r1['status'] == 'OK' and r1['wert'] == rn['wert']
              and r1['n'] == rn['n'] and r1['text'] == rn['text'] + ' . Reihe aus grundlast_rechner', '%s . %s . %s' % (gefragt, r1['status'], r1['text'][-60:]))
        standort(**{'haus.grundlast_kw': 'sensor.irgendwas_anderes'}); del gefragt[:]; param_nachlauf(False, True)
        check('nachlauf rolle: anderer Standort -> dessen Objekt (nichts fest)', 'influx:irgendwas_anderes:60' in gefragt, str(gefragt))
        standort(); del gefragt[:]; r2 = param_nachlauf(False, True)
        check('nachlauf rolle: Rolle fehlt -> ZU WENIG mit Grund, kein Wert, keine Frage an Influx (auch nicht nach der Vorlage)',
              r2['status'] == 'ZU WENIG: Rolle haus.grundlast_kw fehlt am Standort -- kein Nachlauf gemessen' and r2['wert'] is None
              and r2['text'] == 'Nachlauf: Rolle haus.grundlast_kw fehlt am Standort -- kein Nachlauf gemessen'
              and gefragt == ['ent:haus.grundlast_kw'] and r2['n'] == 0 and r2['episoden'] == 0, '%s . %s' % (gefragt, r2['status']))
        for nm_, x_ in (('unbekannter Schluessel', KeyError('anlage: unbekannter Schluessel')), ('Fehler des Standorts', ValueError('anlage: Entwurf-Sperre'))):
            standort(**{'haus.grundlast_kw': x_})
            try:
                param_nachlauf(False, True); w_ = None
            except Exception as e_:
                w_ = e_
            check('nachlauf rolle: %s wirft (lauf: FEHLER im Block last_nachlauf), nie still die Konstante' % nm_, w_ is x_, repr(w_))
        standort(**{'haus.grundlast_kw': 'sensor.grundlast_rechner'}); influx(kurz); r3 = param_nachlauf(False, True)
        s3 = ' . Werte seit %s (7 Tage von 60) aus grundlast_rechner' % dt.datetime.fromtimestamp(t0n + 53 * 96 * 900, TZ).strftime('%d.%m.')
        check('nachlauf rolle: zu kurze Reihe (7 Tage) -> ZU WENIG wie bisher, kein Wert, der Status nennt seit wann und woher',
              r3['wert'] is None and r3['status'].startswith('ZU WENIG: ') and r3['status'].endswith(s3) and r3['status'][:-len(s3)] == nachlauf_rechnen(kurz)['status'],
              r3['status'])
        influx([(t, None) for t, _ in ser]); r4 = param_nachlauf(False, True)
        check('nachlauf rolle: Reihe nur mit leeren Vierteln -> ZU WENIG, keine Werte aus <objekt>', r4['status'].endswith(' . keine Werte aus grundlast_rechner') and r4['wert'] is None, r4['status'])
        influx([]); r5 = param_nachlauf(False, True)
        check('nachlauf rolle: leere Antwort -> ZU WENIG: keine Reihe, Text wie V31', r5['status'] == 'ZU WENIG: keine Reihe' and r5['wert'] is None
              and r5['text'] == 'Nachlauf: keine Reihe', '%s . %s' % (r5['status'], r5['text']))
        influx(ser); fw_ = [(dt.datetime.fromtimestamp(ser[100][0], TZ), dt.datetime.fromtimestamp(ser[104][0], TZ))]; r5b = param_nachlauf(False, True, fenster=fw_)
        check('nachlauf rolle: mit Fenstern -- die Quelle steht hinter dem Hinweis der Maske', r5b['text'].endswith(' . ohne 4 Viertel angemeldeter Last . Reihe aus grundlast_rechner'), r5b['text'][-80:])
        influx(kurz); del gefragt[:]; r6 = param_nachlauf(False, True, holen=lambda c: kurz)
        check('nachlauf rolle: mit Haken wie V31 (kein Zusatz, keine Frage an den Standort)', r6['status'] == nachlauf_rechnen(kurz)['status'] and gefragt == [], '%s . %s' % (gefragt, r6['status']))
        _s0 = NACHLAUF_ROLLE; NACHLAUF_ROLLE = False
        try:
            standort(); influx(kurz); del gefragt[:]; r7 = param_nachlauf(False, True)
            check('nachlauf rolle: Schalter aus -> die Konstante hausverbrauch_grundlast wie V31, kein Standort, kein Zusatz',
                  gefragt == ['cfg', 'influx:hausverbrauch_grundlast:60'] and r7['status'] == nachlauf_rechnen(kurz)['status'] and nl_objekt() == ('hausverbrauch_grundlast', None)
                  and r7['text'] == nachlauf_rechnen(kurz)['text'],
                  '%s . %s' % (gefragt, r7['status']))
        finally:
            NACHLAUF_ROLLE = _s0
        check('nachlauf rolle: Schalter an', NACHLAUF_ROLLE is True)
        # CFG_NUR_INFLUX_V1: mit der Lese-Stelle 'mitschnitt' wird die Influx-Konfiguration nicht gelesen (keine Datei noetig), mit 'influx' wie V35
        _br.QUELLE = 'mitschnitt'
        cfgs = []
        standort(**{'haus.grundlast_kw': 'sensor.grundlast_rechner'}); influx(ser)
        g_['nl_serie'] = lambda cfg, oid, tage: (cfgs.append(cfg), gefragt.append('reihe:%s:%d' % (oid, tage)), list(ser))[2]
        del gefragt[:]; r8 = param_nachlauf(False, True)
        check('cfg nur influx: Lese-Stelle mitschnitt -> keine Frage nach der Influx-Konfiguration, cfg None, Rechnung wie mit Influx',
              gefragt == ['ent:haus.grundlast_kw', 'reihe:grundlast_rechner:60'] and cfgs == [None] and r8['wert'] == rn['wert'] and r8['status'] == 'OK', '%s . %s' % (gefragt, cfgs))
        check('cfg nur influx: pl_cfg ohne Pfad und ohne Influx -> None (die Datei muss es nicht geben)', pl_cfg(None) is None)
        g_['pl_influx_cfg'] = _cfg0
        try:
            pl_cfg('/gibt/es/nicht/configs'); _w = None
        except OSError as e_:
            _w = e_
        check('cfg nur influx: ein genannter Pfad wird immer gelesen (fehlt er: Fehler, nie still None)', isinstance(_w, OSError), repr(_w))
        _br.QUELLE = 'influx'
        g_['pl_influx_cfg'] = lambda pfad: (gefragt.append('cfg:%s' % pfad), {'url': 'x', 'token': 'x', 'org': 'x'})[1]
        del gefragt[:]
        check('cfg nur influx: Lese-Stelle influx -> die Konfiguration aus PL[cfg] wie V35', pl_cfg(None) == {'url': 'x', 'token': 'x', 'org': 'x'} and gefragt == ['cfg:' + PL['cfg']], str(gefragt))
    finally:
        basis_anlage.ent, g_['pl_influx_cfg'], g_['nl_serie'] = _ent0, _cfg0, _nl0
        _br.QUELLE = _q0


def status_ohne_wort(quelle):
    """STATUS_WORT_V1 (27.12.2026, Echtfall zweites Haus: 'kein taegliches Ladeziel in evcc' stand auf der Seite als gescheitertes Lernen): motor.lernen_lesen haelt jeden Status fuer einen Fehler, der nicht
    mit einem der fuenf Woerter beginnt. -> [(Zeile, Text)] der Texte, die als Status eines Lerners dastehen und ohne ein Wort beginnen; geht durch den Quelltext, damit auch der Fall auffaellt, den kein Test trifft."""
    import ast
    aus = []

    def texte(n, B, tief=0):
        if isinstance(n, ast.Constant):
            return [n.value] if isinstance(n.value, str) else []
        T = [n.left] if isinstance(n, ast.BinOp) else [n.body, n.orelse] if isinstance(n, ast.IfExp) else n.values if isinstance(n, ast.BoolOp) else n.values[:1] if isinstance(n, ast.JoinedStr) else \
            B.get(n.id, []) if isinstance(n, ast.Name) and tief < 6 else n.elts if isinstance(n, ast.Tuple) else []
        return [x for t in T for x in texte(t, B, tief + 1)]
    for f in ast.walk(ast.parse(quelle)):
        if not isinstance(f, ast.FunctionDef) or 'test' in f.name:
            continue
        B = {}
        for a in ast.walk(f):
            if isinstance(a, ast.Assign) and isinstance(a.targets[0], ast.Name):
                B.setdefault(a.targets[0].id, []).append(a.value)
        for a in ast.walk(f):
            V = [v for k, v in zip(a.keys, a.values) if isinstance(k, ast.Constant) and k.value == 'status'] if isinstance(a, ast.Dict) else \
                [a.value] if isinstance(a, ast.Assign) and isinstance(a.targets[0], ast.Subscript) and isinstance(a.targets[0].slice, ast.Constant) and a.targets[0].slice.value == 'status' else \
                [k.value for k in a.keywords if k.arg == 'status'] if isinstance(a, ast.Call) else \
                [a.value] if isinstance(a, ast.Return) and f.name in ('hb_aus', 'wk_plan', 'nl_objekt') and a.value is not None else []
            aus += [(a.lineno, x) for v in V for x in texte(v, B) if not x.startswith(('OK', 'PRUEFEN', 'ZU WENIG', 'AUS', 'FEHLER', '%s . ohne Vorlage'))]
    return aus


def selftest_status_wort(check):
    q = lambda n: open(os.path.join(os.path.dirname(os.path.abspath(__file__)), n), encoding='utf-8').read()
    for n in ('modell.py', os.path.join('basis', 'ladeziel.py')):
        check('STATUS_WORT_V1: jeder Status in %s beginnt mit einem Wort, das die Seite kennt' % n, status_ohne_wort(q(n)) == [], status_ohne_wort(q(n)))
    check('STATUS_WORT_V1: die Pruefung sieht einen nackten Status, direkt, bedingt und ueber einen Namen', [x for _z, x in status_ohne_wort("def f(a):\n    s = 'kein Ziel' if a else 'OK'\n    return {'status': s, 'x': dict(status='noch %d' % a)}\n")] == ['kein Ziel', 'noch %d'])


def selftest_u7(check):
    """LERNER_DING_V1: die Faelle des Blocks U7 (an selftest() gehaengt, eigene Stuetzen, raeumt auf)."""
    _d0, _k0, _o0, _f0, _r0, _p0 = basis_anlage.dinge, basis_anlage.katalog, dict(_OHNE), list(_FEHLEN), globals()['_rolle'], basis_anlage.pruefe
    basis_anlage.pruefe = lambda: []
    _ROLLE = {'akku.soc': E_SOC, 'kessel.abgas_c': E_ABG, 'solar.pumpe': E_KP, 'ng.pumpe': E_NGP, 'ng.mischer_soll_c': E_NGSOLL, 'wp.sg4': E_SG4, 'wp.verdichter': E_VD,
              'wp.waerme_heizen_kwh': E_ISG_W, 'hk.pumpe': E_HKP, 'puffer.oben_c': E_PFL[0], 'regler.hohe_last': E_HL[0]}   # Stuetze: die Rollen dieses Tests auf die Entities des Kerns
    _gerufen = []
    globals()['_rolle'] = lambda k: (_gerufen.append(k), _ROLLE[k])[1]
    K = {'plaetze': {p: {} for p in ('netz', 'pv', 'hausakku', 'zusatzakku', 'puffer', 'haus', 'nebengebaeude', 'waermepumpe', 'holzkessel', 'solarthermie', 'aussen')},
         'eintraege': {'akku.soc': {'gruppe': 'rolle', 'platz': 'hausakku', 'feld': 'soc'}, 'kessel.abgas_c': {'gruppe': 'rolle', 'platz': 'holzkessel', 'feld': 'abgas_c'},
                       'solar.pumpe': {'gruppe': 'rolle', 'platz': 'solarthermie', 'feld': 'pumpe'}, 'ng.pumpe': {'gruppe': 'rolle', 'platz': 'nebengebaeude', 'feld': 'pumpe'},
                       'ng.mischer_soll_c': {'gruppe': 'rolle', 'platz': 'nebengebaeude', 'feld': 'vorlauf_soll_c'}, 'wp.sg4': {'gruppe': 'rolle', 'platz': 'waermepumpe', 'feld': 'freigabe'},
                       'wp.verdichter': {'gruppe': 'rolle', 'platz': 'waermepumpe', 'feld': 'laeuft'}, 'wp.waerme_heizen_kwh': {'gruppe': 'rolle', 'platz': 'waermepumpe', 'feld': 'waerme_kwh'},
                       'hk.pumpe': {'gruppe': 'rolle', 'platz': 'haus', 'feld': 'pumpe'}, 'puffer.oben_c': {'gruppe': 'rolle', 'platz': 'puffer', 'feld': 'oben_c'},
                       'pv.zaehler_tag': {'gruppe': 'rolle', 'platz': 'pv', 'feld': 'zaehler_tag', 'liste': True}, 'regler.hohe_last': {'gruppe': 'eigen'}}}
    def standort(*plaetze):
        basis_anlage.dinge = lambda art=None: [{'id': p, 'platz': p, 'rollen': {}, 'kennwerte': {}} for p in plaetze]
        basis_anlage.katalog = lambda: K
        return _ohne_setzen()
    class HAx:
        def __init__(s): s.gefragt = []
        def get(s, p): s.gefragt.append(p); return []
    try:
        f = standort('netz', 'pv', 'hausakku', 'zusatzakku', 'puffer', 'haus', 'nebengebaeude', 'waermepumpe', 'holzkessel', 'solarthermie', 'aussen')
        check('U7: jeder Platz besetzt (wie der Referenzstandort) -> nichts fehlt, _OHNE leer, kein Lerner AUS', f == frozenset() and _OHNE == {} and
              all(_aus(t) is None for t in LERNER_PFLICHT), sorted(f))
        _gerufen[:] = []
        f = standort('netz', 'puffer', 'haus', 'aussen')
        check('U7: leere Plaetze genau die ohne Ding', f == frozenset(('pv', 'hausakku', 'zusatzakku', 'nebengebaeude', 'waermepumpe', 'holzkessel', 'solarthermie')), sorted(f))
        _g1 = list(_gerufen)
        ha = HAx(); a_ = dt.datetime(2026, 11, 1, 22, 0, tzinfo=TZ); b_ = a_ + dt.timedelta(hours=8)
        rh = {k: reihe(ha, _rolle(k), a_, b_) for k in ('kessel.abgas_c', 'solar.pumpe', 'ng.pumpe', 'ng.mischer_soll_c', 'wp.sg4', 'wp.verdichter', 'wp.waerme_heizen_kwh', 'akku.soc')}
        check('U7: ein Neben-Ding ohne Ding liest seinen Ruhezustand, ohne HA zu fragen', ha.gefragt == [] and
              [v for _t, v in rh['kessel.abgas_c']] == ['0'] and [v for _t, v in rh['solar.pumpe']] == ['0'] and [v for _t, v in rh['ng.pumpe']] == ['Aus'] and
              [v for _t, v in rh['wp.sg4']] == ['off'] and [v for _t, v in rh['wp.verdichter']] == ['off'] and [v for _t, v in rh['wp.waerme_heizen_kwh']] == ['0'], rh)
        check('U7: eine Rolle ohne Ruhezustand liest leer (Hausakku: SoC), ohne HA zu fragen', rh['akku.soc'] == [] and ha.gefragt == [])
        check('U7: Zeitstempel der Ruhe-Reihe = Fensteranfang (fest)', rh['kessel.abgas_c'][0][0] == fest(a_))
        check('U7: Listen-Rolle (am leeren Platz pv) und eigen bleiben ausser _OHNE', 'pv.zaehler_tag' not in _g1 and 'regler.hohe_last' not in _g1 and
              E_HL[0] not in _OHNE and len(_OHNE) == len(_g1) == 8, (sorted(_g1), len(_OHNE)))
        reihe(ha, _rolle('puffer.oben_c'), a_, b_)
        check('U7: ein vorhandenes Ding fragt HA wie bisher', len(ha.gefragt) == 1 and 'filter_entity_id=' + _rolle('puffer.oben_c') in ha.gefragt[0], len(ha.gefragt))
        check('U7: Einheit eines Dings ohne Ding: 1,0 ohne Frage an HA', Mess(ha).fak(_rolle('kessel.abgas_c')) == 1.0 and len(ha.gefragt) == 1)
        # Groesse null traegt die Fall-Regeln: eine K_STEH-Nacht ohne Solar, Holz, NG-Kreis, Waermepumpe (deren Reihen aus _OHNE) ist gueltig
        R = {E_DREI: [(a_, '60.0'), (b_ - dt.timedelta(minutes=1), '55.0')], E_HKP: [(a_, 'Aus')], E_PFL[0]: [(a_, '45')], E_PFL[1]: [(a_, '40')], E_PFL[2]: [(a_, '35')]}
        Rn = dict(R); Rn.update({e: reihe(ha, e, a_, b_) for e in (E_SG4, E_VD, E_KP, E_ABG, E_NGP)})
        zn, za = hk_roh(Rn, a_, b_), hk_roh(R, a_, b_)
        check('U7: K_STEH-Nacht ohne WP, Solar, Holz, NG (Groesse null) gueltig; dieselbe Nacht mit fehlenden Reihen eines VORHANDENEN Dings ungueltig',
              zn['gueltig'] == 1 and zn['pumpe'] == 'Aus' and za['gueltig'] == 0, (zn['grund'], za['grund']))
        zg = ng_fall(dict(Rn, **{E_NGP: [(a_, 'Ein')]}), a_, b_)
        check('U7: NG-Nacht ohne WP, Solar, Holz gueltig (NG-Pumpe lief)', zg['gueltig'] == 1, zg['grund'])
        Rt = {E_DREI: [(a_, '60.0'), (b_, '50.0')], E_TA: [(a_, '2.0')], E_HKP: [(a_, 'Ein')], E_PFL[0]: [(a_, '45')], E_PFL[1]: [(a_, '40')], E_PFL[2]: [(a_, '35')]}
        Rt.update({e: reihe(ha, e, a_ - dt.timedelta(hours=4), b_) for e in (E_ISG_W, E_VD, E_ABG, E_KP, E_NGSOLL)})
        zt = ht_fall(Rt, a_, b_ + dt.timedelta(hours=16))
        check('U7: Haus-Tag ohne WP, Holz, Solar, NG (Groesse null) gueltig', zt['gueltig'] == 1, zt['grund'])
        zt0 = ht_fall({k_: v_ for k_, v_ in Rt.items() if k_ != E_ABG}, a_, b_ + dt.timedelta(hours=16))
        check('U7: Gegenprobe: ohne Ruhe-Reihe (V25 an einem Standort ohne Holz) nie gueltig -- der Haken sitzt an der Quelle, nicht in der Regel',
              zt0['gueltig'] == 0 and zt0['grund'] == 'Holz oder Abgas unlesbar', zt0['grund'])
        Rp = {E_DREI: [(a_, '60.0'), (b_, '50.0')], E_HKP: [(a_, 'Ein')], E_PFL[2]: [(a_, '35')]}
        Rp.update({e: reihe(ha, e, a_ - dt.timedelta(hours=4), b_) for e in (E_VD, E_ABG, E_NGP)})
        zp = pm_fall({'stand': 'x', 'zeiten': [], 'reihen': {}}, Rp, a_, b_)
        check('U7: Puffer-Nacht ohne WP, Holz, NG: die Ruhe-Reihen tragen die Regeln (es scheitert nur am leeren Plan)', zp['grund'].startswith('Plan deckt'), zp['grund'])
        # die Bloecke ohne Ding
        standort('netz', 'pv', 'puffer', 'aussen')
        s_ = _aus('satt')
        check('U7: satt ohne Waermepumpe -> drei Parameter AUS, keine Stopps, leere Reihen (R ist kein None: platz_faktor wirft nicht)',
              isinstance(s_, tuple) and sorted(s_[0]) == ['satt_puffer_kwh', 'satt_ruecklauf_c', 'satt_unten_c'] and s_[1] == [] and s_[2] == {} and
              all(x['status'] == 'AUS: ohne waermepumpe an diesem Standort (Platz leer)' and x['wert'] is None for x in s_[0].values()), s_)
        check('U7: lauf ohne Waermepumpe -> (Status, Text) AUS', _aus('lauf') == ('AUS: ohne waermepumpe an diesem Standort (Platz leer)',) * 2, _aus('lauf'))
        check('U7: K_STEH mit Puffer rechnet, Hauskreis ohne Haus AUS', _aus('k_steh_kwh_h_k') is None and _aus('hk_haus_nacht_kwh_h')['status'].startswith('AUS: ohne haus '), _aus('hk_haus_nacht_kwh_h'))
        check('U7: Entladefaktor ohne Hausakku AUS, Puffer-Nacht mit Puffer rechnet', _aus('entlade_faktor')['status'].startswith('AUS: ohne hausakku ') and _aus('puffer_morgen') is None)
        standort('netz', 'pv')
        check('U7: mehrere leere Pflicht-Plaetze in der Reihenfolge der Pflicht', _aus('raum_tau_h')['status'] == 'AUS: ohne haus, puffer, aussen an diesem Standort (Platz leer)' and
              [type(x).__name__ for x in _aus('k_steh_kwh_h_k')] == ['dict', 'dict'], _aus('raum_tau_h'))
        check('U7: AUS zaehlt im Gesamtstatus wie OK, ZU WENIG und FEHLER weiter nicht', gesamt_status([('a', 'OK'), ('b', 'AUS: ohne puffer an diesem Standort (Platz leer)')]) == 'OK' and
              gesamt_status([('a', 'ZU WENIG: 0'), ('b', 'AUS: ohne x')]) == 'LERNT: a ZU WENIG: 0' and gesamt_status([('a', 'aus (RAUM_TAU = False)')]).startswith('PRUEFEN'))   # KERN_LERNT_V1: ZU WENIG allein -> LERNT
        check('U7: kein Hinweis fuer einen Lerner ohne Ding', kern_hinweis([('raum_tau_h', 'AUS: ohne haus an diesem Standort (Platz leer)')], {}) == '' and
              kern_hinweis([('raum_tau_h', 'ZU WENIG: 1')], {}) == '')   # KERN_LERNT_V1: ein lernender Teil meldet nichts
        check('KERN_LERNT_V1: ZU WENIG neben einem echten Befund -> PRUEFEN mit beiden, der Hinweis nennt nur den Befund',
              gesamt_status([('a', 'ZU WENIG: 0'), ('nacht', 'PRUEFEN: x')]) == 'PRUEFEN: a ZU WENIG: 0 . nacht PRUEFEN: x'
              and kern_hinweis([('raum_tau_h', 'ZU WENIG: 1'), ('last_nachlauf', 'FEHLER: y')], {}) == 'Nachlauf: FEHLER: y')
        check('KERN_LERNT_V1: fehlende Rolle oder Reihe bleibt PRUEFEN mit Hinweis', gesamt_status([('a', 'ZU WENIG: Rolle haus.grundlast_kw fehlt am Standort -- x')]).startswith('PRUEFEN')
              and gesamt_status([('a', 'ZU WENIG: keine Reihe')]).startswith('PRUEFEN') and kern_hinweis([('last_nachlauf', 'ZU WENIG: keine Reihe')], {}) != '')
        check('KERN_LERNT_V1: FEHLER bleibt PRUEFEN, OK bleibt OK', gesamt_status([('a', 'ZU WENIG: 0'), ('b', 'FEHLER: z')]).startswith('PRUEFEN') and gesamt_status([('a', 'OK')]) == 'OK')
        globals()['KERN_LERNT'] = False
        try:
            check('KERN_LERNT_V1 Schalter aus: wie V39 (PRUEFEN, Hinweis mit dem Teil)', gesamt_status([('a', 'ZU WENIG: 0')]) == 'PRUEFEN: a ZU WENIG: 0'
                  and kern_hinweis([('raum_tau_h', 'ZU WENIG: 1')], {}) != '')
        finally:
            globals()['KERN_LERNT'] = True
        standort('netz', 'puffer', 'haus'); basis_anlage.pruefe = lambda: ['Zuordnung kessel.abgas: nicht im Katalog']
        f = _ohne_setzen()
        check('U7: ein Standort, an dem pruefe() etwas meldet (alte zuordnung mit verschriebenem Schluessel), ist nie ohne Ding -- kein Ruhezustand fuer ein vielleicht totes Ding',
              f == frozenset() and _OHNE == {} and all(_aus(t) is None for t in LERNER_PFLICHT), sorted(f))
        basis_anlage.pruefe = lambda: []
        def _wirft(art=None): raise ValueError('Ding x kaputt')
        basis_anlage.dinge = _wirft
        f = _ohne_setzen()
        check('U7: ein unlesbarer Standort ist nie ohne Ding -- jeder Lerner rechnet, nichts liest Ruhe', f == frozenset() and _OHNE == {} and all(_aus(t) is None for t in LERNER_PFLICHT))
        basis_anlage.katalog = lambda: (_ for _ in ()).throw(FileNotFoundError('katalog fehlt'))
        check('U7: Katalog fehlt -> nie ohne Ding', _ohne_setzen() == frozenset() and _OHNE == {})
        _pf0 = basis_anlage.puffer_faktor
        try:   # PUFFER_LITER_V1: Schranken und Waerme je Kelvin nach dem Puffer des Standorts, immer von den Werten des Referenz-Puffers
            basis_anlage.puffer_faktor = lambda: 0.25
            _puffer_setzen(); _puffer_setzen()
            check('PUFFER_LITER_V1: ein Viertel des Puffers -> Satt 30..50 kWh, 1,16 kWh je K (zweimal gesetzt = einmal)', SATT['grenzen']['puffer_kwh'] == (30.0, 50.0) and abs(HK['kwh_je_k'] - 4.641 / 4) < 1e-12)
        finally:
            basis_anlage.puffer_faktor = _pf0
        basis_anlage.puffer_faktor = lambda: 1.0
        try:
            _puffer_setzen(); check('PUFFER_LITER_V1: ohne Angabe die Werte wie V41', SATT['grenzen']['puffer_kwh'] == (120.0, 200.0) and HK['kwh_je_k'] == 4.641)
        finally:
            basis_anlage.puffer_faktor = _pf0
    finally:
        basis_anlage.dinge, basis_anlage.katalog, basis_anlage.pruefe = _d0, _k0, _p0; globals()['_rolle'] = _r0
        _OHNE.clear(); _OHNE.update(_o0); del _FEHLEN[:]; _FEHLEN.extend(_f0)


def main():
    a = sys.argv[1:]
    if '--selftest' in a:
        sys.exit(0 if selftest() else 1)
    if '--haus-tag' in a:   # V21: Trockenlauf nur dieser Zeile, schreibt nichts
        r = param_haus_tag(Mess(HA()), dt.datetime.now(TZ), False, False)
        print('ERGEBNIS haus_kw_k %s . %s . %s' % (r.get('wert'), r.get('status'), r.get('text')))
        sys.exit(0)
    still = '--cron' in a
    schreiben = still or '--apply' in a
    try:
        doc = lauf(schreiben, still)
    except Exception as e:
        print('FEHLER %s: %s: %s' % (VERSION, type(e).__name__, e), file=sys.stderr)
        sys.exit(2)
    if still and not _gut(doc['parameter']['entlade_faktor']['status']):   # LERNER_DING_V1: ohne Hausakku still
        print('%s: entlade_faktor %s' % (VERSION, doc['parameter']['entlade_faktor']['status']), file=sys.stderr)
    if MELDEN_FEHL:   # MELDEN_APP_V1: die App meldet und der POST scheiterte -- rc 1
        sys.exit(1)   # MELDEN_APP_V1


if __name__ == '__main__':
    main()
