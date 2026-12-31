# -*- coding: ascii -*-
"""basis.anschluss -- ANSCHLUSS_V1 (23.12.2026, Bauform doku claude/BAU_2026-12-90_HAUSANSCHLUSS.md): die Grenze am Hausanschluss.

Einstellung netz_max_kw (Katalog einstellungen, 0 = keine Grenze, Vorgabe): laedt der Hausakku aus dem Netz, soll das ganze Haus zusammen nicht
mehr ziehen. Ohne Eintrag ist grenze_kw() None, und jeder Leser rechnet genau wie ohne diese Datei.
Leser: der Verteiler (Obergrenze je Viertel beim Laden aus dem Netz), basis/akku_ha.py (Schutzregel, jede Minute), motor/waechter.py (Meldung).
Mit evcc als Steller rechnen Plan und Treiber mit der vollen Ladeleistung des Akkus (EVCC_NETZLADEN_V1: evcc laedt nie mit weniger).
ANSCHLUSS_LAST_V1 (24.12.2026, HAUSREGELN Luecke 4): dieselbe Grenze gilt fuer jede Last, die die App schaltet -- Heizstab, Stromheizung, Waermepumpe,
das von der App angestossene Laden des Autos (nur um des Preises willen: hinter jeder Heizung) und den Start der Haushaltsgeraete. Jeder Treiber ruft jede Minute last_urteil und traegt sich in seine
eigene Datei <treiber>/<stellweg>/anschluss.json ein; keiner schreibt die eines anderen, also braucht es keine Sperre. Zieht das Haus laenger als eine
Minute zu viel, geht genau eine Last aus (erst wer keinen Mindestlauf hat, dann wer allein genuegt, dann der Unwichtigste), die naechste
fruehestens LAST_ABSTAND_S spaeter; sie bleibt HALTE_S aus. Gestartet wird nur, was noch hineinpasst. Wartet eine wichtigere Last (last_will), halten ihr
die unwichtigeren den Platz frei, und was davon schon laeuft, weicht nach seinem Mindestlauf -- aber nur, wenn sie dann auch hineinpasst. Ohne lesbaren Zaehler wirft sie nichts ab.
Sie ersetzt keine Sicherung und keine Steuerbox: Herd, Licht und was die App nicht schaltet, bremst sie nicht.
Rueckweg: sed -i 's/^LAST = True/LAST = False/' basis/anschluss.py -> nur der Akku weicht
Nur Standardbibliothek. Aufruf: python3 -B ~/basis/anschluss.py --selbsttest
"""
import json
import math
import os
import sys
import time

FASSUNG = 'ANSCHLUSS_V1'
EINSTELLUNG = 'netz_max_kw'
BAUSTEIN, STELLWEG, OHNE_WIRKUNG = 'netzladen', 'hausakku', ('niemand',)
SPIEL_W = 100.0       # Messrauschen am Zaehler
LUFT_KW = 0.5         # so weit bleibt der Plan unter der Grenze
HALTE_S = 900.0       # Pause nach zu viel Last
BLIND_S = 300.0       # Pause ohne lesbaren Netzbezug (ein Zaehler mit Aussetzern schaltete sonst jede Minute um)
FRISCH_S = 180.0      # so lange gilt die zuletzt erlaubte Ladung als laufend

LAST = True           # ANSCHLUSS_LAST_V1
LAST_DATEI = 'anschluss.json'
LAST_DAUER_S = 55.0   # so lange muss es zu viel sein (zwei Blicke im Minutentakt): kurze Spitzen haelt jede Sicherung
LAST_AKKU_S = 175.0   # so lange, wenn es allein am Laden des Hausakkus liegt: er weicht zuerst
LAST_ABSTAND_S = 90.0  # so lange nach dem Abwurf einer Last sieht der Zaehler, was es gebracht hat
LAST_VORLAUF_S = 30.0
LAST_WILL_S = 2700.0  # so lange Luecken (ein kurzer Versuch, die Pause danach) unterbrechen das Warten nicht
LAST_LIEF_S = 900.0   # wer so lange lief, wartet danach von vorn
LAST_START_S = 120.0  # so lange zaehlt ein Start, auch wenn der Zaehler ihn noch nicht zeigt
RANG_GERAET, RANG_HEIZUNG, RANG_WP, RANG_AUTO = 4, 3, 2, 1   # der hoechste geht zuerst
RANG_VORLADEN = 3.5   # ein Auto, das nur laedt, weil der Strom gerade billig ist: jede Heizung geht vor
LAST_MELDEN_S = {RANG_WP: 7500.0, RANG_HEIZUNG: 21600.0}   # so lange ohne Platz, dann eine Meldung: die Waermepumpe nach ihrem Versuch (wp_ha LAST_VERSUCH_S), eine Stromheizung nach einem halben Tag Vorrang der anderen


