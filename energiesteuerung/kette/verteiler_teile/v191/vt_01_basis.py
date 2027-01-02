# vt_01_basis -- Teil des Verteilers v64 (TEILER_V1, UMBAU_PLAN S5). Laeuft im Namensraum von ~/verteiler.py (exec in dessen globals),
# in der Reihenfolge der Liste _VT_TEILE dort. Nicht einzeln importieren; Schalter stehen in ~/verteiler.py.
# EINSTELLUNG_V1 + OPTIMIERUNG_V1 (V140, 15.12.2026, Paket 13 Bau 2b Strang F, Vertrag BAU2B_V1 E5/E6): die Einstellungen des Standorts (Katalog
#   einstellungen) liest der Verteiler ueber basis.anlage.einstellung(id, lesen) -- Overlay der App > Rolle (Regler in HA) > Vorgabe des Katalogs; lesen
#   ist ha.state dieses Laufs (kein zweiter Weg). Die Gruende im Eingang (stell_quelle, raum_min_quelle, estrich_regler, urlaub.regler, d2 reserve_quelle)
#   im Wortlaut von V139. Ziel optimierung netz: kein Netzladen des Hausakkus, der Status nennt es einmal. Schalter _EINSTELLUNG, _OPT_NETZ (es_lesen).
# DECKEL_SPIEGEL_V1 (V137, 07.12.2026, e4812a, RESTPLAN P4-0): der Deckel aus dem Ist am Wechselrichter (Rolle regler.gen24_soc_max), das Deckel-Log
#   nur noch als Gegenprobe und Rueckfall, wenn es frisch ist (deckel_lesen); Schalter DECKEL_SPIEGEL bei lese_deckel.
# ZUSTAND_URL_V1 (V138, 09.12.2026, Buendel e5512a, SCHNITT_48 Abschnitt 2; Rueckweg ein --zurueck e5512a): steht ZUSTAND_URL in der Umgebung (nur in
#   der App, nur in einem Lauf, dessen Schreiber frei ist: das Schreibtor), geht das POST /api/states/<eid> von HA.post_state dorthin; GET und
#   history immer ueber HASS_URL. Ohne ZUSTAND_URL (Rechner, Schatten der App) wie V137. Wie basis/ha.py und wp_laeufe.py ZUSTAND_URL_V1.


TZ = ZoneInfo('Europe/Berlin')
HOME = os.path.expanduser('~')
OUTDIR = os.path.join(HOME, 'verteiler')
N = 192                     # Viertel
DT_H = 0.25

# ---------------- Parameter (jede Zahl mit Quelle; O1 eicht) ----------------
P = {
    'decke_kwh_fallback': 135.0,   # Dreiklang bei ISG unten ~48 C = WPM-Ziel 50 - 2 K (gemessen 22.09. 15:16, Stopp hart bei 135.5)
    'kreis_min_kwh': 50.0,         # Rueckfall ohne Aussentemperatur (bis V37 die feste Untergrenze; seit V38 HOLZ_D_V1 je Viertel)
    'holz_vl_a_c': 30.5, 'holz_vl_b_k': 0.45, 'holz_vl_max_c': 40.0,   # HOLZ_D_V1: Haus-Kurve am ETA (26 C bei +10, 35 C bei -10, Deckel 40)
    'holz_reserve_k': 2.0, 'holz_t_bezug_c': 23.0, 'holz_kwh_je_k': 4.641,   # oben traegt VL + 2 K; Dreiklang ab 23 C; 3 x 1,547 kWh/K
    'holz_reserve_soll_k': 4.0,    # HOLZ_D_V2 (01.11.2026): Puffer oben ueber dem Vorlauf-Soll (Stellschraube input_number.holz_reserve_k; gemessen Oktober M0111A: ab Soll + 4 K liefert der Kreis)
    'holz_schieber_k_je_pct': 0.0725, 'holz_schieber_pct': 10.0,   # HOLZ_D_V2: Schieber 20 % = 1,45 K Vorlauf (GEBAEUDE 4); Code-Wert des Haus-Wunschs (Oktober meist 10)
    'holz_min_kwh': 10.0, 'holz_max_kwh': 70.0,                         # Grenzen (ueber ~+15 C bzw. unter ~-25 C)
    'holz_haus_kwh_h': None,   # HOLZ_KLEIN_HAUS_V1: so viel deckt ein Feuer je Stunde hoechstens vom Bedarf (None: alles); gesetzt, wo der Ofen kleiner ist als der Bedarf
    'holz_ladung_kwh_h': 12.7, 'holz_ladung_h': 6.0,   # HOLZ_LADUNG_V1 (18.10.2026): eine volle Ladung = Median aus 89 Abbraenden (FORTSCHREIBUNG 2.5): der Puffer steigt netto um 12,7 kWh/h, ~76 kWh in 6 h; HOLZ_BRUTTO_V1 (21.10.2026): das Holz deckt dabei das Haus mit (brutto ~95 kWh im Oktober, ~106 bei Frost) -- dieselbe Zahl steht als ABBRAND_KWH_H in fortschreibung.py (zwei Stellen: beide aendern)
    'holz_luecke_h': 2.0,          # HOLZ_LADUNG_V1: Holz nur, wenn der Puffer NACH der Ueberbrueckung noch so lange unter der Holz-Grenze bliebe (Betreiber 18.10.: A)
    'raum_tau_h': 110.0,           # RAUM_VORSCHAU_V1: Zeitkonstante Wohnhaus, kleinste von 4 Nachtphasen 13.-19.10. (110..465 h, TAU_MESS_V1); der Kern lernt nach
    'holz_raum_min_c': 20.5,       # HOLZ_LADUNG_V1: die Ueberbrueckung gilt nur, solange das Wohnhaus (kaeltester Fuehler) darueber liegt (Betreiber 18.10.: 20,5 io)
    'holz_raum_eid': ent_o('haus.eg_c'),   # RAUM_GRENZE_V1 (19.10.2026, Betreiber): EG-Twinguard statt Minimum (Schlafzimmer-Fenster nachts offen)
    'holz_nachlegen_ab_h': 6, 'holz_nachlegen_bis_h': 21,   # HOLZ_FENSTER_V2 (19.10.2026, Betreiber): Nachlegen 06-21 Uhr; STELLSCHRAUBEN_V1 (21.10.2026): Regler input_number.holz_nachlegen_ab_h/_bis_h, hier der Code-Wert (vorher holz_fenster_von_h/_bis_h)
    'holz_bruecke_max_h': 6.0,     # BRUECKE_MAX_V1 (21.10.2026, Betreiber 18:27 A): eine Strecke unter der Holz-Grenze hoechstens so lange; Regler input_number.holz_bruecke_max_h 0-24 h, hier der Code-Wert (Betreiber offen 3/6/12) [widerlegt: Boden kalt vor 6 h -> kuerzer]
    'holz_ladung_max': 3,          # hoechstens 3 Ladungen im 48-h-Horizont (jede ein eigener Durchgang)
    'wp_pel_a_w': 466.0,           # P_el = a + b * T_isg  (heiztag.py 22.09., R2 1.00, n 31)
    'wp_pel_b_w_k': 45.6,
    'wp_cop_min': 2.0, 'wp_cop_max': 5.5,   # V57 GUETE_KERN_V1: 2,5 -> 2,0 (= Kern GUETE cop 2,0..6,5; bei g ~0,33 griff 2,5 ab ISG ~45 C, am Satt-Ende ~20 % zu viel Waerme; bei 0,55 greift keine der beiden) . Kennfeld: COP = guetegrad * (T_vor+273.15)/(T_vor-T_sole) (Bauform wp_kennfeld; O1 eicht)
    'wp_vorlauf_ueber_isg_k': 6.0,  # Vorlauf - ISG unten unter Last: 4.8 K am Start, 5.8 K am Ende (heiztag 22.09.)
    'wp_sole_c': 7.5,               # Sole unter Last, nach 30 min stabil (heiztag 22.09.; Winter tiefer)
    'wp_min_lauf_viertel': 2,      # 30 min Mindestlaufzeit (wp_mindestlaufzeit 30)
    'wp_min_pause_viertel': 2,     # kein Neustart binnen 30 min
    'akku_p_max_kw': 8.0,          # Ladeleistung real begrenzt (MASTER Par. 1)
    'akku_entlade_max_kw': 8.0,
    'haus_floor_hw_pct': 5.0,      # V19: harte Grenze des BYD fuer den Haushalt (Gen24 SOC_MIN 5, Notstrom 5; Betreiber 25.09.: "haushalt darf runter auf 5%")
    'modell_datei': os.path.join(HOME, 'modell', 'parameter.json'),   # V21: modell.py (MODELL_V1, taeglich 09:25), Parameter entlade_faktor
    'entlade_faktor_max_h': 72.0,  # V20: aelter -> Rueckfall (drei verpasste Laeufe des Lerners)
    'entlade_faktor_lo': 0.70, 'entlade_faktor_hi': 1.00,   # V20: dieselben Schranken wie der Lerner
    'ohm_p_kw': 3.0, 'ohm_grenze_c': 52.0, 'ww_kwh_je_k': 0.58, 'ww_abfluss_kwh_h': 0.25,   # 500 L; WW-Proxy 6 kWh/Tag
    'puffer_kwh_je_k': 4.64,       # 3 x 1.547
    'isg_eta_offset_k': 2.9,       # ETA unten - ISG unten unter Last (22.09. 15:06); Winter 1.1-1.8
    'einspeisung_eur': 0.105,      # K08_EINSPEISUNG_V1: nur noch Rueckfall -- jeder Lauf liest input_number.einspeiseverguetung (lese_einspeisung)
    'plan_max_alter_min': 45.0,
    'z3_bruecke_w': 400.0,         # V6: Akku-Bruecke der Z3-Schwelle (= AKKUBRUECKE_V1, Betreiber 23.09.; gesetzt, nicht gemessen)
    'z3_bruecke_min_kwh': 2.0,     # V6: ... nur mit mindestens so viel Akku ueber dem Floor
    # V8 -- untere Schicht (je Zahl die Quelle; der Tageslerner eicht sie spaeter)
    'start_unten_k': 20.0,         # V28 STARTSCHRANKE_V2: Start nur bei ISG unten <= Stopp - 13 K (Satt 53,7 -> 40,7; Rueckfall Ziel - 20). Ziel >= ~1,5 h Lauf (Betreiber 23.09., Variante B); gemessen S10 28.09.: unten >= 44,5 -> 5-43 min, <= 37,7 -> >= 1,5 h (vorher 10.0 = 3 K: 48,5 -> 8,5 min)
    'stopp_unten_k': 7.0,          # V18: Satt-Punkt, gemessen 24.09. am ersten Aus RL 59,4 / unten 53,0 (Pumpe 70 %); 25.09. Pumpe 100 %: Abstand RL - unten wie 24.09. (12:53 57,2 / 51,4) -- Nachmessung am Aus offen (Div. 263; vorher 2,0 = STOPZIEL_V2, nie erreicht)
    'satt_max_h': 72.0,            # V23 SATT_UNTEN_V1: parameter.json aelter -> Rueckfall Ziel - stopp_unten_k (wie entlade_faktor_max_h)
    'satt_unten_lo': 45.0, 'satt_unten_hi': 58.0,   # V23: dieselben Schranken wie der Kern (LAUF_LERNER_V1)
    'platz_faktor_lo': 0.5, 'platz_faktor_hi': 1.0,   # PLATZ_FAKTOR_V1: nie mehr Platz als die Bilanz, nie weniger als die Haelfte
    'satt_puffer_lo': 120.0, 'satt_puffer_hi': 200.0,   # DECKE_KERN_V1: Satt-Dreiklang ausserhalb -> Handwert
    'guete_lo': 0.25, 'guete_hi': 0.75, 'guete_n_min': 5,   # V57 GUETE_KERN_V1: dieselben Schranken wie der Kern (GUETE grenzen, MUSTER n_min)
    'unten_kwh_je_k': 3.6,         # WP-Waerme (Modell) je K Anstieg unten: 22.09. 3,3 . 23.09. 3,9 (heiztag + ISG-Verlauf)
    'rl_c': 38.3,                  # Heizkreis-Ruecklauf, auf den die untere Schicht nach dem Stopp faellt (23.09. 14:00-15:10 flach)
    'rl_faktor_viertel': 0.5,      # Abstand zum Ruecklauf je Viertel (23.09. 12:50-13:50: 9,6 -> 0,5 K in 60 min = 0,48)
    'rl_bedarf_min_kwh': 0.05,     # nur wenn der Waermeplan in dem Viertel Bedarf hat (sonst laeuft kein Kreis)
    'rl_faktor_ruhe_viertel': 0.978,   # URLAUB_HK_AUS_V1: ohne Kreis (abgesenkt) je Viertel; gemessen an vier abgesenkten Tagen nach WP-Stopps, ISG unten gegen rl_c: 0,970 . 0,978 . 0,979 . 0,982 (Median)
    # V8 -- Optimierer (gesetzt, nicht gemessen; Rueckweg je eine Zeile)
    'wp_start_eur': 0.10,          # je WP-Start (Verschleiss, Anlauf); STELLSCHRAUBEN_V1: Regler input_number.wp_start_eur 0-1 EUR, hier der Code-Wert (vorher opt_start_eur)
    'opt_waerme_eur_kwh': 0.08,    # Puffer-kWh am Horizontende (unter dem Holzrang, damit WP-Waerme vor Holz kommt)
    'waerme_wert_eur_kwh': 0.15,   # Waerme vor Akku-Rest und Einspeisung: Holz je kWh und die Ueberbrueckung (Rang, Betreiber 22.09.; traegt Tier 2 -- Labor 20.10.: mit 0,08 behielte der Optimierer den freien Akku); PREIS_GETRENNT_V1 (21.10.2026): Name ehrlich, Wert gleich (vorher opt_holz_eur_kwh)
    'holz_gang_eur': 2.0,          # PREIS_GETRENNT_V1 (21.10.2026, Betreiber 18:16 'so 1...2 EUR je ofenladung'): Aufwand je geplante Ladung; gesetzt, im Labor 20.10. ohne Wirkung (30/30 gleich)
    'opt_zyklus_eur_kwh': 0.03,    # VERSCHLEISS_3CT_V1 (11.10.2026, vorher 0.05 aus dem Bauch);    # Akku-kWh fuer die WP (= GER_K_ZYK_EUR, Spezifikation Par. 1)
    'opt_min_gewinn_eur': 0.02,    # ein Zug zaehlt erst ab 2 ct (kein Flattern zwischen fast gleichen Plaenen)
    'opt_tag_pv_kwh': 0.05,        # Start nur in Vierteln mit PV (die Live-Startbedingung verlangt Sonne)
    'opt_max_bewertungen': 600, 'opt_max_s': 30.0,
    # V9 -- der echte Platz (gesetzt; der Lauf-Lerner eicht ihn an den Stopps)
    'raum_min_kwh': 8.0,           # ein Lauf lohnt ab ~1 h WP-Waerme (Modell ~8-10 kWh/h)
    'raum_max_luecke_h': 6.0,      # laenger ohne Lauf des Verteilers -> Neustart der Bilanz
    'raum_init_max_h': 24.0,       # Neustart aus dem letzten SG4-Wechsel nur, wenn er hoechstens so alt ist
    'solar_abschlag_kwh_tag': 6.0, # PLATZ_SOLAR_V1: = fortschreibung.SOLAR_ABSCHLAG_KWH_TAG (WW zuerst; gesetzt, OFFEN 2: nicht nachjustieren)
    'raum_abgleich_tau_h': 6.0,    # RAUM_ABGLEICH_V1: die Bilanz gleitet mit tau zum Dreiklang (Startzahl 04.10., ohne Kalibrierung; Laeufe eichen)
    'raum_abgleich_sperre_h': 3.0, # RAUM_ABGLEICH_V1: so lange nach einem Stopp kein Abgleich -- der Dreiklang liegt dann zu tief (V9, 23.09.)
                                   # V2: gezaehlt ab dem Stopp, den der Verteiler selbst erkennt (raum.json stopp_um), nicht ab SG4 last_changed --
                                   # ein HA-Neustart setzt last_changed neu und haette den Abgleich 3 h gesperrt (Betreiber 04.10.: Neustarts sind haeufig)
    # SCHICHT_START_V1 (20.11.2026, V131) -- der Start des Puffers bei Schichtung (vt_02 schicht_lage); gesetzt, die Messsaison eicht
    'schicht_rest_k': 5.0,         # SCHICHT_START_V1: geschichtet, wenn Mitte + unten zusammen hoechstens so viele K ueber holz_t_bezug_c liegen (aus Dreiklang
                                   # und oben; Chronik 19.11. 03:00 gemessen Mitte 26,1 / unten 23,3 C bei 3,4 K; 12./18.11. abends 3,5-4,2 K)
    'schicht_faktor': 0.5,         # SCHICHT_START_V1: so viel zaehlt das heisse obere Drittel bei Schichtung (aus zwei Naechten: 18.11. 0,65, 12.11. 0,43)
    'schicht_weich_k': 10.0,       # SCHICHT_WEICH_V1: bis hier blendet der Start von der Bilanz auf die Schichtung ueber (Grenze schicht_rest_k = ganz), kein Sprung
}

_P_CODE = dict(P)   # PUFFER_LITER_V1 / WP_ANGABE_V1 (V156): die Code-Werte (der Referenzstandort); Angaben eines Standorts rechnen immer von hier, nie von einem schon umgerechneten P

# V71 (21.10.2026): umbenannte Schluessel -- alter Name -> neuer Name. Werkzeuge, die einen Mitschnitt mit alter P abspielen (optlabor V3,
# Pruefstand b2110a), legen den Wert des alten Namens auf den neuen, wenn der Mitschnitt den neuen nicht kennt.
P_UMBENANNT = {'holz_fenster_von_h': 'holz_nachlegen_ab_h', 'holz_fenster_bis_h': 'holz_nachlegen_bis_h', 'opt_start_eur': 'wp_start_eur',
               'opt_holz_eur_kwh': 'waerme_wert_eur_kwh'}

# ---------------- kleine Helfer ----------------
# ECHTE_ZEIT_V1 (Paket 53): Zeiten im Plan tragen ihre feste Verschiebung, wie das Raster. Mit einer Ortszeit rechnet Python auf der Wanduhr: ueber die Zeitumstellung war jedes Alter und jede
#   Dauer eine Stunde falsch, und ein Geraet mit Frist wurde bis zu 60 min zu spaet fertig. Wer mit Uhrzeiten rechnet (heute 18 Uhr, morgen), beginnt mit astimezone(TZ). Rueckweg: _fest gibt t zurueck
def _fest(t):
    t = t.astimezone(TZ)
    return t.replace(tzinfo=dt.timezone(t.utcoffset()))

def echt_plus(t, minuten):
    """t + minuten in echter Zeit, auch ueber die Zeitumstellung; die Uhrzeit des Ergebnisses ist die, die dann gilt."""
    return _fest(t.astimezone(dt.timezone.utc) + dt.timedelta(minutes=minuten))

def now_tz():
    return _fest(dt.datetime.now(dt.timezone.utc))

def kap_plan(E):
    """V20 ENTLADE_FAKTOR_V1: die Kapazitaet, mit der der PLAN rechnet = nutzbar x Entladefaktor (kWh an der Steckdose je
    100 Punkte Anzeige). Laden bleibt x eta (Hin und Zurueck) -- das ergibt Laden = eta / Faktor. Ohne Faktor 1,0 (= V19)."""
    return E['kap_kwh'] * E.get('entlade_faktor', 1.0)

# ---------------- PLAN_FRIST_V1 (Paket 54, 25.12.2026): eine Frist fuer alle Teile des Plans ----------------
# Die App bricht den Planer nach einer festen Zeit ab und sagt sie ihm in ES_PLAN_FRIST_S (start.py KETTE_SCHRITTE); ohne Angabe gelten die 90 s, nach denen auch takt.py abbricht. Vorher hatte jeder Teil
# seine eigene Grenze (Suche 30 s, gemeinsame Rechnung 40 s, der Rest keine): Auf einem Home Assistant Green nahm die Suche ihre 30 s, danach fehlte die Zeit, Autos und Haushaltsgeraete mitzurechnen,
# und zusammen konnte es laenger dauern als erlaubt. Jetzt teilt sich alles eine Uhr: was nach der Suche noch kommt, wird zurueckgelegt, den Rest teilen sich die Suchen (Autos und Geraete brauchen je eine oder zwei mehr).
# Wo die Suche in ihrem Anteil fertig wird, rechnet er Zahl fuer Zahl wie bisher; ein mittlerer Rechner schaetzt frueher, dass es knapp wird, und sucht dann sparsamer (SUCHE_KNAPP_RUNDEN). _PLAN_UHR stellt nur main(); leer (Selbsttest, Nachrechnen) gelten opt_max_s und GEM_ZUSAMMEN_S.
PLAN_FRIST = True             # Rueckweg: sed -i 's/^PLAN_FRIST = True/PLAN_FRIST = False/' (diese Datei)
PLAN_FRIST_VORGABE_S = 90.0
PLAN_FRIST_RAND = 0.08        # dieser Teil der Frist bleibt frei
PLAN_SUCHE_MIN_S = 8.0        # so lange sucht er immer
PLAN_SUCHE_ANTEIL = 0.6       # laenger als dieser Teil der Frist dauert eine Suche nie
_PLAN_UHR = {}

def plan_frist():
    """PLAN_FRIST_V1: nach so vielen Sekunden bricht der Aufrufer den Planer ab."""
    try: x = float(os.environ.get('ES_PLAN_FRIST_S') or PLAN_FRIST_VORGABE_S)
    except ValueError: return PLAN_FRIST_VORGABE_S
    return x if 20.0 <= x <= 600.0 else PLAN_FRIST_VORGABE_S

def plan_uhr_stellen(ab, frist, nach_s, loeser_s, suchen):
    """PLAN_FRIST_V1: ab = Beginn des Programms (time.time()); nach_s = so lange dauert, was nach Suche und gemeinsamer Rechnung kommt; loeser_s = so lange duerfen deren Loeser rechnen; suchen = so oft wird gesucht."""
    _PLAN_UHR.clear()
    if PLAN_FRIST: _PLAN_UHR.update(ab=ab, frist=frist, bis=ab + frist * (1.0 - PLAN_FRIST_RAND) - nach_s, loeser=loeser_s, suchen=max(1, suchen), nach=nach_s)

def plan_suche_s(fest):
    """PLAN_FRIST_V1: so lange darf die Suche dauern, die jetzt beginnt (fest: die Grenze ohne Uhr)."""
    u = _PLAN_UHR
    if not u: return fest
    x = (u['bis'] - time.time() - u['loeser']) / max(1, u['suchen']); u['suchen'] -= 1
    return max(PLAN_SUCHE_MIN_S, min(x, max(fest, PLAN_SUCHE_ANTEIL * (u['frist'] - PLAN_FRIST_VORGABE_S) + fest)))

def plan_gemeinsam_s(fest):
    """PLAN_FRIST_V1: so lange duerfen Autos, Geraete, Waerme und Akkus zusammen rechnen, ab jetzt."""
    return max(0.0, _PLAN_UHR['bis'] - time.time()) if _PLAN_UHR else fest

KERN_EINMAL = [False]   # KERN_EINMAL_V1: main() schaltet ein (nach --selftest); der Selbsttest liest wie V65 jedes Mal
_KERN_TEXT = {}

def kern_json(pfad):
    """KERN_EINMAL_V1 (17.10.2026, UMBAU 5.6): die eine Stelle, an der der Verteiler ~/modell/parameter.json liest. Im Lauf (KERN_EINMAL)
    einmal je Pfad -- derselbe Text fuer alle sieben Leser, auch wenn der Kern um 09:25 waehrend des Laufs schreibt; jeder Leser bekommt
    seine eigene geparste Kopie (wie V65). Eine Ausnahme beim Oeffnen gilt fuer alle Leser dieses Laufs (dieselbe wie V65). Wirft wie open/json."""
    if not KERN_EINMAL[0]:
        with open(pfad) as fh:
            return json.load(fh)
    if pfad not in _KERN_TEXT:
        try:
            with open(pfad) as fh:
                _KERN_TEXT[pfad] = (fh.read(), None)
        except Exception as e:
            _KERN_TEXT[pfad] = (None, e)
    t, e = _KERN_TEXT[pfad]
    if e is not None:
        raise e
    return json.loads(t)

def lese_entlade_faktor(eta, pfad=None, jetzt=None):
    """V20/V21: -> (faktor, quelle). Wirft nie. Quelle ~/modell/parameter.json, Parameter entlade_faktor (wert, status).
    Rueckfall = eta (byd_wirkungsgrad, konservativ wie zeitreihe/byd_manager)."""
    pfad = pfad or P['modell_datei']; jetzt = jetzt or now_tz()
    try:
        d = kern_json(pfad)   # KERN_EINMAL_V1
        p_ = (d.get('parameter') or {}).get('entlade_faktor') or {}
        if not str(p_.get('status', '')).startswith('OK'):
            raise ValueError('Lerner-Status %s' % str(p_.get('status'))[:60])
        f_ = float(p_.get('wert'))
        alter = (jetzt - dt.datetime.fromisoformat(d['stand'])).total_seconds() / 3600.0
        if alter > P['entlade_faktor_max_h']:
            raise ValueError('Lerner %.0f h alt' % alter)
        if not P['entlade_faktor_lo'] <= f_ <= P['entlade_faktor_hi']:
            raise ValueError('Faktor %.3f ausserhalb %.2f..%.2f' % (f_, P['entlade_faktor_lo'], P['entlade_faktor_hi']))
        return f_, 'OK: %.3f gelernt (n %s, Stand %s)' % (f_, p_.get('n'), str(d['stand'])[:16])
    except Exception as e:
        return eta, 'Rueckfall %.3f = byd_wirkungsgrad: %s' % (eta, str(e)[:80])

def lese_satt_unten(pfad=None, jetzt=None):
    """V23 SATT_UNTEN_V1: -> (satt_unten_c oder None, quelle). Wirft nie. Quelle ~/modell/parameter.json, Parameter satt_unten_c
    (wert, status) = ISG unten, wenn die WPM an ihrem max. Ruecklauf abschaltet. None -> Rueckfall Ziel - stopp_unten_k (V18)."""
    pfad = pfad or P['modell_datei']; jetzt = jetzt or now_tz()
    try:
        d = kern_json(pfad)   # KERN_EINMAL_V1
        p_ = (d.get('parameter') or {}).get('satt_unten_c') or {}
        if not str(p_.get('status', '')).startswith('OK'):
            raise ValueError('Kern-Status %s' % str(p_.get('status'))[:60])
        w_ = float(p_.get('wert'))
        alter = (jetzt - dt.datetime.fromisoformat(d['stand'])).total_seconds() / 3600.0
        if alter > P['satt_max_h']:
            raise ValueError('Kern %.0f h alt' % alter)
        if not P['satt_unten_lo'] <= w_ <= P['satt_unten_hi']:
            raise ValueError('satt_unten_c %.1f ausserhalb %.0f..%.0f' % (w_, P['satt_unten_lo'], P['satt_unten_hi']))
        return w_, 'OK: %.1f C gelernt (n %s, Stand %s)' % (w_, p_.get('n'), str(d['stand'])[:16])
    except Exception as e:
        return None, 'Rueckfall Ziel - %.0f K: %s' % (P['stopp_unten_k'], str(e)[:80])

RAUM_VORSCHAU = True  # RAUM_VORSCHAU_V1 (19.10.2026, Betreiber B): Rueckweg sed -i 's/^RAUM_VORSCHAU = True/RAUM_VORSCHAU = False/' ~/verteiler_teile/v141/vt_01_basis.py -- dann 6 h fest
TRAEG_H = 6.0         # TRAEG_V1: so lange traegt das Haus den Puffer unter der Holz-Grenze [gesetzt 14.10., Betreiber: 'so schnell kalt isses ja nicht';
                      # widerlegt, wenn das Wohnhaus-Mittel in einer Ueberbrueckung > 0,5 K faellt (kuerzer) oder nie > 0,2 K (laenger)]
PEAK_RESERVE_VIERTEL = 4   # WP_PEAK_V1: nach dem Lauf noch 1 h p25-Ueberschuss >= Aufnahme (Puffer gegen Wolken und zu kurz geschaetzte Laufzeit)
PEAK_LUFT_KWH = 5.0        # WP_PEAK_V1: bis zum Start bleibt der Puffer so weit ueber der Holz-Grenze
PEAK_MAX_VIERTEL = 32      # WP_PEAK_V1: laenger als 8 h bis zur Decke -> kein Peak-Start (Regel)
VOLL_EPS_KWH = 0.05     # VOLL_HORIZONT_V1: so nah an der Decke (Ladeziel) gilt der Akku im Plan als voll -- die SoC-Reihe rundet nicht, 0,05 kWh = 0,3 % von 17,5 kWh
LIVE_E = ent('haus.grundlast_kw')   # LAST_LIVE_V1: Betreiber 09.10. "muesste der richtige sensor sein" -- AC-Bus ohne WP, Bad-Heizstaebe, Heizstab und Auto (ANLAGE 1.1) = die Groesse des Lastprofils
LIVE_FENSTER_MIN = 6.0    # TAKT_V2 (V54, vorher 15): die letzten 6 min wie SONDE_LASTLIVE_V1 gemessen (Kopplung: takt.py ABW_FENSTER_MIN, Gegenprobe takt.py --gegenprobe); LAST_LIVE_V1: nie ueber den Anfang des laufenden Viertels -- der Plan springt nur an Viertelgrenzen,
                          # ein Fenster ueber die Grenze saehe das Ende einer Buchung als Ueberschuss (Review 10.10.: 19:30 Ende, 19:36 +3,6 kW Phantom)
LIVE_MIN_MIN = 3.0        # LAST_LIVE_V1: juenger ist das Viertel nicht auswertbar -> kein Startwert (der Verteiler laeuft :06/:21/:36/:51 = 6 min)
LIVE_DECKUNG = 0.6        # LAST_LIVE_V1: mindestens 60 % des Fensters mit Werten, sonst kein Startwert (Neustart, Ausfall)
LIVE_MAX_ALTER_MIN = 10.0  # LAST_LIVE_V1: meldet der Sensor laenger nichts (last_reported), gilt er als eingefroren (gemessen 10.10.: ~alle 12 s)
LIVE_MAX_KW = 100.0      # LIVE_MAX_V1 (24.12.2026): darueber ist es keine Grundlast, sondern ein kaputter Fuehler oder eine falsche Einheit (wie bei der PV, PV_LIVE_V1); vorher hielt der Plan dafuer den ganzen Akku zurueck
LIVE_SCHWELLE_KW = 0.3    # LAST_LIVE_V1: darunter kein Nachlauf (gesetzt; Rauschen Messung gegen Profil, Replay 10.10. in der Chronik)
NACHLAUF_VIERTEL = 16     # LAST_LIVE_V1: hoechstens 4 h Nachlauf -- so lang ist die Kern-Reihe last_nachlauf
LIVE_ROBUST_JE = 6        # LIVE_ROBUST_V1: je angefangene 6 Minuten darf eine Minute darunter liegen (Sonde 11.10.: 5 von 6 -> 5 statt 78 Ausloesungen durch Spitzen < 5 min)
LIVE_ROBUST_MIN_N = 3     # LIVE_ROBUST_V1: weniger volle Minuten mit Wert -> Mittel wie V50 (die Deckung prueft LIVE_DECKUNG)
NETZLADEN_MAX_KW = 5.0    # NETZLADEN_V1: hoechstens so viel Netzladung je Viertel (gemessen 11.10.: 4,5 kW sauber; der Gen24 kann 10), nur am eigenen Steller, siehe _nl_max_kw
NETZLADEN_MIN_KWH = 0.25  # NETZLADEN_V1: kleinere Mengen je Viertel nicht (1 kW ueber ein Viertel) -- ein Fenster fuer ein paar Wh ist nur Unruhe; je Lauf aus nl_min_kwh
NL_MIN_CODE_KWH = NETZLADEN_MIN_KWH

def nl_min_kwh(kw):
    """KLEINER_AKKU_V1 (V168) -> das kleinste Netzladen je Viertel (kWh) fuer einen Akku mit kw Ladeleistung: wie immer 0,25 (1 kW), unter 1 kW die halbe Leistung. Mit 0,25 lud ein Akku mit 800 W nie aus dem Netz. Rein."""
    return NL_MIN_CODE_KWH if kw >= NL_MIN_CODE_KWH / DT_H else 0.5 * max(0.0, kw) * DT_H

NETZLADEN_MARGE_CT = 1.0  # NETZLADEN_V1: Gewinn je gekaufter kWh mindestens (wie SPREAD_1CT_V1, Betreiber 09.10.: "jeder ct zaehlt")
PROGNOSE_BUCKET = 'prognose'
PROGNOSE_REIHEN = ('pv', 'haushalt', 'netzladen', 'live', 'erwartet', 'netz', 'export', 'akku_ein', 'akku_aus', 'soc', 'wp_el', 'wp_an', 'auto', 'ohm', 'puffer')
PROGNOSE_TIMEOUT_S = 30
NACHLAUF_TAU_H = 1.5      # LAST_LIVE_V1: Rueckfall ohne Kern-Wert exp(-t/1,5 h) -- gesetzt, nicht gemessen; der Kern misst last_nachlauf (MODELL_V13)
# NACHLAUF_KURZ_V1 (25.12.2026): eine Lastspitze rechnet der Plan kuerzer weiter, Anteil r(h) ** NACHLAUF_HOCH. Der Kern misst r an ganzen Vierteln gegen den
#   Median; der Verteiler sieht 6 min, und die erwarteten Geraete stehen schon im Plan. Gemessen an 44 Spitzen 11. bis 25.12.: Fehler
#   ueber 5 h 1,40 -> 0,97 kWh (ohne Nachlauf 0,98); von den +1,26 kWh zu viel sind rund 0,6 der Versatz des Plans selbst. Zweiter Leser, 21 Laeufe gegen den
#   eigenen Grundplan, Stunde 1 bis 4: wirklich 0,25 kWh mehr, bisher 0,82, neu 0,19. Haelt eine Last schon eine Stunde an, ist es zu wenig (jeder Lauf misst nach).
#   Rueckweg sed -i 's/^NACHLAUF_HOCH = 2.0/NACHLAUF_HOCH = 1.0/' ~/verteiler_teile/v170/vt_01_basis.py
NACHLAUF_HOCH = 2.0
TIB_DATEI = os.path.join(HOME, 'verteiler', 'tibber_letzt.json')   # TIBBER_ZWISCHEN_V1: das letzte gute Lesen (nur heute_/morgen_viertel, Status, Abruf)
PEAK_HALTEN_KW = 0.3    # PEAK_MITTEL_V1: ein anderer Start loest den alten nur ab, wenn er im Mittel mehr als 0,3 kW Ueberschuss mehr hat (07.10.: Kandidaten 8,5-8,9 kW)
PEAK_FEST_MIN = 30      # PEAK_MITTEL_V1: ab 30 min vor dem Start steht er fest (zwei Cron-Laeufe), solange er noch traegt
PEAK_VORHER_MIN = 60    # PEAK_MITTEL_V1: der Vorplan hoechstens 60 min alt (vier Cron-Laeufe; sonst frei wie V42)

# PV_FAKTOR_V1 (Review E-05): der Hauptplan rechnete mit der rohen Prognose; die Guete kuerzte nur Reserve (Band), Ladeziel (0,83) und
# Drossel. Jetzt EINMAL an der Quelle: Plan-PV = Prognose x sensor.pv_faktor_7_tage, hoechstens 1,0 (pv_faktor_7t.yaml: eine Prognose
# ANHEBEN ist die gefaehrliche Richtung -- die WP verliesse sich auf PV, die nicht kommt), mindestens 0,2. Fehlt der Faktor, ist er keine
# Zahl oder <= 0 (der Sensor meldet -1 bei AUSFALL) -> 1,0 wie V38, sichtbar in pv_faktor.quelle. Roh bleibt in plan_pv_w_roh: das
# Ladeziel rechnet roh x Band p25 (nicht f x p25), Tier 2 roh x min(f, Band) (= roh x Band wie V38, solange f >= Band), tage.pv_roh.
PV_FAKTOR_MIN = 0.2

# LERN_AUS_V1 (V163, 22.12.2026, BAU_2026-12-84 Regel 10): auf der Karte "Was die App gelernt hat" kann der Mensch das Lernen anhalten, einzeln oder ganz. Akku, Waermepumpe, Puffer und Haus
# haelt modell.py an (Status ohne OK, hier gilt der Rueckfallwert); den Sonnen-Faktor misst eine Vorlage in Home Assistant oder die App, darum fragt ihn der Verteiler selbst.
LERN_AUS_DATEI = os.path.join(HOME, 'verteiler', 'lern_ausnahmen.json')
LERN_AUS_TEXT = 'AUS: von Hand angehalten'   # wie basis/lernregel.py AUS_STATUS (ein/claude/lerner_gate.py haelt beide gleich)

def lern_aus(name, pfad=None):
    """LERN_AUS_V1: True = der Mensch hat das Lernen dieses Werts angehalten (werte.<name>.aus oder werte.alles.aus). Fehlende oder kaputte Datei: False. Wirft nie."""
    try:
        with open(pfad or LERN_AUS_DATEI, encoding='utf-8') as fh:
            j = json.load(fh)
        w = j['werte'] if j.get('fassung') == 'LERN_AUSNAHME_V1' else {}
        return any(bool(w[k].get('aus')) for k in ('alles', name) if isinstance(w.get(k), dict))
    except Exception:
        return False

def pv_faktor_anwenden(E, roh, aus=False):
    """PV_FAKTOR_V1: roh = Zustand von sensor.pv_faktor_7_tage (Text, Zahl, None oder die Ausnahme beim Lesen). Setzt E['pv_faktor']
    = {'wert', 'quelle'}, E['plan_pv_w_roh'] und die Plan-PV (plan_pv_w, plan_tage) x f. Wirft nie. -> f
    aus (LERN_AUS_V1): das Lernen ist angehalten -> f = 1,0, der gelernte Wert steht nur in 'gelernt'."""
    try:
        if isinstance(roh, Exception):
            raise ValueError(str(roh)[:60])
        v = float(roh)
        if math.isnan(v) or math.isinf(v):
            raise ValueError('%s' % roh)
        if v <= 0.0:
            raise ValueError('%s (Sensor-Ausfall)' % roh)
        fx = min(1.0, max(PV_FAKTOR_MIN, v))
        q = ('OK: 7-Tage-Faktor %.4f' % v) + ('' if fx == v else ' -> %.2f (Klemme %.1f..1,0)' % (fx, PV_FAKTOR_MIN))
    except Exception as e:
        fx = 1.0; q = 'RUECKFALL 1,0 (Prognose roh): %s' % e
    gelernt = fx if aus and q.startswith('OK') else None
    if aus:
        fx = 1.0; q = LERN_AUS_TEXT
    E['plan_pv_w_roh'] = list(E['plan_pv_w'])
    E['plan_pv_w'] = [w * fx for w in E['plan_pv_w_roh']]
    if isinstance(E.get('plan_tage'), dict) and fx != 1.0:   # V33 Sauna-Woche: dieselbe Wahrheit hinter dem Plan-Ende
        try:
            E['plan_tage'] = {d: [float(x) * fx for x in v] for d, v in E['plan_tage'].items()}
        except Exception:
            q += ' . tage roh (unlesbar)'
    E['pv_faktor'] = dict({'wert': round(fx, 4), 'quelle': q[:100]}, **({'gelernt': round(gelernt, 4)} if gelernt is not None else {}))
    return fx

# PV_HEUTE_V1 (15.10.2026, Betreiber 17:09: "die 3,8kwh die ich eingespeist habe profilaktisch in den akku"): am 15.10. lieferte die PV
# 34,0 statt der prognostizierten 51,1 kWh (0,66 = das p10 der Messung PROG_UNRUHE_V1); der Plan rechnete den ganzen Tag mit der
# Prognose x 7-Tage-Faktor 1,0 -- die Drossel gab ~50 % des Ueberschusses ab, der Akku blieb bei 65,7 % (Ladeziel 70/80), und um
# 16:51 'lud' der Plan noch (die Akku-Kachel fiel auf die Momentanlast). Jetzt: ist von heute schon so viel Prognose vergangen
# (PV_HEUTE_MIN_KWH), gilt fuer den Rest von heute r = gemessen / prognostiziert-bisher (Rolle pv.heute_kwh gegen
# Rolle pv.prognose_heute_kwh minus Rest, beide Open-Meteo-Summe, dieselbe Quelle wie PLAN48): Plan-PV = roh x min(f, r), roh x min(1, r)
# (das Ladeziel rechnet darauf noch x Band). Nur nach unten (die gefaehrliche Richtung, wie PV_FAKTOR_V1), nie unter PV_HEUTE_MIN_R.
# Gesetzt, nicht gemessen: 3 kWh Mindest-Prognose bisher (ab ~2 h Sonne), Untergrenze 0,3. Widerlegt, wenn ein Tag am Morgen schwach
# und am Nachmittag stark ist und die WP deshalb am Nachmittag zu spaet startet (Lauf-Protokoll: Tier 1 verpasst bei Export).
PV_HEUTE_MIN_KWH = 3.0
PV_HEUTE_MIN_R = 0.3
# PROGNOSE_SUMME_V1 (V126, 23.11.2026, EW3 T2): ist die Summen-Rolle pv.prognose_heute_kwh an einem vorhandenen PV-Ding NICHT zugeordnet, aber die
# Listen-Rolle je Dach (pv.prognose_heute_daecher_kwh), steht in PV_HEUTE_E die Liste; pv_heute liest jede Entity und bildet die Summe (ein toter oder
# unlesbarer Eintrag -> die Ausnahme, wie eine tote Summe: 'RUECKFALL ohne heute'); der Status nennt die Summe ('ohne Vorlage: ...'). Ohne Liste wie
# ent_o (RolleFehlt bleibt der Abbruch von V109). Mit Summen-Rolle (Referenzstandort) unveraendert. pv.prognose_rest_kwh hat keine Liste: wie V125.
# PROGNOSE_HEUTE_V1 (V155, 21.12.2026, RECHERCHE_2026-12-73 Abschn. 2a): ein Haus mit PV ohne jede Prognose-Entity in Home Assistant (Kostal, Sofar, Fronius ohne
# Zusatz-Integration) brach beim Laden ab -- kein Plan, obwohl die 48-h-Reihe die Stundenprognose aus evcc oder der eigenen Prognose der App traegt.
# Jetzt: weder Summe noch Liste je Dach -> die Marke _REST_STUNDEN; heute = die Tagessumme derselben Stundenprognose (E['plan_tage']), und auch der Rest
# kommt dann aus ihr, egal ob seine Rolle zugeordnet ist (heute minus Rest braucht EINE Quelle). Nur Formfallback oder kein Tag: 'RUECKFALL ohne heute'.
# Mit Summen-Rolle oder Liste (Referenzstandort): zeichengleich. Rueckweg: PROGNOSE_HEUTE = False.
PROGNOSE_HEUTE = True
_REST_STUNDEN = '#stundenprognose'


def summe_o(summe, liste):
    try:
        return ent_o(summe)
    except _VT_ANLAGE.RolleFehlt as e_s:
        try:
            l_ = _VT_ANLAGE.liste(liste)
        except _VT_ANLAGE.RolleFehlt:
            l_ = []
        if not l_:
            if not (PROGNOSE_HEUTE and summe == 'pv.prognose_heute_kwh'):   # PROGNOSE_HEUTE_V1 (V155)
                raise e_s
            l_ = _REST_STUNDEN
        return l_ if isinstance(l_, str) else list(l_)


def summe_lesen(ha, L, E):
    """PROGNOSE_SUMME_V1: die Summe der Liste je Dach; wirft bei einem toten oder unlesbaren Eintrag (der Leser nimmt die Ausnahme wie bei einer
    toten Summe). Der Ersatz steht im Status (E['ohne_vorlage']). -> Zahl."""
    w_ = []
    for e_ in L:
        v_ = float(ha.state(e_)['state'])
        if math.isnan(v_) or math.isinf(v_):
            raise ValueError('%s %s' % (e_, v_))
        w_.append(v_)
    E.setdefault('ohne_vorlage', []).append('PV-Prognose heute = Summe je Dach (%d)' % len(L))
    return sum(w_)


# PROGNOSE_REST_V1 (V129, 28.11.2026, Buendel e0312c 'Prognose-Summen zu Ende'): pv.prognose_rest_kwh hat keine Liste je Dach. Ist die Rolle an einem
# vorhandenen PV-Ding NICHT zugeordnet (Katalog V25: Pflicht nur ohne Stundenprognose, ersatz_eintrag aus.zeitreihe_plan_48h), steht in PV_HEUTE_E die
# Marke _REST_STUNDEN; pv_heute rechnet den Rest aus der Stundenprognose, die der Verteiler ohnehin liest (Attribut pv_w der 48-h-Reihe von zeitreihe.py,
# dort aus energy/solar_forecast bzw. evcc): Summe der Stunden von heute ab jetzt, die laufende Stunde anteilig, roh (vor PV-Faktor und PV_HEUTE, wie die
# Summe heute). Status 'ohne Vorlage: PV-Prognose Rest aus der Stundenprognose' (Kanal ohne_vorlage). Ist die 48-h-Reihe selbst nur der Formfallback
# (tage_status 'AUS: PV-Quelle FALLBACK...': dort ist die PV von heute aus eben diesem Rest geformt), gibt es keinen Ersatz: die Ausnahme -> 'RUECKFALL ohne
# heute' wie ein toter Rest. Rolle zugeordnet (Referenzstandort): wie V128, tot bleibt tot. Ohne PV-Ding None wie ent_o. Kein Abbruch beim Laden mehr ohne rest.


def rest_o(schluessel):
    """PROGNOSE_REST_V1: wie ent_o; ist die Rolle an einem vorhandenen Ding nicht zugeordnet: die Marke _REST_STUNDEN (der Rest aus der Stundenprognose)."""
    try:
        return ent_o(schluessel)
    except _VT_ANLAGE.RolleFehlt:
        return _REST_STUNDEN


def rest_aus_stunden(E, jetzt):
    """PROGNOSE_REST_V1: der Rest von heute (kWh) aus der rohen Stundenprognose der 48-h-Reihe (E['pv_roh_quelle'], Zeiten E['plan_zeiten']; je Stunde
    die mittlere Leistung in W): jede Stunde mit ihrem Anteil an [jetzt, Mitternacht). Wirft ohne echte Stundenprognose (Formfallback) oder bei einem
    unlesbaren Wert -- der Leser nimmt die Ausnahme wie bei einem toten Rest. Der Ersatz steht im Status (E['ohne_vorlage']). -> Zahl."""
    if str(E.get('plan_tage_status') or '').startswith('AUS: PV-Quelle FALLBACK'):
        raise ValueError('ohne Rolle, nur Formfallback')
    roh = E.get('pv_roh_quelle')
    if roh is None:
        roh = E['plan_pv_w_roh']
    j_ = jetzt.astimezone(TZ)
    ende = dt.datetime(j_.year, j_.month, j_.day, tzinfo=TZ) + dt.timedelta(days=1)
    ende = dt.datetime(ende.year, ende.month, ende.day, tzinfo=TZ)   # Mitternacht nach Ortszeit (auch am Tag der Zeitumstellung)
    s_ = 0.0
    for z_, w_ in zip(E['plan_zeiten'], roh):
        v_ = float(w_)
        if math.isnan(v_) or math.isinf(v_) or v_ < 0.0:
            raise ValueError('Stundenprognose %s' % w_)
        a_ = max(z_, jetzt); b_ = min(z_ + dt.timedelta(hours=1), ende)
        if b_ > a_:
            s_ += v_ / 1000.0 * (b_ - a_).total_seconds() / 3600.0
    E.setdefault('ohne_vorlage', []).append('PV-Prognose Rest aus der Stundenprognose')
    return s_


# REST_PRUEFEN_V1 (V130, 16.11.2026, Buendel e0412a, B2 des Zweitpruefers e0312c): der Rest aus der Stundenprognose (Ersatz ohne Rolle rest) und die
# Summe heute kommen aus zwei Quellen. Passen sie nicht zusammen, kippt r = gemessen / (heute - Rest): deckt die Summe zu wenig, hob der Ersatz die PV
# von heute bis zur Rohprognose an (gemessen +43 %); war heute kleiner als der Rest, sagte pv_heute nur 'OK: zu frueh'. Jetzt prueft rest_pruefen() den
# Ersatz gegen die Summe heute: unstimmig ist Rest > heute oder der Faktor k = heute / Tagessumme der Stundenprognose (E['plan_tage'] des heutigen Tags,
# vor dem PV-Faktor) ausserhalb [1 / PV_REST_FAKTOR_MAX, PV_REST_FAKTOR_MAX]; ohne Tagessumme ist der Ersatz nicht pruefbar und gilt als unstimmig
# (vorsichtig). Unstimmig -> pv_heute rechnet wie ohne heute ('RUECKFALL ohne heute: rest: unstimmig ...', wie ein toter Rest) und der Status nennt es
# (Kanal ohne_vorlage statt des Ersatz-Texts). [Schranke gesetzt: 1,2 -- dieselbe Quelle (Energie-Dashboard) traegt Stunden und Tag; widerlegt, wenn ein
# Standort mit stimmigen Quellen (Summe heute = Tagessumme der Stunden +/- 5 %) regelmaessig RUECKFALL zeigt oder ein Tag mit k innerhalb 1,2 die PV
# von heute ueber die gemessene hebt.] Mit Rolle rest (Referenzstandort): nie gefragt.
# REST_FORM_HINWEIS_V1 (V130, B3): ohne Rolle rest UND ohne Stundenprognose (die 48-h-Reihe ist nur der Formfallback von zeitreihe.py) rechnet
# zeitreihe.py die PV von heute ab jetzt mit 0 -- der Plan vorsichtig, aber still. Der Status des Verteilers nennt es jetzt (Kanal ohne_vorlage, Wortlaut
# von zeitreihe.py), kein FEHLER. Referenzstandort (Rolle rest zugeordnet): nie.
PV_REST_FAKTOR_MAX = 1.2   # REST_PRUEFEN_V1 (V130): Summe heute / Tagessumme der Stundenprognose hoechstens so weit neben 1 (beide Richtungen)
# B2_TOLERANZ_V1 (21.11.2026, V133, Buendel e0812a; offen seit e0412a): 'Rest > heute' hatte keine Toleranz (1e-9). Vor Sonnenaufgang ist der Rest aus der
# Stundenprognose der ganze Tag -- gegen eine Summe heute aus derselben Quelle entscheidet dann die Rundung: die 48-h-Reihe traegt die Stunden in ganzen W,
# die Tage in 0,01 kW (zeitreihe.py tage_aus_pv), eine Summen-Entity ihre eigene Stellenzahl. Gemessen an 1001 Verteiler-Eingaengen 10.-20.11. (Rest aus
# pv_roh_quelle gegen die Tagessumme der Stunden, nachgestellt -- Referenzstandort hat die Rolle rest): Rest > Tagessumme in 138 Laeufen (14 %), alle zwischen 0 und
# 7 Uhr, hoechstens 0,021 kWh (Median 0,005; relativ hoechstens 0,37 %); von 8 bis 23 Uhr nie. Schranke der Rundung: 17 PV-Stunden x (0,005 + 0,0005) kWh
# = 0,094 kWh. Toleranz absolut REST_TOLERANZ_KWH = 0,1 kWh (keine relative: die Rundung waechst nicht mit der Anlage). Innerhalb der Toleranz gilt der
# Ersatz als stimmig (die Faktor-Pruefung laeuft danach wie bisher; pv_heute sagt dann 'OK: zu frueh' wie in jeder Nacht). Ein echter Fehler (Rest mehr
# als 0,1 kWh ueber heute) bleibt 'unstimmig' wie V130. Mit Rolle rest (Referenzstandort): nie gefragt. [Widerlegt, wenn ein Standort mit stimmigen Quellen nachts
# weiter 'Rest unstimmig (Rest x > heute y)' mit x - y unter ~1 % zeigt -- dann rundet seine Summen-Entity groeber, die Toleranz an ihr messen.]
# Rueckweg: sed -i 's/^B2_TOLERANZ = True/B2_TOLERANZ = False/' ~/verteiler_teile/v141/vt_01_basis.py
B2_TOLERANZ = True
REST_TOLERANZ_KWH = 0.1   # B2_TOLERANZ_V1 (V133): so weit darf der Ersatz-Rest ueber der Summe heute liegen (Rundung der Stundenprognose)
REST_FORM_TEXT = 'PV-Prognose Rest heute 0 (keine Rolle, keine Stundenprognose)'   # REST_FORM_HINWEIS_V1 (V130): derselbe Wortlaut wie zeitreihe.py PROGNOSE_REST_ZR_V1


HEUTE_FORM_TEXT = 'PV-Prognose heute unbekannt (nur grobe Form aus dem Rest)'   # PROGNOSE_HEUTE_V1 (V155): Rolle rest da, heute nicht, keine Stundenprognose
# PV_ERSATZ_SAGEN_V1 (22.12.2026, Gesamtpruefung): fehlt die Solarprognose, rechnet die 48-h-Reihe mit dem letzten Stand oder dem Mittel weiter und nennt es im
# Attribut pv_ersatz; hier kommt der Satz in den Status. 'kurz' (die Quelle reicht nur nicht bis zum Plan-Ende) ist kein Ausfall und bleibt still.
# PV_ABGEREGELT_VT_V1: hat der Wechselrichter heute abgeregelt (Attribut abgeregelt_heute des PV-Faktors, basis/pv_faktor.py), sagt gemessen / Prognose nichts
# ueber die Sonne: diese Stunden fallen aus gemessen und Prognose von heute heraus (Attribut abgeregelt_kwh), und die Leistung von jetzt gilt nicht, solange die Abregelung laeuft oder gerade endete.
# Ohne die Attribute (Referenzstandort) wie bisher. Rueckweg: sed -i 's/^PV_ABGEREGELT_VT = True/PV_ABGEREGELT_VT = False/'
PV_ABGEREGELT_VT = True


# PV_SCHATTEN_V1 (25.12.2026, Nutzer 11:01; BAU_2026-12-70_PREIS_PV Abschn. 13): die App lernt aus der Messung, zu welcher Stunde ein Baum oder ein Haus der PV die Sonne
# nimmt (basis/pv_schatten.py, dort auch die Selbstpruefung und die Messung), und legt 24 Faktoren je UTC-Stunde in ihre Entity (dort EID). Der Verteiler nimmt sie nach dem
# 7-Tage-Faktor auf Plan-PV, Rohprognose und Tage, beide zusammen nie ueber der Prognose; alles dahinter (PV_HEUTE, PV_JETZT, Ladeziel) sieht nur noch diese Kurve.
# Ohne die Entity, im Zustand lernt oder aus und bei angehaltenem Lernen wie bisher. Rueckweg: sed -i 's/^PV_SCHATTEN = True/PV_SCHATTEN = False/'
PV_SCHATTEN = True
PV_SCHATTEN_ALT_H = 3.0   # so alt darf der Stand sein (die App legt ihn alle fuenf Minuten neu)


def pv_schatten_lesen(ha):
    """PV_SCHATTEN_V1: -> Zustand der Entity von basis/pv_schatten.py oder die Ausnahme beim Lesen. Wirft nie."""
    try:
        from basis import pv_schatten as ps_
        return ha.state(ps_.EID)
    except Exception as e:
        return e


def pv_schatten_anwenden(E, z, jetzt, aus=False):
    """PV_SCHATTEN_V1: z = Zustand der Entity von basis/pv_schatten.py (dict oder die Ausnahme beim Lesen), nach pv_faktor_anwenden. Aendert plan_pv_w, plan_pv_w_roh und plan_tage und setzt
    E['pv_schatten'] = {'tage_ohne' (plan_tage davor, None ohne Tage; auch fuer lernen.py skala_pruefen), 'decke_w' (die Prognose, Grenze in PV_HEUTE)} sowie pv_faktor.schatten (Fehlerkanal). Wirft nie. -> True, wenn er wirkt"""
    try:
        if not PV_SCHATTEN or aus or not isinstance(z, dict) or z.get('state') != 'an':
            return False
        a = z['attributes']
        if abs((jetzt - parse_iso(a['stand'])).total_seconds()) > PV_SCHATTEN_ALT_H * 3600.0:
            raise ValueError('Stand von %s' % str(a['stand'])[:16])
        F = [float(x) for x in a['faktor']]
        if len(F) != 24 or not all(math.isfinite(x) and 0.0 < x <= 3.0 for x in F):
            raise ValueError('Faktoren unlesbar')
        fx = float(E['pv_faktor']['wert'])
        F = [min(x, 1.0 / fx) for x in F]
        je = lambda t: F[t.astimezone(dt.timezone.utc).hour]
        pv = [w * je(t) for w, t in zip(E['plan_pv_w'], E['plan_zeiten'])]
        roh = [w * je(t) for w, t in zip(E['plan_pv_w_roh'], E['plan_zeiten'])]
        T = alt = E.get('plan_tage')
        if isinstance(T, dict):
            N = {}
            for d, w in T.items():
                t0 = dt.datetime.combine(dt.date.fromisoformat(d), dt.time(0), tzinfo=TZ).astimezone(dt.timezone.utc)
                N[d] = [float(x) * F[(t0 + dt.timedelta(hours=i)).hour] for i, x in enumerate(w)]
            T = N
        E['pv_schatten'] = {'tage_ohne': alt if isinstance(alt, dict) else None, 'decke_w': list(E['plan_pv_w_roh'])}
        E['plan_pv_w'], E['plan_pv_w_roh'], E['plan_tage'] = pv, roh, T
        ab_, st_ = E.get('pv_abgeregelt_kwh'), E.get('pv_abgeregelt_h')   # die Prognose der abgeregelten Stunden von heute traegt dieselbe Form, sonst zoege PV_HEUTE zu viel ab
        if ab_ and st_ and len(ab_) == len(st_):
            t0 = dt.datetime.combine(jetzt.astimezone(TZ).date(), dt.time(0), tzinfo=TZ)
            E['pv_abgeregelt_kwh'] = [(i_, p_ * je(t0.replace(hour=h_))) for (i_, p_), h_ in zip(ab_, st_)]
        E['pv_faktor']['schatten'] = [[int(h), round(float(x), 2)] for h, x in a.get('stunden') or []]
        return True
    except Exception as x:
        if isinstance(E.get('pv_faktor'), dict):
            E['pv_faktor']['schatten_status'] = ('RUECKFALL ohne Schatten: %s' % x)[:90]
        return False


def pv_schatten_summe(E, wert, jetzt, rest):
    """PV_SCHATTEN_V1: eine Tagessumme (rest: ab jetzt) der Prognose aus einer Entity kennt den Schatten nicht -- im Verhaeltnis der Stunden mitgenommen, sonst passte
    gemessen / Prognose bis jetzt nicht zur Kurve. Alles andere unveraendert."""
    try:
        tag = jetzt.astimezone(TZ).date().isoformat(); ohne = ((E.get('pv_schatten') or {}).get('tage_ohne') or {}).get(tag)
        if not ohne:
            return wert
        t0 = dt.datetime.combine(jetzt.astimezone(TZ).date(), dt.time(0), tzinfo=TZ).astimezone(dt.timezone.utc)
        h = (jetzt.astimezone(dt.timezone.utc) - t0).total_seconds() / 3600.0 if rest else 0.0
        g = [min(1.0, max(0.0, i + 1.0 - h)) for i in range(len(ohne))]
        a, b = (sum(float(x) * k for x, k in zip(L, g)) for L in (ohne, E['plan_tage'][tag]))
        return float(wert) * b / a if a > 0.0 else wert
    except Exception:
        return wert


def pv_ersatz_sagen(E, a):
    z_ = a.get('pv_ersatz')
    E['pv_ersatz'] = z_ if isinstance(z_, dict) else None
    ov_ = E.get('ohne_vorlage') or []
    if E['pv_ersatz'] and z_.get('art') in ('ausfall', 'keine') and z_.get('text') and KEINE_PROGNOSE_TEXT not in ov_:
        E['ohne_vorlage'] = [x_ for x_ in ov_ if x_ not in (REST_FORM_TEXT, HEUTE_FORM_TEXT)] + [str(z_['text'])[:200]]


def abgeregelt_heute(attribute):
    """-> die Stunden von heute, in denen der Wechselrichter abgeregelt hat (sortiert); [] ohne Angabe oder bei fremder Form"""
    v_ = (attribute or {}).get('abgeregelt_heute') if PV_ABGEREGELT_VT else None
    return sorted(h_ for h_ in v_ if isinstance(h_, int) and 0 <= h_ <= 23) if isinstance(v_, list) else []


def abgeregelt_stunden(attribute):
    """PV_SCHATTEN_V1: -> die Ortsstunden zu abgeregelt_kwh oder None"""
    try:
        return [int(h_) for h_ in attribute['abgeregelt_stunden'] if 0 <= int(h_) < 24]
    except (KeyError, TypeError, ValueError):
        return None


def abgeregelt_kwh(attribute):
    """-> [(gemessen, Prognose)] je abgeregelter Stunde von heute in kWh oder None"""
    try:
        w_ = [(float(i_), float(p_)) for i_, p_ in attribute['abgeregelt_kwh']]
        return w_ if w_ and all(math.isfinite(x_) and x_ >= 0.0 for z_ in w_ for x_ in z_) else None
    except (KeyError, TypeError, ValueError):
        return None


KEINE_PROGNOSE_TEXT = 'keine PV-Prognose: der Plan rechnet ohne Sonne, bitte die Daecher eintragen'   # PROGNOSE_HEUTE_V1 (V155)


def rest_tagessumme(E, jetzt):
    """REST_PRUEFEN_V1 (V130): die Tagessumme (kWh) der Stundenprognose fuer den heutigen Tag (E['plan_tage'], die 24 Stunden ab 00:00, vor dem PV-Faktor
    zurueckgerechnet). -> Zahl oder None (keine Tage, Tag fehlt, unlesbar, <= 0)."""
    try:
        v_ = (E.get('plan_tage') or {})[jetzt.astimezone(TZ).strftime('%Y-%m-%d')]
        s_ = sum(float(x_) for x_ in v_)
        fx_ = float((E.get('pv_faktor') or {}).get('wert', 1.0))
        if fx_ != 1.0 and 'tage roh' not in str((E.get('pv_faktor') or {}).get('quelle')):   # pv_faktor_anwenden hat die Tage mit dem Faktor gerechnet
            s_ = s_ / fx_
        return s_ if s_ > 0.0 and not (math.isnan(s_) or math.isinf(s_)) else None
    except Exception:
        return None


def heute_aus_stunden(E, jetzt):
    """PROGNOSE_HEUTE_V1 (V155): die Prognose fuer den ganzen heutigen Tag (kWh) aus der Stundenprognose der 48-h-Reihe. Wirft ohne echte Stundenprognose
    (Formfallback) und ohne Tagessumme -- der Leser nimmt die Ausnahme wie bei einer toten Summe. Der Ersatz steht im Status (E['ohne_vorlage']). -> Zahl."""
    if 'FALLBACK' in str(E.get('plan_tage_status') or ''):
        raise ValueError('ohne Rolle, nur Formfallback')
    t_ = rest_tagessumme(E, jetzt)
    if t_ is None:
        raise ValueError('ohne Rolle, keine Tagessumme der Stundenprognose')
    # Beginnt die Quelle heute erst ab jetzt (evcc), traegt der Vormittag 0: gemessen / 'bisher' waere viel zu gross und die Kuerzung entfiele. Der erste
    # Tag mit PV danach sagt, wann die Prognose sonst anfaengt; faengt heute mehr als 1 h spaeter an oder fehlt dieser Tag, gilt heute als unbekannt.
    h_ = jetzt.astimezone(TZ).strftime('%Y-%m-%d')
    A_ = {d_: next((i_ for i_, x_ in enumerate(w_) if float(x_) > 0.0), None) for d_, w_ in (E.get('plan_tage') or {}).items() if d_ >= h_}
    n_ = next((A_[d_] for d_ in sorted(A_) if d_ > h_ and A_[d_] is not None), None)
    if n_ is None or A_[h_] > n_ + 1:
        raise ValueError('ohne Rolle, Prognose erst ab jetzt')
    E.setdefault('ohne_vorlage', []).append('PV-Prognose heute aus der Stundenprognose')
    return t_


def rest_pruefen(E, heute, rest, jetzt):
    """REST_PRUEFEN_V1 / REST_FORM_HINWEIS_V1 (V130): nur ohne Rolle rest (PV_HEUTE_E[2] == _REST_STUNDEN). rest = der Ersatz aus rest_aus_stunden
    oder dessen Ausnahme. Formfallback (B3): der Hinweis REST_FORM_TEXT in ohne_vorlage, rest bleibt (die Ausnahme). Zahl (B2): gegen die Summe heute
    pruefen -- stimmig: rest; unstimmig: ValueError (pv_heute -> RUECKFALL ohne heute), der Ersatz-Text in ohne_vorlage wird durch die Unstimmigkeit
    ersetzt. Eine unlesbare Summe heute: rest (pv_heute faellt ohnehin zurueck). -> rest oder Ausnahme."""
    if isinstance(rest, Exception):
        ts_ = str(E.get('plan_tage_status') or '')
        if ts_.startswith('AUS: PV-Quelle FALLBACK'):   # derselbe Test wie rest_aus_stunden
            E.setdefault('ohne_vorlage', []).append(HEUTE_FORM_TEXT if PV_HEUTE_E[1] == _REST_STUNDEN and not _REST_OHNE_ROLLE else REST_FORM_TEXT)
            if PV_HEUTE_E[1] == _REST_STUNDEN and not any(E.get('pv_roh_quelle') or ()):   # PROGNOSE_HEUTE_V1: angenommen, aber ohne jede Quelle -- der Mensch muss es wissen
                E['ohne_vorlage'].append(KEINE_PROGNOSE_TEXT)
        return rest
    try:
        h_ = float(heute); r_ = float(rest)
        if math.isnan(h_) or math.isinf(h_):
            raise ValueError
    except Exception:
        return rest
    t_ = rest_tagessumme(E, jetzt)
    if r_ > h_ + (REST_TOLERANZ_KWH if B2_TOLERANZ else 1e-9):   # B2_TOLERANZ_V1 (V133)
        u_ = 'Rest %.1f > heute %.1f kWh' % (r_, h_)
    elif t_ is None:
        u_ = 'ohne Tagessumme der Stundenprognose nicht pruefbar'
    elif not (1.0 / PV_REST_FAKTOR_MAX <= h_ / t_ <= PV_REST_FAKTOR_MAX):
        u_ = 'heute %.1f / Stunden %.1f kWh = %.2f, Schranke %.1f' % (h_, t_, h_ / t_, PV_REST_FAKTOR_MAX)
    else:
        return rest
    ov_ = E.setdefault('ohne_vorlage', [])
    if 'PV-Prognose Rest aus der Stundenprognose' in ov_:
        ov_.remove('PV-Prognose Rest aus der Stundenprognose')
    ov_.append('PV-Prognose Rest unstimmig (%s): PV heute ohne Kuerzung' % u_)
    return ValueError('unstimmig: %s' % u_)


PV_HEUTE_E = (ent_o('pv.heute_kwh'), summe_o('pv.prognose_heute_kwh', 'pv.prognose_heute_daecher_kwh'), rest_o('pv.prognose_rest_kwh'))
_REST_OHNE_ROLLE = PV_HEUTE_E[2] == _REST_STUNDEN
if PV_HEUTE_E[1] == _REST_STUNDEN:   # PROGNOSE_HEUTE_V1 (V155): heute und Rest aus EINER Quelle
    PV_HEUTE_E = (PV_HEUTE_E[0], _REST_STUNDEN, _REST_STUNDEN)
# PV_HEUTE_E: PROGNOSE_REST_V1 (V129): ohne Rolle rest die Marke der Stundenprognose; PROGNOSE_SUMME_V1 (V126): ohne Summen-Rolle die Liste je Dach; DINGE_NULL_V1 (V110): ent_o -- ohne PV-Ding None, pv_heute_anwenden meldet dann 'unlesbar' und kuerzt nichts

def pv_tag_max(E):
    """PV_GROSS_V1: mehr kWh je Tag gelten als unlesbar. 300 reichen bis rund 50 kWp; eine groessere Anlage hat das Dreifache ihrer eigenen Prognose als Grenze, sonst kuerzte dort nie etwas."""
    try: g = 3.0 * sum(float(w) for w in (E.get('pv_roh_quelle') or E.get('plan_pv_w_roh') or E.get('plan_pv_w') or ())) / 1000.0
    except Exception: g = 0.0
    return max(300.0, g) if math.isfinite(g) else 300.0


def pv_heute_anwenden(E, ist, heute, rest, jetzt):
    """PV_HEUTE_V1: ist/heute/rest = Zustaende (Text, Zahl, None oder die Ausnahme beim Lesen) der drei PV_HEUTE_E. Kuerzt plan_pv_w und
    plan_pv_w_roh fuer die Stunden von heute (Ortsdatum von jetzt) mit r = ist / (heute - rest); nur r < 1. Setzt E['pv_heute'] =
    {'status', 'r', 'stunden'}; im Attribut pv_faktor stehen 'heute_status' (immer, Fehlerkanal) und 'heute' (r, nur bei Kuerzung).
    Wirft nie. -> r oder None"""
    if not PV_HEUTE:
        return None
    try:
        w = []
        for x, n in ((ist, 'ist'), (heute, 'heute'), (rest, 'rest')):
            if isinstance(x, Exception):
                raise ValueError('%s: %s' % (n, str(x)[:40]))
            v = float(x)
            if math.isnan(v) or math.isinf(v) or v < 0.0 or v > pv_tag_max(E):
                raise ValueError('%s %s' % (n, x))
            w.append(v)
        ist_k, heute_k, rest_k = w
        bisher = heute_k - rest_k
        if E.get('pv_abgeregelt'):   # PV_ABGEREGELT_VT_V1: diese Stunden messen die Grenze, nicht die Sonne -- aus beiden Seiten heraus; ohne ihre Werte keine Kuerzung
            ab_ = E.get('pv_abgeregelt_kwh')
            if ab_ is None or bisher - sum(p_ for _i, p_ in ab_) < PV_HEUTE_MIN_KWH:
                E['pv_heute'] = {'status': 'OK: Wechselrichter hat heute abgeregelt, keine Kuerzung', 'r': None, 'stunden': 0}
                if isinstance(E.get('pv_faktor'), dict):
                    E['pv_faktor']['heute_status'] = E['pv_heute']['status'][:60]
                return None
            ist_k = max(0.0, ist_k - sum(i_ for i_, _p in ab_)); bisher -= sum(p_ for _i, p_ in ab_)
            for i_, p_ in sorted(ab_, key=lambda x_: -x_[0] / x_[1] if x_[1] > 0.0 else 0.0):   # wie basis/pv_faktor.py: lief die Stunde trotz Grenze besser als der Rest, zaehlt sie mit
                if i_ * bisher > ist_k * p_:
                    ist_k += i_; bisher += p_
        if bisher < PV_HEUTE_MIN_KWH:
            E['pv_heute'] = {'status': 'OK: zu frueh (%.1f kWh Prognose bisher < %.0f)' % (bisher, PV_HEUTE_MIN_KWH), 'r': None, 'stunden': 0}
            if isinstance(E.get('pv_faktor'), dict):
                E['pv_faktor']['heute_status'] = E['pv_heute']['status'][:60]
            return None
        r_ = max(PV_HEUTE_MIN_R, min(1.0, ist_k / bisher))
        tag = jetzt.astimezone(TZ).date(); n = 0; dk_ = (E.get('pv_schatten') or {}).get('decke_w') or [math.inf] * len(E['plan_zeiten'])   # PV_SCHATTEN_V1: nie ueber die Prognose
        if PV_LIVE:   # PV_LIVE_V1 (V108): Tagesfaktor f + 0,5 x (r - f), beide Richtungen, hoechstens 1,0; roh wie V63 nur nach unten
            fx = (E.get('pv_faktor') or {}).get('wert', 1.0)
            r2 = max(PV_HEUTE_MIN_R, min(PV_HEUTE_MAX_R, ist_k / bisher))
            m_ = min(1.0, fx + PV_HEUTE_ANTEIL * (r2 - fx))
            roh = E.get('plan_pv_w_roh') or list(E['plan_pv_w'])
            for i, z in enumerate(E['plan_zeiten']):
                if z.astimezone(TZ).date() == tag:
                    E['plan_pv_w'][i] = min(roh[i] * m_, dk_[i])
                    if r_ < 1.0:
                        roh[i] = roh[i] * r_
                    n += 1
            if E.get('plan_pv_w_roh') is not None:
                E['plan_pv_w_roh'] = roh
            E['pv_heute'] = {'status': 'OK: heute %.1f von %.1f kWh (%.2f) -> Tag x %.2f (halb)' % (ist_k, bisher, ist_k / bisher, m_),
                             'r': round(r_, 3), 'stunden': n, 'faktor': round(m_, 3)}
            if isinstance(E.get('pv_faktor'), dict):
                E['pv_faktor']['heute_status'] = E['pv_heute']['status'][:60]
                E['pv_faktor']['heute_faktor'] = round(m_, 3)
                if r_ < 1.0:
                    E['pv_faktor']['heute'] = round(r_, 3)
            return r_
        if r_ < 1.0:
            fx = (E.get('pv_faktor') or {}).get('wert', 1.0)
            roh = E.get('plan_pv_w_roh') or list(E['plan_pv_w'])
            for i, z in enumerate(E['plan_zeiten']):
                if z.astimezone(TZ).date() == tag:
                    E['plan_pv_w'][i] = min(roh[i] * min(fx, r_), dk_[i])
                    roh[i] = roh[i] * r_
                    n += 1
            if E.get('plan_pv_w_roh') is not None:
                E['plan_pv_w_roh'] = roh
        E['pv_heute'] = {'status': 'OK: heute %.1f von %.1f kWh (%.2f)%s' % (ist_k, bisher, ist_k / bisher, '' if r_ < 1.0 else ' -- keine Kuerzung'),
                         'r': round(r_, 3), 'stunden': n}
        if isinstance(E.get('pv_faktor'), dict):
            E['pv_faktor']['heute_status'] = E['pv_heute']['status'][:60]
            if r_ < 1.0:
                E['pv_faktor']['heute'] = round(r_, 3)
        return r_
    except Exception as e:
        E['pv_heute'] = {'status': ('RUECKFALL ohne heute: %s' % e)[:100], 'r': None, 'stunden': 0}
        if isinstance(E.get('pv_faktor'), dict):   # der Fehlerkanal steht im Attribut pv_faktor (Leser: Waechter-Hinweis, Popup)
            E['pv_faktor']['heute_status'] = E['pv_heute']['status'][:60]
        return None

# PV_JETZT_V1 (09.11.2026, V107, Betreiber 14:46: "es ist ja in beide richtungen wahr ... gestern kam viel weniger sonne als vorhergesagt,
# jetzt nachmittag ist es andersrum - wir muessen wohl noch aggressiver nach den live daten schauen aber halt nicht uebertreiben in beide
# richtungen"): am 09.11. lief der Morgen schwach (heute-Faktor 0,56, 7-Tage-Faktor 0,58), der Nachmittag lieferte ~0,9 der Rohprognose --
# der Plan von 14:21 rechnete fuer 14:15 mit 3,2 kW (gemessen 14:13: 5,1 kW), sah den Akku erst gegen 16 Uhr voll (14:28: schon 93 %) und
# 'frei jetzt ~0,4 kWh'; die Einschalt-Kachel blieb grau, waehrend die WP lief und eingespeist wurde (Betreiber 14:48). Jetzt: das Verhaeltnis
# gemessen / Rohprognose seit einem Lauf vor 30-75 min (Ziel 45; ~/verteiler/pv_jetzt.json, nur scharfe Laeufe schreiben) gilt fuer die
# laufende Stunde zur Haelfte, fuer die naechste zu einem Viertel, danach der bisherige Faktor (gemessen, s. u.); beide Richtungen (Betreiber 14:52: "auf einmal
# schnee aufm modul sind 100% falsch - und wettervorhersage massiv daneben ... deckel find ich nicht so ganz richtig"): r nach unten bis 0 (wirksam
# hoechstens zur Haelfte, Gewicht 0,5 -- Schnee halbiert die laufende Stunde, weiter senkt PV_HEUTE), nach oben nie ueber die im Fenster
# gemessene mittlere Leistung + 10 % (die Messung ist die Decke, kein fester Faktor). Nur die
# Plan-PV (plan_pv_w) -- roh bleibt fuer Ladeziel und Tier 2. Kein Bezugslauf, < 0,1 kWh Rohprognose im Fenster (Nacht, Daemmerung),
# Tageswechsel oder Zaehler rueckwaerts: wie V106, Grund in pv_faktor.jetzt_status. Die harte Regel (kein Netz fuer die WP) haelt der
# Netz-Stopp unabhaengig vom Plan. Gemessen (Rueckrechnung 11.10.-08.11., 682 h Plan 1 h voraus gegen Messung, ~/lernen/stunde.csv): die
# laufende Stunde mit Gewicht 0,5 -16 % Fehler (1,0: -11 %), die naechste mit 0,25 -2 % (1,0: +16 %, 0,5: +2 %), ohne die Decke +7 %;
# volles Gewicht nur bei stetiger Abweichung bringt nichts (-13 %). Gesetzt, nicht gemessen: Fenster 30-75 min, Decke gemessen x 1,1,
# Mindest-Prognose 0,1 kWh, r hoechstens 10 (nur gegen Teilen durch fast 0), volles Vertrauen erst ab 1 kWh (Prognose oder Messung) im
# Fenster -- darunter (Morgen, Daemmerung, 20 min vor Sonnenuntergang; Betreiber 15:00 "nur weil 20 min vor sonnenuntergang es aufklart kommt
# ja auch nicht mehr viel") wirkt die Korrektur nur anteilig; den Sonnenverlauf traegt die Rohprognose (r skaliert sie nur). Widerlegt: Nachmittage, an denen die Plan-PV der naechsten Stunde mit PV_JETZT weiter neben der gemessenen
# liegt als ohne (pv_faktor.jetzt gegen die Messung der Folgestunde).
# Rueckweg: sed -i 's/^PV_JETZT = True/PV_JETZT = False/' ~/verteiler_teile/v141/vt_01_basis.py
PV_JETZT = True
PV_JETZT_DATEI = None   # None = ~/verteiler/pv_jetzt.json zur Laufzeit (HOME); der Selbsttest setzt einen eigenen Pfad
PV_JETZT_FENSTER_MIN = (30.0, 75.0, 45.0)   # Bezugslauf fruehestens, spaetestens, am liebsten so viele Minuten zurueck
PV_JETZT_GEWICHT = (0.5, 0.25)   # laufende Stunde (Mitte bis 30 min voraus), naechste Stunde (bis 90 min); danach 0 -- gemessen, s. o.
PV_JETZT_MAX = 10.0       # nur gegen Teilen durch fast 0; die wirksame Grenze nach oben ist PV_JETZT_DECKE
PV_JETZT_DECKE = 1.1      # nach oben nie ueber gemessene mittlere Leistung des Fensters x 1,1
PV_JETZT_MIN_KWH = 0.1
PV_JETZT_VOLL_KWH = 1.0   # Vertrauen k = max(Prognose, Messung im Fenster) / 1 kWh, hoechstens 1
PV_JETZT_HALTEN_H = 3.0

# PV_LIVE_V1 (09.11.2026, V108, Betreiber 15:48 'aber der plan soll halt flexibler und realistischer werden', 15:51 'robust vernuenftig und
# sinnvoll bauen, nicht wuchern und kein schnellschuss - aber besser darfs und solls natuerlich werden'): dieselbe Stelle wie PV_JETZT,
# die Messung naeher an jetzt. (1) PV jetzt: die PV-Leistung der letzten 6 min (Rolle pv.w), der Wert, den 5 von 6 Minuten erreichen
# (robust_wert wie die Last -- ein kurzer Sonnenblick hebt nichts), geteilt durch die Rohprognose dieser Minuten; die Stunden von heute
# folgen diesem Verhaeltnis mit dem Gewicht k x exp(-Abstand der Stundenmitte / 4 h) (die laufende Stunde voll), nach oben nie ueber die
# gemessene mittlere Leistung + 10 % (Decke wie V107), unter 0,13 kW Prognose (Nacht, Daemmerung) und ohne Messung wie bisher; ~/verteiler/
# pv_jetzt.json wird dann weder gelesen noch geschrieben. (2) PV heute: der Tagesfaktor folgt dem gemessenen Tag zur Haelfte, in beide
# Richtungen (V63 nur nach unten, min(f, r)): f + 0,5 x (r - f), r in 0,3..1,5, hoechstens 1,0; die Rohprognose fuer Ladeziel und Tier 2
# wird wie V63 nur nach unten skaliert. Gemessen (Rueckrechnung 26.10.-09.11., 621 Laeufe an 14 Tagen, je Lauf nur, was er wusste; PV je
# Minute aus Influx, Chronik 09.11. abends): Fehler der Plan-PV naechste 2 h -16 %, naechste 30 min -30 %, Schieflage -14 % -> -2 %, Rest
# des Tages -9 %; je Tag zurueckgehalten -15 %, an 13 von 14 Tagen besser, tau 3..6 h gleich gut (PV_HEUTE allein halb: Fehler gleich,
# Schieflage weg). Gesetzt, nicht gemessen: PV_HEUTE_MAX_R 1,5 und die Grenze 1,0 (der Tag hebt nie ueber die Rohprognose).
# Widerlegt: ein Monat, in dem die Plan-PV der naechsten 2 h mit PV_LIVE weiter neben der Messung liegt als V107 rechnen wuerde.
# Rueckweg: sed -i 's/^PV_LIVE = True/PV_LIVE = False/' ~/verteiler_teile/v141/vt_01_basis.py   (= V107, wirkt mit dem naechsten Lauf)
PV_LIVE = True
PV_LIVE_FENSTER_MIN = 6.0     # die letzten 6 min (wie LIVE_FENSTER_MIN der Last)
PV_LIVE_TAU_MIN = 240.0       # Gewicht je Stunde k x exp(-max(0, Stundenmitte - jetzt) / 4 h) -- gemessen 3..6 h gleich
PV_LIVE_VOLL_KW = 1.33        # Vertrauen k = max(Prognose, Messung) / 1,33 kW, hoechstens 1 (= 1 kWh in 45 min wie V107)
PV_LIVE_MIN_KW = 0.13         # Rohprognose darunter: keine Korrektur (= 0,1 kWh in 45 min wie V107)
PV_LIVE_MAX_ALTER_MIN = 10.0  # meldet pv.w laenger nichts (last_reported), gilt die Messung als eingefroren
PV_HEUTE_ANTEIL = 0.5         # PV heute: der Tagesfaktor folgt dem gemessenen Tag zur Haelfte
PV_HEUTE_MAX_R = 1.5          # gemessen / bisher hoechstens 1,5 (nach unten bleibt PV_HEUTE_MIN_R 0,3)

def lese_pv_live(ha, E, jetzt):
    """PV_LIVE_V1: -> E['pv_live'] = {'status', 'kw' (5 von 6 min), 'mittel_kw', 'min', 'n'}. Wirft nie; ohne Rolle, Messung oder
    Deckung steht der Grund im Status und der Plan rechnet wie bisher."""
    if not PV_LIVE:
        E['pv_live'] = None
        return
    try:
        eid = ent('pv.w')
    except Exception as e:
        E['pv_live'] = {'status': ('AUS: keine PV-Leistung zugeordnet (%s)' % e)[:100]}
        return
    try:
        st = ha.state(eid)
        fak = 1000.0 if str((st.get('attributes') or {}).get('unit_of_measurement')) == 'kW' else 1.0
        zuletzt = st.get('last_reported') or st.get('last_updated')
        if zuletzt and (jetzt - parse_iso(zuletzt)).total_seconds() / 60.0 > PV_LIVE_MAX_ALTER_MIN:
            E['pv_live'] = {'status': 'AUSFALL: %s meldet seit %.0f min nichts' % (eid, (jetzt - parse_iso(zuletzt)).total_seconds() / 60.0)}
            return
        a = jetzt - dt.timedelta(minutes=PV_LIVE_FENSTER_MIN)
        hist = ha.history(eid, a, jetzt)
        m, deck = stufen_mittel(hist, a, jetzt)
        mw = minuten_werte(hist, a, jetzt)
        if m is None or deck < LIVE_DECKUNG or len(mw) < LIVE_ROBUST_MIN_N:
            E['pv_live'] = {'status': ('AUSFALL: %s nur zu %.0f %% gedeckt (%d volle Minuten)' % (eid, deck * 100.0, len(mw))) if mw else 'AUSFALL: %s liefert keinen Wert' % eid}   # GRUND_KLAR_V1
            return
        kw = robust_wert(mw) * fak / 1000.0; mk = m * fak / 1000.0
        if not (-0.05 <= kw <= 100.0 and -0.05 <= mk <= 100.0):
            E['pv_live'] = {'status': 'AUSFALL: %s unplausibel (%.2f kW)' % (eid, mk)}
            return
        E['pv_live'] = {'status': 'OK', 'kw': max(0.0, kw), 'mittel_kw': max(0.0, mk), 'min': PV_LIVE_FENSTER_MIN, 'n': len(mw)}
    except Exception as e:
        E['pv_live'] = {'status': ('AUSFALL: %s' % grund_klar(e))[:120]}

def _pv_live_anwenden(E, jetzt, melde):
    """PV_LIVE_V1 (aus pv_jetzt_anwenden): die Stunden von heute nach der Messung der letzten 6 min. -> r oder None. Wirft nicht (der
    Aufrufer faengt)."""
    pl = E.get('pv_live') or {}
    if pl.get('status') != 'OK':
        melde('OK: keine PV-Messung (%s) -- wie bisher' % str(pl.get('status') or 'nicht gelesen')[:120])
        return None
    roh = E.get('pv_roh_quelle') or E.get('plan_pv_w_roh') or list(E['plan_pv_w'])
    tag = jetzt.astimezone(TZ).date()
    st = {int(z.timestamp()) // 3600: float(w) for z, w in zip(E['plan_zeiten'], roh)}
    a = jetzt - dt.timedelta(minutes=PV_LIVE_FENSTER_MIN); s_ = 0.0; t_ = a; h0 = int(E['plan_zeiten'][0].timestamp()) // 3600
    while t_ < jetzt:   # Rohprognose der Fenster-Minuten; die Stunde vor dem Plan-Anfang (Lauf kurz nach der vollen Stunde) zaehlt wie die erste
        h = int(t_.timestamp()) // 3600
        n_ = min(jetzt, dt.datetime.fromtimestamp((h + 1) * 3600, tz=dt.timezone.utc))
        s_ += st.get(h, st.get(h0, 0.0)) * (n_ - t_).total_seconds()
        t_ = n_
    pr = s_ / max(1.0, (jetzt - a).total_seconds()) / 1000.0
    if pr < PV_LIVE_MIN_KW:
        melde('OK: wenig Sonne erwartet (%.2f kW Prognose) -- wie bisher' % pr)
        return None
    pi = float(pl['kw']); pm = float(pl.get('mittel_kw', pi))
    r = min(PV_JETZT_MAX, pi / pr)
    k = min(1.0, max(pr, pi) / PV_LIVE_VOLL_KW)
    decke_w = pm * 1000.0 * PV_JETZT_DECKE
    n = 0; gedeckelt = 0
    for i, z in enumerate(E['plan_zeiten']):
        if z.astimezone(TZ).date() != tag or not roh[i]:
            continue
        d_ = max(0.0, (z + dt.timedelta(minutes=30) - jetzt).total_seconds() / 60.0)
        w = k * math.exp(-d_ / PV_LIVE_TAU_MIN)
        alt = E['plan_pv_w'][i]
        neu = roh[i] * (w * r + (1.0 - w) * (alt / roh[i]))
        if neu > alt and neu > decke_w:
            neu = max(alt, decke_w); gedeckelt += 1
        E['plan_pv_w'][i] = neu
        n += 1
    melde('OK: jetzt %.1f kW (5 von 6 min) zu %.1f kW Prognose (%.2f%s) -> %d h%s' % (pi, pr, r, '' if k >= 1.0 else ', zu %.0f %%' % (k * 100), n,
          ', %d an der Decke %.1f kW' % (gedeckelt, decke_w / 1000.0) if gedeckelt else ''), r)
    return r

def pv_jetzt_pfad():
    return PV_JETZT_DATEI or os.path.join(HOME, 'verteiler', 'pv_jetzt.json')

def pv_jetzt_laden(pfad=None):
    """PV_JETZT_V1: -> gemerkte Laeufe [{'t', 'ist', 'roh': [[iso Stundenbeginn, W], ...]}] oder []; wirft nie."""
    try:
        z = json.load(open(pfad or pv_jetzt_pfad()))
        if not isinstance(z, list):
            return []
        return [e for e in z if isinstance(e, dict) and 't' in e and 'ist' in e and isinstance(e.get('roh'), list)]
    except Exception:
        return []

def _pv_roh_kwh(roh, a, b):
    """PV_JETZT_V1: Rohprognose in kWh von a bis b (aware) aus Stundenmitteln [[iso Stundenbeginn, W], ...]; None, wenn eine Stunde fehlt."""
    st = {}
    for z, w in roh:
        st[int(parse_iso(z).timestamp()) // 3600] = float(w)
    s = 0.0; t = a.timestamp(); e = b.timestamp()
    while t < e - 1e-6:
        h = int(t // 3600)
        if h not in st:
            return None
        n = min(e, (h + 1) * 3600.0)
        s += st[h] / 1000.0 * (n - t) / 3600.0
        t = n
    return s

def pv_jetzt_anwenden(E, ist, jetzt, verlauf=None):
    """PV_JETZT_V1: ist = Zustand von pv.heute_kwh (Text, Zahl oder die Ausnahme beim Lesen); verlauf = gemerkte Laeufe (None = Datei).
    Setzt E['pv_jetzt_neu'] (der Eintrag dieses Laufs; merken nur ein scharfer Lauf) und, mit Bezugslauf, plan_pv_w der laufenden und der
    naechsten Stunden von heute; im Attribut pv_faktor 'jetzt_status' (immer, Fehlerkanal) und 'jetzt' (r, nur wenn er wirkt).
    Wirft nie. -> r oder None"""
    if not PV_JETZT:
        return None
    def melde(t, r=None):
        if isinstance(E.get('pv_faktor'), dict):
            E['pv_faktor']['jetzt_status'] = t[:90]
            if r is not None:
                E['pv_faktor']['jetzt'] = round(r, 3)
    if E.get('pv_abgeregelt') and E['pv_abgeregelt'][-1] >= jetzt.astimezone(TZ).hour - 1:   # PV_ABGEREGELT_VT_V1: die Leistung von jetzt ist die Grenze, nicht die Sonne
        melde('OK: Wechselrichter regelt ab, die Messung zaehlt nicht')
        return None
    try:
        if PV_LIVE:   # PV_LIVE_V1 (V108): die PV-Leistung der letzten 6 min statt des Zaehlers vor 30-75 min; ohne Bezugsdatei, ohne Zaehler
            return _pv_live_anwenden(E, jetzt, melde)
        if isinstance(ist, Exception):
            raise ValueError('ist: %s' % str(ist)[:40])
        ist_k = float(ist)
        if math.isnan(ist_k) or math.isinf(ist_k) or ist_k < 0.0 or ist_k > pv_tag_max(E):
            raise ValueError('ist %s' % ist)
        roh = E.get('pv_roh_quelle') or E.get('plan_pv_w_roh') or list(E['plan_pv_w'])
        tag = jetzt.astimezone(TZ).date()
        E['pv_jetzt_neu'] = {'t': jetzt.isoformat(timespec='seconds'), 'ist': round(ist_k, 4),
                             'roh': [[z.isoformat(), round(float(w), 1)] for z, w in zip(E['plan_zeiten'], roh) if z.astimezone(TZ).date() == tag][:3]}
        kand = []
        for e in (pv_jetzt_laden() if verlauf is None else verlauf):
            try:
                te = parse_iso(e['t'])
            except Exception:
                continue
            m = (jetzt - te).total_seconds() / 60.0
            if te.date() == tag and PV_JETZT_FENSTER_MIN[0] <= m <= PV_JETZT_FENSTER_MIN[1]:
                kand.append((abs(m - PV_JETZT_FENSTER_MIN[2]), m, te, e))
        if not kand:
            melde('OK: kein Bezugslauf vor 30-75 min -- wie bisher')
            return None
        _d, m, te, e = min(kand, key=lambda x: x[0])
        d_ist = ist_k - float(e['ist'])
        d_roh = _pv_roh_kwh(e['roh'], te, jetzt)
        if d_roh is None:
            melde('OK: Bezugslauf ohne Prognose fuer das Fenster -- wie bisher')
            return None
        if d_ist < 0.0:
            melde('OK: Zaehler rueckwaerts (%.2f kWh) -- wie bisher' % d_ist)
            return None
        if d_roh < PV_JETZT_MIN_KWH:
            melde('OK: wenig Sonne erwartet (%.2f kWh in %.0f min) -- wie bisher' % (d_roh, m))
            return None
        r = min(PV_JETZT_MAX, d_ist / d_roh)
        decke_w = d_ist / (m / 60.0) * 1000.0 * PV_JETZT_DECKE   # gemessene mittlere Leistung des Fensters x 1,1
        k = min(1.0, max(d_roh, d_ist) / PV_JETZT_VOLL_KWH)   # wenig Licht im Fenster: nur anteilig (Morgen, Daemmerung)
        n = 0; gedeckelt = 0
        for i, z in enumerate(E['plan_zeiten']):
            if z.astimezone(TZ).date() != tag or not roh[i]:
                continue
            mitte = (z + dt.timedelta(minutes=30) - jetzt).total_seconds() / 60.0
            w = k * (PV_JETZT_GEWICHT[0] if mitte <= 30.0 else PV_JETZT_GEWICHT[1] if mitte <= 90.0 else 0.0)
            if w <= 0.0:
                continue
            alt = E['plan_pv_w'][i]
            neu = roh[i] * (w * r + (1.0 - w) * (alt / roh[i]))
            if neu > alt and neu > decke_w:
                neu = max(alt, decke_w); gedeckelt += 1
            E['plan_pv_w'][i] = neu
            n += 1
        melde('OK: letzte %.0f min %.2f von %.2f kWh Prognose (%.2f%s) -> %d h%s' % (m, d_ist, d_roh, d_ist / d_roh, '' if k >= 1.0 else ', zu %.0f %%' % (k * 100), n,
              ', %d an der Decke %.1f kW' % (gedeckelt, decke_w / 1000.0) if gedeckelt else ''), r)
        return r
    except Exception as x:
        melde('RUECKFALL wie bisher: %s' % str(x)[:60])
        return None

def pv_jetzt_merken(E, pfad=None):
    """PV_JETZT_V1: den Eintrag dieses Laufs atomar anhaengen (nur heute, die letzten PV_JETZT_HALTEN_H Stunden). Nur ein scharfer Lauf
    ruft das (main, --apply). -> True/False, wirft nie."""
    try:
        neu = (E or {}).get('pv_jetzt_neu')
        if not PV_JETZT or not isinstance(neu, dict):
            return False
        p = pfad or pv_jetzt_pfad()
        t0 = parse_iso(neu['t'])
        z = []
        for e in pv_jetzt_laden(p):
            try:
                te = parse_iso(e['t'])
            except Exception:
                continue
            if te.date() == t0.date() and 0.0 < (t0 - te).total_seconds() <= PV_JETZT_HALTEN_H * 3600.0:
                z.append(e)
        z.append(neu)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = '%s.neu%d' % (p, os.getpid())
        with open(tmp, 'w') as fh:
            json.dump(z, fh)
        os.replace(tmp, p)
        return True
    except Exception:
        return False

# PTH_DECKE_V1 (Review M-06, nur die Decke): P_th = (466 + 45,6 T_isg) x COP ergab 10,1-10,6 kW fuer ISG 30-54 C; das HA-Kennfeld
# (wp_kennfeld.yaml) deckelt bei input_number.wp_pth_max (9,5). Plan und Platz-Bilanz nehmen dieselbe Decke: P_th = min(Modell, Decke),
# P_el bleibt wie modelliert (der wirksame COP sinkt -- die vorsichtige Richtung). Sole 7,5 C und der Lerner bleiben (Oktober-Kalibrierung).
PTH_RUECKFALL_KW = 9.5
PTH_LO_KW, PTH_HI_KW = 5.0, 12.0

def lese_pth_max(ha, E):
    """PTH_DECKE_V1: input_number.wp_pth_max -> E['wp_pth_max_kw'] (geklemmt 5..12), unlesbar -> 9,5, Grund in wp_pth_quelle. Wirft nie."""
    try:
        v = float(ha.state(ent('regler.wp_pth_max'))['state'])
        if math.isnan(v) or math.isinf(v):
            raise ValueError('%s' % v)
        kw = min(PTH_HI_KW, max(PTH_LO_KW, v))
        E['wp_pth_quelle'] = ('Helfer %.1f kW' % v) + ('' if kw == v else ' -> %.1f (Klemme 5..12)' % kw)
    except Exception as e:
        kw = PTH_RUECKFALL_KW; E['wp_pth_quelle'] = ('RUECKFALL %.1f kW: %s' % (kw, e))[:100]
        if E.get('wp_groesse') is not None and 'HTTP 404' in str(e):   # WP_ANGABE_V1 (V156): ohne den Helfer waechst die Decke mit der Angabe aufnahme_kw, ohne die Klemme (sie gilt der Referenz-Pumpe)
            kw = PTH_RUECKFALL_KW * E['wp_groesse']; E['wp_pth_frei'] = True; E['wp_pth_quelle'] = 'Angabe des Standorts: %.1f kW' % kw
    E['wp_pth_max_kw'] = kw
    return kw

def pth_decke_kw(E):
    """PTH_DECKE_V1: die Decke in kW fuer Plan und Platz-Bilanz. Ohne gelesenen Helfer 9,5."""
    try:
        v = float(E.get('wp_pth_max_kw', PTH_RUECKFALL_KW))
        if math.isnan(v):
            raise ValueError
        if E.get('wp_pth_frei'):   # WP_ANGABE_V1
            return v
        return min(PTH_HI_KW, max(PTH_LO_KW, v))
    except (TypeError, ValueError):
        return PTH_RUECKFALL_KW

# EINSPEISE_WERT_V1 (V163, 23.12.2026, BAU_2026-12-70 Abschn. 10): was die Einspeisung je Viertel wert ist. Neue PV-Anlagen duerfen nur einen Teil ihrer Leistung
# einspeisen (Kennwert netz.einspeise_grenze_kw am Hausanschluss; was darueber liegt, regelt der Wechselrichter weg) und bekommen fuer Viertel mit negativem
# Boersenpreis nichts (Kennwert netz.einspeisung_null_negativ = 1, Par. 51 EEG). Dann laedt der Akku zuerst aus dem, was sonst verloren waere, und haelt morgens
# Platz dafuer; Geraete nehmen Sonne, die nichts einbringt, zum Wert 0. Ohne die beiden Angaben ist E['einsp'] None und alles rechnet wie V162.
# Unbekannter Boersenpreis (Dienst weg, uebermorgen) = die normale Verguetung. R['export'] bleibt der ganze Ueberschuss ohne Platz (auch der abgeregelte Teil).
# Der Akku wartet nur, solange das Ladeziel auch dann noch erreicht wird, wenn vom Rest des Tages nur EINSP_VORSICHT der erwarteten Sonne kommt; unter seiner Untergrenze gilt die alte Regel.
# Rueckweg: sed -i 's/^_EINSP_WERT = True/_EINSP_WERT = False/' verteiler_teile/v163/vt_01_basis.py
_EINSP_WERT = True
_EINSP_KEINE_KW = 1000.0   # so speichert die Einrichtung 'Keine Grenze' (loeschen laesst sich ein Kennwert dort nicht)
_EINSP_VORSICHT = 0.3   # gerechnet 23.12.2026 (BAU_2026-12-70 Abschn. 10): bricht die Sonne ab 11 Uhr auf 30 % ein, ist der Akku abends so voll wie ohne die Angabe; bei 15 % fehlen an grossen Anlagen bis zu 9 Prozentpunkte


def lese_einsp_wert(ha, E):
    """EINSPEISE_WERT_V1: -> E['einsp'] = None | {'max_kw': kW oder None, 'null': {Viertelanfang unix}, 'status'}. Wirft nie."""
    E['einsp'] = None
    if not _EINSP_WERT:
        return None
    try:
        g = _VT_ANLAGE.kennwert('netz', 'einspeise_grenze_kw'); n_ = _VT_ANLAGE.kennwert('netz', 'einspeisung_null_negativ')
    except Exception:   # alter Katalog, Attrappe oder kaputter Kennwert (den nennt pruefe()): wie ohne Angabe
        return None
    if g is not None and g >= _EINSP_KEINE_KW: g = None
    if g is None and not n_:
        return None
    null = set(); st = 'OK'
    if n_:
        try:
            sp_ = _vt_ilu.spec_from_file_location('vt_boersenpreis', os.path.join(os.path.dirname(os.path.dirname(_VT_ANLAGE_PY)), 'basis', 'boersenpreis.py'))   # die App holt den Preis, sobald der Standort die Angabe traegt
            bp_ = _vt_ilu.module_from_spec(sp_); sp_.loader.exec_module(bp_)
            null = bp_.negativ(ha.state(bp_.EID))
        except Exception as e_:
            null = set(); st = ('B\u00f6rsenpreis fehlt (%s): Verg\u00fctung wie ohne negative Preise' % grund_klar(e_))[:120]
    E['einsp'] = {'max_kw': g, 'null': null, 'status': st}
    E['einspeisung_quelle'] = ('%s%s%s' % (E.get('einspeisung_quelle') or '', '' if g is None else ' . h\u00f6chstens %g kW ins Netz' % g, '' if not n_ else ' . %s' % ('0 ct bei negativem B\u00f6rsenpreis (%.4g h bekannt)' % (len(null) * DT_H) if st == 'OK' else st)))[:240]
    return E['einsp']


def einsp_plan(E, q):
    """EINSPEISE_WERT_V1: -> None | {'gq': kWh je Viertel, die hoechstens ins Netz duerfen, 'v': [EUR/kWh je Viertel]} fuer die Viertel q"""
    x = E.get('einsp')
    if not x:
        return None
    return {'gq': float('inf') if x['max_kw'] is None else x['max_kw'] * DT_H, 'v': [0.0 if int(t.timestamp()) in x['null'] else P['einspeisung_eur'] for t in q]}


def einsp_eur(ei, i, kwh):
    """was kwh Ueberschuss im Viertel i einbringen (EUR)"""
    if ei is None or i >= len(ei['v']):
        return kwh * P['einspeisung_eur']
    return min(max(0.0, kwh), ei['gq']) * ei['v'][i]


def einsp_entgang(ei, i, ex, x):
    """was x kWh kosten, die ein Geraet im Viertel i aus dem Ueberschuss ex nimmt: die Einspeisung, die dafuer entfaellt (EUR)"""
    return x * P['einspeisung_eur'] if ei is None else einsp_eur(ei, i, ex) - einsp_eur(ei, i, ex - x)


def einsp_summe(ei, ex):
    return sum(ex) * P['einspeisung_eur'] if ei is None else sum(einsp_eur(ei, i, x) for i, x in enumerate(ex))


def einsp_laden(ei, ueb, k, soll, p_max, pv=None):
    """EINSPEISE_WERT_V1: Ladeleistung (kW) des Akkus im Viertel k, wenn bis zur Nacht soll kWh (Wechselstrom) hinein sollen: zuerst, was ueber der Grenze laege, dann die
    Viertel ohne Verguetung, dann der Rest gleichmaessig nach dem Ueberschuss. ueb = Ueberschuss (kW) ab Viertel 0, pv = Sonne (kW; None = ohne Vorsicht).
    Nie langsamer als noetig: reicht wenig Sonne spaeter nicht mehr, laedt er mindestens anteilig wie ohne die Angabe. None = keine Wahl (ueberall derselbe Wert)."""
    F = []; luecke = 0
    for i in range(k, len(ueb)):
        if ueb[i] <= Z4B_UEB_MIN_KW:
            luecke += 1
            if luecke >= Z4B_LUECKE_VIERTEL: break
            continue
        luecke = 0; F.append(i)
    g = ei['gq'] / DT_H
    teile = {}
    for i in F:
        zu = max(0.0, ueb[i] - g)
        if zu > 1e-9: teile.setdefault(-1.0, {})[i] = zu
        if ueb[i] - zu > 1e-9: teile.setdefault(ei['v'][i], {})[i] = ueb[i] - zu
    if len(teile) < 2 or k not in F:
        return None
    spaeter = sum(min(p_max, max(0.0, ueb[i] - (1.0 - _EINSP_VORSICHT) * (pv[i] if pv is not None else 0.0))) for i in F if i > k) * DT_H   # was auch bei wenig Sonne noch hineinpasst
    alle = sum(ueb[i] for i in F) * DT_H
    jetzt_ = min(ueb[k] * min(1.0, soll / alle), p_max, max(0.0, soll - spaeter) / DT_H)   # hoechstens die alte Regel: sonst verloere der sonnige Tag, was der truebe gewinnt
    nimm = {}; rest = soll
    for w in sorted(teile):
        T = {i: min(x, max(0.0, p_max - nimm.get(i, 0.0))) for i, x in teile[w].items()}
        s = sum(T.values()) * DT_H
        a = 1.0 if s <= rest else rest / s
        for i, x in T.items(): nimm[i] = nimm.get(i, 0.0) + x * a
        rest -= s * a
        if rest <= 1e-9: break
    return max(nimm.get(k, 0.0), jetzt_)


def einsp_drossel(ei, ueb, k, soll, pv=None):
    """-> (gilt, watt|None): die Lade-Grenze im Viertel k in Watt; None = frei. gilt False: die Regel ohne EINSPEISE_WERT_V1. Morgens warten kann nur ein Akku, dessen
    Steller die Ladeleistung begrenzen kann."""
    if ei is None:
        return False, None
    kann = _ab_akku_kann()
    if kann is not None and 'laden_grenze' not in kann:   # nur sperren hiesse alle Viertel an und aus (gerechnet: bis zu zehnmal am Tag) -- dann die alte Regel
        return False, None
    x = einsp_laden(ei, ueb, k, soll, P['akku_p_max_kw'], pv)
    if x is None:
        return False, None
    if x >= min(ueb[k], P['akku_p_max_kw']) * 0.98:
        return True, None
    w = round(x * 10.0) * 100.0
    return True, (max(Z4B_DROSSEL_MIN_W, w) if w > 0 or kann is None or 'nicht_laden' not in kann else 0.0)   # 0 W nur, wo der Akku das Laden sperren kann (byd_manager liest 0 als 'keine Drossel')


# DROSSEL_IM_PLAN_V1 (Review Punkt 7 / E-07): Schritt 4 lud bis zum Ladeziel mit voller Leistung (8 kW); real laedt der Akku mit der
# Proportional-Drossel (z4b_drossel -> z4b_viertel -> byd_manager v1.8 hinter VERTEILER_OK, CHARGE_MAX). byd_manager nimmt JEDES Viertel den
# Wunsch fuer sein Viertel, der Verteiler rechnet ihn jedes Viertel neu aus dem SoC von dann: die Regel wirkt in jedem Ladeviertel des
# Horizonts (heute und morgen). Der Plan rechnet zwei Durchgaenge, keine Rekursion: Durchgang 1 wie bisher; Durchgang 2 wiederholt den
# Wasserfall und begrenzt das Laden je Viertel auf die Drossel, die z4b_drossel aus dem SoC DIESES Durchgangs am Viertelanfang und der
# Ueberschuss-Reihe des Vorlaufs (Akku-Laden + Heizstab + Export) liefert. Was die Drossel nicht in den Akku laesst, geht den Wasserfall
# weiter hinunter (Heizstab, Export). Laedt das Auto im Viertel, gilt keine Drossel (byd_manager: Auto-Deckel und Drossel nie zusammen).
# Schritt 2 (Akku bis zur WP-Untergrenze + Reserve) wird nicht gekuerzt -- das gaebe der WP morgens den Ueberschuss (Betriebsentscheidung);
# er zaehlt aber in die Drossel: Schritt 4 laedt nur, was bis zur Drossel des Viertels fehlt.
LADEN_FREI = True          # LADEN_FREI_V1 (V164). Rueckweg: False (gestreckt laden wie am Referenzstandort)


def laden_frei(E):
    """LADEN_FREI_V1 (V164): an einem fremden Haus laedt der Hausakku, sobald die Sonne reicht. Gestreckt bis zum Abend (Referenzstandort, byd_manager) verlor er bei jeder Wolke, was der Vormittag
    haette bringen koennen (64 Zufallshaeuser, zwei Tage mit Wolken: 227 statt 245 EUR, Boiler 198 statt 208 h unter 40 C, 23 Haeuser besser, 2 schlechter). Dafuer steht er laenger voll. Eine Einspeisegrenze oder negative Preise gehen vor (einsp_drossel), dort wartet er fuer die Mittagsspitze. Rein."""
    return wp_startet_selbst(E) or bool(LADEN_FREI and ('eigen' in (E.get('z4b_in') or {}) or LADEN_SPAET and akku_ziel('akku_laden', AKKU_LADEN) == 'frueh_voll'))   # LADEN_SPAET_V1: die Wahl gilt an jedem Haus


# LADEN_SPAET_V1 (Paket 53, Betreiber 24.12.: "so spaet wie moeglich so voll wie noetig ... mit schonendstem Strom", fuer alle Haeuser): Der Akku laedt aus der Sonne erst, wenn sie danach nicht mehr
# sicher reicht. Gefuellt wird von hinten: spaeter zaehlt nur, was bei SPAET_SONNE der vorhergesagten Sonne noch uebrig bliebe, ohne die letzte Stunde; ueber SPAET_OBEN_AB hoechstens SPAET_OBEN_C
# der Akkugroesse je Stunde, darunter SPAET_UNTEN_C. Was dort nicht hineinpasst, laedt jetzt. Bei truebem Wetter laedt er damit von selbst frueh und ungebremst. Gerechnet an sechs Haeusern und zwei
# Wetterjahren (bau/paket53/entwurf_akku_mitte.md Abschn. 14): weniger Stunden ueber 90 % als mit der gestreckten Ladung, bei gleichen oder kleineren Kosten. Eine Einspeisegrenze und
# Zeiten ohne Verguetung gehen vor (einsp_drossel); unter der Untergrenze wartet er nicht. Rueckweg: LADEN_SPAET = False (gestreckt am Referenzstandort, LADEN_FREI_V1 an fremden Haeusern).
LADEN_SPAET = True
SPAET_SONNE = 0.5
SPAET_ENDE_VIERTEL = 4
SPAET_OBEN_AB, SPAET_OBEN_C, SPAET_UNTEN_C = 0.8, 0.1, 0.25
SPAET_REST_KWH = 0.1   # darunter ist er voll
# Die Reserve (Gegenleser 24.12.): gewartet wird nur bei reichlich Sonne. Heute laedt er jetzt soviel, dass bei SPAET_SONNE immer noch das SPAET_RESERVE-Fache von dem uebrig bleibt, was fehlt (glatt, nicht
# in Stoessen); fuellt die Sonne bei SPAET_MORGEN (25 % der Tage liegen darunter) den Akku morgen nicht aus leer, laedt er sofort. Wechselnde Wolken und ein Auto, das unangesagt kommt, kosteten ohne sie
# bis zu 6,64 EUR im Jahr, mit ihr rund 1 (drei Haeuser, zwei Wetterjahre: bau/paket53/akku_mitte/tor/). 1,5 statt 3 (25.12.): Kosten plus Alterung an acht Haeusern und Wetterjahren 0,60 bis 2,80 EUR
# im Jahr besser als ohne die Regel, mit 3 fuellte sie am Referenzstandort morgens zu frueh (+0,13 bis -1,61). Rueckweg: SPAET_RESERVE = 0.0 (ohne beides).
SPAET_RESERVE, SPAET_MORGEN = 1.5, 0.83


def akku_ziel(name, umgesetzt):
    """AKKU_ZIEL_V1 (Paket 53): ein Ziel, das nur den Hausakku schont (akku_laden, akku_zellart) -> sein Wert; Katalog ohne das Ziel, unlesbarer Standort oder ein unbekannter Wert: die Vorgabe
    (der erste Wert) -- daran haengt keine Sicherheit, ein Plan darf deshalb nicht ausfallen."""
    try:
        w = _VT_ANLAGE.ziel(name)
    except Exception:
        return umgesetzt[0]
    return w if w in umgesetzt else umgesetzt[0]


AKKU_LADEN = ('schonend', 'frueh_voll', 'stark_schonend')   # Ziel akku_laden: frueh_voll = aus der Sonne ungebremst, sobald sie reicht; stark_schonend: AKKU_STARK_V1
# AKKU_STARK_V1 (Paket 61, Betreiber 26.12.: "vielleicht noch iwie nen regler viel reserve bis hoechst aggressiv akku schonen"): die dritte Stufe derselben Wahl. Gegen schonend: gewartet wird, bis die
# Sonne den Rest gerade noch einmal deckt (STARK_RESERVE statt SPAET_RESERVE), das Ladeziel geht bis 40 % (STARK_STUFEN), schon wenn die Sonne ihn morgen allein wieder fuellt, und nach dem Laden bleiben
# STARK_RESERVE_PCT statt MITTE_RESERVE_PCT. Uebers Jahr gerechnet (bau/paket61/akku_regler, 13 Faelle aus fuenf Haeusern und vier Wetterjahren): Kosten plus Alterung 0,40 bis 10,49 EUR besser als schonend, je nach Haus und Zellmodell, ein Fall dazwischen (+0,23 / -1,35). Rueckweg: AKKU_STARK = False (die Wahl gilt wie schonend).
AKKU_STARK = True
STARK_RESERVE = 1.0
AKKU_ZELLART = ('unbekannt', 'lfp', 'nmc')
AKKU_ZYKLUS_NMC = 5.0 / 3.0   # ZELLART_V1: Abnutzung je kWh gegen den Code-Wert (3 ct, Eisenphosphat). Aus oeffentlichen Zellmodellen: NMC und NCA 2,5 bis 6,8 ct, LFP 0,7 bis 3,0 ct (Entwurf Akku schonen, Abschn. 12)


def akku_zellart_setzen():
    """ZELLART_V1: die Abnutzung je kWh nach der Zellart; ohne Angabe und bei Eisenphosphat der Code-Wert (P wird dann nicht angefasst)."""
    if akku_ziel('akku_zellart', AKKU_ZELLART) == 'nmc':
        P['opt_zyklus_eur_kwh'] = _P_CODE['opt_zyklus_eur_kwh'] * AKKU_ZYKLUS_NMC


def akku_stark():
    """AKKU_STARK_V1: ist die Stufe "stark schonen" gewaehlt?"""
    return bool(AKKU_STARK and akku_ziel('akku_laden', AKKU_LADEN) == 'stark_schonend')


def laden_spaet_an(E):
    """LADEN_SPAET_V1: gilt die Regel hier? Nur, wo jemand die Ladeleistung wirklich begrenzt (eigener Steller oder Griff laden_grenze); sonst plante sie eine Bremse, die keiner stellt."""
    if not LADEN_SPAET or wp_startet_selbst(E) or akku_ziel('akku_laden', AKKU_LADEN) == 'frueh_voll':
        return False
    kann = _ab_akku_kann()
    return 'laden_grenze' in kann if kann is not None else 'eigen' not in (E.get('z4b_in') or {})


def spaet_auto_kwh(E):
    """LADEN_SPAET_V1: so viel Sonne koennten die Autos heute noch nehmen (kWh). evcc gibt ihnen den Ueberschuss vor dem Hausakku, und wann eines heimkommt, weiss der Plan nicht: zwei Autos und
    ein kleines Dach kosteten sonst 0,62 EUR in einer Woche. Angesteckt: was bis zum Ladelimit fehlt; fort: eine uebliche Fahrt (gelernt). Ohne Ladestand und ohne gelernte Fahrten 0. Wirft nie."""
    if E.get('_spaet_auto') is None:
        x = fest = 0.0
        try:
            D = E.get('_ga_fahrten') or ({} if lern_aus('alles') else ga_fahrten()) if E.get('spaet_autos', E.get('evcc_autos')) else {}
            for l in E.get('spaet_autos', E.get('evcc_autos')) or ():
                A = l['ladung']
                if A.get('modus') not in AUTO_MODI_PV:   # SPAET_SMART_V1: auch 'smart', so heisst 'pv' seit evcc 0.316
                    fest += float(A.get('rest_kwh') or 0.0) if A.get('angesteckt') and A.get('modus') == 'now' else 0.0
                    continue
                if A.get('angesteckt'):
                    x += max(0.0, (A['ziel'] - A['soc']) / 100.0 * A['kap_kwh']) / GA_ETA if A.get('soc') and A.get('ziel') and A.get('kap_kwh') else float(A.get('rest_kwh') or 0.0)
                else:
                    F = [f['kwh'] for v in D.values() if v.get('lp') == l['nr'] and not v.get('steckt') for f in (v.get('fahrten') or [])[-10:]]
                    x += sum(F) / len(F) / GA_ETA if F else 0.0
        except Exception:
            x = fest = 0.0
        E['_spaet_auto'] = x; E['_spaet_fest'] = fest   # fest: was ein Auto auf "Schnell" laedt, steht im Plan, gehoert aber nicht zu dieser Menge
    return E['_spaet_auto']


def laden_spaet(ueb, pv, soc, ziel, kap, eta, auto=0.0, stark=False):
    """LADEN_SPAET_V1: -> kW, die jetzt (Viertel 0) in den Akku muessen; 0.0 = warten, inf = sofort laden, was geht. ueb, pv: kW je Viertel ab jetzt (Ueberschuss im Plan, Sonne im Plan); soc, ziel,
    kap in kWh; auto: kWh, die sich Autos vom Ueberschuss noch nehmen koennten (spaet_auto_kwh, ohne das schon Geplante); stark: AKKU_STARK_V1. Rein."""
    def fenster(ab):   # bis zur Luecke (Nacht)
        luecke = 0; e_ = ab
        for i in range(ab, len(ueb)):
            if ueb[i] > Z4B_UEB_MIN_KW:
                e_ = i + 1
            if max(ueb[i], pv[i]) > Z4B_UEB_MIN_KW:   # scheint die Sonne, ist es nicht Nacht, auch wenn gerade nichts uebrig bleibt
                luecke = 0
            else:
                luecke += 1
                if luecke >= Z4B_LUECKE_VIERTEL:
                    break
        return e_
    rest = max(0.0, ziel - soc) / eta; aus = fenster(0); ende = aus - SPAET_ENDE_VIERTEL
    pm = P['akku_p_max_kw'] * DT_H; V = [0.0]
    for i in range(1, ende):
        v = max(0.0, ueb[i] - (1.0 - SPAET_SONNE) * pv[i]) * DT_H   # die Last bleibt, nur die Sonne kommt schwaecher
        V.append(v)
    auto = max(0.0, auto - (sum(ueb[1:ende]) * DT_H - sum(V)))   # das Auto nimmt zuerst von der Sonne, die ueber der halben liegt: trueb UND ein leeres Auto zugleich ist zu viel Vorsicht (gemessen: gleiche Kosten, weniger Stunden voll)
    for i in range(ende - 1, 0, -1):   # erst das Auto, dann der Akku
        a = min(V[i], auto); auto -= a; V[i] = min(pm, V[i] - a)
    jetzt = 0.0
    if SPAET_RESERVE:
        jetzt = max(0.0, rest - sum(V) / (min(SPAET_RESERVE, STARK_RESERVE) if stark else SPAET_RESERVE))
        m = next((i for i in range(aus, len(ueb)) if ueb[i] > Z4B_UEB_MIN_KW), None)
        if m is not None and (me := fenster(m)) + Z4B_LUECKE_VIERTEL <= len(ueb):   # ein ganzer Tag im Plan; reicht der Plan nicht so weit, zaehlt nur heute
            if sum(min(P['akku_p_max_kw'], max(0.0, ueb[i] - (1.0 - SPAET_MORGEN) * pv[i])) for i in range(m, me)) * DT_H * eta < ziel:
                return float('inf')
    oben = min(rest, max(0.0, ziel - max(soc, SPAET_OBEN_AB * kap)) / eta); unten = rest - oben
    for i in range(ende - 1, 0, -1):
        if oben > 1e-9:
            oben -= min(V[i], SPAET_OBEN_C * kap * DT_H, oben); continue
        unten -= min(V[i], SPAET_UNTEN_C * kap * DT_H, unten)
        if unten <= 1e-9:
            return jetzt / DT_H
    return max(jetzt, oben + unten) / DT_H


# KERN_SCHNELL_V1 (28.12.2026, Betreiber: "hochoptimierter Algorithmus", bei genau gleichem Ergebnis): der Rechenkern der Plansuche ohne doppelte Arbeit. Hier: das spaete Laden (LadenSpaet);
# in vt_02 beginnt _plane_kern dort, wo sich ein Plan vom vorigen unterscheidet. Rueckweg: KERN_SCHNELL = False (alles wie vorher gerechnet, Zahl fuer Zahl derselbe Plan).
KERN_SCHNELL = True


class LadenSpaet:
    """KERN_SCHNELL_V1: laden_spaet(ueb[k:], pv[k:], ...) fuer jedes Viertel k derselben Reihen, Zahl fuer Zahl gleich. Der Plan fragt je Durchgang bis zu 100-mal; was fuer alle k gilt, steht hier einmal:
    die Fenster bis zur Nacht (von hinten in einem Zug), was bei schwacher Sonne je Viertel bleibt, die Sonne von morgen. Aendert sich die Regel oben, muss sie sich hier mitaendern (Selbsttest
    'KERN_SCHNELL_V1 LadenSpaet' vergleicht beide an Zufallsreihen)."""
    def __init__(self, ueb, pv, ziel, kap, eta, stark=False):
        n = len(ueb); self.n = n; self.ueb = ueb; self.pv = pv; self.ziel = ziel; self.kap = kap; self.eta = eta; self.pm = P['akku_p_max_kw'] * DT_H; self.m = {}
        self.res = (min(SPAET_RESERVE, STARK_RESERVE) if stark else SPAET_RESERVE) if SPAET_RESERVE else None
        g = 1.0 - SPAET_SONNE; self.v = [max(0.0, u - g * p) * DT_H for u, p in zip(ueb, pv)]; pm = self.pm; self.vp = [x if x < pm else pm for x in self.v]
        th = Z4B_UEB_MIN_KW; self.f = f = [None] * (n + 1); self.a = a = [None] * (n + 1); hell = n + Z4B_LUECKE_VIERTEL + 1   # f[k] = Ende des Fensters ab k (None: keins), a[k] = naechstes Viertel mit Ueberschuss
        for k in range(n - 1, -1, -1):
            uk = ueb[k] > th; a[k] = k if uk else a[k + 1]
            if uk or pv[k] > th:
                hell = k; x = f[k + 1]; f[k] = x if x is not None else k + 1 if uk else None
            elif hell - k < Z4B_LUECKE_VIERTEL: f[k] = f[hell]

    def kw(self, k, soc, auto):
        """= laden_spaet(ueb[k:], pv[k:], soc, ziel, kap, eta, auto, stark)"""
        ziel = self.ziel; eta = self.eta; rest = max(0.0, ziel - soc) / eta; aus = self.f[k]
        if aus is None: aus = k
        ende = max(aus - SPAET_ENDE_VIERTEL, k + 1); V = self.vp
        if auto > 0.0 and ende > k + 1:
            auto = max(0.0, auto - (sum(self.ueb[k + 1:ende]) * DT_H - sum(self.v[k + 1:ende])))
            if auto > 0.0:
                V = list(V); v = self.v; pm = self.pm
                for i in range(ende - 1, k, -1):
                    a = min(v[i], auto); auto -= a; V[i] = min(pm, v[i] - a)
                    if auto <= 0.0: break
        jetzt = 0.0
        if self.res is not None:
            jetzt = max(0.0, rest - sum(V[k + 1:ende]) / self.res); m = self.a[aus]
            if m is not None:
                x = self.m.get(m)
                if x is None:
                    me = self.f[m]; g = 1.0 - SPAET_MORGEN; pk = P['akku_p_max_kw']
                    x = self.m[m] = (me + Z4B_LUECKE_VIERTEL <= self.n, me + Z4B_LUECKE_VIERTEL <= self.n and sum([min(pk, max(0.0, self.ueb[i] - g * self.pv[i])) for i in range(m, me)]) * DT_H * eta < ziel)
                if x[1]: return float('inf')
        oben = min(rest, max(0.0, ziel - max(soc, SPAET_OBEN_AB * self.kap)) / eta); unten = rest - oben; co = SPAET_OBEN_C * self.kap * DT_H; cu = SPAET_UNTEN_C * self.kap * DT_H
        for i in range(ende - 1, k, -1):
            x = V[i]
            if oben > 1e-9:
                if co < x: x = co
                oben -= x if x < oben else oben; continue
            if cu < x: x = cu
            unten -= x if x < unten else unten
            if unten <= 1e-9: return jetzt / DT_H
        return max(jetzt, oben + unten) / DT_H


def laden_spaet_w(E, ueb, pv, soc, ziel, kap, auto, stark=False):
    """LADEN_SPAET_V1: -> Watt oder None (frei laden). auto: kWh je Viertel ab jetzt (nicht ab dem Viertel, um das es geht), die der Plan schon in Autos laedt."""
    return spaet_watt(laden_spaet(ueb, pv, soc, ziel, kap, E['eta'], spaet_auto_rest(E, auto), stark), ueb[0], _ab_akku_kann())


def spaet_auto_rest(E, auto):
    return max(0.0, spaet_auto_kwh(E) - max(0.0, sum(auto[:96]) - E.get('_spaet_fest', 0.0)))


def spaet_watt(x, ueb0, kann):
    """LADEN_SPAET_V1: kW aus laden_spaet -> Watt oder None (frei laden); kann = _ab_akku_kann()"""
    if x >= min(ueb0, P['akku_p_max_kw']) * 0.98:
        return None
    w = round(x * 10.0) * 100.0
    return max(Z4B_DROSSEL_MIN_W, w) if w > 0 or kann is None or 'nicht_laden' not in kann else 0.0   # wie einsp_drossel


class DrosselPlan:
    def __init__(self, E, R1, kap, ei=None):
        self.spaet = laden_spaet_an(E); self.stark = akku_stark(); self.pv1 = [x / DT_H for x in R1['pv']]; self.unter1 = R1.get('floor_eff') or [0.0] * N; self.auto1 = R1.get('auto') or [0.0] * N   # LADEN_SPAET_V1
        self.ei = ei   # EINSPEISE_WERT_V1
        z = E.get('z4b_in') or {}
        self.f_ = z4b_marge(z.get('band'), E['eta'], z.get('ladefaktor'))[0]   # dieselbe Marge wie z4b_felder
        self.E = E; self.kap = kap; self.s = {}; self.w = [None] * N
        self.ls = None; self.m = {}   # KERN_SCHNELL_V1: ls erst, wenn der Plan danach fragt; m = schon beantwortete Fragen
        self.ueb = [(R1['akku_ein'][i] + R1['ohm'][i] + R1['export'][i]) / DT_H for i in range(N)]
        self.pv = None if ei is None else [x / DT_H for x in R1['pv']]; self.unter = None if ei is None else R1['floor_eff']   # EINSPEISE_WERT_V1

    def fenster(self, k):
        """= z4b_drossel: Ueberschuss ab Viertel k bis zur Luecke von 3 h, in derselben Summenfolge."""
        if k not in self.s:
            s = 0.0; luecke = 0
            for u in self.ueb[k:]:
                if u <= Z4B_UEB_MIN_KW:
                    luecke += 1
                    if luecke >= Z4B_LUECKE_VIERTEL:
                        break
                    continue
                luecke = 0; s += u * DT_H
            self.s[k] = s
        return self.s[k]

    def kappe(self, k, soc):
        """-> kWh je Viertel oder None (keine Drossel): dieselbe Rechnung wie z4b_drossel(E, out, f_, k), SoC soc am Viertelanfang."""
        if not KERN_SCHNELL: return self._kappe(k, soc)
        x = self.m.get((k, soc))   # KERN_SCHNELL_V1: dieselbe Frage kommt beim Vergleich mit den gemerkten Laeufen mehrmals
        if x is None: self.w[k] = None; x = self._kappe(k, soc); self.m[(k, soc)] = x, self.w[k]; return x
        self.w[k] = x[1]; return x[0]

    def _kappe(self, k, soc):
        E = self.E
        soc_pct = E['soc_pct'] if k == 0 else soc / self.kap * 100.0
        rest_dc = max(0.0, E['deckel_pct'] - soc_pct) / 100.0 * E['kap_kwh']
        if rest_dc < (SPAET_REST_KWH if self.spaet else 0.4):
            return None
        s = self.fenster(k); u0 = self.ueb[k]
        if s <= 0.05 or u0 <= Z4B_UEB_MIN_KW:
            return None
        _g, _w = einsp_drossel(self.ei if self.ei is None or soc >= self.unter[k] - 1e-6 else None,   # unter der Untergrenze wartet er nicht: die alte Regel
                               self.ueb, k, rest_dc * self.f_, self.pv)   # EINSPEISE_WERT_V1
        if _g:
            self.w[k] = _w
            return None if _w is None else _w / 1000.0 * DT_H
        if self.spaet:   # LADEN_SPAET_V1
            x = soc_pct / 100.0 * self.kap
            if x < self.unter1[k] - 1e-6: _w = None
            elif not KERN_SCHNELL: _w = laden_spaet_w(E, self.ueb[k:], self.pv1[k:], x, E['deckel_pct'] / 100.0 * self.kap, self.kap, self.auto1, self.stark)
            else:   # KERN_SCHNELL_V1: dieselbe Zahl; die Griffe des Akkus liest der Plan einmal je Durchgang, nicht in jedem Viertel
                if self.ls is None:
                    self.ls = LadenSpaet(self.ueb, self.pv1, E['deckel_pct'] / 100.0 * self.kap, self.kap, E['eta'], self.stark); self.ls_auto = spaet_auto_rest(E, self.auto1); self.kann = _vb_hol(('akku_kann',), _ab_akku_kann)
                _w = spaet_watt(self.ls.kw(k, x, self.ls_auto), self.ueb[k], self.kann)
            self.w[k] = _w
            return None if _w is None else _w / 1000.0 * DT_H
        if laden_frei(E):   # LADEN_FREI_V1
            return None
        anteil = min(1.0, rest_dc * self.f_ / s)
        if anteil >= 0.999:
            return None
        w = max(Z4B_DROSSEL_MIN_W, round(anteil * u0 * 1000.0 / 100.0) * 100.0)
        self.w[k] = w
        return w / 1000.0 * DT_H

def voll_um(R, q, deckel_kwh):
    """DROSSEL_IM_PLAN_V1: Ende des ersten Viertels, in dem der Plan-SoC das Ladeziel erreicht (0,01 kWh Toleranz), sonst None."""
    i = next((k for k in range(len(R['soc'])) if R['soc'][k] >= deckel_kwh - 0.01), None)
    return iso(echt_plus(q[i], 15)) if i is not None else None

# HOLZ_D_V1 (Review Punkt 10, Betreiber 05.10.: Variante D mit Schichtung): Untergrenze = Inhalt, bei dem 'oben' gerade den Vorlauf der
# Haus-Kurve + 2 K traegt. VL = min(40, 30,5 - 0,45 T); oben = Mittel + Schichtung; Inhalt = 4,641 kWh/K x (Mittel - 23 C).
# Schichtung = unteres Zehntel von oben minus Mittel je Inhaltsband, Winter 25/26 (sonde_holz.py 05.10., 2.736 Stunden; Median 1,3 /
# 8,6 / 18,4 / 26,6 K). Ergebnis +10 C 16,5 . +5 C 22,5 . 0 C 28,5 . -5 C 36,0 . -10 C 44,0 kWh; des Betreibers Nachlegen 25/26: Median
# 25,2 kWh (104 Abbraende), bei -5..0 C war oben dabei schon unter dem Soll. Aussentemperatur je Stunde aus dem Waermeplan
# (t_aussen, Open-Meteo); fehlt sie -> fest kreis_min_kwh, sichtbar in holz_grenze.quelle. Widerlegt, wenn der Fussboden kuehl wird,
# bevor der Plan Holz meldet (Reserve hoeher), oder das Haus bei Holz-Signal noch lange warm bleibt (tiefer).
HOLZ_SCHICHT_P10 = ((10.0, 0.4), (30.0, 3.6), (50.0, 4.9), (70.0, 7.6), (90.0, 4.6), (110.0, 0.7))   # (Bandmitte kWh, K)

def _puffer_f():
    """PUFFER_LITER_V1 (V156): -> Groesse des Puffers gegen den des Referenzstandorts (P gegen den Code-Wert); ohne Angabe genau 1.0."""
    return P['holz_kwh_je_k'] / _P_CODE['holz_kwh_je_k']

def holz_schicht_k(c, tab=None):
    pts = tab or HOLZ_SCHICHT_P10
    c = c / _puffer_f()   # PUFFER_LITER_V1: die Baender sind kWh am Referenz-Puffer; dieselbe Schichtung bei gleicher Temperatur
    if c <= pts[0][0]: return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if c <= x1: return y0 + (y1 - y0) * (c - x0) / (x1 - x0)
    return pts[-1][1]

_HOLZ_G = {}

def holz_grenze_kwh(t_aussen, tab=None):
    """MERKEN_V1: je (t_aussen, tab, die acht P-Werte) einmal gerechnet."""
    try:
        schl = (t_aussen, tab) + tuple(P[k] for k in ('holz_vl_max_c', 'holz_vl_a_c', 'holz_vl_b_k', 'holz_kwh_je_k', 'holz_reserve_k',
                                                       'holz_t_bezug_c', 'holz_max_kwh', 'holz_min_kwh'))
        hash(schl)
    except Exception:
        return _holz_grenze_kwh(t_aussen, tab)
    r = _HOLZ_G.get(schl)
    if r is None:
        if len(_HOLZ_G) > 5000:
            _HOLZ_G.clear()
        r = _HOLZ_G[schl] = _holz_grenze_kwh(t_aussen, tab)
    return r

def _holz_grenze_kwh(t_aussen, tab=None):
    """HOLZ_D_V1: Untergrenze (Dreiklang-Skala) bei t_aussen. Eindeutig: die Schichtung steigt je kWh um hoechstens 0,135 K
    (x 4,641 < 1). Begrenzt auf holz_min_kwh..holz_max_kwh."""
    vl = min(P['holz_vl_max_c'], P['holz_vl_a_c'] - P['holz_vl_b_k'] * t_aussen)
    lo, hi = 0.0, 200.0 * max(1.0, _puffer_f())   # PUFFER_LITER_V1
    for _ in range(60):
        m = (lo + hi) / 2.0
        if m - P['holz_kwh_je_k'] * (vl + P['holz_reserve_k'] - holz_schicht_k(m, tab) - P['holz_t_bezug_c']) > 0: hi = m
        else: lo = m
    return min(P['holz_max_kwh'], max(P['holz_min_kwh'], (lo + hi) / 2.0))

def holz_t_aussen(E):
    """Aussentemperatur je Stunde aus dem Waermeplan -> (Liste, '') oder (None, Grund). Wirft nie."""
    t = E.get('wf_t_aussen')
    if not isinstance(t, list) or len(t) != 48: return None, 't_aussen fehlt im Waermeplan'
    try:
        t = [float(x) for x in t]
    except Exception:
        return None, 't_aussen nicht lesbar'
    if not all(-40.0 <= x <= 45.0 for x in t): return None, 't_aussen ausserhalb -40..45'
    return t, ''

# HOLZ_D_V2 (01.11.2026, V88, Betreiber 01.11. 10:37 "wir checken gar nicht ob der heizkreis ausm puffer ueberhaupt das bekommt was er
#   anfordert als soll vorlauf ... das sollte doch auch zueinander passen", 11:30/11:35: die Reserve als Regler, Start 4 K): die Grenze folgt
#   dem Vorlauf-Soll, das die ETA wirklich verlangt -- Kurve aus den Punkten +10/-10 C und dem Deckel (live aus HA, sonst 26/35/40), dazu
#   der Schieber x 0,0725 K/% (der Haus-Wunsch ohne Anhebung; abgesenkt der Urlaub-Schieber), plus die Reserve (Stellschraube
#   input_number.holz_reserve_k, Code 4 K). Gemessen Oktober (M0111A, Pumpe Ein, Soll ruhig, 776 Viertel): Puffer oben unter Soll + 2 K ->
#   Vorlauf im Median 1,5 bis 3,8 K unter Soll; ab Soll + 4 K Median -0,1 K. Die Schichtung (oben - Mittel) bleibt HOLZ_SCHICHT_P10.
#   Ohne E['kurve'] (lese_kurve nicht gelaufen) rechnet die Grenze wie V87. Die Live-Werte (Puffer oben, Mischer-Soll, ETA-Schieber, je
#   mit Alter) braucht AUFHEIZ_V2. Gemessen M0111B (01.11., 3.173 Proben Oktober, Pumpe Ein): Soll = Kurve(Aussen gedaempft, tau 6 h)
#   + 0,0725 x Schieber, Rest p50 0,04 / p90 0,09 K (ungedaempft p90 1,1 K); der Sensor ..._haus_heizkreis_heizkurve ist dasselbe Soll.
#   Darum je Viertel die gedaempfte Aussentemperatur: Start aus dem Live-Soll zurueckgerechnet (nur im Heizbetrieb), dann tau 6 h zur
#   Prognose des Waermeplans. Rueckweg: sed -i 's/^HOLZ_D_V2 = True/HOLZ_D_V2 = False/' ~/verteiler_teile/v141/vt_01_basis.py
HOLZ_D_V2 = True
KURVE_TAU_H = 6.0   # M0111B: tau 360 min passt (Rest p90 0,09 K), 180 min p90 0,61, 720 min p90 0,46
KURVE_P_EID = (ent_o('hk.kurve_a'),     # die zwei Punkte; welcher +10 und welcher -10 ist,
               ent_o('hk.kurve_b'))   # sagt der Wert (die Kurve faellt mit der Aussentemperatur)
KURVE_VMAX_EID = ent_o('hk.vorlauf_max_c')   # DINGE_NULL_V1 (V110): ent_o an allen Kurven- und Puffer-Konstanten -- ohne das Ding None, lese_kurve nimmt dann die Code-Werte bzw. 'unlesbar'
KURVE_LIVE_EID = (('oben_c', ent_o('puffer.oben_c'), 5.0, 95.0),
                  ('soll_c', ent_o('hk.mischer_soll_c'), 0.0, 80.0),
                  ('s_eta', ent_o('hk.schieber'), -100.0, 100.0))
# Die ETA meldet nur Aenderungen (M0111B: oben 13 min, Soll 43, Schieber 473, Kurvenpunkte 5883 min alt; mitte/unten 1 min) -- Puffer oben
# gilt, solange einer der drei Puffer-Fuehler in KURVE_LIVE_MAX_MIN etwas gemeldet hat (die Integration lebt); sonst unlesbar.
KURVE_PUFFER_EID = (ent_o('puffer.oben_c'), ent_o('puffer.mitte_c'),
                    ent_o('puffer.unten_c'))
KURVE_LIVE_MAX_MIN = 90.0

def _kurve_zahl(st, lo, hi, jetzt=None, max_min=None):
    """HOLZ_D_V2: Zahl aus einem HA-Zustand im Bereich lo..hi, optional nicht aelter als max_min (last_reported) -> Wert, sonst ValueError."""
    v = float(st['state'])
    if not (lo <= v <= hi):
        raise ValueError('%g ausserhalb %g..%g' % (v, lo, hi))
    if max_min is not None:
        z = st.get('last_reported') or st.get('last_updated')
        if not z:
            raise ValueError('ohne Zeitstempel')
        alt = ((jetzt or now_tz()) - parse_iso(z)).total_seconds() / 60.0
        if alt > max_min:
            raise ValueError('%.0f min alt' % alt)
    return v

KURVE_CODE_P10, KURVE_CODE_PM10 = 25.0, 35.0   # V91 (OFFEN 'Haus-Kurve 25/35'): Vorlauf bei +10 / -10 C, wenn HA die Kurvenpunkte nicht liefert (bis V90 26/35 aus holz_vl_a_c/_b_k)


def lese_kurve(ha, E, jetzt=None):
    """HOLZ_D_V2 -> E['kurve'] {'p10', 'pm10', 'vmax', 'ks', 's', 'quelle', 's_quelle', 'oben_c', 'soll_c', 's_eta' (None = unlesbar, Grund in
    '<name>_q'), 'zeile'}. Wirft nie; jede unlesbare Zahl -> der Code-Wert bzw. None, der Grund steht dabei."""
    jetzt = jetzt or now_tz()
    kv = {'p10': KURVE_CODE_P10, 'pm10': KURVE_CODE_PM10, 'vmax': P['holz_vl_max_c'], 'ks': P['holz_schieber_k_je_pct'], 's': P['holz_schieber_pct']}   # V91: Code-Rueckfall = die Kurve am Geraet seit 01.11. 16:00 (b0111d)
    try:
        p1, p2 = (_kurve_zahl(ha.state(e_), 10.0, 70.0) for e_ in KURVE_P_EID)
        try: vm = _kurve_zahl(ha.state(KURVE_VMAX_EID), 20.0, 80.0)
        except Exception:
            if E.get('vorlauf_frost_c') is None: raise
            vm = max(p1, p2) + 10.0   # KURVE_TOT_V1 (V157): an einem fremden Haus gelten die zwei Kurvenpunkte auch ohne lesbare Obergrenze
        lo, hi = min(p1, p2), max(p1, p2)
        if hi - lo > 30.0:
            raise ValueError('Kurve %g/%g zu steil' % (p1, p2))
        kv['p10'], kv['pm10'], kv['vmax'] = lo, hi, vm; kv['quelle'] = 'HA'
    except Exception as e_:
        kv['quelle'] = ('Code %g/%g/%g: %s' % (kv['p10'], kv['pm10'], kv['vmax'], e_))[:90]
    try:   # der Haus-Wunsch ohne Anhebung (wie urlaub.yaml 'wb'); abgesenkt der Wunsch vor dem Urlaub -- das Absenken rechnet plane() selbst
        abg = str(ha.state(ent('regler.urlaub_abgesenkt')).get('state')) == 'on'
        if str(ha.state(ent('regler.estrich_an')).get('state')) == 'on':
            s = _kurve_zahl(ha.state(ent('regler.estrich_basis')), -100.0, 100.0); sq = 'Basis vor der Anhebung'
        else:
            s = _kurve_zahl(ha.state(ent('regler.heizkurve_haus_wunsch')), -100.0, 100.0); sq = 'Haus-Wunsch'
        if abg:   # Zweitpruefer b0111b F10: nur abgesenkt (ein Wunsch -100 von Hand bleibt des Betreibers Wert)
            s = _kurve_zahl(ha.state(ent('regler.urlaub_wunsch_alt')), -100.0, 100.0); sq = 'Wunsch vor dem Urlaub'
        kv['s'] = s; kv['s_quelle'] = sq
    except Exception as e_:
        kv['s_quelle'] = ('Code %g %%: %s' % (kv['s'], e_))[:80]
    for k, eid, lo, hi in KURVE_LIVE_EID:
        try:
            kv[k] = _kurve_zahl(ha.state(eid), lo, hi)
        except Exception as e_:
            kv[k] = None; kv[k + '_q'] = ('unlesbar: %s' % grund_klar(e_))[:90]
    if kv.get('oben_c') is not None:   # Frische: der juengste der drei Puffer-Fuehler
        try:
            al = []
            for eid in KURVE_PUFFER_EID:
                try:
                    z = ha.state(eid); float(z['state']); z = z.get('last_reported') or z.get('last_updated')   # nur ein Fuehler mit Zahl zaehlt
                    if z:
                        al.append((jetzt - parse_iso(z)).total_seconds() / 60.0)
                except Exception:
                    pass
            if not al or min(al) > KURVE_LIVE_MAX_MIN:
                raise ValueError('Puffer-Fuehler still seit %s min' % ('?' if not al else '%.0f' % min(al)))
        except Exception as e_:
            kv['oben_c'] = None; kv['oben_c_q'] = ('unlesbar: %s' % grund_klar(e_))[:60]
    if E.get('vorlauf_frost_c') is not None: kurve_fremd(E, kv)   # VORLAUF_FREMD_V1 (V157)
    kv['t_d0'] = kurve_t_jetzt(kv)
    kv['zeile'] = kurve_zeile(kv)
    E['kurve'] = kv
    if E.get('vorlauf_frost_c') is not None: grenze_fremd(E)   # VORLAUF_FREMD_V1: wirft nie

def kurve_zeile(kv):
    """HOLZ_D_V2: eine Zeile (< 120 B) -- was die Grenze nimmt; RUECKFALL nennt die Code-Werte."""
    code = ([] if kv.get('quelle') in ('HA', 'Angabe', 'Vorgabe') else ['Kurve']) + (['Schieber'] if str(kv.get('s_quelle', 'Code')).startswith('Code') else [])
    z ='%s: Kurve %g/%g C, Deckel %g . Schieber %g %% . oben %s . Soll %s' % (
        'OK' if not code else 'RUECKFALL ' + ','.join(code), kv['p10'], kv['pm10'], kv['vmax'], kv['s'],
        '-' if kv.get('oben_c') is None else '%.1f' % kv['oben_c'], '-' if kv.get('soll_c') is None else '%.1f' % kv['soll_c'])
    return z[:119]

def kurve_t_jetzt(kv):
    """HOLZ_D_V2: die gedaempfte Aussentemperatur der ETA jetzt, aus dem Live-Soll zurueckgerechnet -- nur im Heizbetrieb (Soll >= 19 C und
    unter dem Deckel, Kurve faellt), sonst None."""
    try:
        b = (kv['pm10'] - kv['p10']) / 20.0; so = kv.get('soll_c'); se = kv.get('s_eta')
        if so is None or se is None or b < 0.05 or not (19.0 <= so < kv['vmax'] - 0.2):
            return None
        t = (kv['p10'] + 10.0 * b + kv['ks'] * se - so) / b
        return t if -35.0 <= t <= 35.0 else None
    except Exception:
        return None

def kurve_t_gedaempft(kv, tq):
    """HOLZ_D_V2: je Viertel die gedaempfte Aussentemperatur, wie die ETA sie fuehrt (tau KURVE_TAU_H): Start t_d0 (liegt sie mehr als 10 K
    neben der Prognose, oder fehlt sie: die Prognose des ersten Viertels), dann zur Prognose tq."""
    y = kv.get('t_d0')
    if y is None or abs(y - tq[0]) > 10.0:
        y = tq[0]
    f = 1.0 - math.exp(-DT_H / KURVE_TAU_H); out = []
    for x in tq:
        out.append(y); y += (x - y) * f
    return out

def holz_vl2_c(kv, t, s):
    """HOLZ_D_V2: Vorlauf-Soll der ETA bei Aussentemperatur t und Schieber s (%): Kurve + Schieber, hoechstens der Deckel."""
    b = (kv['pm10'] - kv['p10']) / 20.0
    return min(kv['vmax'], kv['p10'] + 10.0 * b - b * t + kv['ks'] * s)

def holz_grenzen2(E, td, s, r):
    """Zahl fuer Zahl [holz_grenze2_kwh(E, t, s) for t in td]; was in allen Vierteln gleich ist, nur einmal (jeder Plan fragt je Durchgang 192-mal)."""
    kv = E['kurve']; tab = kv.get('tab'); b = (kv['pm10'] - kv['p10']) / 20.0; c = kv['p10'] + 10.0 * b; d = kv['ks'] * s; vmax = kv['vmax']
    fest = tuple(P[k] for k in ('holz_kwh_je_k', 'holz_t_bezug_c', 'holz_max_kwh', 'holz_min_kwh')); aus = []
    try:
        hash(tab)
    except TypeError:
        return [holz_grenze2_kwh(E, t, s) for t in td]
    for t in td:
        ziel = min(vmax, c - b * t + d) + r; w = _HOLZ_G.get(('v2', ziel, tab) + fest)
        aus.append(holz_grenze2_kwh(E, t, s) if w is None else w)
    return aus

def holz_grenze2_kwh(E, t, s, tab=None):
    """HOLZ_D_V2: Untergrenze (Dreiklang-Skala), bei der 'oben' das Soll (t, s) + Reserve traegt. MERKEN wie V1."""
    kv = E['kurve']; r = stell(E, 'holz_reserve_soll_k')
    ziel = holz_vl2_c(kv, t, s) + r
    if tab is None: tab = kv.get('tab')   # VORLAUF_FREMD_V1: an einem fremden Haus die gesetzte Schichtung
    try:
        schl = ('v2', ziel, tab) + tuple(P[k] for k in ('holz_kwh_je_k', 'holz_t_bezug_c', 'holz_max_kwh', 'holz_min_kwh'))
        hash(schl)
    except Exception:
        return _holz_grenze_ziel(ziel, tab)
    w = _HOLZ_G.get(schl)
    if w is None:
        if len(_HOLZ_G) > 5000:
            _HOLZ_G.clear()
        w = _HOLZ_G[schl] = _holz_grenze_ziel(ziel, tab)
    return w

def _holz_grenze_ziel(ziel_c, tab=None):
    """HOLZ_D_V2: der Inhalt, bei dem oben = Mittel + Schichtung gerade ziel_c erreicht (wie _holz_grenze_kwh mit vl + Reserve = ziel_c)."""
    lo, hi = 0.0, 200.0 * max(1.0, _puffer_f())   # PUFFER_LITER_V1
    for _ in range(60):
        m = (lo + hi) / 2.0
        if m - P['holz_kwh_je_k'] * (ziel_c - holz_schicht_k(m, tab) - P['holz_t_bezug_c']) > 0: hi = m
        else: lo = m
    return min(P['holz_max_kwh'], max(P['holz_min_kwh'], (lo + hi) / 2.0))

def holz_v2(E):
    """HOLZ_D_V2 an und die Kurve gelesen."""
    return HOLZ_D_V2 and isinstance(E.get('kurve'), dict)

def holz_grenzen(E, q):
    """HOLZ_D_V1 -> (Untergrenze je Viertel, info). Rueckfall: fest kreis_min_kwh, Grund in info.quelle. Wirft nie.
    HOLZ_D_V2: mit E['kurve'] je Viertel beim Soll aus Kurve und Schieber + Reserve.
    DINGE_NULL_V1 (V110): ohne Waermespeicher (dinge_null 'puffer') ist die Grenze 0 -- keine Luecke, keine Ladung."""
    if E.get('ohne_waermespeicher'):
        return [0.0] * N, {'quelle': 'kein Waermespeicher (%s)' % DINGE_NULL_TEXT, 'jetzt_kwh': 0.0, 'min_kwh': 0.0, 'max_kwh': 0.0, 't_jetzt_c': None}
    t, grund = holz_t_aussen(E)
    if t is not None:
        try:
            tq, _f = stunde_zu_viertel(E['wf_zeiten'], t, q, 't_aussen', teilen=1.0)
            if holz_v2(E):
                kv = E['kurve']; r = stell(E, 'holz_reserve_soll_k'); td = kurve_t_gedaempft(kv, tq)
                k = holz_grenzen2(E, td, kv['s'], r)
                if E.get('grenze_max_kwh') is not None: k = [min(x, E['grenze_max_kwh']) for x in k]   # VORLAUF_FREMD_V1: hoechstens so hoch, dass sich ein Lauf noch lohnt
                return k, {'quelle': ('D2: Soll %.1f C + Reserve %g K (Kurve %g/%g, Schieber %g %%, aussen gedaempft %.1f C)' % (
                               holz_vl2_c(kv, td[0], kv['s']), r, kv['p10'], kv['pm10'], kv['s'], td[0]))[:119], 'jetzt_kwh': round(k[0], 1),
                           'min_kwh': round(min(k), 1), 'max_kwh': round(max(k), 1), 't_jetzt_c': round(tq[0], 1), 't_gedaempft_c': round(td[0], 1),
                           'soll_jetzt_c': round(holz_vl2_c(kv, td[0], kv['s']), 1), 'reserve_k': r, 'kurve': kv.get('zeile')}
            k = [holz_grenze_kwh(x) for x in tq]
            return k, {'quelle': 'D mit Schichtung (Haus-Kurve + 2 K, t_aussen Waermeplan)', 'jetzt_kwh': round(k[0], 1),
                       'min_kwh': round(min(k), 1), 'max_kwh': round(max(k), 1), 't_jetzt_c': round(tq[0], 1)}
        except Exception as e:
            grund = ('t_aussen: %s' % e)[:80]
    k = [P['kreis_min_kwh']] * N
    return k, {'quelle': 'RUECKFALL fest %.0f kWh (%s)' % (P['kreis_min_kwh'], grund), 'jetzt_kwh': P['kreis_min_kwh'],
               'min_kwh': P['kreis_min_kwh'], 'max_kwh': P['kreis_min_kwh'], 't_jetzt_c': None}

def holz_grenze_jetzt(E):
    if E.get('ohne_waermespeicher'):   # DINGE_NULL_V1 (V110)
        return 0.0
    t, _g = holz_t_aussen(E)
    if t is not None and holz_v2(E):   # HOLZ_D_V2: die gedaempfte Aussentemperatur jetzt (Live-Soll), sonst die Prognose
        g_ = holz_grenze2_kwh(E, kurve_t_gedaempft(E['kurve'], [t[0]])[0], E['kurve']['s'])
        return g_ if E.get('grenze_max_kwh') is None else min(g_, E['grenze_max_kwh'])   # VORLAUF_FREMD_V1
    return holz_grenze_kwh(t[0]) if t is not None else P['kreis_min_kwh']

# ---------------- EINSTELLUNG_V1 (V140, 15.12.2026, Paket 13 Bau 2b Strang F, Vertrag BAU2B_V1 E6 und par. 1) ----------------
# Eine Einstellung = eine Quelle: basis.anlage.einstellung(id, lesen) -> (wert, quelle app|rolle|vorgabe). Overlay der App vor der Rolle (der Regler in HA,
# lesbar und im Bereich des Katalogs) vor der Vorgabe des Katalogs (= die Code-Werte von V139, der Referenzstandort rechnet gleich). lesen ist die Lesestelle dieses
# Laufs (ha.state), sie merkt sich, warum die Rolle nicht galt -- daraus die Gruende im Wortlaut von V139 (die Eingaenge und damit der Mitschnitt bleiben
# Byte fuer Byte). Die Code-Werte (P, STELL, URLAUB_REGLER, ESTRICH_RAUM_MAX_C, Z5_D2_MIN_OHNE_SONNE) bleiben nur fuer den Rueckweg und alte Mitschnitte;
# der Selbsttest v140 haelt sie gleich der Vorgabe des Katalogs. Rueckweg: sed -i 's/^_EINSTELLUNG = True/_EINSTELLUNG = False/' ~/verteiler_teile/v141/vt_01_basis.py
_EINSTELLUNG = True
_ES_P = {'holz_bruecke_max_h': 'holz_bruecke_max_h', 'holz_nachlegen_ab_h': 'holz_nachlegen_ab_h', 'holz_nachlegen_bis_h': 'holz_nachlegen_bis_h',
         'wp_start_eur': 'wp_start_eur', 'holz_reserve_soll_k': 'holz_reserve_k'}   # EINSTELLUNG_V1: Schluessel in P (STELL) -> id der Einstellung


def es_eintrag(id_):
    """EINSTELLUNG_V1: der Eintrag der Einstellung (Katalogfelder: bereich, vorgabe, rolle ...). KeyError bei unbekannter id (Programmierfehler)."""
    for e_ in _VT_ANLAGE.einstellungen():
        if e_.get('id') == id_:
            return e_
    raise KeyError('Einstellung %r nicht im Katalog' % id_)


def es_vorgabe(id_):
    """EINSTELLUNG_V1: die Vorgabe des Katalogs als Zahl."""
    return float(es_eintrag(id_)['vorgabe'])


def es_lesen(ha, id_, zahl=float):
    """EINSTELLUNG_V1: -> (wert float, quelle 'app'|'rolle'|'vorgabe', fehler). fehler (nur bei vorgabe): None (Rolle nicht gefragt) | ('lesen', Ausnahme)
    | ('bereich', v, lo, hi) -- warum der Regler nicht galt. Die Entscheidung trifft basis.anlage.einstellung; zahl ist die Umrechnung des Lesers (V139)."""
    merk = []
    def lesen(eid):
        try:
            s_ = ha.state(eid)['state']; v_ = zahl(s_)
        except Exception as e_:
            merk.append(('lesen', e_)); return None
        lo_, hi_ = (float(x_) for x_ in es_eintrag(id_)['bereich'])
        if not (lo_ <= v_ <= hi_):
            merk.append(('bereich', v_, lo_, hi_))
        return s_
    w_, q_ = _VT_ANLAGE.einstellung(id_, lesen)
    return float(w_), q_, (merk[-1] if merk and q_ == 'vorgabe' else None)


def es_grund(fehler):
    """EINSTELLUNG_V1: der Grund im Wortlaut von V139 (die Ausnahme bzw. 'v ausserhalb lo..hi')."""
    if fehler is None:
        return 'keine Rolle'
    if fehler[0] == 'bereich':
        return '%g ausserhalb %g..%g' % fehler[1:]
    return '%s' % (fehler[1],)


# ---------------- STELLSCHRAUBEN_V1 (21.10.2026): des Betreibers Regler (Wuensche), einmal je Lauf ----------------
# Betreiber 20.10. 18:27 (4) "mehr stellschrauben statt fest programmiertes", 19:24 "ne art steuerpult": Wuensche sind Regler (hier),
# Fakten werden gemessen (Kern), die Bewertung bleibt Code (waerme_wert_eur_kwh, holz_gang_eur). Je Regler ein Bereich: ausserhalb,
# unlesbar oder fehlend -> der Code-Wert aus P, der Grund steht in E['stell_quelle'] und in der Zeile E['stellschrauben'] (< 120 B,
# Attribut). Die Wohnhaus-Grenze liest lese_raum (input_number.holz_raum_min_c, Paket holz_raum.yaml). Plan und Bewertung: stell(E, k).
STELL = (('holz_bruecke_max_h', ent('regler.holz_bruecke_max_h'), 0.0, 24.0),
         ('holz_nachlegen_ab_h', ent('regler.holz_nachlegen_ab_h'), 0.0, 23.0),
         ('holz_nachlegen_bis_h', ent('regler.holz_nachlegen_bis_h'), 0.0, 23.0),
         ('wp_start_eur', ent('regler.wp_start_eur'), 0.0, 1.0))
STELL_RESERVE = ('holz_reserve_soll_k', ent('regler.holz_reserve_k'), 2.0, 10.0)   # HOLZ_D_V2 / AUFHEIZ_V2: nur mit einem der beiden gelesen und gezeigt; unter 2 K liefert der Kreis nicht (M0111A); neu angelegt steht der Regler auf 2 (wie die V87-Reserve, ohne deren fehlenden Schieber)

HOLZ_WERT = True   # HOLZ_WERT_V1 (V145, Paket 20d). Rueckweg: sed -i 's/^HOLZ_WERT = True/HOLZ_WERT = False/' (dann gilt P wie V143)
HOLZ_WERT_ID = 'holz_waermepreis_ct'   # Einstellung des Katalogs in ct/kWh Waerme; Vorgabe 15 = P['waerme_wert_eur_kwh'] (Selbsttest v145)


def _es_da(id_):
    """HOLZ_WERT_V1: steht die Einstellung im Katalog? Wirft nie."""
    try:
        return any(e_.get('id') == id_ for e_ in _VT_ANLAGE.einstellungen())
    except Exception:   # noqa: BLE001
        return False


TAG_ZEITEN = True   # TAG_ZEITEN_V1 (Paket 53, E8): von wann bis wann die Karte 'Heute und morgen' einen Start von Hand vorschlaegt, als Einstellung je Standort. Rueckweg: sed -i 's/^TAG_ZEITEN = True/TAG_ZEITEN = False/' (dann 6 bis 22 Uhr)
TAG_H = (6, 22)   # Vorgabe: erster Start 06:00, letzter 21:45 (= Vorgaben im Katalog, Selbsttest)
TAG_IDS = ('tag_ab_h', 'tag_bis_h')


def lese_tag_zeiten(ha, E):
    """TAG_ZEITEN_V1 -> E['tag_h'] = (ab, bis) in vollen Stunden, nur wenn der Standort etwas anderes als die Vorgabe eingestellt hat. Beginn nicht vor dem
    Ende, unlesbar, nicht im Katalog: die Vorgabe. Wirft nie."""
    try:
        if not (TAG_ZEITEN and _EINSTELLUNG and all(_es_da(i_) for i_ in TAG_IDS)):
            return
        ab, bis = (int(round(es_lesen(ha, i_)[0])) for i_ in TAG_IDS)
        if (ab, bis) != TAG_H and 0 <= ab < bis <= 24:
            E['tag_h'] = (ab, bis)
    except Exception:   # noqa: BLE001 -- die Karte bleibt bei der Vorgabe
        E.pop('tag_h', None)


def tag_zeiten(E):
    """TAG_ZEITEN_V1: (ab, bis) dieses Standorts, sonst die Vorgabe. Rein."""
    v = E.get('tag_h')
    return (int(v[0]), int(v[1])) if TAG_ZEITEN and v else TAG_H


def stell_liste():
    """STELLSCHRAUBEN_V1 + HOLZ_D_V2: die Regler dieses Laufs."""
    return STELL + ((STELL_RESERVE,) if (HOLZ_D_V2 or AUFHEIZ_V2) else ())   # Zweitpruefer b0111b F9: auch AUFHEIZ_V2 nimmt die Reserve

def stell(E, k):
    """STELLSCHRAUBEN_V1: der Wert eines Reglers fuer Plan und Bewertung -- aus HA (E['stell']), sonst P."""
    v = (E.get('stell') or {}).get(k)
    if v is not None:
        return v
    return P[k]

def stell_zeile(E):
    """STELLSCHRAUBEN_V1: die eine Zeile fuers Attribut stellschrauben (< 120 B) -- die Werte, die der Plan nimmt; RUECKFALL nennt die Code-Werte."""
    st = E.get('stell') or {}; qu = E.get('stell_quelle') or {}
    w = lambda k: st.get(k, P[k])
    code = [n for k, n in (('holz_bruecke_max_h', 'Bruecke'), ('holz_nachlegen_ab_h', 'ab'), ('holz_nachlegen_bis_h', 'bis'), ('wp_start_eur', 'Start')) if qu.get(k) not in ('HA', 'App')]   # EINSTELLUNG_V1: App (Overlay) ist kein Rueckfall
    if str(E.get('holz_quelle') if 'holz_grenze_c' in E else E.get('raum_min_quelle', 'Rueckfall')).startswith('Rueckfall'):   # HOLZ_HAUS_V1
        code.append('Raum')
    if (HOLZ_D_V2 or AUFHEIZ_V2) and qu.get('holz_reserve_soll_k') not in ('HA', 'App'):   # EINSTELLUNG_V1
        code.append('Reserve')
    z = '%s: Bruecke %g h . Nachlegen %d-%d Uhr . Start %.2f EUR . Raum %.1f C' % (
        'OK' if not code else 'RUECKFALL ' + ','.join(code), w('holz_bruecke_max_h'),
        w('holz_nachlegen_ab_h'), w('holz_nachlegen_bis_h'), w('wp_start_eur'), holz_paar(E)[1])
    if HOLZ_D_V2 or AUFHEIZ_V2:
        z += ' . Reserve %g K' % w('holz_reserve_soll_k')
    return z[:119]

def lese_stellschrauben(ha, E):
    """STELLSCHRAUBEN_V1 -> E['stell'] {k: Wert}, E['stell_quelle'] {k: 'HA' oder 'Code: Grund'}, E['stellschrauben'] (Zeile). Wirft nie.
    Nach lese_raum aufrufen (die Zeile nennt die Wohnhaus-Grenze mit)."""
    st = {}; qu = {}
    for k, eid, lo, hi in stell_liste():
        if _EINSTELLUNG:   # EINSTELLUNG_V1: Overlay > Regler > Vorgabe des Katalogs; Gruende wie V139
            w_, q_, f_ = es_lesen(ha, _ES_P[k])
            st[k] = w_; qu[k] = {'rolle': 'HA', 'app': 'App'}.get(q_) or ('Code: %s' % es_grund(f_))[:60]
            continue
        try:
            v = float(ha.state(eid)['state'])
            if not (lo <= v <= hi):
                raise ValueError('%g ausserhalb %g..%g' % (v, lo, hi))
            st[k] = v; qu[k] = 'HA'
        except Exception as e_:
            st[k] = P[k]; qu[k] = ('Code: %s' % e_)[:60]
    for k in ('holz_nachlegen_ab_h', 'holz_nachlegen_bis_h'):
        st[k] = int(round(st[k]))   # ganze Stunden (Regler step 1)
    if st['holz_nachlegen_ab_h'] >= st['holz_nachlegen_bis_h']:   # kein Fenster -> beide Code
        for k in ('holz_nachlegen_ab_h', 'holz_nachlegen_bis_h'):
            st[k] = int(round(es_vorgabe(_ES_P[k]))) if _EINSTELLUNG else P[k]   # EINSTELLUNG_V1: die Vorgabe des Katalogs
            if qu[k] in ('HA', 'App'):
                qu[k] = 'Code: ab >= bis'
    if HOLZ_WERT and _EINSTELLUNG and _es_da(HOLZ_WERT_ID):   # HOLZ_WERT_V1 (V145): der Waermepreis aus Holz als Einstellung je Standort (Vorgabe = P)
        try:
            w_, q_, f_ = es_lesen(ha, HOLZ_WERT_ID)
            if q_ in ('app', 'rolle') and float(w_) / 100.0 <= P['opt_waerme_eur_kwh']:   # 20d B5: Holz nie unter dem Rang der WP-Waerme (sonst kaeme Holz vor der Sonne)
                qu['waerme_wert_eur_kwh'] = 'Code: unter opt_waerme_eur_kwh'
            elif q_ in ('app', 'rolle'):
                P['waerme_wert_eur_kwh'] = round(float(w_) / 100.0, 4)   # die eine Wahrheit des Laufs bleibt P (Plan, Bewertung, Ausgabe)
                qu['waerme_wert_eur_kwh'] = {'rolle': 'HA', 'app': 'App'}[q_]
        except Exception as e_:   # noqa: BLE001 -- wirft nie: dann gilt P
            qu['waerme_wert_eur_kwh'] = ('Code: %s' % e_)[:60]
    E['stell'] = st; E['stell_quelle'] = qu
    E['stellschrauben'] = stell_zeile(E)
    lese_tag_zeiten(ha, E)   # TAG_ZEITEN_V1

# ---------------- NETZ_WP_V1 (21.10.2026, BAU_HOLZ_NETZ 3): des Betreibers Regler 'Holz aus bis' ----------------
# Betreiber 20.10. 18:27 (1) "entweder es ist freigegeben und soll heizen oder halt nicht", 21.10. 11:30 "gerne sofort starten": bis zu
# diesem Zeitpunkt keine Holz-Ladung -- jede Luecke, die sonst eine Ladung braucht, schliesst ein Pflicht-Block der WP aus dem Netz
# (vt_02 plane, netz_block). Aktiv nur, solange jetzt < bis <= jetzt + HOLZ_AUS_MAX_TAGE; unlesbar, vorbei oder zu weit -> normal
# (kein Netz fuer die WP), der Grund steht in wp_netz.grund. Gelesen einmal je Lauf -> E['holz_aus'] (der Mitschnitt traegt ihn).
# Der zweite Schluessel liegt in HA: Start- und Stop-Bedingung lassen Netz nur zu, wenn dasselbe Datum aktiv ist UND der frische Plan
# fuer das Viertel wp_freigabe_netz 'ja' sagt.
HOLZ_AUS_EID = ent('regler.holz_aus_bis')
HOLZ_AUS_MAX_TAGE = 31

HOLZ_AUS_APP = None   # VORHABEN_V1 (28.12.2026, Betreiber: "Ja, fuer jedes Haus mit Holz"): das Feld der Integration (Katalog eid_app), wo es den Helfer nicht gibt
try:
    HOLZ_AUS_APP = _VT_ANLAGE.katalog()['eintraege']['regler.holz_aus_bis'].get('eid_app')
except Exception:
    HOLZ_AUS_APP = None

def lese_holz_aus(ha, E):
    """NETZ_WP_V1 -> E['holz_aus'] {'bis_ts': Sekunden|None, 'quelle': 'HA' oder Grund}. Der Helfer geht vor; gibt es ihn nicht, gilt das Feld der Integration. Wirft nie."""
    try:
        try:
            st = ha.state(HOLZ_AUS_EID)
        except Exception:
            try:
                st = ha.state(HOLZ_AUS_APP) if HOLZ_AUS_APP else None
            except Exception:
                st = None
            if st is None: raise
        ts = (st.get('attributes') or {}).get('timestamp')
        if ts is None:
            raise ValueError('ohne Datum und Zeit (%s)' % st.get('state'))
        E['holz_aus'] = {'bis_ts': float(ts), 'quelle': 'HA'}
    except Exception as e_:
        E['holz_aus'] = {'bis_ts': None, 'quelle': ('unlesbar: %s' % e_)[:80]}

def holz_aus_lage(E, jetzt):
    """NETZ_WP_V1 -> (aktiv, bis|None, grund). Rein; ohne Schalter nie aktiv."""
    ha_ = E.get('holz_aus') or {}
    ts = ha_.get('bis_ts')
    if not NETZ_WP:
        return False, None, 'aus (NETZ_WP = False)'
    if ts is None:
        return False, None, ('kein Datum (%s)' % ha_.get('quelle', 'nicht gelesen'))[:80]
    bis = _fest(dt.datetime.fromtimestamp(float(ts), TZ))
    if bis <= jetzt:
        return False, bis, 'vorbei (%s)' % bis.strftime('%d.%m. %H:%M')
    if bis > jetzt + dt.timedelta(days=HOLZ_AUS_MAX_TAGE):
        return False, bis, 'mehr als %d Tage voraus (%s) -- gilt nicht' % (HOLZ_AUS_MAX_TAGE, bis.strftime('%d.%m.%Y %H:%M'))
    return True, bis, 'aktiv bis %s' % bis.strftime('%d.%m. %H:%M')

# ---------------- URLAUB_V1 (22.10.2026, V75, BAU_URLAUB): des Betreibers Regler 'Urlaub bis' ----------------
# Betreiber 22.10. (Entwurf 14:38-17:30): im Urlaub ist niemand zu Hause, kein Holz. Das Haus ist abgesenkt (die HA-Automation in urlaub.yaml schreibt nur
# input_number.heizkurve_haus_wunsch = URLAUB_SCHIEBER, der Stepper bleibt der einzige Schreiber an der ETA); die WP wie immer aus
# PV-Ueberschuss und freiem Akku bis zur Decke; Netz fuer die WP nur, wenn das Wohnhaus laut Raum-Vorschau unter die Notgrenze faellt
# (Notblock, dieselbe Mechanik wie NETZ_WP_V1) und im Vorheizen vor der Rueckkehr (zuerst Sonne, sonst die billigsten Netz-Viertel bis
# zur Decke). Aktiv nur, solange jetzt < bis <= jetzt + URLAUB_MAX_TAGE (und NETZ_WP an); sonst normal, Grund im Attribut urlaub.
# Gelesen einmal je Lauf -> E['urlaub'] (der Mitschnitt traegt es). Der zweite Schluessel liegt in HA wie bei 'Holz aus bis'.
URLAUB_EID = ent('regler.urlaub_bis')
URLAUB_VH_EID = ent('regler.urlaub_vorheizen')   # Zweitpruefung 22.10.: ohne Gedaechtnis kippte das Vorheizen zurueck ins Absenken
URLAUB_VHB_EID = ent('regler.urlaub_vorheizen_bis')   # ... fuer welche Ankunft (Sekunden); eine andere Ankunft = kein Gedaechtnis
URLAUB_AB_EID = ent('regler.urlaub_ab')   # Betreiber 22.10. 19:18: 'Urlaub ab' -- bis dahin darf der Vorrat auslaufen; leer/vorbei = ab sofort
URLAUB_MAX_TAGE = 31
# ---------------- URLAUB_ALLE_V1 (V166, Paket 48, E310): Urlaub an jedem Haus ----------------
# Die Integration legt 'Urlaub ab' und 'Urlaub bis' selbst an (datetime.*, Katalog-Feld eid_app), wo es die Helfer des Referenzstandorts nicht gibt. Dort senkt keine Automation
# ab, sondern der Treiber der App -- aber nur, wenn ein Geraet am Stellweg heizkurve eingeschaltet ist. Ohne es bleibt das Haus warm, und ein Plan, der mit abgesenktem Haus rechnet,
# laesst den Puffer leer laufen. Ohne Raumfuehler griffe keine Notgrenze: dann wird nicht abgesenkt. Faellt der Raum auf die Notgrenze, endet das Absenken, bis er
# URLAUB_NOT_AB_K darueber liegt. u['steller']: 'ok' | 'kein' (kein Geraet) | 'aus' (nicht eingeschaltet); die Auskunft steht als heizung im Attribut urlaub:
# 'app' (senkt ab) | 'kein' | 'aus' | 'raum' (kein Raumfuehler) | 'not' (Notgrenze). Das Gedaechtnis 'Vorheizen begonnen' ist hier der Vorplan. Der Referenzstandort rechnet wie V166.
URLAUB_ALLE = True   # Rueckweg: sed -i 's/^URLAUB_ALLE = True/URLAUB_ALLE = False/' (diese Datei), dann wie V166: ohne die Helfer kein Urlaub
URLAUB_APP = None    # (Urlaub bis, Urlaub ab) der Integration
try:
    _ua_ = [_VT_ANLAGE.katalog()['eintraege'][k_].get('eid_app') for k_ in ('regler.urlaub_bis', 'regler.urlaub_ab')]
    URLAUB_APP = tuple(_ua_) if URLAUB_ALLE and all(isinstance(x_, str) for x_ in _ua_) else None
except Exception:
    URLAUB_APP = None
URLAUB_RAUM_ALT_MIN = 360.0   # so lange darf der Raumfuehler schweigen (ein Haus verliert in 6 h unter 2 K). Gesetzt
URLAUB_NOT_AB_K = 1.0         # Notgrenze: erst so viel waermer wird wieder abgesenkt. Gesetzt

def urlaub_steller():
    """URLAUB_ALLE_V1 -> 'ok', wenn ein Geraet am Stellweg heizkurve eingeschaltet ist, sonst 'aus' oder 'kein'. Wirft nie."""
    try:
        if _VT_ANLAGE.geraet_zu_stellweg('heizkurve') is None: return 'kein'
        return 'ok' if _ss_scharf('heizkurve') else 'aus'
    except Exception:
        return 'kein'

def urlaub_heizung(E, u, ts, ng):
    """URLAUB_ALLE_V1 -> wer das Haus im Urlaub absenkt: None am Referenzstandort (die Automation), sonst 'app' oder der Grund, warum niemand. Rein."""
    if u.get('feld') != 'app': return None
    if u.get('steller') != 'ok': return u.get('steller') or 'kein'
    rc, al = E.get('raum_c'), E.get('raum_alter_min')
    if rc is None or al is None or al > URLAUB_RAUM_ALT_MIN: return 'raum'
    war = (_urlaub_vor(E, ts) or {}).get('heizung') == 'not'
    return 'not' if rc <= ng or (war and rc < ng + URLAUB_NOT_AB_K) else 'app'

def _urlaub_ab_da(ha):
    """URLAUB_ALLE_V1: die Helfer gelten nur als Paar, wie in der Integration. False nur, wenn 'Urlaub ab' fehlt und die Felder der App da sind."""
    try:
        if ha.state(URLAUB_AB_EID) is not None: return True
    except Exception:
        pass
    try:
        return ha.state(URLAUB_APP[0]) is None
    except Exception:
        return True

def _urlaub_vor(E, ts):
    """URLAUB_ALLE_V1 -> das Attribut urlaub des Vorplans, wenn es dieselbe Ankunft meint, sonst None. Rein."""
    a = (E.get('vorplan') or {}).get('urlaub')
    try:
        return a if isinstance(a, dict) and a.get('aktiv') and abs(parse_iso(a['bis']).timestamp() - ts) < 60.0 else None
    except Exception:
        return None

URLAUB_REGLER = (('notgrenze_c', ent('regler.urlaub_notgrenze_c'), 10.0, 18.0, 14.0),   # Notgrenze Haus (Betreiber 22.10. b: der einzige Fall fuer Netz)
                 ('vorheiz_h', ent('regler.urlaub_vorheiz_h'), 0.0, 48.0, 12.0),         # Vorheizen mindestens (Betreiber 22.10. 17:26: Estrich ~12 h)
                 ('auslauf_h', ent('regler.urlaub_auslauf_h'), 0.0, 24.0, 6.0))          # Absenken vor dem Beginn (Betreiber 22.10. 19:20: 'mindestens beginn minus 6h')
URLAUB_H_JE_K = 6.0          # Vorheizen je K, die das Wohnhaus bei der Ankunft unter seiner Grenze laege [gesetzt aus 12 h; misst der erste Urlaub]
URLAUB_SCHIEBER = -100.0     # der Wunsch im Urlaub (urlaub.yaml schreibt ihn)
URLAUB_VL_K_JE_PCT = 0.07    # gemessen 22.10. 17:14: Schieber -20 -> Vorlauf-Soll 25,2 -> 23,8 C binnen 1 min
URLAUB_RAUM_JE_VL = 0.5      # Faustzahl 2 K Vorlauf = 1 K Raum [ungemessen; widerlegt, wenn das Haus im Urlaub nicht ~3-4 K faellt]
URLAUB_T_NORMAL_C = 22.0     # das Wohnhaus im Normalbetrieb (Twinguard EG 22.10. 17:51: 22,35 C) -- Ziel der Raum-Vorschau im Vorheizen
URLAUB_T_REF_C = 20.0        # Bezug des Hauskreises im Waermeplan (waermefelder.py HAUS_T_REF): der Bedarf ~ (20 - t)
URLAUB_DECKE_LUFT_KWH = 10.0 # Vorheizen fertig, wenn der Puffer bei der Ankunft hoechstens so weit unter der Decke liegt
URLAUB_FUELL_MAX = 0         # hoechstens so viele Vorheiz-Bloecke aus dem Netz -- V81 URLAUB_OHNE_FUELLEN_V1 (Betreiber 29.10. 'a'): 0 = kein Fuellziel; Rueckweg: sed -i 's/^URLAUB_FUELL_MAX = 0 /URLAUB_FUELL_MAX = 4 /' ~/verteiler_teile/v141/vt_01_basis.py

# ---------------- ESTRICH_SPEICHER_V1 (29.10.2026, V82, Betreiber 29.10. 16:34 'b', 18:18 auch ausserhalb vom Urlaub, 18:21 laengere WP-Laufzeit
# vor dem Deckel und COP, 18:26 'sinnvoll sauber') ----------------
ESTRICH_DELTA = 40              # Anhebung des Haus-Wunsches in % (0,07 K Vorlauf je %: ~2,8 K Vorlauf); urlaub.yaml schreibt sie (ein Schreiber)
ESTRICH_KW = 1.0                # Zusatzleistung der Fussbodenheizung bei Anhebung [gesetzt; misst der erste Echtfall: Hauskreis-Rate angehoben gegen normal]
ESTRICH_VORLAUF_Q = 2           # Einspeisung jetzt oder im naechsten Viertel loest aus (der Plan laeuft alle 15 min; frueher angehoben zoege das Haus Puffer-Waerme ohne Ueberschuss) -- auch, wenn die WP gerade laeuft und gleich satt wird
ESTRICH_EXPORT_MIN_KWH = 0.1    # Einspeisung je Viertel, ab der es Ueberschuss heisst (0,4 kW)
ESTRICH_MIN_EUR = 0.02          # angehoben nur, wenn es mindestens so viel bringt
ESTRICH_COP_JE_K = 0.022        # je K kuehlerer Puffer ~2,2 % mehr Waerme je kWh Strom (Chronik URLAUB_LERN_LABOR 28.10. 3)
ESTRICH_PUFFER_KWH_K = 4.64     # Puffer-Waerme je K (3 x 1,547 kWh/K, sensor.puffer_waermeinhalt)
ESTRICH_RAUM_EID = ent('regler.estrich_raum_max_c')
ESTRICH_RAUM_MAX_C = 23.0       # Code-Wert der Obergrenze (Betreiber: normal ~22 C, +1 K); der Regler steht in urlaub.yaml, Bereich 21..26
# AUFHEIZ_V1 (31.10.2026, V87): Aufheizen mit hoeherem Vorlauf. Gemessen 30./31.10.: Vorheiz-Nacht bei Wunsch 0 (Vorlauf ~25 C) zog die
#   Fussbodenheizung >= 4,6 kW aus dem Puffer und das Haus stieg 0,09 K/h; die Leistung waechst mit Wasser - Raum, +60 % ~ +4,4 K Vorlauf.
#   Die Waermemenge bleibt dieselbe, nur frueher; die Leitung verliert je gelieferter kWh weniger. [gesetzt; misst die erste Aufheiz-Nacht
#   ohne WP und Kamin: Puffer-Abfall angehoben gegen die Nacht 30./31.10.]
AUFHEIZ_DELTA = 60              # Anhebung in % -- die hoechste, die urlaub.yaml annimmt (ed <= 60)
AUFHEIZ_NORMAL_ABSTAND_K = 1.0  # normal = Estrich-Obergrenze - 1 K (Betreiber: normal ~22 C, Grenze 23)
AUFHEIZ_START_K = 1.0           # an, wenn das Haus mindestens so weit unter normal liegt
AUFHEIZ_STOPP_K = 0.5           # angehoben bis normal - 0,5 K (der Estrich liefert danach noch Stunden nach)
AUFHEIZ_KW = 3.0                # Mehrabnahme aus dem Puffer angehoben [gesetzt]
AUFHEIZ_H = 4.0                 # so lange muss der Plan-Puffer die Mehrabnahme ueber der Holz-Grenze tragen, ohne Holz und Netz
# AUFHEIZ_V2 (01.11.2026, V88): gemessen in der ersten Aufheiz-Nacht 01.11. (Wunsch 70 ab 03:30, Pumpe 00-24): der Dreiklang fiel 36,5 ->
#   6,7 kWh bis 07:00 (~7,5-8,5 kW gegen 2,9 kW davor); ab ~06:30 lag Puffer oben 24-25 C unter dem Soll 31,3 C, der Vorlauf blieb 23,5-
#   24,5 C; um 11:52 noch an mit Dreiklang 9,1 kWh, oben 25,6 C, Vorlauf 25,0 statt 31,2 C (der Plan-Puffer liegt ueber dem Dreiklang,
#   Div. 252). Darum: Mehrabnahme 5 kW; die Grenze im 4-h-Fenster beim angehobenen Soll; und live muss Puffer oben das angehobene Soll
#   + Reserve tragen (zum Anfangen 0,5 K mehr), Puffer oben unlesbar -> aus.
AUFHEIZ2_KW = 5.0               # Mehrabnahme angehoben ueber den Plan-Bedarf [gemessen 01.11.: ~7,5-8,5 kW gesamt - 2,9 kW]
AUFHEIZ2_START_K = 1.5          # zum Anfangen braucht oben so viel ueber angehobenem Soll + Reserve (beim Laufen nicht); Zweitpruefer b0111b F5: ein Viertel mit ~8 kW senkt oben 0,6-0,75 K
# AUFHEIZ_V3 (04.11.2026, V94, Betreiber 04.11. 12:10 'ja A', Div. 328): gemessen H0411K -- die Abluft (Mittel aller Raeume) lag 01.-04.11. bei
#   20,1 / 20,0 / 20,0 / 19,8 C, normal 21,4 (Regler), das EG (Twinguard) bei 21,3 C -- ueber der V2-Schwelle 21,0 (22 - 1): das Aufheizen
#   sprang nie an, obwohl Puffer oben 58-66 C hatte; der Waermeplan plante das Nachladen gegen Abluft und Regler (HAUS_NACHLADEN_V1), keiner
#   fuehrte es aus (zwei Wahrheiten fuer 'normal'; das EG lag 1,3-1,4 K ueber dem Mittel, nicht 0,8-1,0). Darum: das Haus fuer das Aufheizen
#   = die Abluft der Lueftung, normal = der Regler input_number.haus_mittel_normal_c -- dieselben Entitaeten, Grenzen und Altersregel wie im
#   Waermeplan (HAUS_MITTEL_EID, HAUS_NORMAL_EID, 17..24 C, 1440 min ab last_reported); an unter normal - AUFHEIZ3_START_K, angehoben bis
#   normal - AUFHEIZ3_STOPP_K; das EG bleibt die Obergrenze (estrich_max_c - 0,2 K). Abluft oder Regler unlesbar -> aus ('unlesbar', der
#   Waechter V53 meldet es). [Schwellen gesetzt: 0,5 K ~ eine Fenster-Nacht (gemessen -0,4 K); widerlegt, wenn das Aufheizen an Tagen ohne
#   Defizit anspringt oder binnen 30-45 min an/aus pendelt.]
AUFHEIZ3_START_K = 0.5          # an, wenn das Hausmittel mindestens so weit unter normal liegt
AUFHEIZ3_STOPP_K = 0.0          # angehoben bis normal
HAUS_MITTEL_EID = ent_o('haus.mittel_c')   # wie waermefelder.py HAUS_MITTEL_EID (Betreiber 31.10.: die Abluft ist das Mittel aller Raeume)
HAUS_MITTEL_OHNE = 'kein Fuehler fuer die Haustemperatur eingerichtet'   # OHNE_ABLUFT_V1 (V161): Standort ohne die Rolle haus.mittel_c -- nichts abfragen, nichts 'unlesbar' nennen
HAUS_NORMAL_EID = ent('regler.haus_mittel_normal_c')     # wie waermefelder.py HAUS_NORMAL_EID
HAUS_NORMAL_MIN, HAUS_NORMAL_MAX = 17.0, 24.0             # wie waermefelder.py (Regler-Minimum 15 = 'nicht gesetzt')
HAUS_MITTEL_ALT_MIN = 1440                                # wie waermefelder.py: die Abluft meldet nur Aenderungen (0,1 K), Pausen ueber 3 h gemessen
# BASIS_AUTO_V1 (04.11.2026, V94, Betreiber 12:58 'koennte das dann den eta stepper abloesen ... damit automatisch geregelt', 14:14 'bitte B
#   jetzt'): die Schieber-Basis (der Haus-Wunsch ohne Anhebung) folgt dem Hausmittel der letzten BASIS_MITTEL_H Stunden -- liegt es mehr als
#   BASIS_BAND_K neben normal, schlaegt der Plan BASIS_SCHRITT % in die Gegenrichtung vor (das Raster des Wunsches und der ETA: step 10 in
#   heizkurve_stepper.yaml; ein Wert zwischen den Stufen koennte am Rueck-Sync der ETA pendeln), fruehestens BASIS_RUHE_H nach der letzten
#   Aenderung der Basis (von Hand oder automatisch), im Bereich BASIS_MIN..BASIS_MAX. Schreiben tut
#   urlaub.yaml (der eine Schreiber des Wunsches), nur mit input_boolean.haus_basis_auto an, ohne Anhebung und ohne Urlaub. Der Plan merkt
#   sich die Proben und die Basis in ~/verteiler/basis.json (nur mit --apply). [gesetzt: 20 % Schieber ~ 1 K Raumsoll (gemessen 09.09.), das
#   Haus antwortet mit tau ~300 h -- 10 % je Tag ~ 0,5 K im Gleichgewicht, die Haelfte des Bandes; widerlegt, wenn die Basis ueber 5 Tage im
#   Wechsel +/- springt oder die Abluft eine Woche lang mehr als 0,5 K neben normal bleibt]
#   Zweitpruefer 04.11. (K-1, M-1, M-3, K1, K8): basis_soll steht NUR bei einem Vorschlag (sonst None), dazu basis_von = die Basis, von der
#   er ausgeht -- urlaub.yaml schreibt nur, wenn der Wunsch noch genau dort steht (ein Handgriff dazwischen bleibt). Der Schritt geht auf die
#   naechste Stufe des 10er-Rasters; eine Basis ausserhalb BASIS_MIN..BASIS_MAX (von Hand) haelt. Im Urlaub (abgesenkt) keine Proben, die
#   Ruhe beginnt neu. Kein Vorschlag in einem Lauf, der eine Anhebung beginnt oder nicht OK ist. Gerechnet in UTC (Zeitumstellung).
BASIS_BAND_K = 0.3              # im Band +/- 0,3 K um normal: die Basis bleibt
BASIS_SCHRITT = 10              # % je Schritt = eine Stufe des Wunsches (urlaub.yaml schreibt hoechstens 10 je Mal)
BASIS_RUHE_H = 24.0             # so lange nach jeder Aenderung der Basis kein neuer Schritt
BASIS_MIN, BASIS_MAX = -40, 60  # Bereich der automatischen Basis (Aufheizen +60 darauf, gedeckelt auf 100)
BASIS_MITTEL_H = 24.0           # das Hausmittel ueber so viele Stunden
BASIS_MITTEL_MIN_H, BASIS_MITTEL_MIN_N = 20.0, 60   # erst mit so viel Spanne und Proben gilt ein Mittel
BASIS_PROBE_MIN = 10.0          # hoechstens eine Probe je 10 min (die Abweichungs-Laeufe kommen dazwischen)
BASIS_SCHALTER_EID = ent('regler.haus_basis_auto')
# BASIS_HAUS_V1 (28.12.2026, Betreiber 'Ja, aber erst einschalten'): dieselbe Nachfuehrung an jedem Haus, dessen Heizkurve die App verschieben darf und das 'selbst nachstellen'
#   eingeschaltet hat (Ziel heizkurve_selbst, Vorgabe nein). Die Basis ist der Stellwert der Kurve; ein Schritt ist die Schrittweite der Entity, hoechstens BASIS_HAUS_SCHRITTE Schritte ueber
#   dem Wert, von dem der Bewohner ausging, und nie darunter (Gesamtlesen 66: eine gesenkte Kurve bliebe unten, wenn die App ausfaellt), immer im Bereich der Entity. Verglichen wird die Raumtemperatur mit der angegebenen Wunschtemperatur; ohne die Angabe haelt sie. Stellt
#   ein Geraet die Kurve (Referenzstandort, Schalter in Home Assistant), gilt BASIS_AUTO_V1. Rueckweg: BASIS_HAUS = False
BASIS_HAUS = True
BASIS_HAUS_SCHRITTE = 5
BASIS_HAUS_ANHEBUNG_MIN = 30.0   # so lange nach einem Plan mit Anhebung gilt der gelesene Wert noch nicht als Basis (die Zeile traegt zwei Viertel)
# HOLZ_HAUS_V1 (04.11.2026, V95, Betreiber 16:18 'das duerfte wirklich nur noch der hausregler sein - und holz erst unter muesste anders
#   aussehen', dann 'A' und '1,0 K'): die Holz-Grenze ist kein eigener Regler mehr -- Holz, wenn das Haus (Hausmittel, Abluft) unter
#   'Haus normal' - HOLZ_HAUS_ABSTAND_K faellt; die Raum-Vorschau rechnet mit dem Hausmittel. Eine Wahrheit fuer das Haus: das Hausmittel
#   gegen den einen Regler; das EG bleibt Obergrenze (Estrich, Aufheizen). Hausmittel oder Regler unlesbar -> wie V94 (EG gegen
#   input_number.holz_raum_min_c), Grund in E['holz_quelle'], holz_ladung.quelle 'EG'. Im Urlaub verschiebt holz_off_k (normal -
#   URLAUB_T_NORMAL_C, EG-Skala) das Ziel der Raum-Vorschau auf die Skala des Hausmittels.
#   [gesetzt: Abstand 1,0 K = Betreiber; widerlegt, wenn Holz faellig wird, solange die Abluft noch ueber normal - 1 K liegt, oder die
#   Raum-Vorschau am Hausmittel ueber eine Woche mehr als 0,5 K neben der gemessenen Abluft liegt]
HOLZ_HAUS_ABSTAND_K = 1.0
# HAUS_WUNSCH_V1 (24.12.2026, Hausregel 'Wunschtemperatur'): an einem Haus ohne den Regler input_number.haus_mittel_normal_c (HTTP 404) galten drei feste Zahlen nebeneinander: 22 C als
#   normal (Urlaub, Ueberbrueckung), 20,5 C als Grenze fuer den Raum und 20 C im Waermeplan. Jetzt gilt dort EIN Paar aus basis.anlage.haus_wunsch() -- Kennwerte raum_soll_c und
#   raum_min_c am Platz haus, sonst 22 C und 1,5 K darunter (der Plan rechnet dann wie V166). Es steht in E['haus_wunsch']; E['haus_normal_c'] bleibt der Regler (Aufheizen und Basis der Heizkurve gibt es nur mit ihm).
#   Raum- und Notgrenze liegen dort auf derselben Skala (ein Fuehler), darum verschiebt sich die Notgrenze nicht (not_versatz). Referenzstandort unveraendert. Rueckweg: HAUS_WUNSCH = False
HAUS_WUNSCH = True
# WUNSCH_FREMD_V1 (25.12.2026, Paket 53): ein 404 allein sagt nicht 'fremdes Haus': waehrend Home Assistant startet, antwortet es auch am Referenzstandort so, und der Plan rechnete ihn als
#   fremdes Haus. Jetzt braucht es dazu den Standort (nur_referenz) oder eine eigene Angabe; sonst heisst der Regler unlesbar, wie bei jedem anderen Fehler.
_WUNSCH_FREMD = True   # Rueckweg: sed -i 's/^_WUNSCH_FREMD = True/_WUNSCH_FREMD = False/' (diese Datei)


def haus_ziel_c(E):
    """HAUS_WUNSCH_V1 -> so warm ist das Haus normal: die Wunschtemperatur des Hauses, am Referenzstandort URLAUB_T_NORMAL_C. Rein."""
    return float((E.get('haus_wunsch') or {}).get('normal', URLAUB_T_NORMAL_C))


# URLAUB_WUNSCH_V1 (24.12.2026, Paket 52): HAUS_WUNSCH_V1 verschob den Waermebedarf des Plans mit der Wunschtemperatur, der Urlaub zog weiter von festen 20 C ab. Bei 0 C draussen plante das abgesenkte
#   Haus mit Wunsch 17 C rund 8 % zu viel Waerme, mit 24 C rund 2 % zu wenig. Jetzt nennt der Waermeplan, gegen welche Temperatur er rechnet (bedarf_bezug_c), und der Urlaub nimmt dieselbe; fehlt die
#   Angabe (Referenzstandort, aelterer Waermeplan), bleibt es bei 20 C. Die Speicherheizungen rechnen ebenso (haus_kuehler_k), und die Notgrenze liegt nie ueber der Wunschtemperatur (urlaub_not_c).
URLAUB_WUNSCH = True   # Rueckweg: sed -i 's/^URLAUB_WUNSCH = True/URLAUB_WUNSCH = False/' (diese Datei), dann 20 C und die eingestellte Notgrenze in jedem Haus


def wf_bezug(b):
    """URLAUB_WUNSCH_V1 -> bedarf_bezug_c aus den Attributen des Waermeplans; fehlt sie oder ist sie keine Raumtemperatur: None. Rein."""
    x = b.get('bedarf_bezug_c')
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and 10.0 <= x <= 30.0 else None


def urlaub_bezug_c(E):
    """URLAUB_WUNSCH_V1 -> die Temperatur, gegen die der Waermeplan den Bedarf des Hauses rechnet (waermefelder.py bedarf_bezug_c), sonst URLAUB_T_REF_C. Rein."""
    b = E.get('wf_bezug_c') if URLAUB_WUNSCH else None
    return URLAUB_T_REF_C if b is None else float(b)


def haus_kuehler_k(E, ng):
    """URLAUB_WUNSCH_V1 -> um so viel Grad ist das leere Haus kuehler, wenn es die Notgrenze ng haelt: der Bezug 20 C liegt so weit neben 20 wie die Wunschtemperatur neben 22 C. Rein."""
    return max(0.0, URLAUB_T_REF_C + (haus_ziel_c(E) - URLAUB_T_NORMAL_C if URLAUB_WUNSCH else 0.0) - ng)


def urlaub_not_c(E):
    """URLAUB_WUNSCH_V1 -> die Notgrenze im Urlaub: die eingestellte, aber nie ueber der Wunschtemperatur des Hauses. Sonst hielten seine Heizungen das leere Haus waermer als das bewohnte. Rein."""
    ng = (E.get('urlaub') or {}).get('notgrenze_c', URLAUB_REGLER[0][4])
    return min(ng, haus_ziel_c(E)) if URLAUB_WUNSCH and E.get('haus_wunsch') else ng


def not_versatz(E):
    """HAUS_WUNSCH_V1 -> Versatz der Notgrenze zur Skala der Holz-Temperatur: nur, wo Hausmittel und EG zwei Fuehler sind (Referenzstandort). Rein."""
    return 0.0 if E.get('haus_wunsch') else holz_paar(E)[2]


def holz_haus(E):
    """HOLZ_HAUS_V1 -> E['holz_t_c'], E['holz_grenze_c'], E['holz_off_k'], E['holz_quelle']. Wirft nie. Nach lese_raum und
    lese_haus_mittel. HOLZ_HAUS aus -> setzt nichts (holz_paar wie V94)."""
    if not HOLZ_HAUS:
        return
    try:
        hm, n = E.get('haus_mittel_c'), E.get('haus_normal_c')
        w = E.get('haus_wunsch')
        if w:   # HAUS_WUNSCH_V1
            t = E.get('raum_c')
            E['holz_t_c'] = t; E['holz_grenze_c'] = w['min']; E['holz_off_k'] = round(w['normal'] - URLAUB_T_NORMAL_C, 2)
            E['holz_quelle'] = ('Haus %s, normal %.1f C, nie unter %.1f C' % ('%.1f C' % t if t is not None else 'ohne Raumfuehler', w['normal'], w['min']))[:120]
            return
        if hm is not None and n is not None:
            g = round(float(n) - HOLZ_HAUS_ABSTAND_K, 2)
            E['holz_t_c'] = float(hm); E['holz_grenze_c'] = g; E['holz_off_k'] = round(float(n) - URLAUB_T_NORMAL_C, 2)
            E['holz_quelle'] = ('Hausmittel %.1f C, Holz unter %.1f C (normal %.1f - %.1f K)' % (hm, g, n, HOLZ_HAUS_ABSTAND_K))[:120]
            return
        grund = 'Hausmittel unlesbar' if HAUS_MITTEL_EID is not None else HAUS_MITTEL_OHNE   # OHNE_ABLUFT_V1
    except Exception as e_:
        grund = 'FEHLER %s' % type(e_).__name__
    E['holz_t_c'] = E.get('raum_c'); E['holz_grenze_c'] = E.get('raum_min_c', P['holz_raum_min_c']); E['holz_off_k'] = 0.0
    E['holz_quelle'] = ('Rueckfall EG %s gegen %.1f C: %s' % ('%.1f C' % E['raum_c'] if E.get('raum_c') is not None else 'unlesbar',
                                                              E['holz_grenze_c'], grund))[:120]

def holz_paar(E):
    """HOLZ_HAUS_V1 -> (Haus-Temperatur fuer Holz, Holz-Grenze, Versatz zu URLAUB_T_NORMAL_C). Ohne holz_haus-Ergebnis wie V94."""
    if 'holz_grenze_c' in E:
        return E.get('holz_t_c'), E['holz_grenze_c'], float(E.get('holz_off_k') or 0.0)
    return E.get('raum_c'), E.get('raum_min_c', P['holz_raum_min_c']), 0.0

def lese_haus_mittel(ha, E, jetzt=None):
    """AUFHEIZ_V3 -> E['haus_mittel_c'], E['haus_normal_c'] (je None, wenn nicht nutzbar) und E['haus_mittel_quelle'] (< 160 Z.). Wirft nie.
    Die Abluft zaehlt, solange ihr letzter Bericht (last_reported, sonst last_updated) hoechstens HAUS_MITTEL_ALT_MIN alt ist; der Regler
    zaehlt in HAUS_NORMAL_MIN..HAUS_NORMAL_MAX (15 = nicht gesetzt)."""
    jetzt = jetzt or now_tz(); E['haus_mittel_c'] = None; E['haus_normal_c'] = None; g_ = []
    try:
        if HAUS_MITTEL_EID is None:   # OHNE_ABLUFT_V1: vorher fragte das Home Assistant mit leerem Namen ('can only concatenate str')
            raise LookupError(HAUS_MITTEL_OHNE)
        st = ha.state(HAUS_MITTEL_EID); v = float(st.get('state'))
        if not (5.0 <= v <= 35.0):
            raise ValueError('%.1f C unplausibel' % v)
        z_ = st.get('last_reported') or st.get('last_updated')
        alter = (jetzt - parse_iso(z_)).total_seconds() / 60.0 if z_ else None
        if alter is None or alter > HAUS_MITTEL_ALT_MIN:
            raise ValueError('still seit %s min' % ('?' if alter is None else '%.0f' % alter))
        E['haus_mittel_c'] = v; g_.append('Abluft %.1f C' % v)
    except LookupError as e_:
        g_.append(str(e_) if HAUS_MITTEL_EID is None else 'Raumtemperatur fehlt: %s' % grund_klar(e_))
    except Exception as e_:
        g_.append('Raumtemperatur fehlt: %s' % grund_klar(e_))   # GRUND_KLAR_V1: an einem fremden Haus ist es ein Raumthermometer, keine Abluft
    try:
        n_ = float(ha.state(HAUS_NORMAL_EID)['state'])
        if not (HAUS_NORMAL_MIN <= n_ <= HAUS_NORMAL_MAX):
            raise ValueError('%g ausserhalb %g..%g' % (n_, HAUS_NORMAL_MIN, HAUS_NORMAL_MAX))
        E['haus_normal_c'] = n_; g_.append('normal %.1f C' % n_)
    except Exception as e_:
        w_ = _VT_ANLAGE.haus_wunsch() if HAUS_WUNSCH and 'HTTP 404' in str(e_) else None
        if w_ and (not _WUNSCH_FREMD or any(w_['angabe']) or nur_referenz(HAUS_NORMAL_EID)):   # HAUS_WUNSCH_V1: diesen Regler gibt es hier nicht (nie allein aus dem 404, WUNSCH_FREMD_V1)
            E['haus_wunsch'] = w_
            g_.append('normal %.1f C, nie unter %.1f C%s' % (E['haus_wunsch']['normal'], E['haus_wunsch']['min'], '' if any(E['haus_wunsch']['angabe']) else ' (Vorgabe)'))
        else:
            g_.append('normal unlesbar: %s' % grund_klar(e_))
    E['haus_mittel_quelle'] = (' . '.join(g_))[:160]
    try:   # BASIS_AUTO_V1: des Betreibers Schalter; fehlt er oder ist er nicht 'on' -> aus (Handbetrieb wie bisher)
        E['basis_auto_an'] = str(ha.state(BASIS_SCHALTER_EID).get('state')) == 'on'
    except Exception as e_:
        E['basis_auto_an'] = False; E['basis_auto_q'] = ('%s unlesbar: %s' % (BASIS_SCHALTER_EID, e_))[:100]
    if BASIS_HAUS:
        lese_basis_haus(ha, E)


def basis_haus_an(wert='ja'):
    """BASIS_HAUS_V1: hat der Bewohner das Nachstellen eingeschaltet, und verschiebt hier der eigene Treiber die Heizkurve? wert None: nur das Zweite. Wirft nie."""
    try:
        return (wert is None or _VT_ANLAGE.ziel('heizkurve_selbst') == wert) and _VT_ANLAGE.stellweg('heizkurve').get('steller') == 'eigen' and bool(ent_o('hk.schieber_stellwert'))
    except Exception:
        return False


def lese_basis_haus(ha, E):
    """BASIS_HAUS_V1 -> E['basis_haus'] {'wert', 'schritt', 'lo', 'hi'} oder {'q': Grund}, dazu E['basis_auto_an'] True; ohne das Ziel nichts. Wirft nie."""
    an = basis_haus_an()
    if not an and not (basis_haus_an(None) and os.path.exists(os.path.join(OUTDIR, 'basis_haus.json'))):   # ausgeschaltet, und es steht nichts Eigenes mehr
        return
    E['basis_auto_an'] = True; E.pop('basis_auto_q', None)
    try:
        z = ha.state(ent_o('hk.schieber_stellwert')); a_ = z.get('attributes') or {}
        w = {'wert': float(z['state']), 'schritt': float(a_['step']), 'lo': float(a_['min']), 'hi': float(a_['max'])}
        if not all(math.isfinite(x_) for x_ in w.values()) or w['schritt'] <= 0 or w['lo'] >= w['hi']:
            raise ValueError('Bereich oder Schrittweite ungueltig')
        E['basis_haus'] = w if an else dict(w, heim=True)   # heim: ausgeschaltet -- zurueck auf den Wert des Bewohners
    except Exception as e_:
        E['basis_haus'] = {'heim': not an, 'q': ('Heizkurve unlesbar: %s' % grund_klar(e_))[:90]}

def lese_estrich(ha, E):
    """ESTRICH_SPEICHER_V1 -> E['estrich_max_c'], E['estrich_regler']. Wirft nie; unlesbar oder ausserhalb 21..26 -> der Code-Wert."""
    if _EINSTELLUNG:   # EINSTELLUNG_V1: Overlay > Regler > Vorgabe; Grund wie V139
        w_, q_, f_ = es_lesen(ha, 'estrich_raum_max_c')
        E['estrich_max_c'] = w_; E['estrich_regler'] = {'rolle': 'HA', 'app': 'App'}.get(q_) or ('Code %g: %s' % (w_, es_grund(f_)))[:80]
    else:
      try:
        v = float(ha.state(ESTRICH_RAUM_EID)['state'])
        if not (21.0 <= v <= 26.0):
            raise ValueError('%g ausserhalb 21..26' % v)
        E['estrich_max_c'] = v; E['estrich_regler'] = 'HA'
      except Exception as e_:
        E['estrich_max_c'] = ESTRICH_RAUM_MAX_C; E['estrich_regler'] = ('Code %g: %s' % (ESTRICH_RAUM_MAX_C, e_))[:80]
    E['estrich_hub'] = 0.0   # AUFHEIZ_V1: die laufende Anhebung (urlaub.yaml estrich_ziel - estrich_basis, nur bei estrich_an) -- fuer die Haltegrenze
    E['estrich_basis'] = None   # AUFHEIZ_V2: die Basis dazu (Erkennung der Anhebung bei der Deckelung auf 100, Urlaub-Basis -100)
    try:
        if str(ha.state(ent('regler.estrich_an')).get('state')) == 'on':
            _eb = float(ha.state(ent('regler.estrich_basis'))['state'])
            E['estrich_hub'] = float(ha.state(ent('regler.estrich_ziel'))['state']) - _eb; E['estrich_basis'] = _eb
    except Exception as e_:
        E['estrich_hub'] = 0.0; E['estrich_hub_q'] = ('unlesbar: %s' % e_)[:60]

def urlaub_absenk_k():
    """URLAUB_V1 -> (K Vorlauf, K Raum) bei URLAUB_SCHIEBER."""
    vl = -URLAUB_SCHIEBER * URLAUB_VL_K_JE_PCT
    return vl, vl * URLAUB_RAUM_JE_VL

def lese_urlaub(ha, E):
    """URLAUB_V1 -> E['urlaub'] {'bis_ts': Sekunden|None, 'quelle', 'ab_ts': Sekunden|None, 'quelle_ab', 'notgrenze_c', 'vorheiz_h', 'auslauf_h',
    'regler': 'HA' oder Gruende}. Wirft nie.
    Ein Regler ausserhalb seines Bereichs, unlesbar oder fehlend -> der Code-Wert aus URLAUB_REGLER, Grund in regler."""
    u = {}
    e_ab = URLAUB_AB_EID
    try:
        try:
            st = ha.state(URLAUB_EID)
            if URLAUB_APP is not None and not _urlaub_ab_da(ha): raise ValueError('nur einer der zwei Helfer')
        except Exception:   # URLAUB_ALLE_V1: die Helfer gehen vor; gibt es sie nicht, gelten die Felder der Integration
            if URLAUB_APP is None: raise
            try:
                st = ha.state(URLAUB_APP[0])
            except Exception:
                st = None
            if st is None: raise
            u['feld'] = 'app'; e_ab = URLAUB_APP[1]; u['steller'] = urlaub_steller()
        ts = (st.get('attributes') or {}).get('timestamp')
        if ts is None:
            raise ValueError('ohne Datum und Zeit (%s)' % st.get('state'))
        u['bis_ts'] = float(ts); u['quelle'] = 'HA'
    except Exception as e_:
        u['bis_ts'] = None; u['quelle'] = ('unlesbar: %s' % e_)[:80]
    try:   # 'Urlaub ab': fehlt oder ohne Datum -> ab sofort
        st = ha.state(e_ab)
        ts = (st.get('attributes') or {}).get('timestamp')
        if ts is None:
            raise ValueError('ohne Datum und Zeit (%s)' % st.get('state'))
        u['ab_ts'] = float(ts); u['quelle_ab'] = 'HA'
    except Exception as e_:
        u['ab_ts'] = None; u['quelle_ab'] = ('unlesbar: %s' % e_)[:60]
    try:   # das Gedaechtnis von urlaub.yaml: das Vorheizen hat begonnen -- gilt nur fuer die Ankunft, fuer die es gesetzt wurde (URLAUB_VHB_EID)
        u['vorheizen'] = (ha.state(URLAUB_VH_EID).get('state') == 'on' and u.get('bis_ts') is not None
                          and str(ha.state(URLAUB_VHB_EID).get('state')) == str(int(u['bis_ts'])))
    except Exception:
        u['vorheizen'] = False
    rq = []
    for k, eid, lo, hi, code in URLAUB_REGLER:
        if _EINSTELLUNG:   # EINSTELLUNG_V1: Overlay > Regler > Vorgabe; Grund wie V139, ein Wert der App steht im Text
            w_, q_, f_ = es_lesen(ha, 'urlaub_' + k)
            u[k] = w_
            if q_ == 'app':
                rq.append('%s App %g' % (k, w_))
            elif q_ != 'rolle':
                rq.append(('%s Code %g: %s' % (k, w_, es_grund(f_)))[:60])
            continue
        try:
            v = float(ha.state(eid)['state'])
            if not (lo <= v <= hi):
                raise ValueError('%g ausserhalb %g..%g' % (v, lo, hi))
            u[k] = v
        except Exception as e_:
            u[k] = code; rq.append(('%s Code %g: %s' % (k, code, e_))[:60])
    u['regler'] = 'HA' if not rq else ' . '.join(rq)[:120]
    E['urlaub'] = u

def _urlaub_vorlauf(E, aa, bis, rc, ziel, unten, tau, vh):
    """URLAUB_ALLE_V1 -> Stunden vor der Ankunft, ab denen die App ein fremdes Haus wieder heizt; gerechnet wie die Raum-Vorschau des Plans: abgesenkt steht die Waermepumpe, das Haus kuehlt
    mit tau gegen die Aussentemperatur, nie unter die Notgrenze (unten), und gewinnt danach 1 K je URLAUB_H_JE_K. Mit dem festen Abstand am Referenzstandort begann es zu spaet, auch ein starkes Haus war bei
    der Rueckkehr zu kuehl. None = Wetter nicht lesbar. Rein."""
    t48, _ = holz_t_aussen(E)
    if t48 is None: return None
    t0 = (E.get('wf_zeiten') or [None])[0]; t0 = t0 if isinstance(t0, dt.datetime) and t0.tzinfo else aa
    H = (bis - aa).total_seconds() / 3600.0; t = rc; best = H; x = 0.0; n = max(1, int(math.ceil(H * 4.0))); mittel = sum(t48[24:]) / 24.0
    for i in range(n + 1):   # der spaeteste Beginn, der noch reicht
        x = min(H, i / 4.0)
        if t + (H - x) / URLAUB_H_JE_K >= ziel: best = H - x
        h_ = (aa - t0).total_seconds() / 3600.0 + x; ta = t48[max(0, int(h_))] if h_ < 48 else mittel
        t = max(min(t, unten), t - (t - ta) / tau * 0.25) if ta < t else t
    return max(vh, best)

def urlaub_lage(E, jetzt):
    """URLAUB_V1 -> {'aktiv', 'bis', 'ab', 'absenk_ab', 'vorheiz_ab', 'notgrenze_c', 'vorheiz_h', 't_ankunft_c', 'grund'}. Rein; ohne Schalter nie aktiv.
    'Urlaub ab' (Betreiber 22.10. 19:18/19:20): bis absenk_ab = ab - auslauf_h laeuft alles normal (das Haus normal, Holz wie immer, kein Netz
    fuer die WP), der Plan rechnet nach absenk_ab aber schon abgesenkt -- er baut keinen Vorrat fuer die Abwesenheit auf. Ab nicht vor der
    Ankunft -> nicht aktiv; 'Urlaub ab' unlesbar (ab_ts None) -> nicht aktiv (fail-safe: Haus normal, kein Netz); ab vorbei -> absenk_ab = jetzt
    (ein E ohne den Schluessel ab_ts, z. B. ein alter Mitschnitt: ab sofort). Vorheizen nie vor dem Absenken; hat es begonnen (vorheizen,
    urlaub.yaml), bleibt es. Zeitrechnung in Sekunden (Sommerzeit wie in HA).
    vorheiz_ab = bis - max(vorheiz_h, URLAUB_H_JE_K x K, die das Wohnhaus bei der Ankunft ohne Vorheizen unter seiner Grenze
    (holz_raum_min_c) laege). Die Ankunft ohne Vorheizen schaetzt die Raum-Vorschau: das abgesenkte Haus geht mit tau gegen
    URLAUB_T_NORMAL_C minus die Absenkung. Raum nicht lesbar -> nur vorheiz_h."""
    u = E.get('urlaub') or {}
    ng = urlaub_not_c(E); vh = u.get('vorheiz_h', URLAUB_REGLER[1][4])
    d = {'aktiv': False, 'bis': None, 'ab': None, 'absenk_ab': None, 'vorheiz_ab': None, 'notgrenze_c': ng, 'vorheiz_h': vh, 't_ankunft_c': None, 'heizung': None}
    if not NETZ_WP:   # URLAUB fest seit V105 (SCHALTER_ABBAU_V3)
        d['grund'] = 'aus (%s = False)' % 'NETZ_WP'; return d
    ts = u.get('bis_ts')
    if ts is None:
        d['grund'] = ('kein Datum (%s)' % u.get('quelle', 'nicht gelesen'))[:80]; return d
    bis = _fest(dt.datetime.fromtimestamp(float(ts), TZ)); d['bis'] = bis
    if bis <= jetzt:
        d['grund'] = 'vorbei (%s)' % bis.strftime('%d.%m. %H:%M'); return d
    if bis > jetzt + dt.timedelta(days=URLAUB_MAX_TAGE):
        d['grund'] = 'mehr als %d Tage voraus (%s) -- gilt nicht' % (URLAUB_MAX_TAGE, bis.strftime('%d.%m.%Y %H:%M')); return d
    aus = u.get('auslauf_h', URLAUB_REGLER[2][4]); aa = jetzt
    if 'ab_ts' in u and u['ab_ts'] is None:
        d['grund'] = ('Urlaub ab unlesbar (%s) -- gilt nicht' % u.get('quelle_ab', '?'))[:80]; return d
    if u.get('ab_ts') is not None:
        ab = _fest(dt.datetime.fromtimestamp(float(u['ab_ts']), TZ))
        if float(u['ab_ts']) >= float(ts):
            d['grund'] = ('Beginn %s nicht vor der Ankunft %s -- gilt nicht' % (ab.strftime('%d.%m. %H:%M'), bis.strftime('%d.%m. %H:%M')))[:80]; return d
        if float(u['ab_ts']) > jetzt.timestamp():
            d['ab'] = ab; aa = max(jetzt, _fest(dt.datetime.fromtimestamp(float(u['ab_ts']) - aus * 3600.0, TZ)))
    d['absenk_ab'] = aa
    vor = vh; rc, g_hz, off_hz = holz_paar(E); wie = 'mindestens %g h' % vh   # HOLZ_HAUS_V1: dasselbe Paar wie die Holz-Planung
    if E.get('haus_wunsch'): g_hz = max(g_hz, haus_ziel_c(E) - _VT_ANLAGE.HAUS_WUNSCH[1])   # HAUS_WUNSCH_V1: wer das Haus weiter auskuehlen laesst, will bei der Rueckkehr trotzdem seine Wunschtemperatur (ohne Angabe dieselbe Zahl)
    if rc is not None:
        tau = E.get('raum_tau_h') or P['raum_tau_h']; tz_ = URLAUB_T_NORMAL_C + off_hz - urlaub_absenk_k()[1]
        ta = tz_ + (rc - tz_) * math.exp(-(bis - aa).total_seconds() / 3600.0 / tau)   # bis absenk_ab bleibt das Haus, wie es ist
        d['t_ankunft_c'] = round(ta, 1)
        kk = max(0.0, g_hz - ta)
        vl_ = _urlaub_vorlauf(E, aa, bis, rc, g_hz + 0.5, ng + not_versatz(E), tau, vh) if urlaub_heizung(E, u, float(ts), ng) == 'app' else None
        if vl_ is not None: vor = vl_; wie = 'mindestens %g h' % vh if vl_ <= vh else '%.0f h vorher' % vl_
        elif URLAUB_H_JE_K * kk > vh:
            vor = URLAUB_H_JE_K * kk; wie = '%.0f h fuer %.1f K' % (vor, kk)
    else:
        wie += ' (Raum nicht lesbar)'
    d['vorheiz_ab'] = max(aa, _fest(dt.datetime.fromtimestamp(float(ts) - vor * 3600.0, TZ))); d['aktiv'] = True   # nie vor dem Absenken (Zweitpruefung 22.10.)
    if u.get('vorheizen') and aa <= jetzt:   # urlaub.yaml: das Vorheizen hat fuer diese Ankunft begonnen -- es bleibt (nie vor dem Absenken)
        d['vorheiz_ab'] = min(d['vorheiz_ab'], jetzt); wie = 'begonnen'
    d['heizung'] = hz = urlaub_heizung(E, u, float(ts), ng); d['ww_ab'] = d['vorheiz_ab']   # URLAUB_ALLE_V1
    if hz is not None and aa <= jetzt:   # begonnen bleibt begonnen, auch wenn das Haus beim Aufheizen schon warm wird
        vp = _urlaub_vor(E, ts) or {}
        if vp.get('wieder_ab') and parse_iso(vp['wieder_ab']) <= jetzt: d['vorheiz_ab'] = d['ww_ab'] = min(d['vorheiz_ab'], parse_iso(vp['wieder_ab'])); wie = 'begonnen'
    if hz not in (None, 'app'):
        d['vorheiz_ab'] = aa; d['grund'] = 'aktiv bis %s, Heizung wie immer (%s)' % (bis.strftime('%d.%m. %H:%M'), hz); return d
    d['grund'] = ('aktiv bis %s, %sVorheizen ab %s (%s)' % (bis.strftime('%d.%m. %H:%M'), ('Absenken ab %s, ' % aa.strftime('%d.%m. %H:%M')) if aa > jetzt else '',
                                                           d['vorheiz_ab'].strftime('%d.%m. %H:%M'), wie))[:100]
    return d

def lese_raum(ha, E, jetzt=None):
    """HOLZ_LADUNG_V1: Wohnhaus, kaeltester Fuehler -> E['raum_c'] (None, wenn nicht lesbar) und E['raum_quelle']. Wirft nie.
    Nicht lesbar -> die Ueberbrueckung gilt wie V67 (6 h), der Grund steht in holz_ladung.raum."""
    eid = P['holz_raum_eid']; jetzt = jetzt or now_tz()
    E['raum_min_c'] = P['holz_raum_min_c']; E['raum_min_quelle'] = 'Rueckfall %.1f C' % P['holz_raum_min_c']   # RAUM_GRENZE_V1
    if _EINSTELLUNG:   # EINSTELLUNG_V1: Overlay > Regler > Vorgabe; Quelle und Grund wie V139 (ausserhalb des Bereichs ohne Grund)
        w_, q_, f_ = es_lesen(ha, 'holz_raum_min_c')
        E['raum_min_c'] = w_
        if q_ == 'rolle':
            E['raum_min_quelle'] = (_VT_ANLAGE.einstellung_entity('holz_raum_min_c') + ' %.1f C') % w_
        elif q_ == 'app':
            E['raum_min_quelle'] = 'Einstellung %.1f C' % w_
        else:
            E['raum_min_quelle'] = ('Rueckfall %.1f C' % w_) if f_ is None or f_[0] == 'bereich' else ('Rueckfall %.1f C: %s' % (w_, es_grund(f_)))[:100]
    else:
      try:
        g_ = float(ha.state(ent('regler.holz_raum_min_c'))['state'])
        if 18.0 <= g_ <= 24.0:
            E['raum_min_c'] = g_; E['raum_min_quelle'] = (ent('regler.holz_raum_min_c') + ' %.1f C') % g_
      except Exception as e_:
        E['raum_min_quelle'] = ('Rueckfall %.1f C: %s' % (P['holz_raum_min_c'], e_))[:100]
    try:
        st = ha.state(eid); v = float(st.get('state'))
        if not (5.0 <= v <= 35.0):
            raise ValueError('%.1f C unplausibel' % v)
        alter = (jetzt - parse_iso(st.get('last_updated'))).total_seconds() / 60.0 if st.get('last_updated') else None
        _ml = st.get('last_reported') or st.get('last_updated'); _ma = (jetzt - parse_iso(_ml)).total_seconds() / 60.0 if _ml else None
        if _ma is not None and _ma > HAUS_MITTEL_ALT_MIN:   # RAUM_STILL_V1: ein Fuehler, der seit einem Tag schweigt, weiss nichts mehr vom Haus (dieselbe Grenze wie lese_haus_mittel)
            raise ValueError('still seit %.0f h' % (_ma / 60.0))
        E['raum_c'] = v; E['raum_alter_min'] = _ma   # URLAUB_ALLE_V1
        E['raum_quelle'] = '%s %.1f C (%s)' % (eid, v, 'Alter %.0f min' % alter if alter is not None else 'Alter ?')
    except Exception as e:
        E['raum_c'] = None; E['raum_quelle'] = ('%s nicht lesbar: %s -- Ueberbrueckung wie V67' % (eid, e))[:140]

def lese_raum_tau(pfad=None, jetzt=None):
    """RAUM_TAU_V1: -> (tau_h, quelle). Wirft nie. Kern-Parameter raum_tau_h (OK ab 5 Naechten), sonst P['raum_tau_h'] fest."""
    pfad = pfad or P['modell_datei']; jetzt = jetzt or now_tz()
    try:
        d = kern_json(pfad)
        p_ = (d.get('parameter') or {}).get('raum_tau_h') or {}
        if not str(p_.get('status', '')).startswith('OK'):
            raise ValueError('Kern-Status %s' % str(p_.get('status'))[:60])
        w_ = float(p_.get('wert'))
        alter = (jetzt - dt.datetime.fromisoformat(d['stand'])).total_seconds() / 3600.0
        if alter > P['satt_max_h']:
            raise ValueError('Kern %.0f h alt' % alter)
        if not 30.0 <= w_ <= 1000.0:
            raise ValueError('tau %.0f h ausserhalb 30..1000' % w_)
        return w_, 'Kern %.0f h (n %s)' % (w_, p_.get('n'))
    except Exception as e:
        return P['raum_tau_h'], ('fest %.0f h: %s' % (P['raum_tau_h'], e))[:90]

# DECKE_EINE_V1 (16.12.2026, Bau 3 C1, STELLSCHRAUBEN DOPPELT Nr. 1): die Decke des Puffers ist EINE Zahl -- gelernt (satt_puffer_kwh, DECKE_KERN_V1),
# die Einstellung (Rolle regler.wp_puffer_stopp_kwh) ist ihre Obergrenze: Decke = min(gelernt, Einstellung); ohne frischen Kern die Einstellung; der
# Rueckfall decke_kwh_fallback nur ohne beides (paar). Der Treiber der Waermepumpe stoppt an derselben Zahl (attr decke_kwh des frischen Plans,
# basis/treiber_geraet.py WP_DECKE_EINE). Einstellung >= gelernt (Referenzstandort heute) -> Byte fuer Byte wie V140.
# Rueckweg: sed -i 's/^_DECKE_EINE = True/_DECKE_EINE = False/' ~/verteiler_teile/v141/vt_01_basis.py
_DECKE_EINE = True


def decke_waehlen(E, dk, quelle):
    """DECKE_EINE_V1: E['stopp_kwh'] (die Einstellung, 0 = keine) und die gelernte Decke dk (lese_satt_puffer, None = kein frischer Kern) -> E['stopp_kwh'],
    E['decke_quelle']. min(gelernt, Einstellung); ohne Kern die Einstellung (Handwert); _DECKE_EINE aus -> gelernt vor Einstellung wie V140."""
    E['decke_quelle'] = quelle
    if dk is not None and _DECKE_EINE and 0.0 < E['stopp_kwh'] < dk:   # die Einstellung ist die Obergrenze der gelernten Decke
        E['decke_quelle'] = 'Einstellung %.0f kWh unter dem gelernten Wert (%s)' % (E['stopp_kwh'], quelle)
    elif dk is not None:
        E['stopp_kwh'] = dk
    else:
        E['decke_quelle'] = 'Handwert %.0f kWh (%s)' % (E['stopp_kwh'], quelle)


def lese_satt_puffer(pfad=None, jetzt=None):
    """DECKE_KERN_V1: -> (satt_puffer_kwh oder None, quelle). Wirft nie. Quelle ~/modell/parameter.json, Parameter satt_puffer_kwh
    (Dreiklang, wenn die WPM bei SG4 satt abschaltet) -- dieselbe Skala wie sensor.puffer_waermeinhalt. None -> Handwert."""
    pfad = pfad or P['modell_datei']; jetzt = jetzt or now_tz()
    try:
        d = kern_json(pfad)   # KERN_EINMAL_V1
        p_ = (d.get('parameter') or {}).get('satt_puffer_kwh') or {}
        if not str(p_.get('status', '')).startswith('OK'):
            raise ValueError('Kern-Status %s' % str(p_.get('status'))[:60])
        w_ = float(p_.get('wert'))
        alter = (jetzt - dt.datetime.fromisoformat(d['stand'])).total_seconds() / 3600.0
        if alter > P['satt_max_h']:
            raise ValueError('Kern %.0f h alt' % alter)
        if not P['satt_puffer_lo'] <= w_ <= P['satt_puffer_hi']:
            raise ValueError('satt_puffer_kwh %.1f ausserhalb %.0f..%.0f' % (w_, P['satt_puffer_lo'], P['satt_puffer_hi']))
        return w_, 'Kern: %.1f kWh satt gelernt (n %s, Stand %s)' % (w_, p_.get('n'), str(d['stand'])[:16])
    except Exception as e:
        return None, 'Handwert: %s' % str(e)[:80]

def lese_guetegrad(pfad=None, jetzt=None):
    """GUETE_KERN_V1: -> (guetegrad oder None, quelle). Wirft nie. Quelle ~/modell/parameter.json, Parameter guetegrad (Kern
    MODELL_V18 GUETE_ISG_V1: je Lauf ISG-Waerme / 3EM-Strom geteilt durch die Carnot-Form von wp_cop, Median). Der Kern meldet
    OK erst ab n >= 5; hier zusaetzlich quelle ISG, n >= guete_n_min, Alter <= satt_max_h, Wert in guete_lo..hi. None -> Helfer."""
    pfad = pfad or P['modell_datei']; jetzt = jetzt or now_tz()
    try:
        d = kern_json(pfad)   # KERN_EINMAL_V1
        p_ = (d.get('parameter') or {}).get('guetegrad') or {}
        if not str(p_.get('status', '')).startswith('OK'):
            raise ValueError('Kern-Status %s' % str(p_.get('status'))[:60])
        if p_.get('quelle') != 'ISG':
            raise ValueError('Kern zaehlt nicht aus der ISG (vor MODELL_V18)')
        n_ = int(p_.get('n') or 0)
        if n_ < P['guete_n_min']:
            raise ValueError('n %d < %d' % (n_, P['guete_n_min']))
        w_ = float(p_.get('wert'))
        alter = (jetzt - dt.datetime.fromisoformat(d['stand'])).total_seconds() / 3600.0
        if alter > P['satt_max_h']:
            raise ValueError('Kern %.0f h alt' % alter)
        if not P['guete_lo'] <= w_ <= P['guete_hi']:
            raise ValueError('guetegrad %.3f ausserhalb %.2f..%.2f' % (w_, P['guete_lo'], P['guete_hi']))
        return w_, 'Kern: %.3f aus %d ISG-Laeufen (Stand %s)' % (w_, n_, str(d['stand'])[:16])
    except Exception as e:
        return None, str(e)[:80]

def guetegrad_waehlen(E, helfer):
    """GUETE_KERN_V1: setzt E['guetegrad'], E['guetegrad_helfer'], E['guetegrad_quelle']. Wirft nie."""
    E['guetegrad_helfer'] = helfer
    g_, q_ = lese_guetegrad()
    if g_ is not None:
        E['guetegrad'], E['guetegrad_quelle'] = g_, q_
    else:
        E['guetegrad'] = helfer
        E['guetegrad_quelle'] = 'Helfer %s (%s)' % (helfer, q_)

def lese_platz_faktor(pfad=None, jetzt=None):
    """PLATZ_FAKTOR_V1: -> (faktor oder None, quelle). Wirft nie. Quelle ~/modell/parameter.json, Parameter platz_faktor (Kern
    MODELL_V11 PLATZ_REST_V1: echter Platz bis satt je kWh Bilanz-Platz). Geklemmt auf platz_faktor_lo..hi. None -> Bilanz wie V43."""
    pfad = pfad or P['modell_datei']; jetzt = jetzt or now_tz()
    try:
        d = kern_json(pfad)   # KERN_EINMAL_V1
        p_ = (d.get('parameter') or {}).get('platz_faktor') or {}
        if not str(p_.get('status', '')).startswith('OK'):
            raise ValueError('Kern-Status %s' % str(p_.get('status'))[:60])
        if 'Satt-Rest' not in str(p_.get('text', '')):
            raise ValueError('Kern misst den Platz nicht am Satt-Rest (vor MODELL_V11)')
        w_ = float(p_.get('wert'))
        alter = (jetzt - dt.datetime.fromisoformat(d['stand'])).total_seconds() / 3600.0
        if alter > P['satt_max_h']:
            raise ValueError('Kern %.0f h alt' % alter)
        k_ = min(P['platz_faktor_hi'], max(P['platz_faktor_lo'], w_))
        return k_, 'Kern: %.3f (n %s, Stand %s)%s' % (w_, p_.get('n'), str(d['stand'])[:16], '' if k_ == w_ else ', geklemmt auf %.2f' % k_)
    except Exception as e:
        return None, 'ohne Faktor: %s' % str(e)[:80]

def nachlauf_rueckfall():
    """LAST_LIVE_V1: r(h) = exp(-h x 0,25 h / NACHLAUF_TAU_H), h = 0..15 -- gilt nur ohne Kern-Wert."""
    return [round(math.exp(-h * DT_H / NACHLAUF_TAU_H), 4) for h in range(NACHLAUF_VIERTEL)]

def lese_nachlauf(pfad=None, jetzt=None):
    """LAST_LIVE_V1: -> (r[0..15], quelle). Wirft nie. Quelle ~/modell/parameter.json, Parameter last_nachlauf (Kern MODELL_V13:
    wie lange ein Last-Ueberschuss ueber dem Profil anhaelt, je Viertel nach dem Fall der mittlere Anteil). Rueckfall exp(-t/1,5 h)."""
    pfad = pfad or P['modell_datei']; jetzt = jetzt or now_tz()
    try:
        d = kern_json(pfad)   # KERN_EINMAL_V1
        p_ = (d.get('parameter') or {}).get('last_nachlauf') or {}
        if not str(p_.get('status', '')).startswith('OK'):
            raise ValueError('Kern-Status %s' % str(p_.get('status'))[:60])
        r = [float(x) for x in p_.get('wert') or []]
        if len(r) != NACHLAUF_VIERTEL or not all(0.0 <= x <= 1.5 for x in r) or abs(r[0] - 1.0) > 1e-6:
            raise ValueError('Reihe unbrauchbar (%d Werte)' % len(r))
        alter = (jetzt - dt.datetime.fromisoformat(d['stand'])).total_seconds() / 3600.0
        if alter > P['satt_max_h']:
            raise ValueError('Kern %.0f h alt' % alter)
        return r, 'Kern: n %s, %s Episoden, Stand %s' % (p_.get('n'), p_.get('episoden'), str(d['stand'])[:16])
    except Exception as e:
        return nachlauf_rueckfall(), 'Rueckfall exp(-t/%.1f h): %s' % (NACHLAUF_TAU_H, str(e)[:70])

def stufen_mittel(r, a, b):
    """LAST_LIVE_V1: Stufenreihe [(t, state)] -> (Mittel ueber die Zeit mit Wert, gedeckter Anteil von [a, b]). Rein."""
    s = 0.0; d = 0.0
    for (t, v), (n_, _) in zip(r, r[1:] + [(b, None)]):
        try:
            x = float(v)
        except (TypeError, ValueError):
            continue
        t0 = max(t, a); t1 = min(n_, b)
        if t1 > t0:
            s += x * (t1 - t0).total_seconds(); d += (t1 - t0).total_seconds()
    ges = (b - a).total_seconds()
    return (s / d if d > 0 else None), (d / ges if ges > 0 else 0.0)

def minuten_werte(r, a, b):
    """LIVE_ROBUST_V1: Stufenreihe [(t, state)] -> Liste der Zeitmittel je VOLLER Minute in [a, b) (Minuten ab a), nur Minuten,
    die ganz mit Werten gedeckt sind. Rein."""
    out = []; m0 = a
    while m0 + dt.timedelta(minutes=1) <= b:
        m1 = m0 + dt.timedelta(minutes=1)
        x, d = stufen_mittel(r, m0, m1)
        if x is not None and d > 0.999:
            out.append(x)
        m0 = m1
    return out

def robust_wert(werte):
    """LIVE_ROBUST_V1: der Wert, den alle Minuten bis auf eine je angefangene LIVE_ROBUST_JE erreichen (6 Minuten: der
    zweitkleinste = 5 von 6). Rein; leere Liste -> None."""
    if not werte:
        return None
    n = len(werte); aus = max(1, -(-n // LIVE_ROBUST_JE)) if n >= LIVE_ROBUST_JE else 1
    return sorted(werte)[min(aus, n - 1)]

def lese_last_live(ha, E, jetzt):
    """LAST_LIVE_V1: -> E['live_kw'] (Mittel der Grundlast der letzten 15 min in kW oder None), E['live_status'],
    E['nachlauf'], E['nachlauf_quelle']. Wirft nie: ohne Messung rechnet der Plan wie V46."""
    E['live_kw'] = None
    E['nachlauf'], E['nachlauf_quelle'] = lese_nachlauf(jetzt=jetzt)
    try:
        st = ha.state(LIVE_E)
        fak = 1000.0 if str((st.get('attributes') or {}).get('unit_of_measurement')) == 'kW' else 1.0
        zuletzt = st.get('last_reported') or st.get('last_updated')
        if zuletzt and (jetzt - parse_iso(zuletzt)).total_seconds() / 60.0 > LIVE_MAX_ALTER_MIN:
            E['live_status'] = 'AUSFALL: %s meldet seit %.0f min nichts' % (LIVE_E, (jetzt - parse_iso(zuletzt)).total_seconds() / 60.0)
            return
        a = max(floor_q(jetzt), jetzt - dt.timedelta(minutes=LIVE_FENSTER_MIN))
        if (jetzt - a).total_seconds() / 60.0 < LIVE_MIN_MIN:
            E['live_status'] = 'OK: Viertel erst %.0f min alt, kein Startwert' % ((jetzt - a).total_seconds() / 60.0)
            return
        hist = ha.history(LIVE_E, a, jetzt)
        m, deck = stufen_mittel(hist, a, jetzt)
        if m is None or deck < LIVE_DECKUNG:
            E['live_status'] = 'AUSFALL: %s nur zu %.0f %% gedeckt' % (LIVE_E, deck * 100.0)
            return
        E['live_mittel_kw'] = m * fak / 1000.0; E['live_regel'] = 'Mittel'
        mw = minuten_werte(hist, a, jetzt)   # LIVE_ROBUST_V1: eine kurze Spitze hebt den Startwert nicht
        if len(mw) >= LIVE_ROBUST_MIN_N:
            m = robust_wert(mw); E['live_regel'] = '%d von %d min' % (sum(1 for x in mw if x >= m), len(mw))
        if not m * fak / 1000.0 <= LIVE_MAX_KW:   # LIVE_MAX_V1
            E['live_status'] = 'AUSFALL: %s unplausibel (%.0f kW)' % (LIVE_E, m * fak / 1000.0)
            return
        E['live_kw'] = m * fak / 1000.0
        E['live_min'] = round((jetzt - a).total_seconds() / 60.0, 1)
        E['live_status'] = 'OK'
    except Exception as e:
        E['live_status'] = ('AUSFALL: %s' % e)[:120]

def last_live_anwenden(plan_kw, E):
    """LAST_LIVE_V1: -> (Zuschlag je Viertel ab jetzt in kWh, Info). Ueberschuss = gemessen - Plan im laufenden Viertel (Profil +
    Buchung + Erwartung), nur nach oben: eine unterschaetzte Last zieht Netz zu teuren Zeiten, eine ueberschaetzte haelt nur Akku
    zurueck (Betreiber 09.10.: der Prognosefehler ist nur in einer Richtung gefaehrlich). Viertel h: Ueberschuss x r(h) ** NACHLAUF_HOCH x 0,25 h. Rein."""
    r = E.get('nachlauf') or nachlauf_rueckfall()
    mess = float(E['live_kw']); ueb = mess - plan_kw
    info = {'status': 'OK', 'gemessen_kw': round(mess, 2), 'plan_kw': round(plan_kw, 2), 'ueber_kw': 0.0, 'kwh': 0.0,
            'fenster_min': E.get('live_min'), 'quelle': str(E.get('nachlauf_quelle') or 'Rueckfall')[:60]}
    if E.get('live_regel'):   # LIVE_ROBUST_V1: welche Regel den Startwert gab, dazu das Mittel
        info['regel'] = E['live_regel']; info['mittel_kw'] = round(float(E.get('live_mittel_kw') or mess), 2)
    if ueb < LIVE_SCHWELLE_KW:
        info['status'] = 'OK: Last wie im Plan'
        return [], info
    zu = [ueb * r[h] ** NACHLAUF_HOCH * DT_H for h in range(len(r))]   # NACHLAUF_KURZ_V1
    info.update({'status': 'OK: Last ueber dem Plan', 'ueber_kw': round(ueb, 2), 'kwh': round(sum(zu), 2)})
    return zu, info

def live_zuschlag(E, jetzt):
    """LAST_LIVE_V1: -> E['live_last'] {Viertelanfang epoch: kWh}, E['live_info']. EINMAL je Lauf gegen den Basisplan im laufenden
    Viertel (Profil + Buchung + Erwartung, wie plane() ihn baut) -- jede Plan-Variante (mit/ohne Buchung, Anzeige ohne Erwartung)
    addiert denselben festen Zuschlag (Review 10.10.: neu gemessen je Variante gab 'ohne Buchung' die Buchung als Messung zurueck).
    Wirft nie."""
    E['live_last'] = {}
    try:
        if E.get('live_kw') is None:
            E['live_info'] = {'status': E.get('live_status') or 'nicht gelesen'}
            return
        q = raster(floor_q(jetzt)); t0 = int(q[0].timestamp())
        lk, _ = stunde_zu_viertel(E['plan_zeiten'], [w / 1000.0 for w in E['plan_last_w']], q, 'last_w', teilen=4.0)
        basis = lk[0] + (E.get('zusatz_last') or {}).get(t0, 0.0) + (E.get('erwartet_last') or {}).get(t0, 0.0)
        _ub = False
        try:   # URLAUB_HAUS_V1 (Zweitpruefer 23.10. M1): im Urlaub misst der Zuschlag gegen den Haushalt, mit dem der Plan dann rechnet (fest seit V105)
            _ul = urlaub_lage(E, jetzt); _gl = urlaub_grundlast(E)[0]
            if _ul.get('aktiv') and _ul.get('ab') is None and _gl is not None:
                basis = min(lk[0], _gl * DT_H) + (E.get('zusatz_last') or {}).get(t0, 0.0)
                _ub = True
        except Exception:
            pass   # die sichere Seite: Basis wie ohne Urlaub (kleinerer Zuschlag)
        zu, E['live_info'] = last_live_anwenden(basis / DT_H, E)
        if _ub: E['live_info']['basis'] = 'Urlaub: Grundlast'   # URLAUB_HAUS_V1
        E['live_last'] = {int(q[h].timestamp()): x for h, x in enumerate(zu) if h < N and x > 1e-12}
    except Exception as e:
        E['live_last'] = {}; E['live_info'] = {'status': ('FEHLER: %s' % e)[:120]}

def platz_wirksam(raum, rinfo, f):
    """PLATZ_FAKTOR_V1: Bilanz-Platz -> Plan-Platz. Vor dem Lauf raum x f. Im Lauf zieht die Bilanz die WP-Waerme voll ab, der Fehler
    vom Start bleibt als fester Abzug (1 - f) x Platz beim Start (raum.json raum_start). f oder raum None -> unveraendert."""
    if raum is None or f is None:
        return raum
    r0 = (rinfo or {}).get('raum_start')
    # PLATZ_ANKER_V1 (31.10.2026, V86, Div. 317 (d)): der am kalten Stopp gemessene Platz (Decke - Dreiklang, raum.json anker_kwh) ist keine
    #   Bilanz -- der Faktor wirkt nur auf das, was die Bilanz seither dazugezaehlt hat (31.10. 14:36: Platz 88,2 aus dem Dreiklang 72,5,
    #   x 0,747 -> Plan-Puffer 95,5 statt 72,5). Ohne Anker (0) wie V85.
    a = max(0.0, float((rinfo or {}).get('anker_kwh') or 0.0)) if PLATZ_ANKER else 0.0
    if (rinfo or {}).get('lauf') and r0 is not None:
        return max(0.0, raum - (1.0 - f) * max(0.0, float(r0) - min(a, float(r0))))
    a = min(a, raum)
    return a + (raum - a) * f

def solar_plan(E, rinfo, jetzt):
    """SOLAR_PLAN_V1: -> (Solarwaerme je Stunde fuer den Plan oder None, quelle). brutto minus Tagesabschlag (WW zuerst) EINMAL je
    Kalendertag -- heute der Rest aus raum.json (dieselbe Zaehlung wie die Platz-Bilanz), jeder weitere Tag voll ab 00:00.
    Ohne brutto -> None (der Plan nimmt solar_kwh des Waermeplans wie V43). Fest seit V143 (der Schalter SOLAR_PLAN ist weg)."""
    br = E.get('wf_solar_brutto')
    if not br:
        return None, 'Waermeplan netto (kein brutto)'
    if E.get('ww_solar_brutto'):   # WW_SPEICHER_V1 (V149): Solar fuellt im Kern zuerst das Warmwasser selbst -- brutto, kein Tagesabschlag (nie doppelt)
        return [max(0.0, float(b_ or 0.0)) for b_ in br], 'brutto, zuerst ins Warmwasser (im Plan gerechnet)'
    heute = jetzt.astimezone(TZ).date(); ab = P['solar_abschlag_kwh_tag']; r_i = rinfo or {}
    rest_h = min(float(r_i['abschlag_rest']), ab) if r_i.get('abschlag_tag') == heute.isoformat() and r_i.get('abschlag_rest') is not None else ab
    out = []; tag = None; rest = 0.0
    for z, b_ in zip(E['wf_zeiten'], br):
        d_ = z.astimezone(TZ).date()
        if not d_ == tag:
            tag = d_; rest = rest_h if d_ == heute else ab
        x = max(0.0, float(b_ or 0.0)); n_ = min(x, rest); rest -= n_
        out.append(x - n_)
    return out, 'brutto - Abschlag je Tag (heute noch %.1f kWh)' % rest_h

def unten_grenzen(E):
    """V23: (stopp_u, schranke) der unteren Schicht. Satt-Punkt gelernt -> absolut; sonst Ziel - stopp_unten_k (V18).
    Die Startschranke haelt den Abstand start_unten_k - stopp_unten_k (V28: 13 K, vorher 3 K) zum Stopp."""
    su = E.get('satt_unten_c')
    stopp_u = float(su) if su is not None else E['ziel_c'] - P['stopp_unten_k']
    return stopp_u, round(stopp_u - (P['start_unten_k'] - P['stopp_unten_k']), 1)

def floor_q(t):
    return t.replace(minute=(t.minute // 15) * 15, second=0, microsecond=0)

def iso(t):
    return t.isoformat(timespec='minutes')

def f(x, name):
    try:
        v = float(x)
        if not math.isfinite(v): raise ValueError   # auch 'inf' ist kein Messwert
        return v
    except Exception:
        raise RuntimeError('Eingang %s unlesbar: %r' % (name, x))

# GRUND_KLAR_V1 (V162, PRUEFBERICHT_GESAMT C4): Gruende, die ein Mensch liest, ohne die rohen Woerter aus Home Assistant und Python ("could not convert string to float: 'unavailable'").
_EINGANG_WORT = {'byd_ladezustand': 'Ladestand des Hausakkus', 'ohmpilot_temperatur': 'Temperatur des Warmwassers', 'isg_unten': 'F\u00fchler der W\u00e4rmepumpe am Puffer', 'puffer_waermeinhalt': 'W\u00e4rmeinhalt des Puffers',
                 'zusatzakku_soc': 'Ladestand des Zusatzakkus', 'zusatzakku_entladegrenze': 'Entladegrenze des Zusatzakkus', 'zusatzakku_leistung': 'Leistung des Zusatzakkus'}
_TOT_STATE = ('unavailable', 'unknown', 'None', '')


def grund_klar(t):
    """GRUND_KLAR_V1: Text eines Fehlers -> Klartext; was es nicht kennt, bleibt wie es ist. Rein, wirft nie."""
    import re as _re
    t = _re.sub(r"could not convert string to float: '(?:unavailable|unknown|None|)'", 'kein Wert', str(t))
    t = _re.sub(r"Eingang ([\w.]+) unlesbar: (?:'(?:unavailable|unknown|None|)'|None)", lambda m: '%s: kein Wert' % _EINGANG_WORT.get(m.group(1), m.group(1)), t)
    return _re.sub(r'\b([a-z_]+\.[a-z0-9_]+): HTTP 404', r'\1 gibt es in Home Assistant nicht', t)


def parse_iso(s):
    t = dt.datetime.fromisoformat(str(s).replace('Z', '+00:00'))
    if t.tzinfo is None: t = t.replace(tzinfo=TZ)
    return _fest(t)

# EINGANG_LETZT_V1 (08.11.2026, b0811a, Div. 343): ein kurzer Aussetzer eines HA-Messwerts kippt den Plan nicht mehr. Gemessen 27.10.-08.11.:
#   8 Abbrueche des Verteilers, 7 davon ein einzelner Messwert 'unknown' (6x ohmpilot_temperatur 07.11., 1x puffer_waermeinhalt); jeder Abbruch
#   = 'Kein Plan' fuer mindestens ein Viertel (WP nur bei Einspeisung, Akku/Auto/Delta 2 im Rueckfall). Jetzt: ein unlesbarer Wert kommt aus
#   dem letzten guten Lesen (~/verteiler/eingang_letzt.json, nur von einem scharfen Lauf geschrieben), wenn er hoechstens LETZT_FRIST_MIN alt ist
#   -- das ueberbrueckt genau einen ausgefallenen Lauf; ein zweiter in Folge bricht ab wie bisher (echter Ausfall -> der Waechter meldet).
#   des Betreibers Regler (input_number) bis LETZT_FRIST_REGLER_MIN. Der WW-Fuehler (500 L, traege, steuert nur die letzte Stufe Heizstab vor der
#   Einspeisung) bis WW_FRIST_MIN, danach gilt das WW als voll (ohm_grenze_c, der Heizstab deckt im Plan nur den Abfluss) statt Abbruch. ohmpilot_leistung liest er nicht mehr
#   (kein Leser im Plan). Der BYD-Ladezustand nie (Zweitpruefer: 20 min koennen ~13 Prozentpunkte sein -- Akku-Freigabe am Floor). Was ersetzt
#   wurde, steht im Attribut eingang_ersatz ('' = alles frisch; der WW-Ersatz steht vorn).
#   Fest seit V105 (SCHALTER_ABBAU_V3, abgenommen); der Schalter EINGANG_LETZT ist weg, Rueckweg nur ein --zurueck.
LETZT_FRIST_MIN = 20.0            # ein ausgefallener Lauf (Takt 15 min) + 5 min Spiel
LETZT_FRIST_REGLER_MIN = 1440.0   # input_number: nur des Betreibers Hand aendert sie
WW_FRIST_MIN = 60.0               # WW-Fuehler unten (Ohmpilot): danach WW voll angenommen
LETZT_DATEI = None                # None = ~/verteiler/eingang_letzt.json zur Laufzeit (HOME); der Selbsttest setzt einen eigenen Pfad
_LETZT = {'alt': None, 'neu': {}, 'ersatz': []}


def letzt_pfad():
    return LETZT_DATEI or os.path.join(HOME, 'verteiler', 'eingang_letzt.json')


def letzt_start():
    """EINGANG_LETZT_V1: je Lauf frisch (der Leser ruft das zuerst)."""
    _LETZT['alt'] = None; _LETZT['neu'] = {}; _LETZT['ersatz'] = []


def letzt_laden():
    try:
        with open(letzt_pfad()) as fh:
            z = json.load(fh)
        return z if isinstance(z, dict) else {}
    except Exception:
        return {}


def rolle_erste(rollen):
    """WW_FUEHLER_V1 (V156): die Entity der ersten Rolle, die dieser Standort hat; hat er keine, der Fehler der ersten."""
    for r_ in rollen:
        try:
            return ent(r_)
        except LookupError:
            pass
    return ent(rollen[0])


WASSER_NULL = True          # NULL_AUSSETZER_V1 (28.12.2026): Wasser im Haus hat nie 0 Grad, so meldet sich ein ausgefallener Fuehler. Er zaehlt als unlesbar, sonst plante der Verteiler
# fuer einen eiskalten Speicher und startete die Waermepumpe. Rueckweg: WASSER_NULL = False
WASSER_NULL_C = 1.0
_WASSER_NAMEN = ('isg_unten', 'ohmpilot_temperatur')


def wasser_echt(v, name):
    """NULL_AUSSETZER_V1 -> v; wirft, wenn Wasser oder Raum angeblich 0 Grad haben (die Direkt-Waermepumpe huebe sonst einen vollen Speicher an)."""
    if WASSER_NULL and v < WASSER_NULL_C: raise RuntimeError('Eingang %s unlesbar: %g Grad' % (name, v))
    return v


def unten_pruefen(unten, puffer_t):
    """FUEHLER_ECHT_V1: wirft, wenn der Fuehler unten am Puffer viel mehr zeigt als die Pufferfuehler (basis/norm.py); ohne sie oder ohne die Datei gilt er."""
    try:
        from basis import norm
        echt = norm.unten_echt(unten, puffer_t or [])
    except Exception:
        echt = True
    if not echt: raise RuntimeError('Eingang isg_unten: unten viel waermer als oben')


def puffer_null(ha):
    """NULL_AUSSETZER_V1 -> der Pufferfuehler, der gerade keine echte Temperatur meldet, sonst None: der Inhalt, den Home Assistant daraus rechnet, ist dann keiner. Wirft nie."""
    for e_ in dict.fromkeys(KURVE_PUFFER_EID):
        try:
            z_ = ha.state(e_)
            if (z_.get('attributes') or {}).get('es_unecht') is not None or float(z_['state']) < WASSER_NULL_C: return e_   # FUEHLER_ECHT_V1: das Lesetor gibt so einen Fuehler als unavailable weiter, Home Assistant rechnet mit seiner Zahl
        except Exception: pass
    return None


def eingang(ha, eid, name, frist_min=None, jetzt=None):
    """EINGANG_LETZT_V1: = f(ha.state(eid)['state'], name); unlesbar (unknown, unavailable, HTTP) -> der letzte gute Wert, wenn er
    0..frist_min (Vorgabe LETZT_FRIST_MIN) alt ist, sonst der Fehler von f() mit dem Grund dahinter."""
    t = jetzt or now_tz()
    fr = LETZT_FRIST_MIN if frist_min is None else frist_min
    try:
        v = f(ha.state(eid)['state'], name)
        if name in _WASSER_NAMEN: wasser_echt(v, name)   # NULL_AUSSETZER_V1
        if WASSER_NULL and name == 'puffer_waermeinhalt' and puffer_null(ha): raise RuntimeError('Eingang %s unlesbar: %s misst gerade nicht' % (name, 'ein Pufferfuehler'))
    except Exception as e:
        if vorlage_fehlt(eid, e):   # VORLAGE_WEG_V1 (28.12.2026): erklaert der Standort die Vorlage fuer nicht vorhanden, gilt sofort der Ersatz -- sonst rechnete der erste Plan nach dem
            raise                   # Abschalten noch bis zur Frist mit ihrem letzten Wert, die gekoppelte Vorlage fehlte aber schon (Sommer-Sperre, Floor): kein Plan
        if _LETZT['alt'] is None:
            _LETZT['alt'] = letzt_laden()
        z = _LETZT['alt'].get(eid)
        try:
            v0 = float(z['v']); alt = (t - parse_iso(z['t'])).total_seconds() / 60.0
            if math.isnan(v0) or math.isinf(v0): raise ValueError('nan')
        except Exception:
            raise RuntimeError('%s (kein letzter Wert)' % e)
        if not (0.0 <= alt <= fr):
            raise RuntimeError('%s (letzter Wert %.0f min alt, Frist %.0f min)' % (e, alt, fr))
        _LETZT['ersatz'].append('%s %.0f min alt' % (name, alt))
        return v0
    al_ = (getattr(ha, 'alter', None) or {}).get(eid, 0)   # AUSSETZER_V1: vom Lesetor gemerkt -- die Frist zaehlt ab dem echten Lesen
    if not al_: _LETZT['neu'][eid] = {'v': v, 't': t.isoformat(timespec='seconds')}
    return v


OHNE_VORLAGE_EIDS = [None]   # FEHLT_STANDORT_V1 (V123): None = aus dem Standort (anlage.json ohne_vorlage); nur der Selbsttest setzt eine Menge


def ohne_vorlage_eids():   # FEHLT_STANDORT_V1 (V123, Tag 11 T3)
    """FEHLT_STANDORT_V1: -> die Entities der Referenzstandort-Vorlagen, die dieser Standort ausdruecklich nicht hat (basis.anlage.ohne_vorlage: Katalog-Schluessel
    der Gruppe ableitung in anlage.json). Wirft bei einem kaputten Eintrag (ValueError)."""
    if OHNE_VORLAGE_EIDS[0] is not None:
        return set(OHNE_VORLAGE_EIDS[0])
    return {ent(k) for k in _VT_ANLAGE.ohne_vorlage()}


def vorlage_fehlt(eid, e):   # VORLAGE_FREI_V1 (V121, Nacht 8 Block N4); FEHLT_STANDORT_V1 (V123)
    """FEHLT_STANDORT_V1 (V123): True, wenn die Vorlage eid an diesem Standort nicht existiert -- der Fehler e ist ein HTTP 404 UND der Standort
    sagt es (anlage.json ohne_vorlage, ohne_vorlage_eids). V121 schloss es aus dem letzten Lesen (~/verteiler/eingang_letzt.json): ging die Datei
    verloren, wurde in Referenzstandort ein Fehler still zum Ersatz. Referenzstandort traegt keinen Eintrag: jede tote Vorlage bleibt ein Fehler. Wirft nie (ein kaputter
    Eintrag -> False, der Fehler der Vorlage bleibt; pruefe() nennt den Eintrag)."""
    try:
        if 'HTTP 404' not in str(e):
            return False
        return eid in ohne_vorlage_eids()
    except Exception:
        return False


VORLAGE_TOT = True   # VORLAGE_TOT_V1 (31.12.2026). Rueckweg: sed -i 's/^VORLAGE_TOT = True/VORLAGE_TOT = False/' verteiler_teile/v185/vt_01_basis.py


PUFFER_AUS_FUEHLERN = True   # PUFFER_AUS_FUEHLERN_V1 (31.12.2026). Rueckweg: sed -i 's/^PUFFER_AUS_FUEHLERN = True/PUFFER_AUS_FUEHLERN = False/' verteiler_teile/v187/vt_01_basis.py


def puffer_aus_plan(ha, wpl, stand, jetzt):
    """PUFFER_AUS_FUEHLERN_V1 -> kWh im Puffer, die der Waermeplan aus den in der Einrichtung gewaehlten Fuehlern gerechnet hat. Tote und unmoegliche Fuehler hat er schon ausgesondert, sind
    alle tot, steht er. Darum gilt sein Wert nur, solange er frisch ist (BILD_ALT_MIN wie beim Pufferbild); sonst wirft es, und der Fehler der Vorlage bleibt. Der Weg mit der Heizgerade
    (ohne puffer_quelle) ersetzt keinen Fuehler: dort muss hier noch einmal jeder echt sein, sonst startete die Waermepumpe fuer einen eiskalten Speicher (NULL_AUSSETZER_V1)."""
    if not PUFFER_AUS_FUEHLERN or stand is None or not -5.0 <= (jetzt - stand).total_seconds() / 60.0 <= BILD_ALT_MIN: raise RuntimeError('Waermeplan zu alt fuer den Pufferinhalt')
    if not str(wpl.get('puffer_quelle')).startswith('aus den Fuehlern') and (puffer_null(ha) or not wpl.get('puffer_t') or not all(WASSER_NULL_C <= float(t_) < 120.0 for t_ in wpl['puffer_t'])):
        raise RuntimeError('ein Pufferfuehler misst gerade nicht')
    von = wpl.get('puffer_fuehler_von'); da = {ent_o('puffer.%s_c' % n) for n in ('oben', 'mitte', 'unten')} - {None}   # von: die Fuehler, die dort wirklich gezaehlt haben. Fehlen zwei der
    if isinstance(von, list) and (not von or len(da - set(von)) > (len(da) > 2)): raise RuntimeError('zu viele Pufferfuehler messen gerade nicht')   # drei gewaehlten (oder einer von zweien), steht fuer sie der oberste, und ein kalter Puffer gaelte als voll
    v = f(wpl.get('puffer_kwh'), 'waermeplan puffer_kwh')
    if v < 0.0: raise RuntimeError('waermeplan puffer_kwh negativ')
    return v


def puffer_ohne_vorlage(ha, wpl, stand, jetzt, gelesen):
    """PUFFER_AUS_FUEHLERN_V1 -> kWh im Puffer an einem Haus, das die Vorlage nicht hat. Rechnet das Pufferbild (vt_02), ist der Wert nur der Rohwert daneben: es nimmt genau die Fuehler, die leben, und
    liest sie selbst, wenn der Waermeplan steht. Sonst gilt dieselbe Pruefung wie bei einer Vorlage ohne Wert: zu alt oder zu viele Fuehler tot -> kein Inhalt, nie ein kalter Puffer als voll.
    gelesen = puffer_fuehler_jetzt(): dieselbe Lesung, mit der danach das Bild rechnet (ein zweites Lesen koennte anders ausgehen)."""
    if PUFFER_AUS_FUEHLERN:
        F, live = gelesen[:2]; alt = None if stand is None else (jetzt - stand).total_seconds() / 60.0
        if not (PUFFER_BILD and F and (live or alt is not None and -BILD_ALT_MIN <= alt <= BILD_ALT_MIN)): return puffer_aus_plan(ha, wpl, stand, jetzt)
    return f(wpl.get('puffer_kwh'), 'waermeplan puffer_kwh')


def vorlage_frei(ha, E, eid, name, ersatz, text, frist_min=None, tot=None, tot_wert=None):   # VORLAGE_FREI_V1 (V121); tot: was statt des toten Werts gilt (VORLAGE_TOT_V1), None = kein Plan; tot_wert: Funktion fuer diesen Fall, wenn der Ersatz dort mehr pruefen muss
    """VORLAGE_FREI_V1: eingang() fuer eine Referenzstandort-Vorlage (Katalog-Gruppe ableitung, fester Name). Fehlt sie am Standort (vorlage_fehlt), rechnet
    der Verteiler mit dem Ersatz und nennt ihn im Status (E['ohne_vorlage'], main: 'OK . ohne Vorlage: ...'); sonst wie eingang() (tot, unlesbar:
    der Fehler). ersatz = Zahl oder Funktion ohne Argument; wirft sie, bleibt der Fehler der Vorlage. -> Zahl."""
    try:
        return eingang(ha, eid, name, frist_min)
    except Exception as e:
        if not vorlage_fehlt(eid, e):
            if not VORLAGE_TOT or tot is None or 'HTTP 404' in str(e): raise   # VORLAGE_TOT_V1: da, aber ohne Wert und ueber der Frist -- der sichere Ersatz statt gar keines Plans
            try: v = tot_wert() if tot_wert is not None else ersatz() if callable(ersatz) else ersatz
            except Exception: raise e
            _LETZT['ersatz'].append('%s: %s' % (name, tot))
            return v
        try:
            v = ersatz() if callable(ersatz) else ersatz
        except Exception:
            raise e
        E.setdefault('ohne_vorlage', []).append(text)
        E.setdefault('vorlage_ersetzt', []).append(eid)   # FEHLT_STANDORT_V1 (V123): der Merker der Kopplungen (Sommer-Sperre, Floor) -- nie mehr der Text
        return v


# ---------------- V156 (22.12.2026, BAU_2026-12-75 Schritt 2): REGLER_OHNE_HELFER_V1 -- ein Haus ohne die Regler des Referenzstandorts ----------------
# Sechs Regler (Katalog-Gruppe eigen, feste Namen) las der Verteiler an jedem Standort: byd_kapazitaet_nutzbar, byd_wirkungsgrad, wp_puffer_start_kwh,
# wp_puffer_stopp_kwh, wp_puffer_ziel_temp, wp_guetegrad. Kein anderes Haus hat sie: jeder Standort mit Hausakku oder mit Waermepumpe am Puffer bekam
# FEHLER HTTP 404 und keinen Plan. Vorrang jetzt: Angabe des Standorts (Kennwert, basis.anlage.regler_angabe) > Regler > Vorgabe. Die Vorgabe gilt nur, wo
# der Standort seine Vorlagen erklaert nicht hat (ohne_vorlage, die Marken unten) UND Home Assistant den Regler nicht kennt (HTTP 404): am Referenzstandort
# bleibt ein toter oder geloeschter Regler ein Fehler. Die Groesse des Hausakkus hat keine Vorgabe (nie geraten): ohne sie kein Plan, mit klarem Grund.
_REGLER_OHNE = True   # Rueckweg: _REGLER_OHNE = False -- jeder fehlende Regler ist ein Fehler wie V155 (die Angaben gelten weiter)
_REGLER_MARKE = {'akku': ('akku.floor_wp', 'akku.floor_effektiv'), 'wp': ('wp.bedarf_heute_kwh', 'wp.sommer_block')}
_WP_ZIEL_VORGABE_C = 50.0     # uebliches Ladeziel eines Puffers mit Waermepumpe; Angabe ziel_c; braucht das Haus mehr: LADEZIEL_VORLAUF_V1
_WP_SATT_UNTER_ZIEL_K = 2.3   # am Referenzstandort gemessen: satt bei 161 kWh = 57,7 C im Mittel bei Ziel 60 C
_AKKU_ETA_VORGABE_PCT = 86.4  # wie der Rueckfall in zeitreihe.py und byd_manager.py
_GUETEGRAD_VORGABE = 0.40     # Mitte ueblicher Waermepumpen (COP 3,6 bei 43 C Vorlauf und 7,5 C Quelle); der Kern lernt ihn, die Angabe cop geht vor


_AKKU_GROESSE_FEHLT = 'Hausakku: seine Gr\u00f6\u00dfe in kWh fehlt -- bitte unter Konfigurieren eintragen, ohne sie kein Plan'


def regler_lesen(ha, E, schluessel, name, art, vorgabe, text):
    """REGLER_OHNE_HELFER_V1: Angabe des Standorts > Regler (eingang, wie V155) > Vorgabe (nur erklaert fehlend, siehe oben). vorgabe None = keine: dann
    RuntimeError mit text (was fehlt und wo man es eintraegt). Eine genommene Vorgabe steht im Status (E['ohne_vorlage']), text None = still. -> Zahl."""
    w = _VT_ANLAGE.regler_angabe(schluessel) if schluessel in _VT_ANLAGE.REGLER_ANGABE else None
    if w is not None:
        return w
    try:
        return eingang(ha, ent(schluessel), name, LETZT_FRIST_REGLER_MIN)
    except Exception as e:
        if not (_REGLER_OHNE and 'HTTP 404' in str(e)):
            raise
        try:
            ov_ = set(_VT_ANLAGE.ohne_vorlage()) if OHNE_VORLAGE_EIDS[0] is None else {k_ for k_ in _REGLER_MARKE[art] if ent(k_) in OHNE_VORLAGE_EIDS[0]}
        except Exception:
            raise e
        if not ov_ & set(_REGLER_MARKE[art]):
            raise
        if vorgabe is None:
            raise RuntimeError(text)
        if text:
            E.setdefault('ohne_vorlage', []).append(text)
        return vorgabe


_REGLER_WEG = 'W\u00e4rmepumpe: Start und Stopp am Puffer aus seiner Gr\u00f6\u00dfe, die eigenen Regler fehlen'
REGLER_BLEIBT = True   # REGLER_BLEIBT_V1 (V172, 25.12.2026). Rueckweg False


def puffer_rahmen_angabe():
    """PUFFER_RAHMEN_V1 (28.12.2026) -> True: das Haus nennt den vermessenen Rahmen seines Puffers selbst (Kennwerte start_kwh und stopp_kwh, nur zusammen). Dann rechnet der Plan mit seiner
    Schichtung wie dort, wo zwei Regler in Home Assistant ihn nennen: Die Marke 'vermessen' hing bisher an den Reglern, nicht am Puffer. Wirft nie."""
    try: return all(_VT_ANLAGE.regler_angabe(k_) is not None for k_ in ('regler.wp_puffer_start_kwh', 'regler.wp_puffer_stopp_kwh'))
    except Exception: return False


def puffer_regler_lesen(ha, E, sp):
    """REGLER_OHNE_HELFER_V1 (V156) -> E start_kwh und stopp_kwh, die beiden Regler der Waermepumpe am Puffer in kWh; -1 = kein Regler (dann kein eigener Startrahmen, und die
    Decke kommt aus Ziel und Groesse; die gelernte geht vor). REGLER_BLEIBT_V1: ein Haus mit diesen Reglern ist an seinem eigenen Puffer vermessen. Nennt es dazu die Liter
    (PUFFER_LITER_V1), galt es bis V171 als fremdes Haus: am Referenzstandort fiel mit der Angabe '4000 Liter' (25.12.2026 10:03) die Schichtung aus der Rechnung (Holz fast
    einen Tag zu spaet angesagt), und die Startschranke der Waermepumpe von 20 auf 8 K. Jetzt rechnen die Liter nur noch die kWh je K um. Ein Haus, das seine Vorlagen
    erklaert nicht hat (ohne_vorlage), wird mit Litern wie bisher nicht nach den Reglern gefragt; fehlen sie einem Haus ohne diese
    Erklaerung (HTTP 404), gilt es als fremd, und der Status nennt es."""
    e = next((x for x in sp if x['platz'] == 'puffer' and 'volumen_l' in x), None)
    if e is not None:
        E['start_kwh'] = E['stopp_kwh'] = -1.0
        if not REGLER_BLEIBT: return
        try: ov_ = set(_VT_ANLAGE.ohne_vorlage()) if OHNE_VORLAGE_EIDS[0] is None else {k_ for k_ in _REGLER_MARKE['wp'] if ent(k_) in OHNE_VORLAGE_EIDS[0]}
        except Exception: ov_ = set()   # kaputter Eintrag: fragen wie an einem Haus ohne ihn
        if ov_ & set(_REGLER_MARKE['wp']) and not puffer_rahmen_angabe(): return
    try:
        w_ = (regler_lesen(ha, E, 'regler.wp_puffer_start_kwh', 'wp_puffer_start_kwh', 'wp', -1.0, None), regler_lesen(ha, E, 'regler.wp_puffer_stopp_kwh', 'wp_puffer_stopp_kwh', 'wp', -1.0, None))
    except Exception as x_:
        if e is not None and 'HTTP 404' in str(x_): E.setdefault('ohne_vorlage', []).append(_REGLER_WEG); return   # nie still: am vermessenen Haus hiesse das wieder 'fremd'
        raise
    E['start_kwh'], E['stopp_kwh'] = w_
    if e is not None and min(w_) >= 0.0:
        E['puffer_vermessen'] = True   # -> unten_netto
        if not ('max_c' in e or 'decke_kwh' in e): E.pop('puffer_max_kwh', None)   # nur aus der Vorgabe 80 C: wie ohne die Angabe der Liter


def puffer_groesse(E, sp, er):
    """PUFFER_LITER_V1 (V156): die Angabe volumen_l am Puffer -> alle Groessen, die am Referenz-Puffer (3990 Liter, 4,641 kWh je K) gemessen sind, im selben
    Verhaeltnis (P, immer von den Code-Werten). Mit volumen_l oder max_c dazu E['puffer_max_kwh'] = Inhalt bei max_c (Vorgabe 80 C): so weit laden Holz und
    Heizstab; ohne Waermepumpe im Kern ist das die Decke. Ohne beide Angaben nichts (Referenzstandort, alte Standorte: wie V155)."""
    e = next((x for x in sp if x['platz'] == 'puffer'), None)
    if e is None or not ('volumen_l' in e or 'max_c' in e):
        return E
    if 'volumen_l' in e:
        f_ = e['volumen_l'] * WW_KWH_JE_L_K / _P_CODE['holz_kwh_je_k']
        for k_ in ('decke_kwh_fallback', 'kreis_min_kwh', 'holz_kwh_je_k', 'holz_min_kwh', 'holz_max_kwh', 'puffer_kwh_je_k', 'satt_puffer_lo', 'satt_puffer_hi', 'unten_kwh_je_k'):
            P[k_] = _P_CODE[k_] * f_
        P['holz_ladung_max'] = max(_P_CODE['holz_ladung_max'], HOLZ_LADUNG_KLEIN if e['volumen_l'] < HOLZ_KLEIN_L else 0)   # HOLZ_LADUNG_KLEIN_V1 (V156): in einen kleinen Puffer passt nur ein kleines Feuer -- im Winter wird dort oefter nachgelegt als dreimal in 48 h (die Angabe ladung_max geht vor: waerme_felder)
    mx_ = max(0.0, e.get('max_c', PUFFER_MAX_C) - P['holz_t_bezug_c']) * P['holz_kwh_je_k']
    if 'decke_kwh' in e:   # der Betreiber nennt den nutzbaren Inhalt selbst: er gilt
        mx_ = e['decke_kwh']; ph_ = (PUFFER_SIEDE_C - P['holz_t_bezug_c']) * P['holz_kwh_je_k']
        if 'volumen_l' in e and mx_ > ph_:   # ... aber nie mehr, als in diese Liter passt
            mx_ = e['decke_kwh'] = ph_; E.setdefault('ohne_vorlage', []).append('Puffer h\u00f6chstens %.0f kWh (%.0f Liter)' % (ph_, e['volumen_l']))
    E['puffer_max_kwh'] = mx_
    if not waerme_frei(er, 'waermepumpe'):
        P['decke_kwh_fallback'] = mx_
    raum_min_setzen(P['decke_kwh_fallback'])
    return E


def holz_netto_kwh_h(brutto, bedarf):
    """HOLZ_ANGABE_V1 (V156): Waerme der Fuellung je Stunde (brutto) -> was davon im Puffer ankommt: brutto minus mittlerer Waermebedarf der naechsten 24 h,
    mindestens ein Viertel (sonst waere Holz im kalten Winter wirkungslos). Ohne Waermeplan brutto. Rein."""
    b_ = [max(0.0, float(x)) for x in (bedarf or [])[:24]]
    return max(0.25 * brutto, brutto - (sum(b_) / len(b_) if b_ else 0.0))


def brenn_gemessen(v):
    """BRENNDAUER_V1: Stunden je Kesselfuellung, wie sie der Waermeplan gemessen hat (Attribut brenn_gemessen_h) -> 1 bis 12 oder None (nicht gemessen, unlesbar). Rein."""
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and 1.0 <= v <= 12.0 else None


HOLZ_KLEIN_HAUS = True   # HOLZ_KLEIN_HAUS_V1: False = Rueckweg, ein kleiner Ofen gilt wieder als ganze Heizung des Hauses


def holz_haus_kwh_h(brutto, bedarf):
    """HOLZ_KLEIN_HAUS_V1: holz_netto_kwh_h laesst dem Puffer mindestens ein Viertel der Ofenwaerme. Ist der Bedarf groesser als die uebrigen drei Viertel, deckt das
    Feuer das Haus nicht mehr ganz: sonst zaehlte es mit bis zu doppelter Leistung. -> hoechstens so viel vom Bedarf je Stunde, None = alles wie bisher. Rein."""
    n_ = holz_netto_kwh_h(brutto, bedarf); m_ = holz_netto_kwh_h(brutto, None)
    return m_ - n_ if n_ <= 0.25 * brutto + 1e-9 else None


def raum_min_setzen(decke):
    """PUFFER_LITER_V1: ein Lauf lohnt ab raum_min_kwh Platz -- in einem kleinen Puffer hoechstens ab der halben Decke (sonst liefe die Waermepumpe nie)."""
    P['raum_min_kwh'] = min(_P_CODE['raum_min_kwh'], 0.5 * decke)


# START_FREMD_V1 (V156): die Startschranke unten (Stopp - 13 K) und der Ruecklauf, auf den die untere Schicht nach einem Lauf faellt (38,3 C), sind am
# Referenzstandort gemessen (Ladeziel 60 C). Mit dem ueblichen Ladeziel 50 C lag die Schranke bei 30 C, unter jedem Ruecklauf: die Waermepumpe lief nach
# dem ersten Lauf nie wieder, und stand der Puffer unten auf 33 C, gar nicht (Zweitpruefer 22.12.: 0 kWh, 67 kWh Einspeisung). Ein Haus ohne die Regler des
# Referenzstandorts bekommt den Abstand START_FREMD_K; dass ein Lauf lohnt, sichert dort der Platz bis zur Decke (raum_min_kwh). Gesetzt, nicht gemessen.
START_FREMD_K = 3.0          # wie V18 bis V27: Start ab Stopp - 3 K
STOPP_FREMD_K = 5.0          # STOPP_FREMD_V3 (V161): an einem fremden Haus endet der Lauf, wenn unten 5 K unter dem Ladeziel sind (ein Durchgang der Waermepumpe); der volle Puffer liegt dann im Mittel 2,5 K darunter
#                              (Decke). V160 lud bis 3 K darunter: an 64 Zufallshaeusern (48 h, alle 15 min neu geplant) 1,2 % teurer und (18 Haeuser mit Boiler am Puffer) 200 statt 186 h Duschwasser unter 40 C bei gleicher Heizwaerme; Haus mit Holz und
#                              Waermepumpe, 4 K kaelter: 9 statt 7 Starts. Dass das Duschwasser warm bleibt, sichern seit V160 WW_NETZ_STRENG und seit V161 WW_LAUF, nicht der volle Puffer. Die 7 K des
#                              Referenzstandorts sind sein Fuehlerabstand. Hoert die Waermepumpe selbst frueher auf, sieht es der naechste Plan am Verdichter.
_START_RUECKLAUF_K = 2.4     # Abstand Startschranke -> Ruecklauf am Referenzstandort (40,7 zu 38,3)


# OHNE_RAUM_V1 (V156): an einem Standort ohne jeden Raumfuehler sieht niemand das Haus auskuehlen. Der Puffer darf so lange unter seiner Untergrenze bleiben, bis ein Haus
# mit OHNE_RAUM_TAU_H um OHNE_RAUM_K kaelter waere (mittlere Aussentemperatur der naechsten 24 h; 5 C: 3,75 h), mindestens holz_luecke_h, hoechstens holz_bruecke_max_h. Fest 2 h
# zuendeten das Holz drei Stunden vor der Sonne, und die Waermepumpe kam an zwei Sonnentagen nicht dran (Nachmessung 22.12.). Gesetzt, nicht gemessen.
OHNE_RAUM_K = 1.5
OHNE_RAUM_TAU_H = 45.0


# VORLAUF_FREMD_V1 (V157): die Untergrenze des Puffers (ab wann bekommt das Haus nicht mehr genug Waerme) rechnete an jedem Standort mit der Heizkurve, der Schichtung und
# der Obergrenze des Referenzstandorts (25/35 C). Braucht ein Haus 40 C Vorlauf und der Puffer hat 38 C, stand er im Plan voller Waerme, die niemand entnehmen kann: die Waermepumpe
# stand bei -6 C fuenf Stunden, der Raum fiel auf 19 C (Kreis 22.12.). Ein fremdes Haus nennt seinen Vorlauf bei -10 C (Kennwert vorlauf_frost_c am Platz haus: Fussboden rund 35, grosse oder
# neue Heizkoerper 45, alte 55); ohne Angabe VORLAUF_FROST_C, hoechstens Ladeziel - 5 K (waermer macht die Waermepumpe den Puffer oben nicht). Bei +10 C sind es noch VORLAUF_P10 der Spanne ueber 20 C (Heizkoerper-
# Exponent 1,3: 0,43; Fussboden 1,1: 0,37). Die Schichtung (oben - Mittel) ist gesetzt: 3 K, halbe Spreizung eines Heizkreises; der Referenz-Puffer schichtet bis 7,6 K.
VORLAUF_FROST_C = 45.0
VORLAUF_P10 = 0.4
VORLAUF_SCHICHT = ((0.0, 0.0), (10.0, 3.0))   # (kWh am Referenz-Puffer, K)
OHNE_RAUM_NETZ_H = 0.5       # darf die Waermepumpe Netzstrom nehmen, muss ein Haus ohne Raumfuehler nicht auf die Sonne warten: hoechstens so lange unter der Grenze


def vorlauf_fremd(E):
    """VORLAUF_FREMD_V1 -> E['vorlauf_frost_c'] (C bei -10 C aussen) und seine Quelle; nur an einem Standort mit Puffer ohne die Regler des Referenzstandorts oder mit der Angabe und ohne eigene Heizkurve in HA, sonst E unveraendert. Wirft nie."""
    v = _VT_ANLAGE.angabe('haus', 'vorlauf_frost_c')
    if not unten_netto(E) and (v is None or KURVE_P_EID[0] is not None or not hat_platz('puffer')): return E   # VORLAUF_ANGABE_V1 (24.12.2026): Holz und Puffer ohne Waermepumpe, ohne Liter und ohne Hoechsttemperatur rechneten trotz der Angabe mit der Kurve des Referenzstandorts (25/35 C). Wer seine eigene Heizkurve in HA nennt (der Referenzstandort), behaelt sie
    if not unten_netto(E): E['puffer_max_kwh'] = max(0.0, PUFFER_MAX_C - P['holz_t_bezug_c']) * P['holz_kwh_je_k']   # dann laedt Holz auch so weit wie an jedem fremden Puffer (PUFFER_LITER_V1): sonst liegt die Grenze ab 60 C Vorlauf ueber der Decke, keine Ladung passt mehr hinein, und der Ruf nach Holz bleibt aus (Gegenleser)
    E['vorlauf_quelle'] = 'Angabe' if v is not None else 'Vorgabe'
    if v is None:
        v = VORLAUF_FROST_C
        if E.get('start_fremd') and E.get('ziel_c') is not None: v = max(25.0, min(v, E['ziel_c'] - 5.0))
        if KURVE_P_EID[0] is None and sum(E.get('wf_bedarf') or ()) > 0: E.setdefault('ohne_vorlage', []).append('Vorlauf %.0f \u00b0C bei Frost' % v)
    E['vorlauf_frost_c'] = v
    return E


# LADEZIEL_VORLAUF_V1 (V166, 23.12.2026): ohne Angabe ziel_c galt an jedem Haus 50 C. Mit alten Heizkoerpern (55 C bei Frost) plante der Verteiler damit einen Puffer, der dem Haus nie reicht (gemessen:
# 4,8 h zu kuehl in zwei Tagen). Braucht das Haus mehr, liegt das Ladeziel jetzt LADEZIEL_UEBER_K ueber dem angegebenen Vorlauf bei Frost, hoechstens LADEZIEL_MAX_C: dieselben 5 K, mit denen
# vorlauf_fremd den Vorlauf aus dem Ladeziel schaetzt. Weniger als 50 C nimmt der Plan nie von selbst an (gemessen): Laedt die Waermepumpe an der Fussbodenheizung in Wahrheit bis 50, verschenkte ein Haus
# ohne Netzstrom fuer sie zwei Drittel ihrer Sonnenwaerme und heizte mit Holz; laedt sie nur bis 40, kostet die hoehere Annahme es nichts. Umgekehrt kostet sie ein
# Haus mit 55 C Vorlauf, dessen Regler auf 50 steht, bei 0 bis 4 C Aussentemperatur 2 bis 9 % (gemessen), darum bittet die Einrichtung um die Zahl. Die Annahme bleibt unter der Hoechsttemperatur des
# Puffers (max_c), aber auch dann nie unter 50 C: max_c nennt, wie weit Holz und Heizstab laden, und die zu hohe Annahme kostet nichts, die zu tiefe viel (oben). Fuers Duschwasser und fuer die Leistungszahl gilt weiter 50 C (E['ziel_sicher_c']): Steht ihr Regler auf 50, verlangte der Plan oben sonst Waerme, die sie nie macht, und gab sie im
# Sommer fast dauernd frei (gemessen: 39 statt 3 h in zwei Tagen).
LADEZIEL_VORLAUF = True      # Rueckweg: LADEZIEL_VORLAUF = False -- immer 50 C wie V165
LADEZIEL_UEBER_K = 5.0
LADEZIEL_MAX_C = 60.0


def ladeziel_vorgabe():
    """LADEZIEL_VORLAUF_V1 -> Ladeziel der Waermepumpe im Puffer (C) an einem Haus, das keines nennt. Wirft nie."""
    v = _VT_ANLAGE.angabe('haus', 'vorlauf_frost_c') if LADEZIEL_VORLAUF else None
    if v is None: return _WP_ZIEL_VORGABE_C
    mx = _VT_ANLAGE.angabe('puffer', 'max_c')
    return max(_WP_ZIEL_VORGABE_C, min(LADEZIEL_MAX_C, v + LADEZIEL_UEBER_K, LADEZIEL_MAX_C if mx is None else mx))


def ladeziel_lesen(ha, E):
    """LADEZIEL_VORLAUF_V1 -> E['ziel_c'] (Angabe > Regler > ladeziel_vorgabe) und E['ziel_sicher_c']: so warm macht sie den Puffer sicher (eine Annahme zaehlt hier nur bis 50 C)."""
    v = ladeziel_vorgabe(); n = len(E.get('ohne_vorlage') or ())
    E['ziel_c'] = regler_lesen(ha, E, 'regler.wp_puffer_ziel_temp', 'wp_puffer_ziel_temp', 'wp', v, 'Ladeziel der W\u00e4rmepumpe %.0f \u00b0C' % v)
    E['ziel_sicher_c'] = min(E['ziel_c'], _WP_ZIEL_VORGABE_C) if len(E.get('ohne_vorlage') or ()) > n else E['ziel_c']


def kurve_fremd(E, kv):
    """VORLAUF_FREMD_V1: die Heizkurve des fremden Hauses in kv: Angabe > Kurvenpunkte aus HA > Vorgabe; ohne den Regler des Referenzstandorts kein Schieber."""
    if str(kv.get('s_quelle', 'Code')).startswith('Code'): kv['s'] = 0.0; kv['s_quelle'] = 'ohne Schieber'
    kv['tab'] = VORLAUF_SCHICHT
    if kv.get('quelle') == 'HA' and E.get('vorlauf_quelle') != 'Angabe': return
    v = E['vorlauf_frost_c']; kv['pm10'] = v; kv['p10'] = 20.0 + VORLAUF_P10 * (v - 20.0); kv['vmax'] = v + 10.0
    kv['quelle'] = E['vorlauf_quelle'] if E['vorlauf_quelle'] == 'Angabe' or KURVE_P_EID[0] is None else 'Rueckfall'   # KURVE_TOT_V1: eine zugeordnete, tote Kurve ist kein OK, die Zeile nennt sie


LADEZIEL_KNAPP = True   # LADEZIEL_KNAPP_V1 (V166, 24.12.2026): liegt das Ladeziel nur wenig ueber dem noetigen Vorlauf (oder darunter), passt zwischen Grenze und Decke kein Lauf von der Mindestlaufzeit.
#                         Der Plan senkte dafuer die Grenze, hielt die Waermepumpe an der Decke an und liess das Haus auskuehlen, obwohl sie es ohne die App warm gehalten haette (gerechnetes Haus, 500 l,
#                         -4 bis 4 C, Heizkurve am Geraet: nach einem Tag 19,1 statt 20,9 C). Jetzt hebt er die Decke, bis der Lauf einen Durchgang ueber den Vorlauf der kaeltesten Stunde hinaus laden
#                         kann, hoechstens um zwei Durchgaenge und nie ueber die Hoechsttemperatur des Puffers. Wie warm der Puffer wirklich wird, bestimmt ihr eigener Regler. Rueckweg: False
LADEZIEL_LUFT_K = 1.5 * STOPP_FREMD_K   # so weit soll das Ladeziel ueber dem Vorlauf liegen: die Decke liegt einen halben Durchgang unter dem Ladeziel, darunter bleibt ein ganzer
LADEZIEL_LAUF = True      # LADEZIEL_LAUF_V1 (V167): ... oder mehr, wenn schon ein Mindestlauf den Puffer weiter hebt (starke Waermepumpe, kleiner Puffer). Sonst begann der Lauf erst, wenn der Puffer weit
#                         unter dem Vorlauf war (13 kW an 500 l, -8 C: nach zwei Tagen 0,4 K kaelter als ohne die App). Rueckweg False
LADEZIEL_HALT = True      # LADEZIEL_HALT_V1 (V168): der Hub fuer den Mindestlauf gibt dem Lauf nur Platz fuer den Beginn. Ist der GEMESSENE Puffer am Ladeziel, endet der Lauf nach dem Mindestlauf. Vorher
#                         liess ihn jeder neue Plan weiterlaufen, bis zu einer Waerme, die ihr Regler nie macht: 300 l, Ladeziel 48 C, 13,75 h am Stueck bei 48 C oben wie unten. Rueckweg False
LADEZIEL_HALT_K = 1.0     # so viel unter dem Ladeziel gilt der gemessene Puffer als voll (im Mittel ueber die Hoehe)


def grenze_fremd(E, knapp=True):
    """VORLAUF_FREMD_V1: die Untergrenze darf bis an die Decke der Waermepumpe heran, soweit ein Lauf von der Mindestlaufzeit noch hineinpasst; der Platz, ab dem ein Lauf lohnt, macht dafuer Platz
    (P raum_min_kwh, nur kleiner). LADEZIEL_KNAPP_V1: mit Netz nach Preis macht zuerst die Decke Platz (E stopp_kwh und satt_unten_c), knapp=False: nicht (holz_fuers_wasser). Ohne Waermepumpe
    gilt die Hoechsttemperatur des Puffers.
    Wirft nie."""
    E['grenze_max_kwh'] = E['halt_platz_kwh'] = None
    if not E.get('start_fremd'):
        P['holz_max_kwh'] = max(P['holz_max_kwh'], E.get('puffer_max_kwh') or 0.0); return
    try:
        p_ = paar(E, 'plan'); d_ = p_['decke_kwh']; P['holz_max_kwh'] = d_; r_ = P['raum_min_kwh']
        q_ = max([0.0] + [b_ + s_ for b_, s_ in zip(E.get('wf_bedarf') or (), E.get('wf_steh') or ())]) * DT_H   # so viel geht in einem Viertel hinaus: die Waermepumpe darf starten, kurz bevor die Grenze erreicht ist
        t_, _ = holz_t_aussen(E)
        if LADEZIEL_KNAPP and knapp and t_ is not None and wp_darf_netz(E) and not wp_heizt_selbst(E):   # LADEZIEL_KNAPP_V1
            v_ = E['kurve']; f_ = min(VORLAUF_FROST_C, E['ziel_c'])   # Vorlauf nicht angegeben: vorlauf_fremd schaetzt ihn 5 K unter dem Ladeziel. Hier zaehlt der unguenstigere Fall, dass es bei Frost gerade reicht
            if E.get('vorlauf_quelle') != 'Angabe' and v_.get('quelle') != 'HA' and v_['pm10'] < f_: v_ = dict(v_, pm10=f_, p10=20.0 + VORLAUF_P10 * (f_ - 20.0), vmax=f_ + 10.0)
            vl_ = holz_vl2_c(v_, min(t_), v_['s']); lu_ = LADEZIEL_LUFT_K; hub_ = lambda l_: P['holz_kwh_je_k'] * min(2.0 * STOPP_FREMD_K, vl_ + l_ - E['ziel_c'])
            if LADEZIEL_LAUF and not E.get('ww_aus_puffer') and not E.get('kombi_zapf_h'):   # haengt das Duschwasser am Puffer, bleibt es bei 7,5 K: sonst hielte der Plan auch das fuer warm genug
                lu_ = max(lu_, 0.5 * STOPP_FREMD_K + (p_['min_lauf_viertel'] * p_['pth_kw'] * DT_H + q_) / P['holz_kwh_je_k'])   # so weit hebt ihn ein Mindestlauf; q_: sie startet ein Viertel vor der Grenze
            k_ = hub_(lu_)
            if E.get('puffer_max_kwh') is not None: k_ = min(k_, E['puffer_max_kwh'] - d_)
            if k_ > 0.0:   # KNAPP_HOLZ_V1 (V167): auch neben einem Holzkessel, wenn mehr als ein Durchgang zum Vorlauf fehlt. Bis V166 blieb dort die tiefe Grenze, damit der Plan Holz ruft: die Waermepumpe stand dann den ganzen Tag (Ladeziel 38 C, noetig 43 C: nach 24 h 14,8 statt 16,5 C ohne die App). Holz fuers Duschwasser ruft holz_fuers_wasser; offen: an Puffern bis 300 l ruft er fuers Haus seltener Holz
                E['decke_warm_kwh'] = d_; E['ziel_mehr_k'] = k_ / P['holz_kwh_je_k']; E['satt_unten_c'] = unten_grenzen(E)[0] + E['ziel_mehr_k']; E['stopp_kwh'] = d_ = P['holz_max_kwh'] = d_ + k_   # der Lauf endet unten um dasselbe spaeter; die Seite zeigt den Puffer weiter am Ladeziel als voll
                h_ = k_ - max((0.5 * STOPP_FREMD_K - LADEZIEL_HALT_K) * P['holz_kwh_je_k'], hub_(LADEZIEL_LUFT_K))   # LADEZIEL_HALT_V1: die Decke liegt einen halben Durchgang unter dem Ladeziel
                if LADEZIEL_HALT and h_ > 0.0: E['halt_platz_kwh'] = h_   # so viel Platz ist bis zur gehobenen Decke noch, wenn der Puffer am Ladeziel ist
                E['decke_quelle'] = '%s, im Plan bis %.0f kWh, damit ein Lauf Platz hat' % (E.get('decke_quelle'), d_)
        if t_ is not None:
            g_ = holz_grenze2_kwh(E, min(t_), E['kurve']['s'])
            r_ = max(min(r_, p_['min_lauf_viertel'] * p_['pth_kw'] * DT_H), min(r_, d_ - g_ - q_))
        P['raum_min_kwh'] = r_; E['grenze_max_kwh'] = max(0.0, d_ - r_ - q_)
    except Exception as e_:
        E['grenze_max_kwh'] = P['decke_kwh_fallback'] - P['raum_min_kwh']; E['kurve']['zeile'] = ('RUECKFALL Grenze: %s' % e_)[:119]


def wp_heizt_selbst(E):
    """SELBST_HEIZT_V1 (V166): mit Ziel grundbedarf heizt die Waermepumpe nach ihrem eigenen Regler, auch aus dem Netz. Der Plan rechnete bis V165 wie mit 'nie': er sagte 'steht', waehrend sie lief,
    rief Holz, das niemand brauchte, und der Akku-Plan kannte ihren Verbrauch nicht. Jetzt steht ihr Lauf dort, wo ihr Regler ihn beginnt: sobald der Puffer die Waerme fuers Haus nicht mehr hat
    (netz_block, der spaeteste Beginn). Die Absicht bleibt dort 'normal', angehoben wird nur aus dem Ueberschuss. -> True an einem fremden Haus mit grundbedarf. Rein."""
    return SELBST_HEIZT and bool(E.get('start_fremd')) and ziel_netz_fuer_wp() == 'grundbedarf' and not (E.get('wp_gesperrt') or E.get('wp_angehalten'))


def wp_darf_netz(E):
    """Darf die Waermepumpe an einem fremden Haus jetzt Netzstrom nehmen (Ziel nach_preis oder grundbedarf, nicht gesperrt, nicht angehalten)? Rein."""
    return bool(E.get('start_fremd')) and (ziel_netz_fuer_wp() == 'nach_preis' or wp_heizt_selbst(E)) and not (E.get('wp_gesperrt') or E.get('wp_angehalten'))


def ohne_raum_k(E):
    """HAUS_WUNSCH_V1 -> so viel darf ein Haus ohne Raumfuehler auskuehlen: von der Wunschtemperatur bis zur unteren Grenze, sonst OHNE_RAUM_K. Rein."""
    w = E.get('haus_wunsch')
    return w['normal'] - w['min'] if w else OHNE_RAUM_K


def ohne_raum_h(E):
    """OHNE_RAUM_V1 -> Stunden (in Vierteln), die ein Haus ohne Raumfuehler ohne Waerme auskommt; ohne Aussentemperatur holz_luecke_h. Rein."""
    if wp_darf_netz(E): return OHNE_RAUM_NETZ_H   # VORLAUF_FREMD_V1 (V157)
    t_, _ = holz_t_aussen(E); h_ = P['holz_luecke_h']
    if t_ is not None: h_ = max(h_, min(stell(E, 'holz_bruecke_max_h'), ohne_raum_k(E) * OHNE_RAUM_TAU_H / max(5.0, haus_ziel_c(E) - sum(t_[:24]) / 24.0)))
    return math.floor(h_ / DT_H + 1e-9) * DT_H


FUEHLER_HOCH_K = {'oben': 4.0, 'mitte': 2.0}   # EIN_FUEHLER_V1 (V163): fehlt dem Puffer der untere Fuehler, liest der Plan den naechsthoeheren als 'unten'. Dort ist es beim Laden schon warm, wenn unten noch der kalte Ruecklauf steht: der Lauf
#                              endete 5 K unter dem Ladeziel bei halb vollem Puffer. Oben zaehlt 1 K unter dem Ladeziel, in der Mitte 3 K. Gerechnet an 20 kalten Haeusern (48 h), nicht gemessen; hoert die Waermepumpe selbst frueher auf, sieht es der naechste Plan


def wp_fuehler_lage():
    """EIN_FUEHLER_V1 (V163): in welcher Hoehe sitzt der Fuehler, den der Plan als 'Puffer unten' liest? 'mitte' oder 'oben', wenn dem Haus die Fuehler darunter fehlen (Ersatz-Rolle),
    sonst 'unten' (auch ein eigener Fuehler der Waermepumpe). Wirft nie."""
    try:
        w = ent('wp.puffer_c'); z = _VT_ANLAGE.standort().get('zuordnung') or {}
        return next((k for k in ('unten', 'mitte', 'oben') if z.get('puffer.%s_c' % k) == w), 'unten')
    except Exception: return 'unten'


def start_fremd_setzen(E):
    """START_FREMD_V1: der Abstand der Startschranke und der Ruecklauf im Plan fuer ein Haus ohne die Messungen des Referenzstandorts (P, von den Code-Werten)."""
    P['stopp_unten_k'] = STOPP_FREMD_K - FUEHLER_HOCH_K.get(wp_fuehler_lage(), 0.0)   # EIN_FUEHLER_V1
    P['start_unten_k'] = P['stopp_unten_k'] + START_FREMD_K
    P['rl_c'] = min(_P_CODE['rl_c'], unten_grenzen(E)[1] - _START_RUECKLAUF_K)


WP_STUFENLOS = True   # WP_STUFENLOS_V1 (V163): gibt die App der Waermepumpe ihre Leistung vor (Griff leistung), plant der Verteiler sie mit so viel Leistung, wie die Sonne traegt. Rueckweg: False (volle Aufnahme wie V161)
WP_MIN_ANTEIL = 0.3   # WP_STUFENLOS_V1: ohne Angabe aufnahme_min_kw so weit herunter (gemessene Geraete: 17 bis 42 % der groessten Leistung)


def wp_min_anteil(e):
    """WP_STUFENLOS_V1 (V163): kleinste / volle Aufnahme der Waermepumpe e (waerme_liste), 1.0 = nicht stufenlos. Nur, wo die App ihr die Leistung vorgibt
    (Griff leistung, basis/anlage.py wp_leistung): sonst liefe sie mit ihrer eigenen Leistung, und der Plan rechnete mit einer, die es nicht gibt."""
    if not WP_STUFENLOS or e is None or not getattr(_VT_ANLAGE, 'wp_leistung', lambda: False)():
        return 1.0
    v_ = e.get('aufnahme_kw') or (_P_CODE['wp_pel_a_w'] + _P_CODE['wp_pel_b_w_k'] * 35.0) / 1000.0
    return min(1.0, max(0.1, e['aufnahme_min_kw'] / v_)) if e.get('aufnahme_min_kw') else WP_MIN_ANTEIL


def wp_angabe(E, er):
    """WP_ANGABE_V1 (V156): die Groesse der Waermepumpe am Puffer aus der Angabe aufnahme_kw (elektrisch im Lauf): die Gerade des Referenzstandorts
    P_el = a + b x T im selben Verhaeltnis (Bezug 35 C unten, 2,06 kW). E['wp_groesse'] traegt das Verhaeltnis fuer die Waerme-Decke (lese_pth_max). Ohne
    Angabe nichts."""
    e = next((x for x in er if x['platz'] == 'waermepumpe'), None)
    if wp_min_anteil(e) < 1.0: E['wp_min_anteil'] = wp_min_anteil(e)   # WP_STUFENLOS_V1 (V163)
    if e is None or 'aufnahme_kw' not in e:
        return E
    g_ = e['aufnahme_kw'] * 1000.0 / (_P_CODE['wp_pel_a_w'] + _P_CODE['wp_pel_b_w_k'] * 35.0)
    P['wp_pel_a_w'] = _P_CODE['wp_pel_a_w'] * g_; P['wp_pel_b_w_k'] = _P_CODE['wp_pel_b_w_k'] * g_
    E['wp_groesse'] = g_
    return E


WP_LUFT_BEZUG_C = 4.0   # bei dieser Aussentemperatur hat eine Luft-Waermepumpe etwa ihre mittlere Leistungszahl (nach Waerme gewichtet, Heizperiode in Deutschland). Gesetzt, nicht gemessen


def guetegrad_angabe(er, ziel_c):
    """WP_ANGABE_V1: die Angabe cop (mittlere Leistungszahl) -> Guetegrad der Form von wp_cop, Bezug = Mitte eines Laufs (Ziel - 13 K unten, + Vorlauf-Abstand),
    Quelle P['wp_sole_c'], an einer Luft-Waermepumpe WP_LUFT_BEZUG_C (die Leistungszahl ist ein Jahresmittel); None ohne Angabe."""
    e = next((x for x in er if x['platz'] == 'waermepumpe'), None)
    if e is None or 'cop' not in e:
        return None
    tv_ = ziel_c - 13.0 + P['wp_vorlauf_ueber_isg_k']
    try: tq_ = WP_LUFT_BEZUG_C if (_VT_ANLAGE.standort().get('ziele') or {}).get('wp_quelle') == 'luft' else P['wp_sole_c']   # QUELLE_LUFT (V157)
    except Exception: tq_ = P['wp_sole_c']
    return min(P['guete_hi'], max(P['guete_lo'], e['cop'] * max(1.0, tv_ - tq_) / (tv_ + 273.15)))


HOLZ_LADUNG_KLEIN = 6; HOLZ_KLEIN_L = 1500.0   # HOLZ_LADUNG_KLEIN_V1: so viele Ladungen in 48 h plant ein Haus mit weniger Litern (Kennwert ladung_max geht vor)
PUFFER_SIEDE_C = 95.0   # heisser wird kein Puffer
PUFFER_MAX_C = 80.0   # PUFFER_LITER_V1: Vorgabe der Hoechsttemperatur durch Holz und Heizstab (Angabe max_c am Puffer)


def letzt_merken(pfad=None):
    """EINGANG_LETZT_V1: die frisch gelesenen Werte dieses Laufs atomar in die Datei; ersetzte behalten ihren alten Stand (die Frist zaehlt
    ab dem echten Lesen). Nur ein scharfer Lauf ruft das (main, --apply). -> True/False, wirft nie."""
    try:
        if not _LETZT['neu']:
            return False
        p = pfad or letzt_pfad()
        z = _LETZT['alt'] if _LETZT['alt'] is not None else letzt_laden()
        z = dict(z); z.update(_LETZT['neu'])
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = '%s.neu%d' % (p, os.getpid())   # eigener Name je Prozess: zwei Laeufe zugleich mischen nie eine Datei
        with open(tmp, 'w') as fh:
            json.dump(z, fh, sort_keys=True)
        os.replace(tmp, p)
        return True
    except Exception:
        return False

# ---------------- TEIL_FEHLT_V1 (V170, 24.12.2026, Entwurf E3) ----------------
# Ein Programmfehler in einem Nebenteil (Sterne, Wochenblick, Halten, Texte) kostete den ganzen Plan: 231 bis 275 der gerufenen Funktionen nahmen ihn mit, obwohl ihre Teile fast alle
# 'wirft nie' heissen. Jetzt faengt teil() ihn ab: der harmlose Ersatz, der Name in teile_fehl (Plan, Sensor, Waechter), die Spur ins Protokoll. Haengt ein Stellweg daran, bekommt genau er
# FEHLER in der Absicht, und der Treiber stellt den Normalzustand. NIE fehlt der Schluessel: dann stellte der Treiber gar nicht, und die alte Vorgabe bliebe stehen.
# Ohne Ersatz bleiben die Teile, die Hausregeln tragen (Eingaenge, Preise, Urlaub, Raum, Anschluss, plane, pruefe): dort ist kein Plan der harmlose Zustand.
TEIL_FEHLT = True   # Rueckweg: sed -i 's/^TEIL_FEHLT = True/TEIL_FEHLT = False/' verteiler_teile/v170/vt_01_basis.py
_TEILE = {   # Name -> (Stellwege, die dann im Normalzustand sind; was der Mensch liest: 'Der Plan rechnet ohne ...')
    'ansage': ((), 'die Ansage fuer den Ofen'), 'holz_kam': ((), 'die Ansage fuer den Ofen'),
    'ohne_app': ((), 'den Vergleich mit einem Thermostaten'), 'lade_gemessen': ((), 'die gemessene Ladeleistung des Hausakkus'), 'gem_auto': (('evcc_rahmen',), 'das Vorladen des Autos'), 'gem_geraete': ((), 'den gemeinsamen Start der Haushaltsgeraete'),
    'gem_fahrplan': ((), 'das Merken der gemeinsam gew\u00e4hlten Warmwasserl\u00e4ufe'), 'gem_waerme': ((), 'die gemeinsame Rechnung der Waerme'), 'gem_strom': ((), 'die gemeinsame Rechnung der Akkus'), 'halten': (('hausakku',), 'das Halten und Nachladen des Hausakkus'),
    'direkt_anhebung': (('sg_ready',), 'die Anhebung der Waermepumpe'), 'z4_deckel': (('ladeziel',), 'das Ladeziel des Hausakkus'), 'z4b_felder': (('hausakku',), 'die Vorgabe fuer den Hausakku'),
    'z5_felder': (('d2', 'auto', 'evcc_rahmen'), 'die Vorgabe fuer Auto und Zusatzakku'), 'basis_auto': ((), 'den Vorschlag fuer die Heizkurve'),
    'hausakku': (('hausakku',), 'die Vorgabe fuer den Hausakku'), 'ladeziel': (('ladeziel',), 'das Ladeziel des Hausakkus'), 'd2': (('d2',), 'die Vorgabe fuer den Zusatzakku'),
    'sg_ready': (('sg_ready',), 'die Vorgabe fuer die Waermepumpe'), 'heizkurve': (('heizkurve',), 'die Vorgabe fuer die Heizkurve'),
    'evcc_rahmen': (('evcc_rahmen',), 'den Rahmen fuer evcc'), 'geraete_vorgabe': ((), 'die Vorgaben fuer die Geraete'),
    'haus_anzeige': ((), 'die bereinigte Anzeige'), 'abweichung': ((), 'den Vergleich mit dem vorigen Plan'), 'geraete': ((), 'die Hinweise zu den Haushaltsgeraeten'), 'sterne': ((), 'die Sterne der Geraete'),
    'weitblick': ((), 'den Blick auf die Woche'), 'texte': ((), 'einen Teil der Anzeige'), 'geplant': ((), 'die Geraete im Zeitplan'), 'mitschnitt': ((), 'den Mitschnitt'), 'merken': ((), 'die gemerkten Werte'),
    'wasser_karte': ((), 'die Karte zum Warmwasser'), 'legio_offen': ((), 'die Meldung zum Lauf gegen Legionellen'),
    'waermeplan': ((), 'den neuen Waermeplaner, es gilt der bisherige Weg'), 'waermeplaner': ((), 'das Merken dessen, was der Waermeplan gelernt hat'),
    'prognose': ((), 'das Ablegen der Prognose')}
_TEILE_FEHL = {}   # Name -> Grund, je Lauf (main leert es)
_TEILE_ZETTEL = {}   # was teile_fehl.json am Anfang des Laufs sagte


def teil(name, rechne, ersatz=None):
    """TEIL_FEHLT_V1: rechne() oder bei einer Ausnahme der Ersatz (Wert, oder eine Funktion ohne Argument); name muss in _TEILE stehen."""
    if name not in _TEILE: raise KeyError('TEIL_FEHLT_V1: %s steht nicht in _TEILE' % name)
    if not TEIL_FEHLT: return rechne()
    try:
        return rechne()
    except Exception as e:
        import traceback
        _TEILE_FEHL[name] = ('%s: %s' % (type(e).__name__, e))[:120]
        print('FEHLER Teil %s, der Plan rechnet ohne: %s' % (name, traceback.format_exc()[-1500:]), file=sys.stderr)
        return ersatz() if callable(ersatz) else ersatz


def teil_plan(name, rechne, E, out, ersatz=lambda o: o):
    """TEIL_FEHLT_V1: ein Schritt, der den Plan verbessert: rechne(E, out) -> Plan. Scheitert er, sind E und der Plan wieder wie davor (eine halbe Aenderung bleibt nie stehen)."""
    if not TEIL_FEHLT: return rechne(E, out)
    E0 = dict(E); o0 = {k: {x: list(v) if isinstance(v, list) else v for x, v in w.items()} if k == 'R' else dict(w) if isinstance(w, dict) else list(w) if isinstance(w, list) else w for k, w in out.items()}
    def zurueck():
        E.clear(); E.update(E0); return ersatz(o0)
    return teil(name, lambda: rechne(E, out), zurueck)


def teile_fehl_liste(jetzt, outdir, schreiben):
    """TEIL_FEHLT_V1: -> [{teil, seit, text, stellwege}] fuer Plan und Sensor, leer ohne Fehler. seit = der erste Lauf in Folge; was erst nach dem Schreiben des Plans scheiterte (Merken, Prognose),
    nennt der naechste Lauf. Merkzettel teile_fehl.json, bis 40 min nach dem letzten Fehler. Wirft nie."""
    try:
        p = os.path.join(outdir, 'teile_fehl.json'); alt = {}; _TEILE_ZETTEL.clear()
        try:
            if not _TEILE_FEHL and not os.path.exists(p): return []
            with open(p) as fh: alt = {k: v for k, v in json.load(fh).items() if k in _TEILE and 0 <= jetzt.timestamp() - float(v['um']) <= 40 * 60}   # zwei Laeufe und Luft
        except Exception: alt = {}
        _TEILE_ZETTEL.update(alt)
        r = {k: {'seit': (alt.get(k) or {}).get('seit') or iso(jetzt), 'um': jetzt.timestamp()} for k in _TEILE_FEHL}
        z = dict({k: {'seit': v['seit'], 'um': v['um']} for k, v in alt.items()}, **r)   # ein guter Lauf dazwischen loescht den Beginn nicht: wer jedes zweite Mal scheitert, soll auffallen
        L = [{'teil': k, 'seit': v['seit'], 'text': _TEILE[k][1], 'stellwege': list(_TEILE[k][0])} for k, v in sorted(dict({k: v for k, v in alt.items() if v.get('spaet')}, **r).items())]
        if schreiben:
            if z:
                with open(p + '.neu', 'w') as fh: json.dump(z, fh)
                os.replace(p + '.neu', p)
            elif os.path.exists(p): os.remove(p)
        return L
    except Exception:
        return [{'teil': k, 'seit': iso(jetzt), 'text': _TEILE[k][1], 'stellwege': list(_TEILE[k][0])} for k in sorted(_TEILE_FEHL)]


def teile_fehl_spaet(vorher, jetzt, outdir):
    """TEIL_FEHLT_V1: was nach dem Schreiben des Plans scheiterte, auf den Merkzettel des naechsten Laufs. Wirft nie."""
    neu = [k for k in _TEILE_FEHL if k not in vorher]
    if not neu: return
    try:
        p = os.path.join(outdir, 'teile_fehl.json'); r = {}
        try:
            with open(p) as fh: r = json.load(fh)
        except Exception: pass
        for k in neu: r[k] = {'seit': (r.get(k) or _TEILE_ZETTEL.get(k) or {}).get('seit') or iso(jetzt), 'um': jetzt.timestamp(), 'spaet': True}
        with open(p + '.neu', 'w') as fh: json.dump(r, fh)
        os.replace(p + '.neu', p)
    except Exception:
        pass


# ---------------- HA-Zugriff (nur in echt) ----------------
# AUSSETZER_V1 (V170, 24.12.2026, Entwurf E4): antwortet Home Assistant auf eine Frage kurz nicht (5xx, Zeitablauf), hielt ein fremdes Haus sich fuer den Referenzstandort
# (kein 404 = 'der Helfer ist da, nur gerade tot'): bei sieben Namen kein Plan, bei anderen seine Zahlen; ein eingetragener Urlaub endete fuer einen Lauf. Jetzt fragt das
# Lesetor der App ein zweites Mal und gibt dann den letzten gelesenen Zustand mit seinem Alter (basis/lesetor.py fest(), Kopf X-Lesetor-Letzt = so alt darf er sein).
# Ein Name, den es nur am Referenzstandort gibt, zaehlt an einem fremden Haus ohne jeden letzten Zustand als 'gibt es nicht'. Antwortet HA dreimal in Folge nicht: kein Plan.
_AUSSETZER = True   # Rueckweg: sed -i 's/^_AUSSETZER = True/_AUSSETZER = False/' verteiler_teile/v170/vt_01_basis.py
HA_WEG_TEXT = 'Home Assistant antwortet nicht'
_AUSSETZER_NIE = ('akku.soc', 'd2.soc', 'wp.sg4', 'wp.sg_zustand', 'wp.verdichter')   # nie ein letzter Zustand: Ladestand (20 min sind bis zu 13 Prozentpunkte), Kontakt und Meldung der Waermepumpe
_AUSSETZER_C = {}


def aussetzer_frist_s(eid):
    """AUSSETZER_V1: so alt darf der letzte Zustand dieser eid sein, in Sekunden. Was nur ein Mensch aendert, einen Tag (LETZT_FRIST_REGLER_MIN); Messwerte und Schalter
    20 min (LETZT_FRIST_MIN); Ladestand und Waermepumpen-Kontakt nie (0 = nur die zweite Frage). Wirft nie."""
    if 'nie' not in _AUSSETZER_C:
        nie = set()
        for k_ in _AUSSETZER_NIE:
            try: nie.add(ent(k_))
            except Exception: pass
        try: nie |= {x_ for d_ in _VT_ANLAGE.standort().get('dinge') or [] for f_, x_ in (d_.get('rollen') or {}).items() if f_ == 'soc' and isinstance(x_, str)}
        except Exception: pass
        try: nie |= {k_['entity'] for _i, _p, g_, _f in _gt_geraete() for k_ in ((g_ or {}).get('schalten') or {}).get('kontakte') or [] if isinstance(k_, dict) and isinstance(k_.get('entity'), str)}   # Kontakt eines Geraets oder Ladeschalters: an oder aus zaehlt nur jetzt
        except Exception: pass
        _AUSSETZER_C['nie'] = nie
    if eid in _AUSSETZER_C['nie']: return 0
    return int(60 * (LETZT_FRIST_REGLER_MIN if eid.split('.')[0] in ('input_number', 'input_datetime', 'input_select', 'datetime') else LETZT_FRIST_MIN))


def nur_referenz(eid):
    """AUSSETZER_V1: gibt es diese Entity nur am Referenzstandort, und ist das hier ein anderes Haus (anlage.json ohne_vorlage)? Der Fehlercode EINER Antwort sagt das nie. Wirft nie."""
    if 'ref' not in _AUSSETZER_C:
        try:
            ov_ = ohne_vorlage_eids()
            _AUSSETZER_C['ref'] = ov_ | {v_['eid'] for k_, v_ in _VT_ANLAGE.katalog()['eintraege'].items() if v_.get('gruppe') == 'eigen' and v_.get('eid')
                                         and (k_.startswith(('regler.', 'zaehler.')) or k_ == 'aus.byd_manager_modus')} if ov_ else set()
        except Exception:
            _AUSSETZER_C['ref'] = set()
    return eid in _AUSSETZER_C['ref']


class HA:
    def __init__(self):
        self.url = os.environ.get('HASS_URL', '').rstrip('/')
        self.tok = os.environ.get('HASS_TOKEN', '')
        if not self.url or not self.tok:
            raise RuntimeError('HASS_URL/HASS_TOKEN fehlen -- . ~/.wp_env vergessen?')
        import requests
        self.r = requests
        self.h = {'Authorization': 'Bearer ' + self.tok, 'Content-Type': 'application/json'}
        self.weg = False; self.alter = {}   # AUSSETZER_V1: HA antwortet gar nicht mehr; eid -> Alter in Sekunden, wo das Lesetor den letzten Zustand gab
    def state(self, eid):
        if self.weg: raise RuntimeError('%s: %s' % (eid, HA_WEG_TEXT))   # AUSSETZER_V1: nicht weiter fragen, main bricht ab
        x = self.r.get(self.url + '/api/states/' + eid, headers=dict(self.h, **{'X-Lesetor-Letzt': str(aussetzer_frist_s(eid))}) if _AUSSETZER else self.h, timeout=20)
        if _AUSSETZER and x.headers.get('X-Lesetor-Weg'):
            self.weg = True; raise RuntimeError('%s: %s' % (eid, HA_WEG_TEXT))
        if x.status_code != 200:
            raise RuntimeError('%s: HTTP %s' % (eid, 404 if _AUSSETZER and x.status_code >= 500 and nur_referenz(eid) else x.status_code))
        z = x.json(); a = x.headers.get('X-Lesetor-Alter-S') if _AUSSETZER else None
        if a is not None:   # AUSSETZER_V1: der letzte Zustand, mit seinen eigenen Zeiten; genannt in eingang_ersatz
            if eid not in self.alter: _LETZT['ersatz'].append('%s %.0f min alt' % ((z.get('attributes') or {}).get('friendly_name') or eid, int(a) / 60.0))
            self.alter[eid] = int(a)
        return z
    def post_state(self, eid, state, attrs):
        zu_ = str(os.environ.get('ZUSTAND_URL') or '').strip().rstrip('/')   # ZUSTAND_URL_V1 (V138): das Schreibtor der App, sonst die eigene Adresse
        x = self.r.post((zu_ or self.url) + '/api/states/' + eid, headers=self.h, timeout=20,
                        data=json.dumps({'state': state, 'attributes': attrs}))
        if x.status_code not in (200, 201):
            raise RuntimeError('POST %s: HTTP %s %s' % (eid, x.status_code, x.text[:120]))
        return x.status_code
    def history(self, eid, a, b, frist=30):   # V26: Stufenreihe [(t, state)] -- die Plug-Laeufe der letzten Stunden
        if self.weg: raise RuntimeError('history %s: %s' % (eid, HA_WEG_TEXT))   # AUSSETZER_V1
        z = lambda t: t.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        x = self.r.get(self.url + '/api/history/period/' + z(a), headers=dict(self.h, **{'X-Lesetor-Letzt': '0'}) if _AUSSETZER else self.h, timeout=frist,
                       params={'filter_entity_id': eid, 'end_time': z(b), 'minimal_response': '', 'no_attributes': ''})
        if x.status_code != 200:
            raise RuntimeError('history %s: HTTP %s' % (eid, x.status_code))
        j = x.json()
        return [(max(parse_iso(p['last_changed']), a), p['state']) for p in (j[0] if j else [])]

# ---------------- PREIS_FEST_V1 (V125, 23.11.2026, EW3 T1 'Preis ohne Tibber') ----------------
# EINE Stelle liefert die Viertelpreise heute und morgen: preis_lesen(), vor tibber_lesen(). Zwei Adapter: der Tibber-Weg von V124 (alt = neu) und ein
# fester Tarif aus dem Standort (Kennwert bezug_ct_kwh am Ding am Platz netz, Katalog V22; basis.anlage.kennwert prueft Zahl und Bereich 5..200 ct/kWh --
# ueber den 3, unter denen preis_wert() EUR liest). Rolle preis.tibber zugeordnet: Tibber wie V124 -- ein toter Sensor bleibt Fehler bzw. Zwischenspeicher,
# ein Kennwert daneben gilt nicht (tot ist nie 'fehlt'). Rolle NICHT zugeordnet (RolleFehlt) und Kennwert da: heute und morgen je mit den Vierteln ihres
# Kalendertags (92/96/100, viertel_des_tags), Abruf jetzt, tib_status 'FESTER TARIF x ct/kWh (Angabe des Standorts)'; derselbe Text steht im Plan-Status
# (E['tarif_fest'] -> dinge_hinweis, derselbe Weg wie 'ohne Vorlage'); tib_quelle 'FEST' -- main merkt nur 'HA', der Zwischenspeicher wird weder gelesen
# noch geschrieben. Beides fehlt: Fehler (kein Plan, Status FEHLER), nie ein stiller Rueckfall -- auch nicht auf einen alten Zwischenspeicher.
# Einspeisung: fehlt der Helfer regler.einspeiseverguetung (HTTP 404), gilt der Kennwert einspeisung_ct_kwh am Platz netz (ct -> EUR), die Quelle sagt es;
# tot (unavailable, unlesbar, ausserhalb 0..0,5) bleibt der Kopfwert wie V124. Referenzstandort (Rolle und Helfer da, keine Kennwerte) rechnet gleich, E bleibt gleich.
# Kein Schalter; keine Konstante in GROSS ohne Unterstrich (der Eingangs-Mitschnitt nimmt sie als Schalter). Rueckweg: ein --zurueck e0112a.
_PREIS_FEST_KW = 'bezug_ct_kwh'               # PREIS_FEST_V1: Kennwert am Platz netz (Katalog V22)
_PREIS_FEST_EINSP_KW = 'einspeisung_ct_kwh'   # PREIS_FEST_V1: Kennwert am Platz netz, gilt nur, wenn der Helfer fehlt


def _preis_rolle_da():
    """PREIS_FEST_V1: ist die Rolle preis.tibber an diesem Standort zugeordnet? RolleFehlt -> False; jeder andere Fehler (Entwurf, kaputter Standort) wirft."""
    try:
        ent('preis.tibber')
    except _VT_ANLAGE.RolleFehlt:
        return False
    return True


def tarif_fest_listen(ct, jetzt):
    """PREIS_FEST_V1: der feste Tarif in der Form der Tibber-Attribute -- heute_viertel und morgen_viertel je mit den Vierteln ihres Kalendertags
    (92/96/100), jeder Eintrag die Zahl in ct/kWh, viertel_abruf = jetzt (der Tag kommt daraus wie bei Tibber), viertel_status der Text."""
    h = jetzt.astimezone(TZ).date()
    return {'heute_viertel': [float(ct)] * len(viertel_des_tags(h)), 'morgen_viertel': [float(ct)] * len(viertel_des_tags(h + dt.timedelta(days=1))),
            'viertel_status': 'FESTER TARIF %g ct/kWh (Angabe des Standorts)' % ct, 'viertel_abruf': jetzt.isoformat(timespec='seconds')}


_VT_PQ = []


def preis_fenster(zonen, t):
    """ZONEN_V1 (V163): Zu- oder Abschlag (ct/kWh) der Fenster 'Preis nach Uhrzeit' im Viertel t (basis/preis_quelle.py, ohne Kopie der Regel). Wirft nie: unlesbar -> 0."""
    try:
        if not _VT_PQ:
            sp_ = _vt_ilu.spec_from_file_location('vt_preis_quelle', os.path.join(os.path.dirname(os.path.dirname(_VT_ANLAGE_PY)), 'basis', 'preis_quelle.py'))
            pq_ = _vt_ilu.module_from_spec(sp_); sp_.loader.exec_module(pq_); _VT_PQ.append(pq_)
        return _VT_PQ[0].zuschlag(zonen, t.timestamp(), TZ)
    except Exception:
        return 0.0


def preis_prognose_lesen(ha, jetzt):
    """PREIS_PROGNOSE_V1 (V159): die Preisvorhersage der App hinter den bekannten Preisen -> {Viertel (unix): ct/kWh} oder {} (keine, abgeschaltet, zu alt,
    trifft zuletzt schlechter als die Wiederholung, fester Tarif). Wirft nie: ohne sie wiederholt der Plan wie bis V158 den letzten bekannten Tag."""
    if not _PREIS_PROGNOSE: return {}
    try:
        if not _preis_rolle_da(): return {}
        sp_ = _vt_ilu.spec_from_file_location('vt_preis_prognose', os.path.join(os.path.dirname(_VT_ANLAGE_PY), 'preis_prognose.py'))
        pp_ = _vt_ilu.module_from_spec(sp_); sp_.loader.exec_module(pp_)
        return pp_.lesen(ha.state(pp_.EID), jetzt)
    except Exception:
        return {}


_PREIS_PROGNOSE = True   # PREIS_PROGNOSE_V1 (V159). Rueckweg: sed -i 's/^_PREIS_PROGNOSE = True/_PREIS_PROGNOSE = False/' verteiler_teile/v163/vt_01_basis.py


def preis_lesen(ha, E, jetzt):
    """PREIS_FEST_V1: die Viertelpreise heute und morgen aus EINER Stelle -> dict wie die Attribute des Tibber-Sensors. Rolle preis.tibber zugeordnet ->
    tibber_lesen() unveraendert (V124). Sonst der feste Tarif (Kennwert bezug_ct_kwh am Platz netz): E['tib_quelle'] = 'FEST', E['tarif_fest'] = der
    Text; ohne Kennwert RuntimeError (weder dynamischer Preis noch fester Tarif). Ein kaputter Kennwert wirft (ValueError aus basis.anlage)."""
    if _preis_rolle_da():
        return tibber_lesen(ha, E, jetzt)
    ct = _VT_ANLAGE.kennwert('netz', _PREIS_FEST_KW)
    if ct is None:
        raise RuntimeError('Preis: Rolle preis.tibber nicht zugeordnet und kein Kennwert %s am Platz netz -- weder dynamischer Preis noch fester Tarif' % _PREIS_FEST_KW)
    tp = tarif_fest_listen(ct, jetzt)
    E['tib_quelle'] = 'FEST'; E['tarif_fest'] = tp['viertel_status']
    return tp


# PREIS_OHNE_V1 (V162, 22.12.2026, PRUEFBERICHT_GESAMT B8): fiel der wechselnde Preis aus und gab es keinen brauchbaren Zwischenspeicher (oder war er zu alt), gab es gar keinen Plan --
# auch nicht fuer PV, Akku und Waerme, die ohne Preis richtig zu planen sind. Jetzt plant er weiter, jedes Viertel zaehlt als geschaetzt (Kennung 'wiederholt', die Oberflaeche zeigt
# 'geschaetzt ab jetzt'), und der Status sagt es. Woher der Preis kommt: die letzten bekannten Preise, hoechstens _PREIS_OHNE_TAGE alt, Tageszeit fuer Tageszeit; sonst ein gleich
# bleibender Preis. Mit ihm lohnt sich nichts, was nur wegen eines Preisunterschieds geschaehe (Akku aus dem Netz laden oder halten). Seine Hoehe: der Mittelwert der alten Liste, sonst der Kennwert bezug_ct_kwh, sonst
# _PREIS_OHNE_CT wie in zeitreihe.py. Nie gemerkt (tib_quelle 'GESCHAETZT'). Ein Standort ganz ohne Preisangabe und ein kaputter Kennwert bleiben der Fehler wie bis V161.
# Aus geschaetzten Preisen laedt der Plan den Akku nie aus dem Netz (vt_04 netzladen_im_plan).
# Rueckweg: sed -i 's/^_PREIS_OHNE = True/_PREIS_OHNE = False/' verteiler_teile/v163/vt_01_basis.py
_PREIS_OHNE = True
_PREIS_OHNE_TAGE = 7
_PREIS_OHNE_CT = 30.0


def _preis_brauchbar(tp, jetzt):
    """PREIS_OHNE_V1: ist der Preis fuer jetzt bekannt? (derselbe Leser wie der Plan). Wirft, wenn aus den Listen kein einziges Viertel zu lesen ist."""
    return tibber_viertel([floor_q(jetzt)], tp.get('heute_viertel'), tp.get('morgen_viertel'), str(tp.get('viertel_status')), tp.get('viertel_abruf'))[1][0] != 'wiederholt'


def _preis_vom(tp):
    return 'Strompreis nicht verf\u00fcgbar, gesch\u00e4tzt aus den Preisen vom %s' % parse_iso(tp['viertel_abruf']).strftime('%d.%m.')


def preis_geschaetzt(jetzt):
    """PREIS_OHNE_V1: -> (dict wie die Attribute des Preis-Sensors, Text fuer den Status). Der Abruf liegt immer so weit zurueck, dass kein Viertel als bekannt zaehlt. Wirft nie."""
    ct = None
    try:
        with open(TIB_DATEI) as fh:
            z = json.load(fh)
        t = parse_iso(z['viertel_abruf']); _preis_brauchbar(z, jetzt); alt = (jetzt.date() - t.date()).days
        if 0 < alt <= _PREIS_OHNE_TAGE:
            return dict(z, viertel_status='GESCHAETZT aus den Preisen vom %s' % t.strftime('%d.%m.')), _preis_vom(z)
        w = [preis_wert(v) for v in z['heute_viertel'] if v is not None]; ct = max(3.0, round(sum(w) / len(w), 1))   # unter 3 laese preis_wert Euro
    except Exception:
        pass
    try: ct = _VT_ANLAGE.kennwert('netz', _PREIS_FEST_KW) or ct   # die Angabe des Standorts geht der Hoehe alter Preise vor
    except Exception: pass
    if ct is None: ct = _PREIS_OHNE_CT
    tp = tarif_fest_listen(ct, jetzt - dt.timedelta(days=2))
    tp['viertel_status'] = 'GESCHAETZT %g ct/kWh' % ct
    return tp, 'Strompreis nicht verf\u00fcgbar, gerechnet mit %s ct/kWh rund um die Uhr' % ('%g' % ct).replace('.', ',')


def preis_sicher(ha, E, jetzt):
    """PREIS_OHNE_V1: preis_lesen(), und wo die Quelle des Hauses nichts liefert, die Schaetzung mit E['preis_ohne'] = Text fuer den Status."""
    try:
        tp = preis_lesen(ha, E, jetzt)
        if _PREIS_OHNE and not _preis_brauchbar(tp, jetzt):   # die Quelle steht still: der Plan wiederholt wie bis V161, jetzt sagt er es; nach sieben Tagen gilt auch sie nicht mehr
            try: alt = (jetzt.date() - parse_iso(tp['viertel_abruf']).date()).days; E['preis_ohne'] = _preis_vom(tp)
            except Exception: alt = 0; E['preis_ohne'] = 'Strompreis f\u00fcr jetzt fehlt, gesch\u00e4tzt aus den letzten Preisen'
            if alt > _PREIS_OHNE_TAGE: raise RuntimeError('Preise %d Tage alt' % alt)
        return tp
    except Exception:
        if not (_PREIS_OHNE and _preis_rolle_da()): raise
    tp, E['preis_ohne'] = preis_geschaetzt(jetzt)
    E.pop('tib_roh', None); E['tib_quelle'] = 'GESCHAETZT'; E['preis_flach'] = 'vom' not in tp['viertel_status']
    return tp


def preis_herkunft(E, tp, jetzt):
    """Die Saetze im Status zu E['preis_prognose'] und dem Preis tp. HAUSPREIS_WEG_V1 (02.01.2027): schweigt die Quelle des Hauses und traegt die App den umgerechneten Boersenpreis fuer
    jetzt, rechnet der Plan damit (tibber_viertel) und sagt das. ZWEITE_QUELLE_V1: die App holt den Boersenpreis gerade aus ihrer zweiten Quelle -> E['preis_ersatz'] = ihr Satz."""
    if E.get('preis_ohne') and int(floor_q(jetzt).timestamp()) in (E.get('preis_prognose') or {}):
        E['preis_ohne'] = 'Strompreis nicht verf\u00fcgbar, gerechnet aus dem B\u00f6rsenpreis'
    E['preis_ersatz'] = tp['ersatz'] if isinstance(tp.get('ersatz'), str) else None


def tibber_lesen(ha, E, jetzt):
    """TIBBER_ZWISCHEN_V1: die Attribute des Preis-Sensors (Rolle preis.tibber); ein gutes Lesen (heute_viertel als Liste) merkt sich E['tib_roh'].
    Fehlt der Sensor oder traegt er keine heute_viertel: die Listen aus TIB_DATEI, wenn ihr Abruf von heute ist oder von gestern
    mit morgen_viertel -- dieselben festen Preise, der Tag kommt weiter aus viertel_abruf (tibber_viertel). Sonst der Fehler."""
    try:
        tp = ha.state(ent('preis.tibber'))['attributes']
        if not (isinstance(tp.get('heute_viertel'), list) and tp.get('heute_viertel')):
            raise RuntimeError((ent('preis.tibber') + ': heute_viertel leer'))
        E['tib_roh'] = {k: tp.get(k) for k in ('heute_viertel', 'morgen_viertel', 'viertel_status', 'viertel_abruf')}
        if tp.get('zonen'): E['tib_roh']['zonen'] = tp['zonen']   # ZONEN_V1
        E['tib_quelle'] = 'HA'
        return tp
    except Exception as e:
        try:
            with open(TIB_DATEI) as fh:
                z = json.load(fh)
            tag = parse_iso(z['viertel_abruf']).date(); heute = jetzt.date()
            ok = (isinstance(z.get('heute_viertel'), list) and bool(z['heute_viertel'])
                  and (tag == heute or (tag == heute - dt.timedelta(days=1) and isinstance(z.get('morgen_viertel'), list) and bool(z['morgen_viertel']))))
        except Exception as ez:
            raise RuntimeError('%s (Zwischenspeicher unbrauchbar: %s)' % (e, str(ez)[:80]))
        if not ok:
            raise RuntimeError('%s (Zwischenspeicher vom %s zu alt)' % (e, str(z.get('viertel_abruf'))[:16]))
        E['tib_quelle'] = 'Zwischenspeicher'
        z = dict(z); z['viertel_status'] = 'ZWISCHENSPEICHER (%s) . Abruf %s' % (str(e)[:60], str(z.get('viertel_abruf'))[:16])
        return z


def tibber_merken(roh, pfad=None):
    """TIBBER_ZWISCHEN_V1: das gute Lesen atomar nach TIB_DATEI. -> True/False, wirft nie."""
    try:
        p = pfad or TIB_DATEI
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + '.neu', 'w') as fh:
            json.dump(roh, fh)
        os.replace(p + '.neu', p)
        return True
    except Exception:
        return False


# ---------------- DINGE_NULL_V1 (V110, 11.11.2026, Block U1b -- Betreiber 10.11. 17:12 'komplett universell ... portieren ohne Umbaumassnahmen') ----------------
# Der Eingang rechnet mit dem, was der Standort hat. Der Standort ist eine Liste von Dingen (basis.anlage ANLAGE_V7); der heutige Plan-Kern
# kennt feste Plaetze. Fuer jeden Platz aus DINGE_PLAETZE, an dem KEIN Ding steht (hat_platz), setzt dinge_null() die neutralen Eingaenge,
# statt zu lesen -- das Ding rechnet mit Groesse null, seine Reihen im Plan sind ueberall 0. Jedes vorhandene Ding liest lese_eingaenge so
# hart wie bisher: ein toter Fuehler eines vorhandenen Dings bleibt ein Abbruch mit Namen (ein Ding gilt nie als 'nicht da', weil es gerade
# nicht liefert -- gefragt wird der Standort, nie der Zustand in HA). Fehlerhafte dinge im Standort werfen in hat_platz (ValueError) ->
# FEHLER, kein Plan. Die neutralen Werte sind am Kern gemessen (Chronik UNIVERSELL 11.11., Selbsttest v110 und standorte_test.py):
#   pv           kein Lesen von 7-Tage-Faktor, Tagesertrag und PV-Leistung; die Plan-PV kommt weiter aus der 48-h-Reihe (dort 0)
#   hausakku     Kapazitaet 0, Ladezustand 0, Wirkungsgrad 1 (nur als Teiler), Untergrenzen 0, Ladeziel 100 %, kein Deckel-Log
#   puffer       kein Waermeplan: Bedarf, Stehverlust, Solar, Abbrand 0 ueber die Zeiten der 48-h-Reihe; Inhalt 0; die Holz-Grenze ist 0
#                (holz_grenzen, holz_grenze_jetzt) -- ohne Speicher keine Luecke, keine Ladung
#   waermepumpe  nie an: die Sperre sommer_block (derselbe Zweig 'kein Waermebedarf'), SG4 und Verdichter aus, Bedarf heute 0; ihre Regler
#                (Start, Decke, Ziel, Guetegrad, Waerme-Decke) werden nicht gelesen. Ohne ihren Decken-Regler gilt fuer einen Puffer der
#                Code-Wert decke_kwh_fallback (der Kennwert des Speichers kommt mit Block U5)
#   heizstab     Leistung 0 (P['ohm_p_kw']), Warmwasser gilt als voll; der Warmwasser-Fuehler wird nicht gelesen
#   holzkessel   keine Ladung (P['holz_ladung_max'] 0): eine Luecke bleibt als Defizit sichtbar, niemand soll nachlegen
# Eine Waermepumpe ohne Waermespeicher (Platz puffer leer) wird nicht geplant (gesperrt wie oben) und steht als Hinweis im Status -- der
# Kern kennt den Erzeuger nur an einem Speicher (Block U5).
# Die zwei P-Werte sind Kennwerte des fehlenden Dings (Groesse null) und stehen so im Mitschnitt. Was gesetzt wurde, steht in
# E['dinge_null'] (Tupel der Plaetze) und E['dinge_status']; main() nennt es im Status ('OK . ohne ...: Groesse null') -- kein AUSFALL, kein
# FEHLER. Ein Standort mit allen Dingen (Referenzstandort) geht Zeile fuer Zeile denselben Weg wie V109. Kein Schalter; Rueckweg: ein --zurueck e1111b.
DINGE_PLAETZE = ('pv', 'hausakku', 'puffer', 'waermepumpe', 'heizstab', 'holzkessel')
# SG4_TOT_V1 (V118, 12.11.2026, Block U2b): der SG4-Schalter ist der Stellweg der Waermepumpe. Meldet HA ihn tot (unavailable/unknown), las ihn der
# Verteiler bis V117 als 'aus' -- still. Jetzt ist er ein Fehler: die Waermepumpe ist fuer diesen Lauf gesperrt (sommer_block, derselbe Zweig wie
# ohne Waermebedarf -- fail-safe ist WP AUS), und der Status sagt AUSFALL (der Kanal des Waerme-AUSFALL, den main anhaengt und der Waechter liest).
# Ein lesbarer Schalter (on/off) rechnet wie V117. Kein Schalter; Rueckweg: ein --zurueck.
SG4_TOT = ('unavailable', 'unknown')
_WP_OHNE_SG4 = True   # WP_OHNE_SG4_V1 (V152, Paket 29 WP_HA_V1). Rueckweg: sed -i 's/^_WP_OHNE_SG4 = True/_WP_OHNE_SG4 = False/' verteiler_teile/v152/vt_01_basis.py (dann bricht der Plan ohne wp.sg4 ab wie V151)


def wp_sg4_lesen(ha):
    """WP_OHNE_SG4_V1 (V152): der Zustand des SG-Ready-Kontakts (Rolle wp.sg4) wie bis V151. Ist die Rolle hier nicht zugeordnet -- erlaubt nur, wenn die
    Waermepumpe ueber die Griffe ihrer Hersteller-Integration gestellt wird (anlage.py pflicht_ohne_art wp, WP_HA_V1) --, gilt ihr Verdichter als Kontakt:
    sie laeuft frei, ihr Lauf zaehlt ab dem Verdichter-Start. Jeder andere Fehler wirft wie bis V151."""
    try:
        return ha.state(ent('wp.sg4'))
    except _VT_ANLAGE.RolleFehlt:
        if not _WP_OHNE_SG4:
            raise
        return ha.state(ent('wp.verdichter'))


# WP_MELDUNG_TOT_V1 (V161): der Kontakt ist ein Stellweg, der Verdichter nur eine Meldung. Fiel an einem Haus ohne Kontakt allein diese Meldung aus, galt sie als toter Stellweg: der Plan
# sperrte die Waermepumpe, ein eingerichteter Griff schaltete sie ab, und der Puffer lief leer (Probe der Gesamtpruefung 22.12.2026). Jetzt plant er weiter und sagt es im Status. Laeuft sie,
# gilt der letzte lesbare Zustand, hoechstens LETZT_FRIST_MIN alt; danach zaehlt sie als stehend, und die Fuehler des Puffers fuehren den Platz. Auch eine Entity, die ganz fehlt (404), ist nur
# eine fehlende Meldung. Rueckweg: _WP_MELDUNG = False (dann wie V160).
_WP_MELDUNG = True


# MELDUNG_KONTAKT_V1 (24.12.2026, Paket 52, Gegenleser vt_01): dasselbe an einem Haus MIT Kontakt. Fiel dort nur die Meldung des Verdichters aus, hiess Kontakt an und Verdichter aus
# 'von selbst fertig': der Plan buchte den Puffer als voll, sperrte die laufende Waermepumpe, und im Status stand OK; fehlte die Entity ganz, gab es keinen Plan. Jetzt gilt der letzte
# lesbare Zustand, hoechstens LETZT_FRIST_MIN alt, danach zaehlt sie als stehend; ein Ausfall der Meldung ist nie ein Stopp (raum_fortschreiben), und der Status nennt ihn.
_MELDUNG_KONTAKT = True   # Rueckweg: sed -i 's/^_MELDUNG_KONTAKT = True/_MELDUNG_KONTAKT = False/' (diese Datei)


_KURZ_AUS = True   # KURZ_AUS_V1 (V165): der gemerkte Beginn gilt nur, wenn der Verlauf seit dem letzten Lauf keinen Wechsel zeigt. Rueckweg: _KURZ_AUS = False (dann wie V164)


def wp_wechsel(ha, z_, e_, von, bis):
    """KURZ_AUS_V1: stand der Verdichter seit dem letzten Lauf kurz anders? Der Lauf alle 15 Minuten sieht das nicht, und der Mindestlauf galt als erfuellt, obwohl sie eben erst wieder
    startete. -> Beginn des heutigen Zustands nach dem letzten Wechsel oder None (kein Wechsel, kein Verlauf). Ausfaelle der Meldung sind kein Wechsel. Wirft nie."""
    try:
        L_ = [(t_, x_) for t_, x_ in ha.history(e_, von, bis) if x_ in ('on', 'off') and t_ <= bis]
        i_ = max(k_ for k_, x_ in enumerate(L_) if x_[1] != z_)
        return L_[i_ + 1][0] if i_ + 1 < len(L_) else bis
    except Exception:
        return None


def wp_seit(s_, z_, e_, t_, ha=None):
    """LAUF_SEIT_V1 (V164, Gesamtpruefung P1-B34): seit wann der Verdichter so steht. Umgerechnet aus einer Zahl oder einem Text (basis/norm.py an_wenn) traegt der Zustand die Zeit der letzten
    Meldung der Quelle, bei einer Frequenz also immer eben: der Plan hielt die laufende Waermepumpe bei jedem Lauf neu fuer frisch gestartet und sperrte sie nie. Dann zaehlt der
    gemerkte Beginn weiter, solange der letzte Lauf (hoechstens LETZT_FRIST_MIN her) denselben Zustand sah. Eine direkte Meldung kennt ihren Beginn selbst. Wirft nie."""
    neu = s_.get('last_changed')
    try:
        form = (s_.get('attributes') or {}).get('norm')
        if not isinstance(form, dict) or not ('an_wenn' in form or 'an_wenn_text' in form):
            return neu
        if _LETZT['alt'] is None:
            _LETZT['alt'] = letzt_laden()
        a_ = _LETZT['alt'][e_]; m_ = (t_ - parse_iso(a_['t'])).total_seconds() / 60.0
        if _KURZ_AUS and 0.0 <= m_ <= LETZT_FRIST_MIN and (float(a_['v']) > 0.5) != (z_ == 'on'):   # der letzte Lauf sah den anderen Zustand: der Verlauf kennt den Wechsel, last_changed nur die letzte Zahl
            w_ = wp_wechsel(ha, z_, e_, parse_iso(a_['t']), t_)
            return neu if w_ is None else w_.isoformat(timespec='seconds')
        if 0.0 <= m_ <= LETZT_FRIST_MIN and (float(a_['v']) > 0.5) == (z_ == 'on') and (neu is None or parse_iso(a_['seit']) < parse_iso(neu)):
            w_ = wp_wechsel(ha, z_, e_, parse_iso(a_['t']), t_) if _KURZ_AUS else None
            return a_['seit'] if w_ is None else w_.isoformat(timespec='seconds')
    except Exception:
        pass
    return neu


def wp_lauf_lesen(ha, jetzt=None, selbst=False):
    """WP_MELDUNG_TOT_V1 (V161): -> (sg4, seit, verdichter, meldung). sg4 = Zustand des Stellwegs ('on', 'off' oder tot), seit = last_changed oder None, verdichter = laeuft er, meldung = ''
    oder was an der Meldung des Verdichters fehlt (ohne Kontakt ist sg4 dann nie tot). Mit Kontakt entscheidet er allein ueber sg4 und seit; faellt nur die Meldung aus: MELDUNG_KONTAKT_V1.
    selbst (SELBST_HEIZT_V1, V166): sie heizt nach ihrem eigenen Regler, der Kontakt hebt nur an -- im eigenen Lauf steht er aus. Dann zaehlt der Verdichter wie ohne Kontakt (vorher sah der Plan sie nie laufen)."""
    _k_an = False
    try:
        s_ = ha.state(ent('wp.sg4'))
        if selbst and _WP_MELDUNG and str(s_['state']) in ('on', 'off'): _k_an = str(s_['state']) == 'on'; raise _VT_ANLAGE.RolleFehlt('wp.sg4')
    except _VT_ANLAGE.RolleFehlt:
        if not (_WP_OHNE_SG4 and _WP_MELDUNG):
            s_ = wp_sg4_lesen(ha)
        else:
            e_ = ent('wp.verdichter'); t_ = jetzt or now_tz()
            try:
                s_ = ha.state(e_); z_ = str(s_['state'])
            except Exception as x_:
                s_ = {}; z_ = ('unlesbar (%s)' % x_)[:60]
            if z_ in ('on', 'off'):
                b_ = wp_seit(s_, z_, e_, t_, ha)
                _LETZT['neu'][e_] = {'v': 1.0 if z_ == 'on' else 0.0, 't': t_.isoformat(timespec='seconds'), 'seit': b_}
                return ('on' if _k_an else z_), b_, z_ == 'on', ''   # der Kontakt steht noch: sie hat von selbst aufgehoert (selbst_gestoppt)
            if _LETZT['alt'] is None:
                _LETZT['alt'] = letzt_laden()
            try:
                a_ = _LETZT['alt'][e_]; m_ = (t_ - parse_iso(a_['t'])).total_seconds() / 60.0
                if 0.0 <= m_ <= LETZT_FRIST_MIN:
                    an_ = float(a_['v']) > 0.5
                    return ('on' if an_ else 'off'), a_.get('seit'), an_, z_
            except Exception:
                pass
            return 'off', None, False, z_
    e_ = ent('wp.verdichter')
    if not (_WP_MELDUNG and _MELDUNG_KONTAKT): return str(s_['state']), s_.get('last_changed'), ha.state(e_)['state'] == 'on', ''
    t_ = jetzt or now_tz()
    try: z_ = str(ha.state(e_)['state'])
    except Exception as x_: z_ = ('unlesbar (%s)' % x_)[:60]
    if z_ in ('on', 'off'):
        _LETZT['neu'][e_] = {'v': 1.0 if z_ == 'on' else 0.0, 't': t_.isoformat(timespec='seconds'), 'seit': None}
        return str(s_['state']), s_.get('last_changed'), z_ == 'on', ''
    an_ = False
    try:
        if _LETZT['alt'] is None: _LETZT['alt'] = letzt_laden()
        a_ = _LETZT['alt'][e_]; an_ = 0.0 <= (t_ - parse_iso(a_['t'])).total_seconds() / 60.0 <= LETZT_FRIST_MIN and float(a_['v']) > 0.5
    except Exception: pass
    return str(s_['state']), s_.get('last_changed'), an_, z_
# WP_KUEHLT_V1 (24.12.2026, nach Paket 52, RECHERCHE 76): im Sommer kuehlt die Waermepumpe an vielen Haeusern, und der Verdichter laeuft. Der Plan hielt das fuer einen Lauf aufs
# Warmwasser: er rechnete dem Speicher Waerme zu, die nie kam, und der Hausakku trug sie "fuers Warmwasser". Meldet das Haus, dass sie kuehlt (freiwillige Rolle wp.kuehlt), ist das kein
# Heizlauf: sie zaehlt als stehend, und in diesem Viertel und im naechsten (dessen Freigabe gilt ab der Grenze, der neue Plan kommt erst Minuten danach) hebt die App nichts an, beginnt keinen Lauf und sperrt sie nicht. Nur ein Boiler unter seiner Grenze geht vor. Wie lange sie
# kuehlt, weiss niemand; der naechste Plan fragt neu. Ein eigener Kuehlplan ist das nicht. Ohne die Rolle rechnet alles wie vorher.
WP_KUEHLT = True   # Rueckweg: sed -i 's/^WP_KUEHLT = True/WP_KUEHLT = False/' (diese Datei)
_KUEHLT_ROLLE = 'wp.kuehlt'; _KUEHLT_VIERTEL = 2


def wp_kuehlt_lesen(ha, verdichter, seit, jetzt=None):
    """WP_KUEHLT_V1: -> (kuehlt, seit). verdichter = laeuft sie, seit = Beginn (Text oder None) aus wp_lauf_lesen. Kuehlen zaehlt nur, solange der Verdichter laeuft (passives Kuehlen braucht ihn
    nicht). Hoert sie auf zu kuehlen und laeuft weiter, beginnt der Heizlauf dort. Unlesbar: der letzte lesbare Wert, hoechstens LETZT_FRIST_MIN alt, danach wie ohne die Rolle. Wirft nie."""
    if not WP_KUEHLT: return False, seit
    try: e_ = _VT_ANLAGE.ent(_KUEHLT_ROLLE)
    except Exception: return False, seit
    t_ = jetzt or now_tz()
    try: s_ = ha.state(e_); z_ = str(s_['state'])
    except Exception: s_ = {}; z_ = ''
    try:
        if _LETZT['alt'] is None: _LETZT['alt'] = letzt_laden()
        if z_ in ('on', 'off'):
            b_ = wp_seit(s_, z_, e_, t_, ha); _LETZT['neu'][e_] = {'v': 1.0 if z_ == 'on' else 0.0, 't': t_.isoformat(timespec='seconds'), 'seit': b_}
        else:
            a_ = _LETZT['alt'][e_]
            if not 0.0 <= (t_ - parse_iso(a_['t'])).total_seconds() / 60.0 <= LETZT_FRIST_MIN: return False, seit
            z_ = 'on' if float(a_['v']) > 0.5 else 'off'; b_ = a_.get('seit')
        if z_ == 'on': return bool(verdichter), seit
        return False, b_ if verdichter and b_ and (not seit or parse_iso(b_) > parse_iso(seit)) else seit
    except Exception:
        return z_ == 'on' and bool(verdichter), seit


def kuehlt_sperrt(E, t_):
    """WP_KUEHLT_V1: bleibt die Waermepumpe in diesem Viertel dem Kuehlen? Nein, wenn sie den Boiler laedt und er unter seiner Grenze liegt. Wirft nie."""
    if not E.get('wp_kuehlt'): return False
    try:
        k_ = ww_kern(E, [t_])
        if E.get('ww_ersatz') or E.get('ww_c') is None or not (k_['wp_ww'] or k_['wp_dusch'] or k_['aus_puffer']): return True
        return E['ww_c'] >= min(k_['min_c'], ww_direkt_an(k_)[1]) - 1e-9   # zu kalt zum Duschen
    except Exception:
        return True


def wp_ruhe(E, tag, q):
    """RUHE_V1 und WP_KUEHLT_V1: je Viertel des Plans, ob die Waermepumpe dann nicht heizen darf (Ruhezeit des Hauses; die ersten Viertel, solange sie kuehlt); None, wenn sie immer darf."""
    r_ = ruhe_viertel(tag, q)
    return [k_ < _KUEHLT_VIERTEL or bool(r_ and r_[k_]) for k_ in range(len(q))] if kuehlt_sperrt(E, q[0]) else r_


# ---------------- WAERME_WEG_V1 (31.12.2026, Paket 72) ----------------
# Fehlten die Werte von Waermepumpe, Puffer oder Kessel laenger als die Frist (LETZT_FRIST_MIN), gab es gar keinen Plan: Hausakku, Zusatzakku, Auto und Geraete standen mit still, so lange, bis
# jemand das Geraet neu startete. Jetzt startet sich der Verteiler einmal neu und rechnet fuer alles andere so, wie an einem Haus ohne diese Dinge (basis/anlage.py ohne_plaetze). Nie ein alter
# Wert, nie ein geschaetzter Waermebedarf: die Heizung bekommt keinen Auftrag (FEHLER an ihren Stellwegen), ihre Treiber tun, was sie ohne Plan tun. Kommen die Werte wieder, gilt mit dem
# naechsten Lauf der ganze Plan. Ein eigener Lauf, weil viele Teile den Standort schon beim Laden lesen.
WAERME_WEG = True   # Rueckweg: sed -i 's/^WAERME_WEG = True/WAERME_WEG = False/' verteiler_teile/v185/vt_01_basis.py -- ohne die Werte der Heizung kein Plan
WAERME_WEG_PLAETZE = ('waermepumpe', 'puffer', 'solarthermie', 'holzkessel')
WAERME_WEG_TEXT = 'Die Werte der Heizung fehlen, der Plan rechnet solange ohne sie'
WAERME_WEG_KURZ = 'ihre Werte fehlen, solange kein Plan'
WAERME_WEG_GRUND = 'ES_OHNE_GRUND'; WAERME_WEG_START = 'ES_OHNE_START'   # Umgebung des zweiten Laufs: warum, und wann der erste begann (die Frist des Plans zaehlt ab dort)


def waerme_weg_starten(e, ha, start_s, echt):
    """WAERME_WEG_V1: die Eingaenge waren nicht zu lesen (e) -> derselbe Aufruf noch einmal, ohne die Plaetze der Heizung; die Prozess-Nummer bleibt. Kehrt nur zurueck, wenn es dabei bleibt,
    dass es keinen Plan gibt: schon der zweite Lauf, Home Assistant weg, keine Heizung, kein scharfer Lauf. Wirft nie."""
    try:
        arg = list(getattr(sys, 'orig_argv', None) or [])
        if not WAERME_WEG or not echt or '--apply' not in arg or os.environ.get(_VT_ANLAGE.OHNE_PLAETZE) or getattr(ha, 'weg', False) is True:
            return
        if not any(hat_platz(p_) for p_ in ('waermepumpe', 'puffer')):
            return
        g = grund_klar(e)[:200]
        print('OHNE HEIZUNG noch einmal: %s' % g, file=sys.stderr)
        sys.stdout.flush(); sys.stderr.flush()
        os.execve(sys.executable, arg, dict(os.environ, **{_VT_ANLAGE.OHNE_PLAETZE: ','.join(WAERME_WEG_PLAETZE), WAERME_WEG_GRUND: g, WAERME_WEG_START: '%.3f' % start_s}))
    except Exception as x_:
        print('OHNE HEIZUNG nicht gestartet: %s' % str(x_)[:160], file=sys.stderr)


def wp_startet_selbst(E):
    """WAERME_WEG_V1: ohne die Werte der Heizung startet die Waermepumpe von selbst, sobald genug eingespeist wird, und der Plan weiss nicht, wie viel sie nimmt. Der Hausakku wartet dann
    nicht auf spaetere Sonne (Haushalt vor Waermepumpe). Eine Einspeisegrenze geht weiter vor (einsp_drossel)."""
    return 'waermepumpe' in (E.get('waerme_weg_plaetze') or ())


def waerme_weg_an():
    """WAERME_WEG_V1: -> None oder {plaetze, grund, start_s} dieses zweiten Laufs"""
    if not os.environ.get(_VT_ANLAGE.OHNE_PLAETZE):
        return None
    try:
        s_ = float(os.environ.get(WAERME_WEG_START) or 0.0)
    except ValueError:
        s_ = 0.0
    return {'plaetze': tuple(sorted({str(d_.get('platz')) for d_ in _VT_ANLAGE.ohne_dinge() if d_.get('platz')})), 'grund': str(os.environ.get(WAERME_WEG_GRUND) or '')[:200], 'start_s': s_}


def waerme_weg_setzen(E):
    """WAERME_WEG_V1: der Satz im Status und in den Attributen, nie still"""
    w_ = waerme_weg_an()
    if w_ is not None:
        E['waerme_weg'] = WAERME_WEG_TEXT; E['waerme_weg_plaetze'] = w_['plaetze']; E['waerme_weg_grund'] = w_['grund']
        for k_ in ('dinge_hinweis', 'dinge_status'): E[k_] = E.get(k_, '') + ' . ' + WAERME_WEG_TEXT


DINGE_NULL_TEXT = 'Groesse null'


def dinge_fehlen():
    """DINGE_NULL_V1: -> die Plaetze aus DINGE_PLAETZE, an denen dieser Standort kein Ding hat (leer = alle da). Wirft bei fehlerhaften
    dinge (ValueError) oder einem Katalog ohne plaetze (KeyError) -- dann gibt es keinen Plan.
    SPEICHER_SUMME_V1 (V111): 'hausakku' fehlt genau dann, wenn der Standort KEINEN Hausspeicher hat (hausspeicher_dinge leer) -- ein
    Speicher ohne Platz zaehlt; ob am PLATZ hausakku ein Ding steht (des Referenzstandorts Regler und Deckel-Log), fragt plaetze_leer()."""
    return tuple(p_ for p_ in DINGE_PLAETZE if (not hausspeicher_dinge() if p_ == 'hausakku' else not hat_platz(p_)))


def plaetze_leer():
    """SPEICHER_SUMME_V1 (V111): -> die Plaetze aus DINGE_PLAETZE, an denen kein Ding steht -- die Frage nach dem PLATZ (welche festen
    Leser dieses Rechners fragen duerfen), nicht die nach der Groesse null (dinge_fehlen). Unterschied nur bei hausakku: ein Standort mit
    einem Speicher ohne Platz hat einen Hausspeicher, aber keinen der Regler des Platz-Dings."""
    return tuple(p_ for p_ in DINGE_PLAETZE if not hat_platz(p_))


def dinge_null(E, platz):
    """DINGE_NULL_V1: setzt fuer einen Platz ohne Ding die neutralen Eingaenge in E (und fuer heizstab/holzkessel den Kennwert in P).
    Braucht fuer 'puffer' die schon gelesene 48-h-Reihe (plan_zeiten, plan_stand). Ein unbekannter Platz ist ein Programmierfehler."""
    if platz == 'pv':
        E['plan_pv_w_roh'] = list(E['plan_pv_w']); E['pv_faktor'] = {'wert': 1.0, 'quelle': 'OK: keine PV (%s)' % DINGE_NULL_TEXT}
    elif platz == 'hausakku':
        E['soc_pct'] = 0.0; E['soc_stand'] = None; E['kap_kwh'] = 0.0; E['eta'] = 1.0
        E['entlade_faktor'] = 1.0; E['entlade_quelle'] = 'kein Hausakku (%s)' % DINGE_NULL_TEXT
        E['floor_pct'] = 0.0; E['floor_static_pct'] = None; E['floor_static_fehler'] = 'kein Hausakku'
        E['haus_floor_pct'] = 0.0; E['haus_floor_quelle'] = 'OK: kein Hausakku (%s)' % DINGE_NULL_TEXT
        E['deckel_pct'] = 100.0
    elif platz == 'puffer':
        E['wf_zeiten'] = list(E['plan_zeiten']); E['wf_stand'] = E['plan_stand']
        for k_ in ('wf_bedarf', 'wf_steh', 'wf_solar', 'wf_abbrand'):
            E[k_] = [0.0] * 48
        E['wf_solar_brutto'] = None; E['wf_t_aussen'] = None; E['wf_haus_anteil'] = None; E['wf_bezug_c'] = None
        E['puffer_kwh'] = 0.0; E['ohne_waermespeicher'] = True
    elif platz == 'waermepumpe':
        E['isg_unten_c'] = 0.0; E['start_kwh'] = 0.0; E['stopp_kwh'] = 0.0; E['ziel_c'] = 0.0
        E['guetegrad'] = 0.0; E['guetegrad_helfer'] = None; E['guetegrad_quelle'] = 'keine Waermepumpe (%s)' % DINGE_NULL_TEXT
        E['wp_pth_max_kw'] = PTH_RUECKFALL_KW; E['wp_pth_quelle'] = 'keine Waermepumpe (%s)' % DINGE_NULL_TEXT
        E['bedarf_heute'] = 0.0; E['sommer_block'] = True; E['sg4'] = False; E['sg4_seit'] = None; E['verdichter'] = False
    elif platz == 'heizstab':
        E['ww_c'] = P['ohm_grenze_c']; E['ww_ersatz'] = False; P['ohm_p_kw'] = 0.0
    elif platz == 'holzkessel':
        P['holz_ladung_max'] = 0
    else:
        raise KeyError('dinge_null: unbekannter Platz %r' % (platz,))


# ---------------- SPEICHER_SUMME_V1 (V111, 11.11.2026, Block U4a) ----------------
# Der Plan-Kern rechnet mit EINEM Hausakku (die Felder SPEICHER_FELDER von E). Der Standort kann beliebig viele Hausspeicher haben: jedes
# Ding der Art stromspeicher mit der Fuehrung grenzen (V113, speicher_fuehrung: nicht der Zusatzakku -- er hat einen Lieferplan -- und nicht das Auto).
# Der Eingang liest sie als Liste E['speicher'] (ein Eintrag je Speicher, dieselben Feldnamen) und bildet daraus mit EINER Regel,
# speicher_summe(), die Summen-Felder, mit denen der Kern weiterrechnet:
#   0 Speicher   Groesse null (dinge_null 'hausakku', wie V110)
#   1 Speicher   die Summen-Felder SIND seine Felder, unveraendert zugewiesen, keine Arithmetik (Referenzstandort: bit-gleich V110)
#   ab 2         Kapazitaet = Summe; Gewicht g = Kapazitaet x Entladefaktor (die kWh, mit denen der Plan rechnet, kap_plan);
#                Entladefaktor = Summe g / Summe Kapazitaet (kap_plan der Summe = Summe der kap_plan); Ladezustand, Untergrenzen und
#                Ladeziel = mit g gewichtetes Mittel (so ist kap_plan x Feld / 100 die Summe der kWh der einzelnen Speicher);
#                eta = mit g gewichtetes Mittel -- eine NAEHERUNG (der Kern laedt mit eta / Entladefaktor EINES Speichers; zwei Speicher
#                mit verschiedenem Wirkungsgrad laden nicht nach diesem Mittel, sondern nach ihrer Aufteilung, die der Kern nicht kennt);
#                floor_static_pct None, sobald einer None ist; soc_stand hat keinen Leser und wird nur mitgefuehrt.
#   Leistung     Summe der Lade- bzw. Entladeleistung; P['akku_p_max_kw'] / P['akku_entlade_max_kw'] werden NUR geschrieben, wenn die
#                Summe vom Wert in P abweicht (Referenzstandort: nie) -- dann Kennwerte des Standorts wie P['ohm_p_kw'] bei Groesse null.
# Das Ding am Platz hausakku liest lese_eingaenge wie V110 (seine Regler, Lerner und das Deckel-Log); sein Eintrag sind diese Felder.
# Am Platz hausakku steht genau EIN Ding, und es traegt keine Kennwerte (seine Groessen kommen aus den Reglern des Platzes): ein zweites
# Ding dort oder Kennwerte dort sind ein Fehler des Standorts (hausspeicher_dinge wirft), nie eine doppelte Summe oder ein still
# ueberlesener Wert. Jedes Ding ohne Platz liest lese_speicher_ding(): Ladezustand ueber seine Rolle soc (nie aus dem letzten Lesen, wie
# der Hausakku), alles andere aus seinen Kennwerten (SPEICHER_KENNWERTE; ein unbekannter Name ist ein Fehler). Pflicht sind kap_kwh,
# wirkungsgrad_pct, lade_kw und entlade_kw -- kein Rueckfall auf die Werte dieses Standorts. Nur zwei Kennwerte haben eine Vorgabe:
# entladegrenze_pct 0 und ladegrenze_pct 100 (der ganze Speicher); die Quelle des Eintrags sagt dann woertlich 'Vorgabe'. Jeder Fehler
# wirft -> main meldet FEHLER, kein Plan (ein vorhandener Speicher gilt nie als Groesse null). E['speicher'] geht nicht nach HA
# und nicht in die Plan-Datei; der Mitschnitt traegt es. Kein Schalter; Rueckweg: ein --zurueck e1111d.
# SPEICHER_FUEHRUNG_V1 (V113, 12.11.2026, Block U4b-1): jeder Eintrag von E['speicher'] traegt 'fuehrung' -- WIE der Speicher gefuehrt wird:
#   'grenzen'     vom Plan ueber Grenzen (Hausspeicher: der Kern rechnet ihn in der Summe, speicher_summe; gestellt werden Untergrenze,
#                 Ladeziel und Drossel)
#   'lieferplan'  mit eigenem Lieferplan (Zusatzakku: er rechnet NACH dem Plan gegen dessen Netz-Viertel, lieferplaene() und z5_delta2
#                 in vt_03; gestellt werden Auftrag und Leistung je Viertel). Er steht NICHT in der Summe des Kerns.
# Block U4b-2 stellt 'last' daneben (als Last mit Abfahrt und Anwesenheit: das Auto; bis dahin hat es seinen eigenen Leser). Welche
# Fuehrung ein Ding hat, sagt speicher_fuehrung(): der Platz (hausakku -> grenzen, zusatzakku -> lieferplan), bei einem Ding ohne Platz
# sein Kennwert fuehrung (fehlt er: grenzen wie V111 -- ein Speicher ohne Platz ist ein Hausspeicher; ein anderer Wert ist ein Fehler
# des Standorts -> kein Plan). Gemeinsam hat jeder Eintrag nur id, platz, fuehrung; alle weiteren Felder gehoeren zur Fuehrung (grenzen:
# SPEICHER_FELDER + lade_kw, entlade_kw; lieferplan: LIEFERPLAN_FELDER, vt_03). Die Eintraege mit Lieferplan haengt lese_z5 an (dieselben
# Fragen an HA an derselben Stelle wie V112). Kein Schalter; Rueckweg: ein --zurueck e1211a.
# LAST_V1 (V114, 13.11.2026, Block U4b-2a): die dritte Fuehrung 'last' -- das Auto: eine Last mit eigener Ladesteuerung (Ladung, Abfahrt,
# Anwesenheit), aus der der Haushalt nichts zieht. Das Ding am Platz auto ist ein Eintrag von E['speicher'] mit fuehrung last (lese_z5 in vt_03,
# dieselben Fragen an HA in derselben Reihenfolge wie V113; der Eintrag kommt ans Ende der Liste: grenzen, lieferplan, last); er traegt das
# Gelesene (LAST_FELDER). Die Felder, mit denen der unveraenderte Kern rechnet (E['z5_in']['auto'], E['auto_kwh0'], E['auto_ladung']), bildet
# EINE Regel aus der Liste (last_felder, lese_auto_ladung): 0 Autos = wie ohne Baustein (V106), 1 = seine Felder unveraendert (Referenzstandort rechnet
# wie V113), ab 2 = AUSFALL mit den ids und Plan ohne Auto (der Kern kennt die Summe zweier Ladepunkte nicht). Tot ist nicht fehlend: ein
# Auto, das da ist und nicht lesbar, bleibt mit 'fehler' in der Liste (Status wie V113). Kennwerte oder ein zweites Ding am Platz auto:
# AUSFALL (nie still ueberlesen). Ein Auto ohne Platz (Kennwert fuehrung last) hat noch keinen Leser: AUSFALL mit seiner id. Rueckweg: ein --zurueck e1311a.
SPEICHER_FELDER = ('soc_pct', 'soc_stand', 'kap_kwh', 'eta', 'entlade_faktor', 'entlade_quelle', 'floor_pct', 'floor_static_pct', 'haus_floor_pct', 'haus_floor_quelle', 'deckel_pct')
SPEICHER_MITTEL = ('soc_pct', 'floor_pct', 'haus_floor_pct', 'deckel_pct', 'eta')   # ab 2 Speichern: mit Kapazitaet x Entladefaktor gewichtet (floor_static_pct ebenso, wenn keiner None ist)
SPEICHER_KENNWERTE = ('kap_kwh', 'wirkungsgrad_pct', 'entladegrenze_pct', 'ladegrenze_pct', 'lade_kw', 'entlade_kw')
SPEICHER_FUEHRUNG = ('grenzen', 'lieferplan', 'last')   # SPEICHER_FUEHRUNG_V1 (V113): die Arten, einen Stromspeicher zu fuehren; LAST_V1 (V114): + 'last' (das Auto)
AKKU_ANGABEN = ('floor_pct', 'kap_kwh', 'wirkungsgrad_pct', 'lade_kw', 'entlade_kw', 'ladegrenze_pct')   # AKKU_ANGABE_V1 (V156): die Kennwerte am Platz hausakku (Bereiche im Katalog)
SPEICHER_P_CODE = (P['akku_p_max_kw'], P['akku_entlade_max_kw'])   # die Code-Werte beim Laden: Lade- und Entladeleistung des Dings am Platz hausakku (nie eine Vorgabe fuer ein Ding ohne Platz)


def speicher_fuehrung(d):
    """SPEICHER_FUEHRUNG_V1 (V113): wie dieses Ding der Art stromspeicher gefuehrt wird -> 'grenzen' | 'lieferplan' | 'last' | None (None: ein
    Platz ohne Fuehrung; LAST_V1 (V114): der Platz auto ist 'last'). Am Platz entscheidet der Platz, ohne Platz der Kennwert fuehrung (Vorgabe
    grenzen wie V111). ValueError mit der Ding-id bei einem Wert ausserhalb SPEICHER_FUEHRUNG -> kein Plan (nie geraten)."""
    p_ = d.get('platz')
    if p_ == 'hausakku':
        return 'grenzen'
    if p_ == 'zusatzakku':
        return 'lieferplan'
    if p_ == 'auto':   # LAST_V1 (V114): das Auto ist ein Eintrag der Liste
        return 'last'
    if p_ is not None:
        return None
    kw = d.get('kennwerte')
    w = kw['fuehrung'] if isinstance(kw, dict) and 'fuehrung' in kw else 'grenzen'
    if not isinstance(w, str) or w not in SPEICHER_FUEHRUNG:
        raise ValueError('Speicher %s: Kennwert fuehrung = %r -- erwartet %s' % (d.get('id'), w, ' oder '.join(SPEICHER_FUEHRUNG)))
    return w


def hausspeicher_dinge():
    """SPEICHER_SUMME_V1: -> die Hausspeicher dieses Standorts in der Reihenfolge von dinge(): jedes Ding der Art stromspeicher mit
    der Fuehrung grenzen (speicher_fuehrung, V113: das Ding am Platz hausakku und jedes Ding ohne Platz ohne Lieferplan). Ob am Platz hausakku ein Ding steht,
    sagt wie ueberall im Verteiler hat_platz() (eine Frage, eine Stelle). Wirft bei fehlerhaften dinge (ValueError) -> kein Plan; ebenso
    bei mehr als einem Ding am Platz hausakku (die Felder des Platzes gibt es einmal: zwei Dinge dort waeren die doppelte Kapazitaet) und
    bei Kennwerten am Platz-Ding (sie wuerden still ueberlesen)."""
    r = [d_ for d_ in _VT_ANLAGE.dinge('stromspeicher') if speicher_fuehrung(d_) == 'grenzen' and (d_['platz'] != 'hausakku' or hat_platz('hausakku'))]   # SPEICHER_FUEHRUNG_V1 (V113): eine Stelle sagt, was ein Hausspeicher ist (vorher die Liste HAUSSPEICHER_NICHT)
    am = [d_ for d_ in r if d_['platz'] == 'hausakku']
    if len(am) > 1:
        raise ValueError('Speicher %s: %d Dinge am Platz hausakku: genau eines; weitere Hausspeicher tragen platz null und Kennwerte' % (', '.join(str(d_['id']) for d_ in am), len(am)))
    _kw_am = sorted(str(k_) for k_ in (am[0].get('kennwerte') or {}) if k_ not in AKKU_ANGABEN) if am else []   # FLOOR_KENNWERT_V1 (V130): floor_pct (Untergrenze ohne Vorlage); AKKU_ANGABE_V1 (V156): Groesse, Wirkungsgrad, Leistung
    if am and _kw_am:
        raise ValueError('Speicher %s am Platz hausakku liest seine Groessen aus den Reglern und Angaben des Platzes; andere Kennwerte gelten nur fuer Speicher ohne Platz (%s)' % (am[0]['id'], ', '.join(_kw_am)))
    return r


def speicher_kennwerte(d):
    """SPEICHER_SUMME_V1: die Kennwerte eines Speichers ohne Platz -> {kap_kwh, wirkungsgrad_pct, entladegrenze_pct, ladegrenze_pct,
    lade_kw, entlade_kw} als float. ValueError mit Ding-id und Kennwert bei: unbekanntem Namen, fehlendem Pflicht-Kennwert, Nicht-Zahl
    (auch bool, None, Text), NaN/inf, Wert ausserhalb."""
    did = d.get('id'); kw = d.get('kennwerte')
    if not isinstance(kw, dict):
        raise ValueError('Speicher %s: kennwerte %s statt {name: wert}' % (did, type(kw).__name__))
    fremd = sorted(str(k_) for k_ in kw if k_ not in SPEICHER_KENNWERTE and k_ != 'fuehrung')   # SPEICHER_FUEHRUNG_V1 (V113): fuehrung liest speicher_fuehrung()
    if fremd:
        raise ValueError('Speicher %s: unbekannter Kennwert %s (erlaubt: %s)' % (did, ', '.join(fremd), ', '.join(SPEICHER_KENNWERTE)))
    r = {}
    def zahl(name, vorgabe, ok, soll):
        if name not in kw:
            if vorgabe is None:
                raise ValueError('Speicher %s: Kennwert %s fehlt (Pflicht, %s)' % (did, name, soll))
            return vorgabe
        w = kw[name]
        if isinstance(w, bool) or not isinstance(w, (int, float)) or math.isnan(w) or math.isinf(w) or not ok(w):
            raise ValueError('Speicher %s: Kennwert %s = %r -- erwartet %s' % (did, name, w, soll))
        return float(w)
    r['kap_kwh'] = zahl('kap_kwh', None, lambda w: w > 0, 'eine Zahl > 0')
    r['wirkungsgrad_pct'] = zahl('wirkungsgrad_pct', None, lambda w: 50 < w <= 100, '50 < x <= 100')
    r['entladegrenze_pct'] = zahl('entladegrenze_pct', 0.0, lambda w: 0 <= w < 100, '0 <= x < 100')
    r['ladegrenze_pct'] = zahl('ladegrenze_pct', 100.0, lambda w: r['entladegrenze_pct'] < w <= 100, 'entladegrenze_pct < x <= 100')
    r['lade_kw'] = zahl('lade_kw', None, lambda w: w > 0, 'eine Zahl > 0')
    r['entlade_kw'] = zahl('entlade_kw', None, lambda w: w > 0, 'eine Zahl > 0')
    return r


# ---------------- AKKU_BLIND_V1 (V164, 23.12.2026, Paket 46, Abgleich L1) ----------------
# Faellt der Ladestand eines Hausspeichers aus, gab es bis hier gar keinen Plan: Waermepumpe, Auto und Geraete standen mit still (Hybrid-Wechselrichter, deren
# Ladestand nachts mitschlaeft, sogar jeden Abend). Jetzt rechnet der Plan wie ein Haus ohne diesen Speicher: kein Strom aus ihm ist verplant, geladen wird er nicht.
# Nie der letzte Wert (er gaebe Strom frei, der laengst verbraucht sein kann). Am Platz hausakku traegt die Absicht 'frei': der Akku regelt sich selbst, sein
# Ladeziel bleibt, wie es ist. Kommt der Wert wieder, gilt mit dem naechsten Lauf der Plan mit Akku. Ein Fehler des Standorts (Rolle oder Kennwert fehlt) bleibt FEHLER.
AKKU_BLIND_KURZ = 'Ladestand fehlt: der Akku regelt sich selbst'


class SpeicherBlind(RuntimeError):
    """Der Ladestand eines Hausspeichers fehlt (Entity weg, ohne Zahl, ausserhalb 0..100)."""


def ladestand_lesen(ha, eid, name):
    """-> (Prozent, Zeitstempel); SpeicherBlind, wenn es keinen brauchbaren Wert gibt."""
    try:
        z_ = ha.state(eid); w_ = f(z_['state'], name)
    except Exception as e_:
        raise SpeicherBlind(str(e_)[:160])
    if not (0.0 <= w_ <= 100.0):
        raise SpeicherBlind('%s %.1f ausserhalb 0..100' % (name, w_))
    return w_, parse_iso(z_.get('last_updated')) if z_.get('last_updated') else None


def akku_blind_text(E):
    """-> der Satz fuer Status und Kacheln oder None (alle Ladestaende da)"""
    b_ = [e for e in (E.get('speicher') or []) if e.get('blind')]
    if not b_:
        return None
    n_ = sum(1 for e in E['speicher'] if e.get('fuehrung') == 'grenzen')
    return 'Der Ladestand %s fehlt, der Plan rechnet solange ohne %s' % (('des Hausakkus', 'ihn') if n_ == 1 else ('eines Hausakkus', 'ihn') if len(b_) == 1 else ('der Hausakkus', 'sie'))


def akku_nicht_stellen(E):
    """AKKU_BLIND_V1: die Stellwege (Viertel-Wuensche, Ladeziel, Budget fuers Auto) meinen den Akku am Platz -- blind ist er selbst oder alles"""
    return bool(E.get('akku_blind_platz')) or akku_ganz_blind(E)


def akku_ganz_blind(E):
    """Kein Hausspeicher mit Ladestand: der Kern rechnet mit Groesse null (dinge_null)."""
    return bool(E.get('akku_blind')) and 'hausakku' in (E.get('dinge_null') or ())


def lese_speicher_ding(ha, d):
    """SPEICHER_SUMME_V1: ein Hausspeicher OHNE Platz -> sein Eintrag fuer E['speicher']. Ladezustand ueber die Rolle soc des Dings
    (eine Frage an HA), nie aus dem letzten Lesen und ohne stillen Ersatz (wie der Hausakku: der Plan gaebe sonst Akku frei, der leer sein
    kann; fehlt er: Eintrag mit 'blind', AKKU_BLIND_V1); alles andere aus den Kennwerten. Wirft mit der Ding-id im Text (ValueError: Kennwerte; RuntimeError: Rolle fehlt) -> main meldet FEHLER, kein Plan. Die 5-%-Plausibilitaet der statischen Untergrenze gilt nur
    fuer die Vorlage des Platz-Dings; der Kern verlangt nur floor_static_pct <= floor_pct."""
    did = d.get('id'); kw = speicher_kennwerte(d)
    eid = (d.get('rollen') or {}).get('soc')
    if not isinstance(eid, str) or not eid:
        raise RuntimeError('Speicher %s: Rolle soc fehlt (Ladezustand)' % did)
    try:
        soc, _stand = ladestand_lesen(ha, eid, 'Ladezustand')
    except SpeicherBlind as e_s:   # AKKU_BLIND_V1
        return {'id': did, 'platz': None, 'fuehrung': 'grenzen', 'blind': ('Speicher %s: Ladezustand unlesbar (%s)' % (did, e_s))[:200]}
    eta = kw['wirkungsgrad_pct'] / 100.0; fl = kw['entladegrenze_pct']
    return {'id': did, 'platz': None, 'fuehrung': 'grenzen', 'soc_pct': soc, 'soc_stand': _stand,
            'kap_kwh': kw['kap_kwh'], 'eta': eta, 'entlade_faktor': eta, 'entlade_quelle': 'Kennwert des Speichers: Wirkungsgrad',
            'floor_pct': fl, 'floor_static_pct': fl, 'haus_floor_pct': fl, 'haus_floor_quelle': 'OK: %s entladegrenze_pct %.0f %% (Speicher %s)' % ('Kennwert' if 'entladegrenze_pct' in d['kennwerte'] else 'Vorgabe', fl, did),
            'deckel_pct': kw['ladegrenze_pct'], 'lade_kw': kw['lade_kw'], 'entlade_kw': kw['entlade_kw']}


def akku_ladegrenze():
    """AKKU_LADEGRENZE_V1 (Echtfall zweites Haus, 30.12.2026): bis hierhin laedt der Hausakku hoechstens, sagt der Standort -> Prozent oder None. Eine Tatsache fuer den Plan, kein Auftrag:
    steht er darueber, gilt der gemessene Stand. Eine kaputte Angabe zaehlt wie keine (pruefe() nennt sie)."""
    try:
        return _VT_ANLAGE.kennwert('hausakku', 'ladegrenze_pct')
    except (KeyError, ValueError):
        return None


def speicher_eintrag_platz(E, d):
    """SPEICHER_SUMME_V1: der Eintrag des Dings am Platz hausakku = die eben von lese_eingaenge gelesenen Felder von E (dieselben
    Objekte, nichts gerechnet); Leistung = die Angaben lade_kw/entlade_kw (AKKU_ANGABE_V1), ohne sie die Code-Werte."""
    if E.get('akku_blind_platz'):   # AKKU_BLIND_V1
        return {'id': d.get('id'), 'platz': 'hausakku', 'fuehrung': 'grenzen', 'blind': E['akku_blind_platz']}
    e = {'id': d.get('id'), 'platz': 'hausakku', 'fuehrung': 'grenzen'}
    for k_ in SPEICHER_FELDER:
        e[k_] = E[k_]
    if 'floor_static_fehler' in E:
        e['floor_static_fehler'] = E['floor_static_fehler']
    kw_ = d.get('kennwerte') or {}
    e['lade_kw'], e['entlade_kw'] = (float(_VT_ANLAGE.kennwert('hausakku', k_)) if k_ in kw_ else c_ for k_, c_ in (('lade_kw', SPEICHER_P_CODE[0]), ('entlade_kw', SPEICHER_P_CODE[1])))   # AKKU_ANGABE_V1 (V156): kaputt wirft (ValueError)
    return e


def speicher_summe(E, eintraege):
    """SPEICHER_SUMME_V1: die eine Regel ueber die Liste der Hausspeicher (Kopf dieses Abschnitts). Setzt E['speicher'] und die
    Summen-Felder SPEICHER_FELDER; schreibt die zwei Leistungs-Kennwerte in P nur bei Abweichung. -> E.
    SPEICHER_FUEHRUNG_V1 (V113): in die Summe gehen nur die Eintraege mit fuehrung 'grenzen'; ein Eintrag ohne gueltige Fuehrung ist ein
    Fehler (er fiele sonst still aus der Summe)."""
    E['speicher'] = list(eintraege)
    ohne_f = [e for e in E['speicher'] if e.get('fuehrung') not in SPEICHER_FUEHRUNG]
    if ohne_f:
        raise ValueError('Speicher %s: Eintrag ohne gueltige Fuehrung (%r)' % (', '.join(str(e.get('id')) for e in ohne_f), ohne_f[0].get('fuehrung')))
    eintraege = [e for e in E['speicher'] if e['fuehrung'] == 'grenzen' and not e.get('blind')]; n = len(eintraege)   # AKKU_BLIND_V1: ohne Ladestand nicht in der Summe
    if n == 0:
        dinge_null(E, 'hausakku')
        return E
    if n == 1:   # die Summen-Felder SIND seine Felder: zugewiesen, nie gerechnet
        e = eintraege[0]
        for k_ in SPEICHER_FELDER:
            if k_ not in E or E[k_] is not e[k_]:
                E[k_] = e[k_]
        if 'floor_static_fehler' in e and E.get('floor_static_fehler') is not e['floor_static_fehler']:
            E['floor_static_fehler'] = e['floor_static_fehler']
        s_lade = e['lade_kw']; s_entl = e['entlade_kw']
    else:
        ids = ', '.join(str(e['id']) for e in eintraege)
        g = [e['kap_kwh'] * e['entlade_faktor'] for e in eintraege]   # Plan-kWh je Speicher
        s_kap = sum(e['kap_kwh'] for e in eintraege); s_g = sum(g)
        if not (s_kap > 0 and s_g > 0):
            raise ValueError('Speicher %s: Summe der Kapazitaet %s kWh -- ohne Gewicht keine Summe' % (ids, s_kap))
        mittel = lambda k_: sum(g_ * e[k_] for g_, e in zip(g, eintraege)) / s_g
        E['kap_kwh'] = s_kap; E['entlade_faktor'] = s_g / s_kap
        for k_ in SPEICHER_MITTEL:
            E[k_] = mittel(k_)
        ohne = [e for e in eintraege if e['floor_static_pct'] is None]
        if ohne:
            E['floor_static_pct'] = None
            E['floor_static_fehler'] = ('Speicher %s: %s' % (ohne[0]['id'], ohne[0].get('floor_static_fehler', 'statische Untergrenze fehlt')))[:100]
        else:
            E['floor_static_pct'] = mittel('floor_static_pct')
        st = [e['soc_stand'] for e in eintraege]
        E['soc_stand'] = None if any(t_ is None for t_ in st) else min(st)
        text = 'Summe aus %d Speichern (%s)' % (n, ids)
        E['entlade_quelle'] = text
        aus = [e for e in eintraege if str(e['haus_floor_quelle']).startswith('AUSFALL')]   # der Fehlerkanal eines Speichers bleibt vorn (main haengt ihn an den Status)
        E['haus_floor_quelle'] = (('AUSFALL: Speicher %s -- %s' % (aus[0]['id'], text)) if aus else ('OK: ' + text))[:160]
        s_lade = sum(e['lade_kw'] for e in eintraege); s_entl = sum(e['entlade_kw'] for e in eintraege)
    if s_lade != P['akku_p_max_kw']:
        P['akku_p_max_kw'] = s_lade
    if s_entl != P['akku_entlade_max_kw']:
        P['akku_entlade_max_kw'] = s_entl
    globals()['NETZLADEN_MIN_KWH'] = nl_min_kwh(s_lade) or NL_MIN_CODE_KWH   # KLEINER_AKKU_V1
    akku_zellart_setzen()   # ZELLART_V1
    return E


# ---------------- WAERME_LISTE_V1 (V116, 12.11.2026, Block U5a + U5b) ----------------
# Der Plan-Kern (_plane_kern, unveraendert) kennt die Waerme als feste Paare: Waermepumpe -> Puffer, Heizstab -> Warmwasser, Holzkessel -> Puffer,
# Solarthermie -> Puffer (eine Reihe aus dem Waermeplan); dazu das Wohnhaus als traege Masse (Raumvorschau, Estrich, Urlaub). Der Standort kann
# beliebig viele Dinge der Arten waermespeicher und waermeerzeuger haben. Der Eingang liest sie als zwei Listen und bildet daraus mit EINER Regel
# die Felder, mit denen der Kern rechnet -- dieselben Fragen an HA in derselben Reihenfolge wie V115; ein Standort mit allen Dingen (Referenzstandort) rechnet
# Bit fuer Bit wie V115.
# U5a  E['waermespeicher']: je Ding der Art waermespeicher ein Eintrag {id, platz, fuehrung, kern, ...}. fuehrung = WIE der Speicher im Kern steht:
#        'platz'   ein Puffer: gemessener Inhalt mit Bilanz und Decke (puffer_kwh, start_kwh, stopp_kwh, decke_quelle; Kennwert decke_kwh)
#        'grenze'  ein Warmwasserspeicher: Temperatur gegen die Grenze des Heizstabs (ww_c, ww_ersatz, grenze_c)
#        'masse'   ein Gebaeude mit Heizkreis: Traegheit und Raumvorschau (die Leser in main: lese_raum, lese_haus_mittel, lese_urlaub, lese_estrich)
#      Am Platz entscheidet der Platz (puffer -> platz, warmwasser -> grenze, haus und nebengebaeude -> masse), ohne Platz der Kennwert fuehrung
#      (Pflicht: was ein Speicher ist, wird nie geraten). Die Felder des Kerns gibt es je Fuehrung EINMAL -- sie gehoeren dem Ding am Kern-Platz:
#        0 Dinge am Platz  Groesse null (dinge_null 'puffer' wie V110; ohne Warmwasser rechnet der Heizstab nicht, U5b)
#        1 Ding            seine Felder unveraendert (Referenzstandort: V115)
#        ab 2              ein zweites Ding AM Platz ist ein Fehler des Standorts (ValueError mit den ids -> FEHLER, kein Plan; nie die doppelte
#                          Decke). Ein Puffer oder Warmwasserspeicher OHNE Platz hat keinen Leser (der Waermeinhalt ist kein Feld der Art): er
#                          bleibt mit 'fehler' in der Liste, der Status sagt AUSFALL mit seiner id, der Plan steht ohne ihn. Widerlegt: ein
#                          Standort mit zwei Puffern, die gemeinsam geladen werden -- dann eine Summe mit einem Feld inhalt_kwh der Art (Katalog).
#                          Eine Masse ohne Kern-Platz (Referenzstandort: das Nebengebaeude) hat keine Felder im Kern: ihr Bedarf kommt ueber den Waermeplan
#                          (Zulieferer) -- kein AUSFALL.
#      (a) Die Decke des Puffers ohne Waermepumpe und ohne Messung des Kerns ist der Kennwert decke_kwh des Puffers (vorher nur der Code-Wert
#      P['decke_kwh_fallback'], 135 kWh); P wird nur geschrieben, wenn der Kennwert davon abweicht (Referenzstandort: kein Kennwert, nie).
# U5b  E['waermeerzeuger']: je Ding der Art waermeerzeuger ein Eintrag {id, platz, fuehrung, speicher, kern, grund}. fuehrung = WIE er geplant wird:
#        'plan'         Waermepumpe: Startrahmen, Mindestlauf, Spitze (der Kern)
#        'ueberschuss'  Heizstab: Stufe aus Ueberschuss gegen die Grenze des Warmwassers (Kennwert p_kw)
#        'hand'         Holzkessel: ganze Ladungen mit Aufwand im Fenster, eine Empfehlung (Kennwert ladung_max)
#        'reihe'        Solarthermie: eine Reihe aus dem Waermeplan
#      speicher = die id des Waermespeichers, den er fuellt: der Kennwert speicher, sonst am Platz der Kern-Speicher seines Platzes (WAERME_KERN_PAAR:
#      puffer bzw. warmwasser), ohne Platz None. Eine id, die kein Waermespeicher des Standorts ist, ist ein Fehler (ValueError -> kein Plan).
#      Die Regel: ein Paar rechnet der Kern genau dann, wenn der Erzeuger an seinem Kern-Platz steht und sein Speicher das Ding am Kern-Platz des
#      Paars ist (kern True). Sonst:
#        ohne Speicher        gesperrt, im Status ('nicht geplant: <id> ohne Speicher'; (b) -- vorher nur 'waermepumpe ohne puffer'): ein Erzeuger
#                             AM Platz, dessen Kern-Speicher-Platz leer ist (der Standort hat keinen Speicher fuer ihn)
#        ohne Platz, ohne Kennwert speicher   AUSFALL mit der id (ein vergessener Kennwert, nie als 'ohne Speicher' gemeldet; Zweitpruefer)
#        Paar nicht im Kern   gesperrt, AUSFALL mit der id im Status (ein vorhandenes Ding, das nicht geplant wird, ist nie still; U5c)
#      Gesperrt heisst fuer den Kern: Waermepumpe sommer_block (aus, der harmlose Grundzustand; ihre Fuehler werden gelesen wie V115), Heizstab
#      P['ohm_p_kw'] 0 und Warmwasser voll ohne Lesen, Holzkessel P['holz_ladung_max'] 0, Solarthermie die Reihe 0. (c) Die zwei Nullschalter
#      von dinge_null sind Kennwerte: p_kw am Heizstab, ladung_max am Holzkessel (P nur bei Abweichung; Referenzstandort: keine Kennwerte, nie).
#      Ohne Ding am Platz solarthermie ist die Solar-Reihe 0 (Groesse null), auch wenn der Waermeplan eine traegt.
# Die Listen gehen nicht nach HA und nicht in die Plan-Datei; der Mitschnitt traegt sie. Die Mechanik des SG-Ready-Heizkurven-Tricks ist der Stellweg
# der Waermepumpe (Ausgang) und bleibt unberuehrt. Kein Schalter; Rueckweg: ein --zurueck e1411a.
WAERMESPEICHER_FUEHRUNG = ('platz', 'grenze', 'masse')
WAERMESPEICHER_PLATZ = {'puffer': 'platz', 'warmwasser': 'grenze', 'haus': 'masse', 'nebengebaeude': 'masse'}
WAERMESPEICHER_KERN = ('puffer', 'warmwasser', 'haus')   # die Plaetze, deren Felder der Kern liest (je einer Fuehrung)
WAERMESPEICHER_KENNWERTE = {'fuehrung': None, 'decke_kwh': 'platz', 'start_kwh': 'platz', 'stopp_kwh': 'platz', 'hoehe_oben_pct': 'platz', 'hoehe_oben_mitte_pct': 'platz', 'hoehe_mitte_pct': 'platz', 'hoehe_mitte_unten_pct': 'platz', 'hoehe_unten_pct': 'platz', 'verlust_kw_k': 'masse', 'heizwaerme_kwh_jahr': 'masse', 'heizgrenze_c': 'masse', 'vorlauf_frost_c': 'masse', 'raum_max_c': 'masse', 'raum_soll_c': 'masse', 'raum_min_c': 'masse', 'heizpause': 'masse', 'ww_max_c': 'grenze',
                            'volumen_l': ('grenze', 'platz'), 'max_c': ('grenze', 'platz'), 'zapf_kwh_tag': None, 'zapf_profil': None, 'personen': 'grenze', 'soll_c': 'grenze', 'min_c': 'grenze', 'speicher': 'platz'}   # WW_AUS_PUFFER_V1 (V156): speicher am Puffer = der Warmwasserspeicher, den er heizt   # WW_SPEICHER_V1 (V149): Groesse, Grenzen und Verbrauch des Warmwassers; zapf_* auch am Puffer (Kombispeicher)   # Kennwert -> nur bei dieser Fuehrung (None: jede); DIREKT_PAAR_V1 (V128): Verlust je Kelvin und die Obergrenzen
WAERMEERZEUGER_FUEHRUNG = ('plan', 'ueberschuss', 'hand', 'reihe')
WAERMEERZEUGER_PLATZ = {'waermepumpe': 'plan', 'heizstab': 'ueberschuss', 'holzkessel': 'hand', 'solarthermie': 'reihe'}
WAERMEERZEUGER_KENNWERTE = {'fuehrung': None, 'speicher': None, 'p_kw': 'ueberschuss', 'ladung_max': 'hand', 'min_lauf_min': 'plan', 'min_pause_min': 'plan', 'ruhe': 'plan', 'cop': 'plan', 'aufnahme_kw': 'plan', 'aufnahme_min_kw': 'plan', 'ziel_c': 'plan', 'ww_abschlag_kwh_tag': 'reihe', 'ww_bis_c': 'reihe',
                             'flaeche_m2': 'reihe', 'neigung_grad': 'reihe', 'richtung_grad': 'reihe', 'ladung_kwh': 'hand', 'brenn_h': 'hand',
                             'leistung_kw': 'hand',   # KESSEL_V1: Leistung des Holzkessels, liest nur die Anzeige; der Plan nimmt den Kennwert an und rechnet nicht damit
                             'evcc_name': None}   # evcc_name (EVCC_WELCHER_V1, P1-B41): liest nur der Treiber; ohne ihn hier stand jedes Haus mit der Waermepumpe an evcc ganz ohne Plan   # WF_ANGABE_V1 (V156): Solarflaeche und Holzladung des Standorts   # WW_SPEICHER_V1 (V149): + der Tagesabschlag der Solarthermie (Vorgabe P)   # PAAR_KERN_V1 (V117): + Mindestlauf und Pause der Waermepumpe; DIREKT_PAAR_V1 (V128): + cop, aufnahme_kw
WAERME_KERN_PAAR = {'waermepumpe': 'puffer', 'heizstab': 'warmwasser', 'holzkessel': 'puffer', 'solarthermie': 'puffer'}   # Erzeuger-Platz -> Speicher-Platz im Kern
# WW_SPEICHER_V1 (V149, 20.12.2026, BAU_2026-12-69 Stufe 1): ein Erzeuger traegt im Kennwert speicher eine Liste von Speicher-ids mit Vorrang (Text,
#   durch Komma getrennt, z. B. 'warmwasser,puffer'): was der erste bis zu seiner Grenze nicht nimmt, geht an den naechsten. Ohne Kennwert gilt sein
#   Kern-Paar (WAERME_KERN_PAAR) als Kette mit einem Glied -- der Referenzstandort rechnet Byte fuer Byte wie V148. Der Kern rechnet die Ketten aus
#   WAERME_KERN_KETTEN (Plaetze der Speicher in Reihenfolge); jede andere Kette ist 'Paar nicht im Kern' wie bisher (gesperrt, AUSFALL mit der id).
WAERME_KERN_KETTEN = {'waermepumpe': (('puffer',), ('warmwasser', 'puffer')),   # WP_WW_V1: die WP laedt Warmwasser mit Vorrang (Umschaltventil) und den Puffer
                      'heizstab': (('warmwasser',), ('puffer',)),
                      'holzkessel': (('puffer',), ('warmwasser', 'puffer')),
                      'solarthermie': (('puffer',), ('warmwasser', 'puffer'), ('warmwasser',))}


WW_ZAPF_PROFILE = {'gleich': (), 'morgens': ((6, 9),), 'abends': ((18, 22),), 'morgens_abends': ((6, 9), (18, 22))}   # WW_SPEICHER_V1: Stunden [von, bis) in Ortszeit
WW_ZAPF_FENSTER_ANTEIL = 0.5   # WW_SPEICHER_V1: so viel des Tagesverbrauchs faellt in die gewaehlten Stunden (der Rest gleich ueber die anderen) -- eine Regel, die die Einrichtung im Klartext nennt
WW_KWH_JE_L_K = 1.163 / 1000.0   # WW_SPEICHER_V1: Waermekapazitaet von Wasser, kWh je Liter und Kelvin
_WW_KW_PLATZ = {'volumen_l': 'warmwasser', 'max_c': 'warmwasser', 'zapf_kwh_tag': 'warmwasser', 'personen': 'warmwasser', 'soll_c': 'warmwasser', 'min_c': 'warmwasser', 'ww_abschlag_kwh_tag': 'solarthermie', 'ww_bis_c': 'solarthermie',
                'vorlauf_frost_c': 'haus', 'heizwaerme_kwh_jahr': 'haus', 'heizgrenze_c': 'haus', 'flaeche_m2': 'solarthermie', 'neigung_grad': 'solarthermie', 'richtung_grad': 'solarthermie', 'ladung_kwh': 'holzkessel', 'brenn_h': 'holzkessel'}   # WF_ANGABE_V1 (V156): die ersten fuenf liest nur waermefelder.py
WW_HOLZ = True   # WW_WIRKT_V1 (V151): Warmwasser unter min_c zaehlt fuer das Holz-Signal, wenn der Kessel das Warmwasser laedt (aus: wie V150)
WW_MIN_C = 45.0   # WW_WIRKT_V1 (V151): Vorgabe der Mindesttemperatur -- Duschen um 40 C plus Mischverlust; Einstellung je Standort (Kennwert min_c)
WW_KWH_JE_PERSON_TAG = 5.82 / 3.5   # WW_SPEICHER_V1: DIN 4708 Bedarfskennzahl -- 5,82 kWh je Tag fuer die Normwohnung mit 3,5 Personen (nur Zapfen, ohne Verlust des Speichers)


def _ww_bereich(name, platz=None):
    """WW_SPEICHER_V1: -> (min, max) des Kennwerts name aus dem Katalog (plaetze.<platz>.kennwerte, eine Wahrheit mit pruefe()). ValueError ohne Bereich.
    PUFFER_LITER_V1 (V156): platz = der Platz des Dings, wenn der Katalog den Kennwert dort eigens nennt (Puffer: volumen_l, max_c), sonst der des Warmwassers."""
    pl_ = platz if platz in ('puffer',) and name in ('volumen_l', 'max_c') else _WW_KW_PLATZ[name]
    b = ((((_VT_ANLAGE.katalog().get('plaetze') or {}).get(pl_) or {}).get('kennwerte') or {}).get(name) or {}).get('bereich')
    if not (isinstance(b, list) and len(b) == 2):
        raise ValueError('Kennwert %s: der Katalog nennt keinen Bereich' % name)
    return float(b[0]), float(b[1])


def ww_zapf_stunden(kwh_tag, profil):
    """WW_SPEICHER_V1: -> 24 Werte kWh je Stunde (Ortszeit 0..23), Summe kwh_tag. gleich: kwh_tag/24 je Stunde; sonst WW_ZAPF_FENSTER_ANTEIL in den
    Stunden des Profils, der Rest gleich ueber die uebrigen. Rein."""
    fe = WW_ZAPF_PROFILE[profil or 'gleich']
    if not fe:
        return [kwh_tag / 24.0] * 24
    drin = [any(a <= h < b for a, b in fe) for h in range(24)]
    n_in = sum(drin)
    return [kwh_tag * WW_ZAPF_FENSTER_ANTEIL / n_in if d else kwh_tag * (1.0 - WW_ZAPF_FENSTER_ANTEIL) / (24 - n_in) for d in drin]


def ww_zapf_tag(ww_):
    """WW_SPEICHER_V1: der Tagesverbrauch des Warmwassers (kWh) aus dem Eintrag -- Kennwert zapf_kwh_tag, sonst Kennwert personen x DIN 4708, sonst None."""
    if 'zapf_kwh_tag' in ww_:
        return ww_['zapf_kwh_tag']
    if 'personen' in ww_:
        return ww_['personen'] * WW_KWH_JE_PERSON_TAG
    return None


WW_VERLUST = True   # BOILER_VERLUST_V1 (V167): Rueckweg sed -i 's/^WW_VERLUST = True/WW_VERLUST = False/' (Ordner v168, diese Datei), dann wie V166


def ww_verlust_tag(ww_):
    """BOILER_VERLUST_V1: was der Boiler am Tag von selbst verliert (kWh): 12 + 5,93 x Liter^0,4 Watt, die schlechteste Ausfuehrung der Klasse B des EU-Etiketts fuer Warmwasserspeicher
    (Verordnung (EU) 812/2013, Anhang II), bei 300 Litern 1,7 kWh. Die Personenzahl und die Vorgabe von 6 kWh zaehlen nur das Zapfen: der Boiler wurde frueher kalt als geplant, und die
    angesagte Zeit fuers Holz rueckte jede Stunde vor. 0.0, wo der Verbrauch in kWh angegeben ist (dort gehoert der Verlust dazu, so fragt es der Katalog) und wo weder Personen noch Groesse
    angegeben sind (Referenzstandort: sein Verbrauch ist gemessen). Rein."""
    if not WW_VERLUST or 'zapf_kwh_tag' in ww_ or not ('personen' in ww_ or 'volumen_l' in ww_):
        return 0.0
    return (12.0 + 5.93 * float(ww_.get('volumen_l') or WW_FREMD_L) ** 0.4) * 24.0 / 1000.0


def solar_ohne_abschlag(sp, er):
    """SOLAR_EINMAL_V1 (24.12.2026, Entwurf E9 F2): Die Solarthermie heizt nur den Puffer. Gehoert ihr Ertrag dann ganz ihm? Der Tagesabschlag (6 kWh 'WW zuerst') beschreibt den
    Referenzstandort, dessen Kollektoren vorher das Warmwasser heizen. Anderswo fehlte das Warmwasser damit zweimal: Es steht schon im Bedarf des Puffers (Kombispeicher, Boiler am
    Puffer) oder am Erzeuger, der den Boiler zuerst laedt (Waermepumpe, Holz), oder es gibt keines im Plan. True auch an jedem Standort, der die Vorlage puffer.inhalt_kwh als fehlend
    nennt (ein Haus aus der Einrichtung: dort steht, wohin die Kollektoren heizen). Der Kennwert ww_abschlag_kwh_tag geht vor. Liest nur, wirft nie."""
    ids = {str(e['id']): e for e in sp}
    ww_ = any(e['platz'] == 'warmwasser' for e in sp)
    if not SOLAR_EINMAL:
        return False
    if not ww_ or any(e['platz'] == 'puffer' and 'zapf_kwh_tag' in e for e in sp) or ww_aus_puffer(sp, er):
        return True
    if any(e['kern'] and e['platz'] in ('waermepumpe', 'holzkessel') and ids[str((e.get('kette') or [e['speicher']])[0])]['platz'] == 'warmwasser' for e in er):
        return True
    try:
        return 'puffer.inhalt_kwh' in _VT_ANLAGE.ohne_vorlage()
    except Exception:
        return False   # im Zweifel wie bisher (vorsichtig: weniger Sonne)


def ww_felder(E, sp, er):
    """WW_SPEICHER_V1 (V149): aus den Listen die Felder, mit denen der Kern das Warmwasser rechnet -> E. Setzt nur, was der Standort sagt:
    E['ww_kette'] {Erzeuger-Platz: Plaetze der Speicher} fuer jeden Erzeuger im Kern mit einer Kette aus mehr als einem Glied oder einem anderen
    Speicher als seinem Paar; E['ww_zapf_h'] (24 kWh/h) nur mit Kennwert zapf_kwh_tag, personen, zapf_profil oder volumen_l am Warmwasser (mit dem Verlust, ww_verlust_tag); E['kombi_zapf_h'] mit
    zapf_kwh_tag am Puffer; P['ww_kwh_je_k'] aus volumen_l (nur bei Abweichung); E['ww_max_c'] (Kennwert max_c; ohne: die Grenze des Heizstabs),
    E['ww_abschlag'] (Kennwert der Solarthermie). Der Referenzstandort ohne Kennwerte: nichts davon."""
    am = {e['platz']: e for e in sp if e['platz'] is not None}
    ww_ = am.get('warmwasser'); pu_ = am.get('puffer')
    ids = {str(e['id']): e for e in sp}
    kette = {}
    for e in er:
        if not e['kern'] or e['platz'] is None:
            continue
        pl_ = tuple(ids[x_]['platz'] for x_ in (e.get('kette') or [e['speicher']]))
        if pl_ != (WAERME_KERN_PAAR[e['platz']],):
            kette[e['platz']] = pl_
        if e['platz'] == 'solarthermie' and 'ww_abschlag_kwh_tag' in e and e['ww_abschlag_kwh_tag'] != P['solar_abschlag_kwh_tag']:
            P['solar_abschlag_kwh_tag'] = e['ww_abschlag_kwh_tag']   # die Platz-Bilanz und solar_plan lesen P (eine Stelle)
        if e['platz'] == 'solarthermie' and 'ww_abschlag_kwh_tag' not in e and pl_ == ('puffer',) and solar_ohne_abschlag(sp, er):
            P['solar_abschlag_kwh_tag'] = 0.0   # SOLAR_EINMAL_V1
    if kette:
        E['ww_kette'] = kette
        if kette.get('solarthermie', ('puffer',))[0] == 'warmwasser':   # Solar fuellt das Warmwasser im Kern selbst: kein Tagesabschlag im Plan (nie doppelt)
            E['ww_solar_brutto'] = True
            _sol = next(e for e in er if e['platz'] == 'solarthermie')
            if 'ww_bis_c' in _sol: E['ww_solar_bis_c'] = _sol['ww_bis_c']   # SOLAR_WW_BIS_V1 (V156): Umschaltventil oder Thermostat -- darueber geht die Sonne in den Puffer, auch wenn Holz oder Heizstab das Warmwasser heisser machen
            if 'ww_abschlag_kwh_tag' not in _sol and ww_ is not None and (ww_zapf_tag(ww_) is not None or ww_verlust_tag(ww_) > 0.0):   # die Platz-Bilanz (gemessen) zieht als Abschlag den Tagesverbrauch des Warmwassers ab
                P['solar_abschlag_kwh_tag'] = (ww_zapf_tag(ww_) if ww_zapf_tag(ww_) is not None else P['ww_abfluss_kwh_h'] * 24.0) + ww_verlust_tag(ww_)
    if ww_ is not None:
        if 'volumen_l' in ww_:
            k_ = ww_['volumen_l'] * WW_KWH_JE_L_K
            if k_ != P['ww_kwh_je_k']:
                P['ww_kwh_je_k'] = k_
        vl_ = ww_verlust_tag(ww_)
        if ww_zapf_tag(ww_) is not None or 'zapf_profil' in ww_ or vl_ > 0.0:
            E['ww_zapf_h'] = [x_ + vl_ / 24.0 for x_ in ww_zapf_stunden(ww_zapf_tag(ww_) if ww_zapf_tag(ww_) is not None else P['ww_abfluss_kwh_h'] * 24.0, ww_.get('zapf_profil'))]
        if 'max_c' in ww_:
            E['ww_max_c'] = ww_['max_c']
        if 'soll_c' in ww_:
            E['ww_soll_c'] = ww_['soll_c']
        if 'min_c' in ww_:
            E['ww_min_c'] = ww_['min_c']   # WW_WIRKT_V1 (V151): die Mindesttemperatur des Standorts (sonst WW_MIN_C)
    if pu_ is not None and 'zapf_kwh_tag' in pu_:   # Kombispeicher: das Warmwasser wird im Puffer bereitet, sein Verbrauch zaehlt zum Puffer
        E['kombi_zapf_h'] = ww_zapf_stunden(pu_['zapf_kwh_tag'], pu_.get('zapf_profil'))
    if ww_aus_puffer(sp, er):   # WW_AUS_PUFFER_V1 (V156)
        E['ww_aus_puffer'] = True
        if ww_ is None or 'volumen_l' not in ww_: P['ww_kwh_je_k'] = WW_FREMD_L * WW_KWH_JE_L_K   # WW_VORSICHT_V1
    return E


HEIZSTAB_GRENZE = True     # HEIZSTAB_GRENZE_V1 (31.12.2026): bis zu welcher Temperatur der Heizstab heizt, steht im Geraet; der Plan liest es dort, statt eine feste Zahl anzunehmen. Rueckweg: HEIZSTAB_GRENZE = False


def heizstab_grenze(ha):
    """HEIZSTAB_GRENZE_V1 -> die Temperaturgrenze (Grad C), die das Geraet am Platz heizstab an seinem Schalter meldet (temperatur_max_erlaubt; temperatur_max ist waehrend einer Sperre
    abgesenkt), sonst None: dann gilt P['ohm_grenze_c']. Wirft nie."""
    if not HEIZSTAB_GRENZE: return None
    try:
        for d_ in _VT_ANLAGE.dinge():
            if d_.get('platz') != 'heizstab' or not isinstance(d_.get('geraet'), dict): continue
            for k_ in (d_['geraet'].get('schalten') or {}).get('kontakte') or ():
                a_ = ha.state(k_['entity']).get('attributes') or {}; v_ = a_.get('temperatur_max_erlaubt')
                if v_ is not None and 30.0 <= float(v_) <= 90.0: return float(v_)
    except Exception: pass
    return None


def ww_kern(E, q):
    """WW_SPEICHER_V1: -> die Groessen des Warmwassers fuer einen Lauf des Kerns ueber die Viertel q. ab_q = Verbrauch je Viertel (kWh): mit
    E['ww_zapf_h'] je Ortsstunde / 4, sonst je Viertel der Ausdruck von V148 (P['ww_abfluss_kwh_h'] * DT_H); kombi_q dasselbe fuer den Puffer
    (Kombispeicher) oder None; max_c = Kennwert max_c, sonst die Grenze des Heizstabs; solar_ww/holz_ww = die Kette beginnt mit dem Warmwasser;
    puffer_rest = Solar/Holz geben den Rest an den Puffer; heizstab_puffer = der Heizstab heizt den Puffer. Rein bis auf E und P."""
    k_ = E.get('ww_kette') or {}
    zh = E.get('ww_zapf_h'); kz = E.get('kombi_zapf_h')
    if zh is not None:
        ab_q = [zh[t_.astimezone(TZ).hour] * DT_H for t_ in q]
    else:
        ab_q = [P['ww_abfluss_kwh_h'] * DT_H] * len(q)
    _hsg = E['hs_grenze_c'] if E.get('hs_grenze_c') is not None else P['ohm_grenze_c']   # HEIZSTAB_GRENZE_V1
    d_ = {'ab_q': ab_q, 'kombi_q': [kz[t_.astimezone(TZ).hour] * DT_H for t_ in q] if kz is not None else None,
            'max_c': E['ww_max_c'] if E.get('ww_max_c') is not None else max(_hsg, min(WW_HOLZ_MAX_C, puffer_max_c(E) - WW_ABSTAND_K)) if k_.get('holzkessel', ('puffer',))[0] == 'warmwasser' else _hsg,   # WW_HOLZ_MAX_V1 (V156)
            'hs_grenze_c': min(_hsg, E['ww_max_c']) if E.get('ww_max_c') is not None else _hsg,   # der Heizstab nie ueber max_c
            'hs_kappe': E.get('ww_max_c') is not None or P['ww_kwh_je_k'] != _P_CODE['ww_kwh_je_k'],   # V156: auch mit Angabe volumen_l -- ein grosser Heizstab schoesse in einem kleinen Speicher sonst im letzten Viertel weit ueber die Grenze
            'solar_ww': k_.get('solarthermie', ('puffer',))[0] == 'warmwasser' and bool(E.get('wf_solar_brutto')),   # ohne brutto ist der Abschlag schon abgezogen: dann wie V148
            'holz_ww': k_.get('holzkessel', ('puffer',))[0] == 'warmwasser',
            'solar_rest': 'puffer' in k_.get('solarthermie', ('puffer',)), 'holz_rest': 'puffer' in k_.get('holzkessel', ('puffer',)),
            'heizstab_puffer': k_.get('heizstab') == ('puffer',),
            'wp_ww': k_.get('waermepumpe', ('puffer',))[0] == 'warmwasser' and not E.get('wp_gesperrt') and E.get('wp_angehalten') is None,   # WP_WW_V1: die WP haelt das Warmwasser auf soll_c (ihre eigene Regelung); gesperrt (SG4 tot) wie V149
            'soll_c': E.get('ww_soll_c') if E.get('ww_soll_c') is not None else P['ohm_grenze_c']}
    _sw = SOLAR_WARM and d_['solar_ww'] and E.get('ww_max_c') is None and E.get('ww_c') is not None and not E.get('ww_ersatz')   # SOLAR_WARM_V1: ohne Angabe max_c; nur, wo jemand den Boiler misst (WW_VORSICHT_V1)
    _smx = max(d_['max_c'], WW_SOLAR_MAX_C) if _sw else d_['max_c']
    d_['solar_max_c'] = min(_smx, E['ww_solar_bis_c']) if E.get('ww_solar_bis_c') is not None else _smx   # SOLAR_WW_BIS_V1 (V156)
    d_['min_c'] = E.get('ww_min_c') if E.get('ww_min_c') is not None else WW_MIN_C   # WW_WIRKT_V1 (V151)
    d_['aus_puffer'] = bool(E.get('ww_aus_puffer')) and not d_['wp_ww']; d_['wp_puffer'] = False; d_['oben_min'] = d_['oben_soll'] = None; d_['soll_max'] = d_['soll_c']; d_['wp_dusch'] = d_['wp_ww']; d_['wp_oben'] = _lau = _hz = False   # WW_AUS_PUFFER_V1 (V156)
    if d_['aus_puffer'] or kz is not None:   # das Duschwasser haengt am Puffer: so warm muss er oben sein (oben_min: es reicht noch, oben_soll: Ziel), hoechstens so warm, wie seine Erzeuger ihn machen
        _wk = k_.get('waermepumpe', ('puffer',)); d_['wp_puffer'] = paar(E, 'plan')['im_kern'] and not E.get('wp_gesperrt') and E.get('wp_angehalten') is None and (_wk[0] == 'puffer' or (kz is not None and 'puffer' in _wk))
        _mx = puffer_max_c(E); _r = E.get('ziel_sicher_c', E['ziel_c']) if d_['wp_puffer'] else _mx   # LADEZIEL_VORLAUF_V1
        _rh = _r - 0.5 * STOPP_FREMD_K + 1.0 if d_['wp_puffer'] and unten_netto(E) and P['holz_ladung_max'] <= 0 else _r   # WW_HALTBAR_V1 (V163): so warm haelt die Waermepumpe den vollen Puffer wirklich (sein Mittel liegt 2,5 K unter dem Ladeziel), und 1 K darunter muss reichen. Die Untergrenze lag vorher genau an dem, was sie gerade noch schafft: sie lief die ganze Nacht aus dem Netz, und das Duschwasser wurde davon kaum waermer. Gibt es Holz am Puffer, bleibt die Grenze: das macht es waermer
        _lau = _r - WW_ABSTAND_K < WW_DUSCH_C - 1e-9; _hz = _lau and d_['wp_puffer'] and P['holz_ladung_max'] > 0 and ((d_['holz_rest'] and _mx - WW_ABSTAND_K >= WW_DUSCH_C + 2.0 - 1e-9) or (d_['holz_ww'] and kz is None)); d_['wp_oben'] = d_['wp_puffer'] and not _lau; d_['wp_dusch'] = d_['wp_ww'] or d_['wp_oben']   # WW_LAU_V1: wp_oben = sie macht den Puffer oben warm genug zum Duschen, wp_dusch = Puffer oder Speicher
        if d_['aus_puffer']:
            if E.get('ww_max_c') is None and (E.get('ww_ersatz') or E.get('ww_c') is None): d_['max_c'] = min(d_['max_c'], d_['soll_c'])   # WW_VORSICHT_V1: ohne eigenen Fuehler sieht niemand, wie warm das Holz ihn wirklich macht -- hoechstens seine Ladetemperatur (vorher 70 C: das Haus hatte 52, das Duschwasser wurde kalt)
            d_['soll_max'] = min(d_['soll_c'], _mx - WW_ABSTAND_K); d_['soll_c'] = min(d_['soll_c'], _r - WW_ABSTAND_K)   # soll_max: so warm wird der Speicher, wenn Holz oder Sonne den Puffer ueber das Ladeziel der Waermepumpe heben
        if kz is not None:
            d_['oben_soll'] = min(WW_MIN_C + 2.0 * WW_ABSTAND_K, _r); d_['oben_min'] = min(WW_MIN_C + WW_ABSTAND_K, _rh - 2.0) if not _hz else WW_DUSCH_C + WW_ABSTAND_K - 2.0
        if _lau and not _hz: d_['lau'] = {'bis_c': round(_r - WW_ABSTAND_K, 1), 'quelle_c': round(_r, 1), 'von': 'wp' if d_['wp_puffer'] else 'puffer', 'sonne': P['ohm_p_kw'] > 0 or ((d_['solar_ww'] or d_['solar_rest']) and any(x_ > 0.0 for x_ in (E.get('wf_solar_brutto') or E.get('wf_solar') or ())))}   # WW_LAU_V1: niemand hier macht es warm genug zum Duschen -- der Plan sagt es
    d_['boden'] = d_['soll_c'] if (d_['wp_ww'] or d_['aus_puffer']) else 20.0   # WP_WW_V1: darunter faellt das Warmwasser nie (mit WP am Warmwasser haelt sie soll_c)
    if _hz and d_['aus_puffer'] and d_['min_c'] > WW_DUSCH_C - 2.0:
        d_['min_c'] = WW_DUSCH_C - 2.0; d_['min_gekappt'] = E.get('ww_min_c') is not None   # WW_LAU_V1: 2 K darunter reicht noch, wie bei jedem anderen Ladeziel (sonst springt der Plan zwischen 44 und 45 C von Holz auf die Waermepumpe)
    _wtop = (d_['soll_c'] if not _hz else d_['soll_max']) if (d_['wp_ww'] or d_['aus_puffer']) else d_['max_c']   # WW_WIRKT_V1: so warm machen es die Erzeuger hoechstens -- min_c darueber waere ein Dauer-Alarm ohne Ausweg
    if d_['aus_puffer'] and not _hz: _wtop = min(_wtop, _rh - WW_ABSTAND_K)   # WW_HALTBAR_V1
    if d_['min_c'] > _wtop - 2.0: d_['min_c'] = _wtop - 2.0; d_['min_gekappt'] = True   # Widerspruch in den Angaben: 2 K unter dem Erreichbaren, im Attribut genannt
    if d_['aus_puffer']:
        d_['oben_soll'] = max(d_['oben_soll'] or 0.0, d_['soll_c'] + WW_ABSTAND_K); d_['kombi_min'] = d_['oben_min']; d_['oben_min'] = max(d_['oben_min'] or 0.0, d_['min_c'] + WW_ABSTAND_K)   # beides an einem Puffer: das Waermere
    d_['oben_wp'] = d_['oben_min'] if not _lau or not d_['wp_puffer'] or d_['oben_min'] is None else min(d_['oben_min'], E.get('ziel_sicher_c', E['ziel_c']) - 2.0)   # WW_LAU_V1: worauf die Waermepumpe achten kann
    return d_


# ---------------- WW_AUS_PUFFER_V1 (V156, 22.12.2026): das Duschwasser haengt am Puffer, auch im Sommer ----------------
# Zwei Bauarten, die es in sehr vielen Haeusern gibt: ein eigener Warmwasserspeicher, den eine Ladepumpe oder ein Waermetauscher aus dem Puffer heizt
# (Kennwert speicher am Puffer = die id des Warmwasserspeichers), und der Kombispeicher (Kennwert zapf_kwh_tag am Puffer, WW_SPEICHER_V1). Bis V155 kannte
# der Plan den ersten Fall gar nicht, und in beiden stand die Waermepumpe den ganzen Sommer ('kein Waermebedarf'): kein Duschwasser im Plan.
# Jetzt: (1) der Speicher zieht seinen Verbrauch aus dem Puffer, hoechstens bis WW_ABSTAND_K unter 'Puffer oben' (Kern, je Viertel); (2) 'Puffer oben' ist eine
# eigene Groesse (puffer_oben_start/_weiter): beim Laden steigt sie bis zur Temperatur des Erzeugers, beim Entnehmen bleibt sie, bis die warme Zone auf
# WW_ZONE (WW_ZONE_HEIZ, solange das Haus heizt) geschrumpft ist -- der Anfang kommt vom Fuehler, jeder Lauf rechnet neu; (3) ohne Heizbedarf laedt die Waermepumpe nur so viel, wie das Duschwasser
# fuer gut einen Tag braucht (sommer_decke), nicht den ganzen Puffer; (4) reicht es laenger als WW_LUECKE_H nicht und faellt es dabei tief (WW_LUECKE_K), ist das eine Luecke wie beim Heizen:
# Holz, oder ein Netz-Block, wo der Standort Netz fuer die Waermepumpe erlaubt. Ein Standort ohne diese Kennwerte (Referenzstandort) rechnet wie V155.
# (5) unter WW_DUSCH_C ist es kein Duschwasser (WW_LAU_V1). Gesetzt, nicht gemessen: WW_ABSTAND_K, WW_ZONE, WW_LUECKE_H, WW_LUECKE_K, WW_DUSCH_C (WW_ZONE_HEIZ kommt aus einer Messung). Widerlegt, wenn an einem Haus mit Fuehlern an Puffer oben und Warmwasser der Speicher nach
# einem Lauf dauerhaft mehr als 8 K unter 'Puffer oben' bleibt (Abstand zu klein) oder 'Puffer oben' schon faellt, waehrend der Plan sie noch haelt (Zone zu klein).
WW_FREMD_L = 300.0      # WW_VORSICHT_V1: ein Warmwasserspeicher am Puffer ohne Angabe volumen_l. Die 500 l des Referenzstandorts kuehlen halb so schnell aus: ohne eigenen Fuehler hielt der Plan ihn zu lange fuer warm. Gesetzt, nicht gemessen
WW_ABSTAND_K = 5.0      # der Warmwasserspeicher (bzw. das gezapfte Wasser) wird so viel kaelter als der Puffer oben
WW_ZONE = 0.5           # so klein wird die warme Zone (Anteil des Puffers) ohne Heizkreis, bevor der Puffer oben kaelter wird (gesetzt)
WW_ZONE_HEIZ = 0.66     # dasselbe, solange das Haus heizt: der Heizkreis mischt mehr -- aus HOLZ_SCHICHT_P10 (Referenzstandort, 90 % der Messwerte liegen besser): Inhalt / (k x (oben - Bezug)) = 0,64 bis 0,69 bei 30 bis 70 kWh
WW_LUECKE_H = 4.0       # so lange darf das Duschwasser unter der Mindesttemperatur liegen, bevor der Plan Holz oder Netz dafuer nimmt ...
WW_LUECKE_K = 5.0       # ... und nur, wenn es dabei so weit darunter faellt (45 -> 40 C: keine warme Dusche mehr), bei einer kleineren Mindesttemperatur weniger: ww_luecke_k. Vorher zaehlte auch die Menge (ein Drittel des
                        # Tagesbedarfs unter der Mindesttemperatur): acht Stunden bei 43 C riefen im Juni eine ganze Holzladung, obwohl die Sonne am Mittag gereicht haette (Nachmessung 22.12.)
WW_LUECKE_NETZ_H = 2.0  # WW_NETZ_STRENG_V1 (V160): darf die Waermepumpe Netz nehmen und gibt es kein Holz, reichen zwei Stunden, in denen es unter WW_DUSCH_C faellt. Gesetzt (Mass der Nachmessung: hoechstens zwei Stunden unter 40 C)
WW_RAND_K = 0.5         # WW_STRENG_HOLZ_V1 (V163): so genau rechnet der Plan nicht. Er sah das Duschwasser die ganze Nacht bei 40,04 C und startete nicht, im Haus waren es 39,6. Gesetzt
_WW_LAUF = (1.0, 0.5, 4.0)   # WW_LAUF_V1 (V161): laeuft sie schon, hoert sie nur auf, wenn das Duschwasser deutlich reicht -- eine Stunde (statt WW_LUECKE_NETZ_H) auf halbem Weg zwischen Mindesttemperatur und WW_DUSCH_C genuegt,
                        # solange die Strecke in den naechsten vier Stunden beginnt. Mit einer Schwelle fuer An und Aus endete der Lauf, sobald der Plan knapp reichte, und begann eine halbe Stunde spaeter neu (10 Starts in 30 h). Gesetzt
WW_DUSCH_C = 40.0       # WW_LAU_V1 (V156): darunter ist es kein Duschwasser. Haelt eine Waermepumpe am Puffer ein kleineres Ladeziel (Fussbodenheizung, 35 C), macht es das Holz am selben Puffer warm (ab hier eine Luecke); gibt es keins,
                        # sagt der Plan, wie warm es hoechstens wird (out['ww']['lau']). Vorher galt 2 K unter dem Ladeziel als warm genug: 48 h 25 C und kein Wort (Nachmessung 22.12.)
WW_SOLAR_MAX_C = 60.0   # SOLAR_WARM_V1 (24.12.2026, Entwurf E9 F1): so warm macht die Sonne den Boiler ohne Angabe max_c. Vorher galt die Grenze des Heizstabs (52 C) -- genau dort haelt ihn die Waermepumpe, fuer die Sonne war nie Platz (gemessen: 16 kWh Sonne am Tag sparten 0,0 statt 5,7 kWh Strom in 48 h). Gesetzt, eher zu niedrig; widerlegt, wenn ein Boiler mit Sonne an klaren Sommertagen kaelter bleibt
SOLAR_WARM = True       # Rueckweg: False -- wieder die Grenze des Heizstabs
SOLAR_EINMAL = True     # SOLAR_EINMAL_V1: Rueckweg False -- der Tagesabschlag gilt wieder ueberall (solar_ohne_abschlag)
WW_HOLZ_MAX_C = 70.0    # WW_HOLZ_MAX_V1 (V156): so warm macht ein Holzkessel, der zuerst das Warmwasser laedt, den Speicher ohne Angabe max_c (Referenzstandort gemessen: 37 -> 72 C); vorher galt die Grenze des Heizstabs (52 C) und der Plan rief zu frueh nach Holz


def ww_luecke_k(min_c):
    """WW_AUS_PUFFER_V1 -> um so viel darf das Duschwasser unter die Mindesttemperatur fallen, bevor es eine Luecke ist: bis 2 K unter WW_DUSCH_C, mindestens 2 K, hoechstens WW_LUECKE_K. Rein."""
    return min(WW_LUECKE_K, max(2.0, min_c - (WW_DUSCH_C - 2.0)))


WW_KLEIN = 0.25          # WW_KLEIN_V1 (V163): so viel vom Platz eines Mindestlaufs reicht fuer einen Lauf, ohne den der Boiler am Puffer zu kalt wuerde. Gesetzt, nicht gemessen
WW_DIREKT_MAX = 40       # WW_DIREKT_V1 (V163): so viele Laeufe sucht ein Plan hoechstens fuer den Boiler (48 h)


def ww_direkt_an(k_):
    """WW_DIREKT_V1 (V163): ein Boiler, den die Waermepumpe selbst laedt -> (ab dieser Temperatur laesst der Plan nachladen, so kalt soll er nicht werden). Nachgeladen wird 5 K unter soll_c (so weit
    laesst ihn auch ihr eigener Regler fallen), moeglichst 1 K ueber WW_DUSCH_C, nie ueber der Mindesttemperatur; zu kalt ist er knapp ueber WW_DUSCH_C, bei einem kleinen soll_c 1 K darunter. Vorher sah der Plan
    diesen Boiler immer auf soll_c und nannte nur den Puffer voll: er fiel nachts und abends auf 36 C. Rein."""
    an = min(k_['min_c'], max(k_['soll_c'] - WW_LUECKE_K, min(WW_DUSCH_C + 1.0, k_['soll_c'] - 4.0)))
    return an, min(an - 1.0, WW_DUSCH_C + 0.5)


def ww_kalt_ab(reihe, grenze, tief, frei=()):
    """WW_SIGNAL_V1 (V156): das erste Viertel einer Strecke, in der das Duschwasser lang (WW_LUECKE_H) UND tief (tief K) unter der Grenze liegt -- dieselbe Regel, nach der der
    Kern Holz oder Netz dafuer nimmt; sonst None. frei = Viertel, in denen niemand duscht (Urlaub). Rein."""
    a = None; t = 0.0
    for k, w in enumerate(reihe):
        if w < grenze - 1e-9 and k not in frei:
            if a is None: a = k; t = 0.0
            t = max(t, grenze - w)
            if (k - a + 1) * DT_H >= WW_LUECKE_H - 1e-9 and t >= tief - 1e-9: return a
        else: a = None
    return None


def ww_aus_puffer(sp, er):
    """WW_AUS_PUFFER_V1: heizt der Puffer den Warmwasserspeicher (Kennwert speicher am Puffer), und heizt ein Erzeuger im Kern den Puffer? Rein."""
    pu_ = next((e for e in sp if e['platz'] == 'puffer'), None)
    if pu_ is None or 'heizt' not in pu_:
        return False
    return any(e['kern'] and e['platz'] is not None and str(pu_['id']) in [str(x_) for x_ in (e.get('kette') or [e['speicher']])] for e in er)


WW_MERK_SONNE = 0.8     # WW_MERK_SONNE_V1 (V163): ohne Fuehler im Boiler zaehlt nur so viel der vorhergesagten Sonne. Brachte sie 30 % weniger, hielt der Plan ihn die ganze Nacht fuer 2,7 K waermer, als er war, und startete zu spaet. Gesetzt
WW_MERK_MAX_H = 48.0   # so lange nach dem letzten Lauf gilt der gemerkte Stand des Warmwassers noch


def ww_merker(E, jetzt, alt, oben_c):
    """WW_MERKER_V1 (V156): wie warm ist der Warmwasserspeicher am Puffer? Mit Fuehler sein Wert. Ohne (lesbaren) Fuehler der Stand vom vorigen Lauf (alt, raum.json: ww_c, stand)
    minus dem, was seitdem gezapft wurde, plus Sonne und Abbrand, wo die Kette sie zuerst hierher gibt; mindestens so warm, wie der Puffer ihn jetzt macht. Kuehlt der Puffer ueber
    Nacht aus, bleibt das Duschwasser warm -- vorher kuehlte es in der Rechnung mit, und der Plan rief 15 h zu frueh Holz. -> C oder None (haengt nicht am Puffer). Rein."""
    if not E.get('ww_aus_puffer'):
        return None
    if E.get('ww_c') is not None and not E.get('ww_ersatz'):
        return float(E['ww_c'])
    k_ = ww_kern(E, [jetzt]); kk = P['ww_kwh_je_k']; unten = max(20.0, min(k_['soll_max'], oben_c - WW_ABSTAND_K))
    try:
        ww = float(alt['ww_c']); t = parse_iso(alt['stand']).astimezone(dt.timezone.utc); h = (jetzt - t).total_seconds() / 3600.0   # echte Zeit, nicht die Wanduhr (Zeitumstellung)
    except Exception:   # kein Merker (erster Lauf, Datei von vorher): wie warm der Puffer ihn jetzt macht
        return unten
    if not (0.0 <= h <= WW_MERK_MAX_H and 0.0 <= ww <= 100.0):
        return unten
    for quelle, da, mx in (('wf_solar_brutto', k_['solar_ww'], k_['solar_max_c']), ('wf_abbrand', k_['holz_ww'], k_['max_c'])):
        if da and E.get(quelle):
            x_ = float(E[quelle][0] or 0.0) - (E['wf_solar_q'] * max(0.0, ww - E['wf_solar_unten'][0]) if quelle == 'wf_solar_brutto' and E.get('wf_solar_unten') else 0.0)   # SOLAR_BOILER_V1
            if quelle == 'wf_solar_brutto': x_ *= WW_MERK_SONNE
            ww = max(ww, min(mx, ww + max(0.0, x_) * min(h, 1.0) / kk))
    while h > 1e-9:   # je Ortsstunde ihr Verbrauch
        x = min(h, DT_H); ww -= (E['ww_zapf_h'][t.astimezone(TZ).hour] if E.get('ww_zapf_h') else P['ww_abfluss_kwh_h']) * x / kk; t += dt.timedelta(hours=x); h -= x
    return max(unten, ww)


WW_OHNE_FUEHLER = True    # WW_OHNE_FUEHLER_V1 (V166): Rueckweg sed -i 's/^WW_OHNE_FUEHLER = True/WW_OHNE_FUEHLER = False/' (Ordner v168, diese Datei), dann wie V165
WW_BLIND_WAERME = 0.67    # so viel von dem, was die Waermepumpe liefert, zaehlt als im Boiler angekommen: ihr Lauf darf dann gut die Haelfte laenger dauern als gerechnet. Ist er frueher voll, hoert sie von selbst auf. Gesetzt


# WW_STEHT_V1 (01.01.2027, frischer Blick 20): faellt der Fuehler im Boiler aus, zeigt Home Assistant manchmal seine letzte Zahl weiter (Batterie leer, Funk weg). Stand er auf 52 Grad, lud die App nicht mehr
#   nach, und am naechsten Morgen war die Dusche kalt. Jetzt rechnet sie daneben mit, wie warm das Wasser ohne Fuehler waere (ww_merker_direkt). Haette er sich laengst bewegen muessen, gilt die Rechnung,
#   bis er wieder etwas anderes zeigt. Ein Fuehler, der 'oben' heisst, sitzt oft nur in der Mitte, und in manchem Boiler mischt sich das Wasser: er zaehlt als Mitte. Rueckweg: WW_STEHT = False
WW_STEHT = True
WW_STEHT_H = 8.0          # eine Nacht ohne Duschen aendert manchen Fuehler nicht
WW_STEHT_KALT_C = 12.0    # so kalt kommt das Wasser aus der Leitung
WW_STEHT_LANG_H = 12.0    # danach zaehlt auch ein Fuehler in der Mitte wie einer ganz unten
WW_STEHT_TAG_H = 24.0     # so lange zeigt keiner dieselbe Zahl, auch wenn niemand duscht: ein sehr gut gedaemmter Boiler verliert am Tag mehr als ein Grad. Zaehlt er groeber, entsprechend laenger
WW_STEHT_K = 5.0          # so viel weiter muss der Boiler abgekuehlt sein, als bis das kalte Wasser von unten den Fuehler erreicht


def ww_haengt(eid, c):
    """WW_STEHT_V1 -> True: der Fuehler im Boiler haengt auf c (gemerkt in raum_fortschreiben, raum.json). Wirft nie."""
    try:
        with open(os.path.join(OUTDIR, 'raum.json')) as fh_: return WW_STEHT and puffer_rechner().haengt_seit(json.load(fh_), eid, c) is not None
    except Exception: return False


def ww_geheizt(E, jetzt, lauf, grob):
    """WW_STEHT_V1 -> kann seit dem vorigen Lauf etwas den Boiler geheizt haben? Mehrmals am Tag wieder voll geladen, zeigt ein guter Fuehler, der nur ganze Grad zaehlt, tagelang dieselbe Zahl. Die
    Waermepumpe laedt ihn nach ihrem eigenen Regler mit, auch wenn sie fuers Haus laeuft. Sitzt ein Heizstab darin, dessen Leistung niemand misst, zaehlen nur feine Fuehler: bei ihnen saehe man es."""
    k_ = ww_kern(E, [jetzt]); stab = (E.get('ww_kette') or {}).get('heizstab', ('warmwasser',))[0] == 'warmwasser'
    return bool(lauf or E.get('verdichter') or E.get('wp_meldung_tot') or 'warmwasser' in (E.get('nachgeheizt') or {}) or k_['solar_ww'] and E['wf_solar_brutto'][0] > 0.0 or k_['holz_ww'] and E['wf_abbrand'][0] > 0.0
                or stab and (grob > 0.5 if E.get('stab_kw', 0.0) is None else E.get('stab_kw', 0.0) > 0.0))


def ww_steht(E, jetzt, alt, lauf, wp_th_h, selbst):
    """WW_STEHT_V1 -> was raum.json dazu merkt: ww_blind [C am Fuehler, seit (s), C ohne ihn gerechnet, laedt, K allein durch Stillstand, kleinster Schritt K] und, haengt er, steht {Sensor: [C, seit]}
    samt ww_c, mit dem der naechste Lauf weiterrechnet. Ob wirklich jemand geduscht hat, weiss die Rechnung nicht: Dazu muss er schon durch den Stillstand weiter gefallen sein, oder ein Tag ist um.
    Im Urlaub und sobald etwas den Boiler geheizt haben kann (ww_geheizt), faengt das Zaehlen neu an."""
    c = float(E['ww_c']); um = jetzt.timestamp(); b = (alt or {}).get('ww_blind'); S = puffer_rechner(); grob = float(b[5]) if b else S.RUHE_GROB_K; gleich = bool(b) and abs(b[0] - c) <= S.GLEICH_K
    if b and not gleich: grob = min(grob, max(0.1, abs(b[0] - c)))
    if not gleich or im_urlaub(E, jetzt) or ww_geheizt(E, jetzt, lauf or alt.get('lauf'), grob): return {'ww_blind': [c, um, c, bool((alt or {}).get('ww_laedt')), 0.0, grob]}
    w, laedt = ww_merker_direkt(E, jetzt, dict(alt, ww_c=b[2], ww_laedt=b[3]), lauf, wp_th_h, selbst); dt_h = max(0.0, min(WW_MERK_MAX_H, (jetzt - parse_iso(alt['stand'])).total_seconds() / 3600.0))
    h = S.HOEHE['unten' if E['ww_von'] == ent_o('ww.unten_c') else 'mitte']; fall = b[4] + dt_h * S.ruhe_verlust_h(P['ww_kwh_je_k']) * max(0.0, c - S.STEH_C); std = (um - b[1]) / 3600.0; neu = {'ww_blind': [c, b[1], round(w, 2), laedt, round(fall, 4), grob]}
    if std >= WW_STEHT_H and c - w > WW_STEHT_K + (0.0 if std >= WW_STEHT_LANG_H else (1.0 - h) * max(0.0, c - WW_STEHT_KALT_C)) and (fall >= S.RUHE_SCHRITTE * grob or std >= WW_STEHT_TAG_H * max(1.0, grob)):
        neu.update(steht={E['ww_von']: [c, b[1]]}, ww_c=round(w, 2))
    return neu


def ww_merker_direkt(E, jetzt, alt, lauf, wp_th_h, selbst):
    """WW_OHNE_FUEHLER_V1 (V166): wie warm ist ein Boiler, den die Waermepumpe selbst laedt und den niemand misst? Der Stand vom vorigen Lauf (alt, raum.json: ww_c, ww_laedt, lauf)
    minus dem ueblichen Verbrauch (ww_merker), plus ihre Waerme (wp_th_h, kWh je Stunde bei soll_c). Ohne Vorgeschichte soll_c: bis eben regelte sie selbst. Braucht das Haus Waerme, laedt
    sie ihn erst, wenn er so weit abgekuehlt ist wie im Plan (ww_direkt_an), dann bis soll_c. Ruht das Haus, laeuft sie nur fuer ihn, und hoert sie von selbst auf (selbst), ist er voll.
    Vorher galt er in jedem Plan neu als voll: ruhte das Haus, kam nie ein Lauf, die App liess die Waermepumpe gesperrt, und das Duschwasser wurde kalt. -> (C, laedt gerade). Rein."""
    k_ = ww_kern(E, [jetzt]); soll = k_['soll_c']
    try:
        ww = float(alt['ww_c']); h = (jetzt - parse_iso(alt['stand'])).total_seconds() / 3600.0
    except Exception:
        return soll, False
    if not (0.0 <= h <= WW_MERK_MAX_H and 0.0 <= ww <= 100.0):
        return soll, False
    ruht = haus_ruht(E); laedt = ruht or bool(alt.get('ww_laedt')) or ww <= ww_direkt_an(k_)[0]
    ww = min(ww_merker(dict(E, ww_c=None, ww_aus_puffer=True), jetzt, alt, 0.0), max(ww, soll))   # Sonne und Holz zaehlen hoechstens bis Soll: wie warm sie ihn wirklich machen, sieht niemand (wie WW_VORSICHT_V1)
    if alt.get('lauf') and laedt and ww < soll:
        ww = min(soll, ww + WW_BLIND_WAERME * max(0.0, wp_th_h) * min(h, 1.0) / P['ww_kwh_je_k'])
        if ruht and not lauf and selbst: ww = soll
    return ww, bool(lauf and laedt and ww < soll - 1e-9)


def ww_abfluss_h(E, t, h=None):
    """WW_AUS_PUFFER_V1: was das Duschwasser in der Ortsstunde von t (oder h) aus dem Puffer zieht (kWh/h) -- Kombispeicher oder eigener Speicher am Puffer, sonst 0.0. Rein."""
    h = t.astimezone(TZ).hour if h is None else h
    x_ = E['kombi_zapf_h'][h] if E.get('kombi_zapf_h') else 0.0
    if E.get('ww_aus_puffer'):
        x_ += E['ww_zapf_h'][h] if E.get('ww_zapf_h') else P['ww_abfluss_kwh_h']
    return x_


def nachgeheizt():
    """NACHGEHEIZT_V1 (V157): welchen geplanten Waermespeicher haelt hier auch etwas von selbst warm, das die App nicht plant (Therme, Fernwaerme, eine Waermepumpe mit eigener Regelung)?
    -> {'puffer'|'warmwasser': Name}, aus nur_gezeigt des Standorts (haelt, nach). Dort fehlt nie Waerme: ohne erlaubtes Netz fuer die Waermepumpe faellt der Speicher im Plan nicht unter seine
    Grenze, und niemand soll einheizen. Mit Netz nach Preis haelt die Waermepumpe ihn wie bisher, die andere Heizung springt nur ein. Wirft nie."""
    try:
        L = _VT_ANLAGE.nur_gezeigt() if hasattr(_VT_ANLAGE, 'nur_gezeigt') else []
        je = {str(d_.get('id')): d_.get('platz') for d_ in _VT_ANLAGE.dinge()}; r = {}
        for x_ in L:
            for y_ in (x_['nach'] if x_['haelt'] is True else ()):
                p_ = y_ if y_ in ('puffer', 'warmwasser') else je.get(y_)
                if p_ in ('puffer', 'warmwasser') and hat_platz(p_): r.setdefault(p_, str(x_['name']))
        return r
    except Exception:
        return {}


def haus_ruht(E):
    """WW_AUS_PUFFER_V1: braucht das Haus keine Heizwaerme? Die Sommer-Sperre der Waermepumpe (E['sommer_block'] steht auch, wo es keine gibt oder sie gesperrt ist -- dann sagt
    sie nichts ueber den Sommer) oder kein Bedarf im ganzen Horizont. Rein."""
    if E.get('sommer_block') and not E.get('wp_gesperrt') and not E.get('sg4_tot') and paar(E, 'plan')['im_kern']:
        return True
    return not (E.get('bedarf_heute', 0) > 0 or sum(E.get('wf_bedarf') or []) > 0)


def puffer_max_c(E):
    """WW_AUS_PUFFER_V1: so warm machen Holz, Heizstab und Solar den Puffer (Angabe max_c, sonst PUFFER_MAX_C)."""
    return P['holz_t_bezug_c'] + E['puffer_max_kwh'] / P['holz_kwh_je_k'] if E.get('puffer_max_kwh') is not None else PUFFER_MAX_C


def puffer_oben_start(E, p0, zone):
    """WW_AUS_PUFFER_V1 -> (Puffer oben C, Zone, Anteil): der Fuehler (E['kurve'].oben_c), ohne ihn die Schichtung aus HOLZ_SCHICHT_P10; nie unter dem Mittel. Anteil =
    so viel des Puffers ist so warm wie oben (Inhalt / Inhalt bei ueberall oben), Zone = ab da faellt oben (hoechstens zone; ist sie schon kleiner, die von jetzt). Rein."""
    k_ = P['holz_kwh_je_k']; b_ = P['holz_t_bezug_c']; p0 = max(0.0, p0); kv = E.get('kurve')
    o = kv.get('oben_c') if isinstance(kv, dict) else None
    if o is None: o = bild_oben(E)   # PUFFER_BILD_V1
    o = max(b_ + p0 / k_, float(o) if o is not None else b_ + p0 / k_ + holz_schicht_k(p0))
    an = min(1.0, max(0.15, p0 / (k_ * (o - b_)))) if o > b_ + 1.0 else 1.0
    return o, min(zone, an), an


def puffer_oben_weiter(o, p0, p1, quelle_c, zone):
    """WW_AUS_PUFFER_V1: 'Puffer oben' nach einem Viertel, in dem der Inhalt von p0 auf p1 geht (kWh ueber dem Bezug). Laden: oben steigt mit dem Anteil der warmen
    Zone bis quelle_c, danach waechst die Zone. Entnehmen: oben bleibt, bis die Zone auf zone geschrumpft ist. Nie unter dem Mittel. Rein."""
    k_ = P['holz_kwh_je_k']; b_ = P['holz_t_bezug_c']; p0 = max(0.0, p0); p1 = max(0.0, p1)
    if p1 >= p0:
        an = min(1.0, max(zone, p0 / (k_ * (o - b_)))) if o > b_ + 0.5 else 1.0
        o = max(o, min(quelle_c, b_ + p1 / (k_ * an)))
    else:
        o = min(o, b_ + p1 / (k_ * zone))
    return max(o, b_ + p1 / k_)


PUFFER_SCHICHTEN = 6      # PUFFER_SCHICHTEN_V1: vier reichen nicht (17 % der Viertel mehr als 2 K zu warm), zwoelf bringen nichts dazu (300 Zufallshaeuser)
WP_HUB_K = 6.0            # um so viel macht eine Waermepumpe das Wasser aus dem Puffer je Durchlauf waermer
HEISS_LADE_K = 30.0       # Holz, Sonne, Heizstab: mindestens so viel waermer als unten kommt das Wasser zurueck, und nie kaelter als oben. Gesetzt, nicht gemessen


def puffer_schichten_start(oben_c, mitte_c, unten_c, p0):
    """PUFFER_SCHICHTEN_V1 -> der Puffer von oben nach unten (C), im Mittel p0 (kWh ueber dem Bezug): oben wie puffer_oben_start, unten der Fuehler (ohne ihn gespiegelt), die Mitte ohne Fuehler aus dem Inhalt. Rein."""
    m = P['holz_t_bezug_c'] + max(0.0, p0) / P['holz_kwh_je_k']; o = max(m, oben_c); u = min(m, float(unten_c) if unten_c is not None else 2.0 * m - o)
    x = min(o, max(u, float(mitte_c) if mitte_c is not None else 3.0 * m - o - u)); n = PUFFER_SCHICHTEN
    return puffer_schichten_mittel([(o, x, u)[k * 3 // n] for k in range(n)], m)


def puffer_schichten_mittel(T, m):
    """im Mittel m, ohne dass oben anders wird, solange es unten reicht: was fehlt oder zu viel ist, tragen erst die Schichten darunter (sie bleiben zwischen Bezug und oben). Rein."""
    T = list(T); n = len(T); fehlt = (m - sum(T) / n) * n; lo = min(P['holz_t_bezug_c'], min(T)); o = T[0]
    for _ in range(4):
        if -1e-9 < fehlt < 1e-9: break
        L = [k for k in range(1, n) if T[k] < o - 1e-9] if fehlt > 0 else [k for k in range(1, n) if T[k] > lo + 1e-9]
        if not L: break
        je = fehlt / len(L)
        for k in L: x = T[k] + je; x = x if x > lo else lo; x = x if x < o else o; fehlt -= x - T[k]; T[k] = x
    je = fehlt / n
    return sorted([x + je for x in T], reverse=True)


def puffer_schichten_weiter(T, p1, wp_kwh, wp_ziel_c, heiss_kwh, heiss_c, ruecklauf_c):
    """PUFFER_SCHICHTEN_V1: der Puffer nach einem Viertel, an dessen Ende p1 (kWh ueber dem Bezug) darin sind. Die Waermepumpe zieht Wasser unten ab und bringt es WP_HUB_K waermer zurueck (hoechstens wp_ziel_c); es legt
    sich dorthin, wo es gleich warm ist. Ist der Puffer unten kalt, wird es oben also nicht waermer, solange das Haus oben zapft. Andere Waerme kommt heiss an. Was danach mehr da ist als p1, hat das Haus oben
    entnommen; sein Wasser kommt mit ruecklauf_c unten zurueck. Rein.
    Ein Plan ruft es zwei Millionen Mal: deshalb an Ort und Stelle gerechnet (SCHICHTEN_SCHNELL_V1), Zahl fuer Zahl wie mit neuen Listen."""
    n = len(T); c = P['holz_kwh_je_k'] / n; b_ = P['holz_t_bezug_c']; p0 = c * sum([x - b_ for x in T]); T = list(T); p1 = max(0.0, p1)
    aus = p0 + wp_kwh + heiss_kwh - p1
    if aus < 0.0: heiss_kwh -= aus; aus = 0.0   # mehr darin, als hineinging: der Rueckfall-Erzeuger hat aufgefuellt
    for g, hub, zmax in ((wp_kwh, WP_HUB_K, wp_ziel_c), (heiss_kwh, None, heiss_c)):
        for _ in range(40):
            if g <= 1e-6: break
            u = T[-1]; t = min(zmax, u + hub if hub is not None else max(T[0], u + HEISS_LADE_K))
            if t - u < 0.2: break
            f = min(0.5, g / (c * (t - u))); g -= f * c * (t - u); a = 1.0 - f; j = 0
            while j < n - 1 and T[j] >= t: j += 1
            T[j:] = [x * a + y * f for x, y in zip(T[j:], [t] + T[j:])]   # jede Schicht bekommt den alten Wert der darueber
    for _ in range(40):
        d = T[0] - ruecklauf_c
        if aus <= 1e-6 or d <= 0.2: break
        f = min(0.5, aus / (c * d)); aus -= f * c * d; a = 1.0 - f
        T = [x * a + y * f for x, y in zip(T, T[1:] + [ruecklauf_c])]
    return puffer_schichten_mittel(T, b_ + p1 / P['holz_kwh_je_k'])


def sommer_decke(decke, ziel_oben, anteil, tag_kwh, schicht=False):
    """WW_AUS_PUFFER_V1: so weit laedt die Waermepumpe den Puffer, wenn das Haus keine Waerme braucht: oben auf ziel_oben (mit der Schichtung von jetzt, mindestens
    die Zone), dazu der Verbrauch eines Tages und ein Lauf, der sich lohnt. Nie ueber der Decke. Rein."""
    x = max(WW_ZONE, anteil) * P['holz_kwh_je_k'] * max(0.0, ziel_oben - P['holz_t_bezug_c']) + tag_kwh + P['raum_min_kwh']
    if schicht: x = max(x, P['holz_kwh_je_k'] * max(0.0, ziel_oben - 0.5 * STOPP_FREMD_K - P['holz_t_bezug_c']))   # PUFFER_SCHICHTEN_V1: oben wird es erst so warm, wenn unten nur noch der Hub der Waermepumpe fehlt; der Puffer liegt dann im Mittel 2,5 K darunter
    return min(decke, x)


def ww_vorschau(ww0, solar, abbrand, wwk, n, kalt=None):
    """WW_SPEICHER_V1: das Warmwasser allein ueber den Horizont, ohne Heizstab -- Solar zuerst, dann ein laufender Abbrand, bis max_c, je Viertel der
    Verbrauch ab (nicht unter 20 C wie der Kern). -> (solar ins WW, abbrand ins WW, solar in den Puffer, abbrand in den Puffer), je eine Liste (None,
    wo der Eingang None ist). Ohne Puffer in der Kette geht der Rest verloren (der Kollektor stagniert). Der Heizstab bleibt aussen: die Vorschau
    ueberschaetzt den Platz im Warmwasser und gibt dem Puffer eher zu wenig (vorsichtig). kalt (SOLAR_BOILER_V1, V160) = (C je Viertel, kWh je Viertel und K,
    Zufluss netto je Viertel): gegen diese Temperatur ist die Solar-Reihe gerechnet; der Boiler ist waermer, der Kollektor verliert mehr. Was dabei verloren geht, bekommt auch
    der Puffer nicht. Reicht die Sonne fuer den Boiler gar nicht, laedt sie den kaelteren Puffer -- mit dem geeichten Zufluss (solar_kwh, mit dem Abschlag fuer
    schwache Tage), nicht mit brutto. Rein."""
    kk = P['ww_kwh_je_k']; mx = wwk['max_c']; ms = wwk.get('solar_max_c', mx); ww = float(ww0) if ww0 is not None else mx   # SOLAR_WW_BIS_V1 (V156): die Sonne hoechstens bis solar_max_c
    s_ww = [0.0] * n if solar is not None else None; a_ww = [0.0] * n if abbrand is not None else None
    s_p = list(solar) if solar is not None else None; a_p = list(abbrand) if abbrand is not None else None
    for i in range(n):
        for zu_, an_, rp_, rest_, mx_ in ((solar, s_ww, s_p, wwk['solar_rest'], ms), (abbrand, a_ww, a_p, wwk['holz_rest'], mx)):
            if zu_ is None:
                continue
            da_ = max(0.0, zu_[i] - kalt[1] * max(0.0, ww - kalt[0][i])) if kalt is not None and zu_ is solar else max(0.0, zu_[i])
            pl_ = max(0.0, (mx_ - ww) * kk); x = min(da_, pl_); ww += x / kk; an_[i] = x
            rp_[i] = 0.0 if not rest_ else (zu_[i] - x) if da_ == max(0.0, zu_[i]) else min(zu_[i], kalt[2][i]) if da_ <= 0.0 else zu_[i] * (1.0 - x / da_)   # ist der Boiler voll, laedt der Rest der Zeit den kaelteren Puffer
        ww = max(wwk.get('boden', 20.0), ww - wwk['ab_q'][i] / kk)   # WP_WW_V1: mit WP am Warmwasser nie unter soll_c (sonst 20 C wie V149)
    return s_ww, a_ww, (s_p if s_p is not None else solar), (a_p if a_p is not None else abbrand)


def ww_nachlade(ww0, s_ww, a_ww, wwk, n):
    """WP_WW_V1: was die WP je Viertel ins Warmwasser geben muss, damit es auf soll_c bleibt (kWh) -- nach Solar und Abbrand aus ww_vorschau
    (s_ww/a_ww oder None) und dem Verbrauch; Waerme ueber soll_c verbraucht sich zuerst. Der Heizstab bleibt aussen (vorsichtig: eher zu viel WP). Rein."""
    kk = P['ww_kwh_je_k']; so = wwk['soll_c']; ww = float(ww0) if ww0 is not None else so; aus = []
    for i in range(n):
        ww += ((s_ww[i] if s_ww is not None else 0.0) + (a_ww[i] if a_ww is not None else 0.0)) / kk - wwk['ab_q'][i] / kk
        x = max(0.0, (so - ww) * kk); ww += x / kk; aus.append(x)
    return aus


def ww_braucht_fuehler(sp, er):
    """WW_SPEICHER_V1: liest der Kern den Fuehler des Warmwassers? Ja, sobald ein Erzeuger im Kern das Warmwasser in seiner Kette hat (V148: genau
    der Heizstab an seinem Warmwasser -- dort dieselbe Antwort)."""
    ids = {str(e['id']): e for e in sp}
    if ww_aus_puffer(sp, er):   # WW_AUS_PUFFER_V1 (V156): der Puffer heizt es
        return True
    return any(e['kern'] and e['platz'] is not None and any(ids[x_]['platz'] == 'warmwasser' for x_ in (e.get('kette') or [e['speicher']])) for e in er)


def _waerme_fuehrung(d, je_platz, erlaubt, was):
    """WAERME_LISTE_V1: die Fuehrung eines Dings -> str. Am Platz der Platz (ein Kennwert fuehrung dort muss derselbe sein, nie still ueberstimmt),
    ohne Platz der Kennwert fuehrung (Pflicht). ValueError mit der id sonst."""
    kw = d.get('kennwerte') or {}; p_ = d.get('platz')
    if p_ is not None:
        w = je_platz.get(p_)
        if w is None:
            raise ValueError('%s %s: Platz %s hat keine Fuehrung' % (was, d.get('id'), p_))
        if 'fuehrung' in kw and kw['fuehrung'] != w:
            raise ValueError('%s %s am Platz %s: Kennwert fuehrung = %r, der Platz sagt %s' % (was, d.get('id'), p_, kw['fuehrung'], w))
        return w
    w = kw.get('fuehrung')
    if not isinstance(w, str) or w not in erlaubt:
        raise ValueError('%s %s ohne Platz: Kennwert fuehrung = %r -- erwartet %s' % (was, d.get('id'), w, ' oder '.join(erlaubt)))
    return w


def _waerme_kennwerte(d, fuehrung, erlaubt, was):
    """WAERME_LISTE_V1: die Kennwerte eines Dings pruefen -> {name: wert} (nur die erlaubten, je Fuehrung). ValueError mit der id bei einem
    unbekannten Namen, einem Kennwert einer anderen Fuehrung oder einer Zahl ausserhalb (decke_kwh > 0, p_kw > 0, ladung_max ganze Zahl >= 0)."""
    kw = d.get('kennwerte') or {}; did = d.get('id')
    for k_ in sorted(kw):
        if k_ not in erlaubt:
            raise ValueError('%s %s: unbekannter Kennwert %s (erlaubt: %s)' % (was, did, k_, ', '.join(sorted(erlaubt))))
        if erlaubt[k_] is not None and fuehrung not in (erlaubt[k_] if isinstance(erlaubt[k_], tuple) else (erlaubt[k_],)):   # PUFFER_LITER_V1 (V156): auch mehrere Fuehrungen
            raise ValueError('%s %s: Kennwert %s gilt nur fuer fuehrung %s (hier %s)' % (was, did, k_, ' oder '.join(erlaubt[k_]) if isinstance(erlaubt[k_], tuple) else erlaubt[k_], fuehrung))
    for k_, ok_, soll_ in (('decke_kwh', lambda w: w > 0, 'eine Zahl > 0'), ('start_kwh', lambda w: w > 0, 'eine Zahl > 0'), ('stopp_kwh', lambda w: w > 0, 'eine Zahl > 0'), ('p_kw', lambda w: w > 0, 'eine Zahl > 0'),
                           ('ladung_max', lambda w: float(w).is_integer() and w >= 0, 'eine ganze Zahl >= 0'),
                           ('min_lauf_min', lambda w: float(w).is_integer() and 15 <= w <= NETZ_WP_MAX_H * 60 and w % 15 == 0, 'ganze Minuten, ein Vielfaches von 15, 15 bis %d' % (NETZ_WP_MAX_H * 60)),   # PAAR_KERN_V1 (V117): der Kern rechnet in Vierteln; hoechstens ein Netz-Block (Zweitpruefer: 1440 liefe still)
                           ('min_pause_min', lambda w: float(w).is_integer() and 0 <= w <= NETZ_WP_MAX_H * 60 and w % 15 == 0, 'ganze Minuten, ein Vielfaches von 15, 0 bis %d' % (NETZ_WP_MAX_H * 60))):
        if k_ in kw:
            w = kw[k_]
            if isinstance(w, bool) or not isinstance(w, (int, float)) or math.isnan(w) or math.isinf(w) or not ok_(w):
                raise ValueError('%s %s: Kennwert %s = %r -- erwartet %s' % (was, did, k_, w, soll_))
    if 'ruhe' in kw: ruhe_pruefen(kw['ruhe'], '%s %s' % (was, did))   # RUHE_V1 (V167)
    if 'heizpause' in kw: ruhe_pruefen(kw['heizpause'], '%s %s' % (was, did), 'heizpause')   # HEIZPAUSE_V1: der Waermeplan (waermefelder.py) legt den Bedarf in die Stunden danach
    for k_ in sorted(set(kw) & set(_DIREKT_KW_PLATZ)):   # DIREKT_PAAR_V1 (V128): die Kennwerte des Paars ohne Puffer -- der Bereich steht nur im Katalog (eine Wahrheit mit pruefe())
        b_ = _direkt_bereich(k_); w = kw[k_]
        if isinstance(w, bool) or not isinstance(w, (int, float)) or math.isnan(w) or math.isinf(w) or not (b_[0] <= w <= b_[1]):
            raise ValueError('%s %s: Kennwert %s = %r -- erwartet eine Zahl von %g bis %g' % (was, did, k_, w, b_[0], b_[1]))
    if 'speicher' in kw and (not isinstance(kw['speicher'], str) or not kw['speicher'] or not all(x.strip() for x in kw['speicher'].split(','))
                             or len(set(x.strip() for x in kw['speicher'].split(','))) != len(kw['speicher'].split(','))):   # WW_SPEICHER_V1: auch eine Liste mit Vorrang, ohne Luecke und ohne Doppel
        raise ValueError('%s %s: Kennwert speicher = %r -- erwartet die id eines Waermespeichers (mehrere mit Komma, erste zuerst)' % (was, did, kw['speicher']))
    if fuehrung == 'masse' and ('zapf_kwh_tag' in kw or 'zapf_profil' in kw):   # WW_SPEICHER_V1: Verbrauch nur am Warmwasser oder am Puffer (Kombispeicher)
        raise ValueError('%s %s: Kennwert zapf_* gilt nur am Warmwasser oder am Puffer' % (was, did))
    if 'zapf_profil' in kw and kw['zapf_profil'] not in WW_ZAPF_PROFILE:   # WW_SPEICHER_V1
        raise ValueError('%s %s: Kennwert zapf_profil = %r -- erwartet %s' % (was, did, kw['zapf_profil'], ' oder '.join(sorted(WW_ZAPF_PROFILE))))
    for k_ in _WW_KW_PLATZ:   # WW_SPEICHER_V1: der Bereich steht nur im Katalog (eine Wahrheit mit pruefe())
        if k_ in kw:
            b_ = _ww_bereich(k_, 'puffer' if fuehrung == 'platz' else None); w = kw[k_]
            if isinstance(w, bool) or not isinstance(w, (int, float)) or math.isnan(w) or math.isinf(w) or not (b_[0] <= w <= b_[1]):
                raise ValueError('%s %s: Kennwert %s = %r -- erwartet eine Zahl von %g bis %g' % (was, did, k_, w, b_[0], b_[1]))
    if 'zapf_profil' in kw and 'zapf_kwh_tag' not in kw and 'personen' not in kw and fuehrung != 'grenze':   # WW_SPEICHER_V1: am Puffer (Kombi) braucht das Profil den Verbrauch
        raise ValueError('%s %s: Kennwert zapf_profil braucht zapf_kwh_tag (Kombispeicher)' % (was, did))
    return dict(kw)


def _waerme_dinge(art, plaetze):
    """WAERME_LISTE_V1: die Dinge einer Art, die hier gelten: jedes ohne Platz und jedes an einem Platz, den hat_platz() besetzt nennt (eine Frage,
    eine Stelle -- wie hausspeicher_dinge). Nennt hat_platz einen Kern-Platz besetzt, an dem dinge() kein Ding fuehrt (nur im gestellten Selbsttest:
    dort sind Plaetze und Dinge getrennt gestellt), steht der Platz selbst als Ding da (id = Platz, keine Kennwerte -- wie dinge_aus_zuordnung)."""
    r = [d_ for d_ in _VT_ANLAGE.dinge(art) if d_.get('platz') is None or hat_platz(d_['platz'])]
    da = set(d_['platz'] for d_ in r if d_.get('platz') is not None)
    for p_ in plaetze:
        if p_ not in da and hat_platz(p_):
            r.append({'id': p_, 'art': art, 'platz': p_, 'text': '', 'rollen': {}, 'kennwerte': {}})
    return r


def waerme_liste():
    """WAERME_LISTE_V1: -> (speicher, erzeuger) dieses Standorts, je eine Liste von Eintraegen in der Reihenfolge von dinge() -- am Standort gefragt,
    keine Frage an HA. Ob ein Ding am Kern-Platz steht, sagt hat_platz() (eine Frage, eine Stelle; wie hausspeicher_dinge). Wirft ValueError mit den
    ids bei: unbekannter oder fehlender Fuehrung, falschem Kennwert, zwei Dingen an einem Kern-Platz, einem Erzeuger mit einer speicher-id, die kein
    Waermespeicher ist. Die Eintraege tragen hier nur, was der Standort sagt; die gelesenen Felder haengt waerme_felder() an."""
    sp = []; er = []; kw_je = {}
    for d_ in _waerme_dinge('waermespeicher', WAERMESPEICHER_PLATZ):
        p_ = d_.get('platz')
        f_ = _waerme_fuehrung(d_, WAERMESPEICHER_PLATZ, WAERMESPEICHER_FUEHRUNG, 'Waermespeicher')
        kw_ = _waerme_kennwerte(d_, f_, WAERMESPEICHER_KENNWERTE, 'Waermespeicher')
        e = {'id': d_.get('id'), 'platz': p_, 'fuehrung': f_, 'kern': p_ in WAERMESPEICHER_KERN}
        if 'decke_kwh' in kw_:
            e['decke_kwh'] = float(kw_['decke_kwh'])
        for k_ in ('verlust_kw_k', 'raum_max_c', 'ww_max_c', 'volumen_l', 'max_c', 'zapf_kwh_tag', 'personen', 'soll_c', 'min_c'):   # DIREKT_PAAR_V1 (V128); WW_SPEICHER_V1 (V149): + Warmwasser
            if k_ in kw_:
                e[k_] = float(kw_[k_])
        if 'zapf_profil' in kw_:   # WW_SPEICHER_V1
            e['zapf_profil'] = kw_['zapf_profil']
        if 'speicher' in kw_:   # WW_AUS_PUFFER_V1 (V156): der Puffer heizt den Warmwasserspeicher (geprueft unten, wenn alle Speicher da sind); daneben darf er selbst zapfen (zapf_kwh_tag: Frischwasserstation, zweite Wohnung)
            e['heizt'] = kw_['speicher'].strip()
        if p_ is None and f_ != 'masse':
            e['fehler'] = 'AUSFALL: Waermespeicher %s ohne Platz: kein Leser (nicht geplant)' % e['id']
        sp.append(e)
    for d_ in _waerme_dinge('waermeerzeuger', WAERMEERZEUGER_PLATZ):
        p_ = d_.get('platz')
        f_ = _waerme_fuehrung(d_, WAERMEERZEUGER_PLATZ, WAERMEERZEUGER_FUEHRUNG, 'Waermeerzeuger')
        kw_ = _waerme_kennwerte(d_, f_, WAERMEERZEUGER_KENNWERTE, 'Waermeerzeuger')
        e = {'id': d_.get('id'), 'platz': p_, 'fuehrung': f_, 'speicher': None, 'kern': False, 'grund': None}
        kw_je[id(e)] = kw_
        for k_ in ('cop', 'aufnahme_kw', 'aufnahme_min_kw', 'ziel_c', 'ww_abschlag_kwh_tag', 'ww_bis_c', 'ladung_kwh', 'brenn_h'):   # DIREKT_PAAR_V1 (V128); WW_SPEICHER_V1 (V149): + Tagesabschlag der Solarthermie
            if k_ in kw_:
                e[k_] = float(kw_[k_])
        for k_ in ('p_kw', 'ladung_max'):
            if k_ in kw_:
                e[k_] = float(kw_[k_]) if k_ == 'p_kw' else int(kw_[k_])
        for k_, v_ in (('min_lauf_min', 'min_lauf_viertel'), ('min_pause_min', 'min_pause_viertel')):   # PAAR_KERN_V1 (V117): die Eigenschaften des Paars plan in Vierteln (paar)
            if k_ in kw_:
                e[v_] = int(kw_[k_]) // 15
        if p_ == 'waermepumpe':   # RUHE_V1 (V167)
            gs_ = geraet_schutz(d_.get('id'), bool(kw_.get('ruhe')))
            for v_, c_ in (('min_lauf_viertel', 'wp_min_lauf_viertel'), ('min_pause_viertel', 'wp_min_pause_viertel')):
                if gs_.get(v_, 0) > e.get(v_, P[c_]): e[v_] = gs_[v_]
            try:
                ru_ = ruhe_tag(kw_.get('ruhe'), gs_.get('zeitfenster'))
            except ValueError:   # das Fenster des Treibers ist kaputt: das meldet er selbst
                ru_ = ruhe_tag(kw_.get('ruhe'))
            if len(ru_) == 96: ru_ = ruhe_tag(None, gs_.get('zeitfenster'))   # Ruhe und Fenster des Treibers lassen zusammen nichts frei: dann zaehlt nur sein Fenster, sonst heizte sie nie
            if ru_:
                e['ruhe'] = ru_; fr_ = frei_am_stueck(ru_) // 15
                if e.get('min_lauf_viertel', P['wp_min_lauf_viertel']) > fr_: e['min_lauf_viertel'] = max(1, fr_)   # laenger, als am Stueck frei ist: sonst liefe sie nie
        er.append(e)
    for liste_, was_ in ((sp, 'Waermespeicher'), (er, 'Waermeerzeuger')):
        je_ = {}
        for e in liste_:
            if e['platz'] is not None:
                je_.setdefault(e['platz'], []).append(str(e['id']))
        for p_, ids_ in sorted(je_.items()):
            if len(ids_) > 1:
                raise ValueError('%s %s: %d Dinge am Platz %s: genau eines; weitere tragen platz null' % (was_, ', '.join(ids_), len(ids_), p_))
    am = {e['platz']: e for e in sp if e['platz'] is not None}; ids = {str(e['id']): e for e in sp}
    for e in sp:   # WW_AUS_PUFFER_V1 (V156): nur der Puffer heizt weiter, und nur den Speicher am Platz warmwasser
        if 'heizt' in e and (e['platz'] != 'puffer' or (ids.get(e['heizt']) or {}).get('platz') != 'warmwasser'):
            raise ValueError('Waermespeicher %s: Kennwert speicher = %r ist nicht der Warmwasserspeicher dieses Standorts (%s)' % (e['id'], e['heizt'], str((am.get('warmwasser') or {}).get('id')) if 'warmwasser' in am else 'keiner'))
    for e in er:
        kw_ = kw_je[id(e)]
        kette_ = None   # WW_SPEICHER_V1 (V149): die Speicher des Erzeugers in Vorrang-Reihenfolge (Eintraege von sp)
        if 'speicher' in kw_:
            for x_ in kw_['speicher'].split(','):
                if x_.strip() not in ids:
                    raise ValueError('Waermeerzeuger %s: Kennwert speicher = %r ist kein Waermespeicher dieses Standorts (%s)' % (e['id'], x_.strip(), ', '.join(sorted(ids)) or 'keiner'))
            kette_ = [ids[x_.strip()] for x_ in kw_['speicher'].split(',')]
            s_ = kette_[0]
        else:
            s_ = am.get(WAERME_KERN_PAAR.get(e['platz'])) if e['platz'] is not None else None
            kette_ = [s_] if s_ is not None else None
        e['speicher'] = None if s_ is None else s_['id']
        if kette_ is not None and len(kette_) > 1:   # WW_SPEICHER_V1: nur mit mehr als einem Glied (der Referenzstandort traegt das Feld nicht)
            e['kette'] = [str(x_['id']) for x_ in kette_]
        if s_ is None and e['platz'] is None:   # Nachkorrektur Zweitpruefer: ein Erzeuger ohne Platz ohne Kennwert speicher ist ein Fehler des Eintrags, nie 'ohne Speicher' (am Standort kann ein Speicher stehen)
            e['grund'] = 'ohne Platz und ohne Kennwert speicher'
        elif s_ is None:
            e['grund'] = 'ohne Speicher'
        elif e['platz'] is not None and tuple(x_['platz'] for x_ in kette_) in WAERME_KERN_KETTEN.get(e['platz'], ()) and (e['platz'] not in ('solarthermie', 'holzkessel') or 'puffer' in am):   # Solar- und Holz-Reihen rechnet der Waermeplan nur mit Puffer   # WW_SPEICHER_V1: die Kette steht im Kern (ein Glied = das Paar wie V148)
            e['kern'] = True
        else:
            e['grund'] = ('an %s: Paar nicht im Kern' % s_['id']) if len(kette_) == 1 else ('an %s: Reihenfolge nicht im Kern' % ','.join(str(x_['id']) for x_ in kette_))
    if 'puffer' not in am:   # DIREKT_PAAR_V1 (V128): ohne Ding am Platz puffer -- die Waermepumpe am Platz ist das Paar ohne Puffer ('direkt' = ihre Speicher)
        for e in er:
            if e['platz'] == 'waermepumpe' and e['fuehrung'] == 'plan':
                kw_ = kw_je[id(e)]
                if 'speicher' not in kw_:
                    e['direkt'] = [am[p_]['id'] for p_ in ('haus', 'warmwasser') if p_ in am]; e['grund'] = None
                elif ',' not in kw_['speicher'] and ids[kw_['speicher'].strip()]['platz'] in ('haus', 'warmwasser'):   # WW_SPEICHER_V1: eine Kette ist hier kein Paar (die ids sind oben geprueft)
                    e['direkt'] = [ids[kw_['speicher'].strip()]['id']]; e['grund'] = None
    return sp, er


def waerme_frei(er, platz):
    """WAERME_LISTE_V1: rechnet der Kern den Erzeuger am Platz platz? True nur mit einem Ding dort, dessen Paar im Kern ist (kern True)."""
    return any(e['platz'] == platz and e['kern'] for e in er)


def waerme_felder(E, sp, er):
    """WAERME_LISTE_V1: die eine Regel ueber die zwei Listen (Kopf dieses Abschnitts), nach allen Fragen von lese_eingaenge. Setzt
    E['waermespeicher'], E['waermeerzeuger'] (die Eintraege tragen die gelesenen Felder, dieselben Objekte wie in E), die Kennwerte in P nur bei
    Abweichung, E['waerme_ausfall'] (nur, wenn es einen gibt) und den Hinweis 'nicht geplant' in E['dinge_hinweis'] / E['dinge_status']. -> E."""
    for e in sp:
        if e['platz'] == 'puffer':
            for k_ in ('puffer_kwh', 'start_kwh', 'stopp_kwh', 'decke_quelle'):
                e[k_] = E.get(k_)
            if 'decke_kwh' in e and e['decke_kwh'] != P['decke_kwh_fallback']:   # (a) die Decke ohne Waermepumpe und ohne Messung des Kerns
                P['decke_kwh_fallback'] = e['decke_kwh']
        elif e['platz'] == 'warmwasser':
            e['gelesen'] = ww_braucht_fuehler(sp, er)   # WW_SPEICHER_V1 (V149): V148 waerme_frei(er, 'heizstab') -- am Referenzstandort dieselbe Antwort
            if e['gelesen']:
                e['ww_c'] = E.get('ww_c'); e['ww_ersatz'] = E.get('ww_ersatz'); e['grenze_c'] = P['ohm_grenze_c']
    for e in er:
        if e['kern'] and 'p_kw' in e and e['p_kw'] != P['ohm_p_kw']:   # (c) die Leistung des Heizstabs
            P['ohm_p_kw'] = e['p_kw']
        if e['kern'] and 'ladung_max' in e and e['ladung_max'] != P['holz_ladung_max']:   # (c) die Ladungen des Holzkessels
            P['holz_ladung_max'] = e['ladung_max']
        if e['kern'] and ('ladung_kwh' in e or 'brenn_h' in e or e['platz'] == 'holzkessel' and E.get('wf_brenn_h')):   # HOLZ_ANGABE_V1 (V156): Waerme und Dauer einer Kesselfuellung; der Kern zaehlt netto (HOLZ_BRUTTO_V1: das Haus deckt der Abbrand daneben)
            _h = E.get('wf_brenn_h') or e.get('brenn_h', _P_CODE['holz_ladung_h']); P['holz_ladung_h'] = _h   # BRENNDAUER_V1: die Messung geht der Angabe vor
            P['holz_haus_kwh_h'] = holz_haus_kwh_h(e['ladung_kwh'] / _h, E.get('wf_bedarf')) if HOLZ_KLEIN_HAUS and 'ladung_kwh' in e else None
            P['holz_ladung_kwh_h'] = holz_netto_kwh_h(e['ladung_kwh'] / _h, E.get('wf_bedarf')) if 'ladung_kwh' in e else _P_CODE['holz_ladung_kwh_h'] * _P_CODE['holz_ladung_h'] / _h
    E['waermespeicher'] = sp; E['waermeerzeuger'] = er
    ohne = [str(e['id']) for e in er if e['grund'] == 'ohne Speicher']
    if ohne:   # (b) Erzeuger ohne Speicher: gesperrt, im Status (kein AUSFALL: der Standort hat keinen Speicher fuer ihn)
        E['dinge_hinweis'] = ' . nicht geplant: %s ohne Speicher' % ', '.join(ohne); E['dinge_status'] += E['dinge_hinweis']
    aus = [e['fehler'][len('AUSFALL: '):] for e in sp if e.get('fehler')] + ['Waermeerzeuger %s %s (nicht geplant)' % (e['id'], e['grund']) for e in er if e['grund'] and e['grund'] != 'ohne Speicher']
    if aus:
        E['waerme_ausfall'] = ('AUSFALL: ' + '; '.join(aus))[:200]
    return E


def waerme_gesperrt(E, er, platz):
    """WAERME_LISTE_V1: ein Erzeuger am Platz platz, dessen Paar der Kern nicht rechnet -> seine neutralen Eingaenge (wie dinge_null). Nur fuer
    heizstab, holzkessel, solarthermie; die Waermepumpe sperrt lese_eingaenge selbst (sommer_block, ihre Fuehler werden gelesen wie V115)."""
    if platz == 'heizstab':
        dinge_null(E, 'heizstab')
        for e_ in er:   # BOILER_EINMAL_V1 (Paket 58): sonst setzt waerme_felder die angegebene Leistung wieder ein
            if e_['platz'] == 'heizstab' and e_['kern']:
                e_.pop('p_kw', None)
    elif platz == 'holzkessel':
        dinge_null(E, 'holzkessel')
    elif platz == 'solarthermie':
        E['wf_solar'] = [0.0] * len(E['wf_solar']); E['wf_solar_brutto'] = None
    else:
        raise KeyError('waerme_gesperrt: unbekannter Platz %r' % (platz,))


# ---------------- PAAR_KERN_V1 (V117, 12.11.2026, Block U5c) ----------------
# Die Eigenschaften eines Paars im Kern gehoeren dem Paar, nicht dem Code: der Kern (_plane_kern) und alle, die eine Waermepumpe nachrechnen
# (netz_block, _u_lauf, urlaub_block, plane, raum_fortschreiben, haus_anzeige, die Zuege des Optimierers und peak_waehle ueber ihr Argument),
# lesen Mindestlauf, Pause, Startrahmen, Decke und Waerme-Decke ueber EINE Funktion, paar(E, 'plan'), statt aus P und E. Fuer Referenzstandort dieselben
# Werte: ohne Kennwert der Code-Wert in P (wp_min_lauf_viertel, wp_min_pause_viertel), Startrahmen und Decke aus E wie V116 (start_kwh;
# stopp_kwh, sonst decke_kwh_fallback = Kennwert decke_kwh des Puffers), die Waerme-Decke aus pth_decke_kw. Neu als Kennwerte der Waermepumpe
# (fuehrung plan): min_lauf_min, min_pause_min (Minuten, Vielfaches von 15; der Eintrag traegt sie in Vierteln). P wird dafuer nie geschrieben.
# U5c-2: das Netz fuer die Waermepumpe ('Holz aus bis', Urlaub: Pflicht-, Not- und Vorheiz-Bloecke) gehoert zum Paar plan -- ohne Waermepumpe
# im Kern (kein Ding, ohne Speicher, Paar ausserhalb des Kerns) setzt plane() keinen Netz-Block; Holz aus und Urlaub gelten weiter (kein Holz bis
# zur Frist), eine Luecke meldet 'Luecke ab ...: ohne Waermepumpe kein Netz' in wp_netz. Ein E ohne Waermeliste (Attrappe des Selbsttests,
# Mitschnitt vor V116) rechnet wie V116: das Paar gilt als im Kern, ohne Kennwerte. Der Urlaub selbst wirkt am Haus (Masse am Platz haus) ueber
# den Haus-Anteil des Waermeplans und die Raum-Vorschau -- unveraendert. Kein Schalter; Rueckweg: ein --zurueck (Buendel V117).
PAAR_KERN = ('plan',)

# ---------------- RUHE_V1 (V167): Ruhezeiten der Waermepumpe ----------------
# Kennwert ruhe der Waermepumpe: [["22:00", "06:00"], ...] in Ortszeit, auch ueber Mitternacht. In diesen Vierteln laeuft sie nicht, auch nicht zu Ende; ein Lauf beginnt nur, wenn
# sein Mindestlauf davor noch ganz hineinpasst, und der Netz-Block legt sich davor. Eine Regel des Hauses, kein Preis: auch ein kaltes Haus hebt sie nicht auf (dort hilft das Holz wie in jeder
# Luecke). Ohne Puffer oder mit ihrer eigenen Regelung gibt die App nur keine Anhebung; dass sie nachts stillsteht, stellt man an ihr selbst ein. Ohne den Kennwert rechnet alles wie zuvor.
RUHE_FREI_MIN = 240   # so viele Minuten am Stueck muessen am Tag frei bleiben (gesetzt): in lauter kurzen Luecken faende kein Lauf mit seinem Mindestlauf Platz


def frei_am_stueck(viertel):
    """RUHE_V1: gesperrte Viertel des Tages -> die laengste freie Strecke in Minuten, auch ueber Mitternacht. Rein."""
    s = sorted(set(viertel))
    return 15 * max(b - a - 1 for a, b in zip(s, s[1:] + [s[0] + 96])) if s else 1440


def _tag_minuten(fenster):
    """RUHE_V1: [["HH:MM", "HH:MM"], ...] -> Menge der Minuten des Tages (0..1439), auch ueber Mitternacht; ungueltig: ValueError. Rein."""
    r = set()
    if not isinstance(fenster, (list, tuple)):
        raise ValueError('keine Liste')
    for p_ in fenster:
        if not isinstance(p_, (list, tuple)) or len(p_) != 2 or not all(isinstance(x, str) and len(x) == 5 and x[2] == ':' and (x[:2] + x[3:]).isdigit() and int(x[:2]) < 24 and int(x[3:]) < 60 for x in p_) or p_[0] == p_[1]:
            raise ValueError('Fenster %r' % (p_,))
        a, b = (int(x[:2]) * 60 + int(x[3:]) for x in p_)
        r |= {m % 1440 for m in range(a, b if b > a else b + 1440)}
    return r


def ruhe_tag(ruhe, zeitfenster=None):
    """RUHE_V1 -> [Viertel des Tages (0..95)], in denen Ruhe ist: jedes, das eine Ruhezeit beruehrt oder in dem der Treiber sie nicht laufen laesst (schutz.zeitfenster sagt, wann er darf). Rein."""
    m = _tag_minuten(ruhe or [])
    if zeitfenster:
        m |= set(range(1440)) - _tag_minuten(zeitfenster)
    return sorted({x // 15 for x in m})


def ruhe_pruefen(fenster, wo, name='ruhe'):
    """RUHE_V1: ValueError mit dem Grund, wenn der Kennwert nicht stimmt oder fast den ganzen Tag sperrt. Eine leere Liste heisst: keine Ruhezeit."""
    try:
        _tag_minuten(fenster); n = frei_am_stueck(ruhe_tag(fenster))
    except ValueError as e:
        raise ValueError('%s: Kennwert %s -- [["HH:MM", "HH:MM"], ...] (%s)' % (wo, name, e))
    if n < RUHE_FREI_MIN:
        raise ValueError('%s: Kennwert %s laesst am Stueck nur %d Minuten frei -- mindestens %d' % (wo, name, n, RUHE_FREI_MIN))


def geraet_schutz(id_, vorgabe=False):
    """RUHE_V1: was der Treiber der Waermepumpe selbst einhaelt (Geraet, schutz) -> {'min_lauf_viertel', 'min_pause_viertel', 'zeitfenster'}, nur was dort als blanke Zahl oder Fenster steht. Plant der
    Verteiler kuerzer oder zu anderer Zeit, laeuft das Haus anders als der Plan. vorgabe: auch die Vorgabe eines Verweises {"entity", "vorgabe"} (mit Ruhezeit: ein kuerzer geplanter Lauf reichte
    sonst hinein). Ohne Geraet leer. Wirft nie."""
    try:
        z = _VT_ANLAGE.geraet(id_).get('schutz') or {}
    except Exception:
        return {}
    if vorgabe: z = dict(z, **{k_: z[k_].get('vorgabe') for k_ in ('min_lauf_min', 'pause_min') if isinstance(z.get(k_), dict)})
    r = {n_: int(math.ceil(min(z[k_], NETZ_WP_MAX_H * 60) / 15.0)) for k_, n_ in (('min_lauf_min', 'min_lauf_viertel'), ('pause_min', 'min_pause_viertel')) if isinstance(z.get(k_), (int, float)) and not isinstance(z.get(k_), bool) and z[k_] > 0}
    if isinstance(z.get('zeitfenster'), list) and z['zeitfenster']: r['zeitfenster'] = z['zeitfenster']
    return r


def ruhe_viertel(tag, q):
    """RUHE_V1: je Viertel des Plans (Beginn q[k]), ob dann Ruhe ist (tag = ruhe_tag); None ohne Ruhezeit. Rein."""
    if not tag:
        return None
    o = [t.astimezone(TZ) for t in q]
    return [(t.hour * 60 + t.minute) // 15 in tag for t in o]


def ruhe_ende(ruhe, q, k=0):
    """RUHE_V1: 'HH:MM', zu der die Ruhe in Viertel k endet. Rein."""
    while k < len(ruhe) and ruhe[k]:
        k += 1
    return (q[k - 1] + dt.timedelta(minutes=15)).astimezone(TZ).strftime('%H:%M')


def paar(E, fuehrung):
    """PAAR_KERN_V1: die Eigenschaften des Paars einer Fuehrung im Kern -> dict; nur 'plan' (Waermepumpe -> Puffer), eine andere Fuehrung ist
    ein Programmierfehler (KeyError). im_kern: rechnet der Kern ein Paar plan (E['waermeerzeuger'] mit einem Eintrag fuehrung plan, kern True;
    ohne Liste True wie V116); erzeuger, speicher: die ids (sonst None); min_lauf_viertel, min_pause_viertel: Kennwert der Waermepumpe, sonst P;
    start_kwh, decke_kwh, pth_kw: aus E wie V116. Liest E bei jedem Aufruf (nie eine Kopie: Selbsttest und Ladeziel stellen Felder um)."""
    if fuehrung not in PAAR_KERN:
        raise KeyError('paar: Fuehrung %r hat keine Eigenschaften im Kern' % (fuehrung,))
    er = E.get('waermeerzeuger')
    e = None if er is None else next((x for x in er if x.get('fuehrung') == fuehrung and x.get('kern')), None)
    k = e or {}; s_ = E['stopp_kwh']
    return {'ruhe': k.get('ruhe'), 'im_kern': er is None or e is not None, 'erzeuger': k.get('id'), 'speicher': k.get('speicher'),
            'min_lauf_viertel': k.get('min_lauf_viertel', P['wp_min_lauf_viertel']), 'min_pause_viertel': k.get('min_pause_viertel', P['wp_min_pause_viertel']),
            'start_kwh': E['start_kwh'], 'decke_kwh': s_ if s_ > 0 else P['decke_kwh_fallback'], 'pth_kw': pth_decke_kw(E)}


# ---------------- V134 (03.12.2026, Buendel e3412c, Betreiber 03.12. ~10:35 'so wie vorgeschlagen'): WP_ANHALTEN_V1 -- die Waermepumpe anhalten ----------------
# Der Knopf 'W\u00e4rmepumpe anhalten' (Seite Strom + Waerme, jeder im Haus) laesst den Motor ~/motor/wp_anhalten.json anlegen; 'W\u00e4rmepumpe wieder nach
# Plan' (nur Admin) nimmt sie weg. wp_angehalten_lesen() fragt basis.treiber.wp_anhalten_lesen(HOME) (derselbe Vertrag wie motor.py und platte.py):
# fehlt die Datei -> None, der Verteiler rechnet Byte fuer Byte wie V133; liegt sie (auch kaputt, fail-safe) -> E['wp_angehalten'] und der Kern plant
# die Waermepumpe aus (vt_02 plane: kein Start, kein Pflicht-Lauf aus dem Netz; ein laufender Lauf endet nach dem Mindestlauf des Paars, nie ein
# Kurzlauf durch den Knopf), direkt_anhebung rechnet keine Anhebung. Der Plan steht weiter (Status OK, Freigabe aus): die Start-Vorlage in HA sieht
# einen frischen OK-Plan und nimmt dessen 'aus' -- ihr Rueckfall aus gemessener Einspeisung (RUECKFALL_MESSUNG_V1, nur ohne frischen Plan) greift
# nicht. Der Status nennt es einmal ('OK . W\u00e4rmepumpe angehalten (seit HH:MM, von Rolle)'), das Attribut wp_angehalten traegt seit, von, rolle,
# kaputt. Laesst sich basis/treiber.py nicht laden, entscheidet die Datei allein: liegt etwas unter diesem Namen, ist die WP angehalten.
# Konstanten mit Unterstrich vorn: der Eingangs-Mitschnitt nimmt jeden GROSS geschriebenen Namen ohne Unterstrich als Schalter (vt_08 Kopf).
_WP_HALT_TEXT = 'W\u00e4rmepumpe angehalten'
_WP_HALT_DATEI = 'wp_anhalten.json'
_WP_HALT_MOD = []   # basis/treiber.py, einmal je Prozess geladen


def wp_angehalten_lesen(home=None):   # WP_ANHALTEN_V1 (V134)
    """-> None (die WP folgt dem Plan) | {'seit', 'von', 'rolle', 'kaputt', 'text'}. text = 'W\u00e4rmepumpe angehalten (seit HH:MM, von Rolle)' bzw.
    '... (Sperre unlesbar)'. Wirft nie."""
    h_ = HOME if home is None else home
    try:
        if not _WP_HALT_MOD:
            pf_ = next(p_ for p_ in (os.path.join(_VT_HEIM, 'basis', 'treiber.py'), os.path.join(h_, 'basis', 'treiber.py')) if os.path.isfile(p_))
            sp_ = _vt_ilu.spec_from_file_location('vt_treiber', pf_); m_ = _vt_ilu.module_from_spec(sp_); sp_.loader.exec_module(m_)
            _WP_HALT_MOD.append(m_)
        w_ = _WP_HALT_MOD[0].wp_anhalten_lesen(h_)
    except Exception:
        w_ = {'seit': None, 'von': None, 'rolle': None, 'kaputt': True} if os.path.lexists(os.path.join(h_, 'motor', _WP_HALT_DATEI)) else None
    if w_ is None:
        return None
    try:
        hm_ = parse_iso(w_['seit']).astimezone(TZ).strftime('%H:%M') if not w_.get('kaputt') else None
    except Exception:
        hm_ = None
    t_ = '%s (seit %s, von %s)' % (_WP_HALT_TEXT, hm_, w_.get('rolle')) if hm_ and w_.get('rolle') else '%s (Sperre unlesbar)' % _WP_HALT_TEXT
    return {'seit': w_.get('seit') if hm_ else None, 'von': w_.get('von') if hm_ else None, 'rolle': w_.get('rolle') if hm_ else None, 'kaputt': not hm_, 'text': t_}


# WP_GERAET_AUS_V1 (V166, P1-B33): hat jemand die Waermepumpe am Geraet ausgeschaltet, schaltet die App sie nicht wieder ein (basis/wp_ha.py GERAET_AUS_V1) -- der Plan
# rechnete sie trotzdem ein: Strom und Waerme, die nie kommen, und weder Holz noch Akku wussten davon. Jetzt gilt im Plan dasselbe wie bei 'Waermepumpe anhalten'; ohne
# Puffer faellt auch ihr Grundbedarf als Last weg. Die Absicht sagt dabei 'normal' statt 'gesperrt': schaltet der Mensch sie wieder ein, schaltet die App sie nicht gleich
# aus, sondern folgt ab dem naechsten Plan wieder ihm. geraet_aus_merk: aus, gerade aber nicht lesbar (Sicherung raus, Cloud weg) -- sie bleibt aus dem Plan. Rueckweg: sed -i 's/^_WP_GERAET_AUS = True/_WP_GERAET_AUS = False/' vt_01_basis.py
_WP_GERAET_AUS = True
_WP_GERAET_AUS_MIN = 15   # so alt darf der Kanal des Treibers sein (er schreibt jede Minute)
_WP_GERAET_AUS_AB_MIN = 30   # erst dann ist sie wirklich aus und nicht nur kurz (dieselbe Zeit wie der Hinweis: motor/waechter.py GERAET_HAND_AUS_MIN)


def wp_geraet_aus_lesen(home=None):
    """-> None (an, unklar oder der Kanal ist alt: der Plan rechnet mit ihr) | dieselbe Form wie wp_angehalten_lesen(), dazu geraet True. Wirft nie."""
    if not _WP_GERAET_AUS:
        return None
    try:
        with open(os.path.join(HOME if home is None else home, 'treiber', 'sg_ready', 'kanal.json')) as f_:
            K = json.load(f_)
        s_ = K.get('am_geraet_aus') or K.get('geraet_aus_merk'); min_ = lambda x_: (dt.datetime.now(dt.timezone.utc) - parse_iso(x_)).total_seconds() / 60.0
        if not isinstance(s_, str) or not -5.0 <= min_(K['stand']) <= _WP_GERAET_AUS_MIN or min_(s_) < _WP_GERAET_AUS_AB_MIN:
            return None
        return {'seit': s_, 'von': None, 'rolle': None, 'kaputt': False, 'geraet': True,
                'text': 'W\u00e4rmepumpe am Ger\u00e4t ausgeschaltet (seit %s)' % parse_iso(s_).astimezone(TZ).strftime('%d.%m. %H:%M')}
    except Exception:
        return None


def puffer_schichtet():
    """KONTO_FUEHLER_V1 (V157): haben oben und unten im Puffer je einen eigenen Fuehler (raum_fortschreiben)? Ein Fuehler fuer beides oder keiner -> False. Wirft nie."""
    try: return ent('puffer.oben_c') != ent('puffer.unten_c')
    except Exception: return False


def solar_felder(b):
    """SOLAR_BOILER_V1 (V160): aus dem Waermeplan je Stunde die Temperatur, gegen die der Kollektor gerechnet ist, und was ein K mehr kostet (kWh je Stunde).
    -> (Liste, Zahl) oder (None, None): fehlt etwas oder ist es unlesbar, rechnet der Plan wie ohne die Felder (nur genauer, nie Pflicht). Wirft nie."""
    try:
        u = [f(v, 'solar_unten_c') for v in b['solar_unten_c']]; q = b['solar_verlust_kwh_k']
        if len(u) == 48 and not isinstance(q, bool) and 0.0 < float(q) < 10.0 and all(-50.0 < v < 150.0 for v in u): return u, float(q)
    except Exception: pass
    return None, None

def lese_eingaenge(ha):
    """Liest alles, was der Plan braucht. Jede fehlende Groesse ist ein Abbruch mit Namen (kein float(0)).
    DINGE_NULL_V1 (V110): fuer einen Platz ohne Ding am Standort die neutralen Eingaenge (dinge_null) statt des Lesens.
    SPEICHER_SUMME_V1 (V111): die Hausspeicher als Liste E['speicher']; das Ding am Platz hausakku wie V110, jedes Ding ohne Platz am
    Ende (lese_speicher_ding), dann die Summen-Felder (speicher_summe)."""
    E = {}
    letzt_start()   # EINGANG_LETZT_V1: je Lauf frisch
    _fehlt = dinge_fehlen()   # DINGE_NULL_V1: einmal je Lauf am Standort gefragt -- wofuer der Kern mit Groesse null rechnet (hausakku: kein Hausspeicher)
    _leer = plaetze_leer(); _da = lambda p_: p_ not in _leer   # SPEICHER_SUMME_V1: _da fragt den PLATZ (die Leser unten gehoeren zum Ding am Platz); nur bei hausakku von _fehlt verschieden
    _speicher_d = hausspeicher_dinge()   # SPEICHER_SUMME_V1: am Standort gefragt, keine Frage an HA
    _wsp, _wer = waerme_liste()   # WAERME_LISTE_V1 (V116): die Waermespeicher und -erzeuger, am Standort gefragt, keine Frage an HA
    puffer_groesse(E, _wsp, _wer)   # PUFFER_LITER_V1 (V156): vor jedem Leser von P; ohne Angabe nichts
    plan = ha.state(ent('aus.zeitreihe_plan_48h')); a = plan['attributes']
    for k in ('zeiten', 'pv_w', 'last_w', 'preis'):
        if not isinstance(a.get(k), list) or len(a[k]) != 48:
            raise RuntimeError('PLAN48 %s fehlt oder != 48' % k)
    E['plan_zeiten'] = [parse_iso(z) for z in a['zeiten']]
    E['plan_pv_w'] = [f(v, 'pv_w') for v in a['pv_w']]
    E['plan_last_w'] = [f(v, 'last_w') for v in a['last_w']]
    E['plan_preis'] = [f(v, 'preis') for v in a['preis']]
    try:   # ZR_DING_V1 (V120, Block U8a): die Guete hat im Verteiler keinen Leser -- unlesbar ist None, nie ein Abbruch (ohne PV liefert die 48-h-Reihe None)
        E['guete'] = f(a.get('guete'), 'guete')
    except Exception:   # ZR_DING_V1
        E['guete'] = None   # ZR_DING_V1
    E['plan_tage'] = a.get('tage') if isinstance(a.get('tage'), dict) else None   # V33 SAUNA_WOCHE_V1: optional, fehlt -> woche AUS
    E['plan_profil_kw'] = a.get('profil_kw') if isinstance(a.get('profil_kw'), dict) else None
    E['plan_tage_status'] = a.get('tage_status'); E['last_ohne'] = a.get('last_ohne')   # ABZUG_AB_V1: {Geraet: [Werktag, Wochenende]}, je Tagesstunde '1', wenn das Lastprofil seinen Strom nicht mehr enthaelt
    E['plan_stand'] = parse_iso(a.get('publiziert_um'))
    for _p in _fehlt:   # DINGE_NULL_V1: nach der 48-h-Reihe (der Platz puffer nimmt ihre Zeiten)
        dinge_null(E, _p)
    E['dinge_null'] = _fehlt; E['nachgeheizt'] = nachgeheizt()   # NACHGEHEIZT_V1 (V157)
    E['dinge_status'] = ('OK: ohne %s -- %s' % (', '.join(_fehlt), DINGE_NULL_TEXT)) if _fehlt else 'OK: alle Dinge da'
    if _da('pv'):
        try:   # PV_FAKTOR_V1: einmal an der Quelle -- jeder Planschritt sieht die realistische PV, roh bleibt in plan_pv_w_roh
            _pfz = ha.state(ent('pv.faktor_7t')); _pf = _pfz['state']; E['pv_abgeregelt'] = abgeregelt_heute(_pfz.get('attributes')); E['pv_abgeregelt_kwh'] = abgeregelt_kwh(_pfz.get('attributes')); E['pv_abgeregelt_h'] = abgeregelt_stunden(_pfz.get('attributes'))   # PV_ABGEREGELT_VT_V1
        except Exception as e_pf:
            _pf = e_pf
            if vorlage_fehlt(ent('pv.faktor_7t'), e_pf):   # OHNE_VORLAGE_V126: erklaert fehlend (ohne_vorlage UND HTTP 404) -> Faktor 1,0 im Status, nie 'RUECKFALL'
                _pf = 1.0; E.setdefault('ohne_vorlage', []).append('PV-Faktor 1,0'); E.setdefault('vorlage_ersetzt', []).append(ent('pv.faktor_7t'))
        pv_faktor_anwenden(E, _pf, lern_aus('sonne'))   # LERN_AUS_V1
        if ent('pv.faktor_7t') in E.get('vorlage_ersetzt', ()):   # OHNE_VORLAGE_V126
            E['pv_faktor']['quelle'] = 'ohne Vorlage: PV-Faktor 1,0'
        if PV_SCHATTEN:   # PV_SCHATTEN_V1: fehlt die Entity (kein Schatten-Lerner an diesem Haus), bleibt alles wie bisher
            pv_schatten_anwenden(E, pv_schatten_lesen(ha), now_tz(), lern_aus('sonne'))
    E['pv_roh_quelle'] = list(E['plan_pv_w_roh'])   # PV_JETZT_V1: die Rohprognose vor PV_HEUTE (der Bezug fuer gemessen / Prognose)
    if PV_HEUTE and _da('pv'):   # PV_HEUTE_V1: der gemessene Tag kuerzt die Plan-PV fuer den Rest von heute
        _ph = []
        for _i_ph, _e in enumerate(PV_HEUTE_E):
            try:
                _ph.append((heute_aus_stunden if _i_ph == 1 else rest_aus_stunden)(E, now_tz()) if _e == _REST_STUNDEN else summe_lesen(ha, _e, E) if isinstance(_e, list) else ha.state(_e)['state'])   # PROGNOSE_SUMME_V1 (V126); PROGNOSE_REST_V1 (V129)
            except Exception as e_ph:
                _ph.append(e_ph)
        _jph = now_tz()
        for _i_ph in (1, 2):   # PV_SCHATTEN_V1: Summen aus einer Entity
            if PV_HEUTE_E[_i_ph] != _REST_STUNDEN:
                _ph[_i_ph] = pv_schatten_summe(E, _ph[_i_ph], _jph, _i_ph == 2)
        if PV_HEUTE_E[2] == _REST_STUNDEN:   # REST_PRUEFEN_V1 / REST_FORM_HINWEIS_V1 (V130): der Ersatz-Rest gegen die Summe heute; Formfallback im Status
            _ph[2] = rest_pruefen(E, _ph[1], _ph[2], _jph)
        pv_heute_anwenden(E, _ph[0], _ph[1], _ph[2], _jph)
        lese_pv_live(ha, E, _jph)   # PV_LIVE_V1 (V108): PV-Leistung der letzten 6 min (Rolle pv.w), wirft nie
        pv_jetzt_anwenden(E, _ph[0], _jph)   # PV_JETZT_V1 / PV_LIVE_V1: die Stunden von heute nach der Messung (ohne PV_LIVE: ~/verteiler/pv_jetzt.json)
    if _da('pv'):
        pv_ersatz_sagen(E, a)   # PV_ERSATZ_SAGEN_V1
    _wpl = None   # VORLAGE_FREI_V1 (V121): der Waermeplan fuer die Ersatzwerte ohne Vorlage (ohne Puffer keiner)
    if _da('puffer'):
        wf = ha.state(ent('aus.waermeplan_48h')); b = wf['attributes']
        _wpl = b   # VORLAGE_FREI_V1
        for k in ('zeiten', 'waermebedarf_kwh', 'stehverlust_kwh', 'solar_kwh', 'abbrand_kwh'):
            if not isinstance(b.get(k), list) or len(b[k]) != 48:
                raise RuntimeError('Waermeplan %s fehlt oder != 48' % k)
        E['wf_zeiten'] = [parse_iso(z) for z in b['zeiten']]
        E['wf_bedarf'] = [f(v, 'waermebedarf_kwh') for v in b['waermebedarf_kwh']]
        E['wf_steh'] = [f(v, 'stehverlust_kwh') for v in b['stehverlust_kwh']]
        E['wf_solar'] = [f(v, 'solar_kwh') for v in b['solar_kwh']]
        E['wf_abbrand'] = [f(v, 'abbrand_kwh') for v in b['abbrand_kwh']]
        E['wf_brenn_h'] = brenn_gemessen(b.get('brenn_gemessen_h'))   # BRENNDAUER_V1
        _sb = b.get('solar_brutto_kwh')   # PLATZ_SOLAR_V1: brutto je Stunde -- den Tagesabschlag rechnet die Platz-Bilanz selbst ab 00:00
        E['wf_solar_brutto'] = [f(v, 'solar_brutto_kwh') for v in _sb] if isinstance(_sb, list) and len(_sb) == 48 else None
        E['wf_solar_unten'], E['wf_solar_q'] = solar_felder(b)   # SOLAR_BOILER_V1 (V160)
        E['wf_stand'] = parse_iso(b.get('publiziert_um'))
        if not waerme_frei(_wer, 'solarthermie'):
            waerme_gesperrt(E, _wer, 'solarthermie')   # WAERME_LISTE_V1 (V116): ohne Solarthermie an diesem Puffer ist die Solar-Reihe 0 (Groesse null)
        E['wf_t_aussen'] = b.get('t_aussen')   # HOLZ_D_V1: je Stunde, geprueft in holz_t_aussen() (fehlt -> fest kreis_min_kwh)
        try:   # URLAUB_V1: der Anteil des Hauskreises am Waermebedarf (NG_KREIS_V1 nennt beide Summen); fehlt -> None (im Urlaub keine Absenkung im Bedarf)
            _bh48 = float(b.get('bedarf_haus_48h_kwh')); _bg48 = float(b.get('bedarf_48h_kwh'))
            E['wf_haus_anteil'] = max(0.0, min(1.0, _bh48 / _bg48)) if _bg48 > 0.05 else None
        except Exception:
            E['wf_haus_anteil'] = None
        E['wf_bezug_c'] = wf_bezug(b)   # URLAUB_WUNSCH_V1
    schnee_anwenden(E, _wpl if _da('puffer') else schnee_ohne_puffer(ha, _da('pv'), now_tz()), now_tz(), pv_schnee_lesen(ha, _da('pv'), now_tz()))   # PV_SCHNEE_V1: je Modulflaeche, wo die App sie kennt; SCHNEE_UEBERALL_V1; WEITBLICK_V1 (V146, vt_10): Folgetage und PV unter Schnee aus dem Waermeplan, einmal an der Quelle, wirft nie
    tp = preis_sicher(ha, E, now_tz())   # PREIS_OHNE_V1 (V162); TIBBER_ZWISCHEN_V1; PREIS_FEST_V1 (V125): eine Stelle -- Tibber wie V124 oder der feste Tarif des Standorts
    E['tib_heute'] = tp.get('heute_viertel'); E['tib_morgen'] = tp.get('morgen_viertel')
    E['tib_status'] = str(tp.get('viertel_status')); E['tib_abruf'] = tp.get('viertel_abruf'); E['tib_zonen'] = tp.get('zonen')   # DST_PREIS_V1; ZONEN_V1
    E['preis_prognose'] = {} if E.get('preis_flach') else preis_prognose_lesen(ha, now_tz())   # PREIS_PROGNOSE_V1 (V159), wirft nie; neben einem angenommenen gleichen Preis (PREIS_OHNE_V1) waere ihre andere Hoehe ein erfundener Preisabstand
    preis_herkunft(E, tp, now_tz())   # HAUSPREIS_WEG_V1, ZWEITE_QUELLE_V1
    lese_einspeisung(ha, E)   # K08_EINSPEISUNG_V1
    lese_einsp_wert(ha, E)   # EINSPEISE_WERT_V1 (V163)
    if _da('puffer'):
        _pfj = E['puffer_fuehler'], E['puffer_fuehler_live'], E['puffer_fuehler_von'] = puffer_fuehler_jetzt(ha, _wpl, E['wf_stand'], now_tz())   # PUFFER_BILD_V1: jeder Fuehler am Puffer mit seiner Hoehe (waermefelder.py liest und prueft sie); einmal gelesen fuer Inhalt und Bild
        if E['puffer_fuehler'] == [] and _wpl.get('puffer_fuehler'): raise RuntimeError('Pufferf\u00fchler stehen still, obwohl W\u00e4rme abflie\u00dft')   # FUEHLER_STEHT_V1: alle -- der Plan laeuft ohne die Heizung weiter, sie regelt selbst
        E['puffer_kwh'] = vorlage_frei(ha, E, ent('puffer.inhalt_kwh'), 'puffer_waermeinhalt', lambda: puffer_ohne_vorlage(ha, _wpl, E['wf_stand'], now_tz(), _pfj),
                                       'Pufferinhalt aus dem Waermeplan', tot='aus den gew\u00e4hlten F\u00fchlern gerechnet', tot_wert=lambda: puffer_aus_plan(ha, _wpl, E['wf_stand'], now_tz()))   # PUFFER_AUS_FUEHLERN_V1; EINGANG_LETZT_V1 (wie f(), ein Aussetzer ueberbrueckt); VORLAGE_FREI_V1 (V121): ohne die Vorlage der Inhalt, den waermefelder.py aus denselben Fuehlern rechnet
        E['puffer_schicht'] = puffer_schichtet()
    _dwp = next((e_ for e_ in _wer if e_.get('direkt') is not None), None)   # DIREKT_PAAR_V1 (V128): die Waermepumpe ohne Puffer liest keinen Fuehler und keinen Regler des Puffers
    _pt = _wpl.get('puffer_t') if _wpl is not None and str(_wpl.get('puffer_quelle')).startswith('aus den Fuehlern') else None
    if _da('waermepumpe') and _dwp is None:
        try:
            E['isg_unten_c'] = eingang(ha, ent('wp.puffer_c'), 'isg_unten')
            if fuehler_haengt(ent('wp.puffer_c'), E['isg_unten_c']) is not None: raise RuntimeError('Eingang isg_unten: zeigt immer dieselbe Zahl')   # FUEHLER_STEHT_V1
            unten_pruefen(E['isg_unten_c'], [x_[1] for x_ in E['puffer_fuehler']] if E.get('puffer_fuehler_live') else _pt)
        except Exception:   # WF_FUEHLER_TOT_V1 (V161): an einem Haus aus Angaben gilt der untere Pufferfuehler, wie ihn der Waermeplan gelesen oder ersetzt hat; der Ausfall steht im Status
            _pu = _pt[2] if _pt else E['puffer_fuehler'][-1][1] if E.get('puffer_fuehler') and E['puffer_fuehler'][-1][0] >= 0.5 and fuehler_haengt(ent('wp.puffer_c'), E.get('isg_unten_c')) is not None else None   # FUEHLER_STEHT_V1: haengt er, und am Puffer lebt einer in der unteren Haelfte, gilt der unterste
            if _pu is None: raise
            E['isg_unten_c'] = f(_pu, 'waermeplan puffer_t'); E['fuehler_tot'] = 'F\u00fchler der W\u00e4rmepumpe unten am Puffer liefert nichts, es gilt der Pufferf\u00fchler'
        puffer_regler_lesen(ha, E, _wsp)   # REGLER_OHNE_HELFER_V1, PUFFER_LITER_V1, REGLER_BLEIBT_V1
    elif _dwp is not None:
        dinge_null(E, 'waermepumpe')   # DIREKT_PAAR_V1 (V128): fuer den Kern gesperrt wie ohne Speicher (V127); gelesen wird in direkt_lesen
    E['raum_tau_h'], E['raum_tau_quelle'] = lese_raum_tau()   # RAUM_TAU_V1, wirft nie
    _wp_da = _da('waermepumpe') and _dwp is None
    if _wp_da and E['stopp_kwh'] < 0.0:   # REGLER_OHNE_HELFER_V1 (V156): ohne den Regler ist die Decke der Waermepumpe ihr Ladeziel in diesem Puffer; die gelernte Decke geht vor (keine Obergrenze von Hand)
        ladeziel_lesen(ha, E)
        P['decke_kwh_fallback'] = max(1.0, E['ziel_c'] - 0.5 * STOPP_FREMD_K - P['holz_t_bezug_c']) * P['holz_kwh_je_k']; raum_min_setzen(P['decke_kwh_fallback'])
        E['start_fremd'] = True   # START_FREMD_V1 (gesetzt unten, wenn der Satt-Punkt gelesen ist)
        if E.get('puffer_max_kwh') is None and _da('puffer'): E['puffer_max_kwh'] = max(0.0, PUFFER_MAX_C - P['holz_t_bezug_c']) * P['holz_kwh_je_k']   # PUFFER_LITER_V1: auch ohne Angabe laden Holz und Sonne ueber das Ladeziel der Waermepumpe hinaus
        _dk_l, _dk_q = lese_satt_puffer(); E['stopp_kwh_hand'] = 0.0; E['stopp_kwh'] = _dk_l if _dk_l is not None else P['decke_kwh_fallback']
        E['decke_quelle'] = _dk_q if _dk_l is not None else 'Ladeziel %.0f C im Puffer: %.0f kWh' % (E['ziel_c'], P['decke_kwh_fallback'])
    else:
        E['stopp_kwh_hand'] = E['stopp_kwh']; decke_waehlen(E, *lese_satt_puffer())   # DECKE_KERN_V1 (wirft nie); DECKE_EINE_V1
    if _wp_da:
        if 'ziel_c' not in E:
            ladeziel_lesen(ha, E)
        if E['start_kwh'] < 0.0:   # REGLER_OHNE_HELFER_V1: kein eigener Startrahmen -- es gilt der Platz bis zur Decke
            E['start_kwh'] = 2.0 * max(E['stopp_kwh'], P['decke_kwh_fallback'])
        wp_angabe(E, _wer); _ga = guetegrad_angabe(_wer, E.get('ziel_sicher_c', E['ziel_c']))   # WP_ANGABE_V1 (V156)
        guetegrad_waehlen(E, _ga if _ga is not None else regler_lesen(ha, E, 'regler.wp_guetegrad', 'wp_guetegrad', 'wp', _GUETEGRAD_VORGABE, 'G\u00fctegrad der W\u00e4rmepumpe %.2f' % _GUETEGRAD_VORGABE))   # V57 GUETE_KERN_V1: Kern ab n >= 5, sonst der Helfer (immer lesbar)
        lese_pth_max(ha, E)   # PTH_DECKE_V1: die Decke der WP-Waerme (wp_kennfeld.yaml), wirft nie
        E['bedarf_heute'] = vorlage_frei(ha, E, ent('wp.bedarf_heute_kwh'), 'wp_bedarf_heute_kwh', lambda: (f(_wpl.get('bedarf_24h_kwh'), 'waermeplan bedarf_24h_kwh') if _wpl is not None else 0.0),
                                         'WP-Bedarf heute aus dem Waermeplan')   # VORLAGE_FREI_V1 (V121): ohne die Vorlage die Summe der naechsten 24 h des Waermeplans (NG_KREIS_V1: dieselbe Zahl)
        try:   # VORLAGE_FREI_V1 (V121)
            E['sommer_block'] = ha.state(ent('wp.sommer_block'))['state'] == 'on'
        except Exception as e_sb:   # VORLAGE_FREI_V1: nur ohne die Vorlagen der Waermepumpe (auch die des Bedarfs fehlt): keine Sommer-Sperre, der Bedarf kommt aus dem Waermeplan
            if not (ent('wp.bedarf_heute_kwh') in E.get('vorlage_ersetzt', ()) and vorlage_fehlt(ent('wp.sommer_block'), e_sb)): raise   # FEHLT_STANDORT_V1 (V123): Merker statt Text
            E['sommer_block'] = False; E.setdefault('ohne_vorlage', []).append('keine Sommer-Sperre')
        _sg, _seit, E['verdichter'], _tot = wp_lauf_lesen(ha, selbst=wp_heizt_selbst(E)); _kue, _seit = wp_kuehlt_lesen(ha, E['verdichter'], _seit); E['sg4'] = _sg == 'on'   # V9: + seit wann; WP_OHNE_SG4_V1 (V152): ohne Kontakt der Verdichter; WP_MELDUNG_TOT_V1 (V161)
        E['sg4_seit'] = parse_iso(_seit) if _seit else None
        if _kue: E['wp_kuehlt'] = True; E['sg4'] = False; E['verdichter'] = False; E['sg4_seit'] = None   # WP_KUEHLT_V1: kein Heizlauf
        if _tot: E['wp_meldung_tot'] = _tot
        if _sg in SG4_TOT: E['sommer_block'] = True; E['sg4_tot'] = _sg; E['wp_gesperrt'] = True   # SG4_TOT_V1 (V118): tot ist nicht 'aus' -- gesperrt, AUSFALL unten
        E['wp_quelle'] = wp_quelle_lesen(ha, bool(E['sg4'] and E['verdichter'])) if _da('puffer') else None   # QUELLE_V1 (V148): Art der Quelle und Fuehler unter Last (nur das Paar mit Puffer rechnet mit wp_cop); gerechnet in vt_02 wp_quelle_reihe
        if not waerme_frei(_wer, 'waermepumpe'): E['sommer_block'] = True; E['wp_gesperrt'] = True   # WAERME_LISTE_V1 (V116): eine Waermepumpe, deren Paar der Kern nicht rechnet (ohne Speicher: dinge_hinweis; an einem anderen: waerme_ausfall), ist gesperrt -- ihre Fuehler gelesen wie V115
    if _da('hausakku'):
        _akku_eid = ent('akku.soc')   # V32: direkt (bis V31 ueber den Entlade-Regler, soc_byd)
        try:
            E['soc_pct'], E['soc_stand'] = ladestand_lesen(ha, _akku_eid, 'byd_ladezustand')   # EINGANG_LETZT_V1: nie aus dem letzten Lesen -- 20 min bei 8 kW Entladung = bis ~13 Prozentpunkte, der Plan gaebe Akku frei, der am Floor sein kann (Zweitpruefer b0811a)
        except SpeicherBlind as e_sb_:   # AKKU_BLIND_V1: Plan ohne diesen Akku statt gar keiner
            E['soc_pct'] = 0.0; E['soc_stand'] = None; E['akku_blind_platz'] = grund_klar(e_sb_)[:200]
    E['auto_frei_kwh'] = None   # V32: rechnet auto_frei_eigen() vor dem Plan (main); None = 0 fuers Auto (wie die Sperre F1)
    if _da('hausakku'):
        E['kap_kwh'] = regler_lesen(ha, E, 'regler.byd_kapazitaet_nutzbar', 'byd_kapazitaet_nutzbar', 'akku', None, _AKKU_GROESSE_FEHLT)   # AKKU_ANGABE_V1 (V156): die Angabe des Standorts geht vor; ohne beide kein Plan (nie geraten)
        E['eta'] = regler_lesen(ha, E, 'regler.byd_wirkungsgrad', 'byd_wirkungsgrad', 'akku', _AKKU_ETA_VORGABE_PCT, 'Hausakku-Wirkungsgrad %.0f %%' % _AKKU_ETA_VORGABE_PCT) / 100.0
        E['entlade_faktor'], E['entlade_quelle'] = lese_entlade_faktor(E['eta'])   # V20 ENTLADE_FAKTOR_V1, wirft nie
    E['satt_unten_c'], E['satt_quelle'] = lese_satt_unten()   # V23 SATT_UNTEN_V1, wirft nie
    if E.get('start_fremd'): start_fremd_setzen(E)
    vorlauf_fremd(E)   # VORLAUF_FREMD_V1 (V157)
    if _da('hausakku'):
        E['floor_pct'] = vorlage_frei(ha, E, ent('akku.floor_wp'), 'batterie_floor_wp', 100.0, 'Floor WP 100 % (die WP bekommt keinen Akku)', tot='100 %, kein Akku f\u00fcr die W\u00e4rmepumpe')   # VORLAGE_FREI_V1 (V121): ohne die Vorlage ihr FAIL-SAFE
        try:   # V30 EINE_RESERVE_V1: die statische Untergrenze (hart + Aufschlag); die Reserve rechnet Tier 2 selbst
            E['floor_static_pct'] = f(ha.state(ent('akku.floor_effektiv'))['state'], 'batterie_floor_effektiv')
            if not (5.0 <= E['floor_static_pct'] <= E['floor_pct'] + 1e-6):
                raise ValueError('%.1f %% ausserhalb 5 .. Floor WP %.1f' % (E['floor_static_pct'], E['floor_pct']))
        except Exception as e_fs:
            E['floor_static_pct'] = None; E['floor_static_fehler'] = str(e_fs)[:100]
        try:   # V19 HAUS_FLOOR_V1: die harte Grenze fuer den Haushalt, gelesen wie AUTO_FREI_V1 (entlade_regler) -- eine Wahrheit
            fa = ha.state(ent('akku.floor_effektiv')).get('attributes') or {}
            teile = [(k, f(fa.get(k), k)) for k in ('gen24_min_gelesen', 'notstrom_gelesen')]
            E['haus_floor_pct'] = max([P['haus_floor_hw_pct']] + [v for k, v in teile])
            E['haus_floor_quelle'] = 'OK: %.0f %% (Hardware %.0f, %s)' % (E['haus_floor_pct'], P['haus_floor_hw_pct'], ', '.join('%s %.0f' % kv for kv in teile))
        except Exception as e_hf:
            E['haus_floor_pct'] = E['floor_pct']
            E['haus_floor_quelle'] = ('AUSFALL: %s -- Haushalt bis zur WP-Untergrenze (wie V18)' % e_hf)[:160]
            if ent('akku.floor_wp') in E.get('vorlage_ersetzt', ()) and vorlage_fehlt(ent('akku.floor_effektiv'), e_hf):   # FEHLT_STANDORT_V1 (V123): Merker statt Text;   # VORLAGE_FREI_V1 (V121): ohne beide Vorlagen die Hardware-Grenze, nie die 100 % der WP
                _fl, _flq = _VT_ANLAGE.floor_ohne_vorlage()   # FLOOR_KENNWERT_V1 (V130): EIN Wert fuer Zeitreihe, Verteiler und byd_manager -- Kennwert floor_pct am Hausakku, sonst 15 % (vorher die Hardware-Grenze 5 %)
                E['haus_floor_pct'] = _fl; E['haus_floor_quelle'] = 'OK: %.0f %% (%s, ohne Vorlage)' % (_fl, _flq); E.setdefault('ohne_vorlage', []).append('Haushalt bis %.0f %% (%s)' % (_fl, _flq))
                if _REGLER_OHNE:   # AKKU_RESERVE_FREMD_V1 (V156): dieselbe Untergrenze ist die statische fuer Waermepumpe und Auto; was das Haus bis zur naechsten Sonne braucht, haelt der Plan selbst zurueck (V30 EINE_RESERVE).
                    # Bis V155 blieb hier Floor WP 100 % stehen: die Waermepumpe bekam an keinem anderen Haus Strom aus dem Akku, Ueberschuss erst nach dem vollen Akku, und auto_frei war nie lesbar
                    E['floor_pct'] = E['floor_static_pct'] = max(5.0, float(_fl)); E.pop('floor_static_fehler', None)
                    E['ohne_vorlage'] = [x_ for x_ in E['ohne_vorlage'] if not x_.startswith('Floor WP 100 %')]
    _hsg = heizstab_grenze(ha) if _da('heizstab') else None
    if _hsg is not None: E['hs_grenze_c'] = _hsg   # HEIZSTAB_GRENZE_V1
    # EINGANG_LETZT_V1 (fest seit V105): WW bis WW_FRIST_MIN aus dem letzten Lesen, danach WW voll angenommen (ww = ohm_grenze_c); ohm_w ohne Leser
    if ww_braucht_fuehler(_wsp, _wer):   # WAERME_LISTE_V1 (V116): nur ein Heizstab an seinem Warmwasser liest dessen Fuehler; WW_SPEICHER_V1 (V149): jeder Erzeuger im Kern mit dem Warmwasser in der Kette
        try:
            _wwf = rolle_erste(('ww.unten_c', 'ww.oben_c'))   # WW_FUEHLER_V1 (V156): viele Speicher haben nur einen Fuehler, und der heisst oft 'oben' -- besser er als 'voll angenommen'
            E['ww_c'] = eingang(ha, _wwf, 'ohmpilot_temperatur', WW_FRIST_MIN); E['ww_ersatz'] = False; E['ww_von'] = _wwf
            if ww_haengt(_wwf, E['ww_c']): raise RuntimeError('zeigt immer dieselbe Zahl')   # WW_STEHT_V1: weiter wie ohne Fuehler
        except Exception as e_ww:
            E['ww_c'] = E.get('hs_grenze_c', P['ohm_grenze_c']); E['ww_ersatz'] = True
            if ww_aus_puffer(_wsp, _wer): E['ww_geschaetzt'] = True   # WW_AUS_PUFFER_V1 (V156): haengt der Speicher am Puffer, rechnet der Plan ihn aus 'Puffer oben', nicht voll
            if E.get('ww_geschaetzt') and isinstance(e_ww, LookupError): E.setdefault('ohne_vorlage', []).append('Warmwasser ohne F\u00fchler: aus dem Puffer gesch\u00e4tzt')   # der Standort hat keinen Fuehler: kein Ausfall
            else: _LETZT['ersatz'].insert(0, ('WW-Fuehler unlesbar, %s (%s)' % ('aus dem Puffer geschaetzt' if E.get('ww_geschaetzt') else 'WW voll angenommen', grund_klar(e_ww)))[:120])   # vorn: das Kuerzen auf 200 Zeichen schneidet ihn nie ab (der Waechter sucht ihn)
    elif 'ww_c' not in E:   # WW_SPEICHER_V1: Heizstab im Puffer, kein Erzeuger liest das Warmwasser -- WW voll angenommen (wie gesperrt in V148)
        E['ww_c'] = E.get('hs_grenze_c', P['ohm_grenze_c']); E['ww_ersatz'] = False
    if _da('heizstab') and (not waerme_frei(_wer, 'heizstab') or wasser_statt_heizstab(_wer)):   # BOILER_EINMAL_V1 (Paket 58): plant ihn die App als Elektroboiler, steht er als dessen Last im Plan und nimmt nicht noch einmal Ueberschuss. WW_SPEICHER_V1: eigene Frage (V148: elif -- dieselben Faelle, solange nur der Heizstab das Warmwasser liest)
        _ww_gel = (E.get('ww_c'), E.get('ww_ersatz')) if ww_braucht_fuehler(_wsp, _wer) else None   # WW_SPEICHER_V1: liest ein anderer Erzeuger das Warmwasser, bleibt der gelesene Wert
        waerme_gesperrt(E, _wer, 'heizstab')
        if _ww_gel is not None:
            E['ww_c'], E['ww_ersatz'] = _ww_gel   # WAERME_LISTE_V1 (V116): Heizstab ohne sein Warmwasser -- gesperrt (Leistung 0, Warmwasser voll, kein Lesen)
    if _da('holzkessel') and not waerme_frei(_wer, 'holzkessel'):
        waerme_gesperrt(E, _wer, 'holzkessel')   # WAERME_LISTE_V1 (V116): Holzkessel ohne seinen Puffer -- gesperrt (keine Ladung)
    E['ohm_w'] = None
    # Deckel: letzte Zeile ~/deckel_manager/log.csv (Landkarte Par. 1: ts, ziel_max, ist_max, last_max, apply_max, batcontrol, info_max, ergebnis)
    if _da('hausakku'):
        _lg = akku_ladegrenze()
        if not os.path.isdir(os.path.join(HOME, 'deckel_manager')):   # VORLAGE_FREI_V1 (V121): ohne Deckel-Manager kein Deckel (100 %, wie ohne Hausakku); mit ihm fehlt das Log = Fehler wie V120
            E['deckel_pct'] = 100.0 if _lg is None else _lg; E.setdefault('ohne_vorlage', []).append('ohne Deckel-Manager Deckel %g %%' % E['deckel_pct'])
            if _lg is not None:
                E['akku_grenze'] = _lg   # z4_deckel
        else:   # VORLAGE_FREI_V1
            E['deckel_pct'] = deckel_lesen(ha, os.path.join(HOME, 'deckel_manager', 'log.csv'), E) if _lg is None else min(_lg, deckel_lesen(ha, os.path.join(HOME, 'deckel_manager', 'log.csv'), E))   # DECKEL_SPIEGEL_V1 (V137): der Wechselrichter, das Log als Gegenprobe
    _deckel_ist = E.get('deckel_pct')   # AKKU_BLIND_V1: Groesse null setzt ihn auf 100
    speicher_summe(E, [speicher_eintrag_platz(E, _d) if _d['platz'] == 'hausakku' else lese_speicher_ding(ha, _d) for _d in _speicher_d])   # SPEICHER_SUMME_V1: nach allen Fragen von V110; ein Ding ohne Platz = eine Frage (soc)
    if 'akku_grenze' in E and len(E.get('speicher') or ()) > 1:
        E['akku_grenze'] = E['deckel_pct']   # AKKU_LADEGRENZE_V1: mehrere Speicher, die gewichtete Grenze
    E['akku_blind'] = akku_blind_text(E)   # AKKU_BLIND_V1: steht im Status (main: 'OK . ...'), nie still
    if E['akku_blind']:
        E['deckel_blind'] = _deckel_ist; _bl = ' . ' + E['akku_blind']
        E['dinge_hinweis'] = E.get('dinge_hinweis', '') + _bl; E['dinge_status'] = E.get('dinge_status', '') + _bl
        if all(e_.get('blind') for e_ in E['speicher']): E['dinge_null'] = tuple(E['dinge_null']) + ('hausakku',); E['entlade_quelle'] = E['haus_floor_quelle'] = 'OK: ' + AKKU_BLIND_KURZ
    waerme_felder(E, _wsp, _wer)   # WAERME_LISTE_V1 (V116): die Listen, die Kennwerte in P, Hinweis und AUSFALL -- nach allen Fragen von V115
    E['ww_im_plan'] = ww_braucht_fuehler(_wsp, _wer)   # WW_SPUR_V1 (V150): die Reihe ww_c nur, wo ein Erzeuger im Kern das Warmwasser heizt
    ww_felder(E, _wsp, _wer)   # WW_SPEICHER_V1 (V149): Kette, Verbrauch und Grenzen des Warmwassers -- ohne Kennwerte nichts (Referenzstandort wie V148)
    E['stab_kw'] = stab_kw(ha, E); E['stab_puffer_kw'] = stab_puffer(E)   # PUFFER_BILD_V1: was der Heizstab gerade in den Puffer gibt; nach ww_felder(), das weiss, wo er sitzt
    if _dwp is not None:
        direkt_lesen(ha, E, _dwp, _wsp)   # DIREKT_PAAR_V1 (V128): lebt sie, Grundbedarf als Last, Obergrenzen -- wirft nie
    if E.get('ohne_vorlage'):   # VORLAGE_FREI_V1 (V121): jeder Ersatz steht im Status (main: 'OK . ohne Vorlage: ...'), nie still
        _ov = ' . ohne Vorlage: ' + ', '.join(E['ohne_vorlage']); E['dinge_hinweis'] = E.get('dinge_hinweis', '') + _ov; E['dinge_status'] = E.get('dinge_status', '') + _ov
    if E.get('tarif_fest'):   # PREIS_FEST_V1 (V125): der feste Tarif steht im Status wie ein Ersatz ohne Vorlage (main: 'OK . ...'), nie still
        _tf = ' . ' + E['tarif_fest']; E['dinge_hinweis'] = E.get('dinge_hinweis', '') + _tf; E['dinge_status'] = E.get('dinge_status', '') + _tf
    if E.get('preis_ohne'):   # PREIS_OHNE_V1 (V162): derselbe Weg, der Plan steht und sagt es
        _po = ' . ' + E['preis_ohne']; E['dinge_hinweis'] = E.get('dinge_hinweis', '') + _po; E['dinge_status'] = E.get('dinge_status', '') + _po
    if E.get('preis_ersatz'):   # ZWEITE_QUELLE_V1: der Plan rechnet mit echten Preisen, nur aus der zweiten Quelle
        _pz = ' . ' + E['preis_ersatz']; E['dinge_hinweis'] = E.get('dinge_hinweis', '') + _pz; E['dinge_status'] = E.get('dinge_status', '') + _pz
    if ziel_netz_fuer_wp() == 'grundbedarf':   # ZIEL_GRUNDBEDARF_V1 (V127): das Ziel steht im Status (main: 'OK . ...'), nie still; nie (Referenzstandort) traegt nichts
        _zg = ' . ' + _ZIEL_GRUNDBEDARF_TEXT; E['dinge_hinweis'] = E.get('dinge_hinweis', '') + _zg; E['dinge_status'] = E.get('dinge_status', '') + _zg
    elif ziel_netz_fuer_wp() == 'nach_preis' and not wp_ohne_puffer():   # NACH_PREIS_V1: einmal im Status (ohne Puffer gilt der Satz darunter)
        _zp = ' . ' + _ZIEL_NACH_PREIS_TEXT; E['dinge_hinweis'] = E.get('dinge_hinweis', '') + _zp; E['dinge_status'] = E.get('dinge_status', '') + _zp
    elif wp_ohne_puffer():   # DIREKT_PAAR_V1 (V128, E2): Ziel nie ohne Puffer -- einmal im Status, der Plan rechnet wie mit grundbedarf
        _zn = ' . ' + _ZIEL_NIE_OHNE_PUFFER_TEXT; E['dinge_hinweis'] = E.get('dinge_hinweis', '') + _zn; E['dinge_status'] = E.get('dinge_status', '') + _zn
    if E.get('sg4_tot'):   # SG4_TOT_V1 (V118): der Fehlerkanal ist der Waerme-AUSFALL im Status (main haengt ihn an)
        E['waerme_ausfall'] = ((E['waerme_ausfall'] + '; ') if E.get('waerme_ausfall') else 'AUSFALL: ') + 'Waermepumpe gesperrt: SG4-Schalter %s' % E['sg4_tot']; E['waerme_ausfall'] = E['waerme_ausfall'][:200]
    _ft = '; '.join(x_ for x_ in ((_wpl or {}).get('fuehler_tot'), E.get('fuehler_tot')) if x_)
    if _ft:   # WF_FUEHLER_TOT_V1 (V161): derselbe Fehlerkanal; der Plan rechnet mit dem Ersatz
        E['waerme_ausfall'] = (((E['waerme_ausfall'] + '; ') if E.get('waerme_ausfall') else 'AUSFALL: ') + _ft)[:200]
    if E.get('wp_meldung_tot'):   # WP_MELDUNG_TOT_V1 (V161): derselbe Fehlerkanal, die Waermepumpe bleibt im Plan
        E['waerme_ausfall'] = (((E['waerme_ausfall'] + '; ') if E.get('waerme_ausfall') else 'AUSFALL: ') + 'die Meldung, ob die W\u00e4rmepumpe l\u00e4uft, fehlt -- sie wird weiter geplant')[:200]
    if _OPT_NETZ and ziel_optimierung() == 'netz':   # OPTIMIERUNG_V1 (V140): nur mit Ziel netz ein Schluessel mehr in E, der Status nennt es einmal
        E['optimierung'] = 'netz'; _on = ' . ' + _OPT_NETZ_TEXT; E['dinge_hinweis'] = E.get('dinge_hinweis', '') + _on; E['dinge_status'] = E.get('dinge_status', '') + _on
    _wph = wp_angehalten_lesen()   # WP_ANHALTEN_V1 (V134): nur mit der Datei ein Schluessel mehr in E (ohne sie E wie V133)
    if _wph is None: _wph = wp_geraet_aus_lesen()   # WP_GERAET_AUS_V1 (V166)
    if _wph is not None:   # der Status nennt es (main: 'OK . ...'), nie still
        E['wp_angehalten'] = _wph; _wht = ' . ' + _wph['text']; E['dinge_hinweis'] = E.get('dinge_hinweis', '') + _wht; E['dinge_status'] = E.get('dinge_status', '') + _wht
    E['eingang_ersatz'] = (' . '.join(_LETZT['ersatz']))[:200]   # EINGANG_LETZT_V1: '' = alles frisch
    return E

def _deckel_vorige(pfad, k, last, max_min=15):
    """DECKEL_LUECKE_V1: juengste Zeile mit ist_max, hoechstens max_min vor der leeren letzten Zeile; sonst Abbruch mit Grund."""
    import csv as _csv
    t_leer = parse_iso(last[0]) if last else None
    if t_leer is None:
        raise RuntimeError('Eingang deckel ist_max leer, Zeit der leeren Zeile unlesbar: %r' % (last[:1],))
    with open(pfad, encoding='utf-8', errors='replace') as fh:
        zeilen = list(_csv.reader(fh))
    for z in reversed(zeilen[1:]):
        if len(z) > k and str(z[k]).strip():
            t = parse_iso(z[0])
            alt_min = (t_leer - t).total_seconds() / 60.0 if t is not None else None
            if alt_min is not None and 0.0 <= alt_min <= max_min:
                return z
            break
    raise RuntimeError('Eingang deckel ist_max leer (%s), keine Zeile mit Wert in den %d min davor' % (last[0][:19], max_min))

def lese_deckel(pfad):
    """Deckel = Spalte 'ist_max' der letzten Zeile, ueber die KOPFZEILE gefunden (nicht ueber eine dokumentierte Position --
    gemessen 22.09.: Spalte 3 trug 5.0, also nicht ist_max)."""
    return lese_deckel_zeile(pfad)[0]   # DECKEL_SPIEGEL_V1 (V137): derselbe Leser, die Zeile dazu in lese_deckel_zeile


def lese_deckel_zeile(pfad):
    """DECKEL_SPIEGEL_V1 (V137): lese_deckel bis V136 -> (Deckel, Zeile, Kopfzeile); dieselben Regeln und Abbrueche."""
    if not os.path.exists(pfad):
        raise RuntimeError('deckel_manager/log.csv fehlt -- Deckel unbekannt')
    kopf = None; last = None
    with open(pfad, newline='') as fh:
        rd = csv.reader(fh)
        for row in rd:
            if not row: continue
            if kopf is None: kopf = [c.strip() for c in row]
            if row[0][:2] == '20': last = row
    if not kopf or 'ist_max' not in kopf:
        raise RuntimeError('deckel_manager/log.csv: Kopfzeile ohne ist_max: %r' % (kopf[:10] if kopf else None))
    k = kopf.index('ist_max')
    if not last or len(last) <= k:
        raise RuntimeError('deckel_manager/log.csv: keine Datenzeile mit %d Spalten' % (k + 1))
    if not str(last[k]).strip():   # DECKEL_LUECKE_V1
        last = _deckel_vorige(pfad, k, last)
    v = f(last[k], 'deckel ist_max')
    if not (50 <= v <= 100):
        raise RuntimeError('Deckel ist_max=%s ausserhalb 50..100 (Zeile: %s)' % (v, ','.join(last)[:160]))
    return v, last, kopf


DECKEL_SPIEGEL = True         # DECKEL_SPIEGEL_V1 (V137, e4812a): Rueckweg sed -i 's/^DECKEL_SPIEGEL = True/DECKEL_SPIEGEL = False/' ~/verteiler_teile/v141/vt_01_basis.py (= V136, das Log allein)
DECKEL_LOG_FRISCH_MIN = 15    # DECKEL_SPIEGEL_V1: so alt darf die Zeile des Deckel-Logs fuer Gegenprobe und Rueckfall sein (der Manager schreibt alle 5 min)


def deckel_lesen(ha, pfad, E):
    """DECKEL_SPIEGEL_V1 (V137, 07.12.2026, Buendel e4812a, RESTPLAN P4-0) -> Deckel in %. Der Ist am Wechselrichter ueber die Rolle
    regler.gen24_soc_max: der Spiegel in HA, den gen24_soc_set nach jedem Schreiben und gen24_config_poll taeglich setzen und den der Deckel-Manager
    als ist_max in sein Log schreibt (deckel_manager GRENZEN max ist = dieselbe Rolle) -- also derselbe Wert, nur frueher: aendert der Manager
    (Stellen) oder gen24_config_poll (06:20) den Spiegel, nimmt V137 ihn einen Lauf vor dem Log. Gemessen 07.12. (Rueckblick 31 Tage, 8911
    Log-Zeilen gegen Influx deckel_effektiv): 0 anders -- im Fenster ohne Wechsel (Winter, fest 100), der Beleg ist die gemeinsame Quelle. Er gilt
    in 50..100 wie das Log. Gegenprobe: ist die Zeile des Logs hoechstens DECKEL_LOG_FRISCH_MIN alt, hat sie nicht gestellt (apply_max leer) und
    hat sich der Spiegel seither nicht geaendert (last_changed nicht nach der Zeile; ohne last_changed keine Gegenprobe), traegt sie denselben
    Wert, sonst steht beides im Status (nie still). Rueckfall: Spiegel unlesbar oder ausserhalb -> das frische Log, im Status
    als Ersatz; ist auch das Log alt, fehlt oder ist kaputt: Abbruch mit beiden Gruenden -- nie ein eingefrorener Wert (nach der Uebergabe der
    Gen24-Gruppe an die App steht das Log hier still). Schalter aus: lese_deckel wie V136."""
    if not DECKEL_SPIEGEL:
        return lese_deckel(pfad)
    sp = None; sp_grund = None; sp_lc = None
    try:
        _st = ha.state(ent('regler.gen24_soc_max')); sp = float(_st['state'])
        try:
            sp_lc = parse_iso(_st['last_changed']) if _st.get('last_changed') else None   # Gegenprobe nur, wenn der Spiegel seit der Log-Zeile steht
        except Exception:
            sp_lc = None
        if not (50 <= sp <= 100):
            raise ValueError('%s ausserhalb 50..100' % sp)
    except Exception as e:
        sp = None; sp_grund = 'Wechselrichter: %s' % e
    lg = None; lg_grund = None; gestellt = False; t = None
    try:
        v, z, kopf = lese_deckel_zeile(pfad)
        t = parse_iso(z[0])
        alter = (now_tz() - t).total_seconds() / 60.0 if t is not None else None
        if alter is None or alter > DECKEL_LOG_FRISCH_MIN or alter < -5:
            lg_grund = 'Deckel-Log %s' % ('ohne Zeit' if alter is None else ('%.0f min alt' % alter if alter > 0 else 'in der Zukunft'))
        else:
            lg = v; ia = kopf.index('apply_max') if 'apply_max' in kopf else None
            gestellt = bool(ia is not None and len(z) > ia and str(z[ia]).strip())
    except Exception as e:
        lg_grund = 'Deckel-Log: %s' % e
    if sp is not None:
        if lg is not None and not gestellt and sp_lc is not None and t is not None and sp_lc <= t and abs(lg - sp) > 0.01:
            _dg = ' . Deckel: Wechselrichter %.0f %%, Deckel-Log %.0f %% (Gegenprobe anders)' % (sp, lg)
            E['dinge_hinweis'] = E.get('dinge_hinweis', '') + _dg; E['dinge_status'] = E.get('dinge_status', '') + _dg
        return sp
    if lg is not None:
        _LETZT['ersatz'].append(('Deckel aus dem Deckel-Log (%s)' % sp_grund)[:120])
        return lg
    raise RuntimeError(('Deckel unbekannt: %s; %s' % (sp_grund, lg_grund))[:200])

def _einspeisung_kennwert(e):
    """PREIS_FEST_V1 (V125): -> der Kennwert einspeisung_ct_kwh am Platz netz (ct/kWh), wenn der Helfer FEHLT (HTTP 404); sonst None -- tot (unavailable,
    unlesbar, ausserhalb) bleibt der Kopfwert wie V124, ebenso ohne Kennwert oder mit kaputtem Kennwert bzw. Standort (pruefe() nennt ihn). Wirft nie."""
    try:
        if 'HTTP 404' not in str(e):
            return None
        return _VT_ANLAGE.kennwert('netz', _PREIS_FEST_EINSP_KW)
    except Exception:
        return None


def lese_einspeisung(ha, E):
    """K08_EINSPEISUNG_V1 (05.10.2026, Review K-08): die Einspeiseverguetung aus dem EINEN Helfer (input_number.einspeiseverguetung,
    seit INITIAL_WEG_V1 ohne Dateiwert, ein Tarifwechsel ist ein Handgriff) statt einer zweiten Kopie im Kopf. Unlesbar oder
    ausserhalb 0..0,5 EUR/kWh -> der Kopfwert, sichtbar im Attribut einspeisung_quelle. Wirft nie."""
    try:
        v = float(ha.state(ent('regler.einspeiseverguetung'))['state'])
        if not (0.0 <= v <= 0.5):
            raise ValueError('%s ausserhalb 0..0,5' % v)
        P['einspeisung_eur'] = v
        E['einspeisung_quelle'] = 'Helfer %.4f EUR/kWh' % v
    except Exception as e:
        _ek = _einspeisung_kennwert(e)   # PREIS_FEST_V1 (V125): der Helfer fehlt -> die Angabe des Standorts
        if _ek is not None:
            P['einspeisung_eur'] = _ek / 100.0
            E['einspeisung_quelle'] = ('Kennwert %s %g ct/kWh (Angabe des Standorts, Helfer fehlt)' % (_PREIS_FEST_EINSP_KW, _ek))[:100]
        else:
            E['einspeisung_quelle'] = ('RUECKFALL %.3f EUR/kWh (Helfer: %s)' % (P['einspeisung_eur'], e))[:100]
    return P['einspeisung_eur']


# ---------------- ZIEL_V1 (V109, 10.11.2026, Zielbild E6 -- der Haken, nicht der Regler; Betreiber 10.11. 11:33: 'erstmal nur vorsehen dass das nicht fest einprogrammiert ist') ----------------
# Der Standort traegt das Ziel 'Netz fuer die WP' (~/anlage/anlage.json ziele.netz_fuer_wp, Katalog: einziger Wert 'nie'). Der Verteiler
# liest es beim Start jedes Laufs. 'nie' ist die harte Regel, mit der Wasserfall, Regelpruefer und Stopp-Vorlagen rechnen -- der Plan ist
# derselbe wie ohne diese Lesung. Jeder andere Wert (auch einer, den ein spaeterer Katalog erlaubt) ist hier nicht umgesetzt: der Lauf
# endet mit FEHLER wie bei einem unlesbaren Eingang (kein Plan, sensor.verteiler unavailable, die WP startet dann nur aus gemessener
# Einspeisung -- fail-safe), nie ein stiller Rueckfall auf 'nie'. Kein Schalter, kein neues Attribut. Rueckweg: ein --zurueck e1011q.
# ZIEL_GRUNDBEDARF_V1 (V127, 24.11.2026, EW4 T1): der zweite Wert grundbedarf -- die Waermepumpe regelt ihren Grundbedarf selbst und darf dafuer
# Netz nehmen, nur die Anhebung kommt aus dem Ueberschuss. V127 rechnet den Plan damit noch wie mit nie (die Waermepumpe als Last und die Anhebung
# ohne Puffer kommen mit EW4 T2); es aendern sich nur die Absicht (vt_08 _ab_wp_wort: normal statt gesperrt) und der Status ('Ziel Netz fuer die
# Waermepumpe: Grundbedarf', derselbe Kanal wie 'ohne Vorlage'). Ein Wert ausserhalb dieser Liste bleibt FEHLER wie V109. Die Attribute von
# sensor.verteiler (wp_freigabe usw.) bleiben, wie der Plan sie rechnet -- an ihnen haengt in Referenzstandort die HA-Mechanik.
ZIEL_NETZ_UMGESETZT = ('nie', 'grundbedarf', 'nach_preis')
# NACH_PREIS_V1 (V145, 19.12.2026, Paket 20d, Nutzer 19.12. 13:09 'muss eine Einstellung in der App werden'): der dritte Wert nach_preis -- die Waermepumpe
# darf Netzstrom nehmen, wenn der Plan es guenstiger rechnet. Mechanik: der Netz-Weg von 'Holz aus bis' (plane, netz_block: Pflicht-Bloecke in den billigsten
# Vierteln, die eine Luecke nach der Ueberbrueckung schliessen) ist im ganzen Horizont offen; je Luecke gewinnt eine Holz-Ladung, wenn es ein Holz-Fenster gibt
# und der Block je kWh Waerme mehr kostet als waerme_wert_eur_kwh (Holz je kWh). Ohne Holzkessel (holz_ladung_max 0) immer der Block. Vor einer aktiven Frist
# 'Holz aus bis' gilt sie wie bisher (Netz ohne Preisvergleich); mit 'Urlaub bis' und mit angehaltener Waermepumpe rechnet nach_preis wie nie. Die Absicht
# sagt ausserhalb der Bloecke gesperrt wie bei nie (der Plan gibt frei, netz_erlaubt nur im Block). Der Status nennt das Ziel einmal. nie und grundbedarf
# rechnen Byte fuer Byte wie V144.# OPTIMIERUNG_V1 (V140, 15.12.2026, Paket 13 Bau 2b Strang F, Vertrag BAU2B_V1 E5): das Ziel 'Worauf optimieren' (basis.anlage.ziel('optimierung')).
# kosten (Vorgabe) rechnet wie V139; netz: kein Netzladen des Hausakkus (wie Baustein netzladen aus, netzladen_im_plan), der Status nennt das Ziel einmal
# (derselbe Kanal wie 'ohne Vorlage'), E['optimierung'] = 'netz' (nur dann -- der Mitschnitt des Referenzstandorts bleibt gleich). Ein Katalog ohne das Ziel = kosten
# (vor Katalog V37 gab es nur das); ein anderer Wert wirft wie netz_fuer_wp -> FEHLER, kein Plan.
# Rueckweg: sed -i 's/^_OPT_NETZ = True/_OPT_NETZ = False/' ~/verteiler_teile/v141/vt_01_basis.py (dann rechnet netz wie kosten)
_OPT_NETZ = True   # Unterstrich (auch _EINSTELLUNG): der Eingangs-Mitschnitt nimmt nur Namen in GROSS ohne Unterstrich als Schalter auf -- der Mitschnitt des Referenzstandorts bleibt gleich
_OPTIMIERUNG_UMGESETZT = ('kosten', 'netz')
_OPT_NETZ_TEXT = 'Ziel wenig Netzstrom: kein Netzladen des Hausakkus'   # OPTIMIERUNG_V1 (Unterstrich: der Eingangs-Mitschnitt nimmt ihn nicht als Schalter auf)


def ziel_optimierung():
    """OPTIMIERUNG_V1: -> 'kosten' | 'netz' oder wirft (ValueError aus basis.anlage, RuntimeError bei einem Wert, den der Verteiler nicht rechnet)."""
    try:
        w = _VT_ANLAGE.ziel('optimierung')
    except KeyError:   # Katalog ohne das Ziel: wie heute
        return 'kosten'
    if w not in _OPTIMIERUNG_UMGESETZT:
        raise RuntimeError('Ziel optimierung = %r: der Verteiler rechnet nur %s -- kein Plan' % (w, ' / '.join(_OPTIMIERUNG_UMGESETZT)))
    return w

SELBST_HEIZT = True   # SELBST_HEIZT_V1 (V166): wp_heizt_selbst. Rueckweg: False = V165 (der Plan rechnet mit grundbedarf wie mit nie)
_ZIEL_GRUNDBEDARF_TEXT = 'Ziel Netz fuer die Waermepumpe: Grundbedarf'
_ZIEL_NACH_PREIS_TEXT = 'Ziel Netz fuer die Waermepumpe: nach Preis'   # NACH_PREIS_V1 (Unterstrich: kein Schalter im Mitschnitt)   # ZIEL_GRUNDBEDARF_V1: der Status-Text (Unterstrich: der Eingangs-Mitschnitt nimmt ihn nicht als Schalter auf)


_QUELLE_ROLLE = 'wp.quelle_c'   # QUELLE_V1: freiwillig (Katalog pflicht false)


def wp_quelle_lesen(ha, lauf=True):
    """QUELLE_V1 (V148): -> {'art': sole|luft|ansaugluft|None, 'live_c': Zahl|None, 'grund': Text}. Katalog ohne Ziel wp_quelle: art None (wie V147).
    Rolle wp.quelle_c nicht zugeordnet: live None; zugeordnet, aber unlesbar oder ausserhalb -30..50 C: live None, der Grund sagt es (der COP
    rechnet dann fest bzw. bei luft mit dem Waermeplan) -- nie ein Abbruch."""
    try:
        art = _VT_ANLAGE.ziel('wp_quelle')
    except KeyError:
        return {'art': None, 'live_c': None, 'grund': 'Katalog ohne wp_quelle'}
    except ValueError as e_:   # ein ungueltiger Wert im Standort: fest rechnen, nie ein Abbruch (anders als netz_fuer_wp, das die WP sperrt)
        return {'art': None, 'live_c': None, 'grund': ('wp_quelle ungueltig: %s' % e_)[:120]}
    try:
        eid = _VT_ANLAGE.ent(_QUELLE_ROLLE)   # freiwillige Rolle: nicht zugeordnet ist kein Abbruch (anders als ent/ent_o)
    except _VT_ANLAGE.RolleFehlt:
        return {'art': art, 'live_c': None, 'grund': 'ohne Fuehler'}
    try:
        v = float(ha.state(eid)['state'])
    except Exception as e_:
        return {'art': art, 'live_c': None, 'grund': ('Fuehler %s unlesbar (%s)' % (eid, type(e_).__name__))[:120]}
    if not (-30.0 <= v <= 50.0):
        return {'art': art, 'live_c': None, 'grund': 'Fuehler %s ausserhalb -30..50 C (%.1f)' % (eid, v)}
    if not lauf:   # P['wp_sole_c'] gilt unter Last; ein Ruhewert (Sole erholt, Ansaugluft ohne Abkuehlung) wuerde 48 h zu viel Waerme planen
        return {'art': art, 'live_c': None, 'grund': 'Fuehler %s: Waermepumpe steht, Ruhewert nicht genommen' % eid}
    return {'art': art, 'live_c': v, 'grund': 'Fuehler %s (unter Last)' % eid}


def ziel_netz_fuer_wp():
    """ZIEL_V1: -> 'nie' (V127: oder 'grundbedarf', ZIEL_GRUNDBEDARF_V1; V145: oder 'nach_preis', NACH_PREIS_V1) oder wirft (ValueError aus basis.anlage bei einem Wert ausserhalb des Katalogs, KeyError ohne das Ziel im
    Katalog, RuntimeError bei einem Wert, den der Katalog kennt, der Verteiler aber nicht rechnet). main() faengt es wie jeden
    unlesbaren Eingang: Status 'FEHLER: ...', kein Plan."""
    w = _VT_ANLAGE.ziel('netz_fuer_wp')   # direkt am Modul: der Name ziel gehoert im Verteiler schon dem Ladeziel (vt_02)
    if w not in ZIEL_NETZ_UMGESETZT:
        raise RuntimeError("Ziel netz_fuer_wp = %r: der Verteiler rechnet nur %s -- kein Plan, die WP bleibt aus" % (w, ' / '.join(ZIEL_NETZ_UMGESETZT)))
    return w


# ---------------- DIREKT_PAAR_V1 (V128, 27.11.2026, EW4 T2 'Paar Waermepumpe -> Gebaeude bzw. Warmwasser ohne Puffer') ----------------
# Ein Waermeerzeuger mit Fuehrung plan ohne Puffer ist gueltig und wird geplant -- nur die Anhebung, nie der Grundbedarf:
#  - Standort: kein Ding am Platz puffer, ein Ding am Platz waermepumpe (waerme_liste traegt am Eintrag 'direkt' = die ids der angeschlossenen
#    Waermespeicher: ohne Kennwert speicher die Dinge an den Plaetzen haus (masse) und warmwasser (grenze), mit Kennwert speicher genau dieser,
#    wenn er an einem dieser zwei Plaetze steht -- sonst bleibt es beim AUSFALL 'Paar nicht im Kern'). Keine Liste = die Waermepumpe ist reine Last.
#  - Lesen (direkt_lesen, nach waerme_felder): lebt sie? (wp.sg4 und wp.verdichter on/off; sonst AUSFALL im Status, keine Anhebung -- tot ist
#    nie 'ohne Ding'). Grundbedarf als LAST: Waermebedarf je Stunde des Waermeplans ohne Puffer (waermefelder.py WF_OHNE_PUFFER_V1, Sensor
#    aus.waermeplan_48h) / Kennwert cop der Waermepumpe, je Stunde auf plan_last_w (der Haushalt des Plans) -- fehlt Plan oder cop: Last 0 und der
#    Status sagt es, nie ein Abbruch. Obergrenze je angeschlossenem Speicher: Kennwert raum_max_c (haus, Ist = Rolle haus.eg_c) bzw. ww_max_c
#    (warmwasser, Ist = Rolle ww.unten_c); ein Speicher ohne Kennwert oder mit unlesbarem Ist erlaubt keine Anhebung.
#  - Planen (direkt_anhebung, nach dem fertigen Plan): je Viertel vorsichtiger Ueberschuss = min(Plan-PV, rohe PV x Faktor der vorsichtigen PV
#    z4_pv_faktor) - Haushalt (mit Grundbedarf) - Auto - Akku-Ladung (im Zweifel vor der Anhebung); 'frei' nur in zusammenhaengenden Laeufen
#    >= Mindestlauf, in denen er jedes Viertel >= aufnahme_kw x 0,25 h traegt, zwischen zwei Laeufen >= Pause (Kennwerte min_lauf_min,
#    min_pause_min, sonst die Code-Werte wie paar). Die Grenze haelt das Neuplanen jedes Laufs (das Ist wird jeden Lauf neu gelesen).
#  - Nicht gebucht: die Anhebung aendert nur die Absicht (frei, Zusatz anhebung) und das eigene Attribut wp_anhebung -- nie R, Last,
#    Hausakku-/Netz-Plan oder Bilanz; der Kern bleibt fuer die Waermepumpe gesperrt (sommer_block wie V127), die Kniffe des Puffers greifen nicht.
#  - Ziel (E2): ohne Puffer ist 'gesperrt' nie -- ziel_wirksam() sagt dort grundbedarf, der Status nennt einmal _ZIEL_NIE_OHNE_PUFFER_TEXT.
# Referenzstandort (Puffer) betritt keinen dieser Zweige. Kein Schalter; Rueckweg: ein --zurueck e0212b.
# NETZ_BLOCK_ZIEL_V1 (V128, E1): mit Ziel grundbedarf setzt plane() keinen Netz-Block ('Holz aus bis', 'Urlaub bis') -- die Waermepumpe regelt
# ihren Grundbedarf selbst, die Anhebung kommt nur aus dem Ueberschuss; ohne Puffer ist die Waermepumpe nie im Kern (paar im_kern False), dort setzt
# plane() ohnehin keinen (U5c-2). plane() fragt dafuer nur das Ziel, nie den Standort (hat_platz). Referenzstandort (nie, Puffer) unveraendert.
_ZIEL_NIE_OHNE_PUFFER_TEXT = 'Ziel nie ohne Puffer nicht durchsetzbar: die Waermepumpe regelt ihren Grundbedarf selbst'
_DIREKT_KW_PLATZ = {'cop': 'waermepumpe', 'aufnahme_kw': 'waermepumpe', 'ziel_c': 'waermepumpe', 'verlust_kw_k': 'haus', 'raum_max_c': 'haus', 'ww_max_c': 'warmwasser'}
_DIREKT_IST = {'haus': ('haus.eg_c', 'raum_max_c', 'Raum'), 'warmwasser': ('ww.unten_c', 'ww_max_c', 'Warmwasser')}   # Platz -> (Ist-Rolle, Kennwert, Wort)
# ---------------- V130 (16.11.2026, Buendel e0412a 'Reste EW4 T2'): drei Nachbesserungen am Paar ohne Puffer (Referenzstandort mit Puffer betritt keinen Zweig) ----------------
# IST_ALTER_V1 (H6): das Ist der Obergrenze (haus.eg_c, ww.unten_c) zaehlt nur mit einer frischen Meldung (last_reported, sonst last_updated) --
#   die Altersgrenze ist die, die der Verteiler fuer denselben Fuehler-Typ schon hat: Raum wie die Abluft (HAUS_MITTEL_ALT_MIN, lese_haus_mittel:
#   ein Raumfuehler meldet nur Aenderungen), Warmwasser wie die Puffer-Fuehler (KURVE_LIVE_MAX_MIN, lese_kurve). Aelter oder ohne Zeitstempel: dieser
#   Speicher ist unlesbar und erlaubt nichts (Grund in grenze und im Status von wp_anhebung). Vorher erlaubte ein haengender Fuehler unter der Grenze weiter.
# HEIZSTAB_WEICHT_V1 (H1): Vorrang laut REGELN WP vor Heizstab. Der Plan gibt dem Heizstab Ueberschuss in Schritt 5 (nach dem Akku, vor dem Export,
#   R['ohm']); direkt_anhebung zieht vom vorsichtigen Ueberschuss Haushalt, Auto und Akku-Ladung ab, nicht den Heizstab -- beide verplanten denselben
#   Ueberschuss. Jetzt: die Anhebung nimmt den vorsichtigen Ueberschuss zuerst; in jedem Viertel mit Anhebung bekommt der Heizstab hoechstens den Rest
#   (vorsichtiger Ueberschuss - Aufnahme), so dass Anhebung + Heizstab-Plan den vorsichtigen Ueberschuss nie uebersteigen. Der Heizstab-Plan nach der
#   Anhebung steht in out['anhebung']['heizstab_kwh'] (je Viertel), was er abgibt in heizstab_weicht_kwh und im Status. R bleibt (die Anhebung wird nie
#   gebucht, DIREKT_PAAR_V1; die Bilanz je Viertel bleibt geschlossen). Stellen kann der Plan den Heizstab nicht (kein Stellweg): netzfrei bleibt es nur,
#   wenn der Heizstab dem gemessenen Ueberschuss nachregelt (WARNUNG bleibt).
# URLAUB_DIREKT_V1 (H5, Entscheidung 16.11. 09:10): im Urlaub ist die Obergrenze der Anhebung das Urlaubs-Soll -- keine Waerme auf Vorrat in ein leeres
#   Haus, Warmwasser keine Anhebung; in den letzten URLAUB_DIREKT_VOR_H (24 h) vor 'Urlaub bis' die normalen Grenzen (Vorwaermen aus Ueberschuss). Der
#   Verteiler kennt kein eigenes Urlaubs-Soll; die Temperatur, die er fuer das Haus im Urlaub liest, ist die Notgrenze (regler.urlaub_notgrenze_c,
#   lese_urlaub, 10..18 C, Code 14) -- sie gilt als Urlaubs-Soll. Das Fenster: urlaub_lage (aktiv, ab absenk_ab bis bis - 24 h), je Viertel. Ohne Urlaub
#   wie V129. Widerlegt, wenn ein Standort im Urlaub Ueberschuss sonst fuer nahe 0 ct einspeist und die Waerme bei der Rueckkehr noch im Haus ist.
_DIREKT_IST_ALT_MIN = {'haus': HAUS_MITTEL_ALT_MIN, 'warmwasser': KURVE_LIVE_MAX_MIN}   # IST_ALTER_V1 (V130): Platz -> Altersgrenze des Ist in min (eine Wahrheit mit lese_haus_mittel bzw. lese_kurve)
URLAUB_DIREKT_VOR_H = 24.0   # URLAUB_DIREKT_V1 (V130): so viele Stunden vor 'Urlaub bis' gelten die normalen Obergrenzen


class _IstAlt(ValueError):
    """IST_ALTER_V1 (V130): das Ist einer Obergrenze meldet zu lange nichts."""


def _direkt_ist_frisch(st, platz, jetzt=None):
    """IST_ALTER_V1 (V130): wirft _IstAlt, wenn die letzte Meldung (last_reported, sonst last_updated) des Ist am Platz platz aelter ist als
    _DIREKT_IST_ALT_MIN[platz] oder keinen Zeitstempel traegt. Sonst nichts."""
    z_ = st.get('last_reported') or st.get('last_updated')
    gr_ = _DIREKT_IST_ALT_MIN[platz]
    try:
        al_ = ((jetzt or now_tz()) - parse_iso(z_)).total_seconds() / 60.0 if z_ else None
    except Exception:
        al_ = None
    if al_ is None or al_ > gr_:
        raise _IstAlt('still seit %s min, Grenze %.0f min' % ('?' if al_ is None else '%.0f' % al_, gr_))


def _direkt_urlaub(E, d, q, jetzt=None):
    """URLAUB_DIREKT_V1 (V130): die Obergrenze je Viertel im Urlaub. -> None ohne Urlaub (urlaub_lage nicht aktiv) oder wenn nur noch die letzten
    URLAUB_DIREKT_VOR_H Stunden bleiben (dann wie V129); sonst {'maske': [bool je Viertel von q], 'text'}: in einem Viertel, das in [absenk_ab,
    bis - 24 h) faellt, ist ein Speicher am Platz haus frei, wenn sein Ist (gelesen und frisch, mit Kennwert raum_max_c) unter dem Urlaubs-Soll
    (Notgrenze des Urlaubs) liegt; Warmwasser nie. Sonst gilt d['frei'] wie V129. Rein bis auf urlaub_lage (liest E['urlaub'])."""
    ul_ = urlaub_lage(E, jetzt or now_tz())
    if not ul_.get('aktiv') or ul_.get('bis') is None or ul_.get('absenk_ab') is None:
        return None
    von_ = ul_['absenk_ab']; bis_ = ul_['bis'] - dt.timedelta(hours=URLAUB_DIREKT_VOR_H)
    if ul_.get('heizung') == 'app': bis_ = min(bis_, ul_['vorheiz_ab'])   # URLAUB_ALLE_V1: wer frueher anfaengt, darf auch frueher
    if bis_ <= von_:
        return None
    soll_ = float(ul_['notgrenze_c'])
    hu_ = [g_ for g_ in d.get('grenze') or [] if g_.get('platz') == 'haus' and g_.get('ist_c') is not None]
    fu_ = any(g_['ist_c'] < min(soll_, float(g_.get('max_c', soll_))) for g_ in hu_)
    m_ = [fu_ if (t_ + dt.timedelta(minutes=15) > von_ and t_ < bis_) else bool(d.get('frei')) for t_ in q]
    tx_ = 'Urlaub: Haus hoechstens %.1f C (Urlaubs-Soll, %s), kein Warmwasser bis %s' % (
        soll_, ('Raum %.1f C' % hu_[0]['ist_c']) if hu_ else 'kein Raum-Ist', bis_.astimezone(TZ).strftime('%d.%m. %H:%M'))
    return {'maske': m_, 'text': tx_}


def _direkt_bereich(name):
    """DIREKT_PAAR_V1: -> (min, max) des Kennwerts name aus dem Katalog (plaetze.<platz>.kennwerte, eine Wahrheit mit pruefe()). ValueError ohne Bereich."""
    b = ((((_VT_ANLAGE.katalog().get('plaetze') or {}).get(_DIREKT_KW_PLATZ[name]) or {}).get('kennwerte') or {}).get(name) or {}).get('bereich')
    if not (isinstance(b, list) and len(b) == 2):
        raise ValueError('Kennwert %s: der Katalog nennt keinen Bereich' % name)
    return float(b[0]), float(b[1])


def wp_ohne_puffer():
    """DIREKT_PAAR_V1: steht am Standort eine Waermepumpe am Platz und kein Ding am Platz puffer? Am Standort gefragt (wirft wie hat_platz)."""
    return hat_platz('waermepumpe') and not hat_platz('puffer')


def ziel_wirksam():
    """DIREKT_PAAR_V1 (E2) / NETZ_BLOCK_ZIEL_V1 (E1): 'grundbedarf', wenn das Ziel grundbedarf ist oder die Waermepumpe ohne Puffer steht (dort
    ist 'gesperrt' nie: das Haus wuerde kalt); sonst 'nie'. Fragt zuerst das Ziel (ein unbekannter Wert wirft wie ziel_netz_fuer_wp)."""
    return 'grundbedarf' if ziel_netz_fuer_wp() == 'grundbedarf' or wp_ohne_puffer() else 'nie'


# WP_COP_VORGABE_V1 (V156): Fraunhofer ISE, Feldtest an 77 Waermepumpen in bestehenden Wohnhaeusern (Presseinformation 30/2025): Jahresarbeitszahl Luft im Mittel 3,4 (2,6 bis 4,9),
# Erdreich 4,3 (3,6 bis 5,4). Erdreich nur, wenn der Standort es sagt (Ziel wp_quelle in anlage.json) -- die Vorgabe des Katalogs ist keine Angabe.
_WP_COP_VORGABE = {'sole': 4.3}; _WP_COP_VORGABE_LUFT = 3.4


def wp_cop_vorgabe():
    """WP_COP_VORGABE_V1: -> (cop, Text) fuer eine Waermepumpe ohne Kennwert cop. Wirft nie."""
    try:
        q_ = (_VT_ANLAGE.standort().get('ziele') or {}).get('wp_quelle')
    except Exception:
        q_ = None
    return (_WP_COP_VORGABE[q_], 'angenommen, Erdreich') if q_ in _WP_COP_VORGABE else (_WP_COP_VORGABE_LUFT, 'angenommen')


def direkt_lesen(ha, E, wp, sp):
    """DIREKT_PAAR_V1: das Paar ohne Puffer lesen (Kopf dieses Abschnitts) -> E['direkt']; haengt den Grundbedarf an E['plan_last_w'], den Text an
    dinge_hinweis/dinge_status und eine tote Waermepumpe an waerme_ausfall. Wirft nie (jeder Fehler steht im Status)."""
    d = {'erzeuger': wp.get('id'), 'speicher': list(wp.get('direkt') or []), 'cop': wp.get('cop'), 'aufnahme_kw': wp.get('aufnahme_kw'), 'min_anteil': wp_min_anteil(wp),
         'ruhe': wp.get('ruhe'), 'min_lauf_viertel': wp.get('min_lauf_viertel', P['wp_min_lauf_viertel']), 'min_pause_viertel': wp.get('min_pause_viertel', P['wp_min_pause_viertel']),
         'tot': None, 'grundlast_kwh': 0.0, 'grundlast_w': None, 'grenze': [], 'frei': False}
    for k_ in ('wp.sg4', 'wp.verdichter'):   # lebt sie? derselbe Stellweg und Zustand, den Referenzstandort liest
        try:
            s_ = str((wp_sg4_lesen(ha) if k_ == 'wp.sg4' else ha.state(ent(k_)))['state'])   # WP_OHNE_SG4_V1 (V152)
        except Exception as x_:
            s_ = 'unlesbar (%s)' % str(x_)[:60]
        if s_ not in ('on', 'off') and d['tot'] is None:
            d['tot'] = '%s %s' % (k_, s_)
    try:   # ANHEBUNG_BLEIBT_V1: steht der Kontakt (ohne Kontakt: laeuft der Verdichter), und seit wann
        sg_, se_, vd_ = wp_lauf_lesen(ha)[:3]; d['an'] = {'on': True, 'off': False}.get(sg_); d['seit'] = se_
        if wp_kuehlt_lesen(ha, vd_, se_)[0]: E['wp_kuehlt'] = True   # WP_KUEHLT_V1
    except Exception:
        d['an'] = None
    try:
        ent('wp.sg4'); d['kontakt'] = True
    except _VT_ANLAGE.RolleFehlt:
        d['kontakt'] = False
    try:   # der Grundbedarf als Last (E3)
        if wp_geraet_aus_lesen() is not None: raise ValueError('sie ist am Geraet ausgeschaltet')   # WP_GERAET_AUS_V1 (V166)
        if d['cop'] is None:   # WP_COP_VORGABE_V1 (V156): ohne Angabe die mittlere Jahresarbeitszahl der Bauart -- ihr Strom fehlte sonst ganz im Plan
            d['cop'], d['cop_quelle'] = wp_cop_vorgabe()
        w_ = ha.state(ent('aus.waermeplan_48h'))
        if str(w_.get('state')) in SG4_TOT:
            raise ValueError('Waermeplan %s' % w_.get('state'))
        b_ = w_.get('attributes') or {}; z_ = b_.get('zeiten'); q_ = b_.get('waermebedarf_kwh')
        if not (isinstance(z_, list) and isinstance(q_, list) and len(z_) == len(q_) == 48):
            raise ValueError('Waermeplan ohne 48 Stunden')
        if 'nur Wetter' in str(b_.get('bedarf_quelle')):   # WETTER_UEBERALL_V1: sie macht nur das Warmwasser -- keine gerechnete Null als Grundbedarf ausgeben
            raise ValueError('sie heizt das Haus nicht')
        je_ = {}
        for t_, v_ in zip(z_, q_):
            x_ = f(v_, 'waermebedarf_kwh')
            if x_ < 0:
                raise ValueError('Waermeplan mit negativem Bedarf')
            je_[parse_iso(t_)] = x_
        gl_ = [je_[t_] / d['cop'] * 1000.0 if t_ in je_ else None for t_ in E['plan_zeiten']]   # W im Mittel der Stunde
        n_ = sum(1 for x_ in gl_ if x_ is None)
        if n_ == len(gl_):
            raise ValueError('Waermeplan passt zu keiner Stunde der 48-h-Reihe')
        gl_ = [x_ if x_ is not None else 0.0 for x_ in gl_]
        E['plan_last_w'] = [a_ + g_ for a_, g_ in zip(E['plan_last_w'], gl_)]
        d['grundlast_w'] = [round(x_, 1) for x_ in gl_]; d['grundlast_kwh'] = round(sum(gl_) / 1000.0, 2)
        tx_ = 'Grundbedarf der Waermepumpe %.1f kWh in 48 h als Last (Waermeplan / cop %g%s)%s' % (d['grundlast_kwh'], d['cop'], (' ' + d['cop_quelle']) if d.get('cop_quelle') else '', (', %d h ohne Waermeplan' % n_) if n_ else '')
    except Exception as x_:
        tx_ = ('Grundbedarf der Waermepumpe nicht im Plan: %s' % x_)[:140]
    d['grundlast_text'] = tx_
    for s_ in sp:   # die Obergrenze je angeschlossenem Speicher (E5)
        if s_.get('id') not in d['speicher']:
            continue
        g_ = {'id': s_.get('id'), 'platz': s_.get('platz'), 'frei': False}
        k_, kn_, wo_ = _DIREKT_IST.get(s_.get('platz'), (None, None, None))
        if kn_ is None:
            g_['grund'] = '%s ohne Ist' % s_.get('id')
        elif s_.get(kn_) is None:
            g_['grund'] = '%s ohne Kennwert %s' % (s_.get('id'), kn_)
        else:
            try:
                st_ = ha.state(ent(k_) if k_ != 'ww.unten_c' else rolle_erste((k_, 'ww.oben_c'))); ist_ = wasser_echt(f(st_['state'], k_), k_); _direkt_ist_frisch(st_, s_.get('platz'))   # NULL_AUSSETZER_V1; IST_ALTER_V1 (V130): ein Ist ohne frische Meldung ist unlesbar
                g_.update(ist_c=ist_, max_c=s_[kn_], frei=ist_ < s_[kn_])
                g_['grund'] = '%s %.1f %s %.1f C' % (wo_, ist_, '<' if g_['frei'] else '>=', s_[kn_])
            except Exception as x_:   # IST_ALTER_V1 (V130): der Grund nennt das Alter
                g_['grund'] = '%s %s unlesbar%s' % (s_.get('id'), wo_, (' (%s)' % x_) if isinstance(x_, _IstAlt) else '')
        d['grenze'].append(g_)
    d['frei'] = any(g_['frei'] for g_ in d['grenze'])
    E['direkt'] = d
    _dh = ' . Waermepumpe ohne Puffer: ' + tx_
    E['dinge_hinweis'] = E.get('dinge_hinweis', '') + _dh; E['dinge_status'] = E.get('dinge_status', '') + _dh
    if d['tot']:   # der Fehlerkanal des Waerme-AUSFALL (main haengt ihn an den Status), unabhaengig vom Plan
        E['waerme_ausfall'] = (((E['waerme_ausfall'] + '; ') if E.get('waerme_ausfall') else 'AUSFALL: ') + 'Waermepumpe ohne Puffer tot: %s -- keine Anhebung' % d['tot'])[:200]
    return d


def _direkt_laeufe(ok, mn, pz, ende=None, laeuft=False):
    """DIREKT_PAAR_V1: ok = je Viertel traegt der vorsichtige Ueberschuss die Aufnahme -> [(start, laenge), ...]: zusammenhaengende Laeufe >= mn
    Viertel, zwischen zwei Laeufen >= pz Viertel (der spaetere beginnt notfalls spaeter). ANHEBUNG_BLEIBT_V1: laeuft = es hebt gerade an: das
    geht weiter, egal wie kurz der Rest ist (den Mindestlauf haelt der Treiber); ende = Viertel, zu dem der letzte Lauf vor diesem Plan aufhoerte. Rein."""
    r = []; k = 0; n = len(ok)
    if laeuft:
        while k < n and ok[k]: k += 1
        if k: r.append((0, k))
        ende = k
    while k < n:
        if not ok[k]:
            k += 1; continue
        j = k
        while j < n and ok[j]:
            j += 1
        s = k if ende is None else max(k, ende + pz)
        if j - s >= max(1, mn):
            r.append((s, j - s)); ende = j
        k = j
    return r


def _direkt_vorher(E, d, q0):
    """ANHEBUNG_BLEIBT_V1: was der letzte Plan anhob -> (ende, laeuft) fuer _direkt_laeufe und das Ende der letzten geplanten Anhebung (datetime oder None). Es zaehlt nur,
    was geplant UND gemessen ist: Eine geplante Anhebung, die der Treiber nie begann, macht keine Pause (der Kontakt steht seit langem), ein Neustart von Home Assistant ohne Anhebung davor auch nicht. Wirft nie."""
    try:
        v = (E.get('vorplan') or {}).get('anhebung') or {}
        b = [min(parse_iso(t_) + dt.timedelta(minutes=15 * int(l_)), q0) for t_, l_ in v.get('laeufe') or [] if parse_iso(t_) < q0]
        z = max(b) if b else parse_iso(v['zuletzt']) if v.get('zuletzt') else None
        if z is None or d.get('an') is None: return None, False, z
        if d['an']: return None, z == q0, z
        if z == q0 and not d.get('kontakt', True): return None, False, z   # ohne Kontakt: der Verdichter steht kurz (Abtauen, Takten), der Sollwert ist noch oben -- kein Ende der Anhebung
        s = parse_iso(d['seit']) if d.get('seit') else None
        if s is None or z < q0 - dt.timedelta(minutes=15 * (d['min_lauf_viertel'] + d['min_pause_viertel'])): return None, False, z   # lange her: last_changed kommt dann von etwas anderem
        return int(math.ceil(((s - q0).total_seconds() - 60.0) / 900.0)), False, z   # eine Minute: der Treiber schaltet kurz nach dem Viertel
    except Exception:
        return None, False, None


def direkt_anhebung(E, out):
    """DIREKT_PAAR_V1: die Anhebung am fertigen Plan -> out['anhebung'] = {status, viertel [0/1 je Viertel], laeufe, kwh} (Kopf dieses Abschnitts).
    Liest out nur (R bleibt, wie der Plan es rechnet). Ohne E['direkt'] nichts (None)."""
    d = E.get('direkt')
    if not isinstance(d, dict) or E.get('wp_angehalten') is not None:   # WP_ANHALTEN_V1 (V134): angehalten -- keine Anhebung
        return None
    R = out['R']; n_ = len(R['pv']); fr = [0] * n_
    a = {'status': None, 'viertel': fr, 'laeufe': [], 'kwh': 0.0}
    vor_, an_, zu_ = _direkt_vorher(E, d, out['q'][0])   # ANHEBUNG_BLEIBT_V1
    if zu_ is not None: a['zuletzt'] = iso(zu_)
    akw = d.get('aufnahme_kw')
    um_ = _direkt_urlaub(E, d, out['q'])   # URLAUB_DIREKT_V1 (V130): None ohne Urlaub (wie V129)
    fm_ = um_['maske'] if um_ is not None else [bool(d.get('frei'))] * n_   # URLAUB_DIREKT_V1: je Viertel, ob ein Speicher unter seiner (dann geltenden) Obergrenze ist
    if um_ is not None:
        a['urlaub'] = um_['text']
    if d.get('tot'):
        a['status'] = 'AUS: Waermepumpe tot (%s) -- keine Anhebung' % d['tot']
    elif not d.get('speicher'):
        a['status'] = 'AUS: ohne Waermespeicher -- die Waermepumpe ist reine Last'
    elif akw is None:
        a['status'] = 'AUS: ohne Kennwert aufnahme_kw an der Waermepumpe -- keine Anhebung'
    elif not any(fm_):   # URLAUB_DIREKT_V1 (V130): ohne Urlaub = not d['frei'] wie V129
        a['status'] = ('AUS: kein Speicher unter seiner Obergrenze (%s)%s' % ('; '.join(str(g_.get('grund')) for g_ in d.get('grenze') or []), (' . ' + um_['text']) if um_ is not None else ''))[:200]
    else:
        fz, ft = z4_pv_faktor(E); roh = out.get('pv_roh_q') or R['pv']; bed = akw * d.get('min_anteil', 1.0) * DT_H   # WP_STUFENLOS_V1 (V163): es genuegt die kleinste Leistung
        ok_ = [min(R['pv'][k], roh[k] * fz) - R['haushalt'][k] - R['auto'][k] - R['akku_ein'][k] >= bed - 1e-9 for k in range(n_)]
        ok_ = [x_ and fm_[k_] for k_, x_ in enumerate(ok_)]   # URLAUB_DIREKT_V1 (V130): je Viertel die dann geltende Obergrenze
        ru_ = wp_ruhe(E, d.get('ruhe'), out['q'])   # RUHE_V1 (V167): in der Ruhezeit keine Anhebung
        if ru_: ok_ = [x_ and not r_ for x_, r_ in zip(ok_, ru_)]
        lf = _direkt_laeufe(ok_, d['min_lauf_viertel'], d['min_pause_viertel'], vor_, an_)
        for s_, l_ in lf:
            for k_ in range(s_, s_ + l_):
                fr[k_] = 1
        a['laeufe'] = [[iso(out['q'][s_]), l_] for s_, l_ in lf]; a['kwh'] = round(sum(fr) * bed, 2)
        el_ = [0.0] * n_   # WP_STUFENLOS_V1 (V163): was die Anhebung je Viertel nimmt (kWh)
        oh_ = R.get('ohm') or [0.0] * n_; hs_ = list(oh_)   # HEIZSTAB_WEICHT_V1 (V130): WP vor Heizstab -- im Viertel mit Anhebung bekommt der Heizstab nur den Rest
        for k_ in range(n_):
            if fr[k_]:
                ue_ = min(R['pv'][k_], roh[k_] * fz) - R['haushalt'][k_] - R['auto'][k_] - R['akku_ein'][k_]
                el_[k_] = min(akw * DT_H, max(bed, ue_)); hs_[k_] = min(oh_[k_], max(0.0, ue_ - el_[k_]))
        if d.get('min_anteil', 1.0) < 1.0: a['kwh'] = round(sum(el_), 2); a['leistung_w'] = [int(round(x_ / DT_H * 1000.0)) for x_ in el_]; a['grenzen_w'] = [int(round(bed / DT_H * 1000.0)), int(round(akw * 1000.0))]
        a['heizstab_kwh'] = hs_; a['heizstab_weicht_kwh'] = round(sum(oh_) - sum(hs_), 2)
        a['status'] = ('OK: %d Viertel in %d Laeufen, %.1f kWh (vorsichtige PV: %s)' % (sum(fr), len(lf), a['kwh'], ft)
                       + (' . Heizstab weicht %.1f kWh' % a['heizstab_weicht_kwh'] if a['heizstab_weicht_kwh'] > 0 else '') + ((' . ' + um_['text']) if um_ is not None else ''))[:200]   # HEIZSTAB_WEICHT_V1, URLAUB_DIREKT_V1
    out['anhebung'] = a
    return a


def anhebung_attr(out):
    """DIREKT_PAAR_V1 (E6): das eigene Attribut wp_anhebung (klein): Status, Viertel, kWh je Tag, die ersten Laeufe. Nie in Last oder Bilanz."""
    a = out['anhebung']; tage = {}
    for k_, x_ in enumerate(a['viertel']):
        if x_:
            t_ = out['q'][k_].strftime('%Y-%m-%d'); tage[t_] = round(tage.get(t_, 0.0) + (a['leistung_w'][k_] * DT_H / 1000.0 if a.get('leistung_w') else a['kwh'] / max(1, sum(a['viertel']))), 2)
    r_ = {'status': a['status'], 'viertel': sum(a['viertel']), 'kwh': a['kwh'], 'tage': tage, 'laeufe': a['laeufe'][:6]}
    if a.get('zuletzt'): r_['zuletzt'] = a['zuletzt']   # ANHEBUNG_BLEIBT_V1: der naechste Plan liest es
    if a.get('heizstab_weicht_kwh'):   # HEIZSTAB_WEICHT_V1 (V130): was der Heizstab der Anhebung abgibt (nur, wenn er abgibt)
        r_['heizstab_weicht_kwh'] = a['heizstab_weicht_kwh']
    return r_
