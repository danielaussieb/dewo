# -*- coding: ascii -*-
"""melder.py -- MELDER_V1 (19.12.2026, Integration, Paket P2 "Waechter und Meldung ohne Rechner"; Freigabe des Betreibers 19.12.: die
Integration darf melden -- Benachrichtigung in HA, Push an gewaehlte Handys -- nur an einem Standort ohne Rechner).

Was: der Systemcheck kommt aus dem Waechter der App (GET /api/v1/waechter des Motors, lesend, alle TAKT_S). Daraus
  * die Entities sensor.energiesteuerung_systemcheck und binary_sensor.energiesteuerung_systemcheck (sensor.py, binary_sensor.py: nur lesend) und
  * der Meldeweg MELDER_V1 -- dieselben Regeln wie systemcheck_melder.yaml V4 am Referenzstandort, als reine Funktion schritt() (pruefbar):
      - Meldung je neuem reifen Befund (befund_reif des Waechters: 15 min, Luecken bis 10 min halten, dort gerechnet); Hinweise nie;
      - im Anlauf (ANLAUF_S nach dem Start von HA bzw. der App) wird nichts neu gemeldet -- was danach noch reif ist, kommt dann;
      - "Systemcheck: wieder OK" nur nach einer Meldung und ENTWARNUNG_S ohne Befund;
      - "Steuerung meldet sich nicht", wenn der Stand des Waechters TOT_NACH_S laenger als STAND_MAX_S alt ist (bzw. seit dem Start keiner kam) --
        dieser Fehlerkanal haengt NICHT am Motor: die Integration rechnet ihn mit eigener Uhr; "meldet sich wieder", sobald ein frischer Stand kommt;
      - Ziel: immer eine Benachrichtigung in HA (persistent_notification, feste IDs NOTIZ_BEFUND / NOTIZ_TOT); dazu Push an die Handys aus der Option
        melder_ziele des Eintrags (Namen der Dienste notify.mobile_app_*; ohne Auswahl nur die Benachrichtigung in HA);
      - die Merker (gemeldet, Entwarnung, tot) stehen im HA-Speicher (.storage/energiesteuerung.melder) und ueberleben einen Neustart.
  * Nie zwei Melder: gemeldet wird nur, wenn der Waechter selbst sagt, dass die Integration meldet (Feld melder.wer = integration, WAECHTER_V13 --
    die App setzt es ohne Rechner); mit Rechner meldet der Rechner (systemcheck_melder.yaml), unbekannt meldet niemand von hier. Der Stand
    "wer meldet" steht in der Diagnose, am Sensor und im Protokoll der Integration.
Dienste, die nur dieser Teil ruft: persistent_notification.create / .dismiss und notify.<melder_ziele>. Sonst nichts; kein Schreiben an den Motor.
Schalter MELDER unten (Rueckweg: False -> die Entities bleiben, es wird nie gemeldet)."""
from __future__ import annotations

import datetime as dt
import re
import time
from typing import Any

MELDER_VERSION = 'MELDER_V1'
MELDER = True   # Rueckweg: sed -i 's/^MELDER = True/MELDER = False/' melder.py (Integration neu laden): die Entities bleiben, es meldet nie
PFAD_WAECHTER = '/api/v1/waechter'
TAKT_S = 60
ANLAUF_S = 1800        # 30 min nach dem Start von HA bzw. der App reift nichts Neues zur Meldung
VORLAUF_S = 600        # NEUSTART_STILL_V1: so lange vor dem Start entstandene Befunde kommen vom Herunterfahren
STILL_MAX_S = 7200     # NEUSTART_STILL_V1: startet immer wieder etwas neu (jeweils bevor der Anlauf um ist), gilt die Ruhe insgesamt hoechstens so lange
NEU_FRIST_S = 300      # NEUSTART_STILL_V1: so lange darf der erste Stand nach dem Start fehlen, ohne dass die Seite etwas sagt
ENTWARNUNG_S = 300     # 5 min ohne Befund nach einer Meldung -> wieder OK
STAND_MAX_S = 900      # Stand des Waechters aelter als 15 min (3 Takte) = er steht
TOT_NACH_S = 600       # ... und das 10 min lang -> "Steuerung meldet sich nicht"
STORE_KEY = 'energiesteuerung.melder'
WIEDER_S = 600   # ZWEITPRUEFUNG 1: eine gescheiterte Meldung kommt nach 10 min noch einmal
STORE_FASSUNG = 1
NOTIZ_BEFUND = 'energiesteuerung_systemcheck'
NOTIZ_HANDY = 'energiesteuerung_handy_fehlt'   # HANDY_FEHLT_V1
HANDY_TITEL = 'Handy f\u00fcr Meldungen fehlt'
HANDY_TEXT = ('Ein Handy, das Meldungen der App bekommen soll, gibt es in Home Assistant nicht mehr, zum Beispiel nach einem Handywechsel. W\u00e4hle es neu: '
              'Einrichtung, \u201eMeldungen und Zug\u00e4nge\u201c, \u201eWer bekommt Meldungen?\u201c.\n\nDie Meldung war: ')
NOTIZ_TOT = 'energiesteuerung_systemcheck_tot'
OPTION_ZIELE = 'melder_ziele'   # Option des Eintrags: Liste von Dienst-Namen der Domaene notify (mobile_app_*); der Dialog legt sie an
ZIEL_FORM = 'mobile_app_'
WER = ('rechner', 'integration', 'unbekannt')
WER_TEXT = {'rechner': 'der Rechner meldet (nicht die Integration)', 'integration': 'die Integration meldet',
            'unbekannt': 'unbekannt -- es meldet niemand von hier (App zu alt oder sagt nicht, ob ein Rechner da ist)', None: 'noch kein Stand des W\u00e4chters'}
TEXT_MAX = 1000
_DATA = 'energiesteuerung_melder'


