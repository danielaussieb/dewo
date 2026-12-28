# -*- coding: ascii -*-
"""fahrtag.py -- FAHRTAG_V1 (27.12.2026, doku BAU_2026-12-113): woran erkennt die App, dass ein Auto morgen gebraucht wird?

Je Auto waehlt der Nutzer freiwillig, was das in Home Assistant weiss (optionen.py fahrtag): Wecker am Handy, Kalender, Arbeitstag, Schalter. Dieser Teil liest daraus heute und morgen und
meldet es der App, alle TAKT_S und bei jeder Aenderung. Was sie damit tut, entscheidet sie; hier wird nichts gestellt. Bleibt die Meldung aus, gilt dort nach einer Stunde nichts mehr davon.

  Wecker (Sensor mit Zeitpunkt)  zwischen FRUEH und SPAET geweckt = Fahrt, Uhrzeit = Weckzeit. Kein Wecker = keine Fahrt, aber nur, wenn sich das Handy gerade erst gemeldet hat: ohne Wecker
                                 steht der Sensor der Android-App auf "nicht verfuegbar", genau wie bei einer Stoerung
  Kalender                       ein Termin an dem Tag = Fahrt, eine Stunde vor dem ersten Termin mit Uhrzeit
  Arbeitstag (workday)           Arbeitstag = Fahrt, gefragt nach dem Datum, gleich welchen Versatz der Sensor hat
  Schalter                       "aus" gilt nur fuer den Tag nach dem Umlegen, "an" bis jemand ausschaltet
  anderer Ja/Nein-Sensor         sagt etwas ueber morgen
Mehrere Quellen: sagt eine "Fahrt", ist es eine. Keine Fahrt nur, wenn alle das sagen. Sonst ist der Tag unklar, er fehlt in der Meldung, und evcc laedt wie eingestellt.
Im Protokoll stehen weder Autos noch Tage. Lesende Dienste: calendar.get_events, workday.check_date."""
from __future__ import annotations

import asyncio
import datetime as dt
import time
from typing import Any

from homeassistant.core import callback

FAHRTAG = True   # Rueckweg: sed -i 's/^FAHRTAG = True/FAHRTAG = False/' fahrtag.py (Home Assistant neu starten)
OPTION = 'fahrtag'   # entry.options['fahrtag'] = {'anpassen': Bool, 'autos': {Kennung in evcc: [Entity, ...]}}
PFAD = '/api/v1/fahrtag'
TAKT_S = 300
RUHE_S = 5           # mehrere Aenderungen auf einmal: eine Meldung
FRUEH, SPAET = 3, 12   # Stunden: ein Wecker davor oder danach sagt nichts ueber eine Fahrt
HANDY_S = 12 * 3600.0
VOR_TERMIN = dt.timedelta(hours=1)
DATEN = 'energiesteuerung_fahrtag'   # hass.data: {'seit': seit wann wir zusehen, 'jetzt': {Auto: was gerade gilt}}
QUELLEN_MAX = 6
AN_AUS = ('input_boolean', 'switch')


def wahl(options: Any) -> dict[str, list[str]]:
    """rein: die Optionen -> {Auto: [Entity]}, nur Autos mit wenigstens einer"""
    a = options.get(OPTION) if hasattr(options, 'get') else None
    a = a.get('autos') if isinstance(a, dict) else None
    L = {k: [x for x in v if isinstance(x, str)][:QUELLEN_MAX] for k, v in a.items() if isinstance(k, str) and isinstance(v, list)} if isinstance(a, dict) else {}
    return {k: v for k, v in L.items() if v}


def erlaubt(options: Any) -> bool:
    """rein: darf die App Ladeplaene in evcc aendern? Ab Werk nein."""
    a = options.get(OPTION) if hasattr(options, 'get') else None
    return isinstance(a, dict) and a.get('anpassen') is True


# ---- je Quelle: (heute, morgen), jedes davon (Fahrt, 'HH:MM' oder None) oder None = unklar. merk = was dieselbe Quelle gestern ueber heute sagte
def ja(merk: Any) -> Any:
    """rein: im Zweifel bleibt von gestern nur das Ja; ein altes Nein laesst das Auto leer"""
    return merk if merk and merk[0] else None


