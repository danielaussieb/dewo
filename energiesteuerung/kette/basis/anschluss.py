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


def _selbsttest_last(ck):
    global LAST
    import shutil
    import tempfile
    o = tempfile.mkdtemp()
    try:
        LAST = False
        ck(last_grenze_kw(type('A', (), {'einstellung': lambda s, k: (11, 'app')})()) is None and last_wartende(o, 1e9) == [], 'Last: Rueckweg LAST = False -> keine Grenze fuer die Lasten')
        LAST = True
        ck([last_grenze_kw(type('A', (), {'einstellung': lambda s, k, w=w: (w, 'app')})()) for w in (11, 0, None, 'x')] == [11.0, None, None, None], 'Last: die Grenze gilt ohne Netzladen')

        def haus(lasten, grund, minuten=30, grenze=10.0, akku=lambda i: 0.0, tot=lambda i: False, aus_nach=None, traege=False, laeuft=None, will=lambda x, i: True, vorrang=False):
            """lasten {name: (rang, w, fest)}; jede will immer an. -> {name: 'LL--'} je Minute"""
            shutil.rmtree(o); os.makedirs(o)
            an, spur = dict((x, False) for x in lasten), dict((x, '') for x in lasten)
            if aus_nach is not None:
                an = dict((x, True) for x in lasten)
            an.update(dict((x, True) for x in laeuft or ()))
            netz = lambda i: grund(i) + akku(i) + sum(lasten[x][1] for x in lasten if an[x])
            davor = netz(0)
            for i in range(minuten):
                n0, davor = (davor if traege == 2 else netz(i)), netz(i)   # 2: er haengt eine ganze Minute nach; ein traeger Zaehler zeigt eine Aenderung erst in der naechsten Minute
                for j, x in enumerate(lasten):
                    t = 1e9 + 60.0 * i + j
                    r, w, fest = lasten[x]
                    fest = fest(i) if callable(fest) else fest
                    u = last_urteil(o, x, r, t, grenze, None if tot(i) else n0 if traege else netz(i), an[x], w, True, fest, akku(i))
                    if u['ab']:
                        an[x] = False
                    elif not will(x, i):
                        an[x] = False
                    elif not an[x] and last_passt(u, w) is None:
                        an[x] = True
                        last_start(o, x, t, w)
                    if vorrang and not an[x] and will(x, i):
                        last_will(o, x, t, w)
                    spur[x] += 'L' if an[x] else '-'
            return spur
        L = {'heizstab': (RANG_GERAET, 3000.0, False), 'sg_ready': (RANG_WP, 2500.0, False), 'auto': (RANG_AUTO, 4000.0, False)}
        r = haus(L, lambda i: 400.0)
        ck(all(set(v[4:]) == {'L'} and v.count('-') <= 3 for v in r.values()), 'Last: alles passt, alles laeuft, nacheinander gestartet: %s' % r)
        r = haus(L, lambda i: 2000.0, aus_nach=0)
        ck(r['heizstab'][0] == 'L' and r['heizstab'].count('L') <= 2 and set(r['sg_ready']) == {'L'} == set(r['auto']), 'Last: zu viel -> nur der Heizstab geht, nach einer Minute: %s' % r)
        r = haus(L, lambda i: 400.0 if i < 5 else 8500.0 if i < 13 else 400.0, aus_nach=0)
        ck(all('-' in v and v.endswith('L') for v in r.values()) and r['heizstab'].index('-') < r['sg_ready'].index('-') < r['auto'].index('-'), 'Last: reicht einer nicht, geht der naechste, und alle kommen wieder: %s' % r)
        ck(all(v.count('L-') == 1 for v in r.values()) and all(14 <= v.count('-') <= 24 for v in r.values()), 'Last: je ein Abwurf, eine Viertelstunde Pause: %s' % r)
        r = haus(L, lambda i: 400.0 if i < 5 else 3900.0, aus_nach=0)
        ck('-' in r['auto'] and '-' not in r['heizstab'] and '-' not in r['sg_ready'], 'Last: wer allein genuegt, geht (3,4 kW zu viel: das Auto): %s' % r)
        r = haus(L, lambda i: 2000.0, aus_nach=0, traege=True)
        ck('-' in r['heizstab'] and set(r['sg_ready']) == {'L'} == set(r['auto']), 'Last: nach dem ersten Abwurf wartet der naechste, bis der Zaehler es zeigt: %s' % r)
        r = haus({'auto': L['auto']}, lambda i: 400.0, akku=lambda i: 8000.0 if i < 1 else 0.0, minuten=3)
        ck(r['auto'] == 'LLL', 'Last: das Laden des Hausakkus haelt keinen Start auf, er weicht: %s' % r)
        F = dict(L, heizstab=(RANG_GERAET, 3000.0, True))
        r = haus(F, lambda i: 2000.0, aus_nach=0)
        ck(set(r['heizstab']) == {'L'} and '-' in r['sg_ready'], 'Last: im Mindestlauf nur, wenn sonst nichts geht: %s' % r)
        r = haus({'heizstab': F['heizstab']}, lambda i: 9000.0, aus_nach=0)
        ck('-' in r['heizstab'], 'Last: ... dann aber doch: %s' % r)
        r = haus(L, lambda i: 9000.0)
        ck(all(set(v) == {'-'} for v in r.values()), 'Last: was nicht hineinpasst, startet nicht: %s' % r)
        r = haus(L, lambda i: 4000.0, minuten=2)
        ck(r['heizstab'] == 'LL' and r['sg_ready'] == '--' and r['auto'] == '--', 'Last: wer eben startete, zaehlt schon: %s' % r)
        r = haus(L, lambda i: 9500.0 if i % 5 == 0 else 300.0, aus_nach=0)
        ck(all(set(v) == {'L'} for v in r.values()), 'Last: eine kurze Spitze wirft nichts ab: %s' % r)
        r = haus(L, lambda i: 2000.0, tot=lambda i: True)
        ck(all(set(v) == {'L'} for v in r.values()), 'Last: Zaehler tot -> nichts abgeworfen, nichts gesperrt: %s' % r)
        r = haus(L, lambda i: 400.0, akku=lambda i: 5000.0 if 5 <= i < 7 else 0.0, aus_nach=0)
        ck(all(set(v) == {'L'} for v in r.values()), 'Last: der Hausakku weicht zuerst: %s' % r)
        r = haus(L, lambda i: 400.0, akku=lambda i: 5000.0 if 5 <= i else 0.0)
        ck('-' in r['auto'] or '-' in r['heizstab'], 'Last: weicht er nicht, geht doch eine Last: %s' % r)
        # Vorrang: die Waermepumpe geht vor
        V = {'infrarot': (RANG_HEIZUNG, 6000.0, False), 'sg_ready': (RANG_WP, 3000.0, False)}
        r = haus(V, vorrang=True, grund=lambda i: 2000.0, laeuft=['infrarot'], minuten=60)
        ck(set(r['sg_ready'][4:]) == {'L'} and set(r['infrarot'][3:]) == {'-'}, 'Last: laeuft schon etwas Unwichtigeres und passt die Waermepumpe nur ohne es hinein, weicht es: %s' % r)
        r = haus(V, vorrang=True, grund=lambda i: 2000.0, laeuft=['infrarot'], minuten=60, will=lambda x, i: x == 'infrarot' or 10 <= i < 30)
        ck(set(r['sg_ready'][14:30]) == {'L'} and set(r['infrarot'][:10]) == {'L'} == set(r['infrarot'][34:]) and r['infrarot'].count('L-') == 1, 'Last: ... nur solange sie will, danach laeuft es wieder: %s' % r)
        r = haus(V, vorrang=True, grund=lambda i: 7500.0, laeuft=['infrarot'], minuten=30, grenze=14.0, will=lambda x, i: x == 'infrarot' or i >= 5)
        ck(set(r['sg_ready'][9:]) == {'L'} and '-' in r['infrarot'], 'Last: ... auch an einem groesseren Anschluss: %s' % r)
        r = haus(dict(V, infrarot=(RANG_HEIZUNG, 1000.0, False)), vorrang=True, grund=lambda i: 8000.0, laeuft=['infrarot'])
        ck(set(r['infrarot']) == {'L'} and set(r['sg_ready']) == {'-'}, 'Last: passt sie auch dann nicht, muss niemand weichen: %s' % r)
        r = haus(dict(V, infrarot=(RANG_HEIZUNG, 6000.0, lambda i: i < 12)), vorrang=True, grund=lambda i: 2000.0, laeuft=['infrarot'])
        ck(set(r['infrarot'][:12]) == {'L'} and set(r['infrarot'][13:]) == {'-'} and set(r['sg_ready'][15:]) == {'L'}, 'Last: der Mindestlauf geht zu Ende, dann weicht es: %s' % r)
        r = haus(dict(V, bad=(RANG_HEIZUNG, 800.0, False), infrarot=(RANG_HEIZUNG, 3000.0, False)), vorrang=True, grund=lambda i: 4200.0, laeuft=['infrarot', 'bad'])
        ck(set(r['bad']) == {'L'} == set(r['sg_ready'][4:]) and set(r['infrarot'][3:]) == {'-'}, 'Last: nur eines weicht, naemlich wer allein genuegt: %s' % r)
        r = haus(V, vorrang=True, grund=lambda i: 2000.0, laeuft=['sg_ready'])
        ck(set(r['sg_ready']) == {'L'} and set(r['infrarot']) == {'-'}, 'Last: umgekehrt weicht die Waermepumpe nie: %s' % r)
        r = haus(V, vorrang=True, grund=lambda i: 9000.0 if i % 40 < 6 else 2000.0, laeuft=['infrarot'], minuten=200)
        ck(r['sg_ready'].count('L') > 100 and r['infrarot'].count('L-') <= 5, 'Last: nach jeder Pause kommt die Waermepumpe zuerst wieder: %s' % r)
        r = haus({'sg_ready': V['sg_ready'], 'infrarot': (RANG_HEIZUNG, 1500.0, False)}, vorrang=True, grund=lambda i: 8000.0, minuten=120, traege=2)
        ck(r['infrarot'].count('L') >= 118 and set(r['sg_ready']) == {'-'}, 'Last: ein traeger Zaehler zeigt den Start noch nicht, deshalb weicht niemand umsonst: %s' % r)
        r = haus(L, vorrang=True, grund=lambda i: 400.0)
        ck(all(set(v[4:]) == {'L'} and v.count('L-') == 0 for v in r.values()), 'Last: passt alles, weicht niemand: %s' % r)

        def neben(name, w, netz, will, seit, an=True):   # ein Lauf neben einer Waermepumpe, die vor `will` s zuletzt wollte und seit `seit` s wartet, und einer Infrarotheizung, die laeuft
            shutil.rmtree(o)
            for x, k in (('sg_ready', {'rang': RANG_WP, 'an': False, 'w': 0, 'will': 1e9 - will, 'will_w': 3000, 'will_seit': 1e9 - seit}), ('infrarot', {'rang': RANG_HEIZUNG, 'an': True, 'kann': True, 'w': 3000})):
                _last_schreiben(os.path.join(o, x, LAST_DATEI), dict(k, um=1e9 - 30))
            u = last_urteil(o, name, RANG_HEIZUNG, 1e9, 10.0, netz, an, w, True)
            return u['ab'], u['frei_w']
        a = [neben('bad', 0.0, 3000.0, x, 300, False) for x in (30, 300)]
        ck(a == [(False, 4000.0), (False, 7000.0)], 'Last: solange sie wartet, bleibt ihr Platz frei, danach nicht mehr: %s' % a)
        a = [neben('bad', 800.0, 8000.0, 30, 300), neben('infrarot', 3000.0, 8000.0, 30, 300), neben('infrarot', 3000.0, 8000.0, 30, 30)]
        ck([x[0] for x in a] == [False, True, False], 'Last: es weicht, wer allein genuegt, und erst nach einer Minute Warten: %s' % a)
        neben('bad', 0.0, 6400.0, 30, 300, False)   # neben der Infrarotheizung startete eben eine Waschmaschine: am Zaehler (6,4 kW) steht er schon, 3 kW passen noch
        _last_schreiben(os.path.join(o, 'stab', LAST_DATEI), {'um': 1e9 - 30, 'rang': RANG_GERAET, 'an': True, 'kann': False, 'w': 3000, 'start': 1e9 - 90})
        a = last_urteil(o, 'infrarot', RANG_HEIZUNG, 1e9, 10.0, 6400.0, True, 3000.0, True)
        ck(not a['ab'], 'Last: ein Start, den der Zaehler schon zeigt, zaehlt beim Weichen nicht doppelt: %s' % a)
        shutil.rmtree(o)   # traeger Zaehler, 7 kW: die Waermepumpe wartet auf 4,5 kW, eine Heizung (2 kW) weicht ihr eben, eine zweite (0,8 kW) ist im Mindestlauf, eine dritte moechte starten
        a, F = [], lambda i: 1e9 + 60 * i
        for i in range(8):
            last_urteil(o, 'sg_ready', RANG_WP, F(i), 7.0, 4800.0, False, 0.0, True); last_will(o, 'sg_ready', F(i), 4500.0)
            x = last_urteil(o, 'a', RANG_HEIZUNG, F(i) + 3, 7.0, 4800.0, i < 6, 2000.0 if i < 6 else 0.0, True, i < 5)
            last_urteil(o, 'b', RANG_HEIZUNG, F(i) + 6, 7.0, 4800.0, True, 800.0, True, True)
            a.append((x['ab'], last_urteil(o, 'c', RANG_HEIZUNG, F(i) + 9, 7.0, 4800.0, False, 0.0, True)['frei_w']))
        ck(a[4:] == [(x, -2300.0) for x in (False, True, True, True)], 'Last: was eben weicht, macht der Waermepumpe Platz, auch bevor der Zaehler es zeigt, und niemand startet hinein: %s' % a)
        a = []
        shutil.rmtree(o)
        for i in range(9):   # endet eine Last nach Plan, muss keine zweite umsonst weichen, nur weil der Zaehler die erste noch zeigt
            last_urteil(o, 'sg_ready', RANG_WP, F(i), 7.0, 4800.0, False, 0.0, True); last_will(o, 'sg_ready', F(i), 4500.0)
            last_urteil(o, 'a', RANG_HEIZUNG, F(i) + 3, 7.0, 4800.0, i < 7, 2000.0 if i < 7 else 0.0, True, True)
            a.append(last_urteil(o, 'b', RANG_HEIZUNG, F(i) + 6, 7.0, 4800.0, True, 800.0, True, i < 7)['ab'])
        ck(not any(a), 'Last: was von selbst eben ging, reicht vielleicht schon: %s' % a)
        # die Meldung: wer seit Stunden keinen Platz bekommt
        haus(V, vorrang=True, grund=lambda i: 9000.0, minuten=126, laeuft=['infrarot']); a = last_wartende(o, 1e9 + 126 * 60)
        ck([(x[0], x[2]) for x in a] == [('sg_ready', 3000)] and a[0][1] == 1e9 + 1 and last_wartende(o, 1e9 + 200 * 60) == [], 'Last: nach gut zwei Stunden ohne Platz steht die Waermepumpe in der Meldung, die Stromheizung noch nicht: %s' % (a,))
        haus(V, vorrang=True, grund=lambda i: 9000.0 if i < 60 or i > 90 else 2000.0, minuten=126)
        ck(last_wartende(o, 1e9 + 126 * 60) == [], 'Last: lief sie dazwischen eine halbe Stunde, zaehlt es von vorn')
        haus(V, vorrang=True, grund=lambda i: 9000.0, minuten=126, will=lambda x, i: i % 30 < 20); a = last_wartende(o, 1e9 + 126 * 60)
        ck([x[0] for x in a] == ['sg_ready'], 'Last: kurze Pausen dazwischen nicht: %s' % (a,))

        def zwei(n_auto=lambda auto: 9500.0 + 4000.0 * auto, blind=False, vor=0):   # ein Heizstab neben dem Auto; -> die Minute, in der das Auto geht
            shutil.rmtree(o); os.makedirs(o)
            for i in range(30):
                n_ = n_auto(True)
                a_ = last_urteil(o, 'heizstab', 4, 1e9 + 60 * i + vor, 10.0, None if blind else n_, True, 6000.0, True)['ab']
                if last_urteil(o, 'auto', 1, 1e9 + 60 * i, 10.0, n_, True, 2000.0 if blind else 4000.0, True)['ab']:
                    return i, a_
            return None, a_
        ck(zwei()[0] in (3, 4), 'Last: eine Last, die nicht ausgeht, haelt die anderen nicht auf: %s' % (zwei(),))
        ck(zwei(blind=True)[0] in (1, 2), 'Last: wer den Zaehler nicht sieht, haelt die anderen nicht auf: %s' % (zwei(blind=True),))
        ck(zwei(vor=1)[0] in (3, 4), 'Last: eine Datei von eben, eine Sekunde voraus, zaehlt: %s' % (zwei(vor=1),))
        ck(last_passt({'frei_w': 3900.0}, 4000.0) is None and last_passt({'frei_w': 3800.0}, 4000.0) and last_passt({'frei_w': -500.0}, 200.0), 'Last: beim Start gilt dasselbe Spiel wie beim Abwurf')
        shutil.rmtree(o); os.makedirs(o)
        a = [last_urteil(o, 'heizstab', 4, 1e9 + 60 * i, 10.0, 12000.0, True, 3000.0, False)['ab'] for i in range(9)]
        ck(not any(a), 'Last: was ein Mensch eingeschaltet hat, bleibt an')
        os.makedirs(os.path.join(o, 'x'), exist_ok=True); open(os.path.join(o, 'x', LAST_DATEI), 'w').write('{kaputt')
        open(os.path.join(o, 'heizstab', LAST_DATEI), 'w').write('')
        ck(last_urteil(o, 'heizstab', 4, 1e9, 10.0, 4000.0, True, 3000.0, True) == {'ab': False, 'frei_w': 6000.0, 'grenze_kw': 10.0, 'netz_w': 4000.0, 'text': None}, 'Last: kaputte Dateien halten nichts auf')
        _last_schreiben(os.path.join(o, 'heizstab', LAST_DATEI), {'um': 2e9, 'bis': 2e9, 'seit': 2e9})
        ck(not last_urteil(o, 'heizstab', 4, 1e9, 10.0, 4000.0, True, 3000.0, True)['ab'], 'Last: zurueckgestellte Uhr sperrt nicht ewig')
    finally:
        shutil.rmtree(o, ignore_errors=True)


