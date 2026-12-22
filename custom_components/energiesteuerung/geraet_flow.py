# -*- coding: ascii -*-
"""geraet_flow.py -- GERAET_UEBERNEHMEN_V1 (15.12.2026, Paket 13 Bau 2b, Vertrag BAU2B_V1 par. 0 E2/E3 und par. 6); GERAET_ASSISTENT_V1 (14.12.2026,
Paket 12, Bau 2 Teil 2a): der gefuehrte Assistent "Geraet hinzufuegen".

V2 GERAET_UEBERNEHMEN_V1 (manifest 1.15.0), je Wirkung ein Schalter im reinen Block (Rueckweg je eine Zeile sed ... False, alle drei False = 1.14.0):
  MODI        traegt die Vorlage modi [{id, text, hinweis, setzt: {pfad: wert}}] (katalog geraete_vorlagen.<id>.modi, generisch fuer jede Vorlage), fragt
              der Schritt ziel zuerst "Wie soll es geschaltet werden?"; die Vorgabe (vorgabe true, sonst der erste) gilt ab der Wahl der Vorlage. setzt
              wird auf den Vorschlag gelegt (und auf den Block); aendert der Wechsel die Fragen zum Schalten, kommt dieser Schritt noch einmal, sonst die
              Seite ziel mit den Vorschlaegen des Modus. Ziel einmal (GERAET_V2): dazu dauer_min, fertig_w, fertig_min, wenn der Vorschlag sie traegt.
  QUELLEN     GERAET_V2 im Schritt woraus (nur Schalter/Zahl): "Auch aus dem Akku bis ... %" (woraus.gern.akku_bis_pct) und "Auch aus dem Netz bis ...
              ct je kWh" (woraus.gern.netz_bis_ct), beide optional; leer = null (der Schluessel kommt nur in den Block, wenn er gefuellt ist oder
              schon dastand).
  UEBERNEHMEN der dritte Weg im Satz (nur Admin, nur mit Motor): POST /api/v1/standort {aktion: geraet_uebernehmen, id, geraet (fassung GERAET_V2),
              von} ueber gesicht.motor_befehl -- das Geraet kommt ins Overlay der App, nicht scharf; die id aus dem Namen, nie eine des Standorts,
              des Overlays oder des Zustands. Nur Entwurf speichern bleibt wie 1.14.0 (Vorgabe der Auswahl).
Der Assistent ist ein Mixin (AssistentMixin): GeraetFlow (Subentry) und die Optionen am Eintrag (optionen.py, "Werte aendern" eines Geraets aus der
App: vorbelegt mit seinem Block, Vorlage fest, im Satz nur Uebernehmen mit derselben id) nutzen dieselben Schritte.

Auftrag (Betreiber, Plan): "gefuehrt wie die Einrichtung -- Was will ich machen? Was soll damit passieren? Wie wird geregelt? Was will ich
erreichen? -- vorgeschlagen aus Erfahrung, individuell anpassbar". Fuenf Schritte, je Schritt eine Frage und ein Satz Erklaerung:
  1 user      Was ist es?                    -> eine Vorlage aus katalog.json geraete_vorlagen (der Vorschlag ist der volle Block) und der Name
  2 schalten  Womit wird es geschaltet, und woran sehe ich, dass es laeuft? -> Schalter bzw. Zahl in HA, Leistung, Leistungsmessung (W)
  3 ziel      Was soll es erreichen?         -> die Felder der ziel.art mit den Vorschlagswerten der Vorlage
  4 woraus    Woraus darf es laufen?         -> so weit der Block woraus es traegt (GERAET_V1 par. 2.4): Plan, PV-Ueberschuss, noetig, Budget, Rang
  5 schutz    Was soll nie passieren?        -> Mindestlauf, Pause, Starts, Zeitfenster, Freigabe-Schalter, Sperren
  satz        die Regel als EIN SATZ (basis/geraet_satz.py, Werte aus hass.states) -- bestaetigen oder zurueck zu einem Schritt.
Ein Schritt ohne Feld (z. B. Ziel der Waermepumpe) wird uebersprungen. Ein Wert, den die Vorlage als Verweis {entity, vorgabe} fuehrt, hat zwei
gekoppelte Felder: die Zahl und (optional) ein Regler in HA -- mit Regler wird er ein Verweis mit der Zahl als Rueckfall, ohne eine Zahl.

Eingebunden als Config-Subentry-Flow (Typ geraet, Knopf "Geraet hinzufuegen" am Eintrag; config_flow.async_get_supported_subentry_types).
Ergebnis: NUR die Datei /config/energiesteuerung/geraete_entwurf/<id>.json (entwurf_schreiben, neu angelegt, nie ueberschrieben) mit Marke
"entwurf": true und dem Block geraet (fassung GERAET_V1, stellweg null, ha_regel []). Der Flow endet mit einem Abbruch (geraet_entwurf): kein
Subentry, kein Eintrag geaendert, kein Dienst, kein Sensor, nichts scharf. Pruefen und Uebernehmen tut LXC 107 (einrichtung.py --geraet-entwurf).
Der Block zwischen den Marken "rein" ist ohne HA und ohne Datei (das Gate fuehrt ihn an Lagen aus).
"""
from __future__ import annotations

import copy
import json
import os
import re
import time

import voluptuous as vol

from homeassistant.config_entries import ConfigSubentryFlow, SubentryFlowResult
from homeassistant.helpers import selector

from homeassistant.exceptions import HomeAssistantError

from . import kern as _kern
from .basis import geraet_satz as _satz
from .entwurf import INTEGRATION_VERSION, ziel_ordner
from .gesicht import ANZEIGE_DATEI, DOMAIN, PFAD_STANDORT, anzeige_lesen, motor_befehl, nutzer_name, standort_holen

SUBENTRY_TYP = 'geraet'
GERAETE_ORDNER = 'geraete_entwurf'   # unter /config/energiesteuerung -- der einzige Ort, an den dieser Assistent schreibt


# ---- GERAET_ASSISTENT_V1 rein
MARKE = 'GERAET_ASSISTENT_V1'
ENTWURF_FASSUNG = 'GERAET_ENTWURF_V1'
GERAET_FASSUNG = 'GERAET_V1'
SCHRITTE = ('user', 'schalten', 'ziel', 'woraus', 'schutz')
FRAGE = {'user': 'Was ist es?', 'schalten': 'Womit wird es geschaltet?', 'ziel': 'Was soll es erreichen?', 'woraus': 'Woraus darf es laufen?',
         'schutz': 'Was soll nie passieren?'}
NAME_MAX = 60
ID_MAX = 40
# NUR_SWITCH_V1 (Bau 3, 16.12.2026, Befund Chronik 58 par. 6): die Geraete der App schalten nur switch.* (GERAET_V1 par. 2.1, geraete_tabelle
# SCHALTER_DOMAINS) -- ein input_boolean als Schalter wuerde nie stellbar (Stellweg-Test: 'Entity ist kein Schalter (switch)'). Rueckweg: sed -i
# 's/^NUR_SWITCH = True/NUR_SWITCH = False/' geraet_flow.py (dann wie 1.15.1: switch und input_boolean).
NUR_SWITCH = True
DOM_SCHALTER = ['switch'] if NUR_SWITCH else ['switch', 'input_boolean']
DOM_ZAHL = ['number', 'input_number']
# BETRIEBSART_V1 (Paket 24): ein Geraet mit Betriebsarten (Warmwasser-WP: Waermepumpe, Heizstab) -- erst die Entity, dann je Stufe eine ihrer Betriebsarten
# aus der Liste, die Home Assistant fuer sie nennt (select/input_select: options, water_heater: operation_list). Rueckweg: sed -i 's/^BETRIEBSART = True/BETRIEBSART = False/' geraet_flow.py
BETRIEBSART = True
DOM_BETRIEBSART = ['select', 'input_select', 'water_heater']
BA_OPTIONEN_MAX = 30
BA_ENTITY = 'Betriebsart in Home Assistant (Auswahl oder Warmwasserbereiter)'
BA_NORMAL = 'Gewohnte Betriebsart (gilt ohne die Steuerung)'
BA_STUFE = {'wp': 'Betriebsart bei \u00dcberschuss (W\u00e4rmepumpe)', 'heizstab': 'Betriebsart bei viel \u00dcberschuss (mit Heizstab)'}
# LEISTUNG_V1 (21.12.2026, Katalog Vorlage heizstab_stufenlos): schalten.art leistung -- eine Zahl traegt die Leistung (W, kW oder %). Gefragt wird die
# Einheit nur, wenn die gewaehlte Zahl in Home Assistant keine davon nennt. BEZUG_V1: rechnet ein Geraet seinen eigenen Verbrauch heraus (ueberschuss
# bezug_zaehlt), folgen die Schwellen der Leistung, solange niemand sie von Hand geaendert hat (_schwellen_vorschlag).
LS_EINHEITEN = ('W', 'kW', '%')
LS_ENTITY = 'Leistung in Home Assistant (Zahl in W, kW oder %)'
LS_EINHEIT = 'In welcher Einheit steht die Zahl?'
LS_MAX = 'H\u00f6chste Leistung (W)'
LS_MIN = 'Kleinste Leistung, die es kann (W)'
DOM_REGLER = ['input_number', 'number', 'sensor']
DOM_FUEHLER = ['sensor']
DOM_FREIGABE = ['input_boolean', 'switch']
_EID = re.compile(r'^[a-z][a-z0-9_]*\.[a-z0-9_]+\Z')
_ID = re.compile(r'^[a-z0-9_]{1,48}\Z')
_HHMM = re.compile(r'^([01]?[0-9]|2[0-3]):([0-5][0-9])(?::[0-5][0-9])?\Z')
_FENSTER = re.compile(r'^\s*([0-9]{1,2}:[0-9]{2})\s*-\s*([0-9]{1,2}:[0-9]{2})\s*\Z')
_UML = {'\u00e4': 'ae', '\u00f6': 'oe', '\u00fc': 'ue', '\u00df': 'ss', '\u00c4': 'ae', '\u00d6': 'oe', '\u00dc': 'ue'}
OPT = ' (optional)'
REGLER = ' \u2013 aus einem Regler in Home Assistant (optional)'
QUELLE = (('plan_ueberschuss', 'Wenn der Plan es will und genug PV-\u00dcberschuss da ist'),
          ('ueberschuss', 'Nur mit PV-\u00dcberschuss, auch ohne Plan (nie aus dem Netz)'),
          ('plan', 'Wenn der Plan es will'))
NUR_SONNE = ('heizstab_ww', 'heizstab_stufenlos')   # NUR_SONNE_V1 (Paket 40): fuer den Heizstab heisst der Plan nur "er darf"; wie viel Sonne gerade da ist, misst
# der Treiber. "Wenn der Plan es will" allein hiesse Strom aus Netz und Akku und steht dort nicht zur Wahl
SPEICHERN = 'speichern'
ZURUECK = 'zurueck_'
WIE_WEITER = 'Wie weiter?'
SPEICHERN_TEXT = 'Passt so \u2013 als Entwurf speichern'
ZURUECK_TEXT = 'Zur\u00fcck: '
GRUND_KATALOG = 'der Katalog ist nicht lesbar'
GRUND_KEINE = 'der Katalog hat keinen Vorschlag f\u00fcr Ger\u00e4te'
GRUND_ORDNER = 'der Ordner f\u00fcr Entw\u00fcrfe ist kein echter Ordner oder schon voll'
GRUND_RECHTE = 'der Ordner f\u00fcr Entw\u00fcrfe ist nicht beschreibbar'
GRUND_SONST = 'ein unerwarteter Fehler beim Speichern'
FREIGABE_VORGABE = {'entity': None, 'op': '==', 'wert': 'on', 'unlesbar': 'falsch', 'text': 'Freigabe aus'}
# GERAET_UEBERNEHMEN_V1 (Paket 13): je Wirkung ein Schalter -- Rueckweg sed -i 's/^MODI = True/MODI = False/' geraet_flow.py (ebenso QUELLEN, UEBERNEHMEN)
UEBERNEHMEN_MARKE = 'GERAET_UEBERNEHMEN_V1'
MODI = True
QUELLEN = True
UEBERNEHMEN = True
GERAET_FASSUNG_V2 = 'GERAET_V2'
MODUS_FRAGE = 'Wie soll es geschaltet werden?'
AKKU_BIS = 'Auch aus dem Akku bis \u2026 % (optional)'
NETZ_BIS = 'Auch aus dem Netz bis \u2026 ct je kWh (optional)'
UEBERNEHMEN_WEG = 'uebernehmen'
UEBERNEHMEN_TEXT = 'Passt so \u2013 \u00fcbernehmen (es schaltet noch nicht)'
HINWEIS_ENTWURF = 'Gespeichert wird nur ein Entwurf \u2013 nichts wird geschaltet; \u00fcbernommen wird er sp\u00e4ter in einem eigenen Schritt.'
HINWEIS_UEBERNEHMEN = ('\u00dcbernehmen nimmt das Ger\u00e4t in die Steuerung auf \u2013 geschaltet wird erst, wenn der Schalt-Test bestanden ist und du es '
                       'unter Optionen \u2192 Ger\u00e4te einschaltest. Oder nur als Entwurf speichern.')
