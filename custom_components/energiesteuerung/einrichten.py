# -*- coding: utf-8 -*-
"""einrichten.py -- BLAETTERN_V1 (22.12.2026, E307): die Einrichtung als eigene Seite mit Zurueck und Weiter.

Der Dialog von Home Assistant kennt kein Zurueck. Diese Datei laesst dieselben Schritte (geraet_flow.py, optionen.py) ueber eigene Flow-Verwalter laufen und merkt sich
vor jedem Weiter den Stand des Flows. Zurueck legt diesen Stand wieder hin. Pruefungen, Vorschlaege und der Weg zum Motor bleiben in den Schritten: hier steht
keine zweite Regel und kein zweiter Schreibweg.

Zurueck endet, wo etwas geschehen ist (SCHRANKE): ein ausgeschaltetes Geraet oder ein gelaufener Schalt-Test laesst sich nicht zurueckblaettern. Lehnt die App etwas ab,
endet der Schritt nicht: die letzte Seite steht wieder da, mit dem Grund.

Alle Kommandos nur fuer Admins, wie die Flow-Schnittstelle von Home Assistant."""
from __future__ import annotations

import asyncio
import copy
import functools
import hashlib
import json
import logging
import os
import time
import uuid
from datetime import timedelta

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState, ConfigSubentryFlowManager, OptionsFlowManager
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResultType, InvalidData, UnknownFlow
from homeassistant.helpers.data_entry_flow import _BaseFlowManagerView
from homeassistant.helpers.translation import async_get_translations
from homeassistant.util import dt as dt_util

from .basis import geraet_satz as _satz

LOGGER = logging.getLogger(__name__)

DOMAIN = 'energiesteuerung'
SPEICHER = DOMAIN + '_einrichten'   # hass.data
TYP = 'geraet'                      # Subentry-Typ "Geraet hinzufuegen"
EIN_WEG = True   # EIN_WEG_V1. Rueckweg: sed -i 's/^EIN_WEG = True/EIN_WEG = False/' einrichten.py
SEITE_PFAD, SEITE_ELEMENT, SEITE_DATEI = 'energiesteuerung-einrichtung', 'energiesteuerung-einrichtung', 'einrichten.js'
BEHALTEN = timedelta(hours=24)      # BEHALTEN_SAGEN_V1: so lange nach dem Anlegen steht der Hinweis da
SITZUNGEN_MAX = 12
ALLES_PFLICHT = ('stufe1', 'stufe2', 'planung')   # PFLICHT_EHRLICH_V1: auf diesen Seiten geht es ohne Antwort auf jede Frage nicht weiter
SITZUNG_S = 3600                    # so lange bleibt ein offener Stand liegen
BWWP_VORLAGE = 'ww_waermepumpe'   # BWWP_DA_V1
EVCC_PLATZ, EVCC_FRIST_S = {'auto': 'auto', 'hausakku': 'hausakku', 'sg_ready': 'waermepumpe', 'waermepumpe': 'waermepumpe'}, 3   # EVCC_WEG_V1: welcher Teil es sagt; so lange darf evcc fuer eine Antwort brauchen
LAEDT_S = 20                        # LAEDT_NEU_V1: so lange wartet die Seite, wenn sich die Integration gerade neu laedt
VOR_S = 240                         # SUCHE_MERKEN_V1: etwas kuerzer, als die Suche gilt (basis/anlage.py SUCHE_S)
VOR_RUHE = 5                        # BEREIT_V1: beim Nachsehen nach einer Suche mindestens so viele Suchdauern Ruhe
FERTIG_S = 600                      # so lange weiss die Seite noch, wie ein Weg ausging: kam die Antwort nicht an, fragt sie nach, statt es noch einmal zu tun
SCHRANKE = ('wieder', 'test_lauf', 'test_ergebnis', 'umstellen_lauf')   # davor ist etwas geschehen: kein Zurueck ueber diese Seite
ABGELEHNT = ('abgelehnt', 'rechenfehler', 'schreibfehler', 'app_antwortet_nicht')   # nichts gespeichert: die Eingaben bleiben stehen
NACH_SCHREIBEN = ('aus', 'wieder')   # hier hat die App schon etwas geaendert: ein Nein beendet den Weg wie im Dialog, der Text nennt, was aus ist
ANDERE_SEITE = ('nr', 'rolle', 'titel', 'gruppe', 'teil')   # derselbe Schritt, aber eine andere Seite (Flaeche 2, der naechste Sensor)
NICHT_MERKEN = ('hass', 'cur_step', 'context', 'handler', 'flow_id', 'init_data')
NUR_VERWEIS = ('_K', '_E', '_V0', '_reg')   # gross und nur gelesen
SEITE = (FlowResultType.FORM, FlowResultType.MENU)


class Sitzung:
    """ein offener Weg durch die Einrichtung: der Flow, sein Verwalter und die Seiten davor."""

    def __init__(self, art, verwalter, flow_id, nutzer):
        self.id = uuid.uuid4().hex
        self.art, self.verwalter, self.flow_id, self.nutzer = art, verwalter, flow_id, nutzer
        self.vorher = []   # [(Stand des Flows, seine Seite)]
        self.um = time.monotonic()
        self.heute = None   # HEUTE_GLEICH_V1: der Standort, von dem dieser Weg ausgeht
        self.vor = None     # SUCHE_MERKEN_V1: fuer so viele Zustaende ist vorgerechnet
        self.schloss = asyncio.Lock()

    @property
    def flow(self):
        return self.verwalter._progress.get(self.flow_id)   # noqa: SLF001 -- eigener Verwalter


def _nur_gelesen(flow):
    """STAND_FLOTT_V1 (26.12.2026): gross und im Weg nie geaendert, nur als Ganzes ersetzt -- der Vorschlag, der Katalog, die Geraete und jeder einzelne Zustand (nicht die Sammlung
    der Zustaende: in die kommen Werte dazu). Beim Neu konfigurieren am Flow selbst, beim Sensor tauschen in _an."""
    an = getattr(flow, '_an', None)
    if isinstance(an, dict):
        yield from (an.get(k) for k in ('V', 'KAT', 'E', 'G'))
        yield from (an.get('Z') or {}).values()
    if isinstance(getattr(flow, '_KAT', None), dict):   # sonst ist _V die Vorlage eines Geraets, und die aendert sich
        yield from (getattr(flow, k, None) for k in ('_V', '_KAT', '_G'))
        yield from (getattr(flow, '_Z', None) or {}).values()


def stand_merken(flow):
    """-> der Stand des Flows als Kopie. Ein gemeinsames memo: was im Flow dasselbe Objekt ist, ist es auch in der Kopie. Was nur gelesen wird, bleibt der Verweis."""
    memo, aus = {id(x): x for x in _nur_gelesen(flow) if x is not None}, {}
    for k, v in vars(flow).items():
        if k in NICHT_MERKEN or k.startswith('_FlowHandler__'):
            continue
        if k in NUR_VERWEIS:
            aus[k] = v
            continue
        try:
            aus[k] = copy.deepcopy(v, memo)
        except Exception:   # noqa: BLE001 -- eine Aufgabe oder ein Objekt von Home Assistant: der Verweis reicht
            aus[k] = v
    return aus


def _handys(L):
    from . import optionen as _op
    return ', '.join(t for _d, t in _op.melder_auswahl(L))


def stand_legen(flow, stand, seite):
    for k in [k for k in vars(flow) if k not in NICHT_MERKEN and not k.startswith('_FlowHandler__') and k not in stand]:
        delattr(flow, k)
    vars(flow).update(stand)
    flow.cur_step = seite


def neue_seite(alt, neu):
    """ist neu eine andere Seite als alt? Dieselbe mit Fehlern oder mit einem Feld mehr ist es nicht."""
    if neu.get('type') not in SEITE:
        return False
    if alt.get('step_id') != neu.get('step_id'):
        return True
    if neu.get('errors'):
        return False
    na, nb = ({str(k) for k in (getattr(x.get('data_schema'), 'schema', None) or {})} for x in (alt, neu))
    if na and nb and not na & nb:   # derselbe Schritt mit lauter anderen Fragen (Dein Haus)
        return True
    a, b = alt.get('description_placeholders') or {}, neu.get('description_placeholders') or {}
    return any(a.get(k) != b.get(k) for k in ANDERE_SEITE)


def _daten(hass):
    if SPEICHER not in hass.data:
        hass.data[SPEICHER] = {'opt': OptionsFlowManager(hass), 'neu': ConfigSubentryFlowManager(hass), 'offen': {}, 'fertig': {}}
    return hass.data[SPEICHER]


def _weg(D, s):
    D['offen'].pop(s.id, None)
    try:
        s.verwalter.async_abort(s.flow_id)
    except UnknownFlow:
        pass


def aufraeumen(D):
    for k in [k for k, (um, _n, _a) in D['fertig'].items() if time.monotonic() - um > FERTIG_S]:
        del D['fertig'][k]
    alt = sorted(D['offen'].values(), key=lambda s: s.um)
    for i, s in enumerate(alt):
        if time.monotonic() - s.um > SITZUNG_S or len(alt) - i > SITZUNGEN_MAX:
            _weg(D, s)


GEAENDERT = 'Dein Haus wurde inzwischen an anderer Stelle ge\u00e4ndert. Beginne noch einmal, deine Antworten sind schon eingetragen.'


async def _heute(hass):
    """HEUTE_GLEICH_V1 -> [Kennung dessen, was heute gilt, oder None, wenn die App nicht antwortet; Kennung des wartenden Entwurfs]. Ein Weg fuer das Haus merkt sich beim Oeffnen
    das ganze Haus und schreibt am Ende alles: wer spaeter weitermacht, naehme sonst still zurueck, was seither gespeichert wurde."""
    from . import optionen as _op
    st = await _op.standort_holen(hass)

    def entwurf():
        try:
            z = os.stat(hass.config.path(_op.ENTWURF_ORDNER, _op.ENTWURF_DATEI))
            return [z.st_mtime_ns, z.st_size]
        except OSError:
            return None
    app = hashlib.md5(json.dumps([st.get('basis_md5'), st.get('uebernommen_um'), st.get('overlay')], sort_keys=True, default=str).encode()).hexdigest() if st.get('ok') else None
    return [app, await hass.async_add_executor_job(entwurf)]


def _vergleicht(art, pfad):
    """Geraete vergleicht die App selbst (NACHEINANDER_V1); alles andere hier."""
    return art == 'haus' or art == 'opt' and (pfad or [{}])[0].get('next_step_id') != 'geraete'


STUMM = 'Die App antwortet gerade nicht, vielleicht startet sie neu. Bitte in einer Minute noch einmal auf \u201eWeiter\u201c, deine Antworten bleiben stehen.'


async def _anders(hass, s):
    """-> True: inzwischen gilt etwas anderes. None: das laesst sich gerade nicht sagen, weil die App nicht antwortet (sie startet nach jedem Uebernehmen neu)."""
    if s.heute is None or s.flow is None or s.flow.cur_step.get('step_id') in SCHRANKE:   # davor hat dieser Weg selbst gespeichert
        return False
    h = await _heute(hass)
    if h[1] != s.heute[1]:
        return True
    if s.heute[0] is None:   # beim Oeffnen unbekannt: nichts zu vergleichen
        return False
    return None if h[0] is None else h[0] != s.heute[0]