# MELDUNG_KLAR_V1 (25.12.2026, Nutzer: "unvollstaendig und mir voellig unklar was zu tun ist"): zu jedem Satz des Waechters, was los ist, ob etwas zu tun ist und welcher
# Knopf dorthin fuehrt ('neustart' = App neu starten, 'geraete' = Einrichtung, Geraete, None). Der rohe Satz bleibt unter "Fuer Fachleute".
BEOBACHTET = 'Wird beobachtet: '
NICHTS = 'Du musst nichts tun.'
WARTEN = 'Warte kurz, oft geht es von selbst weiter. Steht das nach 30 Minuten noch hier, starte die App neu.'
KLAR = (
    (r'^(.+) stellt weiter nach Plan, obwohl .*$', '{0} wird noch geschaltet, obwohl die Automatik aus ist.', 'Starte die App neu, dann h\u00f6rt es auf.', 'neustart'),
    (r'^(.+): ob die Vorgabe aus dem Plan befolgt wird, ist unklar: letzte Meldung vor (\d+ min).*$', '{0}: Die App hat seit {1} nichts mehr geschaltet oder gepr\u00fcft.', WARTEN, 'neustart'),
    (r'^(.+): ob die Vorgabe aus dem Plan befolgt wird, ist unklar: in der App eingerichtet, stellt aber nicht -- (.+)$', '{0} wird gerade nicht geschaltet: {1}',
     'Sieh unter Ger\u00e4te nach, ob die Automatik an ist.', 'geraete'),
    # ZEUGE_APP_V1 (Paket 57): was die App an sich selbst und am Haus prueft (motor/waechter.py)
    (r'^(.+): ob die Vorgabe aus dem Plan befolgt wird, ist unklar: eingeschaltet, stellt aber nicht\..*\((.+)\)$', '{0}: Die Automatik ist eingeschaltet, reagiert aber nicht.', 'Starte die App neu. Hilft das nicht, speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll.', 'neustart'),
    (r'^(.+?): Der Schalter geht nicht mehr von selbst aus \(bisher nach (.+?)\).*$', '{0}: Der Schalter geht nicht mehr von selbst aus, bisher tat er das nach {1}. F\u00e4llt Home Assistant aus, bleibt er an.',
     'Trag in der Shelly-App unter Timer wieder {1} ein. War es Absicht, tu nichts: Die Meldung endet nach 7 Tagen.', None),
    (r'^(.+?): Der Schalter geht jetzt nach (.+?) von selbst aus \(bisher nach (.+?)\).*$', '{0}: Der Schalter geht jetzt nach {1} von selbst aus, bisher nach {2}.',
     'Trag in der Shelly-App unter Timer wieder {2} ein. War es Absicht, tu nichts: Die Meldung endet nach 7 Tagen.', None),
    (r'^(.+?): Ob der Schalter noch von selbst ausgeht, wenn Home Assistant ausf(?:\u00e4|ae)llt, ist seit (?:\u00fc|ue)ber einem Tag nicht pr(?:\u00fc|ue)fbar \((.+)\)$',
     '{0}: Die App kann seit \u00fcber einem Tag nicht pr\u00fcfen, ob der Schalter bei einem Ausfall von selbst ausgeht ({1}).', 'Sieh nach, ob der Schalter im WLAN erreichbar ist.', None),
    (r'^Auf dem Ger(?:\u00e4|ae)t mit Home Assistant (?:ist|sind) nur noch (.+?) GB frei.*$', 'Auf dem Ger\u00e4t mit Home Assistant sind nur noch {0} GB frei. Bald gehen keine Updates und Sicherungen mehr.', 'L\u00f6sche alte Sicherungen in Home Assistant.', None),
    (r'^Die Steuerung ist seit (.+?) ausgeschaltet \(mehr als .+$', 'Die Steuerung ist seit {0} ausgeschaltet, die Ger\u00e4te folgen dem Plan nicht.', 'Soll sie wieder laufen, schalte sie auf der Seite Strom + W\u00e4rme unter Steuerung wieder ein.', None),
    (r'^Ob die Ger(?:\u00e4|ae)te der Vorgabe aus dem Plan folgen, ist nicht pr(?:\u00fc|ue)fbar: .*$', 'Die App kann gerade nicht pr\u00fcfen, ob die Ger\u00e4te dem Plan folgen.', WARTEN, 'neustart'),
    (r'^(.+): ob die Vorgabe aus dem Plan befolgt wird, ist unklar: .*ihr Manager stellt aber weiter nach Plan.*$', '{0} wird noch geschaltet, obwohl die Automatik aus ist.', 'Starte die App neu, dann h\u00f6rt es auf.', 'neustart'),
    (r'^(.+): ob die Vorgabe aus dem Plan befolgt wird, ist unklar: die Meldung sagt (.+)$', '{0}: Das Schalten klappt gerade nicht ({1}).', 'Sieh nach, ob das Ger\u00e4t in Home Assistant erreichbar ist.', None),
    (r'^(.+): ob die Vorgabe aus dem Plan befolgt wird, ist unklar: .*$', '{0}: Die App kann gerade nicht pr\u00fcfen, ob das Ger\u00e4t dem Plan folgt.', WARTEN, 'neustart'),
    (r'^(.+?) stellt nach Sicherheitsregeln: die Rechnung hatte kein Ziel.*$', '{0} l\u00e4uft im Grundzustand, weil der Plan gerade nichts vorgibt.', NICHTS + ' Mit dem n\u00e4chsten Plan geht es von selbst weiter.', None),
    (r'^(.+?) stellt nach Sicherheitsregeln: (.+?)(?: -- die Vorgabe aus dem Plan gilt dort gerade nicht)?$', '{0} l\u00e4uft im Grundzustand statt nach Plan ({1}).', 'Sieh nach, ob das Ger\u00e4t in Home Assistant erreichbar ist.', None),
    (r'^(.+?) folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben.*$', '{0} macht gerade nicht, was die App vorgibt.', 'Sieh am Ger\u00e4t und in Home Assistant nach, ob es erreichbar ist oder ob es jemand von Hand verstellt hat.', None),
    (r'^Temperatur fehlt: (.+) \(.+?\) seit \d+ min.* immer denselben Wert.*$', '{0}: Der Temperaturf\u00fchler zeigt seit Stunden denselben Wert. So lange bleibt diese Heizung aus.', 'Sieh nach dem Temperaturf\u00fchler: Batterie pr\u00fcfen, sonst seine Integration in Home Assistant neu laden.', None),
    (r'^Temperatur fehlt: (.+) \(.+?\) seit (\d+) min.*$', '{0}: Seit {1} Minuten kommt keine Temperatur an. So lange bleibt diese Heizung aus.', 'Sieh nach dem Temperaturf\u00fchler, oft ist die Batterie leer.', None),
    (r'^Niemand stellt \S+ \((.+?)\): .*$', '{0} wird gerade von niemandem geschaltet.', 'Schalte die Automatik unter Einrichtung ein.', 'geraete'),
    (r'^Die App ist mehrmals abgest(?:\u00fc|ue)rzt und stellt vorsichtshalber nicht mehr nach Plan: (.+) -- .+$', 'Die App ist mehrmals abgest\u00fcrzt und schaltet deshalb nicht mehr: {0}.', 'Schalte die Automatik wieder ein, unter Einrichtung oder mit \u201eAb jetzt stellen\u201c.', 'geraete'),
    (r'^(.+?) nach einem Update im Grundzustand: .*$', '{0}: Nach dem Update muss die App erst wieder testen, ob das Schalten klappt. Bis dahin l\u00e4uft es im Grundzustand.', 'Starte unter Einrichtung bei diesem Ger\u00e4t den Schalt-Test.', 'geraete'),
    (r'^(?:Motor|Die App) antwortet nicht seit (\d\d:\d\d|\?).*$', 'Die App antwortet seit {0} nicht. Solange schaltet sie nichts.', WARTEN, 'neustart'),
    (r'^Netzz(?:\u00e4|ae)hler eingefroren: seit (\d+) min .*$', 'Der Stromz\u00e4hler am Hausanschluss liefert seit {0} Minuten keinen neuen Wert. Die App sieht nicht, ob Strom aus dem Netz kommt.',
     'Sieh nach, ob der Z\u00e4hler und seine Anbindung in Home Assistant laufen.', None),
    (r'^W(?:\u00e4|ae)rmepumpe angehalten, aber die Sperre ist unlesbar.*$', 'Die W\u00e4rmepumpe ist ausgeschaltet und bleibt aus.', 'Schalte sie auf der Seite Strom + W\u00e4rme wieder ein.', None),
    (r'^Nach einem Update kennt die Steuerung .+ am (.+?) nicht -- .*$', '{0}: Nach dem Update muss die App erst wieder testen, ob das Schalten klappt. Bis dahin l\u00e4uft das Ger\u00e4t im Grundzustand.',
     'Starte unter Einrichtung bei diesem Ger\u00e4t den Schalt-Test.', 'geraete'),
    (r'^Nach einem Absturz des Motors stellt (.+?) nicht mehr nach Plan.*$', '{0}: Nach einem Absturz der App ist die Automatik ausgeschaltet.', 'Schalte sie unter Einrichtung wieder ein.', 'geraete'),
    (r'^Kein Plan: .*sie sind wieder da.*$', 'Die fehlenden Messwerte sind wieder da, der neue Plan kommt gleich.', NICHTS, None),
    (r'^Kein Plan: es fehlen Werte, bis dahin gelten die Sicherheitsregeln -- (.+)$', 'Gerade gibt es keinen Plan, weil Messwerte fehlen: {0}. Bis dahin laufen die Ger\u00e4te im Grundzustand.',
     'Sieh nach, ob diese Ger\u00e4te in Home Assistant Werte liefern.', None),
    (r'^Noch kein Plan: (.+)$', 'Noch gibt es keinen Plan: {0}', 'Die App ist gerade erst gestartet. ' + NICHTS, None),
    (r'^Der Plan erreicht die Ger(?:\u00e4|ae)te nicht: .*$', 'Der Plan kommt nicht bei den Ger\u00e4ten an. Sie laufen im Grundzustand.', WARTEN, 'neustart'),
    (r'^Der Plan rechnet seit (.+?) ohne (.+?) -- in diesem Teil.*$', 'Der Plan rechnet seit {0} ohne {1}. Der Rest l\u00e4uft normal weiter.',
     'Das ist ein Fehler im Programm. Speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll und schick es dem, der dir die App eingerichtet hat.', None),
    (r'^Wetterdienst seit (.+?) nicht erreichbar -- .*$', 'Der Wetterdienst antwortet seit {0} nicht. Der Plan nimmt so lange die letzte Vorhersage.', NICHTS, None),
    (r'^Wetter-Vorrat reicht nur noch bis (.+?) -- .*$', 'Der Wetterdienst antwortet nicht. Die gespeicherte Vorhersage reicht noch bis {0}.', 'Sieh nach, ob Home Assistant ins Internet kommt.', None),
    (r'^Der gemeinsame Plan f(?:\u00fc|ue)r die Akkus wird seit .*$', 'Die App braucht zum Rechnen zu lange. Der Plan gilt trotzdem.', NICHTS + ' Der Akku schaltet nur \u00f6fter als n\u00f6tig.', None),
    (r'^Der gemeinsame Plan f(?:\u00fc|ue)r (.+?) kommt seit (.+?) nicht zustande .*$', '{0}: Die App plant seit {1} nach einfacheren Regeln, weil die genaue Rechnung nicht fertig wird.', NICHTS, None),
    (r'^(Der|Ein) Hausakku meldet keinen Ladestand seit (.+?) -- .*$', '{0} Hausakku meldet seit {1} keinen Ladestand. Er regelt sich so lange selbst.', 'Sieh nach, ob der Akku in Home Assistant Werte liefert.', None),
    (r'^Die Heizung fehlt im Plan seit ([^(]+?) \((.+?)\) -- .*$', 'Seit {0} fehlen Messwerte der Heizung ({1}). Der Plan rechnet so lange ohne sie, das \u00fcbrige Haus l\u00e4uft normal weiter.',
     'Sieh nach, ob die Heizung in Home Assistant Werte liefert.', None),
    (r'^Die Heizung fehlt im Plan seit ([^(]+?) -- .*$', 'Seit {0} fehlen Messwerte der Heizung. Der Plan rechnet so lange ohne sie, das \u00fcbrige Haus l\u00e4uft normal weiter.',
     'Sieh nach, ob die Heizung in Home Assistant Werte liefert.', None),
    (r'^Keine Werte seit (.+?): (.+?) -- (.+)$', 'Seit {0} fehlen Messwerte: {1}. Folge: {2}.', 'Sieh nach, ob diese Ger\u00e4te in Home Assistant Werte liefern.', None),
    (r'^Hauptschleife steht .*$|^l(?:\u00e4|ae)uft noch beim \d+\. Start in Folge .*$', 'Die App h\u00e4ngt.', 'Starte sie neu.', 'neustart'),
    (r'^Ger(?:\u00e4|ae)tekanal .+? (?:fehlt|alt: .+?) \((.+)\) -- der Treiber.*$', '{0}: Die App hat sich zu diesem Ger\u00e4t l\u00e4nger nicht gemeldet.', WARTEN, 'neustart'),
    (r'^Ger(?:\u00e4|ae)tekanal .+? meldet FEHLER \((.+?)\): der Plan wird abgelehnt, (.+)$', '{0}: Die App kann den Plan f\u00fcr dieses Ger\u00e4t nicht umsetzen ({1}).', 'Pr\u00fcfe unter Einrichtung die Angaben zu diesem Ger\u00e4t.', 'geraete'),
    (r'^Ger(?:\u00e4|ae)tekanal .+? meldet FEHLER \((.+?)\): (.+)$', '{0}: Das Schalten klappt gerade nicht ({1}).', 'Sieh nach, ob das Ger\u00e4t in Home Assistant erreichbar ist.', None),
    (r'^Immer wieder verstellt: \S+ \((.+)\) seit (.+?) -- .*$', '{0}: Etwas anderes stellt dieses Ger\u00e4t seit {1} immer wieder um. So kann die App es nicht nach Plan schalten.',
     'Sieh nach, ob daf\u00fcr noch eine Automation oder ein anderes Programm l\u00e4uft, und schalte es dort aus. Oder schalte unter Einrichtung die Automatik der App f\u00fcr dieses Ger\u00e4t aus.', 'geraete'),
    (r'^Heizstab vor dem Akku: \S+ \((.+)\) an (\d+) Tagen -- .*$', '{0}: Der Heizstab hat an {1} der letzten Tage Strom genommen, den der Hausakku gebraucht h\u00e4tte.',
     'Sieh im Wechselrichter oder am Regler des Heizstabs nach, ob der Akku vor dem Heizstab an der Reihe ist.', None),
    (r'^W(?:\u00e4|ae)rmepumpe: Ihre Verbindung zu Home Assistant (.+)$', 'Die Verbindung der W\u00e4rmepumpe zu Home Assistant {0}.', 'Sieh in Home Assistant unter Einstellungen, Ger\u00e4te und Dienste nach der Integration der W\u00e4rmepumpe.', None),
    (r'^nach einer Unterbrechung um (.+?) Uhr neu gestartet$', 'Die App hat um {0} Uhr neu gestartet und l\u00e4uft wieder.', NICHTS, None),
    (r'^.+ -- (.+?) im Normalzustand, bis ein Admin sie wieder nach Plan schaltet$', 'Die App ist abgest\u00fcrzt und l\u00e4uft wieder. Sicherheitshalber ausgeschaltet: {0}.', 'Schalte sie unter Einrichtung wieder ein.', 'geraete'),
    (r'^heute (\d+) Starts gescheitert.*$', 'Die App konnte heute {0}-mal etwas nicht ausf\u00fchren.', 'Starte sie neu. Kommt es wieder, speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll.', 'neustart'),
    (r'^heute \d+ (?:Starts zu|fehlt).*$', 'Die App ist heute einzelne Male ins Stocken gekommen.', NICHTS, None),
    (r'^Die Vorgabe aus dem Plan kommt nicht an.*$', 'Der Plan kommt gerade nicht bei den Ger\u00e4ten an.', WARTEN, 'neustart'),
    #ab Paket 56: die seltenen Saetze (Vorrat: jeder Satz aus dem Selbsttest des Waechters findet hier eine Zeile, test_meldung_klar.py); die [t] und [r] halten nur zustand_worte.py ruhig, es sind Suchmuster, keine Texte
    (r'^Der erste Plan wird gerade gerechnet.*$', 'Der erste Plan wird gerade gerechnet, meist dauert das wenige Minuten.', NICHTS, None),
    (r'^Kein Plan: (Die App kann gerade nicht planen.*?)\.? Starte die App in Home Assistant neu\..*$', '{0}.', 'Starte die App neu.', 'neustart'),
    (r'^Kein Plan: (?!FEHLER|None|es liegt|der letzte|der Verteiler|der W(?:\u00e4|ae)rmeplan)(.+?)(?: Meldung des Planers: .*| -- .*)?$', 'Gerade gibt es keinen Plan. {0}', '', None),   # die App nennt die Ursache und den Weg selbst (start.py plan_lage_satz)
    (r'^Kein Plan: .*$', 'Gerade gibt es keinen g\u00fcltigen Plan. Bis dahin laufen die Ger\u00e4te im Grundzustand.', WARTEN, 'neustart'),
    (r'^Ohne g(?:\u00fc|ue)ltigen Auftrag aus dem Plan seit (.+?): (.+?) -- .*$', 'Seit {0} kommt hier kein g\u00fcltiger Auftrag aus dem Plan an: {1}.', WARTEN, 'neustart'),
    (r'^Der Plan ist zu gro(?:\u00df|ss), einige Ger(?:\u00e4|ae)te stehen ohne Auftrag: (.+?) -- .*$', 'Der Plan ist zu gro\u00df geworden. Ohne Auftrag sind deshalb: {0}.', 'Entferne unter Einrichtung Ger\u00e4te, die du nicht mehr brauchst.', 'geraete'),
    (r'^Der Plan wird bald zu gro(?:\u00df|ss).*$', 'Du hast sehr viele Ger\u00e4te angelegt. Noch bekommt jedes seinen Auftrag.', 'Bevor du weitere anlegst, entferne unter Einrichtung die, die du nicht mehr brauchst.', 'geraete'),
    (r'^Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es wollte \(ab (.+?)\)\. Der Auftrag der App steht.*$', 'Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es ab {0} wollte. Er folgt dem Auftrag der App nicht.', 'Starte unter Einrichtung beim Hausakku den Schalt-Test.', 'geraete'),
    (r'^Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es wollte \(ab (.+?)\)\. (?:Etwas anderes|Eine Regel in Home Assistant) .*$', 'Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es ab {0} wollte. Etwas anderes in Home Assistant stellt ihn auch.', 'Sieh nach, welche andere Automatik an ihm arbeitet, und schalte sie aus.', None),
    (r'^Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es wollte \(ab (.+?)\)\. Der App fehlt ein Messwert.*$', 'Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es ab {0} wollte. Der App fehlt ein Messwert, darum wartet sie.', 'Sieh nach, ob Auto, W\u00e4rmepumpe, Stromz\u00e4hler und Akku in Home Assistant Werte liefern.', None),
    (r'^Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es wollte \(ab (.+?)\)\. (?:Dazu muss die Integration|Der Teil der App).*$', 'Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es ab {0} wollte. Der Teil der App, der ihn schaltet, arbeitet nicht.', 'Starte die App neu. Hilft das nicht, starte Home Assistant neu.', 'neustart'),
    (r'^Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es wollte \(ab (.+?)\)\. Der Auftrag passt nicht.*$', 'Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es ab {0} wollte. Der Auftrag passt nicht zu seinen Einstellungen.', 'Pr\u00fcfe unter Einrichtung die Angaben zum Hausakku.', 'geraete'),
    (r'^Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es wollte \(ab (.+?)\)\. Laden aus dem Netz ist am Rechner.*$', 'Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es ab {0} wollte. Der Rechner neben Home Assistant gibt das Laden nicht frei.', 'Speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll und schick es dem, der dir die App eingerichtet hat.', None),
    (r'^Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es wollte \(ab (.+?)\)\. Der Rechner.*$', 'Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es ab {0} wollte. Der Rechner, der ihn schaltet, arbeitet gerade ohne den Plan.', 'Speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll und schick es dem, der dir die App eingerichtet hat.', None),
    (r'^Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es wollte \(ab (.+?)\)\. .*$', 'Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es ab {0} wollte. Die App konnte ihn nicht schalten.', 'Sieh nach, ob er in Home Assistant und in evcc erreichbar ist.', None),
    (r'^Das Haus kann kalt werden: .*ohne dass die App sie anh(?:\u00e4|ae)lt.*$', 'Das Haus kann kalt werden: Es ist k\u00fchler als sonst, und die W\u00e4rmepumpe steht seit Stunden. Die App hat sie nicht ausgeschaltet.', 'Hast du die Heizung selbst heruntergedreht, ist alles gut. Sonst sieh an der W\u00e4rmepumpe nach einer St\u00f6rung.', None),
    (r'^Das Haus kann kalt werden: Es ist k(?:\u00fc|ue)hler als sonst.*$', 'Das Haus kann kalt werden: Es ist k\u00fchler als sonst, und die App hat die W\u00e4rmepumpe ausgeschaltet.', 'Hast du die Heizung selbst heruntergedreht, ist alles gut. Sonst schalte unter Einrichtung die Automatik der W\u00e4rmepumpe aus, dann heizt sie selbst.', 'geraete'),
    (r'^Das Haus kann kalt werden: .*$', 'Das Haus kann kalt werden: Die App hat die W\u00e4rmepumpe zuletzt lange ausgeschaltet, obwohl der Puffer zu kalt war.', 'Ist es im Haus zu kalt, schalte unter Einrichtung die Automatik der W\u00e4rmepumpe aus, dann heizt sie selbst.', 'geraete'),
    (r'^Die App schaltet seit (.+?) nichts, sie zeigt nur an.*$', 'Die App schaltet seit {0} nichts, sie zeigt nur an.', 'Soll sie wieder arbeiten, tippe auf der Seite Strom + W\u00e4rme auf \u201eAb jetzt stellen\u201c.', None),
    (r'^Akku-Steuerung seit (.+?) angehal[t]en.*$', 'Die Akkus schaltet die App seit {0} nicht, sie laufen im Grundzustand.', 'Soll sie wieder arbeiten, tippe auf der Seite Strom + W\u00e4rme auf \u201eAkku-Steuerung wieder an\u201c.', None),
    (r'^Die App stellt nichts mehr: .*$', 'Die App schaltet nichts mehr, weil nicht mehr lesbar ist, welche Automatiken an sind.', 'Schalte die Automatiken unter Einrichtung wieder ein.', 'geraete'),
    (r'^Die Steuerung ist angehal[t]en: ob jemand .*$', 'Die App schaltet gerade nichts. Ob das jemand so wollte, ist nicht mehr lesbar.', 'Soll sie wieder arbeiten, tippe auf der Seite Strom + W\u00e4rme auf \u201eAb jetzt stellen\u201c.', None),
    (r'^Die W(?:\u00e4|ae)rmepumpe ist angehal[t]en: ob jemand .*$', 'Die W\u00e4rmepumpe ist ausgeschaltet. Ob das jemand so wollte, ist nicht mehr lesbar.', 'Schalte sie auf der Seite Strom + W\u00e4rme wieder ein.', None),
    (r'^Kein Platz am Hausanschluss seit (.+?): (.+?) brauch(?:t|en) etwa (.+?), erlaubt sind (.+?) f.*$', '{1}: Der Start wartet seit {0}. N\u00f6tig sind etwa {2}, am Hausanschluss erlaubt sind {3} f\u00fcr das ganze Haus.', 'Schalte starke Ger\u00e4te aus, oder pr\u00fcfe unter Einrichtung die Grenze am Hausanschluss.', 'geraete'),
    (r'^Sp(?:\u00e4|ae)tere (?:\u00c4|Ae)nderungen an der Einrichtung gelten nicht.* -- die Datei ist besch.*$', 'Deine \u00c4nderungen an der Einrichtung gelten nicht mehr, weil die Datei dazu besch\u00e4digt ist. Ger\u00e4te, die du dort hinzugef\u00fcgt hast, schaltet gerade niemand.', 'Stelle die App aus einer Sicherung von Home Assistant wieder her.', None),
    (r'^Sp(?:\u00e4|ae)tere (?:\u00c4|Ae)nderungen an der Einrichtung gelten nicht.* -- es passt nicht: (.+?)\. Bitte.*$', 'Deine letzten \u00c4nderungen an der Einrichtung gelten nicht. Es passt nicht: {0}. Ger\u00e4te, die du dort hinzugef\u00fcgt hast, schaltet gerade niemand.', 'Entferne das Ger\u00e4t unter Einrichtung und f\u00fcge es neu hinzu.', 'geraete'),
    (r'^Sp(?:\u00e4|ae)tere (?:\u00c4|Ae)nderungen an der Einrichtung gelten nicht.*$', 'Deine letzten \u00c4nderungen an der Einrichtung gelten nicht. Ger\u00e4te, die du dort hinzugef\u00fcgt hast, schaltet gerade niemand.', 'Starte die App neu.', 'neustart'),
    (r'^evcc antwortet nicht seit (.+?) -- .*$', 'evcc antwortet seit {0} nicht. Was \u00fcber evcc l\u00e4uft, folgt so lange nicht dem Plan.', 'Sieh nach, ob evcc l\u00e4uft.', None),
    (r'^evcc kann den Hausakku mitsteuern.*? -- (.+) -- .*$', 'evcc steuert den Hausakku mit, dann schalten zwei am selben Akku: {0}.', 'Schalte das in evcc ab, oder lass es bewusst so.', None),
    (r'^evcc nennt seine Solarprognose in einer Form.*$', 'evcc liefert die Solar-Prognose in einer Form, die die App nicht ganz lesen kann. Wahrscheinlich ist evcc neuer als die App.', 'Aktualisiere die App. Gibt es kein Update, w\u00e4hle unter Einrichtung eine andere Solar-Prognose.', None),
    (r'^evcc rechnet mit einem anderen Strompreis als die App, im Mittel (.+?) -- .*$', 'evcc rechnet mit einem anderen Strompreis als die App, im Mittel {0}. Deine Preisgrenze in evcc greift dann anders als im Plan.', 'Pr\u00fcfe in evcc den Stromtarif.', None),
    (r'^Noch nicht zur(?:\u00fc|ue)ckgenommen: (.+?) seit (.+?) -- evcc antwortet nicht.*$', '{0}: Die App steuert hier gerade nicht. Was sie vorher in evcc eingestellt hat, kann sie seit {1} nicht zur\u00fccknehmen, weil evcc nicht antwortet.',
     'Sieh nach, ob evcc l\u00e4uft. Sobald es antwortet, stellt die App alles von selbst zur\u00fcck. Nutzt du evcc nicht mehr, entferne die Adresse unter \u201eZug\u00e4nge der App\u201c.', None),   # EVCC_ZURUECK_V1
    (r'^Noch nicht zur(?:\u00fc|ue)ckgenommen: (.+?) seit (.+?) -- die Adresse von evcc fehlt.*$', '{0}: Die App steuert hier gerade nicht. Was sie vorher in evcc eingestellt hat, kann sie seit {1} nicht zur\u00fccknehmen, weil die Adresse von evcc fehlt.',
     'Trage sie unter \u201eZug\u00e4nge der App\u201c wieder ein, oder stelle es in evcc selbst zur\u00fcck.', None),
    (r'^Noch nicht zur(?:\u00fc|ue)ckgenommen: (.+?) seit (.+?) -- die App erreicht.*$', '{0}: Die App steuert hier gerade nicht. Was sie vorher in evcc eingestellt hat, hat sie seit {1} noch nicht zur\u00fcckgenommen.', WARTEN, 'neustart'),
    (r'^Noch nicht zur(?:\u00fc|ue)ckgenommen: (.+?) seit (.+?) -- (.+)$', '{0}: Die App steuert hier gerade nicht. Was sie vorher in evcc eingestellt hat, kann sie seit {1} nicht zur\u00fccknehmen: {2}.', 'Sieh in evcc nach diesem Ger\u00e4t.', None),
    (r'^(.+?) folgt dem Plan nicht seit (.+?) -- .*?evcc: ein zweites Programm steuert ihn auch.*$', 'Zwei Programme steuern den {0}: diese App und noch eines, zum Beispiel EOS oder eine Automation. Damit sie nicht gegeneinander schalten, steuert die App ihn seit {1} nicht mehr. Er folgt jetzt nur dem anderen.', 'Lass nur eines steuern. Schaltest du den Akku im anderen Programm nicht mehr, \u00fcbernimmt die App meist nach einer Stunde. Soll das andere bleiben, schalte unter Einrichtung die Automatik des Hausakkus aus.', 'geraete'),   # ZWEI_KLAR_V1
    (r'^(.+?) folgt dem Plan nicht seit (.+?) -- .*?evcc: etwas anderes verstellt dieselben Werte.*$', '{0} folgt seit {1} nicht dem Plan: Eine Automation, ein anderes Programm oder jemand von Hand verstellt dieselben Werte in evcc.', 'Schalte die Automation oder das andere Programm aus. Danach kann es bis zu sechs Stunden dauern, bis die App wieder \u00fcbernimmt. Warst du es selbst, musst du nichts tun.', None),   # ZWEI_KLAR_V1
    (r'^(.+?) folgt dem Plan nicht seit (.+?) -- .*?evcc: (.+)$', '{0} folgt seit {1} nicht dem Plan. evcc meldet: {2}.', 'Sieh in evcc nach diesem Ger\u00e4t.', None),
    (r'^Keine Strompreise seit (.+?) -- .*$', 'Seit {0} kommen keine neuen Strompreise. Der Plan rechnet mit einem festen Ersatzpreis.', 'Sieh nach, ob ihre Quelle in Home Assistant Werte liefert.', None),
    (r'^Keine PV-Prognose seit (.+?) -- der Plan (.+?), bitte.*$', 'Seit {0} kommt keine Solar-Prognose. Der Plan {1}.', 'Sieh nach, ob ihre Quelle in Home Assistant Werte liefert.', None),
    (r'^Open-Meteo-Prognose .*$', 'Die Solar-Prognose f\u00fcr morgen fehlt oder ist alt.', 'Sieh nach, ob Home Assistant ins Internet kommt.', None),
    (r'^Unver(?:\u00e4|ae)ndert seit (.+?): (.+?) -- .*$', 'Seit {0} hat sich nicht ge\u00e4ndert: {1}. Der Plan rechnet wohl mit einem alten Wert.', 'Sieh nach dem Ger\u00e4t und seiner Batterie.', None),
    (r'^Schalt-Test von (.+?) abgelaufen .*$', '{0}: Der Schalt-Test ist abgelaufen, die App schaltet hier nicht mehr.', 'Starte ihn unter Einrichtung neu.', 'geraete'),
    (r'^Schalt-Test von (.+?) endet am (.+?) -- .*$', '{0}: Der Schalt-Test gilt nur noch bis {1}, die App konnte ihn nicht selbst erneuern.', 'Starte ihn unter Einrichtung neu.', 'geraete'),
    (r'^Speicher-Nachladen geplant, Ladeschalter bleibt aus seit (\d+ min) \((.+?), .*$', '{1} soll nachladen, der Ladeschalter bleibt aber seit {0} aus. Der Speicher wird dadurch zu leer.', 'Sieh nach, ob die Steckdose Strom hat und in Home Assistant erreichbar ist.', None),
    (r'^Speicher-Nachladen wirkt nicht \((.+?)\).*$', '{0}: Das Nachladen wirkt nicht. Der Schalter ist an, es kommt aber kein Strom an.', 'Pr\u00fcfe Kabel und Stecker.', None),
    (r'^Speicher-Ladeschalter an ohne Plan seit (.+?) \((.+?)(?:, .*)?\).*$', '{1} l\u00e4dt seit {0} aus dem Netz, obwohl der Plan das nicht vorsieht.', 'Hast du den Schalter selbst eingeschaltet, ist alles gut. Sonst schalte ihn aus.', None),
    (r'^Delta 2 .*$', 'Der Zusatzakku ist nicht erreichbar. Er gibt so lange keinen Strom ab.', 'Sieh nach, ob er eingeschaltet ist und WLAN hat.', None),
    (r'^EcoFlow-Manager schreibt nicht.*$', 'Der Zusatzakku nimmt die Vorgaben der App nicht an.', 'Sieh nach, ob das Ger\u00e4t in Home Assistant erreichbar ist.', None),
    (r'^BYD-Manager schreibt nicht.*$', 'Der Hausakku nimmt die Vorgaben der App nicht an.', 'Sieh nach, ob das Ger\u00e4t in Home Assistant erreichbar ist.', None),
    (r'^BYD-Manager im R(?:\u00fc|ue)ckfall.*$', 'Der Hausakku l\u00e4uft gerade ohne den Plan.', WARTEN, 'neustart'),
    (r'^ETA eingefro[r]en: seit (\d+) min .*$', 'Der Holzkessel meldet seit {0} Minuten keinen neuen Wert. Puffer und Holz rechnet die App so lange mit alten Werten.', 'Sieh nach, ob der Kessel und seine Verbindung zu Home Assistant laufen.', None),
    (r'^ISG eingefro[r]en: seit (\d+) min .*$', 'Die W\u00e4rmepumpe meldet seit {0} Minuten keinen neuen Wert. Starts brechen so lange ab.', 'Sieh nach, ob ihre Verbindung zu Home Assistant l\u00e4uft.', None),
    (r'^(?:SG4-Schalter|WP-Leseseite) .*$', 'Der Schalter oder die Werte der W\u00e4rmepumpe sind nicht richtig lesbar.', 'Sieh nach, ob die W\u00e4rmepumpe und ihr Schalter in Home Assistant erreichbar sind.', None),
    (r'^SG4-Totmann .*$', 'Die Notabschaltung am Schalter der W\u00e4rmepumpe ist nicht gepr\u00fcft oder falsch eingestellt.', 'Speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll und schick es dem, der dir die App eingerichtet hat.', None),
    (r'^WP heizt ohne SG4.*$', 'Die W\u00e4rmepumpe l\u00e4uft, obwohl die App sie ausgeschaltet hat. Sie kann Strom aus dem Netz ziehen.', 'Sieh an der W\u00e4rmepumpe nach.', None),
    (r'^WP-Sitzung h(?:\u00e4|ae)ngt.*$', 'Die W\u00e4rmepumpe soll laufen, steht aber seit L\u00e4ngerem.', 'Sieh an der W\u00e4rmepumpe nach einer St\u00f6rung.', None),
    (r'^WP zieht Netz: (.+?), .*$', 'Die W\u00e4rmepumpe zieht {0} aus dem Netz, obwohl sie das nicht soll.', 'Sieh an der W\u00e4rmepumpe nach, ob sie jemand von Hand gestartet hat.', None),
    (r'^WP (?:taktet|Kurzlauf).*$', 'Die W\u00e4rmepumpe startet zu oft oder l\u00e4uft zu kurz.', 'Speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll und schick es dem, der dir die App eingerichtet hat.', None),
    (r'^(?:ETA-Schieber|Haus-Wunsch|ISG-Soll).*$', 'Die Heizkurve im Wohnhaus l\u00e4sst sich gerade nicht verstellen.', 'Sieh nach, ob Kessel und W\u00e4rmepumpe in Home Assistant erreichbar sind.', None),
    (r'^Ger(?:\u00e4|ae)te(?:zeuge|formel) .+? uneinig seit (\d+) min \((.+?)\).*$', '{1}: Die App und eine \u00e4ltere Regel in Home Assistant wollen seit {0} Minuten Verschiedenes.', 'Schalte die \u00e4ltere Regel aus, wenn die App schalten soll.', None),
    (r'^Urlaub: das Wohnhaus hat (.+?) C, .*$', 'Urlaub: Im Wohnhaus sind es nur noch {0} \u00b0C, und der Plan heizt nicht nach.', 'Lass jemanden nach der Heizung sehen.', None),
    (r'^Urlaub: im Nebengeb(?:\u00e4|ae)ude nur (.+?) C .*$', 'Urlaub: Im Nebengeb\u00e4ude sind es nur noch {0} \u00b0C, es droht Frost.', 'Lass jemanden nach der Heizung sehen.', None),
    (r'^(?:Waermeplan|W\u00e4rmeplan|Kern:?|K\u00e4lte-Voraus|Kaelte-Voraus) .*$', 'Ein Teil der Berechnung l\u00e4uft nicht. Der Plan rechnet so lange mit alten Werten.', WARTEN, 'neustart'),
    (r'^\S+: .* -- der Solarertrag von heute ist nicht zu zeigen.*$', 'Der Solarertrag von heute l\u00e4sst sich nicht anzeigen: Sein Z\u00e4hler liefert keinen brauchbaren Wert.', 'Pr\u00fcfe unter Einrichtung bei der Photovoltaik den Ertragsz\u00e4hler.', 'geraete'),
    (r'^Ausfall: \S+ .*? -- (.+?): .*$', 'In Home Assistant fehlt ein Wert, den die App braucht: {0}.', 'Sieh nach, ob das Ger\u00e4t in Home Assistant erreichbar ist.', None),
    (r'^Influx.*$', 'Die Messwerte werden nicht mehr f\u00fcr die Langzeit-Auswertung gespeichert.', 'Sieh in Home Assistant nach, ob InfluxDB l\u00e4uft.', None),
    (r'^Platte knapp: (.+?) (\S+) GB frei.*$', 'Der Speicherplatz wird knapp ({0}): nur noch {1} GB frei.', 'Schaffe dort Platz.', None),
    (r'^Fehler in der Steuerung um (\d\d:\d\d).*$', 'In der App ist um {0} Uhr ein Fehler aufgetreten.', 'Speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll und schick es dem, der dir die App eingerichtet hat.', None),
    (r'^L(?:\u00fc|ue)fter.*$', 'Der L\u00fcfter, der Abw\u00e4rme verteilt, wird gerade nicht richtig geschaltet.', 'Sieh nach, ob das Ger\u00e4t in Home Assistant erreichbar ist.', None),
    (r'^Home Assistant liefert zu wenig Verlauf des Stromverbrauchs.*$', 'Home Assistant hat zu wenig Verlauf vom Stromverbrauch gespeichert. Der Plan rechnet so lange mit \u00e4lteren Werten.', 'Nach einem Neustart f\u00fcllt sich das von selbst. Bleibt es l\u00e4nger als einen Tag so, sieh in Home Assistant nach, ob der Verlauf des Stromz\u00e4hlers L\u00fccken hat.', None),
    (r'^Wie viel Strom das Haus gerade braucht, l(?:\u00e4|ae)sst sich nicht messen.*$', 'Wie viel Strom das Haus gerade braucht, l\u00e4sst sich nicht messen. Der Plan rechnet so lange mit \u00e4lteren Werten.', 'Sieh nach, ob Stromz\u00e4hler und Wechselrichter in Home Assistant Werte liefern.', None),
    (r'^Untergrenze des Hausakkus unlesbar .*$', 'Die App kennt die Untergrenze des Hausakkus gerade nicht und l\u00e4sst deshalb mehr Strom im Akku als n\u00f6tig.', 'Sieh nach, ob der Akku in Home Assistant Werte liefert.', None),   # WERT_WAR_DA_V1
    (r'^Lernteil gesperrt: .*$', 'Die App lernt gerade nichts dazu. Der Plan rechnet mit den zuletzt gelernten Werten.', 'Starte sie neu. Kommt es wieder, speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll.', 'neustart'),
    (r"^KPI-Kachel '(.+?)' blind: .*$", 'In der Anzeige fehlt ein Wert: \u201e{0}\u201c.', 'Kommt er bis morgen nicht wieder, speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll und schick es dem, der dir die App eingerichtet hat.', None),   # MONAT_JUNG_V1: eine Kachel ist nicht die Steuerung
    (r'^(?:\S+ = \S+ \(au(?:ss|\u00df)erhalb |\S+ \S+: Mittelwert 24h |LXC|Faktor|Nenner|Kreis-Beobachter|Deckel-Zeuge|Lauf-Protokoll|Tagesbedarf-Schatten|Heartbeat|Cron|Rollen|Kennlinie|Kennfeld|Preisregel|Auto-Deckel|Regler-Grenze|Floor WP|Freigabe|Stopp-Z|W(?:\u00e4|ae)chter|Lastprofil|Hausmittel|\S+ eingefro[r]en seit |t_pv_rest_real ).*$', 'Ein Teil der Steuerung im Hintergrund arbeitet nicht richtig.', 'Speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll und schick es dem, der dir die App eingerichtet hat.', None),
)


