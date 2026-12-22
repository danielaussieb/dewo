# -*- coding: ascii -*-
"""basis.heizverbrauch -- HEIZVERBRAUCH_V1 (22.12.2026, BAU_2026-12-81 Par. 5): aus dem, was auf der Rechnung steht, die Heizwaerme des Hauses.

Der Plan braucht EINE Groesse: heizwaerme_kwh_jahr (Kennwert am Platz haus: Heizwaerme in einem ueblichen Jahr, ohne Warmwasser). Kaum jemand kennt sie. Diese
Rechnung nimmt den Jahresverbrauch in der Einheit der Rechnung, auch mehrere Brennstoffe zugleich, oder Wohnflaeche und Baujahr, und sagt in Klartext zurueck,
was sie verstanden hat. Gerufen von der Einrichtung (Seite Heizen) und von Konfigurieren.

  aus_verbrauch([(menge, einheit), ...], warmwasser, cop)  -> Ergebnis
  aus_flaeche(m2, baujahr, warmwasser)                      -> Ergebnis
  aus_tagen(tage, einheit)                                  -> Ergebnis aus gemessenen Tagesmengen (Gaszaehler) gegen die Aussentemperatur
Ergebnis: {'kwh': gerundet oder None, 'fehler': Satz oder None (so nicht rechenbar), 'rueckfrage': Satz oder None (rechenbar, aber unwahrscheinlich: einmal
fragen, nach Bestaetigung gilt der Wert), 'text': die Rueckanzeige oder None}. Nur Standardbibliothek, rein, wirft nie.

Umrechnung (Heizwert Hi; Quellen in der Doku): Gas 10 kWh/m3, auf der Rechnung stehen kWh nach Brennwert (x 0,9) . Heizoel 10 kWh/l . Fluessiggas 45 990 kJ/kg =
12,8 kWh/kg, fluessig 0,51 kg/l = 6,5 kWh/l . Pellets 4,9 kWh/kg . Scheitholz lufttrocken 1900 (hart) und 1400 kWh (weich) je Raummeter . Kessel: Gas und Oel 0,9
(im Feld gemessen 0,83 Niedertemperatur, 0,96 Brennwert, auf Hi), Holz 0,8 (angenommen). Strom der Waermepumpe x Leistungszahl, mit der der Plan zurueckrechnet:
ohne Puffer kuerzt sie sich heraus."""
import math

