# Schnittstelle Motor V1 (MOTOR_SCHNITTSTELLE_V1, 23./24.11.2026, Bauplan S1; Abschnitt 6 seit MOTOR_V3 29.11.2026, FUEHRT_V1;
# Abschnitt 7 und Feld schutz seit MOTOR_V4 01.12.2026, SCHREIBWEG_V1; Abschnitte 8 und 9 seit MOTOR_V5 01.12.2026, e3212c;
# Abschnitt 10 seit MOTOR_V6 01.12.2026, e3312d, WAECHTER_KANAL_V1; schutz.wp_angehalten und Feld bereich (Abschnitt 7) seit MOTOR_V8
# 03.12.2026, e3412c, WP_ANHALTEN_V1; Abschnitt 11 und Feld stuetze seit MOTOR_V9 03.12.2026, e3512e, STUETZE_V1; Abschnitt 12 und Feld
# geraete seit MOTOR_V13 12./13.12.2026, App 0.15.0, GERAETE_ZUSTAND_V1; profil, folge, meldung je Geraet seit MOTOR_V14 13.12.2026,
# Bau 1b, GERAETE_FOLGE_V1; Abschnitt 13 und Feld schalt_tests seit MOTOR_V32 22.12.2026, App 0.40.0, SCHALT_TEST_V1; Pfad anzeige seit MOTOR_V34 22.12.2026, ANZEIGE_MODELL_V1;
# GET standort nennt seit MOTOR_V35 22.12.2026 auch Kennwerte in Worten, der Entwurf darf kennwerte_geaendert {platz: [kennwert]} tragen, KENNWERT_WEG_V1; dazu uebernommen_um = Zeit der letzten Uebernahme aus uebernommen.json (auch wenn der Entwurf schon so lief), fehlt ohne Uebernahme)

Der Motor ist EIN Prozess auf LXC 107 (`~/motor/motor.py --dienst`, systemd-Dienst `motor.service`). Er liest, plant spaeter und
stellt spaeter; in S1 (Leselauf) startet er nichts und schreibt an kein Geraet und nicht an HA. Seit MOTOR_V3 (Betrieb `fuehrt`)
startet er die Takte selbst statt cron (Abschnitt 6); an Geraete und HA schreibt er weiter nicht (`scharf` bleibt false).

## 1 HTTP (lesen; schreiben nur die drei Pfade von Abschnitt 7)

- Adresse: `http://<LXC 107>:8770` (Port aus `~/motor/motor.json` Schluessel `port`, Vorgabe 8770; Bind `0.0.0.0`).
- Nur LAN: Absender muss loopback oder privat sein (RFC 1918, fd00::/8, fe80::/10), sonst **403** `{"fehler": "nur LAN"}`.
- "Privat" heisst Python `ipaddress.is_private`/loopback/link-local: der geteilte Adressbereich nach RFC 6598 (Mesh, Headscale/Tailscale ohne SNAT) bekommt 403.
- `GET` (und `HEAD`) auf die Pfade unten; `POST` nur auf die drei Pfade von Abschnitt 7 (jeder andere POST-Pfad **404**); alle anderen
  Methoden **405**. Unbekannter Pfad **404** `{"fehler": "unbekannt: <pfad>"}`.
- Antwort immer `application/json; charset=utf-8`, UTF-8, ein Objekt. Zeiten ISO 8601 mit Offset (Ortszeit des Motors),
  Alter in Sekunden (Zahl). Jede Antwort traegt `schnittstelle: 1`, `version` (Fassung motor.py) und `um` (Zeit der Antwort).
- Keine Zugangsdaten, keine Haushaltsdaten ausser Messwerten der Rollen (wie HA selbst).

| Pfad | Inhalt |
|---|---|
| `/api/v1/gesund` | `{ok: true, um, version, schnittstelle}` -- 200, solange der Prozess antwortet (Lebenszeichen, sagt nichts ueber den Inhalt) |
| `/api/v1/zustand` | siehe Abschnitt 2 |
| `/api/v1/takte` | `{um, crontab: {md5, zeilen, gelesen_um, quelle}, takte: [Takt]}` |
| `/api/v1/laeufe?n=N` | `{um, laeufe: [Lauf]}` -- die letzten N Urteile (Vorgabe 100, hoechstens 2000), juengstes zuletzt |
| `/api/v1/alter` | `{um, je_takt: {id: {kurz, letzter_lauf_um, alter_s, quelle}}}` -- letzter belegter Lauf je Takt |
| `/api/v1/mitschnitt` | `{um, aktiv, verbindung, reihen: [Reihe], tage, platz_b, grenze_b, aeltester_tag, fehler}` (ab S2a; vorher `aktiv: false`) |
| `/api/v1/lernen` | Lernzustand (MOTOR_V5, Abschnitt 9) |
| `/api/v1/waechter` | Waechter im Motor, Teil 1: Befunde je Regel und Vergleich mit dem YAML-Waechter (MOTOR_V6, Abschnitt 10) |
| `/api/v1/stuetze` | Stuetze: Verzeichnis der Dateien der Standort-Datei (MOTOR_V9, Abschnitt 11); ohne Standort-Datei 404 |
| `/api/v1/stuetze/datei?pfad=P` | Stuetze: eine gelistete Datei als Bytes (`application/octet-stream`, die einzige Antwort ohne JSON; Abschnitt 11) |
| `/api/v1/schalt_test[?stellweg=S]` | der juengste Schalt-Test je Stellweg, Schritt fuer Schritt (MOTOR_V32, Abschnitt 13) |
| `/api/v1/anzeige` | das Anzeige-Modell ANZEIGE_V1 des Standorts, der gerade gilt, mit Overlay (MOTOR_V34, ANZEIGE_MODELL_V1): `{anzeige, grund}`; vor dem Uebernehmen `anzeige: null` mit Grund, dazu `fehler: true`, wenn es nur gerade nicht zu bilden ist (die Integration behaelt dann das letzte); Schalter `ANZEIGE_APP` aus: 404. ANZEIGE_MODELL_V2 (DASHBOARD_SCHEMA_V1): `dinge[]` kann `art: gezeigt` tragen (Kasten, den der Plan nicht rechnet: `platz: null`, `klasse` quelle/wandler/speicher/verbraucher, `rollen` leer, `grund`; ein Ziel ohne eigenes Ding heisst `gezeigt_<platz>`), am Ding netz `festpreis_ct` (ct/kWh, nur ohne Rolle preis_jetzt), am Hausakku ohne eigene Leistung `netto_w` aus `akku.w_evcc` mit `ableitung: true` |
| `/api/v1/boersenpreis` | der Boersenpreis von heute (MOTOR_V37, BOERSE_ANZEIGE_V1): `{boerse: {jetzt, mittel, von, bis, einheit: "ct/kWh", quelle, stand} \| null, grund}`, netto, ohne Aufschlag, nur Zone DE-LU (das Land prueft, wer fragt); geholt wird erst auf Anfrage, dann hoechstens je Stunde, nach einem Fehlschlag je Minute (Antwort kann 12 s dauern); auch vor dem Uebernehmen; Schalter `BOERSE_ANZEIGE` aus: 404 |
| `/api/v1/pv_prognose?dach1_kwp=10&dach1_neigung_grad=30&dach1_richtung_grad=180` | was die eingegebenen Modulflaechen heute und morgen bringen (MOTOR_V38, PV_VORSCHAU_V1): `{tage: {"2026-12-22": kWh, ...}, quelle, grund}`; bis `dach6_*`, dazu `pv_verlust_pct`, `pv_wr_kw`, je Flaeche `dachN_wr` (Nummer ihres Wechselrichters) und `wrN_kw` (seine Grenze, PV_WR_V1); dieselbe Rechnung wie `sensor.es_pv_ersatz`, schreibt nichts, auch vor dem Uebernehmen; geht etwas nicht: `tage` leer und `grund`; je Neigung/Richtung ein Abruf bei Open-Meteo je Stunde, hoechstens 60 in 10 min; Antwort kann 15 s dauern; Schalter `PV_VORSCHAU` aus: 404 |
| `/api/v1/pv_prognose?quelle=evcc` | was die Solar-Prognose von evcc fuer heute und morgen sagt (MOTOR_V39, PV_EVCC_KURVE_V1): `{tage, quelle: "evcc", grund, heute_rest}`; `heute_rest: true`: evcc nennt heute nur noch den Rest ab jetzt; ohne evcc, ohne Prognose darin oder wenn sie heute nicht deckt: `tage` leer und `grund`; die evcc-Adresse gilt hier gleich nach dem Eintragen, im Plan erst nach dem Neustart der App |

