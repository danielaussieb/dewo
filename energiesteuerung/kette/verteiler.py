#!/usr/bin/env python3
"""verteiler.py -- Einstiegspunkt des Verteilers (TEILER_V1, 16.10.2026, UMBAU_PLAN S5.0-5.3).

Der Code steht in ~/verteiler_teile/v80/vt_NN_*.py und laeuft hier in EINEM Namensraum, in der Reihenfolge von _VT_TEILE (wie
die alte Datei von oben nach unten). Hier stehen: Importe, VERSION, die Schalter bis V67 (Rueckweg je Schalter: sed -i auf DIESE Datei; die Schalter ab V68
stehen bei ihrem Code im Teil, die Rueckweg-Zeile dort: RAUM_VORSCHAU vt_01,
WEITSICHT MITTE SUCHE2 HOLZ_BRUTTO PREIS_GETRENNT BRUECKE_MAX STOPP_PLATZ NETZ_WP STOPP_PLATZ2 vt_02, Z4_WAERME vt_03, ATTR_SCHLANK FEST_ANZEIGE vt_05, FEST_LAEUFT_AB vt_06, HK_AUS_ZEIGEN AKKU_VOR_WP AUFHEIZ_V3 HOLZ_HAUS vt_02, STERNE EINSCHALTEN vt_07, AUFHEIZ_HALT vt_02, SCHICHT_START vt_02, D2_PERSPEKTIVE vt_03, D2_GRUND_STATUS D2_SPITZE_GRUND vt_03, B2_TOLERANZ vt_01), main(). Selbsttest und Attrappe: verteiler_test.py im selben Ordner (nur mit --selftest geladen). Der alte Kopf mit der
Aenderungschronik: KOPF.md dort. Jede Fassung hat ihren Ordner; der Tausch ist ein mv dieser Datei. Aufruf wie bisher:
--apply, --cron, --probe, --selftest, --ohne-tibber.
"""
import os, sys, json, time, math, csv, argparse, datetime as dt
from zoneinfo import ZoneInfo
import importlib.util as _vt_ilu   # ANLAGE_ROLLEN_V1 (V103): Rollen statt Namen -- ent('<schluessel>') aus basis/anlage.py neben dieser Datei
def _vt_absicht_fehler(grund, version=None):   # ABSICHT_FEHLER_V1 (V129, 28.11.2026, Buendel e0312c)
    """ABSICHT_FEHLER_V1: die Absicht eines scharfen Laufs, der ohne Plan endet (Lade-Fehler, unbekanntes Ziel, jeder FEHLER-Weg von main): status FEHLER,
    echter Zeitstempel, keine Stellwege -- sie ueberschreibt die alte, nie bleibt eine alte OK-Absicht bis zu ihrer Frist liegen (Leser: status UND
    plan_status OK UND frisch, sonst Normalzustand; basis/treiber.py absicht_lesen). Dieselben Felder wie absicht_bilden (vt_08). -> dict, wirft nie."""
    g_ = str(grund).replace('\n', ' ')
    return {'fassung': 'ABSICHT_V1', 'verteiler': version, 'stand': dt.datetime.now(ZoneInfo('Europe/Berlin')).isoformat(timespec='seconds'),
            'status': ('FEHLER: kein Plan -- %s' % g_)[:200], 'plan_status': ('FEHLER: %s' % g_)[:200], 'stellwege': {}}


def _vt_absicht_fehler_schreiben(grund, version=None, anlage=None):   # ABSICHT_FEHLER_V1 (V129)
    """ABSICHT_FEHLER_V1 ohne die Teile (sie liessen sich nicht laden, oder basis/anlage.py fehlt): wie absicht_ausgeben (vt_08) -- ~/verteiler/absicht.json
    atomar und der eigene Sensor unavailable (Entity aus dem Katalog, ohne Katalog nur die Datei; HASS_URL/HASS_TOKEN aus der Umgebung). -> eine Zeile,
    wirft nie."""
    teile = []; ab = _vt_absicht_fehler(grund, version)
    try:
        pf = os.path.join(os.path.expanduser('~'), 'verteiler', 'absicht.json')
        with open(pf + '.neu', 'w', encoding='utf-8') as fh:
            json.dump(ab, fh, ensure_ascii=True, sort_keys=True); fh.write('\n'); fh.flush(); os.fsync(fh.fileno())
        os.replace(pf + '.neu', pf)
        teile.append('absicht.json %d B' % os.path.getsize(pf))
    except Exception as e_:
        teile.append(('Datei FEHLER %s: %s' % (type(e_).__name__, e_))[:120])
    try:
        import urllib.request
        eid = (anlage.katalog()['eintraege'].get('aus.absicht') or {}).get('eid') if anlage is not None else None
        url = os.environ.get('HASS_URL', '').rstrip('/'); tok = os.environ.get('HASS_TOKEN', '')
        if not (eid and url and tok):
            raise RuntimeError('HASS_URL/HASS_TOKEN oder aus.absicht im Katalog fehlt')
        body = json.dumps({'state': 'unavailable', 'attributes': dict(ab, friendly_name='Absicht (Verteiler)', icon='mdi:directions-fork')}).encode()
        rq = urllib.request.Request((str(os.environ.get('ZUSTAND_URL') or '').strip().rstrip('/') or url) + '/api/states/' + eid, data=body, method='POST', headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})   # ZUSTAND_URL_V1 (V138): auch der Fehlerweg schreibt ueber das Schreibtor der App, sonst die eigene Adresse
        with urllib.request.urlopen(rq, timeout=20) as r_:
            r_.read(); teile.append('%s HTTP %s' % (eid, r_.status))
    except Exception as e_:
        teile.append(('Sensor FEHLER %s: %s' % (type(e_).__name__, e_))[:120])
    return ' . '.join(teile)


_VT_HEIM = os.path.dirname(os.path.realpath(globals().get('__file__') or os.path.join(os.path.expanduser('~'), 'verteiler.py')))
_VT_ANLAGE_PY = next((p_ for p_ in (os.path.join(_VT_HEIM, 'basis', 'anlage.py'), os.path.join(os.path.expanduser('~'), 'basis', 'anlage.py')) if os.path.isfile(p_)), None)
try:   # ABSICHT_FEHLER_V1 (V129): ohne basis/anlage.py endet der scharfe Lauf ohne Plan -- die Absicht sagt FEHLER (nur die Datei: ohne Katalog keine Entity)
    if _VT_ANLAGE_PY is None:
        raise FileNotFoundError('basis/anlage.py fehlt neben %s und in ~/basis -- ohne sie kennt der Verteiler keine Entity' % _VT_HEIM)
    _vt_sp = _vt_ilu.spec_from_file_location('vt_anlage', _VT_ANLAGE_PY); _VT_ANLAGE = _vt_ilu.module_from_spec(_vt_sp); _vt_sp.loader.exec_module(_VT_ANLAGE)
except Exception as _vt_ae:   # ABSICHT_FEHLER_V1
    if __name__ == '__main__' and '--apply' in sys.argv:
        print('Absicht FEHLER: %s' % _vt_absicht_fehler_schreiben('basis/anlage.py: %s' % _vt_ae), file=sys.stderr)
    raise
def ent_o(schluessel):   # DINGE_NULL_V1 (V110): wie ent(), aber None statt RolleFehlt -- fuer Konstanten auf Modulebene; ein Standort ohne dieses Ding laedt den Verteiler trotzdem, der Leser der Konstante faellt auf seinen Rueckfall (ein unbekannter Schluessel bleibt ein KeyError)
    try:
        return _VT_ANLAGE.ent(schluessel)
    except _VT_ANLAGE.RolleFehlt:   # None nur, wenn am Platz der Rolle kein Ding steht; ein vorhandenes Ding ohne seine Rolle bleibt der Abbruch von V109
        try:
            pl_ = (_VT_ANLAGE.katalog()['eintraege'].get(schluessel) or {}).get('platz')
            ohne_ = isinstance(pl_, str) and not _VT_ANLAGE.hat_platz(pl_)
        except ValueError:   # fehlerhafte dinge: main meldet sie ueber dinge_fehlen() als FEHLER
            return None
        if ohne_:
            return None
        raise
hat_platz = lambda n: _VT_ANLAGE.hat_platz(n)   # DINGE_NULL_V1 (V110): steht an diesem Platz ein Ding? erst beim Aufruf aufgeloest; fehlerhafte dinge werfen (ValueError) -> FEHLER, kein Plan
ent = _VT_ANLAGE.ent; hat = lambda n: _VT_ANLAGE.hat(n)   # ANLAGE_BAUSTEINE_V1 (V106): hat('auto'|'d2'|'netzladen'), erst beim Aufruf aufgeloest (liegt beim Tausch einen Augenblick noch anlage.py V1, faellt der Fehler in die try-Bloecke: AUSFALL bzw. Netzladen FEHLER). Katalog und Zuordnung aus anlage/ neben diesem basis/ (live ~/anlage), kein sys.path-Eingriff

