# vt_05_geraete -- Teil des Verteilers v64 (TEILER_V1, UMBAU_PLAN S5). Laeuft im Namensraum von ~/verteiler.py (exec in dessen globals),
# in der Reihenfolge der Liste _VT_TEILE dort. Nicht einzeln importieren; Schalter stehen in ~/verteiler.py.

# ---------------- Anmeldung (V3, ANMELDUNG_V1): Startfenster je Geraet ----------------
# Was sie beantwortet: "wann soll ich die Waschmaschine anwerfen?" -- aus DEMSELBEN Plan, der WP und
# Akku plant. Sie STELLT NICHTS (kein Plug, kein Helfer): sie empfiehlt, mit Grund im Klartext.
# Sie ersetzt den EMHASS-Adapter (emhass_recon: intent_holen/deferrables/start_text -- Div. 239).
# VERTRAG UNVERAENDERT: sensor.geraete_angemeldet, Attribut plan = {Geraet: {von, bis}} in
#   Unix-Sekunden (GEMESSEN an emhass_recon.fenster_indizes Z846 'int(von)', nicht geraten).
# NEU gegenueber EMHASS: gerechnet wird im VIERTEL, nicht in der Stunde -- die Profile tragen das
#   Raster '15' (gemessen in verbraucher_profile.json), der Plan ohnehin (Div. 216).
# JEDES Geraet bekommt eine Empfehlung, auch ohne Anmeldung (Fenster = die naechsten GER_FENSTER_H
#   Stunden); die Anmeldung SCHRAENKT nur ein. Grund: eine Empfehlung, die man erst anfordern muss,
#   wird nicht benutzt -- die Anmeldung steht seit Juli und ist nie benutzt worden (Betreiber, 22.09.).
# DER PLAN BLEIBT UNBERUEHRT: die Geraete gehen NICHT in den Wasserfall. Sie stecken heute in der
#   Grundlast-Prognose (MASTER Par. 4.11: nur Auto, WP, Bad-HK, Ohmpilot sind draussen) -- eine
#   zweite Buchung waere Doppelzaehlung. Dies ist eine nachgelagerte Auswertung wie der
#   Abweichungszaehler; ein Fehler darin kann den Plan nicht kippen.
INTENT_SENSOR = ent('geraete.angemeldet')
PROFIL_PFAD = os.path.join(HOME, 'verbraucher_profile.json')
GER_RASTER = '15'         # Viertel -- dasselbe Raster wie der Plan
GER_MAX = 8               # mehr angemeldete Geraete als das = Ausfall (Schutz vor einem entgleisten Attribut)
GER_FENSTER_H = 24        # ohne Anmeldung: Empfehlung fuer die naechsten 24 h
GER_K_ZYK_EUR = 0.03      # EUR/kWh Akku-Zyklus (VERTEILER_SPEZIFIKATION Par. 1, gesetzt, ungemessen)
GER_ZYK_CODE = 0.03       # ZELLART_V1: P['opt_zyklus_eur_kwh'] ohne Zellart (vt_01)
GER_MIN_GEWINN_EUR = 0.05  # darunter wird NICHT zum Warten geraten: 15 h spaeter fuer 0,3 ct ist eine
                           # rechnerisch richtige und praktisch falsche Empfehlung (Regel C). Gesetzt,
                           # nicht gemessen -- Rueckweg ist diese eine Zeile.
WT = ('Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So')
GER_NETZFREI_KWH = 0.05   # V24: bis hierhin zaehlt ein Start als netzfrei (~1,5 ct; Rauschen der Prognose). Gesetzt, Rueckweg eine Zeile.
GER_HEIL_KWH = 0.1        # V24: so viel Akku-Defizit darf am Horizontende offen sein (sonst: nachgeladen ist unbewiesen)
GER_ATTR_MAX_B = 15500    # V24: sensor.verteiler-Attribute darueber -> die langen grund-Texte der Geraete fallen weg (Recorder-Grenze 16384 B)
ATTR_WEG = ('z4b', 'pv_h', 'soc_h', 'unten_h', 'last_live', 'deckel_grund', 'holz_grenze', 'deckel_morgen', 'wp_peak',
            'platz_quelle', 'solar_plan_quelle', 'satt_quelle', 'pv_faktor', 'deckel_pv', 'wp_pth_max', 'einspeisung_quelle',
            'waermeplan_stand')   # ATTR_BUDGET_V1: Leser-Probe LESER_ATTR_V1 10.10. 22:17 -- kein Leser in /config (9 Dateien) und
                                  # in ~/*.py (10 Dateien); groesste zuerst. Nie hierher: status, z4b_viertel, auto_frei, delta2, wp_freigabe*
ATTR_RECORDER_B = 16384   # ATTR_BUDGET_V1: darueber speichert der Recorder die Attribute nicht (HA MAX_STATE_ATTRS_BYTES)
ATTR_NOTIZ_B = 190        # ATTR_BUDGET_V1: Platz fuer attr_gekuerzt selbst (Schluessel + 160 Zeichen), damit das Ergebnis unter der Grenze bleibt
GER_NUR_DATEI = ('grund', 'netzfrei_text', 'aus_pv_kwh', 'aus_akku_kwh', 'aus_netz_kwh', 'deckung_pct', 'programm', 'ende',
                 'gemeinsam_rang')   # V25/V26: je Geraet nur in Plan-Datei und Terminal, nicht nach HA (Recorder-Grenze; ohne Leser in HA)
GER_ANTWORTEN = ('bis ', 'ab ', 'gebucht ')  # V25: kurz-Praefixe einer normalen Antwort (dazu der Haken und 'Netz')
# ATTR_SCHLANK_V1 (23.10.2026, Div. 303, Nacht-Audit): nach HA nur, was dort einen Leser hat. sensor.verteiler lag vor dem Ventil bei
#   17,3-17,5 kB (Plaene 22.10. 21:06-22:21), das Ventil warf je Lauf 9-11 Schluessel ab (z4b, deckel_grund, deckel_morgen, wp_peak, last_live
#   ...) -- die fehlten damit in HA und in Influx (deckel_grund: Abnahme V73). Ohne Leser in HA (Leser-Probe 23.10. ueber /config: Pakete,
#   automations, scripts, .storage/lovelace*, und ~: *.py, dash2, werkzeug; Gegenprobe wp_freigabe_naechste_ab gefunden): die Plan-Reihen
#   HA_OHNE (die Plan-Datei behaelt alle; der Influx-Bucket prognose alle ausser unten -- unten_h warf das Ventil seit 10.10. ohnehin je
#   Lauf ab) und je Geraet GER_NUR_SCHLANK (Plan-Datei und Terminal).
#   Gelesen werden in HA: zeiten_h, puffer_h, wp_th_h, holz_h (Puffer-Karte, Reicht-Kachel, holz.yaml) und je Geraet kurz, laeuft, angemeldet,
#   start, netzfrei_ab/_bis, guenstig_von/_bis (Geraete-Popup). Der Plan und die Plan-Datei aendern sich nicht.
#   Rueckweg: sed -i 's/^ATTR_SCHLANK = True/ATTR_SCHLANK = False/' ~/verteiler_teile/v141/vt_05_geraete.py (wieder alles nach HA, das Ventil wie V75)
ATTR_SCHLANK = True
HA_OHNE = ('soc_h', 'haushalt_h', 'akku_aus_h', 'unten_h', 'pv_h', 'akku_ein_h', 'export_h', 'netz_h', 'ohm_h', 'wp_el_h')
GER_NUR_SCHLANK = ('dauer_min', 'energie_kwh', 'kosten_eur', 'kosten_frueheste_eur', 'ersparnis_eur', 'netz_jetzt_kwh', 'jetzt_pv_kwh',
                   'jetzt_akku_kwh', 'faellig', 'profil', 'spanne_kwh')
GER_ZUSAMMEN_MAX = 6      # V25: hoechstens so viele Alltagsgeraete in der Kombinationspruefung (2^6 - 1 = 63 Laeufe)
FREI_MAX_KWH = 30.0       # V25: bis hierhin sucht frei_kwh; geht selbst das, heisst es frei_mehr
SONNE_MIN_KWH = 0.02      # V25: ein Viertel ab so viel PV-Ueberschuss zaehlt fuer sonne_bis (80 W)
SAUNA_ABEND_START = (18, 0)   # V25, Betreiber 27.09.: "fast immer aufm abend" -- gesetzt, Rueckweg eine Zeile
SAUNA_ABEND_SPAET = 21    # V25: heute nach dem Abendstart gilt 'jetzt' als Start, ab dieser Stunde nicht mehr
SAUNA_MAX_MIN = 240       # V25: bis zu dieser Dauer skaliert die Abendpruefung (Aufheizen + Halten)
SAUNA_TAGE = 3            # V25: heute, morgen, uebermorgen -- soweit der Plan reicht
# V26 HAUSHALT_V1 -- erwartete Geraete (Reserve); die Zahlen gesetzt, Rueckweg je eine Zeile
HAUS_MAX_ALTER_H = 50.0       # parameter.json (Kern, taeglich 09:25) aelter -> AUSFALL, Plan ohne Erwartung (wie V25)
HAUS_SCHWELLE = 0.10          # ein Tag mit >= 10 % fuer einen Einsatz steht im Plan (zu wenig 36-55 ct/kWh, zu viel ~1,5 ct)
HAUS_KERN_SIGMA = 0.35        # Glaettung der Abstaende (lognormale Kerne) = Streuung der Startwerte im Kern
HAUS_RATE_MAX = 24.0          # hoechstens ein Einsatz je Stunde (Deckel der Rate, je Tag)
HAUS_LIVE_H = 30              # so weit liest der Verteiler die Plug-Historie (der Lerner laeuft 03:17, der Kern 09:25)
HAUS_AN_W = 20.0              # = profil_lerner: Minute > 20 W ist aktiv
HAUS_LUECKE_MIN = 20          # = profil_lerner: Pausen bis 20 min gehoeren zum Lauf
HAUS_MIN_LAUF_MIN = 10        # = profil_lerner
HAUS_MAX_LAUF_MIN = 480       # = profil_lerner (laenger ist Standby)
HAUS_MIN_KWH = 0.05           # = profil_lerner
HAUS_EREIGNIS_H = 12.0        # = Kern: Laeufe binnen 12 h sind ein Einsatz (zweite Ladung)
HAUS_SKALA_MAX = 3.0          # kWh je Einsatz (Kern) hoechstens 3 x das Profil
SAUNA_DACH_MIN_KWH = 1.0      # 'vom Dach' ab so viel direktem PV-Anteil am typischen Lauf (spuerbar)
SAUNA_DACH_AB_H = 10          # frueheste Startzeit, die 'vom Dach' prueft
SAUNA_UEBLICH_FALLBACK = (18, 0)   # ohne Kern: die feste Zeit von V25
GER_BAND_EUR = 0.05           # Zeitfenster: Starts hoechstens so viel teurer als der billigste (= GER_MIN_GEWINN_EUR)
                              # platz fuer mehr akku machen"); False = nur Haushaltsreihe, Tier 2 und Z4 sehen sie
HAUS_PV_FENSTER_KWH = 0.05    # ein Viertel mit mehr PV (200 W) gehoert zum PV-Fenster eines Tages


def ger_zeit(t, jetzt):
    """Zeitpunkt fuer die Anzeige: heute nur die Uhrzeit, morgen mit Wort, sonst deutsches Kuerzel.
    NICHT strftime('%a') -- das haengt an der Locale der Maschine und schrieb 'Tue' auf die Front."""
    d = (t.date() - jetzt.date()).days
    if d == 0: return t.strftime('%H:%M')
    if d == 1: return 'morgen ' + t.strftime('%H:%M')
    return WT[t.weekday()] + t.strftime(' %H:%M')