## 2 Zustand (`/api/v1/zustand`, gleicher Inhalt in `~/motor/lauf/zustand.json`, jede Minute neu)

```
schnittstelle 1 . version "MOTOR_V1" . um . pid
betrieb        "leselauf" | "fuehrt" ("fuehrt" nur mit motor.json "betrieb": "fuehrt" UND einer Crontab ohne Zeilen)
scharf         false                 (nach jedem Start false; in S1 immer false)
status         "OK" | "WARNUNG" | "FEHLER" (in zustand.json nach sauberem Stopp "GESTOPPT")
grund          Klartext, ein Satz (bei OK: was er gerade tut)
gestartet_um   . herzschlag_um (letzte Runde der Hauptschleife) . herzschlag_alter_s
neustart       null | {um, grund: "nach Absturz" | "nach Stopp"}
crontab        {md5, zeilen (Takte), gelesen_um, quelle: "crontab -l" | "motor/takte.txt"}
leselauf       {tag, gleich, fehlt, extra, ohne_beleg, offen, quelle: "journal"|"syslog"|"dateien", fremde_starts (Starts von Befehlen, die nicht in dieser Crontab stehen; nur gezaehlt), abweichungen: [Lauf] (heute, hoechstens 20)}
laeuft         true, solange der Prozess laeuft; false nach sauberem Stopp (Start danach: neustart 'nach Stopp', sonst 'nach Absturz')
fehler         [{um, text}] (die letzten 20, aeltestes zuerst)
mitschnitt     wie /api/v1/mitschnitt ohne um (ab S2a)
schutz         (MOTOR_V4, SCHREIBWEG_V1) {not_aus, schluessel, stellwege, nicht_im_not_aus[, fehler]}:
                 not_aus: null | {seit, von, grund[, art nur_zeigen]} (Datei kaputt: seit/von null, grund "Not-Aus-Datei unlesbar", art nur_zeigen -- aktiv, auch die Waermepumpe)
                 schluessel: true, wenn ~/motor/.schluessel in der richtigen Form da ist (der Wert steht nirgends)
                 stellwege: {name: {scharf, seit, von, grund, kanal: {status, stand, betrieb}, test: {bestanden_am, gilt_bis},
                             an_moeglich, an_grund, marker, freigabe, sperre_wirkt, steller (NACH_PLAN_ECHT_V1: niemand = hier stellt nie jemand)}} -- die Stellwege des Katalogs mit Test (stellwege.<n>.test nicht leer),
                             marker: ~/treiber/<name>/SCHARF_OK da; freigabe: die Freigabe des Managers da (hausakku ~/byd_manager/SCHARF_OK,
                             d2 ~/ecoflow_ost_manager/SCHARF_OK, ladeziel ohne eigene: true); sperre_wirkt = marker (ohne Treiber-Marker liest
                             der Manager den Plan ueber den alten Weg -- Not-Aus und "aus" erreichen ihn nicht; platte.py meldet das),
                             kanal aus ~/treiber/<name>/kanal.json, test = der juengste bestandene Test des heutigen Stellers
                 nicht_im_not_aus: die Stellwege der Absicht ohne Treiber (Katalog ohne Test; am Referenzstandort sg_ready, heizkurve) [BEREINIGT_V1]
                 haelt_an: (HAELT_AN_V1) [{name, wort}] -- was der Not-Aus an diesem Standort wirklich anhaelt: Stellwege mit Steller und Treiber-Marker, die nach Plan
                 laufen, nie die Waermepumpe (eigener Knopf); null = Standort nicht lesbar. Die Seite zeigt den Knopf danach und nennt genau diese Worte
                 stellt: (STELLT_ECHT_V1) [{name, wort}] | null -- was die App jetzt in der Hand hat, mit der Waermepumpe, ohne Angehaltenes; null = Standort unlesbar. Das Feld scharf oben bleibt fest false
                 fehler: nur wenn basis/Katalog nicht lesbar ist (dann stellwege leer)
                 selbsttest: (MOTOR_V5) {um, stellwege: {name: {status OK|UNBEKANNT|NICHT PRUEFBAR|NICHT EINGERICHTET, merkmale, grund}}} -- Abschnitt 8
                 nur_zeigen: (Paket 49, NUR_ZEIGEN_V1) true|false -- true: die App rechnet und zeigt, stellt nichts. Fehlt das Feld, kennt der Motor den Bereich nicht
                 bleibt: [Worte] -- was ohne die App weiter schaltet (evcc, Wechselrichter, eigene Automationen); nur bei nur_zeigen gefuellt
                 schaltet: null | [{name, wort}] -- was die App schaltet, sobald sie stellen darf, die Waermepumpe eingeschlossen; null: sie weiss es nach einem Neustart nicht genau
                 wp_angehalten: (MOTOR_V8, WP_ANHALTEN_V1) null | {seit, von, rolle, grund, kaputt} -- ~/motor/wp_anhalten.json (Abschnitt 7);
                             kaputt true: seit/von/rolle null, grund "Waermepumpe angehalten (Datei unlesbar)" -- angehalten (fail-safe)
                 wp_haelt: (WP_STEHT_V1) null | {kann, wie aus|tiefer, warum, steht true|false|null, wartet}: kann die App die Waermepumpe hier anhalten, steht sie; steht false mit warum: was sie gerade hindert; kann false: not_aus mit bereich wp -> 409 {grund};
schalt_tests   (MOTOR_V32, SCHALT_TEST_V1) {stellweg: Test} -- derselbe Inhalt wie `/api/v1/schalt_test`, Abschnitt 13
stuetze        (MOTOR_V9, STUETZE_V1) {an, eintraege, dateien, verweigert, grund, gelistet_um, abrufe} -- Abschnitt 11. an: die Standort-Datei
                 ist da und lesbar (und die letzte Auflistung war kein 503); eintraege: Zahl ihrer Eintraege (je Zustand gelesen); dateien,
                 verweigert, gelistet_um: aus der LETZTEN Auflistung (der Zustand liest keine gelistete Datei; null vor der ersten); abrufe:
                 Abrufe von Dateien seit dem Start; grund: null | "aus: keine Standort-Datei" | "Stuetze: <Grund des 503>". Aendert status nicht.
```

Status: FEHLER = die Hauptschleife steht oder die Crontab ist unlesbar; WARNUNG = Abweichung heute (`fehlt` > 0 oder `extra` > 0),
Neustart nach Absturz in der letzten Stunde (hat er dabei Stellwege aus gesetzt: grund "Motor nach Absturz neu gestartet (HH:MM) -- ..."),
oder Mitschnitt ohne Verbindung > 10 min; sonst OK. `schutz` aendert status und grund nicht (die Anzeige liest schutz).
**Motor tot** erkennt der Leser am fehlenden Antworten (Verbindung abgelehnt / Zeitablauf) bzw. an `herzschlag_alter_s` > 180.

## 3 Takt (`takte[]`)