FASSUNG = 'HEIZVERBRAUCH_V1'
KESSEL, HOLZ = 0.9, 0.8
# Schluessel: (Wahl in der Liste, Wort in der Rueckanzeige, nutzbare kWh Waerme je Einheit; None = Leistungszahl)
EINHEITEN = {
    'gas_kwh': ('Gas in kWh', 'kWh Gas', 0.9 * KESSEL),
    'gas_m3': ('Gas in m\u00b3', 'm\u00b3 Gas', 10.0 * KESSEL),
    'oel_l': ('Heiz\u00f6l in Litern', 'Liter Heiz\u00f6l', 10.0 * KESSEL),
    'fluessiggas_l': ('Fl\u00fcssiggas in Litern', 'Liter Fl\u00fcssiggas', 6.5 * KESSEL),
    'pellets_kg': ('Pellets in kg', 'kg Pellets', 4.9 * HOLZ),
    'hartholz_rm': ('Hartholz in Raummetern (Buche, Eiche)', 'Raummeter Hartholz', 1900.0 * HOLZ),
    'weichholz_rm': ('Weichholz in Raummetern (Fichte, Kiefer)', 'Raummeter Weichholz', 1400.0 * HOLZ),
    'fernwaerme_kwh': ('Fernw\u00e4rme in kWh', 'kWh Fernw\u00e4rme', 1.0),
    'wp_strom_kwh': ('Strom der W\u00e4rmepumpe in kWh', 'kWh Strom der W\u00e4rmepumpe', None),
}
VERWECHSELT = {'gas_kwh': 'gas_m3', 'gas_m3': 'gas_kwh'}   # die haeufige Verwechslung: Faktor 10
WARMWASSER = 0.15            # Anteil des Warmwassers, wenn dieselbe Heizung es macht
UEBLICH = (4000.0, 60000.0)  # kWh im Jahr: ausserhalb fragt die Einrichtung einmal nach (nachgerechnet: 97 % der Fehler um den Faktor 10, 1 % falscher Alarm)
GRENZEN = (500.0, 500000.0)  # der Bereich des Kennwerts im Katalog
UEBLICHES_HAUS = 21000.0
GRADSTUNDEN = 24.0 * 3500.0  # wie waermefelder.GRADTAGE_JAHR_KD
NORMAL_C, HEIZGRENZE_C = 20.0, 15.0
COP = 3.4                    # wie Verteiler WP_COP_VORGABE_V1
BAUJAHRE = ((1994, 120.0), (2001, 93.0), (2009, 75.0), (9999, 50.0))   # bis Jahr: kWh Endenergie je m2 mit Warmwasser (Median aus Energieausweisen, Ein- und Zweifamilienhaeuser)
JAHR_BEREICH, FLAECHE_BEREICH = (1500, 2100), (20.0, 1000.0)
TAGE_MIN, KALT_MIN_K = 14, 5.0   # aus_tagen: so viele Heiztage, und im Mittel so viele Grad unter der Normaltemperatur
SOMMER_C, SOMMER_TAGE = 17.0, 10
KLEIN_KWH = 500.0           # aus_verbrauch: so wenig aus einem von mehreren Brennstoffen fragt nach
STILL_MAX = 0.05            # aus_tagen: Anteil kalter Tage mit 0, darueber meldet der Zaehler nur alle paar Tage
STEIL = (0.45, 2.2)         # aus_tagen: Anstieg der Tagesmenge je Grad, gemessen am Mittel je Grad; darunter Warmwasser, darueber heizt bei milder Luft etwas anderes
SCHWER_MAX = 0.25           # aus_tagen: so weit duerfen Mittel und Median je Grad auseinander, sonst tragen einzelne Tage zu viel
FOLGT_MIN = 0.5              # aus_tagen: so gut muss die Tagesmenge der Kaelte folgen (Korrelation), sonst heizt dieser Zaehler nicht (Herd, Durchlauferhitzer)


def zahl(s):
    """-> float oder None. Text wie auf der Rechnung: '1.500' = 1500, '2.000,5' = 2000.5, '14,5' = 14.5, '1 500' = 1500."""
    if isinstance(s, bool) or s is None:
        return None
    if isinstance(s, str):
        s = s.strip().replace(' ', '').replace('\u00a0', '').replace('\u202f', '')
        s = s[:-2] if s.endswith((',-', ',\u2013')) else s
        if ',' in s:
            ganz, _, nach = s.partition(',')
            g = ganz.split('.')
            if ',' in nach or '.' in nach or len(g) > 1 and (len(g[0]) > 3 or any(len(x) != 3 for x in g[1:])) or len(g) == 1 and len(nach) == 3 and ganz not in ('', '0', '-0'):
                return None   # '20,000' kann 20 oder 20.000 heissen: nicht raten
            s = ganz.replace('.', '') + '.' + nach
        else:
            t = s.split('.')
            if len(t) > 1 and t[0] not in ('', '0') and len(t[0]) <= 3 and all(len(x) == 3 for x in t[1:]):
                s = ''.join(t)
    try:
        x = float(s)
    except (TypeError, ValueError, OverflowError):
        return None
    return x if math.isfinite(x) else None


def wort(x):
    """1500.0 -> '1.500', 14.5 -> '14,5'."""
    x = round(x, 1)
    if x == int(x):
        return '{:,}'.format(int(x)).replace(',', '.')
    return '{:,.1f}'.format(x).replace(',', ' ').replace('.', ',').replace(' ', '.')


