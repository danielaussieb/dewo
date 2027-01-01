# ---------------- V163 (23.12.2026, doku BAU_2026-12-88 Teil A): STROMHEIZUNG_PLAN_V1 -- Infrarot, Nachtspeicher und Klimageraet im Plan ----------------
# Ein Geraet mit Block waerme (Vorlagen nachtspeicher, stromheizung_raum, stromheizung_thermostat) bekommt sein Wort aus basis/stromheizung.py. Vor der Optimierung
#   (stromheizung_einplanen, main) rechnet ein Vorlauf plane() ohne diese Geraete Ueberschuss und Preis; daraus waehlt jedes Geraet seine Viertel, und seine Last steht
#   in E['zusatz_last'] -- Akku, Auto und Haushaltsgeraete planen damit. Dazu kommt sie nur, wenn die Grundlast das Geraet abzieht (gemessen oder am Schalter
#   erkennbar), sonst steckt sie im gelernten Hausverbrauch. Stellt die App das Geraet nicht, traegt die Last, was es von selbst tut. Ohne Wetter oder bei
#   einem Fehler: Stellweg FEHLER, der Treiber haelt den Grundzustand (Nachtspeicher an, Raum auf Soll). Ohne solches Geraet Byte fuer Byte wie V162.
#   Rueckweg: sed -i 's/^_GT_STROMHEIZUNG = True/_GT_STROMHEIZUNG = False/' in diesem Teil.
# ---------------- GELERNT_VOR_SCHAETZUNG_V1 (22.12.2026, doku BAU_2026-12-70; Nutzer: 'wird die Energie noch gelernt oder nicht?') ----------------
# Ein Geraet einmal ohne Anmeldung im Popup (Miele meldet sich selbst an, Knopf) plant mit der gelernten Energie und Dauer (a['geraete'][Name], vt_05: aus den
#   Laeufen am Zwischenstecker), nicht mehr mit der Schaetzung aus dem Assistenten (ziel.kwh, ziel.dauer_min). Ohne gelerntes Programm gilt die Schaetzung.
#   Der Name ist ziel.profil, sonst der Name des Geraets. Rueckweg: sed -i 's/^_GT_GELERNT = True/_GT_GELERNT = False/' in diesem Teil.
# FRIST_FELD_V1: liest das Geraet 'fertig bis' aus einem Feld in HA und hat keinen Anmelde-Schalter, plant auch der Plan mit dem Feld (wie der Treiber).
#   Mit Anmelde-Schalter gilt das Feld nur, wenn er an ist und das Datum noch kommt, sonst die feste Uhrzeit. Rueckweg: _GT_FRIST_FELD = False.
# ---------------- V153 (21.12.2026, HAUSHALT_POPUP_V1, doku BAU_2026-12-70): POPUP_PLAN_V1 ----------------
# Ein Geraet einmal (start_planen/fernstart) mit ziel.profil (Name des Profils im bekannten Geraete-Popup, z. B. 'Geschirrspueler'; ohne profil, aber mit
#   ziel.anmeldung_helfer -- der Anmelde-Schalter des Popups, gewaehlt im Assistenten -- gilt der Name des Geraets als Profil) nimmt seinen Start
#   aus der Empfehlung des Popups: ist es dort angemeldet (a['geraete'][profil] mit angemeldet True, vt_05 ger_eine im Fenster der Anmeldung, schon
#   gemeinsam mit den anderen Angemeldeten gerechnet), so plant vt_09 'aus' bis zu diesem Start und 'gern' fuer den Lauf (zusatz start/ende/kosten_eur
#   aus der Empfehlung) -- eine Wahrheit fuer Popup und Geraet. Ohne Start im Fenster (Fenster zu kurz): 'gern' ab jetzt. Die PV des Laufs geht vom
#   Ueberschuss ab, bevor die anderen Geraete (TEILEN_V1) waehlen. Ohne ziel.profil oder ohne Anmeldung im Popup wie V152 (Motor-Anmeldung, eigene Suche).
#   Rueckweg: sed -i 's/^_GT_POPUP = True/_GT_POPUP = False/' verteiler_teile/v153/vt_09_geraete.py (dann wie V152).
# ---------------- V151 (20.12.2026, HAUSHALT_START_V1, doku BAU_2026-12-70): FERNSTART_PLAN_V1 + TEILEN_V1 ----------------
# FERNSTART_PLAN_V1: ein Geraet mit ziel.modus fernstart (Start-Knopf in HA, Treiber FERNSTART_V1) plant genau wie start_planen (Zeilen aus/gern,
#   zusatz start/ende/kosten_eur). TEILEN_V1: die angemeldeten Geraete (start_planen und fernstart) werden zusammen geplant -- das groesste (ziel.kwh)
#   zuerst, sein Lauf geht vom PV-Ueberschuss ab, bevor das naechste waehlt (wie V4 der alten Anmeldung); vorher nahmen zwei Geraete denselben Mittag.
#   Mit hoechstens einer Anmeldung Byte fuer Byte wie V150. Schalter _GT_TEILEN, Liste _GT_EINMAL_MODI.
# ---------------- V147 (19.12.2026, Thread C nach 20d, Nutzer 19.12. 15:24/15:25): FRIST_V1 -- Aufgabe mit Frist ----------------
# Ein Geraet mit ziel.art frist {alle_tage, dauer_min, kwh, fertig_bis 'HH:MM'} (Schalter, Beispiel: die Legionellenschaltung einer
# Warmwasser-Waermepumpe) muss spaetestens alle alle_tage Tage einmal dauer_min laufen und braucht dafuer kwh. Der Plan legt den Lauf in den
# Weitblick (E['weitblick'], WEITBLICK_V1 in vt_10: heute bis +6, je Stunde ueberschuss_h nach dem Plan, preis_h, guete) -- denselben Horizont
# wie Puffer und Akku, keine eigene Verlaengerung. Faellig ist der Tag letzter Lauf + alle_tage bis fertig_bis; je Fenster aus ganzen Stunden
# (ab der laufenden) bis dahin: gedeckt = Summe min(kwh je Stunde, Ueberschuss), Netz = Rest; der Ueberschuss eines Tages zaehlt mit seiner
# Guete (fein 1, prognose 0,9, grob 0,75). Gewaehlt wird wie bei start_planen: Ziel optimierung netz -> wenig Netz, sonst Kosten (Einspeisung
# entgeht zur Verguetung, Netz zum Stundenpreis, unbekannt -> Mittel der bekannten Preise); Gleichstand -> frueher. Zeilen: 'aus' bis zum
# Start, 'gern' fuer den Lauf. Beginnt der Lauf jetzt, merkt der Plan ihn in ~/verteiler/frist.json (je Stellweg {lauf: {start}, zuletzt}) --
# nur im echten Lauf mit --apply -- und haelt ihn bis zum Ende ohne neu zu waehlen. Danach misst er an der HA-Geschichte des ersten Kontakts: an
# mindestens 75 % der Laufzeit -> erledigt (zuletzt = Ende); weniger -> bleibt faellig; nicht messbar -> erledigt laut Plan, der Grund sagt es.
# Fruehestens nach der halben Spanne (zuletzt + alle_tage // 2 Tage, mindestens 1) -- nie zweimal am Tag. Unter 10 % aus PV bis zur Frist ->
# Netz erst am Tag der Frist (der Plan rechnet jedes Viertel neu). Ohne bekannten Lauf ist heute faellig (vor fertig_bis, sonst morgen);
# ueberfaellig ebenso. Ohne Weitblick oder mit Luecken rechnet es mit dem 48-h-Plan (R['export']); ohne Fenster wartet es, solange die Frist es
# erlaubt, sonst Start jetzt.
# Schalter _FRIST (Rueckweg: sed -i 's/^_FRIST = True/_FRIST = False/' verteiler_teile/v147/vt_09_geraete.py -> ziel frist 'frei').
# ---------------- V141 (16./17.12.2026, Bau 3 Nacht Teil B, BAU_2026-12-59 A5 und B) ----------------
# GERAET_ZWEI_VIERTEL_V1 (A5, Chronik 58 par. 7 'keine frische Absicht'): die eine Zeile eines Geraets (_gt_zeile) galt nur fuer das laufende Viertel
#   [q0, q0 + 15 min). Die App plant im Viertel erst ab etwa Minute 7 (Motor-Takt) -- zwischen dem Ende des Viertels und dem naechsten Plan hatte der Treiber
#   keine Zeile fuer jetzt (basis.treiber.soll_aus_absicht: 'keine Zeile fuer jetzt' -> Wort None -> _entscheide_schalter 'keine frische Absicht --
#   Normalzustand'), je Viertel ~7 min Normalzustand (ein Geraet 'gern' fiel jedes Viertel kurz auf aus). Jetzt gilt die Zeile bis zum Ende des naechsten
#   Viertels [q0, q0 + 30 min) -- wie sg_ready ab0/ab1, ohne zweite Zeile (die Absicht waechst nicht); der naechste Plan ersetzt sie ohnehin. Eine laengere
#   Liste (start_planen: _gt_einmal) bleibt Zeile fuer Zeile, wie sie ist (sie deckt ihr Fenster selbst). Die Frische der Absicht (FRISCH_MIN des Rahmens)
#   bleibt die Grenze: faellt der Planer aus, gilt nach ihr der Normalzustand wie bisher [widerlegt, wenn der Treiber im Viertel nach einem Plan einmal ein
#   Wort aus dem vorigen Viertel stellt, das der neue Plan anders sieht -- dann zwei Zeilen mit dem Wort des naechsten Viertels aus dem Plan].
#   Rueckweg: sed -i 's/^_GT_ZWEI_VIERTEL = True/_GT_ZWEI_VIERTEL = False/' ~/verteiler_teile/v141/vt_09_geraete.py
# NACHLADEN_V1 (B): ein Geraet mit ziel.speicher = id eines Speichers mit Lieferplan ist dessen Ladeschalter (ss_ladeweg unten). Seine Zeilen kommen aus dem
#   Lieferplan dieses Speichers (E['lieferplaene'] -> plan.schutz.nachladen.zeilen [[ab, bis], ...]): fuer das laufende und das naechste Viertel je 'gern' in
#   den Nachlade-Minuten und 'aus' im Rest -- vorhandene Woerter, die der Treiber versteht (_entscheide_schalter: gern mit woraus.gern.absicht -> an; aus
#   -> aus; Normalzustand aus). Ohne Lieferplan des Speichers (tot, Rechenfehler, unbekannte id) FEHLER am Stellweg -> der Treiber haelt den Normalzustand
#   (aus). Rueckweg: sed -i 's/^_GT_LADESCHALTER = True/_GT_LADESCHALTER = False/' ~/verteiler_teile/v141/vt_09_geraete.py (dann Vorlage frei -> aus)
# ---------------- V140 (15.12.2026, Paket 13 Bau 2b Strang D, Vertrag BAU2B_V1 par. 0 E3/E5 und par. 5): EINMAL_PLAN_V1 -- Haushaltsgeraet mit Modus ----
# Ein Geraet mit ziel.art einmal und ziel.modus start_planen (Haushaltsgeraet am Stecker, Treiber EINMAL_V1): mit Anmeldung (<motor>/anmeldung.json,
# ANMELDUNG_V1, Eigentuemer motor.py) das Start-Viertel im Fenster [laufendes Viertel, fertig_bis - dauer_min] mit den kleinsten Kosten ueber die Viertel
# des Plans: je Viertel deckt die PV-Einspeisung des Plans (R['export']) zuerst (zur Einspeiseverguetung P['einspeisung_eur']), der Rest kostet den
# Viertelpreis (out['preis'], ct/kWh); mit Ziel optimierung netz (E5) zaehlt nur die Netz-kWh (Kosten nur als Auskunft und bei Gleichstand); Gleichstand ->
# das fruehere Viertel. Zeilen: 'aus' vor dem Start, 'gern' ab Start bis Ende (zusatz start, ende, kosten_eur), 'gern' ab der Frist bis fertig_bis (liegt
# die Frist nach dem Ende); Frist schon vorbei -> 'gern' ab jetzt. Ohne Anmeldung 'frei'. modus ueberschuss -> die Regel des eigenen Schalters (Vorlage
# eigener_schalter), modus empfehlung und ohne modus -> wie V139. GERAET_V2 gilt wie GERAET_V1 (Fassung). Die Anmeldung liegt beim Motor der App:
# TREIBER_MOTOR_ORDNER (wie der Treiber, rahmen.motor_ordner), sonst neben ANLAGE_DIR (App: /data/anlage -> /data/motor), sonst ~/motor (Rechner: es gibt
# dort keinen Motor -> keine Anmeldung). Gelesen nur, wenn der Standort ein Geraet start_planen hat (Referenzstandort: nie -- Absicht wie V139).
# Schalter _EINMAL_PLAN (Rueckweg: sed -i 's/^_EINMAL_PLAN = True/_EINMAL_PLAN = False/' verteiler_teile/v141/vt_09_geraete.py -> wie V139, start_planen 'frei').
# ---------------- V139 (12.12.2026, Bau 1 Geraetekern BAU_2026-12-51, Strang C Planer): GERAET_V1 -- die Absicht je Geraet ----------------
# Vertrag: GERAET_V1.md par. 3 (eingefroren 12.12.2026). Ein Geraet ist ein Ding des Standorts mit einem Block geraet. Der Planer gibt je Geraet die
# Absicht in ~/verteiler/absicht.json (ABSICHT_V1 erweitert), gebildet aus dem fertigen Plan -- nichts wird neu gerechnet:
#   - Geraet ohne geraet.stellweg: Stellweg ding_<id> (Platz des Dings, auch null), eine Zeile fuer das laufende Viertel, das Wort nach der Vorlage
#     (eine Funktion je Vorlage, keine je Standort): heizkoerper_elektrisch aus waerme_signal.stufe des Plans (0 aus, 1 gern, >= 2 vorladen);
#     luefter_abwaerme gern, wenn der Plan in 48 h mindestens woraus.gern.export_min_kwh (Vorgabe 5) Einspeisung rechnet -- dieselbe Zahl wie der
#     Zustand von sensor.verteiler (main: round(sum(out['R']['export']), 2), Leser heute luefter_ueberschuss.yaml) --, sonst frei; jede andere frei.
#   - Geraet am Stellweg heizkurve: die Zeile bleibt Wort fuer Wort; dazu zusatz absenken (null oder {wert -100, ab, bis} = das Urlaubs-Fenster
#     [Urlaub ab - Absenken vor Beginn, Vorheizen ab), gerechnet wie urlaub.yaml aus den Werten, die lese_urlaub (vt_01) schon liest: E['urlaub'])
#     und das Wort absenken, wenn jetzt im Fenster liegt und die Zeile keine Anhebung traegt (d = 0).
#   - Geraet an einem anderen Stellweg des Katalogs (Waermepumpe an sg_ready, Steller eigen in Bau 1): nichts.
#   - je Geraet geraet.rang als zusatz rang am Stellweg (Auskunft; der Haushalt steht vor allen Geraeten -- zu verteilen gibt es hier nichts, die
#     Reserve rechnet der Treiber).
# Ohne Geraete am Standort kein neuer Schluessel: Plan, sensor.verteiler und Absicht wie V138 (Gate ein/claude/v139_gleich.py an jedem Eingang).
# Gelesen an EINER Stelle (_gt_geraete): die Dinge mit Block geraet, je Geraet basis.anlage.geraet(id) (ANLAGE_V21: Vorlage tief gemischt), ohne diese
# Funktion der rohe Block. Ein Fehler an einem Geraet (auch sein Befund in basis.anlage) kippt nur dessen Stellweg (status FEHLER, keine Zeilen -> der
# Treiber faellt auf den Normalzustand); _gt_geraete wirft wie dinge() -- dann warf schon hat_platz in absicht_bilden (die ganze Absicht FEHLER wie bisher).
# Die Konstanten tragen einen Unterstrich vorn: der Eingangs-Mitschnitt (vt_02 mitschnitt) nimmt GROSS ohne Unterstrich als 'schalter'.
# Rueckweg: verteiler.py V138 (ein --zurueck); das Teil allein: die Zeile geraet_absicht(...) in absicht_bilden (vt_08) heraus.
_GT_FASSUNG = 'GERAET_V1'
_GT_FASSUNGEN = ('GERAET_V1', 'GERAET_V2')   # V140: GERAET_V2 (BAU2B_V1 par. 2) gilt wie V1
_GT_ZWEI_VIERTEL = True   # GERAET_ZWEI_VIERTEL_V1 (V141)
_GT_LADESCHALTER = True   # NACHLADEN_V1 (V141)
_GT_EINMAL_MODI = ('start_planen', 'fernstart')   # FERNSTART_PLAN_V1 (V151): fernstart plant wie start_planen (Rueckweg: ('start_planen',))
_GT_TEILEN = True   # TEILEN_V1 (V151). Rueckweg: sed -i 's/^_GT_TEILEN = True/_GT_TEILEN = False/' verteiler_teile/v151/vt_09_geraete.py (jedes Geraet allein wie V150)
_GT_POPUP = True   # POPUP_PLAN_V1 (V153). Rueckweg: sed -i 's/^_GT_POPUP = True/_GT_POPUP = False/' verteiler_teile/v153/vt_09_geraete.py
_GT_GELERNT = True   # GELERNT_VOR_SCHAETZUNG_V1
_GT_FRIST_FELD = True   # FRIST_FELD_V1
_GT_FRIST_REGEL = True   # FRIST_REGEL_V1: ziel.fertig_regeln. Rueckweg: sed -i 's/^_GT_FRIST_REGEL = True/_GT_FRIST_REGEL = False/' in diesem Teil
_GT_STROMHEIZUNG = True   # STROMHEIZUNG_PLAN_V1
_GT_WASSER = True   # WARMWASSER_PLAN_V1 (Paket 58). Rueckweg: sed -i 's/^_GT_WASSER = True/_GT_WASSER = False/' in diesem Teil (dann wie vorher: Warmwasser-Waermepumpe nur nach dem Ueberschuss, Elektroboiler bleibt an)
_GT_EMPFEHLUNG = True   # EMPFEHLUNG_PLAN_V1. Rueckweg: sed -i 's/^_GT_EMPFEHLUNG = True/_GT_EMPFEHLUNG = False/' in diesem Teil
_EINMAL_PLAN = True   # EINMAL_PLAN_V1 (V140). Rueckweg: sed -i 's/^_EINMAL_PLAN = True/_EINMAL_PLAN = False/' verteiler_teile/v141/vt_09_geraete.py
_GT_ANM_DATEI = 'anmeldung.json'     # EINMAL_PLAN_V1: <motor>/anmeldung.json (MOTOR_V16)
_GT_ANM_FASSUNG = 'ANMELDUNG_V1'
_GT_ANM_MAX_BYTES = 65536
_GT_LAUF_DAUER = True   # LAUF_DAUER_V1 (V167). Rueckweg: False
_GT_LAUF_ANGABE = True   # GERAET_MELDET_V1, LAENGE_V1 (26.12.2026): Dauer und Verbrauch genau dieses Laufs aus der Anmeldung (vom Geraet gemeldet bzw. in der Nachricht gewaehlt). Rueckweg: False
_GT_FRIST_WAHL = True   # FRIST_WAHL_V1 (26.12.2026): was die anderen Fristen je Tageszeit kosten wuerden (fuer die Nachricht aufs Handy). Rueckweg: False
_GT_DAUER_MIN = 120.0            # Katalog V37 ziel einmal: dauer_min 120
_GT_DING_VOR = 'ding_'           # GERAET_V1 par. 1: der Stellweg eines Geraets ohne Katalog-Stellweg heisst ding_<id> (ANLAGE_V20 DING_VOR)
_GT_EXPORT_MIN_KWH = 5.0         # Vorgabe von woraus.gern.export_min_kwh (luefter_ueberschuss.yaml: emin 5.0)
_GT_ABSENKEN_WERT = -100         # urlaub.yaml schreibt im Fenster den Wunsch -100 (URLAUB_SCHIEBER in vt_01)
_GT_UAB_LEER = 9999999999.0      # urlaub.yaml: uab = timestamp | float(9999999999) -- ohne 'Urlaub ab' nie aktiv
_GT_AUSLAUF_H = 6.0              # urlaub.yaml: urlaub_auslauf_h | float(6)
_GT_VORHEIZ_H = 12.0             # urlaub.yaml: urlaub_vorheiz_h | float(12)
_FRIST = True                    # FRIST_V1 (V147)
_FR_DATEI = None                 # FRIST_V1: None = ~/verteiler/frist.json zur Laufzeit (HOME); der Selbsttest setzt einen eigenen Pfad
_FR_GUETE = {'fein': 1.0, 'prognose': 0.9, 'grob': 0.75}
_FR_SCHREIBEN = False            # FRIST_V1 (B4): verteiler.py setzt es nur im Lauf mit --apply (ohne --probe)
_FR_HA = None                    # FRIST_V1 (B2): das HA-Objekt des Laufs (verteiler.py), fuer die Bestaetigung aus der Geschichte des Kontakts
_FR_BESTAETIGT = 0.75            # FRIST_V1 (B2): erledigt, wenn der Kontakt mindestens 75 % der Laufzeit an war
_FR_HALTEN = True                 # FRIST_HALTEN_V1 (P1-B40): der angesagte Start gilt, sobald seine Zeit da ist. Der Treiber schaltet zur vollen Viertelstunde nach dem alten Plan, der neue kam eine Minute spaeter und schnitt den Lauf ab
_FR_RECHTZEITIG = True   # FRIST_RECHTZEITIG_V1 (24.12.2026): ein taeglicher Pflichtlauf, der frueh am Tag fertig sein soll, beginnt am Vorabend statt um 0 Uhr. Rueckweg: False
_FR_NACHLESEN_H = 6               # FRIST_HALTEN_V1: ist die Geschichte nicht lesbar, wird so lange nachgelesen, bevor der Lauf ungemessen als erledigt gilt
_FR_NACHWEIS = True               # LEGIO_NACHWEIS_V1 (Paket 58): ziel.halten_min (so lange am Stueck heiss), und eine Legionellenschaltung gilt nie ohne Nachweis als erledigt. Rueckweg: sed -i 's/^_FR_NACHWEIS = True/_FR_NACHWEIS = False/' in diesem Teil
_FR_VERSUCHE = 2                  # FRIST_HALTEN_V1: hoechstens so viele Laeufe am Tag, die anfingen und nicht reichten; dann erst morgen wieder
_FR_PV_MIN = 0.1                 # FRIST_V1 (B3): unter 10 % der Energie aus PV bis zur Frist -> Netz erst am Tag der Frist
_GT_TAGE = 31                    # urlaub.yaml: bis <= jetzt + 31 * 86400


