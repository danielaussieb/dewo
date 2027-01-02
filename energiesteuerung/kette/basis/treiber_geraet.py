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
FASSUNG = 'TREIBER_GERAET_V38'   # V38 (Paket 79, 02.01.2027): FUEHLER_STILL_V1; aeltere Fassungen: ein/claude/geschichte/treiber_geraet.md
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
ENDE_RAND_S = 300.0   # ENDE_ECHT_V1: so weit rueckt das Ende mit, wenn ein Lauf laenger dauert als gedacht
FS_DAUER_LUECKE_S, FS_DAUER_MIN = 300.0, (10.0, 720.0)   # LAUF_DAUER_V1: Anfang und Ende gelten nur, wenn der Treiber kurz davor hinsah; was kuerzer oder laenger ist, war kein Lauf
FS_DAUER_ANTEIL = 0.4                      # LAUF_DAUER_V1: auch mit gemeldetem Ende (manche melden es nach einem Abbruch) mindestens dieser Teil des Erwarteten
FS_PAUSE = ('pause', 'rinse_hold')
MELDET = True   # GERAET_MELDET_V1 (26.12.2026): Restzeit, Programm und Einstellungen, die das Geraet schon vor dem Start meldet (motor/meldet.json: welche Entity was ist, sagt die Integration). Rueckweg: sed -i 's/^MELDET = True/MELDET = False/' basis/treiber_geraet.py
MELDET_DATEI, MELDET_FASSUNG = 'meldet.json', 'MELDET_V1'   # wie motor.py
MELDET_FELDER = ('programm', 'restzeit', 'temperatur', 'schleudern', 'trocken', 'prognose', 'smartgrid', 'start', 'ende')
SMARTSTART = True   # SMARTSTART_V1 (26.12.2026): Miele SmartStart -- am Geraet sind SmartGrid an, Programm und Zeit gewaehlt und Start gedrueckt; es wartet verriegelt auf das Signal von aussen und startet am Ende seiner Zeit
#   selbst. Dann ist es startbereit, auch ohne Fernstart (MobileStart), sobald sein Start-Knopf frei ist. Rueckweg: sed -i 's/^SMARTSTART = True/SMARTSTART = False/' basis/treiber_geraet.py (die App laesst es, wie jede Startvorwahl)
SMART_RAND_S, SMART_NEU_S = 600.0, 300.0   # wie motor.py: die Frist liegt so weit vor dem Ende am Geraet; erst so viel Unterschied ist ein anderes Ende
SMART_PROGRAMM = True   # SMART_PROGRAMM_V1 (27.12.2026, Geschirrspueler): auch ein Geraet, das die App sonst weckt und mit einem Programm startet -- wartet es auf SmartStart, gilt sein Start-Knopf; hoert es darauf nicht, einmal die Aktion mit dem gewaehlten Programm
SMART_WEG_S = 180.0   # SMART_PROGRAMM_V1: so lange steht es statt dessen zum Fernstart bereit, dann hat der Mensch sich umentschieden
SMART_WIEDER_S = 480.0       # SMART_PROGRAMM_V1: so lange nach dem Knopf wartet die Reserve (27.12.2026 gemessen: es lief sofort, Home Assistant meldete den Lauf erst 130 s nach dem Druck); unter FS_ANLAUF_S, danach folgt nie mehr ein Befehl
SMART_STEHT = True   # SMART_STEHT_V1 (31.12.2026, Waschtrockner): Miele meldete nach dem Start am Geraet weiter 'programmed' statt 'waiting_to_start', der Start-Knopf blieb gesperrt. Ob schon Start gedrueckt ist, sieht die App dann nicht: sie sagt nur, was sie weiss. Rueckweg: False
SMART_EIN_WARTE_S, SMART_EIN_LUECKE_S = 300.0, 1200.0   # SMART_EIN_V1: laesst es sich so lange nach dem Ausgehen nicht einschalten, sagt es die App; in einer so langen Luecke kann es ungesehen gelaufen sein
SMART_STEHT_AUS_S, SMART_STEHT_MERK_S, SMART_STEHT_LUECKE_S = 480.0, 86400.0, 150.0   # so lange unveraendert gewaehlt und dann aus: es hat sich selbst ausgeschaltet (Miele nach 9 bis 15 min ohne Start), kein Mensch, der es sich anders ueberlegt; so lange steht die Meldung
SMART_EIN = False   # SMART_EIN_V1 (01.01.2027, Waschtrockner): auf SmartStart eingestellt, nie 'waiting_to_start' gemeldet und dann aus -- die App schaltet es zur besten Zeit ueber den Hersteller ein (schalten.smart_ein), dann laeuft das gewaehlte Programm an. Bis der Versuch am Geraet gelungen ist: aus. Scharf: hier und in anlage.py auf True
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
EINGESCHALTET = True   # EINGESCHALTET_V1 (30.12.2026, Wunsch: nicht 30 min warten muessen): war das Geraet am Stecker ganz aus, ist der naechste Anlauf ein neuer Lauf. Rueckweg: sed -i 's/^EINGESCHALTET = True/EINGESCHALTET = False/' basis/treiber_geraet.py
AUS_W = 0.05                 # EINGESCHALTET_V1: ganz aus (gemessen: aus 0,0 W, startbereit 1,2 W); 0,1 W kann schon eine Pause sein
AUS_MIN = 5.0                # ... mindestens so lange ununterbrochen gesehen, bei eingeschaltetem Stecker
KLEIN_W, KLEIN_MIN = 1.5, 3.0   # ... und nur, wenn diese Messung so kleine Leistungen zeigen kann (so lange am Stueck ueber AUS_W bis KLEIN_W gesehen): manche Stecker melden eine Einweichpause als 0 W; ganze Watt beweisen nichts (0,3 W stuende dort als 0)
AUS_LUECKE_S = 150.0         # ... und fuer 'ganz aus' zaehlt nur, was Takt fuer Takt gesehen ist: in einer laengeren Luecke kann der Lauf begonnen haben
MENSCH_LAUF_S = 300.0        # EINGESCHALTET_V1: erst nach so viel Laufzeit ist der Lauf des Menschen gesehen, vorher war es vielleicht nur ein Zucken (Anzeige, Pumpe)
NULL_S = 60.0                # ANLERNEN_V2: so lange 0 W, dann gilt 'ganz aus' als gemessen
ANLAUF_WEITER_S = 180.0      # ANLERNEN_V2: ... und so bald nach dem Strom muss es angelaufen sein
STILL_S = 150.0              # ANLERNEN_V2: ... kurze Pausen darunter unterbrechen den Lauf nicht
WEITER_S = 120.0             # ANLERNEN_V2: so lange muss es nach der Strompause laufen, bis es als von selbst weitergelaufen gilt
KURZ_LAUF_S = 600.0          # ... und ein Lauf der App, der so kurz war, war vielleicht keiner
BEREIT_W = 3.0               # ANLAUF_FRISCH_V1: Ruhe vor dem Anlauf heisst hoechstens so viel (Einweichen mit etwas Strom ist keine)
STECKER_AUS_BLEIBT = True   # STECKER_AUS_V1 (01.01.2027, Fund der Pruefung): schaltet jemand die Steckdose eines Haushaltsgeraets aus, bleibt sie aus, bis jemand sie einschaltet oder das Geraet neu anmeldet; nach hand_min liefe eine angehaltene Maschine sonst unbeaufsichtigt weiter. Rueckweg: sed -i 's/^STECKER_AUS_BLEIBT = True/STECKER_AUS_BLEIBT = False/' basis/treiber_geraet.py
HAND_ENDE_ALLE = True   # HAND_ENDE_V2 (01.01.2027, Fund der Pruefung): nach der Handzeit gilt der Stand bei jedem Schalter als unserer; sonst galt derselbe Wert gleich wieder als Hand und die App folgte dem Plan bis zu eine Handzeit zu spaet. Rueckweg: sed -i 's/^HAND_ENDE_ALLE = True/HAND_ENDE_ALLE = False/' basis/treiber_geraet.py
SPERR_WARTET = True   # SPERR_WARTET_V1 (01.01.2027, Fund der Pruefung): Sperrschalter auf Aus, waehrend eine Maschine an der Steckdose auf ihren Start wartet: sie bleibt aus. Vorher galt der Normalzustand, also Strom an, und sie lief sofort los. Rueckweg: sed -i 's/^SPERR_WARTET = True/SPERR_WARTET = False/' basis/treiber_geraet.py
SPERR_ABLAUF_S, SPERR_OHNE_BIS_S = 6 * 3600.0, 24 * 3600.0   # ... so lange nach fertig_bis (ohne: seit + 24 h) loescht der Motor eine Anmeldung (ANMELDUNG_ABLAUF_V1); das ist kein Abmelden
STECKER_SPAET_S = 600.0      # ... so lange nach dem Senden gilt ein Aus noch als unseres
ANLAUF_FRISCH = True   # ANLAUF_FRISCH_V1 (30.12.2026): wer erst Start drueckt und dann anmeldet, dessen Geraet wird angehalten statt durchzulaufen. Rueckweg: sed -i 's/^ANLAUF_FRISCH = True/ANLAUF_FRISCH = False/' basis/treiber_geraet.py
ANLAUF_FRISCH_S = 600.0      # ... hoechstens so lange nach dem gesehenen Anlauf; spaeter laeuft es durch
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
# FUEHLER_REGT_V1 (Paket 77, 01.01.2027): ob ein Fuehler noch lebt, sagte allein das Alter seiner letzten Meldung. Ein ruhiger Raum galt so nach drei Stunden als ausgefallen und blieb kalt,
# ein Heizstab ohne diese Grenze heizte nach einem haengenden Fuehler ohne Ende, und eine Ladepumpe lief nach einem, der seit Tagen schwieg. Jetzt zaehlt dazu, ob sich sein Wert regt,
# waehrend geheizt wird (_regung, _lebt; fuer Warmwasser basis/warmwasser.py gilt_noch, dieselbe Regel wie im Plan). Ein Fuehler, der als haengend gilt, zaehlt wieder, sobald sich sein Wert
# aendert: das Geraet ist dann aus, es wird kaelter, und ein gesunder Fuehler zeigt das. Rueckweg: sed -i 's/^REGT = True/REGT = False/' basis/treiber_geraet.py basis/warmwasser.py
REGT = True
REGT_RAUM_H = 12.0    # so lange darf ein Raum beheizt werden, ohne dass sich der Wert aendert: eine zu schwache Heizung haelt ihn in einer sehr kalten Nacht stundenlang auf demselben halben Grad
REGT_OHNE_H = 8.0     # und so lange Wasser, dessen Menge niemand kennt (Heizstab im Puffer): oben ruehrt sich erst etwas, wenn es unten warm ist. Mit der Groesse rechnet regt_h in basis/warmwasser.py
REGT_WARM_C = 35.0    # ein Soll ab hier ist Wasser, nie ein Raum
RAUM_STEHT_H = 168.0  # so lange darf der Wert eines Raums stehen, solange der Fuehler sich meldet: haelt ihn eine andere Heizung, steht ein grober Fuehler tagelang auf demselben Grad.
                      # Nach REGT_RAUM_H geht ihm aber ein Ersatz vor, der sich regt (gruppe)
RAUM_NAH_H, RAUM_NAH_K = 48.0, 3.0   # Stromheizung fuer einen Raum, hoechstens so viel ueber dem Soll: nach zwei Tagen sagt sie es. Haengt er knapp ueber dem Soll, bleibt es sonst eine Woche kalt; im Sommer liegt er weiter weg
RAUM_STILL_H, RAUM_WARM_H = 24.0, 8.0   # und so lange darf er schweigen (er meldet nur, was sich aendert), solange seither hoechstens RAUM_ANFANG_H geheizt wurde: wo er heizen wuerde, sonst
                      # bliebe es kalt; und sonst, da faellt ein Ausfall niemandem auf. Gibt es einen Ersatz, der sich meldet, geht der immer vor (gruppe)
RAUM_ANFANG_H = 1.0
QUELLE_ALTER_H = 48.0   # Waerme verschieben: so lange gilt die Quelle ohne eine Meldung. Ein Tag waere zu kurz: wer nur Aenderungen meldet, schweigt im ruhigen Heizraum so lange. Dass der Wert steht, sagt hier nichts


NETZ_STEHT_MIN = 60.0   # am Hausanschluss aendert sich immer etwas: steht der Wert so lange, haengt der Zaehler, auch wenn er weiter gemeldet wird


def _fuehler_roh(werte, eid):   # FUEHLER_KLIMA_V1: ein Raumthermostat ohne eigenen Sensor nennt seine Messung nur als Zusatzangabe
    if isinstance(eid, str) and eid.split('.', 1)[0] in ('climate', 'water_heater'):
        return None if _roh(werte, eid) is None else _roh(werte, eid, 'current_temperature')
    return _roh(werte, eid)


# NULL_AUSSETZER_V1 (28.12.2026): ein Fuehler, der ausfaellt, meldet oft 0 statt nichts. Beide Bad-Heizkoerper des Referenzstandorts nahmen das fuer ein eiskaltes Bad und haetten geheizt.
# In Garage, Keller oder draussen sind 0 Grad echt: gekappt wird deshalb nicht der Bereich, erkannt wird der Sprung. Rueckweg: sed -i 's/^NULL_AUSSETZER = True/NULL_AUSSETZER = False/' basis/treiber_geraet.py
NULL_AUSSETZER = True
NULL_SPRUNG_K = 3.0      # echte 0 Grad kommen in Schritten: der Wert davor lag hoechstens so weit weg
NULL_KNAPP_C = 1.0       # wo die App selbst warm haelt (Raum, Wasser), ist nach einem Sprung auch ein Wert knapp neben 0 keiner; -5 Grad sind es
NULL_TOT_C = -50.0       # kaelter wird es an keinem Ort, nach dem ein Geraet schaltet (-127 ist der Fehlerwert ueblicher Fuehler)
NULL_TOT_HOCH_C = 110.0  # FUEHLER_ECHT_V1 (31.12.2026): und so heiss auch an keinem (125, 3276,7 und 6553,5 sind Fehlerwerte); sonst galt das Bad als warm und blieb kalt. Wie basis/norm.py ECHT_WASSER
NULL_QUELLE_HOCH_C = 250.0   # nur ein Sonnenkollektor (Waerme verschieben) wird im Stillstand wirklich so heiss


