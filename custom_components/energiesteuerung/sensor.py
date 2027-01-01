# -*- coding: ascii -*-
"""STANDORT_LAGE_V1 (15.12.2026, Nachbesserung Zweitpruefung Paket 13, S3): traegt der Zustand des Motors standort_lage {overlay, angewandt, grund}
(MOTOR_V16: nur mit Overlay; das Mischen von Basis und Overlay beim Start), haengt der Sensor Motor (MotorStatus) zwei Attribute an: standort_lage
(die drei Felder, geprueft) und standort_hinweis (Klartext: gelten die Aenderungen von hier oder nicht, mit Grund). Ohne das Feld: Attribute wie
vorher (kein Schluessel mehr). Keine Meldung (persistent_notification) -- das Gesicht ruft keinen Dienst. Schalter STANDORT_LAGE_ZEIGEN.
Gesicht (GESICHT_V1): Sensoren aus dem Motor -- Status, Heartbeat, Laeufe heute. Nur lesend.
GERAETE_GESICHT_V1 (GESICHT_V16, Bau 1): dazu je Geraet des Standorts sensor.energiesteuerung_geraet_<id> (GeraetSensor) aus zustand.geraete des
Hauptmotors -- Zustand ein Wort aus GERAET_WORTE, Attribute grund, stufe, steller, scharf, stellt_hier (ja/nein: stellt die App hier etwas;
die Kennungen bleiben im Zustand), zeuge; STILLE_WERTE_V1: kein Stand, kein Alter. Neue Geraete entstehen
beim naechsten Abruf (Hoerer am Koordinator), ohne Neustart; ein Motor ohne das Feld: keine Geraete-Sensoren, kein Fehler. Nur lesend.
SATZ_ANZEIGE_V1 (GESICHT_V19, Paket 11): dazu die Attribute formel ({start, stop, freigabe}), probe ({auftrag, kanal}) und satz (die Regel als
ein Satz, GERAET_SATZ_V1 im Motor) -- unveraendert durchgereicht aus zustand.geraete.<stellweg> (geraet_durch); fehlt ein Feld oder hat es die
falsche Form: None. Keine eigene Rechnung in HA.
SYSTEMCHECK_V1 (19.12.2026, Paket P2, melder.py MELDER_V1): dazu sensor.energiesteuerung_systemcheck -- der Systemcheck des Waechters der App
(GET /api/v1/waechter, liest der Melder): Zustand = Zahl der Befunde (wie der Systemcheck am Referenzstandort), Attribute befunde, hinweise (Wortliste),
ampel, text, stand (nur, wenn er nicht frisch ist: STILLE_WERTE_V1), wer_meldet (Klartext), gemeldet; ohne frischen Stand des Waechters unbekannt mit grund. Kein CoordinatorEntity: er
zeigt gerade dann etwas, wenn der Motor schweigt. Nur lesend; gemeldet wird im Melder (nur ohne Rechner).
ANMELDEN_V1 (GESICHT_V20, Paket 13): dazu grund_klartext, test, anmeldung, quelle aus zustand.geraete.<stellweg> (geraet_mehr) -- nur die Felder, die
der Motor liefert; ohne sie sind die Attribute wie V19.
SCHALT_TEST_ANZEIGE_V1 (Paket 39): dazu sensor.energiesteuerung_schalt_test -- der laufende, sonst der juengste Schalt-Test aus zustand.schalt_tests:
Zustand laeuft/bestanden/nicht_bestanden/nicht_gelaufen/keiner, Attribute geraet, schritt, schritte, start, stand, grund, tests. Nur lesend.
STILLE_WERTE_V1 (Paket 77, 01.01.2027): kein Attribut einer Entity traegt einen Wert, der sich mit jeder Abfrage aendert (Alter, Uhrzeit des letzten
Laufs). HA schreibt sonst je Abfrage eine Zeile in seine Datenbank, auch wenn sich nichts getan hat (gemessen: elf Geraete, 42 MB am Tag);
_unrecorded_attributes spart nur die Attribute, nicht die Zeile. Steht etwas, sagt es seit wann (eine feste Uhrzeit); das genaue Alter hat die App.
Dauertest: ein/claude/dialog/test_stille_werte.py (jede Entity)."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import callback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .gesicht import GERAET_WORTE, LOGGER, MotorEntity, MotorKoordinator, geraet_durch, geraet_mehr, geraet_name, geraet_stellt, geraet_wort, fenster_liste, koordinator, stellt_geraete
from . import melder as _melder, schalt_anzeige as _sa, vorhaben as _vorhaben

PARALLEL_UPDATES = 0
PREIS_AKTION = True   # PREIS_AKTION_V1 (20.12.2026): Preis-Spiegel fuer Tibber/Nord Pool/Green Planet Energy (preis_aktion.py). Rueckweg: sed -i 's/^PREIS_AKTION = True/PREIS_AKTION = False/' sensor.py
STANDORT_LAGE_ZEIGEN = True   # STANDORT_LAGE_V1 (S3). Rueckweg: sed -i 's/^STANDORT_LAGE_ZEIGEN = True/STANDORT_LAGE_ZEIGEN = False/' sensor.py
SCHALT_TEST_SENSOR = True   # SCHALT_TEST_ANZEIGE_V1 (Paket 39). Rueckweg: sed -i 's/^SCHALT_TEST_SENSOR = True/SCHALT_TEST_SENSOR = False/' sensor.py
STANDORT_GILT = 'Die \u00c4nderungen von hier (Ger\u00e4te, Ziele, Einstellungen) gelten.'
STANDORT_GILT_NICHT = 'Die \u00c4nderungen von hier (Ger\u00e4te, Ziele, Einstellungen) gelten gerade nicht \u2013 es gilt die Einrichtung ohne sie. Grund: %s'
# (Feld in leselauf, Schluessel, Name) -- Woerter fuer alle im Haus (REGELN 11.83), kein Fachwort
LAEUFE = (
    ('gleich', 'laeufe_gleich', 'Motor L\u00e4ufe heute wie geplant'),
    ('fehlt', 'laeufe_fehlt', 'Motor L\u00e4ufe heute ausgefallen'),
    ('extra', 'laeufe_extra', 'Motor L\u00e4ufe heute ungeplant'),
    ('ohne_beleg', 'laeufe_ohne_beleg', 'Motor L\u00e4ufe heute ohne Nachweis'),
)


def preis_sensor(hass, entry, dazu) -> None:
    """PREIS_AKTION_V1; PREIS_GLEICH_V1: auch, wenn Tibber (Nord Pool, Green Planet) erst spaeter eingerichtet wird -- dann, sobald es da ist, genau einmal."""
    from homeassistant.config_entries import SIGNAL_CONFIG_ENTRY_CHANGED
    from homeassistant.helpers.dispatcher import async_dispatcher_connect
    from . import preis_aktion as _pa
    da: list[tuple[str, str, str]] = []

    @callback
    def pruefen(_was=None, _e=None) -> None:
        q = _pa.quelle_finden(hass) if not da else None
        if q is not None:
            da.append(q)
            dazu([PreisAktion(entry, *q)])
    pruefen()
    if not da:
        entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_CONFIG_ENTRY_CHANGED, pruefen))


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    k = koordinator(hass, entry)
    async_add_entities([MotorStatus(k), MotorHeartbeat(k)] + [MotorLaeufe(k, *x) for x in LAEUFE])
    async_add_entities([Systemcheck(await _melder.holen(hass, entry))])   # SYSTEMCHECK_V1
    if SCHALT_TEST_SENSOR:   # SCHALT_TEST_ANZEIGE_V1
        async_add_entities([SchaltTest(k)])
    _vorhaben.anlegen(hass, async_add_entities)   # VORHABEN_V1: erst mit dem ersten Eintrag
    if PREIS_AKTION:   # PREIS_AKTION_V1: nur, wenn eine der Preis-Integrationen eingerichtet ist
        preis_sensor(hass, entry, async_add_entities)
    bekannt: set[str] = set()   # GERAETE_GESICHT_V1: ids mit Sensor (ein entfernter Sensor nimmt seine id wieder heraus)
    gemeldet: set[str] = set()

    @callback
    def neue_geraete() -> None:
        L, weg = fenster_liste(k.data)
        for x in weg:
            if x not in gemeldet:   # eine unbrauchbare id nie still, aber einmal je Lauf
                gemeldet.add(x)
                LOGGER.error('Gesicht: Ger\u00e4t unter %s ohne g\u00fcltige Kennung (a-z, 0-9, _) oder doppelt -- kein Sensor', x)
        neu = [i for i in (L or {}) if i not in bekannt]
        if neu:
            bekannt.update(neu)
            async_add_entities([GeraetSensor(k, i, bekannt) for i in neu])
    neue_geraete()
    entry.async_on_unload(k.async_add_listener(neue_geraete))
    if entry.options.get('ohmpilot'):   # OHMPILOT_V1
        from . import ohmpilot_ha as _ohm
        async_add_entities(_ohm.sensoren(hass, entry))
    if entry.options.get('evcc'):   # EVCC_DIREKT_V1
        from . import evcc_ha as _ev
        _ev.anlegen(hass, entry, 'sensor', async_add_entities)


def standort_lage(z: Any) -> dict[str, Any]:
    """STANDORT_LAGE_V1: Zustand des Motors -> {} ohne standort_lage (oder falsche Form), sonst {standort_lage: {overlay, angewandt, grund},
    standort_hinweis: Klartext}. Ohne Overlay (overlay nicht true) kein Hinweis."""
    L = z.get('standort_lage') if isinstance(z, dict) else None
    if not isinstance(L, dict):
        return {}
    ov, an, gr = L.get('overlay') is True, L.get('angewandt'), L.get('grund')
    an = an if isinstance(an, bool) else None
    gr = gr.strip()[:300] if isinstance(gr, str) and gr.strip() else None
    h = None
    if ov:
        h = STANDORT_GILT if an is True else STANDORT_GILT_NICHT % (gr or 'unbekannt')
    return {'standort_lage': {'overlay': ov, 'angewandt': an, 'grund': gr}, 'standort_hinweis': h}


class MotorStatus(MotorEntity, SensorEntity):
    """OK / WARNUNG / FEHLER, wie der Motor es meldet; grund als Attribut."""

    _unrecorded_attributes = frozenset({'klar'})   # MELDUNG_KLAR_V1: abgeleitet, gehoert nicht in die Datenbank
    _attr_icon = 'mdi:engine-outline'

    def __init__(self, k: MotorKoordinator) -> None:
        super().__init__(k, 'sensor', 'status', 'Motor')

    @property
    def native_value(self) -> str | None:
        w = self._feld('status')
        return w if isinstance(w, str) else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        a = {'grund': self._feld('grund'), 'betrieb': self._feld('betrieb'), 'scharf': stellt_geraete(self.coordinator)[0],   # STELLT_ECHT_V1: eine Wahrheit mit 'Motor stellt Geraete'
             'gestartet_um': self._feld('gestartet_um'), 'version': self._feld('version'),
             'neustart_noetig': self._feld('neustart_noetig') is True,
             'klar': _melder.klar(self._feld('grund')) if self._feld('grund') and self._feld('status') != 'OK' else None}   # NEUSTART_SAGEN_V1
        if STANDORT_LAGE_ZEIGEN:
            a.update(standort_lage(self.coordinator.data))
        return a


class SchaltTest(CoordinatorEntity[MotorKoordinator], SensorEntity):
    """SCHALT_TEST_ANZEIGE_V1: der laufende, sonst der juengste Schalt-Test. Motor tot oder eine App ohne die Auskunft: nicht verfuegbar. Nur lesend."""

    _attr_has_entity_name = False
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ['laeuft', 'bestanden', 'nicht_bestanden', 'nicht_gelaufen', 'keiner']
    _attr_icon = 'mdi:clipboard-check-outline'
    _attr_translation_key = 'schalt_test'
    _unrecorded_attributes = frozenset({'schritte', 'tests'})
    WORTE = {'fehl': 'nicht_bestanden', 'kein_test': 'nicht_gelaufen'}

    def __init__(self, k: MotorKoordinator) -> None:
        super().__init__(k)
        self._attr_unique_id = 'motor_schalt_test'
        self._attr_name = 'Schalt-Test'
        self.entity_id = 'sensor.energiesteuerung_schalt_test'

    def _tests(self) -> dict[str, Any] | None:
        T = (self.coordinator.data or {}).get('schalt_tests')
        return T if isinstance(T, dict) else None

    @property
    def available(self) -> bool:
        return super().available and self._tests() is not None

    @property
    def native_value(self) -> str:
        w = _sa.wort(_sa.juengster(self._tests())[1])
        return self.WORTE.get(w, w)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        T = self._tests() or {}
        e = _sa.juengster(T)[1] or {}
        t = lambda x: x if isinstance(x, str) else None
        return {'geraet': t(e.get('name')), 'schritt': _sa.aktuell(e), 'schritte': ['%s %s' % (_sa.ZEICHEN[s], x) for s, x in _sa.schritte(e, roh=True)],
                'start': t(e.get('start')), 'stand': t(e.get('stand')), 'grund': t(e.get('grund')) if _sa.wort(e) in self.WORTE else None,
                'tests': {str(x.get('name') or sw): {'ergebnis': _sa.WORTE[_sa.wort(x)], 'stand': t(x.get('stand')), 'gilt_bis': t(x.get('gilt_bis'))}
                          for sw, x in ((sw, _sa.eintrag(T, sw)) for sw in _sa.reihe(T))}}


class Systemcheck(SensorEntity):
    """SYSTEMCHECK_V1: der Systemcheck des Waechters der App, aus dem Melder (melder.py). Zustand = Zahl der Befunde; ohne frischen Stand unbekannt."""

    _unrecorded_attributes = frozenset({'klar'})   # MELDUNG_KLAR_V1: abgeleitet, gehoert nicht in die Datenbank
    _attr_has_entity_name = False
    _attr_should_poll = False
    _attr_icon = 'mdi:shield-check-outline'
    _attr_translation_key = 'systemcheck'

    def __init__(self, m: Any) -> None:
        self._m = m
        self._attr_unique_id = 'motor_systemcheck'
        self._attr_name = 'Systemcheck'
        self.entity_id = 'sensor.energiesteuerung_systemcheck'

    async def async_added_to_hass(self) -> None:
        self._m.hoerer.append(self.async_write_ha_state)
        self.async_on_remove(lambda: self._m.hoerer.remove(self.async_write_ha_state) if self.async_write_ha_state in self._m.hoerer else None)

    @property
    def native_value(self) -> int | None:
        return len(self._m.sicht()[0]) if self._m.frisch() else None

    @property
    def icon(self) -> str:
        b, h, _still = self._m.sicht()
        return 'mdi:shield-alert' if b or self._m.tot() else ('mdi:shield-half-full' if h else 'mdi:shield-check')

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        L, m = self._m.lage, self._m.merk
        fr = self._m.frisch()
        b, h, still = self._m.sicht()   # NEUSTART_STILL_V1
        nb, nh = len(b), len(h)
        if not fr:
            text = ('Die App bekommt keine Werte aus Home Assistant' if self._m.ohne_werte() else 'Die App meldet sich nicht') if self._m.tot() else 'Die App hat sich noch nicht gemeldet. Nach einem Neustart dauert das bis zu zwei Minuten'
        else:
            text = 'OK' if nb == 0 and nh == 0 else ' \u00b7 '.join(x for x in (('%d Befund%s' % (nb, 'e' if nb != 1 else '')) if nb else '',
                                                                              ('%d Hinweis%s' % (nh, 'e' if nh != 1 else '')) if nh else '') if x)
        su = L.get('stand_um')
        return {'befunde': b, 'hinweise': h, 'ampel': 'rot' if nb or self._m.tot() else 'wartet' if not fr and self._m.gerade_neu() else ('gelb' if nh or not fr else 'gruen'), 'text': text,
                'anlauf': self._m.im_anlauf(), 'beobachtet': still,
                'stand': datetime.fromtimestamp(su).astimezone().isoformat(timespec='seconds') if su and not fr and not self._m.ohne_werte() else None,   # STILLE_WERTE_V1: steht er, ist er fest
                'grund': None if fr else (L.get('grund') or self._m.fehler), 'wer_meldet': _melder.WER_TEXT.get(m.get('wer')),
                'gemeldet': sorted((m.get('gemeldet') or {}).values()), 'melder': _melder.MELDER_VERSION, 'klar': [_melder.klar(x) for x in b + h]}   # MELDUNG_KLAR_V1


class MotorHeartbeat(MotorEntity, SensorEntity):
    """Zeitpunkt der letzten Runde der Hauptschleife (herzschlag_um); das Alter rechnet die Anzeige aus der Uhr -- es haengt nicht daran,
    ob HA den Zustand neu schreibt (Zweitpruefer 4)."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP

    def __init__(self, k: MotorKoordinator) -> None:
        super().__init__(k, 'sensor', 'heartbeat', 'Motor Heartbeat')

    @property
    def native_value(self) -> datetime | None:
        w = self._feld('herzschlag_um')
        try:
            t = datetime.fromisoformat(w) if isinstance(w, str) else None
        except ValueError:
            return None
        return t if t is not None and t.tzinfo is not None else None