def _zahl(v):
    if isinstance(v, bool) or v is None:
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def grenze_kw(anlage_mod):
    """-> kW oder None (nicht eingetragen, 0, aelterer Katalog ohne die Einstellung; oder sie wirkt hier nicht: der Hausakku darf nicht aus dem Netz laden,
    oder niemand stellt ihn -- dann zeigt auch Konfigurieren sie nicht). Wirft nur, wenn der Standort selbst unlesbar ist."""
    try:
        x = _zahl(anlage_mod.einstellung(EINSTELLUNG)[0])
    except (KeyError, AttributeError):
        return None
    if x is None or x <= 0:
        return None
    if hasattr(anlage_mod, 'hat') and not anlage_mod.hat(BAUSTEIN):
        return None
    if hasattr(anlage_mod, 'stellweg') and anlage_mod.stellweg(STELLWEG).get('steller') in OHNE_WIRKUNG:
        return None
    return x


def plan_kw(max_kw):
    """bis hierhin legt der Plan die Ladung: LUFT_KW unter der Grenze, damit das Haus im Minutentakt schwanken darf. None = keine Grenze. Rein."""
    return None if max_kw is None else max(0.0, max_kw - LUFT_KW)


def akku_sperre(max_kw, soll_w, netz_w, lade_w, laeuft=False, entlade_w=None):
    """Schutzregel fuer das Netzladen: -> (greift, text, halten). soll_w = verlangte Ladeleistung; netz_w = Leistung am Zaehler jetzt (> 0 Bezug, < 0
    Einspeisung, None = nicht lesbar); lade_w, entlade_w = womit der Akku gerade laedt bzw. das Haus versorgt (None = unbekannt, zaehlt 0). laeuft = die
    verlangte Ladung steht schon am Geraet: dann zaehlt nur der Bezug selbst. halten = so viele Sekunden soll die Sperre stehen bleiben. Rein."""
    if max_kw is None:
        return False, 'keine Grenze eingetragen', 0
    n = _zahl(netz_w)
    if n is None:
        return True, 'Hausanschluss: der Netzbezug ist nicht lesbar', BLIND_S
    if laeuft:
        if n > max_kw * 1000.0 + SPIEL_W:
            return True, 'Hausanschluss: %.1f kW Netzbezug sind mehr als %.1f kW' % (n / 1000.0, max_kw), HALTE_S
        return False, 'Hausanschluss: unter %.1f kW' % max_kw, 0
    haus = n - max(0.0, _zahl(lade_w) or 0.0) + max(0.0, _zahl(entlade_w) or 0.0)
    if haus + soll_w > max_kw * 1000.0 + SPIEL_W:
        return True, 'Hausanschluss: %.1f kW im Haus und %.1f kW fuer den Akku sind mehr als %.1f kW' % (haus / 1000.0, soll_w / 1000.0, max_kw), HALTE_S
    return False, 'Hausanschluss: unter %.1f kW' % max_kw, 0


def akku_urteil(merk, jetzt_s, max_kw, soll_w, netz_w, lade_w, laeuft=False, entlade_w=None):
    """akku_sperre mit Gedaechtnis: -> (greift, text). merk = {} je Akku, bleibt zwischen den Laeufen (veraendert). Nach zu viel Last bleibt der Akku HALTE_S
    gesperrt: gesperrt versorgt er das Haus, der Zaehler zeigt dann wenig, und ohne Pause schaltete er jede Minute um. Ohne lesbare Ladeleistung zaehlt
    die zuletzt erlaubte, solange sie frisch ist."""
    if max_kw is None:
        merk.clear()
        return False, 'keine Grenze eingetragen'
    if _zahl(lade_w) is None and 0 <= jetzt_s - merk.get('um', -1e12) <= FRISCH_S:
        lade_w = merk.get('w')
    greift, text, halten = akku_sperre(max_kw, soll_w, netz_w, lade_w, laeuft, entlade_w)
    if halten:
        merk['bis'] = jetzt_s + halten
    rest = merk.get('bis', -1e12) - jetzt_s
    if not greift and 0 < rest <= HALTE_S:   # eine zurueckgestellte Uhr sperrt nie laenger
        greift, text = True, 'Hausanschluss: Pause nach zu viel Last oder ohne Messwert, naechster Versuch in %d min' % math.ceil(rest / 60.0)
    if greift:
        merk.pop('um', None); merk.pop('w', None)
    else:
        merk.pop('bis', None); merk['um'], merk['w'] = jetzt_s, soll_w
    return greift, text


