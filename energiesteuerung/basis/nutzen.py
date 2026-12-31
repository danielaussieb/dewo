#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.nutzen -- NUTZEN_V2 (23.12.2026, RECHERCHE_2026-12-74_ENDZIEL Punkt 3): was der Strom je Tag, Monat und Jahr gekostet hat, und was er ohne Steuerung gekostet haette.

Zwei Beteiligte, wie beim Zeugnis:
  modell.py      schreibt je Viertelstunde des vergangenen Tages ab, was die Zaehler sagen und was der Strom gekostet hat (~/modell/kosten.csv, KOPF_ROH). Deutet nichts.
                 Eine leere Zelle heisst: nicht messbar. 0 heisst: gibt es an diesem Haus nicht, oder es war null.
                 Danach haelt es die gerechneten Tage fest (~/modell/kosten_tage.csv, KOPF_TAG, KOSTEN_JAHR_V1): die Rohwerte bleiben nur TAGE_MAX Tage, die Tage fuer immer.
  dieses Modul   rechnet, jedes Mal neu aus den Rohwerten; nur aeltere Tage kommen aus der Tagesdatei (dauer). Leser: motor/motor.py (GET /api/v1/kosten). Stellt nichts.

GEMESSEN ist, was der Tag gekostet hat: Netzbezug mal Preis der Viertelstunde minus Einspeisung mal Verguetung. Grundgebuehren stehen nicht darin.
GERECHNET ist der Tag ohne Steuerung: dieselbe Sonne, derselbe Verbrauch, dieselben Preise, aber
  Hausakku       er speichert nur, was von der Sonne uebrig ist, und gibt es ab, sobald das Haus Strom braucht. Er laedt nie aus dem Netz und haelt nie etwas zurueck. So laeuft
                 er von Werk aus. Groesse, Verluste und Regelfehler sind die GEMESSENEN dieses Akkus, soweit sie sich messen lassen (kennlinie). Wie tief er geht, sagt die
                 Messung nicht: der Boden der App ist nicht der des Geraets (_boden).
  Waermepumpe    dieselbe Strommenge am selben Tag, gleichmaessig verteilt, als gaebe es keine Zeitschaltung. Ihr Tagesgang von vor der App waere kein besserer Massstab: im
                 Sommer macht sie nur warmes Wasser, im Winter heizt sie, und nach TAGE_MAX kennt ihn niemand mehr.
