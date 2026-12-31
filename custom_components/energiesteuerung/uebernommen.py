"""uebernommen.py -- UEBERNOMMEN_V1 (25.12.2026, Paket 54). Nutzer nach dem Uebernehmen: mir ist nicht klar, was uebernommen ist und was nicht; ich gebe Werte ein, uebernehme, und
dann muss ich trotzdem noch einschalten. Entscheidung am selben Tag: die App schaltet danach selbst wieder ein, was vorher lief.

Zwei Dinge, in einem Speicher von Home Assistant (sie ueberstehen Neustart, Seite zu und Handy weg):
- pause: was die Einrichtung fuer eine Aenderung angehalten hat, {Stellweg: {name, grund}}. takt() schaltet es wieder ein, sobald die App mit dem neuen Stand laeuft. Ob ein Stellweg
  darf, entscheidet allein der Motor (bestandener Schalt-Test des heutigen Schaltwegs); sagt er nein, steht sein Grund hier, und die Seite nennt ihn. Was vorher aus war, kommt nie hinein.
- stand: wann zuletzt uebernommen wurde und was sich dabei geaendert hat, in Worten (rekonf.aenderungen).
Rueckweg: sed -i 's/^WIEDER_AN = True/WIEDER_AN = False/' uebernommen.py -- dann bleibt nach dem Uebernehmen aus, was dafuer ausging, und die Seite nennt es."""
from __future__ import annotations

import asyncio
from datetime import timedelta

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import UpdateFailed
from homeassistant.util import dt as dt_util

from .gesicht import _geladen, DOMAIN, LOGGER, PFAD_SCHARF, PFAD_ZUSTAND, motor_holen, neu_fragen, schutz_befehl, standort_holen

WIEDER_AN = True
STORE = DOMAIN + '.uebernommen'
SCHLOSS = STORE + '_schloss'
WARTET_S = 120          # so lange nach dem Anhalten gehoert die App der laufenden Aenderung; danach (Seite zu, Verbindung weg) geht alles wieder an
RUECKZUG_S = 30 * 60    # stellt die App erst ein altes Geraet zurueck, bleibt so lange Zeit zum Uebernehmen
HOECHSTENS = timedelta(hours=24)   # laenger Vergessenes schaltet niemand mehr von selbst ein
EBEN = timedelta(seconds=120)
GLEICH = ('gerade', 'noch ', 'belegt', 'neu starten')   # der Motor kann nur im Moment nicht
ZU_LANGE = 'Die App war l\u00e4nger als einen Tag nicht bereit. Bitte selbst wieder einschalten'
AUS_GELASSEN = 'Bitte selbst wieder einschalten'
ERST_TESTEN = 'Zuerst einmal testen, danach einschalten'
ABSTURZ = 'Motor nach Absturz'   # so beginnt der Grund, mit dem die App nach wiederholten Abstuerzen selbst ausschaltet (motor.py ABSTURZ_GRUND)
NACH_ABSTURZ = 'Die App ist mehrmals abgest\u00fcrzt. Darum geht nichts von selbst wieder an, bis du die Automatiken wieder einschaltest'
KLAR = (('erst den Test', ERST_TESTEN), ('der Standort sagt', 'Nach den Angaben zu deinem Haus schaltet die App hier nicht'))   # Antwort des Motors -> Satz fuer die Seite


def _schloss(hass):
    return hass.data.setdefault(SCHLOSS, asyncio.Lock())


async def lesen(hass):
    d = await Store(hass, 1, STORE).async_load()
    return d if isinstance(d, dict) else {}


def klar(g):
    """warum die App nicht einschaltet, ohne Woerter des Motors. Rein."""
    return next((t for w, t in KLAR if w in str(g or '')), g)