`{id, plan, befehl, kurz, belege: [{art: "puls"|"log", pfad}], naechster_start}` -- `id` = die ersten 8 Zeichen der md5 von
`plan + " " + befehl` (aendert sich die Zeile, ist es ein neuer Takt). `plan` = die fuenf Felder bzw. `@daily` usw. `kurz` = Anzeige
(Skriptname und Schalter wie `--live`), nie Grundlage einer Entscheidung. `naechster_start` in `~/motor/lauf/takte.json` gilt zum Zeitpunkt des
Schreibens (neu nur bei geaenderter Crontab); aktuell ueber `/api/v1/takte`. Zeitumstellung: cron holt im Fruehjahr nach bzw. laesst im
Herbst aus -- an diesen zwei Tagen sind 'fehlt'/'extra' um 02:xx/03:xx erklaerbar (nicht nachgebaut).

## 4 Lauf (`laeufe[]`, auch Zeile in `~/motor/lauf/leselauf/L_<JJJJMMTT>.jsonl`)

`{t, id, kurz, wuerde: "starten", urteil, quelle, beleg_um}` mit `urteil`:
- `gleich` -- der Motor haette um t gestartet, und cron hat um t gestartet (Beleg da)
- `fehlt` -- der Motor haette gestartet, kein Beleg im Fenster
- `extra` -- cron hat gestartet (Beleg), der Motor haette nicht (`wuerde: null`)
- `ohne_beleg` -- fuer diesen Takt gibt es keine Quelle, die einen Start zeigt (z. B. Log, in das der Job nie schreibt)
- `offen` -- Fenster noch nicht zu (nur in `/laeufe`, nie in der Datei)

Die Quelle waehlt der Motor einmal: journal, sonst syslog-Datei -- je nur, wenn dort binnen 10 min ein Start dieser Crontab steht --, sonst Dateien (bis dahin kein Urteil). Quelle `journal`/`syslog`: die Zeile `CRON[..]: (root) CMD (<befehl>)` -- genau der Start. Quelle `puls`/`log`: die Datei wurde
im Fenster [t, t + Fenster) geschrieben (das Ende des Laufs; ein stilles Log zaehlt nicht).

## 5 Mitschnitt (S2a, Dateien)

`~/motor/lauf/mitschnitt/<JJJJMMTT>/<entity_id>.jsonl` (heute, offen) bzw. `.jsonl.gz` (Vortage). Je Zeile ein Punkt
`{"t": <epoch s, float>, "v": "<Zustand wie HA>", "u": "<Einheit>"|null}`, dazu `"i": 1` fuer den Stand beim (Wieder-)Verbinden
(kein Ereignis in HA, Influx hat dort keinen Punkt). Ein Punkt je Aenderung in HA (Zustand ODER Attribut ODER force_update) --
so schreibt auch die Influx-Anbindung von HA. Leser: `basis/reihen.py` (`punkte()`, `aggregiere()`), nie die Dateien direkt.

`Reihe`: `{rolle, entity_id, takt: "1m"|"15m"|"1h", punkte_heute, letzter_wert, letzte_einheit, letzter_um, alter_s}`.

## 6 Betrieb fuehrt (MOTOR_V3, FUEHRT_V1)

- `~/motor/motor.json` `"betrieb": "fuehrt"`, `"takte_datei": "takte.txt"`: die Takt-Liste steht in `~/motor/takte.txt` (Format der
  Crontab; beim Uebernehmen = die Crontab, Sicherung `~/motor/crontab_vor_<name>.txt`). Neue oder geaenderte Takte: diese Datei
  (der Motor liest sie jede Minute, md5). Die Crontab bleibt ohne Zeilen (nur Kommentar).
- Start wie cron: `/bin/sh -c <Befehl>` im Heimordner, Umgebung HOME, LOGNAME, SHELL=/bin/sh, PATH=/usr/bin:/bin, LANG/LC_* aus
  `/etc/default/locale`, dazu Zeilen NAME=wert der Takt-Liste; `%` wie cron; Ausgabe verworfen; eigene Sitzung. Gestartet wird in der
  Runde der Minute (etwa 2 s nach der vollen Minute). Zeitumstellung wie vixie-cron: Takte mit festen Minuten und Stunden laufen
  je Wanduhr-Minute einmal (im Fruehjahr die uebersprungenen um 03:00), Takte mit * in Minute oder Stunde nach der echten Zeit.
- Urteile (wie Abschnitt 4, Quelle `motor`): `gleich` = gestartet (`beleg_um` = Start); `fehlt` = nicht gestartet, Quelle
  `motor: laeuft noch` (der Lauf davor laeuft noch), `motor: zu spaet` (Runde mehr als 120 s nach der Minute) oder
  `motor: Start scheitert`. `extra` gibt es hier nicht.
- Wechsel cron -> Motor: Minuten bis zum Leeren der Crontab gehoeren cron (Marke `~/motor/lauf/crontab_leer_um.txt` von
  `--uebernehmen`; ohne Marke der Augenblick, in dem der Motor die leere Crontab sieht) -- sie urteilt der Motor wie im Leselauf.
- Zwei Starter nie: hat die Crontab Zeilen, startet der Motor nichts und vergleicht wie im Leselauf (`betrieb` "leselauf", WARNUNG
  "Crontab hat n Zeilen"); ist sie unlesbar, gilt der letzte gelesene Stand, nie gelesen = nichts starten (FEHLER).
- Status zusaetzlich: WARNUNG, wenn ein Takt beim dritten Start in Folge noch laeuft (haengt?) oder heute ein Start zu spaet kam;
  oder ein Start scheiterte; ausgelassene Starts allein warnen nicht. FEHLER, wenn die Takt-Liste unlesbar ist.
- Zustand zusaetzlich `fuehrt`: `{takte_datei, crontab_zeilen, crontab_fehler, laufen, haengt: [kurz], zu_spaet_heute, gescheitert_heute,
  gestartet_seit_start, rc_nicht_0: ["kurz rc n"]}` -- die Tageszahlen in `leselauf` kommen nach einem Neustart aus der Datei, ein
  echter Start seit dem Neustart steht nur in `gestartet_seit_start`.
- Stopp und Neustart des Motors: laufende Takte laufen zu Ende (systemd-Drop-in `/etc/systemd/system/motor.service.d/fuehrt.conf`:
  KillMode=process, Restart=always, RestartSec=10, StartLimitIntervalSec=0); bis zum Neustart startet niemand neue.
- Uebernehmen: `motor.py --uebernehmen <name>` (Crontab sichern -> Takt-Liste, Drop-in, Dienst neu, Crontab leeren in Sekunde 5..40,
  warten bis der Motor fuehrt). Rueckweg: `crontab ~/motor/takte.txt` (die gueltige Liste; die Sicherung
  `crontab_vor_<name>.txt` nur, wenn sie fehlt) -- der Motor sieht die Zeilen und startet ab der naechsten Minute nichts mehr; dann
  motor.json "leselauf" (ein --zurueck).

## 7 Schreibweg (SCHREIBWEG_V1, MOTOR_V4)

Drei POST-Pfade, nur LAN (wie GET, sonst **403**). Jede Anfrage braucht den Kopf `X-Motor-Schluessel` mit dem Inhalt von `~/motor/.schluessel`
(64 Hex-Zeichen; je Anfrage gelesen, verglichen mit `hmac.compare_digest`). Datei fehlt, unlesbar oder falsche Form: **503**
`{"fehler": "kein Schluessel am Motor"}`; Kopf fehlt oder falsch: **401** `{"fehler": "Schluessel falsch"}` (ohne zu sagen, was falsch ist).
`Content-Length` ist Pflicht (**411**), Body hoechstens 4096 Byte (**413**), ein JSON-Objekt (sonst **400**). `von` (Text, 1..60 Zeichen) ist
Pflicht. Antworten tragen `schnittstelle`, `version`, `um`. HAOS haelt denselben Schluessel in `/config/energiesteuerung/.motor_schluessel`
(angelegt von `werkzeug/schluessel_anlegen.py --anlegen`).