VERSION = 'VERTEILER_V151'   # V151 (20.12.2026, Thread 'Haushaltsgeraete automatisch starten', auf V150, BAU_2026-12-70): FERNSTART_PLAN_V1 -- ein Geraet mit ziel.modus fernstart plant wie start_planen; TEILEN_V1 -- die angemeldeten Haushaltsgeraete werden zusammen geplant, das groesste zuerst, sein Lauf geht vom PV-Ueberschuss ab. Mit hoechstens einer Anmeldung Byte fuer Byte wie V150. Rueckweg: ein --zurueck (Buendel) oder _GT_TEILEN = False in vt_09. V150 (20.12.2026, Thread 'Waermeerzeuger und Warmwasser universell', auf V149, BAU_2026-12-69 Stufe 2): WP_WW_V1 -- die Waermepumpe laedt Warmwasser mit Vorrang und den Puffer (Kennwert speicher warmwasser,puffer): Zapfung und Nachladen bis soll_c zaehlen mit dem COP-Verhaeltnis zum Bedarf an der WP, das Warmwasser bleibt im Plan auf soll_c. Ohne diese Kette rechnet der Plan Byte fuer Byte wie V149. Rueckweg: ein --zurueck (Buendel). V149 (20.12.2026, Thread 'Waermeerzeuger und Warmwasser universell', auf V148, BAU_2026-12-69 Stufe 1): WW_SPEICHER_V1 -- das Warmwasser ist ein Speicher wie der Puffer: ein Erzeuger traegt im Kennwert speicher eine Liste mit Vorrang (Solar oder Holz zuerst ins Warmwasser, der Rest in den Puffer; Heizstab im Puffer), am Warmwasser die Kennwerte volumen_l, max_c, zapf_kwh_tag, zapf_profil, personen, am Puffer zapf_kwh_tag (Kombispeicher); der Kern gibt R['ww_c'] je Viertel aus. Ohne diese Kennwerte rechnet der Plan Byte fuer Byte wie V148 (nur die Reihe ww_c ist neu). Rueckweg: ein --zurueck (Buendel). V148 (19./20.12.2026, Thread C, auf V147): QUELLE_V1 -- die Quellentemperatur im COP der Waermepumpe je Standort (Ziel wp_quelle sole|luft|ansaugluft, Rolle wp.quelle_c): sole/ansaugluft = der Fuehler unter Last, sonst fest P wp_sole_c; luft = je Viertel die Aussentemperatur des Waermeplans, aber erst mit _QUELLE_LUFT (der Guetegrad wird heute mit fester Quelle gelernt, sonst zaehlte die Kaelte doppelt) -- bis dahin fest. Ohne Rolle und mit sole (Vorgabe) Byte fuer Byte wie V147. Rueckweg: ein --zurueck (Buendel) oder _QUELLE = False in vt_02. V147 (19.12.2026, Thread C, auf V146): FRIST_V1 -- Aufgabe mit Frist (ziel.art frist, vt_09 _gt_frist): spaetestens alle N Tage ein Lauf, gelegt in den Weitblick auf die Stunden mit dem meisten Ueberschuss vor der Frist, gemerkt in ~/verteiler/frist.json. Ohne Geraet mit ziel frist wie V146. Rueckweg: ein --zurueck (Buendel) oder _FRIST = False in vt_09. V146 (19.12.2026, Thread D, auf V145): WEITBLICK_V1 -- ein Horizont ueber mehrere Tage fuer alle Leser (neues Teil vt_10_weitblick): SCHNEE_V1 die PV unter Schnee aus dem Waermeplan einmal an der Quelle (plan_pv_w, roh, plan_tage, ab der naechsten vollen Stunde), weitblick() die Tage heute bis +6 (PV, Haushalt, Ueberschuss nach dem Plan, Preis wo bekannt, Waerme aus der Temperatur, Schnee, Guete) in E['weitblick'] und knapp im Sensor der Woche, WEIT_BEDARF_V1 der Bedarf der Folgetage in WEITSICHT aus der Temperatur. Ohne weit_tage/weit_schnee im Waermeplan rechnet der Plan wie V145. Rueckweg: ein --zurueck (Buendel) oder die drei Schalter in vt_10. V145 (19.12.2026, Paket 20d, Thread C, auf V144): NACH_PREIS_V1 -- Ziel netz_fuer_wp nach_preis: der Netz-Weg von 'Holz aus bis' im ganzen Horizont offen, je Luecke gewinnt Holz nur, wenn es billiger ist (vt_01, vt_02 plane/netz_block); nie und grundbedarf rechnen Byte fuer Byte wie davor. Rueckweg: ein --zurueck (Buendel). V143 (17.12.2026, Nacht 62, BAU_2026-12-62 par. 3b/4): SCHALTER_ABBAU_V4 -- neun Schalter seit Oktober fest (PLAN_SPIEGEL, PLATZ_FAKTOR, SOLAR_PLAN, PEAK_MITTEL, PEAK_HALTEN, D2_DAEMPF, D2_SPITZE, AUTO_LADUNG, SAUNA_ANTEILIG), ihr alter Zweig und ihre Rueckweg-Faelle im Selbsttest fallen; OPT_UNTER_V1 -- die Bisektion in er_auto_frei (unter) ohne Indizieren und max-Aufruf, dieselben Ausdruecke in derselben Reihenfolge (gleiche Floats, gleiches x). Rechnung Byte fuer Byte wie V142 (Gate ein/claude/v143_gleich.py, alle Eingaenge). Rueckweg: ein --zurueck e7412c. V142 (17.12.2026, Paket 17 BAU_2026-12-61 Punkt 1, Betreiber 17.12. 14:35): NACHLADEN_FREI_V2 -- Nachladen an, Fenster bis S; NACHLADEN_HAUS_V1 -- die Nachlade-Last nur dort, wo sie den Hausakku nicht anzapft: zuerst PV-Ueberschuss des Hauses, dann die Netz-Viertel des Hauses (Hausakku haelt) ohne Waermepumpe, die guenstigsten zuerst; im Notfall unter S sofort; NACHLADEN_JETZT_V1 -- im laufenden Viertel nur die Minuten ab jetzt. Der Schutz geht vor optimierung netz. Je Wirkung ein Schalter in vt_03. Der Referenzstandort ohne Ladeschalter rechnet Byte fuer Byte wie V141 (Gate ein/claude/v142_gleich.py). Rueckweg: ein --zurueck (Buendel). V141 (16./17.12.2026, Bau 3 Nacht Teil B, BAU_2026-12-59 B und A5): DECKE_EINE_V1 (Bau 3 C1, vt_01 decke_waehlen: die Decke des Puffers = min(gelernt, Einstellung), Schalter _DECKE_EINE); SPEICHER_SCHUTZ_V1 -- jeder Speicher mit Lieferplan (Platz zusatzakku und jeder ohne Platz mit fuehrung lieferplan) liefert nie unter seine Schutzgrenze (Einstellung schutz_pct, Vorgabe 20, je Ding als Kennwert): der Plan begrenzt die Lieferung so, dass der vorhergesagte Ladestand bis zur naechsten eigenen PV-Ladung nicht unter die Grenze faellt; RUHEVERLUST_V1 -- der Ruheverlust je Speicher gelernt (~/verteiler/ruheverlust.json, Saat Kennwert ruheverlust_w, sonst die Code-Werte), D2_STANDBY rechnet damit; NACHLADEN_V1 -- faellt der vorhergesagte Ladestand vor der naechsten PV-Ladung unter die Grenze, legt der Plan die noetige Menge (bis zur Grenze, nie darueber) in die guenstigsten Viertel davor, nur mit einem eingeschalteten Ladeschalter (Geraet mit ziel.speicher) und unter netzladen_max_ct; der Ladeschalter bekommt seine Zeilen am Stellweg ding_<id> (gern/aus); Fehlerkanal 'Nachladen wirkt nicht' in delta2_status; GERAET_ZWEI_VIERTEL_V1 (A5) -- die eine Zeile eines Geraets gilt auch fuer das naechste Viertel. Je Wirkung ein Schalter in vt_03/vt_09. Rechnung sonst Byte fuer Byte wie V140 (Gate ein/claude/v141_gleich.py). Rueckweg: ein --zurueck (Buendel). V140 (15.12.2026, Paket 13 Bau 2b Strang F, Vertrag BAU2B_V1 E5/E6): EINSTELLUNG_V1 -- die Einstellungen des Standorts (Katalog einstellungen: Waermepumpe-Start, Holz-Grenze/Ueberbrueckung/Nachlegen, Puffer-Reserve, Urlaub Notgrenze/Vorheizen/Absenken, Estrich, Zusatzakku-Reserve) liest der Verteiler ueber basis.anlage.einstellung(id, lesen): Overlay der App > Regler (Rolle) > Vorgabe des Katalogs, die Gruende wie V139 (vt_01 es_lesen; Schalter _EINSTELLUNG). OPTIMIERUNG_V1 -- Ziel optimierung netz: kein Netzladen des Hausakkus, der Status nennt es einmal; kosten (Vorgabe) wie V139 (Schalter _OPT_NETZ). Der Referenzstandort ohne Overlay rechnet Byte fuer Byte wie V139 (Gate ein/claude/v140_gleich.py). Rueckweg: ein --zurueck (Buendel). V139 (12.12.2026, Bau 1 Geraetekern BAU_2026-12-51, Strang C Planer): GERAET_V1 -- die Absicht je Geraet (neues Teil vt_09_geraete.py, ein Aufruf in absicht_bilden): ein Ding mit Block geraet ohne eigenen Stellweg bekommt den Stellweg ding_<id> (heizkoerper_elektrisch aus waerme_signal.stufe: aus/gern/vorladen; luefter_abwaerme gern ab woraus.gern.export_min_kwh Einspeisung in 48 h, sonst frei; andere Vorlagen frei; zusatz rang), das Geraet am Stellweg heizkurve traegt dazu zusatz absenken (Urlaubs-Fenster genau wie urlaub.yaml) und das Wort absenken (im Fenster, ohne Anhebung); die Waermepumpe (Steller eigen) bleibt. Ohne Geraete am Standort Plan, sensor.verteiler und Absicht wie V138 (Gate ein/claude/v139_gleich.py). Rueckweg: ein --zurueck (Buendel). V138 (09.12.2026, Buendel e5512a, SCHNITT_48 Abschnitt 2, Paket 2 U2): ZUSTAND_URL_V1 -- steht ZUSTAND_URL in der Umgebung (die App, Schreiber frei), geht jedes POST /api/states/<eid> an das Schreibtor: HA.post_state (vt_01) und beide Fehlerwege ohne die Teile (_vt_absicht_fehler_schreiben, main_ladefehler); gelesen wird weiter ueber HASS_URL. PROGNOSE_APP_V1 -- mit ES_IN_APP=1 ruft prognose_schreiben (vt_04) kein influx, Status AUS. Ohne die beiden Variablen wie V137. Rueckweg: ein --zurueck e5512a. V137 (07.12.2026, Buendel e4812a, RESTPLAN P4-0): DECKEL_SPIEGEL_V1 -- der Deckel aus dem Ist am Wechselrichter (Rolle regler.gen24_soc_max, der Spiegel, den auch der Deckel-Manager als ist_max liest), das Deckel-Log nur noch als Gegenprobe und Rueckfall, wenn es hoechstens 15 min alt ist; sonst Abbruch mit Grund, nie ein eingefrorener Wert. Schalter DECKEL_SPIEGEL in vt_01 (aus = V136 Byte fuer Byte). Rueckweg: ein --zurueck e4812a. V136 (04.12.2026, Buendel e3712a 'Halten glaetten', Betreiber 04.12. 15:05 'ja bitte so machen'): HALTEN_GLATT_V1 -- mitten in einem Halteblock gibt der Plan den Akku fuer ein einzelnes Viertel nur noch frei, wenn das mehr bringt als ein Ende plus ein neuer Beginn des Haltens (HALTEN_WECHSEL_EUR = 2 x ... (gekuerzt e3812d; weitere Marken: ESTRICH_ANGEHALTEN_V1, PLANE_ENDET_V1, HALTEN_LISTE_V1, WP_ANHALTEN_V1, D2_GRUND_STATUS_V1, D2_SPITZE_GRUND_V1, B2_TOLERANZ_V1, D2_PERSPEKTIVE_V1, SCHICHT_START_V1, HEIZSTAB_WEICHT_V1, IST_ALTER_V1, URLAUB_DIREKT_V1, REST_PRUEFEN_V1, REST_FORM_HINWEIS_V1, GER_STATUS_ERSATZ_V1, FLOOR_KENNWERT_V1, PROGNOSE_REST_V1, ABSICHT_FEHLER_V1, DIREKT_PAAR_V1, NETZ_BLOCK_ZIEL_V1, SELBSTTEST_ZIEL_V1, ZIEL_GRUNDBEDARF_V1, OHNE_VORLAGE_V126, PROGNOSE_SUMME_V1, PREIS_FEST_V1, ANLAGE_V15, ABSICHT_V1, FEHLT_STANDORT_V1, ENTWURF_STATUS_V1, FLOOR_DECKEL_V1, VORLAGE_FREI_V1, ZR_DING_V1, OPT_STANDORT_V1, WEITSICHT_V1, AKKU_WEITSICHT_V1, OHNE_PLATZ_V1, SG4_TOT_V1, PAAR_KERN_V1, WAERME_LISTE_V1, GERAETE_STANDORT_V1, LAST_V1, SPEICHER_FUEHRUNG_V1, NETZLADEN_GLATT_V1, SPEICHER_SUMME_V1; die ganze Geschichte: ~/.ein/repo git log und LIESMICH) V144 (19.12.2026, Paket 20c evcc voll, Thread B): LADEPUNKTE_V1 -- ab zwei Auto-Ladepunkten in evcc rechnet der Plan jeden fuer sich (vt_03 ladepunkte_profil, eine Zeile in vt_02), R['auto_lp<n>'] und Attribut ladepunkte; mit einem Ladepunkt Byte fuer Byte wie V143 (Gate ein/claude/v144_gleich.py). V143 (17.12.2026, Nacht 62, BAU_2026-12-62 par. 3b/4): SCHALTER_ABBAU_V4 -- neun Schalter seit Oktober fest (PLAN_SPIEGEL, PLATZ_FAKTOR, SOLAR_PLAN, PEAK_MITTEL, PEAK_HALTEN, D2_DAEMPF, D2_SPITZE, AUTO_LADUNG, SAUNA_ANTEILIG), ihr alter Zweig und ihre Rueckweg-Faelle im Selbsttest fallen; OPT_UNTER_V1 -- die Bisektion in er_auto_frei (unter) ohne Indizieren und max-Aufruf, dieselben Ausdruecke in derselben Reihenfolge (gleiche Floats, gleiches x). Rechnung Byte fuer Byte wie V142 (Gate ein/claude/v143_gleich.py, alle Eingaenge). Rueckweg: ein --zurueck e7412c. V142 (17.12.2026, Paket 17 BAU_2026-12-61 Punkt 1, Betreiber 17.12. 14:35): NACHLADEN_FREI_V2 -- Nachladen an, Fenster bis S; NACHLADEN_HAUS_V1 -- die Nachlade-Last nur dort, wo sie den Hausakku nicht anzapft: zuerst PV-Ueberschuss des Hauses, dann die Netz-Viertel des Hauses (Hausakku haelt) ohne Waermepumpe, die guenstigsten zuerst; im Notfall unter S sofort; NACHLADEN_JETZT_V1 -- im laufenden Viertel nur die Minuten ab jetzt. Der Schutz geht vor optimierung netz. Je Wirkung ein Schalter in vt_03. Der Referenzstandort ohne Ladeschalter rechnet Byte fuer Byte wie V141 (Gate ein/claude/v142_gleich.py). Rueckweg: ein --zurueck (Buendel). V141 (16./17.12.2026, Bau 3 Nacht Teil B, BAU_2026-12-59 B und A5): DECKE_EINE_V1 (Bau 3 C1, vt_01 decke_waehlen: die Decke des Puffers = min(gelernt, Einstellung), Schalter _DECKE_EINE); SPEICHER_SCHUTZ_V1 -- jeder Speicher mit Lieferplan (Platz zusatzakku und jeder ohne Platz mit fuehrung lieferplan) liefert nie unter seine Schutzgrenze (Einstellung schutz_pct, Vorgabe 20, je Ding als Kennwert): der Plan begrenzt die Lieferung so, dass der vorhergesagte Ladestand bis zur naechsten eigenen PV-Ladung nicht unter die Grenze faellt; RUHEVERLUST_V1 -- der Ruheverlust je Speicher gelernt (~/verteiler/ruheverlust.json, Saat Kennwert ruheverlust_w, sonst die Code-Werte), D2_STANDBY rechnet damit; NACHLADEN_V1 -- faellt der vorhergesagte Ladestand vor der naechsten PV-Ladung unter die Grenze, legt der Plan die noetige Menge (bis zur Grenze, nie darueber) in die guenstigsten Viertel davor, nur mit einem eingeschalteten Ladeschalter (Geraet mit ziel.speicher) und unter netzladen_max_ct; der Ladeschalter bekommt seine Zeilen am Stellweg ding_<id> (gern/aus); Fehlerkanal 'Nachladen wirkt nicht' in delta2_status; GERAET_ZWEI_VIERTEL_V1 (A5) -- die eine Zeile eines Geraets gilt auch fuer das naechste Viertel. Je Wirkung ein Schalter in vt_03/vt_09. Rechnung sonst Byte fuer Byte wie V140 (Gate ein/claude/v141_gleich.py). Rueckweg: ein --zurueck (Buendel). V140 (15.12.2026, Paket 13 Bau 2b Strang F, Vertrag BAU2B_V1 E5/E6): EINSTELLUNG_V1 -- die Einstellungen des Standorts (Katalog einstellungen: Waermepumpe-Start, Holz-Grenze/Ueberbrueckung/Nachlegen, Puffer-Reserve, Urlaub Notgrenze/Vorheizen/Absenken, Estrich, Zusatzakku-Reserve) liest der Verteiler ueber basis.anlage.einstellung(id, lesen): Overlay der App > Regler (Rolle) > Vorgabe des Katalogs, die Gruende wie V139 (vt_01 es_lesen; Schalter _EINSTELLUNG). OPTIMIERUNG_V1 -- Ziel optimierung netz: kein Netzladen des Hausakkus, der Status nennt es einmal; kosten (Vorgabe) wie V139 (Schalter _OPT_NETZ). Der Referenzstandort ohne Overlay rechnet Byte fuer Byte wie V139 (Gate ein/claude/v140_gleich.py). Rueckweg: ein --zurueck (Buendel). V139 (12.12.2026, Bau 1 Geraetekern BAU_2026-12-51, Strang C Planer): GERAET_V1 -- die Absicht je Geraet (neues Teil vt_09_geraete.py, ein Aufruf in absicht_bilden): ein Ding mit Block geraet ohne eigenen Stellweg bekommt den Stellweg ding_<id> (heizkoerper_elektrisch aus waerme_signal.stufe: aus/gern/vorladen; luefter_abwaerme gern ab woraus.gern.export_min_kwh Einspeisung in 48 h, sonst frei; andere Vorlagen frei; zusatz rang), das Geraet am Stellweg heizkurve traegt dazu zusatz absenken (Urlaubs-Fenster genau wie urlaub.yaml) und das Wort absenken (im Fenster, ohne Anhebung); die Waermepumpe (Steller eigen) bleibt. Ohne Geraete am Standort Plan, sensor.verteiler und Absicht wie V138 (Gate ein/claude/v139_gleich.py). Rueckweg: ein --zurueck (Buendel). V138 (09.12.2026, Buendel e5512a, SCHNITT_48 Abschnitt 2, Paket 2 U2): ZUSTAND_URL_V1 -- steht ZUSTAND_URL in der Umgebung (die App, Schreiber frei), geht jedes POST /api/states/<eid> an das Schreibtor: HA.post_state (vt_01) und beide Fehlerwege ohne die Teile (_vt_absicht_fehler_schreiben, main_ladefehler); gelesen wird weiter ueber HASS_URL. PROGNOSE_APP_V1 -- mit ES_IN_APP=1 ruft prognose_schreiben (vt_04) kein influx, Status AUS. Ohne die beiden Variablen wie V137. Rueckweg: ein --zurueck e5512a. V137 (07.12.2026, Buendel e4812a, RESTPLAN P4-0): DECKEL_SPIEGEL_V1 -- der Deckel aus dem Ist am Wechselrichter (Rolle regler.gen24_soc_max, der Spiegel, den auch der Deckel-Manager als ist_max liest), das Deckel-Log nur noch als Gegenprobe und Rueckfall, wenn es hoechstens 15 min alt ist; sonst Abbruch mit Grund, nie ein eingefrorener Wert. Schalter DECKEL_SPIEGEL in vt_01 (aus = V136 Byte fuer Byte). Rueckweg: ein --zurueck e4812a. V136 (04.12.2026, Buendel e3712a 'Halten glaetten', Betreiber 04.12. 15:05 'ja bitte so machen'): HALTEN_GLATT_V1 -- mitten in einem Halteblock gibt der Plan den Akku fuer ein einzelnes Viertel nur noch frei, wenn das mehr bringt als ein Ende plus ein neuer Beginn des Haltens (HALTEN_WECHSEL_EUR = 2 x ... (gekuerzt e3812d; weitere Marken: ESTRICH_ANGEHALTEN_V1, PLANE_ENDET_V1, HALTEN_LISTE_V1, WP_ANHALTEN_V1, D2_GRUND_STATUS_V1, D2_SPITZE_GRUND_V1, B2_TOLERANZ_V1, D2_PERSPEKTIVE_V1, SCHICHT_START_V1, HEIZSTAB_WEICHT_V1, IST_ALTER_V1, URLAUB_DIREKT_V1, REST_PRUEFEN_V1, REST_FORM_HINWEIS_V1, GER_STATUS_ERSATZ_V1, FLOOR_KENNWERT_V1, PROGNOSE_REST_V1, ABSICHT_FEHLER_V1, DIREKT_PAAR_V1, NETZ_BLOCK_ZIEL_V1, SELBSTTEST_ZIEL_V1, ZIEL_GRUNDBEDARF_V1, OHNE_VORLAGE_V126, PROGNOSE_SUMME_V1, PREIS_FEST_V1, ANLAGE_V15, ABSICHT_V1, FEHLT_STANDORT_V1, ENTWURF_STATUS_V1, FLOOR_DECKEL_V1, VORLAGE_FREI_V1, ZR_DING_V1, OPT_STANDORT_V1, WEITSICHT_V1, AKKU_WEITSICHT_V1, OHNE_PLATZ_V1, SG4_TOT_V1, PAAR_KERN_V1, WAERME_LISTE_V1, GERAETE_STANDORT_V1, LAST_V1, SPEICHER_FUEHRUNG_V1, NETZLADEN_GLATT_V1, SPEICHER_SUMME_V1; die ganze Geschichte: ~/.ein/repo git log und LIESMICH)
# V110 (11.11.2026, Block U1b): DINGE_NULL_V1 -- der Eingang rechnet mit dem, was der Standort hat: fuer einen Platz ohne Ding (basis.anlage.hat_platz: hausakku, waermepumpe, puffer, warmwasser/heizstab, holzkessel, pv) setzt dinge_null() die neutralen Eingaenge, statt zu lesen (Groesse null, im Status genannt, kein AUSFALL); jedes vorhandene Ding liest lese_eingaenge so hart wie V109, ein Standort mit allen Dingen (Referenzstandort) geht denselben Weg wie V109. Rueckweg: ein --zurueck e1111b.
# V109 (10.11.2026, Block APP-2): ZIEL_V1 -- der Verteiler liest beim Start das Ziel des Standorts ziele.netz_fuer_wp (basis.anlage.ziel); 'nie' rechnet wie V108, jeder andere Wert ist FEHLER wie ein unlesbarer Eingang (kein Plan, fail-safe), nie ein stiller Rueckfall -- der Haken fuer den Ziel-Regler (E6), nicht der Regler; LADEFAKTOR_FEST_V1 -- lese_z4b fragt regler.byd_ladefaktor nicht mehr (den Helfer gibt es in HA nicht, Div. 350; die Marge faellt ohne Band wie bisher auf 1,3); die Rueckweg-Kommentare der Teile nennen v109 . V108 (09.11.2026, Betreiber 15:48 'der plan soll halt flexibler und realistischer werden', 15:51 'robust ... nicht wuchern'): PV_LIVE_V1 -- die Plan-PV von heute folgt der PV-Leistung der letzten 6 min (Rolle pv.w, 5 von 6 min) statt dem Zaehler vor 30-75 min: die laufende Stunde voll, danach abklingend mit 4 h, nach oben nie ueber gemessen + 10 %; der Tagesfaktor (PV_HEUTE) folgt dem gemessenen Tag zur Haelfte in beide Richtungen, hoechstens 1,0; Mitschnitte 45 statt 14 Tage; Rueckrechnung 26.10.-09.11. (621 Laeufe, PV je Minute): Fehler naechste 2 h -16 %, 30 min -30 %, Schieflage -14 % -> -2 % . V107 (09.11.2026, Betreiber 14:46/14:50): PV_JETZT_V1 -- die Plan-PV der laufenden Stunde folgt zur Haelfte, die der naechsten zu einem Viertel (gemessen 11.10.-08.11.) dem Verhaeltnis gemessen / Rohprognose der letzten ~45 min (beide Richtungen: nach unten bis 0, nach oben nie ueber die gemessene Leistung + 10 %; unter 1 kWh Licht im Fenster nur anteilig; ab 150 min der bisherige Faktor; ~/verteiler/pv_jetzt.json, nur scharfe Laeufe merken). V106 (09.11.2026, Zielbild E2, erster Teil): ANLAGE_BAUSTEINE_V1 -- Auto, Zusatzakku (Delta 2) und Netzladen sind Bausteine, die ein Standort haben kann oder nicht (~/anlage/anlage.json bausteine, basis/anlage.py V2 hat()); ohne Auto bzw. Delta 2 liest der Verteiler sie nicht (Status 'AUS: ...' statt AUSFALL), ohne Netzladen plant er keine Netzladung; fuer Referenzstandort sind alle drei an, Rechnung unveraendert . V105 (09.11.2026, OPTIMIEREN 4 Schritt 1): SCHALTER_ABBAU_V3 -- EINGANG_LETZT URLAUB URLAUB_HAUS fest (abgenommen: Div. 343 b0811a, ein Urlaub und die Rueckkehr); Rechnung unveraendert . V104 (09.11.2026, Betreiber 10:53/10:56 'praxisnaeher', 'die cent zaehlen auch - ja wir machen das so'): EINSCHALTEN_V1 -- die Sterne nur noch heute und morgen; je Startzeit Sterne, wenn ein ganzer Lauf ohne Netz geht (3 = zwei, 2 = anderthalb, 1 = einer), sonst der Euro-Betrag (Netz des Laufs je Viertel x Tibber-Preis); Alltagsgeraete 06:00-21:45 in fuenf Bloecken, die Sauna wie bisher; Attribut sterne + eur/z/j/bloecke; Schalter EINSCHALTEN in vt_07; Steuerplan unveraendert . V103 (09.11.2026, OPTIMIEREN 4 Schritt 3 = Zielbild E1): ANLAGE_ROLLEN_V1 -- keine Entity mehr in einer Code-Zeichenkette; jede kommt ueber ent('<schluessel>') aus ~/anlage/katalog.json (Rollen, eigene Regler und Ausgaben, HA-Ableitungen) und ~/anlage/anlage.json (Zuordnung dieses Standorts, basis/anlage.py); Rechnung unveraendert (Syntaxbaum mit aufgeloesten Schluesseln gleich V102) . V102 (08.11.2026, b0811i, OPTIMIEREN 4 Schritt 1): SCHALTER_ABBAU_V2 -- AKKU_WEITSICHT BASIS_AUTO D2_NAECHSTES fest (abgenommen: V79-Woche 30.10., Basis 05./07.11., Delta-2-Wechsel 08.11. 15:46); der Schalter in HA input_boolean.haus_basis_auto bleibt; Rechnung unveraendert . V101 (08.11.2026, b0811h, OPTIMIEREN 4 Schritt 1): SCHALTER_ABBAU_V1 -- 13 im Echtfall abgenommene Schalter fest im Code (DECKE_KERN LAUF_LIVE GUETE_KERN HOHE_LAST MINLAUF_AKKU AKKU_REICHT_V2 GRENZ_FREIGABE NETZLADEN KLARTEXT_VOLL TIBBER_ZWISCHEN D2_BALKON HAUS_VOR_WP GRUND_POSTEN), ihr alter Zweig und ihre Rueckweg-Faelle fallen mit; Rechnung unveraendert . V100 (08.11.2026, b0811b, Div. 341): AUFHEIZ_HALT_V1 -- eine laufende Anhebung haelt ueber eine Stunde ohne Bedarf am Fensterstart (03:06: Waermeplan Stunde 03 = 0; laufend gilt 'ohne Bedarf' erst ueber das ganze 4-h-Fenster) und ueber einen HA-Neustart (der Vorplan 'an' zaehlt als laufend -> Stoppgrenze normal statt Startgrenze normal - 0,5); Schalter AUFHEIZ_HALT in vt_02 . V99 (08.11.2026, b0811a, Div. 343): EINGANG_LETZT_V1 -- ein einzelner unlesbarer HA-Messwert (unknown, unavailable, HTTP) kommt aus dem letzten guten Lesen (~/verteiler/eingang_letzt.json, nur ein scharfer Lauf schreibt), hoechstens 20 min alt (Regler 24 h; der BYD-Ladezustand nie); der WW-Fuehler bis 60 min, danach gilt das WW als voll (Heizstab nur fuer den Abfluss) statt Abbruch; ohmpilot_leistung nicht mehr gelesen; Attribut eingang_ersatz; Schalter EINGANG_LETZT in vt_01 . V98 (05.11.2026, K-12): D2_NAECHSTES_V1 -- delta2 traegt das naechste Viertel ('naechstes' = t, auftrag, leistung_w), der EcoFlow-Manager v3.11 nimmt es um :01, wenn es sein laufendes Viertel ist (vorher galt bis :06 der Auftrag des abgelaufenen Viertels); Schalter D2_NAECHSTES in vt_03 . V97 (05.11.2026, Div. 339): FEST_LAEUFT_V1 -- welcher Lauf der angemeldete ist, entscheidet fuer laeuft und gelaufen dieselbe Regel: Ende (bisher) nach fruehestens - 5 min (B4) und Beginn nicht vor der Anmeldung - 5 min; ein anderer Lauf nimmt der Anmeldung die Reserve nicht, sein Rest steht daneben im Plan; vt_06. V96 (04.11.2026 abends, Div. 335): FEST_ANZEIGE_V1 -- ein angemeldetes Geraet, das laeuft oder seit der Anmeldung gelaufen ist, traegt fest_quelle/fest/laeuft/gelaufen in geraete.<Geraet> und in den Sternen; Karte 'Diese Woche', Geraete-Popup und Einschalt-Kachel sagen 'laeuft' bzw. 'fertig HH:MM' statt der Empfehlung; geraete_text nennt sie nicht mehr; der Plan rechnet wie V95, vt_05/vt_07. V95 (04.11.2026, Betreiber 16:18 'holz erst unter muesste anders aussehen', 'A' + '1,0 K'): HOLZ_HAUS_V1 -- die Holz-Grenze ist 'Haus normal' - 1,0 K am Hausmittel (Abluft), die Raum-Vorschau rechnet mit dem Hausmittel; das EG bleibt Obergrenze; Hausmittel unlesbar -> wie V94 (EG gegen holz_raum_min_c). V94 (04.11.2026, Div. 328, Betreiber 12:10 'ja A'): AUFHEIZ_V3 -- das Aufheizen misst das Haus am Mittel aller Raeume (Abluft) gegen den Regler input_number.haus_mittel_normal_c wie der Waermeplan (an unter normal - 0,5 K, bis normal; das EG nur als Obergrenze), vt_01/vt_02. BASIS_AUTO_V1 (Betreiber 14:14 'bitte B jetzt') -- die Schieber-Basis folgt dem Hausmittel der letzten 24 h (+/- 10 % ausserhalb +/- 0,3 K, hoechstens einmal je 24 h, -40..60); urlaub.yaml schreibt sie mit Schalter input_boolean.haus_basis_auto, vt_02. V93 (04.11.2026, Div. 334, Betreiber 07:46 'jap' zu A): ANGEMELDET_FEST_V1 -- ein angemeldetes Alltagsgeraet steht fest im Plan (Profil ab der Empfehlung des Vorplans; vorbei und nicht gestartet -> spaetestens; laeuft -> der Rest; gelaufen -> nichts), vt_06; STERNE_FENSTER_SONNE_V1 -- das Startfenster = wo dieselben Sterne gelten (Betreiber 10:01), vt_07. V92 (04.11.2026, Betreiber 'frueh oder abend oder mittag?', 'ja A'): STERNE_FENSTER_V1 -- je Feld das Startfenster (fe) und der direkte PV-Anteil (pv), vt_07. V91 (04.11.2026, Betreiber 03.11. abends 'B bitte'): STERNE_V1 -- frei ohne Netz je Tag und Sterne je Geraet (vt_07_sterne.py, Attribut sterne in sensor.verteiler_woche)
# V90 (03.11.2026, b0311s, Betreiber 03.11. 11:47 'dann a'): AKKU_VOR_WP_V2 -- Z3-Felder wp_stopp_akku/_naechste ('ja': der Plan haelt die WP aus, weil der Akku zuerst fuer Abend und Nacht laedt); die Stop-Vorlage in HA stoppt damit auch eine laufende WP. V89 (03.11.2026, b0311v, Betreiber 03.11. 09:08 'eigentlich ist kein netzbezug mein hoechstes ziel' / 09:11 'dann bau mal bitte'): AKKU_VOR_WP_V1 -- Schritt 2 laedt den Akku erst bis zum Bedarf fuer Abend, Nacht und Morgen (rueckwaerts gerechnet, PV p25, bis zur naechsten Ladung, hinter dem Plan-Ende RESERVE_WEIT), dann bekommt die WP den Ueberschuss; Pflicht-Viertel wie V88. V88 (01.11.2026, b0111b, Betreiber 01.11. 10:37 / 11:35 'ja machen wir so'): HOLZ_D_V2 -- die Holz-Grenze folgt dem Vorlauf-Soll der ETA (Kurve live, gedaempfte Aussentemperatur, Schieber) + Reserve (Stellschraube, 4 K); AUFHEIZ_V2 -- Aufheizen nur, wenn Puffer oben das angehobene Soll + Reserve traegt, 5 kW Mehrabnahme. V87: (31.10.2026, b3110f, Betreiber 31.10. 20:53 'ja das geht alles gerne - wir wollen ja das maximale rausholen'): AUFHEIZ_V1 -- liegt das Haus 1 K unter normal (Estrich-Obergrenze - 1 K) und traegt der Puffer 4 h lang 3 kW mehr ueber der Holz-Grenze, sagt das Attribut estrich 'an +60' (Aufheizen mit hoeherem Vorlauf, aus ab normal - 0,5 K) . ESTRICH_WP_V1 -- 'an +40' auch, solange die WP laeuft (die Waerme geht direkt ins Haus, der Puffer bleibt kuehler); der Plan rechnet wie V86 . V86 (31.10.2026, b3110d, Div. 317 (d)): STOPP_SETZ_V1 -- nach einem kalten Stopp folgt der Platz 60 min lang dem Dreiklang, der sich erst setzt (31.10. 14:30: 81,5 -> 64,5 kWh in 25 min) . PLATZ_ANKER_V1 -- der am kalten Stopp gemessene Platz bekommt den Kern-Faktor nicht (14:36: Plan-Puffer 95,5 statt 72,5) . V85 (31.10.2026, b3110b, Betreiber 31.10. 14:56 'ja A'): URLAUB_ESTRICH_V1 -- die Estrich-Anhebung auch im Urlaub (abgesenkt): Bedarfs-Pruefung mit dem Bedarf ohne Absenkung, ohne EUR-Schwelle (Ueberschuss bei stehender WP statt Einspeisung); urlaub.yaml hebt auf den Wunsch vor dem Urlaub + 40 an; der Plan rechnet wie V84 . V84 (30.10.2026, b3010c, Betreiber 30.10. 18:29/18:35): HK_AUS_ZEIGEN_V1 -- die Absenk-Viertel ohne Hauskreis als Spannen im Plan-Attribut hk_aus (nur Plan-Datei); der Zeitstrahl zeigt den Hauskreis dort aus statt der Pumpen-Vorhersage des Waermeplans; der Plan rechnet wie V83 . V83 (30.10.2026, b3010a, Betreiber 30.10. 08:17/08:25/08:30): RESERVE_WEIT_V1 -- die Reserve des Haushalts (WP und Auto) rechnet ueber das Plan-Ende bis zur naechsten Aufladung (Tagesprognose x Band, Profil, hoechstens 4 Tage); URLAUB_HK_AUS_V1 (Div. 325) -- abgesenkt zieht der Hauskreis ab 3 C nichts (in einer Urlaubswoche gemessen: der Puffer fiel nur um den Stehverlust) . V82 (29.10.2026, b2910g, Betreiber 29.10. 16:34 'b', 18:18, 18:21, 18:26): ESTRICH_SPEICHER_V1 -- der Estrich als Speicher: sieht der Plan in den naechsten 2 h Einspeisung bei stehender WP (satt, Schranke) und bringt die Waerme im Estrich mehr als die Einspeisung, sagt das Attribut estrich 'an +40 ...'; urlaub.yaml hebt den Haus-Wunsch so weit an (der eine Schreiber des Wunsches). Wert = Waerme x Rest nach tau bis zur ersten Waerme, die etwas kostet (Holz, Netz, sonst Horizontende) x deren Preis + COP-Posten; Kosten = Waerme / COP x Einspeisung; nur bis input_number.estrich_raum_max_c (23 C). Der Plan rechnet ohne die Anhebung . V81 (29.10.2026, b2910f, Betreiber 29.10. 16:34 'a'): URLAUB_OHNE_FUELLEN_V1 -- im Urlaub fuellt das Vorheizen den Puffer nicht mehr aus dem Netz an die Decke (URLAUB_FUELL_MAX 0): das Haus wird ab vorheiz_ab warm (urlaub.yaml), Netz fuer die WP nur, wenn der Puffer vor der Ankunft unter die Holz-Grenze fiele (der Luecken-Weg von NETZ_WP_V1 bleibt); Plan 29.10. 16:21: 22,8 kWh / 11,05 EUR Netz nur fuer 'Puffer bei Ankunft 131/151', bei 101 kWh im Puffer am Vorheiz-Beginn; nach der Ankunft gilt Holz bzw. Sonne wie sonst (Holz ~1-2 EUR je Ladung, Betreiber 20.10.) . V80 (23.10.2026, b3110a): SCHALTER_RAUS_V2 -- die 16 abgenommenen Schalter samt altem Zweig weg (DROSSEL_IM_PLAN, HL_AUTO_ABZUG, ER_SCHNELL, MERKEN, LAST_LIVE, LIVE_ROBUST, EINE_RESERVE, DECKEL_LUECKE, PROGNOSE_INFLUX, OPT_SCHNELL, LAUF_HALTEN, GEDAECHTNIS, MITSCHNITT, UEBERBRUECKUNG_PREIS, STELLSCHRAUBEN an; BRUECKE_KOMFORT aus), dieselbe Rechnung; PRUEF_UHR_V1 (Div. 318) -- der Selbsttest laeuft auf fester, mitlaufender Uhr . V79 (23.10.2026, Betreiber: Akku-Endwert c): AKKU_WEITSICHT_V1 -- eine kWh im Akku am Horizontende ist so viel wert, wie die Sonne der 24 h danach sie nicht ohnehin braechte: r x Einspeisung + (1 - r) x eta x Mittelpreis, r = Anteil einer kWh mehr, der in den 24 h nach dem Horizont als Einspeisung herauskommt, bevor der Akku leer laeuft (stuendlich nachgerechnet); vorher immer eta x Mittelpreis -- der Optimierer hielt den freien Akku voll, statt die WP aus ihm laufen zu lassen . V78 (23.10.2026, Betreiber 07:47): URLAUB_HAUS_V1 -- im Urlaub ab dem echten Beginn bis zur Ankunft rechnet der Haushalt mit der Grundlast (Minimum des Kern-Profils) und ohne Reserve fuer erwartete Geraete; ohne Urlaub rechnet der Plan wie V77 . V77 (23.10.2026, Div. 304, Betreiber 23.10. O1 c): GRUND_POSTEN_V1 -- hinter 'spaeter guenstiger' steht der Posten der Bewertung, der den Ausschlag gibt, in Worten und seiner Einheit (z. B. 'Akku in 48 h 9 kWh voller', 'spart 3 Starts'), nie Euro; nur der Text im ersten Viertel, der Plan rechnet wie V76 . V76 (23.10.2026, Nacht-Audit, Div. 303): ATTR_SCHLANK_V1 -- nach HA nur, was dort gelesen wird: die Plan-Reihen ohne Leser (soc_h, haushalt_h, akku_aus_h, unten_h, pv_h, akku_ein_h, export_h, netz_h, ohm_h, wp_el_h) und je Geraet die Felder ohne Leser bleiben in Plan-Datei und Terminal (die Reihen ausser unten auch im Influx-Bucket prognose); das Ventil ATTR_WEG muss nicht mehr je Lauf deckel_grund, z4b, wp_peak ... abwerfen . PRUEF_FEST_V1/V2 -- der Selbsttest rechnet ohne Zeitbremsen (die Bremsen selbst mit 0 s geprueft) und suche2/mitte mit festem Datum; FEHL-Namen fuer das Gate des Installers . der Plan rechnet wie V75 . V75 (22.10.2026, BAU_URLAUB, Betreiber 22.10. 14:38-17:30): URLAUB_V1 -- 'Urlaub bis' (input_datetime.urlaub_bis): kein Holz bis zur Ankunft, das Haus abgesenkt (urlaub.yaml schreibt den Wunsch -100), die WP aus Ueberschuss; Netz nur als Notblock unter der Notgrenze (input_number.urlaub_notgrenze_c, Raum-Vorschau) und im Vorheizen vor der Ankunft (input_number.urlaub_vorheiz_h, mindestens; Puffer an die Decke, zuerst Sonne); 'Urlaub ab' (input_datetime.urlaub_ab, Betreiber 22.10. 19:18/19:20): bis Beginn - input_number.urlaub_auslauf_h (6 h) normal (Holz, kein Netz), der Plan baut aber keinen Vorrat fuer die Abwesenheit auf; Attribut urlaub; Datum nicht aktiv -> wie V74 . V74 (22.10.2026, Div. 317): STOPP_PLATZ_V2 -- am kalten WP-Stopp gilt der Platz aus dem Dreiklang auch, wenn er groesser ist als die Bilanz (V71 nahm ihn nur zum Verkleinern; 21.10. 18:21 sah der Plan den Puffer danach ~31 kWh zu voll) . V73 (21.10.2026, Betreiber 18:06): Z4_WAERME_V1 -- das Ladeziel nimmt eine hoehere Stufe, wenn sie der WP am Abend Waerme aus dem Akku gibt, die sonst Heizstab oder Einspeisung bekommen (bewertet wie bewerte(): Netz, Einspeisung, Verschleiss, Starts, Holz, Defizit, Heizstab, Puffer am Horizontende mit dem Endwert der Weitsicht; kleinste Stufe in 5 ct, ab 10 ct) . V72 (21.10.2026, BAU_HOLZ_NETZ 3, Betreiber 21.10. 11:30): NETZ_WP_V1 -- 'Holz aus bis' (input_datetime.holz_aus_bis): bis dahin keine Holz-Ladung, jede Luecke schliesst ein Pflicht-Block der WP aus dem Netz im billigsten Viertel vor der Frist (PV zuerst, der Akku haelt); Datum nicht aktiv -> wie V71, Attribute wp_netz, wp_freigabe_netz/_naechste . V71 (21.10.2026, BAU_HOLZ_NETZ 2, Betreiber 20.10. 18:16/18:27): HOLZ_BRUTTO_V1 -- eine Ladung deckt das Haus mit (~95 kWh brutto im Oktober, 76 netto in den Puffer; der laufende Abbrand zieht den Bedarf nicht mehr doppelt ab) . PREIS_GETRENNT_V1 -- waerme_wert_eur_kwh 0,15 je kWh (vorher opt_holz_eur_kwh) + holz_gang_eur 2 EUR je Ladung . BRUECKE_MAX_V1 -- die Ueberbrueckung dauert hoechstens holz_bruecke_max_h (Vorgabe 6 h), danach Holz ab Streckenbeginn; BRUECKE_KOMFORT_V1 gebaut, aus . STELLSCHRAUBEN_V1 -- Ueberbrueckung, Nachlegen ab/bis und WP-Startkosten als Regler in HA (input_number, stellschrauben.yaml), sonst Code-Werte mit Grund . STOPP_PLATZ_V1 -- am kalten Stopp kein Phantom-Puffer mehr (Platz >= Decke - Dreiklang) . V70 UEBERBRUECKUNG_PREIS_V1 (20.10.2026): Waerme, die der Plan-Puffer nicht liefern kann (das Haus zehrt von seiner Masse), kostet in der Bewertung wie Holz -- die Traegheit ueberbrueckt, sie spart nicht (Betreiber 20.10.). V69 WEITSICHT_V1 + MITTE_V1 (20.10.2026): der Endwert der Puffer-Waerme aus den drei Tagen nach dem Horizont (W_RICHTUNG 'hoch': nie unter 0,08 -- Betreiber 12.10. eigene PV lieber ins Haus als einspeisen) und jeder Wunsch als Mittel ueber drei PV-Zukuenfte ab morgen, Faktoren aus dem gelernten Band (~/lernen.py LERNEN_V1, ~/modell/lernen.json, lern_block); SUCHE2_V1 gebaut, aus. Seit 19.10. im V68-Baum: LAUF_HALTEN_V1, GEDAECHTNIS_V1, PLAN_SCHNELL_V1, EINGANG_MITSCHNITT_V1 . V68 HOLZ_LADUNG_V1 (18.10.2026): Holz nur als ganze Ladung (6 h x 12,7 kWh, Median 89 Abbraende), nur wenn der Puffer nach der Ueberbrueckung noch 2 h unter der Holz-Grenze bliebe; die Ueberbrueckung gilt nur bei Wohnhaus >= 20,5 C; Nachlegen 07-20 Uhr (Betreiber 18.10.: 'nur wenn wirklich perspektivisch nix kommt') . V67 D2_STANDBY_V1 (17.10.2026): die Delta 2 rechnet ihren Ruheverlust beim Warten ein (7,4 W, ueber 80 % 12,6 W, gemessen 25.09.-16.10.) und liefert frueher, wenn das spaetere teurere Viertel nach dem Verlust weniger bringt . V66 SCHALTER_RAUS_V1 + TOT_RAUS_V1 + KERN_EINMAL_V1 (17.10.2026, UMBAU 5.4/5.6/5.7): dieselbe Rechnung (104 Mitschnitt-Laeufe byte-gleich) -- die Schalter fuer Holz-D, PV-Faktor und P_th-Decke samt altem Zweig weg (Abnahme erledigt), eine tote Funktion weg, drei Nur-Test-Helfer im Selbsttest, ~/modell/parameter.json einmal je Lauf statt siebenmal . V65 ER_SCHNELL_V1 + MERKEN_V1 (16.10.2026, Div. 307): dieselbe Rechnung, ~4x schneller -- die Bisektion in er_auto_frei bricht ab, sobald die Antwort feststeht; haus_pfad_frei, Tibber-Viertel und Holz-Grenze rechnen gleiche Eingaben einmal je Lauf. Bei gleicher Zahl Bewertungen byte-gleich (104 Mitschnitt-Laeufe); live schafft der Optimierer in seinen 8 s mehr Bewertungen . V64 MINLAUF_AKKU_V1 (16.10.2026): ein WP-Start braucht PV plus freien Akku fuer den ganzen Mindestlauf, nicht nur fuer das erste Viertel (16.10. 08:06: 0,6 kWh frei fuer 2 x 0,375 kWh -> 20 min Lauf, harter Stopp an der Akku-Reserve) . V63 AKKU_REICHT_V2 + PV_HEUTE_V1 + Z4_VERSICHERUNG_V1 (15.10.2026): die Akku-Kachel rechnet die Nacht auch im letzten Lade-Viertel; die Plan-PV fuer den Rest von heute folgt dem gemessenen Tag (nur nach unten); das Ladeziel kauft eine hoehere Stufe, wenn sie den schlechten Tag (PV p10) billiger macht als sie kostet . V62 PLATZ_VOLL_V1 + TRAEG_V1 (14.10.2026): der Plan sieht den Puffer bis 0 (rmax = Decke statt Decke - Holz-Grenze; vorher endete der Plan-Puffer auf der Holz-Grenze, das Holz-Signal konnte aus dem Messwert nie 'jetzt' sagen) und das Haus ueberbrueckt bis TRAEG_H Stunden unter der Holz-Grenze, bevor Holz gemeldet wird (Betreiber 14.10.: 'die traegheit des hauses ... als ueberbrueckung fuers rauszoegern von holz wenn wp noch kommt') . V61 WP_PEL_V1 (13.10.2026): wp_p_el_w -- die P_el-Kennlinie des Plans fuer HA (der Leistungs-Sensor des Modells) statt einer zweiten Formel . V60 PLAN_SPIEGEL_V1 (13.10.2026): grundlast_plan, waerme_morgen, waerme_signal -- die Zahlen des Plans fuer HA-Leser (Bad-HK, Morgen-Bilanz, Kacheln) statt eigener Nebenrechnungen . V59 D2_DAEMPF_V1 + D2_SPITZE_V1 (12.10.2026): die Delta 2 liefert mit der Leistung, die das Haus im Viertel braucht (100-W-Stufen, nie ueber der Last), und haelt dem Hausakku vor der Sonne 1 kWh fuer Spitzen frei . V58 LAUF_LIVE_V1 (12.10.2026): die Mindestlaufzeit zaehlt ab dem echten SG4-Start, nicht ab dem Planstart (12.10. lief die WP 17:00-19:33 aus dem Akku, weil jeder Plan sie fuer frisch gestartet hielt) . V57 GUETE_KERN_V1 (12.10.2026): der Guetegrad des Kennfelds aus dem Kern (ISG-Waerme / 3EM-Strom, OK erst ab n >= 5), sonst der Helfer; COP-Untergrenze 2,0 . V56 Z4_HOLZ_V1 (12.10.2026): das Ladeziel zaehlt auch das Holz in 48 h (der Akku traegt die WP am Abend) . V55 D2_BALKON_V1 (11.10.2026): Delta 2 'Sonne danach' auch aus der Balkon-Prognose Ost . V54 TAKT_V2 (11.10.2026): Last-live-Fenster die letzten 6 min im laufenden Viertel (LIVE_FENSTER_MIN 15 -> 6) -- um :06 gleich, in Laeufen des Abweichungs-Ausloesers (takt.py) die gemessene Regel