def ohne_aussetzer(g, werte, zn):
    """NULL_AUSSETZER_V1 -> werte, in denen ein Temperaturfuehler dieses Geraets, der gerade auf 0 Grad gesprungen ist, als nicht verfuegbar steht; dann gilt der naechste Fuehler seiner Gruppe oder
    "ohne Temperatur". Merker zn g_fuehler {entity: letzter guter Wert in Grad C}. Ohne Merker (erster Lauf) gilt eine 0 erst, wenn der Fuehler einmal etwas anderes gemeldet hat;
    knapp neben 0 genuegt ein zweiter, anderer Wert (Merker g_fuehler_null): ein Raum mit echtem Frost schwankt, ein ausgefallener Fuehler nicht."""
    z = g.get('ziel') or {}
    if not NULL_AUSSETZER or z.get('art') not in ('temperatur_halten', 'waerme_verschieben') and not z.get('fuehler'):
        return werte
    warm = z.get('art') != 'waerme_verschieben'
    from basis import norm
    hoch = norm.hoechstens(NULL_TOT_HOCH_C if warm else NULL_QUELLE_HOCH_C)
    alt = zn.get('g_fuehler') if isinstance(zn.get('g_fuehler'), dict) else {}
    knapp = zn.get('g_fuehler_null') if isinstance(zn.get('g_fuehler_null'), dict) else {}
    neu, weg, null = {}, {}, {}
    for gr in list(z.get('fuehler') or []) + [z.get('quelle'), z.get('ziel')]:
        for e in (gr.get('entities') or [] if isinstance(gr, dict) else []):
            eid = e.get('entity') if isinstance(e, dict) else e
            if not isinstance(eid, str) or eid in neu or eid in weg:
                continue
            m = _zahl(alt.get(eid))
            if m is not None:
                neu[eid] = m
            x = _zahl(_fuehler_roh(werte, eid))
            if x is None:
                continue
            c = (x - 32.0) / 1.8 if _roh(werte, eid, 'unit_of_measurement') in ('\u00b0F', 'F') else x
            sprung = m is None or m - c > NULL_SPRUNG_K
            v = _zahl(knapp.get(eid))
            lebt = v is not None and abs(x) >= 0.05 and abs(c) >= 0.05 and round(c, 2) != v
            if c < NULL_TOT_C or c > hoch or sprung and not lebt and (abs(x) < 0.05 or abs(c) < (NULL_KNAPP_C if warm else 0.05)):
                q = dict(_z(werte, eid))
                if eid.split('.', 1)[0] in ('climate', 'water_heater'):   # nur seine Messung fehlt, die Betriebsart steht weiter da
                    q['attributes'] = dict(q.get('attributes') or {}, current_temperature=None)
                else:
                    q['state'] = 'unavailable'
                weg[eid] = q
                if v is not None or abs(x) >= 0.05 and abs(c) >= 0.05 and NULL_TOT_C <= c <= hoch:
                    null[eid] = round(c, 2) if v is None else v
            else:
                neu[eid] = round(c, 2)
    if neu != alt:
        zn['g_fuehler'] = neu
    if null != knapp:
        zn['g_fuehler_null'] = null
    return dict(werte, **weg) if weg else werte


def gruppe(g, werte, t, alter_h=None, grad_f=False, lebt=None):   # GERAET_V1 par. 2.3 Fuehler-Gruppe
    """-> {'wert', 'entity', 'eintrag', 'grund'}; wert None = kein gueltiger Fuehler. alter_h: Vorgabe fuer Fuehler ohne max_alter_h; grad_f: einen Fuehler in Fahrenheit umrechnen;
    lebt: entscheidet statt der Altersgrenze allein (_lebt, FUEHLER_REGT_V1), ausser die Quelle nennt ihre eigene Zeit (alter_attribut)"""
    b = g.get('bereich') if isinstance(g.get('bereich'), list) and len(g['bereich']) == 2 else [None, None]
    lo, hi = _zahl(b[0]), _zahl(b[1])
    gueltig, ruhig, steht = [], [], False
    for e in g.get('entities') or []:
        e = {'entity': e} if isinstance(e, str) else e
        x = _zahl(_fuehler_roh(werte, e.get('entity')))
        if grad_f and x is not None and _roh(werte, e.get('entity'), 'unit_of_measurement') in ('\u00b0F', 'F'):   # WARMWASSER_PLAN_V1: der Plan rechnet ihn auch um
            x = (x - 32.0) / 1.8
        if x is None or (lo is not None and not x > lo) or (hi is not None and not x < hi):
            continue
        mh = _zahl(e.get('max_alter_h', alter_h))
        if lebt is not None and not e.get('alter_attribut'):
            r = lebt(e, x, mh)
            steht = steht or r is None
            if not r:
                continue
            if r == 'ruhig' and g.get('wahl') not in ('min', 'max'):   # FUEHLER_REGT_V1: er gilt nur aus Nachsicht -- lebt ein anderer, geht der vor. Wer den kaeltesten oder waermsten will, braucht alle
                ruhig.append((x, e))
                continue
        elif mh is not None:
            if e.get('alter_attribut'):
                ts = _t(_roh(werte, e['entity'], e['alter_attribut']))
            else:
                z_ = _z(werte, e['entity']) or {}
                ts = _t(z_.get('last_reported')) or _t(z_.get('last_updated'))   # FUEHLER_LEBT_V1: ein ruhiger Raum meldet denselben Wert, last_updated steht dann still
            if ts is None or not (t - ts) / 3600.0 < mh:
                continue
        gueltig.append((x, e))
    gueltig = gueltig or ruhig
    if not gueltig:
        return {'wert': None, 'entity': None, 'eintrag': None, 'grund': '%s %s' % (g.get('id'), 'steht still' if steht else 'unlesbar')}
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


def hysterese_oben(g, h):
    """AUS_BEI_WUNSCH_V1 (27.12.2026, Ansage des Nutzers: an unter 22,5, aus ab 23): eine Elektroheizung geht bei der Wunschtemperatur aus und erst um den Schaltabstand darunter wieder an.
    Alles andere (Warmwasser, Speicher) laeuft wie bisher um den Abstand darueber hinaus. Rein."""
    from basis import geraet_satz as gs
    return 0.0 if gs.ist_elektroheizung(g) else h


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
            werte = ohne_aussetzer(g2, werte, {})   # NULL_AUSSETZER_V1
            soll, h = verweis(z.get('soll'), werte, t, fm), (verweis(z['hysterese_k'], werte, t, fm) if z.get('hysterese_k') is not None else 0.0)
            if soll is not None and vorladen and z.get('plus_k') is not None:
                soll += verweis(z['plus_k'], werte, t, fm) or 0.0
            offen, laden = [k.get('ziel') for k in K if k not in an], [k.get('ziel') for k in an]
            F = [gr for gr in z['fuehler'] if not offen or None in offen or gr.get('id') in offen]
            T = [(gruppe(gr, werte, t)['wert'], n > 0 and (not K or None in laden or gr.get('id') in laden)) for gr in F]
            je_soll = any(isinstance(e, dict) and e.get('soll') is not None for gr in F for e in gr.get('entities') or [])
            if soll is not None and T and all(x is not None and x >= soll + (hysterese_oben(g2, h) if l_ else -h) for x, l_ in T) and not je_soll:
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
    elif fm and REGT and not _frisch(werte, nw, t, max(fm, NETZ_STEHT_MIN)):   # FUEHLER_REGT_V1: er meldet sich, misst aber nichts mehr
        grund = 'Netzleistung steht seit ueber %g min still' % max(fm, NETZ_STEHT_MIN)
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


def freigabe_nur(g):   # HEIZSTAB_FREIGABE_V1 (Paket 67): ein Heizstab, den der Wechselrichter regelt: die App gibt ihn nur frei oder sperrt ihn
    return (g or {}).get('vorlage') == 'heizstab_freigabe' and normal_an(g)


AKKU_ZUERST = True   # AKKU_ZUERST_V1 (Paket 79, 01.01.2027): ein Wechselrichter gab dem Heizstab Strom, den der Hausakku haette nehmen koennen, und sogar aus dem Akku (1,76 kWh bei 75 %). Die App nahm an,
# er bediene den Akku von selbst zuerst; jetzt misst sie es. Rueckweg: sed -i 's/^AKKU_ZUERST = True/AKKU_ZUERST = False/' basis/treiber_geraet.py
AZ_GRUND = 'der Akku kommt zuerst'
AZ_FENSTER_S, AZ_WH, AZ_ANTEIL, AZ_MIN_N = 900.0, 100.0, 0.5, 5   # gesperrt wird erst, wenn er in 15 min mindestens 100 Wh und die Haelfte seines Stroms dem Akku nahm: eine Wolke ist kuerzer
AZ_LAEUFT_W, AZ_RUHT_W, AZ_EXPORT_W, AZ_KURZ_S = 300.0, 100.0, 300.0, 300.0   # so viel Einspeisung 5 min lang: dann ist wirklich etwas uebrig
AZ_PLATZ_PCT, AZ_VOLL_PCT = 90.0, 95.0
AZ_MAX_S, AZ_PROBE_S, AZ_PLATZ_AUS_S, AZ_LUECKE_S = 3 * 3600.0, 600.0, 4 * 3600.0, 900.0
AZ_STRENG_S, AZ_RUHIG_S, AZ_TRAEGT, AZ_VORFALL_S = 3600.0, 1800.0, 0.8, 12 * 3600.0   # nahm er binnen einer Stunde nach der Freigabe wieder Akkustrom, muss die Einspeisung ihn beim naechsten Mal fast ganz tragen, sonst pendelt es
AZ_MIN_C, AZ_LUFT_K, AZ_WW_MIN = 45.0, 3.0, 180.0   # darunter geht warmes Wasser vor (Mindesttemperatur der Einrichtung, sonst 45); ein laenger stummer Fuehler gilt nicht


def _az_messung(g, werte, t, R, aus):
    """AKKU_ZUERST_V1 -> {w, netz, ent, lade, soc, ww} oder None: ohne eigene Strommessung, Netz und jede Akku-Entladung weiss die App nicht, woher der Strom kommt, und sperrt nie.
    aus = der Schalter ist aus: dann ist eine Messung, die mit ihm ausgeht, 0 W. lade None = nicht von jedem Akku bekannt."""
    m = (g.get('leistung') or {}).get('messung')
    M = [x for x in (m if isinstance(m, list) else [m]) if x]
    if not M or not R.get('netz_w') or not R.get('akku_entlade_w') or R.get('akku_fehlt'):
        return None
    W = [_watt(werte, x) for x in M]
    W = [0.0 if x is None and aus else x for x in W]
    netz = _watt(werte, R['netz_w'])
    E = [(R['akku_entlade_w'], R.get('akku_faktor'))] + [(e_, f_) for e_, f_, _n in R.get('akku_weitere') or []]
    A = [_watt(werte, e_) for e_, _f in E]
    if None in W or None in A or netz is None:
        return None
    A = [a_ * (-1.0 if f_ == -1 else 1.0) for a_, (_e, f_) in zip(A, E)]
    w = max(0.0, sum(W))
    if w >= AZ_LAEUFT_W and not all(_gemeldet(werte, x, t, 15) for x in M) or any(a_ > AZ_RUHT_W and not _gemeldet(werte, e_, t, 15) for a_, (e_, _f) in zip(A, E)) or not _gemeldet(werte, R['netz_w'], t, 15):
        return None
    LA = [(R['akku_lade_w'], R.get('akku_lade_faktor'))] + [(e_, 1) for e_ in R.get('akku_lade_weitere') or []] if R.get('akku_lade_w') and not R.get('akku_lade_unklar') else []
    V = [_watt(werte, e_) for e_, _f in LA]
    lade = None if not V or None in V or any(abs(v) > AZ_RUHT_W and not _gemeldet(werte, e_, t, 15) for v, (e_, _f) in zip(V, LA)) else \
        sum(max(0.0, v * (-1.0 if f_ == -1 else 1.0)) for v, (_e, f_) in zip(V, LA)) + sum(max(0.0, -a_) for a_ in A[1:])
    C = [x for x in (_zahl(_roh(werte, e_)) for e_ in R.get('ww_c') or [] if _gemeldet(werte, e_, t, AZ_WW_MIN)) if x is not None and 5.0 <= x <= 110.0]
    soc = _zahl(_roh(werte, R['akku_soc'])) if R.get('akku_soc') and _gemeldet(werte, R['akku_soc'], t, AZ_WW_MIN) else None
    return {'w': w, 'netz': netz * (-1.0 if R.get('netz_faktor') == -1 else 1.0), 'ent': sum(max(0.0, a_) for a_ in A), 'lade': lade, 'soc': soc, 'ww': max(C) if C else None}