def intent_holen(ha):
    """Anmeldung aus HA lesen. -> (dict, status). Wirft NIE; fail-safe = keine Einschraenkung."""
    try:
        st = ha.state(INTENT_SENSOR)
    except Exception as e:
        if vorlage_fehlt(INTENT_SENSOR, e):   # OHNE_VORLAGE_V126: erklaert fehlend (ohne_vorlage UND HTTP 404) -- keine Anmeldungen, kein AUSFALL
            return {}, 'OK: ohne Vorlage -- keine Anmeldungen (der Standort hat keine)'
        return None, 'AUSFALL: %s' % e
    roh = (st.get('attributes') or {}).get('plan')
    if roh is None:
        return None, 'AUSFALL: Attribut plan fehlt an %s' % INTENT_SENSOR
    if isinstance(roh, str):
        t = roh.strip()
        if t in ('', '{}', 'None'):
            roh = {}
        else:
            import ast as _ast
            try:
                roh = _ast.literal_eval(t)
            except Exception as e:
                return None, 'AUSFALL: plan unlesbar (%s)' % e
    if not isinstance(roh, dict):
        return None, 'AUSFALL: plan ist %s, kein dict' % type(roh).__name__
    if len(roh) > GER_MAX:
        return None, 'AUSFALL: %d Geraete angemeldet, hoechstens %d' % (len(roh), GER_MAX)
    return roh, ('OK: nichts angemeldet' if not roh else 'OK: %s' % ', '.join(sorted(roh)))


def profil_lesen(pfad=PROFIL_PFAD):
    """-> {Geraet: {programm, kwh[], viertel, dauer_min, energie_kwh, energie_gemessen_kwh}}.
    Je Geraet das Programm mit den meisten Messungen (man waescht nicht zwei gleichzeitig).
    Das Viertelraster ist Pflicht -- fehlt es, traegt das Geraet 'fehler' und wird nicht geplant:
    ein stiller Rueckfall auf die Stunde waere eine zweite Wahrheit ueber dasselbe Raster."""
    if pfad == PROFIL_PFAD and not os.path.exists(pfad) and ohne_vorlage_eids():   # REGLER_OHNE_HELFER_V1 (V156): die gemessene Datei gibt es nur am Referenzstandort -- hier zaehlen die gelernten Profile (profile_mischen)
        return {}
    db = json.load(open(pfad))
    out = {}
    for g, v in sorted((db.get('geraete') or {}).items()):
        progs = v.get('programme') or {}
        if not progs:
            out[g] = {'fehler': 'kein Programm im Profil'}
            continue
        pname, p = sorted(progs.items(), key=lambda kv: (-int(kv[1].get('n_messungen') or 0), kv[0]))[0]
        seq = (p.get('profil_W') or {}).get(GER_RASTER)
        if not seq:
            out[g] = {'fehler': 'kein Profil im %s-min-Raster' % GER_RASTER}
            continue
        w = [float(x) for x in seq]
        dauer = float(p.get('dauer_min') or (len(w) * 15.0))
        # Der LETZTE Eimer deckt nur den Rest des Viertels und ist dessen MITTLERE Leistung; als
        # volles Viertel gezaehlt ueberschaetzt er die Energie (dieselbe Falle wie SAUNA_ENERGIE_V1
        # im 60er Raster, emhass_recon Z113: Sauna 7,84 statt 5,63 kWh).
        frac = (dauer - 15.0 * (len(w) - 1)) / 15.0
        if frac <= 0.0 or frac > 1.0:
            frac = 1.0
        kwh = [x * DT_H / 1000.0 for x in w]
        kwh[-1] = kwh[-1] * frac
        out[g] = {'programm': pname, 'dauer_min': round(dauer, 1), 'viertel': len(kwh),
                  'kwh': [round(x, 5) for x in kwh], 'energie_kwh': round(sum(kwh), 3),
                  'energie_gemessen_kwh': p.get('energie_kwh'), 'n_messungen': p.get('n_messungen', 0)}
    return out