HINWEIS_AENDERN = '\u00dcbernehmen ersetzt die Werte des Ger\u00e4ts \u2013 das geht nur, solange es nicht eingeschaltet ist.'
# LADESCHALTER_V1 (17.12.2026, Bau 3 Nacht Teil B, Verteiler V141 NACHLADEN_V1, Katalog V38 Vorlage ladeschalter_speicher): traegt der Vorschlag einer Vorlage
# ziel.speicher, fragt der Schritt ziel, welchen Speicher der Ladeschalter nachlaedt -- zur Wahl stehen die Stromspeicher mit Lieferplan des Standorts (das Ding
# am Platz zusatzakku und jeder Speicher ohne Platz mit Kennwert fuehrung lieferplan); gibt es genau einen, ist er vorbelegt. Der Schritt woraus fragt dann nur
# die Reihenfolge: ein Ladeschalter laeuft nur nach Plan (keine Ueberschuss-Schwellen, keine Quellen Akku/Netz -- sonst laedt er ausserhalb des Plans aus dem
# Netz). Rueckweg: sed -i 's/^LADESCHALTER = True/LADESCHALTER = False/' geraet_flow.py (dann ohne die Frage; der Planer meldet 'kein Ladeschalter').
LADESCHALTER = True
SPEICHER_FRAGE = 'Welcher Speicher wird nachgeladen?'
SPEICHER_WAHL = '_speicher'   # die Wahl je Vorlage (aus dem Standort, beim Lesen der Vorlagen)
# FERNSTART_V1 (20.12.2026, HAUSHALT_START_V1, Katalog V46 Modus fernstart): schalten.art fernstart fragt den Start-Knopf (Pflicht) und den Status des
# Geraets (Pflicht seit ZP_FS_V1: ohne ihn drueckt die Steuerung nie -- ein Knopf allein sagt nicht, ob ein Programm bereit ist); die Zustaende 'bereit' und
# 'laeuft' kommen aus dem Katalog (Miele: programmed / in_use, pause, rinse_hold). START_ERKENNEN_V1: traegt der Vorschlag ziel.start_erkennen (Modus
# start_planen), fragt der Schritt ziel 'Start am Geraet erkennen' (ja/nein). Rueckweg: sed -i 's/^FERNSTART = True/FERNSTART = False/' geraet_flow.py
FERNSTART = True
DOM_KNOPF = ['button', 'input_button', 'script']
DOM_STATUS = ['sensor']
FS_KNOPF = 'Start-Knopf des Ger\u00e4ts in Home Assistant (z. B. \u201eStarten\u201c)'
FS_STATUS = 'Status des Ger\u00e4ts (z. B. \u201eStatus\u201c)'
ERKENNEN_FRAGE = 'Start am Ger\u00e4t erkennen \u2013 du dr\u00fcckst nur Start, die Steuerung h\u00e4lt es an und startet zur besten Zeit'
# HAUSHALT_POPUP_V1 (21.12.2026, Treiber V11, Anlage V33): ein Geraet, dessen Start die Steuerung plant (start_planen, fernstart), kann zusaetzlich ueber einen
# Schalter in Home Assistant angemeldet werden (ziel.anmeldung_helfer) und 'fertig bis' aus einem Datum/Uhrzeit-Feld lesen (ziel.fertig_bis als Verweis, die Uhrzeit
# bleibt Vorgabe, wenn das Feld nicht lesbar ist). Beides optional; der Schalter nur zusammen mit dem Feld (die Anmeldung gilt bis zu dessen Datum). Rueckweg: sed -i 's/^POPUP_FELDER = True/POPUP_FELDER = False/' geraet_flow.py
POPUP_FELDER = True
POPUP_MODI = ('start_planen', 'fernstart')
DOM_ANMELDEN = ['input_boolean', 'switch']
DOM_FERTIG = ['input_datetime']
ANMELDEN_FRAGE = 'Anmelden auch \u00fcber einen Schalter in Home Assistant' + OPT
FERTIG_FELD_FRAGE = '\u201eFertig bis\u201c aus einem Feld in Home Assistant (Datum und Uhrzeit)' + OPT
EINMAL_FELDER = (('dauer_min', 'So lange l\u00e4uft es (Minuten)', 1, 1440, 'min', True),
                 ('fertig_w', 'Fertig, wenn es weniger braucht als (W)', 0, 100000, 'W', False),
                 ('fertig_min', '\u2026 und das so lange (Minuten)', 1, 240, 'min', True))


def _kopie(x):
    return json.loads(json.dumps(x))


def _d(x):
    return x if isinstance(x, dict) else {}


def _l(x):
    return x if isinstance(x, list) else []


def _zahl(x):
    if isinstance(x, bool) or x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError, OverflowError):
        return None
    return v if v == v and v not in (float('inf'), float('-inf')) else None


def _ganz(v):
    return int(v) if v is not None and v == int(v) else v


def ist_verweis(v):
    return isinstance(v, dict) and 'entity' in v


def vorlagen(K):
    """katalog -> {id: Vorlage} nur heile Vorlagen (vorschlag ein Objekt mit schalten, ziel, woraus, schutz) ohne Profil, Reihenfolge des Katalogs."""
    V = {}
    for vid, v in _d(_d(K).get('geraete_vorlagen')).items():
        vs = _d(v).get('vorschlag')
        if isinstance(vid, str) and _ID.match(vid) and isinstance(vs, dict) and all(isinstance(vs.get(k), dict) for k in ('schalten', 'leistung', 'ziel', 'woraus', 'schutz')) \
                and vs['schalten'].get('profil') is None:   # mit Profil (Waermepumpe): Schrittfolge an Rollen des Standorts -- nicht ueber den Assistenten
            if vs['schalten'].get('art') in ('akku', 'wp'):   # AKKU_HA_V1, WP_HA_V1: die Griffe des Hausakkus und der Waermepumpe fragt dieser Assistent (noch) nicht -- sonst entstuende ein Block ohne Entities
                continue
            V[vid] = v
    return V


def kurz(v):
    """der Text der Vorlage fuer Laien: ohne den technischen Anhang nach ' -- '."""
    t = str(_d(v).get('text') or '').split(' -- ', 1)[0].strip()
    return t or str(_d(v).get('anzeige') or '')


def anzeige(v, vid):
    a = _d(v).get('anzeige')
    return a.strip() if isinstance(a, str) and a.strip() else vid


def liste(V):
    return '\n'.join('- **%s**: %s' % (anzeige(v, vid), kurz(v)) for vid, v in V.items())


def geraet_id(name, belegt):
    """Name -> id a-z0-9_ (hoechstens ID_MAX Zeichen), nicht in belegt (Dinge des Standorts, Plaetze des Katalogs)."""
    s = ''.join(_UML.get(c, c) for c in str(name or '').lower())
    s = re.sub(r'[^a-z0-9]+', '_', s).strip('_')[:ID_MAX].strip('_') or 'geraet'
    if s not in belegt:
        return s
    for n in range(2, 100):
        x = '%s_%d' % (s[:ID_MAX - 3], n)
        if x not in belegt:
            return x
    return s[:ID_MAX - 6] + '_neu'


def neu(vid, V, name=None):
    """Vorlage -> Block geraet (GERAET_V1 par. 2): der volle Vorschlag, stellweg null, ha_regel [] (Entities null bis zu den Schritten)."""
    g = _kopie(V[vid]['vorschlag'])   # fassung GERAET_V2 nur, wenn der Vorschlag (Modus) sie traegt
    g.update({'fassung': GERAET_FASSUNG_V2 if g.get('fassung') == GERAET_FASSUNG_V2 else GERAET_FASSUNG, 'vorlage': vid, 'name': name or anzeige(V[vid], vid), 'stellweg': None, 'ha_regel': [], 'ha_regel_ids': []})
    return g


def _vs(g, V):
    return V[g['vorlage']]['vorschlag']


def _wert_vor(v):
    """Zahl oder Verweis -> (Zahl, Entity)."""
    if ist_verweis(v):
        return _zahl(v.get('vorgabe')), v.get('entity')
    return _zahl(v), None


def _wert_bau(z, e):
    """GERAET_V1 par. 2: mit Regler ein Verweis (die Zahl als Rueckfall), sonst die Zahl."""
    if e:
        return {'entity': e, 'attribut': None, 'vorgabe': _ganz(z)}
    return _ganz(z)


def _f_zahl(id_, k, vor, pflicht=True, lo=None, hi=None, einheit=None, ganz=False):
    return {'id': id_, 'k': k, 'art': 'zahl', 'vor': _ganz(_zahl(vor)) if _zahl(vor) is not None else None, 'pflicht': pflicht, 'lo': lo, 'hi': hi,
            'einheit': einheit, 'ganz': ganz}


def _f_ent(id_, k, vor, dom, pflicht=False, viele=False, w=False):
    return {'id': id_, 'k': k, 'art': 'entity', 'vor': vor, 'dom': list(dom) if dom else None, 'pflicht': pflicht, 'viele': viele, 'w': w}


def _f_wert(id_, k, aktuell, vorlage_wert, lo, hi, einheit, pflicht=True):
    """ein Wert: Zahl, und wenn die Vorlage ihn als Verweis fuehrt, dazu der Regler (gekoppelt)."""
    z, e = _wert_vor(aktuell)
    L = [_f_zahl(id_, k, z, pflicht=pflicht and not ist_verweis(vorlage_wert), lo=lo, hi=hi, einheit=einheit)]
    if ist_verweis(vorlage_wert):
        L.append(_f_ent(id_ + '_e', k + REGLER, e, DOM_REGLER))
    return L


def _stufen(g):
    sch = _d(g.get('schalten'))
    if sch.get('art') == 'betriebsart':   # BETRIEBSART_V1
        return len(_l(sch.get('stufen')))
    return len(_l(sch.get('kontakte'))) if sch.get('art') == 'schalter' else 0


def ba_optionen(st):
    """BETRIEBSART_V1: Zustand einer Entity ({state, attributes}) -> ihre Betriebsarten (options bzw. operation_list, Texte, ohne Doppelte) oder None."""
    a = _d(_d(st).get('attributes'))
    L = a.get('options') if isinstance(a.get('options'), list) else a.get('operation_list')
    if not isinstance(L, list):
        return None
    L = [x for x in L if isinstance(x, str) and x.strip() and len(x) <= 100]
    L = list(dict.fromkeys(L))[:BA_OPTIONEN_MAX]
    return L or None


def _ba_stufe_text(i, sid, n):
    return BA_STUFE.get(sid) or ('Betriebsart Stufe %d' % (i + 1))