def akku_zuerst(g, werte, zn, t, umfeld, teile):
    """AKKU_ZUERST_V1 -> Grund der Sperre oder None (er darf). Nimmt der Heizstab, den ein anderer regelt, seinen Strom aus dem Akku, oder heizt er mit der Sonne, waehrend der Akku Platz hat und kaum laedt?
    Reiner Netzbezug zaehlt nicht: das kann ein gewollter Lauf des Geraets sein (Legionellen, Mindesttemperatur). Frei wird er, sobald genug eingespeist wird, der Akku voll ist oder die Sonne trotz Sperre
    nicht nimmt, sofort bei zu kaltem Wasser, spaetestens nach 3 h. Gezaehlt wird erst, wenn der Schalter wirklich aus ist. Ohne Wassertemperatur nur ein Hinweis."""
    if not AKKU_ZUERST or (g.get('schutz') or {}).get('akku_zuerst') is False:
        zn.pop('g_akku_zuerst', None)
        teile.pop('akku_zuerst', None)
        return None
    R = (umfeld or {}).get('rollen') if isinstance((umfeld or {}).get('rollen'), dict) else {}
    K = (g.get('schalten') or {}).get('kontakte') or []
    Z = [_z(werte, k.get('entity')) or {} for k in K]
    aus = bool(Z) and all(z_.get('state') == 'off' for z_ in Z)
    M = _az_messung(g, werte, t, R, aus)
    S = dict(zn['g_akku_zuerst']) if isinstance(zn.get('g_akku_zuerst'), dict) else {}
    S['tage'] = [x for x in S.get('tage') if isinstance(x, str)] if isinstance(S.get('tage'), list) else []
    for k, hoch in (('bis', AZ_MAX_S), ('seit', 0.0), ('aus', 0.0), ('ok', 0.0), ('frei', 0.0), ('zt', 0.0), ('platz_aus', AZ_PLATZ_AUS_S)):   # unlesbar oder die Uhr sprang zurueck
        if k in S and (_zahl(S[k]) is None or _zahl(S[k]) > t + hoch + 60.0):
            S.pop(k)
        elif k in S:
            S[k] = _zahl(S[k])

    def zaehle(wann):   # binnen zwoelf Stunden ist es derselbe Vorfall, auch ueber Mitternacht
        tag = dt.datetime.fromtimestamp(wann).strftime('%Y-%m-%d')
        if tag not in S['tage'] and not ('zt' in S and 0 <= wann - S['zt'] < AZ_VORFALL_S):
            S['tage'], S['zt'] = (S['tage'] + [tag])[-7:], wann

    def frei():
        for k in ('bis', 'seit', 'art', 'aus', 'w', 'lade0'):
            S.pop(k, None)
        S['L'] = []

    def fertig(grund=None):
        if len(S) > 1 or S['tage']:
            zn['g_akku_zuerst'] = S
        else:
            zn.pop('g_akku_zuerst', None)
        if S['tage'] or grund:
            teile['akku_zuerst'] = {'sperrt': bool(grund), 'tage': S['tage']}
        return grund
    if not (S.get('bis') and S.get('seit')) and (S.get('bis') or S.get('seit')):
        frei()
    eigen = any((z_.get('attributes') or {}).get('eigenlauf') is True for z_ in Z)   # Boost, Legionellenschutz, Mindesttemperatur am Geraet: gewollt
    KZ = zn.get('g_kontakte') if isinstance(zn.get('g_kontakte'), dict) else {}
    hand = any(isinstance(KZ.get(k.get('id')), dict) and KZ[k.get('id')].get('hand_seit') for k in K)   # von Hand eingeschaltet: gewollt
    if eigen or hand:
        if S.get('bis') or S.get('L'):
            frei()
        return fertig()
    if M is None:   # eine kurze Luecke der Messung schaltet nicht
        if S.get('bis') and t < S['bis'] and t - (S.get('ok') or 0.0) <= AZ_LUECKE_S:
            return fertig(AZ_GRUND)
        if S.get('bis') or S.get('L'):
            frei()
        return fertig()
    L = [p for p in (S.get('L') if isinstance(S.get('L'), list) else []) if isinstance(p, list) and len(p) == 7 and all(_zahl(x) is not None for x in p) and t - AZ_FENSTER_S < p[0] <= t]
    dt_h = min(120.0, max(0.0, t - L[-1][0]) if L else 60.0) / 3600.0
    platz = M['soc'] is not None and M['soc'] < AZ_PLATZ_PCT and not t < (S.get('platz_aus') or 0.0)
    nimmt = min(M['w'], max(0.0, M['ent'] + min(0.0, M['netz']))) if M['w'] >= AZ_LAEUFT_W else 0.0   # was der Akku ins Netz gibt, nimmt nicht der Heizstab
    vor = bool(M['w'] >= AZ_LAEUFT_W and platz and M['lade'] is not None and M['lade'] < AZ_ANTEIL * M['w'] and M['ent'] < AZ_RUHT_W and -AZ_EXPORT_W < M['netz'] < AZ_RUHT_W)   # mit Sonne, und der Akku bekommt weniger als halb so viel
    L.append([t, M['w'] * dt_h, (M['w'] if vor else nimmt) * dt_h, M['netz'], M['ent'], M['lade'] or 0.0, M['w']])
    S['L'], S['ok'] = [[round(x, 2) for x in p] for p in L], t
    if M['ww'] is not None:
        S['ww'] = [t, M['ww']]
    elif S.get('bis') and isinstance(S.get('ww'), list) and len(S['ww']) == 2 and None not in (_zahl(S['ww'][0]), _zahl(S['ww'][1])) and 0 <= t - S['ww'][0] <= AZ_LUECKE_S:   # auch dem Wasserfuehler schadet eine kurze Luecke nicht
        M['ww'] = S['ww'][1]
    mind = R.get('ww_min_c') if _zahl(R.get('ww_min_c')) is not None else AZ_MIN_C

    def mittel(i, sek):   # (Zahl der Messungen, Mittel) der letzten sek Sekunden, seit der Schalter aus ist
        P = [p[i] for p in L if p[0] > max(S['aus'] if 'aus' in S else t, t - sek)]
        return len(P), sum(P) / len(P) if P else 0.0
    if S.get('bis'):
        if not aus:
            S.pop('aus', None)
        elif 'aus' not in S:
            S['aus'] = t
        n, netz = mittel(3, AZ_KURZ_S)
        ent, streng = mittel(4, AZ_KURZ_S)[1], _zahl(S.get('streng')) or 0
        ruhig = 'aus' in S and t - S['aus'] >= AZ_RUHIG_S * streng   # jedes Mal laenger
        n10, netz10 = mittel(3, AZ_PROBE_S)
        ent10, lade10 = mittel(4, AZ_PROBE_S)[1], mittel(5, AZ_PROBE_S)[1]
        sonne = n10 >= 9 and ent10 < AZ_RUHT_W and netz10 < AZ_RUHT_W   # zehn Minuten aus, und Akku und Netz geben nichts: die Sonne reicht noch
        mehr = (_zahl(S.get('lade0')) or 0.0) + max(AZ_RUHT_W, 0.25 * (_zahl(S.get('w')) or 0.0))   # so viel laedt er, wenn die Sperre ihm hilft
        if S.get('art') == 'platz':
            nutzlos = sonne and lade10 < mehr
        else:   # laedt er auch nicht, regelt der Wechselrichter ab; ist das Laden nicht bekannt, nach einer halben Stunde ein Versuch
            nutzlos = sonne and netz10 > -AZ_EXPORT_W and ruhig and lade10 < AZ_RUHT_W and (M['lade'] is not None or t - S['aus'] >= AZ_RUHIG_S)
        export = n >= 4 and -netz >= (max(AZ_EXPORT_W, AZ_TRAEGT * (_zahl(S.get('w')) or 0.0)) if streng else AZ_EXPORT_W)
        voll = n >= 4 and (M['soc'] or 0.0) >= AZ_VOLL_PCT and ent < AZ_RUHT_W and ruhig
        if not (t >= S['bis'] or M['ww'] is None or M['ww'] < mind or export or voll or nutzlos):
            return fertig(AZ_GRUND)
        if S.get('art') == 'platz':
            if nutzlos or export and (M['soc'] or 0.0) < AZ_VOLL_PCT and mittel(5, AZ_KURZ_S)[1] < mehr:   # der Akku nimmt auch ohne den Heizstab nicht mehr (kalt, Ladeziel, am Anschlag): kein Fehler des Reglers
                S['platz_aus'] = t + AZ_PLATZ_AUS_S
            elif 'aus' in S and t - S['aus'] >= AZ_PROBE_S or export or voll:   # erst jetzt ist belegt, dass der Heizstab ihm die Sonne nahm
                zaehle(S['seit'])
        frei()
        S['frei'] = t
        return fertig()
    if S.get('frei') and t - S['frei'] > AZ_STRENG_S:
        for k in ('frei', 'streng'):
            S.pop(k, None)
    L = S['L']
    heiz, weg = sum(p[1] for p in L), sum(p[2] for p in L)
    if len(L) >= AZ_MIN_N and weg >= AZ_WH and weg >= AZ_ANTEIL * heiz:
        art = 'platz' if vor else 'akku'
        sperrt = M['ww'] is not None and M['ww'] >= mind + AZ_LUFT_K
        if art == 'akku':   # ob der Akku mehr genommen haette, zeigt erst die Sperre
            zaehle(t)
        if sperrt:
            an = [p for p in L if p[6] >= AZ_LAEUFT_W] or L
            S.update(art=art, seit=t, bis=t + AZ_MAX_S, w=round(sum(p[6] for p in an) / len(an), 1), lade0=round(sum(p[5] for p in an) / len(an), 1))
            if S.get('frei'):
                S['streng'] = min(6, int(_zahl(S.get('streng')) or 0) + 1)
            return fertig(AZ_GRUND)
    return fertig()


def az_rollen(anlage_mod=None):   # AKKU_ZUERST_V1 -> was akku_zuerst misst, je Rolle die Entity; {} ohne Hausakku oder Netzzaehler. Wirft nie.
    try:
        if anlage_mod is None:
            from basis import anlage as anlage_mod

        def e(r):
            try:
                x = anlage_mod.ent(r)
                return x if isinstance(x, str) and '.' in x else None
            except Exception:
                return None
        R = dict(akku_rollen(anlage_mod), akku_soc=e('akku.soc'), akku_lade_w=e('akku.lade_w'), netz_w=e('netz.w'), ww_c=[x for x in (e('ww.unten_c'), e('ww.oben_c')) if x])
        for k, r in (('akku_lade_faktor', 'akku.lade_w'), ('netz_faktor', 'netz.w')):
            R[k] = anlage_mod.faktor(r) if e(r) else 1
        for d in anlage_mod.dinge('stromspeicher'):   # ein weiterer Akku mit netto_w sagt auch das Laden, einer mit entlade_w nur mit lade_w daneben
            r = d.get('rollen') or {}
            if d.get('platz') in ('auto', 'hausakku') or not (isinstance(r.get('entlade_w'), str) and '.' in r['entlade_w']):
                continue
            if isinstance(r.get('lade_w'), str) and '.' in r['lade_w']:
                R.setdefault('akku_lade_weitere', []).append(r['lade_w'])
            else:
                R['akku_lade_unklar'] = True
        try:
            R['ww_min_c'] = anlage_mod.kennwert('warmwasser', 'min_c')
        except Exception:
            R['ww_min_c'] = None
        return R
    except Exception:
        return {}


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
URLAUB_STUMM_H = 72.0   # URLAUB_STILL_V1 (31.12.2026, Echtfall zweites Haus): so lange bleibt sie in der Abwesenheit aus, wenn der Fuehler ganz ausfaellt. In drei Tagen friert kein warmer Speicher ein; danach heizt sie wie bisher
URLAUB_STILL_H = 240.0   # ... und so lange gilt ein Wert ueber 15 Grad, der sich nicht mehr meldet: ein Speicher, der auskuehlt, meldet frueher einen neuen
RUHE_SONNE_K = 3.0   # RUHE_AUS_V1: so weit unter der Wunschtemperatur nimmt sie Ueberschuss; mit ihrem eigenen Abstand kaeme ihr das Warmhalten immer zuvor


def gs_ruhe_aus(g):
    if not g.get('_betriebsart'):
        return False
    from basis import geraet_satz as gs
    return gs.ruhe_aus(g, g.get('_betriebsart'))


def _stumm_h(werte, eid, t):
    """Stunden seit der letzten Meldung; ohne jede Zeitangabe 0: dann weiss niemand, dass sie alt ist"""
    z = _z(werte, eid) or {}
    m = _t(z.get('last_reported')) or _t(z.get('last_updated'))
    return 0.0 if m is None else (t - m) / 3600.0


def _regung(g, werte, zn, t, an):
    """FUEHLER_REGT_V1: zaehlt je Fuehler mit, was geheizt wurde, waehrend er sich nicht ruehrte. zn['g_regt'] = {Entity: [Wert, letzte Meldung, Sekunden seit der Wert
    steht, Sekunden seit der Meldung]}, zn['g_regt_t'] = letzter Lauf. Was weniger als AN_ANTEIL seiner Leistung aufnimmt (eigener Thermostat, wenig Sonne), zaehlt nur anteilig."""
    from basis import warmwasser as ww
    z = g.get('ziel') or {}; K = (g.get('schalten') or {}).get('kontakte') or []
    if z.get('art') != 'temperatur_halten':
        return
    L = [(gr, any(an.get(k['id']) for k in K if k.get('ziel') in (None, gr.get('id')))) for gr in z.get('fuehler') or [] if isinstance(gr, dict)]
    alt, t0 = zn.get('g_regt') if isinstance(zn.get('g_regt'), dict) else {}, _zahl(zn.get('g_regt_t'))
    s = max(0.0, min(t - t0, 900.0)) if t0 is not None else 0.0
    nenn = eigen_nenn_w(g, werte, t) if s and any(an.values()) else 0.0
    if nenn > 0:
        teil = max(0.0, eigen_w(g, werte, t)) / nenn
        s *= 1.0 if teil >= ww.AN_ANTEIL else max(teil, ww.AN_OHNE_KW)
    neu, geheizt = {}, set(e.get('entity') if isinstance(e, dict) else e for gr, heizt in L if heizt for e in gr.get('entities') or [])   # ein Fuehler kann in mehreren Gruppen stehen
    for gr, _heizt in L:
        for e in gr.get('entities') or []:
            eid = e.get('entity') if isinstance(e, dict) else e
            if not isinstance(eid, str):
                continue
            z_ = _z(werte, eid) or {}; v = _zahl(_fuehler_roh(werte, eid)); gem = _t(z_.get('last_reported')) or _t(z_.get('last_updated'))
            a = alt.get(eid); a = a if isinstance(a, list) and len(a) == 4 else [v, gem, 0.0, 0.0]
            v = a[0] if v is None else v   # setzt er kurz aus, steht er danach immer noch
            zu = s if eid in geheizt else 0.0
            neu[eid] = [v, gem, round((_zahl(a[2]) or 0.0) + zu, 1) if v == a[0] else 0.0, round((_zahl(a[3]) or 0.0) + zu, 1) if gem == a[1] else 0.0]
    zn['g_regt'], zn['g_regt_t'] = neu, t


def _im_wasser(g, werte, P, eid):
    """misst dieser Fuehler Wasser oder einen Raum? Ein Soll ab REGT_WARM_C ist nie ein Raum."""
    soll = [x for x in (_zahl(v) for k, v in P.items() if k == 'ziel.soll' or k.startswith('fuehler.') and k.endswith('.soll')) if x is not None]
    return wasser_block(g) is not None or max(soll or [0.0]) >= (REGT_WARM_C * 1.8 + 32.0 if _roh(werte, eid, 'unit_of_measurement') in ('\u00b0F', 'F') else REGT_WARM_C)


def _lebt(g, werte, zn, P, t, weg=None, az=None):
    """FUEHLER_REGT_V1, FUEHLER_RUHIG_V1 -> f(Eintrag, Wert, Altersgrenze | None) fuer gruppe(): True gilt, 'ruhig' gilt, solange kein anderer lebt, False zu alt, None haengt
    (geheizt, und sein Wert steht). weg (Grad, Stunden), URLAUB_STILL_V1: niemand zapft und niemand heizt: ab so viel Grad gilt der Wert so lange, darunter wie jeder, der schweigt."""
    from basis import warmwasser as ww
    R = zn.get('g_regt') if isinstance(zn.get('g_regt'), dict) else {}
    w = wasser_block(g)
    e = None
    if w is not None:
        s, e = P.get('fuehler.0.0.soll', P.get('ziel.soll')), _zahl(w.get('eigen_c'))
        e = s - 5.0 if e is None and s is not None else e if s is None else min(e, s)
        e = None if e is None else ww.ruhig_ab(e, _zahl(w.get('eigen_k')) or ww.EIGEN_K)
    zu = az.get('zusatz') if isinstance(az, dict) else None; tag = _zahl(zu.get('verbrauch_kwh_tag')) if isinstance(zu, dict) else None
    soll = {}
    for i, gr in enumerate((g.get('ziel') or {}).get('fuehler') or []):
        for j, x in enumerate(gr.get('entities') or []):
            x, s = x.get('entity') if isinstance(x, dict) else x, P.get('fuehler.%d.%d.soll' % (i, j), P.get('ziel.soll'))
            soll[x] = s if soll.get(x) is None else soll[x] if s is None else max(s, soll[x])
    try:
        d = ww.lesen(None, g) if w is not None else None; regt = ww.regt_h(d) if d is not None else REGT_OHNE_H
    except (KeyError, TypeError, ValueError):   # ohne Groesse oder Leistung
        d, regt = None, ww.REGT_HEIZT_H

    def still(x, wert_h):   # FUEHLER_STILL_V1, dieselbe Regel wie im Plan
        if d is None or e is None:
            return 0.0
        return ww.still_h(dict(d, eigen_c=e - ww.RUHIG_K + d['eigen_k'], ruhe_c=d['eigen_c'], ruht=gs_ruhe_aus(g)), x, dt.datetime.fromtimestamp(t - wert_h * 3600.0).astimezone(), tag)

    def lebt(ein, x, mh):
        z_ = _z(werte, ein['entity']) or {}
        wert, melde = _t(z_.get('last_updated')), _t(z_.get('last_reported'))
        melde = wert if melde is None else melde; wert = melde if wert is None else wert
        if melde is None:
            return mh is None
        wert, melde = (t - wert) / 3600.0, (t - melde) / 3600.0
        a = R.get(ein['entity']); h, h_still = (a[2] / 3600.0, a[3] / 3600.0) if isinstance(a, list) else (0.0, 0.0)
        warm = _im_wasser(g, werte, P, ein['entity'])
        if REGT and h >= (regt if warm else REGT_RAUM_H):
            return None
        if weg is not None:
            return melde < (weg[1] if x >= weg[0] else mh) and not (REGT and wert >= weg[1])
        if w is not None and 'max_alter_h' not in ein:
            a_ = wert if REGT else melde
            return ww.gilt_noch(x, a_, melde, h if REGT else h_still, e, regt, still(x, a_)) and (melde < ww.ALTER_H or 'ruhig')
        if mh is None:
            return True
        s_ = soll.get(ein['entity']); kalt = s_ is not None and x < s_ - (P.get('ziel.hysterese_k') or 0.0)   # hier wuerde geheizt: dann sagt h (oben), ob er haengt, nicht die Uhr
        if REGT and not warm and melde < mh:
            nah = waerme_bauart(g) == 'raum' and s_ is not None and x < s_ + RAUM_NAH_K
            return None if not kalt and wert >= (RAUM_NAH_H if nah else RAUM_STEHT_H) else 'ruhig' if wert >= REGT_RAUM_H else True
        if REGT and not warm and h_still < RAUM_ANFANG_H:
            return melde < (RAUM_STILL_H if kalt else RAUM_WARM_H) and 'ruhig'
        return melde < mh
    return lebt