| Pfad | Body | Wirkung |
|---|---|---|
| `/api/v1/not_aus` | `{"von": str}` | legt `~/motor/not_aus.json` an (liegt sie schon lesbar: `seit` und `von` bleiben); 200 `{ok: true, not_aus: {seit, von, grund}}` |
| `/api/v1/not_aus` | `{"von": str, "bereich": "wp", "rolle": "Admin"\|"Nutzer"}` | (MOTOR_V8) legt `~/motor/wp_anhalten.json` an (liegt sie schon lesbar: `seit`, `von`, `rolle` bleiben; eine kaputte wird neu geschrieben); 200 `{ok: true, bereich: "wp", wp_angehalten: {...}}`; ohne/andere Rolle 400 |
| `/api/v1/not_aus` | `{"von": str, "bereich": "nur_zeigen"}` | (Paket 49, NUR_ZEIGEN_V1) dieselbe Datei mit `"art": "nur_zeigen"`: das ganze Haus samt Waermepumpe stellt nichts, der Plan rechnet weiter (Auftrag an den Planer). Liegt schon ein gewoehnlicher Not-Aus, wird er ersetzt; umgekehrt bleibt nur_zeigen. Schalt-Test dabei 409 `{ok: false, nur_zeigen: true, grund}` |
| `/api/v1/not_aus_aufheben` | `{"von": str}` | entfernt sie; 200 `{ok: true, not_aus: null}` (auch wenn keine da war) |
| `/api/v1/not_aus_aufheben` | `{"von": str, "bereich": "nur_zeigen"}` | (Paket 49, ABSTURZ_STELLEN_V1) wie ohne `bereich`; lag die Datei mit `"art": "nur_zeigen"` da, gehen auch die Stellwege wieder nach Plan, die der Motor selbst nach Abstuerzen ausgeschaltet hat (dieselben Pruefungen wie `/scharf`; was nicht darf, bleibt aus und steht im Protokoll). Von Hand Ausgeschaltetes bleibt aus. `schutz.schaltet` nennt sie vorher mit |
| `/api/v1/not_aus_aufheben` | `{"von": str, "bereich": "wp"}` | (MOTOR_V8) entfernt `~/motor/wp_anhalten.json` (auch einen Symlink oder Ordner); 200 `{ok: true, bereich: "wp", wp_angehalten: null}` |
| `/api/v1/scharf` | `{"stellweg": name, "scharf": bool, "von": str}` | name muss ein Stellweg des Katalogs mit Test sein (sonst 400). `false` geht immer (Eintrag). `true` nur, wenn der Stellweg nicht in `nicht_scharf` des Standorts steht UND (ein bestandener Stellweg-Test des heutigen Stellers, mtime -300 s .. 30 Tage, liegt ODER der Eintrag ist die Sicherheitspause `Motor nach Absturz ...`) -- dann wird der Eintrag entfernt; sonst **409** `{ok: false, grund}` (Klartext). 200 `{ok: true, stellweg, scharf}` |

Dateien (Eigentuemer motor.py; Leser basis/treiber.py SPERRE_V1 und platte.py; atomar, Modus 644, unter `~/motor/motor.lock`):
- `~/motor/not_aus.json` `{"fassung": "NOT_AUS_V1", "seit": iso, "von": str}` -- liegt sie, ist Not-Aus aktiv; kaputt = aktiv; ein Symlink (auch ein
  toter) gilt als kaputt (bei beiden Dateien).
- Wirkung nur mit Treiber-Marker: liest ein Manager den Plan ohne `~/treiber/<name>/SCHARF_OK` (alter Weg), erreicht ihn die Sperre nicht
  (`schutz.stellwege[n].sperre_wirkt` false; platte.py Befund sperre_wirkungslos).
- `~/motor/scharf.json` `{"fassung": "SCHARF_V1", "stellwege": {name: {"scharf": false, "seit", "von", "grund"}}}` -- fehlt sie: alle scharf;
  ein Stellweg, der fehlt oder `scharf: true` traegt: scharf; kaputt oder falsche Fassung: ALLE aus (ein POST /scharf schreibt sie dann neu, alle
  Stellwege mit Test aus).
- Wirkung: Not-Aus bzw. aus = der Manager stellt seinen Normalzustand (Hausakku frei, Ladeziel bleibt, Delta 2 speichern 800 W); die Absicht wird
  angezeigt, nicht befolgt. Waermepumpe und Heizkurve (ohne Treiber) folgen weiter dem Plan.
- Jede Aenderung eine Zeile in `~/motor/lauf/ereignisse.log`: `<iso> SCHUTZ: not_aus an|aus (von X)` bzw. `scharf <name> an|aus (von X)`
  bzw. (MOTOR_V8) `not_aus wp an (von X, Rolle)` / `not_aus wp aus (von X)`.
- Feld `bereich` (MOTOR_V8, WP_ANHALTEN_V1): nur an den zwei Not-Aus-Pfaden, `"akku"` (= ohne Feld, wie MOTOR_V7) oder `"wp"`; jeder andere Wert und
  `bereich` an `/api/v1/scharf` (ausser `"akku"`): **400**. Es bleibt bei drei Pfaden.
- `~/motor/wp_anhalten.json` `{"fassung": "WP_ANHALTEN_V1", "seit": iso, "von": str, "rolle": "Admin"|"Nutzer"}` -- eine EIGENE Datei (die Akku-Leser
  pruefen in not_aus.json die Fassung NOT_AUS_V1). Liegt sie, ist die Waermepumpe angehalten: der Verteiler (V134) plant sie aus (Freigabe aus,
  Status 'W\u00e4rmepumpe angehalten (seit HH:MM, von Rolle)'); fehlt sie: wie vor e3412c; kaputt, fremde Fassung, Symlink, Ordner, ohne Rolle =
  angehalten (fail-safe). Leser basis/treiber.py wp_anhalten_lesen (Verteiler, platte.py) und motor.py wp_lesen (gleicher Vertrag, sperre_gate W).
  Akkus, Heizkurve und der Akku-Not-Aus bleiben davon unberuehrt; nach einem Absturz aendert der Motor an ihr nichts.
- Neustart nach Absturz (`neustart.grund` "nach Absturz"): Ist seither der ganze Rechner neu gestartet (Stromausfall) oder ist es der erste Absturz binnen
  einer Stunde, geht es nach Plan weiter (`ABSTURZ_WEITER_V1`, Merker `lauf/absturz.json`). Beim zweiten Absturz binnen einer Stunde: jeder Stellweg mit Test, der scharf ist, wird aus mit grund
  `Motor nach Absturz neu gestartet (HH:MM)`, von `Motor`; WARNUNG 1 h. Ein Admin schaltet ihn mit POST /scharf true wieder an (ohne neuen Test).
  Sauberer Stopp und Start aendern nichts.

## 8 Selbsttest gegen Schnittstellen-Brueche (SELBSTTEST_GERAETE_V1, MOTOR_V5)