def selbsttest():
    n = [0, 0]

    def ck(b, t):
        n[0 if b else 1] += 1
        if not b:
            print('  FEHL %s' % t)

    class A(object):
        def __init__(self, w):
            self.w = w

        def einstellung(self, k):
            if k != EINSTELLUNG or self.w == 'fehlt':
                raise KeyError(k)
            return self.w, 'app'
    ck(grenze_kw(A(24)) == 24.0 and grenze_kw(A(17.5)) == 17.5, 'die Grenze')
    for w in (0, 0.0, -3, None, True, 'x', float('nan'), float('inf'), 'fehlt'):
        ck(grenze_kw(A(w)) is None, 'keine Grenze: %r' % (w,))
    ck(grenze_kw(object()) is None, 'alte anlage.py ohne Einstellungen')
    ck(plan_kw(None) is None and plan_kw(12.0) == 11.5 and plan_kw(0.0) == 0.0, 'Plan: Luft, nie negativ')

    class B(A):
        def __init__(self, w, an, steller):
            A.__init__(self, w)
            self.an, self.steller = an, steller

        def hat(self, b):
            return self.an

        def stellweg(self, n_):
            return {'steller': self.steller}
    ck([grenze_kw(B(9, *x)) for x in ((True, 'ha_profil'), (True, 'eigen'), (False, 'ha_profil'), (True, 'evcc'), (True, 'niemand'))] == [9.0, 9.0, None, 9.0, None],
       'die Grenze gilt nur, wo die App den Akku aus dem Netz laedt')
    ck(akku_sperre(None, 9000, None, None)[0] is False, 'Sperre: ohne Grenze nie')
    ck(akku_sperre(12.0, 5000, 8000, 0)[0] and not akku_sperre(12.0, 5000, 8000, 5000)[0], 'Sperre: die eigene Ladung zaehlt nicht doppelt')
    ck(akku_sperre(12.0, 5000, 8000, None)[0], 'Sperre: Ladeleistung unbekannt zaehlt 0')
    ck(not akku_sperre(12.0, 5000, 7050, 0)[0] and akku_sperre(12.0, 5000, 7150, 0)[0], 'Sperre: 100 W Spiel')
    ck(akku_sperre(4.0, 5000, None, 0)[0] and not akku_sperre(4.0, 5000, -3000, 0)[0], 'Sperre: Bezug unlesbar greift, eigene Sonne zaehlt mit')
    ck(not akku_sperre(12.0, 5000, 11000, None, True)[0] and akku_sperre(12.0, 5000, 12500, None, True)[0] and akku_sperre(12.0, 5000, None, 0, True)[0],
       'Sperre: laeuft die Ladung schon, zaehlt der Bezug selbst')
    ck(akku_sperre(10.0, 3000, 3000, 0, False, 5000)[0] and not akku_sperre(10.0, 3000, 3000, 0)[0], 'Sperre: was der Akku dem Haus gibt, zaehlt als Last')

    def reihe(haus, soll, entlade=False, lade=False, dis=5000.0, minuten=40):   # das Haus als Modell: gesperrt versorgt der Akku es; -> 'L' laedt, '-' gesperrt
        m, w, out = {}, 0.0, ''
        for i in range(minuten):
            d = min(dis, haus(i)) if not w else 0.0
            g = akku_urteil(m, 60.0 * i, 10.0, soll(i), haus(i) + w - d, w if lade else None, w == soll(i) and w > 0, d if entlade else None)[0]
            w = 0.0 if g else soll(i)
            out += '-' if g else 'L'
        return out
    r1, r2 = reihe(lambda i: 8000.0, lambda i: 3000.0, True, True), reihe(lambda i: 8000.0, lambda i: 3000.0)
    ck('L' not in r1[2:], 'Modell: 8 kW im Haus, Entladung lesbar -> bleibt gesperrt: ' + r1)
    ck(r2.count('L') <= 3 and 'LL' not in r2, 'Modell: Entladung nicht lesbar -> hoechstens ein Versuch je Viertelstunde: ' + r2)
    r3 = reihe(lambda i: 2000.0, lambda i: 7000.0 - 100.0 * (i // 5 % 2), dis=0.0)
    ck(set(r3) == {'L'}, 'Modell: der Plan aendert die Leistung, Ladeleistung nicht lesbar -> laedt durch: ' + r3)
    r4 = reihe(lambda i: 6500.0 + 300.0 * (-1) ** i, lambda i: 3000.0, dis=0.0)
    ck(set(r4) == {'L'}, 'Modell: Schwankung um 300 W bei Luft aus dem Plan -> laedt durch: ' + r4)
    r5 = reihe(lambda i: 9000.0 if i < 3 else 1000.0, lambda i: 3000.0, dis=0.0)
    ck(r5 == '-' * 17 + 'L' * 23, 'Modell: nach der Lastspitze geht es nach der Pause weiter: ' + r5)
    m, r6 = {}, ''
    for i in range(20):
        r6 += '-' if akku_urteil(m, 60.0 * i, 10.0, 3000.0, None if i % 2 else 4000.0, 0.0)[0] else 'L'
    ck(r6 == 'L' + '-' * 19, 'Zaehler mit Aussetzern: kein Umschalten im Minutentakt: ' + r6)
    m = {'bis': 1e9}
    ck(not akku_urteil(m, 0.0, 10.0, 3000, 0, 0)[0] and akku_urteil({'bis': 60.0}, 0.0, 10.0, 3000, 0, 0)[0], 'Uhr zurueckgestellt sperrt nicht ewig')
    mit_last(_selbsttest_last, ck)
    print('%s SELBSTTEST: %d ok, %d FEHL' % (FASSUNG, n[0], n[1]))
    return 1 if n[1] else 0


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(selbsttest())
    print(__doc__)
    sys.exit(2)