# ---------------- Schalter (E1 = A: alle hier, in der Reihenfolge der alten Datei) ----------------
# V143 SCHALTER_ABBAU_V4: PLAN_SPIEGEL, PLATZ_FAKTOR, SOLAR_PLAN, PEAK_MITTEL, PEAK_HALTEN, D2_DAEMPF, D2_SPITZE, AUTO_LADUNG, SAUNA_ANTEILIG fest (Rueckweg ein --zurueck e7412c).
PLATZ_VOLL = True     # PLATZ_VOLL_V1 (14.10.2026): Rueckweg sed -i 's/^PLATZ_VOLL = True/PLATZ_VOLL = False/' ~/verteiler.py -- rmax wieder Decke - Holz-Grenze wie V61
HOLZ_LADUNG = True    # HOLZ_LADUNG_V1 (18.10.2026): Rueckweg sed -i 's/^HOLZ_LADUNG = True/HOLZ_LADUNG = False/' ~/verteiler.py -- Holz fuellt je Viertel die Luecke wie V67
TRAEG = True          # TRAEG_V1 (14.10.2026): Rueckweg sed -i 's/^TRAEG = True/TRAEG = False/' ~/verteiler.py -- Holz sofort unter der Grenze wie V61
PV_HEUTE = True         # PV_HEUTE_V1 (15.10.2026): Rueckweg sed -i 's/^PV_HEUTE = True/PV_HEUTE = False/' ~/verteiler.py -- Plan-PV heute ohne den gemessenen Tag (wie V62)
PEAK_AN = True          # WP_PEAK_V1 (06.10.2026): Rueckweg sed -i 's/^PEAK_AN = True/PEAK_AN = False/' ~/verteiler.py -- Tier-1-Start sofort (wie V39)
PEAK_OPT = True         # PEAK_OPT_V1 (07.10.2026): Rueckweg sed -i 's/^PEAK_OPT = True/PEAK_OPT = False/' ~/verteiler.py -- der Optimierer darf vor die Spitze ziehen (wie V41)
HALTEN_IM_PLAN = True   # HALTEN_IM_PLAN_V1 (09.10.2026): Rueckweg sed -i 's/^HALTEN_IM_PLAN = True/HALTEN_IM_PLAN = False/' ~/verteiler.py -- Plan-Reihen chronologisch, Grenze wie V44
VOLL_HORIZONT = True    # VOLL_HORIZONT_V1 (10.10.2026): der Vorrat im Akku zaehlt bis zum naechsten Vollwerden im Plan, nicht bis zur naechsten PV-Ladung (Rueckweg sed -i 's/^VOLL_HORIZONT = True/VOLL_HORIZONT = False/' ~/verteiler.py -- Bloecke bis zur naechsten Ladung, Delta 2 bis zum naechsten PV-Ueberschuss wie V46)
ATTR_BUDGET = True      # ATTR_BUDGET_V1 (10.10.2026): Reihen gerundet nach HA, Ventil mit Liste ATTR_WEG (Rueckweg sed -i 's/^ATTR_BUDGET = True/ATTR_BUDGET = False/' ~/verteiler.py -- Reihen ungerundet, Ventil wie V47)
Z4_MORGEN_LEER = True
Z4_HOLZ = True
Z4_VERSICHERUNG = True
D2_STANDBY = True             # D2_STANDBY_V1 (17.10.2026): Rueckweg sed -i 's/^D2_STANDBY = True/D2_STANDBY = False/' ~/verteiler.py -- Liefer-Viertel ohne Ruheverlust wie V66

