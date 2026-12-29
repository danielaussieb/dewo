# -*- coding: ascii -*-
# ---------------- FAHRPLAN_V1 (28.12.2026, doku BAU_2026-12-104 Stufe 5): Verbraucher mit eigener Rechnung in der gemeinsamen Rechnung ----------------
# Ein Geraet mit Regler, Temperatur und Frist (Warmwasser-Waermepumpe, Elektroboiler, spaeter jede Heizung) laesst sich nicht in ein paar gerade Zeilen fassen, ohne dass etwas verloren geht. Bis hierher
# plante es darum vorab, gegen geschaetzte Preise, und Akkus und Haushaltsgeraete nahmen das Ergebnis als feste Last. Jetzt verhandeln beide Seiten (basis/gemeinsam.py loese_mit): Die gemeinsame Rechnung sagt,
# was eine kWh in jedem Schritt wirklich kostet (Netz, Sonne, Akku, alle anderen Geraete), das Geraet antwortet mit seinem besten Plan dazu, gewaehlt wird der Mix, der das ganze Haus am wenigsten kostet.
# Der Plan von vorher steht immer mit zur Wahl.
# EIN NEUES GERAET mitrechnen lassen: in seinem Einplanen gem_geber_melden() rufen, sonst nichts. Es braucht nur zweierlei: seinen Plan von heute und eine Antwort auf Preise
#   ([ct je kWh] je Schritt S, None: so weit sieht das Haus nicht) -> None (kein brauchbarer Plan) oder {'kwh' [je Schritt S], 'eigen_eur' (was der Plan ausser dem Strom kostet: Starts, zu kalt, Frist, weniger der Rest im Speicher), ... was es selbst braucht}.
# Gerechnet wird in vt_14 (_gem_planen), zusammen mit den angemeldeten Haushaltsgeraeten. Rueckweg: sed -i 's/^GEMEINSAM_FAHRPLAN = True/GEMEINSAM_FAHRPLAN = False/' in diesem Teil.
GEMEINSAM_FAHRPLAN = True
GEM_FAHRPLAN_HEIZUNG = True   # auch die elektrischen Heizungen (basis/stromheizung.py) verhandeln mit. Rueckweg: False
GEM_FAHRPLAN_S = 8.0         # so lange darf das Verhandeln dauern
GEM_OFFEN_CT = 1.0           # so genau muss das ganze Haus am Ende gerechnet sein, sonst entscheidet der Zufall; darum dort luecke=1e-6 (1e-4 von 100 EUR in der Woche waere schon mehr)
GEM_UEBER_CT = 100.0         # so viel darf ein neuer Lauf einer Heizung mehr kosten je kWh, die er weniger ueber die Grenze am Hausanschluss zieht; aendert sich das Warmwasser im selben Zug, zaehlt beides zusammen
_GEM_GEBER = {}              # {Art: was gem_geber_melden bekam}; nur in diesem Lauf, nie im Mitschnitt


def gem_geber_weg(art):
    _GEM_GEBER.pop(art, None)


def gem_geber_melden(art, jetzt, S, geber, ohne_last, mit_last, waehlen, merken):
    """art: 'wasser', ...; S: [{'ab' (Ortszeit), 'h', 'ct', ...}] die Schritte, in denen diese Geraete rechnen; geber: [{'name', 'kw' (hoechste Aufnahme), 'plan' (wie 'antwort'), 'antwort': f(preise), 'S' (nur wenn das Geraet weniger Sonne vorfand als S sagt)}];
    ohne_last, mit_last: E['zusatz_last'] ohne und mit diesen Geraeten; waehlen({name: Plan}) -> (was in E kommt, Merker) oder None (so geht es zusammen nicht, der Plan von vorher bleibt); merken(Merker) schreibt ihn, wenn dieser Lauf schreibt."""
    _GEM_GEBER[art] = {'stand': jetzt, 'S': S, 'geber': geber, 'ohne_last': ohne_last, 'mit_last': mit_last, 'waehlen': waehlen, 'merken': merken}


def gem_geber_da(jetzt):
    """-> {Art: Meldung} dieses Laufs"""
    return {a: x for a, x in _GEM_GEBER.items() if x['stand'] == jetzt} if GEMEINSAM_FAHRPLAN else {}


def _gem_viertel(S, q0):
    """-> je Schritt von S die Viertel (0 = q0), die er deckt. Rein."""
    r = []
    for s in S:
        a = int(round((s['ab'].timestamp() - q0) / 900.0)); r.append(range(a, a + max(1, int(round(s['h'] * 4.0)))))
    return r