async def beginnen(hass, nutzer, eintrag, art, pfad, teil=None, merken=True, von_vorn=False):
    """-> (Sitzung, Seite). art: opt = Konfigurieren, neu = Geraet hinzufuegen, haus = Neu konfigurieren (teil: nur diesen Teil). pfad: Antworten, die schon feststehen (welches Geraet, welcher Teil); sie laufen durch dieselben Schritte."""
    D = _daten(hass)
    aufraeumen(D)
    m = hass.config_entries.flow if art == 'haus' else D[art]
    if art == 'haus':
        r = await m.async_init(DOMAIN, context=dict({'source': 'reconfigure', 'entry_id': eintrag}, **({'dewo_teil': teil} if teil else {}), **({'dewo_von_vorn': True} if von_vorn else {})))
    elif art == 'neu':
        r = await m.async_init((eintrag, TYP), context={'source': 'user', 'user_id': nutzer})
    else:
        r = await m.async_init(eintrag, context={'source': 'user', 'user_id': nutzer})
    s = Sitzung(art, m, r['flow_id'], nutzer)
    if s.flow is None:
        return s, r   # schon zu Ende, mit einem Grund
    if art == 'opt' and teil:
        s.flow.nur_platz = teil.split(',')   # TEILE_V1: nur die Angaben dieses Teils
    D['offen'][s.id] = s
    s.heute = await _heute(hass) if merken and _vergleicht(art, pfad) else None
    try:
        for x in pfad:
            if r['type'] not in SEITE:
                break
            r = await m.async_configure(s.flow_id, x)
            if r.get('errors'):
                break
        if art == 'neu' and teil:
            r = await _vorlage_vor(m, s, r, teil)
    except BaseException:
        _weg(D, s)
        raise
    return s, r


async def _vorlage_vor(m, s, r, vorlage):
    """BWWP_DA_V1: welches Geraet es wird, steht schon fest -> die erste Seite, auf der es noch etwas zu sagen gibt. Misst schon eine Steckdose Warmwasser, fragt die Wahl davor weiter."""
    from . import geraet_flow as _gf
    f = s.flow
    if r.get('step_id') == 'geraet_wahl' and not any(w in _gf._glatt(x['name']) for x in f._da for w in ('warmwasser', 'brauchwasser', 'boiler', 'bwwp', 'hot water')):   # noqa: SLF001
        r = await m.async_configure(s.flow_id, {_gf.WAHL_FRAGE: _gf.WAHL_NEU})
    if r.get('step_id') == 'user':
        k = next((x['k'] for x in f._felder('user') if any(o[0] == vorlage for o in x.get('optionen') or ())), None)   # noqa: SLF001
        if k is not None:
            r = await m.async_configure(s.flow_id, {k: vorlage})
    return r


async def weiter(hass, s, werte):
    """-> (Seite, Grund): Grund, wenn die App etwas abgelehnt hat und die Seite von eben wieder da steht."""
    flow = s.flow
    if flow is None:
        raise UnknownFlow
    seite, stand = flow.cur_step, stand_merken(flow)
    r = await s.verwalter.async_configure(s.flow_id, werte)
    if r['type'] is FlowResultType.CREATE_ENTRY and getattr(flow, 'handys', None) is not None:
        r = dict(r, handys=flow.handys)   # danach gibt es den Flow nicht mehr
    if r['type'] is FlowResultType.CREATE_ENTRY and getattr(flow, 'gespeichert', None):
        r = dict(r, gespeichert=flow.gespeichert)
    if r['type'] is FlowResultType.ABORT and r.get('reason') in ABGELEHNT and seite['step_id'] not in NACH_SCHREIBEN:
        # der Verwalter hat den Flow beendet: derselbe Flow, mit dem Stand von eben, geht wieder an seinen Platz
        stand_legen(flow, stand, seite)
        s.verwalter._async_add_flow_progress(flow)   # noqa: SLF001
        return seite, r
    if r['type'] in SEITE and r['step_id'] in SCHRANKE or r['type'] is FlowResultType.SHOW_PROGRESS:
        s.vorher.clear()
    elif neue_seite(seite, r):
        s.vorher.append((stand, seite))
    return r, None


def zurueck(s):
    flow = s.flow
    if flow is None:
        raise UnknownFlow
    if s.vorher:
        stand, seite = s.vorher.pop()
        stand_legen(flow, stand, dict(seite, errors={}) if seite.get('errors') else seite)   # was damals falsch war, ist beim Zurueckkommen nicht mehr falsch
    return flow.cur_step


async def lesen(s):
    """die Seite von jetzt; nach dem Warten (Schalt-Test) die naechste. Die Frage vor dem Schalt-Test nennt die Zeit, ab der er geht: Sie wird neu gestellt (TEST_WARTET_V1)."""
    if s.flow is None:
        raise UnknownFlow
    r = s.flow.cur_step
    if r['type'] is FlowResultType.SHOW_PROGRESS_DONE or r['type'] is FlowResultType.FORM and r.get('step_id') == 'stellweg_test':
        r = await s.verwalter.async_configure(s.flow_id)
    return r


# ---------------------------------------------------------------- was die Seite zu sehen bekommt
JE_AUTO = {'autos_soc': '_soc', 'fahrtag': '_ftg'}   # Schritt -> wo der Ablauf die Autos fuehrt


def _fuellen(t, ph):
    for k, v in (ph or {}).items():
        t = t.replace('{%s}' % k, str(v))
    return t


STAB_BEIDE = 'Heizstab oder Elektroboiler'   # so heisst der Platz im Katalog


def stab_name(antworten):
    """-> wie der Teil in diesem Haus heisst (Heizstab, Elektroboiler), oder None, wenn beides oder nichts gesagt ist."""
    from . import kern as _kern
    try:
        if not _kern.hb_da(antworten):
            return None
        a = _kern.hb_standort(antworten)[0]
        stab, eb = bool({'puffer', 'boiler', 'wo'} & set(a.get('stab') or ())), 'eboiler' in (a.get('warmwasser') or ())
    except Exception:   # noqa: BLE001 -- dann bleibt der Name des Katalogs
        return None
    return 'Heizstab' if stab and not eb else 'Elektroboiler' if eb and not stab else None


def stab_setzen(x, name, nur=('titel', 'text', 'hilfe', 'label', 'abgelehnt', 'fehler', 'name', 'satz'), hier=False):
    if isinstance(x, dict):
        return {k: stab_setzen(v, name, nur, k in nur or hier and k != 'value') for k, v in x.items()}
    if isinstance(x, list):
        return [stab_setzen(v, name, nur, hier) for v in x]
    return x.replace(STAB_BEIDE, name) if hier and isinstance(x, str) else x


OHNE_PV = (   # in einem Haus ohne eigenen Strom faellt weg, was nur mit PV oder Akku etwas sagt
    (', egal ob der Strom aus dem Netz oder von der eigenen PV kommt', ''),
    (', -2500 W, wenn du einspeist', ''),
    ('sieht die App den \u00dcberschuss nicht. Sie plant nach der Prognose; Ger\u00e4te, die nach \u00dcberschuss schalten, bleiben aus.', 'kennt die App deinen Verbrauch von jetzt nicht.'),
    ('auf die sonnigsten Stunden', 'auf die g\u00fcnstigsten Stunden'),
)


def ohne_pv_setzen(x, nur=('titel', 'text', 'hilfe', 'label', 'name', 'satz'), hier=False):
    if isinstance(x, dict):
        return {k: ohne_pv_setzen(v, nur, k in nur or hier and k != 'value') for k, v in x.items()}
    if isinstance(x, list):
        return [ohne_pv_setzen(v, nur, hier) for v in x]
    if hier and isinstance(x, str):
        for a, b in OHNE_PV:
            x = x.replace(a, b)
    return x


async def seite_json(hass, s, r, sprache, abgelehnt=None):
    aus = await _seite_json(hass, s, r, sprache, abgelehnt)
    antw = getattr(s.flow, '_antw', None)
    from .geraet_flow import ohne_pv
    o = ohne_pv(antw)
    if _daten(hass).get('ohne_pv') if o is None else o:
        aus = ohne_pv_setzen(aus, ('titel', 'text', 'hilfe', 'label', 'fehler', 'abgelehnt'))
    n = stab_name(antw) if antw else _daten(hass).get('stab')   # die Geraeteseiten kennen die Antworten nicht, die Uebersicht hat sie gelesen
    return stab_setzen(aus, n, ('titel', 'text', 'hilfe', 'label', 'abgelehnt', 'fehler')) if n else aus   # name bleibt: das ist die Kennung des Felds


def preis_kurve(Z, eid):
    """PREIS_BILD_V1 (25.12.2026, zweiter Standort: "die gefundene Preiskurve gleich zeigen"), rein: die Preise einer Entity, wie die App sie liest -> {'heute': [ct, ...], 'morgen': [...]}
    je Viertelstunde, None ohne Preise fuer heute."""
    from .basis import preis_quelle as _pq
    from homeassistant.util import dt as dt_util
    z = Z.get(eid)
    if not isinstance(z, dict):
        return None
    try:
        a = z['attributes'] if _pq.intervalle(z, dt_util.get_default_time_zone()).get('form') == 'tibber' else _pq.aus_zustand(z, dt_util.now(), dt_util.get_default_time_zone())['attributes']
        K = [[round(float(x['ct']), 2) for x in a.get(k) or [] if isinstance(x, dict) and isinstance(x.get('ct'), (int, float))] for k in ('heute_viertel', 'morgen_viertel')]
    except Exception:   # noqa: BLE001 -- ein Bild weniger, nie eine Einrichtung weniger
        return None
    return {'heute': K[0], 'morgen': K[1]} if K[0] else None


def _kurven_dazu(flow, F):
    """PREIS_BILD_V1: am Feld "Strompreis: heute und morgen" je Vorschlag die Kurve (None = dieser Sensor traegt keine Preise fuer heute)."""
    from . import kern as _kern
    an = getattr(flow, '_an', None) or {}
    Z, KAT = getattr(flow, '_Z', None) or an.get('Z'), getattr(flow, '_KAT', None) or an.get('KAT')
    if not Z or not KAT:
        return
    n = _kern.anzeige(KAT, _kern.PREIS_ROLLE)
    for f in F:
        if not (str(f.get('titel')).startswith(n) or f['name'] == 'wert' and getattr(flow, '_an_rolle', None) == _kern.PREIS_ROLLE):
            continue
        O = [o['value'] if isinstance(o, dict) else o for o in ((f.get('selector') or {}).get('select') or {}).get('options') or []]
        O = [(f.get('description') or {}).get('suggested_value')] + O[:12] + [c['entity'] for c in _kern.preis_kandidaten(Z)]
        f['kurven'] = {x: preis_kurve(Z, x) for x in dict.fromkeys(O) if isinstance(x, str) and x in Z and x != _kern.BOERSE_EID}


def _preisbild_dazu(flow):
    """PREIS_BILD_V1: neben "Deinen Strompreis holt die App von ..." die Kurve dazu. Nicht beim Boersenpreis mit Aufschlag: dort zeigte sie einen anderen Preis als den, mit dem die App rechnet."""
    from . import kern as _kern
    eid = (getattr(flow, '_wahl', None) or {}).get(_kern.PREIS_ROLLE)
    return preis_kurve(flow._Z, eid) if eid and getattr(flow, '_preis', None) is None and flow._preis_woher() else None   # noqa: SLF001