def wecker(wann: dt.datetime | None, sicher: bool, jetzt: dt.datetime, merk: Any) -> tuple[Any, Any]:
    """rein: wann = der naechste Wecker (None = keiner), sicher = die Auskunft ist frisch"""
    if wann is not None and wann <= jetzt:
        return ja(merk), None   # laengst geklingelt: das Handy hat sich seither nicht gemeldet
    heute, morgen = jetzt.date(), jetzt.date() + dt.timedelta(days=1)
    treffer = (True, wann.strftime('%H:%M')) if wann is not None and FRUEH <= wann.hour < SPAET else None
    if merk and merk[0] and merk[1] and merk[1] <= jetzt.strftime('%H:%M'):
        h = merk   # er hat heute schon geklingelt
    elif wann is not None and wann.date() == heute:
        h = treffer or ja(merk)
    elif not sicher:
        h = ja(merk)
    elif jetzt.hour < FRUEH:
        h = (False, None)
    else:   # ab jetzt heisst abgestellt oft nur: schon wach. Frei ist der Tag nur, wenn das schon vorher feststand
        h = None if ja(merk) else merk
    if wann is not None and wann.date() == morgen:
        m = treffer
    elif wann is not None and wann.date() == heute:
        m = None   # der von heute verdeckt den von morgen
    else:
        m = (False, None) if sicher else None
    return h, m


def schalter(an: bool, seit: dt.datetime | None, jetzt: dt.datetime, merk: Any) -> tuple[Any, Any]:
    """rein: seit = wann jemand umgeschaltet hat (None: nicht gesehen). Vor FRUEH umgeschaltet zaehlt noch zum Abend davor."""
    heute = jetzt.date()
    tag = (seit - dt.timedelta(hours=FRUEH)).date() if seit else None
    if an:
        return (merk if seit and tag == heute and seit.hour >= SPAET else (True, None)), (True, None)
    return ((False, None) if tag == heute - dt.timedelta(days=1) else merk if tag == heute else ja(merk)), ((False, None) if tag == heute else None)


def termine(L: Any, tag: dt.date, tz: Any = None) -> tuple[bool, str | None] | None:
    """rein: die Termine eines Kalenders -> was sie ueber den Tag sagen; None, wenn einer unlesbar ist"""
    da, um = False, []
    try:
        for x in L:
            a, e = str(x['start']), str(x['end'])
            if 'T' not in a:   # ganztaegig, das Ende zaehlt nicht mehr dazu
                da = da or dt.date.fromisoformat(a) <= tag < max(dt.date.fromisoformat(e), dt.date.fromisoformat(a) + dt.timedelta(days=1))
                continue
            a, e = [t.astimezone(tz) if tz and t.tzinfo else t for t in (dt.datetime.fromisoformat(a), dt.datetime.fromisoformat(e))]   # ein Kalender darf seine Termine in jeder Zeitzone nennen
            if a.date() == tag:
                da = True
                um.append(max(a.replace(tzinfo=None) - VOR_TERMIN, dt.datetime.combine(tag, dt.time())))
            elif a.date() < tag and e.replace(tzinfo=None) > dt.datetime.combine(tag, dt.time()):
                da = True
    except (KeyError, TypeError, ValueError):
        return None
    return da, (min(um).strftime('%H:%M') if um else None)


def zusammen(L: list[Any]) -> tuple[bool, str | None] | None:
    """rein: mehrere Quellen fuer einen Tag -> (Fahrt, frueheste Uhrzeit) oder None = unklar"""
    ja = [x for x in L if x and x[0]]
    if ja:
        return True, min((x[1] for x in ja if x[1]), default=None)
    return (False, None) if L and all(x is not None for x in L) else None


def art(hass, eid: str) -> str | None:
    """-> wecker | kalender | arbeitstag | schalter | sensor; None, wenn diese Entity dafuer nicht taugt"""
    from homeassistant.helpers import entity_registry as er
    d, e, z = eid.split('.', 1)[0], er.async_get(hass).async_get(eid), hass.states.get(eid)
    if e is not None and e.platform == 'energiesteuerung':
        return None
    if d == 'calendar':
        return 'kalender'
    if d in AN_AUS:
        return 'schalter'
    if d == 'binary_sensor':
        return 'arbeitstag' if e is not None and e.platform == 'workday' else 'sensor'
    if d == 'sensor' and 'timestamp' in (z.attributes.get('device_class') if z is not None else None, (e.device_class or e.original_device_class) if e is not None else None):
        # die Handy-App meldet viele Zeitpunkte; ihr eigener Schluessel fuer den Wecker ist next_alarm, gleich wie die Entity heisst
        return 'wecker' if e is None or e.platform != 'mobile_app' or str(e.unique_id).endswith('next_alarm') else None
    return None


