# -*- coding: ascii -*-
"""umbenannt.py -- UMBENANNT_V1 (24.12.2026): heisst ein Messwert in Home Assistant anders, findet die App ihn von selbst wieder.

Jede Entity mit Eintrag im Verzeichnis hat eine feste Kennung (id), die das Umbenennen uebersteht. Hier steht je Name, den der Standort der App nennt, diese Kennung.
Liegt sie unter einem anderen Namen, bekommt die App alle neuen Namen in einem Zug (POST /api/v1/standort aktion umbenannt), danach der Entwurf der Einrichtung.
Wann: RUHIG_S nach der letzten Umbenennung (wer aufraeumt, benennt oft mehrere um), nach dem Laden und alle ALLE_S -- so faellt auch auf, was geschah, waehrend
Home Assistant oder die App nicht lief, und was nach "Zurueckholen" wieder den alten Namen traegt.
Nur sensor und binary_sensor tauscht die App selbst (basis.anlage.umbenannt_plan). Schalter und Regler nennt eine Benachrichtigung: dort haengt gemerkt, worauf zurueckzustellen ist.
Traegt inzwischen etwas anderes den alten Namen, bleibt die App bei diesem Namen (so tauscht man in Home Assistant ein Geraet) und sagt es -- auch wenn zwei Messwerte der App ihre Namen
tauschen. So darf jeder Auftrag zweimal kommen: geht die Antwort der App verloren, sieht der naechste Abgleich am Standort, dass er ankam (unterwegs), und sagt es dann.
Ohne Eintrag im Verzeichnis (manche Vorlagen in YAML) oder nach einem neu angelegten Geraet gibt es keine Kennung: dann meldet die App wie bisher, dass der Wert fehlt.
Dienste, die dieser Teil ruft: keine ausser der Benachrichtigung in Home Assistant. Schalter UMBENANNT (Rueckweg unten)."""
from __future__ import annotations

import asyncio
import datetime as dt
import json
import os
from typing import Any

UMBENANNT = True   # Rueckweg: sed -i 's/^UMBENANNT = True/UMBENANNT = False/' umbenannt.py (Integration neu laden)
RUHIG_S = 30
ALLE_S = 900
STORE_KEY, STORE_FASSUNG = 'energiesteuerung.umbenannt', 1
MELDUNG = 'energiesteuerung_umbenannt'
VON = 'Home Assistant'
T_TITEL = 'Neuer Name in Home Assistant'
T_GUT = 'Die App hat den neuen Namen \u00fcbernommen:'
T_STELLT = ('Bei Schaltern und Reglern \u00fcbernimmt die App den neuen Namen nicht von selbst. Bitte w\u00e4hle sie auf der Seite '
            '\u201eEinrichtung\u201c neu aus. Bis dahin bleibt das Ger\u00e4t so, wie es gerade steht:')
T_BELEGT = 'Diese neuen Namen benutzt die App schon f\u00fcr etwas anderes. Bitte sieh auf der Seite \u201eEinrichtung\u201c nach, was sie lesen soll:'
T_FREMD = ('Den alten Namen tr\u00e4gt jetzt ein anderer Messwert, die App liest ihn weiter unter diesem Namen. Meinst du den umbenannten, w\u00e4hle ihn auf der Seite '
           '\u201eEinrichtung\u201c aus:')


def faellig(namen: set[str], merk: dict[str, str], name_id: dict[str, str], ohne_id: set[str] | None = None) -> tuple[dict[str, str], dict[str, str], dict[str, str]]:
    """rein. namen: was Standort und Entwurf nennen; merk: {name: Kennung}; name_id: das Verzeichnis jetzt; ohne_id: Zustaende ohne Eintrag im Verzeichnis.
    -> ({alt: neu}, merk mit allem, was dazugelernt ist, {alt: neu}, wo jetzt etwas anderes den alten Namen traegt)."""
    id_name = {i: n for n, i in name_id.items()}
    neu, fremd, m = {}, {}, dict(merk)
    for e in sorted(namen):
        war, ist = merk.get(e), name_id.get(e)
        if war is None or war not in id_name:   # noch nicht gemerkt, oder das alte Geraet gibt es nicht mehr: es zaehlt, was heute so heisst
            if ist is not None:
                m[e] = ist
        elif ist != war:
            if ist is None and e not in (ohne_id or ()):   # der Name ist frei
                neu[e] = id_name[war]
            else:
                fremd[e] = id_name[war]
                if ist is not None:
                    m[e] = ist
                else:
                    del m[e]
    return neu, m, fremd


