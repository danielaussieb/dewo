#!/usr/bin/env python3
# preisschild.py  --  PREISSCHILD_V1  --  Block 3, der Rechenkern.
#
# Reiner Rechenkern: fertige Reihe rein, Preisfelder raus.
# KEIN Netz, KEIN MQTT, KEIN HA, keine Modulebene-Aufrufe -> importierbar und trockentestbar.
# Spezifikation: claude/BLOCK3_PREISSCHILDER_SPEZIFIKATION.md
#
# Aufruf:  ~/wp/bin/python ~/preisschild.py --selftest
#          from preisschild import preisfelder
import sys

MARKER = "PREISSCHILD_V1"

PREIS_TIER1  = 0.105   # entgangene Einspeiseverguetung            [Doku]
PREIS_SPERRE = 9.99    # die harte Regel als Preis
P_WP_KWH     = 1.55    # Aufnahme der WP in einer vollen Stunde    [Datenblatt]
K_ZYK        = 0.05    # Zyklenkosten   [Betreiber 28.07.: "Physik zaehlt" -> N3]
# --- GUETE_QUELLE_V1 (01.09.2026): das Band steht NICHT mehr hier. Die eine
# Quelle ist input_number.pv_guete_p25 (MASTER 13b.8, P25 0,830 aus n=20);
# zeitreihe.py reicht sie als guete= herein. Ohne Uebergabe bleibt das Feld None.
GUETE_MIN, GUETE_MAX = 0.5, 1.2   # Plausibilitaetsband, wie im Floor-Regler

# ACHTUNG, der Fehler vom 30.07.: pool_kwh IST BEREITS die nutzbare Energie OBERHALB
# des Floor - zeitreihe.py Z75: "Pool P = nutzbare kWh OBERHALB Floor". Wer hier noch
# einmal eine Reserve abzieht, zieht doppelt ab. Der Fehler waere konservativ und
# deshalb unsichtbar geblieben. Gegenprobe 'reserve_doppelt' haelt ihn fest.