NUR_ZEIGEN = '^Die App schaltet seit '   # GEWOLLT_RUHIG_V1: das hat jemand so eingestellt. Die Erinnerung bleibt, ist aber keine Stoerung: oben steht "Zur Info", nicht "Etwas stimmt nicht"


def klar(text: Any) -> dict[str, Any]:
    """Satz des Waechters -> {roh, was, tun, knopf}; ein unbekannter Satz bleibt ganz stehen und sagt, wie es weitergeht. Wirft nie."""
    roh = str(text)
    s = roh[len(BEOBACHTET):] if roh.startswith(BEOBACHTET) else roh
    for q, was, tun, knopf in KLAR:
        m = re.match(q, s, re.S)
        if m:
            return {'roh': roh, 'ruhig': tun.startswith(NICHTS) or q.startswith(NUR_ZEIGEN), 'was': re.sub(r'^d(?=(?:ie|er|as) )', 'D', was.format(*m.groups())), 'tun': tun.format(*m.groups()), 'knopf': knopf}   # ruhig: es ist wirklich nichts zu tun, oder es ist so gewollt
    return {'roh': roh, 'ruhig': False, 'was': s.replace(' -- ', ' \u2013 '), 'tun': '' if re.search(r'\bbitte\b|\b[Mm]usst\b', s) else 'Verschwindet das nicht von selbst, speichere unter \u201eF\u00fcr Fachleute\u201c ein Protokoll.', 'knopf': None}


