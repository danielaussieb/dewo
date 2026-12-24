# -*- coding: ascii -*-
"""melder.py -- MELDER_V1 (19.12.2026, Integration, Paket P2 "Waechter und Meldung ohne Rechner"; Freigabe des Betreibers 19.12.: die
Integration darf melden -- Benachrichtigung in HA, Push an gewaehlte Handys -- nur an einem Standort ohne Rechner).

Was: der Systemcheck kommt aus dem Waechter der App (GET /api/v1/waechter des Motors, lesend, alle TAKT_S). Daraus
  * die Entities sensor.energiesteuerung_systemcheck und binary_sensor.energiesteuerung_systemcheck (sensor.py, binary_sensor.py: nur lesend) und
  * der Meldeweg MELDER_V1 -- dieselben Regeln wie systemcheck_melder.yaml V4 am Referenzstandort, als reine Funktion schritt() (pruefbar):
      - Meldung je neuem reifen Befund (befund_reif des Waechters: 15 min, Luecken bis 10 min halten, dort gerechnet); Hinweise nie;
      - im Anlauf (ANLAUF_S nach dem Start von HA bzw. der App) wird nichts neu gemeldet -- was danach noch reif ist, kommt dann;
      - "Systemcheck: wieder OK" nur nach einer Meldung und ENTWARNUNG_S ohne Befund;
      - "Steuerung meldet sich nicht", wenn der Stand des Waechters TOT_NACH_S laenger als STAND_MAX_S alt ist (bzw. seit dem Start keiner kam) --
        dieser Fehlerkanal haengt NICHT am Motor: die Integration rechnet ihn mit eigener Uhr; "meldet sich wieder", sobald ein frischer Stand kommt;
      - Ziel: immer eine Benachrichtigung in HA (persistent_notification, feste IDs NOTIZ_BEFUND / NOTIZ_TOT); dazu Push an die Handys aus der Option
        melder_ziele des Eintrags (Namen der Dienste notify.mobile_app_*; ohne Auswahl nur die Benachrichtigung in HA);
      - die Merker (gemeldet, Entwarnung, tot) stehen im HA-Speicher (.storage/energiesteuerung.melder) und ueberleben einen Neustart.
  * Nie zwei Melder: gemeldet wird nur, wenn der Waechter selbst sagt, dass die Integration meldet (Feld melder.wer = integration, WAECHTER_V13 --
    die App setzt es ohne Rechner); mit Rechner meldet der Rechner (systemcheck_melder.yaml), unbekannt meldet niemand von hier. Der Stand
    "wer meldet" steht in der Diagnose, am Sensor und im Protokoll der Integration.
Dienste, die nur dieser Teil ruft: persistent_notification.create / .dismiss und notify.<melder_ziele>. Sonst nichts; kein Schreiben an den Motor.
Schalter MELDER unten (Rueckweg: False -> die Entities bleiben, es wird nie gemeldet)."""
from __future__ import annotations

import datetime as dt
import time
from typing import Any

MELDER_VERSION = 'MELDER_V1'
MELDER = True   # Rueckweg: sed -i 's/^MELDER = True/MELDER = False/' melder.py (Integration neu laden): die Entities bleiben, es meldet nie
PFAD_WAECHTER = '/api/v1/waechter'
TAKT_S = 60
ANLAUF_S = 1800        # 30 min nach dem Start von HA bzw. der App reift nichts Neues zur Meldung
ENTWARNUNG_S = 300     # 5 min ohne Befund nach einer Meldung -> wieder OK
STAND_MAX_S = 900      # Stand des Waechters aelter als 15 min (3 Takte) = er steht
TOT_NACH_S = 600       # ... und das 10 min lang -> "Steuerung meldet sich nicht"
STORE_KEY = 'energiesteuerung.melder'
WIEDER_S = 600   # ZWEITPRUEFUNG 1: eine gescheiterte Meldung kommt nach 10 min noch einmal
STORE_FASSUNG = 1
NOTIZ_BEFUND = 'energiesteuerung_systemcheck'
NOTIZ_TOT = 'energiesteuerung_systemcheck_tot'
OPTION_ZIELE = 'melder_ziele'   # Option des Eintrags: Liste von Dienst-Namen der Domaene notify (mobile_app_*); der Dialog legt sie an
ZIEL_FORM = 'mobile_app_'
WER = ('rechner', 'integration', 'unbekannt')
WER_TEXT = {'rechner': 'der Rechner meldet (nicht die Integration)', 'integration': 'die Integration meldet',
            'unbekannt': 'unbekannt -- es meldet niemand von hier (App zu alt oder sagt nicht, ob ein Rechner da ist)', None: 'noch kein Stand des W\u00e4chters'}
TEXT_MAX = 1000
_DATA = 'energiesteuerung_melder'


def _jetzt() -> float:
    """die Uhr des Melders (eine Stelle; Tests stellen sie)"""
    return time.time()


def _ts(x: Any) -> float | None:
    """ISO-Zeit mit Zone -> Sekunden; sonst None"""
    if not isinstance(x, str):
        return None
    try:
        t = dt.datetime.fromisoformat(x)
    except ValueError:
        return None
    return t.timestamp() if t.tzinfo is not None else None


def _texte(x: Any) -> list[str]:
    return [str(t) for t in x if isinstance(t, str)] if isinstance(x, list) else []


