# -*- coding: ascii -*-
"""Einrichtung der Energiesteuerung (OPTIONEN_V1, 15.12.2026, Paket 13 Bau 2b: "Konfigurieren" am Eintrag = optionen.OptionenFlow (Geraete, Ziele,
Einstellungen), Schalter OPTIONEN; der Baum der Einrichtung unveraendert. Davor STELLEN_FRAGE_V1, 11.12.2026, Buendel e5912c, RESTPLAN Q1, kern KERN_HA_V12 aus EINRICHTUNG_V14, Kopie ANLAGE_V20,
Katalog V35: auf der Geraete-Seite die Frage, welche Einstellung am selben Geraet die Steuerung stellen soll (nie vorbelegt), je gewaehlter Einstellung
die Seite stellen mit Normalzustand und Ablauf; der Entwurf traegt den Stellweg am Geraet, gestellt wird hier nichts. DISCOVERY_V1, S5: die App "Energiesteuerung Motor" meldet sich per Supervisor-Discovery;
async_step_hassio merkt sich die Adresse http://<host>:<port> aus der Meldung, hassio_confirm fragt einmal, der Eintrag traegt
{adresse, quelle: app, version}; mit einem Eintrag (Einrichtung oder App) passiert nichts -- single_config_entry. Der Baum unveraendert.
INTEGRATION_V16, 24.11.2026, S4 Teil A, kern KERN_HA_V11 aus EINRICHTUNG_V13, Kopie ANLAGE_V19, Katalog V29:
auf Stufe 2 stehen neben den Stellweg-Fragen die Fragen ohne Rolle (art frage: Netzladen mit Vorgabe Nein und einem Satz Hinweis, je Stellglied der
zweite Schreiber nach 14a EnWG) -- ihr Schluessel ist ihre id (_schl), die Beschriftung Frage + Hinweis; der Abschluss nennt, was nicht scharf ist
(kern.abschluss_text). INTEGRATION_V14, 22.11.2026, EW10 Teil b, Buendel e1212c: Stufe 2 bietet die Steller aus einer Rechnung mit den Antworten
von Stufe 1 an (Marke STUFE1_NEU_V1, Schalter STUFE1_NEU -- Rueckweg: sed -i 's/^STUFE1_NEU = True/STUFE1_NEU = False/' .../config_flow.py, dann HA-Neustart);
die Seite Steuerung lehnt eine Wahl ab, mit der ein gewaehlter Steller nicht mehr im Angebot steht, z. B. die Stellglieder der Wallbox leeren, waehrend evcc
den Hausakku stellt (Fehler steller; Marke STELLER_FELD_V1, Schalter STELLER_FELD -- Rueckweg: sed -i 's/^STELLER_FELD = True/STELLER_FELD = False/'
.../config_flow.py, dann HA-Neustart); kern.py unveraendert KERN_HA_V10. INTEGRATION_V13, 22.11.2026, EW10 Teil a: jede Stellweg-Frage fragt, wer stellt (Auswahl und Texte aus kern.py, das
Angebot dort gerechnet; eine Antwort, die mit den anderen Antworten der Seite nicht geht, wird mit Fehler steller abgelehnt), die Angaben (Kennwerte
als Zahl: kern.angaben) stehen als Zahlenfelder auf der Werte-Seite ihres Platzes bzw. auf der Seite tarif nach den Werten, der Abschluss nennt in
Laiensprache, wer stellt, was angegeben ist, was fehlt, welche Vorlagen es hier nicht gibt und den Hinweis zu evcc (kern.abschluss_text);
INTEGRATION_V12, 24.11.2026, EW4 T1: die Werte einer Ziel-Frage zeigt der Dialog als Klartext aus dem
Katalog (entwurf.wert_anzeige, ziele.<name>.werte_anzeige), auch im Abschluss; INTEGRATION_V10, Nacht 10 Block N3: eine Entity, die schon als Geraet gewaehlt ist, traegt auf den Seiten danach keinen Wert
(schon_geraet, Fund Nacht 9 Nr. 6); INTEGRATION_V9, Nacht 10 Block N1: Texte fuer Laien -- Feldnamen aus dem Katalog-Feld anzeige (kern.anzeige),
Gruende als Klartext (kern.hinweis), Katalog-Kennungen in Befunden als Text (kern.klartext), im Abschluss nur die Werte des Standorts; INTEGRATION_V8, Nacht 9 Block N4: auf der Geraete-Seite nur Leistungen in W (sensor) und nie eine Entity, die schon
einen Wert traegt; im Abschluss die schweren Befunde zuerst und "... und n weitere"; INTEGRATION_V6, Nacht 9 Block N2: Waerme als Zweige -- je Waerme-Platz eine Seite waerme_<platz> (kern.WERTE);
im Abschluss zaehlt "von dir bestaetigt" nur Werte, die im Entwurf stehen; INTEGRATION_V5, Nacht 8 Block N2: Messen und Stellen getrennt -- die Frage "wird gesteuert?" je Stellweg mit Baustein
auf der Seite Stufe 2 neben seinem Platz (kern.stufe2), die Felder der Stellwege auf der Seite Steuerung (kern.werte_seiten, Schritt steuerung);
INTEGRATION_V4, Nacht 8 Block N1: nach Stufe 2 rechnet der Vorschlag mit den Antworten neu -- eine Rolle eines
verneinten Platzes nimmt keiner anderen mehr eine Vorbelegung weg; INTEGRATION_V3, Nacht 7 Block N1; V1 Block U9b) -- der Dialog als Baum (Nutzer 13.11. 17:44/17:50; BEREINIGT_V1):
Stufe 1 (fuenf Fragen, haeufig zuerst, dazu das Ziel) . Stufe 2 (nur unter Ja ihrer Stufe-1-Frage) . Werte je Gruppe (Strom, Speicher, Auto, Waerme,
Geraete, Umgebung -- nur Gruppen mit Ja, je Seite nur 'bitte pruefen' und Pflicht ohne Wert; die sicher erkannten zaehlen nur) . Abschluss (pruefe,
Vorzeichen).

Der Baum, die Seiten und der Entwurf kommen aus kern.py (Kopie der Funktionen von werkzeug/einrichtung.py: BAUM, baum, werte_seiten, entwurf_bauen --
eine Wahrheit, kein zweiter Baum hier); diese Datei bildet nur ab. Zustaende und Registry direkt aus hass. Schreibt am Ende NUR /config/energiesteuerung/
anlage_entwurf.json (Marke "entwurf": true) und einrichtung_bericht.txt; legt keinen Sensor, Schalter oder Dienst an. Uebernommen wird der Entwurf nie
hier: auf LXC 107 liest einrichtung.py --holen ihn, Uebernehmen ist ein eigener Block.
GERAET_ASSISTENT_V1 (14.12.2026, Paket 12): am Eintrag der Knopf "Geraet hinzufuegen" -- ein Config-Subentry-Flow (geraet_flow.GeraetFlow); er schreibt
nur /config/energiesteuerung/geraete_entwurf/<id>.json und legt keinen Subentry an. Die Einrichtung hier ist unveraendert.
"""
from __future__ import annotations

import json
import os
import re
import time

import voluptuous as vol

from homeassistant.config_entries import SOURCE_RECONFIGURE, ConfigEntry, ConfigFlow, ConfigFlowResult, ConfigSubentryFlow, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import selector
from homeassistant.helpers.service_info.hassio import HassioServiceInfo

from . import geraete as _geraete
from . import kern as _kern
from . import rekonf as _rekonf   # REKONF_V1
from .geraet_flow import SUBENTRY_TYP, GeraetFlow   # GERAET_ASSISTENT_V1
from .optionen import OptionenFlow   # OPTIONEN_V1
from .entwurf import (DATEI_BERICHT, DATEI_ENTWURF, DOMAIN, INTEGRATION_VERSION, ORDNER, _anzeige, _gefunden,
                      schluessel_zu, schreiben, wert_anzeige)
from .gesicht import ANZEIGE_DATEI, anzeige_lesen   # REKONF_V1: der Standort, wie das Gesicht ihn liest (nur lesen)
from .gesicht import entwurf_lesen as _entwurf_lesen   # REKONF_ENTWURF_V1 (nur lesen, wie anzeige_lesen)

REKONF_ENTWURF = True   # REKONF_ENTWURF_V1 (19.12.2026): Neu konfigurieren belegt aus dem gesendeten Entwurf vor, wenn er neuer ist; Rueckweg False

GERAETE = 'Ger\u00e4te mit Leistungsmessung'
SCHALTBAR = 'davon schaltbar (Schalter am selben Ger\u00e4t)'
STELLEN = _kern.STELLEN_TEXT   # STELLEN_FRAGE_V1: die Beschriftung kommt aus dem Kern (eine Stelle)
STELLEN_NORMAL = 'Normalzustand (gilt, wenn die Steuerung nichts anderes plant)'
STELLEN_ABLAUF = 'Ablauf in Sekunden (danach geht ein gestellter Wert von selbst zur\u00fcck)'
PFLICHT = ' (Pflicht)'
PFLICHT_SATZ = '\u201e(Pflicht)\u201c muss gef\u00fcllt sein, der Rest ist freiwillig. Hinter jeder Auswahl steht ihr Wert jetzt.'   # PFLICHT_LIVE_V1; KURZ_V1 kuerzer


def _pflicht_sichtbar(e):
    """PFLICHT_LIVE_V1 (19.12.2026, Nutzer 22:19: Pflichtfelder als solche erkennbar): Pflicht laut Katalog und ohne Ersatz (ersatz_eintrag, ersatz_kennwert,
    pflicht_mit_platz: dort entscheidet erst der Rest des Standorts) -- sonst darf das Feld leer bleiben."""
    return bool(e.get('pflicht', True)) and not any(x in e for x in ('ersatz_eintrag', 'ersatz_kennwert', 'pflicht_mit_platz'))


HELFER_FRAGE = True   # HELFER_FRAGE_V1 (19.12.2026): fehlt ein Pflichtwert, den ein HA-Helfer bilden kann, fragt der Dialog "Soll ich ihn anlegen?"; Rueckweg False
H_TAG = 'Gesamtz\u00e4hler der PV'
H_AKKU = 'Akku-Wert mit Vorzeichen'
H_PLUS = 'Was hei\u00dft Plus?'
H_NEIN = 'nein'
H_TAG_WH = 'Tagesz\u00e4hler der PV in Wh'   # HELFER_V2: nur Tageszaehler in Wh da -> umrechnen in kWh
H_BEZUG = 'Netzbezug (W)'   # HELFER_V2: Netz-Leistung aus Bezug minus Einspeisung
H_EINSP = 'Einspeisung (W)'
_H_TAGWORT = re.compile(r'heute|today|daily|\bday\b|(?<![a-z])tag|yieldday|energy_day')
_H_BEZUG = re.compile(r'bezug|import|consum|purchas|absorb|from.grid|netzbezug')
_H_EINSP = re.compile(r'einspeis|export|feed|suppl|to.grid|sold')
_H_NETZ = re.compile(r'netz|grid|smart.?meter|zaehler|meter|em\b|3em')
_H_PV = re.compile(r'pv|solar|photovoltai|wechselrichter|inverter|erzeugung|production|yield|ertrag|generation')
_H_AKKU = re.compile(r'batter|akku|speicher')
_H_WEG = re.compile(r'prognose|forecast|vorhersage|estimated|gesch.tzt|heute|today|daily|\bday\b|(?<![a-z])tag|monat|month|jahr|year|woche|week')   # ZWEIT_V1: 'tag' nur am Wortanfang (nicht Montage), 'day' als Wort
_H_SPLIT = re.compile(r'entlad|discharg|lad|charg')   # ZWEIT_V1: 'lad' auch mitten im Wort (Akkuladeleistung)
_H_NICHT_AKKU = re.compile(r'puffer|warmwasser|wasserspeicher|w.rmespeicher|buffer|tank')   # ZWEIT_V1: ein Waermespeicher ist kein Akku