# ---- GERAET_UEBERNEHMEN_V1: Modi der Vorlage, GERAET_V2 (rein)
def modi(v):
    """Vorlage -> ihre heilen modi [{id, text, hinweis, setzt}] (id a-z0-9_, text ein Text, setzt ein Objekt mit Pfaden a.b.c), Reihenfolge des Katalogs;
    ohne MODI oder ohne Feld []. Ein kaputter Modus faellt weg (nie ein halber)."""
    if not MODI:
        return []
    L, ids = [], set()
    for m in _l(_d(v).get('modi')):
        m = _d(m)
        mid, tx, st = m.get('id'), m.get('text'), m.get('setzt')
        if isinstance(mid, str) and _ID.match(mid) and mid not in ids and isinstance(tx, str) and tx.strip() and isinstance(st, dict) \
                and all(isinstance(k, str) and re.match(r'^[a-z_][a-z0-9_]*(\.[a-z_][a-z0-9_]*)*\Z', k) for k in st):
            ids.add(mid)
            gs = lambda x: str(x or '').strip().replace(' -- ', ' \u2013 ')   # Gedankenstrich fuer die Anzeige (der Katalog schreibt ASCII ' -- ')
            L.append({'id': mid, 'text': gs(tx), 'hinweis': gs(m.get('hinweis')), 'setzt': _kopie(st), 'vorgabe': m.get('vorgabe') is True})
    return L


def modus_vorgabe(v):
    M = modi(v)
    return next((m['id'] for m in M if m['vorgabe']), M[0]['id'] if M else None)


def _pfad_setzen(d, pfad, wert):
    """'a.b.c' -> d['a']['b']['c'] = Kopie von wert (fehlende oder falsche Zwischenstufen werden Objekte)."""
    T = pfad.split('.')
    for k in T[:-1]:
        if not isinstance(d.get(k), dict):
            d[k] = {}
        d = d[k]
    d[T[-1]] = _kopie(wert)


def _pfad_lesen(d, pfad):
    for k in pfad.split('.'):
        if not isinstance(d, dict) or k not in d:
            return KeyError
        d = d[k]
    return d


def _tief_mischen(basis, ueber):
    """wie basis.anlage._tief_mischen (ANLAGE_V23): Objekte werden gemischt, alles andere (Listen, null, Zahlen, Texte) aus ueber ersetzt."""
    if isinstance(basis, dict) and isinstance(ueber, dict):
        r = _kopie(basis)
        for k, v in ueber.items():
            r[k] = _tief_mischen(basis[k], v) if k in basis else _kopie(v)
        return r
    return _kopie(ueber)


def _setzt_objekt(setzt):
    """{pfad.mit.punkten: wert} -> verschachteltes Objekt (wie basis.anlage._setzt_objekt)."""
    r = {}
    for k in sorted(setzt):
        _pfad_setzen(r, k, setzt[k])
    return r


def modus_setzen(V0, vid, mid):
    """-> Kopie von V0, in der die Vorlage vid den Vorschlag des Modus mid traegt: Vorschlag tief gemischt mit setzt (ANLAGE_V23 _modus_block, setzt
    gewinnt), dazu _modus = mid. Unbekannter Modus: V0 (Kopie)."""
    V = _kopie(V0)
    m = next((x for x in modi(V0.get(vid)) if x['id'] == mid), None)
    if m is not None:
        V[vid]['vorschlag'] = _tief_mischen(V0[vid]['vorschlag'], _setzt_objekt(m['setzt']))
        V[vid]['_modus'] = mid
    return V


def modus_block(g, V0, vid, mid):
    """ein anderer Modus -> der Block neu aus dem Vorschlag des Modus (so verschwinden die Werte des alten Modus); Name, Leistungsmessung und die
    Schalter gleicher Kennung bleiben, was schon gewaehlt war."""
    n = neu(vid, modus_setzen(V0, vid, mid), _d(g).get('name'))
    if isinstance(_d(_d(g).get('leistung')).get('messung'), str):
        n['leistung']['messung'] = _d(g)['leistung']['messung']
    alt = {_d(k).get('id'): _d(k).get('entity') for k in _l(_d(_d(g).get('schalten')).get('kontakte'))}
    for k in _l(_d(n.get('schalten')).get('kontakte')):
        if isinstance(k, dict) and alt.get(k.get('id')):
            k['entity'] = alt[k.get('id')]
    return n


MODUS_MERKMALE = ('schalten.art', 'schalten.normal', 'ziel.art', 'ziel.modus')


def modus_von(g, V0):
    """ein fertiger Block -> der Modus seiner Vorlage, dessen Vorschlag in den Merkmalen (Art des Schaltens, Normalzustand, Art und Modus des
    Ziels) mit dem Block uebereinstimmt (der erste), sonst die Vorgabe; ohne modi None."""
    vid = _d(g).get('vorlage')
    for m in modi(V0.get(vid)):
        vs = modus_setzen(V0, vid, m['id'])[vid]['vorschlag']
        if all(_pfad_lesen(g, k) == _pfad_lesen(vs, k) for k in MODUS_MERKMALE):
            return m['id']
    return modus_vorgabe(V0.get(vid))


def modus_ist(g, V):
    v = _d(V.get(_d(g).get('vorlage')))
    return v.get('_modus') if v.get('_modus') in [m['id'] for m in modi(v)] else modus_vorgabe(v)


def modi_text(g, V):
    """die Erklaerung der Modi fuer die Seite ziel (je Modus eine Zeile mit Hinweis), sonst ''."""
    M = modi(_d(V.get(_d(g).get('vorlage'))))
    return '\n'.join('- **%s**%s' % (m['text'], (': ' + m['hinweis']) if m['hinweis'] else '') for m in M)


def v2(g):
    """traegt der Block etwas aus GERAET_V2 (Modus, normal an, Ziel einmal mit Dauer/Fertig, Akku/Netz in woraus)?"""
    z, w = _d(g.get('ziel')), _d(g.get('woraus'))
    return ('modus' in z or _d(g.get('schalten')).get('normal') == 'an' or (z.get('art') != 'frist' and any(k in z for k in ('dauer_min', 'fertig_w', 'fertig_min')))
            or any(_d(w.get(t)).get(k) is not None for t in ('gern', 'noetig') for k in ('akku_bis_pct', 'netz_bis_ct')))


def fassung_bilden(g):
    """-> der Block mit fassung GERAET_V2, wenn er etwas aus V2 traegt; sonst unveraendert (Entwurf wie 1.14.0)."""
    return dict(g, fassung=GERAET_FASSUNG_V2) if v2(g) else g


def uebernehmen_body(gid, g, von):
    """-> der Body fuer POST /api/v1/standort (Vertrag par. 3): aktion geraet_uebernehmen, id, der Block (fassung GERAET_V2 nur mit Feldern aus V2,
    wie basis.anlage.vorlage_modus -- ein V1-Block bleibt V1), von."""
    return {'aktion': 'geraet_uebernehmen', 'id': gid, 'geraet': _kopie(fassung_bilden(g)), 'von': str(von or 'Assistent')[:60]}


def belegt_aus(standort, zustand):
    """ids, die ein neues Geraet nie bekommt: die Dinge im Overlay der App (GET standort) und die Geraete im Zustand des Motors."""
    B = {_d(d).get('id') for d in _l(_d(_d(standort).get('overlay')).get('dinge_dazu'))}
    B |= {_d(e).get('id') for e in _d(_d(zustand).get('geraete')).values()}
    return {x for x in B if isinstance(x, str)}


# ---- Felder je Schritt: [Feld] (rein; der Flow macht daraus das Formular)
def felder_user(g, V):
    return [{'id': 'vorlage', 'k': 'Was ist es?', 'art': 'wahl', 'optionen': [(vid, anzeige(v, vid)) for vid, v in V.items()],
             'vor': (g or {}).get('vorlage') if (g or {}).get('vorlage') in V else None, 'pflicht': True},
            {'id': 'name', 'k': 'Name (leer: wie oben gew\u00e4hlt)', 'art': 'text', 'vor': (g or {}).get('name'), 'pflicht': False}]


def felder_schalten(g, V):
    vs = _vs(g, V)
    sch, L = _d(g.get('schalten')), []
    art = _d(vs.get('schalten')).get('art')
    if art == 'schalter':
        vk = _l(_d(vs['schalten']).get('kontakte'))
        ist = {k.get('id'): k.get('entity') for k in _l(sch.get('kontakte')) if isinstance(k, dict)}
        for i, k in enumerate(vk):
            n = 'Schalter' if len(vk) == 1 else ('Schalter Stufe %d' % (i + 1) + ('' if i == 0 else OPT))
            L.append(_f_ent('kontakt_%d' % i, n, ist.get(_d(k).get('id')), DOM_SCHALTER, pflicht=(i == 0)))
    elif art == 'betriebsart' and BETRIEBSART:   # BETRIEBSART_V1: erst die Entity, dann ihre Betriebsarten zur Wahl
        L.append(_f_ent('ba_entity', BA_ENTITY, sch.get('entity'), DOM_BETRIEBSART, pflicht=True))
        bo = _d(_d(V.get(g.get('vorlage'))).get('_ba_optionen'))
        O = bo.get('optionen') if bo.get('entity') == sch.get('entity') and isinstance(bo.get('optionen'), list) else None
        if O:
            ist = {_d(x).get('id'): _d(x).get('wert') for x in _l(sch.get('stufen'))}
            L.append({'id': 'ba_normal', 'k': BA_NORMAL, 'art': 'wahl', 'optionen': [(o, o) for o in O], 'vor': sch.get('normal') if sch.get('normal') in O else None, 'pflicht': True})
            vst = _l(_d(vs['schalten']).get('stufen'))
            for i, x in enumerate(vst):
                w_ = ist.get(_d(x).get('id'))
                L.append({'id': 'ba_stufe_%d' % i, 'k': _ba_stufe_text(i, _d(x).get('id'), len(vst)) + ('' if i == 0 else OPT), 'art': 'wahl', 'optionen': [(o, o) for o in O],
                          'vor': w_ if w_ in O else None, 'pflicht': i == 0})
    elif art == 'fernstart' and FERNSTART:   # FERNSTART_V1
        K0 = (_l(sch.get('kontakte')) or [None])[0]
        L.append(_f_ent('fs_knopf', FS_KNOPF, _d(K0).get('entity'), DOM_KNOPF, pflicht=True))
        L.append(_f_ent('fs_status', FS_STATUS, _d(sch.get('status')).get('entity'), DOM_STATUS, pflicht=True))
    elif art == 'zahl':
        b = _l(sch.get('bereich')) or _l(_d(vs['schalten']).get('bereich'))
        L.append(_f_ent('zahl', 'Einstellung in Home Assistant (Zahl)', sch.get('entity'), DOM_ZAHL, pflicht=True))
        L.append(_f_zahl('zahl_min', 'kleinster Wert', b[0] if len(b) == 2 else None, lo=-100000, hi=100000))
        L.append(_f_zahl('zahl_max', 'gr\u00f6\u00dfter Wert', b[1] if len(b) == 2 else None, lo=-100000, hi=100000))
        L.append(_f_zahl('zahl_schritt', 'Schrittweite', sch.get('schritt', _d(vs['schalten']).get('schritt')), lo=0.001, hi=100000))
    elif art == 'leistung':   # LEISTUNG_V1
        L.append(dict(_f_ent('ls_entity', LS_ENTITY, sch.get('entity'), DOM_ZAHL, pflicht=True), null=True))
        if sch.get('entity') and (_d(V.get(g.get('vorlage'))).get('_ls_ohne_einheit') == sch['entity'] or sch.get('einheit') in LS_EINHEITEN):
            L.append({'id': 'ls_einheit', 'k': LS_EINHEIT, 'art': 'wahl', 'optionen': [(x, x) for x in LS_EINHEITEN],
                      'vor': sch.get('einheit') if sch.get('einheit') in LS_EINHEITEN else None, 'pflicht': True})
        L.append(_f_zahl('ls_max', LS_MAX, _d(g.get('leistung')).get('w'), lo=1, hi=100000, einheit='W'))
        L.append(_f_zahl('ls_min', LS_MIN + OPT, sch.get('min_w') or None, pflicht=False, lo=0, hi=100000, einheit='W'))
    le, lv = _d(g.get('leistung')), _d(vs.get('leistung'))
    lo = 1 if _d(_d(_d(vs.get('woraus')).get('gern')).get('ueberschuss')).get('bezug_zaehlt') is True else 0   # BEZUG_V1: mit 0 W ginge es nie aus
    if lv.get('art') == 'stufen':
        vk = _l(_d(vs['schalten']).get('stufen' if art == 'betriebsart' else 'kontakte'))   # BETRIEBSART_V1: je Betriebsart eine Stufe
        w = _l(le.get('w')) if isinstance(le.get('w'), list) else [le['w']] if _zahl(le.get('w')) is not None else []
        wv = _l(lv.get('w'))
        for i in range(max(len(vk), 1)):
            L.append(_f_zahl('leistung_%d' % i, ('Leistung Stufe %d (W)' % (i + 1)) if art != 'betriebsart' or i == 0 else ('Leistung Stufe %d zus\u00e4tzlich (W)' % (i + 1)), w[i] if i < len(w) else (wv[i] if i < len(wv) else None),
                             pflicht=(i == 0), lo=lo if i == 0 else 0, hi=100000, einheit='W'))
    elif lv.get('art') == 'fest':
        L += _f_wert('leistung', 'Leistung (W)', le.get('w'), lv.get('w'), lo, 100000, 'W')
    m = le.get('messung')
    pm = _d(vs.get('ziel')).get('modus') == 'start_planen'   # GERAET_V2: start_planen erkennt am Strom, wann das Geraet fertig ist (ANLAGE_V23)
    L.append(_f_ent('messung', 'Leistungsmessung in W \u2013 daran sieht man, dass es l\u00e4uft' + ('' if pm else OPT), m if isinstance(m, str) else None, ['sensor'], pflicht=pm, w=True))
    return L