# ---------------- die Teile: EIN Namensraum, alte Reihenfolge ----------------
_VT_TEILE = ('vt_01_basis', 'vt_02_wasserfall', 'vt_03_ausgabe_z3_z4_z5', 'vt_04_z4b_text_abweichung', 'vt_05_geraete', 'vt_06_last_haushalt', 'vt_07_sterne', 'vt_08_absicht', 'vt_09_geraete', 'vt_10_weitblick')
_VT_ORDNER = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'verteiler_teile', 'v151')
_VT_PRUEF = os.path.join(_VT_ORDNER, 'verteiler_test.py')
_VT_LADEFEHLER = None   # ENTWURF_STATUS_V1 (V123): ein Teil, der sich nicht laden laesst (Entwurf, kaputter Standort), wird als Lauf gemeldet, nie nur als Traceback
try:
    for _vt_teil in _VT_TEILE:
        _vt_pfad = os.path.join(_VT_ORDNER, _vt_teil + '.py')
        with open(_vt_pfad, encoding='utf-8') as _vt_datei:
            exec(compile(_vt_datei.read(), _vt_pfad, 'exec'), globals())
except Exception as _vt_e:   # ENTWURF_STATUS_V1: als Modul (Gates, Tests) wie bisher der Fehler; als Programm meldet main_ladefehler()
    if __name__ != '__main__':
        raise
    _VT_LADEFEHLER = _vt_e


