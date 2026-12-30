# -*- coding: ascii -*-
"""app_holen.py -- APP_HOLEN_V1 (30.12.2026, Nutzer: "hab die App nicht, hab doch \u00fcber den Marketplace installiert und direkt konfiguriert, das muss am St\u00fcck automatisch klappen").
Die Integration allein kann nichts planen. Fehlt die App, sagt sie es vor der ersten Frage und holt sie nach EINER Best\u00e4tigung selbst: Quelle eintragen, installieren, starten, warten, bis
sie sich meldet, Adresse in den Eintrag, neu laden. Der Weg geht \u00fcber den Zugang, den Home Assistant selbst zum Supervisor hat; andere Apps und Quellen fasst er nie an.
Jeder Schritt richtet sich nach dem wirklichen Stand, darum setzt er nach einem Neustart von Home Assistant dort fort, wo er war. R\u00fcckweg: APP_HOLEN = False (dann wie bis 1.66.0)."""
import asyncio
import hashlib
import logging
import os
import time

from homeassistant.core import HomeAssistant, callback

LOGGER = logging.getLogger(__name__)
APP_HOLEN = True   # Rueckweg: sed -i 's/^APP_HOLEN = True/APP_HOLEN = False/' app_holen.py
DOMAIN = 'energiesteuerung'
SPEICHER = DOMAIN + '_app_holen'   # hass.data: der laufende Schritt
MERKER = 'app_holen'      # entry.data: der Mensch hat das Installieren best\u00e4tigt, die App hat sich noch nicht gemeldet
QUELLE = 'https://github.com/danielaussieb/dewo'
ENDE = '_energiesteuerung'   # Kennung der App: <Quelle>_energiesteuerung
NOTIZ = DOMAIN + '_naechster_schritt'
SEITE = '/energiesteuerung-einrichtung'
FRAGE_S, QUELLE_S, TAKT_S, MELDET_S, BESETZT_S = 15, 300, 3, 300, 1800
VON_HAND = 'Von Hand geht es so: Einstellungen, Apps, App installieren, oben rechts die drei Punkte, Repositories. Dort %s eintragen, dann \u201eDEWO Energiesteuerung\u201c installieren und starten.' % QUELLE


def quelle_gleich(a, b=QUELLE):
    """rein: dieselbe Adresse, egal ob mit .git, Schr\u00e4gstrich oder Zweig (#...) geschrieben."""
    def n(u):
        u = str(u or '').strip().lower().split('#')[0].rstrip('/')
        return u[:-4] if u.endswith('.git') else u
    return n(a) == n(b)


def _kennung(url):
    return hashlib.sha1(url.lower().encode()).hexdigest()[:8]   # so bildet der Supervisor die Kennung einer Quelle


async def _unsere(s) -> list:
    """die installierten Apps aus unserer Quelle. Gleich hei\u00dfende aus fremden Quellen z\u00e4hlen nicht; 'local' ist die von Hand kopierte."""
    da = [a for a in await s.addons.list() if isinstance(a.slug, str) and a.slug.endswith(ENDE)]
    sicher = {_kennung(QUELLE), 'local'}
    if any(a.repository not in sicher for a in da):
        sicher |= {r.slug for r in await s.store.repositories_list() if quelle_gleich(r.url) or quelle_gleich(r.source)}
    return [a for a in da if a.repository in sicher]


def _supervisor(hass):
    from homeassistant.helpers.hassio import is_hassio
    if not is_hassio(hass):
        return None
    from homeassistant.components.hassio import get_supervisor_client
    return get_supervisor_client(hass)


async def lage(hass: HomeAssistant) -> dict:
    """liest nur, wirft nie -> {'art', 'adresse', 'slug'}. art: da (gestartet und gemeldet) | startet (gestartet, noch nicht gemeldet) | steht (installiert, nicht gestartet) | fehlt |
    ohne (kein Supervisor: Home Assistant kann hier keine Apps) | unklar (der Supervisor antwortet gerade nicht)."""
    from .gesicht import adresse_aus_meldungen
    try:
        s = _supervisor(hass)
        if s is None:
            return {'art': 'ohne'}
        async with asyncio.timeout(FRAGE_S):
            da = await _unsere(s)
            if not da:
                return {'art': 'fehlt'}
            meld = [(m.addon, m.service, m.config) for m in await s.discovery.list() if m.addon in [a.slug for a in da]]
    except Exception as x:   # noqa: BLE001
        LOGGER.debug('Supervisor antwortet nicht (%s)', type(x).__name__)
        return {'art': 'unklar'}
    laeuft = [a for a in da if str(a.state) in ('started', 'startup')]
    if not laeuft:
        return {'art': 'steht', 'slug': da[0].slug}
    adresse = adresse_aus_meldungen(meld)
    return {'art': 'da' if adresse else 'startet', 'adresse': adresse, 'slug': laeuft[0].slug}