class MotorLaeufe(MotorEntity, SensorEntity):
    """Ein Zaehler aus leselauf (heute)."""

    _attr_icon = 'mdi:counter'

    def __init__(self, k: MotorKoordinator, feld: str, schluessel: str, name: str) -> None:
        super().__init__(k, 'sensor', schluessel, name)
        self._f = feld

    @property
    def native_value(self) -> int | None:
        w = self._feld('leselauf', self._f)
        return w if isinstance(w, int) and not isinstance(w, bool) else None


class GeraetSensor(CoordinatorEntity[MotorKoordinator], SensorEntity):
    """GERAETE_GESICHT_V1: ein Geraet des Standorts aus zustand.geraete des Hauptmotors (GERAET_V1 Abschnitt 5). Zustand = ein Wort aus GERAET_WORTE
    (unbekanntes Wort oder zu alter Stand: Fehler mit Grund); Motor tot oder Geraet nicht mehr im Zustand: nicht verfuegbar. Nur lesend."""

    _attr_has_entity_name = False
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = list(GERAET_WORTE)
    _attr_icon = 'mdi:power-plug-outline'
    _attr_translation_key = 'geraet'

    def __init__(self, k: MotorKoordinator, gid: str, bekannt: set[str]) -> None:
        super().__init__(k)
        self._gid = gid
        self._bekannt = bekannt
        self._attr_unique_id = 'motor_geraet_' + gid
        self.entity_id = 'sensor.energiesteuerung_geraet_' + gid

    async def async_will_remove_from_hass(self) -> None:
        self._bekannt.discard(self._gid)   # entfernt (Registry, Entladen): kommt das Geraet wieder, entsteht der Sensor neu

    def _e(self) -> dict[str, Any] | None:
        return (fenster_liste(self.coordinator.data)[0] or {}).get(self._gid)

    @property
    def available(self) -> bool:
        return super().available and self._e() is not None

    @property
    def name(self) -> str:
        return geraet_name(self._e() or {}, self._gid)

    @property
    def native_value(self) -> str | None:
        e = self._e()
        return geraet_wort(e)[0] if e is not None else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        e = self._e() or {}
        st = e.get('stufe')
        b = lambda x: x if isinstance(x, bool) else None
        t = lambda x: x if isinstance(x, str) else None
        w_ = getattr(self.coordinator, 'aussen', None)
        at = (getattr(w_, 'alt_text', None) or {}).get(self._gid)   # GERAETE_ALT_V1: was der Schutz bei zu altem Stand tat
        gr = geraet_wort(e)[1] if e else None
        return {'grund': ('%s -- %s' % (gr, at) if gr else at) if at else gr, 'stufe': st if isinstance(st, int) and not isinstance(st, bool) else None,
                'steller': t(e.get('steller')), 'scharf': b(e.get('scharf')), 'stellt_hier': geraet_stellt(e.get('stellt_hier')) if e else None, 'zeuge': e.get('zeuge'),
                **geraet_durch(e), **geraet_mehr(e)}   # SATZ_ANZEIGE_V1: formel, probe, satz aus dem Motor, sonst None; ANMELDEN_V1: grund_klartext, test, anmeldung, quelle


