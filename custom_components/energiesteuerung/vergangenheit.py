"""vergangenheit.py -- VERGANGENHEIT_V1 (22.12.2026, BAU_2026-12-81 Par. 5): weiss Home Assistant schon, wie viel Waerme das Haus braucht?

Der Gaszaehler steht im Energie-Dashboard von Home Assistant, dort hat ihn der Mensch selbst als Gas benannt -- aus einem Namen wird nichts geschlossen. Dazu die
Tagesmittel der Aussentemperatur (Rolle aussen der Einrichtung). Beides aus der Langzeit-Statistik, nur lesend. Die Rechnung steht in basis/heizverbrauch.py."""
from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

from .basis import heizverbrauch as _heiz

TAGE = 400          # ein Jahr und etwas: mit den Sommertagen trennt die Rechnung das Warmwasser
ZEIT_S = 20
LIEF_W, LIEF_TAGE = 100.0, 14   # waermepumpe_lief: 2,4 kWh am Tag, zwei Wochen lang -- der Probelauf einer neuen zaehlt nicht

ABBRAND_TAGE, ABBRAND_LETZTE, ABBRAND_MIND, ABBRAND_MIND_H = 60, 10, 4, 0.2   # fuellung (KESSEL_V1): so weit zurueck, hoechstens so viele, mindestens so viele; weniger Volllast ist nur ein Anheizen
PUFFER_TAGE, PUFFER_MIND, PUFFER_WARM_C, PUFFER_ZEIT_S = 14, 5, 30.0, 3   # puffer_hoechst: kuehler steht er im Sommer nur herum; auf diese Antwort wartet eine Seite


async def waermepumpe_lief(hass, ids: list[str]) -> bool | None:
    """Hat die Waermepumpe im letzten Jahr schon geheizt (LIEF_TAGE Tage mit im Mittel mehr als LIEF_W)? None = keine Aufzeichnung ihres Stroms. Nie eine Ausnahme."""
    try:
        if not ids or 'recorder' not in hass.config.components:
            return None
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import statistics_during_period
        from homeassistant.util import dt as dt_util
        ende = dt_util.start_of_local_day()
        async with asyncio.timeout(ZEIT_S):
            S = await get_instance(hass).async_add_executor_job(
                lambda: statistics_during_period(hass, ende - timedelta(days=TAGE), ende, set(ids), 'day', {'power': 'W'}, {'mean'}))
        tag: dict = {}
        for i in ids:
            for r in S.get(i) or []:
                if r.get('mean') is not None:
                    tag[r['start']] = tag.get(r['start'], 0.0) + r['mean']
        return sum(1 for w in tag.values() if w > LIEF_W) >= LIEF_TAGE if tag else None
    except Exception as x:   # noqa: BLE001 -- dann weiss es niemand
        logging.getLogger(__name__).info('Einrichtung: Strom der Waermepumpe nicht lesbar (%s)', type(x).__name__)
        return None