# ---------------------------------------------------------------- was gerade geschieht
def stand(hass) -> dict | None:
    """f\u00fcr die Seite: {'schritt': quelle|installieren|starten|warten, 'seit_s'} oder {'fehler': Satz}; None, wenn nichts l\u00e4uft."""
    e = hass.data.get(SPEICHER)
    if not e:
        return None
    return {'fehler': e['fehler']} if e.get('fehler') else {'schritt': e['schritt'], 'seit_s': int(time.monotonic() - e['seit'])}


def _schritt(hass, was):
    alt = hass.data.get(SPEICHER) or {}
    if alt.get('schritt') != was:
        LOGGER.info('App holen: %s', was)
    hass.data[SPEICHER] = {'schritt': was, 'seit': alt.get('seit') or time.monotonic()}


class Nein(Exception):
    """ein Ende, das der Mensch wissen muss (Text in Klartext)."""


def klar(x) -> str:
    """der Fehler des Supervisors in einem Satz, den man versteht; sein eigener Wortlaut steht im Protokoll von Home Assistant."""
    t, n = str(x).lower(), [c.__name__ for c in type(x).__mro__]
    if any('NotSupported' in c or 'ArchitectureNot' in c for c in n) or 'not supported' in t:
        return 'Dieses Ger\u00e4t oder diese Fassung von Home Assistant kann die App nicht ausf\u00fchren.'
    if 'DockerNoSpaceOnDeviceError' in n or 'no space' in t or 'free space' in t:
        return 'Auf dem Ger\u00e4t ist zu wenig Speicherplatz frei.'
    if any(w in t for w in ('internet', 'connectivity', 'resolve', 'clone', 'fetch')):
        return 'Home Assistant erreicht github.com gerade nicht. Pr\u00fcfe die Internetverbindung.'
    if isinstance(x, TimeoutError):
        return 'Das Laden der App dauert ungew\u00f6hnlich lange. Pr\u00fcfe die Internetverbindung und versuche es in ein paar Minuten noch einmal.'
    if 'healthy' in t:
        return 'Home Assistant meldet selbst ein Problem und installiert darum keine Apps. Sieh unter Einstellungen, System, Reparaturen nach.'
    return 'Home Assistant konnte die App nicht installieren.'


def _besetzt(x) -> bool:
    t = str(x).lower()
    return 'another job' in t or 'already running' in t or 'in progress' in t


def _vorbei(x) -> bool:
    """geht von selbst vorbei: keine Antwort, Verbindung weg, der Supervisor startet noch (503)."""
    return isinstance(x, (TimeoutError, OSError)) or any(c.__name__ == 'SupervisorServiceUnavailableError' for c in type(x).__mro__)


async def _quelle(s) -> str:
    """die Kennung unserer Quelle im App-Store, wenn n\u00f6tig vorher eingetragen."""
    from aiohasupervisor import SupervisorError
    from aiohasupervisor.models import StoreAddRepository

    async def suchen():   # None auch bei einem Aussetzer: der beendet das Warten nicht
        try:
            async with asyncio.timeout(FRAGE_S):
                return next((r.slug for r in await s.store.repositories_list() if quelle_gleich(r.url) or quelle_gleich(r.source)), None)
        except (TimeoutError, OSError, SupervisorError) as x:
            LOGGER.debug('App holen: %s', type(x).__name__)
    fehler, offen, laeuft, ende = None, True, False, time.monotonic() + QUELLE_S
    while True:
        slug = await suchen()
        if slug:
            return slug
        if not offen and not laeuft and fehler is not None or time.monotonic() >= ende:
            raise Nein(klar(fehler) if fehler is not None else 'Home Assistant hat die Quelle der App nicht angenommen.')
        if offen:   # eintragen. EIN_AUFTRAG_V1: Lief nur unsere Wartezeit ab, l\u00e4dt der Supervisor weiter; ein zweiter Auftrag w\u00fcrde ihm den halb geladenen Ordner l\u00f6schen, also nur noch nachsehen.
            fehler = None   # Noch einmal nur, wenn die Verbindung riss oder er noch startet; danach ist ein Nein nicht endg\u00fcltig, der erste Auftrag kann noch laufen
            try:
                await s.store.add_repository(StoreAddRepository(repository=QUELLE))
            except Exception as x:   # noqa: BLE001
                LOGGER.warning('App holen: Quelle eintragen: %s: %s', type(x).__name__, x)
                fehler = x
            offen = fehler is not None and not isinstance(fehler, TimeoutError) and (_vorbei(fehler) or _besetzt(fehler))
            laeuft = laeuft or isinstance(fehler, OSError)   # auch TimeoutError
            if not offen and not laeuft:
                continue
        await asyncio.sleep(TAKT_S)