def _ruhe_aus(g, werte, az, zn, ids, t, P, an):
    """RUHE_AUS_V1: eine Warmwasser-Waermepumpe, die in ihrer gewohnten Betriebsart gar nicht heizt (\u201eoff\u201c). Niemand ausser der App haelt dann das Wasser warm: unter der Grenze heizt die erste Stufe,
    auch wenn Plan und Sonne nichts hergeben; ohne Temperatur bleibt sie an, dort regelt das Geraet selbst (steht sie aus, erst nach RUHE_AUSFALL_S). -> (Kontakte an, Grund) | None (warm genug: weiter wie jedes Geraet). Aendert zn."""
    from basis import geraet_satz as gs
    if not (RUHE_AUS and gs_ruhe_aus(g)):
        return None
    z = g.get('ziel') or {}; w = wasser_block(g); gr = (z.get('fuehler') or [None])[0]
    unten, oben = gs.ruhe_grenzen(w, P.get('fuehler.0.0.soll', P.get('ziel.soll')), P.get('ziel.hysterese_k'))
    zu = (az.get('zusatz') or {}) if isinstance(az, dict) else {}; still = _lebt(g, werte, zn, P, t, az=az) if gr else None   # FUEHLER_RUHIG_V1: ein warmer, ruhiger Speicher ist kein Ausfall
    weg = zu.get('urlaub') is True
    if weg:
        from basis import warmwasser as ww
        unten, oben = ww.WEG_C, ww.WEG_C + 5.0; still = _lebt(g, werte, zn, P, t, (oben, URLAUB_STILL_H))   # URLAUB_STILL_V1: niemand zapft, das Wasser kuehlt langsam: wer nur Aenderungen meldet, schweigt viele Stunden
    if weg and not zn.get('g_ruhe_weg'):
        zn['g_ruhe_heizt'] = False   # im Alltag geheizt ist kein Schutz vor Frost
    T = gruppe(gr, werte, t, RAUM_ALTER_H, True, still)['wert'] if gr else None
    if not weg or T is not None:
        zn['g_ruhe_weg'] = t if weg else False
    elif gr and not zn.get('g_ruhe_heizt'):
        zn['g_ruhe_weg'] = _zahl(zn.get('g_ruhe_weg') or None) or t
        if t - zn['g_ruhe_weg'] < URLAUB_STUMM_H * 3600.0:
            return [], 'Urlaub: Fuehler liefert keine Temperatur -- bleibt aus'
    if T is None or unten is None:
        zn['g_ruhe_heizt'] = bool(weg and zn.get('g_ruhe_heizt'))   # URLAUB_STILL_V1: sie heizte gerade gegen Frost, dann heizt sie auch ohne Fuehler weiter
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
            werte = ohne_aussetzer(geraet, werte, zn)   # NULL_AUSSETZER_V1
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
    az_t = (zn.get('g_akku_zuerst') if isinstance(zn.get('g_akku_zuerst'), dict) else {}).get('tage') if freigabe_nur(g) and AKKU_ZUERST and sz.get('akku_zuerst') is not False else None
    if isinstance(az_t, list) and az_t:   # AKKU_ZUERST_V1: die Tage stehen im Kanal, was immer der Plan gerade sagt, sonst kaeme und ginge die Meldung
        teile['akku_zuerst'] = {'sperrt': False, 'tage': list(az_t)}
    _regung(g, werte, zn, t, an)   # FUEHLER_REGT_V1: jede Minute, was immer der Plan gerade sagt
    mx_tag = tagesmenge(g, werte, t)   # TAGESMENGE_V1: gezaehlt wird jede Minute, auch wenn jemand von Hand einschaltet
    selbst = isinstance((g.get('woraus') or {}).get('budget'), dict) and g['woraus']['budget'].get('heute_kwh') is None   # BUDGET_SELBST_V1: ohne eigenen Tageszaehler zaehlt der Treiber mit (Messung, sonst Leistung mal Laufzeit)
    heute = tag_zaehlen(g, werte, t, zn) if mx_tag is not None or selbst else None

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
        elif nur_ueberschuss(g) and wo.get('draussen_unter_c') is not None:   # DRAUSSEN_V1: ohne Plan weiss sie nicht, wie warm es draussen ist; sie ist nur ein Zusatz
            teile['steht'] = 'Au\u00dfentemperatur'   # RUHT_V1: sie haelt nachrangigen nichts frei
            return ende([], 'keine frische Absicht -- Aussentemperatur unbekannt')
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
    if isinstance(wo.get('budget'), dict):   # hier und nicht erst nach dem Ueberschuss: wessen Menge erreicht ist, dem haelt auch dann niemand etwas frei, wenn gerade ein anderer die Sonne nimmt (_ruht)
        teile['budget'] = {'heute': heute if selbst else P.get('budget.heute_kwh'), 'max': P.get('budget.max_kwh_vorladen') if vorladen else P.get('budget.max_kwh')}
    if art == 'waerme_verschieben':
        q, zz = gruppe(z.get('quelle') or {}, werte, t, QUELLE_ALTER_H if REGT else None, lebt=lambda e, _x, mh: mh is None or _stumm_h(werte, e['entity'], t) < mh), gruppe(z.get('ziel') or {}, werte, t)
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
        lebt = _lebt(g, werte, zn, P, t, az=az)   # FUEHLER_REGT_V1
        for k in K:
            if k.get('ziel') not in F:
                raise _Fehler('Kontakt %s: Fuehler-Gruppe %r fehlt' % (k['id'], k.get('ziel')))
            i, gr = F[k['ziel']]
            r = gruppe(gr, werte, t, RAUM_ALTER_H if waerme_bauart(g) == 'raum' or wa_ is not None else None, wa_ is not None, lebt)   # WARMWASSER_PLAN_V1: ein Fuehler, der stehen bleibt, liesse sie sonst ohne Ende hoeher heizen
            if r['wert'] is None:
                tk[k['id']] = r['grund']
                continue
            j = (gr.get('entities') or []).index(r['eintrag']) if r['eintrag'] in (gr.get('entities') or []) else -1
            soll = P.get('fuehler.%d.%d.soll' % (i, j), P.get('ziel.soll'))
            if soll is None:
                raise _Fehler('Kontakt %s: kein Soll' % k['id'])
            soll = soll if tief is None else min(soll, tief)
            soll = soll if heiss is None else max(soll, heiss)
            grenze = soll + plus + ((0.0 if an[k['id']] else -min(h, 0.5)) if laedt else hysterese_oben(g, h) if an[k['id']] else -min(h, RUHE_SONNE_K) if RUHE_AUS and gs_ruhe_aus(g) else -h)   # WARMWASSER_PLAN_V1: der Plan rechnet genau bis zur Wunschtemperatur, nicht darueber hinaus
            tk[k['id']] = {'t': r['wert'], 'soll': soll + plus, 'grenze': grenze, 'fuehler': r['entity']}
            if r['wert'] < grenze:
                berechtigt.append(k['id'])
        teile['temperatur'] = tk
        if not berechtigt:
            if tk and all(isinstance(x, str) for x in tk.values()):   # STROMHEIZUNG_V1, FUEHLER_LEBT_V1 (jedes Geraet): ohne Temperatur nie heizen, und es sagen
                teile['steht'] = 'Fuehler'   # RUHT_V1, FUEHLER_TOT_V1: es kann nicht laufen und haelt den anderen nichts frei
                e_ = (F[K[0].get('ziel')][1].get('entities') or [None])[0]; raum = not _im_wasser(g, werte, P, e_.get('entity') if isinstance(e_, dict) else e_)
                if any(x.endswith(' steht still') for x in tk.values()):   # FUEHLER_REGT_V1
                    return ende([], 'Raumfuehler ruehrt sich nicht -- heizt nicht' if raum else 'Fuehler ruehrt sich nicht -- heizt nicht hoeher')
                return ende([], 'Raumfuehler liefert keine Temperatur -- heizt nicht' if raum else 'Fuehler liefert keine Temperatur -- heizt nicht hoeher')
            return ende([], 'warm genug oder ohne Temperatur-Bezug')
        if immer:
            quelle = 'noetig'
        elif gern_frei:
            quelle = 'gern'
        else:
            return ende([], 'keine Freigabe der Stufe gern')
    elif art == 'absicht' and waerme_bauart(g) == 'speicher':   # STROMHEIZUNG_V1: aus kam oben; sonst laedt er, gern nennt nur den Grund
        return ende(ids, 'Speicherheizung laedt nach Plan' if wort in ('gern', 'vorladen') else 'Speicherheizung bleibt an')
    elif freigabe_nur(g):   # HEIZSTAB_FREIGABE_V1: aus kam oben; wie viel er nimmt, regelt der Wechselrichter
        az_ = akku_zuerst(g, werte, zn, t, umfeld, teile)   # AKKU_ZUERST_V1
        return ende([] if az_ else ids, 'gesperrt: %s' % az_ if az_ else 'darf heizen, der Wechselrichter regelt')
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
        heute, mx = teile['budget']['heute'], teile['budget']['max']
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


def ruhe_gelernt(g, zustand):   # ANLERNEN_V1 (30.12.2026, Wunsch: beim Schalt-Test anlernen): True = kann aus und startbereit unterscheiden, False = noch nicht gesehen, None = betrifft dieses Geraet nicht (mehr)
    z = g.get('ziel') or {}
    if not (ERKENNEN and EINGESCHALTET) or ist_fernstart(g) or z.get('start_erkennen') is not True:
        return None
    R = (zustand or {}).get('g_ruhe') or {}
    m = (g.get('leistung') or {}).get('messung')
    if R.get('mess') != str(m):
        return False
    return True if R.get('klein') else None if R.get('gross') else False   # stand startbereit und zeigte dabei nie so wenig: dieses Geraet braucht die 30 Minuten


def lern_stand(g, zustand):   # ANLERNEN_V2 (30.12.2026, Wunsch: das Anlernen gehoert in den Schalt-Test): was die App an diesem Stecker schon gesehen hat | None (betrifft es nicht)
    """-> {bereit: True|False|None (nie so wenig gezeigt), bereit_w, aus: True|False, weiter: True|False|None (noch kein Lauf nach einer Strompause)}"""
    b_ = ruhe_gelernt(g, zustand)
    z = g.get('ziel') or {}
    if b_ is None and (not (ERKENNEN and EINGESCHALTET) or ist_fernstart(g) or z.get('start_erkennen') is not True):
        return None
    R = (zustand or {}).get('g_ruhe') or {}
    if R.get('mess') != str((g.get('leistung') or {}).get('messung')):
        R = {}
    return {'bereit': b_, 'bereit_w': _zahl(R.get('klein_w' if b_ else 'gross_w')), 'aus': b_ is True and R.get('null') is True, 'weiter': R.get('weiter') if isinstance(R.get('weiter'), bool) else None}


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


def fs_smart_sicht(g, werte, E, zn, anm, M, t):   # SMART_PROGRAMM_V1: das Geraet, wie die Regel es gerade sieht -- auf SmartStart ohne 'programm' und 'wecken' (dann gilt alles wie an einem Geraet, das nur sein Knopf startet), sonst g selbst
    # Merker g_smart: der Weg bleibt bis zum Ende dieser Anmeldung, auch im Lauf, unlesbar oder ausgeschaltet (sonst weckte und startete die App es). Zurueck nur, wenn es wartet und der Mensch es statt dessen zum Fernstart bereitstellt.
    if not SMART_PROGRAMM or not fs_programm(g):
        return g
    S = g['schalten'].get('status') or {}
    g2 = dict(g, schalten=dict({k: v for k, v in g['schalten'].items() if k not in ('programm', 'wecken')}, status=dict(S, bereit=['-'])))   # bereit ist es hier nur auf SmartStart: 'programmed' kann auch das blosse Standardprogramm sein
    S_ = zn.get('g_start') if isinstance(zn.get('g_start'), dict) else {}
    if fs_smart(g2, werte, E) is not None and (zn.get('g_smart') or S_.get('lief') or not 0 <= t - (_zahl(S_.get('um')) or -math.inf) < FS_ANLAUF_S):   # eben selbst gestartet: erst sehen, ob es anlaeuft
        zn['g_smart'], zn['g_start'] = True, None
        if M is not None:
            M['fern_ab'] = None
        G_, v_ = {k: v for k, v in (zn.get('g_programm') or {}).items() if k not in ('wert', 'wahl', 'std')}, _state(werte, fs_programm(g)['entity'])   # die Wahl gilt SmartStart: bricht der Mensch es ab, startet dasselbe Programm nicht auf dem anderen Weg
        if v_ is not None and str(v_).lower() not in TOT and str(v_).lower() not in FS_KEIN_PROGRAMM:
            G_['gesehen'] = str(v_)
        zn['g_programm'] = G_
        return g2
    F_ = zn.get('g_fernstart') if isinstance(zn.get('g_fernstart'), dict) else {}
    dr_ = M is not None and F_.get('seit') == M.get('seit') and bool(F_.get('druecke'))
    bleibt = zn.get('g_smart') and anm is not None and (M is None or M.get('seit') == anm.get('seit') or (dr_ and not M.get('ueber')))   # M None: eben erst erkannt. dr_: gesendet, der Lauf kann ungesehen sein, auch wenn inzwischen neu angemeldet ist
    if bleibt and M is not None and M.get('phase') == 'wartet' and not dr_:
        if not (S.get('nur_wenn') and str(_state(werte, S.get('entity'))) in [str(x) for x in (S.get('bereit') or FS_BEREIT)] and fs_nebenbei(g, werte) is None):
            M['fern_ab'] = None
        elif _zahl(M.get('fern_ab')) is None:
            M['fern_ab'] = t
        elif t - M['fern_ab'] >= SMART_WEG_S:   # nicht nur beim Neueinstellen: diese Anmeldung ist zu Ende, ein anderes Programm ist eine neue
            M.update(phase='fertig', fertig_t=t)
            bleibt = False
    if not bleibt and zn.get('g_smart'):
        zn['g_smart'] = None   # nicht entfernen: der Treiber uebernimmt nur, was dasteht
    return g2 if bleibt else g


