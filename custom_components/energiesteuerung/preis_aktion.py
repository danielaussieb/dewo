# -*- coding: ascii -*-
"""PREIS_AKTION_V1 (20.12.2026, Luecke P1 der RECHERCHE_2026-12-70_UNIVERSELL, Bauform BAU_2026-12-70_PREIS_PV): der Preis-Spiegel.

Drei verbreitete Integrationen geben die Preisreihe NUR als Aktion mit Antwort heraus, nicht als Attribut: Tibber (Core, tibber.get_prices),
Nord Pool (Core, nordpool.get_prices_for_date) und Green Planet Energy (Core, green_planet_energy.get_prices). Die App liest HA nur ueber das
Lesetor, und das ruft keine Dienste. Darum ruft die Integration -- die in HA laeuft -- je TAKT_S genau diese lesenden Aktionen und legt die
Antwort als Attribut `reihe` [[start, ende|None, preis], ...] mit `reihe_einheit` an sensor.energiesteuerung_preis_aktion. basis/preis_quelle.py
(Form `liste:reihe`) macht daraus die Tibber-Form; die Einrichtung schlaegt den Sensor als Preisquelle vor (Normierung reihe preis).

Ein Schreiber? Die Aktionen sind lesend (SupportsResponse, kein Zustand in HA wird geaendert). Nur AKTIONEN (Domain, Dienst) duerfen gerufen
werden, immer mit return_response=True, blocking=True. Es gibt den Sensor nur, wenn eine der Integrationen eingerichtet ist (sonst keiner, kein Ruf).
Kein Zugang, keine Adresse: die Integrationen haben ihren eigenen. Rueckweg: PREIS_AKTION = False in sensor.py (kein Sensor, kein Ruf).
Einheit: Tibber price_total in Waehrung/kWh (brutto), Nord Pool in Waehrung/MWh (netto Boerse; der Dienst teilt nicht durch 1000, gelesen
im Code homeassistant/components/nordpool/services.py), Green Planet Energy in EUR/kWh (teilt durch 100).

PREIS_AKTION_V2 (21.12.2026, Paket 33, Befund der Pruefung A bis Z): nach einem HA-Neustart ist die Preis-Integration oft noch nicht bereit, die
Aktion scheitert, und der Sensor stand bis zum naechsten Takt (15 min) auf "tibber: keine Preise" -- ohne den Fehler zu nennen. Jetzt:
(a) der Grund nennt die Ausnahme der Aktion (Typ und Text), (b) nach einem Fehlschlag kommt der naechste Versuch nach NACH_FEHLER_S, dann
doppelt so lange, hoechstens TAKT_S (warten_s), (c) eine gute Reihe, die die Zeit ab jetzt noch abdeckt (deckt), bleibt stehen; `stand` behaelt
ihr Alter, der Grund sagt, dass es der letzte Stand ist. Eine Reihe, die nichts mehr abdeckt, faellt wie bisher weg (nie alte Preise als neu).
"""
from __future__ import annotations

import datetime as _dt
import math
from typing import Any

FASSUNG = 'PREIS_AKTION_V2'
TAKT_S = 900
NACH_FEHLER_S = 60   # PREIS_AKTION_V2: erster neuer Versuch nach einem Fehlschlag
# Reihenfolge = Vorrang, wenn mehrere geladen sind
AKTIONEN = (('tibber', 'get_prices'), ('nordpool', 'get_prices_for_date'), ('green_planet_energy', 'get_prices'))
EINHEIT_KWH, EINHEIT_MWH = '%s/kWh', '%s/MWh'
MAX_EINTRAEGE = 400


def _zahl(x: Any) -> float | None:
    if isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _iso(x: Any) -> str | None:
    if isinstance(x, _dt.datetime):
        return x.isoformat()
    if isinstance(x, str):
        try:
            _dt.datetime.fromisoformat(x.replace('Z', '+00:00'))
            return x
        except ValueError:
            return None
    return None


def aufrufe(domain: str, entry_id: str, heute: _dt.date, start_iso: str, ende_iso: str) -> list[dict[str, Any]]:
    """die Daten je Aufruf (rein)."""
    if domain == 'tibber':
        return [{'start': start_iso, 'end': ende_iso}]
    if domain == 'nordpool':
        return [{'config_entry': entry_id, 'date': (heute + _dt.timedelta(days=d)).isoformat()} for d in (0, 1)]
    if domain == 'green_planet_energy':
        return [{'config_entry_id': entry_id, 'hours': 24}]
    return []