def last_grenze_kw(anlage_mod):
    """ANSCHLUSS_LAST_V1: -> kW oder None (nicht eingetragen, 0, aelterer Katalog). Anders als grenze_kw gilt sie auch ohne Netzladen des Akkus."""
    try:
        x = _zahl(anlage_mod.einstellung(EINSTELLUNG)[0]) if LAST else None
    except (KeyError, AttributeError):
        return None
    return x if x is not None and x > 0 else None


def _last_lesen(pfad):
    try:
        with open(pfad, encoding='utf-8') as f:
            j = json.loads(f.read(4096))
        return j if isinstance(j, dict) else {}
    except (OSError, ValueError):
        return {}


def _last_schreiben(pfad, j):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    tmp = '%s.%d.tmp' % (pfad, os.getpid())
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(json.dumps(j))
    os.replace(tmp, pfad)


def _vor(jetzt_s, v, s_):
    """liegt der Zeitpunkt v hoechstens s_ Sekunden zurueck?"""
    x = _zahl(v)
    return x is not None and 0 <= jetzt_s - x <= s_


def _pausiert(jetzt_s, j):
    return 0 < (_zahl(j.get('bis')) or 0.0) - jetzt_s <= HALTE_S


def last_pausiert(ordner, name, jetzt_s):
    """LAEUFT_WIRKLICH_V1: haelt die Grenze am Hausanschluss diese Last gerade aus? Fehlt die Datei oder ist sie alt: nein. Liest nur, wirft nie."""
    j = _last_lesen(os.path.join(ordner, str(name), LAST_DATEI))
    return _vor(jetzt_s + LAST_VORLAUF_S, j.get('um'), FRISCH_S + LAST_VORLAUF_S) and _pausiert(jetzt_s, j)


def _wartet(jetzt_s, j):
    """will diese Last laufen und bekam eben keinen Platz? -> ihre Leistung in W oder None"""
    w = _zahl(j.get('will_w'))
    return w if w and w > 0 and not (j.get('an') is True and (_zahl(j.get('w')) or 0.0) > 0) and _vor(jetzt_s + LAST_VORLAUF_S, j.get('will'), FRISCH_S + LAST_VORLAUF_S) else None


def last_will(ordner, name, jetzt_s, w):
    """dieser Lauf wollte die Last einschalten und durfte nicht (kein Platz oder Pause): so viel halten ihr alle frei, die weniger wichtig sind"""
    pfad = os.path.join(ordner, name, LAST_DATEI)
    m = _last_lesen(pfad)
    m.update(will=jetzt_s, will_w=round(max(0.0, _zahl(w) or 0.0)), will_seit=m['will_seit'] if _vor(jetzt_s, m.get('will'), LAST_WILL_S) and _vor(jetzt_s, m.get('will_seit'), 1e9) else jetzt_s)
    _last_schreiben(pfad, m)