def fs_smart_steht(g, werte, E, zn, t, angemeldet, tut):   # SMART_STEHT_V1: SmartGrid an, Tuer zu, Programm und spaeterer Start gewaehlt, das Geraet meldet aber nur 'gewaehlt' -> (seine Startzeit | None, seit wann es sich ausgeschaltet hat, ohne je zu warten | None)
    # tut: laeuft oder ist startbereit. Merker g_smart_steht {seit, prog, start, letzt, aus}; unlesbar aendert nichts.
    E = E if isinstance(E, dict) else {}
    S = (g.get('schalten') or {}).get('status')
    M = zn.get('g_smart_steht')
    if not isinstance(M, dict) or any(_zahl(M.get(k)) is None for k in ('seit', 'start', 'letzt')) or (M.get('aus') is not None and _zahl(M['aus']) is None):
        M = None
    def weg():
        if zn.get('g_smart_steht') is not None:
            zn['g_smart_steht'] = None   # nicht entfernen: der Treiber uebernimmt nur, was dasteht
        return None, None
    if not (SMART_STEHT and SMARTSTART) or angemeldet or not isinstance(S, dict):
        return weg()
    if not E.get('smartgrid') or not E.get('start'):   # was das Geraet meldet, kann einen Lauf lang fehlen
        return None, (M or {}).get('aus')
    st, sg, a = str(_state(werte, S.get('entity'))), str(_state(werte, E['smartgrid'])).lower(), _state(werte, E['start'])
    if st.lower() in TOT + ('none', 'not_connected'):   # not_connected: Miele erreicht es gerade nicht
        return None, (M or {}).get('aus')
    if tut:   # nach der Lesbarkeit: ohne Status zaehlen schon ein paar Watt als Lauf
        return weg()
    if st in FS_AUS or st in [str(x) for x in S.get('schlaf') or []]:
        if M is None or (M.get('aus') and not 0 <= t - M['aus'] < SMART_STEHT_MERK_S):
            return weg()
        if not M.get('aus'):
            if not (M['letzt'] - M['seit'] >= SMART_STEHT_AUS_S and 0 <= t - M['letzt'] <= LUECKE_S and M['start'] - t >= SMART_NEU_S):   # abgeschaltet von Hand, nicht gesehen, oder seine Startzeit war da
                return weg()
            zn['g_smart_steht'] = M = dict(M, aus=M['letzt'])   # nicht t: rechnet ein Lauf nur zur Auskunft, legt er nichts ab, und jede Minute kaeme eine neue Nachricht
        return None, M['aus']
    if st not in [str(x) for x in (S.get('bereit') or FS_BEREIT)] or st == FS_SMART:
        return weg()
    if sg in TOT + ('none',) or str(a).lower() in ('none', 'unavailable'):
        return None, (M or {}).get('aus')
    a, p = _t(a), str(_state(werte, E['programm'])) if E.get('programm') else None
    if p is not None and p.lower() in TOT + ('none',) + FS_KEIN_PROGRAMM:
        a = None
    if sg != 'on' or a is None or a - t < SMART_NEU_S or fs_nebenbei(g, werte, True) is not None or (fs_programm(g) and fs_nebenbei(g, werte) is None):   # mit Fernstart nimmt die App das gemerkte Programm auch so
        return (None, None) if M is not None and not M.get('aus') and 0 <= t - M['letzt'] <= SMART_STEHT_LUECKE_S else weg()   # beim Ausschalten fallen Startzeit, Programm oder SmartGrid vor dem Status weg
    if M is None or M.get('aus') or M.get('prog') != p or abs(M['start'] - a) > SMART_NEU_S:   # verglichen mit dem letzten Lauf: eine Startzeit, die mit der Uhr mitlaeuft, ist dieselbe Wahl
        M = {'seit': t, 'prog': p}
    e, r = _t(_state(werte, E['ende'])) if E.get('ende') else None, meldet_werte(E, werte).get('restzeit')
    e = e if e is not None and e > a else a + r * 60.0 if r else M.get('ende') if abs((_zahl(M.get('start')) or 0.0) - a) <= SMART_NEU_S else None   # SMART_EIN_V1: im Aus meldet es nichts mehr
    zn['g_smart_steht'] = dict(M, start=a, letzt=t, **({'ende': e} if e is not None else {}))
    return a, None


def fs_ein_entity(g):   # SMART_EIN_V1: der Schalter des Herstellers, mit dem die App ein ausgegangenes Geraet startet, oder None
    e = (g.get('schalten') or {}).get('smart_ein')
    return e.get('entity') if SMART_EIN and SMART_STEHT and SMARTSTART and isinstance(e, dict) and not fs_programm(g) else None


def fs_smart_ein(g, werte, zn, t, aus, aktiv, dauer, angemeldet=False):   # SMART_EIN_V1: es ging aus, ohne je auf SmartStart zu warten, und behielt seine Wahl -> Merker {aus, start, ende, prog, geht, bot} oder None. gesehen: zuletzt lesbar aus
    # g_smart_ein: entsteht aus g_smart_steht (dort steht, woran 'von selbst ausgegangen' haengt) und lebt, solange es aus ist. um = eingeschaltet: je Beladung genau einmal, frei erst nach einem gesehenen Lauf, offener Tuer oder FS_MERKER_S.
    N = zn.get('g_smart_ein')
    if not isinstance(N, dict) or any(_zahl(N.get(k)) is None for k in ('aus', 'start', 'ende')):
        N = None
    def weg():
        if zn.get('g_smart_ein') is not None:
            zn['g_smart_ein'] = None   # nicht entfernen: der Treiber uebernimmt nur, was dasteht
        return None
    S = (g.get('schalten') or {}).get('status')
    if not fs_ein_entity(g) or not isinstance(S, dict):
        return weg()
    W, M = zn.get('g_ein_wahl'), zn.get('g_smart_steht')   # {start, prog, seit, nein}: die letzte Wahl am Geraet; nein = nicht starten. Ueberlebt die Tuer, endet mit Lauf, Ausgehen, anderer Wahl
    W = W if isinstance(W, dict) and _zahl(W.get('start')) is not None else None
    if isinstance(M, dict) and _zahl(M.get('start')) is not None and not M.get('aus'):
        gl_ = bool(W and W.get('prog') == M.get('prog') and abs(W['start'] - M['start']) <= SMART_NEU_S)
        W = {'start': M['start'], 'prog': M.get('prog'), 'seit': (_zahl(W.get('seit')) if gl_ else None) or t, 'nein': bool(gl_ and W.get('nein') and not angemeldet)}
    if aktiv:
        W = None
    if W is not None or zn.get('g_ein_wahl') is not None:
        zn['g_ein_wahl'] = W
    auf = any(_fs_tuer(werte, b) and str(_state(werte, b.get('entity'))).lower() not in TOT + ('none', str(b.get('zustand')).lower()) for b in S.get('nur_wenn') or [])
    if auf and zn.get('g_smart_steht') is not None:
        zn['g_smart_steht'] = None
    if aktiv or auf:   # gelaufen, oder jemand war an der Waesche: auch was vor dem Ausgehen gewaehlt war, gilt nicht mehr
        return weg()
    if N and N.get('um') is not None:
        return None if 0 <= t - (_zahl(N['um']) or 0.0) < FS_MERKER_S else weg()
    st = str(_state(werte, S.get('entity')))
    if st.lower() in TOT + ('none', 'not_connected'):
        return dict(N, geht=False) if N else None
    if st not in FS_AUS and st not in [str(x) for x in S.get('schlaf') or []]:   # jemand hat es eingeschaltet
        return weg()
    if N:
        lc_ = _t((_z(werte, S.get('entity')) or {}).get('last_changed'))
        if t - (_zahl(N.get('gesehen')) or N['aus']) >= SMART_EIN_LUECKE_S and lc_ is not None and lc_ > N['aus'] + LUECKE_S:   # App oder Miele lange weg, und es war nicht durchgehend aus: vielleicht ist die Waesche fertig
            return weg()
        N['gesehen'] = t
    if N is None:
        M, nein = zn.get('g_smart_steht'), bool(W and W.get('nein') and not angemeldet)
        if isinstance(M, dict) and nein:
            zn['g_smart_steht'] = None   # einen Lauf lang steht das Nein noch da, damit auch die Nachricht ausbleibt
            return None
        if W is not None:
            zn['g_ein_wahl'] = None
        if aus is None or not isinstance(M, dict) or _zahl(M.get('start')) is None:
            return None
        e = _zahl(M.get('ende'))
        N = {'aus': aus, 'start': M['start'], 'ende': e if e is not None and e > M['start'] else M['start'] + dauer * 60.0, 'prog': M.get('prog'), 'gesehen': t}
        zn['g_smart_ein'], zn['g_smart_steht'] = N, None
    if t >= N['start']:   # seine eigene Startzeit ist vorbei: nie hinterher
        return weg()
    geht = str(_state(werte, fs_ein_entity(g))).lower() == 'off' and fs_nebenbei(g, werte, True) is None   # 'off' heisst bei Miele auch: es laesst sich gerade einschalten; sonst ist der Schalter nicht verfuegbar
    N['bot'] = bool(N.get('bot') or geht)
    return dict(N, geht=geht)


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
    zn['g_ruht'] = t if sst in FS_ENDE + FS_AUS + FS_WACH + (FS_SMART,) or sst in [str(x) for x in list(S_.get('bereit') or FS_BEREIT) + list(S_.get('schlaf') or FS_SCHLAF)] else None   # unterbrochen, Fehler: was danach laeuft, ist nur der Rest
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
    bereit, fs_text, smart, smart_bis, ein, N_ = False, None, None, None, False, None
    g0 = g
    if fs:
        g = fs_smart_sicht(g, werte, (umfeld or {}).get('meldet'), zn, anm, M, t)   # SMART_PROGRAMM_V1
        sch = g['schalten']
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
        elif zn.get('g_nachlauf') and not aktiv and fs_ruhe(g, werte, smart_da):   # SMART_PROGRAMM_V1: der letzte Lauf kam ueber SmartStart
            zn['g_nachlauf'] = None
        if bereit and fehlt:
            bereit, fs_text = False, fehlt
        schlaeft = fs_schlaeft(g, werte)
        F_ = zn.get('g_fernstart') if isinstance(zn.get('g_fernstart'), dict) else {}
        geweckt = bool(anm is not None and F_.get('seit') == anm.get('seit') and F_.get('geweckt'))
        sst = str(_state(werte, (sch.get('status') or {}).get('entity')))
        wach = not aktiv and not schlaeft and (sst in FS_WACH or sst in [str(x) for x in ((sch.get('status') or {}).get('bereit') or FS_BEREIT)])
        ende_ = bool(fs_programm(g0)) and sst in FS_ENDE
        ende_neu = ende_ and not (zn.get('g_programm') or {}).get('endet')
        prog = fs_merken(g0, werte, zn, t, aktiv or ende_, wach, fs_schlaeft(g0, werte), anm)   # schlaeft zaehlt hier auch nach SmartStart: ausgeschaltet und spaeter dasselbe Programm ist eine neue Wahl
        fs_dauer_lernen(g0, werte, zn, t, aktiv, sst)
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
        an_ein = anm is not None and fs_ein_entity(g0) and not (F_.get('seit') == anm.get('seit') and F_.get('druecke'))   # SMART_EIN_V1: der Mensch stellt es noch einmal neu ein, waehrend es schon eingeplant ist
        smart_bis, sf_ = fs_smart_steht(g0, werte, (umfeld or {}).get('meldet'), zn, t, anm is not None and not an_ein, aktiv or bereit)   # SMART_STEHT_V1
        dv_ = z.get('dauer_min', EINMAL_DAUER_MIN)
        N_ = fs_smart_ein(g0, werte, zn, t, sf_, aktiv, _zahl(dv_.get('vorgabe') if isinstance(dv_, dict) else dv_) or EINMAL_DAUER_MIN, anm is not None and (M or {}).get('phase') != 'fertig')   # SMART_EIN_V1
        if fs_ein_entity(g0) and (zn.get('g_ein_wahl') or {}).get('nein'):   # abgemeldet, solange es noch an war
            sf_ = None
        if N_:
            ruhe_, ein = False, N_['geht']   # es wartet auf uns: sonst gaelte 'Nicht starten' nicht
            sf_ = N_['aus'] if t - N_['aus'] >= SMART_EIN_WARTE_S and (not ein and not N_.get('bot') or (zn.get('g_erkennen') or {}).get('grund') == 'keine Anmeldung') else None   # nie angeboten, oder der Motor meldete es nicht an
            fs_text = 'ausgeschaltet, wird zum Start eingeschaltet' if ein else 'ausgeschaltet, laesst sich gerade nicht einschalten'
            if ein:
                bereit, smart = True, {'start': N_['start'], 'ende': N_['ende']}
            teile['fernstart'].update(bereit=bereit, lage=fs_text, ein=ein)
        if sf_ is not None:
            teile['smart_aus'] = _iso_lokal(sf_)
        if smart:   # SMARTSTART_V1: Leser Motor (Frist der Anmeldung)
            teile['fernstart']['smart'] = dict((k, _iso_lokal(v)) for k, v in smart.items())
        if g is not g0:   # SMART_PROGRAMM_V1: Leser FernstartTeil (zweiter Befehl)
            teile['fernstart'].update(smart_weg=True, nummer=fs_nummer(g0, str(_state(werte, fs_programm(g0)['entity']))) if smart else None)
        if fs_programm(g):
            teile['fernstart'].update(programm=prog, nummer=fs_nummer(g, prog), schlaeft=schlaeft, dauer_min=fs_dauer(g, zn, prog))
        if MELDET:   # GERAET_MELDET_V1, LAUF_MERKEN_V1
            jetzt_ = meldet_werte((umfeld or {}).get('meldet'), werte)
            steht_ = (smart is not None and not ein) or sst in [str(x) for x in ((sch.get('status') or {}).get('bereit') or FS_BEREIT)]
            meldet_merken(zn, jetzt_, t, steht_ and (not fs_programm(g) or not prog or jetzt_.get('programm') == prog), bool(fs_programm(g) and (zn.get('g_programm') or {}).get('geweckt')))   # wieder eingeschaltet zeigt es sein Standardprogramm: gemerkt bleibt, was gewaehlt war
            vor_ = meldet_gilt(zn, jetzt_.get('programm'), t)
            if (umfeld or {}).get('meldet') or zn.get('g_messung'):
                lauf_merken(zn, t, aktiv, sst in FS_ENDE, w, vor_ or {k: v for k, v in jetzt_.items() if k != 'restzeit'}, sst != 'None' and sst.lower() not in TOT)
            was_ = {} if aktiv or not (bereit or fs_programm(g) and prog) else meldet_gilt(zn, prog if fs_programm(g) else N_.get('prog') if ein else jetzt_.get('programm'), t)
            if was_:
                d_, k_ = lauf_erwartet(zn, was_)
                teile['fernstart'].update(programm=was_.get('programm'), kwh=k_, **({'dauer_min': d_, 'dauer_von': 'geraet'} if d_ is not None else {}))
    erk = bool(ERKENNEN and not fs and z.get('start_erkennen') is True)

    def kein_ein():   # SMART_EIN_V1: diese Waesche startet die App nicht mehr, ob das Geraet schon aus ist oder noch ausgeht; eine neue Wahl am Geraet ist eine neue
        if isinstance(zn.get('g_smart_ein'), dict) and zn['g_smart_ein'].get('um') is None:
            zn['g_smart_ein'] = None
        if isinstance(zn.get('g_ein_wahl'), dict):
            zn['g_ein_wahl'] = dict(zn['g_ein_wahl'], nein=True)

    def ende(on_ids, grund):
        soll = dict((k, 'on' if k in on_ids else 'off') for k in ids)
        if fs and M is not None and M.get('phase') == 'fertig' and (zn.get('g_verpasst') or {}).get('t') == t and fs_ein_entity(g0):
            kein_ein()   # SMART_EIN_V1: die Frist ist verpasst, dieselbe Waesche wird nicht noch einmal angemeldet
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
                if fs_programm(g0) and M.get('phase') == 'fertig':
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
                elif teile['einmal']['phase'] == 'laeuft' and _zahl(M.get('start')) is not None:   # ENDE_ECHT_V1 (27.12.2026, erster Lauf des Waschtrockners: 117 statt 99 min, die letzten 18 stand nichts im Zeitband)
                    mr_ = None
                    if any(an.values()) if fs else w is not None and w > fw:   # gesehen, dass es laeuft: das Ende liegt nie in der Vergangenheit
                        M['ende_nie_vor'] = t + ENDE_RAND_S
                        mr_ = meldet_werte((umfeld or {}).get('meldet'), werte).get('restzeit') if fs else None
                    if mr_ is not None:   # im Lauf weiss es das Geraet selbst am besten; unter zehn Minuten Rest gilt sein letztes Wort
                        M['ende_echt'] = t + mr_ * 60.0
                    en_ = _zahl(M.get('ende_echt')) or (_zahl(M['start']) + da_ * 60.0 if da_ else None)
                    en_ = max(en_, _zahl(M.get('ende_nie_vor')) or en_) if en_ is not None else None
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
    if not fs:
        try:
            aw_ = verweis(ERKENNEN_ANLAUF_W if z.get('anlauf_w') is None else z['anlauf_w'], werte, t, fm, wo='ziel.anlauf_w')
        except Exception:   # gerade unlesbar: das Zusehen haelt nie die Regel auf
            aw_ = ERKENNEN_ANLAUF_W
        _ruhe_sehen(zn, w, any(an.values()), t, aw_, str(m_))
        if K and all(str(_state(werte, k_['entity'])).lower() == 'off' for k_ in K):   # ANLERNEN_V2: wirklich aus, nicht nur unerreichbar
            zn['g_ruhe']['strom_weg'] = t
    if erk and not fs and anm is None and zn.get('g_frei_einmal') and w is not None and w > aw_:   # OHNE_LAUF_V1: der Mensch startet sie nach dem misslungenen Start selbst -> diesmal nicht anhalten
        zn['g_verpasst'] = zn['g_frei_einmal'] = None
        zn['g_erkennen'] = {'phase': 'frei', 'seit': t}
        _ruhe_mensch(zn)   # EINGESCHALTET_V1: gilt auch, wenn es davor ganz aus war, und bis sie wirklich laeuft (nicht nur zuckt)
    if SPERR_WARTET and anm is None and not fs and M is not None and M.get('phase') == 'wartet' and M.get('sperrt') and _nur_abgelaufen(z, M, werte, t) \
            and not any((_zahl(((zn.get('g_kontakte') or {}).get(k) or {}).get('fremd_an')) or 0.0) >= (_zahl(M.get('wartet_seit')) or t) for k in ids):
        zu_gr = _sperr_wartet(sz, werte, t, fm, M, {}, math.inf, False)   # SPERR_WARTET_V1: niemand hat abgemeldet, sie ist nur abgelaufen, und niemand hat die Steckdose selbst eingeschaltet
        if zu_gr:
            return ende([], zu_gr)
    if anm is None:   # ohne Anmeldung: Normalzustand (an) -- das Geraet laeuft wie ohne Steuerung
        war = (M is not None and M.get('phase') != 'fertig') or bool(fs and knopf_geraet and zn.get('g_nachlauf'))   # NACH_LAUF_V2: steht es nach dem Lauf noch startbereit da (Samsung, LG: 'stop' mit Fernstart an), ist das keine neue Waesche
        if fs and war and fs_ein_entity(g0) and isinstance(zn.get('g_ein_wahl'), dict) and (luecke_ or (_zahl(zn['g_ein_wahl'].get('seit')) or 0.0) < t):   # erst in diesem Lauf gewaehlt: die alte Anmeldung galt einer anderen Waesche
            kein_ein()   # Nicht starten, solange es noch an war
        zn.pop('g_einmal', None)
        M = None
        if fs or erk:
            return _ohne_anmeldung_erkennen(fs, erk, z, werte, t, fm, w, fw, fmin, an, bereit, war, zn, ende, ids, ruhe_ if fs and knopf_geraet else False if fs and smart_da and (sst in (FS_SMART, 'None') or sst.lower() in TOT) else None,   # SMART_PROGRAMM_V1: wartend oder unlesbar ist keine Ruhe, sonst gaelte 'Nicht starten' nach einem Aussetzer nicht mehr
                                            nur_std=bool(fs and (fs_text or '').startswith('kein Programm gewaehlt (es zeigt nur')),
                                            knopf_zu=bool(fs and fs_knopf_zu(g, werte, aktiv, bereit)), smart_geht=bool(fs and smart_da), steht=smart_bis)
        return ende(ids, 'keine Anmeldung -- Normalzustand (an)')
    if fs or erk:
        zn['g_erkennen'] = {}   # mit Anmeldung ruht das Erkennen
    alt_ = None if M is None or M.get('seit') != anm.get('seit') else _zahl(M.get('fertig_bis'))   # FRIST_FELD_V1
    if M is None or M.get('seit') != anm.get('seit'):   # eine neue Anmeldung beginnt von vorn
        M = zn['g_einmal'] = {'seit': anm.get('seit'), 'phase': 'wartet', 'wartet_seit': t, 'popup_k': (M or {}).get('popup_k')}
    if smart:   # SMARTSTART_V1
        M['selbst'] = None if ein else smart['start'] if smart['start'] is not None else M.get('selbst')   # SMART_EIN_V1: gemessen 01.01.2027, ausgegangen startet es nicht von selbst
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
    if dr_ and g is g0 and not F_.get('test') and not F_.get('ein') and any(an.values()) and 0 <= t - dr_[-1] <= FS_ANLAUF_S:   # FS_ECHT_V1: selbst gesendet, und es lief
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
        if bereit or any(an.values()) or (an_ein and smart_bis is not None):   # SMART_EIN_V1: eben neu eingestellt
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
    if ein:   # SMART_EIN_V1: nach seiner eigenen Startzeit schaltet die App nichts mehr ein, also auch bei abweichender Laufdauer davor
        frist = min(frist, N_['start'] - SMART_RAND_S)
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
            al_ = _zahl((zn.get('g_ruhe') or {}).get('anlauf')) if ANLAUF_FRISCH else None
            if laeuft_k and not hand and w is not None and w > fw and al_ is not None and 0 <= t - al_ <= ANLAUF_FRISCH_S and (_zahl(M.get('wartet_seit')) or t) >= al_:
                M['frisch'] = True   # ANLAUF_FRISCH_V1: eben am Geraet gestartet, dann angemeldet -> anhalten, zur besten Zeit weiter
            elif laeuft_k and w is not None and w > fw:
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
        if not fs:
            (zn.get('g_ruhe') or {}).pop('anlauf', None)   # ANLAUF_FRISCH_V1: ein beschlossener Lauf ist nie wieder ein frischer Anlauf (neue Anmeldung, Aussetzer)
        ak = laeuft_k if fs else (w is not None and w > fw)
        weg_ = False
        if not fs and r_ is not None and t - r_ > AUS_LUECKE_S and isinstance(zn.get('g_ruhe'), dict):
            zn['g_ruhe'].pop('strom_weg', None)   # ANLERNEN_V2: die App sah nicht, wie es anlief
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
            M.setdefault('lief_ab', t)
            M['am_stueck'], M['still_ab'] = _zahl(M.get('am_stueck')) or t, None   # ANLERNEN_V2: ein Zucken davor zaehlt nicht
            if not fs and t - M['am_stueck'] >= WEITER_S:
                _weiter(zn, anm, M, True)
            zn['g_frei_einmal'] = None   # sie lief: der naechste Start wird wieder erkannt
        else:
            M['still_ab'] = _zahl(M.get('still_ab')) or t
            if t - M['still_ab'] >= STILL_S:   # kurz still gehoert dazu: die Trommel haelt zwischendurch an
                M['am_stueck'] = None
        if not fs and laeuft_k:
            M['strom_zuerst'] = _zahl(M.get('strom_zuerst')) or t   # ANLERNEN_V2: anders als strom_ab beginnt es nach einem Aussetzer nicht neu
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
        if fs and F_.get('ein') and not F_.get('knopf') and dr_ and smart and not ak and not M.get('ueber') and not luecke_:   # SMART_EIN_V1: eingeschaltet wartet es jetzt doch auf SmartStart -> einmal sein Start-Knopf
            M.pop('ruhte', None)
            return ende(ids, 'eingeschaltet, wartet auf SmartStart')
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
                if M['unter_seit'] - (_zahl(M.get('lief_ab')) or _zahl(M.get('start')) or 0.0) < KURZ_LAUF_S:
                    _ruhe_mensch(zn)   # EINGESCHALTET_V1: vielleicht nur Anzeige oder Pumpe, dann startet der Mensch gleich selbst
                if zn.get('g_messung'):   # LAENGE_V1
                    lauf_merken(zn, t, False, True, w, bis=M['unter_seit'])
                return ende(ids, 'fertig: %g min unter %g W -- Normalzustand (an)' % (fmin, fw))
        elif not fs and lesbar and t - (_zahl(M.get('strom_ab')) or t) >= OHNE_LAUF_ENDE_S:   # OHNE_LAUF_V1: Strom ist da, aber es laeuft nichts (die Maschine merkt sich den Start nicht oder ist aus)
            M.update(phase='fertig', fertig_t=t)
            if popup_k:
                zn['g_popup_erledigt'] = popup_k
            if M.get('blind') and not M.get('ohne_lauf'):   # vielleicht lief sie in der Luecke: still zu Ende
                _ruhe_mensch(zn)
                return ende(ids, 'fertig -- Normalzustand (an)')
            zn['g_verpasst'] = {'t': t, 'text': 'Start um %s blieb ohne Lauf' % _hhmm(_zahl(M.get('start')) or t)}
            zn['g_frei_einmal'] = True   # bis zum naechsten echten Anlauf
            _weiter(zn, anm, M, False)
            return ende(ids, 'fertig -- Normalzustand (an)')
        gr = 'laeuft seit %s%s' % (_hhmm(_zahl(M.get('start')) or t), ' (von Hand gestartet)' if M.get('hand') else '')
        if not lesbar:
            gr += '; Leistung unlesbar -- fertig nicht erkennbar'
        return ende(ids, gr)
    fb_, as_ = _t(anm.get('fertig_bis')), _t(anm.get('seit'))
    zu_gr = _sperr_wartet(sz, werte, t, fm, M, anm, frist, fb_ is not None and as_ is not None and fb_ <= as_ + 120.0) if SPERR_WARTET and not fs else None
    M['sperrt'], M['anm_ab'] = bool(zu_gr), None if as_ is None else (as_ + SPERR_OHNE_BIS_S if fb_ is None else fb_) + SPERR_ABLAUF_S
    if zu_gr:
        return ende([], zu_gr)
    # wartet: Freigabe aus / Sperre -> Normalzustand (die Steuerung haelt ein Geraet nie gegen den Nutzer an)
    if sz.get('freigabe') and zu_gr is None:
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