def reihe_aus(domain: str, antworten: list[Any], waehrung: str) -> tuple[list[list[Any]], str | None, str | None]:
    """Antworten der Aufrufe -> (reihe, einheit, grund). Rein, wirft nie. Ein unlesbarer Eintrag verwirft die ganze Antwort (nie halb)."""
    try:
        R: list[list[Any]] = []
        fehler = [a for a in antworten if isinstance(a, BaseException)]   # PREIS_AKTION_V2: die Ausnahme der Aktion nennen
        for a in antworten:
            if not isinstance(a, dict):
                continue   # morgen noch nicht da (Nord Pool wirft) -> nur heute
            if domain == 'tibber':
                p = a.get('prices')
                if isinstance(p, dict) and len(p) > 1:   # nie raten, welches Heim gemeint ist
                    return [], None, 'Tibber: %d Heime -- bitte in der Einrichtung den Boersenpreis waehlen, den die App selbst holt' % len(p)
                L = next(iter(p.values()), None) if isinstance(p, dict) and p else None
                if not isinstance(L, list):
                    return [], None, 'Tibber: Antwort ohne prices'
                for x in L:
                    s, w = _iso(x.get('start_time')) if isinstance(x, dict) else None, _zahl(x.get('price')) if isinstance(x, dict) else None
                    if s is None or w is None:
                        return [], None, 'Tibber: Eintrag unlesbar'
                    R.append([s, None, w])
                einheit = EINHEIT_KWH % waehrung
            elif domain in ('nordpool', 'green_planet_energy'):
                if domain == 'nordpool' and len(a) > 1:   # mehrere Preiszonen im Eintrag: nie raten
                    return [], None, 'Nord Pool: %d Preiszonen -- bitte in der Einrichtung den Boersenpreis waehlen, den die App selbst holt' % len(a)
                L = a.get('prices') if domain == 'green_planet_energy' else next(iter(a.values()), None) if a else None
                if not isinstance(L, list):
                    return [], None, '%s: Antwort ohne Preisliste' % domain
                for x in L:
                    s = _iso(x.get('start')) if isinstance(x, dict) else None
                    e = _iso(x.get('end')) if isinstance(x, dict) else None
                    w = _zahl(x.get('price')) if isinstance(x, dict) else None
                    if s is None or e is None or w is None:
                        return [], None, '%s: Eintrag unlesbar' % domain
                    R.append([s, e, w])
                einheit = (EINHEIT_MWH % waehrung) if domain == 'nordpool' else (EINHEIT_KWH % 'EUR')
            else:
                return [], None, 'unbekannte Quelle %s' % domain
        if not R:
            if fehler:
                f0 = fehler[0]
                return [], None, ('%s: Aktion gescheitert (%s: %s)' % (domain, type(f0).__name__, ' '.join(str(f0).split())[:80])).strip()
            return [], None, '%s: keine Preise' % domain
        R.sort(key=lambda r: r[0])
        return R[:MAX_EINTRAEGE], einheit, None
    except Exception as x:   # noqa: BLE001
        return [], None, 'preis_aktion: %s' % type(x).__name__


def _zeit(x: Any) -> _dt.datetime | None:
    try:
        z = _dt.datetime.fromisoformat(str(x).replace('Z', '+00:00'))
    except ValueError:
        return None
    return z if z.tzinfo is not None else None


def deckt(reihe: Any, jetzt: _dt.datetime) -> bool:   # PREIS_AKTION_V2
    """deckt die Reihe [[start, ende|None, preis], ...] die Zeit ab jetzt noch ab? Ja, wenn ein Eintrag (Ende, sonst Anfang) nach jetzt liegt.
    Bewusst vorsichtig: ein Eintrag ohne Ende (Tibber) zaehlt nur, solange sein Anfang noch kommt -- der laufende letzte Eintrag zaehlt nicht,
    die Reihe faellt also hoechstens ein Raster zu frueh weg, nie zu spaet. Rein, wirft nie. Unlesbar -> False (dann faellt die Reihe weg)."""
    try:
        if not isinstance(reihe, list) or not reihe or jetzt.tzinfo is None:
            return False
        for r in reihe:
            z = _zeit(r[1] if r[1] is not None else r[0])
            if z is not None and z > jetzt:
                return True
        return False
    except Exception:   # noqa: BLE001
        return False