LISTE_AB = 40   # LISTE_EINMAL_V1: ab so vielen Eintraegen lohnt die Tafel


def listen_einmal(aus):
    """LISTE_EINMAL_V1 (28.12.2026): die Felder einer Seite boten je die ganze Liste der Sensoren an, dieselben Texte bis zu zehnmal, zusammen fast 2 MB. -> dieselbe Seite, jeder Eintrag
    einmal in aus['tafel'] und an den Feldern nur seine Nummer (selector.select.nummern statt options). Die Seite setzt sie wieder ein (einrichten.js entfalten). Rein, aus bleibt."""
    T, N = [], {}

    def feld(f):
        if isinstance(f.get('schema'), list):
            return dict(f, schema=[feld(x) for x in f['schema']])
        s = (f.get('selector') or {}).get('select') if isinstance(f.get('selector'), dict) else None
        O = s.get('options') if isinstance(s, dict) else None
        if not isinstance(O, list) or len(O) < LISTE_AB or not all(isinstance(o, dict) and set(o) == {'value', 'label'} for o in O):
            return f
        L = []
        for o in O:
            k = (o['value'], o['label'])
            if k not in N:
                N[k] = len(T)
                T.append(list(k))
            L.append(N[k])
        return dict(f, selector=dict(f['selector'], select=dict({k: v for k, v in s.items() if k != 'options'}, nummern=L)))
    if not isinstance(aus.get('felder'), list):
        return aus
    F = [feld(f) for f in aus['felder']]
    return dict(aus, felder=F, tafel=T) if T else aus


async def _seite_json(hass, s, r, sprache, abgelehnt=None):
    """eine Seite mit fertigen Texten. Texte kommen aus denselben Uebersetzungen wie im Dialog."""
    from . import kern as _kern
    kat = {'neu': 'config_subentries', 'haus': 'config'}.get(s.art, 'options')
    T = await async_get_translations(hass, sprache, kat, [DOMAIN])
    vor = 'component.%s.%s.' % (DOMAIN, kat) + (TYP + '.' if s.art == 'neu' else '')
    ph = r.get('description_placeholders')
    sid = r.get('step_id')

    def text(*wege):
        t = next((T[vor + w] for w in wege if vor + w in T), '')
        return _fuellen(t, ph)
    art = r['type'].value
    aus = {'sitzung': s.id, 'art': art, 'schritt': sid, 'zurueck': bool(s.vorher), 'tiefe': len(s.vorher), 'titel': text('step.%s.title' % sid), 'text': text('step.%s.description' % sid)}
    if sid == 'test_ergebnis' and getattr(s.flow, 'laeuft_schon', False):   # WEG_FERTIG_V1: Test bestanden, die Automatik ist an
        aus['laeuft'] = True
    if sid == 'kachel':   # EIGENE_KACHEL_V1: um welche Kachel es geht; die Seite merkt sich Eingaben je Kachel
        aus['fuer'] = getattr(s.flow, '_fuer', '') or 'neu'
    if sid in JE_AUTO and art == 'form':   # JE_AUTO_V1: jedes Auto hat dieselbe Seite; ohne das stand die Auswahl des einen beim naechsten
        S = getattr(s.flow, JE_AUTO[sid], None) or {}
        aus['fuer'] = str(S['autos'][S['nr']]['id'])
        aus['noch'] = S['nr'] + 1 < len(S['autos'])   # gespeichert wird erst nach dem letzten
    if r['type'] in SEITE and hasattr(s.flow, 'fortschritt'):   # FORTSCHRITT_V1
        try:
            aus['seite'] = s.flow.fortschritt(sid, [x[1].get('step_id') for x in s.vorher])
        except Exception:   # noqa: BLE001 -- eine Zahl weniger, nie eine Einrichtung weniger
            LOGGER.exception('Einrichtungsseite: Fortschritt nicht zu zaehlen')
    if r.get('step_id') == 'abschluss' and hasattr(s.flow, 'verbundene'):
        L = s.flow.verbundene()
        if L:
            aus['text'] = aus['text'].replace('Werte aus Home Assistant.', 'Werte aus Home Assistant, sie stehen unter \u201eEinzelheiten\u201c.', 1) + '\n\n**Verbunden sind:**\n\n' + '\n'.join(L)
    if abgelehnt is not None:
        aus['abgelehnt'] = _fuellen(T.get(vor + 'abort.%s' % abgelehnt.get('reason')) or '{grund}', abgelehnt.get('description_placeholders'))
    if r['type'] is FlowResultType.FORM:
        F = _BaseFlowManagerView(s.verwalter)._prepare_result_json(r)['data_schema']   # noqa: SLF001 -- dieselbe Form, die der Dialog bekommt

        def benennen(L, weg):
            for f in L:
                n = f['name']
                if f.get('type') == 'expandable':   # ein Abschnitt zum Aufklappen
                    w = weg + 'sections.%s.' % n
                    f['titel'], f['hilfe'] = text(w + 'name') or n, text(w + 'description')
                    benennen(f['schema'], w)
                    continue
                f['titel'] = text(weg + 'data.%s' % n) or n
                f['hilfe'] = text(weg + 'data_description.%s' % n) or (f.get('description') or {}).get('hilfe') or ''
        benennen(F, 'step.%s.' % sid)
        for f in F:   # PFLICHT_ZUERST_V1: Zahlen, ohne die der Plan nur raet, tragen dieselbe Marke wie Pflicht-Messwerte
            if f['name'] in (getattr(s.flow, '_an_pflicht', None) or ()) or s.art == 'haus' and (sid in ALLES_PFLICHT or sid == 'haus' and f['name'] in (getattr(s.flow, '_hb_muss', None) or ())):
                f['pflicht'] = True
            if f['name'] in (getattr(s.flow, '_wichtig', None) or ()) or f['name'] in (getattr(s.flow, '_an_wichtig', None) or ()):   # PFLICHT_EHRLICH_V1: "Pflicht" steht nur, wo es ohne Antwort nicht weitergeht
                f['wichtig'] = True
            if sid != 'regeln' and f['name'].startswith(tuple(w_[0] for w_ in _kern.ANGABEN_WAHL.values())):   # FELD_LEER_V1: eine Auswahl, die auch ohne Antwort weitergeht -- die Seite zeigt den Weg zurueck auf "nichts gewaehlt"
                f['leerbar'] = True
            if f['name'] in (getattr(s.flow, '_an_angenommen', None) or ()):   # ANGABE_FEHLT_V1: am Feld, nicht nur unter "Mehr dazu"
                f['angenommen'] = True
            if sid == 'anlage_entity' and f['name'] in (getattr(s.flow, 'frei', None) or ()):   # PV_KLAR_V1: was leer bleiben darf, sagt es am Feld
                f['frei'] = True
            if f['name'] in (getattr(s.flow, 'summe', None) or ()):
                f['summe'] = True
        aus['felder'] = F
        try:
            _kurven_dazu(s.flow, F)
            if sid == 'tarif':
                aus['preisbild'] = _preisbild_dazu(s.flow)
        except Exception:   # noqa: BLE001 -- ein Bild weniger, nie eine Seite weniger
            LOGGER.exception("Einrichtung: Preiskurve nicht gezeichnet")
        if getattr(s.flow, '_evcc_z', None):   # EVCC_DIREKT_V1: in Home Assistant gibt es diese Werte erst nach dem Uebernehmen
            aus['dazu'] = {e: {k: v for k, v in z.items() if k in ('entity_id', 'state', 'attributes')} for e, z in s.flow._evcc_z.items()}   # noqa: SLF001
        gr = getattr(s.flow, 'grenzen', None) or {}
        t_ = getattr(s.flow, 'titel', None)
        if sid == 'ziel' and t_:   # ELEKTROHEIZUNG_V1
            aus['titel'], aus['text'] = t_
        if sid == 'uebernehmen':
            aus['plan'] = getattr(s.flow, 'plan', None)   # UEBERNOMMEN_V1: was sich aendert und was dabei geschieht, fuer die Karten
        if sid == 'satz':
            aus['kurz'] = getattr(s.flow, 'kurz', None) or []
            aus['heizt'] = _satz.ist_elektroheizung(getattr(s.flow, '_g', None))   # ELEKTROHEIZUNG_V1
        aus['regeln'] = bool(getattr(s.flow, 'regeln', False))   # FRIST_REGEL_V1: nimmt das Feld mehrere Zeiten?
        aus['gleich_ok'] = sid == 'anlage_entity' and bool(getattr(s.flow, 'gleich_ok', False))   # PV_KLAR_V1
        aus['still'] = list(getattr(s.flow, 'still', None) or [])   # STILL_V1: belegt und f\u00fcr diese Wahl ohne Wirkung -- die Seite zeigt es nicht
        for f in F:
            if f['name'] in gr:
                f['grenzen'] = gr[f['name']]
        aus['fehler'] = {k: text('error.%s' % v) or v for k, v in (r.get('errors') or {}).items()}
    elif r['type'] is FlowResultType.MENU:
        O = r['menu_options']
        aus['wahl'] = [{'id': o, 'text': (O[o] if isinstance(O, dict) else '') or text('step.%s.menu_options.%s' % (sid, o)) or o} for o in O]
    elif r['type'] is FlowResultType.SHOW_PROGRESS:
        aus['text'] = text('progress.%s' % r.get('progress_action')) or aus['text']
    elif r['type'] is FlowResultType.ABORT:
        aus.update(grund=r.get('reason'), titel='', text=text('abort.%s' % r.get('reason')) or r.get('reason'), ende=True, name=(ph or {}).get('name'))
        if isinstance((ph or {}).get('werte'), str):   # PV_KLAR_V1
            aus['werte'] = [x for x in ph['werte'].split(',') if x]
            aus['tag_aus'] = tag_aus(hass, aus['werte'])
        aus['dazu'] = (ph or {}).get('dazu') or ''   # HELFER_SAGEN_V1: auch ohne werte
    elif r['type'] is FlowResultType.CREATE_ENTRY:
        h = r.get('handys')   # ohne H\u00e4kchen gespeichert: sagen, was das heisst
        aus.update(ende=True, titel='', text=r.get('gespeichert') or 'Gespeichert.' if h is None else 'Gespeichert. Nachrichten gehen an: %s.' % _handys(h) if h else 'Gespeichert, ohne Handy. Nachrichten der App stehen dann nur in Home Assistant.')
    return aus


# ---------------------------------------------------------------- die Uebersicht: das Haus, die Geraete, alles andere
UEBER_MENUE = ('init', 'anlage')          # aus diesen Menues kommt "Allgemein": ein neuer Punkt dort steht von selbst auch hier
EIGENE_STELLE = ('geraete', 'anlage', 'anlage_wert')   # stehen als eigene Abschnitte da


def _gelernt(L):
    """GET lernen -> {Geraetename: {'kwh', 'laeufe'}}; ohne die Auskunft leer."""
    for k in (L.get('karten') or []) if isinstance(L, dict) else []:
        if isinstance(k, dict) and k.get('id') == 'geraete':
            return {g['name']: g for g in k.get('geraete') or [] if isinstance(g, dict) and isinstance(g.get('name'), str)}
    return {}