- Wann: 5 min nach dem Start und taeglich 03:17, in einem eigenen Faden (die Runde wartet nie); `motor.json "selbsttest_geraete": false` schaltet
  ihn ab. Je Stellweg des Katalogs mit Test; der Weg kommt aus `stellwege.<n>.adapter` (nie aus dem Namen):
  - adapter `d2`: Rollen d2.modus, d2.last_w, d2.ladegrenze (basis.anlage.ent). Merkmale: `integration` (Entity-Registry ueber den WebSocket von HA,
    `platform`), `integration_version` (`manifest/get`), je Stellglied `<r>.entity` da|fehlt, `abgabe.einheit`, `ladegrenze.einheit`,
    `modus.optionen` ("alle Woerter da" oder "fehlt: ..." -- die Woerter, die ecoflow_ost_manager.py schreibt: MODES, VERT_AUFTRAG, FAILSAFE).
    Ein Stellglied `unavailable`/`unknown`: NICHT PRUEFBAR.
  - adapter `hausakku` (Hausakku, Ladeziel), GEN24_FELDER_V1 (MOTOR_V7, e3312e): `gen24.felder.batteries`, `gen24.felder.timeofuse` -- die
    Feldnamen-Menge (nie Werte) der zwei Schreib-Schnittstellen `/api/config/batteries` und `/api/config/timeofuse`, sortierte Liste, aus
    `~/motor/lauf/gen24_felder.json`. Die Datei schreibt `gen24_config_poll.py` (V3, taeglich 06:20 unter `~/gen24.lock`, in seiner einen
    Sitzung, nur GET); der Motor fragt den Gen24 dafuer nie. Format `{"fassung": "GEN24_FELDER_V1", "um": ISO mit Zone, "von", "pfade":
    {"batteries"|"timeofuse": {"pfad", "http", "felder": [...]} | {"pfad", "http"?, "fehler"}}}`; Namen rekursiv mit Punkt, Liste `x[]` (Elemente
    `x[].y`, vereinigt), leere Liste `x[leer]` (ihre Elementnamen zaehlen dann auf keiner Seite), Schluessel mit `_` nicht. Datei fehlt,
    unlesbar, aelter als 26 h, Zeitstempel in der Zukunft, ein Teil mit Fehler oder ohne Felder: NICHT PRUEFBAR. Ein Name dazu oder weg:
    UNBEKANNT, Grund `Selbsttest: gen24.felder.<teil> dazu: A, B; weg: C (unbekannt)` (hoechstens 160 Zeichen, der Rest gezaehlt).
    Dazu nur mit Eintrag `motor.json "gen24_version": {"pfad": "/components/readable", "feld": "a.b.c"}` das Firmware-Feld `gen24.firmware`
    (GET am Gen24 ohne Anmeldung, unter `~/gen24.lock`; ein kaputter Eintrag: NICHT PRUEFBAR; wer den Eintrag entfernt, lernt neu).
    Gemessen 01.12.: unter `/components/readable` traegt der Wechselrichter keine Version -- am Referenzstandort kein Eintrag. `motor.py --gen24-felder
    [PFAD]` zeigt dort Kandidaten fuer ein Firmware-Feld (lesend; hat mit der Feldnamen-Datei nichts zu tun).
  - Steller evcc (EVCC_STAND_V1, MOTOR_V12, e5912b; geht dem Adapter vor): GET `/api/state` der evcc an `EVCC_URL` (Umgebung vor `~/.wp_env`;
    URL-Regel, Anfrage, Modusliste und ABBILD aus `basis/treiber_evcc.py`). Merkmale `evcc.version`, `evcc.modi` (gemeinsame Modi der steuerbaren
    Batterien), `evcc.modi.gebraucht` ("alle Modi da" oder "fehlt: <wort> (<kandidaten>)"), `evcc.felder` (welche von batteryMode, battery,
    interval, optimizer, optimizerAutomatic, batteryDischargeControl, version da sind), `evcc.batterie`. Fassung weder in der festen Liste
    `staende.EVCC_GEPRUEFT` (am Pruefstand `ein/claude/treiber_demo.py` bestanden) noch gleich dem gelernten Stand: UNBEKANNT, Grund
    `Selbsttest: evcc <fassung> nicht geprueft`; ein Feld fehlt, ein Wort ohne Modus: UNBEKANNT; beim gelernten Stand jede Abweichung. Eine
    Fassung der Liste braucht keinen gelernten Stand. `batteryModeExternal` zaehlt nie (fehlt nach jedem evcc-Start, gemessen 11.12.).
    Keine Adresse, nicht erreichbar, HTTP != 200, kein JSON, keine steuerbare Batterie: NICHT PRUEFBAR. VOLLSTAENDIG_V1: fehlt version, battery
    (mit Geraeten), batteryMode oder interval, ist die Antwort unvollstaendig (evcc startet) -> NICHT PRUEFBAR, auch bei unbekannter Fassung. `schutz.selbsttest`
    zeigt die evcc-Listen als Text.
  - GERAETE_APP_V1 (MOTOR_V12): `motor.json "selbsttest_nur_gelernte": true` (setzt die App ab APP_START_V15 zusammen mit selbsttest_geraete, wenn im
    Konfigurationsordner eine staende.json liegt): ein Stellweg ohne gelernten Stand, d2 ohne `ecoflow_ost_manager.py` im Steller-Heim und ein
    Gen24-Stellweg ohne `~/motor/lauf/gen24_felder.json` sind NICHT EINGERICHTET (still) statt NICHT PRUEFBAR. Die Woerter des Managers liest der
    Motor im Steller-Heim (Rechner: HOME; App: Kettenheim, nie einem Verweis folgend).
- `~/motor/staende.json` (STAENDE_V1) `{"fassung": "STAENDE_V1", "um", "stellwege": {name: {merkmal: wert}}}` -- angelegt mit `motor.py --staende-lernen`
  (letzte Zeile `STAENDE OK (n von m gelernt)`, NICHT EINGERICHTETE Merkmale zaehlen nicht als Fehler). Ein Wert darf eine Namensliste sein
  (GEN24_FELDER_V1); `schutz.selbsttest` zeigt sie als `"<n> Felder"`, `selbsttest.json` und staende.json tragen die ganze Liste.
- UNBEKANNT (ein gelerntes Merkmal anders oder fehlt, oder eine Optionsliste ohne gebrauchtes Wort): der Stellweg geht in scharf.json aus, grund
  `Selbsttest: <merkmal> <alt> -> <neu> (unbekannt)`, von `Motor` (nur, wenn er scharf ist), WARNUNG. Wieder an (POST /scharf true): nur mit einem
  bestandenen Stellweg-Test, der juenger ist als das Abschalten; dann gelten die gemessenen Werte (staende.json, Zeile `SCHUTZ: staende <n>
  uebernommen (...)`). NICHT PRUEFBAR (Netz, HA, Gen24, nicht gelernt) schaltet nie ab; dreimal in Folge WARNUNG mit Grund. NICHT EINGERICHTET
  (eine Messung, die an diesem Standort nicht eingerichtet ist; seit GEN24_FELDER_V1 wirft das kein Adapter) ist still: kein Abschalten, keine WARNUNG.
- Das letzte Ergebnis steht in `~/motor/lauf/selbsttest.json` und in `schutz.selbsttest`. platte.py nennt die Stellwege im Attribut `sperre.selbsttest`.

## 9 Lernzustand (LERNZUSTAND_V1, MOTOR_V5)

`GET /api/v1/lernen` -> `{schnittstelle, version, um, status OK|FEHLER, grund, lerner: [{name, status OK|LERNT|AUS|FEHLER, text, n, n_min, quelle,
stand}], lauf}` aus `~/modell/parameter.json` (Feld parameter: status beginnt mit OK -> OK; "ZU WENIG: x gueltige Faelle (mind. y)" -> LERNT mit n=x,
n_min=y; AUS -> AUS; sonst FEHLER) und `~/lernen/status.txt` (lauf = letzte Zeile). Liest nur; fehlt eine Datei: status FEHLER mit Grund.
Dazu (LERNKARTE_V1, basis/lernkarte.py): `stand`, `karten: [{id verbrauch|geraete|sonne|akku|wp|puffer|haus, ...}]` (Felder im Kopf der Datei),
`ohne_lernen: {hohe_last, urlaub}`, `ausnahmen: {tage, geraete}`, `ausnehmen` (true: der POST geht).