def _gruppe_name(gr, n):
    i = str(_d(gr).get('id') or '').replace('_', ' ')
    return ' (%s)' % i if n > 1 and i else ''


def speicher_wahl(anzeige_dinge, standort_dinge):
    """LADESCHALTER_V1: die Stromspeicher mit Lieferplan -> [(id, Text)] in der Folge des Standorts: das Ding am Platz zusatzakku (Anzeige-Modell oder
    Standort) und jedes Ding ohne Platz mit Kennwert fuehrung lieferplan (Standort). Rein."""
    L = []
    for d in list(_l(anzeige_dinge)) + list(_l(standort_dinge)):
        d = _d(d); i = d.get('id')
        if not isinstance(i, str) or d.get('art') != 'stromspeicher' or i in [x[0] for x in L]:
            continue
        if d.get('platz') == 'zusatzakku' or (d.get('platz') is None and _d(d.get('kennwerte')).get('fuehrung') == 'lieferplan'):
            t = d.get('text') or d.get('name') or i
            L.append((i, '%s (%s)' % (t, i) if t != i else i))
    return L


def felder_ziel(g, V):
    vs = _vs(g, V)
    z, zv = _d(g.get('ziel')), _d(vs.get('ziel'))
    art, L = zv.get('art'), []
    M = modi(V.get(g.get('vorlage')))   # GERAET_UEBERNEHMEN_V1: zuerst der Modus, wenn die Vorlage welche traegt
    if M:
        L.append({'id': 'modus', 'k': MODUS_FRAGE, 'art': 'wahl', 'optionen': [(m['id'], m['text']) for m in M], 'vor': modus_ist(g, V), 'pflicht': True})
    if art == 'temperatur_halten':
        G = _l(z.get('fuehler'))
        GV = {gr.get('id'): gr for gr in _l(zv.get('fuehler')) if isinstance(gr, dict)}
        for gr in G:
            gid = gr.get('id')
            ents = [x.get('entity') if isinstance(x, dict) else x for x in _l(gr.get('entities'))]
            L.append(_f_ent('fuehler_%s' % gid, 'Temperatur-F\u00fchler' + _gruppe_name(gr, len(G)), [x for x in ents if x] or None, DOM_FUEHLER, pflicht=True, viele=True))
            e0 = (_l(gr.get('entities')) or [None])[0]
            v0 = (_l(_d(GV.get(gid)).get('entities')) or [None])[0]
            if isinstance(v0, dict) and 'soll' in v0:
                L += _f_wert('soll_%s' % gid, 'Wunschtemperatur' + _gruppe_name(gr, len(G)) + ' (\u00b0C)', _d(e0).get('soll', v0['soll']), v0['soll'], -50, 120, '\u00b0C')
        if 'soll' in zv:
            L += _f_wert('soll', 'Wunschtemperatur (\u00b0C)', z.get('soll', zv['soll']), zv['soll'], -50, 120, '\u00b0C')
        L.append(_f_zahl('hysterese', 'Schaltabstand (Grad)', z.get('hysterese_k'), lo=0, hi=50))
        if 'plus_k' in zv:
            L += _f_wert('plus', 'Beim Vorladen w\u00e4rmer um (Grad)', z.get('plus_k', zv['plus_k']), zv['plus_k'], 0, 50, 'K')
    elif art == 'waerme_verschieben':
        for t, n in (('quelle', 'F\u00fchler der warmen Seite'), ('ziel', 'F\u00fchler der kalten Seite')):
            L.append(_f_ent(t, n, [x for x in _l(_d(z.get(t)).get('entities')) if isinstance(x, str)] or None, DOM_FUEHLER, pflicht=True, viele=True))
        L += _f_wert('gefaelle', 'Warme Seite mindestens w\u00e4rmer um (Grad)', z.get('gefaelle_min_k'), zv.get('gefaelle_min_k'), 0, 50, 'K')
        h, hv = _d(z.get('hoechstens')), _d(zv.get('hoechstens'))
        L += _f_wert('noetig', 'Immer bis (\u00b0C)', h.get('noetig'), hv.get('noetig'), -50, 120, '\u00b0C')
        if 'gern' in hv:
            L += _f_wert('gern', 'Wenn der Plan es will, bis (\u00b0C)', h.get('gern'), hv.get('gern'), -50, 120, '\u00b0C')
    elif art == 'sollwert':
        L.append(_f_ent('basis_auto', 'Grundwert dem Plan folgen lassen \u2013 Schalter' + OPT, _d(z.get('basis_auto')).get('entity'), DOM_FREIGABE))
    elif art == 'einmal':
        fb = z.get('fertig_bis')
        fbv = fb.get('vorgabe') if POPUP_FELDER and isinstance(fb, dict) else fb   # HAUSHALT_POPUP_V1: beim Verweis die Uhrzeit, die als Vorgabe gilt
        L.append({'id': 'fertig_bis', 'k': 'Fertig bis (Uhrzeit, z. B. 18:00)', 'art': 'text', 'vor': fbv if isinstance(fbv, str) else None, 'pflicht': True})
        if POPUP_FELDER and z.get('modus') in POPUP_MODI:   # HAUSHALT_POPUP_V1
            L.append(_f_ent('fertig_feld', FERTIG_FELD_FRAGE, _d(fb).get('entity'), DOM_FERTIG))
            L.append(_f_ent('anmelde_schalter', ANMELDEN_FRAGE, _d(z.get('anmeldung_helfer')).get('entity'), DOM_ANMELDEN))
        L.append(_f_zahl('kwh', 'Energie je Lauf (kWh)', z.get('kwh'), lo=0, hi=1000, einheit='kWh'))
        if MODI:   # GERAET_V2: nur, wenn der Vorschlag die Felder traegt
            L += [_f_zahl(k, n, z.get(k, zv.get(k)), lo=lo, hi=hi, einheit=e, ganz=gz) for k, n, lo, hi, e, gz in EINMAL_FELDER if k in zv]
        if FERNSTART and 'start_erkennen' in zv:   # START_ERKENNEN_V1
            L.append({'id': 'start_erkennen', 'k': ERKENNEN_FRAGE, 'art': 'bool', 'vor': z.get('start_erkennen', zv.get('start_erkennen')) is True, 'pflicht': False})
    elif art == 'ueberschuss':
        L.append(_f_zahl('budget_tag', 'H\u00f6chstens am Tag (kWh)', z.get('budget_kwh_tag'), lo=0, hi=1000, einheit='kWh'))
    elif art == 'frist':   # FRIST_V1 (Verteiler V147): Aufgabe mit Frist
        L += _f_wert('alle_tage', 'Sp\u00e4testens alle (Tage)', z.get('alle_tage'), zv.get('alle_tage'), 1, 60, 'Tage')
        L.append(_f_zahl('dauer_min', 'Laufzeit je Lauf (Minuten)', z.get('dauer_min', zv.get('dauer_min')), lo=15, hi=1440, einheit='min', ganz=True))
        L.append(_f_zahl('kwh', 'Energie je Lauf (kWh)', z.get('kwh', zv.get('kwh')), lo=0, hi=1000, einheit='kWh'))
        fb = z.get('fertig_bis', zv.get('fertig_bis'))
        L.append({'id': 'fertig_bis', 'k': 'Am f\u00e4lligen Tag fertig bis (Uhrzeit, z. B. 17:00)', 'art': 'text', 'vor': fb if isinstance(fb, str) else None, 'pflicht': True})
        L.append(_f_zahl('frueh_tage', 'Fr\u00fchestens nach (Tagen)', z.get('frueh_tage', zv.get('frueh_tage')), pflicht=False, lo=1, hi=60, einheit='Tage', ganz=True))
        L.append(_f_ent('fuehler', 'Temperatur-F\u00fchler: erreicht er die Temperatur, z\u00e4hlt das als erledigt' + OPT, z.get('fuehler'), DOM_FUEHLER))
        L.append(_f_zahl('erledigt_c', 'Erledigt ab (\u00b0C)', z.get('erledigt_c', 60), pflicht=False, lo=30, hi=95, einheit='\u00b0C'))
    if LADESCHALTER and 'speicher' in zv:   # LADESCHALTER_V1: welcher Speicher (genau einer: vorbelegt)
        o = [tuple(x) for x in _l(_d(V.get(g.get('vorlage'))).get(SPEICHER_WAHL))]
        vor = z.get('speicher') if z.get('speicher') in [x[0] for x in o] else (o[0][0] if len(o) == 1 else None)
        if o:   # ohne Speicher mit Lieferplan am Standort keine Frage (der Planer meldet dann: Speicher ohne Lieferplan, der Stecker bleibt aus)
            L.append({'id': 'speicher', 'k': SPEICHER_FRAGE, 'art': 'wahl', 'optionen': o, 'vor': vor, 'pflicht': True})
    return L


def _modus(g):
    ge = _d(_d(g.get('woraus')).get('gern'))
    if isinstance(ge.get('ueberschuss'), dict):
        return 'plan_ueberschuss' if ge.get('absicht') is True else 'ueberschuss'
    return 'plan'


def _w_stufen(g):
    """Leistung je Stufe (kumuliert) fuer den Vorschlag der Ueberschuss-Schwellen."""
    le = _d(g.get('leistung'))
    w = le.get('w')
    L = [_zahl(x) or 0 for x in w] if isinstance(w, list) else [_wert_vor(w)[0] or 0]
    n = max(_stufen(g), 1)
    L = (L + [L[-1] if L else 0] * n)[:n]
    return [sum(L[:i + 1]) for i in range(n)]