REIHE = ('pv', 'hausakku', 'zusatzakku', 'pv_zusatzakku', 'netz', 'auto', 'waermepumpe', 'haus', 'puffer', 'warmwasser')   # was man zuerst sucht, steht oben; der Rest nach Namen


def _preis(Z, eid):
    """der Strompreis mit vier Stellen: auf zwei gerundet bliebe von 30,6 ct nur 0,3 EUR. Rein."""
    from . import config_flow as _cf
    z = Z.get(eid) or {}
    try:
        return ('%.4f %s' % (float(z.get('state')), (z.get('attributes') or {})['unit_of_measurement'])).replace('.', ',')
    except (KeyError, TypeError, ValueError):
        return str(_cf._wert_jetzt(Z, eid) or '')   # noqa: SLF001


def planen_setzen(haus, name, st):
    """WARMWASSER_PLAN_V1, rein: der Weg zum Vorausplanen steht am Elektroboiler selbst -- planen: das gemessene Geraet, an das die Steuerung kommt ('' = ein neues), wenn die App es kann.
    Ist er eingerichtet, steht dort als_geraet statt "schaltet hier nichts"."""
    if name != 'Elektroboiler' or not st.get('ok'):
        return haus
    if 'elektroboiler' in (st.get('geraete_vorlagen') or ()) or any(isinstance(d, dict) and (d.get('geraet') or {}).get('vorlage') == 'elektroboiler' for d in (st.get('overlay') or {}).get('dinge_dazu') or ()):
        return [dict(h, als_geraet=True) if h['platz'] == 'heizstab' else h for h in haus]
    from . import geraet_flow as _gf
    V = _gf.ohne_pv_marke({'elektroboiler': {}}, st.get('antworten'))['elektroboiler']
    if 'wasser' not in (st.get('kann') or ()) or V.get(_gf.OHNE_PV_PREIS) == 'fest':   # ohne PV und mit festem Preis gibt es nichts zu verschieben, dort bietet der Assistent ihn auch nicht an (art_wahl)
        return haus
    x = next((x for x in st.get('geraete_da') or () if isinstance(x, dict) and x.get('platz') == 'heizstab'), {})
    return haus if x.get('app') or x.get('block') else [dict(h, planen=x.get('id') or '') if h['platz'] == 'heizstab' else h for h in haus]


def wert_text(_kern, q, w):
    """BEIM_TEIL_V1, rein: der heutige Wert einer Angabe oder Regel, wie ihr Feld ihn zeigt; None, wenn nichts eingetragen ist."""
    if w is None:
        return None
    t = next((t for x, t in q['wahl'][2] if str(x) == _kern._zahl_text(w) or x == w), None) if q.get('wahl') else None   # noqa: SLF001
    return t.split(' \u2013 ')[0] if t else ('%s %s' % (_kern._zahl_text(w), (_kern._angabe_teile(q)[1] or q.get('einheit') or '').replace('Grad C', '\u00b0C'))).strip()   # noqa: SLF001


async def beim_teil(hass, nutzer, eintrag):
    """BEIM_TEIL_V1 (01.01.2027): Ziele, Regeln und Einstellungen mit dem, was heute gilt, und dem Teil, zu dem sie gehoeren -> ([{art, name, wert, teil, gruppe}], [Frage des
    Stromvertrags]) -- dieselben Seiten, die danach aufgehen, damit hier nie etwas steht, was es dort nicht gibt. Wirft nie: ohne die Liste stehen die Punkte wie vorher fuers ganze Haus."""
    from . import kern as _kern, optionen as _op, teile as _teile
    W, F = [], []
    s = None
    try:
        s, _r = await beginnen(hass, nutzer, eintrag, 'opt', [], merken=False)
        f = s.flow
        if f is None or await f._katalog() is not None:   # noqa: SLF001
            return [], []
        for z, frage, werte, vor in f._ziele_felder()[0]:   # noqa: SLF001
            W.append({'art': 'ziel', 'name': frage, 'wert': next((t.split(' \u2013 ')[0].split(' (')[0] for w, t in werte if w == vor), None), 'teil': _teile.ZIEL_ZU.get(z, _teile.HAUS)})
        stand = _op.einst_stand(f._st)   # noqa: SLF001
        for g in _op.einst_gruppen(f._E):   # noqa: SLF001
            for fort in (False, True):
                for x in _op.einst_felder(f._E, g, fort, stand, f._weg()):   # noqa: SLF001
                    e = f._E[x['id']]   # noqa: SLF001
                    W.append({'art': 'einst', 'name': e['text'], 'wert': None if x['vor'] is None else 'Keine Grenze' if x['id'] == 'netz_max_kw' and not x['vor'] else ('%s %s' % (('%g' % x['vor']).replace('.', ','), e.get('einheit') or '')).strip(), 'teil': _teile.einst_platz(e), 'gruppe': 'einst|' + g, 'fest': not _op.einst_schreibbar(x)})
        if _op.HAUS_REGELN and (await f.async_step_regeln()).get('type') == 'form':
            G = f._rg   # noqa: SLF001
            schon = f._angaben_da(f._an['KAT'], G['antw'])   # noqa: SLF001
            W += [{'art': 'regel', 'name': q['wahl'][0] if q.get('wahl') else _kern.angabe_name(q).split(' (')[0], 'wert': wert_text(_kern, q, q['gilt']), 'teil': q['platz'], 'folge': q.get('folge') or ''} for q in G['L'] if (q['platz'], q['kennwert']) not in schon]
            W += [{'art': 'regel', 'name': z['text'], 'wert': _kern.ruhe_text(z['heute']) or 'Keine', 'teil': z['wo'][0]} for z in G['ZF']]
        if f._an is not None:   # noqa: SLF001
            F = [{'id': i, 'text': t, 'plaetze': (_teile.FRAGE_ZU[i],)} for i, t in f._teile_wahl(_kern) if i in _teile.FRAGE_ZU]   # noqa: SLF001
    except Exception:   # noqa: BLE001
        LOGGER.exception('Einrichtungsseite: Ziele und Regeln je Teil sind gerade nicht zu lesen')
    finally:
        if s is not None:
            _weg(_daten(hass), s)
    return W, F


def _bwwp_offen(st):
    """BWWP_DA_V1 (25.12.2026, zweiter Standort: "die hat er nicht wirklich drin"), rein: die Warmwasser-Waermepumpe soll die App schalten (dann ist sie ein eigenes Geraet), aber
    niemand hat dieses Geraet bisher angelegt."""
    if not any(isinstance(x, dict) and 'bwwp' in (x.get('von') or ()) for x in st.get('nur_gezeigt') or ()):
        return False
    return BWWP_VORLAGE not in (st.get('geraete_vorlagen') or ()) and not any(isinstance(d, dict) and (d.get('geraet') or {}).get('vorlage') == BWWP_VORLAGE for d in (st.get('overlay') or {}).get('dinge_dazu') or ())


WINDE = ('Nord', 'Nordost', 'Ost', 'S\u00fcdost', 'S\u00fcd', 'S\u00fcdwest', 'West', 'Nordwest')


def flaeche_kurz(z, d):
    """PV_JE_FLAECHE_V1, rein: Leistung, Neigung und Himmelsrichtung so kurz, dass sie am Handy in eine Zeile passen (z: der Zahlentext des Kerns)."""
    if not d.get('neigung_grad'):
        return '%s kWp \u00b7 flach' % z(d['kwp'])
    return '%s kWp \u00b7 %s\u00b0 \u00b7 %s' % (z(d['kwp']), z(d['neigung_grad']), WINDE[round((d.get('richtung_grad') or 0) / 45) % 8])


def pv_block(_kern, KAT, KW, wahl, Z, sicht=None):
    """PV_JE_FLAECHE_V1 (26.12.2026, Nutzer: alles je Flaeche gemeinsam), rein: die Modulflaechen mit ihrem Wechselrichter, die Wechselrichter mit ihrem Messwert, und woher die Prognose kommt
    (app, evcc, der Name eines Sensors oder None = nicht gewaehlt). sicht (PV_SCHNEE_V1): der Schnee je Flaeche aus der App."""
    SF = _kern.schnee_flaechen(sicht, KW, KAT)
    D, W, q = _kern.dach_lesen(KAT, KW), _kern.wr_lesen(KAT, KW), next((w for w in ((wahl or {}).get(k) for k in _kern.DACH_PROGNOSE) if w), None)
    q = q[0] if isinstance(q, list) and q else q
    return {'flaechen': [{'id': 'f%d' % (i + 1), 'name': _kern.dach_heisst(d, i + 1), 'text': flaeche_kurz(_kern._zahl_text, d), 'wr': _kern.wr_heisst(W, d['wr']) if d.get('wr') else None, 'mess': [e for e in _kern.dach_mess(d.get('mess')) if e in (Z or {})], 'schnee': SF.get(i)} for i, d in enumerate(D)],
            'wr': [{'id': 'w%d' % n, 'name': _kern.wr_heisst(W, n), 'text': _kern.wr_text(W, D, n), 'mess': w['mess'] if w['mess'] in (Z or {}) and w.get('akku') != 1 else None} for n, w in W.items()], 'mehr': len(D) < _kern.dach_max(KAT), 'hoechstens': _kern.dach_max(KAT),
            'alle': _kern._zahl_text(KW['pv_wr_kw']) if isinstance(KW.get('pv_wr_kw'), (int, float)) and 0 < KW['pv_wr_kw'] < 1000 and not _kern.wr_genau(KAT, KW) else None,
            'quelle': {_kern.PROGNOSE_APP: 'app', _kern.PROGNOSE_EVCC: 'evcc'}.get(q) or str((((Z or {}).get(q) or {}).get('attributes') or {}).get('friendly_name') or q) if q else None}


async def _pv_heute(hass, KW):
    """PV_JE_FLAECHE_V1: was die App fuer heute aus den Flaechen rechnet (kWh) oder None. Die Uebersicht wartet hoechstens 1 s darauf, dann gilt der letzte Stand. Wirft nie."""
    from homeassistant.util import dt as dt_util
    from . import config_flow as _cf
    D, k = _daten(hass), repr(sorted((n, w) for n, w in KW.items() if isinstance(w, (int, float))))
    alt = D.get('pv_heute')
    if alt and alt[0] == k and time.monotonic() - alt[1] < (900 if alt[2] is not None else 30):
        return alt[2]

    async def fragen():
        T = (await _cf._prognose_holen(hass, KW))['tage']   # noqa: SLF001 -- wirft nie
        D['pv_heute'] = (k, time.monotonic(), T.get(dt_util.now().date().isoformat()))
    t = D.get('pv_fragt')
    if t is None or t.done():
        t = D['pv_fragt'] = hass.async_create_background_task(fragen(), 'energiesteuerung pv_heute')
    await asyncio.wait({t}, timeout=1)
    a = D.get('pv_heute')
    return a[2] if a and a[0] == k else None


def tag_aus(hass, L):
    """HELFER_SAGEN_V1: {Entity: {'name', 'satz', 'tag'}}, wo ein Helfer dieser Einrichtung den Wert bildet: wonach er heisst (was der Mensch gewaehlt hat) und was der Helfer tut."""
    from . import helfer as _helfer
    G = _helfer.grundlagen(hass) if L else {}
    return {x: {'name': ' und '.join(_helfer.name(hass, y) for y in G[x]['aus']), 'satz': _helfer.satz(hass, G[x]), 'tag': G[x]['art'] == 'tag', 'aus': G[x]['aus']} for x in L if x in G}