`POST /api/v1/lernen` `{"art": "tag"|"geraet", "name": "JJJJ-MM-TT"|Name, "an": bool, "von": str}` (Schluessel wie Abschnitt 7) nimmt einen vergangenen
Tag (bis 60 Tage) oder ein gelerntes Geraet vom Lernen aus (`an: true`) oder nimmt das zurueck. 200 `{ok: true, ausnahmen}`, 400 mit `grund`, 409 ohne
Planer. Schreibt nur `<Steller-Heim>/verteiler/lern_ausnahmen.json` (LERN_AUSNAHME_V1); Leser zeitreihe.py und modell.py. Messungen bleiben erhalten.
Wirkt: Tag im Verbrauch beim naechsten Lauf der Zeitreihe, alles andere mit dem naechsten Lauf von modell (die App stoesst ihn an). Schalter LERNEN_POST.

## 10 Waechter im Motor, Teil 1 (WAECHTER_KANAL_V1, MOTOR_V6; waechter.py WAECHTER_V1)

- Wer rechnet: `~/motor/waechter.py --cron`, ein eigener Takt der Takt-Liste (`1-59/5`, eine Minute nach dem YAML-Takt; `timeout 240`; eigener
  Prozess: ein Fehler dort stoert den Motor nicht). Er liest alle Zustaende (ein `GET /api/states`, Zugang wie die anderen Skripte ueber
  `basis.zugang`/`basis.ha`, Zeitgrenze 20 s), rechnet die portierten Befund-Regeln des YAML-Waechters (systemcheck.yaml, Gruppe A) und
  vergleicht sie mit dem Attribut `befunde` des Systemcheck-Sensors. Teil 1 meldet nichts und schreibt nichts an HA oder an Geraete.
- Namen: Katalog-Schluessel ueber `basis.anlage` (Rollen, eigen, ableitung); was der Katalog nicht kennt, steht in der Standort-Tabelle
  `~/motor/waechter_namen.json` (`fassung` WAECHTER_NAMEN_V1, `namen`, `listen`, `texte`; Standort-Datei, nie im Repository). Fehlt ein Name
  oder eine Rolle: die Regel ist `nicht_pruefbar` mit Grund (nicht da, nie tot).
- Datei `~/motor/lauf/waechter.json` (ASCII, atomar), `GET /api/v1/waechter` reicht sie durch:
  `{schnittstelle, version, um` (des Motors)`, fassung "WAECHTER_V1", gerechnet_um, alter_s, erster_lauf, laeufe, meldet: false, ok, grund,
  hinweise: [..], yaml: {lesbar, version, stand, alter_s, grund}, zustaende, dauer_s, zahlen: {regeln, befund, ohne_befund, nicht_pruefbar,
  gleich, anders, anders_stehend, offen, nicht_portiert, yaml_befunde, yaml_ohne_regel, yaml_mehrdeutig}, regeln: {schluessel: {gruppe "A",
  befund ja|nein|nicht_pruefbar, grund, texte: [..], yaml: [..], vergleich gleich|anders|offen, anders_folge}}, nicht_portiert: {schluessel:
  {gruppe B|C, grund, yaml: [..]}}, yaml_ohne_regel: [..], yaml_mehrdeutig: [..]}`.
  - `texte`/`yaml`: Klartext wie im Systemcheck-Sensor (Wortliste, mit Entity-Namen und Messwerten des Haushalts -- nur LAN, wie HA selbst).
  - `vergleich`: gleich = dieselben Texte (Ziffern als #) wie das YAML; offen = nicht pruefbar oder YAML nicht lesbar (fehlt, `stand` aelter als
    15 min); `anders_folge` = so viele Laeufe in Folge anders (aus der Vordatei); `anders_stehend` zaehlt Regeln mit Folge >= 2.
  - `ok false`: HA nicht lesbar (Grund mit Fehlerart, ohne Adresse).
- Antwort ohne brauchbare Datei: 200 mit `ok: false` und `grund` (noch kein Lauf / nicht lesbar / unbekannte Form / ohne Zeitstempel / ueber 2 MiB);
  `gerechnet_um` aelter als 900 s: `ok: false`, `grund` "Waechter steht ...", `alter_s`, `gerechnet_um` (ohne Inhalt).
- Nachlauf von ein: `waechter.py --nachlauf MIN` -> `NACHLAUF ANDERS a (stehend s) GLEICH g OFFEN o von n Regeln ...`, rc 0 erst nach MIN Minuten
  Laufzeit, frischer Datei (<= 12 min), ok und `anders_stehend` 0.

## 11 Stuetze (STUETZE_V1, MOTOR_V9): lesend Dateien des Standorts fuer die App des Nutzers

Zweck: die App des Nutzers rechnet am Referenzstandort den Plan im Schatten mit (Vertrag S9 Teil 1b). Der Code der Planungs-Skripte und ihre
Eingangsdateien kommen zur Laufzeit von hier ("Stuetze"), nicht aus dem Repository. Der Motor ist dabei allgemein: welche Dateien, steht nur in
der Standort-Datei; er loest pfad/glob auf und laesst durch, was die festen Verbote uebersteht. Nur GET/HEAD; es bleibt bei den drei
Schreibpfaden von Abschnitt 7 (POST auf die Stuetze 404, andere Methoden 405).

- Standort-Datei `~/motor/stuetze.json` (nie im Repository; nur `werkzeug/stuetze_bilden.py` schreibt sie, abgeleitet aus dem Code):
  `{"fassung": "STUETZE_V1", "eintraege": [{"pfad": "<relativ zu HOME>" | "glob": "<Muster>", "art": "code|wert|saat|marke"[, "ende_zeilen": n]
  [, "letzte": n]}]}`. `ende_zeilen` (0..100000, nicht an einer Marke): ausgeliefert werden die erste Zeile (Kopf) und die letzten n Zeilen
  (eine Datei mit hoechstens n+1 Zeilen ganz). `letzte` (1..400, nur mit glob): von den Treffern die n nach Namen letzten. `marke`: nur die
  Existenz (0 Byte). Andere Schluessel, beide oder keins von pfad/glob, unbekannte Art: die Datei gilt als kaputt.
  Fehlt sie: **404** `{"fehler": "keine Stuetze"}` (an jedem anderen Standort und in der App ist der Weg aus). Kaputt / fremde Fassung / kein
  Objekt / groesser als 256 KiB: **503** `{"fehler": "Stuetze: <Grund>"}` (nie 404, nie leer), Zustand `stuetze.grund`, einmal in `fehler`.
- `GET /api/v1/stuetze` -> 200 `{schnittstelle, version, um, fassung "STUETZE_V1", stand (= um, Zeit der Auflistung), dateien: [{pfad, art, bytes,
  md5, mtime}], verweigert}`. `md5`/`bytes` = des AUSGELIEFERTEN Inhalts in diesem Augenblick (bei ende_zeilen der gekuerzte), `mtime` = Aenderung
  der Datei (ganze Sekunden, fuer die Reihenfolge von Plaenen nach mtime). Eine Datei der Liste, die es gerade nicht gibt, steht nicht in
  `dateien` (die App loescht ihre Kopie einer wert-/marke-Datei). `verweigert`: so viele Treffer hielten die Verbote auf (nicht gelistet).
- `GET /api/v1/stuetze/datei?pfad=<pfad>` (genau ein Parameter pfad, sonst **400**) -> 200, Koerper = Bytes, `Content-Type:
  application/octet-stream`, `X-Stuetze-MD5` = md5 des GESENDETEN Inhalts (ein Log kann seit dem Verzeichnis gewachsen sein: dann ist er anders
  als im Verzeichnis, die App holt neu), `Cache-Control: no-store`. Nur ein Pfad, den das Verzeichnis in diesem Augenblick listet (der Motor
  haelt die Auflistung hoechstens 5 s fuer dieselbe Standort-Datei, Bytes gleich; die Datei selbst liest jeder Abruf neu mit allen Verboten),
  sonst **404** `{"fehler": "nicht gelistet"}`; Standort-Datei fehlt/kaputt wie oben 404/503.