def ger_fenster_idx(f, q, jetzt):
    """Anmeldefenster (Unix-Sekunden) -> (s, e) im Viertelraster, 0-basiert, Ende EXKLUSIV.
    Ohne Fenster: jetzt .. +GER_FENSTER_H. Geklemmt auf den Horizont."""
    n = len(q)
    grenze = min(n, int(GER_FENSTER_H * 4))
    if not f:
        return 0, grenze
    von, bis = f.get('von'), f.get('bis')
    if von is None or bis is None:
        return 0, grenze
    t0 = q[0].timestamp()
    s = int((float(von) - t0) // 900)
    e = int((float(bis) - t0) // 900)
    return max(0, min(n, s)), max(0, min(n, e))


def ger_kosten(out, i0, kwh, eta, floor_kwh, budget0, spur=None):
    """Kosten eines Laufs ab Viertel i0 und woher der Strom kaeme. -> (eur, pv, akku, netz).
    Rangfolge wie im Wasserfall: 1 Ueberschuss (kostet die entgangene Einspeisung) 2 Akku ueber dem
    Floor, solange der Plan in diesem Viertel KEIN Netz zieht (kostet Einspeisung/eta + Zyklus)
    3 Netz zum Viertelpreis. Der Akku hat ein Budget -- sonst rechnet die Empfehlung mit Energie,
    die nicht da ist. AKKU_NACHKAUF_V1 (Paket 52): was der Lauf dem Akku nimmt und das Haus deshalb spaeter
    aus dem Netz holt (ger_netz_sim), kostet den Preis dieser spaeteren Viertel, nicht die Einspeisung; am
    Ende der Reihe noch offen: den mittleren Preis (wie ein_eur, vt_07); nie mehr als gleich Netzstrom."""
    R = out['R']; preis = out['preis']
    pv = akku = netz = 0.0; eur = 0.0; gleich = 0.0; budget = max(0.0, budget0)
    akku_satz = P['einspeisung_eur'] / max(0.5, eta) + GER_K_ZYK_EUR * P.get('opt_zyklus_eur_kwh', GER_ZYK_CODE) / GER_ZYK_CODE   # ZELLART_V1: im selben Verhaeltnis wie im Plan
    for j, e in enumerate(kwh):
        i = i0 + j
        r = float(e)
        x = min(r, max(0.0, R['export'][i]))
        if x > 0:
            pv += x; eur += einsp_entgang(out.get('einsp'), i, R['export'][i], x); r -= x   # EINSPEISE_WERT_V1
        if r > 1e-9 and netz_haus(R, i) <= 1e-9 and budget > 1e-9:
            y = min(r, budget)
            akku += y; budget -= y; eur += y * akku_satz; gleich += y * preis[i]; r -= y
        if r > 1e-9:
            netz += r; eur += r * preis[i] / 100.0
        if spur is not None:
            # V4: dieselbe Rechnung liefert die Aufteilung je Viertel -- EINE Stelle fuer die Regel,
            # keine zweite Kopie, die beim Abziehen auseinanderlaufen koennte. (i, aus_pv, aus_akku, aus_netz)
            rn = r if r > 1e-9 else 0.0
            spur.append((i, x, max(0.0, float(e) - x - rn), rn))
    if akku > 1e-9:   # AKKU_NACHKAUF_V1
        nach = []; s_, rest_, _, _ = ger_netz_sim(R, i0, kwh, eta, floor_kwh, nach)
        mittel = sum(preis) / len(preis); gleich /= akku
        spaeter = min(akku, max(0.0, s_ - netz)); offen = min(akku - spaeter, max(0.0, rest_))
        if spaeter > 1e-9:
            teuer = sum(k_ * (preis[j] if j < len(preis) else mittel) for j, k_ in nach) / sum(k_ for _, k_ in nach)
            eur += spaeter * (min(teuer, gleich) / 100.0 - akku_satz)
        if offen > 1e-9:
            eur += offen * max(0.0, min(mittel, gleich) / 100.0 - akku_satz)
    return eur, pv, akku, netz


def ger_netz_sim(R, i0, kwh, eta, floor_kwh, spur=None):
    """V24 GERAETE_NETZFREI_V1: zusaetzlicher Netzbezug ueber den GANZEN Horizont, wenn das Profil kwh ab Viertel i0 laeuft.
    Je Viertel j: 1 PV-Ueberschuss (Export + Heizstab -- der Gen24 laedt den Akku vor dem Heizstab) deckt den Lauf, 2 der Rest
    kommt aus dem Akku (Defizit D gegen den Plan), 3 uebriger Ueberschuss laedt D nach (x eta), 4 faellt der Akku mit D unter die
    Haushalts-Untergrenze, wird die Luecke Netz. -> (netz_kwh, defizit_ende_kwh, aus_pv_kwh, aus_akku_kwh). Wirft nicht bei
    kurzen Reihen: gerechnet wird bis zum Ende der Reihe. V104 EINSCHALTEN_V1: spur (Liste) bekommt je Netz-Viertel (j, kWh) --
    dieselbe Rechnung, die Euro je Lauf rechnet daraus mit dem Viertelpreis (eine Stelle fuer die Regel)."""
    ex, sc = R['export'], R['soc']
    oh = R.get('ohm') or [0.0] * len(ex)
    n = len(ex); D = 0.0; netz = 0.0; pv = 0.0; ak = 0.0; nk = len(kwh)
    for j in range(i0, n):
        last = float(kwh[j - i0]) if j - i0 < nk else 0.0
        frei = max(0.0, ex[j]) + max(0.0, oh[j])
        x = min(last, frei); pv += x; frei -= x; r = last - x
        if r > 1e-12:
            D += r; ak += r
        if D > 1e-12 and frei > 1e-12:
            D -= min(D, frei * eta)
        luft = max(0.0, sc[j] - floor_kwh)
        if D > luft + 1e-12:
            s_ = D - luft; netz += s_; ak -= min(ak, s_); D = luft
            if spur is not None:
                spur.append((j, s_))
        if j - i0 >= nk and D <= 1e-9:
            break
    return netz, D, pv, ak


def ger_netzfrei_felder(d, out, kwh, s, e, eta, floor_kwh, q, jetzt, angemeldet=False, g=None):
    """V24: kurz / netzfrei_text / netzfrei_ab / netzfrei_bis / netz_jetzt_kwh je Geraet ins Ergebnis d. g: das Geraet, wenn es nur zu bestimmten Zeiten
    laufen darf (KLEINES_53_V1: 'netzfrei ab' nannte sonst eine gesperrte Zeit); 'jetzt' bleibt das erste Viertel des Fensters. Wirft nie."""
    try:
        R = out['R']; nk = len(kwh); ende = e - nk
        if ende < s:
            d['kurz'] = 'Fenster zu kurz'
            return d
        erg = []
        J = list(range(s, ende + 1))
        darf = J if g is None else _gt_fenster_wahl(g, J, q, nk)
        for i0 in ([] if s in darf else [s]) + darf:
            nz, rest, pv, ak = ger_netz_sim(R, i0, kwh, eta, floor_kwh)
            erg.append((i0, nz, rest, pv, ak, ger_ist_netzfrei(nz, rest)))   # V25: ein Kriterium
        d['netz_jetzt_kwh'] = round(erg[0][1] + (erg[0][2] if erg[0][2] > GER_HEIL_KWH else 0.0), 2)
        if s == 0:   # V25: woher der Strom kaeme, wenn jetzt gestartet -- Zahlen fuer die Anzeige statt Text
            d['jetzt_pv_kwh'] = round(erg[0][3], 1); d['jetzt_akku_kwh'] = round(erg[0][4], 1)
        if s not in darf:   # jetzt gesperrt: zaehlt nur fuer die Zahlen zu 'jetzt'
            jetzt_nicht = True; erg.pop(0)
        else:
            jetzt_nicht = False
        h = max(1, int(round((ende - s + nk) * 15 / 60.0)))
        wo = 'im Anmeldefenster' if angemeldet else 'in den naechsten %d h' % h
        erst = next((k for k, x in enumerate(erg) if x[5]), None)
        if erst is None:
            k = min(range(len(erg)), key=lambda k_: (round(erg[k_][1] + max(0.0, erg[k_][2]), 3), k_))
            i0, nz, rest, pv, ak, _ = erg[k]
            d.update({'kurz': 'Netz', 'netzfrei_ab': None, 'netzfrei_bis': None})
            d['netzfrei_text'] = 'nicht netzfrei %s -- am wenigsten Netz ab %s (%.1f kWh%s)' % (
                wo, ger_zeit(q[i0], jetzt), nz, ', Akku bleibt %.1f kWh tiefer' % rest if rest > GER_HEIL_KWH else '')
            return d
        letzt = erst
        while letzt + 1 < len(erg) and erg[letzt + 1][5] and erg[letzt + 1][0] == erg[letzt][0] + 1:
            letzt += 1
        i_a, i_b = erg[erst][0], erg[letzt][0]
        _, nz, rest, pv, ak, _ = erg[erst]
        d.update({'netzfrei_ab': iso(q[i_a]), 'netzfrei_bis': iso(q[i_b])})
        woher = '%.1f kWh aus PV%s' % (pv, ', %.1f aus dem Akku, wird nachgeladen' % ak if ak > 0.05 else '')
        if erst == 0 and not jetzt_nicht and letzt == len(erg) - 1:
            d['kurz'] = '\u2713'
            d['netzfrei_text'] = 'netzfrei jederzeit %s -- jetzt %s' % (wo, woher)
        elif erst == 0 and not jetzt_nicht:
            d['kurz'] = 'bis ' + ger_zeit(q[i_b], jetzt)
            d['netzfrei_text'] = 'jetzt netzfrei (%s) -- letzter Start %s' % (woher, ger_zeit(q[i_b], jetzt))
        else:
            d['kurz'] = 'ab ' + ger_zeit(q[i_a], jetzt)
            d['netzfrei_text'] = 'netzfrei ab %s (%s), Start bis %s -- %s' % (
                ger_zeit(q[i_a], jetzt), woher, ger_zeit(q[i_b], jetzt), 'vorher nicht erlaubt' if jetzt_nicht and erst == 0 else 'jetzt %.1f kWh Netz' % d['netz_jetzt_kwh'])
    except Exception as x:
        d['kurz'] = 'Fehler'
        d['netzfrei_text'] = ('FEHLER netzfrei: %s' % x)[:120]
    return d


def attr_bytes(a):
    """V34 ATTR_RECORDER_V1 (Div. 287): Groesse wie der Recorder sie speichert -- kompaktes JSON in UTF-8 (gemessen 30.09. 20:51:
    shared_attrs von sensor.verteiler 14.409 B; json.dumps mit Leerzeichen und ASCII-Escapes zaehlte 16.053)."""
    return len(json.dumps(a, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))

def attr_kompakt(a):
    """ATTR_BUDGET_V1: die Plan-Reihen (Schluessel *_h, Listen) mit 2 Nachkommastellen, ganze Werte als int (0 statt 0.0). Neue
    Listen, a bleibt unberuehrt (die Plan-Datei behaelt die volle Genauigkeit). Wirft nie."""
    try:
        def r2(x):
            if isinstance(x, float) and math.isfinite(x):
                y = round(x, 2)
                return int(y) if y == int(y) else y
            return x
        b = dict(a)
        for k, v in a.items():
            if k.endswith('_h') and isinstance(v, list):
                b[k] = [r2(x) for x in v]
        return b
    except Exception:
        return dict(a) if isinstance(a, dict) else a


# GER_STATUS_ERSATZ_V1 (V130, 16.11.2026, Buendel e0412a): geraete_status ist hoechstens 200 Zeichen (Attribut von sensor.verteiler, der Waechter liest
# das Pruefpraefix vorn). Seit VORLAGE_FREI/FEHLT_STANDORT (OHNE_VORLAGE_V126) traegt er den Ersatz-Hinweis GER_ERSATZ_TEXT gleich hinter 'OK: n Geraete,
# ...'; jedes Kuerzen danach ([:200] beim Anhaengen der Profil-Herkunft, beim Voranstellen einer Buchungs- oder Haushalt-Meldung, Lage/Sterne FEHLER,
# Recorder-Grenze) konnte ihn mitten durchschneiden oder ganz abschneiden. ger_status_kurz() kuerzt wie [:200], laesst den Ersatz-Hinweis aber ganz: der
# Text davor bleibt (Pruefpraefix), gekuerzt wird dahinter; ist schon der Text davor zu lang, steht der Hinweis am Ende. Ohne Hinweis = [:200] (Referenzstandort
# zeichengleich). Kein neues Attribut, die Laenge bleibt 200.
GER_ERSATZ_TEXT = ' . ohne Vorlage: keine Anmeldungen'   # GER_STATUS_ERSATZ_V1 (V130): derselbe Text, den geraete() anhaengt (OHNE_VORLAGE_V126)


def ger_status_kurz(s, n=200):
    """GER_STATUS_ERSATZ_V1 (V130): s auf n Zeichen wie s[:n]; traegt s den Ersatz-Hinweis GER_ERSATZ_TEXT, bleibt er ganz (und das Pruefpraefix vorn)."""
    s = str(s)
    if len(s) <= n or GER_ERSATZ_TEXT not in s:
        return s[:n]
    i = s.index(GER_ERSATZ_TEXT); r = s[:i] + s[i + len(GER_ERSATZ_TEXT):]; m = n - len(GER_ERSATZ_TEXT)
    return (r[:i] + GER_ERSATZ_TEXT + r[i:m]) if i <= m else (r[:m] + GER_ERSATZ_TEXT)


def ger_attr_grenze(a, grenze=None):
    """V24: bleibt sensor.verteiler unter der Recorder-Grenze? Sonst fallen zuerst die langen grund-Texte der Geraete weg
    (kurz und netzfrei_text bleiben), der Status sagt es. -> Bytes vorher. Wirft nie.
    ATTR_BUDGET_V1: unter der Grenze aendert sich nichts; darueber erst die grund-Texte, dann der Reihe nach ATTR_WEG, bis es passt;
    was wegfiel, steht in attr_gekuerzt. Bleibt es ueber der Recorder-Grenze: FEHLER vorn im geraete_status."""
    if ATTR_BUDGET:
        try:
            n = attr_bytes(a); g = grenze or GER_ATTR_MAX_B
            if n <= g:
                return n
            weg = []
            if isinstance(a.get('geraete'), dict):
                neu = {k: ({x: y for x, y in v.items() if x != 'grund'} if isinstance(v, dict) else v) for k, v in a['geraete'].items()}
                if neu != a['geraete']:
                    a['geraete'] = neu; weg.append('geraete.grund')
            for k in ATTR_WEG:
                if attr_bytes(a) + ATTR_NOTIZ_B <= g:
                    break
                if k in a:
                    a.pop(k); weg.append(k)
            n2 = attr_bytes(a)
            a['attr_gekuerzt'] = ('%d B -> %d B: %s' % (n, n2, ', '.join(weg) or '-'))[:160]
            if attr_bytes(a) > ATTR_RECORDER_B:
                a['geraete_status'] = ger_status_kurz('FEHLER: Attribute %d B ueber der Recorder-Grenze %d . %s' % (attr_bytes(a), ATTR_RECORDER_B, a.get('geraete_status')))   # GER_STATUS_ERSATZ_V1
            return n
        except Exception:
            return -1
    try:
        n = attr_bytes(a)
        if n > (grenze or GER_ATTR_MAX_B) and isinstance(a.get('geraete'), dict):
            a['geraete'] = {k: ({x: y for x, y in v.items() if x != 'grund'} if isinstance(v, dict) else v) for k, v in a['geraete'].items()}
            a['geraete_status'] = ger_status_kurz('%s . Geraete-Texte gekuerzt (Attribute %d B)' % (a.get('geraete_status'), n))   # GER_STATUS_ERSATZ_V1
        return n
    except Exception:
        return -1


def ger_ist_netzfrei(nz, rest):
    """V25: EIN Kriterium fuer 'netzfrei' (die V24-Regel): zusaetzliches Netz <= GER_NETZFREI_KWH und das Akku-Defizit ist bis zum
    Horizontende bis auf GER_HEIL_KWH nachgeladen. Einzelgeraet, Kombination, frei_kwh und Sauna-Abend fragen alle hier."""
    return nz <= GER_NETZFREI_KWH and rest <= GER_HEIL_KWH


def ger_ha(a):
    """V25: die Attribute fuer HA -- wie a, aber je Geraet ohne die langen Texte GER_NUR_DATEI, sofern das Geraet eine normale
    Antwort traegt (kurz). Ein Geraet mit Fehler behaelt seinen Text, sonst stuende der Grund nirgends in HA. a bleibt, wie es
    ist (die Plan-Datei bekommt alles). Wirft nie."""
    try:
        g = a.get('geraete')
        if not isinstance(g, dict):
            return ger_ha_reihen(dict(a))   # ATTR_SCHLANK_V1: die Reihen auch ohne Geraete

        def normal(v):
            k = str(v.get('kurz') or '')
            return k in (chr(0x2713), 'Netz') or k.startswith(GER_ANTWORTEN)
        b = dict(a)
        nur = GER_NUR_DATEI + (GER_NUR_SCHLANK if ATTR_SCHLANK else ()) + FEST_NUR_DATEI   # ATTR_SCHLANK_V1 . FEST_ANZEIGE_V1
        b['geraete'] = {n: ({x: y for x, y in v.items() if x not in nur} if isinstance(v, dict) and normal(v) else v)
                        for n, v in g.items()}
        b.pop('geraete_text', None)   # V26: ohne Leser in HA (Terminal und Plan-Datei behalten ihn)
        return ger_ha_reihen(b)
    except Exception:
        return ger_ha_reihen(dict(a))


GEM_NACH_HA = ('status', 'grund', 'technik', 'seit', 'stand')   # GEMEINSAM_V1: was der Systemcheck in HA liest (h_rechenpaket); mehr verdraengte andere Felder aus sensor.verteiler (deckel_morgen, Fund des Packers 24.12.)


def ger_ha_reihen(b):
    """ATTR_SCHLANK_V1: die Plan-Reihen ohne Leser in HA aus den HA-Attributen (b ist schon eine Kopie). Wirft nie."""
    try:
        if ATTR_SCHLANK:
            for k in HA_OHNE:
                b.pop(k, None)
        b.pop('verbrauch_an', None)   # VORHABEN_V1: ebenso
        b.pop('puffer_bild', None)   # PUFFER_BILD_V1: nur in der Plan-Datei (Leser zeitstrahl.py)
        b.pop('hk_aus', None)   # HK_AUS_ZEIGEN_V1: nur in der Plan-Datei (Leser zeitstrahl.py), immer
        if isinstance(b.get('gemeinsam'), dict):
            w_ = b['gemeinsam'].get('waerme'); b['gemeinsam'] = {k: v for k, v in b['gemeinsam'].items() if k in GEM_NACH_HA and v is not None}
            if isinstance(w_, dict) and w_.get('status') == 'RUECKFALL': b['gemeinsam']['waerme'] = {k: v for k, v in w_.items() if k in GEM_NACH_HA and v is not None}   # WAERME_MELDEN_V1: nur wenn sie ausfaellt
          # GEMEINSAM_V1: das Warum je Akku liest nur die Seite (Plan-Datei)
    except Exception:
        pass
    return b


WOCHE_EID = ent('aus.verteiler_woche')   # V33: die Sauna-Woche als eigener Sensor (sensor.verteiler steht an der Recorder-Grenze)


def woche_ha(a):
    """V33 SAUNA_WOCHE_V1: trennt die Sauna-Woche aus den HA-Attributen -- sensor.verteiler lag schon vor V33 bei ~16,0 kB (Recorder
    16384 B), die Woche kaeme mit ~0,8 kB darueber. -> (a ohne geraete_lage.sauna.woche/woche_status, Attribute fuer WOCHE_EID mit
    demselben stand -- das Popup nimmt die Woche nur bei gleichem stand). V91 STERNE_V1: dazu sterne (aus a heraus in den Woche-
    Sensor, auch im Fehlerfall nie nach sensor.verteiler). a bleibt unberuehrt. Wirft nie."""
    try:
        sa = ((a.get('geraete_lage') or {}).get('sauna') or {})
        wo = {'version': VERSION, 'stand': a.get('stand'), 'woche': sa.get('woche') or [], 'woche_status': sa.get('woche_status'),
              'friendly_name': 'Sauna-Woche (Verteiler)', 'icon': 'mdi:calendar-week'}
        b = dict(a)
        if 'sterne' in b:   # STERNE_V1 (V91): die Sterne nur im Woche-Sensor (sensor.verteiler steht an der Recorder-Grenze)
            wo['sterne'] = b.pop('sterne')
        if 'weitblick' in b:   # WEITBLICK_V1 (V146): der Weitblick wie die Sterne nur im Woche-Sensor
            wo['weitblick'] = b.pop('weitblick')
        if 'woche' not in sa and 'woche_status' not in sa:
            return b, wo
        L = dict(b['geraete_lage']); s2 = dict(sa)
        s2.pop('woche', None); s2.pop('woche_status', None); L['sauna'] = s2; b['geraete_lage'] = L
        return b, wo
    except Exception as x:
        return ({k: v for k, v in a.items() if k not in ('sterne', 'weitblick')} if isinstance(a, dict) else a), {
            'version': VERSION, 'stand': a.get('stand') if isinstance(a, dict) else None, 'woche': [],
            'woche_status': ('FEHLER woche_ha: %s' % x)[:120], 'friendly_name': 'Sauna-Woche (Verteiler)', 'icon': 'mdi:calendar-week'}


def ger_kombi(kwh_je, namen):
    """V25: die Profile mehrerer Geraete, im selben Viertel gestartet, Viertel fuer Viertel addiert."""
    n = max(len(kwh_je[g]) for g in namen)
    return [sum(kwh_je[g][j] for g in namen if j < len(kwh_je[g])) for j in range(n)]


def ger_zusammen(R, kwh_je, eta, floor_kwh):
    """V25: welche Alltagsgeraete gehen JETZT ZUSAMMEN ohne Netz? Jede Teilmenge laeuft durch dieselbe Netzfrei-Rechnung wie ein
    einzelnes Geraet (ger_netz_sim ab dem laufenden Viertel, ger_ist_netzfrei). -> dict: alle (alle zugleich netzfrei), mit (die
    groesste netzfreie Kombination: meiste Geraete, dann meiste kWh, dann Name), mehr (eine andere gleich grosse geht auch), ohne
    (der Rest), kwh_mit, netz_alle_kwh (zusaetzliches Netz, wenn alle zugleich laufen; ein offenes Defizit zaehlt mit)."""
    namen = sorted(kwh_je)
    z = {'alle': False, 'mit': [], 'mehr': False, 'ohne': list(namen), 'kwh_mit': 0.0, 'netz_alle_kwh': 0.0}
    if not namen:
        return z
    if len(namen) > GER_ZUSAMMEN_MAX:
        raise RuntimeError('%d Alltagsgeraete, hoechstens %d in der Kombinationspruefung' % (len(namen), GER_ZUSAMMEN_MAX))
    gut = []
    for m in range(1, 2 ** len(namen)):
        teil = [g for k, g in enumerate(namen) if (m >> k) & 1]
        kw = ger_kombi(kwh_je, teil)
        nz, rest, _, _ = ger_netz_sim(R, 0, kw, eta, floor_kwh)
        if len(teil) == len(namen):
            z['netz_alle_kwh'] = round(nz + (rest if rest > GER_HEIL_KWH else 0.0), 2)
        if ger_ist_netzfrei(nz, rest):
            gut.append((len(teil), round(sum(kw), 4), tuple(teil)))
    if gut:
        best = max(gut)
        z['mit'] = list(best[2]); z['kwh_mit'] = round(best[1], 2)
        z['ohne'] = [g for g in namen if g not in best[2]]
        z['alle'] = best[0] == len(namen)
        z['mehr'] = any(x[0] == best[0] and x[2] != best[2] for x in gut)
    return z


def ger_frei(R, eta, floor_kwh, beweis_kwh=0.0):
    """V25: wie viel Strom geht JETZT noch ohne Netz? Die groesste Menge, die -- im laufenden Viertel entnommen -- die Netzfrei-
    Rechnung besteht (erst PV-Ueberschuss, dann der Akku bis zur Haushalts-Untergrenze, spaeterer Ueberschuss laedt nach). Das ist
    die vorsichtige Seite: ein Geraet, das ueber Stunden laeuft, nimmt spaeteren Ueberschuss direkt -- deshalb hebt eine
    nachweislich netzfreie Kombination (beweis_kwh) den Wert. -> (kWh, True wenn selbst FREI_MAX_KWH noch netzfrei ist)."""
    def geht(e):
        nz, rest, _, _ = ger_netz_sim(R, 0, [e], eta, floor_kwh)
        return ger_ist_netzfrei(nz, rest)
    if geht(FREI_MAX_KWH):
        return FREI_MAX_KWH, True
    lo, hi = 0.0, FREI_MAX_KWH
    for _ in range(40):
        mid = (lo + hi) / 2.0
        if geht(mid):
            lo = mid
        else:
            hi = mid
    return max(lo, beweis_kwh), False


def ger_sonne(R, q, jetzt):
    """V25: PV-Ueberschuss (Export + Heizstab) im Plan ab dem laufenden Viertel bis Mitternacht -- was heute sonst ins Netz oder in
    den Heizstab geht -- und das Ende des letzten Viertels mit mindestens SONNE_MIN_KWH. -> (kWh, iso oder None)."""
    ex = R['export']; oh = R.get('ohm') or [0.0] * len(ex)
    tag = jetzt.astimezone(TZ).date(); s = 0.0; bis = None
    for i, t in enumerate(q):
        if t.astimezone(TZ).date() != tag:
            break
        w = max(0.0, ex[i]) + max(0.0, oh[i])
        s += w
        if w >= SONNE_MIN_KWH:
            bis = t
    return round(s, 1), (iso(echt_plus(bis, 15)) if bis is not None else None)


def sauna_lauf(R, q, i0, heiz, halten_w, minuten, eta, floor_kwh):
    """V25: ein Saunalauf ab Viertel i0 ueber 'minuten' (Aufheizen minutengenau, danach Halten -- buchung_last wie SAUNA_A_V1)
    durch die Netzfrei-Rechnung. -> (netz_kwh, defizit_ende_kwh) oder None, wenn der Lauf ueber den Horizont hinausginge."""
    n = int(math.ceil(minuten / 15.0 - 1e-9))
    if i0 < 0 or i0 + n > len(q):
        return None
    ab = q[i0].timestamp()
    lst = buchung_last(heiz, halten_w, ab, ab + minuten * 60.0, q)
    kw = [lst.get(int(q[i].timestamp()), 0.0) for i in range(i0, i0 + n)]
    nz, rest, _, _ = ger_netz_sim(R, i0, kw, eta, floor_kwh)
    return nz, rest


def sauna_spaet(ueblich):
    """SAUNA_ZEIT_V1: bis zu dieser Stunde gilt heute 'jetzt' als Start -- abends SAUNA_ABEND_SPAET, bei einer Sauna am Vormittag ebenso drei Stunden danach. Rein."""
    return SAUNA_ABEND_SPAET if ueblich[0] >= 14 else ueblich[0] + SAUNA_ABEND_SPAET - SAUNA_ABEND_START[0]


def sauna_abende(R, q, jetzt, heiz, halten_w, typ_min, eta, floor_kwh, ueblich=SAUNA_UEBLICH_FALLBACK, dach_ab_h=SAUNA_DACH_AB_H):
    """V25/V26: je Abend im Horizont (heute, morgen, uebermorgen) ein Start zur ueblichen Zeit (V26: aus den erkannten Abenden,
    sauna_ueblich; ohne Kern 18:00 wie V25) -- heute danach: jetzt, bis SAUNA_ABEND_SPAET. -> Liste {t, ok (der typische Lauf
    ist netzfrei), netz_kwh, offen (kein Netz, aber das Defizit ist am Horizontende nicht nachgeladen), bis_h (die laengste
    Dauer in 15-min-Schritten ab 60 min bis SAUNA_MAX_MIN, die noch netzfrei ist), V26: dach_bis/dach_kwh (spaetester Start
    mit >= SAUNA_DACH_MIN_KWH direkt vom Dach) und best_um/best_kwh (der Start mit dem meisten; sauna_dach)}. Ein Abend,
    dessen typischer Lauf nicht mehr in den Horizont passt, fehlt -- und alle danach."""
    aus = []
    j = jetzt.astimezone(TZ)
    n_typ = int(math.ceil(typ_min / 15.0 - 1e-9))
    kw_typ = [buchung_last(heiz, halten_w, q[0].timestamp(), q[0].timestamp() + typ_min * 60.0, q).get(int(q[k].timestamp()), 0.0)
              for k in range(min(n_typ, len(q)))]
    hm = lambda i: q[i].astimezone(TZ).strftime('%H:%M') if i is not None else None
    for d in range(SAUNA_TAGE):
        tag = (j + dt.timedelta(days=d)).date()
        st = dt.datetime(tag.year, tag.month, tag.day, ueblich[0], ueblich[1], tzinfo=TZ)
        if st < q[0]:
            if d == 0 and q[0].astimezone(TZ).hour < sauna_spaet(ueblich):
                st = q[0]
            else:
                continue
        i0 = int(round((st - q[0]).total_seconds() / 900.0))
        typ = sauna_lauf(R, q, i0, heiz, halten_w, typ_min, eta, floor_kwh)
        if typ is None:
            break
        nz, rest = typ
        bis = 0
        for m in range(60, SAUNA_MAX_MIN + 1, 15):
            r_ = sauna_lauf(R, q, i0, heiz, halten_w, m, eta, floor_kwh)
            if r_ is None or not ger_ist_netzfrei(*r_):
                break
            bis = m
        db, dk, bb, bk = sauna_dach(R, q, tag, jetzt, kw_typ, eta, floor_kwh, dach_ab_h)
        aus.append({'t': iso(q[i0]), 'ok': ger_ist_netzfrei(nz, rest), 'netz_kwh': round(nz, 1),
                    'offen': nz <= GER_NETZFREI_KWH and rest > GER_HEIL_KWH, 'bis_h': round(bis / 60.0, 2),
                    'dach_bis': hm(db), 'dach_kwh': dk, 'best_um': hm(bb), 'best_kwh': bk})
    return aus

SAUNA_WOCHE_TAGE = 7     # V33 SAUNA_WOCHE_V1: heute + 6 Tage (soweit die PV-Prognose reicht)


def woche_reihe(R, q, kap, soc_start, eta, floor_kwh, tage, profil, p_max_kwh, e_max_kwh, oben_kwh=None):
    """V33 SAUNA_WOCHE_V1: R (export, soc, ohm) und q ueber das Plan-Ende hinaus, je Viertel bis Mitternacht des letzten Tages in
    tage ({'JJJJ-MM-TT': [24 x kW PV]}). Haushalt = Lastprofil (profil {'werktag'|'wochenende': [24 x kW]}); Ueberschuss laedt den
    Akku bis oben_kwh (AKKU_LADEGRENZE_V1, sonst kap, 100 %; x eta, hoechstens p_max_kwh je Viertel), der Rest ist Export; ein Defizit nimmt der Akku bis floor_kwh
    (hoechstens e_max_kwh), der Rest waere Netz. Keine WP, kein Heizstab. Der Plan-Teil bleibt unveraendert. Rein.
    -> (R-dict mit export/soc/ohm, q-Liste)."""
    ex = list(R['export']); sc = list(R['soc']); oh = list(R.get('ohm') or [0.0] * len(ex)); qw = list(q)
    soc = float(soc_start)
    t_utc = q[-1].astimezone(dt.timezone.utc)
    k = 1
    while k <= SAUNA_WOCHE_TAGE * 96:
        t = (t_utc + dt.timedelta(minutes=15 * k)).astimezone(TZ)
        pv_t = tage.get(t.strftime('%Y-%m-%d'))
        if not pv_t:
            break
        pv = float(pv_t[t.hour]) * DT_H
        ld = float(profil['wochenende' if t.weekday() >= 5 else 'werktag'][t.hour]) * DT_H
        s_ = pv - ld; exp_ = 0.0
        if s_ >= 0:
            x = min(s_, max(0.0, (kap if oben_kwh is None else oben_kwh) - soc) / eta, p_max_kwh); soc += x * eta; exp_ = s_ - x
        else:
            soc -= min(-s_, e_max_kwh, max(0.0, soc - floor_kwh))
        ex.append(exp_); sc.append(soc); oh.append(0.0); qw.append(t)
        k += 1
    return {'export': ex, 'soc': sc, 'ohm': oh}, qw


GER_LANG = True   # GER_LANG_V1 (V91): Rueckweg sed -i 's/^GER_LANG = True/GER_LANG = False/' ~/verteiler_teile/v141/vt_05_geraete.py -- die Netzfrei-Pruefung endet wieder am Plan-Ende (V90)
FEST_ANZEIGE = True   # FEST_ANZEIGE_V1 (V96, Div. 335): ein angemeldetes Geraet, das laeuft oder seit der Anmeldung gelaufen ist, traegt fest_quelle/fest/laeuft/gelaufen in geraete.<Geraet> (aus haushalt(), V93) und in den Sternen; Karte, Popup und Kachel sagen 'laeuft' bzw. 'fertig HH:MM' statt der Empfehlung. Rueckweg sed -i 's/^FEST_ANZEIGE = True/FEST_ANZEIGE = False/' ~/verteiler_teile/v141/vt_05_geraete.py -- wie V95
FEST_NUR_DATEI = ('fest_quelle', 'fest')   # FEST_ANZEIGE_V1 (Zweitpruefer 6, wie ATTR_SCHLANK_V1): ohne Leser in HA -- nur in der Plan-Datei; HA bekommt laeuft/gelaufen


def reihe_lang(E, R, q, floor_kwh):
    """V91 GER_LANG_V1: R (export, soc, ohm in Plan-Laenge) hinter dem Plan-Ende verlaengert wie die Sauna-Woche (woche_reihe: PV je Stunde
    aus PLAN48 tage, Haushalt aus profil_kw, ohne WP) -- so beweist die Netzfrei-Pruefung das Nachladen auch, wenn der Akku erst nach dem
    Plan-Ende wieder voll wird (bis V90 hiess das 'Netz' mit 0,0 kWh und 'Akku bleibt tiefer'). -> (R {export, soc, ohm}, q, text).
    Ohne gueltige Tagesprognose: Kopie in Plan-Laenge, text sagt es. Wirft nicht (ausser bei kaputtem R)."""
    n = len(q)
    Rk = {'export': list(R['export'][:n]), 'soc': list(R['soc'][:n]), 'ohm': list((R.get('ohm') or [0.0] * n)[:n])}
    tage = E.get('plan_tage'); prof = E.get('plan_profil_kw')
    try:
        ok_t = bool(tage) and bool(prof) and all(len(prof.get(k_) or []) == 24 for k_ in ('werktag', 'wochenende')) \
            and all(len(v or []) == 24 for v in tage.values())
    except Exception:
        ok_t = False
    if not ok_t or not n:
        return Rk, list(q), 'ohne Tagesprognose (%s)' % (E.get('plan_tage_status') or 'tage fehlt')
    try:
        kap = kap_plan(E)
        Rw, qw = woche_reihe(Rk, q, kap, Rk['soc'][-1], E['eta'], floor_kwh, tage, prof, P['akku_p_max_kw'] * DT_H, P['akku_entlade_max_kw'] * DT_H, akku_oben(E) / 100.0 * kap)
        return Rw, qw, '+%d Viertel Tagesprognose' % (len(qw) - n)
    except Exception as x:
        return Rk, list(q), ('ohne Verlaengerung (%s)' % x)[:80]


def sauna_tage(R, q, jetzt, heiz, halten_w, typ_min, eta, floor_kwh, ueblich, tage_n, ohne=(), dach_ab_h=SAUNA_DACH_AB_H):
    """V33: dieselbe Abend-Rechnung wie sauna_abende (Start zur ueblichen Zeit, bis_h, dach), fuer die Tage 0..tage_n-1 ab heute
    ohne die Daten in ohne (die stehen schon in abende); ein Tag, dessen Start vor q[0] liegt, fehlt; einer, dessen Lauf nicht mehr
    in q passt, beendet die Liste. -> Liste wie abende, dazu schaetzung=True und '~' vor dach_bis."""
    aus = []
    j = jetzt.astimezone(TZ)
    n_typ = int(math.ceil(typ_min / 15.0 - 1e-9))
    kw_typ = [buchung_last(heiz, halten_w, q[0].timestamp(), q[0].timestamp() + typ_min * 60.0, q).get(int(q[k].timestamp()), 0.0)
              for k in range(min(n_typ, len(q)))]
    hm = lambda i: q[i].astimezone(TZ).strftime('%H:%M') if i is not None else None
    for d in range(tage_n):
        tag = (j + dt.timedelta(days=d)).date()
        if tag in ohne:
            continue
        st = dt.datetime(tag.year, tag.month, tag.day, ueblich[0], ueblich[1], tzinfo=TZ)
        if st < q[0]:
            continue
        i0 = next((k for k, t_ in enumerate(q) if t_.timestamp() >= st.timestamp() - 1), None)   # nach Epoche, nicht nach Wanduhr
        if i0 is None:
            break
        typ = sauna_lauf(R, q, i0, heiz, halten_w, typ_min, eta, floor_kwh)
        if typ is None:
            break
        nz, rest = typ
        bis = 0
        for m in range(60, SAUNA_MAX_MIN + 1, 15):
            r_ = sauna_lauf(R, q, i0, heiz, halten_w, m, eta, floor_kwh)
            if r_ is None or not ger_ist_netzfrei(*r_):
                break
            bis = m
        db, dk, bb, bk = sauna_dach(R, q, tag, jetzt, kw_typ, eta, floor_kwh, dach_ab_h)
        aus.append({'t': iso(q[i0]), 'ok': ger_ist_netzfrei(nz, rest), 'netz_kwh': round(nz, 1),
                    'offen': nz <= GER_NETZFREI_KWH and rest > GER_HEIL_KWH, 'bis_h': round(bis / 60.0, 2),
                    'dach_bis': ('~' + hm(db)) if db is not None else None, 'dach_kwh': dk, 'schaetzung': True})
    return aus


def sauna_woche(E, R, q, jetzt, heiz, halten_w, typ_min, eta, floor_kwh, ueblich, abende):
    """V33: -> (woche, woche_status). Wirft nie."""
    try:
        tage = E.get('plan_tage'); prof = E.get('plan_profil_kw')
        if not tage or not prof:
            return [], 'AUS: zeitreihe liefert keine Tage (%s)' % (E.get('plan_tage_status') or 'tage fehlt')
        for k_ in ('werktag', 'wochenende'):
            if len(prof.get(k_) or []) != 24:
                return [], 'AUS: profil_kw.%s nicht 24 Stunden' % k_
        if any(len(v or []) != 24 for v in tage.values()):
            return [], 'AUS: tage nicht je 24 Stunden'
        kap = kap_plan(E)
        R = {k_: list(v[:len(q)]) for k_, v in R.items() if isinstance(v, list)}   # V91 GER_LANG_V1: die Reihe ist schon verlaengert -- hier ab dem Plan-Ende
        Rw, qw = woche_reihe(R, q, kap, R['soc'][-1] if R['soc'] else kap * E['soc_pct'] / 100.0, eta, floor_kwh, tage, prof,
                             P['akku_p_max_kw'] * DT_H, P['akku_entlade_max_kw'] * DT_H, akku_oben(E) / 100.0 * kap)
        schon = set()
        for x in abende or []:
            schon.add(parse_iso(x['t']).astimezone(TZ).date())
        w = sauna_tage(Rw, qw, jetzt, heiz, halten_w, typ_min, eta, floor_kwh, ueblich, SAUNA_WOCHE_TAGE, schon, dach_ab_h=max(SAUNA_DACH_AB_H, tag_zeiten(E)[0]))
        return w, 'OK: %d Tage aus der Tagesprognose (%d Viertel nach dem Plan)' % (len(w), len(qw) - len(q))
    except Exception as x:
        return [], ('FEHLER: %s' % x)[:120]


def frei_heute(fr, mehr, sonne):
    """V27 FREI_HEUTE_V1: was HEUTE noch ohne Netz geht. Tagsueber der PV-Ueberschuss bis Mitternacht (sonne: Export + Heizstab
    im Plan -- ein Geraet, das dann laeuft, nimmt ihn direkt), sonst der freie Akku (fr = ger_frei: jetzt auf einmal entnommen,
    spaeter nachgeladen). Das Groessere gilt; die Summe zaehlte den Ueberschuss doppelt (er laedt den entnommenen Akku nach).
    -> dict frei_kwh, frei_quelle, frei_mehr, frei_jetzt_kwh. Rein."""
    if sonne > fr:
        return {'frei_kwh': round(sonne, 1), 'frei_quelle': 'sonne', 'frei_mehr': False, 'frei_jetzt_kwh': round(fr, 1)}
    return {'frei_kwh': round(fr, 1), 'frei_quelle': 'akku', 'frei_mehr': bool(mehr), 'frei_jetzt_kwh': round(fr, 1)}


def geraete_lage(E, rest, pr, res, q, jetzt, eta, floor_kwh, profil_pfad, rest_s=None):
    """V25 GERAETE_LAGE_V1: zusammen . frei_kwh . frei_mehr . sonne_kwh . sonne_bis . sauna -- alles aus der Netzfrei-Rechnung
    auf dem Rest nach den angemeldeten Geraeten (rest), also dieselbe Wahrheit wie die Antwort je Geraet. Die Sauna (die
    Geraete in GER_AUSSER_GRUNDLAST) ist nicht in 'zusammen', sie hat ihre Abende. V26: die Sauna-Abende auf rest_s (ohne die
    Erwartung der Sauna, die WP wie im Steuerplan), dazu aus dem Haushalt p/letztes/alle_tage/quelle/ueblich (die Reserve steht oben in haushalt). Wirft
    nie: Fehler -> status, die Sauna hat ihren eigenen."""
    L = {'status': 'OK'}
    try:
        R = rest['R']
        kwh_je = {g: pr[g]['kwh'] for g in sorted(pr) if g not in GER_AUSSER_GRUNDLAST and not pr[g].get('fehler')
                  and not (res.get(g) or {}).get('angemeldet')}
        z = ger_zusammen(R, kwh_je, eta, floor_kwh)
        fr, mehr = ger_frei(R, eta, floor_kwh, z['kwh_mit'])
        sk, sb = ger_sonne(R, q, jetzt)
        L['zusammen'] = z
        L.update(frei_heute(fr, mehr, sk))   # V27: heute noch frei (Sonne oder Akku), nicht 'jetzt auf einmal'
        L['sonne_kwh'], L['sonne_bis'] = sk, sb
    except Exception as x:
        L['status'] = ('FEHLER: %s' % x)[:160]
    for g in GER_AUSSER_GRUNDLAST:
        if g not in pr or pr[g].get('fehler') or str((L.get('sauna') or {}).get('status')) == 'OK':   # KLEINES_53_V1: der Platz im Popup ist einer; das erste Geraet behaelt ihn (vorher ueberschrieb ihn das letzte)
            continue
        s = {'name': g}
        try:
            heiz, halten_w, _m = sauna_modell(profil_pfad, g)
            typ = float(pr[g]['dauer_min'])
            s.update({'min': typ, 'kwh': round(buchung_energie(heiz, halten_w, 0.0, typ * 60.0), 2), 'heiz_min': len(heiz),
                      'heiz_kwh': round(sum(heiz) / 60000.0, 2), 'halten_kw': round(halten_w / 1000.0, 2)})
            hi = ((E.get('haushalt') or {}).get('geraete') or {}).get(g) or {}
            for k_ in ('p', 'letztes', 'alle_tage', 'quelle', 'ueblich'):
                if hi.get(k_) is not None:
                    s[k_] = hi[k_]
            if (res.get(g) or {}).get('angemeldet'):
                s['angemeldet'] = True   # gebucht bzw. gemeinsam geplant -- die Antwort steht in der Zeile des Geraets
            else:
                uh = hi.get('ueblich'); ue = (int(uh[:2]), int(uh[3:5])) if uh else SAUNA_UEBLICH_FALLBACK
                s['abende'] = sauna_abende((rest_s or rest)['R'], q, jetzt, heiz, halten_w, typ, eta, floor_kwh, ue, max(SAUNA_DACH_AB_H, tag_zeiten(E)[0]))
                s['woche'], s['woche_status'] = sauna_woche(E, (rest_s or rest)['R'], q, jetzt, heiz, halten_w, typ, eta, floor_kwh,
                                                            ue, s['abende'])   # V33 SAUNA_WOCHE_V1, wirft nie
            s['status'] = 'OK'
        except Exception as x:
            s['status'] = ('FEHLER: %s' % x)[:120]
        L['sauna'] = s
    return L

def ger_lage_zeile(L):
    """V25: Terminal-Zeilen zu geraete_lage (ASCII). V26: dazu 'vom Dach' je Abend."""
    if not isinstance(L, dict):
        return 'LAGE   -'
    z = L.get('zusammen') or {}
    t = 'LAGE   %s . frei heute %s kWh%s (%s; jetzt auf einmal %s) . zusammen jetzt: %s%s . PV-Ueberschuss heute %s kWh bis %s' % (
        L.get('status'), L.get('frei_kwh'), ' (und mehr)' if L.get('frei_mehr') else '', L.get('frei_quelle') or '-', L.get('frei_jetzt_kwh'),
        '+'.join(z.get('mit') or []) or '-',
        ' (alle)' if z.get('alle') else ' . nicht dazu %s . alle zugleich %s kWh Netz' % ('+'.join(z.get('ohne') or []) or '-', z.get('netz_alle_kwh')),
        L.get('sonne_kwh'), (L.get('sonne_bis') or '-----------------')[11:16])
    s = L.get('sauna')
    if s:
        t += '\nSAUNA  %s . %s min %s kWh (Aufheizen %s min %s kWh, dann %s kW)%s . letztes %s . alle %s d . heute/morgen/uebermorgen %s %% . ueblich %s' % (
            s.get('status'), s.get('min'), s.get('kwh'), s.get('heiz_min'), s.get('heiz_kwh'), s.get('halten_kw'), ' . angemeldet' if s.get('angemeldet') else '',
            (s.get('letztes') or '-')[5:16].replace('T', ' '), s.get('alle_tage'), '/'.join(str(x) for x in s.get('p') or []) or '-', s.get('ueblich') or '-')
        for x in s.get('abende') or []:
            t += '\n  Abend %s  %s  Netz %.1f kWh  bis %.2f h%s . Dach %s' % (
                x['t'][5:16], 'netzfrei' if x['ok'] else 'NICHT   ', x['netz_kwh'], x['bis_h'], ' (offen: der Plan endet vor der Sonne)' if x.get('offen') else '',
                ('bis %s an (%.1f kWh), am meisten ab %s (%.1f)' % (x['dach_bis'], x['dach_kwh'], x['best_um'], x['best_kwh'])) if x.get('dach_bis')
                else ('am meisten ab %s (%.1f kWh)' % (x['best_um'], x['best_kwh']) if x.get('best_um') else '-'))
        if s.get('woche_status') is not None:   # V33
            t += '\n  Woche %s' % s.get('woche_status')
        for x in s.get('woche') or []:
            t += '\n  ~Tag  %s  %s  Netz %.1f kWh  bis %.2f h%s . Dach %s' % (
                x['t'][5:16], 'netzfrei' if x['ok'] else 'NICHT   ', x['netz_kwh'], x['bis_h'], ' (offen)' if x.get('offen') else '',
                ('bis %s an (%.1f kWh)' % (x['dach_bis'], x['dach_kwh'])) if x.get('dach_bis') else '-')
    return t.encode('ascii', 'replace').decode()

def ger_eine(out, pr, f, eta, floor_kwh, q, jetzt, g=None):
    """Ein Geraet: bestes Startviertel im Fenster. -> dict (nie None). g: das Geraet, wenn es nur zu bestimmten Zeiten laufen darf (FENSTER_WAHL_V1)."""
    d = {'programm': pr.get('programm'), 'dauer_min': pr.get('dauer_min'),
         'energie_kwh': pr.get('energie_kwh'), 'angemeldet': bool(f)}
    s, e = ger_fenster_idx(f, q, jetzt)
    n_prof = len(pr['kwh'])
    if e - s < n_prof:
        d['grund'] = 'Fenster ist %d Viertel lang, der Lauf braucht %d' % (max(0, e - s), n_prof)
        d['kurz'] = 'Fenster zu kurz'   # V24
        return d
    R = out['R']
    best = None; frueh = None; kosten = []
    J = list(range(s, e - n_prof + 1))
    if g is not None:
        J = _gt_fenster_wahl(g, J, q, n_prof)
    for i0 in J:
        budget0 = max(0.0, R['soc'][i0] - floor_kwh)
        eur, pv, ak, nz = ger_kosten(out, i0, pr['kwh'], eta, floor_kwh, budget0)
        kosten.append((i0, eur))   # V26: fuer das Zeitfenster
        k = (round(eur, 6), i0)
        if frueh is None:
            frueh = (k, i0, eur, pv, ak, nz)
        if best is None or k < best[0]:
            best = (k, i0, eur, pv, ak, nz)
    # Warten muss sich lohnen: unter GER_MIN_GEWINN_EUR gewinnt der fruehestmoegliche Start.
    # Sonst raet die Empfehlung, einen halben Tag auf drei Cent zu warten -- rechnerisch richtig,
    # praktisch falsch, und Betreiber wuerde ihr genau einmal folgen.
    gewinn = frueh[2] - best[2]
    wartet = gewinn >= GER_MIN_GEWINN_EUR
    # V26: Zeitfenster -- zusammenhaengend um den billigsten Start, hoechstens GER_BAND_EUR teurer (statt einer Uhrzeit)
    ib = [n for n, (i_, _) in enumerate(kosten) if i_ == best[1]][0]; lo_ = hi_ = ib
    while lo_ > 0 and kosten[lo_ - 1][1] <= best[2] + GER_BAND_EUR and kosten[lo_ - 1][0] == kosten[lo_][0] - 1:
        lo_ -= 1
    while hi_ + 1 < len(kosten) and kosten[hi_ + 1][1] <= best[2] + GER_BAND_EUR and kosten[hi_ + 1][0] == kosten[hi_][0] + 1:
        hi_ += 1
    d['guenstig_von'] = iso(q[kosten[lo_][0]]); d['guenstig_bis'] = iso(q[kosten[hi_][0]])
    _, i0, eur, pv, ak, nz = best if wartet else frueh
    d.update({'start': iso(q[i0]), 'ende': iso(echt_plus(q[i0], 15 * n_prof)),
              'aus_pv_kwh': round(pv, 2), 'aus_akku_kwh': round(ak, 2), 'aus_netz_kwh': round(nz, 2),
              'kosten_eur': round(eur, 3), 'kosten_frueheste_eur': round(frueh[2], 3),
              'ersparnis_eur': round(gewinn if wartet else 0.0, 3),
              'deckung_pct': round(100.0 * (pv + ak) / max(1e-9, pr['energie_kwh']))})
    wann = ger_zeit(q[i0], jetzt)
    if pv > 0.05:
        txt = 'ab %s -- %.1f von %.1f kWh aus Ueberschuss' % (wann, pv, pr['energie_kwh'])
        if ak > 0.05:
            txt += ', %.1f aus dem Akku' % ak
        if nz > 0.05:
            txt += ', Rest %.1f kWh Netz' % nz
    elif ak > 0.05:
        txt = 'ab %s -- %.1f von %.1f kWh aus dem Akku ueber dem Floor' % (wann, ak, pr['energie_kwh'])
    else:
        txt = 'ab %s -- kein Ueberschuss im Fenster, billigste Viertel (%.1f ct)' % (
            wann, sum(out['preis'][i0:i0 + n_prof]) / n_prof)
    txt += ' . %.2f EUR' % eur
    if wartet:
        txt += ' statt %.2f sofort' % frueh[2]
    elif frueh[2] - min(x for x in (best[2],)) > 0.001:
        txt += ' (Warten braechte nur %.2f EUR)' % gewinn
    d['grund'] = txt
    return ger_netzfrei_felder(d, out, pr['kwh'], s, e, eta, floor_kwh, q, jetzt, angemeldet=bool(f), g=g)   # V24


# ---------------- V5 (23.09.2026): gelernte Profile aus den festen Plugs (profil_lerner.py) ----------------
# Betreiber 23.09.: Waschmaschine, Trockner, Waschtrockner, Geschirrspueler haengen seit 13.08. an eigenen Shelly-Plugs.
# profil_lerner.py (Cron 17 3) schreibt ~/verbraucher_gelernt.json: je Geraet der TYPISCHE echte Lauf (am Median aller Laeufe,
# meist Eco) statt des einen Keller-Messlaufs (60 Baumwolle, n=1). Ab GELERNT_MIN_LAEUFE ersetzt er das gemessene Profil;
# ein Geraet, das nur der Lerner kennt (Waschtrockner), kommt dazu. Die Sauna hat keinen Plug und bleibt gemessen.
# Ist die Datei aelter als GELERNT_MAX_ALTER_H, rechnet der Verteiler MIT ihr weiter (Laeufe veralten nicht in Tagen), meldet
# aber AUSFALL im geraete_status -> Waechter-Hinweis (der Cron laeuft nicht). Fehlt sie oder ist sie kaputt: gemessene
# Profile + AUSFALL. Wirft nie; gemischt wird in eine Kopie, ein Fehler mittendrin laesst die gemessenen stehen.
GELERNT_PFAD = os.path.join(HOME, 'verbraucher_gelernt.json')
GELERNT_MIN_LAEUFE = 3
GELERNT_MAX_ALTER_H = 72
# GELERNT_GRENZE_V1 (V165, 23.12.2026, BAU_2026-12-84 Abschnitt 8 Gegenprobe): jeder gelernte Wert hat beim Leser eine feste Grenze -- das Profil eines Geraets hatte
# keine (tausendfach gelernt stand der Haushalt mit 2476 kWh am Tag im Plan). Ein Lauf mit weniger als -5 W (der Nullpunkt einer
# Steckdose darf wackeln) oder mehr als 30 kW im Viertel (Drehstrom 32 A sind 22) oder mehr als 200 kWh (8 h am Drehstrom, laenger lernt der Kern keinen Lauf)
# wird nicht benutzt: es gilt das gemessene Profil, ohne eines wird das Geraet nicht geplant, und geraete_status nennt es. Rueckweg: beide Zahlen auf math.inf.
GELERNT_MIN_KW = -0.005
GELERNT_MAX_KW = 30.0
GELERNT_MAX_KWH = 200.0
GELERNT_FALSCH = 'gelernt unglaubhaft und nicht benutzt: '


def profil_glaubhaft(v):
    """GELERNT_GRENZE_V1: kann ein Haushaltsgeraet so laufen? v = ein Eintrag aus profil_lesen. NaN zaehlt als nein. Rein."""
    k = v.get('kwh') or []
    return bool(k) and all(GELERNT_MIN_KW * DT_H <= x <= GELERNT_MAX_KW * DT_H for x in k) and 0.0 < sum(k) <= GELERNT_MAX_KWH


def profil_grund(pq):
    """GELERNT_GRENZE_V1: der Teil aus dem Text von profile_mischen, der die nicht benutzten Geraete nennt (mit Trenner davor), sonst ''. Rein."""
    i = str(pq or '').find(GELERNT_FALSCH)
    return '' if i < 0 else ' . ' + pq[i:]


# ---------------- GERAETE_STANDORT_V1 (V115, 13.11.2026, Block U3b) ----------------
# Die Geraete, die der Plan kennt (Anmeldung, Netzfrei-Antwort, Sterne, Karte, Kachel Einschalten, Erwartung im Haushalt, Buchung), sind die Dinge
# der Art verbraucher mit Kennwert name -- in der Reihenfolge des Standorts. Die Profile (verbraucher_profile.json, gelernt) geben nur die Form:
# ein Profil ohne Ding wird nicht geplant, ein Ding ohne Profil hat keine Form und wird nicht geplant (still -- siehe Chronik Nacht 4, Nachkorrektur).
# Kennwert ausser_grundlast (true): das Geraet steckt nicht in der Grundlast-Prognose (Abende und Buchung statt Empfehlung) -- vorher fest
# GER_AUSSER_GRUNDLAST = ('Sauna',). Ohne Verbraucher: geraete_status und Sterne 'AUS: keine Geraete'. Referenzstandort: dieselben fuenf Geraete (die Sauna ist
# ein Ding ohne Platz), dieselben Zahlen und Texte. Die Namen sind die Schluessel der Ausgabe (HA, Dashboard) wie bisher.
def geraete_standort():
    """GERAETE_STANDORT_V1 (V115): -> (namen, ausser) aus den Dingen der Art verbraucher, Reihenfolge des Standorts. ValueError mit der Ding-id bei
    einem name, der kein Text ist, einem Namen doppelt, ausser_grundlast ohne name oder nicht bool -- nie geraten. Wirft wie dinge()."""
    namen, ausser = [], []
    for d in _VT_ANLAGE.dinge('verbraucher'):
        kw = d.get('kennwerte') or {}
        if 'name' not in kw:
            if 'ausser_grundlast' in kw:
                raise ValueError('Verbraucher %s: Kennwert ausser_grundlast ohne name' % d.get('id'))
            continue
        n = kw['name']
        if not isinstance(n, str) or not n.strip():
            raise ValueError('Verbraucher %s: Kennwert name = %r -- erwartet ein Text' % (d.get('id'), n))
        if n in namen:
            raise ValueError('Verbraucher %s: Name %s doppelt' % (d.get('id'), n))
        a = kw.get('ausser_grundlast', False)
        if not isinstance(a, bool):
            raise ValueError('Verbraucher %s: Kennwert ausser_grundlast = %r -- erwartet true oder false' % (d.get('id'), a))
        namen.append(n)
        if a:
            ausser.append(n)
    return tuple(namen), tuple(ausser)


def geraete_standort_setzen():
    """GERAETE_STANDORT_V1 (V115): main ruft es einmal je Lauf: GER_STANDORT und GER_AUSSER_GRUNDLAST = die Geraete dieses Standorts. Wirft wie
    geraete_standort (main: FEHLER, kein Plan)."""
    global GER_STANDORT, GER_AUSSER_GRUNDLAST
    GER_STANDORT, GER_AUSSER_GRUNDLAST = geraete_standort()


def profile_standort(pr):
    """GERAETE_STANDORT_V1 (V115): die Profile -> nur die Geraete des Standorts (GER_STANDORT), in der Reihenfolge der Profile (dieselbe Ausgabe wie
    V114, wenn jedes Profil ein Ding hat); GER_STANDORT None: unveraendert (Selbsttest)."""
    if GER_STANDORT is None:
        return pr
    return {g: v for g, v in pr.items() if g in GER_STANDORT}


def profile_mischen(pr, pfad=GELERNT_PFAD, jetzt=None):
    """-> (profile, text). pr = profil_lesen(PROFIL_PFAD); gelernte Profile ab GELERNT_MIN_LAEUFE darueber. GERAETE_STANDORT_V1 (V115): danach nur
    die Geraete des Standorts (profile_standort); der Text bleibt der des Lerners."""
    neu, txt = _profile_mischen(pr, pfad, jetzt)
    return profile_standort(neu), txt


def _profile_mischen(pr, pfad=GELERNT_PFAD, jetzt=None):
    """-> (profile, text). pr = profil_lesen(PROFIL_PFAD); gelernte Profile ab GELERNT_MIN_LAEUFE darueber (V114 profile_mischen, Zeile fuer Zeile)."""
    for g in pr:
        pr[g].setdefault('quelle', 'gemessen n=%s' % pr[g].get('n_messungen', '?'))
    try:
        if not os.path.exists(pfad):
            return pr, 'AUSFALL: Profil-Lerner fehlt (%s) -- gemessene Profile' % os.path.basename(pfad)
        db = json.load(open(pfad))
        alter_h = ((jetzt or now_tz()) - parse_iso(db.get('stand'))).total_seconds() / 3600.0
        gl = profil_lesen(pfad)
        neu = dict(pr)
        n_g = 0
        falsch = []   # GELERNT_GRENZE_V1
        for g, v in gl.items():
            if v.get('fehler') or int(v.get('n_messungen') or 0) < GELERNT_MIN_LAEUFE:
                continue
            if not profil_glaubhaft(v):   # GELERNT_GRENZE_V1
                falsch.append(g)
                continue
            p = (((db.get('geraete') or {}).get(g) or {}).get('programme') or {}).get(v.get('programm')) or {}
            v['quelle'] = 'gelernt n=%d' % int(v['n_messungen'])
            v['spanne_kwh'] = [p.get('energie_min_kwh'), p.get('energie_max_kwh')]
            neu[g] = v
            n_g += 1
        txt = 'Profile: %d gelernt, %d gemessen' % (n_g, len(neu) - n_g)
        if falsch:   # GELERNT_GRENZE_V1
            txt += ', ' + GELERNT_FALSCH + ', '.join(falsch)
        if alter_h > GELERNT_MAX_ALTER_H:
            return neu, 'AUSFALL: Profil-Lerner %.0f h alt (Cron?) -- %s' % (alter_h, txt)
        return neu, txt
    except Exception as e:
        return pr, ('AUSFALL: Profil-Lerner unlesbar (%s) -- gemessene Profile' % e)[:160]


def geraete(ha, E, out, jetzt, intent=None, profil_pfad=PROFIL_PFAD, out_sauna=None):
    """-> (Attribute, Kurztext). Wirft NIE: ein Fehler geht nach geraete_status, der Plan bleibt
    unberuehrt. intent != None ueberspringt den HA-Aufruf (Selbsttest)."""
    a = {'geraete_status': 'OK', 'geraete': None, 'geraete_text': None}
    try:
        if intent is None:
            intent, ist = intent_holen(ha)
            if intent is None:
                a['geraete_status'] = ist[:200]
                intent = {}
        else:
            ist = 'OK: gestellt'
        if GER_STANDORT is not None and not GER_STANDORT:   # GERAETE_STANDORT_V1 (V115): ein Standort ohne Verbraucher
            a['geraete_status'] = 'AUS: keine Geraete an diesem Standort (Dinge der Art verbraucher mit name)'
            return a, a['geraete_status']
        pr = profil_lesen(profil_pfad)
        pq = None
        if profil_pfad == PROFIL_PFAD:   # V5: nur im Betrieb -- der Selbsttest gibt eigene Pfade und bleibt V4-gleich
            pr, pq = profile_mischen(pr)
        if not pr and not os.path.exists(profil_pfad) and ohne_vorlage_eids():   # REGLER_OHNE_HELFER_V1 (V156)
            a['geraete_status'] = ('AUS: noch kein Geraeteprofil gelernt' + profil_grund(pq))[:200]   # GELERNT_GRENZE_V1
            return a, a['geraete_status']
        if not pr:
            raise RuntimeError('verbraucher_profile.json traegt kein Geraet')
        q = out['q']; eta = E['eta']; floor = out.get('floor_haus_kwh', out['floor_kwh'])   # V19: Geraete sind Haushalt
        res = {}
        geb = {g: b for g, b in (E.get('buchung') or {}).items() if g in pr and not pr[g].get('fehler')}   # V19: steht schon im Plan
        for g, b in geb.items():
            res[g] = ger_gebucht(E, out, g, b, jetzt)
            res[g]['kurz'] = 'gebucht %s' % ger_zeit(max(parse_iso(b['von']), q[0]), jetzt)   # V24
        # V4 (Div. 241): ANGEMELDETE Geraete werden GEMEINSAM geplant -- sie laufen wirklich, also darf der
        # zweite nicht denselben Ueberschuss noch einmal verbuchen (gemessen 22.09. 21:06: alle vier auf
        # 'morgen 10:45', je einzeln gerechnet). Das groesste zuerst, gierig: bei vier Geraeten reicht das,
        # ein Loeser bleibt gesperrt, bis ein Tag den Wasserfall widerlegt. NICHT angemeldete werden einzeln
        # gegen den Rest gerechnet -- ihre Empfehlung heisst 'wenn du nur dieses anwirfst'. Ohne Anmeldung
        # ist der Rest der Plan selbst, das Ergebnis also V3-gleich (Selbsttest).
        R0 = out['R']
        rest = {'R': {'export': list(R0['export']), 'netz': list(R0['netz']), 'soc': list(R0['soc']),
                      'ohm': list(R0.get('ohm') or [0.0] * len(q))}, 'preis': out['preis'], 'einsp': out.get('einsp')}   # V24: + Heizstab (netzfrei-Rechnung)
        if out_sauna is None or out_sauna is out:   # V26: die Sauna-Abende ohne die Erwartung der Sauna (haus_anzeige)
            rest_s = rest
        else:
            R1 = out_sauna['R']
            rest_s = {'R': {'export': list(R1['export']), 'netz': list(R1['netz']), 'soc': list(R1['soc']),
                            'ohm': list(R1.get('ohm') or [0.0] * len(q))}, 'preis': out_sauna['preis'], 'einsp': out_sauna.get('einsp')}
        ql = list(q)
        if GER_LANG:   # GER_LANG_V1 (V91): export/soc/ohm laenger als der Plan; netz bleibt Plan-Laenge (nur ger_kosten liest es, im Fenster)
            for rr in ((rest, rest_s) if rest_s is not rest else (rest,)):
                _rl, ql, _ = reihe_lang(E, rr['R'], q, floor)
                rr['R'].update(_rl)
        idx = {iso(t): i for i, t in enumerate(q)}
        for g in sorted(pr):
            if pr[g].get('fehler'):
                res[g] = {'grund': pr[g]['fehler']}
        angem = sorted((g for g in pr if not pr[g].get('fehler') and (intent or {}).get(g) and g not in geb),
                       key=lambda g: (-pr[g]['energie_kwh'], g))
        def _abzug(ziele, spur):
            for i, x, y, rn in spur:
                for rr in ziele:   # V26: derselbe Abzug im Sauna-Rest
                    rr['R']['export'][i] = max(0.0, rr['R']['export'][i] - x)
                    if rn > 1e-9:
                        rr['R']['netz'][i] += rn        # dort steht der Akku am Floor -- fuer die naechsten auch
                    if y > 1e-9:
                        for j in range(i, len(rr['R']['soc'])):   # konservativ: was der Akku hergibt, fehlt bis Horizontende (V91: Reihenende)
                            rr['R']['soc'][j] -= y
        _hg0 = (E.get('haushalt') or {}).get('geraete') or {}
        _fq = {g: (_hg0.get(g) or {}).get('fest_quelle') for g in angem} if FEST_ANZEIGE else {}
        # FEST_ANZEIGE_V1 (Zweitpruefer 1): ein angemeldetes Geraet, das laeuft oder gelaufen ist, zieht in der Anzeige-Reihe nicht mehr
        # bei der Empfehlung ab (laeuft: der Rest ab jetzt, gelaufen: nichts). Die Starts der Angemeldeten rechnen weiter auf rest wie V95
        # (sie gehen ueber fest_vorplan in den naechsten Plan); anz traegt Sterne, geraete_lage und die nicht Angemeldeten.
        if any(x in ('laeuft', 'gelaufen') for x in _fq.values()):
            anz = dict(rest, R={k: list(v) for k, v in rest['R'].items()})   # mit allem, was rest traegt (auch einsp)
            anz_s = anz if rest_s is rest else dict(rest_s, R={k: list(v) for k, v in rest_s['R'].items()})
        else:
            anz, anz_s = rest, rest_s
        z_rest = (rest, rest_s) if rest_s is not rest else (rest,)
        z_anz = () if anz is rest else ((anz, anz_s) if anz_s is not anz else (anz,))
        nur_zu = _gt_popup_fenster()   # FENSTER_WAHL_V1
        for g in angem:
            d = ger_eine(rest, pr[g], intent[g], eta, floor, q, jetzt, nur_zu.get(g))
            if d.get('start'):
                i0 = idx[d['start']]; spur = []
                ger_kosten(rest, i0, pr[g]['kwh'], eta, floor, max(0.0, rest['R']['soc'][i0] - floor), spur)
                _abzug(z_rest, spur)
                if z_anz and _fq.get(g) not in ('laeuft', 'gelaufen'):
                    _abzug(z_anz, spur)
                d['gemeinsam_rang'] = angem.index(g) + 1
            if z_anz and _fq.get(g) == 'laeuft':   # der Rest des laufenden Laufs, ab jetzt (wie im Plan, erw_je)
                ej = (E.get('erw_je') or {}).get(g) or {}
                kw_ = [float(ej.get(int(t.timestamp()), 0.0)) for t in q]
                while kw_ and kw_[-1] <= 0.0:
                    kw_.pop()
                if kw_:
                    sp2 = []
                    ger_kosten(anz, 0, kw_, eta, floor, max(0.0, anz['R']['soc'][0] - floor), sp2)
                    _abzug(z_anz, sp2)
            res[g] = d
        for g in sorted(pr):
            if g not in res:
                res[g] = ger_eine(anz, pr[g], (intent or {}).get(g), eta, floor, q, jetzt, nur_zu.get(g))
        res = {g: res[g] for g in sorted(res)}
        E['_ger_reihe'] = {'a': (anz['R'], ql, floor), 's': (anz_s['R'], ql, floor)}   # STERNE_V1 (V91): die Sterne rechnen auf derselben Reihe -- nach dem Abzug der Angemeldeten
        _hg = (E.get('haushalt') or {}).get('geraete') or {}   # V26: faellig je Geraet (heute/morgen/uebermorgen in %)
        for g in res:
            if (_hg.get(g) or {}).get('p') is not None:
                res[g]['faellig'] = _hg[g]['p']
                if _hg[g].get('laeuft'):
                    res[g]['laeuft'] = True
            fq_ = (_hg.get(g) or {}).get('fest_quelle') if FEST_ANZEIGE else None   # FEST_ANZEIGE_V1 (Div. 335): was der Plan mit dem angemeldeten Geraet tut
            if fq_:
                res[g]['fest_quelle'] = fq_
                if _hg[g].get('fest'):
                    res[g]['fest'] = _hg[g]['fest']
                if fq_ == 'laeuft':
                    res[g]['laeuft'] = True
                elif fq_ == 'gelaufen' and _hg[g].get('gelaufen'):
                    res[g]['gelaufen'] = _hg[g]['gelaufen']
        if pq is not None:   # V5: woher das Profil kommt, und wie weit die echten Laeufe streuen (Eco gegen 60 Grad)
            for g in res:
                res[g]['profil'] = (pr.get(g) or {}).get('quelle', '-')
                if (pr.get(g) or {}).get('spanne_kwh'):
                    res[g]['spanne_kwh'] = pr[g]['spanne_kwh']
        a['geraete'] = res
        mit = [(v.get('start'), g, v) for g, v in res.items() if v.get('start') and v.get('fest_quelle') not in ('laeuft', 'gelaufen')]   # FEST_ANZEIGE_V1: laeuft/gelaufen ist keine Empfehlung mehr
        mit.sort()
        if not mit:
            a['geraete_text'] = 'keine Empfehlung (kein Geraet planbar)'
        else:
            a['geraete_text'] = ' . '.join('%s %s' % (g, ger_zeit(parse_iso(v['start']), jetzt)) for _, g, v in mit[:4])
        if a['geraete_status'] == 'OK':
            a['geraete_status'] = 'OK: %d Geraete, %s' % (len(res), 'angemeldet: ' + ', '.join(sorted(intent)) if intent else 'nichts angemeldet')
            if ist.startswith('OK: ohne Vorlage'):   # OHNE_VORLAGE_V126: der Ersatz steht im Status
                a['geraete_status'] += ' . ohne Vorlage: keine Anmeldungen'
        _ohne_p = [g_ for g_ in (GER_STANDORT or ()) if g_ not in pr]   # GERAETE_STANDORT_V1 (Nachkorrektur Zweitpruefer): ein Ding mit name ohne Profil wird
        if _ohne_p:   # nicht geplant -- das sagt der Status, nie still (vor der Herkunft, damit die 200 Zeichen es nicht abschneiden)
            a['geraete_status'] = ger_status_kurz('%s . ohne Profil (nicht geplant): %s' % (a['geraete_status'], ', '.join(_ohne_p)))   # GER_STATUS_ERSATZ_V1
        if pq and a['geraete_status'].startswith('OK'):   # V5: Herkunft der Profile; ein fehlender oder alter Lerner ist AUSFALL
            a['geraete_status'] = ger_status_kurz((pq + ' . ' + a['geraete_status'][4:]) if pq.startswith('AUSFALL') else (a['geraete_status'] + ' . ' + pq))   # GER_STATUS_ERSATZ_V1
        _bs = str(E.get('buchung_status') or '')
        if _bs.startswith(('FEHLER', 'AUSFALL')):   # V19: eine kaputte Buchung meldet sich im Kanal, den der Waechter liest
            a['geraete_status'] = ger_status_kurz('%s . %s' % (_bs, a['geraete_status']))   # GER_STATUS_ERSATZ_V1
        fremd = sorted(set(intent or {}) - set(pr))
        if fremd:
            # V4: eine Anmeldung, deren Name kein Profil trifft (Umlaut, Tippfehler im Template), liefe STILL
            # ins Leere. Das ist ein Fehler, keine Nebensache -- der Status sagt es.
            a['geraete_status'] = ('FEHLER: angemeldet ohne Profil: %s%s' % (', '.join(fremd), profil_grund(pq)))[:200]   # GELERNT_GRENZE_V1: mit Grund
        _hs = str(E.get('haushalt_status') or '')   # V26: fehlt der Kern-Haushalt, sagt es der Kanal, den der Waechter liest
        if _hs.startswith(('AUSFALL', 'FEHLER')) and a['geraete_status'].startswith('OK'):
            a['geraete_status'] = ger_status_kurz('%s . %s' % (_hs[:100], a['geraete_status'][4:]))   # GER_STATUS_ERSATZ_V1
        a['geraete_lage'] = geraete_lage(E, anz, pr, res, q, jetzt, eta, floor, profil_pfad, anz_s)   # V25/V26, wirft nie; FEST_ANZEIGE_V1: die Anzeige-Reihe
        if not str(a['geraete_lage'].get('status')).startswith('OK') or not str((a['geraete_lage'].get('sauna') or {}).get('status', 'OK')).startswith('OK'):
            a['geraete_status'] = ger_status_kurz('%s . Lage FEHLER' % a['geraete_status'])   # GER_STATUS_ERSATZ_V1
        return a, a['geraete_text']
    except Exception as e:
        a['geraete_status'] = ('FEHLER: %s' % e)[:200]
        return a, a['geraete_status']


# ---------------- V19 (25.09.2026, Div. 267): SAUNA_A_V1 -- die angemeldete Sauna steht im Plan ----------------
# Betreiber 25.09.: "die frage ist ja immer noch als wie verbindlich wird die anmeldung gewertet, grade bei der sauna ist die echte
# laufzeit kaum schaetzbar vorher" -> Variante A ("ja A"): das Fenster ist die Laufzeit. Ab 'fruehestens ab' das Aufheizen
# minutengenau aus dem gemessenen 1-min-Profil, danach die gemessene Halteleistung bis 'fertig bis'. Zu viel gebucht kostet
# ~1,5 ct/kWh (die kWh bleiben im Akku), zu wenig 36-55 ct/kWh Netz (25.09.) -- deshalb das ganze Fenster.
# Nur Geraete, die NICHT in der Grundlast-Prognose stecken: die Sauna (selten, ohne Plug). WM, Trockner, Spueler, Waschtrockner
# stecken drin (22.09., Doppelzaehlung) und bleiben Empfehlung. Wirft nie: ein Fehler -> Plan ohne Buchung, Grund im
# buchung_status und im geraete_status (Waechter-Hinweis).
GER_AUSSER_GRUNDLAST = ('Sauna',)   # GERAETE_STANDORT_V1 (V115): im Betrieb setzt main es aus dem Standort (Kennwert ausser_grundlast); dieser Wert gilt nur im Selbsttest
GER_STANDORT = None   # GERAETE_STANDORT_V1 (V115): die Namen der Geraete dieses Standorts; None = alle Profile wie V114 (nur der Selbsttest; main setzt es)
SAUNA_HEIZ_SCHWELLE = 0.5    # Aufheizen = die fuehrenden Minuten >= 0,5 x Spitze (27.07.: 85 min bei ~3,0 kW, danach Takten 41 W / 3 kW)
BUCHUNG_MAX_H = 24.0         # ein 'fruehestens ab', das mehr als so lange vor 'fertig bis' liegt, ist ein altes Datum (Div. 269) -> 'von' gilt


def sauna_modell(profil_pfad=PROFIL_PFAD, geraet='Sauna'):
    """-> (heiz_w je Minute des Aufheizens, halten_w, Text). Aus dem 1-min-Profil (Programm mit den meisten Messungen)."""
    db = json.load(open(profil_pfad))
    progs = ((db.get('geraete') or {}).get(geraet) or {}).get('programme') or {}
    if not progs:
        raise RuntimeError('%s: kein Programm im Profil' % geraet)
    pname, p = sorted(progs.items(), key=lambda kv: (-int(kv[1].get('n_messungen') or 0), kv[0]))[0]
    w = [float(x) for x in ((p.get('profil_W') or {}).get('1') or [])]
    if len(w) < 30 or max(w) <= 0:
        raise RuntimeError('%s: kein 1-min-Profil (%d Minuten)' % (geraet, len(w)))
    spitze = max(w)
    ende = next((i for i in range(2, len(w)) if w[i] < SAUNA_HEIZ_SCHWELLE * spitze), len(w))
    heiz = w[:ende]; halt = w[ende:]
    halten = (sum(halt) / len(halt)) if halt else (sum(heiz) / len(heiz))
    return heiz, halten, '%s n=%s: Aufheizen %d min %.1f kWh, dann %.2f kW' % (pname, p.get('n_messungen'), len(heiz), sum(heiz) / 60000.0, halten / 1000.0)


def buchung_last(heiz, halten_w, ab, bis, q):
    """Fenster = Laufzeit: ab 'ab' (epoch) das Aufheizen minutengenau, danach halten_w bis 'bis'. -> {Viertelanfang epoch: kWh}
    fuer die Viertel in q -- was vor q[0] lag, ist vorbei und zaehlt nicht."""
    lst = {}
    for t in q:
        t0 = t.timestamp(); a = max(t0, ab); b = min(t0 + 900.0, bis)
        if b <= a:
            continue
        kwh = 0.0; m = a
        while m < b - 1e-6:
            k = int((m - ab) // 60)
            m2 = min(b, ab + (k + 1) * 60.0)
            kwh += (heiz[k] if k < len(heiz) else halten_w) * (m2 - m) / 3600000.0
            m = m2
        lst[int(t0)] = kwh
    return lst


def buchung_energie(heiz, halten_w, ab, bis):
    """Energie des ganzen Fensters (kWh), unabhaengig vom Raster -- die Gegenrechnung zu buchung_last."""
    minuten = max(0.0, (bis - ab) / 60.0)
    n = int(min(len(heiz), math.floor(minuten)))
    e = sum(heiz[:n]) + (heiz[n] * (minuten - n) if n < len(heiz) and minuten < len(heiz) else 0.0)
    return (e + max(0.0, minuten - len(heiz)) * halten_w) / 60000.0


# BUCHUNG_EINZELN_V1 (25.12.2026, Paket 53): ein angemeldetes Geraet ohne 1-Minuten-Profil liess die Buchung aller wegfallen, der Plan rechnete dann auch ohne die Sauna. Jetzt
#   fehlt nur dieses, der Status nennt es. Rueckweg: BUCHUNG_EINZELN = False
BUCHUNG_EINZELN = True


def buchungen(ha, E, jetzt, intent=None, profil_pfad=PROFIL_PFAD):
    """-> E['zusatz_last'], E['buchung'], E['buchung_status']. intent != None ueberspringt den HA-Aufruf (Selbsttest)."""
    E['zusatz_last'] = {}; E['buchung'] = {}; st = 'OK: nichts gebucht'
    try:
        if intent is None:
            intent, ist = intent_holen(ha)
            if intent is None:
                E['buchung_status'] = ist[:200]
                return
        q = raster(floor_q(jetzt)); teile = []; fehl = []
        for g in GER_AUSSER_GRUNDLAST:
            f_ = (intent or {}).get(g)
            if not f_:
                continue
            try:   # BUCHUNG_EINZELN_V1: jedes Geraet fuer sich
                ab = float(f_['von']); bis = float(f_['bis'])
                if ha is not None and f_.get('slug'):
                    # 'von' im Sensor ist nie aelter als jetzt -- lief die Sauna schon, liegt das Aufheizen hinter uns
                    ts = (ha.state('input_datetime.%s_fruehestens_ab' % f_['slug']).get('attributes') or {}).get('timestamp')
                    if ts is not None and bis - BUCHUNG_MAX_H * 3600.0 <= float(ts) < ab:
                        ab = float(ts)
                heiz, halten_w, modell = sauna_modell(profil_pfad, g)
                lst = buchung_last(heiz, halten_w, ab, bis, q)
                von_t = _fest(dt.datetime.fromtimestamp(ab, TZ)); bis_t = _fest(dt.datetime.fromtimestamp(bis, TZ))
                b_ = {'von': iso(von_t), 'bis': iso(bis_t), 'kwh_fenster': round(buchung_energie(heiz, halten_w, ab, bis), 2), 'kwh_offen': round(sum(lst.values()), 2),
                      'aufheizen_min': len(heiz), 'halten_kw': round(halten_w / 1000.0, 2), 'modell': modell, '_last': lst}
            except Exception as e_:
                if not BUCHUNG_EINZELN:
                    raise
                fehl.append((g, e_)); continue
            E['buchung'][g] = b_   # erst hier: ein halb gerechnetes Geraet steht nie im Plan
            for k, v in lst.items():
                E['zusatz_last'][k] = E['zusatz_last'].get(k, 0.0) + v
            teile.append('%s %s-%s %.1f kWh (offen %.1f)' % (g, von_t.strftime('%H:%M'), bis_t.strftime('%H:%M'), b_['kwh_fenster'], b_['kwh_offen']))
        if teile:
            st = 'OK: gebucht ' + ' . '.join(teile)
        if fehl:   # FEHLER bleibt vorn: der Waechter liest den Kanal
            st = ('FEHLER: %s -- Plan ohne Buchung%s' % (' . '.join(str(e_)[:80] for _g, e_ in fehl), ' von %s . gebucht %s' % (', '.join(g_ for g_, _e in fehl), ' . '.join(teile)) if teile else ''))[:200]
    except Exception as e:
        E['zusatz_last'] = {}; E['buchung'] = {}
        st = ('FEHLER: %s -- Plan ohne Buchung' % e)[:200]
    E['buchung_status'] = st