async def puffer_hoechst(hass, oben, strom: list[str]) -> dict:
    """LADEZIEL_GEMESSEN_V1: wie warm wurde der Pufferspeicher in den letzten zwei Wochen oben, solange die Waermepumpe lief? -> {'puffer_hoch_c': Grad, 'puffer_meist_c': Grad} oder {} (keine
    Aufzeichnung, zu wenige Tage). Stundenweise: was Holz oder Sonne mittags machen, zaehlt nicht. Hoch = das Zweithoechste der Tage: ein kaputter Fuehlerwert ist kein Ladeziel.
    Meist = die Mitte der Tage: einmal in der Woche gegen Legionellen ist auch keines. Nie eine Ausnahme."""
    try:
        if not isinstance(oben, str) or not strom or 'recorder' not in hass.config.components:
            return {}
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import statistics_during_period
        from homeassistant.util import dt as dt_util
        ende = dt_util.start_of_local_day()
        async with asyncio.timeout(PUFFER_ZEIT_S):
            S = await get_instance(hass).async_add_executor_job(
                lambda: statistics_during_period(hass, ende - timedelta(days=PUFFER_TAGE), ende, {oben, *strom}, 'hour', {'power': 'W', 'temperature': '°C'}, {'mean', 'max'}))
        lief: dict = {}
        for i in strom:
            for r in S.get(i) or []:
                lief[r['start']] = lief.get(r['start'], 0.0) + abs(r.get('mean') or 0.0)
        T: dict = {}
        for r in S.get(oben) or []:
            if r.get('max') is not None and r['max'] >= PUFFER_WARM_C and lief.get(r['start'], 0.0) > LIEF_W:
                t = dt_util.as_local(dt_util.utc_from_timestamp(r['start'])).date()
                T[t] = max(T.get(t, 0.0), r['max'])
        W = sorted(T.values())
        return {'puffer_hoch_c': round(W[-2]), 'puffer_meist_c': round(W[(len(W) - 1) // 2])} if len(W) >= PUFFER_MIND else {}
    except Exception as x:   # noqa: BLE001 -- dann fragt die Seite nicht
        logging.getLogger(__name__).info('Angaben zum Haus: Temperatur des Pufferspeichers nicht lesbar (%s)', type(x).__name__)
        return {}


def abbraende(R: list, je_h: float = 1.0) -> list[float]:
    """KESSEL_V1, rein: Stundenwerte [(Beginn in Sekunden, Zaehlerstand)] des Volllastzaehlers -> die Volllaststunden je Abbrand, der aelteste zuerst. Eine Stunde ohne Zuwachs beendet
    keinen Abbrand (der Zaehler geht in Schritten), zwei schon. Der laufende und der am Anfang angeschnittene zaehlen nicht, ein zurueckgestellter Zaehler auch nicht."""
    L, jetzt, seit, still = [], 0.0, None, 0
    offen = True   # vor der ersten Pause ist der Anfang unbekannt
    for (_a, x), (t, y) in zip(R, R[1:]):
        d = (y - x) * je_h
        if d > 0:
            jetzt, still = jetzt + d, 0
            continue
        still = 0 if d < 0 else still + 1
        if d < 0:
            jetzt, offen = 0.0, True
        elif still >= 2:
            if jetzt >= ABBRAND_MIND_H and not offen:
                L.append(jetzt)
            jetzt, offen = 0.0, False
    return L


async def fuellung(hass, zaehler) -> dict:
    """KESSEL_V1: wie viele Volllaststunden brachte ein Abbrand in den letzten Wochen? -> {'fuellung_h': die Mitte, 'fuellung_n': wie viele} oder {} (kein Zaehler, keine Aufzeichnung,
    zu wenige Abbraende). Nie eine Ausnahme."""
    try:
        st = hass.states.get(zaehler) if isinstance(zaehler, str) else None
        if st is None or 'recorder' not in hass.config.components:
            return {}
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import statistics_during_period
        from homeassistant.util import dt as dt_util
        from .basis import norm
        je_h = norm.umrechnen(1.0, norm.einheit(st.attributes.get('unit_of_measurement')), 'h')
        ende = dt_util.utcnow()
        async with asyncio.timeout(PUFFER_ZEIT_S):
            S = await get_instance(hass).async_add_executor_job(
                lambda: statistics_during_period(hass, ende - timedelta(days=ABBRAND_TAGE), ende, {zaehler}, 'hour', None, {'max', 'state'}))
        W = [(r['start'], r['state'] if r.get('state') is not None else r.get('max')) for r in S.get(zaehler) or []]
        L = abbraende([(t, w) for t, w in W if w is not None], je_h)[-ABBRAND_LETZTE:]
        return {'fuellung_h': round(sorted(L)[(len(L) - 1) // 2], 2), 'fuellung_n': len(L)} if len(L) >= ABBRAND_MIND else {}
    except Exception as x:   # noqa: BLE001 -- dann schlaegt die Seite nichts vor
        logging.getLogger(__name__).info('Angaben zum Haus: Volllaststunden des Holzkessels nicht lesbar (%s)', type(x).__name__)
        return {}


async def gas_aus_dashboard(hass) -> list[str]:
    """-> die Statistik-ids der Gasquellen des Energie-Dashboards ([] ohne Dashboard, ohne Gas)."""
    if 'energy' not in hass.config.components:
        return []
    from homeassistant.components.energy.data import async_get_manager
    d = (await async_get_manager(hass)).data or {}
    return [q['stat_energy_from'] for q in d.get('energy_sources') or [] if q.get('type') == 'gas' and q.get('stat_energy_from')]


def _doppelt(Z: list[dict]) -> bool:
    """Derselbe Zaehler steht zweimal im Dashboard (einmal in m3, einmal in kWh): Tag fuer Tag fast dieselbe Menge."""
    for n, a in enumerate(Z):
        for b in Z[n + 1:]:
            v = sorted(a[t] / b[t] for t in a if b.get(t, 0) > 0 and a[t] > 0)
            if len(v) >= 5 and 0.75 <= v[len(v) // 2] <= 1.33 and v[-1 - len(v) // 10] - v[len(v) // 10] < 0.1:
                return True
    return False


async def heizwaerme_aus_gas(hass, aussen: str | None, warmwasser: bool) -> dict | None:
    """-> Ergebnis von heizverbrauch.aus_tagen mit einem brauchbaren Wert, sonst None: dann bleibt die Frage. Nie eine Ausnahme.
    Der Wert ist ein VORSCHLAG zum Bestaetigen: eine zweite Heizung, die gleichmaessig mitheizt (Ofen), sieht der Gaszaehler nicht."""
    try:
        gas = await gas_aus_dashboard(hass)
        if not gas or not aussen or 'recorder' not in hass.config.components:
            return None
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import statistics_during_period
        from homeassistant.util import dt as dt_util
        ende = dt_util.start_of_local_day() - timedelta(days=1)   # HA rundet das Ende auf den vollen Tag auf: so endet es mit gestern

        def lesen():
            a = ende - timedelta(days=TAGE)
            m3 = statistics_during_period(hass, a, ende, set(gas), 'day', {'volume': 'm\u00b3', 'energy': 'kWh'}, {'change'})
            return m3, statistics_during_period(hass, a, ende, {aussen}, 'day', {'temperature': '\u00b0C'}, {'mean'}).get(aussen) or []

        def einheiten():
            from homeassistant.components.recorder.statistics import get_metadata
            return {i: m[1].get('unit_class') or {'kWh': 'energy', 'Wh': 'energy', 'MWh': 'energy', 'm\u00b3': 'volume'}.get(m[1].get('unit_of_measurement'))
                    for i, m in get_metadata(hass, statistic_ids=set(gas)).items()}
        async with asyncio.timeout(ZEIT_S):
            G, T = await get_instance(hass).async_add_executor_job(lesen)
            E = await get_instance(hass).async_add_executor_job(einheiten)
        if any(E.get(i) not in ('energy', 'volume') for i in gas):
            return None
        kalt = {r['start']: r['mean'] for r in T if r.get('mean') is not None}
        je: dict = {}
        for i in gas:   # m3 in kWh nach Brennwert, damit eine Einheit bleibt; nach einer Luecke traegt der erste Tag die Menge der fehlenden mit, er faellt weg
            f = 1.0 if E[i] == 'energy' else _heiz.EINHEITEN['gas_m3'][2] / _heiz.EINHEITEN['gas_kwh'][2]
            R = [r for r in G.get(i) or [] if r.get('change') is not None]
            je[i] = {b['start']: b['change'] * f for a, b in zip(R, R[1:]) if b['start'] - a['start'] < 26 * 3600}
        if _doppelt(list(je.values())):
            return None
        tage = sorted(t for t in je[gas[0]] if t in kalt and all(t in x for x in je.values()))   # mehrere Zaehler: nur Tage, an denen jeder etwas sagt
        r = _heiz.aus_tagen([(sum(x[t] for x in je.values()), kalt[t]) for t in tage], 'gas_kwh', warmwasser)
        return r if r['kwh'] is not None and r['rueckfrage'] is None else None
    except Exception as x:   # noqa: BLE001 -- ohne Vergangenheit bleibt die Frage
        logging.getLogger(__name__).info('Einrichtung: Gasverbrauch aus der Statistik nicht lesbar (%s) -- die Frage bleibt', type(x).__name__)
        return None