def auswahl(hass, alt: list[str]) -> list[str]:
    """was zur Wahl steht; schon Gewaehltes bleibt, auch wenn es gerade fehlt. Ja/Nein-Sensoren nur ohne Klasse: Tueren und Bewegungsmelder wissen nichts ueber morgen."""
    L = {z.entity_id for z in hass.states.async_all(('calendar', 'sensor', 'binary_sensor') + AN_AUS)
         if not (z.domain == 'binary_sensor' and z.attributes.get('device_class')) and not (z.domain == 'switch' and z.attributes.get('device_class') == 'outlet') and art(hass, z.entity_id)}
    return sorted(L | set(alt))


class Fahrtage:
    def __init__(self, hass, entry, k) -> None:
        self.hass, self.entry, self.k = hass, entry, k
        self.d = hass.data.setdefault(DATEN, {'seit': time.time(), 'jetzt': {}, 'merk': {}, 'war': {}, 'gelegt': {}})
        self.zu, self.warten, self.sperre, self.weg, self.fehler = False, None, asyncio.Lock(), None, None
        self.stand, self.taub = None, lambda: None

    def handy_da(self, eid: str) -> bool:
        """das Handy hat sich gemeldet, seit wir zusehen, und zwar vor Kurzem. Nach einem Neustart von Home Assistant stehen dort zuerst nur alte Werte."""
        from homeassistant.helpers import entity_registry as er
        R = er.async_get(self.hass)
        e = R.async_get(eid)
        if e is None or e.device_id is None:
            return False
        Z = [self.hass.states.get(x.entity_id) for x in er.async_entries_for_device(R, e.device_id) if x.platform == 'mobile_app' and x.domain in ('sensor', 'binary_sensor', 'device_tracker')]   # notify setzt Home Assistant beim Senden selbst
        um = max((z.last_reported.timestamp() for z in Z if z is not None and z.state not in ('unavailable', 'unknown') and not z.attributes.get('restored')), default=0.0)
        return um > self.d['seit'] + 60.0 and time.time() - um < HANDY_S

    async def _frage(self, dienst: tuple[str, str], daten: dict[str, Any], eid: str) -> dict[str, Any]:
        r = await self.hass.services.async_call(*dienst, daten, target={'entity_id': eid}, blocking=True, return_response=True)
        return r[eid]

    async def quelle(self, eid: str, jetzt: dt.datetime) -> tuple[Any, Any]:
        """eine Entity -> (heute, morgen)"""
        from homeassistant.util import dt as du
        heute, morgen = jetzt.date(), jetzt.date() + dt.timedelta(days=1)
        a, z, merk = art(self.hass, eid), self.hass.states.get(eid), (self.d['merk'].get(eid) or {}).get(heute)
        tot = z is None or z.state in ('unavailable', 'unknown')
        if a == 'wecker':
            wann = None if tot else du.parse_datetime(z.state)
            if z is None or z.state == 'unknown' or (not tot and wann is None):
                return ja(merk), None
            from homeassistant.helpers import entity_registry as er
            e = er.async_get(self.hass).async_get(eid)
            handy = e is not None and e.platform == 'mobile_app'
            if tot and not handy:   # was 'nicht verfuegbar' bei einem anderen Wecker heisst, weiss niemand; beim Handy entscheidet handy_da
                return ja(merk), None
            return wecker(du.as_local(wann) if wann else None, self.handy_da(eid) if handy else True, jetzt, merk)
        if tot or a is None:
            return ja(merk), None
        if a == 'kalender':
            ab = du.start_of_local_day(heute)
            L = (await self._frage(('calendar', 'get_events'), {'start_date_time': ab.isoformat(), 'end_date_time': du.start_of_local_day(heute + dt.timedelta(days=2)).isoformat()}, eid))['events']
            return termine(L, heute, jetzt.tzinfo), termine(L, morgen, jetzt.tzinfo)
        if a == 'arbeitstag':
            from homeassistant.helpers import entity_registry as er
            v = self.hass.config_entries.async_get_entry(er.async_get(self.hass).async_get(eid).config_entry_id).options
            v = dt.timedelta(days=int(v['days_offset']))   # sein Dienst rechnet den Versatz noch einmal dazu
            return tuple([((await self._frage(('workday', 'check_date'), {'check_date': (t - v).isoformat()}, eid))['workday'] is True, None) for t in (heute, morgen)])
        if z.state not in ('on', 'off'):
            return ja(merk), None
        if a == 'schalter':
            return schalter(z.state == 'on', self.d['gelegt'].get(eid), jetzt, merk)
        return merk, (z.state == 'on', None)

    async def lesen(self, W: dict[str, list[str]]) -> dict[str, Any]:
        """-> {Auto: {'tage': {Datum: Bool}, 'um': {Datum: Uhrzeit}, 'fehlt': [Entity, die es nicht mehr gibt]}}"""
        from homeassistant.util import dt as du
        jetzt = du.now()
        T, Q = (jetzt.date(), jetzt.date() + dt.timedelta(days=1)), {}
        for eid in sorted({x for v in W.values() for x in v}):
            try:
                async with asyncio.timeout(20):
                    Q[eid] = await self.quelle(eid, jetzt)
            except Exception:   # noqa: BLE001 -- eine Quelle, die nicht antwortet, macht den Tag nur unklar
                Q[eid] = (None, None)
            self.d['merk'][eid] = {t: x for t, x in zip(T, Q[eid]) if x is not None}
        aus = {}
        for k, L in W.items():
            Z = {t.isoformat(): zusammen([Q[e][i] for e in L]) for i, t in enumerate(T)}
            aus[k] = {'tage': {t: x[0] for t, x in Z.items() if x}, 'um': {t: x[1] for t, x in Z.items() if x and x[1]}, 'fehlt': [e for e in L if self.hass.states.get(e) is None]}
        return aus

    async def melden(self, _jetzt=None) -> None:
        """lesen und der App sagen. Wirft nie; antwortet sie nicht, kommt die naechste Meldung in TAKT_S."""
        if self.zu or OPTION not in self.entry.options:   # das leere Feld bleibt nach dem Leeren stehen: dann sagt eine letzte Meldung der App, dass nichts mehr gilt
            return
        async with self.sperre:
            try:
                W = wahl(self.entry.options)
                self.d['jetzt'] = A = await self.lesen(W)
                if not W and self.weg:
                    return   # die App weiss schon, dass es nichts mehr gibt
                body = {'autos': {k: {x: a[x] for x in ('tage', 'um') if a[x]} for k, a in A.items() if a['tage']}, 'anpassen': bool(W) and erlaubt(self.entry.options)}
                f = await self.senden(body)
                self.weg = not W and f is None
            except Exception as x:   # noqa: BLE001
                f = type(x).__name__
            if f != self.fehler:   # ein Ausfall steht einmal im Protokoll, nicht alle fuenf Minuten
                from .gesicht import _prot
                self.fehler = f
                _prot('FAHRTAG Meldung an die App: %s' % (f or 'geht wieder'))

    async def senden(self, body: dict[str, Any]) -> str | None:
        """-> None oder der Grund"""
        from homeassistant.exceptions import HomeAssistantError
        from homeassistant.helpers.aiohttp_client import async_get_clientsession
        from . import gesicht as g
        if not self.k.adresse:
            return 'Motor nicht eingerichtet'
        s = await self.hass.async_add_executor_job(g.schluessel_lesen, self.hass.config.path(*g.SCHLUESSEL_DATEI))
        s = await g.schluessel_app(self.hass, self.k.adresse, s)
        if s is None:
            return 'Schluessel fehlt'
        try:
            r = await g.motor_senden(async_get_clientsession(self.hass), self.k.adresse, PFAD, body, s)
        except HomeAssistantError as x:
            return str(x)[:120]
        return None if r.get('ok') is not False else str(r.get('grund'))[:120]

    def umgelegt(self, z) -> None:
        """wann hat jemand den Schalter umgelegt? Aussetzer und Neustarts zaehlen nicht: ein vergessenes 'aus' gaelte sonst jedes Mal neu"""
        from homeassistant.util import dt as du
        if z is not None and z.state in ('on', 'off'):
            if self.d['war'].get(z.entity_id, z.state) != z.state:
                self.d['gelegt'][z.entity_id] = du.now()
            self.d['war'][z.entity_id] = z.state

    @callback
    def geaendert(self, ereignis) -> None:
        self.umgelegt(ereignis.data.get('new_state'))
        self.gleich()

    @callback
    def gleich(self, *_a) -> None:
        """eine Quelle hat sich geaendert"""
        from homeassistant.helpers.event import async_call_later
        if self.warten is None and not self.zu:
            self.warten = async_call_later(self.hass, RUHE_S, self._dann)

    async def _dann(self, _jetzt=None) -> None:
        self.warten = None
        await self.melden()

    def zuhoeren(self) -> None:
        """auf die gewaehlten Quellen hoeren und gleich einmal melden"""
        from homeassistant.helpers.event import async_track_state_change_event
        self.taub()
        self.taub = lambda: None
        self.stand, self.weg = self.entry.options.get(OPTION), None
        E = sorted({x for v in wahl(self.entry.options).values() for x in v})
        if E:
            self.taub = async_track_state_change_event(self.hass, E, self.geaendert)
            for x in E:
                self.umgelegt(self.hass.states.get(x))
        self.gleich()

    def ende(self) -> None:
        self.zu = True
        self.taub()
        self.taub = lambda: None
        if self.warten is not None:
            self.warten()
            self.warten = None