def lage_aus(d: Any, k_data: Any, start: float) -> dict[str, Any]:
    """Antwort von GET /api/v1/waechter (oder None) + Zustand des Motors (Koordinator) -> Lage fuer schritt(). Wirft nie.
    stand_um: gerechnet_um des Waechters (auch aus einer Antwort ok false 'steht'); befunde/hinweise: Anzeige-Fassung (Wortliste) der Datei,
    sonst die Rohtexte; reif: befund_reif; texte: Schluessel -> Text (befund_merk); anlauf_bis: spaetester Start (HA/Integration, Motor) + ANLAUF_S."""
    d = d if isinstance(d, dict) else {}
    st = d.get('stand') if isinstance(d.get('stand'), dict) else {}
    an = d.get('anzeige') if isinstance(d.get('anzeige'), dict) else {}
    m = d.get('melder') if isinstance(d.get('melder'), dict) else {}
    wer = m.get('wer') if m.get('wer') in WER else (None if not d else 'unbekannt')
    if not d.get('ok') is True:   # kein frischer Stand: nur Uhr und (falls da) wer
        wer = wer if m else None
    texte = {}
    for a in st.get('befund_merk') if isinstance(st.get('befund_merk'), list) else []:
        if isinstance(a, list) and len(a) == 4 and isinstance(a[0], str):
            texte[a[0]] = str(a[3])
    for k_, t_ in (an.get('merk') or {}).items() if isinstance(an.get('merk'), dict) else ():
        if isinstance(k_, str) and isinstance(t_, str):
            texte[k_] = t_
    ms = _ts((k_data or {}).get('gestartet_um')) if isinstance(k_data, dict) else None
    return {'wer': wer, 'wer_grund': str(m.get('grund') or '')[:300] or None, 'ok': d.get('ok') is True,
            'grund': None if d.get('ok') is True else (str(d.get('grund') or '')[:300] or None),
            'stand_um': _ts(d.get('gerechnet_um')),
            'befunde': _texte(an.get('befunde')) if isinstance(an.get('befunde'), list) else _texte(st.get('befunde')),
            'hinweise': _texte(an.get('hinweise')) if isinstance(an.get('hinweise'), list) else _texte(st.get('hinweise')),
            'reif': [k for k in _texte(st.get('befund_reif'))],
            'jung': _texte(an.get('jung')),   # UNREIF_GELB_V1
            'texte': texte, 'start': start, 'anlauf_bis': max(start, ms or 0.0) + ANLAUF_S, 'code': str(d.get('code') or '')[:40] or None}


def zeigen(lage: dict[str, Any]) -> tuple[list[str], list[str]]:
    """UNREIF_GELB_V1: Befunde und Hinweise, wie die Seite sie zeigt. Ein Befund, der noch nicht reif ist (jung: das sagt der Waechter; er meldet erst nach 15 min),
    steht bis dahin bei den Hinweisen: ein Aussetzer von Sekunden faerbt den Systemcheck nicht rot. Eine aeltere App nennt jung nicht, dann bleibt alles Befund."""
    b, h, jung = list(lage.get('befunde') or []), list(lage.get('hinweise') or []), lage.get('jung') or []
    return [t for t in b if t not in jung], ['Wird beobachtet: ' + t for t in b if t in jung] + h


def merk_leer() -> dict[str, Any]:
    return {'fassung': MELDER_VERSION, 'wer': None, 'gemeldet': {}, 'flag': False, 'ok_seit': None, 'tot': False, 'notiz': None}


def merk_geladen(x: Any) -> dict[str, Any]:
    """Speicher -> Merker; kaputt oder fremd -> leer (dann kann eine Meldung einmal doppelt kommen, nie verschluckt werden)"""
    m = merk_leer()
    if not isinstance(x, dict) or x.get('fassung') != MELDER_VERSION:
        return m
    m['wer'] = x.get('wer') if x.get('wer') in WER else None
    g = x.get('gemeldet')
    m['gemeldet'] = {k: str(v) for k, v in g.items() if isinstance(k, str)} if isinstance(g, dict) else {}
    m['flag'] = x.get('flag') is True
    m['ok_seit'] = x.get('ok_seit') if isinstance(x.get('ok_seit'), (int, float)) and not isinstance(x.get('ok_seit'), bool) else None
    m['tot'] = x.get('tot') is True
    m['notiz'] = x.get('notiz') if isinstance(x.get('notiz'), str) else None
    return m


def frisch(lage: dict[str, Any], jetzt: float) -> bool:
    s = lage.get('stand_um')
    return bool(lage.get('ok')) and s is not None and -60 <= jetzt - s <= STAND_MAX_S


def tot(lage: dict[str, Any], jetzt: float) -> bool:
    """der Waechter rechnet nicht mehr: sein juengster Stand (sonst der Start) ist laenger als STAND_MAX_S + TOT_NACH_S her"""
    bezug = max(lage.get('stand_um') or 0.0, lage.get('start') or 0.0)
    return not frisch(lage, jetzt) and jetzt - bezug > STAND_MAX_S + TOT_NACH_S


def _uhr(t: float | None) -> str:
    return dt.datetime.fromtimestamp(t).astimezone().strftime('%H:%M') if t else '-'