def handy(text: Any) -> str:
    """MELDUNG_KLAR_V1: derselbe Satz fuers Handy; was die Tabelle nicht kennt, bleibt, wie der Waechter es sagt."""
    k = klar(text)
    s = str(text)
    return ('%s %s' % (k['was'], k['tun'])).strip() if any(re.match(x[0], s[len(BEOBACHTET):] if s.startswith(BEOBACHTET) else s, re.S) for x in KLAR) else s


def _jetzt() -> float:
    """die Uhr des Melders (eine Stelle; Tests stellen sie)"""
    return time.time()


def _ts(x: Any) -> float | None:
    """ISO-Zeit mit Zone -> Sekunden; sonst None"""
    if not isinstance(x, str):
        return None
    try:
        t = dt.datetime.fromisoformat(x)
    except ValueError:
        return None
    return t.timestamp() if t.tzinfo is not None else None


def _texte(x: Any) -> list[str]:
    return [str(t) for t in x if isinstance(t, str)] if isinstance(x, list) else []


def lage_aus(d: Any, k_data: Any, start: float) -> dict[str, Any]:
    """Antwort von GET /api/v1/waechter (oder None) + Zustand des Motors (Koordinator) -> Lage fuer schritt(). Wirft nie.
    stand_um: gerechnet_um des Waechters (auch aus einer Antwort ok false 'steht'); befunde/hinweise: Anzeige-Fassung (Wortliste) der Datei,
    sonst die Rohtexte; reif: befund_reif; texte: Schluessel -> Text (befund_merk); anlauf_bis: spaetester Start (HA/Integration, Motor) + ANLAUF_S."""
    d = d if isinstance(d, dict) else {}
    st = d.get('stand') if isinstance(d.get('stand'), dict) else {}
    an = d.get('anzeige') if isinstance(d.get('anzeige'), dict) else {}
    m = d.get('melder') if isinstance(d.get('melder'), dict) else {}
    wer = m.get('wer') if m.get('wer') in WER else (None if not d else 'unbekannt')
    if not d.get('ok') is True:   # kein frischer Stand: nur Uhr und (falls da) wer
        wer = wer if m else None
    texte = {}
    for a in st.get('befund_merk') if isinstance(st.get('befund_merk'), list) else []:
        if isinstance(a, list) and len(a) == 4 and isinstance(a[0], str):
            texte[a[0]] = str(a[3])
    for k_, t_ in (an.get('merk') or {}).items() if isinstance(an.get('merk'), dict) else ():
        if isinstance(k_, str) and isinstance(t_, str):
            texte[k_] = t_
    seit = {str(a[0]): _ts(a[1]) for a in (st.get('befund_merk') if isinstance(st.get('befund_merk'), list) else []) if isinstance(a, list) and len(a) == 4}   # NEUSTART_STILL_V1
    zul = {str(a[0]): _ts(a[2]) or 0.0 for a in (st.get('befund_merk') if isinstance(st.get('befund_merk'), list) else []) if isinstance(a, list) and len(a) == 4}
    ms = _ts((k_data or {}).get('gestartet_um')) if isinstance(k_data, dict) else None
    return {'wer': wer, 'wer_grund': str(m.get('grund') or '')[:300] or None, 'ok': d.get('ok') is True,
            'grund': None if d.get('ok') is True else (str(d.get('grund') or '')[:300] or None),
            'stand_um': _ts(d.get('gerechnet_um')), 'gut_um': _ts(d.get('gerechnet_um')) if d.get('ok') is True else None,
            'befunde': _texte(an.get('befunde')) if isinstance(an.get('befunde'), list) else _texte(st.get('befunde')),
            'hinweise': _texte(an.get('hinweise')) if isinstance(an.get('hinweise'), list) else _texte(st.get('hinweise')),
            'reif': [k for k in _texte(st.get('befund_reif'))],
            'jung': _texte(an.get('jung')),   # UNREIF_GELB_V1
            'gehalten': [k for k, t in zul.items() if t != max([z for z in zul.values() if z <= (_ts(d.get('gerechnet_um')) or 0.0) + 60] or [t])],   # im juengsten Lauf nicht mehr da, der Waechter haelt ihn noch
            'texte': texte, 'seit': seit, 'start': start, 'anlauf_bis': max(start, ms or 0.0) + ANLAUF_S, 'code': str(d.get('code') or '')[:40] or None}


def zeigen(lage: dict[str, Any]) -> tuple[list[str], list[str]]:
    """UNREIF_GELB_V1: Befunde und Hinweise, wie die Seite sie zeigt. Ein Befund, der noch nicht reif ist (jung: das sagt der Waechter; er meldet erst nach 15 min),
    steht bis dahin bei den Hinweisen: ein Aussetzer von Sekunden faerbt den Systemcheck nicht rot. Eine aeltere App nennt jung nicht, dann bleibt alles Befund."""
    b, h, jung = list(lage.get('befunde') or []), list(lage.get('hinweise') or []), lage.get('jung') or []
    return [t for t in b if t not in jung], ['Wird beobachtet: ' + t for t in b if t in jung] + h


def anlauf_roh(lage: dict[str, Any], jetzt: float) -> bool:
    return jetzt < (lage.get('anlauf_bis') or 0) <= jetzt + ANLAUF_S + TAKT_S   # weiter weg: die Uhr der App ging vor


def still_fort(alt: Any, lage: dict[str, Any], jetzt: float) -> list[float] | None:
    """NEUSTART_STILL_V1: [Beginn der Reihe, Ende des juengsten Anlaufs]; ein Neustart, waehrend der vorige Anlauf noch lief, setzt die Reihe fort (nach einem langen
    Stillstand beginnt sie neu). Ausserhalb des Anlaufs None. Rein."""
    if not anlauf_roh(lage, jetzt):
        return None
    bis = float(lage['anlauf_bis'])
    fort = isinstance(alt, (list, tuple)) and len(alt) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in alt) and bis - ANLAUF_S <= alt[1] and alt[0] <= jetzt
    return [float(alt[0]) if fort else jetzt, bis]


def im_anlauf(lage: dict[str, Any], jetzt: float) -> bool:
    still = lage.get('still')
    return anlauf_roh(lage, jetzt) and not (still and jetzt - still[0] >= STILL_MAX_S)


def gerade_neu(lage: dict[str, Any], jetzt: float) -> bool:
    return jetzt < (lage.get('anlauf_bis') or 0) - ANLAUF_S + NEU_FRIST_S or 0 <= jetzt - (lage.get('gut_um') or 0) < 2 * NEU_FRIST_S   # der Waechter rechnet alle 5 min