def _raus(kwh=None, fehler=None, rueckfrage=None, text=None):
    return {'kwh': kwh, 'fehler': fehler, 'rueckfrage': rueckfrage, 'text': text}


def _fertig(roh, was, warmwasser, tipp=None):
    """Waerme mit Warmwasser (kWh) -> Ergebnis mit Rueckanzeige."""
    kwh = round(roh * (1.0 - WARMWASSER if warmwasser else 1.0), -2)
    if not GRENZEN[0] <= kwh <= GRENZEN[1]:
        return _raus(fehler='%s ergibt %s kWh Heizw\u00e4rme im Jahr. Das kann nicht stimmen, bitte Zahl und Einheit pr\u00fcfen.%s' % (was, wort(kwh), tipp or ''))
    t = '%s: rund %s kWh Heizw\u00e4rme im Jahr%s. An einem Tag mit 0 \u00b0C braucht das Haus damit rund %s kWh W\u00e4rme. Ein \u00fcbliches Haus braucht %s kWh im Jahr.' % (
        was, wort(kwh), ', Warmwasser schon abgezogen' if warmwasser else '', wort(round(kwh / GRADSTUNDEN * 24.0 * NORMAL_C)), wort(UEBLICHES_HAUS))
    r = None
    if not UEBLICH[0] <= kwh <= UEBLICH[1]:
        r = '%s kWh Heizw\u00e4rme im Jahr sind sehr %s f\u00fcr ein Wohnhaus.%s Stimmen Zahl und Einheit?' % (wort(kwh), 'wenig' if kwh < UEBLICH[0] else 'viel', tipp or '')
    return _raus(kwh, None, r, t)


def aus_verbrauch(teile, warmwasser, cop=None):
    """[(menge, einheit), ...] im Jahr -> Ergebnis. Leere Mengen zaehlen nicht; warmwasser: dieselbe Heizung macht auch das Warmwasser."""
    try:
        roh, namen, tipp, klein = 0.0, [], None, ''
        voll = [(m, e) for m, e in teile or [] if not (m is None or isinstance(m, str) and not m.strip())]
        for menge, einheit in voll:
            if einheit not in EINHEITEN:
                return _raus(fehler='Bitte die Einheit w\u00e4hlen.')
            m = zahl(menge)
            if m is None:
                return _raus(fehler='Bitte nur die Zahl eintragen, zum Beispiel 1.500 oder 14,5.')
            if m <= 0:
                return _raus(fehler='Bitte eine Zahl gr\u00f6\u00dfer als 0 eintragen.')
            f = EINHEITEN[einheit][2]
            if f is None:
                c = zahl(cop) if cop is not None else COP
                if c is None or not 1.0 <= c <= 8.0:
                    return _raus(fehler='Die Leistungszahl der W\u00e4rmepumpe muss zwischen 1 und 8 liegen.')
                f = c
            if len(voll) > 1:   # unter mehreren faellt eine vertippte Zeile in der Summe nicht auf
                a = VERWECHSELT.get(einheit)
                if a and not UEBLICH[0] <= m * f <= UEBLICH[1] and UEBLICH[0] <= m * EINHEITEN[a][2] <= UEBLICH[1]:
                    klein = ' %s %s oder doch %s %s?' % (wort(m), EINHEITEN[einheit][1], wort(m), EINHEITEN[a][1])
                elif m * f < KLEIN_KWH:
                    klein = ' %s %s ist sehr wenig.' % (wort(m), EINHEITEN[einheit][1])
            roh += m * f
            namen.append('%s %s' % (wort(m), EINHEITEN[einheit][1]))
        if not voll:
            return _raus(fehler='Bitte den Verbrauch eines Jahres eintragen.')
        if len(voll) == 1 and voll[0][1] in VERWECHSELT:   # passt die Zahl mit der anderen Einheit in ein uebliches Haus, wird sie vorgeschlagen
            a = VERWECHSELT[voll[0][1]]
            if UEBLICH[0] <= zahl(voll[0][0]) * EINHEITEN[a][2] * (1.0 - WARMWASSER if warmwasser else 1.0) <= UEBLICH[1]:
                tipp = ' Sind es vielleicht %s %s?' % (wort(zahl(voll[0][0])), EINHEITEN[a][1])
        r = _fertig(roh, ' und '.join(namen) if len(namen) < 3 else ', '.join(namen[:-1]) + ' und ' + namen[-1], warmwasser, tipp)
        if klein and r['kwh'] is not None:
            r['rueckfrage'] = klein.strip() + ' ' + (r['rueckfrage'] or 'Stimmen Zahl und Einheit?')
        return r
    except Exception as x:
        return _raus(fehler='Nicht lesbar (%s).' % type(x).__name__)


