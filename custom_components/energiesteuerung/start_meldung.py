# -*- coding: ascii -*-
"""start_meldung.py -- START_MELDUNG_V1 (22.12.2026, Zusage an den Betreiber): hat die App ein Haushaltsgeraet von sich aus uebernommen (es stand
startbereit da, niemand hat es angemeldet), sagt sie es aufs Handy: "PowerWash, startet etwa 02:30 Uhr, fertig bis 06:00 Uhr" mit dem Knopf
"Nicht starten".

Warum: der Fernstart bleibt am Geraet dauerhaft an. Ohne diese Nachricht merkte niemand, dass die App den Start uebernommen hat.
Woher: geraete.<stellweg>.anmeldung {seit, von 'erkannt'} und .einmal {phase, geplant, fertig_bis, programm} aus dem Zustand des Motors (Koordinator).
STECKER_V1: am Stecker mit erkanntem Start haelt die App die Maschine an, abmelden laesst sie sofort laufen: der Knopf heisst dann "Jetzt starten".
UNBEREIT_V1: ist das wartende Geraet nicht mehr startbereit (ausgeschaltet, Fernstart aus, Tuer offen), sagt sie es (hoechstens zweimal je Anmeldung).
PLAN_FOLGT_V1: verschiebt sich der Start um NEU_AB_S oder aendert sich 'fertig bis', nennt dieselbe Nachricht die neue Zeit, ohne Ton.
SOFORT_V1 (23.12.2026, Wunsch: ohne Wartezeit): die Nachricht kommt mit der Uebernahme, auch wenn der Plan die Startzeit noch nicht nennt; die Zeit folgt in
derselben Nachricht, ohne Ton.
GLEICH_V1: der Horcher hoert auf die Sensoren, die der Motor je Geraet mit Fernstart nennt (geraete.<sw>.horcht: Status, Programm, Tuer, Fernstart). Haben sie sich
geaendert und kurz nicht mehr bewegt, bittet er den Motor nachzusehen (POST /api/v1/nachsehen) und holt den Zustand einige Male gleich. Er entscheidet nichts.
FRIST_WEITER_V1: hat der Motor die naechste Frist genommen (anmeldung.frist_statt), sagt die Nachricht, welche nicht mehr zu schaffen war.
Regeln (meldungen(), rein): je Anmeldung hoechstens eine Nachricht mit Ton; wer sich selbst
angemeldet hat, bekommt keine; laeuft das Geraet oder ist die Anmeldung weg, verschwindet die Nachricht (ihr Knopf gilt dann nicht mehr).
Knopf: Ereignis mobile_app_notification_action -> POST /api/v1/anmeldung {an: false} ueber gesicht.motor_befehl, nur solange genau diese Anmeldung
noch wartet; danach eine Antwort aufs Handy. Ist das Geraet auch im Popup angemeldet, wartet es trotzdem weiter: das sagt eine zweite Nachricht.
Dienste, die nur dieser Teil ruft: notify.<melder_ziele> (die unter Meldungen gewaehlten Handys); ohne Handy eine Benachrichtigung in Home Assistant.
Schalter START_MELDUNG (Rueckweg unten)."""
from __future__ import annotations

import asyncio
import datetime as dt
import time
from typing import Any

try:
    from homeassistant.core import callback
except ImportError:   # die reinen Regeln laufen auch ohne Home Assistant
    def callback(f):   # type: ignore[no-redef]
        return f