def gem_geber_bausteine(da, q0, dts):
    """-> [Geber fuer basis/gemeinsam.py loese_mit]: die Schritte des Geraets auf die des Hauses umgelegt und zurueck. Hinter dem Ende des Hauses gibt es keinen Preis (None), dort rechnet das Geraet wie fuer sich allein."""
    L = []; von = [k for k, d in enumerate(dts) for _ in range(max(1, int(round(d * 4.0))))]   # Viertel -> Schritt des Hauses
    for art in sorted(da):
        S = da[art]['S']; V = _gem_viertel(S, q0)

        def last(p, V=V):
            r = [0.0] * len(dts)
            for x, v in zip(p['kwh'], V):
                for j in v:
                    if x and 0 <= j < len(von): r[von[j]] += x / len(v)
            return r

        def preise(pr, V=V, S=S):
            r = []
            for s, v in zip(S, V):
                y = [pr[von[j]] for j in v if 0 <= j < len(von)]; r.append(sum(y) / len(y) if y else None)
            return r

        def hinten(p, V=V, S=S):   # Strom hinter dem Ende des Hauses kostet, was das Geraet selbst dafuer annahm: Sonne die Verguetung, der Rest den Preis
            eu = 100.0 * P['einspeisung_eur']; so = lambda x, s: min(x, s.get('pv', 0.0)); return sum(so(x, s) * (100.0 * s['verg'] if 'verg' in s else eu) + (x - so(x, s)) * s['ct'] for x, s, v in zip(p['kwh'], S, V) if x and v[0] >= len(von))
        for g in da[art]['geber']:
            plan = lambda p, last=last, hinten=hinten, S=g.get('S', S): None if p is None else {'last_kwh': last(p), 'ct': 100.0 * p['eigen_eur'] + hinten(p, S=S), 'plan': p}
            L.append({'name': (art, g['name']), 'plan': plan(g['plan']), 'antwort': lambda pr, g=g, plan=plan, preise=preise: plan(g['antwort'](preise(pr)))})
    return L


def gem_geber_platz(da, dts):
    """-> [kWh je Schritt], was sie zusammen hoechstens ziehen"""
    kw = sum(g['kw'] for x in da.values() for g in x['geber'])
    return [kw * d for d in dts]


def gem_geber_wahl(da, r):
    """-> {Art: {name: Plan}} aus der Loesung, nur Arten, in denen sich gegenueber heute etwas aendert"""
    w = {}
    for (art, name), p in (r.get('fahrplaene') or {}).items(): w.setdefault(art, {})[name] = p['plan']
    return {a: v for a, v in w.items() if any(v[g['name']] is not g['plan'] for g in da[a]['geber'])}


def gem_geber_ohne(E, da):
    """-> E['zusatz_last'] ohne den Strom dieser Geraete. Mehrere Arten: jede nimmt ihren eigenen Teil heraus."""
    r = dict(E.get('zusatz_last') or {})
    for x in da.values():
        mit = x['mit_last']
        for t in mit:
            r[t] = max(0.0, r.get(t, 0.0) - (mit[t] - x['ohne_last'].get(t, 0.0)))
    return r


def gem_geber_einsetzen(E, da, wahl):
    """-> was in E kommt: die Last der gewaehlten Plaene, die Auskunft der Geraete, dazu '_merken' [(schreiben, Merker)]"""
    n = {}; zus = dict(E.get('zusatz_last') or {}); m = []
    for a in sorted(wahl):
        x = da[a]; w = x['waehlen'](wahl[a])
        if w is None: wahl.pop(a); continue
        neu, M = w; nach = neu.pop('zusatz_last'); mit = x['mit_last']
        for t in set(mit) | set(nach): zus[t] = max(0.0, zus.get(t, 0.0) + nach.get(t, 0.0) - mit.get(t, 0.0))
        n.update(neu); m.append((lambda M, x=x, nach=nach, p=wahl[a]: _gem_geber_gilt(x, nach, p, M), M))
    return dict(n, zusatz_last=zus, _merken=m) if m else {}


def _gem_geber_gilt(x, nach, plaene, M):
    """die Wahl gilt: der Merker wird geschrieben, und wer denselben Eingang noch einmal rechnet, geht von diesen Plaenen aus"""
    x['mit_last'] = nach
    for g in x['geber']: g['plan'] = plaene[g['name']]
    x['merken'](M)