def aus_flaeche(m2, baujahr, warmwasser):
    """Wohnflaeche und Baujahr -> Ergebnis (grob: rund 30 % daneben ist normal)."""
    try:
        a, j = zahl(m2), zahl(baujahr) if not isinstance(baujahr, str) else zahl(baujahr.strip().replace('.', ''))
        if a is None or not FLAECHE_BEREICH[0] <= a <= FLAECHE_BEREICH[1]:
            return _raus(fehler='Bitte die Wohnfl\u00e4che eintragen, %s bis %s m\u00b2.' % (wort(FLAECHE_BEREICH[0]), wort(FLAECHE_BEREICH[1])))
        if j is None or not JAHR_BEREICH[0] <= j <= JAHR_BEREICH[1]:
            return _raus(fehler='Bitte das Baujahr mit vier Ziffern eintragen.')
        e = next(k for bis, k in BAUJAHRE if j <= bis)
        r = _fertig(a * e * KESSEL, '%s m\u00b2, Baujahr %d' % (wort(a), j), True)   # die Ausweise enthalten das Warmwasser immer, darum immer abziehen
        if r['text']:
            r['text'] = 'Gesch\u00e4tzt aus ' + r['text']
            if r['kwh'] < UEBLICH[0]:   # ein kleines neues Haus ist so; Flaeche und Baujahr sind schon geprueft
                r['rueckfrage'] = None
        return r
    except Exception as x:
        return _raus(fehler='Nicht lesbar (%s).' % type(x).__name__)