def nach_tausch(merk: dict[str, str], getauscht: dict[str, str], namen: set[str], name_id: dict[str, str]) -> dict[str, str]:
    """rein: merk nach dem Tausch. Der alte Name bleibt stehen, solange es die Kennung gibt: "Zurueckholen" bringt ihn zurueck in den Standort."""
    m = dict(merk)
    m.update({n: merk[a] for a, n in getauscht.items() if a in merk})
    da = set(name_id.values()); jetzt = (namen - set(getauscht)) | set(getauscht.values())
    return {e: i for e, i in m.items() if e in jetzt or i in da}


def text(gut: dict[str, str], offen: dict[str, str], neu: dict[str, str], fremd: dict[str, str]) -> str:
    """rein: die Benachrichtigung"""
    L = []
    for t, d in ((T_GUT, gut), (T_STELLT, {a: neu[a] for a, g in offen.items() if g != 'belegt' and a in neu}), (T_BELEGT, {a: neu[a] for a, g in offen.items() if g == 'belegt' and a in neu}), (T_FREMD, fremd)):
        if d:
            L.append(t + '\n' + '\n'.join('- `%s` hei\u00dft jetzt `%s`' % x for x in sorted(d.items())))
    return '\n\n'.join(L)


def entwurf_namen(conf_pfad: str) -> set[str]:
    """im Executor: was der Entwurf der Einrichtung nennt (leer ohne Entwurf)"""
    from .basis import anlage as A
    from .gesicht import entwurf_lesen
    E, _um = entwurf_lesen(conf_pfad)
    return A.namen_im_standort(E) if E is not None else set()


def entwurf_tauschen(conf_pfad: str, namen: dict[str, str]) -> bool:
    """im Executor: die neuen Namen auch im Entwurf, sonst braechte das naechste Konfigurieren die alten zurueck. Die Zeit der Datei bleibt: an ihr sieht der Dialog, ob der Entwurf schon
    uebernommen ist. -> geschrieben"""
    from .basis import anlage as A
    from .entwurf import DATEI_ENTWURF, ziel_ordner
    from .gesicht import entwurf_lesen
    E, um = entwurf_lesen(conf_pfad)
    if E is None:
        return False
    gut, _offen = A.umbenannt_plan(A.namen_im_standort(E, True), namen)
    if not gut:
        return False
    p = os.path.join(ziel_ordner(conf_pfad), DATEI_ENTWURF)
    tmp = p + '.umbenannt%d' % os.getpid()
    try:
        with open(tmp, 'x', encoding='utf-8') as f:
            f.write(json.dumps(A.umbenannt(E, gut), ensure_ascii=False, indent=1) + '\n')
        os.utime(tmp, (um, um))
        os.replace(tmp, p)
    finally:
        if os.path.lexists(tmp):
            os.unlink(tmp)
    return True