def gesperrt(sws):
    """SPERRE_WARTET_V1 (Paket 56): haelt die App nach wiederholten Abstuerzen noch etwas aus? Dann schaltet hier nichts von selbst ein, sonst liefe weiter, was vielleicht der Grund war, und beim
    naechsten Absturz waere alles wieder aus. Was hier niemand mehr einschalten kann, haelt nichts auf.
    Auch eine Sperre von frueher zaehlt: Sperrt die App noch einmal, behaelt schon Gesperrtes seine alte Zeit (motor.py absturz_sperren), alt und neu sind hier nicht zu unterscheiden. sws: schutz.stellwege der App. Rein."""
    return any(isinstance(s, dict) and s.get('scharf') is False and str(s.get('grund') or '').startswith(ABSTURZ) and not nie(sw, s.get('steller'))
               and 'der Standort sagt' not in str(s.get('an_grund') or '') for sw, s in (sws or {}).items())


def pause(d, sws):
    """was noch aus ist, mit dem Grund, den die Seite nennt -> {Stellweg: {name, grund}}. Rein."""
    zu = gesperrt(sws)
    return {sw: dict(p, grund=NACH_ABSTURZ) if zu and not p.get('grund') else p for sw, p in (d.get('pause') or {}).items()}


async def _aendern(hass, tun):
    """lesen, tun(d), schreiben -- unter einem Schloss, damit Seite und takt() sich nicht ueberschreiben."""
    async with _schloss(hass):
        d = await lesen(hass)
        vor = repr(d)
        tun(d)
        if repr(d) != vor:
            await Store(hass, 1, STORE).async_save(d)
        return d


async def anhalten(hass, namen, warten_s=WARTET_S, einzeln=False):
    """VOR dem Ausschalten: {Stellweg: Name} merken. Faellt danach etwas aus, geht es nach warten_s von selbst wieder an. einzeln: die Frist gilt nur fuer diese Stellwege (ein Geraet
    wird umgestellt), eine andere Aenderung daneben hebt sie nicht auf."""
    jetzt = dt_util.utcnow()

    def tun(d):
        P = d.setdefault('pause', {})
        for sw, n in namen.items():
            P[sw] = {'name': str(n or 'ein Ger\u00e4t')[:60], 'grund': None, 'seit': jetzt.isoformat()}
            if einzeln:
                P[sw]['ab'] = (jetzt + timedelta(seconds=warten_s)).isoformat()
        if not einzeln:
            d.update(ab=(jetzt + timedelta(seconds=warten_s)).isoformat())
    await _aendern(hass, tun)


async def weiter(hass, k=None, warten_s=0):
    """die Aenderung ist durch (oder gescheitert): ab jetzt bzw. nach warten_s darf takt() wieder einschalten."""
    ab = (dt_util.utcnow() + timedelta(seconds=warten_s)).isoformat() if warten_s else None
    await _aendern(hass, lambda d: d.update(ab=ab) if d.get('pause') else None)
    return await takt(hass, k) if not warten_s else []


async def weiter_einzeln(hass, sw, k=None):
    """wie weiter(), nur fuer einen Stellweg aus anhalten(einzeln=True)."""
    await _aendern(hass, lambda d: ((d.get('pause') or {}).get(sw) or {}).pop('ab', None))
    return await takt(hass, k)


async def ist_an(hass, sw, k=None):
    """schaltet die App diesen Stellweg gerade? -> True | False | None (sie antwortet nicht oder kennt ihn nicht)"""
    s = (await _stellwege(hass, k) or {}).get(sw)
    return s.get('scharf') is True if isinstance(s, dict) else None


async def vergessen(hass, sws):
    """jemand hat es selbst geschaltet: an ist an, und mit Absicht aus bleibt aus."""
    await _aendern(hass, lambda d: [d.get(w, {}).pop(sw, None) for sw in sws for w in ('pause', 'zuvor', 'eben')])


def _griff_nein(hass, st, sw):
    """GRIFF_BESTAND_V1: der Grund, warum diese Automatik nicht angehen darf (ihr Schalter kann nicht, was er soll), oder ''. Jeder Weg zum Einschalten in Home Assistant kommt hier vorbei."""
    from .optionen import griff_passt_nicht
    t = griff_passt_nicht(hass, st, sw)
    return t + '. \u00c4ndere es unter \u201eAlles noch einmal durchgehen\u201c' if t else ''


