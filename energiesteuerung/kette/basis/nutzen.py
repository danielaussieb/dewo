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


def _stuecke(P, K):
    """HUB_SPRUNG_V1: ein lueckenloser Tag [(Ladestand oder None, kWh hinein, kWh heraus)] -> die Stuecke zwischen zwei Spruengen des Ladestands: dort hat der Akku ihn neu bestimmt, und was ein
    Sprung ueberbrueckt, ist kein Hub. Ein Sprung (_sprung) ist es nur, wenn die Anzeige sich dabei von dem entfernt, was seit Beginn des Stuecks floss. Naehert sie sich, holt sie nur nach:
    viele Akkus melden ihren Ladestand spaet oder selten. Steht sie still, waehrend Strom fliesst (sie zeigt schon voll), ist es auch keiner."""
    out, X, w, a, l, e = [], [], None, 0.0, 0.0, 0.0   # w: letzter Ladestand, a: so weit liegt er ueber dem, was seit Beginn des Stuecks floss, l, e: Strom seit w
    for x in P:
        l, e = l + x[1], e + x[2]
        if x[0] is not None:
            d = 0.0 if w is None else x[0] - w - l / K['rein'] + e / K['raus']
            if w is not None and abs(x[0] - w) > OHNE_STROM_PCT and abs(a + d) > abs(a) and _sprung({'laden': l, 'entladen': e}, d, K):
                out.append(X); X, a, d = [], 0.0, 0.0
                x = (x[0], 0.0, 0.0)   # was im Sprung floss, zaehlt nirgends
            w, a, l, e = x[0], a + d, 0.0, 0.0
        X.append(x)
    return out + [X]


def _huebe(T, K=None):
    """Der Hausakku aus seinen Zaehlern -> ([(Hub des Ladestands, [(kWh hinein, kWh heraus) je Viertelstunde])] der letzten HUB_LETZTE lueckenlosen Tage ab HUB_PCT, (Aenderung des Ladestands, kWh hinein,
    kWh heraus) ueber alle Zeit ohne Luecke). K: {rein, raus}, soweit bekannt: dann zaehlt von jedem Tag nur das Stueck mit dem groessten Hub zwischen zwei Spruengen (_stuecke)."""
    H, ges, v, ab = [], [0.0, 0.0, 0.0], None, None   # v: letzter Ladestand, ab: der am Anfang dieses Stuecks
    for d in T:
        P = [(v, 0.0, 0.0)]
        for z in T[d]:
            if None in (z['laden'], z['entladen']):
                ges[0] += v - ab if None not in (v, ab) else 0.0
                P, v, ab = None, None, None
                continue
            if ab is not None:
                ges[1] += z['laden']; ges[2] += z['entladen']
            if P is not None:
                P.append((z['soc'], z['laden'], z['entladen']))
            if z['soc'] is not None:
                v = z['soc']; ab = v if ab is None else ab
        hub = lambda X: (lambda S: max(S) - min(S) if S else 0.0)([x[0] for x in X if x[0] is not None])
        X = max(_stuecke(P, K) if K else [P], key=hub) if P else []
        if hub(X) >= HUB_PCT:
            H.append((hub(X), [x[1:] for x in X]))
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
    ab = (A['kap_kwh'] or 0.0) / 100.0   # HUB_SPRUNG_V1: was ein Sprung ist, sagt erst die Groesse. Sie kommt zuerst aus den ganzen Tagen; Spruenge machen sie dort zu klein, ist sie viel zu klein, gilt zum Suchen die Angabe
    for _ in range(4):
        if len(H) >= HUB_N:   # sonst bleibt der Wert davor
            for _ in range(4):   # Groesse aus den Tagesspannen, Verluste aus dem, was in der ganzen Zeit hinein- und herausging
                r = _mitte([_spanne(F, eta) / x for x, F in H])
                if r > 0.0 and l >= FAHRT_PCT * r and l > ds * r and 0.65 < e / (l - ds * r) <= 1.02:
                    eta = min(1.0, e / (l - ds * r))
        if not r:
            break
        ab = ab if r < KAP_AB * ab else 0.0   # nur, wo der Wert sonst verworfen wuerde: eine etwas zu grosse Angabe liest ein Nachlaufen als Sprung
        H, ab = _huebe(T, {'rein': max(r, ab), 'raus': max(r, ab) * eta})[0], 0.0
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


def stellt_zuletzt(pf, heute):
    """HAETTE_BLEIBT_V1: hat die App am letzten gemessenen Tag vor heute Hausakku oder Waermepumpe wirklich gestellt (Spalte stellt)? Freigegeben allein heisst noch nichts: Bis zum ersten eigenen
    Befehl lief alles wie ohne sie, und mitapp.lauf rechnet nach derselben Regel weiter, was sie gespart haette.
    Fehlen Messtage (der letzte ist aelter als drei Tage), gilt die Freigabe. Wirft nie."""
    T = {d: Z for d, Z in ordnen(roh_lesen(pf)).items() if d < heute.isoformat()}
    return bool(T) and (max(T) < (heute - dt.timedelta(days=3)).isoformat() or any(z['stellt'] for z in T[max(T)]))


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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/nutzen_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'nutzen', name)


if __name__ == '__main__':
    sys.exit(__getattr__('selbsttest')() if '--selbsttest' in sys.argv or '--selftest' in sys.argv else 2)