def doppelt_gegen(wahl, hier, feld):
    """DOPPELT_V1/ZWEIT_V1, rein: die Entities, die eine Einzel-Rolle dieser Seite nicht nehmen darf -- die Einzel-Wahl anderer Rollen MIT Feld
    (eine still zugeordnete oder eine vorgemerkte Rolle eines weggefallenen Platzes laesst sich nirgends loesen)."""
    return {v for kk, v in (wahl or {}).items() if kk not in hier and kk in feld and isinstance(v, str) and v}


def still_frei(wahl, hier, feld, gewaehlt):
    """ZWEIT_V1, rein: die Rollen ohne Feld, deren Entity der Mensch hier fuer eine Einzel-Rolle gewaehlt hat -> [rolle] (sie werden frei)."""
    return [kk for kk, v in (wahl or {}).items() if kk not in hier and kk not in feld and isinstance(v, str) and v in gewaehlt]


def _h_text(z, eid):
    return ('%s %s' % (eid, (z.get('attributes') or {}).get('friendly_name') or '')).lower()


PLUS_VERLAUF = True   # PLUS_VERLAUF_V1 (Paket 24): das Vorzeichen des Akku-Werts aus dem Verlauf (Ladestand steigt, wenn er laedt). Rueckweg: sed -i 's/^PLUS_VERLAUF = True/PLUS_VERLAUF = False/' config_flow.py
PLUS_STUNDEN = 48
PLUS_MIN_W = 100.0       # schwaechere Leistung zaehlt nicht (Rauschen, Eigenverbrauch)
PLUS_MIN_STUECKE = 3     # so viele Abschnitte mit Aenderung des Ladestands mindestens
PLUS_ANTEIL = 0.8        # so viele davon muessen dasselbe sagen


def plus_aus_verlauf(leistung, ladestand):
    """PLUS_VERLAUF_V1, rein: [(t, W)] des Akku-Werts und [(t, %)] des Ladestands (Zeit in s, aufsteigend) -> 'laden' | 'entladen' | None (unklar).
    Je Abschnitt zwischen zwei Aenderungen des Ladestands: das zeitgewichtete Mittel der Leistung darin; steigt der Ladestand bei Plus, heisst
    Plus Laden. Entschieden wird nur mit genug Abschnitten und klarer Mehrheit."""
    P = sorted((float(t), float(w)) for t, w in leistung if isinstance(t, (int, float)) and isinstance(w, (int, float)) and w == w)
    S = sorted((float(t), float(v)) for t, v in ladestand if isinstance(t, (int, float)) and isinstance(v, (int, float)) and v == v)
    if len(P) < 2 or len(S) < 2:
        return None

    def mittel(a, b):
        s_, d_ = 0.0, 0.0
        for i, (t, w) in enumerate(P):
            t2 = P[i + 1][0] if i + 1 < len(P) else b
            lo, hi = max(t, a), min(t2, b)
            if hi > lo:
                s_ += w * (hi - lo); d_ += hi - lo
        return s_ / d_ if d_ > 0 else None
    laden = entladen = 0
    for (t1, v1), (t2, v2) in zip(S, S[1:]):
        if v2 == v1 or t2 <= t1:
            continue
        m = mittel(t1, t2)
        if m is None or abs(m) < PLUS_MIN_W:
            continue
        if (m > 0) == (v2 > v1):
            laden += 1
        else:
            entladen += 1
    n = laden + entladen
    if n < PLUS_MIN_STUECKE:
        return None
    if laden >= PLUS_ANTEIL * n:
        return 'laden'
    if entladen >= PLUS_ANTEIL * n:
        return 'entladen'
    return None


def helfer_quellen(Z, wahl, art):
    """HELFER_FRAGE_V1, rein: die Quellen, aus denen ein Helfer den fehlenden Wert bildet -> [entity], die wahrscheinlichste zuerst (evcc vorn).
    art 'tag': Gesamtzaehler der PV (kWh/Wh, total_increasing oder total, Zahl, Name nennt PV, kein Tages-/Prognose-Wort);
    art 'akku': Akku-Leistung mit Vorzeichen (W, Zahl, Name nennt Akku, nicht schon Laden oder Entladen allein). Schon gewaehlte Entities nie."""
    schon = {v for k, v in (wahl or {}).items() if k != 'akku.w_evcc' and isinstance(v, str) and v}   # HELFER_V2: nur Einzel-Rollen sperren (ein Tageszaehler in der Liste je Wechselrichter bleibt Quelle)   # ZWEIT_V1: der evcc-Akkuwert ist die beste Quelle zum Teilen
    L = []
    for eid, z in sorted((Z or {}).items()):
        if not isinstance(eid, str) or not eid.startswith('sensor.') or eid in schon or not isinstance(z, dict):
            continue
        at = z.get('attributes') or {}
        try:
            float(z.get('state'))
        except (TypeError, ValueError):
            continue
        t = _h_text(z, eid)
        if art == 'tag':
            if at.get('unit_of_measurement') not in ('kWh', 'Wh') or at.get('state_class') not in ('total_increasing', 'total') or not _H_PV.search(t) or _H_WEG.search(t):
                continue
        elif art == 'tag_wh':   # HELFER_V2: schon ein Tageszaehler, nur in Wh (Fronius energy_day, Hoymiles YieldDay)
            if at.get('unit_of_measurement') != 'Wh' or not _H_PV.search(t) or not _H_TAGWORT.search(t) or re.search(r'prognose|forecast|vorhersage|estimated|gesch.tzt', t):
                continue
        elif art in ('bezug', 'einsp'):   # HELFER_V2: zwei positive Netz-Werte in W
            if at.get('unit_of_measurement') != 'W' or not (_H_BEZUG if art == 'bezug' else _H_EINSP).search(t) or not _H_NETZ.search(t) or _H_WEG.search(t):
                continue
        elif art == 'akku':
            if at.get('unit_of_measurement') != 'W' or not _H_AKKU.search(t) or _H_SPLIT.search(t) or _H_WEG.search(t) or _H_NICHT_AKKU.search(t):
                continue
        else:
            return []
        L.append(eid)
    L.sort(key=lambda e: (not e.startswith('sensor.evcc_'), e))
    return L[:10]


def _wert_jetzt(Z, eid):
    """PFLICHT_LIVE_V1: der Wert einer Entity jetzt fuer die Auswahl -- Zahl mit Komma und Einheit, sonst der Zustand; '' ohne Zustand. Wirft nie."""
    try:
        z = Z.get(eid) or {}
        st = z.get('state')
        if st in (None, ''):
            return ''
        if st in ('unavailable', 'unknown'):
            return 'nicht verf\u00fcgbar'
        u = (z.get('attributes') or {}).get('unit_of_measurement')
        try:
            x = float(st)
            t = ('%.2f' % x).rstrip('0').rstrip('.').replace('.', ',') if abs(x) < 1e6 else '%d' % round(x)
        except (TypeError, ValueError):
            t = str(st)[:40]
        return ('%s %s' % (t, u)).strip() if isinstance(u, str) and u else t
    except Exception:   # noqa: BLE001
        return ''


def _wahl_label(Z, eid):
    """PFLICHT_LIVE_V1: Name (entity_id) \u00b7 Wert jetzt -- man sieht beim Waehlen, was man sich hereinholt."""
    w = _wert_jetzt(Z, eid)
    return '%s \u00b7 %s' % (_anzeige(Z, eid), w) if w else _anzeige(Z, eid)
_EID = re.compile(r'^[a-z_]+\.[a-z0-9_]+$')
STUFE1_NEU = True     # STUFE1_NEU_V1 (INTEGRATION_V14): nach Stufe 1 neu rechnen -- die Steller auf Stufe 2 aus den Antworten von Stufe 1 (der Rest wie die erste Rechnung annimmt)
OPTIONEN = True   # OPTIONEN_V1 (Paket 13): Konfigurieren am Eintrag. Rueckweg: sed -i 's/^OPTIONEN = True/OPTIONEN = False/' config_flow.py
STELLER_FELD = True   # STELLER_FELD_V1 (INTEGRATION_V14): die Seite Steuerung nimmt keine Wahl, mit der ein gewaehlter Steller nicht mehr im Angebot steht (kern.steller_angebot)


def zustaende(hass):
    """hass -> {entity_id: {entity_id, state, attributes, last_updated}} wie basis.ha.HA.zustaende() (GET /api/states)."""
    Z = {}
    for s in hass.states.async_all():
        Z[s.entity_id] = {'entity_id': s.entity_id, 'state': s.state, 'attributes': dict(s.attributes),
                          'last_updated': s.last_updated.isoformat() if s.last_updated else None}
    return Z


def _wert(x):
    v = getattr(x, 'value', x)
    return v if v is None or isinstance(v, str) else str(v)


def registry(hass):
    """hass -> (Entity-Registry, Geraete-Registry) als Listen wie config/entity_registry/list und config/device_registry/list."""
    ER = [{'entity_id': e.entity_id, 'device_id': e.device_id, 'platform': e.platform, 'name': e.name, 'original_name': e.original_name,
           'disabled_by': _wert(e.disabled_by), 'hidden_by': _wert(e.hidden_by), 'entity_category': _wert(e.entity_category)}
          for e in er.async_get(hass).entities.values()]
    DR = [{'id': d.id, 'name_by_user': d.name_by_user, 'name': d.name, 'manufacturer': d.manufacturer, 'model': d.model,
           'via_device_id': d.via_device_id, 'disabled_by': _wert(d.disabled_by), 'entry_type': _wert(d.entry_type)}
          for d in dr.async_get(hass).devices.values()]
    return ER, DR


def _nutzer():
    """REKONF_V1: der angemeldete Nutzer der Anfrage, die diesen Flow startet (das Frontend startet ihn per REST) -> user_id oder None. Nur gelesen."""
    from homeassistant.components.http import KEY_HASS_USER
    from homeassistant.helpers.http import current_request
    req = current_request.get()
    u = req.get(KEY_HASS_USER) if req is not None else None
    return getattr(u, 'id', None)


