# -*- coding: ascii -*-
"""helfer.py -- HELFER_V2 (20.12.2026: Tageszaehler in Wh, Netz netto; V1 19.12.2026, Thread E, Baupunkt "Einrichtung ohne Fachfragen", Befund 2 und 3 des Zweitstandorts).

Legt die Helfer, die eine Rolle braucht und die ein Standort nicht von sich aus hat, selbst an -- ueber die Konfigurationsablaeufe von Home
Assistant, also als ganz normale Helfer (Einstellungen > Geraete & Dienste > Helfer), die der Mensch sieht, umbenennen oder loeschen kann.
Keine eigene Mitternachts- oder Vorzeichen-Logik in dieser Integration: HA rechnet, wir legen nur an.

  tageszaehler(hass, quelle, name)            Gesamtzaehler (kWh/Wh, total_increasing) -> Helfer "Verbrauchszaehler" (utility_meter), Zyklus
                                              taeglich -- fuer pv.heute_kwh, wenn es nur einen Zaehler seit Inbetriebnahme gibt.
  vorzeichen_teilen(hass, quelle, name, laden_positiv)
                                              eine Leistung mit Vorzeichen (W) -> zwei Template-Sensoren, je nur der positive Teil
                                              (Laden, Entladen) -- fuer akku.lade_w und akku.entlade_w (beide positiv, Katalog).

Beide sind idempotent: steht schon ein Helfer derselben Art auf derselben Quelle, kommt seine Entity zurueck und nichts wird angelegt (ein
zweites Durchklicken der Einrichtung legt nie Doppel an). HELFER_WEG_V1 (23.12.2026): waehlt der Mensch nach einem Zurueck eine andere Quelle, geht der
eben angelegte Tageszaehler wieder (wegraeumen) -- sonst bliebe er stehen und der richtige hiesse ..._2. Ergebnis: {'entity': eid, 'neu': bool} bzw. {'laden': eid, 'entladen': eid, 'neu': bool};
scheitert der Ablauf, wirft HelferFehler mit Klartext (nie still ein halber Helfer: was angelegt war, wird wieder entfernt).
Aufrufer: der Einrichte-Dialog (Thread C), erst nach dem Ja des Menschen ("Tageszaehler anlegen?") -- nie von selbst. Schalter HELFER;
Rueckweg: sed -i 's/^HELFER = True/HELFER = False/' helfer.py (dann wirft jeder Aufruf HelferFehler "aus", der Dialog zeigt den Ausweg-Text).
"""
import re
import asyncio
import json
import time

from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er

HELFER = True   # Rueckweg: sed -i 's/^HELFER = True/HELFER = False/' helfer.py
VERSION = 'HELFER_V3'   # V3: HELFER_WEG_V1
ZAEHLER = 'utility_meter'
TEMPLATE = 'template'


WARTE_S = 10   # so lange wartet ein Aufruf, bis der neue Helfer seinen Sensor in der Registry hat (gezielt gewartet, nie auf ganz HA)
EBEN, EBEN_S = 'energiesteuerung_helfer_eben', 7200   # HELFER_WEG_V1: hass.data -> [{'quelle', 'ids', 'entity', 'um'}], was die Einrichtung eben angelegt hat; nach zwei Stunden gehoert es dem Menschen
_SPERRE = asyncio.Lock()   # ein Aufruf zur Zeit: Pruefen und Anlegen ohne Luecke (Doppelklick legt nie Doppel an)


class HelferFehler(Exception):
    pass


def _ents(hass, entry_id):
    reg = er.async_get(hass)
    return sorted(e.entity_id for e in er.async_entries_for_config_entry(reg, entry_id) if e.domain == 'sensor')


def _gleich(hass, domain, pruef):
    for e in hass.config_entries.async_entries(domain):
        o = dict(e.options or {})
        if pruef(o):
            ents = _ents(hass, e.entry_id)
            if ents:
                return ents[0]
    return None