def last_urteil(ordner, name, rang, jetzt_s, max_kw, netz_w, an, w, kann, fest=False, akku_w=0.0):
    """Jede Minute je Last: -> {ab: aus damit?, text, frei_w: so viel darf noch dazukommen | None = unbekannt}. ordner = Ablage der Treiber; an = zieht sie
    gerade Strom; w = wie viel (gemessen, sonst Nennleistung); kann = die App hat sie eingeschaltet und darf sie ausschalten; fest = im Mindestlauf
    (geht nur, wenn sonst nichts mehr zu haben ist); akku_w = so viel laedt der Hausakku, falls er selbst vor der Grenze weicht."""
    pfad = os.path.join(ordner, name, LAST_DATEI)
    m, w, n, akku_w = _last_lesen(pfad), max(0.0, _zahl(w) or 0.0), _zahl(netz_w), max(0.0, _zahl(akku_w) or 0.0)
    andere = {}
    try:
        for x in sorted(os.listdir(ordner)):
            j = _last_lesen(os.path.join(ordner, x, LAST_DATEI)) if x != name else {}
            if _vor(jetzt_s + LAST_VORLAUF_S, j.get('um'), FRISCH_S + LAST_VORLAUF_S):   # ein Lauf daneben kann eine Sekunde spaeter begonnen haben
                andere[x] = j
    except OSError:
        pass
    grenze = max_kw * 1000.0
    ueber = n is not None and n > grenze + SPIEL_W
    seit = None if not ueber else m['seit'] if _vor(jetzt_s, m.get('um'), FRISCH_S) and _vor(jetzt_s, m.get('seit'), 1e9) else jetzt_s
    start = jetzt_s if an and m.get('an') is not True else _zahl(m.get('start'))
    neu = {'fassung': 'ANSCHLUSS_LAST_V1', 'um': jetzt_s, 'rang': rang, 'an': bool(an), 'w': round(w), 'kann': bool(kann), 'fest': bool(fest), 'seit': seit,
           'start': start, 'ab': _zahl(m.get('ab')), 'bis': _zahl(m.get('bis'))}
    aus = m.get('an') is True and not an
    neu.update(aus=jetzt_s if aus else _zahl(m.get('aus')), aus_w=(_zahl(m.get('w')) or 0.0) if aus else _zahl(m.get('aus_w')))
    pause = neu['bis'] is not None and 0 < neu['bis'] - jetzt_s <= HALTE_S   # eine zurueckgestellte Uhr sperrt nie laenger
    dauer = LAST_AKKU_S if ueber and n - akku_w <= grenze + SPIEL_W else LAST_DAUER_S
    if not (an and w > 0 and start is not None and jetzt_s - start > LAST_LIEF_S):
        neu.update((k, m[k]) for k in ('will', 'will_w', 'will_seit') if k in m)
    neue = sum(_zahl(j.get('w')) or 0.0 for j in andere.values() if _vor(jetzt_s + LAST_VORLAUF_S, j.get('start'), LAST_START_S + LAST_VORLAUF_S))
    frei = None if n is None else grenze - n + akku_w - neue
    if n is None:   # wer den Zaehler nicht sieht, wirft auch nichts ab: dann sind die anderen dran
        neu['kann'] = False
    if not pause and ueber and an and kann and jetzt_s - seit >= dauer and not any(_vor(jetzt_s + LAST_VORLAUF_S, j.get('ab'), LAST_ABSTAND_S + LAST_VORLAUF_S) for j in andere.values()):
        K = dict((x, j) for x, j in andere.items() if j.get('an') is True and j.get('kann') is True and not _pausiert(jetzt_s, j))   # wer schon gehen sollte und noch laeuft, haelt die anderen nicht auf
        K[name] = neu
        wahl = min(K, key=lambda x: (K[x].get('fest') is True, (_zahl(K[x].get('w')) or 0.0) < n - grenze, -(_zahl(K[x].get('rang')) or 0), x))
        if wahl == name:
            pause, neu['ab'], neu['bis'] = True, jetzt_s, jetzt_s + HALTE_S
    # Vorrang: wartet eine wichtigere Last und passte sie hinein, wenn die unwichtigeren gingen? Dann haelt diese hier ihr den Platz frei, und eine von ihnen weicht.
    halten = 0.0
    if frei is not None:
        alle = dict(andere, **{name: neu})
        laufend = lambda r: dict((x, j) for x, j in alle.items() if j.get('an') is True and j.get('kann') is True and (_zahl(j.get('rang')) or 0) > r and not _pausiert(jetzt_s, j))
        # was eben ausging oder gleich ausgeht, zeigt der Zaehler vielleicht noch: auch das wird frei, sonst startete darin die naechste kleine Last mit ihrem Mindestlauf
        geht_aus = lambda j: _zahl(j.get('w')) if _pausiert(jetzt_s, j) and _vor(jetzt_s + LAST_VORLAUF_S, j.get('ab'), LAST_ABSTAND_S + LAST_VORLAUF_S) else 0.0
        ging_aus = lambda j: _zahl(j.get('aus_w')) if _vor(jetzt_s + LAST_VORLAUF_S, j.get('aus'), LAST_ABSTAND_S + LAST_VORLAUF_S) else 0.0
        eben = sum((geht_aus(j) if j.get('an') is True else ging_aus(j)) or 0.0 for j in alle.values())
        for x, j in sorted(andere.items(), key=lambda k: (_zahl(k[1].get('rang')) or 0, k[0])):
            r, will = _zahl(j.get('rang')) or 0, _wartet(jetzt_s, j)
            if will is None or r >= rang:
                continue
            L = laufend(r)
            fehlt = halten + will - SPIEL_W - frei - neue   # am Zaehler, wie er steht: was eben startete, zeigt er gleich, und fuer nichts muss niemand weichen
            geht = sum(_zahl(k.get('w')) or 0.0 for k in L.values() if not _vor(jetzt_s + LAST_VORLAUF_S, k.get('start'), LAST_START_S + LAST_VORLAUF_S))   # was eben startete, zeigt ein traeger Zaehler noch nicht
            if fehlt > geht + eben:   # auch dann kein Platz: niemand muss fuer sie weichen
                continue
            halten += will
            if fehlt <= 0 or fehlt > geht or pause or not (an and kann) or neu['fest'] or _pausiert(jetzt_s, j) or not _vor(jetzt_s, j.get('will_seit'), 1e9) or jetzt_s - j['will_seit'] < LAST_DAUER_S \
                    or any(_vor(jetzt_s + LAST_VORLAUF_S, k.get('ab'), LAST_ABSTAND_S + LAST_VORLAUF_S) for k in andere.values()):
                continue
            K = dict((y, k) for y, k in L.items() if k.get('fest') is not True)
            if min(K, key=lambda y: ((_zahl(K[y].get('w')) or 0.0) < fehlt, -(_zahl(K[y].get('rang')) or 0), y)) == name:
                pause, neu['ab'], neu['bis'] = True, jetzt_s, jetzt_s + HALTE_S
    if not pause:
        neu['bis'] = None
    _last_schreiben(pfad, neu)
    return {'ab': pause, 'frei_w': None if frei is None else frei - halten, 'grenze_kw': max_kw, 'netz_w': n,
            'text': 'Hausanschluss ausgelastet: Pause bis %s' % time.strftime('%H:%M', time.localtime(neu['bis'])) if pause else None}