async def vorschau(hass, entry, W: dict[str, list[str]]) -> dict[str, Any]:
    """fuer die Einrichtung: was diese Wahl gerade sagt, ohne etwas zu melden"""
    f = Fahrtage(hass, entry, None)
    alt = dict(f.d['merk'])
    try:
        return await f.lesen(W)
    finally:
        f.d['merk'] = {**f.d['merk'], **alt}


def satz(hass, a: dict[str, Any], quellen: list[str] | None = None) -> str:
    """fuer die Einrichtung: heute und morgen in Worten, und woran die App es erkennt"""
    from homeassistant.util import dt as du
    T, N = [], [z.name for z in map(hass.states.get, quellen or []) if z is not None]
    for wort, t in (('heute', du.now().date()), ('morgen', du.now().date() + dt.timedelta(days=1))):
        x = a['tage'].get(t.isoformat())
        T.append('%s %s' % (wort, 'noch nicht klar' if x is None else 'keine Fahrt' if not x else 'Fahrt' + (' ab %s Uhr' % a['um'][t.isoformat()] if t.isoformat() in a['um'] else '')))
    return ', '.join(T) + (' (fehlt in Home Assistant: %s)' % ', '.join(a['fehlt']) if a['fehlt'] else '')\
        + ('. Gelesen aus: ' + ', '.join(N) if N else '')