def aus_tagen(tage, einheit, warmwasser=True):
    """Gemessene Tagesmengen -> Ergebnis: [(menge des Tages, Tagesmittel aussen in Grad C), ...]. Gleiche Form wie der Waermeplan: Bedarf = Verlust x 24 h x
    (20 C - aussen) an Tagen unter der Heizgrenze. Das Warmwasser ist der Median der Sommertage, ohne genug davon der uebliche Anteil. Die Tage
    kommen in ihrer Reihenfolge. Im Zweifel ein Fehler, nie ein stiller Wert; eine zweite Heizung, die gleichmaessig mitheizt, sieht der Zaehler nicht: das Ergebnis ist ein Vorschlag."""
    try:
        f = EINHEITEN[einheit][2] or COP
        T = [(m * f, t) for m, t in ((zahl(m), zahl(t)) for m, t in tage) if m is not None and t is not None and m >= 0]
        still = [q == 0 and t < HEIZGRENZE_C for q, t in T]   # 0 an einem kalten Tag: der Zaehler schwieg, der Tag danach traegt die Menge mit
        kalte = sum(1 for _q, t in T if t < HEIZGRENZE_C)
        if sum(still) > STILL_MAX * kalte:
            return _raus(fehler='Der Z\u00e4hler meldet nicht jeden Tag (%d von %d kalten Tagen ohne Verbrauch).' % (sum(still), kalte))
        T = [x for i, x in enumerate(T) if not still[i] and not (i and still[i - 1])]
        heiz = [(q, NORMAL_C - t) for q, t in T if t < HEIZGRENZE_C]
        warm = sorted(q for q, t in T if t >= SOMMER_C)
        grad = sum(d for _q, d in heiz)
        if len(heiz) < TAGE_MIN or grad / len(heiz) < KALT_MIN_K:
            return _raus(fehler='Zu wenig gemessene Heiztage (%d, n\u00f6tig %d).' % (len(heiz), TAGE_MIN))
        q = sum(q for q, _d in heiz)
        mq, md = q / len(heiz), grad / len(heiz)
        sq, sd, sqd = sum((x - mq) ** 2 for x, _d in heiz), sum((d - md) ** 2 for _q, d in heiz), sum((x - mq) * (d - md) for x, d in heiz)
        if sd <= 0 or sq <= 1e-9 * len(heiz) or sqd / math.sqrt(sq * sd) < FOLGT_MIN:
            return _raus(fehler='Der Verbrauch folgt der K\u00e4lte nicht, dieser Z\u00e4hler misst wohl keine Heizung.')
        ww = (warm[(len(warm) - 1) // 2] + warm[len(warm) // 2]) / 2.0 if len(warm) >= SOMMER_TAGE else mq * WARMWASSER   # Median: ein Sprung zaehlt nicht
        rein = mq - (ww if warmwasser else 0.0)
        if rein <= 0:
            return _raus(fehler='Dieser Z\u00e4hler misst fast nur Warmwasser.')
        steil = sqd / sd / (rein / md)
        if not STEIL[0] <= steil <= STEIL[1]:
            return _raus(fehler='Der Verbrauch passt nicht zu einer Heizung, die das Haus allein w\u00e4rmt.')
        je = sorted(x / d for x, d in heiz)
        if abs(je[len(je) // 2] / (q / grad) - 1.0) > SCHWER_MAX:
            return _raus(fehler='Einzelne Tage tragen zu viel vom Verbrauch, der Z\u00e4hler hatte wohl L\u00fccken.')
        q = rein * len(heiz)
        r = _fertig(q / (24.0 * grad) * GRADSTUNDEN, 'Gemessen an %d Heiztagen' % len(heiz), False)
        return r
    except Exception as x:
        return _raus(fehler='Nicht lesbar (%s).' % type(x).__name__)


def selbsttest():
    ok, fehl = [0], []

    def ck(b, t):
        if b:
            ok[0] += 1
        else:
            fehl.append(t); print('  [FEHL] %s' % t)
    V = aus_verbrauch
    r = V([(2000, 'oel_l')], True)
    ck(r['kwh'] == 15300 and r['fehler'] is None and r['rueckfrage'] is None and r['text'].startswith('2.000 Liter Heiz\u00f6l: rund 15.300 kWh') and 'rund 87 kWh' in r['text'], '2000 l Oel %s' % r)
    ck(V([(2000, 'oel_l')], False)['kwh'] == 18000 and 'abgezogen' not in V([(2000, 'oel_l')], False)['text'], 'ohne Warmwasser kein Abzug')
    for m, e, k in ((1800, 'gas_m3', 16200), (20000, 'gas_kwh', 16200), (3000, 'fluessiggas_l', 17600), (4000, 'pellets_kg', 15700), (10, 'hartholz_rm', 15200),
                    (10, 'weichholz_rm', 11200), (15000, 'fernwaerme_kwh', 15000), (5000, 'wp_strom_kwh', 17000)):
        ck(V([(m, e)], False)['kwh'] == k, '%s %s -> %s %s' % (m, e, k, V([(m, e)], False)))
    ck(V([(5000, 'wp_strom_kwh')], False, 4.3)['kwh'] == 21500 and 'Leistungszahl' in V([(5000, 'wp_strom_kwh')], False, 40)['fehler'], 'Leistungszahl der Angabe, unsinnige wird gesagt')
    r = V([(1000, 'gas_m3'), ('5', 'hartholz_rm'), ('', 'oel_l'), (None, 'gas_m3')], False)
    ck(r['kwh'] == 16600 and r['text'].startswith('1.000 m\u00b3 Gas und 5 Raummeter Hartholz: '), 'zwei Brennstoffe, leere Zeilen zaehlen nicht %s' % r)
    ck(V([(500, 'gas_m3'), (500, 'oel_l'), (2, 'hartholz_rm')], False)['text'].startswith('500 m\u00b3 Gas, 500 Liter Heiz\u00f6l und 2 Raummeter Hartholz: '), 'drei Brennstoffe')
    r = V([(20000, 'gas_m3')], True)
    ck(r['kwh'] == 153000 and 'sehr viel' in r['rueckfrage'] and 'Sind es vielleicht 20.000 kWh Gas?' in r['rueckfrage'], 'm3 statt kWh %s' % r)
    r = V([(1900, 'gas_kwh')], True)
    ck('sehr wenig' in r['rueckfrage'] and 'Sind es vielleicht 1.900 m\u00b3 Gas?' in r['rueckfrage'], 'kWh statt m3 %s' % r)
    r = V([(150000, 'gas_m3')], True)
    ck(r['kwh'] is None and 'kann nicht stimmen' in r['fehler'] and 'vielleicht' not in r['fehler'], 'unmoeglich, und die andere Einheit passt auch nicht %s' % r)
    ck('vielleicht' not in V([(200, 'oel_l')], True)['rueckfrage'], 'ohne passende andere Einheit kein Vorschlag')
    for t, w in (([], 'Verbrauch'), ([('', 'gas_m3')], 'Verbrauch'), ([(0, 'gas_m3')], 'gr\u00f6\u00dfer'), ([(-5, 'gas_m3')], 'gr\u00f6\u00dfer'), ([('viel', 'gas_m3')], 'Zahl'), ([(True, 'oel_l')], 'Zahl'),
                 ([(5, 'kohle')], 'Einheit'), ([(5, None)], 'Einheit'), ([(float('nan'), 'oel_l')], 'Zahl'), (7, 'lesbar'), (None, 'Verbrauch')):
        ck(V(t, True)['kwh'] is None and w in V(t, True)['fehler'], 'Fehlersatz %s %s' % (t, V(t, True)))
    for s, z in (('1.500', 1500.0), ('2.000,5', 2000.5), ('14,5', 14.5), ('14.5', 14.5), ('1 500', 1500.0), ('1.234.567', 1234567.0), ('0.125', 0.125), ('1,2,3', None), ('1,5.0', None), ('', None), ('1e999', None), (7, 7.0), ('20,000', None), ('2,000', None), ('0,125', 0.125), ('1.50,5', None), ('1.2.000,5', None), ('1.234,567', 1234.567), ('1.500,-', 1500.0), ('20.000 kWh', None)):
        ck(zahl(s) == z, 'zahl %r -> %s' % (s, zahl(s)))
    ck('4 kg Pellets ist sehr wenig' in V([(1500, 'gas_m3'), (4, 'pellets_kg')], True)['rueckfrage'] and V([(1500, 'gas_m3'), (1, 'hartholz_rm')], True)['rueckfrage'] is None, 'vertippte Zeile unter mehreren')
    r = V([(1800, 'gas_kwh'), (5, 'hartholz_rm')], False)
    ck(r['kwh'] == 9100 and r['rueckfrage'] == '1.800 kWh Gas oder doch 1.800 m\u00b3 Gas? Stimmen Zahl und Einheit?' and V([(12000, 'gas_kwh'), (5, 'hartholz_rm')], False)['rueckfrage'] is None, 'Gas neben Holz: Einheit verwechselt %s' % r)
    ck([wort(x) for x in (1500, 14.5, 1234.5, 0.04)] == ['1.500', '14,5', '1.234,5', '0'], 'wort')
    ck([aus_flaeche(150, j, True)['kwh'] for j in (1960, 1994, 1995, 2005, 2020)] == [13800, 13800, 10700, 8600, 5700], 'Baujahre %s' % [aus_flaeche(150, j, True)['kwh'] for j in (1960, 1994, 1995, 2005, 2020)])
    ck(aus_flaeche('150', '1960', False)['kwh'] == 13800 and aus_flaeche('150', '1960', False)['text'].startswith('Gesch\u00e4tzt aus 150 m\u00b2, Baujahr 1960'), 'Flaeche: Warmwasser steckt immer darin')
    ck(aus_flaeche(90, 2015, True)['kwh'] == 3400 and aus_flaeche(90, 2015, True)['rueckfrage'] is None and aus_flaeche(900, 1960, True)['rueckfrage'], 'Flaeche: kleines neues Haus ohne Rueckfrage')
    ck(aus_flaeche(5, 1960, True)['fehler'] and aus_flaeche(150, 60, True)['fehler'] and aus_flaeche(None, None, True)['fehler'], 'Flaeche und Baujahr unsinnig')
    k = 0.2
    T = [(k * 24 * (20 - t) / 9.0 + 1.0, t) for t in (0, 2, 4, -3, 8, 10, 12, 5, 6, 7, 3, 1, -5, 9, 11)]
    ck(aus_tagen(T + [(1.0, 20)] * 10, 'gas_m3')['kwh'] == 16800, 'Gaszaehler: Warmwasser aus den Sommertagen %s' % aus_tagen(T + [(1.0, 20)] * 10, 'gas_m3'))
    ck(aus_tagen(T[:10], 'gas_m3')['fehler'].startswith('Zu wenig') and 'folgt' in aus_tagen([(1, t) for _m, t in T] * 2, 'gas_m3')['fehler'] and aus_tagen([(m, 14) for m in range(1, 31)], 'gas_m3')['fehler'] and aus_tagen('x', 'gas_m3')['fehler'], 'Gaszaehler: zu wenig Tage')
    L = [(k * 24 * (20 - t) / 9.0 + 1.0, t) for t in [6 + 7 * math.sin(i / 9.0) + 3 * math.sin(i * 1.7) for i in range(90)]]
    W = [(1.0, 20)] * 30
    ck(aus_tagen(L + W, 'gas_m3')['kwh'] == 16800, 'langer Zaehler %s' % aus_tagen(L + W, 'gas_m3'))
    ck(aus_tagen(L[:40] + [(0, 2), (0, 2), (99, 2)] + L[40:] + W, 'gas_m3')['kwh'] == 16800, 'zwei stille Tage und der Nachholtag zaehlen nicht')
    B = [(0.0 if i % 2 else L[i][0] + L[i - 1][0], L[i][1]) for i in range(1, 90)]
    ck('nicht jeden Tag' in (aus_tagen(B + W, 'gas_m3')['fehler'] or ''), 'Zaehler meldet jeden zweiten Tag')
    ck(aus_tagen(L + W + [(400, 21)], 'gas_m3')['kwh'] == 16800, 'Sprung im Sommer')
    ck(aus_tagen(L[:50] + [(900.0, 0.0)] + L[51:] + W, 'gas_m3')['kwh'] is None, 'Sprung im Winter')
    ck(aus_tagen([(1.0 + (k * 24 * (20 - t) / 9.0 if t < 2 else 0), t) for _m, t in L] + W, 'gas_m3')['kwh'] is None, 'Gas heizt nur bei Frost')
    ck(aus_tagen([(3.0 * (1 + .02 * (6 - t)), t) for _m, t in L], 'gas_m3')['kwh'] is None, 'nur Warmwasser mit Jahresgang')
    ck(aus_tagen(T, 'gas_m3')['kwh'] == round(sum(9 * m for m, _t in T) * .85 / (24 * sum(20 - t for _m, t in T)) * 84000, -2), 'ohne Sommertage der uebliche Anteil')
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