def sicht(lage: dict[str, Any], jetzt: float) -> tuple[list[str], list[str], list[str]]:
    """NEUSTART_STILL_V1 (Nutzer 26.12.2026: ein Neustart von Home Assistant loest keine Meldung aus) -> (Befunde, Hinweise, zurueckgehalten).
    Nach dem Start von HA oder der App fehlen Werte fuer ein paar Minuten. Bis anlauf_bis (30 min, wie beim Handy) steht auf der Seite nur, was schon vorher war:
    neue Befunde und alle Hinweise stehen in 'beobachtet'. Was dann noch da ist, erscheint. Wann ein Befund begann, sagt der Waechter; sagt er es nicht, bleibt er stehen."""
    b, h = zeigen(lage)
    if not im_anlauf(lage, jetzt):
        return b, h, []
    ab, texte, jung = lage['anlauf_bis'] - ANLAUF_S - VORLAUF_S, lage.get('texte') or {}, lage.get('jung') or []
    neu = [texte[k] for k, t in (lage.get('seit') or {}).items() if t is not None and t >= ab and texte.get(k)]
    alt = [t for t in b if not any(t.startswith(x) for x in neu)]
    return alt, [], [t for t in b if t not in alt] + [t for t in lage.get('befunde') or [] if t in jung] + list(lage.get('hinweise') or [])


def merk_leer() -> dict[str, Any]:
    return {'fassung': MELDER_VERSION, 'wer': None, 'gemeldet': {}, 'flag': False, 'ok_seit': None, 'tot': False, 'notiz': None, 'still': None}


def merk_geladen(x: Any) -> dict[str, Any]:
    """Speicher -> Merker; kaputt oder fremd -> leer (dann kann eine Meldung einmal doppelt kommen, nie verschluckt werden)"""
    m = merk_leer()
    if not isinstance(x, dict) or x.get('fassung') != MELDER_VERSION:
        return m
    m['wer'] = x.get('wer') if x.get('wer') in WER else None
    g = x.get('gemeldet')
    m['gemeldet'] = {k: str(v) for k, v in g.items() if isinstance(k, str)} if isinstance(g, dict) else {}
    m['flag'] = x.get('flag') is True
    m['ok_seit'] = x.get('ok_seit') if isinstance(x.get('ok_seit'), (int, float)) and not isinstance(x.get('ok_seit'), bool) else None
    m['tot'] = x.get('tot') is True
    m['notiz'] = x.get('notiz') if isinstance(x.get('notiz'), str) else None
    m['still'] = x.get('still') if isinstance(x.get('still'), list) else None
    return m


def frisch(lage: dict[str, Any], jetzt: float) -> bool:
    s = lage.get('stand_um')
    return bool(lage.get('ok')) and s is not None and -60 <= jetzt - s <= STAND_MAX_S


def tot(lage: dict[str, Any], jetzt: float) -> bool:
    """der Waechter rechnet nicht mehr oder ohne Urteil (er bekommt keine Werte aus Home Assistant): sein juengster guter Stand (sonst der Start) ist laenger als
    STAND_MAX_S + TOT_NACH_S her"""
    bezug = max(lage.get('gut_um') or 0.0, lage.get('start') or 0.0, 0.0 if ohne_werte(lage, jetzt) else lage.get('stand_um') or 0.0)
    return not frisch(lage, jetzt) and jetzt - bezug > STAND_MAX_S + TOT_NACH_S


def ohne_werte(lage: dict[str, Any], jetzt: float) -> bool:
    """der Waechter laeuft, hat aber kein Urteil"""
    s = lage.get('stand_um')
    return not lage.get('ok') and s is not None and -60 <= jetzt - s <= STAND_MAX_S


def _uhr(t: float | None) -> str:
    return dt.datetime.fromtimestamp(t).astimezone().strftime('%H:%M') if t else '-'


def schritt(lage: dict[str, Any], merk: dict[str, Any], jetzt: float) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """MELDER_V1, reine Funktion: Lage + Merker + Uhr -> (Aktionen, neuer Merker). Aktion {art: notiz|notiz_weg|push, id?, titel?, text?}."""
    m = merk_geladen(merk)
    a: list[dict[str, Any]] = []
    if lage.get('wer') in WER:
        m['wer'] = lage['wer']
    if m['wer'] != 'integration' or not MELDER:   # nie zwei Melder: dann raeumt die Integration nur ihre eigenen Benachrichtigungen weg, ohne Push
        if m['flag'] or m['tot'] or m['notiz']:
            a += [{'art': 'notiz_weg', 'id': NOTIZ_BEFUND}, {'art': 'notiz_weg', 'id': NOTIZ_TOT}]
        return a, dict(merk_leer(), wer=m['wer'], still=still_fort(m['still'], lage, jetzt))
    m['still'] = still_fort(m['still'], lage, jetzt)
    lage = dict(lage, still=m['still'])
    fr = frisch(lage, jetzt)
    frueh = 0 <= jetzt - (lage.get('start') or 0) < NEU_FRIST_S   # gleich nach dem Start von Home Assistant fehlen auch die Handys
    if tot(lage, jetzt) and not m['tot']:
        t = ('Die App bekommt keine Werte aus Home Assistant (zuletzt %s). Bleibt es so' if ohne_werte(lage, jetzt) else 'Die App meldet sich nicht mehr (zuletzt %s). Kommt sie in 30 Minuten nicht wieder') % _uhr(lage.get('gut_um') or (None if ohne_werte(lage, jetzt) else lage.get('stand_um')))
        t += ': in Home Assistant Einstellungen, Apps, DEWO Energiesteuerung \u00f6ffnen und neu starten.'
        if lage.get('grund'):
            t += ' Grund: %s' % lage['grund']
        a += [{'art': 'notiz', 'id': NOTIZ_TOT, 'titel': 'App meldet sich nicht', 'text': t[:TEXT_MAX]},
              {'art': 'push', 'titel': 'App meldet sich nicht', 'text': t[:TEXT_MAX], 'tag': NOTIZ_TOT}]
        m['tot'] = True
    elif fr and m['tot'] and not frueh:
        a += [{'art': 'notiz_weg', 'id': NOTIZ_TOT},
              {'art': 'push', 'titel': 'App meldet sich wieder', 'text': 'Die App meldet sich wieder (Stand %s). Du musst nichts tun.' % _uhr(lage.get('stand_um')), 'tag': NOTIZ_TOT}]
        m['tot'] = False
    if not fr:
        return a, m
    reif = [k for k in lage.get('reif') or [] if isinstance(k, str)]
    texte = lage.get('texte') or {}
    befunde = list(lage.get('befunde') or [])
    ruhe = im_anlauf(lage, jetzt) or frueh
    if not ruhe:   # NEUSTART_STILL_V1: im Anlauf fehlt ein Befund auch, weil noch nichts gemessen ist
        m['gemeldet'] = {k: v for k, v in m['gemeldet'].items() if k in reif or k in texte}   # verschwunden (auch aus der Haltezeit): darf wieder gemeldet werden; noch nicht wieder reif ist nicht verschwunden
    neu = [k for k in reif if k not in m['gemeldet'] and k not in (lage.get('gehalten') or ())] if befunde and not ruhe else []   # ohne Befund haelt der Waechter ihn nur noch
    alle = ' \u00b7 '.join(handy(x) for x in befunde) if befunde else ' \u00b7 '.join(handy(texte.get(k, k)) for k in reif)
    if neu:
        titel = 'Systemcheck: %d neu%s' % (len(neu), (' \u00b7 %d insgesamt' % len(befunde)) if len(befunde) > len(neu) else '')
        nt = ' \u00b7 '.join(handy(texte.get(k, k)) for k in neu)
        a += [{'art': 'notiz', 'id': NOTIZ_BEFUND, 'titel': titel, 'text': (alle or nt)[:TEXT_MAX]},
              {'art': 'push', 'titel': titel, 'text': ('%s (Stand %s)' % (nt, _uhr(lage.get('stand_um'))))[:TEXT_MAX], 'tag': NOTIZ_BEFUND}]
        for k in neu:
            m['gemeldet'][k] = texte.get(k, k)[:220]
        m['flag'], m['notiz'] = True, (alle or nt)[:TEXT_MAX]
    elif m['flag'] and befunde and not ruhe and alle[:TEXT_MAX] != m['notiz']:   # gemeldet, die Liste hat sich geaendert: die Benachrichtigung zeigt den Stand (ohne Push)
        a.append({'art': 'notiz', 'id': NOTIZ_BEFUND, 'titel': 'Systemcheck: %d Befund%s' % (len(befunde), 'e' if len(befunde) != 1 else ''), 'text': alle[:TEXT_MAX]})
        m['notiz'] = alle[:TEXT_MAX]
    if befunde or reif or any(k in texte for k in m['gemeldet']):   # ENTWARNUNG_NACH_HALTEN_V1: solange der Waechter den Befund haelt, keine Entwarnung -- sonst gilt derselbe Befund gleich danach als neu
        m['ok_seit'] = None
    else:
        m['ok_seit'] = m['ok_seit'] if m['ok_seit'] is not None else jetzt
        if m['flag'] and jetzt - m['ok_seit'] >= ENTWARNUNG_S and not ruhe:   # NEUSTART_STILL_V1: nach dem Start fehlt ein Befund auch, weil noch nichts gemessen ist
            a += [{'art': 'notiz_weg', 'id': NOTIZ_BEFUND},
                  {'art': 'push', 'titel': 'Systemcheck: wieder OK', 'text': 'Kein Befund mehr (Stand %s)' % _uhr(lage.get('stand_um')), 'tag': NOTIZ_BEFUND}]
            m['flag'], m['gemeldet'], m['notiz'] = False, {}, None
    return a, m