async def _anlegen(hass, domain, schritte):
    """schritte: [eingabe, ...] in der Reihenfolge des Ablaufs; ein Menue-Schritt ist {'next_step_id': x}. -> neuer Eintrag. Jeder Fehler des
    Ablaufs (auch InvalidData, UnknownHandler, AbortFlow) kommt als HelferFehler -- der Aufrufer baut dann zurueck."""
    r = {}
    try:
        r = await hass.config_entries.flow.async_init(domain, context={'source': 'user'})
        for s in schritte:
            if r.get('type') not in (FlowResultType.FORM, FlowResultType.MENU):
                break
            r = await hass.config_entries.flow.async_configure(r['flow_id'], s)
    except Exception as x:   # noqa: BLE001
        if r.get('flow_id') and r.get('type') in (FlowResultType.FORM, FlowResultType.MENU):
            hass.config_entries.flow.async_abort(r['flow_id'])
        raise HelferFehler('%s: Helfer nicht angelegt (%s: %s)' % (domain, type(x).__name__, x)) from x
    if r.get('type') != FlowResultType.CREATE_ENTRY:
        if r.get('flow_id') and r.get('type') in (FlowResultType.FORM, FlowResultType.MENU):
            hass.config_entries.flow.async_abort(r['flow_id'])
        raise HelferFehler('%s: Helfer nicht angelegt (%s %s)' % (domain, r.get('type'), r.get('errors') or r.get('reason') or ''))
    return r['result']


async def _eintrag_entities(hass, entry, n):
    ents = _ents(hass, entry.entry_id)
    for _i in range(WARTE_S * 10):
        if len(ents) >= n:
            break
        await asyncio.sleep(0.1)
        ents = _ents(hass, entry.entry_id)
    if len(ents) != n:
        await hass.config_entries.async_remove(entry.entry_id)
        raise HelferFehler('%s: Helfer angelegt, aber %d statt %d Sensor(en) -- wieder entfernt' % (entry.domain, len(ents), n))
    return ents


def _quelle_pruefen(hass, quelle, einheiten, art):
    s = hass.states.get(quelle)
    if s is None:
        raise HelferFehler('%s: Quelle %s gibt es in Home Assistant nicht' % (art, quelle))
    if s.state in ('unavailable', 'unknown'):
        raise HelferFehler('%s: Quelle %s liefert gerade keinen Wert (%s) -- erst wenn sie laeuft' % (art, quelle, s.state))
    u = s.attributes.get('unit_of_measurement')
    if u not in einheiten:
        raise HelferFehler('%s: Quelle %s hat die Einheit %s, erwartet %s' % (art, quelle, u, ' oder '.join(einheiten)))
    return s


async def tageszaehler(hass, quelle, name, schon_taeglich=False, ohne_null=False):
    """Gesamtzaehler -> taeglicher Zaehler in kWh. Eine Quelle in Wh bekommt zuerst einen Template-Sensor in kWh (Wert / 1000), der Tageszaehler
    zaehlt dann ihn (utility_meter uebernimmt die Einheit der Quelle; pv.heute_kwh verlangt kWh). Ergebnis {'entity', 'neu'}.
    HELFER_V2 schon_taeglich=True: die Quelle ist schon ein Tageszaehler (setzt sich um Mitternacht selbst zurueck, z. B. Fronius energy_day,
    OpenDTU YieldDay), nur in Wh -- dann nur der Template-Sensor in kWh, kein utility_meter. Eine solche Quelle in kWh braucht keinen Helfer (Fehler).
    GESAMT_TAG_V1 ohne_null=True: mancher Zaehler meldet nach einem Neustart kurz 0; ohne den Template-Sensor davor zaehlte danach sein ganzer Stand als Ertrag von heute."""
    if not HELFER:
        raise HelferFehler('aus')
    async with _SPERRE:
        s = _quelle_pruefen(hass, quelle, ('Wh',) if schon_taeglich else ('kWh', 'Wh', 'MWh'), 'Tageszaehler')
        angelegt = []
        try:
            q = quelle
            if ohne_null or s.attributes.get('unit_of_measurement') != 'kWh':
                v = _vorlage_kwh(quelle, s.attributes.get('unit_of_measurement'), ohne_null)
                q = _gleich(hass, TEMPLATE, lambda o: o.get('template_type') == 'sensor' and o.get('state') == v)
                if not q:
                    e = await _anlegen(hass, TEMPLATE, [{'next_step_id': 'sensor'},
                                                        {'name': '%s kWh' % name, 'state': v, 'unit_of_measurement': 'kWh',
                                                         'device_class': 'energy', 'state_class': 'total_increasing'}])
                    angelegt.append(e.entry_id)
                    q = (await _eintrag_entities(hass, e, 1))[0]
                    if schon_taeglich:
                        _merken(hass, quelle, angelegt, q)
                        return {'entity': q, 'neu': True}
                elif schon_taeglich:
                    return {'entity': q, 'neu': False}
            alt = _gleich(hass, ZAEHLER, lambda o: o.get('source') == q and o.get('cycle') == 'daily' and not o.get('tariffs'))
            if alt:
                _merken(hass, quelle, angelegt, alt)
                return {'entity': alt, 'neu': bool(angelegt)}
            e = await _anlegen(hass, ZAEHLER, [{'name': name, 'source': q, 'cycle': 'daily', 'offset': 0, 'tariffs': [],
                                                 'net_consumption': False, 'delta_values': False, 'periodically_resetting': True,
                                                 'always_available': False}])
            angelegt.append(e.entry_id)
            eid = (await _eintrag_entities(hass, e, 1))[0]
            _merken(hass, quelle, angelegt, eid)
            return {'entity': eid, 'neu': True}
        except BaseException:
            for i in angelegt:   # nie eine halbe Kette: was dieser Aufruf angelegt hat, geht wieder
                if hass.config_entries.async_get_entry(i) is not None:
                    await hass.config_entries.async_remove(i)
            raise