async def _installieren(hass, s, repo) -> None:
    slug, ende = repo + ENDE, time.monotonic() + BESETZT_S
    while True:
        fehler = None
        try:
            await s.store.install_addon(slug)   # kommt erst zur\u00fcck, wenn sie installiert ist
        except Exception as x:   # noqa: BLE001
            LOGGER.warning('App holen: Installieren: %s: %s', type(x).__name__, x)
            fehler = x
        l_ = await lage(hass)
        if l_['art'] not in ('fehlt', 'unklar'):
            return
        if fehler is not None and not _besetzt(fehler) and not _vorbei(fehler) or time.monotonic() >= ende:
            raise Nein(klar(fehler) if fehler is not None else 'Home Assistant konnte die App nicht installieren.')
        await asyncio.sleep(10)   # es installiert schon jemand (auch wir selbst vor einem Neustart), oder die Verbindung riss ab


async def _antwortet(hass, adresse) -> bool:
    from . import gesicht as _g
    from homeassistant.helpers.aiohttp_client import async_get_clientsession
    try:
        await _g.motor_holen(async_get_clientsession(hass), adresse, _g.PFAD_ZUSTAND)
        return True
    except Exception:   # noqa: BLE001
        return False


async def _weg(hass) -> str:
    """bis die App sich meldet -> ihre Adresse; sonst Nein."""
    unklar = ende = None
    startet = 0
    while True:
        l_ = await lage(hass)
        jetzt = time.monotonic()
        if l_['art'] == 'da' and (ende and jetzt > ende or await _antwortet(hass, l_['adresse'])):   # gemeldet hei\u00dft noch nicht bereit
            return l_['adresse']
        if l_['art'] == 'ohne':
            raise Nein('Dieses Home Assistant kann keine Apps installieren.')
        if l_['art'] == 'unklar':   # Home Assistant startet gerade, der Supervisor antwortet noch nicht
            unklar = unklar or jetzt
            if jetzt - unklar > MELDET_S:
                raise Nein('Home Assistant gibt \u00fcber seine Apps gerade keine Auskunft.')
            await asyncio.sleep(TAKT_S)
            continue
        unklar, s = None, _supervisor(hass)
        if l_['art'] == 'fehlt':
            _schritt(hass, 'quelle')
            repo = await _quelle(s)
            _schritt(hass, 'installieren')
            await _installieren(hass, s, repo)
            continue
        if l_['art'] == 'steht':
            if startet >= 3:
                raise Nein('Die App ist installiert, startet aber nicht. Unter Einstellungen, Apps, DEWO Energiesteuerung, Protokoll steht, warum.')
            startet += 1
            _schritt(hass, 'starten')
            try:
                await s.addons.start_addon(l_['slug'])
            except Exception as x:   # noqa: BLE001
                LOGGER.warning('App holen: Starten: %s: %s', type(x).__name__, x)
            await asyncio.sleep(TAKT_S)
            continue
        _schritt(hass, 'warten')
        ende = ende or jetzt + MELDET_S
        if jetzt > ende and l_['art'] != 'da':
            raise Nein('Die App l\u00e4uft, hat sich aber nicht gemeldet. Starte sie einmal neu: Einstellungen, Apps, DEWO Energiesteuerung, Neu starten.')
        await asyncio.sleep(TAKT_S)


async def _lauf(hass, entry) -> None:
    try:
        adresse = await _weg(hass)
    except asyncio.CancelledError:
        hass.data.pop(SPEICHER, None)
        raise
    except Exception as x:   # noqa: BLE001
        t = str(x) if isinstance(x, Nein) else klar(x)
        LOGGER.error('App holen: %s%s', t, '' if isinstance(x, Nein) else ' (%s: %s)' % (type(x).__name__, x))
        hass.data[SPEICHER] = {'fehler': t}
        hass.config_entries.async_update_entry(entry, data={k: v for k, v in entry.data.items() if k != MERKER})   # das Ja galt diesem Versuch; Wochen sp\u00e4ter installiert nichts von selbst
        melden(hass, 'Die App ist noch nicht installiert', t + '\n\n[Noch einmal versuchen](%s)' % SEITE)
        return
    hass.data.pop(SPEICHER, None)
    hass.config_entries.async_update_entry(entry, data=dict({k: v for k, v in entry.data.items() if k != MERKER}, adresse=adresse, quelle='app'))
    LOGGER.info('App holen: fertig, die App meldet sich unter %s', adresse)
    weiter_sagen(hass, bool(entry.data.get('entwurf')))
    hass.config_entries.async_schedule_reload(entry.entry_id)


# ---------------------------------------------------------------- Meldung mit dem n\u00e4chsten Schritt
def melden(hass, titel, text) -> None:
    from homeassistant.components import persistent_notification as pn
    pn.async_create(hass, text, 'DEWO Energiesteuerung: ' + titel, NOTIZ)