def _nur_abgelaufen(z, M, werte, t):   # SPERR_WARTET_V1: die Anmeldung ist weg -- hat niemand abgemeldet? Im Popup stuende der Schalter dann auf aus, sonst waere sie vor ihrem Ablauf weg
    h_ = z.get('anmeldung_helfer')
    if str(M.get('seit')).startswith('popup:'):
        return _ist_verweis(h_) and str((_z(werte, h_['entity']) or {}).get('state')).lower() != 'off'
    return t >= (_zahl(M.get('anm_ab')) or math.inf)


def _sperr_wartet(sz, werte, t, fm, M, anm, frist, sofort):   # SPERR_WARTET_V1
    """-> Grund, aus dem die Steckdose einer wartenden Maschine aus bleibt; '' = die Frist ist da und der Sperrschalter nur nicht lesbar: starten; None = nichts sperrt, oder der
    Mensch will sie jetzt: 'jetzt starten' (sofort), oder er hat am Geraet gestartet, als der Schalter schon auf Aus stand (dann mischt sich die App nicht ein).
    M['frei']: wie der Schalter zuletzt stand, seit die Anmeldung wartet; M['zu']: die Sperre, die zuletzt galt -- kurz nicht lesbar hebt sie nicht auf"""
    if sofort:
        return None
    for i, s in enumerate(sz.get('sperren') or []):
        w_, unl_, tx = bedingung(s, werte, t, fm)
        if w_ or unl_ and M.get('zu') == i:
            M['zu'] = i
            return 'gesperrt: %s -- startet nicht' % tx
        if M.get('zu') == i:
            M.pop('zu')
    if not sz.get('freigabe'):
        return None
    w_, unl_, tx = bedingung(sz['freigabe'], werte, t, fm)
    if not unl_ and (w_ or M.get('frei') is not None or anm.get('von') != 'erkannt'):
        M['frei'] = w_
    if w_:
        return None
    if M.get('frei') is False:
        return 'aus von Hand: %s -- startet nicht' % tx
    return ('Sperrschalter nicht lesbar: %s -- wartet bis spaetestens %s' % (tx, _hhmm(frist)) if t < frist else '') if unl_ else None


def _ruhe_sehen(zn, w, kon, t, an_, mess=None):   # EINGESCHALTET_V1 + ANLAUF_FRISCH_V1 (rein bis auf den Merker g_ruhe): was der Stecker vor dem Anlauf zeigte
    # g_ruhe: t letzter Blick; ab: Ruhe (<= anlauf_w) seit; aus_ab: ganz aus (<= AUS_W) seit; klein_ab/klein: die Messung zeigt so kleine Leistungen;
    #   war_aus: seit dem letzten Ausschalten lief nichts; anlauf: Beginn eines Laufs, vor dem es sicher ruhte; mensch: abgemeldet oder misslungener Start -> der naechste Lauf gehoert dem Menschen;
    #   mess: fuer welche Messung klein gilt. Alles nur ununterbrochen und bei eingeschaltetem Stecker gesehen.
    R = dict(zn['g_ruhe']) if isinstance(zn.get('g_ruhe'), dict) else {}
    zn['g_ruhe'] = R
    if R.get('mess') != mess:   # Stecker oder Sensor getauscht: von vorn
        R.clear()
        R['mess'] = mess
    l_ = _zahl(R.get('t'))
    if w is None or not kon or l_ is None or not 0 <= t - l_ <= ERKENNEN_LUECKE_S:   # nicht gesehen zaehlt nicht
        for k in ('ab', 'aus_ab', 'klein_ab', 'gross_ab', 'war_aus', 'anlauf'):
            R.pop(k, None)
    elif t - l_ > AUS_LUECKE_S:
        for k in ('aus_ab', 'war_aus'):
            R.pop(k, None)
    if w is None or not kon:
        return R
    R['t'] = t
    if AUS_W < w <= KLEIN_W:
        R.setdefault('klein_ab', t)
        R['fein'] = R.get('fein') or abs(w - round(w)) > 0.01
        if R['fein'] and t - R['klein_ab'] >= KLEIN_MIN * 60.0:
            R['klein'], R['klein_w'] = True, round(w, 1)
    else:
        R.pop('klein_ab', None)
        R.pop('fein', None)
    if AUS_W < w <= an_ and not R.get('klein'):   # ANLERNEN_V2: steht startbereit, aber zu viel oder nur in ganzen Watt; nach einem Lauf erst nach der langen Ruhe, sonst weicht es vielleicht ein
        R.setdefault('gross_ab', t)
        if t - (_zahl(R['gross_ab']) or t) >= (ERKENNEN_RUHE_MIN if R.get('lief') else KLEIN_MIN) * 60.0:
            R['gross'], R['gross_w'] = True, round(w, 1)
    else:
        ga_ = _zahl(R.pop('gross_ab', None))
        if R.get('klein') or (w > an_ and ga_ is not None and t - ga_ < ERKENNEN_RUHE_MIN * 60.0):   # direkt danach lief es an: vielleicht zog es nur Wasser
            R.pop('gross', None)
            R.pop('gross_w', None)
    if w <= AUS_W:
        R.setdefault('aus_ab', t)
        if R.get('klein') and t - (_zahl(R['aus_ab']) or t) >= NULL_S:
            R['null'] = True   # ANLERNEN_V2: startbereit und ganz aus sind beide gesehen
    if EINGESCHALTET and R.get('klein') and not R.get('mensch') and _zahl(R.get('aus_ab')) is not None and (t if w <= AUS_W else l_) - R['aus_ab'] >= AUS_MIN * 60.0:
        R['war_aus'] = True
    if w > AUS_W:
        R.pop('aus_ab', None)
    if w > BEREIT_W:
        ab_ = R.pop('ab', None)
        if w <= an_:   # zieht Wasser oder weicht ein, ohne dass wir den Anlauf sahen: spaeter waere es mitten im Lauf
            R.pop('war_aus', None)
    else:
        ab_ = R.setdefault('ab', t)
    if w <= an_:
        return R
    if R.get('war_aus') or (_zahl(ab_) is not None and l_ - ab_ >= ERKENNEN_RUHE_MIN * 60.0):
        R['anlauf'] = t
        R['nach_aus'] = bool(R.get('war_aus'))
    R.pop('war_aus', None)
    if R.get('mensch'):
        R['mensch_lief'] = (_zahl(R.get('mensch_lief')) or 0.0) + (min(t - l_, 60.0) if l_ is not None and 0 <= t - l_ <= ERKENNEN_LUECKE_S else 0.0)
        if R['mensch_lief'] >= MENSCH_LAUF_S:
            R.pop('mensch')
            R.pop('mensch_lief')
    R['lief'] = True
    return R