async def _standort(hass):
    """-> (KAT, S, st, f): Katalog, der Standort von heute, die Auskunft der App und ein OptionenFlow, der sie kennt; None, wenn der Standort gerade nicht lesbar ist."""
    from . import optionen as _op, rekonf as _rk
    KAT = await hass.async_add_executor_job(_op.katalog_lesen) or {}
    res = await hass.async_add_executor_job(_op.anzeige_lesen, hass.config.path(*_op.ANZEIGE_DATEI))
    S = _rk.standort_aus_anzeige(res.get('anzeige'), KAT) if res.get('ok') and KAT else None
    if S is None:
        return None
    st = await _op.standort_holen(hass)
    roh_ = S['wahl']
    S = _rk.quelle_statt_norm(S, st.get('normierung') if st.get('ok') and isinstance(st.get('normierung'), dict) else None, alle=True, KAT=KAT)
    S = _op.gerade_gilt(hass, S, roh_)   # PV_KLAR_V1
    f = _op.OptionenFlow()
    f._an = {'KAT': KAT, 'S': S, 'ww_kessel': f._ww_kessel(S, st), 'pv': (st.get('kennwerte') or {}).get('pv') if st.get('ok') and isinstance(st.get('kennwerte'), dict) else None}   # noqa: SLF001 -- dieselbe Liste wie "Sensor austauschen"
    return KAT, S, st, f


def _angaben_heute(hass, KAT, S, st, f, Z):
    """TEILE_V1: dieselben Fragen wie "Angaben zum Haus" -> (Antworten, [Frage]); der Jahresverbrauch der Heizung hat seine eigene Seite und ist dabei (kern.VERBRAUCH)."""
    from . import config_flow as _cf, kern as _kern
    KW = st['kennwerte']
    antw = f._antworten_jetzt(S, KW, st)   # noqa: SLF001
    fe_ = _kern.fehlt_fest(KAT, Z)   # genau wie die Seite, die danach fragt: sonst hiesse es "Angabe fehlt", und dort steht kein Feld dafuer
    return antw, [q for q in _kern.angaben(KAT, antw, S['wahl'], fe_, Z) if q['platz'] in S['plaetze'] and not ((q['platz'], q['kennwert']) in _kern.ANGABEN_NUR_DE and _cf.mwst_vor(hass) is None)
                  and not (q['kennwert'] == 'pv_wr_kw' and _kern.wr_genau(KAT, KW.get('pv')))]   # PV_WR_V1


async def angaben_fehlen(hass):
    """WOZU_V1 (31.12.2026): welche Angaben dem Plan heute fehlen, fuer "Was dem Plan fehlt" (gesicht.py ws_lernen) -> Liste oder None (nicht zu sagen). Dieselbe Liste, nach der die
    Einrichtung fragt. Wirft nie."""
    from . import config_flow as _cf, kern as _kern, optionen as _op
    try:
        r = await _standort(hass)
        if r is None or not r[2].get('ok') or not isinstance(r[2].get('kennwerte'), dict):
            return None
        KAT, S, st, f = r
        KW = st['kennwerte']
        return _kern.angaben_fehlen(KAT, _angaben_heute(hass, KAT, S, st, f, _cf.zustaende(hass))[1], KW, _op.annahmen_offen(st, KW), S['wahl'], S['plaetze'], 'puffer.inhalt_kwh' not in (st.get('ohne_vorlage') or ()))
    except Exception:   # noqa: BLE001 -- ohne die Liste steht dort nur, was die App selbst nennt
        LOGGER.info('Was dem Plan fehlt: die Angaben sind gerade nicht zu lesen', exc_info=True)
        return None


async def _haus(hass, dazu=None):
    """-> [{'platz', 'name', 'werte': [{'rolle', 'name', 'sensor', 'wert'}]}]: jeder Messwert, den man tauschen kann, mit seinem Wert jetzt. dazu (dict) bekommt die Angaben je Teil (TEILE_V1)."""
    from . import config_flow as _cf, kern as _kern, optionen as _op, teile as _teile
    r = await _standort(hass)
    if r is None:
        return []
    KAT, S, st, f = r
    R, teil = f._an_rollen()       # noqa: SLF001
    Z, H = _cf.zustaende(hass), {}
    for k in R:
        if k.startswith('geraet.'):   # die stehen unter Geraete
            continue
        w = S['wahl'].get(k)
        L = [x for x in (w if isinstance(w, list) else [w]) if x]
        p = KAT['eintraege'][k]['platz']
        H.setdefault(p, {'platz': p, 'name': teil(k), 'werte': []})['werte'].append({
            'rolle': k, 'name': _kern.anzeige(KAT, k), 'ids': L, 'sensor': ', '.join(str(((Z.get(x) or {}).get('attributes') or {}).get('friendly_name') or x) for x in L),
            **({'kurve': preis_kurve(Z, L[0])} if k == _kern.PREIS_ROLLE and L else {}),
            'tag_aus': tag_aus(hass, L),   # HELFER_SAGEN_V1
            **({'gesamt': [x for x, _l in _cf.zaehler_fragen(KAT, Z, k, L, L)]} if (KAT['eintraege'][k].get('hilfe') or {}).get('art') == 'zaehler_tag' else {}),   # PV_KLAR_V1
            'wert': ', '.join(_preis(Z, x) if k == 'preis.jetzt_eur_kwh' else str(_cf._wert_jetzt(Z, x) or '') for x in L[:3]), 'da': bool(L)})
    for p, k in _teile.ABGABE.items():   # ZUSATZAKKU_FRAGT_V1: gibt dieser Speicher ab, ohne dass es jemand misst? Dann sieht die App keinen echten PV-Ueberschuss (treiber_geraet.py akku_rollen)
        if p in H and not S['wahl'].get(k) and not (isinstance(st.get('normierung'), dict) and st['normierung'].get(k)):
            H[p]['abgabe_fehlt'] = _kern.anzeige(KAT, k)
    if dazu is not None and st.get('ok') and isinstance(st.get('kennwerte'), dict):   # TEILE_V1: dieselben Fragen wie "Angaben zum Haus"
        KW = st['kennwerte']
        antw, Q_ = _angaben_heute(hass, KAT, S, st, f, Z)
        off_ = _op.annahmen_offen(st, KW)
        if 'waermepumpe' in H:
            H['waermepumpe']['hebt_nicht'] = _teile.hebt_nicht(KW, S['wahl'], S['plaetze'])   # HEBT_NICHT_V1
        for q in Q_:
            if not (_kern.VERBRAUCH_FRAGE and (q['platz'], q['kennwert']) == _kern.VERBRAUCH):
                da_ = (KW.get(q['platz']) or {}).get(q['kennwert']) is not None
                w_, k_ = (KW.get(q['platz']) or {}).get(q['kennwert']), '%s.%s' % (q['platz'], q['kennwert'])
                a_ = {'name': q['wahl'][0] if q.get('wahl') else _kern.angabe_name(q).split(' (')[0], 'wert': wert_text(_kern, q, _kern.angabe_heute(q['platz'], q['kennwert'], w_)) or ('keine Grenze' if da_ else None), 'folge': q.get('folge') or ''}   # BEIM_TEIL_V1
                dazu.setdefault(q['platz'], []).append(a_)
                # ANGABE_FEHLT_V1: was die App nur annimmt, sagt der Teil; den Verbrauch misst sie nach ein paar Tagen selbst
                if q['platz'] in H and k_ != 'netz.jahresverbrauch_kwh' and k_ in off_ and da_:
                    H[q['platz']].setdefault('offen', []).append(_kern.angabe_wert(KAT, q['platz'], q['kennwert'], off_[k_])); a_['fehlt'] = 'offen'
                elif q['platz'] in H and not da_ and k_ == 'warmwasser.volumen_l':
                    H[q['platz']].setdefault('leer', []).append('Gr\u00f6\u00dfe des Speichers, die App nimmt %d Liter an' % _kern.ww_liter(KW)); a_['fehlt'] = 'leer'
                elif q['platz'] in H and not da_ and k_ != 'netz.jahresverbrauch_kwh' and _kern.angabe_pflicht(q, antw, S['wahl']):
                    H[q['platz']].setdefault('leer', []).append(q['wahl'][0].rstrip('?') if q.get('wahl') else q['text']); a_['fehlt'] = 'leer'
    if 'pv' in H and _op.OptionenFlow._pv_da(st):   # noqa: SLF001 -- PV_JE_FLAECHE_V1
        H['pv']['pv'] = pv_block(_kern, KAT, st['kennwerte']['pv'], S['wahl'], Z, st.get('pv_schnee'))
        H['pv']['pv']['heute'] = await _pv_heute(hass, st['kennwerte']['pv']) if H['pv']['pv']['quelle'] == 'app' else None
    from .basis import hausbild as _hb
    for x in st.get('nur_gezeigt') or () if st.get('ok') else ():   # Pelletkessel, Solarthermie ...: ohne Messwert, aber angegeben -- sie fehlen sonst, als waeren sie verlorengegangen
        if isinstance(x, dict) and x.get('id') == 'andere' and 'heizkessel' in H:   # KESSEL_V1: derselbe Kessel, jetzt mit Messwerten -- eine Zeile
            T = [t for t in _hb.heutig(str(x.get('name') or '')).split(' + ') if t]
            K_ = ' + '.join(t for t in T if t != 'Strom direkt')
            H['heizkessel'].update({'name': K_} if K_ else {}, grund=_hb.heutig(x.get('grund')))
            if 'Strom direkt' not in T:
                continue
            x = dict(x, name='Strom direkt')
        if isinstance(x, dict) and x.get('id') not in H and x.get('id') not in ('haus', 'dusche') and x.get('name'):
            H[x['id']] = {'platz': x['id'], 'name': _hb.heutig(x['name']), 'werte': [], 'grund': _hb.heutig(x.get('grund'))}
    for sw_, p_ in _op.GRIFF_PLATZ.items():   # GRIFF_BESTAND_V1
        if p_ in H and (t_ := _op.griff_passt_nicht(hass, st, sw_)):
            H[p_]['passt_nicht'] = t_
    if st.get('ok') and _bwwp_offen(st):
        H['bwwp'] = {'platz': 'bwwp', 'name': 'Warmwasser-W\u00e4rmepumpe', 'werte': [], 'einrichten': BWWP_VORLAGE}
    return sorted(H.values(), key=lambda h: (REIHE.index(h['platz']) if h['platz'] in REIHE else len(REIHE), h['name'].lower()))


def _schaltet(zustand):
    """NUR_ZEIGEN_V1: was die App schaltet, sobald sie stellen darf (Zustand schutz.schaltet [{name, wort}]) -> [Wort]; None = sie weiss es nicht genau. Rein."""
    L = ((zustand or {}).get('schutz') or {}).get('schaltet')
    return list(dict.fromkeys(str(x['wort']) for x in L if isinstance(x, dict) and x.get('wort'))) if isinstance(L, list) else None


def angehalten(zustand):
    """ANGEHALTEN_V1: was jemand auf "Strom + Waerme" angehalten hat -> {Stellweg}. "Nur zeigen" gehoert nicht dazu, dafuer hat die Seite ihren eigenen Schritt. Rein."""
    s = (zustand or {}).get('schutz') or {}
    L = s.get('haelt_an') if s.get('not_aus') is not None and s.get('nur_zeigen') is not True else None
    return {x.get('name') for x in L or () if isinstance(x, dict)} | ({'sg_ready'} if s.get('wp_angehalten') is not None else set())