- Feste Verbote (fail closed, im Code, nicht abschaltbar), je am genannten UND am aufgeloesten Pfad: nur regulaere Dateien unter HOME nach
  realpath (kein Symlink hinaus, keine FIFO, kein Ordner); rennfest geoeffnet: Glied fuer Glied ab HOME mit O_NOFOLLOW (ein inzwischen gegen
  einen Symlink getauschter Ordner scheitert), danach muss /proc/self/fd/N genau der erwartete Pfad sein -- sonst verweigert (Verzeichnis und
  Abruf); kein absoluter Pfad, kein `.`/`..`/leerer Teil, kein `**`; keine Punkt-Datei und kein Punkt-Ordner; kein Name mit
  `token|secret|passw|cred|schluessel|key` (Gross/klein egal); nie ein Glied, das mit `SCHARF_OK` oder `Z4_OK` beginnt (Marker der Stellwege);
  nie `motor/not_aus.json`, `motor/scharf.json`, `motor/staende.json`, `motor/motor.json`, `motor/stuetze.json` (`motor/wp_anhalten.json` ja);
  die Namensmuster, mit denen ein/ein.py Dateien vom Spiegel ausschliesst (`SPIEGEL_NEIN`: wp/, archiv/, influx*/, haos_out/, __pycache__/,
  node_modules/, .log, .gz, .tgz, .pkl, .sqlite, .db, .bak*, .bak_, .vor_) -- ausser `.csv` (Logs der Manager sind Eingaenge des Plans); ein Inhalt,
  der das Muster `GEHEIM` von ein/ein.py trifft (Schluessel, Token, private Schluessel), wird nicht ausgeliefert und nicht gelistet. Jeder
  aufgehaltene Treffer zaehlt in `verweigert`.
- Grenzen: 5 MB je ausgelieferter Datei, 40 MB zusammen, 400 Dateien -- darueber **503** mit Grund (nie still gekuerzt).
- Gruende (503, Zustand `stuetze.grund`, Eintraege in `fehler`) tragen nie einen Pfad oder Dateinamen des Standorts: nur Klasse, Zahl und die
  Nummer des Eintrags ("Stuetze: Eintrag 2: Datei groesser als 5 MB", "Stuetze: Standort-Datei unlesbar"). Eine unerwartete Ausnahme ist 503
  "Stuetze: interner Fehler (<Art>)", nie HTTP 500. Dateinamen stehen nur im Verzeichnis selbst.
- Arten in der App: `code` (Kettencode, bei jeder Aenderung des md5 neu geholt), `wert` (Eingang eines fremden Jobs, vor jedem Lauf frisch),
  `saat` (eigener Zustand des Planers, nur einmal geholt), `marke` (Existenz wie wert). `code_md5` der App (KETTE_SCHATTEN_V1) und der Vergleich
  (werkzeug/s9_vergleich.py V2) rechnen gleich: md5 ueber `'\n'.join(sorted('<pfad>:<md5>'))` aller code-Dateien des Verzeichnisses (UTF-8, ohne
  Zeilenende am Schluss).
- Werkzeug: `motor.py --stuetze [--warte S]` fragt den laufenden Motor (127.0.0.1) bis er DIESE Fassung meldet und die Stuetze mit Dateien und 0
  verweigert liefert; letzte Zeile `STUETZE OK ...` / `STUETZE FEHL ...`. Rueckweg: `stuetze_bilden.py --weg` (Datei weg = Weg aus); ein Motor vor
  MOTOR_V9 liest die Datei nicht.

## 12 Geraete (GERAETE_ZUSTAND_V1, GERAETE_SCHARF_V1, MOTOR_V13; Vertrag ein/claude/GERAET_V1.md par. 4-6)

Geraete = Dinge des Standorts mit Block `geraet` (anlage.json `dinge[]`), gelesen ueber `basis/geraete_tabelle.py` (GERAETE_TABELLE_V1) mit
basis.anlage als Gegenprobe des Stellers. Stellweg je Geraet: `geraet.stellweg` (Katalog, z. B. `heizkurve`) oder `ding_<id>`. Ohne Geraete am
Standort gibt es das Feld nicht, und Zustand, Schutz und Schreibweg sind byte-gleich MOTOR_V12. Schalter `GERAETE_ZUSTAND` in motor.py.

- Zustand: Feld `geraete` `{<stellweg>: {id, name, status, wort, grund, stufe, steller, scharf, stellt_hier, zeuge, stand, alter_s, basis}}` je Geraet
  mit Steller `ha_profil` (die anderen stellt Home Assistant -- kein Eintrag; ohne solche Geraete kein Feld). Sperrt der Standort ein solches
  Geraet (Befund), steht es mit `wort` Fehler und dem Grund da. Quelle: der Kanal `<Steller-Heim>/treiber/<stellweg>/kanal.json` (MOTOR_STELLER_HOME; App: das Kettenheim), den
  `basis/treiber_geraet.py` je Lauf schreibt (nie einem Verweis folgend gelesen). `status`, `grund`, `stufe`, `zeuge` (Objekt, z. B. `{gleich,
  seit}`), `stand` aus dem Kanal; `alter_s` = jetzt - `stand`. `wort` (Anzeige, GERAET_V1 par. 5): `Fehler`, wenn der Kanal fehlt, kaputt,
  aelter als 300 s ist oder sein Status mit FEHLER beginnt; sonst das Feld `wort` des Kanals, wenn es eines von `l\u00e4uft`, `wartet auf Sonne`,
  `gesperrt`, `aus`, `Fehler` ist; sonst `l\u00e4uft` bei Stufe > 0, sonst `aus`. `steller` und `name` aus dem Standort. `scharf` = der
  Umschalter in `~/motor/scharf.json` (siehe unten). `stellt_hier` (wie STELLER_AUSSEN_V1 -- die Schutz-Automation der Integration stellt nur
  Werte zurueck, die von uns stammen): `{entity: wert}` unserer Nicht-Normal-Werte aus dem Kanal (Feld `stellt_hier` von TREIBER_GERAET_V1),
  aus dem LETZTEN Kanal, auch ohne Treiber-Marker (RUECKZUG_V1) und unabhaengig von seinem Alter (STELLT_HIER_ALT_V1, Zweitpruefung N2) --
  das Alter steht in `alter_s`; `{}` nur, wenn der Kanal es leer sagt, kein Objekt traegt, fehlt oder das Geraet vom Standort gesperrt ist.
  Die Integration stellt je Geraet zurueck, wenn `alter_s` > 600 s und `stellt_hier` nicht leer ist (der Treiber laeuft nicht, der Motor lebt).
  `basis` (BASIS_ZUSTAND_V1, fuer den Schutz "Motor schweigt -> Normalzustand" der Integration): nur bei Geraeten der Art `zahl` (Heizkurve) eine
  Zahl -- das Feld `basis` des Kanals (`{entity: zahl}` von TREIBER_GERAET_V1, oder eine Zahl), sonst `basis` aus `~/treiber/<stellweg>/basis.json`
  (Ablage des Treibers, nie einem Verweis folgend); unbekannt, Schalter oder vom Standort gesperrtes Geraet: `null`.
  Auch `basis` gilt unabhaengig vom Alter des Kanals.
  GERAETE_FOLGE_V1 (MOTOR_V14, Vertrag WP_GERAET.md par. 4; Schalter `GERAETE_FOLGE`): dazu `profil` (Name des Profils aus `geraet.schalten.profil`,
  z. B. `stiebel_wpm_sg4`; `null` ohne Profil), `folge` (`{art, schritt}` aus dem Feld `folge` des Kanals -- Art `ein|aus|halten_ein|halten_aus|c`,
  Schritt eine ganze Zahl, sonst je `null`; `null`, wenn keine Folge laeuft oder der Kanal fehlt) und `meldung` (`{text, um}` aus dem Feld `meldung`
  des Kanals: der Text der letzten Meldung des Treibers -- statt `persistent_notification`, die nie durch das Schreibtor geht --, hoechstens 500
  Zeichen; `um` wie der Kanal sie schreibt (Feld `um`, sonst `zeit`); `null` ohne). Der Waechter (WAECHTER_V7) macht aus jeder neuen Meldung (neue
  Zeit) genau einen Befund.
  PROFIL_SCHUTZ_FELDER_V1 (fuer den Schutz ohne App der Integration 1.10.0, WP_GERAET par. 6): dazu `ha_regel` (die Automationen des Geraets,
  Liste) und `platzhalter` (`{"$kontakt": entity, "$rolle:<schluessel>": entity, ...}` -- jeder Platzhalter des Katalog-Profils ausser `$fremd_aus`,
  aufgeloest wie `basis.anlage.profil`; `{}` ohne Profil; `null`, wenn einer nicht aufloesbar ist oder das Geraet gesperrt ist). Die Integration
  loest damit `halten.aus` aus ihrem eigenen Katalog auf.