def rechne_vorschlag(Z, ER, DR):
    """im Executor: Geraete-Auszug, Vorschlag (einrichten) und die Kandidaten aller Rollen. -> (E, V, G, Katalog)."""
    with _kern.SPERRE:
        G = _geraete.auszug(ER, DR, Z)
        A = _kern._A()
        A.neu_laden()
        E = _kern.einrichten(Z, G)
        V = A.vorschlag(Z, G)
        return E, V, G, json.loads(json.dumps(A.katalog()))


def rechne_antworten(Z, G, antworten):
    """im Executor (V4): der Vorschlag mit den Antworten des Baums (kern.einrichten mit antworten) -- nach Stufe 2, vor den Werte-Seiten."""
    with _kern.SPERRE:
        _kern._A().neu_laden()
        return _kern.einrichten(Z, G, antworten)


def rechne_steller(Z, KAT, antworten, ziele, wahl):
    """im Executor (V14, STELLER_FELD_V1): je Stellweg-Frage, deren Antwort ein Steller ausser niemand ist -- steht er mit dieser Wahl noch im Angebot
    (kern.steller_angebot, dieselbe Rechnung wie Stufe 2)? -> {frage_id: steller} der Steller, die nicht mehr gehen."""
    with _kern.SPERRE:
        _kern._A().neu_laden()
        raus = {}
        for a in sorted(KAT.get('adapter') or {}):
            s = antworten.get('adapter.' + a)
            if s in (None, 'niemand', 'nein'):
                continue
            W, _T = _kern.steller_angebot(Z, KAT, antworten, ziele, wahl, a)
            if s not in W:
                raus['adapter.' + a] = s
        return raus


class _MitGeraeten(dict):
    """STELLEN_SPERRE_V1: der Entwurf fuer rechne_abschluss mit dem Geraete-Auszug daran (die Signatur (Z, entwurf) bleibt)."""

    def __init__(self, entwurf, geraete):
        super().__init__(entwurf)
        self.geraete = geraete


def rechne_abschluss(Z, entwurf):
    with _kern.SPERRE:
        return _kern.abschluss(Z, {'entwurf': dict(entwurf), 'geraete': getattr(entwurf, 'geraete', None)})   # STELLEN_SPERRE_V1: mit dem Geraete-Auszug (zwei Schreiber)


_HOST = re.compile(r'^[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?(\.[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*\Z')   # DISCOVERY_V1


def discovery_adresse(config):
    """DISCOVERY_V1: die Meldung der App ({host, port, ...}) -> (adresse 'http://host:port', None) oder (None, Grund). Rein, ohne I/O.
    Der Host ist der Name der App im Supervisor-Netz (socket.gethostname() in der App) oder eine IPv4-Adresse; der Port eine Zahl 1..65535."""
    if not isinstance(config, dict):
        return None, 'Meldung ist kein Objekt'
    host, port = config.get('host'), config.get('port')
    if not isinstance(host, str) or not host.strip():
        return None, 'ohne host'
    host = host.strip()
    if len(host) > 253 or not _HOST.match(host):
        return None, 'host ungueltig'
    if isinstance(port, str) and port.strip().isdigit():
        port = int(port.strip())
    if isinstance(port, bool) or not isinstance(port, int):
        return None, 'ohne port'
    if not 0 < port < 65536:
        return None, 'port ausserhalb 1..65535'
    return 'http://%s:%d' % (host, port), None


