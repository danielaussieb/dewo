# -*- coding: ascii -*-
"""mitziehen.py -- MITZIEHEN_V1 (27.12.2026, Nutzer: egal, welches Update man ausloest, beides kommt auf den neuesten Stand, mit einem Neustart nur, wenn er noetig ist, und nie bleibt
ein halber Zustand): App und Integration sind fuer Home Assistant zwei Dinge mit je einem Eintrag unter Updates. Wer einen davon antippt, bekommt das andere dazu.

Alle TAKT_S sieht ein Lauf nach, was laeuft (geladen), was auf der Platte liegt (platte) und welche Fassung der Integration zur App gehoert (integration_passt aus GET zustand; die App
bringt die Zahl mit, dewo_baum.py schreibt sie beim Bau hinein):
1. Die Integration auf der Platte ist neuer, als die App sie kennt (die Integration wurde angetippt): wartet fuer die App ein Update, wird es installiert, mit Sicherung. Das haengt nur
   an den Fassungen, nicht am Ablauf: auch wer zwischendurch selbst neu startet, bekommt die App noch.
2. Die App will eine neuere Integration, als hier liegt (die App wurde angetippt): genau diese Fassung wird geholt. Mit Nummer, weil Home Assistant ein selbst hinzugefuegtes
   Repository nur alle 48 Stunden ansieht. Direkt nach einer Veroeffentlichung kann es sie noch nicht geben: Versuche nach WARTEN.
3. platte neuer als geladen: Neustart von Home Assistant, sobald kein anderes Update und keine Sicherung mehr laeuft. Sonst keiner.
Danach sagt eine Benachrichtigung, dass es fertig ist, oder was nicht ging.

Nur, wo der Marketplace unsere Integration fuehrt: von Hand kopiert oder von einem eigenen Rechner eingespielt gibt es dort keinen Eintrag, und hier geschieht nichts.
Zurueck geht nichts: Wer eine aeltere Fassung einspielt, behaelt sie. hoechste = die juengste Integration, die hier je lag; passte = die juengste, zu der die App hier je passte;
hoechste_app = die juengste App, die hier je lag. Nur was darueber liegt, wird geholt.
Dienste, die dieser Teil ruft: homeassistant.update_entity und update.install (nur unsere zwei Eintraege), homeassistant.restart, Benachrichtigung in Home Assistant."""
from __future__ import annotations

import asyncio
import datetime as dt
import json
import os
import re
import time
from typing import Any
from urllib.parse import urlsplit

MITZIEHEN = True   # Rueckweg: sed -i 's/^MITZIEHEN = True/MITZIEHEN = False/' mitziehen.py (Home Assistant neu starten)
TAKT_S = 30
RUHE_S = 20            # so lange darf vor dem Neustart nirgends ein Update laufen: zwischen zwei Updates einer Gruppe liegt ein Augenblick ohne
LADEN_S = 60           # so lange darf Home Assistant brauchen, bis es ein neues Update der App kennt (sein Dienst kehrt sofort zurueck und liest erst 10 s spaeter)
APP_MAX = 2            # Versuche je Fassung der App; der Eintrag unter Updates bleibt ja stehen
APP_DA_S = 300         # so lange darf die App nach ihrem Update brauchen, bis sie antwortet
WARTEN = (0, 300, 900, 3600, 21600)   # Abstand zum vorigen Versuch; danach immer der letzte
MELDEN_AB = 3          # Laden: erst der dritte vergebliche Versuch ist eine Nachricht wert (davor fehlt meist nur noch die Veroeffentlichung)
START_MAX = 3
STORE_KEY, STORE_FASSUNG = 'energiesteuerung.mitziehen', 1
MELDUNG = 'energiesteuerung_mitziehen'
LAEUFT = 'energiesteuerung_mitziehen_laeuft'   # hass.data: nie zwei nebeneinander, auch nicht nach einem Neuladen des Eintrags
GELADEN = 'energiesteuerung_geladen'   # hass.data: die Fassung, mit der dieser Lauf von Home Assistant begann (ein neu geladener Eintrag aendert den Code nicht)
FORM = re.compile(r'\d{1,4}\.\d{1,4}\.\d{1,4}')
T_TITEL = 'Update der DEWO Energiesteuerung'
T_LAEUFT = 'App und Integration werden gerade gemeinsam aktualisiert. Falls n\u00f6tig, startet Home Assistant danach von selbst neu.'
T_FERTIG = 'App und Integration passen wieder zusammen. Home Assistant wurde daf\u00fcr neu gestartet.'
T_FERTIG_OHNE = 'App und Integration passen wieder zusammen.'
T_HALB = 'Die App ist noch nicht auf dem Stand, der zur Integration passt. Gibt es ein Update f\u00fcr sie, findest du es unter Einstellungen \u2192 Updates.'
T_FERTIG_HALB = ('Die Integration ist aktuell, Home Assistant wurde daf\u00fcr neu gestartet. Die App ist noch nicht auf dem passenden Stand. '
                 'Gibt es ein Update f\u00fcr sie, findest du es unter Einstellungen \u2192 Updates.')