- Schreibtor (RUECKZUG_V1/V2): ohne scharf nur der Rueckzug -- `turn_off` (normal aus) bzw. `set_value` auf den Normalwert; bei normal `basis`
  nur auf einen Wert, der gleich `basis.json` ist UND den das Tor selbst vor einem scharfen `set_value` gemerkt hat (7 Tage, hoechstens 20, Datei
  im Ordner des Tors); hoechstens 3 Rueckzuege einer Zahl je Stunde und Stellglied. SCHREIBTOR_V6 (PROFIL_TOR_V1): ein Geraet mit Profil hat die
  Glieder der Profil-Schritte (Dienste und Werte genau wie im Profil, `$fremd_aus` nur AUS, `persistent_notification` nie); ohne scharf
  (RUECKZUG_PROFIL_V1) nur `turn_off`, `set_value`/`select_option` auf einen Ruhe-Wert (Werte der Folgen aus/halten.aus) und `counter.increment` an
  den Zaehlern des Profils bzw. an `ziel.e.zaehler_heartbeat` (Zweig C), je hoechstens 3 je Stunde; nie `turn_on`, nie ein Lauf-Wert.
- `POST /api/v1/scharf` nimmt zusaetzlich die Stellwege der Geraete mit Steller `ha_profil` an (sonst 400 wie bisher). `true` nur mit bestandenem
  Stellweg-Test des heutigen Stellers (`~/einrichtung/stellweg_test/*.json` Fassung STELLWEG_TEST_V1, steller `ha_profil`; Werkzeug
  `werkzeug/stellweg_test_ha.py`) und ohne `nicht_scharf` -- dieselbe Regel `an_pruefen` wie jeder Stellweg mit Test (409 sonst). In der App
  ist HOME `/data`; den Bericht uebernimmt start.py (GERAETE_TEST_KONFIG_V1) je Minute aus `<Konfigurationsordner>/stellweg_test/`.
  GERAETE_SCHARF_V1: fuer ein Geraet heisst "an" ein Eintrag `{"scharf": true, "seit", "von", "grund": "von Hand an"}` in scharf.json (nie
  "fehlt = scharf" wie bei den Akku-Stellwegen); ohne Eintrag ist ein Geraet aus. `false` schreibt `scharf: false`. Die Absturz-Regel schaltet nur
  Geraete mit Eintrag true aus; ein Admin schaltet sie danach mit POST true wieder an (ohne neuen Test, wie bei jedem Stellweg).
- `schutz.stellwege` traegt die Geraete-Stellwege mit Steller `ha_profil` wie jeden Stellweg mit Test (`scharf` nach GERAETE_SCHARF_V1, `test`,
  `an_moeglich`, `kanal`, `marker`); ein Geraet hat keine eigene Freigabe: `freigabe` true, `stellt_hier` = `marker`.
- Leser des Felds: die Integration (Sensor je Geraet `sensor.energiesteuerung_geraet_<id>`, Schutz-Automation "Motor schweigt"), der Waechter
  (`motor/waechter.py` Regel `geraet_zeuge`, liest den Kanal selbst).

## 13 Schalt-Test ansehen (SCHALT_TEST_V1, MOTOR_V32)

`GET /api/v1/schalt_test` -> `{um, tests: {<stellweg>: Test}}`, nur lesend, ohne Schluessel; `?stellweg=S` nur einer (unbekannt: `tests` leer).
Schalter `SCHALT_TEST = False` in motor.py: Pfad 404, Feld `schalt_tests` fehlt (wie MOTOR_V31).

```
stellweg, name  Kennung; Name des Geraets oder Stellwegs
phase       laeuft | bestanden | fehl | keiner
start, stand  ISO: Beginn; letzte Aenderung (bei einem beendeten Test sein Ende)
schritte    [{text, stand: offen|laeuft|ok|fehler|uebersprungen|entfallen, um}] -- der Text nennt den Wert, sobald er da ist
grund       bei fehl: der Text des roten Schritts (scheitert danach noch das Zurueckstellen: beide); grund_roh: die letzte Zeile des Werkzeugs
kein_test   true: es wurde nichts geprueft (HA nicht erreichbar, Bedingung fehlt) -- kein Fehlschlag des Geraets
von         wer ihn gestartet hat; gilt_bis: ISO oder null
selbst      true: die App faehrt diesen Test von allein (hausakku, d2, ladeziel mit Steller eigen)
```

Quelle: das Protokoll des Tests (`basis/schalt_anzeige.py`): `ANZEIGE {json}`-Zeilen der Werkzeuge bzw. bei den eigenen Tests die SCHRITT-Zeilen
in `<Kettenheim>/einrichtung/stellweg_test_<stellweg>.log`. Der Motor schreibt dafuer nichts. Leser: die Integration (Konfigurieren, Sensor
`Schalt-Test`).

POST `/api/v1/stellweg_test` `{stellweg, von?, echt?, trotz?, vorschau?}` (ECHT_TEST_V1, Paket 49; mit Schluessel):

- ohne `echt`: der stille Test (Knopf und Rueckmeldung, nichts wird dauerhaft geschaltet), mit dem Vorbehalt, dass der erste echte Start aussteht.
- `echt: true`: schaltet das Geraet echt und misst die Wirkung; eine Waermepumpe laeuft ueber ihre Mindestlaufzeit.
- Stirbt der Test mitten im Lauf oder kommt das Zurueckstellen nicht an (RUECKSTELL_V1), startet der Motor `<Werkzeug> --zurueck <Sicherung> --ausfuehren`
  je Minute, bis es bestaetigt ist (rc 0 steht wieder, 2 nicht bestaetigt, 3 Mindestlauf oder Pause laeuft noch oder die Uhr geht nach, 4 endgueltig
  aufgegeben: WARNUNG; jeder andere rc wird wiederholt, nach 24 h ist Schluss: WARNUNG). So lange 409 fuer
  einen neuen Test, fuers Einschalten, Aendern und Entfernen dieses Geraets.
- `trotz: true` (nur mit `echt`): eine Regel des Hauses gilt fuer diesen einen Lauf nicht; der Geraeteschutz bleibt.
- `vorschau: true`: startet nichts, `{ok, vorschau: {geht, was, dauer_min, grund, ab, trotz}}` -- was passieren wuerde, oder warum es jetzt nicht geht und ab wann.