async def _evcc_lage(hass, k, st):
    """EVCC_WEG_V1 (25.12.2026, Leser: evcc antwortete nicht, und der Teil hiess trotzdem "fertig"): was die App ueber evcc stellt und warum das gerade nicht geht ->
    None (alles gut, evcc fuehrt nichts, oder die Adresse steht in der Konfiguration der App) oder {'plaetze': [...], 'art': 'adresse' | 'stumm'}. Wirft nie."""
    from . import gesicht as _g
    P = list(dict.fromkeys(EVCC_PLATZ[sw] for sw, w in ((st.get('steller') if st.get('ok') else None) or {}).items() if w == 'evcc' and sw in EVCC_PLATZ))
    if not P or not k.last_update_success:
        return None
    try:
        zg = await _g.motor_befehl(hass, _g.PFAD_ZUGANG, {'aktion': 'zeigen', 'von': 'Einrichtung'})
        ev = ((zg.get('zugaenge') or {}).get('evcc') or {}) if zg.get('ok') else None
        if ev is None or ev.get('quelle') == 'konfig':
            return None
        if not ev.get('url'):
            return {'plaetze': P, 'art': 'adresse'}
        alt = _daten(hass).get('evcc_da')
        if alt and alt[0] != ev['url']:
            alt = None
        if not alt or time.monotonic() - alt[1] > (60 if alt[2] else 10):   # nicht bei jedem Oeffnen der Uebersicht fragen; ob es wieder geht, gleich
            async def fragen():
                try:
                    async with asyncio.timeout(EVCC_FRIST_S):
                        da = await _g.evcc_da(hass, ev['url'])
                except Exception:   # noqa: BLE001 -- keine Antwort ist auch eine
                    da = False
                _daten(hass)['evcc_da'] = (ev['url'], time.monotonic(), da)
            t = _daten(hass).get('evcc_fragt')
            if t is None or t.done():
                t = _daten(hass)['evcc_fragt'] = hass.async_create_background_task(fragen(), 'energiesteuerung evcc')
            if not alt:   # nur beim ersten Mal kurz warten, sonst gilt der letzte Stand: die Uebersicht haengt nie an evcc
                await asyncio.wait({t}, timeout=1)
                alt = _daten(hass).get('evcc_da')
                alt = alt if alt and alt[0] == ev['url'] else None
        return None if not alt or alt[2] else {'plaetze': P, 'art': 'stumm'}
    except Exception:   # noqa: BLE001 -- die Uebersicht kommt auch ohne diese Auskunft
        LOGGER.exception('Einrichtungsseite: evcc ist nicht zu beurteilen')
        return None


def behalten(angelegt, uebernommen_um):
    """BEHALTEN_SAGEN_V1 (26.12.2026, Echtfall zweites Haus: nach dem Loeschen unter Geraete & Dienste war beim Neuanlegen alles wieder da): ist der Eintrag juenger als das letzte Uebernehmen und
    hoechstens einen Tag alt? Dann kommen die Angaben noch aus der App. Rein bis auf die Uhr."""
    um = dt_util.parse_datetime(str(uebernommen_um or ''))
    if um is None or angelegt is None:
        return False
    return dt_util.as_utc(um) < angelegt and dt_util.utcnow() - angelegt < BEHALTEN


def vorrechnen(hass, s=None, sofort=False, takt=False):
    """SUCHE_MERKEN_V1, im Hintergrund: nach der Uebersicht hoechstens einmal je VOR_S; auf einem offenen Weg durchs Haus (s), wenn zu seinen Zustaenden etwas dazukam (der
    Boersenpreis, was Home Assistant gerade nicht kennt). Scheitert es, rechnet der Klick selbst und nennt den Grund. sofort: siehe bereit()."""
    from . import config_flow as _cf, preis_aktion as _pa
    D, dazu = _daten(hass), {}
    if s is None:
        if D.get('vor_lauf') is not None and not D['vor_lauf'].done():
            return
        if not sofort and time.monotonic() - D.get('vor_um', -VOR_S) < VOR_S:
            return
        if takt and time.monotonic() - D.get('vor_ende', -VOR_S) < VOR_RUHE * D.get('vor_dauer', 0.0):   # fallen auf einem Raspberry Pi staendig Sensoren aus, sucht er sonst ununterbrochen; jeder Klick vergleicht selbst
            return
        D['vor_um'], D['vor_anteil'] = time.monotonic(), 0.0
        dazu = {'melden': lambda x: D.__setitem__('vor_anteil', x), 'lange': VOR_S}

        async def was():
            Z = _cf.zustaende(hass)
            if time.monotonic() - D.get('vor_preis', (-VOR_S,))[0] >= VOR_S:   # nicht jede halbe Minute im Internet fragen
                D['vor_preis'] = (time.monotonic(), await _pa.zustand(hass, Z))
            Z.update(D['vor_preis'][1])   # wie die Seiten selbst (_anlage_laden), sonst suchten sie noch einmal
            return Z, *_cf.registry(hass)
    else:
        Z, G = getattr(s.flow, '_Z', None), getattr(s.flow, '_G', None)
        if s.art != 'haus' or not Z or G is None or s.vor == len(Z):
            return
        s.vor, flow = len(Z), s.flow

        async def was():
            return await flow.vor_zustaende(), None, None, G

    async def los():
        von = time.monotonic()
        try:
            await hass.async_add_executor_job(functools.partial(_cf.rechne_vor, *await was(), **dazu))
        except Exception as x:   # noqa: BLE001
            LOGGER.debug('Einrichtungsseite: nichts vorgerechnet (%s)', type(x).__name__)
        if s is None:
            D['vor_ende'] = time.monotonic()
            D['vor_dauer'] = D['vor_ende'] - von
    t = hass.async_create_background_task(los(), 'energiesteuerung vorrechnen')
    if s is None:
        D['vor_lauf'] = t


def bereit(hass, neu, takt=False):
    """BEREIT_V1 (28.12.2026, Nutzer: lieber einmal beim Hineingehen ein Ladebalken, danach alles fluessig). -> {fertig, anteil}. neu: nachsehen, ob die Suche noch stimmt; hat sich nichts
    geaendert, kostet das nur den Vergleich, sonst sucht sie im Hintergrund neu. Die Seite fragt beim Oeffnen und, solange sie zu sehen ist, alle halbe Minute."""
    if neu:
        vorrechnen(hass, sofort=True, takt=takt)
    D = _daten(hass)
    t = D.get('vor_lauf')
    fertig = t is None or t.done()
    return {'fertig': fertig, 'anteil': 1.0 if fertig else round(D.get('vor_anteil', 0.0), 2)}