def warten_s(n_fehl: int) -> int:   # PREIS_AKTION_V2
    """Sekunden bis zum naechsten Versuch nach n_fehl Fehlschlaegen in Folge: 60, 120, 240, 480, dann TAKT_S."""
    n = max(1, int(n_fehl))
    return int(min(TAKT_S, NACH_FEHLER_S * 2 ** min(n - 1, 10)))


def quelle_finden(hass) -> tuple[str, str, str] | None:
    """(domain, dienst, entry_id) der ersten eingerichteten Integration aus AKTIONEN (geladene zuerst) -- sonst None. Auch eine, die erst nach
    uns laedt (Start von HA): bis dahin findet der Takt den Dienst nicht und der Sensor bleibt ohne Wert mit Grund."""
    from homeassistant.config_entries import ConfigEntryState
    K = [(e.state is not ConfigEntryState.LOADED, i, d, s, e.entry_id) for i, (d, s) in enumerate(AKTIONEN)
         for e in hass.config_entries.async_entries(d, include_ignore=False, include_disabled=False)]
    if not K:
        return None
    _, _, d, s, eid = min(K)   # geladen vor nicht geladen (ueber alle Domains), dann die Reihenfolge von AKTIONEN
    return d, s, eid


async def holen(hass, domain: str, dienst: str, entry_id: str) -> tuple[list[list[Any]], str | None, str | None]:
    """ruft die lesende Aktion (je Aufruf) und baut die Reihe. Wirft nie."""
    if (domain, dienst) not in AKTIONEN:
        return [], None, 'Aktion nicht erlaubt'
    from homeassistant.util import dt as dt_util
    h0 = dt_util.start_of_local_day()
    ant: list[Any] = []
    for daten in aufrufe(domain, entry_id, h0.date(), h0.isoformat(), (h0 + _dt.timedelta(days=2)).isoformat()):
        try:
            ant.append(await hass.services.async_call(domain, dienst, daten, blocking=True, return_response=True))
        except Exception as x:   # noqa: BLE001
            ant.append(x)
    return reihe_aus(domain, ant, str(hass.config.currency or 'EUR'))


EIGEN = 'sensor.energiesteuerung_preis_aktion'
NAMEN = {'tibber': 'Tibber', 'nordpool': 'Nord Pool', 'green_planet_energy': 'Green Planet Energy'}


def name(domain: str) -> str:
    return 'Strompreise aus %s' % NAMEN.get(domain, domain)