def _weiter(zn, anm, M, ja):   # ANLERNEN_V2: der Mensch drueckte Start, die App nahm den Strom weg und gab ihn wieder -- lief das Geraet von selbst weiter?
    R = zn.get('g_ruhe')
    if isinstance(R, dict) and (anm or {}).get('von') == 'erkannt' and not M.get('hand') and not M.get('blind') and _zahl(R.get('strom_weg')) is not None:
        sw_ = _zahl(R.pop('strom_weg'))
        if sw_ < (_t(anm.get('seit')) or 0.0) - 90.0:   # die Steckdose war diesmal nie aus
            return
        if ja and (_zahl(M.get('am_stueck')) or 0.0) - (_zahl(M.get('strom_zuerst')) or 0.0) > ANLAUF_WEITER_S:   # erst viel spaeter: vielleicht drueckte der Mensch noch einmal Start
            return
        R['weiter'] = ja


def _ruhe_mensch(zn):   # EINGESCHALTET_V1: abgemeldet ('Nicht starten', 'Jetzt starten') oder der Start der App misslang -> der naechste Lauf laeuft durch, auch wenn es davor ganz aus war
    R = dict(zn['g_ruhe']) if isinstance(zn.get('g_ruhe'), dict) else {}
    for k in ('aus_ab', 'war_aus', 'nach_aus', 'anlauf'):
        R.pop(k, None)
    zn['g_ruhe'] = dict(R, mensch=True, mensch_lief=0.0)


def _nach_aus(zn, t):   # EINGESCHALTET_V1: beginnt genau jetzt der erste Lauf nach dem Ausschalten?
    R = zn.get('g_ruhe') or {}
    return bool(R.get('nach_aus')) and _zahl(R.get('anlauf')) == t