T_LADEN = ('Die App ist aktuell, die passende Integration (Fassung %s) lie\u00df sich noch nicht laden. Bis dahin l\u00e4uft die bisherige weiter. Es wird von selbst wieder versucht. '
           'Du kannst sie auch unter Einstellungen \u2192 Updates installieren.')
T_START = 'Das Update ist geladen, Home Assistant lie\u00df sich aber nicht neu starten. Bitte starte es selbst neu: Einstellungen \u2192 System \u2192 Ein/Aus-Symbol oben rechts.'


def zahl(v: Any) -> tuple[int, ...] | None:
    """rein: '1.60.0' -> (1, 60, 0); alles andere None"""
    return tuple(int(x) for x in v.split('.')) if isinstance(v, str) and FORM.fullmatch(v) else None


def neuer(a: Any, b: Any) -> bool:
    """rein: a ist sicher neuer als b"""
    x, y = zahl(a), zahl(b)
    return x is not None and y is not None and x > y


def darf(versuche: dict[str, Any], was: str, jetzt: float) -> bool:
    """rein: ist der naechste Versuch faellig? versuche: {was: [Anzahl, wann zuletzt]}"""
    n, um = versuche.get(was) or (0, 0.0)
    return not 0 <= jetzt - um < WARTEN[min(n, len(WARTEN) - 1)]   # eine Zeit in der Zukunft (Uhr gestellt) sperrt nicht


def _manifest() -> dict[str, Any]:
    with open(os.path.join(os.path.dirname(__file__), 'manifest.json'), encoding='utf-8') as f:
        d = json.load(f)
    return d if isinstance(d, dict) else {}