class Namen:
    """haelt die Kennungen und gleicht ab"""

    def __init__(self, hass) -> None:
        from homeassistant.helpers.storage import Store
        self.hass = hass
        self.store = Store(hass, STORE_FASSUNG, STORE_KEY)
        self.merk: dict[str, str] | None = None
        self.gesagt: dict[str, str] = {}   # {alt: neu}, was die Benachrichtigung schon als offen genannt hat
        self.unterwegs: dict[str, str] = {}   # {alt: neu}, was an die App ging und noch ohne Antwort ist
        self.gesichert: dict[str, Any] = {}
        self.sperre = asyncio.Lock()
        self.ruhe = None

    async def laden(self) -> None:
        d = await self.store.async_load()
        g = lambda k: {a: b for a, b in d[k].items() if isinstance(a, str) and isinstance(b, str)} if isinstance(d, dict) and isinstance(d.get(k), dict) else {}
        self.merk, self.gesagt, self.unterwegs = g('ids'), g('gesagt'), g('unterwegs')
        self.gesichert = self._stand()

    def _stand(self) -> dict[str, Any]:
        return {'ids': self.merk, 'gesagt': self.gesagt, 'unterwegs': self.unterwegs}

    async def _sichern(self) -> None:
        if self._stand() != self.gesichert:
            self.gesichert = self._stand()
            await self.store.async_save(self.gesichert)

    async def abgleichen(self) -> dict[str, Any]:
        """-> {gut, offen, fremd}; wirft nie"""
        from homeassistant.exceptions import HomeAssistantError
        from homeassistant.helpers import entity_registry as er
        from . import gesicht as G
        leer = {'gut': {}, 'offen': {}, 'fremd': {}}
        async with self.sperre:
            try:
                if self.merk is None:
                    await self.laden()
                st = await G.standort_holen(self.hass)
                if not st.get('ok') or 'umbenannt' not in (st.get('kann') or ()) or not isinstance(st.get('entities'), list):
                    return leer
                app = {x for x in st['entities'] if isinstance(x, str)}
                conf = self.hass.config.path()
                namen = app | await self.hass.async_add_executor_job(entwurf_namen, conf)
                name_id = {e.entity_id: e.id for e in er.async_get(self.hass).entities.values()}
                an = {a: n for a, n in self.unterwegs.items() if a in self.merk and a not in app and n in app}   # angekommen, nur die Antwort ging verloren
                merk = {**self.merk, **{n: self.merk[a] for a, n in an.items()}}
                neu, m, fremd = faellig(namen, merk, name_id, {e for e in namen if e not in name_id and self.hass.states.get(e) is not None})
                offen = {a: 'stellt' for a, n in neu.items() if self.gesagt.get(a) == n and a.split('.')[0] not in ('sensor', 'binary_sensor')}   # schon gesagt, die App sagt wieder nein
                gut = {a: n for a, n in neu.items() if a not in offen}
                an_app = {a: n for a, n in gut.items() if a in app}
                if an_app:
                    self.unterwegs = an_app
                    await self._sichern()
                    a = await G.motor_befehl(self.hass, G.PFAD_STANDORT, {'aktion': 'umbenannt', 'namen': an_app, 'von': VON})
                    if a.get('ok') is not True:   # belegt, wartet auf den Neustart, neuer Befund: beim naechsten Mal wieder
                        G.LOGGER.warning('Umbenannt: die App uebernimmt %d neue Namen gerade nicht -- %s', len(an_app), str(a.get('grund'))[:200])
                        self.unterwegs = {}
                        await self._sichern()
                        return leer
                    offen.update({x: str(g) for x, g in (a.get('offen') or {}).items() if x in an_app})
                    gut = {a_: n for a_, n in neu.items() if a_ not in offen}
                gut = {**an, **gut}
                if gut:
                    await self.hass.async_add_executor_job(entwurf_tauschen, conf, gut)
                self.merk = nach_tausch(m, gut, namen, name_id)
                sagen = {a_: n for a_, n in gut.items() if a_ in app or a_ in an}, {a_: n for a_, n in fremd.items() if a_ in app}
                neues = any(sagen) or any(self.gesagt.get(x) != neu[x] for x in offen)
                self.gesagt = {x: neu[x] for x in offen}
                self.unterwegs = {}
                await self._sichern()
                if neues:   # eine Benachrichtigung fuer alles, was noch offen ist: die neue ersetzt die alte
                    from homeassistant.components import persistent_notification
                    persistent_notification.async_create(self.hass, text(sagen[0], offen, neu, sagen[1]), T_TITEL, MELDUNG)
                return {'gut': gut, 'offen': offen, 'fremd': fremd}
            except (HomeAssistantError, OSError, ValueError) as x:
                G.LOGGER.warning('Umbenannt: Abgleich nicht moeglich (%s: %s)', type(x).__name__, str(x)[:160])
            except Exception:   # noqa: BLE001 -- ein Fehler hier kostet nie die Integration
                G.LOGGER.exception('Umbenannt: Abgleich gescheitert')
            return leer


async def starten(hass, entry) -> None:
    """nach dem Gesicht, nur am Eintrag mit Motor"""
    from homeassistant.core import HassJob, callback
    from homeassistant.helpers import entity_registry as er
    from homeassistant.helpers.event import async_call_later, async_track_time_interval
    from .gesicht import DOMAIN
    if not UMBENANNT or entry.entry_id not in hass.data.get(DOMAIN, {}):
        return
    N = Namen(hass)
    hass.data[DOMAIN][entry.entry_id].namen = N

    async def _lauf(_jetzt=None) -> None:
        N.ruhe = None
        await N.abgleichen()

    async def _alle(_jetzt=None) -> None:
        if N.ruhe is None:   # sonst kommt gleich einer
            await N.abgleichen()

    @callback
    def _bald() -> None:
        if N.ruhe is not None:
            N.ruhe()
        N.ruhe = async_call_later(hass, RUHIG_S, HassJob(_lauf, 'Umbenannt', cancel_on_shutdown=True))

    @callback
    def _gehoert(ev) -> None:
        if ev.data.get('action') == 'update' and ev.data.get('old_entity_id'):
            _bald()

    @callback
    def _aus() -> None:
        if N.ruhe is not None:
            N.ruhe()
            N.ruhe = None

    entry.async_on_unload(hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, _gehoert))
    entry.async_on_unload(async_track_time_interval(hass, _alle, dt.timedelta(seconds=ALLE_S), cancel_on_shutdown=True))
    entry.async_on_unload(_aus)
    _bald()


async def entfernen(hass) -> None:
    from homeassistant.helpers.storage import Store
    await Store(hass, STORE_FASSUNG, STORE_KEY).async_remove()