START_MELDUNG = True   # Rueckweg: sed -i 's/^START_MELDUNG = True/START_MELDUNG = False/' start_meldung.py (Integration neu laden)
SOFORT = True          # SOFORT_V1. Rueckweg: sed -i 's/^SOFORT = True/SOFORT = False/' start_meldung.py (dann wartet sie bis WARTE_S auf die Startzeit)
GLEICH = True          # GLEICH_V1. Rueckweg: sed -i 's/^GLEICH = True/GLEICH = False/' start_meldung.py (dann alles im Takt der Abfrage)
PFAD_NACHSEHEN = '/api/v1/nachsehen'
RUHIG_S = 3            # GLEICH_V1: so lange muessen die Sensoren still stehen (am Geraet waehlt man oft durch mehrere Programme)
SCHLAF = ('off', 'power_off', 'inactive', 'standby', 'sleep', 'unavailable', 'unknown')   # GLEICH_V1: so steht der Status, bevor ein Geraet angeht
WACH_S = 20            # GLEICH_V1: eben eingeschaltet zeigt ein Geraet vielleicht noch das alte Programm: erst danach nachsehen
HOLEN_S, HOLEN_MAL = 2, 8   # GLEICH_V1: so oft und so dicht den Zustand holen, bis die Uebernahme dasteht
WARTE_S = 600          # so lange wartet die Nachricht auf die Startzeit aus dem Plan
AB_PRUEF_S = 180       # so lange nach "Nicht starten" darf das Geraet noch als wartend dastehen, bevor die Nachricht zum Popup kommt
STORE_KEY = 'energiesteuerung.start_meldung'
STORE_FASSUNG = 1
UNBEREIT_MAX = 2       # je Anmeldung
NEU_AB_S = 1800        # PLAN_FOLGT_V1: um so viel verschiebt sich die Startzeit, bis die Nachricht die neue nennt (0: nie)
KNOPF = 'DEWO_NICHT_STARTEN'
EREIGNIS = 'mobile_app_notification_action'
NAMEN = {'power_wash': 'PowerWash', 'comfort_wash': 'ComfortWash', 'comfort_wash_plus': 'ComfortWash+', 'extra_quiet': 'ExtraLeise', 'solar_save': 'SolarSpar',
         'intensive': 'Intensiv', 'hygiene': 'Hygiene', 'gentle': 'Schonen', 'eco': 'Eco', 'automatic': 'Automatic'}


def _jetzt() -> float:
    """die Uhr (eine Stelle; Tests stellen sie)"""
    return time.time()


def _ts(x: Any) -> float | None:
    try:
        t = dt.datetime.fromisoformat(x)
    except (TypeError, ValueError):
        return None
    return t.timestamp() if t.tzinfo is not None else None


def programm_text(p: Any) -> str | None:
    if not isinstance(p, str) or not p.strip():
        return None
    return NAMEN.get(p, p.replace('_', ' ').strip().capitalize())[:40]


def zeit_text(t: float, jetzt: float, tz: Any = None) -> str:
    d, j = dt.datetime.fromtimestamp(t, tz), dt.datetime.fromtimestamp(jetzt, tz)   # tz: die Zeitzone von Home Assistant, nicht die des Containers
    n = (d.date() - j.date()).days
    return '%s%s Uhr' % ('' if n == 0 or (n == 1 and d.hour < 12) else ('morgen ' if n == 1 else d.strftime('%d.%m. ')), d.strftime('%H:%M'))


def text(e: dict[str, Any], jetzt: float, tz: Any = None) -> str:
    """'PowerWash, startet etwa 02:30 Uhr, fertig bis 06:00 Uhr' -- nur, was bekannt ist"""
    m = e.get('einmal') or {}
    g, f = _ts(m.get('geplant')), _ts(m.get('fertig_bis'))
    wann = 'l\u00e4uft jetzt' if m.get('phase') == 'laeuft' else ('startet jetzt' if g and g <= jetzt + 120 else ('startet etwa %s' % zeit_text(g, jetzt, tz) if g else 'startet zur g\u00fcnstigsten Zeit'))
    L = [programm_text(m.get('programm')), wann, 'fertig bis %s' % zeit_text(f, jetzt, tz) if f else None]
    s = ', '.join(x for x in L if x)
    a = e.get('anmeldung') if isinstance(e.get('anmeldung'), dict) else {}
    st, fb = _ts(a.get('frist_statt')), _ts(a.get('frist'))
    if st and f and fb is not None and abs(fb - f) < 60:   # nicht, wenn im Popup eine andere Zeit steht
        s += ' (bis %s war nicht mehr zu schaffen)' % zeit_text(st, jetzt, tz)
    return s[:1].upper() + s[1:]


def _zeiten(e: dict[str, Any]) -> list[float | None]:
    m = e.get('einmal') or {}
    return [_ts(m.get('geplant')), _ts(m.get('fertig_bis'))]


def _prog(e: dict[str, Any]) -> Any:
    return (e.get('einmal') or {}).get('programm')