def _schwellen_vorschlag(g):
    """BEZUG_V1: die Schwellen zur Leistung, wenn der eigene Verbrauch mitzaehlt -- ein: die Leistung der Stufe und 10 %, mindestens 100 W, darueber;
    aus: sobald sie selbst nicht mehr gedeckt ist. Stufenlos: knapp ueber der kleinsten Leistung."""
    if _d(g.get('schalten')).get('art') == 'leistung':
        m = _zahl(_d(g.get('schalten')).get('min_w')) or 0
        return [round(max(500, m + 300))], [round(max(200, m + 100))]
    kum = _w_stufen(g)
    return [round(k + max(100, 0.1 * k)) for k in kum], [round(k) for k in kum]


def _schwellen_folgen(alt, g, neu_bezug=False):
    """BEZUG_V1: standen die Schwellen von alt auf dem Vorschlag zu seiner Leistung (niemand hat sie geaendert), bekommt g den zu seiner.
    neu_bezug: die Vorlage rechnet den eigenen Verbrauch heraus, das Geraet stammt von vorher -- beim Aendern stellt es um, mit frischen Schwellen."""
    ua, u = _d(_d(_d(alt.get('woraus')).get('gern')).get('ueberschuss')), _d(_d(_d(g.get('woraus')).get('gern')).get('ueberschuss'))
    if neu_bezug and u and u.get('bezug_zaehlt') is not True:
        u['bezug_zaehlt'] = True
        ein, aus, (vein, vaus) = _l(u.get('ein_w')), _l(u.get('aus_w')), _schwellen_vorschlag(g)
        if not (len(ein) == len(aus) == len(vaus) and all((_zahl(a) or 0) >= v and (_zahl(e) or 0) >= (_zahl(a) or 0) for e, a, v in zip(ein, aus, vaus))):
            u['ein_w'], u['aus_w'] = vein, vaus   # eigene Schwellen, die die Leistung decken, bleiben
    elif ua.get('bezug_zaehlt') is True and u.get('bezug_zaehlt') is True and (ua.get('ein_w'), ua.get('aus_w')) == _schwellen_vorschlag(alt):
        u['ein_w'], u['aus_w'] = _schwellen_vorschlag(g)


def _schwellen(g, V):
    """-> (ein_w, aus_w) mit n Stufen: das Geraet, sonst die Vorlage, sonst aus der Leistung (ein = Leistung, aus = 70 %)."""
    n = max(_stufen(g), 1)
    u, uv = _d(_d(_d(g.get('woraus')).get('gern')).get('ueberschuss')), _d(_d(_d(_vs(g, V).get('woraus')).get('gern')).get('ueberschuss'))
    kum = _w_stufen(g)
    ein, aus = [], []
    for i in range(n):
        e = next((x[i] for x in (_l(u.get('ein_w')), _l(uv.get('ein_w'))) if i < len(x) and _zahl(x[i]) is not None), round(kum[i]))
        a = next((x[i] for x in (_l(u.get('aus_w')), _l(uv.get('aus_w'))) if i < len(x) and _zahl(x[i]) is not None), round(kum[i] * 0.7))
        ein.append(e); aus.append(a)
    return ein, aus


def felder_woraus(g, V):
    vs = _vs(g, V)
    L = []
    wv = _d(vs.get('woraus'))
    za = _d(vs.get('ziel')).get('art')
    lade = LADESCHALTER and 'speicher' in _d(vs.get('ziel'))   # LADESCHALTER_V1: nur nach Plan -- keine Quelle, keine Schwellen, kein Akku/Netz
    if _d(g.get('schalten')).get('art') in ('schalter', 'betriebsart', 'leistung') and za != 'speicher' and not lade:   # BETRIEBSART_V1: wie ein Schalter mit Stufen
        nur_sonne = g['schalten']['art'] == 'leistung' or g.get('vorlage') in NUR_SONNE   # LEISTUNG_V1: ohne Ueberschuss keine Leistung
        L.append({'id': 'quelle', 'k': 'Woraus darf es laufen?', 'art': 'wahl', 'vor': _modus(g), 'pflicht': True,
                  'optionen': [o for o in QUELLE if o[0] != 'plan' or not nur_sonne]})
        ein, aus = _schwellen(g, V)
        n = len(ein)
        for i in range(n):
            s = '' if n == 1 else ' Stufe %d' % (i + 1)
            L.append(_f_zahl('ein_%d' % i, 'Mit PV-\u00dcberschuss: an ab%s (W)' % s, ein[i], pflicht=False, lo=0, hi=100000, einheit='W'))   # Pflicht nur mit Ueberschuss (nimm_woraus)
            L.append(_f_zahl('aus_%d' % i, 'Mit PV-\u00dcberschuss: aus unter%s (W)' % s, aus[i], pflicht=False, lo=0, hi=100000, einheit='W'))
    if za == 'waerme_verschieben':
        L.append({'id': 'noetig', 'k': 'Wenn n\u00f6tig, auch ohne Plan laufen (bis \u201eImmer bis\u201c)', 'art': 'bool',
                  'vor': _d(_d(g.get('woraus')).get('noetig')).get('immer') is True, 'pflicht': False})
    ist = {_d(b).get('text'): _d(b).get('entity') for b in _l(_d(_d(g.get('woraus')).get('gern')).get('wenn'))}
    for i, b in enumerate(_l(_d(wv.get('gern')).get('wenn'))):
        L.append(_f_ent('wenn_%d' % i, 'Auch laufen bei \u201e%s\u201c \u2013 woran erkennbar%s' % (_d(b).get('text') or 'weiterer Grund', OPT), ist.get(_d(b).get('text')), None))
    bv = wv.get('budget')
    if isinstance(bv, dict):
        b = _d(_d(g.get('woraus')).get('budget'))
        L += _f_wert('budget_max', 'H\u00f6chstens am Tag (kWh)', b.get('max_kwh', bv.get('max_kwh')), bv.get('max_kwh'), 0, 1000, 'kWh')
        L += _f_wert('budget_vorladen', 'Beim Vorladen h\u00f6chstens am Tag (kWh)', b.get('max_kwh_vorladen', bv.get('max_kwh_vorladen')), bv.get('max_kwh_vorladen'), 0, 1000, 'kWh')
        L.append(_f_ent('budget_zaehler', 'Z\u00e4hler der kWh von heute (ohne Z\u00e4hler gilt keine Tagesgrenze)' + OPT, _wert_vor(b.get('heute_kwh'))[1], ['sensor']))
    if QUELLEN and _d(g.get('schalten')).get('art') in ('schalter', 'zahl', 'betriebsart') and not lade:   # GERAET_V2: auch aus dem Akku / dem Netz (optional)
        ge, gv = _d(_d(g.get('woraus')).get('gern')), _d(wv.get('gern'))
        L += _f_wert('akku_bis', AKKU_BIS, ge.get('akku_bis_pct', gv.get('akku_bis_pct')), gv.get('akku_bis_pct'), 0, 100, '%', pflicht=False)
        L += _f_wert('netz_bis', NETZ_BIS, ge.get('netz_bis_ct', gv.get('netz_bis_ct')), gv.get('netz_bis_ct'), 0, 200, 'ct', pflicht=False)
    L.append(_f_zahl('rang', 'Reihenfolge unter den Ger\u00e4ten (kleiner kommt zuerst)', g.get('rang'), lo=0, hi=999, ganz=True))
    return L


def felder_schutz(g, V):
    vs = _vs(g, V)
    s, sv = _d(g.get('schutz')), _d(vs.get('schutz'))
    L = _f_wert('min_lauf', 'Mindestens am St\u00fcck laufen (Minuten)', s.get('min_lauf_min'), sv.get('min_lauf_min'), 0, 1440, 'min')
    L.append(_f_zahl('pause', 'Pause zwischen zwei L\u00e4ufen (Minuten)', s.get('pause_min'), lo=0, hi=1440, einheit='min'))
    L.append(_f_zahl('starts', 'H\u00f6chstens Starts am Tag' + OPT, s.get('starts_tag'), pflicht=False, lo=1, hi=100, ganz=True))
    zf = s.get('zeitfenster')
    L.append({'id': 'zeitfenster', 'k': 'Nur zu diesen Zeiten, z. B. 08:00-18:00, 20:00-22:00' + OPT, 'art': 'text', 'pflicht': False,
              'vor': ', '.join('%s-%s' % tuple(p) for p in zf) if isinstance(zf, list) and zf else None})
    fv = sv.get('freigabe') if isinstance(sv.get('freigabe'), dict) else FREIGABE_VORGABE
    L.append(_f_ent('freigabe', 'Schalter \u201e%s\u201c: steht er aus, bleibt das Ger\u00e4t aus%s' % (fv.get('text') or 'Freigabe aus', OPT),
                    _d(s.get('freigabe')).get('entity'), DOM_FREIGABE))
    ist = {_d(b).get('text'): b for b in _l(s.get('sperren')) if isinstance(b, dict)}
    for i, b in enumerate(_l(sv.get('sperren'))):
        t = _d(b).get('text') or 'gesperrt'
        L.append(_f_ent('sperre_%d' % i, 'Aus bei \u201e%s\u201c \u2013 woran erkennbar%s' % (t, OPT), _d(ist.get(t)).get('entity'), None))
        if ist_verweis(_d(b).get('wert')) or _zahl(_d(b).get('wert')) is not None:
            L.append(_f_zahl('sperre_%d_wert' % i, 'Aus bei \u201e%s\u201c \u2013 Grenze' % t, _wert_vor(_d(ist.get(t)).get('wert', _d(b).get('wert')))[0], pflicht=False,
                             lo=-100000, hi=100000))
    return L


FELDER = {'user': felder_user, 'schalten': felder_schalten, 'ziel': felder_ziel, 'woraus': felder_woraus, 'schutz': felder_schutz}


# ---- Eingaben pruefen und in den Block uebernehmen: (Block, {id: Fehler}) -- rein; lies(eid) -> {state, attributes} | None
def _pruefe_feld(f, w, lies, F):
    """-> der gepruefte Wert (None = leer) und F[id] bei Fehler."""
    leer = w is None or w == '' or w == []
    if leer:
        if f.get('pflicht'):
            F[f['id']] = 'pflicht'
        return None
    if f['art'] == 'entity':
        L = w if isinstance(w, list) else [w]
        if not f.get('viele') and isinstance(w, list):
            F[f['id']] = 'unbekannt'; return None
        for e in L:
            if not isinstance(e, str) or not _EID.match(e) or lies(e) is None:
                F[f['id']] = 'unbekannt'; return None
            if f.get('dom') and e.split('.', 1)[0] not in f['dom']:
                F[f['id']] = 'falsche_art'; return None
            if f.get('w') and (not e.startswith('sensor.') or (_d(_d(lies(e)).get('attributes')).get('unit_of_measurement')) != 'W'):
                F[f['id']] = 'keine_leistung'; return None
        if len(set(L)) != len(L):
            F[f['id']] = 'doppelt'; return None
        if f.get('null') and any((_zahl(_d(_d(lies(e)).get('attributes')).get('min')) or 0) > 0 for e in L):   # LEISTUNG_V1: ohne 0 kein Ausschalten
            F[f['id']] = 'kein_null'; return None
        return list(L) if f.get('viele') else L[0]
    if f['art'] == 'zahl':
        z = _zahl(w)
        if z is None or (f.get('lo') is not None and z < f['lo']) or (f.get('hi') is not None and z > f['hi']) or (f.get('ganz') and z != int(z)):
            F[f['id']] = 'zahl'; return None
        return _ganz(z)
    if f['art'] == 'wahl':
        if w not in [o[0] for o in f['optionen']]:
            F[f['id']] = 'pflicht'; return None
        return w
    if f['art'] == 'bool':
        return w is True
    return str(w).strip() or None


def lesen(felder, eingabe, lies):
    """Formular -> ({id: Wert}, {id: Fehler})."""
    F, W = {}, {}
    for f in felder:
        W[f['id']] = _pruefe_feld(f, eingabe.get(f['id']), lies, F)
    return W, F


