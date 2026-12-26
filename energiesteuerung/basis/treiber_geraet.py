# -*- coding: ascii -*-
"""basis.treiber_geraet -- TREIBER_GERAET_V8 FERNSTART_V1 START_ERKENNEN_V1 (20.12.2026, HAUSHALT_START_V1, doku BAU_2026-12-70): Haushaltsgeraete
starten selbst. FERNSTART_V1 (Schalter FERNSTART): ziel.modus fernstart an schalten.art fernstart {kontakte [{id start, entity Start-Knopf (button/
input_button/script)}], status {entity, bereit, laeuft} | null} -- die Regel (_entscheide_einmal) sieht einen gedachten Kontakt 'start' ('on' = einmal
druecken, 'off' = nichts tun); FernstartTeil drueckt nur bei startbereitem, nicht laufendem Geraet, hoechstens FS_DRUECKE-mal je Anmeldung im Abstand
FS_WIEDER_S, danach FEHLER 'bitte am Geraet starten'; nie stop/pause, Normalzustand/Herzschlag/Rueckzug/Beenden stellen nichts. Ohne Anmeldung meldet
ein startbereites Geraet Kanal einmal.phase 'erkannt' (der Motor legt die Anmeldung an, MOTOR ERKANNT_V1). START_ERKENNEN_V1 (Schalter ERKENNEN):
am Stecker mit ziel.start_erkennen -- ohne Anmeldung, nach gesehener Ruhe, Leistung ueber ziel.anlauf_w (Vorgabe 10 W) -> Stecker aus, phase erkannt;
ohne Anmeldung binnen EINMAL_PLAN_WARTE_MIN oder nach Abmeldung mitten im Warten -> frei (Stecker an, kein Erkennen bis das Geraet ruht); ein Lauf
ohne gesehene Ruhe (App-Neustart) wird nie abgeschaltet. Ohne diese Felder stellt und meldet der Treiber wie V7.
Vorher: basis.treiber_geraet -- TREIBER_GERAET_V7 DECKE_ZENSIERT_V1 (17.12.2026, Paket 17 Punkt 2): WP_DECKE_EINE an -- die WP stoppt hart an der
EINEN Decke des Puffers (die des frischen Plans = min(gelernt, Einstellung), hoechstens die Einstellung), wie es DECKE_EINE_V1 unten beschreibt. Das war
seit DECKE_RATSCHE_V1 aus, weil der Satt-Lerner jeden Stopp an der Decke verlor (Ratsche); modell.py MODELL_V39 DECKE_ZENSIERT_V1 fuehrt diese Stopps jetzt
als zensierte Faelle (Satt-Punkt >= Dreiklang am Stopp; Klausel decke_plan aus wp_laeufe LAEUFE_V12). Sonst stellt und meldet der Treiber wie V6.
Rueckweg: sed -i 's/^WP_DECKE_EINE = True/WP_DECKE_EINE = False/' basis/treiber_geraet.py (dann stoppt die WP wieder an der Einstellung, wie V6).
Vorher TREIBER_GERAET_V6 PROBE_PAUSE_V1 KLARTEXT_PROBE_V1 (17.12.2026, Bau 3 Nacht, Befund des Durchlaufs 16.12. 20:27 in
Referenzstandort: der Selbsttest kam in die Mindestpause nach dem Schalt-Test und wurde abgelehnt, der Grund sagte trotzdem "Probe: Stufe 1; ...").
  PROBE_PAUSE_V1 (Schalter PROBE_PAUSE): haelt nur die Mindestpause eines Kontakts die Probe eines Schalters auf und endet sie hoechstens
  PROBE_WARTE_MAX_S (10 min) voraus, WARTET die Probe (Kanal probe.phase 'wartet', Grund 'Probe wartet -- Pause bis HH:MM', dazu warten_bis)
  statt abgelehnt zu werden; die Frist der Probe verschiebt sich um die Wartezeit (Merker g_probe_warte im Zustand: seit/bis des Auftrags und
  das Ende der Pause; wirksame Frist = max(bis, Pausenende + Dauer), im Kanal bis_wirksam). Laenger als 10 min, Starts je Tag oder Mindestlauf
  -> abgelehnt wie V5. Die WP (entscheide_wp) ist nicht betroffen: ihre Pause (>= 25 min) bleibt eine Ablehnung. Widerlegt, wenn die Wartezeit
  den Selbsttest am Geraet laenger als 15 min belegt.
  KLARTEXT_PROBE_V1 (Schalter KLARTEXT_PROBE): eine abgelehnte Probe eines Schalters traegt den Grund 'Probe abgelehnt -- <Grund der Regel>'
  (vorher 'Probe: Stufe 1; schalter: Mindestpause ...' -- im Klartext "Test laeuft" bei abgelehnter Probe), eine wartende 'Probe wartet --
  Pause bis HH:MM'. Der Klartext je Phase steht in basis/geraet_satz.py (probe_klartext). Ohne Probe stellt und meldet der Treiber wie V5.
  DECKE_EINE_V1 (Schalter WP_DECKE_EINE, Bau 3 C1, STELLSCHRAUBEN DOPPELT Nr. 1): die Decke des Puffers der WP ist die des frischen Plans
  (sensor.verteiler attr decke_kwh = min(gelernt, Einstellung)), hoechstens die Einstellung; ohne frischen Plan die Einstellung -- fuer Stopp hart,
  Heartbeat A/C, Probe und neu den Start (kein Start ueber der Decke). Am Referenzstandort stoppte die WP damit hart ab 161,15 statt 185 kWh.
basis.treiber_geraet -- TREIBER_GERAET_V5 EINMAL_V1 NORMAL_AN_V1 QUELLEN_V1 PROBE_AKKU_START_V3 TAKT_NORMAL_AN_V1 (15.12.2026, Paket 13 Bau 2b Strang D,
Vertrag ein/claude/BAU2B_V1.md par. 0 E3/E4/E5/E8 und par. 4). Ohne die neuen Felder (ziel.modus start_planen, schalten.normal 'an',
woraus.*.akku_bis_pct/netz_bis_ct) und ohne Anmeldung stellt und meldet der Treiber Byte fuer Byte wie V4; PROBE_AKKU_START_V3 aendert nur den
Start einer WP-Probe.
  EINMAL_V1 (Schalter EINMAL): ziel.art einmal mit ziel.modus start_planen an einem Schalter. Die Anmeldung liest geraet_lauf je Lauf aus
  <motor>/anmeldung.json (ANMELDUNG_V1 {stellwege: {<sw>: {seit, fertig_bis, von}}}, Eigentuemer motor.py, gelesen wie probe.json) und gibt sie
  der Regel im Umfeld ('anmeldung'). Ohne Anmeldung -> Normalzustand (an); mit Anmeldung: Lauf erkannt (Kontakt an und Messung ueber fertig_w,
  oder ein fremdes 'an' = Hand, zaehlt als gestartet) -> an bis fertig; Frist fertig_bis - dauer_min erreicht -> an (Grund 'Frist'); Wort aus ->
  aus (Grund 'wartet auf den Start HH:MM'); Wort gern/vorladen -> an (Start nach Plan); Wort frei/normal (der Plan kennt die Anmeldung noch
  nicht) -> aus hoechstens EINMAL_PLAN_WARTE_MIN ab der Anmeldung, danach Normalzustand; nicht frisch -> Normalzustand (an). Fertig: nach einem
  Lauf ueber fertig_w fertig_min lang darunter -> phase fertig, danach Normalzustand. Ein laufendes Geraet schaltet die Regel nie ab. Freigabe
  aus und Sperren -> Normalzustand (die Steuerung verzoegert nur den Start, sie haelt ein Geraet nie gegen den Nutzer an). Kanal einmal: null |
  {phase wartet|laeuft|fertig, start, fertig_bis}; Merker g_einmal.
  NORMAL_AN_V1 (Schalter NORMAL_AN): schalten.normal 'an' an einem Schalter ohne Profil -- der Normalzustand ist an; Rueckzug, Schutz (Herzschlag,
  Motor-Stopp), Beenden und der Normalzustand der Regel stellen dann an; eigener Nicht-Normal-Wert ist 'aus' (stellt_hier {entity: 'off'}); Hand
  ist ein fremdes 'aus'; ein fremdes 'an' merkt sich der Kontakt (fremd_an) fuer EINMAL_V1.
  TAKT_NORMAL_AN_V1 (Schalter TAKT_NORMAL_AN, Nachbesserung nach der Zweitpruefung Paket 13, M1): bei normal an ist 'on' der harmlose Wert --
  der Takt-Schutz haelt nie gegen ihn: Zeitfenster, Mindestpause und Starts je Tag stellen kein 'off' (das Warten auf den Start und 'aus' kommen
  nur aus der Anmeldung bzw. dem Plan); der Mindestlauf haelt nur 'on' und bleibt. Ohne normal an wie V5.
  QUELLEN_V1 (Schalter QUELLEN, GERAET_V2): woraus.gern bzw. woraus.noetig mit akku_bis_pct (Hausakku-Ladestand >= max(Wert, Untergrenze des
  Hauses), beide lesbar) oder netz_bis_ct (Viertelpreis lesbar und <= Wert, nicht bei Ziel optimierung netz) geben die Stufe zusaetzlich frei
  (gern: auch ohne Absicht und ohne PV-Ueberschuss; noetig: wie noetig.immer). Rollen wie der Planer: akku.soc, akku.floor_effektiv (die
  Untergrenze des Hauses, EINE_RESERVE_V1), preis.tibber (heute_viertel/morgen_viertel nach viertel_abruf); Ziel aus basis.anlage.ziel('optimierung')
  (fehlt es: kosten). Unlesbar -> diese Quelle aus, der Grund nennt sie.
  PROBE_AKKU_START_V3 (Schalter PROBE_AKKU_V3, Befund 15.12.: die WP-Probe startete mit SoC ueber der Reserve, der Akku trug den Mindestlauf nicht
  -- Lauf 22 statt 30 min): zusaetzlich zu V2 startet die Probe nur, wenn (SoC - max(Reserve, Untergrenze)) / 100 x ziel.w kap >= Aufnahme
  (leistung.w) x Mindestlauf; Kapazitaet unlesbar -> kein Start. Grund 'Akku reicht nicht fuer den Mindestlauf'.
TREIBER_GERAET_V3 (V1 12./13.12.2026, Bau 1 Geraetekern, Strang B, Vertrag GERAET_V1 par. 4): der EINE generische
Geraete-Treiber mit dem Steller ha_profil. Laeuft im unveraenderten Rahmen basis/treiber.py (Absicht, wer stellt, Dreifach-Sperre +
nicht_scharf, Handvorrang, Faehigkeiten, Fehlerkanal) wie basis/treiber_entity.py und basis/treiber_ha.py und uebernimmt deren Mechanik:
verlangt/bestaetigt (VERLANGT_V1), HERZSCHLAG_V1 (je gestelltem Nicht-Normal-Wert ein Ablauf, Nachsorge bei Laufluecke, Zeilen-Sperre),
MOTOR_STOPP_V1 (treiber_entity.motor_grund), TAKT_SCHUTZ_V1 (min_lauf/pause je Kontakt), TEST_SPERRE_V1 (treiber_entity.test_sperre),
NICHT_SCHARF_FRISCH_V1 (Standort je Lauf neu), geordnetes Beenden (nur eigene Werte).

GERAET_V1 (die Regel): entscheide(geraet, werte, absicht_zeile, zustand, jetzt, umfeld=None) -> {stufe, soll, grund, teile, zustand, art, fehler}
  rein, ohne HA, ohne Datei, ohne Uhr; die EINE Stelle der Regel. Wirft nie (Fehler -> fehler True, soll = Normalzustand).
  geraet        der gemischte Block wie basis.anlage.geraete() ihn liefert (mit id und stellweg; Vorlage schon gemischt).
  werte         {entity_id: {state, attributes, last_changed, last_updated}} wie HA-REST /api/states (fehlende Entity = unlesbar).
  absicht_zeile None = keine frische Absicht; sonst die Zeile {ab, bis, wort, zusatz, grund} des Stellwegs, wahlweise dazu
                'stellweg_zusatz' (der zusatz des Stellwegs, z. B. heizkurve: basis_soll, basis_von, urlaub_bis, vorheizen_ab) und 'umfeld'.
  zustand       der Treiber-Zustand des Stellwegs (wird NICHT veraendert; der neue steht im Ergebnis 'zustand'). Darin liest die Regel:
                 'g_minuten': [[epoch_s, w], ...]   Minutenwerte des Ueberschusses (gern.ueberschuss); je Aufruf kommt der Wert dieses
                                                    Aufrufs dazu (ein Wert juenger als 30 s wird ersetzt), behalten werden die mit
                                                    epoch_s > jetzt - glaetten_min*60; f = arithmetisches Mittel (60-s-Takt, 5 min: 5 Werte).
                 'g_kontakte': {kid: {'lauf_start': epoch_s, 'aus_seit': epoch_s, 'starts': ['YYYY-MM-DD', n]}}  Takt-Schutz (schreibt der Treiber)
                 'g_zahl': {'basis': x|None   Wert vor der ersten eigenen Aenderung (None: der Ist ist die Basis),
                            'rueck': x        zurueck auf die Basis geschrieben, wartet auf die Bestaetigung (schalten.bestaetige == x),
                            'hand': text      Hand (hand_min null): Pause bis die Absicht den Normalzustand will,
                            'vorheizen': iso  Merker 'Vorheizen begonnen' fuer die Ankunft urlaub_bis = iso (Stellweg-Zusatz)}
  jetzt         datetime mit Zeitzone (oder epoch_s).
  umfeld        fuer gern.ueberschuss.reserve 'rang': {'geraete': [Block, ...] (alle Geraete des Standorts), 'absicht': {stellweg: {'jetzt':
                wort|None, 'naechste': wort|None}}}; auch als absicht_zeile['umfeld']. Ohne umfeld ist die Reserve 0 (in teile genannt).
  soll          schalter: {kontakt_id: 'on'|'off'}; zahl: {'wert': x} (x None: nichts stellen); stufe = Zahl der Kontakte an bzw. 1 = nicht Basis.
  Regel je Art (Vertrag GERAET_V1 par. 2): Verweise (unlesbar -> vorgabe, vorgabe null -> FEHLER), Fuehler-Gruppen (erster/min/max, offener
  Bereich, max_alter_h ueber alter_attribut (fehlt es: ungueltig, wie bad_hk.yaml) bzw. last_updated), Bedingungen (par. 2.6), Ziel-Arten
  waerme_verschieben, temperatur_halten, sollwert; woraus noetig/gern/ueberschuss/budget; schutz freigabe/sperren/min_lauf/pause/starts_tag/
  zeitfenster. Ohne frische Absicht: noetig.ohne_plan true -> wie Wort 'frei' (noetig und gern.wenn laufen, gern.absicht nicht; Klarstellung
  der Hauptsitzung 12.12.), sonst Normalzustand.
Lauf: --alle (ein Prozess, alle Geraete des Standorts mit Steller ha_profil, Takt 60 s, je Geraet hoechstens GERAET_MAX_S) oder --stellweg NAME.
  FREMD_HA_V1: vor JEDEM schreibenden Dienst liest der Treiber die Automationen ha_regel frisch; eine nicht 'off' (auch unavailable/fehlt) ->
  FREMD, nichts geschrieben (auch nicht im Beenden) -- einzige Ausnahme: der Rueckzug eines EIGENEN Werts auf den Normalwert (RUECKZUG_V1,
  HERZSCHLAG_V1; harmlose Richtung). Scharf nur mit --scharf UND Marker ~/treiber/<stellweg>/SCHARF_OK UND Steller ha_profil UND nicht in
  nicht_scharf UND scharf.json des Motors (SPERRE_V1 + GERAETE_SCHARF_V1: nur Eintrag true; aus/alle aus/Not-Aus = nicht scharf). Sonst Schatten.
  RUECKZUG_V1 (13.12., Zweitpruefung M1): darf der Lauf nicht (mehr) stellen und stehen eigene, bestaetigte Nicht-Normal-Werte, stellt er sie mit
  --scharf oder --rueckzug EINMAL auf den Normalwert (Schalter nach dem Mindestlauf) und vergisst sie; Kanal 'RUECKZUG: ...'.
  UEBERNAHME_V1 (S3): im ersten scharfen Lauf nach FREMD uebernimmt der Treiber nur die Schaltzustaende, die schon waehrend FREMD standen
  (last_changed <= g_fremd_zuletzt), einmal; ein spaeterer Wert bleibt Hand. Waehrend FREMD weder Hand noch Uebernahme. UEBERGABE_ZAHL_V1 (S4):
  bei der Zahl vergisst der Wechsel FREMD -> scharf basis, rueck, geschrieben, hand -- der aktuelle Wunsch ist die Basis; steht der Ist
  noch auf 'geschrieben' (unser Wert blieb unberuehrt), bleiben die Merker (UEBERGABE_UNBERUEHRT_V1, Nachsicht R1).
  HAND_V1 + HAND_KONTAKT_V1 (M3): Hand am Schalter ist nur ein fremdes 'on' (nicht von uns gesetzt); ein fremdes 'off' (Auto-Off des Shelly,
  L12) ist Normal und keine Hand. Hand ruht je KONTAKT (hand_min; null = bis er wieder aus ist), die anderen Kontakte folgen der Regel.
  KONTAKT_EINZELN_V1 (M2): ein unlesbarer Kontakt bleibt unberuehrt, die anderen folgen der Regel; erst ohne lesbaren Kontakt FEHLER.
  Zahl: jede Abweichung vom bestaetigten Wert ist Hand (ausser dem Rueck-Sync nach dem Zurueckstellen); hand_min null = Pause bis Normalzustand.
  GERAETE_SCHARF_V1 (motor.py MOTOR_V13): ein Geraet ist am Motor nur mit Eintrag 'scharf': true an (fehlt Datei oder Eintrag: Schatten).
  PROFIL_SPERRE_V1: ein Geraet mit schalten.profil (WP) stellt dieser Treiber in Bau 1 nie (STOPP), auch mit Steller ha_profil.
  ZEITBUDGET_REIHE_V1 (S5): mit --einmal das am laengsten nicht gelaufene Geraet zuerst; ein uebersprungenes bekommt einen Kanal
  'UEBERSPRUNGEN: Zeitbudget' mit echtem Stand (stellt_hier, ablauf, basis bleiben aus dem letzten Kanal).
TREIBER_GERAET_V3 (13.12.2026, Bau 1b Strang T, Vertrag WP_GERAET par. 3/4): die Waermepumpe als Geraet. Die PROFIL_SPERRE_V1 faellt nur fuer
  ein Geraet mit schalten.profil UND ziel.art speicher UND ziel.regel in WP_REGELN (ist_wp; sonst bleibt sie). WpTeil (teil_neu waehlt) laeuft im
  selben Rahmen (Absicht nur Auskunft WP_ABSICHT_AUSKUNFT_V1, Steller/Marker/scharf/nicht_scharf/FREMD/Kanal); entscheide_wp (rein) ist die
  Steuerung je Lauf (Start 7 min bzw. 30 s mit frischem Plan, Verdichter aus seit schutz.pause_min 30, Puffer < Start; Stopp hart Puffer 1 min /
  Akku 30 s, weich Freigabe 15 bzw. 2 min nach Sonne, satt einmal je Flanke mit SATT_ZIEL; nur bei Kontakt an; Manager aus -> Zweig C sofort) und
  der Heartbeat an Lauf-Minuten % 5 ohne laufende Folge (Totmann, A, B, C). Die Urteile Start/Stopp/Freigabe kommen aus basis/wp_regel.py
  (Strang R, WP_GERAET par. 2; erst beim Gebrauch geladen). Das Profil (basis.anlage.profil) laeuft als Folge ueber Laeufe (g_wp.folge in der
  Ablage: warte_s/warte_vor_s als Mindestabstand im Zeitbudget, bestaetige je Lauf bis 10 s bis zur Frist, ohne_bestaetigung, bei_fehler,
  entity_je_grund nach dem Grund hart/weich/satt); Meldungen gehen in den Kanal (meldung), nie an persistent_notification. Uebergaenge par. 3.4:
  FREMD vergisst Folge und Lauf; Uebernahme ohne Folge ein; fremdes an/aus ohne Handpause; Rueckzug/Not-Aus: Folge aus fuer den eigenen Lauf
  (Karenz 5 min, sofort bei Eintrag false/Steller; nach dem Mindestlauf, Not-Aus ohne); Test-Sperre; Folge ein aelter 10 min verworfen;
  Kontakt unlesbar -> FEHLER, die Folge wartet. Kanal dazu: folge, formel (Teile), meldung, profil, zeuge (Vorlagen-Sensoren gegen die Formel).
  Die anderen Geraete laufen unveraendert (GeraetTeil); basis.json behaelt die Fassung TREIBER_GERAET_V2 (BASIS_FASSUNG).
Kanal je Stellweg ~/treiber/<stellweg>/kanal.json: der Rahmen-Kanal, dazu grund, stufe, soll, ist, ablauf, stellt_hier ({entity: wert}
  unserer Nicht-Normal-Werte), basis ({entity: Basis} der Zahl, BASIS_KANAL_V1 -- wohin ein Rueckweg sie stellt), zeuge ({alt, neu, gleich, abweichend_seit} -- der stille Zeuge der alten HA-Regel, nur Auskunft).
TREIBER_GERAET_V4 (14.12.2026, Paket 11, Vertrag ein/claude/PROBE_V1.md par. 3): PROBE_V1 -- der Geraete-Selbsttest mit Rueckweg. Je Lauf liest
  geraet_lauf <motor>/probe.json (Eigentuemer motor.py; wie scharf.json, rahmen._sperre_json); der Eintrag des Stellwegs ist dev.probe {aktiv, ...}.
  Wirkt nur, wenn der Treiber stellen darf (scharf, Marker, Steller ha_profil, nicht_scharf/Motor, nicht FREMD). Schalter/Zahl: die Probe geht als
  Absicht-Zeile mit Wort 'probe' in entscheide (nur im Geraet; der Rahmen sieht sein Soll): Schalter nach der Freigabe, Sperren nur mit trotz_sperre
  uebersprungen, dann die ersten stufe Kontakte (Ziel, Woraus, Ueberschuss, Budget, Zeitfenster entfallen; Mindestlauf, Pause, Starts gelten);
  Zahl: Basis + delta (geklemmt; ausserhalb Basis - delta), Hand und Herzschlag wie bei wert. WP (entscheide_wp, probe=): Start ohne Startbedingung
  (aktiv an, nicht angehalten, Verdichter-Pause, Puffer <= Stopp, SoC lesbar und >= max(Reserve, Untergrenze floor) -- PROBE_AKKU_START_V2, kein Motor-Stopp), einmal je Auftrag; im
  Probe-Lauf zaehlt die Stopp-Freigabe nur mit den Teilen stop_soc, stop_ziel, blind, _halt der Stopp-Bedingung (PROBE_WP_STOPP_V1: Netzbezug, Plan
  und Akku-Plan halten den Test nicht an), hoechstens bis zur Frist des startenden Auftrags (lauf.probe_bis); harter/satt-Stopp, aktiv aus wirken;
  nach dem Ende Folge aus (Grund probe) erst nach dem Mindestlauf. Die Auskunft 'wuerde' rechnet ohne Probe. Status bei laufender Probe 'OK: Probe -- ...'. Kanal: probe null | {art, seit, bis, trotz_sperre, phase abgelehnt|laeuft|endet|fertig, grund}; Merker g_probe bzw. g_wp.probe.
  Schalter PROBE (Rueckweg: sed auf False -> Verhalten und Kanaele wie V3).
Aufruf:
  python3 -B ~/basis/treiber_geraet.py --selbsttest | --mutanten
  python3 -B ~/basis/treiber_geraet.py --alle | --stellweg NAME [--scharf] [--rueckzug] [--einmal] [--takt S] [--dauer S] [--ordner DIR] [--absicht DATEI]
  RUECKZUG_V1: mit --rueckzug (oder --scharf) stellt ein Lauf, der nicht (mehr) stellen darf, eigene Nicht-Normal-Werte EINMAL zurueck auf den
  Normalwert und vergisst sie (Kanal 'RUECKZUG: ...'); ohne beides: Schatten. Die App ruft immer mit --rueckzug, --scharf nur wenn erlaubt.
"""
import copy
import datetime as dt
import json
import math
import os
import re
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from basis import treiber as rahmen          # noqa: E402
from basis import treiber_entity as te       # noqa: E402  (test_sperre, motor_grund: dieselbe Mechanik, keine zweite)

FRIST = True   # FRIST_V1 (19.12.2026): ziel art frist wie ueberschuss (das Wort des Plans entscheidet). Rueckweg: sed -i 's/^FRIST = True/FRIST = False/' basis/treiber_geraet.py (dann FEHLER am Geraet)
FASSUNG = 'TREIBER_GERAET_V26'   # V26 (Paket 62, 26.12.2026): SMARTSTART_V1 (Miele SmartStart). V25 (Paket 61, 26.12.2026): vom Geraet gemeldete Dauer, gewaehlte Frist. V24 (Paket 60, 26.12.2026): RUHE_AUSFALL_V1 (gewohnt "off": faellt die App aus, laedt das Geraet). V23 (Paket 54, 25.12.2026): NACHLADEN_V1 (geht ein Schalter nach fester Zeit von selbst aus, wird er rechtzeitig nachgeladen). V22 (Paket 53, 25.12.2026): KONTAKT_EINZELN_V1 (der kleinere Heizstab laeuft allein), ECHTE_ZEIT_V1 (Fristen stimmen auch in der Nacht der Zeitumstellung), START_ZEITEN_V1 (wann die App starten darf). V21 (Paket 52, 24.12.2026): ANSAGE_TEXT_V1 (ein neuer Wert am laufenden Geraet heisst im Protokoll nicht mehr Start). V20 (Paket 51, 24.12.2026): WERT_ANGESAGT_V1 (auch ein anderer Wert wird erst angesagt), FRIST_LUECKE_V1 (verpasster spaetester Start: naechste Frist), NIE_NETZ_V1 (Umwaelzpumpe nur mit PV-Ueberschuss), MESSUNG_KW_V1 (Zaehler in kW). V19 (Paket 50, 24.12.2026): SATZ_WERT_V1 (der Kanal traegt die eingestellten Werte fuer den Satz im Fenster, reine Auskunft). V18 (Paket 49, 24.12.2026): GERAET_ANGESAGT_V1 (was neu eingeschaltet wird, kennt der Schutz in Home Assistant vorher). V17 (Paket 48, 24.12.2026): FRIST_WEITER_V1 (ist die Frist der Tageszeit nicht mehr zu schaffen, gilt die naechste), DAUER_GELERNT_V1, REGEL_NEU_V1, BAND_EINMAL_V1 (geplanter Start und Ende fuer das Zeitband), URLAUB_ALLE_V1 (was in der Abwesenheit gilt), UEBERSCHUSS_V1/GLEICHER_RANG_V1/RUHT_V1/TAGESMENGE_V1/AUCH_OHNE_PLAN_V1 (Geraete bei PV-Ueberschuss, P1-B39), ERSTER_LAUF_V1 (Heizung, deren Schalter aus steht, P1-B36), FRIST_AN_V1 (Pflichtlauf und Legionellen, P1-B40), GRUND_SOFORT_V1, BEDENKZEIT_V1, ORTSZEIT_V1 (Zeitfenster in Ortszeit), RESERVE_FS_V1 (laufender Fernstart ohne Messung). V16 (Paket 46, 24.12.2026): START_NIE_V1: Maschinenpflege und Salz nie; Nachtspeicher rechnet mit dem Bedarf der naechsten 24 h. V15 (Paket 45, 23.12.2026): STROMHEIZUNG_V1 (Nachtspeicher, Heizung mit Raumfuehler, Thermostat), OHMPILOT direkt, WP mit einstellbarer Leistung. V14 (Paket 44, 23.12.2026): FERNSTART_TOR_V1, START_AKTION_V1 (Programm merken, wecken, genau ein Start). V13 (22.12.2026, Paket 43): STUFE_FOLGE_V1 (Stufen des Heizstabs nie ausser der Reihe). V12 (21.12.2026, doku BAU_2026-12-74): NETZ_ROLLE_V1, BEZUG_V1, LEISTUNG_V1 (stufenlose Leistung) . V11 (21.12.2026, Thread 'Haushaltsgeraete automatisch starten'): HAUSHALT_POPUP_V1 -- die Anmeldung auch aus dem Geraete-Popup des Standorts (ziel.anmeldung_helfer: ein Schalter in HA, an = angemeldet seit seinem letzten Wechsel), ziel.fertig_bis darf ein Datum mit Uhrzeit sein (input_datetime; liegt es vor der Anmeldung, gilt die Uhrzeit danach), die Laufdauer aus der Planzeile (zusatz start/ende), wenn sie da ist . V10 V10 (21.12.2026, Paket 29): WP_WEICHE_V1 (Waermepumpe ueber Griffe, basis/wp_ha.py) . V9 (20.12.2026, Paket nach 28): AKKU_WEICHE_V1 (Hausakku ueber basis/akku_ha.py) . V8 (20.12.2026, HAUSHALT_START_V1): FERNSTART_V1 (Start-Knopf in HA), START_ERKENNEN_V1 (Stecker); V7 (17.12.2026, Paket 17): WP_DECKE_EINE an (DECKE_ZENSIERT_V1); V6 (17.12.2026, Bau 3 Nacht): PROBE_PAUSE_V1, KLARTEXT_PROBE_V1, DECKE_EINE_V1; V5 (15.12.2026, Paket 13 Strang D): EINMAL_V1, NORMAL_AN_V1, QUELLEN_V1, PROBE_AKKU_START_V3; V4 (14.12.2026, Paket 11): PROBE_V1 (Geraete-Selbsttest mit Rueckweg); V3 (13.12.2026, Bau 1b Strang T): die WP als Geraet (WP_GERAET); FREMD_GRUND_V1 (13.12. abends, Paket 9b): im Schatten steht ein Fehler der Regel im Status statt 'wuerde nichts'; V2 (Paket 7): RANG_AUSKUNFT_V1; V1 (Paket 6)
BASIS_FASSUNG = 'TREIBER_GERAET_V2'   # basis.json bleibt byte-gleich wie V2 (eine liegende Basis gilt nach dem Tausch weiter)
STELLER = 'ha_profil'
TAKT_S = 60.0
GERAET_MAX_S = 20.0          # je Geraet hoechstens ein Bruchteil des Takts (Rahmen-Zeitgrenze, gekappt)
RUECKZUG_KARENZ_S = 300.0    # RUECKZUG_KARENZ_V1 (N6): so lange muss 'darf nicht stellen' ununterbrochen gelten
UEBERSPRUNGEN_FELDER = True   # UEBERSPRUNGEN_FELDER_V1 (Paket 10). Rueckweg: sed -i 's/^UEBERSPRUNGEN_FELDER = True/UEBERSPRUNGEN_FELDER = False/' basis/treiber_geraet.py
EINMAL_GESAMT_S = 22.0       # EINMAL_OHNE_BEENDEN_V1: mit --einmal alle Geraete zusammen hoechstens so lange (die App gibt dem Aufruf 25 s)
HTTP_TIMEOUT_S = 8.0
ZURUECK_WARTE_S = 10.0
ABLAUF_S_VORGABE = 300.0
TOL = 1e-6                   # Zahl: Gleichheit wie HA (w == ez); Basis automatisch +-0,5 eigens
BASIS_DATEI = 'basis.json'   # GERAET_V1 par. 4: die Basis der Zahl neben dem Zustand
TOT = ('unavailable', 'unknown', 'none', '')
WILL_WOERTER = ('frei', 'an', 'gern', 'vorladen')    # GERAET_V1 par. 2.4 reserve: der Plan will das Geraet (sg_ready: frei)
GERAET_WOERTER = ('aus', 'frei', 'gern', 'vorladen', 'normal', 'wert', 'absenken', 'anheben')
GERAET_ZUSAETZE = ['grund', 'kwh_plan', 'reserve_w', 'wert', 'art', 'basis', 'stufe', 'absenken', 'basis_soll', 'basis_von', 'urlaub_bis', 'vorheizen_ab']
GERAET_AUSKUNFT = ['rang']   # RANG_AUSKUNFT_V1 (13.12.2026, Befund Paket 6 live): der Planer (V139 vt_09) schreibt geraet.rang als Stellweg-Zusatz -- nur Auskunft, nie gestellt
FRIST_ZUSAETZE = ['start', 'ende', 'frist', 'kosten_eur']   # FRIST_AN_V1 (P1-B40): Zusatz der Zeilen einer Aufgabe mit Frist (vt_09 _gt_frist), nur Auskunft. Ohne sie lehnte der Treiber jede Zeile ab: Legionellenschaltung und Pflichtlauf liefen nie
FRIST_STARTS = 4   # so oft darf ein Pflichtlauf am Tag angehen, wenn keine Grenze eingestellt ist: ein Schalter, der von selbst abfaellt, wurde sonst jede Minute neu geschaltet
SPEICHER_ZUSAETZE = ['speicher']   # ebenso am Ladeschalter eines Speichers (vt_09 _gt_ladeschalter); Gate geraete_kette schickt die Zeilen jeder Vorlage hier durch
STROMHEIZUNG = True   # STROMHEIZUNG_V1 (V14): Geraete mit Block waerme (WAERME_V1). Rueckweg: sed -i 's/^STROMHEIZUNG = True/STROMHEIZUNG = False/' basis/treiber_geraet.py
# (dann stellt die App keine Stromheizung: die Zusaetze des Plans werden abgelehnt, ziel absicht am Schalter und schalten.art thermostat enden mit FEHLER)
WAERME_ZUSAETZE = ['bauart', 'inhalt_pct', 'kw', 'kwh_48h', 'sonne_kwh_48h', 'fehlt_kwh_48h', 'bedarf_quelle', 'gezaehlt']   # dieselbe Liste wie _GT_WAERME_ZUSAETZE im Verteiler (Gate geraete_kette; P1-B36). Auskunft des Plans an der Zeile und am Stellweg, nie gestellt
RUHE_AUS = True   # RUHE_AUS_V1 (Paket 58): eine Warmwasser-Waermepumpe mit gewohnter Betriebsart "off" wird nie kalt. Rueckweg: sed -i 's/^RUHE_AUS = True/RUHE_AUS = False/' basis/treiber_geraet.py (dann heizt sie wie vorher nur bei Ueberschuss)
WASSER = True   # WARMWASSER_PLAN_V1 (Paket 58): Geraete mit Block wasser (basis/warmwasser.py). Rueckweg: sed -i 's/^WASSER = True/WASSER = False/' basis/treiber_geraet.py (dann bleibt ein Elektroboiler an und eine Warmwasser-Waermepumpe folgt nur dem gemessenen Ueberschuss)
WASSER_ZUSAETZE = ['ziel_c', 't_c', 'reicht_bis', 'verbrauch_kwh_tag', 'verbrauch_quelle', 'kw', 'kwh_48h', 'sonne_kwh_48h', 'gezaehlt', 'hygiene', 'urlaub']   # dieselbe Liste wie _GT_WASSER_ZUSAETZE im Verteiler (Gate geraete_kette)
ERSTER_LAUF_S = 300.0   # ERSTER_LAUF_V1 (P1-B36): eine Heizung, deren Automatik gerade eingeschaltet wurde (nie gefuehrt oder so lange nur Auskunft), uebernimmt die App, wie sie steht. Vorher galt ein
# ausgeschalteter Nachtspeicher als Hand und blieb 12 h kalt. Not-Aus, fehlender Marker und unlesbare scharf.json zaehlen nicht (automatik_aus): sie nehmen niemandem seine Hand
WAERME_LUECKE_S = 150.0   # war der letzte Lauf laenger her, hat vielleicht der Schutz in Home Assistant zurueckgestellt (ab 180 s) -- das ist keine Hand
ZAHL_WOERTER_NORMAL = ('normal', 'aus', 'frei', 'gern', 'vorladen')
ZEUGE_FRISCH_MIN = 15.0
PROBE = True   # PROBE_V1 (Paket 11). Rueckweg: sed -i 's/^PROBE = True/PROBE = False/' basis/treiber_geraet.py
PROBE_DATEI = 'probe.json'   # PROBE_V1: <motor>/probe.json (Eigentuemer motor.py, MOTOR_V15)
PROBE_FASSUNG = 'PROBE_V1'
PROBE_MAX_S = 3600.0         # PROBE_V1: bis - seit hoechstens 60 min (der Motor prueft; der Treiber nimmt nichts Laengeres an)
PROBE_FERTIG_S = 1800.0      # PROBE_V1: phase fertig bleibt hoechstens so lange stehen
PROBE_DELTA = 10.0           # PROBE_V1: Vorgabe delta der Zahl
PROBE_DELTA_MAX = 50.0       # PROBE_V1: |delta| 1..50
PROBE_PAUSE = True   # PROBE_PAUSE_V1 (V6). Rueckweg: sed -i 's/^PROBE_PAUSE = True/PROBE_PAUSE = False/' basis/treiber_geraet.py
PROBE_WARTE_MAX_S = 600.0    # PROBE_PAUSE_V1: so lange wartet eine Probe hoechstens auf das Ende einer Mindestpause (Entscheidung 16.12.: <= 10 min)
KLARTEXT_PROBE = True   # KLARTEXT_PROBE_V1 (V6). Rueckweg: sed -i 's/^KLARTEXT_PROBE = True/KLARTEXT_PROBE = False/' basis/treiber_geraet.py
PROBE_TROTZ = ('stop_soc', 'blind')   # TROTZDEM_V1 (24.12.2026): mit trotz_sperre haelt der Akku fuers Haus diesen einen Lauf nicht auf (einmal Netzstrom); Ziel erreicht, angehalten, Puffer voll und Pause gelten weiter
PROBE_WP_STOPP = ('stop_soc', 'stop_ziel', 'blind', '_halt')   # PROBE_WP_STOPP_V1: diese Teile der Stopp-Bedingung stoppen auch im Probe-Lauf (Akku fuers Haus, satt/Ziel, Messung blind, angehalten)
EINMAL = True   # EINMAL_V1 (Paket 13). Rueckweg: sed -i 's/^EINMAL = True/EINMAL = False/' basis/treiber_geraet.py
NORMAL_AN = True   # NORMAL_AN_V1 (Paket 13). Rueckweg: sed -i 's/^NORMAL_AN = True/NORMAL_AN = False/' basis/treiber_geraet.py
QUELLEN = True   # QUELLEN_V1 (Paket 13, GERAET_V2). Rueckweg: sed -i 's/^QUELLEN = True/QUELLEN = False/' basis/treiber_geraet.py
PROBE_AKKU_V3 = True   # PROBE_AKKU_START_V3 (Paket 13, E8). Rueckweg: sed -i 's/^PROBE_AKKU_V3 = True/PROBE_AKKU_V3 = False/' basis/treiber_geraet.py
TAKT_NORMAL_AN = True   # TAKT_NORMAL_AN_V1 (Paket 13, M1). Rueckweg: sed -i 's/^TAKT_NORMAL_AN = True/TAKT_NORMAL_AN = False/' basis/treiber_geraet.py
ANMELDUNG_DATEI = 'anmeldung.json'   # EINMAL_V1: <motor>/anmeldung.json (Eigentuemer motor.py, MOTOR_V16)
ANMELDUNG_FASSUNG = 'ANMELDUNG_V1'
EINMAL_DAUER_MIN = 120.0     # EINMAL_V1: Vorgaben von ziel.einmal (Katalog V37: dauer_min 120, fertig_w 5, fertig_min 5)
EINMAL_FERTIG_W = 5.0
HAUSHALT_W = 2000.0   # ANSCHLUSS_LAST_V1: so viel zieht eine Maschine beim Heizen, wo keine Leistung eingetragen ist
EINMAL_FERTIG_MIN = 5.0
EINMAL_ZUSAETZE = ('start', 'ende', 'kosten_eur', 'fristen', 'frist_ab')   # EINMAL_V1: Zusatz der Zeilen des Planers (vt_09 V140) -- nur Auskunft, gelesen wird start
EINMAL_PLAN_WARTE_MIN = 20.0   # EINMAL_V1: so lange haelt der Treiber nach der Anmeldung aus, bis der Plan sie kennt (Wort frei/normal), danach Normalzustand
FERNSTART = True   # FERNSTART_V1 (HAUSHALT_START_V1). Rueckweg: sed -i 's/^FERNSTART = True/FERNSTART = False/' basis/treiber_geraet.py (ein Geraet fernstart stellt dann nichts: FEHLER schalten.art)
FS_BEREIT = ('programmed',)   # FERNSTART_V1: Vorgabe schalten.status.bereit (Miele: Programm gewaehlt; waiting_to_start = Startvorwahl am Geraet -> die App laesst es, ausser SMARTSTART_V1)
FS_LAEUFT = ('in_use', 'pause', 'rinse_hold')   # FERNSTART_V1: Vorgabe schalten.status.laeuft
FS_DRUECKE = 2               # FERNSTART_V1: so oft drueckt der Treiber je Anmeldung hoechstens
FS_WIEDER_S = 180.0          # FERNSTART_V1: so lange wartet er nach einem Druck auf 'laeuft', bevor er noch einmal drueckt
FRIST_REGEL = True   # FRIST_REGEL_V1 (22.12.2026, Nutzer: ab 19:30 bis 6 Uhr, ab 6 Uhr bis nachmittags): ziel.fertig_regeln. Rueckweg: sed -i 's/^FRIST_REGEL = True/FRIST_REGEL = False/' basis/treiber_geraet.py
FS_PROGRAMM = True   # FS_PROGRAMM_V1 (22.12.2026, gemessen: die Miele schaltet sich ~9 min nach der Wahl aus, das Programm ist dann weg): Programm
# merken, zur Startzeit wecken, mit genau diesem Programm starten. Rueckweg: sed -i 's/^FS_PROGRAMM = True/FS_PROGRAMM = False/' basis/treiber_geraet.py
FS_SCHLAF = ('off',)                      # FS_PROGRAMM_V1: Vorgabe schalten.status.schlaf
FS_WACH = ('on', 'idle', 'programmed')    # FS_PROGRAMM_V1: geweckt und ohne Lauf -- die Aktion setzt das Programm selbst (der Knopf bleibt nach dem Wecken gesperrt)
FS_WACH_W = 60.0                          # FS_KNOPF_NEU_V1: mehr zieht kein Hausgeraet, das nur auf den Start wartet (Anzeige, WLAN, Tuerschloss)
FS_TEST_START = 'test_start.json'         # TEST_START_V1: neben zustand.json; geschrieben vom Schalt-Test, gelesen vom Treiber
FS_ANLAUF_S = 600.0                       # FS_PROGRAMM_V1: so lange darf der Anlauf nach dem Befehl dauern; danach Hinweis (die Aktion wird nie wiederholt)
FS_STANDARD_S = 120.0                     # FS_PROGRAMM_V1: so lange muss der Standard ruhig dastehen, bevor er fuer eine Anmeldung ohne Wahl gilt
FS_NEU_S = 6 * 3600.0                     # FS_PROGRAMM_V1: eine neue Wahl so lange nach der Uebernahme ist ein neuer Lauf
FS_AUS = ('off', 'power_off', 'inactive')  # NACH_LAUF_V2: ganz aus
FS_TUER_TEXT = 'T\u00fcr ist offen'          # wie programm.py TUER_AUF
NACHLADEN = True   # NACHLADEN_V1 (25.12.2026): manche Schalter gehen als Schutz nach fester Zeit von selbst aus (Shelly Auto-Aus, Steckdosen mit Abschalttimer). Der Treiber merkt sich,
                   # wie lange das Geraet nach unserem Ein lief; zweimal dieselbe Zeit = eigene Abschaltung. Danach schickt er das Ein nach 40 % der Zeit noch einmal. Der Schutz im
                   # Geraet bleibt: faellt die App aus, geht es wie bisher aus. Startet das Ein den Zaehler nicht neu, merkt er das am naechsten Aus und laesst es.
                   # Nur an Geraeten, die gefahrlos laenger laufen duerfen (nachladbar).
                   # Rueckweg: sed -i 's/^NACHLADEN = True/NACHLADEN = False/' basis/treiber_geraet.py
NACHLADEN_NACH = 0.4         # Anteil der Zeit bis zum naechsten Ein; nicht die Haelfte, sonst fiele das zweite genau auf das Aus
NACHLADEN_MIN_S = 300.0      # kuerzere Laeufe sagen nichts
NACHLADEN_TOL = (20.0, 0.02, 60.0)   # gleich lang: auf 20 s oder 2 %, hoechstens 60 s (HA fragt manche Steckdosen nur alle 30 s)
NACHLADEN_NEU_S = 86400.0    # wirkte das Ein zweimal nicht, wird es nach einem Tag wieder versucht
ANSAGE = True   # GERAET_ANGESAGT_V1 (P1-C29, Paket 49): die Integration fragt alle 30 s. Starb die App in den Sekunden nach dem Einschalten, kannte ihr Schutz das nicht, und das Geraet
                # blieb an. Jetzt nennt der Kanal den neuen Wert vorher (stellt_hier); gesendet wird, sobald die Integration danach gefragt hat (1 bis 2 min). Zurueckstellen wartet nie.
                # Rueckweg: sed -i 's/^ANSAGE = True/ANSAGE = False/' basis/treiber_geraet.py
WERT_ANGESAGT = True   # WERT_ANGESAGT_V1 (Paket 51): auch ein anderer Wert an einer Entity, die schon von uns steht (Zahl 40 -> 70, andere Betriebsart, Hausakku halten -> laden),
                # wird erst angesagt. Der Kanal nennt ihn im Feld angesagt neben dem alten in stellt_hier: Faellt die App gleich danach aus, stellt die Integration von beiden zurueck,
                # statt den neuen fuer den Handgriff eines Menschen zu halten. Nie wartet: der Normalzustand (auch am vollen Hausanschluss), eine Leistung, die jede Minute
                # folgt, eine Waermepumpe, die gesperrt, und ein Thermostat, das abgesenkt wird. Rueckweg: sed -i 's/^WERT_ANGESAGT = True/WERT_ANGESAGT = False/' basis/treiber_geraet.py
ANSAGE_NACH_S = 25.0    # die Frage der Integration muss mindestens so viel juenger sein als die Ansage (der Kanal liegt erst am Ende des Laufs)
ANSAGE_ALT_S = 150.0    # so lange nicht mehr verlangt: die Ansage verfaellt
ANSAGE_MAX_S = 300.0    # laenger wartet kein Geraet, auch wenn sich der Wert staendig aendert
ANSAGE_GRUND = 'Start angesagt, Home Assistant sichert ihn gleich ab'
ANSAGE_WERT = 'Neuer Wert angesagt, Home Assistant sichert ihn gleich ab'   # ANSAGE_TEXT_V1 (Paket 53): das Geraet laeuft schon, nur der Wert wechselt
LUECKE_S = 300.0                          # LUECKE_V1: so lange ohne Lauf der Regel gilt als Luecke (Takt 60 s)
OHNE_LAUF_S = 600.0                       # OHNE_LAUF_V1: so lange nach dem Start ohne Lauf, dann sagt es die App
OHNE_LAUF_ENDE_S = 1200.0                 # ... und so lange, dann endet die Anmeldung am Stecker (er bleibt an)
FS_UNBEREIT_S = 900.0                     # KNOPF_WARTET_V1: so lange nicht mehr startbereit, dann sagt es die App (Geraet hat sich ausgeschaltet, Fernstart aus, Tuer offen)
FRIST_VERFEHLT_S = 600.0                  # GRUND_SOFORT_V1: so weit hinter dem spaetesten Start nennt der Grund die Frist nicht mehr
FS_BEDENK_S = 60.0                         # BEDENKZEIT_V1 (Gegenleser Paket 48, G1): selbst uebernommen startet es fruehestens so lange nach der Uebernahme bzw. der letzten Wahl am Geraet
FS_SOFORT_S = 900.0                       # FS_PROGRAMM_V1: so lange wartet 'jetzt starten' mindestens auf ein startbereites Geraet
FS_NACH_S = 3 * 3600.0                    # FS_PROGRAMM_V1: so lange gilt nach einem Lauf das gezeigte Programm nicht als neue Wahl (sonst, bis es schlief)
FS_DAUERN, FS_DAUER_PROGRAMME = 5, 30   # LAUF_DAUER_V1: so viele Laeufe je Programm, so viele Programme
FS_DAUER_LUECKE_S, FS_DAUER_MIN = 300.0, (10.0, 720.0)   # LAUF_DAUER_V1: Anfang und Ende gelten nur, wenn der Treiber kurz davor hinsah; was kuerzer oder laenger ist, war kein Lauf
FS_DAUER_ANTEIL = 0.4                      # LAUF_DAUER_V1: auch mit gemeldetem Ende (manche melden es nach einem Abbruch) mindestens dieser Teil des Erwarteten
FS_PAUSE = ('pause', 'rinse_hold')
MELDET = True   # GERAET_MELDET_V1 (26.12.2026): Restzeit, Programm und Einstellungen, die das Geraet schon vor dem Start meldet (motor/meldet.json: welche Entity was ist, sagt die Integration). Rueckweg: sed -i 's/^MELDET = True/MELDET = False/' basis/treiber_geraet.py
MELDET_DATEI, MELDET_FASSUNG = 'meldet.json', 'MELDET_V1'   # wie motor.py
MELDET_FELDER = ('programm', 'restzeit', 'temperatur', 'schleudern', 'trocken', 'prognose', 'smartgrid', 'start', 'ende')
SMARTSTART = True   # SMARTSTART_V1 (26.12.2026): Miele SmartStart -- am Geraet sind SmartGrid an, Programm und Zeit gewaehlt und Start gedrueckt; es wartet verriegelt auf das Signal von aussen und startet am Ende seiner Zeit
#   selbst. Dann ist es startbereit, auch ohne Fernstart (MobileStart), sobald sein Start-Knopf frei ist. Rueckweg: sed -i 's/^SMARTSTART = True/SMARTSTART = False/' basis/treiber_geraet.py (die App laesst es, wie jede Startvorwahl)
SMART_RAND_S, SMART_NEU_S = 600.0, 300.0   # wie motor.py: die Frist liegt so weit vor dem Ende am Geraet; erst so viel Unterschied ist ein anderes Ende
FS_SMART = 'waiting_to_start'              # SMARTSTART_V1: so heisst der Status, solange es wartet
MELDET_ALT_S = 24 * 3600.0                 # so lange gilt, was es vor dem Ausschalten meldete
LAUF_KWH, LAUF_LUECKE_S, LAUF_MERK = (0.02, 12.0), 600.0, 40   # LAUF_MERKEN_V1: glaubhafter Verbrauch eines Laufs, laengste Luecke, so viele Laeufe
LAUF_MEHR = 0.5                            # GERAET_MELDET_V1: hoechstens um diesen Teil laenger als gemeldet, auch wenn der letzte Lauf laenger ueberzog
LAENGEN = ('kurz', 'normal', 'lang')       # LAENGE_V1: am Stecker, wie der Mensch den Lauf in der Nachricht nennt
FS_ENDE = ('program_ended',)              # FS_PROGRAMM_V1: das Geraet zeigt das Ende eines Laufs
FS_MERKER_S = 12 * 3600.0                 # FS_PROGRAMM_V1: so lange gilt eine Wahl ohne Anmeldung
FS_MERKER_OHNE_S = 600.0                  # FS_PROGRAMM_V1: so lange gilt sie nach dem Abmelden noch (Aussetzer)
FS_WECKE = 2                              # FS_PROGRAMM_V1: so oft weckt der Treiber je Anmeldung hoechstens
FS_AKTIONEN = {('miele', 'set_program'): ('device_id', 'program_id')}   # FS_PROGRAMM_V1: die einzigen Aktionen ohne entity_id (Feld des Geraets, Feld der Nummer)
FS_STARTAKTIONEN = {('home_connect', 'start_selected_program'): 'device_id'}   # START_WEGE_V1 (schalten.aktion): startet das am Geraet Gewaehlte samt Einstellungen (Feld des Geraets)
FS_NIE = ('no_program', 'maintenance', 'rinse_salt')   # START_NIE_V1: nie von allein, auch wenn sie in der Liste stehen (wie geraete_tabelle START_NIE_NAMEN)
FS_KEIN_PROGRAMM = ('no_program', 'none', '')
FS_DIENSTE = {'button': 'press', 'input_button': 'press', 'script': 'turn_on', 'select': 'select_option', 'input_select': 'select_option'}   # FERNSTART_V1: Domain des Start-Knopfs -> Dienst; START_WEGE_V1: eine Auswahl startet mit ihrer option (Samsung, LG)
ERKENNEN = True   # START_ERKENNEN_V1 (HAUSHALT_START_V1). Rueckweg: sed -i 's/^ERKENNEN = True/ERKENNEN = False/' basis/treiber_geraet.py (nur Knopf-Anmeldung wie V7)
ERKENNEN_ANLAUF_W = 10.0     # START_ERKENNEN_V1: Vorgabe ziel.anlauf_w (Stecker: der Start am Geraet zieht mehr als die Bereitschaft)
ERKENNEN_RUHE_MIN = 30.0     # ZP_RUHE_V1: erkannt wird nur ein Anlauf nach mindestens so langer ununterbrochener Ruhe (unter anlauf_w) -- eine Pause mitten im Programm ist kuerzer
POPUP = True   # HAUSHALT_POPUP_V1. Rueckweg: sed -i 's/^POPUP = True/POPUP = False/' basis/treiber_geraet.py (nur die Anmeldung beim Motor wie V10)
ERKENNEN_LUECKE_S = 300.0    # ZP_RUHE_V1: die Ruhe muss bis hoechstens so kurz vor dem Anlauf gesehen sein (App aus, Messung weg -> Ruhe gilt nicht)
NETZ_ROLLE = True   # NETZ_ROLLE_V1 (V12, 21.12.2026): nennt der Block kein ueberschuss.netz_w, gilt die Rolle netz.w des Standorts -- jede Vorlage traegt null,
#   und ohne Netz sah ein in der App angelegtes Geraet nie Ueberschuss (max(0, -0) + eigene Aufnahme). Rueckweg: sed -i 's/^NETZ_ROLLE = True/NETZ_ROLLE = False/' basis/treiber_geraet.py
BEZUG = True   # BEZUG_V1 (V12): traegt der Block ueberschuss.bezug_zaehlt true, zaehlen Netzbezug und Entladung des Hausakkus gegen den Ueberschuss (sonst haelt
#   sich ein laufender Heizstab mit seiner eigenen Aufnahme selbst an, auch aus Netz oder Akku). Bloecke ohne das Feld rechnen wie V11.
#   Rueckweg: sed -i 's/^BEZUG = True/BEZUG = False/' basis/treiber_geraet.py
QUELLEN_ROLLEN = {'soc': 'akku.soc', 'untergrenze': 'akku.floor_effektiv', 'preis': 'preis.tibber'}   # QUELLEN_V1: dieselben Rollen wie der Planer (vt_01)


class _Fehler(Exception):
    pass


# ---------------- reine Helfer ----------------
def _zahl(v):
    if isinstance(v, bool):
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _epoch(t):
    if isinstance(t, (int, float)) and not isinstance(t, bool):
        return float(t)
    return t.timestamp()


def _t(s):
    """ISO mit Zone -> epoch_s oder None"""
    try:
        return rahmen.parse_iso(s).timestamp()
    except Exception:
        return None


def _kopie(o):
    return json.loads(json.dumps(o))


def _z(werte, eid):
    z = (werte or {}).get(eid) if isinstance(eid, str) else None
    return z if isinstance(z, dict) else None


def _roh(werte, eid, attribut=None):
    """-> Wert der Entity (state oder Attribut) oder None, wenn unlesbar (fehlt, unavailable, unknown, Attribut fehlt/null)"""
    z = _z(werte, eid)
    if z is None:
        return None
    if attribut:
        a = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
        v = a.get(attribut)
        return None if v is None else v
    st = z.get('state')
    if st is None or (isinstance(st, str) and st.strip().lower() in TOT):
        return None
    return st


IN_WATT = {'kW': 1000.0, 'KW': 1000.0, 'kw': 1000.0, 'MW': 1000000.0}   # MESSUNG_KW_V1


def _watt(werte, eid):
    """MESSUNG_KW_V1 (24.12.2026): die Leistungsmessung eines Geraets in W, umgerechnet nach ihrer Einheit; None = unlesbar. Bis dahin las nur eigen_w kW: fertig_w (Haushaltsgeraet)
    und der Ueberschuss ohne eigenen Verbrauch nahmen 2,2 kW als 2 W -- das Geraet galt mitten im Lauf als fertig."""
    v = _zahl(_roh(werte, eid))
    u = ((_z(werte, eid) or {}).get('attributes') or {}).get('unit_of_measurement') if v is not None else None
    return v * IN_WATT.get(u.strip(), 1.0) if isinstance(u, str) else v


def _state(werte, eid):
    z = _z(werte, eid)
    return z.get('state') if z else None


def _frisch(werte, eid, t, minuten):
    z = _z(werte, eid)
    lu = _t(z.get('last_updated')) if z else None
    return lu is not None and t - lu <= minuten * 60.0


def _ist_verweis(v):
    return isinstance(v, dict) and 'entity' in v and 'op' not in v and set(v) <= {'entity', 'attribut', 'vorgabe', 'pruef_frisch'}


def verweis(v, werte, t, frische_min=None, zahl=True, wo='Verweis'):   # GERAET_V1 par. 2
    """Zahl/Text oder Verweis -> Wert; unlesbar -> vorgabe; vorgabe null -> _Fehler (das Geraet ist FEHLER, Grund nennt die Entity)"""
    if not _ist_verweis(v):
        if zahl and v is not None and _zahl(v) is None:
            raise _Fehler('%s: %r ist keine Zahl' % (wo, v))
        return _zahl(v) if zahl and v is not None else v
    roh = _roh(werte, v['entity'], v.get('attribut'))
    if roh is not None and frische_min and v.get('pruef_frisch') and not _frisch(werte, v['entity'], t, frische_min):
        roh = None
    x = _zahl(roh) if zahl else roh
    if x is None:
        if v.get('vorgabe') is None:
            raise _Fehler('%s unlesbar (%s)' % (v['entity'], wo))
        return _zahl(v['vorgabe']) if zahl else v['vorgabe']
    return x


RAUM_ALTER_H = 3.0   # FUEHLER_LEBT_V1: eine Stromheizung heizt nach Temperatur ohne Rueckfrage; nennt ihr Fuehler kein max_alter_h, gilt dieses (wie die Vorlage stromheizung_raum)


def gruppe(g, werte, t, alter_h=None, grad_f=False):   # GERAET_V1 par. 2.3 Fuehler-Gruppe
    """-> {'wert', 'entity', 'eintrag', 'grund'}; wert None = kein gueltiger Fuehler. alter_h: Vorgabe fuer Fuehler ohne max_alter_h; grad_f: einen Fuehler in Fahrenheit umrechnen"""
    b = g.get('bereich') if isinstance(g.get('bereich'), list) and len(g['bereich']) == 2 else [None, None]
    lo, hi = _zahl(b[0]), _zahl(b[1])
    gueltig = []
    for e in g.get('entities') or []:
        e = {'entity': e} if isinstance(e, str) else e
        x = _zahl(_roh(werte, e.get('entity')))
        if grad_f and x is not None and _roh(werte, e.get('entity'), 'unit_of_measurement') in ('\u00b0F', 'F'):   # WARMWASSER_PLAN_V1: der Plan rechnet ihn auch um
            x = (x - 32.0) / 1.8
        if x is None or (lo is not None and not x > lo) or (hi is not None and not x < hi):
            continue
        mh = _zahl(e.get('max_alter_h', alter_h))
        if mh is not None:
            if e.get('alter_attribut'):
                ts = _t(_roh(werte, e['entity'], e['alter_attribut']))
            else:
                z_ = _z(werte, e['entity']) or {}
                ts = _t(z_.get('last_reported')) or _t(z_.get('last_updated'))   # FUEHLER_LEBT_V1: ein ruhiger Raum meldet denselben Wert, last_updated steht dann still
            if ts is None or not (t - ts) / 3600.0 < mh:
                continue
        gueltig.append((x, e))
    if not gueltig:
        return {'wert': None, 'entity': None, 'eintrag': None, 'grund': '%s unlesbar' % g.get('id')}
    w = g.get('wahl') or 'erster'
    if w == 'min':
        x, e = min(gueltig, key=lambda p: p[0])
    elif w == 'max':
        x, e = max(gueltig, key=lambda p: p[0])
    else:
        x, e = gueltig[0]
    return {'wert': x, 'entity': e['entity'], 'eintrag': e, 'grund': None}


def _bool_text(s):
    return isinstance(s, str) and s.strip().lower() in ('true', 'false')


def _gleich_text(a, b):
    sa, sb = str(a), str(b)
    if _bool_text(sa) and _bool_text(sb):
        return sa.strip().lower() == sb.strip().lower()
    return sa == sb


def vergleich(a, op, w):   # GERAET_V1 par. 2.6: Zahlen numerisch, sonst Text; Bool-Texte bei ==/!= klein verglichen, in/nicht_in genau
    if op in ('in', 'nicht_in'):
        drin = any(str(a) == str(x) for x in (w if isinstance(w, list) else [w]))   # wie HA 'state in [...]': genau
        return drin if op == 'in' else not drin
    x, y = _zahl(a), _zahl(w)
    if op in ('<', '<=', '>', '>='):
        if x is None or y is None:
            return None
        return {'<': x < y, '<=': x <= y, '>': x > y, '>=': x >= y}[op]
    if op in ('==', '!='):
        g = (x == y) if (x is not None and y is not None) else _gleich_text(a, w)
        return g if op == '==' else not g
    raise _Fehler('Bedingung: op %r unbekannt' % (op,))


def bedingung(b, werte, t, frische_min=None):   # GERAET_V1 par. 2.6
    """-> (wahr, unlesbar, text); ein unlesbarer Verweis im Wert ohne vorgabe -> _Fehler"""
    text = b.get('text') or b.get('entity')
    wv = b.get('wert')
    if _ist_verweis(wv):
        wv = verweis(wv, werte, t, frische_min, zahl=b.get('op') in ('<', '<=', '>', '>='), wo='Bedingung %s' % text)
    roh = _roh(werte, b.get('entity'), b.get('attribut'))
    unl = roh is None
    if not unl and b.get('frisch_min') is not None and not _frisch(werte, b['entity'], t, _zahl(b['frisch_min'])):
        unl = True
    if not unl and frische_min and b.get('pruef_frisch') and not _frisch(werte, b['entity'], t, frische_min):
        unl = True
    if not unl:
        r = vergleich(roh, b.get('op'), wv)
        if r is None:
            unl = True
    if unl:
        return b.get('unlesbar') == 'wahr', True, text
    if r and b.get('seit_min') is not None:
        lc = _t((_z(werte, b['entity']) or {}).get('last_changed'))
        if lc is None:
            return b.get('unlesbar') == 'wahr', True, text
        r = (t - lc) >= _zahl(b['seit_min']) * 60.0
    return bool(r), False, text


def _verweise(g, werte, t):
    """alle Verweise des Blocks an den Stellen des Vertrags -> {pfad: wert}; ein unlesbarer ohne vorgabe -> _Fehler (FEHLER des Geraets)"""
    fm = _zahl((g.get('schutz') or {}).get('frische_min'))
    P = {}
    z = g.get('ziel') or {}
    for k in ('gefaelle_min_k', 'soll', 'plus_k', 'hysterese_k'):
        if z.get(k) is not None:
            P['ziel.' + k] = verweis(z[k], werte, t, fm, wo='ziel.' + k)
    for k in ('noetig', 'gern'):
        v = (z.get('hoechstens') or {}).get(k)
        if v is not None:
            try:   # STUFE_EINZELN_V1 (Gleichheitsprobe 13.12.): eine unlesbare Obergrenze nimmt nur IHRE Stufe weg, nie das Geraet (wie HA:
                P['ziel.hoechstens.' + k] = verweis(v, werte, t, fm, wo='ziel.hoechstens.' + k)   # Grund 1 faellt, Grund 2/3 bleiben)
            except _Fehler as e_:
                P['_unlesbar.hoechstens.' + k] = str(e_)
    for i, gr in enumerate(z.get('fuehler') or []):
        for j, e in enumerate(gr.get('entities') or []):
            if isinstance(e, dict) and e.get('soll') is not None:
                P['fuehler.%d.%d.soll' % (i, j)] = verweis(e['soll'], werte, t, fm, wo='Soll %s' % e.get('entity'))
    b = (g.get('woraus') or {}).get('budget')
    if isinstance(b, dict):
        for k in ('heute_kwh', 'max_kwh', 'max_kwh_vorladen'):
            if b.get(k) is not None:
                P['budget.' + k] = verweis(b[k], werte, t, fm, wo='budget.' + k)
    s = g.get('schutz') or {}
    for k in ('min_lauf_min', 'pause_min', 'starts_tag'):
        if s.get(k) is not None:
            P['schutz.' + k] = verweis(s[k], werte, t, fm, wo='schutz.' + k)
    return P


STUFE_FOLGE = True   # STUFE_FOLGE_V1 (Zweitpruefer Paket 42): reicht der Ueberschuss nicht fuer alle Stufen, zaehlt am selben Fuehler die Reihenfolge der Kontakte. Vorher galt in der
# Hysterese nur der Kontakt, der gerade an ist: Stufe 2 (4000 W) lief allein mit der Schwelle von Stufe 1 (2000 W) weiter, die Differenz kam aus dem Netz. Kontakte mit eigenem
# Fuehler (oben/unten) bleiben, wie sie sind. Rueckweg: sed -i 's/^STUFE_FOLGE = True/STUFE_FOLGE = False/' basis/treiber_geraet.py


def _mindestlauf_bis(zn, k, t, P):
    """-> Zeit (s), bis zu der der Kontakt k wegen seines Mindestlaufs an bleibt; None, wenn er ausgehen darf"""
    ls = _zahl(((zn.get('g_kontakte') or {}).get(k) or {}).get('lauf_start'))
    bis = None if ls is None else ls + (P.get('schutz.min_lauf_min') or 0.0) * 60.0
    return bis if bis is not None and t < bis else None


def _takt_wartet(zn, k, t, P, tag):   # KONTAKT_EINZELN_V1: dieselben zwei Gruende wie in _schutz_takt
    """-> True, wenn der Kontakt k (gerade aus) jetzt nicht angehen darf: Mindestpause oder Starts je Tag"""
    kz, st = (zn.get('g_kontakte') or {}).get(k) or {}, P.get('schutz.starts_tag')
    a, n = _zahl(kz.get('aus_seit')), kz.get('starts')
    return (a is not None and t < a + (P.get('schutz.pause_min') or 0.0) * 60.0) or (st is not None and isinstance(n, list) and n[:1] == [tag] and n[1] >= st)


def _stufe_folge(berechtigt, K):
    """-> berechtigte Kontakte in ihrer Reihenfolge, je Fuehler ohne Luecke davor"""
    ziel = dict((k['id'], k.get('ziel')) for k in K)
    ids = [k['id'] for k in K]
    return [i for n, i in enumerate(ids) if i in berechtigt or any(j in berechtigt and ziel[j] == ziel[i] for j in ids[n + 1:])]


def ue_stufe(f, ue, n_an):   # GERAET_V1 par. 2.4: Stufe k erlaubt ab aus_w[k-1] (laufen >= k Kontakte), sonst ab ein_w[k-1]
    if f is None:
        return 0
    best = 0
    for k in range(1, len(ue.get('ein_w') or []) + 1):
        schwelle = ue['aus_w'][k - 1] if n_an >= k else ue['ein_w'][k - 1]
        if f >= schwelle:
            best = k
    return best


KONTAKT_EINZELN = True   # KONTAKT_EINZELN_V1 (Paket 53): folgt jeder Kontakt seinem eigenen Fuehler (Heizkoerper oben/unten), gilt fuer ihn, was er selbst braucht. Vorher galt je Stufe
# die Schwelle der groessten Kontakte (STUFE_EINZELN_W_V1): 500 W neben 1500 W liefen erst ab 1650 W Ueberschuss. Nur mit bezug_zaehlt.
# Rueckweg: sed -i 's/^KONTAKT_EINZELN = True/KONTAKT_EINZELN = False/' basis/treiber_geraet.py


def einzeln_schwelle(g):
    """KONTAKT_EINZELN_V1 -> schwelle(ids) = (ein_w, aus_w) fuer genau diese Kontakte zusammen, oder None: die Regel gilt an diesem Geraet nicht. Die Schwelle der Stufe ist nach den
    groessten Kontakten bemessen; wer weniger zieht, braucht um den Unterschied weniger, aber nie weniger, als er zieht. Rein, wirft nie."""
    try:
        ue = g['woraus']['gern']['ueberschuss']
        K, je = g['schalten'].get('kontakte'), g['leistung'].get('w')
        if not (KONTAKT_EINZELN and g['schalten'].get('art') == 'schalter' and g['ziel'].get('art') == 'temperatur_halten' and bezug_zaehlt(ue) and isinstance(je, list)
                and len(set(str(k.get('ziel')) for k in K)) > 1 and len(K) == len(je) == len(ue['ein_w']) == len(ue['aus_w'])):
            return None
        ein, aus, gross = [float(x) for x in ue['ein_w']], [float(x) for x in ue['aus_w']], sorted((float(x) for x in je), reverse=True)
        je = dict((k['id'], float(x)) for k, x in zip(K, je))
    except (AttributeError, KeyError, TypeError, ValueError):
        return None

    def schwelle(ids):
        n, zieht = len(ids), sum(je[i] for i in ids)
        weniger = sum(gross[:n]) - zieht
        return max(zieht, ein[n - 1] - weniger), max(zieht, aus[n - 1] - weniger)
    return schwelle


def einzeln_wahl(berechtigt, K, an, f, schwelle, wartet=()):
    """KONTAKT_EINZELN_V1 -> die Kontakte, die f zusammen traegt, in ihrer Reihenfolge. Reicht es fuer einen nicht oder darf er noch nicht wieder an (wartet), kommt der naechste mit
    eigenem Fuehler dran; am selben Fuehler geht die zweite Stufe nie ohne die erste. Rein."""
    ziel, on, zu = dict((k['id'], k.get('ziel')) for k in K), [], set()
    for i in _stufe_folge(berechtigt, K):
        ein, aus = schwelle(on + [i])
        if ziel[i] in zu or i in wartet or f < (aus if all(an.get(j) for j in on + [i]) else ein):
            zu.add(ziel[i])
        else:
            on.append(i)
    return on


AKKUS_ALLE = True   # AKKUS_ALLE_V1 (V12, Zweitpruefer Paket 40): mit bezug_zaehlt mindert die Entladung JEDES Akkus am Standort den Ueberschuss (ausser dem Auto), nicht nur die
# des Hausakkus; hat ein Akku keine Entladeleistung in der Einrichtung, bleibt das Geraet aus (Klartext). Rueckweg: sed -i 's/^AKKUS_ALLE = True/AKKUS_ALLE = False/' basis/treiber_geraet.py
RESERVE_BEZUG = True   # RESERVE_BEZUG_V1 (V12, Zweitpruefer): fragt ein Geraet mit bezug_zaehlt, bleibt fuer eines mit Vorrang frei, was es zum Anlaufen braucht (seine Schwelle
# ein_w, nicht nur seine Leistung); ein Geraet ohne Leistungsmessung laeuft, wenn es an ist; wer schon warm genug ist, braucht nichts. Andere wie bisher.
# Rueckweg: sed -i 's/^RESERVE_BEZUG = True/RESERVE_BEZUG = False/' basis/treiber_geraet.py


def _reserve_bezug(g2, werte, t, w, laeuft, will, vorladen=False):
    """-> (w, laeuft, will) des Geraets mit Vorrang; wirft nie"""
    sch, ue = g2.get('schalten') or {}, ((g2.get('woraus') or {}).get('gern') or {}).get('ueberschuss') or {}
    K = [k for k in sch.get('kontakte') or [] if isinstance(k, dict)] if sch.get('art') == 'schalter' else []
    an = [k for k in K if _state(werte, k.get('entity')) == 'on']
    n = len(an) if K else 1 if ist_leistung(g2) and (_zahl(_state(werte, sch.get('entity'))) or 0.0) > 0 else 0
    ba = sch.get('art') == 'betriebsart'
    if ba:   # BETRIEBSART_V1: die Stufe steht in der einen Entity
        n = ba_stufe(sch, _state(werte, sch.get('entity')))
        n = n if isinstance(n, int) else 0

    def nenn():
        w2 = (g2.get('leistung') or {}).get('w')
        if not ba:
            return eigen_nenn_w(g2, werte, t)
        return sum(_zahl(x) or 0.0 for x in w2[:n]) if isinstance(w2, list) else (_zahl(w2) or 0.0) if n else 0.0
    ein = [_zahl(x) for x in ue.get('ein_w') or []]
    m = (g2.get('leistung') or {}).get('messung')
    if not m and not (g2.get('leistung') or {}).get('laeuft'):
        laeuft = n > 0
    if sch.get('art') == 'fernstart' and not (g2.get('leistung') or {}).get('laeuft') and not any(_zahl(_roh(werte, x)) is not None for x in (m if isinstance(m, list) else [m]) if x):
        try:   # RESERVE_FS_V1 (P1-C35): ohne lesbare Messung sagt der Status, dass es laeuft -- sein Strom steckt dann schon im Netzwert
            laeuft = fernstart_lage(g2, werte, None, 0.0)[0]
        except Exception:   # noqa: BLE001 -- ein kaputter Block haelt nie das fragende Geraet an
            laeuft = False
    if ein and ein[0] is not None:
        w = ein[0] if ist_leistung(g2) or len(ein) > 1 else max(w, ein[0])
        if laeuft and bezug_zaehlt(ue) and 0 < n < len(ein) and ein[n] is not None:   # es laeuft: frei bleibt, was seine naechste Stufe dazu braucht
            eig = eigen_w(g2, werte, t) if m and not ba else sum(_watt(werte, x) or 0.0 for x in (m if isinstance(m, list) else [m])) if m else nenn()
            w, laeuft = max(0.0, ein[n] - eig), False
    z = g2.get('ziel') or {}
    if z.get('art') == 'temperatur_halten' and z.get('fuehler'):   # warm genug ist, wer an keinem Kontakt mehr etwas braucht, der noch aus ist
        try:
            fm = _zahl((g2.get('schutz') or {}).get('frische_min'))
            soll, h = verweis(z.get('soll'), werte, t, fm), (verweis(z['hysterese_k'], werte, t, fm) if z.get('hysterese_k') is not None else 0.0)
            if soll is not None and vorladen and z.get('plus_k') is not None:
                soll += verweis(z['plus_k'], werte, t, fm) or 0.0
            offen, laden = [k.get('ziel') for k in K if k not in an], [k.get('ziel') for k in an]
            F = [gr for gr in z['fuehler'] if not offen or None in offen or gr.get('id') in offen]
            T = [(gruppe(gr, werte, t)['wert'], n > 0 and (not K or None in laden or gr.get('id') in laden)) for gr in F]
            je_soll = any(isinstance(e, dict) and e.get('soll') is not None for gr in F for e in gr.get('entities') or [])
            if soll is not None and T and all(x is not None and x >= soll + (h if l_ else -h) for x, l_ in T) and not je_soll:
                will = False
            einzeln = einzeln_schwelle(g2) if RESERVE_BEZUG and soll is not None and not je_soll else None
            if einzeln and will:   # KONTAKT_EINZELN_V1: frei bleibt, was der naechste braucht, dem es zu kalt ist
                kalt = [gr.get('id') for gr, (x, _l) in zip(F, T) if x is not None and x < soll - h]
                da = [k['id'] for k in an]
                br = [einzeln(da + [k['id']])[0] for k in K if k not in an and k.get('ziel') in kalt]
                if br:
                    w, laeuft = max(0.0, min(br) - (eigen_w(g2, werte, t) if an else 0.0)), False
        except _Fehler:
            pass
    return w, laeuft, will


RUHT_ALT_S = 300.0   # RUHT_V1: fuenf Laeufe -- ein aelterer Stand eines anderen Geraets sagt nichts mehr
RESERVE_HALT_W = 200.0   # hat es fuer das Geraet mit Vorrang gereicht, reicht es weiter bis so viel unter seiner Schwelle (sonst pendelten beide genau dort)


def _will_ueberschuss(g2, ab):   # RUHT_V1 (P1-B39): nur wer den Ueberschuss gerade nehmen soll, bekommt ihn freigehalten. 'frei' heisst an einem Geraet: der Plan will nichts (nicht angemeldet, nur nach Preis, nur empfohlen)
    if ist_empfehlung(g2):
        return False
    if nur_ueberschuss(g2):   # laeuft auch ohne Plan
        return ab.get('jetzt') != 'aus'
    wo = g2.get('woraus') or {}
    W = WILL_WOERTER if (wo.get('noetig') or {}).get('immer') or (wo.get('gern') or {}).get('wenn') else ('gern', 'vorladen', 'an')
    return ab.get('jetzt') in W or ab.get('naechste') in W


def reserve_w(g, werte, t, umfeld, teile, frei=None, merk=None):   # GERAET_V1 par. 2.4 reserve 'rang'
    """frei (nur mit bezug_zaehlt): der Ueberschuss samt der eigenen Aufnahme des Fragenden. Reicht er fuer das Geraet mit Vorrang nicht, auch wenn der
    Fragende aus ginge, bleibt fuer es nichts frei -- sonst ginge der Rest ins Netz, und keines von beiden liefe."""
    if not isinstance(umfeld, dict):
        teile['reserve'] = 'ohne Umfeld: Reserve 0'
        return 0.0
    rang = _zahl(g.get('rang'))
    summe, je = 0.0, []
    netto = RESERVE_BEZUG and bezug_zaehlt(((g.get('woraus') or {}).get('gern') or {}).get('ueberschuss'))
    G2 = umfeld.get('geraete') or []
    vor = (lambda x, r_: (r_, str(x.get('id'))) < (rang, str(g.get('id')))) if netto else (lambda x, r_: r_ < rang)   # GLEICHER_RANG_V1 (P1-B39): zwei Geraete derselben Vorlage tragen denselben Rang; dann gilt die id, sonst naehmen beide denselben Ueberschuss, zoegen Netzstrom und takteten
    if netto and frei is not None:   # wer Vorrang hat, bekommt den Rest zuerst
        G2 = sorted((x for x in G2 if isinstance(x, dict)), key=lambda x: (_zahl(x.get('rang')) or 0.0, str(x.get('id'))))
    for g2 in G2:
        r2 = _zahl(g2.get('rang'))
        if not isinstance(g2, dict) or g2.get('id') == g.get('id') or r2 is None or rang is None or not vor(g2, r2):
            continue
        ab = (umfeld.get('absicht') or {}).get(g2.get('stellweg')) or {}
        will = (ab.get('jetzt') in WILL_WOERTER or ab.get('naechste') in WILL_WOERTER) if not netto or not str(g2.get('stellweg')).startswith('ding_') else _will_ueberschuss(g2, ab)
        will = will and not (netto and g2.get('id') in (umfeld.get('ruht') or ()))   # TAGESMENGE_V1, RUHT_V1
        le = g2.get('leistung') or {}
        if le.get('laeuft'):
            laeuft = _state(werte, le['laeuft']) == 'on'
        else:
            m = le.get('messung')
            laeuft = bool(m) and eigen_w(g2, werte, t) > 10 if netto else any((_watt(werte, x) or 0) > 10 for x in (m if isinstance(m, list) else [m] if m else []))   # EIGEN_W_V1
        w = le.get('w')
        try:
            w = max(_zahl(x) or 0 for x in w) if isinstance(w, list) else (verweis(w, werte, t) or 0.0)
        except _Fehler:
            w = 0.0
        if netto:   # RESERVE_BEZUG_V1
            w, laeuft, will = _reserve_bezug(g2, werte, t, w, laeuft, will, 'vorladen' in (ab.get('jetzt'), ab.get('naechste')))
            reicht = frei is None or summe + w <= frei + (RESERVE_HALT_W if isinstance(merk, dict) and merk.get(g2.get('id')) else 0.0)
            if isinstance(merk, dict):
                merk.pop(g2.get('id'), None)
                if reicht and will and not laeuft:
                    merk[g2.get('id')] = True
            if not reicht and will and not laeuft:
                je.append({'geraet': g2.get('id'), 'will': will, 'laeuft': laeuft, 'w': w, 'reicht': False})
                continue
        elif ist_leistung(g2):   # LEISTUNG_V1: wer stufenlos folgt, braucht zum Anlaufen nur seine Schwelle
            w = _zahl(((((g2.get('woraus') or {}).get('gern') or {}).get('ueberschuss') or {}).get('ein_w') or [w])[0]) or 0.0
        if will and not laeuft:
            summe += w
        je.append({'geraet': g2.get('id'), 'will': will, 'laeuft': laeuft, 'w': w})
    teile['reserve'] = {'w': summe, 'je': je}
    return summe


def tagesmenge(g, werte, t):   # TAGESMENGE_V1 (P1-B39): ziel.budget_kwh_tag ("hoechstens 2 kWh am Tag") stand im Dialog und im Fenster, geprueft hat es niemand -> kWh oder None (keine Grenze)
    z = g.get('ziel') if isinstance(g.get('ziel'), dict) else {}
    if z.get('art') != 'ueberschuss' or z.get('speicher') is not None or z.get('budget_kwh_tag') is None:
        return None
    try:
        return verweis(z['budget_kwh_tag'], werte, t)
    except _Fehler:   # ein Regler, der gerade fehlt, haelt das Geraet nicht an
        return None


def tag_zaehlen(g, werte, t, zn):   # TAGESMENGE_V1: was das Geraet heute aufnahm (Messung, sonst Nennleistung der eingeschalteten Kontakte), je Lauf -> kWh; eine Luecke zaehlt nicht
    w = max(0.0, eigen_w(g, werte, t))
    tag, a = dt.datetime.fromtimestamp(t).strftime('%Y-%m-%d'), zn.get('g_tag') if isinstance(zn.get('g_tag'), dict) else {}
    kwh = (_zahl(a.get('kwh')) or 0.0) if a.get('tag') == tag else 0.0
    um = _zahl(a.get('um'))
    if um is not None and 0 < t - um <= WAERME_LUECKE_S:
        kwh += w * (t - um) / 3.6e6
    zn['g_tag'] = {'tag': tag, 'kwh': round(kwh, 5), 'um': t}
    return kwh


def eigen_w(g, werte, t):   # EIGEN_W_V1 (P1-B39): was das Geraet jetzt aufnimmt, in W: seine Messung (auch in kW); ohne Messung oder solange ein Sensor schweigt die Nennleistung der eingeschalteten Kontakte
    m = (g.get('leistung') or {}).get('messung')
    if not m:
        return eigen_nenn_w(g, werte, t)
    r = 0.0
    for e in m if isinstance(m, list) else [m]:
        x = _watt(werte, e)   # MESSUNG_KW_V1
        if x is None:
            return eigen_nenn_w(g, werte, t)
        r += x
    return r


def nur_ueberschuss(g):   # AUCH_OHNE_PLAN_V1 (P1-B39): "Nur mit PV-Ueberschuss, auch ohne Plan" -- der Dialog setzt gern.absicht false; gefragt ist allein die Messung
    ge = (g.get('woraus') or {}).get('gern') or {}
    return ge.get('absicht') is False and bezug_zaehlt(ge.get('ueberschuss'))


def bezug_zaehlt(ue):   # BEZUG_V1
    return bool(BEZUG and isinstance(ue, dict) and ue.get('bezug_zaehlt') is True)


def eigen_nenn_w(g, werte, t):   # EIGEN_NENN_V1 (V12): ohne Leistungsmessung gilt die Nennleistung der Kontakte, die an sind
    """Ohne sie saehe die Regel nach dem Einschalten nur noch den Rest und schaltete wieder aus (an, aus, an ...). Zieht das Geraet weniger (sein eigener
    Thermostat), wird der Ueberschuss zu gross geschaetzt -- sobald es wieder zieht, zeigt der Netzbezug es, und es geht aus."""
    w = (g.get('leistung') or {}).get('w')
    K = (g.get('schalten') or {}).get('kontakte') or []
    r = 0.0
    for i, k in enumerate(K):
        if _state(werte, (k or {}).get('entity')) != 'on':
            continue
        try:
            r += (_zahl(w[i]) or 0.0) if isinstance(w, list) and i < len(w) else 0.0 if isinstance(w, list) else (verweis(w, werte, t) or 0.0) / len(K)
        except _Fehler:
            pass
    return r


def _gemeldet(werte, eid, t, minuten):   # BEZUG_V1: wie _frisch, dazu last_reported -- HA meldet damit auch denselben Wert noch einmal
    lr = _t((_z(werte, eid) or {}).get('last_reported'))
    return _frisch(werte, eid, t, minuten) or (lr is not None and t - lr <= minuten * 60.0)


def _ueberschuss_netto(g, ue, werte, t, zn, umfeld, teile):
    """BEZUG_V1: Minutenwert v = eigene Aufnahme - Netz (Bezug +, Einspeisung -) - Entladung des Hausakkus - Reserve, nie unter 0; f = Mittel ueber
    glaetten_min. Netz unlesbar, ohne Entity oder (mit schutz.frische_min) veraltet, die Entladung zugeordnet, aber unlesbar -> None und die Glaettung
    beginnt neu: ohne Messung laeuft nichts aus Ueberschuss (fail-safe aus). teile traegt ueberschuss_jetzt = v oder den Grund. -> f oder None"""
    nw = ue.get('netz_w')
    fm = _zahl((g.get('schutz') or {}).get('frische_min'))
    R = (umfeld or {}).get('rollen') if isinstance((umfeld or {}).get('rollen'), dict) else {}
    ae = R.get('akku_entlade_w')
    netz = _zahl(_roh(werte, nw)) if nw else None
    if netz is not None and ue.get('netz_faktor') == -1:   # NETZ_ROLLE_V1
        netz = -netz
    akku = _zahl(_roh(werte, ae)) if ae else 0.0
    if akku is not None:
        akku = max(0.0, akku * (-1.0 if R.get('akku_faktor') == -1 else 1.0))
    weg = None
    for e_, f_, n_ in R.get('akku_weitere') or []:   # AKKUS_ALLE_V1
        x_ = _zahl(_roh(werte, e_))
        if x_ is None:
            weg = weg or n_
        elif akku is not None:
            akku += max(0.0, x_ * (-1.0 if f_ == -1 else 1.0))
    grund = None
    if netz is None:
        grund = 'Netzleistung unlesbar'
    elif fm and not _gemeldet(werte, nw, t, fm):
        grund = 'Netzleistung aelter als %g min' % fm
    elif akku is None:
        grund = 'Entladung des Hausakkus unlesbar'
    elif weg:
        grund = 'Entladung von %s unlesbar' % weg
    elif R.get('akku_fehlt'):
        grund = 'Entladeleistung von %s fehlt in der Einrichtung' % R['akku_fehlt']
    if grund:
        zn['g_minuten'] = []
        teile['ueberschuss_jetzt'], teile['ueberschuss_f'], teile['ueberschuss_n'] = grund, None, 0
        return None
    eig = eigen_w(g, werte, t)
    merk = dict(zn['g_reserve']) if isinstance(zn.get('g_reserve'), dict) else {}
    res = reserve_w(g, werte, t, umfeld, teile, eig - netz - akku, merk) if ue.get('reserve') == 'rang' else (_zahl(ue.get('reserve')) or 0.0)
    zn.pop('g_reserve', None)
    if merk:
        zn['g_reserve'] = merk
    gl = (_zahl(ue.get('glaetten_min')) or 1.0) * 60.0
    v = max(0.0, eig - netz - akku - res)
    L = [p for p in (zn.get('g_minuten') or []) if isinstance(p, list) and len(p) == 2 and _zahl(p[0]) is not None and t - gl < p[0] <= t]
    if L and t - L[-1][0] < 30.0:
        L[-1] = [t, v]
    else:
        L.append([t, v])
    zn['g_minuten'] = L
    f = sum(p[1] for p in L) / len(L)
    teile['ueberschuss_jetzt'], teile['ueberschuss_f'], teile['ueberschuss_n'] = round(v, 1), round(f, 1), len(L)
    return f


def _ueberschuss(g, ue, werte, t, zn, umfeld, teile):
    """Minutenwert fuehren und f = Mittel ueber glaetten_min (B6/B7). -> f oder None"""
    nw = ue.get('netz_w')
    netz = _zahl(_roh(werte, nw)) if nw else 0.0
    if netz is not None and ue.get('netz_faktor') == -1:   # NETZ_ROLLE_V1
        netz = -netz
    if bezug_zaehlt(ue):   # BEZUG_V1
        return _ueberschuss_netto(g, ue, werte, t, zn, umfeld, teile)
    m = (g.get('leistung') or {}).get('messung')
    eig = sum(_watt(werte, x) or 0.0 for x in (m if isinstance(m, list) else [m] if m else []))
    res = reserve_w(g, werte, t, umfeld, teile) if ue.get('reserve') == 'rang' else (_zahl(ue.get('reserve')) or 0.0)
    gl = (_zahl(ue.get('glaetten_min')) or 1.0) * 60.0
    L = [p for p in (zn.get('g_minuten') or []) if isinstance(p, list) and len(p) == 2 and _zahl(p[0]) is not None and t - gl < p[0] <= t]
    if netz is not None:
        v = max(0.0, max(0.0, -netz) - res + eig)
        if L and t - L[-1][0] < 30.0:
            L[-1] = [t, v]
        else:
            L.append([t, v])
        teile['ueberschuss_jetzt'] = round(v, 1)
    else:
        teile['ueberschuss_jetzt'] = 'Netz %s unlesbar' % nw
    zn['g_minuten'] = L
    f = sum(p[1] for p in L) / len(L) if L else None
    teile['ueberschuss_f'] = None if f is None else round(f, 1)
    teile['ueberschuss_n'] = len(L)
    return f


def _hhmm_lokal(jetzt):
    if isinstance(jetzt, dt.datetime):
        if jetzt.tzinfo is not None:   # ORTSZEIT_V1 (P1-B40): der Dienst rechnet in Weltzeit, Zeitfenster und Tag gelten in Ortszeit (sonst im Winter 1 h, im Sommer 2 h daneben)
            jetzt = jetzt.astimezone()
        return jetzt.strftime('%H:%M'), jetzt.strftime('%Y-%m-%d')
    d = dt.datetime.fromtimestamp(jetzt)
    return d.strftime('%H:%M'), d.strftime('%Y-%m-%d')


def normal_an(g):   # NORMAL_AN_V1: der Normalzustand eines Schalters ohne Profil ist an
    sch = (g or {}).get('schalten') if isinstance((g or {}).get('schalten'), dict) else {}
    return bool(NORMAL_AN and sch.get('art') == 'schalter' and sch.get('normal') == 'an' and not sch.get('profil'))


def wasser_block(g):   # WARMWASSER_PLAN_V1
    w = (g or {}).get('wasser')
    return w if WASSER and isinstance(w, dict) else None


def waerme_bauart(g):   # STROMHEIZUNG_V1: 'speicher' | 'raum' | 'boiler' (WARMWASSER_PLAN_V1: gesperrt wird ein Schalter, der normal an ist) | None
    w = (g or {}).get('waerme')
    if (g or {}).get('wasser') is not None and normal_an(g):
        return 'boiler'
    return w.get('bauart') if STROMHEIZUNG and isinstance(w, dict) and w.get('bauart') in ('speicher', 'raum') else None


def _boiler(g, werte, wort, az, zn, ids, t, teile):
    """WARMWASSER_PLAN_V1: der Schalter vor einem Elektroboiler -> (Kontakte an, Grund). Gesperrt wird nur mit frischer Temperatur und nur, solange das Wasser waermer ist, als es mit dem
    eigenen Regler je wuerde (basis/warmwasser.py untergrenze). Darunter heizt er bis eigen_c, ohne auf den Plan zu warten. Aendert zn."""
    from basis import warmwasser as ww
    w = wasser_block(g)
    if w is None:
        return ids, 'bleibt an'
    T, e = ww.temperatur(werte, w.get('fuehler'), t), _zahl(w.get('eigen_c'))
    if wort != 'aus':
        zn['g_boiler_heizt'] = False
        if wort == 'vorladen' and T is not None and e is not None and T < e:   # angefangen heisst bis eigen_c fertig heizen: so rechnet es auch der Plan (sonst an und aus im Viertelstundentakt)
            zn['g_boiler_heizt'] = True
        return ids, 'laedt nach Plan' if wort == 'vorladen' else 'bleibt an'
    teile['temperatur'] = T
    if T is None or e is None:
        zn['g_boiler_heizt'] = False
        return ids, 'Fuehler liefert keine Temperatur -- bleibt an'
    weg = (az.get('zusatz') or {}).get('urlaub') is True
    unten, oben = (ww.WEG_C, ww.WEG_C + 5.0) if weg else (ww.untergrenze(e, _zahl(w.get('eigen_k')) or ww.EIGEN_K), e)
    if T <= unten or zn.get('g_boiler_heizt') and T < oben:
        zn['g_boiler_heizt'] = True
        return ids, 'Wasser %.1f Grad -- heizt bis %g Grad' % (T, oben)
    zn['g_boiler_heizt'] = False
    return [], 'Plan: aus%s' % (' (%s)' % az.get('grund') if az.get('grund') else '')


RUHE_AUSFALL = True   # RUHE_AUSFALL_V1 (Paket 60): faellt die App aus, stellt Home Assistant eine solche Waermepumpe auf ihre erste Stufe (Laden) statt auf "off". Rueckweg: sed -i 's/^RUHE_AUSFALL = True/RUHE_AUSFALL = False/' basis/treiber_geraet.py
RUHE_AUSFALL_S = 540.0   # RUHE_AUSFALL_V1: Home Assistant greift fruehestens nach 600 s ein (Integration GERAET_ALT_SCHUTZ_S); eine Minute Takt weniger
RUHE_SONNE_K = 3.0   # RUHE_AUS_V1: so weit unter der Wunschtemperatur nimmt sie Ueberschuss; mit ihrem eigenen Abstand kaeme ihr das Warmhalten immer zuvor


def gs_ruhe_aus(g):
    if not g.get('_betriebsart'):
        return False
    from basis import geraet_satz as gs
    return gs.ruhe_aus(g, g.get('_betriebsart'))


def _ruhe_aus(g, werte, az, zn, ids, t, P, an):
    """RUHE_AUS_V1: eine Warmwasser-Waermepumpe, die in ihrer gewohnten Betriebsart gar nicht heizt (\u201eoff\u201c). Niemand ausser der App haelt dann das Wasser warm: unter der Grenze heizt die erste Stufe,
    auch wenn Plan und Sonne nichts hergeben; ohne Temperatur bleibt sie an, dort regelt das Geraet selbst (steht sie aus, erst nach RUHE_AUSFALL_S). -> (Kontakte an, Grund) | None (warm genug: weiter wie jedes Geraet). Aendert zn."""
    from basis import geraet_satz as gs
    if not (RUHE_AUS and gs_ruhe_aus(g)):
        return None
    z = g.get('ziel') or {}; w = wasser_block(g); gr = (z.get('fuehler') or [None])[0]
    T = gruppe(gr, werte, t, RAUM_ALTER_H, True)['wert'] if gr else None
    unten, oben = gs.ruhe_grenzen(w, P.get('fuehler.0.0.soll', P.get('ziel.soll')), P.get('ziel.hysterese_k'))
    zu = (az.get('zusatz') or {}) if isinstance(az, dict) else {}
    if zu.get('urlaub') is True:
        from basis import warmwasser as ww
        unten, oben = ww.WEG_C, ww.WEG_C + 5.0
    if T is None or unten is None:
        zn['g_ruhe_heizt'] = False
        zn['g_ruhe_ohne'] = _zahl(zn.get('g_ruhe_ohne')) or t
        if not any(an.values()) and t - zn['g_ruhe_ohne'] < RUHE_AUSFALL_S:   # RUHE_AUSFALL_V1: ein Fuehler, der ab und zu eine Minute fehlt, startet sie nicht
            return [], 'Fuehler liefert keine Temperatur -- wartet'
        return ids[:1], 'Fuehler liefert keine Temperatur -- bleibt an'
    zn['g_ruhe_ohne'] = None
    if T <= unten or zn.get('g_ruhe_heizt') and T < oben:
        zn['g_ruhe_heizt'] = True
        return ids[:1], 'Wasser %.1f Grad -- heizt bis %g Grad' % (T, oben)
    zn['g_ruhe_heizt'] = False
    return None


def nachladbar(g):   # NACHLADEN_V1: nur, was gefahrlos laenger laufen darf (Luefter, Umwaelzpumpe, Pool, Entfeuchter)
    """Alles andere bleibt aussen vor: an Heizung, Heizstab, Boiler, Waermepumpe, Ladeschalter und einem unbekannten eigenen Schalter ist ein Abschalttimer
    ein Schutz, und ein taegliches Aus um dieselbe Zeit saehe dort aus wie die eigene Abschaltung (Zweitpruefer 25.12.)."""
    z = (g or {}).get('ziel') or {}
    return waerme_bauart(g) is None and z.get('speicher') is None and (z.get('art') == 'waerme_verschieben' or (z.get('art') == 'ueberschuss' and g.get('vorlage') == 'pool_entfeuchter'))


def normal_kontakt(g):   # NORMAL_AN_V1: der Normalwert eines Kontakts ('off' wie bisher, 'on' bei normal an)
    return 'on' if normal_an(g) else 'off'


def nicht_normal_kontakt(g):   # NORMAL_AN_V1: unser Nicht-Normal-Wert ('on' wie bisher, 'off' bei normal an)
    return 'off' if normal_an(g) else 'on'


def _weicht_ab(g, E):   # NORMAL_AN_V1: weicht das Soll vom Normalzustand ab? (bisher: stufe > 0)
    if not normal_an(g):
        return E['stufe'] > 0
    return any(v == 'off' for v in (E.get('soll') or {}).values())


def _normal_ergebnis(g, grund, zn, teile, fehler=False):
    sch = g.get('schalten') or {}
    if sch.get('art') == 'zahl':
        b = _zahl((zn.get('g_zahl') or {}).get('basis'))
        return {'stufe': 0, 'soll': {'wert': b}, 'grund': grund, 'teile': teile, 'zustand': zn, 'art': 'zahl', 'fehler': fehler}
    if normal_an(g):   # NORMAL_AN_V1: der Normalzustand ist an
        K_ = sch.get('kontakte') or []
        return {'stufe': len(K_), 'soll': dict((k['id'], 'on') for k in K_), 'grund': grund, 'teile': teile, 'zustand': zn, 'art': 'schalter', 'fehler': fehler}
    return {'stufe': 0, 'soll': dict((k['id'], 'off') for k in sch.get('kontakte') or []), 'grund': grund, 'teile': teile, 'zustand': zn,
            'art': sch.get('art') or 'schalter', 'fehler': fehler}


def entscheide(geraet, werte, absicht_zeile, zustand, jetzt, umfeld=None):   # GERAET_V1: die EINE Stelle der Regel
    teile = {}
    zn = _kopie(zustand if isinstance(zustand, dict) else {})
    try:
        t = _epoch(jetzt)
        if umfeld is None and isinstance(absicht_zeile, dict):
            umfeld = absicht_zeile.get('umfeld')
        art = (geraet.get('schalten') or {}).get('art')
        if art == 'zahl':
            return _entscheide_zahl(geraet, werte, absicht_zeile, zn, t, jetzt, teile)
        if EINMAL and ist_einmal(geraet):   # EINMAL_V1: Haushaltsgeraet mit modus start_planen
            return _entscheide_einmal(geraet, werte, absicht_zeile, zn, t, jetzt, umfeld, teile)
        if ist_empfehlung(geraet):   # EMPFEHLUNG_PLAN_V1
            return _entscheide_empfehlung(geraet, absicht_zeile, zn, teile)
        if art in ('schalter', 'empfehlung'):
            return _entscheide_schalter(geraet, werte, absicht_zeile, zn, t, jetzt, umfeld, teile)
        raise _Fehler('schalten.art %r unbekannt' % (art,))
    except _Fehler as e:
        return _normal_ergebnis(geraet, 'FEHLER: %s' % e, zn, teile, True)
    except Exception as e:
        return _normal_ergebnis(geraet, 'FEHLER: Regel: %s' % rahmen.fehler_text(e, 120), zn, teile, True)


def _entscheide_schalter(g, werte, az, zn, t, jetzt, umfeld, teile):
    sch = g['schalten']
    K = sch.get('kontakte') or []
    ids = [k['id'] for k in K]
    an = dict((k['id'], _state(werte, k['entity']) == 'on') for k in K)
    n_an = sum(1 for v in an.values() if v)
    z = g.get('ziel') or {}
    wo = g.get('woraus') or {}
    sz = g.get('schutz') or {}
    fm = _zahl(sz.get('frische_min'))
    ue = (wo.get('gern') or {}).get('ueberschuss')
    f = _ueberschuss(g, ue, werte, t, zn, umfeld, teile) if isinstance(ue, dict) else None   # B7: der Minutenwert laeuft immer mit
    P = _verweise(g, werte, t)
    teile['an'] = an
    mx_tag = tagesmenge(g, werte, t)   # TAGESMENGE_V1: gezaehlt wird jede Minute, auch wenn jemand von Hand einschaltet
    heute = tag_zaehlen(g, werte, t, zn) if mx_tag is not None else None

    qtext = []   # QUELLEN_V1: Hinweise der Quellen Akku/Netz (nur mit den Feldern des GERAET_V2; sonst leer und der Grund wie V4)
    ruhe = [None]

    def ende(on_ids, grund):
        if ruhe[0] is not None and not on_ids:   # RUHE_AUS_V1
            on_ids, grund = ruhe[0]
        soll = dict((k, 'on' if k in on_ids else 'off') for k in ids)
        legio = isinstance(az, dict) and az.get('wort') == 'vorladen' and wasser_block(g) is not None and (az.get('zusatz') or {}).get('ziel_c') is not None
        P_ = dict(P, **{'schutz.starts_tag': None, 'schutz.min_lauf_min': max(10.0, P.get('schutz.min_lauf_min') or 0.0), 'schutz.pause_min': max(10.0, P.get('schutz.pause_min') or 0.0)}) if ruhe[0] is not None or legio else P   # kaltes Wasser und der Lauf gegen Legionellen warten nicht auf morgen, nur weil sie heute schon oft anging
        return _schutz_takt(g, soll, an, zn, t, jetzt, P_, grund + ''.join(qtext), teile)
    nan = normal_an(g)   # NORMAL_AN_V1: Normalzustand an -- die Wege 'Normalzustand' und 'aus von Hand' stellen an
    if PROBE and isinstance(az, dict) and az.get('wort') == 'probe':   # PROBE_V1 (par. 3.2): Freigabe, Sperren (trotz_sperre), dann die Stufe
        return _probe_schalter(g, az.get('zusatz') or {}, ids, an, sz, werte, zn, t, jetzt, fm, P, teile)
    # freigabe (aus von Hand) und sperren
    if sz.get('freigabe'):
        w_, _u, tx = bedingung(sz['freigabe'], werte, t, fm)
        if not w_:
            teile['steht'] = 'Freigabe'   # RUHT_V1
            return ende(ids if nan else [], 'aus von Hand: %s' % tx)
    for s in sz.get('sperren') or []:
        w_, _u, tx = bedingung(s, werte, t, fm)
        if w_:
            teile['steht'] = 'Sperre'   # RUHT_V1
            return ende([], 'gesperrt: %s' % tx)
    # Absicht
    wort = az.get('wort') if isinstance(az, dict) else None
    ruhe[0] = _ruhe_aus(g, werte, az, zn, ids, t, P, an)   # RUHE_AUS_V1
    if wort in (None, 'normal'):
        if (wo.get('noetig') or {}).get('ohne_plan'):
            wort = 'frei'
            teile['absicht'] = 'keine frische Absicht -- wie frei (noetig.ohne_plan)'
        elif nur_ueberschuss(g):   # AUCH_OHNE_PLAN_V1
            wort = 'gern'
        else:
            return ende(ids if nan else [], 'keine frische Absicht -- Normalzustand')
    if waerme_bauart(g) == 'boiler':   # WARMWASSER_PLAN_V1
        return ende(*_boiler(g, werte, wort, az, zn, ids, t, teile))
    if wort == 'aus':
        return ende([], 'Plan: aus%s' % (' (%s)' % az.get('grund') if az.get('grund') else ''))
    wa_ = wasser_block(g); laedt = wort == 'vorladen' and wa_ is not None and not nur_ueberschuss(g)   # WARMWASSER_PLAN_V1: der Plan hat Sonne, Preis und Vorrat gerechnet -- er fragt nicht noch einmal nach dem Ueberschuss dieser Minute
    heiss = _zahl(((az or {}).get('zusatz') or {}).get('ziel_c')) if laedt else None   # Lauf gegen Legionellen
    plan_traegt = laedt and (wa_.get('netz') is True or heiss is not None or not isinstance(ue, dict))   # OHNE_NETZ_V1: ohne erlaubten Netzstrom traegt nur, was gerade wirklich uebrig ist; allein der Lauf gegen Legionellen darf an der Frist ans Netz
    tief = None
    if wort == 'absenken' and waerme_bauart(g) == 'raum' and z.get('art') == 'temperatur_halten':   # URLAUB_ALLE_V1: hoechstens so warm; ohne gueltigen Wert sein eigenes Soll, nie aus (Frost)
        wort, tief = 'frei', absenken_wert(az.get('zusatz'))
    if wort not in ('frei', 'gern', 'vorladen'):
        raise _Fehler('Wort %s passt nicht zu einem Schalter' % wort)
    vorladen = wort == 'vorladen'
    gern_abs = wort in ('gern', 'vorladen') and bool((wo.get('gern') or {}).get('absicht')) or nur_ueberschuss(g)   # AUCH_OHNE_PLAN_V1
    wenn = []
    for b in (wo.get('gern') or {}).get('wenn') or []:
        w_, _u, tx = bedingung(b, werte, t, fm)
        if w_:
            wenn.append(tx)
    gern_frei = gern_abs or bool(wenn)
    teile['gern'] = {'absicht': gern_abs, 'wenn': wenn}
    immer = bool((wo.get('noetig') or {}).get('immer'))
    q_gern = q_noetig = None
    if QUELLEN and hat_quellen(g):   # QUELLEN_V1: Akku/Netz als weitere Freigabe der Stufe (nur mit den Feldern)
        q_gern = quellen(g, 'gern', werte, t, umfeld, qtext)
        q_noetig = quellen(g, 'noetig', werte, t, umfeld, qtext)
        teile['quellen'] = {'gern': q_gern, 'noetig': q_noetig}
        gern_frei = gern_frei or bool(q_gern)
        immer = immer or bool(q_noetig)
    art = z.get('art')
    berechtigt, quelle = list(ids), None
    if art == 'waerme_verschieben':
        q, zz = gruppe(z.get('quelle') or {}, werte, t), gruppe(z.get('ziel') or {}, werte, t)
        teile['quelle'], teile['ziel'] = q['wert'], zz['wert']
        if q['wert'] is None:
            return ende([], q['grund'])
        if zz['wert'] is None:
            return ende([], zz['grund'])
        gef = q['wert'] - zz['wert']
        teile['gefaelle'] = round(gef, 3)
        if not gef >= P['ziel.gefaelle_min_k']:
            return ende([], 'Gefaelle %.1f K unter %.1f K' % (gef, P['ziel.gefaelle_min_k']))
        hn, hg = P.get('ziel.hoechstens.noetig'), P.get('ziel.hoechstens.gern')
        gg = (z.get('hoechstens') or {}).get('gern_gueltig')
        noetig = hn is not None and zz['wert'] < hn and (immer or gern_frei)
        gern_gilt = hg is not None and (not gg or gg[0] <= hg <= gg[1])
        gern = gern_gilt and gern_frei and zz['wert'] < hg
        if noetig:
            quelle = 'noetig' if immer or not nur_ueberschuss(g) else 'gern'   # NIE_NETZ_V1: "nie aus dem Netz" gilt auch unter der noetigen Grenze, solange "Wenn noetig, auch ohne Plan laufen" aus ist
        elif gern:
            quelle = 'gern'
        else:
            un_ = [P[k_] for k_ in ('_unlesbar.hoechstens.noetig', '_unlesbar.hoechstens.gern') if k_ in P]   # STUFE_EINZELN_V1
            return ende([], 'kein Bedarf: Ziel %.1f (noetig unter %s, gern unter %s%s)%s' % (zz['wert'], hn, hg, '' if gern_gilt else ' ungueltig',
                                                                                     (' -- ' + '; '.join(un_)) if un_ else ''))
    elif art == 'temperatur_halten':
        h = P.get('ziel.hysterese_k') or 0.0
        plus = (P.get('ziel.plus_k') or 0.0) if vorladen else 0.0
        F = dict((gr.get('id'), (i, gr)) for i, gr in enumerate(z.get('fuehler') or []))
        berechtigt, tk = [], {}
        for k in K:
            if k.get('ziel') not in F:
                raise _Fehler('Kontakt %s: Fuehler-Gruppe %r fehlt' % (k['id'], k.get('ziel')))
            i, gr = F[k['ziel']]
            r = gruppe(gr, werte, t, RAUM_ALTER_H if waerme_bauart(g) == 'raum' or wa_ is not None else None, wa_ is not None)   # WARMWASSER_PLAN_V1: ein Fuehler, der stehen bleibt, liesse sie sonst ohne Ende hoeher heizen
            if r['wert'] is None:
                tk[k['id']] = r['grund']
                continue
            j = (gr.get('entities') or []).index(r['eintrag']) if r['eintrag'] in (gr.get('entities') or []) else -1
            soll = P.get('fuehler.%d.%d.soll' % (i, j), P.get('ziel.soll'))
            if soll is None:
                raise _Fehler('Kontakt %s: kein Soll' % k['id'])
            soll = soll if tief is None else min(soll, tief)
            soll = soll if heiss is None else max(soll, heiss)
            grenze = soll + plus + ((0.0 if an[k['id']] else -min(h, 0.5)) if laedt else h if an[k['id']] else -min(h, RUHE_SONNE_K) if RUHE_AUS and gs_ruhe_aus(g) else -h)   # WARMWASSER_PLAN_V1: der Plan rechnet genau bis zur Wunschtemperatur, nicht darueber hinaus
            tk[k['id']] = {'t': r['wert'], 'soll': soll + plus, 'grenze': grenze, 'fuehler': r['entity']}
            if r['wert'] < grenze:
                berechtigt.append(k['id'])
        teile['temperatur'] = tk
        if not berechtigt:
            if tk and all(isinstance(x, str) for x in tk.values()):   # STROMHEIZUNG_V1, FUEHLER_LEBT_V1 (jedes Geraet): ohne Temperatur nie heizen, und es sagen
                teile['steht'] = 'Fuehler'   # RUHT_V1, FUEHLER_TOT_V1: es kann nicht laufen und haelt den anderen nichts frei
                return ende([], 'Raumfuehler liefert keine Temperatur -- heizt nicht' if wa_ is None else 'Fuehler liefert keine Temperatur -- heizt nicht hoeher')
            return ende([], 'warm genug oder ohne Temperatur-Bezug')
        if immer:
            quelle = 'noetig'
        elif gern_frei:
            quelle = 'gern'
        else:
            return ende([], 'keine Freigabe der Stufe gern')
    elif art == 'absicht' and waerme_bauart(g) == 'speicher':   # STROMHEIZUNG_V1: aus kam oben; sonst laedt er, gern nennt nur den Grund
        return ende(ids, 'Speicherheizung laedt nach Plan' if wort in ('gern', 'vorladen') else 'Speicherheizung bleibt an')
    elif art in ('ueberschuss', None) or (FRIST and art == 'frist') or art == 'absicht' and wasser_block(g) is not None:   # FRIST_V1 (Verteiler V147): die Aufgabe mit Frist folgt dem Wort des Plans (gern an, aus aus)
        if immer:
            quelle = 'noetig'
        elif gern_frei:
            quelle = 'gern'
        else:
            return ende([], 'keine Freigabe der Stufe gern')
    else:
        raise _Fehler('ziel.art %s gibt es in Bau 1 nicht' % art)
    stufe_max, traegt = len(ids), None
    if quelle == 'gern' and plan_traegt:   # WARMWASSER_PLAN_V1: der Heizstab (zweite Stufe) nur fuer den Lauf gegen Legionellen
        stufe_max = len(ids) if heiss is not None else 1
        teile['ueberschuss_stufe'] = 'Plan'
    elif quelle == 'gern' and isinstance(ue, dict) and q_gern:   # QUELLEN_V1: Akku/Netz tragen die Stufe auch ohne PV-Ueberschuss
        teile['ueberschuss_stufe'] = 'Quelle %s' % ', '.join(q_gern)
    elif quelle == 'gern' and isinstance(ue, dict):
        einzeln = einzeln_schwelle(g) if f is not None else None
        if einzeln:   # KONTAKT_EINZELN_V1
            traegt = einzeln_wahl(berechtigt, K, an, f, einzeln, [k for k in ids if not an[k] and _takt_wartet(zn, k, t, P, _hhmm_lokal(jetzt)[1])])
        k_ = len(traegt) if einzeln else ue_stufe(f, ue, n_an)
        teile['ueberschuss_stufe'] = k_
        stufe_max = min(stufe_max, 1 if laedt else k_, k_)   # WARMWASSER_PLAN_V1: auch hier der Heizstab nicht
        if stufe_max == 0:
            if f is None and bezug_zaehlt(ue):   # BEZUG_V1: der Grund steht im Klartext
                return ende([], 'aus: %s' % teile.get('ueberschuss_jetzt'))
            return ende([], 'wartet auf Sonne (Ueberschuss %s W)' % (None if f is None else round(f)))
    if quelle == 'gern' and mx_tag is not None and heute >= mx_tag:   # TAGESMENGE_V1
        return ende([], 'Tagesbudget erschoepft (%.1f/%.1f kWh)' % (heute, mx_tag))
    bud = wo.get('budget')
    if isinstance(bud, dict):
        heute = P.get('budget.heute_kwh')
        mx = P.get('budget.max_kwh_vorladen') if vorladen else P.get('budget.max_kwh')
        teile['budget'] = {'heute': heute, 'max': mx}
        if heute is not None and mx is not None and heute >= mx:
            return ende([], 'Tagesbudget erschoepft (%.1f/%.1f kWh)' % (heute, mx))
    folge = STUFE_FOLGE and stufe_max < len(ids)
    on = (_stufe_folge(berechtigt, K) if folge else berechtigt)[:stufe_max]
    if traegt is not None:   # KONTAKT_EINZELN_V1: solange der Mindestlauf einen anderen haelt, geht keiner dazu an
        on = [i for i in traegt if an[i] or not any(an[j] and j not in traegt and _mindestlauf_bis(zn, j, t, P) is not None for j in ids)]
    elif folge:   # haelt der Mindestlauf am selben Fuehler noch eine andere Stufe, geht keine dazu an: beide zusammen zoegen mehr, als da ist
        ziel = dict((k['id'], k.get('ziel')) for k in K)
        haelt = [ziel[i] for i in ids if an[i] and i not in on and _mindestlauf_bis(zn, i, t, P) is not None]
        on = [i for i in on if an[i] or ziel[i] not in haelt]
    if waerme_bauart(g) and art == 'temperatur_halten' and on:   # STROMHEIZUNG_V1
        return ende(on, 'heizt%s auf %.1f Grad%s' % (' vor' if vorladen else '', max(tk[k]['soll'] for k in on), ' (Urlaub)' if tief is not None else ''))
    if laedt and on:
        return ende(on, 'laedt nach Plan' if heiss is None else 'heizt gegen Legionellen bis %g Grad' % heiss)
    return ende(on, 'laeuft (%s, Stufe %d)' % (quelle, len(on) or 1))   # leer: es laeuft nur noch die gehaltene


def _probe_schalter(g, pz, ids, an, sz, werte, zn, t, jetzt, fm, P, teile):   # PROBE_V1 (par. 3.2), die Probe in der einen Stelle der Regel
    """nach der Freigabe (falsch -> abgelehnt, Stufe 0 wie die Regel), Sperren (wahr -> abgelehnt, Stufe 0; mit trotz_sperre uebersprungen, der
    Grund nennt sie), dann die ersten stufe Kontakte; Ziel, Woraus, Ueberschuss, Budget und Zeitfenster entfallen, _schutz_takt (Mindestlauf,
    Pause, Starts) gilt -- nimmt er Kontakte, ist die Probe abgelehnt (Grund des Takt-Schutzes). teile['probe'] = {phase, grund}."""
    st_ = pz.get('stufe')
    k_ = len(ids) if not isinstance(st_, int) or isinstance(st_, bool) else max(1, min(len(ids), st_))
    aus_ = dict((x, 'off') for x in ids)
    if sz.get('freigabe'):
        fw, _fu, ftx = bedingung(sz['freigabe'], werte, t, fm)
        if not fw:
            teile['probe'] = {'phase': 'abgelehnt', 'grund': 'Freigabe aus: %s' % ftx}
            return _probe_abgelehnt(_schutz_takt(g, aus_, an, zn, t, jetzt, P, 'aus von Hand: %s' % ftx, teile))
    gesperrt = []
    for sp_ in sz.get('sperren') or []:
        sw_, _su, stx = bedingung(sp_, werte, t, fm)
        if sw_:
            gesperrt.append(stx)
    trotz = pz.get('trotz_sperre') is True
    if gesperrt and not trotz:
        teile['probe'] = {'phase': 'abgelehnt', 'grund': 'gesperrt: %s' % '; '.join(gesperrt)}
        return _probe_abgelehnt(_schutz_takt(g, aus_, an, zn, t, jetzt, P, 'gesperrt: %s' % gesperrt[0], teile))
    grund = 'Probe: Stufe %d%s' % (k_, (' trotz Sperre (%s)' % '; '.join(gesperrt)) if gesperrt else '')
    E = _schutz_takt(g, dict((x, 'on' if i < k_ else 'off') for i, x in enumerate(ids)), an, zn, t, jetzt, P, grund, teile, ohne_fenster=True)
    if sum(1 for x in ids[:k_] if E['soll'].get(x) == 'on') < k_:
        w_ = _probe_pause_ende(ids[:k_], E['soll'], zn, P, t) if PROBE_PAUSE else None
        if w_ is not None:   # PROBE_PAUSE_V1: nur die Mindestpause haelt auf, sie endet hoechstens PROBE_WARTE_MAX_S voraus -- die Probe wartet
            gw_ = 'Probe wartet -- Pause bis %s' % dt.datetime.fromtimestamp(w_).strftime('%H:%M')
            teile['probe'] = {'phase': 'wartet', 'grund': gw_, 'warte_bis': w_}
            if KLARTEXT_PROBE:
                E['grund'] = gw_
        else:
            teile['probe'] = {'phase': 'abgelehnt', 'grund': '; '.join(teile.get('takt_schutz') or ['Takt-Schutz'])}
            if KLARTEXT_PROBE:   # KLARTEXT_PROBE_V1: nicht mehr 'Probe: Stufe 1; ...' bei abgelehnter Probe
                E['grund'] = 'Probe abgelehnt -- %s' % teile['probe']['grund']
    else:
        teile['probe'] = {'phase': 'laeuft', 'grund': grund}
    return E



def _probe_abgelehnt(E):   # KLARTEXT_PROBE_V1: der Grund einer abgelehnten Probe nennt die Ablehnung (Freigabe, Sperre)
    if KLARTEXT_PROBE and isinstance(E, dict) and not str(E.get('grund') or '').startswith('Probe '):
        E['grund'] = 'Probe abgelehnt -- %s' % E.get('grund')
    return E


def _probe_pause_ende(ids, soll, zn, P, t):   # PROBE_PAUSE_V1 (rein)
    """-> Zeitpunkt (epoch), an dem die Mindestpause aller Kontakte der Stufe endet, die _schutz_takt nicht einschaltet -- nur wenn jeder dieser
    Kontakte in seiner Mindestpause steht (aus_seit + pause > t) und das Ende hoechstens PROBE_WARTE_MAX_S voraus liegt; sonst None (dann bleibt
    die Probe abgelehnt wie V5). Die Starts-Grenze prueft diese Funktion nicht: greifen Pause und Starts-Grenze zugleich, wartet die Probe bis
    zum Pausenende und wird dann mit dem Grund der Starts-Grenze abgelehnt (harmlos; Zweitpruefer Paket 16 KANN 7)."""
    pa = (P.get('schutz.pause_min') or 0.0) * 60.0
    if pa <= 0.0:
        return None
    ende = None
    for k in ids:
        if soll.get(k) == 'on':
            continue
        kz = (zn.get('g_kontakte') or {}).get(k) or {}
        a = _zahl(kz.get('aus_seit'))
        if a is None or not t < a + pa:
            return None   # nicht die Pause (Starts je Tag oder etwas anderes) -- abgelehnt
        ende = max(ende or 0.0, a + pa)
    if ende is None or ende - t > PROBE_WARTE_MAX_S:
        return None
    return ende


def probe_warte_frist(P, z, t):   # PROBE_PAUSE_V1 (rein): die Frist eines wartenden Auftrags verschiebt sich um die Wartezeit
    """P = Auftrag aus probe_eintrag (aktiv, seit_t, bis_t), z = Zustand des Geraets. Traegt der Merker g_probe_warte denselben Auftrag (seit, bis),
    gilt bis_t = max(bis, Pausenende + Dauer) -- hoechstens Pausenende + PROBE_MAX_S, nie mehr als PROBE_WARTE_MAX_S + Dauer nach seit; aktiv
    neu. P traegt dann bis_wirksam (ISO). Aendert P an Ort und Stelle, wirft nie."""
    try:
        M = z.get('g_probe_warte') if isinstance(z, dict) else None
        if not (PROBE_PAUSE and isinstance(P, dict) and isinstance(M, dict)) or M.get('seit') != P.get('seit') or M.get('bis') != P.get('bis'):
            return P
        w_ = _zahl(M.get('auf'))
        s_, b_ = P.get('seit_t'), P.get('bis_t')
        if w_ is None or s_ is None or b_ is None:
            return P
        neu = min(max(b_, w_ + (b_ - s_)), s_ + PROBE_WARTE_MAX_S + (b_ - s_))
        if neu > b_:
            P['bis_t'] = neu
            P['aktiv'] = s_ <= t < neu
            P['bis_wirksam'] = rahmen.iso(dt.datetime.fromtimestamp(neu, dt.timezone.utc).astimezone())
    except Exception:
        pass
    return P

# ---------------- QUELLEN_V1 (GERAET_V2): Akku und Netz als weitere Freigabe ----------------
_PREIS_KEYS = ('ct', 'preis', 'preis_ct', 'total', 'wert', 'value', 'p')   # wie der Planer (vt_02 PREIS_KEYS)


def hat_quellen(g):   # QUELLEN_V1: traegt woraus.gern/noetig ein Feld akku_bis_pct oder netz_bis_ct (nicht null)?
    wo = (g or {}).get('woraus') if isinstance((g or {}).get('woraus'), dict) else {}
    return any(isinstance(wo.get(s), dict) and (wo[s].get('akku_bis_pct') is not None or wo[s].get('netz_bis_ct') is not None) for s in ('gern', 'noetig'))


def _preis_eintrag(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float, str)):
        return _zahl(v)
    if isinstance(v, dict):
        for k in _PREIS_KEYS:
            if k in v and not isinstance(v[k], bool) and _zahl(v[k]) is not None:
                return _zahl(v[k])
        n = [_zahl(w) for w in v.values() if isinstance(w, (int, float)) and not isinstance(w, bool)]
        return n[0] if len(n) == 1 else None
    return None


def viertelpreis(werte, eid, t):   # QUELLEN_V1: der Preis (ct/kWh) des laufenden Viertels aus den Attributen der Rolle preis.tibber; None = unlesbar
    """heute_viertel gilt fuer den Tag von viertel_abruf, morgen_viertel fuer den Tag danach (wie der Planer, DST_PREIS_V1: echte Zeit ab lokaler
    Mitternacht -- 92/96/100 Viertel); jeder andere Fall unlesbar."""
    z = _z(werte, eid)
    if z is None:
        return None
    a = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
    ab = _t(a.get('viertel_abruf')) if isinstance(a.get('viertel_abruf'), str) else None
    if ab is None:
        return None
    tag_ab = dt.datetime.fromtimestamp(ab).date()
    heute = dt.datetime.fromtimestamp(t)
    m0 = dt.datetime(heute.year, heute.month, heute.day).timestamp()   # lokale Mitternacht (Zone der Uhr wie _hhmm_lokal)
    i = int((t - m0) // 900)
    if heute.date() == tag_ab:
        L = a.get('heute_viertel')
    elif (heute.date() - tag_ab).days == 1:
        L = a.get('morgen_viertel')
    else:
        return None
    if not isinstance(L, list) or not 0 <= i < len(L):
        return None
    return _preis_eintrag(L[i])


def quellen(g, stufe, werte, t, umfeld, hin):   # QUELLEN_V1: -> ['Akku', 'Netz'] (die Quellen, die die Stufe jetzt tragen); hin bekommt die Gruende
    wo = ((g.get('woraus') or {}).get(stufe)) if isinstance((g.get('woraus') or {}).get(stufe), dict) else {}
    R = (umfeld or {}).get('rollen') if isinstance((umfeld or {}).get('rollen'), dict) else {}
    out = []
    ap, nc = wo.get('akku_bis_pct'), wo.get('netz_bis_ct')
    if ap is not None:
        try:
            w_ = verweis(ap, werte, t, wo='akku_bis_pct')
        except _Fehler:
            w_ = None
        soc = _zahl(_roh(werte, R.get('soc'))) if R.get('soc') else None
        ug = _zahl(_roh(werte, R.get('untergrenze'))) if R.get('untergrenze') else None
        if w_ is None:
            hin.append('; Akku als Quelle aus: Grenze unlesbar')
        elif soc is None:
            hin.append('; Akku als Quelle aus: Ladestand unlesbar')
        elif ug is None:
            hin.append('; Akku als Quelle aus: Untergrenze des Hauses unlesbar')
        elif soc >= max(w_, ug):
            out.append('Akku')
            hin.append('; Quelle Akku: %g %% ab %g %%' % (soc, max(w_, ug)))
        else:
            hin.append('; Akku unter %g %%' % max(w_, ug))
    if nc is not None:
        try:
            w_ = verweis(nc, werte, t, wo='netz_bis_ct')
        except _Fehler:
            w_ = None
        pr = viertelpreis(werte, R.get('preis'), t) if R.get('preis') else None
        if R.get('optimierung') == 'netz':
            hin.append('; Netz als Quelle aus: Ziel wenig Netzstrom')
        elif w_ is None:
            hin.append('; Netz als Quelle aus: Grenze unlesbar')
        elif pr is None:
            hin.append('; Netz als Quelle aus: Strompreis unlesbar')
        elif pr <= w_:
            out.append('Netz')
            hin.append('; Quelle Netz: %g ct bis %g ct' % (pr, w_))
        else:
            hin.append('; Strompreis %g ct ueber %g ct' % (pr, w_))
    return out


def ist_empfehlung(g):   # EMPFEHLUNG_PLAN_V1
    """Haushaltsgeraet 'Nur empfehlen': der Plan nennt die beste Startzeit, der Treiber stellt nie und braucht keine Kontakte."""
    return ((g or {}).get('schalten') or {}).get('art') == 'empfehlung' and ((g or {}).get('ziel') or {}).get('art') == 'einmal'


def _entscheide_empfehlung(g, az, zn, teile):   # EMPFEHLUNG_PLAN_V1
    zu = az.get('zusatz') if isinstance(az, dict) and isinstance(az.get('zusatz'), dict) else {}
    st, en = _t(zu.get('start')), _t(zu.get('ende'))
    if st is None or en is None or not st < en:
        return {'stufe': 0, 'soll': {}, 'grund': 'Empfehlung: noch keine Startzeit im Plan', 'teile': teile, 'zustand': zn, 'art': 'empfehlung', 'fehler': False}
    teile['empfehlung'] = {'start': _iso_lokal(st), 'ende': _iso_lokal(en)}
    return {'stufe': 0, 'soll': {}, 'grund': az['grund'] if str(az.get('grund')).startswith('Empfehlung: ') else 'Empfehlung: beste Startzeit %s' % _iso_lokal(st)[11:16], 'teile': teile, 'zustand': zn, 'art': 'empfehlung', 'fehler': False}


# ---------------- EINMAL_V1: Haushaltsgeraet mit modus start_planen ----------------
def ist_einmal(g):   # EINMAL_V1; FERNSTART_V1: auch modus fernstart an schalten.art fernstart
    z = (g or {}).get('ziel') if isinstance((g or {}).get('ziel'), dict) else {}
    a = ((g or {}).get('schalten') or {}).get('art')
    if FERNSTART and z.get('art') == 'einmal' and z.get('modus') == 'fernstart' and a == 'fernstart':
        return True
    return z.get('art') == 'einmal' and z.get('modus') == 'start_planen' and a == 'schalter'


def ist_fernstart(g):   # FERNSTART_V1
    return bool(FERNSTART and ((g or {}).get('schalten') or {}).get('art') == 'fernstart' and ist_einmal(g))


def fernstart_lage(g, werte, w, fw, smart=False, ruht=False):   # FERNSTART_V1 (rein): -> (aktiv, bereit, text) aus Status (wenn da und lesbar), sonst Knopf + Leistung
    sch = g.get('schalten') or {}
    K = sch.get('kontakte') or []
    knopf = K[0].get('entity') if K and isinstance(K[0], dict) else None
    kst = _state(werte, knopf) if knopf else None
    knopf_da = kst is not None and str(kst).lower() != 'unavailable'   # FS_KNOPF_NEU_V1: ein noch nie gedrueckter Knopf steht in HA auf 'unknown' und ist da
    S = sch.get('status') if isinstance(sch.get('status'), dict) else {}
    st = _state(werte, S.get('entity')) if S.get('entity') else None
    mess_aktiv = w is not None and w > fw and not ruht   # ruht (SMARTSTART_V1): es wartet lesbar und bekam noch keinen Befehl -> eine Leistungsspitze ist kein Lauf
    if st is not None and str(st).lower() not in TOT:
        L = [str(x) for x in (S.get('laeuft') or FS_LAEUFT)]
        B = [str(x) for x in (S.get('bereit') or FS_BEREIT)] + ([FS_SMART] if smart else [])
        # FS_PROGRAMM_V1: mit lesbarem Status zaehlt nur er (ein waches Geraet zieht auch Strom). FS_KNOPF_NEU_V1: ohne 'laeuft' im Status zaehlt die Messung erst ab FS_WACH_W
        aktiv = str(st) in L or (mess_aktiv and not fs_programm(g) and w > FS_WACH_W)
        if fs_programm(g) and S.get('nur_wenn'):   # FS_PROGRAMM_V1: gestartet wird ueber die Aktion; ob das Geraet es erlaubt, sagt nur_wenn (Fernstart an, Tuer zu)
            knopf_da = True
        return aktiv, (str(st) in B and knopf_da and not aktiv), 'Status %s' % st
    # ZP_FS_V1: ohne lesbaren Status nie bereit -- ein Knopf, der nach Programmende verfuegbar bleibt, wuerde sonst neu starten (Zweitpruefer 20.12.)
    return mess_aktiv, False, ('Status %s' % ('fehlt' if not S.get('entity') else 'nicht lesbar'))


def fs_knopf_zu(g, werte, aktiv, bereit):   # KNOPF_ZU_V1 (23.12.2026, erster echter Lauf): der Status sagt startbereit, nur der Start-Knopf des Herstellers ist gesperrt. Nur ein Hinweis im Grund, nie ein Start
    if aktiv or bereit or fs_programm(g):
        return False
    S = (g.get('schalten') or {}).get('status')
    S = S if isinstance(S, dict) else {}
    K = (g.get('schalten') or {}).get('kontakte') or []
    st = _state(werte, S.get('entity')) if S.get('entity') else None
    kst = _state(werte, K[0].get('entity')) if K and isinstance(K[0], dict) and K[0].get('entity') else None
    return bool(st is not None and str(st) in [str(x) for x in (S.get('bereit') or FS_BEREIT)] and str(kst).lower() == 'unavailable')


def fs_aktion(g):   # START_WEGE_V1: der Block schalten.aktion {dienst, geraet} oder None
    a = (g.get('schalten') or {}).get('aktion')
    return a if isinstance(a, dict) and a.get('dienst') else None


def fs_test_start(ablage, feld='um'):   # TEST_START_V1: wann der Schalt-Test zuletzt den Start gesendet hat (kein_lauf: bis wann er danach vergeblich zusah; lief: seit wann er es laufen sah) -> Zeit oder None
    d = rahmen.json_lesen(os.path.join(ablage, FS_TEST_START))[0]
    return _zahl(d.get(feld)) if isinstance(d, dict) else None


def fs_eben_gesendet(ablage, zustand, t):   # TEST_START_V1: ging in den letzten FS_ANLAUF_S ein Startbefehl oder ein Wecken hinaus (Treiber oder Test)? -> bis wann, sonst None
    z = zustand if isinstance(zustand, dict) else {}
    F = z.get('g_fernstart') if isinstance(z.get('g_fernstart'), dict) else {}
    L = [_zahl(x) for x in list(F.get('druecke') or []) + list(F.get('geweckt') or []) + [(z.get('g_start') or {}).get('um') if not (z.get('g_start') or {}).get('lief') else None, fs_test_start(ablage)]]
    L = [x for x in L if x is not None and 0 <= t - x < FS_ANLAUF_S]
    return max(L) + FS_ANLAUF_S if L else None


def fs_echt_marke(g):   # FS_ECHT_V1: woran ein gelungener Start haengt -- ein anderer Knopf, Dienst oder Sensor ist ein anderes Geraet
    sch = g.get('schalten') or {}
    P = sch.get('programm') if isinstance(sch.get('programm'), dict) else {}
    S = sch.get('status') if isinstance(sch.get('status'), dict) else {}
    return json.dumps([[k.get('entity') for k in sch.get('kontakte') or [] if isinstance(k, dict)], sch.get('aktion'), P.get('entity'), P.get('aktion'), S.get('entity')], sort_keys=True)


def fs_lief_echt(g, zustand):   # FS_ECHT_V1: hat die App dieses Geraet schon einmal selbst gestartet, und es lief? Schalt-Test und Motor fragen dasselbe
    m = zustand.get('g_echt') if isinstance(zustand, dict) else None
    return isinstance(m, dict) and _zahl(m.get('um')) is not None and m.get('marke') == fs_echt_marke(g)


def fs_programm(g):   # FS_PROGRAMM_V1: der Block schalten.programm oder None
    P = (g.get('schalten') or {}).get('programm')
    return P if FS_PROGRAMM and isinstance(P, dict) and P.get('entity') else None


def fs_befehl(g, nummer=None):   # ECHT_TEST_V1: der eine Start-Befehl -- Treiber und Schalt-Test senden genau denselben. -> (domain, dienst, daten, fehler)
    K = (g.get('schalten') or {}).get('kontakte') or []
    eid = K[0].get('entity') if K and isinstance(K[0], dict) else None
    dom = str(eid).split('.', 1)[0]
    dn = FS_DIENSTE.get(dom)
    A, P = fs_aktion(g), fs_programm(g)
    if A:   # START_WEGE_V1: der Dienst des Herstellers statt eines Knopfs
        dom, dn = (str(A['dienst']).split('.', 1) + [''])[:2]
        dn = dn if (dom, dn) in FS_STARTAKTIONEN else None
    if not dn:
        return dom, None, None, 'Start-Knopf %s: Domain %s kennt keinen Druck' % (eid, dom)
    daten = {FS_STARTAKTIONEN[(dom, dn)]: A['geraet']} if A else {'entity_id': eid}
    if dn == 'select_option':
        o = K[0].get('option')
        if not isinstance(o, str) or not o:
            return dom, dn, None, 'Auswahl %s ohne option -- startet nichts' % eid
        daten['option'] = o
    if P:   # FS_PROGRAMM_V1: die Aktion des Herstellers setzt das Programm und startet
        if not isinstance(nummer, int) or isinstance(nummer, bool):
            return dom, dn, None, 'kein Programm gemerkt -- startet nichts'
        dom, dn = P['aktion']['dienst'].split('.', 1)
        zf, pf = FS_AKTIONEN[(dom, dn)]
        daten = {zf: P['aktion']['geraet'], pf: nummer}
    return dom, dn, daten, None


def fs_smart(g, werte, E):   # SMARTSTART_V1 (rein): wartet das Geraet auf das Signal von aussen? -> {'start': bis dahin startet es selbst, 'ende': dann waere es fertig} (epoch oder None), sonst None
    # E = die Entities aus motor/meldet.json. SmartGrid aus: eine eigene Startvorwahl, die App laesst sie. Geraete, die die App mit einem Programm startet, bleiben auf ihrem Weg.
    S = (g.get('schalten') or {}).get('status')
    E = E if isinstance(E, dict) else {}
    if not SMARTSTART or not MELDET or not isinstance(S, dict) or fs_programm(g) or str(_state(werte, S.get('entity'))) != FS_SMART or FS_SMART in [str(x) for x in S.get('laeuft') or []] \
            or not E.get('smartgrid') or str(_state(werte, E['smartgrid'])).lower() != 'on':
        return None
    a, e = [_t(_state(werte, E[k])) if E.get(k) else None for k in ('start', 'ende')]
    r = meldet_werte(E, werte).get('restzeit')
    return {'start': a if a is not None or e is None or r is None else e - r * 60.0, 'ende': e if e is not None or a is None or r is None else a + r * 60.0}


def _fs_tuer(werte, b):   # ist diese Bedingung die Tuer?
    return ((_z(werte, b.get('entity')) or {}).get('attributes') or {}).get('device_class') == 'door' or b.get('text') == FS_TUER_TEXT


def fs_nebenbei(g, werte, smart=False):   # FS_PROGRAMM_V1: schalten.status.nur_wenn [{entity, zustand, text?}] (Tuer zu, Fernstart an) -> Hinweis, was fehlt, oder None
    for b in ((g.get('schalten') or {}).get('status') or {}).get('nur_wenn') or [] if FS_PROGRAMM else []:
        if smart and not _fs_tuer(werte, b):   # SMARTSTART_V1: mit SmartStart ist MobileStart aus, gestartet wird trotzdem
            continue
        if str(_state(werte, b.get('entity'))).lower() != str(b.get('zustand')).lower():
            return b.get('text') or '%s ist nicht %s' % (b.get('entity'), b.get('zustand'))
    return None


def fs_ruhe(g, werte, smart_da=False):   # NACH_LAUF_V2: das Geraet steht lesbar NICHT mehr zum Fernstart bereit -> die naechste Bereitschaft ist wieder eine Wahl des Menschen
    # aus -> ja. Sonst entscheidet die Freigabe am Geraet (Fernstart aus); eine Tuer allein nie: zum Ausraeumen geht sie auch auf. Unlesbar ist nie Ruhe.
    S = (g.get('schalten') or {}).get('status') or {}
    st = _state(werte, S.get('entity'))
    if st is None or str(st).lower() in TOT:
        return False
    if str(st) in FS_AUS or str(st) in [str(x) for x in S.get('schlaf') or []]:
        return True
    if smart_da and str(st) == FS_SMART:   # SMARTSTART_V1: es wartet auf seinen Start. Hiesse das Ruhe, kaeme nach einem Befehl ohne Lauf gleich der naechste
        return False
    F = [b for b in S.get('nur_wenn') or [] if not _fs_tuer(werte, b)]
    if F:
        W = [(str(_state(werte, b.get('entity'))).lower(), str(b.get('zustand')).lower()) for b in F]
        return any(x not in TOT and x not in ('none', 'temporary_locked', z) for x, z in W)
    return str(st) not in [str(x) for x in (S.get('bereit') or FS_BEREIT)] + [str(x) for x in (S.get('laeuft') or FS_LAEUFT)]


def fs_schlaeft(g, werte):   # FS_PROGRAMM_V1: das Geraet hat sich ausgeschaltet und laesst sich wecken
    sch = g.get('schalten') or {}
    S = sch.get('status') if isinstance(sch.get('status'), dict) else {}
    st = _state(werte, S.get('entity')) if S.get('entity') else None
    return bool(FS_PROGRAMM and (sch.get('wecken') or {}).get('entity') and st is not None and str(st) in [str(x) for x in (S.get('schlaf') or FS_SCHLAF)])


def fs_dauer_lernen(g, werte, zn, t, aktiv, sst):   # LAUF_DAUER_V1: wie lange jedes Programm wirklich laeuft -- jeder Lauf, den der Treiber von Anfang bis Ende sah, auch von Hand gestartet
    # Merker g_dauern {programm: [min der letzten FS_DAUERN Laeufe]}, g_lauf {ab, um, prog} waehrend des Laufs, g_ruht = zuletzt lesbar ohne Lauf gesehen.
    P = fs_programm(g)
    if not P or sst in ('None', '') or sst.lower() in TOT:   # unlesbar sagt nichts
        return
    L = zn.get('g_lauf') if isinstance(zn.get('g_lauf'), dict) else None
    if aktiv:
        r_ = _zahl(zn.get('g_ruht'))
        if L is None:
            L = {'ab': t, 'um': t, 'ganz': r_ is not None and 0 <= t - r_ <= FS_DAUER_LUECKE_S}
        elif t - (_zahl(L.get('um')) or 0.0) > 3 * FS_DAUER_LUECKE_S:   # vielleicht schon der naechste Lauf
            L = dict(L, ganz=False)
        v = _state(werte, P['entity'])
        v = L.get('prog') if v is None or str(v).lower() in TOT or str(v).lower() in FS_KEIN_PROGRAMM else str(v)
        if sst in FS_PAUSE:
            L = dict(L, pause=(_zahl(L.get('pause')) or 0.0) + t - (_zahl(L.get('um')) or t))
            L['ganz'] = L.get('ganz') and L['pause'] <= 3 * FS_DAUER_LUECKE_S   # lange angehalten: das ist nicht die Laufzeit des Programms
        zn['g_lauf'] = dict(L, um=t, prog=v)
        return
    S_ = (g.get('schalten') or {}).get('status') or {}
    zn['g_ruht'] = t if sst in FS_ENDE + FS_AUS + FS_WACH or sst in [str(x) for x in list(S_.get('bereit') or FS_BEREIT) + list(S_.get('schlaf') or FS_SCHLAF)] else None   # unterbrochen, Fehler: was danach laeuft, ist nur der Rest
    if L is None:
        return
    zn['g_lauf'] = None
    m = round((t - (_zahl(L.get('ab')) or t)) / 60.0, 1)
    if not L.get('ganz') or t - (_zahl(L.get('um')) or 0.0) > FS_DAUER_LUECKE_S or not isinstance(L.get('prog'), str) or not FS_DAUER_MIN[0] <= m <= FS_DAUER_MIN[1]:
        return
    D = dict(zn['g_dauern']) if isinstance(zn.get('g_dauern'), dict) else {}
    alt = [_zahl(x) for x in D.pop(L['prog'], None) or [] if _zahl(x) is not None] if isinstance(D.get(L['prog']), list) else []
    z_ = (g.get('ziel') or {}).get('dauer_min', EINMAL_DAUER_MIN)
    soll_ = max(alt) if alt else _zahl(z_.get('vorgabe') if isinstance(z_, dict) else z_) or EINMAL_DAUER_MIN
    if zn['g_ruht'] is None or m < soll_ * (FS_DAUER_ANTEIL if sst in FS_ENDE else 1.0):   # vielleicht abgebrochen: ohne gemeldetes Ende zaehlt nur, was mindestens so lang war wie erwartet
        return
    D[L['prog']] = (alt + [m])[-FS_DAUERN:]
    zn['g_dauern'] = dict(list(D.items())[-FS_DAUER_PROGRAMME:])


def fs_dauer(g, zn, prog):   # LAUF_DAUER_V1: die laengste der letzten gemessenen Laufzeiten dieses Programms (min) oder None -- lieber etwas zu frueh fertig als zu spaet
    D = zn.get('g_dauern') if isinstance(zn.get('g_dauern'), dict) else {}
    L = [_zahl(x) for x in D.get(prog) or [] if _zahl(x) is not None] if prog and isinstance(D.get(prog), list) else []
    return max(L) if L and fs_programm(g) else None


def meldet_lesen(name):   # GERAET_MELDET_V1: {feld: Entity} dieses Stellwegs aus motor/meldet.json, sonst {}. Wirft nie.
    try:
        j, g = rahmen._sperre_json(os.path.join(rahmen.motor_ordner(), MELDET_DATEI)) if MELDET else (None, 'aus')
        e = j['stellwege'].get(name) if not g and j.get('fassung') == MELDET_FASSUNG else None
        return {k: v for k, v in (e or {}).items() if k in MELDET_FELDER and isinstance(v, str) and re.match(r'^%s\.[a-z0-9_]{1,200}\Z' % ('binary_sensor' if k == 'smartgrid' else 'sensor'), v)}
    except Exception:   # noqa: BLE001 -- dann wie ohne
        return {}


def meldet_werte(E, werte):   # GERAET_MELDET_V1 (rein): was es gerade meldet -> {programm, restzeit (min), temperatur, schleudern, trocken, prognose}; Unlesbares fehlt
    r = {}
    for k, e in (E or {}).items():
        if k in ('smartgrid', 'start', 'ende'):   # SMARTSTART_V1: gehoert nicht zu dem, was gewaehlt ist (fs_smart)
            continue
        v = _state(werte, e)
        if v is None or str(v).lower() in TOT or str(v).lower() in FS_KEIN_PROGRAMM + ('unknown',):
            continue
        if k in ('programm', 'trocken'):
            r[k] = str(v)[:60]
            continue
        x = _zahl(v)
        if x is None:
            continue
        if k == 'restzeit':
            u = str(((_z(werte, e) or {}).get('attributes') or {}).get('unit_of_measurement') or '')
            f = {'min': 1.0, 'h': 60.0, 's': 1 / 60.0}.get(u)   # ohne bekannte Einheit: nicht geraten
            if f is None or not FS_DAUER_MIN[0] <= x * f <= FS_DAUER_MIN[1]:
                continue
            x = x * f
        r[k] = round(x, 1)
    return r


def meldet_merken(zn, W, t, bereit, geweckt):   # GERAET_MELDET_V1: vor dem Start gemeldet und nicht von uns geweckt (danach zeigt es sein Standardprogramm) -> gemerkt, es schaltet sich vor dem Start vielleicht aus
    if bereit and not geweckt and W:
        alt = meldet_gilt(zn, W.get('programm'), t) if W.get('programm') else {}
        zn['g_meldet'] = {'um': t, 'was': dict(alt, **W)}   # ein Wert fehlt gerade: der vorige zum selben Programm bleibt


def meldet_gilt(zn, prog, t):   # GERAET_MELDET_V1 -> was vor dem Start gemeldet wurde, wenn es zum gemerkten Programm gehoert; sonst {}
    m = zn.get('g_meldet') if isinstance(zn.get('g_meldet'), dict) else {}
    was = m.get('was') if isinstance(m.get('was'), dict) else {}
    return was if 0 <= t - (_zahl(m.get('um')) or 0.0) <= MELDET_ALT_S and (prog is None or was.get('programm') == prog) else {}


def lauf_merken(zn, t, aktiv, zu_ende, w, was=None, lesbar=True, bis=None):   # LAUF_MERKEN_V1: jeder Lauf mit dem, was das Geraet vorher meldete, seiner Dauer und seinem Verbrauch (Zwischenstecker)
    # Merker g_messung {ab, um, w, kwh, ganz, was} waehrend des Laufs, g_laeufe [{um, min, kwh, was}]. was: gemeldete Felder bzw. {laenge} am Stecker. zu_ende False: abgebrochen
    # oder unklar -> zaehlt nur, wenn er mindestens so lange lief wie gemeldet. Die Luecke am Anfang deckt der Merker g_ohne_lauf (zuletzt ohne Lauf gesehen).
    if not lesbar:
        return
    M = zn.get('g_messung') if isinstance(zn.get('g_messung'), dict) else None
    if aktiv:
        if M is None:
            r_ = _zahl(zn.get('g_ohne_lauf'))
            M = {'ab': t, 'um': t, 'w': w, 'kwh': 0.0, 'ganz': r_ is not None and 0 <= t - r_ <= LAUF_LUECKE_S, 'was': dict(was or {})}
        else:
            dt_ = t - (_zahl(M.get('um')) or t)
            v = _zahl(M.get('w'))
            M = dict(M, um=t, w=w, kwh=None if v is None or w is None or _zahl(M.get('kwh')) is None else M['kwh'] + max(0.0, (v + w) / 2.0) * max(0.0, dt_) / 3.6e6,
                     ganz=bool(M.get('ganz')) and 0 <= dt_ <= LAUF_LUECKE_S)
        zn['g_messung'] = M
        return
    zn['g_ohne_lauf'] = t
    if M is None:
        return
    zn['g_messung'] = None
    um_ = _zahl(M.get('um')) or 0.0
    m = round(((t if bis is None else min(um_, bis)) - (_zahl(M.get('ab')) or um_)) / 60.0, 1)   # bis: am Stecker endet der Lauf, wo die Leistung zuletzt fiel
    soll = _zahl((M.get('was') or {}).get('restzeit'))
    if not M.get('ganz') or t - um_ > LAUF_LUECKE_S or not FS_DAUER_MIN[0] <= m <= FS_DAUER_MIN[1] or not (zu_ende and (soll is None or m >= FS_DAUER_ANTEIL * soll) or soll is not None and m >= soll):
        return
    k = _zahl(M.get('kwh'))
    zn['g_laeufe'] = ([x for x in zn.get('g_laeufe') or [] if isinstance(x, dict)] + [{'um': round(_zahl(M['ab'])), 'min': m, 'kwh': round(k, 3) if k is not None and LAUF_KWH[0] <= k <= LAUF_KWH[1] else None,
                                                                                    'was': M.get('was') or {}}])[-LAUF_MERK:]


def _lauf_abstand(a, b):   # LAUF_MERKEN_V1 (rein): wie verschieden zwei Laeufe desselben Programms eingestellt sind; 0 = gleich
    d = 0.0
    for k, x in (('temperatur', 20.0), ('schleudern', 600.0), ('restzeit', 60.0)):
        u, v = _zahl(a.get(k)), _zahl(b.get(k))
        d += abs(u - v) / x if u is not None and v is not None else (0.5 if (u is None) != (v is None) else 0.0)
    return d + (0.0 if a.get('trocken') == b.get('trocken') else 1.0)


def lauf_erwartet(zn, was):   # GERAET_MELDET_V1, LAUF_MERKEN_V1 (rein) -> (min oder None, kwh oder None) fuer das, was jetzt gewaehlt ist
    # Dauer: was das Geraet meldet, dazu so viel, wie dieses Programm zuletzt ueberzog. Verbrauch: gleich eingestellte Laeufe, sonst der aehnlichste desselben Programms, sonst die Prognose
    # des Geraets (nur ein Anteil) an den eigenen Laeufen geeicht. Sonst None: dann gilt der typische Lauf wie bisher.
    L = [x for x in zn.get('g_laeufe') or [] if isinstance(x, dict) and isinstance(x.get('was'), dict)]
    P = [x for x in L if x['was'].get('programm') == was.get('programm')]
    rest = _zahl(was.get('restzeit'))
    if rest is not None:
        mehr = [_zahl(x.get('min')) - _zahl(x['was']['restzeit']) for x in P if _zahl(x.get('min')) is not None and _zahl(x['was'].get('restzeit')) is not None][-FS_DAUERN:]
        rest = round(rest + min(max([0.0] + mehr), LAUF_MEHR * rest), 1)
    K = [(_lauf_abstand(was, x['was']), -i, _zahl(x.get('kwh'))) for i, x in enumerate(P) if _zahl(x.get('kwh')) is not None]
    gleich = [k for d, _i, k in sorted(K, key=lambda y: y[1]) if d < 0.15][:FS_DAUERN]
    if gleich:
        return rest, round(statistics.median(gleich), 3)
    if K:
        return rest, min(K)[2]
    q = [_zahl(x.get('kwh')) / _zahl(x['was'].get('prognose')) for x in L if _zahl(x.get('kwh')) is not None and (_zahl(x['was'].get('prognose')) or 0) > 0]
    p = _zahl(was.get('prognose')) or 0
    return rest, round(min(LAUF_KWH[1], statistics.median(q) * p), 3) if len(q) >= 2 and p > 0 else None


def laenge_erwartet(zn):   # LAENGE_V1 (rein): {kurz|normal|lang: [min, kwh]} aus den Laeufen, die der Mensch so genannt hat (der laengste bzw. der mittlere der letzten)
    r = {}
    for a in LAENGEN:
        L = [x for x in zn.get('g_laeufe') or [] if isinstance(x, dict) and (x.get('was') or {}).get('laenge') == a and _zahl(x.get('min')) is not None][-FS_DAUERN:]
        k = [_zahl(x.get('kwh')) for x in L if _zahl(x.get('kwh')) is not None]
        if L:
            r[a] = [max(_zahl(x['min']) for x in L), round(statistics.median(k), 3) if k else None]
    return r


def fs_merken(g, werte, zn, t, aktiv, wach, schlaeft, anm):   # FS_PROGRAMM_V1: das am Geraet gewaehlte Programm merken -> Name oder None
    # Eine Wahl ist ein anderes Programm als der Standard oder ein Wechsel, waehrend das Geraet wach ist (auch bei offener Tuer). Der Standard beim ersten
    # Hinsehen ist keine Wahl: so wacht das Geraet immer auf. Nur wer sich selbst anmeldet und nichts gewaehlt hat, meint den gezeigten Standard.
    # Merker g_programm: wert, um, gesehen (in dieser Wachzeit), wahl (in dieser Wachzeit gewaehlt), std {seit, um} (Standard gezeigt), geweckt (von uns:
    # 'warte' -> 'an', bis es wieder schlaeft), geweckt_um, nach (Zeit des letzten Laufs, bis es schlaeft), anm/ohne (Anmeldung / seit wann weg), t (letzter Lauf des Treibers).
    P = fs_programm(g)
    if not P:
        return None
    G = zn['g_programm'] = dict(zn.get('g_programm') or {})
    luecke = t - (_zahl(G.get('t')) or t)
    G['t'] = t
    if aktiv:   # laeuft oder zeigt das Ende eines Laufs
        zn['g_programm'] = {'nach': t, 't': t}
        return G.get('wert')
    if G.get('nach') is not None and t - _zahl(G['nach']) >= FS_NACH_S:
        G.pop('nach')
    if G.get('geweckt') == 'warte' and t - (_zahl(G.get('geweckt_um')) or t) >= FS_ANLAUF_S:   # liess sich nicht wecken: ein spaeteres Aufwachen ist nicht unseres
        G.pop('geweckt')
    if anm is not None:
        if G.get('anm') != anm.get('seit'):
            G.pop('frei', None)
        if G.get('anm') != anm.get('seit') and luecke >= FS_MERKER_S:
            G.pop('wert', None)
        G['anm'] = anm.get('seit')
        G.pop('ohne', None)
    elif G.get('anm') is not None and G.get('frei'):   # die Anmeldung ist fertig, nicht abgemeldet: eine Wahl seit dem Ende gilt
        for k in ('anm', 'frei', 'ohne'):
            G.pop(k, None)
    elif G.get('anm') is not None:   # abgemeldet: nie von selbst wieder anmelden; die Wahl gilt noch kurz (ein Aussetzer der Anmeldung verliert sie nicht)
        G.pop('wahl', None)
        G.setdefault('ohne', t)
        if t - G['ohne'] >= FS_MERKER_OHNE_S:
            for k in ('wert', 'um', 'anm', 'ohne'):
                G.pop(k, None)
    elif G.get('wert') is not None and t - (_zahl(G.get('um')) or t) >= FS_MERKER_S:   # nie angemeldet: die Wahl von gestern gilt nicht mehr
        G.pop('wert', None)
    v = None
    if wach:
        if G.get('geweckt'):
            G['geweckt'] = 'an'
        v = _state(werte, P['entity'])
        v = None if v is None or str(v).lower() in TOT or str(v).lower() in FS_KEIN_PROGRAMM else str(v)
    elif schlaeft:   # was danach zuerst zu sehen ist, ist keine Wahl
        for k in ('gesehen', 'wahl', 'nach', 'blind') + (('geweckt',) if G.get('geweckt') == 'an' else ()):
            G.pop(k, None)
    else:   # unlesbar: vielleicht nur ein Aussetzer (dann steht danach dasselbe da), vielleicht hat es geschlafen
        G['blind'] = True
    if v is not None:
        normal = v == P.get('standard')
        if G.pop('blind', None) and v != G.get('gesehen'):
            G.pop('gesehen', None)
            G.pop('wahl', None)
        if 'gesehen' in G:
            wahl = v != G['gesehen'] and not (normal and G.get('geweckt') and not G.get('wahl'))
        else:
            wahl = not normal and not G.get('geweckt') and not G.get('nach')
        if normal and not G.get('geweckt') and not G.get('nach'):
            s_ = G['std'] if G.get('gesehen') == v and isinstance(G.get('std'), dict) else {'seit': t}
            G['std'] = dict(s_, um=t)
        elif not normal:
            G.pop('std', None)
        if wahl:
            G.update(wert=v, um=t, wahl=True, wahl_neu=t)
            if not normal:
                G['wahl_um'] = t   # eine Wahl, die nur ein Mensch trifft (der Standard kommt auch von allein)
            G.pop('nach', None)
            if anm is None:
                G.pop('anm', None)
                G.pop('ohne', None)
        G['gesehen'] = v
    s_ = G.get('std') if isinstance(G.get('std'), dict) else None
    if anm is not None and G.get('wert') is None and s_ and s_['um'] - s_['seit'] >= FS_STANDARD_S and t - s_['um'] < FS_MERKER_S:
        G.update(wert=P.get('standard'), um=t)   # selbst angemeldet und nichts anderes gewaehlt: der ruhig gezeigte Standard ist gemeint
    return G.get('wert')


def fs_nummer(g, wert):   # FS_PROGRAMM_V1: Name -> Nummer der Aktion oder None (nur Programme aus der Liste; Pflege-Programme stehen nicht darin)
    n = ((fs_programm(g) or {}).get('nummern') or {}).get(wert) if wert is not None and wert not in FS_NIE else None   # START_NIE_V1
    return n if isinstance(n, int) and not isinstance(n, bool) else None


def _hhmm_text(s, wo):   # EINMAL_V1: 'HH:MM' oder 'HH:MM:SS' (input_datetime nur Zeit) -> (h, m)
    try:
        p = str(s).strip().split(':')
        h, m = int(p[0]), int(p[1])
        if 0 <= h < 24 and 0 <= m < 60 and len(p) in (2, 3):
            return h, m
    except (ValueError, IndexError):
        pass
    raise _Fehler('%s %r ist keine Uhrzeit HH:MM' % (wo, s))


def popup_schluessel(g, werte, t):   # HAUSHALT_POPUP_V1 (Zweitpruefer 21.12.): die Kennung einer Popup-Anmeldung -> (schluessel, fertig_bis_s) oder (None, None)
    # Die Kennung ist das Datum 'fertig bis' des Popups (nicht der letzte Wechsel des Schalters -- der springt bei jedem HA-Neustart). Gilt nur, solange
    # der Schalter an ist und das Datum in der Zukunft liegt (wie das Popup selbst: angemeldet nur mit fertig bis nach jetzt).
    z = g.get('ziel') or {}
    h, f = z.get('anmeldung_helfer'), z.get('fertig_bis')
    if not POPUP or not _ist_verweis(h) or not _ist_verweis(f):
        return None, None
    zh, zf = _z(werte, h['entity']), _z(werte, f['entity'])
    if not zh or str(zh.get('state')).lower() != 'on' or not zf:
        return None, None   # aus, unlesbar: keine Anmeldung (fail-safe: das Geraet laeuft wie ohne Steuerung)
    fb = _datum_zeit(zf.get('state'))
    if fb is None or fb <= t:
        return None, None   # ohne Datum oder abgelaufen: keine Anmeldung
    return 'popup:%s' % str(zf.get('state')).strip()[:16], fb


def popup_anmeldung(g, werte, t=None, zn=None):   # HAUSHALT_POPUP_V1 (rein): ziel.anmeldung_helfer an + fertig bis (Datum) in der Zukunft -> Anmeldung, sonst None
    k, fb = popup_schluessel(g, werte, dt.datetime.now().timestamp() if t is None else t)
    if k is None or (isinstance(zn, dict) and zn.get('g_popup_erledigt') == k):
        return None   # dieselbe Popup-Anmeldung ist schon gelaufen: nie ein zweites Mal
    return {'seit': k, 'fertig_bis': _iso_lokal(fb), 'von': 'popup'}


def popup_unlesbar(g, werte):   # LUECKE_V1: Schalter oder Datum des Popups gerade nicht lesbar (nicht: aus)
    z = g.get('ziel') or {}
    h, f = z.get('anmeldung_helfer'), z.get('fertig_bis')
    if not _ist_verweis(h) or not _ist_verweis(f):
        return False
    s_, d_ = (str((_z(werte, x['entity']) or {}).get('state')).lower() for x in (h, f))
    return s_ not in ('on', 'off') or (s_ == 'on' and d_ in ('none', 'unknown', 'unavailable', ''))


def _datum_zeit(v):   # HAUSHALT_POPUP_V1: 'YYYY-MM-DD HH:MM[:SS]' (input_datetime mit Datum, Ortszeit) -> epoch_s oder None
    try:
        d = dt.datetime.strptime(str(v).strip()[:16], '%Y-%m-%d %H:%M')
        return d.timestamp() if len(str(v).strip()) >= 16 else None
    except (TypeError, ValueError):
        return None


START_ZEITEN = True   # START_ZEITEN_V1 (Paket 53): ziel.start_zeiten [['07:00', '21:00'], ...] -- die App startet das Geraet nur in diesen Zeiten (Ortszeit); der Lauf darf darueber hinausgehen. Rueckweg: sed -i 's/^START_ZEITEN = True/START_ZEITEN = False/' basis/treiber_geraet.py
START_RAND_S = 900.0   # so lange vor dem Ende einer Startzeit geht der spaeteste Start hinaus (einschalten und starten brauchen ein paar Minuten)


def start_zeiten(z):   # rein: [((h, m), (h, m)), ...] oder [] (jederzeit)
    S = (z or {}).get('start_zeiten') if START_ZEITEN else None
    return [(_hhmm_text(a, 'ziel.start_zeiten'), _hhmm_text(b, 'ziel.start_zeiten')) for a, b in S] if isinstance(S, list) else []

START_GNADE_S = 300.0   # so lange darf der Strom nach dem Startbefehl noch brauchen, auch ueber das Ende der Startzeit hinweg


def start_darf(z, t):   # rein: darf die App das Geraet zur Zeit t starten?
    S, d = start_zeiten(z), dt.datetime.fromtimestamp(t)
    x = (d.hour, d.minute)
    return not S or any(a <= x < b if a < b else (x >= a or x < b) for a, b in S)


def start_spaet(z, bis, ab):   # rein: der spaeteste Start bis spaetestens 'bis' und nicht vor 'ab', der in die Startzeiten passt (epoch_s); None: keiner. Ohne Startzeiten: bis
    S = start_zeiten(z)
    if not S:
        return bis
    d, L = dt.datetime.fromtimestamp(bis), []
    for i in (-2, -1, 0):
        for a, b in S:
            x = (d + dt.timedelta(days=i)).replace(second=0, microsecond=0, fold=0)
            v = x.replace(hour=a[0], minute=a[1]).timestamp()
            e = (x + dt.timedelta(days=0 if a < b else 1)).replace(hour=b[0], minute=b[1]).timestamp()
            s = min(bis, max(e - START_RAND_S, v, ab))
            if max(v, ab) <= s < e:
                L.append(s)
    return max(L) if L else None


def regeln_von(z):   # rein: ziel.fertig_regeln; mit Startzeiten zaehlt auch eine einzelne feste Uhrzeit als Regel, damit die Frist auf den naechsten Tag ruecken kann
    R = (z or {}).get('fertig_regeln') if FRIST_REGEL else None
    if isinstance(R, list) and R:
        return R
    v = (z or {}).get('fertig_bis')
    v = v.get('vorgabe') if _ist_verweis(v) and z.get('anmeldung_helfer') else v
    return [{'ab': '00:00', 'bis': v}] if isinstance(v, str) and start_zeiten(z) else []


def frist_uhr(z, v, s0, t, frist=None):   # FRIST_REGEL_V1 (rein, gleich im Plan: vt_09 _gt_frist_uhr): das naechste Ende nach der Anmeldung s0 -> epoch_s
    # ziel.fertig_regeln [{ab, bis}]: es gilt die Regel mit dem letzten 'ab' vor der Anmeldung (vor dem ersten: die letzte vom Vortag), sonst die Uhrzeit v.
    # Ist dieses Ende schon vorbei (Geraet war nicht startbereit, Popup abgemeldet), zaehlt das naechste ab jetzt -- nie ein Start aus einer alten Frist.
    # frist (FRIST_WEITER_V1, epoch): die naechste zu schaffende Frist aus der Anmeldung; sie gilt mit Regeln, bis sie vorbei ist.
    R = regeln_von(z)
    L = sorted((_hhmm_text(r['ab'], 'ziel.fertig_regeln ab'), _hhmm_text(r['bis'], 'ziel.fertig_regeln bis')) for r in R)
    if L and frist is not None and frist > t:
        return frist
    for x in (s0, t):
        d = dt.datetime.fromtimestamp(x)
        h, m = ([b for a, b in L if a <= (d.hour, d.minute)] or [L[-1][1]])[-1] if L else _hhmm_text(v, 'ziel.fertig_bis')
        k = d.replace(hour=h, minute=m, second=0, microsecond=0, fold=0)
        if k.timestamp() <= x:
            k = k + dt.timedelta(days=1)
        if k.timestamp() > t:
            break
    return k.timestamp()


def regeln_text(g):   # REGEL_NEU_V1 (rein; auch der Motor): ziel.fertig_regeln -> '06:00-12:00,12:00-18:00', ohne Regeln '' -- mit welchen Fristen die Anmeldung rechnete
    R = ((g or {}).get('ziel') or {}).get('fertig_regeln')
    S = ((g or {}).get('ziel') or {}).get('start_zeiten') if START_ZEITEN else None   # START_ZEITEN_V1: auch sie bestimmen, welche Frist zu schaffen ist
    x = ','.join(sorted('%s-%s' % (r.get('ab'), r.get('bis')) for r in R if isinstance(r, dict))) if isinstance(R, list) else ''
    return (x + (' Start ' + ','.join('%s-%s' % tuple(p) for p in S) if isinstance(S, list) and S else ''))[:400]


FRIST_WEITER = True   # FRIST_WEITER_V1 (Paket 48). Rueckweg: sed -i 's/^FRIST_WEITER = True/FRIST_WEITER = False/' basis/treiber_geraet.py (Start sofort, Ende zu spaet wie zuvor)
FRIST_ZU_SPAET_S = 900   # so viel zu spaet ist noch rechtzeitig
FRIST_LUECKE = True   # FRIST_LUECKE_V1 (Paket 51): war die App ueber den spaetesten Start hinweg aus, nimmt der Motor die naechste Frist, statt sofort zu starten. Rueckweg: sed -i 's/^FRIST_LUECKE = True/FRIST_LUECKE = False/' basis/treiber_geraet.py
FRIST_LUECKE_S = 600.0   # FRIST_LUECKE_V1: so lange wartet der Treiber auf die neue Frist des Motors (danach startet er wie zuvor) und nach ihr auf einen Plan, der sie kennt


def frist_weiter(z, s0, dauer_min, t=None, k=None):   # k: die Frist, die jetzt gilt (ohne: das Ende der Regel ab s0).
    # FRIST_WEITER_V1 (rein; ruft der Motor beim Anmelden): ist das Ende der Regel ab s0 mit dieser Laufdauer nicht mehr zu schaffen -> (naechstes Ende, das zu schaffen ist; das alte)
    # sonst None. Nur mit Regeln je Tageszeit und mindestens zwei verschiedenen Zeiten: bei einer einzigen waere das naechste erst am Tag darauf.
    # START_ZEITEN_V1: zu schaffen heisst mit Startzeiten, dass ein erlaubter Start vor der Frist liegt; dort genuegt eine Uhrzeit, denn mit dem naechsten Tag passt es immer.
    R, S = regeln_von(z) if FRIST_WEITER else [], start_zeiten(z)
    B = {_hhmm_text(r['bis'], 'ziel.fertig_regeln bis') for r in R}
    if len(B) < (1 if S else 2) or not dauer_min or not dauer_min > 0:
        return None
    t = s0 if t is None else max(t, s0)   # REGEL_NEU_V1: die Regeln aendern sich, waehrend es schon seit s0 wartet -> gerechnet ab t
    k, da = frist_uhr(z, None, s0, t) if k is None else k, t + dauer_min * 60.0 - FRIST_ZU_SPAET_S
    geht = lambda x: da <= x and (not S or start_spaet(z, max(t, x - dauer_min * 60.0), t) is not None)   # noqa: E731
    if geht(k):
        return None
    d, L = dt.datetime.fromtimestamp(k), []
    for h, m in B:
        L += [(d.replace(hour=h, minute=m, second=0, microsecond=0, fold=0) + dt.timedelta(days=i)).timestamp() for i in (0, 1)]
    L = [x for x in L if x > k and geht(x)]
    return (min(L), k) if L else None


def fristen_wahl(z, t, dauer_min, jetzt_fb=None):   # FRIST_WAHL_V1 (rein; ruft der Motor) -> [epoch_s]: die naechsten Zeiten der Regeln je Tageszeit, die noch zu schaffen sind, ohne die, die schon gilt
    R, S = regeln_von(z), start_zeiten(z)
    if not isinstance((z or {}).get('fertig_regeln'), list) or not dauer_min or not dauer_min > 0:
        return []
    d, L = dt.datetime.fromtimestamp(t), []
    for h, m in {_hhmm_text(r['bis'], 'ziel.fertig_regeln bis') for r in R}:
        k = d.replace(hour=h, minute=m, second=0, microsecond=0, fold=0)
        L.append((k if k.timestamp() > t else k + dt.timedelta(days=1)).timestamp())
    return sorted(x for x in L if t + dauer_min * 60.0 <= x and (jetzt_fb is None or abs(x - jetzt_fb) >= 60) and (not S or start_spaet(z, x - dauer_min * 60.0, t) is not None))


def einmal_fertig_bis(g, anm, werte, t, alt=None):   # EINMAL_V1: -> epoch_s; die Anmeldung zuerst (fertig_bis iso), sonst ziel.fertig_bis 'HH:MM' nach der Anmeldung
    fb = (anm or {}).get('fertig_bis')
    if isinstance(fb, str) and _t(fb) is not None:
        return _t(fb)
    z = g.get('ziel') or {}
    v = z.get('fertig_bis')
    h_ = z.get('anmeldung_helfer')
    if POPUP and _ist_verweis(v) and v.get('vorgabe') is not None and _ist_verweis(h_) and popup_schluessel(g, werte, t)[0] is None:
        # FRIST_FELD_V1: im Popup nicht angemeldet -> sein Datum gilt nicht (es steht auf Mitternacht), sondern die feste Uhrzeit, wie im Plan. Ist der
        # Schalter oder (bei an) das Feld nur gerade unlesbar, bleibt die Frist dieser Anmeldung (alt): ein Aussetzer in HA startet nie ein Geraet.
        s_ = str((_z(werte, h_['entity']) or {}).get('state')).lower()
        f_ = str((_z(werte, v['entity']) or {}).get('state')).lower()
        if alt is not None and (s_ not in ('on', 'off') or (s_ == 'on' and f_ in ('none', 'unknown', 'unavailable', ''))):
            return alt
        v = v['vorgabe']
    elif regeln_von(z) and not (_ist_verweis(h_) and popup_schluessel(g, werte, t)[0]):
        v = None   # FRIST_REGEL_V1: die Regeln je Tageszeit, ausser im Popup steht eine Zeit fuer diesen Lauf
    else:
        try:
            v = verweis(v, werte, t, zahl=False, wo='ziel.fertig_bis')
        except Exception:   # WARTET_LUECKE_V1: gerade unlesbar -> die Frist dieser Anmeldung bleibt
            if alt is None:
                raise
            return alt
    if isinstance(v, str) and _t(v) is not None and 'T' in v:
        return _t(v)
    s0 = _t((anm or {}).get('seit')) or t
    if POPUP and _datum_zeit(v) is not None:   # HAUSHALT_POPUP_V1: Datum mit Uhrzeit -- nach der Anmeldung gilt es, davor zaehlt nur die Uhrzeit
        if _datum_zeit(v) > s0:
            return _datum_zeit(v)
        v = str(v).strip()[11:16]
    return frist_uhr(z, v, s0, t, _t((anm or {}).get('frist')) if isinstance((anm or {}).get('frist'), str) else None)


def _iso_lokal(x):
    return None if x is None else rahmen.iso(dt.datetime.fromtimestamp(x, dt.timezone.utc).astimezone())


def _entscheide_einmal(g, werte, az, zn, t, jetzt, umfeld, teile):   # EINMAL_V1 (Vertrag BAU2B_V1 par. 4): die EINE Stelle der Regel fuer start_planen
    # FERNSTART_V1 (HAUSHALT_START_V1): modus fernstart -- ein gedachter Kontakt 'start' (der Start-Knopf); 'on' = einmal druecken (FernstartTeil),
    #   'off' = nichts tun (Normalzustand: nie stop/pause). aktiv/bereit aus dem Status (fernstart_lage). Ohne Anmeldung: bereit -> phase erkannt
    #   (der Motor meldet an, MOTOR ERKANNT_V1). Wartet und nicht mehr bereit (Tuer auf, Programm weg) -> kein Druck, Grund sagt es.
    # START_ERKENNEN_V1: am Stecker mit ziel.start_erkennen -- ohne Anmeldung, nach Ruhe (<= fertig_w) zieht das Geraet ueber anlauf_w -> phase
    #   erkannt, Stecker aus (der Motor meldet an). Keine Anmeldung binnen EINMAL_PLAN_WARTE_MIN oder Abmeldung mitten im Warten -> phase frei
    #   (Normalzustand, kein neues Erkennen bis das Geraet wieder ruht). Merker g_erkennen.
    if PROBE and isinstance(az, dict) and az.get('wort') == 'probe' and not ist_fernstart(g):   # PROBE_V1: die Probe wie bei jedem Schalter
        return _entscheide_schalter(g, werte, az, zn, t, jetzt, umfeld, teile)
    fs = ist_fernstart(g)
    sch = g['schalten']
    K = sch.get('kontakte') or []
    ids = [k['id'] for k in K]
    an = dict((k['id'], _state(werte, k['entity']) == 'on') for k in K)
    z = g.get('ziel') or {}
    sz = g.get('schutz') or {}
    fm = _zahl(sz.get('frische_min'))
    P = _verweise(g, werte, t)
    anm = (umfeld or {}).get('anmeldung') if isinstance((umfeld or {}).get('anmeldung'), dict) else None
    if anm is None and POPUP:   # HAUSHALT_POPUP_V1: die Anmeldung beim Motor zuerst, sonst die im Popup
        anm = popup_anmeldung(g, werte, t, zn)
    M = zn.get('g_einmal') if isinstance(zn.get('g_einmal'), dict) else None
    popup_k = popup_schluessel(g, werte, t)[0] if POPUP else None
    if anm is None and M is not None and str(M.get('seit')).startswith('popup:') and M.get('phase') != 'fertig' and popup_unlesbar(g, werte) and t < (_zahl(M.get('fertig_bis')) or t) + (FS_MERKER_S if M.get('phase') == 'laeuft' else 0.0):
        popup_k = M['seit']   # LUECKE_V1: das Popup ist nur gerade nicht lesbar -> dieselbe Anmeldung gilt weiter, sonst zaehlte sie danach als neue
        anm = {'seit': M['seit'], 'fertig_bis': _iso_lokal(_zahl(M.get('fertig_bis'))), 'von': 'popup'}
    r_ = _zahl(zn.get('g_regel_t'))   # LUECKE_V1: App aus oder Home Assistant nicht erreichbar -> in dieser Zeit hat die Regel nichts gesehen
    if r_ is None and M is not None and M.get('phase') == 'laeuft':   # erster Lauf nach dem Update
        r_ = _zahl(M.get('start'))
    luecke_ = r_ is not None and t - r_ > LUECKE_S
    zn['g_regel_t'] = t
    m_ = (g.get('leistung') or {}).get('messung')
    ml = [x for x in (m_ if isinstance(m_, list) else [m_] if m_ else [])]
    mw = [_watt(werte, x) for x in ml]
    w = None if (not ml or any(x is None for x in mw)) else sum(mw)
    fw = verweis(z.get('fertig_w', EINMAL_FERTIG_W), werte, t, fm, wo='ziel.fertig_w')
    fmin = verweis(z.get('fertig_min', EINMAL_FERTIG_MIN), werte, t, fm, wo='ziel.fertig_min')
    bereit, fs_text, smart = False, None, None
    if fs:
        smart = fs_smart(g, werte, (umfeld or {}).get('meldet'))   # SMARTSTART_V1
        dl_ = max([x for x in (zn.get('g_fernstart') or {}).get('druecke') or [] if isinstance(x, (int, float))] or [-math.inf])
        aktiv, bereit, fs_text = fernstart_lage(g, werte, w, fw, smart is not None, smart is not None and not (M or {}).get('ueber') and not 0 <= t - dl_ <= FS_ANLAUF_S)
        smart_da = bool(SMARTSTART and ((umfeld or {}).get('meldet') or {}).get('smartgrid'))
        an = dict((k, aktiv) for k in ids)
        fehlt = None if aktiv else fs_nebenbei(g, werte, smart is not None)   # FS_PROGRAMM_V1
        knopf_geraet = not fs_programm(g)
        ruhe_ = knopf_geraet and not aktiv and fs_ruhe(g, werte, smart_da)
        if knopf_geraet and (aktiv or ruhe_):   # NACH_LAUF_V2: nach jedem gesehenen oder gesendeten Start zaehlt 'bereit' erst wieder, wenn es einmal lesbar nicht bereit war
            zn['g_nachlauf'] = True if aktiv else None
        if bereit and fehlt:
            bereit, fs_text = False, fehlt
        schlaeft = fs_schlaeft(g, werte)
        F_ = zn.get('g_fernstart') if isinstance(zn.get('g_fernstart'), dict) else {}
        geweckt = bool(anm is not None and F_.get('seit') == anm.get('seit') and F_.get('geweckt'))
        sst = str(_state(werte, (sch.get('status') or {}).get('entity')))
        wach = not aktiv and not schlaeft and (sst in FS_WACH or sst in [str(x) for x in ((sch.get('status') or {}).get('bereit') or FS_BEREIT)])
        ende_ = bool(fs_programm(g)) and sst in FS_ENDE
        ende_neu = ende_ and not (zn.get('g_programm') or {}).get('endet')
        prog = fs_merken(g, werte, zn, t, aktiv or ende_, wach, schlaeft, anm)
        fs_dauer_lernen(g, werte, zn, t, aktiv, sst)
        if ende_:
            zn['g_programm']['endet'] = True
        elif wach or schlaeft or aktiv:
            (zn.get('g_programm') or {}).pop('endet', None)
        if fs_programm(g):
            nr = fs_nummer(g, prog)
            if bereit and anm is None and not (zn.get('g_programm') or {}).get('wahl'):   # nur eingeschaltet, abgemeldet oder von uns geweckt: meldet nicht von selbst an
                bereit, fs_text = False, 'kein Programm gewaehlt (es zeigt nur sein Standardprogramm)'
            elif bereit and nr is None:
                bereit, fs_text = False, ('Programm %s startet die App nicht' % prog if prog else 'kein Programm gewaehlt')
            elif anm is not None and not aktiv and nr is not None and not fehlt and (schlaeft or (geweckt and sst in FS_WACH)):
                bereit, fs_text = True, ('schlaeft, wird zum Start geweckt' if schlaeft else 'geweckt') + ', Programm %s' % prog
            elif schlaeft and fehlt and anm is not None:
                fs_text = fehlt
        teile['fernstart'] = {'aktiv': aktiv, 'bereit': bereit, 'lage': fs_text}
        if smart:   # SMARTSTART_V1: Leser Motor (Frist der Anmeldung)
            teile['fernstart']['smart'] = dict((k, _iso_lokal(v)) for k, v in smart.items())
        if fs_programm(g):
            teile['fernstart'].update(programm=prog, nummer=fs_nummer(g, prog), schlaeft=schlaeft, dauer_min=fs_dauer(g, zn, prog))
        if MELDET:   # GERAET_MELDET_V1, LAUF_MERKEN_V1
            jetzt_ = meldet_werte((umfeld or {}).get('meldet'), werte)
            steht_ = smart is not None or sst in [str(x) for x in ((sch.get('status') or {}).get('bereit') or FS_BEREIT)]
            meldet_merken(zn, jetzt_, t, steht_ and (not fs_programm(g) or not prog or jetzt_.get('programm') == prog), bool(fs_programm(g) and (zn.get('g_programm') or {}).get('geweckt')))   # wieder eingeschaltet zeigt es sein Standardprogramm: gemerkt bleibt, was gewaehlt war
            vor_ = meldet_gilt(zn, jetzt_.get('programm'), t)
            if (umfeld or {}).get('meldet') or zn.get('g_messung'):
                lauf_merken(zn, t, aktiv, sst in FS_ENDE, w, vor_ or {k: v for k, v in jetzt_.items() if k != 'restzeit'}, sst != 'None' and sst.lower() not in TOT)
            was_ = {} if aktiv or not (bereit or fs_programm(g) and prog) else meldet_gilt(zn, prog if fs_programm(g) else jetzt_.get('programm'), t)
            if was_:
                d_, k_ = lauf_erwartet(zn, was_)
                teile['fernstart'].update(programm=was_.get('programm'), kwh=k_, **({'dauer_min': d_, 'dauer_von': 'geraet'} if d_ is not None else {}))
    erk = bool(ERKENNEN and not fs and z.get('start_erkennen') is True)

    def ende(on_ids, grund):
        soll = dict((k, 'on' if k in on_ids else 'off') for k in ids)
        if MELDET and erk:   # LAENGE_V1
            le_ = laenge_erwartet(zn)
            if le_:
                teile['laengen'] = le_
        ek_ = zn.get('g_erkennen') if isinstance(zn.get('g_erkennen'), dict) else None
        if M is None and ek_ and ek_.get('phase') == 'erkannt':   # START_ERKENNEN_V1 / FERNSTART_V1: der Motor meldet an
            teile['einmal'] = {'phase': 'erkannt', 'start': None, 'fertig_bis': None, 'erkannt': _iso_lokal(_zahl(ek_.get('seit')))}
        else:
            teile['einmal'] = None if M is None else {'phase': M.get('phase'), 'start': _iso_lokal(_zahl(M.get('start'))),
                                                      'fertig_bis': _iso_lokal(_zahl(M.get('fertig_bis')))}
            if M is not None:   # START_MELDUNG_V1: was die Nachricht aufs Handy braucht
                pg_ = bool(fs_programm(g))
                if pg_ and M.get('phase') == 'fertig':
                    zn['g_programm']['frei'] = True   # gleich ist die Anmeldung weg, ohne dass jemand abgemeldet haette
                gp_ = _t(((az or {}).get('zusatz') or {}).get('start')) if isinstance(az, dict) and az.get('wort') == 'aus' else None
                if pg_ and M.get('phase') == 'laeuft' and not M.get('ueber') and not zn.get('g_start'):   # nur geweckt oder gleich dran: noch laesst es sich aufhalten
                    teile['einmal'].update(phase='wartet', start=None)
                    gp_ = t
                if fs and dr_ and teile['einmal']['phase'] == 'wartet':   # FRIST_WAHL_V1: der Startbefehl ist hinaus, waehlen geht nicht mehr
                    teile['einmal']['gesendet'] = True
                ol_ = _zahl(M.get('ohne_lauf'))   # einmal gesagt, gilt es, bis ein Lauf gesehen ist. OHNE_LAUF_V1: seit wann ohne Lauf -- beim Fernstart ab dem Druck, solange der Status lesbar blieb; am Stecker, seit der Strom wirklich da ist
                if M.get('phase') != 'laeuft' or M.get('ueber'):
                    ol_ = None
                elif ol_ is None and not M.get('blind'):
                    if not fs:
                        ol_ = _zahl(M.get('strom_ab')) if w is not None and w <= fw else None
                    elif dr_ and not any(an.values()):
                        ol_ = dr_[-1]
                    ol_ = M['ohne_lauf'] = ol_ if ol_ is not None and t - ol_ >= OHNE_LAUF_S else None
                ub_ = _zahl(M.get('unbereit_ab')) if teile['einmal']['phase'] == 'wartet' else None
                en_, da_ = None, max(_zahl(M.get('dauer_plan')) or _zahl((anm or {}).get('dauer_min')) or 0.0, _zahl(M.get('dauer_gemessen')) or 0.0) or None   # BAND_EINMAL_V1: bis wann der geplante oder laufende Lauf dauert (fuer das Zeitband der Seite)
                if teile['einmal']['phase'] == 'wartet' and gp_ is not None:
                    en_ = (_t((az.get('zusatz') or {}).get('ende')) if gp_ != t and isinstance(az, dict) else None) or (gp_ + da_ * 60.0 if da_ else None)
                elif teile['einmal']['phase'] == 'laeuft' and da_ and _zahl(M.get('start')) is not None:
                    en_ = _zahl(M['start']) + da_ * 60.0
                teile['einmal'].update(geplant_ende=_iso_lokal(en_), programm=(teile.get('fernstart') or {}).get('programm'), geplant=_iso_lokal(gp_) if teile['einmal']['phase'] == 'wartet' else None,
                                       ohne_lauf=_iso_lokal(ol_),
                                       unbereit=_iso_lokal(ub_) if ub_ is not None and t - ub_ >= FS_UNBEREIT_S else None)
                fr_ = ((az or {}).get('zusatz') or {}).get('fristen') if isinstance(az, dict) and teile['einmal']['phase'] == 'wartet' else None
                if isinstance(fr_, list) and fr_:   # FRIST_WAHL_V1: was der Plan zu den anderen Fristen sagt [[iso, ct weniger], ...] (Leser: Motor, Nachricht)
                    teile['einmal']['fristen'] = fr_[:4]
                if teile['einmal']['phase'] in ('wartet', 'laeuft') and not M.get('ueber') and _zahl(M.get('selbst')) is not None:   # SMARTSTART_V1: die Nachricht sagt, wann es auch ohne die App startet
                    teile['einmal']['selbst'] = _iso_lokal(M['selbst'])
                if M.get('phase') == 'wartet' and _zahl(M.get('spaet')) is not None:   # FRIST_LUECKE_V1: der Motor sieht daran auch nach einem Ausfall, dass der spaeteste Start verging
                    teile['einmal'].update(seit=M.get('seit'), spaetester=_iso_lokal(M['spaet']))
        if fs:   # FERNSTART_V1: kein Takt-Schutz am Knopf (er haelt nie etwas an)
            v_ = zn.get('g_verpasst') if isinstance(zn.get('g_verpasst'), dict) else None   # VERPASST_V1: bleibt sichtbar, bis er laeuft, neu gewaehlt oder neu angemeldet wird
            if v_ and (any(an.values()) or not 0 <= t - (_zahl(v_.get('t')) or 0.0) < FS_MERKER_S or (_t((anm or {}).get('seit')) or 0.0) > v_['t']
                       or (_zahl((zn.get('g_programm') or {}).get('wahl_um')) or 0.0) > v_['t']):
                v_ = None
                zn['g_verpasst'] = None
            return {'stufe': sum(1 for v in soll.values() if v == 'on'), 'soll': soll, 'grund': grund + ('; ' + v_['text'] if v_ else ''), 'teile': teile, 'zustand': zn,
                    'art': 'fernstart', 'fehler': bool(v_)}
        v_ = zn.get('g_verpasst') if isinstance(zn.get('g_verpasst'), dict) else None   # OHNE_LAUF_V1: am Stecker nur gesagt, nie ein Fehler der Regel
        if v_ and (not 0 <= t - (_zahl(v_.get('t')) or 0.0) < FS_MERKER_S or (_t((anm or {}).get('seit')) or 0.0) > v_['t']):
            v_ = zn['g_verpasst'] = None
        return _schutz_takt(g, soll, an, zn, t, jetzt, P, grund + ('; ' + v_['text'] if v_ else ''), teile)
    if erk and anm is None and zn.get('g_frei_einmal') and w is not None and w > verweis(z.get('anlauf_w', ERKENNEN_ANLAUF_W), werte, t, fm, wo='ziel.anlauf_w'):   # OHNE_LAUF_V1: der Mensch startet sie nach dem misslungenen Start selbst -> diesmal nicht anhalten
        zn['g_verpasst'] = zn['g_frei_einmal'] = None
        zn['g_erkennen'] = {'phase': 'frei', 'seit': t}
    if anm is None:   # ohne Anmeldung: Normalzustand (an) -- das Geraet laeuft wie ohne Steuerung
        war = (M is not None and M.get('phase') != 'fertig') or bool(fs and knopf_geraet and zn.get('g_nachlauf'))   # NACH_LAUF_V2: steht es nach dem Lauf noch startbereit da (Samsung, LG: 'stop' mit Fernstart an), ist das keine neue Waesche
        zn.pop('g_einmal', None)
        M = None
        if fs or erk:
            return _ohne_anmeldung_erkennen(fs, erk, z, werte, t, fm, w, fw, fmin, an, bereit, war, zn, ende, ids, ruhe_ if fs and knopf_geraet else None,
                                            nur_std=bool(fs and (fs_text or '').startswith('kein Programm gewaehlt (es zeigt nur')),
                                            knopf_zu=bool(fs and fs_knopf_zu(g, werte, aktiv, bereit)), smart_geht=bool(fs and smart_da))
        return ende(ids, 'keine Anmeldung -- Normalzustand (an)')
    if fs or erk:
        zn['g_erkennen'] = {}   # mit Anmeldung ruht das Erkennen
    alt_ = None if M is None or M.get('seit') != anm.get('seit') else _zahl(M.get('fertig_bis'))   # FRIST_FELD_V1
    if M is None or M.get('seit') != anm.get('seit'):   # eine neue Anmeldung beginnt von vorn
        M = zn['g_einmal'] = {'seit': anm.get('seit'), 'phase': 'wartet', 'wartet_seit': t, 'popup_k': (M or {}).get('popup_k')}
    if smart:   # SMARTSTART_V1
        M['selbst'] = smart['start'] if smart['start'] is not None else M.get('selbst')
        re_ = _t(anm.get('smart') or anm.get('smart_war'))   # mit welchem Ende der Motor rechnet; nichts genannt: nichts zu vergleichen
        if re_ is None or smart['ende'] is None or abs(smart['ende'] - SMART_RAND_S - re_) < SMART_NEU_S:
            M['smart_neu'] = None
        elif _zahl(M.get('smart_neu')) is None:   # am Geraet neu eingestellt; seit wann, zaehlt ab dem ersten Mal
            M['smart_neu'] = t
    elif fs and sst.lower() not in TOT and sst != 'None':   # unlesbar sagt nichts
        M.pop('selbst', None)
    if popup_k:
        M['popup_k'] = popup_k
    elif popup_unlesbar(g, werte):   # beim Ende gerade nicht lesbar: erledigt ist die zuletzt gesehene
        popup_k = M.get('popup_k')
    PG = fs and fs_programm(g)
    dr_ = [x for x in F_.get('druecke') or [] if isinstance(x, (int, float))] if fs and F_.get('seit') == M.get('seit') else []   # schon gesendete Starts dieser Anmeldung
    if dr_ and not F_.get('test') and any(an.values()) and 0 <= t - dr_[-1] <= FS_ANLAUF_S:   # FS_ECHT_V1: selbst gesendet, und es lief
        zn['g_echt'] = {'um': dr_[-1], 'marke': fs_echt_marke(g)}
    if PG:   # FS_PROGRAMM_V1: g_start {um, seit, lief} = der letzte Start, unabhaengig von der Anmeldung (sie kann ausfallen oder sich aendern)
        S_ = dict(zn['g_start']) if isinstance(zn.get('g_start'), dict) else None
        if any(an.values()) or (ende_neu and alt_ is not None):   # er laeuft bzw. das Ende eines Laufs, den der Treiber nicht sah
            S_ = dict(S_ if S_ and S_.get('seit') == M['seit'] else {'um': t}, seit=M['seit'], lief=True)
        elif S_:
            neu_ = not S_.get('lief') and (_zahl((zn.get('g_programm') or {}).get('wahl_um')) or 0.0) >= min(S_['um'] + FS_NACH_S, _zahl(S_.get('nein')) or math.inf)   # nein: der Test sah zehn Minuten zu, es lief nicht (TEST_START_V1); sonst: frueher koennte es noch der ungesehene Lauf sein
            if neu_ or (S_.get('seit') != M['seit'] and (S_.get('lief') or t - S_['um'] >= FS_MERKER_S)):
                S_ = None   # der Mensch hat danach neu gewaehlt, bzw. neue Anmeldung und der alte Lauf ist gesehen oder lange her
                zn['g_fernstart'] = {}
                M.update(phase='wartet')
                M.pop('start', None)
            else:   # gesendet, kein Lauf gesehen: vielleicht lief er -- der Start zaehlt fuer diese Anmeldung
                S_['seit'] = M['seit']
        zn['g_start'] = S_
        dr_ = [S_['um']] if S_ else []
        if S_ and M.get('phase') == 'wartet':
            M.update(phase='laeuft', start=max(S_['um'], _t(M['seit']) or 0.0))   # nie vor der Anmeldung: sonst haelt der Motor ihr Ende fuer das eines anderen Laufs
        if S_ and S_.get('lief') and M.get('phase') == 'laeuft':
            M['ueber'] = True
    if fs and not dr_ and M.get('phase') == 'laeuft' and not M.get('ueber') and not any(an.values()):   # noch kein Start gesendet (nur geweckt, Not-Aus, nicht scharf): Plan und Frist jede Minute neu
        M.update(phase='wartet')
        M.pop('start', None)
    if alt_ is None or M.get('phase') != 'laeuft':   # im Lauf bleibt die Frist stehen (FRIST_REGEL_V1)
        M['fertig_bis'] = einmal_fertig_bis(g, anm, werte, t, alt_)
        if alt_ is not None and alt_ > t and not anm.get('fertig_bis') and not popup_k and isinstance(anm.get('regeln'), str) and anm['regeln'] != regeln_text(g):
            M['fertig_bis'] = alt_   # REGEL_NEU_V1: die Regeln sind neu, der Motor hat die Frist noch nicht neu gerechnet -> bis dahin die alte, nie ein Sofortstart
        if PG and alt_ is not None and alt_ <= t < M['fertig_bis'] and M.get('phase') == 'wartet':
            zn['g_verpasst'] = {'t': t, 'text': 'bis %s nicht gestartet, Geraet war nicht startbereit' % _hhmm(alt_)}
    if fs and M.get('phase') == 'wartet':   # KNOPF_WARTET_V1
        ub_ = _zahl(M.get('unbereit_ab'))
        if bereit or any(an.values()):
            if smart and ub_ is not None:
                M['smart_ab'] = t   # SMARTSTART_V1: eben wieder eingestellt: BEDENKZEIT_V1 beginnt neu
            M['unbereit_ab'] = None
        elif ub_ is None and sst.lower() not in TOT and sst != 'None':   # unlesbar sagt nichts
            ub_ = M['unbereit_ab'] = t
        if not PG and anm.get('von') != 'popup' and ub_ is not None and not any(an.values()):   # ein Geraet, das nur sein Knopf startet: mit dem Ausschalten ist die Wahl weg
            if bereit and anm.get('von') == 'erkannt' and t - ub_ >= FS_UNBEREIT_S and t - (_t(M['seit']) or t) >= FS_NEU_S:   # Stunden spaeter neu gewaehlt: neue Anmeldung mit neuer Frist
                M.update(phase='fertig', fertig_t=t)
            elif not bereit and alt_ is not None and alt_ <= t and (not anm.get('fertig_bis') or t >= (_t(M['seit']) or t) + FS_SOFORT_S):   # die Frist ist vorbei: nie mit der naechsten Waesche weiterwarten
                M.update(phase='fertig', fertig_t=t)
                zn['g_nachlauf'] = None if ruhe_ else True   # Tuer zu ist keine neue Wahl
                zn['g_verpasst'] = {'t': t, 'text': ('bis %s nicht gestartet, die App konnte in der Zeit nicht' if luecke_ else 'bis %s nicht gestartet, Geraet war nicht startbereit') % _hhmm(alt_)}
        if M.get('phase') == 'wartet' and not dr_ and not any(an.values()) and (not anm.get('fertig_bis') or t >= (_t(M['seit']) or t) + FS_SOFORT_S) and (M['fertig_bis'] <= t or (alt_ is not None and alt_ <= t)):   # die Schonfrist gilt nur einer festen Zeit ('jetzt starten')
            M.update(phase='fertig', fertig_t=t)   # LUECKE_V1: die Frist verging ungesehen (Aussetzer, App aus) -> nie ein Start hinterher
            zn['g_nachlauf'] = True if not PG else zn.get('g_nachlauf')   # es steht noch bereit: gestartet wird erst wieder nach einer neuen Wahl am Geraet
            zn['g_verpasst'] = {'t': t, 'text': 'bis %s nicht gestartet, die App konnte in der Zeit nicht' % _hhmm(alt_ if alt_ is not None and alt_ <= t else M['fertig_bis'])}
    dauer = verweis(z.get('dauer_min', EINMAL_DAUER_MIN), werte, t, fm, wo='ziel.dauer_min')
    if 0 < (_zahl(anm.get('dauer_min')) or 0) <= 24 * 60:   # DAUER_GELERNT_V1: die gemessene Laufdauer, die der Motor beim Anmelden mitgab -- bis der erste Plan sie nennt
        dauer = _zahl(anm['dauer_min'])
    if (PG or anm.get('dauer_von')) and 0 < (_zahl(anm.get('dauer_min')) or 0) <= 24 * 60:   # GERAET_MELDET_V1, LAENGE_V1: auch, was das Geraet oder der Mensch zu diesem Lauf sagt. LAUF_DAUER_V1: sie gehoert zur Frist derselben Anmeldung; die des alten Plans gaelte nach dem Umwaehlen auf ein kurzes Programm weiter und startete sofort
        M['dauer_plan'] = dauer
    elif POPUP:   # HAUSHALT_POPUP_V1: die Laufdauer aus der Planzeile (der Plan kennt das gelernte Programm), sonst ziel.dauer_min
        zu_ = (az or {}).get('zusatz') if isinstance((az or {}).get('zusatz'), dict) else {}
        a_, e_ = _t(zu_.get('start')), _t(zu_.get('ende'))
        if a_ is not None and e_ is not None and 0 < e_ - a_ <= 24 * 3600:
            dauer = M['dauer_plan'] = (e_ - a_) / 60.0
        elif _zahl(M.get('dauer_plan')) is not None:   # FRIST_FELD_V1: Plan gerade nicht da -> die zuletzt geplante Dauer dieser Anmeldung
            dauer = M['dauer_plan']
    M['dauer_gemessen'] = fs_dauer(g, zn, (teile.get('fernstart') or {}).get('programm')) if PG and anm.get('von') == 'popup' and M.get('phase') != 'laeuft' else M.get('dauer_gemessen')   # LAUF_DAUER_V1: die Empfehlung des Popups kennt nur den gelernten Lauf. Eigener Merker: im dauer_plan bliebe die eines frueher gewaehlten Programms haengen
    dauer = max(dauer, M['dauer_gemessen'] or 0.0)
    frist = M['fertig_bis'] - dauer * 60.0
    fest_ = bool(anm.get('fertig_bis') or anm.get('von') == 'popup' or popup_k)   # START_ZEITEN_V1: eine Zeit nur fuer diesen Lauf ('jetzt starten', Popup) geht vor, wenn sie mit den Startzeiten nicht zu halten ist
    sp_ = start_spaet(z, frist, _t(M['seit']) or t)
    frist = frist if sp_ is None else sp_
    M['spaet'] = frist if (FRIST_LUECKE and not anm.get('fertig_bis') and anm.get('von') != 'popup' and not popup_k and not dr_ and _zahl(M.get('unbereit_ab')) is None
                           and not (fs and len(F_.get('geweckt') or []) >= FS_WECKE)) else None   # FRIST_LUECKE_V1: nur die Frist je Tageszeit rueckt weiter, und nur, solange noch nichts gesendet ist
    if M.get('frist_ab') != anm.get('frist_ab'):   # die Frist ist weitergerueckt: der alte Plan zaehlt nicht mehr
        M.update(frist_ab=anm.get('frist_ab'), geplant_t=None, spaet_seit=None)
    ab_ = _t(M.get('frist_ab')) if FRIST_LUECKE else None
    plan_seit = max(_zahl(M.get('wartet_seit')) or t, ab_ or 0.0)
    zu_ = (az.get('zusatz') or {}) if isinstance(az, dict) else {}
    plan_alt = FRIST_LUECKE and ab_ is not None and 'frist_ab' in zu_ and _t(zu_.get('frist_ab')) != ab_   # FRIST_WAHL_V1: dieser Plan ist zur alten Frist gerechnet; er gilt nie mehr, egal wie lange der neue braucht
    if plan_alt:
        az = None
    teile['einmal_messung_w'] = w
    if PG and not dr_ and anm.get('von') == 'erkannt' and M.get('phase') == 'wartet' and (zn.get('g_programm') or {}).get('wahl_neu') == t and t - (_t(M['seit']) or t) >= FS_NEU_S:
        M.update(phase='fertig', fertig_t=t)   # am naechsten Tag neu gewaehlt: neue Anmeldung mit neuer Frist statt der alten (sie liefe bald ab)
    if M.get('phase') == 'fertig':
        return ende([] if fs else ids, 'fertig -- Normalzustand%s' % ('' if fs else ' (an)'))
    laeuft_k = any(an.values())
    if M.get('phase') == 'wartet':   # Start erkannt: Messung ueber fertig_w bei Kontakt an, oder Hand (ein fremdes 'an' seit dem Warten)
        if fs:   # FERNSTART_V1: aktiv = gestartet (von uns gedrueckt oder am Geraet)
            if laeuft_k:
                dr = [x for x in ((zn.get('g_fernstart') or {}).get('druecke') or []) if isinstance(x, (int, float)) and x >= (_zahl(M.get('wartet_seit')) or t) - 1.0]
                M.update(phase='laeuft', start=(min(dr) if dr else t), hand=not dr)
        else:
            fa = [_zahl(((zn.get('g_kontakte') or {}).get(k) or {}).get('fremd_an')) for k in ids]
            hand = [x for x in fa if x is not None and x >= _zahl(M.get('wartet_seit')) - 1.0]
            if laeuft_k and w is not None and w > fw:
                M.update(phase='laeuft', start=t)
            elif hand and laeuft_k:
                M.update(phase='laeuft', start=min(hand), hand=True)
    if M.get('phase') == 'laeuft' and not fs and start_zeiten(z):   # START_ZEITEN_V1: beschlossen ist nicht gestartet -- war die Steckdose seitdem nie an (nicht erreichbar), startet das Geraet erst mit dem Strom
        if laeuft_k:
            M['strom_da'] = True
        elif not (M.get('strom_da') or M.get('ueber') or M.get('hand') or fest_ or start_darf(z, t) or t - (_zahl(M.get('start')) or t) < START_GNADE_S):
            M.update(phase='wartet')
            M.pop('start', None)
    if MELDET and not fs and anm.get('laenge') in LAENGEN:   # LAENGE_V1: der Lauf, wie der Mensch ihn nannte
        lauf_merken(zn, t, M.get('phase') == 'laeuft' and bool(M.get('ueber') or (w is not None and w > fw)), False, w, {'laenge': anm['laenge']}, w is not None)
    if M.get('phase') == 'laeuft':   # an bis fertig; nie abschalten, solange es laeuft
        ak = laeuft_k if fs else (w is not None and w > fw)
        weg_ = False
        if not fs:   # an der Steckdose nur, wenn ein Lauf hineinpasst; danach zaehlt strom_ab neu
            if w is None or any(str(_state(werte, k['entity'])).lower() in TOT for k in K):
                M['weg_seit'] = _zahl(M.get('weg_seit')) or (r_ if luecke_ else None) or t
            else:
                ws_, M['weg_seit'] = _zahl(M.get('weg_seit')) or (r_ if luecke_ else None), None
                weg_ = ws_ is not None and t - ws_ >= OHNE_LAUF_ENDE_S
                if luecke_:
                    M['strom_ab'] = None
        if (fs and (luecke_ or (dr_ and (sst.lower() in TOT or sst == 'None')))) or weg_:
            M['blind'] = True   # der Lauf kann ungesehen gewesen sein: keine Nachricht 'ist nicht angelaufen'
        if ak:
            M['ohne_lauf'] = None
            zn['g_frei_einmal'] = None   # sie lief: der naechste Start wird wieder erkannt
        if not fs:   # OHNE_LAUF_V1: der Strom ist erst da, wenn der Kontakt an und die Messung lesbar ist
            M['strom_ab'] = (_zahl(M.get('strom_ab')) or t) if laeuft_k and w is not None else None
        lesbar = (sst.lower() not in TOT and sst != 'None' if fs else False) or w is not None
        if PG and dr_ and not ak and not M.get('ueber'):   # FS_PROGRAMM_V1: Start gesendet, noch kein Lauf gesehen
            if t >= M['fertig_bis'] and t - dr_[-1] >= FS_ANLAUF_S:
                M.update(phase='fertig', fertig_t=t)
                if popup_k:
                    zn['g_popup_erledigt'] = popup_k
                zn['g_verpasst'] = {'t': t, 'text': 'Start um %s blieb ohne Lauf' % _hhmm(dr_[-1])}
                return ende([], 'Start um %s gesendet, kein Lauf gesehen -- beendet' % _hhmm(dr_[-1]))
            if t - dr_[-1] >= FS_ANLAUF_S:   # vielleicht lief es laengst: nie ein zweites Mal wecken oder starten
                return dict(ende([], 'Start um %s gesendet, kein Lauf gesehen -- bitte am Geraet nachsehen (%s)' % (_hhmm(dr_[-1]), fs_text)), fehler=True)
            return ende([], 'Start gesendet um %s -- wartet auf den Anlauf (%s)' % (_hhmm(dr_[-1]), fs_text))
        if fs and not PG and dr_ and not ak and not M.get('ueber'):   # NACH_LAUF_V2: gesendet, kein Lauf gesehen -- vielleicht lief er in einer Luecke
            if not bereit or luecke_ or t - dr_[0] >= FS_ANLAUF_S:
                M['luecke'] = True   # ab jetzt nie ein zweiter Druck
            if ruhe_:
                M['ruhte'] = True
            spaet, neu_ = t - dr_[-1] >= FS_ANLAUF_S, bereit and M.get('ruhte')
            if spaet and (neu_ or t >= M['fertig_bis']):
                M.update(phase='fertig', fertig_t=t)
                if popup_k:
                    zn['g_popup_erledigt'] = popup_k
                if not neu_:   # am Geraet neu gewaehlt: gleich eine neue Anmeldung, sonst bleibt es sichtbar
                    zn['g_verpasst'] = {'t': t, 'text': 'Start um %s blieb ohne Lauf' % _hhmm(dr_[-1])}
                return ende([], 'Start um %s gesendet, kein Lauf gesehen -- beendet' % _hhmm(dr_[-1]))
            if M.get('luecke'):
                e_ = ende([], ('Start um %s gesendet, kein Lauf gesehen -- bitte am Geraet nachsehen (%s)' if spaet else 'Start gesendet um %s -- wartet auf den Anlauf (%s)') % (_hhmm(dr_[-1]), fs_text))
                return dict(e_, fehler=True) if spaet else e_
        if fs and not ak and not M.get('ueber') and bereit:   # FERNSTART_V1: gedrueckt, noch nicht angelaufen -> der Knopf bleibt 'on' (FernstartTeil wiederholt)
            return ende(ids, 'Start gedrueckt -- wartet auf den Anlauf (%s)' % fs_text)
        if fs and not ak and not M.get('ueber') and not bereit:   # FERNSTART_V1: nie angelaufen und nicht mehr bereit (Tuer auf, abgebrochen) -> wieder warten
            M.update(phase='wartet')
            M.pop('start', None)
            return ende([], 'nicht gestartet: Geraet nicht mehr startbereit -- bitte Programm waehlen und Fernstart einschalten (%s)' % fs_text)
        if ak:
            M['ueber'] = True
            M.pop('unter_seit', None)
        elif lesbar and M.get('ueber'):
            if _zahl(M.get('unter_seit')) is None:
                M['unter_seit'] = t
            if t - M['unter_seit'] >= fmin * 60.0:
                M.update(phase='fertig', fertig_t=t)
                if popup_k:   # HAUSHALT_POPUP_V1: die Popup-Anmeldung dieses Laufs ist erledigt (auch, wenn der Motor angemeldet hatte)
                    zn['g_popup_erledigt'] = popup_k
                if fs:
                    return ende([], 'fertig (%s) -- Normalzustand' % fs_text)
                if zn.get('g_messung'):   # LAENGE_V1
                    lauf_merken(zn, t, False, True, w, bis=M['unter_seit'])
                return ende(ids, 'fertig: %g min unter %g W -- Normalzustand (an)' % (fmin, fw))
        elif not fs and lesbar and t - (_zahl(M.get('strom_ab')) or t) >= OHNE_LAUF_ENDE_S:   # OHNE_LAUF_V1: Strom ist da, aber es laeuft nichts (die Maschine merkt sich den Start nicht oder ist aus)
            M.update(phase='fertig', fertig_t=t)
            if popup_k:
                zn['g_popup_erledigt'] = popup_k
            if M.get('blind') and not M.get('ohne_lauf'):   # vielleicht lief sie in der Luecke: still zu Ende
                return ende(ids, 'fertig -- Normalzustand (an)')
            zn['g_verpasst'] = {'t': t, 'text': 'Start um %s blieb ohne Lauf' % _hhmm(_zahl(M.get('start')) or t)}
            zn['g_frei_einmal'] = True   # bis zum naechsten echten Anlauf
            return ende(ids, 'fertig -- Normalzustand (an)')
        gr = 'laeuft seit %s%s' % (_hhmm(_zahl(M.get('start')) or t), ' (von Hand gestartet)' if M.get('hand') else '')
        if not lesbar:
            gr += '; Leistung unlesbar -- fertig nicht erkennbar'
        return ende(ids, gr)
    # wartet: Freigabe aus / Sperre -> Normalzustand (die Steuerung haelt ein Geraet nie gegen den Nutzer an)
    if sz.get('freigabe'):
        w_, _u, tx = bedingung(sz['freigabe'], werte, t, fm)
        if not w_:
            return ende([] if fs else ids, 'aus von Hand: %s -- Normalzustand%s' % (tx, '' if fs else ' (an)'))
    for s in sz.get('sperren') or []:
        w_, _u, tx = bedingung(s, werte, t, fm)
        if w_ and not fs and not start_darf(z, t) and not (fest_ and t >= frist):   # START_ZEITEN_V1: der Normalzustand (an) liesse eine wartende Maschine jetzt loslaufen
            return ende([], 'gesperrt: %s -- startet erst wieder in den erlaubten Zeiten' % tx)
        if w_:
            return ende([] if fs else ids, 'gesperrt: %s -- Normalzustand%s' % (tx, '' if fs else ' (an)'))
    if fs and not bereit:   # FERNSTART_V1: ohne Startbereitschaft kein Druck (auch nicht zur Frist)
        if PG and anm.get('fertig_bis') and anm.get('von') != 'popup' and t >= max(M['fertig_bis'], (_t(M['seit']) or t) + FS_SOFORT_S):   # 'jetzt starten' ohne startbereites Geraet: startet nicht Stunden spaeter beim Einschalten
            M.update(phase='fertig', fertig_t=t)
            zn['g_verpasst'] = {'t': t, 'text': 'bis %s nicht gestartet, Geraet war nicht startbereit' % _hhmm(M['fertig_bis'])}
            return ende([], 'Frist %s vorbei -- Anmeldung beendet' % _hhmm(M['fertig_bis']))
        if t >= frist:
            return ende([], 'Frist %s erreicht, Geraet nicht startbereit -- bitte am Geraet starten (%s)' % (_hhmm(frist), fs_text))
        return ende([], 'wartet -- Geraet nicht startbereit: Programm waehlen und Fernstart am Geraet einschalten (%s)' % fs_text)
    sn_ = _zahl(M.get('smart_neu'))
    if fs and smart and sn_ is not None and not dr_ and 0 <= t - sn_ < FRIST_LUECKE_S:   # SMARTSTART_V1: die Frist und der Plan gehoeren noch zur vorigen Einstellung; der Motor zieht sie gleich nach
        return ende([], 'am Geraet neu eingestellt -- wartet auf den Plan')
    if fs and anm.get('von') == 'erkannt' and not dr_ and 0 <= t - max(_t(M['seit']) or 0.0, (_zahl(M.get('smart_ab')) or 0.0) if smart else 0.0, _zahl((zn.get('g_programm') or {}).get('wahl_neu')) or 0.0) < FS_BEDENK_S:   # BEDENKZEIT_V1: wer am Geraet noch blaettert, bekaeme sonst das falsche Programm; 'Nicht starten' braucht auch seine Zeit
        return ende([], 'eben uebernommen -- startet fruehestens in einer Minute')
    if M['spaet'] is not None and t - frist > FRIST_ZU_SPAET_S and frist_weiter(z, _t(M['seit']) or t, dauer, t, M['fertig_bis']):   # FRIST_LUECKE_V1: der spaeteste Start verging ungesehen
        M['spaet_seit'] = t if luecke_ else _zahl(M.get('spaet_seit')) or t
        if t - M['spaet_seit'] < FRIST_LUECKE_S:
            return ende([], 'bis %s nicht mehr zu schaffen -- wartet auf die naechste Frist' % _hhmm(M['fertig_bis']))
    if not start_darf(z, t) and not (fest_ and t >= frist):   # START_ZEITEN_V1: unmittelbar vor jedem Start; der Plan allein genuegt nicht
        return ende([], 'wartet -- die App startet es nur %s Uhr' % ' und '.join('%02d:%02d bis %02d:%02d' % (a + b) for a, b in start_zeiten(z)))
    if t >= frist:   # Frist: spaetestens jetzt starten
        M.update(phase='laeuft', start=t, frist=True)
        if t - frist > FRIST_VERFEHLT_S:   # GRUND_SOFORT_V1: 'jetzt starten' (Frist = gleich) oder zu spaet dran -- keine Uhrzeit nennen, bis zu der es nicht fertig wird
            return ende(ids, 'Frist: Start sofort')
        return ende(ids, 'Frist: Start spaetestens %s fuer fertig bis %s' % (_hhmm(frist), _hhmm(M['fertig_bis'])))
    wort = az.get('wort') if isinstance(az, dict) else None
    gew_ = bool(anm.get('frist_wahl') or anm.get('laenge'))   # FRIST_WAHL_V1: der Mensch nannte die Frist oder die Laenge, der alte Plan zaehlt nicht mehr: ohne Plan wartet auch die Steckdose bis zum spaetesten Start, statt gleich loszulassen
    if plan_alt:   # FRIST_WAHL_V1
        M['geplant_t'] = None
        return ende([], 'kein frischer Plan -- wartet bis spaetestens %s' % _hhmm(frist))
    if wort in ('gern', 'vorladen') and ab_ is not None and 'frist_ab' not in zu_ and (t < ab_ + FRIST_LUECKE_S or (_t((az.get('zusatz') or {}).get('start')) or t) < ab_ - FRIST_ZU_SPAET_S):   # FRIST_LUECKE_V1: das ist noch der Plan zur alten Frist
        return ende([], 'wartet auf den Plan')
    if wort is None:
        if fs or (gew_ and _zahl(M.get('geplant_t')) is None):   # FERNSTART_V1: ohne frischen Plan wartet es bis zur Frist (der Normalzustand drueckt nie)
            return ende([], 'kein frischer Plan -- wartet bis spaetestens %s' % _hhmm(frist))
        gm_ = _zahl(M.get('geplant_t'))   # WARTET_LUECKE_V1: der zuletzt geplante Start gilt weiter (ein gescheiterter Plan liesse es sonst sofort los)
        if gm_ is not None and t < gm_:
            return ende([], 'kein frischer Plan -- wartet auf den zuletzt geplanten Start %s' % _hhmm(gm_))
        if gm_ is None and t - plan_seit < EINMAL_PLAN_WARTE_MIN * 60.0:
            return ende([], 'wartet auf den Plan')
        M.update(phase='laeuft', start=t)   # sie laeuft jetzt an: ein Plan, der gleich wieder da ist, schaltet nicht noch einmal aus
        return ende(ids, 'kein frischer Plan -- Normalzustand (an)')
    if wort in ('gern', 'vorladen'):
        M.update(phase='laeuft', start=t)
        return ende(ids, 'Start nach Plan')
    if wort == 'aus':
        st_ = _t(((az.get('zusatz') or {}).get('start')))
        M['geplant_t'] = st_   # WARTET_LUECKE_V1
        return ende([], 'wartet auf den Start %s' % _hhmm(st_) if st_ is not None else 'wartet auf den Start')
    if t - plan_seit < EINMAL_PLAN_WARTE_MIN * 60.0:   # frei/normal: der Plan kennt die Anmeldung noch nicht
        return ende([], 'wartet auf den Plan')
    if fs or gew_ or (POPUP and anm.get('von') == 'popup'):   # HAUSHALT_POPUP_V1: im Popup angemeldet -- ohne Startzeit im Plan wartet es bis zur Frist (nie sofort)
        return ende([], 'Plan ohne Startzeit -- wartet bis spaetestens %s' % _hhmm(frist))
    return ende(ids, 'Plan ohne Startzeit -- Normalzustand (an)')


def _ohne_anmeldung_erkennen(fs, erk, z, werte, t, fm, w, fw, fmin, an, bereit, war, zn, ende, ids, ruhe_=None, nur_std=False, knopf_zu=False, smart_geht=False):   # START_ERKENNEN_V1 + FERNSTART_V1
    EK = dict(zn.get('g_erkennen')) if isinstance(zn.get('g_erkennen'), dict) else {}
    zn['g_erkennen'] = EK
    normal = [] if fs else ids
    nt = 'Normalzustand' if fs else 'Normalzustand (an)'
    aktiv = any(an.values()) if fs else (w is not None and w > fw)
    if war and EK.get('phase') != 'frei':   # abgemeldet/abgelaufen mitten im Warten oder Lauf: das Geraet gehoert dem Nutzer, bis es ruht
        EK.clear()
        EK.update(phase='frei', seit=t)
    if EK.get('phase') == 'erkannt' and t - (_zahl(EK.get('seit')) or t) >= EINMAL_PLAN_WARTE_MIN * 60.0:
        EK.clear()
        EK.update(phase='frei', seit=t, grund='keine Anmeldung')
    if EK.get('phase') == 'frei':   # bis das Geraet ruht: Stecker -- fertig_min unter fertig_w; Fernstart -- weder aktiv noch bereit
        ruht = ruhe_ if ruhe_ is not None else (not aktiv and not bereit) if fs else (w is not None and w <= fw)
        if ruht:
            if _zahl(EK.get('ruhe_seit')) is None:
                EK['ruhe_seit'] = t
            if fs or t - EK['ruhe_seit'] >= fmin * 60.0:
                EK.clear()   # ZP_RUHE_V1 (Nachpruefer): die Ruhe im Zweig frei zaehlt fuers Erkennen nicht -- sie beginnt ab jetzt neu
                EK['ruhig_seit'] = t
                return ende(normal, 'keine Anmeldung -- %s' % nt)
        else:
            EK.pop('ruhe_seit', None)
        if fs and not aktiv:   # NACH_LAUF_V1: es laeuft nichts
            return ende(normal, 'keine Anmeldung -- %s; wieder ab der naechsten Wahl am Geraet' % nt)
        return ende(normal, 'keine Anmeldung -- laeuft ohne Steuerung (%s)' % nt)
    if EK.get('phase') == 'erkannt':
        return ende([], 'Start erkannt -- wird angemeldet')
    if fs:
        if aktiv:   # am Geraet gestartet ohne Anmeldung
            EK.clear()
            EK.update(phase='frei', seit=t)
            return ende([], 'keine Anmeldung -- laeuft ohne Steuerung (%s)' % nt)
        if bereit:
            EK.clear()
            EK.update(phase='erkannt', seit=t)
            return ende([], 'Start erkannt -- wird angemeldet')
        EK.clear()
        EK['ruhig_seit'] = t
        return ende([], 'keine Anmeldung -- %s%s' % (nt, '; zeigt nur sein Standardprogramm' if nur_std else ('; startbereit, aber es wartet noch nicht auf SmartStart' if smart_geht else '; startbereit, aber sein Start-Knopf ist gesperrt') if knopf_zu else ''))
    # Stecker mit start_erkennen
    an_ = verweis(z.get('anlauf_w', ERKENNEN_ANLAUF_W), werte, t, fm, wo='ziel.anlauf_w')
    kon = any(an.values())
    if w is None:
        EK.pop('ruhe_ab', None)   # ZP_RUHE_V1: Ruhe nicht gesehen -> zaehlt nicht
        return ende(ids, 'keine Anmeldung -- %s; Leistung unlesbar, Start nicht erkennbar' % nt)
    ra, rl = _zahl(EK.get('ruhe_ab')), _zahl(EK.get('ruhe_letzt'))
    if w <= an_:   # ZP_RUHE_V1: Ruhe = unter der Anlauf-Schwelle, ununterbrochen gesehen (Luecke hoechstens ERKENNEN_LUECKE_S)
        if ra is None or rl is None or t - rl > ERKENNEN_LUECKE_S or not kon:
            EK['ruhe_ab'] = t
        EK['ruhe_letzt'] = t
        return ende(ids, 'keine Anmeldung -- %s' % nt)
    ruhe_ok = ra is not None and rl is not None and rl - ra >= ERKENNEN_RUHE_MIN * 60.0 and 0 <= t - rl <= ERKENNEN_LUECKE_S
    if kon and ruhe_ok:   # Anlauf nach langer, frisch gesehener Ruhe: Stecker aus, der Motor meldet an
        EK.clear()
        EK.update(phase='erkannt', seit=t, w=w)
        return ende([], 'Start erkannt (%.0f W) -- wird angemeldet' % w)
    if w > an_:   # laeuft, ohne dass wir die Ruhe davor sahen (z. B. nach einem Neustart der App): nie mitten im Lauf abschalten
        EK.clear()
        EK.update(phase='frei', seit=t)
        return ende(ids, 'keine Anmeldung -- laeuft ohne Steuerung (%s)' % nt)
    return ende(ids, 'keine Anmeldung -- %s' % nt)


def _schutz_takt(g, soll, an, zn, t, jetzt, P, grund, teile, ohne_fenster=False):   # TAKT_SCHUTZ_V1 + zeitfenster + starts_tag; PROBE_V1: ohne_fenster
    sz = g.get('schutz') or {}
    pa = (P.get('schutz.pause_min') or 0.0) * 60.0
    st = P.get('schutz.starts_tag')
    if st is None and (g.get('ziel') or {}).get('art') == 'frist':
        st = FRIST_STARTS   # FRIST_AN_V1
    hm, tag = _hhmm_lokal(jetzt)
    nan_t = TAKT_NORMAL_AN and normal_an(g)   # TAKT_NORMAL_AN_V1: 'on' ist der Normalwert -- Zeitfenster, Pause und Starts halten nie dagegen
    zf = sz.get('zeitfenster')
    if zf and not ohne_fenster and not nan_t and not any(a <= hm < b if a <= b else (hm >= a or hm < b) for a, b in zf):
        soll = dict((k, 'off') for k in soll)
        grund = 'ausserhalb der Zeitfenster'
        teile['steht'] = 'Zeitfenster'   # RUHT_V1
    mel = []
    for k in list(soll):
        kz = (zn.get('g_kontakte') or {}).get(k) or {}
        if soll[k] == 'off' and an.get(k):
            bis = _mindestlauf_bis(zn, k, t, P)
            if bis is not None:
                soll[k] = 'on'
                mel.append('%s: Mindestlauf bis %s' % (k, dt.datetime.fromtimestamp(bis).strftime('%H:%M')))
        elif soll[k] == 'on' and not an.get(k) and not nan_t:   # TAKT_NORMAL_AN_V1
            a = _zahl(kz.get('aus_seit'))
            if a is not None and t < a + pa:
                soll[k] = 'off'
                mel.append('%s: Mindestpause bis %s' % (k, dt.datetime.fromtimestamp(a + pa).strftime('%H:%M')))
            elif st is not None and isinstance(kz.get('starts'), list) and kz['starts'][:1] == [tag] and kz['starts'][1] >= st:
                soll[k] = 'off'
                mel.append('%s: %d Starts heute' % (k, kz['starts'][1]))
    K_ = (g.get('schalten') or {}).get('kontakte') or []
    erste = [k['id'] for i, k in enumerate(K_) if k.get('ziel') not in [x.get('ziel') for x in K_[:i]]]   # ohne die erste Stufe geht an diesem Fuehler nichts an
    if st is not None and erste and not nan_t and not any(an.get(k) for k in soll) and all(isinstance(x, list) and x[:1] == [tag] and x[1] >= st for x in (((zn.get('g_kontakte') or {}).get(k) or {}).get('starts') for k in erste)):
        teile['steht'] = 'Starts'   # RUHT_V1: aus dem Zaehler, nicht aus der Meldung -- die steht nur da, solange er sonst anginge, und das nachrueckende Geraet pendelte
    if mel:
        teile['takt_schutz'] = mel
        grund = '%s; %s' % (grund, '; '.join(mel))
    stufe = sum(1 for v in soll.values() if v == 'on')
    return {'stufe': stufe, 'soll': soll, 'grund': grund, 'teile': teile, 'zustand': zn, 'art': (g.get('schalten') or {}).get('art'), 'fehler': False}


def zahl_bereich(sch, z_eid):
    b = sch.get('bereich')
    a = (z_eid or {}).get('attributes') or {}
    lo = _zahl(b[0]) if isinstance(b, list) and len(b) == 2 else _zahl(a.get('min'))
    hi = _zahl(b[1]) if isinstance(b, list) and len(b) == 2 else _zahl(a.get('max'))
    return lo, hi


def _entscheide_zahl(g, werte, az, zn, t, jetzt, teile):   # GERAET_V1 par. 3 'Zeile des Geraets an einer Zahl mit Basis', H1-H13
    sch = g['schalten']
    eid = sch.get('entity')
    ist = _zahl(_roh(werte, eid))
    if ist is None:
        raise _Fehler('Zahl %s unlesbar' % eid)
    lo, hi = zahl_bereich(sch, _z(werte, eid))
    if lo is None or hi is None:
        raise _Fehler('Zahl %s ohne Bereich' % eid)
    bst_eid = sch.get('bestaetige')
    bst = _zahl(_roh(werte, bst_eid)) if bst_eid else None
    zz = dict(zn.get('g_zahl') or {})
    zn['g_zahl'] = zz
    basis = _zahl(zz.get('basis'))
    teile.update({'ist': ist, 'bestaetigt': bst, 'basis': basis})

    def klemm(x):
        return min(max(x, lo), hi)

    def fertig(wert, grund, nicht_normal=None, basis_neu=False):
        b_ = _zahl(zz.get('basis'))
        b_eff_ = b_ if b_ is not None else ist
        nn = (wert is not None and abs(wert - b_eff_) > TOL) if nicht_normal is None else nicht_normal
        if basis_neu:
            teile['basis_neu'] = True
        for k in [k for k in zz if zz[k] is None]:
            zz.pop(k)
        return {'stufe': 1 if nn else 0, 'soll': {'wert': wert}, 'grund': grund, 'teile': teile, 'zustand': zn, 'art': 'zahl', 'fehler': False}
    zus = (az or {}).get('zusatz') or {} if isinstance(az, dict) else {}
    szus = (az or {}).get('stellweg_zusatz') or {} if isinstance(az, dict) else {}
    wort = az.get('wort') if isinstance(az, dict) else None
    # Merker 'Vorheizen begonnen' je Ankunft (H2)
    ub_s = szus.get('urlaub_bis') if isinstance(szus.get('urlaub_bis'), str) else None
    ub, vab = _t(ub_s), _t(szus.get('vorheizen_ab'))
    fe = zus.get('absenken') if isinstance(zus.get('absenken'), dict) else None
    fa, fb = (_t(fe.get('ab')), _t(fe.get('bis'))) if fe else (None, None)
    m = zz.get('vorheizen')
    if m is not None and ((ub_s is not None and ub_s != m) or (_t(m) is not None and _t(m) <= t)):
        m = None
    if ub is not None and ub > t and ((vab is not None and t >= vab and (fa is None or t >= fa)) or (fb is not None and t >= fb)):
        m = ub_s
    zz['vorheizen'] = m
    im_fenster = fa is not None and fb is not None and fa <= t < fb and not (m is not None and m == ub_s)
    d = 0.0
    if wort == 'anheben':
        d = _zahl(zus.get('stufe'))
        if d is None:
            raise _Fehler('anheben ohne stufe')
        d = max(0.0, d)
    teile.update({'fenster': im_fenster, 'd': d, 'vorheizen_merker': m})
    b_eff = basis if basis is not None else ist
    wert_w = _zahl(zus.get('wert')) if wort == 'wert' else None
    normal_gewollt = (not im_fenster) and d == 0 and wort != 'wert'
    if PROBE and wort == 'probe':   # PROBE_V1 (par. 3.2): Ziel = Basis + delta (geklemmt; ausserhalb Basis - delta); Hand, Basis-Merker, Herzschlag wie wert
        if zz.get('hand'):
            teile['probe'] = {'phase': 'abgelehnt', 'grund': 'Hand: %s' % zz['hand']}
            return fertig(ist, 'Probe wartet -- Hand: %s, Pause bis zum Normalzustand' % zz['hand'], False)
        dl_ = _zahl(zus.get('delta'))
        dl_ = PROBE_DELTA if dl_ is None else dl_
        pw_ = b_eff + dl_ if lo <= b_eff + dl_ <= hi else b_eff - dl_
        pw_ = klemm(pw_)
        teile['probe'] = {'phase': 'laeuft', 'grund': 'Probe: Basis %s %+g -> %s' % (b_eff, dl_, pw_)}
        return fertig(pw_, 'Probe: Basis %s %+g -> %s' % (b_eff, dl_, pw_))
    # Hand (hand_min null): Pause bis zum Normalzustand (H4, H8)
    if zz.get('hand'):
        if normal_gewollt:
            for k in ('hand', 'basis', 'rueck'):
                zz.pop(k, None)
            return fertig(ist, 'Hand vorbei: der Wert von Hand bleibt, Basis vergessen', False)
        return fertig(ist, 'Hand: %s -- Pause bis zum Normalzustand' % zz['hand'], False)
    # zurueck auf die Basis: fertig erst mit Bestaetigung (H6)
    rueck = _zahl(zz.get('rueck'))
    if rueck is not None:
        if bst is not None and abs(bst - rueck) <= TOL:
            zz.pop('rueck', None)
            zz.pop('basis', None)
            basis, b_eff = None, ist
            teile['rueck'] = 'bestaetigt'
        elif not im_fenster and wort != 'wert':
            return fertig(rueck, 'zurueck auf die Basis %s -- wartet auf die Bestaetigung (%s)' % (rueck, bst), False)
    if wort == 'wert':
        if wert_w is None:
            raise _Fehler('wert ohne Zahl')
        bn = zus.get('art') == 'basis'
        return fertig(klemm(wert_w), 'Wert %s aus der Absicht (%s)' % (klemm(wert_w), zus.get('art') or 'wert'), None if not bn else True, bn)
    if im_fenster:
        fw = _zahl(fe.get('wert'))
        if fw is None:
            raise _Fehler('absenken ohne wert')
        if d > 0:
            return fertig(klemm(b_eff + d), 'Urlaub mit Anhebung: Basis %s + %s' % (b_eff, d))
        return fertig(klemm(fw), 'Urlaub: abgesenkt auf %s' % klemm(fw))
    if d > 0:
        return fertig(klemm(b_eff + d), 'Anhebung: Basis %s + %s' % (b_eff, d))
    # Basis automatisch (H9): nur an der Basis, ohne Fenster, ohne Anhebung, ohne Hand, ohne offenes Zurueck
    ba = (g.get('ziel') or {}).get('basis_auto')
    if isinstance(ba, dict) and basis is None and isinstance(az, dict):
        an_, _u, _tx = bedingung(ba, werte, t, None)
        bs, bv = szus.get('basis_soll'), szus.get('basis_von')
        ok_bs = isinstance(bs, (int, float)) and not isinstance(bs, bool) and -40 <= bs <= 60
        ok_bv = isinstance(bv, (int, float)) and not isinstance(bv, bool) and -100 <= bv <= 100
        if an_ and ok_bs and ok_bv:
            bs, bv = int(bs), int(bv)
            if abs(ist - bv) < 0.5 and abs(bs - ist) > TOL and abs(bs - bv) <= 10 and bst is not None and abs(bst - ist) <= TOL:
                return fertig(klemm(bs), 'Basis automatisch: %s -> %s' % (ist, bs), True, True)
        teile['basis_auto'] = {'an': an_, 'basis_soll': bs, 'basis_von': bv}
    if basis is None:
        return fertig(ist, 'an der Basis %s%s' % (ist, '' if isinstance(az, dict) else ' (ohne frische Absicht)'), False)
    return fertig(klemm(basis), 'zurueck auf die Basis %s%s' % (basis, '' if isinstance(az, dict) else ' (ohne frische Absicht)'))


# ---------------- Zeugen (stille Auskunft der alten HA-Regel) ----------------
def _alter_min(werte, eid, t):
    z = _z(werte, eid)
    lu = _t(z.get('last_updated')) if z else None
    return 9999.0 if lu is None else (t - lu) / 60.0


def _urteil_an(werte, eid):
    u = _roh(werte, eid, 'urteil')
    return isinstance(u, str) and u.split('|')[0].strip() == 'an'


def zeuge_luefter_automat(g, zg, werte, t):   # ZEUGE_BLOCK_V1: die Formel der HA-Automation 'Luefter-Automat' (Gruende 1-3, Tor, Frische)
    E = zg['entities']
    fm = _zahl(zg.get('frisch_min')) or ZEUGE_FRISCH_MIN
    s = _roh(werte, E['tor'], 'sperre')
    g1 = _urteil_an(werte, E['politik'])
    g2 = _urteil_an(werte, E['kreisfolge']) and _alter_min(werte, E['kreisfolge'], t) <= fm
    g3 = _urteil_an(werte, E['ueberschuss']) and _alter_min(werte, E['ueberschuss'], t) <= fm
    an = (_state(werte, E['automatik']) == 'on' and (g1 or g2 or g3) and s is not None and str(s).lower() == 'false'
          and _z(werte, E['politik']) is not None and _z(werte, E['tor']) is not None
          and _alter_min(werte, E['politik'], t) <= fm and _alter_min(werte, E['tor'], t) <= fm)
    k = (g['schalten']['kontakte'] or [{}])[0].get('id')
    return {k: 'on' if an else 'off'}


def zeuge_bad_manager(g, zg, werte, t):   # ZEUGE_BLOCK_V1: die n_max-Formel der HA-Automation 'Bad-Manager' (Mittel, Freigabe je Kontakt, Vorrang)
    E = zg['entities']
    sw = zg.get('schwellen') or (g.get('woraus') or {}).get('gern', {}).get('ueberschuss') or {}
    aktiv = _state(werte, E['aktiv']) == 'on'
    f = _zahl(_state(werte, E['mittel']))
    f = 0.0 if f is None else f
    K = g['schalten']['kontakte']
    n = sum(1 for k in K if _state(werte, k['entity']) == 'on')
    nm = ue_stufe(f, {'ein_w': sw['ein_w'], 'aus_w': sw['aus_w']}, n)
    frei = [k['id'] for k in K if _state(werte, (E.get('freigabe') or {}).get(k['id'])) == 'on']
    an = frei[:nm] if aktiv else []
    return dict((k['id'], 'on' if k['id'] in an else 'off') for k in K)


ZEUGEN = {   # ZEUGE_BLOCK_V1: geraet.zeuge.art -> Formel; die Entities stehen im Geraete-Block (Standort), nie im Code
    'luefter_automat': zeuge_luefter_automat,
    'bad_manager': zeuge_bad_manager,
}


def zeuge_fuer(g):
    """-> (Entities, Formel) aus geraet.zeuge oder None"""
    zg = g.get('zeuge')
    if not isinstance(zg, dict) or zg.get('art') not in ZEUGEN or not isinstance(zg.get('entities'), dict):
        return None
    E = []
    for v in zg['entities'].values():
        E += list(v.values()) if isinstance(v, dict) else [v]
    return [e for e in E if isinstance(e, str)], (lambda g_, werte, t, f_=ZEUGEN[zg['art']], zg_=zg: f_(g_, zg_, werte, t))


def zeuge(g, werte, E, zustand, t):
    """-> {alt, neu, gleich, abweichend_seit, grund?}; aendert nie die Entscheidung; fuehrt g_zeuge im zustand"""
    z = zeuge_fuer(g)
    if z is None:
        zustand.pop('g_zeuge', None)
        return {'alt': None, 'neu': (E or {}).get('soll'), 'gleich': None, 'abweichend_seit': None,
                'grund': 'kein Zeuge im Geraete-Block (geraet.zeuge) -- die HA-Regel rechnet nur in ihrer Automation'}
    try:
        alt = z[1](g, werte, t)
    except Exception as e:
        return {'alt': None, 'neu': (E or {}).get('soll'), 'gleich': None, 'abweichend_seit': None, 'grund': 'Zeuge: %s' % rahmen.fehler_text(e, 80)}
    neu = (E or {}).get('soll')
    gleich = isinstance(neu, dict) and all(neu.get(k) == v for k, v in alt.items())
    zg = zustand.setdefault('g_zeuge', {})
    if gleich:
        zg.pop('abweichend_seit', None)
    elif not zg.get('abweichend_seit'):
        zg['abweichend_seit'] = rahmen.iso(dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone())
    return {'alt': alt, 'neu': neu, 'gleich': gleich, 'abweichend_seit': zg.get('abweichend_seit')}


# ---------------- Standort (bis Strang A basis.anlage.geraete() liefert) ----------------
def _mischen(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        r = dict(a)
        for k, v in b.items():
            r[k] = _mischen(a.get(k), v) if k in a else copy.deepcopy(v)
        return r
    return copy.deepcopy(b)


def _geraete_norm(roh):
    L = []
    it = roh.items() if isinstance(roh, dict) else enumerate(roh or [])
    for k, e in it:
        if not isinstance(e, dict):
            continue
        g = e.get('geraet') if isinstance(e.get('geraet'), dict) else e
        g = dict(g)
        g.setdefault('id', e.get('id', k if isinstance(k, str) else None))
        g['stellweg'] = g.get('stellweg') or 'ding_%s' % g['id']
        L.append(g)
    return L


def geraete_holen(anlage_mod=None):   # GERAETE_QUELLE_V1: hier umstellen, sobald basis.anlage.geraete() steht (Strang A)
    """-> [geraet-Block mit id und stellweg, ...]; wirft bei einem kaputten Standort"""
    if anlage_mod is None:
        from basis import anlage as anlage_mod
    f = getattr(anlage_mod, 'geraete', None)
    if f is not None:
        return _geraete_norm(f())
    p = os.path.join(anlage_mod.ordner(), 'anlage.json')
    s, g = rahmen.json_lesen(p)
    if not isinstance(s, dict):
        raise ValueError('anlage.json: %s' % g)
    try:
        V = (anlage_mod.katalog().get('geraete_vorlagen') or {})
    except Exception:
        V = {}
    L = []
    for d in s.get('dinge') or []:
        if isinstance(d, dict) and isinstance(d.get('geraet'), dict):
            b = d['geraet']
            v = V.get(b.get('vorlage')) if isinstance(V, dict) else None
            m = _mischen(v, b) if isinstance(v, dict) else copy.deepcopy(b)   # nur ohne basis.anlage.geraete(); dort BEZUG_ERBT_NICHT_V1
            m['id'] = d.get('id')
            m['stellweg'] = m.get('stellweg') or 'ding_%s' % d.get('id')
            L.append(m)
    return L


def stellweg_des_geraets(name, g, anlage_mod=None):
    """-> der Stellweg fuer den Rahmen (gereicht) mit hand_pause_s aus schutz.hand_min; Standort zuerst, fuer ding_* ohne Eintrag im alten
    Standort-Modul roh aus anlage.json (Steller aus stellwege.<name>, sonst niemand). Wirft bei kaputtem Standort."""
    if anlage_mod is None:
        from basis import anlage as anlage_mod
    try:
        sw = dict(anlage_mod.stellweg(name))
    except Exception:
        if not name.startswith('ding_'):
            raise
        s, gr = rahmen.json_lesen(os.path.join(anlage_mod.ordner(), 'anlage.json'))
        SW = (s or {}).get('stellwege') if isinstance(s, dict) else None
        st = SW.get(name, 'niemand') if isinstance(SW, dict) else 'niemand'
        zahl = (g.get('schalten') or {}).get('art') == 'zahl'
        sw = {'name': name, 'platz': None, 'steller': st, 'schutz': [],
              'normal': {'wort': 'normal' if zahl else 'aus', 'zusatz': {}, 'text': 'Normalzustand des Geraets (%s)' % ('Basis' if zahl else 'aus')}}
    hm = _zahl((g.get('schutz') or {}).get('hand_min'))
    sw['hand_pause_s'] = hm * 60.0 if hm is not None and hm >= 0 else 0.0
    return sw


def _ruht(g2, z, k, t):   # RUHT_V1: z, k = zustand und kanal des letzten Laufs von g2 -> nimmt es gerade keinen Ueberschuss?
    zi, a, te, st = g2.get('ziel') or {}, z.get('g_tag') or {}, k.get('teile') or {}, _t(k.get('stand'))
    mx = _zahl(zi.get('budget_kwh_tag')) if zi.get('art') == 'ueberschuss' else None   # ein Regler statt einer Zahl: ohne Werte nicht zu lesen
    if mx is not None and a.get('tag') == dt.datetime.fromtimestamp(t).strftime('%Y-%m-%d') and (_zahl(a.get('kwh')) or 0.0) >= mx:
        return True
    if st is None or not -60 <= t - st <= RUHT_ALT_S:
        return False
    K = (g2.get('schalten') or {}).get('kontakte') or []
    return bool(k.get('betrieb_echt', k.get('betrieb')) != 'scharf' or not ('ueberschuss_stufe' in te or 'ueberschuss_jetzt' in te) or te.get('steht')
                or K and all(((z.get('g_kontakte') or {}).get(x.get('id')) or {}).get('hand_seit') for x in K))


LAEUFT_ZIEHT_S = 600.0   # so lange nach dem Start wird noch freigehalten: erst dann heizt die Maschine sicher


def _laeuft_ungemessen(g2, k, t):   # LAEUFT_SCHON_V1: ein gestartetes Geraet ohne eigenen Zaehler. Seine Aufnahme steckt schon in der Netzleistung; hielte man sie noch frei, zaehlte sie doppelt
    st, le, em = _t(k.get('werte_von') or k.get('stand')), g2.get('leistung') or {}, (k.get('teile') or {}).get('einmal') or {}
    return bool(ist_einmal(g2) and not le.get('messung') and not le.get('laeuft') and st is not None and -60 <= t - st <= RUHT_ALT_S
                and em.get('phase') == 'laeuft' and (_t(em.get('start')) is None or t - _t(em.get('start')) >= LAEUFT_ZIEHT_S))


def ruhende(geraete, g, ordner, t):
    """RUHT_V1, TAGESMENGE_V1 (P1-B39): ids der anderen Geraete, die gerade keinen Ueberschuss nehmen koennen -- ihnen haelt niemand etwas frei: die Tagesmenge ist erreicht, die Automatik ist aus, eine Sperre
    oder die Freigabe haelt sie an, es ist ausserhalb ihrer Zeit, jemand hat sie von Hand gestellt. Gelesen aus ihrem letzten Lauf (zustand.json, kanal.json); ist der alt, gilt nur der Plan. Wirft nie."""
    r = []
    for g2 in geraete:
        try:
            nimmt = isinstance(((g2.get('woraus') or {}).get('gern') or {}).get('ueberschuss'), dict)
            if g2.get('id') == g.get('id') or not nimmt and not ist_einmal(g2):
                continue
            d2 = os.path.join(ordner, rahmen._sauber_name(g2.get('stellweg') or 'ding_%s' % g2.get('id')))
            z, k = (rahmen.json_lesen(os.path.join(d2, n))[0] or {} for n in ('zustand.json', 'kanal.json'))
            if _laeuft_ungemessen(g2, k, t) or nimmt and _ruht(g2, z, k, t):
                r.append(g2.get('id'))
        except Exception:   # noqa: BLE001
            continue
    return r


def umfeld_bauen(geraete, absicht, t):
    """-> {'geraete', 'absicht': {stellweg: {'jetzt': wort, 'naechste': wort}}} aus der gelesenen Absicht (None: keine frische)"""
    A = {}
    if isinstance(absicht, dict):
        for name, sw in (absicht.get('stellwege') or {}).items():
            if not isinstance(sw, dict) or not rahmen.ist_ok(sw.get('status')):
                continue
            jetzt = nae = None
            for z in sw.get('zeilen') or []:
                try:
                    ab, bis = rahmen.parse_iso(z['ab']).timestamp(), (None if z.get('bis') is None else rahmen.parse_iso(z['bis']).timestamp())
                except Exception:
                    continue
                if ab <= t and (bis is None or t < bis):
                    jetzt = z.get('wort')
                    if bis is not None:
                        for z2 in sw.get('zeilen') or []:
                            if _t(z2.get('ab')) == bis:
                                nae = z2.get('wort')
            A[name] = {'jetzt': jetzt, 'naechste': nae}
    return {'geraete': geraete, 'absicht': A}


def absicht_roh(pfad, t):
    """die Absicht fuer das Umfeld (Reserve): dieselben Frische-Pruefungen wie rahmen.absicht_lesen, aber OHNE scharf.json -- ein Stellweg, der
    am Motor aus ist (z. B. sg_ready), bleibt fuer die Reserve sichtbar (sonst naehme der Bad-Heizkoerper der WP den Strom). Not-Aus -> None."""
    sp = rahmen.sperre_lesen()
    if sp.get('not_aus') is not None:
        return None
    a, _g = rahmen.json_lesen(pfad)
    if not isinstance(a, dict) or a.get('fassung') != rahmen.ABSICHT_FASSUNG or not rahmen.ist_ok(a.get('status')) or not rahmen.ist_ok(a.get('plan_status')):
        return None
    st = _t(a.get('stand'))
    if st is None or not -rahmen.ZUKUNFT_MIN * 60 <= t.timestamp() - st <= rahmen.FRISCH_MIN * 60:
        return None
    return a


def entities_des_geraets(g, umfeld=None):
    E = set()

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ('entity', 'netz_w', 'laeuft', 'messung', 'bestaetige') and isinstance(v, str) and '.' in v:
                    E.add(v)
                elif k in ('messung', 'entities') and isinstance(v, list):
                    for x in v:
                        if isinstance(x, str):
                            E.add(x)
                        else:
                            walk(x)
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk({k: g.get(k) for k in ('schalten', 'leistung', 'ziel', 'woraus', 'schutz')})
    walk({'entity': (wasser_block(g) or {}).get('fuehler')})   # WARMWASSER_PLAN_V1
    E.update(((umfeld or {}).get('meldet') or {}).values())   # GERAET_MELDET_V1
    for e_ in ((umfeld or {}).get('rollen') or {}).values():   # QUELLEN_V1: die Rollen Ladestand, Untergrenze, Preis (nur mit den Feldern)
        if isinstance(e_, str) and '.' in e_:
            E.add(e_)
    E.update(x_[0] for x_ in ((umfeld or {}).get('rollen') or {}).get('akku_weitere') or [])   # AKKUS_ALLE_V1
    for g2 in (umfeld or {}).get('geraete') or []:
        if isinstance(g2, dict) and g2.get('id') != g.get('id'):
            walk({'leistung': g2.get('leistung')})
            if RESERVE_BEZUG and bezug_zaehlt(((g.get('woraus') or {}).get('gern') or {}).get('ueberschuss')):   # RESERVE_BEZUG_V1: laeuft es, ist es warm genug?
                walk({'schalten': g2.get('schalten'), 'ziel': g2.get('ziel')})
    z = zeuge_fuer(g)
    if z:
        E.update(z[0])
    return sorted(E)


# ---------------- Profil-Ausfuehrer (Schrittfolge; Bau 1 nur im Selbsttest) ----------------
def profil_ausfuehren(ha, schritte, schlaf, uhr, vor_dienst=None, grund=None, tiefe=0):
    """GERAET_V1 par. 4 Profil, Schrittform des Katalogs (geraete_profile.*.schritt): {dienst|null, entity (Text oder Liste), wert?, warte_s?,
    warte_vor_s?, bestaetige {entity, wert, frist_s}?, ohne_bestaetigung [Schritt]?, nur_wenn {alle|eine: [Bedingung]}?, entity_je_grund?,
    bei_fehler, title?/message?} -> (ok, protokoll). vor_dienst() vor jedem Dienst (FREMD-Pruefung; wirft -> Abbruch). Bau 1: nur im Selbsttest."""
    prot = []
    for i, s in enumerate(schritte or []):
        nr = '%s%d' % ('  ' * tiefe, i + 1)
        try:
            nw = s.get('nur_wenn')
            if isinstance(nw, dict):
                B = nw.get('alle') or nw.get('eine') or []
                W = dict((b['entity'], ha.zustand(b['entity'])) for b in B if isinstance(b, dict) and b.get('entity'))
                W = dict((k, v) for k, v in W.items() if isinstance(v, dict))
                r = [bedingung(b, W, uhr())[0] for b in B]
                if not (all(r) if 'alle' in nw else any(r)):
                    prot.append({'nr': nr, 'ok': True, 'text': 'uebersprungen (nur_wenn)'})
                    continue
            if s.get('warte_vor_s'):
                schlaf(float(s['warte_vor_s']))
            ent = (s.get('entity_je_grund') or {}).get(grund) if s.get('entity_je_grund') else s.get('entity')
            ok, txt = True, '%s %s' % (s.get('dienst') or 'warten', ent)
            if s.get('dienst'):
                dom, dn = s['dienst'].split('.', 1)
                for e in (ent if isinstance(ent, list) else [ent] if ent else [None]):
                    daten = {} if e is None else {'entity_id': e}
                    if 'wert' in s:
                        daten['option' if dn == 'select_option' else 'value'] = s['wert']
                    for k in ('title', 'message'):
                        if k in s:
                            daten[k] = s[k]
                    if vor_dienst:
                        vor_dienst()
                    ha.dienst(dom, dn, daten)
            b = s.get('bestaetige')
            if b:
                t0 = uhr()
                while True:
                    v = (ha.zustand(b['entity']) or {}).get('state')
                    if v is not None and (_gleich_text(v, b['wert']) or (_zahl(v) is not None and _zahl(v) == _zahl(b['wert']))):
                        break
                    if uhr() - t0 >= float(b.get('frist_s', 60)):
                        ok, txt = False, '%s: %s steht auf %s statt %s nach %.0f s' % (s.get('dienst') or 'warten', b['entity'], v, b['wert'], uhr() - t0)
                        break
                    schlaf(1.0)
                if not ok and s.get('ohne_bestaetigung'):
                    _ok2, p2 = profil_ausfuehren(ha, s['ohne_bestaetigung'], schlaf, uhr, vor_dienst, grund, tiefe + 1)
                    prot.extend(p2)
            if ok and s.get('warte_s'):
                schlaf(float(s['warte_s']))
        except Exception as e:
            ok, txt = False, 'Schritt %s: %s' % (nr, rahmen.fehler_text(e, 100))
        prot.append({'nr': nr, 'ok': ok, 'text': txt})
        if not ok and s.get('bei_fehler', 'abbrechen') != 'weiter':
            return False, prot
    return all(p['ok'] for p in prot), prot


# ---------------- Geraeteteil fuer den Rahmen ----------------
class GeraetTeil(object):
    """ein Geraet (geraet-Block) am Stellweg name; ha: zustand(eid) -> dict|None, dienst(domain, dienst, daten)"""
    treiber = STELLER

    def __init__(self, ha, geraet, name, uhr=None, schlaf=None, mono=None, motor_ordner=None, max_s=GERAET_MAX_S):
        self.ha, self.g0, self.name = ha, geraet, name
        self.uhr, self.schlaf, self.mono = uhr or time.time, schlaf or time.sleep, mono or time.monotonic
        self.motor_ordner, self.max_s = motor_ordner, max_s
        self.sperre_name = 'geraet_' + rahmen._sauber_name(name)
        self.ablage, self.umfeld, self.uebernahme, self._zeile = None, None, False, None
        self._ende = None
        self.probe, self._probe_darf = None, None   # PROBE_V1: der Auftrag dieses Laufs (geraet_lauf) und warum er nicht wirken darf
        self.anschluss = None   # ANSCHLUSS_LAST_V1: anschluss.last_lage dieses Laufs (geraet_lauf), None ohne Grenze oder wo der Treiber nicht stellen darf
        self._reset()

    def _reset(self):
        self.g = self.g0() if callable(self.g0) else self.g0
        self._werte, self._E, self._z, self._ok, self._motor, self._fremd = {}, None, {}, False, None, None
        self._abgelaufen, self._diff, self._jetzt, self._fremd_text = [], [], None, None
        self._unlesbar, self._pausiert, self._fz = [], {}, None
        self._laden = []   # NACHLADEN_V1
        self._angesagt, self._ansage_wartet, self._ansage_text = {}, False, ANSAGE_GRUND   # GERAET_ANGESAGT_V1

    # --- Hilfen ---
    def speichern(self):
        """vom Rahmen ersetzt"""

    def zeitgrenze(self, s):
        self._ende = None if s is None else self.mono() + min(s, self.max_s)

    def _frist(self):
        if self._ende is not None and self.mono() >= self._ende:
            raise TimeoutError('Zeitgrenze des Geraets erreicht')

    def _warte(self, s):
        if self._ende is not None and self.mono() + s > self._ende:
            raise TimeoutError('Zeitgrenze des Geraets erreicht (Warten %.1f s)' % s)
        self.schlaf(s)

    def art(self):
        return (self.g.get('schalten') or {}).get('art')

    def ablauf_s(self):
        return _zahl((self.g.get('schutz') or {}).get('ablauf_s')) or ABLAUF_S_VORGABE

    def hand_min(self):
        return _zahl((self.g.get('schutz') or {}).get('hand_min'))

    def fremd_grund(self):   # FREMD_HA_V1: frisch gelesen
        for a in self.g.get('ha_regel') or []:
            self._frist()
            z = self.ha.zustand(a)
            st = z.get('state') if isinstance(z, dict) else None
            if st != 'off':
                return 'FREMD: HA-Regel %s steht auf %s -- die App schreibt nicht' % (a, 'fehlt' if z is None else st)
        return None

    def _vor_dienst(self):
        f = self.fremd_grund()
        if f:
            raise IOError(f)

    def _dienst(self, eid, ziel, gesendet):
        self._frist()
        self._vor_dienst()   # FREMD_HA_V1 (FREMD_REIN_V1): vor JEDEM schreibenden Dienst, ohne Ausnahme
        dom = eid.split('.', 1)[0]
        if self.art() == 'zahl':
            dn, daten = 'set_value', {'entity_id': eid, 'value': ziel}
        else:
            dn, daten = 'turn_' + ziel, {'entity_id': eid}
        a = self.ha.dienst(dom, dn, daten)
        gesendet.append({'dienst': '%s.%s' % (dom, dn), 'daten': dict(daten), 'antwort': str(a or '')[:60]})

    def werte_lesen(self):
        W = {}
        for e in entities_des_geraets(self.g, self.umfeld):
            self._frist()
            z = self.ha.zustand(e)
            if isinstance(z, dict):
                W[e] = z
        return W

    def schreib_entities(self):
        if self.art() == 'zahl':
            return [self.g['schalten'].get('entity')]
        return [k['entity'] for k in self.kontakte()]

    def kontakte(self):
        return (self.g.get('schalten') or {}).get('kontakte') or []

    # --- NACHLADEN_V1 (kz['selbst']: dauer = nach so vielen Sekunden geht das Geraet von selbst aus, lief = der letzte Lauf bis zum fremden Aus, geladen = wann
    #     das Ein zuletzt noch einmal hinausging, geht = True/False/None: startet ein erneutes Ein den Zaehler neu?) ---
    laedt_nach = True

    def _selbst_aus(self, kz, aus_um, hin, kid):
        """das Geraet ging aus, ohne dass wir es waren -> True, wenn es seine eigene Abschaltung war"""
        S = dict(kz['selbst']) if isinstance(kz.get('selbst'), dict) else {}
        an, geladen = _zahl(kz.get('lauf_start')), _zahl(S.pop('geladen', None))
        T, vor = _zahl(S.get('dauer')), _zahl(S.get('lief'))
        gleich_ = lambda a, b: abs(a - b) <= min(NACHLADEN_TOL[2], max(NACHLADEN_TOL[0], NACHLADEN_TOL[1] * b))   # noqa: E731
        if not NACHLADEN or aus_um is None or an is None:
            return False
        if geladen is None or geladen < an:
            geladen = None
        lief = aus_um - (an if geladen is None else geladen)
        if T is not None and geladen is not None and gleich_(aus_um - an, T):   # aus zur alten Zeit: das erneute Ein hat nichts bewirkt
            S['fehl'] = int(S.get('fehl') or 0) + 1
            if S['fehl'] >= 2:   # einmal kann der Befehl verloren gegangen sein
                S.update(geht=False, fehl_um=self._jetzt or self.uhr())
            hin.append('%s: geht nach %.0f min von selbst aus, erneutes Einschalten verlaengert das nicht' % (kid, T / 60.0))
        elif T is not None and gleich_(lief, T):
            pass
        elif geladen is None and lief >= NACHLADEN_MIN_S:
            if vor is not None and gleich_(lief, vor):
                S.update(dauer=round((lief + vor) / 2.0, 1), geht=None, fehl=0)
                hin.append('%s: geht nach %.0f min von selbst aus (Schutz im Geraet) -- wird ab jetzt rechtzeitig nachgeladen' % (kid, S['dauer'] / 60.0))
                T = S['dauer']
            S['lief'] = round(lief, 1)
            if T is None or not gleich_(lief, T):
                kz['selbst'] = S
                return False
        else:
            kz['selbst'] = S
            return False
        kz['selbst'] = S
        return True

    def _nachladen(self, E, zustand):
        """-> [(entity, kid)]: diese laufenden Kontakte brauchen jetzt ein erneutes Ein, sonst gehen sie von selbst aus"""
        if not nachladbar(self.g):
            return []
        if not NACHLADEN or self.art() != 'schalter' or normal_kontakt(self.g) != 'off' or ist_einmal(self.g) or self._motor or self._abgelaufen or self._fremd or not self.laedt_nach or (isinstance(self.probe, dict) and self.probe.get('aktiv')):
            return []
        t, L = self._jetzt or self.uhr(), []
        for k in self.kontakte():
            kz = (zustand.get('g_kontakte') or {}).get(k['id']) or {}
            S = kz.get('selbst')
            an = _zahl(kz.get('lauf_start'))
            if not isinstance(S, dict) or _zahl(S.get('dauer')) is None or an is None or k['id'] in self._pausiert or k['id'] in self._unlesbar:
                continue
            if (E.get('soll') or {}).get(k['id']) != 'on' or kz.get('geschrieben') != 'on' or _state(self._werte, k['entity']) != 'on':
                continue
            T, geladen = _zahl(S['dauer']), _zahl(S.get('geladen'))
            if geladen is None or geladen < an:
                geladen = None
            spaet = T + max(NACHLADEN_TOL[0], NACHLADEN_TOL[1] * T) + 90.0   # 90 s: ein Aus meldet HA mit Verzug
            if geladen is not None and t - an > spaet and S.get('geht') is None:
                S.update(geht=True, fehl=0)   # laeuft ueber die alte Zeit hinaus
            if S.get('geht') is False and t - (_zahl(S.get('fehl_um')) or 0.0) > NACHLADEN_NEU_S:
                S.update(geht=None, fehl=1)
            if t - (an if geladen is None else geladen) > spaet:   # laeuft laenger, ohne dass wir nachgeladen haben: diese Abschaltung gibt es nicht mehr
                kz.pop('selbst', None)
            elif S.get('geht') is not False and t - (an if geladen is None else geladen) >= NACHLADEN_NACH * T:
                L.append((k['entity'], k['id']))
        return L

    # --- Schnittstelle des Rahmens ---
    def faehigkeiten(self):
        return {'woerter': sorted(set(GERAET_WOERTER) | {getattr(self, '_normal_wort', 'normal')}),
                'zusaetze': list(GERAET_ZUSAETZE) + (list(EINMAL_ZUSAETZE) if EINMAL and ist_einmal(self.g) or ist_empfehlung(self.g) else [])   # EINMAL_V1: nur am Geraet start_planen
                + (FRIST_ZUSAETZE if FRIST and (self.g.get('ziel') or {}).get('art') == 'frist' else []) + (SPEICHER_ZUSAETZE if (self.g.get('ziel') or {}).get('speicher') is not None else [])   # FRIST_AN_V1
                + (WASSER_ZUSAETZE if wasser_block(self.g) is not None else WAERME_ZUSAETZE if waerme_bauart(self.g) else []),   # STROMHEIZUNG_V1, WARMWASSER_PLAN_V1
                'auskunft': list(GERAET_AUSKUNFT), 'nicht_verfuegbar': []}   # RANG_AUSKUNFT_V1

    def schutz(self):
        im = lambda soll, lage: (False, 'im Geraet (Regel/Nachsorge)')   # noqa: E731
        return dict((n, im) for n in ('herzschlag', 'fremder_wert', 'takt_schutz', 'handvorrang_schieber', 'mindestlauf', 'mindestpause',
                                      'totmann_schalter'))

    def unlesbar_text(self):
        return 'kein Kontakt lesbar: %s' % ', '.join(k['entity'] for k in self.kontakte())

    def lesen(self, zustand):
        self._reset()
        self._z = zustand
        t = self._jetzt = self.uhr()
        if te.TEST_SPERRE and self.ablage:   # TEST_SPERRE_V1
            gilt, text = te.test_sperre(self.name, self.ablage, dt.datetime.fromtimestamp(t, dt.timezone.utc))
            if gilt:
                return {'ok': True, 'wort': None, 'roh': {'test': text}, 'zweiter': None, 'hand': None, 'frist_tot': None, 'stellbar': False,
                        'grund': text, 'hinweise': []}
        try:
            self._werte = self.werte_lesen()
            self._fremd = self.fremd_grund()
        except Exception as e:
            return {'ok': False, 'fehler': 'HA: %s' % rahmen.fehler_text(e, 140)}
        self._motor = te.motor_grund(t, self.motor_ordner)   # MOTOR_STOPP_V1
        hin, hand = [], None
        self._fz = _zahl(zustand.get('g_fremd_zuletzt'))   # UEBERNAHME_V1 (S3): Ende der letzten FREMD-Zeit
        if self.art() == 'zahl':
            hand = self._lesen_zahl(zustand, t, hin)
            if hand is False:
                return {'ok': False, 'fehler': 'Zahl %s unlesbar' % self.g['schalten'].get('entity')}
        elif ist_empfehlung(self.g) and not self.kontakte():   # EMPFEHLUNG_PLAN_V1: nichts zu lesen, also auch nichts unlesbar
            pass
        elif self.art() in ('schalter', 'empfehlung') or (FERNSTART and self.art() == 'fernstart' and isinstance(self, FernstartTeil)):   # FERNSTART_V1
            hand = self._lesen_schalter(zustand, t, hin)
            if hand is False:   # KONTAKT_EINZELN_V1: nur wenn KEIN Kontakt lesbar ist
                return {'ok': False, 'fehler': self.unlesbar_text()}
        else:
            return {'ok': False, 'fehler': 'schalten.art %r' % self.art()}
        if self._fremd:   # UEBERNAHME_V1 (S3): die HA-Regel stellt -- merken, bis wann
            zustand['g_fremd_zuletzt'] = t
        elif self.uebernahme:
            zustand.pop('g_fremd_zuletzt', None)   # einmal: nur im ersten scharfen Lauf nach FREMD
        self._ok = True
        zl = (zustand.get('zuletzt') or {}).get('wort')
        st = self._fremd is None and self.art() != 'empfehlung' and not (self.g.get('schalten') or {}).get('profil') and not self._fremd_text
        if (self.g.get('schalten') or {}).get('profil') and not self._fremd:   # PROFIL_SPERRE_V1: ein Profil-Geraet (WP) stellt dieser Treiber erst ab Bau 1b
            self._fremd_text = 'Profil-Geraet (%s): der Treiber stellt es in Bau 1 nicht' % self.g['schalten']['profil']
        return {'ok': True, 'wort': zl, 'roh': {'ist': self.ist_kurz()}, 'zweiter': None, 'hand': hand, 'frist_tot': None, 'stellbar': st,
                'grund': self._fremd if self._fremd else ('Empfehlung: der Treiber stellt nie' if self.art() == 'empfehlung' else getattr(self, '_fremd_text', None)),
                'hinweise': hin}

    def ist_kurz(self):
        if self.art() == 'zahl':
            return {'wert': _zahl(_state(self._werte, self.g['schalten'].get('entity')))}
        return dict((k['id'], _state(self._werte, k['entity'])) for k in self.kontakte())

    def _lesen_schalter(self, zustand, t, hin):
        """KONTAKT_EINZELN_V1 (M2): ein unlesbarer Kontakt bleibt unberuehrt, die anderen folgen der Regel. HAND_KONTAKT_V1 (M3): Hand an einem
        Kontakt pausiert nur ihn (hand_min, null = bis er wieder aus ist); dem Rahmen meldet der Schalter nie Hand. UEBERNAHME_V1 (S3): nur ein
        Wert, der schon waehrend FREMD stand (last_changed <= g_fremd_zuletzt), einmal im ersten scharfen Lauf danach. Waehrend FREMD weder Hand
        noch Uebernahme. -> None, oder False wenn kein Kontakt lesbar ist"""
        KZ = zustand.setdefault('g_kontakte', {})
        self._unlesbar, self._pausiert = [], {}
        hm = self.hand_min()
        lesbar = 0
        nn, no = nicht_normal_kontakt(self.g), normal_kontakt(self.g)   # NORMAL_AN_V1: bisher nn 'on', no 'off'
        for k in self.kontakte():
            st = _state(self._werte, k['entity'])
            kz = KZ.setdefault(k['id'], {})
            if st not in ('on', 'off'):   # KONTAKT_EINZELN_V1
                self._unlesbar.append(k['id'])
                hin.append('%s: unlesbar (%s) -- bleibt unberuehrt, die anderen Kontakte folgen der Regel' % (k['id'], str(st)[:20]))
                continue
            lesbar += 1
            v, g = kz.get('verlangt'), kz.get('geschrieben')
            if v is not None and st == v and g != v:   # VERLANGT_V1: spaet bestaetigt
                self._bestaetigen_kontakt(kz, v, _zahl(kz.get('verlangt_wand')))
                g = v
                hin.append('%s: eigene Sendung %s bestaetigt (spaet)' % (k['id'], v))
            if self._fremd and g is not None and st != g:   # FREMD_REIN_V1: die HA-Regel hat gestellt -- der Wert ist nicht mehr unserer
                for x in ('geschrieben', 'verlangt', 'verlangt_wand', 'bis', 'lauf_start'):
                    kz.pop(x, None)
                g = None
            if waerme_bauart(self.g) and not self._fremd:   # ERSTER_LAUF_V1
                if getattr(self, 'automatik_aus', False):   # nur zusammenhaengende Laeufe zaehlen: nach einer Luecke beginnt die Zeit neu
                    zu = _zahl(kz.get('schatten_zuletzt'))
                    if _zahl(kz.get('schatten_seit')) is None or zu is None or t - zu > WAERME_LUECKE_S:
                        kz['schatten_seit'] = t
                    kz['schatten_zuletzt'] = t
                elif self.uebernahme:
                    ss, zu = _zahl(kz.pop('schatten_seit', None)), _zahl(kz.pop('schatten_zuletzt', None))
                    if (not kz.get('gefuehrt') and not (kz.get('hand_seit') and waerme_bauart(self.g) == 'raum')) or (ss is not None and zu is not None and zu - ss >= ERSTER_LAUF_S):
                        for x in ('hand_seit', 'hand', 'geschrieben', 'verlangt', 'verlangt_wand', 'bis', 'lauf_start'):
                            kz.pop(x, None)
                        v, g = None, None
                        if st == nn:
                            g = kz['geschrieben'] = st
                            kz['bis'] = t + self.ablauf_s()
                            hin.append('%s: Stand %s uebernommen (Steuerung eingeschaltet)' % (k['id'], st))
                    kz['gefuehrt'] = True
            if not self._fremd:
                lc = _t((self._werte.get(k['entity']) or {}).get('last_changed'))
                if (g is None and self.uebernahme and self._fz is not None and lc is not None and lc <= self._fz + 1.0
                        and not kz.get('hand_seit')):   # UEBERNAHME_V1
                    kz['geschrieben'] = st
                    if st == nn:   # NORMAL_AN_V1: der Ablauf gilt unserem Nicht-Normal-Wert
                        kz['bis'] = t + self.ablauf_s()
                    if st == 'on':
                        kz.setdefault('lauf_start', t)
                    hin.append('%s: Stand %s von der HA-Regel uebernommen' % (k['id'], st))
                    g = st
                elif st != g and (g is not None or st == nn) and not kz.get('hand_seit'):   # HAND_V1: Hand ist nur ein fremder Nicht-Normal-Wert ('on'; NORMAL_AN_V1: 'off')
                    if v is not None and st != v:
                        hin.append('%s: Befehl %s noch nicht angekommen' % (k['id'], v))
                    bis_ = _zahl(kz.get('bis'))
                    if g == 'on' and st == no == 'off' and not ist_einmal(self.g) and nachladbar(self.g):   # NACHLADEN_V1
                        self._selbst_aus(kz, lc, hin, k['id'])
                    for x in ('geschrieben', 'verlangt', 'verlangt_wand', 'bis', 'lauf_start'):
                        kz.pop(x, None)
                    if (g == nn and st == no and hm is not None and waerme_bauart(self.g)   # STROMHEIZUNG_V1: jemand hat unser Heizen/Sperren zurueckgenommen -- das gilt hand_min
                            and bis_ is not None and t <= bis_ - self.ablauf_s() + WAERME_LUECKE_S):   # sonst schaltete die App nach einer Minute zurueck; nach einer Laufluecke nicht
                        kz['hand_seit'], kz['hand'] = t, '%s steht auf %s, zuletzt geschrieben %s' % (k['entity'], st, g)
                    elif st == nn:   # HAND_KONTAKT_V1
                        kz['hand_seit'], kz['hand'] = t, '%s steht auf %s, zuletzt geschrieben %s' % (k['entity'], st, g)
                    elif no == 'on':   # NORMAL_AN_V1: fremdes An (Normalwert) -- keine Hand; EINMAL_V1 zaehlt es als Start (fremd_an)
                        kz['geschrieben'] = 'on'
                        kz['fremd_an'] = t
                        hin.append('%s: fremdes An (Normalwert) -- keine Hand' % k['id'])
                    else:   # fremdes Aus (Normal, z. B. Auto-Off im Shelly): keine Hand, die Regel entscheidet weiter
                        kz['geschrieben'] = 'off'
                        hin.append('%s: fremdes Aus (Normalwert) -- keine Hand' % k['id'])
            if kz.get('hand_seit'):   # HAND_KONTAKT_V1: nur dieser Kontakt ruht
                hs = _zahl(kz['hand_seit']) or t
                vorbei = (st == no) if hm is None else (t >= hs + hm * 60.0)
                if vorbei:
                    hin.append('%s: Hand vorbei' % k['id'])
                    kz.pop('hand_seit', None)
                    kz.pop('hand', None)
                    if st == nn and self.uebernahme and (waerme_bauart(self.g) or bezug_zaehlt(((self.g.get('woraus') or {}).get('gern') or {}).get('ueberschuss'))):   # HAND_ENDE_V1 (V12, Zweitpruefer): was noch
                        kz['geschrieben'], kz['bis'] = st, t + self.ablauf_s()   # laeuft, gilt ab jetzt als unseres -- sonst waere derselbe Wert im naechsten Lauf wieder Hand
                        kz.setdefault('lauf_start', hs)
                else:
                    self._pausiert[k['id']] = kz.get('hand') or 'Hand'
                    hin.append('%s: Hand -- ruht %s' % (k['id'], 'bis er wieder aus ist' if hm is None else 'bis %s' % dt.datetime.fromtimestamp(hs + hm * 60.0).strftime('%H:%M')))
            if st == 'off':   # TAKT_SCHUTZ_V1
                kz.pop('lauf_start', None)
                if _zahl(kz.get('aus_seit')) is None:
                    kz['aus_seit'] = _t((self._werte.get(k['entity']) or {}).get('last_changed')) or t
            else:
                kz.pop('aus_seit', None)
            if self._fremd:   # FREMD_REIN_V1: kein Herzschlag-Ablauf, solange die HA-Regel stellt
                pass
            elif kz.get('geschrieben') == nn and st == nn:   # HERZSCHLAG_V1 (NORMAL_AN_V1: unser Nicht-Normal-Wert)
                b = _zahl(kz.get('bis'))
                M_ = zustand.get('g_einmal') if ist_einmal(self.g) and isinstance(zustand.get('g_einmal'), dict) else {}
                spaet_ = M_.get('phase') == 'wartet' and t >= (_zahl(M_.get('fertig_bis')) or math.inf)   # WARTET_LUECKE_V1: haelt sie noch nach ihrer Frist, kam die Regel nicht dran
                if (b is not None and b >= t and not spaet_) or self._wartet_einmal(zustand):
                    kz['bis'] = t + self.ablauf_s()
                else:
                    self._abgelaufen.append(k['id'])
            else:
                kz.pop('bis', None)
        return None if lesbar else False

    def _lesen_zahl(self, zustand, t, hin):
        sch = self.g['schalten']
        ist = _zahl(_roh(self._werte, sch.get('entity')))
        if ist is None:
            return False
        zz = zustand.setdefault('g_zahl', {})
        pb = os.path.join(self.ablage, BASIS_DATEI) if self.ablage else None
        if zz.get('basis') is None and pb and not os.path.islink(pb):   # Basis aus der Ablage nach Zustandsverlust (BASIS_ABLAGE_V1: eigene Fassung, im Bereich)
            ab, _g = rahmen.json_lesen(pb)
            lo_, hi_ = zahl_bereich(sch, self._werte.get(sch.get('entity')))
            if (isinstance(ab, dict) and ab.get('fassung') == BASIS_FASSUNG and _zahl(ab.get('basis')) is not None and lo_ is not None and hi_ is not None
                    and lo_ <= _zahl(ab['basis']) <= hi_):
                zz['basis'] = _zahl(ab['basis'])
                if _zahl(ab.get('geschrieben')) is not None:
                    zz['geschrieben'] = _zahl(ab['geschrieben'])
                hin.append('Basis %s aus %s uebernommen' % (zz['basis'], BASIS_DATEI))
        # ===== UEBERGABE_UNBERUEHRT_V1 (Nachsicht R1): steht nach FREMD noch unser geschriebener Wert, bleiben die Merker =====
        g0 = _zahl(zz.get('geschrieben'))
        unberuehrt = g0 is not None and abs(ist - g0) <= TOL
        if not self._fremd and self.uebernahme and self._fz is not None and unberuehrt:
            hin.append('Uebergabe von der HA-Regel: der Wert %s ist noch unserer -- Merker bleiben (Basis %s)' % (ist, zz.get('basis')))
        if not self._fremd and self.uebernahme and self._fz is not None and not unberuehrt:   # UEBERGABE_ZAHL_V1 (S4): nach FREMD ist der Wunsch die Basis
            for x in [x for x in zz if x != 'vorheizen']:
                zz.pop(x, None)
            self._ablage_sync(zz)
            hin.append('Uebergabe von der HA-Regel: der Wert %s ist die Basis (Merker vergessen)' % ist)
        v = zz.get('verlangt') if isinstance(zz.get('verlangt'), dict) else None
        vw, g = _zahl((v or {}).get('wert')), _zahl(zz.get('geschrieben'))
        if vw is not None and abs(ist - vw) <= TOL and (g is None or abs(g - vw) > TOL):
            self._bestaetigen_zahl(zz, vw, bool(v.get('basis_neu')), _zahl(v.get('wand')))
            g, vw = vw, None
            hin.append('eigene Sendung bestaetigt (spaet)')
        hand = None
        if self._fremd and g is not None and abs(ist - g) > TOL and not (vw is not None and abs(ist - vw) <= TOL):   # FREMD_REIN_V1
            for x in [x for x in zz if x != 'vorheizen']:
                zz.pop(x, None)
            self._ablage_sync(zz)
            g = None
            hin.append('FREMD: die HA-Regel hat den Wert gestellt -- eigene Merker vergessen')
        if g is not None and abs(ist - g) > TOL and not self._fremd:   # waehrend FREMD keine Hand (die HA-Regel stellt)
            ang = _zahl(zz.get('angehoben'))
            if zz.get('rueck') is not None and ang is not None and abs(ist - ang) <= TOL:
                hin.append('Rueck-Sync: steht wieder auf %s -- zurueck auf die Basis folgt' % ist)
            elif vw is not None and abs(ist - vw) <= TOL:
                pass
            else:
                text = 'Wert steht auf %s, zuletzt geschrieben %s' % (ist, g)
                for x in ('geschrieben', 'verlangt', 'bis', 'angehoben'):
                    zz.pop(x, None)
                if self.hand_min() is None:   # bis zum Normalzustand (die Regel pausiert)
                    zz['hand'] = text
                else:
                    hand = text
                    for x in ('basis', 'rueck'):
                        zz.pop(x, None)
        b_ = _zahl(zz.get('basis'))
        g_ = _zahl(zz.get('geschrieben'))
        if not self._fremd and b_ is not None and g_ is not None and abs(ist - g_) <= TOL and abs(g_ - b_) > TOL:   # HERZSCHLAG_V1
            bis = _zahl(zz.get('bis'))
            if bis is not None and bis >= t:
                zz['bis'] = t + self.ablauf_s()
            else:
                self._abgelaufen.append('wert')
        return hand

    def _bestaetigen_kontakt(self, kz, ziel, wand=None):
        t = self.uhr()
        kz['geschrieben'] = ziel
        kz.pop('verlangt', None)
        nan_ = normal_an(self.g)   # NORMAL_AN_V1: der Ablauf gilt unserem Nicht-Normal-Wert ('off'); Lauf und Pause bleiben physikalisch
        if ziel == 'on':
            if nan_:
                kz.pop('bis', None)
            else:
                kz['bis'] = (t if wand is None else min(t, wand)) + self.ablauf_s()
            kz['lauf_start'] = wand if wand is not None else t
            kz.pop('aus_seit', None)
            tag = _hhmm_lokal(t)[1]
            s = kz.get('starts') if isinstance(kz.get('starts'), list) and kz['starts'][:1] == [tag] else [tag, 0]
            kz['starts'] = [tag, s[1] + 1]
        else:
            if nan_:
                kz['bis'] = (t if wand is None else min(t, wand)) + self.ablauf_s()
            else:
                kz.pop('bis', None)
            kz.pop('lauf_start', None)
            kz['aus_seit'] = t
        kz.pop('verlangt_wand', None)

    def _bestaetigen_zahl(self, zz, ziel, basis_neu=False, wand=None):
        t = self.uhr()
        b = _zahl(zz.get('basis'))
        zz['geschrieben'] = ziel
        zz.pop('verlangt', None)
        if basis_neu:
            for k in ('basis', 'rueck', 'bis', 'angehoben'):
                zz.pop(k, None)
        elif b is not None and abs(ziel - b) <= TOL:   # zurueck auf der Basis
            zz.pop('bis', None)
            if self.g['schalten'].get('bestaetige'):
                zz['rueck'] = ziel
            else:
                for k in ('basis', 'rueck', 'angehoben'):
                    zz.pop(k, None)
        else:
            zz['angehoben'] = ziel
            zz['bis'] = (t if wand is None else min(t, wand)) + self.ablauf_s()
            zz.pop('rueck', None)

    def _ablage_sync(self, zz):
        if not self.ablage:
            return
        p = os.path.join(self.ablage, BASIS_DATEI)
        if _zahl(zz.get('basis')) is not None:
            rahmen.atomar(p, {'fassung': BASIS_FASSUNG, 'basis': zz['basis'], 'geschrieben': zz.get('geschrieben')})
        elif os.path.exists(p):
            os.remove(p)

    def pruefe(self, wort, zusatz):
        if wort not in self.faehigkeiten()['woerter']:
            return 'Wort %s kennt das Geraet nicht' % wort
        return None

    def _probe_zeile(self, soll):   # PROBE_V1: die Probe als Absicht-Zeile mit Wort 'probe' (nur im Geraet, nie in der Absicht-Datei)
        P = self.probe
        if not (PROBE and isinstance(P, dict) and P.get('aktiv')) or P.get('abgelehnt') or self._probe_darf or self._fremd:
            return None
        if P.get('art') not in ('schalter', 'zahl') or P.get('art') != probe_art(self.g):
            return None
        zus = {'trotz_sperre': P.get('trotz_sperre') is True}
        if P['art'] == 'schalter':
            zus['stufe'] = P.get('stufe')
        else:
            zus['delta'] = P.get('delta')
        szus = (soll or {}).get('stellweg_zusatz') if isinstance(soll, dict) and soll.get('quelle') == 'Absicht' else None
        return {'ab': P.get('seit'), 'bis': P.get('bis'), 'wort': 'probe', 'zusatz': zus, 'grund': 'Probe (%s)' % str(P.get('von') or '?')[:40],
                'stellweg_zusatz': dict(szus or {})}

    def _wartet_einmal(self, zustand):
        """WARTET_LUECKE_V1: haelt die App ein angemeldetes Geraet an der Steckdose zurueck, das noch auf seinen Start wartet, ist eine Luecke (App oder Home Assistant wird
        getauscht) kein Grund, es loszulassen: die Frist prueft die Regel gleich danach selbst."""
        M, t = zustand.get('g_einmal'), self._jetzt or self.uhr()
        if not ist_einmal(self.g) or not isinstance(M, dict) or M.get('phase') != 'wartet' or t >= (_zahl(M.get('fertig_bis')) or 0.0):
            return False
        a = (self.umfeld or {}).get('anmeldung') if isinstance(self.umfeld, dict) else None
        if not isinstance(a, dict) and POPUP:   # im Geraete-Popup angemeldet; gleich nach einem Neustart von Home Assistant ist es kurz nicht lesbar
            if popup_unlesbar(self.g, self._werte):
                return True
            a = popup_anmeldung(self.g, self._werte, t, zustand)
        return isinstance(a, dict) and M.get('seit') == a.get('seit')

    def absicht_zeile(self, soll):
        pz = self._probe_zeile(soll) if PROBE else None   # PROBE_V1
        if pz is not None:
            return pz
        if not soll or soll.get('quelle') != 'Absicht':
            return None
        return {'ab': soll.get('ab'), 'bis': soll.get('bis'), 'wort': soll.get('wort'), 'zusatz': dict(soll.get('zusatz') or {}),
                'grund': soll.get('grund'), 'stellweg_zusatz': dict(soll.get('stellweg_zusatz') or {})}

    # --- ANSCHLUSS_LAST_V1 (Regel und Abstimmung mit den anderen Lasten: basis/anschluss.py) ---
    def _nenn_w(self, ids, t):
        """Nennleistung dieser Kontakte in W; ohne Angabe 0 (dann zaehlt nur, was der Zaehler zeigt)"""
        K, w, r = [k['id'] for k in self.kontakte()], (self.g.get('leistung') or {}).get('w'), 0.0
        if isinstance(w, list):
            return sum(_zahl(w[i]) or 0.0 for i, k in enumerate(K) if k in ids and i < len(w))
        try:
            r = verweis(w, self._werte, t) or 0.0
        except _Fehler:
            pass
        return r * len([k for k in K if k in ids]) / max(1, len(K))

    def _start_w(self, ids, t):
        return self._nenn_w(ids, t)

    def _anschluss_regel(self, E, zustand):
        """Zieht das Haus mehr als am Hausanschluss erlaubt, geht das Geraet aus, wenn es an der Reihe ist; ein Start wartet, bis er hineinpasst. Eine laufende Maschine
        im Haushalt haelt die App nie an; ihr Start wartet hoechstens bis zur Frist. Die Probe des Menschen und der Not-Aus gehen vor."""
        from basis import anschluss
        A, so = self.anschluss, E.get('soll')
        if not A or not self.ablage or self.art() == 'zahl' or E.get('fehler') or 'probe' in (E.get('teile') or {}) or self._motor or not isinstance(so, dict):
            return E
        t, einmal, ordner = self._jetzt or self.uhr(), EINMAL and ist_einmal(self.g), os.path.dirname(self.ablage)
        M = zustand.get('g_einmal') if einmal and isinstance(zustand.get('g_einmal'), dict) else {}
        an = [k['id'] for k in self.kontakte() if _state(self._werte, k['entity']) == 'on']
        if einmal:
            beginnt = M.get('phase') == 'laeuft' and abs(t - (_zahl(M.get('start')) or 0.0)) < 1.0 and not M.get('hand')   # dieser Lauf wuerde starten
            an = [k['id'] for k in self.kontakte()] if M.get('phase') == 'laeuft' and not beginnt else []
        w = 0.0 if not an else eigen_w(self.g, self._werte, t)
        P = _verweise(self.g, self._werte, t)
        fest = not einmal and any(_mindestlauf_bis(E.get('zustand') or {}, k, t, P) is not None for k in an)
        u = anschluss.last_urteil(ordner, os.path.basename(self.ablage), anschluss.RANG_HEIZUNG if waerme_bauart(self.g) else anschluss.RANG_GERAET, t, A['max_kw'], A['netz_w'],
                                  bool(an) and w > 0, w, not einmal and any(k not in self._pausiert for k in an), fest, A.get('akku_w'))
        text, will = None, []
        if einmal:
            if beginnt:
                w = self._start_w(list(so), t) or HAUSHALT_W
                text = None if M.get('frist') else anschluss.last_passt(u, w)
                if text:   # sie wartet weiter
                    M['phase'] = 'wartet'
                    M.pop('start', None)
                    if isinstance((E.get('teile') or {}).get('einmal'), dict):
                        E['teile']['einmal'].update(phase='wartet', start=None)
                    so = dict((k, 'off') for k in so)
                else:
                    anschluss.last_start(ordner, os.path.basename(self.ablage), t, w)
        elif u['ab']:
            text, will = u['text'], sorted(k for k in so if so[k] == 'on')[:1]
            so = dict((k, 'off') for k in so)
        else:
            neu = [k for k in so if so[k] == 'on' and k not in an and k not in self._pausiert]
            so = dict(so)
            while neu and anschluss.last_passt(u, self._start_w(neu, t)):
                text = anschluss.last_passt(u, self._start_w(neu, t))
                will = neu[:1]
                so[neu.pop()] = 'off'
            if neu:
                anschluss.last_start(ordner, os.path.basename(self.ablage), t, w + self._start_w(neu, t))
        if text is None:
            return E
        n = sum(1 for v in so.values() if v == 'on')
        if n == 0 and will:   # es wartet: was unwichtiger ist, macht ihm Platz
            anschluss.last_will(ordner, os.path.basename(self.ablage), t, self._start_w(will, t))
        E['soll'], E['stufe'], E['grund'] = so, n, text if n == 0 else '%s; %s' % (E['grund'], text)
        teile = E.setdefault('teile', {})
        teile['anschluss'] = {'frei_w': None if u['frei_w'] is None else round(u['frei_w']), 'ab': u['ab']}
        if n == 0:
            teile.update(steht='Sperre')   # ANSCHLUSS_LAST_V1: es kann gerade nicht laufen und haelt den anderen nichts frei
        return E

    def entscheiden(self, soll, zustand):
        E = entscheide(self.g, self._werte, self.absicht_zeile(soll), zustand, dt.datetime.fromtimestamp(self._jetzt or self.uhr(), dt.timezone.utc), self.umfeld)
        for k, v in E['zustand'].items():
            if k.startswith('g_') and k != 'g_kontakte':
                zustand[k] = v
        if EINMAL and 'g_einmal' in zustand and 'g_einmal' not in E['zustand']:   # EINMAL_V1: ohne Anmeldung vergisst die Regel den Merker
            zustand.pop('g_einmal', None)
        E = self._anschluss_regel(E, zustand) if self.anschluss else E   # ANSCHLUSS_LAST_V1
        # Schutz am Ende: Motor-Stopp, Herzschlag vorbei, Zeilen-Sperre -> nur der Normalzustand (nur zum Harmlosen hin)
        grund = None
        if self._motor:
            grund = '%s -- nur der Normalzustand' % self._motor
        elif self._abgelaufen:
            grund = 'Herzschlag: Ablauf vorbei (Laufluecke) -- zurueck auf den Normalzustand'
            if self._zeile is not None and _weicht_ab(self.g, E):   # HERZSCHLAG_V1 Zeilen-Sperre: dieselbe Zeile stellt danach nicht wieder
                zustand['g_sperr_zeile'] = self._zeile
        elif self._zeile is not None and self._zeile == zustand.get('g_sperr_zeile') and _weicht_ab(self.g, E):
            grund = 'die Zeile ab %s hat der Ablauf schon beendet -- kein neuer Wert aus derselben Zeile' % self._zeile
        fehl_ = bool(E.get('fehler')) and 'probe' not in (E.get('teile') or {}) and self._laedt_ohne_app()
        if not fehl_:
            zustand.pop('g_ruhe_fehl', None)
        if fehl_:   # RUHE_AUSFALL_V1: die Regel rechnet nicht -- erst bleibt, was steht (ein Fuehler fehlt oft nur eine Minute), dann laedt sie
            jz_ = self._jetzt or self.uhr()
            E['stufe'] = 1 if jz_ - zustand.setdefault('g_ruhe_fehl', jz_) >= RUHE_AUSFALL_S or _state(self._werte, self._entity()) != self.ha.sch.get('normal') else 0
            for i_, k in enumerate(self.kontakte()):
                E['soll'][k['id']] = 'on' if i_ < E['stufe'] else 'off'
        elif grund and self._laedt_ohne_app():   # RUHE_AUSFALL_V1: ihr Normalzustand heizt nicht -- ohne App laedt sie, nur hoehere Stufen gehen zurueck
            ids = [k['id'] for k in self.kontakte()]
            E['soll'], E['stufe'] = dict((x, E['soll'].get(x) if x == ids[0] else 'off') for x in ids), min(E['stufe'], 1)
        elif grund and _weicht_ab(self.g, E):   # NORMAL_AN_V1: nur zum Normalzustand hin (bisher: stufe > 0)
            N = _normal_ergebnis(self.g, grund, E['zustand'], E['teile'])
            if self.art() == 'zahl':
                N['soll'] = {'wert': _zahl((zustand.get('g_zahl') or {}).get('basis'))}
            N['zustand'] = E['zustand']
            E = N
        self._E = E
        return E

    def abweichung(self, soll, ist, zustand):
        E = self.entscheiden(soll, zustand)
        self._diff = []
        if self.art() == 'zahl':
            w = E['soll'].get('wert')
            ist_w = _zahl(_state(self._werte, self.g['schalten'].get('entity')))
            if w is not None and ist_w is not None and abs(w - ist_w) > TOL:
                self._diff = [(self.g['schalten']['entity'], w)]
        else:
            for k in self.kontakte():
                z_ = E['soll'].get(k['id'])
                if k['id'] in self._unlesbar or k['id'] in self._pausiert:   # KONTAKT_EINZELN_V1 / HAND_KONTAKT_V1
                    continue
                if z_ in ('on', 'off') and _state(self._werte, k['entity']) != z_:
                    self._diff.append((k['entity'], z_, k['id']))
            if self._pausiert or self._unlesbar:
                E['grund'] = '%s%s%s' % (E['grund'], ''.join('; %s: Hand ruht' % x for x in sorted(self._pausiert)),
                                         ''.join('; %s: unlesbar' % x for x in self._unlesbar))
        self._ablage_sync(zustand.get('g_zahl') or {})
        self._laden = self._nachladen(E, zustand)
        return bool(self._diff or self._laden)

    # --- GERAET_ANGESAGT_V1 ---
    def _neu_gestellt(self, zustand):
        """-> [(Eintrag aus _diff, entity, Wert, Grundwert|None)]: was jetzt aus dem Normalzustand heraus gestellt wird, und (WERT_ANGESAGT_V1) ein anderer
        Wert an einer Entity, die schon auf einem Wert von uns steht. Zurueck in den Normalzustand steht nie dabei."""
        if self.art() == 'zahl':
            zz = zustand.get('g_zahl') or {}
            d_ = self._diff[0]
            b = _zahl(zz.get('basis'))
            b = _zahl(_state(self._werte, d_[0])) if b is None else b
            neu = not ((self._E or {}).get('teile') or {}).get('basis_neu') and b is not None and abs(d_[1] - b) > TOL and (WERT_ANGESAGT or not self._unsere_nicht_normal(zustand))
            return [(d_, d_[0], d_[1], b)] if neu else []
        nn = nicht_normal_kontakt(self.g)
        return [(d_, d_[0], nn, None) for d_ in self._diff if d_[1] == nn]

    def _wartet_nie(self, zustand):
        """WERT_ANGESAGT_V1: geht dieser Wechsel hinaus, ohne auf die Integration zu warten (angesagt wird er im selben Lauf trotzdem)?"""
        return False

    def _ansage_halten(self, N):
        """nimmt aus _diff, was noch warten muss -> geht trotzdem etwas hinaus?"""
        weg = [n[0] for n in N]
        self._diff = [d_ for d_ in self._diff if d_ not in weg]
        return bool(self._diff)

    def ansagen(self, zustand, vor=None):
        """GERAET_ANGESAGT_V1: ruft der Rahmen vor dem Schreiben -> (Grund, warum gewartet wird, oder None; geht trotzdem etwas hinaus?).
        vor: die Ansagen des Laufs davor."""
        self._angesagt, self._ansage_wartet = {}, False
        P = self.probe if isinstance(self.probe, dict) and self.probe.get('aktiv') and not self.probe.get('abgelehnt') and not self._probe_darf else None
        N = self._neu_gestellt(zustand) if ANSAGE and self.ablage and P is None and not ist_einmal(self.g) else []   # die Probe und ein angemeldetes Programm warten nicht
        t, tr = self.uhr(), os.path.dirname(self.ablage or '')
        if N:
            from basis import treiber_evcc as ev_
            if not ev_.waechter_frisch(tr, t)[0]:   # kein Schutz da, auf den es sich zu warten lohnt
                N = []
        if not N:
            return None, True
        A, B = vor if isinstance(vor, dict) else {}, {}
        for _d, e, w, _b in N:
            a = A.get(e)
            if isinstance(a, dict) and a.get('seit') is None and a.get('raus'):   # WERT_ANGESAGT_V1: der angesagte Wert ging hinaus, und danach war Ruhe -- die Hoechstdauer beginnt neu
                a = None
            if isinstance(a, dict) and a.get('seit') is None and t - (_zahl(a.get('zuletzt')) or 0.0) <= ANSAGE_ALT_S:   # der Lauf dazwischen sagte nichts an
                a = {'erst': a.get('erst'), 'seit': t, 'zuletzt': t, 'wert': w}
            if not (isinstance(a, dict) and all(_zahl(a.get(x)) is not None for x in ('erst', 'seit', 'zuletzt')) and a['erst'] <= a['seit'] <= a['zuletzt'] <= t and t - a['zuletzt'] <= ANSAGE_ALT_S):
                a = {'erst': t, 'seit': t, 'wert': w}
            elif a.get('wert') != w and not isinstance(self, LeistungTeil) and e not in (getattr(self, 'folgt', None) or []):   # eine Leistung, die jede Minute folgt, stellt der Schutz von jedem Wert zurueck
                a = dict(a, seit=t, wert=w)
            B[e] = dict(a, zuletzt=t)
        zustand['g_ansage'] = B
        self._angesagt = dict((e, (w, b)) for _d, e, w, b in N)
        s_ = ev_.waechter_stand(tr)
        offen = [] if self._wartet_nie(zustand) else [n for n in N if t - B[n[1]]['erst'] < ANSAGE_MAX_S and not (s_ is not None and s_ >= B[n[1]]['seit'] + ANSAGE_NACH_S)]
        if not offen:
            for n in N:
                B[n[1]]['raus'] = True
            return None, True
        self._ansage_wartet = True
        self._ansage_text = ANSAGE_WERT if self._unsere_nicht_normal(zustand) else ANSAGE_GRUND   # ANSAGE_TEXT_V1
        return self._ansage_text, self._ansage_halten(offen)

    def schreiben(self, soll, ist, zustand):
        gesendet = []
        if self.art() == 'zahl':
            zz = zustand.setdefault('g_zahl', {})
            eid, w = self._diff[0]
            ist_w = _zahl(_state(self._werte, eid))
            bn = bool((self._E or {}).get('teile', {}).get('basis_neu'))
            if zz.get('basis') is None and not bn and ist_w is not None:
                zz['basis'] = ist_w   # die Basis: der Wert vor der ersten eigenen Aenderung
                self._ablage_sync(zz)
            zz['verlangt'] = {'wert': w, 'wand': self.uhr(), 'basis_neu': bn}
            self.speichern()
            self._dienst(eid, w, gesendet)
        else:
            KZ = zustand.setdefault('g_kontakte', {})
            for eid, z_, kid in self._diff:
                kz = KZ.setdefault(kid, {})
                kz['verlangt'], kz['verlangt_wand'] = z_, self.uhr()
                self.speichern()
                self._dienst(eid, z_, gesendet)
            for eid, kid in self._laden:   # NACHLADEN_V1: kein neuer Start, nur der Zaehler im Geraet
                if ((self.ha.zustand(eid) or {}).get('state')) != 'on':   # eben hat es jemand ausgeschaltet
                    continue
                self._dienst(eid, 'on', gesendet)
                KZ[kid]['selbst']['geladen'] = self.uhr()
        return {'ok': True, 'gesendet': gesendet}

    def zuruecklesen(self, soll, zustand):
        t0 = self.mono()
        offen = list(self._diff)
        while offen:
            self._frist()
            rest = []
            for d_ in offen:
                z = self.ha.zustand(d_[0])
                st = z.get('state') if isinstance(z, dict) else None
                gut = (_zahl(st) is not None and abs(_zahl(st) - d_[1]) <= TOL) if self.art() == 'zahl' else st == d_[1]
                if gut:
                    if self.art() == 'zahl':
                        zz = zustand.setdefault('g_zahl', {})
                        v = zz.get('verlangt') or {}
                        self._bestaetigen_zahl(zz, d_[1], bool(v.get('basis_neu')), _zahl(v.get('wand')))
                        self._ablage_sync(zz)
                    else:
                        self._bestaetigen_kontakt(zustand.setdefault('g_kontakte', {}).setdefault(d_[2], {}), d_[1],
                                                  _zahl((zustand['g_kontakte'][d_[2]]).get('verlangt_wand')))
                else:
                    rest.append(d_)
            offen = rest
            if offen and self.mono() - t0 >= ZURUECK_WARTE_S:
                return {'ok': False, 'fehler': '%s nach %.0f s nicht auf dem Soll -- wird wiederholt' % (', '.join(x[0] for x in offen), self.mono() - t0)}
            if offen:
                self._warte(0.5)
        return {'ok': True, 'hinweise': ['bestaetigt nach %.1f s' % (self.mono() - t0)]}

    def _unsere_nicht_normal(self, zustand):
        """-> [(entity, ziel_normal, kid|None)] unserer stehenden Nicht-Normal-Werte (fuer Nachsorge und Beenden)"""
        r = []
        if self.art() == 'zahl':
            zz = zustand.get('g_zahl') or {}
            b, g = _zahl(zz.get('basis')), _zahl(zz.get('geschrieben'))
            eid = self.g['schalten'].get('entity')
            ist = _zahl(_state(self._werte, eid)) if self._werte else None
            if b is not None and g is not None and ist is not None and abs(ist - g) <= TOL and abs(g - b) > TOL:
                r.append((eid, b, None))
        else:
            nn, no = nicht_normal_kontakt(self.g), normal_kontakt(self.g)   # NORMAL_AN_V1
            for k in self.kontakte():
                kz = (zustand.get('g_kontakte') or {}).get(k['id']) or {}
                if kz.get('geschrieben') == nn and _state(self._werte, k['entity']) == nn:
                    r.append((k['entity'], no, k['id']))
        return r

    def _laedt_ohne_app(self):   # RUHE_AUSFALL_V1: nur ein Geraet mit Betriebsarten kann so sein
        return False

    def _ohne_app(self, liste):
        """RUHE_AUSFALL_V1: liste aus _unsere_nicht_normal -> was beim Ausfall zurueckgeht; ihre erste Stufe bleibt stehen, wenn sie sonst gar nicht heizt"""
        return [x for x in liste if x[2] != self.kontakte()[0]['id']] if self._laedt_ohne_app() else liste

    def _nur_technisch(self, erg, z):
        """RUHE_AUSFALL_V1: die App fuehrte dieses Geraet zuletzt (g_ruhe_t), darf gerade nicht stellen, und kein Mensch wollte das -- das zaehlt wie ihr Ausfall"""
        return bool(self._laedt_ohne_app() and erg.get('betrieb') != 'scharf' and _zahl(z.get('g_ruhe_t')) is not None and z.get('g_ruhe_e') == self._entity() and (erg.get('sperre') or {}).get('steller_passt')
                    and not getattr(self, 'mensch_aus', True))

    def _normal_stellen(self, zustand, liste, grund):
        gesendet, ok = [], True
        for eid, ziel, kid in liste:
            if kid is not None:
                kz = zustand.setdefault('g_kontakte', {}).setdefault(kid, {})
                ls = _zahl(kz.get('lauf_start'))
                ml = (_zahl((self.g.get('schutz') or {}).get('min_lauf_min')) or 0.0) * 60.0
                if ls is not None and self.uhr() < ls + ml:
                    continue   # Mindestlauf haelt (wie treiber_entity)
                kz['verlangt'], kz['verlangt_wand'] = ziel, self.uhr()
            else:
                zustand.setdefault('g_zahl', {})['verlangt'] = {'wert': ziel, 'wand': self.uhr()}
            self._dienst(eid, ziel, gesendet)
        self._diff = [(e, z_, k) if k is not None else (e, z_) for e, z_, k in liste]
        r = self.zuruecklesen(None, zustand) if gesendet else {'ok': True}
        ok = r.get('ok')
        return ok, gesendet

    def nachsorge(self, name, erg, d, ordner, rueckzug=False):
        """Schutz nach der Kette, nur in die harmlose Richtung und nur fuer EIGENE, bestaetigte, noch stehende Nicht-Normal-Werte (Schalter nach
        dem Mindestlauf):
        A HERZSCHLAG_V1/MOTOR_STOPP_V1 -- der Lauf darf stellen (Dreifach-Sperre + nicht_scharf + scharf.json), die Kette endete nicht mit OK und
          der Ablauf ist vorbei oder der Motor steht: Normalwert (Zeilen-Sperre nach dem Ablauf).
        B RUECKZUG_V1 -- der Lauf darf NICHT mehr stellen (Marker fehlt, scharf.json nicht true, Not-Aus, nicht_scharf, Steller nicht ha_profil;
          ein abgelaufener Test nimmt der App den Marker), der Aufruf traegt --scharf oder --rueckzug: EINMAL zurueck auf den Normalwert, dann
          vergessen (Kanal 'RUECKZUG: ...'). Ohne --scharf und ohne --rueckzug: Schatten wie bisher.
        FREMD_REIN_V1 (Nachsicht N1): bei angeschalteter HA-Regel nie -- das Geraet gehoert dann ihr (der Umschalter zieht vorher zurueck).
        RUECKZUG_KARENZ_V1 (N6): der Rueckzug erst, wenn 'darf nicht stellen' seit RUECKZUG_KARENZ_S ununterbrochen gilt (g_darf_nicht_seit);
        sofort bei Not-Aus, scharf.json-Eintrag false und Steller nicht ha_profil. RUECKZUG_WIEDERHOLT_V1 (N5): ein gesendeter, nicht bestaetigter
        Normalwert bleibt eigener Merker und wird im naechsten Lauf wiederholt; vergessen erst nach der Bestaetigung. -> erg"""
        st_ = str(erg.get('status'))
        sp_ = erg.get('sperre') or {}
        darf = erg.get('betrieb') == 'scharf'
        if not self._ok or not sp_ or self._fremd:   # FREMD_REIN_V1
            return erg
        zp0 = os.path.join(d, 'zustand.json')
        z0, _g = rahmen.json_lesen(zp0)
        z0 = z0 if isinstance(z0, dict) else {}
        if darf:   # RUECKZUG_KARENZ_V1: die Uhr laeuft nur, solange 'darf nicht' ununterbrochen gilt
            if z0.pop('g_darf_nicht_seit', None) is not None:
                rahmen.atomar(zp0, z0)
        elif _zahl(z0.get('g_darf_nicht_seit')) is None:
            z0['g_darf_nicht_seit'] = self._jetzt or self.uhr()
            rahmen.atomar(zp0, z0)
        if self._nur_technisch(erg, z0):   # RUHE_AUSFALL_V1: "off" hiesse kaltes Wasser -- was laedt, laedt weiter; steht sie auf "off", stellt Home Assistant sie nach zehn Minuten
            return erg
        if not darf and z0.pop('g_ruhe_t', None) is not None:   # ein Mensch hat sie ausgeschaltet: ab hier gilt seine Betriebsart
            rahmen.atomar(zp0, z0)
        if darf:
            if st_.startswith('OK'):
                return erg
            if self._motor:
                fall, grund, sperr = 'SCHUTZ', 'Motor-Stopp: %s' % self._motor, False
            elif self._abgelaufen:
                fall, grund, sperr = 'SCHUTZ', 'Herzschlag: Ablauf vorbei', True
            elif waerme_bauart(self.g) == 'raum' and st_.startswith('ABGELEHNT'):   # STROMHEIZUNG_V1: ohne Regel darf keine Heizung an bleiben
                fall, grund, sperr = 'SCHUTZ', 'Plan nicht lesbar', False
            else:
                return erg
        elif sp_.get('scharf_aufruf') or rueckzug:   # RUECKZUG_V1
            gr = [x for x, b in (('Marker fehlt', not sp_.get('marker')), ('Steller ist %s' % erg.get('steller'), not sp_.get('steller_passt')),
                                 ('nicht scharf: %s' % sp_.get('nicht_scharf'), sp_.get('nicht_scharf')), ('Aufruf ohne --scharf', not sp_.get('scharf_aufruf'))) if b]
            fall, grund, sperr = 'RUECKZUG', ', '.join(gr) or 'darf nicht stellen', False
            seit = _zahl(z0.get('g_darf_nicht_seit')) or (self._jetzt or self.uhr())
            sofort = getattr(self, 'motor_sofort', False) or not sp_.get('steller_passt')
            if not sofort and (self._jetzt or self.uhr()) - seit < RUECKZUG_KARENZ_S:   # RUECKZUG_KARENZ_V1
                if self._unsere_nicht_normal(z0):
                    erg['meldungen'].append('RUECKZUG wartet (%s): erst nach %.0f s ununterbrochen' % (grund, RUECKZUG_KARENZ_S))
                    if st_.startswith('OK'):   # RUECKZUG_STATUS_V1 (Nachsicht R4): kein 'OK: Normalzustand', solange unser Wert noch steht
                        erg['status'] = 'RUECKZUG wartet: %s, noch %.0f s' % (grund, RUECKZUG_KARENZ_S - ((self._jetzt or self.uhr()) - seit))
                return erg
        else:
            return erg
        sp = rahmen.Sperre(os.path.join(ordner, 'sperre_%s.lock' % rahmen._sauber_name(self.sperre_name)))
        if not sp.nehmen():
            erg['status'] = 'FEHLER: %s (%s): Geraete-Sperre %s' % (fall, grund, sp.grund)
            return erg
        try:
            zp = os.path.join(d, 'zustand.json')
            z, _g = rahmen.json_lesen(zp)
            z = z if isinstance(z, dict) else {}
            L = self._unsere_nicht_normal(z)
            if fall == 'SCHUTZ':   # RUHE_AUSFALL_V1
                L = self._ohne_app(L)
            if not L:
                return erg
            self.zeitgrenze(rahmen.LAUF_MAX_S)
            ok, gesendet = self._normal_stellen(z, L, grund)
            if sperr and (erg.get('absicht_soll') or erg.get('soll') or {}).get('ab') is not None:
                z['g_sperr_zeile'] = (erg.get('absicht_soll') or erg.get('soll'))['ab']
            if fall == 'RUECKZUG' and self.art() == 'zahl' and gesendet and ok:   # RUECKZUG_WIEDERHOLT_V1: vergessen erst nach der Bestaetigung
                zz = z.setdefault('g_zahl', {})
                for x in [x for x in zz if x != 'vorheizen']:
                    zz.pop(x, None)
            self._ablage_sync(z.get('g_zahl') or {})
            rahmen.atomar(zp, z)
            erg['schutz_nach'] = {'fall': fall, 'grund': grund, 'gesendet': gesendet, 'bestaetigt': ok}
            erg['geschrieben'] = bool(gesendet)
            erg['meldungen'].append('%s nach dem Lauf: %s' % (fall, grund))
            if not gesendet and not ok and getattr(self, '_rueck_fehler', None):   # ZURUECK_EINZELN_V1: nichts kam durch
                erg['status'] = 'FEHLER: %s (%s): %s (Lauf: %s)' % (fall, grund, self._rueck_fehler, st_[:80])
            elif not gesendet:
                erg['meldungen'].append('%s faellig (%s), Mindestlauf haelt noch' % (fall, grund))
            elif ok:
                erg['status'] = '%s: %s -- Normalzustand gestellt (Lauf: %s)' % (fall, grund, st_[:100])
            else:
                erg['status'] = 'FEHLER: %s: %s -- Normalzustand verlangt, nicht bestaetigt (Lauf: %s)' % (fall, grund, st_[:100])
        except Exception as e:
            erg['status'] = 'FEHLER: %s (%s): %s (Lauf: %s)' % (fall, grund, rahmen.fehler_text(e, 100), st_[:80])
        finally:
            self.zeitgrenze(None)
            sp.lassen()
        return erg

    def beenden(self, zustand):
        """geordnetes Beenden: Normalzustand, nur fuer eigene Werte; nie bei FREMD"""
        try:
            self._reset()
            self._werte = self.werte_lesen()
            L = self._unsere_nicht_normal(zustand)
            if not L:
                return {'ok': True, 'gesendet': [], 'text': 'nichts von uns gestellt'}
            gesendet = []
            for eid, ziel, kid in L:
                self._dienst(eid, ziel, gesendet)
                if kid is not None:
                    self._bestaetigen_kontakt(zustand.setdefault('g_kontakte', {}).setdefault(kid, {}), ziel)
                else:
                    zz = zustand.setdefault('g_zahl', {})
                    for k in ('basis', 'rueck', 'bis', 'angehoben'):
                        zz.pop(k, None)
                    zz['geschrieben'] = ziel
                    self._ablage_sync(zz)
            return {'ok': True, 'gesendet': gesendet}
        except Exception as e:
            return {'ok': False, 'fehler': 'Beenden: %s' % rahmen.fehler_text(e, 100), 'gesendet': []}

    def ablauf(self, zustand):   # HERZSCHLAG_V1: der frueheste Ablauf unserer Nicht-Normal-Werte
        nn = nicht_normal_kontakt(self.g)   # NORMAL_AN_V1
        B = [_zahl(kz.get('bis')) for kz in (zustand.get('g_kontakte') or {}).values() if kz.get('geschrieben') == nn]
        zz = zustand.get('g_zahl') or {}
        if _zahl(zz.get('basis')) is not None:
            B.append(_zahl(zz.get('bis')))
        B = [b for b in B if b is not None]
        return min(B) if B else None

    def stellt_hier(self, zustand):
        return dict((e, _zahl(_state(self._werte, e)) if self.art() == 'zahl' else nicht_normal_kontakt(self.g)) for e, _z_, _k in self._unsere_nicht_normal(zustand))


# ---------------- Waermepumpe als Geraet (Bau 1b, Vertrag WP_GERAET par. 3/4, TREIBER_GERAET_V3) ----------------
# Quelle der Mechanik woertlich: automations.yaml wp_manager_steuerung_2_0 (Steuerung, mode restart) und wp_manager_heartbeat_2_0 (Heartbeat,
# /5 min, mode single). Die Urteile der drei Vorlagen (Start, Stopp, Freigabe) rechnet basis/wp_regel.py (Strang R, WP_GERAET par. 2); hier
# stehen nur die Ausloeser und Bedingungen der Automationen (Zeiten, Puffer, Akku, Sonne, SATT_ZIEL) und das Profil als Folge ueber Laeufe.
WP_REGELN = ('stiebel_wpm_sg4_v1',)   # PROFIL_SPERRE_V1 faellt nur fuer ein Geraet mit schalten.profil, ziel.art speicher und einer dieser Regeln
WP_START_LANG_S = 420.0      # GRENZSTART_V1: Startbedingung an seit 7 min ...
WP_START_KURZ_S = 30.0       # ... oder seit 30 s mit frischem Plan
WP_PLAN_FRISCH_MIN = 30.0    # Plan frisch: sensor.verteiler stand <= 30 min, status OK..., wp_freigabe an|aus (Vorlage der Bedingung, woertlich)
WP_PAUSE_MIN = 30.0          # Verdichter aus seit (Entscheidung 12.12.: 30 min, HA 25 min -- gewollte Abweichung); schutz.pause_min gewinnt
WP_PUFFER_HART_S = 60.0      # stop_hart: Puffer ueber der Decke seit 1 min
WP_AKKU_HART_S = 30.0        # stop_hart (Z124_FAILSAFE_V1): SoC|float(0) < Reserve|float(15) und Entladung|float(999) > 50 W seit 30 s
WP_AKKU_ENTLADE_W = 50.0
WP_SONNE_GRAD = 10.0         # stop_weich: Freigabe an und Sonne >= 10 Grad seit 15 min, Sonne < 10 Grad seit 2 min
WP_WEICH_HOCH_S = 900.0
WP_WEICH_TIEF_S = 120.0
WP_SATT_S = 300.0            # SATT_STOPP_V1: Verdichter an -> aus, 5 min aus
WP_SATT_K = 3.0              # SATT_ZIEL_V1: Ruecklauf|float(99) >= Ziel|float(0) - 3 K oder unten|float(99) >= 51,5 Grad
WP_SATT_UNTEN_C = 51.5
WP_HERZ_MIN = 5              # Heartbeat: Lauf-Minuten mit minute % 5 == 0
WP_C_FREIGABE_S = 1200.0     # ZWEIGC_V1: Freigabe an seit 20 min
WP_LUECKE_S = 180.0          # START_LUECKE_V1 (Zweitpruefer Paket 8 SOLL 4): liegt der letzte Lauf weiter zurueck, gelten die Start- und Freigabe-Merker nicht mehr
WP_EIN_VERWERFEN_S = 600.0   # WP_GERAET par. 3.3: eine liegende Folge 'ein' aelter als 10 min wird verworfen
WP_NACHFRAGE_S = 10.0        # bestaetige: je Lauf bis zu 10 s nachfragen
WP_RESERVE_S = 1.0           # vom Zeitbudget des Geraets bleibt so viel fuer Zustand und Kanal
WP_HARMLOS = ('aus', 'c', 'halten_aus')   # Folgen in die harmlose Richtung (laufen im Rueckzug weiter)
WP_STOPPBAR = ('ein', 'halten_ein', 'totmann', 'isg_nach')   # Folgen, die ein Stopp unterbricht (mode restart); ein Start unterbricht nie; ISG_PRUEF_V1: isg_nach
ISG_PRUEF = True   # ISG_PRUEF_V1 (Paket 10, Betreiber 14.12. Option B). Rueckweg: sed -i 's/^ISG_PRUEF = True/ISG_PRUEF = False/' basis/treiber_geraet.py
ISG_FOLGE_MAX_S = 60.0   # ISG_PRUEF_V1 (Zweitpruefer SOLL 1): eine liegende Folge isg_nach gilt hoechstens so lange
ISG_DIENSTE = ('number.set_value', 'input_number.set_value', 'select.select_option')   # ISG_PRUEF_V1: die Lauf-Werte in halten.ein
WP_C_TITEL = '\U0001F6A8 WP Heartbeat'
WP_DECKE_EINE = True   # DECKE_ZENSIERT_V1 (V7, 17.12.2026, Paket 17 Punkt 2): AN. Der Lerner (modell.py MODELL_V39 DECKE_ZENSIERT_V1) fuehrt jeden harten Stopp an
#   der Decke des Plans als zensierten Fall (Satt-Punkt >= Dreiklang am Stopp, Kaplan-Meier) -- die Ratsche (DECKE_RATSCHE_V1, Zweitpruefer Paket 16 MUSS 2:
#   ein Lerner, der nur WPM-Aus zaehlt, verliert jeden hoeheren Satt-Punkt und senkt den Median Lauf fuer Lauf bis zur Klemme 120 kWh) ist damit widerlegt.
#   Stoppt die WP oft an der Decke, steigt der gelernte Wert langsam (je Lauf um den Ueberschuss ueber die Decke), bis die WPM wieder selbst darunter satt wird.
#   Rueckweg: sed -i 's/^WP_DECKE_EINE = True/WP_DECKE_EINE = False/' basis/treiber_geraet.py -- nur die Einstellung als harte Grenze (wie V6).
# DECKE_EINE_V1 (16.12.2026, Bau 3 C1, STELLSCHRAUBEN DOPPELT Nr. 1): mit Schalter an ist die Decke des Puffers EINE Zahl -- die des frischen Plans
#   (sensor.verteiler attr decke_kwh = min(gelernt, Einstellung), vt_01 DECKE_EINE_V1), hoechstens die Einstellung (ziel.w puffer_stopp_kwh); ohne
#   frischen Plan die Einstellung. Sie gilt fuer Stopp hart, Heartbeat A/C, Probe und Start (kein Start ueber der Decke). Rueckweg:
#   Schalter aus = nur die Einstellung, wie V5 (Stand seit DECKE_RATSCHE_V1)


# ---------------- BETRIEBSART_V1 (20.12.2026): Geraet mit Betriebsarten (schalten.art betriebsart) ----------------
# Ein Geraet, das ueber EINE Auswahl-Entity gestellt wird (select/input_select: select_option option; water_heater: set_operation_mode
# operation_mode), z. B. eine Warmwasser-Waermepumpe mit den Betriebsarten Aus, Waermepumpe, Heizstab. schalten {art betriebsart, entity, normal
# (die Betriebsart des Normalzustands, z. B. 'off'), stufen [{id, wert}] (aufsteigend nach Leistung; leistung.w je Stufe die Leistung in dieser
# Betriebsart), ziel (Fuehler-Gruppe fuer temperatur_halten oder null)}. Die Regel bleibt die EINE Stelle (_entscheide_schalter): das Geraet
# erscheint ihr als Schalter mit len(stufen) gedachten Kontakten, Stufe k = die Kontakte 1..k an (Betriebsart stufen[k-1]), keiner an = normal.
# Der Vermittler _BaHa uebersetzt die gedachten Kontakte <entity>#k beim Lesen aus der einen Entity und schreibt EINEN Dienst je Wechsel.
#   - das Soll ist immer ein Praefix (Kontakt 1 fuehrt Mindestpause und Mindestlauf des Geraets): ein Kontakt k an nur, wenn 1..k-1 an sind;
#   - Hand: eine fremde Betriebsart (auch eine, die nicht in stufen steht) ist Hand am ganzen Geraet -- es ruht (hand_min), keine Stufe wird gestellt;
#   - unlesbar (unavailable/unknown/fehlt): alle Kontakte unlesbar -> FEHLER wie ein Schalter ohne lesbaren Kontakt (nichts gestellt);
#   - Rueckzug, Herzschlag, Beenden, Probe (Stufe), Uebernahme wie am Schalter; stellt_hier {entity: Betriebsart} unserer Nicht-Normal-Betriebsart.
# Schalter BETRIEBSART (Rueckweg: sed -i 's/^BETRIEBSART = True/BETRIEBSART = False/' basis/treiber_geraet.py -> ein Geraet mit art betriebsart
# bekommt GeraetTeil und endet mit FEHLER schalten.art, stellt nichts).
BETRIEBSART = True
# AKKU_WEICHE_V1 (Paket nach 28, basis/akku_ha.py AKKU_HA_V1): ein Geraet mit schalten.art 'akku' (Hausakku ueber die Entities seiner Integration) fuehrt
# basis/akku_ha.py -- teil_neu gibt AkkuTeil, geraet_lauf ruft akku_ha.lauf. Rueckweg: sed -i 's/^AKKU_WEICHE = True/AKKU_WEICHE = False/' basis/treiber_geraet.py
# (dann endet ein Akku-Geraet mit FEHLER schalten.art, stellt nichts; jedes andere Geraet laeuft unveraendert).
AKKU_WEICHE = True
# WP_WEICHE_V1 (Paket 29, basis/wp_ha.py WP_HA_V1): ein Geraet mit schalten.art 'wp' (Waermepumpe ueber die Entities ihrer Hersteller-Integration, Stellweg
# sg_ready) fuehrt basis/wp_ha.py wie der Akku. Eine WP am SG-Ready-Schalter (schalten.art schalter + Profil, WpTeil) trifft das nie. Rueckweg:
# sed -i 's/^WP_WEICHE = True/WP_WEICHE = False/' basis/treiber_geraet.py (dann endet ein solches Geraet mit FEHLER schalten.art, stellt nichts).
WP_WEICHE = True


def _ist_akku(g):   # AKKU_WEICHE_V1
    sch = (g or {}).get('schalten') if isinstance((g or {}).get('schalten'), dict) else {}
    return sch.get('art') == 'akku'


def absenken_wert(zusatz):
    """URLAUB_ALLE_V1: -> die Temperatur aus dem Zusatz wert des Worts absenken (5 bis 25 Grad), sonst None (dann gilt die eigene Soll-Temperatur)"""
    x = _zahl((zusatz or {}).get('wert')) if isinstance(zusatz, dict) or zusatz is None else None
    return x if x is not None and 5.0 <= x <= 25.0 else None


def ist_thermostat(g):   # STROMHEIZUNG_V1: Heizung mit eigenem Thermostat -- basis/wp_ha.py ThermostatTeil (die App hebt nur die Soll-Temperatur)
    sch = (g or {}).get('schalten') if isinstance((g or {}).get('schalten'), dict) else {}
    return bool(STROMHEIZUNG and sch.get('art') == 'thermostat')


def _ist_wp_ha(g):   # WP_WEICHE_V1
    sch = (g or {}).get('schalten') if isinstance((g or {}).get('schalten'), dict) else {}
    return sch.get('art') == 'wp'


BA_DIENSTE = {'select': ('select_option', 'option'), 'input_select': ('select_option', 'option'), 'water_heater': ('set_operation_mode', 'operation_mode')}
BA_TRENNER = '#'


def ist_betriebsart(g):   # BETRIEBSART_V1
    sch = (g or {}).get('schalten') if isinstance((g or {}).get('schalten'), dict) else {}
    return bool(BETRIEBSART and sch.get('art') == 'betriebsart')


def ba_pseudo(eid, k):   # BETRIEBSART_V1: der gedachte Kontakt k (1..n) -- '#' kommt in keiner entity_id von HA vor
    return '%s%s%d' % (eid, BA_TRENNER, k)


def ba_stufen(sch):   # BETRIEBSART_V1: [Betriebsart je Stufe]
    return [s.get('wert') if isinstance(s, dict) else None for s in ((sch or {}).get('stufen') or [])]


def ba_stufe(sch, st):   # BETRIEBSART_V1 (rein): Zustand der Entity -> 0 (normal) | k (Stufe) | None (unlesbar) | 'fremd' (eine andere Betriebsart)
    if st is None or str(st).lower() in TOT:
        return None
    S = ba_stufen(sch)
    if st == sch.get('normal'):
        return 0
    if st in S:
        return S.index(st) + 1
    return 'fremd'


def betriebsart_virtuell(g):   # BETRIEBSART_V1 (rein): der Block, wie die Regel ihn sieht (ein Schalter mit gedachten Kontakten)
    sch = g.get('schalten') or {}
    v = copy.deepcopy(g)
    v['schalten'] = {'art': 'schalter', 'normal': 'aus', 'profil': None,
                     'kontakte': [{'id': (s.get('id') if isinstance(s, dict) and s.get('id') else 'stufe%d' % (i + 1)), 'entity': ba_pseudo(sch.get('entity'), i + 1),
                                   'ziel': sch.get('ziel')} for i, s in enumerate(sch.get('stufen') or [])]}
    v['_betriebsart'] = copy.deepcopy(sch)
    return v


class _BaHa(object):
    """BETRIEBSART_V1: der Vermittler vor HA -- liest die gedachten Kontakte aus der einen Entity, reicht alles andere durch, schreibt nur ueber stellen()."""

    def __init__(self, ha):
        self.ha, self.sch, self.cache = ha, {}, None

    def _k(self, eid):
        E = self.sch.get('entity')
        if not (isinstance(eid, str) and isinstance(E, str) and eid.startswith(E + BA_TRENNER)):
            return None
        try:
            k = int(eid[len(E) + 1:])
        except ValueError:
            return None
        return k if 1 <= k <= len(ba_stufen(self.sch)) else None

    def echt(self):
        if self.cache is not None and 'z' in self.cache:
            return self.cache['z']
        z = self.ha.zustand(self.sch.get('entity'))
        if self.cache is not None:
            self.cache['z'] = z
        return z

    def zustand(self, eid):
        k = self._k(eid)
        if k is None:
            if eid == self.sch.get('entity'):
                return self.echt()
            return self.ha.zustand(eid)
        z = self.echt()
        if not isinstance(z, dict):
            return None
        s = ba_stufe(self.sch, z.get('state'))
        n = len(ba_stufen(self.sch))
        st = 'unavailable' if s is None else ('on' if (n if s == 'fremd' else s) >= k else 'off')
        return {'entity_id': eid, 'state': st, 'attributes': {}, 'last_changed': z.get('last_changed'), 'last_updated': z.get('last_updated')}

    def alle(self, eids):
        return dict((e, self.zustand(e)) for e in eids if self.zustand(e) is not None)

    def dienst(self, domain, dienst, daten):
        if self._k((daten or {}).get('entity_id')) is not None:
            raise IOError('Betriebsart: ein gedachter Kontakt wird nie einzeln geschaltet')
        return self.ha.dienst(domain, dienst, daten)

    def stellen(self, stufe):
        """-> (Antwort, {dienst, daten}) -- EIN Dienst an der Entity: stufe 0 = normal, k = stufen[k-1]."""
        E = self.sch.get('entity')
        dom = E.split('.', 1)[0] if isinstance(E, str) and '.' in E else None
        if dom not in BA_DIENSTE:
            raise IOError('Betriebsart: %s ist keine Auswahl (%s)' % (E, '/'.join(sorted(BA_DIENSTE))))
        S = ba_stufen(self.sch)
        w = self.sch.get('normal') if stufe == 0 else S[stufe - 1]
        if not isinstance(w, str) or not w:
            raise IOError('Betriebsart: Stufe %d ohne Betriebsart' % stufe)
        dn, feld = BA_DIENSTE[dom]
        daten = {'entity_id': E, feld: w}
        return self.ha.dienst(dom, dn, daten), {'dienst': '%s.%s' % (dom, dn), 'daten': dict(daten)}


BA_SPAET_S = 600.0   # BA_SPAET_V1: so lange gilt ein gesendeter, nicht zurueckgelesener Wert als unserer, wenn er dann steht


class BetriebsartTeil(GeraetTeil):
    """BETRIEBSART_V1: ein Geraet mit Betriebsarten -- GeraetTeil mit gedachten Kontakten (Kopf oben)."""

    laedt_nach = False   # NACHLADEN_V1: eine Betriebsart hat keinen Abschalttimer

    def __init__(self, ha, geraet, name, **k):
        super(BetriebsartTeil, self).__init__(ha if isinstance(ha, _BaHa) else _BaHa(ha), geraet, name, **k)

    def _reset(self):
        g = self.g0() if callable(self.g0) else self.g0
        self.g_echt = g if isinstance(g, dict) else {}
        self.ha.sch = self.g_echt.get('schalten') if isinstance(self.g_echt.get('schalten'), dict) else {}
        super(BetriebsartTeil, self)._reset()
        self.g = betriebsart_virtuell(self.g_echt)
        self._ba_offen = {}

    def _entity(self):
        return self.ha.sch.get('entity')

    def werte_lesen(self):   # die eine Entity einmal je Lauf (alle gedachten Kontakte aus demselben Stand)
        self.ha.cache = {}
        try:
            W = super(BetriebsartTeil, self).werte_lesen()
            z = self.ha.echt()
            if isinstance(z, dict):
                W[self._entity()] = z
            return W
        finally:
            self.ha.cache = None

    def schreib_entities(self):
        return [k['entity'] for k in self.kontakte()] + [self._entity()]

    def _lesen_schalter(self, zustand, t, hin):
        """wie der Schalter; dazu: steht eine andere Betriebsart als die zuletzt von uns bestaetigte (g_ba_wert) und nicht die normale, ist das Hand
        am ganzen Geraet -- auch eine kleinere Stufe (am Schalter waere ein fremdes Aus keine Hand)."""
        KZ = zustand.setdefault('g_kontakte', {})
        self._ruhe_zurueck(zustand, t, hin)
        r = super(BetriebsartTeil, self)._lesen_schalter(zustand, t, hin)
        if r is False or self._fremd:
            return r
        st = _state(self._werte, self._entity())
        s_ = ba_stufe(self.ha.sch, st)
        vl = zustand.get('g_ba_verlangt')
        if isinstance(vl, list) and len(vl) == 2 and _zahl(vl[1]) is not None:   # BA_SPAET_V1: unser spaet angekommener Wert ist keine Hand
            if st == vl[0] and t - vl[1] <= BA_SPAET_S:
                self._ba_gehoert(zustand, st)
            elif t - vl[1] > BA_SPAET_S or (s_ is not None and st != vl[0] and st != zustand.get('g_ba_wert')):
                zustand.pop('g_ba_verlangt', None)
        gw = zustand.get('g_ba_wert')
        # BA_HAND_NORMAL_V1 (Zweitpruefer): auch die Normal-Betriebsart von Hand ist Hand, wenn zuletzt unsere Stufe stand (Handvorrang in der teuren Richtung)
        hand = s_ == 'fremd' or (s_ is not None and gw is not None and st != gw) or bool(self._pausiert)
        if hand and s_ is not None:
            zustand.pop('g_ba_wert', None)
            for k in self.kontakte():
                kz = KZ.setdefault(k['id'], {})
                if not kz.get('hand_seit'):
                    for x in ('geschrieben', 'verlangt', 'verlangt_wand', 'bis'):
                        kz.pop(x, None)
                    kz['hand_seit'], kz['hand'] = t, '%s steht auf %s (von Hand)' % (self._entity(), st)
                self._pausiert[k['id']] = kz['hand']
            self._abgelaufen = [x for x in self._abgelaufen if x not in self._pausiert]
            hin.append('Betriebsart %s von Hand -- das Geraet ruht' % st)
        return r

    def _laedt_ohne_app(self):
        return bool(RUHE_AUS and RUHE_AUSFALL and gs_ruhe_aus(self.g))

    def _ruhe_zurueck(self, zustand, t, hin):
        """RUHE_AUSFALL_V1: war die App weg und steht das Geraet seitdem auf der ersten Stufe, hat Home Assistant sie gestellt -- keine Hand, die App uebernimmt sie.
        g_ruhe_t: der letzte Lauf, in dem die App das Geraet fuehrte (Motor lebt, sie darf stellen)."""
        if not self._laedt_ohne_app() or self._fremd or self._motor:
            return
        z = self._werte.get(self._entity()) or {}
        st, vor, lc = _state(self._werte, self._entity()), _zahl(zustand.get('g_ruhe_t')), _t(z.get('last_changed'))
        s_ = ba_stufe(self.ha.sch, st)
        if s_ is None:   # nicht erreichbar, die App lebt: was danach dort steht, kommt nicht von Home Assistant
            if self.uebernahme and vor is not None:
                zustand['g_ruhe_t'] = t
            return
        KZ = [zustand.setdefault('g_kontakte', {}).setdefault(k['id'], {}) for k in self.kontakte()]
        hand = [_zahl(kz['hand_seit']) or 0.0 for kz in KZ if kz.get('hand_seit')]
        # auch in der Selbstsperre: sonst zaehlte das Laden als Hand, und das Aus eines Menschen kaeme danach nicht mehr am Geraet an
        fuehrt = self.uebernahme or (getattr(self, 'automatik_aus', False) and not getattr(self, 'mensch_aus', True) and zustand.get('g_ruhe_e') == self._entity())
        if (s_ == 1 and fuehrt and zustand.get('g_ba_wert') != st and vor is not None and lc is not None and lc - vor >= RUHE_AUSFALL_S
                and all(h - vor >= RUHE_AUSFALL_S for h in hand)):   # eine Hand von vor dem Ausfall gilt weiter
            for kz in KZ:
                for x in ('hand_seit', 'hand'):
                    kz.pop(x, None)
            self._ba_gehoert(zustand, st)
            hin.append('%s hat Home Assistant gestellt, solange die App weg war -- uebernommen' % st)
        if self.uebernahme:
            zustand['g_ruhe_t'], zustand['g_ruhe_e'] = t, self._entity()

    def ausfall(self, zustand):
        """RUHE_AUSFALL_V1: was Home Assistant stellen soll, wenn die App ausfaellt -> {entity, normal, soll, seit: zuletzt gefuehrt (s)} | None (anderes Geraet, oder ein Mensch
        hat gestellt)"""
        S = ba_stufen(self.ha.sch)
        if not self._laedt_ohne_app() or self._fremd or not S or not isinstance(S[0], str) or any(kz.get('hand_seit') for kz in (zustand.get('g_kontakte') or {}).values()):
            return None
        return {'entity': self._entity(), 'normal': self.ha.sch.get('normal'), 'soll': S[0], 'seit': _zahl(zustand.get('g_ruhe_t'))}

    def _ba_gehoert(self, zustand, wert):
        """die Betriebsart wert gehoert ganz uns: g_ba_wert, jeder gedachte Kontakt traegt sie (auch einer, der schon so stand)"""
        zustand['g_ba_wert'] = wert
        zustand.pop('g_ba_verlangt', None)
        n_ = ba_stufe(self.ha.sch, wert)
        t_ = self.uhr()
        for i_, k in enumerate(self.kontakte()):
            kz = zustand.setdefault('g_kontakte', {}).setdefault(k['id'], {})
            z_ = 'on' if isinstance(n_, int) and i_ < n_ else 'off'
            if kz.get('geschrieben') != z_:
                kz['geschrieben'] = z_
                if z_ == 'on':
                    kz['bis'] = t_ + self.ablauf_s()
                    kz.setdefault('lauf_start', t_)

    def zuruecklesen(self, soll, zustand):
        r = super(BetriebsartTeil, self).zuruecklesen(soll, zustand)
        if getattr(self, '_ba_ziel', None) is not None:
            if r.get('ok'):
                self._ba_gehoert(zustand, self._ba_ziel)
            else:   # BA_SPAET_V1 (Zweitpruefer): gesendet, aber binnen der Frist nicht zurueckgelesen -- kommt der Wert spaeter, ist er unserer
                zustand['g_ba_verlangt'] = [self._ba_ziel, self.uhr()]
        self._ba_ziel = None
        return r

    def ist_kurz(self):
        return {self._entity(): _state(self._werte, self._entity())}

    def _ba_stufe_ist(self):
        n = 0
        for k in self.kontakte():
            if _state(self._werte, k['entity']) != 'on':
                break
            n += 1
        return n

    def entscheiden(self, soll, zustand):
        E = super(BetriebsartTeil, self).entscheiden(soll, zustand)
        so = E.get('soll') if isinstance(E.get('soll'), dict) else {}
        n, an = 0, True
        for k in self.kontakte():   # das Soll als Praefix: Kontakt k an nur, wenn alle davor an sind
            an = an and so.get(k['id']) == 'on'
            so[k['id']] = 'on' if an else 'off'
            n += 1 if an else 0
        E['soll'], E['stufe'] = so, n
        S = ba_stufen(self.ha.sch)
        E.setdefault('teile', {})['betriebsart'] = self.ha.sch.get('normal') if n == 0 else S[n - 1]
        return E

    def _neu_gestellt(self, zustand):   # GERAET_ANGESAGT_V1: eine Entity, eine Betriebsart
        w = ((self._E or {}).get('teile') or {}).get('betriebsart')
        U = bool(self._unsere_nicht_normal(zustand))
        if (U and not WERT_ANGESAGT) or not isinstance(w, str) or w == self.ha.sch.get('normal'):
            return []
        return [(d_, self._entity(), w, None) for d_ in self._diff if U or d_[1] == 'on']   # WERT_ANGESAGT_V1: auch eine Stufe tiefer ist eine andere Betriebsart

    def _dienst(self, eid, ziel, gesendet):   # nur gemerkt; _ba_senden schreibt EINEN Dienst
        if self.ha._k(eid) is None:
            return super(BetriebsartTeil, self)._dienst(eid, ziel, gesendet)
        self._ba_offen[eid] = ziel

    def _ba_senden(self, gesendet, ziele):
        """ziele {kontakt-entity: on|off} -> die Stufe nach dem Wechsel (Praefix vom Ist aus); ein Dienst, wenn sie sich aendert."""
        if not ziele:
            return
        an = dict((k['entity'], _state(self._werte, k['entity']) == 'on') for k in self.kontakte())
        for e_, z_ in ziele.items():
            an[e_] = z_ == 'on'
        n = 0
        for k in self.kontakte():
            if not an.get(k['entity']):
                break
            n += 1
        self._frist()
        self._vor_dienst()   # FREMD_HA_V1: vor JEDEM schreibenden Dienst
        a, d = self.ha.stellen(n)
        self._ba_ziel = self.ha.sch.get('normal') if n == 0 else ba_stufen(self.ha.sch)[n - 1]
        d['antwort'] = str(a or '')[:60]
        gesendet.append(d)

    def schreiben(self, soll, ist, zustand):
        self._ba_offen = {}
        r = super(BetriebsartTeil, self).schreiben(soll, ist, zustand)
        o, self._ba_offen = self._ba_offen, {}
        self._ba_senden(r['gesendet'], o)
        return r

    def _normal_stellen(self, zustand, liste, grund):
        gesendet, ziele = [], {}
        for eid, ziel, kid in liste:
            kz = zustand.setdefault('g_kontakte', {}).setdefault(kid, {})
            ls = _zahl(kz.get('lauf_start'))
            ml = (_zahl((self.g.get('schutz') or {}).get('min_lauf_min')) or 0.0) * 60.0
            if ls is not None and self.uhr() < ls + ml:
                continue   # Mindestlauf haelt (wie GeraetTeil)
            kz['verlangt'], kz['verlangt_wand'] = ziel, self.uhr()
            ziele[eid] = ziel
        self._ba_senden(gesendet, ziele)
        self._diff = [(e, z_, k) for e, z_, k in liste if e in ziele]
        r = self.zuruecklesen(None, zustand) if gesendet else {'ok': True}
        return r.get('ok'), gesendet

    def beenden(self, zustand):
        try:
            self._reset()
            self._werte = self.werte_lesen()
            L = self._ohne_app(self._unsere_nicht_normal(zustand))   # RUHE_AUSFALL_V1
            if not L:
                return {'ok': True, 'gesendet': [], 'text': 'nichts von uns gestellt'}
            gesendet = []
            self._ba_senden(gesendet, dict((eid, ziel) for eid, ziel, _k in L))
            for eid, ziel, kid in L:
                self._bestaetigen_kontakt(zustand.setdefault('g_kontakte', {}).setdefault(kid, {}), ziel)
            if gesendet:
                zustand['g_ba_wert'] = self._ba_ziel
            return {'ok': True, 'gesendet': gesendet}
        except Exception as e:
            return {'ok': False, 'fehler': 'Beenden: %s' % rahmen.fehler_text(e, 100), 'gesendet': []}

    def stellt_hier(self, zustand):
        if not self._unsere_nicht_normal(zustand):
            return {}
        return {self._entity(): _state(self._werte, self._entity())}


# ---------------- LEISTUNG_V1 (21.12.2026, doku BAU_2026-12-74): stufenlose Leistung (schalten.art leistung) ----------------
# Ein Verbraucher, dessen Leistung EINE Zahl in HA stellt (number/input_number in W, kW oder %), z. B. ein stufenloser Heizstab. schalten {art leistung,
# entity, einheit null|W|kW|% (null: die Einheit der Entity), min_w (kleinste Leistung), schritt_w (Totband und Raster), abstand_w (so viel Einspeisung
# bleibt stehen), wiederholen_s (so oft wird der Wert neu gesendet; 0 = nie -- viele Geraete fallen ohne neuen Wert auf 0), normal 'aus' (= 0),
# ziel (Fuehler-Gruppe)}; leistung {art stufenlos, w = hoechste Leistung in W, messung}. Ob es laeuft, entscheidet die EINE Stelle _entscheide_schalter
# (Wort, Temperatur, Sperren, Budget, Schwellen, Mindestlauf) an EINEM gedachten Kontakt <entity>#1 ('on' = Wert ueber 0); wie viel, rechnet leistung_soll:
# min(Ueberschuss jetzt, Mittel) - abstand_w -- runter sofort, rauf gedaempft, nie ueber der Vorgabe w und dem max der Entity, im Lauf nie unter min_w.
#   - eigene Aufnahme (<entity>#eigen): die Messung; ist sie nach unserem letzten Wert noch nicht neu, der gestellte Wert und bis dahin nie hoeher; ist die
#     Netzleistung noch nicht neu, die Aufnahme von vorher (Netz und Aufnahme gehoeren zusammen, sonst zaehlt derselbe Ueberschuss zweimal);
#   - Hand: ein fremder Wert ueber 0 ruht das Geraet (hand_min); 0 ist Normal (die Ablaufzeit des Geraets) -- die Regel entscheidet weiter;
#   - begrenzt das Geraet den Wert selbst, gilt der gelesene als unserer; Rueckzug, Herzschlag, Beenden, Not-Aus stellen 0.
# Rueckweg: sed -i 's/^LEISTUNG = True/LEISTUNG = False/' basis/treiber_geraet.py -> ein solches Geraet endet mit FEHLER schalten.art, stellt nichts.
LEISTUNG = True
LS_EINHEITEN = ('W', 'kW', '%')
LS_VORGABE = {'min_w': 0.0, 'schritt_w': 50.0, 'abstand_w': 100.0, 'wiederholen_s': 60.0}
LS_WARTE_S = 600.0   # so lange nach unserem letzten Wert gilt eine nicht erneuerte Messung als noch nicht neu
LS_SPAET_S = 600.0   # wie BA_SPAET_S
LS_PROBE_W = 500.0   # die Probe laeuft mit hoechstens so viel (mindestens min_w)


def ist_leistung(g):   # LEISTUNG_V1
    sch = (g or {}).get('schalten') if isinstance((g or {}).get('schalten'), dict) else {}
    return bool(LEISTUNG and sch.get('art') == 'leistung')


def ls_werte(g):   # LEISTUNG_V1 (rein): die Zahlen des Blocks mit Vorgaben -> {min_w, max_w, schritt_w, abstand_w, wiederholen_s, unten_w}
    sch = g.get('schalten') or {}
    r = dict((k, v if _zahl(sch.get(k)) is None else max(0.0, _zahl(sch.get(k)))) for k, v in LS_VORGABE.items())
    r['schritt_w'] = max(1.0, r['schritt_w'])
    r['max_w'] = _zahl((g.get('leistung') or {}).get('w')) or 0.0
    r['unten_w'] = max(r['min_w'], r['schritt_w'])   # im Lauf nie 0 (0 heisst aus)
    return r


def leistung_soll(L, v, f, ist_w, laeuft, nicht_rauf=False):   # LEISTUNG_V1 (rein)
    """L = ls_werte, v/f = Ueberschuss jetzt/Mittel (W, eigene Aufnahme eingerechnet), ist_w der gestellte Wert -> die Leistung im Lauf (W)"""
    if v is None or f is None:
        p = L['unten_w']
    else:
        p = math.floor((min(v, f) - L['abstand_w']) / L['schritt_w']) * L['schritt_w']
    p = min(max(p, L['unten_w']), max(L['max_w'], L['unten_w']))
    if laeuft and ist_w is not None:
        if nicht_rauf and p > ist_w:
            return ist_w
        if abs(p - ist_w) < L['schritt_w'] and ist_w >= L['unten_w'] - 1e-6:   # Totband
            return ist_w
    return p


def leistung_virtuell(g):   # LEISTUNG_V1 (rein): der Block, wie die Regel ihn sieht
    sch = g.get('schalten') or {}
    v = copy.deepcopy(g)
    E = sch.get('entity')
    v['schalten'] = {'art': 'schalter', 'normal': 'aus', 'profil': None, 'kontakte': [{'id': 'leistung', 'entity': '%s#1' % E, 'ziel': sch.get('ziel')}]}
    v['leistung'] = dict(v.get('leistung') or {}, messung='%s#eigen' % E)
    v['_leistung'] = copy.deepcopy(sch)
    return v


class _LsHa(object):
    """LEISTUNG_V1: der Vermittler vor HA -- der gedachte Kontakt und die eigene Aufnahme aus der einen Zahl, alles andere durchgereicht."""

    def __init__(self, ha):
        self.ha, self.g, self.cache, self.eigen_w = ha, {}, None, None
        self.einheit_alt = None   # EINHEIT_WEG_V1: die zuletzt gelesene Einheit

    def _e(self):
        return (self.g.get('schalten') or {}).get('entity')

    def echt(self):
        if self.cache is not None and 'z' in self.cache:
            return self.cache['z']
        z = self.ha.zustand(self._e())
        if self.cache is not None:
            self.cache['z'] = z
        return z

    def einheit(self, z):
        return (self.g.get('schalten') or {}).get('einheit') or ((z or {}).get('attributes') or {}).get('unit_of_measurement')

    def faktor(self, z):
        """-> Wert der Entity je Watt; wirft bei fremder Einheit, ohne Einheit oder ohne hoechste Leistung"""
        mx = _zahl((self.g.get('leistung') or {}).get('w'))
        if mx is None or mx <= 0:
            raise IOError('Leistung: hoechste Leistung fehlt')
        e = self.einheit(z)
        if e not in LS_EINHEITEN and self.einheit_alt in LS_EINHEITEN:   # EINHEIT_WEG_V1: der Wert bleibt lesbar, gestellt wird nur noch 0 (stellen)
            e = self.einheit_alt
        if e not in LS_EINHEITEN:
            raise IOError('Leistung: Einheit %s an %s unbekannt (W, kW, %%)' % (e, self._e()))
        return {'W': 1.0, 'kW': 0.001, '%': 100.0 / mx}[e]

    def ist_w(self, z=None):
        z = z if z is not None else self.echt()
        w = _zahl(_state({'x': z}, 'x')) if isinstance(z, dict) else None
        return None if w is None else w / self.faktor(z)

    def tol_w(self, z):   # so ungenau darf der gelesene Wert sein: gut ein halbes Raster der Entity (eine ganze Stufe daneben ist eine Hand), mindestens 1 % der hoechsten Leistung
        st = _zahl(((z or {}).get('attributes') or {}).get('step')) or 0.0
        return max(0.6 * st / self.faktor(z), 0.01 * (_zahl((self.g.get('leistung') or {}).get('w')) or 0.0), 1.0)

    def raster_w(self, z):   # ein Schritt der Entity in Watt
        return (_zahl(((z or {}).get('attributes') or {}).get('step')) or 0.0) / self.faktor(z)

    def zustand(self, eid):
        E = self._e()
        if eid == E:
            return self.echt()
        if eid == '%s#1' % E:
            z = self.echt()
            if not isinstance(z, dict):
                return None
            w = self.ist_w(z)
            return {'entity_id': eid, 'state': 'unavailable' if w is None else ('on' if w > 0.5 else 'off'), 'attributes': {},
                    'last_changed': z.get('last_changed'), 'last_updated': z.get('last_updated')}
        if eid == '%s#eigen' % E:
            return None if self.eigen_w is None else {'entity_id': eid, 'state': str(self.eigen_w), 'attributes': {}, 'last_changed': None, 'last_updated': None}
        return self.ha.zustand(eid)

    def alle(self, eids):
        return dict((e, self.zustand(e)) for e in eids if self.zustand(e) is not None)

    def dienst(self, domain, dienst, daten):
        if '#' in str((daten or {}).get('entity_id')):
            raise IOError('Leistung: ein gedachter Kontakt wird nie geschaltet')
        return self.ha.dienst(domain, dienst, daten)

    def stellen(self, p_w):
        """p_w Watt (0 = aus) -> (Antwort, Dienst, gesendete Watt): im Raster der Entity abgerundet, nie ueber ihrem max; 0 ist immer 0"""
        E = self._e()
        dom = E.split('.', 1)[0] if isinstance(E, str) and '.' in E else None
        if dom not in ('number', 'input_number'):
            raise IOError('Leistung: %s ist keine Zahl (number, input_number)' % E)
        w = 0.0
        if p_w > 0 and self.einheit(self.echt()) not in LS_EINHEITEN and self.einheit_alt in LS_EINHEITEN:   # EINHEIT_WEG_V1: ohne Einheit nur aus
            p_w = 0.0
        if p_w > 0:
            z = self.echt()
            fa = self.faktor(z)
            a = (z or {}).get('attributes') or {}
            w, st, mx = p_w * fa, _zahl(a.get('step')), _zahl(a.get('max'))
            if (_zahl(a.get('min')) or 0.0) > 0:   # sie laesst sich nicht auf 0 stellen: nie einschalten
                raise IOError('Leistung: %s kann nicht auf 0 (kleinster Wert %s) -- stellt nichts' % (E, a.get('min')))
            if mx is not None:
                w = min(w, mx)
            if st:
                w = math.floor(w / st + 1e-6) * st
            w = round(w, 4)
            p_w = w / fa
        daten = {'entity_id': E, 'value': w}
        return self.ha.dienst(dom, 'set_value', daten), {'dienst': '%s.set_value' % dom, 'daten': dict(daten)}, p_w


class LeistungTeil(GeraetTeil):
    """LEISTUNG_V1: ein Geraet mit stufenloser Leistung -- GeraetTeil mit einem gedachten Kontakt (Kopf oben). Merker g_ls {wert_w (unser bestaetigter Wert),
    um (wann zuletzt gesendet), verlangt [W, t], eigen_w (Aufnahme des letzten Laufs)}."""

    def __init__(self, ha, geraet, name, **k):
        super(LeistungTeil, self).__init__(ha if isinstance(ha, _LsHa) else _LsHa(ha), geraet, name, **k)

    def _reset(self):
        g = self.g0() if callable(self.g0) else self.g0
        self.g_echt = g if isinstance(g, dict) else {}
        self.ha.g = self.g_echt
        super(LeistungTeil, self)._reset()
        self.g = leistung_virtuell(self.g_echt)
        self._ls_p, self._ls_nur_wert, self._ls_nicht_rauf, self._ls_ziel, self._ls_unten, self._ls_ra = 0.0, False, False, None, ls_werte(self.g_echt)['unten_w'], 0.0

    def _entity(self):
        return self.ha._e()

    def unlesbar_text(self):   # die Entity selbst sagt, warum (z. B. "Leistung stellen" am Ohmpiloten ist aus); hier nur, was der Mensch sucht
        n = ((self._werte.get(self._entity()) or {}).get('attributes') or {}).get('friendly_name')
        return '%s laesst sich gerade nicht stellen, in Home Assistant nicht verfuegbar (%s)' % (n or 'die Leistung', self._entity())

    def _start_w(self, ids, t):   # ANSCHLUSS_LAST_V1: stufenlos beginnt es mit seiner kleinsten Leistung und folgt dann dem Ueberschuss
        return min(self._nenn_w(ids, t), ls_werte(self.g_echt)['unten_w']) if ids else 0.0

    def _messungen(self):
        m = (self.g_echt.get('leistung') or {}).get('messung')
        return [x for x in (m if isinstance(m, list) else [m]) if isinstance(x, str) and x]

    def werte_lesen(self):   # die Entity einmal je Lauf; dazu die eigene Aufnahme
        self.ha.cache, self.ha.eigen_w = {}, None
        try:
            z = self.ha.echt()
            for k_ in ('g_ls', 'g_kontakte'):   # ein kaputter Merker legt das Geraet nicht still
                if k_ in self._z and not isinstance(self._z[k_], dict):
                    self._z.pop(k_)
            e_ = self.ha.einheit(z) if isinstance(z, dict) else None   # EINHEIT_WEG_V1: die Einheit zum zuletzt gesendeten Wert (_dienst merkt sie)
            alt_ = self._z['g_ls'].get('einheit') if isinstance(self._z.get('g_ls'), dict) else None   # beim Beenden ist _z leer: dann gilt die des letzten Laufs
            self.ha.einheit_alt = e_ if e_ in LS_EINHEITEN else alt_ or self.ha.einheit_alt
            if isinstance(z, dict) and isinstance(self._z.get('g_ls'), dict):
                self._sendungen_kuerzen(self._z['g_ls'], z)
            self.ha.eigen_w = self._eigen(z)
            if isinstance(z, dict) and self.ha.ist_w(z) is not None:
                self._raster(z)
            W = super(LeistungTeil, self).werte_lesen()
            if isinstance(z, dict):
                W[self._entity()] = z
            return W
        finally:
            self.ha.cache = None

    def _raster(self, z):
        """die kleinste Leistung liegt auf dem Raster der Entity (sonst wuerde aus wenig Leistung eine 0), und die Schwellen nie darunter: unter der kleinsten
        Leistung kaeme der Rest aus dem Netz"""
        ra, L = self.ha.raster_w(z), ls_werte(self.g_echt)
        self._ls_ra = ra
        self._ls_unten = min(math.ceil(L['unten_w'] / ra - 1e-6) * ra, max(L['max_w'], L['unten_w'])) if ra > 0 else L['unten_w']
        u = ((self.g.get('woraus') or {}).get('gern') or {}).get('ueberschuss')
        if isinstance(u, dict) and bezug_zaehlt(u) and u.get('ein_w') and u.get('aus_w'):
            u['aus_w'] = [max(_zahl(x) or 0.0, self._ls_unten) for x in u['aus_w']]
            u['ein_w'] = [max(_zahl(x) or 0.0, self._ls_unten + L['abstand_w']) for x in u['ein_w']]

    def _sendungen_kuerzen(self, L, z):
        """was wir vor dem Wert gesendet haben, den die Entity nach dem Senden meldet, ist ueberholt: steht es wieder da, war es eine Hand"""
        S, ist, t = L.get('sendungen') or [], self.ha.ist_w(z), self._jetzt or self.uhr()
        S = [[_zahl(y) for y in x] for x in S if isinstance(x, list) and len(x) == 2] if isinstance(S, list) else []
        S = [x for x in S if None not in x and 0 <= t - x[1] <= LS_SPAET_S]
        wann = [x for x in (_t(z.get('last_reported')), _t(z.get('last_updated'))) if x is not None]
        if ist is not None and wann:
            tol = self.ha.tol_w(z)
            for i in range(len(S) - 1, 0, -1):
                if S[i][1] <= max(wann) + 2.0 and (abs(ist - S[i][0]) <= tol if S[i][0] > 0.5 else ist <= 0.5):   # 2 s: die Uhren von HA und App
                    S = S[i:]
                    break
        L['sendungen'] = S

    def _eigen(self, z):
        ist = self.ha.ist_w(z) if isinstance(z, dict) else None
        L = self._z.get('g_ls') if isinstance(self._z.get('g_ls'), dict) else {}
        um, t = _zahl(L.get('um')), self._jetzt or self.uhr()
        um = None if um is not None and um > t else um   # die Uhr wurde zurueckgestellt
        jung = um is not None and t - um < LS_WARTE_S

        def alt(zz):   # seit unserem letzten Wert nicht erneuert
            L_ = [x for x in (_t((zz or {}).get('last_reported')), _t((zz or {}).get('last_updated'))) if x is not None]   # last_reported: HA meldet auch denselben Wert
            return not L_ or max(L_) <= um
        nw = (((self.g_echt.get('woraus') or {}).get('gern') or {}).get('ueberschuss') or {}).get('netz_w')
        if um is not None and nw and _zahl(L.get('eigen_w')) is not None and alt(self.ha.zustand(nw)):   # ohne Frist: ein stehengebliebenes Netz erhoeht nie
            self._ls_nicht_rauf = True
            return _zahl(L['eigen_w'])
        M = [self.ha.zustand(x) for x in self._messungen()]
        W = [_watt({'x': x}, 'x') if isinstance(x, dict) else None for x in M]
        if not M or any(w is None for w in W):
            return ist
        if jung and any(alt(x) for x in M):
            self._ls_nicht_rauf = True
            return ist
        if ist is None:
            return max(0.0, sum(W))
        hoch = max([ist] + [x[0] for x in L.get('sendungen') or []])   # das Geraet folgt schon, HA zeigt die Zahl noch nicht
        return min(max(0.0, sum(W)), hoch * 1.1 + 50.0)   # nie mehr, als eingestellt ist: eine stehengebliebene Messung taeuscht sonst Ueberschuss vor

    def schreib_entities(self):
        return [k['entity'] for k in self.kontakte()] + [self._entity()]

    def _lesen_schalter(self, zustand, t, hin):
        """wie der Schalter; dazu: ein anderer Wert ueber 0 als der zuletzt von uns bestaetigte ist Hand am Geraet"""
        z = self._werte.get(self._entity())
        ist = self.ha.ist_w(z) if isinstance(z, dict) else None
        k = self.kontakte()[0]
        kz = zustand.setdefault('g_kontakte', {}).setdefault(k['id'], {})
        L = zustand.setdefault('g_ls', {})
        neu_ = not L.get('gesehen')
        if ist is not None:   # erst ein lesbarer Wert entscheidet, ob der Zustand verloren ging
            L['gesehen'] = True
        if isinstance(z, dict):
            self._sendungen_kuerzen(L, z)
        tol = self.ha.tol_w(z) if ist is not None else 0.0
        eigen = self.uebernahme and ist is not None and ist > 0.5 and any(abs(ist - x[0]) <= tol for x in L.get('sendungen') or [])   # nie an einem Geraet, das nicht freigegeben ist
        if ist is not None and ist > 0.5 and not self._fremd and not kz.get('hand_seit') and kz.get('geschrieben') != 'on' \
                and (eigen or (neu_ and self.uebernahme and not kz.get('geschrieben'))):   # spaet gemeldet, oder der Zustand ging verloren (eingeschaltet, nie gelesen): unserer
            kz['geschrieben'], kz['bis'] = 'on', t + self.ablauf_s()
            kz.setdefault('lauf_start', t)
            hin.append('Leistung %.0f W ist unsere%s' % (ist, ' (spaet gemeldet)' if eigen else ' (Zustand verloren)'))
        r = super(LeistungTeil, self)._lesen_schalter(zustand, t, hin)
        if r is False or self._fremd:
            return r
        if ist is None or ist <= 0.5:
            L.pop('wert_w', None)
            return r
        gw = _zahl(L.get('wert_w'))
        if eigen and not kz.get('hand_seit'):   # einer der letzten eigenen Werte (die Entity meldet spaet): unserer
            L['wert_w'] = gw = ist
        if gw is not None and abs(ist - gw) > tol and kz.get('geschrieben') == 'on' and not kz.get('hand_seit'):
            for x in ('geschrieben', 'verlangt', 'verlangt_wand', 'bis'):
                kz.pop(x, None)
            L.pop('wert_w', None)
            kz['hand_seit'], kz['hand'] = t, '%s steht auf %s (von Hand)' % (self._entity(), _state(self._werte, self._entity()))
            self._pausiert[k['id']] = kz['hand']
            self._abgelaufen = []
            hin.append('Leistung %.0f W von Hand -- das Geraet ruht' % ist)
        return r

    def ist_kurz(self):
        return {self._entity(): _zahl(_state(self._werte, self._entity()))}

    def entscheiden(self, soll, zustand):
        E = super(LeistungTeil, self).entscheiden(soll, zustand)
        z_ = self._werte.get(self._entity())
        if isinstance(z_, dict) and self.ha.einheit(z_) not in LS_EINHEITEN and self.ha.einheit_alt in LS_EINHEITEN and E.get('soll'):   # EINHEIT_WEG_V1: aus, mit Grund
            E['soll'], E['stufe'], E['grund'] = dict((k_, 'off') for k_ in E['soll']), 0, 'aus: Einheit von %s fehlt' % self._entity()
        te_ = E.setdefault('teile', {})
        L = dict(ls_werte(self.g_echt), unten_w=self._ls_unten)
        ist = self.ha.ist_w(self._werte.get(self._entity()))
        an = (E.get('soll') or {}).get('leistung') == 'on'
        if not an:
            self._ls_p = 0.0
        elif (te_.get('probe') or {}).get('phase') == 'laeuft':
            self._ls_p = min(max(L['unten_w'], LS_PROBE_W), max(L['max_w'], L['unten_w']))
        else:
            v = te_.get('ueberschuss_jetzt')
            self._ls_p = leistung_soll(L, v if isinstance(v, (int, float)) else None, te_.get('ueberschuss_f'), ist, bool(ist and ist > 0.5), self._ls_nicht_rauf)
            if self._ls_ra > 0:   # auf dem Raster der Entity: sonst waere der gelesene Wert nie der gewollte
                self._ls_p = max(math.floor(self._ls_p / self._ls_ra + 1e-6) * self._ls_ra, self._ls_unten)
        te_['leistung'] = {'soll_w': round(self._ls_p), 'ist_w': None if ist is None else round(ist), 'eigen_w': None if self.ha.eigen_w is None else round(self.ha.eigen_w)}
        if an:
            gr, wt = str(E.get('grund')), '%d W' % round(self._ls_p)   # Klartext: basis/geraet_satz.py GRUENDE
            E['grund'] = gr.replace(', Stufe 1)', ', %s)' % wt, 1) if gr.startswith('laeuft (') and ', Stufe 1)' in gr else '%s; Leistung %s' % (gr, wt)
        zustand.setdefault('g_ls', {})['eigen_w'] = self.ha.eigen_w
        return E

    def abweichung(self, soll, ist, zustand):
        r = super(LeistungTeil, self).abweichung(soll, ist, zustand)
        self._ls_nur_wert = False
        k = self.kontakte()[0]
        if r or (self._E['soll'] or {}).get('leistung') != 'on' or k['id'] in self._pausiert or k['id'] in self._unlesbar:
            return r
        L, w = zustand.get('g_ls') or {}, ls_werte(self.g_echt)['wiederholen_s']
        t, um = self._jetzt or self.uhr(), _zahl(L.get('gesendet_um'))
        z = self._werte.get(self._entity())
        neu = abs(self._ls_p - (self.ha.ist_w(z) or 0.0)) > 0.5
        if neu or (w > 0 and (um is None or t - um >= w - 5.0)):   # neuer Wert, oder derselbe noch einmal (Ablaufzeit am Geraet)
            kz = (zustand.get('g_kontakte') or {}).get(k['id']) or {}
            self._diff, self._ls_nur_wert = [(k['entity'], 'on', k['id'])], kz.get('geschrieben') == 'on'
            return True
        return False

    def _dienst(self, eid, ziel, gesendet):
        if '#' not in str(eid):
            return super(LeistungTeil, self)._dienst(eid, ziel, gesendet)
        self._frist()
        self._vor_dienst()   # FREMD_HA_V1: vor JEDEM schreibenden Dienst
        self._ls_ziel = 0.0 if ziel == 'off' else self._ls_p
        S = self._z.setdefault('g_ls', {}).setdefault('sendungen', [])
        self._z['g_ls']['einheit'] = self.ha.einheit_alt   # EINHEIT_WEG_V1
        S.append([self._ls_ziel, self.uhr()])
        self.speichern()   # vor dem Dienst: stirbt der Lauf danach, ist der Wert trotzdem unserer
        a, d, self._ls_ziel = self.ha.stellen(self._ls_ziel)
        S[-1][0] = self._ls_ziel
        d['antwort'] = str(a or '')[:60]
        gesendet.append(d)

    def _neu_gestellt(self, zustand):   # GERAET_ANGESAGT_V1: der Schutz stellt sie von jedem Wert auf 0
        if self._ls_nur_wert or self._unsere_nicht_normal(zustand) or self._ls_p <= 0:
            return []
        return [(d_, self._entity(), round(self._ls_p * (self.ha.faktor(self._werte.get(self._entity())) or 1.0), 4), 0.0) for d_ in self._diff if d_[1] == 'on']

    def schreiben(self, soll, ist, zustand):
        L = zustand.setdefault('g_ls', {})
        L['gesendet_um'] = self.uhr()
        ist_ = self.ha.ist_w(self._werte.get(self._entity()))
        if ist_ is None or abs(ist_ - self._ls_p) > 0.5 or 'um' not in L:   # nur ein NEUER Wert macht die Messung alt, nicht das Wiederholen
            L['um'] = L['gesendet_um']
        if not self._ls_nur_wert:
            return super(LeistungTeil, self).schreiben(soll, ist, zustand)
        gesendet = []   # nur der Wert: der gedachte Kontakt bleibt an (kein neuer Start, der Mindestlauf laeuft weiter)
        self.speichern()
        self._dienst(self._diff[0][0], 'on', gesendet)
        return {'ok': True, 'gesendet': gesendet}

    def zuruecklesen(self, soll, zustand):
        ziel, L = self._ls_ziel, zustand.setdefault('g_ls', {})
        vor = _zahl(L.get('wert_w'))
        t0 = self.mono()
        while True:
            self._frist()
            z = self.ha.zustand(self._entity())
            w = self.ha.ist_w(z) if isinstance(z, dict) else None
            da = w is not None and ziel is not None and (abs(w - ziel) <= self.ha.tol_w(z) if ziel > 0 else w <= 0.5)
            if da or self.mono() - t0 >= ZURUECK_WARTE_S:
                break
            self._warte(0.5)
        begrenzt = not da and bool(ziel) and w is not None and w > 0.5 and (vor is None or abs(w - vor) > self.ha.tol_w(z))
        if not da and not begrenzt:
            return {'ok': False, 'fehler': '%s nach %.0f s nicht auf %.0f W -- wird wiederholt' % (self._entity(), self.mono() - t0, ziel or 0.0)}
        if ziel:
            L['wert_w'] = w
        else:
            L.pop('wert_w', None)
        if not self._ls_nur_wert:
            for d_ in self._diff:
                kz = zustand.setdefault('g_kontakte', {}).setdefault(d_[2], {})
                self._bestaetigen_kontakt(kz, d_[1], _zahl(kz.get('verlangt_wand')))
        return {'ok': True, 'hinweise': ['%s nach %.1f s' % ('das Geraet begrenzt auf %.0f W' % w if begrenzt else 'bestaetigt', self.mono() - t0)]}

    def _normal_stellen(self, zustand, liste, grund):
        self._ls_nur_wert = False
        return super(LeistungTeil, self)._normal_stellen(zustand, liste, grund)

    def stellt_hier(self, zustand):
        if not self._unsere_nicht_normal(zustand):
            return {}
        return {self._entity(): _zahl(_state(self._werte, self._entity()))}


# ---------------- FERNSTART_V1 (HAUSHALT_START_V1): Haushaltsgeraet mit Start-Knopf in HA (Miele, Home Connect, ...) ----------------
# schalten {art fernstart, kontakte [{id start, entity <button|input_button|script>}], status {entity, bereit [..], laeuft [..]} | null}. Die Regel
# (_entscheide_einmal) sieht EINEN gedachten Kontakt 'start': 'on' = einmal druecken, 'off' = nichts tun. Der Treiber drueckt nur, wenn das Geraet
# startbereit ist und noch nicht laeuft, hoechstens FS_DRUECKE-mal je Anmeldung im Abstand FS_WIEDER_S; danach Grund + Fehler ("bitte am Geraet
# starten"). Nie stop/pause: Normalzustand, Herzschlag, Rueckzug und Beenden stellen nichts zurueck (ein laufendes Programm gehoert dem Geraet).
def fs_nicht_gesendet(x):
    """NICHT_GESENDET_V1: ist bewiesen, dass der Befehl Home Assistant nie erreichte? Nur zwei Faelle: das Schreibtor nahm keine Verbindung an (die App wird gerade
    gestoppt oder getauscht), oder es bzw. Home Assistant wies ihn mit 403 ab, bevor etwas geschah. Alles andere (Zeit abgelaufen, 5xx, Verbindung mittendrin weg): nein."""
    if isinstance(x, urllib.error.HTTPError):
        return x.code == 403
    return isinstance(x, ConnectionRefusedError) or isinstance(getattr(x, 'reason', None), ConnectionRefusedError)


class FernstartTeil(GeraetTeil):
    """FERNSTART_V1: der Start-Knopf als gedachter Kontakt"""

    def _senden(self, zustand, vorher, dom, dn, daten):
        """NICHT_GESENDET_V1: gemerkt ist der Befehl schon (ein Absturz sendet nie doppelt). Kam er sicher nicht an, gilt der Merker von vorher, der naechste Lauf holt ihn nach."""
        try:
            return self.ha.dienst(dom, dn, daten)
        except OSError as x:
            if fs_nicht_gesendet(x):
                for k, v in vorher.items():
                    if v is None:
                        zustand.pop(k, None)
                    else:
                        zustand[k] = v
                self.speichern()
            raise

    def _knopf(self):
        K = self.kontakte()
        return K[0].get('entity') if K and isinstance(K[0], dict) else None

    def lesen(self, zustand):
        self._test_start(zustand)
        return super(FernstartTeil, self).lesen(zustand)

    def _test_start(self, zustand):
        """TEST_START_V1: der Schalt-Test hat den Start gesendet (vor dem Senden festgehalten in test_start.json, nur er schreibt sie). Fuer die Regel ist das ein gesendeter Start wie unserer:
        endet der Test, ohne dass jemand den Lauf sah, folgt nie ein zweiter Befehl. Jede Zeit genau einmal. Wirft nie."""
        um = fs_test_start(self.ablage) if self.ablage else None
        lief = um is not None and fs_test_start(self.ablage, 'lief') is not None   # TEST_LIEF_V1: der Test sah es laufen -> die naechste Waesche ist eine neue
        S = zustand.get('g_start')
        if um is not None and um == zustand.get('g_test_um') and isinstance(S, dict) and S.get('um') == um and not S.get('lief'):
            zustand['g_start'] = dict(S, nein=fs_test_start(self.ablage, 'kein_lauf'), lief=lief)
        if um is None or um <= (_zahl(zustand.get('g_test_um')) or 0.0) or self.uhr() - um >= FS_MERKER_S:
            return
        zustand['g_test_um'] = um
        a = (self.umfeld or {}).get('anmeldung') if isinstance(self.umfeld, dict) else None
        seit = a.get('seit') if isinstance(a, dict) else (zustand.get('g_einmal') or {}).get('seit')
        F = zustand.get('g_fernstart') if isinstance(zustand.get('g_fernstart'), dict) else {}
        F = dict(F) if F.get('seit') == seit else {}
        zustand['g_fernstart'] = dict(F, seit=seit, druecke=list(F.get('druecke') or []) + [um], test=True)
        if fs_programm(self.g):
            zustand['g_start'] = {'um': um, 'seit': seit, 'lief': lief}
        else:
            zustand['g_nachlauf'] = True

    def _lesen_schalter(self, zustand, t, hin):   # der Knopf hat keinen An/Aus-Stand: lesbar = die Entity gibt es in HA
        zustand.setdefault('g_kontakte', {})
        self._unlesbar, self._pausiert = [], {}
        return None if self._knopf() in self._werte else False

    def ist_kurz(self):
        L = ((self._E or {}).get('teile') or {}).get('fernstart') or {}
        return {'start': 'laeuft' if L.get('aktiv') else ('bereit' if L.get('bereit') else 'wartet'), 'lage': L.get('lage')}

    def abweichung(self, soll, ist, zustand):
        E = self.entscheiden(soll, zustand)
        self._diff = []
        L = (E.get('teile') or {}).get('fernstart') or {}
        if E['soll'].get('start') != 'on' or L.get('aktiv') or not L.get('bereit') or (zustand.get('g_einmal') or {}).get('ueber'):   # ueber: er lief schon -- nie ein zweiter Lauf
            return False
        seit = (zustand.get('g_einmal') or {}).get('seit')
        F = zustand.get('g_fernstart') if isinstance(zustand.get('g_fernstart'), dict) else {}
        if F.get('seit') != seit:
            F = {'seit': seit, 'druecke': []}
        zustand['g_fernstart'] = F
        dr = [x for x in F.get('druecke') or [] if isinstance(x, (int, float))]
        t = self._jetzt or self.uhr()
        wk = [x for x in F.get('geweckt') or [] if isinstance(x, (int, float))]
        if L.get('schlaeft'):   # FS_PROGRAMM_V1: erst wecken, im naechsten Lauf starten
            if wk and t - wk[-1] < FS_WIEDER_S:
                E['grund'] = '%s; geweckt um %s -- wartet auf das Geraet' % (E['grund'], _hhmm(wk[-1]))
                return False
            if len(wk) >= FS_WECKE:
                E['grund'] = 'Geraet laesst sich nicht wecken (%d-mal versucht) -- bitte am Geraet starten' % len(wk)
                E['fehler'] = True
                return False
            self._diff = [((self.g.get('schalten') or {})['wecken']['entity'], 'druck', 'wecken')]
            return True
        einmal = bool(F.get('test') or fs_programm(self.g) or fs_aktion(self.g)) or str(self._knopf()).split('.', 1)[0] not in ('button', 'input_button')   # eine traege Cloud liefe sonst zweimal
        if dr and t - dr[-1] < (FS_ANLAUF_S if einmal else FS_WIEDER_S):
            E['grund'] = '%s; gedrueckt um %s -- wartet auf den Anlauf' % (E['grund'], _hhmm(dr[-1]))
            return False
        if len(dr) >= (1 if einmal else FS_DRUECKE):
            E['grund'] = 'Fernstart %d-mal gedrueckt, Geraet startet nicht -- bitte am Geraet starten' % len(dr)
            E['fehler'] = True
            return False
        self._diff = [(self._knopf(), 'druck', 'start')]
        return True

    def schreiben(self, soll, ist, zustand):
        gesendet = []
        dom, dn, _d, f_ = fs_befehl(self.g, 0)
        if not dn:
            return {'ok': False, 'fehler': f_, 'gesendet': gesendet}
        L = ((self._E or {}).get('teile') or {}).get('fernstart') or {}
        P = fs_programm(self.g)
        if L.get('schlaeft'):   # FS_PROGRAMM_V1: nur einschalten, nie ausschalten
            w = self.g['schalten']['wecken']['entity']
            self._frist()
            self._vor_dienst()
            vor_ = {k: copy.deepcopy(zustand.get(k)) for k in ('g_fernstart', 'g_programm')}   # NICHT_GESENDET_V1
            zustand.setdefault('g_fernstart', {'seit': (zustand.get('g_einmal') or {}).get('seit'), 'druecke': []}).setdefault('geweckt', []).append(self.uhr())
            zustand['g_programm'] = dict(zustand.get('g_programm') or {}, geweckt='warte', geweckt_um=self.uhr())
            self.speichern()
            try:
                a = self._senden(zustand, vor_, w.split('.', 1)[0], 'turn_on', {'entity_id': w})
            except OSError as x:   # WECK_ANTWORT_V1 (24.12.: Zeit abgelaufen und HTTP 500, die Maschine wachte trotzdem auf): ob sie wach ist, sieht der naechste Lauf; sonst weckt er einmal nach und meldet es
                if fs_nicht_gesendet(x):
                    raise
                a = 'ohne Bestaetigung: %s' % str(x)[:40]
            return {'ok': True, 'gesendet': [{'dienst': '%s.turn_on' % w.split('.', 1)[0], 'daten': {'entity_id': w}, 'antwort': str(a or '')[:60]}]}
        dom, dn, daten, f_ = fs_befehl(self.g, L.get('nummer'))
        if f_:
            return {'ok': False, 'fehler': f_, 'gesendet': gesendet}
        self._frist()
        self._vor_dienst()   # FREMD_HA_V1: vor JEDEM schreibenden Dienst
        vor_ = {k: copy.deepcopy(zustand.get(k)) for k in ('g_fernstart', 'g_start', 'g_nachlauf')}   # NICHT_GESENDET_V1
        F = zustand.setdefault('g_fernstart', {'seit': (zustand.get('g_einmal') or {}).get('seit'), 'druecke': []})
        if not P:
            zustand['g_nachlauf'] = True   # NACH_LAUF_V2
        if P:
            zustand['g_start'] = {'um': self.uhr(), 'seit': (zustand.get('g_einmal') or {}).get('seit'), 'lief': False}
        F.setdefault('druecke', []).append(self.uhr())   # vor dem Senden gemerkt: ein Absturz danach drueckt nie doppelt
        self.speichern()
        a = self._senden(zustand, vor_, dom, dn, daten)
        gesendet.append({'dienst': '%s.%s' % (dom, dn), 'daten': daten, 'antwort': str(a or '')[:60]})
        return {'ok': True, 'gesendet': gesendet}

    def zuruecklesen(self, soll, zustand):   # den Anlauf prueft der naechste Lauf (Status/Leistung), nicht dieser
        return {'ok': True, 'hinweise': ['Start gedrueckt -- den Anlauf prueft der naechste Lauf']}

    def _unsere_nicht_normal(self, zustand):   # ein Druck steht nicht: nichts zurueckzustellen
        return []

    def _neu_gestellt(self, zustand):
        return []

    def _normal_stellen(self, zustand, liste, grund):
        return True, []

    def ablauf(self, zustand):
        return None

    def stellt_hier(self, zustand):
        return {}


class _Alle(list):
    """WP_ABSICHT_AUSKUNFT_V1 (WP_GERAET par. 0): die Absicht des Stellwegs sg_ready ist fuer die WP nur Auskunft -- jedes Wort und jeder
    Zusatz wird angenommen und nie gestellt (der Plan kommt ueber sensor.verteiler in die Formel). Im Kanal steht ['*']."""

    def __init__(self):
        list.__init__(self, ['*'])

    def __contains__(self, x):
        return True


class _FremdAbbruch(Exception):
    pass


def ist_wp(g):
    """TREIBER_GERAET_V3: ein Geraet mit schalten.profil UND ziel.art speicher UND ziel.regel aus WP_REGELN (sonst bleibt die PROFIL_SPERRE_V1)"""
    sch = g.get('schalten') if isinstance(g, dict) and isinstance(g.get('schalten'), dict) else {}
    z = g.get('ziel') if isinstance(g, dict) and isinstance(g.get('ziel'), dict) else {}
    return bool(sch.get('profil')) and z.get('art') == 'speicher' and z.get('regel') in WP_REGELN


def wp_regel_holen():
    """die Regel von Strang R (basis/wp_regel.py, WP_REGEL_V1): start_bedingung, stop_bedingung, stop_freigabe -- erst beim Gebrauch geladen"""
    from basis import wp_regel
    return wp_regel


def _jfloat(v, d):   # Jinja '| float(d)' wie HA (forgiving_float_filter)
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def _jstates(W, eid):   # Jinja states(): eine fehlende Entity ist 'unknown'
    z = _z(W, eid)
    return 'unknown' if z is None else str(z.get('state'))


def _jattr(W, eid, a):   # Jinja state_attr()
    z = _z(W, eid)
    return None if z is None else (z.get('attributes') or {}).get(a)


def _num_ha(W, eid):   # Bedingung numeric_state: unavailable/unknown/keine Zahl -> None (die Bedingung ist dann falsch)
    z = _z(W, eid)
    s = None if z is None else z.get('state')
    if s is None or s in ('unavailable', 'unknown'):
        return None
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def _sauber(o):
    return json.loads(json.dumps(o, default=str))


def wp_kontakt(g):
    k = ((g.get('schalten') or {}).get('kontakte') or [{}])[0]
    return k.get('entity') if isinstance(k, dict) else None


def wp_w(g, werte, regel=None):
    """WP_GERAET par. 1/2: ziel.w -> {schluessel: Zahl | None} wie 'states(entity) | float(none)' -- unlesbar = None, die Vorgabe der Vorlage
    setzt die Regel (wp_regel.VORGABE). Mit der Regel: ihr loese_w (genau ihre Jinja-Semantik); sonst gleichwertig hier."""
    zw = (g.get('ziel') or {}).get('w') or {}
    f = getattr(regel, 'loese_w', None) if regel is not None else None
    if f is not None:
        return f(zw, werte)
    r = {}
    for k, v in zw.items():
        if isinstance(v, dict):
            z = _z(werte, v.get('entity')) if v.get('entity') else None
            r[k] = _jfloat(('unknown' if z is None else z.get('state')) if v.get('entity') else v.get('vorgabe'), None)
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            r[k] = float(v)
        else:
            r[k] = None
    return r


def _w_ent(g, k):
    v = ((g.get('ziel') or {}).get('w') or {}).get(k)
    return v.get('entity') if isinstance(v, dict) else None


def wp_plan_frisch(W, eid, t):
    """die Vorlage der Bedingung GRENZSTART_V1 woertlich: _v is not none and ((now - as_timestamp(stand, 0)) / 60) <= 30 and
    (status | string).startswith('OK') and wp_freigabe in ['an', 'aus']"""
    z = _z(W, eid)
    if z is None:
        return False
    a = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
    st = _t(a.get('stand')) if isinstance(a.get('stand'), str) else (_zahl(a.get('stand')) if a.get('stand') is not None else None)
    st = 0.0 if st is None else st
    return (t - st) / 60.0 <= WP_PLAN_FRISCH_MIN and str(a.get('status')).startswith('OK') and a.get('wp_freigabe') in ('an', 'aus')


def wp_decke(g, werte, w, t):
    """DECKE_EINE_V1: -> (Decke kWh | None, Quelle). Einstellung = ziel.w puffer_stopp_kwh (Entity wie numeric_state; ohne Entity die Vorgabe);
    mit frischem Plan (wp_plan_frisch) und attr decke_kwh > 0 gilt min(Einstellung, Plan) -- die Einstellung ist die Obergrenze, der Plan rechnet
    mit derselben Zahl; Einstellung unlesbar -> die des Plans; ohne frischen Plan die Einstellung. Schalter WP_DECKE_EINE aus -> nur die Einstellung."""
    ent = _w_ent(g, 'puffer_stopp_kwh')
    ps = _num_ha(werte, ent) if ent is not None else w.get('puffer_stopp_kwh')
    if not WP_DECKE_EINE:
        return ps, 'Einstellung'
    ve = ((g.get('ziel') or {}).get('e') or {}).get('verteiler')
    if not wp_plan_frisch(werte, ve, t):
        return ps, 'Einstellung (kein frischer Plan)'
    dk = _zahl(_jattr(werte, ve, 'decke_kwh'))
    if dk is None or dk <= 0:
        return ps, 'Einstellung (Plan ohne Decke)'
    if ps is None or dk < ps:
        return dk, 'Plan %.1f kWh' % dk
    return ps, 'Einstellung (Plan %.1f kWh)' % dk


def _hhmm(t):
    return dt.datetime.fromtimestamp(t).strftime('%H:%M')


def wp_lauf_werte(prof):   # ISG_PRUEF_V1
    """-> {entity: wert} der Lauf-Werte (Schritte set_value/select_option in halten.ein des aufgeloesten Profils, d. h. Heartbeat A); {} ohne"""
    out = {}
    for s in ((prof or {}).get('halten') or {}).get('ein') or []:
        if isinstance(s, dict) and s.get('dienst') in ISG_DIENSTE and isinstance(s.get('entity'), str) and 'wert' in s:
            out[s['entity']] = s['wert']
    return out


def wp_isg_abweichung(werte, lauf_werte):   # ISG_PRUEF_V1
    """-> ['<entity> x statt y', ...] die lesbaren Lauf-Parameter, die vom Lauf-Wert abweichen (Zahl: mehr als 0.01, sonst Text). Unlesbares zaehlt
    nicht (Nachschreiben hilft dort nicht; Heartbeat A bleibt alle 5 min)."""
    ab = []
    for e_, w_ in sorted((lauf_werte or {}).items()):
        z = _z(werte, e_)
        s_ = (z or {}).get('state') if isinstance(z, dict) else None
        if s_ is None or str(s_) in ('unknown', 'unavailable', ''):
            continue
        a_, b_ = _zahl_t(s_), _zahl_t(w_)
        gleich = (abs(a_ - b_) <= 0.01) if (a_ is not None and b_ is not None) else str(s_) == str(w_)
        if not gleich:
            ab.append('%s %s statt %s' % (e_.split('.', 1)[-1][:40], s_, w_))
    return ab


def _zahl_t(x):   # ISG_PRUEF_V1: Zahl aus Zahl oder Text, sonst None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _probe_wp_lage(Z, probe, werte, e, t):   # PROBE_V1 (par. 3.3): Auftrag und Merker Z['probe'] {seit, bis, gestartet, start_t, ende, fertig_t}
    P = probe if isinstance(probe, dict) else None
    aktiv = bool(P and P.get('aktiv') and not P.get('abgelehnt') and not P.get('gesperrt'))
    M = Z.get('probe') if isinstance(Z.get('probe'), dict) else None
    if aktiv and (M is None or M.get('seit') != P.get('seit')):
        M = Z['probe'] = {'art': P.get('art'), 'seit': P.get('seit'), 'bis': P.get('bis'), 'gestartet': False}
    elif aktiv:
        M['bis'] = P.get('bis')
    L = Z.get('lauf') if isinstance(Z.get('lauf'), dict) else {}
    p_lauf = bool(L.get('probe'))
    pb_ = _zahl(L.get('probe_bis'))   # PROBE_V1 (ZP SOLL 5): die Frist des Auftrags, der den Lauf gestartet hat (hoechstens 60 min ab Lauf-Beginn)
    l_aktiv = aktiv and p_lauf and (pb_ is None or t < pb_)
    return {'P': P, 'aktiv': aktiv, 'M': M, 'lauf': p_lauf, 'lauf_aktiv': l_aktiv, 'unterdrueckt': l_aktiv, 'trotz': bool(P and P.get('trotz_sperre') is True)}   # TROTZDEM_V1


def _probe_ml(g, werte, w, t):   # PROBE_V1: Mindestlauf (min) wie der Rueckzug: schutz.min_lauf_min, sonst ziel.w mindestlauf_min, sonst 45 (Vorlage)
    v = None
    try:
        x = (g.get('schutz') or {}).get('min_lauf_min')
        v = verweis(x, werte, t) if x is not None else None
    except Exception:
        v = None
    v = (w or {}).get('mindestlauf_min') if v is None else v
    return 45.0 if v is None else float(v)


def _probe_wp_phase(PZ, Z, akt, grund, st, fo, t):   # PROBE_V1: das Feld probe des Kanals der WP (rein; pflegt den Merker)
    P, M = PZ['P'], PZ['M']
    if P is None and M is None:
        return None
    Q = P or M
    a_ = akt or {}
    if PZ['lauf'] and st == 'on' and not PZ['lauf_aktiv'] and (PZ['aktiv'] or not (P is not None and P.get('aktiv') and (P.get('abgelehnt') or P.get('gesperrt')))):
        return _probe_text(Q, 'endet', PZ.get('ende') or grund)   # ZP SOLL 5: Frist des Lauf-Auftrags vorbei (auch bei Ersatz-Probe)
    if (a_.get('grund') == 'probe' and a_.get('folge') == 'aus') or (isinstance(fo, dict) and fo.get('grund') == 'probe' and fo.get('art') == 'aus'):
        return _probe_text(Q, 'endet', 'Folge aus laeuft')
    if PZ['aktiv']:
        if not M.get('gestartet'):
            if PZ.get('beob'):
                return _probe_text(Q, 'laeuft', 'Lauf lief schon, Probe beobachtet')
            return _probe_text(Q, 'abgelehnt', PZ.get('nein') or grund)
        if PZ['lauf'] and a_.get('folge') in ('aus', 'c'):
            M['ende'] = grund
            return _probe_text(Q, 'fertig', 'Test beendet: %s' % grund)
        if PZ['lauf'] and st == 'on':
            return _probe_text(Q, 'laeuft', 'Probe-Lauf seit %s bis %s; %s' % (
                _hhmm(_zahl((Z.get('lauf') or {}).get('start')) or t), _hhmm(_zahl((Z.get('lauf') or {}).get('probe_bis')) or _t(Q.get('bis')) or t),
                ('Stopp-Freigabe zaehlt (%s)' % ', '.join(PZ['stopp_teile'])) if PZ.get('stopp_teile')
                else 'Stopp-Freigabe ausgesetzt (Netzbezug, Plan, Akku-Plan)'))
        if a_.get('grund') == 'probe' or (isinstance(fo, dict) and fo.get('grund') == 'probe' and fo.get('art') == 'ein'):
            return _probe_text(Q, 'laeuft', 'Start: Folge ein')
        return _probe_text(Q, 'fertig', 'Test beendet: %s' % (M.get('ende') or 'Lauf beendet (Kontakt aus)'))
    if P is not None and P.get('aktiv') and not PZ['lauf'] and (P.get('abgelehnt') or P.get('gesperrt')):
        return _probe_text(P, 'abgelehnt', P.get('abgelehnt') or P.get('gesperrt'))
    if PZ['lauf'] and st == 'on':
        return _probe_text(Q, 'endet', PZ.get('ende') or grund)
    if (a_.get('grund') == 'probe' and a_.get('folge') == 'aus') or (isinstance(fo, dict) and fo.get('grund') == 'probe' and fo.get('art') == 'aus'):
        return _probe_text(Q, 'endet', 'Folge aus laeuft')
    if M is None:
        b_ = P.get('bis_t')
        if b_ is not None and b_ <= t < b_ + PROBE_FERTIG_S and not P.get('abgelehnt'):
            return _probe_text(P, 'fertig', 'Frist vorbei -- die Probe hat nicht gestartet')
        return None
    ft = _zahl(M.get('fertig_t'))
    if ft is None:
        M['fertig_t'] = t
    elif P is None or t >= ft + PROBE_FERTIG_S:
        Z.pop('probe', None)
        return None
    return _probe_text(Q, 'fertig', 'Frist vorbei -- %s' % (M.get('ende') or ('Folge aus nach dem Mindestlauf' if M.get('gestartet') else 'die Probe hat nicht gestartet')))


def entscheide_wp(geraet, werte, zustand, jetzt, regel=None, harmlos=None, lauf_werte=None, probe=None):
    """WP_GERAET par. 3.1/3.2 (rein, ohne HA, ohne Datei, ohne Uhr): die Steuerung als Regel je Lauf und der Heartbeat an Lauf-Minuten % 5.
    zustand = der Treiber-Zustand (gelesen wird zustand['g_wp'], NICHT veraendert; der neue steht im Ergebnis 'zustand'). harmlos = Grund
    (Motor-Stopp): dann kein Start, kein Totmann, kein Zweig A. -> {aktion: None | {folge, grund, totmann, unterbricht, meldung_c}, formel,
    grund, zustand, fehler, teile, stufe}. Hoechstens eine Entscheidung je Lauf; Folge 'ein' aelter als 10 min wird verworfen.
    PROBE_V1: probe = der Auftrag (dev.probe, mit 'gesperrt', wenn der Treiber nicht stellen darf) oder None; dann dazu E['probe'] (Feld des Kanals)."""
    t = _epoch(jetzt)
    g = geraet
    zv = (zustand or {}).get('g_wp')
    Z = _kopie(zv) if isinstance(zv, dict) else {}
    lz = _zahl(Z.get('lauf_t'))   # START_LUECKE_V1: nach einer Luecke (App aus, Test-Sperre, HA unlesbar) beginnt die Entprellung neu -- wie HA nach einem Neustart
    if lz is not None and t - lz > WP_LUECKE_S:
        for k_ in ('start_an', 'start_seit', 'freigabe_seit', 'weich_hoch_seit', 'weich_tief_seit'):
            Z.pop(k_, None)
    Z['lauf_t'] = t
    e = (g.get('ziel') or {}).get('e') or {}
    K = wp_kontakt(g)
    teile = {}
    E = {'aktion': None, 'formel': None, 'grund': None, 'zustand': Z, 'fehler': False, 'teile': teile, 'stufe': 0}
    st = _state(werte, K)
    E['stufe'] = 1 if st == 'on' else 0
    try:
        r = regel if regel is not None else wp_regel_holen()
        w = wp_w(g, werte, r)
        s_an, s_t = r.start_bedingung(e, w, werte, t, bool(Z.get('start_an')))
        p_an, p_t = r.stop_bedingung(e, w, werte, t)
        f_an, f_t = r.stop_freigabe(e, w, werte, t, bool(p_an))
        s_an, p_an, f_an = bool(s_an), bool(p_an), bool(f_an)
        E['formel'] = {'start': {'an': s_an, 'teile': _sauber(s_t)}, 'stop': {'an': p_an, 'teile': _sauber(p_t)},
                       'freigabe': {'an': f_an, 'teile': _sauber(f_t)}}
    except Exception as x:
        E['fehler'] = True
        E['grund'] = 'Regel: %s -- keine Entscheidung' % rahmen.fehler_text(x, 120)
        return E
    PZ = _probe_wp_lage(Z, probe, werte, e, t) if PROBE else None   # PROBE_V1 (par. 3.3)
    if PZ is not None and PZ['unterdrueckt']:   # PROBE_WP_STOPP_V1: Freigabe im Probe-Lauf = f_an UND (stop_soc ODER stop_ziel ODER blind ODER _halt)
        PZ['stopp_teile'] = [k_ for k_ in PROBE_WP_STOPP if (p_t or {}).get(k_) and not (PZ['trotz'] and k_ in PROBE_TROTZ)] or (['_halt'] if _state(werte, e.get('angehalten')) == 'on' else [])
        if not PZ['stopp_teile']:
            f_an = False   # PROBE_WP_STOPP_V1: Netzbezug, Plan und Akku-Plan halten den Test nicht an (E['formel'] bleibt die echte Formel)

    def seit(name, bed):
        if bed:
            if _zahl(Z.get(name)) is None:
                Z[name] = t
        else:
            Z.pop(name, None)

    def lang(name, s):
        v = _zahl(Z.get(name))
        return v is not None and t - v >= s
    Z['start_an'] = s_an
    seit('start_seit', s_an)
    seit('freigabe_seit', f_an)
    elev = _jfloat(_jattr(werte, e.get('sonne'), 'elevation'), 0.0)
    seit('weich_hoch_seit', f_an and elev >= WP_SONNE_GRAD)
    seit('weich_tief_seit', f_an and elev < WP_SONNE_GRAD)
    P, PA = _num_ha(werte, e.get('puffer_kwh')), _num_ha(werte, _w_ent(g, 'puffer_start_kwh'))
    PS, PSQ = wp_decke(g, werte, w, t)   # DECKE_EINE_V1: eine Decke fuer Stopp hart, Heartbeat A/C, Probe und Start
    if _w_ent(g, 'puffer_start_kwh') is None:
        PA = w.get('puffer_start_kwh')
    ueber = P is not None and PS is not None and P > PS
    seit('puffer_ueber_seit', ueber)
    res = w.get('akku_reserve')
    akku = _jfloat(_jstates(werte, e.get('soc')), 0.0) < (15.0 if res is None else res) and _jfloat(_jstates(werte, e.get('entlade_w')), 999.0) > WP_AKKU_ENTLADE_W
    if (p_t or {}).get('akku_blind'):   # AKKU_BLIND_V1: der Akku deckt eine Wolke, wie voll er ist, weiss niemand -- angehalten wird nach dem Mindestlauf (stop_soc), nie hart, sonst taktet sie
        akku = False
    if PZ is not None and PZ['lauf_aktiv'] and PZ['trotz']:   # TROTZDEM_V1
        akku = False
    seit('akku_hart_seit', akku)
    vd = _state(werte, e.get('verdichter'))
    vd_lc = _t((_z(werte, e.get('verdichter')) or {}).get('last_changed'))
    pv, plc = Z.get('vd'), _zahl(Z.get('vd_lc'))
    if vd == 'off' and (pv == 'on' or (pv == 'off' and plc is not None and vd_lc is not None and vd_lc > plc + 0.5)):   # Flanke an -> aus
        Z['satt'] = {'t': vd_lc if vd_lc is not None else t, 'bewertet': False}
    elif vd != 'off' and isinstance(Z.get('satt'), dict) and not Z['satt'].get('bewertet'):
        Z.pop('satt', None)   # wieder an (oder unlesbar) vor den 5 min: der Ausloeser 'for' bricht ab
    Z['vd'], Z['vd_lc'] = vd, vd_lc
    aktiv = _state(werte, e.get('aktiv'))
    plan = wp_plan_frisch(werte, e.get('verteiler'), t)
    pause = _zahl((g.get('schutz') or {}).get('pause_min'))
    pause = WP_PAUSE_MIN if pause is None else pause
    vd_aus_lang = vd == 'off' and vd_lc is not None and t - vd_lc >= pause * 60.0
    teile.update({'kontakt': st, 'aktiv': aktiv, 'plan_frisch': plan, 'puffer': P, 'puffer_start': PA, 'puffer_stopp': PS, 'decke_quelle': PSQ, 'sonne': elev,
                  'akku_hart': akku, 'verdichter': vd, 'verdichter_aus_lang': vd_aus_lang, 'pause_min': pause})
    # --- Folge, die liegt
    f = Z.get('folge') if isinstance(Z.get('folge'), dict) else None
    hin = []
    if f and f.get('art') == 'ein' and t - (_zahl(f.get('begonnen')) or t) > WP_EIN_VERWERFEN_S:
        hin.append('Folge ein (begonnen %s) aelter als 10 min -- verworfen, Heartbeat A/B richtet es' % _hhmm(_zahl(f.get('begonnen')) or t))
        Z.pop('folge', None)
        f = None
    if f and f.get('art') == 'isg_nach' and (st != 'on' or harmlos or t - (_zahl(f.get('begonnen')) or t) > ISG_FOLGE_MAX_S):   # ISG_PRUEF_V1 (ZP SOLL 1)
        hin.append('Folge isg_nach verworfen (%s) -- Lauf-Werte nur bei laufender WP' % ('Kontakt %s' % st if st != 'on' else 'Motor-Stopp' if harmlos else 'aelter als %.0f s' % ISG_FOLGE_MAX_S))
        Z.pop('folge', None)
        f = None
    # --- Steuerung: Stopp (nur bei Kontakt an)
    stopp = None
    sa = Z.get('satt') if isinstance(Z.get('satt'), dict) else None
    satt_faellig = bool(sa) and not sa.get('bewertet') and vd == 'off' and t - (_zahl(sa.get('t')) or t) >= WP_SATT_S
    if st == 'on':
        if lang('puffer_ueber_seit', WP_PUFFER_HART_S):
            stopp = ('hart', 'Stopp hart: Puffer %s kWh ueber der Decke %s seit %.0f s' % (P, PS, t - Z['puffer_ueber_seit']))
        elif lang('akku_hart_seit', WP_AKKU_HART_S):
            stopp = ('hart', 'Stopp hart: Akku unter der Reserve und Entladung (oder Quelle tot) seit %.0f s' % (t - Z['akku_hart_seit']))
        elif lang('weich_hoch_seit', WP_WEICH_HOCH_S) or lang('weich_tief_seit', WP_WEICH_TIEF_S):
            stopp = ('weich', 'Stopp weich: Freigabe an seit %.0f min (Sonne %.1f Grad)' % ((t - _zahl(Z.get('freigabe_seit') or t)) / 60.0, elev))
        elif satt_faellig:
            sa['bewertet'] = True
            rl = _jfloat(_jstates(werte, e.get('ruecklauf')), 99.0)
            zi = _jfloat(_jstates(werte, e.get('isg_ziel')), 0.0)
            un = _jfloat(_jstates(werte, e.get('isg_unten')), 99.0)
            teile['satt_ziel'] = {'ruecklauf': rl, 'ziel': zi, 'unten': un}
            if rl >= zi - WP_SATT_K or un >= WP_SATT_UNTEN_C:
                stopp = ('satt', 'Stopp satt: Verdichter 5 min aus, WPM am Ziel (Ruecklauf %.1f, Ziel %.1f, unten %.1f)' % (rl, zi, un))
            else:
                hin.append('satt nicht erfuellt (Ruecklauf %.1f, Ziel %.1f, unten %.1f) -- kein zweiter Versuch' % (rl, zi, un))
    elif satt_faellig:
        sa['bewertet'] = True
    c_sofort = st == 'on' and aktiv == 'off'

    def c_meldung():   # ZWEIGC_V1 hb_grund/hb_werte: Grund und Werte VOR dem Abschalten
        gr = []
        if f_an:
            gr.append('Freigabe seit %d min' % int((t - (_zahl(Z.get('freigabe_seit')) or t)) / 60.0))
        p_, d_ = _jfloat(_jstates(werte, e.get('puffer_kwh')), -1.0), (-1.0 if PS is None else PS)   # DECKE_EINE_V1: die Decke, mit der die Regel rechnet
        if d_ > 0 and p_ > d_:
            gr.append('Puffer %.1f kWh ueber Decke %.0f' % (p_, d_))
        if aktiv != 'on':
            gr.append('Manager %s' % _jstates(werte, e.get('aktiv')))
        lc_ = _t((_z(werte, K) or {}).get('last_changed'))
        wv = 'Freigabe=%s | Puffer=%s kWh (Decke %s) | Manager=%s | ISG=%s | Relais an seit %s min' % (
            'on' if f_an else 'off', _jstates(werte, e.get('puffer_kwh')), _jstates(werte, _w_ent(g, 'puffer_stopp_kwh')) if PSQ.startswith('Einstellung') else '%g' % PS,
            _jstates(werte, e.get('aktiv')), _jstates(werte, e.get('sg_zustand')), 'FEHLT' if lc_ is None else int((t - lc_) / 60.0))
        return ('Zweig C hat den Stopp NACHGEHOLT (%s). Werte VOR dem Abschalten: %s. Die Regel der App hat nicht gestoppt. Parameter '
                '(1/5/10/program) setzt Zweig B im naechsten Heartbeat zurueck.' % (' + '.join(gr) if gr else 'kein Grund mehr lesbar', wv))
    akt, grund = None, None
    if f:
        if stopp and f.get('art') in WP_STOPPBAR:
            akt = {'folge': 'aus', 'grund': stopp[0], 'unterbricht': f.get('art')}
            grund = '%s -- unterbricht Folge %s' % (stopp[1], f.get('art'))
        elif c_sofort and f.get('art') in WP_STOPPBAR:
            akt = {'folge': 'c', 'grund': 'c', 'unterbricht': f.get('art'), 'meldung_c': c_meldung()}
            grund = 'Zweig C sofort: WP Manager aus -- unterbricht Folge %s' % f.get('art')
        else:
            grund = 'Folge %s laeuft (Schritt %s)' % (f.get('art'), int(f.get('schritt') or 0) + 1)
    elif stopp:
        akt, grund = {'folge': 'aus', 'grund': stopp[0]}, stopp[1]
    elif c_sofort:
        akt, grund = {'folge': 'c', 'grund': 'c', 'meldung_c': c_meldung()}, 'Zweig C sofort: WP Manager aus bei laufender WP'
    else:
        if PZ is not None and PZ['lauf'] and not PZ['lauf_aktiv'] and st == 'on' and (Z.get('lauf') or {}).get('unser'):   # PROBE_V1: Ende nach dem Mindestlauf
            ml_ = _probe_ml(g, werte, w, t)
            ls_ = _zahl((Z.get('lauf') or {}).get('start')) or t
            if t >= ls_ + ml_ * 60.0:
                akt, grund = {'folge': 'aus', 'grund': 'probe'}, 'Probe vorbei: Folge aus (Mindestlauf %.0f min erreicht)' % ml_
                PZ['ende'] = 'Folge aus (Mindestlauf erreicht)'
            else:
                grund = PZ['ende'] = 'Probe vorbei: Mindestlauf bis %s' % _hhmm(ls_ + ml_ * 60.0)
        ss = _zahl(Z.get('start_seit'))
        s_lang = ss is not None and t - ss >= WP_START_LANG_S
        s_kurz = ss is not None and t - ss >= WP_START_KURZ_S and plan
        p_ok = P is not None and PA is not None and P < PA and (not WP_DECKE_EINE or PS is None or P < PS)   # DECKE_EINE_V1: kein Start ueber der Decke (der Stopp hart kaeme nach 1 min)
        teile['start'] = {'seit_s': None if ss is None else t - ss, 'lang': s_lang, 'kurz_plan': s_kurz, 'puffer_unter_start': p_ok}
        if aktiv == 'on' and st == 'off' and (s_lang or s_kurz) and vd_aus_lang and p_ok:
            if harmlos:
                grund = 'Start faellig, aber %s -- nur harmlos' % harmlos
            else:
                akt = {'folge': 'ein', 'grund': 'start'}
                grund = 'Start: Startbedingung seit %.0f s%s, Verdichter aus seit %.0f min, Puffer %s < %s' % (
                    t - ss, ' (Plan frisch)' if s_kurz and not s_lang else '', (t - vd_lc) / 60.0, P, PA)
        if PZ is not None and PZ['aktiv'] and not PZ['M'].get('gestartet') and (akt is None or akt.get('grund') == 'start'):   # PROBE_V1: Start
            if st == 'on':
                PZ['beob'] = True   # ein Lauf, den die Probe nicht gestartet hat, bleibt unveraendert
            else:
                nein = []
                if aktiv != 'on':
                    nein.append('WP Manager %s' % aktiv)
                if e.get('angehalten') and _state(werte, e.get('angehalten')) != 'off':
                    nein.append('WP angehalten (%s)' % _state(werte, e.get('angehalten')))
                if harmlos:
                    nein.append(str(harmlos))
                soc_p, fl_p = _num_ha(werte, e.get('soc')), _num_ha(werte, e.get('floor'))   # PROBE_AKKU_START_V2: der Akku fuers Haus geht vor
                res_p = 15.0 if w.get('akku_reserve') is None else w.get('akku_reserve')
                vor_p = len(nein)
                if soc_p is None:
                    nein.append('Akku-Ladestand unlesbar')
                elif soc_p < res_p:
                    nein.append('Akku unter der Reserve')
                elif fl_p is not None and soc_p < fl_p:
                    nein.append('Akku unter der Untergrenze der WP (%g %%)' % fl_p)
                elif PROBE_AKKU_V3:   # PROBE_AKKU_START_V3 (E8): die Energie ueber der Reserve muss den Mindestlauf tragen
                    kap_ = w.get('kap')
                    try:
                        auf_ = verweis(((g.get('leistung') or {}).get('w')), werte, t, wo='leistung.w')
                    except _Fehler:
                        auf_ = None
                    ml_p = _probe_ml(g, werte, w, t)
                    if kap_ is None or not kap_ > 0:
                        nein.append('Akku-Kapazitaet unlesbar')
                    elif auf_ is None:
                        nein.append('Aufnahme der WP unlesbar')
                    else:
                        e_ueber = (soc_p - max(res_p, fl_p if fl_p is not None else res_p)) / 100.0 * kap_
                        e_lauf = auf_ / 1000.0 * ml_p / 60.0
                        teile['probe_akku'] = {'ueber_kwh': round(e_ueber, 2), 'lauf_kwh': round(e_lauf, 2)}
                        if e_ueber < e_lauf:
                            nein.append('Akku reicht nicht fuer den Mindestlauf (%.1f kWh ueber der Reserve, %.0f min brauchen %.1f kWh)' % (e_ueber, ml_p, e_lauf))
                haus_p = nein[vor_p:]   # TROTZDEM_V1: das haelt nur auf, weil der Akku dem Haus gehoert
                if PZ['trotz']:
                    del nein[vor_p:]
                if vd != 'off' or vd_lc is None:
                    nein.append('Verdichter %s' % vd)
                elif not vd_aus_lang:
                    nein.append('Pause bis %s' % _hhmm(vd_lc + pause * 60.0))
                if P is None or PS is None:
                    nein.append('Puffer oder Stopp-Schwelle unlesbar')
                elif P > PS:
                    nein.append('Puffer %s kWh ueber Stopp %s' % (P, PS))
                if nein:
                    PZ['nein'] = '; '.join(nein)
                    teile['probe_haus'] = nein == haus_p
                else:
                    akt = {'folge': 'ein', 'grund': 'probe'}
                    grund = 'Probe: Start ohne Startbedingung (Verdichter aus seit %.0f min, Puffer %s <= %s, Akku %s %%%s)' % (
                        (t - vd_lc) / 60.0, P, PS, '?' if soc_p is None else '%g' % soc_p, '' if fl_p is not None else '; Untergrenze unlesbar -- nur die Reserve %g %% zaehlt' % res_p)
                    PZ['M']['gestartet'], PZ['M']['start_t'] = True, t
        minute = int(t // 60)
        if akt is None and minute % WP_HERZ_MIN == 0 and Z.get('herz') != minute:   # Heartbeat (mode single: nur ohne Folge)
            Z['herz'] = minute
            totmann = st == 'on' and aktiv == 'on' and f_an and not harmlos
            fs = _zahl(Z.get('freigabe_seit'))
            if st == 'on' and aktiv == 'on' and not f_an and P is not None and PS is not None and P < PS:
                if harmlos:
                    grund = 'Heartbeat A faellig, aber %s -- nur harmlos' % harmlos
                else:
                    akt, grund = {'folge': 'halten_ein', 'grund': 'heartbeat', 'totmann': totmann}, 'Heartbeat A: Lauf halten (Kontakt, Parameter Lauf)'
            elif st == 'off':
                akt, grund = {'folge': 'halten_aus', 'grund': 'heartbeat'}, 'Heartbeat B: Ruhe halten (Parameter Ruhe, ISG nicht in 4)'
            elif st == 'on' and ((f_an and fs is not None and t - fs >= WP_C_FREIGABE_S) or ueber or aktiv == 'off'):
                akt = {'folge': 'c', 'grund': 'c', 'totmann': totmann, 'meldung_c': c_meldung()}
                grund = 'Heartbeat C: Stopp nachholen (die Regel hat nicht gestoppt)'
            elif totmann:
                akt, grund = {'folge': 'totmann', 'grund': 'heartbeat'}, 'Heartbeat: Totmann nachladen (Freigabe an)'
            else:
                grund = 'Heartbeat: nichts zu tun'
        if (akt is None and ISG_PRUEF and lauf_werte and Z.get('herz') != minute and Z.get('isg_pruef') != minute and not harmlos
                and st == 'on' and aktiv == 'on' and not f_an and P is not None and PS is not None and P < PS and Z.get('akku_hart_seit') is None):   # ISG_PRUEF_V1: wie Zweig A, jede Minute
            ab = wp_isg_abweichung(werte, lauf_werte)
            if ab:
                Z['isg_pruef'] = minute
                akt, grund = {'folge': 'isg_nach', 'grund': 'isg'}, 'ISG-Pruefung: %s -- Lauf-Werte nachschreiben' % ', '.join(ab)
        if grund is None:
            grund = 'WP laeuft' if st == 'on' else 'Ruhe'
            grund += ' (Start %s, Stopp %s, Freigabe %s)' % ('an' if s_an else 'aus', 'an' if p_an else 'aus', 'an' if f_an else 'aus')
    if akt:
        akt.setdefault('totmann', False)
    E['aktion'] = akt
    E['grund'] = '; '.join([grund] + hin)
    if PZ is not None:   # PROBE_V1
        E['probe'] = _probe_wp_phase(PZ, Z, akt, grund, st, f, t)
    return E


def wp_profil_entities(p):
    """alle Entities der Schritte des aufgeloesten Profils (entity, Liste, entity_je_grund, bestaetige, nur_wenn, ohne_bestaetigung)"""
    E = set()

    def add(x):
        for y in (x if isinstance(x, list) else [x]):
            if isinstance(y, str) and '.' in y:
                E.add(y)

    def schritt(s):
        if not isinstance(s, dict):
            return
        add(s.get('entity'))
        for v in (s.get('entity_je_grund') or {}).values():
            add(v)
        add((s.get('bestaetige') or {}).get('entity'))
        for B in (s.get('nur_wenn') or {}).values():
            for b in (B if isinstance(B, list) else []):
                add((b or {}).get('entity') if isinstance(b, dict) else None)
        for u in s.get('ohne_bestaetigung') or []:
            schritt(u)
    H = p.get('halten') or {}
    for L in (p.get('ein'), p.get('aus'), H.get('ein'), H.get('aus')):
        for s in L or []:
            schritt(s)
    return E


def wp_schritte(prof, f, kontakt, zaehler_c=None):
    """die Schritte der Folge f (art, totmann, text_c) woertlich aus dem aufgeloesten Profil; Zweig C und der Totmann sind Herzschlag und Nachsorge
    des Treibers (nicht im Profil, Katalog 'quelle'): turn_off Kontakt, Meldung, Zaehler heartbeat bzw. turn_on Kontakt"""
    a = f.get('art')
    if a == 'ein':
        L = list(prof.get('ein') or [])
    elif a == 'aus':
        L = list(prof.get('aus') or [])
    elif a == 'halten_ein':
        L = list((prof.get('halten') or {}).get('ein') or [])
    elif a == 'halten_aus':
        L = list((prof.get('halten') or {}).get('aus') or [])
    elif a == 'c':
        L = [{'dienst': 'switch.turn_off', 'entity': kontakt, 'bei_fehler': 'abbrechen', 'text': 'ZWEIGC_V1: SG4 aus (YAML 667-669)'},
             {'dienst': 'persistent_notification.create', 'entity': None, 'wert': {'title': WP_C_TITEL, 'message': f.get('text_c') or ''},
              'bei_fehler': 'weiter', 'text': 'Meldung (YAML 670-677)'},
             {'dienst': 'counter.increment', 'entity': zaehler_c, 'bei_fehler': 'weiter', 'text': 'Zaehler heartbeat (YAML 678-681)'}]
    elif a == 'totmann':
        L = []
    elif a == 'isg_nach':   # ISG_PRUEF_V1: nur die Lauf-Werte aus halten.ein (je mit nur_wenn ungleich), kein Kontakt, keine Meldung
        L = [s for s in (prof.get('halten') or {}).get('ein') or [] if isinstance(s, dict) and s.get('dienst') in ISG_DIENSTE]
    else:
        raise ValueError('Folge %r unbekannt' % a)
    if f.get('totmann') or a == 'totmann':   # TOTMANN_NACH_V1 (YAML 408-429): vor der Wahl A/B/C
        L = [{'dienst': 'switch.turn_on', 'entity': kontakt, 'bei_fehler': 'abbrechen', 'text': 'TOTMANN_NACH_V1: SG4 an (Totmann nachladen)'}] + L
    return L


class WpTeil(GeraetTeil):
    """TREIBER_GERAET_V3: die Waermepumpe (WP_GERAET par. 3) im selben Rahmen wie die anderen Geraete. Die Steuerung entscheidet je Lauf
    (entscheide_wp), das Profil laeuft als Folge ueber Laeufe (Zustand g_wp.folge in der Ablage, uebersteht den Neustart). Zustand g_wp:
    start_an, start_seit, freigabe_seit, weich_hoch_seit, weich_tief_seit, puffer_ueber_seit, akku_hart_seit, satt {t, bewertet}, vd, vd_lc,
    herz (Minute des letzten Heartbeats), lauf {start, unser, wie}, totmann_bis, folge {art, schritt, naechst_ab, warte_bis, grund, begonnen,
    totmann, vor, text_c}, meldung {text, zeit}."""
    regel = None   # Ersatz der Regel (Selbsttest, Zeitreihe); sonst basis/wp_regel.py

    def __init__(self, *a, **k):
        GeraetTeil.__init__(self, *a, **k)
        self.anlage_mod, self.profil_fest = None, None

    def _reset(self):
        GeraetTeil._reset(self)
        self._prof, self._prot, self._bst_ist = None, [], None

    # --- Hilfen ---
    def profil(self):
        if self._prof is None:
            if self.profil_fest is not None:
                p = self.profil_fest
            else:
                f = getattr(self.anlage_mod, 'profil', None) if self.anlage_mod is not None else None
                if f is None:
                    from basis import anlage as am
                    f = am.profil
                p = f(self.g)
            if not isinstance(p, dict) or not isinstance(p.get('ein'), list) or not isinstance(p.get('aus'), list) or not isinstance(p.get('halten'), dict):
                raise ValueError('Profil %s nicht aufgeloest' % (self.g.get('schalten') or {}).get('profil'))
            self._prof = p
        return self._prof

    def kontakt(self):
        return wp_kontakt(self.g)

    def _e(self, k):
        return ((self.g.get('ziel') or {}).get('e') or {}).get(k)

    def werte_lesen(self):
        E = set(entities_des_geraets(self.g, self.umfeld))
        for v in ((self.g.get('ziel') or {}).get('e') or {}).values():
            for x in (v if isinstance(v, list) else [v]):
                if isinstance(x, str) and '.' in x:
                    E.add(x)

        E.update(wp_profil_entities(self.profil()))
        W = {}
        for e in sorted(E):
            self._frist()
            z = self.ha.zustand(e)
            if isinstance(z, dict):
                W[e] = z
        return W

    def _passt(self, s):
        return self._ende is None or self.mono() + s <= self._ende - WP_RESERVE_S

    def _neu_gestellt(self, zustand):   # GERAET_ANGESAGT_V1: die Waermepumpe mit Schrittfolge hat ihren eigenen Schutz (PROFIL_SCHUTZ_V1)
        return []

    # --- Schnittstelle des Rahmens ---
    def faehigkeiten(self):
        return {'woerter': _Alle(), 'zusaetze': _Alle(), 'auskunft': [], 'nicht_verfuegbar': []}   # WP_ABSICHT_AUSKUNFT_V1

    def pruefe(self, wort, zusatz):
        return None

    def schutz(self):
        im = lambda soll, lage: (False, 'in der Regel der WP (Formel, Mindestlauf, Totmann)')   # noqa: E731
        return dict((n, im) for n in ('herzschlag', 'fremder_wert', 'takt_schutz', 'handvorrang_schieber', 'mindestlauf', 'mindestpause',
                                      'totmann_schalter', 'stopp_bei_netzbezug'))

    def lesen(self, zustand):
        self._reset()
        self._z = zustand
        t = self._jetzt = self.uhr()
        if te.TEST_SPERRE and self.ablage:   # TEST_SPERRE_V1: nichts schreiben, eine Folge wartet
            gilt, text = te.test_sperre(self.name, self.ablage, dt.datetime.fromtimestamp(t, dt.timezone.utc))
            if gilt:   # TEST_SPERRE_V1 (WP)
                return {'ok': True, 'wort': None, 'roh': {'test': text}, 'zweiter': None, 'hand': None, 'frist_tot': None, 'stellbar': False,
                        'grund': text, 'hinweise': []}
        try:
            self.profil()
        except Exception as e:
            return {'ok': False, 'fehler': 'Profil: %s' % rahmen.fehler_text(e, 140)}
        try:
            self._werte = self.werte_lesen()
            self._fremd = self.fremd_grund()
        except Exception as e:
            return {'ok': False, 'fehler': 'HA: %s -- keine Entscheidung, eine Folge wartet' % rahmen.fehler_text(e, 120)}
        self._motor = te.motor_grund(t, self.motor_ordner)   # MOTOR_STOPP_V1: dann nur harmlos
        K = self.kontakt()
        st = _state(self._werte, K)
        if st not in ('on', 'off'):   # HA-Neustart / unlesbar: keine Entscheidung, die Folge wartet
            return {'ok': False, 'fehler': 'Kontakt %s unlesbar (%s) -- keine Entscheidung, eine Folge wartet' % (K, str(st)[:20])}
        WZ = zustand.setdefault('g_wp', {})
        hin = []
        if self._fremd:   # FREMD_REIN_V1: Merker vergessen, nichts schreiben, stellt_hier leer
            for x in ('folge', 'lauf', 'totmann_bis'):
                if WZ.pop(x, None) is not None:
                    hin.append('FREMD: %s vergessen' % x)
            zustand['g_fremd_zuletzt'] = t
            self._ok = True
            return {'ok': True, 'wort': None, 'roh': {'ist': self.ist_kurz()}, 'zweiter': None, 'hand': None, 'frist_tot': None, 'stellbar': False,
                    'grund': self._fremd, 'hinweise': hin}
        lc = _t((self._werte.get(K) or {}).get('last_changed'))
        if self.uebernahme and _zahl(zustand.get('g_fremd_zuletzt')) is not None:   # Uebernahme: einmal, im ersten scharfen Lauf nach FREMD
            if st == 'on':
                WZ['lauf'] = {'start': lc if lc is not None else t, 'unser': True, 'wie': 'uebernommen'}
                WZ['totmann_bis'] = t + self.ablauf_s()
                hin.append('Uebernahme: laufende Sitzung (Kontakt an seit %s), Mindestlauf ab dort, keine Folge ein' % _hhmm(WZ['lauf']['start']))
            else:
                hin.append('Uebernahme: Ruhe (Kontakt aus) -- der naechste Heartbeat B setzt die Ruhe-Parameter')
            zustand.pop('g_fremd_zuletzt', None)
        L = WZ.get('lauf') if isinstance(WZ.get('lauf'), dict) else None
        if st == 'on' and L is None:   # fremdes an: gilt als Lauf (Mindestlauf ab last_changed), Stopp nach den Regeln, keine Handpause
            WZ['lauf'] = {'start': lc if lc is not None else t, 'unser': False, 'wie': 'fremd'}
            hin.append('fremdes an: gilt als Lauf (seit %s), Stopp nach den Regeln' % _hhmm(WZ['lauf']['start']))
        elif st == 'off' and L is not None:   # fremdes aus: gilt als Stopp; Heartbeat B setzt die Ruhe-Parameter
            if L.get('unser'):
                WZ['ruhe_offen'] = t   # die Ruhe-Parameter stehen noch aus (Heartbeat B bzw. im Rueckzug halten_aus)
            WZ.pop('lauf', None)
            WZ.pop('totmann_bis', None)
            hin.append('Kontakt aus ohne eigene Folge (fremdes aus, z. B. Totmann des Shelly) -- gilt als Stopp')
        self._ok = True
        zl = (zustand.get('zuletzt') or {}).get('wort')
        return {'ok': True, 'wort': zl, 'roh': {'ist': self.ist_kurz()}, 'zweiter': None, 'hand': None, 'frist_tot': None, 'stellbar': True,
                'grund': None, 'hinweise': hin}

    def _probe_regel(self):   # PROBE_V1: der Auftrag fuer entscheide_wp; darf der Treiber nicht stellen (oder FREMD), traegt er 'gesperrt'
        P = self.probe if PROBE else None
        if not isinstance(P, dict):
            return None
        gr = self._probe_darf or self._fremd
        return dict(P, gesperrt=gr) if gr else P

    def ist_kurz(self):
        return {'sg4': _state(self._werte, self.kontakt()), 'isg': _state(self._werte, self._e('sg_zustand')),
                'verdichter': _state(self._werte, self._e('verdichter'))}

    def entscheiden(self, soll, zustand):
        try:
            lw = wp_lauf_werte(self.profil()) if ISG_PRUEF else None   # ISG_PRUEF_V1
        except Exception:   # noqa: BLE001 -- ohne Profil keine ISG-Pruefung; der Fehler steht ohnehin im Lauf (werte_lesen)
            lw = None
        E = entscheide_wp(self.g, self._werte, zustand, self._jetzt or self.uhr(), self.regel, self._motor, lauf_werte=lw, probe=self._probe_regel())
        zustand['g_wp'] = E['zustand']
        self._E = E
        return E

    def abweichung(self, soll, ist, zustand):
        E = self.entscheiden(soll, zustand)
        if E.get('fehler'):
            return False   # keine Entscheidung, eine Folge wartet (Status FEHLER im Kanal)
        return bool(E.get('aktion') or E['zustand'].get('folge'))

    def schreiben(self, soll, ist, zustand):
        return self._ausfuehren(zustand, self.speichern)

    def zuruecklesen(self, soll, zustand):   # das Profil bestaetigt selbst (bestaetige je Schritt)
        return {'ok': True, 'hinweise': list(self._prot)}

    # --- Folge ueber Laeufe (WP_GERAET par. 3.3) ---
    def _ausfuehren(self, zustand, speichern):
        WZ = zustand.setdefault('g_wp', {})
        a = (self._E or {}).get('aktion')
        gesendet, fehler = [], None
        if a:
            alt = WZ.get('folge')
            if alt:
                self._prot.append('Folge %s unterbrochen (%s)' % (alt.get('art'), a.get('grund')))
            t = self.uhr()
            WZ['folge'] = {'art': a['folge'], 'schritt': 0, 'naechst_ab': t, 'warte_bis': None, 'grund': a.get('grund'), 'begonnen': t,
                           'totmann': bool(a.get('totmann')), 'vor': False, 'text_c': a.get('meldung_c')}
            speichern()
        try:
            while isinstance(WZ.get('folge'), dict):
                f = WZ['folge']
                S = wp_schritte(self.profil(), f, self.kontakt(), self._e('zaehler_heartbeat'))
                i = int(f.get('schritt') or 0)
                if i >= len(S):
                    self._prot.append('Folge %s fertig' % f.get('art'))
                    if f.get('art') in ('aus', 'halten_aus'):
                        WZ.pop('ruhe_offen', None)
                    WZ.pop('folge', None)
                    speichern()
                    break
                jetzt = self.uhr()
                na = _zahl(f.get('naechst_ab')) or jetzt
                if na > jetzt + 1e-9:   # warte_s / warte_vor_s: Mindestabstand; im Budget hier, sonst im naechsten Lauf
                    if not self._passt(na - jetzt):
                        break
                    self.schlaf(na - jetzt)
                    continue
                s = S[i]
                if f.get('warte_bis') is None:
                    if not f.get('vor'):
                        if not self._nur_wenn(s):
                            self._prot.append('Schritt %d uebersprungen (nur_wenn)' % (i + 1))
                            f['schritt'] = i + 1
                            speichern()
                            continue
                        if _zahl(s.get('warte_vor_s')):
                            f['vor'] = True
                            f['naechst_ab'] = self.uhr() + float(s['warte_vor_s'])
                            speichern()
                            continue
                    if not self._passt(0.5):
                        break
                    ok, txt = self._dienst_schritt(s, f, WZ, gesendet)
                    f['vor'] = False
                    if ok and s.get('bestaetige'):
                        f['warte_bis'] = self.uhr() + float(s['bestaetige'].get('frist_s', 60))
                        speichern()
                        continue
                else:
                    ok = self._bestaetigen(s, f)
                    if ok is None:
                        break   # Frist laeuft weiter, naechster Lauf fragt wieder
                    txt = 'bestaetigt' if ok else '%s steht auf %s statt %s nach %.0f s' % (s['bestaetige'].get('entity'), self._bst_ist,
                                                                                         s['bestaetige'].get('wert'), float(s['bestaetige'].get('frist_s', 60)))
                    if not ok:
                        for u in s.get('ohne_bestaetigung') or []:
                            ok2, txt2 = self._dienst_schritt(u, f, WZ, gesendet)
                            self._prot.append('ohne Bestaetigung: %s' % txt2)
                            if not ok2 and u.get('bei_fehler', 'abbrechen') != 'weiter':
                                break
                self._prot.append('Schritt %d: %s' % (i + 1, txt))
                if not ok and s.get('bei_fehler', 'abbrechen') != 'weiter':
                    fehler = 'Folge %s abgebrochen in Schritt %d: %s' % (f.get('art'), i + 1, txt)
                    self._prot.append(fehler)
                    WZ.pop('folge', None)
                    speichern()
                    break
                f['schritt'], f['warte_bis'] = i + 1, None
                ws = _zahl(s.get('warte_s'))
                f['naechst_ab'] = self.uhr() + ws if ws else self.uhr()
                speichern()
        except _FremdAbbruch as x:   # FREMD_REIN_V1: die HA-Regel ging an -- nichts mehr schreiben
            WZ.pop('folge', None)
            speichern()
            fehler = str(x)
        except Exception as x:   # HA weg, Zeitgrenze: die Folge wartet auf den naechsten Lauf
            self._prot.append('Folge wartet: %s' % rahmen.fehler_text(x, 100))
            speichern()
        r = {'ok': fehler is None, 'gesendet': gesendet}
        if fehler:
            r['fehler'] = fehler
        return r

    def _nur_wenn(self, s):
        nw = s.get('nur_wenn')
        if not isinstance(nw, dict):
            return True
        B = nw.get('alle') or nw.get('eine') or []
        W = {}
        for b in B:
            if isinstance(b, dict) and b.get('entity'):
                z = self.ha.zustand(b['entity'])
                if isinstance(z, dict):
                    W[b['entity']] = z
        r = [bedingung(b, W, self.uhr())[0] for b in B]
        return all(r) if 'alle' in nw else any(r)

    def _bestaetigen(self, s, f):
        """-> True (bestaetigt), False (Frist vorbei), None (je Lauf 10 s gefragt bzw. Budget: weiter im naechsten Lauf)"""
        b = s['bestaetige']
        wb = _zahl(f.get('warte_bis')) or self.uhr()
        t0 = self.mono()
        while True:
            try:
                v = (self.ha.zustand(b['entity']) or {}).get('state')
            except Exception:
                return None
            if v is not None and (_gleich_text(v, b['wert']) or (_zahl(v) is not None and _zahl(v) == _zahl(b['wert']))):
                return True
            if self.uhr() >= wb:
                self._bst_ist = v
                return False
            if self.mono() - t0 >= WP_NACHFRAGE_S or not self._passt(1.0):
                return None
            self.schlaf(max(0.05, min(1.0, wb - self.uhr())))

    def _melden(self, wert, f, WZ):   # WP_GERAET par. 4/8: Meldung in den Kanal (statt persistent_notification), nie an HA
        wert = wert if isinstance(wert, dict) else {}
        msg = str(wert.get('message') or '')
        while '{{' in msg and '}}' in msg.split('{{', 1)[1]:
            vor, rest = msg.split('{{', 1)
            innen, nach = rest.split('}}', 1)
            x = innen.strip()
            if x.startswith("states('") and x.endswith("')"):
                try:
                    z = self.ha.zustand(x[8:-2])
                    x = 'unknown' if not isinstance(z, dict) else str(z.get('state'))
                except Exception:
                    x = '?'
            msg = vor + x + nach
        WZ['meldung'] = {'text': ('%s: %s' % (wert.get('title') or '', msg))[:600], 'zeit': rahmen.iso(dt.datetime.fromtimestamp(self.uhr(), dt.timezone.utc).astimezone()),
                         'folge': f.get('art')}

    def _dienst_schritt(self, s, f, WZ, gesendet):
        d = s.get('dienst')
        if not d:
            return True, 'warten'
        if d == 'persistent_notification.create':
            self._melden(s.get('wert'), f, WZ)
            return True, 'Meldung in den Kanal'
        if s.get('entity_je_grund'):
            ent = (s.get('entity_je_grund') or {}).get(f.get('grund'))
            if not ent:
                return True, '%s: kein Eintrag fuer Grund %s' % (d, f.get('grund'))
        else:
            ent = s.get('entity')
        if not ent:
            return True, '%s: keine Entity (Standort nennt sie nicht)' % d
        dom, dn = d.split('.', 1)
        K = self.kontakt()
        try:
            for e_ in (ent if isinstance(ent, list) else [ent]):
                daten = {'entity_id': e_}
                if 'wert' in s:
                    daten['option' if dn == 'select_option' else 'value'] = s['wert']
                self._frist()
                try:
                    self._vor_dienst()   # FREMD_HA_V1: vor JEDEM schreibenden Dienst
                except IOError as x:
                    raise _FremdAbbruch(str(x))
                a_ = self.ha.dienst(dom, dn, daten)
                gesendet.append({'dienst': d, 'daten': dict(daten), 'antwort': str(a_ or '')[:60]})
                if e_ == K and dn == 'turn_on':
                    if not isinstance(WZ.get('lauf'), dict):
                        WZ['lauf'] = {'start': self.uhr(), 'unser': True, 'wie': 'gestartet'}
                        if PROBE and f.get('art') == 'ein' and f.get('grund') == 'probe':   # PROBE_V1: dieser Lauf ist der Probe-Lauf
                            WZ['lauf']['probe'] = True
                            WZ['lauf']['probe_bis'] = min(_t((WZ.get('probe') or {}).get('bis')) or self.uhr(), self.uhr() + PROBE_MAX_S)   # ZP SOLL 5
                    WZ['totmann_bis'] = self.uhr() + self.ablauf_s()
                elif e_ == K and dn == 'turn_off':
                    WZ.pop('lauf', None)
                    WZ.pop('totmann_bis', None)
        except (_FremdAbbruch, TimeoutError):
            raise
        except Exception as x:
            return False, '%s %s: %s' % (d, ent, rahmen.fehler_text(x, 100))
        return True, '%s %s%s' % (d, ent, ' = %s' % s['wert'] if 'wert' in s else '')

    # --- Rueckzug, Beenden, Kanal ---
    def nachsorge(self, name, erg, d, ordner, rueckzug=False):
        """WP_GERAET par. 3.4 Rueckzug/Not-Aus: darf der Lauf nicht (mehr) stellen (Marker weg, Test abgelaufen, scharf aus, nicht_scharf, Steller
        nicht ha_profil) seit RUECKZUG_KARENZ_S (sofort bei Not-Aus, scharf.json-Eintrag false, Steller nicht ha_profil) und traegt der Aufruf
        --scharf oder --rueckzug: hat die App den Lauf gestartet oder uebernommen (lauf.unser), Folge 'aus' (nach dem Mindestlauf; Not-Aus ohne);
        ist der Kontakt schon aus (Totmann), einmal 'halten_aus' (Ruhe-Parameter); eine harmlose Folge laeuft weiter, 'ein'/'halten_ein' nie.
        Nie bei FREMD."""
        st_ = str(erg.get('status'))
        sp_ = erg.get('sperre') or {}
        darf = erg.get('betrieb') == 'scharf'
        if self._fremd or not self._ok or not sp_:   # FREMD_REIN_V1 (WP)
            return erg
        zp = os.path.join(d, 'zustand.json')
        z, _g = rahmen.json_lesen(zp)
        z = z if isinstance(z, dict) else {}
        t = self._jetzt or self.uhr()
        if darf:
            if z.pop('g_darf_nicht_seit', None) is not None:
                rahmen.atomar(zp, z)
            return erg
        if _zahl(z.get('g_darf_nicht_seit')) is None:
            z['g_darf_nicht_seit'] = t
            rahmen.atomar(zp, z)
        if not (sp_.get('scharf_aufruf') or rueckzug):
            return erg
        WZ = z.setdefault('g_wp', {})
        gr = [x for x, b in (('Marker fehlt', not sp_.get('marker')), ('Steller ist %s' % erg.get('steller'), not sp_.get('steller_passt')),
                             ('nicht scharf: %s' % sp_.get('nicht_scharf'), sp_.get('nicht_scharf')), ('Aufruf ohne --scharf', not sp_.get('scharf_aufruf'))) if b]
        grund = ', '.join(gr) or 'darf nicht stellen'
        f = WZ.get('folge') if isinstance(WZ.get('folge'), dict) else None
        if f and f.get('art') not in WP_HARMLOS:
            WZ.pop('folge', None)
            erg['meldungen'].append('RUECKZUG: Folge %s verworfen' % f.get('art'))
            rahmen.atomar(zp, z)
            f = None
        L = WZ.get('lauf') if isinstance(WZ.get('lauf'), dict) else {}
        K = self.kontakt()
        st = _state(self._werte, K)
        if not f and not L.get('unser') and not WZ.get('ruhe_offen'):
            return erg
        seit = _zahl(z.get('g_darf_nicht_seit')) or t
        sofort = getattr(self, 'motor_sofort', False) or not sp_.get('steller_passt')
        if not sofort and t - seit < RUECKZUG_KARENZ_S:   # RUECKZUG_KARENZ_V1
            erg['meldungen'].append('RUECKZUG wartet (%s): erst nach %.0f s ununterbrochen' % (grund, RUECKZUG_KARENZ_S))
            if st_.startswith('OK') or st_.startswith('SCHATTEN'):
                erg['status'] = 'RUECKZUG wartet: %s, noch %.0f s' % (grund, RUECKZUG_KARENZ_S - (t - seit))
            return erg
        akt_r = None   # WP_NOT_AUS_V1: der Not-Aus der Akku-Steuerung verkuerzt den Mindestlauf der WP nicht (er trifft die WP gar nicht)
        if not f:
            if L.get('unser') and st == 'on':
                ml = 0.0
                try:
                    ml = verweis((self.g.get('schutz') or {}).get('min_lauf_min') or 0, self._werte, t) or 0.0
                except Exception:
                    ml = 45.0   # Vorgabe der Vorlage (wp_mindestlaufzeit)
                if t < (_zahl(L.get('start')) or t) + ml * 60.0:
                    erg['meldungen'].append('RUECKZUG faellig (%s), Mindestlauf haelt noch bis %s' % (grund, _hhmm((_zahl(L.get('start')) or t) + ml * 60.0)))
                    return erg
                akt_r = {'folge': 'aus', 'grund': 'rueckzug'}
            elif WZ.get('ruhe_offen') and st == 'off':
                akt_r = {'folge': 'halten_aus', 'grund': 'rueckzug'}
            else:
                return erg
        sp = rahmen.Sperre(os.path.join(ordner, 'sperre_%s.lock' % rahmen._sauber_name(self.sperre_name)))
        if not sp.nehmen():
            erg['status'] = 'FEHLER: RUECKZUG (%s): Geraete-Sperre %s' % (grund, sp.grund)
            return erg
        E0 = self._E
        self._E = {'aktion': akt_r}
        try:
            self.zeitgrenze(rahmen.LAUF_MAX_S)
            r = self._ausfuehren(z, lambda: rahmen.atomar(zp, z))
            rahmen.atomar(zp, z)
            erg['schutz_nach'] = {'fall': 'RUECKZUG', 'grund': grund, 'gesendet': r.get('gesendet'), 'bestaetigt': r.get('ok')}
            erg['geschrieben'] = bool(r.get('gesendet'))
            fo = WZ.get('folge') or {}
            erg['status'] = ('%s: %s -- %s' % ('RUECKZUG' if r.get('ok') else 'FEHLER: RUECKZUG', grund,
                                                'Folge %s Schritt %s' % (fo.get('art'), int(fo.get('schritt') or 0) + 1) if fo else (r.get('fehler') or 'Folge fertig')))
        except Exception as e:
            erg['status'] = 'FEHLER: RUECKZUG (%s): %s' % (grund, rahmen.fehler_text(e, 100))
        finally:
            self.zeitgrenze(None)
            sp.lassen()
            self._E = E0
        return erg

    def beenden(self, zustand):
        """geordnetes Beenden (nie mit --einmal): ein eigener Lauf -> Kontakt aus; die Ruhe-Parameter setzt der naechste Heartbeat B bzw. der
        Schutz der Integration (WP_GERAET par. 6). Nie bei FREMD (der Dienst prueft die HA-Regeln)."""
        try:
            self._reset()
            self._werte = self.werte_lesen()
            WZ = zustand.setdefault('g_wp', {})
            L = WZ.get('lauf') if isinstance(WZ.get('lauf'), dict) else {}
            K = self.kontakt()
            if not (L.get('unser') and _state(self._werte, K) == 'on'):
                return {'ok': True, 'gesendet': [], 'text': 'nichts von uns gestellt'}
            gesendet = []
            self._dienst(K, 'off', gesendet)
            for x in ('lauf', 'folge', 'totmann_bis'):
                WZ.pop(x, None)
            return {'ok': True, 'gesendet': gesendet, 'text': 'Kontakt aus; Ruhe-Parameter: Heartbeat B bzw. Integration'}
        except Exception as e:
            return {'ok': False, 'fehler': 'Beenden: %s' % rahmen.fehler_text(e, 100), 'gesendet': []}

    def ablauf(self, zustand):   # der Totmann des Shelly (schutz.ablauf_s) nach dem letzten eigenen turn_on
        WZ = zustand.get('g_wp') or {}
        L = WZ.get('lauf') if isinstance(WZ.get('lauf'), dict) else {}
        if L.get('unser') and _state(self._werte, self.kontakt()) == 'on':
            return _zahl(WZ.get('totmann_bis'))
        return None

    def stellt_hier(self, zustand):   # {Kontakt: 'on'}, solange die App den Lauf gestartet oder uebernommen hat
        WZ = zustand.get('g_wp') or {}
        L = WZ.get('lauf') if isinstance(WZ.get('lauf'), dict) else {}
        K = self.kontakt()
        return {K: 'on'} if (not self._fremd and L.get('unser') and _state(self._werte, K) == 'on') else {}


def zeuge_wp(g, werte, E, zustand, t):
    """der stille Zeuge (WP_GERAET par. 0): die drei Vorlagen-Sensoren gegen die Formel der App -- nur Auskunft"""
    e = (g.get('ziel') or {}).get('e') or {}
    alt = {}
    for k, s in (('start', 'zeuge_start'), ('stop', 'zeuge_stopp'), ('freigabe', 'zeuge_freigabe')):
        v = _state(werte, e.get(s))
        alt[k] = None if v not in ('on', 'off') else v == 'on'
    F = (E or {}).get('formel') or {}
    neu = dict((k, (F.get(k) or {}).get('an')) for k in ('start', 'stop', 'freigabe'))
    gleich = None if (None in alt.values() or None in neu.values()) else alt == neu
    zg = zustand.setdefault('g_zeuge', {})
    if gleich is not False:
        zg.pop('abweichend_seit', None)
    elif not zg.get('abweichend_seit'):
        zg['abweichend_seit'] = rahmen.iso(dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone())
    return {'alt': alt, 'neu': neu, 'gleich': gleich, 'abweichend_seit': zg.get('abweichend_seit')}


def _wp_soll(dev, E, WZ):
    a = (E or {}).get('aktion') or {}
    f = WZ.get('folge') if isinstance(WZ.get('folge'), dict) else {}
    art = a.get('folge') or f.get('art')
    st = _state(dev._werte, dev.kontakt())
    if art in ('ein', 'halten_ein', 'totmann', 'isg_nach'):
        return {'sg4': 'on'}
    if art in ('aus', 'c'):
        return {'sg4': 'off'}
    return {'sg4': st}


def satz_werte(g, werte):   # SATZ_WERT_V1
    """die eingestellten Werte, mit denen dieser Lauf rechnet, fuer den Regel-Satz im Fenster (geraet_satz.satz(geraet, werte) im Motor): je Verweis {entity, vorgabe | attribut} in ziel,
    woraus und schutz {entity: {'state': ..} oder {'attributes': {attribut: ..}}}, dazu der Schalter hinter ziel.basis_auto. Unlesbares fehlt: dann gilt im Satz die Vorgabe, wie hier
    in der Regel. Nur Auskunft, kein Einfluss auf eine Entscheidung. Rein, wirft nie."""
    r = {}

    def nimm(e, a=None):
        x = _roh(werte, e, a) if isinstance(e, str) else None
        if isinstance(x, (str, int, float)):
            r.setdefault(e, {}).update({'attributes': dict(r.get(e, {}).get('attributes') or {}, **{a: x})} if a else {'state': x})

    def geh(o):
        if _ist_verweis(o) and ('vorgabe' in o or o.get('attribut')):
            nimm(o['entity'], o.get('attribut'))
        else:
            for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else ():
                geh(v)
    try:
        for k in ('ziel', 'woraus', 'schutz'):
            geh(g.get(k))
        ba = (g.get('ziel') or {}).get('basis_auto')
        if isinstance(ba, dict) and not ba.get('attribut'):
            nimm(ba.get('entity'))
    except Exception:
        return {}
    return r


def kanal_fertig_wp(dev, d, erg, zl=None):
    """Kanal der WP (WP_GERAET par. 4): wie GERAET_V1 par. 7, dazu folge, formel, meldung, profil"""
    try:
        z, _g = rahmen.json_lesen(os.path.join(d, 'zustand.json'))
        z = z if isinstance(z, dict) else {}
        E = dev._E if isinstance(dev._E, dict) and 'zustand' in dev._E else None
        wuerde = False
        if E is None and dev._ok:   # FREMD, Rueckzug: Auskunft 'wuerde'; die Merker laufen weiter (Beobachtung), Folge und Lauf nicht
            pm_ = _kopie((z.get('g_wp') or {}).get('probe'))   # PROBE_V1 (ZP SOLL 3): die Auskunft rechnet ohne Probe und setzt keinen Probe-Merker
            E = entscheide_wp(dev.g, dev._werte, z, dev._jetzt or time.time(), dev.regel, dev._motor)
            wuerde = True
            z['g_wp'] = E['zustand']
            if PROBE:
                E.pop('probe', None)
                z['g_wp'].pop('probe', None)
                if pm_ is not None:
                    z['g_wp']['probe'] = pm_
        if erg.get('geschrieben') and dev._werte:
            for e_ in (dev.kontakt(), dev._e('sg_zustand')):
                try:
                    zz_ = dev.ha.zustand(e_) if e_ else None
                    if isinstance(zz_, dict):
                        dev._werte[e_] = zz_
                except Exception:
                    pass
        WZ = z.get('g_wp') or {}
        erg['absicht_soll'] = erg.get('soll') if isinstance(erg.get('soll'), dict) and 'wort' in (erg.get('soll') or {}) else erg.get('absicht_soll')
        erg['ist_roh'] = erg.get('ist') if isinstance(erg.get('ist'), dict) and 'ok' in erg.get('ist') else erg.get('ist_roh')
        a = (E or {}).get('aktion') or {}
        akt = 'Folge %s (%s)' % (a['folge'], a.get('grund')) if a else 'nichts'
        st0 = str(erg.get('status'))
        if st0.startswith('STOPP: FREMD: '):   # FREMD_GRUND_V1 (Paket 9b): rechnet die Regel nicht, sagt der Status es (13.12.: ImportError in der App blieb hinter 'wuerde nichts')
            wu = akt if (E is not None and not E.get('fehler')) else ('nichts -- FEHLER %s' % str((E or {}).get('grund') or 'keine Entscheidung (Werte nicht gelesen)')[:160])
            erg['status'] = '%s -- wuerde %s' % (st0[len('STOPP: '):].replace(' -- stellt nicht', ''), wu)
        elif (E or {}).get('fehler') and (st0.startswith('OK') or st0.startswith('SCHATTEN')):
            erg['status'] = 'FEHLER: %s' % E.get('grund')
        elif st0.startswith('OK: '):
            fo = WZ.get('folge') if isinstance(WZ.get('folge'), dict) else None
            erg['status'] = 'OK: %s' % (('Folge %s Schritt %d (%s)' % (fo.get('art'), int(fo.get('schritt') or 0) + 1, fo.get('grund'))) if fo
                                        else str((E or {}).get('grund'))[:160])
        elif st0.startswith('SCHATTEN: wuerde '):
            erg['status'] = 'SCHATTEN: wuerde %s (%s' % (akt, st0.split('(', 1)[1] if '(' in st0 else ')')
        erg['grund'] = (E or {}).get('grund')
        erg['stufe'] = (E or {}).get('stufe')
        erg['soll'] = _wp_soll(dev, E, WZ) if dev._werte else None
        erg['wuerde'] = wuerde or bool(erg.get('wuerde_schreiben'))
        erg['teile'] = (E or {}).get('teile')
        erg['ist'] = dev.ist_kurz() if dev._werte else None
        erg['satz_werte'] = satz_werte(dev.g, dev._werte) if dev._werte else None   # SATZ_WERT_V1
        x = None if dev._fremd else (dev.ablauf(z) if dev._werte else None)
        erg['ablauf'] = None if x is None else rahmen.iso(dt.datetime.fromtimestamp(x, dt.timezone.utc).astimezone())
        erg['stellt_hier'] = dev.stellt_hier(z) if (not dev._fremd and dev._werte) else {}
        erg['basis'] = {}
        fo = WZ.get('folge') if isinstance(WZ.get('folge'), dict) else None
        erg['folge'] = None if not fo else {'art': fo.get('art'), 'schritt': int(fo.get('schritt') or 0) + 1, 'grund': fo.get('grund'),
                                            'warte_bis': None if _zahl(fo.get('warte_bis')) is None else rahmen.iso(dt.datetime.fromtimestamp(fo['warte_bis'], dt.timezone.utc).astimezone())}
        erg['formel'] = (E or {}).get('formel')
        erg['meldung'] = WZ.get('meldung')
        erg['profil'] = (dev.g.get('schalten') or {}).get('profil')
        if PROBE:   # PROBE_V1: null ohne Probe
            erg['probe'] = _probe_wp_kanal(dev, E, z, erg.get('status'))
            if (erg['probe'] or {}).get('phase') in ('laeuft', 'endet') and str(erg.get('status')).startswith('OK'):   # ZP SOLL 4
                fo_ = erg.get('folge') or {}
                erg['status'] = 'OK: Probe -- %s (%s)' % (('Folge %s Schritt %s' % (fo_.get('art'), fo_.get('schritt'))) if fo_ else 'SG4 %s' % (erg.get('ist') or {}).get('sg4'),
                                                          erg['probe']['phase'])
        if dev._werte:
            erg['zeuge'] = zeuge_wp(dev.g, dev._werte, E, z, dev._jetzt or time.time())
            rahmen.atomar(os.path.join(d, 'zustand.json'), z)
    except Exception as e:
        erg.setdefault('meldungen', []).append('Kanal-Felder: %s' % rahmen.fehler_text(e, 100))
    rahmen._kanal(d, erg)
    return erg


def _probe_wp_kanal(dev, E, z, status=None):   # PROBE_V1: das Feld probe der WP aus der Entscheidung; ohne Entscheidung (FREMD, Kette vorher zu Ende) aus dem Auftrag
    if isinstance(E, dict) and 'probe' in E:
        return E['probe']
    P = dev.probe
    if not isinstance(P, dict):
        return None
    if P.get('aktiv'):
        return _probe_text(P, 'abgelehnt', P.get('abgelehnt') or dev._probe_darf or dev._fremd or 'keine Entscheidung mit Probe: %s' % str(status)[:200])
    return None


def teil_neu(ha, g, name, **k):
    """TREIBER_GERAET_V3: die WP (ist_wp) bekommt WpTeil, jedes andere Geraet GeraetTeil (byte-gleich wie V2; ein Profil-Geraet ohne bekannte
    Regel bleibt in der PROFIL_SPERRE_V1). AKKU_WEICHE_V1: ein Geraet mit schalten.art akku bekommt basis.akku_ha.AkkuTeil."""
    if AKKU_WEICHE and _ist_akku(g):   # AKKU_WEICHE_V1
        from basis import akku_ha
        return akku_ha.AkkuTeil(ha, g, name, **k)
    if WP_WEICHE and _ist_wp_ha(g):   # WP_WEICHE_V1
        from basis import wp_ha
        return wp_ha.WpHaTeil(ha, g, name, **k)
    if ist_thermostat(g):   # STROMHEIZUNG_V1
        from basis import wp_ha
        return wp_ha.ThermostatTeil(ha, g, name, **k)
    if ist_wp(g):
        return WpTeil(ha, g, name, **k)
    if ist_fernstart(g):   # FERNSTART_V1
        return FernstartTeil(ha, g, name, **k)
    if ist_leistung(g):   # LEISTUNG_V1
        return LeistungTeil(ha, g, name, **k)
    return BetriebsartTeil(ha, g, name, **k) if ist_betriebsart(g) else GeraetTeil(ha, g, name, **k)   # BETRIEBSART_V1


# ---------------- Probe (PROBE_V1, Vertrag PROBE_V1 par. 1/3) ----------------
def probe_art(g):   # PROBE_V1
    """-> 'wp' (ist_wp) | 'schalter' (schalten.art schalter ohne Profil) | 'zahl' | None (das Geraet kennt keine Probe)"""
    sch = g.get('schalten') if isinstance(g, dict) and isinstance(g.get('schalten'), dict) else {}
    if ist_wp(g):
        return 'wp'
    if (sch.get('art') == 'schalter' or ist_betriebsart(g) or ist_leistung(g)) and not sch.get('profil'):   # BETRIEBSART_V1: die Probe einer Stufe wie am Schalter
        return 'schalter'
    return 'zahl' if sch.get('art') == 'zahl' else None


def probe_eintrag(obj, name, art, t, n_kontakte=0):   # PROBE_V1 (rein)
    """obj = Inhalt von probe.json -> (P | None, Meldung | None). P = dict(Eintrag, aktiv, seit_t, bis_t) mit aktiv = seit <= t < bis; passt der
    Eintrag nicht zum Geraet (Art, stufe, delta, trotz_sperre), traegt P 'abgelehnt' (dann stellt die Probe nichts). Fremde Fassung, kaputter Eintrag,
    Frist ungueltig oder laenger als PROBE_MAX_S: keine Probe (None) mit Meldung. Kein Eintrag: (None, None)."""
    if not isinstance(obj, dict) or obj.get('fassung') != PROBE_FASSUNG or not isinstance(obj.get('stellwege'), dict):
        return None, 'probe.json fremd (Fassung %s) -- keine Probe' % str(obj.get('fassung') if isinstance(obj, dict) else type(obj).__name__)[:30]
    e = obj['stellwege'].get(name)
    if e is None:
        return None, None
    if not isinstance(e, dict):
        return None, 'probe.json: Eintrag %s kaputt -- keine Probe' % name
    s_ = _t(e.get('seit')) if isinstance(e.get('seit'), str) else None
    b_ = _t(e.get('bis')) if isinstance(e.get('bis'), str) else None
    if s_ is None or b_ is None or not 0.0 < b_ - s_ <= PROBE_MAX_S + 1.0:
        return None, 'probe.json: Eintrag %s ohne gueltige Frist (seit/bis, hoechstens %.0f min) -- keine Probe' % (name, PROBE_MAX_S / 60.0)
    P = dict(e, aktiv=s_ <= t < b_, seit_t=s_, bis_t=b_)
    gr = None
    st, dl = e.get('stufe'), e.get('delta')
    if e.get('art') != art:
        gr = 'Art %s passt nicht zum Geraet (%s)' % (str(e.get('art'))[:20], art)
    elif not isinstance(e.get('trotz_sperre', False), bool):
        gr = 'trotz_sperre ist kein Bool'
    elif art == 'schalter' and st is not None and not (isinstance(st, int) and not isinstance(st, bool) and 1 <= st <= n_kontakte):
        gr = 'stufe %s ungueltig (1..%d)' % (str(st)[:10], n_kontakte)
    elif art == 'zahl' and dl is not None and (_zahl(dl) is None or not 1.0 <= abs(_zahl(dl)) <= PROBE_DELTA_MAX):
        gr = 'delta %s ungueltig (|delta| 1..%.0f)' % (str(dl)[:10], PROBE_DELTA_MAX)
    if gr:
        P['abgelehnt'] = gr
    return P, None


def probe_lesen(name, art, t, n_kontakte=0):   # PROBE_V1: <motor>/probe.json wie scharf.json (_sperre_json: Verweis/zu gross/kaputt = keine Probe). Wirft nie.
    try:
        j, g = rahmen._sperre_json(os.path.join(rahmen.motor_ordner(), PROBE_DATEI))
        if g == 'fehlt':
            return None, None
        if g:
            return None, 'probe.json %s -- keine Probe' % g
        return probe_eintrag(j, name, art, t, n_kontakte)
    except Exception as e:
        return None, 'probe.json nicht lesbar (%s) -- keine Probe' % rahmen.fehler_text(e, 60)


def probe_darf_grund(name, scharf, sw, d, anlage_mod):   # PROBE_V1: -> None (der Treiber darf stellen) oder der Grund (Kanal: phase abgelehnt)
    if not scharf:
        return 'der Treiber darf nicht stellen: Aufruf ohne --scharf'
    if not os.path.exists(os.path.join(d, rahmen.MARKER)):
        return 'der Treiber darf nicht stellen: Marker fehlt'
    if sw.get('steller') != STELLER:
        return 'der Treiber darf nicht stellen: Steller ist %s' % sw.get('steller')
    ns = rahmen.nicht_scharf_holen(name, sw, anlage_mod)
    if ns is not None:
        return 'der Treiber darf nicht stellen: nicht scharf: %s' % ns
    return None


def _probe_text(P, phase, grund, warten_bis=None):   # PROBE_V1: das Feld probe des Kanals
    r = {'art': P.get('art'), 'seit': P.get('seit'), 'bis': P.get('bis'), 'trotz_sperre': P.get('trotz_sperre') is True, 'phase': phase,
         'grund': None if grund is None else str(grund)[:300]}
    if PROBE_PAUSE and P.get('bis_wirksam'):   # PROBE_PAUSE_V1: nur mit verschobener Frist (sonst Byte fuer Byte wie V5)
        r['bis_wirksam'] = P['bis_wirksam']
    if PROBE_PAUSE and warten_bis is not None:
        r['warten_bis'] = rahmen.iso(dt.datetime.fromtimestamp(warten_bis, dt.timezone.utc).astimezone())
    return r


def probe_kanal(dev, E, z, t, status):   # PROBE_V1 (Schalter/Zahl): -> Feld probe des Kanals; pflegt den Merker z['g_probe']
    """aktiv: abgelehnt (darf nicht / FREMD / Eintrag passt nicht / die Kette endete vor der Entscheidung / Regel: Freigabe, Sperre, Takt-Schutz,
    Hand, Motor-Stopp) oder laeuft (Merker g_probe). Nicht mehr aktiv (Frist vorbei oder Eintrag weg) mit Merker: endet, bis der Ist dem Soll der
    Regel gleicht, dann fertig (bleibt, solange der abgelaufene Eintrag liegt, hoechstens PROBE_FERTIG_S). Ohne Merker: abgelaufener Eintrag ->
    fertig (die Probe hat nicht gestellt), sonst null."""
    P = getattr(dev, 'probe', None)
    M = z.get('g_probe') if isinstance(z.get('g_probe'), dict) else None
    pt = ((E or {}).get('teile') or {}).get('probe')
    W_ = z.get('g_probe_warte')
    if W_ is not None and not (isinstance(P, dict) and isinstance(W_, dict) and W_.get('seit') == P.get('seit') and W_.get('bis') == P.get('bis')):
        z.pop('g_probe_warte', None)   # PROBE_PAUSE_V1: der Merker gilt nur fuer genau diesen Auftrag
    if isinstance(P, dict) and P.get('aktiv'):
        if P.get('abgelehnt'):
            return _probe_text(P, 'abgelehnt', P['abgelehnt'])
        if getattr(dev, '_probe_darf', None):
            return _probe_text(P, 'abgelehnt', dev._probe_darf)
        if dev._fremd:
            return _probe_text(P, 'abgelehnt', dev._fremd)
        if not isinstance(pt, dict) or dev._E is None:
            return _probe_text(P, 'abgelehnt', 'keine Entscheidung mit Probe: %s' % str(status)[:200])
        ph, gr = pt.get('phase'), pt.get('grund')
        if ph == 'laeuft' and not (E or {}).get('stufe'):
            ph, gr = 'abgelehnt', (E or {}).get('grund')
        if ph == 'laeuft':
            z['g_probe'] = {'art': P.get('art'), 'seit': P.get('seit'), 'bis': P.get('bis'), 'trotz_sperre': P.get('trotz_sperre') is True}
        if PROBE_PAUSE and ph == 'wartet' and _zahl(pt.get('warte_bis')) is not None:   # PROBE_PAUSE_V1: der Merker verschiebt die Frist
            M_ = z.get('g_probe_warte') if isinstance(z.get('g_probe_warte'), dict) else {}
            if M_.get('seit') != P.get('seit') or M_.get('bis') != P.get('bis'):
                M_ = {'seit': P.get('seit'), 'bis': P.get('bis')}
            M_['auf'] = max(_zahl(M_.get('auf')) or 0.0, _zahl(pt['warte_bis']))
            z['g_probe_warte'] = M_
            return _probe_text(P, ph, gr, pt['warte_bis'])
        return _probe_text(P, ph, gr)
    if M is None:
        if isinstance(P, dict) and P.get('bis_t') is not None and P['bis_t'] <= t < P['bis_t'] + PROBE_FERTIG_S and not P.get('abgelehnt'):
            return _probe_text(P, 'fertig', 'Frist vorbei -- die Probe hat nicht gestellt')
        return None
    gleich = E is not None and dev._E is not None and not dev._fremd
    if gleich and dev.art() == 'zahl':
        w = (E.get('soll') or {}).get('wert')
        ist = _zahl(_state(dev._werte, dev.g['schalten'].get('entity')))
        gleich = (w is None or (ist is not None and abs(ist - w) <= TOL)) and _zahl((z.get('g_zahl') or {}).get('rueck')) is None
    elif gleich:
        gleich = all(_state(dev._werte, k['entity']) == (E.get('soll') or {}).get(k['id']) for k in dev.kontakte()
                     if k['id'] not in dev._unlesbar and k['id'] not in dev._pausiert)
        gleich = gleich and not any('Mindestlauf' in str(x) for x in (E.get('teile') or {}).get('takt_schutz') or [])   # der Mindestlauf haelt noch: endet
    wie = 'Frist vorbei' if isinstance(P, dict) else 'Eintrag geloescht'
    if not gleich:
        M.pop('fertig_t', None)
        return _probe_text(M, 'endet', '%s -- Rueckweg nach der Regel: %s' % (wie, str((E or {}).get('grund') or status)[:200]))
    ft = _zahl(M.get('fertig_t'))
    if ft is None:
        M['fertig_t'] = ft = t
    elif not isinstance(P, dict) or t >= ft + PROBE_FERTIG_S:
        z.pop('g_probe', None)
        return None
    return _probe_text(M, 'fertig', '%s -- zurueck nach der Regel (%s)' % (wie, str((E or {}).get('grund'))[:160]))


# ---------------- Lauf ----------------
def anmeldung_eintrag(obj, name):   # EINMAL_V1 (rein): Inhalt von anmeldung.json -> (Eintrag | None, Meldung | None)
    if not isinstance(obj, dict) or obj.get('fassung') != ANMELDUNG_FASSUNG or not isinstance(obj.get('stellwege'), dict):
        return None, 'anmeldung.json fremd (Fassung %s) -- keine Anmeldung' % str(obj.get('fassung') if isinstance(obj, dict) else type(obj).__name__)[:30]
    e = obj['stellwege'].get(name)
    if e is None:
        return None, None
    if not isinstance(e, dict) or not isinstance(e.get('seit'), str) or _t(e.get('seit')) is None:
        return None, 'anmeldung.json: Eintrag %s ohne gueltiges seit -- keine Anmeldung' % name
    if e.get('fertig_bis') is not None and (not isinstance(e.get('fertig_bis'), str) or _t(e['fertig_bis']) is None):
        return None, 'anmeldung.json: Eintrag %s mit ungueltigem fertig_bis -- keine Anmeldung' % name
    return dict({'seit': e['seit'], 'fertig_bis': e.get('fertig_bis'), 'von': e.get('von')}, **{k: e[k] for k in ('frist', 'frist_statt', 'frist_ab', 'frist_wahl', 'dauer_min', 'dauer_von', 'laenge', 'regeln', 'smart', 'smart_war') if e.get(k) or (k == 'regeln' and e.get(k) == '')}), None


def anmeldung_lesen(name):   # EINMAL_V1: <motor>/anmeldung.json wie probe.json (_sperre_json: Verweis/zu gross/kaputt = keine Anmeldung). Wirft nie.
    try:
        j, g = rahmen._sperre_json(os.path.join(rahmen.motor_ordner(), ANMELDUNG_DATEI))
        if g == 'fehlt':
            return None, None
        if g:
            return None, 'anmeldung.json %s -- keine Anmeldung' % g
        return anmeldung_eintrag(j, name)
    except Exception as e:
        return None, 'anmeldung.json nicht lesbar (%s) -- keine Anmeldung' % rahmen.fehler_text(e, 60)


def quellen_rollen(anlage_mod=None):   # QUELLEN_V1: {soc, untergrenze, preis: entity|None, optimierung} -- eine Rolle ohne Zuordnung ist None (Quelle unlesbar)
    if anlage_mod is None:
        try:
            from basis import anlage as anlage_mod
        except Exception:
            anlage_mod = None
    R = {}
    for k, rolle in QUELLEN_ROLLEN.items():
        try:
            R[k] = anlage_mod.ent(rolle)
        except Exception:
            R[k] = None
    try:
        R['optimierung'] = anlage_mod.ziel('optimierung')
    except (KeyError, AttributeError):   # Katalog ohne das Ziel (vor V37) bzw. Standort-Modul ohne ziel(): die Vorgabe kosten (E5: der Referenzstandort rechnet gleich)
        R['optimierung'] = 'kosten'
    except Exception:   # ein Wert, den der Katalog nicht kennt (ValueError): fail-safe 'netz' -- das Netz traegt dann kein Geraet
        R['optimierung'] = 'netz'
    return R


def netz_ergaenzt(g, anlage_mod=None):   # NETZ_ROLLE_V1
    """-> der Block, bei Ueberschuss ohne netz_w mit der Entity der Rolle netz.w (Kopie); ohne Ueberschuss, mit eigener Entity oder ohne Rolle
    unveraendert dasselbe Objekt. Wirft nie."""
    try:
        ue = ((g.get('woraus') or {}).get('gern') or {}).get('ueberschuss')
        if not NETZ_ROLLE or not isinstance(ue, dict) or ue.get('netz_w'):
            return g
        if anlage_mod is None:
            from basis import anlage as anlage_mod
        e = anlage_mod.ent('netz.w')
        if not isinstance(e, str) or '.' not in e:
            return g
        n = copy.deepcopy(g)
        n['woraus']['gern']['ueberschuss'].update({'netz_w': e, 'netz_faktor': anlage_mod.faktor('netz.w')})   # kehrt der Standort das Vorzeichen um (umkehren), auch hier
        return n
    except Exception:
        return g


def akku_entlade_rolle(anlage_mod=None):   # BEZUG_V1
    """-> {akku_entlade_w: Entity, akku_faktor: 1|-1} der Entladung des Hausakkus oder {} (kein Hausakku am Standort bzw. nicht zugeordnet)"""
    try:
        if anlage_mod is None:
            from basis import anlage as anlage_mod
        e = anlage_mod.ent('akku.entlade_w')
        return {'akku_entlade_w': e, 'akku_faktor': anlage_mod.faktor('akku.entlade_w')} if isinstance(e, str) and '.' in e else {}
    except Exception:
        return {}


def akku_rollen(anlage_mod=None):   # AKKUS_ALLE_V1
    """-> akku_entlade_rolle, dazu akku_weitere [[Entity, Faktor, Name], ...] der uebrigen Akkus (Feld entlade_w, sonst netto_w: ueber 0 gibt ab) und
    akku_fehlt: Name eines Akkus ohne Entladeleistung. Das Auto zaehlt nicht. Wirft nie; ein Standort ohne lesbare Dinge hat nur den Hausakku."""
    R = akku_entlade_rolle(anlage_mod)
    if not AKKUS_ALLE:
        return R
    try:
        if anlage_mod is None:
            from basis import anlage as anlage_mod
        D = anlage_mod.dinge('stromspeicher')
    except Exception:
        return R
    for d in D:
        if d.get('platz') == 'auto':
            continue
        n = str(d.get('text') or d.get('id'))
        if d.get('platz') == 'hausakku':
            if 'akku_entlade_w' not in R:
                R['akku_fehlt'] = n
            continue
        r = d.get('rollen') or {}
        k = next((x for x in ('entlade_w', 'netto_w') if isinstance(r.get(x), str) and '.' in r[x]), None)
        if k is None:
            R.setdefault('akku_fehlt', n)
            continue
        try:
            f = anlage_mod.faktor('d2.batterie_w') if d.get('platz') == 'zusatzakku' and k == 'netto_w' else 1
        except Exception:
            f = 1
        R.setdefault('akku_weitere', []).append([r[k], f, n])
    return R


OHNE_EINTRAG = 'scharf.json ohne Eintrag true'


def motor_scharf_grund(name, wp=False):   # SPERRE_V1 + GERAETE_SCHARF_V1 (motor.py MOTOR_V13): ein Geraet ist nur mit Eintrag true an
    """-> None (scharf.json traegt fuer name scharf true, kein Not-Aus) oder der Grund, warum der Stellweg nicht scharf ist. Wirft nie.
    WP_NOT_AUS_V1 (Bau 1b): die WP (wp=True) kennt den Not-Aus der Akku-Steuerung nicht (motor NICHT_IM_NOT_AUS_FEST; heute in HA ebenso) -- sie
    haelt der eigene Knopf 'Waermepumpe anhalten' ueber die Formel an."""
    try:
        sp = rahmen.sperre_lesen()
        if sp.get('not_aus') is not None and not wp:
            return sp['not_aus'].get('grund') or 'Not-Aus'
        nz = rahmen.nur_zeigen_wp(sp) if wp else None   # NUR_ZEIGEN_V1
        if nz:
            return nz
        if sp.get('alle_aus'):
            return sp['alle_aus']
        if name in (sp.get('aus') or {}):
            return sp['aus'][name]
        j, g = rahmen._sperre_json(os.path.join(rahmen.motor_ordner(), 'scharf.json'))
        e = ((j or {}).get('stellwege') or {}).get(name) if isinstance(j, dict) else None
        if not (isinstance(e, dict) and e.get('scharf') is True):
            return OHNE_EINTRAG + ' (ein Geraet ist nur mit dem Eintrag des Nutzers an)'
        return None
    except Exception as e:
        return 'scharf.json nicht lesbar (%s)' % rahmen.fehler_text(e, 60)


def motor_sofort(name, wp=False):   # RUECKZUG_KARENZ_V1: Not-Aus oder scharf.json-Eintrag false (Akt des Nutzers) -> Rueckzug ohne Karenz. Wirft nie.
    try:
        sp = rahmen.sperre_lesen()
        return (sp.get('not_aus') is not None and not wp) or bool(wp and rahmen.nur_zeigen_wp(sp)) or name in (sp.get('aus') or {})   # WP_NOT_AUS_V1, NUR_ZEIGEN_V1
    except Exception:
        return True


def mensch_aus(name):   # RUHE_AUSFALL_V1
    """-> False nur, wenn die App bloss technisch nicht darf (nach Abstuerzen selbst gesperrt, scharf-Datei unlesbar, Test abgelaufen, Schluessel weg ...); True: ein Mensch hat die
    Automatik aus (oder nie an), Not-Aus oder Nur zeigen -- im Zweifel ja. Wirft nie."""
    try:
        sp = rahmen.sperre_lesen()
        if sp.get('not_aus') is not None:
            return True
        if sp.get('alle_aus'):
            return False
        if name in (sp.get('aus') or {}):
            return ((sp.get('eintraege') or {}).get(name) or {}).get('von') != 'Motor'
        return motor_scharf_grund(name) is not None   # kein Eintrag: nie eingeschaltet
    except Exception:
        return True


def _darf_vorab(name, scharf, sw, d, anlage_mod, gereicht):
    return bool(scharf) and os.path.exists(os.path.join(d, rahmen.MARKER)) and sw.get('steller') == STELLER \
        and rahmen.nicht_scharf_holen(name, gereicht, anlage_mod) is None


def anschluss_lage(ha, anlage_mod, t):   # ANSCHLUSS_LAST_V1: wirft nie; ein unlesbarer Standort haelt kein Geraet an (der Lauf endet ohnehin mit FEHLER)
    try:
        from basis import anschluss
        if anlage_mod is None:
            from basis import anlage as anlage_mod
        return anschluss.last_lage(anlage_mod, ha.zustand, t.timestamp())
    except Exception:   # noqa: BLE001
        return None


def geraet_lauf(g, ha, scharf=False, ordner=None, absicht=None, t=None, anlage_mod=None, geraete=None, teil=None, rueckzug=False):
    """ein Lauf fuer ein Geraet: Rahmen-Lauf + Nachsorge (Schutz, RUECKZUG_V1 mit rueckzug oder scharf) + Kanal-Felder. Wirft nie.
    AKKU_WEICHE_V1: ein Geraet mit schalten.art akku laeuft ueber basis.akku_ha.lauf (eigene Regel, eigener Kanal, keine Probe)."""
    if AKKU_WEICHE and _ist_akku(g):   # AKKU_WEICHE_V1
        from basis import akku_ha
        return akku_ha.lauf(g, ha, scharf, ordner, absicht, t, anlage_mod, teil, rueckzug)
    if WP_WEICHE and _ist_wp_ha(g):   # WP_WEICHE_V1
        from basis import wp_ha
        return wp_ha.lauf(g, ha, scharf, ordner, absicht, t, anlage_mod, teil, rueckzug)
    if ist_thermostat(g):   # STROMHEIZUNG_V1
        from basis import wp_ha
        return wp_ha.lauf(g, ha, scharf, ordner, absicht, t, anlage_mod, teil, rueckzug)
    ordner = ordner or rahmen.ordner_std()
    t = t or rahmen.jetzt()
    ap = absicht or rahmen.absicht_std()
    g = netz_ergaenzt(g, anlage_mod)   # NETZ_ROLLE_V1
    name = g.get('stellweg') or 'ding_%s' % g.get('id')
    d = os.path.join(ordner, rahmen._sauber_name(name))
    dev = teil or teil_neu(ha, g, name)
    if ist_wp(g) and not isinstance(dev, WpTeil):   # TREIBER_GERAET_V3: die WP nur mit WpTeil
        dev = WpTeil(ha, g, name, uhr=dev.uhr, schlaf=dev.schlaf, mono=dev.mono, motor_ordner=dev.motor_ordner, max_s=dev.max_s)
    elif not ist_wp(g) and ist_leistung(g) != isinstance(dev, LeistungTeil):   # LEISTUNG_V1: die Art wechselte (Standort neu)
        dev = teil_neu(ha.ha if isinstance(ha, (_BaHa, _LsHa)) else ha, g, name, uhr=dev.uhr, schlaf=dev.schlaf, mono=dev.mono, motor_ordner=dev.motor_ordner, max_s=dev.max_s)
    elif not ist_wp(g) and ist_fernstart(g) != isinstance(dev, FernstartTeil):   # FERNSTART_V1: die Art wechselte (Standort neu)
        dev = (FernstartTeil if ist_fernstart(g) else GeraetTeil)(ha, g, name, uhr=dev.uhr, schlaf=dev.schlaf, mono=dev.mono, motor_ordner=dev.motor_ordner, max_s=dev.max_s)
    elif not ist_wp(g) and ist_betriebsart(g) != isinstance(dev, BetriebsartTeil):   # BETRIEBSART_V1: die Art wechselte (Standort neu)
        dev = (BetriebsartTeil if ist_betriebsart(g) else GeraetTeil)(ha.ha if isinstance(ha, _BaHa) else ha, g, name, uhr=dev.uhr, schlaf=dev.schlaf, mono=dev.mono,
                                                                     motor_ordner=dev.motor_ordner, max_s=dev.max_s)
    dev.g0 = g
    dev.ablage = d
    if isinstance(dev, WpTeil):
        dev.anlage_mod = anlage_mod
    try:
        sw = stellweg_des_geraets(name, g, anlage_mod)
    except Exception as e:
        erg = {'fassung': FASSUNG, 'stellweg': name, 'treiber': STELLER, 'stand': rahmen.iso(t), 'betrieb': 'schatten', 'meldungen': [],
               'status': 'FEHLER: Standort: %s -- stellt nichts' % rahmen.fehler_text(e, 120), 'soll': None, 'ist': None, 'geschrieben': False,
               'wuerde_schreiben': False}
        os.makedirs(d, exist_ok=True)
        rahmen._kanal(d, erg)
        return erg
    dev._normal_wort = sw['normal']['wort']
    motor_aus = motor_scharf_grund(name, ist_wp(g))   # SPERRE_V1 + GERAETE_SCHARF_V1; WP_NOT_AUS_V1
    dev.automatik_aus = str(motor_aus).startswith((OHNE_EINTRAG, 'aus seit '))   # ERSTER_LAUF_V1: der Nutzer hat die Automatik aus (oder noch nie an)
    dev.motor_sofort = motor_sofort(name, ist_wp(g))   # RUECKZUG_KARENZ_V1: Not-Aus und Eintrag false wirken sofort
    dev.mensch_aus = mensch_aus(name) if dev._laedt_ohne_app() else True   # RUHE_AUSFALL_V1
    if motor_aus:
        sw['nicht_scharf'] = 'Motor: %s' % motor_aus
    a, _ga = rahmen.absicht_lesen(ap, t)
    zl = rahmen.soll_aus_absicht(a, name, t)[0] if a is not None else None
    if ist_empfehlung(g) and zl is None and isinstance(a, dict):   # EMPFEHLUNG_PLAN_V1: NICHT SCHARF sperrt das Stellen, nicht die Auskunft
        s_ = (a.get('stellwege') or {}).get(name)
        if isinstance(s_, dict) and str(s_.get('status')).startswith(rahmen.NICHT_SCHARF_TEXT):
            zl = rahmen.soll_aus_absicht(dict(a, stellwege={name: dict(s_, status='OK')}), name, t)[0]
    dev.plan_kaputt = ist_empfehlung(g) and isinstance(a, dict) and str(((a.get('stellwege') or {}).get(name) or {}).get('status')).startswith('FEHLER')   # EMPFEHLUNG_PLAN_V1
    dev._zeile = zl.get('ab') if zl and not waerme_bauart(g) else None   # STROMHEIZUNG_V1: ohne Zeilen-Sperre -- eine Zeile gilt dort Stunden, das Haus wuerde kalt
    dev.fehlt_normal = bool(waerme_bauart(g)) or nur_ueberschuss(g)   # STROMHEIZUNG_V1: fehlt sie im Plan, gilt sie wie ohne Plan; AUCH_OHNE_PLAN_V1 ebenso, sonst liefe es ohne Sonne weiter
    dev.umfeld = umfeld_bauen(geraete if geraete is not None else [g], absicht_roh(ap, t), t.timestamp())
    dev.uebernahme = _darf_vorab(name, scharf, sw, d, anlage_mod, sw)
    dev.anschluss = anschluss_lage(ha, anlage_mod, t) if dev.uebernahme else None   # ANSCHLUSS_LAST_V1
    pm = None
    if PROBE:   # PROBE_V1: der Auftrag je Lauf frisch; er wirkt nur, wenn der Treiber stellen darf
        dev.probe, pm = probe_lesen(name, probe_art(g), t.timestamp(), 1 if ist_leistung(g) else len((g.get('schalten') or {}).get('stufen' if ist_betriebsart(g) else 'kontakte') or []))   # BETRIEBSART_V1
        if PROBE_PAUSE and dev.probe:   # PROBE_PAUSE_V1: die Frist eines wartenden Auftrags (Merker im Zustand, nur gelesen)
            try:
                zw_, _gw = rahmen.json_lesen(os.path.join(d, 'zustand.json'))
            except Exception:
                zw_ = None
            probe_warte_frist(dev.probe, zw_, t.timestamp())
        dev._probe_darf = probe_darf_grund(name, scharf, sw, d, anlage_mod) if dev.probe else None
        if dev.probe and dev.probe.get('aktiv') and not dev.probe.get('abgelehnt') and not dev._probe_darf:
            dev._zeile = 'probe:%s' % dev.probe.get('seit')   # HERZSCHLAG_V1 Zeilen-Sperre: die Zeile der Probe ist ihr Auftrag
    am = None
    if EINMAL and ist_einmal(g):   # EINMAL_V1: die Anmeldung je Lauf frisch (wie probe.json)
        dev.umfeld['anmeldung'], am = anmeldung_lesen(name)
        if ist_fernstart(g):   # GERAET_MELDET_V1
            dev.umfeld['meldet'] = meldet_lesen(name)
    if QUELLEN and hat_quellen(g):   # QUELLEN_V1: die Rollen des Planers und das Ziel, nur fuer ein Geraet mit den Feldern
        dev.umfeld['rollen'] = quellen_rollen(anlage_mod)
    if bezug_zaehlt(((g.get('woraus') or {}).get('gern') or {}).get('ueberschuss')):   # BEZUG_V1
        dev.umfeld['rollen'] = dict(dev.umfeld.get('rollen') or {}, **akku_rollen(anlage_mod))
        dev.umfeld['ruht'] = ruhende(geraete or [], g, ordner, t.timestamp())   # TAGESMENGE_V1, RUHT_V1
    erg = rahmen.lauf(name, dev, scharf, sw, dev.schutz(), ordner, ap, t, None, anlage_mod)
    if pm:   # PROBE_V1: eine kaputte/fremde probe.json einmal je Lauf im Kanal
        erg['meldungen'].append('PROBE: %s' % pm)
    if am:   # EINMAL_V1: eine kaputte/fremde anmeldung.json einmal je Lauf im Kanal
        erg['meldungen'].append('ANMELDUNG: %s' % am)
    try:
        erg = dev.nachsorge(name, erg, d, ordner, rueckzug)
    except Exception as e:
        erg['status'] = 'FEHLER: Nachsorge: %s (Lauf: %s)' % (rahmen.fehler_text(e, 100), str(erg.get('status'))[:100])
    if isinstance(dev, WpTeil):   # TREIBER_GERAET_V3: Kanal der WP (folge, formel, meldung)
        return kanal_fertig_wp(dev, d, erg, zl)
    return kanal_fertig(dev, d, erg, zl)


def ansage_kanal(dev, erg):
    """GERAET_ANGESAGT_V1: die angesagten Werte in erg stellt_hier (auch in dem Lauf, der sie sendet: kommt einer spaet an, kennt ihn der Schutz), solange gewartet wird mit dem Grund."""
    if dev._fremd or not dev._angesagt:
        return
    if dev._ansage_wartet:
        erg['grund'] = dev._ansage_text
        if not erg['stellt_hier']:   # noch steht der Normalzustand
            erg['stufe'] = len(dev.kontakte()) if normal_an(dev.g) else 0
    for e_, (w_, _b) in dev._angesagt.items():
        if e_ in erg['stellt_hier'] and erg['stellt_hier'][e_] != w_:   # WERT_ANGESAGT_V1: noch steht der alte Wert von uns -- der Schutz nimmt beide zurueck
            erg.setdefault('angesagt', {})[e_] = w_
        erg['stellt_hier'].setdefault(e_, w_)


def kanal_fertig(dev, d, erg, zl=None):
    """Kanal-Felder GERAET_V1 par. 4: grund, stufe, soll, ist, ablauf, stellt_hier, zeuge (und absicht_soll = das Soll des Rahmens)"""
    try:
        z, _g = rahmen.json_lesen(os.path.join(d, 'zustand.json'))
        z = z if isinstance(z, dict) else {}
        E = dev._E
        wuerde = False
        if E is None and dev._ok:   # die Kette endete vor der Entscheidung (FREMD, Hand, Test ...): Auskunft 'wuerde'
            soll_r = erg.get('soll') if isinstance(erg.get('soll'), dict) and 'quelle' in (erg.get('soll') or {}) else None
            P_, dev.probe = dev.probe, None   # PROBE_V1: die Auskunft 'wuerde' rechnet nach der Regel (die Kette endete vor der Entscheidung)
            E = entscheide(dev.g, dev._werte, dev.absicht_zeile(soll_r) if soll_r else (dev.absicht_zeile(dict(zl, quelle='Absicht')) if zl else None),
                           z, dev._jetzt or time.time(), dev.umfeld)
            dev.probe = P_
            wuerde = True
            if isinstance((E or {}).get('zustand'), dict) and 'g_minuten' in E['zustand']:   # die Glaettung laeuft auch im Schatten/FREMD mit (B7)
                z['g_minuten'] = E['zustand']['g_minuten']
        if ist_empfehlung(dev.g) and dev._ok:   # EMPFEHLUNG_PLAN_V1: die Auskunft gilt auch ohne Automatik (hier schaltet ohnehin nie jemand)
            E = entscheide(dev.g, dev._werte, dev.absicht_zeile(dict(zl, quelle='Absicht')) if zl else None, z, dev._jetzt or time.time(), dev.umfeld)
            if str(erg.get('status')).startswith('STOPP: Empfehlung: '):
                erg['status'] = 'OK: nur Empfehlung, stellt nie'
            if getattr(dev, 'plan_kaputt', False):   # der Plan kann dieses Geraet nicht rechnen: das bleibt, also sagen
                E['grund'] = 'Empfehlung: keine Startzeit, Angaben zum Geraet nicht lesbar'
                erg['status'] = 'FEHLER: %s' % E['grund']
        if erg.get('geschrieben') and dev._werte:   # nach dem Schreiben: Ist und stellt_hier vom neuen Stand
            for e_ in dev.schreib_entities():
                try:
                    zz_ = dev.ha.zustand(e_)
                    if isinstance(zz_, dict):
                        dev._werte[e_] = zz_
                except Exception:
                    pass
        erg['absicht_soll'] = erg.get('soll') if isinstance(erg.get('soll'), dict) and 'wort' in (erg.get('soll') or {}) else erg.get('absicht_soll')
        erg['ist_roh'] = erg.get('ist') if isinstance(erg.get('ist'), dict) and 'ok' in erg.get('ist') else erg.get('ist_roh')
        if str(erg.get('status')).startswith('STOPP: FREMD: '):   # FREMD_HA_V1: das Wort des Vertrags vorn
            erg['status'] = '%s -- wuerde %s' % (str(erg['status'])[len('STOPP: '):].replace(' -- stellt nicht', ''), json.dumps((E or {}).get('soll'), sort_keys=True))
        erg['grund'] = (E or {}).get('grund')
        erg['stufe'] = (E or {}).get('stufe')
        erg['soll'] = (E or {}).get('soll')
        erg['wuerde'] = wuerde or bool(erg.get('wuerde_schreiben'))
        erg['teile'] = (E or {}).get('teile')
        erg['ist'] = dev.ist_kurz() if dev._werte else None
        erg['satz_werte'] = satz_werte(dev.g, dev._werte) if dev._werte else None   # SATZ_WERT_V1
        x = None if dev._fremd else dev.ablauf(z)   # FREMD_REIN_V1: waehrend FREMD laeuft nichts von uns ab
        erg['ablauf'] = None if x is None else rahmen.iso(dt.datetime.fromtimestamp(x, dt.timezone.utc).astimezone())
        erg['stellt_hier'] = dev.stellt_hier(z) if (dev._werte and not dev._fremd) else {}   # FREMD_REIN_V1: waehrend FREMD gehoert nichts uns
        ansage_kanal(dev, erg)   # GERAET_ANGESAGT_V1
        b_ = _zahl((z.get('g_zahl') or {}).get('basis')) if (dev.art() == 'zahl' and not dev._fremd) else None   # BASIS_KANAL_V1 (S2); FREMD_REIN_V1: leer
        if EINMAL and ist_einmal(dev.g):   # EINMAL_V1: Kanal einmal {phase, start, fertig_bis} oder null (ohne Anmeldung)
            erg['einmal'] = ((E or {}).get('teile') or {}).get('einmal')
        if ist_empfehlung(dev.g):   # EMPFEHLUNG_PLAN_V1: Kanal empfehlung {start, ende} oder null
            erg['empfehlung'] = ((E or {}).get('teile') or {}).get('empfehlung')
        if isinstance(dev, FernstartTeil) and (E or {}).get('fehler') and str(erg.get('status')).startswith(('OK', 'SCHATTEN')):   # FERNSTART_V1: Fehlerkanal
            erg['status'] = 'FEHLER: %s' % E.get('grund')
        erg['basis'] = {dev.g['schalten'].get('entity'): b_} if b_ is not None else dict((e_, x_[1]) for e_, x_ in dev._angesagt.items() if dev.art() == 'zahl' and not dev._fremd)   # GERAET_ANGESAGT_V1
        if isinstance(dev, LeistungTeil):   # LEISTUNG_V1: Grundwert 0 (Rueckweg des HA-Schutzes) und die Leistung in Watt
            erg['basis'] = {dev._entity(): 0.0}
            erg['leistung'] = dict(((E or {}).get('teile') or {}).get('leistung') or {}, entity=dev._entity())
        if isinstance(dev, BetriebsartTeil):   # BETRIEBSART_V1: die Entity, ihr Normalwert (Rueckweg des HA-Schutzes) und die Betriebsart jetzt
            erg['betriebsart'] = {'entity': dev._entity(), 'normal': dev.ha.sch.get('normal'), 'ist': _state(dev._werte, dev._entity()) if dev._werte else None,
                                  'soll': ((E or {}).get('teile') or {}).get('betriebsart')}
            a_ = dev.ausfall(z) if erg.get('betrieb') == 'scharf' or dev._nur_technisch(erg, z) else None
            if a_:   # RUHE_AUSFALL_V1: sonst fehlt das Feld
                erg['ausfall'] = a_
        if 'ABGELEHNT: ' in str(erg.get('status')):   # ABGELEHNT_SICHTBAR_V1 (P1-B36): sonst stuende im Fenster das Gewollte ('laedt nach Plan'), waehrend nichts geschrieben wird
            erg['wort'], erg['grund'] = 'Fehler', 'Plan abgelehnt -- die App stellt nichts'
        elif waerme_bauart(dev.g) and dev.uebernahme and dev.art() == 'schalter' and dev._werte and erg.get('stufe') and dev._pausiert and not any(_state(dev._werte, k_['entity']) == 'on' for k_ in dev.kontakte()):
            erg['wort'] = 'aus'   # von Hand aus, die App wartet: es laeuft nicht
            if len(dev._pausiert) == len(dev.kontakte()):
                erg['grund'] = 'von Hand ausgeschaltet -- die App wartet'
        if PROBE:   # PROBE_V1: null ohne Probe
            erg['probe'] = probe_kanal(dev, None if wuerde else E, z, dev._jetzt or time.time(), erg.get('status'))
            if (erg['probe'] or {}).get('phase') in ('laeuft', 'endet') and str(erg.get('status')).startswith('OK'):   # ZP SOLL 4: nicht 'OK: aus geschrieben (Normalzustand)'
                so_ = (E or {}).get('soll') or {}
                erg['status'] = 'OK: Probe -- %s (%s)' % (('Wert %s' % so_.get('wert')) if dev.art() == 'zahl' else ', '.join('%s %s' % (k_, so_.get(k_)) for k_ in sorted(so_)),
                                                          erg['probe']['phase'])
        if dev._werte:
            erg['zeuge'] = zeuge(dev.g, dev._werte, E, z, dev._jetzt or time.time())
            rahmen.atomar(os.path.join(d, 'zustand.json'), z)
    except Exception as e:
        erg.setdefault('meldungen', []).append('Kanal-Felder: %s' % rahmen.fehler_text(e, 100))
    rahmen._kanal(d, erg)
    return erg


def _kanal_stand(ordner, n):   # ZEITBUDGET_REIHE_V1
    k, _g = rahmen.json_lesen(os.path.join(ordner or rahmen.ordner_std(), rahmen._sauber_name(n), 'kanal.json'))
    return (_t(k.get('werte_von') or k.get('stand')) if isinstance(k, dict) else None) or 0.0   # ZP SOLL 3: ein uebersprungenes Geraet zaehlt ab seinem letzten echten Lauf


def kanal_uebersprungen(ordner, n, status, t=None):   # ZEITBUDGET_REIHE_V1 (S5): auch ein uebersprungenes Geraet hat einen Kanal mit echtem Stand
    """die Felder, die Integration und Motor fuer den Schutz brauchen (stellt_hier, ablauf, basis), bleiben aus dem letzten Kanal stehen"""
    d = os.path.join(ordner or rahmen.ordner_std(), rahmen._sauber_name(n))
    alt, _g = rahmen.json_lesen(os.path.join(d, 'kanal.json'))
    alt = alt if isinstance(alt, dict) else {}
    erg = {'fassung': FASSUNG, 'stellweg': n, 'treiber': STELLER, 'stand': rahmen.iso(t or rahmen.jetzt()), 'betrieb': 'schatten', 'status': status,
           'meldungen': [], 'soll': None, 'ist': None, 'geschrieben': False, 'wuerde_schreiben': False}
    if alt.get('betrieb'):
        erg['betrieb_echt'] = alt.get('betrieb_echt', alt['betrieb'])   # RUHT_V1: ist seine Automatik aus oder nur dieser Lauf ausgefallen?
    for k in ('stellt_hier', 'ablauf', 'basis', 'stufe', 'grund', 'knopf', 'folgt', 'am_geraet_aus', 'geraet_aus_merk', 'ausfall'):   # knopf, folgt: ohne sie drueckt die Integration beim Ausfall den Knopf nicht und haelt die Leistung fuer eine Hand
        if k in alt:
            erg[k] = alt[k]
    if UEBERSPRUNGEN_FELDER:   # UEBERSPRUNGEN_FELDER_V1 (Paket 10): die Auskunft des letzten echten Laufs bleibt stehen (sonst stand formel null)
        for k in ('formel', 'folge', 'meldung', 'profil', 'teile', 'zeuge', 'satz_werte'):
            if k in alt:
                erg[k] = alt[k]
        erg['werte_von'] = alt.get('werte_von') or alt.get('stand')   # wann diese Felder gerechnet wurden (der letzte echte Lauf)
    if PROBE and 'probe' in alt:   # PROBE_V1: das Feld probe bleibt aus dem letzten Kanal stehen
        erg['probe'] = alt['probe']
    os.makedirs(d, exist_ok=True)
    rahmen._kanal(d, erg)
    return erg


def standort_frisch():   # NICHT_SCHARF_FRISCH_V1
    te.standort_frisch()


def _ha_fuer(ha, name):
    """ABSENDER_V1: der HA-Zugang im Namen dieses Stellwegs (das Schreibtor nennt in seiner Liste das richtige Geraet); eine Attrappe bleibt, wie sie ist"""
    f = getattr(ha, 'fuer', None)
    return f(name) if callable(f) else ha


def schleife(ha, namen, scharf, ordner, absicht, takt=TAKT_S, dauer=None, einmal=False, aus=print, uhr=None, schlaf=None, jetzt=None, anlage_mod=None,
             rueckzug=False):
    """namen None = --alle (Steller ha_profil); sonst die Liste der Stellwege. Am Ende geordnetes Beenden je Geraet -- EINMAL_OHNE_BEENDEN_V1: nur
    ohne --einmal (SIGTERM, Ende von --dauer). Mit --einmal ruft die App je Minute einen Lauf; ein Beenden stellte sonst jede Minute den
    Normalzustand. Mit --einmal gilt EINMAL_GESAMT_S fuer alle Geraete zusammen (je Geraet der Rest, hoechstens GERAET_MAX_S)."""
    uhr, schlaf = uhr or time.time, schlaf or time.sleep
    stopp = [False]

    def _halt(_s, _f):
        stopp[0] = True
    alt = {}
    for s in (signal.SIGTERM, signal.SIGINT):
        try:
            alt[s] = signal.signal(s, _halt)
        except ValueError:
            pass
    ende = None if dauer is None else uhr() + dauer
    letzt, teile = {}, {}

    def auswahl():
        G = geraete_holen(anlage_mod)
        r = []
        for g in G:
            n = g.get('stellweg')
            if namen is not None:
                if n in namen:
                    r.append(g)
                continue
            try:
                if stellweg_des_geraets(n, g, anlage_mod).get('steller') == STELLER:
                    r.append(g)
            except Exception as e:
                aus('%s %s FEHLER: Standort: %s' % (rahmen.iso(rahmen.jetzt()), n, rahmen.fehler_text(e, 80)))
        return G, r
    G, R = [], []
    try:
        while not stopp[0]:
            standort_frisch()
            try:
                G, R = auswahl()
            except Exception as e:
                aus('%s FEHLER: Standort: %s' % (rahmen.iso(rahmen.jetzt()), rahmen.fehler_text(e)))
                R = []
            t_lauf = uhr()
            R = sorted(R, key=lambda g_: _kanal_stand(ordner, g_['stellweg']))   # ZEITBUDGET_REIHE_V1 (S5): das am laengsten nicht gelaufene zuerst
            for g in R:
                n = g['stellweg']
                tl = teile.get(n) or teile.setdefault(n, teil_neu(_ha_fuer(ha, n), g, n, uhr=uhr, schlaf=schlaf))
                if einmal:   # EINMAL_OHNE_BEENDEN_V1: Zeitbudget des einen Laufs
                    rest = EINMAL_GESAMT_S - (uhr() - t_lauf)
                    if rest < 2.0:
                        k_ = kanal_uebersprungen(ordner, n, 'UEBERSPRUNGEN: Zeitbudget %.0f s des Laufs verbraucht' % EINMAL_GESAMT_S, jetzt() if jetzt else None)
                        aus('%s %s %s' % (k_['stand'], n, k_['status']))
                        continue
                    tl.max_s = min(GERAET_MAX_S, rest)
                try:
                    e = geraet_lauf(g, _ha_fuer(ha, n), scharf, ordner, absicht, jetzt() if jetzt else None, anlage_mod, G, tl, rueckzug)
                except Exception as ex:
                    e = {'stand': rahmen.iso(rahmen.jetzt()), 'status': 'FEHLER: Schleife: %s' % rahmen.fehler_text(ex)}
                if e['status'] != letzt.get(n):
                    aus('%s %s %s' % (e['stand'], n, e['status']))
                    letzt[n] = e['status']
            if einmal:
                break
            weiter = uhr() + takt
            while not stopp[0] and uhr() < weiter and (ende is None or uhr() < ende):
                schlaf(0.2)
            if ende is not None and uhr() >= ende:
                break
    finally:
        standort_frisch()
        for g in ([] if einmal else R):   # EINMAL_OHNE_BEENDEN_V1: mit --einmal kein geordnetes Beenden
            n = g['stellweg']
            tl = teile.get(n) or teil_neu(_ha_fuer(ha, n), g, n, uhr=uhr, schlaf=schlaf)
            try:
                sw = stellweg_des_geraets(n, g, anlage_mod)
                ma = motor_scharf_grund(n, ist_wp(g))   # WP_NOT_AUS_V1
                if ma:
                    sw['nicht_scharf'] = 'Motor: %s' % ma
                d = os.path.join(ordner or rahmen.ordner_std(), rahmen._sauber_name(n))
                tl.ablage = d
                b = rahmen.beenden(n, tl, scharf, sw, ordner, jetzt() if jetzt else None, anlage_mod)
                aus('%s %s %s' % (b['stand'], n, b['status']))
            except Exception as ex:
                aus('%s %s FEHLER: Beenden: %s' % (rahmen.iso(rahmen.jetzt()), n, rahmen.fehler_text(ex)))
        for s, h in alt.items():
            signal.signal(s, h)
    return 0


def _arg(argv, name, vorgabe=None):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
    return vorgabe


class _OhneZugang(object):
    def __init__(self, grund):
        self.grund = grund

    def zustand(self, eid):
        raise IOError('HA-Zugang fehlt (%s)' % self.grund)

    def dienst(self, domain, dienst, daten):
        raise IOError('HA-Zugang fehlt (%s)' % self.grund)


def main(argv):
    if '--selbsttest' in argv:
        return selbsttest()
    if '--mutanten' in argv:
        return mutanten()
    name = _arg(argv, '--stellweg')
    if not name and '--alle' not in argv:
        print(__doc__)
        return 2
    try:
        from basis import zugang, ha as ha_mod
        url, tok = zugang.ha_zugang()
        ha = ha_mod.HA(url, tok, timeout=HTTP_TIMEOUT_S)
    except Exception as e:
        ha = _OhneZugang(rahmen.fehler_text(e, 80))
    try:
        takt = float(_arg(argv, '--takt', TAKT_S))
        d = _arg(argv, '--dauer')
        dauer = None if d is None else float(d)
    except ValueError as e:
        print('FEHLER: %s' % rahmen.fehler_text(e))
        return 2
    return schleife(ha, None if '--alle' in argv else [name], '--scharf' in argv, _arg(argv, '--ordner'), _arg(argv, '--absicht'), takt, dauer,
                    '--einmal' in argv, rueckzug='--rueckzug' in argv)   # RUECKZUG_V1


# ---------------- HA-Attrappe (feste Uhr) ----------------
class HaAttrappe(object):
    """Zustaende wie HA-REST (state, attributes, last_changed, last_updated), Dienste switch/input_boolean/input_number/number/automation"""

    def __init__(self, t):
        self.t = float(t)
        self.z, self.log, self.klebt, self.weg = {}, [], set(), False
        self.nach_dienst = None

    def uhr(self):
        return self.t

    def schlaf(self, s):
        self.t += s

    def setze(self, eid, state, lc=None, lu=None, **attr):
        alt = self.z.get(eid)
        lc_ = lc if lc is not None else (alt['lc'] if alt and alt['state'] == str(state) else self.t)
        self.z[eid] = {'state': str(state), 'attributes': dict(attr), 'lc': lc_, 'lu': lu if lu is not None else self.t}

    def zustand(self, eid):
        if self.weg:
            raise ConnectionRefusedError(111, 'Connection refused')
        z = self.z.get(eid)
        if z is None:
            return None
        f = lambda x: dt.datetime.fromtimestamp(x, dt.timezone.utc).isoformat()   # noqa: E731
        return dict({'entity_id': eid, 'state': z['state'], 'attributes': json.loads(json.dumps(z['attributes'])), 'last_changed': f(z['lc']),
                     'last_updated': f(z['lu'])}, **({'last_reported': f(z['lr'])} if 'lr' in z else {}))

    def alle(self, eids):
        return dict((e, self.zustand(e)) for e in eids if self.zustand(e) is not None)

    def dienst(self, domain, dienst, daten):
        if self.weg:
            raise ConnectionRefusedError(111, 'Connection refused')
        eid = daten.get('entity_id')
        self.log.append((self.t, domain, dienst, json.dumps(daten, sort_keys=True)))
        if (domain, dienst) == ('miele', 'set_program') and set(daten) == {'device_id', 'program_id'}:   # FS_PROGRAMM_V1
            return '[]'
        if (domain, dienst) == ('home_connect', 'start_selected_program') and set(daten) == {'device_id'}:   # START_WEGE_V1
            return '[]'
        if eid not in self.z or eid.split('.', 1)[0] != domain:
            raise IOError('HTTP 400: %s/%s.%s' % (eid, domain, dienst))
        if dienst in ('turn_on', 'turn_off'):
            neu = 'on' if dienst == 'turn_on' else 'off'
        elif dienst == 'set_value':
            neu = str(float(daten['value']))
        elif dienst == 'select_option':   # TREIBER_GERAET_V3 (WP-Profil)
            neu = str(daten['option'])
        elif dienst == 'set_operation_mode':   # BETRIEBSART_V1 (water_heater)
            neu = str(daten['operation_mode'])
        elif dienst == 'press':   # FERNSTART_V1 (Start-Knopf: der Stand ist der Zeitpunkt des Drucks)
            neu = dt.datetime.fromtimestamp(self.t, dt.timezone.utc).isoformat()
        elif dienst == 'increment':   # TREIBER_GERAET_V3 (Stopp-Zaehler)
            neu = str(int(float(self.z[eid]['state'])) + 1)
        else:
            raise IOError('HTTP 400: Dienst %s unbekannt' % dienst)
        if eid not in self.klebt and self.z[eid]['state'] != neu:
            self.z[eid]['state'], self.z[eid]['lc'] = neu, self.t
            self.z[eid]['lu'] = self.t
        if self.nach_dienst:
            self.nach_dienst(eid, neu)
        return '[]'


# ---------------- Selbsttest ----------------
# Testdaten: vier Geraete-Bloecke mit neutralen Entities (Form wie ein Standort mit Luefter, Heizkoerper, Heizkurve, WP), eingebettet --
# der Selbsttest liest keine Datei und traegt keinen Standort (Datenschutz e5812a A7)
_TESTGERAETE_TEXT = (
    '{"bad_hk":{"fassung":"GERAET_V1","ha_regel":["automation.test_b_regel"],"ha_regel_ids":["test_b_regel_id"],"id":"bad_hk","leistung":{"art":"'
    'stufen","messung":"sensor.test_b_leistung","w":[1000,2000]},"name":"Test-Heizkoerper","rang":30,"schalten":{"art":"schalter","kontakte":[{"e'
    'ntity":"switch.test_b_oben","id":"oben","ziel":"oben"},{"entity":"switch.test_b_unten","id":"unten","ziel":"unten"}],"normal":"aus","profil"'
    ':null},"schutz":{"ablauf_s":300,"freigabe":{"entity":"input_boolean.test_b_aktiv","op":"==","text":"Manager aus","unlesbar":"falsch","wert":'
    '"on"},"fremd_aus":["automation.test_wp_regel"],"frische_min":null,"hand_min":60,"min_lauf_min":0,"pause_min":0,"sperren":[],"starts_tag":nul'
    'l,"zeitfenster":null},"stellweg":"ding_bad_hk","vorlage":"heizkoerper_elektrisch","woraus":{"budget":{"heute_kwh":{"entity":"sensor.test_b_t'
    'ag","vorgabe":0},"max_kwh":{"entity":"input_number.test_b_max","vorgabe":3},"max_kwh_vorladen":{"entity":"input_number.test_b_max_vorladen",'
    '"vorgabe":8}},"gern":{"absicht":true,"ueberschuss":{"aus_w":[350,800],"ein_w":[500,950],"glaetten_min":5,"netz_w":"sensor.test_netz_w","rese'
    'rve":"rang"},"wenn":[]},"noetig":{"immer":false,"ohne_plan":false}},"zeuge":{"art":"bad_manager","entities":{"aktiv":"input_boolean.test_b_a'
    'ktiv","freigabe":{"oben":"binary_sensor.test_b_frei_oben","unten":"binary_sensor.test_b_frei_unten"},"mittel":"sensor.test_b_mittel"},"schwe'
    'llen":{"aus_w":[350,800],"ein_w":[500,950]}},"ziel":{"art":"temperatur_halten","fuehler":[{"bereich":[-900,900],"entities":[{"alter_attribut'
    '":"quelle_stand","entity":"sensor.test_b_t_oben","max_alter_h":2,"soll":{"entity":"input_number.test_b_soll","vorgabe":23}},{"entity":"senso'
    'r.test_b_ersatz1","soll":{"entity":"input_number.test_b_soll_ersatz","vorgabe":22}},{"entity":"sensor.test_b_ersatz2","soll":{"entity":"inpu'
    't_number.test_b_soll_ersatz","vorgabe":22}}],"id":"oben","wahl":"erster"},{"bereich":[-900,900],"entities":[{"alter_attribut":"quelle_stand"'
    ',"entity":"sensor.test_b_t_unten","max_alter_h":2,"soll":{"entity":"input_number.test_b_soll","vorgabe":23}},{"entity":"sensor.test_b_ersatz'
    '1","soll":{"entity":"input_number.test_b_soll_ersatz","vorgabe":22}},{"entity":"sensor.test_b_ersatz2","soll":{"entity":"input_number.test_b'
    '_soll_ersatz","vorgabe":22}}],"id":"unten","wahl":"erster"}],"hysterese_k":0.5,"plus_k":{"entity":"input_number.test_b_plus","vorgabe":3}}},'
    '"haus":{"fassung":"GERAET_V1","ha_regel":["automation.test_h_regel"],"ha_regel_ids":["test_h_regel_id"],"id":"haus","leistung":{"art":"stufe'
    'nlos","messung":null,"w":0},"name":"Test-Heizkurve","rang":20,"schalten":{"art":"zahl","bereich":[-100,100],"bestaetige":"number.test_h_best'
    'aetigt","entity":"input_number.test_h_wunsch","normal":"basis","profil":null,"schritt":10},"schutz":{"ablauf_s":1800,"freigabe":null,"fremd_'
    'aus":[],"frische_min":null,"hand_min":null,"min_lauf_min":0,"pause_min":0,"sperren":[],"starts_tag":null,"zeitfenster":null},"stellweg":"hei'
    'zkurve","vorlage":"heizkurve","woraus":{"budget":null,"gern":{"absicht":true,"ueberschuss":null,"wenn":[]},"noetig":{"immer":false,"ohne_pla'
    'n":false}},"ziel":{"art":"sollwert","basis_auto":{"entity":"input_boolean.test_h_basis_auto","op":"==","text":"Heizkurve automatisch aus","u'
    'nlesbar":"falsch","wert":"on"}}},"luefter":{"fassung":"GERAET_V1","ha_regel":["automation.test_l_regel"],"ha_regel_ids":["test_l_regel_id"],'
    '"id":"luefter","leistung":{"art":"fest","messung":"sensor.test_l_leistung","w":50},"name":"Test-Luefter","rang":40,"schalten":{"art":"schalt'
    'er","kontakte":[{"entity":"switch.test_l_kontakt","id":"luefter","ziel":null}],"normal":"aus","profil":null},"schutz":{"ablauf_s":600,"freig'
    'abe":{"entity":"input_boolean.test_l_automatik","op":"==","text":"Automatik aus","unlesbar":"falsch","wert":"on"},"fremd_aus":[],"frische_mi'
    'n":null,"hand_min":60,"min_lauf_min":0,"pause_min":0,"sperren":[{"entity":"sensor.test_puffer_mitte","op":"<","text":"Puffer zu kalt","unles'
    'bar":"wahr","wert":{"entity":"input_number.test_l_puffer_min","vorgabe":null}},{"attribut":"sperre","entity":"sensor.test_l_tor","frisch_min'
    '":15,"op":"!=","text":"Tor vermutet","unlesbar":"wahr","wert":"false"}],"starts_tag":null,"zeitfenster":null},"stellweg":"ding_luefter","vor'
    'lage":"luefter_abwaerme","woraus":{"budget":null,"gern":{"absicht":true,"export_min_kwh":5.0,"ueberschuss":null,"wenn":[{"entity":"sensor.te'
    'st_l_kreispumpe","op":"in","seit_min":5,"text":"Kreis heizt","unlesbar":"falsch","wert":["Ein","ein","EIN","On","on","An","an","1","true","T'
    'rue","Laeuft","laeuft"]}]},"noetig":{"immer":true,"ohne_plan":true}},"zeuge":{"art":"luefter_automat","entities":{"automatik":"input_boolean'
    '.test_l_automatik","kreisfolge":"sensor.test_l_kreisfolge","politik":"sensor.test_l_politik","tor":"sensor.test_l_tor","ueberschuss":"sensor'
    '.test_l_ueberschuss"},"frisch_min":15},"ziel":{"art":"waerme_verschieben","gefaelle_min_k":{"entity":"input_number.test_l_gefaelle_min","vor'
    'gabe":null},"hoechstens":{"gern":{"entity":"input_number.test_l_kreis_max","vorgabe":null},"gern_gueltig":[10,20],"noetig":{"entity":"input_'
    'number.test_l_ziel_max","vorgabe":null}},"quelle":{"bereich":[-30,80],"entities":["sensor.test_l_quelle1","sensor.test_l_quelle2"],"id":"que'
    'lle","wahl":"erster"},"ziel":{"bereich":[-30,80],"entities":["sensor.test_l_ziel1","sensor.test_l_ziel2"],"id":"ziel","namen":["Ziel 1","Zie'
    'l 2"],"wahl":"min"}}},"waermepumpe":{"fassung":"GERAET_V1","ha_regel":["automation.test_wp_regel","automation.test_wp_regel2"],"ha_regel_ids'
    '":["test_wp_regel_id","test_wp_regel2_id"],"id":"waermepumpe","leistung":{"art":"fest","laeuft":"binary_sensor.test_wp_laeuft","messung":"se'
    'nsor.test_wp_aufnahme","w":{"entity":"sensor.test_wp_leistung","vorgabe":1900}},"name":"Test-WP","rang":10,"schalten":{"art":"schalter","kon'
    'takte":[{"entity":"switch.test_wp_kontakt","id":"sg4","ziel":null}],"normal":"aus","profil":"stiebel_wpm_sg4"},"schutz":{"ablauf_s":1200,"fr'
    'eigabe":{"entity":"input_boolean.test_wp_aktiv","op":"==","text":"WP-Manager aus","unlesbar":"falsch","wert":"on"},"fremd_aus":[],"hand_min"'
    ':null,"min_lauf_min":{"entity":"input_number.test_wp_min_lauf","vorgabe":45},"pause_min":30,"sperren":[]},"stellweg":"sg_ready","vorlage":"w'
    'aermepumpe_speicher","woraus":{"budget":null,"gern":{"absicht":true,"ueberschuss":null,"wenn":[]},"noetig":{"immer":false,"ohne_plan":false}'
    '},"ziel":{"_bau":"1b","art":"speicher"}}}')


def _testgeraete():
    return json.loads(''.join(_TESTGERAETE_TEXT))


def _geraet(D, n):
    return copy.deepcopy(D[n])


def selbsttest():
    ok, fehl = [0], []

    def chk(text, bed):
        if bed:
            ok[0] += 1
        else:
            fehl.append(text)
            print('FEHL ' + text)
    D = _testgeraete()
    tmp = tempfile.mkdtemp(prefix='treiber_geraet_st_')
    env_alt = os.environ.get(rahmen.MOTOR_ORDNER_ENV)
    mo = os.path.join(tmp, 'motor')
    os.environ[rahmen.MOTOR_ORDNER_ENV] = mo
    anl_alt = os.environ.get('ANLAGE_DIR')
    os.environ['ANLAGE_DIR'] = os.path.join(tmp, 'anlage_leer')
    try:
        _selbsttest_regel(chk, D)
        _selbsttest_lauf(chk, D, tmp, mo)
        _selbsttest_werkzeuge(chk, D, tmp)
        _selbsttest_wp(chk, D, tmp, mo)   # TREIBER_GERAET_V3
        _selbsttest_v5(chk, D, tmp, mo)   # TREIBER_GERAET_V5: EINMAL_V1, NORMAL_AN_V1, QUELLEN_V1
        _selbsttest_haushalt_start(chk)   # FERNSTART_V1 + START_ERKENNEN_V1 (HAUSHALT_START_V1)
        _selbsttest_frist(chk)   # FRIST_V1
        _selbsttest_sofort(chk, tmp)
        _selbsttest_betriebsart(chk, tmp, mo)   # BETRIEBSART_V1
        _selbsttest_stromheizung(chk, tmp, mo)
        _selbsttest_ueberschuss(chk, tmp)
        _selbsttest_leistung(chk, tmp, mo)   # LEISTUNG_V1
        _selbsttest_angesagt(chk, D, tmp, mo)   # GERAET_ANGESAGT_V1
        from basis import anschluss as anschluss_
        anschluss_.mit_last(_selbsttest_last, chk, tmp, mo)   # ANSCHLUSS_LAST_V1
    except Exception:
        import traceback
        chk('Ausnahme im Selbsttest: %s' % traceback.format_exc()[-900:].replace('\n', ' | '), False)
    finally:
        for k, v in ((rahmen.MOTOR_ORDNER_ENV, env_alt), ('ANLAGE_DIR', anl_alt)):
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(tmp, ignore_errors=True)
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 1 if fehl else 0


T0 = dt.datetime(2026, 12, 12, 12, 0, tzinfo=dt.timezone(dt.timedelta(hours=1)))


def _w(state, alt_s=0.0, lc_alt_s=None, t=None, **attr):
    t = (t or T0).timestamp()
    f = lambda x: dt.datetime.fromtimestamp(x, dt.timezone.utc).isoformat()   # noqa: E731
    return {'state': str(state), 'attributes': attr, 'last_updated': f(t - alt_s), 'last_changed': f(t - (alt_s if lc_alt_s is None else lc_alt_s))}


def _zeile(wort, zusatz=None, szus=None, t=None):
    t = t or T0
    return {'ab': rahmen.iso(t - dt.timedelta(minutes=5)), 'bis': rahmen.iso(t + dt.timedelta(minutes=10)), 'wort': wort,
            'zusatz': zusatz or {}, 'grund': 'Test', 'stellweg_zusatz': szus or {}}


def luefter_welt(**k):
    W = {'input_boolean.test_l_automatik': _w('on'), 'sensor.test_l_quelle1': _w(k.get('h1', 30.0)),
         'sensor.test_l_quelle2': _w(k.get('h2', 29.0)), 'sensor.test_l_ziel1': _w(k.get('r3', 10.0)),
         'sensor.test_l_ziel2': _w(k.get('r5', 11.0)), 'input_number.test_l_ziel_max': _w(k.get('zmax', 12.0)),
         'input_number.test_l_gefaelle_min': _w(k.get('gmin', 4.0)), 'input_number.test_l_puffer_min': _w(k.get('pmin', 45.0)),
         'input_number.test_l_kreis_max': _w(k.get('kmax', 16.0)), 'sensor.test_puffer_mitte': _w(k.get('pm', 60.0)),
         'sensor.test_l_tor': _w(460, alt_s=k.get('tor_alt', 60.0), sperre=k.get('sperre', 'false')),
         'sensor.test_l_kreispumpe': _w(k.get('pumpe', 'Aus'), lc_alt_s=k.get('pumpe_seit', 3600.0)),
         'switch.test_l_kontakt': _w(k.get('an', 'off'))}
    for e in k.get('weg', []):
        W.pop(e, None)
    for e, v in (k.get('setze') or {}).items():
        W[e] = v
    return W


def bad_welt(**k):
    W = {'input_boolean.test_b_aktiv': _w(k.get('aktiv', 'on')),
         'sensor.test_b_t_oben': _w(k.get('to', 21.0), **({'quelle_stand': rahmen.iso(T0 - dt.timedelta(hours=k.get('qs_h', 0.5)))} if k.get('qs', True) else {})),
         'sensor.test_b_t_unten': _w(k.get('tu', 21.0), **({'quelle_stand': rahmen.iso(T0 - dt.timedelta(hours=k.get('qs_h', 0.5)))} if k.get('qs', True) else {})),
         'sensor.test_b_ersatz1': _w(k.get('tw', 21.5)), 'sensor.test_b_ersatz2': _w(k.get('tc', 21.7)),
         'input_number.test_b_soll': _w(23), 'input_number.test_b_soll_ersatz': _w(22), 'input_number.test_b_plus': _w(3),
         'sensor.test_b_tag': _w(k.get('tag', 0.5)), 'input_number.test_b_max': _w(3), 'input_number.test_b_max_vorladen': _w(8),
         'sensor.test_netz_w': _w(k.get('netz', -1500.0)), 'sensor.test_b_leistung': _w(k.get('bad_w', 0.0)),
         'switch.test_b_oben': _w(k.get('oben', 'off')), 'switch.test_b_unten': _w(k.get('unten', 'off')),
         'binary_sensor.test_wp_laeuft': _w(k.get('vd', 'off')), 'sensor.test_wp_leistung': _w(k.get('wp_w', 1900))}
    for e in k.get('weg', []):
        W.pop(e, None)
    return W


def hk_welt(ist=60.0, eta=None, auto='on'):
    return {'input_number.test_h_wunsch': _w(ist, min=-100, max=100, step=10),
            'number.test_h_bestaetigt': _w(ist if eta is None else eta),
            'input_boolean.test_h_basis_auto': _w(auto)}


def _selbsttest_regel(chk, D):
    L, B, H, WP = _geraet(D, 'luefter'), _geraet(D, 'bad_hk'), _geraet(D, 'haus'), _geraet(D, 'waermepumpe')

    def le(W, az=None, z=None, um=None, t=None):
        return entscheide(L, W, az, z or {}, t or T0, um)

    def an(E, k='luefter'):
        return E['soll'].get(k) == 'on'
    # --- L Luefter ---
    chk('L1 Automatik aus -> aus', not an(le(luefter_welt(setze={'input_boolean.test_l_automatik': _w('off')}))))
    chk('L1 Automatik unlesbar -> aus (unlesbar falsch)', not an(le(luefter_welt(weg=['input_boolean.test_l_automatik']))))
    chk('L4 noetig: Ziel 10 < 12, Gefaelle 20 >= 4, ohne Absicht (ohne_plan) -> an', an(le(luefter_welt())))
    chk('L4 Grenze: Ziel 12,0 = Obergrenze -> aus', not an(le(luefter_welt(r3=12.0, r5=13.0))))
    chk('L4 Grenze: Ziel 11,9 -> an', an(le(luefter_welt(r3=11.9, r5=13.0))))
    chk('L17 STUFE_EINZELN: kreis_max unlesbar -> Grund 1 (noetig) laeuft weiter', an(le(luefter_welt(setze={'input_number.test_l_kreis_max': _w('unavailable')}))))
    chk('L17 STUFE_EINZELN: ziel_max unlesbar, Kreis heizt seit 10 min, Ziel 13 < 16 -> gern laeuft', an(le(luefter_welt(r3=13.0, r5=14.0, pumpe='Ein', pumpe_seit=600.0,
        setze={'input_number.test_l_ziel_max': _w('unavailable')}))))
    chk('L2 Quelle: erster gueltig (h1 80 ausserhalb -> Zwilling 29)', le(luefter_welt(h1=80.0))['teile']['quelle'] == 29.0)
    chk('L2 beide Quell-Fuehler unlesbar -> aus mit Grund', 'quelle unlesbar' in le(luefter_welt(weg=['sensor.test_l_quelle1', 'sensor.test_l_quelle2']))['grund'])
    chk('L3 Ziel = min der gueltigen (r3 -30 ungueltig -> r5)', le(luefter_welt(r3=-30.0, r5=11.0))['teile']['ziel'] == 11.0)
    chk('L3 kein Zielraum lesbar -> aus', not an(le(luefter_welt(weg=['sensor.test_l_ziel1', 'sensor.test_l_ziel2']))))
    chk('L5 Gefaelle 3,9 < 4 -> aus', not an(le(luefter_welt(h1=13.9, r3=10.0, r5=11.0))))
    chk('L5 Gefaelle genau 4 -> an', an(le(luefter_welt(h1=14.0, r3=10.0, r5=11.0))))
    chk('L6 Puffer 44 < 45 -> aus', not an(le(luefter_welt(pm=44.0))))
    chk('L6 Puffer genau 45 -> an', an(le(luefter_welt(pm=45.0))))
    chk('L6 Puffer unlesbar -> aus (Sperre unlesbar wahr)', not an(le(luefter_welt(weg=['sensor.test_puffer_mitte']))))
    E = le(luefter_welt(weg=['input_number.test_l_puffer_min']))
    chk('L6 Schwelle Puffer unlesbar (vorgabe null) -> FEHLER, aus', E['fehler'] and not an(E))
    E = le(luefter_welt(weg=['input_number.test_l_gefaelle_min']))
    chk('L5 Schwelle Gefaelle unlesbar -> FEHLER', E['fehler'] and 'test_l_gefaelle_min' in E['grund'])
    # Grund 2
    w2 = dict(r3=14.0, r5=15.0, pumpe='Ein', pumpe_seit=600.0)
    chk('L7 Grund 2: Kreis Ein seit 10 min, Ziel 14 < 16 -> an (ohne Absicht, wie frei)', an(le(luefter_welt(**w2))))
    chk('L7/L14 Kreis Ein erst 4 min -> aus', not an(le(luefter_welt(**dict(w2, pumpe_seit=240.0)))))
    chk('L7 seit genau 5 min -> an', an(le(luefter_welt(**dict(w2, pumpe_seit=300.0)))))
    chk('L7 Positivliste: "Aus" heizt nicht -> aus', not an(le(luefter_welt(**dict(w2, pumpe='Aus')))))
    chk('L7 Positivliste: "laeuft" -> an', an(le(luefter_welt(**dict(w2, pumpe='laeuft')))))
    chk('L7 Positivliste: "TRUE" (nicht in der Liste) -> aus', not an(le(luefter_welt(**dict(w2, pumpe='TRUE')))))
    chk('L7 Deckel 16: Ziel 16 -> aus', not an(le(luefter_welt(**dict(w2, r3=16.0, r5=17.0)))))
    chk('L7 Deckel 9,5 ausserhalb 10..20 -> Grund 2 aus', not an(le(luefter_welt(**dict(w2, kmax=9.5)))))
    chk('L7 Deckel 20 (Rand gueltig) -> an', an(le(luefter_welt(**dict(w2, kmax=20.0, r3=18.0, r5=19.0)))))
    chk('L7 Deckel 20,5 -> aus', not an(le(luefter_welt(**dict(w2, kmax=20.5, r3=18.0, r5=19.0)))))
    # Grund 3 (Absicht gern)
    w3 = dict(r3=14.0, r5=15.0)
    chk('L8 Grund 3: Absicht gern, Ziel 14 < 16 -> an', an(le(luefter_welt(**w3), _zeile('gern'))))
    chk('L8 Absicht frei -> Grund 3 aus', not an(le(luefter_welt(**w3), _zeile('frei'))))
    chk('L8 ohne Absicht -> Grund 3 aus', not an(le(luefter_welt(**w3), None)))
    Lo = copy.deepcopy(L)
    Lo['woraus']['noetig']['ohne_plan'] = False
    chk('ohne_plan false: ohne Absicht Normalzustand, auch wenn gern.wenn (Kreis heizt) gilt', not an(entscheide(Lo, luefter_welt(**w2), None, {}, T0))
        and an(entscheide(Lo, luefter_welt(**w2), _zeile('frei'), {}, T0)))
    chk('L8 Absicht aus -> aus (auch noetig)', not an(le(luefter_welt(), _zeile('aus'))))
    # Tor
    chk('L9 Tor sperre "true" -> aus', not an(le(luefter_welt(sperre='true'))))
    chk('L9 Tor sperre False (bool) -> frei', an(le(luefter_welt(sperre=False))))
    chk('L9 Tor sperre "False" (Text) -> frei', an(le(luefter_welt(sperre='False'))))
    chk('L9 Tor ohne Attribut sperre -> aus', not an(le(luefter_welt(sperre=None))))
    chk('L9 Tor-Sensor 16 min alt -> aus (frisch 15)', not an(le(luefter_welt(tor_alt=960.0))))
    chk('L9 Tor-Sensor 14 min alt -> an', an(le(luefter_welt(tor_alt=840.0))))
    chk('L11 Ergebnis traegt Stufe 1 und den Kontakt luefter', le(luefter_welt())['stufe'] == 1 and set(le(luefter_welt())['soll']) == {'luefter'})
    # Zeuge Luefter
    Z = luefter_welt()
    Z.update({'sensor.test_l_politik': _w(5, urteil='an | x'), 'sensor.test_l_kreisfolge': _w(16, urteil='aus | y'),
              'sensor.test_l_ueberschuss': _w(0, urteil='aus | z')})
    E = le(Z)
    zg = zeuge(L, Z, E, {}, T0.timestamp())
    chk('Zeuge Luefter: Politik an -> alt an, gleich', zg['alt'] == {'luefter': 'on'} and zg['gleich'] is True)
    Z['sensor.test_l_politik'] = _w(5, alt_s=1000.0, urteil='an | x')
    zs = {}
    zg = zeuge(L, Z, E, zs, T0.timestamp())
    chk('Zeuge Luefter: Politik eingefroren -> alt aus, abweichend_seit gesetzt, Entscheidung unveraendert', zg['alt'] == {'luefter': 'off'}
        and zg['gleich'] is False and zg['abweichend_seit'] and an(E))
    chk('Zeuge Heizkurve: kein HA-Urteil -> alt None mit Grund', zeuge(H, {}, None, {}, T0.timestamp())['alt'] is None)
    # --- B Bad ---
    um_will = {'geraete': [B, WP], 'absicht': {'sg_ready': {'jetzt': 'frei', 'naechste': 'gesperrt'}}}
    um_nicht = {'geraete': [B, WP], 'absicht': {'sg_ready': {'jetzt': 'gesperrt', 'naechste': 'gesperrt'}}}

    def be(W, az, z=None, um=None, t=None):
        return entscheide(B, W, az, z or {}, t or T0, um if um is not None else um_nicht)

    def zst(f, n=5):
        return {'g_minuten': [[T0.timestamp() - 60 * i, f] for i in range(n, 0, -1)]}

    def ab(E):
        return (E['soll'].get('oben'), E['soll'].get('unten'))
    chk('B1 Manager aus -> beide aus', ab(be(bad_welt(aktiv='off'), _zeile('gern'), zst(3000))) == ('off', 'off'))
    chk('B2 Absicht aus (Signal 0) -> aus', ab(be(bad_welt(), _zeile('aus'), zst(3000))) == ('off', 'off'))
    chk('B2 ohne Absicht -> Normalzustand (Abweichung, fail-safe)', ab(be(bad_welt(), None, zst(3000))) == ('off', 'off'))
    chk('B8 f 1500 bei 0 an -> 2 Stufen (ab 950)', ab(be(bad_welt(netz=-1500.0), _zeile('gern'), zst(1500))) == ('on', 'on'))
    chk('B8 f 949 bei 0 an -> 1 Stufe', ab(be(bad_welt(netz=-949.0), _zeile('gern'), zst(949))) == ('on', 'off'))
    chk('B8 f 499 bei 0 an -> 0', ab(be(bad_welt(netz=-499.0), _zeile('gern'), zst(499))) == ('off', 'off'))
    chk('B8 f 500 bei 0 an -> 1', ab(be(bad_welt(netz=-500.0), _zeile('gern'), zst(500))) == ('on', 'off'))
    chk('B8 f 400 bei 1 an -> 1 (ab 350)', ab(be(bad_welt(netz=-400.0, oben='on'), _zeile('gern'), zst(400))) == ('on', 'off'))
    chk('B8 f 349 bei 1 an -> 0', ab(be(bad_welt(netz=-349.0, oben='on'), _zeile('gern'), zst(349))) == ('off', 'off'))
    chk('B8 f 900 bei 1 an -> 1 (2 erst ab 950)', ab(be(bad_welt(netz=-900.0, oben='on'), _zeile('gern'), zst(900))) == ('on', 'off'))
    chk('B8 f 800 bei 2 an -> 2', ab(be(bad_welt(netz=-800.0, oben='on', unten='on'), _zeile('gern'), zst(800))) == ('on', 'on'))
    chk('B8 f 799 bei 2 an -> 1', ab(be(bad_welt(netz=-799.0, oben='on', unten='on'), _zeile('gern'), zst(799))) == ('on', 'off'))
    chk('B9 Vorrang: oben warm, f 600 -> unten bekommt die Stufe', ab(be(bad_welt(netz=-600.0, to=24.0), _zeile('gern'), zst(600))) == ('off', 'on'))
    chk('B9 nur oben frei, f 2000 -> nur oben', ab(be(bad_welt(netz=-2000.0, tu=24.0), _zeile('gern'), zst(2000))) == ('on', 'off'))
    chk('B4 Hysterese: steht, t 22,6 >= 23-0,5 -> nicht an', ab(be(bad_welt(to=22.6, tu=24.0), _zeile('gern'), zst(2000)))[0] == 'off')
    chk('B4 Hysterese: laeuft, t 23,4 < 23+0,5 -> bleibt an', ab(be(bad_welt(to=23.4, tu=24.0, oben='on'), _zeile('gern'), zst(2000)))[0] == 'on')
    chk('B4 Hysterese: laeuft, t 23,5 -> aus', ab(be(bad_welt(to=23.5, tu=24.0, oben='on'), _zeile('gern'), zst(2000)))[0] == 'off')
    chk('B4 Vorladen: plus 3 K -> t 25 < 26-0,5 an', ab(be(bad_welt(to=25.0, tu=30.0), _zeile('vorladen'), zst(2000)))[0] == 'on')
    chk('B4 gern ohne Vorladen: t 25 -> aus', ab(be(bad_welt(to=25.0, tu=30.0), _zeile('gern'), zst(2000)))[0] == 'off')
    chk('B3 Bad-Fuehler 2,5 h alt -> Ersatzfuehler mit Ersatz-Soll 22 (t 21,6 >= 21,5 -> aus)',
        ab(be(bad_welt(qs_h=2.5, tw=21.6, tu=30.0), _zeile('gern'), zst(2000)))[0] == 'off')
    chk('B3 ohne quelle_stand -> Ersatzfuehler (21,4 < 21,5 -> an)', ab(be(bad_welt(qs=False, tw=21.4, tu=30.0), _zeile('gern'), zst(2000)))[0] == 'on')
    chk('B3 alle Fuehler unlesbar -> aus', ab(be(bad_welt(weg=['sensor.test_b_t_oben', 'sensor.test_b_t_unten', 'sensor.test_b_ersatz1',
                                                              'sensor.test_b_ersatz2']), _zeile('gern'), zst(2000))) == ('off', 'off'))
    r_ = be(bad_welt(weg=['sensor.test_b_t_oben', 'sensor.test_b_t_unten', 'sensor.test_b_ersatz1', 'sensor.test_b_ersatz2']), _zeile('gern'), zst(2000))['grund']
    chk('B3 FUEHLER_LEBT_V1: ... und der Grund sagt es (%s)' % r_, r_ == 'Raumfuehler liefert keine Temperatur -- heizt nicht')
    f_ = lambda h, r=None: {'s.t': dict({'state': '20.0', 'attributes': {}, 'last_updated': rahmen.iso(T0 - dt.timedelta(hours=h))}, **({} if r is None else {'last_reported': rahmen.iso(T0 - dt.timedelta(hours=r))}))}
    r_ = [gruppe({'id': 'r', 'entities': [{'entity': 's.t', 'max_alter_h': 3}]}, w_, T0.timestamp())['wert'] for w_ in (f_(2), f_(5), f_(5, 1), f_(5, 4))]
    chk('B3 FUEHLER_LEBT_V1: derselbe Wert, eben wieder gemeldet, gilt; 4 h ohne Meldung nicht (%s)' % r_, r_ == [20.0, None, 20.0, None])
    w_ = bad_welt(to=21.0, tu=30.0, weg=['sensor.test_b_t_oben'], tw=20.0); w_['sensor.test_b_ersatz1'] = dict(w_['sensor.test_b_ersatz1'], last_updated=rahmen.iso(T0 - dt.timedelta(hours=9)))
    chk('B3 FUEHLER_LEBT_V1: der Heizkoerper mit Ersatzfuehler ohne max_alter_h bleibt, wie er war', ab(be(w_, _zeile('gern'), zst(2000)))[0] == 'on')
    chk('B5 Budget 3,0 >= 3 -> aus', ab(be(bad_welt(tag=3.0), _zeile('gern'), zst(2000))) == ('off', 'off'))
    chk('B5 Budget 3,0 bei Vorladen (8) -> an', ab(be(bad_welt(tag=3.0, to=21.0), _zeile('vorladen'), zst(2000)))[0] == 'on')
    chk('B5 Budget unlesbar -> vorgabe 0 -> an', ab(be(bad_welt(weg=['sensor.test_b_tag']), _zeile('gern'), zst(2000)))[0] == 'on')
    E = be(bad_welt(netz=-2500.0), _zeile('gern'), {}, um_will)
    chk('B6 Reserve: Plan will die WP, Verdichter aus -> 2500-1900 = 600', E['teile']['ueberschuss_jetzt'] == 600.0 and E['teile']['reserve']['w'] == 1900)
    E = be(bad_welt(netz=-2500.0, vd='on'), _zeile('gern'), {}, um_will)
    chk('B6 Reserve 0 bei laufendem Verdichter', E['teile']['ueberschuss_jetzt'] == 2500.0)
    E = be(bad_welt(netz=-2500.0), _zeile('gern'), {}, {'geraete': [B, WP], 'absicht': {'sg_ready': {'jetzt': 'gesperrt', 'naechste': 'frei'}}})
    chk('B6 Reserve auch fuer das naechste Viertel', E['teile']['ueberschuss_jetzt'] == 600.0)
    E = be(bad_welt(netz=-2500.0, bad_w=1000.0, wp_w=1624), _zeile('gern'), {}, um_will)
    chk('B6 eigene Messung zaehlt mit, WP-Leistung aus dem Modell (1624)', E['teile']['ueberschuss_jetzt'] == 1876.0)
    E = be(bad_welt(netz=-1000.0), _zeile('gern'), {}, um_will)
    chk('B6 frei nie negativ (max 0)', E['teile']['ueberschuss_jetzt'] == 0.0)
    E = be(bad_welt(netz=-1000.0, weg=['sensor.test_wp_leistung']), _zeile('gern'), {}, um_will)
    chk('B6 WP-Leistung unlesbar -> Vorgabe 1900', E['teile']['reserve']['w'] == 1900)
    # B7 Glaettung
    z = {}
    for i, nw in enumerate((-2000.0, -2000.0, -2000.0, -2000.0, 0.0)):
        E = be(bad_welt(netz=nw), _zeile('gern', t=T0 + dt.timedelta(minutes=i)), z, t=T0 + dt.timedelta(minutes=i))
        z = E['zustand']
    chk('B7 Mittel ueber 5 Minutenwerte: 4x2000 + 0 -> 1600, 2 Stufen', E['teile']['ueberschuss_f'] == 1600.0 and E['stufe'] == 2 and E['teile']['ueberschuss_n'] == 5)
    E2 = be(bad_welt(netz=0.0), _zeile('gern', t=T0 + dt.timedelta(minutes=4, seconds=10)), z, t=T0 + dt.timedelta(minutes=4, seconds=10))
    chk('B7 zweiter Aufruf in derselben Minute ersetzt den Wert (5 Werte)', E2['teile']['ueberschuss_n'] == 5)
    E3 = be(bad_welt(netz=0.0), _zeile('gern', t=T0 + dt.timedelta(minutes=10)), z, t=T0 + dt.timedelta(minutes=10))
    chk('B7 alte Werte fallen aus dem Fenster', E3['teile']['ueberschuss_n'] == 1 and E3['stufe'] == 0)
    E4 = be(bad_welt(weg=['sensor.test_netz_w']), _zeile('gern'), {})
    chk('B7 Netz unlesbar ohne Werte -> 0 Stufen', E4['stufe'] == 0)
    chk('B10 Absicht gern ohne Ueberschuss -> aus (nur Ueberschuss)', ab(be(bad_welt(netz=100.0), _zeile('gern'), {})) == ('off', 'off'))
    chk('B10 Absicht frei mit Ueberschuss -> aus', ab(be(bad_welt(), _zeile('frei'), zst(3000))) == ('off', 'off'))
    chk('reserve ohne Umfeld -> 0 (genannt)', entscheide(B, bad_welt(netz=-2000.0), _zeile('gern'), {}, T0)['teile']['reserve'] == 'ohne Umfeld: Reserve 0')
    # Zeuge Bad
    ZB = bad_welt()
    ZB.update({'binary_sensor.test_b_frei_oben': _w('on'), 'binary_sensor.test_b_frei_unten': _w('on'), 'sensor.test_b_mittel': _w(600)})
    chk('Zeuge Bad: f 600, beide frei, 0 an -> oben an, unten aus', zeuge_fuer(B)[1](B, ZB, 0) == {'oben': 'on', 'unten': 'off'})
    ZB['binary_sensor.test_b_frei_oben'] = _w('off')
    chk('Zeuge Bad: oben nicht frei -> unten bekommt die Stufe', zeuge_fuer(B)[1](B, ZB, 0) == {'oben': 'off', 'unten': 'on'})
    ZB['input_boolean.test_b_aktiv'] = _w('off')
    chk('Zeuge Bad: Manager aus -> beide aus', zeuge_fuer(B)[1](B, ZB, 0) == {'oben': 'off', 'unten': 'off'})
    # --- H Heizkurve ---
    def he(W, az, z=None, t=None):
        return entscheide(H, W, az, z or {}, t or T0)
    ub = rahmen.iso(T0 + dt.timedelta(days=3))
    fen = {'wert': -100, 'ab': rahmen.iso(T0 - dt.timedelta(hours=1)), 'bis': rahmen.iso(T0 + dt.timedelta(days=2))}
    sz = {'urlaub_bis': ub, 'vorheizen_ab': fen['bis']}
    E = he(hk_welt(60.0), _zeile('absenken', {'absenken': fen}, sz))
    chk('H3 im Fenster: Soll -100, Stufe 1', E['soll'] == {'wert': -100.0} and E['stufe'] == 1)
    E = he(hk_welt(-100.0), _zeile('absenken', {'absenken': fen}, sz), {'g_zahl': {'basis': 60.0, 'geschrieben': -100.0}})
    chk('H3 abgesenkt, Basis 60 gemerkt -> bleibt -100', E['soll'] == {'wert': -100.0})
    E = he(hk_welt(-100.0), _zeile('normal', {}, dict(sz, vorheizen_ab=rahmen.iso(T0 - dt.timedelta(minutes=1)))), {'g_zahl': {'basis': 60.0, 'geschrieben': -100.0}})
    chk('H5 Fenster vorbei -> zurueck auf die Basis 60, Merker Vorheizen gesetzt', E['soll'] == {'wert': 60.0} and E['zustand']['g_zahl'].get('vorheizen') == ub)
    z2 = E['zustand']
    fen2 = dict(fen, bis=rahmen.iso(T0 + dt.timedelta(days=2, hours=5)))
    E = he(hk_welt(-100.0), _zeile('absenken', {'absenken': fen2}, dict(sz, vorheizen_ab=fen2['bis'])), z2)
    chk('H2 Merker: einmal begonnen haelt das Vorheizen (neues Fenster derselben Ankunft -> kein Absenken)', E['soll'] == {'wert': 60.0} and not E['teile']['fenster'])
    E = he(hk_welt(-100.0), _zeile('absenken', {'absenken': fen2}, dict(sz, urlaub_bis=rahmen.iso(T0 + dt.timedelta(days=9)), vorheizen_ab=fen2['bis'])), z2)
    chk('H2 Merker gilt nur fuer dieselbe Ankunft (andere Ankunft -> wieder absenken, Merker geloescht)', E['soll'] == {'wert': -100.0}
        and 'vorheizen' not in E['zustand']['g_zahl'])
    E = he(hk_welt(60.0), _zeile('anheben', {'stufe': 40}))
    chk('H6 Estrich an +40 -> 100 (min 100)', E['soll'] == {'wert': 100.0})
    E = he(hk_welt(30.0), _zeile('anheben', {'stufe': 40}))
    chk('H6 Estrich 30 + 40 -> 70', E['soll'] == {'wert': 70.0})
    E = he(hk_welt(70.0, eta=70.0), _zeile('normal'), {'g_zahl': {'basis': 30.0, 'geschrieben': 70.0}})
    chk('H6 Fensterende -> zurueck auf die Basis 30', E['soll'] == {'wert': 30.0})
    E = he(hk_welt(30.0, eta=70.0), _zeile('anheben', {'stufe': 40}), {'g_zahl': {'basis': 30.0, 'geschrieben': 30.0, 'rueck': 30.0}})
    chk('H6 fertig erst mit Bestaetigung: ETA 70 -> hebt nicht neu an', E['soll'] == {'wert': 30.0} and 'Bestaetigung' in E['grund'])
    E = he(hk_welt(30.0, eta=30.0), _zeile('normal'), {'g_zahl': {'basis': 30.0, 'geschrieben': 30.0, 'rueck': 30.0}})
    chk('H6 ETA zeigt die Basis -> fertig, Basis vergessen', 'basis' not in E['zustand']['g_zahl'] and 'rueck' not in E['zustand']['g_zahl'])
    E = he(hk_welt(-100.0), _zeile('anheben', {'stufe': 40, 'absenken': fen}, sz), {'g_zahl': {'basis': 30.0, 'geschrieben': -100.0}})
    chk('H7 Estrich im Urlaub: Wunsch vor dem Urlaub 30 + 40 = 70', E['soll'] == {'wert': 70.0})
    E = he(hk_welt(50.0), _zeile('anheben', {'stufe': 40}), {'g_zahl': {'basis': 30.0, 'hand': 'x'}})
    chk('H8 Hand waehrend der Anhebung -> Pause, nichts stellen (Soll = Ist)', E['soll'] == {'wert': 50.0} and 'Pause' in E['grund'])
    E = he(hk_welt(50.0), _zeile('normal'), {'g_zahl': {'basis': 30.0, 'hand': 'x'}})
    chk('H4/H8 Fensterende mit Hand -> der Hand-Wert bleibt, Basis vergessen', E['soll'] == {'wert': 50.0} and 'basis' not in E['zustand']['g_zahl']
        and 'hand' not in E['zustand']['g_zahl'])
    szb = {'basis_soll': 50, 'basis_von': 60}
    E = he(hk_welt(60.0), _zeile('normal', {}, szb))
    chk('H9 Basis automatisch: Ist 60 = basis_von, ETA 60 -> 50, basis_neu', E['soll'] == {'wert': 50.0} and E['teile'].get('basis_neu'))
    chk('H9 Schalter aus -> nichts', he(hk_welt(60.0, auto='off'), _zeile('normal', {}, szb))['soll'] == {'wert': 60.0})
    chk('H9 ETA zeigt den Wunsch nicht -> nichts', he(hk_welt(60.0, eta=50.0), _zeile('normal', {}, szb))['soll'] == {'wert': 60.0})
    chk('H9 |bs - bv| 11 > 10 -> nichts', he(hk_welt(60.0), _zeile('normal', {}, {'basis_soll': 49, 'basis_von': 60}))['soll'] == {'wert': 60.0})
    chk('H9 basis_soll 61 ausserhalb -40..60 -> nichts', he(hk_welt(60.0), _zeile('normal', {}, {'basis_soll': 61, 'basis_von': 60}))['soll'] == {'wert': 60.0})
    chk('H9 Ist 60,6 neben basis_von +-0,5 -> nichts', he(hk_welt(60.6, eta=60.6), _zeile('normal', {}, szb))['soll'] == {'wert': 60.6})
    chk('H9 waehrend einer Anhebung (Basis gemerkt) -> nichts', he(hk_welt(60.0), _zeile('normal', {}, szb), {'g_zahl': {'basis': 20.0}})['soll'] == {'wert': 20.0})
    chk('H9 ohne frische Absicht -> nichts', he(hk_welt(60.0), None)['soll'] == {'wert': 60.0})
    chk('H ohne Absicht mit gemerkter Basis -> zurueck auf die Basis (fail-safe)', he(hk_welt(100.0), None, {'g_zahl': {'basis': 60.0}})['soll'] == {'wert': 60.0})
    E = he({}, _zeile('normal'))
    chk('H Zahl unlesbar -> FEHLER', E['fehler'] and E['soll'] == {'wert': None})
    # Bedingungen/Vergleich
    chk('Vergleich: Zahlen numerisch ("45.0" == 45)', vergleich('45.0', '==', 45) is True and vergleich('on', '==', 'on') is True)
    chk('Vergleich: Bool-Text klein ("True" == "true")', vergleich('True', '==', 'true') is True and vergleich('Ein', 'in', ['ein']) is False)
    chk('Fuehler: offener Bereich (-30 ausgeschlossen)', gruppe({'id': 'x', 'entities': ['a'], 'bereich': [-30, 80]}, {'a': _w(-30)}, T0.timestamp())['wert'] is None)
    chk('entscheide wirft nie (kaputter Block)', entscheide({'schalten': {'art': 'x'}}, {}, None, {}, T0)['fehler'] is True)
    chk('entscheide veraendert den zustand nicht', (lambda z_: (entscheide(B, bad_welt(), _zeile('gern'), z_, T0, um_will), z_ == {'g_minuten': []})[1])({'g_minuten': []}))


def _selbsttest_lauf(chk, D, tmp, mo):
    L, B, H = _geraet(D, 'luefter'), _geraet(D, 'bad_hk'), _geraet(D, 'haus')

    def motor(h, laeuft=True, alter_s=0.0):
        os.makedirs(os.path.join(mo, 'lauf'), exist_ok=True)
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': laeuft, 'status': 'OK', 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t - alter_s, dt.timezone.utc))})

    class Anl(object):
        def __init__(self, steller='ha_profil', ns=None):
            self.steller, self.ns = steller, ns

        def stellweg(self, n):
            norm = {'wort': 'normal', 'zusatz': {}, 'text': 'n'}
            if n.startswith('ding_'):
                norm = {'wort': 'aus', 'zusatz': {}, 'text': 'aus'}
            return {'name': n, 'platz': None, 'steller': self.steller, 'normal': norm, 'schutz': [{'name': 'herzschlag', 'text': 'x'}]}

        def nicht_scharf(self):
            return dict(self.ns or {})

    def scharf_an():
        rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': dict(
            (n, {'scharf': True, 'seit': rahmen.iso(T0), 'von': 'T'}) for n in ('ding_luefter', 'ding_bad_hk', 'heizkurve'))})

    def welt(g, W, marker=True):
        scharf_an()
        h = HaAttrappe(T0.timestamp())
        for e, z in W.items():
            h.z[e] = {'state': z['state'], 'attributes': z['attributes'], 'lc': _t(z['last_changed']), 'lu': _t(z['last_updated'])}
        for a in g.get('ha_regel') or []:
            h.setze(a, 'off', id=(g.get('ha_regel_ids') or ['x'])[0])
        o = tempfile.mkdtemp(dir=tmp)
        n = g['stellweg']
        os.makedirs(os.path.join(o, n))
        if marker:
            open(os.path.join(o, n, rahmen.MARKER), 'w').close()
        motor(h)
        return h, o

    def absicht(h, o, sws):
        tt = dt.datetime.fromtimestamp(h.t, dt.timezone.utc)
        S = {}
        for n, (wort, zus, szus) in sws.items():
            S[n] = {'platz': None, 'status': 'OK', 'zeilen': [{'ab': rahmen.iso(tt - dt.timedelta(minutes=1)), 'bis': rahmen.iso(tt + dt.timedelta(minutes=14)),
                                                                'wort': wort, 'zusatz': zus or {}, 'grund': 'Test'},
                                                               {'ab': rahmen.iso(tt + dt.timedelta(minutes=14)), 'bis': rahmen.iso(tt + dt.timedelta(minutes=29)),
                                                                'wort': wort, 'zusatz': zus or {}, 'grund': 'Test'}]}
            if szus:
                S[n]['zusatz'] = szus
        p = os.path.join(o, 'absicht.json')
        rahmen.atomar(p, {'fassung': rahmen.ABSICHT_FASSUNG, 'stand': rahmen.iso(tt), 'status': 'OK', 'plan_status': 'OK', 'stellwege': S})
        return p

    def lauf(g, h, o, ap, anl=None, scharf=True, geraete=None, teil=None, rueckzug=False):
        tl = teil or GeraetTeil(h, g, g['stellweg'], uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr)
        return geraet_lauf(g, h, scharf, o, ap, dt.datetime.fromtimestamp(h.t, dt.timezone.utc), anl or Anl(), geraete, tl, rueckzug), tl

    def kan(o, n):
        return rahmen.json_lesen(os.path.join(o, n, 'kanal.json'))[0] or {}
    S = 'switch.test_l_kontakt'
    # Luefter: noetig ohne Absicht -> an; Kanal-Felder
    h, o = welt(L, luefter_welt())
    ap = os.path.join(o, 'keine.json')
    e, tl = lauf(L, h, o, ap)
    k = kan(o, 'ding_luefter')
    chk('Lauf L: noetig ohne Absicht -> turn_on, OK (%s)' % e['status'][:80], [x[2] for x in h.log] == ['turn_on'] and e['status'].startswith('OK'))
    chk('Lauf L: Kanal mit grund, stufe, soll, ist, ablauf, stellt_hier, zeuge', k.get('stufe') == 1 and k.get('soll') == {'luefter': 'on'}
        and k.get('ist') == {'luefter': 'on'} and k.get('ablauf') and k.get('stellt_hier') == {S: 'on'} and isinstance(k.get('zeuge'), dict) and k.get('grund'))
    h.schlaf(60)
    e, tl = lauf(L, h, o, ap, teil=tl)
    chk('Lauf L: naechster Lauf steht, nichts gesendet', len(h.log) == 1 and e['status'].startswith('OK: steht'))
    # RANG_AUSKUNFT_V1 (Befund Paket 6 live 13.12.): der Planer schreibt geraet.rang als Stellweg-Zusatz -- Auskunft, die Absicht gilt
    for g_, n_, wort_, zus_, szus_ in ((L, 'ding_luefter', 'gern', {}, {'rang': 40}), (B, 'ding_bad_hk', 'vorladen', {}, {'rang': 30}),
                                       (H, 'heizkurve', 'normal', {'absenken': None}, {'rang': 20})):
        hr_, or_ = welt(g_, luefter_welt() if g_ is L else (bad_welt() if g_ is B else hk_welt()))
        er_, _t_ = lauf(g_, hr_, or_, absicht(hr_, or_, {n_: (wort_, zus_, szus_)}))
        chk('RANG_AUSKUNFT_V1: %s Wort %s mit Stellweg-Zusatz rang -> nicht abgelehnt (%s)' % (n_, wort_, er_['status'][:70]),
            not er_['status'].startswith('ABGELEHNT') and 'kann der Treiber' not in json.dumps(er_))
    hr_, or_ = welt(L, luefter_welt())
    er_, _t_ = lauf(L, hr_, or_, absicht(hr_, or_, {'ding_luefter': ('gern', {'rang': 40}, None)}))
    chk('RANG_AUSKUNFT_V1: rang als Zusatz der ZEILE bleibt abgelehnt (%s)' % er_['status'][:70], er_['status'].startswith('ABGELEHNT') and 'rang' in er_['status'])
    # fremdes Aus (Auto-Off im Shelly, L12): keine Hand -> die Regel schaltet wieder an
    h.setze(S, 'off')
    h.schlaf(60)
    e, tl = lauf(L, h, o, ap, teil=tl)
    chk('L12 Auto-Off im Shelly (fremdes Aus) -> keine Hand, wieder an (%s)' % e['status'][:60], h.log[-1][2] == 'turn_on' and len(h.log) == 2)
    # NACHLADEN_V1: ein Schalter mit Auto-Aus nach aus_s; neu: ein erneutes Ein startet seinen Zaehler neu
    def selbst(g_, W_, e_, minuten, aus_s, neu=True, stoer=None, ap_=ap):
        hs, os_ = welt(g_, W_)
        tl_, ab_, an_min, z_ = None, [None], 0, []

        def nach(*_a):
            n_ = hs.log[-1]
            if json.loads(n_[3]).get('entity_id') == e_:
                ab_[0] = None if n_[2] == 'turn_off' else hs.t if ab_[0] is None or (neu((hs.t - T0.timestamp()) / 60.0) if callable(neu) else neu) else ab_[0]
        hs.nach_dienst = nach
        for m_ in range(minuten):
            ziel = hs.t + 60.0
            if aus_s and ab_[0] is not None and hs.z[e_]['state'] == 'on' and ab_[0] + aus_s <= ziel:
                hs.t = ab_[0] + aus_s
                hs.setze(e_, 'off')
                z_.append(m_)
                ab_[0] = None
            hs.t = ziel
            for x_ in hs.z:   # Fuehler frisch halten
                hs.z[x_]['lu'] = hs.t
            if stoer:
                stoer(m_, hs)
            motor(hs)
            _e, tl_ = lauf(g_, hs, os_, ap_, teil=tl_)
            an_min += hs.z[e_]['state'] == 'on'
        zk_ = (rahmen.json_lesen(os.path.join(os_, g_['stellweg'], 'zustand.json'))[0] or {}).get('g_kontakte', {})
        return z_, [round((x_[0] - T0.timestamp()) / 60.0) for x_ in hs.log if x_[2] == 'turn_on'], next(iter(zk_.values()), {}), hs
    r1_ = selbst(L, luefter_welt(), S, 420, 3600.0)
    chk('NACHLADEN_V1: nach zwei gleich langen Laeufen kennt die App die eigene Abschaltung, danach laeuft das Geraet durch (Aus bei %s, Ein bei %s, %s)' % (r1_[0], r1_[1], r1_[2].get('selbst')),
        len(r1_[0]) == 2 and abs(r1_[2]['selbst']['dauer'] - 3600.0) < 5 and r1_[2]['selbst']['geht'] is True and len(r1_[1]) <= 3 + 13 and r1_[3].z[S]['state'] == 'on')
    chk('NACHLADEN_V1: Nachladen ist kein neuer Start (%s)' % r1_[2].get('starts'), r1_[2]['starts'][1] == 3)
    r2_ = selbst(L, luefter_welt(), S, 420, 3600.0, neu=False)
    chk('NACHLADEN_V1: startet das Ein den Zaehler nicht neu, merkt er es am naechsten Aus und laesst es (Aus bei %s, Ein bei %s)' % r2_[:2], len(r2_[0]) == 6 and r2_[2]['selbst']['geht'] is False and len(r2_[1]) == 7 + 4)
    r7_ = selbst(L, luefter_welt(), S, 1900, 3600.0, neu=lambda m_: m_ > 400)
    chk('NACHLADEN_V1: wirkt es spaeter doch, findet er das nach einem Tag (Aus bei %s, %s)' % (r7_[0][-2:], r7_[2].get('selbst')), r7_[2]['selbst']['geht'] is True and 1600 < r7_[0][-1] < 1850)
    r3_ = selbst(L, luefter_welt(), S, 300, None)
    chk('NACHLADEN_V1: ohne eigene Abschaltung ein einziges Ein', r3_[1] == [1] and 'selbst' not in r3_[2])
    r4_ = selbst(L, luefter_welt(), S, 400, None, stoer=lambda m_, h_: h_.setze(S, 'off') if m_ in (40, 130, 290) else None)
    chk('NACHLADEN_V1: von Hand zu verschiedenen Zeiten aus -> nichts gelernt (%s)' % r4_[2].get('selbst'), len(r4_[1]) == 4 and 'dauer' not in r4_[2].get('selbst', {}))
    r5_ = selbst(L, luefter_welt(), S, 300, 3600.0, stoer=lambda m_, h_: h_.setze('input_boolean.test_l_automatik', 'off') if m_ == r1_[1][4] - 1 else None)   # genau, wenn das Nachladen faellig waere
    chk('NACHLADEN_V1: soll das Geraet aus sein, wird nicht nachgeladen (%s)' % r5_[1], r5_[3].z[S]['state'] == 'off' and r5_[1] == r1_[1][:4])
    hw_, ow_ = welt(L, luefter_welt())
    tw_ = GeraetTeil(hw_, L, 'x', uhr=hw_.uhr)
    tw_._reset()
    hw_.setze(S, 'on')
    zw_ = {'g_kontakte': {'luefter': {'geschrieben': 'on', 'lauf_start': hw_.t - 1800.0, 'selbst': {'dauer': 3600.0}}}}
    def faellig_(probe_):
        tw_.probe, tw_._werte, tw_._jetzt = probe_, {S: hw_.zustand(S)}, hw_.t
        aus_ = tw_._nachladen({'soll': {'luefter': 'on'}}, zw_)
        return aus_
    chk('NACHLADEN_V1: ein alter Auftrag des Geraete-Tests stoert nicht, ein laufender schon', faellig_({'aktiv': False}) == [(S, 'luefter')] and faellig_({'aktiv': True}) == [])
    nl_ = lambda art_, **x_: nachladbar(dict({'ziel': dict({'art': art_}, **({'speicher': 'd2'} if x_.pop('sp', None) else {}))}, **x_))   # noqa: E731
    chk('NACHLADEN_V1: nur, was gefahrlos laenger laeuft', nl_('waerme_verschieben') and nl_('ueberschuss', vorlage='pool_entfeuchter') and not any((
        nl_('temperatur_halten'), nl_('speicher'), nl_('frist'), nl_('ueberschuss'), nl_('ueberschuss', vorlage='eigener_schalter'), nl_('ueberschuss', vorlage='pool_entfeuchter', sp=1),
        nl_('waerme_verschieben', waerme={'bauart': 'raum'}), nachladbar(None))))
    tw_.g = dict(L, ziel=dict(L['ziel'], art='temperatur_halten'))
    chk('NACHLADEN_V1: am Heizstab wird nie nachgeladen', faellig_(None) == [])
    tw_.g = L
    tw_._laden = faellig_(None)
    hw_.setze(S, 'off')
    tw_.schreiben(None, None, zw_)
    chk('NACHLADEN_V1: eben von Hand ausgeschaltet -> kein Ein', hw_.log == [])
    globals()['NACHLADEN'] = False
    r6_ = selbst(L, luefter_welt(), S, 300, 3600.0)
    globals()['NACHLADEN'] = True
    chk('NACHLADEN_V1: Rueckweg wie bisher', len(r6_[0]) == 4 and len(r6_[1]) == 5 and 'selbst' not in r6_[2])
    # Hand: jemand schaltet an, die Regel will aus -> PAUSE 60 min
    h.setze('input_boolean.test_l_automatik', 'off')
    h.schlaf(60)
    e, tl = lauf(L, h, o, ap, teil=tl)
    chk('Lauf L: Automatik aus -> turn_off', h.log[-1][2] == 'turn_off')
    h.setze(S, 'on')
    h.schlaf(60)
    e, tl = lauf(L, h, o, ap, teil=tl)
    chk('L13 Hand (an von Hand) -> der Kontakt ruht, nichts gesendet (%s)' % e.get('grund'), 'Hand ruht' in str(e.get('grund')) and h.log[-1][2] == 'turn_off' and len(h.log) == 3)
    h.schlaf(59 * 60)
    motor(h)
    e, tl = lauf(L, h, o, ap, teil=tl)
    chk('L13 nach 59 min ruht der Kontakt noch', 'Hand ruht' in str(e.get('grund')) and len(h.log) == 3 and not e.get('stellt_hier'))
    h.schlaf(120)
    motor(h)
    e, tl = lauf(L, h, o, ap, teil=tl)
    chk('L13 nach 61 min stellt der Treiber wieder (%s)' % e['status'][:60], h.log[-1][2] == 'turn_off' and len(h.log) == 4)
    # FREMD: HA-Regel an -> nichts schreiben, Kanal wuerde
    h2, o2 = welt(L, luefter_welt())
    h2.setze(L['ha_regel'][0], 'on')
    e, tl2 = lauf(L, h2, o2, ap)
    k2 = kan(o2, 'ding_luefter')
    chk('FREMD: HA-Regel an -> nichts geschrieben, Status FREMD, Kanal wuerde an (%s)' % e['status'][:70], h2.log == [] and e['status'].startswith('FREMD: HA-Regel')
        and k2.get('soll') == {'luefter': 'on'} and k2.get('wuerde') is True)
    h2.setze(L['ha_regel'][0], 'unavailable')
    e, _ = lauf(L, h2, o2, ap, teil=tl2)
    chk('FREMD: HA-Regel unavailable -> nichts geschrieben', h2.log == [] and 'FREMD' in e['status'])
    h2.z.pop(L['ha_regel'][0])
    e, _ = lauf(L, h2, o2, ap, teil=tl2)
    chk('FREMD: HA-Regel fehlt -> nichts geschrieben', h2.log == [] and 'FREMD' in e['status'])
    # FREMD unmittelbar vor dem Dienst (Regel geht zwischen Lesen und Schreiben an)
    h3, o3 = welt(L, luefter_welt())
    tl3 = GeraetTeil(h3, L, L['stellweg'], uhr=h3.uhr, schlaf=h3.schlaf, mono=h3.uhr)
    alt_l = tl3.werte_lesen

    def _w_dann_an():
        r = alt_l()
        h3.setze(L['ha_regel'][0], 'on')
        return r
    tl3.werte_lesen = _w_dann_an
    tl3_fg = tl3.fremd_grund
    calls = [0]

    def _fg():
        calls[0] += 1
        return None if calls[0] == 1 else tl3_fg()
    tl3.fremd_grund = _fg
    e, _ = lauf(L, h3, o3, ap, teil=tl3)
    chk('FREMD vor JEDEM Dienst: Regel geht nach dem Lesen an -> kein Dienst (%s)' % e['status'][:70], not any(x[1] == 'switch' for x in h3.log))
    # Schatten / Marker / Steller / nicht_scharf / scharf.json
    for text, kw, anl in (('ohne --scharf', {'scharf': False}, None), ('Steller eigen', {}, Anl('eigen')),
                          ('nicht_scharf', {}, Anl(ns={'ding_luefter': 'kein Test'}))):
        h4, o4 = welt(L, luefter_welt())
        e, _ = lauf(L, h4, o4, ap, anl=anl, **kw)
        chk('Sperre %s -> nichts geschrieben (%s)' % (text, e['status'][:60]), h4.log == [])
    h4, o4 = welt(L, luefter_welt(), marker=False)
    e, _ = lauf(L, h4, o4, ap)
    chk('Sperre ohne Marker -> SCHATTEN wuerde', h4.log == [] and e['status'].startswith('SCHATTEN'))
    h4, o4 = welt(L, luefter_welt())
    rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'ding_luefter': {'scharf': False, 'seit': rahmen.iso(T0), 'von': 'T'}}})
    e, _ = lauf(L, h4, o4, ap)
    chk('scharf.json aus -> nichts geschrieben (%s)' % e['status'][:60], h4.log == [] and 'Motor' in e['status'])
    scharf_an()
    os.remove(os.path.join(mo, 'scharf.json'))
    h4, o4 = welt(L, luefter_welt())
    os.remove(os.path.join(mo, 'scharf.json'))
    e, _ = lauf(L, h4, o4, ap)
    chk('GERAETE_SCHARF_V1: scharf.json fehlt -> nichts geschrieben (ein Geraet nur mit Eintrag true)', h4.log == [] and 'Motor' in e['status'])
    h4, o4 = welt(L, luefter_welt())
    rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'ding_bad_hk': {'scharf': True}}})
    e, _ = lauf(L, h4, o4, ap)
    chk('GERAETE_SCHARF_V1: ohne Eintrag fuer ding_luefter -> nichts geschrieben', h4.log == [])
    scharf_an()
    # Uebernahme: Kontakt an, erster scharfer Lauf, Regel will aus -> aus (keine Hand)
    h5, o5 = welt(L, luefter_welt(an='on', r3=13.0, r5=14.0))
    h5.setze(L['ha_regel'][0], 'on')
    e, t5 = lauf(L, h5, o5, ap)   # FREMD: die HA-Regel stellt
    h5.schlaf(60)
    h5.setze(L['ha_regel'][0], 'off')
    e, t5 = lauf(L, h5, o5, ap, teil=t5)
    chk('UEBERNAHME_V1: Stand aus der FREMD-Zeit uebernommen, Regel aus -> turn_off (%s)' % e['status'][:60], [x[2] for x in h5.log] == ['turn_off'])
    h5, o5 = welt(L, luefter_welt(an='off', r3=13.0, r5=14.0))
    h5.setze(L['ha_regel'][0], 'on')
    e, t5 = lauf(L, h5, o5, ap)
    h5.schlaf(60)
    h5.setze(L['ha_regel'][0], 'off')
    h5.schlaf(30)
    h5.setze(S, 'on')   # nach dem Ende von FREMD von Hand an
    e, t5 = lauf(L, h5, o5, ap, teil=t5)
    chk('UEBERNAHME_V1 (S3): ein Wert, der erst nach FREMD kam, bleibt Hand (ruht, nichts gesendet)', h5.log == [] and 'Hand ruht' in str(e.get('grund')))
    h5, o5 = welt(L, luefter_welt(an='on', r3=13.0, r5=14.0))
    e, t5 = lauf(L, h5, o5, ap)
    chk('UEBERNAHME_V1 (S3): ohne FREMD vorher keine Uebernahme -- ein fremdes An ist Hand', h5.log == [] and 'Hand ruht' in str(e.get('grund')))
    h5b, o5b = welt(L, luefter_welt(an='on', r3=13.0, r5=14.0))
    e, _ = lauf(L, h5b, o5b, ap, scharf=False)
    z5 = rahmen.json_lesen(os.path.join(o5b, 'ding_luefter', 'zustand.json'))[0]
    chk('UEBERNAHME_V1: im Schatten gilt nichts als unseres', not (z5.get('g_kontakte') or {}).get('luefter', {}).get('geschrieben'))
    h5b, o5b = welt(L, luefter_welt(an='off', r3=13.0, r5=14.0))
    h5b.setze(L['ha_regel'][0], 'on')
    e, _ = lauf(L, h5b, o5b, ap, scharf=False)
    h5b.setze(S, 'on')   # die HA-Regel schaltet an
    h5b.schlaf(60)
    e, _ = lauf(L, h5b, o5b, ap, scharf=False)
    h5b.setze(L['ha_regel'][0], 'off')
    h5b.schlaf(60)
    e, _ = lauf(L, h5b, o5b, ap, scharf=False)
    z5 = rahmen.json_lesen(os.path.join(o5b, 'ding_luefter', 'zustand.json'))[0]
    chk('UEBERNAHME_V1: nach FREMD im Schatten wird nichts uebernommen', not (z5.get('g_kontakte') or {}).get('luefter', {}).get('geschrieben'))
    # Herzschlag: Laufluecke 15 min -> Nachsorge stellt aus
    h6, o6 = welt(L, luefter_welt())
    e, tl6 = lauf(L, h6, o6, ap)
    h6.schlaf(900)
    motor(h6)
    h6.setze('sensor.test_l_tor', 460, sperre='false')
    e, _ = lauf(L, h6, o6, ap, teil=tl6)
    chk('Herzschlag: Laufluecke 15 min > ablauf 600 s -> aus (%s)' % e['status'][:70], h6.log[-1][2] == 'turn_off')
    # Motor-Stopp: Normalzustand
    h7, o7 = welt(L, luefter_welt())
    e, tl7 = lauf(L, h7, o7, ap)
    h7.schlaf(60)
    motor(h7, laeuft=False)
    e, _ = lauf(L, h7, o7, ap, teil=tl7)
    chk('MOTOR_STOPP: Motor gestoppt -> aus (%s)' % e['status'][:60], h7.log[-1][2] == 'turn_off')
    # WARTET_LUECKE_V1: eine angemeldete Maschine an der Steckdose wartet, App oder Home Assistant sind laenger weg als der Ablauf
    def dose_(gap_min, ha_weg=False, plan=True, anm=True, popup=False, fehlt=False):
        g_ = _hg_testgeraet()
        h_, o_ = welt(g_, {})
        n_, t0_ = g_['stellweg'], h_.t
        if popup:
            g_['ziel'].update(anmeldung_helfer={'entity': 'input_boolean.t_an'}, fertig_bis={'entity': 'input_datetime.t_fb', 'vorgabe': '20:00'})
            h_.setze('input_boolean.t_an', 'on')
            h_.setze('input_datetime.t_fb', dt.datetime.fromtimestamp(t0_ + 8 * 3600).strftime('%Y-%m-%d %H:%M:%S'))
        h_.setze('switch.test_hg', 'on')
        h_.setze('sensor.test_hg_w', 0.0)
        rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {n_: {'scharf': True, 'seit': rahmen.iso(T0), 'von': 'T'}}})
        p_a, p_p = os.path.join(mo, ANMELDUNG_DATEI), os.path.join(o_, 'a.json')

        def dran(plan_=True, anm_=True):
            motor(h_)
            anm_ = anm_ and not popup
            rahmen.atomar(p_a, {'fassung': ANMELDUNG_FASSUNG, 'stellwege': {n_: {'seit': rahmen.iso(dt.datetime.fromtimestamp(t0_ - 120).astimezone()), 'fertig_bis': rahmen.iso(dt.datetime.fromtimestamp(t0_ + 8 * 3600).astimezone()), 'von': 'Test'}} if anm_ else {}})
            iso_ = lambda x_: rahmen.iso(dt.datetime.fromtimestamp(x_).astimezone())   # noqa: E731
            rahmen.atomar(p_p, {'fassung': rahmen.ABSICHT_FASSUNG, 'stand': iso_(h_.t), 'status': 'OK' if plan_ else 'FEHLER: HA', 'plan_status': 'OK' if plan_ else 'FEHLER: HA', 'stellwege': {n_: {
                'platz': None, 'status': 'OK', 'zeilen': [{'ab': iso_(h_.t - 60), 'bis': iso_(t0_ + 3 * 3600), 'wort': 'aus', 'zusatz': {'start': iso_(t0_ + 3 * 3600)}, 'grund': 'x'}]}} if plan_ else {}})
            return lauf(g_, h_, o_, p_p)[0]
        dran()
        h_.schlaf(60)
        dran()
        if ha_weg:
            h_.setze('switch.test_hg', 'unavailable')
        h_.schlaf(gap_min * 60)
        if ha_weg:
            dran()
            h_.setze('switch.test_hg', 'off')
            if popup:   # der Schalter ist schon wieder da, das Popup noch nicht
                h_.setze('input_boolean.t_an', 'unavailable')
        dran(plan, anm)
        for _i in range(int(8.2 * 6) if fehlt else 0):   # das Geraet fehlt in einem sonst guten Plan: die Regel kommt nie dran
            h_.schlaf(600 - 1)
            motor(h_)
            rahmen.atomar(p_p, {'fassung': rahmen.ABSICHT_FASSUNG, 'stand': rahmen.iso(dt.datetime.fromtimestamp(h_.t).astimezone()), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {}})
            lauf(g_, h_, o_, p_p)
        os.remove(p_a)
        scharf_an()
        return [x_[2] for x_ in h_.log]
    r_ = [dose_(3), dose_(11), dose_(40), dose_(11, ha_weg=True), dose_(3, plan=False), dose_(20, plan=False), dose_(11, popup=True), dose_(40, popup=True), dose_(11, popup=True, ha_weg=True), dose_(11, anm=False)]
    chk('WARTET_LUECKE_V1 wartende Maschine an der Steckdose: nach jeder Luecke und bei gescheitertem Plan bleibt sie aus; nur ohne Anmeldung geht sie an (%s)' % r_, r_ == [['turn_off']] * 9 + [['turn_off', 'turn_on']])
    chk('WARTET_LUECKE_V1 fehlt sie im Plan, geht sie spaetestens zur Frist an', dose_(1, fehlt=True) == ['turn_off', 'turn_on'])
    # Test-Sperre
    h8, o8 = welt(L, luefter_welt())
    jt = dt.datetime.fromtimestamp(h8.t, dt.timezone.utc)
    rahmen.atomar(os.path.join(o8, 'ding_luefter', 'test.json'), {'fassung': te.TEST_SPERRE_FASSUNG, 'stellweg': 'ding_luefter', 'bis': (jt + dt.timedelta(minutes=10)).isoformat()})
    e, _ = lauf(L, h8, o8, ap)
    chk('TEST_SPERRE: Test-Datei -> STOPP TEST, nichts gesendet', h8.log == [] and 'TEST' in e['status'])
    # Beenden: nur eigene Werte
    h9, o9 = welt(L, luefter_welt())
    e, tl9 = lauf(L, h9, o9, ap)
    sw9 = stellweg_des_geraets('ding_luefter', L, Anl())
    b = rahmen.beenden('ding_luefter', tl9, True, sw9, o9, dt.datetime.fromtimestamp(h9.t, dt.timezone.utc), Anl())
    chk('Beenden: unser an -> aus (%s)' % b['status'], b['status'] == 'BEENDET: zurueckgenommen' and h9.log[-1][2] == 'turn_off')
    h9.setze(S, 'on')
    n9 = len(h9.log)
    b = rahmen.beenden('ding_luefter', tl9, True, sw9, o9, dt.datetime.fromtimestamp(h9.t, dt.timezone.utc), Anl())
    chk('Beenden: fremdes an (nicht unseres) bleibt', len(h9.log) == n9)
    # Bad: zwei Kontakte, Reserve aus dem Umfeld (WP), Glaettung im Zustand
    WPg = _geraet(D, 'waermepumpe')
    Wb = bad_welt(netz=-3000.0)
    h10, o10 = welt(B, Wb)
    ap10 = absicht(h10, o10, {'ding_bad_hk': ('gern', {}, None), 'sg_ready': ('frei', {}, None)})
    e, tl10 = lauf(B, h10, o10, ap10, geraete=[L, B, H, WPg])
    chk('Lauf B: f = 3000 - 1900 = 1100 -> 2 Kontakte an, Reihenfolge oben, unten (%s)' % e['status'][:60],
        [json.loads(x[3])['entity_id'] for x in h10.log] == ['switch.test_b_oben', 'switch.test_b_unten'])
    h10.schlaf(60)
    ap10 = absicht(h10, o10, {'ding_bad_hk': ('aus', {}, None), 'sg_ready': ('frei', {}, None)})
    e, _ = lauf(B, h10, o10, ap10, geraete=[L, B, H, WPg], teil=tl10)
    chk('Lauf B: Absicht aus -> beide aus', [x[2] for x in h10.log[-2:]] == ['turn_off', 'turn_off'])
    h10.setze('switch.test_b_unten', 'on')
    h10.schlaf(60)
    n10 = len(h10.log)
    e, _ = lauf(B, h10, o10, ap10, geraete=[L, B, H, WPg], teil=tl10)
    chk('HAND_KONTAKT_V1: Hand (unten an von Hand) -> nur unten ruht, nichts gesendet', 'unten: Hand ruht' in str(e.get('grund')) and len(h10.log) == n10)
    ap10 = absicht(h10, o10, {'ding_bad_hk': ('gern', {}, None)})
    h11b, o11b = welt(B, bad_welt(netz=-2500.0))
    rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'sg_ready': {'scharf': False, 'seit': rahmen.iso(T0), 'von': 'T'},
                                                                                         'ding_bad_hk': {'scharf': True}}})
    ap11b = absicht(h11b, o11b, {'ding_bad_hk': ('gern', {}, None), 'sg_ready': ('frei', {}, None)})
    e, _ = lauf(B, h11b, o11b, ap11b, geraete=[L, B, H, WPg])
    scharf_an()
    chk('Reserve sieht sg_ready auch, wenn es am Motor aus ist (2500-1900 -> 1 Stufe)', (e.get('teile') or {}).get('ueberschuss_jetzt') == 600.0 and e.get('stufe') == 1)
    # Heizkurve: Anhebung, Basis gemerkt (basis.json), Ruecksync, Bestaetigung
    WH = hk_welt(30.0)
    h11, o11 = welt(H, WH)

    def stepper(eid, neu):
        if eid == 'input_number.test_h_wunsch':
            h11.setze('number.test_h_bestaetigt', neu)
    h11.nach_dienst = stepper
    ap11 = absicht(h11, o11, {'heizkurve': ('anheben', {'stufe': 40}, None)})
    e, tl11 = lauf(H, h11, o11, ap11)
    ab_ = rahmen.json_lesen(os.path.join(o11, 'heizkurve', BASIS_DATEI))[0] or {}
    chk('Lauf H: anheben 30+40 -> set_value 70, Basis 30 in basis.json (%s)' % e['status'][:60], json.loads(h11.log[-1][3]).get('value') == 70.0 and ab_.get('basis') == 30.0)
    h11.schlaf(60)
    ap11 = absicht(h11, o11, {'heizkurve': ('normal', {}, None)})
    e, _ = lauf(H, h11, o11, ap11, teil=tl11)
    z11 = rahmen.json_lesen(os.path.join(o11, 'heizkurve', 'zustand.json'))[0]
    chk('Lauf H: normal -> zurueck auf 30, ETA bestaetigt -> Basis vergessen, basis.json weg (%s)' % e['status'][:60],
        json.loads(h11.log[-1][3]).get('value') == 30.0 and (z11.get('g_zahl') or {}).get('rueck') in (30.0, None))
    h11.schlaf(60)
    e, _ = lauf(H, h11, o11, ap11, teil=tl11)
    z11 = rahmen.json_lesen(os.path.join(o11, 'heizkurve', 'zustand.json'))[0]
    chk('Lauf H: naechster Lauf: ETA 30 = Basis -> fertig, basis.json weg', 'basis' not in (z11.get('g_zahl') or {}) and not os.path.exists(os.path.join(o11, 'heizkurve', BASIS_DATEI)))
    # Heizkurve Hand bis normal
    h12, o12 = welt(H, hk_welt(30.0))
    ap12 = absicht(h12, o12, {'heizkurve': ('anheben', {'stufe': 40}, None)})
    e, tl12 = lauf(H, h12, o12, ap12)
    h12.setze('input_number.test_h_wunsch', 50.0, min=-100, max=100, step=10)
    h12.schlaf(60)
    ap12 = absicht(h12, o12, {'heizkurve': ('anheben', {'stufe': 40}, None)})
    n12 = len(h12.log)
    e, _ = lauf(H, h12, o12, ap12, teil=tl12)
    chk('H8 Lauf: Hand 50 waehrend der Anhebung -> nichts gesendet (%s)' % e['status'][:60], len(h12.log) == n12)
    h12.schlaf(600)
    e, _ = lauf(H, h12, o12, ap12, teil=tl12)
    chk('H8 Lauf: nach 10 min noch Pause (hand_min null = bis normal)', len(h12.log) == n12)
    ap12 = absicht(h12, o12, {'heizkurve': ('normal', {}, None)})
    e, _ = lauf(H, h12, o12, ap12, teil=tl12)
    chk('H4 Lauf: normal -> Hand-Wert 50 bleibt, nichts gesendet', len(h12.log) == n12 and h12.z['input_number.test_h_wunsch']['state'] == '50.0')
    # Profil-Ausfuehrer
    hp = HaAttrappe(T0.timestamp())
    hp.setze('switch.sg', 'off')
    hp.setze('input_number.k', 1, min=0, max=10)
    hp.setze('sensor.isg', '1')
    hp.nach_dienst = lambda eid, neu: hp.setze('sensor.isg', '4') if eid == 'switch.sg' and neu == 'on' else None
    okp, prot = profil_ausfuehren(hp, [{'dienst': 'switch.turn_on', 'entity': 'switch.sg', 'bestaetige': {'entity': 'sensor.isg', 'wert': 4, 'frist_s': 120}, 'bei_fehler': 'abbrechen'},
                                       {'dienst': 'input_number.set_value', 'entity': 'input_number.k', 'wert': 3, 'warte_s': 5}], hp.schlaf, hp.uhr)
    chk('Profil: Schritte mit Bestaetigung und warte_s', okp and len(prot) == 2 and hp.z['input_number.k']['state'] == '3.0')
    hp.nach_dienst = None
    hp.setze('switch.sg', 'off')
    hp.setze('sensor.isg', '1')
    okp, prot = profil_ausfuehren(hp, [{'dienst': 'switch.turn_on', 'entity': 'switch.sg', 'bestaetige': {'entity': 'sensor.isg', 'wert': 4, 'frist_s': 10}, 'bei_fehler': 'abbrechen'},
                                       {'dienst': 'input_number.set_value', 'entity': 'input_number.k', 'wert': 7}], hp.schlaf, hp.uhr)
    chk('Profil: Bestaetigung bleibt aus -> abbrechen, zweiter Schritt nicht', not okp and len(prot) == 1 and hp.z['input_number.k']['state'] == '3.0')
    okp, prot = profil_ausfuehren(hp, [{'dienst': 'switch.turn_on', 'entity': 'switch.sg'}], hp.schlaf, hp.uhr, vor_dienst=lambda: (_ for _ in ()).throw(IOError('FREMD')))
    chk('Profil: FREMD vor dem Dienst -> Abbruch', not okp)
    hp.setze('switch.a', 'on')
    hp.setze('switch.b', 'on')
    hp.setze('sensor.isg', '1')
    okp, prot = profil_ausfuehren(hp, [{'dienst': 'switch.turn_off', 'entity': ['switch.a', 'switch.b'], 'bei_fehler': 'weiter'},
                                       {'dienst': 'input_number.set_value', 'entity': 'input_number.k', 'wert': 9, 'nur_wenn': {'alle': [{'entity': 'sensor.isg', 'op': '==', 'wert': '4', 'unlesbar': 'falsch'}]}},
                                       {'dienst': None, 'bestaetige': {'entity': 'sensor.isg', 'wert': 4, 'frist_s': 5}, 'bei_fehler': 'weiter',
                                        'ohne_bestaetigung': [{'dienst': 'switch.turn_on', 'entity': 'switch.a'}]}], hp.schlaf, hp.uhr)
    chk('Profil: Entity-Liste, nur_wenn falsch -> uebersprungen, ohne_bestaetigung laeuft', hp.z['switch.b']['state'] == 'off' and hp.z['switch.a']['state'] == 'on'
        and hp.z['input_number.k']['state'] == '3.0' and not okp)
    # hand_min null bei einem Schalter: Hand ruht bis zum Normalwert
    Ln = copy.deepcopy(L)
    Ln['schutz']['hand_min'] = None
    hn, on_ = welt(Ln, luefter_welt(r3=13.0, r5=14.0))
    e, tn = lauf(Ln, hn, on_, os.path.join(on_, 'keine.json'))
    hn.setze(S, 'on')
    for i in range(3):
        hn.schlaf(600)
        motor(hn)
        hn.setze('sensor.test_l_tor', 460, sperre='false')
        e, _ = lauf(Ln, hn, on_, os.path.join(on_, 'keine.json'), teil=tn)
    chk('hand_min null (Schalter): fremdes An bleibt 30 min, nichts gesendet (%s)' % e.get('grund'), hn.log == [] and 'Hand ruht' in str(e.get('grund')))
    hn.setze(S, 'off')
    hn.schlaf(60)
    e, _ = lauf(Ln, hn, on_, os.path.join(on_, 'keine.json'), teil=tn)
    z_ = rahmen.json_lesen(os.path.join(on_, 'ding_luefter', 'zustand.json'))[0]
    chk('hand_min null: wieder aus -> Hand vorbei', not z_['g_kontakte']['luefter'].get('hand'))
    # RUECKZUG_V1 (M1): eigener Wert, der Lauf darf nicht mehr stellen
    def l_an(**kw):
        h_, o_ = welt(L, luefter_welt(**kw))
        ap_ = os.path.join(o_, 'keine.json')
        e_, t_ = lauf(L, h_, o_, ap_)
        h_.schlaf(60)
        motor(h_)
        return h_, o_, ap_, t_
    hr, orr, apr, tr = l_an()
    os.remove(os.path.join(orr, 'ding_luefter', rahmen.MARKER))
    e, _ = lauf(L, hr, orr, apr, teil=tr)
    chk('RUECKZUG_KARENZ_V1: Marker gerade weg -> noch kein Rueckzug (Karenz 5 min)', len(hr.log) == 1 and any('RUECKZUG wartet' in m for m in e['meldungen']))
    chk('RUECKZUG_STATUS_V1 (R4): waehrend der Karenz Status RUECKZUG wartet mit Restzeit, nicht OK (%s)' % e['status'][:70],
        e['status'].startswith('RUECKZUG wartet: ') and ', noch ' in e['status'])
    open(os.path.join(orr, 'ding_luefter', rahmen.MARKER), 'w').close()
    hr.schlaf(120)
    motor(hr)
    e, _ = lauf(L, hr, orr, apr, teil=tr)
    os.remove(os.path.join(orr, 'ding_luefter', rahmen.MARKER))
    hr.schlaf(240)
    motor(hr)
    e, _ = lauf(L, hr, orr, apr, teil=tr)
    chk('RUECKZUG_KARENZ_V1: Marker zwischendurch wieder da -> die Uhr beginnt neu (kein Rueckzug nach 4 min)', len(hr.log) == 1)
    hr.schlaf(301)
    motor(hr)
    e, _ = lauf(L, hr, orr, apr, teil=tr)
    k_ = kan(orr, 'ding_luefter')
    chk('RUECKZUG_V1: Marker 5 min weg (--scharf) -> eigenes An einmal zurueck, Kanal RUECKZUG, stellt_hier leer (%s)' % e['status'][:60],
        [x[2] for x in hr.log] == ['turn_on', 'turn_off'] and e['status'].startswith('RUECKZUG: Marker fehlt') and k_.get('stellt_hier') == {})
    hr.setze(S, 'on')
    hr.schlaf(60)
    e, _ = lauf(L, hr, orr, apr, teil=tr)
    chk('RUECKZUG_V1: einmal -- danach gehoert der Wert nicht mehr uns (nichts mehr gesendet)', len(hr.log) == 2)
    hr, orr, apr, tr = l_an()
    rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'ding_luefter': {'scharf': False, 'seit': rahmen.iso(T0), 'von': 'T'}}})
    e, _ = lauf(L, hr, orr, apr, teil=tr, scharf=False)
    chk('RUECKZUG_V1: ohne --scharf und ohne --rueckzug -> Schatten, nichts gesendet', len(hr.log) == 1)
    e, _ = lauf(L, hr, orr, apr, teil=tr, scharf=False, rueckzug=True)
    chk('RUECKZUG_V1: --rueckzug ohne --scharf, scharf.json-Eintrag false -> sofort zurueck (%s)' % e['status'][:50], [x[2] for x in hr.log] == ['turn_on', 'turn_off'] and e['status'].startswith('RUECKZUG'))
    scharf_an()
    hr, orr, apr, tr = l_an()
    hr.setze(L['ha_regel'][0], 'on')
    for i_ in range(7):
        e, _ = lauf(L, hr, orr, apr, teil=tr, anl=Anl(ns={'ding_luefter': 'kein Test'}), scharf=False, rueckzug=True)
        hr.schlaf(60)
        motor(hr)
    chk('FREMD_REIN_V1: HA-Regel an -> nie ein Rueckzug, nichts gesendet, stellt_hier und ablauf leer, Status FREMD (%s)' % e['status'][:40],
        len(hr.log) == 1 and kan(orr, 'ding_luefter').get('stellt_hier') == {} and e['status'].startswith('FREMD') and kan(orr, 'ding_luefter').get('ablauf') is None)
    hr, orr, apr, tr = l_an()
    rahmen.atomar(os.path.join(mo, 'not_aus.json'), {'fassung': rahmen.NOT_AUS_FASSUNG, 'seit': rahmen.iso(T0), 'von': 'T'})
    e, _ = lauf(L, hr, orr, apr, teil=tr, scharf=False, rueckzug=True)
    os.remove(os.path.join(mo, 'not_aus.json'))
    chk('RUECKZUG_KARENZ_V1: Not-Aus -> sofort zurueck', [x[2] for x in hr.log] == ['turn_on', 'turn_off'])
    hr, orr, apr, tr = l_an()
    hr.klebt.add(S)
    rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'ding_luefter': {'scharf': False, 'seit': rahmen.iso(T0), 'von': 'T'}}})
    e, _ = lauf(L, hr, orr, apr, teil=tr, scharf=False, rueckzug=True)
    hr.schlaf(60)
    motor(hr)
    e2, _ = lauf(L, hr, orr, apr, teil=tr, scharf=False, rueckzug=True)
    chk('RUECKZUG_WIEDERHOLT_V1: nicht bestaetigt -> bleibt eigener Merker, naechster Lauf wiederholt (%s)' % [x[2] for x in hr.log],
        [x[2] for x in hr.log] == ['turn_on', 'turn_off', 'turn_off'] and kan(orr, 'ding_luefter').get('stellt_hier'))
    hr.klebt.discard(S)
    hr.schlaf(60)
    motor(hr)
    e2, _ = lauf(L, hr, orr, apr, teil=tr, scharf=False, rueckzug=True)
    chk('RUECKZUG_WIEDERHOLT_V1: bestaetigt -> vergessen', hr.z[S]['state'] == 'off' and kan(orr, 'ding_luefter').get('stellt_hier') == {})
    scharf_an()
    hr, orr, apr, tr = l_an()
    e, _ = lauf(L, hr, orr, apr, teil=tr, scharf=False, rueckzug=True, anl=Anl('eigen'))
    chk('RUECKZUG_V1: Steller jetzt eigen -> eigener Wert zurueck (%s)' % e['status'][:50], [x[2] for x in hr.log] == ['turn_on', 'turn_off']
        and 'Steller ist eigen' in e['status'])
    scharf_an()   # ZP 1 (Paket 24): Steller evcc (Waerme ueber evcc) -> der Geraete-Treiber nimmt nur den eigenen Wert zurueck, danach schreibt er nie
    hr, orr, apr, tr = l_an()
    for _i in range(3):
        hr.schlaf(60)
        motor(hr)
        e, _ = lauf(L, hr, orr, apr, teil=tr, scharf=True, rueckzug=True, anl=Anl('evcc'))
    chk('ZP 1 Steller evcc: eigener Wert einmal zurueck, danach kein Dienst mehr, auch scharf (%s, %s)' % ([x[2] for x in hr.log], e['status'][:50]),
        [x[2] for x in hr.log] == ['turn_on', 'turn_off'] and 'Steller ist evcc' in e['status'])
    Lm = copy.deepcopy(L)
    Lm['schutz']['min_lauf_min'] = 30
    hm_, om_ = welt(Lm, luefter_welt())
    e, tm_ = lauf(Lm, hm_, om_, os.path.join(om_, 'k.json'))
    hm_.schlaf(60)
    os.remove(os.path.join(om_, 'ding_luefter', rahmen.MARKER))
    e, _ = lauf(Lm, hm_, om_, os.path.join(om_, 'k.json'), teil=tm_, rueckzug=True)
    chk('RUECKZUG_V1: Mindestlauf haelt noch -> nichts gesendet, bleibt unserer', len(hm_.log) == 1 and kan(om_, 'ding_luefter').get('stellt_hier'))
    hm_.schlaf(30 * 60)
    motor(hm_)
    e, _ = lauf(Lm, hm_, om_, os.path.join(om_, 'k.json'), teil=tm_, rueckzug=True)
    chk('RUECKZUG_V1: nach dem Mindestlauf zurueck', [x[2] for x in hm_.log] == ['turn_on', 'turn_off'])
    hz2, oz2 = welt(H, hk_welt(30.0))
    apz = absicht(hz2, oz2, {'heizkurve': ('anheben', {'stufe': 40}, None)})
    e, tz2 = lauf(H, hz2, oz2, apz)
    hz2.schlaf(60)
    os.remove(os.path.join(oz2, 'heizkurve', rahmen.MARKER))
    e, _ = lauf(H, hz2, oz2, apz, teil=tz2, rueckzug=True, scharf=False)
    hz2.schlaf(301)
    motor(hz2)
    e, _ = lauf(H, hz2, oz2, apz, teil=tz2, rueckzug=True, scharf=False)
    zz2 = rahmen.json_lesen(os.path.join(oz2, 'heizkurve', 'zustand.json'))[0]
    chk('RUECKZUG_V1 Zahl: zurueck auf die Basis 30, Merker vergessen, basis.json weg (%s)' % e['status'][:40],
        json.loads(hz2.log[-1][3]).get('value') == 30.0 and not (zz2.get('g_zahl') or {}).get('basis') and not os.path.exists(os.path.join(oz2, 'heizkurve', BASIS_DATEI)))
    hz3, oz3 = welt(H, hk_welt(30.0))
    apz = absicht(hz3, oz3, {'heizkurve': ('anheben', {'stufe': 40}, None)})
    e, tz3 = lauf(H, hz3, oz3, apz)
    hz3.setze('input_number.test_h_wunsch', 50.0, min=-100, max=100, step=10)
    hz3.schlaf(60)
    os.remove(os.path.join(oz3, 'heizkurve', rahmen.MARKER))
    e, _ = lauf(H, hz3, oz3, apz, teil=tz3, rueckzug=True)
    hz3.schlaf(301)
    motor(hz3)
    e, _ = lauf(H, hz3, oz3, apz, teil=tz3, rueckzug=True)
    chk('RUECKZUG_V1 Zahl: Wert von Hand geaendert (nicht mehr unserer) -> auch nach der Karenz nichts zurueckgestellt', len(hz3.log) == 1)
    hz4, oz4 = welt(H, hk_welt(30.0))
    apz = absicht(hz4, oz4, {'heizkurve': ('anheben', {'stufe': 40}, None)})
    e, tz4 = lauf(H, hz4, oz4, apz)
    hz4.klebt.add('input_number.test_h_wunsch')
    rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'heizkurve': {'scharf': False, 'seit': rahmen.iso(T0), 'von': 'T'}}})
    hz4.schlaf(60)
    e, _ = lauf(H, hz4, oz4, apz, teil=tz4, rueckzug=True, scharf=False)
    hz4.schlaf(60)
    motor(hz4)
    e, _ = lauf(H, hz4, oz4, apz, teil=tz4, rueckzug=True, scharf=False)
    chk('RUECKZUG_WIEDERHOLT_V1 Zahl: nicht bestaetigt -> Merker bleibt, wiederholt (%s)' % [json.loads(x[3])['value'] for x in hz4.log],
        [json.loads(x[3])['value'] for x in hz4.log] == [70.0, 30.0, 30.0] and kan(oz4, 'heizkurve').get('basis'))
    scharf_an()
    hr, orr, apr, tr = l_an()
    hr.schlaf(900)
    motor(hr)
    e, _ = lauf(L, hr, orr, apr, teil=tr, scharf=False)
    chk('Nachsorge nur hinter der Dreifach-Sperre: Herzschlag vorbei im Schatten (ohne --scharf/--rueckzug) -> nichts', len(hr.log) == 1)
    hr, orr, apr, tr = l_an()
    hr.setze(L['ha_regel'][0], 'on')
    sw9b = stellweg_des_geraets('ding_luefter', L, Anl())
    tr.ablage = os.path.join(orr, 'ding_luefter')
    b = rahmen.beenden('ding_luefter', tr, True, sw9b, orr, dt.datetime.fromtimestamp(hr.t, dt.timezone.utc), Anl())
    chk('Beenden bei FREMD (HA-Regel an) -> nichts gesendet', len(hr.log) == 1)
    hr, orr, apr, tr = l_an()
    rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'ding_luefter': {'scharf': False, 'seit': rahmen.iso(T0), 'von': 'T'}}})
    e, _ = lauf(L, hr, orr, apr, teil=tr)
    chk('motor_scharf_grund: aus-Eintrag nennt "aus seit" (%s)' % e['status'][:70], 'aus seit' in e['status'])
    scharf_an()
    hna, ona = welt(L, luefter_welt())
    rahmen.atomar(os.path.join(mo, 'not_aus.json'), {'fassung': rahmen.NOT_AUS_FASSUNG, 'seit': rahmen.iso(T0), 'von': 'T'})
    e, _ = lauf(L, hna, ona, os.path.join(ona, 'k.json'))
    os.remove(os.path.join(mo, 'not_aus.json'))
    chk('motor_scharf_grund: Not-Aus -> aus dem Stand nichts an (%s)' % e['status'][:60], hna.log == [] and 'Not-Aus' in e['status'])
    hzs, ozs = welt(L, luefter_welt())
    e, tzs = lauf(L, hzs, ozs, os.path.join(ozs, 'k.json'))
    hzs.setze(L['ha_regel'][0], 'on')
    hzs.schlaf(900)
    motor(hzs)
    e, _ = lauf(L, hzs, ozs, os.path.join(ozs, 'k.json'), teil=tzs)
    chk('FREMD_REIN_V1: Herzschlag vorbei bei HA-Regel an -> nichts gesendet, stellt_hier leer, Status FREMD (%s)' % e['status'][:40],
        [x[2] for x in hzs.log] == ['turn_on'] and kan(ozs, 'ding_luefter').get('stellt_hier') == {} and e['status'].startswith('FREMD'))
    hzs.setze(S, 'off')   # die HA-Regel stellt aus
    hzs.schlaf(60)
    e, _ = lauf(L, hzs, ozs, os.path.join(ozs, 'k.json'), teil=tzs)
    hzs.setze(S, 'on')    # und wieder an
    hzs.schlaf(60)
    e, _ = lauf(L, hzs, ozs, os.path.join(ozs, 'k.json'), teil=tzs)
    zk = (rahmen.json_lesen(os.path.join(ozs, 'ding_luefter', 'zustand.json'))[0].get('g_kontakte') or {}).get('luefter', {})
    chk('FREMD_REIN_V1: die HA-Regel stellt anders -> eigene Merker vergessen, nichts gesendet', [x[2] for x in hzs.log] == ['turn_on'] and not zk.get('geschrieben'))
    hz5, oz5 = welt(H, hk_welt(30.0))
    ap5 = absicht(hz5, oz5, {'heizkurve': ('anheben', {'stufe': 40}, None)})
    e, t5_ = lauf(H, hz5, oz5, ap5)
    hz5.setze(H['ha_regel'][0], 'on')
    hz5.schlaf(60)
    hz5.setze('input_number.test_h_wunsch', 50.0, min=-100, max=100, step=10)
    e, _ = lauf(H, hz5, oz5, ap5, teil=t5_)
    hz5.schlaf(1900)
    hz5.setze('input_number.test_h_wunsch', 70.0, min=-100, max=100, step=10)
    motor(hz5)
    ap5 = absicht(hz5, oz5, {'heizkurve': ('anheben', {'stufe': 40}, None)})
    e, _ = lauf(H, hz5, oz5, ap5, teil=t5_)
    chk('FREMD_REIN_V1 Zahl: HA-Regel stellt 50, spaeter 70 -> nichts gesendet, Merker vergessen, stellt_hier leer',
        len(hz5.log) == 1 and kan(oz5, 'heizkurve').get('stellt_hier') == {} and kan(oz5, 'heizkurve').get('basis') == {} and not (rahmen.json_lesen(os.path.join(oz5, 'heizkurve', 'zustand.json'))[0].get('g_zahl') or {}).get('basis'))
    hb6, ob6 = welt(H, hk_welt(30.0))
    rahmen.atomar(os.path.join(ob6, 'heizkurve', BASIS_DATEI), {'fassung': 'x', 'basis': 100.0, 'geschrieben': 30.0})
    e, _ = lauf(H, hb6, ob6, absicht(hb6, ob6, {'heizkurve': ('normal', {}, None)}), scharf=False, rueckzug=True)
    hb6.schlaf(301)
    motor(hb6)
    e, _ = lauf(H, hb6, ob6, absicht(hb6, ob6, {'heizkurve': ('normal', {}, None)}), scharf=False, rueckzug=True)
    chk('BASIS_ABLAGE_V1: fremde basis.json (andere Fassung) wird nie Basis -> nichts gestellt', hb6.log == [])
    # KONTAKT_EINZELN_V1 (M2), HAND_KONTAKT_V1 (M3)
    hb, ob = welt(B, bad_welt(netz=-3000.0))
    apb = absicht(hb, ob, {'ding_bad_hk': ('gern', {}, None)})
    e, tb = lauf(B, hb, ob, apb)
    hb.setze('switch.test_b_unten', 'unavailable')
    hb.setze('input_boolean.test_b_aktiv', 'off')
    hb.schlaf(60)
    apb = absicht(hb, ob, {'ding_bad_hk': ('gern', {}, None)})
    e, _ = lauf(B, hb, ob, apb, teil=tb)
    chk('KONTAKT_EINZELN_V1: unten unlesbar -> oben folgt der Regel (Freigabe aus -> aus) (%s)' % [x[2] for x in hb.log],
        hb.z['switch.test_b_oben']['state'] == 'off' and 'unten: unlesbar' in str(e.get('grund')))
    hb.setze('switch.test_b_oben', 'unavailable')
    e, _ = lauf(B, hb, ob, apb, teil=tb)
    chk('KONTAKT_EINZELN_V1: kein Kontakt lesbar -> FEHLER', e['status'].startswith('FEHLER'))
    hb, ob = welt(B, bad_welt(netz=-3000.0))
    apb = absicht(hb, ob, {'ding_bad_hk': ('gern', {}, None)})
    e, tb = lauf(B, hb, ob, apb)
    hb.schlaf(60)
    apb = absicht(hb, ob, {'ding_bad_hk': ('aus', {}, None)})
    e, _ = lauf(B, hb, ob, apb, teil=tb)
    hb.setze('switch.test_b_unten', 'on')   # Hand an unten
    hb.schlaf(60)
    apb = absicht(hb, ob, {'ding_bad_hk': ('gern', {}, None)})
    e, _ = lauf(B, hb, ob, apb, teil=tb)
    hb.setze('input_boolean.test_b_aktiv', 'off')
    hb.schlaf(60)
    e, _ = lauf(B, hb, ob, apb, teil=tb)
    chk('HAND_KONTAKT_V1: Hand an unten, oben folgt weiter der Regel (an, dann aus), unten bleibt (%s)' % [(json.loads(x[3])['entity_id'][-5:], x[2]) for x in hb.log],
        hb.z['switch.test_b_oben']['state'] == 'off' and hb.z['switch.test_b_unten']['state'] == 'on' and ('_oben', 'turn_on') in [(json.loads(x[3])['entity_id'][-5:], x[2]) for x in hb.log[4:]])
    # UEBERGABE_ZAHL_V1 (S4)
    hs4, os4 = welt(H, hk_welt(60.0))
    aps4 = absicht(hs4, os4, {'heizkurve': ('anheben', {'stufe': 20}, None)})
    e, ts4 = lauf(H, hs4, os4, aps4)
    hs4.setze(H['ha_regel'][0], 'on')
    hs4.schlaf(60)
    e, _ = lauf(H, hs4, os4, aps4, teil=ts4)   # FREMD, unser Wert steht noch -> Merker bleiben
    hs4.setze('input_number.test_h_wunsch', 40.0, min=-100, max=100, step=10)   # die HA-Regel stellt 40 erst kurz vor dem Ausschalten
    hs4.setze(H['ha_regel'][0], 'off')
    hs4.schlaf(60)
    aps4 = absicht(hs4, os4, {'heizkurve': ('anheben', {'stufe': 20}, None)})
    e, _ = lauf(H, hs4, os4, aps4, teil=ts4)
    hs5, os5 = welt(H, hk_welt(30.0))
    aps5 = absicht(hs5, os5, {'heizkurve': ('anheben', {'stufe': 40}, None)})
    e, ts5 = lauf(H, hs5, os5, aps5)
    hs5.setze(H['ha_regel'][0], 'on')
    hs5.schlaf(60)
    e, _ = lauf(H, hs5, os5, aps5, teil=ts5)   # FREMD, die HA-Regel laesst 70 stehen
    chk('FREMD_REIN_V1 Zahl: Wert unveraendert, aber FREMD -> Kanal stellt_hier und basis leer', kan(os5, 'heizkurve').get('stellt_hier') == {}
        and kan(os5, 'heizkurve').get('basis') == {})
    hs5.setze(H['ha_regel'][0], 'off')
    hs5.schlaf(60)
    aps5 = absicht(hs5, os5, {'heizkurve': ('normal', {}, None)})
    e, _ = lauf(H, hs5, os5, aps5, teil=ts5)
    chk('UEBERGABE_UNBERUEHRT_V1 (R1): unsere 70 stand unberuehrt waehrend FREMD -> Merker bleiben, normal stellt auf die Basis 30 zurueck (%s)' % [json.loads(x[3])['value'] for x in hs5.log],
        [json.loads(x[3])['value'] for x in hs5.log] == [70.0, 30.0] and (rahmen.json_lesen(os.path.join(os5, 'heizkurve', 'zustand.json'))[0].get('g_zahl') or {}).get('basis') in (None, 30.0))
    hs6, os6 = welt(H, hk_welt(30.0))
    aps6 = absicht(hs6, os6, {'heizkurve': ('anheben', {'stufe': 40}, None)})
    e, ts6 = lauf(H, hs6, os6, aps6)
    hs6.setze(H['ha_regel'][0], 'on')
    hs6.schlaf(60)
    e, _ = lauf(H, hs6, os6, aps6, teil=ts6)
    hs6.setze(H['ha_regel'][0], 'off')
    hs6.schlaf(60)
    e, _ = lauf(H, hs6, os6, aps6, teil=ts6)
    hs6.schlaf(60)
    e, _ = lauf(H, hs6, os6, aps6, teil=ts6)
    chk('UEBERGABE_UNBERUEHRT_V1 (R1): anheben 30->70, HA-Regel 1 min an/aus, Wert unberuehrt -> kein set_value 100, Basis bleibt 30 (%s)' % [json.loads(x[3])['value'] for x in hs6.log],
        [json.loads(x[3])['value'] for x in hs6.log] == [70.0] and (rahmen.json_lesen(os.path.join(os6, 'heizkurve', 'zustand.json'))[0].get('g_zahl') or {}).get('basis') == 30.0)
    chk('UEBERGABE_ZAHL_V1 (S4): nach FREMD ist der Wunsch 40 die Basis -- anheben +20 -> 60, keine Hand (%s)' % e.get('grund'),
        hs4.z['input_number.test_h_wunsch']['state'] == '60.0' and (rahmen.json_lesen(os.path.join(os4, 'heizkurve', 'zustand.json'))[0].get('g_zahl') or {}).get('basis') == 40.0)
    # Herzschlag Zahl: Zeilen-Sperre
    hh, oh = welt(H, hk_welt(30.0))
    aph = absicht(hh, oh, {'heizkurve': ('anheben', {'stufe': 40}, None)})
    e, th = lauf(H, hh, oh, aph)
    hh.schlaf(40 * 60)
    motor(hh)
    a_ = json.load(open(aph))
    a_['stand'] = rahmen.iso(dt.datetime.fromtimestamp(hh.t, dt.timezone.utc))
    for z_ in a_['stellwege']['heizkurve']['zeilen']:
        z_['bis'] = rahmen.iso(dt.datetime.fromtimestamp(hh.t + 600, dt.timezone.utc))
    rahmen.atomar(aph, a_)
    e, _ = lauf(H, hh, oh, aph, teil=th)
    hh.schlaf(60)
    a_['stand'] = rahmen.iso(dt.datetime.fromtimestamp(hh.t, dt.timezone.utc))
    rahmen.atomar(aph, a_)
    e, _ = lauf(H, hh, oh, aph, teil=th)
    chk('HERZSCHLAG_V1 Zahl: Laufluecke -> zurueck auf die Basis, dieselbe Zeile hebt nicht wieder an (%s)' % [json.loads(x[3])['value'] for x in hh.log],
        [json.loads(x[3])['value'] for x in hh.log] == [70.0, 30.0])
    # Profil-Geraet (WP) stellt der Treiber in Bau 1 nie
    WPp = _geraet(D, 'waermepumpe')
    hw, ow = welt(WPp, {'switch.test_wp_kontakt': _w('off'), 'input_boolean.test_wp_aktiv': _w('on')})
    rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'sg_ready': {'scharf': True}}})
    e, _ = lauf(WPp, hw, ow, os.path.join(ow, 'keine.json'))
    chk('PROFIL_SPERRE_V1: WP (Profil) mit Steller ha_profil -> STOPP, nichts gesendet (%s)' % e['status'][:70], hw.log == [] and 'Profil' in e['status'])
    scharf_an()
    # --alle: Auswahl nur Steller ha_profil, ein Prozess
    hz = HaAttrappe(T0.timestamp())
    for e_, z_ in luefter_welt().items():
        hz.z[e_] = {'state': z_['state'], 'attributes': z_['attributes'], 'lc': _t(z_['last_changed']), 'lu': _t(z_['last_updated'])}
    for e_, z_ in hk_welt(30.0).items():
        hz.z[e_] = {'state': z_['state'], 'attributes': z_['attributes'], 'lc': _t(z_['last_changed']), 'lu': _t(z_['last_updated'])}
    for g_ in (L, H):
        for a_ in g_['ha_regel']:
            hz.setze(a_, 'off')
    oz = tempfile.mkdtemp(dir=tmp)
    motor(hz)

    class AnlAlle(Anl):
        def stellweg(self, n):
            r = Anl.stellweg(self, n)
            r['steller'] = 'ha_profil' if n == 'ding_luefter' else 'eigen'
            return r

        def geraete(self):
            return [L, H]
    zeilen = []
    schleife(hz, None, False, oz, os.path.join(oz, 'keine.json'), 60.0, None, True, zeilen.append, hz.uhr, hz.schlaf,
             lambda: dt.datetime.fromtimestamp(hz.t, dt.timezone.utc), AnlAlle())
    chk('--alle: nur das Geraet mit Steller ha_profil laeuft (Luefter) (%s)' % [x[26:80] for x in zeilen],
        any(' ding_luefter ' in x for x in zeilen) and not any(' heizkurve ' in x for x in zeilen))
    # EINMAL_OHNE_BEENDEN_V1: --alle --scharf --einmal stellt und beendet NICHT; ohne --einmal (--dauer) beendet es geordnet
    open(os.path.join(oz, 'ding_luefter', rahmen.MARKER), 'w').close()
    scharf_an()
    zeilen = []
    abs_ = []   # ABSENDER_V1: in wessen Namen jeder Dienst ging

    class _Fuer(object):
        def __init__(self, n):
            self.n = n

        def __getattr__(self, a):
            return getattr(hz, a)

        def dienst(self, *a):
            abs_.append((self.n, a[1]))
            return hz.dienst(*a)
    hz.fuer = _Fuer
    schleife(hz, None, True, oz, os.path.join(oz, 'keine.json'), 60.0, None, True, zeilen.append, hz.uhr, hz.schlaf,
             lambda: dt.datetime.fromtimestamp(hz.t, dt.timezone.utc), AnlAlle())
    chk('EINMAL_OHNE_BEENDEN_V1: --einmal --scharf: an gestellt, kein Beenden, bleibt an (%s)' % [x[2] for x in hz.log],
        [x[2] for x in hz.log] == ['turn_on'] and not any('BEENDET' in x for x in zeilen) and hz.z[S]['state'] == 'on')
    ks_ = kan(oz, 'ding_luefter').get('satz_werte') or {}
    chk('SATZ_WERT_V1: der Kanal traegt die eingestellten Werte des Geraets (%s)' % ks_, {'input_number.test_l_ziel_max', 'input_number.test_l_kreis_max'} <= set(ks_)
        and all(isinstance(x_.get('state'), (str, int, float)) for x_ in ks_.values()))
    zeilen = []
    hz.schlaf(60)
    motor(hz)
    schleife(hz, None, True, oz, os.path.join(oz, 'keine.json'), 60.0, 30.0, False, zeilen.append, hz.uhr, hz.schlaf,
             lambda: dt.datetime.fromtimestamp(hz.t, dt.timezone.utc), AnlAlle())
    chk('ohne --einmal (--dauer): geordnetes Beenden -> aus (%s)' % [x[2] for x in hz.log], hz.log[-1][2] == 'turn_off' and any('BEENDET' in x for x in zeilen))
    chk('ABSENDER_V1: jeder Dienst der Schleife (stellen und beenden) geht im Namen seines Stellwegs (%s)' % abs_, len(abs_) == len(hz.log) and abs_[0] == ('ding_luefter', 'turn_on')
        and abs_[-1] == ('ding_luefter', 'turn_off') and {x[0] for x in abs_} == {'ding_luefter'})
    del hz.fuer
    k_alt = kan(oz, 'ding_luefter')
    sg_ = {'ziel': {'e': {'soc': 'sensor.t_soc'}, 'w': {'bis': {'entity': 'input_number.t_a', 'vorgabe': 50}, 'tot': {'entity': 'input_number.t_tot', 'vorgabe': 15}, 'leer': {'entity': None, 'vorgabe': 45},
                    'fest': 5, 'weg': {'entity': 'input_number.t_weg', 'vorgabe': 1}}, 'fuehler': [{'entities': [{'entity': 'sensor.t_raum', 'soll': {'entity': 'input_number.t_soll', 'vorgabe': 23}}]}],
                    'basis_auto': {'entity': 'input_boolean.t_auto', 'op': '==', 'wert': 'on'}},
           'woraus': {'budget': {'max_kwh': {'entity': 'sensor.t_a2', 'attribut': 'max', 'vorgabe': 3}}, 'gern': {'wenn': [{'entity': 'sensor.t_x', 'op': '==', 'wert': 'an'}]}}, 'schutz': {'min_lauf_min': {'entity': 'input_number.t_c', 'vorgabe': 45}}}
    sz_ = dict((e_, {'state': v_, 'attributes': {'max': 8}}) for e_, v_ in (('input_number.t_a', '60.0'), ('input_number.t_tot', 'unavailable'), ('input_number.t_soll', '22'), ('input_boolean.t_auto', 'off'),
                                                                           ('sensor.t_a2', '1'), ('sensor.t_x', 'an'), ('sensor.t_raum', '20'), ('sensor.t_soc', '50'), ('input_number.t_c', '30.0')))
    sw_ = satz_werte(sg_, sz_)
    chk('SATZ_WERT_V1: Zahl, Attribut und der Schalter des Grundwerts; Unlesbares, Fehlendes, Fuehler und Bedingungen nicht (%s)' % sw_, sw_ == {
        'input_number.t_a': {'state': '60.0'}, 'input_number.t_soll': {'state': '22'}, 'input_boolean.t_auto': {'state': 'off'}, 'sensor.t_a2': {'attributes': {'max': 8}}, 'input_number.t_c': {'state': '30.0'}})
    chk('SATZ_WERT_V1: krumme Eingaben -> leer, wirft nie', satz_werte({}, {}) == {} and satz_werte(None, None) == {} and satz_werte({'ziel': [1, {'entity': 5, 'vorgabe': 1}], 'schutz': 'x'}, {}) == {})
    k_ = kanal_uebersprungen(oz, 'ding_luefter', 'UEBERSPRUNGEN: Zeitbudget 22 s des Laufs verbraucht', dt.datetime.fromtimestamp(hz.t + 5, dt.timezone.utc))
    k2_ = kan(oz, 'ding_luefter')
    chk('ZEITBUDGET_REIHE_V1 (S5): uebersprungen -> Kanal mit echtem Stand, Schutzfelder bleiben', k2_.get('status', '').startswith('UEBERSPRUNGEN')
        and k2_.get('stand') == rahmen.iso(dt.datetime.fromtimestamp(hz.t + 5, dt.timezone.utc)) and k2_.get('stellt_hier') == k_alt.get('stellt_hier'))
    chk('ZEITBUDGET_REIHE_V1 (S5): Reihenfolge nach Alter des letzten Kanals', _kanal_stand(oz, 'ding_luefter') > _kanal_stand(oz, 'heizkurve'))
    kp_ = os.path.join(oz, 'ding_luefter', 'kanal.json')
    kv_ = dict(kan(oz, 'ding_luefter'), satz_werte={'input_number.t': {'state': '7'}}, formel={'start': {'an': True, 'teile': {}}}, folge={'art': 'ein', 'schritt': 2}, meldung={'text': 'm', 'um': 'u'},
               zeuge={'gleich': True}, stand='2026-12-14T13:00:00+00:00')
    kv_.pop('werte_von', None)
    rahmen.atomar(kp_, kv_)
    kanal_uebersprungen(oz, 'ding_luefter', 'UEBERSPRUNGEN: x', dt.datetime.fromtimestamp(hz.t + 9, dt.timezone.utc))
    k3_ = kan(oz, 'ding_luefter')
    chk('UEBERSPRUNGEN_FELDER_V1: formel, folge, meldung, zeuge bleiben, werte_von = Stand des letzten echten Laufs (%s)' % k3_.get('werte_von'),
        k3_.get('formel') == kv_['formel'] and k3_.get('folge') == kv_['folge'] and k3_.get('meldung') == kv_['meldung'] and k3_.get('zeuge') == kv_['zeuge']
        and k3_.get('satz_werte') == kv_['satz_werte'] and k3_.get('werte_von') == '2026-12-14T13:00:00+00:00')
    kanal_uebersprungen(oz, 'ding_luefter', 'UEBERSPRUNGEN: y', dt.datetime.fromtimestamp(hz.t + 11, dt.timezone.utc))
    chk('UEBERSPRUNGEN_FELDER_V1: zweimal uebersprungen -> werte_von bleibt beim echten Lauf', kan(oz, 'ding_luefter').get('werte_von') == '2026-12-14T13:00:00+00:00')
    rahmen.atomar(kp_, dict(kan(oz, 'ding_luefter'), knopf=['button.t'], folgt=['number.t']))
    kanal_uebersprungen(oz, 'ding_luefter', 'UEBERSPRUNGEN: z', dt.datetime.fromtimestamp(hz.t + 12, dt.timezone.utc))
    chk('KNOPF_V1, WP_LEISTUNG_V1: der offene Knopf und die folgende Zahl bleiben im Kanal', kan(oz, 'ding_luefter').get('knopf') == ['button.t'] and kan(oz, 'ding_luefter').get('folgt') == ['number.t'])
    chk('ZP SOLL 3: die Reihenfolge zaehlt ein uebersprungenes Geraet ab seinem letzten echten Lauf', _kanal_stand(oz, 'ding_luefter') == _t('2026-12-14T13:00:00+00:00'))
    hzz = HaAttrappe(T0.timestamp())
    zeit, schritt_s = [0.0], [8.0]

    class Lahm(HaAttrappe):
        def zustand(self, eid):
            zeit[0] += schritt_s[0]
            return HaAttrappe.zustand(self, eid)
    hl = Lahm(T0.timestamp())
    hl.z = hz.z
    ol = tempfile.mkdtemp(dir=tmp)
    for n_, alt_s in (('ding_luefter', 60), ('heizkurve', 3600)):
        os.makedirs(os.path.join(ol, n_))
        rahmen.atomar(os.path.join(ol, n_, 'kanal.json'), {'stand': rahmen.iso(dt.datetime.fromtimestamp(hl.t - alt_s, dt.timezone.utc)), 'status': 'OK'})
    zl2 = []

    class AnlZwei(AnlAlle):
        def stellweg(self, n):
            r = Anl.stellweg(self, n)
            r['steller'] = 'ha_profil'
            return r
    schleife(hl, None, False, ol, os.path.join(ol, 'keine.json'), 60.0, None, True, zl2.append, lambda: hl.t + zeit[0], hl.schlaf,
             lambda: dt.datetime.fromtimestamp(hl.t, dt.timezone.utc), AnlZwei())
    ab2_, echt_ = [], (globals()['teil_neu'], globals()['geraet_lauf'])   # ABSENDER_V1: zwei Geraete in einem Lauf, jedes in seinem Namen

    class _Wer(object):
        def __init__(self, n):
            self.n = n
            self.fuer = _Wer
    globals()['teil_neu'] = lambda ha_, g_, n_, **k_: ab2_.append(('teil', n_, ha_.n)) or type('T_', (), {})()
    globals()['geraet_lauf'] = lambda g_, ha_, *a_: ab2_.append(('lauf', g_['stellweg'], ha_.n)) or {'stand': '', 'status': 'OK'}
    try:
        schleife(_Wer(None), None, False, tempfile.mkdtemp(dir=tmp), None, 60.0, None, True, [].append, hl.uhr, hl.schlaf, None, AnlZwei())
    finally:
        globals()['teil_neu'], globals()['geraet_lauf'] = echt_
    chk('ABSENDER_V1: zwei Geraete in einem Lauf, Teil und Lauf je im eigenen Namen (%s)' % ab2_, len(ab2_) == 4 and len({x[1] for x in ab2_}) == 2 and all(x[1] == x[2] for x in ab2_))
    chk('ZEITBUDGET_REIHE_V1: Budget verbraucht -> das zuletzt gelaufene (Luefter) UEBERSPRUNGEN mit Kanal, das aeltere (Heizkurve) lief (%s)' % [x[26:70] for x in zl2],
        any(' ding_luefter UEBERSPRUNGEN' in x for x in zl2) and not any(' heizkurve UEBERSPRUNGEN' in x for x in zl2)
        and kan(ol, 'ding_luefter').get('status', '').startswith('UEBERSPRUNGEN'))
    # Zeitbudget: das zweite Geraet bekommt nur den Rest (hoechstens GERAET_MAX_S)
    gesehen = {}
    alt_gt = globals()['GeraetTeil']

    class Spion(alt_gt):
        def lesen(self, zustand):
            gesehen[self.name] = self.max_s
            return alt_gt.lesen(self, zustand)
    globals()['GeraetTeil'] = Spion
    try:
        zeit[0], schritt_s[0] = 0.0, 3.0
        ol2 = tempfile.mkdtemp(dir=tmp)
        for n_, alt_s in (('ding_luefter', 60), ('heizkurve', 3600)):
            os.makedirs(os.path.join(ol2, n_))
            rahmen.atomar(os.path.join(ol2, n_, 'kanal.json'), {'stand': rahmen.iso(dt.datetime.fromtimestamp(hl.t - alt_s, dt.timezone.utc)), 'status': 'OK'})
        schleife(hl, None, False, ol2, os.path.join(ol2, 'keine.json'), 60.0, None, True, [].append, lambda: hl.t + zeit[0], hl.schlaf,
                 lambda: dt.datetime.fromtimestamp(hl.t, dt.timezone.utc), AnlZwei())
    finally:
        globals()['GeraetTeil'] = alt_gt
    chk('ZEITBUDGET: erstes Geraet hoechstens GERAET_MAX_S, das zweite nur den Rest des Laufs (%s)' % gesehen,
        gesehen.get('heizkurve') == GERAET_MAX_S and gesehen.get('ding_luefter') is not None and gesehen['ding_luefter'] < EINMAL_GESAMT_S - 5)
    # Not-Aus: das Umfeld (Reserve) sieht keine Absicht
    rahmen.atomar(os.path.join(mo, 'not_aus.json'), {'fassung': rahmen.NOT_AUS_FASSUNG, 'seit': rahmen.iso(T0), 'von': 'T'})
    apn = os.path.join(tmp, 'absicht_na.json')
    rahmen.atomar(apn, {'fassung': rahmen.ABSICHT_FASSUNG, 'stand': rahmen.iso(T0), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {}})
    chk('absicht_roh: Not-Aus -> keine Absicht fuer das Umfeld', absicht_roh(apn, T0) is None)
    os.remove(os.path.join(mo, 'not_aus.json'))
    chk('absicht_roh: ohne Not-Aus -> die Absicht', isinstance(absicht_roh(apn, T0), dict))
    chk('EINMAL_OHNE_BEENDEN_V1: Marke woertlich im Code (die App sucht sie)', 'EINMAL_OHNE_BEENDEN_V1' in open(os.path.abspath(__file__), encoding='ascii').read())
    _selbsttest_probe(chk, D, tmp, mo, welt, absicht, lauf, kan, motor, Anl)   # PROBE_V1


def _probe_datei(mo, h, sw, art, dauer_s=180.0, ab_s=0.0, **k):   # PROBE_V1 (Selbsttest): ein Auftrag wie motor.py ihn schreibt
    tt = dt.datetime.fromtimestamp(h.t + ab_s, dt.timezone.utc)
    e = dict({'art': art, 'stufe': None, 'delta': None, 'trotz_sperre': False, 'seit': rahmen.iso(tt),
              'bis': rahmen.iso(tt + dt.timedelta(seconds=dauer_s)), 'von': 'Test'}, **k)
    rahmen.atomar(os.path.join(mo, PROBE_DATEI), {'fassung': PROBE_FASSUNG, 'stellwege': {sw: e}})


def _probe_weg(mo):   # PROBE_V1 (Selbsttest)
    p = os.path.join(mo, PROBE_DATEI)
    if os.path.lexists(p):
        os.remove(p)


def _selbsttest_probe(chk, D, tmp, mo, welt, absicht, lauf, kan, motor, Anl):   # PROBE_V1: Schalter und Zahl (Vertrag PROBE_V1 par. 1, 3.1, 3.2)
    L, B, H = _geraet(D, 'luefter'), _geraet(D, 'bad_hk'), _geraet(D, 'haus')
    BO, BU, LK, HW = 'switch.test_b_oben', 'switch.test_b_unten', 'switch.test_l_kontakt', 'input_number.test_h_wunsch'

    def lp(g, h, o, ap=None, **k):
        motor(h)
        return lauf(g, h, o, ap or os.path.join(o, 'keine.json'), **k)

    def dn(h, ab=0):
        return [(x[2], json.loads(x[3]).get('entity_id')) for x in h.log[ab:]]

    def pk(o, n):
        return kan(o, n).get('probe') or {}
    # --- ohne probe.json: Feld probe null, sonst nichts anders
    _probe_weg(mo)
    h, o = welt(B, bad_welt())
    e, tl = lp(B, h, o)
    k = kan(o, 'ding_bad_hk')
    chk('PROBE ohne probe.json: Kanal traegt probe null, nichts gesendet (%s)' % e['status'][:50], 'probe' in k and k['probe'] is None and h.log == [])
    # --- Schalter: Probe an -> alle Kontakte an ueber den Schreibweg; Ende -> zurueck nach der Regel
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter', 180.0)
    e, tl = lp(B, h, o)
    k = kan(o, 'ding_bad_hk')
    chk('PROBE ZP SOLL 4: Status nennt die Probe statt des Normalzustands (%s)' % e['status'], e['status'] == 'OK: Probe -- oben on, unten on (laeuft)')
    chk('PROBE Schalter: ohne Absicht, Probe an -> beide Kontakte turn_on, phase laeuft (%s)' % k.get('probe'),
        sorted(dn(h)) == [('turn_on', BO), ('turn_on', BU)] and pk(o, 'ding_bad_hk').get('phase') == 'laeuft' and k.get('soll') == {'oben': 'on', 'unten': 'on'}
        and k.get('stellt_hier') == {BO: 'on', BU: 'on'} and k['probe'].get('art') == 'schalter' and k['probe'].get('trotz_sperre') is False)
    chk('PROBE Schalter: der Rahmen sieht sein Soll (Normalzustand), die Absicht-Datei bleibt unberuehrt', (k.get('absicht_soll') or {}).get('quelle') == 'Normalzustand'
        and not os.path.exists(os.path.join(o, 'keine.json')))
    h.schlaf(60)
    e, tl = lp(B, h, o, teil=tl)
    chk('PROBE Schalter: laeuft weiter, nichts neu gesendet', len(h.log) == 2 and pk(o, 'ding_bad_hk').get('phase') == 'laeuft')
    h.schlaf(150)
    e, tl = lp(B, h, o, teil=tl)
    chk('PROBE Schalter: Frist vorbei -> zurueck nach der Regel (beide turn_off), phase fertig (%s)' % pk(o, 'ding_bad_hk'),
        sorted(dn(h, 2)) == [('turn_off', BO), ('turn_off', BU)] and pk(o, 'ding_bad_hk').get('phase') == 'fertig')
    h.schlaf(60)
    e, tl = lp(B, h, o, teil=tl)
    chk('PROBE Schalter: abgelaufener Eintrag liegt noch -> fertig bleibt, nichts gesendet', len(h.log) == 4 and pk(o, 'ding_bad_hk').get('phase') == 'fertig')
    _probe_weg(mo)
    h.schlaf(60)
    e, tl = lp(B, h, o, teil=tl)
    z_ = rahmen.json_lesen(os.path.join(o, 'ding_bad_hk', 'zustand.json'))[0] or {}
    chk('PROBE Schalter: Eintrag weg -> probe null, Merker g_probe weg', kan(o, 'ding_bad_hk').get('probe') is None and 'g_probe' not in z_ and len(h.log) == 4)
    # --- Stufe 1: nur der erste Kontakt
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter', stufe=1)
    lp(B, h, o)
    chk('PROBE Schalter: stufe 1 -> nur der erste Kontakt an', dn(h) == [('turn_on', BO)] and kan(o, 'ding_bad_hk').get('soll') == {'oben': 'on', 'unten': 'off'})
    # --- Freigabe aus -> abgelehnt, nichts geschrieben
    h, o = welt(B, bad_welt(aktiv='off'))
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter')
    lp(B, h, o)
    chk('PROBE Schalter: Freigabe aus -> abgelehnt, nichts gesendet (%s)' % pk(o, 'ding_bad_hk'), h.log == [] and pk(o, 'ding_bad_hk').get('phase') == 'abgelehnt'
        and 'Freigabe aus' in str(pk(o, 'ding_bad_hk').get('grund')))
    # --- Sperre -> abgelehnt; mit trotz_sperre -> an
    h, o = welt(L, luefter_welt(pm=40.0))
    _probe_datei(mo, h, 'ding_luefter', 'schalter')
    lp(L, h, o)
    chk('PROBE Schalter: Sperre wahr -> abgelehnt (gesperrt), nichts gesendet (%s)' % pk(o, 'ding_luefter'), h.log == [] and pk(o, 'ding_luefter').get('phase') == 'abgelehnt'
        and 'gesperrt' in str(pk(o, 'ding_luefter').get('grund')))
    _probe_datei(mo, h, 'ding_luefter', 'schalter', trotz_sperre=True)
    e, _ = lp(L, h, o)
    chk('PROBE Schalter: trotz_sperre -> an, Grund nennt die Sperre, Kanal trotz_sperre true (%s)' % kan(o, 'ding_luefter').get('grund'),
        dn(h) == [('turn_on', LK)] and pk(o, 'ding_luefter').get('phase') == 'laeuft' and 'trotz Sperre' in str(kan(o, 'ding_luefter').get('grund'))
        and pk(o, 'ding_luefter').get('trotz_sperre') is True)
    # --- Zeitfenster entfaellt, Takt-Schutz gilt
    Bz = _geraet(D, 'bad_hk')
    Bz['schutz']['zeitfenster'] = [['00:00', '00:01']]
    h, o = welt(Bz, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter')
    lp(Bz, h, o)
    chk('PROBE Schalter: Zeitfenster entfaellt in der Probe -> an', len(h.log) == 2 and pk(o, 'ding_bad_hk').get('phase') == 'laeuft')
    Bp = _geraet(D, 'bad_hk')
    Bp['schutz']['pause_min'] = 30
    h, o = welt(Bp, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter')
    lp(Bp, h, o)
    chk('PROBE Schalter: Mindestpause gilt -> abgelehnt mit Mindestpause, nichts gesendet (%s)' % pk(o, 'ding_bad_hk').get('grund'),
        h.log == [] and pk(o, 'ding_bad_hk').get('phase') == 'abgelehnt' and 'Mindestpause' in str(pk(o, 'ding_bad_hk').get('grund')))
    chk('KLARTEXT_PROBE_V1: abgelehnte Probe (Pause 30 min) -> Grund beginnt mit Probe abgelehnt, nie Probe: Stufe (%s)' % kan(o, 'ding_bad_hk').get('grund'),
        str(kan(o, 'ding_bad_hk').get('grund')).startswith('Probe abgelehnt -- ') and 'Probe: Stufe' not in str(kan(o, 'ding_bad_hk').get('grund')))
    # --- PROBE_PAUSE_V1: Pause endet <= 10 min voraus -> wartet, schaltet nach der Pause, Frist um die Wartezeit verschoben
    Bw = _geraet(D, 'bad_hk')
    Bw['schutz']['pause_min'] = 5
    h, o = welt(Bw, bad_welt())
    zw_ = {'g_kontakte': {'oben': {'aus_seit': h.t - 60.0}, 'unten': {'aus_seit': h.t - 60.0}}}
    os.makedirs(os.path.join(o, 'ding_bad_hk'), exist_ok=True)
    rahmen.atomar(os.path.join(o, 'ding_bad_hk', 'zustand.json'), zw_)
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter', 180.0)
    e, tl = lp(Bw, h, o)
    k = kan(o, 'ding_bad_hk')
    z_ = rahmen.json_lesen(os.path.join(o, 'ding_bad_hk', 'zustand.json'))[0] or {}
    chk('PROBE_PAUSE_V1: Pause endet in 4 min -> phase wartet, Grund Probe wartet -- Pause bis, warten_bis, nichts gesendet, Merker (%s / %s)' % (k.get('probe'), k.get('grund')),
        h.log == [] and pk(o, 'ding_bad_hk').get('phase') == 'wartet' and str(k.get('grund')).startswith('Probe wartet -- Pause bis ')
        and pk(o, 'ding_bad_hk').get('warten_bis') and isinstance(z_.get('g_probe_warte'), dict))
    h.schlaf(150)
    e, tl = lp(Bw, h, o, teil=tl)
    chk('PROBE_PAUSE_V1: weiter in der Pause -> wartet, Frist verschoben (bis_wirksam), nichts gesendet (%s)' % pk(o, 'ding_bad_hk'),
        h.log == [] and pk(o, 'ding_bad_hk').get('phase') == 'wartet' and pk(o, 'ding_bad_hk').get('bis_wirksam'))
    h.schlaf(120)
    e, tl = lp(Bw, h, o, teil=tl)
    chk('PROBE_PAUSE_V1: Pause vorbei, urspruengliche Frist (3 min) vorbei -> die Probe schaltet trotzdem an (laeuft) (%s)' % pk(o, 'ding_bad_hk'),
        sorted(dn(h)) == [('turn_on', 'switch.test_b_oben'), ('turn_on', 'switch.test_b_unten')] and pk(o, 'ding_bad_hk').get('phase') == 'laeuft')
    h.schlaf(240)
    e, tl = lp(Bw, h, o, teil=tl)
    chk('PROBE_PAUSE_V1: wirksame Frist (Pausenende + 3 min) vorbei -> endet/fertig, kein laeuft mehr (%s)' % pk(o, 'ding_bad_hk'),
        pk(o, 'ding_bad_hk').get('phase') in ('endet', 'fertig'))
    _probe_weg(mo)
    h.schlaf(60)
    e, tl = lp(Bw, h, o, teil=tl)
    z_ = rahmen.json_lesen(os.path.join(o, 'ding_bad_hk', 'zustand.json'))[0] or {}
    chk('PROBE_PAUSE_V1: Eintrag weg -> Merker g_probe_warte weg', 'g_probe_warte' not in z_)
    # --- PROBE_PAUSE_V1 Grenze: Pause endet in 11 min -> abgelehnt wie V5
    Bx = _geraet(D, 'bad_hk')
    Bx['schutz']['pause_min'] = 12
    h, o = welt(Bx, bad_welt())
    os.makedirs(os.path.join(o, 'ding_bad_hk'), exist_ok=True)
    rahmen.atomar(os.path.join(o, 'ding_bad_hk', 'zustand.json'), {'g_kontakte': {'oben': {'aus_seit': h.t - 60.0}, 'unten': {'aus_seit': h.t - 60.0}}})
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter', 180.0)
    lp(Bx, h, o)
    chk('PROBE_PAUSE_V1: Pause endet in 11 min (> 10) -> abgelehnt, Grund Probe abgelehnt -- ... Mindestpause (%s)' % kan(o, 'ding_bad_hk').get('grund'),
        h.log == [] and pk(o, 'ding_bad_hk').get('phase') == 'abgelehnt' and str(kan(o, 'ding_bad_hk').get('grund')).startswith('Probe abgelehnt -- ')
        and 'Mindestpause' in str(kan(o, 'ding_bad_hk').get('grund')))
    # --- PROBE_PAUSE_V1 rein: probe_warte_frist
    P_ = {'seit': 'a', 'bis': 'b', 'seit_t': 1000.0, 'bis_t': 1180.0, 'aktiv': False}
    probe_warte_frist(P_, {'g_probe_warte': {'seit': 'a', 'bis': 'b', 'auf': 1300.0}}, 1200.0)
    chk('PROBE_PAUSE_V1 rein: Frist = Pausenende + Dauer (1480), aktiv neu', P_['bis_t'] == 1480.0 and P_['aktiv'] is True and P_.get('bis_wirksam'))
    P_ = {'seit': 'a', 'bis': 'b', 'seit_t': 1000.0, 'bis_t': 1180.0, 'aktiv': False}
    probe_warte_frist(P_, {'g_probe_warte': {'seit': 'a', 'bis': 'x', 'auf': 1300.0}}, 1200.0)
    chk('PROBE_PAUSE_V1 rein: Merker eines anderen Auftrags -> Frist unveraendert', P_['bis_t'] == 1180.0 and P_['aktiv'] is False and 'bis_wirksam' not in P_)
    P_ = {'seit': 'a', 'bis': 'b', 'seit_t': 1000.0, 'bis_t': 1180.0, 'aktiv': True}
    probe_warte_frist(P_, {'g_probe_warte': {'seit': 'a', 'bis': 'b', 'auf': 99999.0}}, 1100.0)
    chk('PROBE_PAUSE_V1 rein: Frist nie mehr als 10 min + Dauer nach seit (1780)', P_['bis_t'] == 1780.0)
    # --- nicht scharf / Marker fehlt / Steller / FREMD -> abgelehnt ohne Schreiben
    for wie, kw, mk in (('Aufruf ohne --scharf', {'scharf': False}, True), ('Marker fehlt', {}, False), ('Steller', {'anl': Anl(steller='eigen')}, True),
                        ('nicht scharf', {'anl': Anl(ns={'ding_bad_hk': 'Test'})}, True)):
        h, o = welt(B, bad_welt(), marker=mk)
        _probe_datei(mo, h, 'ding_bad_hk', 'schalter')
        e, _ = lp(B, h, o, **kw)
        chk('PROBE nicht stellbar (%s) -> abgelehnt, nichts gesendet (%s)' % (wie, pk(o, 'ding_bad_hk').get('grund')), h.log == []
            and pk(o, 'ding_bad_hk').get('phase') == 'abgelehnt' and str(pk(o, 'ding_bad_hk').get('grund')).startswith('der Treiber darf nicht stellen'))
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter')
    rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'ding_bad_hk': {'scharf': False, 'seit': rahmen.iso(T0), 'von': 'T'}}})
    lp(B, h, o)
    chk('PROBE scharf.json Eintrag false -> abgelehnt, nichts gesendet', h.log == [] and pk(o, 'ding_bad_hk').get('phase') == 'abgelehnt'
        and 'nicht scharf' in str(pk(o, 'ding_bad_hk').get('grund')))
    h, o = welt(B, bad_welt())
    h.setze('automation.test_b_regel', 'on')
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter')
    e, _ = lp(B, h, o)
    chk('PROBE FREMD (HA-Regel an) -> abgelehnt, nichts gesendet; wuerde nach der Regel (%s)' % e['status'][:60], h.log == []
        and pk(o, 'ding_bad_hk').get('phase') == 'abgelehnt' and 'FREMD' in str(pk(o, 'ding_bad_hk').get('grund')) and kan(o, 'ding_bad_hk').get('stufe') == 0)
    # --- probe.json kaputt / fremd / zu lang / Verweis / Art passt nicht / abgelaufen
    for wie, roh in (('kaputt', b'{kaputt'), ('fremde Fassung', json.dumps({'fassung': 'PROBE_V0', 'stellwege': {}}).encode()),
                     ('zu gross', b' ' * (rahmen.SPERRE_MAX_BYTES + 10) + b'{}')):
        h, o = welt(B, bad_welt())
        with open(os.path.join(mo, PROBE_DATEI), 'wb') as f_:
            f_.write(roh)
        e, _ = lp(B, h, o)
        chk('PROBE probe.json %s -> keine Probe (null), Meldung im Kanal, nichts gesendet' % wie, h.log == [] and kan(o, 'ding_bad_hk').get('probe') is None
            and any(str(m).startswith('PROBE: probe.json') for m in kan(o, 'ding_bad_hk').get('meldungen') or []))
    _probe_weg(mo)
    h, o = welt(B, bad_welt())
    ziel_ = os.path.join(tmp, 'probe_ziel.json')
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter')
    os.replace(os.path.join(mo, PROBE_DATEI), ziel_)
    os.symlink(ziel_, os.path.join(mo, PROBE_DATEI))
    lp(B, h, o)
    chk('PROBE probe.json als Verweis -> keine Probe, nichts gesendet', h.log == [] and kan(o, 'ding_bad_hk').get('probe') is None)
    _probe_weg(mo)
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter', dauer_s=2 * 3600.0)
    lp(B, h, o)
    chk('PROBE Frist laenger als 60 min -> keine Probe, nichts gesendet', h.log == [] and kan(o, 'ding_bad_hk').get('probe') is None)
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'zahl')
    lp(B, h, o)
    chk('PROBE Art passt nicht (zahl am Schalter) -> abgelehnt, nichts gesendet', h.log == [] and pk(o, 'ding_bad_hk').get('phase') == 'abgelehnt'
        and str(pk(o, 'ding_bad_hk').get('grund')).startswith('Art zahl passt nicht'))
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter', stufe=3)
    lp(B, h, o)
    chk('PROBE stufe 3 bei 2 Kontakten -> abgelehnt, nichts gesendet', h.log == [] and pk(o, 'ding_bad_hk').get('phase') == 'abgelehnt')
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter', dauer_s=180.0, ab_s=-400.0)
    lp(B, h, o)
    chk('PROBE abgelaufener Eintrag -> nichts gesendet, phase fertig (nicht gestellt)', h.log == [] and pk(o, 'ding_bad_hk').get('phase') == 'fertig')
    _probe_datei(mo, h, 'ding_luefter', 'schalter')
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_luefter', 'schalter')
    lp(B, h, o)
    chk('PROBE Eintrag eines anderen Stellwegs -> probe null, nichts gesendet', h.log == [] and kan(o, 'ding_bad_hk').get('probe') is None)
    # --- Motor-Stopp: die Probe stellt nicht (nur der Normalzustand)
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter')
    motor(h, laeuft=False)
    lauf(B, h, o, os.path.join(o, 'keine.json'))
    chk('PROBE Motor-Stopp -> abgelehnt, nichts gesendet (%s)' % pk(o, 'ding_bad_hk').get('grund'), h.log == [] and pk(o, 'ding_bad_hk').get('phase') == 'abgelehnt')
    # --- Stellweg fehlt in der guten Absicht (die Kette endet vor der Entscheidung): Auskunft wuerde nach der Regel, ohne Probe
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter')
    lp(B, h, o, absicht(h, o, {'ding_bad_hk': ('halten', {}, None)}))
    chk('PROBE Kette endet vor der Entscheidung (Wort abgelehnt): wuerde nach der Regel (aus), phase abgelehnt, nichts gesendet (%s)' % kan(o, 'ding_bad_hk').get('soll'),
        h.log == [] and kan(o, 'ding_bad_hk').get('soll') == {'oben': 'off', 'unten': 'off'} and pk(o, 'ding_bad_hk').get('phase') == 'abgelehnt')
    # --- uebersprungen: das Feld probe bleibt aus dem letzten Kanal
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter')
    lp(B, h, o)
    k_ = kanal_uebersprungen(o, 'ding_bad_hk', 'UEBERSPRUNGEN: Test', T0)
    chk('PROBE kanal_uebersprungen: probe bleibt aus dem letzten Kanal', (k_.get('probe') or {}).get('phase') == 'laeuft')
    # --- Herzschlag: Laufluecke in der Probe -> Normalzustand, dieselbe Probe stellt danach nicht wieder (Zeilen-Sperre je Auftrag)
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter', 900.0)
    e, tl = lp(B, h, o)
    h.schlaf(400)
    e, tl = lp(B, h, o, teil=tl)
    chk('PROBE Herzschlag: Laufluecke ueber ablauf_s -> zurueck auf aus', sorted(dn(h, 2)) == [('turn_off', BO), ('turn_off', BU)])
    h.schlaf(60)
    e, tl = lp(B, h, o, teil=tl)
    chk('PROBE Herzschlag: dieselbe Probe stellt danach nicht wieder (%s)' % pk(o, 'ding_bad_hk').get('grund'), len(h.log) == 4 and pk(o, 'ding_bad_hk').get('phase') == 'abgelehnt')
    # --- Probe frueh geloescht -> der naechste Lauf rechnet nach der Regel
    h, o = welt(B, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter')
    e, tl = lp(B, h, o)
    _probe_weg(mo)
    h.schlaf(60)
    e, tl = lp(B, h, o, teil=tl)
    chk('PROBE Eintrag geloescht -> zurueck nach der Regel (turn_off), phase fertig (%s)' % kan(o, 'ding_bad_hk').get('probe'),
        sorted(dn(h, 2)) == [('turn_off', BO), ('turn_off', BU)] and pk(o, 'ding_bad_hk').get('phase') == 'fertig')
    h.schlaf(60)
    lp(B, h, o, teil=tl)
    chk('PROBE Eintrag geloescht: danach probe null', kan(o, 'ding_bad_hk').get('probe') is None and len(h.log) == 4)
    # --- Mindestlauf haelt am Ende: phase endet
    Bm = _geraet(D, 'bad_hk')
    Bm['schutz']['min_lauf_min'] = 10
    h, o = welt(Bm, bad_welt())
    _probe_datei(mo, h, 'ding_bad_hk', 'schalter', 120.0)
    e, tl = lp(Bm, h, o)
    h.schlaf(180)
    e, tl = lp(Bm, h, o, teil=tl)
    chk('PROBE Ende im Mindestlauf -> phase endet, nichts gesendet (%s)' % pk(o, 'ding_bad_hk'), len(h.log) == 2 and pk(o, 'ding_bad_hk').get('phase') == 'endet')
    h.schlaf(600)
    lp(Bm, h, o, teil=tl)
    chk('PROBE nach dem Mindestlauf -> zurueck (turn_off), phase fertig', sorted(dn(h, 2)) == [('turn_off', BO), ('turn_off', BU)] and pk(o, 'ding_bad_hk').get('phase') == 'fertig')
    # --- Zahl: Basis + delta, Ende -> Basis
    h, o = welt(H, hk_welt(30.0))

    def stepper(eid, neu):
        if eid == HW:
            h.setze('number.test_h_bestaetigt', neu)
    h.nach_dienst = stepper
    _probe_datei(mo, h, 'heizkurve', 'zahl', 240.0)
    e, tl = lp(H, h, o)
    ab_ = rahmen.json_lesen(os.path.join(o, 'heizkurve', BASIS_DATEI))[0] or {}
    chk('PROBE Zahl: Basis 30 + 10 -> set_value 40, Basis in basis.json, phase laeuft (%s)' % pk(o, 'heizkurve'),
        [json.loads(x[3]).get('value') for x in h.log] == [40.0] and ab_.get('basis') == 30.0 and pk(o, 'heizkurve').get('phase') == 'laeuft'
        and kan(o, 'heizkurve').get('basis') == {HW: 30.0})
    h.schlaf(300)
    e, tl = lp(H, h, o, teil=tl)
    chk('PROBE Zahl: Frist vorbei -> zurueck auf die Basis 30, phase endet bis zur Bestaetigung (%s)' % pk(o, 'heizkurve'),
        [json.loads(x[3]).get('value') for x in h.log] == [40.0, 30.0] and pk(o, 'heizkurve').get('phase') == 'endet')
    h.schlaf(60)
    e, tl = lp(H, h, o, teil=tl)
    chk('PROBE Zahl: bestaetigt -> phase fertig, Basis vergessen, nichts mehr gesendet', len(h.log) == 2 and pk(o, 'heizkurve').get('phase') == 'fertig'
        and not os.path.exists(os.path.join(o, 'heizkurve', BASIS_DATEI)))
    h, o = welt(H, hk_welt(95.0))
    _probe_datei(mo, h, 'heizkurve', 'zahl', delta=10)
    lp(H, h, o)
    chk('PROBE Zahl: Basis 95 + 10 ausserhalb -> Basis - 10 = 85', [json.loads(x[3]).get('value') for x in h.log] == [85.0])
    h, o = welt(H, hk_welt(-20.0))
    _probe_datei(mo, h, 'heizkurve', 'zahl', delta=-30)
    lp(H, h, o)
    chk('PROBE Zahl: delta -30 -> -50', [json.loads(x[3]).get('value') for x in h.log] == [-50.0])
    Hk = _geraet(D, 'haus')
    Hk['schalten']['bereich'] = [0, 8]
    E_ = entscheide(Hk, hk_welt(5.0), {'ab': None, 'bis': None, 'wort': 'probe', 'zusatz': {'delta': 10}, 'grund': 'P', 'stellweg_zusatz': {}}, {}, T0)
    chk('PROBE Zahl (Regel): Bereich 0..8, Basis 5 + 10 und 5 - 10 ausserhalb -> geklemmt auf 0 (%s)' % E_['soll'], E_['soll'] == {'wert': 0.0} and E_['stufe'] == 1)
    E_ = entscheide(Hk, hk_welt(5.0), {'ab': None, 'bis': None, 'wort': 'probe', 'zusatz': {'delta': None}, 'grund': 'P', 'stellweg_zusatz': {}},
                    {'g_zahl': {'hand': 'Test-Hand'}}, T0)
    chk('PROBE Zahl (Regel): Hand -> abgelehnt, der Wert bleibt', E_['soll'] == {'wert': 5.0} and (E_['teile'].get('probe') or {}).get('phase') == 'abgelehnt')
    h, o = welt(H, hk_welt(30.0))
    _probe_datei(mo, h, 'heizkurve', 'zahl')
    lp(H, h, o, scharf=False)
    chk('PROBE Zahl nicht scharf -> abgelehnt, nichts gesendet', h.log == [] and pk(o, 'heizkurve').get('phase') == 'abgelehnt')
    # --- Rueckweg PROBE = False: Probe wirkungslos, Kanal ohne Feld probe, sonst gleich
    h1, o1 = welt(B, bad_welt())
    _probe_weg(mo)
    lp(B, h1, o1)
    k1 = kan(o1, 'ding_bad_hk')
    globals()['PROBE'] = False
    try:
        h2, o2 = welt(B, bad_welt())
        _probe_datei(mo, h2, 'ding_bad_hk', 'schalter')
        lp(B, h2, o2)
        k2 = kan(o2, 'ding_bad_hk')
    finally:
        globals()['PROBE'] = True
    _probe_weg(mo)
    k1.pop('probe', None)
    chk('PROBE = False: probe.json wirkungslos, Kanal ohne Feld probe, sonst gleich dem Lauf ohne Datei', h2.log == [] and 'probe' not in k2
        and json.dumps(k1, sort_keys=True) == json.dumps(k2, sort_keys=True))


def _hg_testgeraet():   # EINMAL_V1 + NORMAL_AN_V1: ein Haushaltsgeraet am Stecker mit modus start_planen (neutrale Entities)
    return {'fassung': 'GERAET_V2', 'id': 'hg', 'stellweg': 'ding_hg', 'name': 'Test-Waschmaschine', 'vorlage': 'haushaltsgeraet_stecker', 'ha_regel': [],
            'ha_regel_ids': [], 'rang': 60,
            'schalten': {'art': 'schalter', 'kontakte': [{'id': 'stecker', 'entity': 'switch.test_hg', 'ziel': None}], 'normal': 'an', 'profil': None},
            'leistung': {'art': 'fest', 'w': 2000, 'messung': 'sensor.test_hg_w'},
            'ziel': {'art': 'einmal', 'modus': 'start_planen', 'fertig_bis': '18:00', 'dauer_min': 120, 'kwh': 1.0, 'fertig_w': 5, 'fertig_min': 5},
            'woraus': {'noetig': {'immer': False, 'ohne_plan': False}, 'gern': {'absicht': True, 'wenn': [], 'ueberschuss': None}, 'budget': None},
            'schutz': {'min_lauf_min': 0, 'pause_min': 0, 'starts_tag': None, 'zeitfenster': None, 'freigabe': None, 'sperren': [], 'hand_min': 60,
                       'frische_min': 15, 'fremd_aus': [], 'ablauf_s': 600}}


def _ls_testgeraet(entity='number.test_hs', **k):   # LEISTUNG_V1 (Selbsttest): stufenloser Heizstab 9 kW, neutrale Entities
    g = {'fassung': 'GERAET_V1', 'id': 'hs', 'stellweg': 'ding_hs', 'name': 'Test-Heizstab', 'rang': 50, 'vorlage': 'heizstab_ww', 'ha_regel': [], 'ha_regel_ids': [],
         'schalten': {'art': 'leistung', 'entity': entity, 'einheit': None, 'min_w': 0, 'schritt_w': 50, 'abstand_w': 100, 'wiederholen_s': 60, 'normal': 'aus', 'ziel': 'sp',
                      'profil': None},
         'leistung': {'art': 'stufenlos', 'w': 9000, 'messung': 'sensor.test_hs_w'},
         'ziel': {'art': 'temperatur_halten', 'fuehler': [{'id': 'sp', 'entities': ['sensor.test_hs_t'], 'wahl': 'erster', 'bereich': [0, 95]}], 'soll': 70, 'hysterese_k': 3},
         'woraus': {'noetig': {'immer': False, 'ohne_plan': False}, 'budget': None,
                    'gern': {'absicht': True, 'wenn': [], 'ueberschuss': {'ein_w': [500], 'aus_w': [200], 'netz_w': None, 'glaetten_min': 3, 'reserve': 0, 'bezug_zaehlt': True}}},
         'schutz': {'min_lauf_min': 0, 'pause_min': 0, 'starts_tag': None, 'zeitfenster': None, 'freigabe': None, 'sperren': [], 'hand_min': 60,
                    'frische_min': 15, 'fremd_aus': [], 'ablauf_s': 300}}
    g.update(k)
    return g


def _selbsttest_angesagt(chk, D, tmp, mo):   # GERAET_ANGESAGT_V1 (P1-C29)
    class Anl(object):
        def stellweg(self, n):
            return {'name': n, 'platz': None, 'steller': 'ha_profil', 'normal': {'wort': 'aus' if n.startswith('ding_') else 'normal', 'zusatz': {}, 'text': 'n'}, 'schutz': []}

        def nicht_scharf(self):
            return {}

        def ent(self, k):
            return {'netz.w': 'sensor.test_netz_w'}[k]

        def faktor(self, k):
            return 1

    class Welt(object):
        """ein Geraet, Minute fuer Minute; die Integration fragt (waechter.json) mit dem Abstand ab_s vor dem Lauf, None = nie"""

        def __init__(self, g, W):
            self.g, self.n = g, g.get('stellweg') or 'ding_%s' % g['id']
            self.h, self.o, self.ab_s, self.teil = HaAttrappe(T0.timestamp()), tempfile.mkdtemp(dir=tmp), 20, None
            rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {self.n: {'scharf': True, 'seit': rahmen.iso(T0), 'von': 'T'}}})
            for e, z in W.items():
                self.h.setze(e, z) if not isinstance(z, dict) else self.h.setze(e, z['state'], **z['attributes'])
            for a in g.get('ha_regel') or []:
                self.h.setze(a, 'off', id=(g.get('ha_regel_ids') or ['x'])[0])
            os.makedirs(os.path.join(self.o, self.n))
            open(os.path.join(self.o, self.n, rahmen.MARKER), 'w').close()

        def lauf(self, wort, zusatz=None, minuten=1):
            for _ in range(minuten):
                self.h.schlaf(60)
                tt = dt.datetime.fromtimestamp(self.h.t, dt.timezone.utc)
                os.makedirs(os.path.join(mo, 'lauf'), exist_ok=True)
                rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'status': 'OK', 'um': rahmen.iso(tt)})
                if self.ab_s is not None:
                    rahmen.atomar(os.path.join(self.o, 'waechter.json'), {'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen.iso(tt - dt.timedelta(seconds=self.ab_s))})
                p = os.path.join(self.o, 'absicht.json')
                rahmen.atomar(p, {'fassung': rahmen.ABSICHT_FASSUNG, 'stand': rahmen.iso(tt), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {self.n: {'platz': None, 'status': 'OK', 'zeilen': [
                    {'ab': rahmen.iso(tt - dt.timedelta(minutes=1)), 'bis': rahmen.iso(tt + dt.timedelta(minutes=29)), 'wort': wort, 'zusatz': zusatz or {}, 'grund': 'Test'}]}}})
                self.teil = self.teil or teil_neu(self.h, self.g, self.n, uhr=self.h.uhr, schlaf=self.h.schlaf, mono=self.h.uhr)
                self.e = geraet_lauf(self.g, self.h, True, self.o, p, tt, Anl(), None, self.teil)
                self.k = rahmen.json_lesen(os.path.join(self.o, self.n, 'kanal.json'))[0] or {}
            return [json.loads(x[3]).get('value', json.loads(x[3]).get('operation_mode', x[2])) for x in self.h.log]
    B, H = _geraet(D, 'bad_hk'), _geraet(D, 'haus')
    ls, ba = _ls_testgeraet(), _ba_testgeraet()
    ueber = {'sensor.test_netz_w': -5000.0}
    ls_w = dict(ueber, **{'number.test_hs': {'state': 0.0, 'attributes': {'unit_of_measurement': 'W', 'min': 0, 'max': 9000, 'step': 1}}, 'sensor.test_hs_t': 50.0, 'sensor.test_hs_w': 0.0})
    ba_w = dict(ueber, **{ba['schalten']['entity']: {'state': 'off', 'attributes': {'operation_list': ['off', 'heat_pump', 'electric', 'high_demand']}}, 'sensor.test_ww_w': 0.0, 'sensor.test_ww_t': 40.0})
    hw = dict((e, {'state': z['state'], 'attributes': z['attributes']}) for e, z in hk_welt(30.0).items())
    HK = H['schalten']['entity']
    for name, g, W, an, zus, aus, wert, basis in (('stufenlose Leistung', ls, ls_w, 'gern', None, 'aus', 4900.0, 0.0), ('Betriebsart', ba, ba_w, 'gern', None, 'aus', 'electric', None),
                                                  ('Zahl', H, hw, 'anheben', {'stufe': 40}, 'normal', 70.0, 30.0)):
        w, E = Welt(g, W), g['schalten']['entity']
        r = [w.lauf(an, zus), w.k.get('stellt_hier'), w.k.get('stufe'), w.k.get('grund'), w.e['status'][:3]]
        chk('GA1 %s: der erste Lauf sagt nur an, der Kanal nennt schon den Wert, die Stufe bleibt 0 (%s)' % (name, r), r == [[], {E: wert}, 0, ANSAGE_GRUND, 'OK:'])
        chk('GA2 %s: der Grundwert fuer den Rueckweg steht dabei (%s)' % (name, w.k.get('basis')), (w.k.get('basis') or {}).get(E) == basis)
        r = [w.lauf(an, zus), w.k.get('stellt_hier'), w.k.get('grund') != ANSAGE_GRUND, w.k.get('stufe') > 0]
        chk('GA3 %s: die Integration hat danach gefragt -> gestellt (%s)' % (name, r), r == [[wert], {E: wert}, True, True])
        n = len(w.lauf(an, zus))
        w.lauf(aus)
        chk('GA4 %s: zurueck sofort (%s)' % (name, w.h.log[n:]), len(w.h.log) == n + 1 and w.k.get('stellt_hier') == {})
        r = [len(w.lauf(an, zus)) - n, w.k.get('stellt_hier')]
        chk('GA5 %s: das naechste Einschalten wird wieder angesagt (%s)' % (name, r), r == [1, {E: wert}])
    # Schalter mit zwei Kontakten, die Integration in verschiedenen Lagen
    bw = dict((e, {'state': z['state'], 'attributes': z['attributes']}) for e, z in bad_welt().items())
    w = Welt(B, bw)
    r = [w.lauf('vorladen'), w.k.get('stellt_hier'), w.lauf('vorladen'), w.k.get('stellt_hier')]
    chk('GA6 Schalter: angesagt, dann alle Kontakte an (%s)' % r, r[0] == [] and r[1] and r[2] == ['turn_on'] * len(r[1]) and r[1] == r[3])
    alle = r[1]
    w.lauf('vorladen', minuten=20)
    n = len(w.h.log)
    w.lauf('aus')
    r = [x[2] for x in w.h.log[n:]]
    chk('GA6b Schalter: aus geht sofort hinaus, ohne Ansage (%s, %s)' % (r, w.k.get('grund')), r == ['turn_off'] * len(alle) and w.k.get('stellt_hier') == {})
    w = Welt(B, bw)
    w.ab_s = None
    r = [w.lauf('vorladen'), w.k.get('stellt_hier')]
    chk('GA7 fragt keine Integration, wartet auch niemand (%s)' % r, r == [['turn_on'] * len(alle), alle])
    w = Welt(B, bw)
    w.ab_s = 90
    r = [len(w.lauf('vorladen')) for _ in range(4)]
    chk('GA8 die Frage muss juenger sein als die Ansage: Frage 90 s vor dem Lauf -> erst nach zwei Minuten (%s)' % r, r == [0, 0, len(alle), len(alle)])
    w = Welt(B, bw)
    w.ab_s = 50
    r = [len(w.lauf('vorladen')) for _ in range(3)]
    chk('GA9 zehn Sekunden nach der Ansage gefragt: da lag der Bericht vielleicht noch nicht (%s)' % r, r == [0, 0, len(alle)])
    w = Welt(B, bw)
    w.lauf('vorladen')
    w.lauf('aus')
    r = [w.k.get('stellt_hier'), len(w.lauf('vorladen')), len(w.lauf('vorladen'))]
    chk('GA10 will der Plan eine Minute lang nicht, steht es auch nicht im Bericht: neu ansagen (%s)' % r, r == [{}, 0, len(alle)])
    w = Welt(B, bw)
    w.lauf('vorladen')
    w.h.schlaf(240)
    r = [len(w.lauf('vorladen')), len(w.lauf('vorladen'))]
    chk('GA11 lief der Treiber vier Minuten nicht, gilt die Ansage nicht mehr (%s)' % r, r == [0, len(alle)])
    w = Welt(B, bw)
    r = [len(w.lauf('aus' if i % 2 else 'vorladen')) for i in range(8)]
    chk('GA14 faellt jeder zweite Lauf aus, startet das Geraet trotzdem nach hoechstens fuenf Minuten (%s)' % r, 0 < sum(1 for x in r[:7:2] if x) and r[0] == 0)
    w = Welt(B, bw)
    w.lauf('vorladen')
    echt = w.h.dienst
    w.h.dienst = lambda dom, dn_, daten: w.h.log.append((w.h.t, dom, dn_, json.dumps(daten)))   # HA nimmt an, das Geraet meldet noch nichts
    w.lauf('vorladen')
    chk('GA12 gesendet, noch nicht bestaetigt: der Schutz kennt den Wert trotzdem (%s %s)' % (w.e['status'][:40], w.k.get('stellt_hier')), w.e['status'].startswith('FEHLER') and w.k.get('stellt_hier') == alle and w.h.log)
    w.h.dienst = echt
    w = Welt(H, hw)
    r = [w.lauf('anheben', {'stufe': 10 + i % 2}) for i in range(8)]
    chk('GA13 aendert sich der Wert jede Minute, wartet die Zahl hoechstens fuenf Minuten (%s)' % [len(x) for x in r], [len(x) for x in r][:6] == [0, 0, 0, 0, 0, 1])
    # WERT_ANGESAGT_V1: ein anderer Wert, waehrend das Geraet schon auf einem Wert von uns steht
    def stand(w):
        return [w.k.get('stellt_hier'), w.k.get('angesagt'), w.k.get('basis'), w.k.get('grund') == ANSAGE_WERT]
    w = Welt(H, hw)
    w.lauf('anheben', {'stufe': 10}, 2)
    n = len(w.h.log)
    r = [len(w.lauf('anheben', {'stufe': 40})) - n] + stand(w)
    chk('GA15 Zahl 40 -> 70: der erste Lauf sagt nur an, der Kanal nennt den alten und den neuen Wert (%s)' % r, r == [0, {HK: 40.0}, {HK: 70.0}, {HK: 30.0}, True])
    r = [len(w.lauf('anheben', {'stufe': 40})) - n, w.h.z[HK]['state']] + stand(w)
    chk('GA16 ... danach gestellt, das Feld ist wieder weg (%s)' % r, r[0] == 1 and _zahl(r[1]) == 70.0 and r[2:] == [{HK: 70.0}, None, {HK: 30.0}, False])
    r = [len(w.lauf('anheben', {'stufe': 10})) - n, w.k.get('angesagt'), len(w.lauf('normal')) - n, w.k.get('stellt_hier'), w.k.get('angesagt')]
    chk('GA17 herunter auf 40 ist auch ein neuer Wert; will der Plan dann den Normalzustand, geht der sofort hinaus (%s)' % r, r == [1, {HK: 40.0}, 2, {}, None])
    w = Welt(H, hw)
    w.lauf('anheben', {'stufe': 10}, 2)
    w.lauf('anheben', {'stufe': 40})
    echt = w.h.dienst
    w.h.dienst = lambda dom, dn_, daten: w.h.log.append((w.h.t, dom, dn_, json.dumps(daten)))
    w.lauf('anheben', {'stufe': 40})
    r = [w.e['status'][:6]] + stand(w)[:2]
    chk('GA18 gesendet, noch nicht bestaetigt: der Kanal nennt weiter beide (%s)' % r, r == ['FEHLER', {HK: 40.0}, {HK: 70.0}])
    w.h.dienst = echt
    w = Welt(H, hw)
    w.lauf('anheben', {'stufe': 10}, 2)
    w.ab_s = None
    os.remove(os.path.join(w.o, 'waechter.json'))
    n = len(w.h.log)
    r = [len(w.lauf('anheben', {'stufe': 40})) - n, w.k.get('angesagt')]
    chk('GA19 fragt keine Integration, wartet auch der andere Wert nicht (%s)' % r, r == [1, None])
    globals()['WERT_ANGESAGT'] = False
    try:
        w = Welt(H, hw)
        w.lauf('anheben', {'stufe': 10}, 2)
        n = len(w.h.log)
        r = [len(w.lauf('anheben', {'stufe': 40})) - n, w.k.get('angesagt')]
    finally:
        globals()['WERT_ANGESAGT'] = True
    chk('GA20 Rueckweg WERT_ANGESAGT = False: der andere Wert geht sofort hinaus (%s)' % r, r == [1, None])
    w = Welt(H, hw)
    w.lauf('anheben', {'stufe': 10}, 2)
    r = []
    for wort, zus in (('normal', None), ('anheben', {'stufe': 10}), ('anheben', {'stufe': 10}), ('normal', None), ('anheben', {'stufe': 10}), ('anheben', {'stufe': 10}), ('anheben', {'stufe': 40}), ('anheben', {'stufe': 40})):
        n = len(w.h.log)
        w.lauf(wort, zus)
        r.append(len(w.h.log) - n)
    chk('GA23 mehrere Wechsel kurz nacheinander: jeder wird angesagt, die Hoechstdauer laeuft nicht ueber sie hinweg (%s)' % r, r == [1, 0, 1, 1, 0, 1, 0, 1])
    w, E = Welt(ba, dict(ba_w, **{'sensor.test_netz_w': -1000.0})), ba['schalten']['entity']
    w.lauf('gern', None, 3)
    r = [w.h.z[E]['state']]
    w.h.setze('sensor.test_netz_w', -5000.0)
    for _ in range(4):
        n = len(w.h.log)
        w.lauf('gern')
        r.append((len(w.h.log) - n, w.h.z[E]['state'], (w.k.get('stellt_hier') or {}).get(E), (w.k.get('angesagt') or {}).get(E)))
    a = [x for x in r[1:] if x[3]]
    chk('GA21 Betriebsart, eine Stufe hoeher: angesagt neben der alten, dann gestellt (%s)' % r, r[0] == 'heat_pump' and a == [(0, 'heat_pump', 'heat_pump', 'electric')] and r[-1][1:] == ('electric', 'electric', None))
    w.h.setze('sensor.test_netz_w', 3000.0)
    w.h.setze('sensor.test_ww_w', 0.0)
    w.lauf('aus')
    chk('GA22 ... aus geht sofort hinaus (%s)' % w.h.z[E]['state'], w.h.z[E]['state'] == 'off' and w.k.get('stellt_hier') == {})


def _selbsttest_last(chk, tmp, mo):   # ANSCHLUSS_LAST_V1: mehrere Geraete, ein Zaehler, die Grenze am Hausanschluss
    from basis import anschluss

    class Anl(object):
        kw = 10.0

        def stellweg(self, n):
            return {'name': n, 'platz': None, 'steller': 'ha_profil', 'normal': {'wort': 'aus', 'zusatz': {}, 'text': 'n'}, 'schutz': []}

        def nicht_scharf(self):
            return {}

        def ent(self, k):
            return {'netz.w': 'sensor.test_netz_w'}[k]

        def faktor(self, k):
            return 1

        def einstellung(self, k):
            return self.kw, 'app'

    def geraet(i, w, **schutz):
        return {'fassung': 'GERAET_V1', 'id': i, 'stellweg': 'ding_' + i, 'name': i, 'schalten': {'art': 'schalter', 'normal': 'aus', 'profil': None, 'kontakte': [
            {'id': '%s%d' % (i, k), 'entity': 'switch.test_%s%d' % (i, k), 'ziel': None} for k in range(len(w))]}, 'ziel': {'art': 'ueberschuss'},
            'woraus': {'noetig': {'immer': True, 'ohne_plan': False}, 'gern': {'absicht': True}}, 'leistung': {'art': 'fest', 'w': w}, 'schutz': schutz}

    class Haus(object):
        def __init__(self, geraete, grund):
            self.G, self.grund, self.o, self.h, self.a = geraete, grund, tempfile.mkdtemp(dir=tmp), HaAttrappe(T0.timestamp()), Anl()
            self.spur, self.k, self.teil, self.wort = dict((g['id'], '') for g in geraete), {}, {}, 'frei'
            rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': dict((g['stellweg'], {'scharf': True, 'seit': rahmen.iso(T0), 'von': 'T'}) for g in geraete)})
            for g in geraete:
                os.makedirs(os.path.join(self.o, g['stellweg'])); open(os.path.join(self.o, g['stellweg'], rahmen.MARKER), 'w').close()
                for k in g['schalten']['kontakte']:
                    self.h.setze(k['entity'], 'off')

        def an(self, g):
            return [self.h.z[k['entity']]['state'] == 'on' for k in g['schalten']['kontakte']]

        def minuten(self, n):
            for _ in range(n):
                self.h.schlaf(60)
                tt = dt.datetime.fromtimestamp(self.h.t, dt.timezone.utc)
                os.makedirs(os.path.join(mo, 'lauf'), exist_ok=True)
                rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'status': 'OK', 'um': rahmen.iso(tt)})
                p = os.path.join(self.o, 'absicht.json')
                z = {'ab': rahmen.iso(tt - dt.timedelta(minutes=1)), 'bis': rahmen.iso(tt + dt.timedelta(minutes=29)), 'wort': self.wort, 'zusatz': {}, 'grund': 'Test'}
                rahmen.atomar(p, {'fassung': rahmen.ABSICHT_FASSUNG, 'stand': rahmen.iso(tt), 'status': 'OK', 'plan_status': 'OK', 'stellwege': dict((g['stellweg'], {'platz': None, 'status': 'OK', 'zeilen': [z]}) for g in self.G)})
                for g in self.G:
                    last = None if self.grund is None else self.grund + sum(w for x in self.G for w, an in zip(x['leistung']['w'], self.an(x)) if an)
                    self.h.setze('sensor.test_netz_w', 'unavailable' if last is None else last, unit_of_measurement='W')
                    t_ = self.teil.setdefault(g['id'], teil_neu(self.h, g, g['stellweg'], uhr=self.h.uhr, schlaf=self.h.schlaf, mono=self.h.uhr))
                    geraet_lauf(g, self.h, True, self.o, p, tt, self.a, self.G, t_)
                    self.k[g['id']] = rahmen.json_lesen(os.path.join(self.o, g['stellweg'], 'kanal.json'))[0] or {}
                    self.spur[g['id']] += str(sum(self.an(g)))
            return self.spur
    a, b = geraet('stab', [2000.0, 1000.0]), geraet('pumpe', [1500.0])
    h = Haus([a, b], 500.0); r = h.minuten(6)
    chk('AL1 alles passt: beide laufen (%s)' % r, r['stab'][-1] == '2' and r['pumpe'][-1] == '1')
    h.grund = 6200.0; r = dict((k, v[6:]) for k, v in h.minuten(8).items()); g_ = h.k['stab'].get('grund')
    chk('AL2 700 W zu viel: eines genuegt, das andere laeuft weiter (%s)' % r, sorted(('0' in v) for v in r.values()) == [False, True])
    aus = 'pumpe' if '0' in r['pumpe'] else 'stab'
    chk('AL2b ... mit dem Grund in der Anzeige (%s)' % h.k[aus].get('grund'), str(h.k[aus].get('grund')).startswith('Hausanschluss ausgelastet: Pause bis'))
    n0 = len(h.spur[aus]); h.grund = 500.0; r = h.minuten(20)[aus][n0:]
    chk('AL3 nach der Viertelstunde laeuft es wieder (%s)' % r, '0' in r and r[-1] in '12')
    h = Haus([a], 7500.0); r = h.minuten(6)['stab']; w_ = h.k['stab'].get('grund')
    chk('AL4 frei sind 2,5 kW: nur die erste Stufe geht an (%s, %s)' % (r, w_), r[-1] == '1' and h.an(a) == [True, False])
    h.grund = 6000.0; r = h.minuten(5)['stab']
    chk('AL4b ... die zweite, sobald Platz ist (%s)' % r, r[-1] == '2')
    h = Haus([a], 9500.0); r = h.minuten(5)['stab']
    chk('AL5 nichts frei: der Start wartet, mit Grund (%s)' % h.k['stab'].get('grund'), set(r) == {'0'} and 'Hausanschluss: Start wartet' in str(h.k['stab'].get('grund')) and (h.k['stab'].get('teile') or {}).get('steht') == 'Sperre')
    h.wort = 'aus'; h.minuten(1)
    chk('AL5b will der Plan gerade nicht, steht dort der Plan', 'Hausanschluss' not in str(h.k['stab'].get('grund')))
    m1, m2 = geraet('a', [3000.0], min_lauf_min=60), geraet('b', [1000.0])
    h = Haus([m1, m2], 500.0); h.minuten(4); h.grund = 6900.0; r = dict((k, v[4:]) for k, v in h.minuten(6).items())
    chk('AL6 im Mindestlauf zuletzt: das andere geht zuerst (%s)' % r, '0' in r['b'] and '0' not in r['a'])
    h.grund = 9500.0; r = h.minuten(6)['a'][-6:]
    chk('AL6b ... reicht das nicht, endet auch der Mindestlauf (%s)' % r, r[-1] == '0')
    h = Haus([a], None); r = h.minuten(4)['stab']
    chk('AL7 Zaehler tot: die Grenze haelt nichts auf (%s)' % r, r[-1] == '2')
    h = Haus([a], 9500.0); h.a.kw = 0; r = h.minuten(4)['stab']
    chk('AL8 ohne Eintrag wie bisher, keine Datei (%s)' % r, r[-1] == '2' and not os.path.exists(os.path.join(h.o, 'ding_stab', anschluss.LAST_DATEI)))
    h = Haus([a], 9500.0); anschluss.LAST = False; r = h.minuten(4)['stab']; anschluss.LAST = True
    chk('AL8b Rueckweg LAST = False: wie ohne Grenze, keine Datei (%s)' % r, r[-1] == '2' and not os.path.exists(os.path.join(h.o, 'ding_stab', anschluss.LAST_DATEI)))
    h = Haus([a], 1000.0); h.minuten(4); p_ = os.path.join(h.o, 'sg_ready'); os.makedirs(p_)
    for i in range(6):   # die Waermepumpe wartet auf 7 kW: der Heizstab (3 kW) macht ihr Platz
        anschluss._last_schreiben(os.path.join(p_, anschluss.LAST_DATEI), {'um': h.h.t + 60, 'rang': anschluss.RANG_WP, 'an': False, 'w': 0, 'will': h.h.t + 60, 'will_w': 7000, 'will_seit': T0.timestamp()})
        r = h.minuten(1)['stab']
    chk('AL9 will die Waermepumpe laufen, macht der Heizstab Platz (%s, %s)' % (r, h.k['stab'].get('grund')), r[3] == '2' and set(r[-4:]) == {'0'})
    j_ = anschluss._last_lesen(os.path.join(h.o, 'ding_stab', anschluss.LAST_DATEI))
    chk('AL9b ... und meldet sich selbst als wartend, mit seiner kleinsten Stufe (%s)' % j_, j_.get('will_w') in (1000, 2000) and abs(j_['will'] - h.h.t) < 90)
    # Haushaltsgeraete: nur der Start wartet, hoechstens bis zur Frist
    F_ = _fs_testgeraet()
    ANM = {'seit': rahmen.iso(T0 - dt.timedelta(minutes=2)), 'fertig_bis': None, 'von': 'Test'}

    def fs(netz, wort, zustand, minute, st='programmed', kw=10.0):
        tz = T0 + dt.timedelta(minutes=minute)
        t = tz.timestamp()
        d = GeraetTeil(HaAttrappe(t), F_, 'ding_fs', uhr=lambda: t)
        d._werte, d._jetzt, d.umfeld, d.ablage = {'button.test_fs_start': _w('2026-12-12T10:00:00+00:00'), 'sensor.test_fs_status': _w(st, t=tz), 'sensor.test_fs_w': _w(300.0 if st == 'in_use' else 0.0, t=tz)}, t, {'anmeldung': ANM}, os.path.join(fo, 'ding_fs')
        d.anschluss = {'max_kw': kw, 'netz_w': netz, 'akku_w': 0.0}
        return d.entscheiden({'wort': wort, 'quelle': 'Absicht', 'zusatz': {}, 'ab': None}, zustand)
    fo, z = tempfile.mkdtemp(dir=tmp), {}
    fs(9000.0, 'aus', z, 0); e = fs(9000.0, 'gern', z, 1)
    chk('AL10 der Start der Maschine wartet (%s)' % e['grund'], e['soll'] == {'start': 'off'} and z['g_einmal']['phase'] == 'wartet' and e['teile']['einmal']['phase'] == 'wartet' and 'Hausanschluss' in e['grund'])
    e = fs(7000.0, 'gern', z, 2)
    chk('AL10b ... und kommt, sobald sie hineinpasst (%s)' % e['grund'], e['soll'] == {'start': 'on'} and z['g_einmal']['phase'] == 'laeuft')
    r = [fs(14000.0, 'gern', z, 3 + i, 'in_use')['soll'] for i in range(5)]
    chk('AL11 laeuft sie, haelt die Grenze sie nie an (%s)' % r[-1], all(x == {'start': 'on'} for x in r))
    fo, z = tempfile.mkdtemp(dir=tmp), {}
    n = next((i for i in range(0, 1440, 2) if fs(9000.0, 'gern', z, i)['soll'] == {'start': 'on'}), None)
    chk('AL12 zur Frist startet sie trotzdem (nach %s min, %s)' % (n, z['g_einmal']), n is not None and n > 60 and z['g_einmal'].get('frist') is True)


def _selbsttest_leistung(chk, tmp, mo):   # LEISTUNG_V1, BEZUG_V1, NETZ_ROLLE_V1
    L = ls_werte(_ls_testgeraet())
    chk('LS1 leistung_soll: 3000/3000 -> 2900, Totband haelt 2900 bei 3030, Mittel daempft rauf, runter sofort, nie ueber 9000, nie unter 50, nicht_rauf haelt',
        [leistung_soll(L, 3000.0, 3000.0, 0.0, False), leistung_soll(L, 3030.0, 3030.0, 2900.0, True), leistung_soll(L, 6000.0, 4000.0, 2900.0, True),
         leistung_soll(L, 1000.0, 4000.0, 2900.0, True), leistung_soll(L, 20000.0, 20000.0, 0.0, False), leistung_soll(L, 0.0, 3000.0, 2900.0, True),
         leistung_soll(L, 6000.0, 6000.0, 2900.0, True, True)] == [2900.0, 2900.0, 3900.0, 900.0, 9000.0, 50.0, 2900.0])
    chk('LS2 Probe wie Schalter, teil_neu LeistungTeil, ohne Schalter LEISTUNG GeraetTeil', probe_art(_ls_testgeraet()) == 'schalter'
        and isinstance(teil_neu(HaAttrappe(0), _ls_testgeraet(), 'ding_hs'), LeistungTeil))

    class Anl(object):
        def __init__(self, steller='ha_profil', akku=None, netz='sensor.test_netz_w'):
            self.steller, self.r = steller, {'netz.w': netz, 'akku.entlade_w': akku}

        def stellweg(self, n):
            return {'name': n, 'platz': None, 'steller': self.steller, 'normal': {'wort': 'aus', 'zusatz': {}, 'text': 'aus'}, 'schutz': []}

        def nicht_scharf(self):
            return {}

        def ent(self, k):
            if self.r.get(k) is None:
                raise KeyError(k)
            return self.r[k]

        def faktor(self, k):
            return 1

    class Haus(object):
        """PV minus Haushalt = ueber; der Heizstab nimmt, was gestellt ist (auf=False: sein Thermostat hat getrennt); optional ein Hausakku, der das Netz auf 0 haelt"""

        def __init__(self, g, ueber=5000.0, t_c=50.0, fa=1.0, akku=None, **attr):
            rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'ding_hs': {'scharf': True, 'seit': rahmen.iso(T0), 'von': 'T'}}})
            self.g, self.ueber, self.fa, self.auf, self.akku = g, ueber, fa, True, akku
            self.h = HaAttrappe(T0.timestamp())
            self.E = g['schalten']['entity']
            self.h.setze(self.E, 0.0, **dict({'unit_of_measurement': 'W', 'min': 0, 'max': 9000, 'step': 1}, **attr))
            self.h.setze('sensor.test_hs_t', t_c)
            self.o = tempfile.mkdtemp(dir=tmp)
            os.makedirs(os.path.join(self.o, 'ding_hs'))
            open(os.path.join(self.o, 'ding_hs', rahmen.MARKER), 'w').close()
            self.anl, self.teil, self.wort, self.messen, self.log = Anl(akku='sensor.test_akku_aus' if akku is not None else None), None, 'gern', True, []
            self.messung()

        def wert(self):
            return float(self.h.z[self.E]['state']) / self.fa

        def messung(self):
            p = self.wert() if self.auf else 0.0
            n = p - self.ueber
            if self.akku is not None:
                aus = min(self.akku, max(0.0, n))
                self.h.setze('sensor.test_akku_aus', aus)
                n -= aus
            self.netz = n
            if self.messen:
                self.h.setze('sensor.test_netz_w', n)
                self.h.setze('sensor.test_hs_w', p)

        def lauf(self, **k):
            os.makedirs(os.path.join(mo, 'lauf'), exist_ok=True)
            tt = dt.datetime.fromtimestamp(self.h.t, dt.timezone.utc)
            rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'status': 'OK', 'um': rahmen.iso(tt)})
            p = os.path.join(self.o, 'absicht.json')
            rahmen.atomar(p, {'fassung': rahmen.ABSICHT_FASSUNG, 'stand': rahmen.iso(tt), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {'ding_hs': {
                'platz': None, 'status': 'OK', 'zeilen': [{'ab': rahmen.iso(tt - dt.timedelta(minutes=1)), 'bis': rahmen.iso(tt + dt.timedelta(minutes=29)),
                                                         'wort': self.wort, 'zusatz': {}, 'grund': 'Test'}]}}})
            self.teil = self.teil or teil_neu(self.h, self.g, 'ding_hs', uhr=self.h.uhr, schlaf=self.h.schlaf, mono=self.h.uhr)
            e = geraet_lauf(self.g, self.h, k.get('scharf', True), self.o, p, tt, k.get('anl') or self.anl, None, self.teil, k.get('rueckzug', False))
            self.k = rahmen.json_lesen(os.path.join(self.o, 'ding_hs', 'kanal.json'))[0] or {}
            return e

        def minuten(self, n, **k):
            for _ in range(n):
                self.h.schlaf(60)
                self.messung()
                e = self.lauf(**k)
            return e

        def werte(self):
            return [json.loads(x[3])['value'] for x in self.h.log]

    G = _ls_testgeraet()
    w = Haus(G, 5000.0)
    e = w.lauf()
    chk('LS3 5000 W Einspeisung -> EIN set_value 4900 W, OK (%s)' % e['status'][:80], w.werte() == [4900.0] and w.h.log[0][1:3] == ('number', 'set_value') and e['status'].startswith('OK'))
    chk('LS4 Kanal: stellt_hier und basis {Entity: Zahl}, Leistung in Watt, ablauf (%s)' % json.dumps(w.k.get('leistung')),
        w.k.get('stellt_hier') == {w.E: 4900.0} and w.k.get('basis') == {w.E: 0.0} and (w.k.get('leistung') or {}).get('soll_w') == 4900 and w.k.get('ablauf'))
    w.minuten(5)
    chk('LS5 gleichbleibende Sonne: der Wert bleibt, jede Minute neu gesendet, kein neuer Start (%s)' % w.werte(), set(w.werte()) == {4900.0} and len(w.werte()) == 6
        and (rahmen.json_lesen(os.path.join(w.o, 'ding_hs', 'zustand.json'))[0]['g_kontakte']['leistung']['starts'][1]) == 1)
    w.ueber = 1500.0
    w.minuten(1)
    chk('LS6 Wolke: nach einem Lauf 1400 W (%s)' % w.werte()[-1], w.werte()[-1] == 1400.0)
    w.minuten(1)
    chk('LS7 danach kein Netzbezug (%.0f W)' % w.netz, w.netz <= -99.0 and w.wert() == 1400.0)
    w.ueber = 6000.0
    w.minuten(1)
    a = w.werte()[-1]
    w.minuten(5)
    chk('LS8 Sonne zurueck: rauf gedaempft (%s), dann 5900 (%s)' % (a, w.werte()[-1]), 1400.0 < a < 5900.0 and w.werte()[-1] == 5900.0)
    w.ueber = 0.0
    w.minuten(4)
    chk('LS9 keine Sonne -> 0, danach nichts mehr gesendet (%s)' % w.werte()[-3:], w.wert() == 0.0)
    n = len(w.werte())
    w.minuten(3)
    chk('LS9b aus: kein weiterer Dienst', len(w.werte()) == n)
    # Messung traege: Netz und Aufnahme noch nicht neu -> kein Aufschaukeln
    w = Haus(G, 3000.0)
    w.lauf()
    w.messen = False
    w.minuten(2)
    chk('LS10 Messungen noch alt -> der Wert bleibt 2900 (%s)' % w.werte(), set(w.werte()) == {2900.0})
    w.messen = True
    w.minuten(3)
    chk('LS10b danach weiter 2900 (%s)' % w.werte(), set(w.werte()) == {2900.0})
    # Thermostat am Geraet getrennt: die Vorgabe laeuft nicht weg
    w = Haus(G, 3000.0)
    w.lauf()
    w.auf = False
    w.minuten(8)
    chk('LS11 Geraet nimmt nichts: Vorgabe folgt der Einspeisung, laeuft nicht hoch (%s)' % sorted(set(w.werte())), max(w.werte()) <= 2950.0)
    # Hausakku haelt das Netz auf 0: seine Entladung zaehlt ab
    w = Haus(G, 5000.0, akku=5000.0)
    w.lauf()
    w.ueber = 1000.0
    w.minuten(2)
    chk('LS12 Akku speist den Heizstab -> runter auf 900 W (%s)' % w.werte(), w.werte()[-1] == 900.0)
    alt = json.loads(json.dumps(G))
    alt['woraus']['gern']['ueberschuss']['bezug_zaehlt'] = False
    w = Haus(alt, 5000.0)
    w.lauf()
    w.ueber = 0.0
    w.minuten(6)
    chk('LS12b Gegenprobe ohne bezug_zaehlt: er haelt sich ohne Sonne selbst an (%s)' % w.werte()[-1], w.werte()[-1] > 3000.0)
    # Fuehler, Plan, Ausfaelle
    w = Haus(G, 5000.0, t_c=80.0)
    w.lauf()
    chk('LS13 Speicher warm -> nichts (%s)' % w.k.get('grund'), w.h.log == [])
    w = Haus(G, 5000.0)
    w.lauf()
    w.h.setze('sensor.test_hs_t', 74.0)
    w.minuten(1)
    chk('LS13b Hoechsttemperatur im Lauf -> 0 (%s)' % w.k.get('grund'), w.werte()[-1] == 0.0)
    w = Haus(G, 5000.0)
    w.lauf()
    w.wort = 'aus'
    w.minuten(1)
    chk('LS14 Plan aus -> 0', w.werte()[-1] == 0.0)
    w = Haus(G, 5000.0)
    w.lauf()
    w.h.schlaf(60)
    w.h.setze('sensor.test_netz_w', 'unavailable')
    w.lauf()
    chk('LS15 Netz unlesbar -> 0 (%s)' % w.k.get('grund'), w.werte()[-1] == 0.0 and 'Netzleistung unlesbar' in str(w.k.get('grund')))
    w = Haus(G, 5000.0, akku=5000.0)
    w.h.setze('sensor.test_akku_aus', 'unknown')
    w.lauf()
    chk('LS15b Akku unlesbar -> bleibt aus (%s)' % w.k.get('grund'), w.h.log == [] and 'Hausakku' in str(w.k.get('grund')))
    w = Haus(G, 5000.0)
    w.lauf()
    w.messen = False
    w.minuten(17)
    chk('LS15c Netz 17 min nicht erneuert -> 0 (%s)' % w.k.get('grund'), w.wert() == 0.0 and 'aelter als' in str(w.k.get('grund')))
    w = Haus(G, 5000.0)
    w.lauf(anl=Anl(netz=None))
    chk('LS16 keine Netzleistung am Standort -> nichts (%s)' % w.k.get('grund'), w.h.log == [])
    # Hand, Begrenzung, Ablaufzeit am Geraet
    w = Haus(G, 5000.0)
    w.lauf()
    w.h.schlaf(60)
    w.h.setze(w.E, 2000.0, **w.h.z[w.E]['attributes'])
    w.messung()
    w.lauf()
    chk('LS17 fremder Wert 2000 -> Hand, kein Dienst (%s)' % w.k.get('grund'), len(w.h.log) == 1 and 'Hand ruht' in str(w.k.get('grund')) and w.k.get('stellt_hier') == {})
    w.minuten(61)
    chk('LS17b nach 60 min stellt die Steuerung wieder (%s)' % w.werte()[-1], w.wert() > 4000.0)
    w = Haus(G, 5000.0)
    w.lauf()
    w.h.schlaf(60)
    w.h.setze(w.E, 0.0, **w.h.z[w.E]['attributes'])
    w.messung()
    w.lauf()
    chk('LS18 das Geraet fiel auf 0 (Ablaufzeit) -> keine Hand, neu gestellt (%s)' % w.werte(), w.wert() > 4000.0)
    w = Haus(G, 8000.0)

    def grenze(eid, _neu):
        if eid == w.E and float(w.h.z[eid]['state']) > 3000.0:
            w.h.z[eid]['state'] = '3000.0'
    w.h.nach_dienst = grenze
    e = w.lauf()
    chk('LS19 das Geraet begrenzt auf 3000 W -> unserer Wert, OK (%s)' % e['status'][:70], e['status'].startswith('OK') and w.k.get('stellt_hier') == {w.E: 3000.0})
    w.minuten(2)
    chk('LS19b und keine Hand (%s)' % w.k.get('grund'), 'Hand' not in str(w.k.get('grund')))
    # Einheiten
    w = Haus(_ls_testgeraet(), 5000.0, fa=100.0 / 9000.0, unit_of_measurement='%', max=100, step=1)
    w.lauf()
    chk('LS20 Prozent: 4900 von 9000 W -> 54 %% (%s)' % w.werte(), w.werte() == [54.0])
    w = Haus(_ls_testgeraet(), 5000.0, fa=0.001, unit_of_measurement='kW', max=9, step=0.1)
    w.lauf()
    chk('LS20b kW: 4.9 (%s)' % w.werte(), w.werte() == [4.9])
    w = Haus(_ls_testgeraet(), 5000.0, unit_of_measurement='A')
    e = w.lauf()
    chk('LS20c fremde Einheit -> FEHLER, nichts (%s)' % e['status'][:80], w.h.log == [] and 'Einheit A' in e['status'])
    # EINHEIT_WEG_V1: die Entity verliert ihre Einheit bzw. bekommt eine fremde, waehrend er laeuft
    r_ = []
    for ein_ in (None, 'A'):
        for wie_ in ('lauf', 'rueckzug', 'beenden'):
            w = Haus(_ls_testgeraet(), 5000.0)
            w.lauf()
            w.h.schlaf(60)
            w.h.setze(w.E, 4900.0, **{'unit_of_measurement': ein_, 'min': 0, 'max': 9000, 'step': 1} if ein_ else {'min': 0, 'max': 9000, 'step': 1})
            if wie_ == 'beenden':
                w.teil.beenden(rahmen.json_lesen(os.path.join(w.o, 'ding_hs', 'zustand.json'))[0])
            else:
                w.lauf(**({'anl': Anl('eigen'), 'rueckzug': True} if wie_ == 'rueckzug' else {}))
            r_.append((w.wert(), wie_ != 'lauf' or str(w.k.get('grund')) == 'aus: Einheit von %s fehlt' % w.E))
            if wie_ == 'lauf':   # sie bleibt weg: aus, ohne jede Minute dieselbe 0 zu senden; kommt sie wieder, laeuft er wieder
                n_ = len(w.h.log)
                w.minuten(3)
                still_ = len(w.h.log) - n_
                w.h.setze(w.E, 0.0, unit_of_measurement='W', min=0, max=9000, step=1)
                w.minuten(8)
                r_.append((0.0 if (w.wert() or 0.0) > 1000.0 and still_ == 0 else 1.0, True))
    chk('LS53 EINHEIT_WEG_V1: Einheit weg oder fremd im Lauf, beim Rueckzug und beim Beenden -> 0 mit Grund, danach wieder an (%s)' % r_, r_ == [(0.0, True)] * 8)
    # AKKUS_ALLE_V1: jeder Akku ausser dem Auto zaehlt; ein Akku ohne Entladeleistung haelt das Geraet aus

    class Anl2(Anl):
        def __init__(self, dinge, **k):
            super(Anl2, self).__init__(**k)
            self.D = dinge

        def dinge(self, art=None):
            return self.D

        def faktor(self, k):
            return -1 if k == 'd2.batterie_w' and self.dreht else 1
        dreht = False
    HA_ = {'id': 'hausakku', 'platz': 'hausakku', 'text': 'Hausakku', 'rollen': {}}
    ZA_ = {'id': 'zusatzakku', 'platz': 'zusatzakku', 'text': 'Zusatzakku', 'rollen': {'netto_w': 'sensor.test_za_w'}}
    DA_ = {'id': 'akku2', 'platz': None, 'text': 'Zweiter Akku', 'rollen': {'entlade_w': 'sensor.test_a2_w', 'netto_w': 'sensor.falsch'}}
    AU_ = {'id': 'auto', 'platz': 'auto', 'text': 'Auto', 'rollen': {}}
    a1, a2, a3 = Anl2([HA_, ZA_, DA_, AU_], akku='sensor.test_akku_aus'), Anl2([ZA_]), Anl2([HA_, AU_])
    a2.dreht = True
    chk('LS54 AKKUS_ALLE_V1: Rollen aller Akkus, Vorzeichen des Standorts, fehlende genannt, das Auto nie', [akku_rollen(a1), akku_rollen(a2), akku_rollen(a3), akku_rollen(Anl2([AU_])), akku_rollen(Anl())] == [
        {'akku_entlade_w': 'sensor.test_akku_aus', 'akku_faktor': 1, 'akku_weitere': [['sensor.test_za_w', 1, 'Zusatzakku'], ['sensor.test_a2_w', 1, 'Zweiter Akku']]},
        {'akku_weitere': [['sensor.test_za_w', -1, 'Zusatzakku']]}, {'akku_fehlt': 'Hausakku'}, {}, {}])
    r_ = []
    for za_, anl_ in ((0.0, a1), (800.0, a1), (-300.0, a1), ('unavailable', a1), (0.0, a3)):
        w = Haus(G, 3000.0)
        w.h.setze('sensor.test_akku_aus', 0.0)
        w.h.setze('sensor.test_a2_w', 0.0)
        w.h.setze('sensor.test_za_w', za_)
        w.lauf(anl=anl_)
        r_.append((w.wert(), str(w.k.get('grund'))))
    chk('LS55 AKKUS_ALLE_V1: 800 W aus dem Zusatzakku sind kein Ueberschuss, Laden aendert nichts, unlesbar oder ohne Zuordnung -> aus (%s)' % r_,
        [x[0] for x in r_] == [2900.0, 2100.0, 2900.0, 0.0, 0.0] and 'Zusatzakku unlesbar' in r_[3][1] and 'Hausakku fehlt in der Einrichtung' in r_[4][1])
    # Rueckzug, Beenden, Schatten, Probe
    w = Haus(G, 5000.0)
    w.lauf()
    w.h.schlaf(60)
    e = w.lauf(anl=Anl('eigen'), rueckzug=True)
    chk('LS21 Rueckzug -> 0 (%s)' % e['status'][:60], w.werte()[-1] == 0.0 and len(w.werte()) == 2)
    w = Haus(G, 5000.0)
    w.lauf()
    z = rahmen.json_lesen(os.path.join(w.o, 'ding_hs', 'zustand.json'))[0]
    chk('LS22 Beenden -> 0', w.teil.beenden(z).get('ok') and w.werte()[-1] == 0.0)
    w = Haus(G, 5000.0)
    w.lauf(scharf=False)
    chk('LS23 ohne --scharf kein Dienst, Auskunft im Kanal (%s)' % w.k.get('grund'), w.h.log == [])
    w = Haus(G, 0.0, t_c=80.0)
    rahmen.atomar(os.path.join(mo, PROBE_DATEI), {'fassung': PROBE_FASSUNG, 'stellwege': {'ding_hs': {'art': 'schalter', 'stufe': None, 'seit': rahmen.iso(T0),
                                                                                                     'bis': rahmen.iso(T0 + dt.timedelta(minutes=3)), 'von': 'T'}}})
    try:
        e = w.lauf()
        a = w.werte()
        w.minuten(4)
        chk('LS24 Probe -> 500 W, danach 0 (%s, %s; %s)' % (a, w.werte()[-1], e['status'][:60]), a == [500.0] and w.werte()[-1] == 0.0)
    finally:
        os.remove(os.path.join(mo, PROBE_DATEI))
    # NETZ_ROLLE_V1 am Schalter, Reserve
    g2 = _ba_testgeraet()
    g2['woraus']['gern']['ueberschuss']['netz_w'] = None
    chk('LS25 NETZ_ROLLE_V1: ohne netz_w die Rolle, eigene Entity bleibt, ohne Rolle unveraendert, Block nicht veraendert',
        netz_ergaenzt(g2, Anl())['woraus']['gern']['ueberschuss']['netz_w'] == 'sensor.test_netz_w' and g2['woraus']['gern']['ueberschuss']['netz_w'] is None
        and netz_ergaenzt(_ba_testgeraet(), Anl(netz='sensor.x'))['woraus']['gern']['ueberschuss']['netz_w'] == 'sensor.test_netz_w' and netz_ergaenzt(g2, Anl(netz=None)) is g2)
    t_ = {}
    hb = HaAttrappe(T0.timestamp())
    hb.setze('sensor.test_hs_w', 0)
    r_ = reserve_w({'id': 'x', 'rang': 60}, hb.alle(['sensor.test_hs_w']), T0.timestamp(), {'geraete': [G], 'absicht': {'ding_hs': {'jetzt': 'gern'}}}, t_)
    chk('LS26 Reserve fuer den wartenden stufenlosen Heizstab = seine Schwelle (%s)' % r_, r_ == 500.0)
    try:
        _LsHa(HaAttrappe(0)).dienst('number', 'set_value', {'entity_id': 'number.x#1'})
        ok_ = False
    except IOError:
        ok_ = True
    chk('LS27 gedachter Kontakt nie geschaltet', ok_)
    minus = Anl()
    minus.faktor = lambda k: -1
    u_ = netz_ergaenzt(g2, minus)['woraus']['gern']['ueberschuss']
    zn_, te1, te2 = {}, {}, {}
    _ueberschuss(_ls_testgeraet(leistung={'art': 'stufenlos', 'w': 9000, 'messung': None}), u_, {'sensor.test_netz_w': {'state': '3000', 'attributes': {}, 'last_updated': dt.datetime.now(dt.timezone.utc).isoformat()}},
                 time.time(), zn_, {}, te1)
    chk('LS28 NETZ_ROLLE_V1: kehrt der Standort das Vorzeichen um, ist +3000 W Einspeisung (%s)' % te1.get('ueberschuss_jetzt'), u_.get('netz_faktor') == -1 and te1.get('ueberschuss_jetzt') == 3000.0)
    r_ = []   # MESSUNG_KW_V1: die eigene Aufnahme zaehlt zum Ueberschuss, gleich in welcher Einheit
    for x_, un_ in (('3000', 'W'), ('3', 'kW'), ('0.003', 'MW')):
        W_, te_ = {k_: {'state': s_, 'attributes': {'unit_of_measurement': q_}, 'last_updated': dt.datetime.now(dt.timezone.utc).isoformat()} for k_, s_, q_ in (('sensor.test_netz_w', '-1000', 'W'), ('sensor.test_hs_w', x_, un_))}, {}
        _ueberschuss(_ls_testgeraet(), {'netz_w': 'sensor.test_netz_w', 'ein_w': [500], 'aus_w': [100]}, W_, time.time(), {}, {}, te_)
        um_ = {'geraete': [_ls_testgeraet(id='v', stellweg='ding_v', rang=10)], 'absicht': {'ding_v': {'jetzt': 'gern'}}}
        r_.append((te_.get('ueberschuss_jetzt'), reserve_w({'id': 'x', 'rang': 60}, W_, time.time(), um_, {}), eigen_w(_ls_testgeraet(), W_, time.time())))
    chk('LS28b MESSUNG_KW_V1: 3000 W, 3 kW und 0,003 MW geben denselben Ueberschuss, dieselbe Reserve, dieselbe Aufnahme (%s)' % r_, r_ == [r_[0]] * 3 and r_[0][0] == 4000.0 and r_[0][2] == 3000.0)
    h_ = HaAttrappe(0)
    h_.setze('number.test_hs', '0', min=0, max=3500, step=100, unit_of_measurement='W')
    v_ = _LsHa(h_)
    v_.g = _ls_testgeraet()
    r_ = [v_.stellen(1500.0)[2]]   # EINHEIT_WEG_V1: auch wenn sie erst zwischen Lesen und Senden verschwindet, geht nur 0 hinaus
    v_.einheit_alt = 'W'
    h_.setze('number.test_hs', '1500', min=0, max=3500, step=100)
    x_ = v_.stellen(1500.0)
    r_ += [x_[2], x_[1]['daten']['value']]
    chk('LS53b EINHEIT_WEG_V1: Einheit weg beim Senden -> 0 (%s)' % r_, r_ == [1500.0, 0.0, 0.0])
    h_.setze('number.test_hs', '0', min=0, max=3500, step=100, unit_of_measurement='W')
    K3 = [{'id': 'a', 'entity': 'switch.a', 'ziel': None}, {'id': 'b', 'entity': 'switch.b', 'ziel': None}]
    jz = dt.datetime.now(dt.timezone.utc).isoformat()

    def nenn(g_, an, netz):
        W_ = dict((k_['entity'], {'state': 'on' if k_['id'] in an else 'off', 'attributes': {}, 'last_updated': jz}) for k_ in K3)
        W_['sensor.test_netz_w'] = {'state': str(netz), 'attributes': {}, 'last_updated': jz}
        T_ = {}
        _ueberschuss(g_, dict(g_['woraus']['gern']['ueberschuss'], netz_w='sensor.test_netz_w'), W_, time.time(), {}, {}, T_)
        return T_.get('ueberschuss_jetzt')
    gs = _ls_testgeraet(schalten={'art': 'schalter', 'kontakte': K3, 'normal': 'aus', 'profil': None}, leistung={'art': 'stufen', 'w': [1000, 2000], 'messung': None})
    chk('LS30 EIGEN_NENN_V1: ohne Messung zaehlt die Nennleistung der eingeschalteten Kontakte (%s)' % [nenn(gs, x, y) for x, y in (('', -1500), ('a', -500), ('ab', 200), ('ab', 3000))],
        [nenn(gs, x, y) for x, y in (('', -1500), ('a', -500), ('ab', 200), ('ab', 3000))] == [1500.0, 1500.0, 2800.0, 0.0]
        and nenn(dict(gs, leistung={'art': 'fest', 'w': 3000, 'messung': None}), 'ab', 0) == 3000.0)
    def stufen(w_, verlauf, starts=3, ziele=('ww', 'ww'), tc=48.0, ml=0, bezug=True):   # STUFE_FOLGE_V1: Stufe 2 laeuft, Stufe 1 ist aus; der Speicher steht zwischen den Grenzen der Hysterese
        gg_ = _ls_testgeraet(schalten={'art': 'schalter', 'kontakte': [dict(k_, ziel=z_) for k_, z_ in zip(K3, ziele)], 'normal': 'aus', 'profil': None},
                             leistung={'art': 'stufen', 'w': w_, 'messung': None})
        gg_['ziel'] = {'art': 'temperatur_halten', 'soll': 50, 'hysterese_k': 5, 'fuehler': [{'id': z_, 'entities': ['sensor.test_%s_t' % z_], 'wahl': 'erster', 'bereich': [0, 95]} for z_ in sorted(set(ziele))]}
        gg_['woraus']['gern']['ueberschuss'] = {'ein_w': [w_[0] + 300, sum(w_) + 600], 'aus_w': [w_[0], sum(w_)], 'netz_w': 'sensor.test_netz_w', 'glaetten_min': 1, 'reserve': 0, 'bezug_zaehlt': bezug}
        gg_['schutz'] = dict(gg_.get('schutz') or {}, starts_tag=3, min_lauf_min=ml, pause_min=0)
        t_, an_, r__ = T0, {'a': False, 'b': True}, []
        zu_ = {'g_kontakte': {'a': {'starts': [_hhmm_lokal(T0)[1], starts]}, 'b': {'starts': [_hhmm_lokal(T0)[1], 1], 'lauf_start': T0.timestamp()}}}
        for ueber_ in verlauf:
            for _ in range(6):
                W_ = {'switch.a': 'on' if an_['a'] else 'off', 'switch.b': 'on' if an_['b'] else 'off', 'sensor.test_netz_w': sum(x_ for x_, k_ in zip(w_, 'ab') if an_[k_]) - ueber_}
                W_.update(('sensor.test_%s_t' % z_, tc) for z_ in ziele)
                W_ = dict((k_, {'state': str(v__), 'attributes': {}, 'last_updated': rahmen.iso(t_), 'last_reported': rahmen.iso(t_)}) for k_, v__ in W_.items())
                e_ = entscheide(gg_, W_, {'wort': 'gern', 'umfeld': {}}, zu_, t_)
                zu_, an_, t_ = e_['zustand'], dict((k_, v__ == 'on') for k_, v__ in e_['soll'].items()), t_ + dt.timedelta(minutes=1)
            r__.append(''.join(k_ for k_ in 'ab' if an_[k_]))
        return r__
    r_ = [stufen(w__, (2500, 2500), starts=0, ziele=z__, ml=10, tc=c__) for w__, z__, c__ in (([2000, 4000], ('ww', 'ww'), 48.0), ([2000, 4000], ('ww', 'ww'), 40.0), ([1000, 2000], ('oben', 'unten'), 40.0))] + [stufen([1000, 2000], (4500, 4500), starts=0, ziele=('oben', 'unten'), ml=10, tc=40.0, bezug=False)]
    chk('LS63 STUFE_FOLGE_V1: solange der Mindestlauf Stufe 2 noch haelt, geht Stufe 1 nicht dazu an, danach uebernimmt sie; ohne bezug_zaehlt eigene Fuehler wie bisher (%s)' % r_, r_ == [['b', 'a'], ['b', 'a'], ['b', 'a'], ['ab', 'a']])
    r_ = [stufen([2000, 4000], (9000, 2500)), stufen([2000, 4000], (9000, 2500), starts=0), stufen([2000, 4000], (9000, 2500), tc=56.0), stufen([1000, 2000], (4000, 1500), ziele=('oben', 'unten'))]
    chk('LS62 STUFE_FOLGE_V1: Stufe 1 hat ihre Starts verbraucht -> mit 2500 W laeuft Stufe 2 (4000 W) nicht allein weiter; sonst uebernimmt Stufe 1; warm genug bleibt aus; eigene Fuehler wie bisher (%s)' % r_,
        r_ == [['b', ''], ['b', 'a'], ['', ''], ['b', '']])

    def heizkoerper(w_, warm, sonne, ml=0, pause=0, an_='', je_=4):   # KONTAKT_EINZELN_V1: a (unten) und b (oben) mit eigenem Fuehler, die Schwellen wie aus der Einrichtung
        k_ = [max(w_), sum(w_)]
        g_ = _ls_testgeraet(schalten={'art': 'schalter', 'kontakte': [{'id': 'a', 'entity': 'switch.a', 'ziel': 'unten'}, {'id': 'b', 'entity': 'switch.b', 'ziel': 'oben'}], 'normal': 'aus', 'profil': None},
                            leistung={'art': 'stufen', 'w': w_, 'messung': None})
        g_['ziel'] = {'art': 'temperatur_halten', 'soll': 21, 'hysterese_k': 0.5, 'fuehler': [{'id': z_, 'entities': ['sensor.test_%s_t' % z_], 'wahl': 'erster', 'bereich': [0, 40]} for z_ in ('oben', 'unten')]}
        g_['woraus']['gern']['ueberschuss'] = {'ein_w': [round(x_ + max(100, 0.1 * x_)) for x_ in k_], 'aus_w': k_, 'netz_w': 'sensor.test_netz_w', 'glaetten_min': 1, 'reserve': 0, 'bezug_zaehlt': True}
        g_['schutz'] = dict(g_['schutz'], min_lauf_min=ml, pause_min=pause)
        t_, an2, zu2, r2 = T0, dict((k2, k2 in an_) for k2 in 'ab'), {'g_kontakte': dict((k2, {'lauf_start': T0.timestamp()}) for k2 in an_)}, []
        for u_ in sonne:
            for _ in range(je_):
                W_ = {'switch.a': 'on' if an2['a'] else 'off', 'switch.b': 'on' if an2['b'] else 'off', 'sensor.test_netz_w': sum(x_ for x_, k2 in zip(w_, 'ab') if an2[k2]) - u_,
                      'sensor.test_unten_t': 25 if 'a' in warm else 18, 'sensor.test_oben_t': 25 if 'b' in warm else 18}
                W_ = dict((k2, {'state': str(v2), 'attributes': {}, 'last_updated': rahmen.iso(t_), 'last_reported': rahmen.iso(t_)}) for k2, v2 in W_.items())
                e_ = entscheide(g_, W_, {'wort': 'gern', 'umfeld': {}}, zu2, t_)
                zu2 = e_['zustand']
                for k2, v2 in e_['soll'].items():   # wie der Treiber: Beginn und Ende je Kontakt
                    if an2[k2] != (v2 == 'on'):
                        zu2.setdefault('g_kontakte', {}).setdefault(k2, {})['lauf_start' if v2 == 'on' else 'aus_seit'] = t_.timestamp()
                an2, t_ = dict((k2, v2 == 'on') for k2, v2 in e_['soll'].items()), t_ + dt.timedelta(minutes=1)
            r2.append(''.join(k2 for k2 in 'ab' if an2[k2]) or '-')
        return ' '.join(r2)
    sonne_ = (600, 800, 1700, 2300, 1600, 520, 400)
    r_ = [heizkoerper(w_, m_, sonne_) for w_ in ([500, 1500], [1500, 500]) for m_ in ('', 'a', 'b')]
    chk('LS64 KONTAKT_EINZELN_V1 Heizkoerper mit zwei Fuehlern: 500 W laufen ab 650 W Ueberschuss, 1500 W ab 1650 W, beide ab 2200 W (%s)' % r_,
        r_ == ['- a a ab a a -', '- - b b b - -', '- a a a a a -', '- b a ab a - -', '- b b b b b -', '- - a a a - -'])
    r_ = [heizkoerper([1500, 500], '', (800, 800, 800), ml=10, an_='a'), heizkoerper([1500, 500], '', (1700, 800, 1700, 1700, 1700), pause=10), heizkoerper([1500, 500], '', (800, 2050))]
    chk('LS65 KONTAKT_EINZELN_V1 solange der Mindestlauf 1500 W haelt, gehen die 500 W nicht dazu an; solange der grosse pausiert, laeuft der kleine weiter (%s)' % r_, r_ == ['a a b', 'a b b a a', 'b a'])
    g1_ = {'id': 'hk', 'schalten': {'art': 'schalter', 'kontakte': [{'id': 'a', 'entity': 'switch.a', 'ziel': 'u'}, {'id': 'b', 'entity': 'switch.b', 'ziel': 'o'}]}, 'leistung': {'w': [500, 1500]},
           'ziel': {'art': 'temperatur_halten', 'soll': 21, 'hysterese_k': 0.5, 'fuehler': [{'id': z_, 'entities': ['sensor.' + z_], 'wahl': 'erster', 'bereich': [0, 40]} for z_ in 'uo']},
           'woraus': {'gern': {'ueberschuss': {'ein_w': [1650, 2200], 'aus_w': [1500, 2000], 'bezug_zaehlt': True}}}}
    rb_ = lambda u_, o_, an_='', g_=g1_: _reserve_bezug(g_, {'switch.a': {'state': 'on' if 'a' in an_ else 'off'}, 'switch.b': {'state': 'on' if 'b' in an_ else 'off'}, 'sensor.u': {'state': str(u_)}, 'sensor.o': {'state': str(o_)}}, T0.timestamp(), 1500.0, False, True)   # noqa: E731
    r_ = [rb_(18, 25), rb_(25, 18), rb_(18, 18), rb_(18, 18, 'a'), rb_(18, 25, 'a')[2], rb_(25, 25)[2]]
    chk('LS66 KONTAKT_EINZELN_V1 fuer den Vorrang bleibt frei, was der kalte Kontakt braucht (%s)' % r_, r_ == [(650.0, False, True), (1650.0, False, True), (650.0, False, True), (1700.0, False, True), False, False])
    sw_ = einzeln_schwelle(g1_)
    chk('LS67 KONTAKT_EINZELN_V1 je Kontakt, nie unter der eigenen Leistung; gleicher Fuehler, ohne eigenen Verbrauch oder kaputt: wie bisher',
        [sw_(x_) for x_ in (['a'], ['b'], ['a', 'b'])] == [(650, 500), (1650, 1500), (2200, 2000)]
        and einzeln_schwelle(dict(g1_, woraus={'gern': {'ueberschuss': {'ein_w': [900, 2200], 'aus_w': [700, 2000], 'bezug_zaehlt': True}}}))(['a']) == (500, 500)
        and all(einzeln_schwelle(dict(g1_, **x_)) is None for x_ in ({'schalten': {'art': 'schalter', 'kontakte': [dict(k2, ziel='u') for k2 in g1_['schalten']['kontakte']]}}, {'leistung': {'w': 1500}}, {'leistung': {}},
                {'woraus': {'gern': {'ueberschuss': {'ein_w': [1650, 2200], 'aus_w': [1500, 2000]}}}}, {'woraus': None}, {'leistung': {'w': [500, None]}}, {'ziel': {'art': 'waerme_verschieben'}}, {'leistung': {'w': [500]}})))
    chk('LS29 nie ueber max der Entity, auch wenn der Block mehr nennt', v_.stellen(8000.0)[1]['daten']['value'] == 3500.0 and v_.stellen(1234.0)[1]['daten']['value'] == 1200.0)
    # Funde des Zweitpruefers (21.12.2026)
    w = Haus(G, 5000.0)
    w.lauf()
    w.h.schlaf(60); w.h.setze(w.E, 2000.0, **w.h.z[w.E]['attributes']); w.messung(); w.lauf()
    w.minuten(63)
    a = 'Hand' in str(w.k.get('grund'))
    w.ueber = 0.0
    w.minuten(6)
    chk('LS31 Hand vorbei -> geregelt, bleibt unseres; Sonne weg -> 0 (%s, %s)' % (a, w.k.get('grund')), not a and w.wert() == 0.0)
    gk = {'id': 'hk', 'stellweg': 'ding_hk', 'schalten': {'art': 'schalter', 'normal': 'aus', 'kontakte': [{'id': 'a', 'entity': 'switch.a', 'ziel': None}]},
          'schutz': {'hand_min': 60, 'ablauf_s': 300}, 'woraus': {'gern': {'ueberschuss': {'ein_w': [1100], 'aus_w': [1000], 'bezug_zaehlt': True}}}}

    def handende(g__, darf=True):
        tl_ = GeraetTeil(HaAttrappe(T0.timestamp()), g__, 'ding_hk')
        tl_._reset()
        tl_.uebernahme, tl_._fremd, tl_._fz = darf, None, None
        zu_ = {'g_kontakte': {'a': {'hand_seit': T0.timestamp() - 3601.0, 'hand': 'x'}}}
        tl_._werte = {'switch.a': {'state': 'on', 'last_changed': rahmen.iso(T0 - dt.timedelta(hours=1))}}
        for i_ in (0, 60):
            tl_._lesen_schalter(zu_, T0.timestamp() + i_, [])
        return zu_['g_kontakte']['a'].get('geschrieben'), 'hand_seit' in zu_['g_kontakte']['a']
    ga = copy.deepcopy(gk); ga['woraus']['gern']['ueberschuss'].pop('bezug_zaehlt')
    chk('LS31b HAND_ENDE_V1 am Schalter: danach unserer, keine neue Hand; ohne bezug_zaehlt und ohne Freigabe wie bisher (%s)' % [handende(gk), handende(ga), handende(gk, False)],
        handende(gk) == ('on', False) and handende(ga) == (None, True) and handende(gk, False) == (None, True))
    w = Haus(G, 5000.0)
    w.lauf()
    os.remove(os.path.join(w.o, 'ding_hs', 'zustand.json')); w.teil, w.ueber = None, 0.0
    w.minuten(5)
    chk('LS32 Zustand verloren, eingeschaltet -> der stehende Wert ist unserer, ohne Sonne 0 (%s)' % w.k.get('grund'), w.wert() == 0.0)
    w = Haus(G, 5000.0)
    w.h.setze(w.E, 3000.0, **w.h.z[w.E]['attributes']); w.messung()
    w.lauf(scharf=False)
    chk('LS32b nicht eingeschaltet: ein stehender Wert ist nie unserer (%s)' % w.k.get('stellt_hier'), w.k.get('stellt_hier') == {} and w.h.log == [])
    w = Haus(G, 5000.0)   # die Entity meldet 90 s spaet
    q_ = []

    def spaet(dom, dn, daten):
        w.h.log.append((w.h.t, dom, dn, json.dumps(daten)))
        q_.append((w.h.t + 90, float(daten['value'])))
        return []
    w.h.dienst = spaet
    w.lauf()
    hand_ = []
    for u_ in [5000.0] * 4 + [4000.0, 3000.0, 2000.0, 1000.0] + [0.0] * 7:
        w.ueber = u_
        w.h.schlaf(60)
        while q_ and q_[0][0] <= w.h.t:
            w.h.setze(w.E, q_.pop(0)[1], **w.h.z[w.E]['attributes'])
        w.messung()
        w.lauf()
        hand_.append('Hand' in str(w.k.get('grund')))
    chk('LS33 spaete Rueckmeldung: eigene Werte sind nie Hand, ohne Sonne 0 (%s)' % w.k.get('grund'), not any(hand_) and w.wert() == 0.0)
    # Funde der zweiten Pruefung (21.12.2026)
    AT = lambda w_: w_.h.z[w_.E]['attributes']

    def freigabe(ja):
        rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'ding_hs': {'scharf': ja, 'seit': rahmen.iso(T0), 'von': 'TEST'}}})
    w = Haus(G, 5000.0)
    w.lauf(); w.minuten(2)
    freigabe(False)
    w.minuten(1, rueckzug=True)
    n = len(w.h.log)
    for i_ in range(3):
        w.h.setze(w.E, 4900.0, **AT(w)); w.minuten(1, rueckzug=True)
    chk('LS41 nicht freigegeben: was ein anderer Regler stellt, ist nie unseres (%.0f W, %d Dienste)' % (w.wert(), len(w.h.log) - n), w.wert() == 4900.0 and len(w.h.log) == n)
    freigabe(True)
    w = Haus(G, 5000.0)
    w.lauf(); w.minuten(2)
    w.ueber, bild, zp_, d0 = 3000.0, [], os.path.join(w.o, 'ding_hs', 'zustand.json'), w.h.dienst

    def im_dienst(*x_):
        with open(zp_) as f_:
            bild.append(f_.read())
        return d0(*x_)
    w.h.dienst = im_dienst
    w.minuten(1)
    with open(zp_, 'w') as f_:   # der Lauf stirbt gleich nach dem Dienst: auf der Platte steht der Stand von da
        f_.write(bild[0])
    a, w.h.dienst, w.teil, w.ueber = w.wert(), d0, None, 0.0
    w.minuten(5)
    chk('LS42 Abbruch gleich nach dem Dienst: der Wert ist unserer, ohne Sonne 0 (%.0f, %.0f, %s)' % (a, w.wert(), w.k.get('grund')), a == 2900.0 and w.wert() == 0.0)
    w = Haus(G, 3000.0)
    w.lauf(); w.minuten(1); w.ueber = 5000.0; w.minuten(6)
    w.h.setze(w.E, 2900.0, **AT(w)); w.minuten(2)
    chk('LS43 von Hand auf einen Wert, den wir vor Minuten gesendet hatten: Hand (%.0f W, %s)' % (w.wert(), w.k.get('grund')), w.wert() == 2900.0 and 'Hand' in str(w.k.get('grund')))

    class Folgt(Haus):   # der Heizstab folgt sofort, HA zeigt die Zahl erst nach 90 s
        ph = 0.0

        def messung(self):
            self.netz = self.ph - self.ueber
            self.h.setze('sensor.test_netz_w', self.netz); self.h.setze('sensor.test_hs_w', self.ph)
    w, q_ = Folgt(G, 5000.0), []

    def folgt(dom, dn, daten):
        w.ph = float(daten['value']); q_.append((w.h.t + 90, w.ph)); w.h.log.append((w.h.t, dom, dn, json.dumps(daten)))
        return []
    w.h.dienst, n = folgt, []
    w.lauf()
    for i_ in range(10):
        w.h.schlaf(60)
        while q_ and q_[0][0] <= w.h.t:
            w.h.setze(w.E, q_.pop(0)[1], **AT(w))
        w.messung(); w.lauf(); n.append(w.ph)
    chk('LS44 HA zeigt die Zahl spaet: die Leistung pendelt nicht (%s)' % n, set(n) == {4900.0})
    w = Haus(G, 5000.0)
    w.lauf()
    os.remove(os.path.join(w.o, 'ding_hs', 'zustand.json')); w.teil, w.ueber, a = None, 0.0, dict(AT(w))
    w.h.z[w.E]['state'] = 'unavailable'
    w.h.schlaf(60); w.lauf(); w.h.setze(w.E, 4900.0, **a); w.minuten(5)
    chk('LS45 Zustand verloren und die Zahl erst spaeter lesbar: trotzdem unserer (%s)' % w.k.get('grund'), w.wert() == 0.0)
    w, n = Haus(G, 5000.0), []
    w.lauf()
    for i_ in range(14):   # das Netz meldet nichts mehr, die Leistungsmessung schon
        w.h.schlaf(60); w.h.setze('sensor.test_hs_w', w.wert()); w.lauf(); n.append(w.wert())
    chk('LS46 das Netz meldet nichts mehr: die Leistung steigt nie (%s)' % n, max(n) == 4900.0)
    w = Haus(G, 5000.0, min=500)
    e = w.lauf()
    chk('LS34 die Zahl kann nicht auf 0 -> nie eingeschaltet, FEHLER mit Grund (%s)' % e['status'][:90], w.h.log == [] and 'nicht auf 0' in e['status'])
    w = Haus(G, 3000.0)
    w.lauf()
    m0 = w.h.setze

    def nur_neu(eid, v, **k_):   # wie HA: derselbe Wert erneuert last_updated nicht
        if eid == w.E or eid not in w.h.z or str(w.h.z[eid]['state']) != str(v):
            m0(eid, v, **k_)
    w.h.setze = nur_neu
    w.minuten(6)
    w.ueber = 8000.0
    w.minuten(8)
    chk('LS35 mehr Sonne nach gleichbleibender Messung -> die Leistung steigt (%.0f W)' % w.wert(), w.wert() == 7900.0)
    g_ = _ls_testgeraet(); g_['schalten']['min_w'] = 3000
    w = Haus(g_, 600.0)
    w.lauf(); w.minuten(5)
    chk('LS36 kleinste Leistung 3000 W ueber den Schwellen -> kein Start mit 600 W (%s)' % w.werte(), w.h.log == [])
    w.ueber = 3300.0
    w.minuten(6)
    a = w.wert()
    w.ueber = 2500.0
    w.minuten(5)
    chk('LS36b ab der kleinsten Leistung laeuft es, darunter aus (%.0f, %.0f)' % (a, w.wert()), a >= 3000.0 and w.wert() == 0.0)
    w = Haus(G, 700.0, fa=0.001, unit_of_measurement='kW', max=9, step=0.5)
    w.lauf(); w.minuten(2)
    n = w.werte()
    w.ueber = 550.0; w.minuten(4)
    chk('LS37 grobes Raster: nie 0 als "laeuft", nie unter dem Raster (%s)' % n, set(n) == {0.5} and str(w.k.get('grund')).startswith('laeuft (gern, 500 W)') and w.wert() == 500.0)
    w = Haus(G, 0.0)
    w.h.setze('sensor.test_hs_w', 4900.0); w.messen = False
    w.h.setze('sensor.test_netz_w', 0.0)
    w.lauf()
    chk('LS38 stehengebliebene Leistungsmessung taeuscht keinen Ueberschuss vor (%s)' % w.k.get('grund'), w.h.log == [])
    z_ = {'sensor.n': {'state': '-1', 'last_updated': rahmen.iso(T0 - dt.timedelta(hours=2)), 'last_reported': rahmen.iso(T0 - dt.timedelta(minutes=1))}}
    chk('LS39 gleichbleibendes Netz: last_reported zaehlt als Meldung', _gemeldet(z_, 'sensor.n', T0.timestamp(), 15) and not _gemeldet({'sensor.n': dict(z_['sensor.n'], last_reported=None)}, 'sensor.n', T0.timestamp(), 15))
    v_ = _ls_testgeraet(); v_['rang'] = 51; v_['woraus']['gern']['ueberschuss']['reserve'] = 'rang'
    vor_ = {'id': 'wp', 'stellweg': 'ding_wp', 'rang': 40, 'schalten': {'art': 'schalter', 'kontakte': [{'id': 'a', 'entity': 'switch.wa', 'ziel': 'ww'}, {'id': 'b', 'entity': 'switch.wb', 'ziel': 'ww'}]},
            'leistung': {'art': 'stufen', 'w': [2000, 1000], 'messung': None}, 'ziel': {'art': 'temperatur_halten', 'soll': 55, 'hysterese_k': 5, 'fuehler': [{'id': 'ww', 'entities': ['sensor.wt']}]},
            'woraus': {'gern': {'ueberschuss': {'ein_w': [2200, 3300], 'aus_w': [2000, 3000], 'bezug_zaehlt': True}}}}
    um_ = {'geraete': [v_, vor_], 'absicht': {'ding_wp': {'jetzt': 'gern'}}}

    def res(a, b, c, g__=v_):
        return reserve_w(g__, {'switch.wa': {'state': a}, 'switch.wb': {'state': b}, 'sensor.wt': {'state': str(c)}}, T0.timestamp(), um_, {})
    r_ = [res('off', 'off', 45), res('on', 'off', 52), res('on', 'on', 52), res('off', 'off', 52), res('on', 'off', 61)]
    chk('LS40 RESERVE_BEZUG_V1: frei bleiben Anlaufschwelle 2200, naechste Stufe 1300, dann 0; warm genug 0 (%s)' % r_, r_ == [2200.0, 1300.0, 0.0, 0.0, 0.0])
    fs_ = {'id': 'vor', 'rang': 1, 'stellweg': 'ding_vor', 'leistung': {'art': 'fest', 'w': 2000}, 'ziel': {'modus': 'fernstart'}, 'schalten': {'art': 'fernstart', 'kontakte': [{'id': 's', 'entity': 'button.vor'}], 'status': {'entity': 'sensor.vor'}}}
    fr_ = {'id': 'ich', 'rang': 5, 'woraus': {'gern': {'ueberschuss': {'ein_w': [2200], 'bezug_zaehlt': True}}}}
    mess_ = dict(fs_, leistung={'art': 'fest', 'w': 2000, 'messung': 'sensor.vor_w'})
    kap_ = dict(fs_, schalten=dict(fs_['schalten'], kontakte={'a': 1}))
    r_ = [reserve_w(fr_, dict({'sensor.vor': _w(x)}, **({} if p_ is None else {'sensor.vor_w': _w(p_)})), T0, {'geraete': [g_], 'absicht': {'ding_vor': {'jetzt': 'gern'}}}, {}) for g_, x, p_ in
          ((fs_, 'in_use', None), (fs_, 'programmed', None), (fs_, 'unavailable', None), (mess_, 'in_use', None), (mess_, 'in_use', '3'), (mess_, 'in_use', '1900'), (kap_, 'in_use', None))]
    chk('LS40c RESERVE_FS_V1: Fernstart laeuft ohne (lesbare) Messung -> nichts mehr frei; wartet, unlesbar, gemessen ohne Strom oder kaputter Block -> 2000 frei (%s)' % r_, r_ == [0.0, 2000.0, 2000.0, 0.0, 2000.0, 0.0, 2000.0])
    r_ = [reserve_w(v_, {'switch.wa': {'state': a_}, 'switch.wb': {'state': 'off'}, 'sensor.wt': {'state': '45'}}, T0.timestamp(), um_, {}, f_) for a_, f_ in (('off', 2100.0), ('off', 2300.0), ('on', 1200.0), ('on', 1400.0))]
    chk('LS47 reicht der Ueberschuss dem Geraet mit Vorrang nicht, bleibt fuer es nichts frei (%s)' % r_, r_ == [0.0, 2200.0, 0.0, 1300.0])
    r_ = []
    for netz_ in (-1700.0, -1900.0):   # der Fragende nimmt selbst 400 W auf: 2100 W reichen dem anderen nicht, 2300 W schon
        T_, jz_ = {}, dt.datetime.now(dt.timezone.utc).isoformat()
        W_ = dict((k_, {'state': str(x_), 'attributes': {}, 'last_updated': jz_}) for k_, x_ in (('switch.wa', 'off'), ('switch.wb', 'off'), ('sensor.wt', 45), ('sensor.test_hs_w', 400), ('sensor.test_netz_w', netz_)))
        _ueberschuss(v_, dict(v_['woraus']['gern']['ueberschuss'], netz_w='sensor.test_netz_w'), W_, time.time(), {}, um_, T_)
        r_.append(T_.get('ueberschuss_jetzt'))
    chk('LS47b dieselbe Rechnung im Lauf, Netz und eigene Aufnahme eingerechnet (%s)' % r_, r_ == [2100.0, 100.0])
    ba_ = copy.deepcopy(vor_); ba_['schalten'] = {'art': 'betriebsart', 'entity': 'water_heater.t', 'normal': 'off', 'stufen': [{'id': 'wp', 'wert': 'eco'}, {'id': 'stab', 'wert': 'electric'}]}

    def res3(st_, mess_):
        ba_['leistung']['messung'] = 'sensor.bw' if mess_ is not None else None
        return reserve_w(v_, {'water_heater.t': {'state': st_}, 'sensor.wt': {'state': '45'}, 'sensor.bw': {'state': str(mess_)}}, T0.timestamp(), {'geraete': [v_, ba_], 'absicht': {'ding_wp': {'jetzt': 'gern'}}}, {})
    r_ = [res3('off', 0), res3('eco', 2000), res3('eco', None), res3('electric', None)]
    chk('LS49 Vorrang mit Betriebsart: Anlaufschwelle, naechste Stufe mit und ohne Messung, dann 0 (%s)' % r_, r_ == [2200.0, 1300.0, 1300.0, 0.0])
    mk_, r_ = {}, []
    for f_ in (2100.0, 2250.0, 2050.0, 1950.0, 2100.0):
        r_.append(reserve_w(v_, {'switch.wa': {'state': 'off'}, 'switch.wb': {'state': 'off'}, 'sensor.wt': {'state': '45'}}, T0.timestamp(), um_, {}, f_, mk_))
    chk('LS50 an der Schwelle des anderen kein Pendeln: einmal gereicht, gilt es bis 200 W darunter (%s)' % r_, r_ == [0.0, 2200.0, 2200.0, 0.0, 0.0])
    r_ = []
    for ein_, a_, b_ in (('kW', 0.5, 0.5), ('kW', 1, 1), ('%', 10, 10)):
        w = Haus(G, 4000.0, fa=0.001 if ein_ == 'kW' else 100.0 / 9000.0, unit_of_measurement=ein_, max=9 if ein_ == 'kW' else 100, step=a_)
        w.lauf(); w.minuten(2)
        n = _zahl(w.h.z[w.E]['state']) + b_
        w.h.setze(w.E, n, **AT(w)); w.minuten(2)
        r_.append(_zahl(w.h.z[w.E]['state']) == n and 'Hand' in str(w.k.get('grund')))
    chk('LS51 von Hand um genau eine Stufe des Rasters: Hand (%s)' % r_, r_ == [True] * 3)
    r_ = []
    for kaputt in (None, [], 'x', {'sendungen': 5}, {'sendungen': [['4900', 'x'], None, ['4900']], 'um': T0.timestamp() + 9e6}):
        w = Haus(G, 5000.0)
        w.lauf(); w.minuten(1)
        zp_ = os.path.join(w.o, 'ding_hs', 'zustand.json')
        z_ = rahmen.json_lesen(zp_)[0]; z_['g_ls'] = kaputt; rahmen.atomar(zp_, z_)
        w.teil, w.ueber = None, 7000.0
        w.minuten(8); a = w.wert()
        w.ueber = 0.0
        w.minuten(8); r_.append((a, w.wert()))
    chk('LS52 kaputter Merker: regelt weiter hoch und auf 0 (%s)' % r_, r_ == [(6900.0, 0.0)] * 5)
    zw_ = copy.deepcopy(vor_); zw_['schalten']['kontakte'][1]['ziel'] = 'ps'; zw_['ziel']['fuehler'].append({'id': 'ps', 'entities': ['sensor.ps']}); zw_['ziel']['plus_k'] = 10

    def res2(an_, ww_, ps_, wort='gern'):
        return reserve_w(v_, {'switch.wa': {'state': an_}, 'switch.wb': {'state': 'off'}, 'sensor.wt': {'state': str(ww_)}, 'sensor.ps': {'state': str(ps_)}}, T0.timestamp(), {'geraete': [v_, zw_], 'absicht': {'ding_wp': {'jetzt': wort}}}, {})
    r_ = [res2('on', 45, 65), res2('on', 65, 45), res2('off', 52, 65), res2('off', 52, 65, 'vorladen')]
    chk('LS48 der Speicher der naechsten Stufe ist warm -> 0; vorladen zaehlt plus_k (%s)' % r_, r_ == [0.0, 1300.0, 0.0, 2200.0])
    alt_ = copy.deepcopy(v_); alt_['woraus']['gern']['ueberschuss'].pop('bezug_zaehlt')
    chk('LS40b ein Geraet ohne bezug_zaehlt reserviert wie bisher', res('off', 'off', 52, alt_) == 2000.0 and 'sensor.wt' in entities_des_geraets(v_, um_) and 'sensor.wt' not in entities_des_geraets(alt_, um_))


def _ba_testgeraet(entity='water_heater.test_ww', **k):   # BETRIEBSART_V1 (Selbsttest): Warmwasser-WP mit Betriebsarten, neutrale Entities
    g = {'fassung': 'GERAET_V1', 'id': 'ww', 'stellweg': 'ding_ww', 'name': 'Test-WW', 'rang': 48, 'vorlage': 'eigener_schalter',
         'ha_regel': ['automation.test_ww_regel'], 'ha_regel_ids': ['test_ww_regel_id'],
         'schalten': {'art': 'betriebsart', 'entity': entity, 'normal': 'off', 'stufen': [{'id': 'wp', 'wert': 'heat_pump'}, {'id': 'stab', 'wert': 'electric'}],
                      'ziel': 'ww', 'profil': None},
         'leistung': {'art': 'stufen', 'w': [500, 2000], 'messung': 'sensor.test_ww_w'},
         'ziel': {'art': 'temperatur_halten', 'fuehler': [{'id': 'ww', 'entities': ['sensor.test_ww_t'], 'wahl': 'erster', 'bereich': [0, 95]}],
                  'soll': 55, 'hysterese_k': 5, 'plus_k': 5},
         'woraus': {'noetig': {'immer': False, 'ohne_plan': False}, 'budget': None,
                    'gern': {'absicht': True, 'wenn': [], 'ueberschuss': {'ein_w': [600, 2300], 'aus_w': [200, 1500], 'netz_w': 'sensor.test_netz_w',
                                                                         'glaetten_min': 1, 'reserve': 0}}},
         'schutz': {'min_lauf_min': 0, 'pause_min': 0, 'starts_tag': None, 'zeitfenster': None, 'freigabe': None, 'sperren': [], 'hand_min': 60,
                    'frische_min': None, 'fremd_aus': [], 'ablauf_s': 900}}
    g.update(k)
    return g


def _selbsttest_ueberschuss(chk, tmp):   # P1-B39: Geraete, die nur Ueberschuss nehmen, mit einem Zaehler am Haus Minute fuer Minute gefahren (Regel und Netz im Kreis)
    def ger(i, **k):
        g = {'fassung': 'GERAET_V1', 'vorlage': 'eigener_schalter', 'id': i, 'stellweg': 'ding_' + i, 'rang': 70, 'name': i, 'leistung': {'art': 'fest', 'w': 2000, 'messung': None}, 'ziel': {'art': 'ueberschuss'},
             'schalten': {'art': 'schalter', 'normal': 'aus', 'profil': None, 'kontakte': [{'id': 'k', 'entity': 'switch.' + i, 'ziel': None}]},
             'woraus': {'noetig': {'immer': False, 'ohne_plan': False}, 'budget': None, 'gern': {'absicht': True, 'wenn': [], 'ueberschuss': {
                 'ein_w': [2200], 'aus_w': [2000], 'netz_w': 'sensor.netz', 'glaetten_min': 5, 'reserve': 'rang', 'bezug_zaehlt': True}}},
             'schutz': {'min_lauf_min': 5, 'pause_min': 5, 'starts_tag': None, 'zeitfenster': None, 'freigabe': None, 'sperren': [], 'hand_min': 60, 'frische_min': None, 'fremd_aus': [], 'ablauf_s': 600}}
        g.update(k)
        return g

    def fahren(G, frei, minuten=240, wort='gern', t0=None, aus_=(), einheit=None, dazu=None):   # aus_: stehen (gesperrt, Automatik aus); einheit: jedes misst sich selbst
        t = t0 or dt.datetime(2026, 6, 1, 10, 0).timestamp()
        an, Z, starts, kwh, bezug = dict((g['id'], False) for g in G), dict((g['id'], {}) for g in G), dict((g['id'], 0) for g in G), dict((g['id'], 0.0) for g in G), 0.0
        K_ = dict((i, {}) for i in an)   # was der Treiber dort in kanal.json schreibt
        for m in range(minuten):
            ueb = frei(m) if callable(frei) else frei
            W = dict(('switch.' + i, {'state': 'on' if an[i] else 'off'}) for i in an)
            W['sensor.netz'] = {'state': str(2000 * sum(an.values()) - ueb)}
            tag = dt.datetime.fromtimestamp(t).strftime('%Y-%m-%d')
            W.update(dazu or {})
            ruht = [g['id'] for g in G if g['id'] in aus_ or _ruht(g, Z[g['id']], K_[g['id']], t)]
            if einheit:
                for i in an:
                    W['sensor.%s_w' % i] = {'state': einheit[0] if an[i] else '0', 'attributes': {'unit_of_measurement': einheit[1]}}
            for g in G:
                i = g['id']
                if i in aus_:
                    continue
                E = entscheide(g, W, None if wort is None else {'wort': g.get('wort', wort), 'zusatz': {}}, Z[i], dt.datetime.fromtimestamp(t, dt.timezone.utc),
                               {'geraete': G, 'rollen': {}, 'ruht': ruht, 'absicht': dict((x['stellweg'], {'jetzt': x.get('wort', wort), 'naechste': x.get('wort', wort)}) for x in G)})
                Z[i], n = E['zustand'], E['soll'].get('k') == 'on'
                K_[i] = {'stand': rahmen.iso(dt.datetime.fromtimestamp(t, dt.timezone.utc)), 'betrieb': 'scharf', 'teile': E['teile']}
                kz = Z[i].setdefault('g_kontakte', {}).setdefault('k', {})
                if n != an[i]:
                    kz['lauf_start' if n else 'aus_seit'] = t
                    kz.pop('aus_seit' if n else 'lauf_start', None)
                    starts[i] += 1 if n else 0
                    if n:
                        kz['starts'] = [tag, kz['starts'][1] + 1 if (kz.get('starts') or [0])[0] == tag else 1]
                an[i] = n
                kwh[i] += 2.0 / 60 if n else 0.0
            bezug += max(0.0, 2000 * sum(an.values()) - ueb) / 60000.0
            t += 60
        return bezug, starts, dict((i, round(x, 1)) for i, x in kwh.items())
    b, s, k = fahren([ger('a'), ger('b')], 2500)
    chk('UE1 GLEICHER_RANG_V1: zwei Geraete mit demselben Rang, Ueberschuss fuer eines -> eines laeuft durch, kein Netzstrom (%.2f kWh, %s, %s)' % (b, s, k), b < 0.05 and s == {'a': 1, 'b': 0})
    b, s, k = fahren([ger('b'), ger('a')], 4600)
    chk('UE2 reicht es fuer beide, laufen beide (%.2f kWh, %s, %s)' % (b, s, k), b < 0.05 and s == {'a': 1, 'b': 1})
    b, s, k = fahren([ger('a')], lambda m: 3000 if m < 30 else 0)
    chk('UE3 Sonne weg -> aus, hoechstens die Glaettung aus dem Netz (%.2f kWh, %s)' % (b, k), b < 0.25 and k['a'] < 1.5)
    g = ger('a')
    g['woraus']['gern']['absicht'] = False
    r_ = [fahren([g], 3000, 60, w_)[2]['a'] > 1.5 for w_ in ('gern', 'frei', None)] + [fahren([g], 3000, 60, 'aus')[2]['a'], fahren([g], 0, 60)[2]['a'], fahren([ger('a')], 3000, 60, 'frei')[2]['a']]
    chk('UE4 AUCH_OHNE_PLAN_V1: "Nur mit PV-Ueberschuss, auch ohne Plan" laeuft bei jedem Wort ausser aus und ohne Plan, nie ohne Sonne; sonst entscheidet das Wort (%s)' % r_, r_ == [True, True, True, 0.0, 0.0, 0.0])
    zv = {'art': 'waerme_verschieben', 'gefaelle_min_k': 5, 'quelle': {'id': 'quelle', 'entities': ['sensor.q'], 'wahl': 'erster', 'bereich': [0, 95]}, 'ziel': {'id': 'ziel', 'entities': ['sensor.z'], 'wahl': 'erster', 'bereich': [0, 95]},
          'hoechstens': {'noetig': 45, 'gern': 55, 'gern_gueltig': [40, 65]}}
    def pumpe(ziel_c, sonne, absicht, immer, wort='frei'):
        g_ = ger('a', ziel=zv)
        g_['woraus']['gern']['absicht'], g_['woraus']['noetig'] = absicht, {'immer': immer, 'ohne_plan': immer}
        return fahren([g_], 3000 if sonne else 0, 60, wort, dazu={'sensor.q': {'state': '70'}, 'sensor.z': {'state': str(ziel_c)}})[2]['a'] > 1.5
    r_ = [pumpe(40, False, False, False), pumpe(50, False, False, False), pumpe(40, True, False, False), pumpe(50, True, False, False), pumpe(56, True, False, False), pumpe(40, False, False, True), pumpe(40, False, True, False, 'gern')]
    chk('UE4b NIE_NETZ_V1: Waerme umpumpen "Nur mit PV-Ueberschuss (nie aus dem Netz)" steht ohne Sonne auch unter der noetigen Grenze, mit Sonne laeuft es bis zur oberen; "Wenn noetig" oder der Plan duerfen dort weiter (%s)' % r_, r_ == [False, False, True, True, False, True, True])
    b, s, k = fahren([ger('a', ziel={'art': 'ueberschuss', 'budget_kwh_tag': 1.0}), ger('b')], 2500)
    chk('UE5 TAGESMENGE_V1: 1 kWh am Tag, dann ist Schluss und das naechste Geraet bekommt den Ueberschuss (%s)' % k, 0.9 <= k['a'] <= 1.2 and k['b'] > 5.0 and b < 0.2)
    b, s, k = fahren([ger('a', ziel={'art': 'ueberschuss', 'budget_kwh_tag': 1.0})], 2500, 240, t0=dt.datetime(2026, 6, 1, 22, 0).timestamp())
    chk('UE6 TAGESMENGE_V1: ab Mitternacht zaehlt der neue Tag (%s)' % k, 1.9 <= k['a'] <= 2.3 and s['a'] == 2)
    r_ = []
    for x in (dict(wort='frei', ziel={'art': 'einmal', 'modus': 'start_planen'}), dict(wort='gern', ziel={'art': 'einmal'}, schalten={'art': 'empfehlung', 'normal': 'aus', 'profil': None}), dict(wort='frei')):
        g = ger('a', rang=60, **x)
        r_.append(fahren([ger('b'), g], 2500, 60, aus_=('a',) if 'ziel' in x and x['wort'] == 'gern' else ())[2]['b'] if g['schalten']['art'] == 'schalter' and g['ziel']['art'] != 'einmal' else
                  _will_ueberschuss(g, {'jetzt': x['wort'], 'naechste': x['wort']}))
    chk('UE8 RUHT_V1: nicht angemeldet, nur empfohlen oder vom Plan nur frei -> haelt dem naechsten nichts frei (%s)' % r_, r_[:2] == [False, False] and r_[2] > 1.5)
    N = [ger('a'), ger('b')]
    for g in N:
        g['woraus']['gern']['absicht'] = False
    b, s, k = fahren(N, 2500, wort=None)
    chk('UE9 RUHT_V1: zwei Geraete ohne Plan -> eines laeuft durch, kein Netzstrom (%.2f kWh, %s)' % (b, s), b < 0.05 and s == {'a': 1, 'b': 0})
    b, s, k = fahren([ger('a'), ger('b')], 2500, aus_=('a',))
    chk('UE10 RUHT_V1: steht das erste (Automatik aus), laeuft das zweite (%s)' % k, k['b'] > 7.0)
    r_ = [fahren([ger('a', leistung={'art': 'fest', 'w': 2000, 'messung': 'sensor.a_w'}, ziel={'art': 'ueberschuss', 'budget_kwh_tag': 1.0})], 2500, einheit=e_)[1:] for e_ in (('2000', 'W'), ('2', 'kW'), ('unavailable', 'W'))]
    chk('UE11 EIGEN_W_V1: Messung in W, in kW oder stumm -> dieselbe Tagesmenge, ein Start (%s)' % r_, all(x[0] == {'a': 1} and 0.9 <= x[1]['a'] <= 1.2 for x in r_))
    r_ = []
    for ziel, zus in (({'art': 'frist', 'alle_tage': 7, 'dauer_min': 120}, {'start': 'x', 'ende': 'y', 'frist': 'z', 'kosten_eur': None}), ({'art': 'frist'}, {'frist': 'z'}), ({'art': 'ueberschuss', 'speicher': 'd2'}, {'speicher': 'd2'}),
                      ({'art': 'ueberschuss'}, {'frist': 'z'}), ({'art': 'ueberschuss', 'speicher': None}, {'speicher': 'd2'})):
        g = ger('a', ziel=ziel)
        r_.append(rahmen.pruefe_faehig(GeraetTeil(None, g, 'ding_a'), {'wort': 'gern', 'zusatz': zus})[0] is None)
    chk('FRIST_AN_V1 (P1-B40): Aufgabe mit Frist und Ladeschalter eines Speichers nehmen die Zusaetze ihres Plans an, andere nicht (%s)' % r_, r_ == [True, True, True, False, False])
    w_ = dt.datetime(2026, 7, 9, 22, 30, tzinfo=dt.timezone.utc)
    chk('ORTSZEIT_V1 (P1-B40): Zeitfenster und Tag gelten in Ortszeit, auch wenn der Dienst in Weltzeit rechnet (%s)' % (_hhmm_lokal(w_),), _hhmm_lokal(w_) == _hhmm_lokal(w_.timestamp()) and (os.environ.get('TZ') != 'Europe/Berlin' or _hhmm_lokal(w_) == ('00:30', '2026-07-10')))
    r_ = []
    for ziel, stz in (({'art': 'frist', 'alle_tage': 7, 'dauer_min': 120}, None), ({'art': 'frist', 'alle_tage': 7, 'dauer_min': 120}, 6), ({'art': 'ueberschuss'}, None)):
        g = ger('a', ziel=ziel)
        s_ = _schutz_takt(g, {'k': 'on'}, {'k': False}, {'g_kontakte': {'k': {'starts': [_hhmm_lokal(w_)[1], 4]}}}, w_.timestamp(), w_, {'schutz.starts_tag': stz}, 'x', {})
        r_.append(s_['soll']['k'])
    chk('FRIST_AN_V1: ein Schalter, der von selbst abfaellt, geht am Pflichtlauf hoechstens viermal am Tag an (%s)' % r_, r_ == ['off', 'on', 'on'])
    g = ger('a', ziel={'art': 'frist', 'alle_tage': 7, 'dauer_min': 120})
    g['woraus']['gern']['ueberschuss'] = None
    r_ = [fahren([g], 0, 30, w_)[2]['a'] for w_ in ('gern', 'aus', None)]
    chk('FRIST_AN_V1: der Pflichtlauf laeuft auch ohne Sonne, wenn der Plan es sagt, sonst steht er (%s)' % r_, r_[0] >= 0.9 and r_[1:] == [0.0, 0.0])
    os.makedirs(os.path.join(tmp, 'ue', 'ding_a'), exist_ok=True)
    jz = time.time()
    G = [ger('a', ziel={'art': 'ueberschuss', 'budget_kwh_tag': 1.0}), ger('b')]
    r_ = []
    for tag, kwh in ((dt.datetime.fromtimestamp(jz).strftime('%Y-%m-%d'), 1.0), (dt.datetime.fromtimestamp(jz).strftime('%Y-%m-%d'), 0.9), ('2026-01-01', 5.0)):
        rahmen.atomar(os.path.join(tmp, 'ue', 'ding_a', 'zustand.json'), {'g_tag': {'tag': tag, 'kwh': kwh, 'um': jz}})
        r_.append(ruhende(G, G[1], os.path.join(tmp, 'ue'), jz))
    chk('UE7 TAGESMENGE_V1: wessen Menge heute erreicht ist, steht in seinem Zustand (%s)' % r_, r_ == [['a'], [], []])
    r_ = []
    for alter, betrieb, te_ in ((60, 'scharf', {'ueberschuss_stufe': 0}), (60, 'schatten', {'ueberschuss_stufe': 0}), (60, 'scharf', {}), (900, 'schatten', {}), (60, 'scharf', {'ueberschuss_stufe': 1, 'steht': 'Zeitfenster'}),
                                (60, 'scharf', {'ueberschuss_stufe': 1, 'steht': 'Starts'}), (60, 'scharf', {'ueberschuss_stufe': 1, 'takt_schutz': ['k: Mindestpause bis 12:00']})):
        rahmen.atomar(os.path.join(tmp, 'ue', 'ding_a', 'kanal.json'), {'stand': rahmen.iso(dt.datetime.fromtimestamp(jz - alter, dt.timezone.utc)), 'betrieb': betrieb, 'teile': te_})
        r_.append(ruhende(G, G[1], os.path.join(tmp, 'ue'), jz))
    chk('UE12 RUHT_V1: Automatik aus, gesperrt oder ausserhalb der Zeit -> ruht; wartet auf Sonne, macht Pause oder alter Stand -> nicht (%s)' % r_, r_ == [[], ['a'], ['a'], [], ['a'], ['a'], []])
    r_ = []
    for alter, phase, mess, seit in ((60, 'laeuft', None, 1200), (60, 'geplant', None, 1200), (900, 'laeuft', None, 1200), (60, 'laeuft', 'sensor.a_w', 1200), (60, 'laeuft', None, 120)):
        a_ = dict(ger('a'), schalten={'art': 'fernstart'}, ziel={'art': 'einmal', 'modus': 'fernstart'}, leistung=dict({'w': 2200}, **({'messung': mess} if mess else {})), woraus={})
        rahmen.atomar(os.path.join(tmp, 'ue', 'ding_a', 'kanal.json'), {'stand': rahmen.iso(dt.datetime.fromtimestamp(jz - alter, dt.timezone.utc)), 'betrieb': 'scharf', 'teile': {'einmal': {'phase': phase, 'start': rahmen.iso(dt.datetime.fromtimestamp(jz - seit, dt.timezone.utc))}}})
        r_.append(ruhende([a_, G[1]], G[1], os.path.join(tmp, 'ue'), jz))
    chk('UE13 LAEUFT_SCHON_V1: laeuft die Spuelmaschine ohne eigenen Zaehler, wird fuer sie nichts mehr freigehalten; geplant, alter Stand oder mit Zaehler, gerade erst gestartet -> doch (%s)' % r_, r_ == [['a'], [], [], [], []])
    r_ = []
    for betrieb in ('scharf', 'schatten'):
        rahmen.atomar(os.path.join(tmp, 'ue', 'ding_a', 'kanal.json'), {'stand': rahmen.iso(dt.datetime.fromtimestamp(jz, dt.timezone.utc)), 'betrieb': betrieb, 'status': 'OK', 'teile': {'ueberschuss_stufe': 0}})
        for _x in (0, 1):
            rahmen.atomar(os.path.join(tmp, 'ue', 'ding_a', 'kanal.json'), kanal_uebersprungen(os.path.join(tmp, 'ue'), 'ding_a', 'UEBERSPRUNGEN: Zeitbudget', dt.datetime.fromtimestamp(jz, dt.timezone.utc)))
        r_.append(ruhende(G, G[1], os.path.join(tmp, 'ue'), jz))
    chk('UE13 RUHT_V1: uebersprungene Laeufe sind keine ausgeschaltete Automatik, und eine ausgeschaltete bleibt es (%s)' % r_, r_ == [[], ['a']])
    r_ = []
    for ziele, starts in (((None, None), (1, 0)), ((None, None), (0, 1)), (('x', 'y'), (1, 0)), (('x', 'y'), (1, 1))):
        g = ger('a', schalten={'art': 'schalter', 'normal': 'aus', 'profil': None, 'kontakte': [{'id': 'k%d' % i, 'entity': 'switch.a%d' % i, 'ziel': z_} for i, z_ in enumerate(ziele)]})
        te_, jt_ = {}, dt.datetime.fromtimestamp(jz, dt.timezone.utc)
        zn_ = {'g_kontakte': dict(('k%d' % i, {'starts': [_hhmm_lokal(jt_)[1], n]}) for i, n in enumerate(starts))}
        _schutz_takt(g, {'k0': 'off', 'k1': 'off'}, {'k0': False, 'k1': False}, zn_, jz, jt_, {'schutz.starts_tag': 1}, 'x', te_)
        r_.append(te_.get('steht'))
    chk('UE17 RUHT_V1: hat die erste Stufe jedes Fuehlers ihre Starts verbraucht, geht heute nichts mehr an (%s)' % r_, r_ == ['Starts', None, None, 'Starts'])
    r_ = []
    zu_ = {'entity': 'input_boolean.zu', 'op': '==', 'wert': 'on', 'unlesbar': 'falsch', 'text': 'zu'}
    for x in ({'freigabe': zu_}, {'sperren': [dict(zu_, wert='off')]}, {'zeitfenster': [['02:00', '03:00']]}):
        g = ger('a')
        g['schutz'] = dict(g['schutz'], **x)
        b, s, k = fahren([g, ger('b')], 2500, dazu={'input_boolean.zu': {'state': 'off', 'attributes': {}}})
        r_.append((k['a'], k['b'], s['b'], b))
    chk('UE14 RUHT_V1: das erste ohne Freigabe, gesperrt, ausserhalb der Zeit -> das zweite laeuft durch (%s)' % r_, all(x[0] == 0 and x[1] > 7.0 and x[2] == 1 and x[3] < 0.05 for x in r_))
    r_ = []
    for t1_ in ('unavailable', '40', '60'):   # tot, zu kalt, warm genug
        g = ger('a', ziel={'art': 'temperatur_halten', 'soll': 50, 'hysterese_k': 2, 'fuehler': [{'id': 'ww', 'entities': ['sensor.a_t'], 'wahl': 'erster', 'bereich': [0, 95]}]})
        g['schalten']['kontakte'][0]['ziel'] = 'ww'
        b, s, k = fahren([g, ger('b')], 2500, dazu={'sensor.a_t': {'state': t1_}})
        r_.append((k['a'] > 7.0, k['b'] > 7.0, s['a'] + s['b'], b < 0.05))
    chk('UE18 FUEHLER_TOT_V1: kein Wert vom Fuehler oder warm genug -> das zweite laeuft durch; zu kalt -> das erste (%s)' % r_, r_ == [(False, True, 1, True), (True, False, 1, True), (False, True, 1, True)])
    g = ger('a')
    g['schutz'] = dict(g['schutz'], starts_tag=1)
    b, s, k = fahren([g, ger('b')], lambda m: 0 if 40 < m < 60 else 2500)
    chk('UE15 RUHT_V1: Starts des ersten verbraucht -> das zweite uebernimmt und pendelt nicht (%s, %s)' % (s, k), s['a'] == 1 and s['b'] <= 2 and k['b'] > 5.0)
    r_ = [fahren([ger('a', leistung={'art': 'fest', 'w': 2000, 'messung': 'sensor.a_w'}), ger('b')], 4600, einheit=e_)[1:] for e_ in (('2000', 'W'), ('2', 'kW'), ('unavailable', 'W'))]
    chk('UE16 EIGEN_W_V1: laeuft das erste und misst in kW oder gar nicht, laeuft das zweite trotzdem (%s)' % r_, all(x[0] == {'a': 1, 'b': 1} and x[1]['b'] > 7.0 for x in r_))


def _selbsttest_stromheizung(chk, tmp, mo):   # STROMHEIZUNG_V1: Nachtspeicher und Heizung mit Raumfuehler am Schalter
    tmp = os.path.join(tmp, 'stromheizung')
    sz = {'min_lauf_min': 5, 'pause_min': 5, 'starts_tag': None, 'zeitfenster': None, 'freigabe': None, 'sperren': [], 'hand_min': 60, 'frische_min': None, 'fremd_aus': [], 'ablauf_s': 600}
    kopf = {'fassung': 'GERAET_V2', 'ha_regel': [], 'ha_regel_ids': [], 'rang': 20, 'steller': 'ha_profil'}
    GN = dict(kopf, id='ns', name='Speicher', stellweg='ding_ns', leistung={'art': 'fest', 'w': 3000, 'messung': None}, ziel={'art': 'absicht'},
              schalten={'art': 'schalter', 'normal': 'an', 'profil': None, 'kontakte': [{'id': 'a', 'entity': 'switch.ns_a', 'ziel': None}, {'id': 'b', 'entity': 'switch.ns_b', 'ziel': None}]},
              woraus={'noetig': {'immer': True, 'ohne_plan': False}, 'gern': {'absicht': True, 'wenn': []}, 'budget': None}, schutz=dict(sz, min_lauf_min=10, pause_min=10, hand_min=720),
              waerme={'bauart': 'speicher', 'kw': 3, 'voll_h': 8})
    GR = dict(kopf, id='ra', name='Raum', stellweg='ding_ra', leistung={'art': 'fest', 'w': 2000, 'messung': None},
              ziel={'art': 'temperatur_halten', 'soll': 20, 'hysterese_k': 0.3, 'plus_k': 1.5, 'fuehler': [{'id': 'raum', 'wahl': 'erster', 'bereich': [-20, 50], 'entities': [{'entity': 'sensor.ra_t', 'max_alter_h': 3}]}]},
              schalten={'art': 'schalter', 'normal': 'aus', 'profil': None, 'kontakte': [{'id': 'h', 'entity': 'switch.ra', 'ziel': 'raum'}]},
              woraus={'noetig': {'immer': True, 'ohne_plan': True}, 'gern': {'absicht': True, 'wenn': []}, 'budget': None}, schutz=dict(sz), waerme={'bauart': 'raum', 'kw': 2, 'plus_k': 1.5})
    scharf_ = {}
    zus = {'bauart': 'speicher', 'inhalt_pct': 40, 'kw': 3.0}

    class Welt(object):
        def __init__(self, g, **start):
            self.g, self.n = g, g['stellweg']
            self.o = tempfile.mkdtemp(prefix='w_', dir=tmp)
            self.h = HaAttrappe(T0.timestamp() - 3600)   # seit einer Stunde unveraendert
            for e_, v_ in start.items():
                self.h.setze(e_.replace('__', '.'), v_)
            self.h.t += 3600
            os.makedirs(os.path.join(self.o, self.n))
            open(os.path.join(self.o, self.n, rahmen.MARKER), 'w').close()
            self.ap = os.path.join(self.o, 'absicht.json')
            self.an = type('A', (), {'ST': 'ha_profil'})()
            normal = {'wort': 'normal' if normal_an(g) else 'aus', 'zusatz': {}, 'text': 'x'}
            self.an.stellweg = lambda name: {'name': name, 'platz': None, 'steller': self.an.ST, 'normal': dict(normal), 'schutz': [{'name': 'herzschlag', 'text': 'x'}, {'name': 'fremder_wert', 'text': 'x'}]}
            self.an.nicht_scharf = lambda: {}
            self.teil = None

        def lauf(self, wort=None, minuten=1, t_c=None, plan_alt=False, scharf=True, ab_fest=False, fehlt=False, dazu=None):
            for i in range(minuten):
                if t_c is not None:
                    self.h.setze('sensor.ra_t', t_c)
                jetzt_ = dt.datetime.fromtimestamp(self.h.t, dt.timezone.utc)
                rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'um': rahmen.iso(jetzt_)})
                if wort:
                    ab = T0 - dt.timedelta(hours=1) if ab_fest else jetzt_ - dt.timedelta(minutes=1)
                    z_ = {'ab': rahmen.iso(ab), 'bis': rahmen.iso(jetzt_ + dt.timedelta(minutes=30)), 'wort': wort, 'zusatz': dict(zus, **(dazu or {})), 'grund': {'text': 'test'}}
                    st_ = jetzt_ - dt.timedelta(hours=9) if plan_alt else jetzt_
                    rahmen.atomar(self.ap, {'fassung': rahmen.ABSICHT_FASSUNG, 'verteiler': 'TEST', 'stand': rahmen.iso(st_), 'status': 'OK', 'plan_status': 'OK',
                                            'stellwege': {'ding_x' if fehlt else self.n: {'platz': None, 'status': 'OK', 'zeilen': [z_], 'zusatz': dict(zus, rang=20)}}})
                elif os.path.exists(self.ap):
                    os.remove(self.ap)
                self.teil = teil_neu(self.h, self.g, self.n, uhr=self.h.uhr, schlaf=lambda s_: None, mono=self.h.uhr, motor_ordner=mo)
                self.k = geraet_lauf(self.g, self.h, scharf, self.o, self.ap, jetzt_, self.an, [self.g], self.teil)
                self.h.t += 60
            return self.an_()

        def an_(self):
            return ''.join('1' if self.h.z[k_['entity']]['state'] == 'on' else '0' for k_ in self.g['schalten']['kontakte'])
    os.makedirs(tmp, exist_ok=True)
    alt_ = globals()['motor_scharf_grund'], globals()['motor_sofort']
    globals()['motor_scharf_grund'] = lambda n, wp=False: scharf_.get('grund')
    globals()['motor_sofort'] = lambda n, wp=False: bool(scharf_.get('grund'))
    try:
        w = Welt(GN, switch__ns_a='on', switch__ns_b='on')
        r_ = [w.lauf('frei', 12), w.lauf('aus'), w.k['stellt_hier'], w.lauf('gern', 1), w.k['grund'], w.lauf('aus', 15), w.lauf('frei')]
        chk('SH1 Nachtspeicher: frei an, aus schaltet beide Schalter ab, gern und frei wieder an, Zusaetze des Plans gelten als Auskunft (%s)' % r_,
            r_ == ['11', '00', {'switch.ns_a': 'off', 'switch.ns_b': 'off'}, '11', 'Speicherheizung laedt nach Plan', '00', '11'] and w.k['grund'] == 'Speicherheizung bleibt an')
        w = Welt(GN, switch__ns_a='on', switch__ns_b='on')
        r_ = [w.lauf('aus'), w.lauf(None), w.lauf('aus', 12), w.lauf('aus', 1, plan_alt=True)]
        chk('SH2 Nachtspeicher ohne Absicht und mit altem Plan -> an (%s)' % r_, r_[0] == '00' and r_[1] == '11' and r_[2] == '00' and r_[3] == '11')
        w = Welt(GN, switch__ns_a='on', switch__ns_b='on')
        w.lauf('aus', 5); scharf_['grund'] = 'Not-Aus'; r_ = w.lauf('aus'); scharf_.clear()
        chk('SH3 Nachtspeicher: Not-Aus stellt auf an (%s)' % w.k['status'], r_ == '11' and 'RUECKZUG' in w.k['status'])
        w = Welt(GN, switch__ns_a='on', switch__ns_b='on')
        w.lauf('aus', 5); w.h.setze('switch.ns_a', 'on'); r_ = [w.lauf('aus', 600), w.k['grund'], w.lauf('aus', 130)]
        chk('SH4 Nachtspeicher: jemand schaltet einen Schalter wieder an -> der bleibt an und ruht 12 h, danach gilt der Plan (%s)' % r_, r_[0] == '10' and 'a: Hand ruht' in r_[1] and r_[2] == '00')
        w = Welt(GN, switch__ns_a='on', switch__ns_b='on')
        w.lauf('aus', 3); w.h.t += 240; w.h.setze('switch.ns_a', 'on'); w.h.setze('switch.ns_b', 'on'); r_ = w.lauf('aus', 2)
        chk('SH5 nach einer Laufluecke hat der Schutz in Home Assistant angeschaltet -- keine Hand, der Plan gilt weiter (%s)' % w.k['grund'], r_ == '00')
        w = Welt(GN, switch__ns_a='off', switch__ns_b='off')
        r_ = [w.lauf('frei', 1), w.k['grund'], w.k.get('wort')]
        w = Welt(GN, switch__ns_a='off', switch__ns_b='off')
        scharf_['grund'] = OHNE_EINTRAG; r_ += [w.lauf('frei', 700, scharf=False)]; scharf_.clear(); r_ += [w.lauf('frei', 1), w.lauf('aus', 15), w.lauf('frei', 1)]
        chk('SH5b Nachtspeicher steht beim Einschalten der Automatik aus (Schalt-Test) -> die App schaltet ihn im ersten Lauf an, keine Hand; auch nach Stunden nur Auskunft (%s)' % r_,
            r_ == ['11', 'Speicherheizung bleibt an', None, '00', '11', '00', '11'])
        w.h.setze('switch.ns_a', 'off'); w.h.setze('switch.ns_b', 'off'); r_ = [w.lauf('gern', 60), w.k.get('wort'), w.k['grund']]
        scharf_['grund'] = OHNE_EINTRAG; r_ += [w.lauf('gern', 2, scharf=False)]; scharf_.clear(); r_ += [w.lauf('gern', 3), w.lauf('gern', 700)]
        chk('SH5c danach von Hand aus -> bleibt 12 h aus, das Fenster sagt aus und von Hand, zwei Minuten ohne Freigabe aendern das nicht (%s)' % r_,
            r_ == ['00', 'aus', 'von Hand ausgeschaltet -- die App wartet', '00', '00', '11'])
        w.h.setze('switch.ns_a', 'off'); w.h.setze('switch.ns_b', 'off'); r_ = [w.lauf('gern', 5)]; scharf_['grund'] = 'aus seit 10:00 (von app)'; r_ += [w.lauf('gern', 7, scharf=False)]; scharf_.clear(); r_ += [w.lauf('gern', 1)]
        chk('SH5d von Hand aus, dann Automatik aus- und wieder eingeschaltet -> die App uebernimmt (%s)' % r_, r_ == ['00', '00', '11'])
        w.h.t += 86400; w.lauf('gern', 2); w.h.setze('switch.ns_a', 'off'); w.h.setze('switch.ns_b', 'off'); w.lauf('gern', 5)
        scharf_['grund'] = 'Not-Aus'; r_ = [w.lauf('gern', 12, scharf=False)]; scharf_.clear(); r_ += [w.lauf('gern', 1)]
        scharf_['grund'] = OHNE_EINTRAG; w.lauf('gern', 1, scharf=False); scharf_.clear(); w.h.t += 900; r_ += [w.lauf('gern', 1)]
        chk('SH5g von Hand aus, dann zwoelf Minuten Not-Aus oder eine Laufluecke -> bleibt aus (%s)' % r_, r_ == ['00', '00', '00'])
        w.lauf('gern', 720)
        r_ = [w.lauf('aus', 1, dazu={'quatsch': 1}), w.k['status'][:9], w.k.get('wort'), w.k['grund']]
        chk('SH5e ein Zusatz, den der Treiber nicht kennt -> das Fenster sagt Fehler statt laeuft (%s)' % r_, r_ == ['11', 'ABGELEHNT', 'Fehler', 'Plan abgelehnt -- die App stellt nichts'])
        w = Welt(GN, switch__ns_a='on', switch__ns_b='on')
        r_ = w.lauf('aus', 1, dazu={'kwh_48h': 12.0, 'sonne_kwh_48h': 0.0, 'fehlt_kwh_48h': None, 'bedarf_quelle': 'gelernt', 'gezaehlt': True})
        chk('SH5f die Zeile, wie der Verteiler sie schreibt (Bedarf der naechsten 48 h) -> gestellt (%s)' % w.k['status'], r_ == '00' and w.k['status'].startswith('OK'))
        w = Welt(GR, switch__ra='off')
        r_ = [w.lauf('frei', 1, 19.6), w.k['grund'], w.lauf('frei', 6, 20.2), w.lauf('frei', 1, 20.3), w.k['grund'], w.lauf('frei', 9, 19.8), w.lauf('vorladen', 1, 20.4), w.k['grund'], w.lauf('vorladen', 6, 21.8), w.lauf('gern', 9, 20.1), w.lauf('gern', 1, 19.6)]
        chk('SH6 Raum: haelt 20 Grad mit 0,3 Hysterese, vorladen haelt 21,5 (%s)' % r_,
            r_ == ['1', 'heizt auf 20.0 Grad', '1', '0', 'warm genug oder ohne Temperatur-Bezug', '0', '1', 'heizt vor auf 21.5 Grad', '0', '0', '1'])
        w = Welt(GR, switch__ra='off')
        r_ = [w.lauf(None, 1, 18.0), w.lauf(None, 6, 20.5), w.lauf('aus', 9, 15.0)]
        chk('SH7 Raum: ohne Plan haelt er seine Temperatur, aus ist aus (%s, %s)' % (r_, w.k['grund']), r_ == ['1', '0', '0'] and w.k['grund'].startswith('Plan: aus'))
        w = Welt(GR, switch__ra='off')
        w.lauf('frei', 7, 18.0); r_ = [w.an_(), w.lauf('frei', 1, 'unavailable'), w.k['grund'], w.lauf('frei', 9, 'unavailable'), w.lauf('frei', 1, 18.0), w.lauf('frei', 178), w.lauf('frei', 3), w.k['grund'], w.lauf('frei', 9, 19.0)]
        chk('SH8 Raum: Fuehler tot oder 3 h ohne neuen Wert -> aus mit Grund, danach heizt er wieder (%s)' % r_,
            r_ == ['1', '0', 'Raumfuehler liefert keine Temperatur -- heizt nicht', '0', '1', '1', '0', 'Raumfuehler liefert keine Temperatur -- heizt nicht', '1'])
        w = Welt(GR, switch__ra='off')
        GB = json.loads(json.dumps(GR)); GB['ziel']['fuehler'][0]['entities'] = ['sensor.ra_t']   # so legte der Assistent sie bis 23.12.2026 an: ohne max_alter_h
        for name, g_ in (('mit', GR), ('ohne', GB)):
            w = Welt(g_, switch__ra='off'); w.lauf('frei', 7, 16.0); r_ = [w.lauf('frei', 170), w.lauf('frei', 12), w.k['grund']]
            chk('SH8b Raum, Fuehler %s max_alter_h bleibt auf 16 Grad stehen: nach 3 h aus mit Grund (%s)' % (name, r_), r_ == ['1', '0', 'Raumfuehler liefert keine Temperatur -- heizt nicht'])
            w = Welt(g_, switch__ra='off'); w.lauf('frei', 7, 16.0); r_ = ''
            for _i in range(300):   # lebt: derselbe Wert, jede Minute neu gemeldet -- Home Assistant bewegt dann nur last_reported
                w.h.z['sensor.ra_t']['lr'] = w.h.t; r_ += w.lauf('frei')
            chk('SH8c Raum, Fuehler %s max_alter_h meldet 5 h lang 16 Grad: heizt weiter (%d von 300 min)' % (name, r_.count('1')), r_ == '1' * 300)
        w = Welt(GR, switch__ra='off')
        w.lauf('frei', 3, 18.0); w.h.setze('switch.ra', 'off'); r_ = [w.lauf('frei', 58, 18.0), w.k['grund'], w.lauf('frei', 5, 18.0)]
        chk('SH9 Raum: von Hand aus bleibt eine Stunde aus, danach heizt die App wieder (%s)' % r_, r_[0] == '0' and r_[1] == 'von Hand ausgeschaltet -- die App wartet' and r_[2] == '1')
        w = Welt(GR, switch__ra='off')
        w.lauf('frei', 2, 25.0); w.h.setze('switch.ra', 'on'); r_ = [w.lauf('frei', 58, 25.0), w.lauf('frei', 9, 18.0), w.lauf('frei', 6, 25.0)]
        chk('SH10 Raum: von Hand an bleibt eine Stunde an, danach regelt die App (warm -> aus), keine endlose Hand (%s)' % r_, r_ == ['1', '1', '0'])
        w = Welt(GR, switch__ra='off')
        w.lauf('frei', 3, 18.0, ab_fest=True); w.h.t += 1200; r_ = [w.lauf('frei', 1, 18.0, ab_fest=True), w.lauf('frei', 8, 18.0, ab_fest=True)]
        chk('SH11 Raum: nach 20 min ohne Lauf einmal aus, dann heizt dieselbe Zeile wieder (%s, %s)' % (r_, w.k['grund']), r_ == ['0', '1'])
        w = Welt(GR, switch__ra='off')
        w.lauf('frei', 9, 18.0); scharf_['grund'] = 'Not-Aus'; r_ = w.lauf('frei', 1, 18.0); scharf_.clear()
        chk('SH12 Raum: Not-Aus schaltet aus (%s)' % w.k['status'], r_ == '0' and 'RUECKZUG' in w.k['status'])
        w = Welt(GR, switch__ra='off')
        r_ = [w.lauf('frei', 9, 18.0), w.lauf('frei', 1, 21.0, fehlt=True), w.lauf('frei', 9, 18.0, fehlt=True), w.lauf('frei', 1, 18.0, dazu={'fremd': 1}), w.k['status'][:6]]
        w5 = Welt(GR, switch__ra='off', sensor__ra_t=17.0)
        r5 = [w5.lauf('absenken', 6, t_c=17.0, dazu={'wert': 14}), w5.lauf('absenken', 6, t_c=13.5, dazu={'wert': 14}), w5.k['grund'], w5.lauf('absenken', 6, t_c=14.4, dazu={'wert': 14}), w5.lauf('frei', 6, t_c=17.0), w5.lauf('absenken', 6, t_c=22.0, dazu={'wert': 24}),
              w5.lauf(None, 6, t_c=17.0), w5.lauf('absenken', 6, t_c=17.0), w5.k['status'][:2]]
        chk('SH15 URLAUB_ALLE_V1 Raum: absenken haelt 14 Grad, danach und ohne Plan wieder 20, nie waermer als sein Soll; ohne Wert sein eigenes Soll (%s)' % r5, r5[:7] == ['0', '1', 'heizt auf 14.0 Grad (Urlaub)', '0', '1', '0', '1'] and r5[7:] == ['1', 'OK'])
        chk('SH14 Raum: fehlt er im Plan, regelt er weiter wie ohne Plan; eine abgelehnte Zeile laesst ihn nicht eingeschaltet stehen (%s)' % r_, r_ == ['1', '0', '1', '0', 'SCHUTZ'])
        go = copy.deepcopy(GN); go.pop('waerme')
        w = Welt(go, switch__ns_a='on', switch__ns_b='on')
        r_ = w.lauf('aus')
        chk('SH13 ohne Block waerme bleibt alles wie bisher: Zusatz abgelehnt, ziel absicht am Schalter ein Fehler (%s)' % w.k['status'], r_ == '11' and 'ABGELEHNT' in w.k['status']
            and entscheide(go, {}, {'wort': 'frei'}, {}, T0)['fehler'] is True and probe_art({'schalten': {'art': 'thermostat'}}) is None)
        # ---- WARMWASSER_PLAN_V1: Elektroboiler (gesperrt wird nur mit Temperatur) und Warmwasser-Waermepumpe ----
        zus.clear(); zus.update(t_c=52.0, kw=2.0, kwh_48h=9.0, sonne_kwh_48h=4.0, verbrauch_kwh_tag=5.0, verbrauch_quelle='test', gezaehlt=True, reicht_bis=None, hygiene=None)
        GW = dict(kopf, id='wb', name='Boiler', stellweg='ding_wb', leistung={'art': 'fest', 'w': 2000, 'messung': None}, ziel={'art': 'absicht'},
                  schalten={'art': 'schalter', 'normal': 'an', 'profil': None, 'kontakte': [{'id': 'b', 'entity': 'switch.wb', 'ziel': None}]},
                  woraus={'noetig': {'immer': True, 'ohne_plan': False}, 'gern': {'absicht': True, 'wenn': []}, 'budget': None}, schutz=dict(sz, hand_min=240),
                  wasser={'liter': 120, 'personen': 3, 'cop': 1, 'eigen_c': 55, 'eigen_k': 5, 'hoch_c': 65, 'netz': True, 'fuehler': 'sensor.ra_t', 'hygiene': None})
        chk('WW0 die Entity des Fuehlers wird gelesen, der Boiler zaehlt als eigene Bauart', 'sensor.ra_t' in entities_des_geraets(GW) and waerme_bauart(GW) == 'boiler')
        w = Welt(GW, switch__wb='on')
        r_ = [w.lauf('aus', 7, 60.0), w.lauf('aus', 3, 50.2), w.lauf('aus', 1, 50.0), w.k['grund'], w.lauf('aus', 20, 54.8), w.lauf('aus', 2, 55.0), w.lauf('vorladen', 9, 58.0), w.k['grund'], w.lauf('aus', 7, 58.0)]
        chk('WW1 Boiler: der Plan sperrt; so kalt wie mit dem eigenen Regler -> er heizt sofort, bis 55 Grad, ohne auf den Plan zu warten (%s)' % r_,
            r_ == ['0', '0', '1', 'Wasser 50.0 Grad -- heizt bis 55 Grad', '1', '0', '1', 'laedt nach Plan', '0'])
        w = Welt(GW, switch__wb='on')
        r_ = [w.lauf('aus', 7, 60.0), w.lauf('aus', 1, 'unavailable'), w.k['grund'], w.lauf('aus', 8, 60.0), w.lauf(None, 1, 60.0), w.lauf('aus', 7, 60.0), w.lauf('aus', 1, 60.0, plan_alt=True)]
        chk('WW2 Boiler: ohne Temperatur, ohne Plan oder mit altem Plan bleibt er an (%s)' % r_, r_ == ['0', '1', 'Fuehler liefert keine Temperatur -- bleibt an', '0', '1', '0', '1'])
        w = Welt(GW, switch__wb='on'); w.lauf('aus', 7, 60.0); r_ = [w.lauf('aus', 170), w.lauf('aus', 12)]
        chk('WW3 Boiler: der Fuehler meldet sich drei Stunden nicht -> an (%s)' % r_, r_ == ['0', '1'])
        w = Welt(GW, switch__wb='on'); r_ = [w.lauf('aus', 7, 45.0, dazu={'urlaub': True}), w.lauf('aus', 1, 9.8, dazu={'urlaub': True}), w.lauf('aus', 7, 15.0, dazu={'urlaub': True}), w.lauf('aus', 1, 15.0)]
        chk('WW4 Boiler im Urlaub: kuehlt aus bis 10 Grad, danach gilt wieder die Untergrenze (%s)' % r_, r_ == ['0', '1', '0', '1'])
        w = Welt(GW, switch__wb='on'); w.lauf('aus', 7, 60.0); w.h.setze('switch.wb', 'on'); r_ = [w.lauf('aus', 200, 60.0), w.k['grund'], w.lauf('aus', 60, 60.0)]
        chk('WW5 Boiler: von Hand eingeschaltet bleibt er vier Stunden an (%s)' % r_, r_[0] == '1' and 'Hand' in r_[1] and r_[2] == '0')
        w = Welt(GW, switch__wb='on'); w.lauf('aus', 7, 60.0); scharf_['grund'] = 'Not-Aus'; r_ = w.lauf('aus', 1, 60.0); scharf_.clear(); chk('WW6 Boiler: Not-Aus -> an', r_ == '1')
        GP = dict(kopf, id='wp', name='Warmwasser', stellweg='ding_wp', vorlage='ww_waermepumpe', leistung={'art': 'fest', 'w': 500, 'messung': None},
                  ziel={'art': 'temperatur_halten', 'soll': 55, 'hysterese_k': 5, 'fuehler': [{'id': 'ww', 'wahl': 'erster', 'bereich': [0, 95], 'entities': ['sensor.ra_t']}]},
                  schalten={'art': 'schalter', 'normal': 'aus', 'profil': None, 'kontakte': [{'id': 'e', 'entity': 'switch.wp', 'ziel': 'ww'}]},
                  woraus={'noetig': {'immer': False, 'ohne_plan': False}, 'gern': {'absicht': True, 'wenn': [], 'ueberschuss': {'ein_w': [600], 'aus_w': [500], 'netz_w': None, 'glaetten_min': 10, 'reserve': None, 'bezug_zaehlt': True}}, 'budget': None},
                  schutz=dict(sz), wasser={'liter': 300, 'personen': 4, 'cop': 3, 'eigen_c': 50, 'netz': True})
        w = Welt(GP, switch__wp='off')
        r_ = [w.lauf('vorladen', 1, 52.0), w.k['grund'], w.lauf('frei', 7, 52.0), w.lauf('vorladen', 7, 54.8), w.lauf('vorladen', 7, 54.8, dazu={'ziel_c': 61.5}), w.k['grund'], w.lauf('aus', 7, 52.0)]
        chk('WW7 Warmwasser-Waermepumpe: vorladen heizt ohne gemessenen Ueberschuss und auch knapp unter der Wunschtemperatur, frei und aus nicht, der Lauf gegen Legionellen geht darueber (%s)' % r_,
            r_ == ['1', 'laedt nach Plan', '0', '0', '1', 'heizt gegen Legionellen bis 61.5 Grad', '0'])
        w = Welt(GP, switch__wp='off'); r_ = [w.lauf('vorladen', 1, 54.0), w.lauf('vorladen', 7, 54.9), w.lauf('vorladen', 7, 55.0), w.lauf('vorladen', 7, 60.0, dazu={'ziel_c': 61.5}), w.lauf('vorladen', 7, 61.5, dazu={'ziel_c': 61.5})]
        chk('WW13 vorladen heizt bis zur Wunschtemperatur und nicht darueber hinaus, der Lauf gegen Legionellen bis zu seiner (%s)' % r_, r_ == ['1', '1', '0', '1', '0'])
        GO = json.loads(json.dumps(GP)); GO.pop('wasser'); zus.clear(); w = Welt(GO, switch__wp='off'); r_ = w.lauf('vorladen', 7, 48.0)
        chk('WW8 dieselbe ohne wasser: wie vorher nur mit gemessenem Ueberschuss (%s)' % w.k['grund'], r_ == '0')
        GO = json.loads(json.dumps(GP)); GO['woraus']['gern']['absicht'] = False; w = Welt(GO, switch__wp='off'); r_ = w.lauf('vorladen', 7, 48.0)
        chk('WW9 "Nur mit PV-Ueberschuss, auch ohne Plan" gilt weiter (%s)' % w.k['grund'], r_ == '0')
        v_ = {'schalten': {'art': 'schalter', 'normal': 'aus', 'profil': None, 'kontakte': [{'id': 'wp', 'entity': 'x.a#1', 'ziel': 'ww'}, {'id': 'heizstab', 'entity': 'x.a#2', 'ziel': 'ww'}]}, 'leistung': {'art': 'stufen', 'w': [500, 1500]}}
        G2 = dict(GP, **v_); W2 = {'x.a#1': {'state': 'off'}, 'x.a#2': {'state': 'off'}, 'sensor.ra_t': {'state': '50', 'attributes': {}, 'last_updated': dt.datetime.fromtimestamp(_epoch(T0), dt.timezone.utc).isoformat()}}
        r_ = [entscheide(G2, W2, {'wort': 'vorladen', 'zusatz': z_}, {}, T0)['soll'] for z_ in ({}, {'ziel_c': 61.5})]
        chk('WW10 mit zwei Stufen: der Heizstab nur gegen Legionellen (%s)' % r_, r_ == [{'wp': 'on', 'heizstab': 'off'}, {'wp': 'on', 'heizstab': 'on'}])
        W2['sensor.ra_t'].update(state='122', attributes={'unit_of_measurement': '\u00b0F'}); r_ = [entscheide(G2, dict(W2, **{'sensor.ra_t': dict(W2['sensor.ra_t'], state=x_)}), {'wort': 'vorladen'}, {}, T0)['soll']['wp'] for x_ in ('122', '132')]
        chk('WW14 der Fuehler misst in Fahrenheit: 122 sind 50 Grad, 132 sind genug (%s)' % r_, r_ == ['on', 'off'])
        w = Welt(GP, switch__wp='off'); r_ = [w.lauf('vorladen', 1, 50.0), w.lauf('vorladen', 170), w.lauf('vorladen', 12), w.k['grund'], w.lauf('vorladen', 7, dazu={'ziel_c': 61.5}), w.lauf('vorladen', 25, 50.0)]
        chk('WW15 der Fuehler bleibt stehen: nach drei Stunden heizt sie nicht hoeher, auch nicht gegen Legionellen (%s)' % r_, r_ == ['1', '1', '0', 'Fuehler liefert keine Temperatur -- heizt nicht hoeher', '0', '1'])
        GO = json.loads(json.dumps(GP)); GO['wasser']['netz'] = False; w = Welt(GO, switch__wp='off'); r_ = [w.lauf('vorladen', 7, 50.0), w.lauf('vorladen', 7, 50.0, dazu={'ziel_c': 61.5})]
        G3 = dict(G2, wasser=GO['wasser'], woraus=dict(G2['woraus'], gern={'absicht': True, 'wenn': [], 'ueberschuss': {'ein_w': [600, 2200], 'aus_w': [500, 2000], 'netz_w': 'sensor.nz', 'glaetten_min': 10, 'reserve': None}}))
        r_ += [entscheide(G3, dict(W2, **{'sensor.ra_t': dict(W2['sensor.ra_t'], state='122'), 'sensor.nz': {'state': x_, 'attributes': {}}}), {'wort': 'vorladen'}, {}, T0)['soll'] for x_ in ('-400', '-900', '-3000')]
        chk('WW16 ohne erlaubten Netzstrom: vorladen nur mit gemessenem Ueberschuss und ohne Heizstab, gegen Legionellen immer (%s)' % r_, r_ == ['0', '1', {'wp': 'off', 'heizstab': 'off'}, {'wp': 'on', 'heizstab': 'off'}, {'wp': 'on', 'heizstab': 'off'}])
        GO = json.loads(json.dumps(GP)); GO['ziel'] = {'art': 'absicht'}; GO['schalten']['kontakte'][0]['ziel'] = None; GO['wasser']['hoch_c'] = 55; w = Welt(GO, switch__wp='off')
        r_ = [w.lauf('vorladen', 1), w.k['grund'], w.lauf('frei', 7), w.lauf('vorladen', 7), w.lauf('aus', 7), w.lauf('vorladen', 7), w.lauf(None, 7)]
        chk('WW11 Warmwasser-Waermepumpe ohne Fuehler: der Plan schliesst und oeffnet den Eingang, die Temperatur haelt sie selbst (%s)' % r_, r_ == ['1', 'laedt nach Plan', '0', '1', '0', '1', '0'])
        GB = json.loads(json.dumps(GO)); GB['schalten'] = {'art': 'betriebsart', 'entity': 'water_heater.wp', 'normal': 'eco', 'ziel': None, 'stufen': [{'id': 'wp', 'wert': 'performance'}, {'id': 'heizstab', 'wert': 'high_demand'}]}
        GB['leistung'] = {'art': 'stufen', 'w': [500, 1500]}; W3 = {'water_heater.wp#1': {'state': 'off'}, 'water_heater.wp#2': {'state': 'off'}}
        r_ = [list(entscheide(betriebsart_virtuell(GB), W3, {'wort': o_, 'zusatz': z_}, {}, T0)['soll'].values()) for o_, z_ in (('vorladen', {}), ('vorladen', {'ziel_c': 61.5}), ('frei', {}))]
        chk('WW12 ohne Fuehler ueber die Betriebsart: Laden, Legionellen mit Heizstab, sonst die gewohnte (%s)' % r_, r_ == [['on', 'off'], ['on', 'on'], ['off', 'off']])
        w = Welt(GW, switch__wb='on'); r_ = [w.lauf('aus', 7, 52.0), w.lauf('vorladen', 7, 51.0), w.lauf('aus', 7, 52.0), w.lauf('aus', 7, 55.2), w.lauf('vorladen', 7, 57.0), w.lauf('aus', 7, 56.9), w.lauf('aus', 7, 53.0), w.lauf('vorladen', 7, 51.0), w.lauf('vorladen', 7, 57.0), w.lauf('aus', 7, 53.0)]
        chk('WW17 Boiler: angefangenes Laden heizt bis zur gewohnten Temperatur fertig, darueber endet es mit dem Plan und beginnt nicht von selbst neu (%s)' % r_, r_ == ['0', '1', '1', '0', '1', '0', '0', '1', '1', '0'])
        GR = dict(json.loads(json.dumps(GB)), ziel=json.loads(json.dumps(GP['ziel']))); GR.pop('wasser'); GR['schalten'].update(normal='off', ziel='ww', stufen=[{'id': 'wp', 'wert': 'heat_pump'}, {'id': 'heizstab', 'wert': 'performance'}]); GR['ziel']['hysterese_k'] = 12
        def ruhe(g_, *folge):   # -> 'Stufe' je Lauf; folge (Wort, Zusatz, Temperatur)
            zn_, L_ = {}, []
            for i_, (o_, z_, T_) in enumerate(folge):
                an_ = L_[-1] if L_ else 0
                W_ = {'water_heater.wp#%d' % (n_ + 1): {'state': 'on' if n_ < an_ else 'off'} for n_ in (0, 1)}
                if T_ is not None:
                    W_['sensor.ra_t'] = {'state': str(T_), 'attributes': {}, 'last_updated': dt.datetime.fromtimestamp(_epoch(T0) + 3600 * i_, dt.timezone.utc).isoformat()}
                e_ = entscheide(betriebsart_virtuell(g_), W_, {'wort': o_, 'zusatz': z_} if o_ else None, zn_, T0 + dt.timedelta(hours=i_)); zn_.update(e_['zustand']); L_.append(e_['stufe'])   # wie der Treiber: was fehlt, bleibt stehen
            return L_
        r_ = [ruhe(GR, ('gern', {}, 50), ('gern', {}, 45), ('gern', {}, 53), ('gern', {}, 55), ('gern', {}, 50)), ruhe(GR, (None, {}, 44), ('aus', {}, 54), ('gern', {}, None)), ruhe(GR, ('gern', {'urlaub': True}, 30), ('gern', {'urlaub': True}, 9)),
              ruhe(dict(GR, vorlage='heizkoerper'), ('gern', {}, 30)), ruhe(dict(GR, schalten=dict(GR['schalten'], normal='eco')), ('gern', {}, 30))]
        chk('WW18 RUHE_AUS_V1: heizt sie in ihrer gewohnten Betriebsart nicht, haelt die App das Wasser: auch ohne Sonne, ohne Plan und ohne Temperatur, im Urlaub nur gegen Frost; jedes andere Geraet wie vorher (%s)' % r_, r_ == [[0, 1, 1, 0, 0], [1, 1, 1], [0, 1], [0], [0]])
        def an_(T_, starts=0, netz=0, zu=None, wort='gern', g_=GR, an=0):
            W_ = {'water_heater.wp#1': {'state': 'on' if an else 'off'}, 'water_heater.wp#2': {'state': 'off'}, 'sensor.nz': {'state': str(netz), 'attributes': {}}, 'sensor.ra_t': {'state': str(T_), 'attributes': {}, 'last_updated': dt.datetime.fromtimestamp(_epoch(T0), dt.timezone.utc).isoformat()}}
            z_ = {'g_kontakte': {'wp': {'starts': [_hhmm_lokal(T0)[1], starts]}, 'heizstab': {}}}
            return entscheide(betriebsart_virtuell(g_), W_, {'wort': wort, 'zusatz': zu or {}}, z_, T0)['stufe']
        GS_ = json.loads(json.dumps(GR)); GS_['schutz']['starts_tag'] = 6; GS_['woraus']['gern']['ueberschuss'].update(ein_w=[600, 2200], aus_w=[500, 2000], netz_w='sensor.nz', bezug_zaehlt=False)
        r_ = [an_(51.9, 0, -900, g_=GS_), an_(52.1, 0, -900, g_=GS_), an_(51.9, 0, -3000, g_=GS_), an_(44, 0, -3000, g_=GS_), an_(44, 6, g_=GS_), an_(51.9, 6, -900, g_=GS_), an_(50, 6, zu={'ziel_c': 61.5}, wort='vorladen', g_=dict(GS_, wasser=dict(GP['wasser'], netz=False)))]
        chk('WW20 RUHE_AUS_V1: mit Sonne schon 3 Grad unter der Wunschtemperatur und mit beiden Stufen; die Starts am Tag halten kaltes Wasser und den Lauf gegen Legionellen nicht auf, die Sonne schon (%s)' % r_, r_ == [1, 0, 2, 2, 1, 0, 2])
        GN = dict(GR, wasser=dict(GP['wasser'], netz=False)); r_ = [ruhe(GN, ('vorladen', {}, 44), ('vorladen', {}, 51)), ruhe(dict(GR, wasser=GP['wasser']), ('vorladen', {}, 44), ('vorladen', {}, 54), ('aus', {}, 54)), ruhe(GN, ('vorladen', {'ziel_c': 61.5}, 58))]
        chk('WW19 dieselbe vorausgeplant: ohne Netzstrom faellt sie nicht unter die Grenze, der Plan laedt hoeher, gegen Legionellen beide Stufen (%s)' % r_, r_ == [[1, 0], [1, 1, 0], [2]])
    finally:
        globals()['motor_scharf_grund'], globals()['motor_sofort'] = alt_


def _selbsttest_sofort(chk, tmp):   # RUECKZUG_KARENZ_V1, NUR_ZEIGEN_V1: was ohne Karenz loslaesst, aus den Dateien des Motors
    o, alt_ = os.path.join(tmp, 'sofort'), os.environ.get(rahmen.MOTOR_ORDNER_ENV)
    os.makedirs(o)
    os.environ[rahmen.MOTOR_ORDNER_ENV] = o
    try:
        def lage(na=None, aus=()):
            rahmen.atomar(os.path.join(o, 'scharf.json'), {'fassung': 'SCHARF_V1', 'stellwege': {n: {'scharf': n not in aus, 'seit': '2026-12-24T10:00:00+01:00', 'von': 'T', 'grund': 't'} for n in ('g', 'wp')}})
            if os.path.exists(os.path.join(o, 'not_aus.json')):
                os.remove(os.path.join(o, 'not_aus.json'))
            if na is not None:
                rahmen.atomar(os.path.join(o, 'not_aus.json'), dict({'fassung': 'NOT_AUS_V1', 'seit': '2026-12-24T10:00:00+01:00', 'von': 'T'}, **na))
            return [motor_sofort('g'), motor_sofort('wp', True), motor_scharf_grund('g') is None, motor_scharf_grund('wp', True) is None]
        r_ = [lage(), lage({}), lage({'art': 'nur_zeigen'}), lage(aus=('g',)), lage(aus=('wp',))]
        chk('NZ1 sofort loslassen: Not-Aus nur das Geraet, "Nur zeigen" auch die Waermepumpe, Ausgeschaltetes nur sich selbst (%s)' % r_,
            r_ == [[False, False, True, True], [True, False, False, True], [True, True, False, False], [True, False, False, True], [False, True, True, False]])
    finally:
        if alt_ is None:
            os.environ.pop(rahmen.MOTOR_ORDNER_ENV, None)
        else:
            os.environ[rahmen.MOTOR_ORDNER_ENV] = alt_


def _selbsttest_betriebsart(chk, tmp, mo):   # BETRIEBSART_V1
    S = {'normal': 'off', 'stufen': [{'id': 'wp', 'wert': 'heat_pump'}, {'id': 'stab', 'wert': 'electric'}]}
    chk('BA1 ba_stufe: off 0, heat_pump 1, electric 2, unavailable None, eco fremd',
        [ba_stufe(S, x) for x in ('off', 'heat_pump', 'electric', 'unavailable', None, 'eco')] == [0, 1, 2, None, None, 'fremd'])
    G = _ba_testgeraet()
    v = betriebsart_virtuell(G)
    chk('BA2 virtuell: zwei gedachte Kontakte an der Fuehler-Gruppe ww, Art schalter, normal aus',
        v['schalten']['art'] == 'schalter' and [k['entity'] for k in v['schalten']['kontakte']] == ['water_heater.test_ww#1', 'water_heater.test_ww#2']
        and all(k['ziel'] == 'ww' for k in v['schalten']['kontakte']) and v['schalten']['normal'] == 'aus' and G['schalten']['art'] == 'betriebsart')
    chk('BA3 probe_art schalter, teil_neu BetriebsartTeil, ist_wp nein', probe_art(G) == 'schalter' and isinstance(teil_neu(HaAttrappe(0), G, 'ding_ww'), BetriebsartTeil)
        and not ist_wp(G))
    P_, _m = probe_eintrag({'fassung': PROBE_FASSUNG, 'stellwege': {'ding_ww': {'art': 'schalter', 'stufe': 2, 'seit': rahmen.iso(T0), 'bis': rahmen.iso(T0 + dt.timedelta(minutes=10))}}},
                           'ding_ww', 'schalter', T0.timestamp() + 1, 2)
    chk('BA4 Probe Stufe 2 von 2 gilt', P_ is not None and not P_.get('abgelehnt'))

    def scharf_an():
        rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'ding_ww': {'scharf': True, 'seit': rahmen.iso(T0), 'von': 'T'}}})

    class Anl(object):
        def __init__(self, steller='ha_profil'):
            self.steller = steller

        def stellweg(self, n):
            return {'name': n, 'platz': None, 'steller': self.steller, 'normal': {'wort': 'aus', 'zusatz': {}, 'text': 'aus'}, 'schutz': []}

        def nicht_scharf(self):
            return {}

    def welt(g, st='off', netz=-2500.0, w=0.0, t_ww=40.0, regel='off'):
        scharf_an()
        h = HaAttrappe(T0.timestamp())
        E = g['schalten']['entity']
        h.setze(E, st, operation_list=['off', 'heat_pump', 'electric', 'high_demand'], options=['off', 'heat_pump', 'electric', 'high_demand'])
        h.setze('sensor.test_netz_w', netz)
        h.setze('sensor.test_ww_w', w)
        h.setze('sensor.test_ww_t', t_ww)
        h.setze('automation.test_ww_regel', regel)
        o = tempfile.mkdtemp(dir=tmp)
        os.makedirs(os.path.join(o, 'ding_ww'))
        open(os.path.join(o, 'ding_ww', rahmen.MARKER), 'w').close()
        os.makedirs(os.path.join(mo, 'lauf'), exist_ok=True)
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'status': 'OK', 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc))})
        return h, o

    def absicht(h, o, wort):
        tt = dt.datetime.fromtimestamp(h.t, dt.timezone.utc)
        p = os.path.join(o, 'absicht.json')
        rahmen.atomar(p, {'fassung': rahmen.ABSICHT_FASSUNG, 'stand': rahmen.iso(tt), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {'ding_ww': {
            'platz': None, 'status': 'OK', 'zeilen': [{'ab': rahmen.iso(tt - dt.timedelta(minutes=1)), 'bis': rahmen.iso(tt + dt.timedelta(minutes=29)), 'wort': wort,
                                                     'zusatz': {}, 'grund': 'Test'}]}}})
        return p

    def lauf(g, h, o, wort='gern', teil=None, scharf=True, anl=None, rueckzug=False):
        os.makedirs(os.path.join(mo, 'lauf'), exist_ok=True)
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'status': 'OK', 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc))})
        tl = teil or teil_neu(h, g, 'ding_ww', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr)
        e = geraet_lauf(g, h, scharf, o, absicht(h, o, wort), dt.datetime.fromtimestamp(h.t, dt.timezone.utc), anl or Anl(), None, tl, rueckzug)
        return e, tl

    def kan(o):
        return rahmen.json_lesen(os.path.join(o, 'ding_ww', 'kanal.json'))[0] or {}

    def dn(h):
        return [(x[1], x[2], json.loads(x[3])) for x in h.log]
    E_ = 'water_heater.test_ww'
    h, o = welt(G)
    e, tl = lauf(G, h, o)
    k = kan(o)
    chk('BA5 gern, 2500 W Ueberschuss, kalt -> EIN Dienst set_operation_mode electric (%s)' % e['status'][:80],
        dn(h) == [('water_heater', 'set_operation_mode', {'entity_id': E_, 'operation_mode': 'electric'})] and e['status'].startswith('OK'))
    chk('BA6 Kanal: stufe 2, stellt_hier {entity: electric}, ist, betriebsart {normal off}, ablauf (%s)' % json.dumps(k.get('betriebsart')),
        k.get('stufe') == 2 and k.get('stellt_hier') == {E_: 'electric'} and k.get('ist') == {E_: 'electric'} and (k.get('betriebsart') or {}).get('normal') == 'off'
        and (k.get('betriebsart') or {}).get('soll') == 'electric' and k.get('ablauf'))
    h.schlaf(60)
    e, tl = lauf(G, h, o, teil=tl)
    chk('BA7 naechster Lauf steht, kein Dienst (%s)' % e['status'][:60], len(h.log) == 1 and e['status'].startswith('OK'))
    h.setze('sensor.test_netz_w', 0.0)
    h.setze('sensor.test_ww_w', 300.0)
    h.schlaf(120)
    e, tl = lauf(G, h, o, teil=tl)
    chk('BA8 Ueberschuss 300 W -> zurueck auf Stufe 1 heat_pump, ein Dienst (%s)' % e['status'][:60],
        len(h.log) == 2 and dn(h)[-1] == ('water_heater', 'set_operation_mode', {'entity_id': E_, 'operation_mode': 'heat_pump'}) and kan(o).get('stufe') == 1)
    h.setze('sensor.test_ww_t', 61.0)
    h.schlaf(60)
    e, tl = lauf(G, h, o, teil=tl)
    chk('BA9 warm genug -> normal off, ein Dienst (%s)' % e.get('grund'),
        len(h.log) == 3 and dn(h)[-1][2] == {'entity_id': E_, 'operation_mode': 'off'} and kan(o).get('stellt_hier') == {})
    # Hand: jemand stellt eine fremde Betriebsart -> das ganze Geraet ruht
    h.setze('sensor.test_ww_t', 40.0)
    h.setze('sensor.test_netz_w', -2500.0)
    h.setze(E_, 'high_demand')
    h.schlaf(60)
    e, tl = lauf(G, h, o, teil=tl)
    chk('BA10 fremde Betriebsart high_demand -> Hand, nichts gestellt (%s)' % e.get('grund'), len(h.log) == 3 and 'Hand ruht' in str(e.get('grund')))
    h.setze(E_, 'heat_pump')
    h.schlaf(60)
    e, tl = lauf(G, h, o, teil=tl)
    chk('BA11 Hand stellt heat_pump (unsere Stufe 1), Regel will 2 -> ruht weiter (%s)' % e.get('grund'), len(h.log) == 3 and 'Hand ruht' in str(e.get('grund')))
    h.schlaf(61 * 60)
    e, tl = lauf(G, h, o, teil=tl)
    chk('BA12 nach 61 min stellt der Treiber wieder: electric (%s)' % e['status'][:60], len(h.log) == 4 and dn(h)[-1][2].get('operation_mode') == 'electric')
    # Plan aus -> normal
    h.schlaf(60)
    e, tl = lauf(G, h, o, 'aus', teil=tl)
    chk('BA13 Plan aus -> off (%s)' % e.get('grund'), len(h.log) == 5 and dn(h)[-1][2].get('operation_mode') == 'off')
    # Hand: von electric (unser) auf heat_pump herunter -> auch Hand (am Schalter waere ein fremdes Aus keine)
    h9, o9 = welt(G)
    e, tl9 = lauf(G, h9, o9)
    h9.setze(E_, 'heat_pump')
    h9.schlaf(60)
    e, tl9 = lauf(G, h9, o9, teil=tl9)
    chk('BA13b electric -> heat_pump von Hand -> ruht, kein Dienst (%s)' % e.get('grund'), len(h9.log) == 1 and 'Hand ruht' in str(e.get('grund'))
        and kan(o9).get('stellt_hier') == {})
    h9.setze(E_, 'off')
    h9.schlaf(60)
    e, tl9 = lauf(G, h9, o9, teil=tl9)
    chk('BA13c dann von Hand aus -> ruht weiter bis hand_min (%s)' % e.get('grund'), len(h9.log) == 1)
    # BA_HAND_NORMAL_V1: electric (unser) -> der Mensch stellt off -> Hand, die App stellt nicht wieder electric
    h11, o11 = welt(G)
    e, tl11 = lauf(G, h11, o11)
    h11.setze(E_, 'off')
    h11.schlaf(60)
    e, tl11 = lauf(G, h11, o11, teil=tl11)
    chk('BA23 electric (unser) -> von Hand off -> ruht, kein Dienst (%s)' % e.get('grund'), len(h11.log) == 1 and 'Hand ruht' in str(e.get('grund')))
    # BA_SPAET_V1: unser Wert kommt erst nach der Frist an -> keine Hand, er gehoert uns
    h12, o12 = welt(G)
    e, tl12 = lauf(G, h12, o12)   # Stufe 2 electric
    h12.setze('sensor.test_netz_w', 0.0)
    h12.setze('sensor.test_ww_w', 300.0)
    h12.schlaf(120)
    e, tl12 = lauf(G, h12, o12, teil=tl12)   # Stufe 1 heat_pump, bestaetigt
    h12.setze('sensor.test_netz_w', -2500.0)
    h12.setze('sensor.test_ww_w', 0.0)
    h12.schlaf(120)
    h12.klebt.add(E_)
    e, tl12 = lauf(G, h12, o12, teil=tl12)   # Stufe 2 electric gesendet, nicht zurueckgelesen
    h12.klebt.discard(E_)
    h12.setze(E_, 'electric')
    h12.schlaf(60)
    e, tl12 = lauf(G, h12, o12, teil=tl12)
    chk('BA24 electric, heat_pump -> electric spaet angekommen -> unserer, keine Hand, stellt_hier electric (%s, %s, %s)' % (e.get('grund'), kan(o12).get('stellt_hier'), [x[3] for x in h12.log]),
        'Hand' not in str(e.get('grund')) and kan(o12).get('stellt_hier') == {E_: 'electric'}
        and [x[2].get('operation_mode') for x in dn(h12)] == ['electric', 'heat_pump', 'electric'])
    # FREMD: die HA-Regel ist an -> nichts
    h2, o2 = welt(G, regel='on')
    e, _ = lauf(G, h2, o2)
    chk('BA14 FREMD: HA-Regel an -> kein Dienst (%s)' % e['status'][:60], h2.log == [] and 'FREMD' in e['status'])
    # unlesbar -> FEHLER, nichts
    h3, o3 = welt(G, st='unavailable')
    e, _ = lauf(G, h3, o3)
    chk('BA15 Entity unavailable -> FEHLER, kein Dienst (%s)' % e['status'][:60], h3.log == [] and not e['status'].startswith('OK'))
    # Rueckzug: Steller nicht mehr ha_profil -> sofort zurueck auf normal
    h4, o4 = welt(G)
    e, tl4 = lauf(G, h4, o4)
    h4.schlaf(60)
    e, tl4 = lauf(G, h4, o4, teil=tl4, anl=Anl('eigen'), rueckzug=True)
    chk('BA16 Rueckzug (Steller eigen) -> EIN Dienst off (%s)' % e['status'][:70],
        [x[2].get('operation_mode') for x in dn(h4)] == ['electric', 'off'] and e['status'].startswith('RUECKZUG'))
    # Beenden: eigene Betriebsart -> normal
    h5, o5 = welt(G)
    e, tl5 = lauf(G, h5, o5)
    z5, _g = rahmen.json_lesen(os.path.join(o5, 'ding_ww', 'zustand.json'))
    b5 = tl5.beenden(z5)
    chk('BA17 Beenden -> ein Dienst off (%s)' % json.dumps(b5)[:80], b5.get('ok') and [x[2].get('operation_mode') for x in dn(h5)] == ['electric', 'off'])
    # select statt water_heater
    G6 = _ba_testgeraet('select.test_ww_modus')
    h6, o6 = welt(G6, netz=-1000.0)
    e, _ = lauf(G6, h6, o6)
    chk('BA18 select: 1000 W -> select_option heat_pump (%s)' % e['status'][:60],
        dn(h6) == [('select', 'select_option', {'entity_id': 'select.test_ww_modus', 'option': 'heat_pump'})])
    # Schatten: ohne --scharf nichts
    h7, o7 = welt(G)
    e, _ = lauf(G, h7, o7, scharf=False)
    chk('BA19 ohne --scharf -> kein Dienst', h7.log == [])
    # Schalter aus: GeraetTeil, FEHLER, nichts
    global BETRIEBSART
    alt_ = BETRIEBSART
    BETRIEBSART = False
    try:
        h8, o8 = welt(G)
        e, _ = lauf(G, h8, o8)
        chk('BA20 BETRIEBSART aus -> FEHLER, kein Dienst (%s)' % e['status'][:60], h8.log == [] and not e['status'].startswith('OK'))
    finally:
        BETRIEBSART = alt_
    # Mindestpause: Kontakt 1 fuehrt -- steht er in der Pause, bleibt das Geraet aus, auch wenn Kontakt 2 sie hinter sich hat
    G10 = _ba_testgeraet()
    G10['schutz'] = dict(G10['schutz'], pause_min=2)
    h10, o10 = welt(G10)
    h10.schlaf(200)
    e, t10 = lauf(G10, h10, o10)
    h10.setze('sensor.test_netz_w', 0.0)
    h10.setze('sensor.test_ww_w', 300.0)
    h10.schlaf(60)
    e, t10 = lauf(G10, h10, o10, teil=t10)
    h10.schlaf(180)
    e, t10 = lauf(G10, h10, o10, 'aus', teil=t10)
    n10 = len(h10.log)
    h10.setze('sensor.test_netz_w', -2500.0)
    h10.schlaf(60)
    e, t10 = lauf(G10, h10, o10, teil=t10)
    chk('BA22 Kontakt 1 in der Pause, Kontakt 2 nicht -> kein Dienst, bleibt off (%s; %s)' % (e.get('grund'), [x[3] for x in h10.log]),
        n10 == 3 and len(h10.log) == 3 and h10.zustand(E_)['state'] == 'off')
    # RUHE_AUSFALL_V1: gewohnt "off" -- was beim Ausfall der App gilt und was danach
    GA = _ba_testgeraet(vorlage='ww_waermepumpe', ha_regel=[], ha_regel_ids=[])
    AF = {'entity': E_, 'normal': 'off', 'soll': 'heat_pump'}

    def af(o_):   # seit = der letzte Lauf, in dem die App fuehrte
        a_ = dict(kan(o_).get('ausfall') or {}); return a_ if a_.pop('seit', 0) else 'ohne seit' if a_ else None

    def modi(h_):
        return [x[2].get('operation_mode') for x in dn(h_)]
    ha_, oa_ = welt(GA, t_ww=61.0)
    e, ta_ = lauf(GA, ha_, oa_, 'aus')
    r_ = [modi(ha_), af(oa_), kan(oa_).get('stellt_hier')]
    kanal_uebersprungen(oa_, 'ding_ww', 'UEBERSPRUNGEN: x')
    r_ += [af(oa_), [x_ for x_ in (G, dict(GA, schalten=dict(GA['schalten'], normal='eco'))) for h_, o_ in [welt(x_, t_ww=61.0)] if lauf(x_, h_, o_, 'aus') and 'ausfall' in kan(o_)]]
    h_, o_ = welt(GA, t_ww=61.0); lauf(GA, h_, o_, 'aus', scharf=False); r_.append('ausfall' in kan(o_))
    chk('BA25 RUHE_AUSFALL_V1: der Kanal nennt fuer den Ausfall die erste Stufe, auch wenn sie gerade aus ist; ohne Automatik und an anderen Geraeten fehlt das Feld (%s)' % r_, r_ == [[], AF, {}, AF, [], False])
    ha_.schlaf(1200); ha_.setze(E_, 'heat_pump'); ha_.schlaf(600)   # die App ist weg, Home Assistant stellt
    e, _ = lauf(GA, ha_, oa_, 'aus', teil=ta_); r_ = [modi(ha_), 'Hand' in str(e.get('grund')), af(oa_)]
    chk('BA26 RUHE_AUSFALL_V1: die App ist zurueck -- was Home Assistant gestellt hat, ist keine Hand, sie fuehrt weiter (%s, %s)' % (r_, e.get('grund')), r_ == [['off'], False, AF])
    r_ = []
    for vor_, warte_, nach_ in ((None, 0, 60), (None, 300, 60), ('hand', 1200, 600), (None, 1200, 600)):   # gleich danach, zu frueh fuer Home Assistant, eine Hand von vor dem Ausfall, eine andere Betriebsart
        h_, o_ = welt(GA, t_ww=61.0); _e, t_ = lauf(GA, h_, o_, 'aus')
        if vor_:
            h_.setze(E_, 'electric'); h_.schlaf(60); lauf(GA, h_, o_, 'aus', teil=t_)
        h_.schlaf(warte_ or 1); h_.setze(E_, 'high_demand' if warte_ == 1200 and not vor_ else 'heat_pump'); h_.schlaf(nach_)
        e, _ = lauf(GA, h_, o_, 'aus', teil=t_); r_.append((modi(h_), 'Hand ruht' in str(e.get('grund')), 'ausfall' in kan(o_)))
    chk('BA27 RUHE_AUSFALL_V1: Hand bleibt Hand (%s)' % r_, r_ == [([], True, False)] * 4)
    h_, o_ = welt(GA, t_ww=61.0); _e, t_ = lauf(GA, h_, o_, 'aus'); h_.schlaf(1200); h_.setze(E_, 'heat_pump'); h_.schlaf(600); lauf(GA, h_, o_, 'aus', teil=t_, anl=Anl('eigen'), rueckzug=True)
    chk('BA28 RUHE_AUSFALL_V1: ohne Automatik uebernimmt sie nichts und nimmt nichts zurueck (%s)' % modi(h_), modi(h_) == [])
    r_ = []
    for netz_ in (-1000.0, -2500.0):   # Stufe 1 bzw. Stufe 2 steht, dann war die App 40 min weg
        h_, o_ = welt(GA, netz=netz_); h_.schlaf(700); _e, t_ = lauf(GA, h_, o_); h_.schlaf(2400); lauf(GA, h_, o_, teil=t_); r_.append(modi(h_))
        h_, o_ = welt(GA, netz=netz_); h_.schlaf(700); _e, t_ = lauf(GA, h_, o_); z_, _g = rahmen.json_lesen(os.path.join(o_, 'ding_ww', 'zustand.json')); t_.beenden(z_); r_.append(modi(h_))
    chk('BA29 RUHE_AUSFALL_V1: nach einer Luecke und beim Beenden geht sie auf die erste Stufe, nie auf off (%s)' % r_, r_ == [['heat_pump'], ['heat_pump'], ['electric', 'heat_pump'], ['electric', 'heat_pump']])
    h_, o_ = welt(GA); h_.schlaf(700); _e, t_ = lauf(GA, h_, o_); h_.schlaf(60); lauf(GA, h_, o_, teil=t_, anl=Anl('eigen'), rueckzug=True)
    chk('BA30 RUHE_AUSFALL_V1: schaltet der Mensch die Automatik aus, gilt seine gewohnte Betriebsart (%s, %s)' % (modi(h_), kan(o_).get('ausfall')), modi(h_) == ['electric', 'off'] and 'ausfall' not in kan(o_))
    r_ = []
    for g_ in (GA, G):
        h_, o_ = welt(g_, t_ww=61.0); _e, t_ = lauf(g_, h_, o_, 'anheben'); r_.append(modi(h_))
        for _i in range(10):
            h_.schlaf(60); lauf(g_, h_, o_, 'anheben', teil=t_)
        r_.append(modi(h_))
    h_, o_ = welt(GA, netz=-1000.0); h_.schlaf(700); _e, t_ = lauf(GA, h_, o_); h_.schlaf(60); lauf(GA, h_, o_, 'anheben', teil=t_); r_.append(modi(h_))
    h_, o_ = welt(GA, t_ww=61.0); _e, t_ = lauf(GA, h_, o_, 'anheben')
    for i_ in range(12):   # ein Fuehler, der ab und zu eine Minute fehlt
        h_.schlaf(60); lauf(GA, h_, o_, 'anheben' if i_ in (5, 11) else 'aus', teil=t_)
    r_.append(modi(h_))
    h_, o_ = welt(GA, t_ww=61.0); _e, t_ = lauf(GA, h_, o_, 'aus')
    for i_ in range(36):   # dasselbe am Fuehler im Speicher; dann bleibt er weg
        h_.schlaf(60); h_.setze('sensor.test_ww_t', 'unavailable' if i_ in (5, 6, 12) or i_ > 25 else 61.0); lauf(GA, h_, o_, 'aus', teil=t_)
        if i_ in (25, 33):
            r_.append(modi(h_))
    r_.append(modi(h_))
    chk('BA31 RUHE_AUSFALL_V1: kann die Regel nicht rechnen, bleibt erst, was steht; dauert es, laedt sie, statt kalt zu werden (%s)' % r_, r_ == [[], ['heat_pump'], [], [], ['heat_pump'], [], [], [], ['heat_pump']])

    def eintrag(**k):
        rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'ding_ww': dict({'scharf': False, 'seit': rahmen.iso(T0), 'von': 'T'}, **k)}})
    r_ = []
    for fall_ in ('Motor', 'Marker', 'Datei', 'Mensch', 'Not-Aus', 'nie', 'Motor, Not-Aus', 'Motor, Tausch'):   # Automatik weg, waehrend sie laedt: nur ein Mensch bringt sie auf "off"
        h_, o_ = welt(GA, netz=-1000.0); h_.schlaf(700); _e, t_ = lauf(GA, h_, o_)
        na_, sj_ = os.path.join(mo, 'not_aus.json'), os.path.join(mo, 'scharf.json')
        if fall_ == 'Marker':
            os.remove(os.path.join(o_, 'ding_ww', rahmen.MARKER))
        elif fall_ == 'Datei':
            open(sj_, 'w').write('{')
        elif fall_ == 'Motor, Tausch':   # ein anderes Geraet am selben Platz hat nie jemand eingeschaltet
            zt_ = os.path.join(o_, 'ding_ww', 'zustand.json'); z_ = rahmen.json_lesen(zt_)[0]; rahmen.atomar(zt_, dict(z_, g_ruhe_e='water_heater.anders')); eintrag(von='Motor')
        elif 'Not-Aus' in fall_:
            if fall_ != 'Not-Aus':
                eintrag(von='Motor')
            rahmen.atomar(na_, {'fassung': rahmen.NOT_AUS_FASSUNG, 'seit': rahmen.iso(T0), 'von': 'T'})
        elif fall_ == 'nie':
            rahmen.atomar(sj_, {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {}})
        else:
            eintrag(von=fall_)
        s0_ = (kan(o_).get('ausfall') or {}).get('seit')
        for _i in range(12):
            h_.schlaf(60); lauf(GA, h_, o_, teil=t_, rueckzug=True)
        r_.append((fall_, modi(h_), af(o_), (kan(o_).get('ausfall') or {}).get('seit') in (s0_, None)))
        if fall_ == 'Motor':   # dann schaltet ein Mensch sie aus, und danach geht die Datei kaputt (der Motor schreibt sie neu)
            for v_ in ('T', 'Motor'):
                eintrag(von=v_); h_.schlaf(60); lauf(GA, h_, o_, teil=t_, rueckzug=True); r_.append((modi(h_), af(o_)))
        if os.path.exists(na_):
            os.remove(na_)
    HP, OF = ['heat_pump'], ['heat_pump', 'off']
    chk('BA32 RUHE_AUSFALL_V1: sperrt sich die App selbst, laedt sie weiter und nennt, seit wann sie nicht mehr fuehrt; ein Mensch, der ausschaltet, bekommt "off" (%s)' % r_,
        r_ == [('Motor', HP, AF, True), (OF, None), (OF, None), ('Marker', HP, AF, True), ('Datei', HP, AF, True), ('Mensch', OF, None, True), ('Not-Aus', OF, None, True), ('nie', OF, None, True), ('Motor, Not-Aus', OF, None, True), ('Motor, Tausch', OF, None, True)])
    h_, o_ = welt(GA, t_ww=61.0); _e, t_ = lauf(GA, h_, o_, 'aus'); eintrag(von='Motor')
    for _i in range(11):
        h_.schlaf(60); lauf(GA, h_, o_, 'aus', teil=t_, rueckzug=True)
    r_ = [modi(h_), af(o_)]; h_.setze(E_, 'heat_pump'); h_.schlaf(120); lauf(GA, h_, o_, 'aus', teil=t_, rueckzug=True); r_.append(modi(h_)); scharf_an(); h_.schlaf(60)
    e, _ = lauf(GA, h_, o_, 'aus', teil=t_); r_ += [modi(h_), 'Hand' in str(e.get('grund'))]
    chk('BA33 RUHE_AUSFALL_V1: gesperrt und "off": Home Assistant stellt, danach fuehrt die App wieder, das ist keine Hand (%s)' % r_, r_ == [[], AF, [], ['off'], False])
    h_, o_ = welt(GA, t_ww=61.0); _e, t_ = lauf(GA, h_, o_, 'aus'); eintrag(von='Motor'); r_ = []
    for i_ in range(90):   # Home Assistant stellt in der Selbstsperre; die Zeit laeuft weiter, und das Aus eines Menschen kommt danach noch an
        h_.schlaf(60); lauf(GA, h_, o_, 'aus', teil=t_, rueckzug=True)
        if i_ == 11:
            h_.setze(E_, 'heat_pump')
        if i_ in (13, 80):
            r_.append(af(o_))
        if i_ == 80:
            r_.append(modi(h_)); eintrag(von='T')
    r_ += [modi(h_), af(o_)]; scharf_an()
    chk('BA36 RUHE_AUSFALL_V1: hat Home Assistant in der Selbstsperre gestellt, stellt erst das Aus eines Menschen sie wieder auf "off" (%s)' % r_, r_ == [AF, AF, [], ['off'], None])
    h_, o_ = welt(GA, t_ww=61.0); _e, t_ = lauf(GA, h_, o_, 'aus'); h_.setze(E_, 'unavailable')
    for _i in range(15):
        h_.schlaf(60); lauf(GA, h_, o_, 'aus', teil=t_)
    h_.setze(E_, 'heat_pump'); h_.schlaf(30); e, _ = lauf(GA, h_, o_, 'aus', teil=t_)
    chk('BA34 RUHE_AUSFALL_V1: war nur das Geraet weg, ist das Laden danach eine Hand (%s, %s)' % (modi(h_), e.get('grund')), modi(h_) == [] and 'Hand ruht' in str(e.get('grund')))
    h_, o_ = welt(GA, t_ww=61.0)
    for _i in range(3):
        lauf(GA, h_, o_, 'aus', scharf=False, teil=t_); h_.schlaf(60)
    chk('BA35 RUHE_AUSFALL_V1: hat die App es nie gefuehrt, ist nichts ausgefallen (%s)' % kan(o_).get('ausfall'), 'ausfall' not in kan(o_))
    scharf_an()
    # ein gedachter Kontakt wird nie einzeln geschaltet
    try:
        _BaHa(h8).dienst('water_heater', 'turn_on', {'entity_id': 'x#1'})
        r_ = True
    except IOError:
        r_ = False
    b_ = _BaHa(h8); b_.sch = G['schalten']
    try:
        b_.dienst('water_heater', 'turn_on', {'entity_id': E_ + '#1'})
        r2_ = False
    except IOError as x_:
        r2_ = 'gedachter Kontakt' in str(x_)
    chk('BA21 Vermittler: Pseudo-Kontakt nie als Dienst, fremde Entity durchgereicht', r2_ and r_ is not None)


def _selbsttest_frist(chk):   # FRIST_V1: ziel art frist -- gern an, aus aus, frei aus (Normalzustand), Schalter aus -> FEHLER
    global FRIST
    G = dict(_hg_testgeraet(), id='fr', stellweg='ding_fr', vorlage='eigener_schalter',
             ziel={'art': 'frist', 'alle_tage': 7, 'dauer_min': 120, 'kwh': 3.0, 'fertig_bis': '17:00'})
    G['schalten'] = dict(G['schalten'], normal='aus')
    W = {'switch.test_hg': _w('off'), 'sensor.test_hg_w': _w(0.0)}
    e = entscheide(G, W, _zeile('gern', {'frist': True}), {}, T0, {})
    chk('FRIST F1 Wort gern -> an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'})
    e = entscheide(G, W, _zeile('aus'), {}, T0, {})
    chk('FRIST F2 Wort aus -> aus (%s)' % e['grund'], e['soll'] == {'stecker': 'off'})
    e = entscheide(G, W, _zeile('frei'), {}, T0, {})
    chk('FRIST F3 Wort frei -> aus, ohne Freigabe kein Lauf (%s)' % e['grund'], e['soll'] == {'stecker': 'off'})
    FRIST = False
    try:
        e = entscheide(G, W, _zeile('gern'), {}, T0, {})
        chk('FRIST F4 Schalter FRIST aus -> nie an (%s)' % e['grund'], e['soll'] != {'stecker': 'on'})
    finally:
        FRIST = True


def _selbsttest_v5(chk, D, tmp, mo):   # TREIBER_GERAET_V5 (Vertrag BAU2B_V1 par. 4)
    G = _hg_testgeraet()
    t0 = T0.timestamp()   # 12:00 lokal (+01:00); fertig_bis 18:00, dauer 120 -> Frist 16:00
    ANM = {'seit': rahmen.iso(T0 - dt.timedelta(minutes=2)), 'fertig_bis': None, 'von': 'Test'}

    def hw(an='off', w=0.0, t=None):
        return {'switch.test_hg': _w(an, t=t), 'sensor.test_hg_w': _w(w, t=t)}

    def ent(g, W, az, zn=None, t=None, anm=ANM, **u):
        uf = dict({'anmeldung': anm}, **u)
        return entscheide(g, W, az, zn or {}, t or T0, uf)
    # --- EINMAL_V1: die Regel (rein)
    e = ent(G, hw('on'), _zeile('frei'), anm=None)
    chk('EINMAL E1 ohne Anmeldung -> Normalzustand an, Kanal einmal null (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and 'keine Anmeldung' in e['grund']
        and e['teile'].get('einmal') is None and 'g_einmal' not in e['zustand'])
    st_ = rahmen.iso(T0 + dt.timedelta(hours=2, minutes=15))
    e = ent(G, hw('on'), _zeile('aus', {'start': st_, 'ende': rahmen.iso(T0 + dt.timedelta(hours=4, minutes=15)), 'kosten_eur': 0.12}))
    chk('EINMAL E2 Anmeldung + Wort aus -> aus, wartet auf den Start 14:15 (%s)' % e['grund'], e['soll'] == {'stecker': 'off'} and e['grund'] == 'wartet auf den Start 14:15'
        and (e['teile'].get('einmal') or {}).get('phase') == 'wartet' and (e['teile']['einmal'].get('fertig_bis') or '').startswith('2026-12-12T18:00'))
    z2 = e['zustand']
    e = ent(G, hw('off'), _zeile('gern'), z2)
    chk('EINMAL E3 Wort gern -> an, phase laeuft (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and e['teile']['einmal']['phase'] == 'laeuft' and e['teile']['einmal']['start'])
    z3 = e['zustand']
    e = ent(G, hw('on', 1.0), _zeile('aus', {'start': st_}), z3)
    chk('EINMAL E3b laeuft: ein spaeteres Wort aus schaltet nie ab (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and e['teile']['einmal']['phase'] == 'laeuft')
    e = ent(G, hw('off'), None, z2)
    chk('EINMAL E4 nicht frisch -> wartet auf den zuletzt geplanten Start (%s)' % e['grund'], e['soll'] == {'stecker': 'off'} and e['grund'] == 'kein frischer Plan -- wartet auf den zuletzt geplanten Start 14:15'
        and e['teile']['einmal']['phase'] == 'wartet')
    e = ent(G, hw('off'), None, z2, t=T0 + dt.timedelta(hours=2, minutes=16))
    chk('EINMAL E4b nicht frisch, die Startzeit ist da -> Normalzustand an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and 'kein frischer Plan' in e['grund'])
    e = ent(G, hw('on', 1.0), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(hours=3))}), e['zustand'], t=T0 + dt.timedelta(hours=2, minutes=17))
    chk('EINMAL E4d eine Minute spaeter ist der Plan wieder da und nennt einen anderen Start: nie wieder aus (%s)' % e['grund'], e['soll'] == {'stecker': 'on'})
    e = ent(G, hw('on'), None)
    e2 = ent(G, hw('off'), None, e['zustand'], t=T0 + dt.timedelta(minutes=EINMAL_PLAN_WARTE_MIN + 1))
    chk('EINMAL E4c nie ein Plan seit der Anmeldung: wartet %d min auf ihn, dann Normalzustand an (%s | %s)' % (EINMAL_PLAN_WARTE_MIN, e['grund'], e2['grund']), e['soll'] == {'stecker': 'off'} and e2['soll'] == {'stecker': 'on'})
    e = ent(G, hw('off'), _zeile('aus', {'start': st_}), z2, t=T0 + dt.timedelta(hours=4))
    chk('EINMAL E5 Frist (16:00) erreicht ohne Start -> an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and e['grund'].startswith('Frist')
        and e['teile']['einmal']['phase'] == 'laeuft')
    e = ent(G, hw('off'), _zeile('aus', {'start': st_}), z2, t=T0 + dt.timedelta(hours=3, minutes=59))
    chk('EINMAL E5b eine Minute vor der Frist -> noch aus', e['soll'] == {'stecker': 'off'})
    e = ent(G, hw('on', 300.0), _zeile('aus', {'start': st_}), z2)
    chk('EINMAL E6 Kontakt an und Messung ueber fertig_w -> laeuft, an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and e['teile']['einmal']['phase'] == 'laeuft')
    z6 = e['zustand']
    e = ent(G, hw('on', 2.0), _zeile('aus', {'start': st_}), z6, t=T0 + dt.timedelta(minutes=1))
    z7 = e['zustand']
    e = ent(G, hw('on', 2.0), _zeile('aus', {'start': st_}), z7, t=T0 + dt.timedelta(minutes=5, seconds=30))
    chk('EINMAL E7 4,5 min unter fertig_w -> laeuft noch', e['teile']['einmal']['phase'] == 'laeuft' and e['soll'] == {'stecker': 'on'})
    e = ent(G, hw('on', 2.0), _zeile('aus', {'start': st_}), e['zustand'], t=T0 + dt.timedelta(minutes=6))
    chk('EINMAL E7b 5 min unter fertig_w -> fertig, Normalzustand an (%s)' % e['grund'], e['teile']['einmal']['phase'] == 'fertig' and e['soll'] == {'stecker': 'on'}
        and e['grund'].startswith('fertig'))
    kw_ = lambda x_, u_='kW': {'switch.test_hg': _w('on'), 'sensor.test_hg_w': {'state': str(x_), 'attributes': {'unit_of_measurement': u_}, 'last_updated': rahmen.iso(T0)}}   # MESSUNG_KW_V1: 0,3 kW sind 300 W -- vorher galt es mitten im Lauf als fertig
    r_ = []
    for x_, u_ in ((0.3, 'kW'), (0.002, 'kW'), (0.0003, 'MW'), (2, 'W')):
        z_ = z6
        for m_ in (1, 5.5, 6):
            q_ = ent(G, kw_(x_, u_), _zeile('aus', {'start': st_}), z_, t=T0 + dt.timedelta(minutes=m_)); z_ = q_['zustand']
        r_.append(q_['teile']['einmal']['phase'])
    chk('EINMAL E7d MESSUNG_KW_V1: 0,3 kW und 0,0003 MW laufen, 0,002 kW und 2 W sind nach 5 min fertig (%s)' % r_, r_ == ['laeuft', 'fertig', 'laeuft', 'fertig'])
    e = ent(G, hw('on', 0.5), _zeile('aus', {'start': st_}), e['zustand'], t=T0 + dt.timedelta(minutes=8))
    chk('EINMAL E7c nach fertig bleibt Normalzustand, auch mit Wort aus', e['soll'] == {'stecker': 'on'} and e['teile']['einmal']['phase'] == 'fertig')
    e = ent(G, hw('on', 0.5), _zeile('aus', {'start': st_}), e['zustand'], anm=dict(ANM, seit=rahmen.iso(T0 + dt.timedelta(minutes=9))), t=T0 + dt.timedelta(minutes=10))
    chk('EINMAL E11 neue Anmeldung beginnt von vorn -> wartet, aus', e['teile']['einmal']['phase'] == 'wartet' and e['soll'] == {'stecker': 'off'})
    zh = dict(z2, g_kontakte={'stecker': {'geschrieben': 'on', 'fremd_an': t0 + 30}})
    e = ent(G, hw('on', 1.0), _zeile('aus', {'start': st_}), zh, t=T0 + dt.timedelta(minutes=1))
    chk('EINMAL E8 Hand (fremdes an nach dem Warten) zaehlt als gestartet -> an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and e['teile']['einmal']['phase'] == 'laeuft'
        and 'von Hand' in e['grund'])
    zh = dict(z2, g_kontakte={'stecker': {'geschrieben': 'on', 'fremd_an': t0 - 600}})
    e = ent(G, hw('on', 1.0), _zeile('aus', {'start': st_}), zh, t=T0 + dt.timedelta(minutes=1))
    chk('EINMAL E8b fremdes an VOR der Anmeldung ist kein Start -> aus', e['soll'] == {'stecker': 'off'} and e['teile']['einmal']['phase'] == 'wartet')
    e = ent(G, hw('on'), _zeile('frei'), z2, t=T0 + dt.timedelta(minutes=10))
    chk('EINMAL E9 Wort frei (Plan kennt die Anmeldung noch nicht) -> aus, wartet auf den Plan (%s)' % e['grund'], e['soll'] == {'stecker': 'off'} and e['grund'] == 'wartet auf den Plan')
    e = ent(G, hw('on'), _zeile('frei'), z2, t=T0 + dt.timedelta(minutes=21))
    chk('EINMAL E9b nach %d min ohne Startzeit -> Normalzustand an (%s)' % (EINMAL_PLAN_WARTE_MIN, e['grund']), e['soll'] == {'stecker': 'on'} and 'Plan ohne Startzeit' in e['grund'])
    Gf = dict(G, schutz=dict(G['schutz'], freigabe={'entity': 'input_boolean.test_hg_aktiv', 'op': '==', 'wert': 'on', 'unlesbar': 'falsch', 'text': 'Steuerung aus'}))
    e = ent(Gf, dict(hw('on'), **{'input_boolean.test_hg_aktiv': _w('off')}), _zeile('aus', {'start': st_}), z2)
    chk('EINMAL E10 Freigabe aus -> Normalzustand an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and e['grund'].startswith('aus von Hand'))
    Gs = dict(G, schutz=dict(G['schutz'], sperren=[{'entity': 'input_boolean.test_hg_sperre', 'op': '==', 'wert': 'on', 'unlesbar': 'falsch', 'text': 'Sperre'}]))
    e = ent(Gs, dict(hw('on'), **{'input_boolean.test_hg_sperre': _w('on')}), _zeile('aus', {'start': st_}), z2)
    chk('EINMAL E10b Sperre -> Normalzustand an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and e['grund'].startswith('gesperrt'))
    e = ent(G, hw('on'), _zeile('aus', {'start': st_}), z2, anm=dict(ANM, fertig_bis=rahmen.iso(T0 + dt.timedelta(hours=2, minutes=30))))
    chk('EINMAL E12 fertig_bis der Anmeldung (14:30) geht vor ziel.fertig_bis -> Frist 12:30, noch aus', e['soll'] == {'stecker': 'off'}
        and e['teile']['einmal']['fertig_bis'].startswith('2026-12-12T14:30'))
    e = ent(dict(G, ziel=dict(G['ziel'], fertig_bis='kaputt')), hw('on'), _zeile('aus', {'start': st_}), z2)
    chk('EINMAL E13 fertig_bis keine Uhrzeit -> FEHLER, Normalzustand an (%s)' % e['grund'], e['fehler'] and e['soll'] == {'stecker': 'on'})
    e = ent(dict(G, ziel=dict(G['ziel'], modus='empfehlung')), hw('on'), _zeile('aus'), {})
    chk('EINMAL E14 modus empfehlung: wie V4 (keine Regel EINMAL)', 'einmal' not in e['teile'])
    e = ent(G, hw('on', 0.0), {'ab': rahmen.iso(T0), 'bis': rahmen.iso(T0 + dt.timedelta(minutes=3)), 'wort': 'probe', 'zusatz': {'stufe': 1, 'trotz_sperre': False}}, z2)
    chk('EINMAL E15 Probe am Geraet start_planen: wie jeder Schalter (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and (e['teile'].get('probe') or {}).get('phase') == 'laeuft')
    # --- NORMAL_AN_V1 (rein)
    Gq = dict(G, ziel={'art': 'ueberschuss'})
    e = entscheide(Gq, hw('off'), None, {}, T0)
    chk('NORMAL_AN N1 keine frische Absicht -> Normalzustand an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and 'Normalzustand' in e['grund'])
    e = entscheide(dict(Gq, schalten=dict(Gq['schalten'], normal='aus')), hw('off'), None, {}, T0)
    chk('NORMAL_AN N1b normal aus -> wie V4 aus', e['soll'] == {'stecker': 'off'})
    e = entscheide(dict(Gq, ziel={'art': 'gibt_es_nicht'}), hw('off'), _zeile('gern'), {}, T0)
    chk('NORMAL_AN N2 FEHLER der Regel -> Normalzustand an', e['fehler'] and e['soll'] == {'stecker': 'on'})
    chk('NORMAL_AN N3 Profil-Geraet bleibt normal aus', not normal_an(dict(G, schalten=dict(G['schalten'], profil='x'))) and normal_an(G))
    # --- TAKT_NORMAL_AN_V1 (M1 der Zweitpruefung): bei normal an haelt der Takt-Schutz nie gegen 'on'
    tag0 = T0.strftime('%Y-%m-%d')
    Gz = dict(G, schutz=dict(G['schutz'], zeitfenster=[['22:00', '23:00']]))
    e = ent(Gz, hw('off'), None, anm=None)
    chk('TAKT_NORMAL_AN T1 12:00 ohne Anmeldung, Zeitfenster 22-23 -> an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and 'Zeitfenster' not in e['grund'])
    Gt = dict(G, schutz=dict(G['schutz'], starts_tag=1))
    e = ent(Gt, hw('off'), None, {'g_kontakte': {'stecker': {'starts': [tag0, 1], 'aus_seit': t0 - 7200}}}, anm=None)
    chk('TAKT_NORMAL_AN T2 starts_tag 1 erreicht, ohne Anmeldung -> an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and 'Starts heute' not in e['grund'])
    Gp = dict(G, schutz=dict(G['schutz'], pause_min=600))
    e = ent(Gp, hw('off'), None, {'g_kontakte': {'stecker': {'aus_seit': t0 - 60}}}, anm=None)
    chk('TAKT_NORMAL_AN T3 pause_min 600, aus seit 1 min, ohne Anmeldung -> an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and 'Mindestpause' not in e['grund'])
    e = ent(Gp, hw('off'), _zeile('gern'), dict(z2, g_kontakte={'stecker': {'aus_seit': t0 - 60}}))
    chk('TAKT_NORMAL_AN T3b Anmeldung + Wort gern, Pause laeuft -> Start trotzdem (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and e['grund'] == 'Start nach Plan')
    e = ent(Gz, hw('on'), _zeile('aus', {'start': st_}), z2)
    chk('TAKT_NORMAL_AN T4 Anmeldung + Wort aus: das Warten kommt aus dem Plan -> aus (%s)' % e['grund'], e['soll'] == {'stecker': 'off'} and e['grund'] == 'wartet auf den Start 14:15')
    Gl = dict(G, schutz=dict(G['schutz'], min_lauf_min=30))
    e = ent(Gl, hw('on'), _zeile('aus', {'start': st_}), dict(z2, g_kontakte={'stecker': {'lauf_start': t0 - 60}}))
    chk('TAKT_NORMAL_AN T5 Mindestlauf haelt nur an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and 'Mindestlauf bis' in e['grund'])
    PT = {'schutz.min_lauf_min': 0, 'schutz.pause_min': 600, 'schutz.starts_tag': None}
    Gn = dict(G, schalten=dict(G['schalten'], normal='aus'), schutz=dict(G['schutz'], zeitfenster=[['22:00', '23:00']]))
    for nm_, g_, zk_, pt_, w_ in (('Zeitfenster', Gn, {}, PT, 'ausserhalb der Zeitfenster'),
                                  ('Pause', dict(Gn, schutz=G['schutz']), {'aus_seit': t0 - 60}, PT, 'Mindestpause bis'),
                                  ('Starts', dict(Gn, schutz=G['schutz']), {'starts': [tag0, 1], 'aus_seit': t0 - 7200},
                                   dict(PT, **{'schutz.pause_min': 0, 'schutz.starts_tag': 1}), '1 Starts heute')):
        e = _schutz_takt(g_, {'stecker': 'on'}, {'stecker': False}, {'g_kontakte': {'stecker': zk_}}, t0, T0, pt_, 'x', {})
        chk('TAKT_NORMAL_AN T6 ohne normal an wie V5: %s haelt gegen an (%s)' % (nm_, e['grund']), e['soll'] == {'stecker': 'off'} and w_ in e['grund'])
        e = _schutz_takt(dict(g_, schalten=G['schalten']), {'stecker': 'on'}, {'stecker': False}, {'g_kontakte': {'stecker': zk_}}, t0, T0, pt_, 'x', {})
        chk('TAKT_NORMAL_AN T7 normal an: %s haelt nie gegen an (%s)' % (nm_, e['grund']), e['soll'] == {'stecker': 'on'} and e['grund'] == 'x')
    # --- QUELLEN_V1 (rein): Bad mit Akku/Netz
    B = _geraet(D, 'bad_hk')
    RO = {'soc': 'sensor.test_akku_soc', 'untergrenze': 'sensor.test_akku_ug', 'preis': 'sensor.test_preis', 'optimierung': 'kosten'}
    tag_ = T0.strftime('%Y-%m-%d')
    hv = [10.0] * 96
    hv[48] = 15.0   # 12:00 lokal = Viertel 48

    def qw(soc=85.0, ug=20.0, preis=True, **k):
        W = bad_welt(netz=500.0, **k)
        W['sensor.test_akku_soc'] = _w(soc)
        W['sensor.test_akku_ug'] = _w(ug)
        if preis:
            W['sensor.test_preis'] = _w(15, heute_viertel=hv, morgen_viertel=[], viertel_abruf=tag_ + 'T00:05:00+01:00')
        return W

    def qg(**gern):
        return dict(B, woraus=dict(B['woraus'], gern=dict(B['woraus']['gern'], **gern)))
    e = entscheide(B, qw(), _zeile('gern'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q0 ohne Felder: wie V4 (wartet auf Sonne, kein Teil quellen)', 'wartet auf Sonne' in e['grund'] and 'quellen' not in e['teile'])
    e = entscheide(qg(akku_bis_pct=80), qw(), _zeile('gern'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q1 Akku 85 >= max(80, 20) ohne PV-Ueberschuss -> laeuft (%s)' % e['grund'], e['stufe'] == 2 and 'Quelle Akku' in e['grund'])
    e = entscheide(qg(akku_bis_pct=80), qw(ug=90.0), _zeile('gern'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q1b Untergrenze des Hauses 90 ueber dem Wert -> nicht (%s)' % e['grund'], e['stufe'] == 0 and 'Akku unter 90 %' in e['grund'])
    e = entscheide(qg(akku_bis_pct=80), qw(soc=70.0), _zeile('gern'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q2 Akku 70 < 80 -> wartet auf Sonne (%s)' % e['grund'], e['stufe'] == 0 and 'wartet auf Sonne' in e['grund'])
    e = entscheide(qg(akku_bis_pct=80), qw(soc='unavailable'), _zeile('gern'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q3 Ladestand unlesbar -> Quelle aus, Grund nennt sie (%s)' % e['grund'], e['stufe'] == 0 and 'Akku als Quelle aus: Ladestand unlesbar' in e['grund'])
    e = entscheide(qg(akku_bis_pct=80), qw(), _zeile('gern'), {}, T0, {'rollen': dict(RO, untergrenze=None)})
    chk('QUELLEN Q3b Rolle Untergrenze fehlt -> Quelle aus (%s)' % e['grund'], e['stufe'] == 0 and 'Untergrenze des Hauses unlesbar' in e['grund'])
    e = entscheide(qg(netz_bis_ct=20), qw(), _zeile('gern'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q4 Viertelpreis 15 <= 20 -> laeuft (%s)' % e['grund'], e['stufe'] == 2 and 'Quelle Netz: 15 ct' in e['grund'])
    e = entscheide(qg(netz_bis_ct=12), qw(), _zeile('gern'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q4b Viertelpreis 15 > 12 -> nicht (%s)' % e['grund'], e['stufe'] == 0 and 'Strompreis 15 ct ueber 12 ct' in e['grund'])
    e = entscheide(qg(netz_bis_ct=20), qw(), _zeile('gern'), {}, T0, {'rollen': dict(RO, optimierung='netz')})
    chk('QUELLEN Q4c optimierung netz -> Netz wirkungslos, Grund nennt es (%s)' % e['grund'], e['stufe'] == 0 and 'Ziel wenig Netzstrom' in e['grund'])
    e = entscheide(qg(netz_bis_ct=20), qw(preis=False), _zeile('gern'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q4d Preis unlesbar -> Quelle aus (%s)' % e['grund'], e['stufe'] == 0 and 'Strompreis unlesbar' in e['grund'])
    e = entscheide(qg(netz_bis_ct={'entity': 'input_number.test_netz_ct', 'vorgabe': 20}), qw(), _zeile('gern'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q4e Verweis mit Vorgabe -> laeuft', e['stufe'] == 2)
    W_ = qw()
    W_['sensor.test_preis'] = _w(15, heute_viertel=hv, morgen_viertel=[], viertel_abruf='2026-12-10T00:05:00+01:00')
    e = entscheide(qg(netz_bis_ct=20), W_, _zeile('gern'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q4f Preisliste von vorgestern -> unlesbar', e['stufe'] == 0 and 'Strompreis unlesbar' in e['grund'])
    e = entscheide(qg(akku_bis_pct=80), qw(), _zeile('frei'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q5 Wort frei, Akku traegt -> laeuft (gern ohne Absicht)', e['stufe'] == 2)
    e = entscheide(qg(akku_bis_pct=80), qw(), _zeile('aus'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q5b Wort aus -> aus (die Quelle uebergeht den Plan nicht)', e['stufe'] == 0 and e['grund'].startswith('Plan: aus'))
    Bn = dict(B, woraus=dict(B['woraus'], noetig={'immer': False, 'ohne_plan': False, 'akku_bis_pct': 80}))
    e = entscheide(Bn, qw(), _zeile('frei'), {}, T0, {'rollen': RO})
    chk('QUELLEN Q6 noetig mit Akku -> laeuft als noetig (%s)' % e['grund'], e['stufe'] == 2 and 'noetig' in e['grund'])
    chk('QUELLEN Q7 hat_quellen nur mit Feld nicht null', hat_quellen(qg(akku_bis_pct=1)) and not hat_quellen(qg(akku_bis_pct=None, netz_bis_ct=None)) and not hat_quellen(B))
    chk('QUELLEN Q8 Viertelpreis aus dict-Eintraegen', viertelpreis({'p.x': _w(1, heute_viertel=[{'t': '00:00', 'ct': 7.5}] * 96, viertel_abruf=tag_ + 'T00:00:00+01:00')}, 'p.x', t0) == 7.5)
    # --- Lauf: EINMAL + NORMAL_AN am HA-Attrappe (Anmeldung, Hand, Rueckzug)

    class AnlQ(object):
        def __init__(self, steller='ha_profil', opt='kosten'):
            self.steller, self.opt = steller, opt

        def stellweg(self, n):
            return {'name': n, 'platz': None, 'steller': self.steller, 'normal': {'wort': 'aus', 'zusatz': {}, 'text': 'aus'}, 'schutz': []}

        def nicht_scharf(self):
            return {}

        def ent(self, r):
            return {'akku.soc': 'sensor.test_akku_soc', 'akku.floor_effektiv': 'sensor.test_akku_ug', 'preis.tibber': 'sensor.test_preis'}[r]

        def ziel(self, n):
            if n != 'optimierung':
                raise KeyError(n)
            return self.opt

    def motor_hg(h, scharf=True):
        os.makedirs(os.path.join(mo, 'lauf'), exist_ok=True)
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'status': 'OK', 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc))})
        rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'ding_hg': {'scharf': scharf, 'seit': rahmen.iso(T0), 'von': 'T'}}})

    def anm_datei(h, seit_s=-120.0, inhalt=None):
        p = os.path.join(mo, ANMELDUNG_DATEI)
        if inhalt is False:
            if os.path.lexists(p):
                os.remove(p)
            return
        rahmen.atomar(p, inhalt if inhalt is not None else {'fassung': ANMELDUNG_FASSUNG, 'stellwege': {'ding_hg': {
            'seit': rahmen.iso(dt.datetime.fromtimestamp(h.t + seit_s, dt.timezone.utc)), 'fertig_bis': None, 'von': 'Test'}}})

    def absicht_hg(h, o, wort, zus=None):
        tt = dt.datetime.fromtimestamp(h.t, dt.timezone.utc)
        p = os.path.join(o, 'absicht.json')
        rahmen.atomar(p, {'fassung': rahmen.ABSICHT_FASSUNG, 'stand': rahmen.iso(tt), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {'ding_hg': {
            'platz': None, 'status': 'OK', 'zusatz': {'rang': 60}, 'zeilen': [{'ab': rahmen.iso(tt - dt.timedelta(minutes=1)), 'bis': rahmen.iso(tt + dt.timedelta(minutes=14)),
                                                                             'wort': wort, 'zusatz': zus or {}, 'grund': 'Test'}]}}})
        return p
    h = HaAttrappe(t0)
    h.setze('switch.test_hg', 'on')
    h.setze('sensor.test_hg_w', 0.0)
    o = tempfile.mkdtemp(dir=tmp)
    os.makedirs(os.path.join(o, 'ding_hg'))
    open(os.path.join(o, 'ding_hg', rahmen.MARKER), 'w').close()
    tl = GeraetTeil(h, G, 'ding_hg', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr)

    def lauf_hg(ap=None, scharf=True, rueckzug=False, anl=None):
        return geraet_lauf(G, h, scharf, o, ap or os.path.join(o, 'keine.json'), dt.datetime.fromtimestamp(h.t, dt.timezone.utc), anl or AnlQ(), [G], tl, rueckzug)

    def kan_hg():
        return rahmen.json_lesen(os.path.join(o, 'ding_hg', 'kanal.json'))[0] or {}
    motor_hg(h)
    anm_datei(h, inhalt=False)
    e = lauf_hg()
    k = kan_hg()
    chk('EINMAL L1 ohne Anmeldung, Stecker an -> nichts geschrieben (Normalzustand an), Kanal einmal null (%s)' % e['status'][:60],
        h.log == [] and 'einmal' in k and k['einmal'] is None and k.get('stellt_hier') == {} and e['status'].startswith('OK'))
    EM_ = {'id': 'hg', 'fassung': 'GERAET_V1', 'vorlage': 'haushaltsgeraet_stecker', 'name': 'Empf', 'stellweg': None, 'ha_regel': [], 'ha_regel_ids': [], 'rang': 60, 'leistung': {'art': 'fest', 'w': 2000, 'messung': None},
           'schalten': {'art': 'empfehlung', 'normal': 'aus', 'profil': None}, 'ziel': {'art': 'einmal', 'fertig_bis': '18:00', 'kwh': 1.0}}
    em_ = []
    oe_ = tempfile.mkdtemp(dir=tmp)
    for sch_, zus_ in ((False, {'start': rahmen.iso(T0 + dt.timedelta(hours=3)), 'ende': rahmen.iso(T0 + dt.timedelta(hours=5)), 'kosten_eur': 0.1}), (True, {'start': rahmen.iso(T0 + dt.timedelta(hours=3)), 'ende': rahmen.iso(T0 + dt.timedelta(hours=5))}),
                       (True, {}), (True, {'start': 'x', 'ende': None})):
        he_ = HaAttrappe(t0)
        motor_hg(he_, sch_)
        em_.append((GeraetTeil(he_, EM_, 'ding_hg').lesen({}), entscheide(EM_, {}, {'wort': 'frei', 'zusatz': zus_, 'grund': 'Empfehlung: beste Startzeit 15:00, fertig bis 18:00'}, {}, T0)))
    chk('EMPFEHLUNG_PLAN_V1 ohne Kontakte lesbar, nie stellbar, kein Fehler, nie ein Soll; Start und Ende im Kanal (%s)' % em_, all(a_['ok'] and a_['stellbar'] is False and b_['soll'] == {} and b_['stufe'] == 0 and not b_['fehler'] for a_, b_ in em_)
        and [bool(b_['teile'].get('empfehlung')) for _a, b_ in em_] == [True, True, False, False] and em_[0][1]['grund'].startswith('Empfehlung: beste') and em_[2][1]['grund'] == 'Empfehlung: noch keine Startzeit im Plan')
    kl_ = []
    for sch_, zu_ in ((False, 1), (True, 1), (True, 0)):   # der echte Lauf bis zum Kanal, mit und ohne Automatik, zuletzt ohne Plan
        he_, oe_ = HaAttrappe(t0), tempfile.mkdtemp(dir=tmp)
        motor_hg(he_, sch_)
        z_ = dict((k_, rahmen.iso(dt.datetime.fromtimestamp(he_.t + s_, dt.timezone.utc))) for k_, s_ in (('start', 10800), ('ende', 18000)))
        geraet_lauf(EM_, he_, sch_, oe_, absicht_hg(he_, oe_, 'frei', z_) if zu_ else os.path.join(oe_, 'keine.json'), dt.datetime.fromtimestamp(he_.t, dt.timezone.utc), AnlQ(), [EM_], GeraetTeil(he_, EM_, 'ding_hg'), False)
        k_ = rahmen.json_lesen(os.path.join(oe_, 'ding_hg', 'kanal.json'))[0] or {}
        kl_.append((k_.get('status'), k_.get('empfehlung') and k_['grund'] == 'Empfehlung: beste Startzeit %s' % k_['empfehlung']['start'][11:16], k_.get('stellt_hier'), len(he_.log)))
    # GERAET_MELDET_V1: der ganze Lauf, von motor/meldet.json bis zum Kanal
    Gf_, me_ = dict(_fs_testgeraet(), stellweg='ding_fs'), []
    pm_ = os.path.join(rahmen.motor_ordner(), MELDET_DATEI)
    for in_ in ({'fassung': MELDET_FASSUNG, 'stellwege': {'ding_fs': {'restzeit': 'sensor.test_fs_rest', 'fremd': 'sensor.y', 'programm': 'switch.x', 'smartgrid': 'binary_sensor.g', 'ende': 'binary_sensor.y'}}}, {'fassung': 'X', 'stellwege': {'ding_fs': {'restzeit': 'sensor.test_fs_rest'}}}, {'fassung': MELDET_FASSUNG, 'stellwege': {'ding_fs': 3}}):
        he_, oe_ = HaAttrappe(t0), tempfile.mkdtemp(dir=tmp)
        for e_, v_ in (('button.test_fs_start', 'unknown'), ('sensor.test_fs_status', 'programmed'), ('sensor.test_fs_w', '0.0'), ('binary_sensor.test_fs_tuer', 'off'), ('binary_sensor.test_fs_mobil', 'on')):
            he_.setze(e_, v_)
        he_.setze('sensor.test_fs_rest', '2.5', unit_of_measurement='h')
        rahmen.atomar(pm_, in_)
        geraet_lauf(Gf_, he_, False, oe_, os.path.join(oe_, 'keine.json'), dt.datetime.fromtimestamp(he_.t, dt.timezone.utc), AnlQ(), [Gf_], GeraetTeil(he_, Gf_, 'ding_fs'), False)
        k_ = rahmen.json_lesen(os.path.join(oe_, 'ding_fs', 'kanal.json'))[0] or {}
        me_.append((meldet_lesen('ding_fs'), ((k_.get('teile') or {}).get('fernstart') or {}).get('dauer_min')))
    os.remove(pm_)
    chk('GM8 GERAET_MELDET_V1 der Treiber liest, welche Sensoren gemeint sind, und nennt die Dauer im Kanal; Fremdes und Kaputtes zaehlt nicht (%s, %s)' % (me_, k_.get('status')), me_ == [({'restzeit': 'sensor.test_fs_rest', 'smartgrid': 'binary_sensor.g'}, 150.0), ({}, None), ({}, None)])
    motor_hg(h)
    he_, oe_ = HaAttrappe(t0), tempfile.mkdtemp(dir=tmp)
    motor_hg(he_, True)
    ap_ = absicht_hg(he_, oe_, 'frei', {})
    A_ = json.load(open(ap_))
    A_['stellwege']['ding_hg'].update(status='FEHLER: Geraet: ValueError: ziel.kwh', zeilen=[])
    rahmen.atomar(ap_, A_)
    geraet_lauf(EM_, he_, True, oe_, ap_, dt.datetime.fromtimestamp(he_.t, dt.timezone.utc), AnlQ(), [EM_], GeraetTeil(he_, EM_, 'ding_hg'), False)
    k_ = rahmen.json_lesen(os.path.join(oe_, 'ding_hg', 'kanal.json'))[0] or {}
    motor_hg(h)
    chk('EMPFEHLUNG_PLAN_V1 der Plan kann das Geraet nicht rechnen -> FEHLER mit Grund, kein "kommt mit dem naechsten Plan" (%s)' % k_.get('status'), str(k_.get('status')).startswith('FEHLER: Empfehlung: keine Startzeit') and k_.get('empfehlung') is None)
    chk('EMPFEHLUNG_PLAN_V1 der ganze Lauf: Kanal ohne FEHLER, Startzeit mit und ohne Automatik, ohne Plan keine; nie ein Befehl (%s)' % kl_, all(x_[0] == 'OK: nur Empfehlung, stellt nie' for x_ in kl_)
        and [bool(x_[1]) for x_ in kl_] == [True, True, False] and all(not x_[2] and x_[3] == 0 for x_ in kl_))
    chk('EINMAL L1b Faehigkeiten: start, ende, kosten_eur nur am Geraet start_planen', set(EINMAL_ZUSAETZE) <= set(tl.faehigkeiten()['zusaetze'])
        and not set(EINMAL_ZUSAETZE) & set(GeraetTeil(h, B, 'ding_bad_hk').faehigkeiten()['zusaetze']))
    h.schlaf(60)
    motor_hg(h)
    anm_datei(h)
    ap = absicht_hg(h, o, 'aus', {'start': rahmen.iso(dt.datetime.fromtimestamp(h.t + 3600, dt.timezone.utc)), 'ende': None, 'kosten_eur': 0.1})
    e = lauf_hg(ap)
    k = kan_hg()
    chk('EINMAL L2 Anmeldung + aus -> turn_off, Kanal einmal wartet, stellt_hier {stecker: off}, ablauf (%s)' % e['status'][:60],
        h.log[-1][2] == 'turn_off' and (k.get('einmal') or {}).get('phase') == 'wartet' and k.get('stellt_hier') == {'switch.test_hg': 'off'} and k.get('ablauf')
        and str(k.get('grund')).startswith('wartet auf den Start'))
    h.schlaf(60)
    motor_hg(h)
    h.setze('switch.test_hg', 'on')
    h.schlaf(30)
    motor_hg(h)
    n_ = len(h.log)
    ap = absicht_hg(h, o, 'aus', {'start': rahmen.iso(dt.datetime.fromtimestamp(h.t + 3600, dt.timezone.utc))})
    e = lauf_hg(ap)
    k = kan_hg()
    chk('EINMAL L3 Hand (fremdes an) zaehlt als gestartet: kein turn_off, phase laeuft (%s; %s)' % (e['status'][:50], k.get('grund')),
        len(h.log) == n_ and (k.get('einmal') or {}).get('phase') == 'laeuft' and 'von Hand' in str(k.get('grund')))
    h.setze('switch.test_hg', 'off')
    h.schlaf(60)
    motor_hg(h)
    n_ = len(h.log)
    e = lauf_hg(ap)
    chk('NORMAL_AN L4 fremdes aus = Hand: der Stecker ruht, kein turn_on (%s)' % e.get('grund'), len(h.log) == n_ and 'Hand ruht' in str(e.get('grund')))
    # Rueckzug: scharf.json Eintrag false -> sofort zurueck auf den Normalwert (an)
    h2 = HaAttrappe(t0)
    h2.setze('switch.test_hg', 'on')
    h2.setze('sensor.test_hg_w', 0.0)
    h, o2 = h2, tempfile.mkdtemp(dir=tmp)
    o = o2
    os.makedirs(os.path.join(o, 'ding_hg'))
    open(os.path.join(o, 'ding_hg', rahmen.MARKER), 'w').close()
    tl = GeraetTeil(h, G, 'ding_hg', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr)
    motor_hg(h)
    anm_datei(h)
    ap = absicht_hg(h, o, 'aus', {'start': rahmen.iso(dt.datetime.fromtimestamp(h.t + 3600, dt.timezone.utc))})
    e = lauf_hg(ap)
    chk('EINMAL L5 Anmeldung -> turn_off (Vorbereitung Rueckzug)', [x[2] for x in h.log] == ['turn_off'])
    h.schlaf(60)
    motor_hg(h, scharf=False)
    e = lauf_hg(ap, scharf=False, rueckzug=True)
    k = kan_hg()
    chk('NORMAL_AN L5b Rueckzug (scharf false) -> turn_on auf den Normalwert, stellt_hier leer (%s)' % e['status'][:80],
        [x[2] for x in h.log] == ['turn_off', 'turn_on'] and e['status'].startswith('RUECKZUG') and k.get('stellt_hier') == {})
    motor_hg(h)
    anm_datei(h, inhalt={'fassung': 'FREMD', 'stellwege': {}})
    h.schlaf(60)
    e = lauf_hg(ap)
    chk('EINMAL L6 anmeldung.json fremd -> keine Anmeldung, Meldung im Kanal', any('ANMELDUNG: anmeldung.json fremd' in x for x in kan_hg().get('meldungen') or [])
        and kan_hg().get('einmal') is None)
    anm_datei(h, inhalt=False)
    h3 = HaAttrappe(t0)
    h3.setze('switch.test_hg', 'off')
    h3.setze('sensor.test_hg_w', 0.0)
    o3 = tempfile.mkdtemp(dir=tmp)
    os.makedirs(os.path.join(o3, 'ding_hg'))
    open(os.path.join(o3, 'ding_hg', rahmen.MARKER), 'w').close()
    motor_hg(h3)
    e = geraet_lauf(G, h3, True, o3, os.path.join(o3, 'keine.json'), dt.datetime.fromtimestamp(h3.t, dt.timezone.utc), AnlQ(), [G],
                    GeraetTeil(h3, G, 'ding_hg', uhr=h3.uhr, schlaf=h3.schlaf, mono=h3.uhr))
    chk('NORMAL_AN L4b Stecker aus ohne eigenen Merker = fremdes aus (Hand): kein turn_on (%s)' % e.get('grund'), h3.log == [] and 'Hand ruht' in str(e.get('grund')))
    # QUELLEN Lauf: die Rollen kommen in die gelesenen Werte
    Bq = qg(akku_bis_pct=80)
    hq = HaAttrappe(t0)
    for e_, z_ in qw().items():
        hq.z[e_] = {'state': z_['state'], 'attributes': z_['attributes'], 'lc': _t(z_['last_changed']), 'lu': _t(z_['last_updated'])}
    hq.setze('automation.test_b_regel', 'off')
    oq = tempfile.mkdtemp(dir=tmp)
    os.makedirs(os.path.join(oq, 'ding_bad_hk'))
    tq = GeraetTeil(hq, Bq, 'ding_bad_hk', uhr=hq.uhr, schlaf=hq.schlaf, mono=hq.uhr)
    eq = geraet_lauf(Bq, hq, False, oq, os.path.join(oq, 'keine.json'), dt.datetime.fromtimestamp(hq.t, dt.timezone.utc), AnlQ(), [Bq], tq)
    chk('QUELLEN L7 Lauf: Rollen gelesen, Umfeld traegt rollen und optimierung (%s)' % str(tq.umfeld.get('rollen')),
        'sensor.test_akku_soc' in tq._werte and (tq.umfeld.get('rollen') or {}).get('optimierung') == 'kosten')
    chk('QUELLEN L7b ohne Felder: kein Schluessel rollen im Umfeld', 'rollen' not in (GeraetTeil(hq, B, 'ding_bad_hk').umfeld or {}))
    chk('QUELLEN L8 quellen_rollen: Ziel fehlt -> kosten, kaputt -> netz', quellen_rollen(AnlQ())['optimierung'] == 'kosten'
        and quellen_rollen(type('A', (), {'ent': lambda s, r: None, 'ziel': lambda s, n: (_ for _ in ()).throw(ValueError('x'))})())['optimierung'] == 'netz')


def _fs_testgeraet(status=True):   # FERNSTART_V1 (Selbsttest): Geschirrspueler mit Start-Knopf und Status (neutrale Entities)
    G = _hg_testgeraet()
    G.update(id='fs', stellweg='ding_fs', name='Test-Spueler',
             schalten={'art': 'fernstart', 'kontakte': [{'id': 'start', 'entity': 'button.test_fs_start', 'ziel': None}], 'normal': 'aus', 'profil': None,
                       'status': ({'entity': 'sensor.test_fs_status', 'bereit': ['programmed'], 'laeuft': ['in_use', 'pause']} if status else None)},
             leistung={'art': 'fest', 'w': 2000, 'messung': 'sensor.test_fs_w'})
    G['ziel'] = dict(G['ziel'], modus='fernstart')
    return G


def _selbsttest_haushalt_start(chk):   # FERNSTART_V1 + START_ERKENNEN_V1 (Vertrag doku BAU_2026-12-70)
    G = _fs_testgeraet()
    t0 = T0.timestamp()
    ANM = {'seit': rahmen.iso(T0 - dt.timedelta(minutes=2)), 'fertig_bis': None, 'von': 'Test'}

    def fw(st='programmed', knopf='2026-12-12T10:00:00+00:00', w=0.0, t=None):
        return {'button.test_fs_start': _w(knopf, t=t), 'sensor.test_fs_status': _w(st, t=t), 'sensor.test_fs_w': _w(w, t=t)}

    def ent(g, W, az, zn=None, t=None, anm=ANM):
        return entscheide(g, W, az, zn or {}, t or T0, {'anmeldung': anm})
    chk('FS0 ist_einmal/ist_fernstart', ist_einmal(G) and ist_fernstart(G) and not ist_fernstart(_hg_testgeraet()))
    e = ent(G, fw('off', 'unavailable'), _zeile('frei'), anm=None)
    chk('FS1 ohne Anmeldung, nicht bereit -> nichts druecken, Kanal einmal null (%s)' % e['grund'], e['soll'] == {'start': 'off'} and e['teile'].get('einmal') is None)
    e = ent(G, fw('programmed'), _zeile('frei'), anm=None)
    chk('FS2 ohne Anmeldung, bereit -> phase erkannt (der Motor meldet an), kein Druck (%s)' % e['grund'], e['soll'] == {'start': 'off'}
        and (e['teile'].get('einmal') or {}).get('phase') == 'erkannt' and e['teile']['einmal'].get('erkannt'))
    e2 = ent(G, fw('programmed'), _zeile('frei'), e['zustand'], anm=None, t=T0 + dt.timedelta(minutes=EINMAL_PLAN_WARTE_MIN + 1))
    chk('FS2b erkannt, keine Anmeldung binnen %d min -> frei, Normalzustand (%s)' % (EINMAL_PLAN_WARTE_MIN, e2['grund']), e2['soll'] == {'start': 'off'}
        and e2['teile'].get('einmal') is None and e2['zustand']['g_erkennen'].get('phase') == 'frei')
    e3 = ent(G, fw('off', 'unavailable'), _zeile('frei'), e2['zustand'], anm=None, t=T0 + dt.timedelta(minutes=EINMAL_PLAN_WARTE_MIN + 2))
    e3 = ent(G, fw('programmed'), _zeile('frei'), e3['zustand'], anm=None, t=T0 + dt.timedelta(minutes=EINMAL_PLAN_WARTE_MIN + 3))
    chk('FS2c nach Ruhe wird ein neues bereit wieder erkannt', (e3['teile'].get('einmal') or {}).get('phase') == 'erkannt')
    e = ent(G, fw('in_use', w=300.0), _zeile('frei'), anm=None)
    chk('FS3 ohne Anmeldung am Geraet gestartet -> frei, nichts gedrueckt (%s)' % e['grund'], e['soll'] == {'start': 'off'} and e['zustand']['g_erkennen'].get('phase') == 'frei')
    st_ = rahmen.iso(T0 + dt.timedelta(hours=2))
    e = ent(G, fw('programmed'), _zeile('aus', {'start': st_}))
    chk('FS4 Anmeldung + Wort aus -> wartet auf den Start 14:00, kein Druck (%s)' % e['grund'], e['soll'] == {'start': 'off'} and e['grund'] == 'wartet auf den Start 14:00'
        and e['teile']['einmal']['phase'] == 'wartet')
    z4 = e['zustand']
    e = ent(G, fw('off', 'unavailable'), _zeile('gern'), z4)
    chk('FS5 Wort gern, aber nicht startbereit -> kein Druck, Grund sagt was zu tun ist (%s)' % e['grund'], e['soll'] == {'start': 'off'} and 'nicht startbereit' in e['grund'])
    e = ent(G, fw('off', 'unavailable'), _zeile('aus'), z4, t=T0 + dt.timedelta(hours=4))
    chk('FS5b Frist erreicht, nicht startbereit -> kein Druck, Hinweis am Geraet starten (%s)' % e['grund'], e['soll'] == {'start': 'off'} and 'bitte am Geraet starten' in e['grund'])
    e = ent(G, fw('programmed'), _zeile('gern'), z4)
    chk('FS6 Wort gern + bereit -> druecken (soll on), phase laeuft (%s)' % e['grund'], e['soll'] == {'start': 'on'} and e['teile']['einmal']['phase'] == 'laeuft')
    z6 = e['zustand']
    e = ent(G, fw('programmed'), _zeile('aus', {'start': st_}), copy.deepcopy(z6), t=T0 + dt.timedelta(minutes=1))
    chk('FS6c Plan sagte jetzt, aber nichts gesendet (nicht scharf, Not-Aus), Plan sagt nun spaeter -> wartet wieder (%s)' % e['grund'], e['soll'] == {'start': 'off'} and e['teile']['einmal']['phase'] == 'wartet')
    z6['g_fernstart'] = {'seit': ANM['seit'], 'druecke': [T0.timestamp()]}
    e = ent(G, fw('programmed'), _zeile('aus', {'start': st_}), z6, t=T0 + dt.timedelta(minutes=1))
    chk('FS6b gedrueckt, noch nicht angelaufen -> Knopf bleibt on (der Teil wiederholt) (%s)' % e['grund'], e['soll'] == {'start': 'on'} and 'Anlauf' in e['grund'])
    e = ent(G, fw('in_use', w=1500.0), _zeile('aus', {'start': st_}), z6, t=T0 + dt.timedelta(minutes=2))
    chk('FS7 Status in_use -> laeuft, nie stop (%s)' % e['grund'], e['teile']['einmal']['phase'] == 'laeuft' and e['soll'] == {'start': 'on'} and 'laeuft seit' in e['grund'])
    z7 = e['zustand']
    e = ent(G, fw('program_ended', w=1.0), _zeile('aus'), z7, t=T0 + dt.timedelta(minutes=80))
    e = ent(G, fw('program_ended', w=1.0), _zeile('aus'), e['zustand'], t=T0 + dt.timedelta(minutes=86))
    chk('FS8 Status program_ended 5 min -> fertig, Normalzustand (%s)' % e['grund'], e['teile']['einmal']['phase'] == 'fertig' and e['soll'] == {'start': 'off'})
    e = ent(G, fw('off', 'unavailable'), _zeile('aus'), z6, t=T0 + dt.timedelta(minutes=2))
    chk('FS9 gedrueckt, nie angelaufen, nicht mehr bereit -> kein weiterer Druck (%s)' % e['grund'], e['soll'] == {'start': 'off'}
        and e['teile']['einmal']['phase'] == 'laeuft' and 'Start gesendet' in e['grund'])
    e = ent(G, fw('programmed'), _zeile('aus', {'start': st_}), z4, t=T0 + dt.timedelta(hours=4))
    chk('FS10 Frist + bereit -> druecken (%s)' % e['grund'], e['soll'] == {'start': 'on'} and e['grund'].startswith('Frist'))
    e = ent(G, fw('programmed'), None, z4)
    chk('FS11 kein frischer Plan -> wartet bis zur Frist, kein Druck (%s)' % e['grund'], e['soll'] == {'start': 'off'} and 'kein frischer Plan' in e['grund'])
    e = ent(G, fw('in_use', w=900.0), _zeile('aus', {'start': st_}), z4)
    chk('FS12 am Geraet gestartet trotz Anmeldung -> laeuft (von Hand) (%s)' % e['grund'], e['teile']['einmal']['phase'] == 'laeuft' and 'von Hand' in e['grund'])
    e = ent(G, fw('programmed', 'unavailable'), _zeile('gern'), z4)
    chk('FS5c Status programmed, aber Start-Knopf nicht verfuegbar (Fernstart am Geraet aus) -> kein Druck (%s)' % e['grund'], e['soll'] == {'start': 'off'}
        and 'nicht startbereit' in e['grund'])
    Go = _fs_testgeraet(status=False)
    e = ent(Go, {'button.test_fs_start': _w('unknown'), 'sensor.test_fs_w': _w(0.0)}, _zeile('gern'), {})
    chk('FS13 ohne Status: Knopf unknown = nicht bereit -> kein Druck (%s)' % e['grund'], e['soll'] == {'start': 'off'})
    e = ent(Go, {'button.test_fs_start': _w('2026-12-12T10:00:00+00:00'), 'sensor.test_fs_w': _w(0.0)}, _zeile('gern'), {})
    chk('FS13b ZP_FS_V1 ohne Status: Knopf verfuegbar ist NICHT bereit -> kein Druck, kein Erkennen', e['soll'] == {'start': 'off'})
    e = ent(Go, {'button.test_fs_start': _w('2026-12-12T10:00:00+00:00'), 'sensor.test_fs_w': _w(0.0)}, _zeile('frei'), {}, anm=None)
    chk('FS13c ZP_FS_V1 ohne Status, ohne Anmeldung -> nie erkannt (keine Schleife Anmeldung/Druck)', (e['teile'].get('einmal') or {}).get('phase') != 'erkannt')
    # --- FS_PROGRAMM_V1: Programm merken, wecken, mit genau diesem Programm starten (Ablauf wie an einem echten Geraet gemessen, 22.12.2026)
    Gm = _fs_testgeraet()
    Gm['schalten'] = dict(Gm['schalten'], wecken={'entity': 'switch.test_fs_strom'}, programm={'entity': 'sensor.test_fs_prog', 'standard': 'eco',
                          'aktion': {'dienst': 'miele.set_program', 'geraet': 'a' * 32}, 'nummern': {'eco': 200, 'power_wash': 204, 'intensive': 205}})
    Gm['schalten']['status'] = dict(Gm['schalten']['status'], nur_wenn=[{'entity': 'binary_sensor.test_fs_tuer', 'zustand': 'off', 'text': 'Tuer offen'},
                                                                       {'entity': 'binary_sensor.test_fs_mobil', 'zustand': 'on', 'text': 'Fernstart aus'}])
    chk('PG0 alle Entities werden gelesen', {'switch.test_fs_strom', 'sensor.test_fs_prog', 'binary_sensor.test_fs_tuer', 'binary_sensor.test_fs_mobil'} <= set(entities_des_geraets(Gm)))

    mo_ = tempfile.mkdtemp(prefix='fs_programm_')
    os.makedirs(os.path.join(mo_, 'lauf'))

    def neu_(**x):
        hh = HaAttrappe(t0)
        for k_, v_ in dict({'button.test_fs_start': 'unavailable', 'sensor.test_fs_status': 'programmed', 'sensor.test_fs_w': '0.0', 'sensor.test_fs_prog': 'power_wash',
                            'switch.test_fs_strom': 'on', 'binary_sensor.test_fs_tuer': 'off', 'binary_sensor.test_fs_mobil': 'on'}, **x).items():
            hh.setze(k_, v_)
        dd = teil_neu(hh, Gm, 'ding_fs', uhr=hh.uhr, schlaf=hh.schlaf, mono=hh.uhr, motor_ordner=mo_)
        return hh, dd, {}
    warte = {'quelle': 'Absicht', 'wort': 'aus', 'ab': rahmen.iso(T0), 'bis': rahmen.iso(T0 + dt.timedelta(hours=9)), 'zusatz': {'start': rahmen.iso(T0 + dt.timedelta(hours=1))}}
    los = dict(warte, wort='gern', zusatz={})

    um_ = {}   # GERAET_MELDET_V1: dazu

    def lauf_(hh, dd, zz, so_, min_=1, anm=ANM, **setz):
        for k_, v_ in setz.items():
            hh.setze({'st': 'sensor.test_fs_status', 'pr': 'sensor.test_fs_prog', 'tuer': 'binary_sensor.test_fs_tuer', 'mobil': 'binary_sensor.test_fs_mobil', 'w': 'sensor.test_fs_w'}[k_], v_)
        hh.t += min_ * 60
        with open(os.path.join(mo_, 'lauf', 'zustand.json'), 'w', encoding='utf-8') as f_:
            json.dump({'laeuft': True, 'um': _iso_lokal(hh.t)}, f_)
        dd.umfeld = dict({'anmeldung': anm}, **um_)
        dd.lesen(zz)
        n_ = len(hh.log)
        if dd.abweichung(so_, None, zz):
            dd.schreiben(so_, None, zz)
        return [(x[1], x[2], json.loads(x[3])) for x in hh.log[n_:]], dd._E
    WECK = ('switch', 'turn_on', {'entity_id': 'switch.test_fs_strom'})
    START = ('miele', 'set_program', {'device_id': 'a' * 32, 'program_id': 204})
    hh, dd, zz = neu_()
    s_, e = lauf_(hh, dd, zz, dict(warte, wort='frei'), anm=None, pr='eco')
    s2_, e2 = lauf_(hh, dd, zz, dict(warte, wort='frei'), anm=None, pr='power_wash')
    chk('PG1 am Geraet gewaehlt -> erkannt, PowerWash gemerkt, nichts gesendet', not s_ and not s2_ and (e2['teile'].get('einmal') or {}).get('phase') == 'erkannt' and zz['g_programm'].get('wert') == 'power_wash')
    s_, e = lauf_(hh, dd, zz, warte, st='off', pr='no_program', min_=9)
    chk('PG2b Kanal traegt Programm und geplanten Start fuer die Nachricht aufs Handy', (e['teile']['einmal'].get('programm'), _t(e['teile']['einmal'].get('geplant'))) == ('power_wash', t0 + 3600))
    chk('PG2 schaltet sich aus -> wartet, Programm bleibt, nichts gesendet (%s)' % e['grund'], not s_ and zz['g_programm'].get('wert') == 'power_wash' and not e.get('fehler'))
    zm = copy.deepcopy(zz)
    s_, e = lauf_(hh, dd, zz, los, min_=60)
    chk('PG3 Startzeit -> genau EIN Wecken (%s)' % s_, s_ == [WECK])
    s_, e = lauf_(hh, dd, zz, los)
    chk('PG4 schlaeft noch 1 min spaeter -> kein zweites Wecken (%s)' % e['grund'], not s_)
    z5 = copy.deepcopy(zz)
    s_, e = lauf_(hh, dd, z5, los, st='programmed', pr='intensive')
    chk('PG5b nach unserem Wecken zeigt das Geraet von allein ein anderes Programm -> trotzdem PowerWash (%s)' % s_, s_ == [START])
    s_, e = lauf_(hh, dd, zz, los, st='on', pr='eco')
    chk('PG5 wach mit Eco -> startet mit PowerWash (204) (%s)' % s_, s_ == [START])
    s_, e = lauf_(hh, dd, zz, los, st='in_use', pr='power_wash', w='1800')
    chk('PG6 laeuft -> nichts mehr, Merker leer', not s_ and e['teile']['einmal']['phase'] == 'laeuft' and not zz['g_programm'].get('wert'))
    chk('FS_ECHT_V1 selbst gestartet und gelaufen: gemerkt, an Knopf, Dienst und Sensor gebunden', fs_lief_echt(dd.g, zz) and not fs_lief_echt(dict(dd.g, schalten=dict(dd.g['schalten'], kontakte=[{'entity': 'button.anders'}])), zz) and not fs_lief_echt(dd.g, {}))
    zh = copy.deepcopy(zm)
    rh_ = [lauf_(hh, dd, zh, warte, st='in_use', pr='power_wash', w='1800', min_=1)[0], lauf_(hh, dd, zh, warte, st='program_ended', w='1', min_=100)[0]] + [lauf_(hh, dd, zh, los, st=s_, pr='eco', min_=3)[0] for s_ in ('program_ended', 'off', 'on', 'programmed')]
    # TEST_START_V1: der Test hat gesendet und endete, ohne dass jemand den Lauf sah
    def ts_(wahl_neu=None, anm=ANM, datei=True, st='programmed', minuten=(1, 1, 1, 5, 5, 10, 30)):
        hh, dd, zz = neu_()
        dd.ablage = tempfile.mkdtemp(prefix='test_start_', dir=mo_)
        lauf_(hh, dd, zz, dict(warte, wort='frei'), anm=None, pr='eco')
        lauf_(hh, dd, zz, dict(warte, wort='frei'), anm=None, pr='power_wash')
        if anm:
            lauf_(hh, dd, zz, warte, st='programmed', pr='power_wash', anm=anm)
        if datei:
            rahmen.atomar(os.path.join(dd.ablage, FS_TEST_START), {'um': hh.t + 30})
        r = [lauf_(hh, dd, zz, los, st=st, pr='power_wash', anm=ANM, min_=m_)[0] for m_ in minuten]
        if wahl_neu:
            if wahl_neu == 'gesehen':
                rahmen.atomar(os.path.join(dd.ablage, FS_TEST_START), {'um': zz['g_test_um'], 'kein_lauf': zz['g_test_um'] + 600})
            r = [lauf_(hh, dd, zz, los, st=st, pr=p_, anm=ANM, min_=2)[0] for p_ in ('intensive', 'intensive', 'intensive')]
        return [x for x in r if x], zz, dd
    r_ = [ts_()[0], ts_(anm=None)[0]]
    chk('TEST_START_V1 Test endet gleich nach dem Senden oder das Geraet laeuft nicht an, der Plan sagt jetzt: kein zweiter Befehl, auch wenn es erst danach angemeldet wird (%s)' % r_, r_ == [[], []])
    chk('TEST_START_V1 Gegenprobe: ohne Test startet es genau einmal (%s)' % ts_(datei=False)[0], ts_(datei=False)[0] == [[START]])
    r_ = [ts_(wahl_neu=x_)[0] for x_ in ('gesehen', 'abgebrochen')]
    chk('TEST_START_V1 danach am Geraet neu gewaehlt: startet wieder, einmal, wenn der Test sah, dass nichts lief; brach er vorher ab, gilt die Regel des eigenen Starts (%s)' % r_, r_[1] == [] and r_[0] == [[(START[0], START[1], dict(START[2], program_id=205))]])
    r_, zz_, dd_ = ts_(minuten=(1, 1))
    lauf_(dd_.ha, dd_, zz_, los, st='in_use', pr='power_wash', w='1800')
    chk('TEST_START_V1 der Start des Tests zaehlt nie als Start der Automatik', zz_['g_start'].get('lief') and not fs_lief_echt(dd_.g, zz_))

    def tl_(min_, **mehr):   # TEST_LIEF_V1: der Test startet es ohne Anmeldung, es laeuft min_ Minuten, geht aus, wird neu eingeraeumt und angemeldet
        hh, dd, zz = neu_()
        dd.ablage = tempfile.mkdtemp(prefix='test_start_', dir=mo_)
        for p_ in ('eco', 'power_wash'):
            lauf_(hh, dd, zz, dict(warte, wort='frei'), anm=None, pr=p_)
        rahmen.atomar(os.path.join(dd.ablage, FS_TEST_START), dict({'um': hh.t + 30}, **{k_: hh.t + v_ for k_, v_ in mehr.items()}))
        for st_, p_, n_ in (('in_use', 'power_wash', min_), ('program_ended', 'power_wash', 1), ('off', 'no_program', 1), ('on', 'eco', 1), ('programmed', 'intensive', 1)):
            for _ in range(n_):
                lauf_(hh, dd, zz, dict(warte, wort='frei'), anm=None, st=st_, pr=p_)
        a_ = {'seit': _iso_lokal(hh.t), 'von': 'erkannt'}
        ph_ = lauf_(hh, dd, zz, warte, anm=a_)[1]['teile']['einmal']['phase']
        return ph_, [x for _ in range(30) for x in lauf_(hh, dd, zz, los, anm=a_)[0]]
    r_ = [tl_(m_, lief=35) for m_ in (0, 4, 60, 170)]
    chk('TEST_LIEF_V1 nach einem bestandenen Test wartet die naechste Waesche auf ihren Start und startet genau einmal (%s)' % r_, r_ == [('wartet', [(START[0], START[1], dict(START[2], program_id=205))])] * 4)
    r_ = [tl_(m_) for m_ in (0, 60)]
    chk('TEST_LIEF_V1 Gegenprobe: sah der Test keinen Lauf, bleibt es bei TEST_START_V1 (%s)' % r_, r_ == [('laeuft', [])] * 2)
    b_ = []
    for test_ in (False, True):   # ein echter Knopf: der Treiber drueckt sonst nach
        hb_ = HaAttrappe(t0)
        for k_, v_ in (('button.test_fs_start', 'unknown'), ('sensor.test_fs_status', 'programmed'), ('sensor.test_fs_w', '0.0')):
            hb_.setze(k_, v_)
        db_ = teil_neu(hb_, _fs_testgeraet(), 'ding_fs', uhr=hb_.uhr, schlaf=hb_.schlaf, mono=hb_.uhr)
        db_.ablage, db_.umfeld, zb_ = tempfile.mkdtemp(prefix='test_start_', dir=mo_), {'anmeldung': ANM}, {}
        n_ = 0
        for m_ in range(60):
            hb_.t = t0 + 60 * m_
            if m_ == 2 and test_:
                rahmen.atomar(os.path.join(db_.ablage, FS_TEST_START), {'um': hb_.t - 20})
            so_ = dict(warte if m_ < 5 else los, quelle='Absicht')
            db_.lesen(zb_)
            db_._motor = None
            if db_.abweichung(so_, None, zb_):
                db_.schreiben(so_, None, zb_)
                n_ += 1
        b_.append(n_)
    chk('TEST_START_V1 Start-Knopf: nach dem Test kein weiterer Druck, sonst wie bisher (%s)' % b_, b_[0] >= 1 and b_[1] == 0)
    td_ = tempfile.mkdtemp(prefix='test_start_', dir=mo_)
    r_ = [fs_eben_gesendet(td_, z_, 10000.0) for z_ in ({}, {'g_fernstart': {'druecke': [9900.0]}}, {'g_fernstart': {'geweckt': [9000.0, 9950.0]}}, {'g_fernstart': {'druecke': [9000.0]}}, {'g_start': {'um': 9800.0, 'lief': True}})]
    rahmen.atomar(os.path.join(td_, FS_TEST_START), {'um': 9700.0})
    r_.append(fs_eben_gesendet(td_, None, 10000.0))
    chk('TEST_START_V1 eben gesendet: Start, Wecken oder Test der letzten 10 min (%s)' % r_, r_ == [None, 10500.0, 10550.0, None, None, 10300.0])
    chk('FS_ECHT_V1 vom Schalt-Test oder von Hand gestartet, waehrend es eingeplant war: kein zweiter Start, und es zaehlt nicht als Start der App (%s)' % rh_, not any(rh_) and not fs_lief_echt(dd.g, zh))
    lauf_(hh, dd, zz, los, st='program_ended', w='1', min_=140)
    s_, e = lauf_(hh, dd, zz, los, min_=6)
    s2_, e2 = lauf_(hh, dd, zz, los, st='off', min_=6)
    chk('PG7 fertig und wieder aus -> kein Wecken, kein Start', not s_ and not s2_ and e2['teile']['einmal']['phase'] == 'fertig')
    zz = copy.deepcopy(zm)
    r_ = [lauf_(hh, dd, zz, los, min_=4, st='off', w='0')[0] for _i in range(4)]
    chk('PG8 laesst sich nicht wecken -> %d-mal, dann FEHLER (%s)' % (FS_WECKE, dd._E['grund']), r_ == [[WECK], [WECK], [], []] and dd._E['fehler'])
    for n_, x_, t_ in (('Tuer offen', {'tuer': 'on'}, 'Tuer offen'), ('Fernstart am Geraet aus', {'mobil': 'off'}, 'Fernstart aus')):
        zz = copy.deepcopy(zm)
        s_, e = lauf_(hh, dd, zz, los, **dict({'tuer': 'off', 'mobil': 'on'}, **x_))
        chk('PG9 %s -> nichts gesendet, Grund sagt es (%s)' % (n_, e['grund']), not s_ and t_ in e['grund'])
    zz = copy.deepcopy(zm)
    s_, e = lauf_(hh, dd, zz, warte, st='programmed', pr='eco', tuer='off', mobil='on')
    chk('PG10 nur zum Nachsehen eingeschaltet (Eco von allein) -> PowerWash bleibt', zz['g_programm']['wert'] == 'power_wash')
    lauf_(hh, dd, zz, warte, pr='power_wash')
    lauf_(hh, dd, zz, warte, pr='eco')
    chk('PG11 umgewaehlt, waehrend es an ist -> die neue Wahl gilt', zz['g_programm']['wert'] == 'eco')
    hh, dd, zz = neu_(**{'sensor.test_fs_prog': 'maintenance'})
    s_, e = lauf_(hh, dd, zz, los, anm=None)
    s2_, e2 = lauf_(hh, dd, zz, los)
    chk('PG12 Pflege-Programm -> nie erkannt, nie gestartet (%s)' % e2['grund'], not s_ and not s2_ and (e['teile'].get('einmal') or {}).get('phase') != 'erkannt')
    NU_ = Gm['schalten']['programm']['nummern']; NU_['maintenance'] = 214   # START_NIE_V1: selbst wenn es (von Hand) in der Liste steht
    try:
        hh, dd, zz = neu_(**{'sensor.test_fs_prog': 'maintenance'})
        r_ = [lauf_(hh, dd, zz, x_)[0] for x_ in (warte, los, los)]; chk('PG12b START_NIE_V1: Pflege-Programm in der Liste -> trotzdem nie gestartet (%s)' % dd._E['grund'], r_ == [[], [], []])
    finally:
        NU_.pop('maintenance')
    s_, e = lauf_(hh, dd, zz, los, st='in_use', pr='eco', w='900')
    chk('PG13 selbst gestartet -> unangetastet', not s_ and e['teile']['einmal']['phase'] == 'laeuft')
    # Zweitpruefer 22.12.2026: 13 Funde, je ein Ablauf (Kennung ZP + Nummer des Fundes)
    AUS, ECO = {'st': 'off', 'pr': 'no_program', 'w': '0', 'tuer': 'off', 'mobil': 'on'}, {'st': 'programmed', 'pr': 'eco', 'w': '0', 'tuer': 'off', 'mobil': 'on'}
    hh, dd, _zz = neu_()
    L_ = lambda zz, so_, min_=1, anm=ANM, **s: lauf_(hh, dd, zz, so_, min_, anm, **s)   # noqa: E731

    def von_(z_):   # jeder Ablauf beginnt zur selben Zeit
        hh.t = t0 + 20 * 60
        return copy.deepcopy(z_)
    phase = lambda e: (e['teile'].get('einmal') or {}).get('phase')   # noqa: E731
    def ld_(folge, z_=None):   # LAUF_DAUER_V1: folge aus (Minuten, Status, Programm), jede Phase im Raster von hoechstens 4 min
        z_ = von_({}) if z_ is None else z_
        for mi_, st_, pr_ in folge:
            while mi_ > 0:
                L_(z_, warte, min_=min(4, mi_), anm=None, st=st_, pr=pr_, w='0', tuer='off', mobil='on')
                mi_ -= 4
        return z_
    zl_ = ld_([(4, 'on', 'eco'), (4, 'programmed', 'automatic'), (132, 'in_use', 'automatic'), (4, 'program_ended', 'no_program')])
    r_ = [zl_.get('g_dauern'), ld_([(4, 'on', 'eco'), (132, 'in_use', 'automatic'), (4, 'unavailable', 'unavailable'), (8, 'in_use', 'automatic'), (4, 'off', 'no_program')]).get('g_dauern'),
          ld_([(132, 'in_use', 'automatic'), (4, 'program_ended', 'no_program')]).get('g_dauern'), ld_([(4, 'on', 'eco'), (4, 'in_use', 'eco'), (4, 'on', 'eco')]).get('g_dauern')]
    chk('LD1 LAUF_DAUER_V1 gemessen wird ein Lauf, den der Treiber von Anfang bis Ende sah, auch von Hand; Aussetzer stoeren nicht; ohne Anfang oder ganz kurz: nichts (%s)' % r_,
        r_ == [{'automatic': [132.0]}, {'automatic': [144.0]}, None, None])
    ld_([(4, 'on', 'automatic'), (148, 'in_use', 'automatic'), (4, 'program_ended', 'no_program'), (4, 'on', 'eco'), (180, 'in_use', 'eco'), (4, 'program_ended', 'no_program'), (4, 'on', 'automatic'), (20, 'in_use', 'automatic'), (4, 'on', 'automatic')], zl_)
    r_ = [zl_['g_dauern'], fs_dauer(dd.g, zl_, 'automatic'), fs_dauer(dd.g, zl_, 'hygiene'), fs_dauer(dd.g, zl_, None), fs_dauer(dd.g, {'g_dauern': 'x'}, 'eco'), fs_dauer(dd.g, {'g_dauern': {'eco': ['x']}}, 'eco')]
    chk('LD2 LAUF_DAUER_V1 je Programm, es zaehlt der laengste der letzten Laeufe; abgebrochen zaehlt nicht; nie gelaufen oder kaputt: nichts (%s)' % r_,
        r_ == [{'automatic': [132.0, 148.0], 'eco': [180.0]}, 148.0, None, None, None, None])
    for x_ in range(7):
        ld_([(4, 'on', 'eco'), (40 + 4 * x_, 'in_use', 'gentle'), (4, 'program_ended', 'no_program')], zl_)
    chk('LD3 LAUF_DAUER_V1 nur die letzten fuenf (%s)' % zl_['g_dauern']['gentle'], zl_['g_dauern']['gentle'] == [48.0, 52.0, 56.0, 60.0, 64.0])
    L_(zl_, warte, st='on', pr='gentle', w='0')
    e = L_(zl_, warte, st='programmed', pr='automatic')[1]
    chk('LD4 LAUF_DAUER_V1 der Kanal nennt sie zum gewaehlten Programm (%s)' % e['teile']['fernstart'], (e['teile']['fernstart'].get('programm'), e['teile']['fernstart'].get('dauer_min')) == ('automatic', 148.0))
    ENDE_ = (4, 'program_ended', 'no_program')
    r_ = [ld_([(4, 'on', 'eco')] + f_).get('g_dauern') for f_ in ([(20, 'in_use', 'eco'), (4, 'off', 'no_program')], [(124, 'in_use', 'eco'), (4, 'off', 'no_program')], [(140, 'in_use', 'eco'), (4, 'failure', 'eco')],
          [(40, 'in_use', 'eco'), (4, 'program_interrupted', 'eco'), (92, 'in_use', 'eco'), ENDE_], [(60, 'in_use', 'eco'), (8, 'pause', 'eco'), (60, 'in_use', 'eco'), ENDE_], [(60, 'in_use', 'eco'), (40, 'pause', 'eco'), (60, 'in_use', 'eco'), ENDE_], [(20, 'in_use', 'eco'), ENDE_], [(60, 'in_use', 'eco'), ENDE_], [(100, 'in_use', 'eco'), (4, 'off', 'no_program')])]
    chk('LD5 LAUF_DAUER_V1 abgebrochen, Fehler, unterbrochen oder lange Pause: nicht gelernt; ohne gemeldetes Ende nur, wenn es lang genug war (%s)' % r_, r_ == [None, {'eco': [124.0]}, None, None, {'eco': [128.0]}, None, None, {'eco': [60.0]}, None])
    zk_ = {'g_lauf': {'ab': hh.t, 'um': hh.t, 'ganz': True, 'prog': {'a': 1}}, 'g_ruht': 'x', 'g_dauern': [1]}
    chk('LD6 LAUF_DAUER_V1 kaputter Merker wirft nicht', fs_dauer_lernen(dd.g, {}, zk_, hh.t + 60, False, 'off') is None and not zk_.get('g_lauf'))
    fr_ = lambda a_: L_(a_[0], a_[1], anm=a_[2], **AUS)   # noqa: E731
    pl_ = lambda m_: dict(warte, zusatz={'start': rahmen.iso(T0 + dt.timedelta(hours=7)), 'ende': rahmen.iso(T0 + dt.timedelta(hours=7, minutes=m_))})   # noqa: E731
    in_ = lambda h_: rahmen.iso(dt.datetime.fromtimestamp(t0).astimezone() + dt.timedelta(hours=h_))   # noqa: E731
    r_ = [fr_((von_(zm), pl_(240), dict(ANM, fertig_bis=in_(3.5), dauer_min=60.0)))[0], fr_((von_(zm), pl_(60), dict(ANM, fertig_bis=in_(3.5), dauer_min=240.0)))[0], fr_((von_(zm), pl_(240), dict(ANM, fertig_bis=in_(3.5))))[0]]
    chk('LD7 LAUF_DAUER_V1 umgewaehlt, der Plan ist noch der alte: es gilt die Dauer aus der Anmeldung (kurz: wartet, lang: jetzt), ohne sie die des Plans (%s)' % r_, [bool(x) for x in r_] == [False, True, True])
    zp_ = dict(von_(zm), g_dauern={zm['g_programm'].get('wert'): [240.0]})
    r_ = [bool(fr_((copy.deepcopy(z_), pl_(60), dict(ANM, fertig_bis=in_(3.5), von='popup')))[0]) for z_ in (zp_, zm)]
    chk('LD8 LAUF_DAUER_V1 im Popup angemeldet zaehlt die gemessene Dauer mit (%s)' % r_, r_ == [True, False])
    zu_ = dict(von_(zm), g_dauern={'power_wash': [240.0], 'eco': [60.0]})
    ap_ = dict(ANM, fertig_bis=in_(8), von='popup')
    r_ = [bool(L_(zu_, pl_(60), anm=ap_, **AUS)[0]), zu_['g_einmal'].get('dauer_gemessen'), bool(L_(zu_, None, anm=ap_, st='on', pr='power_wash')[0]), bool(L_(zu_, None, anm=dict(ap_, fertig_bis=in_(3)), st='on', pr='eco')[0]), zu_['g_einmal'].get('dauer_gemessen'), zu_['g_einmal'].get('dauer_plan')]
    chk('LD9 LAUF_DAUER_V1 im Popup, umgewaehlt, gerade ohne Plan: die Dauer des alten Programms bleibt nicht haengen (%s)' % r_, r_ == [False, 240.0, False, False, 60.0, 60.0])
    # GERAET_MELDET_V1, LAUF_MERKEN_V1: was das Geraet vor dem Start meldet
    um_['meldet'] = {'restzeit': 'sensor.test_fs_rest', 'programm': 'sensor.test_fs_prog', 'temperatur': 'sensor.test_fs_grad'}

    def gm_(z_, folge):   # (Minuten, Status, Programm, Restzeit, Grad, W)
        for mi_, st_, pr_, re_, gr_, w_ in folge:
            hh.setze('sensor.test_fs_rest', re_, unit_of_measurement='min'), hh.setze('sensor.test_fs_grad', gr_)
            while mi_ > 0:
                e_ = L_(z_, warte, min_=min(4, mi_), anm=None, st=st_, pr=pr_, w=str(w_), tuer='off', mobil='on')[1]
                mi_ -= 4
        return e_['teile']['fernstart']
    vier_ = lambda f_: tuple(f_.get(x_) for x_ in ('programm', 'dauer_min', 'dauer_von', 'kwh'))   # noqa: E731
    zl_, w65_, w50_ = von_({}), (4, 'programmed', 'comfort_wash', 152, 65, 0), (4, 'programmed', 'comfort_wash', 120, 50, 0)
    laeuft_ = lambda m_, w_, g_=65: [(m_, 'in_use', 'comfort_wash', 30, g_, w_), (4, 'program_ended', 'no_program', 'unknown', 'unknown', 0)]   # noqa: E731
    r_ = [vier_(gm_(zl_, [(4, 'on', 'eco', 235, 50, 0), w65_]))]
    gm_(zl_, laeuft_(160, 600))
    r_ += [zl_['g_laeufe'], vier_(gm_(zl_, [(4, 'on', 'eco', 235, 50, 0), w65_]))]
    gm_(zl_, [(4, 'on', 'eco', 235, 50, 0), w50_] + laeuft_(120, 300, 50))
    r_ += [vier_(gm_(zl_, [(4, 'on', 'eco', 235, 50, 0), w50_])), vier_(gm_(zl_, [w65_])), vier_(gm_(zl_, [(4, 'programmed', 'comfort_wash', 150, 60, 0)]))]
    k_ = [x_['kwh'] for x_ in zl_['g_laeufe']]
    chk('GM1 GERAET_MELDET_V1 die Dauer kommt schon vor dem ersten Lauf vom Geraet (152 min), danach mit dem, was es ueberzog; der Verbrauch vom gleich, sonst vom aehnlich eingestellten Lauf (%s)' % r_,
        r_[0] == ('comfort_wash', 152.0, 'geraet', None) and [(x_['min'], x_['was']) for x_ in r_[1]] == [(160.0, {'programm': 'comfort_wash', 'restzeit': 152.0, 'temperatur': 65.0})] and 1.5 < k_[0] < 1.7 and 0.5 < k_[1] < 0.7
        and r_[2] == ('comfort_wash', 160.0, 'geraet', k_[0]) and r_[3] == ('comfort_wash', 128.0, 'geraet', k_[1]) and r_[4][3] == k_[0] and r_[5][3] == k_[0])
    zl_ = von_({})
    gm_(zl_, [(4, 'on', 'eco', 235, 50, 0), w65_])
    f_ = L_(zl_, warte, st='off', pr='no_program', w='0')[1]['teile']['fernstart']
    hh.setze('sensor.test_fs_rest', 235, unit_of_measurement='min')
    r_ = [vier_(f_)[:3], zl_['g_meldet']['was']['restzeit']]
    zl_['g_programm']['geweckt'] = hh.t
    L_(zl_, warte, st='programmed', pr='eco')
    r_ += [zl_['g_meldet']['was']['restzeit'], meldet_gilt(zl_, 'eco', hh.t), meldet_gilt(zl_, 'comfort_wash', hh.t + MELDET_ALT_S + 60)]
    zl_ = von_({})
    gm_(zl_, [(4, 'on', 'eco', 235, 50, 0), w65_])
    a_ = dict(ANM, seit=in_(0), von='erkannt')
    r2_ = []
    for st_, p__, re_ in (('off', 'no_program', 'unknown'), ('programmed', 'eco', 235), ('off', 'no_program', 'unknown'), ('programmed', 'comfort_wash', 'unknown'), ('off', 'no_program', 'unknown')):
        hh.setze('sensor.test_fs_rest', re_, unit_of_measurement='min')
        r2_.append(vier_(L_(zl_, warte, anm=a_, st=st_, pr=p__, w='0')[1]['teile']['fernstart'])[:3])
    chk('GM2b GERAET_MELDET_V1 im Warten wieder eingeschaltet (zeigt Eco) oder die Restzeit fehlt kurz: Programm und Dauer bleiben (%s)' % r2_, r2_ == [('comfort_wash', 152.0, 'geraet')] * 5)
    chk('GM2 GERAET_MELDET_V1 es schlaeft: gemerkt; von uns geweckt zeigt es sein Standardprogramm: nicht gemerkt; anderes Programm oder zu alt: gilt nicht (%s)' % r_, r_ == [('comfort_wash', 152.0, 'geraet'), 152.0, 152.0, {}, {}])
    r_ = []
    for f_ in ([w65_] + laeuft_(20, 600), [w65_, (60, 'in_use', 'comfort_wash', 30, 65, 600), (4, 'off', 'no_program', 'unknown', 'unknown', 0)], [w65_, (160, 'in_use', 'comfort_wash', 30, 65, 600), (4, 'off', 'no_program', 'unknown', 'unknown', 0)],
               [(160, 'in_use', 'comfort_wash', 30, 65, 600), (4, 'program_ended', 'no_program', 0, 65, 0)], [w65_, (80, 'in_use', 'comfort_wash', 30, 65, 600), (4, 'unavailable', 'unavailable', 'unavailable', 'unavailable', 'unavailable')] + laeuft_(76, 600)):
        zl_ = von_({})
        gm_(zl_, f_)
        r_.append([(x_['min'], x_['kwh'] and round(x_['kwh'], 1)) for x_ in zl_.get('g_laeufe') or []])
    chk('GM3 LAUF_MERKEN_V1 abgebrochen oder ohne Anfang: nicht gemerkt; ohne gemeldetes Ende nur mit der ganzen Dauer; ein Aussetzer stoert nicht (%s)' % r_, r_[:4] == [[], [], [(160.0, 1.6)], []] and len(r_[4]) == 1 and r_[4][0][0] >= 160)
    zl_ = von_({})
    for u_, x_ in (('h', 2.5), ('s', 9000), ('min', 150), (None, 150), ('min', 2000), ('min', 'unknown')):
        hh.setze('sensor.test_fs_rest', x_, **({'unit_of_measurement': u_} if u_ else {}))
        zl_.setdefault('r', []).append(meldet_werte({'restzeit': 'sensor.test_fs_rest', 'trocken': 'sensor.fehlt'}, {'sensor.test_fs_rest': hh.zustand('sensor.test_fs_rest')}))
    chk('GM4 GERAET_MELDET_V1 Minuten, Stunden, Sekunden; ohne Einheit oder unglaubhaft: nichts (%s)' % zl_['r'], zl_['r'] == [{'restzeit': 150.0}] * 3 + [{}] * 3)
    um_.clear()
    zl_ = von_({})
    gm_(zl_, [(4, 'on', 'eco', 235, 50, 0), w65_] + laeuft_(160, 600))
    chk('GM5 GERAET_MELDET_V1 ohne Zuordnung: kein Merker, wie zuvor', not {'g_meldet', 'g_messung', 'g_laeufe', 'g_ohne_lauf'} & set(zl_))
    lx_ = lambda w_, **k_: {'min': 100.0, 'kwh': w_, 'was': k_}   # noqa: E731
    L2_ = {'g_laeufe': [lx_(1.0, programm='a', prognose=50, restzeit=90), lx_(0.5, programm='b', prognose=25, trocken='schrank'), lx_(0.9, programm='b', prognose=40, trocken='extra')]}
    r_ = [lauf_erwartet(L2_, x_) for x_ in ({'programm': 'neu', 'prognose': 30.0}, {'programm': 'neu'}, {'programm': 'b', 'trocken': 'extra', 'restzeit': 60.0}, {'programm': 'b', 'trocken': 'schrank', 'temperatur': 40.0}, {'programm': 'a', 'restzeit': 10.0})]
    chk('GM6 GERAET_MELDET_V1 nie gelaufenes Programm: die Prognose des Geraets, an den eigenen Laeufen geeicht; ohne sie nichts; Trockenstufe zaehlt; hoechstens die Haelfte drauf (%s)' % r_, r_ == [(None, 0.6), (None, None), (60.0, 0.9), (None, 0.5), (15.0, 1.0)])
    chk('GM7 LAUF_MERKEN_V1 kaputte Merker werfen nicht', lauf_erwartet({'g_laeufe': ['x', {}, {'was': 1}]}, {'programm': 'a'}) == (None, None) and meldet_gilt({'g_meldet': {'was': 3}}, 'a', hh.t) == {} and laenge_erwartet({'g_laeufe': ['x', {'was': None}]}) == {}
        and lauf_merken({'g_messung': 'x', 'g_ohne_lauf': 'y'}, hh.t, True, False, None) is None)
    # FRIST_WAHL_V1
    fz_ = {'fertig_regeln': [{'ab': '06:00', 'bis': '12:00'}, {'ab': '12:00', 'bis': '18:00'}, {'ab': '18:00', 'bis': '06:00'}]}
    um9_ = dt.datetime(2026, 12, 26, 9, 14).timestamp()
    zeig_ = lambda L__: [dt.datetime.fromtimestamp(x_).strftime('%d. %H:%M') for x_ in L__]   # noqa: E731
    r_ = [zeig_(fristen_wahl(fz_, um9_, 152.0, um9_ + 166 * 60)), zeig_(fristen_wahl(fz_, um9_, 180.0)), zeig_(fristen_wahl(dict(fz_, start_zeiten=[['20:00', '23:00']]), um9_, 152.0)), fristen_wahl({'fertig_regeln': None}, um9_, 60.0), fristen_wahl(fz_, um9_, None)]
    chk('FW1 FRIST_WAHL_V1 die anderen Zeiten der Regeln, die noch zu schaffen sind, auch mit den erlaubten Startzeiten (%s)' % r_, r_ == [['26. 18:00', '27. 06:00'], ['26. 18:00', '27. 06:00'], ['27. 06:00'], [], []])
    r_ = [L_(von_(zm), dict(warte, zusatz=dict(warte['zusatz'], fristen=[['x', 5]] * 6)), st='programmed', pr='power_wash')[1]['teile']['einmal'].get('fristen')]
    chk('FW2 FRIST_WAHL_V1 der Kanal gibt weiter, was der Plan zu den anderen Fristen sagt (%s)' % r_, r_ == [[['x', 5]] * 4])
    r_ = []
    for was_, z_ab in (('alt', None), ('neu', 1), ('ohne Angabe', 0), ('andere', 2)):
        z_ = von_(zm)
        ab__ = rahmen.iso(dt.datetime.fromtimestamp(hh.t + 60, dt.timezone.utc))
        a_ = dict(ANM, von='erkannt', frist=in_(9), frist_ab=ab__)
        zus_ = {} if z_ab == 0 else {'frist_ab': {None: None, 1: ab__, 2: in_(-9)}[z_ab]}
        L_(z_, dict(warte, zusatz=dict(warte['zusatz'], **zus_)), anm=a_, st='programmed', pr='power_wash')
        gp_ = (dd._E['teile'].get('einmal') or {}).get('geplant')
        n_ = [len(L_(z_, dict(los, zusatz=zus_), min_=x_, anm=a_, st='programmed', pr='power_wash')[0]) for x_ in (4, 4, 4, 4, 60)]
        r_.append((was_, gp_ is not None, n_))
    chk('FW3 FRIST_WAHL_V1 ein Plan zur alten Frist startet nie, auch nicht nach einer Stunde, und nennt keine Startzeit; einer zur neuen startet gleich (%s)' % r_,
        [(x_[1], sum(x_[2])) for x_ in r_] == [(False, 0), (True, 1), (True, 1), (False, 0)] and r_[1][2][0] == 1 and r_[2][2][0] == 0)
    # LAENGE_V1: am Stecker, Lauf fuer Lauf so gemerkt, wie der Mensch ihn nannte
    zl_, t_ = {}, 1e9
    for i_, (la_, n_) in enumerate((('kurz', 10), ('lang', 40), ('kurz', 12))):
        for m_ in range(3):
            t_ += 240
            lauf_merken(zl_, t_, False, False, 0.0, {'laenge': la_})
        for m_ in range(n_):
            t_ += 240
            lauf_merken(zl_, t_, True, False, 600.0, {'laenge': la_})
        lauf_merken(zl_, t_ + 240, False, True, 0.0, bis=t_ - 480)
    r_ = laenge_erwartet(zl_)
    chk('LL1 LAENGE_V1 kurz und lang gelernt, der Lauf endet, wo die Leistung zuletzt fiel (%s)' % r_, sorted(r_) == ['kurz', 'lang'] and (r_['kurz'][0], r_['lang'][0]) == (36.0, 148.0) and 0.3 < r_['kurz'][1] < 0.5 and 1.4 < r_['lang'][1] < 1.7)
    zz = von_(zm)
    r_ = [L_(zz, los, **AUS)[0], L_(zz, los, st='on', pr='eco')[0]]
    zg = copy.deepcopy(zz)   # Start gesendet
    r_ += [L_(zz, los, min_=120, **AUS)[0]] + [L_(zz, los, min_=25)[0] for _i in range(3)]
    chk('PGZ1 Start gesendet, Lauf nicht gesehen, wieder aus -> nie ein zweites Mal, FEHLER sagt es (%s)' % dd._E['grund'], r_ == [[WECK], [START], [], [], [], []] and dd._E['fehler'] and 'nachsehen' in dd._E['grund'])
    zw_, di_ = von_(zm), hh.dienst

    def weckt_ohne(d_, n_, x_):   # WECK_ANTWORT_V1: Home Assistant antwortet mit einem Fehler, der Befehl ging trotzdem hinaus
        di_(d_, n_, x_)
        raise OSError('HTTP 500')
    hh.dienst = weckt_ohne
    try:
        r_ = [L_(zw_, los, **AUS)[0]]
    except OSError as x_:
        r_ = [str(x_)]
    finally:
        hh.dienst = di_
    r_ += [L_(zw_, los, st='on', pr='eco')[0]]
    chk('WA1 WECK_ANTWORT_V1 Aufwecken ohne Bestaetigung ist kein Fehler, der naechste Lauf startet einmal (%s)' % r_, r_ == [[WECK], [START]])
    def ng_(x_, faul=1, z_=None, wach=False):   # NICHT_GESENDET_V1: die ersten faul Befehle enden mit x_ (nichts kam an), danach geht alles -> (Dienste je Lauf, Merker nach dem ersten)
        z_ = von_(zm) if z_ is None else z_
        n_ = [0]

        def faul_(d_, dn_, dd_):
            n_[0] += 1
            if n_[0] <= faul:
                raise x_
            return di_(d_, dn_, dd_)
        kw_ = AUS if wach else dict(st='on', pr='eco')
        if not wach:
            L_(z_, los, **AUS)
        hh.dienst, r_, m_ = faul_, [], None
        try:
            for i_ in range(3):
                try:
                    r_.append(L_(z_, los, **kw_)[0])
                except OSError:
                    r_.append('Fehler')
                m_ = copy.deepcopy(((z_.get('g_fernstart') or {}).get('druecke'), (z_.get('g_fernstart') or {}).get('geweckt'), z_.get('g_start'))) if i_ == 0 else m_
        finally:
            hh.dienst = di_
        return r_, m_
    H_ = lambda c_: urllib.error.HTTPError('http://x', c_, 'x', {}, None)   # noqa: E731
    r_ = [ng_(x_)[0] for x_ in (urllib.error.URLError(ConnectionRefusedError(111, 'x')), ConnectionRefusedError(111, 'x'), H_(403))]
    chk('NG1 NICHT_GESENDET_V1 der Startbefehl kam sicher nicht an (App stoppt gerade, abgewiesen): der naechste Lauf holt ihn genau einmal nach (%s)' % r_, r_ == [['Fehler', [START], []]] * 3)
    r_ = [ng_(x_)[0] for x_ in (H_(500), H_(502), H_(400), TimeoutError('x'), ConnectionResetError(104, 'x'), urllib.error.URLError(ConnectionResetError(104, 'x')))]
    chk('NG2 NICHT_GESENDET_V1 vielleicht angekommen: nie ein zweiter Befehl (%s)' % r_, r_ == [['Fehler', [], []]] * 6)
    r_ = ng_(H_(403), wach=True)
    chk('NG3 NICHT_GESENDET_V1 Aufwecken abgewiesen: nicht gezaehlt, der naechste Lauf weckt (%s)' % (r_,), r_[0][:2] == ['Fehler', [WECK]] and not r_[1][1])
    zf = von_(zm)   # LUECKE_V1: feste Frist vergeht, waehrend Home Assistant weg ist
    af_ = dict(ANM, fertig_bis=rahmen.iso(T0 + dt.timedelta(hours=4)))
    r_ = [L_(zf, warte, anm=af_, **AUS)[0], L_(zf, los, min_=500, anm=af_, **AUS)[0], L_(zf, los, anm=af_)[0]]
    chk('PGZ1g feste Frist ungesehen vorbei -> kein Wecken, kein Start hinterher (%s)' % dd._E['grund'], r_ == [[]] * 3 and phase(dd._E) == 'fertig')
    zf = von_(zm)
    r_ = [L_(zf, warte, **AUS)[0], L_(zf, warte, min_=500, **AUS)[0], L_(zf, los, **AUS)[0], L_(zf, los)[0]]
    chk('PGZ1h Uhrzeit-Frist ungesehen vorbei -> nie am naechsten Tag aus der alten Anmeldung (%s)' % dd._E['grund'], r_ == [[]] * 4 and phase(dd._E) == 'fertig')
    gz_ = dd.g['ziel']   # FRIST_LUECKE_V1 am Geraet mit Programm: es schlaeft, die App war ueber den spaetesten Start weg
    try:
        zl_, tl_ = von_(zm), t0 + 20 * 60
        rel_ = lambda h_: (dt.datetime.fromtimestamp(tl_) + dt.timedelta(hours=h_)).strftime('%H:%M')   # noqa: E731
        dd.g['ziel'] = dict(gz_, dauer_min=120, fertig_regeln=[{'ab': rel_(-1), 'bis': rel_(5)}, {'ab': rel_(5), 'bis': rel_(17)}])
        dd.g['ziel'].pop('fertig_bis', None)
        a0_ = dict(ANM, seit=rahmen.iso(dt.datetime.fromtimestamp(tl_ - 60, dt.timezone.utc)))
        r_ = [L_(zl_, warte, anm=a0_, **AUS), L_(zl_, dict(los, zusatz={'start': rahmen.iso(dt.datetime.fromtimestamp(tl_ + 3 * 3600, dt.timezone.utc))}), min_=225, anm=a0_, **AUS)]
        ab_ = rahmen.iso(dt.datetime.fromtimestamp(hh.t, dt.timezone.utc))
        al_ = dict(a0_, frist=rahmen.iso(dt.datetime.fromtimestamp(tl_ + 17 * 3600, dt.timezone.utc)), frist_ab=ab_)
        r_ += [L_(zl_, los, anm=al_, **AUS), L_(zl_, warte, min_=20, anm=al_, **AUS), L_(zl_, los, min_=60, anm=al_, **AUS), L_(zl_, los, anm=al_, st='on', pr='eco')]
    finally:
        dd.g['ziel'] = gz_
    chk('FL6 FRIST_LUECKE_V1 Geschirrspueler schlaeft, App ueber den spaetesten Start weg -> weder wecken noch starten; zur neuen Zeit wecken und genau ein Start (%s)' % [(x_[0], x_[1]['grund'][:60]) for x_ in r_],
        [x_[0] for x_ in r_] == [[]] * 4 + [[WECK], [START]])
    zk = von_(zg)
    r_ = [L_(zk, los, min_=30, **AUS)[0], L_(zk, los, min_=1, **dict(ECO, pr='intensive'))[0], L_(zk, los)[0]]
    chk('PGZ1f kurz nach dem Start anders gewaehlt -> kein zweiter Befehl, der erste Lauf koennte noch laufen', r_ == [[]] * 3)
    zz = von_(zg)
    L_(zz, los, min_=195, **AUS)
    s_, e = L_(zz, los, min_=1, **dict(ECO, pr='intensive'))
    chk('PGZ1b danach bewusst intensive gewaehlt -> das ist ein neuer Lauf (%s)' % s_, s_ == [('miele', 'set_program', {'device_id': 'a' * 32, 'program_id': 205})])
    zz = von_(zg)
    L_(zz, los, min_=120, **AUS)
    s_, e = L_(zz, los, min_=1, **ECO)
    s2_, e2 = L_(zz, los, min_=3)
    chk('PGZ1e danach nur wach mit Eco -> kein Start', not s_ and not s2_)
    s_, e = L_(zz, los, min_=24 * 60, **AUS)
    chk('PGZ1c nach der Frist beendet (%s)' % e['grund'], not s_ and phase(e) == 'fertig')
    # VERPASST_V1: ein misslungener Start bleibt sichtbar
    zz = von_(zm)
    r_ = [L_(zz, los, **AUS)[0], L_(zz, los, st='on', pr='eco')[0]]
    L_(zz, los, min_=900, **AUS)
    s_, e = L_(zz, los, anm=None, **AUS)
    s2_, e2 = L_(zz, los, anm=None, st='on', pr='power_wash', tuer='on')
    chk('PGV1 Start blieb ohne Lauf -> nach der Frist weiter FEHLER, bis neu gewaehlt ist (%s | %s)' % (e['grund'], e2['grund']),
        r_ == [[WECK], [START]] and e['fehler'] and 'blieb ohne Lauf' in e['grund'] and not e2['fehler'] and not zz.get('g_verpasst'))
    zz = von_(zm)
    r_ = [L_(zz, los, min_=m, st='off', pr='no_program', w='0', tuer='on', mobil='on') for m in (1, 900, 60)]
    chk('PGV2 Tuer bis nach der Frist offen -> FEHLER sagt, dass es nicht lief (%s)' % r_[-1][1]['grund'],
        not any(x[0] for x in r_) and not r_[0][1]['fehler'] and r_[-1][1]['fehler'] and 'nicht gestartet' in r_[-1][1]['grund'])
    s_, e = L_(zz, los, st='in_use', pr='power_wash', w='1800', tuer='off')
    chk('PGV3 von Hand gestartet -> kein FEHLER mehr (%s)' % e['grund'], not e['fehler'] and not zz.get('g_verpasst'))
    zz = von_(zg)
    r_ = [L_(zz, warte, anm=None, st='on', pr='eco', tuer='off')[0], L_(zz, los, st='on')[0], L_(zz, los, st='unavailable')[0], L_(zz, los, st='on', min_=15)[0]]
    chk('PGZ1d Anmeldung kurz weg oder Status kurz unlesbar -> kein zweiter Start', r_ == [[]] * 4)
    zz = von_(zg)
    r_ = [L_(zz, los, min_=2, st='on', pr='eco')[0] for _i in range(4)] + [L_(zz, los, min_=5)[0], L_(zz, los)[0]]
    chk('PGZ11 Lauf kommt erst nach Minuten oder nie -> nie ein zweiter Befehl, nach 10 min FEHLER (%s)' % dd._E['grund'], r_ == [[]] * 6 and dd._E['fehler'])
    s_, e = L_(zz, los, st='in_use', w='900')
    s2_, e2 = L_(zz, los, min_=2, **ECO)
    chk('PGZ5 Lauf abgebrochen, zeigt Eco -> kein Neustart (%s)' % e2['grund'], not s_ and not s2_ and phase(e2) == 'laeuft')
    zz = von_(zm)
    r_ = [L_(zz, los, **AUS)[0], L_(zz, warte, st='on', pr='eco')[0]]
    chk('PGZ2a geweckt, Plan sagt jetzt spaeter -> kein Start, wartet', r_ == [[WECK], []] and phase(dd._E) == 'wartet')
    r_ = [L_(zz, warte, **AUS)[0], L_(zz, los, min_=5)[0], L_(zz, los, st='on', pr='eco')[0]]
    chk('PGZ2b schlaeft wieder ein, Plan sagt jetzt -> wecken und mit PowerWash starten', r_ == [[], [WECK], [START]])
    zz = von_(zm)
    [L_(zz, los, min_=4, **AUS) for _i in range(3)]
    r_ = [L_(zz, warte, min_=60, st='programmed', pr='intensive')[0]]
    chk('PGZ2d Wecken gescheitert, spaeter von Hand eingeschaltet -> kein Start ausser der Zeit', r_ == [[]] and phase(dd._E) == 'wartet')
    zz = von_(zm)
    L_(zz, warte, **ECO)
    L_(zz, warte, anm=None)
    s_, e = L_(zz, los)
    chk('PGZ3 Anmeldung einen Lauf weg, waehrend es Eco zeigt -> PowerWash bleibt (%s)' % s_, s_ == [START])
    zz = von_(zm)
    L_(zz, los, **AUS)
    r_ = [L_(zz, warte, anm=None)] + [L_(zz, warte, anm=None, **ECO) for _i in range(3)]
    chk('PGZ4 nach dem Wecken abgemeldet -> meldet sich nicht wieder an', not any(x[0] or phase(x[1]) == 'erkannt' for x in r_))
    zz = von_(zm)
    L_(zz, warte, **dict(ECO, pr='intensive'))
    L_(zz, warte, tuer='on')
    L_(zz, warte, pr='eco')
    L_(zz, warte, tuer='off')
    chk('PGZ6 Eco bei offener Tuer gewaehlt -> gilt', zz['g_programm']['wert'] == 'eco')
    zz = von_(zm)
    r_ = [L_(zz, los, **AUS)[0], L_(zz, los, st='on', pr='eco', mobil='off')[0], L_(zz, los, pr='power_wash')[0], L_(zz, los, pr='eco')[0], L_(zz, los, pr='intensive')[0], L_(zz, los, mobil='on')[0]]
    zz = von_(zm)
    r7_ = [L_(zz, x_, **y_)[0] for x_, y_ in ((los, AUS), (warte, {'st': 'on', 'pr': 'eco'}), (warte, {'pr': 'intensive'}), (warte, {'pr': 'eco'}))]
    chk('PGZ7c nach unserem Wecken intensive, dann bewusst Eco -> Eco gilt', r7_ == [[WECK], [], [], []] and zz['g_programm']['wert'] == 'eco')
    zz = von_(zm)
    r7_ = [L_(zz, x_, **y_)[0] for x_, y_ in ((los, AUS), (warte, {'st': 'on', 'pr': 'intensive'}), (warte, {'pr': 'eco'}))]
    chk('PGZ7d nach unserem Wecken erst ein altes Programm, dann Eco von allein -> PowerWash bleibt', zz['g_programm']['wert'] == 'power_wash')
    chk('PGZ7 nach unserem Wecken umgewaehlt -> die neue Wahl startet, Eco von allein nie (%s)' % r_[-1], r_ == [[WECK], [], [], [], [], [('miele', 'set_program', {'device_id': 'a' * 32, 'program_id': 205})]])
    zz = von_({})
    r_ = [L_(zz, los, anm=None, **AUS)] + [L_(zz, los, anm=None, **ECO) for _i in range(2)]
    chk('PGZ8 nur eingeschaltet, zeigt den Standard -> meldet nicht an (%s)' % r_[-1][1]['teile']['fernstart']['lage'], not any(x[0] or phase(x[1]) == 'erkannt' for x in r_) and 'Standardprogramm' in r_[-1][1]['teile']['fernstart']['lage'])
    chk('PGZ8c und der Grund sagt, was zu tun ist (%s)' % r_[-1][1]['grund'], 'zeigt nur sein Standardprogramm' in r_[-1][1]['grund'])
    r_ = [L_(zz, los)[0], L_(zz, los)[0]]
    s_ = r_[0] + r_[1]
    chk('PGZ8b selbst angemeldet, waehrend es Eco zeigt -> Eco ist gemeint', s_ == [('miele', 'set_program', {'device_id': 'a' * 32, 'program_id': 200})])
    zz = von_(zm)
    L_(zz, warte, **AUS)
    [L_(zz, warte, min_=6, anm=None) for _i in range(3)]
    s_, e = L_(zz, los, anm=dict(ANM, seit=rahmen.iso(T0 + dt.timedelta(days=9))))
    chk('PGZ9 abgemeldet, spaeter neu angemeldet ohne Wahl -> das alte Programm startet nicht (%s)' % e['grund'], not s_ and not zz['g_programm'].get('wert'))
    zz = von_({})
    L_(zz, warte, anm=None, mobil='off', **{k_: v_ for k_, v_ in dict(ECO, pr='power_wash').items() if k_ != 'mobil'})
    L_(zz, warte, anm=None, **AUS)
    w1_ = zz['g_programm'].get('wert')
    L_(zz, warte, min_=13 * 60, anm=None)
    chk('PGZ9b Wahl ohne Anmeldung: gilt, aber nicht bis morgen', w1_ == 'power_wash' and not zz['g_programm'].get('wert'))
    zz = von_(zg)
    L_(zz, los, st='in_use', pr='power_wash', w='900', tuer='off', mobil='on')
    L_(zz, los, st='program_ended', w='1')
    r_ = [L_(zz, los, min_=10, anm=None, st='on', pr='power_wash'), L_(zz, los, anm=None, st='programmed')]
    chk('PGZ5b nach dem Lauf steht noch PowerWash da (sauberes Geschirr) -> keine neue Anmeldung', not any(x[0] or phase(x[1]) == 'erkannt' for x in r_))
    # Nachpruefer 22.12.2026 (PGN + Nummer des Fundes)
    A2 = dict(ANM, seit=rahmen.iso(T0 + dt.timedelta(minutes=21)))
    A3 = dict(ANM, seit=rahmen.iso(T0 + dt.timedelta(hours=30)))
    zz = von_(zg)
    r_ = [L_(zz, los, st='programmed', pr='power_wash', w='0', tuer='off', mobil='on')[0], L_(zz, los, anm=A2)[0], L_(zz, los, min_=15, anm=A2)[0], L_(zz, los, anm=A3)[0]]
    chk('PGN1 kurz nach dem Start neu angemeldet oder Popup-Zeit geaendert -> nie ein zweiter Start', r_ == [[]] * 4)
    zz = von_(zg)
    r_ = [L_(zz, los, min_=5, anm=None, st='unavailable', pr='unavailable')[0] for _i in range(6)] + [L_(zz, los, min_=3, st='on', pr='eco')[0] for _i in range(3)]
    chk('PGN2 HA samt Anmeldung nach dem Start ausgefallen, wach mit Eco zurueck -> kein zweiter Start', r_ == [[]] * 9)
    zz = von_(zm)
    r_ = [L_(zz, warte, st='unavailable', pr='unavailable', w='unavailable')[0], L_(zz, warte, min_=90, st='program_ended', w='1')[0], L_(zz, los, min_=6)[0], L_(zz, los, **AUS)[0]]
    chk('PGN3 von Hand gelaufen, ohne dass der Treiber es sah: Ende gesehen -> fertig, nie nochmal (%s)' % dd._E['grund'], r_ == [[]] * 4 and phase(dd._E) == 'fertig')
    zz = von_({})
    [L_(zz, warte, anm=None, **ECO) for _i in range(4)]
    r_ = [L_(zz, warte, anm=None, **AUS)[0], L_(zz, warte)[0], L_(zz, los)[0], L_(zz, los, st='on', pr='eco')[0]]
    chk('PGN4 Eco steht da, schlaeft ein, DANN im Popup angemeldet -> weckt und startet Eco (%s)' % dd._E['grund'], r_ == [[], [], [WECK], [('miele', 'set_program', {'device_id': 'a' * 32, 'program_id': 200})]])
    zz = von_(zm)
    r_ = [L_(zz, los, **AUS)[0], L_(zz, los, st='on', pr='no_program', w='30')[0], L_(zz, los, pr='eco', w='30')[0]]
    chk('PGN5 wach und zieht 30 W -> kein Lauf, startet', sorted(map(str, r_)) == sorted(map(str, [[WECK], [START], []])) and phase(dd._E) == 'laeuft')
    zz = von_(zm)
    [L_(zz, los, min_=4, **AUS) for _i in range(3)]
    r_ = [L_(zz, warte, min_=120, st='programmed', pr='intensive')[0], L_(zz, los)[0]]
    chk('PGN6 Wecken gescheitert, Stunden spaeter intensive gewaehlt -> intensive', r_ == [[], [('miele', 'set_program', {'device_id': 'a' * 32, 'program_id': 205})]])
    zz = von_({})
    r_ = [L_(zz, los, **AUS)[0], L_(zz, los, st='programmed', pr='eco')[0], L_(zz, los, pr='power_wash')[0]]
    chk('PGN7 angemeldet, Plan sagt jetzt, Mensch schaltet erst ein -> wartet die Wahl ab', r_ == [[], [], [START]])
    zz = von_(zg)
    r_ = [L_(zz, los, st='in_use', pr='power_wash', w='900', tuer='off', mobil='on')[0], L_(zz, los, st='program_ended', w='1')[0], L_(zz, los, anm=None)[0], L_(zz, los, st='programmed', pr='intensive')[0], L_(zz, los, pr='power_wash')[0]]
    chk('PGN9 dieselbe Anmeldung nach dem Lauf kurz weg, neue Wahl -> startet in ihr nicht mehr', r_ == [[]] * 5)
    s_, e = L_(zz, los, min_=2, anm=A3)
    chk('PGN9b neue Anmeldung mit dieser Wahl -> startet', s_ == [START])
    zz = von_(zg)
    L_(zz, los, st='in_use', pr='power_wash', w='900', tuer='off', mobil='on')
    L_(zz, los, st='program_ended', w='1')
    L_(zz, warte, anm=None, st='unavailable', pr='unavailable')
    s_, e = L_(zz, warte, min_=20 * 60, anm=None, st='programmed', pr='power_wash', w='0')
    s2_, e2 = L_(zz, warte, anm=None)
    chk('PGN10 das Ausschalten nach dem Lauf nicht gesehen, am naechsten Tag gewaehlt -> erkannt', phase(e) == 'erkannt' or phase(e2) == 'erkannt')
    zz = von_(zm)
    s_, e = L_(zz, los, min_=48 * 60, anm=A3, **AUS)
    chk('PGN11 Treiber stand zwei Tage, neue Anmeldung -> das alte Programm startet nicht', not s_)
    # dritter Pruefer 22.12.2026 (PGD + Nummer des Fundes)
    iso_ = lambda min_: rahmen.iso(T0 + dt.timedelta(minutes=min_))   # noqa: E731
    E_ = lambda min_: {'seit': iso_(min_), 'fertig_bis': None, 'von': 'erkannt'}   # noqa: E731
    sp_ = lambda e, a: _t(e['teile']['einmal']['start']) >= _t(a['seit'])   # noqa: E731  der Motor loescht nur einen Lauf nach der Anmeldung
    zz = von_(zg)
    L_(zz, los, st='in_use', pr='power_wash', w='900', tuer='off', mobil='on')
    L_(zz, los, st='program_ended', w='1')
    L_(zz, warte, anm=None, **AUS)
    A9 = E_(20 + 24 * 60)
    s_, e = L_(zz, warte, min_=24 * 60, anm=A9, st='in_use', pr='power_wash', w='900')
    chk('PGD1 am naechsten Tag gewaehlt und gleich selbst gestartet -> eigener Lauf, Start nach der Anmeldung', not s_ and phase(e) == 'laeuft' and sp_(e, A9))
    zz = von_(zg)
    A8 = E_(20 + 180)
    s_, e = L_(zz, los, min_=181, anm=A8, **AUS)
    chk('PGD2 nach unbestaetigtem Start neu angemeldet -> Ende gehoert zu dieser Anmeldung', not s_ and sp_(e, A8))
    r_ = [L_(zz, warte, anm=A8, st='programmed', pr='eco')[0], L_(zz, warte, anm=A8, pr='intensive')[0]]
    chk('PGD2b danach neu gewaehlt -> wartet wieder auf den Plan', r_ == [[], []] and phase(dd._E) == 'wartet')
    zz = von_({})
    L_(zz, warte, anm=None, **ECO)
    L_(zz, warte, anm=None, pr='power_wash')
    L_(zz, warte)
    r_ = [L_(zz, warte, anm=None), L_(zz, warte, anm=None, st='unavailable', pr='unavailable'), L_(zz, warte, anm=None, st='programmed', pr='power_wash'), L_(zz, warte, anm=None)]
    chk('PGD3 Nicht starten, danach ein Aussetzer mit demselben Programm -> meldet sich nicht wieder an', not any(phase(x[1]) == 'erkannt' for x in r_))
    r_ = [L_(zz, warte, anm=None, st='unavailable', pr='unavailable'), L_(zz, warte, anm=None, st='on', pr='eco')]
    chk('PGD3b unlesbar, danach Eco -> keine Wahl', not zz['g_programm'].get('wahl') and zz['g_programm'].get('wert') == 'power_wash')
    zz = von_(zm)
    s_, e = L_(zz, los, **AUS)
    chk('PGD8 nur geweckt -> der Kanal sagt noch wartet, geplant jetzt', s_ == [WECK] and phase(e) == 'wartet' and _t(e['teile']['einmal']['geplant']) == hh.t)
    dict_ = lambda x_, nr_: (x_[0], x_[1], dict(x_[2], program_id=nr_))   # noqa: E731

    def bz_(von, plan_, **a_):   # BEDENKZEIT_V1: uebernommen, 2 s spaeter ein Lauf, nach 40 s umgewaehlt, dann 30 s und noch einmal 31 s
        z_ = von_({})
        L_(z_, plan_, anm=None, **ECO)
        L_(z_, plan_, anm=None, pr='intensive')
        am_ = dict({'seit': rahmen.iso(dt.datetime.fromtimestamp(hh.t).astimezone()), 'fertig_bis': None, 'von': von}, **a_)
        return [L_(z_, plan_, min_=s_ / 60.0, anm=am_, **p_) for s_, p_ in ((2, {}), (40, {'pr': 'power_wash'}), (30, {}), (31, {}))]
    b_ = bz_('erkannt', los)
    chk('BZ1 BEDENKZEIT_V1 eben uebernommen, Plan sagt jetzt: erst 60 s nach der letzten Wahl, dann ein Start mit dem zuletzt gewaehlten (%s)' % [x[1]['grund'] for x in b_],
        [x[0] for x in b_] == [[], [], [], [START]] and [phase(x[1]) for x in b_[:3]] == ['wartet'] * 3 and all(x[1]['grund'].startswith('eben uebernommen') for x in b_[:3]))
    chk('BZ2 selbst angemeldet oder jetzt starten -> gleich', bz_('Nutzer', los)[0][0] == [dict_(START, 205)])
    spaet_ = rahmen.iso(dt.datetime.fromtimestamp(hh.t).astimezone() + dt.timedelta(minutes=30))
    b_ = bz_('erkannt', warte, fertig_bis=spaet_)
    chk('BZ3 knappe Frist: dieselbe Bedenkzeit, danach der Start (%s)' % [x[1]['grund'] for x in b_], [x[0] for x in b_] == [[], [], [], [START]])
    zz = von_({})
    AE = E_(20)
    L_(zz, warte, anm=None, **ECO)
    L_(zz, warte, anm=None, pr='power_wash')
    L_(zz, warte, anm=AE)
    [L_(zz, los, min_=4, anm=AE, **AUS) for _i in range(3)]
    r_ = [L_(zz, warte, min_=20 * 60, anm=AE, **ECO)[1], L_(zz, warte, anm=AE, pr='power_wash')[1], L_(zz, warte, anm=None)[1]]
    chk('PGD9 Wecken gescheitert, am naechsten Tag neu gewaehlt -> alte Anmeldung fertig, neu uebernommen', [phase(x) for x in r_[1:]] == ['fertig', 'erkannt'])
    zz = von_({})
    AS = {'seit': iso_(20), 'fertig_bis': iso_(25), 'von': 'Popup'}
    r_ = [L_(zz, los, anm=AS, **AUS), L_(zz, los, min_=16, anm=AS), L_(zz, los, min_=120, anm=AS, **ECO), L_(zz, los, anm=AS, pr='power_wash')]
    chk('PGD10 jetzt starten ohne Programm -> nach 15 min beendet, startet nicht Stunden spaeter', not any(x[0] for x in r_) and phase(r_[1][1]) == 'fertig')
    zz = von_(zg)
    L_(zz, los, st='in_use', pr='power_wash', w='900', tuer='off', mobil='on')
    r_ = [L_(zz, los, **ECO), L_(zz, los, pr='intensive'), L_(zz, los, min_=6), L_(zz, los, anm=None)]
    chk('PGD11 abgebrochen und gleich neu gewaehlt -> erst fertig, dann neu uebernommen', not any(x[0] for x in r_) and [phase(x[1]) for x in r_[2:]] == ['fertig', 'erkannt'])
    G12 = dict(Gm, leistung=dict(Gm['leistung'], messung=None))
    z12 = {}
    u12 = lambda st, tu, tt: _entscheide_einmal(G12, dict(fw(st), **{'binary_sensor.test_fs_tuer': _w(tu), 'binary_sensor.test_fs_mobil': _w('on'), 'sensor.test_fs_prog': _w('power_wash')}), los, z12, tt, None, {'anmeldung': ANM}, {})   # noqa: E731
    [u12(*x_) for x_ in (('programmed', 'off', t0), ('in_use', 'off', t0 + 60), ('off', 'on', t0 + 6000), ('off', 'on', t0 + 6000 + 3600))]
    chk('PGZ12 ohne Leistungsmessung, danach Tuer offen -> fertig', (z12.get('g_einmal') or {}).get('phase') == 'fertig')
    shutil.rmtree(mo_, ignore_errors=True)
    # --- Teil: Druck, Wiederholung, Grenze, nie stop
    h = HaAttrappe(t0)
    h.setze('button.test_fs_start', '2026-12-12T10:00:00+00:00')
    h.setze('sensor.test_fs_status', 'programmed')
    h.setze('sensor.test_fs_w', '0.0')
    dev = teil_neu(h, G, 'ding_fs', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr)
    dev.umfeld = {'anmeldung': ANM}
    for st_, kn_, w_, soll_ in (('programmed', 'unknown', 0.0, (False, True)), ('programmed', 'unavailable', 0.0, (False, False)), ('programmed', 'unknown', 12.0, (False, True)),
                                ('programmed', 'unknown', 300.0, (True, False)), ('off', 'unknown', 300.0, (True, False)), ('program_ended', 'unknown', 12.0, (False, False))):
        l_ = fernstart_lage(G, {'sensor.test_fs_status': _w(st_), 'button.test_fs_start': _w(kn_)}, w_, 5.0)
        chk('FS14b Status %s, Knopf %s, %g W -> laeuft %s, bereit %s (%s)' % (st_, kn_, w_, soll_[0], soll_[1], l_), l_[:2] == soll_)
    for st_, kn_, soll_ in (('programmed', 'unavailable', True), ('off', 'unavailable', False), ('programmed', 'unknown', False), ('in_use', 'unavailable', False)):   # KNOPF_ZU_V1
        kz_ = ent(G, fw(st_, w=900.0 if st_ == 'in_use' else 0.0, knopf=kn_), _zeile('aus'), {}, anm=None)
        chk('FS14f KNOPF_ZU_V1 Status %s, Knopf %s -> Hinweis %s, nie ein Druck (%s)' % (st_, kn_, soll_, kz_['grund']), ('Start-Knopf ist gesperrt' in kz_['grund']) == soll_ and kz_['soll'] == {'start': 'off'})
    dn_, zn_ = [], {}   # NACH_LAUF_V1: Lauf fertig, Status wieder 'startbereit' (Fernstart bleibt an) -> keine neue Anmeldung, bis es einmal nicht bereit war
    for st_, w_, a_ in (('programmed', 0.0, ANM), ('in_use', 900.0, ANM), ('programmed', 0.0, ANM), ('programmed', 0.0, ANM), ('programmed', 0.0, None), ('programmed', 0.0, None), ('off', 0.0, None), ('programmed', 0.0, None)):
        en_ = ent(G, fw(st_, w=w_), _zeile('aus'), zn_, anm=a_, t=T0 + dt.timedelta(minutes=10 * (len(dn_) + 1)))
        zn_ = en_['zustand']
        dn_.append((en_['teile'].get('einmal') or {}).get('phase'))
    chk('FS14d NACH_LAUF_V1 nach dem Lauf noch startbereit -> erst nach einer Ruhe wieder erkannt (%s)' % dn_, dn_[3:] == ['fertig', None, None, None, 'erkannt'])
    GS_ = _hg_testgeraet()
    GS_['ziel'] = dict(GS_['ziel'], start_erkennen=True)
    # NACH_LAUF_V2 (Zweitpruefer 22.12.): Minute fuer Minute mit dem echten FernstartTeil; die Maschine laeuft nach dem Befehl 60 min, dann steht sie wieder auf 'stop'
    def nl_(welt, bis, weg='select', geht_an=True, von='erkannt', plan=60, ab=None, luecke=(), popup=None, anm_=None, popup_weg=(), spaet=(None, None)):   # luecke: Minuten ohne Lauf der Regel; popup: Datum 'fertig bis'; welt(Minute) -> (Fernstart, Tuer, da?) -> (Minuten der Befehle, Verlauf)
        gn_ = _fs_testgeraet()
        gn_['leistung'] = dict(gn_['leistung'], messung=None)
        kn_ = 'select.test_fs_b' if weg == 'select' else 'button.test_fs_start'
        gn_['schalten'].update(kontakte=[{'id': 'start', 'entity': kn_, **({'option': 'run'} if weg == 'select' else {'ziel': None})}], status={
            'entity': 'sensor.test_fs_status', 'bereit': ['stop'], 'laeuft': ['run', 'pause'],
            'nur_wenn': [{'entity': 'binary_sensor.test_fs_mobil', 'zustand': 'on', 'text': 'Fernstart aus'}, {'entity': 'binary_sensor.test_fs_tuer', 'zustand': 'off', 'text': FS_TUER_TEXT}]})
        hn_ = HaAttrappe(t0)
        if popup:
            gn_['ziel'] = dict(gn_['ziel'], anmeldung_helfer={'entity': 'input_boolean.test_p'}, fertig_bis={'entity': 'input_datetime.test_p', 'vorgabe': '18:00'})
        dn_, zn_, ab_, rest_, L_, S_, n_ = teil_neu(hn_, gn_, 'ding_fs', uhr=hn_.uhr, schlaf=hn_.schlaf, mono=hn_.uhr), {}, 0, 0, [], [], 0
        for m_ in range(bis):
            t_ = T0 + dt.timedelta(minutes=m_)
            hn_.t = t0 + 60 * m_
            anm_ = spaet[1] if m_ == spaet[0] else anm_   # spaeter in der App angemeldet
            fern_, tuer_, da_ = welt(m_)
            rest_ = max(0, rest_ - 1)
            for e_, v_ in (('sensor.test_fs_status', 'run' if rest_ else 'stop'), ('binary_sensor.test_fs_mobil', fern_), ('binary_sensor.test_fs_tuer', tuer_), ('input_boolean.test_p', 'unavailable' if m_ in popup_weg else 'on'), ('input_datetime.test_p', 'unavailable' if m_ in popup_weg else popup or ''), (kn_, 'stop' if weg == 'select' else 'unknown')):
                hn_.setze(e_, v_ if da_ else 'unavailable')
            if m_ in luecke:
                continue
            dn_.umfeld = {'anmeldung': anm_}
            los_ = (anm_ is not None or popup) and m_ >= ab_ + plan
            so_ = {'quelle': 'Absicht', 'wort': 'gern' if los_ else 'aus' if anm_ else 'frei', 'ab': rahmen.iso(t_), 'bis': rahmen.iso(t_ + dt.timedelta(minutes=5)),
                   'zusatz': {'start': rahmen.iso(T0 + dt.timedelta(minutes=ab_ + plan)), 'ende': rahmen.iso(T0 + dt.timedelta(minutes=ab_ + plan + 60))} if anm_ else {}}
            dn_.lesen(zn_)
            dn_._motor = None
            if dn_.abweichung(so_, None, zn_):
                dn_.schreiben(so_, None, zn_)
            if len(hn_.log) > n_:
                n_ = len(hn_.log)
                S_.append(m_)
                rest_ = 60 if geht_an else 0
            x_ = dn_._E['teile'].get('einmal') or {}
            L_.append((m_, x_.get('phase'), bool(x_.get('ohne_lauf')), dn_._E['grund'], x_.get('fertig_bis')))
            if x_.get('phase') == 'erkannt' and anm_ is None and not popup:
                anm_, ab_ = {'seit': rahmen.iso(t_), 'fertig_bis': None, 'von': von}, m_
            elif x_.get('phase') == 'fertig' or m_ == ab:   # ab: 'Nicht starten' gedrueckt
                anm_ = None
        return S_, L_
    IMMER = lambda *weg_: (lambda m_: ('on', 'off', not any(a_ <= m_ < b_ for a_, b_ in weg_)))
    nl1 = nl_(IMMER((200, 203)), 400)[0]
    chk('NL1 Aussetzer nach dem Lauf, Fernstart bleibt an -> kein zweiter Lauf (%s)' % nl1, nl1 == [60])
    nl2, vl2 = nl_(IMMER((100, 125)), 400)
    chk('NL2 Aussetzer im Lauf bis nach dem Ende -> kein zweiter Lauf, unlesbar ist nie fertig (%s)' % nl2, nl2 == [60] and not any(x[1] == 'fertig' for x in vl2 if 100 <= x[0] < 125) and any(x[1] == 'fertig' for x in vl2))
    for weg_ in ('button', 'select'):
        nl3, vl3 = nl_(IMMER((61, 125), (300, 302)), 700, weg_)
        chk('NL3 %s: gesendet, der ganze Lauf in einem Aussetzer -> kein zweiter Befehl, keine falsche Nachricht, die Anmeldung endet mit der Frist (%s)' % (weg_, nl3),
            nl3 == [60] and not any(x[2] for x in vl3) and [x[0] for x in vl3 if x[1] == 'fertig'] == [360] and vl3[-1][1] is None)
    nl4 = nl_(lambda m_: ('on', 'on' if 200 <= m_ < 230 else 'off', True), 400)[0]
    chk('NL4 nach dem Lauf nur die Tuer auf und zu (ausgeraeumt) -> kein Start der leeren Maschine (%s)' % nl4, nl4 == [60])
    nl5 = nl_(lambda m_: ('off' if 200 <= m_ < 230 else 'on', 'off', True), 400)[0]
    chk('NL5 Fernstart nach dem Lauf neu eingeschaltet -> neue Waesche (%s)' % nl5, nl5 == [60, 290])
    nl6, vl6 = nl_(lambda m_: ('off' if 100 <= m_ < 200 else 'on', 'off', True), 350, geht_an=False)
    chk('NL6 gesendet, lief nie an, am Geraet neu gewaehlt -> Hinweis, dann eine neue Anmeldung und ein neuer Start (%s)' % nl6, nl6 == [60, 261] and [x[0] for x in vl6 if x[2]][:1] == [70] and vl6[200][1] == 'fertig')
    nl7, vl7 = nl_(lambda m_: ('on' if m_ < 9 or m_ >= 1440 else 'off', 'off', True), 1470, 'button', von='App')
    chk('NL7 selbst angemeldet, Geraet erst am naechsten Tag bereit -> kein Start aus der alten Anmeldung (%s)' % nl7, nl7 == [] and [x[0] for x in vl7 if x[1] == 'fertig'] == [360])
    nl9 = nl_(lambda m_: ('on', 'on' if 40 <= m_ < 50 else 'off', True), 200, ab=30)[0]
    chk('NL9 Nicht starten gedrueckt, danach nur die Tuer auf und zu -> bleibt dabei (%s)' % nl9, nl9 == [])
    for weg_ in ('button', 'select'):   # LUECKE_V1 (Nachpruefer 22.12.): App aus oder Home Assistant nicht erreichbar -- die Regel laeuft gar nicht
        nl11, vl11 = nl_(IMMER(), 420, weg_, luecke=range(61, 125))
        chk('NL11 %s: der ganze Lauf in einer Luecke -> kein zweiter Befehl, keine falsche Nachricht (%s)' % (weg_, nl11), nl11 == [60] and not any(x[2] for x in vl11))
        nl12 = [nl_(IMMER(x_), 800, weg_, popup='2026-12-12 20:00:00')[0] for x_ in ((100, 125), (61, 125), (200, 203))]
        chk('NL12 %s: im Popup angemeldet, Popup und Geraet zeitweise unlesbar -> ein Start (%s)' % (weg_, nl12), nl12 == [[60]] * 3)
        FX_ = {'seit': rahmen.iso(T0), 'fertig_bis': rahmen.iso(T0 + dt.timedelta(hours=4)), 'von': 'App'}
        nl13 = [nl_(w_, 2400, weg_, plan=100, anm_=dict(FX_), luecke=l_) for w_, l_ in ((IMMER((30, 500)), ()), (IMMER(), range(30, 500)))]
        chk('NL13 %s: feste Frist vergeht ungesehen -> kein Start hinterher, sichtbar verpasst (%s)' % (weg_, [x[0] for x in nl13]), all(x[0] == [] and any('nicht gestartet' in y[3] for y in x[1] if y[0] > 520) for x in nl13))
    nl16 = nl_(lambda m_: ('off' if 900 <= m_ < 910 else 'on', 'off', not 30 <= m_ < 500), 1000, plan=60, anm_=dict(FX_))[0]
    chk('NL16 danach am Geraet neu gewaehlt -> wird wieder gestartet (%s)' % nl16, nl16 == [970])
    nl17 = [nl_(lambda m_, z_=z_: ('on', 'on' if m_ < z_ else 'off', True), 60, plan=300, anm_={'seit': rahmen.iso(T0), 'fertig_bis': rahmen.iso(T0 + dt.timedelta(minutes=3)), 'von': 'App'})[0] for z_ in (0, 7, 20)]
    chk('NL17 jetzt starten: sofort, auch wenn die Tuer erst Minuten spaeter zu ist, nach 15 min nicht mehr (%s)' % nl17, nl17 == [[0], [7], []])
    nl18 = nl_(IMMER(), 400, popup='2026-12-12 20:00:00', anm_=dict(FX_, fertig_bis=None), popup_weg=range(118, 135))[0]
    chk('NL18 in der App und im Popup angemeldet, das Popup beim Ende unlesbar -> beides erledigt, ein Lauf (%s)' % nl18, nl18 == [60])
    e19 = ent(G, fw(), _zeile('gern'), {'g_einmal': {'seit': ANM['seit'], 'phase': 'laeuft', 'start': t0 - 60, 'fertig_bis': t0 + 7200},
                                        'g_fernstart': {'seit': ANM['seit'], 'druecke': [t0 - 60]}}, t=T0 + dt.timedelta(hours=1))
    chk('NL19 erster Lauf nach dem Update, vorher gestartet -> als Luecke gewertet, keine falsche Nachricht (%s)' % e19['grund'], not e19['teile']['einmal'].get('ohne_lauf') and e19['soll'] == {'start': 'off'})
    # SMARTSTART_V1: das Geraet steht verriegelt auf 'waiting_to_start', MobileStart ist aus; es startet auf den Knopf oder am Ende seiner Zeit selbst
    SM_ = dict((k_, '%s.test_sm_%s' % ('binary_sensor' if k_ == 'smartgrid' else 'sensor', k_)) for k_ in ('smartgrid', 'start', 'ende', 'restzeit', 'programm'))

    def sm_welt(st='waiting_to_start', sg='on', knopf='unknown', mobil='off', tuer='off', ab=120, ende=240, rest='99', w=5.5):
        W_ = fw(st, knopf, w)
        W_.update({'binary_sensor.test_fs_mobil': _w(mobil), 'binary_sensor.test_fs_tuer': _w(tuer), SM_['smartgrid']: _w(sg), SM_['programm']: _w('minimum_iron'), SM_['restzeit']: dict(_w(rest), attributes={'unit_of_measurement': 'min'})})
        for k_, x_ in (('start', ab), ('ende', ende)):
            W_[SM_[k_]] = _w('unknown' if x_ is None else rahmen.iso(T0 + dt.timedelta(minutes=x_)))
        return W_
    gs_ = _fs_testgeraet()
    gs_['schalten']['status'] = dict(gs_['schalten']['status'], nur_wenn=[{'entity': 'binary_sensor.test_fs_mobil', 'zustand': 'on', 'text': 'Fernstart aus'}, {'entity': 'binary_sensor.test_fs_tuer', 'zustand': 'off', 'text': FS_TUER_TEXT}])
    sm_ = lambda W_, anm=None, me_=SM_, g_=gs_, zn_=None, az_='aus': entscheide(g_, W_, _zeile(az_), zn_ if zn_ is not None else {}, T0, {'anmeldung': anm, 'meldet': me_})   # noqa: E731
    f_ = lambda e_: (e_['teile'].get('einmal') or {}).get('phase')   # noqa: E731
    r_ = [f_(sm_(x_)) for x_ in (sm_welt(), sm_welt(sg='off'), sm_welt(sg='unavailable'), sm_welt(knopf='unavailable'), sm_welt(tuer='on'), sm_welt('programmed'), sm_welt('in_use', w=300.0))] + [f_(sm_(sm_welt(), me_=dict(SM_, smartgrid=None)))]
    chk('SM1 SMARTSTART_V1 wartet es auf das Signal, ist es startbereit, auch ohne Fernstart; SmartGrid aus oder unbekannt (eigene Startvorwahl), Knopf zu, Tuer auf, nur gewaehlt, laeuft: nicht (%s)' % r_, r_ == ['erkannt'] + [None] * 7)
    gp_ = copy.deepcopy(gs_)
    gp_['schalten']['programm'] = {'entity': SM_['programm'], 'nummern': {'minimum_iron': 1}}
    r_ = [fs_smart(gp_, sm_welt(), SM_), fs_smart(dict(gs_, schalten=dict(gs_['schalten'], status=dict(gs_['schalten']['status'], laeuft=['waiting_to_start']))), sm_welt(), SM_), fs_smart(gs_, sm_welt(), None)]
    chk('SM2 SMARTSTART_V1 Geraete mit Programm bleiben auf ihrem Weg; steht der Status als laeuft eingetragen, zaehlt das (%s)' % r_, r_ == [None] * 3 and fs_programm(gp_) is not None)
    m_ = lambda x_: None if x_ is None else round((x_ - t0) / 60)   # noqa: E731
    r_ = [tuple(m_(fs_smart(gs_, sm_welt(**x_), SM_)[y_]) for y_ in ('start', 'ende')) for x_ in ({}, {'ab': None}, {'ende': None}, {'ab': None, 'ende': None}, {'ab': None, 'rest': 'unknown'})]
    e_ = sm_(sm_welt())['teile']['fernstart']
    chk('SM3 SMARTSTART_V1 bis wann es wartet, notfalls aus der Restzeit; der Kanal nennt es dem Motor, dazu die Dauer (%s %s)' % (r_, e_), r_ == [(120, 240), (141, 240), (120, 219), (None, None), (None, 240)]
        and _t(e_['smart']['ende']) == t0 + 240 * 60 and e_['dauer_min'] == 99.0 and e_['programm'] == 'minimum_iron')
    r_ = [sm_(sm_welt('programmed', knopf='unavailable'), me_=x_)['grund'] for x_ in (SM_, {})]
    chk('SM4 SMARTSTART_V1 Programm gewaehlt, aber noch nicht auf SmartStart: der Grund sagt es (%s)' % r_, 'wartet noch nicht auf SmartStart' in r_[0] and 'Start-Knopf ist gesperrt' in r_[1])

    def sm_lauf(bis=700, plan=60, hoert=True, sg='on', knopf_ab=2, selbst=300, dauer=99, luecke=(), weg=(), ab=None, nach='program_ended', wort=True, neu=None, um=None, selbst2=900, plan2=700, spitze=(), folgt=True, klebt=0, sprung=0, marke='smart'):   # Minute fuer Minute mit dem echten FernstartTeil; es wartet ab Minute 5 -> (Minuten der Befehle, Minute des Anlaufs, Verlauf)
        hn_ = HaAttrappe(t0)
        dn_, zn_, anm_, los_, L_, S_, n_, seit_ = teil_neu(hn_, gs_, 'ding_fs', uhr=hn_.uhr, schlaf=hn_.schlaf, mono=hn_.uhr), {}, None, [], [], [], 0, 5
        for m_ in range(bis):
            hn_.t, t_ = t0 + 60 * m_, T0 + dt.timedelta(minutes=m_)
            if neu is not None and m_ == neu:   # wieder beladen und neu eingestellt
                seit_ = neu + 5
            if um is not None and m_ == um:   # abgebrochen und mit spaeterem Ende neu eingestellt
                selbst = selbst2
            wartet_ = m_ >= seit_ and not (los_ and los_[-1] >= seit_) and not (um is not None and um - 2 <= m_ < um)
            if wartet_ and m_ >= seit_ + selbst:
                los_.append(m_)
                wartet_ = False
            laeuft_ = bool(los_) and los_[-1] <= m_ < los_[-1] + dauer
            st_ = 'waiting_to_start' if wartet_ else 'in_use' if laeuft_ else nach if los_ and m_ >= seit_ and m_ < los_[-1] + dauer + 30 else 'programmed' if seit_ - 3 <= m_ < seit_ or (um is not None and um - 2 <= m_ < um) else 'off'
            if laeuft_ and m_ < los_[-1] + klebt:   # die Meldung haengt
                st_ = 'waiting_to_start'
            sp_ = sprung * (m_ // 8)
            for e_, z_ in sm_welt(st_, sg, 'unknown' if wartet_ and m_ >= seit_ + knopf_ab else 'unavailable', ab=seit_ + selbst + sp_, ende=seit_ + selbst + sp_ + dauer, w=900.0 if laeuft_ or m_ in spitze else 5.5).items():
                hn_.setze(e_, 'unavailable' if m_ in weg else z_['state'], **(z_.get('attributes') or {}))
            if m_ in luecke:
                continue
            dn_.umfeld = {'anmeldung': anmeldung_eintrag({'fassung': ANMELDUNG_FASSUNG, 'stellwege': {'ding_fs': anm_}}, 'ding_fs')[0], 'meldet': SM_}   # wie im Betrieb, nur was anmeldung_eintrag durchlaesst
            pl_ = anm_ is not None and wort
            pn_ = plan2 if um is not None and m_ >= um + 3 else plan   # der neue Plan ist drei Minuten spaeter da
            so_ = {'quelle': 'Absicht', 'wort': ('gern' if m_ >= pn_ else 'aus') if pl_ else 'frei', 'ab': rahmen.iso(t_), 'bis': rahmen.iso(t_ + dt.timedelta(minutes=5)),
                   'zusatz': {'start': rahmen.iso(T0 + dt.timedelta(minutes=pn_)), 'ende': rahmen.iso(T0 + dt.timedelta(minutes=pn_ + dauer)), 'frist_ab': anm_.get('frist_ab') if pn_ != plan else None} if pl_ else {}}
            dn_.lesen(zn_)
            dn_._motor = None
            if dn_.abweichung(so_, None, zn_):
                dn_.schreiben(so_, None, zn_)
            b2_ = _t(((dn_._E['teile'].get('fernstart') or {}).get('smart') or {}).get('ende'))
            if anm_ and b2_ and abs(b2_ - 600 - _t(anm_[marke])) >= 300 and folgt:   # der Motor zieht nach dem Treiber nach
                anm_ = dict(anm_, frist=_iso_lokal(b2_ - 600), frist_ab=rahmen.iso(t_), **{marke: _iso_lokal(b2_ - 600)})
            if len(hn_.log) > n_:
                n_ = len(hn_.log)
                S_.append(m_)
                if hoert and wartet_:
                    los_.append(m_ + 1)
            x_ = dn_._E['teile'].get('einmal') or {}
            L_.append((m_, x_.get('phase'), bool(x_.get('ohne_lauf')), dn_._E['grund'], x_.get('selbst')))
            if x_.get('phase') == 'erkannt' and anm_ is None:
                b_ = _t(dn_._E['teile']['fernstart']['smart']['ende']) - 600   # wie motor.py _smart_frist
                anm_ = {'seit': rahmen.iso(t_), 'fertig_bis': None, 'von': 'erkannt', 'frist': _iso_lokal(b_), 'frist_wahl': True, 'dauer_min': float(dauer), 'dauer_von': 'geraet', marke: _iso_lokal(b_)}
            elif x_.get('phase') == 'fertig' or m_ == ab:
                anm_ = None
        return S_, los_, L_
    gs_['ziel'] = dict(gs_['ziel'], fertig_regeln=[{'ab': '06:00', 'bis': '15:00'}, {'ab': '15:00', 'bis': '06:00'}])
    s1_ = sm_lauf()
    chk('SM5 SMARTSTART_V1 zur geplanten Zeit genau ein Befehl, danach fertig und Ruhe (%s %s)' % s1_[:2], s1_[:2] == ([60], [61]) and any(x[1] == 'fertig' for x in s1_[2]) and s1_[2][-1][1] is None and not any(x[2] for x in s1_[2])
        and [x[4] is not None for x in s1_[2] if x[1] == 'wartet'] == [True] * sum(x[1] == 'wartet' for x in s1_[2]))
    r_ = [sm_lauf(sg='off')[:2], sm_lauf(ab=20)[:2], sm_lauf(luecke=range(30, 600))[:2], sm_lauf(plan=600)[:2], sm_lauf(wort=False)[:2]]
    chk('SM6 SMARTSTART_V1 eigene Startvorwahl, Nicht starten gedrueckt oder App aus: kein Befehl, es startet selbst (305); sonst spaetestens zehn Minuten davor (%s)' % r_, r_ == [([], [305])] * 3 + [([295], [296])] * 2)
    s7_ = [sm_lauf(hoert=False), sm_lauf(hoert=False, nach='off')]
    chk('SM7 SMARTSTART_V1 es hoert nicht auf das Signal: hoechstens zwei Befehle, ein Hinweis, dann startet es selbst; nie eine neue Anmeldung (%s)' % [x[:2] for x in s7_], all(x[0][0] == 60 and len(x[0]) == 2 and x[0][1] <= 70 and x[1] == [305] and any(y[2] for y in x[2])
        and sum(1 for y in x[2] if y[1] == 'erkannt') == 1 for x in s7_))
    s8_ = [sm_lauf(weg=range(55, 75))[:2], sm_lauf(weg=range(61, 64))[:2], sm_lauf(knopf_ab=400)[:2]]
    chk('SM8 SMARTSTART_V1 unlesbar zur Startzeit: danach ein Befehl; beim Anlaufen: kein zweiter; der Knopf wird nie frei: keiner (%s)' % s8_, s8_ == [([75], [76]), ([60], [61]), ([], [305])])
    r_ = [sm_lauf(bis=900, um=x_, plan=y_, wort=z_)[0] for x_, y_, z_ in [(60 + i_, 60, True) for i_ in range(-1, 3)] + [(295 + i_, 999, False) for i_ in range(-1, 4)]]
    chk('SM10 SMARTSTART_V1 am Geraet neu eingestellt, genau wenn der alte Plan oder die alte Frist faellig ist: der alte zaehlt nicht mehr (%s)' % r_, r_ == [[700]] * 4 + [[895]] * 4 + [[295]])   # zuletzt: der Befehl ging vor dem Abbrechen hinaus
    r_ = sm_lauf(bis=600, um=60, plan=60, selbst2=290, plan2=60, folgt=False)[0]
    chk('SM11 SMARTSTART_V1 zieht der Motor nicht nach, wartet er hoechstens zehn Minuten (%s)' % r_, r_ == [70])
    r_ = [sm_lauf(bis=600, um=60, plan=60, selbst2=300, plan2=60)[0], sm_lauf(bis=900, um=60, marke='smart_war')[0], sm_lauf(bis=900, um=60, marke='smart_war', plan2=60, folgt=False)[0], sm_lauf(bis=600, sprung=6, selbst=400, plan=100, folgt=False)[0], sm_lauf(klebt=40)[0]]
    chk('SM15 SMARTSTART_V1 mit demselben Ende neu eingestellt: eine Minute Bedenkzeit; vorher auf dem Handy gewaehlt: auch dann zaehlt das neue Ende; ein wanderndes Ende haelt den Start nicht auf (%s)' % r_, r_ == [[61], [700], [70], [100], [60]])
    r_ = [x[0] for x in sm_lauf(klebt=40)[2] if x[1] == 'fertig'][:1]
    chk('SM16 SMARTSTART_V1 haengt der Status nach dem Start auf waiting_to_start, endet der Lauf erst mit der Leistung (%s)' % r_, r_ and r_[0] >= 160)
    r_ = [sm_lauf(spitze=x_)[:2] for x_ in ((8,), (30, 31), (5, 6, 7))]
    chk('SM12 SMARTSTART_V1 eine Leistungsspitze beim Warten ist kein Lauf (%s)' % r_, r_ == [([60], [61])] * 3)
    r_ = [fs_ruhe(gs_, sm_welt(), x_) for x_ in (True, False)]
    chk('SM13 SMARTSTART_V1 ohne SmartGrid-Sensor gilt die Startvorwahl wie zuvor als Ruhe (%s)' % r_, r_ == [False, True])
    zs_ = sm_(sm_welt(), anm={'seit': rahmen.iso(T0), 'fertig_bis': None, 'von': 'erkannt', 'frist': _iso_lokal(t0 + 230 * 60)})['zustand']
    e_ = sm_(sm_welt(ab=None, ende=None), anm={'seit': rahmen.iso(T0), 'fertig_bis': None, 'von': 'erkannt', 'frist': _iso_lokal(t0 + 230 * 60)}, zn_=zs_)
    chk('SM14 SMARTSTART_V1 fehlt die Startzeit kurz, gilt die vorige (%s)' % e_['teile']['einmal'], m_(_t(e_['teile']['einmal'].get('selbst'))) == 120)
    s9_ = sm_lauf(bis=900, neu=400, plan=60)
    chk('SM9 SMARTSTART_V1 die naechste Waesche mit SmartStart ist wieder eine (%s %s)' % s9_[:2], len(s9_[0]) == 2 and s9_[0][0] == 60 and 407 <= s9_[0][1] <= 410 and s9_[1] == [61, s9_[0][1] + 1])
    FE_ = lambda h_: dt.datetime(2026, 12, 12, h_, 0).astimezone(T0.tzinfo)
    fr_ = int((FE_(18) - T0).total_seconds() // 60)   # Minute der Uhrzeit-Frist 18:00
    nl20 = nl_(lambda m_: ('on', 'on' if m_ < fr_ + 5 else 'off', True), 2000, plan=1700, luecke=range(1, fr_ - 13), anm_={'seit': rahmen.iso(T0 + dt.timedelta(minutes=fr_ - 13)), 'fertig_bis': None, 'von': 'App'})
    chk('NL20 kurz vor der Uhrzeit-Frist angemeldet, Tuer offen ueber die Frist -> kein Start am naechsten Tag (%s)' % nl20[0], nl20[0] == [])
    nl21 = nl_(lambda m_: ('on', 'on' if 500 <= m_ < 505 else 'off', True), 2000, plan=60, luecke=range(30, 500), anm_=dict(FX_))
    chk('NL21 feste Frist vergeht ungesehen, Tuer noch offen -> Tuer zu ist keine neue Wahl (%s)' % nl21[0], nl21[0] == [] and any('App konnte' in y[3] for y in nl21[1] if y[0] > 510))
    nl22 = nl_(IMMER(), 470, popup='2026-12-12 20:00:00', plan=400, popup_weg=range(5, 75), spaet=(6, {'seit': rahmen.iso(T0 + dt.timedelta(minutes=6)), 'fertig_bis': rahmen.iso(T0 + dt.timedelta(minutes=9)), 'von': 'App'}))[0]
    chk('NL22 im Popup angemeldet, dann jetzt starten, das Popup solange unlesbar -> ein Lauf (%s)' % nl22, nl22 == [6])
    nl14 = nl_(lambda m_: ('on', 'on' if 700 <= m_ < 720 else 'off', True), 1005, plan=1000, anm_={'seit': rahmen.iso(T0), 'fertig_bis': rahmen.iso(T0 + dt.timedelta(hours=20)), 'von': 'App'})[0]
    chk('NL14 selbst angemeldet mit eigener Zeit, nach Stunden Waesche nachgelegt -> die Anmeldung bleibt (%s)' % nl14, nl14 == [1000])
    GE_ = dict(G, schalten=dict(G['schalten'], status=dict(G['schalten']['status'], nur_wenn=[{'entity': 'sensor.test_fs_fern', 'zustand': 'enabled', 'text': 'Fernstart aus'}])))
    re_ = [fs_ruhe(GE_, dict(fw('program_ended'), **{'sensor.test_fs_fern': _w(x_)})) for x_ in ('enabled', 'temporary_locked', 'disabled', 'unavailable')]
    chk('NL15 Electrolux: nur kurz gesperrt ist keine Ruhe (%s)' % re_, re_ == [False, False, True, False])
    zf_ = entscheide(GS_, {'switch.test_hg': _w('on'), 'sensor.test_hg_w': _w(2000.0)}, _zeile('gern'), {'g_frei_einmal': True, 'g_einmal': {'seit': ANM['seit'], 'phase': 'laeuft', 'start': t0 - 60}}, T0, {'anmeldung': ANM})['zustand']
    chk('OL8 sie lief wieder -> der naechste Start wird wieder erkannt', not zf_.get('g_frei_einmal'))
    ro_ = [fs_ruhe(G, fw(x_)) for x_ in ('programmed', 'in_use', 'off', 'on', 'unavailable', 'unknown')]
    chk('NL10 Ruhe ohne Angabe zum Fernstart: aus oder nicht bereit, nie unlesbar (%s)' % ro_, ro_ == [False, False, True, True, False, False])
    anf_ = {'seit': rahmen.iso(T0), 'fertig_bis': rahmen.iso(T0 + dt.timedelta(hours=4)), 'von': 'Handy'}
    za_ = {}
    for m_, st_7 in ((0, 'off'), (239, 'off'), (241, 'off'), (900, 'programmed')):
        ea_ = ent(G, fw(st_7), _zeile('aus'), za_, anm=anf_, t=T0 + dt.timedelta(minutes=m_))
        za_ = ea_['zustand']
    chk('NL8 feste Frist vorbei, danach startbereit -> kein Start (%s)' % ea_['grund'], ea_['soll'] == {'start': 'off'} and ea_['teile']['einmal']['phase'] == 'fertig')
    # OHNE_LAUF_V1: Waschmaschine am Stecker mit erkanntem Start, Minute fuer Minute; merkt: laeuft sie nach dem Strom-aus weiter?
    GS = _hg_testgeraet()
    GS['ziel'] = dict(GS['ziel'], start_erkennen=True)

    def ms_(merkt, tasten, bis, plan=60, licht=(), aus_=(), luecke=()):   # licht: Minuten mit 8 W (Anzeige), aus_: Minuten ohne Home Assistant
        kon, anm_, zn_, rest, an_, L_ = 'on', None, {}, 0, False, []
        for m_ in range(-45, bis):
            t_ = T0 + dt.timedelta(minutes=m_)
            if m_ in tasten:
                an_, rest = True, 40
            if kon == 'off' and not merkt:
                an_ = False
            zieht = kon == 'on' and an_
            rest -= 1 if zieht else 0
            an_ = an_ and rest > 0
            if m_ in luecke:   # die App selbst steht
                continue
            az_ = _zeile('gern' if anm_ and m_ >= plan else 'aus' if anm_ else 'frei', {'start': rahmen.iso(T0 + dt.timedelta(minutes=plan)), 'ende': rahmen.iso(T0 + dt.timedelta(minutes=plan + 40))})
            da_ = m_ not in aus_
            e_ = entscheide(GS, {'switch.test_hg': _w(kon if da_ else 'unavailable', t=t_), 'sensor.test_hg_w': _w(((2000.0 if rest % 7 else 4.0) if zieht else 8.0 if m_ in licht else 0.4) if da_ else 'unavailable', t=t_)}, az_, zn_, t_, {'anmeldung': anm_})
            zn_, kon, x_ = e_['zustand'], e_['soll']['stecker'] if da_ else kon, e_['teile'].get('einmal') or {}
            L_.append((m_, kon, x_.get('phase'), bool(x_.get('ohne_lauf')), e_['grund'], x_.get('geplant'), e_['fehler']))
            anm_ = {'seit': rahmen.iso(t_), 'fertig_bis': None, 'von': 'erkannt'} if x_.get('phase') == 'erkannt' else None if x_.get('phase') == 'fertig' else anm_
        return L_
    s1 = ms_(True, [0], 130)
    chk('OL1 merkt sich den Start -> angehalten 0..59, laeuft ab 60, fertig, nie ein Hinweis', [x[0] for x in s1 if x[1] == 'off'] == list(range(0, 60)) and any(x[2] == 'fertig' for x in s1)
        and not any(x[3] or 'ohne Lauf' in x[4] for x in s1) and s1[50][5] is not None)
    s2 = ms_(False, [0, 400], 460)
    fe_ = [x[0] for x in s2 if x[2] == 'fertig']
    chk('OL2 merkt ihn sich nicht -> Hinweis ab 10 min, Ende nach 20 min, sichtbar, kein Fehler der Regel (%s)' % fe_, [x[0] for x in s2 if x[3]] == list(range(71, 81)) and fe_ == [81]
        and 'Start um 13:00 blieb ohne Lauf' in s2[-80][4] and not any(x[6] for x in s2))
    chk('OL3 danach startet der Mensch selbst -> nie wieder angehalten, der Hinweis ist weg', all(x[1] == 'on' for x in s2 if x[0] >= 60) and 'ohne Lauf' not in s2[-1][4] and s2[-1][2] is None)
    s4 = ms_(False, [0, 200], 250, licht=(100, 101, 102))
    chk('OL4 zwischendurch nur die Anzeige an (8 W) -> der naechste Start am Geraet laeuft trotzdem durch', all(x[1] == 'on' for x in s4 if x[0] >= 60))
    s5 = ms_(False, [0, 60 + 14 * 60], 60 + 15 * 60)
    chk('OL5 ebenso mehr als 12 h spaeter', all(x[1] == 'on' for x in s5 if x[0] >= 60))
    s6 = ms_(True, [0], 200, aus_=range(58, 85))
    chk('OL6 Home Assistant weg zur Startzeit -> keine falsche Nachricht, sie laeuft danach', not any(x[3] for x in s6) and s6[45 + 86][1] == 'on' and any(x[2] == 'fertig' for x in s6))
    s7 = ms_(False, [0], 200, aus_=range(58, 85))
    chk('OL7 ebenso, sie merkt sich den Start nicht -> was in der Luecke war, weiss keiner: still zu Ende', not any(x[3] or 'ohne Lauf' in x[4] for x in s7) and s7[-1][2] is None)
    s9 = ms_(False, [0, 210], 260, aus_=(65,))
    chk('OL9 nur eine Minute unlesbar -> der Hinweis kommt trotzdem, der Handstart danach laeuft durch', any(x[3] for x in s9) and all(x[1] == 'on' for x in s9 if x[0] >= 60))
    s10 = ms_(True, [0], 140, luecke=range(61, 90), aus_=range(90, 102))
    chk('OL10 App steht, danach Messung unlesbar, der Lauf lag darin -> keine falsche Nachricht', not any(x[3] for x in s10))
    # KNOPF_WARTET_V1: ein Waschtrockner, den nur sein Knopf startet, schaltet sich waehrend des Wartens aus
    def kw_(folge, von='erkannt'):   # [(Minute, Status)] -> [(Minute, phase, unbereit?, soll, fertig_bis hh:mm, grund, fehler)]; die Anmeldung spielt der Motor
        zn_, anm_, L_, i_ = {}, None, [], 0
        for i_, (m_, st_) in enumerate(folge):
            t_ = T0 + dt.timedelta(minutes=m_)
            e_ = ent(G, fw(st_, 'unavailable' if st_ == 'off' else '2026-12-12T10:00:00+00:00', w=900.0 if st_ == 'in_use' else 0.0), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(minutes=m_ + 60))}), zn_, anm=anm_, t=t_)
            zn_, x_ = e_['zustand'], e_['teile'].get('einmal') or {}
            L_.append((m_, x_.get('phase'), bool(x_.get('unbereit')), e_['soll']['start'], (x_.get('fertig_bis') or '')[11:16], e_['grund'], e_['fehler'], x_.get('geplant')))
            if x_.get('phase') == 'erkannt':
                anm_ = {'seit': rahmen.iso(t_), 'fertig_bis': None, 'von': von}
            elif x_.get('phase') == 'fertig':
                anm_ = None
        return L_
    kw1 = kw_([(0, 'programmed'), (1, 'programmed'), (9, 'off'), (20, 'off'), (24, 'off'), (30, 'programmed'), (31, 'off'), (40, 'off'), (46, 'off')])
    chk('FS14e KNOPF_WARTET_V1 Knopf-Geraet: Startzeit fuer die Nachricht da; erst nach 15 min nicht startbereit gemeldet, neu gewaehlt zaehlt von vorn (%s)' % [x[:3] for x in kw1],
        kw1[1][7] is not None and [x[2] for x in kw1] == [False, False, False, False, True, False, False, False, True] and all(x[1] == 'wartet' and x[3] == 'off' for x in kw1[1:]))
    kw2 = kw_([(0, 'programmed'), (1, 'programmed'), (9, 'off'), (300, 'off'), (359, 'off'), (361, 'off'), (362, 'off'), (1200, 'programmed'), (1201, 'programmed')])
    chk('FS14f Frist 18:00 vorbei, nie startbereit -> Anmeldung zu Ende und sichtbar verpasst; die naechste Waesche faengt neu an (%s)' % [x[:5] for x in kw2],
        kw2[5][1] == 'fertig' and kw2[6][1] is None and kw2[6][6] and 'nicht gestartet' in kw2[6][5] and [x[1] for x in kw2[7:]] == ['erkannt', 'wartet'] and not kw2[8][6] and all(x[3] == 'off' for x in kw2))
    kw3 = kw_([(-600, 'programmed'), (-599, 'programmed'), (-590, 'off'), (-200, 'programmed'), (-199, 'programmed'), (-198, 'programmed')])
    chk('FS14g Stunden spaeter neu gewaehlt -> neue Anmeldung mit neuer Frist, kein Start aus der alten (%s)' % [x[:5] for x in kw3], [x[1] for x in kw3] == ['erkannt', 'wartet', 'wartet', 'fertig', 'erkannt', 'wartet'])
    kw4 = kw_([(0, 'programmed'), (1, 'programmed'), (9, 'unavailable'), (60, 'unavailable'), (61, 'programmed')])
    chk('FS14h Status nur unlesbar -> keine Meldung (%s)' % [x[:3] for x in kw4], not any(x[2] for x in kw4))
    for sch_, dienst_ in (({'aktion': {'dienst': 'home_connect.start_selected_program', 'geraet': 'b' * 32}, 'kontakte': [{'id': 'start', 'entity': 'sensor.test_fs_status'}]},
                           ('home_connect', 'start_selected_program', {'device_id': 'b' * 32})),
                          ({'kontakte': [{'id': 'start', 'entity': 'select.test_fs_betrieb', 'option': 'run'}]}, ('select', 'select_option', {'entity_id': 'select.test_fs_betrieb', 'option': 'run'})),
                          ({'kontakte': [{'id': 'start', 'entity': 'select.test_fs_betrieb'}]}, None), ({'aktion': {'dienst': 'homeassistant.restart', 'geraet': 'b' * 32}}, None)):
        hw_ = HaAttrappe(t0)
        for e_, x_ in (('sensor.test_fs_status', 'programmed'), ('sensor.test_fs_w', '0.0'), ('select.test_fs_betrieb', 'stop'), ('button.test_fs_start', 'unknown')):
            hw_.setze(e_, x_)
        dw_ = teil_neu(hw_, dict(G, schalten=dict(G['schalten'], **sch_)), 'ding_fs', uhr=hw_.uhr, schlaf=hw_.schlaf, mono=hw_.uhr)
        dw_.umfeld, zw_ = {'anmeldung': ANM}, {}
        for _i in range(3):
            dw_.lesen(zw_)
            if dw_.abweichung({'quelle': 'Absicht', 'wort': 'gern', 'ab': rahmen.iso(T0), 'bis': rahmen.iso(T0 + dt.timedelta(minutes=60)), 'zusatz': {}}, None, zw_):
                dw_.schreiben({'quelle': 'Absicht', 'wort': 'gern', 'ab': rahmen.iso(T0), 'bis': rahmen.iso(T0 + dt.timedelta(minutes=60)), 'zusatz': {}}, None, zw_)
            hw_.t += FS_ANLAUF_S + 60
        L_w = [(x[1], x[2], json.loads(x[3])) for x in hw_.log]
        chk('FS14c START_WEGE_V1 %s -> genau ein Befehl, nie ein zweiter (%s)' % (dienst_, L_w), L_w == ([dienst_] if dienst_ else []))
    chk('FS14 teil_neu -> FernstartTeil', isinstance(dev, FernstartTeil))
    zu = {}
    dev.lesen(zu)
    so = {'quelle': 'Absicht', 'wort': 'gern', 'ab': rahmen.iso(T0), 'bis': rahmen.iso(T0 + dt.timedelta(minutes=15)), 'zusatz': {}}
    d1 = dev.abweichung(so, None, zu)
    r1 = dev.schreiben(so, None, zu) if d1 else {}
    chk('FS15 Teil: gern + bereit -> EIN button.press (%s)' % h.log, d1 and r1.get('ok') and [x[1:3] for x in h.log] == [('button', 'press')])
    h.t += 60
    dev.lesen(zu)
    d2 = dev.abweichung(so, None, zu)
    chk('FS16 1 min spaeter, nicht angelaufen -> kein zweiter Druck (%s)' % dev._E['grund'], not d2 and len(h.log) == 1 and 'wartet auf den Anlauf' in dev._E['grund'])
    h.t += FS_WIEDER_S
    dev.lesen(zu)
    zs_ = copy.deepcopy(zu)
    zs_['g_fernstart']['druecke'][-1] -= FS_ANLAUF_S
    dev._knopf = lambda: 'script.test_fs'   # noqa: E731
    ds_ = dev.abweichung(so, None, zs_)
    del dev._knopf
    chk('FS17b ein Skript wird nie ein zweites Mal gerufen, FEHLER (%s)' % dev._E['grund'], not ds_ and dev._E['fehler'])
    dev.lesen(zu)
    d3 = dev.abweichung(so, None, zu)
    if d3:
        dev.schreiben(so, None, zu)
    chk('FS17 nach %d s -> zweiter Druck' % FS_WIEDER_S, d3 and len(h.log) == 2)
    h.t += FS_WIEDER_S + 1
    dev.lesen(zu)
    d4 = dev.abweichung(so, None, zu)
    chk('FS18 nach %d Druecken -> kein weiterer, FEHLER mit Hinweis (%s)' % (FS_DRUECKE, dev._E['grund']), not d4 and len(h.log) == 2 and dev._E['fehler']
        and 'bitte am Geraet starten' in dev._E['grund'])
    h.setze('sensor.test_fs_status', 'in_use')
    h.setze('sensor.test_fs_w', '1500')
    h.t += 60
    dev.lesen(zu)
    d5 = dev.abweichung(dict(so, wort='aus'), None, zu)
    chk('FS19 laeuft -> nie ein Dienst (kein stop), Nachsorge/Beenden leer', not d5 and len(h.log) == 2 and dev._unsere_nicht_normal(zu) == []
        and dev.beenden(zu).get('gesendet') == [] and dev.stellt_hier(zu) == {} and dev.ablauf(zu) is None)
    # ZP_FS_V1: frische Anmeldung, Geraet laeuft schon (Status in_use), null Druecke -> kein Dienst; neue Anmeldung -> wieder genau FS_DRUECKE
    h2 = HaAttrappe(t0)
    h2.setze('button.test_fs_start', '2026-12-12T10:00:00+00:00')
    h2.setze('sensor.test_fs_status', 'in_use')
    h2.setze('sensor.test_fs_w', '1500')
    dv2 = teil_neu(h2, G, 'ding_fs', uhr=h2.uhr, schlaf=h2.schlaf, mono=h2.uhr)
    dv2.umfeld = {'anmeldung': ANM}
    z2 = {}
    dv2.lesen(z2)
    dv2._E = dict(dv2._E or {}, soll={'start': 'on'})
    d_ = dv2.abweichung(so, None, z2)
    chk('FS20 laeuft schon (in_use), null Druecke, soll on -> kein Druck', not d_ and h2.log == [])
    h3 = HaAttrappe(t0)
    h3.setze('button.test_fs_start', '2026-12-12T10:00:00+00:00')
    h3.setze('sensor.test_fs_status', 'programmed')
    h3.setze('sensor.test_fs_w', '0.0')
    dv3 = teil_neu(h3, G, 'ding_fs', uhr=h3.uhr, schlaf=h3.schlaf, mono=h3.uhr)
    dv3.umfeld = {'anmeldung': ANM}
    z3 = {}
    for _i in range(FS_DRUECKE + 1):
        dv3.lesen(z3)
        if dv3.abweichung(so, None, z3):
            dv3.schreiben(so, None, z3)
        h3.t += FS_WIEDER_S + 1
    n1 = len(h3.log)
    dv3.umfeld = {'anmeldung': dict(ANM, seit=rahmen.iso(T0 + dt.timedelta(minutes=30)))}
    for _i in range(FS_DRUECKE + 1):
        dv3.lesen(z3)
        if dv3.abweichung(so, None, z3):
            dv3.schreiben(so, None, z3)
        h3.t += FS_WIEDER_S + 1
    chk('FS21 je Anmeldung genau %d Druecke, neue Anmeldung wieder %d (%d, %d)' % (FS_DRUECKE, FS_DRUECKE, n1, len(h3.log)), n1 == FS_DRUECKE and len(h3.log) == 2 * FS_DRUECKE)
    # --- START_ERKENNEN_V1 (Stecker)
    Gs = _hg_testgeraet()
    Gs['ziel'] = dict(Gs['ziel'], start_erkennen=True, anlauf_w=10)

    def hw(an='on', w=0.0):
        return {'switch.test_hg': _w(an), 'sensor.test_hg_w': _w(w)}
    e = ent(Gs, hw('on', 0.5), _zeile('frei'), {}, anm=None)
    chk('SE1 ruht (<= anlauf_w) -> an, Ruhe gemerkt (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and e['zustand']['g_erkennen'].get('ruhe_ab'))
    zr = e['zustand']
    e = ent(Gs, hw('on', 40.0), _zeile('frei'), zr, anm=None, t=T0 + dt.timedelta(minutes=1))
    chk('SE1b ZP_RUHE_V1 Anlauf nach nur 1 min Ruhe -> nie abschalten (Pause mitten im Programm)', e['soll'] == {'stecker': 'on'})
    for m_ in range(4, int(ERKENNEN_RUHE_MIN) + 5, 4):
        zr = ent(Gs, hw('on', 0.5), _zeile('frei'), zr, anm=None, t=T0 + dt.timedelta(minutes=m_))['zustand']
    e = ent(Gs, hw('on', 400.0), _zeile('frei'), zr, anm=None, t=T0 + dt.timedelta(hours=3))
    chk('SE1c ZP_RUHE_V1 Ruhe gesehen, dann App 3 h weg, jetzt 400 W -> nie abschalten', e['soll'] == {'stecker': 'on'})
    zg = ent(Gs, hw('on', 0.5), _zeile('frei'), {}, anm=None)['zustand']
    for m_ in (40, 41, 42):   # App 40 min weg, danach wieder Ruhe -- die Ruhe beginnt neu
        zg = ent(Gs, hw('on', 0.5), _zeile('frei'), zg, anm=None, t=T0 + dt.timedelta(minutes=m_))['zustand']
    e = ent(Gs, hw('on', 400.0), _zeile('frei'), zg, anm=None, t=T0 + dt.timedelta(minutes=43))
    chk('SE1e ZP_RUHE_V1 Luecke in der Ruhe -> sie beginnt neu, 3 min reichen nicht -> nie abschalten', e['soll'] == {'stecker': 'on'})
    zf = {'g_erkennen': {'phase': 'frei', 'seit': t0}}
    zf = ent(Gs, hw('on', 0.5), _zeile('frei'), zf, anm=None, t=T0 + dt.timedelta(minutes=1))['zustand']
    zf = ent(Gs, hw('on', 0.5), _zeile('frei'), zf, anm=None, t=T0 + dt.timedelta(hours=2))['zustand']
    e = ent(Gs, hw('on', 400.0), _zeile('frei'), zf, anm=None, t=T0 + dt.timedelta(hours=2, minutes=1))
    chk('SE1f ZP_RUHE_V1 frei: 1 min Ruhe, App 2 h weg, kurz Ruhe, dann 400 W -> nie abschalten', e['soll'] == {'stecker': 'on'})
    zo = ent(Gs, hw('on', 0.5), _zeile('frei'), {}, anm=None)['zustand']
    for m_ in range(4, int(ERKENNEN_RUHE_MIN) + 5, 4):
        zo = ent(Gs, hw('off' if m_ == 16 else 'on', 0.5), _zeile('frei'), zo, anm=None, t=T0 + dt.timedelta(minutes=m_))['zustand']
    e = ent(Gs, hw('on', 400.0), _zeile('frei'), zo, anm=None, t=T0 + dt.timedelta(minutes=33))
    chk('SE1g ZP_RUHE_V1 Stecker zwischendurch aus -> die Ruhe beginnt neu -> nie abschalten', e['soll'] == {'stecker': 'on'})
    zl = dict(zr, g_erkennen=dict(zr['g_erkennen'], ruhe_ab=None))
    e = ent(Gs, hw('on', 400.0), _zeile('frei'), zl, anm=None, t=T0 + dt.timedelta(minutes=33))
    chk('SE1d ZP_RUHE_V1 ohne Ruhebeginn -> nie abschalten', e['soll'] == {'stecker': 'on'})
    e = ent(Gs, hw('on', 40.0), _zeile('frei'), zr, anm=None, t=T0 + dt.timedelta(minutes=33))
    chk('SE2 Anlauf nach Ruhe (40 W > 10 W) -> Stecker aus, phase erkannt (%s)' % e['grund'], e['soll'] == {'stecker': 'off'}
        and (e['teile'].get('einmal') or {}).get('phase') == 'erkannt')
    ze = e['zustand']
    zm_, al_ = copy.deepcopy(ze), dict(ANM, seit=rahmen.iso(T0 + dt.timedelta(minutes=35)), laenge='kurz', dauer_min=60.0, dauer_von='laenge')   # LAENGE_V1: warten, laufen, fertig
    for m_ in range(36, 220, 4):
        los_ = m_ >= 60
        e = ent(Gs, hw('on' if los_ else 'off', 500.0 if 64 <= m_ < 140 else 0.5), _zeile('gern', {}) if los_ else _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(minutes=60))}), zm_, anm=al_, t=T0 + dt.timedelta(minutes=m_))
        zm_ = e['zustand']
    r_ = []
    for wa_, zz_ in (((), _zeile('frei')), (('frist_wahl',), _zeile('frei')), (('frist_wahl',), None), (('laenge',), None), (('frist_wahl',), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(minutes=50)), 'frist_ab': None}))):   # (Wahl?, was der Plan sagt)
        zm_ = copy.deepcopy(ze)
        aw_ = dict(ANM, seit=rahmen.iso(T0 + dt.timedelta(minutes=35)), fertig_bis=rahmen.iso(T0 + dt.timedelta(hours=14)), frist_ab=rahmen.iso(T0 + dt.timedelta(minutes=36)), dauer_min=60.0, **{x_: 'kurz' if x_ == 'laenge' else True for x_ in wa_})
        aus_ = []
        for m_ in (36, 40, 70, 778, 782):
            e2 = ent(Gs, hw('off', 0.0), zz_, zm_, anm=anmeldung_eintrag({'fassung': ANMELDUNG_FASSUNG, 'stellwege': {'x': aw_}}, 'x')[0], t=T0 + dt.timedelta(minutes=m_))
            zm_ = e2['zustand']
            aus_.append(e2['soll']['stecker'])
        r_.append(aus_)
    chk('FW4 FRIST_WAHL_V1 die Steckdose: nannte der Mensch die Frist, wartet sie ohne Plan bis zum spaetesten Start (%s)' % r_, r_ == [['off', 'off', 'on', 'on', 'on']] + [['off'] * 4 + ['on']] * 4)
    chk('LL2 LAENGE_V1 ein ganzer Lauf am Stecker steht mit seinem Namen im Kanal (%s, %s)' % (e['teile'].get('laengen'), zm_.get('g_laeufe')), 60 <= ((e['teile'].get('laengen') or {}).get('kurz') or [0])[0] <= 80 and 0.5 < e['teile']['laengen']['kurz'][1] < 0.75)
    e = ent(Gs, hw('off', 0.0), _zeile('frei'), ze, anm=None, t=T0 + dt.timedelta(minutes=33 + 3))
    chk('SE3 erkannt, noch keine Anmeldung -> bleibt aus', e['soll'] == {'stecker': 'off'})
    e = ent(Gs, hw('off', 0.0), _zeile('frei'), ze, anm=None, t=T0 + dt.timedelta(minutes=33 + EINMAL_PLAN_WARTE_MIN + 2))
    chk('SE4 keine Anmeldung binnen %d min -> frei, Stecker an (%s)' % (EINMAL_PLAN_WARTE_MIN, e['grund']), e['soll'] == {'stecker': 'on'}
        and e['zustand']['g_erkennen'].get('phase') == 'frei')
    e = ent(Gs, hw('on', 400.0), _zeile('frei'), e['zustand'], anm=None, t=T0 + dt.timedelta(minutes=33 + EINMAL_PLAN_WARTE_MIN + 3))
    chk('SE5 frei und laeuft -> nie abschalten (kein neues Erkennen)', e['soll'] == {'stecker': 'on'} and e['zustand']['g_erkennen'].get('phase') == 'frei')
    e = ent(Gs, hw('on', 400.0), _zeile('frei'), {}, anm=None)
    chk('SE6 laeuft ohne gesehene Ruhe (App-Neustart) -> nie abschalten (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and e['zustand']['g_erkennen'].get('phase') == 'frei')
    e = ent(Gs, hw('off', 0.0), _zeile('aus', {'start': st_}), ze, t=T0 + dt.timedelta(minutes=33 + 3), anm=dict(ANM, seit=rahmen.iso(T0 + dt.timedelta(minutes=33 + 2))))
    chk('SE7 Anmeldung (vom Motor) -> wartet, Stecker aus, Erkennen ruht', e['soll'] == {'stecker': 'off'} and e['teile']['einmal']['phase'] == 'wartet'
        and e['zustand']['g_erkennen'] == {})
    zw = e['zustand']
    e = ent(Gs, hw('on', 0.0), _zeile('frei'), zw, anm=None, t=T0 + dt.timedelta(minutes=33 + 4))
    chk('SE8 Abmeldung mitten im Warten -> frei, Stecker an, kein neues Erkennen', e['soll'] == {'stecker': 'on'} and e['zustand']['g_erkennen'].get('phase') == 'frei')
    e = ent(Gs, hw('on', 40.0), _zeile('frei'), e['zustand'], anm=None, t=T0 + dt.timedelta(minutes=33 + 5))
    chk('SE8b ... und das anlaufende Geraet laeuft weiter', e['soll'] == {'stecker': 'on'})
    e = ent(_hg_testgeraet(), hw('on', 40.0), _zeile('frei'), {}, anm=None)
    chk('SE9 ohne start_erkennen: wie V7 (keine Anmeldung -- Normalzustand an, kein Merker)', e['soll'] == {'stecker': 'on'} and 'g_erkennen' not in e['zustand']
        and e['grund'] == 'keine Anmeldung -- Normalzustand (an)')
    # --- HAUSHALT_POPUP_V1 (V11): Anmeldung und fertig bis aus dem Geraete-Popup des Standorts
    Gp = _hg_testgeraet()
    Gp['ziel'] = dict(Gp['ziel'], anmeldung_helfer={'entity': 'input_boolean.test_hg_angemeldet'},
                      fertig_bis={'entity': 'input_datetime.test_hg_fertig_bis', 'vorgabe': '18:00'})
    lok = lambda d_: d_.astimezone().strftime('%Y-%m-%d %H:%M:%S')   # noqa: E731

    def pw(hz='on', fb=None, w=0.0, an='on'):
        return {'switch.test_hg': _w(an), 'sensor.test_hg_w': _w(w), 'input_boolean.test_hg_angemeldet': _w(hz, lc_alt_s=600),
                'input_datetime.test_hg_fertig_bis': _w(fb if fb is not None else lok(T0 + dt.timedelta(hours=6)))}
    chk('PO0 die Popup-Entities gehoeren zum Geraet (werden gelesen)', 'input_boolean.test_hg_angemeldet' in entities_des_geraets(Gp)
        and 'input_datetime.test_hg_fertig_bis' in entities_des_geraets(Gp))
    e = ent(Gp, pw('on'), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(hours=2))}), {}, anm=None)
    chk('PO1 Popup an, keine Anmeldung beim Motor -> angemeldet: wartet, Stecker aus (%s)' % e['grund'], e['soll'] == {'stecker': 'off'}
        and (e['teile'].get('einmal') or {}).get('phase') == 'wartet')
    fb1 = (e['teile'].get('einmal') or {}).get('fertig_bis')
    chk('PO4 fertig bis = Datum mit Uhrzeit aus dem Popup (in 6 h) (%s)' % fb1, fb1 is not None and abs(_t(fb1) - (T0 + dt.timedelta(hours=6)).timestamp()) < 61)
    e = ent(Gp, pw('off'), _zeile('aus'), {}, anm=None)
    chk('PO2 Popup aus -> keine Anmeldung, Stecker an (%s)' % e['grund'], e['soll'] == {'stecker': 'on'} and e['teile'].get('einmal') is None)
    e = ent(Gp, pw('unavailable'), _zeile('aus'), {}, anm=None)
    chk('PO3 Popup unlesbar -> keine Anmeldung (fail-safe), Stecker an', e['soll'] == {'stecker': 'on'} and e['teile'].get('einmal') is None)
    e = ent(Gp, pw('on', fb=lok(T0 - dt.timedelta(hours=3))), _zeile('aus'), {}, anm=None)
    chk('PO5 fertig bis des Popups abgelaufen -> keine Anmeldung, Normalzustand (nie ein Start aus einer alten Anmeldung) (%s)' % e['grund'],
        e['soll'] == {'stecker': 'on'} and e['teile'].get('einmal') is None)
    e = ent(Gp, pw('on', fb=lok(T0 + dt.timedelta(hours=26))), _zeile('aus'), {}, anm=None)
    fb4b = (e['teile'].get('einmal') or {}).get('fertig_bis')
    chk('PO4b fertig bis uebermorgen frueh (ueber Mitternacht) gilt genau (%s)' % fb4b, fb4b is not None and abs(_t(fb4b) - (T0 + dt.timedelta(hours=26)).timestamp()) < 61)
    # PO8: Lebenslauf -- ein Lauf aus dem Popup, danach HA-Neustart (Schalter mit neuem Wechsel, dasselbe Datum): nie ein zweiter Start
    z8 = ent(Gp, pw('on'), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(hours=1))}), {}, anm=None)['zustand']
    t8 = T0 + dt.timedelta(hours=1)
    e = ent(Gp, pw('on'), _zeile('gern'), z8, anm=None, t=t8)
    e = ent(Gp, pw('on', w=400.0), _zeile('gern'), e['zustand'], anm=None, t=t8 + dt.timedelta(minutes=5))
    e = ent(Gp, pw('on', w=0.0), _zeile('gern'), e['zustand'], anm=None, t=t8 + dt.timedelta(minutes=60))
    e = ent(Gp, pw('on', w=0.0), _zeile('gern'), e['zustand'], anm=None, t=t8 + dt.timedelta(minutes=60 + EINMAL_FERTIG_MIN + 30))
    chk('PO8a Lauf aus dem Popup fertig -> erledigt gemerkt (%s)' % e['grund'], (e['teile'].get('einmal') or {}).get('phase') == 'fertig'
        and str(e['zustand'].get('g_popup_erledigt', '')).startswith('popup:'))
    W8 = pw('on', w=0.0); W8['input_boolean.test_hg_angemeldet'] = _w('on', lc_alt_s=10)
    e = ent(Gp, W8, _zeile('gern'), e['zustand'], anm=None, t=t8 + dt.timedelta(minutes=120))
    chk('PO8b nach HA-Neustart (Schalter frisch gewechselt, dasselbe Datum) -> keine neue Anmeldung, kein zweiter Start (%s)' % e['grund'],
        e['teile'].get('einmal') is None and e['zustand'].get('g_popup_erledigt'))
    e = ent(Gp, pw('on', fb=lok(T0 + dt.timedelta(hours=8))), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(hours=4))}), e['zustand'], anm=None,
            t=t8 + dt.timedelta(minutes=121))
    chk('PO8c neue Anmeldung im Popup (anderes fertig bis) -> wartet wieder', (e['teile'].get('einmal') or {}).get('phase') == 'wartet')
    # PO9: Motor und Popup zugleich -- der Motor geht vor (sein fertig bis)
    A9 = dict(ANM, fertig_bis=rahmen.iso(T0 + dt.timedelta(hours=10)))
    e = ent(Gp, pw('on'), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(hours=2))}), {}, anm=A9)
    chk('PO9 Motor und Popup an -> die Anmeldung des Motors gilt (fertig bis in 10 h statt 6 h)', abs(_t((e['teile'].get('einmal') or {}).get('fertig_bis')) - (T0 + dt.timedelta(hours=10)).timestamp()) < 61)
    e = ent(Gp, pw('off', fb=lok(T0 + dt.timedelta(hours=26))), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(hours=2))}), {}, anm=ANM)
    po11 = dt.datetime.fromisoformat((e['teile'].get('einmal') or {}).get('fertig_bis')).astimezone()
    chk('PO11 Motor-Anmeldung, im Popup nicht angemeldet -> die feste Uhrzeit 18:00, nicht das Datum im Popup-Feld (%s)' % po11, (po11.hour, po11.minute) == (18, 0))
    Gq = dict(Gp, ziel=dict((k_, v_) for k_, v_ in Gp['ziel'].items() if k_ != 'anmeldung_helfer'))
    e = ent(Gq, pw('off', fb=lok(T0 + dt.timedelta(hours=26))), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(hours=2))}), {}, anm=ANM)
    chk('PO11b ohne Anmelde-Schalter gilt das Datum im Feld genau', abs(_t((e['teile'].get('einmal') or {}).get('fertig_bis')) - (T0 + dt.timedelta(hours=26)).timestamp()) < 61)
    e = ent(Gp, pw('on', fb=lok(T0 + dt.timedelta(hours=26))), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(hours=2))}), {}, anm=ANM)
    zu_ = lambda h_, m_=0, d_=0: dt.datetime(2026, 12, 22, h_, m_).timestamp() + d_ * 86400   # noqa: E731
    RG = {'fertig_regeln': [{'ab': '19:30', 'bis': '06:00'}, {'ab': '06:00', 'bis': '15:00'}]}
    for n_, s_, t_, so_ in (('20:10', zu_(20, 10), zu_(20, 11), zu_(6, 0, 1)), ('19:30 genau', zu_(19, 30), zu_(19, 31), zu_(6, 0, 1)), ('1:00 nachts', zu_(1), zu_(1, 1), zu_(6)),
                            ('8:00', zu_(8), zu_(8, 1), zu_(15)), ('16:00', zu_(16), zu_(16, 1), zu_(15, 0, 1)), ('8:00, um 20:00 nicht gestartet', zu_(8), zu_(20), zu_(6, 0, 1))):
        chk('FR1 Regeln: angemeldet %s -> fertig bis %s' % (n_, dt.datetime.fromtimestamp(so_).strftime('%d. %H:%M')), frist_uhr(RG, None, s_, t_) == so_)
    RD = {'fertig_regeln': [{'ab': '06:00', 'bis': '12:00'}, {'ab': '12:00', 'bis': '18:00'}, {'ab': '18:00', 'bis': '06:00'}]}
    for n_, z_, s_, d_, so_ in (('17:00, 2 h', RD, zu_(17), 120, (zu_(6, 0, 1), zu_(18))), ('16:15, 2 h: 15 min zu spaet gilt noch', RD, zu_(16, 15), 120, None), ('16:16, 2 h', RD, zu_(16, 16), 120, (zu_(6, 0, 1), zu_(18))),
                                ('11:30, 2 h', RD, zu_(11, 30), 120, (zu_(18), zu_(12))), ('4:30 nachts, 2 h', RD, zu_(4, 30), 120, (zu_(12), zu_(6))), ('4:30 nachts, 9 h: auch 12:00 reicht nicht', RD, zu_(4, 30), 540, (zu_(18), zu_(6))),
                                ('14:00, 2 h, abends erst ab 19:30', RG, zu_(14), 120, (zu_(6, 0, 1), zu_(15))), ('20:10', RG, zu_(20, 10), 120, None), ('Dauer unbekannt', RD, zu_(17), None, None),
                                ('eine Zeit', {'fertig_regeln': [{'ab': '06:00', 'bis': '18:00'}]}, zu_(17), 120, None), ('ohne Regeln', {}, zu_(17), 120, None)):
        r_ = frist_weiter(z_, s_, d_)
        chk('FW1 FRIST_WEITER_V1 startbereit %s -> %s' % (n_, r_ and [dt.datetime.fromtimestamp(x).strftime('%d. %H:%M') for x in r_]), r_ == so_)
    GrF = dict(Gp, ziel=dict(Gp['ziel'], **RD))
    ANW = dict(ANM, fertig_bis=None, frist=rahmen.iso(T0 + dt.timedelta(hours=33)), frist_statt=rahmen.iso(T0 + dt.timedelta(hours=1)))
    fw_ = lambda W_, zn_=None, a_=ANW, t_=T0: _t(ent(GrF, W_, _zeile('aus'), zn_ or {}, anm=a_, t=t_)['teile']['einmal']['fertig_bis']) - T0.timestamp()   # noqa: E731
    chk('FW2 Popup aus -> die naechste Frist aus der Anmeldung', abs(fw_(pw('off', fb=lok(T0 + dt.timedelta(hours=26)))) - 33 * 3600) < 61)
    chk('FW3 eine Zeit im Popup geht vor', abs(fw_(pw('on', fb=lok(T0 + dt.timedelta(hours=26)))) - 26 * 3600) < 61)
    chk('FW4 jetzt starten geht vor', abs(fw_(pw('off'), None, dict(ANW, fertig_bis=rahmen.iso(T0 + dt.timedelta(hours=2)))) - 2 * 3600) < 61)
    zf_ = ent(GrF, pw('on', fb=lok(T0 + dt.timedelta(hours=26))), _zeile('aus'), {}, anm=ANW)['zustand']
    for n_, w_ in (('Schalter', pw('unavailable', fb=lok(T0 + dt.timedelta(hours=26)))), ('Feld', pw('on', fb='unavailable'))):
        chk('FW5 Popup-%s gerade nicht lesbar -> die Frist bleibt' % n_, abs(fw_(w_, copy.deepcopy(zf_)) - 26 * 3600) < 61)
    n0_ = (T0 + dt.timedelta(hours=34)).timestamp()
    chk('FW7 die Frist aus der Anmeldung ist vorbei -> die naechste ab jetzt, nie ein Start aus einer alten', frist_uhr(RD, None, T0.timestamp(), n0_, n0_ - 3600) == frist_uhr(RD, None, T0.timestamp(), n0_) > n0_
        and frist_uhr({}, '18:00', zu_(10), zu_(10, 1), zu_(20)) == zu_(18))
    chk('DG2 dauer_min und regeln (auch leer) kommen aus anmeldung.json mit', [{k_: v_ for k_, v_ in (anmeldung_eintrag({'fassung': ANMELDUNG_FASSUNG, 'stellwege': {'x': dict(ANW, dauer_min=45.0, **x_)}}, 'x')[0] or {}).items() if k_ in ('dauer_min', 'regeln')} for x_ in ({}, {'regeln': ''}, {'regeln': 'a'})] == [{'dauer_min': 45.0}, {'dauer_min': 45.0, 'regeln': ''}, {'dauer_min': 45.0, 'regeln': 'a'}])
    GN_ = json.loads(json.dumps(GrF))
    hm_ = lambda h_: dt.datetime.fromtimestamp(T0.timestamp() + h_ * 3600).strftime('%H:%M')   # noqa: E731
    GN_['ziel']['fertig_regeln'] = [{'ab': hm_(-2), 'bis': hm_(1)}]   # neu: in 1 h, mit 2 h Dauer nicht mehr zu schaffen
    AN_ = dict(ANM, fertig_bis=None, regeln=regeln_text(GrF))
    zn_ = ent(GrF, pw('off'), _zeile('aus'), {}, anm=dict(AN_, frist=rahmen.iso(T0 + dt.timedelta(hours=33))), t=T0)['zustand']
    r_ = [ent(GN_, pw('off'), _zeile('aus'), json.loads(json.dumps(zn_)), anm=dict(AN_, regeln=x_), t=T0 + dt.timedelta(minutes=1))['grund'] for x_ in (regeln_text(GrF), regeln_text(GN_))]
    chk('RN1 REGEL_NEU_V1 der Treiber sieht die neuen Regeln vor dem Motor -> die alte Frist bleibt, kein Sofortstart; nach dem Motor gilt die neue (%s)' % r_, [x_.startswith('Frist') for x_ in r_] == [False, True])
    t2_ = dt.datetime(2026, 12, 23, 17).timestamp()
    r_ = [frist_weiter(RD, t2_, 120, t2_ + x_ * 3600.0) for x_ in (0, 0.5, 2)]
    chk('FW8 REGEL_NEU_V1 seit 17:00, gerechnet ab 17:00, 17:30, 19:00 -> 06:00, 06:00, None (18:00 ist vorbei, die Regel sagt selbst 06:00)', r_[0] == r_[1] == frist_weiter(RD, t2_, 120) and r_[0] and r_[2] is None)
    chk('FW6 frist und frist_statt kommen aus anmeldung.json mit', {k_: v_ for k_, v_ in (anmeldung_eintrag({'fassung': ANMELDUNG_FASSUNG, 'stellwege': {'x': ANW}}, 'x')[0] or {}).items() if 'frist' in k_} == {k_: ANW[k_] for k_ in ('frist', 'frist_statt')})
    # FL: FRIST_LUECKE_V1 -- angemeldet, 2 h Laufzeit, fertig bis in 5 h, spaetester Start in 3 h; die Regel laeuft einmal und dann erst nach der Luecke wieder
    GL_ = json.loads(json.dumps(GrF))
    GL_['ziel'].update(dauer_min=120, fertig_regeln=[{'ab': hm_(-1), 'bis': hm_(5)}, {'ab': hm_(5), 'bis': hm_(17)}])
    AL_ = dict(ANM, fertig_bis=None, regeln=regeln_text(GL_))
    zp_ = lambda h_: rahmen.iso(T0 + dt.timedelta(hours=h_))   # noqa: E731
    pl_ = lambda wort_, h_=3: _zeile(wort_, {'start': zp_(h_), 'ende': zp_(h_ + 2)})   # noqa: E731
    AN2_ = dict(AL_, frist=zp_(17), frist_statt=zp_(5), frist_ab=zp_(3.5))
    def fl_(schritte, g_=GL_, w_=None):   # schritte: (Stunde, Zeile des Plans, Anmeldung) -> je Schritt Kontakt an?, Grund, einmal
        z_, aus_ = {}, []
        for h_, p_, a_ in schritte:
            x_ = ent(g_, w_ or pw('off'), p_, z_, anm=a_, t=T0 + dt.timedelta(hours=h_))
            z_ = json.loads(json.dumps(x_['zustand']))
            aus_.append((x_['soll'] == {'stecker': 'on'}, x_['grund'], x_['teile']['einmal']))
        return aus_
    m_ = 1 / 60.0
    r_ = fl_([(0, pl_('aus'), AL_), (3.5, pl_('gern'), AL_), (3.5 + m_, pl_('gern'), AN2_), (3.5 + 11 * m_, pl_('gern'), AN2_), (3.5 + 12 * m_, pl_('aus', 12), AN2_), (12, pl_('gern', 12), AN2_)])
    chk('FL1 FRIST_LUECKE_V1 App ueber den spaetesten Start hinweg aus -> kein Start, wartet auf die naechste Frist; der alte Plan zaehlt nicht, der neue startet (%s)' % [x_[1] for x_ in r_],
        [x_[0] for x_ in r_] == [False] * 5 + [True] and 'naechste Frist' in r_[1][1] and r_[2][1] == r_[3][1] == 'wartet auf den Plan' and r_[2][2]['fertig_bis'] == _iso_lokal(_t(zp_(17)))
        and _t(r_[0][2]['spaetester']) == _t(r_[1][2]['spaetester']) == _t(zp_(3)) and r_[0][2]['seit'] == AL_['seit'])
    r_ = fl_([(0, pl_('aus'), AL_), (3.5, None, AL_), (3.5 + m_, None, AN2_), (3.5 + 15 * m_, None, AN2_)])
    chk('FL2 dasselbe ohne frischen Plan -> wartet auf den neuen, kein Start zur alten Zeit (%s)' % [x_[1] for x_ in r_], not any(x_[0] for x_ in r_))
    EINE_, FEST_ = json.loads(json.dumps(GL_)), dict(AL_, fertig_bis=zp_(5))
    EINE_['ziel']['fertig_regeln'] = [{'ab': hm_(-1), 'bis': hm_(5)}]
    for n_, r_ in (('nur 10 min zu spaet: startet noch', fl_([(0, pl_('aus'), AL_), (3 + 10 * m_, pl_('gern'), AL_)])), ('feste Zeit gesetzt: startet', fl_([(0, pl_('aus'), FEST_), (3.5, pl_('gern'), FEST_)])),
                   ('nur eine Uhrzeit: startet', fl_([(0, pl_('aus'), AL_), (3.5, pl_('gern'), AL_)], EINE_)),
                   ('Zeit im Popup: startet', fl_([(0, pl_('aus'), AL_), (3.5, pl_('gern'), AL_)], w_=pw('on', fb=lok(T0 + dt.timedelta(hours=5))))),
                   ('der Motor liefert keine neue Frist: startet nach 10 min doch', fl_([(0, pl_('aus'), AL_), (3.5, pl_('gern'), AL_), (3.5 + 5 * m_, pl_('gern'), AL_), (3.5 + 10 * m_, pl_('gern'), AL_)]))):
        chk('FL3 FRIST_LUECKE_V1 %s (%s)' % (n_, r_[-1][1]), r_[-1][0] and not any(x_[0] for x_ in r_[:-1]))
    r_ = fl_([(0, pl_('aus'), FEST_), (0, pl_('aus'), AL_)]) + fl_([(0, pl_('aus'), AL_)], w_=pw('on', fb=lok(T0 + dt.timedelta(hours=5))))
    chk('FL4 den spaetesten Start nennt der Kanal nur, wenn die Frist je Tageszeit gilt', ['spaetester' in (x_[2] or {}) for x_ in r_] == [False, True, False])
    # SZ: START_ZEITEN_V1 -- die App startet nur in diesen Zeiten, der Lauf darf darueber hinausgehen
    S1_ = {'start_zeiten': [['07:00', '21:00']]}
    chk('SZ1 darf starten: Anfang dabei, Ende nicht; ueber Mitternacht; ohne Angabe immer', [start_darf(S1_, zu_(*x_)) for x_ in ((6, 59), (7, 0), (20, 59), (21, 0))] == [False, True, True, False]
        and [start_darf({'start_zeiten': [['22:00', '05:00']]}, zu_(*x_)) for x_ in ((21, 59), (22, 0), (4, 59), (5, 0))] == [False, True, True, False] and start_darf({}, zu_(3)))
    for n_, z_, b_, a_, so_ in (('fertig 06:00, 2 h, bereit 19:00: 20:45 statt 04:00', S1_, zu_(4, 0, 1), zu_(19), zu_(20, 45)), ('mittags wie ohne', S1_, zu_(10), zu_(8), zu_(10)),
                                ('bereit 20:50: gleich', S1_, zu_(4, 0, 1), zu_(20, 50), zu_(20, 50)), ('bereit 21:30: keiner', S1_, zu_(4, 0, 1), zu_(21, 30), None), ('zu frueh am Morgen: keiner', S1_, zu_(6, 30), zu_(5), None),
                                ('zwei Zeiten, die letzte zaehlt', {'start_zeiten': [['07:00', '09:00'], ['13:00', '15:00']]}, zu_(18), zu_(6), zu_(14, 45)), ('ueber Mitternacht', {'start_zeiten': [['22:00', '02:00']]}, zu_(4), zu_(1), zu_(1, 45)),
                                ('ohne Startzeiten', {}, zu_(4), zu_(1), zu_(4))):
        r_ = start_spaet(z_, b_, a_)
        chk('SZ2 spaetester Start, %s (%s)' % (n_, r_ and dt.datetime.fromtimestamp(r_).strftime('%d. %H:%M')), r_ == so_)
    for n_, z_, s_, d_, so_ in (('bereit 21:30: 12:00 statt 06:00', dict(RD, **S1_), zu_(21, 30), 120, (zu_(12, 0, 1), zu_(6, 0, 1))), ('bereit 19:00: 06:00 bleibt', dict(RD, **S1_), zu_(19), 120, None),
                                ('eine Uhrzeit, bereit 21:30: einen Tag spaeter', dict(S1_, fertig_bis='06:00'), zu_(21, 30), 120, (zu_(6, 0, 2), zu_(6, 0, 1))), ('eine Uhrzeit, bereit 19:00', dict(S1_, fertig_bis='06:00'), zu_(19), 120, None),
                                ('langer Lauf 10 h, bereit 21:30: 18:00', dict(RD, **S1_), zu_(21, 30), 600, (zu_(18, 0, 1), zu_(6, 0, 1)))):
        r_ = frist_weiter(z_, s_, d_)
        chk('SZ3 naechste Frist, %s -> %s' % (n_, r_ and [dt.datetime.fromtimestamp(x).strftime('%d. %H:%M') for x in r_]), r_ == so_)
    chk('SZ4 eine Uhrzeit: die weitergerueckte Frist gilt', frist_uhr(dict(S1_, fertig_bis='06:00'), '06:00', zu_(21, 30), zu_(21, 31), zu_(6, 0, 2)) == zu_(6, 0, 2) and frist_uhr(S1_, '06:00', zu_(21, 30), zu_(21, 31)) == zu_(6, 0, 1))
    chk('SZ5 die Startzeiten stehen in regeln (neue Startzeiten rechnen die Frist neu), ohne sie bleibt der Text', regeln_text({'ziel': dict(RG, **S1_)}) == regeln_text({'ziel': RG}) + ' Start 07:00-21:00' and regeln_text({'ziel': S1_}) == ' Start 07:00-21:00')
    GS_ = json.loads(json.dumps(GL_))   # fertig in 5 h, 2 h Lauf; starten darf es nur von jetzt an 1 h lang (oder erst wieder in 4 h)
    GS_['ziel']['start_zeiten'] = [[hm_(-1), hm_(1)]]
    AS_ = dict(ANM, fertig_bis=None, regeln=regeln_text(GS_))
    r_ = fl_([(0, pl_('aus'), AS_), (0.7, pl_('aus'), AS_), (0.8, pl_('aus'), AS_)], GS_)
    chk('SZ6 der spaeteste Start liegt am Ende der Startzeit, nicht eine Laufdauer vor der Frist (%s)' % [x_[1] for x_ in r_], [x_[0] for x_ in r_] == [False, False, True] and abs(_t(r_[0][2]['spaetester']) - _t(zp_(0.75))) < 61)
    r_ = fl_([(0, pl_('aus'), AS_), (1.1, pl_('gern', 1), AS_), (1.5, None, AS_), (3.5, pl_('gern'), AS_)] + [(3.5 + i_ * 5 * m_, pl_('gern'), AS_) for i_ in range(1, 12)], GS_)
    chk('SZ7 verpasst: ausserhalb nie ein Start, auch wenn der Plan es sagt oder fehlt (%s)' % [x_[1] for x_ in r_], not any(x_[0] for x_ in r_))
    for n_, da_, so_ in (('nicht erreichbar: der Strom geht nicht ausserhalb an', False, False), ('Strom war da: der Lauf geht darueber hinaus', True, True)):
        z_, r_ = {}, []
        for h_, an_ in ((0, 'off'), (0.5, 'off'), (0.6, 'on' if da_ else 'unavailable'), (1.5, 'off'), (1.6, 'off')):
            x_ = ent(GS_, dict(pw('off'), **{'switch.test_hg': _w(an_)}), pl_('gern' if h_ else 'aus'), z_, anm=AS_, t=T0 + dt.timedelta(hours=h_))
            z_ = json.loads(json.dumps(x_['zustand']))
            r_.append((x_['soll'] == {'stecker': 'on'}, x_['grund']))
        chk('SZ9 Steckdose nach dem Startbefehl %s (%s)' % (n_, [x_[1] for x_ in r_]), [x_[0] for x_ in r_[:3]] == [False, True, True] and [x_[0] for x_ in r_[3:]] == [so_] * 2)
    GP_ = json.loads(json.dumps(GS_))
    GP_.setdefault('schutz', {})['sperren'] = [{'entity': 'binary_sensor.test_sperre', 'op': '==', 'wert': 'on', 'unlesbar': 'falsch', 'text': 'Sperre'}]
    PW_ = dict(pw('off'), **{'binary_sensor.test_sperre': _w('on')})
    r_ = fl_([(1.5, pl_('aus'), AS_)], GP_, PW_) + fl_([(0.5, pl_('aus'), AS_)], GP_, PW_) + fl_([(1.5, pl_('aus'), None)], GP_, PW_)
    chk('SZ10 eine Sperre ausserhalb der Startzeit laesst die wartende Maschine nicht los; innerhalb und ohne Anmeldung der Normalzustand (%s)' % [x_[1] for x_ in r_], [x_[0] for x_ in r_] == [False, True, True] and r_[0][1].startswith('gesperrt: '))
    chk('SZ8 jetzt starten gilt immer, auch ausserhalb', fl_([(1.1, pl_('aus'), dict(AS_, fertig_bis=zp_(1.1)))], GS_)[0][0] is True)
    for n_, a_, w_, h_, so_ in (('Zeit im Popup, sonst nicht zu halten', dict(AS_, seit=zp_(1.1)), pw('on', fb=lok(T0 + dt.timedelta(hours=5))), 3.1, True),
                                ('eine Zeit fuer diesen Lauf, die zu halten ist: der Plan startet nicht ausserhalb', dict(AS_, fertig_bis=zp_(29), seit=zp_(1.1)), None, 1.5, False)):
        r_ = fl_([(1.1, pl_('aus'), a_), (h_, pl_('gern', h_), a_)], GS_, w_)
        chk('SZ8 %s (%s)' % (n_, r_[-1][1]), r_[-1][0] is so_ and not r_[0][0])
    chk('FL5 frist_ab kommt aus anmeldung.json mit', (anmeldung_eintrag({'fassung': ANMELDUNG_FASSUNG, 'stellwege': {'x': AN2_}}, 'x')[0] or {}).get('frist_ab') == AN2_['frist_ab'])
    chk('FR2 ohne Regeln die feste Uhrzeit; schon vorbei -> das naechste Mal', frist_uhr({}, '18:00', zu_(10), zu_(10, 1)) == zu_(18) and frist_uhr({}, '18:00', zu_(10), zu_(20)) == zu_(18, 0, 1))
    Gr = dict(Gp, ziel=dict(Gp['ziel'], **RG))
    e_ = ent(Gr, pw('on', fb=lok(T0 + dt.timedelta(hours=26))), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(hours=2))}), {}, anm=ANM)
    chk('FR3 Zeit im Popup geht vor die Regeln', abs(_t(e_['teile']['einmal']['fertig_bis']) - (T0 + dt.timedelta(hours=26)).timestamp()) < 61)
    e_ = ent(Gr, pw('off', fb=lok(T0 + dt.timedelta(hours=26))), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(minutes=5)), 'ende': rahmen.iso(T0 + dt.timedelta(minutes=6))}), {}, anm=ANM)
    chk('FR4 im Popup nicht angemeldet -> die Regel (%s)' % e_['teile']['einmal']['fertig_bis'], dt.datetime.fromisoformat(e_['teile']['einmal']['fertig_bis']).astimezone().hour in (6, 15))
    zw_ = ent(Gp, pw('on', fb=lok(T0 + dt.timedelta(hours=26))), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(hours=2)), 'ende': rahmen.iso(T0 + dt.timedelta(hours=5))}), {}, anm=ANM)['zustand']
    for n_, w_ in (('Schalter', pw('unavailable', fb=lok(T0 + dt.timedelta(hours=26)))), ('Feld', pw('on', fb='unavailable'))):
        e_ = ent(Gp, w_, _zeile('aus'), copy.deepcopy(zw_), anm=ANM)
        chk('PO11d %s einen Lauf lang unlesbar -> die Frist dieser Anmeldung bleibt, kein Start' % n_, e_['soll'] == {'stecker': 'off'}
            and abs(_t(e_['teile']['einmal']['fertig_bis']) - (T0 + dt.timedelta(hours=26)).timestamp()) < 61)
    chk('PO11e die geplante Dauer (180 min) bleibt gemerkt', abs((zw_.get('g_einmal') or {}).get('dauer_plan', 0) - 180) < 0.01)
    chk('PO11c Motor und Popup an -> das Datum im Popup gilt', abs(_t((e['teile'].get('einmal') or {}).get('fertig_bis')) - (T0 + dt.timedelta(hours=26)).timestamp()) < 61)
    # PO10: im Popup angemeldet, der Plan kennt keine Startzeit -> der Stecker wartet bis zur Frist (nie sofort an)
    z10 = ent(Gp, pw('on'), _zeile('frei'), {}, anm=None)['zustand']
    e = ent(Gp, pw('on'), _zeile('frei'), z10, anm=None, t=T0 + dt.timedelta(minutes=EINMAL_PLAN_WARTE_MIN + 2))
    chk('PO10 Popup ohne Startzeit im Plan -> wartet bis zur Frist, Stecker aus (%s)' % e['grund'], e['soll'] == {'stecker': 'off'} and 'spaetestens' in e['grund'])
    fb6 = lok(T0 + dt.timedelta(hours=2, minutes=30))
    e = ent(Gp, pw('on', fb=fb6), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(hours=1)), 'ende': rahmen.iso(T0 + dt.timedelta(hours=4))}), {}, anm=None)
    chk('PO6 Laufdauer aus der Planzeile (3 h) -> die Frist (fertig bis - 3 h) ist vorbei: Start jetzt (%s)' % e['grund'], e['soll'] == {'stecker': 'on'}
        and e['grund'].startswith('Frist'))
    e = ent(Gp, pw('on', fb=fb6), _zeile('aus'), {}, anm=None)
    chk('PO6b ohne Planzeit gilt ziel.dauer_min (2 h) -> Frist noch nicht da: wartet', e['soll'] == {'stecker': 'off'})
    e = ent(Gp, pw('off'), _zeile('aus', {'start': rahmen.iso(T0 + dt.timedelta(hours=2))}), {}, anm=ANM)
    ei_ = lambda az_, zn_=None, **k_: ent(Gp, pw('off'), az_, zn_ or {}, anm=dict(ANM, fertig_bis=rahmen.iso(T0 + dt.timedelta(hours=9)), **k_))['teile']['einmal']   # noqa: E731
    st_, en_ = rahmen.iso(T0 + dt.timedelta(hours=2)), rahmen.iso(T0 + dt.timedelta(hours=5))
    r_ = [ei_(_zeile('aus', {'start': st_, 'ende': en_})), ei_(_zeile('aus', {'start': st_}), dauer_min=90.0), ei_(_zeile('aus', {'start': st_})), ei_(None), ei_(_zeile('gern', {'start': rahmen.iso(T0), 'ende': en_}))]
    chk('BE1 BAND_EINMAL_V1 geplantes Ende: aus dem Plan, sonst Start plus gemessene Dauer, sonst keins; im Lauf Start plus Dauer (%s)' % [(x_['phase'], x_['geplant_ende']) for x_ in r_],
        [None if x_['geplant_ende'] is None else round((_t(x_['geplant_ende']) - T0.timestamp()) / 60) for x_ in r_] == [300, 210, None, None, 300] and r_[4]['phase'] == 'laeuft')
    AD_ = dict(ANM, fertig_bis=None, dauer_min=45.0)
    GD_ = json.loads(json.dumps(G))
    GD_['ziel'].update(fertig_bis=dt.datetime.fromtimestamp(T0.timestamp() + 5400).strftime('%H:%M'), dauer_min=120)
    r_ = [ent(GD_, pw('off'), a_, {}, anm=n_)['grund'] for n_, a_ in ((AD_, None), (dict(AD_, dauer_min=None), None), (dict(AD_, dauer_min='x'), None), (dict(AD_, dauer_min='45'), None),
                                                                     (AD_, _zeile('aus', {'start': rahmen.iso(T0), 'ende': rahmen.iso(T0 + dt.timedelta(hours=3))})))]
    chk('DG1 DAUER_GELERNT_V1 fertig bis in 90 min: vor dem ersten Plan zaehlt die gemessene Dauer (45 min: wartet), ohne sie die geschaetzte (2 h: sofort), mit Plan die des Plans (%s)' % r_,
        [x_.startswith('Frist') for x_ in r_] == [False, True, True, False, True])
    chk('PO7 Anmeldung beim Motor geht vor (Popup aus) -> wartet', (e['teile'].get('einmal') or {}).get('phase') == 'wartet')


def _selbsttest_werkzeuge(chk, D, tmp):
    L = _geraet(D, 'luefter')
    chk('entities_des_geraets: Kontakt, Fuehler, Bedingungen, Zeuge', all(e in entities_des_geraets(L) for e in (
        'switch.test_l_kontakt', 'sensor.test_l_quelle1', 'sensor.test_l_tor', 'input_number.test_l_puffer_min',
        'sensor.test_l_politik')))
    sw = stellweg_des_geraets('ding_luefter', L, type('A', (), {'stellweg': staticmethod(lambda n: (_ for _ in ()).throw(KeyError(n))),
                                                              'ordner': staticmethod(lambda: tmp)})())
    chk('stellweg_des_geraets: alter Standort ohne Ding-Stellweg -> roh, Steller niemand, hand_pause 3600 s', sw['steller'] == 'niemand' and sw['hand_pause_s'] == 3600.0)
    A = {'dinge': [{'id': 'luefter', 'art': 'verbraucher', 'platz': None, 'geraet': dict((k_, v_) for k_, v_ in D['luefter'].items() if k_ not in ('id', 'stellweg'))}], 'stellwege': {'ding_luefter': 'ha_profil'}}
    os.makedirs(os.path.join(tmp, 'anl'), exist_ok=True)
    rahmen.atomar(os.path.join(tmp, 'anl', 'anlage.json'), A)
    M = type('A', (), {'stellweg': staticmethod(lambda n: (_ for _ in ()).throw(KeyError(n))), 'ordner': staticmethod(lambda: os.path.join(tmp, 'anl')),
                       'katalog': staticmethod(lambda: {'geraete_vorlagen': {'luefter_abwaerme': {'schutz': {'hand_min': 99, 'x': 1}}}})})()
    G = geraete_holen(M)
    chk('geraete_holen roh: id, stellweg ding_luefter, Vorlage tief gemischt (Geraet gewinnt)', len(G) == 1 and G[0]['id'] == 'luefter' and G[0]['stellweg'] == 'ding_luefter'
        and G[0]['schutz']['hand_min'] == 60 and G[0]['schutz']['x'] == 1)
    chk('stellweg_des_geraets roh: Steller aus anlage.json', stellweg_des_geraets('ding_luefter', G[0], M)['steller'] == 'ha_profil')


# ---------------- Selbsttest WP (TREIBER_GERAET_V3, WP_GERAET par. 3.4: jede Zeile ein Fall) ----------------
_WPK, _WPISG, _WPVD = 'switch.test_wp_kontakt', 'sensor.test_wp_isg', 'binary_sensor.test_wp_laeuft'
_WPST, _WPKH, _WPKW, _WPEC, _WPBA = 'number.test_wp_steigung', 'number.test_wp_komfort', 'number.test_wp_ww', 'number.test_wp_eco', 'select.test_wp_modus'
_WPZH, _WPZW, _WPZC = 'counter.test_wp_hart', 'counter.test_wp_weich', 'counter.test_wp_hb'
_WPFA = ['switch.test_b_oben', 'switch.test_b_unten']


def _wp_testgeraet(D):
    g = _geraet(D, 'waermepumpe')
    g['ziel'] = {'art': 'speicher', 'regel': 'stiebel_wpm_sg4_v1',
                 'e': {'aktiv': 'input_boolean.test_wp_aktiv', 'kontakt': _WPK, 'sg_zustand': _WPISG, 'verdichter': _WPVD,
                       'puffer_kwh': 'sensor.test_wp_puffer', 'soc': 'sensor.test_wp_soc', 'entlade_w': 'sensor.test_wp_entlade', 'sonne': 'sun.test',
                       'verteiler': 'sensor.test_wp_plan', 'ruecklauf': 'sensor.test_wp_rl', 'isg_ziel': 'sensor.test_wp_zi', 'isg_unten': 'sensor.test_wp_un',
                       'zeuge_start': 'binary_sensor.test_wp_s', 'zeuge_stopp': 'binary_sensor.test_wp_p', 'zeuge_freigabe': 'binary_sensor.test_wp_f',
                       'angehalten': 'binary_sensor.test_wp_angehalten', 'zaehler_heartbeat': _WPZC, 'floor': 'sensor.test_wp_floor'},
                 'w': {'mindestlauf_min': {'entity': 'input_number.test_wp_min_lauf', 'vorgabe': 45},
                       'puffer_start_kwh': {'entity': 'input_number.test_wp_p_start', 'vorgabe': None},
                       'puffer_stopp_kwh': {'entity': 'input_number.test_wp_p_stopp', 'vorgabe': None},
                       'akku_reserve': {'entity': 'input_number.test_wp_reserve', 'vorgabe': 15},
                       'kap': {'entity': 'input_number.test_wp_kap', 'vorgabe': None}}}   # PROBE_AKKU_START_V3: die Kapazitaet des Hausakkus (Referenzstandort: byd_kapazitaet_nutzbar)
    return g


def _wp_testprofil():
    """geraete_profile.stiebel_wpm_sg4 aufgeloest mit den Test-Entities (Werte und Reihenfolge wie der Katalog; die Zeitreihe gleich_wp_lauf.py
    nimmt das echte Profil ueber basis.anlage.profil)"""
    def sw(d, e, **k):
        return dict({'dienst': d, 'entity': e}, **k)

    def nw(*B, **k):
        return {'eine' if k.get('eine') else 'alle': list(B)}

    def b(e, op, w, unl, seit=None):
        x = {'entity': e, 'op': op, 'wert': w, 'unlesbar': unl}
        if seit:
            x['seit_min'] = seit
        return x
    me4 = {'title': '\u26a0\ufe0f WP Manager', 'message': "ISG hat SG-Ready 4 nach 2 min nicht best\u00e4tigt (Ist: {{ states('%s') }}). Start abgebrochen." % _WPISG}
    me1 = {'title': '\u26a0\ufe0f WP Manager', 'message': "ISG hat SG-Ready 1 nach Stop nicht best\u00e4tigt (Ist: {{ states('%s') }}). Bitte pr\u00fcfen \u2013 Heartbeat versucht Korrektur." % _WPISG}
    mha = {'title': '\u26a0\ufe0f WP Heartbeat', 'message': "Switch AN, aber ISG-State ist {{ states('%s') }} statt 4." % _WPISG}
    mhb = {'title': '\U0001F6A8 WP Heartbeat', 'message': 'ISG h\u00e4ngt in SG-State 4, obwohl Switch AUS ist! Korrekturversuch gesendet \u2013 WP k\u00f6nnte ungewollt heizen.'}
    PN = 'persistent_notification.create'
    hb_b = nw(b(_WPISG, '==', '4', 'falsch'), b(_WPK, '==', 'off', 'falsch', 3))
    return {
        'ein': [sw('switch.turn_off', list(_WPFA), nur_wenn=nw(*[b(x, '==', 'on', 'falsch') for x in _WPFA], eine=True), bei_fehler='abbrechen'),
                sw('switch.turn_on', _WPK, bestaetige={'entity': _WPISG, 'wert': '4', 'frist_s': 120},
                   ohne_bestaetigung=[sw(PN, None, wert=me4, bei_fehler='weiter'), sw('switch.turn_off', _WPK, bei_fehler='abbrechen')], bei_fehler='abbrechen', warte_s=5),
                sw('number.set_value', _WPST, wert=3, bei_fehler='weiter', warte_s=5), sw('number.set_value', _WPKH, wert=30, bei_fehler='weiter', warte_s=5),
                sw('number.set_value', _WPKW, wert=10, bei_fehler='weiter', warte_s=5), sw('number.set_value', _WPEC, wert=10, bei_fehler='weiter')],
        'aus': [sw('switch.turn_off', _WPK, bei_fehler='abbrechen'),
                sw('counter.increment', None, entity_je_grund={'hart': _WPZH, 'weich': _WPZW, 'satt': _WPZW}, bei_fehler='weiter'),
                sw(None, None, bestaetige={'entity': _WPISG, 'wert': '1', 'frist_s': 120}, ohne_bestaetigung=[sw(PN, None, wert=me1, bei_fehler='weiter')],
                   bei_fehler='weiter', warte_s=5),
                sw('number.set_value', _WPST, wert=1, bei_fehler='weiter', warte_s=5), sw('number.set_value', _WPKH, wert=5, bei_fehler='weiter', warte_s=5),
                sw('number.set_value', _WPKW, wert=10, bei_fehler='weiter', warte_s=5), sw('select.select_option', _WPBA, wert='program', bei_fehler='weiter', warte_s=5),
                sw('number.set_value', _WPEC, wert=10, bei_fehler='weiter')],
        'halten': {
            'ein': [sw('switch.turn_on', _WPK, bei_fehler='abbrechen'),
                    sw(PN, None, wert=mha, nur_wenn=nw(b(_WPISG, '!=', '4', 'wahr'), b(_WPK, '==', 'on', 'falsch', 3)), bei_fehler='weiter'),
                    sw('number.set_value', _WPST, wert=3, nur_wenn=nw(b(_WPST, '!=', 3, 'wahr')), bei_fehler='weiter', warte_s=5),
                    sw('number.set_value', _WPKH, wert=30, nur_wenn=nw(b(_WPKH, '!=', 30, 'wahr')), bei_fehler='weiter', warte_s=5),
                    sw('number.set_value', _WPKW, wert=10, nur_wenn=nw(b(_WPKW, '!=', 10, 'wahr')), bei_fehler='weiter'),
                    sw('number.set_value', _WPEC, wert=10, nur_wenn=nw(b(_WPEC, '!=', 10, 'wahr')), bei_fehler='weiter', warte_vor_s=5)],
            'aus': [sw('switch.turn_off', _WPK, nur_wenn=hb_b, bei_fehler='abbrechen'), sw(PN, None, wert=mhb, nur_wenn=hb_b, bei_fehler='weiter'),
                    sw('number.set_value', _WPST, wert=1, nur_wenn=nw(b(_WPST, '!=', 1, 'wahr')), bei_fehler='weiter', warte_s=5),
                    sw('number.set_value', _WPKH, wert=5, nur_wenn=nw(b(_WPKH, '!=', 5, 'wahr')), bei_fehler='weiter', warte_s=5),
                    sw('number.set_value', _WPKW, wert=10, nur_wenn=nw(b(_WPKW, '!=', 10, 'wahr')), bei_fehler='weiter', warte_s=5),
                    sw('select.select_option', _WPBA, wert='program', nur_wenn=nw(b(_WPBA, '!=', 'program', 'wahr')), bei_fehler='weiter'),
                    sw('number.set_value', _WPEC, wert=10, nur_wenn=nw(b(_WPEC, '!=', 10, 'wahr')), bei_fehler='weiter', warte_vor_s=5)]}}


class _WpRegelAttrappe(object):
    """Testattrappe der Schnittstelle von basis/wp_regel.py (WP_GERAET par. 2): die Urteile kommen aus den Zeugen-Sensoren der Testwelt;
    angehalten an -> kein Start (die Formel)"""

    def __init__(self, kaputt=False):
        self.kaputt, self.aufrufe = kaputt, []

    def start_bedingung(self, e, w, W, t, vorher_an):
        if self.kaputt:
            raise ValueError('Attrappe kaputt')
        self.aufrufe.append(('start', vorher_an))
        return _state(W, e['zeuge_start']) == 'on' and _state(W, e.get('angehalten')) != 'on', {'_vf': 'Attrappe', 'angehalten': _state(W, e.get('angehalten'))}

    def stop_bedingung(self, e, w, W, t):
        return _state(W, e['zeuge_stopp']) == 'on', dict({'stop_netz': False}, **((((W.get(e['zeuge_stopp']) or {}).get('attributes') or {}).get('teile')) or {}))   # PROBE_WP_STOPP_V1: Teile aus dem Test

    def stop_freigabe(self, e, w, W, t, stop_an):
        self.aufrufe.append(('freigabe', stop_an))
        return _state(W, e['zeuge_freigabe']) == 'on', {'stop_an': stop_an}


class _HaWp(HaAttrappe):
    """HA-Attrappe mit Ereignissen in der Zeit: die ISG folgt dem Kontakt (an -> '4' nach isg_ein s, aus -> '1' nach isg_aus s; None = klemmt)"""

    def __init__(self, t):
        HaAttrappe.__init__(self, t)
        self.ereig, self.isg_ein, self.isg_aus = [], 40.0, 30.0

    def plane(self, nach_s, eid, state, **attr):
        self.ereig.append((self.t + nach_s, eid, str(state), attr or None))

    def _anwenden(self):
        for x in sorted([x for x in self.ereig if x[0] <= self.t], key=lambda y: y[0]):
            self.ereig.remove(x)
            alt = self.z.get(x[1])
            if alt is None or alt['state'] != x[2] or x[3]:
                self.z[x[1]] = {'state': x[2], 'attributes': dict(x[3] or (alt or {}).get('attributes') or {}),
                                'lc': x[0] if (alt is None or alt['state'] != x[2]) else alt['lc'], 'lu': x[0]}

    def uhr(self):
        self._anwenden()
        return self.t

    def schlaf(self, s):
        self.t += s
        self._anwenden()

    def bis(self, t):
        self.t = max(self.t, t)
        self._anwenden()

    def dienst(self, domain, dienst, daten):
        r = HaAttrappe.dienst(self, domain, dienst, daten)
        if daten.get('entity_id') == _WPK:
            d_ = self.isg_ein if dienst == 'turn_on' else self.isg_aus
            if d_ is not None:
                self.ereig = [x for x in self.ereig if x[1] != _WPISG]
                self.plane(d_, _WPISG, '4' if dienst == 'turn_on' else '1')
        return r


def _selbsttest_wp(chk, D, tmp, mo):
    G = _wp_testgeraet(D)
    PROF = _wp_testprofil()
    T1 = T0.timestamp() + 60.0   # 12:01 -- keine Heartbeat-Minute
    welten = []

    class Anl(object):
        def stellweg(self, n):
            return {'name': n, 'platz': 'waermepumpe', 'steller': 'ha_profil', 'normal': {'wort': 'normal', 'zusatz': {}, 'text': 'n'},
                    'schutz': [{'name': 'stopp_bei_netzbezug', 'text': 'x'}, {'name': 'mindestlauf', 'text': 'x'}, {'name': 'totmann_schalter', 'text': 'x'}]}

        def nicht_scharf(self):
            return {}

    def scharf(wert=True):
        rahmen.atomar(os.path.join(mo, 'scharf.json'), {'fassung': rahmen.SCHARF_FASSUNG, 'stellwege': {'sg_ready': {'scharf': wert, 'seit': rahmen.iso(T0), 'von': 'T'}}})

    def motor(h, alter_s=0.0):
        os.makedirs(os.path.join(mo, 'lauf'), exist_ok=True)
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'status': 'OK', 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t - alter_s, dt.timezone.utc))})

    def welt(t=None, **k):
        scharf()
        t = T1 if t is None else t
        h = _HaWp(t)
        S = h.setze
        an = k.get('kontakt', 'off')
        S(_WPK, an, lc=t - k.get('kontakt_seit', 7200))
        S(_WPISG, k.get('isg', '4' if an == 'on' else '1'), lc=t - 7200)
        S(_WPVD, k.get('vd', 'off'), lc=t - k.get('vd_seit', 7200))
        S('input_boolean.test_wp_aktiv', k.get('aktiv', 'on'), lc=t - 7200)
        S('sensor.test_wp_puffer', k.get('puffer', 5.0))
        S('input_number.test_wp_p_start', 8.0)
        S('input_number.test_wp_p_stopp', 12.0)
        S('input_number.test_wp_reserve', 15.0)
        S('input_number.test_wp_min_lauf', 45.0)
        S('input_number.test_wp_kap', k.get('kap', 20.0))   # PROBE_AKKU_START_V3: 20 kWh, 1,9 kW x 45 min = 1,425 kWh -> 7,1 % ueber der Reserve
        S('sensor.test_wp_soc', k.get('soc', 60.0))
        S('sensor.test_wp_entlade', k.get('entlade', 0.0))
        S('sun.test', 'above_horizon', elevation=k.get('sonne', 15.0))
        S('sensor.test_wp_plan', 'OK', stand=rahmen.iso(dt.datetime.fromtimestamp(t - (60 if k.get('plan', True) else 3600), dt.timezone.utc)), status='OK', wp_freigabe='an',
          **({'decke_kwh': k['decke']} if 'decke' in k else {}))   # DECKE_EINE_V1: die Decke des Plans nur, wo der Fall sie setzt
        S('sensor.test_wp_rl', k.get('rl', 40.0))
        S('sensor.test_wp_zi', k.get('zi', 45.0))
        S('sensor.test_wp_un', k.get('un', 45.0))
        for e_, v_ in (('binary_sensor.test_wp_s', k.get('s', 'off')), ('binary_sensor.test_wp_p', k.get('p', 'off')), ('binary_sensor.test_wp_f', k.get('f', 'off')),
                       ('binary_sensor.test_wp_angehalten', k.get('angehalten', 'off'))):
            S(e_, v_, lc=t)
        lauf_w = an == 'on' and k.get('param_lauf', True)
        for e_, v_ in ((_WPST, 3.0 if lauf_w else 1.0), (_WPKH, 30.0 if lauf_w else 5.0), (_WPKW, 10.0), (_WPEC, 10.0)):
            S(e_, k.get('par', {}).get(e_, v_))
        S(_WPBA, 'program')
        for e_ in (_WPZH, _WPZW, _WPZC):
            S(e_, '0')
        for e_ in _WPFA:
            S(e_, k.get('bad', 'off'))
        for a in G['ha_regel']:
            S(a, 'off')
        o = tempfile.mkdtemp(dir=tmp)
        os.makedirs(os.path.join(o, 'sg_ready'))
        open(os.path.join(o, 'sg_ready', rahmen.MARKER), 'w').close()
        tl = WpTeil(h, G, 'sg_ready', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr)
        tl.regel, tl.profil_fest = _WpRegelAttrappe(), PROF
        welten.append(h)
        return h, o, tl

    def lauf(h, o, tl, scharf_=True, rueckzug=True, g=None):
        motor(h)
        return geraet_lauf(g or G, h, scharf_, o, os.path.join(o, 'keine.json'), dt.datetime.fromtimestamp(h.t, dt.timezone.utc), Anl(), [g or G], tl, rueckzug)

    def minute(h, m):
        h.bis(T1 + 60.0 * m)

    def kan(o):
        return rahmen.json_lesen(os.path.join(o, 'sg_ready', 'kanal.json'))[0] or {}

    def zst(o):
        return (rahmen.json_lesen(os.path.join(o, 'sg_ready', 'zustand.json'))[0] or {}).get('g_wp') or {}

    def L(h, ab=0):
        r = []
        for x in h.log[ab:]:
            dd = json.loads(x[3])
            r.append((round(x[0] - T1, 1), '%s.%s' % (x[1], x[2]), dd.get('entity_id'), dd.get('value', dd.get('option'))))
        return r

    def dn(h, ab=0):
        return [(x[1], x[2], x[3]) for x in L(h, ab)]
    # --- ist_wp / PROFIL_SPERRE_V1 bleibt sonst
    g_x = copy.deepcopy(G)
    g_x['ziel']['regel'] = 'unbekannt_v9'
    chk('V3 ist_wp: Profil + speicher + Regel stiebel_wpm_sg4_v1 -> WP; unbekannte Regel, ohne Regel, ohne Profil, andere Art -> nicht',
        ist_wp(G) and not ist_wp(g_x) and not ist_wp(_geraet(D, 'waermepumpe')) and not ist_wp(dict(G, schalten=dict(G['schalten'], profil=None)))
        and not ist_wp(dict(G, ziel=dict(G['ziel'], art='temperatur_halten'))))
    h, o, _tl = welt(s='on')
    hx = HaAttrappe(T1)
    hx.z = h.z
    e = geraet_lauf(g_x, hx, True, o, os.path.join(o, 'keine.json'), dt.datetime.fromtimestamp(T1, dt.timezone.utc), Anl(), [g_x], None, True)
    chk('V3 PROFIL_SPERRE_V1 bleibt fuer ein Profil-Geraet mit unbekannter Regel: STOPP, nichts gesendet (%s)' % e['status'][:60], hx.log == [] and 'Profil' in e['status'])
    chk('V3 teil_neu: WP -> WpTeil, Luefter -> GeraetTeil', isinstance(teil_neu(h, G, 'sg_ready'), WpTeil) and type(teil_neu(h, _geraet(D, 'luefter'), 'ding_luefter')) is GeraetTeil)
    # --- Start mit frischem Plan (GRENZSTART_V1 30 s) und Folge ein ueber Laeufe
    h, o, tl = welt(s='on')
    e = lauf(h, o, tl)
    chk('S1 Start: Startbedingung eben an (0 s) -> noch kein Start (%s)' % e.get('grund'), h.log == [] and e['status'].startswith('OK'))
    minute(h, 1)
    e = lauf(h, o, tl)
    k = kan(o)
    chk('S2 Start nach 60 s mit frischem Plan: Lastabwurf uebersprungen, SG4 an, wartet auf ISG 4 (%s)' % dn(h),
        dn(h) == [('switch.turn_on', _WPK, None)] and (k.get('folge') or {}).get('art') == 'ein' and (k.get('folge') or {}).get('schritt') == 2
        and (k.get('folge') or {}).get('warte_bis'))
    chk('S3 Kanal: stellt_hier {Kontakt: on} (App startete), formel mit Teilen, profil, ablauf (Totmann) (%s)' % k.get('stellt_hier'),
        k.get('stellt_hier') == {_WPK: 'on'} and (k.get('formel') or {}).get('start', {}).get('teile', {}).get('_vf') == 'Attrappe' and k.get('profil') == 'stiebel_wpm_sg4'
        and (k.get('satz_werte') or {}).get('input_number.test_wp_min_lauf', {}).get('state') is not None   # SATZ_WERT_V1
        and k.get('ablauf') and k['status'].startswith('OK'))
    minute(h, 2)
    e = lauf(h, o, tl)
    chk('S4 naechster Lauf: ISG 4 bestaetigt, Parameter Lauf mit je 5 s Abstand; ECO-WW passt nicht mehr ins Budget (%s)' % L(h),
        L(h)[1:] == [(125.0, 'number.set_value', _WPST, 3), (130.0, 'number.set_value', _WPKH, 30), (135.0, 'number.set_value', _WPKW, 10)])
    minute(h, 3)
    e = lauf(h, o, tl)
    chk('S5 Folge ueber Laeufe: ECO-WW im naechsten Lauf, Folge fertig (%s)' % L(h)[4:], L(h)[4:] == [(180.0, 'number.set_value', _WPEC, 10)] and not zst(o).get('folge')
        and zst(o).get('lauf', {}).get('unser') is True)
    chk('S6 nie persistent_notification an HA, Meldungen nur im Kanal', not any(x[1] == 'persistent_notification' for x in h.log))
    # --- Start ohne Plan: 7 min
    h, o, tl = welt(s='on', plan=False)
    for m_ in range(0, 7):
        minute(h, m_)
        lauf(h, o, tl)
    chk('S7 ohne frischen Plan: nach 6 min noch kein Start', h.log == [])
    minute(h, 7)
    lauf(h, o, tl)
    chk('S8 ohne frischen Plan: Start nach 7 min (%s)' % dn(h), dn(h)[:1] == [('switch.turn_on', _WPK, None)])
    # --- Mindestpause 30 min (HA 25), Puffer, Manager
    h, o, tl = welt(s='on', vd_seit=26 * 60)
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)
    chk('S9 Verdichter aus seit 27 min: kein Start (Mindestpause 30 min, Entscheidung 12.12.)', h.log == [])
    minute(h, 4)
    lauf(h, o, tl)
    chk('S10 Verdichter aus seit 30 min: Start (%s)' % dn(h), dn(h)[:1] == [('switch.turn_on', _WPK, None)])
    for txt, kw in (('Puffer gleich der Startschwelle', {'puffer': 8.0}), ('Puffer unlesbar', {'puffer': 'unavailable'}), ('Manager aus', {'aktiv': 'off'}),
                    ('WP angehalten (Formel)', {'angehalten': 'on'})):
        h, o, tl = welt(s='on', **kw)
        lauf(h, o, tl)
        minute(h, 1)
        e = lauf(h, o, tl)
        chk('S11 %s -> kein Start (%s)' % (txt, str(e.get('grund'))[:60]), h.log == [])
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    minute(h, 1)
    motor(h, 2000.0)
    e = geraet_lauf(G, h, True, o, os.path.join(o, 'keine.json'), dt.datetime.fromtimestamp(h.t, dt.timezone.utc), Anl(), [G], tl, True)
    chk('S12 Motor-Stopp: nur harmlos -> kein Start (%s)' % str(e.get('grund'))[:70], h.log == [] and 'harmlos' in str(e.get('grund')))
    G2_ = json.loads(json.dumps(G))   # S12c (Zweitpruefer Paket 8 SOLL 3): ohne schutz.pause_min gilt WP_PAUSE_MIN 30 (Entscheidung 12.12.), mit gewinnt der Wert
    (G2_.get('schutz') or {}).pop('pause_min', None)
    e_p = entscheide_wp(G2_, {}, {}, T1, regel=_WpRegelAttrappe())
    G3_ = json.loads(json.dumps(G)); G3_.setdefault('schutz', {})['pause_min'] = 7
    e_q = entscheide_wp(G3_, {}, {}, T1, regel=_WpRegelAttrappe())
    chk('S12c Pause: ohne schutz.pause_min 30 min, mit 7 -> 7 (%s, %s)' % (e_p['teile'].get('pause_min'), e_q['teile'].get('pause_min')),
        e_p['teile'].get('pause_min') == 30.0 and e_q['teile'].get('pause_min') == 7)
    zs_ = G['ziel']['e']['zeuge_start']   # S12d START_LUECKE_V1: nach > 180 s ohne Lauf beginnt die Entprellung neu, sonst laeuft sie weiter
    W_ = {zs_: {'entity_id': zs_, 'state': 'on', 'attributes': {}}}
    for txt_, lt_, soll_ in (('Luecke 300 s', T1 - 300.0, T1), ('Lauf vor 60 s', T1 - 60.0, T1 - 600.0)):
        e_l = entscheide_wp(G, W_, {'g_wp': {'start_an': True, 'start_seit': T1 - 600.0, 'lauf_t': lt_}}, T1, regel=_WpRegelAttrappe())
        chk('S12d %s -> start_seit %s (%s)' % (txt_, 'neu' if soll_ == T1 else 'bleibt', e_l['zustand'].get('start_seit')), e_l['zustand'].get('start_seit') == soll_)
    h, o, tl = welt(kontakt='on')   # S12b (Zweitpruefer Paket 8 SOLL 3): Heartbeat A bei Motor-Stopp nur harmlos (kein halten_ein, kein Totmann)
    lauf(h, o, tl)
    a0 = len(h.log)
    minute(h, 4)
    motor(h, 2000.0)
    e = geraet_lauf(G, h, True, o, os.path.join(o, 'keine.json'), dt.datetime.fromtimestamp(h.t, dt.timezone.utc), Anl(), [G], tl, True)
    chk('S12b Motor-Stopp an der 5-min-Marke bei laufender WP: Heartbeat A nur harmlos (%s; %s)' % (dn(h, a0), str(e.get('grund'))[:70]),
        dn(h, a0) == [] and 'harmlos' in str(e.get('grund')) and not zst(o).get('totmann_bis'))
    # --- DECKE_EINE_V1: die Decke des frischen Plans (attr decke_kwh), hoechstens die Einstellung (12); ohne frischen Plan die Einstellung
    global WP_DECKE_EINE
    decke_alt_ = WP_DECKE_EINE   # DECKE_RATSCHE_V1: der Schalter steht aus; der Zweig an bleibt geprueft
    WP_DECKE_EINE = True
    for txt_, kw_, soll_ in (('Plan 10,5 < Einstellung 12, Puffer 11', {'decke': 10.5, 'puffer': 11.0}, True),
                             ('Plan 10,5, Plan nicht frisch, Puffer 11', {'decke': 10.5, 'puffer': 11.0, 'plan': False}, False),
                             ('Plan 15 > Einstellung 12, Puffer 13', {'decke': 15.0, 'puffer': 13.0}, True),
                             ('Plan 15 > Einstellung 12, Puffer 11', {'decke': 15.0, 'puffer': 11.0}, False),
                             ('Plan decke 0 (keine Zahl), Puffer 11', {'decke': 0, 'puffer': 11.0}, False),
                             ('Plan decke Text, Puffer 11', {'decke': 'abc', 'puffer': 11.0}, False)):
        h, o, tl = welt(kontakt='on', **kw_)
        lauf(h, o, tl)
        minute(h, 1)
        lauf(h, o, tl)
        chk('D1 DECKE_EINE_V1 %s -> %s (%s)' % (txt_, 'Stopp hart' if soll_ else 'kein Stopp', dn(h)[:2]),
            (dn(h)[:2] == [('switch.turn_off', _WPK, None), ('counter.increment', _WPZH, None)]) if soll_ else h.log == [])
    h, o, tl = welt(kontakt='on', decke=10.5, puffer=11.0)
    WP_DECKE_EINE = False
    try:
        lauf(h, o, tl)
        minute(h, 1)
        lauf(h, o, tl)
    finally:
        WP_DECKE_EINE = True
    chk('D2 Schalter WP_DECKE_EINE aus: nur die Einstellung 12 -> Puffer 11 kein Stopp (%s)' % dn(h), h.log == [])
    h, o, tl = welt(kontakt='on', decke=10.5, puffer=11.0, plan=False)
    lauf(h, o, tl)
    e_d = entscheide_wp(G, tl._werte, {}, h.t, regel=_WpRegelAttrappe())
    h2_, o2_, tl2_ = welt(kontakt='on', decke=10.5, puffer=11.0)
    lauf(h2_, o2_, tl2_)
    e_d2 = entscheide_wp(G, tl2_._werte, {}, h2_.t, regel=_WpRegelAttrappe())
    chk('D3 teile.decke_quelle/puffer_stopp: ohne frischen Plan Einstellung 12, mit Plan 10,5 (%s %s; %s %s)' % (
        e_d['teile'].get('decke_quelle'), e_d['teile'].get('puffer_stopp'), e_d2['teile'].get('decke_quelle'), e_d2['teile'].get('puffer_stopp')),
        str(e_d['teile'].get('decke_quelle')).startswith('Einstellung (kein frischer Plan)') and e_d['teile'].get('puffer_stopp') == 12.0
        and str(e_d2['teile'].get('decke_quelle')).startswith('Plan 10.5') and e_d2['teile'].get('puffer_stopp') == 10.5)
    h, o, tl = welt(s='on', decke=6.5, puffer=7.0)
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)
    chk('D4 kein Start ueber der Decke des Plans (Puffer 7 < Start 8, aber > Decke 6,5) (%s)' % dn(h), h.log == [])
    h, o, tl = welt(s='on', decke=7.5, puffer=7.0)
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)
    chk('D5 Start unter der Decke des Plans (Puffer 7 < Decke 7,5 < Start 8) (%s)' % dn(h)[:1], dn(h)[:1] == [('switch.turn_on', _WPK, None)])
    WP_DECKE_EINE = decke_alt_
    h, o, tl = welt(kontakt='on', decke=10.5, puffer=11.0)
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)
    chk('D9 DECKE_ZENSIERT_V1 Schalter steht an: Plan-Decke 10,5 < Puffer 11 < Einstellung 12 -> Stopp hart an der Decke des Plans (%s)' % dn(h)[:2],
        WP_DECKE_EINE is True and dn(h)[:2] == [('switch.turn_off', _WPK, None), ('counter.increment', _WPZH, None)])
    # --- Stopp hart Puffer / Akku, nur bei Kontakt an, Zaehler je Grund, Folge aus ueber Laeufe
    h, o, tl = welt(kontakt='on', puffer=13.0)
    lauf(h, o, tl)
    chk('T1 Puffer ueber der Decke eben erst: kein Stopp', h.log == [])
    minute(h, 1)
    e = lauf(h, o, tl)
    chk('T2 Puffer ueber der Decke seit 1 min: Stopp hart -- SG4 aus, Zaehler hart, wartet auf ISG 1 (%s)' % dn(h),
        dn(h) == [('switch.turn_off', _WPK, None), ('counter.increment', _WPZH, None)] and (zst(o).get('folge') or {}).get('art') == 'aus')
    minute(h, 2)
    lauf(h, o, tl)
    chk('T3 Folge aus: ISG 1 bestaetigt, Parameter Ruhe in Reihenfolge des Profils (%s)' % dn(h)[2:],
        dn(h)[2:] == [('number.set_value', _WPST, 1), ('number.set_value', _WPKH, 5), ('number.set_value', _WPKW, 10)])
    minute(h, 3)
    lauf(h, o, tl)
    chk('T4 Folge aus fertig: ... Betriebsart program, ECO-WW 10; Zaehler hart 1, weich 0 (%s)' % dn(h)[4:],
        dn(h)[5:] == [('select.select_option', _WPBA, 'program'), ('number.set_value', _WPEC, 10)] and h.z[_WPZH]['state'] == '1' and h.z[_WPZW]['state'] == '0' and not zst(o).get('folge'))
    h, o, tl = welt(kontakt='off', puffer=13.0)
    for m_ in range(0, 3):
        minute(h, m_)
        lauf(h, o, tl)
    chk('T5 Stopp nur bei Kontakt an: Puffer hoch, Kontakt aus -> nichts', h.log == [])
    for txt, kw, soll in (('SoC unter Reserve und Entladung', {'soc': 10.0, 'entlade': 500.0}, True), ('Entladung unlesbar (Quelle tot, Z124)', {'soc': 10.0, 'entlade': 'unavailable'}, True),
                          ('SoC unlesbar, keine Entladung', {'soc': 'unknown', 'entlade': 0.0}, False),
                          ('SoC unlesbar und Entladung (Quelle tot gilt als leer, Zweitpruefer Paket 8)', {'soc': 'unknown', 'entlade': 500.0}, True)):
        h, o, tl = welt(kontakt='on', **kw)
        lauf(h, o, tl)
        a0 = len(h.log)
        minute(h, 1)
        lauf(h, o, tl)
        chk('T6 Akku: %s -> %s (%s)' % (txt, 'Stopp hart nach 30 s' if soll else 'kein Stopp', dn(h)), a0 == 0 and (dn(h)[:2] == [('switch.turn_off', _WPK, None), ('counter.increment', _WPZH, None)]) == soll
            and (soll or h.log == []))
    # --- Stopp weich Tag/Nacht
    h, o, tl = welt(kontakt='on', f='on', sonne=15.0)
    for m_ in range(0, 15):
        minute(h, m_)
        lauf(h, o, tl)
    chk('T7 weich Tag: Freigabe an seit 14 min -> kein Stopp (nur Heartbeat-Totmann) (%s)' % sorted(set(dn(h))), all(x == ('switch.turn_on', _WPK, None) for x in dn(h)))
    a0 = len(h.log)
    minute(h, 15)
    lauf(h, o, tl)
    chk('T8 weich Tag: nach 15 min Stopp weich, Zaehler weich (%s)' % dn(h, a0), dn(h, a0)[:2] == [('switch.turn_off', _WPK, None), ('counter.increment', _WPZW, None)])
    h, o, tl = welt(kontakt='on', f='on', sonne=5.0)
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)
    chk('T9 weich Nacht: nach 1 min noch nicht', h.log == [])
    minute(h, 2)
    lauf(h, o, tl)
    chk('T10 weich Nacht (Sonne < 10 Grad): nach 2 min Stopp weich (%s)' % dn(h), dn(h)[:2] == [('switch.turn_off', _WPK, None), ('counter.increment', _WPZW, None)])
    # --- Stopp satt
    for txt, kw, soll, spaeter in (('erfuellt (Ruecklauf = Ziel - 3)', {'rl': 42.0, 'zi': 45.0, 'un': 40.0}, True, None),
                                   ('Fuehler unlesbar = satt', {'rl': 'unavailable', 'zi': 45.0, 'un': 40.0}, True, None),
                                   ('nicht erfuellt, kein zweiter Versuch', {'rl': 30.0, 'zi': 45.0, 'un': 40.0}, False, 44.0)):
        h, o, tl = welt(kontakt='on', vd='on', vd_seit=600, **kw)
        lauf(h, o, tl)
        h.plane(60.0, _WPVD, 'off')
        for m_ in range(1, 6):
            minute(h, m_)
            lauf(h, o, tl)
        a0 = len(h.log)
        minute(h, 6)
        lauf(h, o, tl)
        st_ = [x for x in dn(h) if x[0] != 'switch.turn_on']   # 12:05 haelt Heartbeat A den Lauf (turn_on)
        ok_ = (st_[:2] == [('switch.turn_off', _WPK, None), ('counter.increment', _WPZW, None)]) == soll and not any(x[0] != 'switch.turn_on' for x in dn(h)[:a0])
        if spaeter is not None:
            h.setze('sensor.test_wp_rl', spaeter)
            for m_ in (7, 8):
                minute(h, m_)
                lauf(h, o, tl)
            ok_ = ok_ and not any(x[0] == 'switch.turn_off' for x in dn(h))
        chk('T11 satt %s (%s)' % (txt, dn(h)), ok_)
    # --- Stopp unterbricht die Folge ein; ein Start nie die Folge aus
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)
    h.setze('sensor.test_wp_soc', 10.0)
    h.setze('sensor.test_wp_entlade', 800.0)
    minute(h, 1.5)
    minute(h, 2)
    lauf(h, o, tl)   # akku_hart_seit gesetzt; die Folge ein bestaetigt und stellt weiter
    minute(h, 3)
    lauf(h, o, tl)
    chk('T12 Stopp hart unterbricht die laufende Folge ein (mode restart) (%s)' % dn(h),
        ('switch.turn_off', _WPK, None) in dn(h) and ('counter.increment', _WPZH, None) in dn(h) and dn(h).index(('switch.turn_off', _WPK, None)) > 0)
    for blind_, entl_, soll_ in ((True, 800.0, False), (True, 'unavailable', False), (False, 800.0, True)):   # AKKU_BLIND_V1: Ladestand fehlt; weiss es der Plan, kein harter Stopp
        h, o, tl = welt(kontakt='on')
        h.setze('sensor.test_wp_soc', 'unavailable')
        h.setze('sensor.test_wp_entlade', entl_)
        z_ = 'binary_sensor.test_wp_p'
        h.setze(z_, 'off', teile={'akku_blind': True} if blind_ else {})
        for m_ in (0.5, 1, 1.5, 2, 3):
            minute(h, m_)
            lauf(h, o, tl)
        chk('T12b ohne Ladestand, Entladung %s, der Plan weiss es %s: Stopp hart %s (%s)' % (entl_, blind_, soll_, dn(h)), (('switch.turn_off', _WPK, None) in dn(h)) is soll_)
    h, o, tl = welt(kontakt='on', puffer=13.0)
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)   # Folge aus beginnt, wartet auf ISG 1
    h.setze('sensor.test_wp_puffer', 5.0)
    h.setze('binary_sensor.test_wp_s', 'on')
    h.isg_aus = None
    h.ereig = []
    for m_ in (2, 3):
        minute(h, m_)
        lauf(h, o, tl)
    chk('T13 Start unterbricht nie die Folge aus (Startbedingung an, Folge aus wartet auf ISG 1) (%s)' % dn(h)[2:], ('switch.turn_on', _WPK, None) not in dn(h)
        and (zst(o).get('folge') or {}).get('art') == 'aus')
    # --- ISG bestaetigt nicht: Meldung im Kanal, SG4 aus, Abbruch
    h, o, tl = welt(s='on')
    h.isg_ein = None
    h.setze(_WPISG, '2')
    lauf(h, o, tl)
    for m_ in (1, 2, 3):
        minute(h, m_)
        e = lauf(h, o, tl)
    k = kan(o)
    chk('T14 ISG bestaetigt SG4 nicht in 120 s: SG4 aus, Folge abgebrochen, Status FEHLER, Meldung im Kanal mit Ist-Wert (%s / %s)' % (dn(h), str(k.get('meldung'))[:90]),
        dn(h) == [('switch.turn_on', _WPK, None), ('switch.turn_off', _WPK, None)] and e['status'].startswith('FEHLER') and 'Ist: 2' in str((k.get('meldung') or {}).get('text'))
        and not zst(o).get('folge') and L(h)[1][0] == 180.0)
    # --- Heartbeat: Minute % 5, einmal je Minute, B/A/Totmann/C
    h, o, tl = welt(t=T0.timestamp() + 240.0, par={_WPST: 3.0})
    e = lauf(h, o, tl)
    chk('H1 Heartbeat nicht an 12:04', h.log == [])
    h.bis(T0.timestamp() + 300.0)
    e = lauf(h, o, tl)
    chk('H2 Heartbeat B an 12:05: Kontakt aus -> Ruhe-Parameter nur wo abweichend (Steigung 1) (%s)' % dn(h), dn(h) == [('number.set_value', _WPST, 1)])
    h, o, tl = welt(t=T0.timestamp() + 300.0, kontakt='on', f='on')
    lauf(h, o, tl)
    h.schlaf(20)
    lauf(h, o, tl)
    chk('H3 Totmann: Kontakt an, Manager an, Freigabe an -> turn_on, einmal je Minute (%s)' % dn(h), dn(h) == [('switch.turn_on', _WPK, None)])
    h, o, tl = welt(t=T0.timestamp() + 300.0, kontakt='on', par={_WPST: 1.0}, kontakt_seit=600)
    h.setze(_WPISG, '2')
    lauf(h, o, tl)
    k = kan(o)
    chk('H4 Heartbeat A: Freigabe aus -> SG4 an, Steigung 3; Meldung ISG nicht 4 seit 3 min im Kanal (%s)' % dn(h),
        dn(h) == [('switch.turn_on', _WPK, None), ('number.set_value', _WPST, 3)] and 'statt 4' in str((k.get('meldung') or {}).get('text')))
    h, o, tl = welt(t=T0.timestamp() + 270.0, kontakt='on')
    lauf(h, o, tl)
    h.setze('sensor.test_wp_puffer', 13.0)
    h.bis(T0.timestamp() + 300.0)
    lauf(h, o, tl)
    k = kan(o)
    chk('H5 Heartbeat C: Puffer ueber der Decke (noch keine 60 s) -> SG4 aus, Zaehler heartbeat, Meldung Zweig C im Kanal (%s)' % dn(h),
        dn(h) == [('switch.turn_off', _WPK, None), ('counter.increment', _WPZC, None)] and 'Zweig C' in str((k.get('meldung') or {}).get('text'))
        and 'Puffer 13.0 kWh ueber Decke 12' in str((k.get('meldung') or {}).get('text')))
    h, o, tl = welt(t=T0.timestamp() + 270.0, kontakt='on', f='on')
    lauf(h, o, tl)
    h.setze('sensor.test_wp_puffer', 13.0)
    h.bis(T0.timestamp() + 300.0)
    lauf(h, o, tl)
    chk('H6 Totmann und Zweig C in einem Heartbeat (wie HA: erst turn_on, dann C) (%s)' % dn(h),
        dn(h) == [('switch.turn_on', _WPK, None), ('switch.turn_off', _WPK, None), ('counter.increment', _WPZC, None)])
    h, o, tl = welt(t=T0.timestamp() - 1200.0, kontakt='on', f='on', sonne=15.0)
    for m_ in range(0, 21):   # Sonne wechselt je Minute ueber/unter 10 Grad: kein weicher Stopp, die Freigabe bleibt an
        h.setze('sun.test', 'above_horizon', elevation=15.0 if m_ % 2 == 0 else 5.0)
        h.bis(T0.timestamp() - 1200.0 + 60.0 * m_)
        lauf(h, o, tl)
    chk('H7 Heartbeat C: Freigabe an seit 20 min, die Regel hat nicht gestoppt -> Totmann, SG4 aus, Zaehler heartbeat (%s)' % sorted(set(dn(h))),
        dn(h)[-3:] == [('switch.turn_on', _WPK, None), ('switch.turn_off', _WPK, None), ('counter.increment', _WPZC, None)]
        and all(x == ('switch.turn_on', _WPK, None) for x in dn(h)[:-3]) and 'Freigabe seit 20 min' in str((kan(o).get('meldung') or {}).get('text')))
    h, o, tl = welt(kontakt='on')
    lauf(h, o, tl)
    h.setze('input_boolean.test_wp_aktiv', 'off')
    minute(h, 1)
    lauf(h, o, tl)
    chk('H8 WP Manager aus bei laufender WP: Zweig C sofort (keine 5-min-Marke) (%s)' % dn(h), dn(h) == [('switch.turn_off', _WPK, None), ('counter.increment', _WPZC, None)])
    # --- Uebergangstabelle par. 3.4
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)   # Folge ein liegt
    h.setze(G['ha_regel'][1], 'on')
    minute(h, 2)
    e = lauf(h, o, tl)
    k = kan(o)
    chk('U1 FREMD (eine HA-Regel an): nichts geschrieben, Folge und Lauf vergessen, stellt_hier leer, Status FREMD wuerde (%s)' % e['status'][:70],
        dn(h) == [('switch.turn_on', _WPK, None)] and not zst(o).get('folge') and not zst(o).get('lauf') and k.get('stellt_hier') == {}
        and e['status'].startswith('FREMD: HA-Regel') and 'wuerde' in e['status'] and 'FEHLER' not in e['status']
        and all(isinstance((k.get('formel') or {}).get(x_, {}).get('an'), bool) for x_ in ('start', 'stop', 'freigabe'))
        and isinstance(k.get('zeuge'), dict) and None not in ((k.get('zeuge') or {}).get('neu') or {None: None}).values())
    # U1c FREMD_GRUND_V1 (Paket 9b): im Schatten wirft die Regel (13.12.: ImportError in der App) -> der Status nennt den Fehler, nichts geschrieben
    hc_, oc_, tc_ = welt(s='on')
    lauf(hc_, oc_, tc_)
    hc_.setze(G['ha_regel'][0], 'on')
    tc_.regel = _WpRegelAttrappe(kaputt=True)
    minute(hc_, 1)
    n_c = len(hc_.log)
    ec_ = lauf(hc_, oc_, tc_)
    kc_ = kan(oc_)
    chk('U1c FREMD und Regel wirft: Status FREMD ... wuerde nichts -- FEHLER Regel, Formel leer, Zeuge ohne Urteil, nichts geschrieben (%s)' % ec_['status'][:90],
        ec_['status'].startswith('FREMD: HA-Regel') and 'FEHLER Regel' in ec_['status'] and kc_.get('formel') is None
        and (kc_.get('zeuge') or {}).get('gleich') is None and len(hc_.log) == n_c)
    # U1b (Zweitpruefer Paket 8 SOLL 3): die HA-Regel geht MITTEN in der Folge an (nach dem Kontakt, vor den Parametern) -- kein weiterer Dienst
    hb_, ob_, tb_ = welt(s='on')
    hb_.isg_ein = 5.0
    lauf(hb_, ob_, tb_)
    minute(hb_, 1)
    hb_.nach_dienst = lambda eid, neu: hb_.setze(G['ha_regel'][0], 'on') if eid == _WPK and neu == 'on' else None
    try:
        e1b = lauf(hb_, ob_, tb_)
    finally:
        hb_.nach_dienst = None
    chk('U1b HA-Regel geht mitten in der Folge an: nach dem Kontakt kein Dienst mehr, Folge weg (%s; %s)' % (dn(hb_), str(e1b.get('status'))[:60]),
        dn(hb_) == [('switch.turn_on', _WPK, None)] and not zst(ob_).get('folge'))
    h.setze(_WPST, 1.0)
    h.setze(G['ha_regel'][1], 'off')
    h.bis(T0.timestamp() + 300.0)
    e = lauf(h, o, tl)
    k = kan(o)
    chk('U2 Uebernahme (HA-Regeln aus, Kontakt an): keine Folge ein, Lauf uebernommen (Mindestlauf ab last_changed), Heartbeat A setzt Parameter (%s)' % dn(h)[1:],
        zst(o).get('lauf', {}).get('wie') == 'uebernommen' and abs(zst(o)['lauf']['start'] - h.z[_WPK]['lc']) < 1.0 and k.get('stellt_hier') == {_WPK: 'on'}
        and dn(h)[1:] == [('switch.turn_on', _WPK, None), ('number.set_value', _WPST, 3), ('number.set_value', _WPKH, 30)])
    h, o, tl = welt(par={_WPKH: 30.0})
    h.setze(G['ha_regel'][0], 'on')
    lauf(h, o, tl)
    h.setze(G['ha_regel'][0], 'off')
    h.bis(T0.timestamp() + 300.0)
    lauf(h, o, tl)
    chk('U3 Uebernahme (Kontakt aus): Ruhe, Heartbeat B setzt die Ruhe-Parameter (%s)' % dn(h), dn(h) == [('number.set_value', _WPKH, 5)] and not zst(o).get('lauf'))
    h, o, tl = welt()
    lauf(h, o, tl)
    h.setze(_WPK, 'on')
    h.setze(_WPISG, '4')
    minute(h, 1)
    e = lauf(h, o, tl)
    k = kan(o)
    chk('U4 fremdes an: gilt als Lauf (ab last_changed), keine Handpause, stellt_hier leer (%s)' % e['status'][:50],
        zst(o).get('lauf', {}).get('wie') == 'fremd' and not e['status'].startswith('PAUSE') and k.get('stellt_hier') == {}
        and dn(h) == [('number.set_value', _WPST, 3), ('number.set_value', _WPKH, 30)])   # ISG_PRUEF_V1: die Lauf-Werte in der ersten Minute, sonst nichts
    h.setze('sensor.test_wp_puffer', 13.0)
    for m_ in (2, 3):
        minute(h, m_)
        lauf(h, o, tl)
    chk('U5 fremdes an: Stopp nach den Regeln (Stopp hart) (%s)' % dn(h), dn(h)[2:4] == [('switch.turn_off', _WPK, None), ('counter.increment', _WPZH, None)])   # ISG_PRUEF_V1: davor die zwei Lauf-Werte aus U4
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    for m_ in (1, 2, 3):
        minute(h, m_)
        lauf(h, o, tl)
    h.setze('binary_sensor.test_wp_s', 'off')
    h.setze(_WPK, 'off')   # Totmann des Shelly
    minute(h, 3.5)
    e = lauf(h, o, tl)
    a0 = len(h.log)
    chk('U6 fremdes aus (Shelly): gilt als Stopp, Lauf vergessen, Ruhe offen, keine Handpause (%s)' % e['status'][:50], not zst(o).get('lauf') and zst(o).get('ruhe_offen')
        and not e['status'].startswith('PAUSE'))
    minute(h, 4)
    lauf(h, o, tl)
    chk('U7 fremdes aus: Heartbeat B setzt die Ruhe-Parameter (%s)' % dn(h, a0), dn(h, a0)[:2] == [('number.set_value', _WPST, 1), ('number.set_value', _WPKH, 5)]
        and not zst(o).get('ruhe_offen'))
    # Rueckzug mit Karenz (Marker weg), eigener Lauf nach dem Mindestlauf
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    for m_ in (1, 2, 3):
        minute(h, m_)
        lauf(h, o, tl)
    h.setze('binary_sensor.test_wp_s', 'off')
    os.remove(os.path.join(o, 'sg_ready', rahmen.MARKER))
    minute(h, 50)
    a0 = len(h.log)
    e = lauf(h, o, tl)
    for m_ in (51, 52, 53, 54):
        minute(h, m_)
        lauf(h, o, tl)
    chk('U8 Rueckzug (Marker weg): 4 min Karenz -> nichts geschrieben (%s)' % e['status'][:60], dn(h, a0) == [] and e['status'].startswith('RUECKZUG wartet'))
    minute(h, 55)
    e = lauf(h, o, tl)
    chk('U9 Rueckzug nach 5 min: Folge aus (SG4 aus, ohne Stopp-Zaehler) (%s)' % dn(h, a0), dn(h, a0) == [('switch.turn_off', _WPK, None)] and e['status'].startswith('RUECKZUG')
        and (zst(o).get('folge') or {}).get('art') == 'aus')
    minute(h, 56)
    lauf(h, o, tl)
    chk('U10 Rueckzug: die Folge aus laeuft ohne scharf zu Ende (Ruhe-Parameter) (%s)' % dn(h, a0)[1:], dn(h, a0)[1:3] == [('number.set_value', _WPST, 1), ('number.set_value', _WPKH, 5)])
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)   # Folge ein liegt, wartet auf ISG 4
    os.remove(os.path.join(o, 'sg_ready', rahmen.MARKER))
    minute(h, 2)
    e = lauf(h, o, tl)
    chk('U10b darf nicht mehr stellen (Marker weg) mitten in der Folge ein: Folge verworfen, nichts weiter gesendet (%s)' % e['status'][:50],
        dn(h) == [('switch.turn_on', _WPK, None)] and not zst(o).get('folge') and zst(o).get('lauf', {}).get('unser') is True)
    # Rueckzug sofort (scharf.json Eintrag false), aber nach dem Mindestlauf; ohne eigenen Lauf nichts
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    for m_ in (1, 2, 3):
        minute(h, m_)
        lauf(h, o, tl)
    h.setze('binary_sensor.test_wp_s', 'off')
    minute(h, 10)
    a0 = len(h.log)
    scharf(False)
    motor(h)
    e = geraet_lauf(G, h, True, o, os.path.join(o, 'keine.json'), dt.datetime.fromtimestamp(h.t, dt.timezone.utc), Anl(), [G], tl, True)
    chk('U11 Rueckzug sofort (Eintrag false), Mindestlauf haelt noch -> nichts (%s)' % e.get('meldungen', [])[-1:], dn(h, a0) == [])
    h.bis(T1 + 60 * 48)
    motor(h)
    e = geraet_lauf(G, h, True, o, os.path.join(o, 'keine.json'), dt.datetime.fromtimestamp(h.t, dt.timezone.utc), Anl(), [G], tl, True)
    chk('U12 Rueckzug sofort nach dem Mindestlauf: Folge aus (%s)' % dn(h, a0), dn(h, a0)[:1] == [('switch.turn_off', _WPK, None)])
    scharf()
    h, o, tl = welt(kontakt='on')
    scharf(False)
    motor(h)
    e = geraet_lauf(G, h, True, o, os.path.join(o, 'keine.json'), dt.datetime.fromtimestamp(h.t, dt.timezone.utc), Anl(), [G], tl, True)
    chk('U13 Rueckzug ohne eigenen Lauf (fremdes an): nichts', h.log == [])
    scharf()
    # Not-Aus: sofort, ohne Mindestlauf
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    for m_ in (1, 2, 3):
        minute(h, m_)
        lauf(h, o, tl)
    a0 = len(h.log)
    rahmen.atomar(os.path.join(mo, 'not_aus.json'), {'fassung': rahmen.NOT_AUS_FASSUNG, 'seit': rahmen.iso(T0), 'von': 'T'})
    try:
        for m_ in (4, 6, 8, 10, 12):   # ueber RUECKZUG_KARENZ_S hinaus: auch der verzoegerte Rueckzug darf nicht kommen
            minute(h, m_)
            e = lauf(h, o, tl)
    finally:
        os.remove(os.path.join(mo, 'not_aus.json'))
    chk('U14 WP_NOT_AUS_V1: der Not-Aus der Akku-Steuerung trifft die WP nicht -- kein Stopp, kein Schreiben ausser dem Lauf (%s)' % dn(h, a0),
        ('switch.turn_off', _WPK, None) not in dn(h, a0) and not str(e.get('status')).startswith('FEHLER')
        and 'RUECKZUG' not in str(e.get('status')) and not any('RUECKZUG' in m for m in (e.get('meldungen') or [])))
    h, o, tl = welt(s='on')   # U14c: Marker weg (darf nicht stellen) UND Not-Aus -- fuer die WP gilt die Karenz trotzdem
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)
    os.remove(os.path.join(o, 'sg_ready', rahmen.MARKER))
    rahmen.atomar(os.path.join(mo, 'not_aus.json'), {'fassung': rahmen.NOT_AUS_FASSUNG, 'seit': rahmen.iso(T0), 'von': 'T'})
    try:
        minute(h, 2)
        e = lauf(h, o, tl)
    finally:
        os.remove(os.path.join(mo, 'not_aus.json'))
        open(os.path.join(o, 'sg_ready', rahmen.MARKER), 'w').close()
    chk('U14c WP_NOT_AUS_V1: Marker weg + Not-Aus -> Rueckzug wartet die Karenz ab (%s)' % e.get('status'),
        'RUECKZUG wartet' in str(e.get('status')) or any('RUECKZUG wartet' in m for m in (e.get('meldungen') or [])))
    # NUR_ZEIGEN_V1: hier laesst die App auch die Waermepumpe los -- der eigene Lauf endet nach dem Mindestlauf, ein neuer beginnt nicht
    nz_ = {'fassung': rahmen.NOT_AUS_FASSUNG, 'seit': rahmen.iso(T0), 'von': 'T', 'art': rahmen.NUR_ZEIGEN}
    h, o, tl = welt(s='on')
    rahmen.atomar(os.path.join(mo, 'not_aus.json'), nz_)
    try:
        for m_ in (0, 1, 2, 12):
            minute(h, m_)
            e = lauf(h, o, tl)
        chk('U14d nur zeigen: kein Start (%s)' % e.get('status'), ('switch.turn_on', _WPK, None) not in dn(h) and 'nur zeigen' in str(e))
        os.remove(os.path.join(mo, 'not_aus.json'))
        for m_ in (13, 14, 15):
            minute(h, m_)
            lauf(h, o, tl)
        chk('U14d danach startet sie wieder nach Plan', ('switch.turn_on', _WPK, None) in dn(h))
        a0 = len(h.log)
        rahmen.atomar(os.path.join(mo, 'not_aus.json'), nz_)
        minute(h, 20)
        lauf(h, o, tl)
        chk('U14d nur zeigen im Lauf: Mindestlauf haelt', ('switch.turn_off', _WPK, None) not in dn(h, a0))
        for m_ in (70, 71, 72):
            minute(h, m_)
            lauf(h, o, tl)
        chk('U14d nur zeigen: der eigene Lauf endet nach dem Mindestlauf (%s)' % dn(h, a0)[:2], ('switch.turn_off', _WPK, None) in dn(h, a0))
    finally:
        if os.path.exists(os.path.join(mo, 'not_aus.json')):
            os.remove(os.path.join(mo, 'not_aus.json'))
    # WP angehalten ueber die Formel: kein Start; Stopp ueber die Freigabe (nach dem Mindestlauf, den die Formel rechnet)
    h, o, tl = welt(kontakt='on', angehalten='on', s='on', p='on')
    for m_ in range(0, 3):
        minute(h, m_)
        lauf(h, o, tl)
    h.setze('binary_sensor.test_wp_f', 'on')
    for m_ in range(3, 6):
        minute(h, m_)
        lauf(h, o, tl)
    chk('U15 WP angehalten: Stopp-Bedingung, ohne Freigabe kein Stopp, mit Freigabe nach 15 min (Tag) noch nicht', not any(x[0] == 'switch.turn_off' for x in dn(h)))
    for m_ in range(6, 19):
        minute(h, m_)
        lauf(h, o, tl)
    chk('U16 WP angehalten: Stopp weich ueber die Freigabe der Formel (%s)' % [x for x in dn(h) if x[0] != 'switch.turn_on'][:2],
        ('switch.turn_off', _WPK, None) in dn(h) and ('counter.increment', _WPZW, None) in dn(h))
    # Test-Sperre
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)   # Folge ein liegt
    rahmen.atomar(os.path.join(o, 'sg_ready', 'test.json'), {'fassung': te.TEST_SPERRE_FASSUNG, 'stellweg': 'sg_ready', 'bis': rahmen.iso(dt.datetime.fromtimestamp(h.t + 600, dt.timezone.utc))})
    for m_ in (2, 3):
        minute(h, m_)
        e = lauf(h, o, tl)
    chk('U17 Test-Sperre: nichts geschrieben, die Folge wartet (%s)' % e['status'][:50], dn(h) == [('switch.turn_on', _WPK, None)] and (zst(o).get('folge') or {}).get('art') == 'ein')
    # App-Neustart mitten in einer Folge; Folge ein aelter als 10 min verwerfen
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)
    tl2 = WpTeil(h, G, 'sg_ready', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr)
    tl2.regel, tl2.profil_fest = _WpRegelAttrappe(), PROF
    minute(h, 2)
    lauf(h, o, tl2)
    chk('U18 App-Neustart mitten in der Folge ein: neue Instanz setzt fort (bestaetigt, Parameter) (%s)' % dn(h)[1:], dn(h)[1:2] == [('number.set_value', _WPST, 3)])
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)
    z_ = rahmen.json_lesen(os.path.join(o, 'sg_ready', 'zustand.json'))[0]
    z_['g_wp']['folge']['begonnen'] = h.t - 660
    rahmen.atomar(os.path.join(o, 'sg_ready', 'zustand.json'), z_)
    h.setze('binary_sensor.test_wp_s', 'off')
    tl3 = WpTeil(h, G, 'sg_ready', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr)
    tl3.regel, tl3.profil_fest = _WpRegelAttrappe(), PROF
    minute(h, 2)
    e = lauf(h, o, tl3)
    chk('U19 Folge ein aelter als 10 min nach dem Neustart: verworfen, nichts weiter gestellt (%s)' % str(e.get('grund'))[:60],
        dn(h) == [('switch.turn_on', _WPK, None), ('number.set_value', _WPST, 3), ('number.set_value', _WPKH, 30)] and not zst(o).get('folge')
        and 'verworfen' in str(e.get('grund')))   # ISG_PRUEF_V1: die verworfene Folge stellt nichts weiter, die ISG-Pruefung setzt die Lauf-Werte
    # --- ISG_PRUEF_V1 (Paket 10, Betreiber 14.12. Option B): im Lauf jede Minute pruefen, nur Abweichendes nachschreiben
    lw_ = wp_lauf_werte(PROF)
    chk('I0 Lauf-Werte aus halten.ein: Steigung 3, Komfort 30, WW 10, ECO 10 (%s)' % lw_, lw_ == {_WPST: 3, _WPKH: 30, _WPKW: 10, _WPEC: 10})
    W_ = {_WPST: {'state': '3.0'}, _WPKH: {'state': '23'}, _WPKW: {'state': 'unavailable'}, _WPEC: {'state': '10.004'}}
    chk('I1 Abweichung: Zahl als Text, Toleranz 0.01, unlesbar zaehlt nicht (%s)' % wp_isg_abweichung(W_, lw_), wp_isg_abweichung(W_, lw_) == ['test_wp_komfort 23 statt 30'])
    h, o, tl = welt(kontakt='on', par={_WPST: 1.3, _WPKH: 23.0})   # die ISG setzt bei SG4 eigene Werte (gemessen 14.12.: 1.3/23)
    lauf(h, o, tl)
    chk('I2 Lauf an 12:01 (keine Heartbeat-Minute), Steigung 1.3 und Komfort 23: nur diese zwei nachgeschrieben, kein Kontakt, keine Meldung (%s)' % dn(h),
        dn(h) == [('number.set_value', _WPST, 3), ('number.set_value', _WPKH, 30)] and not zst(o).get('folge'))
    n_ = len(h.log)
    h.setze(_WPKH, 22.0)
    h.bis(T1 + 30.0)
    lauf(h, o, tl)
    chk('I3 hoechstens einmal je Minute: zweite Abweichung in derselben Minute wartet (%s)' % dn(h, n_), dn(h, n_) == [])
    minute(h, 1)
    lauf(h, o, tl)
    chk('I4 naechste Minute: nur Komfort nach (%s)' % dn(h, n_), dn(h, n_) == [('number.set_value', _WPKH, 30)])
    n_ = len(h.log)
    minute(h, 2)
    lauf(h, o, tl)
    chk('I5 Werte stimmen: nichts geschrieben (%s)' % dn(h, n_), dn(h, n_) == [])
    h, o, tl = welt(kontakt='on', f='on', par={_WPKH: 23.0})
    lauf(h, o, tl)
    chk('I6 Freigabe an (der Lauf endet): keine ISG-Pruefung (%s)' % dn(h), all(x[0] != 'number.set_value' for x in dn(h)))
    h, o, tl = welt(kontakt='off', par={_WPKH: 23.0})
    lauf(h, o, tl)
    chk('I7 Kontakt aus (Ruhe): keine ISG-Pruefung der Lauf-Werte (%s)' % dn(h), dn(h) == [])
    h, o, tl = welt(kontakt='on', puffer=12.5, par={_WPKH: 23.0})
    lauf(h, o, tl)
    chk('I8 Puffer ueber der Decke: keine ISG-Pruefung (%s)' % dn(h), all(x[0] != 'number.set_value' for x in dn(h)))
    h, o, tl = welt(kontakt='on', par={_WPKH: 23.0})
    motor(h, alter_s=3600.0)
    e_m = geraet_lauf(G, h, True, o, os.path.join(o, 'keine.json'), dt.datetime.fromtimestamp(h.t, dt.timezone.utc), Anl(), [G], tl, True)
    chk('I9 Motor-Stopp (harmlos): keine ISG-Pruefung (%s)' % dn(h), all(x[0] != 'number.set_value' for x in dn(h)))
    g_ = globals()
    g_['ISG_PRUEF'] = False
    try:
        h, o, tl = welt(kontakt='on', par={_WPKH: 23.0})
        lauf(h, o, tl)
    finally:
        g_['ISG_PRUEF'] = True
    chk('I10 Schalter ISG_PRUEF aus: wie V3, nur Heartbeat A alle 5 min (%s)' % dn(h), dn(h) == [])
    h, o, tl = welt(kontakt='on', t=T0.timestamp() + 300.0)   # 12:05: Heartbeat A (Lauf-Werte stimmen, nur Kontakt halten)
    lauf(h, o, tl)
    n_ = len(h.log)
    h.setze(_WPKH, 23.0)
    h.bis(T0.timestamp() + 330.0)
    lauf(h, o, tl)
    chk('I12 in der Heartbeat-Minute keine zweite Schreibrunde: die ISG weicht nach Heartbeat A ab, erst die naechste Minute (%s)' % dn(h, n_), dn(h, n_) == [])
    h.bis(T0.timestamp() + 360.0)
    lauf(h, o, tl)
    chk('I12b naechste Minute: Komfort nach (%s)' % dn(h, n_), dn(h, n_) == [('number.set_value', _WPKH, 30)])
    h, o, tl = welt(kontakt='on', puffer=13.0)
    lauf(h, o, tl)
    z_ = rahmen.json_lesen(os.path.join(o, 'sg_ready', 'zustand.json'))[0]
    z_['g_wp']['folge'] = {'art': 'isg_nach', 'schritt': 1, 'naechst_ab': h.t + 3600.0, 'warte_bis': None, 'grund': 'isg', 'begonnen': h.t,
                           'totmann': False, 'vor': False, 'text_c': None}
    z_['g_wp']['puffer_ueber_seit'] = h.t - 120.0
    rahmen.atomar(os.path.join(o, 'sg_ready', 'zustand.json'), z_)
    n_ = len(h.log)
    minute(h, 1)
    lauf(h, o, tl)
    chk('I13 Stopp hart unterbricht eine liegende Folge isg_nach (%s)' % dn(h, n_), ('switch.turn_off', _WPK, None) in dn(h, n_))
    for was_, kz_, alt_ in (('Kontakt aus', 'off', 5.0), ('aelter als 60 s', 'on', 120.0)):   # ZP SOLL 1
        h, o, tl = welt(kontakt='on', par={_WPKH: 23.0})
        lauf(h, o, tl)
        z_ = rahmen.json_lesen(os.path.join(o, 'sg_ready', 'zustand.json'))[0]
        z_['g_wp']['folge'] = {'art': 'isg_nach', 'schritt': 1, 'naechst_ab': h.t, 'warte_bis': None, 'grund': 'isg', 'begonnen': h.t + 60.0 - alt_,
                               'totmann': False, 'vor': False, 'text_c': None}
        rahmen.atomar(os.path.join(o, 'sg_ready', 'zustand.json'), z_)
        h.setze(_WPKH, 23.0)
        h.setze(_WPK, kz_)
        n_ = len(h.log)
        minute(h, 1)
        e_ = lauf(h, o, tl)
        chk('I14 liegende Folge isg_nach verworfen bei %s, kein Lauf-Wert (%s; %s)' % (was_, dn(h, n_), str(e_.get('grund'))[-70:]),
            (kz_ == 'on' or all(x[0] != 'number.set_value' for x in dn(h, n_))) and 'isg_nach verworfen' in str(e_.get('grund')))   # alt: neu geprueft, darf neu schreiben
    h, o, tl = welt(kontakt='on', soc=10.0, entlade=2000.0, par={_WPKH: 23.0})
    lauf(h, o, tl)
    chk('I15 Akku unter der Reserve (Frist laeuft): keine ISG-Pruefung (%s)' % dn(h), all(x[0] != 'number.set_value' for x in dn(h)))
    chk('I11 Folge isg_nach: nur set_value/select aus halten.ein, je mit nur_wenn (%d Schritte)' % len(wp_schritte(PROF, {'art': 'isg_nach'}, _WPK)),
        [x.get('entity') for x in wp_schritte(PROF, {'art': 'isg_nach'}, _WPK)] == [_WPST, _WPKH, _WPKW, _WPEC]
        and all(x.get('nur_wenn') for x in wp_schritte(PROF, {'art': 'isg_nach'}, _WPK)))
    h, o, tl = welt(kontakt='on', puffer=13.0)
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)   # Folge aus liegt
    z_ = rahmen.json_lesen(os.path.join(o, 'sg_ready', 'zustand.json'))[0]
    z_['g_wp']['folge']['begonnen'] = h.t - 1200
    rahmen.atomar(os.path.join(o, 'sg_ready', 'zustand.json'), z_)
    tl3 = WpTeil(h, G, 'sg_ready', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr)
    tl3.regel, tl3.profil_fest = _WpRegelAttrappe(), PROF
    minute(h, 2)
    lauf(h, o, tl3)
    chk('U20 eine liegende Folge aus laeuft nach dem Neustart weiter, auch alt (%s)' % dn(h)[2:3], dn(h)[2:3] == [('number.set_value', _WPST, 1)])
    # HA-Neustart / unlesbar
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)
    h.setze(_WPK, 'unavailable')
    minute(h, 2)
    e = lauf(h, o, tl)
    chk('U21 HA-Neustart (Kontakt unavailable): FEHLER, keine Entscheidung, Folge wartet (%s)' % e['status'][:60],
        e['status'].startswith('FEHLER') and dn(h) == [('switch.turn_on', _WPK, None)] and (zst(o).get('folge') or {}).get('art') == 'ein')
    h.weg = True
    minute(h, 3)
    e = lauf(h, o, tl)
    h.weg = False
    chk('U22 HA nicht erreichbar: FEHLER, nichts geschrieben (%s)' % e['status'][:50], e['status'].startswith('FEHLER') and len(h.log) == 1)
    h, o, tl = welt(s='on')
    tl.regel = _WpRegelAttrappe(kaputt=True)
    lauf(h, o, tl)
    minute(h, 1)
    e = lauf(h, o, tl)
    chk('U23 Regel wirft: FEHLER im Kanal, nichts geschrieben (%s)' % e['status'][:60], e['status'].startswith('FEHLER: Regel') and h.log == [])
    h, o, tl = welt(s='on')
    e = lauf(h, o, tl, scharf_=False)
    minute(h, 1)
    e = lauf(h, o, tl, scharf_=False)
    chk('U24 Schatten (ohne --scharf): nichts geschrieben, Kanal wuerde Folge ein, keine Folge im Zustand (%s)' % e['status'][:70],
        h.log == [] and e['status'].startswith('SCHATTEN: wuerde Folge ein') and not zst(o).get('folge'))
    chk('U25 nie persistent_notification an HA (alle Welten)', not any(x[1] == 'persistent_notification' for h_ in welten for x in h_.log))
    h, o, tl = welt(s='on')
    lauf(h, o, tl)
    minute(h, 1)
    lauf(h, o, tl)
    chk('U27 Hysterese: zweiter Lauf ruft start_bedingung mit vorher_an True; die Freigabe bekommt stop_an', tl.regel.aufrufe.count(('start', True)) == 1
        and ('freigabe', False) in tl.regel.aufrufe)
    # Schreiben nur ueber die Glieder des Profils: alle gesendeten Entities stehen im Profil
    ents = set(wp_profil_entities(PROF)) | {_WPZC}
    chk('U28 alle Dienste der WP nur an Entities des Profils (und Zaehler heartbeat)', all(json.loads(x[3]).get('entity_id') in ents for h_ in welten for x in h_.log))
    _selbsttest_probe_wp(chk, mo, welt, lauf, minute, kan, zst, dn, welten, ents, G, motor, Anl)   # PROBE_V1


def _selbsttest_probe_wp(chk, mo, welt, lauf, minute, kan, zst, dn, welten, ents, G, motor, Anl):   # PROBE_V1 (Vertrag PROBE_V1 par. 3.3)
    n0 = len(welten)
    KON, KOFF = ('switch.turn_on', _WPK, None), ('switch.turn_off', _WPK, None)

    def pk(e):
        return e.get('probe') or {}

    def bis_min(h, o, tl, m0, m1, **aend):   # Laeufe von Minute m0 bis m1 (je Minute); aend: {minute: fn}
        e = None
        for m_ in range(m0, m1 + 1):
            if m_ in aend:
                aend[m_]()
            minute(h, m_)
            e = lauf(h, o, tl)
        return e
    # --- Start ohne Startbedingung, im Probe-Lauf kein weicher Stopp und kein Zweig C, Fristende -> Folge aus nach dem Mindestlauf
    h, o, tl = welt(s='off', f='off')
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
    e = lauf(h, o, tl)
    z_ = zst(o)
    chk('PW1 Probe: Start ohne Startbedingung -> Folge ein (Grund probe), SG4 an, phase laeuft (%s)' % pk(e),
        dn(h) == [KON] and (z_.get('folge') or {}).get('grund') == 'probe' and (z_.get('lauf') or {}).get('probe') is True and pk(e).get('phase') == 'laeuft'
        and pk(e).get('art') == 'wp')
    chk('PW1b ZP SOLL 4: Status nennt die Probe (%s)' % e['status'], e['status'].startswith('OK: Probe -- Folge ein'))
    e = bis_min(h, o, tl, 1, 3)
    chk('PW2 Probe: Folge ein fertig, Kanal formel echt (Start aus), phase laeuft', not zst(o).get('folge') and pk(e).get('phase') == 'laeuft'
        and ((e.get('formel') or {}).get('start') or {}).get('an') is False)
    h.setze('binary_sensor.test_wp_f', 'on')
    h.setze('binary_sensor.test_wp_p', 'on', teile={'stop_netz': True, 'stop_plan': True, 'stop_akku': True})
    n_ = len(h.log)
    e = bis_min(h, o, tl, 4, 30)
    chk('PW3 Probe-Lauf: Freigabe an seit 26 min aus Netz/Plan/Akku-Plan -> kein weicher Stopp, kein Zweig C, Kontakt bleibt an (%s)' % pk(e).get('grund'),
        KOFF not in dn(h, n_) and zst(o).get('lauf', {}).get('probe') is True and pk(e).get('phase') == 'laeuft' and 'ausgesetzt' in str(pk(e).get('grund'))
        and e['status'].startswith('OK: Probe --')
        and ((e.get('formel') or {}).get('freigabe') or {}).get('an') is True and 'Zweig C' not in str(zst(o).get('meldung')))
    chk('PW4 Probe-Lauf: Heartbeat A laeuft weiter (halten_ein: SG4 an je 5 min)', dn(h, n_).count(KON) >= 4)
    n_ = len(h.log)
    e = bis_min(h, o, tl, 31, 49)
    chk('PW5 Probe bis zur Frist (50 min): kein Stopp, auch nicht nach dem Mindestlauf', KOFF not in dn(h, n_))
    e = bis_min(h, o, tl, 50, 50)
    chk('PW6 Frist vorbei, Mindestlauf erreicht -> Folge aus (Grund probe), phase endet (%s)' % pk(e), KOFF in dn(h, n_) and pk(e).get('phase') == 'endet'
        and not (zst(o).get('lauf') or {}).get('probe'))
    chk('PW7 Folge aus der Probe zaehlt keinen Stopp (kein Zaehler hart/weich)', not any(x[1] in (_WPZH, _WPZW) for x in dn(h)))
    e = bis_min(h, o, tl, 51, 53)
    chk('PW8 nach der Folge aus: phase fertig, abgelaufener Eintrag liegt (%s)' % pk(e), pk(e).get('phase') == 'fertig' and not zst(o).get('folge'))
    _probe_weg(mo)
    e = bis_min(h, o, tl, 54, 54)
    chk('PW9 Eintrag weg -> probe null, Merker weg', e.get('probe') is None and 'probe' not in zst(o))
    # --- Probe frueh geloescht -> der Lauf haelt den Mindestlauf, dann Folge aus
    h, o, tl = welt(s='off', f='off')
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
    e = bis_min(h, o, tl, 0, 9)
    _probe_weg(mo)
    n_ = len(h.log)
    e = bis_min(h, o, tl, 10, 44)
    chk('PW10 Probe frueh geloescht: bis zum Mindestlauf kein Stopp, phase endet mit Mindestlauf bis (%s)' % pk(e),
        KOFF not in dn(h, n_) and pk(e).get('phase') == 'endet' and 'Mindestlauf bis' in str(pk(e).get('grund')) and pk(e).get('art') == 'wp')
    e = bis_min(h, o, tl, 45, 47)
    chk('PW11 Probe frueh geloescht: nach dem Mindestlauf Folge aus', KOFF in dn(h, n_))
    # --- harter Stopp beendet den Test; kein zweiter Start derselben Probe
    h, o, tl = welt(s='off', f='off')
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
    e = bis_min(h, o, tl, 0, 4)
    h.setze('sensor.test_wp_puffer', 13.0)
    n_ = len(h.log)
    e = bis_min(h, o, tl, 5, 6)
    chk('PW12 harter Stopp (Puffer ueber Stopp) beendet den Probe-Lauf: Folge aus, phase fertig (%s)' % pk(e),
        KOFF in dn(h, n_) and pk(e).get('phase') == 'fertig' and 'hart' in str(pk(e).get('grund')))
    h.setze('sensor.test_wp_puffer', 5.0)
    n_ = len(h.log)
    e = bis_min(h, o, tl, 7, 20)
    chk('PW13 nach dem Stopp: dieselbe Probe startet nicht neu, phase fertig', KON not in dn(h, n_) and pk(e).get('phase') == 'fertig')
    _probe_weg(mo)
    # --- angehalten im Probe-Lauf wirkt unveraendert (die Stopp-Freigabe zaehlt dann)
    h, o, tl = welt(s='off', f='off')
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
    e = bis_min(h, o, tl, 0, 4)
    h.setze('binary_sensor.test_wp_angehalten', 'on')
    h.setze('binary_sensor.test_wp_f', 'on')
    n_ = len(h.log)
    e = bis_min(h, o, tl, 5, 21)
    chk('PW12b angehalten im Probe-Lauf: Stopp ueber die Freigabe wie ohne Probe, phase fertig (%s)' % pk(e).get('grund'), KOFF in dn(h, n_)
        and pk(e).get('phase') == 'fertig')
    _probe_weg(mo)
    # --- PROBE_WP_STOPP_V1: Akku unter der Untergrenze (stop_soc) stoppt auch im Probe-Lauf (weich, mit Frist)
    h, o, tl = welt(s='off', f='off')
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
    e = bis_min(h, o, tl, 0, 4)
    h.setze('binary_sensor.test_wp_f', 'on')
    h.setze('binary_sensor.test_wp_p', 'on', teile={'stop_soc': True})
    n_ = len(h.log)
    e = bis_min(h, o, tl, 5, 6)
    chk('PW12c stop_soc im Probe-Lauf: Grund nennt die zaehlende Stopp-Freigabe (%s)' % pk(e).get('grund'), 'zaehlt (stop_soc)' in str(pk(e).get('grund'))
        and KOFF not in dn(h, n_))
    e = bis_min(h, o, tl, 7, 21)
    chk('PW12d stop_soc im Probe-Lauf: weicher Stopp nach seiner Frist, phase fertig (%s)' % pk(e).get('grund'), KOFF in dn(h, n_) and pk(e).get('phase') == 'fertig'
        and 'weich' in str(pk(e).get('grund')))
    _probe_weg(mo)
    # --- ZP MUSS 1: Akku unter der Reserve -> kein Kurzlauf
    h, o, tl = welt(s='off', soc=5.0, entlade=800.0)
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
    e = bis_min(h, o, tl, 0, 1)
    chk('PW14c ZP MUSS 1: Akku unter der Reserve -> abgelehnt, kein SG4 an (%s)' % pk(e).get('grund'), KON not in dn(h) and pk(e).get('phase') == 'abgelehnt'
        and 'Akku unter der Reserve' in str(pk(e).get('grund')))
    _probe_weg(mo)
    # --- TROTZDEM_V1: ein ausdruecklich gewollter Test laeuft auch mit leerem Akku (Netzstrom), der Schutz der Waermepumpe gilt weiter
    for txt, kw, gut in (('Akku unter der Reserve', {'soc': 5.0, 'entlade': 800.0}, True), ('Ladestand unlesbar', {'soc': 'unavailable'}, True),
                         ('Verdichter-Pause', {'soc': 5.0, 'vd_seit': 60}, False), ('Puffer voll', {'soc': 5.0, 'puffer': 13.0}, False), ('angehalten', {'soc': 60.0, 'angehalten': 'on'}, False)):
        h, o, tl = welt(s='off', **kw)
        _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0, trotz_sperre=True)
        n_ = len(h.log)
        e = bis_min(h, o, tl, 0, 4)
        chk('TROTZDEM_V1 %s: %s (%s)' % (txt, 'laeuft' if gut else 'bleibt aus', pk(e).get('grund')), ((KON in dn(h, n_)) and pk(e).get('phase') == 'laeuft') if gut else KON not in dn(h, n_))
        if gut:
            h.setze('binary_sensor.test_wp_f', 'on')
            h.setze('binary_sensor.test_wp_p', 'on', teile={'stop_soc': True})
            e = bis_min(h, o, tl, 5, 40)
            chk('TROTZDEM_V1 %s: der Akku haelt den Lauf nicht vorzeitig an' % txt, KOFF not in dn(h, n_))
            e = bis_min(h, o, tl, 41, 58)
            chk('TROTZDEM_V1 %s: nach der Frist gilt die Regel sofort wieder, sie geht aus (%s)' % (txt, pk(e).get('grund')), KOFF in dn(h, n_))
        _probe_weg(mo)
    # --- PROBE_AKKU_START_V2: Start nur mit lesbarem SoC >= max(Reserve, Untergrenze), unabhaengig von der Entladung
    for txt, soc_, fl_, gut, wort in (('SoC 12 < Reserve, Entladung 0', 12.0, None, False, 'Akku unter der Reserve'),
                                      ('SoC 20 < Untergrenze 25', 20.0, 25.0, False, 'Untergrenze der WP (25 %)'),
                                      ('SoC 35 >= beide', 35.0, 25.0, True, None), ('SoC unlesbar', 'unavailable', 25.0, False, 'Akku-Ladestand unlesbar'),
                                      ('Untergrenze unlesbar, SoC 25 >= Reserve', 25.0, 'unknown', True, 'nur die Reserve'),
                                      # PROBE_AKKU_START_V3 (Befund 15.12.): ueber der Reserve, aber zu wenig Energie fuer den Mindestlauf
                                      ('V3 SoC 30, Untergrenze 25: 1,0 kWh < 1,425 kWh', 30.0, 25.0, False, 'Akku reicht nicht fuer den Mindestlauf'),
                                      ('V3 SoC 20, Untergrenze unlesbar: 1,0 kWh < 1,425 kWh', 20.0, 'unknown', False, 'Akku reicht nicht fuer den Mindestlauf'),
                                      ('V3 SoC 23, Reserve 15: 1,6 kWh reicht', 23.0, None, True, None),
                                      ('V3 Kapazitaet unlesbar', 60.0, None, False, 'Akku-Kapazitaet unlesbar')):
        h, o, tl = welt(s='off', soc=soc_, entlade=0.0, **({'kap': 'unavailable'} if 'Kapazitaet' in txt else {}))
        if fl_ is not None:
            h.setze('sensor.test_wp_floor', fl_)
        _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
        e = lauf(h, o, tl)
        chk('PW14j PROBE_AKKU_START_V2/V3 %s -> %s (%s; %s)' % (txt, 'Start' if gut else 'abgelehnt', pk(e).get('grund'), str(e.get('grund'))[:120]),
            (dn(h) == [KON] and pk(e).get('phase') == 'laeuft' and (wort is None or wort in str(e.get('grund')))) if gut
            else (KON not in dn(h) and pk(e).get('phase') == 'abgelehnt' and wort in str(pk(e).get('grund'))))
        _probe_weg(mo)
    # --- ZP SOLL 7: falsche Art, Puffer unlesbar
    h, o, tl = welt(s='off')
    _probe_datei(mo, h, 'sg_ready', 'schalter')
    e = lauf(h, o, tl)
    chk('PW14d WP-Auftrag mit art schalter -> abgelehnt (Art), kein SG4 an (%s)' % pk(e).get('grund'), KON not in dn(h) and pk(e).get('phase') == 'abgelehnt'
        and 'Art' in str(pk(e).get('grund')))
    h, o, tl = welt(s='off', puffer='unavailable')
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
    e = lauf(h, o, tl)
    chk('PW14e Puffer unlesbar -> abgelehnt mit Grund, kein SG4 an (%s)' % pk(e).get('grund'), KON not in dn(h) and pk(e).get('phase') == 'abgelehnt'
        and 'unlesbar' in str(pk(e).get('grund')))
    _probe_weg(mo)
    # --- ZP SOLL 5: eine Ersatz-Probe verlaengert den Probe-Lauf nicht ueber die Frist des startenden Auftrags
    h, o, tl = welt(s='off', f='off')
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
    e = bis_min(h, o, tl, 0, 9)
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)   # ab Minute 9 bis Minute 59
    h.setze('binary_sensor.test_wp_f', 'on')
    n_ = len(h.log)
    e = bis_min(h, o, tl, 10, 49)
    chk('PW14f Ersatz-Probe: bis zur Frist des ersten Auftrags kein Stopp', KOFF not in dn(h, n_))
    e = bis_min(h, o, tl, 50, 50)
    chk('PW14g Ersatz-Probe: an der Frist des ersten Auftrags (Minute 50) Folge aus, nicht erst mit der Ersatz-Frist (%s)' % pk(e), KOFF in dn(h, n_))
    _probe_weg(mo)
    # --- ZP SOLL 3: die Auskunft 'wuerde' (Kette endet vor der Entscheidung) verbraucht den Auftrag nicht
    h, o, tl = welt(s='off')
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
    apx = os.path.join(o, 'absicht_x.json')
    rahmen.atomar(apx, {'fassung': rahmen.ABSICHT_FASSUNG, 'stand': rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc)), 'status': 'OK', 'plan_status': 'OK',
                        'stellwege': {'ding_test_x': {'platz': None, 'status': 'OK', 'zeilen': []}}})
    motor(h)
    e = geraet_lauf(G, h, True, o, apx, dt.datetime.fromtimestamp(h.t, dt.timezone.utc), Anl(), [G], tl, True)
    chk('PW14h ZP SOLL 3: NICHT GESTELLT -> nichts geschrieben, kein Probe-Merker, phase abgelehnt (%s; %s)' % (e['status'][:40], pk(e).get('grund')),
        h.log == [] and e['status'].startswith('NICHT GESTELLT') and 'probe' not in zst(o) and pk(e).get('phase') == 'abgelehnt')
    e = lauf(h, o, tl)
    chk('PW14i ZP SOLL 3: danach (mit Absicht-Datei ohne Fehlen) startet derselbe Auftrag', dn(h) == [KON] and pk(e).get('phase') == 'laeuft')
    _probe_weg(mo)
    # --- Motor-Stopp: kein Start der Probe
    h, o, tl = welt(s='off')
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
    motor(h, 2000.0)
    e = geraet_lauf(G, h, True, o, os.path.join(o, 'keine.json'), dt.datetime.fromtimestamp(h.t, dt.timezone.utc), Anl(), [G], tl, True)
    chk('PW14b Motor-Stopp -> Probe abgelehnt, kein SG4 an (%s)' % pk(e).get('grund'), KON not in dn(h) and pk(e).get('phase') == 'abgelehnt'
        and 'Motor' in str(pk(e).get('grund')))
    _probe_weg(mo)
    # --- Bedingungen der Probe
    for txt, kw, wort in (('Pause', {'vd_seit': 600}, 'Pause bis'), ('Manager aus', {'aktiv': 'off'}, 'Manager'), ('angehalten', {'angehalten': 'on'}, 'angehalten'),
                          ('Puffer ueber Stopp', {'puffer': 12.5}, 'Puffer')):
        h, o, tl = welt(s='off', **kw)
        _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
        e = lauf(h, o, tl)
        chk('PW14 Probe-Bedingung %s -> abgelehnt mit Grund, kein SG4 an (%s)' % (txt, pk(e).get('grund')), KON not in dn(h) and pk(e).get('phase') == 'abgelehnt'
            and wort in str(pk(e).get('grund')))
    h, o, tl = welt(s='off')
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
    e = lauf(h, o, tl, scharf_=False)
    chk('PW15 nicht scharf -> abgelehnt, nichts geschrieben (%s)' % pk(e).get('grund'), h.log == [] and pk(e).get('phase') == 'abgelehnt')
    # --- ein Lauf, den die Probe nicht gestartet hat, bleibt unveraendert (weicher Stopp wie ohne Probe)
    h, o, tl = welt(s='off', kontakt='on', f='on')
    _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
    e = lauf(h, o, tl)
    chk('PW16 fremder Lauf: phase laeuft (beobachtet), kein Probe-Lauf (%s)' % pk(e), pk(e).get('phase') == 'laeuft' and 'beobachtet' in str(pk(e).get('grund'))
        and not (zst(o).get('lauf') or {}).get('probe'))
    e = bis_min(h, o, tl, 1, 17)
    chk('PW17 fremder Lauf: weicher Stopp nach 15 min Freigabe wie ohne Probe', KOFF in dn(h))
    _probe_weg(mo)
    # --- ohne probe.json: probe null; PROBE = False: Feld fehlt, Probe wirkungslos
    h, o, tl = welt(s='off')
    e = lauf(h, o, tl)
    chk('PW18 ohne probe.json: probe null, kein Start', 'probe' in e and e['probe'] is None and h.log == [])
    globals()['PROBE'] = False
    try:
        h, o, tl = welt(s='off')
        _probe_datei(mo, h, 'sg_ready', 'wp', 50 * 60.0)
        e = lauf(h, o, tl)
    finally:
        globals()['PROBE'] = True
        _probe_weg(mo)
    chk('PW19 PROBE = False: probe.json wirkungslos, Feld probe fehlt', h.log == [] and 'probe' not in e and 'probe' not in zst(o))
    chk('PW20 alle Dienste der Probe-Welten nur an Entities des Profils', all(json.loads(x[3]).get('entity_id') in ents for h_ in welten[n0:] for x in h_.log))


# ---------------- Mutanten ----------------
MUTANTEN = [
    ("gleich_(aus_um - an, T):   # aus zur alten Zeit", "False:   # aus zur alten Zeit", 'NACHLADEN_V1: merkt, wenn es nichts bewirkt'),
    ("        if not nachladbar(self.g):", "        if False:", 'NACHLADEN_V1: hebt den Schutz einer Heizung auf'),
    (">= NACHLADEN_NACH * T:\n", ">= 9 * T:\n", 'NACHLADEN_V1: laedt rechtzeitig nach'),
    ("if vor is not None and gleich_(lief, vor):", "if vor is not None:", 'NACHLADEN_V1: nur gleich lange Laeufe zaehlen'),
    ("            zustand['g_start'] = {'um': um, 'seit': seit, 'lief': lief}\n", "            pass\n", 'TEST_START_V1: der Start des Tests zaehlt nicht als gesendet'),
    ("        einmal = bool(F.get('test') or fs_programm", "        einmal = bool(fs_programm", 'TEST_START_V1: der Knopf wird nach dem Test noch einmal gedrueckt'),
    ("    if dr_ and not F_.get('test') and any(", "    if dr_ and any(", 'TEST_START_V1: der Start des Tests zaehlt als Start der Automatik'),
    (", _zahl(S_.get('nein')) or math.inf)", ")", 'TEST_START_V1: nach dem gescheiterten Test zaehlt keine neue Wahl'),
    ("        lief = um is not None and fs_test_start(self.ablage, 'lief') is not None", "        lief = False", 'TEST_LIEF_V1: nach einem bestandenen Test startet die naechste Waesche drei Stunden lang nicht'),
    ("        if um is None or um <= (_zahl(zustand.get('g_test_um')) or 0.0) or", "        if um is None or", 'TEST_START_V1: jede Minute neu, eine neue Wahl startet nie'),
    ("        zn['g_echt'] = {'um': dr_[-1], 'marke': fs_echt_marke(g)}\n", "        pass\n", 'FS_ECHT_V1: gelungener Start nicht gemerkt'),
    ("    if dr_ and not F_.get('test') and any(an.values()) and 0 <= t - dr_[-1] <= FS_ANLAUF_S:", "    if fs and any(an.values()):\n        dr_ = dr_ or [t]", 'FS_ECHT_V1: auch ein fremder Start zaehlt'),
    (" and m.get('marke') == fs_echt_marke(g)", "", 'FS_ECHT_V1: gilt auch nach dem Tausch des Geraets'),
    ('return f(name) if callable(f) else ha', 'return ha', 'ABSENDER_V1: der Treiber nennt sich nicht'),
    (' and wert not in FS_NIE else None', ' else None', 'START_NIE_V1: Pflege-Programm nie, auch wenn es in der Liste steht'),
    ('(waerme_bauart(self.g) or bezug_zaehlt(((self', '(bezug_zaehlt(((self', 'STROMHEIZUNG_V1: endlose Hand'),
    ("    vor = (lambda x, r_: (r_, str(x.get('id'))) < (rang, str(g.get('id')))) if netto else", "    vor = (lambda x, r_: r_ < rang) if netto else", 'GLEICHER_RANG_V1: beide nehmen denselben Ueberschuss'),
    ("    return ge.get('absicht') is False and bezug_zaehlt(ge.get('ueberschuss'))", "    return False", 'AUCH_OHNE_PLAN_V1: laeuft nie'),
    ("    return ge.get('absicht') is False and bezug_zaehlt(ge.get('ueberschuss'))", "    return True", 'AUCH_OHNE_PLAN_V1: laeuft gegen den Plan'),
    ("        elif nur_ueberschuss(g):   # AUCH_OHNE_PLAN_V1", "        elif False:", 'AUCH_OHNE_PLAN_V1: ohne Plan steht es'),
    ("            quelle = 'noetig' if immer or not nur_ueberschuss(g) else 'gern'", "            quelle = 'noetig'", 'NIE_NETZ_V1: unter der noetigen Grenze aus dem Netz'),
    ("            quelle = 'noetig' if immer or not nur_ueberschuss(g) else 'gern'", "            quelle = 'noetig' if immer else 'gern'", 'NIE_NETZ_V1: auch gegen den Plan'),
    ("            quelle = 'noetig' if immer or not nur_ueberschuss(g) else 'gern'", "            quelle = 'noetig' if not nur_ueberschuss(g) else 'gern'", 'NIE_NETZ_V1: "Wenn noetig" gilt nicht mehr'),
    ("    if quelle == 'gern' and mx_tag is not None and heute >= mx_tag:", "    if False:", 'TAGESMENGE_V1: ohne Grenze'),
    ("            if _laeuft_ungemessen(g2, k, t) or nimmt and", "            if nimmt and", 'LAEUFT_SCHON_V1: die laufende Spuelmaschine zaehlt doppelt'),
    ("em.get('phase') == 'laeuft'", "em.get('phase') in ('laeuft', 'geplant')", 'LAEUFT_SCHON_V1: auch vor dem Start nichts frei'),
    (" >= LAEUFT_ZIEHT_S))", " >= 0))", 'LAEUFT_SCHON_V1: gleich nach dem Start nichts frei'),
    ("            if isinstance(a, dict) and a.get('seit') is None and t - ", "            if False and t - ", 'GERAET_ANGESAGT_V1 faellt jeder zweite Lauf aus, startet es nie'),
    ("ist_einmal(g2) and not le.get('messung') and", "ist_einmal(g2) and", 'LAEUFT_SCHON_V1: mit Zaehler gilt der Zaehler'),
    ("        will = will and not (netto and g2.get('id') in (umfeld.get('ruht') or ()))", "        pass", 'TAGESMENGE_V1: sattes Geraet sperrt die anderen'),
    ("else _will_ueberschuss(g2, ab)", "else (ab.get('jetzt') in WILL_WOERTER)", 'RUHT_V1: wer frei hat, sperrt die anderen'),
    ("        return ab.get('jetzt') != 'aus'", "        return False", 'RUHT_V1: ohne Plan nimmt jeder denselben Ueberschuss'),
    ("bool(k.get('betrieb_echt', k.get('betrieb')) != 'scharf' or", "bool(False or", 'RUHT_V1: ausgeschaltete Automatik sperrt die anderen'),
    ("or te.get('steht')", "", 'RUHT_V1: gesperrtes Geraet sperrt die anderen'),
    ("            teile['steht'] = 'Sperre'", "            pass", 'RUHT_V1: Sperre steht nicht in den Teilen'),
    ("            teile['steht'] = 'Freigabe'", "            pass", 'RUHT_V1: Freigabe steht nicht in den Teilen'),
    ("                teile['steht'] = 'Fuehler'", "                pass", 'FUEHLER_TOT_V1: mit totem Fuehler sperrt es die anderen'),
    ("        teile['steht'] = 'Starts'", "        pass", 'RUHT_V1: verbrauchte Starts sperren die anderen'),
    ("k.get('betrieb_echt', k.get('betrieb')) != 'scharf'", "k.get('betrieb') != 'scharf'", 'RUHT_V1: uebersprungen gilt als ausgeschaltet'),
    ("bool(m) and eigen_w(g2, werte, t) > 10 if netto else any(", "any(", 'EIGEN_W_V1: laeuft der andere, zaehlt nur seine Messung'),
    ("        if x is None:\n            return eigen_nenn_w(g, werte, t)", "        if x is None:\n            return r", 'EIGEN_W_V1: schweigende Messung zaehlt als 0'),
    ("return v * IN_WATT.get(u.strip(), 1.0) if isinstance(u, str) else v", "return v", 'EIGEN_W_V1, MESSUNG_KW_V1: kW als W'),
    ("    mw = [_watt(werte, x) for x in ml]", "    mw = [_zahl(_roh(werte, x)) for x in ml]", 'MESSUNG_KW_V1: 0,3 kW gelten mitten im Lauf als fertig'),
    ("    eig = sum(_watt(werte, x) or 0.0 for x in (m if", "    eig = sum(_zahl(_roh(werte, x)) or 0.0 for x in (m if", 'MESSUNG_KW_V1: eigene Aufnahme in kW fehlt im Ueberschuss'),
    ("any((_watt(werte, x) or 0) > 10 for x in", "any((_zahl(_roh(werte, x)) or 0) > 10 for x in", 'MESSUNG_KW_V1: das Geraet mit Vorrang laeuft in kW und gilt als aus'),
    ("if a.get('tag') == tag else 0.0", "if True else 0.0", 'TAGESMENGE_V1: nie ein neuer Tag'),
    ('            jetzt = jetzt.astimezone()\n', '            pass\n', 'ORTSZEIT_V1: Zeitfenster in Weltzeit'),
    ('        st = FRIST_STARTS   # FRIST_AN_V1', '        pass', 'FRIST_AN_V1: endlos neu geschaltet'),
    ("(FRIST_ZUSAETZE if FRIST and", "([] if FRIST and", 'FRIST_AN_V1: Pflichtlauf wird abgelehnt'),
    ('(SPEICHER_ZUSAETZE if (self', '([] if (self', 'FRIST_AN_V1: Ladeschalter wird abgelehnt'),
    (' else WAERME_ZUSAETZE if waerme_bauart(self.g) else []),', ' else []),', 'STROMHEIZUNG_V1: Zusaetze des Plans abgelehnt'),
    ("'kw', 'kwh_48h', 'sonne_kwh_48h', 'fehlt_kwh_48h', 'bedarf_quelle', 'gezaehlt']", "'kw']", 'P1-B36: der Bedarf des Plans abgelehnt'),
    ("                    if (not kz.get('gefuehrt') and not (kz.get('hand_seit') and waerme_bauart(self.g) == 'raum')) or (ss is not None and zu is not None and zu - ss >= ERSTER_LAUF_S):", "                    if False:", 'ERSTER_LAUF_V1: aus beim Einschalten der Automatik gilt als Hand'),
    ("                    if (not kz.get('gefuehrt') and not (kz.get('hand_seit') and waerme_bauart(self.g) == 'raum')) or (ss is not None and zu is not None and zu - ss >= ERSTER_LAUF_S):", "                    if not kz.get('gefuehrt'):", 'ERSTER_LAUF_V1: nach Stunden Auskunft alte Hand'),
    ("                    if (not kz.get('gefuehrt') and not (kz.get('hand_seit') and waerme_bauart(self.g) == 'raum')) or (ss is not None and zu is not None and zu - ss >= ERSTER_LAUF_S):", "                    if not kz.get('gefuehrt') or ss is not None:", 'ERSTER_LAUF_V1: ein kurzer Aussetzer nimmt die Hand'),
    ("                    kz['gefuehrt'] = True", "                    pass", 'ERSTER_LAUF_V1: nie eine Hand'),
    ("    dev.automatik_aus = str(motor_aus).startswith((OHNE_EINTRAG, 'aus seit '))", "    dev.automatik_aus = bool(motor_aus)", 'ERSTER_LAUF_V1: der Not-Aus nimmt die Hand'),
    ("zu is not None and zu - ss >= ERSTER_LAUF_S):", "zu is not None and t - ss >= ERSTER_LAUF_S):", 'ERSTER_LAUF_V1: Luecke zaehlt als Automatik aus'),
    ("        if 'ABGELEHNT: ' in str(erg.get('status')):", "        if False:", 'ABGELEHNT_SICHTBAR_V1: abgelehnt und trotzdem laeuft'),
    ("            erg['wort'] = 'aus'   # von Hand aus", "            pass   # von Hand aus", 'ABGELEHNT_SICHTBAR_V1: von Hand aus heisst laeuft'),
    ('            if tk and all(', '            if False and all(', 'STROMHEIZUNG_V1: toter Fuehler heisst warm genug'),
    ('            if tk and all(', '            if waerme_bauart(g) and tk and all(', 'FUEHLER_LEBT_V1: nur Stromheizungen sagen es'),
    ("_t(z_.get('last_reported')) or _t(z_.get('last_updated'))", "_t(z_.get('last_updated'))", 'FUEHLER_LEBT_V1: ruhiger Raum gilt als tot'),
    ("mh = _zahl(e.get('max_alter_h', alter_h))", "mh = _zahl(e.get('max_alter_h'))", 'FUEHLER_LEBT_V1: ohne Angabe heizt ein toter Fuehler ohne Ende'),
    ("RAUM_ALTER_H if waerme_bauart(g) == 'raum' or wa_ is not None else None", "RAUM_ALTER_H", 'FUEHLER_LEBT_V1: die Vorgabe gilt nur der Stromheizung'),
    ("    dev.fehlt_normal = bool(waerme_bauart(g)) or", "    dev.fehlt_normal = False or", 'STROMHEIZUNG_V1: fehlt im Plan -> bleibt stehen'),
    ("            elif waerme_bauart(self.g) == 'raum' and st_.startswith('ABGELEHNT'):", "            elif False:", 'STROMHEIZUNG_V1: abgelehnt -> bleibt an'),
    ("        return ende(ids, 'Speicherheizung laedt nach Plan'", "        return ende([], 'Speicherheizung laedt nach Plan'", 'STROMHEIZUNG_V1: Nachtspeicher aus statt an'),
    ('                    if (g == nn and st == no and hm is not None and waerme_bauart(self.g) ', '                    if (False and waerme_bauart(self.g) ', 'STROMHEIZUNG_V1: Zuruecknehmen von Hand gilt nicht'),
    ('bis_ is not None and t <= bis_ - self.ablauf_s() + WAERME_LUECKE_S):', 'bis_ is not None):', 'STROMHEIZUNG_V1: der Schutz in HA gilt als Hand'),
    ("zl.get('ab') if zl and not waerme_bauart(g) else None", "zl.get('ab') if zl else None", 'STROMHEIZUNG_V1: Zeilen-Sperre laesst das Haus kalt'),
    ("elif art == 'absicht' and waerme_bauart(g) == 'speicher':", "elif art == 'absicht':", 'STROMHEIZUNG_V1: ziel absicht an jedem Schalter'),
    ("    if T <= unten or zn.get('g_boiler_heizt') and T < oben:", "    if False:", 'WARMWASSER_PLAN_V1: Untergrenze'),
    ("zn.get('g_boiler_heizt') and T < oben", "False", 'WARMWASSER_PLAN_V1: heizt bis eigen_c'),
    ("        if wort == 'vorladen' and T is not None and e is not None and T < e:", "        if False:", 'WARMWASSER_PLAN_V1: angefangenes Laden bricht ab'),
    ("    if T <= unten or zn.get('g_ruhe_heizt') and T < oben:", "    if False:", 'RUHE_AUS_V1: Untergrenze'),
    ("zn.get('g_ruhe_heizt') and T < oben", "False", 'RUHE_AUS_V1: heizt fertig'),
    ("            return [], 'Fuehler liefert keine Temperatur -- wartet'\n        return ids[:1]", "            return [], 'Fuehler liefert keine Temperatur -- wartet'\n        return []", 'RUHE_AUS_V1: ohne Temperatur aus'),
    ("        zn['g_boiler_heizt'] = False\n        if wort", "        zn.pop('g_boiler_heizt', None)\n        if wort", 'WARMWASSER_PLAN_V1: der Merker bleibt stehen'),
    ("    zn['g_ruhe_heizt'] = False\n    return None", "    zn.pop('g_ruhe_heizt', None)\n    return None", 'RUHE_AUS_V1: der Merker bleibt stehen'),
    ("-min(h, RUHE_SONNE_K) if", "-h if", 'RUHE_AUS_V1: nimmt die Sonne nie'),
    ("{'schutz.starts_tag': None, ", "{", 'RUHE_AUS_V1: zu viele Starts, das Wasser bleibt kalt'),
    ("        if ruhe[0] is not None and not on_ids:", "        if ruhe[0] is not None:", 'RUHE_AUS_V1: nimmt die zweite Stufe weg'),
    ("dev.ausfall(z) if erg.get('betrieb') == 'scharf' or dev._nur_technisch(erg, z) else None", "None", 'RUHE_AUSFALL_V1: der Kanal sagt nichts'),
    ("dev.ausfall(z) if erg.get('betrieb') == 'scharf' or dev._nur_technisch(erg, z) else None", "dev.ausfall(z)", 'RUHE_AUSFALL_V1: auch ohne Automatik'),
    (" or any(kz.get('hand_seit') for kz in (zustand.get('g_kontakte') or {}).values()):", ":", 'RUHE_AUSFALL_V1: ueberstimmt eine Hand'),
    ("        self._ruhe_zurueck(zustand, t, hin)\n", "", 'RUHE_AUSFALL_V1: haelt Home Assistant fuer eine Hand'),
    ("lc - vor >= RUHE_AUSFALL_S\n", "True\n", 'RUHE_AUSFALL_V1: nimmt jede Hand als Ausfall'),
    ("                and all(h - vor >= RUHE_AUSFALL_S for h in hand)):", "                ):", 'RUHE_AUSFALL_V1: vergisst eine Hand von vor dem Ausfall'),
    ("if (s_ == 1 and fuehrt and zustand", "if (s_ == 1 and zustand", 'RUHE_AUSFALL_V1: uebernimmt ohne Automatik'),
    ("        elif grund and self._laedt_ohne_app():", "        elif False:", 'RUHE_AUSFALL_V1: nach einer Luecke off'),
    ("L = self._ohne_app(self._unsere_nicht_normal(zustand))", "L = self._unsere_nicht_normal(zustand)", 'RUHE_AUSFALL_V1: beim Beenden off'),
    ("            if fall == 'SCHUTZ':   # RUHE_AUSFALL_V1", "            if True:   # RUHE_AUSFALL_V1", 'RUHE_AUSFALL_V1: Automatik aus laesst sie laufen'),
    ("not in (E.get('teile') or {}) and self._laedt_ohne_app()\n", "not in (E.get('teile') or {}) and False\n", 'RUHE_AUSFALL_V1: Fehler der Regel, das Wasser wird kalt'),
    ("setdefault('g_ruhe_fehl', jz_) >= RUHE_AUSFALL_S", "setdefault('g_ruhe_fehl', jz_) >= 0", 'RUHE_AUSFALL_V1: jeder Aussetzer eines Fuehlers startet sie'),
    ("(getattr(self, 'automatik_aus', False) and not getattr(self, 'mensch_aus', True) and", "(False and", 'RUHE_AUSFALL_V1: in der Selbstsperre zaehlt das Laden als Hand'),
    ("t - zn['g_ruhe_ohne'] < RUHE_AUSFALL_S", "False", 'RUHE_AUSFALL_V1: jeder Aussetzer des Fuehlers im Speicher startet sie'),
    ("    zn['g_ruhe_ohne'] = None\n", "", 'RUHE_AUSFALL_V1: Aussetzer des Fuehlers zaehlen zusammen'),
    ("z.get('g_ruhe_e') == self._entity() and ", "", 'RUHE_AUSFALL_V1: ein ausgetauschtes Geraet gilt als gefuehrt'),
    ("            zustand.pop('g_ruhe_fehl', None)\n", "            pass\n", 'RUHE_AUSFALL_V1: Aussetzer zaehlen zusammen'),
    ("                    and not getattr(self, 'mensch_aus', True))", "                    )", 'RUHE_AUSFALL_V1: wer sie ausschaltet, bekommt sie nicht aus'),
    (".get(name) or {}).get('von') != 'Motor'\n        return motor_scharf_grund", ".get(name) or {}) is not None\n        return motor_scharf_grund", 'RUHE_AUSFALL_V1: die eigene Sperre gilt als Mensch, das Wasser wird kalt'),
    ("        if sp.get('alle_aus'):\n            return False\n", "", 'RUHE_AUSFALL_V1: kaputte scharf-Datei gilt als Mensch'),
    ("        if sp.get('not_aus') is not None:\n            return True\n        if sp.get('alle_aus')", "        if sp.get('alle_aus')", 'RUHE_AUSFALL_V1: Not-Aus zaehlt nicht als Mensch'),
    ("        return motor_scharf_grund(name) is not None   # kein", "        return False   # kein", 'RUHE_AUSFALL_V1: ohne Eintrag'),
    ("        if self._nur_technisch(erg, z0):", "        if False:", 'RUHE_AUSFALL_V1: die eigene Sperre stellt sie auf off'),
    ("        if not darf and z0.pop('g_ruhe_t', None) is not None:", "        if False:", 'RUHE_AUSFALL_V1: das Aus eines Menschen wird vergessen'),
    ("            if self.uebernahme and vor is not None:\n                zustand['g_ruhe_t'] = t", "            if False:\n                zustand['g_ruhe_t'] = t", 'RUHE_AUSFALL_V1: war nur das Geraet weg, gilt eine Hand als Home Assistant'),
    ("        if self.uebernahme:\n            zustand['g_ruhe_t'], z", "        if True:\n            zustand['g_ruhe_t'], z", 'RUHE_AUSFALL_V1: auch wer nur zusieht, fuehrt'),
    ("'geraet_aus_merk', 'ausfall'):", "'geraet_aus_merk'):", 'RUHE_AUSFALL_V1: ein uebersprungener Lauf vergisst es'),
    ("    if zu.get('urlaub') is True:\n        from basis", "    if False:\n        from basis", 'RUHE_AUS_V1: Urlaub'),
    ("    if T is None or e is None:\n        zn['g_boiler", "    if e is None:\n        zn['g_boiler", 'WARMWASSER_PLAN_V1: ohne Temperatur an'),
    ("T, e = ww.temperatur(werte, w.get('fuehler'), t)", "T, e = ww.temperatur(werte, w.get('fuehler'))", 'WARMWASSER_PLAN_V1: Fuehler schweigt'),
    ("(ww.WEG_C, ww.WEG_C + 5.0) if weg else", "(ww.WEG_C, ww.WEG_C + 5.0) if False else", 'WARMWASSER_PLAN_V1: Urlaub'),
    ("    if quelle == 'gern' and plan_traegt:", "    if False:", 'WARMWASSER_PLAN_V1: vorladen fragt nach dem Ueberschuss'),
    ("(0.0 if an[k['id']] else -min(h, 0.5)) if laedt", "(0.0 if an[k['id']] else -h) if laedt", 'WARMWASSER_PLAN_V1: Schaltabstand beim Vorladen'),
    ("(0.0 if an[k['id']] else -min(h, 0.5)) if laedt", "(h if an[k['id']] else -min(h, 0.5)) if laedt", 'WARMWASSER_PLAN_V1: heizt ueber die Wunschtemperatur hinaus'),
    ("soll if heiss is None else max(soll, heiss)", "soll", 'WARMWASSER_PLAN_V1: Ziel gegen Legionellen'),
    ("RAUM_ALTER_H if waerme_bauart(g) == 'raum' or wa_ is not None else None", "RAUM_ALTER_H if waerme_bauart(g) == 'raum' else None", 'WARMWASSER_PLAN_V1: der Fuehler bleibt stehen'),
    ("else None, wa_ is not None)", "else None, False)", 'WARMWASSER_PLAN_V1: Fahrenheit'),
    ("wa_.get('netz') is True or heiss is not None or", "True or", 'OHNE_NETZ_V1: vorladen aus dem Netz'),
    ("wa_.get('netz') is True or heiss is not None or", "wa_.get('netz') is True or", 'OHNE_NETZ_V1: Legionellen an der Frist'),
    ("1 if laedt else k_, k_)", "k_)", 'OHNE_NETZ_V1: Heizstab bei viel Sonne'),
    (" or art == 'absicht' and wasser_block(g) is not None:", ":", 'WARMWASSER_PLAN_V1: ohne Fuehler'),
    ("stufe_max = len(ids) if heiss is not None else 1", "stufe_max = len(ids)", 'WARMWASSER_PLAN_V1: Heizstab nur gegen Legionellen'),
    ("wa_ is not None and not nur_ueberschuss(g)", "wa_ is not None", 'WARMWASSER_PLAN_V1: nur Ueberschuss gilt weiter'),
    ("(WASSER_ZUSAETZE if wasser_block(self.g) is not None else WAERME_ZUSAETZE", "(WAERME_ZUSAETZE", 'WARMWASSER_PLAN_V1: Zusaetze abgelehnt'),
    ("    folge = STUFE_FOLGE and stufe_max < len(ids)", "    folge = False", 'STUFE_FOLGE_V1: die Folge der Stufen'),
    ("        einzeln = einzeln_schwelle(g) if f is not None else None", "        einzeln = None", 'KONTAKT_EINZELN_V1: der kleine erst ab der Schwelle des grossen'),
    ("        weniger = sum(gross[:n]) - zieht", "        weniger = 0.0", 'KONTAKT_EINZELN_V1: die Schwelle der Stufe statt der des Kontakts'),
    ("return max(zieht, ein[n - 1] - weniger), max(zieht, aus[n - 1] - weniger)", "return ein[n - 1] - weniger, aus[n - 1] - weniger", 'KONTAKT_EINZELN_V1: unter der eigenen Leistung'),
    ("        if ziel[i] in zu or i in wartet or f <", "        if ziel[i] in zu or f <", 'KONTAKT_EINZELN_V1: der pausierende haelt den anderen auf'),
    ("(aus if all(an.get(j) for j in on + [i]) else ein):", "(aus if an.get(i) else ein):", 'KONTAKT_EINZELN_V1: beide zusammen schon an der Ausschaltschwelle'),
    ("if an[i] or not any(an[j] and j not in traegt and _mindestlauf_bis(zn, j, t, P) is not None for j in ids)]", "]", 'KONTAKT_EINZELN_V1: zu dem, den der Mindestlauf haelt, geht einer dazu an'),
    ("            if einzeln and will:   # KONTAKT_EINZELN_V1", "            if False:   # KONTAKT_EINZELN_V1", 'KONTAKT_EINZELN_V1: die Reserve nach dem grossen'),
    ("        on = [i for i in on if an[i] or ziel[i] not in haelt]", "        pass", 'STUFE_FOLGE_V1: keine zweite Stufe zu der, die der Mindestlauf haelt'),
    ("if an[i] or ziel[i] not in haelt]", "if an[i] or not haelt]", 'STUFE_FOLGE_V1: der Mindestlauf nur am selben Fuehler'),
    ("if i in berechtigt or any(j in berechtigt and ziel[j] == ziel[i] for", "if i in berechtigt or any(j in berechtigt for", 'STUFE_FOLGE_V1: nur am selben Fuehler'),
    ("    if not m:\n        return eigen_nenn_w(g, werte, t)", "    if not m:\n        return 0.0", 'EIGEN_NENN_V1: ohne Messung Nennleistung'),
    ("        p = math.floor((min(v, f) - L['abstand_w']) / L['schritt_w']) * L['schritt_w']", "        p = math.floor((f - L['abstand_w']) / L['schritt_w']) * L['schritt_w']", 'LEISTUNG_V1: runter sofort'),
    ('        if nicht_rauf and p > ist_w:', '        if False:', 'LEISTUNG_V1: ohne neue Messung nicht rauf'),
    ("    p = min(max(p, L['unten_w']), max(L['max_w'], L['unten_w']))\n    if laeuft", "    p = max(p, L['unten_w'])\n    if laeuft", 'LEISTUNG_V1: nie ueber die hoechste Leistung'),
    ('        if e not in LS_EINHEITEN:', '        if False:', 'LEISTUNG_V1: fremde Einheit stellt nie'),
    ("{'W': 1.0, 'kW': 0.001, '%': 100.0 / mx}[e]", "{'W': 1.0, 'kW': 1.0, '%': 100.0 / mx}[e]", 'LEISTUNG_V1: kW'),
    ("        if gw is not None and abs(ist - gw) > tol and kz.get('geschrieben') == 'on'", "        if False and kz.get('geschrieben') == 'on'", 'LEISTUNG_V1: fremder Wert ist Hand'),
    ("                    if st == nn and self.uebernahme and (waerme_bauart(self.g) or bezug_zaehlt(", "                    if False and (waerme_bauart(self.g) or bezug_zaehlt(", 'HAND_ENDE_V1: danach nicht gleich wieder Hand'),
    ("(eigen or (neu_ and self.uebernahme and not kz.get('geschrieben')))", "(eigen)", 'LEISTUNG_V1: Zustand verloren'),
    ("(eigen or (neu_ and self.uebernahme and not kz.get('geschrieben')))", "(eigen or neu_)", 'LEISTUNG_V1: ohne Freigabe nie unserer'),
    ("        eigen = self.uebernahme and ist is not None and ist > 0.5 and any(", "        eigen = False and any(", 'LEISTUNG_V1: spaet gemeldete eigene Werte'),
    ("            if (_zahl(a.get('min')) or 0.0) > 0:", "            if False:", 'LEISTUNG_V1: ohne 0 nie einschalten'),
    ("        if ist_ is None or abs(ist_ - self._ls_p) > 0.5 or 'um' not in L:", "        if True:", 'LEISTUNG_V1: Wiederholen macht die Messung nicht alt'),
    ("            u['aus_w'] = [max(_zahl(x) or 0.0, self._ls_unten) for x in u['aus_w']]", "            pass", 'LEISTUNG_V1: aus nie unter der kleinsten Leistung'),
    ("            u['ein_w'] = [max(_zahl(x) or 0.0, self._ls_unten + L['abstand_w']) for x in u['ein_w']]", "            pass", 'LEISTUNG_V1: an nie unter der kleinsten Leistung'),
    ("math.ceil(L['unten_w'] / ra - 1e-6) * ra", "L['unten_w']", 'LEISTUNG_V1: kleinste Leistung auf dem Raster'),
    ("min(max(0.0, sum(W)), hoch * 1.1 + 50.0)", "max(0.0, sum(W))", 'LEISTUNG_V1: stehengebliebene Messung'),
    ("    return _frisch(werte, eid, t, minuten) or (lr is not None", "    return _frisch(werte, eid, t, minuten) or (False and lr is not None", 'BEZUG_V1: last_reported'),
    ('    if ba:   # BETRIEBSART_V1: die Stufe steht', '    if False:   # BETRIEBSART_V1: die Stufe steht', 'RESERVE_BEZUG_V1: Vorrang mit Betriebsart'),
    ('if isinstance(w2, list) else (_zahl(w2) or 0.0) if n else 0.0', '* 0 if isinstance(w2, list) else 0.0', 'RESERVE_BEZUG_V1: Nennleistung der Betriebsart'),
    ("                    merk[g2.get('id')] = True", '                    pass', 'RESERVE_BEZUG_V1: kein Pendeln an der Schwelle'),
    ('        return max(0.6 * st / self.faktor(z)', '        return max(1.0 * st / self.faktor(z)', 'LEISTUNG_V1: eine Stufe daneben ist Hand'),
    ('                if k_ in self._z and not isinstance(self._z[k_], dict):', '                if False:', 'LEISTUNG_V1: kaputter Merker'),
    ('        um = None if um is not None and um > t else um', '        um = um', 'LEISTUNG_V1: Uhr zurueckgestellt'),
    ("    if M['spaet'] is not None and t - frist > FRIST_ZU_SPAET_S and", "    if False and", 'FRIST_LUECKE_V1: Sofortstart nach der Luecke'),
    ("    if wort in ('gern', 'vorladen') and ab_ is not None and 'frist_ab' not in zu_ and (", "    if False and (", 'FRIST_LUECKE_V1: der alte Plan startet'),
    ("(t < ab_ + FRIST_LUECKE_S or (", "(False or (", 'FRIST_LUECKE_V1: ein Plan ohne Startzeit gleich nach der neuen Frist'),
    (" or (_t((az.get('zusatz') or {}).get('start')) or t) < ab_ - FRIST_ZU_SPAET_S)", ")", 'FRIST_LUECKE_V1: der alte Plan startet nach zehn Minuten'),
    ("frist_ab=anm.get('frist_ab'), geplant_t=None,", "frist_ab=anm.get('frist_ab'),", 'FRIST_LUECKE_V1: der alte Start gilt ohne Plan weiter'),
    ("    plan_seit = max(_zahl(M.get('wartet_seit')) or t, ab_ or 0.0)", "    plan_seit = _zahl(M.get('wartet_seit')) or t", 'FRIST_LUECKE_V1: keine Wartezeit auf den neuen Plan'),
    ("        if t - M['spaet_seit'] < FRIST_LUECKE_S:", "        if True:", 'FRIST_LUECKE_V1: ohne neue Frist nie ein Start'),
    ("    if not start_darf(z, t) and not (fest_ and t >= frist):", "    if False:", 'START_ZEITEN_V1: der Treiber verlaesst sich auf den Plan'),
    ("elif not (M.get('strom_da') or M.get('ueber')", "elif False and not (M.get('strom_da') or M.get('ueber')", 'START_ZEITEN_V1: beschlossen gilt als gestartet'),
    ("            M['strom_da'] = True\n", "            pass\n", 'START_ZEITEN_V1: ein Lauf wird am Ende der Startzeit angehalten'),
    ("        if w_ and not fs and not start_darf(z, t) and", "        if False and", 'START_ZEITEN_V1: eine Sperre laesst die Maschine nachts los'),
    ("    if not start_darf(z, t) and not (fest_ and t >= frist):", "    if not start_darf(z, t) and True:", 'START_ZEITEN_V1: jetzt starten wartet'),
    ("    if not start_darf(z, t) and not (fest_ and t", "    if not start_darf(z, t) and not (t", 'START_ZEITEN_V1: die Frist startet auch ausserhalb'),
    ("    frist = frist if sp_ is None else sp_\n", "", 'START_ZEITEN_V1: der spaeteste Start verpasst die Startzeit'),
    (" and (not S or start_spaet(z, max(t, x - dauer_min * 60.0), t) is not None)", "", 'START_ZEITEN_V1: die Frist rueckt nicht weiter'),
    ("max(e - START_RAND_S, v, ab)", "e", 'START_ZEITEN_V1: kein Rand vor dem Ende'),
    (" + (' Start ' + ','.join('%s-%s' % tuple(p) for p in S) if isinstance(S, list) and S else '')", "", 'START_ZEITEN_V1: neue Startzeiten rechnen nicht neu'),
    ("FRIST_LUECKE and not anm.get('fertig_bis') and", "FRIST_LUECKE and", 'FRIST_LUECKE_V1: eine feste Zeit rueckt weiter'),
    ("anm.get('von') != 'popup' and not popup_k and not dr_ and", "anm.get('von') != 'popup' and not dr_ and", 'FRIST_LUECKE_V1: eine Zeit aus dem Popup rueckt weiter'),
    ("update(seit=M.get('seit'), spaetester=_iso_lokal(M['spaet']))", "update(seit=M.get('seit'))", 'FRIST_LUECKE_V1: der Motor erfaehrt den spaetesten Start nicht'),
    ("'frist_statt', 'frist_ab', 'frist_wahl', 'dauer_min'", "'frist_statt', 'frist_wahl', 'dauer_min'", 'FRIST_LUECKE_V1: frist_ab geht verloren'),
    (' or self._wartet_einmal(zustand):', ':', 'WARTET_LUECKE_V1: nach der Luecke laeuft die Maschine los'),
    (' and not spaet_) or', ') or', 'WARTET_LUECKE_V1: fehlt sie im Plan, bleibt sie fuer immer aus'),
    ("        M.update(phase='laeuft', start=t)   # sie laeuft jetzt an", "        pass   # sie laeuft jetzt an", 'WARTET_LUECKE_V1: der Plan ist wieder da und schaltet aus'),
    ('            a = popup_anmeldung(self.g, self._werte, t, zustand)', '            a = None', 'WARTET_LUECKE_V1: im Popup angemeldet zaehlt nicht'),
    ('        if gm_ is not None and t < gm_:', '        if False:', 'WARTET_LUECKE_V1: ein gescheiterter Plan laesst sie los'),
    ("        return x.code == 403\n", "        return False\n", 'NICHT_GESENDET_V1: abgewiesen zaehlt als gesendet'),
    ("        return x.code == 403\n", "        return True\n", 'NICHT_GESENDET_V1: jeder HTTP-Fehler zaehlt als nicht gesendet (doppelter Start)'),
    ("isinstance(getattr(x, 'reason', None), ConnectionRefusedError)", "isinstance(getattr(x, 'reason', None), OSError)", 'NICHT_GESENDET_V1: abgerissene Verbindung zaehlt als nicht gesendet'),
    ("                if fs_nicht_gesendet(x):\n                    raise\n", "", 'NICHT_GESENDET_V1: abgewiesenes Aufwecken sieht aus wie geweckt'),
    ("            except OSError as x:   # WECK_ANTWORT_V1", "            except ZeroDivisionError as x:   # WECK_ANTWORT_V1", 'WECK_ANTWORT_V1: ein Fehler beim Aufwecken bricht ab'),
    ("        fs_dauer_lernen(g, werte, zn, t, aktiv, sst)\n", '', 'LAUF_DAUER_V1: lernt nichts'),
    ("'ganz': r_ is not None and 0 <= t - r_ <= FS_DAUER_LUECKE_S}", "'ganz': True}", 'LAUF_DAUER_V1: Anfang nicht gesehen zaehlt'),
    ("(FS_DAUER_ANTEIL if sst in FS_ENDE else 1.0)", "FS_DAUER_ANTEIL", 'LAUF_DAUER_V1: abgebrochen zaehlt'),
    ("(FS_DAUER_ANTEIL if sst in FS_ENDE else 1.0)", "(0.0 if sst in FS_ENDE else 1.0)", 'LAUF_DAUER_V1: abgebrochen mit gemeldetem Ende zaehlt'),
    ("list(S_.get('schlaf') or FS_SCHLAF)] else None", "list(S_.get('schlaf') or FS_SCHLAF)] else t", 'LAUF_DAUER_V1: der Rest nach einer Unterbrechung zaehlt als ganzer Lauf'),
    ("L['pause'] <= 3 * FS_DAUER_LUECKE_S", "True", 'LAUF_DAUER_V1: eine lange Pause zaehlt mit'),
    ("steht_ and (not fs_programm(g) or not prog or jetzt_.get('programm') == prog)", "steht_", 'GERAET_MELDET_V1: wieder eingeschaltet vergisst es die Dauer des gewaehlten Programms'),
    ("{'um': t, 'was': dict(alt, **W)}", "{'um': t, 'was': dict(W)}", 'GERAET_MELDET_V1: ein Aussetzer der Restzeit loescht sie'),
    ("_t(zu_.get('frist_ab')) != ab_", "False", 'FRIST_WAHL_V1: der Plan zur alten Frist startet'),
    ("anm.get('frist_wahl') or anm.get('laenge')", "anm.get('frist_wahl')", 'LAENGE_V1: nach der Antwort Kurz laesst die Steckdose ohne Plan los'),
    ("gew_ = bool(anm.get('frist_wahl') or anm.get('laenge'))", "gew_ = False", 'FRIST_WAHL_V1: ohne Plan laesst die Steckdose trotz gewaehlter Frist los'),
    ("if 0 <= t - (_zahl(m.get('um')) or 0.0) <= MELDET_ALT_S and (prog is None or was.get('programm') == prog) else {}", "if 0 <= t - (_zahl(m.get('um')) or 0.0) <= MELDET_ALT_S else {}", 'GERAET_MELDET_V1: die Restzeit eines anderen Programms gilt'),
    ("0 <= t - (_zahl(m.get('um')) or 0.0) <= MELDET_ALT_S and", "0 <= t and", 'GERAET_MELDET_V1: Uraltes gilt'),
    ("            if f is None or not FS_DAUER_MIN[0] <= x * f", "            f = f or 1.0\n            if not FS_DAUER_MIN[0] <= x * f", 'GERAET_MELDET_V1: ohne Einheit geraten'),
    ("            f = {'min': 1.0, 'h': 60.0, 's': 1 / 60.0}.get(u)", "            f = {'min': 1.0, 'h': 1.0, 's': 1.0}.get(u)", 'GERAET_MELDET_V1: Stunden als Minuten'),
    ("rest = round(rest + min(max([0.0] + mehr), LAUF_MEHR * rest), 1)", "pass", 'GERAET_MELDET_V1: was es zuletzt ueberzog, zaehlt nicht'),
    ("min(max([0.0] + mehr), LAUF_MEHR * rest)", "max([0.0] + mehr)", 'GERAET_MELDET_V1: ein Ausreisser verlaengert ohne Grenze'),
    ("    if K:\n        return rest, min(K)[2]", "    if K:\n        return rest, max(K)[2]", 'LAUF_MERKEN_V1: der unaehnlichste Lauf'),
    ("return d + (0.0 if a.get('trocken') == b.get('trocken') else 1.0)", "return d", 'LAUF_MERKEN_V1: die Trockenstufe zaehlt nicht'),
    ("if len(q) >= 2 and p > 0 else None", "if len(q) >= 9 and p > 0 else None", 'GERAET_MELDET_V1: die Prognose hilft nie'),
    ("    if not M.get('ganz') or t - um_ > LAUF_LUECKE_S or not", "    if not", 'LAUF_MERKEN_V1: ein Lauf ohne Anfang zaehlt'),
    ("not (zu_ende and (soll is None or m >= FS_DAUER_ANTEIL * soll) or soll is not None and m >= soll)", "False", 'LAUF_MERKEN_V1: abgebrochen zaehlt'),
    ("    if not lesbar:\n        return\n    M = zn", "    M = zn", 'LAUF_MERKEN_V1: ein Aussetzer beendet den Lauf'),
    ("            dev.umfeld['meldet'] = meldet_lesen(name)", "            pass", 'GERAET_MELDET_V1: der Treiber liest die Sensoren nicht'),
    ("    E.update(((umfeld or {}).get('meldet') or {}).values())", "    pass", 'GERAET_MELDET_V1: die Sensoren werden nicht abgefragt'),
    ("{'dauer_min': d_, 'dauer_von': 'geraet'} if d_ is not None else {}", "{}", 'GERAET_MELDET_V1: der Kanal nennt die Dauer nicht'),
    ("if t + dauer_min * 60.0 <= x and (jetzt_fb", "if (jetzt_fb", 'FRIST_WAHL_V1: eine Frist, die nicht zu schaffen ist'),
    ("(jetzt_fb is None or abs(x - jetzt_fb) >= 60)", "True", 'FRIST_WAHL_V1: die Frist, die schon gilt'),
    (" and (not S or start_spaet(z, x - dauer_min * 60.0, t) is not None))", ")", 'FRIST_WAHL_V1: ohne die erlaubten Startzeiten'),
    ("                    teile['einmal']['fristen'] = fr_[:4]", "                    pass", 'FRIST_WAHL_V1: der Kanal gibt es nicht weiter'),
    ("not E.get('smartgrid') or str(_state(werte, E['smartgrid'])).lower() != 'on'", "False", 'SMARTSTART_V1: die eigene Startvorwahl wird gestartet'),
    ("        if smart and not _fs_tuer(werte, b):", "        if False:", 'SMARTSTART_V1: ohne MobileStart nie bereit'),
    ("        if smart and not _fs_tuer(werte, b):", "        if smart:", 'SMARTSTART_V1: startet bei offener Tuer'),
    ("    if smart_da and str(st) == FS_SMART:", "    if False:", 'SMARTSTART_V1: Warten gilt als Ruhe, nach einem Befehl ohne Lauf kommt der naechste'),
    ("            teile['fernstart']['smart'] = ", "            _x = ", 'SMARTSTART_V1: der Motor erfaehrt das Ende nicht'),
    ("isinstance(S, dict) or fs_programm(g) or str(", "isinstance(S, dict) or str(", 'SMARTSTART_V1: auch Geraete mit eigenem Programm'),
    ("                    teile['einmal']['selbst'] = _iso_lokal(M['selbst'])", "                    pass", 'SMARTSTART_V1: niemand sagt, dass es selbst startet'),
    ("0 <= t - sn_ < FRIST_LUECKE_S", "False", 'SMARTSTART_V1: neu eingestellt startet es zur alten Frist'),
    ("0 <= t - sn_ < FRIST_LUECKE_S:   # SMART", "True:   # SMART", 'SMARTSTART_V1: neu eingestellt wartet es ewig auf den Motor'),
    ("        elif _zahl(M.get('smart_neu')) is None:   # am", "        else:   # am", 'SMARTSTART_V1: wandert das gemeldete Ende, wartet es immer weiter'),
    ("'regeln', 'smart', 'smart_war') if e.get(k)", "'regeln') if e.get(k)", 'SMARTSTART_V1: anmeldung.json verschweigt, mit welchem Ende der Motor rechnet, und der alte Plan startet'),
    ("anm.get('smart') or anm.get('smart_war')", "anm.get('smart')", 'SMARTSTART_V1: auf dem Handy gewaehlt, dann am Geraet neu eingestellt: die alte Frist startet'),
    (" and not (M or {}).get('ueber') and not 0 <= t - dl_", " and not 0 <= t - dl_", 'SMARTSTART_V1: haengt der Status, gilt der Lauf zu frueh als fertig'),
    ("w > fw and not ruht ", "w > fw ", 'SMARTSTART_V1: eine Leistungsspitze gilt als Lauf'),
    ("if smart['start'] is not None else M.get('selbst')", "if True else 0", 'SMARTSTART_V1: der eigene Start geht verloren'),
    ("                M['smart_ab'] = t   #", "                pass   #", 'SMARTSTART_V1: neu eingestellt ohne Bedenkzeit'),
    ("    if smart_da and str(st) == FS_SMART:", "    if str(st) == FS_SMART:", 'SMARTSTART_V1: auch ohne SmartGrid-Sensor keine Ruhe'),
    ("            steht_ = smart is not None or sst in", "            steht_ = sst in", 'SMARTSTART_V1: die gemeldete Dauer geht verloren'),
    ("('binary_sensor' if k == 'smartgrid' else 'sensor')", "'sensor'", 'SMARTSTART_V1: SmartGrid wird nicht gelesen'),
    ("                teile['laengen'] = le_", "                pass", 'LAENGE_V1: der Kanal nennt die Laeufe nicht'),
    ("lauf_merken(zn, t, False, True, w, bis=M['unter_seit'])", "pass", 'LAENGE_V1: das Ende am Stecker fehlt'),
    ("    if (PG or anm.get('dauer_von')) and 0 < (_zahl(anm.get('dauer_min')) or 0) <= 24 * 60:", "    if False:", 'LAUF_DAUER_V1: nach dem Umwaehlen rechnet die Frist mit der Dauer des alten Plans'),
    ("    M['dauer_gemessen'] = fs_dauer(g, zn, ", "    M['dauer_gemessen'] = M.get('dauer_gemessen') or fs_dauer(g, zn, ", 'LAUF_DAUER_V1: im Popup bleibt die Dauer des alten Programms haengen'),
    ("    dauer = max(dauer, M['dauer_gemessen'] or 0.0)", "    pass", 'LAUF_DAUER_V1: das Popup kennt die gemessene Dauer nicht'),
    ("    return max(L) if L and fs_programm(g) else None", "    return min(L) if L and fs_programm(g) else None", 'LAUF_DAUER_V1: der kuerzeste statt des laengsten'),
    ("            laeuft = fernstart_lage(g2, werte, None, 0.0)[0]\n", '            pass\n', 'RESERVE_FS_V1: der Status eines Fernstarts zaehlt nicht'),
    ("not any(_zahl(_roh(werte, x)) is not None for x in (m if isinstance(m, list) else [m]) if x):\n        try:   # RES", "True:\n        try:   # RES", 'RESERVE_FS_V1: die Messung geht vor'),
    ('        if netto:   # RESERVE_BEZUG_V1\n', '        if False:\n', 'RESERVE_BEZUG_V1: Anlaufschwelle frei'),
    ('            if not reicht and will and not laeuft:', '            if False:', 'RESERVE_BEZUG_V1: nur, wenn es reicht'),
    ('umfeld, teile, eig - netz - akku, merk) if', 'umfeld, teile, eig, merk) if', 'RESERVE_BEZUG_V1: frei ohne Netz'),
    ("            offen, laden = [k.get('ziel') for k in K if k not in an]", "            offen, laden = [k.get('ziel') for k in K]", 'RESERVE_BEZUG_V1: Speicher der naechsten Stufe'),
    ("            if soll is not None and vorladen and z.get('plus_k') is not None:", '            if False:', 'RESERVE_BEZUG_V1: vorladen'),
    ('        eigen = self.uebernahme and ist is not None', '        eigen = ist is not None', 'LEISTUNG_V1: nicht freigegeben -> nie unseres'),
    ('        S.append([self._ls_ziel, self.uhr()])\n        self.speichern()', '        self.speichern()\n        S.append([self._ls_ziel, self.uhr()])', 'LEISTUNG_V1: Sendung vor dem Dienst gemerkt'),
    ('                    S = S[i:]\n', '                    pass\n', 'LEISTUNG_V1: ueberholte Sendungen sind Hand'),
    ("        hoch = max([ist] + [x[0] for x in L.get('sendungen') or []])", '        hoch = ist', 'LEISTUNG_V1: Zahl spaet gezeigt'),
    ('        if ist is not None:   # erst ein lesbarer Wert entscheidet', '        if True:   # erst ein lesbarer Wert entscheidet', 'LEISTUNG_V1: erst ein lesbarer Wert'),
    ('        if um is not None and nw and _zahl(', '        if jung and nw and _zahl(', 'LEISTUNG_V1: stehendes Netz erhoeht nie'),
    ("and not je_soll:\n                will = False\n", "and not je_soll:\n                pass\n", 'RESERVE_BEZUG_V1: warm genug braucht nichts'),
    ("            w, laeuft = max(0.0, ein[n] - eig), False", "            pass", 'RESERVE_BEZUG_V1: naechste Stufe'),
    ('        if neu or (w > 0 and (um is None or t - um >= w - 5.0)):', '        if neu:', 'LEISTUNG_V1: Wert regelmaessig neu senden'),
    ('            if mx is not None:\n                w = min(w, mx)\n            if st:', '            if st:', 'LEISTUNG_V1: nie ueber max der Entity'),
    ('                w = math.floor(w / st + 1e-6) * st', '                w = w', 'LEISTUNG_V1: Raster der Entity'),
    ('    v = max(0.0, eig - netz - akku - res)', '    v = max(0.0, max(0.0, -netz) + eig - res)', 'BEZUG_V1: Bezug und Akku zaehlen ab'),
    ("            akku += max(0.0, x_ * (-1.0 if f_ == -1 else 1.0))", '            pass', 'AKKUS_ALLE_V1: Entladung der uebrigen Akkus'),
    ("            weg = weg or n_", '            pass', 'AKKUS_ALLE_V1: unlesbar -> aus'),
    ("    elif R.get('akku_fehlt'):", '    elif False:', 'AKKUS_ALLE_V1: Akku ohne Entladeleistung -> aus'),
    ("        if d.get('platz') == 'auto':", '        if False:', 'AKKUS_ALLE_V1: das Auto zaehlt nicht'),
    ("anlage_mod.faktor('d2.batterie_w') if", '1 if', 'AKKUS_ALLE_V1: Vorzeichen des Standorts'),
    ("        if e not in LS_EINHEITEN and self.einheit_alt in LS_EINHEITEN:", '        if False:', 'EINHEIT_WEG_V1: der Wert bleibt lesbar'),
    ("            E['soll'], E['stufe'], E['grund'] = dict((k_, 'off') for k_ in E['soll']), 0, 'aus: Einheit", "            _x = dict((k_, 'off') for k_ in E['soll']), 0, 'aus: Einheit", 'EINHEIT_WEG_V1: aus mit Grund'),
    ("            p_w = 0.0\n        if p_w > 0:", '            pass\n        if p_w > 0:', 'EINHEIT_WEG_V1: ohne Einheit nur aus'),
    ('    elif akku is None:\n        grund =', '    elif False:\n        grund =', 'BEZUG_V1: Akku unlesbar -> aus'),
    ("        n['woraus']['gern']['ueberschuss'].update({'netz_w': e, 'netz_faktor': anlage_mod.faktor('netz.w')})", "        n['woraus']['gern']['ueberschuss'].update({'netz_w': e})", 'NETZ_ROLLE_V1: Vorzeichen des Standorts'),
    ("        if not NETZ_ROLLE or not isinstance(ue, dict) or ue.get('netz_w'):", '        if True:', 'NETZ_ROLLE_V1: Rolle statt leerem netz_w'),
    ('        begrenzt = not da and bool(ziel)', '        begrenzt = False and bool(ziel)', 'LEISTUNG_V1: das Geraet begrenzt selbst'),
    ("            an = an and so.get(k['id']) == 'on'", "            an = so.get(k['id']) == 'on'", 'BETRIEBSART_V1: Soll als Praefix'),
    ('(s_ is not None and gw is not None and st != gw)', 'False', 'BETRIEBSART_V1: kleinere Stufe (auch normal) von Hand ist Hand'),
    ('(s_ is not None and gw is not None and st != gw)', '(s_ not in (None, 0) and gw is not None and st != gw)', 'BA_HAND_NORMAL_V1: normal von Hand ist Hand'),
    ('        if st == vl[0] and t - vl[1] <= BA_SPAET_S:', '        if False:', 'BA_SPAET_V1: spaet angekommene eigene Betriebsart gehoert uns'),
    ("            if kz.get('geschrieben') != z_:", '            if False:', 'BETRIEBSART_V1: die neue Betriebsart gehoert ganz uns'),
    ("        return S.index(st) + 1\n    return 'fremd'\n", '        return S.index(st) + 1\n    return 0\n', 'BETRIEBSART_V1: fremde Betriebsart ist nicht normal'),
    ("        if self._k((daten or {}).get('entity_id')) is not None:\n            raise IOError", '        if False:\n            raise IOError', 'BETRIEBSART_V1: gedachter Kontakt nie als Dienst'),
    # TAKT_NORMAL_AN_V1 (Paket 13, M1 der Zweitpruefung)
    ('    if zf and not ohne_fenster and not nan_t and not any(',
     '    if zf and not ohne_fenster and not any(', 'TAKT_NORMAL_AN Zeitfenster haelt gegen an'),
    ("        elif soll[k] == 'on' and not an.get(k) and not nan_t:   # TAKT_NORMAL_AN_V1",
     "        elif soll[k] == 'on' and not an.get(k):   # TAKT_NORMAL_AN_V1", 'TAKT_NORMAL_AN Pause und Starts halten gegen an'),
    ('    nan_t = TAKT_NORMAL_AN and normal_an(g)',
     '    nan_t = TAKT_NORMAL_AN', 'TAKT_NORMAL_AN auch ohne normal an'),
    # TREIBER_GERAET_V5 (Paket 13): EINMAL_V1, NORMAL_AN_V1, QUELLEN_V1, PROBE_AKKU_START_V3
    ("        return ende(ids, 'keine Anmeldung -- Normalzustand (an)')",
     "        return ende([], 'keine Anmeldung -- Normalzustand (an)')", 'EINMAL ohne Anmeldung aus statt an'),
    ("        return ende([], 'wartet auf den Start %s' % _hhmm(st_) if st_ is not None else 'wartet auf den Start')",
     "        return ende(ids, 'wartet auf den Start %s' % _hhmm(st_) if st_ is not None else 'wartet auf den Start')", 'EINMAL Wort aus haelt nicht aus'),
    ("    if fs and anm.get('von') == 'erkannt' and not dr_ and 0 <= t - max(", "    if False and 0 <= t - max(", 'BEDENKZEIT_V1: startet gleich nach der Uebernahme'),
    (", _zahl((zn.get('g_programm') or {}).get('wahl_neu')) or 0.0) < FS_BEDENK_S:", ", 0.0) < FS_BEDENK_S:", 'BEDENKZEIT_V1: umgewaehlt zaehlt nicht'),
    ('    if t >= frist:   # Frist: spaetestens jetzt starten',
     '    if False:   # Frist: spaetestens jetzt starten', 'EINMAL Frist wirkt nicht'),
    ("    if M.get('phase') == 'laeuft':   # an bis fertig; nie abschalten, solange es laeuft",
     "    if M.get('phase') == 'laeuft' and False:   # an bis fertig; nie abschalten, solange es laeuft", 'EINMAL ein laufendes Geraet wird abgeschaltet'),
    ("            if t - M['unter_seit'] >= fmin * 60.0:",
     "            if t - M['unter_seit'] >= fmin * 6.0:", 'EINMAL fertig zu frueh'),
    ('        elif hand and laeuft_k:',
     '        elif False:', 'EINMAL Hand zaehlt nicht als Start'),
    ("        return ende(ids, 'kein frischer Plan -- Normalzustand (an)')", "        return ende([], 'kein frischer Plan -- Normalzustand (an)')", 'EINMAL nicht frisch aus statt an'),
    ("        dev.umfeld['anmeldung'], am = anmeldung_lesen(name)",
     "        dev.umfeld['anmeldung'], am = None, None", 'EINMAL Anmeldung nie gelesen'),
    ("    if not isinstance(obj, dict) or obj.get('fassung') != ANMELDUNG_FASSUNG or not isinstance(obj.get('stellwege'), dict):\n        return None, 'anmeldung.json fremd",
     "    if not isinstance(obj, dict) or not isinstance(obj.get('stellwege'), dict):\n        return None, 'anmeldung.json fremd", 'EINMAL fremde Fassung angenommen'),
    ("    return bool(NORMAL_AN and sch.get('art') == 'schalter' and sch.get('normal') == 'an' and not sch.get('profil'))",
     "    return bool(NORMAL_AN and sch.get('art') == 'schalter' and sch.get('normal') == 'an')", 'NORMAL_AN auch fuer Profil-Geraete'),
    ("                    r.append((k['entity'], no, k['id']))",
     "                    r.append((k['entity'], 'off', k['id']))", 'NORMAL_AN Rueckzug stellt aus statt an'),
    ("            return ende(ids if nan else [], 'keine frische Absicht -- Normalzustand')",
     "            return ende([], 'keine frische Absicht -- Normalzustand')", 'NORMAL_AN Normalzustand der Regel aus'),
    ('    if normal_an(g):   # NORMAL_AN_V1: der Normalzustand ist an\n        K_',
     '    if False:   # NORMAL_AN_V1: der Normalzustand ist an\n        K_', 'NORMAL_AN FEHLER stellt aus'),
    ("                elif st != g and (g is not None or st == nn) and not kz.get('hand_seit'):",
     "                elif st != g and (g is not None or st == 'on') and not kz.get('hand_seit'):", 'NORMAL_AN Hand bleibt fremdes an'),
    ('        elif soc >= max(w_, ug):',
     '        elif soc >= w_:', 'QUELLEN Untergrenze des Hauses uebergangen'),
    ("        if R.get('optimierung') == 'netz':",
     '        if False:', 'QUELLEN optimierung netz wirkungslos'),
    ('        elif pr <= w_:',
     '        elif pr >= w_:', 'QUELLEN Preisvergleich verdreht'),
    ("    elif quelle == 'gern' and isinstance(ue, dict) and q_gern:",
     "    elif quelle == 'gern' and isinstance(ue, dict) and q_gern and False:", 'QUELLEN PV-Ueberschuss begrenzt weiter'),
    ('        immer = immer or bool(q_noetig)',
     '        immer = immer', 'QUELLEN noetig ohne Quelle'),
    ("        dev.umfeld['rollen'] = quellen_rollen(anlage_mod)",
     "        dev.umfeld['rollen'] = {}", 'QUELLEN Rollen nie gelesen'),
    ('                        if e_ueber < e_lauf:',
     '                        if e_ueber < 0:', 'PROBE_AKKU_START_V3 Energie nicht geprueft'),
    ('                    if kap_ is None or not kap_ > 0:',
     '                    if False:', 'PROBE_AKKU_START_V3 Kapazitaet unlesbar startet'),
    ('                        e_ueber = (soc_p - max(res_p, fl_p if fl_p is not None else res_p)) / 100.0 * kap_',
     '                        e_ueber = (soc_p - res_p) / 100.0 * kap_', 'PROBE_AKKU_START_V3 Untergrenze vergessen'),
    ("            wu = akt if (E is not None and not E.get('fehler')) else", "            wu = akt if True else", 'FREMD_GRUND_V1: Fehler der Regel im Schatten verdeckt (U1c)'),
    ("        if E is None and dev._ok:   # FREMD, Rueckzug: Auskunft 'wuerde'", "        if False:   # FREMD, Rueckzug: Auskunft 'wuerde'", 'Schatten ohne gerechnete Formel (U1)'),
    ("                    self._vor_dienst()   # FREMD_HA_V1: vor JEDEM schreibenden Dienst", "                    pass", 'Profilschritt ohne FREMD vor dem Dienst (U1b)'),
    ("        except _FremdAbbruch as x:   # FREMD_REIN_V1: die HA-Regel ging an -- nichts mehr schreiben\n            WZ.pop('folge', None)", "        except _FremdAbbruch as x:   # FREMD_REIN_V1: die HA-Regel ging an -- nichts mehr schreiben\n            pass", 'FremdAbbruch laesst die Folge liegen (U1b)'),
    ("                if harmlos:\n                    grund = 'Heartbeat A faellig", "                if False:\n                    grund = 'Heartbeat A faellig", 'Heartbeat A trotz Motor-Stopp (S12b)'),
    ("_jfloat(_jstates(werte, e.get('soc')), 0.0) <", "_jfloat(_jstates(werte, e.get('soc')), 100.0) <", 'SoC unlesbar nicht hart (T6)'),
    ("    if lz is not None and t - lz > WP_LUECKE_S:", "    if False:", 'START_LUECKE_V1 (S12d)'),
    ("    pause = WP_PAUSE_MIN if pause is None else pause", "    pause = 0.0 if pause is None else pause", 'WP_PAUSE_MIN ohne schutz.pause_min (S12c)'),
    ("        if sp.get('not_aus') is not None and not wp:", "        if sp.get('not_aus') is not None:", 'WP_NOT_AUS_V1 scharf_grund'),
    ("        return (sp.get('not_aus') is not None and not wp) or", "        return (sp.get('not_aus') is not None) or", 'WP_NOT_AUS_V1 sofort'),
    ("'auskunft': list(GERAET_AUSKUNFT), 'nicht_verfuegbar': []}   # RANG_AUSKUNFT_V1", "'auskunft': [], 'nicht_verfuegbar': []}", 'RANG_AUSKUNFT_V1 aus'),
    ("if not gef >= P['ziel.gefaelle_min_k']:", "if not gef > P['ziel.gefaelle_min_k']:", 'L5 Gefaelle-Grenze'),
    ("noetig = hn is not None and zz['wert'] < hn and (immer or gern_frei)", "noetig = hn is not None and zz['wert'] <= hn and (immer or gern_frei)", 'L4 Ziel-Grenze'),
    ("gern_gilt = hg is not None and (not gg or gg[0] <= hg <= gg[1])", "gern_gilt = hg is not None", 'L7 gern_gueltig'),
    ("r = (t - lc) >= _zahl(b['seit_min']) * 60.0", "r = True", 'L7/L14 seit_min'),
    ("            except _Fehler as e_:\n                P['_unlesbar.hoechstens.' + k] = str(e_)", "            except ValueError as e_:\n                P['_unlesbar.hoechstens.' + k] = str(e_)", 'L17 STUFE_EINZELN'),
    ("if not unl and b.get('frisch_min') is not None and not _frisch(werte, b['entity'], t, _zahl(b['frisch_min'])):", "if False:", 'L9 frisch_min'),
    ("return b.get('unlesbar') == 'wahr', True, text\n    if r and", "return False, True, text\n    if r and", 'unlesbar wahr/falsch'),
    ("gern_abs = wort in ('gern', 'vorladen') and", "gern_abs = wort in ('gern', 'vorladen', 'frei') and", 'L8 nur gern/vorladen'),
    ("            wort = 'frei'\n            teile['absicht']", "            wort = 'gern'\n            teile['absicht']", 'ohne_plan wie frei'),
    ("soll = soll if tief is None else min(soll, tief)", "soll = soll if tief is None else tief", 'URLAUB_ALLE_V1: waermer als sein Soll'),
    ("-min(h, 0.5)) if laedt else h if an[k['id']] else -min(h, RUHE_SONNE_K) if RUHE_AUS and gs_ruhe_aus(g) else -h)", "-min(h, 0.5)) if laedt else h)", 'B4 Hysterese'),
    ("plus = (P.get('ziel.plus_k') or 0.0) if vorladen else 0.0", "plus = 0.0", 'B4 Vorladen plus'),
    ("schwelle = ue['aus_w'][k - 1] if n_an >= k else ue['ein_w'][k - 1]", "schwelle = ue['ein_w'][k - 1]", 'B8 aus_w bei laufenden'),
    ("    on = (_stufe_folge(berechtigt, K) if folge else berechtigt)[:stufe_max]", "    on = (_stufe_folge(berechtigt, K) if folge else berechtigt)[-stufe_max:]", 'B9 Vorrang Listenfolge'),
    ("if heute is not None and mx is not None and heute >= mx:", "if heute is not None and mx is not None and heute > mx:", 'B5 Budget-Grenze'),
    ("mx = P.get('budget.max_kwh_vorladen') if vorladen else P.get('budget.max_kwh')", "mx = P.get('budget.max_kwh')", 'B5 Budget Vorladen'),
    ("        if will and not laeuft:\n            summe += w", "        if will:\n            summe += w", 'B6 Reserve laeuft'),
    ("v = max(0.0, max(0.0, -netz) - res + eig)", "v = max(0.0, -netz) - res + eig", 'B6 frei nie negativ'),
    ("        if L and t - L[-1][0] < 30.0:\n            L[-1] = [t, v]", "        if False:\n            L[-1] = [t, v]", 'B7 ein Wert je Minute'),
    ("if ts is None or not (t - ts) / 3600.0 < mh:", "if ts is None:", 'B3 max_alter_h'),
    ("if m is not None and ((ub_s is not None and ub_s != m) or (_t(m) is not None and _t(m) <= t)):", "if m is not None and (_t(m) is not None and _t(m) <= t):", 'H2 Merker je Ankunft'),
    ("im_fenster = fa is not None and fb is not None and fa <= t < fb and not (m is not None and m == ub_s)", "im_fenster = fa is not None and fb is not None and fa <= t < fb", 'H2 Vorheizen haelt'),
    ("            return fertig(klemm(b_eff + d), 'Urlaub mit Anhebung", "            return fertig(klemm(fw + d), 'Urlaub mit Anhebung", 'H7 Estrich im Urlaub'),
    ("        elif not im_fenster and wort != 'wert':\n            return fertig(rueck,", "        elif False:\n            return fertig(rueck,", 'H6 fertig erst mit Bestaetigung'),
    ("and abs(bs - bv) <= 10 and bst is not None and abs(bst - ist) <= TOL:", "and abs(bs - bv) <= 10:", 'H9 ETA zeigt den Wunsch'),
    ("        return fertig(ist, 'Hand: %s", "        return fertig(klemm(b_eff + d), 'Hand: %s", 'H8 Hand-Pause'),
    ("        self._vor_dienst()   # FREMD_HA_V1 (FREMD_REIN_V1): vor JEDEM schreibenden Dienst, ohne Ausnahme", "        pass", 'FREMD vor jedem Dienst'),
    ("            if st != 'off':\n                return 'FREMD", "            if st not in ('off', 'unavailable', None):\n                return 'FREMD", 'FREMD unavailable/fehlt'),
    ("st = self._fremd is None and self.art() != 'empfehlung' and not (self.g.get('schalten') or {}).get('profil') and not self._fremd_text", "st = self._fremd is None and self.art() != 'empfehlung'", 'Profil-Sperre / Hand bis Normal'),
    ("                if (g is None and self.uebernahme and self._fz is not None", "                if (g is None and self._fz is not None", 'Uebernahme nur scharf'),
    ("lc is not None and lc <= self._fz + 1.0", "lc is not None", 'S3 Uebernahme nur, was waehrend FREMD stand'),
    ("        if not self._fremd and self.uebernahme and self._fz is not None and not unberuehrt:   # UEBERGABE_ZAHL_V1", "        if False:   # UEBERGABE_ZAHL_V1", 'S4 Zahl: nach FREMD ist der Wunsch die Basis'),
    ("        unberuehrt = g0 is not None and abs(ist - g0) <= TOL", "        unberuehrt = False", 'R1 unberuehrt: Merker bleiben'),
    ("                    if st_.startswith('OK'):   # RUECKZUG_STATUS_V1", "                    if False:   # RUECKZUG_STATUS_V1", 'R4 Status waehrend der Karenz'),
    ("        elif sp_.get('scharf_aufruf') or rueckzug:   # RUECKZUG_V1", "        elif False:   # RUECKZUG_V1", 'M1 RUECKZUG ueberhaupt'),
    ("        elif sp_.get('scharf_aufruf') or rueckzug:   # RUECKZUG_V1", "        elif True:   # RUECKZUG_V1", 'M1 RUECKZUG nur mit --scharf oder --rueckzug'),
    ("        if not self._ok or not sp_ or self._fremd:   # FREMD_REIN_V1", "        if not self._ok or not sp_:   # FREMD_REIN_V1", 'N1 Nachsorge nie bei FREMD'),
    ("            if self._fremd and g is not None and st != g:   # FREMD_REIN_V1", "            if False:   # FREMD_REIN_V1", 'N1 FREMD: Merker vergessen (Schalter)'),
    ("        x = None if dev._fremd else dev.ablauf(z)", "        x = dev.ablauf(z)", 'N1 kein Ablauf in FREMD (Kanal)'),
    ("if (dev.art() == 'zahl' and not dev._fremd) else None", "if dev.art() == 'zahl' else None", 'N1 basis leer in FREMD (Kanal)'),
    ("        if self._fremd and g is not None and abs(ist - g) > TOL and not (vw is not None", "        if False and g is not None and abs(ist - g) > TOL and not (vw is not None", 'N1 FREMD: Merker vergessen (Zahl)'),
    ("if (dev._werte and not dev._fremd) else {}", "if dev._werte else {}", 'N1 stellt_hier leer in FREMD'),
    ("            if fall == 'RUECKZUG' and self.art() == 'zahl' and gesendet and ok:", "            if fall == 'RUECKZUG' and self.art() == 'zahl' and gesendet:", 'N5 Zahl vergessen erst nach Bestaetigung'),
    ("            if not sofort and (self._jetzt or self.uhr()) - seit < RUECKZUG_KARENZ_S:", "            if False:", 'N6 Karenz'),
    (" or bool(wp and rahmen.nur_zeigen_wp(sp)) or name in", " or name in", 'NZ1 Nur zeigen: die Waermepumpe wartet die Karenz ab'),
    ("            sofort = getattr(self, 'motor_sofort', False) or not sp_.get('steller_passt')", "            sofort = False", 'N6 sofort bei Not-Aus/Eintrag false/Steller'),
    ("            if z0.pop('g_darf_nicht_seit', None) is not None:", "            if False:", 'N6 Uhr beginnt neu'),
    ("ab.get('fassung') == BASIS_FASSUNG and _zahl(ab.get('basis')) is not None", "_zahl(ab.get('basis')) is not None", 'basis.json nur eigene Fassung'),
    ("        darf = erg.get('betrieb') == 'scharf'\n        if not self._ok or not sp_ or self._fremd:", "        darf = True\n        if not self._ok or not sp_ or self._fremd:", 'Nachsorge nur hinter der Dreifach-Sperre'),
    ("            if st not in ('on', 'off'):   # KONTAKT_EINZELN_V1\n", "            if st not in ('on', 'off'):   # KONTAKT_EINZELN_V1\n                return False\n", 'M2 ein unlesbarer Kontakt blockiert nicht'),
    ("                if k['id'] in self._unlesbar or k['id'] in self._pausiert:   # KONTAKT_EINZELN_V1 / HAND_KONTAKT_V1", "                if k['id'] in self._unlesbar:   # KONTAKT_EINZELN_V1 / HAND_KONTAKT_V1", 'M3 Hand ruht je Kontakt'),
    ("                    self._pausiert[k['id']] = kz.get('hand') or 'Hand'", "                    self._pausiert = dict((x['id'], 'Hand') for x in self.kontakte())", 'M3 Hand pausiert nur diesen Kontakt'),
    ("                zustand['g_sperr_zeile'] = self._zeile", "                pass", 'Zeilen-Sperre nach dem Herzschlag'),
    ("        for k in ('formel', 'folge', 'meldung', 'profil', 'teile', 'zeuge', 'satz_werte'):", "        for k in ('profil', 'teile'):", 'UEBERSPRUNGEN_FELDER_V1 die Auskunft bleibt'),
    ("'teile', 'zeuge', 'satz_werte'):", "'teile', 'zeuge'):", 'SATZ_WERT_V1 uebersprungen behaelt sie'),
    ("satz_werte(dev.g, dev._werte) if dev._werte else None   # SATZ_WERT_V1\n        x = None if dev._fremd else dev.ablauf(z) ", "None\n        x = None if dev._fremd else dev.ablauf(z) ", 'SATZ_WERT_V1 fehlt am Schalter'),
    ("satz_werte(dev.g, dev._werte) if dev._werte else None   # SATZ_WERT_V1\n        x = None if dev._fremd else (dev", "None\n        x = None if dev._fremd else (dev", 'SATZ_WERT_V1 fehlt an der WP'),
    ("        x = _roh(werte, e, a) if isinstance(e, str) else None\n", "        x = (_z(werte, e) or {}).get('state') if isinstance(e, str) else None\n", 'SATZ_WERT_V1 Unlesbares und Attribut'),
    ("        if isinstance(ba, dict) and not ba.get('attribut'):\n", "        if False:\n", 'SATZ_WERT_V1 der Schalter des Grundwerts'),
    ("        erg['werte_von'] = alt.get('werte_von') or alt.get('stand')", "        erg['werte_von'] = alt.get('stand')", 'UEBERSPRUNGEN_FELDER_V1 werte_von bleibt'),
    ("    if f and f.get('art') == 'isg_nach' and (st != 'on' or harmlos or", "    if f and f.get('art') == 'isg_nach' and (harmlos or", 'ZP SOLL 1 isg_nach nur bei Kontakt an'),
    ("t - (_zahl(f.get('begonnen')) or t) > ISG_FOLGE_MAX_S):   # ISG_PRUEF_V1 (ZP SOLL 1)", "False):   # ISG_PRUEF_V1 (ZP SOLL 1)", 'ZP SOLL 1 isg_nach hoechstens 60 s'),
    ("and P < PS and Z.get('akku_hart_seit') is None):   # ISG_PRUEF_V1", "and P < PS):   # ISG_PRUEF_V1", 'ZP KANN 2 nicht bei Akku-Frist'),
    ("    return (_t(k.get('werte_von') or k.get('stand'))", "    return (_t(k.get('stand'))", 'ZP SOLL 3 Reihenfolge ab dem echten Lauf'),
    ("and Z.get('herz') != minute and Z.get('isg_pruef') != minute and not harmlos", "and Z.get('herz') != minute and not harmlos", 'ISG_PRUEF_V1 einmal je Minute'),
    ("and Z.get('herz') != minute and Z.get('isg_pruef') != minute and not harmlos", "and Z.get('isg_pruef') != minute and not harmlos", 'ISG_PRUEF_V1 nicht in der Heartbeat-Minute'),
    ("Z.get('isg_pruef') != minute and not harmlos\n", "Z.get('isg_pruef') != minute\n", 'ISG_PRUEF_V1 nie bei Motor-Stopp'),
    ("                and st == 'on' and aktiv == 'on' and not f_an and P is not None", "                and st == 'on' and aktiv == 'on' and P is not None", 'ISG_PRUEF_V1 nicht bei Freigabe'),
    ("and not f_an and P is not None and PS is not None and P < PS and Z.get('akku_hart_seit') is None):   # ISG_PRUEF_V1", "and not f_an and Z.get('akku_hart_seit') is None):   # ISG_PRUEF_V1", 'ISG_PRUEF_V1 nur unter der Decke'),
    ("        gleich = (abs(a_ - b_) <= 0.01) if", "        gleich = (a_ == b_) if", 'ISG_PRUEF_V1 Toleranz'),
    ("        if s_ is None or str(s_) in ('unknown', 'unavailable', ''):\n            continue", "        if s_ is None:\n            continue", 'ISG_PRUEF_V1 unlesbar zaehlt nicht'),
    ("        L = [s for s in (prof.get('halten') or {}).get('ein') or [] if isinstance(s, dict) and s.get('dienst') in ISG_DIENSTE]", "        L = list((prof.get('halten') or {}).get('ein') or [])", 'ISG_PRUEF_V1 nur die Lauf-Werte'),
    ("WP_STOPPBAR = ('ein', 'halten_ein', 'totmann', 'isg_nach')", "WP_STOPPBAR = ('ein', 'halten_ein', 'totmann')", 'ISG_PRUEF_V1 Stopp unterbricht isg_nach'),
    ("                    tl.max_s = min(GERAET_MAX_S, rest)", "                    tl.max_s = GERAET_MAX_S", 'Zeitbudget: Rest je Geraet'),
    ("    if sp.get('not_aus') is not None:\n        return None\n    a, _g = rahmen.json_lesen(pfad)", "    a, _g = rahmen.json_lesen(pfad)", 'absicht_roh Not-Aus'),
    ("        w_, _u, tx = bedingung(sz['freigabe'], werte, t, fm)\n        if not w_:\n            teile['steht'] = 'Freigabe'   # RUHT_V1\n            return ende(ids if nan else [], 'aus von Hand: %s' % tx)", "        w_, _u, tx = bedingung(sz['freigabe'], werte, t, fm)\n        if False:\n            return ende(ids if nan else [], 'aus von Hand: %s' % tx)", 'Freigabe (aus von Hand)'),   # V5: Stelle eindeutig (EINMAL_V1 hat eine zweite Freigabe)
    ("        if (wo.get('noetig') or {}).get('ohne_plan'):\n            wort = 'frei'", "        if True:\n            wort = 'frei'", 'ohne Absicht Normalzustand (ohne_plan false)'),
    ("            if b is not None and g is not None and ist is not None and abs(ist - g) <= TOL and abs(g - b) > TOL:\n                r.append((eid, b, None))", "            if b is not None and ist is not None and abs(ist - b) > TOL:\n                r.append((eid, b, None))", 'nur eigene Werte (Zahl)'),
    ("            self._dienst(eid, ziel, gesendet)\n                if kid is not None:", "            self._dienst(eid, ziel, gesendet, True)\n                if kid is not None:", 'Beenden nie bei FREMD'),
    ("        if name in (sp.get('aus') or {}):\n            return sp['aus'][name]", "        if False:\n            return sp['aus'][name]", 'motor_scharf_grund aus-Eintrag'),
    ("                    if rest < 2.0:", "                    if False:", 'Zeitbudget ueberspringen'),
    ("            R = sorted(R, key=lambda g_: _kanal_stand(ordner, g_['stellweg']))", "            R = list(R)", 'S5 Reihenfolge nach Alter (Selbsttest prueft _kanal_stand)'),
    ("                    elif st == nn:   # HAND_KONTAKT_V1", "                    elif True:   # HAND_KONTAKT_V1", 'Hand nur fremdes An'),   # V5: NORMAL_AN_V1 (nn = 'on' ohne normal an)
    ("    dev.umfeld = umfeld_bauen(geraete if geraete is not None else [g], absicht_roh(ap, t), t.timestamp())", "    dev.umfeld = umfeld_bauen(geraete if geraete is not None else [g], a, t.timestamp())", 'Umfeld ohne scharf.json'),
    ("                if (b is not None and b >= t and not spaet_) or self._wartet_einmal(zustand):\n                    kz['bis'] = t + self.ablauf_s()", "                if True:\n                    kz['bis'] = t + self.ablauf_s()", 'Herzschlag-Ablauf'),
    ("        sw['nicht_scharf'] = 'Motor: %s' % motor_aus\n    a, _ga", "        pass\n    a, _ga", 'scharf.json des Motors'),
    ("        if not (isinstance(e, dict) and e.get('scharf') is True):\n            return OHNE_EINTRAG", "        if False:\n            return OHNE_EINTRAG", 'GERAETE_SCHARF_V1 opt-in'),
    ("if gilt:\n                return {'ok': True, 'wort': None, 'roh': {'test': text}", "if False:\n                return {'ok': True, 'wort': None, 'roh': {'test': text}", 'TEST_SPERRE'),
    ("    sw['hand_pause_s'] = hm * 60.0 if hm is not None and hm >= 0 else 0.0", "    sw['hand_pause_s'] = 0.0", 'L13 hand_min'),
    ("        for g in ([] if einmal else R):   # EINMAL_OHNE_BEENDEN_V1", "        for g in R:   # EINMAL_OHNE_BEENDEN_V1", 'EINMAL_OHNE_BEENDEN_V1 kein Beenden'),
    # TREIBER_GERAET_V3: die WP
    ("    return bool(sch.get('profil')) and z.get('art') == 'speicher' and z.get('regel') in WP_REGELN", "    return bool(sch.get('profil')) and z.get('art') == 'speicher'", 'V3 PROFIL_SPERRE faellt nur fuer eine bekannte Regel'),
    ('        s_kurz = ss is not None and t - ss >= WP_START_KURZ_S and plan', '        s_kurz = ss is not None and t - ss >= WP_START_KURZ_S', 'V3 30 s nur mit frischem Plan'),
    ('        s_lang = ss is not None and t - ss >= WP_START_LANG_S', '        s_lang = ss is not None and t - ss >= WP_START_LANG_S - 60', 'V3 Startbedingung 7 min'),
    ("    vd_aus_lang = vd == 'off' and vd_lc is not None and t - vd_lc >= pause * 60.0", "    vd_aus_lang = vd == 'off' and vd_lc is not None and t - vd_lc >= 25 * 60.0", 'V3 Mindestpause 30 min'),
    ('        p_ok = P is not None and PA is not None and P < PA', '        p_ok = P is not None and PA is not None and P <= PA', 'V3 Puffer unter der Startschwelle'),
    ("        if lang('puffer_ueber_seit', WP_PUFFER_HART_S):", "        if lang('puffer_ueber_seit', 0):", 'V3 Stopp hart Puffer seit 1 min'),
    ("_jfloat(_jstates(werte, e.get('entlade_w')), 999.0) > WP_AKKU_ENTLADE_W", "_jfloat(_jstates(werte, e.get('entlade_w')), 0.0) > WP_AKKU_ENTLADE_W", 'V3 Z124 tote Quelle stoppt'),
    ("    seit('weich_tief_seit', f_an and elev < WP_SONNE_GRAD)", "    seit('weich_tief_seit', f_an)", 'V3 weich: 2 min nur bei Sonne < 10 Grad'),
    ("        elif satt_faellig:\n            sa['bewertet'] = True\n            rl =", '        elif satt_faellig:\n            rl =', 'V3 satt einmal bewertet'),
    ('            if rl >= zi - WP_SATT_K or un >= WP_SATT_UNTEN_C:', '            if rl > zi - WP_SATT_K or un >= WP_SATT_UNTEN_C:', 'V3 SATT_ZIEL Grenze'),
    ("rl = _jfloat(_jstates(werte, e.get('ruecklauf')), 99.0)", "rl = _jfloat(_jstates(werte, e.get('ruecklauf')), 0.0)", 'V3 toter Fuehler = satt'),
    ("        if akt is None and minute % WP_HERZ_MIN == 0 and Z.get('herz') != minute:", "        if akt is None and minute % WP_HERZ_MIN == 1 and Z.get('herz') != minute:", 'V3 Heartbeat an Minute % 5'),
    ("        if akt is None and minute % WP_HERZ_MIN == 0 and Z.get('herz') != minute:", '        if akt is None and minute % WP_HERZ_MIN == 0:', 'V3 Heartbeat einmal je Minute'),
    ("            totmann = st == 'on' and aktiv == 'on' and f_an and not harmlos", "            totmann = st == 'on' and aktiv == 'on' and not harmlos", 'V3 Totmann nur bei Freigabe an'),
    ('(f_an and fs is not None and t - fs >= WP_C_FREIGABE_S)', '(f_an and fs is not None and t - fs >= 0)', 'V3 Zweig C Freigabe seit 20 min'),
    ("    if f and f.get('art') == 'ein' and t - (_zahl(f.get('begonnen')) or t) > WP_EIN_VERWERFEN_S:", '    if False:', 'V3 Folge ein aelter 10 min verwerfen'),
    ("            for x in ('folge', 'lauf', 'totmann_bis'):\n                if WZ.pop(x, None) is not None:", '            for x in ():\n                if WZ.pop(x, None) is not None:', 'V3 FREMD: Merker vergessen'),
    ("        return {K: 'on'} if (not self._fremd and L.get('unser') and", "        return {K: 'on'} if (not self._fremd and", 'V3 stellt_hier nur eigener Lauf'),
    ('            if self.uhr() >= wb:\n                self._bst_ist = v', '            if False:\n                self._bst_ist = v', 'V3 bestaetige Frist'),
    ("                f['naechst_ab'] = self.uhr() + ws if ws else self.uhr()", "                f['naechst_ab'] = self.uhr()", 'V3 warte_s Mindestabstand'),
    ('        if not sofort and t - seit < RUECKZUG_KARENZ_S:   # RUECKZUG_KARENZ_V1', '        if False:   # RUECKZUG_KARENZ_V1', 'V3 Rueckzug Karenz 5 min'),
    ("                if t < (_zahl(L.get('start')) or t) + ml * 60.0:", '                if False:', 'V3 Rueckzug nach dem Mindestlauf'),
    ("        if stopp and f.get('art') in WP_STOPPBAR:", '        if False:', 'V3 Stopp unterbricht Folge ein'),
    ("            ent = (s.get('entity_je_grund') or {}).get(f.get('grund'))", "            ent = (s.get('entity_je_grund') or {}).get('hart')", 'V3 Zaehler je Grund'),
    ("        if d == 'persistent_notification.create':\n            self._melden", '        if False:\n            self._melden', 'V3 Meldung in den Kanal statt HA'),
    ("        if self.uebernahme and _zahl(zustand.get('g_fremd_zuletzt')) is not None:   # Uebernahme", '        if False:   # Uebernahme', 'V3 Uebernahme der laufenden Sitzung'),
    ("    c_sofort = st == 'on' and aktiv == 'off'", '    c_sofort = False', 'V3 Manager aus: Zweig C sofort'),
    ('            if gilt:   # TEST_SPERRE_V1 (WP)', '            if False:   # TEST_SPERRE_V1 (WP)', 'V3 Test-Sperre WP'),
    ("        if st not in ('on', 'off'):   # HA-Neustart / unlesbar", '        if st is None:   # HA-Neustart / unlesbar', 'V3 Kontakt unlesbar: keine Entscheidung'),
    ("        if f and f.get('art') not in WP_HARMLOS:\n            WZ.pop('folge', None)", "        if False:\n            WZ.pop('folge', None)", 'V3 Rueckzug verwirft Folge ein'),
    ("            WZ['folge'] = {'art': a['folge'], 'schritt': 0,", "            WZ['folge'] = {'art': a['folge'], 'schritt': 1,", 'V3 Folge beginnt mit Schritt 1 (Lastabwurf)'),
    ("                if not ok and s.get('bei_fehler', 'abbrechen') != 'weiter':\n                    fehler = 'Folge", "                if False:\n                    fehler = 'Folge", 'V3 bei_fehler abbrechen'),
    # PROBE_V1 (TREIBER_GERAET_V4): je Regel der Probe ein Mutant
    ('    P = dict(e, aktiv=s_ <= t < b_, seit_t=s_, bis_t=b_)', '    P = dict(e, aktiv=s_ <= t, seit_t=s_, bis_t=b_)', 'PROBE_V1 aktiv nur bis zur Frist'),
    ('not 0.0 < b_ - s_ <= PROBE_MAX_S + 1.0:', 'not 0.0 < b_ - s_:', 'PROBE_V1 Frist hoechstens 60 min'),
    ("    if not isinstance(obj, dict) or obj.get('fassung') != PROBE_FASSUNG or", "    if not isinstance(obj, dict) or", 'PROBE_V1 fremde Fassung'),
    ("    if e.get('art') != art:\n        gr = 'Art", "    if False:\n        gr = 'Art", 'PROBE_V1 Art passt zum Geraet'),
    ('1 <= st <= n_kontakte)', '1 <= st)', 'PROBE_V1 stufe hoechstens Zahl der Kontakte'),
    ("    if not scharf:\n        return 'der Treiber darf nicht stellen: Aufruf", "    if False:\n        return 'der Treiber darf nicht stellen: Aufruf", 'PROBE_V1 nur scharf'),
    ("    if not os.path.exists(os.path.join(d, rahmen.MARKER)):\n        return 'der Treiber darf nicht stellen: Marker", "    if False:\n        return 'der Treiber darf nicht stellen: Marker", 'PROBE_V1 nur mit Marker'),
    ("    if ns is not None:\n        return 'der Treiber darf nicht stellen: nicht scharf", "    if False:\n        return 'der Treiber darf nicht stellen: nicht scharf", 'PROBE_V1 nicht_scharf/scharf.json'),
    ("    if sw.get('steller') != STELLER:\n        return 'der Treiber darf nicht stellen: Steller", "    if False:\n        return 'der Treiber darf nicht stellen: Steller", 'PROBE_V1 nur Steller ha_profil'),
    ("        if not fw:\n            teile['probe']", "        if False:\n            teile['probe']", 'PROBE_V1 Schalter: Freigabe gilt'),
    ('    if gesperrt and not trotz:', '    if False:', 'PROBE_V1 Schalter: Sperren gelten'),
    ("    trotz = pz.get('trotz_sperre') is True", '    trotz = False', 'PROBE_V1 Schalter: trotz_sperre'),
    ('P, grund, teile, ohne_fenster=True)', 'P, grund, teile, ohne_fenster=False)', 'PROBE_V1 Schalter: Zeitfenster entfaellt'),
    ("        if ph == 'laeuft' and not (E or {}).get('stufe'):", "        if False:", 'PROBE_V1 Kanal: Stufe 0 (Motor-Stopp, Herzschlag) ist abgelehnt'),
    ("    gleich = gleich and not any('Mindestlauf' in str(x)", "    gleich = gleich and not any('XMindestlauf' in str(x)", 'PROBE_V1 Kanal: endet, solange der Mindestlauf haelt'),
    ("    elif not isinstance(P, dict) or t >= ft + PROBE_FERTIG_S:\n        z.pop('g_probe', None)", "    elif False:\n        z.pop('g_probe', None)", 'PROBE_V1 Kanal: fertig verschwindet mit dem Eintrag'),
    ("    if PROBE and 'probe' in alt:   # PROBE_V1", "    if False:   # PROBE_V1", 'PROBE_V1 uebersprungen: probe bleibt'),
    ('            P_, dev.probe = dev.probe, None   # PROBE_V1', '            P_ = dev.probe   # PROBE_V1', 'PROBE_V1 wuerde nach der Regel ohne Probe'),
    ("            dev._zeile = 'probe:%s' % dev.probe.get('seit')", '            pass', 'PROBE_V1 Zeilen-Sperre je Auftrag'),
    ('        pw_ = b_eff + dl_ if lo <= b_eff + dl_ <= hi else b_eff - dl_', '        pw_ = b_eff + dl_', 'PROBE_V1 Zahl: ausserhalb Basis - delta'),
    ('        pw_ = klemm(pw_)', '        pw_ = pw_', 'PROBE_V1 Zahl: geklemmt'),
    ("        if zz.get('hand'):\n            teile['probe']", "        if False:\n            teile['probe']", 'PROBE_V1 Zahl: Hand gilt'),
    ('        dl_ = PROBE_DELTA if dl_ is None else dl_', '        dl_ = 0.0 if dl_ is None else dl_', 'PROBE_V1 Zahl: Vorgabe delta 10'),
    ('            f_an = False   # PROBE_WP_STOPP_V1: Netzbezug', '            pass   # PROBE_WP_STOPP_V1: Netzbezug', 'PROBE_V1 WP: Stopp-Freigabe im Probe-Lauf (Netz/Plan) aus'),
    ("        PZ['stopp_teile'] = [k_ for k_ in PROBE_WP_STOPP if (p_t or {}).get(k_) and not (PZ['trotz'] and k_ in PROBE_TROTZ)] or", "        PZ['stopp_teile'] = [k_ for k_ in () if (p_t or {}).get(k_)] or", 'PROBE_WP_STOPP_V1 Akku/Ziel/blind stoppen im Probe-Lauf'),
    ("or (['_halt'] if _state(werte, e.get('angehalten')) == 'on' else [])", "or []", 'PROBE_WP_STOPP_V1 angehalten wirkt im Probe-Lauf'),
    ('    l_aktiv = aktiv and p_lauf and (pb_ is None or t < pb_)', '    l_aktiv = aktiv and p_lauf', 'PROBE_V1 ZP SOLL 5: Ersatz-Probe verlaengert den Lauf nicht'),
    ("                elif soc_p < res_p:\n", "                elif False:\n", 'PROBE_AKKU_START_V2 Reserve'),
    ("                elif fl_p is not None and soc_p < fl_p:", "                elif False:", 'PROBE_AKKU_START_V2 Untergrenze'),
    ("                if soc_p is None:\n                    nein.append('Akku-Ladestand unlesbar')", "                if False:\n                    nein.append('Akku-Ladestand unlesbar')", 'PROBE_AKKU_START_V2 SoC unlesbar'),
    ("                res_p = 15.0 if w.get('akku_reserve') is None else w.get('akku_reserve')", "                res_p = 0.0", 'PROBE_AKKU_START_V2 Reserve aus ziel.w'),
    ("                E.pop('probe', None)\n                z['g_wp'].pop('probe', None)", "                pass\n                pass", 'PROBE_V1 ZP SOLL 3: wuerde ohne Probe-Merker'),
    ("            if (erg['probe'] or {}).get('phase') in ('laeuft', 'endet') and str(erg.get('status')).startswith('OK'):   # ZP SOLL 4\n", "            if False:   # ZP SOLL 4\n", 'PROBE_V1 ZP SOLL 4: Status der WP-Probe'),
    ("            if (erg['probe'] or {}).get('phase') in ('laeuft', 'endet') and str(erg.get('status')).startswith('OK'):   # ZP SOLL 4: nicht", "            if False:   # ZP SOLL 4: nicht", 'PROBE_V1 ZP SOLL 4: Status der Schalter-Probe'),
    ("                    nein.append('Puffer oder Stopp-Schwelle unlesbar')", "                    pass", 'PROBE_V1 ZP SOLL 7: Puffer unlesbar lehnt ab'),
    ("    aktiv = bool(P and P.get('aktiv') and not P.get('abgelehnt') and not P.get('gesperrt'))", "    aktiv = bool(P and P.get('aktiv') and not P.get('gesperrt'))", 'PROBE_V1 ZP SOLL 7: WP-Auftrag mit falscher Art'),
    ("        if PZ is not None and PZ['aktiv'] and not PZ['M'].get('gestartet') and (akt is None", "        if PZ is not None and PZ['aktiv'] and (akt is None", 'PROBE_V1 WP: ein Start je Auftrag'),
    ("                elif not vd_aus_lang:\n                    nein.append('Pause bis", "                elif False:\n                    nein.append('Pause bis", 'PROBE_V1 WP: Pause'),
    ("                if aktiv != 'on':\n                    nein.append('WP Manager", "                if False:\n                    nein.append('WP Manager", 'PROBE_V1 WP: Manager an'),
    ("                if e.get('angehalten') and _state(werte, e.get('angehalten')) != 'off':", "                if False:", 'PROBE_V1 WP: nicht angehalten'),
    ('                elif P > PS:', '                elif False:', 'PROBE_V1 WP: Puffer <= Stopp'),
    ('                if harmlos:\n                    nein.append(str(harmlos))', '                if False:\n                    nein.append(str(harmlos))', 'PROBE_V1 WP: kein Start bei Motor-Stopp'),
    ("                            WZ['lauf']['probe'] = True", "                            WZ['lauf']['probe'] = False", 'PROBE_V1 WP: lauf.probe'),
    ("            if t >= ls_ + ml_ * 60.0:\n                akt, grund = {'folge': 'aus', 'grund': 'probe'}", "            if True:\n                akt, grund = {'folge': 'aus', 'grund': 'probe'}", 'PROBE_V1 WP: Ende erst nach dem Mindestlauf'),
    ("        if PZ is not None and PZ['lauf'] and not PZ['lauf_aktiv'] and st == 'on'", "        if False and PZ is not None and PZ['lauf'] and not PZ['lauf_aktiv'] and st == 'on'", 'PROBE_V1 WP: Ende -> Folge aus'),
    ("            if st == 'on':\n                PZ['beob'] = True", "            if False:\n                PZ['beob'] = True", 'PROBE_V1 WP: fremder Lauf bleibt unberuehrt'),
    ("    elif P is None or t >= ft + PROBE_FERTIG_S:\n        Z.pop('probe', None)", "    elif False:\n        Z.pop('probe', None)", 'PROBE_V1 WP: fertig verschwindet mit dem Eintrag'),
    # TREIBER_GERAET_V6: PROBE_PAUSE_V1, KLARTEXT_PROBE_V1
    ("        w_ = _probe_pause_ende(ids[:k_], E['soll'], zn, P, t) if PROBE_PAUSE else None", "        w_ = None", 'PROBE_PAUSE_V1 Probe wartet die Pause ab'),
    ("    if ende is None or ende - t > PROBE_WARTE_MAX_S:", "    if ende is None:", 'PROBE_PAUSE_V1 hoechstens 10 min'),
    ("            probe_warte_frist(dev.probe, zw_, t.timestamp())", "            pass", 'PROBE_PAUSE_V1 Frist verschoben'),
    ("        neu = min(max(b_, w_ + (b_ - s_)), s_ + PROBE_WARTE_MAX_S + (b_ - s_))", "        neu = max(b_, w_ + (b_ - s_))", 'PROBE_PAUSE_V1 Frist hoechstens 10 min + Dauer'),
    ("                E['grund'] = 'Probe abgelehnt -- %s' % teile['probe']['grund']", "                pass", 'KLARTEXT_PROBE_V1 abgelehnt im Grund'),
    ("        z.pop('g_probe_warte', None)   # PROBE_PAUSE_V1", "        pass   # PROBE_PAUSE_V1", 'PROBE_PAUSE_V1 Merker weg mit dem Auftrag'),
    ("    if ps is None or dk < ps:\n        return dk, 'Plan", "    if True:\n        return dk, 'Plan", 'DECKE_EINE_V1 hoechstens die Einstellung'),
    ("    if not wp_plan_frisch(werte, ve, t):\n        return ps, 'Einstellung (kein frischer Plan)'", "    if False:\n        return ps, 'Einstellung (kein frischer Plan)'", 'DECKE_EINE_V1 nur mit frischem Plan'),
    ("and (not WP_DECKE_EINE or PS is None or P < PS)", "and True", 'DECKE_EINE_V1 kein Start ueber der Decke'),
    ("    PS, PSQ = wp_decke(g, werte, w, t)", "    PS, PSQ = (_num_ha(werte, _w_ent(g, 'puffer_stopp_kwh')) if _w_ent(g, 'puffer_stopp_kwh') else w.get('puffer_stopp_kwh')), 'x'", 'DECKE_EINE_V1 Decke des Plans gilt'),
    # ANSCHLUSS_LAST_V1
    ("        if n == 0 and will:", "        if False:", 'ANSCHLUSS_LAST_V1 wer wartet, sagt es den anderen'),
    ("        elif u['ab']:\n            text, will = u['text'], sorted(k for k in so if so[k] == 'on')[:1]\n            so = dict((k, 'off') for k in so)", "        elif False:\n            pass", 'ANSCHLUSS_LAST_V1 zu viel am Hausanschluss: es geht aus'),
    ("            while neu and anschluss.last_passt(u, self._start_w(neu, t)):", "            while False:", 'ANSCHLUSS_LAST_V1 ein Start wartet, bis er hineinpasst'),
    ("                text = None if M.get('frist') else anschluss.last_passt(u, w)", "                text = anschluss.last_passt(u, w)", 'ANSCHLUSS_LAST_V1 zur Frist startet die Maschine trotzdem'),
    ("                    M['phase'] = 'wartet'\n                    M.pop('start', None)", "                    pass", 'ANSCHLUSS_LAST_V1 die wartende Maschine bleibt angemeldet'),
    ("not einmal and any(k not in self._pausiert for k in an), fest", "not einmal and any(k not in self._pausiert for k in an), False", 'ANSCHLUSS_LAST_V1 der Mindestlauf geht zuletzt'),
    ("        E = self._anschluss_regel(E, zustand) if self.anschluss else E", "        pass", 'ANSCHLUSS_LAST_V1 die Regel laeuft im Treiber'),
    # WERT_ANGESAGT_V1 (Paket 51)
    ("WERT_ANGESAGT = True ", "WERT_ANGESAGT = False ", 'WERT_ANGESAGT_V1 ein anderer Wert wird erst angesagt'),
    ("ANSAGE_WERT if self._unsere_nicht_normal(zustand) else ANSAGE_GRUND", "ANSAGE_GRUND", 'ANSAGE_TEXT_V1 laeuft es schon, heisst es nicht Start'),
    ("ANSAGE_WERT if self._unsere_nicht_normal(zustand) else ANSAGE_GRUND", "ANSAGE_WERT", 'ANSAGE_TEXT_V1 beim Einschalten heisst es Start'),
    ("            erg.setdefault('angesagt', {})[e_] = w_", "            pass", 'WERT_ANGESAGT_V1 der Bericht nennt den alten und den neuen Wert'),
    ("for d_ in self._diff if U or d_[1] == 'on']", "for d_ in self._diff if d_[1] == 'off']", 'WERT_ANGESAGT_V1 Betriebsart: andere Stufe'),
    # TREIBER_GERAET_V18: GERAET_ANGESAGT_V1
    ("and a.get('raus'):   # WERT_ANGESAGT_V1", "and False:   # WERT_ANGESAGT_V1", 'WERT_ANGESAGT_V1 nach Ruhe beginnt die Hoechstdauer neu'),
    ("        if not offen:\n            for n in N:", "        if True:\n            for n in N:", 'GERAET_ANGESAGT_V1 erst ansagen, dann einschalten'),
    ("        return [(d_, d_[0], nn, None) for d_ in self._diff if d_[1] == nn]", "        return [(d_, d_[0], nn, None) for d_ in self._diff]", 'GERAET_ANGESAGT_V1 Schalter: zurueck wartet nie'),
    (" and (WERT_ANGESAGT or not self._unsere_nicht_normal(zustand))\n            return [(d_, d_[0], d_[1], b)] if neu else []", "\n            return [(d_, d_[0], d_[1], b)]", 'GERAET_ANGESAGT_V1 Zahl: zurueck wartet nie'),
    ("s_ >= B[n[1]]['seit'] + ANSAGE_NACH_S)]", "s_ >= B[n[1]]['seit'])]", 'GERAET_ANGESAGT_V1 der Bericht liegt erst am Ende des Laufs'),
    ("            if not ev_.waechter_frisch(tr, t)[0]:", "            if False:", 'GERAET_ANGESAGT_V1 ohne Integration wartet niemand'),
    ("t - a['zuletzt'] <= ANSAGE_ALT_S):", "True):", 'GERAET_ANGESAGT_V1 eine alte Ansage verfaellt'),
    ("if t - B[n[1]]['erst'] < ANSAGE_MAX_S and not", "if not", 'GERAET_ANGESAGT_V1 hoechstens fuenf Minuten'),
    ("                a = dict(a, seit=t, wert=w)", "                pass", 'GERAET_ANGESAGT_V1 ein neuer Wert wird neu angesagt'),
    ("        erg['stellt_hier'].setdefault(e_, w_)", "        pass", 'GERAET_ANGESAGT_V1 der Bericht nennt den Wert'),
    ("            erg['stufe'] = len(dev.kontakte()) if normal_an(dev.g) else 0", "            pass", 'GERAET_ANGESAGT_V1 angesagt ist noch nicht an'),
    ("else dict((e_, x_[1]) for e_, x_ in dev._angesagt.items() if dev.art() == 'zahl' and not dev._fremd)", "else {}", 'GERAET_ANGESAGT_V1 Zahl: Grundwert im Bericht'),
]


def mutanten():
    hier = os.path.abspath(__file__)
    basis = os.path.dirname(hier)
    quelle = open(hier, encoding='ascii').read()
    i = quelle.index('\nMUTANTEN = [')   # nur der Code vor der Liste wird verfaelscht
    code, rest = quelle[:i], quelle[i:]
    ok, fehl = 0, 0
    r0 = subprocess.run([sys.executable, '-B', hier, '--selbsttest'], capture_output=True, text=True, timeout=300)
    if r0.returncode != 0 or not r0.stdout.strip().endswith(' 0 FEHL'):   # die Gegenprobe: ohne Verfaelschung gruen, sonst zaehlt kein Mutant
        print('FEHL Grundlauf ohne Mutation ist nicht gruen: %s' % (r0.stdout.strip().splitlines() or [''])[-1])
        print('%s MUTANTEN: 0 ok / 1 FEHL' % FASSUNG)
        return 1
    for alt, neu, was in MUTANTEN:
        n = code.count(alt)
        if n != 1:
            print('FEHL Mutant %s: Stelle %d-mal gefunden' % (was, n))
            fehl += 1
            continue
        td = tempfile.mkdtemp(prefix='tg_mut_')
        try:
            os.makedirs(os.path.join(td, 'basis'))
            for f in ('__init__.py', 'treiber.py', 'treiber_entity.py', 'treiber_evcc.py', 'anschluss.py', 'wp_ha.py', 'akku_ha.py', 'warmwasser.py', 'geraet_satz.py'):   # treiber_evcc: waechter.json (GERAET_ANGESAGT_V1); die drei: ANSCHLUSS_LAST_V1
                shutil.copy2(os.path.join(basis, f), os.path.join(td, 'basis', f))
            with open(os.path.join(td, 'basis', 'treiber_geraet.py'), 'w', encoding='ascii') as fh:
                fh.write(code.replace(alt, neu) + rest)
            r = subprocess.run([sys.executable, '-B', os.path.join(td, 'basis', 'treiber_geraet.py'), '--selbsttest'], capture_output=True, text=True, timeout=300)
            letzte = (r.stdout.strip().splitlines() or [''])[-1]
            if r.returncode != 0 and ' 0 FEHL' not in letzte:
                ok += 1
            else:
                fehl += 1
                print('FEHL Mutant beisst nicht: %s (%s)' % (was, letzte))
        finally:
            shutil.rmtree(td, ignore_errors=True)
    print('%s MUTANTEN: %d ok / %d FEHL' % (FASSUNG, ok, fehl))
    return 1 if fehl else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