async def uebersicht(hass, nutzer, eintrag, sprache):
    from . import config_flow as _cfl, geraet_flow as _gf, gesicht as _g, optionen as _op, programm as _prog, teile as _teile, uebernommen as _ue
    k = hass.data[DOMAIN][eintrag]
    _r, st, L = await asyncio.gather(k.async_refresh(), _op.standort_holen(hass), _g.lernen_holen(hass))
    L = _gelernt(L)

    def lies(eid):
        z = hass.states.get(eid) if isinstance(eid, str) else None
        return {'state': z.state, 'attributes': dict(z.attributes)} if z is not None else None
    steht = angehalten(k.data)
    halt = {sw for sw, p in ((await _ue.lesen(hass)).get('pause') or {}).items() if p.get('grund')}   # hier nur der gemerkte Grund: die Sperre nach einem Absturz verlangt keinen Test
    G, bloecke = [], {}
    for x in _op.geraete_liste(k.data, st if st.get('ok') else {}):
        bloecke[x['stellweg']] = x.get('block')
        sch = (x.get('block') or {}).get('schalten')
        K = (sch.get('kontakte') or [None])[0] if isinstance(sch, dict) and sch.get('art') == 'fernstart' else None
        s_ = ((((k.data or {}).get('schutz') or {}).get('stellwege') or {}).get(x['stellweg'])) or {}
        falsch = _op.griff_passt_nicht(hass, st, x['stellweg']) or None   # GRIFF_BESTAND_V1
        G.append({'passt_nicht': falsch, 'hand': not x['scharf'] and bool(s_.get('seit')) and s_.get('von') != 'Motor', 'kann': None if falsch and not x['scharf'] else _op.umschalten(k.data, x), 'fehlt': None if falsch else _op.es_fehlt(k.data, x, isinstance(K, dict) and _prog.fehlt(sch, _prog.teile(hass, K.get('entity'))), x['stellweg'] in halt),   # ES_FEHLT_V1
                  'id': x['stellweg'], 'ding': x['stellweg'][5:] if x['stellweg'].startswith('ding_') else None, 'gruppe': _teile.geraet_gruppe(x.get('block')), 'name': x['name'], 'stand': _op.geraet_label(x)[len(x['name']) + 3:], 'art': 'messen' if x.get('gemessen') else 'an' if x['scharf'] else 'rat' if _op.empfiehlt(x) else 'aus',
                  'steht': x.get('steht') is True, 'ruht': None if x.get('laedt') else _op.ruht_auf(x.get('block')), 'angehalten': x['scharf'] and x['stellweg'] in steht, 'test': x.get('test'), 'voraus_fehlt': _gf.voraus_fehlt(x.get('block')), 'gelernt': L.get(x['name']), 'satz': _gf.satz_text(x['block'], _gf.lies_angabe(x['block'], lies, st.get('kennwerte'))) if isinstance(x.get('block'), dict) else None, 'kurz': _gf.kurz(x['block'], lies, _prog.smart(hass, x['block'].get('schalten'))) if isinstance(x.get('block'), dict) else [], 'heizt': _satz.ist_elektroheizung(x.get('block')), 'sonne': _teile.nach_sonne(x.get('block'))})
    if any(g['art'] == 'aus' and g['test'] == 'bestanden' for g in G):   # EIN_ABSCHLUSS_V1: was der bestandene Test nicht pruefen konnte, bleibt sichtbar, bis das Geraet an ist
        T = (await _op.schalt_test_holen(hass)).get('tests')
        for g in G:
            e = _op.sa.eintrag(T, g['id']) if g['art'] == 'aus' and g['test'] == 'bestanden' else None
            if e is not None and _op.sa.wort(e) == 'bestanden' and _op.sa.glatt(e.get('offen')):
                g['offen'] = _op.sa.glatt(e.get('offen'))
    mehr, wartet = [], False
    for m in UEBER_MENUE:
        s, r = await beginnen(hass, nutzer, eintrag, 'opt', [] if m == 'init' else [{'next_step_id': m}], merken=False)
        j = await seite_json(hass, s, r, sprache)
        _weg(_daten(hass), s)
        if j['art'] == 'menu' and j['schritt'] == m:
            wartet = wartet or m == 'init' and bool(j['wahl']) and j['wahl'][0]['id'] == 'uebernehmen'   # vorn steht er nur, wenn der Entwurf noch wartet (optionen.py init)
            mehr += [{'pfad': ([] if m == 'init' else [{'next_step_id': m}]) + [{'next_step_id': w['id']}], 'id': w['id'], 'text': w['text']} for w in j['wahl'] if w['id'] not in EIGENE_STELLE]
    for m in mehr:   # LADEPUNKT_WAHL_V1: welche Autos und welche Ladepunkte es sind, steht schon in der Uebersicht
        if m['id'] in ('autos_soc', 'ladepunkte'):
            try:
                d = (await _g.plan_in_anfrage(hass)).get('autos') or {}
                L = [x.get('name') for x in d.get('autos') or [] if x.get('id') and x.get('kein_auto') is not True] if m['id'] == 'autos_soc' else [x.get('titel') for x in d.get('ladepunkte') or [] if x.get('aus') is not True]
                m['steht'] = ', '.join(str(x) for x in L if x) or None
            except Exception:   # noqa: BLE001 -- dann steht dort der allgemeine Satz
                pass
    e = next((m for m in mehr if m['id'] == 'einstellungen'), None)   # GLIEDERUNG_V1: jedes Thema steht selbst in der Liste, statt hinter einem zweiten "Einstellungen"
    if e is not None:
        s, r = await beginnen(hass, nutzer, eintrag, 'opt', e['pfad'], merken=False)
        j = await seite_json(hass, s, r, sprache)
        _weg(_daten(hass), s)
        W = [w for f in j.get('felder') or [] if f['name'] == _op.GRUPPE_FRAGE for w in ((f.get('selector') or {}).get('select') or {}).get('options') or []]
        i = mehr.index(e)
        mehr[i:i + 1] = [{'pfad': e['pfad'] + [{_op.GRUPPE_FRAGE: w['value']}], 'id': 'einst|' + w['value'], 'text': w['label']} for w in W]
    if _op.ES_FEHLT and any(g['art'] == 'an' for g in G) and _op.MELDER_SCHLUESSEL not in hass.config_entries.async_get_entry(eintrag).options:   # nie gefragt; wer ohne Handy gespeichert hat, wollte es so
        mehr = [dict(m, fehlt=True) if m['id'] == 'meldungen' else m for m in mehr]
    h = hass.config_entries.async_get_entry(eintrag).options.get(_op.MELDER_SCHLUESSEL)
    if isinstance(h, list):
        mehr = [dict(m, steht='An: ' + _handys(h) if h else 'Kein Handy, nur in Home Assistant') if m['id'] == 'meldungen' else m for m in mehr]
    try:
        ang = {}
        haus, fehler = await _haus(hass, ang), None
    except Exception:   # noqa: BLE001 -- die Geraete und alles andere bleiben erreichbar
        LOGGER.exception('Einrichtungsseite: das Haus ist nicht lesbar')
        haus, fehler, ang = [], 'Der Stand des Hauses ist gerade nicht lesbar.', {}
    werte, fragen = await beim_teil(hass, nutzer, eintrag) if haus else ([], [])
    schalt = []
    if haus:   # was es hier nicht gibt, steht auch nicht zur Wahl (Nutzer 22.12.2026: was nicht da ist, wird nicht gefragt)
        from . import kern as _kern
        da = {x['platz'] for x in haus}
        KAT = await hass.async_add_executor_job(_op.katalog_lesen) or {}
        aus = set() if da & {'pv', 'pv_zusatzakku'} else {'anlage_prognose'}
        stl = (await _op.standort_holen(hass)).get('steller') or {}
        schalt = [x for x in _kern.schalt_teile(KAT, da, {z.entity_id: {'state': z.state, 'attributes': dict(z.attributes)} for z in hass.states.async_all()}, stl) if x['id'] != 'sw.netzladen' or stl.get('hausakku') != 'niemand'] if KAT else []
        if KAT and not schalt:
            aus.add('anlage_schalten')
        if 'anlage_prognose' in aus and 'pv' not in da and not hass.config_entries.async_get_entry(eintrag).options.get('ohmpilot'):   # er nimmt nur Ueberschuss
            aus.add('ohmpilot')
        z = next((m for m in mehr if m['id'] == 'ziele'), None)
        if z and not da & {'pv', 'pv_zusatzakku', 'hausakku', 'zusatzakku', 'waermepumpe'}:   # ob es hier etwas einzustellen gibt, weiss die Seite selbst
            s, r = await beginnen(hass, nutzer, eintrag, 'opt', z['pfad'], merken=False)
            _weg(_daten(hass), s)
            if (await seite_json(hass, s, r, sprache))['art'] != 'form':
                aus.add('ziele')
        mehr = [m for m in mehr if m['id'] not in aus]
    neu = False
    if not haus and not fehler:   # noch nie eingerichtet, oder nur gerade nicht lesbar? Das weiss die App.
        from . import config_flow as _cf
        neu = await _cf._anlage_da(hass) is False   # noqa: SLF001
        fehler = None if neu else 'Der Stand des Hauses ist gerade nicht lesbar.'
    if not fehler and not neu and not k.last_update_success:   # APP_STUMM_V1: sonst fehlen die Geraete ohne ein Wort
        fehler = 'Die App antwortet gerade nicht, darum k\u00f6nnen hier Ger\u00e4te fehlen. Bitte in einer Minute noch einmal versuchen, sonst die App neu starten.'
    n = stab_name(st.get('antworten')) if st.get('ok') else None
    if n is None:   # ohne Antworten (Anlage von Hand entstanden) sagt es der Sensor, den der Mensch dort so genannt hat
        t = ' '.join(str((hass.states.get(e).attributes if hass.states.get(e) else {}).get('friendly_name') or '') + ' ' + e for x in haus if STAB_BEIDE in x['name'] for w in x['werte'] for e in w.get('ids') or ()).lower()
        n = 'Heizstab' if ('heizstab' in t or 'heizpatrone' in t) and 'boiler' not in t else None
    _daten(hass)['stab'] = n
    _daten(hass)['ohne_pv'] = _gf.ohne_pv(st.get('antworten')) if st.get('ok') else None
    if _daten(hass)['ohne_pv']:
        haus, G, mehr = (ohne_pv_setzen(x) for x in (haus, G, mehr))
    if n:
        haus, G, mehr = stab_setzen(haus, n, ('name',)), stab_setzen(G, n, ('name', 'text')), stab_setzen(mehr, n, ('text',))
    if n == 'Elektroboiler':   # im Hausbild heisst der Platz auch dann Heizstab
        haus = [dict(h, name=n) if h['platz'] == 'heizstab' and h['name'] == 'Heizstab' else h for h in haus]
    haus = planen_setzen(haus, n, st)
    strom = str((st.get('antworten') or {}).get('hb.strom') or '').split(',')
    if 'kabel' in strom and 'wallbox' not in strom:   # ohne Wallbox heisst der Teil, wie er ist
        haus = [dict(x, name=x['name'].replace('Auto an der Wallbox', 'Auto am Ladekabel')) for x in haus]
    wp_an = any(g['id'] == 'sg_ready' and g['art'] == 'an' for g in G)   # nur dann haelt der Plan Sonne fuer sie frei
    for g in G:
        g['was'] = _teile.was_automatik(g['id'], bloecke.get(g['id']), {x['platz'] for x in haus} - (set() if wp_an else {'waermepumpe'}))   # WAS_V1
    # TEILE_V1, UEBERNOMMEN_V1: je Teil ein Zustand; was angehalten ist und was zuletzt uebernommen wurde
    u = await _ue.lesen(hass)
    sws = ((k.data or {}).get('schutz') or {}).get('stellwege') or {}
    pause = {sw: p for sw, p in _ue.pause(u, sws).items() if (sws.get(sw) or {}).get('scharf') is not True}
    pause.update({g['id']: {'name': g['name'], 'grund': None} for g in G if g['art'] == 'aus' and g['id'] not in pause and _ue.eben(u, g['id'])})
    um = st.get('uebernommen_um') if st.get('ok') else None
    stand = dict(u.get('stand') or {}) if um and (u.get('stand') or {}).get('um') == um else {}
    plan = await _op.entwurf_plan(hass, 'Einrichtung') if wartet else None
    KAT = await hass.async_add_executor_job(_op.katalog_lesen) or {}
    nz = _op.nur_zeigen(k.data) and any(g['art'] in ('an', 'aus') for g in G)
    T, rest, ziele = _teile.zeilen(KAT, haus, G, mehr, plan, pause, nz, lambda e: (hass.states.get(e).state if hass.states.get(e) else None) not in _teile.TOT, ang, fragen + schalt, await _evcc_lage(hass, k, st), _cfl.ort_da(hass), werte)
    ohne_ = [x['teil'] for x in werte if x['art'] == 'ziel' and not any(x['teil'] == t['id'] for t in T)]   # BEIM_TEIL_V1: fuers ganze Haus nur noch die Ziele, die zu keinem Teil gehoeren
    mehr = [dict(m, teil=','.join(sorted({_teile.HAUS, *ohne_}))) if m['id'] == 'ziele' and werte else m for m in mehr]
    return {'kurz': True, 'neu': neu, 'haus': haus, 'geraete': G, 'mehr': mehr, 'wartet': wartet, 'fest': st.get('fest') is True, 'fehler': fehler, 'app': bool(k.last_update_success),
            'teile': T, 'ganz': rest, 'ziele_neu': ziele, 'plan': plan, 'startet': st.get('neustart') is True or not st.get('ok'), 'neustart': st.get('neustart') is True,
            'pause': [dict(p, id=sw) for sw, p in pause.items()], 'stand': dict(stand, um=um) if um else None,
            'ha_neustart': await _cfl.neustart_noetig(hass), 'behalten': bool(haus) and behalten(hass.config_entries.async_get_entry(eintrag).created_at, um),   # HA_NEUSTART_SAGEN_V1, BEHALTEN_SAGEN_V1
            'von_vorn': bool(haus) and st.get('fest') is not True and 'von_vorn' in (st.get('kann') or ()),   # VON_VORN_V1
            'nur_zeigen': nz, 'schaltet': _schaltet(k.data)}   # NUR_ZEIGEN_V1: wo die App nichts schalten kann, gibt es auch nichts freizugeben


# ---------------------------------------------------------------- die Seite in Home Assistant
async def seite_anlegen(hass, entry) -> None:
    """die Seite /energiesteuerung-einrichtung, nur fuer Admins und ohne Eintrag in der Seitenleiste. config_panel_domain: das Zahnrad der Integration ("Konfigurieren") fuehrt dorthin."""
    from homeassistant.components import frontend, panel_custom

    from . import app_holen as _ah, gesicht as _g
    if entry.data.get('entwurf') and entry.entry_id not in (hass.data.get(DOMAIN) or {}) and _ah.nie(hass):   # APP_HOLEN_V1: ohne App und ohne Weg zu ihr stuende dort nur "Hier fehlt die App"; der Entwurf bliebe sonst unerreichbar -> es gilt weiter das Fenster
        return
    datei = os.path.join(_g.ORDNER_JS, SEITE_DATEI)
    v = await hass.async_add_executor_job(_g._md5_8, datei) if await _g.statisch(hass) and await hass.async_add_executor_job(os.path.isfile, datei) else None   # noqa: SLF001
    _g.seite_frei(hass, SEITE_PFAD)   # SEITE_BLEIBT_V1: ab hier ohne await bis zum Anmelden
    if v is None or frontend.async_panel_exists(hass, SEITE_PFAD):
        LOGGER.error('Einrichtungsseite /%s nicht angelegt -- es gilt der Dialog', SEITE_PFAD)
        return
    await panel_custom.async_register_panel(
        hass, frontend_url_path=SEITE_PFAD, webcomponent_name=SEITE_ELEMENT, module_url='%s/%s?v=%s' % (_g.STATIC_URL, SEITE_DATEI, v),
        require_admin=True, config={'zurueck': _g.PANEL_PFAD}, config_panel_domain=DOMAIN)
    entry.async_on_unload(lambda: _g.seite_abmelden(hass, entry, SEITE_PFAD))
    knoepfe_weg(entry)