async def selbst(hass, pfad, body, senden):
    """der Mensch schaltet eine Automatik selbst (PFAD_SCHARF) -> Antwort der App; HomeAssistantError wie dort. Aus: erst vergessen, dann senden, sonst schaltete takt() sie gleich
    wieder ein. An: erst senden; sagt die App noch nein (Neustart steht aus), bleibt sie gemerkt und geht danach von selbst an."""
    if body['scharf'] is not True:
        await vergessen(hass, [body['stellweg']])
    elif body['stellweg'] in ('sg_ready', 'hausakku') and (nein := _griff_nein(hass, await standort_holen(hass), body['stellweg'])):
        return {'ok': False, 'grund': nein}
    r = await senden(hass, pfad, body)
    if body['scharf'] is True and r.get('ok') is not False:
        await vergessen(hass, [body['stellweg']])
    return r


def _zeit(t):
    return dt_util.parse_datetime(str(t or ''))


def _zu_frueh(d):
    ab = _zeit(d.get('ab'))
    return ab is not None and dt_util.utcnow() < ab


async def takt(hass, k=None):
    """nach jeder Auskunft der App: angehalten und darf wieder? -> [Name], was eben wieder anging. Schaltet nie, solange die App ihren neuen Stand noch nicht geladen hat. Wirft nie."""
    if not WIEDER_AN or hass.data.get(STORE + '_laeuft'):
        return []
    hass.data[STORE + '_laeuft'] = True
    an = []
    try:
        d = await lesen(hass)
        P = d.get('pause') or {}
        if not P or _zu_frueh(d):
            return []
        if all(p.get('grund') or _zu_frueh(p) for p in P.values()):
            return []
        neu_fragen()   # hier wird geschaltet: immer der Stand von jetzt
        st = await standort_holen(hass)
        if not st.get('ok') or st.get('neustart'):
            return []
        sws = await _stellwege(hass, k)
        if sws is None or gesperrt(sws):
            return []
        for sw in P:
            async with _schloss(hass):   # je Stellweg nachsehen, senden und streichen in einem Zug: ein zweites Uebernehmen oder der Mensch kommt davor oder danach, nie dazwischen
                d = await lesen(hass)
                p = (d.get('pause') or {}).get(sw)
                if _zu_frueh(d):   # inzwischen haelt die naechste Aenderung etwas an
                    break
                if p is None or p.get('grund') or _zu_frueh(p):
                    continue
                try:
                    r = await _wieder_an(hass, sw, p, st, sws)
                except HomeAssistantError as x:   # die App ist gerade weg: beim naechsten Mal
                    LOGGER.info('Wieder einschalten: %s wartet (%s)', sw, x)
                    if getattr(x, 'ohne_antwort', False):
                        break
                    continue
                if r is None:
                    continue
                if r is True:
                    d['pause'].pop(sw)
                    an.append(p['name'])
                    d['eben'] = dict(d.get('eben') or {}, **{sw: dt_util.utcnow().isoformat()})   # die App meldet es erst mit ihrer naechsten Runde
                    if isinstance(d.get('stand'), dict):
                        d['stand']['wieder'] = sorted(set(d['stand'].get('wieder') or []) | {p['name']})
                elif r is False:
                    d['pause'].pop(sw)
                    if not (d.get('stand') or {}).get('zurueck'):
                        d.setdefault('zuvor', {})[sw] = p['name']
                else:
                    p['grund'] = r
                    LOGGER.warning('Wieder einschalten: %s bleibt aus (%s)', sw, r)
                await Store(hass, 1, STORE).async_save(d)
    except Exception:   # noqa: BLE001 -- es bleibt gemerkt, der naechste Takt versucht es noch einmal
        LOGGER.exception('Wieder einschalten nach einer \u00c4nderung')
    finally:
        hass.data[STORE + '_laeuft'] = False
    return an


async def _stellwege(hass, k):
    """schutz.stellwege, frisch von der App: k.data kann noch von vor einem Absturz sein. None: sie antwortet gerade nicht."""
    k = k if k is not None else _geladen(hass)
    if k is None or not k.adresse:
        return None
    try:
        z = await motor_holen(async_get_clientsession(hass), k.adresse, PFAD_ZUSTAND)
    except UpdateFailed:
        return None
    return (z.get('schutz') or {}).get('stellwege') or {}