def _gt_geraete():
    """GERAET_V1: die Geraete dieses Standorts -> [(id, platz, geraet, fehler)] in der Reihenfolge der Dinge -- die EINE Lesestelle. Je Ding mit einem
    Block geraet (dict, basis.anlage.dinge()): kennt basis.anlage geraet(id) (ANLAGE_V21: der Block mit der Vorlage tief gemischt, stellweg gesetzt,
    je Geraet sein eigener Befund), gilt dessen Eintrag; ein Befund (KeyError, ValueError) ist fehler (die Ausnahme) und betrifft nur dieses Geraet
    (dann gilt fuer den Namen des Stellwegs der rohe Block). Ohne geraet() der rohe Block. Wirft wie dinge()."""
    L = []; mit = hasattr(_VT_ANLAGE, 'geraet')
    for d in _VT_ANLAGE.dinge():
        roh = d.get('geraet')
        if not isinstance(roh, dict):
            continue
        g, f = roh, None
        if mit:
            try:
                g = _VT_ANLAGE.geraet(d.get('id'))
            except (KeyError, ValueError) as e_:
                g, f = roh, e_
        L.append((d.get('id'), d.get('platz'), g, f))
    return L


def _gt_rang(g):
    """geraet.rang als ganze Zahl, sonst None (dann kein zusatz rang)."""
    r = g.get('rang')
    return r if isinstance(r, int) and not isinstance(r, bool) else None


def _gt_zahl(x):
    return ('%g' % x) if isinstance(x, (int, float)) else str(x)


def _gt_zeile(out, wort, grund, zusatz=None):
    """Eine Zeile fuer das laufende Viertel des Plans (ab = erstes Viertel, bis = sein Ende) wie die Zeilen der anderen Stellwege.
    GERAET_ZWEI_VIERTEL_V1 (V141): bis = Ende des naechsten Viertels (die Zeile traegt bis zum naechsten Plan)."""
    ab0 = iso(out['q'][0])
    return {'ab': ab0, 'bis': _ab_plus15(_ab_plus15(ab0)) if _GT_ZWEI_VIERTEL else _ab_plus15(ab0), 'wort': wort, 'zusatz': dict(zusatz or {}), 'grund': grund}


def _gt_ladeschalter(E, out, a, g):
    """NACHLADEN_V1 (V141): die Zeilen des Ladeschalters -> [Zeile, ...] fuer das laufende und das naechste Viertel (gern in den Nachlade-Minuten, sonst aus).
    Wirft ohne Lieferplan des Speichers (ValueError) -- der Stellweg traegt dann FEHLER."""
    sid = (g.get('ziel') or {}).get('speicher')
    lp = next((x_ for x_ in (E.get('lieferplaene') or []) if isinstance(x_, dict) and str(x_.get('id')) == str(sid)), None)
    p = lp.get('plan') if isinstance(lp, dict) else None
    if not isinstance(p, dict):
        raise ValueError('Speicher %r ohne Lieferplan (%s)' % (sid, lp.get('fehler') if isinstance(lp, dict) else 'kein Speicher mit Lieferplan'))
    sc = p.get('schutz') if isinstance(p.get('schutz'), dict) else {}
    Z = [(dt.datetime.fromisoformat(z_[0]), dt.datetime.fromisoformat(z_[1])) for z_ in ((sc.get('nachladen') or {}).get('zeilen') or [])]
    gr_an = ('Nachladen bis %g %%' % (sc.get('bis_pct') or sc.get('pct', 0))) if sc else 'Nachladen'
    gr_aus = str(sc.get('text') or 'kein Nachladen n\u00f6tig')[:120]
    L = []
    for k in range(min(2, len(out['q']))):
        a0 = out['q'][k]; b0 = a0 + dt.timedelta(minutes=15); t = a0
        for za, zb in sorted(Z):
            za, zb = max(za, a0), min(zb, b0)
            if zb <= za:
                continue
            if za > t:
                L.append({'ab': iso(t), 'bis': iso(za), 'wort': 'aus', 'zusatz': {}, 'grund': gr_aus})
            L.append({'ab': iso(za), 'bis': iso(zb), 'wort': 'gern', 'zusatz': {'speicher': sid}, 'grund': gr_an}); t = zb
        if t < b0:
            L.append({'ab': iso(t), 'bis': iso(b0), 'wort': 'aus', 'zusatz': {}, 'grund': gr_aus})
    return L


def _gt_heizkoerper(E, out, a, g):
    """Vorlage heizkoerper_elektrisch: die Stufe aus waerme_signal.stufe des Plans (PLAN_SPIEGEL_V1, vt_03): 0 -> aus, 1 -> gern, >= 2 -> vorladen.
    Ohne Stufe im Plan wirft es (der Stellweg traegt dann FEHLER). Haus ohne Puffer: heizkoerper_wetter."""
    ws = a.get('waerme_signal')
    st = ws.get('stufe') if isinstance(ws, dict) else None
    if isinstance(st, bool) or not isinstance(st, int):
        raise ValueError('waerme_signal.stufe %r im Plan (%s)' % (st, a.get('plan_spiegel_status')))
    gr = str(ws.get('text') or 'waerme_signal %d' % st)
    if _gt_draussen_grenze(g) is not None:   # DRAUSSEN_V1: die eigene Grenze entscheidet, nicht die Heizgrenze des Hauses (zu warm: _gt_draussen)
        gr = gr if st > 0 else 'Heizsaison \u2013 nur Komfort'; st = max(1, st)
    elif st <= 0 and 'puffer' in (E.get('dinge_null') or ()):   # HEIZKOERPER_FREMD_V1: ohne Puffer kennt der Plan keine Heizung und keinen Winter, das Wetter schon
        if E.get('heizkoerper_c') is None:
            raise ValueError(E.get('heizkoerper_status') or 'kein frisches Wetter')
        from basis import stromheizung as sh
        st = 1 if E['heizkoerper_c'] < sh.GRENZE_C else 0; gr = 'Heizsaison \u2013 nur Komfort' if st else SIGNAL_TEXT[0]
    if st <= 0:
        return _gt_zeile(out, 'aus', gr, {'grund': gr})
    return _gt_zeile(out, 'gern' if st == 1 else 'vorladen', gr)


def _gt_draussen_grenze(g):
    """DRAUSSEN_V1: woraus.draussen_unter_c als Zahl oder None (keine Grenze). Rein."""
    w_ = g.get('woraus') if isinstance(g.get('woraus'), dict) else {}
    x_ = w_.get('draussen_unter_c')
    return float(x_) if isinstance(x_, (int, float)) and not isinstance(x_, bool) else None


def _gt_draussen(E, g, zeilen):
    """DRAUSSEN_V1: "nur heizen, wenn es draussen kaelter ist als": liegt das Mittel der naechsten 24 h darueber, heisst jede Zeile aus. Ohne Wetter wirft es
    (Stellweg FEHLER): ein Zusatz am Ueberschuss bleibt dann aus, eine Raumheizung regelt weiter wie ohne Plan -- nie kaelter als ohne App."""
    lim = _gt_draussen_grenze(g)
    if lim is None:
        return zeilen
    c = E.get('heizkoerper_c')
    if c is None:
        raise ValueError(E.get('heizkoerper_status') or 'kein frisches Wetter')
    if c < lim:
        return zeilen
    gr = ('drau\u00dfen im Mittel %.1f \u00b0C, geheizt wird unter %g \u00b0C' % (c, lim)).replace('.', ',')
    return [dict(z_, wort='aus', grund=gr, zusatz=dict(z_.get('zusatz') or {}, **({'grund': gr} if 'grund' in (z_.get('zusatz') or {}) else {}))) for z_ in zeilen]


def heizkoerper_wetter(ha, E, jetzt):
    """HEIZKOERPER_FREMD_V1: E['heizkoerper_c'] = mittlere Aussentemperatur der naechsten 24 h aus dem Waermeplan, E['heizkoerper_status']. Nur in einem Haus ohne Puffer
    mit einem elektrischen Heizkoerper oder mit einer Heizung, die eine Grenze fuer draussen hat (DRAUSSEN_V1), sonst bleibt E unveraendert. Wirft nie."""
    try:
        L_ = [g for _i, _p, g, _f in _gt_geraete() if isinstance(g, dict)]
        if not ('puffer' in (E.get('dinge_null') or ()) and any(g.get('vorlage') == 'heizkoerper_elektrisch' for g in L_)) and all(_gt_draussen_grenze(g) is None for g in L_):
            return
        E['heizkoerper_c'] = None; E['heizkoerper_status'] = 'kein frisches Wetter'
        wf_ = ha.state(ent('aus.waermeplan_48h')); w_ = wf_.get('attributes') or {}; st_ = parse_iso(w_['publiziert_um'])
        if str(wf_.get('state')) in ('unknown', 'unavailable') or (jetzt - st_).total_seconds() > 6 * 3600:
            return
        t_ = [float(x_) for z_, x_ in zip(w_['zeiten'], w_['t_aussen']) if -3600 < (parse_iso(z_) - jetzt).total_seconds() < 23 * 3600]
        if len(t_) >= 12:
            E['heizkoerper_c'] = round(sum(t_) / len(t_), 6); E['heizkoerper_status'] = 'OK: %.1f Grad im Mittel der naechsten 24 h' % E['heizkoerper_c']
    except Exception as e_:
        E['heizkoerper_status'] = ('kein frisches Wetter: %s: %s' % (type(e_).__name__, e_))[:160]


def _gt_luefter(E, out, a, g):
    """Vorlage luefter_abwaerme: gern, wenn die Einspeisung des Plans in 48 h (= Zustand von sensor.verteiler) >= woraus.gern.export_min_kwh, sonst frei."""
    emin = ((g.get('woraus') or {}).get('gern') or {}).get('export_min_kwh')
    if emin is None:
        emin = _GT_EXPORT_MIN_KWH
    if isinstance(emin, bool) or not isinstance(emin, (int, float)):
        raise ValueError('woraus.gern.export_min_kwh %r: erwartet eine Zahl (einen Verweis liest der Planer nicht)' % (emin,))
    e = round(sum(out['R']['export']), 2)   # dieselbe Zahl wie der Zustand von sensor.verteiler (main, post_state)
    gr = 'Plan: %s kWh Einspeisung in 48 h (gern ab %s kWh)' % (_gt_zahl(e), _gt_zahl(emin))
    return _gt_zeile(out, 'gern' if e >= emin else 'frei', gr)



def _gt_ww_wp(E, out, a, g):
    """WW_WP_V1 (V147): Vorlage ww_waermepumpe (PV-/SG-Eingang einer Warmwasser-Waermepumpe) -- gern: ob der Ueberschuss JETZT da ist, prueft der Treiber an der Messung (wie _gt_heizstab, UEBERSCHUSS_V1).
    WW_WP_V2 (P1-C36): vorher nur gern, wenn der PLAN genug einspeist; bei mehr Sonne als vorhergesagt nahm der Heizstab den Strom und diese Waermepumpe stand. frei, solange die Heizungs-Waermepumpe
    jetzt den Ueberschuss bekommt und zu wenig bleibt. Schwellen ohne den eigenen Verbrauch (altes Geraet): wie vorher nach dem Plan, sonst hielte es sich nach dem Einschalten selbst an."""
    ue = ((g.get('woraus') or {}).get('gern') or {}).get('ueberschuss') or {}
    ein = (ue.get('ein_w') or [None])[0]
    if isinstance(ein, bool) or not isinstance(ein, (int, float)):
        raise ValueError('woraus.gern.ueberschuss.ein_w %r: erwartet eine Zahl' % (ein,))
    ex = out['R']['export']
    w_ = max(float(ex[0]), float(ex[1]) if len(ex) > 1 else 0.0) * 4000.0   # kWh je Viertel -> W
    gr = 'Plan: %d W Einspeisung jetzt (Warmwasser laden ab %d W)' % (round(w_), round(ein))
    an = out.get('anhebung') if isinstance(out.get('anhebung'), dict) else {}
    if (an.get('viertel') or [0])[0] and _gt_rest_w(E, out, 0) < ein:
        return _gt_zeile(out, 'frei', 'Plan: der \u00dcberschuss geht jetzt an die W\u00e4rmepumpe')
    if w_ < ein and ue.get('bezug_zaehlt') is True:
        return _gt_zeile(out, 'gern', 'Plan: nimmt, was sonst eingespeist w\u00fcrde (ab %d W)' % round(ein))
    return _gt_zeile(out, 'gern' if w_ >= ein else 'frei', gr)


def _gt_heizstab(E, out, a, g):
    """HEIZSTAB_V1 (21.12.2026): Vorlage heizstab_ww (Heizstab im Warmwasser- oder Pufferspeicher: Kontakt, Stufen oder stufenlos) -- gern: er nimmt, was
    sonst eingespeist wuerde; wie viel das JETZT ist, misst der Treiber (Netz und Akku), wie warm der Speicher ist, auch. aus nur, wenn die Waermepumpe
    im laufenden Viertel den Ueberschuss bekommt (out['anhebung'], HEIZSTAB_WEICHT_V1: Waermepumpe vor Heizstab) und fuer ihn nichts bleibt."""
    an = out.get('anhebung') if isinstance(out.get('anhebung'), dict) else {}
    vi, hs = an.get('viertel') or [0], an.get('heizstab_kwh')
    if vi[0] and not (isinstance(hs, list) and hs and hs[0] > 1e-6):
        return _gt_zeile(out, 'aus', 'Plan: der \u00dcberschuss geht jetzt an die W\u00e4rmepumpe', {'grund': 'W\u00e4rmepumpe zuerst'})
    kw = float((hs or out['R'].get('ohm') or [0.0])[0]) * 4.0
    return _gt_zeile(out, 'gern', ('Plan: jetzt %.1f kW f\u00fcr den Heizstab' % kw) if kw >= 0.05 else 'Plan: nimmt, was sonst eingespeist w\u00fcrde')