def dazu(hass, kennung: str) -> dict[str, Any] | None:
    """fuer die Seite: was gerade fuer dieses Auto gilt; None ohne Eintrag"""
    return ((hass.data.get(DATEN) or {}).get('jetzt') or {}).get(kennung)


async def starten(hass, entry) -> None:
    """nach dem Gesicht, nur am Eintrag mit Motor. Eine Aenderung in der Einrichtung gilt sofort, ohne den Eintrag neu zu laden."""
    from homeassistant.helpers.event import async_track_time_interval
    from homeassistant.helpers.start import async_at_started
    from .gesicht import DOMAIN
    k = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if not FAHRTAG or k is None:
        return
    f = Fahrtage(hass, entry, k)
    f.d['jetzt'] = {}
    entry.async_on_unload(f.ende)

    async def _geaendert(_hass, _entry) -> None:
        if f.stand != entry.options.get(OPTION):
            f.zuhoeren()

    @callback
    def _los(_hass=None) -> None:
        if not f.zu:
            f.zuhoeren()
            entry.async_on_unload(async_track_time_interval(hass, f.melden, dt.timedelta(seconds=TAKT_S), cancel_on_shutdown=True))
            entry.async_on_unload(entry.add_update_listener(_geaendert))
    entry.async_on_unload(async_at_started(hass, _los))