async def zustand(hass, Z: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """PREIS_GLEICH_V1 (25.12.2026, Echtfall zweiter Standort): bei der ersten Einrichtung gibt es unseren Preis-Sensor noch nicht, und der Sensor von Tibber zeigt nur
    den Preis von jetzt. Darum holt die Einrichtung die Reihe einmal selbst -> {EIGEN: Zustand wie der Sensor spaeter}, {} ohne Quelle, ohne Antwort oder
    wenn der Sensor sie schon traegt. Wirft nie, wartet hoechstens 10 s."""
    import asyncio
    if ((Z.get(EIGEN) or {}).get('attributes') or {}).get('reihe'):
        return {}
    try:
        q = quelle_finden(hass)
        if q is None:
            return {}
        async with asyncio.timeout(10):
            r, u, g = await holen(hass, *q)
    except Exception:   # noqa: BLE001 -- ohne Antwort geht es weiter wie bisher
        return {}
    if g is not None or not r:
        return {}
    j = _dt.datetime.now(_dt.timezone.utc).isoformat()
    return {EIGEN: {'entity_id': EIGEN, 'state': str(len(r)), 'last_updated': j,
                    'attributes': {'friendly_name': name(q[0]), 'quelle': '%s.%s' % q[:2], 'reihe': r, 'reihe_einheit': u, 'stand': j, 'grund': None}}}


def selbsttest() -> int:
    ok, fehl = [0], []

    def ck(b, t):
        if b:
            ok[0] += 1
        else:
            fehl.append(t)
            print('FEHL ' + t)
    tb = {'prices': {'Haus': [{'start_time': '2026-12-20T00:00:00+01:00', 'price': 0.31}, {'start_time': '2026-12-20T00:15:00+01:00', 'price': 0.30}]}}
    r, u, g = reihe_aus('tibber', [tb], 'EUR')
    ck(r == [['2026-12-20T00:00:00+01:00', None, 0.31], ['2026-12-20T00:15:00+01:00', None, 0.30]] and u == 'EUR/kWh' and g is None, 'Tibber -> reihe, EUR/kWh')
    npl = {'DE-LU': [{'start': '2026-12-20T23:00:00+00:00', 'end': '2026-12-21T00:00:00+00:00', 'price': 92.5}]}
    r, u, g = reihe_aus('nordpool', [npl, ValueError('morgen fehlt')], 'EUR')
    ck(r == [['2026-12-20T23:00:00+00:00', '2026-12-21T00:00:00+00:00', 92.5]] and u == 'EUR/MWh', 'Nord Pool -> MWh, morgen fehlt ist kein Fehler')
    gp = {'prices': [{'start': '2026-12-20T13:00:00+01:00', 'end': '2026-12-20T13:15:00+01:00', 'price': 0.2711}], 'hours_requested': 24}
    ck(reihe_aus('green_planet_energy', [gp], 'EUR')[1] == 'EUR/kWh', 'Green Planet -> EUR/kWh')
    ck(reihe_aus('tibber', [{'prices': {'H': [{'start_time': 'x', 'price': 1}]}}], 'EUR')[0] == [], 'kaputter Eintrag -> nichts (nie halb)')
    ck(reihe_aus('nordpool', [ValueError('weg')], 'EUR')[2] is not None, 'alles gescheitert -> Grund')
    ck(reihe_aus('fremd', [{}], 'EUR')[2] is not None, 'fremde Domain -> Grund')
    ck('Heime' in (reihe_aus('tibber', [{'prices': {'A': [], 'B': []}}], 'EUR')[2] or '')
       and 'Preiszonen' in (reihe_aus('nordpool', [{'SE3': [], 'SE4': []}], 'EUR')[2] or ''), 'mehrere Heime/Zonen -> Grund (nie raten)')
    ck(len(aufrufe('nordpool', 'e1', _dt.date(2026, 12, 20), 'a', 'b')) == 2 and aufrufe('tibber', 'e1', _dt.date(2026, 12, 20), 'a', 'b') == [{'start': 'a', 'end': 'b'}],
       'Aufrufe je Quelle')
    ck(reihe_aus('tibber', [RuntimeError('a\n' + 'b' * 300)], 'EUR')[2] == 'tibber: Aktion gescheitert (RuntimeError: a ' + 'b' * 78 + ')', 'Ausnahme-Text einzeilig, gekuerzt')
    g_ = reihe_aus('tibber', [RuntimeError('Tibber ist noch nicht bereit')], 'EUR')[2] or ''
    ck(g_ == 'tibber: Aktion gescheitert (RuntimeError: Tibber ist noch nicht bereit)', 'PREIS_AKTION_V2: Grund nennt die Ausnahme')
    ck(reihe_aus('tibber', [{'prices': {'H': []}}], 'EUR')[2] == 'tibber: keine Preise', 'leere Antwort ohne Ausnahme -> keine Preise')
    j = _dt.datetime(2026, 12, 21, 14, 30, tzinfo=_dt.timezone(_dt.timedelta(hours=1)))
    ck(deckt([['2026-12-21T14:00:00+01:00', None, 0.3], ['2026-12-21T14:45:00+01:00', None, 0.3]], j), 'deckt: spaeterer Anfang -> ja')
    ck(not deckt([['2026-12-21T13:00:00+01:00', None, 0.3], ['2026-12-21T14:15:00+01:00', None, 0.3]], j), 'deckt: alles vorbei -> nein')
    ck(deckt([['2026-12-21T13:30:00+00:00', '2026-12-21T13:45:00+00:00', 92.5]], j), 'deckt: Ende nach jetzt (UTC) -> ja')
    ck(not deckt([], j) and not deckt('x', j) and not deckt([['kaputt', None, 1]], j) and not deckt([['2026-12-21T15:00:00', None, 1]], j),
       'deckt: leer/unlesbar/ohne Zeitzone -> nein')
    ck([warten_s(n) for n in (0, 1, 2, 3, 4, 5, 9, 99)] == [60, 60, 120, 240, 480, 900, 900, 900], 'warten_s: 60, verdoppeln, hoechstens TAKT_S')
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