def knoepfe_weg(entry) -> None:
    """EIN_WEG_V1 (Nutzer 24.12.2026: im Fenster von Home Assistant fuehrt die Zurueck-Geste ganz hinaus): solange es die Seite gibt, bietet der Eintrag "Neu konfigurieren" und "Geraet
    hinzufuegen" nicht mehr als Fenster an; beides steht auf der Seite, zu der das Zahnrad fuehrt. Home Assistant merkt sich je Eintrag, was er anbietet, und nur diese Auskunft aendert sich:
    die Seite benutzt dieselben Schritte weiter. Ohne die Seite, oder wenn Home Assistant das Merken umbaut, stehen die Knoepfe wieder da."""
    def merken(neu, geraet):
        for name, wert in (('_supports_reconfigure', neu), ('_supported_subentry_types', geraet)):
            if hasattr(entry, name):
                object.__setattr__(entry, name, wert)
        entry.clear_state_cache()
    if EIN_WEG:
        merken(False, {})
        entry.async_on_unload(lambda: merken(None, None))


# ---------------------------------------------------------------- Kommandos
@callback
def anmelden(hass: HomeAssistant) -> None:
    """einmal je Lauf von Home Assistant (die Kommandos lassen sich nicht abmelden)."""
    if hass.data.get(SPEICHER + '_ws'):
        return
    hass.data[SPEICHER + '_ws'] = True

    def eintrag():
        return next((e.entry_id for e in hass.config_entries.async_entries(DOMAIN) if e.entry_id in (hass.data.get(DOMAIN) or {})), None)

    async def app_lage():
        """APP_HOLEN_V1: was der Einrichtung noch fehlt, bevor es losgeht (die App); None, wenn sie da ist."""
        from . import app_holen as _ah
        e = next((x for x in hass.config_entries.async_entries(DOMAIN) if x.state is ConfigEntryState.LOADED), None)
        return await _ah.seite_lage(hass, e) if e is not None else None

    async def geladen():
        """LAEDT_NEU_V1 (24.12.2026): der Eintrag. Laedt er sich gerade neu (am Ende der Einrichtung wird die Adresse von evcc gespeichert), wartet die Seite darauf; sonst stand dort nach der letzten Frage "Das hat nicht geklappt"."""
        laedt = (ConfigEntryState.UNLOAD_IN_PROGRESS, ConfigEntryState.NOT_LOADED, ConfigEntryState.SETUP_IN_PROGRESS)
        ende = time.monotonic() + LAEDT_S
        while (e := eintrag()) is None and time.monotonic() < ende and any(x.disabled_by is None and x.state in laedt for x in hass.config_entries.async_entries(DOMAIN)):
            await asyncio.sleep(0.2)
        return e

    async def antworten(connection, msg, los):
        from . import gesicht as _g
        with _g.eine_anfrage():   # EINMAL_FRAGEN_V1
            await _antworten(connection, msg, los)

    async def _antworten(connection, msg, los):
        D = _daten(hass)
        s = None
        try:
            if 'sitzung' in msg:
                aus = D['fertig'].get(msg['sitzung'])
                if aus is not None and aus[1] == connection.user.id and time.monotonic() - aus[0] <= FERTIG_S:
                    connection.send_result(msg['id'], aus[2])
                    return
                s = D['offen'].get(msg['sitzung'])
                if s is None or s.nutzer != connection.user.id or s.flow is None:
                    raise UnknownFlow
                s.um = time.monotonic()
                async with s.schloss:
                    a = await _anders(hass, s) if msg.get('heute') or s.art == 'haus' and 'werte' in msg else False
                    if a is None and 'werte' in msg:   # ohne Auskunft nichts eintragen
                        connection.send_result(msg['id'], await seite_json(hass, s, s.flow.cur_step, msg['sprache'], {'type': FlowResultType.ABORT, 'reason': 'abgelehnt', 'description_placeholders': {'grund': STUMM}}))
                        return
                    if a:   # nie still ueber etwas Neueres schreiben
                        _weg(D, s)
                        connection.send_result(msg['id'], {'art': 'weg', 'anders': True, 'text': GEAENDERT})
                        return
                    r, nein = await los(s)
            else:
                s, r = await los(None)
                nein = None
            aus = await seite_json(hass, s, r, msg['sprache'], nein)
        except UnknownFlow:
            aus = {'art': 'weg', 'text': 'Diese Seite war zu lange offen. Bitte noch einmal beginnen.'}
        except InvalidData as x:
            aus = {'art': 'ungueltig', 'fehler': {str(k): str(v) for k, v in (x.schema_errors or {}).items()}}
        if aus.get('ende') and s is not None:
            D['offen'].pop(s.id, None)
            D['fertig'][s.id] = (time.monotonic(), connection.user.id, aus)
        connection.send_result(msg['id'], listen_einmal(aus) if msg.get('kurz') else aus)
        if s is not None and s.flow is not None:
            vorrechnen(hass, s)

    spr = {vol.Optional('sprache', default='de'): str, vol.Optional('kurz', default=False): bool}   # kurz: LISTE_EINMAL_V1, die Seite versteht die Tafel

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/einrichten_beginnen', vol.Required('art'): vol.In(('opt', 'neu', 'haus')), vol.Optional('pfad', default=[]): [dict],
                                      vol.Optional('teil'): vol.All(str, vol.Length(max=60)), vol.Optional('von_vorn', default=False): bool, **spr})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_beginnen(hass, connection, msg) -> None:
        e = await geladen()
        if e is None:
            connection.send_result(msg['id'], {'art': 'weg', 'text': 'Die DEWO Energiesteuerung ist gerade nicht geladen.'})
            return
        await antworten(connection, msg, lambda _s: beginnen(hass, connection.user.id, e, msg['art'], msg['pfad'], msg.get('teil'), von_vorn=msg['von_vorn']))

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/einrichten_weiter', vol.Required('sitzung'): str, vol.Required('werte'): dict, **spr})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_weiter(hass, connection, msg) -> None:
        await antworten(connection, msg, lambda s: weiter(hass, s, msg['werte']))

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/einrichten_uebersicht', **spr})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_uebersicht(hass, connection, msg) -> None:
        from . import app_holen as _ah, gesicht as _g
        e = await geladen()
        _ah.gesehen(hass)
        a = await app_lage()
        if e is None or a is not None:
            connection.send_result(msg['id'], {'app_fehlt': a} if a is not None else {'weg': True})
            return
        with _g.eine_anfrage():
            aus = await uebersicht(hass, connection.user.id, e, msg['sprache'])
        connection.send_result(msg['id'], aus)
        vorrechnen(hass)

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/einrichten_bereit', vol.Optional('neu', default=False): bool, vol.Optional('takt', default=False): bool})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_bereit(hass, connection, msg) -> None:
        connection.send_result(msg['id'], bereit(hass, msg['neu'] and await geladen() is not None, msg['takt']))

    async def _zurueck(s):
        return zurueck(s), None

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/einrichten_zurueck', vol.Required('sitzung'): str, **spr})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_zurueck(hass, connection, msg) -> None:
        await antworten(connection, msg, _zurueck)

    async def _lesen(s):
        return await lesen(s), None

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/einrichten_lesen', vol.Required('sitzung'): str, vol.Optional('heute', default=False): bool, **spr})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_lesen(hass, connection, msg) -> None:
        await antworten(connection, msg, _lesen)

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/einrichten_ende', vol.Required('sitzung'): str})
    @websocket_api.require_admin
    @callback
    def ws_ende(hass, connection, msg) -> None:
        D = _daten(hass)
        s = D['offen'].get(msg['sitzung'])
        if s is not None and s.nutzer == connection.user.id:
            _weg(D, s)
        connection.send_result(msg['id'], {'ok': True})

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/einrichten_automatik', vol.Required('stellweg'): vol.All(str, vol.Length(max=80)), vol.Required('an'): bool})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_automatik(hass, connection, msg) -> None:
        """AUTOMATIKEN_V1: eine Automatik an oder aus -> {ok, grund}. Ob sie an darf, entscheidet die App."""
        from homeassistant.exceptions import HomeAssistantError

        from . import gesicht as _g, uebernommen as _ue
        try:
            a = await _ue.selbst(hass, _g.PFAD_SCHARF, {'stellweg': msg['stellweg'], 'scharf': msg['an'], 'von': (connection.user.name or 'Einrichtung')[:_g.VON_MAX]}, _g.schutz_befehl)
        except HomeAssistantError as x:
            a = {'ok': False, 'grund': str(x)}
        connection.send_result(msg['id'], {'ok': a.get('ok') is not False, 'grund': _ue.klar(a.get('grund'))})

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/app_neustart'})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_app_neustart(hass, connection, msg) -> None:
        """APP_NEUSTART_V1 (Nutzer 25.12.2026: ist die App gemeint oder die Integration?): ein Knopf, der es tut -> {ok}."""
        from . import optionen as _op
        e, f = await geladen(), _op.OptionenFlow()
        f.hass, f.handler = hass, e
        connection.send_result(msg['id'], {'ok': bool(e) and await f._app_neu_starten()})   # noqa: SLF001

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/einrichten_app', vol.Optional('holen', default=False): bool})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_app(hass, connection, msg) -> None:
        """APP_HOLEN_V1: {'app_fehlt': Lage | None}; mit holen: der Mensch hat "App installieren" getippt."""
        from . import app_holen as _ah
        e = next((x for x in hass.config_entries.async_entries(DOMAIN) if x.state is ConfigEntryState.LOADED), None)
        if e is not None and msg['holen']:
            _ah.los(hass, e)
        connection.send_result(msg['id'], {'app_fehlt': await _ah.seite_lage(hass, e) if e is not None else None if await geladen() is None else {'art': 'holt', 'schritt': 'warten', 'seit_s': 0}})

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/einrichten_entwurf_weg'})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_entwurf_weg(hass, connection, msg) -> None:
        """ein Entwurf, den niemand uebernehmen will, wartet nicht mehr: seine Zeit liegt danach vor jeder Uebernahme. Der Inhalt bleibt (die App braucht die Datei, um den Stand davor zurueckzuholen)."""
        from . import optionen as _op

        def weg():
            p = hass.config.path(_op.ENTWURF_ORDNER, _op.ENTWURF_DATEI)
            if os.path.isfile(p) and not os.path.islink(p):
                os.utime(p, (1, 1))
                return True
            return False
        try:
            ok = await hass.async_add_executor_job(weg)
        except OSError:
            ok = False
        connection.send_result(msg['id'], {'ok': ok})

    for w in (ws_uebersicht, ws_bereit, ws_beginnen, ws_weiter, ws_zurueck, ws_lesen, ws_ende, ws_entwurf_weg, ws_automatik, ws_app_neustart, ws_app):
        websocket_api.async_register_command(hass, w)