def _verschoben(alt: Any, neu: list[float | None]) -> bool:
    """PLAN_FOLGT_V1: nennt die Nachricht (alt) eine andere Zeit als der Plan (neu)? Ist die Startzeit gerade unbekannt, bleibt die alte stehen."""
    if not NEU_AB_S or not isinstance(alt, list) or len(alt) != 2 or neu[0] is None:
        return False
    return alt[0] is None or abs(neu[0] - alt[0]) >= NEU_AB_S or (neu[1] is not None and alt[1] is not None and abs(neu[1] - alt[1]) >= 60)


def wartet(e: Any) -> str | None:
    """-> 'seit' der Anmeldung, die die App selbst angelegt hat und die noch auf ihren Start wartet; sonst None"""
    a = e.get('anmeldung') if isinstance(e, dict) else None
    m = e.get('einmal') if isinstance(e, dict) else None
    if not isinstance(a, dict) or not isinstance(m, dict) or a.get('von') != 'erkannt' or m.get('phase') != 'wartet' or e.get('scharf') is not True:
        return None
    return a['seit'] if _ts(a.get('seit')) is not None else None


def meldungen(L: dict[str, dict[str, Any]], merk: dict[str, Any], jetzt: float, tz: Any = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """rein: Geraete {id: Eintrag} + Merker {id: {seit, offen, ab}} -> (Aktionen, neuer Merker). Aktion {art: start|weg|popup, id, seit?, titel?, text?}."""
    a: list[dict[str, Any]] = []
    neu = {i: dict(m) for i, m in merk.items() if isinstance(m, dict)}
    for i, e in L.items():
        m = neu.get(i) or {}
        s = wartet(e)
        if s is not None and m.get('seit') != s:
            da = _ts((e.get('einmal') or {}).get('geplant')) is not None
            if SOFORT or da or jetzt - (_ts(s) or jetzt) >= WARTE_S:
                a.append({'art': 'start', 'id': i, 'seit': s, 'titel': '%s startet von allein' % _name(e, i), 'text': text(e, jetzt, tz)})
                neu[i] = {'seit': s, 'offen': True, 'zeiten': _zeiten(e), 'prog': _prog(e)}
        elif s is not None and bool(e['einmal'].get('unbereit')) != bool(m.get('unbereit')) and (m.get('unbereit') or (m.get('n') or 0) < UNBEREIT_MAX):   # UNBEREIT_V1
            if m.get('unbereit'):   # wieder da: die Nachricht mit der Startzeit steht wieder
                a.append({'art': 'start', 'id': i, 'seit': s, 'titel': '%s startet von allein' % _name(e, i), 'text': text(e, jetzt, tz)})
                neu[i] = dict(m, unbereit=False, offen=True, zeiten=_zeiten(e), prog=_prog(e))
            else:
                a.append({'art': 'unbereit', 'id': i, 'titel': '%s ist nicht mehr startbereit' % _name(e, i),
                          'text': _unbereit_text(e, jetzt, tz)})
                neu[i] = dict(m, unbereit=True, offen=True, n=(m.get('n') or 0) + 1)
        elif s is not None and m.get('offen') and not m.get('unbereit') and (_verschoben(m.get('zeiten'), _zeiten(e)) or (m.get('prog') and _prog(e) and m['prog'] != _prog(e))):   # PLAN_FOLGT_V1; am Geraet umgewaehlt
            a.append({'art': 'start', 'id': i, 'seit': s, 'leise': True, 'titel': '%s startet von allein' % _name(e, i), 'text': text(e, jetzt, tz)})
            neu[i] = dict(m, zeiten=_zeiten(e), prog=_prog(e))
        elif s is None and _gerade_gestartet(e, jetzt) and m.get('seit') != e['anmeldung']['seit']:   # der Plan sagte sofort jetzt: wenigstens Bescheid
            a.append({'art': 'start', 'id': i, 'seit': None, 'titel': '%s ist gestartet' % _name(e, i), 'text': text(e, jetzt, tz)})
            neu[i] = {'seit': e['anmeldung']['seit'], 'offen': False}
        elif s is None and m.get('offen') and (m.get('zeiten') or [0])[0] is None and _gerade_gestartet(e, jetzt) and m.get('seit') == e['anmeldung']['seit']:   # SOFORT_V1: angesagt ohne Startzeit, und der Plan sagte sofort jetzt
            a.append({'art': 'start', 'id': i, 'seit': None, 'leise': True, 'titel': '%s ist gestartet' % _name(e, i), 'text': text(e, jetzt, tz)})
            neu[i] = dict(m, offen=False)
        elif s is None and m.get('offen') and _vorbei(e, m.get('seit')):
            a.append({'art': 'weg', 'id': i})
            m = neu[i] = dict(m, offen=False)
        o = (e.get('einmal') or {}).get('ohne_lauf') if e.get('scharf') is True and isinstance(e.get('anmeldung'), dict) else None
        if o and (neu.get(i) or {}).get('ohne') != o:   # OHNE_LAUF_V1, auch wenn er selbst angemeldet hat
            a.append({'art': 'ohne_lauf', 'id': i, 'titel': '%s ist nicht angelaufen' % _name(e, i), 'text': 'Der Strom ist an, die Maschine l\u00e4uft aber nicht. Bitte am Ger\u00e4t starten, die App h\u00e4lt sie dann nicht an.'
                      if stecker(e) else 'Der Start ist gesendet, das Ger\u00e4t l\u00e4uft aber nicht. Bitte am Ger\u00e4t nachsehen.'})
            m = neu[i] = dict(neu.get(i) or {}, ohne=o, ohne_da=True)
        elif not o and (neu.get(i) or {}).get('ohne_da') and (e.get('einmal') or {}).get('phase') == 'laeuft':   # sie laeuft doch
            a.append({'art': 'weg', 'id': i})
            m = neu[i] = dict(neu[i], ohne_da=False)
        if m.get('ab') is not None and jetzt - m['ab'] >= AB_PRUEF_S:
            if (e.get('einmal') or {}).get('phase') == 'wartet' and not e.get('anmeldung'):
                a.append({'art': 'popup', 'id': i, 'titel': '%s ist noch angemeldet' % _name(e, i),
                          'text': 'Im Popup des Ger\u00e4ts steht noch eine Anmeldung. Bitte dort abmelden, sonst %s.' % ('wartet es weiter' if stecker(e) else 'startet es')})
            neu[i] = {k: v for k, v in neu[i].items() if k != 'ab'}
    return a, neu


def _unbereit_text(e: dict[str, Any], jetzt: float, tz: Any = None) -> str:
    g = _ts((e.get('einmal') or {}).get('geplant'))
    return ('Vielleicht hat es sich ausgeschaltet, dann kann die App es nicht starten. Bitte %s noch einmal Programm und Fernstart einschalten und die T\u00fcr schlie\u00dfen '
            'oder es gleich selbst starten.' % ('kurz vor %s' % zeit_text(g, jetzt, tz) if g and g > jetzt + 1800 else 'jetzt'))


def _vorbei(e: dict[str, Any], seit: Any) -> bool:
    """laeuft, fertig oder diese Anmeldung ist weg -- nicht, wenn nur gerade ein Feld fehlt"""
    a, m = e.get('anmeldung'), e.get('einmal')
    return not isinstance(a, dict) or a.get('seit') != seit or (isinstance(m, dict) and m.get('phase') in ('laeuft', 'fertig'))


def _gerade_gestartet(e: dict[str, Any], jetzt: float) -> bool:
    a, m = e.get('anmeldung'), e.get('einmal')
    st = _ts(m.get('start')) if isinstance(m, dict) and m.get('phase') == 'laeuft' else None
    return isinstance(a, dict) and a.get('von') == 'erkannt' and _ts(a.get('seit')) is not None and e.get('scharf') is True and st is not None and 0 <= jetzt - st < WARTE_S


def stecker(e: Any) -> bool:
    return isinstance(e, dict) and e.get('modus') == 'start_planen'


def _name(e: dict[str, Any], i: str) -> str:
    n = e.get('name')
    return n.strip()[:40] if isinstance(n, str) and n.strip() else i


def knopf(i: str, seit: str) -> str:
    return '%s|%s|%s' % (KNOPF, i, seit)


def knopf_lesen(x: Any) -> tuple[str, str] | None:
    p = x.split('|') if isinstance(x, str) else []
    return (p[1], p[2]) if len(p) == 3 and p[0] == KNOPF and p[1] and p[2] else None


# ---------------------------------------------------------------- HA
class StartMelder:
    """je Eintrag einer: hoert auf den Koordinator und auf den Knopf der Nachricht"""

    def __init__(self, hass: Any, entry: Any, k: Any) -> None:
        self.hass, self.entry, self.k = hass, entry, k
        self.merk: dict[str, Any] = {}
        self.store: Any = None
        self._lock = asyncio.Lock()   # Takt und Knopf nie zugleich: sonst ueberschreibt der eine den Merker des anderen
        self._wartet = False
        self._wieder: dict[str, float] = {}   # Geraet -> erst ab hier wieder aufs Handy (kein Handy erreichbar)

    async def starten(self) -> None:
        from homeassistant.helpers.storage import Store
        self.store = Store(self.hass, STORE_FASSUNG, STORE_KEY)
        try:
            x = await self.store.async_load()
            self.merk = x if isinstance(x, dict) else {}
        except Exception:   # noqa: BLE001 -- kaputter Speicher: leer (eine Nachricht kommt hoechstens einmal doppelt)
            self.merk = {}
        self.entry.async_on_unload(self.k.async_add_listener(self._neu))
        self.entry.async_on_unload(self.hass.bus.async_listen(EREIGNIS, self._knopf))
        self._neu()

    def _neu(self) -> None:
        if not self._wartet:
            self._wartet = True
            self.entry.async_create_task(self.hass, self.takt(), 'energiesteuerung_start_meldung')

    def _liste(self) -> dict[str, dict[str, Any]]:
        from .gesicht import geraete_liste
        return geraete_liste(self.k.data)[0] or {}

    async def takt(self) -> None:
        async with self._lock:
            self._wartet = False
            if getattr(self.k, 'last_update_success', False):   # ohne frischen Stand bleibt alles, wie es ist
                await self._takt()

    async def _takt(self) -> None:
        from homeassistant.util import dt as dt_util
        try:
            akt, neu = meldungen(self._liste(), self.merk, _jetzt(), dt_util.get_default_time_zone())
            for x in akt:
                if x['art'] == 'start':
                    if _jetzt() < self._wieder.get(x['id'], 0.0):
                        self._nochmal(neu, x)
                    elif not await self._senden(x['id'], x['titel'], x['text'], x['seit'], notiz=True, leise=bool(x.get('leise'))):
                        self._nochmal(neu, x)   # kein Handy erreicht: in WARTE_S noch einmal
                        self._wieder[x['id']] = _jetzt() + WARTE_S
                elif x['art'] == 'weg':
                    await self._weg(x['id'])
                elif x['art'] in ('popup', 'unbereit', 'ohne_lauf'):
                    await self._senden(x['id'], x['titel'], x['text'], notiz=True)
            if neu != self.merk:
                self.merk = neu
                await self.store.async_save(self.merk)
        except Exception as x:   # noqa: BLE001 -- nie aus dem Hoerer
            _prot('START_MELDUNG Fehler %s: %s' % (type(x).__name__, str(x)[:160]))

    def _nochmal(self, neu: dict[str, Any], x: dict[str, Any]) -> None:
        """nicht zugestellt: die erste Nachricht kommt ganz neu, eine leise Aenderung behaelt den alten Merker"""
        if x.get('leise') and x['id'] in self.merk:
            neu[x['id']] = self.merk[x['id']]
        else:
            neu.pop(x['id'], None)

    def _gewaehlt(self) -> bool:
        from .melder import OPTION_ZIELE
        return bool((self.entry.options or {}).get(OPTION_ZIELE))

    def _ziele(self) -> list[str]:
        from .melder import OPTION_ZIELE, ziele_pruefen
        return ziele_pruefen((self.entry.options or {}).get(OPTION_ZIELE), set((self.hass.services.async_services_for_domain('notify') or {}).keys()))[0]

    async def _senden(self, i: str, titel: str, txt: str, seit: str | None = None, notiz: bool = False, leise: bool = False) -> bool:
        """-> True, wenn mindestens ein Handy die Nachricht annahm oder keines gewaehlt ist; notiz: dazu in Home Assistant (dort ohne Knopf)"""
        tag = 'energiesteuerung_start_%s' % i
        daten: dict[str, Any] = {'tag': tag}
        if leise:   # PLAN_FOLGT_V1: Android bzw. iPhone ohne Ton
            daten.update(alert_once=True, push={'interruption-level': 'passive'})
        if seit:
            st = stecker(self._liste().get(i))
            daten['actions'] = [{'action': knopf(i, seit), 'title': 'Jetzt starten' if st else 'Nicht starten'}]
        zl, gut = self._ziele(), 0
        for n in zl:
            try:
                await self.hass.services.async_call('notify', n, {'title': titel, 'message': txt, 'data': daten}, blocking=True)
                gut += 1
            except Exception as x:   # noqa: BLE001 -- ein Handy faellt aus, die anderen bekommen es trotzdem
                _prot('START_MELDUNG %s nicht zugestellt: %s' % (n, type(x).__name__))
        if notiz or not zl:   # immer dazu: ob ein Handy sie wirklich zeigt, erfaehrt Home Assistant nicht
            await self.hass.services.async_call('persistent_notification', 'create', {'notification_id': tag, 'title': titel, 'message': txt + (
                ('. Soll es sofort laufen, bitte im Ger\u00e4t auf \u201eabmelden\u201c dr\u00fccken.' if st else '. Soll es nicht starten, bitte im Ger\u00e4t auf \u201eabmelden\u201c dr\u00fccken.') if seit else '')}, blocking=True)
        _prot('START_MELDUNG %s: %s (%d von %d Handys)' % (i, txt, gut, len(zl)))
        return bool(gut or not self._gewaehlt())

    async def _weg(self, i: str) -> None:
        tag = 'energiesteuerung_start_%s' % i
        for n in self._ziele():
            try:
                await self.hass.services.async_call('notify', n, {'message': 'clear_notification', 'data': {'tag': tag}}, blocking=True)
            except Exception:   # noqa: BLE001
                pass
        await self._notiz_weg(i)

    async def _notiz_weg(self, i: str) -> None:
        await self.hass.services.async_call('persistent_notification', 'dismiss', {'notification_id': 'energiesteuerung_start_%s' % i}, blocking=True)

    async def _knopf(self, ereignis: Any) -> None:
        g = knopf_lesen((ereignis.data or {}).get('action'))
        if g is not None:
            async with self._lock:
                await self._abmelden(*g)

    async def _abmelden(self, i: str, seit: str) -> None:
        from .gesicht import PFAD_ANMELDUNG, motor_befehl
        e = self._liste().get(i)
        if e is None:   # noch kein Stand (Home Assistant startet gerade)
            await self._senden(i, 'Nicht starten', 'Die Steuerung antwortet gerade nicht. Bitte gleich noch einmal dr\u00fccken oder die T\u00fcr \u00f6ffnen.', seit)
            return
        if _vorbei(e, seit):
            await self._senden(i, _name(e or {}, i), 'Zu sp\u00e4t oder schon erledigt: Dieser Start wartet nicht mehr. Bitte am Ger\u00e4t nachsehen.')
            return
        try:
            r = await motor_befehl(self.hass, PFAD_ANMELDUNG, {'stellweg': e['stellweg'], 'an': False, 'von': 'Handy'})
            ok, gr = r.get('ok') is not False, r.get('grund') or r.get('fehler')
        except Exception as x:   # noqa: BLE001 -- jeder Fehler geht zurueck aufs Handy
            ok, gr = False, str(x)[:160]
        if ok:
            self.merk = dict(self.merk, **{i: {'seit': seit, 'offen': False, 'ab': _jetzt()}})
            await self.store.async_save(self.merk)
            await self._notiz_weg(i)
            await self._senden(i, _name(e, i), 'Strom ist an. L\u00e4uft sie nicht, bitte am Ger\u00e4t noch einmal starten.' if stecker(e) else 'Startet nicht mehr von allein.')
        else:
            await self._senden(i, _name(e, i), 'Das hat nicht geklappt (%s). Bitte noch einmal dr\u00fccken %s.' % (gr or 'keine Antwort', 'oder unter Ger\u00e4te auf \u201eabmelden\u201c tippen' if stecker(e) else 'oder die T\u00fcr \u00f6ffnen, dann startet es nicht'), seit)


def _prot(t: str) -> None:
    try:
        from .gesicht import _prot as p
        p(t)
    except Exception:   # noqa: BLE001
        pass


class Horcher:
    """GLEICH_V1: je Eintrag einer -- ein Wechsel an Tuer, Status oder Programm eines eingeschalteten Geraets mit Fernstart -> der Motor sieht gleich nach"""

    def __init__(self, hass: Any, entry: Any, k: Any) -> None:
        self.hass, self.entry, self.k = hass, entry, k
        self.wer: dict[str, str] = {}   # Entity -> Stellweg
        self._ab: Any = None
        self._weck: dict[str, Any] = {}   # Stellweg -> Abbruch des Weckers
        self._wach: dict[str, float] = {}   # Stellweg -> vorher nicht nachsehen

    def starten(self) -> None:
        self.entry.async_on_unload(self.k.async_add_listener(self._neu))
        self.entry.async_on_unload(self._schluss)
        self._neu()

    def _schluss(self) -> None:
        for x in [self._ab, *self._weck.values()]:
            if x is not None:
                x()
        self._ab, self._weck, self.wer = None, {}, {}

    def _liste(self) -> dict[str, dict[str, Any]]:
        from .gesicht import geraete_liste
        return {e['stellweg']: e for e in (geraete_liste(self.k.data)[0] or {}).values()}

    def _neu(self) -> None:
        if not getattr(self.k, 'last_update_success', False):
            return
        wer = {x: sw for sw, e in self._liste().items() if e.get('scharf') is True and isinstance(e.get('horcht'), list) for x in e['horcht'][:8] if isinstance(x, str)}
        if wer == self.wer:
            return
        from homeassistant.helpers.event import async_track_state_change_event
        if self._ab is not None:
            self._ab()
        self.wer = wer
        self._ab = async_track_state_change_event(self.hass, sorted(wer), self._wechsel) if wer else None

    @callback
    def _wechsel(self, ereignis: Any) -> None:
        d = ereignis.data or {}
        alt, neu, sw = d.get('old_state'), d.get('new_state'), self.wer.get(d.get('entity_id'))
        if sw is None or alt is None or neu is None or alt.state == neu.state or neu.state == 'unavailable':
            return
        if str(d['entity_id']).startswith('sensor.') and alt.state in SCHLAF:
            self._wach[sw] = _jetzt() + WACH_S
        self._stellen(sw, max(RUHIG_S, self._wach.get(sw, 0.0) - _jetzt()))

    def _stellen(self, sw: str, s: float) -> None:
        from homeassistant.helpers.event import async_call_later
        if sw in self._weck:
            self._weck.pop(sw)()

        @callback
        def _los(_um: Any) -> None:
            self._weck.pop(sw, None)
            self.entry.async_create_task(self.hass, self._nachsehen(sw), 'energiesteuerung_nachsehen')
        self._weck[sw] = async_call_later(self.hass, s, _los)

    async def _nachsehen(self, sw: str) -> None:
        from .gesicht import motor_befehl
        e = self._liste().get(sw) or {}
        if e.get('anmeldung') or (e.get('einmal') or {}).get('phase') in ('wartet', 'laeuft'):   # uebernommen ist es schon: nach dem Wecken bleibt dem Geraet seine Minute bis zum Start
            return
        try:
            await motor_befehl(self.hass, PFAD_NACHSEHEN, {'stellweg': sw})
            for _i in range(HOLEN_MAL):
                e = self._liste().get(sw) or {}
                if e.get('anmeldung') and (e.get('einmal') or {}).get('phase') not in (None, 'erkannt'):   # uebernommen (oder er hat sich selbst angemeldet): nichts mehr eilig
                    return
                await asyncio.sleep(HOLEN_S)
                await self.k.async_refresh()
        except Exception as x:   # noqa: BLE001 -- dann bleibt der Takt der Minute
            _prot('NACHSEHEN %s: %s' % (sw, type(x).__name__))


async def einrichten(hass: Any, entry: Any, k: Any) -> StartMelder | None:
    if not START_MELDUNG:
        return None
    m = StartMelder(hass, entry, k)
    await m.starten()
    if GLEICH:
        Horcher(hass, entry, k).starten()
    return m