def nie(sw, wer):
    """schaltet die App diesen Stellweg mit diesem Steller nie? Den Rahmen fuers Autoladen gibt sie nur selbst vor (EVCC_VORRANG_V1). Rein."""
    return wer == 'niemand' or sw == 'evcc_rahmen' and wer not in (None, 'eigen')


async def _wieder_an(hass, sw, p, st, sws):
    """einen Stellweg wieder einschalten -> True an, False es gibt ihn nicht mehr, None im Moment nicht, Text warum nicht."""
    wer = (st.get('steller') or {}).get(sw)
    if nie(sw, wer) or sws and sw not in sws and wer is None:
        return False
    seit = _zeit(p.get('seit'))
    if seit is not None and dt_util.utcnow() - seit > HOECHSTENS:
        return _griff_nein(hass, st, sw) or ZU_LANGE   # was sich auch von Hand nicht einschalten laesst, sagt das
    if nein := _griff_nein(hass, st, sw):
        from .optionen import griff_fehlt
        return None if griff_fehlt(hass, st, sw) else nein   # beim naechsten Mal noch einmal, hoechstens einen Tag
    r = await schutz_befehl(hass, PFAD_SCHARF, {'stellweg': sw, 'scharf': True, 'von': 'Einrichtung'})
    if r.get('ok') is not False:
        return True
    g = str(r.get('grund') or r.get('fehler') or 'abgelehnt')[:200]
    return None if any(w in g for w in GLEICH) else klar(g)


async def stand_merken(hass, um, liste, steller=None, sperren=None, nichts=None):
    """was eben uebernommen wurde. um: die Zeit der App (GET standort uebernommen_um); passt sie spaeter nicht mehr, gilt die Liste nicht mehr. steller: wer danach was schaltet -- was
    niemand mehr schaltet, geht nicht wieder an und braucht auch keinen Grund mehr. sperren {Stellweg: True (wartet auf den Schalt-Test) | False (die App schaltet dort nicht mehr)}. nichts: es gab
    nichts zu schreiben, und das ist das um von davor -- "Rueckgaengig" meint dann weiter die Uebernahme, die dort steht."""
    def tun(d):
        P, zurueck = d.setdefault('pause', {}), liste.get('zurueck')
        if zurueck:   # ZURUECK_WIEDER_V1: was die Uebernahme aus dem Haus nahm oder auf einen Test warten liess, faehrt mit (ob sein Test noch gilt, sagt die App)
            for sw, n in d.pop('zuvor', {}).items():
                if sw not in P or P[sw].get('grund') == ERST_TESTEN:
                    P[sw] = {'name': n, 'grund': None, 'seit': dt_util.utcnow().isoformat()}
        if nichts and (d.get('stand') or {}).get('um') == nichts:
            d['stand']['um'] = um
        else:
            d.update(stand=dict(liste, um=um, am=dt_util.utcnow().isoformat(timespec='seconds')), zuvor={})
        for sw in list(P):
            faellt = nie(sw, (steller or {}).get(sw)) or (sperren or {}).get(sw) is False
            if not faellt and not (sperren or {}).get(sw):
                continue
            if not zurueck and not P[sw].get('grund'):   # nur diese: was danach ausging, schaltete der Mensch oder die App selbst aus, und dabei bleibt es
                d.setdefault('zuvor', {})[sw] = P[sw]['name']
            if faellt:
                P.pop(sw)
            else:
                P[sw]['grund'] = ERST_TESTEN
    await _aendern(hass, tun)


def eben(d, sw):
    """ging sw gerade eben wieder an, und die Auskunft der App ist vielleicht noch von davor? Rein bis auf die Uhr."""
    um = _zeit((d.get('eben') or {}).get(sw))
    return um is not None and dt_util.utcnow() - um < EBEN


async def entfernen(hass):
    await Store(hass, 1, STORE).async_remove()


async def starten(hass, entry):
    k = _geladen(hass)
    if k is None:
        return
    entry.async_on_unload(k.async_add_listener(lambda: hass.async_create_task(takt(hass, k)) if k.last_update_success else None))