def _wert_pflicht(W, F, id_, pflicht=True):
    """Zahl + Regler -> Wert; beides leer -> Fehler pflicht an der Zahl."""
    z, e = W.get(id_), W.get(id_ + '_e')
    if z is None and not e:
        if pflicht and id_ not in F:
            F[id_] = 'pflicht'
        return None
    return _wert_bau(z, e)


def nimm_user(g, V, W, F):
    if F:
        return g, F
    vid = W['vorlage']
    name = (W.get('name') or '').strip()[:NAME_MAX]
    if g is None or g.get('vorlage') != vid:
        g = neu(vid, V, name or None)
    else:
        g = _kopie(g)
        g['name'] = name or anzeige(V[vid], vid)
    return g, F


def nimm_schalten(g, V, W, F):
    alt, g = g, _kopie(g)
    vs = _vs(g, V)
    sch = g['schalten']
    art = _d(vs.get('schalten')).get('art')
    if art == 'schalter':
        vk = _l(vs['schalten'].get('kontakte'))
        K = [dict(_kopie(k), entity=W.get('kontakt_%d' % i)) for i, k in enumerate(vk) if W.get('kontakt_%d' % i)]
        for i in range(len(vk)):   # derselbe Schalter zweimal: der Fehler am spaeteren Feld
            if W.get('kontakt_%d' % i) and W['kontakt_%d' % i] in [W.get('kontakt_%d' % j) for j in range(i)]:
                F.setdefault('kontakt_%d' % i, 'doppelt')
        sch['kontakte'] = K
        refs_v = {k.get('ziel') for k in vk if k.get('ziel')}
        refs = {k.get('ziel') for k in K if k.get('ziel')}
        if _d(vs.get('ziel')).get('art') == 'temperatur_halten':   # je Kontakt seine Fuehler-Gruppe (Vorlage), was schon gewaehlt ist, bleibt
            ist = {gr.get('id'): gr for gr in _l(g['ziel'].get('fuehler')) if isinstance(gr, dict)}
            g['ziel']['fuehler'] = [ist.get(gr.get('id'), _kopie(gr)) for gr in _l(vs['ziel'].get('fuehler')) if isinstance(gr, dict)
                                    and (gr.get('id') in refs or gr.get('id') not in refs_v)]
    elif art == 'betriebsart':   # BETRIEBSART_V1: Entity, Normal-Betriebsart, je Stufe eine andere (leere Stufen fallen weg)
        sch['entity'] = W.get('ba_entity')
        sch['kontakte'] = []
        vst = _l(_d(vs['schalten']).get('stufen'))
        if 'ba_normal' not in W:   # die Entity nennt keine Betriebsarten (sonst stuende die Wahl im Formular)
            if W.get('ba_entity'):
                F.setdefault('ba_entity', 'betriebsart')
        else:
            sch['normal'] = W.get('ba_normal')
            S, gesehen = [], {W.get('ba_normal')}
            for i, x in enumerate(vst):
                w_ = W.get('ba_stufe_%d' % i)
                if w_ is None:
                    continue
                if w_ in gesehen:
                    F.setdefault('ba_stufe_%d' % i, 'doppelt')
                gesehen.add(w_)
                S.append({'id': _d(x).get('id'), 'wert': w_})
            sch['stufen'] = S
    elif art == 'fernstart' and FERNSTART:   # FERNSTART_V1: der Knopf als einziger Kontakt 'start', der Status mit den Zustaenden des Katalogs
        vk = _l(_d(vs['schalten']).get('kontakte')) or [{'id': 'start', 'entity': None, 'ziel': None}]
        sch['kontakte'] = [dict(_kopie(_d(vk[0])), entity=W.get('fs_knopf'))] if W.get('fs_knopf') else []
        vst = _d(_d(vs['schalten']).get('status'))
        sch['status'] = dict(_kopie(vst), entity=W.get('fs_status')) if W.get('fs_status') else None
        if not W.get('fs_status'):   # ZP_FS_V1: ohne Status nie ein Druck
            F.setdefault('fs_status', 'pflicht')
    elif art == 'zahl':
        sch['entity'] = W.get('zahl')
        lo, hi = W.get('zahl_min'), W.get('zahl_max')
        if lo is not None and hi is not None and not lo < hi:
            F.setdefault('zahl_max', 'bereich')
        sch['bereich'] = [lo, hi]
        sch['schritt'] = W.get('zahl_schritt')
    elif art == 'leistung':   # LEISTUNG_V1
        sch['entity'], sch['kontakte'] = W.get('ls_entity'), []
        sch['einheit'] = W.get('ls_einheit') if W.get('ls_einheit') in LS_EINHEITEN else None
        lo, hi = W.get('ls_min'), W.get('ls_max')
        if lo is not None and hi is not None and not lo < hi:
            F.setdefault('ls_min', 'bereich')
        sch['min_w'] = lo or 0
        g['leistung']['w'] = hi
    le, lv = g['leistung'], _d(vs.get('leistung'))
    if lv.get('art') == 'stufen':
        ba = art == 'betriebsart'   # BETRIEBSART_V1
        n = max(len(_l(sch.get('stufen' if ba else 'kontakte'))), 1)
        vk = _l(_d(vs['schalten']).get('stufen' if ba else 'kontakte'))
        idx = [i for i in range(len(vk)) if W.get(('ba_stufe_%d' if ba else 'kontakt_%d') % i)] or [0]
        w = []
        for i in idx[:n]:
            if W.get('leistung_%d' % i) is None:
                F.setdefault('leistung_%d' % i, 'pflicht')
            w.append(W.get('leistung_%d' % i))
        le.update(art='stufen', w=w)   # ein Block von vorher trug eine einzelne Zahl (art fest)
    elif lv.get('art') == 'fest':
        le['w'] = _wert_pflicht(W, F, 'leistung')
    le['messung'] = W.get('messung')
    if not F:
        _schwellen_folgen(alt, g, _d(_d(_d(vs.get('woraus')).get('gern')).get('ueberschuss')).get('bezug_zaehlt') is True)   # BEZUG_V1
    return g, F   # die Schwellen je Kontakt bildet der Schritt woraus neu (_schwellen)


def nimm_ziel(g, V, W, F):
    g = _kopie(g)
    vs = _vs(g, V)
    z, zv = g['ziel'], _d(vs.get('ziel'))
    art = zv.get('art')
    if art == 'temperatur_halten':
        GV = {gr.get('id'): gr for gr in _l(zv.get('fuehler')) if isinstance(gr, dict)}
        for gr in _l(z.get('fuehler')):
            gid = gr.get('id')
            ents = W.get('fuehler_%s' % gid) or []
            v0 = (_l(_d(GV.get(gid)).get('entities')) or [None])[0]
            if isinstance(v0, dict) and 'soll' in v0:
                s = _wert_pflicht(W, F, 'soll_%s' % gid)
                VE = _l(_d(GV.get(gid)).get('entities'))   # das Alter je Fuehler (max_alter_h, alter_attribut) aus dem Vorschlag, je Stelle
                gr['entities'] = [dict({k: _kopie(_d(VE[i] if i < len(VE) else None)[k]) for k in ('max_alter_h', 'alter_attribut') if k in _d(VE[i] if i < len(VE) else None)},
                                       entity=e, soll=_kopie(s)) for i, e in enumerate(ents)]
            else:
                gr['entities'] = list(ents)
        if 'soll' in zv:
            z['soll'] = _wert_pflicht(W, F, 'soll')
        z['hysterese_k'] = W.get('hysterese')
        if 'plus_k' in zv:
            z['plus_k'] = _wert_pflicht(W, F, 'plus')
    elif art == 'waerme_verschieben':
        for t in ('quelle', 'ziel'):
            z[t]['entities'] = list(W.get(t) or [])
        z['gefaelle_min_k'] = _wert_pflicht(W, F, 'gefaelle')
        z['hoechstens']['noetig'] = _wert_pflicht(W, F, 'noetig')
        if 'gern' in _d(zv.get('hoechstens')):
            z['hoechstens']['gern'] = _wert_pflicht(W, F, 'gern')
    elif art == 'sollwert':
        e = W.get('basis_auto')
        z['basis_auto'] = dict(_kopie(_d(zv.get('basis_auto')) or {'op': '==', 'wert': 'on', 'unlesbar': 'falsch', 'text': 'Grundwert von Hand'}), entity=e) if e else None
    elif art == 'einmal':
        t = W.get('fertig_bis')
        m = _HHMM.match(t or '')
        if t is not None and not m:
            F.setdefault('fertig_bis', 'uhrzeit')
        z['fertig_bis'] = '%02d:%s' % (int(m.group(1)), m.group(2)) if m else t
        z['kwh'] = W.get('kwh')
        for k, _n, _lo, _hi, _e, _gz in EINMAL_FELDER if MODI else ():   # GERAET_V2
            if k in W:
                if W[k] is None:
                    F.setdefault(k, 'pflicht')
                z[k] = W[k]
        if FERNSTART and 'start_erkennen' in W:   # START_ERKENNEN_V1
            z['start_erkennen'] = W['start_erkennen'] is True
        if POPUP_FELDER and z.get('modus') in POPUP_MODI and ('fertig_feld' in W or 'anmelde_schalter' in W):   # HAUSHALT_POPUP_V1
            if W.get('fertig_feld') and isinstance(z.get('fertig_bis'), str):
                z['fertig_bis'] = {'entity': W['fertig_feld'], 'vorgabe': z['fertig_bis']}
            if W.get('anmelde_schalter') and not W.get('fertig_feld'):   # die Anmeldung ueber den Schalter gilt nur bis zum Datum im Feld (anlage V33)
                F.setdefault('fertig_feld', 'pflicht')
            if W.get('anmelde_schalter'):
                z['anmeldung_helfer'] = {'entity': W['anmelde_schalter']}
            else:
                z.pop('anmeldung_helfer', None)
    elif art == 'ueberschuss':
        z['budget_kwh_tag'] = W.get('budget_tag')
    elif art == 'frist':   # FRIST_V1
        z['alle_tage'] = _wert_pflicht(W, F, 'alle_tage')
        z['dauer_min'] = W.get('dauer_min')
        z['kwh'] = W.get('kwh')
        t = W.get('fertig_bis')
        m = _HHMM.match(t or '')
        if t is not None and not m:
            F.setdefault('fertig_bis', 'uhrzeit')
        z['fertig_bis'] = '%02d:%s' % (int(m.group(1)), m.group(2)) if m else t
        if W.get('frueh_tage') is not None:   # FRIST_TEMP_V1
            z['frueh_tage'] = W.get('frueh_tage')
        else:
            z.pop('frueh_tage', None)
        if W.get('fuehler'):
            z['fuehler'] = W.get('fuehler'); z['erledigt_c'] = W.get('erledigt_c') if W.get('erledigt_c') is not None else 60
        else:
            z.pop('fuehler', None); z.pop('erledigt_c', None)
    if LADESCHALTER and 'speicher' in zv:   # LADESCHALTER_V1
        z['speicher'] = W.get('speicher')
    return g, F