class EnergiesteuerungFlow(ConfigFlow, domain=DOMAIN):
    """Der Baum: Stufe 1, Stufe 2, Werte je Gruppe, Abschluss."""
    VERSION = 1

    @classmethod
    @callback
    def async_get_supported_subentry_types(cls, config_entry: ConfigEntry) -> dict[str, type[ConfigSubentryFlow]]:
        """GERAET_ASSISTENT_V1: "Geraet hinzufuegen" am Eintrag (Subentry-Typ geraet) -- der Assistent endet mit einem Entwurf, nie mit einem Subentry."""
        return {SUBENTRY_TYP: GeraetFlow}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """OPTIONEN_V1 (Paket 13): Konfigurieren am Eintrag -- Geraete, Ziele, Einstellungen (optionen.py). Ohne OPTIONEN: kein Konfigurieren (1.14.0)."""
        return OptionenFlow()

    @classmethod
    @callback
    def async_supports_options_flow(cls, config_entry: ConfigEntry) -> bool:
        return OPTIONEN

    def __init__(self):
        self._Z = self._E = self._V = self._KAT = self._G = None
        self._E0 = None        # V14: die erste Rechnung (ohne Antworten) -- ihre Annahmen gelten fuer alles, was Stufe 1 nicht beantwortet
        self._antw = {}        # Knoten -> Antwort (Stufe 1 und 2)
        self._ziele = {}
        self._wahl = {}        # Rolle -> Entity | [Entity]; die sicher erkannten von Anfang an
        self._verbr = []       # gewaehlte Geraete [{'entity', 'platz', 'text'}]
        self._schalt = set()
        self._stellen_wahl = []   # STELLEN_FRAGE_V1: die gewaehlten Einstellungen (Angebot der Frage stellen)
        self._helfer = {}         # HELFER_FRAGE_V1: was der Schritt helfer gerade anbietet {'tag': [entity], 'akku': [entity]}
        self._helfer_gefragt = set()   # HELFER_FRAGE_V1: jede Frage hoechstens einmal je Durchlauf
        self._plus = None   # PLUS_VERLAUF_V1: {quelle: laden|entladen|None} aus dem Verlauf
        self._stellen = []        # STELLEN_FRAGE_V1: [{'geraet', 'stellweg'}] fuer kern.entwurf_bauen
        self._st_i = 0
        self._stellen_angebot = []   # STELLEN_SPERRE_V1: das Angebot der Geraete-Seite, wie zuletzt gezeigt
        self._seiten = []      # [(gruppe, rollen, sicher)] aus kern.werte_seiten
        self._i = 0
        self._AB = None
        self._entwurf = None
        self._hinweise = []
        self._angabe = {}      # V13: '<platz>.<kennwert>' -> Zahl (die Antworten auf kern.angaben)
        self._tarif = False    # V13: die Seite tarif ist durch
        self._adresse = None   # DISCOVERY_V1: die Adresse aus der Meldung der App
        self._rekonf = None    # REKONF_V1: am Neu-konfigurieren-Flow {'rolle', 'standort', 'grund'}, sonst None
        self._geraete_vor = None   # REKONF_V1: die Geraete des Standorts (Entities), bis die Geraete-Seite sie bestaetigt
        self._geraete_platz = {}   # REKONF_V1: Entity eines Geraets -> sein Platz am Standort (None = Geraet ohne Platz)

    # ---------------------------------------------------------------- DISCOVERY_V1: die App meldet sich
    async def async_step_hassio(self, discovery_info: HassioServiceInfo) -> ConfigFlowResult:
        """Supervisor-Discovery der App: ohne Eintrag die Adresse merken und einmal bestaetigen lassen; mit Eintrag nichts (HA bricht bei
        single_config_entry schon vorher ab -- hier noch einmal, falls der Flow direkt gestartet wird); kaputte Meldung: Abbruch mit Grund."""
        if self._async_current_entries(include_ignore=False):
            return self.async_abort(reason='single_instance_allowed')
        adresse, grund = discovery_adresse(discovery_info.config)
        if adresse is None:
            return self.async_abort(reason='discovery_kaputt', description_placeholders={'grund': grund})
        await self._async_handle_discovery_without_unique_id()   # ein Flow je Integration; beim HA-Start wiederholte Meldungen laufen auf already_in_progress
        self._adresse = adresse
        self.context['title_placeholders'] = {'adresse': adresse}
        return await self.async_step_hassio_confirm()

    async def async_step_hassio_confirm(self, user_input=None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title='Energiesteuerung', data={'adresse': self._adresse, 'quelle': 'app', 'version': INTEGRATION_VERSION})
        return self.async_show_form(step_id='hassio_confirm', description_placeholders={'adresse': self._adresse})

    # ---------------------------------------------------------------- rechnen
    async def async_step_user(self, user_input=None) -> ConfigFlowResult:
        r = await self._rechnen()
        return r if r is not None else await self.async_step_stufe1()

    async def _rechnen(self):
        """Zustaende, Registry und Vorschlag (im Executor) -> None, sonst der Abbruch mit Grund. REKONF_V1: aus async_step_user, auch fuer Neu konfigurieren."""
        Z = zustaende(self.hass)
        if not Z:
            return self.async_abort(reason='keine_zustaende')
        ER, DR = registry(self.hass)
        try:
            self._E, self._V, self._G, self._KAT = await self.hass.async_add_executor_job(rechne_vorschlag, Z, ER, DR)
        except Exception as x:   # noqa: BLE001 -- jeder Rechenfehler beendet den Dialog mit Grund, nie still
            return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
        self._Z = Z
        self._E0 = self._E
        self._wahl = {o['rolle']: o['entity'] for o in self._E['ohne_frage']}
        return None

    # ---------------------------------------------------------------- REKONF_V1: Neu konfigurieren am Eintrag
    async def async_step_reconfigure(self, user_input=None) -> ConfigFlowResult:
        """REKONF_V1: derselbe Baum wie die Einrichtung am bestehenden Eintrag (auch am Eintrag der App aus der Discovery), vorbelegt mit dem Standort
        (/config/energiesteuerung/anzeige.json, nur gelesen: Antworten des Baums, Werte, Geraete -- nie ja ohne Platz). Hat dieser Nutzer auf der Seite
        bei einer Rolle 'Aendern ...' gewaehlt (energiesteuerung/aendern_vormerken, 10 min), geht es nach Stufe 1 und 2 direkt zur Seite dieser Rolle.
        Ergebnis ist nur der Entwurf (entwurf.schreiben); der Eintrag bleibt, wie er ist (seine Daten tragen den Standort nicht), kein Neuladen."""
        self._get_reconfigure_entry()   # wirft, wenn der Flow an keinem Eintrag haengt
        r = await self._rechnen()
        if r is not None:
            return r
        rolle = _rekonf.holen(self.hass.data.get(_rekonf.VORMERK), _nutzer(), time.monotonic())
        res = await self.hass.async_add_executor_job(anzeige_lesen, self.hass.config.path(*ANZEIGE_DATEI))
        S = _rekonf.standort_aus_anzeige(res.get('anzeige'), self._KAT) if res.get('ok') else None
        self._rekonf = {'rolle': rolle, 'standort': S, 'grund': '' if S is not None else str(res.get('grund') or 'Anzeige-Modell in falscher Form'), 'quelle': 'standort'}
        if REKONF_ENTWURF:   # REKONF_ENTWURF_V1: ein gesendeter Entwurf, juenger als der laufende Stand (oder ohne lesbaren Stand), gewinnt -- die Handwahl bleibt
            E_, um_ = await self.hass.async_add_executor_job(_entwurf_lesen, self.hass.config.path())
            SE = _rekonf.standort_aus_entwurf(E_, self._KAT) if E_ is not None else None
            if SE is not None and (S is None or um_ > (res.get('datei_um') or 0)):
                S = SE
                self._rekonf.update(standort=S, quelle='entwurf')
                self._ziele.update(S['ziele'])
        if S is not None:
            self._antw = _rekonf.antworten_aus_plaetzen(S['plaetze'], S['geraete'])
            self._wahl.update(_rekonf.wahl_vor(S, self._Z))
            self._geraete_vor = list(S['geraete'])
            self._geraete_platz = dict(S['geraete_platz'])
        return await self.async_step_stufe1()

    def _rekonf_ziel_text(self):
        """REKONF_V1: auf der Seite des Einsprungs der Satz, welcher Wert zu aendern ist (er steht oben); sonst leer."""
        z = (self._rekonf or {}).get('ziel')
        if not z or z[1] != self._i or self._i >= len(self._seiten) or self._seiten[self._i][0] != z[2]:
            return ''
        return 'Zum \N{LATIN SMALL LETTER A WITH DIAERESIS}ndern ausgew\N{LATIN SMALL LETTER A WITH DIAERESIS}hlt: %s (ganz oben).' % _kern.anzeige(self._KAT, z[0])

    def _rekonf_text(self):
        """REKONF_V1: der Satz oben auf Stufe 1 (leer bei der Einrichtung)."""
        if self._rekonf is None:
            return ''
        if self._rekonf['standort'] is None:
            t = 'Neu konfigurieren: der heutige Stand war nicht lesbar \N{EN DASH} vorbelegt wie bei der Einrichtung.'
        elif self._rekonf.get('quelle') == 'entwurf':   # REKONF_ENTWURF_V1
            t = 'Neu konfigurieren: vorbelegt mit Deinem zuletzt gesendeten Entwurf (er ist neuer als der laufende Stand).'
        else:
            t = 'Neu konfigurieren: vorbelegt mit dem, was heute eingerichtet ist.'
        if self._rekonf['rolle']:
            t += ' Nach dieser Seite (und \N{DOUBLE LOW-9 QUOTATION MARK}Genauer\N{LEFT DOUBLE QUOTATION MARK}, falls sie kommt) geht es direkt zu \N{DOUBLE LOW-9 QUOTATION MARK}%s\N{LEFT DOUBLE QUOTATION MARK}.' % _kern.anzeige(self._KAT, self._rekonf['rolle'])
        return t + '\n\n'

    # ---------------------------------------------------------------- Stufe 1 und 2: der Baum
    def _knoten(self, stufe):
        """-> [(feldname, frage)] der gestellten Knoten dieser Stufe, in der Reihenfolge von BAUM (kern.baum); V5: Stufe 2 = kern.stufe2 (dazu die Stellweg-Fragen)."""
        Q = {f['knoten']: f for f in self._E['fragen'] if f['stufe'] == 'baum'}
        _p, _f, gestellt = _kern.baum(self._antw)
        L = []
        for f in ([Q[k] for k in gestellt if k in Q and Q[k]['eltern'] is None] if stufe == 1 else _kern.stufe2(self._E, self._antw)):
            k = f.get('knoten')
            if k == _kern.GERAETE_KNOTEN and f.get('art') != 'adapter':
                n = len(next((g for g in self._E['fragen'] if g['id'] == 'verbraucher'), {}).get('angebot') or [])
                such = '%d Messungen gefunden' % n if n else 'nichts gefunden'
            else:
                such = _gefunden(f.get('grund'))
            if f.get('art') == 'frage':   # V16: Frage ohne Rolle -- Text und ihr Hinweis (kein Suchergebnis)
                L.append(('%s \u2013 %s' % (f['text'], f['hinweis']) if f.get('hinweis') else f['text'], f)); continue
            t_ = _kern.anzeige(self._KAT, f['adapter']) if f.get('art') == 'adapter' else f['text']
            if f.get('stufe') == 'baum' and f.get('hinweis'):   # BAUM_V2: der Satz unter der Frage
                t_ = '%s \u2013 %s' % (t_, f['hinweis'])
            L.append(('%s (%s)' % (t_, such), f))   # V9: Stellweg-Frage ohne Markennamen
        return L

    def _baum_schema(self, L, mit_ziel):
        S = {}
        for name, f in L:
            vor = self._antw.get(self._schl(f)) or (f['werte'][0] if f['vorbelegung'] == f['werte'][0] else None)   # nie 'ja' geraten; V13: der erste Wert ist nein bzw. niemand
            key = vol.Optional(name, default=vor) if vor else vol.Optional(name)
            S[key] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=w, label=t) for w, t in zip(f['werte'], f['werte_text'])], mode=selector.SelectSelectorMode.LIST))
        if mit_ziel:
            for n_, z in self._ziel_namen(mit_ziel).items():
                d = (self._KAT.get('ziele') or {})[z] or {}
                vz_ = self._ziele.get(z) or (d.get('vorgabe') if z not in _kern.ZIEL_OHNE_VORBELEGUNG else None)   # BAUM_V2: ohne Vorbelegung waehlt der Mensch
                S[vol.Required(n_, default=vz_) if vz_ else vol.Required(n_)] = selector.SelectSelector(selector.SelectSelectorConfig(
                    options=[selector.SelectOptionDict(value=str(w), label=wert_anzeige(self._KAT, z, w)) for w in d.get('werte') or []], mode=selector.SelectSelectorMode.LIST))
        return vol.Schema(S)

    def _ziel_namen(self, stufe=1):
        """BAUM_V2: die Ziele dieser Seite -- Stufe 1 die ohne nur_mit, Stufe 2 die mit nur_mit, deren Platz der Baum traegt (sonst gilt still die Vorgabe)."""
        namen = {}
        pl = _kern.baum(self._antw)[0] if stufe == 2 else set()
        for z, d in sorted((self._KAT.get('ziele') or {}).items()):
            nm = _kern.ZIEL_NUR_MIT.get(z)
            if (stufe == 1) != (nm is None) or (stufe == 2 and not set(nm) & set(pl)):
                continue
            t = _kern.anzeige(self._KAT, z)   # V9
            namen[(t.split('?', 1)[0] + '?') if '?' in t else z] = z
        return namen

    @staticmethod
    def _schl(f):
        """V5: der Schluessel der Antwort -- Knoten des Baums, bei einer Stellweg-Frage ihre id (adapter.<name>)."""
        return f['id'] if f.get('art') in ('adapter', 'frage') else f['knoten']   # V16: auch die Fragen ohne Rolle

    def _baum_antworten(self, L, user_input):
        """-> Zahl der offenen Felder; traegt die gueltigen Antworten in self._antw."""
        offen = 0
        for name, f in L:
            w = user_input.get(name)
            if w in f['werte']:
                self._antw[self._schl(f)] = w
            else:
                offen += 1
        return offen

    async def async_step_stufe1(self, user_input=None) -> ConfigFlowResult:
        L = self._knoten(1)
        fehler = {}
        if user_input is not None:
            offen = self._baum_antworten(L, user_input)
            if not self._ziele_lesen(1, user_input):
                fehler['base'] = 'ziel'
            if offen:
                fehler['base'] = 'offen'
            if not fehler and STUFE1_NEU:   # STUFE1_NEU_V1: die Steller auf Stufe 2 aus den Antworten von Stufe 1 (was offen ist, wie die erste Rechnung es annimmt)
                try:
                    self._E = await self.hass.async_add_executor_job(rechne_antworten, self._Z, self._G, dict(self._E0['antworten'], **self._antw))
                except Exception as x:   # noqa: BLE001
                    return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
            if not fehler:
                return await self.async_step_stufe2()
        n = sum(1 for _n, f in L if self._schl(f) not in self._antw and f['vorbelegung'] != f['werte'][0])
        return self.async_show_form(step_id='stufe1', data_schema=self._baum_schema(L, 1), errors=fehler, description_placeholders={
            'rekonf': self._rekonf_text(),   # REKONF_V1
            'offen': ('noch %d offen' % n) if n else 'alle beantwortet',
            'ziele': '\n\n'.join(_kern.anzeige(self._KAT, z) for z in self._ziel_namen(1).values())})   # V9; BAUM_V2: nur die Ziele dieser Seite

    def _ziele_voll(self):
        """BAUM_V2: alle Ziele des Katalogs fuer den Entwurf -- gewaehlt, sonst die Vorgabe; ein Ziel mit nur_mit ohne seinen Platz gilt immer mit der Vorgabe
        (wie der Entwurf der CLI; ein alter Wert aus Neu konfigurieren bleibt dort nicht stehen)."""
        pl = set(_kern.baum(self._antw)[0])
        Z = {}
        for z, d in sorted((self._KAT.get('ziele') or {}).items()):
            nm = _kern.ZIEL_NUR_MIT.get(z)
            frei = nm is None or bool(set(nm) & pl)
            Z[z] = self._ziele.get(z, (d or {}).get('vorgabe')) if frei else (d or {}).get('vorgabe')
        return Z

    def _ziele_lesen(self, stufe, user_input):
        """BAUM_V2: die Ziele dieser Seite aus der Eingabe -> False, wenn eins keinen Wert des Katalogs hat."""
        ZL = self._KAT.get('ziele') or {}
        gut = True
        for n_, z in self._ziel_namen(stufe).items():
            w = user_input.get(n_)
            if w in ((ZL[z] or {}).get('werte') or []):
                self._ziele[z] = w
            else:
                gut = False
        return gut

    async def async_step_stufe2(self, user_input=None) -> ConfigFlowResult:
        L = self._knoten(2)
        if not L and not self._ziel_namen(2):   # BAUM_V2: die Seite auch nur fuer die Ziele der Waermepumpe
            return await self._werte_start()
        fehler = {}
        if user_input is not None:
            if not self._ziele_lesen(2, user_input):
                fehler['base'] = 'ziel'
            if self._baum_antworten(L, user_input):
                fehler['base'] = 'offen'
            if not fehler:
                return await self._werte_start()
        n = sum(1 for _n, f in L if self._schl(f) not in self._antw and f['vorbelegung'] != f['werte'][0])
        return self.async_show_form(step_id='stufe2', data_schema=self._baum_schema(L, 2), errors=fehler,
                                    description_placeholders={'offen': ('noch %d offen' % n) if n else 'alle beantwortet',
                                                              'ziele': '\n\n'.join(_kern.anzeige(self._KAT, z) for z in self._ziel_namen(2).values())})

    # ---------------------------------------------------------------- Werte je Gruppe (feste Schritt-IDs)
    async def _werte_start(self):
        E0 = self._E
        try:   # V4: mit den Antworten neu rechnen (Werte, Listen, Geraete, Entdoppeln nur fuer die Plaetze, die der Baum traegt)
            self._E = await self.hass.async_add_executor_job(rechne_antworten, self._Z, self._G, dict(self._antw))
        except Exception as x:   # noqa: BLE001
            return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
        geht_nicht = {f['id'] for f in self._E['fragen'] if f.get('art') == 'adapter' and f['id'] in self._antw and self._E['antworten'].get(f['id']) != self._antw[f['id']]}
        if geht_nicht:   # V13: wer stellt -- der Kern nimmt mit diesen Antworten einen gewaehlten Steller nicht an (z. B. ohne die Wallbox): zurueck auf die Seite, nie still ein anderer
            self._E = E0
            L = self._knoten(2)
            return self.async_show_form(step_id='stufe2', data_schema=self._baum_schema(L, 2), errors={name: 'steller' for name, f in L if f['id'] in geht_nicht} or {'base': 'steller'},
                                        description_placeholders={'offen': 'alle beantwortet', 'ziele': '\n\n'.join(_kern.anzeige(self._KAT, z) for z in self._ziel_namen(2).values())})
        self._wahl = {o['rolle']: o['entity'] for o in self._E['ohne_frage']}
        self._seiten = _kern.werte_seiten(self._E, self._KAT, self._antw)
        self._i = 0
        if self._rekonf is not None:   # REKONF_V1
            self._rekonf_seiten()
        return await self._werte_weiter()

    def _rekonf_seiten(self):
        """REKONF_V1, nach dem Neu-Rechnen: die Werte und Geraete des Standorts stehen vor dem Vorschlag; mit vorgemerkter Rolle beginnen die Werte-Seiten
        bei ihrer Seite (rekonf.einsprung) -- die Seiten davor behalten, was vorbelegt ist, wie ein Weiter ohne Aenderung."""
        S = self._rekonf['standort']
        if S is not None:
            self._wahl.update(_rekonf.wahl_vor(S, self._Z))
        if self._geraete_vor is not None:
            qv = next((f for f in self._E['fragen'] if f['id'] == 'verbraucher'), None) or {'angebot': [], 'vorbelegung': []}
            self._verbr = self._verbr_bauen(self._geraete_gueltig(self._geraete_vor), qv)
        rolle = self._rekonf.get('rolle')
        if rolle:
            seiten, i, grund = _rekonf.einsprung(self._KAT, self._seiten, rolle, self._antw, {o['rolle'] for o in self._E['ohne_frage']})
            self._rekonf['grund'] = grund
            if i is not None:
                self._seiten, self._i = seiten, i
                self._rekonf['ziel'] = (rolle, i, seiten[i][0])
            self._rekonf['rolle'] = None   # einmal (ein Zurueck auf Stufe 2 springt nicht noch einmal)

    def _geraete_gueltig(self, ents):
        """REKONF_V1: die Geraete des Standorts, die die Geraete-Seite annaehme (bekannt, Leistung in W, keine Rolle)."""
        rollen = {y for v in self._wahl.values() for y in (v if isinstance(v, list) else [v]) if y}
        return [x for x in ents if isinstance(x, str) and _EID.match(x) and x in self._Z and x.startswith('sensor.')
                and ((self._Z[x].get('attributes') or {}).get('unit_of_measurement')) == 'W' and x not in rollen]

    def _verbr_bauen(self, sel, qv):
        """Die gewaehlten Geraete -> [{'entity', 'platz', 'text'}]: zuerst die aus dem Angebot (seine Reihenfolge), dann die eingetippten. REKONF_V1: ein
        Geraet, das der Standort traegt, behaelt seinen Platz dort (bei der Einrichtung leer: wie vorher)."""
        ang = [a['entity'] for a in qv['angebot']]
        P = self._geraete_platz
        return ([dict(a, platz=P.get(a['entity'], a.get('platz'))) for a in qv['angebot'] if a['entity'] in sel]
                + [{'entity': x, 'platz': P.get(x), 'text': ''} for x in sel if x not in ang])

    async def _werte_weiter(self):
        if self._i >= len(self._seiten):
            if not self._tarif and self._angaben(_kern.ANGABEN_SEITE):   # V13: die Angaben am Netz, wenn alle Werte feststehen
                return await self.async_step_tarif()
            return await self.async_step_abschluss()
        return await getattr(self, 'async_step_' + self._seiten[self._i][0])()

    async def async_step_strom(self, user_input=None) -> ConfigFlowResult:
        return await self._werte('strom', user_input)

    async def async_step_speicher(self, user_input=None) -> ConfigFlowResult:
        return await self._werte('speicher', user_input)

    async def async_step_auto(self, user_input=None) -> ConfigFlowResult:
        return await self._werte('auto', user_input)

    async def async_step_waerme_waermepumpe(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_waermepumpe', user_input)

    async def async_step_waerme_puffer(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_puffer', user_input)

    async def async_step_waerme_warmwasser(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_warmwasser', user_input)

    async def async_step_waerme_heizstab(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_heizstab', user_input)

    async def async_step_waerme_holzkessel(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_holzkessel', user_input)

    async def async_step_waerme_solarthermie(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_solarthermie', user_input)

    async def async_step_waerme_haus(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_haus', user_input)

    async def async_step_waerme_nebengebaeude(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_nebengebaeude', user_input)

    async def async_step_umgebung(self, user_input=None) -> ConfigFlowResult:
        return await self._werte('umgebung', user_input)

    async def async_step_steuerung(self, user_input=None) -> ConfigFlowResult:   # V5: die Felder der Stellwege
        return await self._werte('steuerung', user_input)

    # ---------------------------------------------------------------- V13: Angaben (Kennwerte als Zahl)
    def _angaben(self, gid):
        """V13: die Angaben dieser Seite fuer die Antworten des Baums und die Wahl bis hier (kern.angaben) -> [(frage, feldname)]; der Feldname nennt den Bereich."""
        return [(q, '%s (%s bis %s)' % (q['text'], _kern._zahl_text(q['bereich'][0]), _kern._zahl_text(q['bereich'][1])))
                for q in _kern.angaben(self._KAT, self._antw, self._wahl, self._E.get('fehlt') or ()) if q['seite'] == gid]

    def _angaben_lesen(self, ang, user_input, fehler):
        """V13: die Zahlenfelder der Seite -> {schluessel: Zahl | None}; ausserhalb des Katalog-Bereichs Fehler bereich (nie gekappt), zwei Angaben einer Gruppe nur_eines."""
        W, gr = {}, {}
        for q, name in ang:
            w = user_input.get(name)
            k = '%s.%s' % (q['platz'], q['kennwert'])
            if w in (None, ''):
                W[k] = None
            elif _kern.angabe_fehler(self._KAT, q['platz'], q['kennwert'], w):
                fehler[name] = 'bereich'
            else:
                W[k] = w
                if q.get('gruppe'):
                    gr[q['gruppe']] = gr.get(q['gruppe'], 0) + 1
        if any(n > 1 for n in gr.values()):
            fehler['base'] = 'nur_eines'
        return W

    def _angaben_merken(self, W):
        for k, w in W.items():
            if w is None:
                self._angabe.pop(k, None)
            else:
                self._angabe[k] = w

    def _angaben_schema(self, ang, S):
        for q, name in ang:
            v = self._angabe.get('%s.%s' % (q['platz'], q['kennwert']))
            S[vol.Optional(name, description={'suggested_value': v}) if v is not None else vol.Optional(name)] = selector.NumberSelector(
                selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX, step='any'))   # ohne min/max: ausserhalb lehnt _angaben_lesen mit Klartext ab
        return ['- %s: %s' % (name, _kern.hinweis(q['grund'])) for q, name in ang]

    async def async_step_tarif(self, user_input=None) -> ConfigFlowResult:   # V13: die Angaben am Netz (fester Preis, Einspeisung, Verbrauch), nach den Werten
        ang = self._angaben(_kern.ANGABEN_SEITE)
        fehler = {}
        if user_input is not None:
            W = self._angaben_lesen(ang, user_input, fehler)
            if not fehler:
                self._angaben_merken(W)
                self._tarif = True
                return await self.async_step_abschluss()
        S = {}
        pr = self._angaben_schema(ang, S)
        return self.async_show_form(step_id='tarif', data_schema=vol.Schema(S), errors=fehler, description_placeholders={'angaben': '\n'.join(pr)})

    def _rollen_info(self, rollen):
        """-> [(rolle, feldname, vorbelegung, angebot[entity], liste, grund)] fuer die Felder einer Seite."""
        K = self._KAT['eintraege']
        F = {f['rolle']: f for f in self._E['fragen'] if f.get('rolle')}
        O = {o['rolle'] for o in self._E['ohne_frage']}   # REKONF_V1: eine sicher erkannte Rolle steht nur durch den Einsprung als Feld da
        L, gesehen = [], set()
        for k in rollen:
            e = K[k]
            liste = bool(e.get('liste'))
            if k in F:
                vb, grund, ang = F[k]['vorbelegung'], F[k]['grund'], [c['entity'] for c in F[k]['angebot']]
            elif k in O:   # REKONF_V1: sicher erkannt -- das Angebot des Vorschlags, kein Grund
                vb, grund, ang = ([] if liste else None), '', [c['entity'] for c in (self._V.get(k) or [])[:_kern.ANGEBOT]]
            else:   # Pflicht ohne Kandidat an einem Platz mit Ja
                vb, grund, ang = ([] if liste else None), 'kein Kandidat gefunden', [c['entity'] for c in (self._V.get(k) or [])[:_kern.ANGEBOT]]
            if k in self._wahl:
                vb = self._wahl[k]
            name = _kern.anzeige(self._KAT, k) + (PFLICHT if _pflicht_sichtbar(e) else '')   # KURZ_V1: anzeige nimmt den kurzen Feldnamen (frage); V9; REKONF_V1; PFLICHT_LIVE_V1: jede Pflicht sichtbar, nicht nur ohne Kandidat
            if name in gesehen:
                name = '%s [%s]' % (name, k)
            gesehen.add(name)
            L.append((k, name, vb, ang, liste, grund))
        return L

    async def _werte(self, gid, user_input):
        _g, rollen, sicher = self._seiten[self._i]
        info = self._rollen_info(rollen)
        angz = self._angaben(gid)   # V13: die Angaben dieses Platzes (haengen nur am Baum)
        fehler = {}
        if user_input is not None:
            gew = {a['entity'] for a in self._verbr}   # V10: die Geraete stehen fest, sobald die Geraete-Seite durch ist
            hier_ = {k for k, *_r in info}
            feld_ = {kk for _g3, rr, _s3 in self._seiten for kk in rr}   # ZWEIT_V1: nur Rollen mit einem Feld -- eine still zugeordnete laesst sich nirgends loesen
            sonst_ = doppelt_gegen(self._wahl, hier_, feld_)   # DOPPELT_V1: die Einzel-Wahl der anderen Seiten
            for k, name, _vb, _ang, liste, _g2 in info:
                w = user_input.get(name)
                el = (w if isinstance(w, list) else [w]) if w not in (None, '', []) else []
                if any(not isinstance(x, str) or not _EID.match(x) or x not in self._Z for x in el):
                    fehler[name] = 'unbekannt'
                elif any(x in gew for x in el):
                    fehler[name] = 'schon_geraet'   # V10 (Fund Nacht 9 Nr. 6)
                elif not liste and any(x in sonst_ for x in el):
                    fehler[name] = 'doppelt'   # DOPPELT_V1 (19.12.2026, Fund zweiter Standort): eine Entity traegt hoechstens eine Einzel-Rolle (Listen duerfen sie mittragen: ein Wechselrichter allein ist Summe und Glied)
                if not liste:
                    sonst_.update(el)
            W = self._angaben_lesen(angz, user_input, fehler)   # V13
            if not fehler and gid == _kern.STEUERUNG and STELLER_FELD:   # STELLER_FELD_V1: geht jeder gewaehlte Steller mit dieser Wahl noch?
                w2 = dict(self._wahl)
                for k, name, _vb, _ang, liste, _g2 in info:
                    w = user_input.get(name)
                    w2[k] = [x for x in (w or []) if x] if liste else (w or None)
                w2 = {k: v for k, v in w2.items() if v not in (None, [])}
                try:
                    raus = await self.hass.async_add_executor_job(rechne_steller, self._Z, self._KAT, dict(self._E['antworten']), self._ziele_voll(), w2)
                except Exception as x:   # noqa: BLE001
                    return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
                if raus:   # die Stellglieder der Stellwege, die nur evcc stellt (an ihnen haengt, ob evcc erkannt ist: kern.evcc_erkannt), sonst die Seite
                    ev = set(_kern.evcc_wege(self._KAT)) if 'evcc' in raus.values() else set()
                    KE = self._KAT['eintraege']
                    fehler.update({name: 'steller' for k, name, _vb, _ang, _l, _g2 in info if KE[k].get('adapter') in ev and set(KE[k].get('domain') or []) - set(_kern.LESEN)}
                                  or {'base': 'steller'})
            if not fehler:
                for kk in still_frei(self._wahl, hier_, feld_, {user_input.get(name) for k, name, _vb, _ang, liste, _g2 in info if not liste}):
                    del self._wahl[kk]   # ZWEIT_V1: die Wahl des Menschen schlaegt eine stille Zuordnung derselben Entity
                self._angaben_merken(W)
                for k, name, _vb, _ang, liste, _g2 in info:
                    w = user_input.get(name)
                    self._wahl[k] = [x for x in (w or []) if x] if liste else (w or None)
                self._i += 1
                if HELFER_FRAGE:   # HELFER_FRAGE_V1: fehlt hier ein Wert, den ein Helfer bilden kann, erst fragen
                    H = {}
                    if 'pv.heute_kwh' in hier_ and not self._wahl.get('pv.heute_kwh') and 'tag' not in self._helfer_gefragt:
                        H['tag_wh'] = helfer_quellen(self._Z, self._wahl, 'tag_wh')   # HELFER_V2: ein Tageszaehler in Wh ist der direkte Weg (nur umrechnen)
                        if not H['tag_wh']:
                            H['tag'] = helfer_quellen(self._Z, self._wahl, 'tag')
                    if 'netz.w' in hier_ and not self._wahl.get('netz.w') and 'netz' not in self._helfer_gefragt:
                        b_, e_ = helfer_quellen(self._Z, self._wahl, 'bezug'), helfer_quellen(self._Z, self._wahl, 'einsp')
                        if b_ and e_:
                            H['netz'] = (b_, e_)
                    if 'akku.lade_w' in hier_ and not self._wahl.get('akku.lade_w') and not self._wahl.get('akku.entlade_w') and 'akku' not in self._helfer_gefragt:
                        H['akku'] = helfer_quellen(self._Z, self._wahl, 'akku')
                    self._helfer = {a_: L_ for a_, L_ in H.items() if L_}
                    if self._helfer:
                        return await self.async_step_helfer()
                return await self._werte_weiter()
        S = {}
        for k, name, vb, ang, liste, _g2 in info:
            opt = [selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)) for x in ang]   # PFLICHT_LIVE_V1: mit dem Wert jetzt
            for x in (vb if isinstance(vb, list) else [vb]):
                if x and x not in ang:
                    opt.append(selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)))
            dom_ = set(self._KAT['eintraege'][k].get('domain') or [])   # ALLE_WAHL_V1 (19.12.2026, Fund zweiter Standort): nach den Vorschlaegen jede Entity der Domain -- Tippen findet alles, nicht nur den Filter
            da_ = {o['value'] for o in opt}
            opt += sorted((selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)) for x in self._Z if x.split('.', 1)[0] in dom_ and x not in da_), key=lambda o: (o['label'].lower(), o['value']))
            sel = selector.SelectSelector(selector.SelectSelectorConfig(options=opt, multiple=liste, custom_value=True, mode=selector.SelectSelectorMode.DROPDOWN))
            S[vol.Optional(name, description={'suggested_value': vb}) if vb else vol.Optional(name)] = sel   # vorgeschlagen, nicht default: ein geleertes Feld bleibt leer (Zweitpruefer e2311a)
        pr = ['- **%s**%s' % (name, ''.join(x for x in ((': ' + _kern.hilfe(self._KAT, k_)) if _kern.hilfe(self._KAT, k_) else '', (' Hinweis: %s.' % _kern.hinweis(g)) if g else '')))
              for k_, name, _vb, _a, _l, g in info]   # V9: Klartext statt Programmgrund; REKONF_V1: ohne Grund nur der Name; HILFE_V1: Feldname fett, dahinter die Rollenhilfe aus dem Katalog, der Hinweis zuletzt
        pa = self._angaben_schema(angz, S)   # V13: Zahlenfelder nach den Werten
        return self.async_show_form(step_id=gid, data_schema=vol.Schema(S), errors=fehler, description_placeholders={
            'nr': str(self._i + 1), 'n': str(len(self._seiten)),
            'sicher': ('%d %s sicher erkannt (steh%s im Entwurf).' % (sicher, 'Wert' if sicher == 1 else 'Werte', 't' if sicher == 1 else 'en')) if sicher else 'Keine Werte sicher erkannt.',   # V9 (Pruefer Laie)
            'pruefen': '\n\n'.join(x for x in (self._rekonf_ziel_text(), ((PFLICHT_SATZ + '\n' + '\n'.join(pr)) if pr else ''), (('Als Zahl eintragen (leer hei\u00dft: nicht angegeben):\n' + '\n'.join(pa)) if pa else '')) if x)})

    async def _plus_lesen(self, quellen, soc):
        """PLUS_VERLAUF_V1: der Verlauf (Recorder, nur lesend) der Quellen und des Ladestands -> {quelle: laden|entladen|None}. Ohne Ladestand,
        ohne Recorder oder bei jedem Fehler None je Quelle (dann bleibt die Frage)."""
        R = {q: None for q in quellen}
        if not isinstance(soc, str) or not soc:
            return R
        try:
            from datetime import timedelta
            from homeassistant.components.recorder import get_instance, history
            from homeassistant.util import dt as dt_util
            ende = dt_util.utcnow()
            ids = [soc] + list(quellen)
            V = await get_instance(self.hass).async_add_executor_job(
                lambda: history.get_significant_states(self.hass, ende - timedelta(hours=PLUS_STUNDEN), ende, ids, significant_changes_only=False))

            def reihe(e):
                out = []
                for st in V.get(e) or []:
                    try:
                        out.append((st.last_changed.timestamp(), float(st.state)))
                    except (TypeError, ValueError, AttributeError):
                        continue
                return out
            S = reihe(soc)
            for q in quellen:
                R[q] = plus_aus_verlauf(reihe(q), S)
        except Exception as x:   # noqa: BLE001 -- ohne Verlauf bleibt die Frage, nie still falsch
            import logging
            logging.getLogger(__name__).info('Einrichtung: Vorzeichen des Akku-Werts aus dem Verlauf nicht lesbar (%s) -- die Frage bleibt', type(x).__name__)
        return R

    async def async_step_helfer(self, user_input=None) -> ConfigFlowResult:
        """HELFER_FRAGE_V1 (19.12.2026, Fund zweiter Standort): ein fehlender Pflichtwert, den ein normaler HA-Helfer bilden kann (helfer.py von E) --
        nur nach dem Ja des Menschen angelegt; Nein laesst das Feld leer. Danach steht die neue Entity in der Wahl wie von Hand gewaehlt."""
        from . import helfer as _helfer
        H = self._helfer
        fehler, ph = {}, {'fehler': ''}
        if 'akku' in H and PLUS_VERLAUF and self._plus is None:   # PLUS_VERLAUF_V1: je Quelle das Vorzeichen aus dem Verlauf (unklar: die Frage bleibt)
            self._plus = await self._plus_lesen(H['akku'], self._wahl.get('akku.soc'))
        PL = self._plus or {}
        if user_input is not None:
            try:
                q = user_input.get(H_TAG)
                if 'tag' in H and q in H['tag']:
                    r = await _helfer.tageszaehler(self.hass, q, 'PV Erzeugung heute')
                    self._wahl['pv.heute_kwh'] = r['entity']
                q = user_input.get(H_TAG_WH)   # HELFER_V2
                if 'tag_wh' in H and q in H['tag_wh']:
                    r = await _helfer.tageszaehler(self.hass, q, 'PV Erzeugung heute', schon_taeglich=True)
                    self._wahl['pv.heute_kwh'] = r['entity']
                qb, qe = user_input.get(H_BEZUG), user_input.get(H_EINSP)
                if 'netz' in H and qb in H['netz'][0]:
                    if qe not in H['netz'][1] or qe == qb:
                        fehler[H_EINSP] = 'einsp'
                    else:
                        r = await _helfer.netto(self.hass, qb, qe, 'Netz Leistung')
                        self._wahl['netz.w'] = r['entity']
                q, plus = user_input.get(H_AKKU), user_input.get(H_PLUS)
                if plus not in ('laden', 'entladen') and PL.get(q) in ('laden', 'entladen'):   # PLUS_VERLAUF_V1: aus dem Verlauf erkannt, die Frage entfaellt
                    plus = PL[q]
                if 'akku' in H and q in H['akku']:
                    if plus not in ('laden', 'entladen'):
                        fehler[H_PLUS] = 'plus'
                    else:
                        r = await _helfer.vorzeichen_teilen(self.hass, q, 'Hausakku', plus == 'laden')
                        self._wahl['akku.lade_w'], self._wahl['akku.entlade_w'] = r['laden'], r['entladen']
            except _helfer.HelferFehler as x:
                fehler['base'] = 'helfer'; ph['fehler'] = str(x)[:200]
            if not fehler:
                self._helfer_gefragt |= set(H) | ({'tag'} if 'tag_wh' in H else set())
                self._helfer = {}
                self._Z = zustaende(self.hass)   # die neuen Helfer gehoeren jetzt zu den Zustaenden (Pruefung der Wahl)
                return await self._werte_weiter()
        S, T = {}, []
        if 'tag' in H:
            T.append('**PV: Erzeugung heute** fehlt. Es gibt einen Gesamtz\u00e4hler. Soll ich daraus einen Tagesz\u00e4hler anlegen? '
                     'Das ist ein normaler Helfer in Home Assistant, du kannst ihn jederzeit l\u00f6schen.')
            S[vol.Required(H_TAG, default=H_NEIN)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)) for x in H['tag']] + [selector.SelectOptionDict(value=H_NEIN, label='Nein, nichts anlegen')],
                mode=selector.SelectSelectorMode.DROPDOWN))
        if 'tag_wh' in H:   # HELFER_V2
            T.append('**PV: Erzeugung heute** fehlt. Es gibt einen Tagesz\u00e4hler in Wh. Soll ich ihn in kWh umrechnen? '
                     'Das ist ein normaler Helfer in Home Assistant, du kannst ihn jederzeit l\u00f6schen.')
            S[vol.Required(H_TAG_WH, default=H_NEIN)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)) for x in H['tag_wh']] + [selector.SelectOptionDict(value=H_NEIN, label='Nein, nichts anlegen')],
                mode=selector.SelectSelectorMode.DROPDOWN))
        if 'netz' in H:   # HELFER_V2
            T.append('**Netz: Leistung jetzt** fehlt. Es gibt Bezug und Einspeisung getrennt. Soll ich daraus einen Wert machen (Plus = Bezug)?')
            S[vol.Required(H_BEZUG, default=H_NEIN)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)) for x in H['netz'][0]] + [selector.SelectOptionDict(value=H_NEIN, label='Nein, nichts anlegen')],
                mode=selector.SelectSelectorMode.DROPDOWN))
            S[vol.Optional(H_EINSP)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)) for x in H['netz'][1]], mode=selector.SelectSelectorMode.DROPDOWN))
        if 'akku' in H:
            klar = [x for x in H['akku'] if PL.get(x) in ('laden', 'entladen')]
            if klar and len(klar) == len(H['akku']):   # PLUS_VERLAUF_V1: das Vorzeichen steht fest, keine Frage danach
                T.append('**Hausakku: Laden und Entladen** fehlen. Es gibt nur einen Wert mit Vorzeichen. Soll ich ihn in zwei Werte teilen? '
                         'Das Vorzeichen habe ich aus dem Verlauf erkannt (unten vorgew\u00e4hlt, du kannst es \u00e4ndern): %s.' % '; '.join('%s: Plus hei\u00dft %s' % (_wahl_label(self._Z, x), 'L\u00e4dt' if PL[x] == 'laden' else 'Entl\u00e4dt') for x in klar))
            else:
                T.append('**Hausakku: Laden und Entladen** fehlen. Es gibt nur einen Wert mit Vorzeichen. Soll ich ihn in zwei Werte teilen? '
                         'Schau auf den Wert jetzt: L\u00e4dt der Akku gerade, hei\u00dft Plus \u201eL\u00e4dt\u201c.')
            S[vol.Required(H_AKKU, default=H_NEIN)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)) for x in H['akku']] + [selector.SelectOptionDict(value=H_NEIN, label='Nein, nichts anlegen')],
                mode=selector.SelectSelectorMode.DROPDOWN))
            pv_ = {PL.get(x) for x in H['akku']}   # vorgewaehlt nur, wenn es fuer jede angebotene Quelle dasselbe ist (sonst passt es nicht zur gewaehlten)
            vor = (next(iter(pv_)) if len(pv_) == 1 and None not in pv_ else None) or ('entladen' if H['akku'][0].startswith('sensor.evcc_') else None)   # evcc: Plus heisst Entladen (nur vorgeschlagen; angelegt wird erst nach der Wahl einer Quelle)
            # Zweitpruefer 13: das Feld bleibt, auch wenn der Verlauf das Vorzeichen kennt -- vorgewaehlt, aenderbar
            S[vol.Optional(H_PLUS, description={'suggested_value': vor}) if vor else vol.Optional(H_PLUS)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value='laden', label='Plus = Akku l\u00e4dt'), selector.SelectOptionDict(value='entladen', label='Plus = Akku entl\u00e4dt')],
                mode=selector.SelectSelectorMode.LIST))
        ph['text'] = '\n\n'.join(T)
        return self.async_show_form(step_id='helfer', data_schema=vol.Schema(S), errors=fehler, description_placeholders=ph)

    async def async_step_geraete(self, user_input=None) -> ConfigFlowResult:
        Q = {f['id']: f for f in self._E['fragen']}
        qv, qs = Q.get('verbraucher') or {'angebot': [], 'vorbelegung': []}, Q.get('verbraucher_schaltbar')
        # STELLEN_FRAGE_V1 + STELLEN_SPERRE_V1: das Angebot mit den Werten, die bis hier gewaehlt sind (nicht mit den Kandidaten des ersten Vorschlags) --
        # nichts hinter einem Stellweg des Katalogs, je Einstellung ein Eintrag; leer = kein Feld
        self._stellen_angebot = _kern.stellen_angebot(self._KAT, self._Z, self._G, qv['angebot'], self._wahl)[0]
        qst = {'angebot': self._stellen_angebot} if self._stellen_angebot else None
        ang = [a['entity'] for a in qv['angebot']]
        fehler = {}
        if user_input is not None:
            sel = [x for x in (user_input.get(GERAETE) or []) if x]
            sw = [x for x in (user_input.get(SCHALTBAR) or []) if x] if qs else []
            if any(not isinstance(x, str) or not _EID.match(x) or x not in self._Z for x in sel):
                fehler[GERAETE] = 'unbekannt'
            elif any(not x.startswith('sensor.') or ((self._Z[x].get('attributes') or {}).get('unit_of_measurement')) != 'W' for x in sel):   # V8 (Pruefer Gegner Nacht 9)
                fehler[GERAETE] = 'keine_leistung'
            elif set(sel) & {y for v in self._wahl.values() for y in (v if isinstance(v, list) else [v]) if y}:   # V8: eine Entity traegt nie Wert und Geraet zugleich
                fehler[GERAETE] = 'schon_rolle'
            elif any(x not in sel for x in sw):
                fehler[SCHALTBAR] = 'schaltbar'
            st = [x for x in (user_input.get(STELLEN) or []) if x] if qst else []   # STELLEN_FRAGE_V1
            sta = {a['entity']: a for a in (qst or {}).get('angebot') or []}
            if not fehler and st:
                stg = {x: next((w for w in sta[x]['geraete'] if w in sel), None) for x in st if x in sta}   # STELLEN_SPERRE_V1: das erste gewaehlte Geraet, an dem die Einstellung haengt
                if any(x not in sta or stg[x] is None for x in st):
                    fehler[STELLEN] = 'stellen'
                elif len(set(stg.values())) != len(st):
                    fehler[STELLEN] = 'stellen_doppelt'
                elif set(st) & {y for v in self._wahl.values() for y in (v if isinstance(v, list) else [v]) if y}:
                    fehler[STELLEN] = 'stellen_rolle'
            if not fehler:
                self._verbr = self._verbr_bauen(sel, qv)   # REKONF_V1: eine Stelle fuer Seite und Vorbelegung
                self._geraete_vor = None
                self._schalt = set(sw)
                self._stellen_wahl, self._stellen, self._st_i = [dict(sta[x], geraet=stg[x]) for x in st], [], 0   # STELLEN_FRAGE_V1
                if self._stellen_wahl:
                    return await self.async_step_stellen()
                self._i += 1
                return await self._werte_weiter()
        vor = [a['entity'] for a in self._verbr] if self._verbr else list(qv['vorbelegung'])
        lab = lambda a: ('%s \u00b7 %s' % (a['text'], _anzeige(self._Z, a['entity']))) if a.get('text') else _anzeige(self._Z, a['entity'])
        S = {vol.Optional(GERAETE, description={'suggested_value': vor}) if vor else vol.Optional(GERAETE): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=a['entity'], label=lab(a)) for a in qv['angebot']], multiple=True, custom_value=True,
            mode=selector.SelectSelectorMode.DROPDOWN))}
        if qs:   # nie geraten: ohne Vorbelegung
            S[vol.Optional(SCHALTBAR)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=a['entity'], label=lab(a)) for a in qs['angebot']], multiple=True, mode=selector.SelectSelectorMode.DROPDOWN))
        if qst:   # STELLEN_FRAGE_V1: nie geraten, ohne Vorbelegung
            S[vol.Optional(STELLEN)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=a['entity'], label='%s \u00b7 %s' % (a['geraet_text'], _anzeige(self._Z, a['entity']))) for a in qst['angebot']],
                multiple=True, mode=selector.SelectSelectorMode.DROPDOWN))
        return self.async_show_form(step_id='geraete', data_schema=vol.Schema(S), errors=fehler, description_placeholders={
            'nr': str(self._i + 1), 'n': str(len(self._seiten)), 'anzahl': str(len(ang)), 'vorschlag': str(len(qv['vorbelegung']))})

    # ---------------------------------------------------------------- STELLEN_FRAGE_V1: Normalzustand und Ablauf je gewaehlter Einstellung
    async def async_step_stellen(self, user_input=None) -> ConfigFlowResult:
        """STELLEN_FRAGE_V1 (kern EINRICHTUNG_V14): je Einstellung, die auf der Geraete-Seite unter 'stellen' gewaehlt ist, eine Seite -- Normalzustand
        (Schalter: aus/an, Auswahl: eine Option, Zahl: im Bereich der Einstellung) und Ablauf. Der Eintrag entsteht in kern.stellweg_bauen (eine Wahrheit
        mit werkzeug/einrichtung.py); gestellt wird hier nichts."""
        q = self._stellen_wahl[self._st_i]
        eid = q['entity']
        N = _kern.stellen_normal(self._KAT, self._Z, eid) or {'art': None, 'werte': [], 'bereich': None, 'einheit': None, 'vor': None}
        fehler = {}
        if user_input is not None:
            nw = user_input.get(STELLEN_NORMAL)
            try:
                if N['art'] == 'zahl' and isinstance(nw, str):
                    nw = float(nw.replace(',', '.'))
                self._stellen.append({'geraet': q['geraet'], 'stellweg': _kern.stellweg_bauen(self._KAT, self._Z, eid, nw, user_input.get(STELLEN_ABLAUF), q)})
            except ValueError as x:
                fehler[STELLEN_ABLAUF if 'Ablauf' in str(x) else STELLEN_NORMAL] = 'stellen_ablauf' if 'Ablauf' in str(x) else 'stellen_normal'
            if not fehler:
                self._st_i += 1
                if self._st_i < len(self._stellen_wahl):
                    return await self.async_step_stellen()
                self._i += 1
                return await self._werte_weiter()
        if N['art'] == 'zahl':
            lo, hi = N['bereich'] or (None, None)
            kf = {'mode': selector.NumberSelectorMode.BOX, 'step': 'any'}
            kf.update({k: v for k, v in (('min', lo), ('max', hi), ('unit_of_measurement', N['einheit'])) if v is not None})
            feld = selector.NumberSelector(selector.NumberSelectorConfig(**kf))
        else:
            feld = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=w, label=t) for w, t in N['werte']],
                                                                         mode=selector.SelectSelectorMode.LIST))
        S = {(vol.Required(STELLEN_NORMAL, default=N['vor']) if N['vor'] is not None else vol.Required(STELLEN_NORMAL)): feld,
             vol.Required(STELLEN_ABLAUF, default=_kern.STELLEN_ABLAUF_S): selector.NumberSelector(selector.NumberSelectorConfig(
                 min=30, max=3600, step=1, unit_of_measurement='s', mode=selector.NumberSelectorMode.BOX))}
        bereich = ''
        if N['art'] == 'zahl' and N['bereich'] and None not in N['bereich']:
            bereich = ' (%s bis %s%s)' % (_kern._zahl_text(N['bereich'][0]), _kern._zahl_text(N['bereich'][1]), (' ' + N['einheit']) if N['einheit'] else '')
        return self.async_show_form(step_id='stellen', data_schema=vol.Schema(S), errors=fehler, description_placeholders={
            'nr': str(self._st_i + 1), 'n': str(len(self._stellen_wahl)), 'geraet': str(q.get('geraet_text') or 'Ger\u00e4t'),
            'einstellung': _anzeige(self._Z, eid), 'bereich': bereich, 'hinweis': _kern.STELLEN_HINWEIS})

    # ---------------------------------------------------------------- Abschluss
    def _bauen(self, umk):
        bauen = lambda *a: _kern.entwurf_bauen(*a, stellen=[q for q in self._stellen if q['geraet'] in {v['entity'] for v in self._verbr}], geraete=self._G)   # STELLEN_FRAGE_V1, STELLEN_SPERRE_V1
        return bauen(self._KAT, self._antw, self._ziele_voll(), self._wahl, umk, self._verbr, self._schalt,
                                   'ENTWURF der Integration %s (%s) -- nicht uebernommen' % (DOMAIN, INTEGRATION_VERSION),
                                   dict(self._angabe), _kern.ohne_vorlage(self._KAT, self._E.get('fehlt') or ()))   # V13: Angaben und ohne_vorlage

    def _offen(self):
        """V13: die Angaben, die fuer diese Antworten und diese Wahl gefragt sind (was davon fehlt, sagt kern.abschluss_text)."""
        return _kern.angaben(self._KAT, self._antw, self._wahl, self._E.get('fehlt') or ())

    async def async_step_abschluss(self, user_input=None) -> ConfigFlowResult:
        if self._AB is None:
            self._entwurf = self._bauen([])
            try:
                self._AB = await self.hass.async_add_executor_job(rechne_abschluss, self._Z, _MitGeraeten(self._entwurf, self._G))
            except Exception as x:   # noqa: BLE001
                return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
            self._hinweise = []
            for h in self._AB['vorzeichen']:
                n_ = '%s %+d W: %s' % (_kern.anzeige(self._KAT, schluessel_zu(self._KAT, h['ding'], h['feld']) or '%s/%s' % (h['ding'], h['feld'])), h['wert_w'], _kern.klartext(self._KAT, h['text']))   # V9
                self._hinweise.append((n_, h))
        if user_input is not None:
            umk = []
            for n_, h in self._hinweise:
                w = user_input.get(n_)
                if w not in [o['value'] for o in self._optionen(h)]:
                    return self._abschluss_form({'base': 'vorzeichen'})
                if w.startswith('umkehren:'):
                    umk.append(w.split(':', 1)[1])
            entwurf = self._bauen(umk)
            text = _kern.bericht(self._E, self._AB, self._KAT, entwurf, self._offen()) + self._antworten_text(entwurf)   # V13: mit den Hinweisen des Abschlusses
            try:
                aus = await self.hass.async_add_executor_job(schreiben, self.hass.config.path(), entwurf, text)
            except Exception as x:   # noqa: BLE001
                return self.async_abort(reason='schreibfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
            if self.source == SOURCE_RECONFIGURE:   # REKONF_V1: nur der Entwurf -- der Eintrag bleibt (seine Daten tragen den Standort nicht), kein Neuladen
                return self.async_abort(reason='entwurf_geschrieben', description_placeholders={'dinge': str(len(entwurf['dinge']))})
            return self.async_create_entry(title='Energiesteuerung', data={
                'entwurf': os.path.join(ORDNER, DATEI_ENTWURF), 'bericht': os.path.join(ORDNER, DATEI_BERICHT), 'um': time.strftime('%Y-%m-%d %H:%M:%S'),
                'version': INTEGRATION_VERSION, 'dinge': len(entwurf['dinge']), 'umkehren': len(entwurf.get('umkehren') or [])})
        return self._abschluss_form({})

    def _optionen(self, h):
        """je Vorzeichen-Hinweis die Antworten: Umkehren je in Frage kommender Rolle (Knoten: Netz ODER Wechselrichter -- Zweitpruefer e2311a), So lassen."""
        if h['ding'] == 'netz' and h['feld'] == 'w' and 'Knoten' in str(h.get('text')):
            kand = [('Netz umkehren', schluessel_zu(self._KAT, 'netz', 'w')), ('Wechselrichter umkehren', schluessel_zu(self._KAT, 'pv', 'ac_w'))]
        else:
            kand = [('Umkehren', schluessel_zu(self._KAT, h['ding'], h['feld']))]
        return [selector.SelectOptionDict(value='umkehren:' + s, label=t) for t, s in kand if s and s in _kern._A().UMKEHREN_FREI] + [selector.SelectOptionDict(value='so_lassen', label='So lassen')]   # UMKEHREN_V1: nur, was der Standort heute umkehren darf (basis.anlage.UMKEHREN_FREI)

    def _abschluss_form(self, fehler):
        S = {}
        for n_, _h in self._hinweise:
            S[vol.Optional(n_)] = selector.SelectSelector(selector.SelectSelectorConfig(options=self._optionen(_h), mode=selector.SelectSelectorMode.LIST))
        AB, E = self._AB, self._entwurf
        nr = sum(len(d['rollen']) for d in E['dinge'])
        drin = {(d['platz'], f) for d in E['dinge'] if d.get('platz') for f in d['rollen']}   # V6: nur, was im Entwurf steht (Laien-Pruefer Nacht 9: 2 zugeordnet, davon 3 bestaetigt)
        K = self._KAT['eintraege']
        nb = sum(1 for k, w in self._wahl.items() if w not in (None, '', []) and k not in {o['rolle'] for o in self._E['ohne_frage']}
                 and k in K and (K[k].get('platz'), K[k].get('feld')) in drin)
        zus = '%d Teile im Haus \u00b7 %d Werte zugeordnet, davon %d von dir best\u00e4tigt \u00b7 Ziel: %s' % (
            len(E['dinge']), nr, nb, ', '.join('%s %s' % (_kern.anzeige(self._KAT, k).split('?', 1)[0] + '?', wert_anzeige(self._KAT, k, v)) for k, v in sorted(E['ziele'].items())) or '-')   # V9
        pr = ['Pr\u00fcfung des Standorts: %s' % ('in Ordnung' if not AB['pruefe'] else '%d Befunde' % len(AB['pruefe']))]
        schwer = lambda x: 0 if ('keine Zuordnung' in x or x.startswith('Baustein') or 'dieselbe Entity' in x) else 1   # V8 (Pruefer Gegner Nacht 9): die schweren zuerst
        pb = sorted(AB['pruefe'], key=schwer)
        pr += ['- %s' % _kern.klartext(self._KAT, x) for x in pb[:8]] + (['- \u2026 und %d weitere' % (len(pb) - 8)] if len(pb) > 8 else [])   # V9: Kennungen als Text
        lv = AB['live']
        lr = [x for x in lv['befunde'] if (K.get(re.sub(r'\[\d+\]$', '', str(x).split(':', 1)[0])) or {}).get('gruppe') == 'rolle']   # Zweitpruefer e2711a: Listen-Rollen melden als schluessel[i]   # V9: nur die Werte des Standorts; was die Steuerung selbst anlegt, zaehlt nur
        ne = len(lv['befunde']) - len(lr)
        pr.append('Werte live: %s' % ('alle zugeordneten Werte liefern' if not lr else '%d zugeordnete Werte liefern nicht' % len(lr)))
        pr += ['- %s' % _kern.klartext(self._KAT, x).replace(' ist unavailable', ' liefert keinen Wert').replace(' ist unknown', ' liefert keinen Wert') for x in lr[:8]]   # V9 (Pruefer Laie)
        if ne:
            pr.append('(%d Werte, die die Steuerung selbst anlegt, fehlen noch in Home Assistant \u2013 kein Fehler der Einrichtung.)' % ne)
        vz = ('Messrichtung pr\u00fcfen: je Hinweis Umkehren oder So lassen (Umkehren nur, wo die Steuerung den Wert \u00fcberall umkehrt).' if self._hinweise else 'Messrichtung: alle Werte zeigen in die erwartete Richtung.')   # V9 (Pruefer Laie)
        hw = _kern.baum_luecken(self._antw) + _kern.abschluss_text(self._KAT, E, AB.get('evcc') or (), self._offen())   # V13: wer stellt, Angaben, was fehlt, Vorlagen ohne, evcc -- kein Befund; BAUM_V2: zuerst, was noch nicht geplant wird
        return self.async_show_form(step_id='abschluss', data_schema=vol.Schema(S), errors=fehler, description_placeholders={
            'zusammenfassung': zus, 'pruefung': '\n'.join(pr), 'hinweise': '\n'.join('- %s' % x for x in hw), 'vorzeichen': vz})

    def _antworten_text(self, entwurf):
        K = self._KAT['eintraege']
        O = {o['rolle']: o['entity'] for o in self._E['ohne_frage']}
        F = {f['rolle']: f['vorbelegung'] for f in self._E['fragen'] if f.get('rolle')}
        L = ['', '5 ANTWORTEN (%s)' % INTEGRATION_VERSION]
        L.append('  Baum: %s' % ', '.join('%s=%s' % (k, w) for k, w in self._antw.items()))
        L.append('  Geraete: %d gewaehlt (%d am Platz), schaltbar %d: %s' % (len(self._verbr), sum(1 for v in self._verbr if v.get('platz')), len(self._schalt),
                                                                              ', '.join(sorted(self._schalt)) or '-'))
        geaendert = [k for k in sorted(self._wahl) if self._wahl[k] != O.get(k, F.get(k))]
        L.append('  Rollen gegen den Vorschlag geaendert: %d' % len(geaendert))
        L += ['    %s = %s' % (k, json.dumps(self._wahl[k], ensure_ascii=True)) for k in geaendert if k in K]
        L.append('  umkehren: %s' % ', '.join(entwurf.get('umkehren') or []) or '-')
        L.append('  Angaben: %s' % (', '.join('%s=%s' % (k, json.dumps(w)) for k, w in sorted(self._angabe.items())) or '-'))   # V13
        L.append('  stellen (Einstellung am Geraet): %d' % len(self._stellen))   # STELLEN_FRAGE_V1
        L.append('  stellwege: %s . ohne_vorlage: %d' % (json.dumps(entwurf.get('stellwege') or {}, sort_keys=True), len(entwurf.get('ohne_vorlage') or [])))
        return '\n'.join(L) + '\n'
