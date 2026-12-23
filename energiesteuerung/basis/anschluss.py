# -*- coding: ascii -*-
"""basis.anschluss -- ANSCHLUSS_V1 (23.12.2026, Bauform doku claude/BAU_2026-12-90_HAUSANSCHLUSS.md): die Grenze am Hausanschluss.

Einstellung netz_max_kw (Katalog einstellungen, 0 = keine Grenze, Vorgabe): laedt der Hausakku aus dem Netz, soll das ganze Haus zusammen nicht
mehr ziehen. Ohne Eintrag ist grenze_kw() None, und jeder Leser rechnet genau wie ohne diese Datei.
Leser: der Verteiler (Obergrenze je Viertel beim Laden aus dem Netz), basis/akku_ha.py (Schutzregel, jede Minute), motor/waechter.py (Meldung).
Mit evcc als Steller rechnen Plan und Treiber mit der vollen Ladeleistung des Akkus (EVCC_NETZLADEN_V1: evcc laedt nie mit weniger).
Sie ersetzt keine Sicherung und keine Steuerbox: Haushalt, Auto und Waermepumpe bremst sie nicht, nur der Akku weicht.
Nur Standardbibliothek. Aufruf: python3 -B ~/basis/anschluss.py --selbsttest
"""
import math
import sys

FASSUNG = 'ANSCHLUSS_V1'
EINSTELLUNG = 'netz_max_kw'
BAUSTEIN, STELLWEG, OHNE_WIRKUNG = 'netzladen', 'hausakku', ('niemand',)
SPIEL_W = 100.0       # Messrauschen am Zaehler
LUFT_KW = 0.5         # so weit bleibt der Plan unter der Grenze
HALTE_S = 900.0       # Pause nach zu viel Last
BLIND_S = 300.0       # Pause ohne lesbaren Netzbezug (ein Zaehler mit Aussetzern schaltete sonst jede Minute um)
FRISCH_S = 180.0      # so lange gilt die zuletzt erlaubte Ladung als laufend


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
    print('%s SELBSTTEST: %d ok, %d FEHL' % (FASSUNG, n[0], n[1]))
    return 1 if n[1] else 0


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(selbsttest())
    print(__doc__)
    sys.exit(2)