def wieder_anlegen(alt: dict[str, Any], neu: dict[str, Any], akt: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """ZWEITPRUEFUNG 2, rein: nach dem Start der Integration die Benachrichtigungen aus dem gespeicherten Merker neu anlegen (HA vergisst sie beim
    Neustart), ohne Push -- nur, wenn der Schritt sie nicht ohnehin anlegt oder wegraeumt und die Integration meldet"""
    if neu.get('wer') != 'integration' or not MELDER:
        return []
    ids = {x.get('id') for x in akt if x.get('art') in ('notiz', 'notiz_weg')}
    a: list[dict[str, Any]] = []
    if alt.get('flag') and neu.get('flag') and alt.get('notiz') and NOTIZ_BEFUND not in ids:
        a.append({'art': 'notiz', 'id': NOTIZ_BEFUND, 'titel': 'Systemcheck: %d Befund%s' % (len(neu.get('gemeldet') or {}), 'e' if len(neu.get('gemeldet') or {}) != 1 else ''),
                  'text': str(neu.get('notiz') or alt['notiz'])[:TEXT_MAX]})
    if alt.get('tot') and neu.get('tot') and NOTIZ_TOT not in ids:
        a.append({'art': 'notiz', 'id': NOTIZ_TOT, 'titel': 'App meldet sich nicht', 'text': 'Die App meldet sich nicht mehr. In Home Assistant Einstellungen, Apps, DEWO Energiesteuerung \u00f6ffnen und neu starten.'})
    return a


def ziele_pruefen(roh: Any, vorhanden: set[str] | None = None) -> tuple[list[str], list[str]]:
    """Option melder_ziele -> (gueltige Dienst-Namen, Fehler). Nur mobile_app_*; mit vorhanden: nur Dienste, die es in HA gibt."""
    ok, f = [], []
    for x in roh if isinstance(roh, list) else ([] if roh in (None, '') else [roh]):
        n = x.split('.', 1)[1] if isinstance(x, str) and x.startswith('notify.') else x
        if not isinstance(n, str) or not n.startswith(ZIEL_FORM) or not n.replace('_', '').isalnum():
            f.append('kein Handy-Dienst: %r' % (str(x)[:60],))
        elif vorhanden is not None and n not in vorhanden:
            f.append('Dienst notify.%s gibt es nicht (Handy-App abgemeldet?)' % n[:60])
        elif n not in ok:
            ok.append(n)
    return ok, f


# ---------------------------------------------------------------- HA (alles unterhalb braucht Home Assistant)
class Melder:
    """Je Eintrag einer: liest den Waechter, rechnet schritt(), fuehrt die Aktionen aus, merkt sich den Stand; die Entities hoeren zu."""

    def __init__(self, hass: Any, entry: Any, k: Any) -> None:
        self.hass, self.entry, self.k = hass, entry, k
        self.start = _jetzt()
        self.lage: dict[str, Any] = lage_aus(None, None, self.start)
        self.merk: dict[str, Any] = merk_leer()
        self.store: Any = None
        self.hoerer: list[Any] = []
        self.letzt: list[dict[str, Any]] = []   # die letzten Aktionen (Diagnose): {um, art, id|tag, ok, fehler}
        self.fehler: str | None = None
        self.abruf_um: float | None = None
        self._laeuft = False
        self.wieder_ab = 0.0      # ZWEITPRUEFUNG 1: nach einer gescheiterten Meldung erst wieder ab hier (WIEDER_S), der Merker bleibt alt
        self.nach_start = True    # ZWEITPRUEFUNG 2: Benachrichtigungen in HA ueberleben keinen HA-Neustart -- der erste Takt legt sie aus dem Merker neu an

    async def starten(self) -> None:
        from datetime import timedelta
        from homeassistant.helpers.event import async_track_time_interval
        from homeassistant.helpers.storage import Store
        self.store = Store(self.hass, STORE_FASSUNG, STORE_KEY)
        try:
            self.merk = merk_geladen(await self.store.async_load())
        except Exception as x:   # noqa: BLE001 -- kaputter Speicher: leer (eine Meldung kommt hoechstens einmal doppelt)
            self.merk, self.fehler = merk_leer(), 'Speicher nicht lesbar: %s' % type(x).__name__
        self.entry.async_on_unload(async_track_time_interval(self.hass, self._takt, timedelta(seconds=TAKT_S)))
        self.hass.async_create_background_task(self._takt(), 'energiesteuerung_melder_erster')

    async def _holen(self) -> dict[str, Any] | None:
        if not getattr(self.k, 'adresse', None):
            return None
        from homeassistant.helpers.aiohttp_client import async_get_clientsession
        from .gesicht import motor_holen
        return await motor_holen(async_get_clientsession(self.hass), self.k.adresse, PFAD_WAECHTER)

    async def _takt(self, _zeit: Any = None) -> None:
        if self._laeuft:
            return
        self._laeuft = True
        try:
            try:
                d = await self._holen()
                self.fehler = None if d is not None else 'Motor nicht eingerichtet'
            except Exception as x:   # noqa: BLE001 -- jede Art "Motor tot": kein Stand; die Uhr laeuft weiter (Fehlerkanal TOT)
                d, self.fehler = None, str(x)[:200] or type(x).__name__
            self.abruf_um = _jetzt()
            neu = lage_aus(d, self.k.data if isinstance(getattr(self.k, 'data', None), dict) else None, self.start)
            if d is None and self.lage.get('stand_um'):   # ohne Antwort gilt der zuletzt gesehene Stand (nur fuer die Uhr), nie seine Befunde
                neu['stand_um'] = self.lage['stand_um']
            if not neu['gut_um']:   # NEUSTART_STILL_V1: der letzte Stand mit Urteil; ein Waechter, der Home Assistant nicht lesen kann, rechnet weiter und sagt nichts
                neu['gut_um'] = self.lage.get('gut_um')
            neu['still'] = still_fort(self.merk.get('still'), neu, _jetzt())   # NEUSTART_STILL_V1
            self.lage = neu
            if _jetzt() < self.wieder_ab:
                return
            akt, merk = schritt(self.lage, self.merk, _jetzt())
            if self.nach_start:
                self.nach_start = False
                akt = wieder_anlegen(self.merk, merk, akt) + akt
            ok = True
            for x in akt:
                ok = await self._ausfuehren(x) and ok
            if not ok:   # nichts verschluckt: der Merker bleibt alt, derselbe Schritt kommt in WIEDER_S noch einmal (Handys, die es schon haben, ggf. doppelt)
                self.wieder_ab = _jetzt() + WIEDER_S
                return
            if merk != self.merk:
                if merk.get('wer') != self.merk.get('wer'):
                    _prot('MELDER wer meldet: %s' % WER_TEXT.get(merk.get('wer'), merk.get('wer')))
                self.merk = merk
                if self.store is not None:
                    await self.store.async_save(self.merk)
        except Exception as x:   # noqa: BLE001 -- nie aus dem Takt
            self.fehler = 'Melder: %s: %s' % (type(x).__name__, str(x)[:160])
            _prot('MELDER Fehler %s' % self.fehler)
        finally:
            self._laeuft = False
            for h in list(self.hoerer):
                h()

    def ziele(self) -> tuple[list[str], list[str]]:
        vorhanden = set((self.hass.services.async_services_for_domain('notify') or {}).keys())
        return ziele_pruefen((self.entry.options or {}).get(OPTION_ZIELE), vorhanden)

    async def _ausfuehren(self, x: dict[str, Any]) -> bool:
        """-> False, wenn die Aktion nicht ankam (Benachrichtigung gescheitert, oder Push an kein einziges der gewaehlten Handys)"""
        um = dt.datetime.now().astimezone().isoformat(timespec='seconds')
        e = {'um': um, 'art': x['art'], 'id': x.get('id') or x.get('tag'), 'ok': True, 'fehler': None}
        try:
            if x['art'] == 'notiz':
                await self.hass.services.async_call('persistent_notification', 'create',
                                                    {'notification_id': x['id'], 'title': x['titel'], 'message': x['text']}, blocking=True)
            elif x['art'] == 'notiz_weg':
                await self.hass.services.async_call('persistent_notification', 'dismiss', {'notification_id': x['id']}, blocking=True)
            elif x['art'] == 'push':
                zl, zf = self.ziele()
                e['ziele'] = len(zl)
                if zf:
                    e['fehler'] = '; '.join(zf)[:200]
                gut = 0
                for n in zl:
                    try:
                        await self.hass.services.async_call('notify', n, {'title': x['titel'], 'message': x['text'], 'data': {'tag': x.get('tag')}}, blocking=True)
                        gut += 1
                    except Exception as y:   # noqa: BLE001 -- ein Handy faellt aus, die anderen bekommen es trotzdem
                        e['fehler'] = ('%s: %s' % (n, type(y).__name__))[:200]
                if zl and not gut:
                    e['ok'] = False
                if any('gibt es nicht' in t_ for t_ in zf):   # HANDY_FEHLT_V1: sonst bliebe die Stoerung nach einem Handywechsel ungehoert; gleiche Kennung, es steht hoechstens eine da
                    await self.hass.services.async_call('persistent_notification', 'create',
                                                        {'notification_id': NOTIZ_HANDY, 'title': HANDY_TITEL, 'message': HANDY_TEXT + x['titel'] + '\n' + x['text']}, blocking=True)
                else:
                    await self.hass.services.async_call('persistent_notification', 'dismiss', {'notification_id': NOTIZ_HANDY}, blocking=True)
        except Exception as y:   # noqa: BLE001
            e['ok'], e['fehler'] = False, type(y).__name__
        self.letzt = (self.letzt + [e])[-20:]
        _prot('MELDER %s %s %s%s' % (x['art'], e['id'], 'ok' if e['ok'] else 'FEHLER', (' . ' + e['fehler']) if e['fehler'] else ''))
        return bool(e['ok'])

    # ---- fuer die Entities und die Diagnose (nur lesen)
    def frisch(self) -> bool:
        return frisch(self.lage, _jetzt())

    def tot(self) -> bool:
        return tot(self.lage, _jetzt())

    def ohne_werte(self) -> bool:
        return ohne_werte(self.lage, _jetzt())

    def sicht(self) -> tuple[list[str], list[str], list[str]]:
        return sicht(self.lage, _jetzt()) if self.frisch() else ([], [], [])

    def im_anlauf(self) -> bool:
        return im_anlauf(self.lage, _jetzt())

    def gerade_neu(self) -> bool:
        """NEUSTART_STILL_V1: der erste Stand nach dem Start steht noch aus, oder der letzte gute ist eben erst her (nur die App startet neu)"""
        return gerade_neu(self.lage, _jetzt())

    def alter_min(self) -> int | None:
        s = self.lage.get('stand_um')
        return int((_jetzt() - s) // 60) if s else None

    def diagnose(self, schwaerzen: Any) -> dict[str, Any]:
        zl, zf = self.ziele()
        L = self.lage
        return {'version': MELDER_VERSION, 'schalter': MELDER, 'wer': self.merk.get('wer'), 'wer_text': WER_TEXT.get(self.merk.get('wer')),
                'wer_grund': schwaerzen(L.get('wer_grund')), 'waechter_code': schwaerzen(L.get('code')),
                'stand_um': dt.datetime.fromtimestamp(L['stand_um']).astimezone().isoformat(timespec='seconds') if L.get('stand_um') else None,
                'alter_min': self.alter_min(), 'frisch': self.frisch(), 'tot': self.tot(), 'grund': schwaerzen(L.get('grund')),
                'befunde': [schwaerzen(t) for t in L.get('befunde') or []][:30], 'hinweise_n': len(L.get('hinweise') or []),
                'reif_n': len(L.get('reif') or []), 'gemeldet_n': len(self.merk.get('gemeldet') or {}), 'gemeldet_offen': self.merk.get('flag'),
                'tot_gemeldet': self.merk.get('tot'), 'im_anlauf': _jetzt() < (L.get('anlauf_bis') or 0), 'ziele_n': len(zl),
                'ziele_fehler': [schwaerzen(t) for t in zf], 'fehler': schwaerzen(self.fehler),
                'letzte': [{'um': x['um'], 'art': x['art'], 'id': x['id'], 'ok': x['ok'], 'fehler': schwaerzen(x['fehler'])} for x in self.letzt[-10:]]}


def _prot(text: str) -> None:
    try:
        from .gesicht import _prot as p
        p(text)
    except Exception:   # noqa: BLE001
        pass


async def holen(hass: Any, entry: Any) -> Melder:
    """der Melder des Eintrags (beim ersten Aufruf angelegt und gestartet; beim Entladen weg). sensor.py und binary_sensor.py rufen ihn."""
    from .gesicht import koordinator
    alle = hass.data.setdefault(_DATA, {})
    m = alle.get(entry.entry_id)
    if m is None:
        m = alle[entry.entry_id] = Melder(hass, entry, koordinator(hass, entry))
        def weg() -> None:
            alle.pop(entry.entry_id, None)
        entry.async_on_unload(weg)
        await m.starten()
    return m


def geladen(hass: Any, entry: Any) -> Melder | None:
    return (hass.data.get(_DATA) or {}).get(entry.entry_id)


# ---------------------------------------------------------------- Selbsttest der reinen Funktion (python3 melder.py --selbsttest; ohne HA)
def selbsttest() -> int:
    import json
    ok = []

    def ck(b: Any, t: str) -> None:
        ok.append(bool(b))
        print('  %s %s' % ('ok  ' if b else 'FEHL', t))
    T0 = 1_800_000_000.0

    def iso(t: float) -> str:
        return dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat()

    def w(t: float, reif=(), befunde=None, wer='integration', ok_=True, merk_texte=None, gestartet=None) -> dict[str, Any]:
        reif = list(reif)
        bef = list(befunde) if befunde is not None else ['Text ' + k for k in reif]
        d = {'ok': ok_, 'gerechnet_um': iso(t), 'code': 'WAECHTER_V13', 'melder': {'wer': wer, 'grund': 'x'},
             'stand': {'befunde': bef, 'hinweise': ['ein Hinweis'], 'befund_reif': reif,
                       'befund_merk': [[k, iso(t - 1000), iso(t), (merk_texte or {}).get(k, 'Text ' + k)] for k in reif]}}
        if not ok_:
            d = {'ok': False, 'grund': 'W\u00e4chter steht', 'gerechnet_um': iso(t)}
        return lage_aus(d, {'gestartet_um': iso(gestartet)} if gestartet else None, T0)

    def lauf(folge):   # folge: [(jetzt, lage)] -> alle Aktionen je Schritt, Merker am Ende (ueber json: wie der Speicher)
        m, out = merk_leer(), []
        for j, L in folge:
            a, m = schritt(L, m, j)
            m = json.loads(json.dumps(m))
            out.append(a)
        return out, m
    nach = T0 + ANLAUF_S + 60
    arten = lambda a: [(x['art'], x.get('id') or x.get('tag')) for x in a]
    # 1 neuer reifer Befund -> Benachrichtigung + Push genau einmal
    out, m = lauf([(nach, w(nach - 30, ['k1'])), (nach + 60, w(nach + 30, ['k1'])), (nach + 360, w(nach + 330, ['k1']))])
    ck(arten(out[0]) == [('notiz', NOTIZ_BEFUND), ('push', NOTIZ_BEFUND)] and out[1] == [] and out[2] == [], 'neuer reifer Befund: eine Meldung, dann Ruhe')
    ck('Text k1' in out[0][1]['text'] and out[0][1]['titel'] == 'Systemcheck: 1 neu', 'Meldung traegt den Text und den Titel wie die YAML')
    L = lage_aus({'ok': True, 'stand': {'befunde': ['laeuft', 'neu'], 'hinweise': ['h'], 'befund_reif': ['k1']},
                  'anzeige': {'befunde': ['l\u00e4uft', 'neu'], 'hinweise': ['h'], 'jung': ['neu']}}, None, T0)
    ck(zeigen(L) == (['l\u00e4uft'], ['Wird beobachtet: neu', 'h']) and L['befunde'] == ['l\u00e4uft', 'neu'] and zeigen({}) == ([], [])
       and zeigen({'befunde': ['x']}) == (['x'], []), 'UNREIF_GELB_V1: ein junger Befund steht bei den Hinweisen; nennt die App ihn nicht jung, bleibt er Befund')
    # NEUSTART_STILL_V1
    n_ = lambda seit, jung=(), start=T0, befunde=('B neu',): lage_aus({'ok': True, 'stand': {'befund_merk': [['B', dt.datetime.fromtimestamp(seit, dt.timezone.utc).isoformat(), '', 'B neu']]},
                                                                      'anzeige': {'befunde': list(befunde), 'hinweise': ['h'], 'jung': list(jung), 'merk': {'B': 'B neu'}}}, None, start)
    ck(sicht(n_(T0 + 120, ['B neu']), T0 + 300) == ([], [], ['B neu', 'h']) and sicht(n_(T0 + 120), T0 + ANLAUF_S - 1) == ([], [], ['B neu', 'h']),
       'NEUSTART_STILL_V1: nach dem Start entstanden -> steht nicht auf der Seite, auch reif nicht')
    ck(sicht(n_(T0 + 120), T0 + ANLAUF_S) == (['B neu'], ['h'], []), 'NEUSTART_STILL_V1: 30 min nach dem Start noch da -> erscheint')
    ck(sicht(n_(T0 - VORLAUF_S - 1), T0 + 60) == (['B neu'], [], ['h']), 'NEUSTART_STILL_V1: was vor dem Neustart schon war, bleibt stehen')
    ck(sicht(n_(T0 - 60), T0 + 60)[0] == [], 'NEUSTART_STILL_V1: beim Herunterfahren entstanden -> wie neu')
    ck(sicht(n_(T0 + 120, befunde=['fremd']), T0 + 300)[0] == ['fremd'], 'NEUSTART_STILL_V1: Beginn unbekannt -> bleibt stehen')
    ck([sicht(dict(n_(T0 + 120, ['B neu']), still=[T0 + 300 - x_, 0]), T0 + 300)[1] for x_ in (STILL_MAX_S - 1, STILL_MAX_S)] == [[], ['Wird beobachtet: B neu', 'h']],
       'NEUSTART_STILL_V1: startet immer wieder etwas neu, erscheint es nach zwei Stunden trotzdem')
    l_ = {'anlauf_bis': T0 + ANLAUF_S}
    ck(still_fort(None, l_, T0 + 9) == [T0 + 9, T0 + ANLAUF_S] and still_fort([T0 - 900, T0 + 60], l_, T0 + 9)[0] == T0 - 900 and still_fort([T0 - 9000, T0 - 7200], l_, T0 + 9)[0] == T0 + 9
       and still_fort([T0, T0 + ANLAUF_S], l_, T0 + ANLAUF_S) is None and still_fort('x', l_, T0 + 9)[0] == T0 + 9, 'NEUSTART_STILL_V1: die Reihe der Neustarts; ein langer Stillstand beginnt neu')
    ck(sicht(n_(T0 + 120), T0 - 3600) == (['B neu'], ['h'], []), 'NEUSTART_STILL_V1: ging die Uhr der App vor, bleibt nicht alles still')
    g_ = lambda **k: gerade_neu(dict({'anlauf_bis': T0 + ANLAUF_S}, **k), T0 + 7200)
    ck(gerade_neu({'anlauf_bis': T0 + ANLAUF_S}, T0 + NEU_FRIST_S - 1) and not gerade_neu({'anlauf_bis': T0 + ANLAUF_S}, T0 + NEU_FRIST_S) and g_(gut_um=T0 + 7200 - 360)
       and not g_(gut_um=T0 + 7200 - 600) and not g_(gut_um=None), 'NEUSTART_STILL_V1: startet nur die App neu, wartet die Seite; 10 min ohne Stand nicht mehr')
    # 2 im Anlauf nichts, danach das noch Reife
    out, m = lauf([(T0 + 60, w(T0 + 30, ['k1'])), (T0 + ANLAUF_S - 1, w(T0 + ANLAUF_S - 30, ['k1'])), (nach, w(nach - 30, ['k1']))])
    ck(out[0] == [] and out[1] == [] and arten(out[2])[1] == ('push', NOTIZ_BEFUND), 'Anlauf: nichts neu, danach der noch reife Befund')
    out, _ = lauf([(T0 + 60, w(T0 + 30, ['k1'])), (nach, w(nach - 30, []))])
    ck(out == [[], []], 'Anlauf: ein Befund, der vorher verschwand, kommt nie')
    out, _ = lauf([(nach, w(nach - 30, ['k1'], gestartet=nach - 100))])
    ck(out == [[]], 'Anlauf zaehlt ab dem Neustart der App (gestartet_um des Motors)')
    # ENTWARNUNG_NACH_HALTEN_V1: der Waechter haelt den Befund noch 10 min, der Melder laeuft jede Minute: eine Meldung, eine Entwarnung
    out, m = lauf([(nach + 60 * n, w(nach + 300 * (n // 5) - 5, ['k1'] if n < 20 else [], befunde=None if n < 10 else [])) for n in range(40)])
    ck([x['titel'] for a in out for x in a if x['art'] == 'push'] == ['Systemcheck: 1 neu', 'Systemcheck: wieder OK']
       and [n for n, a in enumerate(out) if any(x['art'] == 'push' for x in a)][1] >= 25, 'gehaltener Befund: eine Meldung, eine Entwarnung, erst nach der Haltezeit')
    r_, x_, m_ = [], None, merk_leer()   # alle 24 min ein Neustart (auch genau nach zwei Stunden), der Befund ist immer reif und uralt
    for n__ in range(200):
        t_ = T0 + n__ * 60
        x_, m_ = schritt(dict(n_(T0 - 9000, start=t_ - (t_ - T0) % 1440), reif=['B'], ok=True, stand_um=t_, gut_um=t_, wer='integration'), m_, t_)
        r_ += [n__] if x_ else []
    ck(r_ == [(STILL_MAX_S + NEU_FRIST_S) // 60], 'NEUSTART_STILL_V1: staendige Neustarts: das Handy bekommt ihn nach zwei Stunden, einmal, nie in den ersten Minuten nach einem Start (%s)' % r_)
    x_ = schritt(dict(n_(T0 - 9000), reif=['B'], ok=True, stand_um=T0 + 60, gut_um=T0 + 60, wer='integration'), dict(merk_leer(), still=[T0 - 12000, T0 - 10800]), T0 + 60)
    ck(x_[0] == [] and x_[1]['still'][0] == T0 + 60, 'NEUSTART_STILL_V1: nach langem Stillstand bringt ein alter Befund keine Meldung gleich nach dem Start')
    r_, m_ = [], merk_leer()   # nur die App startet alle 4 min neu
    for n__ in range(200):
        t_ = T0 + n__ * 60
        L_ = dict(n_(T0 - 9000, start=T0 - 9000), reif=['B'], ok=True, stand_um=t_, gut_um=t_, wer='integration', anlauf_bis=t_ - (t_ - T0) % 240 + ANLAUF_S)
        x_, m_ = schritt(L_, m_, t_)
        r_ += [n__] if x_ else []
    ck(r_ == [STILL_MAX_S // 60], 'NEUSTART_STILL_V1: startet die App alle paar Minuten neu, meldet das Handy es nach zwei Stunden (%s)' % r_)
    b_ = dict(n_(T0 + 60), ok=True, wer='integration')
    x_, m_ = schritt(dict(b_, reif=[], befunde=[], texte={}, stand_um=T0 + 600), dict(merk_leer(), flag=True, gemeldet={'B': 'x'}, notiz='x'), T0 + 600)
    y_ = schritt(dict(b_, reif=['B'], stand_um=T0 + ANLAUF_S + 5), m_, T0 + ANLAUF_S + 5)[0]
    ck([x['art'] for x in y_ if x['art'] == 'push'] == [], 'NEUSTART_STILL_V1: ein bekannter Befund, den der Waechter nach dem Start erst wieder messen muss, kommt nicht als neu')
    ck([len(schritt(dict(b_, reif=['B'], befunde=['B neu', 'Y'], stand_um=T0 + s_), dict(merk_leer(), flag=True, gemeldet={'B': 'x'}, notiz='B neu'), T0 + s_)[0]) for s_ in (600, ANLAUF_S)] == [0, 1],
       'NEUSTART_STILL_V1: eine stehende Meldung nimmt nichts auf, was nur vom Neustart kommt; danach schon')
    ck(schritt(dict(b_, reif=['B'], befunde=[], stand_um=T0 + ANLAUF_S + 5), merk_leer(), T0 + ANLAUF_S + 5)[0] == [], 'NEUSTART_STILL_V1: was nur noch gehalten wird, ist nicht neu')
    x_, m_ = schritt(dict(b_, reif=[], befunde=['B neu'], stand_um=T0 + ANLAUF_S), dict(merk_leer(), flag=True, gemeldet={'B': 'x'}, notiz='x'), T0 + ANLAUF_S)
    y_ = schritt(dict(b_, reif=['B'], stand_um=T0 + ANLAUF_S + 300), m_, T0 + ANLAUF_S + 300)[0]
    ck([x['art'] for x in y_ if x['art'] == 'push'] == [], 'NEUSTART_STILL_V1: ein bekannter Befund, der am Ende der Ruhe noch nicht wieder reif ist, kommt nicht als neu')
    h_ = lambda zx: lage_aus({'ok': True, 'gerechnet_um': iso(nach), 'melder': {'wer': 'integration'}, 'stand': {'befunde': ['Y'], 'befund_reif': ['X', 'Y'],
                                                                                                        'befund_merk': [['X', iso(T0), iso(zx), 'X da'], ['Y', iso(T0), iso(nach), 'Y da']]}}, None, T0)
    ck([list(schritt(h_(zx), merk_leer(), nach + 5)[1]['gemeldet']) for zx in (nach, nach - 300)] == [['X', 'Y'], ['Y']], 'NEUSTART_STILL_V1: nur noch gehalten, waehrend ein anderer Befund steht: nicht neu')
    v_ = lage_aus({'ok': True, 'gerechnet_um': iso(nach), 'melder': {'wer': 'integration'}, 'stand': {'befunde': ['Y'], 'befund_reif': ['Y'],
                                                                                                      'befund_merk': [['X', iso(T0), iso(nach + 10800), 'X da'], ['Y', iso(T0), iso(nach), 'Y da']]}}, None, T0)
    ck(v_['gehalten'] == ['X'], 'NEUSTART_STILL_V1: ein Zeitstempel aus der Zukunft (Uhrsprung) macht einen echten Befund nicht zum gehaltenen (%s)' % v_['gehalten'])
    m_, p_ = dict(merk_leer(), flag=True, gemeldet={'B': 'x'}, notiz='x'), []
    for s_, rf_, bf_, tx_ in ((1500, [], ['B da'], {'B': 'B da'}), (1800, [], [], {'B': 'B da'}), (2100, [], [], {'B': 'B da'}), (2400, ['B'], ['B da'], {'B': 'B da'}), (2700, [], [], {}), (3000, [], [], {})):
        x_, m_ = schritt(dict(b_, reif=rf_, befunde=bf_, texte=tx_, stand_um=T0 + s_), m_, T0 + s_)
        p_ += [(s_, x['titel']) for x in x_ if x['art'] == 'push']
    ck(p_ == [(3000, 'Systemcheck: wieder OK')], 'NEUSTART_STILL_V1: solange der Waechter den bekannten Befund haelt, weder wieder OK noch neu; ist er weg, einmal wieder OK (%s)' % p_)
    ck([len(schritt(dict(b_, reif=[], befunde=[], stand_um=T0 + s_), dict(merk_leer(), tot=True), T0 + s_)[0]) > 0 for s_ in (60, NEU_FRIST_S)] == [False, True],
       'NEUSTART_STILL_V1: meldet sich wieder, sobald auch die Handys da sind')
    f_ = dict(merk_leer(), wer='integration', flag=True, gemeldet={'B': 'B'}, notiz='B')
    o_ = [(T0 + 60 + 60 * i_, w(T0 + 60 * i_ + 30, [], befunde=[], gestartet=T0)) for i_ in range(35)]
    y_, l_ = [], f_
    for t_, d_ in o_:
        x_, l_ = schritt(d_, l_, t_)
        y_ += [t_ - T0] if x_ else []
    ck(len(y_) == 1 and y_[0] >= ANLAUF_S, 'NEUSTART_STILL_V1: wieder OK erst nach dem Anlauf (%s)' % y_)
    u_ = {'ok': False, 'wer': 'integration', 'start': T0, 'anlauf_bis': T0 + ANLAUF_S, 'grund': 'x'}
    ck([tot(dict(u_, gut_um=T0 + 3600, stand_um=T0 + 3600 + x_), T0 + 3600 + x_) for x_ in (600, STAND_MAX_S + TOT_NACH_S + 1)] == [False, True]
       and 'keine Werte aus Home Assistant' in schritt(dict(u_, gut_um=T0 + 3600, stand_um=T0 + 7200), merk_leer(), T0 + 7200)[0][0]['text'], 'NEUSTART_STILL_V1: ein Waechter ohne Urteil wird nach 25 min gemeldet')
    ck([lage_aus({'ok': o_, 'gerechnet_um': '2026-12-26T21:00:00+01:00'}, None, T0)['gut_um'] is not None for o_ in (True, False)] == [True, False],
       'NEUSTART_STILL_V1: rechnet der Waechter ohne Urteil, zaehlt das nicht als guter Stand')
    # 3 zweiter Befund kommt dazu: nur der neue im Push, die Benachrichtigung mit allen
    out, m = lauf([(nach, w(nach - 30, ['k1'])), (nach + 300, w(nach + 290, ['k1', 'k2']))])
    ck(arten(out[1]) == [('notiz', NOTIZ_BEFUND), ('push', NOTIZ_BEFUND)] and 'Text k2' in out[1][1]['text'] and 'Text k1' not in out[1][1]['text']
       and 'Text k1' in out[1][0]['text'] and out[1][0]['titel'] == 'Systemcheck: 1 neu \u00b7 2 insgesamt', 'zweiter Befund: Push nur der neue, Benachrichtigung alle')
    # 4 Hinweise nie
    out, _ = lauf([(nach, w(nach - 30, [], befunde=[]))])
    ck(out == [[]], 'nur Hinweise: keine Meldung')
    # 5 Entwarnung nur nach Meldung und 5 min ohne Befund
    out, m = lauf([(nach, w(nach - 30, ['k1'])), (nach + 60, w(nach + 50, [], befunde=[])), (nach + 60 + ENTWARNUNG_S - 1, w(nach + 300, [], befunde=[])),
                   (nach + 60 + ENTWARNUNG_S, w(nach + 350, [], befunde=[])), (nach + 60 + ENTWARNUNG_S + 60, w(nach + 400, [], befunde=[]))])
    ck(out[1] == [] and out[2] == [] and arten(out[3]) == [('notiz_weg', NOTIZ_BEFUND), ('push', NOTIZ_BEFUND)] and out[3][1]['titel'] == 'Systemcheck: wieder OK'
       and out[4] == [] and m['flag'] is False, 'Entwarnung genau nach 5 min ohne Befund, einmal')
    out, _ = lauf([(nach + i * 60, w(nach + i * 60 - 30, [], befunde=[])) for i in range(10)])
    ck(all(x == [] for x in out), 'ohne Meldung keine Entwarnung')
    out, _ = lauf([(nach, w(nach - 30, ['k1'])), (nach + 60, w(nach + 50, ['k1'], befunde=[])), (nach + 200, w(nach + 190, ['k1'])),
                   (nach + 400, w(nach + 390, ['k1'], befunde=[])), (nach + 400 + ENTWARNUNG_S - 1, w(nach + 690, ['k1'], befunde=[]))])
    ck(all(('push', NOTIZ_BEFUND) not in arten(x) for x in out[1:]), 'kurze Luecke (Waechter haelt reif): Entwarnung beginnt neu, keine zweite Meldung')
    # 6 verschwunden und spaeter wieder reif -> wieder gemeldet
    out, _ = lauf([(nach, w(nach - 30, ['k1'])), (nach + 3600, w(nach + 3590, [], befunde=['anderes'])), (nach + 7200, w(nach + 7190, ['k1']))])
    ck(arten(out[2])[-1] == ('push', NOTIZ_BEFUND), 'aus reif verschwunden, spaeter wieder reif: neue Meldung')
    # 7 TOT: Stand steht 25 min -> einmal; frisch -> wieder
    out, m = lauf([(nach, w(nach - 30, [])), (nach + STAND_MAX_S + TOT_NACH_S - 60, w(nach - 30, [], ok_=False)),
                   (nach + STAND_MAX_S + TOT_NACH_S + 30, w(nach - 30, [], ok_=False)), (nach + 2000, w(nach - 30, [], ok_=False)), (nach + 2100, w(nach + 2090, []))])
    ck(out[1] == [] and arten(out[2]) == [('notiz', NOTIZ_TOT), ('push', NOTIZ_TOT)] and out[3] == [] and arten(out[4]) == [('notiz_weg', NOTIZ_TOT), ('push', NOTIZ_TOT)]
       and out[2][1]['titel'] == 'App meldet sich nicht' and out[4][1]['titel'] == 'App meldet sich wieder', 'TOT nach 25 min einmal, wieder da einmal')
    L0 = lage_aus(None, None, T0)   # Motor nie erreicht: Uhr ab Start, wer vom letzten Stand
    out, _ = lauf([(nach, w(nach - 30, [])), (T0 + 99999, dict(L0))])
    ck(arten(out[1]) == [('notiz', NOTIZ_TOT), ('push', NOTIZ_TOT)], 'Motor nicht erreichbar: TOT (wer vom letzten Stand)')
    out, _ = lauf([(T0 + STAND_MAX_S + TOT_NACH_S + 60, dict(L0))])
    ck(out == [[]], 'nie ein Stand gesehen (wer unbekannt): kein TOT von hier')
    # 8 nie zwei Melder
    for wer in ('rechner', 'unbekannt'):
        out, m = lauf([(nach, w(nach - 30, ['k1'], wer=wer)), (T0 + 99999, dict(L0))])
        ck(out == [[], []] and m['wer'] == wer, 'wer %s: nie eine Meldung, auch kein TOT' % wer)
    out, m = lauf([(nach, w(nach - 30, ['k1'])), (nach + 60, w(nach + 50, ['k1'], wer='rechner'))])
    ck(arten(out[1]) == [('notiz_weg', NOTIZ_BEFUND), ('notiz_weg', NOTIZ_TOT)] and m['flag'] is False, 'Wechsel zu rechner: eigene Benachrichtigungen weg, kein Push')
    # 9 Neustart: Merker aus dem Speicher -> kein Doppel
    out1, m1 = lauf([(nach, w(nach - 30, ['k1']))])
    a, _m = schritt(w(nach + 60, ['k1']), json.loads(json.dumps(m1)), nach + 60)
    ck(a == [], 'Merker ueber den Speicher: nach dem Neustart kein Doppel')
    ck(merk_geladen({'fassung': 'X', 'flag': True}) == merk_leer() and merk_geladen('kaputt') == merk_leer(), 'fremder/kaputter Speicher: leer')
    # 10 Ziele
    ck(ziele_pruefen(['mobile_app_a', 'notify.mobile_app_b', 'tibber', 'mobile_app_a'], {'mobile_app_a', 'mobile_app_b'})[0] == ['mobile_app_a', 'mobile_app_b'], 'Ziele: nur Handys, ohne Doppel')
    ck(ziele_pruefen(['mobile_app_x'], set())[1] and ziele_pruefen(None)[0] == [] and ziele_pruefen('mobile_app_c')[0] == ['mobile_app_c'], 'Ziele: fehlender Dienst gemeldet, leer ok')
    ck(ziele_pruefen(['tibber', 'persistent_notification'], {'tibber', 'persistent_notification'}) == ([], ["kein Handy-Dienst: 'tibber'", "kein Handy-Dienst: 'persistent_notification'"]), 'Ziele: andere notify-Dienste nie')
    mi = dict(merk_leer(), wer='integration', flag=True, notiz='A \u00b7 B', gemeldet={'k1': 'A', 'k2': 'B'}, tot=True)
    w_ = wieder_anlegen(mi, dict(mi), [])
    ck([(x['art'], x['id']) for x in w_] == [('notiz', NOTIZ_BEFUND), ('notiz', NOTIZ_TOT)] and w_[0]['text'] == 'A \u00b7 B' and w_[0]['titel'] == 'Systemcheck: 2 Befunde'
       and not any(x['art'] == 'push' for x in w_), 'nach Start: Benachrichtigungen aus dem Merker neu, ohne Push')
    ck(wieder_anlegen(mi, dict(mi, wer='rechner'), []) == [] and wieder_anlegen(merk_leer(), dict(mi), []) == []
       and wieder_anlegen(mi, dict(mi, flag=False, tot=False), []) == [], 'nach Start: nichts beim Rechner, ohne alten Merker oder wenn der Schritt entwarnt')
    ck([x['id'] for x in wieder_anlegen(mi, dict(mi), [{'art': 'notiz_weg', 'id': NOTIZ_TOT}])] == [NOTIZ_BEFUND], 'nach Start: was der Schritt selbst anfasst, nicht doppelt')
    # 11 Schalter
    globals()['MELDER'] = False
    try:
        out, _ = lauf([(nach, w(nach - 30, ['k1']))])
        ck(out == [[]], 'MELDER False: nie eine Meldung')
    finally:
        globals()['MELDER'] = True
    n_ok, n_f = ok.count(True), ok.count(False)
    print('MELDER SELBSTTEST %d ok / %d FEHL' % (n_ok, n_f))
    return 0 if n_f == 0 else 1


MUTANTEN = [
    ("    if neu.get('wer') != 'integration' or not MELDER:\n        return []", "    if not MELDER:\n        return []", 'nach Start nur integration'),
    ("    if alt.get('flag') and neu.get('flag') and alt.get('notiz') and NOTIZ_BEFUND not in ids:", "    if alt.get('flag') and alt.get('notiz'):", 'nach Start nicht doppelt'),
    ("    if alt.get('tot') and neu.get('tot') and NOTIZ_TOT not in ids:", "    if False:", 'nach Start auch TOT'),
    (" and not ruhe else []", " else []", 'Anlauf'),
    ("t != max([z for z in zul.values() if z <= (_ts(d.get('gerechnet_um')) or 0.0) + 60] or [t])", "t < max(zul.values())", 'NEUSTART_STILL_V1: Uhrsprung verschluckt einen echten Befund'),
    (" and k not in (lage.get('gehalten') or ())", "", 'NEUSTART_STILL_V1: gehaltener Befund neben einem anderen'),
    (" or k in texte}", "}", 'NEUSTART_STILL_V1: noch nicht wieder reif gilt als verschwunden'),
    ("m['flag'] and befunde and not ruhe and", "m['flag'] and befunde and", 'NEUSTART_STILL_V1: die stehende Meldung waechst nach dem Neustart auf dutzende Befunde'),
    ("] if befunde and not ruhe", "] if not ruhe", 'NEUSTART_STILL_V1: gemeldet wird, was schon weg ist'),
    ("    if not ruhe:   # NEUSTART", "    if True:   # NEUSTART", 'NEUSTART_STILL_V1: Bekanntes kommt nach dem Neustart noch einmal'),
    (" and m['tot'] and not frueh:", " and m['tot']:", 'NEUSTART_STILL_V1: meldet sich wieder geht verloren'),
    ("(lage.get('start') or 0) < NEU_FRIST_S   #", "((lage.get('anlauf_bis') or 0) - ANLAUF_S) < NEU_FRIST_S   #", 'NEUSTART_STILL_V1: App startet alle paar Minuten neu, das Handy schweigt'),
    (" and not (still and jetzt - still[0] >= STILL_MAX_S)", "", 'NEUSTART_STILL_V1: staendige Neustarts verstecken einen Befund'),
    ("    ruhe = im_anlauf(lage, jetzt) or frueh", "    ruhe = im_anlauf(lage, jetzt)", 'NEUSTART_STILL_V1: Meldung, bevor die Handys da sind'),
    (" and bis - ANLAUF_S <= alt[1]", "", 'NEUSTART_STILL_V1: langer Stillstand zaehlt als Reihe'),
    (" >= ENTWARNUNG_S and not ruhe:", " >= ENTWARNUNG_S:", 'NEUSTART_STILL_V1: falsches wieder OK gleich nach dem Start'),
    ("0.0 if ohne_werte(lage, jetzt) else lage.get('stand_um')", "lage.get('stand_um')", 'NEUSTART_STILL_V1: ein Waechter ohne Urteil faellt nie auf'),
    ("if d.get('ok') is True else None,\n", "if True else None,\n", 'NEUSTART_STILL_V1: ein Waechter ohne Urteil wartet ewig'),
    ("        m['gemeldet'] = {k: v for k, v in m['gemeldet'].items() if k in reif or k in texte}", "        pass", 'verschwunden darf wieder'),
    ("        if m['flag'] and jetzt - m['ok_seit'] >= ENTWARNUNG_S and not ruhe:", "        if m['flag'] and not ruhe:", 'Entwarnung erst nach 5 min'),
    ("        if m['flag'] and jetzt - m['ok_seit'] >= ENTWARNUNG_S and not ruhe:", "        if jetzt - m['ok_seit'] >= ENTWARNUNG_S and not ruhe:", 'Entwarnung nur nach Meldung'),
    ("    return not frisch(lage, jetzt) and jetzt - bezug > STAND_MAX_S + TOT_NACH_S", "    return not frisch(lage, jetzt) and jetzt - bezug > STAND_MAX_S", 'TOT erst nach 10 min'),
    ("    if tot(lage, jetzt) and not m['tot']:", "    if tot(lage, jetzt):", 'TOT nur einmal'),
    ("    if m['wer'] != 'integration' or not MELDER:", "    if not MELDER:", 'nie zwei Melder'),
    ("    if lage.get('wer') in WER:\n        m['wer'] = lage['wer']", "    if True:\n        m['wer'] = lage.get('wer')", 'wer vom letzten Stand'),
    ("    m['gemeldet'] = {k: str(v) for k, v in g.items() if isinstance(k, str)} if isinstance(g, dict) else {}", "    m['gemeldet'] = {}", 'Merker ueber den Speicher'),
    ("    if befunde or reif or any(k in texte for k in m['gemeldet']):   # ENTW", "    if False:   # ENTW", 'Entwarnung beginnt neu'),
    (" or reif or any(k in texte for k in m['gemeldet']):", " or reif:", 'NEUSTART_STILL_V1: wieder OK, obwohl der Waechter den bekannten Befund noch haelt'),
    ("    if befunde or reif or any(k in texte for k in m['gemeldet']):   # ENTW", "    if befunde:   # ENTW", 'gehaltener Befund: keine Entwarnung und keine zweite Meldung'),
    ("    return [t for t in b if t not in jung], ['Wird", "    return b, ['Wird", 'jeder Aussetzer ist rot'),
    ("[t for t in b if t not in jung], ['Wird", "[], ['Wird", 'reife Befunde sind weg'),
    ("            'jung': _texte(an.get('jung')),", "            'jung': _texte(an.get('befunde')),", 'reife Befunde sind nur gelb'),
    ("    if not im_anlauf(lage, jetzt):\n        return b, h, []", "    if True:\n        return b, h, []", 'NEUSTART_STILL_V1: Neustart loest Meldungen aus'),
    ("    if not im_anlauf(lage, jetzt):\n        return b, h, []", "    if False:\n        return b, h, []", 'NEUSTART_STILL_V1: es erscheint nie'),
    ("if t is not None and t >= ab and texte.get(k)]", "if t is not None and texte.get(k)]", 'NEUSTART_STILL_V1: auch Altes verschwindet'),
    (" or 0 <= jetzt - (lage.get('gut_um') or 0) < 2 * NEU_FRIST_S ", " ", 'NEUSTART_STILL_V1: nur die App neu -> gelb'),
    (" <= jetzt + ANLAUF_S + TAKT_S ", " ", 'NEUSTART_STILL_V1: Uhr geht vor'),
    ("- ANLAUF_S - VORLAUF_S, lage", "- ANLAUF_S, lage", 'NEUSTART_STILL_V1: Herunterfahren zaehlt als alt'),
    ("        if not isinstance(n, str) or not n.startswith(ZIEL_FORM)", "        if not isinstance(n, str)", 'nur Handys'),
    ("    return bool(lage.get('ok')) and s is not None and -60 <= jetzt - s <= STAND_MAX_S", "    return s is not None", 'frisch nur mit ok und Alter'),
]


def mutanten() -> int:
    import os
    import subprocess
    import sys
    import tempfile
    src = open(os.path.abspath(__file__), encoding='ascii').read()
    kopf = src[:src.index('MUTANTEN = [')]
    rot = leben = 0
    for alt, neu, was in MUTANTEN:
        alt, neu = alt.replace('        if befunde:', '    if befunde:'), neu.replace('        if False:', '    if False:')
        if kopf.count(alt) != 1:
            print('  FEHL Mutant nicht eindeutig: %s' % was)
            leben += 1
            continue
        fd, p = tempfile.mkstemp(suffix='.py', prefix='mut_melder_')
        with os.fdopen(fd, 'w', encoding='ascii') as f:
            f.write(src.replace(alt, neu, 1))
        try:
            r = subprocess.run([sys.executable, '-B', p, '--selbsttest'], capture_output=True, text=True, timeout=120)
        finally:
            os.unlink(p)
        b = r.returncode != 0
        print('  %s %s' % ('rot ' if b else 'LEBT', was))
        rot, leben = rot + b, leben + (not b)
    print('MELDER MUTANTEN %d rot / %d leben' % (rot, leben))
    return 0 if leben == 0 else 1


if __name__ == '__main__':
    import sys as _s
    _s.exit(selbsttest() if '--selbsttest' in _s.argv else (mutanten() if '--mutanten' in _s.argv else 2))