def weiter_sagen(hass, entwurf=False) -> None:
    melden(hass, 'Jetzt \u00fcbernehmen' if entwurf else 'Jetzt einrichten', ('Alles ist installiert, und deine Angaben sind noch da. Du musst sie nur noch \u00fcbernehmen.' if entwurf else 'Alles ist installiert. Jetzt fehlen noch die Fragen zu deinem Haus.') + '\n\n[Einrichtung \u00f6ffnen](%s)' % SEITE)


@callback
def gesehen(hass) -> None:
    """die Einrichtungsseite ist offen: die Meldung hat ihren Zweck erf\u00fcllt."""
    from homeassistant.components import persistent_notification as pn
    pn.async_dismiss(hass, NOTIZ)


@callback
def entfernen(hass) -> None:
    """mit dem Eintrag gehen auch die Meldung und ein gemerkter Fehler."""
    hass.data.pop(SPEICHER, None)
    gesehen(hass)


def nie(hass) -> bool:
    """Home Assistant kann hier keine Apps installieren (kein Supervisor)."""
    try:
        return _supervisor(hass) is None
    except Exception:   # noqa: BLE001
        return False


# ---------------------------------------------------------------- am Eintrag
def _laeuft(hass) -> bool:
    e = hass.data.get(SPEICHER)
    return bool(e) and not e.get('fehler')


def los(hass, entry) -> bool:
    """der Mensch hat best\u00e4tigt -> merken und beginnen; l\u00e4uft es schon, geschieht nichts."""
    if not APP_HOLEN or _laeuft(hass):
        return False
    if entry.data.get(MERKER) is not True:
        hass.config_entries.async_update_entry(entry, data=dict(entry.data, **{MERKER: True}))
    hass.data.pop(SPEICHER, None)
    _schritt(hass, 'quelle')
    entry.async_create_background_task(hass, _lauf(hass, entry), 'energiesteuerung app holen')
    return True


async def seite_lage(hass, entry) -> dict | None:
    """f\u00fcr die Einrichtungsseite: None, wenn die App da ist (oder es an diesem Haus \u00fcber motor.json geht); sonst {'art', 'schritt', 'seit_s', 'fehler', 'hand'}."""
    from . import gesicht as _g
    if not APP_HOLEN:
        return None
    st = stand(hass)
    if st is not None and not st.get('fehler'):
        return dict(st, art='holt')
    k = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if isinstance(entry.data.get('adresse'), str):   # schon verbunden: nur, wenn die App seitdem gel\u00f6scht wurde; antwortet sie blo\u00df gerade nicht, sagt das die Seite selbst
        if k is None or k.last_update_success or (l_ := await lage(hass))['art'] not in ('fehlt', 'steht'):
            return None
        return dict(st or {}, art=l_['art'], hand=VON_HAND)
    if k is not None or await hass.async_add_executor_job(os.path.isfile, hass.config.path(*_g.DATEI)):
        return None
    l_ = await lage(hass)
    if l_['art'] == 'da':   # inzwischen von Hand installiert
        hass.config_entries.async_update_entry(entry, data=dict(entry.data, adresse=l_['adresse'], quelle='app'))
        hass.config_entries.async_schedule_reload(entry.entry_id)
        return {'art': 'holt', 'schritt': 'warten', 'seit_s': 0}
    return dict(st or {}, art=l_['art'], hand=VON_HAND)


async def starten(hass, entry) -> None:
    """aus async_setup_entry: angefangenes Holen fortsetzen; fehlt die App und niemand hat etwas best\u00e4tigt, sagt es eine Meldung."""
    if not APP_HOLEN:
        return
    from . import gesicht as _g
    if await hass.async_add_executor_job(os.path.isfile, hass.config.path(*_g.DATEI)):   # die App l\u00e4uft auf einem eigenen Rechner: nie danebenlegen
        if MERKER in entry.data:
            hass.config_entries.async_update_entry(entry, data={k: v for k, v in entry.data.items() if k != MERKER})
        return
    if entry.data.get(MERKER) is True:   # auch mit Adresse: die App war gel\u00f6scht, oder die Adresse kam schon nach und es fehlt nur noch der Abschluss
        los(hass, entry)
        return
    if isinstance(entry.data.get('adresse'), str):
        return

    async def sagen():
        l_ = await lage(hass)
        if l_['art'] in ('fehlt', 'steht'):
            melden(hass, 'Die App fehlt noch' if l_['art'] == 'fehlt' else 'Die App ist nicht gestartet',
                   'Ohne sie kann die DEWO Energiesteuerung nichts planen.\n\n[App %s](%s)' % ('installieren' if l_['art'] == 'fehlt' else 'starten', SEITE))
    entry.async_create_background_task(hass, sagen(), 'energiesteuerung app fehlt')