def _ohne_anmeldung_erkennen(fs, erk, z, werte, t, fm, w, fw, fmin, an, bereit, war, zn, ende, ids, ruhe_=None, nur_std=False, knopf_zu=False, smart_geht=False, steht=None):   # START_ERKENNEN_V1 + FERNSTART_V1
    EK = dict(zn.get('g_erkennen')) if isinstance(zn.get('g_erkennen'), dict) else {}
    zn['g_erkennen'] = EK
    normal = [] if fs else ids
    nt = 'Normalzustand' if fs else 'Normalzustand (an)'
    aktiv = any(an.values()) if fs else (w is not None and w > fw)
    if war and not fs:
        _ruhe_mensch(zn)
    if war and EK.get('phase') != 'frei':   # abgemeldet/abgelaufen mitten im Warten oder Lauf: das Geraet gehoert dem Nutzer, bis es ruht
        EK.clear()
        EK.update(phase='frei', seit=t)
    if EK.get('phase') == 'erkannt' and t - (_zahl(EK.get('seit')) or t) >= EINMAL_PLAN_WARTE_MIN * 60.0:
        EK.clear()
        EK.update(phase='frei', seit=t, grund='keine Anmeldung')
        if not fs:
            _ruhe_mensch(zn)
    if EINGESCHALTET and not fs and EK.get('phase') == 'frei' and ((zn.get('g_ruhe') or {}).get('war_aus') or _nach_aus(zn, t)):
        EK.clear()   # EINGESCHALTET_V1: ganz ausgeschaltet, der Lauf ist sicher vorbei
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
        return ende([], 'keine Anmeldung -- %s%s' % (nt, '; auf SmartStart bis %s eingestellt, die App kann es gerade nicht starten' % dt.datetime.fromtimestamp(steht).strftime('%H:%M') if steht else '; zeigt nur sein Standardprogramm' if nur_std else ('; startbereit, aber es wartet noch nicht auf SmartStart' if smart_geht else '; startbereit, aber sein Start-Knopf ist gesperrt') if knopf_zu else ''))
    # Stecker mit start_erkennen
    try:
        an_ = verweis(ERKENNEN_ANLAUF_W if z.get('anlauf_w') is None else z['anlauf_w'], werte, t, fm, wo='ziel.anlauf_w')
    except Exception:   # die Schwelle ist unlesbar: der Anlauf kann jetzt sein -> die Ruhe davor zaehlt danach nicht mehr
        EK.pop('ruhe_ab', None)
        return ende(ids, 'keine Anmeldung -- %s; Schwelle fuer den Start unlesbar, Start nicht erkennbar' % nt)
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
    ruhe_ok = ruhe_ok or (EINGESCHALTET and _nach_aus(zn, t))   # EINGESCHALTET_V1: es war ganz aus, dies ist der erste Anlauf danach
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
    K, bu = (g2.get('schalten') or {}).get('kontakte') or [], te.get('budget') if isinstance(te.get('budget'), dict) else {}
    if None not in (_zahl(bu.get('heute')), _zahl(bu.get('max'))) and _zahl(bu['heute']) >= _zahl(bu['max']):   # BUDGET_SELBST_V1: auch die Tagesmenge aus woraus.budget ist erreicht
        return True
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
    E.update(x_ for n_ in ('ww_c', 'akku_lade_weitere') for x_ in ((umfeld or {}).get('rollen') or {}).get(n_) or [])   # AKKU_ZUERST_V1
    for g2 in (umfeld or {}).get('geraete') or []:
        if isinstance(g2, dict) and g2.get('id') != g.get('id'):
            walk({'leistung': g2.get('leistung')})
            if RESERVE_BEZUG and bezug_zaehlt(((g.get('woraus') or {}).get('gern') or {}).get('ueberschuss')):   # RESERVE_BEZUG_V1: laeuft es, ist es warm genug?
                walk({'schalten': g2.get('schalten'), 'ziel': g2.get('ziel')})
    z = zeuge_fuer(g)
    if z:
        E.update(z[0])
    return sorted(E)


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

    @property
    def fremd_pause_s(self):
        return (self.hand_min() or 0.0) * 60.0

    def _fremd_verstellt(self, zustand, m, z, g, lc, t, wer=''):
        """FREMD_GERAET_V1: dort (Zustand z) steht nicht mehr g. m['um'] = [wann, was]: unsere letzte bestaetigte Sendung dort. -> rahmen.fremd_merken. Nicht gezaehlt: was wir gar nicht gestellt haben,
        ein angemeldetes Haushaltsgeraet (dort schaltet ein Mensch ein) und alles nach einer Laufluecke (dann stellte der Schutz in Home Assistant zurueck)."""
        um = self._um(m)
        if um is None or um[1] != g or ist_einmal(self.g) or (self.ablage and rahmen._weg_min(self.ablage, dt.datetime.fromtimestamp(t, dt.timezone.utc)) is not None):
            return
        rahmen.fremd_merken(zustand, t, max(0.0, (t if lc is None else lc) - um[0]), rahmen.fremd_programm(z), self.fremd_pause_s, wer)

    def _fremd_weg(self, zustand, m, steht, t, wer=''):
        um = self._um(m)
        if steht and um is not None and um[1] == m.get('geschrieben'):
            rahmen.fremd_steht(zustand, t, t - um[0], self.fremd_pause_s, wer)

    @staticmethod
    def _um(m):   # FREMD_GERAET_V1: [wann, was] oder None (nie gestellt, unlesbar)
        um = m.get('um')
        return um if isinstance(um, list) and len(um) == 2 and _zahl(um[0]) is not None else None

    def _sofort_zurueck(self, zustand, offen):
        """FREMD_GERAET_V1: nach unserem Befehl steht dort wieder, was vorher stand, aber Home Assistant hat seitdem eine Aenderung gesehen -- unser Wert kam an, und etwas anderes nahm ihn
        sofort zurueck (eine Automation braucht dafuer Sekundenbruchteile). Bleibt HA beim alten Zustand, kam der Befehl nur nicht an: das zaehlt nicht."""
        t, zahl = self.uhr(), self.art() == 'zahl'
        for d_ in offen:
            m = zustand.setdefault('g_zahl', {}) if zahl else zustand.setdefault('g_kontakte', {}).setdefault(d_[2], {})
            try:
                z = self.ha.zustand(d_[0])
            except Exception:   # HA antwortet gerade nicht: das Zaehlen faellt aus, der Lauf geht weiter wie ohne
                continue
            wand, lc = _zahl((m.get('verlangt') or {}).get('wand')) if zahl else _zahl(m.get('verlangt_wand')), _t((z or {}).get('last_changed'))
            if wand is None or lc is None or lc < wand or _state({d_[0]: z}, d_[0]) != _state(self._werte, d_[0]):
                continue
            m['um'] = [wand, d_[1]]
            self._fremd_verstellt(zustand, m, z, d_[1], lc, t, '' if zahl else d_[2])

    def ist_kurz(self):
        if self.art() == 'zahl':
            return {'wert': _zahl(_state(self._werte, self.g['schalten'].get('entity')))}
        return dict((k['id'], _state(self._werte, k['entity'])) for k in self.kontakte())

    def _stecker_aus(self):   # STECKER_AUS_V1: gilt hier "von Hand aus bleibt aus"?
        return STECKER_AUS_BLEIBT and ist_einmal(self.g) and normal_kontakt(self.g) == 'on'

    def _anmeldungen(self, zustand, t):   # STECKER_AUS_V1: {Kennung: von} der Anmeldungen, die gerade gelten (App, Popup)
        a = (self.umfeld or {}).get('anmeldung') if isinstance(self.umfeld, dict) else None
        da = {a.get('seit'): a.get('von')} if isinstance(a, dict) and isinstance(a.get('seit'), str) else {}
        p = popup_anmeldung(self.g, self._werte, t, zustand)
        if p:
            da[p['seit']] = 'popup'
        return da

    def _neu_angemeldet(self, k, kz, zustand, t):   # STECKER_AUS_V1: kam nach dem Ausschalten von Hand eine Anmeldung dazu? Eine von selbst erkannte zaehlt nie
        da = self._anmeldungen(zustand, t)
        alt = kz.get('hand_anm')
        if not isinstance(alt, list):   # der erste Blick nach dem Ausschalten: alt ist, was der Treiber schon kannte oder was vor dem Ausschalten da war
            M = zustand.get('g_einmal') if isinstance(zustand.get('g_einmal'), dict) else {}
            lc = lambda e: _t((self._werte.get(e) or {}).get('last_changed')) or 0.0   # noqa: E731
            um = lc(k['entity']) or t
            alt = [x for x in (M.get('seit'), M.get('popup_k')) if x]
            for x, von in da.items():
                seit = lc(((self.g.get('ziel') or {}).get('anmeldung_helfer') or {}).get('entity')) if von == 'popup' else _t(x)
                if x not in alt and not (seit is not None and seit > um):
                    alt.append(x)
        elif not popup_unlesbar(self.g, self._werte):   # im Popup abgemeldet: dieselbe Zeit noch einmal gewaehlt ist wieder neu
            alt = [x for x in alt if not str(x).startswith('popup:') or x in da]
        kz['hand_anm'] = alt
        return any(x not in alt and von != 'erkannt' for x, von in da.items())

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
            if HAND_ENDE_ALLE and type(self) is GeraetTeil and not self._fremd and v is not None and st != v and not t - (_zahl(kz.get('verlangt_wand')) or -math.inf) <= STECKER_SPAET_S:   # die Sendung ging verloren und wird nicht mehr wiederholt: stellt spaeter jemand dorthin, ist es nicht unseres
                kz.pop('verlangt', None)
                kz.pop('verlangt_wand', None)
                v = None
            if self._stecker_aus() and not self._fremd:   # STECKER_AUS_V1
                if st == 'on':
                    kz.pop('hand_war', None)
                elif kz.get('hand_war') and not kz.get('hand_seit') and not self._anmeldungen(zustand, t) and not popup_unlesbar(self.g, self._werte):   # von Hand aus, angemeldet, wieder abgemeldet: bleibt aus
                    for x in ('hand_war', 'geschrieben', 'verlangt', 'verlangt_wand', 'bis', 'lauf_start'):
                        kz.pop(x, None)
                    v, g = None, None
                    kz['hand_seit'], kz['hand'], kz['hand_anm'] = t, '%s von Hand aus, wieder abgemeldet' % k['entity'], []
                elif self.uebernahme and g is None and v is None and not kz.get('hand_seit') and _zahl(zustand.get('g_regel_t')) is None and self._anmeldungen(zustand, t):   # das Gedaechtnis ging verloren, angemeldet ist es noch: das Aus war das Warten der App
                    g = kz['geschrieben'] = st
                    kz['bis'] = t + self.ablauf_s()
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
                    self._fremd_verstellt(zustand, kz, self._werte.get(k['entity']), g, lc, t, k['id'])   # FREMD_GERAET_V1
                    if v is not None and st != v:
                        hin.append('%s: Befehl %s noch nicht angekommen' % (k['id'], v))
                    bis_ = _zahl(kz.get('bis'))
                    if g == 'on' and st == no == 'off' and not ist_einmal(self.g) and nachladbar(self.g):   # NACHLADEN_V1
                        self._selbst_aus(kz, lc, hin, k['id'])
                    for x in ('geschrieben', 'verlangt', 'verlangt_wand', 'bis', 'lauf_start'):
                        kz.pop(x, None)
                    if (g == nn and st == no and hm is not None and (waerme_bauart(self.g) or freigabe_nur(self.g))   # STROMHEIZUNG_V1, HEIZSTAB_FREIGABE_V1: jemand hat unser Heizen/Sperren zurueckgenommen -- das gilt hand_min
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
                if self._stecker_aus():   # STECKER_AUS_V1
                    vorbei = st == no
                    if not vorbei and self._neu_angemeldet(k, kz, zustand, t) and self.uebernahme:   # nur, wenn die App stellen darf; nach dem Ausschalten angemeldet: der Mensch will, dass die App startet
                        hin.append('%s: Hand vorbei -- neu angemeldet' % k['id'])
                        for x in ('hand_seit', 'hand', 'hand_anm'):
                            kz.pop(x, None)
                        kz['geschrieben'], kz['bis'] = st, t + self.ablauf_s()   # sein 'aus' ist jetzt das Warten der App
                        kz['hand_war'] = True
                if not kz.get('hand_seit'):   # STECKER_AUS_V1: eben aufgehoben
                    pass
                elif vorbei:
                    hin.append('%s: Hand vorbei' % k['id'])
                    kz.pop('hand_seit', None)
                    kz.pop('hand', None)
                    kz.pop('hand_anm', None)
                    if st == nn and self.uebernahme and not self._fremd and ((HAND_ENDE_ALLE and type(self) is GeraetTeil) or waerme_bauart(self.g) or freigabe_nur(self.g) or bezug_zaehlt(((self.g.get('woraus') or {}).get('gern') or {}).get('ueberschuss'))):   # HAND_ENDE_V1 (V12, Zweitpruefer): was noch
                        kz['geschrieben'], kz['bis'] = st, t + self.ablauf_s()   # laeuft, gilt ab jetzt als unseres -- sonst waere derselbe Wert im naechsten Lauf wieder Hand
                        kz.setdefault('lauf_start', hs)
                else:
                    self._pausiert[k['id']] = kz.get('hand') or 'Hand'
                    hin.append('%s: Hand -- ruht %s' % (k['id'], 'bis er wieder %s ist' % ('an' if no == 'on' else 'aus') if hm is None or self._stecker_aus() else 'bis %s' % dt.datetime.fromtimestamp(hs + hm * 60.0).strftime('%H:%M')))
            elif not self._fremd:
                self._fremd_weg(zustand, kz, kz.get('geschrieben') == st, t, k['id'])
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
                self._fremd_verstellt(zustand, zz, self._werte.get(sch.get('entity')), g, _t((self._werte.get(sch.get('entity')) or {}).get('last_changed')), t)   # FREMD_GERAET_V1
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
            self._fremd_weg(zustand, zz, True, t)
            bis = _zahl(zz.get('bis'))
            if bis is not None and bis >= t:
                zz['bis'] = t + self.ablauf_s()
            else:
                self._abgelaufen.append('wert')
        return hand

    def _bestaetigen_kontakt(self, kz, ziel, wand=None):
        t = self.uhr()
        kz['geschrieben'], kz['um'] = ziel, [t if wand is None else wand, ziel]   # um: FREMD_GERAET_V1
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
        zz['geschrieben'], zz['um'] = ziel, [t if wand is None else wand, ziel]   # um: FREMD_GERAET_V1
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
        if SPERR_WARTET and ist_einmal(self.g) and isinstance(M, dict) and M.get('phase') == 'wartet' and M.get('sperrt'):   # SPERR_WARTET_V1: auch nach ihrer Frist
            return True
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
                E['grund'] = '%s%s%s' % (E['grund'], ''.join('; %s: Hand ruht%s' % (x, ', bleibt aus' if self._stecker_aus() else '') for x in sorted(self._pausiert)),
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
                self._sofort_zurueck(zustand, offen)   # FREMD_GERAET_V1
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
WP_PLAN_LETZT = True   # NEUSTART_ABSICHT_V1 (26.12.2026): nach einem Neustart von Home Assistant fehlt der Sensor des Plans 2 bis 4 min; ein laufender Lauf behaelt so lange den letzten, solange er frisch ist. False = wie bisher ohne Plan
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
        return {'entity_id': eid, 'state': st, 'attributes': {}, 'last_changed': z.get('last_changed'), 'last_updated': z.get('last_updated'),
                'context': z.get('context')}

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
                    'last_changed': z.get('last_changed'), 'last_updated': z.get('last_updated'),
                'context': z.get('context')}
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
            self._fremd_verstellt(zustand, kz, z, 'on', _t((z or {}).get('last_changed')), t, k['id'])   # FREMD_GERAET_V1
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
            self._sofort_zurueck(zustand, [] if self._ls_nur_wert else self._diff)   # FREMD_GERAET_V1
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
        t = self._jetzt or self.uhr()
        if F.get('seit') != seit:   # SMART_PROGRAMM_V1: ein Druck von eben gilt auch nach neuer Anmeldung ('Jetzt starten'): vielleicht laeuft es schon, und der Lauf ist nur noch nicht gemeldet
            F = {'seit': seit, 'druecke': [x for x in F.get('druecke') or [] if isinstance(x, (int, float)) and 0 <= t - x < FS_ANLAUF_S] if L.get('smart_weg') else []}
        zustand['g_fernstart'] = F
        dr = [x for x in F.get('druecke') or [] if isinstance(x, (int, float))]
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
        einmal = bool(F.get('test') or F.get('ein') or L.get('ein') or (fs_programm(self.g) and not L.get('smart_weg')) or fs_aktion(self.g)) or str(self._knopf()).split('.', 1)[0] not in ('button', 'input_button')   # eine traege Cloud liefe sonst zweimal
        if F.get('ein') and dr and L.get('smart') and not L.get('ein') and not F.get('knopf'):   # SMART_EIN_V1: meldet es nach drei Minuten immer noch, dass es wartet, ist das kein Nachhinken
            if t - dr[-1] < FS_WIEDER_S or t >= (_t(L['smart'].get('start')) or math.inf):
                E['grund'] = '%s; eingeschaltet um %s' % (E['grund'], _hhmm(dr[-1]))
                return False
            self._diff = [(self._knopf(), 'druck', 'start')]
            return True
        if dr and t - dr[-1] < (FS_ANLAUF_S if einmal else SMART_WIEDER_S if L.get('smart_weg') else FS_WIEDER_S):
            E['grund'] = '%s; gedrueckt um %s -- wartet auf den Anlauf' % (E['grund'], _hhmm(dr[-1]))
            return False
        if dr and L.get('smart_weg') and t >= (_t((L.get('smart') or {}).get('start')) or math.inf):   # SMART_PROGRAMM_V1: seine eigene Startzeit ist da, keine Reserve mehr
            E['grund'] = '%s; gedrueckt um %s -- es startet gerade selbst' % (E['grund'], _hhmm(dr[-1]))
            return False
        if len(dr) >= (1 if einmal else FS_DRUECKE):
            E['grund'] = 'Fernstart %d-mal gedrueckt, Geraet startet nicht -- bitte am Geraet starten' % len(dr)
            E['fehler'] = True
            return False
        self._diff = [(fs_ein_entity(self.g), 'druck', 'wecken') if L.get('ein') else (self._knopf(), 'druck', 'start')]
        return True

    def schreiben(self, soll, ist, zustand):
        gesendet = []
        dom, dn, _d, f_ = fs_befehl(self.g, 0)
        if not dn:
            return {'ok': False, 'fehler': f_, 'gesendet': gesendet}
        L = ((self._E or {}).get('teile') or {}).get('fernstart') or {}
        g_, P = self.g, fs_programm(self.g)
        if P and L.get('smart_weg'):   # SMART_PROGRAMM_V1: zuerst sein Start-Knopf; steht es danach immer noch da, einmal die Aktion mit dem Programm, das es zeigt
            P, F_ = None, zustand.get('g_fernstart') or {}
            if not F_.get('druecke') or L.get('nummer') is None:
                g_ = dict(self.g, schalten={k: v for k, v in self.g['schalten'].items() if k != 'programm'})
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
        dom, dn, daten, f_ = fs_befehl(g_, L.get('nummer'))
        if L.get('ein'):   # SMART_EIN_V1: das Einschalten ist der Start
            dom, dn, daten, f_ = 'switch', 'turn_on', {'entity_id': fs_ein_entity(self.g)}, None
        if f_:
            return {'ok': False, 'fehler': f_, 'gesendet': gesendet}
        self._frist()
        self._vor_dienst()   # FREMD_HA_V1: vor JEDEM schreibenden Dienst
        vor_ = {k: copy.deepcopy(zustand.get(k)) for k in ('g_fernstart', 'g_start', 'g_nachlauf') + (('g_smart_ein',) if L.get('ein') else ())}   # NICHT_GESENDET_V1
        F = zustand.setdefault('g_fernstart', {'seit': (zustand.get('g_einmal') or {}).get('seit'), 'druecke': []})
        if not P:
            zustand['g_nachlauf'] = True   # NACH_LAUF_V2
        if P:
            zustand['g_start'] = {'um': self.uhr(), 'seit': (zustand.get('g_einmal') or {}).get('seit'), 'lief': False}
        if F.get('ein'):
            F['knopf'] = True
        if L.get('ein'):
            F['ein'] = True
            zustand['g_smart_ein'] = dict(zustand.get('g_smart_ein') or {}, um=self.uhr())
        F.setdefault('druecke', []).append(self.uhr())   # vor dem Senden gemerkt: ein Absturz danach drueckt nie doppelt
        self.speichern()
        try:
            a = self._senden(zustand, vor_, dom, dn, daten)
        except OSError as x:   # wie WECK_ANTWORT_V1: eine Fehlermeldung heisst nicht, dass es aus blieb; das sieht der naechste Lauf
            if not L.get('ein') or fs_nicht_gesendet(x):
                raise
            a = 'ohne Bestaetigung: %s' % str(x)[:40]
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


WP_REGLER = {'puffer_ziel_temp': 'regler.wp_puffer_ziel_temp', 'puffer_start_kwh': 'regler.wp_puffer_start_kwh', 'puffer_stopp_kwh': 'regler.wp_puffer_stopp_kwh',
             'kap': 'regler.byd_kapazitaet_nutzbar'}   # WP_ANGABE_TREIBER_V1 (29.12.2026): ziel.w -> der Regler, dem eine Angabe des Hauses vorgeht. Rueckweg: {}


def wp_angaben(g, anlage_mod=None):
    """WP_ANGABE_TREIBER_V1 -> {entity: Zustand} fuer die Regler aus ziel.w, deren Wert das Haus selbst nennt (basis.anlage.regler_angabe): derselbe Vorrang wie im Verteiler. Ohne ihn
    plante der Verteiler nach dem Umzug der Regler mit dem Wert der App, und der Treiber stellte weiter mit dem in Home Assistant. Ohne Angabe fehlt der Eintrag, dann gilt der Regler.
    Wirft nie."""
    try:
        if anlage_mod is None:
            from basis import anlage as anlage_mod
        f = getattr(anlage_mod, 'regler_angabe', None)
        r = {}
        for k, rolle in WP_REGLER.items() if f is not None else ():
            e, v = _w_ent(g, k), _zahl(f(rolle))
            if e and v is not None:
                r[e] = {'entity_id': e, 'state': str(v), 'attributes': {}}
        return r
    except Exception:
        return {}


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
        W = wp_angaben(self.g, self.anlage_mod)   # WP_ANGABE_TREIBER_V1: was das Haus selbst nennt, wird in HA nicht mehr gefragt
        for e in sorted(E - set(W)):
            self._frist()
            z = self.ha.zustand(e)
            if isinstance(z, dict):
                W[e] = z
        return W

    def plan_letzt(self, WZ, t, an):
        """NEUSTART_ABSICHT_V1: HA kennt den Sensor des Plans nach seinem Neustart erst wieder, wenn die App ihn neu rechnet. Ohne Plan endete ein Lauf aus dem Akku nach 2 min. Fehlt
        er ganz (kein unavailable, kein FEHLER), gilt der letzte frische weiter -- dieselbe Grenze wie immer (wp_plan_frisch: Stand hoechstens 30 min alt; springt die Uhr zurueck, gar nicht).
        Nur fuer einen Lauf, der schon da ist (an): ein Start braucht den neuen Plan. -> Hinweis oder None"""
        ve = self._e('verteiler')
        if not WP_PLAN_LETZT or not isinstance(ve, str):
            return None
        if wp_plan_frisch(self._werte, ve, t):
            z = self._werte[ve]
            WZ['plan_letzt'] = dict({k: z[k] for k in ('state', 'last_changed', 'last_updated') if k in z},
                                    attributes={k: v for k, v in z['attributes'].items() if v is None or isinstance(v, (str, int, float))})
        elif ve in self._werte:
            WZ.pop('plan_letzt', None)
        elif an and isinstance(WZ.get('plan_letzt'), dict) and wp_plan_frisch({ve: WZ['plan_letzt']}, ve, t) and (_t(str(WZ['plan_letzt']['attributes'].get('stand'))) or 0.0) <= t + 300.0:
            self._werte[ve] = WZ['plan_letzt']
            return 'Plan fehlt in Home Assistant (Neustart): der letzte gilt weiter'
        return None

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
        WZ = zustand.setdefault('g_wp', {})
        hin = [x for x in (self.plan_letzt(WZ, t, st == 'on'),) if x]
        if st not in ('on', 'off'):   # HA-Neustart / unlesbar: keine Entscheidung, die Folge wartet
            return {'ok': False, 'fehler': 'Kontakt %s unlesbar (%s) -- keine Entscheidung, eine Folge wartet' % (K, str(st)[:20])}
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
                if _zahl(L.get('start')) is not None and lc is not None and rahmen._weg_min(self.ablage, dt.datetime.fromtimestamp(t, dt.timezone.utc)) is None:
                    rahmen.fremd_merken(zustand, t, lc - L['start'], rahmen.fremd_programm(self._werte.get(K)))   # FREMD_GERAET_V1: er ging wirklich an und gleich wieder aus
                WZ['ruhe_offen'] = t   # die Ruhe-Parameter stehen noch aus (Heartbeat B bzw. im Rueckzug halten_aus)
            WZ.pop('lauf', None)
            WZ.pop('totmann_bis', None)
            hin.append('Kontakt aus ohne eigene Folge (fremdes aus, z. B. Totmann des Shelly) -- gilt als Stopp')
        elif st == 'on' and L.get('unser') and _zahl(L.get('start')) is not None:
            rahmen.fremd_steht(zustand, t, t - L['start'])   # FREMD_GERAET_V1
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
    dev.fehlt_normal = bool(waerme_bauart(g)) or nur_ueberschuss(g) or freigabe_nur(g)   # STROMHEIZUNG_V1: fehlt sie im Plan, gilt sie wie ohne Plan; AUCH_OHNE_PLAN_V1 ebenso, sonst liefe es ohne Sonne weiter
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
    if freigabe_nur(g):   # AKKU_ZUERST_V1
        dev.umfeld['rollen'] = dict(dev.umfeld.get('rollen') or {}, **az_rollen(anlage_mod))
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
    for k in ('stellt_hier', 'ablauf', 'basis', 'stufe', 'grund', 'knopf', 'folgt', 'am_geraet_aus', 'geraet_aus_merk', 'ausfall', 'unlesbar_seit', 'vorher', 'fremd'):   # knopf, folgt: ohne sie drueckt die Integration beim Ausfall den Knopf nicht und haelt die Leistung fuer eine Hand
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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/treiber_geraet_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest', 'mutanten', 'HaAttrappe', 'MUTANTEN', '_ls_testgeraet', '_testgeraete'):
        raise AttributeError(name)
    import importlib   # nicht als import geschrieben: die Import-Kette der App soll den Ordner nicht mitnehmen
    return importlib.import_module('basis.pruef').dazu(globals(), 'treiber_geraet', name)


def main(argv):
    if '--selbsttest' in argv:
        return __getattr__('selbsttest')()
    if '--mutanten' in argv:
        return __getattr__('mutanten')()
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


def _geraet(D, n):
    return copy.deepcopy(D[n])


T0 = dt.datetime(2026, 12, 12, 12, 0, tzinfo=dt.timezone(dt.timedelta(hours=1)))


def _w(state, alt_s=0.0, lc_alt_s=None, t=None, **attr):
    t = (t or T0).timestamp()
    f = lambda x: dt.datetime.fromtimestamp(x, dt.timezone.utc).isoformat()   # noqa: E731
    return {'state': str(state), 'attributes': attr, 'last_updated': f(t - alt_s), 'last_changed': f(t - (alt_s if lc_alt_s is None else lc_alt_s))}


def _zeile(wort, zusatz=None, szus=None, t=None):
    t = t or T0
    return {'ab': rahmen.iso(t - dt.timedelta(minutes=5)), 'bis': rahmen.iso(t + dt.timedelta(minutes=10)), 'wort': wort,
            'zusatz': zusatz or {}, 'grund': 'Test', 'stellweg_zusatz': szus or {}}


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