class Mitziehen:
    def __init__(self, hass, k) -> None:
        from homeassistant.helpers.storage import Store
        self.hass, self.k = hass, k
        self.store = Store(hass, STORE_FASSUNG, STORE_KEY)
        self.merk: dict[str, Any] = {}
        self.zu = False   # der Eintrag ist entladen: nichts mehr anfangen, nichts mehr merken

    # --- lesen
    def eintraege(self, repo: str) -> tuple[str | None, str | None]:
        """-> (Update-Eintrag der App, der Integration); None, was es hier nicht gibt oder gerade nicht erreichbar ist"""
        from homeassistant.helpers import entity_registry as er
        host = (urlsplit(str(self.k.adresse or '')).hostname or '').lower()
        app, wir = [], []
        for e in er.async_get(self.hass).entities.values():
            if e.domain != 'update' or e.disabled_by is not None:
                continue
            if e.platform == 'hassio' and host and e.unique_id.endswith('_version_latest') and e.unique_id[:-len('_version_latest')].replace('_', '-').lower() == host:
                app.append(e.entity_id)
            elif e.platform == 'marketplace' and repo:
                s = self.hass.states.get(e.entity_id)
                if s is not None and str(s.attributes.get('release_url') or '').lower().startswith(repo.lower() + '/'):
                    wir.append(e.entity_id)
        return (app[0] if len(app) == 1 else None), (wir[0] if len(wir) == 1 else None)

    def laeuft_was(self) -> bool:
        """ein Update oder eine Sicherung ist unterwegs"""
        if any(s.attributes.get('in_progress') for s in self.hass.states.async_all('update')):
            return True
        try:
            from homeassistant.components.backup import async_get_manager
            return str(getattr(async_get_manager(self.hass).state, 'value', 'idle')) != 'idle'
        except Exception:   # noqa: BLE001 -- ohne Sicherungen laeuft auch keine
            return False

    def passt(self) -> str | None:
        v = (self.k.data or {}).get('integration_passt') if self.k.last_update_success else None
        return v if zahl(v) else None

    def app_passt(self, platte: Any) -> bool:
        """die App kennt diese Integration (oder eine neuere), oder kannte sie hier schon einmal"""
        return any(zahl(v) and not neuer(platte, v) for v in (self.passt(), self.merk.get('passte')))

    def stimmt(self, platte: Any) -> bool:
        """fuer die Nachrichten: was die App jetzt sagt, geht vor dem, was sie frueher sagte"""
        v = self.passt()
        return not neuer(platte, v) if v else self.app_passt(platte)

    def nie(self) -> bool:
        return self.zu or self.hass.is_stopping

    def start_faellig(self, platte: str) -> bool:
        V, was = self.merk.get('versuche') or {}, 'start %s' % platte
        return (V.get(was) or (0, 0))[0] < START_MAX and darf(V, was, time.time())

    # --- schreiben
    async def sichern(self) -> None:
        if not self.zu:
            await self.store.async_save(self.merk)

    async def zaehlen(self, was: str) -> int:
        V = self.merk.setdefault('versuche', {})
        n = (V.get(was) or (0, 0))[0] + 1
        V[was] = [n, time.time()]
        await self.sichern()   # vor dem Versuch: auch einer, der Home Assistant mitnimmt, zaehlt
        return n

    async def sagen(self, text: str | None) -> None:
        from homeassistant.components import persistent_notification as pn
        if text:
            pn.async_create(self.hass, text, title=T_TITEL, notification_id=MELDUNG)
        else:
            pn.async_dismiss(self.hass, MELDUNG)
        self.merk['offen'] = {T_LAEUFT: 'laeuft', T_HALB: 'halb', T_FERTIG_HALB: 'halb'}.get(text)   # diese Nachrichten loest ein spaeterer Takt auf
        await self.sichern()

    async def anfang(self) -> None:
        """nach dem Laden: was kam beim Neustart heraus?"""
        g = self.hass.data[GELADEN]
        d = await self.store.async_load()
        self.merk = d if isinstance(d, dict) else {}
        if not neuer(self.merk.get('hoechste'), g):
            self.merk['hoechste'] = g
        n = self.merk.get('neustart')
        if isinstance(n, dict) and not neuer(n.get('fuer'), g):
            del self.merk['neustart']
            self.merk['versuche'] = {w: x for w, x in (self.merk.get('versuche') or {}).items() if w.startswith('app ')}
            await self.sagen(T_FERTIG if self.stimmt(g) else T_FERTIG_HALB)
            _prot('MITZIEHEN fertig, es laeuft %s' % g)
        await self.sichern()

    async def lauf(self, _jetzt=None) -> None:
        if self.zu or self.hass.data.get(LAEUFT):
            return
        self.hass.data[LAEUFT] = True
        try:
            await self._lauf()
        except Exception as x:   # noqa: BLE001 -- der naechste Takt versucht es wieder
            _prot('MITZIEHEN Lauf abgebrochen: %s' % type(x).__name__)
        finally:
            self.hass.data[LAEUFT] = False

    async def _lauf(self) -> None:
        h, g = self.hass, self.hass.data[GELADEN]
        M = await h.async_add_executor_job(_manifest)
        platte, soll = M.get('version'), self.passt()
        merken = {k: v for k, v in (('hoechste', platte), ('passte', soll)) if zahl(v) and not neuer(self.merk.get(k), v) and self.merk.get(k) != v}
        if merken:   # hoechste schon, bevor sie laeuft: kommt eine kaputte Fassung nicht hoch, bleibt der Rueckweg frei
            self.merk.update(merken)
            await self.sichern()
        start = neuer(platte, g)
        app_alt = zahl(platte) is not None and not self.app_passt(platte) and (start or self.k.last_update_success)
        app, wir = self.eintraege(str(M.get('documentation') or '').rstrip('/'))
        await self._app_merken(app)
        if wir is None or self.laeuft_was():
            return
        if app_alt and app is not None:   # der gemerkte Stand kann noch von der vorigen App sein
            await self.k.async_refresh()
            soll, app_alt = self.passt(), not self.app_passt(platte)
        if app_alt and app is not None:
            soll = await self._app(app, platte, start)
        if not start and not neuer(soll, platte) and self.merk.get('offen') and not self.nie():
            if self.stimmt(platte):
                await self.sagen(T_FERTIG_OHNE)
            elif self.merk['offen'] == 'laeuft':
                await self.sagen(T_HALB)
        if neuer(soll, platte) and neuer(soll, self.merk['hoechste']):
            await self._laden(wir, soll)
            platte = (await h.async_add_executor_job(_manifest)).get('version')
        if neuer(platte, g):
            await self._neustart(platte)

    async def _app_merken(self, app: str | None) -> None:
        s = self.hass.states.get(app) if app else None
        v = s.attributes.get('installed_version') if s is not None else None
        if zahl(v) and self.merk.get('hoechste_app') != v and not neuer(self.merk.get('hoechste_app'), v):
            self.merk['hoechste_app'] = v
            await self.sichern()

    async def _app(self, app: str, platte: str, start: bool) -> str | None:
        """die Integration kam zuerst: wartet auch die App, kommt sie mit -> was die App danach will"""
        h = self.hass
        V = self.merk.get('versuche') or {}
        an = lambda: (s := h.states.get(app)) is not None and s.state == 'on'   # noqa: E731 -- ein uebersprungenes Update steht auf off und bleibt es
        was = 'nachsehen %s' % platte
        if not an() and (V.get(was) or (0, 0))[0] < START_MAX and darf(V, was, time.time()):
            await self.zaehlen(was)
            try:   # Home Assistant fragt sonst nur alle paar Stunden nach
                await h.services.async_call('homeassistant', 'update_entity', {'entity_id': [app]}, blocking=True)
            except Exception:   # noqa: BLE001
                pass
            for _ in range(LADEN_S // 5):
                if an() or self.nie():
                    break
                await asyncio.sleep(5)
        s = h.states.get(app)
        if not an() or self.laeuft_was() or self.nie():
            return self.passt()
        neu = s.attributes.get('latest_version')
        was, V = 'app %s' % neu, self.merk.get('versuche') or {}
        if not neuer(neu, self.merk.get('hoechste_app')):   # lag hier schon einmal: der Mensch hat sie zurueckgeholt
            return self.passt()
        if (V.get(was) or (0, 0))[0] >= APP_MAX or not darf(V, was, time.time()):
            return self.passt()
        n = await self.zaehlen(was)
        if n == 1:
            await self.sagen(T_LAEUFT)
        _prot('MITZIEHEN hole die App %s, Versuch %d' % (neu, n))
        try:
            await h.services.async_call('update', 'install', {'entity_id': app, 'backup': True}, blocking=True)
        except Exception as x:   # noqa: BLE001
            _prot('MITZIEHEN Update der App ging nicht: %s' % type(x).__name__)
            return self.passt()
        self.merk['hoechste_app'] = neu   # sofort: antwortet sie nie, bleibt der Rueckweg frei
        await self.sichern()
        ende = time.monotonic() + APP_DA_S
        while time.monotonic() < ende and not self.nie():   # die alte App ist weg, die erste Antwort kommt von der neuen
            await self.k.async_refresh()
            if self.passt():
                break
            await asyncio.sleep(5)
        return self.passt()

    async def _laden(self, wir: str, soll: str) -> None:
        was = 'laden %s' % soll
        if not darf(self.merk.get('versuche') or {}, was, time.time()):
            return
        if self.nie():
            return
        n = await self.zaehlen(was)
        if n == 1:
            await self.sagen(T_LAEUFT)
        _prot('MITZIEHEN hole die Integration %s, Versuch %d' % (soll, n))
        try:
            await self.hass.services.async_call('update', 'install', {'entity_id': wir, 'version': soll}, blocking=True)
            if (await self.hass.async_add_executor_job(_manifest)).get('version') != soll:
                raise ValueError('Platte unveraendert')
        except Exception as x:   # noqa: BLE001
            _prot('MITZIEHEN Integration liess sich nicht laden: %s' % type(x).__name__)
            if n in (1, MELDEN_AB):   # danach nicht mehr: wer die Nachricht wegklickt, hat sie gelesen
                await self.sagen(T_LADEN % soll if n == MELDEN_AB else None)

    async def _neustart(self, platte: str) -> None:
        if not self.start_faellig(platte):
            return
        for _ in range(max(1, RUHE_S // 5)):
            if self.laeuft_was():
                return   # der naechste Takt sieht wieder nach
            await asyncio.sleep(5)
        if self.nie():
            return
        if neuer(platte, self.merk['hoechste']):
            self.merk['hoechste'] = platte
        self.merk['neustart'] = {'fuer': platte}
        n = await self.zaehlen('start %s' % platte)
        await self.sagen(T_LAEUFT)
        _prot('MITZIEHEN Neustart von Home Assistant fuer %s, Versuch %d' % (platte, n))
        try:
            await self.hass.services.async_call('homeassistant', 'restart', {}, blocking=True)
        except Exception as x:   # noqa: BLE001
            _prot('MITZIEHEN Neustart ging nicht: %s' % type(x).__name__)
            await self.sagen(T_START)


def _prot(text: str) -> None:
    from .gesicht import _prot as p
    p(text)


async def starten(hass, entry) -> None:
    """nach dem Gesicht, nur am Eintrag mit Motor"""
    from homeassistant.core import callback
    from homeassistant.helpers.event import async_track_time_interval
    from homeassistant.helpers.start import async_at_started
    from homeassistant.loader import async_get_integration
    from .gesicht import DOMAIN
    k = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if not MITZIEHEN or k is None:
        return
    if GELADEN not in hass.data:
        hass.data[GELADEN] = str((await async_get_integration(hass, DOMAIN)).version)
    m = Mitziehen(hass, k)

    @callback
    def _zu() -> None:
        m.zu = True
    entry.async_on_unload(_zu)
    await m.anfang()

    @callback
    def _los(_hass=None) -> None:   # erst, wenn Home Assistant ganz oben ist: davor verpufft ein Neustart ohne Fehler
        entry.async_on_unload(async_track_time_interval(hass, m.lauf, dt.timedelta(seconds=TAKT_S), cancel_on_shutdown=True))
    entry.async_on_unload(async_at_started(hass, _los))


async def entfernen(hass) -> None:
    from homeassistant.helpers.storage import Store
    await Store(hass, STORE_FASSUNG, STORE_KEY).async_remove()