def last_passt(u, w):
    """darf eine Last von w Watt dazukommen? -> None oder der Grund. Ohne lesbaren Zaehler ja: eine tote Messung laesst kein Haus kalt."""
    if not u or u.get('frei_w') is None or w <= max(0.0, u['frei_w']) + SPIEL_W:
        return None
    return 'Hausanschluss: Start wartet, frei sind %.1f kW, noetig %.1f kW' % (max(0.0, u['frei_w']) / 1000.0, w / 1000.0)


def last_start(ordner, name, jetzt_s, w):
    """dieser Lauf schaltet die Last ein: ab jetzt rechnen die anderen mit ihr"""
    pfad = os.path.join(ordner, name, LAST_DATEI)
    m = _last_lesen(pfad)
    m.update(um=jetzt_s, start=jetzt_s, w=round(max(0.0, _zahl(w) or 0.0)), will_w=0)
    _last_schreiben(pfad, m)


def last_wartende(ordner, jetzt_s):
    """fuer den Waechter: -> [(stellweg, seit, w)] der Heizungen, die seit LAST_MELDEN_S keinen Platz bekommen, die laengste zuerst. Wirft nie."""
    R = []
    try:
        for x in sorted(os.listdir(ordner)) if LAST else []:
            j = _last_lesen(os.path.join(ordner, x, LAST_DATEI))
            w, dauer = _zahl(j.get('will_w')), LAST_MELDEN_S.get(j.get('rang'))
            if w and dauer and _vor(jetzt_s + LAST_VORLAUF_S, j.get('will'), LAST_LIEF_S) and _vor(jetzt_s, j.get('will_seit'), 1e9) and jetzt_s - j['will_seit'] >= dauer:
                R.append((x, j['will_seit'], w))
    except (OSError, TypeError):
        return []
    return sorted(R, key=lambda r: r[1])


def last_lage(anlage_mod, zustand_f, jetzt_s):
    """fuer die Treiber an Home Assistant: -> {max_kw, netz_w, akku_w} oder None ohne Grenze. zustand_f(entity) -> Zustand. Wirft nur bei unlesbarem Standort."""
    max_kw = last_grenze_kw(anlage_mod)
    if max_kw is None:
        return None

    def lies(rolle):
        from basis import wp_ha
        try:
            e = anlage_mod.ent(rolle)
            return wp_ha.netz_w({e: zustand_f(e)}, e, anlage_mod.faktor(rolle), jetzt_s)[0] if e else None
        except Exception:
            return None
    weicht = grenze_kw(anlage_mod) is not None
    e_ = lies('akku.entlade_w') if weicht else None
    return {'max_kw': max_kw, 'netz_w': lies('netz.w'), 'akku_w': max(0.0, -e_) if e_ is not None else 0.0}


def mit_last(pruefung, *a):
    """fuer die Selbsttests: ANSCHLUSS_LAST_V1 ist dabei an, wie auch immer LAST ausgeliefert ist"""
    global LAST
    alt, LAST = LAST, True
    try:
        return pruefung(*a)
    finally:
        LAST = alt


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/anschluss_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest', '_selbsttest_last'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'anschluss', name)


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(__getattr__('selbsttest')())
    print(__doc__)
    sys.exit(2)