def _gt_auto_sonne(out, k, g=None):
    """HEIZSTAB_FREIGABE_V1: naehme der Heizstab (g.leistung.w) im Viertel k einem Auto die Sonne weg? Rein. Die Ladeleistung jetzt ist gemessen und faellt, sobald der Heizstab mitzieht;
    darum zaehlt, was das Auto nehmen koennte (auto_info.pmax_q), und ob es jetzt oder in der naechsten halben Stunde mit Sonne laden soll (ab 0,5 kW). Bleibt daneben genug fuer den
    Heizstab, darf er; reicht die Sonne nicht einmal fuer den Ladestart (pmin_q), auch."""
    R = out['R']; an = out.get('anhebung') if isinstance(out.get('anhebung'), dict) else {}; info = out.get('auto_info') or {}
    x = lambda L, i=k: float(L[i]) * 4.0 if L and i < len(L) else 0.0   # noqa: E731
    w = ((g or {}).get('leistung') or {}).get('w'); w = max([v for v in (w if isinstance(w, list) else [w]) if isinstance(v, (int, float))] or [3000]) / 1000.0
    av = R.get('auto_pv') or []; jetzt = x(av)
    if max(x(av, i) for i in range(k, k + 3)) < 0.5: return False
    rest = x(an.get('heizstab_kwh')) if x(an.get('viertel')) else x(R.get('ohm')) + x(R.get('export'))   # die Waermepumpe hat ihren Teil schon
    frei = jetzt + rest
    if jetzt < 0.5 and frei < max(0.5, float(info.get('pmin_q') or 0.0) * 4.0): return False
    return frei - max(jetzt, min(frei, float(info.get('pmax_q') or 0.0) * 4.0)) < w


def _gt_heizstab_frei(E, out, a, g):
    """HEIZSTAB_FREIGABE_V1 (Paket 67): Vorlage heizstab_freigabe -- der Wechselrichter (oder ein eigener Regler) gibt dem Heizstab, was sonst eingespeist wuerde; die App gibt nur frei oder sperrt.
    aus wie _gt_heizstab (Waermepumpe zuerst), dazu solange ein Auto mit Sonne laedt: evcc sieht nur, was ins Netz geht, und bekaeme neben ihm nichts (Rang: Auto vor Heizstab). Den Akku bedient
    der Wechselrichter selbst zuerst, und eine laufende Waermepumpe hat ihren Strom schon: dann bliebe beim Sperren nur Einspeisung uebrig."""
    z = _gt_heizstab(E, out, a, g)
    if z['wort'] == 'aus': return z
    if _gt_auto_sonne(out, 0, g): return _gt_zeile(out, 'aus', 'Plan: der \u00dcberschuss geht jetzt ins Auto', {'grund': 'Auto zuerst'})
    return _gt_zeile(out, 'gern', 'Plan: nimmt, was sonst eingespeist w\u00fcrde')


def _gt_ein_w(g):
    """UEBERSCHUSS_V1: ab so viel Watt Ueberschuss darf dieses Geraet laufen (erste Schwelle; ohne Schwelle die eigene Leistung) oder None. Rein."""
    ue = ((g.get('woraus') or {}).get('gern') or {}).get('ueberschuss')
    e_ = (ue.get('ein_w') or [None])[0] if isinstance(ue, dict) else (g.get('leistung') or {}).get('w')
    e_ = (e_ or [None])[0] if isinstance(e_, list) else e_.get('vorgabe') if isinstance(e_, dict) else e_
    return float(e_) if isinstance(e_, (int, float)) and not isinstance(e_, bool) and e_ > 0 else None


def _gt_rest_w(E, out, k):
    """UEBERSCHUSS_V1: Watt, die der Plan im Viertel k uebrig hat: die Einspeisung ohne das, was dort die Anhebung der Waermepumpe nimmt (Waermepumpe zuerst, wie _gt_heizstab). Rein."""
    an = out.get('anhebung') if isinstance(out.get('anhebung'), dict) else {}
    w_ = float(out['R']['export'][k]) * 4000.0
    if any((an.get('viertel') or [])[k:k + 1]):
        w_ -= float(an['leistung_w'][k]) if an.get('leistung_w') else float((E.get('direkt') or {}).get('aufnahme_kw') or 0.0) * 1000.0
    return max(0.0, w_)


def _gt_im_zeitfenster(g, t):
    """FENSTER_IM_PLAN_V1 (P1-B40): darf dieses Geraet zur Zeit t laufen (schutz.zeitfenster 'nur zu diesen Zeiten', Ortszeit)? Wie treiber_geraet._schutz_takt: ausserhalb schaltet er ab, nur ein Schalter mit Normalzustand an bleibt frei. Rein."""
    sch, zf = g.get('schalten') or {}, (g.get('schutz') or {}).get('zeitfenster')
    if not zf or sch.get('art') == 'schalter' and sch.get('normal') == 'an' and not sch.get('profil'):
        return True
    hm = t.astimezone(TZ).strftime('%H:%M')
    return any(a_ <= hm < b_ if a_ <= b_ else (hm >= a_ or hm < b_) for a_, b_ in zf)


_GT_START_ZEITEN = True   # START_ZEITEN_V1 (Paket 53): ziel.start_zeiten. Rueckweg: sed -i 's/^_GT_START_ZEITEN = True/_GT_START_ZEITEN = False/' in diesem Teil


def _gt_start_wahl(g, J, q):
    """START_ZEITEN_V1: die Startviertel aus J, zu denen die App das Geraet starten darf (ziel.start_zeiten, Ortszeit; nur der Start zaehlt). Passt keines, alle: dann hat der
    Mensch fuer diesen Lauf eine Zeit genannt, oder der Motor rueckt die Frist gleich weiter; ausserhalb startet der Treiber nie von selbst. Rein."""
    S = (g.get('ziel') or {}).get('start_zeiten') if _GT_START_ZEITEN else None
    if not S:
        return J
    hm = {j: q[j].astimezone(TZ).strftime('%H:%M') for j in J}
    return [j for j in J if any(a_ <= hm[j] < b_ if a_ < b_ else (hm[j] >= a_ or hm[j] < b_) for a_, b_ in S)] or J


def _gt_fenster_wahl(g, J, q, lq):
    """FENSTER_WAHL_V1 (Paket 52): die Startviertel aus J, die zu 'nur zu diesen Zeiten' passen: der ganze Lauf (lq Viertel) liegt darin, sonst der Start, sonst alle (dann zaehlt die Frist)."""
    J = _gt_start_wahl(g, J, q)
    return [j for j in J if all(_gt_im_zeitfenster(g, t) for t in q[j:j + lq])] or [j for j in J if _gt_im_zeitfenster(g, q[j])] or list(J)


def _gt_popup_fenster():
    """FENSTER_WAHL_V1: {Name des Profils: Geraet} der Geraete am Popup, die nur zu bestimmten Zeiten laufen duerfen. Wirft nie: ohne lesbare Geraete gilt keine Zeit."""
    r = {}
    try:
        for _gid, _platz, g, fehler in _gt_geraete():
            z = g.get('ziel') if isinstance(g.get('ziel'), dict) else {}
            if fehler is None and z.get('art') == 'einmal' and ((g.get('schutz') or {}).get('zeitfenster') or z.get('start_zeiten')):
                r[z.get('profil') or g.get('name')] = g
    except Exception:
        return {}
    return r


def _gt_nimmt_ueberschuss(g):
    """UEBERSCHUSS_V1 -> ab so viel Watt laeuft dieses Geraet mit Ueberschuss, oder None: es gehoert nicht dazu (eine eigene Regel, nur nach Preis, Schwellen ohne den eigenen Verbrauch). Eine Regel fuer Absicht und Zeitplan. Rein."""
    ein = _gt_ein_w(g); ge_ = (g.get('woraus') or {}).get('gern') or {}; ue_ = ge_.get('ueberschuss')
    return None if ein is None or (ue_.get('bezug_zaehlt') is not True if isinstance(ue_, dict) else ge_.get('absicht') is False) else ein


def _gt_heute_kwh(name):
    """TAGESMENGE_V1 -> {Tag: kWh}: was das Geraet am Stellweg name heute schon nahm (der Treiber zaehlt es in seinem Zustand, g_tag; Ordner wie basis/treiber.py _sauber_name). Unlesbar: leer. Wirft nie."""
    try:
        with open(os.path.join(os.path.expanduser('~'), 'treiber', ''.join(c if c.isalnum() or c in '-_' else '_' for c in str(name))[:60], 'zustand.json'), encoding='utf-8') as fh:
            a_ = json.load(fh)['g_tag']
        return {dt.date.fromisoformat(a_['tag']): float(a_['kwh'])}
    except Exception:
        return {}


def _gt_ue_plan(E, out, g, n=None):
    """UEBERSCHUSS_TEILEN_V1 (P1-B39) -> je Viertel (die ersten n): laeuft g dort nach dem Plan mit Ueberschuss? Alle Geraete dieser Regel teilen sich, was uebrig ist, nach Rang und Name (wie GLEICHER_RANG_V1 im Treiber);
    jedes nimmt hoechstens seine Tagesmenge, und wer in der Abwesenheit steht oder dessen Automatik aus ist, nimmt anderen nichts. Vorher rechnete jedes Geraet mit dem ganzen Rest, und zwei ohne Schwellen liefen zusammen aus dem Netz. Rein."""
    ich = g.get('stellweg'); L = []; weg = _gt_weg(E, out.get('jetzt') or out['q'][0])
    for gid, _p, g2, f_ in _gt_geraete():
        s_ = g2.get('stellweg') or (_GT_DING_VOR + str(gid))
        if f_ is None and s_ != ich and _GT_REGEL.get(_gt_regel(g2)) is _gt_ueberschuss and (g2.get('ziel') or {}).get('art') != 'frist' and _gt_nimmt_ueberschuss(g2) is not None:
            L.append((s_, g2))
    L = sorted([x for x in L if _ss_scharf(x[0])] + [(ich, g)], key=lambda x: (_gt_rang(x[1]) if _gt_rang(x[1]) is not None else 999, str(x[0]))); D = []
    for s_, g2 in L:
        ein = _gt_nimmt_ueberschuss(g2); mx = (g2.get('ziel') or {}).get('budget_kwh_tag'); mx = mx.get('vorgabe') if isinstance(mx, dict) else mx   # TAGESMENGE_V1: hoechstens so viel am Tag
        mx = mx if isinstance(mx, (int, float)) and not isinstance(mx, bool) else None
        D.append((s_ == ich, ein, _gt_ein_w(dict(g2, woraus={})) or ein, mx, _gt_aus_fenster(E, g2, weg, s_), _gt_heute_kwh(s_) if mx is not None else {}, g2))
    an = []; jz = out.get('jetzt') or out['q'][0]
    for k_, t_ in enumerate(out['q'][:len(out['R']['export']) if n is None else n]):
        rest = _gt_rest_w(E, out, k_); d_ = t_.astimezone(TZ).date()
        for ich_, ein, w, mx, f_, tag, g2 in D:
            ja = ein is not None and rest >= ein and _gt_im_zeitfenster(g2, max(t_, jz)) and (mx is None or tag.get(d_, 0.0) < mx) and not (f_ is not None and max(t_, jz) >= f_[1] and t_ < f_[2])
            if ich_:
                an.append(ja); break   # wer danach kommt, nimmt diesem nichts
            if ja:
                rest -= w; tag[d_] = tag.get(d_, 0.0) + w / 4000.0
        if ja and ich_: tag[d_] = tag.get(d_, 0.0) + w / 4000.0
    return an


def _gt_ueberschuss(E, out, a, g):
    """UEBERSCHUSS_V1 (P1-B39): jedes Geraet, das laeuft, wenn Solarstrom uebrig ist, und keine eigene Regel hat (eigener Schalter, Entfeuchter, Haushaltsgeraet 'schaltet bei PV-Ueberschuss',
    kuenftige Vorlagen). Mit Schwellen: gern -- ob der Ueberschuss JETZT da ist, misst der Treiber (nach dem Akku, je Rang). Ohne Schwellen (nur 'wenn die App es fuer guenstig haelt') misst niemand: gern nur,
    wenn der Plan die Leistung des Geraets jetzt uebrig hat und kein Geraet mit Vorrang sie nimmt (UEBERSCHUSS_TEILEN_V1). Nimmt die Waermepumpe jetzt den Ueberschuss und bleibt zu wenig: frei. Vorher stand hier immer frei, und kein solches Geraet lief je."""
    ein = _gt_ein_w(g); ge_ = (g.get('woraus') or {}).get('gern') or {}
    if ein is None or ge_.get('absicht') is False and not isinstance(ge_.get('ueberschuss'), dict):   # nur nach Preis: den misst der Treiber
        return _gt_frei(E, out, a, g)
    if isinstance(ge_.get('ueberschuss'), dict) and ge_['ueberschuss'].get('bezug_zaehlt') is not True:   # ohne den eigenen Verbrauch in der Rechnung hielte es sich nach dem Einschalten selbst an, auch aus dem Netz
        return _gt_zeile(out, 'frei', 'Schwellen rechnen den eigenen Verbrauch nicht mit: Ger\u00e4t bitte neu anlegen')
    an = out.get('anhebung') if isinstance(out.get('anhebung'), dict) else {}; w_ = _gt_rest_w(E, out, 0)
    if (an.get('viertel') or [0])[0] and w_ < ein:
        return _gt_zeile(out, 'frei', 'Plan: der \u00dcberschuss geht jetzt an die W\u00e4rmepumpe')
    if isinstance(((g.get('woraus') or {}).get('gern') or {}).get('ueberschuss'), dict):
        return _gt_zeile(out, 'gern', 'Plan: nimmt, was sonst eingespeist w\u00fcrde (ab %d W)' % round(ein))
    if not _gt_im_zeitfenster(g, max(out['q'][0], out.get('jetzt') or out['q'][0])):
        return _gt_zeile(out, 'frei', 'ausserhalb der Zeitfenster')
    if w_ >= ein and not _gt_ue_plan(E, out, g, 1)[0]:
        return _gt_zeile(out, 'frei', 'Plan: der \u00dcberschuss reicht nicht f\u00fcr alle, ein Ger\u00e4t mit Vorrang nimmt ihn' if (g.get('ziel') or {}).get('budget_kwh_tag') is None else 'Plan: jetzt ist nichts f\u00fcr dieses Ger\u00e4t \u00fcbrig')
    return _gt_zeile(out, 'gern' if w_ >= ein else 'frei', 'Plan: %d W \u00fcbrig (l\u00e4uft ab %d W)' % (round(w_), round(ein)))


# ---------------- URLAUB_ALLE_V1 (V166, Paket 48, E310; Betreiber 23.12.: "ohne Aufwand automatisch skalieren") ----------------
# Was ein Geraet in der Abwesenheit tut, steht an seiner Vorlage im Katalog (abwesend); basis/anlage.py lehnt eine Vorlage ohne diese Angabe ab. So gilt der Urlaub auch
# fuer jedes spaeter angelegte Geraet und jede spaetere Vorlage, ohne Regel je Geraet: aus (bis zum Aufheizen aus), selbst (kein Signal, es regelt sich allein), tiefer (haelt die Notgrenze), weniger (Speicherheizung,
# rechnet stromheizung.py), plan (Waermepumpe, Heizkurve, Akku), weiter (wie immer: angemeldete Geraete, Hygiene, Schalter, von denen die App nicht weiss, was daran haengt).
_URLAUB_GERAETE = True   # Rueckweg: sed -i 's/^_URLAUB_GERAETE = True/_URLAUB_GERAETE = False/' (Ordner v168, diese Datei)

def _gt_weg(E, jetzt):
    """URLAUB_ALLE_V1 -> None (kein Urlaub) oder {'von', 'wieder', 'bis', 'dk', 'speicher', 'grenze', ...}: das Fenster der Abwesenheit fuer alle Geraete. dk = um so viel kuehler ist es im Haus.
    von = die Abreise; vorlauf = Stunden davor, ab hier braucht nur eine traege Speicherheizung nichts mehr. sonne = Beginn des Tages vor der Rueckkehr: wer nur aus Ueberschuss heizt, braucht noch einen Sonnentag.
    speicher: es gibt einen frischen Raumfuehler ueber der Notgrenze -- eine Speicherheizung hat keinen eigenen, ohne ihn laedt sie wie immer. Rein."""
    try:
        ul = urlaub_lage(E, jetzt) if _URLAUB_GERAETE else {}
    except (KeyError, TypeError, ValueError):   # ein Regler fehlt: dann gilt der Alltag
        return None
    if not ul.get('aktiv'): return None
    ng, rc, al = ul['notgrenze_c'], E.get('raum_c'), E.get('raum_alter_min')
    t0 = (E.get('urlaub') or {}).get('ab_ts'); bl = ul['bis'].astimezone(TZ)
    return {'von': ul['ab'] or ul['absenk_ab'], 'vorlauf': ul['absenk_ab'], 'begann': _fest(dt.datetime.fromtimestamp(float(t0), TZ)) if t0 is not None else None,
            'sonne': dt.datetime(bl.year, bl.month, bl.day, tzinfo=TZ) - dt.timedelta(days=1), 'wieder': ul['ww_ab'], 'bis': ul['bis'], 'dk': haus_kuehler_k(E, ng), 'grenze': ng,
            'soll': max(ng + haus_kuehler_k(E, ng), min(URLAUB_T_REF_C, haus_ziel_c(E))),   # URLAUB_WUNSCH_V1: wie warm ein Raum wieder wird, dessen Soll niemand kennt: 20 C, im kuehleren Haus die Wunschtemperatur
            'speicher': rc is not None and al is not None and al <= URLAUB_RAUM_ALT_MIN and rc > ng + URLAUB_NOT_AB_K}

def _gt_abwesend(E, g):
    """URLAUB_ALLE_V1 -> die Angabe der Vorlage dieses Geraets. Ein Heizstab im Pufferspeicher heizt weiter aus Ueberschuss: der Puffer gehoert dem Waermeplan. Rein."""
    k_ = getattr(_VT_ANLAGE, 'katalog', None); a_ = ((((k_() if k_ else None) or {}).get('geraete_vorlagen') or {}).get(g.get('vorlage')) or {}).get('abwesend') or 'weiter'
    return 'weiter' if a_ == 'sonne' and (E.get('ww_kette') or {}).get('heizstab') == ('puffer',) else a_

def _gt_ruhe_aus(g):
    """RUHE_AUS_V1: gewohnte Betriebsart aus, das Wasser haelt nur die App warm -> am Geraet ist fuer die Abwesenheit nichts zu stellen. Rein."""
    try:
        from basis import geraet_satz as gs_
    except ImportError:
        return False
    return gs_.ruhe_aus(g)

def _gt_aus_fenster(E, g, weg, name=None):
    """URLAUB_ALLE_V1 -> (was, von, wieder): von .. wieder steht dieses Geraet wegen der Abwesenheit; None = laeuft wie immer. Eine Regel fuer die Absicht und den Zeitplan (vt_11). Rein."""
    tut = _gt_abwesend(E, g)
    if weg is None or tut not in ('aus', 'selbst', 'tiefer', 'sonne'): return None
    wieder = min(weg['wieder'], weg['sonne']) if tut == 'sonne' else weg['wieder']; w_ = ((E.get('stromheizung') or {}).get(name) or {}).get('wieder')
    return tut, weg['von'], min(wieder, parse_iso(w_)) if w_ else wieder   # so frueh, wie dieser Raum mit seiner Heizung braucht