Beides zaehlt nur an Tagen, an denen die App das Geraet gestellt hat (Spalte stellt); sonst ist der Tag ohne Steuerung der gemessene.
Darf die Anlage nicht oder kaum einspeisen und regelt Sonnenstrom ab, fehlt in den Zaehlern, was ein anderer Akku noch geladen haette: kein Vergleich (_null). Bei einer
Einspeisegrenze fehlt nur der Teil darueber: bei 60 Prozent der Anlage liegt das im Rahmen der Genauigkeit, bei einer viel tieferen nicht immer. Solche Tage wegzulassen waere
schlimmer, dann fehlten genau die sonnigen.
Alles andere (Autos, Haushaltsgeraete, Heizstab, zweiter Akku) bleibt, wie es gemessen wurde: was die App dort spart, zaehlt hier nicht mit.
Der gedachte Akku laeuft von Tag zu Tag durch. Was abends mehr oder weniger im echten Akku ist als im gedachten, steht zum mittleren Preis des Tages in 'ohne': ein Tag, an dem
die App fuer morgen laedt, sieht sonst teuer aus, und der naechste zu billig. In einer Viertelstunde ohne Messung geht der gedachte Akku denselben Weg wie der echte.
Im Zweifel gegen die App: was niemand weiss (Boden des Geraets, Verlust im Wechselrichter), ist so angenommen, dass eher zu wenig als zu viel gespart dasteht.
Geprueft am simulierten Haus (BAU_2026-12-92): laeuft es wirklich ohne Steuerung, kommt fuer den Akku nichts heraus."""
import csv
import datetime as dt
import json
import math
import os
import shutil
import sys
import tempfile
import time

FASSUNG = 'NUTZEN_V2'   # V2 KOSTEN_JAHR_V1: Monate und Jahr
RECHNUNG = 1   # hochzaehlen, wenn rechnen() anders rechnet: dann rechnet dauer() neu, wovon es noch Rohwerte gibt
ROH_REL = os.path.join('modell', 'kosten.csv')
TAG_REL = os.path.join('modell', 'kosten_tage.csv')
KAP_REL = os.path.join('modell', 'parameter.json')
GESTELLT_REL = os.path.join('modell', 'gestellt.json')   # basis/gestellt.py: Haushaltsgeraete, Autos und Warmwasser
GESTELLT = True   # GESTELLT_V1: sie zaehlen mit. Rueckweg: sed -i 's/^GESTELLT = True/GESTELLT = False/' basis/nutzen.py (alles rechnet wie vorher)
FLUSS = ('bezug', 'einsp', 'laden', 'entladen', 'wp', 'pv', 'geregelt')   # kWh je Viertelstunde
KOPF_ROH = ['viertel', 'preis_ct', 'verg_ct'] + list(FLUSS) + ['soc', 'verg_ang', 'stellt']   # viertel: Beginn, Ortszeit mit Versatz; soc: Prozent am Ende, leer ohne Hausakku;
#   geregelt: was Autos und Heizstab nahmen und ein zweiter Akku nahm oder gab; verg_ang: 1 = die Verguetung ist angenommen, der Standort nennt keine
TEILE = ('akku', 'wp', 'geraete', 'auto', 'wasser')   # EUR je Tag: was die Steuerung dort gebracht hat
STELLT = {'hausakku': 'A', 'waermepumpe': 'W'}   # Spalte stellt: was die App an diesem Tag gestellt hat
KOPF_TAG = ['d', 'ist', 'akku', 'wp', 'geraete', 'auto', 'wasser', 'ohne', 'bezug', 'einsp', 'wp_kwh', 'wp_tags', 'um', 'unsicher', 'rest', 'stellt', 'rechnung']   # ein Tag aus rechnen(); leer: None
TAGE_MAX = 120        # so viele Tage bleiben in der Datei
FEST_TAGE = 40        # so alt steht ein gerechneter Tag fest. Laenger als ZEITRAUM: was die Seite zuletzt gezeigt hat, bleibt. Viel kuerzer als TAGE_MAX: am aeltesten Tag der
#                       Rohwerte faengt der gedachte Akku neu an, und die Kennlinie ist die von heute
MONATE = 12           # Monate der Seite, der laufende mitgezaehlt
OFFEN_MAX = 3         # so viele Tage eines Monats duerfen gestellt, aber nicht vergleichbar sein, damit der ganze Monat einen Vergleich bekommt
NACH_TAGE = 14        # so lange nach dem letzten Lauf oder der letzten Preisgrenze gilt ein Tag noch als einer, an dem die App die Geraete oder Autos stellt
LUECKE = 4            # so viele Viertelstunden eines Tages duerfen ungemessen sein; sie fehlen dann auf beiden Seiten
ZEITRAUM = 30         # Tage der Seite
TAGE_MIN = 7          # vorher keine Summe im Vergleich: einzelne Tage treffen die gerechnete Waermepumpe auf Zehntel Euro, erst im Mittel stimmt sie (BAU_2026-12-92)
MESS_TAGE = 3         # so viele Tage in Folge nicht messbar: es liegt nicht an einem einzelnen Tag
HUB_PCT = 20.0        # so weit muss sich der Ladestand an einem Tag bewegen, damit der Tag die Groesse des Hausakkus zeigt; weniger sagt zu wenig, wo er grob gemeldet wird
HUB_N = 3             # so viele Tage braucht es, bis die eigene Kennlinie gilt
HUB_LETZTE = 20       # und nur die letzten so vielen zaehlen: ein Akku wird erweitert
KAP_AB = 0.65         # kleiner als so viel der angegebenen Groesse: der Ladestand gehoert nur zu einem von mehreren Akkus, dann gilt die Angabe
FAHRT_PCT = 200.0     # so viele Prozentpunkte muss er geladen haben, bis auch seine Verluste gemessen sind (was hineinging gegen das, was herauskam)
FOLGT_MAX = 0.05      # hoechster Regelfehler je Viertelstunde in kWh; mehr heisst: der Akku folgt gerade nicht (Netzladen, Leistungsgrenze, gehalten)
BODEN_PCT = 5.0       # ohne Angabe: so weit leert sich ein Hausakku von Werk aus (die meisten 5 bis 10); der tiefere Wert spricht gegen die App
WR = 0.96             # ein Akku am Hybrid-Wechselrichter wird am Gleichstrom gemessen: so viel kommt von einer kWh am anderen Ende an. Ein Akku am Wechselstrom haette 1.0 (UNSICHER)
TAGS = (6, 22)        # Gegenannahme zur gleichmaessigen Waermepumpe: sie laeuft nur in diesen Stunden
SPRUNG_PCT = 15.0     # springt der Ladestand so weit und ist binnen SPRUNG_N Viertelstunden wieder da, war es keine Fahrt, sondern ein Aussetzer
SPRUNG_N = 4
NULL_KWH = 0.03       # so gut wie nichts in einer Viertelstunde; manche Anlage regelt auf 100 W Bezug
SPEIST_KWH = 0.5      # so viel an einem Tag, an zwei Tagen: das Haus speist ein. Weniger rutscht auch einer Anlage durch, die nicht einspeisen soll
ABR_VIERTEL = 6       # so viele Viertelstunden am Tag, in denen das Haus tags bei Sonne weder kauft noch einspeist und der Akku voll ist: die Anlage regelt ab
DECKEL_KWH = 0.4      # ueberschreitet die Einspeisung das nie (1,6 kW je Viertelstunde) und steht sie an zwei Tagen DECKEL_VIERTEL Viertelstunden lang an ihrem Hoechstwert:
DECKEL_VIERTEL = 12   # die Anlage darf kaum einspeisen, der Vergleich waere geschoent. Bei klarem Himmel steht eine Anlage hoechstens 9 so nah am Hoechstwert
OHNE_STROM_PCT = 5.0  # SPRUNG_V1: so viele Prozentpunkte in einer Viertelstunde ohne den Strom dazu sind keine Verluste mehr
KW_MIN = 3.0          # ohne Angabe: so viel schafft ein Hausakku mindestens
# So weit kann die Rechnung danebenliegen (BAU_2026-12-92, acht simulierte Haeuser, die wirklich ohne Steuerung liefen, und die Haeuser des Zweitpruefers). Streuung je Tag, die
# sich im Mittel aufhebt: wp_kwh in EUR je kWh der Waermepumpe, akku_tag in EUR. Was sich nicht aufhebt: akku_fest in EUR je Tag (Verluste, die die Angabe nicht nennt), wr: so weit
# kann WR danebenliegen, wp_fest in EUR je kWh und wp_tag in EUR je Tag (niemand weiss, wann die Waermepumpe ohne App liefe); mehr, wenn schon
# eine Nachtabsenkung (TAGS) mehr ausmacht.
UNSICHER = {'wp_kwh': 0.02, 'akku_tag': 0.08, 'akku_fest': 0.023, 'wr': 0.05, 'wp_fest': 0.03, 'wp_tag': 0.05, 'geraete': 0.05, 'auto': 0.05, 'wasser': 0.10}   # wasser: gemessen an 576 gewuerfelten Boilern (Fuehler bis 5 K daneben, Schaltabstand 5 bis 15 K), neun von zehn liegen darin


def _z(v):
    if isinstance(v, str):
        try:
            v = float(v)
        except ValueError:
            return None
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None


def _mitte(L, sonst=0.0):
    L = sorted(L)
    return sonst if not L else L[len(L) // 2] if len(L) % 2 else (L[len(L) // 2 - 1] + L[len(L) // 2]) / 2.0


def roh_lesen(pf):
    """kosten.csv -> [Zeile mit viertel]; fehlt sie oder ist sie nicht zu lesen: [], der naechste Lauf legt sie neu an."""
    try:
        with open(pf, encoding='utf-8', errors='replace', newline='') as f:
            return [z for z in csv.DictReader(f) if z.get('viertel')]
    except (OSError, csv.Error):
        return []


def ordnen(roh):
    """-> {JJJJ-MM-TT: [Zeile mit Zahlen oder None]}, je Viertelstunde eine, nach der Zeit; Unlesbares faellt weg. Wirft nie."""
    je = {}
    for z in roh:
        s = str(z.get('viertel') or '')
        try:
            u = dt.datetime.fromisoformat(s).timestamp()
        except ValueError:
            continue
        je.setdefault(s[:10], {})[u] = dict({k: _z(z.get(k)) for k in KOPF_ROH[1:-1]}, viertel=s, stellt=str(z.get('stellt') or ''))
    T = {d: [je[d][u] for u in sorted(je[d])] for d in sorted(je)}
    Z, v = [z for d in T for z in T[d] if z['soc'] is not None], None   # Aussetzer des Ladestands (60, 0, 60) sind keine Messung
    for i, z in enumerate(Z):
        if v is not None and abs(z['soc'] - v) > SPRUNG_PCT and any(abs(y['soc'] - v) <= SPRUNG_PCT / 3 for y in Z[i + 1:i + 1 + SPRUNG_N]):
            z['soc'] = None
        else:
            v = z['soc']
    return T


def tage_lesen(pf):
    """kosten_tage.csv -> {Tag: Zeile wie aus rechnen(), dazu 'rechnung'}; ohne Datei {}. Eine kaputte Zeile faellt weg. Ist es keine solche Datei: ValueError. OSError geht durch:
    wer sie gerade nicht lesen kann, darf sie nicht neu schreiben."""
    out = {}
    try:
        with open(pf, encoding='utf-8', errors='replace', newline='') as f:
            R = csv.DictReader(f, quoting=csv.QUOTE_NONE)   # ein verirrtes Anfuehrungszeichen kostet eine Zeile, nicht den Rest
            if not {'d', 'ist'} <= set(R.fieldnames or ()):
                raise ValueError('keine Tagesdatei')
            for z in R:
                x = {k: _z(z.get(k)) for k in KOPF_TAG[1:-2]}
                try:
                    d = dt.date.fromisoformat(z['d']).isoformat()
                except (TypeError, ValueError):
                    continue
                if None not in (x['ist'], x['bezug'], x['einsp'], x['wp_kwh'], x['wp_tags'], x['um']):
                    out[d] = dict(x, d=d, stellt=str(z.get('stellt') or ''), rechnung=str(z.get('rechnung') or ''))
    except FileNotFoundError:
        return {}
    except csv.Error as e:
        raise ValueError(str(e))
    return out


def dauer(alt, L, heute):
    """Die Tage, die bleiben: alt aus tage_lesen(), L die eben gerechneten -> {Tag: Zeile}, nach der Zeit. Rein. Der neu gerechnete Tag gilt, solange er nicht feststeht
    (FEST_TAGE), wenn seither anders gerechnet wird (RECHNUNG), oder wenn sein Vergleich erst jetzt geht."""
    D, ab = dict(alt), (heute - dt.timedelta(days=FEST_TAGE)).isoformat()
    for x in L:
        v = D.get(x['d'])
        if v is None or x['d'] >= ab or v['rechnung'] != str(RECHNUNG) or (v['ohne'] is None and x['ohne'] is not None):
            D[x['d']] = dict({k: x[k] for k in KOPF_TAG[:-1]}, rechnung=str(RECHNUNG))
    return {d: D[d] for d in sorted(D)}


def tage_schreiben(pf, D):
    with open(pf + '.tmp', 'w', newline='') as f:
        w = csv.DictWriter(f, KOPF_TAG); w.writeheader()
        for x in D.values():
            w.writerow({k: '' if x.get(k) is None else round(x[k], 5) if isinstance(x[k], float) else x[k] for k in KOPF_TAG})
        f.flush(); os.fsync(f.fileno())   # erst auf der Platte, dann tauschen: diese Datei ersetzt niemand
    os.replace(pf + '.tmp', pf)


def angaben(kennwert, heim):
    """Was der Standort ueber den Hausakku sagt, fuer kennlinie(). kennwert(Platz, Name) -> Zahl oder None (basis.anlage), heim: siehe kap_lesen. Wirft nie."""
    def kw(name):
        try:
            return kennwert('hausakku', name)
        except Exception:   # noqa: BLE001 -- eine kaputte Angabe zaehlt wie keine
            return None
    eta = kw('wirkungsgrad_pct')
    return {'kap_kwh': kw('kap_kwh') or kap_lesen(heim), 'eta': eta and eta / 100.0, 'lade_kw': kw('lade_kw'), 'entlade_kw': kw('entlade_kw'), 'min_pct': kw('floor_pct'), 'max_pct': kw('ladegrenze_pct')}


def kap_lesen(heim):
    """nutzbare Groesse des Hausakkus in kWh, mit der der Lernkern rechnet (modell/parameter.json: Angabe des Standorts, sonst sein Regler), oder None. Wirft nie."""
    try:
        with open(os.path.join(heim, KAP_REL), encoding='utf-8') as f:
            k = _z(json.load(f)['parameter']['entlade_faktor']['kap_kwh'])
        return k if k and k > 0.0 else None
    except (OSError, ValueError, LookupError, TypeError):
        return None


def heil(z):
    """ist bekannt, was diese Viertelstunde gekostet hat?"""
    return None not in (z['preis_ct'], z['verg_ct'], z['bezug'], z['einsp'])


def zaehlt(Z):
    """ein ganzer Tag (Zeitumstellung: 92 oder 100 Viertelstunden) mit hoechstens LUECKE Loechern"""
    return len(Z) >= 92 and sum(1 for z in Z if not heil(z)) <= LUECKE


def _da(Z, *felder):
    """sind diese Fluesse an dem Tag gemessen, bis auf hoechstens LUECKE Viertelstunden?"""
    return sum(1 for z in Z if any(z[k] is None for k in felder)) <= LUECKE


def _hat_akku(z):
    return None not in (z['laden'], z['entladen'])


def _boden(T, angabe):
    """Wie tief der Hausakku ohne die App ginge, in Prozent: die Untergrenze, die der Standort angibt, sonst BODEN_PCT. War er schon einmal tiefer, gilt das. Wo er stehen blieb,
    sagt nichts: das kann die App gewesen sein."""
    S = sorted(z['soc'] for d in T for z in T[d] if z['soc'] is not None)
    return min([BODEN_PCT if angabe is None else angabe] + S[int(0.01 * len(S)):][:1])


def _voll(T, angabe):
    """AKKU_LADEGRENZE_V1: so voll wird der Hausakku ohne die App, in Prozent: die Ladegrenze, die der Standort angibt, sonst 100. War er schon oft hoeher, gilt das (wie _boden)."""
    S = sorted(z['soc'] for d in T for z in T[d] if z['soc'] is not None)
    return 100.0 if angabe is None else min(100.0, max([angabe] + S[-1 - int(0.01 * len(S)):][:1]))


def _platz(z):
    """Viertelstunde des Tages, Ortszeit: 0..95"""
    return int(z['viertel'][11:13]) * 4 + int(z['viertel'][14:16]) // 15


def _null(T):
    """Darf die Anlage nicht oder kaum einspeisen, und regelt sie deshalb ab? Kaum: DECKEL_KWH. Nicht: das Haus speist nie ein, und an zwei Tagen kauft es laengere Zeit nichts,
    obwohl die Sonne liefert, der Akku voll ist und weder Auto noch Heizstab noch ein zweiter Akku das Netz bei null halten"""
    P = [z['pv'] for Z in T.values() for z in Z if z['pv'] is not None]
    if P and max(P) <= DECKEL_KWH:   # eine kleine Anlage (Balkonkraftwerk): nicht die Grenze am Netz, ihr Wechselrichter gibt nicht mehr her
        return False
    if sum(1 for Z in T.values() if sum(z['einsp'] or 0.0 for z in Z) >= SPEIST_KWH) >= 2:
        E = {d: [z['einsp'] for z in Z if z['einsp'] and 32 <= _platz(z) < 68 and (z['entladen'] or 0.0) < NULL_KWH] for d, Z in T.items()}   # aus der Sonne, nicht aus dem Akku
        e = (sorted((x for L in E.values() for x in L), reverse=True) + [0.0] * DECKEL_VIERTEL)[DECKEL_VIERTEL - 1]   # einzelne Ausreisser hat jede Regelung
        return 0.0 < e <= DECKEL_KWH and sum(1 for L in E.values() if sum(1 for x in L if x >= 0.97 * e) >= DECKEL_VIERTEL) >= 2
    hoch = max([z['soc'] for Z in T.values() for z in Z if z['soc'] is not None] or [0.0])
    ab = lambda z: heil(z) and max(z['bezug'], z['einsp'], *(z[k] or 0.0 for k in ('laden', 'entladen', 'geregelt'))) < NULL_KWH and (z['soc'] is None or z['soc'] >= hoch - 3.0) \
        and 32 <= _platz(z) < 68 and (z['pv'] is None or z['pv'] >= 0.005)
    return sum(1 for Z in T.values() if sum(1 for z in Z if ab(z)) >= ABR_VIERTEL) >= 2


def _huebe(T):
    """Der Hausakku aus seinen Zaehlern -> ([(Hub des Ladestands, [(kWh hinein, kWh heraus) je Viertelstunde])] der letzten HUB_LETZTE lueckenlosen Tage ab HUB_PCT, (Aenderung des Ladestands, kWh hinein,
    kWh heraus) ueber alle Zeit ohne Luecke)."""
    H, ges, v, ab = [], [0.0, 0.0, 0.0], None, None   # v: letzter Ladestand, ab: der am Anfang dieses Stuecks
    for d in T:
        S, F = [] if v is None else [v], []
        for z in T[d]:
            if None in (z['laden'], z['entladen']):
                ges[0] += v - ab if None not in (v, ab) else 0.0
                S, F, v, ab = [], None, None, None
                continue
            if ab is not None:
                ges[1] += z['laden']; ges[2] += z['entladen']
            if F is not None:
                F.append((z['laden'], z['entladen']))
            if z['soc'] is not None:
                S.append(z['soc']); v = z['soc']; ab = v if ab is None else ab
        if F and S and max(S) - min(S) >= HUB_PCT:
            H.append((max(S) - min(S), F))
    ges[0] += v - ab if None not in (v, ab) else 0.0
    return H[-HUB_LETZTE:], ges


def _spanne(F, eta):
    """groesste Spanne des Inhalts an einem Tag, in kWh am Zaehler beim Laden. Verglichen wird Spanne mit Spanne: ein Ladestand, der nachlaeuft, verschiebt sie nur."""
    c = tief = hoch = 0.0
    for l, e in F:
        c += l - e / eta
        tief, hoch = min(tief, c), max(hoch, c)
    return hoch - tief


def kennlinie(T, akku=None):
    """Der Hausakku, wie die Zaehler ihn zeigen -> {rein, raus (kWh am Zaehler je Prozentpunkt beim Laden und Entladen), min_pct, lade, entlade (kWh je Viertelstunde),
    folgt (Regelfehler: Bezug und Einspeisung, waehrend er das Haus versorgt bzw. laedt), gemessen} oder None ohne Hausakku. akku: Angaben des Standorts
    {kap_kwh, eta, lade_kw, entlade_kw, min_pct, max_pct (AKKU_LADEGRENZE_V1)}, alle duerfen fehlen. Sie gelten, solange die Messung nicht reicht; min_pct siehe _boden."""
    A = {k: _z((akku or {}).get(k)) for k in ('kap_kwh', 'eta', 'lade_kw', 'entlade_kw', 'min_pct', 'max_pct')}
    lv, ev = [], []
    for d in T:
        for z in T[d]:
            if heil(z) and None not in (z['soc'], z['laden'], z['entladen']):
                if z['entladen'] >= 0.05 and z['laden'] < 0.01:
                    ev.append((z['bezug'], z['einsp'], z['entladen']))
                elif z['laden'] >= 0.05 and z['entladen'] < 0.01 and z['soc'] < 97.0:
                    lv.append((z['bezug'], z['einsp'], z['laden']))
    H, (ds, l, e) = _huebe(T)
    eta0 = eta = A['eta'] if A['eta'] and 0.5 < A['eta'] <= 1.0 else 0.9
    r = None
    if len(H) >= HUB_N:
        for _ in range(4):   # Groesse aus den Tagesspannen, Verluste aus dem, was in der ganzen Zeit hinein- und herausging
            r = _mitte([_spanne(F, eta) / x for x, F in H])
            if r > 0.0 and l >= FAHRT_PCT * r and l > ds * r and 0.65 < e / (l - ds * r) <= 1.02:
                eta = min(1.0, e / (l - ds * r))
    gemessen = bool(r and r > 0.0) and not r < KAP_AB * (A['kap_kwh'] or 0.0) / 100.0
    if not gemessen:   # die Messung reicht nicht: die Angabe
        if not (A['kap_kwh'] and A['kap_kwh'] > 0.0 and any(z['soc'] is not None for d in T for z in T[d])):
            return None
        r, eta = A['kap_kwh'] / 100.0, eta0
    hoechst = lambda L, kw: max([x[2] for x in L] + [(kw if kw else KW_MIN) / 4.0])
    folgt = lambda L: tuple(_mitte([x[i] for x in L if max(x[0], x[1]) <= FOLGT_MAX]) for i in (0, 1))   # nur, waehrend er wirklich folgt
    return {'rein': r, 'raus': r * eta, 'min_pct': _boden(T, A['min_pct']), 'max_pct': _voll(T, A['max_pct']), 'lade': hoechst(lv, A['lade_kw']), 'entlade': hoechst(ev, A['entlade_kw']),
            'folgt': (folgt(ev), folgt(lv)), 'gemessen': gemessen}


def ohne_akku(z, K):
    """Was das Haus in dieser Viertelstunde ohne Akku ueber die Sonne hinaus gebraucht haette, in kWh am Netzzaehler. Rein. Aus dem Netz geladen: der Wechselrichter zieht mehr, als im
    Akku ankommt. Aus der Sonne geladen: eingespeist waere weniger angekommen."""
    n = z['bezug'] - z['einsp']
    if K:
        netz = min(z['laden'], z['bezug'])
        n += z['entladen'] * WR - netz / WR - (z['laden'] - netz) * WR
    return n


def _selbst(n, s, K):
    """ein Hausakku, wie er von Werk aus laeuft. n: was das Haus in der Viertelstunde ohne ihn ueber die Sonne hinaus braucht (kWh am Netzzaehler), s: Ladestand -> (Bezug, Einspeisung, kWh in den Akku,
    negativ: heraus). Folgt er, bleibt am Zaehler sein Regelfehler; an der Leistungsgrenze, voll oder leer bleibt der ganze Rest"""
    if not K:
        return max(0.0, n), max(0.0, -n), 0.0
    f = K['folgt'][1 if n < 0 else 0]
    l = (f[0] - f[1] - n) / WR
    kann = min(K['lade'], max(0.0, K.get('max_pct', 100.0) - s) * K['rein']) if n < 0 else min(K['entlade'], max(0.0, s - K['min_pct']) * K['raus'])
    if abs(n) > 0.05 and l * n < 0 and abs(l) <= kann:
        return f[0], f[1], l
    l = -math.copysign(min(abs(n) / WR, kann), n)
    return max(0.0, n + l * WR), max(0.0, -n - l * WR), l


def lagern(L, x, ct):
    """Was in Warmwasser, Auto oder ein Haushaltsgeraet vorgezogen wird, ist noch nichts Gespartes und nichts Verlorenes: es steht zu dem Preis darin, den es gekostet hat, und erst was es spaeter ersetzt, zaehlt.
    L: [kWh, EUR] bisher (negativ: es fehlt noch), x: kWh jetzt, ct: was das Vorgezogene gerade kostet (oder das Weggelassene spart) -> [x, EUR]"""
    kwh, eur = L
    if kwh * x < 0.0:
        kwh = eur = 0.0
    return [x, eur + (x - kwh) * max(0.0, ct) / 100.0 if abs(x) > abs(kwh) else eur * x / kwh if kwh else 0.0]


def _luecke(s, d, K, ct, p):
    """LUECKE_V1: in einer Messluecke fiel der echte Akku um -d Prozentpunkte, der gedachte (Ladestand s) hat nicht so viel darin -> EUR, die der Rest aus dem Netz gekostet haette. ct: Preis der
    Viertelstunde oder None, p: mittlerer Preis des Tages in EUR. Was er mehr darin hat, zaehlt nicht: das ginge nur zugunsten der App."""
    fehlt = min(s, K['min_pct']) - (s + d)
    return max(0.0, fehlt) * K['raus'] * WR * (p if ct is None else ct / 100.0)


def _sprung(z, d, K):
    """SPRUNG_V1: d: so viele Prozentpunkte bewegte sich der Ladestand des echten Akkus, ohne dass die gemessenen Fluesse der Viertelstunde z es erklaeren. Ist das ein Sprung (der Akku hat seinen Ladestand
    neu bestimmt, oft wenn er voll wird, oder seine Messwerte standen still und kommen jetzt nach), und nicht das, was Verluste und eine ungenaue Groesse ausmachen?"""
    return abs(d) > max(OHNE_STROM_PCT, 0.5 * max(z['laden'] / K['rein'], z['entladen'] / K['raus']))


def _tag(Z, G, K, s, v, loch, W, weg=None, mehr=(), p=0.0):
    """Ein Tag ohne Steuerung aus seinen messbaren Viertelstunden G (Menge der Stellen in Z) -> (EUR, Ladestand am Ende in Prozent, was WR daran ausmacht, endet der Tag in
    einer Luecke). s: sein Ladestand am Anfang, v: der des echten, loch: davor fehlte die Messung. W: {Stelle: kWh der Waermepumpe} statt der
    gemessenen, oder None. K None: kein Hausakku. weg(Stelle, kWh ohne Akku, Ladestand) ->
    (Bezug, Einspeisung, kWh in den Akku, davon aus dem Netz, kWh heraus, Ladestand danach): der Akku nach Auftraegen (basis/mitapp.py) statt wie von Werk aus; None: von Werk aus.
    mehr: [_Mehr] was Haushaltsgeraete und Autos ohne die App anders genommen haetten, p: mittlerer Preis des Tages in EUR, soviel ist Strom im Hausakku wert."""
    eur, um = 0.0, 0.0
    mit = lambda s, d, c: max(min(s, K['min_pct']), min(100.0 if weg is None else max(K.get('max_pct', 100.0), s, c), s + d))   # ungemessen hat sich der echte Akku um d auf c bewegt: der gedachte geht mit, nicht ueber die Ladegrenze
    for i, z in enumerate(Z):
        if i not in G:
            loch = True
            if K and z['soc'] is not None:
                if weg is not None:
                    eur += _luecke(s, z['soc'] - v, K, z['preis_ct'], p)
                s, v = mit(s, z['soc'] - v, z['soc']), z['soc']
            continue
        if K and z['soc'] is not None:
            d = z['soc'] - v - z['laden'] / K['rein'] + z['entladen'] / K['raus']
            if loch and abs(d) > 1.5 if weg is None else d < 0.0 and (loch and d < -1.5 or _sprung(z, d, K)):   # waehrend der Luecke stand auch der Ladestand still und springt jetzt: der gedachte geht mit. Mit weg auch ohne Luecke, nach oben: Tageslauf.mitgehen.
                if weg is not None:   # Ohne weg zaehlt ein Sprung nach oben nicht: das Weglaufen davor geht der gedachte dort auch nicht mit
                    eur += _luecke(s, d, K, z['preis_ct'], p)
                s = mit(s, d, z['soc'])
            v, loch = z['soc'], False
        elif K and weg is not None:   # was er hier gemessen lud und abgab, ist kein Sprung (LUECKE_V1)
            v += z['laden'] / K['rein'] - z['entladen'] / K['raus']
        n = ohne_akku(z, K) + (W[i] - z['wp'] if W else 0.0)
        for m in mehr:   # GESTELLT_V1
            x = m.jetzt(i)
            if x:
                n += x
                a, c = _selbst(n, s, K), _selbst(n - x, s, K)   # was genau dieser Strom jetzt kostet, auch wenn er aus dem Akku kommt
                m.lagern(i, ((a[0] - c[0]) * z['preis_ct'] - (a[1] - c[1]) * z['verg_ct'] + (c[2] - a[2]) * 100.0 * p * WR) / x)
        b, e = max(0.0, n), max(0.0, -n)
        if K and weg is not None:   # MIT_APP_V1
            b, e, l, netz, ab, s = weg(i, n, s)
            um += ((ab + netz) * z['preis_ct'] - (l - netz) * z['verg_ct']) / 100.0
        elif K:
            b, e, l = _selbst(n, s, K)
            s += l / K['rein'] if l > 0 else l / K['raus']
            um -= l * (z['verg_ct'] if l > 0 else z['preis_ct']) / 100.0
        eur += (b * z['preis_ct'] - e * z['verg_ct']) / 100.0
    return eur, s, um, loch


class _Mehr:
    """Haushaltsgeraete oder Autos ohne die App: so viel mehr (negativ: weniger) haetten sie bis dahin schon genommen. W: [kWh seit Anfang, je Viertelstunde des Tages], stand: lagern() vom Vortag,
    frei: {Stelle: kWh}, die darin dazukommen, ohne dass jemand geladen haette (das echte Auto hat unterwegs geladen): ob sie etwas gebracht haben, weiss niemand"""
    def __init__(self, W, stand, frei=None):
        self.W, self.lager, self.eur, self.frei, self.offen = W, list(stand), 0.0, dict(frei or {}), 0.0   # eur: so viel Geld haben sie bewegt, offen: so viel steckte in frei

    def jetzt(self, i):
        for k in sorted(k for k in self.frei if k <= i):   # es geht zu dem Preis hinaus, zu dem es darinsteht
            kwh, eur = self.lager
            teil = max(-1.0, self.frei.pop(k) / kwh) if kwh < -1e-9 else 0.0
            self.lager, self.offen = [kwh * (1.0 + teil), eur * (1.0 + teil)] if teil else [kwh, eur], self.offen + eur * teil
        x = self.W[i] - self.lager[0]   # in einer Luecke davor sammelt es sich
        return x if abs(x) > 1e-9 else 0.0

    def lagern(self, i, ct):
        self.eur += abs(self.jetzt(i) * ct) / 100.0
        self.lager = lagern(self.lager, self.W[i], ct)


class _Wasser(_Mehr):
    """WASSER_GESTELLT_V1: elektrisches Warmwasser ohne die App. e: {'mehr': [kWh, die es in dieser Viertelstunde mehr genommen haette], 'steht': [so viele kWh steckten danach mehr in seinem Wasser], 'vor': dasselbe am
    Anfang des Tages}. Anders als ein Lauf oder ein Auto verliert Wasser Waerme: gebucht wird, was es nahm, im Lager bleibt nur, was noch darin steht. Der Rest ist ausgegeben."""
    def __init__(self, e, stand, p):
        kwh, eur, offen = stand
        neu = [kwh, eur]
        if e and abs(e['vor'] - kwh) > 1e-6:   # hier faengt eine neue Reihe an: was davor war, ist weder gewonnen noch verloren
            neu = [e['vor'], eur * e['vor'] / kwh if e['vor'] * kwh > 0.0 and abs(e['vor']) < abs(kwh) else e['vor'] * p]
        super().__init__([], neu)
        self.offen, self.e, self.bis, self.rest = neu[1] - eur, e, -1, offen   # bis: bis dahin steckt die Messung in rest oder im Lager

    def jetzt(self, i):
        if self.e and i > self.bis:   # in einer Luecke davor sammelt es sich
            self.rest, self.bis = self.rest + sum(self.e['mehr'][self.bis + 1:i + 1]), i
        if abs(self.rest) > 1e-9:
            return self.rest
        self._setzen(0.0)
        return 0.0

    def _setzen(self, ct):
        if self.e and self.bis >= 0:
            self.lager = lagern(self.lager, self.e['steht'][self.bis], ct)

    def lagern(self, i, ct):
        self.eur += abs(self.rest * ct) / 100.0
        self.lager, self.rest = lagern(self.lager, self.lager[0] + self.rest, ct), 0.0
        self._setzen(ct)

    def stand(self):
        return self.lager + [self.rest]


def gestellt_heil(A):
    """hat gestellt.json durchweg die Form, mit der alle rechnen? Sonst zaehlt nichts davon, und der naechste Lauf rechnet sie neu"""
    zahl, text = lambda v: isinstance(v, (int, float)) and _z(v) is not None, lambda x, *k: all(isinstance(x.get(a), str) for a in k)
    try:
        for d in list(A['auto']) + list(A['auto_frei']) + A['auto_an'] + [d for x in A['laeufe'] for d in x.get('teile') or {}] + list(A['seit'].values()):
            dt.date.fromisoformat(d)
        for x in A['laeufe']:
            if 'teile' in x and [dt.datetime.fromisoformat(x[k]).tzinfo for k in ('start', 'um', 'seit')].count(None):
                return False
        for d, e in (A.get('wasser') or {}).items():
            dt.date.fromisoformat(d)
            if not (e['mehr'] and len(e['mehr']) == len(e['steht']) and all(zahl(v) for v in e['mehr'] + e['steht'] + [e['vor']])):
                return False
        if not all(len(x) == 4 and isinstance(x[0], str) and zahl(x[1]) and zahl(x[2]) and isinstance(x[3], str) for x in A.get('wasser_regel') or []):
            return False
        return A['fassung'] == 'GESTELLT_V1' and all(isinstance(W, list) and W and all(zahl(v) for v in W) for W in A['auto'].values()) and all(int(i) >= 0 and zahl(v) for F in A['auto_frei'].values() for i, v in F.items()) \
            and all(text(x, 'ding', 'name', 'start', 'um') and isinstance(x['starts'], list) and all(isinstance(s, str) for s in x['starts']) and ('teile' in x or text(x, 'grund')) for x in A['laeufe']) \
            and all(int(i) >= 0 and zahl(v) for x in A['laeufe'] for t in (x.get('teile') or {}).values() for i, v in t.items()) \
            and all(isinstance(n, str) for n in A['zaehlt'] + (A.get('wasser_zaehlt') or []) + (A.get('wasser_wartet') or []) + list((A.get('wasser_je') or {}).values())) and all(isinstance(n, list) and len(n) == 2 and all(isinstance(y, str) for y in n) for n in A['nicht'])
    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def gestellt_lesen(pf):
    """modell/gestellt.json (basis/gestellt.py) oder {}. Wirft nie."""
    if not GESTELLT:
        return {}
    try:
        with open(pf, encoding='utf-8') as f:
            A = json.load(f)
        return A if gestellt_heil(A) else {}
    except (OSError, ValueError, RecursionError):
        return {}


def _akku_da(Z, K):
    """-> (ist der Hausakku an diesem Tag messbar, geht ein Vergleich): gibt es ihn und er ist nicht messbar, geht keiner"""
    soc = any(z['soc'] is not None for z in Z)
    hat = bool(K and soc) and _da(Z, 'laden', 'entladen', 'soc')
    return hat, hat or not (soc or any(z['laden'] != 0 or z['entladen'] != 0 for z in Z))


def _anders(T, K, A):
    """A: gestellt_lesen() -> ({Tag: [kWh, die die Haushaltsgeraete ohne die App bis dahin mehr genommen haetten]}, {Tag: dasselbe fuer die Autos}, {Tag: was die Autos am Abend davor schon mehr hatten}, {Tag: _Mehr.frei der Autos}, Tage, an denen die App
    Geraete, Tage, an denen sie Autos gestellt hat, die Laeufe, die zaehlen). Ein Lauf zaehlt nur ganz: liegt ein Teil an einem Tag ohne Vergleich, bliebe sonst nur seine teure oder nur seine billige Haelfte."""
    gut = {d for d, Z in T.items() if zaehlt(Z) and _akku_da(Z, K)[1]}
    G, L, V, tG, laeufe = {}, {}, {}, set(), []
    F = {d: {int(i): float(v) for i, v in x.items()} for d, x in (A.get('auto_frei') or {}).items()}
    for x in A.get('laeufe') or []:
        try:
            teile = {d: {int(i): float(v) for i, v in t.items()} for d, t in x['teile'].items()}
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
        if not teile or not set(teile) <= gut or any(not 0 <= i < len(T[d]) for d, t in teile.items() for i in t):
            continue
        D = [dt.date.fromisoformat(d) for d in teile]
        if any((min(D) + dt.timedelta(days=k)).isoformat() not in gut for k in range((max(D) - min(D)).days)):   # dazwischen fehlt ein Tag
            continue
        laeufe.append(x); tG |= set(teile)
        for d, t in teile.items():
            g = G.setdefault(d, [0.0] * len(T[d]))
            for i, v in t.items():
                g[i] += v
    c = 0.0
    for d in sorted(T):   # auch an einem Tag dazwischen hat das gedachte Geraet den Strom schon verbraucht
        if d in G or abs(c) > 1e-9:
            for i, v in enumerate(G.setdefault(d, [0.0] * len(T[d]))):
                c += v
                G[d][i] = c
    zuletzt = 0.0
    for d in sorted(set(T) | set(A.get('auto') or {})):
        W = (A.get('auto') or {}).get(d)
        W = W if isinstance(W, list) and all(_z(v) is not None for v in W) else None
        V[d] = W[0] - F.get(d, {}).get(0, 0.0) if W else zuletzt   # faengt hier eine Reihe an, ist was davor war nicht gemessen
        if d in T:
            L[d] = W if W and len(W) == len(T[d]) else [zuletzt] * len(T[d])
        zuletzt = W[-1] if W else zuletzt
    nah = lambda S: {d for d in T if any(0 <= (dt.date.fromisoformat(d) - dt.date.fromisoformat(t)).days < NACH_TAGE for t in S)}
    return G, L, V, F, nah(tG), nah({t for t in A.get('auto_an') or [] if t in T}), laeufe


def rechnen(T, akku=None, A=None):
    """{Tag: Zeilen} aus ordnen() -> [{'d', 'ist' (EUR, gemessen), 'akku', 'wp', 'geraete', 'auto' (EUR: was die Steuerung des Hausakkus, der Waermepumpe, der Haushaltsgeraete und
    der Autos an diesem Tag gebracht hat, 'wasser': dasselbe fuers elektrische Warmwasser, gerechnet; None: nicht gestellt oder nicht messbar), 'ohne' (EUR = ist + diese vier; None, wenn alle None sind), 'bezug', 'einsp' (kWh, gemessen), 'wp_kwh' (verglichener Strom der Waermepumpe),
    'wp_tags' (EUR: um so viel aenderte sich wp mit der Gegenannahme TAGS),
    'um' (EUR: um so viel aenderte sich akku, waere WR um eins kleiner), 'unsicher', 'rest' (EUR: so weit koennen geraete und auto danebenliegen; rest nur am letzten Tag einer Reihe), 'fehlt' (Buchstaben STELLT: gestellt, aber nicht messbar), 'stellt' (Buchstaben: was die App an dem Tag gestellt hat)}] je zaehlendem Tag, der aelteste zuerst. A: gestellt_lesen()."""
    K, null, out, vor = kennlinie(T, akku), _null(T), [], None
    Ge, Au, Av, Fr, tG, tA, _l = _anders(T, K, A) if A else ({}, {}, {}, {}, set(), set(), [])
    Wa = {d: e for d, e in ((A or {}).get('wasser') or {}).items() if d in T and len(e['mehr']) == len(T[d])}
    # sechs gedachte Haeuser: 0 ohne Steuerung des Akkus, 1 dazu ohne die der Waermepumpe, 2 wie 1 mit der Gegenannahme TAGS, 3 wie 1 und dazu ohne die der Haushaltsgeraete, 4 dazu ohne die der Autos, 5 dazu ohne die des Warmwassers.
    # vor: Stand am Abend davor
    for d in sorted(T):
        Z = T[d]
        if not zaehlt(Z):
            continue
        tag, G = dt.date.fromisoformat(d), {i for i, z in enumerate(Z) if heil(z)}
        ist = sum(Z[i]['bezug'] * Z[i]['preis_ct'] - Z[i]['einsp'] * Z[i]['verg_ct'] for i in G) / 100.0
        x = {'d': d, 'ist': ist, 'akku': None, 'wp': None, 'ohne': None, 'bezug': sum(Z[i]['bezug'] for i in G), 'einsp': sum(Z[i]['einsp'] for i in G), 'wp_kwh': 0.0, 'wp_tags': 0.0,
             'um': 0.0, 'geraete': None, 'auto': None, 'wasser': None, 'unsicher': 0.0, 'rest': 0.0, 'fehlt': '', 'stellt': ''.join(sorted({b for z in Z for b in z['stellt']}))}
        out.append(x)
        soc = [z['soc'] for z in Z if z['soc'] is not None]
        st = set(x['stellt'])
        if null:
            continue
        hat, geht = _akku_da(Z, K)
        if not geht:   # es gibt einen Hausakku, aber er ist nicht messbar: kein Vergleich, auch nicht fuer die Waermepumpe
            x['fehlt'] = STELLT['hausakku'] if st else ''
            continue
        g_akku, g_wp = hat and STELLT['hausakku'] in st, STELLT['waermepumpe'] in st and _da(Z, 'wp')
        g_ger, g_auto, g_was = d in tG, d in tA, d in Wa
        x['fehlt'] = STELLT['waermepumpe'] if STELLT['waermepumpe'] in st and not g_wp else ''
        G = {i for i in G if (not g_wp or Z[i]['wp'] is not None) and (not hat or _hat_akku(Z[i]))}
        if vor is None or (tag - vor['tag']).days != 1:   # neuer Anfang: der gedachte Akku steht, wo der echte steht
            erst = next(i for i, z in enumerate(Z) if z['soc'] is not None) if hat else 0
            s0 = soc[0] - (Z[erst]['laden'] or 0.0) / K['rein'] + (Z[erst]['entladen'] or 0.0) / K['raus'] if hat else 0.0   # ein Ladestand steht am Ende seiner Viertelstunde
            vor = {'s': [s0] * 6, 'rest': None, 'v': s0, 'loch': False}
        p, wege = sum(Z[i]['preis_ct'] for i in G) / len(G) / 100.0, [None] * 3
        if g_wp:
            m = sum(Z[i]['wp'] for i in G)
            tags = {i for i in G if TAGS[0] * 4 <= _platz(Z[i]) < TAGS[1] * 4}
            wege[1:] = {i: m / len(G) for i in G}, {i: m / len(tags) if i in tags else 0.0 for i in G}
        lager = vor.get('lager') or [[0.0, 0.0], [Av.get(d, 0.0), Av.get(d, 0.0) * p], [Wa[d]['vor'], Wa[d]['vor'] * p, 0.0] if g_was else [0.0, 0.0, 0.0]]
        if vor['rest'] is None:   # ein neuer Anfang: was die Autos schon mehr haben, ist bezahlt
            vor['rest'] = [0.0] * 4 + [-lager[1][1], -lager[1][1] - lager[2][1]]
        R = [_tag(Z, G, K if hat else None, vor['s'][0], vor['v'], vor['loch'], None)]
        R += [_tag(Z, G, K if hat else None, vor['s'][j], vor['v'], vor['loch'], wege[j]) for j in (1, 2)] if g_wp else [R[0]] * 2
        mg = [_Mehr(Ge.get(d) or [0.0] * len(Z), lager[0]) for _j in (3, 4)]
        ma = _Mehr(Au.get(d) or [lager[1][0]] * len(Z), lager[1], Fr.get(d))
        mw = [_Mehr(Ge.get(d) or [0.0] * len(Z), lager[0]), _Mehr(Au.get(d) or [lager[1][0]] * len(Z), lager[1], Fr.get(d)), _Wasser(Wa.get(d), lager[2], p)]
        for j, X in ((3, mg[:1]), (4, [mg[1], ma]), (5, mw)):   # nur rechnen, wo etwas anders ist
            still = vor['s'][j] == vor['s'][j - 1 if j > 3 else 1] and (not (g_was or mw[2].rest) if j == 5 else not X[-1].frei and not any(X[-1].jetzt(i) for i in range(len(Z))))
            R.append(R[j - 1 if j > 3 else 1] if still else _tag(Z, G, K if hat else None, vor['s'][j], vor['v'], vor['loch'], wege[1], mehr=X, p=p))
        ma.jetzt(len(Z) - 1)   # was in einer Luecke bis Mitternacht verfiel
        mw[2].jetzt(len(Z) - 1)
        lager = [mg[0].lager, ma.lager, mw[2].stand()]
        guthaben = [0.0, 0.0, 0.0, lager[0][1], lager[0][1] + lager[1][1], lager[0][1] + lager[1][1] + lager[2][1]]
        rest = [((soc[-1] - y[1]) * K['raus'] * WR * p if hat else 0.0) - g for y, g in zip(R, guthaben)]
        teil = sum(Z[i]['bezug'] * Z[i]['preis_ct'] - Z[i]['einsp'] * Z[i]['verg_ct'] for i in G) / 100.0   # dieselben Viertelstunden wie in der Rechnung
        mehr = [y[0] - teil + a - b for y, a, b in zip(R, rest, vor['rest'])]
        mehr[4] += ma.offen   # weder gewonnen noch verloren
        mehr[5] += ma.offen + mw[2].offen
        if g_akku:
            netz = {i: min(Z[i]['laden'], Z[i]['bezug']) for i in G}
            x['akku'], x['um'] = mehr[0], sum((Z[i]['entladen'] + netz[i]) * Z[i]['preis_ct'] - (Z[i]['laden'] - netz[i]) * Z[i]['verg_ct'] for i in G) / 100.0 - R[0][2]
        if g_wp:
            x['wp'], x['wp_tags'], x['wp_kwh'] = mehr[1] - mehr[0], mehr[2] - mehr[1], m
        if g_ger:
            x['geraete'] = mehr[3] - mehr[1]
        if g_auto:
            x['auto'], x['rest'] = mehr[4] - mehr[3], abs(lager[1][1] - lager[1][0] * p)
        if g_was:
            x['wasser'], x['rest'] = mehr[5] - mehr[4], x['rest'] + abs(lager[2][1] - lager[2][0] * p)
        x['unsicher'] = (UNSICHER['geraete'] * mg[0].eur if g_ger else 0.0) + (UNSICHER['auto'] * ma.eur + abs(ma.offen) if g_auto else 0.0) + (UNSICHER['wasser'] * mw[2].eur + abs(mw[2].offen) if g_was else 0.0)
        if hat and not g_akku:   # der Hausakku laeuft ohne die App: so weit tut er etwas anderes, als er von Werk aus taete
            x['unsicher'] += min(abs(mehr[0]), abs(x['geraete'] or 0.0) + abs(x['auto'] or 0.0) + abs(x['wasser'] or 0.0))
        if g_akku or g_wp or g_ger or g_auto or g_was:
            x['ohne'] = ist + sum(x[k] or 0.0 for k in TEILE)
        ende = soc[-1] if hat else 0.0
        S = [y[1] for y in R]
        if not (g_akku or g_wp or not hat):   # an einem Tag ohne Steuerung faengt der gedachte Akku neu beim echten an; was Geraete und Autos darin und in sich vorgezogen haben, bleibt
            S = [ende] * 3 + [min(max(ende + s - S[1], min(ende, K['min_pct'])), 100.0) for s in S[3:]]
            rest = [(ende - s) * K['raus'] * WR * p - g for s, g in zip(S, guthaben)] if g_ger or g_auto or g_was else None
            S = S if rest else [ende] * 6
        vor = {'tag': tag, 's': S, 'rest': rest, 'lager': lager if rest else None, 'v': ende, 'loch': R[0][3]}
    return out


def rechnen_mit(T, akku, ordner):
    """rechnen() mit gestellt.json aus ordner -> (Tage, gestellt_lesen()). Geht es damit nicht, zaehlen Geraete und Autos nicht mit: der Rest der Karte haengt nicht an ihnen"""
    A = gestellt_lesen(os.path.join(ordner, os.path.basename(GESTELLT_REL)))
    if A:
        try:
            return rechnen(T, akku, A), A
        except Exception:   # noqa: BLE001
            pass
    return rechnen(T, akku), {}


def summe(L):
    """Tage aus rechnen() -> {'n' (Tage), 'ist', 'm' (Tage mit Vergleich), 'ist_m', 'ohne', 'akku', 'wp', 'genau', 'wp_fehlt'} oder None; ist_m, ohne, akku und wp nur ueber die Tage mit
    Vergleich, genau: so viele EUR kann der Vergleich danebenliegen, wp_fehlt: an so vielen dieser Tage war die Waermepumpe gestellt, aber nicht messbar."""
    if not L:
        return None
    M = [x for x in L if x['ohne'] is not None]
    A, W = [x for x in M if x['akku'] is not None], [x for x in M if x['wp'] is not None]
    s = lambda X, k: sum(x[k] for x in X)
    Y = {k: [x for x in M if x.get(k) is not None] for k in ('geraete', 'auto', 'wasser')}
    folge = lambda x, y: y is not None and y['d'] and (dt.date.fromisoformat(y['d']) - dt.date.fromisoformat(x['d'])).days == 1   # morgen rechnet dieselbe Reihe weiter: dann ist sein Rest noch nicht der letzte
    return {'n': len(L), 'ist': s(L, 'ist'), 'm': len(M), 'wp_fehlt': sum(1 for x in M if x['wp'] is None and STELLT['waermepumpe'] in x['stellt']), 'ist_m': s(M, 'ist'), 'ohne': s(M, 'ohne'), 'akku': s(A, 'akku') if A else None, 'wp': s(W, 'wp') if W else None,
            'geraete': s(Y['geraete'], 'geraete') if Y['geraete'] else None, 'auto': s(Y['auto'], 'auto') if Y['auto'] else None, 'wasser': s(Y['wasser'], 'wasser') if Y['wasser'] else None,
            'genau': math.sqrt(sum((UNSICHER['wp_kwh'] * x['wp_kwh']) ** 2 for x in W) + len(A) * UNSICHER['akku_tag'] ** 2) + len(A) * UNSICHER['akku_fest']
            + UNSICHER['wr'] * abs(s(A, 'um')) + max(UNSICHER['wp_fest'] * s(W, 'wp_kwh'), abs(s(W, 'wp_tags'))) + UNSICHER['wp_tag'] * len(W)
            + sum(x.get('unsicher') or 0.0 for x in M) + sum(x['rest'] for x, y in zip(M, M[1:] + [None]) if x.get('rest') and not folge(x, y))}


def monate(D, heute):
    """Tage aus dauer() -> ([{'d': 'JJJJ-MM', 'n' (gemessene Tage), 'ist', 'ohne', 'genau', 'bezug', 'einsp'}] der letzten MONATE Monate, summe() darueber mit 'vergleich') oder
    ([], None), solange alles in einem Monat liegt. Der Vergleich der Summe gilt wie immer nur fuer die Tage mit Vergleich. 'ohne' eines Monats ist der ganze Monat: ein Tag, an dem die
    App nichts gestellt hat, waere ohne sie derselbe. None vor TAGE_MIN Tagen mit Vergleich, und wenn mehr als OFFEN_MAX Tage gestellt, aber nicht vergleichbar sind."""
    m = heute.year * 12 + heute.month - MONATE
    ab, je = '%04d-%02d' % (m // 12, m % 12 + 1), {}
    for d, x in D.items():
        if ab <= d[:7] and d < heute.isoformat():
            je.setdefault(d[:7], []).append(x)
    if len(je) < 2:
        return [], None
    c = lambda x: None if x is None else round(x, 2)

    def monat(d, L):
        S = summe(L)
        ganz = S['m'] >= TAGE_MIN and sum(1 for x in L if x['stellt'] and x['ohne'] is None) <= OFFEN_MAX
        return {'d': d, 'n': S['n'], 'ist': c(S['ist']), 'ohne': c(S['ist'] + S['ohne'] - S['ist_m']) if ganz else None, 'genau': c(S['genau']) if ganz else None,
                'bezug': c(sum(x['bezug'] for x in L)), 'einsp': c(sum(x['einsp'] for x in L))}
    S = summe([x for d in sorted(je) for x in je[d]])
    return [monat(d, je[d]) for d in sorted(je)], dict({k: x if isinstance(x, int) else c(x) for k, x in S.items()}, vergleich=S['m'] >= TAGE_MIN)


def _pv_nacht(Z):
    """Viele Wechselrichter melden nachts nichts: eine Luecke am Anfang oder Ende des Tages zaehlt als 0, wenn daneben nichts kam. Jede andere bleibt eine Luecke, auch von
    der Daemmerung bis zum Abend (WLAN weg): sonst fehlte der Ertrag eines ganzen Tages."""
    V = [z['pv'] for z in Z]
    if sum(v is not None for v in V) < 16 or V[0] is not None or V[-1] is not None:   # vier Stunden am Tag muss sie etwas melden; wer nachts Nullen meldet und dann abreisst, ist ausgefallen
        return Z
    out, k = [], 0
    while k < len(V):
        e = k
        while e < len(V) and V[e] is None:
            e += 1
        if e == k:
            out.append(Z[k]); k += 1
            continue
        still = (k == 0 or e == len(V)) and all(not v or v < 0.05 for v in ([V[k - 1]] if k else []) + ([V[e]] if e < len(V) else []))
        out += [dict(z, pv=0.0) if still else z for z in Z[k:e]]; k = e
    return out


def autark(T, heute):
    """AUTARK_V1: Anteil des Stromverbrauchs der letzten ZEITRAUM Tage, der nicht aus dem Netz kam -> {'pct', 'tage', 'bezug', 'akku', 'noch'} oder None (nicht messbar).
    Verbrauch = Netzbezug - Einspeisung + PV - Laden + Entladen. Erst ab TAGE_MIN Tagen (sonst pct None, 'noch' sagt wie viele fehlen): laedt der Hausakku nachts aus dem Netz,
    steht der Bezug an dem einen und der Verbrauch am naechsten Tag. 'akku': Laden und Entladen sind darin."""
    ab, bis = (heute - dt.timedelta(days=ZEITRAUM)).isoformat(), heute.isoformat()
    T = {d: _pv_nacht(Z) for d, Z in T.items()}
    D = {d: Z for d, Z in T.items() if ab <= d < bis and len(Z) >= 92 and _da(Z, 'bezug', 'einsp', 'pv')}
    mit = any(_hat_akku(z) for Z in D.values() for z in Z)
    F = ('bezug', 'einsp', 'pv') + (('laden', 'entladen') if mit else ())
    D = {d: Z for d, Z in D.items() if _da(Z, *F)}
    if not D or max(D) < (heute - dt.timedelta(days=TAGE_MIN)).isoformat():
        return None
    S = {k: sum(z[k] for Z in D.values() for z in Z if None not in [z[x] for x in F]) for k in F}
    v = S['bezug'] - S['einsp'] + S['pv'] - S.get('laden', 0.0) + S.get('entladen', 0.0)
    if S['pv'] <= 0 or v <= 1.0:   # keine Sonne im Haus oder kein Verbrauch: keine Aussage
        return None
    n = len(D)
    if n < TAGE_MIN and (heute - dt.date.fromisoformat(min(D))).days >= 2 * TAGE_MIN:   # die Messung hat Luecken: nicht ewig "in 1 Tag" versprechen
        return None
    return {'pct': None if n < TAGE_MIN else round(max(0.0, min(100.0, 100.0 * (1.0 - S['bezug'] / v))), 1), 'tage': n, 'bezug': round(S['bezug'], 1), 'akku': mit, 'noch': max(0, TAGE_MIN - n)}


def anzeige(pf, akku=None, heute=None):
    """kosten.csv -> {'tage': [{'d', 'ist', 'ohne', 'bezug', 'einsp'}] der letzten ZEITRAUM Tage, 'summe': summe() darueber, 'vergleich': gibt es genug Tage
    fuer den Vergleich, 'noch': so viele fehlen dafuer (None: die App stellt weder Akku noch Waermepumpe, oder was sie stellt, ist nicht messbar), 'fehlt': die Geraete, die die App
    stellt, deren Vergleich aber an keinem der letzten MESS_TAGE Tage messbar war (STELLT), oder 'akku_groesse': der Hausakku ist messbar, hat sich aber noch zu wenig bewegt, 'luecken': Tage darin ohne vollstaendige Messung (gestern erst, wenn der Tag geholt ist),
    'verg_ct': womit eine eingespeiste kWh gerechnet ist, 'verg_ang': das ist nur angenommen, 'null': die Anlage darf nicht oder kaum einspeisen und regelt ab, es gibt
    keinen Vergleich, 'min_pct': so tief geht der gedachte Hausakku, 'grund': Satz, wenn es nichts zu
    zeigen gibt, 'monate' und 'jahr': siehe monate(), aus kosten_tage.csv daneben und den Rohwerten}. heute: date (Ortszeit)."""
    heute = heute or dt.date.today()
    T = ordnen(roh_lesen(pf))
    ab = (heute - dt.timedelta(days=ZEITRAUM)).isoformat()
    alle, A = rechnen_mit(T, akku, os.path.dirname(pf))
    L = [x for x in alle if ab <= x['d'] < heute.isoformat()]
    try:
        fest = tage_lesen(os.path.join(os.path.dirname(pf), os.path.basename(TAG_REL)))
    except (OSError, ValueError):
        fest = {}
    M, J = monate(dauer(fest, alle, heute), heute)
    if not L:
        return {'monate': M, 'jahr': J, 'tage': [], 'summe': None, 'vergleich': False, 'noch': None, 'fehlt': [], 'null': False, 'luecken': 0, 'verg_ct': None, 'verg_ang': False, 'min_pct': None, 'grund': 'noch kein ganzer Tag gemessen', 'autark': autark(T, heute)}
    c = lambda x: None if x is None else round(x, 2)
    S, K = summe(L), kennlinie(T, akku)
    ve = max((z for z in T[L[-1]['d']] if z['verg_ct'] is not None), key=lambda z: z['verg_ct'], default=None)   # bei negativem Boersenpreis kann sie viertelstundenweise null sein
    fehlt = sorted(k for k, b in STELLT.items() if len(L) >= MESS_TAGE and all(b in x['fehlt'] for x in L[-MESS_TAGE:]))
    stellt = {b for z in T[max(T)] for b in z['stellt']}
    null = _null(T) and bool(stellt or A.get('zaehlt') or A.get('wasser_zaehlt') or A.get('wasser_wartet'))
    je = {}   # die verschobenen Laeufe an dem Tag, an dem sie liefen
    for x in (_anders(T, K, A)[6] if A else []):
        je.setdefault(x['um'][:10], []).append({k: x[k] for k in ('name', 'seit', 'um')})
    Z = T[L[-1]['d']]
    if STELLT['hausakku'] in L[-1]['fehlt'] and any(z['soc'] is not None for z in Z) and _da(Z, 'laden', 'entladen', 'soc'):   # alles kommt an, nur seine Groesse kennt niemand
        fehlt = ['akku_groesse']
    vergleichbar = S['m'] > 0 or bool(stellt) and not null and not ({'hausakku', 'akku_groesse'} & set(fehlt) or stellt <= {STELLT[k] for k in fehlt})
    bis = heute if max(T) >= (heute - dt.timedelta(days=1)).isoformat() else heute - dt.timedelta(days=1)
    return {'tage': [dict({k: c(x[k]) if k != 'd' else x[k] for k in ('d', 'ist', 'ohne', 'bezug', 'einsp')}, teile={k: c(x[k]) for k in TEILE if x[k] is not None}, laeufe=sorted(je.get(x['d'], []), key=lambda y: y['um'])) for x in L],
            'gestellt': dict({k: A.get(k) for k in ('zaehlt', 'nicht', 'seit')}, **({'wasser': A.get('wasser_zaehlt') or [], 'wartet': A.get('wasser_wartet') or [], 'regel': A.get('wasser_regel') or []} if A.get('wasser_zaehlt') or A.get('wasser_wartet') else {})) if A else None, 'summe': {k: x if isinstance(x, int) else c(x) for k, x in S.items()},
            'vergleich': S['m'] >= TAGE_MIN, 'noch': max(0, TAGE_MIN - S['m']) if vergleichbar else None, 'fehlt': fehlt, 'null': null,
            'luecken': max(0, (bis - dt.date.fromisoformat(max(min(T), ab))).days - len(L)), 'verg_ct': ve and ve['verg_ct'], 'verg_ang': bool(ve and ve['verg_ang']),
            'min_pct': K and round(K['min_pct']), 'monate': M, 'jahr': J, 'grund': None, 'autark': autark(T, heute)}


def _mitlast(welt, tage, st, dazu, kw):
    """Nur fuer den Selbsttest: das Haus welt() mit einem Geraet dazu(Viertelstunde) -> kWh."""
    n = [-1]
    last = kw.get('last') or (lambda h: 0.1)

    def mit(h):
        n[0] += 1
        return last(h) + dazu(n[0])
    return welt(tage, st, **dict(kw, last=mit))


def selbsttest():
    n = [0, 0]

    def ck(ok, was, x=''):
        n[0 if ok else 1] += 1
        print('  %s  %s %s' % ('ok  ' if ok else 'FEHL', was, '' if ok else x))
    D0 = dt.date(2026, 12, 1)

    def welt(tage=10, st='', preis=lambda h: 30.0, last=lambda h: 0.1, sonne=lambda h: 0.5 if 10 <= h < 14 else 0.0, wp=lambda h: 0.0, regel=None, kap=10.0, s=40.0, eta=0.9, wolken=True, **leer):
        """ein Haus, dessen Akku sich verhaelt wie von Werk aus (regel None) oder wie regel(h, n, s) -> kWh in den Akku (negativ: heraus)"""
        Z = []
        for q in range(96 * tage):
            t = dt.datetime.combine(D0, dt.time()) + dt.timedelta(minutes=15 * q); h = t.hour + t.minute / 60.0
            n_ = last(h) + wp(h) - (sonne(h) + (0.02 * (-1) ** q if sonne(h) and wolken else 0.0))   # ganz glatt steht nur eine Einspeisegrenze
            x = -n_ if regel is None else regel(h, n_, s)
            x = max(-(s - 10.0) / 100.0 * kap * eta, min((100.0 - s) / 100.0 * kap, max(-1.0, min(1.0, x)))) if kap else 0.0
            s += (x if x > 0 else x / eta) / kap * 100.0 if kap else 0.0
            g = n_ + x
            z = dict(viertel=t.isoformat() + '+01:00', preis_ct=preis(h), verg_ct=8.0, bezug=max(0.0, g), einsp=max(0.0, -g), laden=max(0.0, x), entladen=max(0.0, -x), wp=wp(h), soc=s if kap else '', stellt=st)
            z.update({k: v(q) if callable(v) else v for k, v in leer.items()})
            Z.append(z)
        return Z
    lauf = lambda Z, A=None: rechnen(ordnen(Z), A)
    # gemessen
    L = lauf(welt(3, kap=0))
    ck(len(L) == 3 and abs(L[0]['ist'] - (80 * 0.1 * 0.30 - 16 * 0.4 * 0.08)) < 1e-9 and L[0]['ohne'] is None, 'gemessen: Bezug mal Preis minus Einspeisung mal Verguetung, ohne gestelltes Geraet kein Vergleich', L[:1])
    ck([len(lauf(welt(1, kap=0, preis_ct=lambda q: '' if q < k else 30.0))) for k in (4, 5)] == [1, 0], 'vier ungemessene Viertelstunden duerfen fehlen, fuenf nicht')
    ck(lauf(welt(1, kap=0)[:91]) == [] and len(lauf(welt(1, kap=0)[:92])) == 1, 'ein Tag hat mindestens 92 Viertelstunden')
    # der Akku: wer nichts steuert, spart nichts; wer teuer entlaedt und billig laedt, spart
    pr = lambda h: 15.0 if h < 6 else 45.0 if 17 <= h < 21 else 30.0
    L = lauf(welt(10, 'A', pr))
    ck(len(L) == 10 and all(abs(x['akku']) < 0.02 for x in L) and L[3]['wp'] is None, 'Gegenprobe: ein Akku wie von Werk aus bringt an keinem Tag etwas', [round(x['akku'], 3) for x in L])
    schlau = lambda h, n_, s_: 0.4 if h < 6 else -n_ if n_ < 0 or 17 <= h < 21 else 0.0
    laden = welt(10, 'A', pr, regel=schlau, sonne=lambda h: 0.0); L = lauf(laden, {'kap_kwh': 10, 'eta': 0.9})
    ck(sum(x['akku'] for x in L[2:]) > 0.5 and all(abs(x['ohne'] - x['ist'] - x['akku']) < 1e-9 for x in L), 'billig laden und teuer liefern spart', [round(x['akku'], 3) for x in L])
    dumm = lambda h, n_, s_: -0.4 if h < 6 else 0.4 if 17 <= h < 21 else 0.0
    ck(sum(x['akku'] for x in lauf(welt(10, 'A', pr, regel=dumm, sonne=lambda h: 0.0))) < -0.5, 'teuer laden kostet, und das steht auch da')
    voll = lambda h, n_, s_: 0.3   # laedt den ersten Tag voll und haelt
    L = lauf(welt(2, 'A', regel=voll, sonne=lambda h: 0.0, s=30.0), {'kap_kwh': 10, 'eta': 0.9})
    ck(abs(L[0]['akku'] + 7.0 * (1 / WR - 0.9 * WR) * 0.30) < 0.01 and abs(L[1]['akku']) < 0.02, 'was abends im Akku steht, zaehlt zum Preis des Tages: fuer morgen geladen kostet nur die Verluste', [round(x['akku'], 3) for x in L])
    Z = welt(10, 'A', pr, regel=schlau, sonne=lambda h: 0.0)
    ck(lauf([dict(z, stellt='') for z in Z], {'kap_kwh': 10})[3]['ohne'] is None, 'nicht gestellt: kein Vergleich')
    ck(lauf(welt(3, 'A', soc=''))[0]['ohne'] is None and lauf(welt(3, 'AW', laden='', entladen=''))[0]['ohne'] is None, 'Hausakku nicht messbar: Kosten ja, Vergleich nein')
    ck(lauf(welt(2, 'A', sonne=lambda h: 0.0, last=lambda h: 0.0, regel=lambda *a: 0.0))[0]['ohne'] is None, 'ohne Angabe und ohne genug Fahrt kein Vergleich')
    # Zweitpruefer 23.12.: der Boden der App und das Laden aus dem Netz sagen nichts ueber das Geraet, eine Luecke schenkt keinen Strom
    nacht = lambda h, n_, s_: 0.4 if h < 5 and s_ < 60 else 0.0 if n_ > 0 and s_ <= 30 else -n_
    sonnig = lambda h: 0.45 if 9 <= h < 15 else 0.0
    Z = welt(12, 'A', pr, regel=nacht, sonne=sonnig)
    K = kennlinie(ordnen(Z)); ck(K['min_pct'] == BODEN_PCT and kennlinie(ordnen(Z), {'min_pct': 20})['min_pct'] == 20, 'der tiefste Stand eines gestellten Akkus ist nicht der Boden des Geraets; die Angabe gilt', K)
    f_ = max(z['soc'] for z in Z if z['soc']); Zl = [dict(z, soc=z['soc'] and z['soc'] * 0.8) for z in Z]; Kl = kennlinie(ordnen(Zl), {'max_pct': 90})
    ck(K['max_pct'] == 100.0 and Kl['max_pct'] == 90.0 and _selbst(-0.5, 95.0, Kl)[2] == 0.0 < _selbst(-0.5, 95.0, K)[2], 'AKKU_LADEGRENZE_V1: der gedachte Akku laedt hoechstens bis zur Angabe', Kl['max_pct'])
    ck(f_ > 70.0 and kennlinie(ordnen(Z), {'max_pct': 60})['max_pct'] > f_ - 5.0, '... war der echte oft voller als die Angabe, gilt, was war', (f_, kennlinie(ordnen(Z), {'max_pct': 60})['max_pct']))
    ck(kennlinie(ordnen([dict(z, soc=z['soc'] - 9.0) for z in Z if z['soc']]), {'min_pct': 45})['min_pct'] < 37.0, 'war er schon einmal tiefer als die Angabe, gilt das', min(z['soc'] for z in Z))
    K = kennlinie(ordnen(welt(12, 'A', pr, regel=lambda h, n_, s_: 0.6 if h < 6 else -n_, sonne=lambda h: 0.0)), {'kap_kwh': 10})
    ck(K['folgt'][1] == (0.0, 0.0), 'aus dem Netz laden ist kein Regelfehler', K['folgt'])
    kurz = welt(10, 'A', pr, regel=lambda h, n_, s_: max(-0.15, min(0.3, -n_)), last=lambda h: 0.2 if h >= 17 else 0.1, sonne=lambda h: 0.5 if 10 <= h < 12 else 0.3 if 12 <= h < 16 else 0.0)
    kurz = [dict(z, bezug=z['bezug'] + 0.02 * (0.05 < z['entladen'] < 0.149), einsp=z['einsp'] + 0.02 * (0.05 < z['laden'] < 0.299)) for z in kurz]   # folgt er, bleibt er 20 Wh daneben
    L = lauf(kurz, {'entlade_kw': 0.6, 'lade_kw': 1.2})
    ck(all(abs(x['akku']) < 0.005 for x in L[1:]), 'ein kleiner Akku an seiner Leistungsgrenze zahlt keinen Regelfehler', [round(x['akku'], 3) for x in L])
    A = {'kap_kwh': 10, 'eta': 0.9}; Z = welt(12, 'A', pr, regel=schlau, sonne=lambda h: 0.0, s=10.0); g = lambda X: sum(x['akku'] for x in lauf(X, A))
    loch = lambda k: k % 96 in (0, 1, 2)
    weg = [dict(z, bezug='', einsp='', laden='', entladen='') if loch(k) else z for k, z in enumerate(Z)]
    steht = [dict(z, soc=Z[max(0, k - 1 - k % 96)]['soc']) if loch(k) else z for k, z in enumerate(weg)]
    ck(all(0.5 * g(Z) < g(X) < 1.1 * g(Z) for X in (weg, steht)), 'laedt der Akku, waehrend die Messung fehlt, ist das kein Gewinn; auch nicht, wenn der Ladestand solange stehen bleibt', [round(g(X), 2) for X in (Z, weg, steht)])
    dc = [dict(z, bezug=z['bezug'] + z['laden'] * (1 / WR - 1) + z['entladen'] * (1 - WR)) for z in Z]
    soll = sum(0.1 * pr(q / 4.0) for q in range(96)) / 100.0
    ck(all(abs(x['ohne'] - soll) < 0.01 for x in lauf(dc, A)[1:]), 'was im Wechselrichter verloren geht, haette das Haus ohne Steuerung nicht verbraucht', (soll, [round(x['ohne'], 3) for x in lauf(dc, A)]))
    # die Kennlinie des Akkus aus den Zaehlern
    K = kennlinie(ordnen(welt(10, 'A')), {'kap_kwh': 7, 'eta': 0.7})
    ck(K['gemessen'] and abs(K['rein'] - 0.1) < 1e-6 and abs(K['raus'] - 0.09) < 1e-6 and K['min_pct'] < 10.5, 'Kennlinie gemessen: Groesse und Verluste aus den Zaehlern, die Angabe zaehlt dann nicht', K)
    K = kennlinie(ordnen(welt(1, 'A')[:40]), {'kap_kwh': 7, 'eta': 0.7})
    ck(not K['gemessen'] and abs(K['rein'] - 0.07) < 1e-9 and abs(K['raus'] - 0.049) < 1e-9, 'zu wenig bewegt: die Angabe', K)
    K = kennlinie(ordnen(welt(4, regel=lambda h, n_, s_: -n_, bezug=lambda q: 0.02)), None)
    ck(abs(K['folgt'][0][0] - 0.02) < 1e-9 and K['folgt'][0][1] == 0.0, 'der Regelfehler wird mitgerechnet', K)
    # die Waermepumpe
    w = lambda h: 0.6 if 10 <= h < 14 else 0.0
    L = lauf(welt(4, 'W', kap=0, sonne=lambda h: 0.6 if 10 <= h < 14 else 0.0, wp=w))
    ck(L[0]['wp'] > 1.0 and L[0]['akku'] is None and abs(L[0]['wp_kwh'] - 9.6) < 1e-9, 'die Waermepumpe in der Sonne statt gleichmaessig ueber den Tag spart', L[:1])
    soll = 80 * (0.1 + 0.1) * 0.30 - 16 * (0.6 - 0.1 - 0.1) * 0.08
    ck(abs(L[0]['ohne'] - soll) < 1e-9, 'und zwar genau so viel', (L[0]['ohne'], soll))
    ck(all(abs(x['wp']) < 1e-9 for x in lauf(welt(4, 'W', kap=0, wp=lambda h: 0.1))), 'Gegenprobe: laeuft sie schon gleichmaessig, bringt sie nichts')
    ck(lauf([dict(z, wp='') for z in welt(2, 'W', kap=0, wp=w)])[0]['ohne'] is None, 'Waermepumpe nicht messbar: kein Vergleich')
    L = lauf(welt(6, 'AW', pr, sonne=lambda h: 0.9 if 10 <= h < 14 else 0.0, wp=w), {'kap_kwh': 10, 'eta': 0.9})
    ck(all(abs(x['akku']) < 0.02 for x in L) and all(abs(x['ohne'] - x['ist'] - x['akku'] - x['wp']) < 1e-9 for x in L), 'beide: der Anteil des Akkus bleibt null, wenn er wie von Werk aus laeuft', [(round(x['akku'], 3), round(x['wp'], 3)) for x in L])
    # Zweitpruefer 23.12., zweite Runde
    gl = welt(8, 'W', pr, wp=lambda h: 0.1, regel=lambda h, n_, s_: 0.3 if h < 6 else -n_ if h >= 21 else 0.0, sonne=lambda h: 0.0)
    ck(all(abs(x['wp']) < 1e-9 and x['akku'] is None for x in lauf(gl, A)), 'stellt die App nur die Waermepumpe, schenkt der Akku ihr nichts', [x['wp'] for x in lauf(gl, A)])
    ww = lambda st: [x['wp'] for x in lauf(welt(8, st, pr, wp=lambda h: 0.5 if 10 <= h < 14 else 0.0, sonne=lambda h: 0.9 if 10 <= h < 14 else 0.0, last=lambda h: 0.05), A)]
    ck(max(abs(x - y) for x, y in zip(ww('W'), ww('AW'))) < 0.02 and sum(ww('W')) > 0.5, 'laeuft der Akku wie von Werk aus, ist es fuer die Waermepumpe gleich, ob die App ihn stellt', (ww('W'), ww('AW')))
    ck(abs(_spanne([(0.0, 0.9)] * 4 + [(1.0, 0.0)] * 2, 0.9) - 4.0) < 1e-9, 'was herauskam, war im Akku mehr')
    zu = lambda Z, e=0.0: [dict(z, einsp=min(e, z['einsp'])) for z in Z]   # was uebrig ist, regelt der Wechselrichter weg
    hell = lambda h: 0.9 if 9 <= h < 15 else 0.0
    N0 = lambda Z: _null(ordnen([dict({'pv': hell(int(z['viertel'][11:13]))}, **z) for z in Z]))
    Z = zu(welt(4, 'A', sonne=hell))
    ck(N0(Z) and _null(ordnen(Z)) and all(x['ohne'] is None for x in lauf(Z, A)), 'Nulleinspeisung: kein Vergleich, auch wenn die Sonne nicht gemessen ist')
    ck(N0(zu(welt(4, 'A', sonne=hell, kap=0))) and N0([dict(z, einsp=0.04 if k % 12 == 0 else 0.0) for k, z in enumerate(Z)]) and N0([dict(z, bezug=z['bezug'] + 0.025) for z in Z]), 'auch ohne Akku, wenn wenig durchrutscht oder die Anlage auf 100 W Bezug regelt')
    ck(not N0(welt(4, 'A', sonne=hell)) and not N0(welt(4, 'A', sonne=lambda h: 0.9 if 9 <= h < 12 else 0.1 if 12 <= h < 15 else 0.0, wolken=False)),
       'wer einspeist, ist es nicht, auch wenn bei vollem Akku die Sonne gerade das Haus deckt')
    ck(not N0(zu(welt(4, 'A', sonne=lambda h: 0.12 if 9 <= h < 15 else 0.0))) and not N0(zu(welt(4, 'A', sonne=lambda h: 0.1 if 9 <= h < 15 else 0.0, wolken=False))),
       'ein Akku, der im Winter alles nimmt, ist keine Nulleinspeisung; auch nicht, wenn die Sonne gerade das Haus deckt')
    ck(not N0([dict(z, geregelt=0.3) for z in Z]) and not N0(welt(4, 'W', sonne=lambda h: 0.0, last=lambda h: 0.01, kap=0, pv=lambda q: 0.9 * (q % 96 == 40))), 'haelt ein Heizstab das Netz bei null oder scheint gerade keine Sonne, auch nicht')
    ck(not N0(zu(welt(1, 'A', sonne=hell))), 'ein Tag ist noch kein Befund')
    glocke = lambda g: lambda h: max(0.0, g * math.cos((h - 12.0) * math.pi / 12.0))
    ck(N0(zu(welt(4, 'A', sonne=hell), 0.2)) and not N0(zu(welt(4, 'A', sonne=hell), 0.6)) and not N0(zu(welt(1, 'A', sonne=hell), 0.2)), 'mit 0,8 kW Einspeisegrenze kein Vergleich, mit 2,4 kW schon')
    ck(N0([dict(z, einsp=z['einsp'] * 1.1 if k == 150 else z['einsp']) for k, z in enumerate(zu(welt(4, 'A', sonne=hell), 0.2))]), 'ein Ausreisser ueber die Grenze aendert daran nichts')
    ck(not N0(welt(4, 'A', sonne=glocke(0.45), kap=0, wolken=False)), 'eine kleine Anlage bei klarem Himmel ist nicht begrenzt')
    bk = lambda h: 0.2 if 9 <= h < 15 else 0.0
    ck(not N0(welt(4, 'W', sonne=bk, kap=0, wolken=False, last=lambda h: 0.03, pv=lambda q: bk(q % 96 / 4.0))), 'ein Balkonkraftwerk am Anschlag seines Wechselrichters auch nicht')
    gut = welt(10, 'A'); K0 = kennlinie(ordnen(gut))
    aus = [dict(z, soc=0.0 if k % 160 in (70, 71) else z['soc']) for k, z in enumerate(gut)]
    spaet_ = [dict(z, soc=gut[max(0, k - 4)]['soc']) for k, z in enumerate(gut)]
    ck(all(abs(kennlinie(ordnen(X))[k] / K0[k] - 1.0) < 0.03 for X in (aus, spaet_) for k in ('rein', 'raus')) and kennlinie(ordnen(aus))['min_pct'] == K0['min_pct'],
       'ein Ladestand, der aussetzt oder eine Stunde nachlaeuft, macht den Akku nicht groesser und nicht kleiner', [kennlinie(ordnen(X)) for X in (gut, aus, spaet_)])
    klein = welt(30, 'A', kap=5.0); K = kennlinie(ordnen(welt(40, 'A', kap=5.0)[:96 * 30] + [dict(z, viertel=v['viertel']) for z, v in zip(welt(20, 'A'), welt(50)[96 * 30:])]), {'kap_kwh': 5})
    ck(abs(kennlinie(ordnen(klein))['rein'] - 0.05) < 1e-6 and abs(K['rein'] - 0.1) < 1e-3, 'wird der Akku erweitert, zaehlt nach drei Wochen der neue', K)
    K = kennlinie(ordnen(klein), {'kap_kwh': 10, 'eta': 0.8}); ck(not K['gemessen'] and abs(K['rein'] - 0.1) < 1e-9 and abs(K['raus'] - 0.08) < 1e-9, 'der Ladestand gehoert nur zu einem von zwei Akkus: die Angabe gilt, mit ihren Verlusten', K)
    ein = [dict(z, soc=5.0 + 90.0 * (k % 2) if k // 96 == 4 else 40.0 + z['soc'] / 4.0 if k // 96 == 7 else z['soc']) for k, z in enumerate(gut)]
    ck(abs(kennlinie(ordnen(ein))['rein'] - 0.1) < 1e-3, 'zwei wirre Tage aendern nichts', kennlinie(ordnen(ein)))
    # GESTELLT_V1: Haushaltsgeraete und Autos
    tag_ = lambda k: (D0 + dt.timedelta(days=k)).isoformat()
    G_ = lambda laeufe=(), auto=None, an=(): {'fassung': 'GESTELLT_V1', 'laeufe': list(laeufe), 'auto': auto or {}, 'auto_an': list(an)}
    ger = lambda q0, n_=8, kwh=0.15: lambda q: kwh if q0 <= q < q0 + n_ else 0.0

    def versch(wirk, ohne, n_=8, kwh=0.15):   # ein Lauf, der ab Viertelstunde wirk lief und ohne die App ab ohne gelaufen waere
        t = {}
        for k in range(n_):
            for q, v in ((wirk + k, -kwh), (ohne + k, kwh)):
                x = t.setdefault(tag_(q // 96), {}); x[str(q % 96)] = x.get(str(q % 96), 0.0) + v
        return {'name': 'Geschirrspueler', 'teile': t, 'seit': '', 'um': tag_(wirk // 96) + 'T'}
    haus = lambda q0, tage=6, st='', **kw: [dict(z, viertel=y['viertel']) for y, z in zip(welt(tage), _mitlast(welt, tage, st, ger(q0), kw))]
    laeuft, waere = 2 * 96 + 8, 96 + 88   # um 2 Uhr statt um 22 Uhr am Abend davor
    kw = dict(kap=0, preis=pr, sonne=lambda h: 0.0)
    L = rechnen(ordnen(haus(laeuft, **kw)), None, G_([versch(laeuft, waere)]))
    ck([None if x['geraete'] is None else round(x['geraete'], 4) for x in L] == [None, 0.0, 0.18, 0.0, 0.0, 0.0] and abs(L[2]['ohne'] - L[2]['ist'] - 0.18) < 1e-9 and L[2]['akku'] is None,
       'ein Geraet laeuft nachts statt abends: genau der Preisunterschied, an dem Tag, an dem es lief', [x['geraete'] for x in L])
    sonnig_ = dict(kw, sonne=lambda h: 0.2 if 10 <= h < 14 else 0.0)
    L = rechnen(ordnen(haus(96 + 40, **sonnig_)), None, G_([versch(96 + 40, 96 + 28)]))
    ck(abs(L[1]['geraete'] - 8 * (0.15 * 30 - 0.05 * 30 - 0.10 * 8) / 100) < 0.01, 'in die Sonne verschoben: gespart ist, was sonst eingespeist worden waere', L[1]['geraete'])
    akk = dict(preis=pr, sonne=lambda h: 0.9 if 9 <= h < 15 else 0.0, last=lambda h: 0.05)
    L = [sum(x['geraete'] for x in rechnen(ordnen(haus(a, st='A', **akk)), A_, G_([versch(a, b)])) if x['geraete'] is not None) for A_ in ({'kap_kwh': 10, 'eta': 0.9},) for a, b in ((laeuft, waere), (2 * 96 + 44, 2 * 96 + 78))]
    ck(abs(L[0]) < 0.03 and 0.0 < L[1] < 0.06, 'deckt der Hausakku den Lauf ohnehin, bringt das Verschieben fast nichts', L)
    zwei = ordnen(haus(laeuft, **kw)); ohne_ = {d: Z for d, Z in zwei.items() if d != tag_(1)}
    ck(all(x['geraete'] is None for x in rechnen(ohne_, None, G_([versch(laeuft, waere)]))), 'fehlt einer der beiden Tage, zaehlt der Lauf gar nicht statt halb')
    luecke = versch(3 * 96 + 8, 96 + 88); ck(all(x['geraete'] is None for x in rechnen({d: Z for d, Z in ordnen(haus(3 * 96 + 8, **kw)).items() if d != tag_(2)}, None, G_([luecke]))), 'fehlt ein Tag dazwischen, zaehlt er auch nicht')
    lo = haus(laeuft, **kw); lo = [dict(z, bezug='') if waere + 2 <= k < waere + 5 else z for k, z in enumerate(lo)]
    ck(0.10 < sum(x['geraete'] or 0.0 for x in rechnen(ordnen(lo), None, G_([versch(laeuft, waere)]))) < 0.19, 'eine Luecke mitten im gedachten Lauf verliert keinen Strom')
    # ein Auto: unsere Grenze liess es nachts 4 kWh laden (Tag 1), ohne sie haette es sie erst an Tag 3 teurer geholt
    laedt = lambda q: 0.5 if 96 + 8 <= q < 96 + 16 else 0.0
    Z_ = ordnen(_mitlast(welt, 6, '', laedt, kw)); W_ = {tag_(k): [0.0] * 96 for k in range(6)}
    c_ = 0.0
    for q in range(96 * 6):
        c_ -= laedt(q) if q < 192 else 0.0
        c_ += 0.5 if 3 * 96 + 72 <= q < 3 * 96 + 80 else 0.0
        W_[tag_(q // 96)][q % 96] = round(c_, 6)
    L = rechnen(Z_, None, G_(auto=W_, an=[tag_(1)]))
    ck([None if x['auto'] is None else round(x['auto'], 3) for x in L] == [None, 0.0, 0.0, 1.2, 0.0, 0.0] and all(x['rest'] < 0.61 for x in L) and L[5]['rest'] < 1e-9, 'ein Auto laedt nachts vor: der Gewinn zaehlt erst, wenn es sonst teurer geladen haette', [(x['auto'], x['rest']) for x in L])
    L = rechnen({d: Z for d, Z in Z_.items() if d >= tag_(3)}, None, G_(auto=W_, an=[tag_(3)])); ck(abs(L[0]['auto'] - 4.0 * (0.45 - 0.2875)) < 1e-9, 'faengt die Messung mittendrin an, zaehlt sein Rueckstand zum Preis des ersten Tages, nicht als geschenkt', L[0]['auto'])
    ck(all(abs(lagern(l_, x_, c_)[1] - e_) < 1e-9 for l_, x_, c_, e_ in (([2.0, 0.4], 3.0, 30.0, 0.7), ([4.0, 1.0], 1.0, 99.0, 0.25), ([4.0, 1.0], -1.0, 30.0, -0.3))), 'eingelagert zum bezahlten Preis, entnommen zum Mittel')
    leer_ = {d: W for d, W in W_.items() if d != tag_(3)}; L = rechnen({d: Z for d, Z in Z_.items() if d != tag_(3)}, None, G_(auto=leer_, an=[tag_(1)]))
    ck(all(abs(x['auto'] or 0.0) < 1e-9 for x in L), 'fehlt der Tag dazwischen, wird daraus kein Gewinn und kein Verlust', [x['auto'] for x in L])
    ck([x['ohne'] is None for x in rechnen(Z_, None, G_(auto=W_))] == [True] * 6, 'hat keine unserer Grenzen gewirkt, gibt es fuer die Autos keinen Vergleich')
    ck(rechnen(Z_, None, {}) == rechnen(Z_) and all(gestellt_lesen(os.path.join(tempfile.gettempdir(), 'gibt', 'es', 'nicht')) == {} for _ in '1'), 'ohne die Datei rechnet alles wie bisher')
    S_ = summe(rechnen(Z_, None, G_(auto=W_, an=[tag_(1)])))
    ck(abs(S_['auto'] - 1.2) < 1e-9 and S_['geraete'] is None and abs(S_['ohne'] - S_['ist_m'] - 1.2) < 1e-9 and S_['genau'] > 0, 'Summe: die Autos stehen fuer sich', S_)
    # Zweitpruefer 26.12.
    L = rechnen(ordnen(haus(3 * 96 + 8, **kw)), None, G_([versch(3 * 96 + 8, 96 + 88)])); ck([None if x['geraete'] is None else round(x['geraete'], 4) for x in L] == [None, 0.0, 0.0, 0.18, 0.0, 0.0], 'ein Tag Warten dazwischen aendert daran nichts', [x['geraete'] for x in L])
    c_, Wf = 0.0, {tag_(k): [0.0] * 96 for k in range(6)}   # wie oben, aber das echte Auto hat an Tag 2 unterwegs geladen und an Tag 3 noch einmal 2 kWh vor
    for q in range(96 * 6):
        c_ += -0.5 if 96 + 8 <= q < 96 + 16 or 3 * 96 + 8 <= q < 3 * 96 + 12 else 4.0 if q == 2 * 96 + 40 else 0.5 if 3 * 96 + 72 <= q < 3 * 96 + 76 else 0.0
        Wf[tag_(q // 96)][q % 96] = round(c_, 6)
    Lf = rechnen(ordnen(_mitlast(welt, 6, '', lambda q: 0.5 if 96 + 8 <= q < 96 + 16 or 3 * 96 + 8 <= q < 3 * 96 + 12 else 0.0, dict(kw, preis=lambda h: 15.0 if h < 6 else 45.0))), None, dict(G_(auto=Wf, an=[tag_(1)]), auto_frei={tag_(2): {'40': 4.0}}))
    ck([None if x['auto'] is None else round(x['auto'], 3) for x in Lf] == [None, 0.0, 0.0, 0.6, 0.0, 0.0] and abs(Lf[2]['unsicher'] - 0.6) < 1e-6 and Lf[4]['rest'] < 1e-9, 'laedt das echte Auto unterwegs, ist das Vorgezogene weder gewonnen noch verloren, aber unsicher', [(x['auto'], x['unsicher']) for x in Lf])
    Ls = ordnen(_mitlast(welt, 6, '', lambda q: 0.0, kw)); Lf = rechnen({d: Z for d, Z in Ls.items() if d >= tag_(2)}, None, dict(G_(auto={tag_(k): [0.0] * 96 for k in range(2, 6)}, an=[tag_(2)]), auto_frei={tag_(2): {'0': 4.0}}))
    ck(Lf[0]['auto'] == 0.0 and abs(Lf[0]['unsicher'] - 4.0 * 0.2875) < 1e-6, 'auch wenn es in der ersten Viertelstunde geschieht', (Lf[0]['auto'], Lf[0]['unsicher']))
    Wf[tag_(2)] = [-4.0 if q < 40 else -0.5 * max(0, min(8, q - 47)) for q in range(96)]; Wf[tag_(3)] = [-4.0] * 96
    Lf = rechnen({d: Z for d, Z in Ls.items() if tag_(1) <= d <= tag_(3)}, None, dict(G_(auto={d: Wf[d] for d in (tag_(1), tag_(2), tag_(3))}, an=[tag_(1)]), auto_frei={tag_(2): {'40': 4.0}}))
    ck(abs(Lf[1]['auto']) < 1e-9 and Lf[1]['unsicher'] > 0.3, 'und wenn es am selben Tag wieder vorlaedt', (Lf[1]['auto'], Lf[1]['unsicher']))
    akk = dict(akk, preis=pr); wie = [[sum(x[k] or 0.0 for x in rechnen(ordnen(Z), {'kap_kwh': 10, 'eta': 0.9}, g)) for Z in Zs] for k, Zs, g in (('geraete', [haus(laeuft, tage=8, st=st, **dict(akk, sonne=lambda h: 0.3 if 9 <= h < 15 else 0.0, last=lambda h: 0.1)) for st in ('', 'A')], G_([versch(laeuft, waere)])),
                                                                                                    ('auto', [_mitlast(welt, 6, st, laedt, dict(akk, sonne=lambda h: 0.25 if 9 <= h < 15 else 0.0)) for st in ('', 'A')], G_(auto=W_, an=[tag_(1)])))]
    ck(all(abs(a - b) < 0.01 and abs(a) > 0.05 for a, b in wie), 'laeuft der Hausakku wie von Werk aus, ist es fuer Geraete und Autos gleich, ob die App ihn stellt', wie)
    lue = ordnen([dict(z, bezug='') if k == 3 * 96 - 1 else z for k, z in enumerate(_mitlast(welt, 6, '', lambda q: 0.0, kw))])
    Lf = rechnen({d: Z for d, Z in lue.items() if d >= tag_(1)}, None, dict(G_(auto={tag_(k): [-4.0 if k == 1 or q < 95 and k == 2 else 0.0 for q in range(96)] for k in range(1, 6)}, an=[tag_(1)]), auto_frei={tag_(2): {'95': 4.0}}))
    ck(all(abs(x['auto']) < 1e-9 for x in Lf) and Lf[1]['unsicher'] > 0.5, 'auch in einer Luecke bis Mitternacht', [(x['auto'], x['unsicher']) for x in Lf])
    spaet_t = NACH_TAGE + 3; zeit_ = lambda T_: lambda q: 2.75 if q // 96 in T_ and 8 <= q % 96 < 11 else 0.0

    def ruhe(T_):   # der Hausakku steht still; das Auto laedt nachts vor, was es sonst mittags aus der Sonne geholt haette
        c, W = 0.0, {}
        for q in range(96 * (spaet_t + 4)):
            c += -zeit_(T_)(q) + (2.75 if q // 96 in T_ and 44 <= q % 96 < 47 else 0.0); W.setdefault(tag_(q // 96), []).append(round(c, 6))
        Z = _mitlast(welt, spaet_t + 4, '', zeit_((1, spaet_t)), dict(akk, kap=40, sonne=lambda h: 1.0 if 10 <= h < 14 else 0.0, regel=lambda h, n_, s_: 0.0))
        return sum(x['auto'] or 0.0 for x in rechnen(ordnen(Z), {'kap_kwh': 40, 'eta': 0.9}, G_(auto=W, an=[tag_(k) for k in T_])))
    L = [ruhe(T_) for T_ in ((1,), (spaet_t,), (1, spaet_t))]
    ck(abs(L[0] + L[1] - L[2]) < 1e-6 and abs(L[2]) > 0.01, 'nach zwei Wochen Ruhe zaehlt dasselbe nicht noch einmal', L)
    halb_ = lambda st: [dict(z, stellt='A' if k >= 4 * 96 and st else '') for k, z in enumerate(haus(laeuft, tage=6, preis=lambda h: 15.0, sonne=lambda h: 0.9 if 9 <= h < 15 else 0.0, last=lambda h: 0.05, regel=lambda h, n_, s_: 0.3 if s_ < 95 else 0.0))]
    L = [rechnen(ordnen([dict(z, preis_ct=45.0) if k >= 4 * 96 else z for k, z in enumerate(halb_(1))]), {'kap_kwh': 10, 'eta': 0.9}, g) for g in (None, G_([versch(laeuft, waere)]))]
    ck(all(abs((x['akku'] or 0.0) - (y['akku'] or 0.0)) < 1e-9 for x, y in zip(*L)) and L[1][2]['geraete'] is not None, 'fuehrt den Hausakku jemand anders, schenkt ein Geraetelauf ihm nichts', [[x['akku'] for x in l_] for l_ in L])
    nachts_ = dict(kw, sonne=lambda h: 0.0, kap=10, regel=lambda h, n_, s_: 0.0)
    L[1] = rechnen(ordnen(haus(laeuft, tage=6, **nachts_)), {'kap_kwh': 10, 'eta': 0.9}, G_([versch(laeuft, waere)]))
    ck(L[1][2]['unsicher'] >= abs(L[1][2]['geraete']) - 1e-9 and abs(L[1][2]['geraete']) > 0.05, 'und die Genauigkeit sagt, dass er nicht wie von Werk aus lief', (L[1][2]['unsicher'], L[1][2]['geraete']))
    # WASSER_GESTELLT_V1: Tag 1 nachts 4 kWh vorgeheizt, ohne die App waeren es an Tag 3 abends 3 kWh gewesen: bis dahin ist 1 kWh davon als Waerme verloren
    heizt = lambda q: 0.5 if 96 + 8 <= q < 96 + 16 else 0.0
    waer = lambda q: 0.5 if 3 * 96 + 72 <= q < 3 * 96 + 78 else 0.0

    def was_(tage=range(6), vor=0.0):
        x, W = vor, {}
        for q in range(96 * 6):
            m = waer(q) - heizt(q); verl = 0.0125 if 2 * 96 <= q < 2 * 96 + 80 else 0.0   # der Verlust faellt an Tag 2
            e = W.setdefault(tag_(q // 96), {'mehr': [], 'steht': [], 'vor': round(x, 6)}); x = x + m + verl
            e['mehr'].append(m); e['steht'].append(round(x, 6))
        return {'fassung': 'GESTELLT_V1', 'laeufe': [], 'auto': {}, 'auto_an': [], 'wasser': {tag_(k): W[tag_(k)] for k in tage}}
    Zw = ordnen(_mitlast(welt, 6, '', heizt, kw)); r3 = lambda L_: [None if x['wasser'] is None else round(x['wasser'], 3) for x in L_]
    L = rechnen(Zw, None, was_())
    ck(r3(L) == [0.0, 0.0, -0.15, 0.9, 0.0, 0.0], 'Wasser vorgeheizt: was davon verloren geht, kostet gleich, gewonnen ist es erst, wenn es sonst teurer geheizt haette', (r3(L), sum(r3(L))))
    ck(abs(sum(x['wasser'] for x in L) - (3 * 0.45 - 4 * 0.15)) < 1e-6 and all(x['auto'] is None and abs(x['ohne'] - x['ist'] - x['wasser']) < 1e-9 for x in L) and L[1]['rest'] > 0.3 and L[5]['rest'] < 1e-9, 'zusammen genau der Unterschied der beiden Stromrechnungen', [(x['wasser'], x['rest']) for x in L])
    L = rechnen({d: Z for d, Z in Zw.items() if d >= tag_(3)}, None, was_(range(3, 6)))
    ck(abs(L[0]['wasser'] - 3 * (0.45 - 0.2875)) < 1e-6, 'faengt die Aufzeichnung mittendrin an, ist der Vorsprung im Wasser nicht geschenkt', r3(L))
    L = rechnen({d: Z for d, Z in Zw.items() if d != tag_(2)}, None, was_((0, 1, 3, 4, 5)))
    ck(abs(L[1]['wasser']) < 1e-9 and abs(L[2]['wasser'] - 3 * (0.45 - 0.2875)) < 1e-6, 'nach einem Tag ohne Messung ebenso', r3(L))
    ck(rechnen(Zw, None, was_(())) == rechnen(Zw), 'ohne gestelltes Warmwasser rechnet alles wie bisher')
    L = [r3(rechnen(Zw, None, was_(k))) for k in ((0, 1, 3, 4, 5), (0, 2, 3, 4, 5))]
    ck(L[0] == [0.0, 0.0, None, 0.9, 0.0, 0.0] and L[1][1] is None and abs(L[1][2] + 0.2875) < 1e-3 and abs(L[1][3] - 0.4875) < 1e-3, 'fehlt nur dem Wasser ein Tag, ist der Sprung danach weder Gewinn noch Verlust', L)
    x = was_(); x['wasser'][tag_(1)]['mehr'].append(1.0); x['wasser'][tag_(1)]['steht'].append(1.0)
    ck(r3(rechnen(Zw, None, x))[1] is None, 'passt ein Tag nicht zu seinen Viertelstunden, zaehlt er nicht')
    y = _mitlast(welt, 6, '', heizt, kw); y = [dict(z, bezug='') if 96 + 10 <= k < 96 + 13 else z for k, z in enumerate(y)]
    ck(abs(sum(x['wasser'] for x in rechnen(ordnen(y), None, was_())) - 0.75 - 1.4 * 0.07) < 1e-6, 'eine Luecke mitten im Lauf verliert keinen Strom, nur sein Preis ist ungenau')   # danach auf einmal gebucht, und 1,4 kWh davon waeren Einspeisung (8 statt 15 ct)
    beide = dict(was_(), auto=W_, auto_an=[tag_(1)]); L = rechnen(ordnen(_mitlast(welt, 6, '', lambda q: heizt(q) + laedt(q), kw)), None, beide)
    ck(abs(sum(x['wasser'] or 0.0 for x in L) - 0.75) < 1e-6 and abs(sum(x['auto'] or 0.0 for x in L) - 1.2) < 1e-6, 'neben einem Auto zaehlt jedes fuer sich', [(x['auto'], x['wasser']) for x in L])
    teurer = lambda Z: ordnen([dict(z, preis_ct=z['preis_ct'] * (1.5 if k >= 2 * 96 else 1.0)) for k, z in enumerate(Z)])
    wie = [sum(x['wasser'] or 0.0 for x in rechnen(teurer(_mitlast(welt, 6, st, heizt, dict(akk, sonne=lambda h: 0.25 if 9 <= h < 15 else 0.0))), {'kap_kwh': 10, 'eta': 0.9}, was_())) for st in ('', 'A')]
    ck(abs(wie[0] - wie[1]) < 0.01 and abs(wie[0]) > 0.01, 'laeuft der Hausakku wie von Werk aus, ist es gleich, ob die App ihn stellt', wie)
    # Summen und Anzeige
    x = {'d': '', 'stellt': 'AW', 'ist': 1.0, 'ohne': 2.0, 'akku': 0.5, 'wp': 0.5, 'wp_kwh': 10.0, 'wp_tags': 0.1, 'um': 3.0}; U = UNSICHER
    ck(abs(summe([x, x])['genau'] - (math.sqrt(2 * (10 * U['wp_kwh']) ** 2 + 2 * U['akku_tag'] ** 2) + 2 * (U['akku_fest'] + U['wr'] * 3.0 + U['wp_fest'] * 10.0 + U['wp_tag']))) < 1e-12, 'Genauigkeit: was sich aufhebt, waechst mit der Wurzel der Tage, der Rest mit den Tagen')
    ck(abs(summe([dict(x, wp_tags=1.0)])['genau'] - summe([x])['genau'] - (1.0 - U['wp_fest'] * 10.0)) < 1e-12, 'macht eine Nachtabsenkung mehr aus, gilt sie')
    td = tempfile.mkdtemp()
    try:
        pf = os.path.join(td, 'kosten.csv')

        def ab(Z):
            with open(pf, 'w', newline='') as f:
                x = csv.DictWriter(f, KOPF_ROH, extrasaction='ignore'); x.writeheader(); x.writerows(Z)
            return anzeige(pf, {'kap_kwh': 10, 'eta': 0.9}, D0 + dt.timedelta(days=len(Z) // 96))
        a = ab(laden)
        ck(a['vergleich'] and a['noch'] == 0 and len(a['tage']) == 10 and a['summe']['n'] == 10 and a['summe']['m'] == 10 and a['verg_ct'] == 8.0 and a['luecken'] == 0 and a['grund'] is None, 'Anzeige: Tage, Summen, Vergleich', a['summe'])
        ck(abs(a['summe']['ohne'] - a['summe']['ist_m'] - a['summe']['akku']) < 0.02 and 0.2 < a['summe']['genau'] < 1.0 and a['summe']['wp'] is None, 'Summe: ohne = gezahlt + gespart, mit Genauigkeit', a['summe'])
        a = ab(welt(4, 'A', pr)); ck(not a['vergleich'] and a['noch'] == 3, 'vor sieben Tagen kein Vergleich, aber wie lange noch', a['noch'])
        a = ab(welt(10)); ck(not a['vergleich'] and a['noch'] is None and a['summe']['m'] == 0 and a['summe']['ist'] == round(sum(x['ist'] for x in lauf(welt(10))), 2), 'die App stellt nichts: nur die Kosten', a['summe'])
        a = ab([z for z in welt(10) if '2026-12-05' not in z['viertel']] + [{}] * 96); ck(a['luecken'] == 1 and a['summe']['n'] == 9, 'ein fehlender Tag wird genannt', (a['luecken'], a['summe']))
        a = ab([dict(z, wp='') for z in welt(10, 'W', kap=0)]); ck(a['fehlt'] == ['waermepumpe'] and a['noch'] is None and not a['vergleich'], 'Waermepumpe ohne Stromzaehler: das sagen, nicht ewig herunterzaehlen', (a['noch'], a['fehlt']))
        a = ab([dict(z, wp='') for z in welt(10, 'AW', pr)]); ck(a['fehlt'] == ['waermepumpe'] and a['vergleich'] and a['summe']['wp'] is None and a['summe']['wp_fehlt'] == 10, 'der Akku wird trotzdem verglichen', (a['noch'], a['fehlt'], a['summe']))
        a = ab(welt(10, 'AW', pr, soc='')); ck(a['fehlt'] == ['hausakku'] and a['noch'] is None, 'Hausakku ohne Ladestand: gar kein Vergleich, und das steht da', (a['noch'], a['fehlt']))
        # Zweitpruefer 23.12.: am Standort ohne Angabe der Groesse stand dort, die Messwerte fehlten
        still = dict(sonne=lambda h: 0.0, regel=lambda *a: 0.0)
        X = []
        for tage_ in (1, 2, 10):
            ab(welt(tage_, 'A', **still)); X.append(anzeige(pf, None, D0 + dt.timedelta(days=tage_)))
        ck(all((a['fehlt'], a['noch'], a['vergleich']) == (['akku_groesse'], None, False) for a in X), 'niemand kennt die Groesse des Akkus, und er bewegt sich kaum: das steht da, nicht fehlende Messwerte', [(a['fehlt'], a['noch']) for a in X])
        a = ab(welt(10, 'A', **still)); ck(a['fehlt'] == [] and a['vergleich'], 'mit ihr geht der Vergleich', (a['fehlt'], a['noch']))
        ab(welt(3, 'A', soc='')); a = anzeige(pf, None, D0 + dt.timedelta(days=3)); ck(a['fehlt'] == ['hausakku'], 'kommt der Ladestand nicht an, fehlt der, nicht die Groesse', a['fehlt'])
        ab(welt(3, '', **still)); a = anzeige(pf, None, D0 + dt.timedelta(days=3)); ck(a['fehlt'] == [] and a['noch'] is None, 'stellt die App nichts, fehlt auch nichts', a['fehlt'])
        os.makedirs(os.path.join(td, 'modell'))
        X = []
        for t in ('{"parameter": {"entlade_faktor": {"kap_kwh": 19.68, "wert": 0.8}}}', '{"parameter": {"entlade_faktor": {"kap_kwh": null}}}', '{"parameter": {"entlade_faktor": {"kap_kwh": 0}}}', '{"parameter": []}', '[]', '{'):
            with open(os.path.join(td, KAP_REL), 'w') as f:
                f.write(t)
            X.append(kap_lesen(td))
        ck(X == [19.68] + [None] * 5 and kap_lesen(os.path.join(td, 'x')) is None, 'die Groesse aus dem Lernkern; ohne sie None, nie ein Fehler', X)
        a = ab(zu(welt(10, 'A', sonne=hell))); ck(a['null'] is True and a['noch'] is None and not a['vergleich'] and a['fehlt'] == [] and not ab(zu(welt(10, '', sonne=hell)))['null'], 'Nulleinspeisung steht auf der Seite, wenn die App etwas stellt', a)
        a = ab(welt(2, 'A', soc='')); ck(a['fehlt'] == [] and a['noch'] == 7, 'zwei schlechte Tage sind noch kein Befund', (a['noch'], a['fehlt']))
        ab(welt(10, 'A', pr)); a = [anzeige(pf, None, D0 + dt.timedelta(days=k))['luecken'] for k in (10, 11, 12)]; ck(a == [0, 0, 1], 'gestern fehlt nicht, bevor der Lauf am Vormittag es geholt hat', a)
        a = ab(welt(8, 'A', pr, verg_ct=lambda q: 0.0 if q % 96 > 90 else 8.0)); ck(a['verg_ct'] == 8.0, 'genannt ist die normale Verguetung, auch wenn sie zuletzt null war', a['verg_ct'])
        a = ab(welt(8, 'A', pr, verg_ang='1')); ck(a['verg_ang'] is True and not ab(welt(8, 'A', pr))['verg_ang'] and a['min_pct'] == 5, 'angenommene Verguetung ist gekennzeichnet, der Boden des gedachten Akkus genannt', (a['verg_ang'], a['min_pct']))
        ck(anzeige(os.path.join(td, 'x'))['grund'] == 'noch kein ganzer Tag gemessen', 'ohne Datei ein Satz, kein Fehler')
        open(pf, 'wb').write(b'viertel,preis_ct\n\xff\xfe,1\n' + b'9' * 200000); ck(anzeige(pf)['tage'] == [], 'eine kaputte Datei ist leer, kein Fehler')
        json.dumps(ab(laden), allow_nan=False)
        open(pf, 'w').write('2026-12-01T00:00+01:00,30,8,0,0,0,0,0,50,,A\n' * 3); ck(roh_lesen(pf) == [], 'ohne Kopfzeile keine Zeilen, sonst stuende die Anzeige fuer immer still')
        # KOSTEN_JAHR_V1: Tage, die bleiben, Monate, Jahr
        pt = os.path.join(td, 'kosten_tage.csv'); lang = welt(60, 'AW', pr, wp=w); h60 = D0 + dt.timedelta(days=60)
        L = lauf(lang, A); D = dauer({}, L, h60); tage_schreiben(pt, D); E = tage_lesen(pt)
        ck(list(E) == [x['d'] for x in L] and all(E[x['d']][k] == x[k] or abs(E[x['d']][k] - x[k]) < 1e-4 for x in L for k in KOPF_TAG[1:-2]) and {x['stellt'] for x in E.values()} == {'AW'}, 'ein Tag kommt aus der Datei, wie er hineinging', list(E.items())[:1])
        ck(tage_lesen(os.path.join(td, 'x')) == {} and abs(summe(list(E.values()))['genau'] - summe(L)['genau']) < 1e-3, 'ohne Datei keine Tage; auch die Genauigkeit geht aus der Datei hervor')
        neu = [dict(x, akku=9.0) for x in L]; F = dauer(E, neu, h60); f = [d for d in F if F[d]['akku'] == 9.0]
        ck(len(f) == FEST_TAGE and f[0] == (h60 - dt.timedelta(days=FEST_TAGE)).isoformat(), 'was aelter ist als FEST_TAGE, steht fest', (len(f), f[:1]))
        ck(all(x['akku'] == 9.0 for x in dauer({d: dict(x, rechnung='0') for d, x in E.items()}, neu, h60).values()), 'rechnet die App anders, gilt das, soweit es Rohwerte gibt')
        ck(dauer({d: dict(x, ohne=None) for d, x in E.items()}, L, h60)['2026-12-01']['ohne'] == L[0]['ohne'], 'ein Vergleich, der erst spaeter geht, kommt nach')
        ck(dauer(E, [dict(x, ohne=None) for x in L], h60)['2026-12-01']['ohne'] == E['2026-12-01']['ohne'], 'ein Vergleich, der feststeht, geht nicht verloren')
        ck(list(dauer(E, L[-5:], h60)) == list(dauer(E, [], dt.date(1970, 1, 1))) == list(E), 'Tage ohne Rohwerte bleiben, auch wenn die Uhr falsch geht')
        with open(pt, 'a') as f:
            f.write('2026-02-30,1,,,,,,,1,1,0,0,0,,,,1\nx\n"2026-10-01,1,,,,,,,1,1,0,0,0,,,,1\n2026-11-30,,,,,,,,1,1,0,0,0,,,,1\n2026-11-29,1,,,,,,,0,0,0,0,0,,,,1\n')
        ck(sorted(set(tage_lesen(pt)) - set(E)) == ['2026-11-29'], 'kaputte Zeilen fallen weg, auch ein verirrtes Anfuehrungszeichen kostet nur seine')
        for t in (b'', b'viertel,preis_ct\n1,2\n', b'\xff\xfe\x00'):
            open(pt, 'wb').write(t)
            try:
                X = tage_lesen(pt)
            except ValueError:
                X = None
            ck(X is None, 'keine Tagesdatei: das sagen, statt sie fuer leer zu halten', X)
        x = {'d': '', 'ist': 1.0, 'ohne': 1.5, 'akku': 0.5, 'wp': None, 'bezug': 4.0, 'einsp': 1.0, 'wp_kwh': 0.0, 'wp_tags': 0.0, 'um': 0.0, 'stellt': 'A', 'rechnung': '1'}; frei = dict(x, ohne=None, akku=None, stellt=''); aus_ = dict(frei, stellt='A')
        bau = lambda ab_, n_, y=x: {(ab_ + dt.timedelta(days=i)).isoformat(): dict(y, d=(ab_ + dt.timedelta(days=i)).isoformat()) for i in range(n_)}
        ck(monate(bau(dt.date(2026, 12, 1), 31), dt.date(2027, 1, 1)) == ([], None), 'ein einziger Monat steht schon in den Tagen')
        M, J = monate(bau(dt.date(2026, 12, 1), 34), dt.date(2027, 1, 4))
        ge = lambda y, n_: round(summe([y] * n_)['genau'], 2)
        ck(M == [{'d': '2026-12', 'n': 31, 'ist': 31.0, 'ohne': 46.5, 'genau': ge(x, 31), 'bezug': 124.0, 'einsp': 31.0}, {'d': '2027-01', 'n': 3, 'ist': 3.0, 'ohne': None, 'genau': None, 'bezug': 12.0, 'einsp': 3.0}]
           and J == {'n': 34, 'ist': 34.0, 'm': 34, 'ist_m': 34.0, 'ohne': 51.0, 'akku': 17.0, 'wp': None, 'geraete': None, 'auto': None, 'wasser': None, 'genau': ge(x, 34), 'wp_fehlt': 0, 'vergleich': True}, 'Monate und Jahr; drei Tage sind noch kein Vergleich', (M, J))
        mix = lambda y, n_: monate(dict(bau(dt.date(2026, 12, 1), 34), **bau(dt.date(2026, 12, 1), n_, y)), dt.date(2027, 1, 4))
        M, J = mix(frei, 10)
        ck((M[0]['ohne'], M[0]['genau']) == (41.5, ge(x, 21)) and (J['n'], J['m'], J['ist_m'], J['ohne'], J['genau']) == (34, 24, 24.0, 36.0, ge(x, 24)), 'hat die App nichts gestellt, waere der Tag ohne sie derselbe; die Summe vergleicht nur Tage mit Vergleich', (M[0], J))
        ck(mix(dict(x, stellt='AW'), 10)[1]['wp_fehlt'] == 10 and mix(dict(x, stellt='AW', wp=0.1), 10)[1]['wp_fehlt'] == mix(dict(aus_, stellt='AW'), 10)[1]['wp_fehlt'] == 0, 'an wie vielen verglichenen Tagen die Waermepumpe fehlt')
        M, J = mix(aus_, OFFEN_MAX); m2, j2 = mix(aus_, OFFEN_MAX + 1)
        ck(M[0]['ohne'] == 45.0 and m2[0]['ohne'] is None and m2[0]['ist'] == 31.0 and (j2['m'], j2['ohne'], j2['ist_m']) == (30, 45.0, 30.0), 'gestellt, aber nicht vergleichbar: ab vier Tagen bekommt der Monat keinen Vergleich', (M[0], m2[0], j2))
        M, J = monate(bau(dt.date(2025, 1, 1), 740), dt.date(2027, 1, 4))
        ck([z['d'] for z in M] == ['2026-%02d' % k for k in range(2, 13)] + ['2027-01'] and J['n'] == 337, 'zwoelf Monate mit dem laufenden, heute und spaeter zaehlen nicht', ([z['d'] for z in M], J['n']))
        ck(monate(bau(dt.date(2026, 11, 1), 40, frei), dt.date(2026, 12, 11))[1]['vergleich'] is False, 'die App stellt nichts: Monate ja, Vergleich nein')
        ab(welt(34, 'A', pr)); tage_schreiben(pt, bau(dt.date(2026, 10, 1), 61)); a = anzeige(pf, A, D0 + dt.timedelta(days=34))
        ck([z['d'] for z in a['monate']] == ['2026-10', '2026-11', '2026-12', '2027-01'] and a['jahr']['n'] == 95 and a['monate'][0]['ohne'] == 46.5 and len(a['tage']) == 30, 'Anzeige: aeltere Tage aus der Datei, juengere aus den Rohwerten', a['monate'])
        open(pt, 'w').write('x'); a = anzeige(pf, A, D0 + dt.timedelta(days=34)); ck([z['d'] for z in a['monate']] == ['2026-12', '2027-01'], 'eine kaputte Tagesdatei kostet nur die alten Monate', a['monate'])
        tage_schreiben(pt, bau(dt.date(2026, 10, 1), 61)); a = [anzeige(p_, A, D0 + dt.timedelta(days=80)) for p_ in (pf, os.path.join(td, 'weg.csv'))]
        ck(all(y['tage'] == [] and y['grund'] for y in a) and [len(y['monate']) for y in a] == [4, 2] and a[1]['jahr']['n'] == 61, 'dreissig Tage nichts gemessen: die Monate bleiben', [(y['monate'], y['grund']) for y in a])
        os.remove(pt); json.dumps(a, allow_nan=False)
        kw = {'kap_kwh': None, 'wirkungsgrad_pct': 90.0, 'floor_pct': 12.0, 'lade_kw': 5.0}
        with open(os.path.join(td, KAP_REL), 'w') as f:
            f.write('{"parameter": {"entlade_faktor": {"kap_kwh": 19.68}}}')
        ck(angaben(lambda p, k: kw[k], td) == {'kap_kwh': 19.68, 'eta': 0.9, 'lade_kw': 5.0, 'entlade_kw': None, 'min_pct': 12.0, 'max_pct': None}, 'Angaben zum Hausakku: was fehlt oder nicht zu lesen ist, ist None', angaben(lambda p, k: kw[k], td))
        # AUTARK_V1
        au = lambda Z, heute=None: autark(ordnen(Z), heute or D0 + dt.timedelta(days=len(Z) // 96))
        pv = lambda q: 0.5 if 10 <= q / 4.0 % 24 < 14 else 0.0
        r_ = au(welt(10, kap=0, pv=pv, laden='', entladen=''))   # Verbrauch 9,6 kWh am Tag, davon 1,6 mittags aus der Sonne
        ck(r_ == {'pct': 16.7, 'tage': 10, 'bezug': 80.0, 'akku': False, 'noch': 0}, 'Autarkie ohne Hausakku', r_)
        netz = welt(10, 'A', pr, regel=schlau, pv=pv); r_ = au(netz); tag = [au(netz[i * 96:i * 96 + 96], D0 + dt.timedelta(days=i + 1)) for i in range(3)]
        ck(r_['akku'] and abs(r_['pct'] - 100.0 * (1 - sum(z['bezug'] for z in netz) / sum(z['bezug'] - z['einsp'] + pv(i) - z['laden'] + z['entladen'] for i, z in enumerate(netz)))) < 0.06, 'mit Hausakku: Laden und Entladen gehoeren in den Verbrauch', r_)
        ck(all(x['pct'] is None and x['noch'] == TAGE_MIN - 1 for x in tag), 'ein einzelner Tag sagt nichts: der Akku kann nachts aus dem Netz geladen haben', tag)
        ck(au(welt(10, kap=0)) is None and au(welt(10, kap=0, pv=lambda q: 0.0, laden='', entladen='')) is None and autark({}, D0) is None, 'PV nicht gemessen oder ohne Ertrag, oder noch kein Tag: keine Autarkie')
        ck(au(welt(10, kap=0, pv=pv), D0 + dt.timedelta(days=18)) is None, 'seit einer Woche nichts gemessen: keine Autarkie von frueher')
        ck(au(welt(10, kap=0, pv=pv, preis_ct=''))['pct'] is not None, 'ohne Preis geht die Autarkie trotzdem')
        ck(au(welt(8, kap=0, pv=pv, bezug=lambda q: '' if q < 5 else 0.1, laden='', entladen=''))['tage'] == 7, 'ein Tag mit Loechern zaehlt nicht')
        nacht = lambda q: 0.01 if q / 4.0 % 24 in (9.75, 14.0) else 0.5 if 10 <= q / 4.0 % 24 < 14 else ''
        r_ = au(welt(10, kap=0, pv=nacht, laden='', entladen='')); ck(r_ is not None and r_['tage'] == 10 and abs(r_['pct'] - 16.7) < 0.5, 'ein Wechselrichter, der nachts nichts meldet, zaehlt trotzdem', r_)
        ck(au(welt(10, kap=0, pv=lambda q: 0.5 if 10 <= q / 4.0 % 24 < 14 else '', laden='', entladen='')) is None, 'bricht die PV mitten im Ertrag ab, fehlt der Tag')
        weg_ = lambda q: '' if q >= 96 * 9 and 8.75 <= q / 4.0 % 24 < 16.25 else pv(q)
        ck(au(welt(10, kap=0, pv=weg_, laden='', entladen=''))['tage'] == 9, 'faellt die PV von frueh bis abends aus, zaehlt der Tag nicht als sonnenlos')
        rand = [au(welt(10, kap=0, laden='', entladen='', pv=lambda q, a=a, b=b: '' if q >= 96 * 9 and a <= q / 4.0 % 24 < b else pv(q)))['tage'] for a, b in ((8.75, 24), (0, 16.25))]
        ck(rand == [9, 9], 'auch nicht, wenn der Ausfall bis Mitternacht reicht oder ab Mitternacht dauert', rand)
        ck(au(welt(20, kap=0, pv=pv, bezug=lambda q: '' if q // 96 % 5 and q % 96 < 5 else 0.1, laden='', entladen='')) is None, 'eine Messung voller Luecken verspricht nicht jeden Tag einen Wert fuer morgen')
        ab(welt(10, kap=0, pv=pv)); ck(anzeige(pf, None, D0 + dt.timedelta(days=10))['autark']['tage'] == 10 and anzeige(os.path.join(td, 'weg.csv'), None, D0)['autark'] is None, 'die Seite bekommt sie mit den Kosten')
        t0 = time.monotonic(); ab(welt(TAGE_MAX, 'AW', pr, wp=w)); t0 = time.monotonic() - t0
        ck(t0 < 8.0, 'vier Monate rechnen dauert %.1f s' % t0, t0)
    finally:
        shutil.rmtree(td, ignore_errors=True)
    print('SELBSTTEST %s: %d ok / %d FEHL' % (FASSUNG, n[0], n[1]))
    return 1 if n[1] else 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv or '--selftest' in sys.argv else 2)