def _gem_woche_mit(W, geber, plaene):
    """-> die Reihe hinter dem Plan (_gem_wochenreihe), dazu der Strom dieser Plaene; ct = was die Geraete selbst dazu angeben"""
    L = [plaene.get(g['name'], g['plan']) for g in geber]
    return [(w[0], w[1], w[2] + sum(p['last_kwh'][N + i] for p in L), w[3]) for i, w in enumerate(W)], sum(p['ct'] for p in L)


def gem_geber_nutzen(E, neu, alt, W, geber):
    """GANZER_PLAN_V1: neu, alt = (E, Plan aus der Suche, {Name: Plan des Geraets wie in loese_mit, wo er nicht der von vorher ist}) -> um so viele ct ist das ganze Haus mit den neuen Laeufen guenstiger, oder warum das nicht
    feststeht: keine Zeit, die Akkus gehen nicht auf, mehr Strom ueber die Grenze am Hausanschluss als vorher. Netz, Sonne und Akkus rechnet die gemeinsame Rechnung ueber die ganze Woche (W, auf beiden Seiten dieselbe
    Waermepumpe hinter dem Plan), Waermepumpe, Holz, Puffer und offene Ladung zaehlen wie in bewerte(), dazu, was die Geraete selbst angeben. Der Rest in Puffer und Akku ist auf beiden Seiten gleich viel wert: so viel wie im Plan
    von vorher (jede Suche schaetzt diesen Wert neu)."""
    from basis import anschluss as _an
    r = []; ab = time.time(); ak = E.get('anschluss_last_kw'); kern = _gem_kern(); wert = ('akku_ende_eur', 'waerme_ende_eur'); we = {k: E[k] for k in wert if k in E}
    for E_, plan, plaene in (neu, alt):
        rest = gem_rest(E, GEM_ZEIT_S, GEM_AKKU_S)
        if rest < max(1.0, 1.5 * (time.time() - ab)): return 'RUECKFALL: Zeit: das ganze Haus nicht verglichen'   # der zweite Durchgang dauert so lange wie der erste
        B_ = dict({k: v for k, v in E_.items() if k not in wert}, **we); W_, ct = _gem_woche_mit(W, geber, plaene); haus, _d = _gem_haus(B_, plan, W=W_); x = kern.loese(haus, zeit_s=rest, luecke_ct=GEM_LUECKE_CT, luecke=1e-6)
        if x['status'] == 'OK' and ak is not None: x = _gem_anschluss(E, haus, x, kern, GEM_AKKU_S, 1e-6)[0]
        if x['status'] != 'OK': return 'RUECKFALL: die Akkus gehen nicht auf'
        if x['offen_ct'] > GEM_OFFEN_CT: return 'RUECKFALL: Zeit: das ganze Haus nur ungefaehr gerechnet'
        null = [0.0] * N; ohne = dict(plan, R=dict(plan['R'], netz=null, export=null, wp_akku=null, soc=null))   # alles ausser dem Strom
        r.append((x['ct'] + ct + 100.0 * bewerte(B_, ohne)[0], 0.0 if ak is None else sum(max(0.0, y - _an.plan_kw(ak) * DT_H) for y in x['netz'][:N])))
    if r[0][1] > r[1][1] + 0.05: return 'ueber der Grenze am Hausanschluss'
    d = r[1][0] - r[0][0]; weniger = r[1][1] - r[0][1]
    if d > 0.0 or weniger <= 0.05 or d + GEM_UEBER_CT * weniger <= 0.0 or not any(k[0] == 'heizung' for k in neu[2]): return round(d, 2)
    E.get('_gem_lage', {})['teurer_ct'] = round(-d, 2); return 0.01   # etwas teurer, aber es passt besser durch den Hausanschluss: sonst schaltete der Treiber die Heizung dort ab, und die Waerme fehlte


def gem_geber_auskunft(r, wahl, nutzen=None):
    """nur fuer den Mitschnitt und die Fehlersuche: was die gemeinsame Rechnung gegenueber dem Plan von vorher spart, am ganzen Haus nachgerechnet (gem_geber_nutzen)"""
    f = r.get('geber_fehler') or {}; return {'status': (nutzen if isinstance(nutzen, str) and nutzen.startswith(('RUECKFALL', 'FEHLER')) else 'OK') if not f else ('FEHLER: ' + '; '.join('%s: %s' % (n[1], t) for n, t in sorted(f.items())))[:200], 'geaendert': sorted(wahl), 'spart_ct': nutzen if wahl else 0.0, 'runden': r['runden'], 'zeit_s': r['zeit_s']}