def _gt_urlaub(E, out, g, s, weg, name=None):
    """URLAUB_ALLE_V1: die Zeilen eines Geraets in der Abwesenheit. Aendert s."""
    f_ = _gt_aus_fenster(E, g, weg, name)
    if f_ is None or s['status'] != 'OK': return
    tut, von, wieder = f_
    for z in s['zeilen']:
        t_ = max(parse_iso(z['ab']), out.get('jetzt') or parse_iso(z['ab']))
        if not von <= t_ < wieder: continue
        if tut != 'tiefer':
            z.update(wort='aus', grund='Urlaub: niemand da')
            if isinstance(g.get('wasser'), dict): z['zusatz'] = dict(((k_, v_) for k_, v_ in (z.get('zusatz') or {}).items() if k_ != 'ziel_c'), urlaub=True)   # WARMWASSER_PLAN_V1: der Boiler darf dann auskuehlen
        else: z.update(wort='absenken', grund='Urlaub: h\u00e4lt %s Grad' % _gt_zahl(weg['grenze'])); z['zusatz'] = dict(z.get('zusatz') or {}, wert=weg['grenze'])

def _gt_urlaub_liste(E, L, weg):
    """URLAUB_ALLE_V1 -> [[Name, was es in der Abwesenheit tut]] fuer die Karte: aus | selbst | tiefer | weniger | weiter | hand (die App stellt es noch nicht). Rein bis auf scharf.json."""
    r = []
    for g, name in L:
        tut = _gt_abwesend(E, g)
        if tut == 'plan': continue
        if tut == 'selbst' and _ss_scharf(name) and _gt_ruhe_aus(g) and (g.get('ziel') or {}).get('fuehler'): tut = 'aus' if isinstance(g.get('wasser'), dict) else 'weiter'   # ohne eingerichteten Fuehler laesst der Treiber sie an, dann regelt sie sich selbst; ohne Angaben zum Speicher haelt er sie warm wie immer
        if tut not in ('weiter', 'selbst') and not _ss_scharf(name): tut = 'hand'
        elif tut == 'weniger' and not (weg['speicher'] if weg is not None else E.get('raum_c') is not None and (E.get('raum_alter_min') or 0) <= URLAUB_RAUM_ALT_MIN): tut = 'weiter'
        r.append([str(g.get('name') or name)[:40], 'aus' if tut == 'sonne' else tut])
    return r


def stromheizung_einplanen(ha, E, jetzt, schreiben=False, heim=None):
    """STROMHEIZUNG_PLAN_V1: E['stromheizung'] {Stellweg: Auskunft}, E['stromheizung_status'] und die Last in E['zusatz_last']. Wirft nie. Ohne solches Geraet nichts."""
    if not _GT_STROMHEIZUNG:
        return
    try:
        from basis import stromheizung as sh
        L = sh.geraete(_VT_ANLAGE)
        if not L:
            return
        E['stromheizung'] = {}; heim = heim or HOME; gem_geber_weg('heizung')
        Z = {}
        for e_ in sorted(set(x_ for d_ in L for x_ in d_['messung'] + d_['kontakte'] + [d_['thermostat'], d_['fuehler'], d_['soll'].get('entity') if isinstance(d_['soll'], dict) else None] if x_)):
            try:
                Z[e_] = ha.state(e_)
            except Exception:   # tot ist kein Fehler des Plans: die Rechnung kommt ohne den Wert aus, der Treiber meldet ihn
                pass
        wf_ = ha.state(ent('aus.waermeplan_48h')); w_ = wf_.get('attributes') or {}
        st_ = parse_iso(w_['publiziert_um']) if w_.get('publiziert_um') else None
        if str(wf_.get('state')) in ('unknown', 'unavailable') or st_ is None or (jetzt - st_).total_seconds() > 6 * 3600:
            raise ValueError('kein frisches Wetter')
        E0 = dict(E, auto_frei_kwh=0.0, wf_weit_tage=w_.get('weit_tage'))
        o_ = plane(E0, jetzt)
        S = sh.schritte(o_['q'], o_['preis'], o_['R']['export'], w_, weitblick(E0, o_, jetzt).get('tage'), TZ)
        if o_.get('einsp') is not None:   # EINSPEISE_WERT_V1: was der Strom, den die Heizungen dort naehmen, sonst eingebracht haette (ueber der Grenze und bei 0 ct nichts)
            kwh_ = sum(d_['kw'] for d_ in L) * 0.25
            for k_, x_ in enumerate(o_['R']['export']):
                n_ = min(max(0.0, float(x_)), kwh_)
                if n_ > 1e-6:
                    S[k_]['verg'] = einsp_entgang(o_['einsp'], k_, float(x_), n_) / n_
        pause_ = None
        if E.get('anschluss_last_kw') is not None:   # GRENZE_STROMHEIZUNG_V1: neben Haushalt, Waermepumpe und Auto unter der Grenze am Hausanschluss bleiben
            from basis import anschluss as _an
            r_ = o_['R']; S = sh.platz(S, [(r_['haushalt'][k_] + r_['wp_el'][k_] + r_['auto'][k_] - r_['pv'][k_]) / DT_H for k_ in range(len(o_['q']))], _an.plan_kw(E['anschluss_last_kw']))
            pause_ = lambda n_: _an.last_pausiert(os.path.join(heim, 'treiber'), n_, jetzt.timestamp())   # LAEUFT_WIRKLICH_V1
        lagen_ = []; m_ = sh.merker_lesen(heim)
        for d_ in L:   # SPEICHER_VERLAUF_V1: sein Inhalt ist gerechnet, also zaehlt, was wirklich floss, nicht der Augenblick
            st_ = sh._zeit(((m_.get('dinge') or {}).get(str(d_['id'])) or {}).get('stand'))
            if d_['bauart'] != 'speicher' or st_ is None or not 0 < (jetzt - st_).total_seconds() <= sh.LUECKE_H * 3600:
                continue
            try:
                for e_ in [x_ for x_ in d_['messung'] or d_['kontakte'] if x_ in Z]:
                    Z[e_] = dict(Z[e_], mittel=sh.mittel(ha.history(e_, st_, jetzt, frist=8), st_.astimezone(TZ), jetzt.astimezone(TZ), *((sh.hoechst(d_, Z[e_]), None) if d_['messung'] else (None, d_['laden']))))
            except Exception:   # kein Verlauf: der Augenblick wie bisher; die anderen fragen nicht auch noch, sonst fiele bei haengendem Home Assistant der Plan aus
                break
        weg_ = _gt_weg(E, jetzt); scharf_ = {d_['stellweg']: bool(_ss_scharf(d_['stellweg'])) for d_ in L}; ohne_ = E.get('last_ohne')
        rechne_ = lambda **k_: sh.rechnen(L, Z, m_, jetzt, S, float(P.get('einspeisung_eur') or 0.0), len(o_['q']), scharf_.get, weg_, pause_, ohne_, **k_)
        A, M = rechne_(lagen=lagen_)
        vor_ = dict(E.get('zusatz_last') or {}); qe = _q_epochen(o_['q'])
        def dazu_(A):
            zus = dict(vor_)
            for a_ in A.values():
                for t_, x_ in zip(qe, a_['last'] or []):
                    if x_ > 0:
                        zus[t_] = zus.get(t_, 0.0) + x_
            return zus
        status_ = lambda A, wie='': 'OK: %d Ger\u00e4te, %.1f kWh in 48 h%s' % (len(A), sum(a_['kwh_48h'] for a_ in A.values()), wie)
        def waehlen_(wahl):   # FAHRPLAN_V1: die gemeinsame Rechnung (vt_16) hat gewaehlt -> was in E kommt, was danach zu merken ist
            A1, M1 = rechne_(wahl={i_: p_['an'] for i_, p_ in wahl.items()}); z_ = dazu_(A1); ein_ = E.get('wasser_ein')
            return dict({'zusatz_last': z_, 'stromheizung': dict((a_['stellweg'], a_) for a_ in A1.values()), 'stromheizung_status': status_(A1, ' . gemeinsam')}, **({'wasser_ein': dict(ein_, zusatz=z_)} if ein_ else {})), M1   # MIT_APP_V1: das Warmwasser rechnet im Mitschnitt neben dieser Last
        E['zusatz_last'] = dazu_(A)
        E['stromheizung'] = dict((a_['stellweg'], a_) for a_ in A.values())
        E['stromheizung_status'] = status_(A)
        merken_ = lambda M_: sh.merker_schreiben(heim, {'fassung': sh.FASSUNG, 'dinge': M_}) if schreiben else None
        merken_(M)
        if lagen_ and GEM_FAHRPLAN_HEIZUNG:
            da_ = {x_['id'] for x_ in lagen_}
            gem_geber_melden('heizung', jetzt, S, [{'name': x_['id'], 'kw': x_['kw'], 'plan': x_['plan'], 'S': x_['arg'][1], 'antwort': (lambda pr_, x_=x_: sh.fahrplan(x_, pr_))} for x_ in lagen_], dazu_({i_: a_ for i_, a_ in A.items() if str(i_) not in da_}), E['zusatz_last'], waehlen_, merken_)
    except Exception as e_:
        E['stromheizung_status'] = ('FEHLER: %s: %s' % (type(e_).__name__, e_))[:160]


def wasser_einplanen(ha, E, jetzt, schreiben=False, heim=None):
    """WARMWASSER_PLAN_V1: Warmwasser-Waermepumpen und Elektroboiler mit Block wasser (basis/warmwasser.py) nach den elektrischen Heizungen einplanen: E['wasser'] {Stellweg: Auskunft},
    E['wasser_status'] und die Last in E['zusatz_last'] (nur wenn die Grundlast das Geraet abzieht). Braucht kein Wetter: die Sonne steht im Ueberschuss. Wirft nie. Ohne solches Geraet nichts."""
    if not _GT_WASSER:
        return
    try:
        from basis import warmwasser as ww
        L = ww.geraete(_VT_ANLAGE)
        if not L:
            return
        E['wasser'] = {}; heim = heim or HOME; E.pop('wasser_ein', None); gem_geber_weg('wasser')
        Z = {}
        for e_ in sorted(set(x_ for d_ in L for x_ in d_['messung'] + d_['kontakte'] + [d_['fuehler'], d_['hoch'].get('entity') if isinstance(d_['hoch'], dict) else None] if x_)):
            try:
                Z[e_] = ha.state(e_)
            except Exception:   # tot ist kein Fehler des Plans: die Rechnung kommt ohne den Wert aus, der Treiber meldet ihn
                pass
        try:   # nur fuer den Weitblick; ohne frischen Waermeplan bleiben die Stunden des Plans
            wf_ = ha.state(ent('aus.waermeplan_48h')).get('attributes') or {}; frisch = (jetzt - parse_iso(wf_['publiziert_um'])).total_seconds() <= 6 * 3600
        except Exception:
            wf_, frisch = {}, False
        E0 = dict(E, auto_frei_kwh=0.0, **({'wf_weit_tage': wf_.get('weit_tage')} if frisch else {}))
        o_ = plane(E0, jetzt); r_ = o_['R']; ev_ = float(P.get('einspeisung_eur') or 0.0)
        la_ = [a_ if n_ <= 1e-4 else 0.0 for a_, n_ in zip(r_['akku_ein'], r_['netz'])]   # SONNE_VOR_AKKU_V1: was die Sonne gerade in den Akku laedt
        frei_ = [x_ + o__ for x_, o__ in zip(r_['export'], r_.get('ohm') or [0.0] * len(r_['export']))]   # HEIZSTAB_FREI_V1: was der Heizstab verheizt, ist Sonne, die noch da ist (wie in vt_02); der Akku kaeme sonst davor
        g_ = lambda **k_: ww.grenzpreise(o_['preis'], r_['netz'], frei_, ev_, **k_)
        S = ww.schritte(o_['q'], g_(laden=la_, eta=float(E.get('eta') or 1.0), kwh=sum(d_['kw'] for d_ in L) * 0.25), frei_, weitblick(E0, o_, jetzt).get('tage'), TZ)
        ww.sonne_dazu(S, g_(), la_)
        ww.mengen_dazu(S, o_['preis'], r_['netz'], frei_, ev_)   # AKKU_MENGE_V1: der Preis, den der Mensch liest
        if o_.get('einsp') is not None:   # EINSPEISE_WERT_V1, wie stromheizung_einplanen
            kwh_ = sum(d_['kw'] for d_ in L) * 0.25
            for k_, x_ in enumerate(frei_):   # HEIZSTAB_FREI_V1: auch hier mit dem Anteil des Heizstabs
                n_ = min(max(0.0, float(x_)), kwh_)
                if n_ > 1e-6:
                    S[k_]['verg'] = einsp_entgang(o_['einsp'], k_, float(x_), n_) / n_
        if E.get('anschluss_last_kw') is not None:   # GRENZE_STROMHEIZUNG_V1
            from basis import anschluss as _an
            from basis import stromheizung as _sh
            S = _sh.platz(S, [(r_['haushalt'][k_] + r_['wp_el'][k_] + r_['auto'][k_] - r_['pv'][k_]) / DT_H for k_ in range(len(o_['q']))], _an.plan_kw(E['anschluss_last_kw']))
        m_ = ww.merker_lesen(heim); E['wasser_ein'] = dict(ww.eingaenge(L, Z, m_, E.get('zusatz_last')), zeigt=_gt_nur_zeigen())   # MIT_APP_V1: was die Rechnung hier wusste, fuer basis/mitapp.py
        lagen_ = []; gelesen_ = {}; weg_ = _gt_weg(E, jetzt); zeigt_ = _gt_nur_zeigen(); scharf_ = {d_['stellweg']: bool(_ss_scharf(d_['stellweg'])) for d_ in L}; ohne_ = E.get('last_ohne')
        def verlauf_(e_, ab_):   # je Plan nur einmal aus Home Assistant
            if (e_, ab_) not in gelesen_: gelesen_[e_, ab_] = _gt_wasser_verlauf(ha, Z, e_, ab_, jetzt)
            return gelesen_[e_, ab_]
        rechne_ = lambda **k_: ww.rechnen(L, Z, m_, jetzt, S, ev_, len(o_['q']), scharf_.get, weg_, verlauf_, zeigen=zeigt_, ohne=ohne_, **k_)
        A, M = rechne_(lagen=lagen_)
        vor_ = dict(E.get('zusatz_last') or {}); qe = _q_epochen(o_['q'])
        def status_(A, wie=''):
            fehl_ = [a_['fehler'] for a_ in A.values() if a_.get('fehler')]
            return 'FEHLER: %s' % fehl_[0] if fehl_ else 'OK: %d Ger\u00e4te, %.1f kWh in 48 h%s' % (len(A), sum(a_['kwh_48h'] for a_ in A.values()), wie)
        def dazu_(A):
            zus = dict(vor_)
            for a_ in A.values():
                for t_, x_ in zip(qe, a_.get('last') or []):
                    if x_ > 0:
                        zus[t_] = zus.get(t_, 0.0) + x_
            return zus
        def waehlen_(wahl):   # FAHRPLAN_V1: die gemeinsame Rechnung (vt_16) hat gewaehlt -> was in E kommt, was danach zu merken ist
            l_ = []; A1, M1 = rechne_(wahl={i_: p_['u'] for i_, p_ in wahl.items()}, lagen=l_); war_ = {x_['id']: x_['plan']['verboten'] for x_ in lagen_}
            if any(x_['plan']['verboten'] > war_.get(x_['id'], 0.0) + 0.02 for x_ in l_): return None   # OHNE_NETZ_V1: ein Geraet vor ihm in der Reihe naehme ihm die Sonne, und es zoege Strom aus dem Netz
            return {'zusatz_last': dazu_(A1), 'wasser': dict((a_['stellweg'], a_) for a_ in A1.values()), 'wasser_status': status_(A1, ' . gemeinsam')}, M1
        E['zusatz_last'] = dazu_(A)
        E['wasser'] = dict((a_['stellweg'], a_) for a_ in A.values())
        E['wasser_status'] = status_(A)
        merken_ = lambda M_: ww.merker_schreiben(heim, {'fassung': ww.FASSUNG, 'dinge': M_}) if schreiben else None
        merken_(M)
        if any(not d_['netz'] for d_ in L): gem_geber_weg('heizung')   # OHNE_NETZ_V1: das Warmwasser rechnet mit der Sonne, die die Heizungen von vorher uebrig liessen; heizten sie jetzt anders, zoege es Netzstrom
        if lagen_:   # was die anderen Geraete ziehen, bleibt; der Strom dieser hier kommt aus dem gewaehlten Plan
            gem_geber_melden('wasser', jetzt, S, [{'name': x_['id'], 'kw': x_['kw'], 'plan': x_['plan'], 'antwort': (lambda pr_, x_=x_: ww.fahrplan(x_, pr_))} for x_ in lagen_], vor_ if len(lagen_) == len(L) else dazu_({i_: a_ for i_, a_ in A.items() if str(i_) not in {x_['id'] for x_ in lagen_}}), E['zusatz_last'], waehlen_, merken_)
    except Exception as e_:
        E['wasser_status'] = ('FEHLER: %s: %s' % (type(e_).__name__, e_))[:160]


def wasser_statt_heizstab(er):
    """BOILER_EINMAL_V1 (Paket 58): ist der Heizstab dieses Hauses der Elektroboiler, den die App als Geraet vorausplant (Vorlage elektroboiler, eingeschaltet; am Platz heizstab oder an seinem Schalter oder Zaehler)? Ein Heizstab im Pufferspeicher nie: er ist ein
    anderer. er: die Erzeuger von lese_eingaenge. Wirft nie (dann False: wie bisher)."""
    try:
        D_ = _VT_ANLAGE.dinge(); pu_ = {str(d_['id']) for d_ in D_ if d_.get('platz') == 'puffer'}
        if not _GT_WASSER or any(e_['platz'] == 'heizstab' and pu_ & {str(x_) for x_ in e_.get('kette') or [e_.get('speicher')]} for e_ in er):
            return False
        def ent_(d_):   # Schalter und Messungen eines Dings
            g__ = d_.get('geraet') or {}; m_ = (g__.get('leistung') or {}).get('messung')
            return {x_ for x_ in [y_ for r_ in (d_.get('rollen') or {}).values() for y_ in (r_ if isinstance(r_, list) else [r_.get('entity_id')] if isinstance(r_, dict) else [r_])] + (m_ if isinstance(m_, list) else [m_]) + [k_.get('entity') for k_ in (g__.get('schalten') or {}).get('kontakte') or []] if isinstance(x_, str)}
        stab_ = set().union(*[ent_(d_) for d_ in D_ if d_.get('platz') == 'heizstab'])
        for d_ in D_:
            if d_.get('platz') != 'heizstab' and not ent_(d_) & stab_:   # ein anderer Boiler, etwa in der Kueche
                continue
            if isinstance(d_.get('geraet'), dict) and d_['geraet'].get('vorlage') == 'elektroboiler' and _ss_scharf(_VT_ANLAGE.geraet(d_['id']).get('stellweg') or _GT_DING_VOR + str(d_['id'])):
                return True
    except Exception:
        pass
    return False