def nimm_woraus(g, V, W, F):
    g = _kopie(g)
    vs = _vs(g, V)
    wr, wv = g['woraus'], _d(vs.get('woraus'))
    ge = wr['gern']
    if 'quelle' in W:
        mod = W.get('quelle')
        if mod in ('plan_ueberschuss', 'ueberschuss'):
            ein, aus = _schwellen(g, V)
            for i in range(len(ein)):
                ein[i], aus[i] = W.get('ein_%d' % i), W.get('aus_%d' % i)
                for x, v in (('ein_%d' % i, ein[i]), ('aus_%d' % i, aus[i])):
                    if v is None:
                        F.setdefault(x, 'pflicht')
                if ein[i] is not None and aus[i] is not None and aus[i] > ein[i]:
                    F.setdefault('aus_%d' % i, 'flattert')
            u0 = _d(ge.get('ueberschuss')) or _d(_d(wv.get('gern')).get('ueberschuss'))
            if u0.get('bezug_zaehlt') is True:   # BEZUG_V1: unter der eigenen Leistung kaeme der Rest aus dem Netz
                mind = [_zahl(_d(g.get('schalten')).get('min_w')) or 0] if _d(g.get('schalten')).get('art') == 'leistung' else _w_stufen(g)
                for i in range(len(aus)):
                    if aus[i] is not None and i < len(mind) and aus[i] < max(1, round(mind[i])):
                        F.setdefault('aus_%d' % i, 'netzbezug')
            ge['ueberschuss'] = {'ein_w': ein, 'aus_w': aus, 'netz_w': u0.get('netz_w'), 'glaetten_min': u0.get('glaetten_min') or 5,
                                 'reserve': u0.get('reserve', 'rang') if u0.get('reserve', 'rang') in ('rang', 0) else 'rang',
                                 **({'bezug_zaehlt': True} if u0.get('bezug_zaehlt') is True else {})}   # BEZUG_V1
            ge['absicht'] = mod == 'plan_ueberschuss'
        else:
            ge['ueberschuss'] = None
            ge['absicht'] = True
    if 'noetig' in W:
        wr['noetig'] = {'immer': W['noetig'] is True, 'ohne_plan': W['noetig'] is True}   # gekoppelt: noetig ohne Plan heisst auch immer
    ge['wenn'] = [dict(_kopie(b), entity=W['wenn_%d' % i]) for i, b in enumerate(_l(_d(wv.get('gern')).get('wenn'))) if W.get('wenn_%d' % i)]
    if isinstance(wv.get('budget'), dict):
        mx, mv = _wert_pflicht(W, F, 'budget_max'), _wert_pflicht(W, F, 'budget_vorladen')
        e = W.get('budget_zaehler')
        wr['budget'] = {'heute_kwh': {'entity': e, 'attribut': None, 'vorgabe': 0}, 'max_kwh': mx, 'max_kwh_vorladen': mv} if e else None
    for k, f in (('akku_bis_pct', 'akku_bis'), ('netz_bis_ct', 'netz_bis')):   # GERAET_V2: nur, wenn das Feld gezeigt wurde
        if f in W or f + '_e' in W:
            w = _wert_pflicht(W, F, f, pflicht=False)
            if w is None:
                ge.pop(k, None)   # leer: kein Schluessel (ein V1-Block kennt ihn nicht)
            else:
                ge[k] = w
                g['fassung'] = GERAET_FASSUNG_V2
    g['rang'] = W.get('rang')
    return g, F


def _fenster(t):
    """'08:00-18:00, 20:00-22:00' -> [['08:00', '18:00'], ...] oder None (kaputt)."""
    R = []
    for p in str(t).split(','):
        m = _FENSTER.match(p)
        if not m:
            return None
        a, b = (_HHMM.match(x) for x in m.groups())
        if not a or not b:
            return None
        R.append(['%02d:%s' % (int(a.group(1)), a.group(2)), '%02d:%s' % (int(b.group(1)), b.group(2))])
    return R or None


def nimm_schutz(g, V, W, F):
    g = _kopie(g)
    vs = _vs(g, V)
    s, sv = g['schutz'], _d(vs.get('schutz'))
    s['min_lauf_min'] = _wert_pflicht(W, F, 'min_lauf')
    s['pause_min'] = W.get('pause')
    if 'starts_tag' in s or W.get('starts') is not None:
        s['starts_tag'] = W.get('starts')
    t = W.get('zeitfenster')
    zf = _fenster(t) if t else None
    if t and zf is None:
        F.setdefault('zeitfenster', 'zeitfenster')
    if 'zeitfenster' in s or zf:
        s['zeitfenster'] = zf
    fv = sv.get('freigabe') if isinstance(sv.get('freigabe'), dict) else FREIGABE_VORGABE
    s['freigabe'] = dict(_kopie(fv), entity=W['freigabe']) if W.get('freigabe') else None
    sp = []
    for i, b in enumerate(_l(sv.get('sperren'))):
        e = W.get('sperre_%d' % i)
        if not e:
            continue
        b = dict(_kopie(b), entity=e)
        if ist_verweis(b.get('wert')) or _zahl(b.get('wert')) is not None:
            if W.get('sperre_%d_wert' % i) is None:
                F.setdefault('sperre_%d_wert' % i, 'pflicht')
            b['wert'] = W.get('sperre_%d_wert' % i)
        sp.append(b)
    s['sperren'] = sp
    return g, F


NIMM = {'user': nimm_user, 'schalten': nimm_schalten, 'ziel': nimm_ziel, 'woraus': nimm_woraus, 'schutz': nimm_schutz}


def entities(x):
    """alle Entity-Kennungen im Block (fuer die Werte des Satzes)."""
    R = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ('entity', 'messung', 'netz_w') and isinstance(v, str) and _EID.match(v):
                R.append(v)
            else:
                R += entities(v)
    elif isinstance(x, list):
        for v in x:
            R += [v] if isinstance(v, str) and _EID.match(v) else entities(v)
    return [e for i, e in enumerate(R) if e not in R[:i]]


def entwurf_inhalt(gid, g, satz, um, modus=None):
    """-> der Inhalt der Datei geraete_entwurf/<id>.json (Marke entwurf; nur gelesen von einrichtung.py --geraet-entwurf). GERAET_UEBERNEHMEN_V1: mit
    Modus dazu "modus" (einrichtung.py GERAET_ENTWURF_V2); ohne wie 1.14.0."""
    E = {'entwurf': True, 'fassung': ENTWURF_FASSUNG, 'marke': MARKE, 'id': gid, 'geraet': _kopie(g), 'satz': satz, 'um': um, 'version': INTEGRATION_VERSION}
    if modus is not None:
        E['modus'] = modus
    return E
# ---- GERAET_ASSISTENT_V1 Ende rein


def vorlagen_lesen(anzeige_pfad):
    """im Executor: die Vorlagen aus dem Katalog der Integration (kern._A, wie die Einrichtung) und die belegten ids (Plaetze des Katalogs,
    Dinge des Standorts aus dem Anzeige-Modell -- nur gelesen). -> (V, belegt)"""
    with _kern.SPERRE:
        A = _kern._A()
        A.neu_laden()
        K = A.katalog()
        V = _kopie(vorlagen(K))
        belegt = set(_d(K.get('plaetze'))) | set(_d(K.get('eintraege')))
        try:   # LADESCHALTER_V1: die Speicher ohne Platz stehen nur im Standort (mit Kennwerten)
            SD = A.dinge('stromspeicher')
        except Exception:   # noqa: BLE001 -- ohne Standort nur das Anzeige-Modell
            SD = []
    res = anzeige_lesen(anzeige_pfad)
    if res.get('ok'):
        belegt |= {d.get('id') for d in _l(_d(res.get('anzeige')).get('dinge')) if isinstance(d, dict) and isinstance(d.get('id'), str)}
    if LADESCHALTER:   # LADESCHALTER_V1: die Wahl an jede Vorlage mit ziel.speicher
        sw = speicher_wahl(_d(res.get('anzeige')).get('dinge') if res.get('ok') else [], SD)
        for v in V.values():
            if isinstance(v, dict) and 'speicher' in _d(_d(v.get('vorschlag')).get('ziel')):
                v[SPEICHER_WAHL] = [list(x) for x in sw]
    return V, belegt


def entwurf_schreiben(conf_pfad, gid, inhalt):
    """im Executor, die EINE Stelle, an der der Assistent schreibt: /config/energiesteuerung/geraete_entwurf/<id>.json -- neu angelegt (O_EXCL,
    kein Symlink verfolgt), nie ueberschrieben; ist <id> vergeben, <id>_2 ... inhalt(id) -> dict. -> (id, Pfad)."""
    o = ziel_ordner(conf_pfad)
    d = os.path.join(o, GERAETE_ORDNER)
    if os.path.islink(d):
        raise ValueError('%s ist ein Symlink -- geschrieben wird nur in einen echten Ordner' % GERAETE_ORDNER)
    if not os.path.isdir(d):
        os.mkdir(d, 0o755)
    if os.path.realpath(d) != d or os.path.dirname(d) != o:
        raise ValueError('%s liegt nicht unter dem Ordner der Energiesteuerung' % GERAETE_ORDNER)
    for n in range(1, 100):   # atomar: erst eine verborgene Temp-Datei (O_EXCL, fsync), dann os.link auf den Namen -- scheitert, wenn er vergeben ist
        name = gid if n == 1 else '%s_%d' % (gid[:ID_MAX], n)
        p = os.path.join(d, name + '.json')
        tmp = os.path.join(d, '.%s.tmp%d' % (name, os.getpid()))
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o644)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as fh:
                fh.write(json.dumps(inhalt(name), ensure_ascii=False, indent=1) + '\n')
                fh.flush()
                os.fsync(fh.fileno())
            try:
                os.link(tmp, p)
            except FileExistsError:
                continue
            return name, p
        finally:
            os.unlink(tmp)   # die Temp-Datei geht immer weg; ein halber Entwurf liegt nie unter <id>.json
    raise ValueError('kein freier Dateiname fuer %s' % gid)


def grund(x):
    """eine Ausnahme beim Lesen/Speichern -> Klartext ohne Ausnahmetyp und ohne Pfad."""
    if isinstance(x, ValueError):
        return GRUND_ORDNER
    if isinstance(x, OSError):
        return GRUND_RECHTE
    return GRUND_SONST


def _ist_admin_sync(u):
    return u is not None and bool(getattr(u, 'is_admin', False))


EINGABE_BLEIBT = True   # EINGABE_BLEIBT_V1. Rueckweg: sed -i 's/^EINGABE_BLEIBT = True/EINGABE_BLEIBT = False/' geraet_flow.py


def mit_eingabe(schema, fehler, eingabe):
    """EINGABE_BLEIBT_V1 (21.12.2026, am Frontend gelesen): nach einem Befund baut die Oberflaeche das Formular neu und fuellt es aus dem Schema -- ohne das
    hier staenden wieder die Vorschlaege da, jede Wahl der Seite waere weg und ein zweites Weiter naehme sie nie. -> Schema mit der Eingabe als Vorschlag;
    ein geleertes Feld bleibt leer. Ohne Befund oder Eingabe das Schema selbst."""
    if not EINGABE_BLEIBT or not fehler or not isinstance(eingabe, dict):
        return schema
    S = {}
    for key, feld in schema.schema.items():
        if isinstance(key, vol.Marker):
            neu = copy.copy(key)
            h = {k: v for k, v in (key.description or {}).items() if k != 'suggested_value'}
            if eingabe.get(key.schema) is not None:
                h['suggested_value'] = eingabe[key.schema]
            neu.description = h or None
            key = neu
        S[key] = feld
    return vol.Schema(S)