_ID = r"([a-z0-9_]+\.[a-z0-9_]+)"
_MUSTER = (   # genau die Vorlagen von _vorlage_kwh, _vorlage und _vorlage_netto
    ('kwh', re.compile(r"\{%% set v = states\('%s'\) %%\}\{\{ \(v \| float(?: [*/] 1000)?\) if is_number\(v\)(?: and v \| float > 0)? else none \}\}" % _ID)),
    ('akku', re.compile(r"\{%% set v = states\('%s'\) %%\}\{\{ \(\(\[v \| float \* -?1(?:000)?, 0\] \| max\) \+ 0\) if is_number\(v\) else none \}\}" % _ID)),
    ('netz', re.compile(r"\{%% set b = states\('%s'\) %%\}\{%% set e = states\('%s'\) %%\}\{\{ \(\(b \| float - e \| float\) \+ 0\) if is_number\(b\) and is_number\(e\) else none \}\}" % (_ID, _ID))))


def name(hass, eid):
    s = hass.states.get(eid)
    return str((s.attributes if s is not None else {}).get('friendly_name') or eid).strip()


def grundlagen(hass):
    """HELFER_SAGEN_V1 (28.12.2026, Nutzer: "man sieht nicht mehr durch, warum was anderes drin steht, als man ausgewaehlt hatte"): die Helfer, die diese Einrichtung angelegt hat, auch frueher ->
    {Entity: {'art': 'tag' | 'kwh' | 'netz' | 'akku', 'aus': [gewaehlte Entities], 'helfer': [Entities]}}. Selbst angelegte Helfer des Menschen stehen nicht darin. Wirft nie."""
    try:
        R, T, aus = er.async_get(hass), {}, {}
        ent = lambda c: next((x.entity_id for x in er.async_entries_for_config_entry(R, c.entry_id)), None)
        for c in hass.config_entries.async_entries(TEMPLATE):
            for art, m in _MUSTER:
                g = m.fullmatch(str(c.options.get('state'))) if c.options.get('template_type') == 'sensor' else None
                if g and ent(c):
                    T[ent(c)] = {'art': art, 'aus': list(g.groups()), 'helfer': [ent(c)], 'eigen': True}
                    r = re.search(r'(Laden|Entladen)\s*\Z', str(c.title)) if art == 'akku' else None
                    T[ent(c)]['was'] = 'nur %s' % r[1] if r else WAS[art]
        davor = set()
        for c in hass.config_entries.async_entries(ZAEHLER):
            q, e = c.options.get('source'), ent(c)
            if e is None or c.options.get('cycle') != 'daily' or c.options.get('tariffs'):
                continue
            davor.add(q)
            if (T.get(q) or {}).get('art') == 'kwh':
                aus[e] = {'art': 'tag', 'aus': T[q]['aus'], 'helfer': [e, q], 'eigen': True, 'was': WAS['tag']}
            elif isinstance(q, str) and c.title == 'PV Erzeugung heute':   # vor GESAMT_TAG_V1 ohne den Sensor davor; so kann auch ein selbst angelegter heissen
                aus[e] = {'art': 'tag', 'aus': [q], 'helfer': [e], 'eigen': False, 'was': WAS['tag']}
        aus.update({e: g for e, g in T.items() if e not in davor})
        return aus
    except Exception:   # noqa: BLE001 -- dann steht nur der Name des Helfers da
        return {}


