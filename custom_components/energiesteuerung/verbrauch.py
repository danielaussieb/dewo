"""verbrauch.py -- VERBRAUCH_FRAGE_V1 (22.12.2026, BAU_2026-12-81 Par. 5): die Seite "Wie viel hat die Heizung bisher im Jahr verbraucht?"

Eine Seite fuer die Einrichtung (config_flow.py) und fuer Konfigurieren (optionen.py): Formular, Ablauf und was davon gespeichert wird. Gerechnet wird in
basis/heizverbrauch.py, gelesen in vergangenheit.py. Fuer den Plan bleibt heizwaerme_kwh_jahr die eine Groesse; was der Mensch eingetragen hat, steht als Text
daneben bei den Antworten der Einrichtung (kern.VERBRAUCH_ID) und gilt nur, solange es zu dieser Groesse gehoert."""
from __future__ import annotations

import json

import voluptuous as vol

from homeassistant.data_entry_flow import section
from homeassistant.helpers import selector

from . import kern as _kern
from .basis import heizverbrauch as _heiz

DUSCHE = [selector.SelectOptionDict(value='ja', label='Ja'), selector.SelectOptionDict(value='nein', label='Nein')]
FELDER = ('menge', 'einheit', 'menge2', 'einheit2', 'flaeche', 'baujahr')
COP = {'sole': 4.3}   # wie der Verteiler ohne Angabe rechnet (WP_COP_VORGABE_V1); sonst heizverbrauch.COP
OHNE_FLAECHE = ' Wohnfl\u00e4che und Baujahr z\u00e4hlen daneben nicht mit.'
ANDERE_FEHLT = '\n\nDie zweite Heizung fehlt in dieser Zahl. Hat sie mitgeheizt, geh zur\u00fcck und trag sie mit ein.'
TEXT_MAX = 40         # laenger ist keine Zahl von einer Rechnung


def cop(kennwert, quelle) -> float | None:
    """Die Leistungszahl, mit der der Plan zurueckrechnet: die Angabe des Hauses, sonst die Vorgabe seiner Waermequelle (None = die von heizverbrauch)."""
    return kennwert if isinstance(kennwert, (int, float)) and not isinstance(kennwert, bool) else COP.get(quelle)


def lesen(text, kwh) -> dict:
    """Der gespeicherte Text -> {feld: Eingabe}, {} ohne ihn oder wenn der Plan inzwischen mit einer anderen Zahl rechnet. Rechnet er mit keiner (kwh None: die
    Heizung war zwischendurch nicht im Plan), gilt die Eingabe weiter."""
    try:
        d = json.loads(text)
        return {k: d[k] for k in FELDER if isinstance(d.get(k), str)} if kwh is None or d.get('kwh') == kwh else {}
    except (TypeError, ValueError, AttributeError):
        return {}


def abzug(text) -> bool | None:
    """War das Duschwasser in der gespeicherten Rechnung enthalten? None = unbekannt."""
    try:
        w = json.loads(text).get('warmwasser')
        return w if isinstance(w, bool) else None
    except (TypeError, ValueError, AttributeError):
        return None


def nachziehen(text, kwh, cop_) -> tuple | None:
    """Kam die Heizwaerme aus dem Strom der Waermepumpe, und rechnet der Plan ihn jetzt mit einer anderen Leistungszahl? -> (kWh, Text) neu gerechnet, sonst None."""
    e, ww = lesen(text, kwh), abzug(text)
    if kwh is None or ww is None or 'wp_strom_kwh' not in (e.get('einheit'), e.get('einheit2')):
        return None
    r = _heiz.aus_verbrauch([(e.get('menge'), e.get('einheit')), (e.get('menge2'), e.get('einheit2'))], ww, cop_)
    if r['fehler'] or int(r['kwh']) == kwh:
        return None
    return int(r['kwh']), json.dumps(dict(e, kwh=int(r['kwh']), warmwasser=ww), sort_keys=True)


def nachgezogen(alt, neu) -> str:
    return 'Aus dem Strom der W\u00e4rmepumpe neu gerechnet: %s statt %s kWh Heizw\u00e4rme im Jahr.' % (_heiz.wort(neu), _heiz.wort(alt))


async def vorschlag(hass, lage, wahl) -> dict | None:
    """Kennt Home Assistant den Bedarf schon aus dem Gaszaehler? -> Ergebnis wie heizverbrauch oder None. Heizt schon eine Waermepumpe oder Holz mit, misst er nur einen Teil."""
    from . import vergangenheit as _v
    if not lage['gas_allein']:
        return None
    el = wahl.get('wp.el_w')
    lief = await _v.waermepumpe_lief(hass, el if isinstance(el, list) else [el] if el else [])
    if lief or (lief is None and lage['gas_heute']):   # neben dem Gas steht eine Waermepumpe, von der niemand weiss, ob sie schon heizt
        return None
    return await _v.heizwaerme_aus_gas(hass, wahl.get('aussen.kessel_c'), lage['warmwasser'])