class AssistentMixin:
    """GERAET_ASSISTENT_V1 + GERAET_UEBERNEHMEN_V1: die Schritte des Assistenten fuer jeden Flow (Subentry und Optionen). Braucht self.hass,
    self.context, async_show_form, async_abort. self._aendern: None (neues Geraet) oder {'id', 'name'} (Werte aendern eines Geraets aus der App)."""

    _V = None
    _V0 = None
    _belegt: set = set()
    _g = None
    _aendern = None

    def _lies(self, eid):
        s = self.hass.states.get(eid) if isinstance(eid, str) else None
        return {'state': s.state, 'attributes': dict(s.attributes)} if s is not None else None

    async def _vorlagen(self):
        """-> None oder ein Abbruch mit Grund. V0 = Vorlagen des Katalogs, V = mit dem gewaehlten Modus."""
        if self._V0 is None:
            try:
                self._V0, self._belegt = await self.hass.async_add_executor_job(vorlagen_lesen, self.hass.config.path(*ANZEIGE_DATEI))
            except Exception:   # noqa: BLE001 -- ohne Katalog kein Assistent, nie still
                return self.async_abort(reason='keine_vorlagen', description_placeholders={'fehler': GRUND_KATALOG})
            if not self._V0:
                return self.async_abort(reason='keine_vorlagen', description_placeholders={'fehler': GRUND_KEINE})
            self._V = _kopie(self._V0)
        return None

    async def async_step_user(self, user_input=None):
        r = await self._vorlagen()
        if r is not None:
            return r
        return await self._schritt('user', user_input)

    async def async_step_schalten(self, user_input=None):
        return await self._schritt('schalten', user_input)

    async def async_step_ziel(self, user_input=None):
        return await self._schritt('ziel', user_input)

    async def async_step_woraus(self, user_input=None):
        return await self._schritt('woraus', user_input)

    async def async_step_schutz(self, user_input=None):
        return await self._schritt('schutz', user_input)

    def _felder(self, sid):
        return FELDER[sid](None if sid == 'user' and self._g is None else self._g, self._V)

    def _schritte(self):
        """die Schritte mit Feldern; beim Aendern ohne user (die Art des Geraets bleibt)."""
        return [s for s in SCHRITTE if not (self._aendern and s == 'user') and self._felder(s)]

    async def _schritt(self, sid, user_input):
        L = self._felder(sid)
        fehler = {}
        if user_input is not None:
            if sid == 'ziel' and MODI:   # GERAET_UEBERNEHMEN_V1: ein anderer Modus legt seine Werte auf Vorschlag und Block, dann die Fragen neu
                fm = next((f for f in L if f['id'] == 'modus'), None)
                w = user_input.get(fm['k']) if fm else None
                if fm and w in [o[0] for o in fm['optionen']] and w != fm['vor']:
                    vid = self._g['vorlage']
                    vorher = [f['id'] for f in FELDER['schalten'](self._g, self._V)]
                    self._V = modus_setzen(self._V0, vid, w)
                    self._g = modus_block(self._g, self._V0, vid, w)
                    if [f['id'] for f in FELDER['schalten'](self._g, self._V)] != vorher:
                        return await self.async_step_schalten()
                    return await self.async_step_ziel()
            if sid == 'schalten' and BETRIEBSART:   # BETRIEBSART_V1: eine neue Entity mit Betriebsarten -> ihre Liste merken und das Formular mit der Wahl neu
                fe = next((f for f in L if f['id'] == 'ba_entity'), None)
                e_ = user_input.get(fe['k']) if fe else None
                o_ = ba_optionen(self._lies(e_)) if isinstance(e_, str) and e_.split('.', 1)[0] in DOM_BETRIEBSART else None
                vid = self._g['vorlage']
                if o_ and _d(self._V[vid].get('_ba_optionen')) != {'entity': e_, 'optionen': o_}:
                    self._V[vid]['_ba_optionen'] = {'entity': e_, 'optionen': o_}
                    self._g = _kopie(self._g)
                    self._g['schalten']['entity'] = e_
                    return await self._schritt(sid, None)
            W, F = lesen(L, {f['id']: user_input.get(f['k']) for f in L}, self._lies)
            if sid == 'schalten' and W.get('ls_entity') and 'ls_entity' not in F:   # LEISTUNG_V1: nennt die Zahl keine Einheit, wird sie gefragt -- was schon eingetragen ist, bleibt
                e_ = W['ls_entity']
                ohne = e_ if _d(_d(self._lies(e_)).get('attributes')).get('unit_of_measurement') not in LS_EINHEITEN else None
                vid = self._g['vorlage']
                if ohne != self._V[vid].get('_ls_ohne_einheit') or (ohne is None and 'ls_einheit' in W):
                    self._V[vid]['_ls_ohne_einheit'] = ohne
                    W.pop('ls_einheit', None)
                    F.pop('ls_einheit', None)
                    if ohne:
                        self._g, _f = NIMM[sid](self._g, self._V, W, {})
                        return await self._schritt(sid, None)
            W.pop('modus', None)
            vorher_vid = (self._g or {}).get('vorlage')
            g, F = NIMM[sid](self._g, self._V, W, F)
            if not F:
                if sid == 'user' and g.get('vorlage') != vorher_vid:   # MODI: die Vorgabe der Vorlage gilt ab der Wahl
                    m = modus_vorgabe(self._V0.get(g['vorlage']))
                    self._V = modus_setzen(self._V0, g['vorlage'], m) if m else _kopie(self._V0)
                    if m:
                        g = modus_block(g, self._V0, g['vorlage'], m)
                self._g = g
                return await self._weiter(sid)
            k = {f['id']: f['k'] for f in L}
            fehler = {k.get(i, 'base'): c for i, c in F.items()}
        return self.async_show_form(step_id=sid, data_schema=mit_eingabe(self._schema(L), fehler, user_input), errors=fehler, description_placeholders=self._platz(sid))

    async def _weiter(self, sid):
        for s in SCHRITTE[SCHRITTE.index(sid) + 1:]:
            if self._felder(s):
                return await getattr(self, 'async_step_' + s)()
        return await self.async_step_satz()

    def _platz(self, sid):
        if sid == 'user':
            return {'liste': liste(self._V)}
        if sid == 'ziel':
            return {'name': str(self._g.get('name') or ''), 'modi': modi_text(self._g, self._V)}
        return {'name': str(self._g.get('name') or '')}

    @staticmethod
    def _schema(L):
        S = {}
        for f in L:
            if f['art'] == 'entity':
                cfg = {'multiple': bool(f.get('viele'))}
                if f.get('dom'):
                    cfg['filter'] = {'domain': list(f['dom'])}   # nur die Auswahl; geprueft wird in lesen() mit Klartext-Fehler
                sel = selector.EntitySelector(selector.EntitySelectorConfig(**cfg))
            elif f['art'] == 'zahl':
                kf = {'mode': selector.NumberSelectorMode.BOX, 'step': 1 if f.get('ganz') else 'any'}
                if f.get('einheit'):
                    kf['unit_of_measurement'] = f['einheit']
                sel = selector.NumberSelector(selector.NumberSelectorConfig(**kf))   # ohne min/max: ausserhalb lehnt lesen() mit Klartext ab
            elif f['art'] == 'wahl':
                sel = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=w, label=t) for w, t in f['optionen']],
                                                                            mode=selector.SelectSelectorMode.LIST))
            elif f['art'] == 'bool':
                sel = selector.BooleanSelector()
            else:
                sel = selector.TextSelector()
            v = f.get('vor')
            if f['art'] in ('wahl', 'bool') and v is not None:
                key = vol.Optional(f['k'], default=v)
            elif v not in (None, '', []):
                key = vol.Optional(f['k'], description={'suggested_value': v})   # vorgeschlagen, nicht default: ein geleertes Feld bleibt leer
            else:
                key = vol.Optional(f['k'])
            S[key] = sel
        return vol.Schema(S)

    def _werte(self):
        W = {}
        for e in entities(self._g):
            s = self._lies(e)
            if s is not None:
                W[e] = s
        return W

    def _eintrag_id(self):
        """der Eintrag, an dem der Flow haengt (Subentry: _get_entry, Optionen: config_entry)."""
        try:
            return self._get_entry().entry_id
        except Exception:   # noqa: BLE001
            ce = getattr(self, 'config_entry', None)
            return getattr(ce, 'entry_id', None)

    async def _darf_uebernehmen(self):
        """UEBERNEHMEN nur mit Motor am Eintrag und nur fuer einen Admin (die Flow-Schnittstelle verlangt Admin schon; ohne Nutzer im Kontext
        rief Home Assistant selbst)."""
        if not UEBERNEHMEN:
            return False
        k = (self.hass.data.get(DOMAIN) or {}).get(self._eintrag_id())
        if k is None or not getattr(k, 'adresse', None):
            return False
        uid = (self.context or {}).get('user_id')
        if uid is None:
            return True
        return _ist_admin_sync(await self.hass.auth.async_get_user(uid))

    async def async_step_satz(self, user_input=None):
        """Die Regel als EIN SATZ (geraet_satz.satz mit den Werten aus hass.states) -- Uebernehmen (Admin, POST standort), Entwurf speichern oder zurueck."""
        g = fassung_bilden(self._g)
        satz = _satz.satz(g, self._werte())
        ueb = await self._darf_uebernehmen()
        wege = ([(UEBERNEHMEN_WEG, UEBERNEHMEN_TEXT)] if ueb else []) + ([] if self._aendern else [(SPEICHERN, SPEICHERN_TEXT)]) \
            + [(ZURUECK + s, ZURUECK_TEXT + FRAGE[s]) for s in self._schritte()]
        if user_input is not None:
            w = user_input.get(WIE_WEITER)
            if isinstance(w, str) and w.startswith(ZURUECK) and w[len(ZURUECK):] in self._schritte():
                return await getattr(self, 'async_step_' + w[len(ZURUECK):])()
            if w == UEBERNEHMEN_WEG and ueb:
                return await self._uebernehmen(g)
            if w == SPEICHERN and not self._aendern:
                gid = geraet_id(g.get('name'), self._belegt)
                um = time.strftime('%Y-%m-%d %H:%M:%S')
                try:
                    name, _p = await self.hass.async_add_executor_job(entwurf_schreiben, self.hass.config.path(), gid, lambda n: entwurf_inhalt(n, g, satz, um, modus_ist(g, self._V) if modi(self._V0.get(g.get('vorlage'))) else None))
                except Exception as x:   # noqa: BLE001
                    return self.async_abort(reason='schreibfehler', description_placeholders={'fehler': grund(x)})
                return self.async_abort(reason='geraet_entwurf', description_placeholders={
                    'name': str(g.get('name') or ''), 'datei': '%s/%s/%s.json' % ('energiesteuerung', GERAETE_ORDNER, name)})
        vor = UEBERNEHMEN_WEG if self._aendern and ueb else SPEICHERN if not self._aendern else wege[0][0]
        S = vol.Schema({vol.Required(WIE_WEITER, default=vor): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=w, label=t) for w, t in wege], mode=selector.SelectSelectorMode.LIST))})
        hinweis = HINWEIS_AENDERN if self._aendern else (HINWEIS_UEBERNEHMEN if ueb else HINWEIS_ENTWURF)
        return self.async_show_form(step_id='satz', data_schema=S, description_placeholders={'satz': satz, 'name': str(g.get('name') or ''), 'hinweis': hinweis})

    async def _uebernehmen(self, g):
        """POST /api/v1/standort geraet_uebernehmen -- neue id aus dem Namen (nie eine des Standorts, des Overlays, des Zustands), beim Aendern die eigene."""
        if self._aendern:
            gid = self._aendern['id']
        else:
            st = await standort_holen(self.hass)
            if not st.get('ok'):
                return self.async_abort(reason='uebernehmen_fehl', description_placeholders={'grund': str(st.get('grund'))[:200]})
            k = (self.hass.data.get(DOMAIN) or {}).get(self._eintrag_id())
            gid = geraet_id(g.get('name'), set(self._belegt) | belegt_aus(st, getattr(k, 'data', None)))
        uid = (self.context or {}).get('user_id')
        try:
            res = await motor_befehl(self.hass, PFAD_STANDORT, uebernehmen_body(gid, g, await nutzer_name(self.hass, uid)))
        except HomeAssistantError as x:
            return self.async_abort(reason='uebernehmen_fehl', description_placeholders={'grund': str(x)[:200]})
        if res.get('ok') is False:
            return self.async_abort(reason='uebernehmen_fehl', description_placeholders={'grund': str(res.get('grund'))[:200]})
        return self.async_abort(reason='geraet_uebernommen', description_placeholders={'name': str(g.get('name') or '')})


class GeraetFlow(AssistentMixin, ConfigSubentryFlow):
    """GERAET_ASSISTENT_V1: Geraet hinzufuegen -- fuenf Fragen, der Satz, ein Entwurf (wie 1.14.0) oder Uebernehmen (GERAET_UEBERNEHMEN_V1).
    Kein Subentry, kein Eintrag, nichts scharf."""

    def __init__(self) -> None:
        self._V = None
        self._V0 = None
        self._belegt = set()
        self._g = None
        self._aendern = None