class PreisAktion(SensorEntity):
    """PREIS_AKTION_V1: sensor.energiesteuerung_preis_aktion -- Zustand = Zahl der Preise, Attribute reihe, reihe_einheit, quelle, stand, grund.
    Nur lesend (die Aktion der Preis-Integration liefert eine Antwort, sie stellt nichts). PREIS_AKTION_V2: nach einem Fehlschlag bald neu
    versuchen (preis_aktion.warten_s), eine Reihe, die die Zeit ab jetzt noch abdeckt, mit ihrem alten `stand` stehen lassen, Grund mit Ausnahme."""
    _attr_has_entity_name = False
    _attr_should_poll = False
    _attr_icon = 'mdi:cash-clock'
    _unrecorded_attributes = frozenset({'reihe'})

    def __init__(self, entry, domain: str, dienst: str, entry_id: str) -> None:
        from . import preis_aktion as _pa
        self._entry, self._q = entry, (domain, dienst, entry_id)
        self._attr_unique_id = entry.entry_id + '_preis_aktion'
        self._attr_name = _pa.name(domain)
        self.entity_id = 'sensor.energiesteuerung_preis_aktion'
        self._attr_native_value = None
        self._attr_extra_state_attributes = {'quelle': '%s.%s' % (domain, dienst), 'reihe': [], 'reihe_einheit': None, 'stand': None, 'grund': 'noch nicht geholt'}
        self._n_fehl, self._nach, self._laeuft, self._weg = 0, None, False, False   # PREIS_AKTION_V2: Fehlschlaege in Folge, geplanter Versuch, Lauf aktiv, entfernt

    async def async_added_to_hass(self) -> None:
        from datetime import timedelta
        from homeassistant.helpers.event import async_track_time_interval
        from . import preis_aktion as _pa
        self.async_on_remove(async_track_time_interval(self.hass, self._takt, timedelta(seconds=_pa.TAKT_S)))
        self.async_on_remove(self._entfernt)   # PREIS_AKTION_V2: kein Versuch nach dem Entfernen
        self.hass.async_create_task(self._takt(None))   # nie das Einrichten aufhalten (die Aktion fragt das Netz)

    @callback
    def _entfernt(self) -> None:   # PREIS_AKTION_V2: ein Lauf, der beim Entfernen noch wartet, plant danach nichts mehr und schreibt nichts
        self._weg = True
        self._nach_abbrechen()

    @callback
    def _nach_abbrechen(self) -> None:
        if self._nach is not None:
            self._nach()
            self._nach = None

    async def _takt(self, _jetzt) -> None:
        from datetime import timedelta
        from homeassistant.helpers.event import async_track_point_in_utc_time
        from homeassistant.util import dt as dt_util
        from . import preis_aktion as _pa
        if self._laeuft or self._weg:   # PREIS_AKTION_V2: Takt und neuer Versuch nie zugleich; entfernt -> nichts
            return
        self._laeuft = True
        try:
            self._nach_abbrechen()
            r, u, g = await _pa.holen(self.hass, *self._q)
        finally:
            self._laeuft = False
        if self._weg:   # waehrend des Holens entfernt
            return
        a = dict(self._attr_extra_state_attributes)
        if g is None:
            self._n_fehl = 0
            a.update(reihe=r, reihe_einheit=u, stand=dt_util.now().isoformat(timespec='seconds'), grund=None)
            self._attr_native_value = len(r)
        else:
            self._n_fehl += 1
            w = _pa.warten_s(self._n_fehl)
            self._nach = async_track_point_in_utc_time(self.hass, self._takt, dt_util.utcnow() + timedelta(seconds=w))
            alt = a.get('reihe')
            if _pa.deckt(alt, dt_util.now()):   # PREIS_AKTION_V2: die gute Reihe deckt die Zeit noch ab -> bleibt, mit ihrem alten stand
                a.update(grund='es gilt der letzte Stand von %s, neuer Versuch in %d s -- %s' % (str(a.get('stand') or '?')[11:16], w, g[:150]))
            else:   # nichts mehr abgedeckt: ohne frische Reihe ist der Sensor ohne Wert (preis_quelle: Entity unbekannt) -- nie alte Preise als neu
                a.update(reihe=[], reihe_einheit=None, grund='neuer Versuch in %d s -- %s' % (w, g[:170]))
                self._attr_native_value = None
        self._attr_extra_state_attributes = a
        self.async_write_ha_state()