def selftest():
    """laedt verteiler_test.py aus dem Teile-Ordner in diesen Namensraum (ersetzt dabei diesen Namen), ruft dessen selftest()."""
    with open(_VT_PRUEF, encoding='utf-8') as _vt_datei:
        exec(compile(_vt_datei.read(), _VT_PRUEF, 'exec'), globals())
    _vt_z0 = _VT_ANLAGE.ziel   # SELBSTTEST_ZIEL_V1 (V128, E8): der Selbsttest prueft die Rechnung mit Ziel nie -- er faellt an einem Standort mit grundbedarf nicht
    def _vt_zw(n_, _z=_vt_z0):
        return 'nie' if n_ == 'netz_fuer_wp' else _z(n_)
    _vt_zw.selbsttest_ziel = True
    _VT_ANLAGE.ziel = _vt_zw   # SELBSTTEST_ZIEL_V1
    try:
        return globals()['selftest']()
    finally:
        _VT_ANLAGE.ziel = _vt_z0


# ---------------- main ----------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true', help=(ent('aus.verteiler') + ' per REST setzen'))
    ap.add_argument('--cron', action='store_true'); ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--probe', action='store_true', help='V8: rechnen und zeigen, NICHTS schreiben (keine Plan-Datei, kein Log, kein HA)')
    ap.add_argument('--ohne-tibber', action='store_true', help='TIBBER_ZWISCHEN_V1: nur mit --probe -- tut so, als fehle die Entity der Rolle preis.tibber (HTTP 404); PREIS_FEST_V1 (V125): beim Start nicht mehr gefragt')
    args = ap.parse_args()
    if args.ohne_tibber and not args.probe:
        print('--ohne-tibber nur zusammen mit --probe', file=sys.stderr); sys.exit(2)
    if args.probe and (args.apply or args.cron):
        print('ABBRUCH: --probe schreibt nichts und geht nicht mit --apply/--cron'); sys.exit(1)
    if args.selftest:
        sys.exit(0 if selftest() else 1)
    KERN_EINMAL[0] = True   # KERN_EINMAL_V1: ab hier liest jeder Kern-Leser denselben Text (ein Lauf = eine Lesung)
    ha = None; status = 'OK'; verletz = []
    try:
        ha = HA()
        ziel_netz_fuer_wp()   # ZIEL_V1 (V109): ein nicht umgesetztes Ziel wirft -> FEHLER unten, kein Plan
        if args.ohne_tibber:   # TIBBER_ZWISCHEN_V1: der Neustart-Fall am lebenden System, ohne HA anzufassen
            _st0 = ha.state
            def _ohne(eid, _st0=_st0):
                if eid == ent('preis.tibber'): raise RuntimeError((ent('preis.tibber') + ': HTTP 404 (--ohne-tibber)'))
                return _st0(eid)
            ha.state = _ohne
        E = lese_eingaenge(ha)
        geraete_standort_setzen()   # GERAETE_STANDORT_V1 (V115): die Geraete dieses Standorts (Dinge der Art verbraucher mit name); wirft -> FEHLER, kein Plan
        if E.get('dinge_null'): status = 'OK . ohne %s: %s%s' % (', '.join(E['dinge_null']), DINGE_NULL_TEXT, E.get('dinge_hinweis', ''))   # DINGE_NULL_V1 (V110): kein AUSFALL, kein FEHLER -- der Standort hat diese Dinge nicht
        elif E.get('dinge_hinweis'): status = 'OK' + E['dinge_hinweis']   # WAERME_LISTE_V1 (V116): ein Erzeuger ohne Speicher auch an einem Standort, dem kein Platz fehlt
        if not args.cron: print('DINGE  %s' % E.get('dinge_status'))
        lese_raum(ha, E)   # HOLZ_LADUNG_V1: Wohnhaus kaeltester Fuehler, wirft nie
        lese_haus_mittel(ha, E)   # AUFHEIZ_V3 + BASIS_AUTO_V1 (fest seit V102) + HOLZ_HAUS_V1: Hausmittel (Abluft), Regler normal, Schalter, wirft nie
        holz_haus(E)   # HOLZ_HAUS_V1: Holz am Hausmittel gegen normal - 1 K (vor lese_stellschrauben, das die Grenze zeigt), wirft nie
        lese_stellschrauben(ha, E)   # STELLSCHRAUBEN_V1: des Betreibers Regler, nach lese_raum, wirft nie
        if not args.cron: print('STELL  %s' % E.get('stellschrauben'))
        if NETZ_WP: lese_holz_aus(ha, E)   # NETZ_WP_V1: des Betreibers 'Holz aus bis', wirft nie
        if not args.cron and NETZ_WP: print('HOLZAUS %s . %s' % (E.get('holz_aus'), holz_aus_lage(E, now_tz())[2]))
        lese_urlaub(ha, E)   # URLAUB_V1 (fest seit V105): des Betreibers 'Urlaub bis' mit Notgrenze und Vorheiz-Dauer, wirft nie
        if ESTRICH: lese_estrich(ha, E)   # ESTRICH_SPEICHER_V1: die Raum-Obergrenze, wirft nie
        if not args.cron: print('HAUS   %s' % E.get('haus_mittel_quelle'))
        if not args.cron and HOLZ_HAUS: print('HOLZG  %s' % E.get('holz_quelle'))
        if HOLZ_D_V2 or AUFHEIZ_V2: lese_kurve(ha, E)   # HOLZ_D_V2 + AUFHEIZ_V2: Kurve, Schieber-Basis, Puffer oben, Mischer-Soll, wirft nie
        if not args.cron and isinstance(E.get('kurve'), dict): print('KURVE  %s . aussen gedaempft %s' % (E['kurve'].get('zeile'), E['kurve'].get('t_d0')))
        if not args.cron: print('URLAUB %s . %s' % (E.get('urlaub'), urlaub_lage(E, now_tz())['grund']))
        lese_z5(ha, E)   # V15 (Z5): Auto + Delta 2, wirft nie
        lese_auto_ladung(ha, E)   # V29 AUTO_LADUNG_V1: evcc direkt, wirft nie
        lese_z4b(ha, E)   # V17 (Z4 Teil 2): byd_manager-Ist + Marge, wirft nie
        jetzt = now_tz()
        E['peak_vorher'], E['peak_vorher_info'] = peak_vorher(OUTDIR, jetzt)   # PEAK_MITTEL_V1, wirft nie
        E['vorplan'] = vorplan_lesen(OUTDIR, jetzt)   # GEDAECHTNIS_V1: der Fahrplan des Vorplans, wirft nie (None = frei wie V68)
        E['pv_band'], E['pv_band_status'] = pv_band_lesen(jetzt)   # MITTE_V1: das gelernte PV-Band (LERNEN_V1), wirft nie (None = ohne Zukuenfte)
        if not args.cron: print('PEAK   Vorplan: %s' % E['peak_vorher_info'])
        buchungen(ha, E, jetzt)   # V19 SAUNA_A_V1: angemeldete Sauna in den Plan, wirft nie
        hohe_last(ha, E, jetzt)   # HOHE_LAST_V1: des Betreibers Schalter 'Hohe Last' in den Plan, wirft nie
        if not args.cron: print('BUCHUNG %s . Haushalt bis %s' % (E.get('buchung_status'), E.get('haus_floor_quelle')))
        haushalt(ha, E, jetzt)   # V26 HAUSHALT_V1: erwartete Geraete als Reserve in den Plan, wirft nie
        lese_last_live(ha, E, jetzt); live_zuschlag(E, jetzt)   # LAST_LIVE_V1: die gemessene Last als Startwert, einmal je Lauf, wirft nie
        if not args.cron: print('LAST   %s . gemessen %s kW . Nachlauf %s' % (E.get('live_status'), None if E.get('live_kw') is None else round(E['live_kw'], 2), E.get('nachlauf_quelle')))
        if not args.cron: print(haus_zeile(E))
        try:   # V9: der echte Platz; ein Fehler hier -> Plan wie V8 (Dreiklang), Status im Attribut raum
            E['raum_kwh'], rinfo = raum_fortschreiben(E, jetzt, os.path.join(OUTDIR, 'raum.json'), args.apply)
        except Exception as e_r:
            rinfo = {'status': ('FEHLER: %s' % e_r)[:160]}
        if not args.cron: print('RAUM   %s' % json.dumps(rinfo, ensure_ascii=True))
        E['raum_bilanz_kwh'] = E.get('raum_kwh')   # PLATZ_FAKTOR_V1 + SOLAR_PLAN_V1, wirft nie
        E['traeg_seit'] = rinfo.get('traeg_seit') if isinstance(rinfo, dict) else None   # TRAEG_V1
        E['platz_faktor'], E['platz_quelle'] = lese_platz_faktor()   # PLATZ_FAKTOR_V1 fest seit V143 (SCHALTER_ABBAU_V4)
        try:
            E['raum_kwh'] = platz_wirksam(E.get('raum_kwh'), rinfo, E['platz_faktor'])
            E['wf_solar_plan'], E['solar_plan_quelle'] = solar_plan(E, rinfo, jetzt)
        except Exception as e_pw:
            E['raum_kwh'] = E['raum_bilanz_kwh']; E['wf_solar_plan'] = None; E['solar_plan_quelle'] = ('FEHLER: %s' % e_pw)[:100]
        if not args.cron: print('GUETE  %s . %s' % (E.get('guetegrad'), E.get('guetegrad_quelle')))   # V57 GUETE_KERN_V1
        if not args.cron: print('PLATZ  Bilanz %s kWh . Faktor %s (%s) . im Plan %s kWh . Solar %s' % (E['raum_bilanz_kwh'], E['platz_faktor'], E['platz_quelle'], E.get('raum_kwh'), E['solar_plan_quelle']))
        alter = (jetzt - E['plan_stand']).total_seconds() / 60
        if alter > P['plan_max_alter_min']: status = 'FEHLER: PLAN48 %.0f min alt' % alter
        try:   # V32 OHNE_REGLER_V1: die Freigabe fuers Auto aus einem Vorlauf (Haushalt-Reihen), Fehler -> None = 0 fuers Auto
            E['auto_frei_kwh'], E['auto_frei_info'] = auto_frei_eigen(E, plane(dict(E, auto_frei_kwh=0.0), jetzt))
        except Exception as e_af:
            E['auto_frei_kwh'] = None
            E['auto_frei_info'] = {'auto_version': 'AUTO_FREI_V1 (Verteiler)', 'auto_fehler': ('AUSNAHME %s: %s' % (type(e_af).__name__, e_af))[:140],
                                   'auto_frei_kwh': None, 'stand': iso(jetzt), 'soc_byd': E.get('soc_pct')}
        out = optimiere(E, jetzt); out = halten_im_plan(E, out); out = netzladen_im_plan(E, out); verletz = pruefe(E, out)   # V8: Regel + Optimierer (faellt bei Ausnahme auf die Regel); HALTEN_IM_PLAN_V1: danach das Halten in die Reihen
        if E.get('direkt') is not None: direkt_anhebung(E, out)   # DIREKT_PAAR_V1 (V128): die Anhebung ohne Puffer am fertigen Plan (R bleibt), nur mit dem Paar ohne Puffer
        if args.apply and isinstance(out.get('opt'), dict): out['opt']['mitschnitt'] = mitschnitt(E, jetzt, out)   # EINGANG_MITSCHNITT_V1, wirft nie
        if verletz: status = 'FEHLER: %d Regelverletzungen im Plan' % len(verletz)
        if out['fehl_pv'] or out['fehl_wf']: status = (status if status != 'OK' else 'OK') + ' . Horizont: %d/%d Viertel gehalten' % (out['fehl_pv'], out['fehl_wf'])
        if str(E.get('haus_floor_quelle', '')).startswith('AUSFALL'): status += ' . Haushalt-Grenze AUSFALL (wie V18)'   # V19
        if E.get('speicher_ausfall'): status += ' . ' + str(E['speicher_ausfall'])   # SPEICHER_FUEHRUNG_V1 (V113): ein toter Speicher ohne Platz (Lieferplan) -- der Plan steht, der Status sagt es
        if out.get('_plane_endet'): status += ' . ' + str(out['_plane_endet'])   # PLANE_ENDET_V1 (V135): der Guertel der Schleife in plane() griff -- der Plan steht, der Status sagt es
        if E.get('waerme_ausfall'): status += ' . ' + str(E['waerme_ausfall'])   # WAERME_LISTE_V1 (V116): ein Waermespeicher ohne Leser oder ein Paar, das der Kern nicht kennt -- der Plan steht, der Status sagt es
        out_a, out_s = haus_anzeige(E, out, jetzt)   # V26: Anzeige ohne die eigene Erwartung; V91 ANZEIGE_OHNE_WP_V1: die WP weicht (Haushalt vor WP)
        a = attrs(E, out, status, verletz)
        if isinstance(out.get('anhebung'), dict): a['wp_anhebung'] = anhebung_attr(out)   # DIREKT_PAAR_V1 (V128, E6): ein eigenes Attribut, nie in Last, Akku-, Netz-Plan oder Bilanz
        if not args.cron: print('HOLZ   %s' % json.dumps(a.get('holz_ladung'), ensure_ascii=True))   # HOLZ_LADUNG_V1
        if not args.cron: print('GRENZE %s' % json.dumps(out.get('holz_grenze'), ensure_ascii=True)[:400])   # HOLZ_D_V2: die Holz-Grenze dieses Laufs
        if not args.cron: print('ESTRICH %s' % a.get('estrich'))   # AUFHEIZ_V2: was urlaub.yaml liest
        if not args.cron: print('VORWP  %s . wp_stopp_akku %s / naechste %s' % ((out.get('wp_reserve') or {}).get('vor_wp'), a.get('wp_stopp_akku'), a.get('wp_stopp_akku_naechste')))   # AKKU_VOR_WP_V1/_V2
        a['raum'] = rinfo   # V9
        abw, abw_txt = abweichung(E, jetzt, OUTDIR, args.apply)   # V2: vor schreibe_dateien, wirft nie
        a.update(abw)
        ger, ger_txt = geraete(ha, E, out_a, jetzt, out_sauna=out_s)   # V3/V26: Anmeldung, wirft nie
        a.update(ger)
        a['sterne'] = sterne(E, out_a, out_s, jetzt, ger)   # STERNE_V1 (V91): frei je Tag und Sterne je Geraet auf den Anzeige-Plaenen, wirft nie; nach HA nur in sensor.verteiler_woche (woche_ha)
        a['weitblick'] = weitblick_ha(weitblick(E, out, jetzt))   # WEITBLICK_V1 (V146): die Tage heute bis +6 aus dem fertigen Plan, wirft nie; nach HA nur im Sensor der Woche (woche_ha)
        if not str(a['sterne'].get('status', '')).startswith(('OK: ', 'AUS')): a['geraete_status'] = ger_status_kurz('%s . Sterne FEHLER' % a.get('geraete_status'))   # STERNE_V1: in den Kanal, den der Waechter liest; GER_STATUS_ERSATZ_V1 (V130): der Ersatz-Hinweis bleibt ganz
        z4, z4_txt = z4_deckel(E, jetzt, OUTDIR, args.apply)   # V7: Z4-Schatten, wirft nie
        a.update(z4)
        z5, z5_txt = z5_felder(E, out, jetzt, OUTDIR, args.apply)   # V15 (Z5): wirft nie
        _g5 = dict(a.get('grund') or {}); _g5.update(z5.pop('_grund', {})); a['grund'] = _g5; a.update(z5)
        z4b, z4b_txt = z4b_felder(E, out, jetzt, OUTDIR, args.apply)   # V17 (Z4 Teil 2): Schatten, wirft nie
        a.update(z4b)
        # BASIS_AUTO_V1 (fest seit V102): Vorschlag fuer die Schieber-Basis, wirft nie (Proben nur mit --apply); kein Vorschlag, wenn dieser Lauf eine Anhebung beginnt oder nicht OK ist
        _halt = 'Anhebung beginnt' if str(a.get('estrich', '')).startswith('an') else (None if str(status).startswith('OK') else 'Plan nicht OK')
        _bas, _bas_txt = basis_auto(E, jetzt, OUTDIR, args.apply, _halt); a.update(_bas)
        a = schoen_attrs(a)   # V13: alle Anzeige-Felder einheitlich, vor Datei und HA
        # KLARTEXT_VOLL_V1 (fest seit V101):
        a['text_leck'] = text_leck(a)   # KLARTEXT_VOLL_V1: '' = sauber; der Waechter liest es (Hinweis)
        globals()['_FR_SCHREIBEN'] = bool(args.apply) and not args.probe; globals()['_FR_HA'] = ha   # FRIST_V1 (V147): frist.json nur im echten Lauf, Bestaetigung aus der HA-Geschichte
        ab_ = absicht_bilden(E, out, a)   # ABSICHT_V1 (V124): die Absicht je Stellweg aus dem fertigen Plan (nach schoen_attrs: die Texte, die nach HA gehen), wirft nie
        if not args.cron: print(absicht_kurz(ab_))
        if not args.cron: print('TEXT  Kachel-Grund: %s . text_leck: %s' % (str(a.get('wp_freigabe_grund')).encode('ascii', 'replace').decode()[:120], a['text_leck'] or '-'))
        a_ha = ger_ha(a)   # V25: nach HA ohne die langen Geraete-Texte (die Plan-Datei behaelt alles)
        a_ha, a_wo = woche_ha(a_ha)   # V33: die Sauna-Woche in ihren eigenen Sensor
        if ATTR_BUDGET: a_ha = attr_kompakt(a_ha)   # ATTR_BUDGET_V1: Reihen gerundet, nur nach HA
        _ab = ger_attr_grenze(a_ha)   # V24: Recorder-Grenze -- gemessen an dem, was nach HA geht
        if not args.cron: print('Z4 %s . %s' % (z4['z4_status'], z4_txt))
        if not args.cron: print('Z5 %s . %s . %s' % (z5['auto_status'], z5['delta2_status'], z5_txt))
        if not args.cron: print('Z4B %s . %s' % (z4b['z4b_status'], z4b_txt)); print('HALTEN %s' % json.dumps({k_: v_ for k_, v_ in out['halten'].items() if k_ != 'liste'} if isinstance(out.get('halten'), dict) else out.get('halten'), ensure_ascii=True)); print('NETZLADEN %s' % json.dumps(out.get('netzladen'), ensure_ascii=True))
        if not args.cron and z4b.get('z4b'): print('Z4B Drossel: %s' % z4b['z4b']['drossel_grund']); print('Z4B Grenze: %s' % z4b['z4b']['grenze_grund'])
        if not args.cron:   # V22
            print('Z4B Viertel %s: %s' % (z4b.get('z4b_viertel_status'), ' . '.join('%s Drossel %s Grenze %s' % (x['t'][11:16], x['drossel_w'], x['grenze_w'])
                                                                             for x in (z4b.get('z4b_viertel') or []))))
        if not args.cron:
            for _k5 in ('auto', 'delta2'):
                print('Z5 %s: %s' % (_k5, str(_g5.get(_k5)).encode('ascii', 'replace').decode()))
            _d2p = z5.get('delta2')   # V98 D2_NAECHSTES_V1; ohne Delta 2 (nicht lesbar) traegt der Plan kein delta2 -- dann sagt die Zeile das
            print(('D2NAECHST %s . jetzt %s' % (json.dumps(_d2p.get('naechstes'), ensure_ascii=True), _d2p.get('auftrag'))) if isinstance(_d2p, dict)
                  else 'D2NAECHST ohne Delta 2 (%s)' % str(z5.get('delta2_status')).encode('ascii', 'replace').decode()[:100])
        if not args.cron: drucke(E, out, verletz, status); print('ABWEICHUNG %s . %s . heute WP %s Viertel, SoC max %s kWh' % (abw['abw_status'], abw_txt, abw['abw_wp_heute'], abw['abw_soc_max_heute']))
        if not args.cron: print('GERAETE %s . %s' % (ger['geraete_status'], ger_txt))
        if not args.cron:   # V24: je Geraet die Netzfrei-Antwort
            for _g, _v in sorted((ger.get('geraete') or {}).items()):
                print(('  %-16s %-18s %s' % (_g, ('jederzeit' if _v.get('kurz') == chr(0x2713) else _v.get('kurz')), _v.get('netzfrei_text') or _v.get('grund') or '')).encode('ascii', 'replace').decode()[:200])
            print(('ATTRIBUTE ' + ent('aus.verteiler') + ' %d B vor der Grenze -> %d B nach HA (Grenze %d, Recorder 16384) . gekuerzt: %s') % (_ab, attr_bytes(a_ha), GER_ATTR_MAX_B, a_ha.get('attr_gekuerzt') or '-'))
            print(ger_lage_zeile(ger.get('geraete_lage')))   # V25
            print(sterne_zeile(a.get('sterne')))   # STERNE_V1
            if AUFHEIZ_V3: print(('AUFHEIZ %s . estrich %s' % (a.get('aufheiz'), a.get('estrich'))).encode('ascii', 'replace').decode()[:220])   # AUFHEIZ_V3: was das Aufheizen jetzt sagt
            print(('BASIS  %s . basis_soll %s von %s' % (a.get('basis'), a.get('basis_soll'), a.get('basis_von'))).encode('ascii', 'replace').decode()[:220])   # BASIS_AUTO_V1
        if args.probe:
            print('PROBE -- nichts geschrieben (keine Plan-Datei, kein Log, kein HA)'); sys.exit(0 if status.startswith('OK') else 2)
        pf = schreibe_dateien(E, out, a)
        if E.get('tib_quelle') == 'HA' and E.get('tib_roh'):
            tibber_merken(E['tib_roh'])   # TIBBER_ZWISCHEN_V1: nur das gute Lesen, nie der Zwischenspeicher selbst
        if args.apply: letzt_merken()   # EINGANG_LETZT_V1: nur ein scharfer Lauf merkt sich die frisch gelesenen Werte, wirft nie
        if args.apply: pv_jetzt_merken(E)   # PV_JETZT_V1: nur ein scharfer Lauf merkt sich PV und Rohprognose, wirft nie
        if args.apply:
            _pst = prognose_schreiben(out, jetzt)   # PROGNOSE_INFLUX_V1, wirft nie
            if not args.cron: print('PROGNOSE %s' % _pst)
            rc = ha.post_state(ent('aus.verteiler'), round(sum(out['R']['export']), 2), a_ha)   # V25
            if not args.cron: print(('GESCHRIEBEN ' + ent('aus.verteiler') + ' HTTP %s . %s') % (rc, pf))
            try:   # V33: ein Fehler hier laesst den Plan stehen; das Popup zeigt ohne gleichen stand keine Woche
                rw = ha.post_state(WOCHE_EID, len(a_wo.get('woche') or []), a_wo)
                if not args.cron: print('GESCHRIEBEN %s HTTP %s . %d B . %s' % (WOCHE_EID, rw, attr_bytes(a_wo), a_wo.get('woche_status')))
            except Exception as ew:
                print('FEHLER %s: %s' % (WOCHE_EID, ew), file=sys.stderr)
            _abs = absicht_ausgeben(ha, ab_, OUTDIR)   # ABSICHT_V1 (V124): ~/verteiler/absicht.json und der eigene Sensor, nur ein scharfer Lauf, wirft nie
            if 'FEHLER' in _abs: print('FEHLER Absicht: %s' % _abs, file=sys.stderr)
            elif not args.cron: print('GESCHRIEBEN Absicht %s' % _abs)
        elif not args.cron:
            print('DRY-RUN -- nichts nach HA geschrieben . Plan-Datei %s' % pf)
        sys.exit(0 if status.startswith('OK') else 2)
    except Exception as e:
        msg = 'FEHLER: %s' % e
        print(msg, file=sys.stderr)
        if args.apply and ha is not None:
            try:
                ha.post_state(ent('aus.verteiler'), 'unavailable', {'version': VERSION, 'stand': iso(now_tz()), 'status': msg[:200], 'friendly_name': 'Verteiler', 'icon': 'mdi:call-split'})
            except Exception as e2:
                print('FEHLER beim Melden: %s' % e2, file=sys.stderr)
        if args.apply:   # ABSICHT_FEHLER_V1 (V129): ein scharfer Lauf ohne Plan ueberschreibt die Absicht mit FEHLER (echter Zeitstempel) -- nie bleibt eine alte OK-Absicht liegen
            print('Absicht FEHLER: %s' % absicht_ausgeben(ha, _vt_absicht_fehler(e, VERSION), OUTDIR), file=sys.stderr)
        sys.exit(1)