def schritt(lage: dict[str, Any], merk: dict[str, Any], jetzt: float) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """MELDER_V1, reine Funktion: Lage + Merker + Uhr -> (Aktionen, neuer Merker). Aktion {art: notiz|notiz_weg|push, id?, titel?, text?}."""
    m = merk_geladen(merk)
    a: list[dict[str, Any]] = []
    if lage.get('wer') in WER:
        m['wer'] = lage['wer']
    if m['wer'] != 'integration' or not MELDER:   # nie zwei Melder: dann raeumt die Integration nur ihre eigenen Benachrichtigungen weg, ohne Push
        if m['flag'] or m['tot'] or m['notiz']:
            a += [{'art': 'notiz_weg', 'id': NOTIZ_BEFUND}, {'art': 'notiz_weg', 'id': NOTIZ_TOT}]
        return a, dict(merk_leer(), wer=m['wer'])
    fr = frisch(lage, jetzt)
    if tot(lage, jetzt) and not m['tot']:
        t = 'Der W\u00e4chter der Steuerung rechnet nicht mehr (letzter Stand %s). Ohne ihn kommt keine Meldung, wenn etwas faul ist.' % _uhr(lage.get('stand_um'))
        if lage.get('grund'):
            t += ' Grund: %s' % lage['grund']
        a += [{'art': 'notiz', 'id': NOTIZ_TOT, 'titel': 'Steuerung meldet sich nicht', 'text': t[:TEXT_MAX]},
              {'art': 'push', 'titel': 'Steuerung meldet sich nicht', 'text': t[:TEXT_MAX], 'tag': NOTIZ_TOT}]
        m['tot'] = True
    elif fr and m['tot']:
        a += [{'art': 'notiz_weg', 'id': NOTIZ_TOT},
              {'art': 'push', 'titel': 'Steuerung meldet sich wieder', 'text': 'Der W\u00e4chter rechnet wieder (Stand %s).' % _uhr(lage.get('stand_um')), 'tag': NOTIZ_TOT}]
        m['tot'] = False
    if not fr:
        return a, m
    reif = [k for k in lage.get('reif') or [] if isinstance(k, str)]
    texte = lage.get('texte') or {}
    befunde = list(lage.get('befunde') or [])
    m['gemeldet'] = {k: v for k, v in m['gemeldet'].items() if k in reif}   # verschwunden (auch aus der Haltezeit): darf wieder gemeldet werden
    neu = [k for k in reif if k not in m['gemeldet']] if jetzt >= (lage.get('anlauf_bis') or 0) else []
    alle = ' \u00b7 '.join(befunde) if befunde else ' \u00b7 '.join(texte.get(k, k) for k in reif)
    if neu:
        titel = 'Systemcheck: %d neu%s' % (len(neu), (' \u00b7 %d insgesamt' % len(befunde)) if len(befunde) > len(neu) else '')
        nt = ' \u00b7 '.join(texte.get(k, k) for k in neu)
        a += [{'art': 'notiz', 'id': NOTIZ_BEFUND, 'titel': titel, 'text': (alle or nt)[:TEXT_MAX]},
              {'art': 'push', 'titel': titel, 'text': ('%s (Stand %s)' % (nt, _uhr(lage.get('stand_um'))))[:TEXT_MAX], 'tag': NOTIZ_BEFUND}]
        for k in neu:
            m['gemeldet'][k] = texte.get(k, k)[:220]
        m['flag'], m['notiz'] = True, (alle or nt)[:TEXT_MAX]
    elif m['flag'] and befunde and alle[:TEXT_MAX] != m['notiz']:   # gemeldet, die Liste hat sich geaendert: die Benachrichtigung zeigt den Stand (ohne Push)
        a.append({'art': 'notiz', 'id': NOTIZ_BEFUND, 'titel': 'Systemcheck: %d Befund%s' % (len(befunde), 'e' if len(befunde) != 1 else ''), 'text': alle[:TEXT_MAX]})
        m['notiz'] = alle[:TEXT_MAX]
    if befunde or reif:   # ENTWARNUNG_NACH_HALTEN_V1: solange der Waechter den Befund haelt, keine Entwarnung -- sonst gilt derselbe Befund gleich danach als neu
        m['ok_seit'] = None
    else:
        m['ok_seit'] = m['ok_seit'] if m['ok_seit'] is not None else jetzt
        if m['flag'] and jetzt - m['ok_seit'] >= ENTWARNUNG_S:
            a += [{'art': 'notiz_weg', 'id': NOTIZ_BEFUND},
                  {'art': 'push', 'titel': 'Systemcheck: wieder OK', 'text': 'Kein Befund mehr (Stand %s)' % _uhr(lage.get('stand_um')), 'tag': NOTIZ_BEFUND}]
            m['flag'], m['gemeldet'], m['notiz'] = False, {}, None
    return a, m