class Seite:
    """Ein Durchgang der Seite. heute: die Heizwaerme, mit der der Plan jetzt rechnet (None = ohne Angabe); text: die gespeicherte Eingabe dazu."""

    def __init__(self, heute, text, warmwasser, cop_=None, konfig=False, zuerst=()):
        self.heute, self.warmwasser, self.cop, self.konfig = heute, warmwasser, cop_, konfig
        self.einheiten = [k for k in zuerst if k in _heiz.EINHEITEN] + [k for k in _heiz.EINHEITEN if k not in zuerst]   # womit das Haus heizt, steht vorn
        self.frueher = [k for k in _heiz.EINHEITEN if zuerst and k not in zuerst]   # die letzte Rechnung kann noch von der alten Heizung sein
        self.eine = len({k for k, L in _kern.HEIZ_EINHEITEN if set(L) & set(zuerst)}) == 1
        self.mehrere = len({k for k, L in _kern.HEIZ_EINHEITEN if set(L) & set(zuerst)}) > 1
        self.ein = lesen(text, heute)
        self.alt = dict(self.ein)
        self.ww, alt = warmwasser, abzug(text)
        self.wechsel = alt not in (None, warmwasser) and bool({'menge', 'menge2'} & set(self.ein))
        self.dusche = None     # wechsel: das Duschwasser wird heute anders warm als bei der gespeicherten Rechnung -- ob es in dieser Menge steckt, weiss nur der Mensch
        self.erg = None        # das Ergebnis, das auf der zweiten Seite steht bzw. gilt
        self.frage = None      # die Eingabe, nach der gerade gefragt ist (Haken "Zahl und Einheit stimmen so")
        self.satz, self.fehler = '', {}

    def vorschlagen(self, r):
        """VERGANGENHEIT_V1: das Ergebnis aus dem Gaszaehler; es gilt erst nach dem Ja."""
        self.erg = dict(r, text='Home Assistant kennt deinen Gasz\u00e4hler. %s\n\nWas neben dem Gas heizt, zum Beispiel ein Ofen, ist darin nicht enthalten.' % r['text'])

    def eingabe(self, u) -> str:
        """Die Eingabe der Seite -> 'zeigen' (die Seite kommt wieder), 'pruefen' (zweite Seite), 'fertig' (erg gilt), 'leer' (uebliches Haus), 'bleibt' (nichts geaendert)."""
        noch, ohne = u.get('noch') or {}, u.get('unbekannt') or {}
        roh = {'menge': u.get('menge'), 'einheit': u.get('einheit'), 'menge2': noch.get('menge'), 'einheit2': noch.get('einheit'), 'flaeche': ohne.get('flaeche'), 'baujahr': ohne.get('baujahr')}
        gefragt, self.frage = self.frage, None
        self.ein = e = {k: str(w).strip() for k, w in roh.items() if w is not None and str(w).strip()}
        self.satz, self.fehler = '', {}
        if any(len(w) > TEXT_MAX for w in e.values()):
            return self._nein('menge', 'Bitte nur die Zahl eintragen, zum Beispiel 1.500 oder 14,5.')
        if not {'menge', 'menge2', 'flaeche', 'baujahr'} & set(e):
            if not self.alt and (self.heute is not None or self.konfig):
                return 'bleibt'
            return 'leer'   # EINE_RUNDE_V1: was dann gilt, steht schon auf der Seite
        if {'menge', 'menge2'} & set(e):
            for n, feld in (('', 'menge'), ('2', 'noch')):
                if 'einheit' + n in e and 'menge' + n not in e:
                    return self._nein(feld, 'Bitte auch die Menge eintragen oder die Einheit wieder leeren.')
            L = [(e.get('menge'), e.get('einheit')), (e.get('menge2'), e.get('einheit2'))]
            self.dusche = u.get('dusche')
            self.ww = self.dusche == 'ja' if self.wechsel else self.warmwasser
            r = _heiz.aus_verbrauch(L, self.ww, self.cop)
            if r['fehler']:
                erste = next((i for i, (m, x) in enumerate(L) if m and (not (_heiz.zahl(m) or 0) > 0 or x not in _heiz.EINHEITEN)), 0)
                return self._nein('noch' if erste else 'menge', r['fehler'])
            if self.wechsel and self.dusche not in ('ja', 'nein'):
                self.fehler = {'dusche': 'waehlen'}
                return 'zeigen'
            if self.mehrere and not {'menge', 'menge2'} <= set(e):   # zwei Heizungen, eine Menge
                r = dict(r, text=r['text'] + ANDERE_FEHLT, rueckfrage=r['rueckfrage'] and r['rueckfrage'] + ANDERE_FEHLT)
            ohne = {'flaeche', 'baujahr'} & set(e)   # die Menge geht vor; stehen bliebe es sonst, als zaehlte es mit
            if ohne:
                self.ein = e = {k: w for k, w in e.items() if k not in ohne}
                r = dict(r, text=r['text'] + OHNE_FLAECHE, rueckfrage=r['rueckfrage'] and r['rueckfrage'] + OHNE_FLAECHE)
        else:
            self.ww = self.warmwasser
            r = _heiz.aus_flaeche(e.get('flaeche'), e.get('baujahr'), self.ww)
            if r['fehler']:
                return self._nein('unbekannt', r['fehler'])
        self.erg = r
        if r['rueckfrage']:
            if u.get('stimmt') is True and gefragt == (e, self.ww):
                return 'fertig'
            self.frage, self.satz = (e, self.ww), r['rueckfrage']
            return 'zeigen'
        return 'pruefen'

    def _nein(self, feld, satz):
        """Ein Fehler am Feld; in einem eingeklappten Abschnitt zeigt Home Assistant keinen, dort steht er oben (der Abschnitt ist offen, sobald etwas darin steht)."""
        self.satz = satz if feld == 'menge' else '%s: %s' % ({'noch': 'Zweite Heizung', 'unbekannt': 'Verbrauch nicht bekannt?'}[feld], satz)
        self.fehler = {'menge' if feld == 'menge' else 'base': 'verbrauch'}
        return 'zeigen'

    def schema(self) -> vol.Schema:
        e = self.ein
        opt = lambda name, w: vol.Optional(name, description={'suggested_value': w}) if w else vol.Optional(name)
        zahl = selector.TextSelector()   # als Text: ein Zahlenfeld von Home Assistant liest 1.500 als 1,5
        einheit = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=k, label=_heiz.EINHEITEN[k][0] + (' (fr\u00fchere Heizung)' if k in self.frueher else '')) for k in self.einheiten],
                                                                         mode=selector.SelectSelectorMode.DROPDOWN))
        zu = lambda *felder, auf=False: {'collapsed': not auf and not any(e.get(k) for k in felder)}
        S = {opt('menge', e.get('menge')): zahl, opt('einheit', e.get('einheit')): einheit}
        if self.wechsel:
            S[opt('dusche', self.dusche)] = selector.SelectSelector(selector.SelectSelectorConfig(options=DUSCHE, mode=selector.SelectSelectorMode.LIST))
        if not self.eine or e.get('menge2') or e.get('einheit2'):   # ein Haus mit einer Heizung hat keinen zweiten Brennstoff
            S[vol.Optional('noch')] = section(vol.Schema({opt('menge', e.get('menge2')): zahl, opt('einheit', e.get('einheit2')): einheit}), zu('menge2', 'einheit2', auf=self.mehrere))
        S.update({
             vol.Optional('unbekannt'): section(vol.Schema({opt('flaeche', e.get('flaeche')): zahl, opt('baujahr', e.get('baujahr')): zahl}), zu('flaeche', 'baujahr'))})
        if self.frage is not None:
            S[vol.Optional('stimmt', default=False)] = selector.BooleanSelector()
        return vol.Schema(S)

    def platzhalter(self) -> dict:
        """heute: was gilt, wenn alles leer bleibt; pruefen: die Rueckfrage; satz: der Text am Feld."""
        ueblich = 'rechnet die App mit einem \u00fcblichen Haus (%s kWh Heizw\u00e4rme im Jahr).' % _heiz.wort(_heiz.UEBLICHES_HAUS)
        if self.heute is None:
            h = 'Bleibt alles leer, ' + ueblich
        else:
            h = 'Heute rechnet der Plan mit %s kWh Heizw\u00e4rme im Jahr. %s' % (_heiz.wort(self.heute), 'Leerst du alles, ' + ueblich if self.alt else 'Bleibt alles leer, bleibt das so.')
        return {'heute': h, 'pruefen': '<ha-alert alert-type="warning">%s</ha-alert>\n\n' % self.satz if self.frage is not None else '', 'satz': self.satz}

    def formular(self) -> dict:
        """Die Argumente von async_show_form ausser step_id."""
        return {'data_schema': self.schema(), 'errors': dict(self.fehler), 'description_placeholders': self.platzhalter()}

    def text(self) -> str:
        """Was neben der Heizwaerme gespeichert wird (kern.VERBRAUCH_ID); aus dem Gaszaehler nur die Zahl."""
        return json.dumps(dict(dict(self.ein, warmwasser=self.ww) if self.ein else {'quelle': 'gaszaehler'}, kwh=self.kwh()), sort_keys=True)

    def kwh(self) -> int:
        return int(self.erg['kwh'])