def _gt_gemeldet(z_):
    """wann der Fuehler sich zuletzt gemeldet hat (last_reported, bei aelterem Home Assistant last_updated) -> Zeit | None"""
    for k_ in ('last_reported', 'last_updated'):
        try:
            return dt.datetime.fromisoformat(str((z_ or {})[k_]).replace('Z', '+00:00')).astimezone(TZ)
        except Exception:
            continue
    return None


def _gt_wasser_verlauf(ha, Z, eid, ab, jetzt):
    """WARMWASSER_PLAN_V1: der Verlauf eines Fuehlers als [(Zeit, Grad Celsius | None)] oder None (nicht lesbar: dann gilt nichts als erledigt)"""
    from basis import warmwasser as ww
    try:
        u_ = ((Z.get(eid) or {}).get('attributes') or {}).get('unit_of_measurement')   # FUEHLER_F_V1: die Geschichte traegt keine Einheit
        R_ = [(t_, ww.temperatur({eid: {'state': w_, 'attributes': {'unit_of_measurement': u_}}}, eid)) for t_, w_ in ha.history(eid, ab, jetzt)]
        return ww.bis_gemeldet(R_, _gt_gemeldet(Z.get(eid)), jetzt)   # FUEHLER_STEHT_V1
    except Exception:
        return None


_GT_WASSER_ZUSAETZE = ('t_c', 'reicht_bis', 'verbrauch_kwh_tag', 'verbrauch_quelle', 'kw', 'kwh_48h', 'sonne_kwh_48h', 'gezaehlt', 'hygiene')   # muss treiber_geraet.WASSER_ZUSAETZE kennen (Gate geraete_kette); dazu ziel_c und urlaub, nur wo sie gelten


def _gt_wasser(E, out, a, g):
    """WARMWASSER_PLAN_V1: zwei Zeilen (dieses Viertel, das naechste) aus wasser_einplanen. Ohne Rechnung: die Warmwasser-Waermepumpe folgt wie vorher dem gemessenen Ueberschuss, der Boiler bleibt an (FEHLER)."""
    a_ = (E.get('wasser') or {}).get(g.get('stellweg'))
    if a_ is None or a_.get('fehler'):
        if g.get('vorlage') == 'ww_waermepumpe':
            return _gt_ww_wp(E, out, a, g)
        raise ValueError((a_ or {}).get('fehler') or E.get('wasser_status') or 'nicht gerechnet')
    zus = [dict(((k_, a_[k_]) for k_ in _GT_WASSER_ZUSAETZE if a_.get(k_) is not None), **({'ziel_c': c_} if c_ is not None else {})) for c_ in a_['ziel_c']]
    z1 = _gt_zeile(out, a_['wort'], a_['grund'], zus[0])
    if (a_['naechstes'], a_['ziel_c'][1]) == (a_['wort'], a_['ziel_c'][0]) or not _GT_ZWEI_VIERTEL:
        return z1
    m_ = _ab_plus15(z1['ab'])
    return [dict(z1, bis=m_), dict(_gt_zeile(out, a_['naechstes'], a_['naechster_grund'], zus[1]), ab=m_)]


_GT_WAERME_ZUSAETZE = ('bauart', 'inhalt_pct', 'kw', 'kwh_48h', 'sonne_kwh_48h', 'fehlt_kwh_48h', 'bedarf_quelle', 'gezaehlt')   # muss treiber_geraet.WAERME_ZUSAETZE kennen, sonst lehnt der Treiber jede Zeile ab (Gate geraete_kette)


def _gt_stromheizung(E, out, a, g):
    """STROMHEIZUNG_PLAN_V1: zwei Zeilen (dieses Viertel, das naechste, jede mit ihrem Satz) aus stromheizung_einplanen. Ohne Rechnung wirft es (Stellweg FEHLER, Grundzustand)."""
    a_ = (E.get('stromheizung') or {}).get(g.get('stellweg'))
    if a_ is None:
        raise ValueError(E.get('stromheizung_status') or 'nicht gerechnet')
    zus = dict((k_, a_[k_]) for k_ in _GT_WAERME_ZUSAETZE)
    z1 = _gt_zeile(out, a_['wort'], a_['grund'], zus)
    if a_['naechstes'] == a_['wort'] or not _GT_ZWEI_VIERTEL:
        return z1
    m_ = _ab_plus15(z1['ab'])
    return [dict(z1, bis=m_), dict(_gt_zeile(out, a_['naechstes'], a_['naechster_grund'], dict(zus)), ab=m_)]


def _gt_motor_ordner():
    """EINMAL_PLAN_V1: der Ordner des Motors wie der Treiber (TREIBER_MOTOR_ORDNER), in der App sonst neben ANLAGE_DIR, sonst ~/motor."""
    e_ = os.environ.get('TREIBER_MOTOR_ORDNER')
    if e_:
        return e_
    ad = os.environ.get('ANLAGE_DIR')
    if ad:
        return os.path.join(os.path.dirname(os.path.abspath(ad)), 'motor')
    return os.path.join(os.path.expanduser('~'), 'motor')


def _gt_nur_zeigen():
    """WUERDE_LADEN_V1: zeigt die App gerade nur an (not_aus.json, art nur_zeigen)? Nur fuer die Anzeige. Wirft nie (dann False)."""
    try:
        with open(os.path.join(_gt_motor_ordner(), 'not_aus.json'), encoding='utf-8') as fh:
            return json.load(fh).get('art') == 'nur_zeigen'
    except Exception:
        return False


def _gt_anmeldungen():
    """EINMAL_PLAN_V1: {stellweg: {seit, fertig_bis}} aus anmeldung.json; fehlt, kaputt, fremd, zu gross, Verweis -> {} (keine Anmeldung: 'frei')."""
    p = os.path.join(_gt_motor_ordner(), _GT_ANM_DATEI)
    try:
        if os.path.islink(p):
            return {}
        with open(p, 'rb') as fh:
            roh = fh.read(_GT_ANM_MAX_BYTES + 1)
        if len(roh) > _GT_ANM_MAX_BYTES:
            return {}
        j = json.loads(roh.decode('utf-8'))
    except Exception:
        return {}
    if not isinstance(j, dict) or j.get('fassung') != _GT_ANM_FASSUNG or not isinstance(j.get('stellwege'), dict):
        return {}
    return dict((k, v) for k, v in j['stellwege'].items() if isinstance(v, dict) and isinstance(v.get('seit'), str))


def _gt_wert(v, wo):
    """Zahl oder Verweis (der Planer liest keinen Verweis: dessen vorgabe) -> float; sonst ValueError."""
    x = v.get('vorgabe') if isinstance(v, dict) else v
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise ValueError('%s %r: erwartet eine Zahl (bei einem Verweis seine vorgabe)' % (wo, v))
    return float(x)


def _gt_frist_uhr(z, v, s0, jetzt, frist=None):
    """FRIST_REGEL_V1 (gleich im Treiber: basis/treiber_geraet.py frist_uhr): das naechste Ende nach der Anmeldung s0; ziel.fertig_regeln [{ab, bis}] -- die Regel
    mit dem letzten 'ab' vor der Anmeldung (vor dem ersten: die letzte vom Vortag), sonst die Uhrzeit v. Schon vorbei -> das naechste ab jetzt.
    frist (FRIST_WEITER_V1, iso): die naechste zu schaffende Frist aus der Anmeldung; sie gilt mit Regeln, bis sie vorbei ist."""
    def uhr(x, wo):
        try:
            h, m = [int(y) for y in str(x).split(':')[:2]]
            assert 0 <= h < 24 and 0 <= m < 60
        except Exception:
            raise ValueError('%s %r ist keine Uhrzeit HH:MM' % (wo, x))
        return h, m
    R = z.get('fertig_regeln') if _GT_FRIST_REGEL and isinstance(z.get('fertig_regeln'), list) else []
    if not R and _GT_START_ZEITEN and z.get('start_zeiten') and isinstance(v, str):   # START_ZEITEN_V1: auch die Frist einer einzelnen Uhrzeit darf auf den naechsten Tag ruecken
        R = [{'ab': '00:00', 'bis': v}]
    L = sorted((uhr(r['ab'], 'ziel.fertig_regeln ab'), uhr(r['bis'], 'ziel.fertig_regeln bis')) for r in R)
    if L and isinstance(frist, str) and frist:
        try:
            f = dt.datetime.fromisoformat(frist).astimezone(TZ)
        except ValueError:
            f = jetzt   # unlesbar: wie ohne (der Treiber ebenso)
        if f.timestamp() > jetzt.timestamp():
            return f
    for x in (s0.astimezone(TZ), jetzt.astimezone(TZ)):   # ECHTE_ZEIT_V1: die Uhrzeit gilt in Ortszeit
        h, m = ([b for a, b in L if a <= (x.hour, x.minute)] or [L[-1][1]])[-1] if L else uhr(v, 'ziel.fertig_bis')
        k = x.replace(hour=h, minute=m, second=0, microsecond=0, fold=0)
        if k.timestamp() <= x.timestamp():
            k = (x + dt.timedelta(days=1)).replace(hour=h, minute=m, second=0, microsecond=0, fold=0)
        if k.timestamp() > jetzt.timestamp():
            break
    return k


