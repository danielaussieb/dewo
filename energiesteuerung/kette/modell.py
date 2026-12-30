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


def __getattr__(name):   # PRUEFTEIL_V1: der Selbsttest liegt in basis/pruef/modell_teil.py und kommt erst, wenn jemand ihn braucht
    if name not in ('selftest',):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'basis', 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'modell', name)


def main():
    a = sys.argv[1:]
    if '--selftest' in a:
        sys.exit(0 if __getattr__('selftest')() else 1)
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