WAS = {'tag': 'Wert von heute', 'kwh': 'in kWh', 'netz': 'verrechnet', 'akku': 'eine Richtung'}


def heisst(hass, g):
    """HELFER_SAGEN_V1: so heisst ein Wert, den ein Helfer dieser Einrichtung bildet: nach dem, was der Mensch gewaehlt hat."""
    return '%s, %s' % (' und '.join(name(hass, x) for x in g['aus']), g['was'])


def satz(hass, g):
    t = {'tag': 'Hier z\u00e4hlt nur der Anteil von heute.', 'kwh': 'Umgerechnet in kWh.', 'netz': 'Bezug minus Einspeisung.', 'akku': 'Hier z\u00e4hlt nur eine Richtung, Laden oder Entladen.'}[g['art']]
    n, viele = ' und '.join('\u201e%s\u201c' % name(hass, h) for h in g['helfer']), len(g['helfer']) > 1
    return '%s Das %s in Home Assistant %s %s%s.' % (t, 'rechnen' if viele else 'rechnet', 'die Helfer' if viele else 'der Helfer', n, '' if not g['eigen'] else ', die die Einrichtung angelegt hat' if viele else ', den die Einrichtung angelegt hat')


def frei_satz(hass, alt, bleibt):
    """HELFER_SAGEN_V1: was in Home Assistant uebrig bleibt, wenn die Werte alt wegfallen und nur bleibt noch gelesen wird -> Satz oder ''. Geloescht wird nichts: ein Dashboard kann ihn zeigen."""
    G = grundlagen(hass)
    noch = {h for x in bleibt for h in (G.get(x) or {}).get('helfer', [x])}
    L = [h for x in dict.fromkeys(alt) if x in G and x not in bleibt for h in G[x]['helfer'] if h not in noch]
    if not L:
        return ''
    n = ' und '.join('\u201e%s\u201c' % name(hass, h) for h in L)
    return ('Den Helfer %s braucht die App nicht mehr. Er bleibt in Home Assistant stehen, l\u00f6schen kannst du ihn' if len(L) == 1 else 'Die Helfer %s braucht die App nicht mehr. Sie bleiben in Home Assistant stehen, l\u00f6schen kannst du sie') % n + ' unter Einstellungen, Ger\u00e4te & Dienste, Helfer, wenn du %s sonst nirgends nutzt.' % ('ihn' if len(L) == 1 else 'sie')


def _merken(hass, quelle, ids, entity):
    if ids:
        hass.data.setdefault(EBEN, []).append({'quelle': quelle, 'ids': list(ids), 'entity': entity, 'um': time.monotonic()})


async def wegraeumen(hass, quellen=(), entwurf=None, wahl=None):
    """HELFER_WEG_V1: die Tageszaehler, die diese Einrichtung eben angelegt hat und die nun niemand braucht, gehen wieder -> [entity]. Es bleiben die aus quellen (die Wahl des
    Menschen), die schon in wahl stehen, und alles, was es vorher gab. entwurf: die Einrichtung ist fertig -- was darin steht, bleibt fuer immer, der Rest geht. Ein Fehler haelt die Einrichtung nie an."""
    weg, text = [], json.dumps(entwurf if entwurf is not None else wahl)
    async with _SPERRE:
        L = hass.data.get(EBEN) or []
        for g in list(L):
            bleibt = g['quelle'] in quellen or '"%s"' % g['entity'] in text
            if not bleibt or entwurf is not None:
                L.remove(g)
            if bleibt or time.monotonic() - g['um'] > EBEN_S:
                continue
            for i in reversed(g['ids']):   # der Zaehler vor seiner Quelle
                try:
                    if hass.config_entries.async_get_entry(i) is not None:
                        await hass.config_entries.async_remove(i)
                except Exception:   # noqa: BLE001 -- dann bleibt ein Helfer zu viel stehen, wie vorher
                    pass
            weg.append(g['entity'])
    return weg