def _zahl(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def preisfelder(reihe, batt, preis_bis=None, preis_quelle=None,
                guete=None, _bug=None):
    """Preisschilder je Stunde aus der FERTIGEN Reihe (nach simuliere()).

    reihe: Liste Dicts mit export_kwh / pool_kwh / grid_kwh / preis.
    batt : braucht nur 'eta'. ('floor'/'kap' nur fuer die Gegenprobe.)
    Rueckgabe: Dict mit preis_wp[] und vier Skalaren. Aendert die Reihe NICHT.
    _bug : nur fuer die Gegenproben des Selbsttests. Im Betrieb immer None.
    """
    eta = batt.get('eta')
    if not _zahl(eta) or eta <= 0:
        raise ValueError("preisfelder: batt['eta'] fehlt oder ist unbrauchbar - "
                         "ein Opportunitaetspreis ohne Wirkungsgrad waere geraten")
    n = len(reihe)

    # max_nach[i] = teuerster Preis einer NETZSTUNDE nach i (j > i), sonst None.
    # Rueckwaerts in einem Durchgang: O(n), und der Rand i = n-1 faellt von selbst
    # auf None - dort gibt es kein "danach".
    max_nach = [None] * n
    lauf = None
    for i in range(n - 1, -1, -1):
        max_nach[i] = lauf
        g, p = reihe[i].get('grid_kwh'), reihe[i].get('preis')
        if _zahl(g) and g > 0 and _zahl(p):
            lauf = p if lauf is None else max(lauf, p)

    ge    = (lambda a, b: a > b) if _bug == 'grenze_strikt' else (lambda a, b: a >= b)
    sonst = PREIS_TIER1 if _bug == 'regel_weich' else PREIS_SPERRE

    preis_wp, luecken = [], []
    for i, r in enumerate(reihe):
        exp, pool, pr = r.get('export_kwh'), r.get('pool_kwh'), r.get('preis')
        fehlt = [k for k, v in (('export_kwh', exp), ('pool_kwh', pool), ('preis', pr))
                 if not _zahl(v)]
        if fehlt:
            luecken.append('%d:%s' % (i, '+'.join(fehlt)))

        mn = max_nach[i]
        if _bug == 'opp_ohne_boden':
            opp = (mn * eta - K_ZYK) if _zahl(mn) else 0.0
        else:
            opp = max(PREIS_TIER1, mn * eta - K_ZYK) if _zahl(mn) else PREIS_TIER1

        if _bug == 'reserve_doppelt':
            res = batt.get('floor', 0.0) / 100.0 * batt.get('kap', 0.0) * eta
            t2 = (pool - res) if _zahl(pool) else None
        else:
            t2 = pool

        # Reihenfolge ist Absicht: der negative Preis schlaegt ALLES, danach Tier 1,
        # dann Tier 2, und der Rest ist gesperrt. Ein fehlendes Feld faellt durch
        # bis zu 'sonst' - also in die TEURE Richtung, nie in die billige.
        if _zahl(pr) and pr < 0:
            v = pr
        elif _zahl(exp) and ge(exp, P_WP_KWH):
            v = PREIS_TIER1
        elif _zahl(t2) and ge(t2, P_WP_KWH):
            v = opp
        else:
            v = sonst
        preis_wp.append(round(float(v), 4))

    status = 'ok' if not luecken else ('LUECKEN %d/%d Stunden: %s'
                                       % (len(luecken), n, ' '.join(luecken[:8])))
    return {'preis_wp': preis_wp, 'preis_tier1': PREIS_TIER1,
            'guete': (round(float(guete), 4)
                      if _zahl(guete) and GUETE_MIN <= guete <= GUETE_MAX else None),
            'preis_bis': preis_bis,
            'preis_quelle': preis_quelle, 'preis_status': status, 'marker': MARKER}


# ============================================================================
# Selbsttest. Jede Gegenprobe baut EINEN Fehler wieder ein und verlangt, dass
# der zugehoerige Testpunkt FAELLT. Ein Test, den kein Bug umwerfen kann,
# prueft nichts.
# ============================================================================
BATT = {'eta': 0.864, 'floor': 15.0, 'kap': 19.68, 'deckel': 80.0, 'soc': 50.0}


def _s(exp=0.0, pool=0.0, grid=0.0, preis=0.30):
    return {'export_kwh': exp, 'pool_kwh': pool, 'grid_kwh': grid, 'preis': preis}


def _wp(reihe, bug=None, batt=None):
    return preisfelder(reihe, batt or BATT, _bug=bug)['preis_wp']


def _nah(a, b):
    return abs(a - b) < 1e-9


def _tests():
    # Netzstunde mit 0,40 EUR nach der Testsstunde -> opp = 0,40*0,864 - 0,05
    OPP = round(0.40 * 0.864 - 0.05, 4)
    return [
        ('Laenge stimmt',
         lambda b: len(_wp([_s(), _s(), _s()], b)) == 3),
        ('kein None im Array',
         lambda b: all(x is not None for x in _wp([_s(), _s(pool=9.0)], b))),
        ('harte Regel: kein Tier -> 9.99',
         lambda b: _nah(_wp([_s()], b)[0], 9.99)),
        ('Tier 1 reicht -> 0.105',
         lambda b: _nah(_wp([_s(exp=2.0)], b)[0], 0.105)),
        ('Grenzfall 1.54 reicht NICHT',
         lambda b: _nah(_wp([_s(exp=1.54)], b)[0], 9.99)),
        ('Grenzfall 1.55 reicht',
         lambda b: _nah(_wp([_s(exp=1.55)], b)[0], 0.105)),
        ('nur Tier 2 -> Opportunitaetspreis',
         lambda b: _nah(_wp([_s(pool=5.0), _s(grid=2.0, preis=0.40)], b)[0], OPP)),
        ('Tier 2 mit 1.54 reicht NICHT',
         lambda b: _nah(_wp([_s(pool=1.54), _s(grid=2.0, preis=0.40)], b)[0], 9.99)),
        ('opp-Untergrenze ohne Netzstunde',
         lambda b: _nah(_wp([_s(pool=5.0), _s(pool=5.0)], b)[0], 0.105)),
        ('letzte Stunde hat kein danach',
         lambda b: _nah(_wp([_s(grid=2.0, preis=0.40), _s(pool=5.0)], b)[1], 0.105)),
        ('negativer Preis schlaegt die Sperre',
         lambda b: _nah(_wp([_s(preis=-0.02)], b)[0], -0.02)),
        ('negativer Preis schlaegt Tier 1',
         lambda b: _nah(_wp([_s(exp=9.0, preis=-0.02)], b)[0], -0.02)),
        ('Array ist NICHT konstant',
         lambda b: len(set(_wp([_s(), _s(exp=2.0), _s(pool=5.0),
                                _s(grid=2.0, preis=0.40)], b))) > 1),
        ('fehlendes export_kwh -> 9.99, nicht 0.105',
         lambda b: _nah(_wp([{'pool_kwh': 0.0, 'grid_kwh': 0.0, 'preis': 0.30}], b)[0], 9.99)),
        ('fehlendes pool_kwh -> kein Tier 2',
         lambda b: _nah(_wp([{'export_kwh': 0.0, 'grid_kwh': 0.0, 'preis': 0.30}], b)[0], 9.99)),
        ('fehlender preis stuerzt nicht ab',
         lambda b: _nah(_wp([{'export_kwh': 0.0, 'pool_kwh': 0.0, 'grid_kwh': 0.0}], b)[0], 9.99)),
        # DER Fehler vom 30.07.: pool 2.0 liegt ueber P_WP_KWH und muss Tier 2 ausloesen.
        # Mit doppeltem Floor-Abzug (Reserve 2.55 kWh) wuerde daraus -0.55 -> 9.99.
        ('Floor wird NICHT doppelt abgezogen',
         lambda b: _nah(_wp([_s(pool=2.0), _s(grid=2.0, preis=0.40)], b)[0], OPP)),
    ]


def _status_tests():
    p = preisfelder([_s(), _s()], BATT)
    q = preisfelder([_s(), {'pool_kwh': 1.0}], BATT)
    return [
        ('status ok bei vollstaendiger Reihe', p['preis_status'] == 'ok'),
        ('status benennt die Luecke', q['preis_status'].startswith('LUECKEN')
                                      and 'export_kwh' in q['preis_status']),
        ('Skalare kommen mit', p['preis_tier1'] == 0.105),
        ('ohne Uebergabe KEIN Literal, sondern None', p['guete'] is None),
        ('uebergebene Guete kommt durch',
         preisfelder([_s()], BATT, guete=0.83)['guete'] == 0.83),
        ('unplausible Guete faellt auf None (83 statt 0.83)',
         preisfelder([_s()], BATT, guete=83.0)['guete'] is None),
        ('Marker gesetzt', p['marker'] == MARKER),
    ]


def _eta_test():
    try:
        preisfelder([_s()], {'floor': 15.0})
        return False              # kein stiller Fallback erlaubt
    except ValueError:
        return True


# Bug -> der Testpunkt, den er umwerfen MUSS
GEGENPROBEN = {
    'regel_weich':      'harte Regel: kein Tier -> 9.99',
    'grenze_strikt':    'Grenzfall 1.55 reicht',
    'opp_ohne_boden':   'opp-Untergrenze ohne Netzstunde',
    'reserve_doppelt':  'Floor wird NICHT doppelt abgezogen',
}


def selftest():
    p = f = 0

    def zeig(ok, name):
        nonlocal p, f
        if ok:
            p += 1
        else:
            f += 1
            print('  FEHL %s' % name)

    print('== SELFTEST %s ==' % MARKER)
    for name, fn in _tests():
        try:
            zeig(fn(None), name)
        except Exception as ex:
            zeig(False, '%s  (Ausnahme: %s)' % (name, ex))
    for name, ok in _status_tests():
        zeig(ok, name)
    zeig(_eta_test(), 'fehlendes eta -> harter Abbruch')

    print('-- Gegenproben: der Fehler wird eingebaut, der Test MUSS fallen --')
    tests = dict(_tests())
    for bug, ziel in GEGENPROBEN.items():
        try:
            haelt = tests[ziel](bug)
        except Exception:
            haelt = False
        # haelt == True hiesse: der Bug ist drin und der Test merkt es nicht.
        zeig(not haelt, "Gegenprobe '%s' wirft '%s' um" % (bug, ziel))

    print('SELFTEST %d/%d' % (p, p + f))
    return 0 if f == 0 else 1


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    print('%s - reiner Rechenkern, kein Live-Lauf. Nutze --selftest.' % MARKER)