def _gt_fertig_bis(z, anm, jetzt):
    """die Anmeldung zuerst (fertig_bis iso), sonst ziel.fertig_bis 'HH:MM' (Verweis: vorgabe) -- das naechste nach der Anmeldung (wie der Treiber)."""
    fb = anm.get('fertig_bis')
    if isinstance(fb, str) and fb:
        return dt.datetime.fromisoformat(fb).astimezone(TZ)
    v = z.get('fertig_bis')
    s0 = dt.datetime.fromisoformat(anm['seit']).astimezone(TZ) if anm.get('seit') else jetzt
    h_ = z.get('anmeldung_helfer')
    if _GT_FRIST_FELD and isinstance(v, dict) and _FR_HA is not None and (h_ or not (_GT_FRIST_REGEL and z.get('fertig_regeln'))):   # FRIST_FELD_V1
        try:
            if h_ and str(_FR_HA.state(h_['entity'])['state']).lower() != 'on':
                raise ValueError('im Popup nicht angemeldet')
            f_ = str(_FR_HA.state(v['entity'])['state']).strip()
            if len(f_) >= 16:   # Datum mit Uhrzeit: nach der Anmeldung gilt es genau, davor zaehlt nur die Uhrzeit
                d_ = dt.datetime.strptime(f_[:16].replace('T', ' '), '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
                if d_ > (jetzt if h_ else s0):
                    return d_
                if h_:
                    raise ValueError('Datum im Popup abgelaufen')
                f_ = f_[11:16]
            h__, m__ = [int(x) for x in f_.split(':')[:2]]
            if not (0 <= h__ < 24 and 0 <= m__ < 60):
                raise ValueError('keine Uhrzeit')
            v = f_
        except Exception:
            pass   # unlesbar: die feste Uhrzeit (wie der Treiber)
    v = v.get('vorgabe') if isinstance(v, dict) else v
    return _gt_frist_uhr(z, v, s0, jetzt, anm.get('frist'))


def _gt_optimierung():
    """E5: ziel('optimierung') aus basis.anlage; fehlt das Ziel (Katalog vor V37): kosten; ein Wert, den der Katalog nicht kennt: netz (fail-safe)."""
    f = getattr(_VT_ANLAGE, 'ziel', None)
    if f is None:
        return 'kosten'
    try:
        return f('optimierung')
    except KeyError:
        return 'kosten'
    except Exception:
        return 'netz'


def _gt_dauer_gilt(g, anm):
    """traegt die Anmeldung die Dauer genau dieses Laufs? LAUF_DAUER_V1: das Geraet nennt sein Programm; GERAET_MELDET_V1, LAENGE_V1: sie kommt vom Geraet oder vom Menschen. Rein."""
    return isinstance((g.get('schalten') or {}).get('programm'), dict) or bool(_GT_LAUF_ANGABE and anm.get('dauer_von'))


def _gt_lauf_kwh(anm):
    """GERAET_MELDET_V1: der gelernte Verbrauch genau dieses Laufs (Programm, Einstellungen, Laenge) aus der Anmeldung -> kWh | None. Rein."""
    x = anm.get('kwh') if _GT_LAUF_ANGABE else None
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and 0 < x <= 20 else None


def _gt_fristen(E, out, a, g, anm):
    """FRIST_WAHL_V1: [[Frist iso, so viel ct weniger als mit der jetzigen], ...] fuer die anderen Zeiten der Regeln je Tageszeit; beide Seiten gleich gerechnet (Preis und Ueberschuss,
    ohne Akku -- der macht den Unterschied eher kleiner). None: hier gibt es nichts zu waehlen. Wirft nie."""
    try:
        z = g.get('ziel') or {}
        if not _GT_FRIST_WAHL or not isinstance(z.get('fertig_regeln'), list) or anm.get('von') != 'erkannt' or anm.get('fertig_bis') or _gt_popup(a, g) is not None:
            return None
        jetzt = (out.get('jetzt') or out['q'][0]).astimezone(TZ)
        kostet = lambda fb: (_gt_einmal(E, out, a, g, dict(anm, fertig_bis=iso(fb)))[0].get('zusatz') or {}).get('kosten_eur')   # noqa: E731
        fb0 = _gt_fertig_bis(z, anm, jetzt)
        k0 = kostet(fb0)
        r = []
        for x in sorted({str(y['bis']) for y in z['fertig_regeln']}):
            h, m = [int(y) for y in x.split(':')[:2]]
            fb = jetzt.replace(hour=h, minute=m, second=0, microsecond=0, fold=0)
            fb = fb + dt.timedelta(days=1) if fb.timestamp() <= jetzt.timestamp() else fb
            if abs(fb.timestamp() - fb0.timestamp()) >= 60 and fb.timestamp() <= out['q'][-1].timestamp() + 900:   # weiter als der Plan reicht: keine Zahl
                k = kostet(fb)
                if k is not None and k0 is not None:
                    r.append([iso(fb), round(100.0 * (k0 - k))])
        return sorted(r)
    except Exception:
        return []


def _gt_einmal_alle(E, out, a, anm):   # TEILEN_V1 (V151): die angemeldeten Geraete gemeinsam -- das groesste (kwh) zuerst, sein Lauf geht vom Ueberschuss ab
    """-> {stellweg: [Zeilen] | Exception}. Nur Geraete mit ziel.art einmal, modus in _GT_EINMAL_MODI und Anmeldung. Die Eingangsreihe R['export']
    bleibt unberuehrt (eigene Liste belegt; der Kern laeuft je Plan zweimal)."""
    L = []
    for gid, _platz, g, fehler in _gt_geraete():
        name = g.get('stellweg') or (_GT_DING_VOR + str(gid))
        zi = g.get('ziel') if isinstance(g.get('ziel'), dict) else {}
        if fehler is None and zi.get('art') == 'einmal' and zi.get('modus') in _GT_EINMAL_MODI and (name in anm or _gt_popup(a, g) is not None):
            try:
                k_ = float((_gt_gelernt(a, g) or (zi.get('kwh'), None))[0] or 0.0)
            except (TypeError, ValueError):
                k_ = 0.0
            L.append((0 if _gt_popup(a, g) is not None else 1, -k_, str(name), g))   # POPUP_PLAN_V1: die Popup-Starts stehen fest, sie zuerst
    L.sort(key=lambda x: (x[0], x[1], x[2]))
    belegt = [0.0] * len(out['q'])
    r = {}
    for _p, _k, name, g in L:
        try:
            r[name] = _gt_einmal(E, out, a, g, anm.get(name) or {'seit': None, 'fertig_bis': None}, belegt)
        except Exception as e_:
            r[name] = e_
    r.update((k, v) for k, v in (E.get('_gem_zeilen') or {}).items() if k in r)   # GEMEINSAM_GERAETE_V1 (vt_14): der Start aus der gemeinsamen Rechnung; ohne sie wie bisher
    for _p, _k, name, g in L:   # FRIST_WAHL_V1
        fr_ = _gt_fristen(E, out, a, g, anm[name]) if name in anm and isinstance(r.get(name), list) else None
        if fr_ is not None:   # frist_ab: mit welcher Frist gerechnet ist; hat der Mensch seitdem eine andere gewaehlt, wartet der Treiber auf den neuen Plan. Die gemeinsame Rechnung las die Anmeldung frueher
            ab_ = E['_gem_frist_ab'].get(name) if name in (E.get('_gem_zeilen') or {}) and isinstance(E.get('_gem_frist_ab'), dict) else anm[name].get('frist_ab')
            r[name] = [dict(x_, zusatz=dict(x_.get('zusatz') or {}, fristen=fr_, frist_ab=ab_)) for x_ in r[name]]
    return r


def _gt_popup(a, g):
    """POPUP_PLAN_V1 (V153): die Empfehlung des Popups fuer dieses Geraet, wenn es dort angemeldet ist -> dict | None. Wirft nie."""
    try:
        z_ = g.get('ziel') if isinstance(g.get('ziel'), dict) else {}
        p_ = z_.get('profil')
        if not p_ and isinstance(z_.get('anmeldung_helfer'), dict) and z_['anmeldung_helfer'].get('entity'):   # angemeldet ueber den Popup-Schalter: Profil = Name des Geraets
            p_ = g.get('name')
        if not _GT_POPUP or not isinstance(p_, str) or not p_ or not isinstance(a, dict):
            return None
        e_ = (a.get('geraete') or {}).get(p_)
        return e_ if isinstance(e_, dict) and e_.get('angemeldet') is True else None
    except Exception:
        return None


def _gt_popup_fehlt(a, g):
    """TEIL_FEHLT_V1: wird dieses Geraet im Popup angemeldet, und geraete() ist in diesem Lauf gescheitert? Dann ist 'nicht angemeldet' geraten. Rein."""
    z = g.get('ziel') if isinstance(g.get('ziel'), dict) else {}
    return bool(z.get('profil') or z.get('anmeldung_helfer')) and a.get('geraete') is None and str(a.get('geraete_status') or '').startswith('FEHLER')


def _gt_gelernt(a, g):
    """GELERNT_VOR_SCHAETZUNG_V1: (kwh, dauer_min) aus den gemessenen Laeufen dieses Geraets | None (dann gilt die Schaetzung im Ziel). Wirft nie."""
    try:
        z_ = g.get('ziel') if isinstance(g.get('ziel'), dict) else {}
        e_ = (a.get('geraete') or {}).get(z_.get('profil') or g.get('name')) if _GT_GELERNT and isinstance(a, dict) else None
        if not isinstance(e_, dict) or not e_.get('programm') or e_.get('fehler') or e_.get('gebucht'):   # gebucht: ein Fenster, kein gemessener Lauf
            return None
        w_ = [e_.get('energie_kwh'), e_.get('dauer_min')]
        if any(isinstance(x_, bool) or not isinstance(x_, (int, float)) or not math.isfinite(x_) or x_ <= 0 for x_ in w_):
            return None
        return float(w_[0]), float(w_[1])
    except Exception:
        return None


def _gt_popup_zeilen(out, g, e, belegt):
    """POPUP_PLAN_V1 (V153): die Zeilen aus der Empfehlung e des Popups -- 'aus' bis zum Start, 'gern' fuer den Lauf; ohne Start 'gern' ab jetzt."""
    z = g.get('ziel') or {}
    q = out['q']; R = out['R']; n = len(q); q0 = q[0]
    d_ = e.get('dauer_min')
    dauer = float(d_) if isinstance(d_, (int, float)) and not isinstance(d_, bool) and d_ > 0 else _gt_wert(z.get('dauer_min', _GT_DAUER_MIN), 'ziel.dauer_min')
    k_ = e.get('energie_kwh')
    kwh = float(k_) if isinstance(k_, (int, float)) and not isinstance(k_, bool) and k_ >= 0 else _gt_wert(z.get('kwh'), 'ziel.kwh')
    lq = max(1, int(math.ceil(dauer / 15.0 - 1e-9)))
    e_q = kwh / lq
    st_ = dt.datetime.fromisoformat(e['start']).astimezone(TZ) if isinstance(e.get('start'), str) and e.get('start') else None
    if st_ is None or st_ < q0:
        st_ = q0
        gr = 'Start jetzt (Popup: %s)' % (e.get('kurz') or 'kein Start im Fenster')
    else:
        gr = 'Start %s laut Popup' % st_.strftime('%H:%M')
    en_ = echt_plus(st_, dauer)
    ko_ = e.get('kosten_eur')
    Z = {'start': iso(st_), 'ende': iso(en_), 'kosten_eur': round(float(ko_), 2) if isinstance(ko_, (int, float)) and not isinstance(ko_, bool) else None}
    j = 0
    while j < n and q[j] + dt.timedelta(minutes=15) <= st_:
        j += 1
    if belegt is not None and e.get('fest_quelle') not in ('laeuft', 'gelaufen'):   # TEILEN_V1: dieser Lauf nimmt seine PV aus dem Ueberschuss (Zweitpruefer: nicht, wenn er schon laeuft oder lief)
        for k in range(j, min(n, j + lq)):
            belegt[k] += min(e_q, max(0.0, float(R['export'][k]) - belegt[k]))
    L = []
    if st_ > q0:
        L.append({'ab': iso(q0), 'bis': iso(st_), 'wort': 'aus', 'zusatz': dict(Z), 'grund': gr})
    L.append({'ab': iso(st_), 'bis': iso(max(en_, echt_plus(st_, 15))), 'wort': 'gern', 'zusatz': dict(Z), 'grund': gr})
    return L


def _gt_export_ohne(E, out):
    """APP_ERWARTUNG_V1 -> der Ueberschuss je Viertel ohne die Laeufe der angemeldeten Geraete, die schon im Plan stehen (vt_06 _app_fest): sonst naehme sich ein Lauf die eigene Sonne weg und
    spraenge von Plan zu Plan. Alle, nicht nur dieses: was die anderen nehmen, traegt _gt_einmal_alle selbst in belegt ein. Aus dem Netz oder dem Akku kam, was die Sonne nicht deckte. Rein."""
    R = out['R']; ex = [float(x) for x in R['export']]; L = [d for d in (E.get('_app_fest') or {}).values() if d]
    for k, t in enumerate(out['q'] if L else ()):
        x = sum(d.get(int(t.timestamp()), 0.0) for d in L)
        if x > 0: ex[k] += x if ex[k] > 0 else max(0.0, x - float(R['netz'][k]) - float(R['akku_aus'][k]))
    return ex


def _gt_einmal(E, out, a, g, anm, belegt=None):
    """EINMAL_PLAN_V1: die Zeilen eines Geraets start_planen mit Anmeldung anm -> [Zeile, ...]. Rein (bis auf die Uhr des Plans).
    TEILEN_V1 (V151): belegt (Liste je Viertel, kWh) -- die PV, die schon ein anderes angemeldetes Geraet nimmt; der gewaehlte Lauf traegt sich ein.
    POPUP_PLAN_V1 (V153): im Popup angemeldet (ziel.profil) -> die Zeilen aus seiner Empfehlung."""
    pe_ = _gt_popup(a, g)
    if pe_ is not None:
        return _gt_popup_zeilen(out, g, pe_, belegt)
    z = g.get('ziel') or {}
    q = out['q']; R = out['R']; pr = out['preis']
    n = len(q)
    q0 = q[0]
    jetzt = out.get('jetzt') or q0
    fb = _gt_fertig_bis(z, anm, jetzt)
    gl_ = _gt_gelernt(a, g)   # GELERNT_VOR_SCHAETZUNG_V1
    dauer = gl_[1] if gl_ else _gt_wert(z.get('dauer_min', _GT_DAUER_MIN), 'ziel.dauer_min')
    dp_ = anm.get('dauer_min') if _GT_LAUF_DAUER and _gt_dauer_gilt(g, anm) else None   # LAUF_DAUER_V1: die gemessene Laufzeit des gewaehlten Programms (Treiber -> Motor)
    if isinstance(dp_, (int, float)) and not isinstance(dp_, bool) and 0 < dp_ <= 1440:
        dauer = float(dp_)
    kwh = _gt_lauf_kwh(anm) or (gl_[0] if gl_ else _gt_wert(z.get('kwh'), 'ziel.kwh'))
    if not dauer > 0 or kwh < 0:
        raise ValueError('ziel.dauer_min %r / kwh %r ungueltig' % (dauer, kwh))
    lq = max(1, int(math.ceil(dauer / 15.0 - 1e-9)))
    eig = (E.get('_app_fest') or {}).get(g.get('stellweg')) or {}   # APP_ERWARTUNG_V1: steht der Lauf schon im Plan, rechnet auch die Wahl mit seiner Form
    form = [x for _t, x in sorted(eig.items())] if len(eig) == lq and sum(eig.values()) > 0 else [1.0] * lq
    e_q = [x * kwh / sum(form) for x in form]
    frist = echt_plus(fb, -dauer)
    opt = _gt_optimierung()
    ev = float(P.get('einspeisung_eur') or 0.0)
    best = None; je = {}; ueb = _gt_export_ohne(E, out)
    for j in _gt_fenster_wahl(g, [j for j in range(n - lq + 1) if j == 0 or q[j] <= frist], q, lq):   # FENSTER_WAHL_V1
        kosten = netz = 0.0
        for k in range(j, j + lq):
            ex_ = max(0.0, ueb[k] - (belegt[k] if belegt is not None else 0.0)); pv = min(e_q[k - j], ex_)
            rest = e_q[k - j] - pv
            kosten += (pv * ev if out.get('einsp') is None else einsp_entgang(out['einsp'], k, ex_, pv)) +   \
                rest * float(pr[k]) / 100.0
            netz += rest
        m = (round(netz, 6), round(kosten, 6)) if opt == 'netz' else (round(kosten, 6),)
        je[j] = (m, j, kosten)
        if best is None or m < best[0]:
            best = je[j]
    if eig and belegt is not None and best is not None:   # der angesagte Start bleibt, solange ein anderer nicht deutlich besser ist (wie in der gemeinsamen Rechnung)
        t_ = _gem_ansage(g.get('stellweg'), jetzt, anm.get('seit'), anm.get('frist_ab')); alt_ = None if t_ is None else je.get(int((t_ - q0.timestamp()) // 900))
        if alt_ is not None and alt_[0][0] <= best[0][0] + (0.1 * kwh if opt == 'netz' else GER_MIN_GEWINN_EUR):
            best = alt_
    zus = lambda st_, en_, ko_: {'start': iso(st_), 'ende': iso(en_), 'kosten_eur': None if ko_ is None else round(ko_, 2)}   # noqa: E731
    if best is None or frist < q0:   # die Frist ist schon vorbei (oder kein Viertel passt): ab jetzt
        en = max(fb, echt_plus(q0, 15))
        if belegt is not None:   # TEILEN_V1 (Zweitpruefer 20.12.): auch der Lauf ab jetzt nimmt seine PV aus dem Ueberschuss
            for k in range(0, min(n, lq)):
                belegt[k] += min(e_q[k], max(0.0, ueb[k] - belegt[k]))
        return [{'ab': iso(q0), 'bis': iso(en), 'wort': 'gern', 'zusatz': zus(q0, echt_plus(q0, dauer), None),
                 'grund': 'Frist: Start jetzt, fertig bis %s' % fb.strftime('%H:%M')}]
    _m, j, ko = best
    if belegt is not None:   # TEILEN_V1: dieser Lauf nimmt seine PV aus dem Ueberschuss
        for k in range(j, min(n, j + lq)):
            belegt[k] += min(e_q[k - j], max(0.0, ueb[k] - belegt[k]))
    st_ = q[j]
    en_ = echt_plus(st_, dauer)
    Z = zus(st_, en_, ko)
    gr = 'Start %s, fertig bis %s (%.2f EUR%s)' % (st_.strftime('%H:%M'), fb.strftime('%H:%M'), ko, ', wenig Netzstrom' if opt == 'netz' else '')
    L = []
    if j > 0:
        L.append({'ab': iso(q0), 'bis': iso(st_), 'wort': 'aus', 'zusatz': dict(Z), 'grund': gr})
    bis_lauf = q[j + lq] if j + lq < n else echt_plus(st_, 15 * lq)
    L.append({'ab': iso(st_), 'bis': iso(bis_lauf), 'wort': 'gern', 'zusatz': dict(Z), 'grund': gr})
    if frist > bis_lauf:   # die Frist liegt nach dem Ende: ab ihr noch einmal gern (falls das Geraet nicht gestartet ist)
        L.append({'ab': iso(frist), 'bis': iso(fb), 'wort': 'gern', 'zusatz': dict(Z), 'grund': 'Frist: Start spaetestens %s' % frist.strftime('%H:%M')})
    return L


# ---------------- FRIST_V1 (V147): Aufgabe mit Frist im Weitblick ----------------
def _fr_pfad():
    return _FR_DATEI or os.path.join(HOME, 'verteiler', 'frist.json')


def _fr_lesen():
    try:
        with open(_fr_pfad()) as fh:
            j_ = json.load(fh)
        return j_ if isinstance(j_, dict) else {}
    except FileNotFoundError:
        return {}
    except Exception:
        return {}   # kaputt -> wie unbekannt: faellig (fail-safe fuer die Aufgabe)


def _fr_schreiben(D):
    if not _FR_SCHREIBEN:   # Zweitpruefung B4: --probe und Laeufe ohne --apply schreiben nicht
        return
    p_ = _fr_pfad()
    os.makedirs(os.path.dirname(p_), exist_ok=True)
    with open(p_ + '.neu', 'w') as fh:
        json.dump(D, fh, sort_keys=True)
    os.replace(p_ + '.neu', p_)


def _fr_uhr(v):
    v = v.get('vorgabe') if isinstance(v, dict) else v
    try:
        h, m = [int(x) for x in str(v).split(':')[:2]]
        assert 0 <= h < 24 and 0 <= m < 60
        return h, m
    except Exception:
        raise ValueError('ziel.fertig_bis %r ist keine Uhrzeit HH:MM' % (v,))


def _fr_stunden(E, out, jetzt):
    """[(beginn, ueberschuss_kwh, preis_ct|None, guete)] je ganze Stunde ab der laufenden -- aus dem Weitblick, sonst aus dem 48-h-Plan."""
    wb = E.get('weitblick') or {}
    L = []
    h0 = jetzt.astimezone(TZ).replace(minute=0, second=0, microsecond=0)
    for tg in wb.get('tage') or []:
        try:
            d = dt.date.fromisoformat(tg['datum'])
        except Exception:
            continue
        for h in range(24):
            ue = (tg.get('ueberschuss_h') or [None] * 24)[h]
            if ue is None:
                continue
            b = dt.datetime(d.year, d.month, d.day, h, tzinfo=TZ)
            if b < h0:
                continue
            pr = (tg.get('preis_h') or [None] * 24)[h]
            L.append((b, max(0.0, float(ue)), None if pr is None else float(pr), tg.get('guete') or 'grob'))
    if L:
        return sorted(L, key=lambda x: x[0]), 'Weitblick'
    q = out['q']; R = out['R']; pr = out['preis']; je = {}
    for i, t in enumerate(q):
        b = t.astimezone(TZ).replace(minute=0, second=0, microsecond=0)
        z = je.setdefault(b, [0.0, []])
        z[0] += max(0.0, float(R['export'][i])); z[1].append(float(pr[i]))
    return [(b, je[b][0], sum(je[b][1]) / len(je[b][1]), 'fein') for b in sorted(je)], '48-h-Plan (%s)' % (wb.get('status') or 'kein Weitblick')


def _fr_bestaetigt(g, st_, en_, dauer):
    """FRIST_V1 (Zweitpruefung B2): lief der Lauf wirklich? Die Minuten 'on' des ersten Kontakts in der HA-Geschichte [start, ende].
    -> (True|False|None, text); None = nicht messbar (ohne HA, ohne Kontakt, Geschichte unlesbar)."""
    ha = _FR_HA
    k_ = ((g.get('schalten') or {}).get('kontakte') or [{}])[0].get('entity')
    if ha is None or not k_:
        return None, 'nicht gemessen (%s)' % ('ohne HA' if ha is None else 'ohne Kontakt')
    try:
        R_ = ha.history(k_, st_, en_)
    except Exception as e_:
        return None, ('nicht lesbar (%s)' % e_)[:80]   # NACHWEIS_LESBAR_V1 (Paket 52): der Anfang sagt es, nicht der Text der Ausnahme
    if _FR_HALTEN and not any(str(w_) in ('on', 'off') for _t, w_ in R_):   # z. B. im Recorder ausgeschlossen: nichts gemessen ist nicht 'nicht gelaufen' (sonst liefe er endlos neu)
        return None, 'nicht gemessen (keine Aufzeichnung)'
    an_ = 0.0
    for i_, (t_, w_) in enumerate(R_):
        b_ = R_[i_ + 1][0] if i_ + 1 < len(R_) else en_
        if str(w_) == 'on':
            an_ += max(0.0, (min(b_.timestamp(), en_.timestamp()) - max(t_.timestamp(), st_.timestamp())) / 60.0)
    ok_ = an_ >= _FR_BESTAETIGT * dauer
    return ok_, 'gemessen %d von %d min an' % (round(an_), round(dauer))


def _fr_versuche(v, tag):
    """der Merker versuche [Tag, Zahl] -> die Zahl von heute; alter oder unleserlicher Merker: 0"""
    return v[1] if isinstance(v, list) and len(v) == 2 and v[0] == tag and isinstance(v[1], int) else 0


def _fr_spaet(st_, dauer, frist):
    """FRIST_RECHTZEITIG_V1: endet ein Lauf ab st_ nach der Frist? In echter Zeit: in der Nacht zur Sommerzeit fehlt eine Stunde."""
    return echt_plus(st_, dauer).timestamp() > frist.timestamp()


def _fr_im_fenster(g, st_, dauer):
    """FRIST_HALTEN_V1: liegt der ganze Lauf in den Zeitfenstern des Geraets (schutz.zeitfenster, Ortszeit)? Der Treiber schaltet ausserhalb ab."""
    return not _FR_HALTEN or all(_gt_im_zeitfenster(g, echt_plus(st_, i_)) for i_ in list(range(0, int(math.ceil(dauer)), 5)) + [max(0, dauer - 1)])



def _fr_temp_erreicht(z, zl, lt, tage):
    """FRIST_TEMP_V1: der letzte Zeitpunkt seit zuletzt (hoechstens alle_tage + 1 Tage zurueck), an dem ziel.fuehler >= ziel.erledigt_c zeigte
    (HA-Geschichte) -> (datetime|None, text). Ohne HA oder unlesbar: (None, Grund) -- dann zaehlt nur der Lauf."""
    ha = _FR_HA
    if ha is None:
        return None, 'Temperatur ohne HA nicht gelesen'
    c_ = _gt_wert(z.get('erledigt_c'), 'ziel.erledigt_c')
    a_ = lt - dt.timedelta(days=int(round(tage)) + 1)
    if zl is not None and zl > a_:
        a_ = zl
    try:
        R_ = ha.history(z['fuehler'], a_, lt); st_f = ha.state(z['fuehler'])
        grad_f = (st_f.get('attributes') or {}).get('unit_of_measurement') == '\u00b0F'   # FUEHLER_F_V1 (Paket 52): die Geschichte traegt keine Einheit
    except Exception as e_:
        return None, ('Temperatur nicht gelesen (%s)' % e_)[:80]
    t_, W_ = None, []
    for tt_, w_ in R_:
        try:
            x_ = (float(w_) - 32.0) / 1.8 if grad_f else float(w_)
        except (TypeError, ValueError):
            x_ = None
        W_.append((tt_, x_))
        if x_ is not None and x_ >= c_:
            t_ = tt_
    if _FR_NACHWEIS and z.get('halten_min'):   # LEGIO_NACHWEIS_V1: so lange am Stueck, ein einzelner heisser Messwert reicht nicht
        from basis import warmwasser as ww
        h_ = _gt_wert(z['halten_min'], 'ziel.halten_min'); t_, lang_, _a = ww.heiss_am_stueck(ww.bis_gemeldet(W_, _gt_gemeldet(st_f), lt), c_, h_, lt)   # FUEHLER_STEHT_V1
        if t_ is None:
            return None, 'nur %d von %d min mit %g Grad' % (lang_, h_, c_)
        return t_.astimezone(TZ), '%d min mit %g Grad bis %s' % (h_, c_, t_.astimezone(TZ).strftime('%d.%m. %H:%M'))
    return (None, 'Temperatur nicht erreicht') if t_ is None else (t_.astimezone(TZ), '%g Grad erreicht %s' % (c_, t_.astimezone(TZ).strftime('%d.%m. %H:%M')))

def _gt_frist(E, out, a, g, name):
    """FRIST_V1: die Zeilen eines Geraets mit ziel.art frist -> [Zeile, ...]. Liest ~/verteiler/frist.json, schreibt sie nur im echten Lauf (_FR_SCHREIBEN)."""
    z = g.get('ziel') or {}
    q0 = out['q'][0]
    jetzt = out.get('jetzt') or q0
    tage = _gt_wert(z.get('alle_tage'), 'ziel.alle_tage')
    dauer = _gt_wert(z.get('dauer_min'), 'ziel.dauer_min')
    kwh = _gt_wert(z.get('kwh'), 'ziel.kwh')
    fh, fm = _fr_uhr(z.get('fertig_bis'))
    if not (tage >= 1 and dauer > 0 and kwh >= 0):
        raise ValueError('ziel.alle_tage %r / dauer_min %r / kwh %r ungueltig' % (tage, dauer, kwh))
    D = _fr_lesen(); M = D.get(name) if isinstance(D.get(name), dict) else {}
    zt = lambda s_: dt.datetime.fromisoformat(s_).astimezone(TZ)   # noqa: E731
    lauf = M.get('lauf') if isinstance(M.get('lauf'), dict) else None
    try:
        lauf and zt(lauf['start'])
    except Exception:   # unleserlicher Merker: wie keiner
        lauf = None
    if _FR_HALTEN and M.get('geplant'):   # FRIST_HALTEN_V1
        try:
            sg_ = zt(M['geplant'])
        except Exception:
            sg_ = None
        M = {k_: v_ for k_, v_ in M.items() if k_ != 'geplant'}
        if lauf is None and sg_ is not None and sg_.timestamp() <= jetzt.timestamp() < sg_.timestamp() + dauer * 60:
            lauf = {'start': iso(sg_)}; M = dict(M, lauf=lauf)
        D[name] = M; _fr_schreiben(D)
    notiz = ''
    if lauf:
        try:
            st_ = zt(lauf['start']); en_ = echt_plus(st_, dauer)   # B6: das Ende folgt dem heutigen Ziel
        except Exception:
            lauf = None
        else:
            if jetzt.timestamp() < en_.timestamp():   # der begonnene Lauf wird zu Ende gefuehrt, nicht neu gewaehlt
                return [{'ab': iso(q0), 'bis': iso(max(en_, echt_plus(q0, 15), key=lambda x_: x_.timestamp())), 'wort': 'gern',
                         'zusatz': {'start': iso(st_), 'ende': iso(en_), 'frist': True}, 'grund': 'Pflichtlauf bis %s' % en_.strftime('%H:%M')}]
            ok_, txt_ = _fr_bestaetigt(g, st_, en_, dauer)
            if _FR_HALTEN and ok_ is None and txt_.startswith('nicht lesbar') and jetzt.timestamp() < en_.timestamp() + _FR_NACHLESEN_H * 3600:   # gleich noch einmal lesen, nicht raten
                return [{'ab': iso(q0), 'bis': iso(echt_plus(q0, 30)), 'wort': 'aus', 'zusatz': {}, 'grund': 'Pflichtlauf vorbei, Nachweis noch nicht lesbar'}]
            offen_ = False
            if _FR_NACHWEIS and g.get('vorlage') == 'ww_legionellen' and ok_ is not False:   # LEGIO_NACHWEIS_V1: erledigt ist er nur mit Nachweis, zuerst der Temperatur, ohne Fuehler des Schalters
                offen_ = ok_ is None
                if z.get('fuehler') and z.get('erledigt_c') is not None:
                    tz_, ttx_ = _fr_temp_erreicht(z, st_, jetzt.astimezone(TZ), tage); offen_ = tz_ is None
                    if ttx_.startswith('Temperatur nicht gelesen') and jetzt.timestamp() < en_.timestamp() + _FR_NACHLESEN_H * 3600:
                        return [{'ab': iso(q0), 'bis': iso(echt_plus(q0, 30)), 'wort': 'aus', 'zusatz': {}, 'grund': 'Pflichtlauf vorbei, Nachweis noch nicht lesbar'}]
                    txt_ = ttx_ if offen_ else txt_
            if offen_:   # gelaufen, aber ohne Nachweis: nicht erledigt. Mit Fuehler ein zweiter Versuch morgen, danach wie ohne Fuehler erst nach alle_tage wieder: taeglich nachzuheizen brachte keinen Nachweis, nur Strom
                on_ = M.get('ohne'); on_ = on_[0] if isinstance(on_, list) and len(on_) == 2 and isinstance(on_[0], int) else 0
                M = {k_: v_ for k_, v_ in M.items() if k_ != 'lauf'}; M['versuche'] = [jetzt.astimezone(TZ).date().isoformat(), _FR_VERSUCHE]
                M['ohne'] = [on_ + 1 if z.get('fuehler') and z.get('erledigt_c') is not None else 2, iso(en_)]
                notiz = 'letzter Lauf %s ohne Nachweis (%s)' % (st_.strftime('%d.%m. %H:%M'), txt_)
            elif ok_ is False:   # B2: nicht gelaufen -> bleibt faellig
                M = {k_: v_ for k_, v_ in M.items() if k_ != 'lauf'}
                if _FR_HALTEN and not txt_.startswith('gemessen 0 '):   # er lief an und reichte nicht: zaehlt als Versuch
                    vs_ = M.get('versuche'); tg_ = jetzt.astimezone(TZ).date().isoformat()
                    M['versuche'] = [tg_, (vs_[1] if _fr_versuche(vs_, tg_) else 0) + 1]
                notiz = 'letzter Lauf %s nicht erfolgt (%s)' % (st_.strftime('%d.%m. %H:%M'), txt_)
            else:
                M = dict({'zuletzt': iso(en_), 'wie': txt_}, **({'begann': iso(st_)} if _FR_HALTEN and st_.date() != en_.date() else {})); notiz = 'letzter Lauf %s' % txt_
            D[name] = M; _fr_schreiben(D)
    lt = jetzt.astimezone(TZ)
    try:
        zl = zt(M['zuletzt']) if M.get('zuletzt') else None
    except Exception:
        zl = None
    if z.get('fuehler') and z.get('erledigt_c') is not None:   # FRIST_TEMP_V1: erreicht der Fuehler die Temperatur (auch durch Sonne), ist die Aufgabe erledigt
        tz_, ttx_ = _fr_temp_erreicht(z, zl, lt, tage)
        if tz_ is not None and (zl is None or tz_ > zl):
            zl = tz_; M = {'zuletzt': iso(tz_), 'wie': ttx_}; D[name] = M; _fr_schreiben(D)
            notiz = (notiz + '; ' if notiz else '') + ttx_
    if g.get('vorlage') == 'ww_legionellen' and _FR_NACHWEIS:   # LEGIO_MELDEN_V1: bleibt der Nachweis aus, sagt es der Waechter; gezaehlt ab dem letzten Nachweis, sonst seit die App es versucht
        if zl is None and not M.get('seit'):
            M = dict(M, seit=iso(lt)); D[name] = M; _fr_schreiben(D)
        try:
            ab_ = zl or zt(M['seit'])
        except Exception:
            ab_ = lt
        if _ss_scharf(name):
            E.setdefault('legio_frist', []).append({'name': g.get('name') or name, 'seit': iso(ab_ + dt.timedelta(days=int(round(tage)))), 'grund': 'offen'})
    ohne_ = ''
    if _FR_NACHWEIS and isinstance(M.get('ohne'), list) and len(M['ohne']) == 2:   # LEGIO_NACHWEIS_V1: der Takt zaehlt ab dem letzten Versuch, gemeldet wird weiter ab dem letzten Nachweis
        try:
            if M['ohne'][0] >= 2 and (zl is None or zt(M['ohne'][1]) > zl):
                zl = zt(M['ohne'][1]); ohne_ = ' ohne Nachweis'; M = {k_: v_ for k_, v_ in M.items() if k_ != 'begann'}
        except Exception:
            pass
    frueh = None
    if zl is not None:
        fd = (zl + dt.timedelta(days=int(round(tage)))).date()
        frist = dt.datetime(fd.year, fd.month, fd.day, fh, fm, tzinfo=TZ)
        ft_ = z.get('frueh_tage')
        ft_ = int(round(_gt_wert(ft_, 'ziel.frueh_tage'))) if ft_ is not None else max(1, int(round(tage)) // 2)   # FRIST_TEMP_V1: Einstellung, sonst die halbe Spanne
        ed = (zl + dt.timedelta(days=max(1, min(ft_, int(round(tage)))))).date()   # B1: fruehestens nach frueh_tage, nie zweimal am Tag
        frueh = dt.datetime(ed.year, ed.month, ed.day, tzinfo=TZ)
        if _FR_HALTEN and frueh > echt_plus(frist, -dauer):   # so frueh am Tag fertig, dass kein Lauf dieses Tages mehr passt: am Tag davor, nie am Tag des letzten Laufs
            fv_ = echt_plus(frist, -dauer); m1_ = (zl + dt.timedelta(days=1)).date()
            frueh = min(frueh, max(dt.datetime(fv_.year, fv_.month, fv_.day, tzinfo=TZ), dt.datetime(m1_.year, m1_.month, m1_.day, tzinfo=TZ)))
        try:   # der letzte Lauf ging ueber Mitternacht: die Spanne zaehlt ab seinem Beginn, sonst liefe eine taegliche Aufgabe nur jeden zweiten Tag; nie weniger als 20 h nach Beginn
            bg_ = zt(M['begann']) if M.get('begann') else None
        except Exception:
            bg_ = None
        if bg_ is not None:
            ed = ed - dt.timedelta(days=(zl.date() - bg_.date()).days)
            frueh = max(dt.datetime(ed.year, ed.month, ed.day, tzinfo=TZ), echt_plus(bg_, 1200), zl)
        if _FR_RECHTZEITIG and frueh > echt_plus(frist, -dauer):   # taeglich und frueh am Tag fertig: der letzte Start liegt am Tag des letzten Laufs. 20 h nach dessen Beginn darf er wieder beginnen, sonst liefe er jeden Tag ab 0 Uhr und ueber die Frist
            frueh = min(frueh, max(echt_plus(bg_ or echt_plus(zl, -dauer), 1200), zl))
            while frueh > echt_plus(frist, -dauer):   # auch dann noch zu dicht am letzten Lauf: die naechste Frist gilt
                frist = frist + dt.timedelta(days=1)
        wie = 'zuletzt %s%s' % (zl.strftime('%d.%m.'), ohne_)
    else:
        frist = None; wie = 'noch kein Lauf bekannt'
    if frist is None or frist <= lt:   # unbekannt oder ueberfaellig: heute bis fertig_bis, sonst morgen
        wie = wie if frist is None else 'ueberfaellig seit %s' % frist.strftime('%d.%m. %H:%M')
        frist = lt.replace(hour=fh, minute=fm, second=0, microsecond=0)
        if echt_plus(frist, 0) < echt_plus(q0, dauer):   # ab dem laufenden Viertel, nicht ab jetzt: sonst springt die Frist mitten im letztmoeglichen Start auf morgen
            frist = frist + dt.timedelta(days=1)
        frueh = None
    vs_ = M.get('versuche')
    if _FR_HALTEN and _fr_versuche(vs_, lt.date().isoformat()) >= _FR_VERSUCHE:
        mg_ = (lt + dt.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        frueh = mg_ if frueh is None else max(frueh, mg_)
        while frist < echt_plus(frueh, dauer):
            frist = frist + dt.timedelta(days=1)
        wie = '%s; heute %d Versuche, naechster morgen' % (wie, vs_[1])
    if notiz:
        wie = '%s; %s' % (wie, notiz)
    nh = max(1, int(math.ceil(dauer / 60.0 - 1e-9)))
    e_h = kwh / nh
    opt = _gt_optimierung()
    ev = float(P.get('einspeisung_eur') or 0.0)

    ev_h = {}   # EINSPEISE_WERT_V1: je Stunde des Plans, was eine kWh Einspeisung dort im Mittel bringt; ohne Angabe leer = ueberall ev
    if out.get('einsp') is not None:
        for i_, t_ in enumerate(out['q']):
            x_ = max(0.0, float(out['R']['export'][i_])); z_ = ev_h.setdefault(t_.astimezone(TZ).replace(minute=0, second=0, microsecond=0), [0.0, 0.0])
            z_[0] += einsp_eur(out['einsp'], i_, x_); z_[1] += x_

    def waehle(S):
        bek = [x[2] for x in S if x[2] is not None]
        p_m = (sum(bek) / len(bek)) if bek else float(sum(out['preis']) / len(out['preis']))
        C = []
        for j in range(len(S)):
            w = S[j:j + nh]
            if len(w) < nh or any(abs(w[k][0].timestamp() - w[0][0].timestamp() - 3600 * k) > 1 for k in range(nh)):
                continue
            st_ = max(w[0][0], q0)
            if not _fr_im_fenster(g, st_, dauer):   # FRIST_HALTEN_V1: auch zur Viertelstunde, wenn die volle Stunde nicht ins Fenster passt
                st_ = next((x_ for x_ in (echt_plus(w[0][0], 15 * i_) for i_ in range(1, 4)) if x_ > st_ and _fr_im_fenster(g, x_, dauer)), None)
                if st_ is None:
                    continue
            if frueh is not None and st_ < frueh:
                continue
            if _fr_spaet(st_, dauer, frist):
                break
            ged = kosten = 0.0
            for b, ue, pr, gu in w:
                g_ = min(e_h, ue) * _FR_GUETE.get(gu, 0.75)
                ged += g_; kosten += g_ * (ev if ev_h.get(b, (0, 0))[1] <= 0 else ev_h[b][0] / ev_h[b][1]) + (e_h - g_) * (p_m if pr is None else pr) / 100.0
            C.append((st_, ged, kosten))
        if not C:
            return None
        mx = max(c[1] for c in C)
        if mx < _FR_PV_MIN * kwh:   # B3: kein nennenswerter Ueberschuss bis zur Frist -> Netz erst am Tag der Frist (der Plan rechnet jedes Viertel neu)
            ls_ = next((x_ for x_ in (echt_plus(frist, -dauer - 15 * i_) for i_ in range(97)) if _fr_im_fenster(g, x_, dauer)), None) if (g.get('schutz') or {}).get('zeitfenster') else None   # mit Zeitfenster: der letzte Start, der vor der Frist noch ganz hineinpasst
            C = [c for c in C if (c[0].date() == frist.date() if ls_ is None else c[0] > ls_ - dt.timedelta(days=1))]   # nur am Tag der Frist; liegt er hinter dem Horizont: warten
            if not C:
                return None
        key = (lambda c: (round(kwh - c[1], 3), round(c[2], 4))) if opt == 'netz' else (lambda c: (round(c[2], 4),))
        return min(C, key=lambda c: (key(c), c[0]))

    S, quelle = _fr_stunden(E, out, jetzt)
    best = waehle(S)
    if best is None and quelle == 'Weitblick':   # B5: Luecken im Weitblick -> der 48-h-Plan
        S, quelle = _fr_stunden({}, out, jetzt); best = waehle(S); quelle = '48-h-Plan (Weitblick mit Luecken)'
    if best is None:
        if echt_plus(frist, -dauer) > echt_plus(q0, 15) or (frueh is not None and frueh > q0) or not _fr_im_fenster(g, q0, dauer):   # B5: noch Zeit -> warten, nie blind jetzt
            gr = 'Pflichtlauf wartet: kein passendes Fenster bekannt, Frist %s (%s, %s)' % (frist.strftime('%d.%m. %H:%M'), wie, quelle)
            return [{'ab': iso(q0), 'bis': iso(echt_plus(q0, 30)), 'wort': 'aus', 'zusatz': {'frist': iso(frist)}, 'grund': gr}]
        st_, ged, ko = q0, None, None
        gr = 'Frist %s: Start jetzt (%s)' % (frist.strftime('%d.%m. %H:%M'), wie)
    else:
        st_, ged, ko = best
        gr = 'Pflichtlauf %s, Frist %s (%s, %.1f von %.1f kWh aus PV, %s)' % (st_.strftime('%d.%m. %H:%M'), frist.strftime('%d.%m. %H:%M'), wie,
                                                                           ged, kwh, quelle)
    en_ = echt_plus(st_, dauer)
    Z = {'start': iso(st_), 'ende': iso(en_), 'frist': iso(frist), 'kosten_eur': None if ko is None else round(ko, 2)}
    if st_ <= q0:   # der Lauf beginnt jetzt: merken (nur im echten Lauf) und bis zum Ende halten
        D[name] = dict(M, lauf={'start': iso(q0)}); _fr_schreiben(D)
        return [{'ab': iso(q0), 'bis': iso(en_), 'wort': 'gern', 'zusatz': Z, 'grund': gr}]
    if _FR_HALTEN:   # der naechste Plan haelt sich daran, wenn die Zeit dann da ist
        D[name] = dict(M, geplant=iso(st_)); _fr_schreiben(D)
    return [{'ab': iso(q0), 'bis': iso(st_), 'wort': 'aus', 'zusatz': dict(Z), 'grund': gr},
            {'ab': iso(st_), 'bis': iso(en_), 'wort': 'gern', 'zusatz': dict(Z), 'grund': gr}]

def _gt_empfehlung(E, out, a, g):
    """EMPFEHLUNG_PLAN_V1 (V166): 'Nur empfehlen' -- die beste Startzeit, als waere das Geraet jetzt bereit; gerechnet wie start_planen, aber nur Auskunft: Wort frei,
    nichts belegt den Ueberschuss, keine Last im Plan. Reicht die Zeit bis zur naechsten Frist nicht mehr, gilt die danach (nie 'Start jetzt' aus Not)."""
    z = g.get('ziel') or {}
    jetzt = out.get('jetzt') or out['q'][0]
    gl_ = _gt_gelernt(a, g)
    dauer = gl_[1] if gl_ else _gt_wert(z.get('dauer_min', _GT_DAUER_MIN), 'ziel.dauer_min')
    fb = _gt_fertig_bis(z, {}, jetzt)
    if echt_plus(fb, -dauer) < jetzt:
        fb = _gt_fertig_bis(z, {}, fb)
    ab_, bis_ = tag_zeiten(E)   # TAG_ZEITEN_V1: hier startet ein Mensch -- keine Zeit nennen, zu der er nicht am Geraet ist
    if TAG_ZEITEN and not z.get('start_zeiten') and (ab_, bis_) != (0, 24):
        g = dict(g, ziel=dict(z, start_zeiten=[['%02d:00' % ab_, '%02d:00' % bis_]]))
        wach = lambda f_: any(t >= out['q'][0] and echt_plus(t, dauer) <= f_ and ab_ <= t.astimezone(TZ).hour < bis_ for t in out['q'])   # noqa: E731
        for _i in range(4):   # bis zur naechsten Frist passt keine dieser Zeiten: die danach (nie eine Nachtzeit aus Not)
            if wach(fb):
                break
            fb = _gt_fertig_bis(z, {}, fb)
    L = _gt_einmal(E, out, a, g, {'seit': None, 'fertig_bis': iso(fb)})
    if L[0]['grund'].startswith('Frist: Start jetzt'):   # kein ganzer Lauf passt in den Plan: keine Zeit erfinden
        return _gt_zeile(out, 'frei', 'Empfehlung: noch keine Startzeit im Plan')
    zu = L[0]['zusatz']
    st_ = dt.datetime.fromisoformat(zu['start']).astimezone(TZ)
    tag = lambda x: {0: '', 1: 'morgen '}.get((x.date() - jetzt.date()).days, x.strftime('am %d.%m. '))   # noqa: E731
    return _gt_zeile(out, 'frei', 'Empfehlung: %s, fertig bis %s%s' % ('jetzt starten' if st_ <= jetzt else 'beste Startzeit %s%s' % (tag(st_), st_.strftime('%H:%M')),
                                                                      '' if fb.date() == st_.date() else tag(fb), fb.strftime('%H:%M')), zu)


def _gt_frei(E, out, a, g):
    """Jede andere Vorlage: frei (keine Freigabe der Stufe gern; noetig nach der Regel des Geraets)."""
    return _gt_zeile(out, 'frei', 'Vorlage %s: keine Regel des Planers (Bau 1)' % g.get('vorlage'))


_GT_REGEL = {'heizkoerper_elektrisch': _gt_heizkoerper, 'luefter_abwaerme': _gt_luefter, 'ww_waermepumpe': _gt_ww_wp, 'heizstab_ww': _gt_heizstab, 'heizstab_stufenlos': _gt_heizstab, 'heizstab_freigabe': _gt_heizstab_frei,
             'eigener_schalter': _gt_ueberschuss, 'pool_entfeuchter': _gt_ueberschuss,   # UEBERSCHUSS_V1
             'wasser': _gt_wasser,   # WARMWASSER_PLAN_V1: kein Name einer Vorlage, sondern jedes Geraet mit Block wasser
             'nachtspeicher': _gt_stromheizung, 'stromheizung_raum': _gt_stromheizung, 'stromheizung_thermostat': _gt_stromheizung}   # WW_WP_V1 (V147)   # GERAET_V1 par. 3: eine Funktion je Vorlage


def _gt_regel(g):
    """UEBERSCHUSS_V1: die Regel eines Geraets -> Schluessel in _GT_REGEL oder None. Eine Vorlage ohne eigene Regel, die Ueberschuss-Schwellen traegt, folgt der des eigenen Schalters. Rein."""
    v_, z_ = g.get('vorlage'), g.get('ziel') if isinstance(g.get('ziel'), dict) else {}
    if _GT_WASSER and isinstance(g.get('wasser'), dict): return 'wasser'   # WARMWASSER_PLAN_V1
    if z_.get('art') == 'einmal': return 'eigener_schalter' if z_.get('modus') == 'ueberschuss' else None
    if z_.get('art') == 'frist': return None
    if v_ in _GT_REGEL: return v_
    return 'eigener_schalter' if isinstance(((g.get('woraus') or {}).get('gern') or {}).get('ueberschuss'), dict) and _gt_ein_w(g) is not None else None


def _gt_ts(s):
    """as_timestamp(s, 0) wie in urlaub.yaml: ISO-Zeit -> Sekunden, sonst 0."""
    try:
        return dt.datetime.fromisoformat(str(s)).timestamp()
    except (TypeError, ValueError, OverflowError):
        return 0.0


def _gt_iso_s(ts):
    return dt.datetime.fromtimestamp(ts, TZ).isoformat(timespec='seconds')


def _gt_fenster(E, out, a):
    """Das Urlaubs-Fenster genau wie urlaub.yaml (Variablen jetzt, bis, uab, beg, aktiv, vh, vab) -> (aktiv, beg, vab, jetzt) in Sekunden.
    Die Helfer (input_datetime.urlaub_bis/urlaub_ab, input_number.urlaub_auslauf_h/urlaub_vorheiz_h) aus E['urlaub'] (lese_urlaub, vt_01: einmal je
    Lauf gelesen, keine zweite Lesung); vorheizen_ab aus dem Attribut urlaub des Plans, nur bei gleicher Ankunft."""
    u = E.get('urlaub') if isinstance(E.get('urlaub'), dict) else {}
    j = out.get('jetzt') or dt.datetime.fromisoformat(str(a.get('stand')))
    jetzt = j.timestamp()
    bis = float(u['bis_ts']) if u.get('bis_ts') is not None else 0.0          # bis: timestamp | float(0)
    uab = float(u['ab_ts']) if u.get('ab_ts') is not None else _GT_UAB_LEER   # uab: timestamp | float(9999999999)
    aus_h = float(u['auslauf_h']) if u.get('auslauf_h') is not None else _GT_AUSLAUF_H
    vh = float(u['vorheiz_h']) if u.get('vorheiz_h') is not None else _GT_VORHEIZ_H
    beg = uab - aus_h * 3600
    aktiv = bis > jetzt and bis <= jetzt + _GT_TAGE * 86400 and uab < bis
    ruck = bis - vh * 3600
    vab = ruck
    ua = a.get('urlaub')
    if isinstance(ua, dict) and ua.get('aktiv') and _gt_ts(ua.get('vorheizen_ab')) > 0 and int(_gt_ts(ua.get('bis'))) == int(bis):
        vab = min(_gt_ts(ua.get('vorheizen_ab')), ruck)
    return aktiv, beg, vab, jetzt


def _gt_heizkurve(E, out, a, s):
    """Das Geraet am Stellweg heizkurve: jede Zeile behaelt Wort und Zusaetze, dazu zusatz absenken (null | {wert, ab, bis}); das Wort absenken, wenn
    jetzt im Fenster [beg, vab) und d = 0 (keine Anhebung). Aendert s."""
    aktiv, beg, vab, jetzt = _gt_fenster(E, out, a)
    if (E.get('urlaub') or {}).get('feld') == 'app' and (a.get('urlaub') or {}).get('heizung') != 'app': aktiv = False   # URLAUB_ALLE_V1: kein Raumfuehler oder Notgrenze -- dann nie absenken
    fe = {'wert': _GT_ABSENKEN_WERT, 'ab': _gt_iso_s(beg), 'bis': _gt_iso_s(vab)} if aktiv else None
    im = aktiv and beg <= jetzt < vab
    for z in s.get('zeilen') or []:
        d = (z.get('zusatz') or {}).get('stufe', 0) if z.get('wort') == 'anheben' else 0
        z['zusatz'] = dict(z.get('zusatz') or {}, absenken=None if fe is None else dict(fe))
        if im and d == 0:
            z['wort'] = 'absenken'


def _gt_fehler(e_):
    return ('FEHLER: Geraet: %s: %s' % (type(e_).__name__, e_))[:120]


def geraet_absicht(E, out, a, sw):
    """GERAET_V1: die Stellwege der Geraete in sw (die Stellwege von absicht_bilden, vt_08) -- ding_<id> je Geraet ohne eigenen Stellweg, Zusatz und
    Wort absenken am Stellweg heizkurve, zusatz rang. Ohne Geraete am Standort aendert es nichts. Ein Fehler an einem Geraet: nur dessen Stellweg
    FEHLER. Wirft nur, wenn die Lesestelle wirft (wie dinge()). V140: start_planen mit Anmeldung -> _gt_einmal (mehrere Zeilen)."""
    anm = None   # EINMAL_PLAN_V1: die Anmeldungen, erst gelesen, wenn ein Geraet start_planen sie braucht
    weg = _gt_weg(E, out.get('jetzt') or out['q'][0]); alle = []   # URLAUB_ALLE_V1
    teil = {}    # TEILEN_V1 (V151): {stellweg: [Zeilen] | Exception} der angemeldeten Geraete, gemeinsam geplant
    for gid, platz, g, fehler in _gt_geraete():
        rang = _gt_rang(g); name = g.get('stellweg') or (_GT_DING_VOR + str(gid))
        if not str(name).startswith(_GT_DING_VOR):   # ein Stellweg des Katalogs: nur heizkurve hat eine Regel (sg_ready: Steller eigen in Bau 1, nichts)
            s = sw.get(name) if name == 'heizkurve' else None
            if s is None:
                continue
            try:
                if fehler is not None:
                    raise fehler
                if g.get('fassung') not in _GT_FASSUNGEN:   # V140: GERAET_V2 wie V1
                    raise ValueError('fassung %r statt %s' % (g.get('fassung'), _GT_FASSUNG))
                _gt_heizkurve(E, out, a, s)
            except Exception as e_:
                s['status'] = _gt_fehler(e_)
            if rang is not None:
                s['zusatz'] = dict(s.get('zusatz') or {}, rang=rang)
            continue
        s = {'platz': platz, 'status': 'OK', 'zeilen': []}; alle.append((g, name))
        try:
            if fehler is not None:
                raise fehler
            if g.get('fassung') not in _GT_FASSUNGEN:   # V140: GERAET_V2 wie V1
                raise ValueError('fassung %r statt %s' % (g.get('fassung'), _GT_FASSUNG))
            zi = g.get('ziel') if isinstance(g.get('ziel'), dict) else {}
            if _GT_LADESCHALTER and 'speicher' in zi:   # NACHLADEN_V1 (V141): der Ladeschalter eines Speichers
                s['zeilen'].extend(_gt_ladeschalter(E, out, a, g))
            elif _EINMAL_PLAN and zi.get('art') == 'einmal' and zi.get('modus') in _GT_EINMAL_MODI:   # EINMAL_PLAN_V1 (V140); FERNSTART_PLAN_V1 (V151)
                if anm is None:
                    anm = _gt_anmeldungen()   # einmal je Lauf, nur mit einem Geraet start_planen
                    if _GT_TEILEN:   # TEILEN_V1 (V151): alle angemeldeten zusammen, das groesste zuerst
                        teil = _gt_einmal_alle(E, out, a, anm)
                if name in anm or _gt_popup(a, g) is not None:   # POPUP_PLAN_V1 (V153): auch im Popup angemeldet
                    if _GT_TEILEN and name in teil:
                        if isinstance(teil[name], Exception):
                            raise teil[name]
                        s['zeilen'].extend(teil[name])
                    else:
                        s['zeilen'].extend(_gt_einmal(E, out, a, g, anm.get(name) or {'seit': None, 'fertig_bis': None}))
                elif TEIL_FEHLT and _gt_popup_fehlt(a, g):
                    raise ValueError('die Empfehlungen der Geraete fehlen in diesem Lauf')
                else:
                    s['zeilen'].append(_gt_zeile(out, 'frei', 'nicht angemeldet'))
            elif _GT_EMPFEHLUNG and zi.get('art') == 'einmal' and (g.get('schalten') or {}).get('art') == 'empfehlung':   # EMPFEHLUNG_PLAN_V1
                s['zeilen'].append(_gt_empfehlung(E, out, a, g))
            elif zi.get('art') == 'frist':   # FRIST_V1 (V147)
                s['zeilen'].extend(_gt_frist(E, out, a, g, name) if _FRIST else [_gt_zeile(out, 'frei', 'Aufgabe mit Frist aus (_FRIST)')])
            elif _EINMAL_PLAN and zi.get('art') == 'einmal' and zi.get('modus') == 'ueberschuss':   # EINMAL_PLAN_V1: die Regel des eigenen Schalters
                s['zeilen'].append(_gt_ueberschuss(E, out, a, g))
            else:
                z_ = _GT_REGEL.get(_gt_regel(g), _gt_frei)(E, out, a, g)
                s['zeilen'].extend(_gt_draussen(E, g, z_ if isinstance(z_, list) else [z_]))   # STROMHEIZUNG_PLAN_V1: eine Regel darf zwei Zeilen nennen
        except Exception as e_:
            s['status'] = _gt_fehler(e_); s['zeilen'] = []
        _gt_urlaub(E, out, g, s, weg, name)
        if rang is not None:
            s['zusatz'] = {'rang': rang}
        sw[name] = s
    if alle and _URLAUB_GERAETE and isinstance(a.get('urlaub'), dict) and (weg is not None or (E.get('urlaub') or {}).get('feld') == 'app'):
        a['urlaub'] = dict(a['urlaub'], geraete=_gt_urlaub_liste(E, alle, weg))


# ---------------- NACHLADEN_V1 (V141): der Ladeschalter eines Speichers (Leser: vt_03 z5_delta2 und ss_ladeweg_lesen; die Regel steht im Kopf von vt_03) ----------------
def _ss_scharf(name):
    """NACHLADEN_V1: ist der Stellweg name eingeschaltet? Wie der Treiber der Geraete (motor_scharf_grund): scharf.json des Motors traegt scharf true, kein
    Not-Aus, dazu nicht im Eintrag nicht_scharf des Standorts. Unlesbar -> False (fail-safe: kein Netzladen). Wirft nie."""
    try:
        d_ = _gt_motor_ordner()
        na_ = os.path.join(d_, 'not_aus.json')
        if os.path.lexists(na_):
            with open(na_, encoding='utf-8') as fh:
                if json.load(fh).get('art') != 'nur_zeigen':   # NUR_ZEIGEN_V1: dann rechnet der Plan, als wuerde er gestellt; kaputt -> False (except)
                    return False
        p_ = os.path.join(d_, 'scharf.json')
        if os.path.islink(p_):
            return False
        with open(p_, encoding='utf-8') as fh:
            j_ = json.load(fh)
        e_ = ((j_.get('stellwege') or {}).get(name) if isinstance(j_, dict) and j_.get('fassung') == 'SCHARF_V1' else None)
        if not (isinstance(e_, dict) and e_.get('scharf') is True):
            return False
        ns_ = getattr(_VT_ANLAGE, 'nicht_scharf', None)
        return not (ns_ is not None and name in (ns_() or {}))
    except Exception:
        return False


def _sw_an(name):
    """STELLWEG_AN_V1: ist ein Stellweg des Katalogs eingeschaltet? Wie der Motor (schutz()): ueber Home Assistant (ha_profil) und der Hausakku an evcc nur mit Eintrag true (_ss_scharf);
    alle anderen (Rahmen fuer evcc, Waermepumpe ueber evcc) gelten ohne Eintrag als an, ausser sie stehen in nicht_scharf des Standorts (nach dem Uebernehmen, bis man sie einschaltet). Wirft nie."""
    try:
        st_ = _VT_ANLAGE.stellweg(name).get('steller')
        if st_ in (None, 'niemand'): return False
        if st_ == 'ha_profil' or (name == 'hausakku' and st_ == 'evcc'): return _ss_scharf(name)
        d_ = _gt_motor_ordner(); na_ = os.path.join(d_, 'not_aus.json'); p_ = os.path.join(d_, 'scharf.json')
        if os.path.lexists(na_):
            with open(na_, encoding='utf-8') as fh:
                if json.load(fh).get('art') != 'nur_zeigen': return False
        if os.path.lexists(p_):   # fehlt sie, sind alle an
            if os.path.islink(p_): return False
            with open(p_, encoding='utf-8') as fh: j_ = json.load(fh)
            if j_.get('fassung') != 'SCHARF_V1': return False
            e_ = j_['stellwege'].get(name)
            if e_ is not None and e_.get('scharf') is not True: return False
        ns_ = getattr(_VT_ANLAGE, 'nicht_scharf', None)
        return not (ns_ is not None and name in (ns_() or {}))
    except Exception:
        return False


def ss_ladeweg(did):
    """NACHLADEN_V1: der Ladeschalter des Speichers did -> {geraet, stellweg, kontakt, moeglich, scharf, text}. text = der Klartext, warum kein Netzladen
    (None: Netzladen geht). Wirft nie."""
    r = {'geraet': None, 'stellweg': None, 'kontakt': None, 'moeglich': False, 'scharf': False, 'text': _SS_TEXT_KEIN}
    try:
        L = [(gid, g, fe) for gid, _p, g, fe in _gt_geraete() if isinstance(g, dict) and isinstance(g.get('ziel'), dict) and g['ziel'].get('speicher') == did]
    except Exception as e_:
        r['text'] = ('Nachladen nicht m\u00f6glich: Ger\u00e4te unlesbar (%s)' % type(e_).__name__)[:120]; return r
    if not L:
        return r
    if len(L) > 1:
        r['text'] = ('Nachladen nicht m\u00f6glich: %d Ladeschalter (%s) \u2013 genau einer' % (len(L), ', '.join(str(x_[0]) for x_ in L)))[:120]; return r
    gid, g, fe = L[0]
    r['geraet'] = gid; r['stellweg'] = _GT_DING_VOR + str(gid)
    sch = g.get('schalten') if isinstance(g.get('schalten'), dict) else {}
    K_ = sch.get('kontakte') if isinstance(sch.get('kontakte'), list) else []
    ge = (g.get('woraus') or {}).get('gern') if isinstance(g.get('woraus'), dict) else {}
    ge = ge if isinstance(ge, dict) else {}
    falsch = None
    if fe is not None:
        falsch = 'Befund im Standort'
    elif g.get('stellweg') not in (None, _GT_DING_VOR + str(gid)):   # basis.anlage.geraet() setzt den Namen ding_<id> selbst ein
        falsch = 'eigener Stellweg statt ding_%s' % gid
    elif sch.get('art') != 'schalter' or len(K_) != 1 or not isinstance(K_[0], dict) or not str(K_[0].get('entity') or '').startswith('switch.'):
        falsch = 'genau ein Kontakt switch.* (schaltet ein und aus)'
    elif sch.get('normal') == 'an':
        falsch = 'Normalzustand muss aus sein'
    elif ge.get('ueberschuss') is not None or ge.get('akku_bis_pct') is not None or ge.get('netz_bis_ct') is not None or ge.get('absicht') is not True:
        falsch = 'nur nach Plan (ohne \u00dcberschuss-Schwellen und Quellen)'
    if falsch:
        r['text'] = ('Nachladen nicht m\u00f6glich: Ladeschalter %s ung\u00fcltig (%s)' % (gid, falsch))[:120]; return r
    r['kontakt'] = K_[0]['entity']; r['moeglich'] = True
    r['scharf'] = _ss_scharf(r['stellweg'])
    r['text'] = None if r['scharf'] else _SS_TEXT_AUS
    return r