def wieder_anlegen(alt: dict[str, Any], neu: dict[str, Any], akt: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """ZWEITPRUEFUNG 2, rein: nach dem Start der Integration die Benachrichtigungen aus dem gespeicherten Merker neu anlegen (HA vergisst sie beim
    Neustart), ohne Push -- nur, wenn der Schritt sie nicht ohnehin anlegt oder wegraeumt und die Integration meldet"""
    if neu.get('wer') != 'integration' or not MELDER:
        return []
    ids = {x.get('id') for x in akt if x.get('art') in ('notiz', 'notiz_weg')}
    a: list[dict[str, Any]] = []
    if alt.get('flag') and neu.get('flag') and alt.get('notiz') and NOTIZ_BEFUND not in ids:
        a.append({'art': 'notiz', 'id': NOTIZ_BEFUND, 'titel': 'Systemcheck: %d Befund%s' % (len(neu.get('gemeldet') or {}), 'e' if len(neu.get('gemeldet') or {}) != 1 else ''),
                  'text': str(neu.get('notiz') or alt['notiz'])[:TEXT_MAX]})
    if alt.get('tot') and neu.get('tot') and NOTIZ_TOT not in ids:
        a.append({'art': 'notiz', 'id': NOTIZ_TOT, 'titel': 'Steuerung meldet sich nicht', 'text': 'Der W\u00e4chter der Steuerung rechnet nicht mehr. Ohne ihn kommt keine Meldung, wenn etwas faul ist.'})
    return a


def ziele_pruefen(roh: Any, vorhanden: set[str] | None = None) -> tuple[list[str], list[str]]:
    """Option melder_ziele -> (gueltige Dienst-Namen, Fehler). Nur mobile_app_*; mit vorhanden: nur Dienste, die es in HA gibt."""
    ok, f = [], []
    for x in roh if isinstance(roh, list) else ([] if roh in (None, '') else [roh]):
        n = x.split('.', 1)[1] if isinstance(x, str) and x.startswith('notify.') else x
        if not isinstance(n, str) or not n.startswith(ZIEL_FORM) or not n.replace('_', '').isalnum():
            f.append('kein Handy-Dienst: %r' % (str(x)[:60],))
        elif vorhanden is not None and n not in vorhanden:
            f.append('Dienst notify.%s gibt es nicht (Handy-App abgemeldet?)' % n[:60])
        elif n not in ok:
            ok.append(n)
    return ok, f


# ---------------------------------------------------------------- HA (alles unterhalb braucht Home Assistant)
class Melder:
    """Je Eintrag einer: liest den Waechter, rechnet schritt(), fuehrt die Aktionen aus, merkt sich den Stand; die Entities hoeren zu."""

    def __init__(self, hass: Any, entry: Any, k: Any) -> None:
        self.hass, self.entry, self.k = hass, entry, k
        self.start = _jetzt()
        self.lage: dict[str, Any] = lage_aus(None, None, self.start)
        self.merk: dict[str, Any] = merk_leer()
        self.store: Any = None
        self.hoerer: list[Any] = []
        self.letzt: list[dict[str, Any]] = []   # die letzten Aktionen (Diagnose): {um, art, id|tag, ok, fehler}
        self.fehler: str | None = None
        self.abruf_um: float | None = None
        self._laeuft = False
        self.wieder_ab = 0.0      # ZWEITPRUEFUNG 1: nach einer gescheiterten Meldung erst wieder ab hier (WIEDER_S), der Merker bleibt alt
        self.nach_start = True    # ZWEITPRUEFUNG 2: Benachrichtigungen in HA ueberleben keinen HA-Neustart -- der erste Takt legt sie aus dem Merker neu an

    async def starten(self) -> None:
        from datetime import timedelta
        from homeassistant.helpers.event import async_track_time_interval
        from homeassistant.helpers.storage import Store
        self.store = Store(self.hass, STORE_FASSUNG, STORE_KEY)
        try:
            self.merk = merk_geladen(await self.store.async_load())
        except Exception as x:   # noqa: BLE001 -- kaputter Speicher: leer (eine Meldung kommt hoechstens einmal doppelt)
            self.merk, self.fehler = merk_leer(), 'Speicher nicht lesbar: %s' % type(x).__name__
        self.entry.async_on_unload(async_track_time_interval(self.hass, self._takt, timedelta(seconds=TAKT_S)))
        self.hass.async_create_background_task(self._takt(), 'energiesteuerung_melder_erster')

    async def _holen(self) -> dict[str, Any] | None:
        if not getattr(self.k, 'adresse', None):
            return None
        from homeassistant.helpers.aiohttp_client import async_get_clientsession
        from .gesicht import motor_holen
        return await motor_holen(async_get_clientsession(self.hass), self.k.adresse, PFAD_WAECHTER)

    async def _takt(self, _zeit: Any = None) -> None:
        if self._laeuft:
            return
        self._laeuft = True
        try:
            try:
                d = await self._holen()
                self.fehler = None if d is not None else 'Motor nicht eingerichtet'
            except Exception as x:   # noqa: BLE001 -- jede Art "Motor tot": kein Stand; die Uhr laeuft weiter (Fehlerkanal TOT)
                d, self.fehler = None, str(x)[:200] or type(x).__name__
            self.abruf_um = _jetzt()
            neu = lage_aus(d, self.k.data if isinstance(getattr(self.k, 'data', None), dict) else None, self.start)
            if d is None and self.lage.get('stand_um'):   # ohne Antwort gilt der zuletzt gesehene Stand (nur fuer die Uhr), nie seine Befunde
                neu['stand_um'] = self.lage['stand_um']
            self.lage = neu
            if _jetzt() < self.wieder_ab:
                return
            akt, merk = schritt(self.lage, self.merk, _jetzt())
            if self.nach_start:
                self.nach_start = False
                akt = wieder_anlegen(self.merk, merk, akt) + akt
            ok = True
            for x in akt:
                ok = await self._ausfuehren(x) and ok
            if not ok:   # nichts verschluckt: der Merker bleibt alt, derselbe Schritt kommt in WIEDER_S noch einmal (Handys, die es schon haben, ggf. doppelt)
                self.wieder_ab = _jetzt() + WIEDER_S
                return
            if merk != self.merk:
                if merk.get('wer') != self.merk.get('wer'):
                    _prot('MELDER wer meldet: %s' % WER_TEXT.get(merk.get('wer'), merk.get('wer')))
                self.merk = merk
                if self.store is not None:
                    await self.store.async_save(self.merk)
        except Exception as x:   # noqa: BLE001 -- nie aus dem Takt
            self.fehler = 'Melder: %s: %s' % (type(x).__name__, str(x)[:160])
            _prot('MELDER Fehler %s' % self.fehler)
        finally:
            self._laeuft = False
            for h in list(self.hoerer):
                h()

    def ziele(self) -> tuple[list[str], list[str]]:
        vorhanden = set((self.hass.services.async_services_for_domain('notify') or {}).keys())
        return ziele_pruefen((self.entry.options or {}).get(OPTION_ZIELE), vorhanden)

    async def _ausfuehren(self, x: dict[str, Any]) -> bool:
        """-> False, wenn die Aktion nicht ankam (Benachrichtigung gescheitert, oder Push an kein einziges der gewaehlten Handys)"""
        um = dt.datetime.now().astimezone().isoformat(timespec='seconds')
        e = {'um': um, 'art': x['art'], 'id': x.get('id') or x.get('tag'), 'ok': True, 'fehler': None}
        try:
            if x['art'] == 'notiz':
                await self.hass.services.async_call('persistent_notification', 'create',
                                                    {'notification_id': x['id'], 'title': x['titel'], 'message': x['text']}, blocking=True)
            elif x['art'] == 'notiz_weg':
                await self.hass.services.async_call('persistent_notification', 'dismiss', {'notification_id': x['id']}, blocking=True)
            elif x['art'] == 'push':
                zl, zf = self.ziele()
                e['ziele'] = len(zl)
                if zf:
                    e['fehler'] = '; '.join(zf)[:200]
                gut = 0
                for n in zl:
                    try:
                        await self.hass.services.async_call('notify', n, {'title': x['titel'], 'message': x['text'], 'data': {'tag': x.get('tag')}}, blocking=True)
                        gut += 1
                    except Exception as y:   # noqa: BLE001 -- ein Handy faellt aus, die anderen bekommen es trotzdem
                        e['fehler'] = ('%s: %s' % (n, type(y).__name__))[:200]
                if zl and not gut:
                    e['ok'] = False
        except Exception as y:   # noqa: BLE001
            e['ok'], e['fehler'] = False, type(y).__name__
        self.letzt = (self.letzt + [e])[-20:]
        _prot('MELDER %s %s %s%s' % (x['art'], e['id'], 'ok' if e['ok'] else 'FEHLER', (' . ' + e['fehler']) if e['fehler'] else ''))
        return bool(e['ok'])

    # ---- fuer die Entities und die Diagnose (nur lesen)
    def frisch(self) -> bool:
        return frisch(self.lage, _jetzt())

    def tot(self) -> bool:
        return tot(self.lage, _jetzt())

    def alter_min(self) -> int | None:
        s = self.lage.get('stand_um')
        return int((_jetzt() - s) // 60) if s else None

    def diagnose(self, schwaerzen: Any) -> dict[str, Any]:
        zl, zf = self.ziele()
        L = self.lage
        return {'version': MELDER_VERSION, 'schalter': MELDER, 'wer': self.merk.get('wer'), 'wer_text': WER_TEXT.get(self.merk.get('wer')),
                'wer_grund': schwaerzen(L.get('wer_grund')), 'waechter_code': schwaerzen(L.get('code')),
                'stand_um': dt.datetime.fromtimestamp(L['stand_um']).astimezone().isoformat(timespec='seconds') if L.get('stand_um') else None,
                'alter_min': self.alter_min(), 'frisch': self.frisch(), 'tot': self.tot(), 'grund': schwaerzen(L.get('grund')),
                'befunde': [schwaerzen(t) for t in L.get('befunde') or []][:30], 'hinweise_n': len(L.get('hinweise') or []),
                'reif_n': len(L.get('reif') or []), 'gemeldet_n': len(self.merk.get('gemeldet') or {}), 'gemeldet_offen': self.merk.get('flag'),
                'tot_gemeldet': self.merk.get('tot'), 'im_anlauf': _jetzt() < (L.get('anlauf_bis') or 0), 'ziele_n': len(zl),
                'ziele_fehler': [schwaerzen(t) for t in zf], 'fehler': schwaerzen(self.fehler),
                'letzte': [{'um': x['um'], 'art': x['art'], 'id': x['id'], 'ok': x['ok'], 'fehler': schwaerzen(x['fehler'])} for x in self.letzt[-10:]]}


def _prot(text: str) -> None:
    try:
        from .gesicht import _prot as p
        p(text)
    except Exception:   # noqa: BLE001
        pass


async def holen(hass: Any, entry: Any) -> Melder:
    """der Melder des Eintrags (beim ersten Aufruf angelegt und gestartet; beim Entladen weg). sensor.py und binary_sensor.py rufen ihn."""
    from .gesicht import koordinator
    alle = hass.data.setdefault(_DATA, {})
    m = alle.get(entry.entry_id)
    if m is None:
        m = alle[entry.entry_id] = Melder(hass, entry, koordinator(hass, entry))
        def weg() -> None:
            alle.pop(entry.entry_id, None)
        entry.async_on_unload(weg)
        await m.starten()
    return m


def geladen(hass: Any, entry: Any) -> Melder | None:
    return (hass.data.get(_DATA) or {}).get(entry.entry_id)


# ---------------------------------------------------------------- Selbsttest der reinen Funktion (python3 melder.py --selbsttest; ohne HA)
def selbsttest() -> int:
    import json
    ok = []

    def ck(b: Any, t: str) -> None:
        ok.append(bool(b))
        print('  %s %s' % ('ok  ' if b else 'FEHL', t))
    T0 = 1_800_000_000.0

    def iso(t: float) -> str:
        return dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat()

    def w(t: float, reif=(), befunde=None, wer='integration', ok_=True, merk_texte=None, gestartet=None) -> dict[str, Any]:
        reif = list(reif)
        bef = list(befunde) if befunde is not None else ['Text ' + k for k in reif]
        d = {'ok': ok_, 'gerechnet_um': iso(t), 'code': 'WAECHTER_V13', 'melder': {'wer': wer, 'grund': 'x'},
             'stand': {'befunde': bef, 'hinweise': ['ein Hinweis'], 'befund_reif': reif,
                       'befund_merk': [[k, iso(t - 1000), iso(t), (merk_texte or {}).get(k, 'Text ' + k)] for k in reif]}}
        if not ok_:
            d = {'ok': False, 'grund': 'W\u00e4chter steht', 'gerechnet_um': iso(t)}
        return lage_aus(d, {'gestartet_um': iso(gestartet)} if gestartet else None, T0)

    def lauf(folge):   # folge: [(jetzt, lage)] -> alle Aktionen je Schritt, Merker am Ende (ueber json: wie der Speicher)
        m, out = merk_leer(), []
        for j, L in folge:
            a, m = schritt(L, m, j)
            m = json.loads(json.dumps(m))
            out.append(a)
        return out, m
    nach = T0 + ANLAUF_S + 60
    arten = lambda a: [(x['art'], x.get('id') or x.get('tag')) for x in a]
    # 1 neuer reifer Befund -> Benachrichtigung + Push genau einmal
    out, m = lauf([(nach, w(nach - 30, ['k1'])), (nach + 60, w(nach + 30, ['k1'])), (nach + 360, w(nach + 330, ['k1']))])
    ck(arten(out[0]) == [('notiz', NOTIZ_BEFUND), ('push', NOTIZ_BEFUND)] and out[1] == [] and out[2] == [], 'neuer reifer Befund: eine Meldung, dann Ruhe')
    ck('Text k1' in out[0][1]['text'] and out[0][1]['titel'] == 'Systemcheck: 1 neu', 'Meldung traegt den Text und den Titel wie die YAML')
    L = lage_aus({'ok': True, 'stand': {'befunde': ['laeuft', 'neu'], 'hinweise': ['h'], 'befund_reif': ['k1']},
                  'anzeige': {'befunde': ['l\u00e4uft', 'neu'], 'hinweise': ['h'], 'jung': ['neu']}}, None, T0)
    ck(zeigen(L) == (['l\u00e4uft'], ['Wird beobachtet: neu', 'h']) and L['befunde'] == ['l\u00e4uft', 'neu'] and zeigen({}) == ([], [])
       and zeigen({'befunde': ['x']}) == (['x'], []), 'UNREIF_GELB_V1: ein junger Befund steht bei den Hinweisen; nennt die App ihn nicht jung, bleibt er Befund')
    # 2 im Anlauf nichts, danach das noch Reife
    out, m = lauf([(T0 + 60, w(T0 + 30, ['k1'])), (T0 + ANLAUF_S - 1, w(T0 + ANLAUF_S - 30, ['k1'])), (nach, w(nach - 30, ['k1']))])
    ck(out[0] == [] and out[1] == [] and arten(out[2])[1] == ('push', NOTIZ_BEFUND), 'Anlauf: nichts neu, danach der noch reife Befund')
    out, _ = lauf([(T0 + 60, w(T0 + 30, ['k1'])), (nach, w(nach - 30, []))])
    ck(out == [[], []], 'Anlauf: ein Befund, der vorher verschwand, kommt nie')
    out, _ = lauf([(nach, w(nach - 30, ['k1'], gestartet=nach - 100))])
    ck(out == [[]], 'Anlauf zaehlt ab dem Neustart der App (gestartet_um des Motors)')
    # ENTWARNUNG_NACH_HALTEN_V1: der Waechter haelt den Befund noch 10 min, der Melder laeuft jede Minute: eine Meldung, eine Entwarnung
    out, m = lauf([(nach + 60 * n, w(nach + 300 * (n // 5) - 5, ['k1'] if n < 20 else [], befunde=None if n < 10 else [])) for n in range(40)])
    ck([x['titel'] for a in out for x in a if x['art'] == 'push'] == ['Systemcheck: 1 neu', 'Systemcheck: wieder OK'], 'gehaltener Befund: eine Meldung, eine Entwarnung')
    # 3 zweiter Befund kommt dazu: nur der neue im Push, die Benachrichtigung mit allen
    out, m = lauf([(nach, w(nach - 30, ['k1'])), (nach + 300, w(nach + 290, ['k1', 'k2']))])
    ck(arten(out[1]) == [('notiz', NOTIZ_BEFUND), ('push', NOTIZ_BEFUND)] and 'Text k2' in out[1][1]['text'] and 'Text k1' not in out[1][1]['text']
       and 'Text k1' in out[1][0]['text'] and out[1][0]['titel'] == 'Systemcheck: 1 neu \u00b7 2 insgesamt', 'zweiter Befund: Push nur der neue, Benachrichtigung alle')
    # 4 Hinweise nie
    out, _ = lauf([(nach, w(nach - 30, [], befunde=[]))])
    ck(out == [[]], 'nur Hinweise: keine Meldung')
    # 5 Entwarnung nur nach Meldung und 5 min ohne Befund
    out, m = lauf([(nach, w(nach - 30, ['k1'])), (nach + 60, w(nach + 50, [], befunde=[])), (nach + 60 + ENTWARNUNG_S - 1, w(nach + 300, [], befunde=[])),
                   (nach + 60 + ENTWARNUNG_S, w(nach + 350, [], befunde=[])), (nach + 60 + ENTWARNUNG_S + 60, w(nach + 400, [], befunde=[]))])
    ck(out[1] == [] and out[2] == [] and arten(out[3]) == [('notiz_weg', NOTIZ_BEFUND), ('push', NOTIZ_BEFUND)] and out[3][1]['titel'] == 'Systemcheck: wieder OK'
       and out[4] == [] and m['flag'] is False, 'Entwarnung genau nach 5 min ohne Befund, einmal')
    out, _ = lauf([(nach + i * 60, w(nach + i * 60 - 30, [], befunde=[])) for i in range(10)])
    ck(all(x == [] for x in out), 'ohne Meldung keine Entwarnung')
    out, _ = lauf([(nach, w(nach - 30, ['k1'])), (nach + 60, w(nach + 50, ['k1'], befunde=[])), (nach + 200, w(nach + 190, ['k1'])),
                   (nach + 400, w(nach + 390, ['k1'], befunde=[])), (nach + 400 + ENTWARNUNG_S - 1, w(nach + 690, ['k1'], befunde=[]))])
    ck(all(('push', NOTIZ_BEFUND) not in arten(x) for x in out[1:]), 'kurze Luecke (Waechter haelt reif): Entwarnung beginnt neu, keine zweite Meldung')
    # 6 verschwunden und spaeter wieder reif -> wieder gemeldet
    out, _ = lauf([(nach, w(nach - 30, ['k1'])), (nach + 3600, w(nach + 3590, [], befunde=['anderes'])), (nach + 7200, w(nach + 7190, ['k1']))])
    ck(arten(out[2])[-1] == ('push', NOTIZ_BEFUND), 'aus reif verschwunden, spaeter wieder reif: neue Meldung')
    # 7 TOT: Stand steht 25 min -> einmal; frisch -> wieder
    out, m = lauf([(nach, w(nach - 30, [])), (nach + STAND_MAX_S + TOT_NACH_S - 60, w(nach - 30, [], ok_=False)),
                   (nach + STAND_MAX_S + TOT_NACH_S + 30, w(nach - 30, [], ok_=False)), (nach + 2000, w(nach - 30, [], ok_=False)), (nach + 2100, w(nach + 2090, []))])
    ck(out[1] == [] and arten(out[2]) == [('notiz', NOTIZ_TOT), ('push', NOTIZ_TOT)] and out[3] == [] and arten(out[4]) == [('notiz_weg', NOTIZ_TOT), ('push', NOTIZ_TOT)]
       and out[2][1]['titel'] == 'Steuerung meldet sich nicht' and out[4][1]['titel'] == 'Steuerung meldet sich wieder', 'TOT nach 25 min einmal, wieder da einmal')
    L0 = lage_aus(None, None, T0)   # Motor nie erreicht: Uhr ab Start, wer vom letzten Stand
    out, _ = lauf([(nach, w(nach - 30, [])), (T0 + 99999, dict(L0))])
    ck(arten(out[1]) == [('notiz', NOTIZ_TOT), ('push', NOTIZ_TOT)], 'Motor nicht erreichbar: TOT (wer vom letzten Stand)')
    out, _ = lauf([(T0 + STAND_MAX_S + TOT_NACH_S + 60, dict(L0))])
    ck(out == [[]], 'nie ein Stand gesehen (wer unbekannt): kein TOT von hier')
    # 8 nie zwei Melder
    for wer in ('rechner', 'unbekannt'):
        out, m = lauf([(nach, w(nach - 30, ['k1'], wer=wer)), (T0 + 99999, dict(L0))])
        ck(out == [[], []] and m['wer'] == wer, 'wer %s: nie eine Meldung, auch kein TOT' % wer)
    out, m = lauf([(nach, w(nach - 30, ['k1'])), (nach + 60, w(nach + 50, ['k1'], wer='rechner'))])
    ck(arten(out[1]) == [('notiz_weg', NOTIZ_BEFUND), ('notiz_weg', NOTIZ_TOT)] and m['flag'] is False, 'Wechsel zu rechner: eigene Benachrichtigungen weg, kein Push')
    # 9 Neustart: Merker aus dem Speicher -> kein Doppel
    out1, m1 = lauf([(nach, w(nach - 30, ['k1']))])
    a, _m = schritt(w(nach + 60, ['k1']), json.loads(json.dumps(m1)), nach + 60)
    ck(a == [], 'Merker ueber den Speicher: nach dem Neustart kein Doppel')
    ck(merk_geladen({'fassung': 'X', 'flag': True}) == merk_leer() and merk_geladen('kaputt') == merk_leer(), 'fremder/kaputter Speicher: leer')
    # 10 Ziele
    ck(ziele_pruefen(['mobile_app_a', 'notify.mobile_app_b', 'tibber', 'mobile_app_a'], {'mobile_app_a', 'mobile_app_b'})[0] == ['mobile_app_a', 'mobile_app_b'], 'Ziele: nur Handys, ohne Doppel')
    ck(ziele_pruefen(['mobile_app_x'], set())[1] and ziele_pruefen(None)[0] == [] and ziele_pruefen('mobile_app_c')[0] == ['mobile_app_c'], 'Ziele: fehlender Dienst gemeldet, leer ok')
    ck(ziele_pruefen(['tibber', 'persistent_notification'], {'tibber', 'persistent_notification'}) == ([], ["kein Handy-Dienst: 'tibber'", "kein Handy-Dienst: 'persistent_notification'"]), 'Ziele: andere notify-Dienste nie')
    mi = dict(merk_leer(), wer='integration', flag=True, notiz='A \u00b7 B', gemeldet={'k1': 'A', 'k2': 'B'}, tot=True)
    w_ = wieder_anlegen(mi, dict(mi), [])
    ck([(x['art'], x['id']) for x in w_] == [('notiz', NOTIZ_BEFUND), ('notiz', NOTIZ_TOT)] and w_[0]['text'] == 'A \u00b7 B' and w_[0]['titel'] == 'Systemcheck: 2 Befunde'
       and not any(x['art'] == 'push' for x in w_), 'nach Start: Benachrichtigungen aus dem Merker neu, ohne Push')
    ck(wieder_anlegen(mi, dict(mi, wer='rechner'), []) == [] and wieder_anlegen(merk_leer(), dict(mi), []) == []
       and wieder_anlegen(mi, dict(mi, flag=False, tot=False), []) == [], 'nach Start: nichts beim Rechner, ohne alten Merker oder wenn der Schritt entwarnt')
    ck([x['id'] for x in wieder_anlegen(mi, dict(mi), [{'art': 'notiz_weg', 'id': NOTIZ_TOT}])] == [NOTIZ_BEFUND], 'nach Start: was der Schritt selbst anfasst, nicht doppelt')
    # 11 Schalter
    globals()['MELDER'] = False
    try:
        out, _ = lauf([(nach, w(nach - 30, ['k1']))])
        ck(out == [[]], 'MELDER False: nie eine Meldung')
    finally:
        globals()['MELDER'] = True
    n_ok, n_f = ok.count(True), ok.count(False)
    print('MELDER SELBSTTEST %d ok / %d FEHL' % (n_ok, n_f))
    return 0 if n_f == 0 else 1


MUTANTEN = [
    ("    if neu.get('wer') != 'integration' or not MELDER:\n        return []", "    if not MELDER:\n        return []", 'nach Start nur integration'),
    ("    if alt.get('flag') and neu.get('flag') and alt.get('notiz') and NOTIZ_BEFUND not in ids:", "    if alt.get('flag') and alt.get('notiz'):", 'nach Start nicht doppelt'),
    ("    if alt.get('tot') and neu.get('tot') and NOTIZ_TOT not in ids:", "    if False:", 'nach Start auch TOT'),
    ("    neu = [k for k in reif if k not in m['gemeldet']] if jetzt >= (lage.get('anlauf_bis') or 0) else []", "    neu = [k for k in reif if k not in m['gemeldet']]", 'Anlauf'),
    ("    m['gemeldet'] = {k: v for k, v in m['gemeldet'].items() if k in reif}", "    pass", 'verschwunden darf wieder'),
    ("        if m['flag'] and jetzt - m['ok_seit'] >= ENTWARNUNG_S:", "        if m['flag']:", 'Entwarnung erst nach 5 min'),
    ("        if m['flag'] and jetzt - m['ok_seit'] >= ENTWARNUNG_S:", "        if jetzt - m['ok_seit'] >= ENTWARNUNG_S:", 'Entwarnung nur nach Meldung'),
    ("    return not frisch(lage, jetzt) and jetzt - bezug > STAND_MAX_S + TOT_NACH_S", "    return not frisch(lage, jetzt) and jetzt - bezug > STAND_MAX_S", 'TOT erst nach 10 min'),
    ("    if tot(lage, jetzt) and not m['tot']:", "    if tot(lage, jetzt):", 'TOT nur einmal'),
    ("    if m['wer'] != 'integration' or not MELDER:", "    if not MELDER:", 'nie zwei Melder'),
    ("    if lage.get('wer') in WER:\n        m['wer'] = lage['wer']", "    if True:\n        m['wer'] = lage.get('wer')", 'wer vom letzten Stand'),
    ("    m['gemeldet'] = {k: str(v) for k, v in g.items() if isinstance(k, str)} if isinstance(g, dict) else {}", "    m['gemeldet'] = {}", 'Merker ueber den Speicher'),
    ("    if befunde or reif:   # ENTW", "    if False:   # ENTW", 'Entwarnung beginnt neu'),
    ("    if befunde or reif:   # ENTW", "    if befunde:   # ENTW", 'gehaltener Befund: keine Entwarnung und keine zweite Meldung'),
    ("    return [t for t in b if t not in jung], ['Wird", "    return b, ['Wird", 'jeder Aussetzer ist rot'),
    ("[t for t in b if t not in jung], ['Wird", "[], ['Wird", 'reife Befunde sind weg'),
    ("            'jung': _texte(an.get('jung')),", "            'jung': _texte(an.get('befunde')),", 'reife Befunde sind nur gelb'),
    ("        if not isinstance(n, str) or not n.startswith(ZIEL_FORM)", "        if not isinstance(n, str)", 'nur Handys'),
    ("    return bool(lage.get('ok')) and s is not None and -60 <= jetzt - s <= STAND_MAX_S", "    return s is not None", 'frisch nur mit ok und Alter'),
]


def mutanten() -> int:
    import os
    import subprocess
    import sys
    import tempfile
    src = open(os.path.abspath(__file__), encoding='ascii').read()
    kopf = src[:src.index('MUTANTEN = [')]
    rot = leben = 0
    for alt, neu, was in MUTANTEN:
        alt, neu = alt.replace('        if befunde:', '    if befunde:'), neu.replace('        if False:', '    if False:')
        if kopf.count(alt) != 1:
            print('  FEHL Mutant nicht eindeutig: %s' % was)
            leben += 1
            continue
        fd, p = tempfile.mkstemp(suffix='.py', prefix='mut_melder_')
        with os.fdopen(fd, 'w', encoding='ascii') as f:
            f.write(src.replace(alt, neu, 1))
        try:
            r = subprocess.run([sys.executable, '-B', p, '--selbsttest'], capture_output=True, text=True, timeout=120)
        finally:
            os.unlink(p)
        b = r.returncode != 0
        print('  %s %s' % ('rot ' if b else 'LEBT', was))
        rot, leben = rot + b, leben + (not b)
    print('MELDER MUTANTEN %d rot / %d leben' % (rot, leben))
    return 0 if leben == 0 else 1


if __name__ == '__main__':
    import sys as _s
    _s.exit(selbsttest() if '--selbsttest' in _s.argv else (mutanten() if '--mutanten' in _s.argv else 2))