def _vorlage_kwh(quelle, einheit='Wh', ohne_null=False):
    return "{%% set v = states('%s') %%}{{ (v | float%s) if is_number(v)%s else none }}" % (quelle, {'MWh': ' * 1000', 'kWh': ''}.get(einheit, ' / 1000'), ' and v | float > 0' if ohne_null else '')


def _vorlage(quelle, faktor):
    return ("{%% set v = states('%s') %%}{{ (([v | float * %d, 0] | max) + 0) if is_number(v) else none }}" % (quelle, faktor))


async def vorzeichen_teilen(hass, quelle, name, laden_positiv):
    """laden_positiv: True = die Quelle ist beim Laden positiv (evcc: beim Entladen positiv -> False)."""
    if not HELFER:
        raise HelferFehler('aus')
    async with _SPERRE:
        return await _teilen(hass, quelle, name, laden_positiv)


async def _teilen(hass, quelle, name, laden_positiv):
    s = _quelle_pruefen(hass, quelle, ('W', 'kW'), 'Akku-Leistung')
    k = 1000 if s.attributes.get('unit_of_measurement') == 'kW' else 1   # AKKU_KW_V1 (Sofar): die Helfer tragen Watt
    teile = (('laden', k if laden_positiv else -k), ('entladen', -k if laden_positiv else k))
    ziel, angelegt = {}, []
    try:
        for wort, f in teile:
            v = _vorlage(quelle, f)
            alt = _gleich(hass, TEMPLATE, lambda o, v=v: o.get('template_type') == 'sensor' and o.get('state') == v)
            if alt:
                ziel[wort] = alt
                continue
            e = await _anlegen(hass, TEMPLATE, [{'next_step_id': 'sensor'},
                                                {'name': '%s %s' % (name, wort.capitalize()), 'state': v, 'unit_of_measurement': 'W',
                                                 'device_class': 'power', 'state_class': 'measurement'}])
            ziel[wort] = (await _eintrag_entities(hass, e, 1))[0]
            angelegt.append(e.entry_id)
    except BaseException:
        for i in angelegt:   # nie ein halbes Paar: was dieser Aufruf angelegt hat, geht wieder
            if hass.config_entries.async_get_entry(i) is not None:
                await hass.config_entries.async_remove(i)
        raise
    return {'laden': ziel['laden'], 'entladen': ziel['entladen'], 'neu': bool(angelegt)}


def _vorlage_netto(bezug, einspeisung):
    return ("{%% set b = states('%s') %%}{%% set e = states('%s') %%}{{ ((b | float - e | float) + 0) if is_number(b) and is_number(e) else none }}"
            % (bezug, einspeisung))


async def netto(hass, bezug, einspeisung, name):
    """HELFER_V2: Netz als zwei positive Werte (Bezug, Einspeisung; SMA metering_power_absorbed/_supplied) -> ein Template-Sensor mit Vorzeichen,
    Plus = Bezug (wie netz.w im Katalog). Ergebnis {'entity', 'neu'}."""
    if not HELFER:
        raise HelferFehler('aus')
    async with _SPERRE:
        _quelle_pruefen(hass, bezug, ('W',), 'Netz-Bezug')
        _quelle_pruefen(hass, einspeisung, ('W',), 'Netz-Einspeisung')
        if bezug == einspeisung:
            raise HelferFehler('Netz: Bezug und Einspeisung sind dieselbe Entity')
        v = _vorlage_netto(bezug, einspeisung)
        alt = _gleich(hass, TEMPLATE, lambda o: o.get('template_type') == 'sensor' and o.get('state') == v)
        if alt:
            return {'entity': alt, 'neu': False}
        e = await _anlegen(hass, TEMPLATE, [{'next_step_id': 'sensor'},
                                            {'name': name, 'state': v, 'unit_of_measurement': 'W', 'device_class': 'power', 'state_class': 'measurement'}])
        return {'entity': (await _eintrag_entities(hass, e, 1))[0], 'neu': True}