def main_ladefehler(e):   # ENTWURF_STATUS_V1 (V123)
    """Die Teile liessen sich nicht laden (z. B. anlage.json traegt "entwurf": standort() wirft schon bei den Konstanten der Teile). Wie der FEHLER-Weg
    von main(): Meldung auf stderr; mit --apply sensor.verteiler unavailable mit Status FEHLER (die Entity aus dem Katalog, die REST-Anfrage ohne
    die Teile). rc 1. Ohne --apply (auch --probe) schreibt nichts."""
    import traceback
    traceback.print_exception(type(e), e, e.__traceback__)   # die Diagnose (Datei, Zeile) bleibt im cron.log; danach die eine Zeile (Zweitpruefer e2811c)
    msg = ('FEHLER: %s' % e)[:200]
    print(msg, file=sys.stderr)
    if '--apply' not in sys.argv:
        return 1
    try:
        import urllib.request
        eid = (_VT_ANLAGE.katalog()['eintraege'].get('aus.verteiler') or {}).get('eid')
        url = os.environ.get('HASS_URL', '').rstrip('/'); tok = os.environ.get('HASS_TOKEN', '')
        if not (eid and url and tok):
            raise RuntimeError('HASS_URL/HASS_TOKEN oder aus.verteiler im Katalog fehlt')
        body = json.dumps({'state': 'unavailable', 'attributes': {'version': VERSION, 'stand': dt.datetime.now(ZoneInfo('Europe/Berlin')).isoformat(timespec='seconds'),
                                                                  'status': msg, 'friendly_name': 'Verteiler', 'icon': 'mdi:call-split'}}).encode()
        rq = urllib.request.Request((str(os.environ.get('ZUSTAND_URL') or '').strip().rstrip('/') or url) + '/api/states/' + eid, data=body, method='POST', headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})   # ZUSTAND_URL_V1 (V138): auch der Fehlerweg schreibt ueber das Schreibtor der App, sonst die eigene Adresse
        with urllib.request.urlopen(rq, timeout=20) as r_:
            r_.read()
    except Exception as e2:
        print('FEHLER beim Melden: %s' % e2, file=sys.stderr)
    print('Absicht FEHLER: %s' % _vt_absicht_fehler_schreiben(e, VERSION, _VT_ANLAGE), file=sys.stderr)   # ABSICHT_FEHLER_V1 (V129): die Teile fehlen -- Datei und Sensor ohne sie
    return 1

if __name__ == '__main__':
    if _VT_LADEFEHLER is not None:
        sys.exit(main_ladefehler(_VT_LADEFEHLER))
    main()
