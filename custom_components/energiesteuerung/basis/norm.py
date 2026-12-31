# -*- coding: ascii -*-
"""basis.norm -- NORM_V1 (20.12.2026, Thread "Eingaenge universell normieren", Schnittstelle doku claude/BAU_2026-12-70_NORMIERUNG.md).

Eine Rolle des Katalogs hat EINE Katalogform (Einheit, Vorzeichen, eine Zahl). Liefert die Entity des Standorts eine andere Form (kW statt W,
Bezug und Einspeisung getrennt, mehrere Wechselrichter, Gesamtzaehler statt Tageswert, umgekehrtes Vorzeichen), traegt anlage.json eine
Normierung und die Rolle zeigt auf die abgeleitete Entity sensor.es_norm_<schluessel> (norm_eid). Hier wird sie gerechnet -- an EINER Stelle:
Lesetor (GET /api/states, Liste, /api/history), basis.anlage (normiere_zustaende/normiere_reihen fuer Leser ohne Tor) und die Integration
(Vorschau in der Einrichtung) rufen dieselben Funktionen.

Rein: nur Standardbibliothek, kein Netz, keine Datei, keine Uhr (Zeiten kommen als Argument). Wirft nie aus zustand()/reihe(): was nicht
passt, ergibt den Zustand 'unavailable' mit einem Satz in attributes.grund (nie ein geratener Wert, nie 0 als Ersatz).

Form je Rolle (anlage.json normierung.<schluessel>), genau EINE Quellform:
  {"quelle": eid} . {"summe": [eid, eid, ...]} (>= 2) . {"paar": [plus, minus]} (Wert = plus - minus)
dazu wahlweise "einheit" (Einheit der Quelle(n), geht vor unit_of_measurement), "umkehren": true, "nur": "plus"|"minus",
"gedreht": [eid, ...] (Quellen der summe, die andersherum zaehlen, RICHTUNG_V1), "zaehler": "tag" (Gesamtzaehler -> Wert seit 00:00 Ortszeit; braucht den Stand um Mitternacht, siehe zustand(basis=...)).

ATTRIBUT_V1 (22.12.2026, Boiler und Thermostate, die ihre Temperatur nur als Zusatzangabe nennen): {"quelle": "water_heater.x", "attribut": "current_temperature",
"einheit": "\\u00b0C"} -- der Wert ist die Zusatzangabe, nicht der Zustand ("eco", "off" sind gueltig). Nur water_heater und climate, nur Temperaturen; die Einheit steht in der Form,
weil diese Entities keine nennen. Eine Zusatzangabe bewegt in Home Assistant nur last_updated; der Verlauf braucht die Attribute jedes Punkts.

Rueckweg: Schalter NORM in basis/anlage.py auf False (dann gilt keine Normierung; ent() wie vor NORM_V1).
"""
import datetime as _dt
import functools
import math
import re
import unicodedata

FASSUNG = 'NORM_V1'
PRAEFIX = 'sensor.es_norm_'
QUELLFORMEN = ('quelle', 'summe', 'paar')
SCHLUESSEL = QUELLFORMEN + ('einheit', 'umkehren', 'gedreht', 'nur', 'zaehler', 'attribut')
LISTE_SUMME = ('wp.el_w',)   # LISTE_NORM_V1: liste_summe
LISTE_NORM = True   # LISTE_NORM_V1 (23.12.2026, Pruefbericht B13: Vitocal misst ihre Stromaufnahme nur in kW) -- Rueckweg: sed -i 's/^LISTE_NORM = True/LISTE_NORM = False/' basis/norm.py
ATTRIBUT = True   # ATTRIBUT_V1 -- Rueckweg: sed -i 's/^ATTRIBUT = True/ATTRIBUT = False/' basis/norm.py (dann gibt es weder Vorschlag noch Wert daraus)
ATTRIBUTE = {'current_temperature': 'temperatur'}   # Zusatzangabe -> Groesse
ATTRIBUT_DOMAENEN = ('water_heater', 'climate')
ZUSTAND_SCHLUESSEL = ('quelle', 'an_wenn', 'an_wenn_text', 'einheit')   # ZUSTAND_V1: an/aus aus einer Zahl oder einem Text (wp.verdichter aus Hz, %, W, Text)
OPS = ('>', '>=', '<', '<=', '==', '!=')
# REIHE_V1 (Schnittstelle fuer die Threads Preis/Prognose, doku BAU_2026-12-70 par. 2a): eine Form mit "reihe" rechnet nicht hier, sondern im
# Modul der Reihe: normiert(zustaende, form, eintrag, jetzt, tz, kennwerte) -> {state, attributes} und pruefe_form(schluessel, form, eintrag) -> [..].
REIHEN = {'preis': 'preis_quelle', 'pv': 'pv_quelle', 'pv_tag': 'pv_quelle'}


def _reihe_modul(art):
    """REIHE_V1: -> das Modul der Reihe (liegt neben dieser Datei) oder None."""
    n = REIHEN.get(art)
    if n is None:
        return None
    try:
        import importlib
        import sys
        if __package__:
            if sys.modules.get(__package__ + '.' + n) is not None:   # schon geladen: Home Assistant meldet sonst jeden Aufruf aus der Ereignisschleife als blockierend
                return sys.modules[__package__ + '.' + n]
            try:
                return importlib.import_module('.' + n, __package__)
            except ImportError:
                pass
        # REIHE_PFAD_V1 (Preis/PV-Paket): ohne Paket (Verteiler/Gates laden anlage.py und damit norm.py per Pfad) die Datei neben dieser laden --
        # ein blosses import_module(n) fand sie nur, wenn basis/ zufaellig in sys.path stand
        import importlib.util as _ilu
        import os
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), n + '.py')
        m = sys.modules.get('es_basis_' + n)
        if m is not None and getattr(m, '__file__', None) == p:
            return m
        if not os.path.isfile(p):
            return None
        sp = _ilu.spec_from_file_location('es_basis_' + n, p)
        m = _ilu.module_from_spec(sp)
        sys.modules['es_basis_' + n] = m
        sp.loader.exec_module(m)
        return m
    except Exception:   # noqa: BLE001   ein kaputtes Modul ist "fehlt" (pruefe_form nennt es), nie ein Absturz
        return None
NACHKOMMA = 6

# Einheit -> (Dimension, Faktor, Versatz): Wert in der Grundeinheit = wert * Faktor + Versatz. Grundeinheiten: W, kWh, ct/kWh, C, %, s.
EINHEITEN = {
    'W': ('leistung', 1.0, 0.0), 'kW': ('leistung', 1000.0, 0.0), 'MW': ('leistung', 1e6, 0.0),
    'Wh': ('energie', 0.001, 0.0), 'kWh': ('energie', 1.0, 0.0), 'MWh': ('energie', 1000.0, 0.0),
    'ct/kWh': ('preis', 1.0, 0.0), 'EUR/kWh': ('preis', 100.0, 0.0), 'EUR/MWh': ('preis', 0.1, 0.0),
    '\u00b0C': ('temperatur', 1.0, 0.0), 'K': ('temperatur', 1.0, -273.15), '\u00b0F': ('temperatur', 5.0 / 9.0, -32.0 * 5.0 / 9.0),
    '%': ('anteil', 1.0, 0.0),
    's': ('dauer', 1.0, 0.0), 'min': ('dauer', 60.0, 0.0), 'h': ('dauer', 3600.0, 0.0),
}
# Schreibweisen derselben Einheit (wie anlage.EINHEIT_GLEICH, dazu die von HA und den Integrationen)
SCHREIBWEISE = {'\u20ac/kWh': 'EUR/kWh', '\u20ac/MWh': 'EUR/MWh', 'Cent/kWh': 'ct/kWh', 'c/kWh': 'ct/kWh', 'ct': 'ct/kWh',
                'C': '\u00b0C', '\u2103': '\u00b0C', 'F': '\u00b0F', 'kwh': 'kWh', 'KWh': 'kWh', 'wh': 'Wh', 'kw': 'kW', 'w': 'W',
                'sec': 's', 'Sekunden': 's'}
LEISTUNG = ('W', 'kW')


class NormFehler(ValueError):
    """Ein Wert laesst sich nicht in die Katalogform bringen (Einheit fremd, andere Dimension, keine Zahl)."""


def einheit(u):
    """Schreibweise -> die eine Schreibweise (None bleibt None)."""
    if not isinstance(u, str):
        return None
    u = u.strip()
    return SCHREIBWEISE.get(u, u) or None


def umrechnen(wert, von, nach):
    """Zahl in Einheit von -> Zahl in Einheit nach. NormFehler bei fremder Einheit oder anderer Dimension. Auch fuer Reihen (Preis, Prognose)."""
    a, b = einheit(von), einheit(nach)
    if a == b and a is not None:
        return float(wert)
    if a not in EINHEITEN:
        raise NormFehler('Einheit %r unbekannt' % (von,))
    if b not in EINHEITEN:
        raise NormFehler('Einheit %r unbekannt' % (nach,))
    da, fa, va = EINHEITEN[a]
    db, fb, vb = EINHEITEN[b]
    if da != db:
        raise NormFehler('%s ist keine %s (%s)' % (a, db, b))
    return round((float(wert) * fa + va - vb) / fb, 10)   # Gleitkomma-Rest weg (2300 Wh * 0.001 = 2.3, nicht 2.3000000000000003)


def norm_eid(schluessel, eintrag=None):
    """'netz.w' -> 'sensor.es_norm_netz_w'. ZUSTAND_V1: eine Rolle, deren Katalog-Domain binary_sensor ist (ohne sensor), -> binary_sensor.es_norm_..."""
    d = (eintrag or {}).get('domain') if isinstance(eintrag, dict) else None
    dom = 'binary_sensor' if isinstance(d, list) and 'binary_sensor' in d and 'sensor' not in d else 'sensor'
    return dom + '.es_norm_' + ''.join(c if ('a' <= c <= 'z' or '0' <= c <= '9') else '_' for c in str(schluessel).lower())


def ist_norm(eid):
    """ist eid eine Norm-Entity (sensor.es_norm_* oder binary_sensor.es_norm_*)?"""
    return isinstance(eid, str) and (eid.startswith(PRAEFIX) or eid.startswith('binary_sensor.es_norm_'))


def liste_geht(eintrag):
    """LISTE_NORM_V1: laesst sich eine Listen-Rolle als Ganzes normieren? Nur, wo ihre Leser die Summe jetziger Leistungen bilden (Waermepumpe je Phase, Wechselrichter):
    die Liste traegt dann als einziges Element ihre Norm-Entity, die Quellen stehen in der Form (quelle oder summe, jede mit ihrer eigenen Einheit)."""
    e = eintrag if isinstance(eintrag, dict) else {}
    h = e.get('hilfe') if isinstance(e.get('hilfe'), dict) else {}
    return LISTE_NORM and bool(e.get('liste')) and h.get('art') == 'jetzt' and EINHEITEN.get(einheit(e.get('einheit')), ('',))[0] == 'leistung'


def liste_summe(schluessel):
    """LISTE_NORM_V1: duerfen mehrere Quellen einer Liste in eine Zahl zusammen? Die Phasen der Waermepumpe ja, als Summe der Betraege wie bei jedem Leser (grundlast, modell: das
    Vorzeichen eines Phasenwandlers ist seine Einbaurichtung). Wechselrichter nicht: nachts melden einzelne nichts, dann zaehlt je Geraet eine Null -- eine Summe faellt ganz aus."""
    return schluessel in LISTE_SUMME


def rolle_wert(schluessel, eintrag=None):
    """LISTE_NORM_V1: was die normierte Rolle im Standort traegt: ihre Norm-Entity, bei einer Liste als deren einziges Element."""
    e = norm_eid(schluessel, eintrag)
    return [e] if (eintrag or {}).get('liste') else e


def quellen(form):
    """-> [eid, ...] der Quellen einer (gueltigen) Form, in ihrer Reihenfolge."""
    if not isinstance(form, dict):
        return []
    if isinstance(form.get('quelle'), str):
        return [form['quelle']]
    for k in ('summe', 'paar'):
        if isinstance(form.get(k), list):
            return [x for x in form[k] if isinstance(x, str)]
    return []


def attribut_von(eid):
    """ATTRIBUT_V1: -> die Zusatzangabe, in der eine Entity dieser Art ihren Messwert traegt, oder None (jede andere misst in ihrem Zustand)."""
    return 'current_temperature' if ATTRIBUT and isinstance(eid, str) and eid.split('.', 1)[0] in ATTRIBUT_DOMAENEN else None


def attribut_sicht(z, attribut, u):
    """ATTRIBUT_V1, rein: der Zustand z einer water_heater- oder climate-Entity, gelesen wie ein Temperatur-Sensor: state = die Zusatzangabe (None ohne sie), Einheit u.
    Ist die Entity nicht erreichbar, bleibt es dabei; 'unknown' mit Zusatzangabe misst. Kein dict bleibt, was es ist."""
    if not isinstance(z, dict):
        return z
    at = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
    w = at.get(attribut)
    st = z.get('state')
    a2 = {'unit_of_measurement': u, 'device_class': 'temperature', 'state_class': 'measurement'}
    if at.get('friendly_name') is not None:
        a2['friendly_name'] = at['friendly_name']
    return dict(z, state=st if st in ('unavailable', None, '') else None if w is None else str(w), attributes=a2)


def _sichten(form, zustaende):
    """ATTRIBUT_V1: {eid: Zustand}, darin die Quelle einer Attribut-Form wie ein Sensor."""
    if not form.get('attribut') or not isinstance(form.get('quelle'), str):
        return zustaende
    q = form['quelle']
    return dict(zustaende, **{q: attribut_sicht(zustaende.get(q), form['attribut'], form.get('einheit'))})


def pruefe_form(schluessel, form, eintrag):
    """-> Liste der Fehler (leer = gut). eintrag = Katalog-Eintrag der Rolle (dict) oder None."""
    f = []
    n = 'normierung %s' % schluessel
    if not isinstance(eintrag, dict):
        return ['%s: nicht im Katalog' % n]
    if eintrag.get('gruppe') != 'rolle' or (eintrag.get('liste') and not liste_geht(eintrag)):
        return ['%s: nur Einzel-Rollen lassen sich normieren' % n]
    if eintrag.get('liste') and isinstance(form, dict) and set(form) - {'quelle', 'summe', 'einheit', 'umkehren'}:   # LISTE_NORM_V1
        return ['%s: an einer Liste gehen nur quelle, summe, einheit, umkehren' % n]
    if eintrag.get('liste') and isinstance(form, dict) and 'summe' in form and not liste_summe(schluessel):
        return ['%s: mehrere Quellen dieser Liste gehen nicht in eine Zahl' % n]
    if isinstance(form, dict) and ('an_wenn' in form or 'an_wenn_text' in form):   # ZUSTAND_V1
        return _pruefe_zustand(n, form, eintrag)
    soll = einheit(eintrag.get('einheit'))
    if soll not in EINHEITEN:
        return ['%s: die Rolle hat keine umrechenbare Einheit (%r)' % (n, eintrag.get('einheit'))]
    if not isinstance(form, dict):
        return ['%s: keine Form (erwartet ein Objekt)' % n]
    if 'reihe' in form:   # REIHE_V1: die Form pruefen Modul und Quelle der Reihe
        m = _reihe_modul(form.get('reihe'))
        if m is None:
            return ['%s: reihe %r unbekannt oder ihr Modul fehlt (bekannt: %s)' % (n, form.get('reihe'), ', '.join(sorted(REIHEN)))]
        if not any(isinstance(form.get(k), (str, list)) for k in ('quelle', 'summe')):
            return ['%s: reihe braucht quelle oder summe' % n]
        try:
            return list(m.pruefe_form(schluessel, form, eintrag))
        except Exception as x:
            return ['%s: Pruefung der Reihe scheiterte (%s)' % (n, type(x).__name__)]
    fremd = sorted(k for k in form if k not in SCHLUESSEL)
    if fremd:
        f.append('%s: unbekannt %s (erlaubt: %s)' % (n, ', '.join(fremd), ', '.join(SCHLUESSEL)))
    qf = [k for k in QUELLFORMEN if k in form]
    if len(qf) != 1:
        f.append('%s: genau eine von quelle, summe, paar (hier: %s)' % (n, ', '.join(qf) or 'keine'))
    else:
        q = form[qf[0]]
        if qf[0] == 'quelle' and not (isinstance(q, str) and '.' in q):
            f.append('%s: quelle ist keine entity_id' % n)
        if qf[0] == 'summe' and not (isinstance(q, list) and len(q) >= 2 and all(isinstance(x, str) and '.' in x for x in q)):
            f.append('%s: summe braucht mindestens zwei entity_id' % n)
        if qf[0] == 'paar' and not (isinstance(q, list) and len(q) == 2 and all(isinstance(x, str) and '.' in x for x in q)):
            f.append('%s: paar braucht genau zwei entity_id [plus, minus]' % n)
        qs = quellen(form)
        if len(set(qs)) != len(qs):
            f.append('%s: eine Entity doppelt' % n)
        if any(ist_norm(x) for x in qs):
            f.append('%s: eine Quelle ist selbst normiert' % n)
    leist = EINHEITEN[soll][0] == 'leistung'
    if 'einheit' in form:
        e = einheit(form['einheit'])
        if e not in EINHEITEN:
            f.append('%s: einheit %r unbekannt' % (n, form['einheit']))
        elif EINHEITEN[e][0] != EINHEITEN[soll][0]:
            f.append('%s: einheit %s passt nicht zu %s' % (n, e, soll))
    if 'attribut' in form:   # ATTRIBUT_V1
        a = form['attribut']
        if not ATTRIBUT or not isinstance(a, str) or a not in ATTRIBUTE:
            f.append('%s: attribut %r unbekannt (bekannt: %s)' % (n, a, ', '.join(sorted(ATTRIBUTE)) if ATTRIBUT else 'keins'))
        elif ATTRIBUTE[a] != EINHEITEN[soll][0]:
            f.append('%s: attribut %s gibt es nur fuer Temperaturen' % (n, a))
        if not (isinstance(form.get('quelle'), str) and form['quelle'].split('.', 1)[0] in ATTRIBUT_DOMAENEN):
            f.append('%s: attribut braucht eine quelle aus %s' % (n, ', '.join(ATTRIBUT_DOMAENEN)))
        if 'einheit' not in form:
            f.append('%s: attribut braucht einheit (die Entity nennt keine)' % n)
    if 'umkehren' in form and form['umkehren'] not in (True, False):
        f.append('%s: umkehren ist true oder false' % n)
    if 'gedreht' in form:   # RICHTUNG_V1 (22.12.2026): einzelne Quellen einer Summe zaehlen andersherum (zwei Wechselrichter, ein Messwandler verkehrt herum)
        g = form['gedreht']
        if not (isinstance(g, list) and g and isinstance(form.get('summe'), list) and all(isinstance(x, str) and x in form['summe'] for x in g) and len(set(g)) == len(g)):
            f.append('%s: gedreht nennt Quellen der summe' % n)
        elif not leist:
            f.append('%s: gedreht gibt es nur fuer Leistungen' % n)
    if ('paar' in form or form.get('umkehren') or 'nur' in form) and not leist:
        f.append('%s: paar, umkehren und nur gibt es nur fuer Leistungen' % n)
    if 'nur' in form and form['nur'] not in ('plus', 'minus'):
        f.append('%s: nur ist plus oder minus' % n)
    if 'zaehler' in form:
        if form['zaehler'] != 'tag':
            f.append('%s: zaehler kennt nur tag' % n)
        elif EINHEITEN[soll][0] != 'energie':
            f.append('%s: zaehler tag nur fuer Rollen in kWh' % n)
        elif 'paar' in form:
            f.append('%s: zaehler tag nicht mit paar' % n)
    return f


def _pruefe_zustand(n, form, eintrag):
    """ZUSTAND_V1: an/aus-Rolle (Katalog ohne Einheit, Domain binary_sensor) aus quelle + an_wenn {op, wert} bzw. an_wenn_text [..]."""
    f = []
    if eintrag.get('einheit') is not None or 'binary_sensor' not in (eintrag.get('domain') or []):
        return ['%s: an_wenn gibt es nur fuer an/aus-Rollen (Katalog ohne Einheit, Domain binary_sensor)' % n]
    fremd = sorted(k for k in form if k not in ZUSTAND_SCHLUESSEL)
    if fremd:
        f.append('%s: unbekannt %s (erlaubt: %s)' % (n, ', '.join(fremd), ', '.join(ZUSTAND_SCHLUESSEL)))
    if not (isinstance(form.get('quelle'), str) and '.' in form['quelle']) or ist_norm(form.get('quelle')):
        f.append('%s: an_wenn braucht quelle (eine entity_id, nicht normiert)' % n)
    if ('an_wenn' in form) == ('an_wenn_text' in form):
        f.append('%s: genau eines von an_wenn, an_wenn_text' % n)
    if 'an_wenn' in form:
        a = form['an_wenn']
        if not (isinstance(a, dict) and sorted(a) == ['op', 'wert'] and a.get('op') in OPS and _zahl(a.get('wert')) is not None and not isinstance(a.get('wert'), str)):
            f.append('%s: an_wenn ist {op (%s), wert (Zahl)}' % (n, ' '.join(OPS)))
        if 'einheit' in form and einheit(form['einheit']) not in EINHEITEN:
            f.append('%s: einheit %r unbekannt' % (n, form['einheit']))
    if 'an_wenn_text' in form:
        t = form['an_wenn_text']
        if not (isinstance(t, list) and t and all(isinstance(x, str) and x for x in t)):
            f.append('%s: an_wenn_text ist eine Liste nicht leerer Texte' % n)
        if 'einheit' in form:
            f.append('%s: einheit nicht mit an_wenn_text' % n)
    return f


def _zustand_an(form, z):
    """ZUSTAND_V1: -> ('on'|'off', None) oder (None, Grund)."""
    q = form['quelle']
    if not isinstance(z, dict):
        return None, '%s fehlt in Home Assistant' % q
    st = z.get('state')
    if st in ('unavailable', 'unknown', None, ''):
        return None, '%s ist %s' % (q, st if st else 'leer')
    if 'an_wenn_text' in form:
        g = str(st).strip().lower()
        return ('on' if g in [x.strip().lower() for x in form['an_wenn_text']] else 'off'), None
    x = _zahl(st)
    if x is None:
        return None, '%s liefert keine Zahl (%r)' % (q, str(st)[:40])
    a = form['an_wenn']
    w = float(a['wert'])
    if form.get('einheit'):   # die Schwelle gilt in form.einheit; die Quelle wird dorthin umgerechnet
        u = einheit(((z.get('attributes') or {}) if isinstance(z.get('attributes'), dict) else {}).get('unit_of_measurement'))
        if u is not None:
            try:
                x = umrechnen(x, u, form['einheit'])
            except NormFehler as e:
                return None, '%s: %s' % (q, e)
    r = {'>': x > w, '>=': x >= w, '<': x < w, '<=': x <= w, '==': x == w, '!=': x != w}[a['op']]
    return ('on' if r else 'off'), None


def _zahl(s):
    if isinstance(s, bool) or s is None:
        return None
    try:
        x = float(s)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _rund(x):
    r = round(x, NACHKOMMA)
    return 0.0 if r == 0 else r


def _wert_von(eid, z, form, soll):
    """-> (Wert in Katalog-Einheit, None) oder (None, Grund)."""
    if not isinstance(z, dict):
        return None, '%s fehlt in Home Assistant' % eid
    st = z.get('state')
    if st is None and form.get('attribut'):   # ATTRIBUT_V1
        return None, '%s nennt gerade keine Temperatur' % eid
    if st in ('unavailable', 'unknown', None, ''):
        return None, '%s ist %s' % (eid, st if st else 'leer')
    x = _zahl(st)
    if x is None:
        return None, '%s liefert keine Zahl (%r)' % (eid, str(st)[:40])
    at = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
    u = einheit(form.get('einheit')) if form.get('einheit') else einheit(at.get('unit_of_measurement'))
    if u is None:
        return None, '%s hat keine Einheit -- in der Einrichtung angeben' % eid
    try:
        return umrechnen(x, u, soll), None
    except NormFehler as e:
        return None, '%s: %s' % (eid, e)


def _rechne(werte, form):
    """werte in Reihenfolge der Quellen (Katalog-Einheit) -> Wert der Rolle (ohne zaehler)."""
    if 'paar' in form:
        v = werte[0] - werte[1]
    elif form.get('gedreht'):   # RICHTUNG_V1
        v = sum(-w if q in form['gedreht'] else w for q, w in zip(quellen(form), werte))
    else:
        v = sum(werte)
    if form.get('umkehren'):
        v = -v
    if form.get('nur') == 'plus':
        v = max(v, 0.0)
    elif form.get('nur') == 'minus':
        v = max(-v, 0.0)
    return v


def _zeit(s):
    try:
        t = _dt.datetime.fromisoformat(str(s).replace('Z', '+00:00'))
    except (TypeError, ValueError):
        return None
    return t if t.tzinfo else t.replace(tzinfo=_dt.timezone.utc)


def _iso(t):
    return t.astimezone(_dt.timezone.utc).isoformat()


ZITTERN_ANTEIL, ZITTERN_ABS = 0.001, 0.01   # NORM_V1 Zweitpruefer: ein Ruecksprung bis 0,1 % (mind. 0,01 kWh) ist Rundungszittern, kein Reset
RESET_ANTEIL = 0.5                          # faellt der Zaehler unter die Haelfte des Tagesanfangs, ist er neu gestartet (Tausch, Reset)


def tag_wert(w, b):
    """zaehler tag: Zaehlerstand w gegen den Stand um Mitternacht b (beide Katalog-Einheit) -> (Wert seit Mitternacht, Vermerk, Grund).
    w >= b: w - b. Wenig darunter (Zittern): 0. Unter der Haelfte von b: Neustart, Wert = w (Vermerk). Dazwischen: kein Wert (Grund) -- nie still falsch."""
    if w >= b:
        return w - b, None, None
    if b - w <= max(ZITTERN_ANTEIL * abs(b), ZITTERN_ABS):
        return 0.0, None, None
    if w <= RESET_ANTEIL * b:
        return max(w, 0.0), 'Zaehler neu gestartet (%s -> %s)' % (_rund(b), _rund(w)), None
    return None, None, 'Zaehler sprang zurueck (%s -> %s) -- weder Zittern noch Neustart' % (_rund(b), _rund(w))


HYBRID_WR = 0.96         # HYBRID_PV_V1: so viel kommt vom Gleichstrom am Ausgang eines Hybrid-Wechselrichters an (und umgekehrt), wie basis/nutzen.WR. Eine Annahme, nicht gemessen
HYBRID_RUHE_W = 50.0     # so viel darf der Akku abgeben (oder der Wechselrichter fuers Laden aus dem Haus ziehen), und der Rest ist noch reine PV


def module_w(ausgang, laden, entladen):
    """HYBRID_PV_V1 (26.12.2026, Nutzer: "tagsueber ein Teil PV und ein Teil aus der Batterie, stimmt dieser Wert nicht"), rein: der Ausgang eines Hybrid-Wechselrichters traegt den
    Hausakku mit. Was seine Module bringen (W, am Gleichstrom) = Ausgang (mit den Verlusten des Wechselrichters) + was in den Akku geht - was er abgibt. ausgang < 0: er zieht aus dem
    Haus. Fehlt ein Wert: None. Nie unter 0: der Wechselrichter braucht auch nachts etwas."""
    if any(_zahl(x) is None for x in (ausgang, laden, entladen)):
        return None
    return max(0.0, (ausgang / HYBRID_WR if ausgang > 0 else ausgang * HYBRID_WR) + max(0.0, laden) - max(0.0, entladen))


def module_klar(ausgang, laden, entladen):
    """HYBRID_PV_V1, rein: ist module_w genau genug, um zu sagen, ob die Module etwas bringen? Nur, wenn gerade nichts aus dem Akku durch den Wechselrichter geht und er ihn nicht aus dem
    Haus laedt: sonst entscheiden die Verluste, die niemand kennt. Laedt der Akku, muss zugleich etwas ins Haus gehen: ein Ausgang, der beim Laden aus dem Netz 0 zeigt statt minus
    (oder die Eingaenge der Module, faelschlich als Ausgang angegeben), spraeche sonst verschneite Module frei (Zweitpruefer 26.12.2026)."""
    return all(_zahl(x) is not None for x in (ausgang, laden, entladen)) and min(laden, entladen) >= -HYBRID_RUHE_W and entladen <= HYBRID_RUHE_W and (laden <= HYBRID_RUHE_W or ausgang > HYBRID_RUHE_W)


def zustand(schluessel, form, eintrag, zustaende, basis=None, anzeige=None, jetzt=None, tz=None, kennwerte=None):
    """Rolle -> Zustand der Norm-Entity in der Form von HA (entity_id, state, attributes, last_changed, last_updated, last_reported).
    zustaende: {eid: HA-Zustand} (mindestens die Quellen). basis: fuer zaehler tag {eid: Stand um 00:00 Ortszeit (in Einheit der Quelle) | None}.
    anzeige: friendly_name (sonst der Text der Rolle). Wirft nie: eine kaputte Form gibt unavailable mit Grund."""
    if not isinstance(form, dict):   # Zweitpruefer: ein Tippfehler im Standort nimmt sonst allen Lesern die Liste
        form = {'kaputt': form}
    zustaende = _sichten(form, zustaende)   # ATTRIBUT_V1
    eid_n = norm_eid(schluessel, eintrag)
    soll = einheit((eintrag or {}).get('einheit'))
    at = {'unit_of_measurement': (eintrag or {}).get('einheit'), 'friendly_name': anzeige or (eintrag or {}).get('anzeige') or (eintrag or {}).get('text') or schluessel,
          'norm': form, 'fassung': FASSUNG}
    qs = quellen(form)
    at['quellen'] = {q: (zustaende.get(q) or {}).get('state') if isinstance(zustaende.get(q), dict) else None for q in qs}
    zeiten = [t for t in (_zeit((zustaende.get(q) or {}).get('last_updated')) if isinstance(zustaende.get(q), dict) else None for q in qs) if t]
    stand = _iso(min(zeiten)) if zeiten and len(zeiten) == len(qs) else _iso(_dt.datetime(1970, 1, 1, tzinfo=_dt.timezone.utc))
    ein = zustaende.get(qs[0]) if qs and isinstance(zustaende.get(qs[0]), dict) else {}
    dc = (ein.get('attributes') or {}).get('device_class') if isinstance(ein.get('attributes'), dict) else None
    if dc:
        at['device_class'] = dc
    at['state_class'] = 'total_increasing' if form.get('zaehler') is None and EINHEITEN.get(soll, ('',))[0] == 'energie' and 'quelle' in form \
        and ((ein.get('attributes') or {}).get('state_class') == 'total_increasing') else ('total' if form.get('zaehler') == 'tag' else 'measurement')
    out = {'entity_id': eid_n, 'state': 'unavailable', 'attributes': at, 'last_changed': stand, 'last_updated': stand, 'last_reported': stand}
    f = pruefe_form(schluessel, form, eintrag)
    if f:
        at['grund'] = f[0]
        return out
    if 'an_wenn' in form or 'an_wenn_text' in form:   # ZUSTAND_V1
        at.pop('unit_of_measurement', None)
        at['state_class'] = None
        at.pop('state_class')
        v, g = _zustand_an(form, zustaende.get(form['quelle']))
        if g:
            at['grund'] = g
            return out
        out['state'] = v
        return out
    if 'reihe' in form:   # REIHE_V1: state und attributes aus dem Modul der Reihe; Zeiten und entity_id von hier
        try:
            r = _reihe_modul(form['reihe']).normiert(zustaende, form, eintrag, jetzt, tz, kennwerte)
        except Exception as x:
            at['grund'] = 'Reihe %s scheiterte (%s)' % (form['reihe'], type(x).__name__)
            return out
        if not isinstance(r, dict) or not isinstance(r.get('attributes'), dict) or not isinstance(r.get('state'), str):
            at['grund'] = 'Reihe %s lieferte keinen Zustand' % form['reihe']
            return out
        a2 = dict(r['attributes'])
        a2.update({'norm': form, 'fassung': FASSUNG, 'quellen': at['quellen']})
        a2.setdefault('friendly_name', at['friendly_name'])
        out.update(state=r['state'], attributes=a2)
        if isinstance(r.get('stand'), _dt.datetime):   # ZONEN_V1: eine Reihe ohne Quelle in Home Assistant nennt ihren Stand selbst
            out.update({k: _iso(r['stand']) for k in ('last_changed', 'last_updated', 'last_reported')})
        return out
    werte = []
    for q in qs:
        w, g = _wert_von(q, zustaende.get(q), form, soll)
        if g:
            at['grund'] = g
            return out
        if form.get('zaehler') == 'tag':
            b = (basis or {}).get(q)
            bw = None
            if b is not None:
                bz = _zahl(b)
                if bz is not None:
                    try:
                        u = einheit(form.get('einheit')) if form.get('einheit') else einheit(((zustaende.get(q) or {}).get('attributes') or {}).get('unit_of_measurement'))
                        bw = umrechnen(bz, u, soll)
                    except NormFehler:
                        bw = None
            if bw is None:
                at['grund'] = '%s: Stand um Mitternacht unbekannt' % q
                return out
            w, verm, g = tag_wert(w, bw)
            if g:
                at['grund'] = '%s: %s' % (q, g)
                return out
            if verm:
                at['vermerk'] = '%s: %s' % (q, verm)
        werte.append(w)
    out['state'] = repr(_rund(_rechne([abs(w) for w in werte] if (eintrag or {}).get('liste') and 'summe' in form else werte, form)))   # LISTE_NORM_V1: je Phase der Betrag
    return out


def reihe(schluessel, form, eintrag, reihen, einheiten=None, tz=None):
    """Rolle -> [(zeit (datetime, UTC), wert in Katalog-Einheit oder None)] aus den Reihen der Quellen.
    reihen: {eid: [(zeit, state), ...]} (zeit datetime oder ISO; state Text oder Zahl), aufsteigend. einheiten: {eid: unit_of_measurement}
    (Einheit der Quelle, falls form keine nennt). tz: Zeitzone fuer zaehler tag (sonst UTC). Zwischen zwei Meldungen gilt der letzte Wert
    jeder Quelle (wie HA); ein Zeitpunkt, an dem eine Quelle noch nichts gemeldet hat oder keine Zahl liefert, ergibt None."""
    soll = einheit((eintrag or {}).get('einheit'))
    if pruefe_form(schluessel, form, eintrag):
        return []
    if form.get('zaehler') == 'tag' and tz is None:   # Zweitpruefer: ohne Zeitzone keine Mitternacht -- lieber keine Reihe als eine verschobene
        return []
    qs = quellen(form)
    ein = {}
    for q in qs:
        u = einheit(form.get('einheit')) if form.get('einheit') else einheit((einheiten or {}).get(q))
        ein[q] = u
    punkte = []
    for i, q in enumerate(qs):
        for p in (reihen or {}).get(q) or []:
            t = p[0] if isinstance(p[0], _dt.datetime) else _zeit(p[0])
            if t is None:
                continue
            if t.tzinfo is None:
                t = t.replace(tzinfo=_dt.timezone.utc)
            punkte.append((t, i, p[1]))
    punkte.sort(key=lambda x: (x[0], x[1]))
    letzt = [None] * len(qs)
    out = []
    tag, start = None, [None] * len(qs)
    for t, i, st in punkte:
        x = _zahl(st)
        w = None
        if x is not None and ein[qs[i]] is not None:
            try:
                w = umrechnen(x, ein[qs[i]], soll)
            except NormFehler:
                w = None
        if form.get('zaehler') == 'tag':
            lt = t.astimezone(tz)
            if lt.date() != tag:   # neuer Tag: Anfang = der Stand, der um Mitternacht galt (der zuletzt gehaltene); der erste Tag beginnt mit seinem ersten Punkt
                start = list(letzt) if tag is not None else [None] * len(qs)
                tag = lt.date()
        letzt[i] = w
        vals = list(letzt)
        if form.get('zaehler') == 'tag':
            for j in range(len(qs)):
                if start[j] is None and letzt[j] is not None:
                    start[j] = letzt[j]
                if letzt[j] is None or start[j] is None:
                    vals[j] = None
                    continue
                v_, verm_, g_ = tag_wert(letzt[j], start[j])
                if verm_:
                    start[j] = 0.0   # Neustart: ab dem neuen Anfang
                vals[j] = v_
        if any(v is None for v in vals):
            out.append((t.astimezone(_dt.timezone.utc), None))
            continue
        out.append((t.astimezone(_dt.timezone.utc), _rund(_rechne([abs(w) for w in vals] if (eintrag or {}).get('liste') and 'summe' in form else vals, form))))   # vals: Werte (zaehler tag: seit Mitternacht)
    # gleiche Zeitpunkte: der letzte gilt
    dedup = []
    for t, v in out:
        if dedup and dedup[-1][0] == t:
            dedup[-1] = (t, v)
        else:
            dedup.append((t, v))
    return dedup


# ---------------------------------------------------------------- Rollen aus einem Text (KUEHLT_TOR_V1)
_UML = {0xe4: 'a', 0xf6: 'o', 0xfc: 'u', 0xdf: 'ss'}   # wie anlage._UML: so bildet HA eine Kennung aus dem Namen
_TEXT_NICHT = (' not ', ' no ', ' nicht ', ' kein ', ' keine ')   # "Not heating", "heizt nicht"


@functools.lru_cache(maxsize=8192)
def _text_fein(text):
    """VORSCHLAG_FLOTT_V2: ein Zustandstext bzw. Wort des Katalogs gefaltet, gemerkt -- jeder Sensor fragt dieselben."""
    return ' %s ' % ' '.join(re.sub(r'[^0-9a-z]+', ' ', unicodedata.normalize('NFC', text).lower().translate(_UML)).split())


def text_art(x, T):
    """ZUSTAND_TEXT_V1, rein: 'an', 'aus' oder None (kennt die App nicht) fuer den Text x nach den Worten T des Katalogs; T sonst = aus: ein fremder Text heisst nur, dass diese Rolle nicht gilt.
    T ohne: Worte, die nur das Geraet nennen ("heat pump cooling" heizt nicht). T ganz: Worte fuer an, die nur als ganzer Text gelten ("an" ja, "Heizbetrieb: Brenner an" sagt nichts ueber das Warmwasser)."""
    y = _text_fein(str(x))
    for w in T.get('ohne') or ():
        y = y.replace(_text_fein(str(w)), ' ')
    if any(w in y for w in _TEXT_NICHT):
        return 'aus'
    if any(_text_fein(str(w)) == y for w in T.get('ganz') or ()):   # TEXT_GANZ_V1 (27.12.2026)
        return 'an'
    n = next((n for n in ('aus', 'offen', 'an') if any(_text_fein(str(w)) in y for w in T.get(n) or ())), T.get('sonst'))
    return n if n != 'offen' else None


def rollen_aus_text(s, katalog):
    """KUEHLT_TEXT_V1: meldet ein Haus den Verdichter als Text ("heating", "cooling"), sagt derselbe Text auch, ob die Waermepumpe kuehlt. Dann traegt der Standort s die freiwillige Rolle
    (Katalog aus_text) von selbst, auch an einem Haus, das laengst eingerichtet ist. Eine eigene Zuordnung geht vor; die Datei bleibt, wie sie ist. Rein; ohne das alles s selbst. Wirft nie."""
    try:
        N = s.get('normierung') if isinstance(s.get('dinge'), list) else None
        if not isinstance(N, dict) or not any(isinstance(f, dict) and f.get('an_wenn_text') for f in N.values()):
            return s
        for k, e in katalog['eintraege'].items():
            q = e.get('aus_text')
            f = N.get(q) if q else None
            if not isinstance(f, dict) or k in N or not isinstance(f.get('quelle'), str):
                continue
            L = [x for x in f.get('an_wenn_text') or () if text_art(x, e['zustand_text']) == 'an']
            i = next((i for i, d in enumerate(s['dinge']) if d.get('platz') == e['platz'] and not d['rollen'].get(e['feld'])), None)
            if not L or i is None:
                continue
            D = list(s['dinge'])
            D[i] = dict(D[i], rollen=dict(D[i]['rollen'], **{e['feld']: rolle_wert(k, e)}))
            N = dict(N, **{k: {'quelle': f['quelle'], 'an_wenn_text': L}})
            s = dict(s, dinge=D, normierung=N)
    except Exception:
        pass
    return s


# ---------------------------------------------------------------- HA-Formen fuer Tor und basis/ha.py (VERLAUF_V1)
def spec_aus(anlage, katalog):
    """anlage.json und katalog.json (dicts) -> {norm_eid: (schluessel, form, eintrag)} -- fuer Leser ohne basis.anlage (das Lesetor).
    Nur die Normierung selbst; ob die Rolle auf ihre Norm-Entity zeigt, prueft basis.anlage.pruefe()."""
    N = rollen_aus_text(anlage, katalog).get('normierung') if isinstance(anlage, dict) else None   # KUEHLT_TOR_V1: auch die Rollen, die der Planer von selbst kennt
    K = (katalog.get('eintraege') if isinstance(katalog, dict) else None) or {}
    if not isinstance(N, dict):
        return {}
    return {norm_eid(k, K.get(k)): (k, f, K.get(k)) for k, f in sorted(N.items())}


def zaehler_quellen(spec):
    """-> sortierte Quellen, die fuer zaehler tag den Stand um Mitternacht brauchen."""
    return sorted({q for _e, (k, f, _x) in spec.items() if isinstance(f, dict) and f.get('zaehler') == 'tag' for q in quellen(f)})


def mitternacht(jetzt, tz=None):
    """-> 00:00 des Tages von jetzt in tz (aware, UTC-Offset der Zone)."""
    lt = jetzt.astimezone(tz) if tz is not None else jetzt
    m = lt.replace(hour=0, minute=0, second=0, microsecond=0)
    if tz is not None and hasattr(tz, 'utcoffset'):
        m = m.replace(tzinfo=None)
        try:
            m = m.replace(tzinfo=tz)
        except Exception:
            pass
    return m


def basis_aus_verlauf(antwort):
    """HA-Verlauf (Liste je Entity, ab Mitternacht) -> {eid: erster Zustand} (der Stand um Mitternacht; HA liefert ihn als ersten Eintrag); ist er keine Zahl: fehlt."""
    out = {}
    for L in antwort if isinstance(antwort, list) else []:
        if isinstance(L, list) and L and isinstance(L[0], dict) and isinstance(L[0].get('entity_id'), str):
            if _zahl(L[0].get('state')) is not None:   # Zweitpruefer: nur der Stand UM Mitternacht -- ein spaeterer machte den Tageswert still zu klein
                out[L[0]['entity_id']] = L[0].get('state')
    return out


def zustaende_dazu(Z, spec, basis=None, jetzt=None, tz=None):
    """{eid: HA-Zustand} + spec -> {norm_eid: Zustand} fuer jede Norm-Entity, die Z nicht schon (vom Tor gerechnet) traegt."""
    out = {}
    for e, (k, f, x) in sorted(spec.items()):
        if isinstance(Z.get(e), dict) and (Z[e].get('attributes') or {}).get('fassung') == FASSUNG:
            continue
        out[e] = zustand(k, f, x, Z, basis=basis, jetzt=jetzt, tz=tz)
    return out


# ---------------------------------------------------------------- misst der Fuehler ueberhaupt?
FUEHLER_ECHT = True   # FUEHLER_ECHT_V1 (31.12.2026). Rueckweg: sed -i 's/^FUEHLER_ECHT = True/FUEHLER_ECHT = False/' basis/norm.py
# Ein ausgefallener Fuehler meldet oft eine Zahl statt nichts: 0, -127, 125 oder das groesste, was seine Schnittstelle kann (3276,7 und 6553,5 bei Modbus). Bis hier pruefte
# jeder Leser selbst und jeder anders: der Waermeplan verwarf ab 120 Grad, der Verteiler nur um 0. Ein Puffer mit 3276,7 Grad galt darum als voll, und die Waermepumpe blieb im
# kalten Haus gesperrt. Jetzt gilt eine Regel an der Quelle: Was dort, wo der Fuehler sitzt, nicht vorkommt, liest jeder Leser der App als "unavailable" -- mit dem Ersatz und der
# Meldung, die es fuer einen toten Fuehler laengst gibt. Die Zahl selbst steht im Zusatz es_unecht.
ECHT_WASSER = (1.0, 110.0)    # Wasser im Haus hat nie 0 Grad (NULL_AUSSETZER_V1); ueber 110 haelt kein Speicher
ECHT_LUFT = (-50.0, 60.0)
ECHT_ABGAS = (-50.0, 800.0)   # ein Fehlerwert darueber hiess: der Holzkessel brennt, fuer immer -- der Plan rechnete mit Waerme, die nie kommt
ECHT = {'puffer.oben_c': ECHT_WASSER, 'puffer.mitte_c': ECHT_WASSER, 'puffer.unten_c': ECHT_WASSER, 'wp.puffer_c': ECHT_WASSER, 'ww.oben_c': ECHT_WASSER, 'ww.unten_c': ECHT_WASSER,
        'haus.eg_c': ECHT_LUFT, 'haus.mittel_c': ECHT_LUFT, 'aussen.kessel_c': ECHT_LUFT, 'kessel.abgas_c': ECHT_ABGAS}
ECHT_NIE_NULL = ('haus.eg_c', 'haus.mittel_c')   # im Raum heisst um 0 Grad "misst nicht" (wie stromheizung.grad_echt), draussen ist es Wetter


def grad_echt(schluessel, c):
    """FUEHLER_ECHT_V1: kann c (Grad C) dort gemessen sein, wo der Fuehler dieser Rolle sitzt? Eine Rolle ohne Grenzen: ja."""
    g = ECHT.get(schluessel)
    return g is None or g[0] <= c <= g[1] and not (schluessel in ECHT_NIE_NULL and abs(c) < 1.0)


def hoechstens(c):
    """FUEHLER_ECHT_V1: die obere Grenze derer, die einen Fuehler selbst lesen (stromheizung, treiber_geraet); ist der Schalter aus, gibt es auch dort keine"""
    return c if FUEHLER_ECHT else float('inf')


UNTEN_K = 15.0   # so viel waermer als alles darueber wird Wasser unten im Speicher nie: warmes steigt auf


def unten_echt(unten, darueber):
    """FUEHLER_ECHT_V1: kann der untere Fuehler eines Speichers stimmen, wenn darueber (Liste, None = unbekannt) das gemessen ist? Ein Fehlerwert von 85 oder 65 Grad liegt im Bereich
    und machte aus einem kalten Puffer einen vollen; dasselbe tun oben und unten vertauscht angegebene Fuehler."""
    w = [x for x in darueber if x is not None]
    return not FUEHLER_ECHT or unten is None or not w or unten <= max(w) + UNTEN_K


def echt_spec(anlage, katalog):
    """anlage.json und katalog.json (dicts) -> {eid: [Rolle, ...]} der Fuehler mit Grenzen, wie dieser Standort sie zuordnet (auch die Norm-Entity). Wirft nie."""
    out = {}
    try:
        K, Z, D = katalog['eintraege'], anlage.get('zuordnung') or {}, anlage.get('dinge') or []
        for k in ECHT if FUEHLER_ECHT else ():
            e = K.get(k) or {}
            for q in [Z.get(k)] + [(d.get('rollen') or {}).get(e.get('feld')) for d in D if isinstance(d, dict) and d.get('platz') == e.get('platz')]:
                if isinstance(q, str) and k not in out.setdefault(q, []):
                    out[q].append(k)
    except Exception:
        return {}
    return out


def echt_zustand(z, rollen):
    """HA-Zustand eines Fuehlers -> z selbst, oder dieselbe Entity als unavailable mit dem Grund, wenn die Zahl in keiner seiner Rollen gemessen sein kann. Wirft nie."""
    try:
        at = z.get('attributes') or {}
        w = _zahl(z.get('state'))
        c = w if w is None or einheit(at.get('unit_of_measurement')) is None else umrechnen(w, at['unit_of_measurement'], '\u00b0C')
        if c is None or not rollen or any(grad_echt(k, c) for k in rollen):
            return z
        return dict(z, state='unavailable', attributes=dict(at, es_unecht=z['state'], grund='%g \u00b0C misst dort kein F\u00fchler, so meldet er sich, wenn er ausf\u00e4llt' % round(c, 1)))
    except Exception:
        return z


def verlauf_eids(eids, spec):
    """angefragte eids -> (eids fuer HA: Norm-Entities durch ihre Quellen ersetzt, ohne Doppel, Reihenfolge erhalten; gefragte Norm-Entities)."""
    neu, norm = [], []
    for e in eids:
        if e in spec:
            norm.append(e)
            for q in quellen(spec[e][1]):
                if q not in neu:
                    neu.append(q)
        elif e not in neu:
            neu.append(e)
    return neu, norm


def attribut_quellen(eids, spec):
    """ATTRIBUT_V1: -> sortierte Quellen der gefragten Norm-Entities, deren Verlauf die Attribute jedes Punkts braucht (ohne minimal_response, ohne no_attributes)."""
    return sorted({q for e in eids if e in spec and isinstance(spec[e][1], dict) and spec[e][1].get('attribut') for q in quellen(spec[e][1])})


def _attribut_punkte(L, form):
    """ATTRIBUT_V1: HA-Verlauf einer Entity -> [(Zeit, Zustand wie ein Sensor)]. Die Zeit ist last_updated (last_changed bleibt stehen, wenn sich nur eine Zusatzangabe
    aendert). Ein Punkt ohne Attribute sagt nichts ueber die Temperatur und faellt weg, ausser die Entity war dort nicht erreichbar."""
    P = []
    for p in L or []:
        t = p.get('last_updated') or p.get('last_changed') if isinstance(p, dict) else None
        if not t or (not isinstance(p.get('attributes'), dict) or form['attribut'] not in p['attributes']) and p.get('state') != 'unavailable':
            continue
        P.append((t, attribut_sicht(p, form['attribut'], form.get('einheit')).get('state')))
    return P


def _hist_zeit(x):
    return x.get('last_changed') or x.get('last_updated') if isinstance(x, dict) else None


def verlauf_bilden(antwort, eids, spec, einheiten=None, minimal=False, ohne_attribute=False, tz=None, ab=None, mit_attributen=None):
    """HA-Verlauf zu verlauf_eids(eids)[0] -> Verlauf zu eids: die Listen der gefragten Entities wie von HA (gleiche Objekte), dazu je
    gefragter Norm-Entity eine Liste aus den Reihen ihrer Quellen (erster Eintrag voll, danach mit minimal nur state/last_changed; nur
    Wechsel). Quellen, die nicht gefragt waren, fallen weg. Reihen-Rollen (reihe) haben keinen Verlauf. einheiten: {eid: unit} der Quellen.
    ab (datetime): die Norm-Reihen beginnen dort (zaehler tag wird ab Mitternacht gefragt; was davor liegt, gilt als Stand bei ab, wie HA).
    mit_attributen (ATTRIBUT_V1): die eigene Antwort zu attribut_quellen(eids, spec); ohne sie gilt antwort."""
    roh = {}
    for L in antwort if isinstance(antwort, list) else []:
        if isinstance(L, list) and L and isinstance(L[0], dict) and isinstance(L[0].get('entity_id'), str):
            roh[L[0]['entity_id']] = L
    voll = {L[0]['entity_id']: L for L in mit_attributen or [] if isinstance(L, list) and L and isinstance(L[0], dict) and isinstance(L[0].get('entity_id'), str)}
    ein = dict(einheiten or {})
    for q, L in roh.items():
        if q not in ein:
            u = (L[0].get('attributes') or {}).get('unit_of_measurement') if isinstance(L[0].get('attributes'), dict) else None
            if u:
                ein[q] = u
    out = []
    for e in eids:
        if e not in spec:
            if e in roh:
                out.append(roh[e])
            continue
        k, f, x = spec[e]
        if not isinstance(f, dict) or 'reihe' in f:
            continue
        if 'an_wenn' in f or 'an_wenn_text' in f:
            q = f.get('quelle')
            punkte = []
            for p in roh.get(q) or []:
                v, g = _zustand_an(f, {'state': p.get('state'), 'attributes': {'unit_of_measurement': ein.get(q)}})
                punkte.append((_zeit(_hist_zeit(p)), v if v else 'unavailable'))
        elif f.get('attribut'):   # ATTRIBUT_V1
            R = {q: _attribut_punkte(voll.get(q) or roh.get(q), f) for q in quellen(f)}
            punkte = [(t, 'unavailable' if v is None else repr(v)) for t, v in reihe(k, f, x, R, ein, tz)]
        else:
            R = {q: [(_hist_zeit(p), p.get('state')) for p in roh.get(q) or [] if _hist_zeit(p)] for q in quellen(f)}
            punkte = [(t, 'unavailable' if v is None else repr(v)) for t, v in reihe(k, f, x, R, ein, tz)]
        if ab is not None:
            vor = [p for p in punkte if p[0] is not None and p[0] < ab]
            punkte = ([(ab, vor[-1][1])] if vor else []) + [p for p in punkte if p[0] is not None and p[0] >= ab]
        L2, letzt = [], object()
        for t, st in punkte:
            if t is None or st == letzt:
                continue
            letzt = st
            ts = _iso(t)
            if not L2:
                at = {} if ohne_attribute else {'unit_of_measurement': (x or {}).get('einheit'), 'friendly_name': (x or {}).get('anzeige') or (x or {}).get('text') or k,
                                                'fassung': FASSUNG}
                if not ohne_attribute and at['unit_of_measurement'] is None:
                    at.pop('unit_of_measurement')
                L2.append({'entity_id': e, 'state': st, 'attributes': at, 'last_changed': ts, 'last_updated': ts})
            elif minimal:
                L2.append({'state': st, 'last_changed': ts})
            else:
                L2.append({'entity_id': e, 'state': st, 'attributes': L2[0]['attributes'], 'last_changed': ts, 'last_updated': ts})
        if L2:
            out.append(L2)
    return out


def selbsttest():
    """-> (ok, n, fehler)"""
    fehl, n = [], [0]

    def ck(b, txt):
        n[0] += 1
        if not b:
            fehl.append(txt)
    # HYBRID_PV_V1: 5000 W Module, davon 3000 W in den Akku; 1500 W Module und 1000 W aus dem Akku; nachts nur der Akku; leer und wach; Netzladen
    w_ = HYBRID_WR
    ck([round(module_w(*t)) for t in ((2000 * w_, 3000, 0), (2500 * w_, 0, 1000), (800 * w_, 0, 800), (-21, 0, 1), (-3000, 3000 * w_, 0), (4000 * w_, 0, 0), (4000 * w_, -5, -5))] == [5000, 1500, 0, 0, 0, 4000, 4000],
       'HYBRID_PV_V1: Ausgang + Laden - Entladen sind die Module')
    ck([module_w(*t) for t in ((None, 0, 0), (100, None, 0), (100, 0, None), (100, 0, float('nan')))] == [None] * 4, 'HYBRID_PV_V1: fehlt ein Wert, gibt es keinen')
    ck([module_klar(*t) for t in ((1900, 3000, 0), (0, 0, 0), (-21, 0, 1), (900, 0, 1000), (-3000, 2900, 0), (100, 0, None), (0, 3000, 0), (700, 0, -800))] == [True, True, True, False, False, False, False, False], 'HYBRID_PV_V1: genau nur ohne Akku im Ausgang')
    W = {'gruppe': 'rolle', 'einheit': 'W', 'text': 'Netz'}
    KWH = {'gruppe': 'rolle', 'einheit': 'kWh', 'text': 'PV heute'}
    CT = {'gruppe': 'rolle', 'einheit': 'ct/kWh', 'text': 'Preis'}

    def z(st, u, t='2026-12-20T12:00:00+00:00', **a):
        at = dict(a)
        if u is not None:
            at['unit_of_measurement'] = u
        return {'state': st, 'attributes': at, 'last_updated': t}
    ck(umrechnen(1.5, 'kW', 'W') == 1500.0 and umrechnen(2300, 'Wh', 'kWh') == 2.3 and umrechnen(0.3, '\u20ac/kWh', 'ct/kWh') == 30.0, 'umrechnen')
    ck(abs(umrechnen(120.0, 'EUR/MWh', 'ct/kWh') - 12.0) < 1e-9 and abs(umrechnen(293.15, 'K', '\u00b0C') - 20.0) < 1e-9, 'MWh, K')
    try:
        umrechnen(1, 'kWh', 'W')
        ck(False, 'andere Dimension wirft')
    except NormFehler:
        ck(True, '')
    ck(norm_eid('netz.w') == 'sensor.es_norm_netz_w' and norm_eid('pv.heute_kwh') == 'sensor.es_norm_pv_heute_kwh', 'norm_eid')
    # Paar (SMA): Bezug 0, Einspeisung 2900 -> -2900
    Z = {'sensor.ab': z('0', 'W'), 'sensor.su': z('2900', 'W', '2026-12-20T11:59:00+00:00')}
    s = zustand('netz.w', {'paar': ['sensor.ab', 'sensor.su']}, W, Z)
    ck(s['state'] == '-2900.0' and s['last_updated'].startswith('2026-12-20T11:59:00') and s['entity_id'] == 'sensor.es_norm_netz_w', 'paar %s' % s)
    # kW-Quelle, umkehren (Fronius-artig Einspeisung positiv)
    s = zustand('netz.w', {'quelle': 'sensor.g', 'umkehren': True}, W, {'sensor.g': z('1.85', 'kW')})
    ck(s['state'] == '-1850.0' and s['attributes']['unit_of_measurement'] == 'W', 'kW + umkehren %s' % s['state'])
    # Summe mit gemischten Einheiten
    s = zustand('pv.w', {'summe': ['sensor.a', 'sensor.b']}, W, {'sensor.a': z('612', 'W'), 'sensor.b': z('5.2', 'kW')})
    ck(s['state'] == '5812.0', 'summe %s' % s['state'])
    # eine Quelle tot -> unavailable mit Grund, nie 0
    g = {'summe': ['sensor.a', 'sensor.b'], 'gedreht': ['sensor.b']}   # RICHTUNG_V1
    s = zustand('pv.w', g, W, {'sensor.a': z('612', 'W'), 'sensor.b': z('-5.2', 'kW')})
    ck(s['state'] == '5812.0' and pruefe_form('pv.w', g, W) == [], 'RICHTUNG_V1 eine Quelle der Summe gedreht %s' % s['state'])
    ck(all(pruefe_form('pv.w', dict(g, **x), W) for x in ({'gedreht': []}, {'gedreht': ['sensor.c']}, {'gedreht': 'sensor.b'}, {'gedreht': ['sensor.b', 'sensor.b']}))
       and pruefe_form('pv.w', {'quelle': 'sensor.b', 'gedreht': ['sensor.b']}, W) and pruefe_form('pv.heute_kwh', g, dict(W, einheit='kWh')), 'RICHTUNG_V1 gedreht nur fuer Quellen einer Leistungs-Summe')
    s = zustand('pv.w', {'summe': ['sensor.a', 'sensor.b']}, W, {'sensor.a': z('612', 'W'), 'sensor.b': z('unavailable', 'kW')})
    ck(s['state'] == 'unavailable' and 'sensor.b' in s['attributes']['grund'], 'tot %s' % s)
    s = zustand('pv.w', {'quelle': 'sensor.a'}, W, {})
    ck(s['state'] == 'unavailable' and 'fehlt' in s['attributes']['grund'], 'fehlt')
    # ohne Einheit -> unavailable; mit einheit in der Form -> gerechnet
    ck(zustand('pv.w', {'quelle': 'sensor.a'}, W, {'sensor.a': z('3', None)})['state'] == 'unavailable', 'ohne Einheit')
    ck(zustand('pv.w', {'quelle': 'sensor.a', 'einheit': 'kW'}, W, {'sensor.a': z('3', None)})['state'] == '3000.0', 'einheit der Form')
    # falsche Dimension
    s = zustand('pv.w', {'quelle': 'sensor.a'}, W, {'sensor.a': z('3', 'kWh')})
    ck(s['state'] == 'unavailable' and 'leistung' in s['attributes']['grund'], 'Dimension %s' % s['attributes'].get('grund'))
    # nur plus / minus (Akku mit Vorzeichen, > 0 entlaedt -> lade_w = minus-Teil)
    ck(zustand('akku.lade_w', {'quelle': 'sensor.b', 'nur': 'minus'}, W, {'sensor.b': z('-1200', 'W')})['state'] == '1200.0', 'nur minus')
    ck(zustand('akku.lade_w', {'quelle': 'sensor.b', 'nur': 'minus'}, W, {'sensor.b': z('800', 'W')})['state'] == '0.0', 'nur minus 0')
    # Zaehler tag aus Gesamtzaehler in Wh
    s = zustand('pv.heute_kwh', {'quelle': 'sensor.t', 'zaehler': 'tag'}, KWH, {'sensor.t': z('45210900', 'Wh')}, basis={'sensor.t': '45192450'})
    ck(s['state'] == '18.45', 'zaehler tag %s' % s['state'])
    ck(zustand('pv.heute_kwh', {'quelle': 'sensor.t', 'zaehler': 'tag'}, KWH, {'sensor.t': z('5', 'kWh')})['state'] == 'unavailable', 'ohne Basis')
    ck(zustand('pv.heute_kwh', {'quelle': 'sensor.t', 'zaehler': 'tag'}, KWH, {'sensor.t': z('2', 'kWh')}, basis={'sensor.t': '900'})['state'] == '2.0', 'Ruecksprung')
    # Preis in EUR/MWh
    ck(zustand('preis.x', {'quelle': 'sensor.p'}, CT, {'sensor.p': z('85.3', '\u20ac/MWh')})['state'] == '8.53', 'Preis MWh')
    # Formfehler
    ck(pruefe_form('netz.w', {'quelle': 'sensor.a', 'summe': ['sensor.b', 'sensor.c']}, W) != [], 'zwei Formen')
    ck(pruefe_form('netz.w', {'paar': ['sensor.a']}, W) != [] and pruefe_form('pv.heute_kwh', {'paar': ['sensor.a', 'sensor.b']}, KWH) != [], 'paar falsch')
    ck(pruefe_form('netz.w', {'quelle': 'sensor.es_norm_pv_w'}, W) != [], 'Quelle normiert')
    ck(pruefe_form('netz.w', {'quelle': 'sensor.a', 'zaehler': 'tag'}, W) != [], 'zaehler an W')
    ck(pruefe_form('netz.w', {'quelle': 'sensor.a', 'xx': 1}, W) != [], 'fremder Schluessel')
    LW = dict(W, liste=True, hilfe={'art': 'jetzt'})   # LISTE_NORM_V1
    ck(pruefe_form('wp.el_w', {'quelle': 'sensor.a'}, LW) == [] == pruefe_form('wp.el_w', {'summe': ['sensor.a', 'sensor.b'], 'umkehren': True}, LW) and rolle_wert('wp.el_w', LW) == ['sensor.es_norm_wp_el_w']
       and rolle_wert('netz.w', W) == 'sensor.es_norm_netz_w', 'LISTE_NORM_V1 Liste aus einer Quelle oder ihrer Summe')
    ck(all(pruefe_form('wp.el_w', f_, e_) for f_, e_ in (({'paar': ['sensor.a', 'sensor.b']}, LW), ({'quelle': 'sensor.a', 'nur': 'plus'}, LW), ({'quelle': 'sensor.a'}, dict(LW, hilfe={'art': 'zaehler'})),
                                                          ({'quelle': 'sensor.a'}, dict(LW, einheit='kWh')), ({'quelle': 'sensor.a'}, dict(W, liste=True)))), 'LISTE_NORM_V1 nur Summen jetziger Leistungen')
    s = zustand('wp.el_w', {'summe': ['sensor.a', 'sensor.b']}, LW, {'sensor.a': z('-0.4', 'kW'), 'sensor.b': z('300', 'W')})
    ck(s['state'] == '700.0', 'LISTE_NORM_V1 ein verkehrt eingebauter Wandler zaehlt als Betrag, wie bei jedem Leser %s' % s['state'])
    ck(pruefe_form('pv.ac_w', {'quelle': 'sensor.a'}, LW) == [] and pruefe_form('pv.ac_w', {'summe': ['sensor.a', 'sensor.b']}, LW) != [], 'LISTE_NORM_V1 Wechselrichter nie als Summe: nachts meldet einer nichts')
    s = zustand('wp.el_w', {'summe': ['sensor.a', 'sensor.b']}, LW, {'sensor.a': {'state': '1.2', 'attributes': {'unit_of_measurement': 'kW'}}, 'sensor.b': {'state': '300', 'attributes': {'unit_of_measurement': 'W'}}})
    ck(s['state'] == '1500.0' and s['entity_id'] == 'sensor.es_norm_wp_el_w', 'LISTE_NORM_V1 jede Quelle mit ihrer Einheit %s' % s['state'])
    ck(pruefe_form('auto.verbunden', {'quelle': 'sensor.a'}, {'gruppe': 'rolle'}) != [], 'ohne Einheit')
    ck(pruefe_form('netz.w', {'paar': ['sensor.a', 'sensor.b'], 'umkehren': True}, W) == [], 'gueltig')
    # ZUSTAND_V1: Verdichter aus Hz bzw. Text
    VD = {'gruppe': 'rolle', 'domain': ['binary_sensor'], 'einheit': None, 'text': 'Verdichter'}
    s = zustand('wp.verdichter', {'quelle': 'sensor.hz', 'an_wenn': {'op': '>', 'wert': 5}}, VD, {'sensor.hz': z('38', 'Hz')})
    ck(s['state'] == 'on' and s['entity_id'] == 'binary_sensor.es_norm_wp_verdichter' and 'unit_of_measurement' not in s['attributes'], 'an_wenn %s' % s)
    ck(zustand('wp.verdichter', {'quelle': 'sensor.hz', 'an_wenn': {'op': '>', 'wert': 5}}, VD, {'sensor.hz': z('0', 'Hz')})['state'] == 'off', 'an_wenn aus')
    ck(zustand('wp.verdichter', {'quelle': 'sensor.w', 'an_wenn': {'op': '>=', 'wert': 300}, 'einheit': 'W'}, VD, {'sensor.w': z('0.4', 'kW')})['state'] == 'on', 'an_wenn mit Einheit')
    ck(zustand('wp.verdichter', {'quelle': 'sensor.t', 'an_wenn_text': ['Heizen', 'Warmwasser']}, VD, {'sensor.t': z('heizen', None)})['state'] == 'on', 'an_wenn_text')
    ck(zustand('wp.verdichter', {'quelle': 'sensor.t', 'an_wenn_text': ['Heizen']}, VD, {'sensor.t': z('unavailable', None)})['state'] == 'unavailable', 'an_wenn tot')
    ck(pruefe_form('wp.verdichter', {'quelle': 'sensor.t', 'an_wenn': {'op': '~', 'wert': 1}}, VD) != [] and pruefe_form('netz.w', {'quelle': 'sensor.t', 'an_wenn': {'op': '>', 'wert': 1}}, W) != [], 'an_wenn falsch')
    ck(pruefe_form('wp.verdichter', {'quelle': 'sensor.t', 'an_wenn': {'op': '>', 'wert': 1}, 'an_wenn_text': ['a']}, VD) != [], 'an_wenn doppelt')
    ck(norm_eid('netz.w', W) == 'sensor.es_norm_netz_w' and ist_norm('binary_sensor.es_norm_wp_verdichter') and not ist_norm('sensor.netz'), 'ist_norm')
    # Reihe: Paar mit Schritt-Halten
    t0 = _dt.datetime(2026, 12, 20, 10, 0, tzinfo=_dt.timezone.utc)
    R = {'sensor.ab': [(t0, '100'), (t0 + _dt.timedelta(minutes=10), '0')], 'sensor.su': [(t0 + _dt.timedelta(minutes=5), '400')]}
    r = reihe('netz.w', {'paar': ['sensor.ab', 'sensor.su']}, W, R, {'sensor.ab': 'W', 'sensor.su': 'W'})
    ck([v for _, v in r] == [None, -300.0, -400.0], 'reihe paar %s' % r)
    # Reihe: zaehler tag ueber Mitternacht
    R = {'sensor.t': [(t0.replace(hour=22), '10.0'), (t0.replace(hour=23), '12.0'), (t0 + _dt.timedelta(days=1, hours=-9), '13.5'), (t0 + _dt.timedelta(days=1), '15.0')]}
    r = reihe('pv.heute_kwh', {'quelle': 'sensor.t', 'zaehler': 'tag'}, KWH, R, {'sensor.t': 'kWh'}, _dt.timezone.utc)
    ck([v for _, v in r] == [0.0, 2.0, 1.5, 3.0], 'reihe tag: neuer Tag ab dem um Mitternacht gehaltenen Stand %s' % r)
    ck(reihe('pv.heute_kwh', {'quelle': 'sensor.t', 'zaehler': 'tag'}, KWH, R, {'sensor.t': 'kWh'}) == [], 'reihe tag ohne Zeitzone: keine Reihe')
    Rz = {'sensor.t': [(t0.replace(hour=1), '45210.9'), (t0.replace(hour=2), '45210.8'), (t0.replace(hour=3), '45215.0'), (t0.replace(hour=4), '40000'), (t0.replace(hour=5), '3')]}
    rz = [v for _, v in reihe('pv.heute_kwh', {'quelle': 'sensor.t', 'zaehler': 'tag'}, KWH, Rz, {'sensor.t': 'kWh'}, _dt.timezone.utc)]
    ck(rz[:3] == [0.0, 0.0, 4.1] and rz[3] is None and rz[4] == 3.0, 'reihe tag: Zittern 0, Sprung dazwischen ohne Wert, Neustart ab neu %s' % rz)
    ck(tag_wert(45210.8, 45210.9)[0] == 0.0 and tag_wert(3.0, 45210.9)[:2] == (3.0, 'Zaehler neu gestartet (45210.9 -> 3.0)') and tag_wert(40000.0, 45210.9)[0] is None
       and tag_wert(12.0, 10.0)[0] == 2.0, 'tag_wert Zittern/Neustart/Sprung')
    zk = zustand('netz.w', 'sensor.x', W, {})
    ck(zk['state'] == 'unavailable' and zk['attributes'].get('grund'), 'zustand mit kaputter Form: unavailable mit Grund, wirft nicht')
    zr = zustand('pv.heute_kwh', {'quelle': 'sensor.t', 'zaehler': 'tag'}, KWH, {'sensor.t': {'state': '40000', 'attributes': {'unit_of_measurement': 'kWh'}}}, basis={'sensor.t': '45210.9'})
    ck(zr['state'] == 'unavailable' and 'sprang zurueck' in zr['attributes'].get('grund', ''), 'zustand zaehler tag: Sprung -> unavailable mit Grund %s' % zr['attributes'].get('grund'))
    # VERLAUF_V1: HA-Formen
    SP = spec_aus({'normierung': {'netz.w': {'paar': ['sensor.ab', 'sensor.su']}, 'wp.verdichter': {'quelle': 'sensor.hz', 'an_wenn': {'op': '>', 'wert': 5}}}},
                  {'eintraege': {'netz.w': W, 'wp.verdichter': VD}})
    ck(sorted(SP) == ['binary_sensor.es_norm_wp_verdichter', 'sensor.es_norm_netz_w'], 'spec_aus %s' % sorted(SP))
    # KUEHLT_TOR_V1
    KK = {'eintraege': {'wp.verdichter': VD, 'wp.kuehlt': {'gruppe': 'rolle', 'domain': ['binary_sensor'], 'platz': 'waermepumpe', 'feld': 'kuehlt', 'aus_text': 'wp.verdichter',
                                                           'zustand_text': {'ohne': ['heat pump'], 'an': ['cooling'], 'aus': ['off', 'heat', 'dhw'], 'offen': ['passive'], 'sonst': 'aus'}}}}
    AK = lambda L, **r: {'dinge': [{'platz': 'waermepumpe', 'rollen': dict({'laeuft': 'binary_sensor.es_norm_wp_verdichter'}, **r)}], 'normierung': {'wp.verdichter': {'quelle': 'sensor.t', 'an_wenn_text': L}}}
    SK = spec_aus(AK(['heating', 'cooling', 'heat_cool', 'DHW + cooling', 'Heat pump cooling', 'passive cooling']), KK)
    ck(SK.get('binary_sensor.es_norm_wp_kuehlt', (0, 0))[1] == {'quelle': 'sensor.t', 'an_wenn_text': ['cooling', 'Heat pump cooling']}
       and [sorted(spec_aus(x, KK)) for x in (AK(['heating', 'heat_cool']), AK(['cooling'], kuehlt='binary_sensor.k'))] == [['binary_sensor.es_norm_wp_verdichter']] * 2, 'KUEHLT_TOR_V1 spec_aus %s' % SK)
    ck(verlauf_eids(['sensor.x', 'sensor.es_norm_netz_w', 'sensor.ab'], SP) == (['sensor.x', 'sensor.ab', 'sensor.su'], ['sensor.es_norm_netz_w']), 'verlauf_eids')
    H = [[{'entity_id': 'sensor.x', 'state': '1', 'last_changed': '2026-12-20T10:00:00+00:00'}],
         [{'entity_id': 'sensor.ab', 'state': '100', 'attributes': {'unit_of_measurement': 'W'}, 'last_changed': '2026-12-20T10:00:00+00:00'},
          {'state': '0', 'last_changed': '2026-12-20T10:10:00+00:00'}],
         [{'entity_id': 'sensor.su', 'state': '0.4', 'attributes': {'unit_of_measurement': 'kW'}, 'last_changed': '2026-12-20T10:05:00+00:00'},
          {'state': '0.4', 'last_changed': '2026-12-20T10:07:00+00:00'}]]
    V = verlauf_bilden(H, ['sensor.x', 'sensor.es_norm_netz_w'], SP, minimal=True)
    ck(len(V) == 2 and V[0] is H[0] and [p['state'] for p in V[1]] == ['unavailable', '-300.0', '-400.0'] and V[1][0]['entity_id'] == 'sensor.es_norm_netz_w'
       and V[1][0]['attributes']['unit_of_measurement'] == 'W' and sorted(V[1][1]) == ['last_changed', 'state'], 'verlauf_bilden %s' % V)
    Hv = [[{'entity_id': 'sensor.hz', 'state': '0', 'last_changed': '2026-12-20T10:00:00+00:00'}, {'state': '40', 'last_changed': '2026-12-20T10:30:00+00:00'}]]
    V = verlauf_bilden(Hv, ['binary_sensor.es_norm_wp_verdichter'], SP, ohne_attribute=True)
    ck([p['state'] for p in V[0]] == ['off', 'on'] and V[0][0]['attributes'] == {}, 'verlauf an_wenn %s' % V)
    ck(basis_aus_verlauf([[{'entity_id': 'sensor.t', 'state': 'unknown'}, {'state': '12.5'}]]) == {} and
       basis_aus_verlauf([[{'entity_id': 'sensor.t', 'state': '10.5'}, {'state': '12.5'}]]) == {'sensor.t': '10.5'}, 'basis_aus_verlauf: nur der Stand um Mitternacht')
    Ht = [[{'entity_id': 'sensor.t', 'state': '100', 'last_changed': '2026-12-20T00:00:00+00:00'}, {'state': '105', 'last_changed': '2026-12-20T09:00:00+00:00'},
           {'state': '107', 'last_changed': '2026-12-20T10:00:00+00:00'}]]
    SPt = {'sensor.es_norm_pv_heute_kwh': ('pv.heute_kwh', {'quelle': 'sensor.t', 'zaehler': 'tag'}, KWH)}
    Vt = verlauf_bilden(Ht, ['sensor.es_norm_pv_heute_kwh'], SPt, {'sensor.t': 'kWh'}, True, True, _dt.timezone.utc, _dt.datetime(2026, 12, 20, 9, 30, tzinfo=_dt.timezone.utc))
    ck([(p['last_changed'][11:16], p['state']) for p in Vt[0]] == [('09:30', '5.0'), ('10:00', '7.0')], 'verlauf_bilden zaehler tag ab Mitternacht, geschnitten bei ab %s' % Vt)
    Zd = zustaende_dazu({'sensor.ab': z('0', 'W'), 'sensor.su': z('100', 'W'), 'sensor.hz': z('9', 'Hz')}, SP)
    ck(Zd['sensor.es_norm_netz_w']['state'] == '-100.0' and Zd['binary_sensor.es_norm_wp_verdichter']['state'] == 'on', 'zustaende_dazu')
    ck(zustaende_dazu({'sensor.es_norm_netz_w': {'state': '5', 'attributes': {'fassung': FASSUNG}}}, SP).get('sensor.es_norm_netz_w') is None, 'schon gerechnet bleibt')
    # ATTRIBUT_V1: die Temperatur eines Boilers oder Thermostats steht in einer Zusatzangabe
    C = {'gruppe': 'rolle', 'einheit': '\u00b0C', 'text': 'Warmwasser oben'}
    FA = {'quelle': 'water_heater.b', 'attribut': 'current_temperature', 'einheit': '\u00b0C'}
    wh = lambda st, c, **a: {'state': st, 'attributes': dict({'current_temperature': c, 'temperature': 55, 'friendly_name': 'Boiler'}, **a), 'last_changed': '2026-12-20T03:00:00+00:00', 'last_updated': '2026-12-20T12:00:00+00:00'}
    s = zustand('ww.oben_c', FA, C, {'water_heater.b': wh('eco', 47.5)})
    ck(pruefe_form('ww.oben_c', FA, C) == [] and s['state'] == '47.5' and s['attributes']['unit_of_measurement'] == '\u00b0C' and s['attributes']['device_class'] == 'temperature'
       and s['attributes']['quellen'] == {'water_heater.b': '47.5'} and s['last_updated'].startswith('2026-12-20T12:00'), 'ATTRIBUT_V1 Wert %s' % s)
    ck([zustand('ww.oben_c', FA, C, {'water_heater.b': wh(st, 40)})['state'] for st in ('off', 'unknown', 'unavailable')] == ['40.0', '40.0', 'unavailable'], 'ATTRIBUT_V1 aus misst, nicht erreichbar nicht')
    s = zustand('ww.oben_c', FA, C, {'water_heater.b': wh('eco', None)})
    ck(s['state'] == 'unavailable' and 'keine Temperatur' in s['attributes']['grund'] and zustand('ww.oben_c', FA, C, {'water_heater.b': wh('eco', 'warm')})['state'] == 'unavailable'
       and 'fehlt' in zustand('ww.oben_c', FA, C, {})['attributes']['grund'], 'ATTRIBUT_V1 ohne Zusatzangabe kein Wert %s' % s)
    ck(zustand('ww.oben_c', dict(FA, einheit='\u00b0F'), C, {'water_heater.b': wh('eco', 122)})['state'] == '50.0', 'ATTRIBUT_V1 Fahrenheit')
    ck(all(pruefe_form('ww.oben_c', f_, C) for f_ in (dict(FA, attribut='temperature'), dict(FA, attribut=['x']), dict(FA, quelle='sensor.b'), {'quelle': 'water_heater.b', 'attribut': 'current_temperature'},
                                                      {'summe': ['climate.a', 'climate.b'], 'attribut': 'current_temperature', 'einheit': '\u00b0C'}))
       and pruefe_form('pv.w', dict(FA, einheit='W'), W), 'ATTRIBUT_V1 falsche Formen')
    SA = {'sensor.es_norm_ww_oben_c': ('ww.oben_c', FA, C)}
    hp = lambda st, c, lc, lu: {'entity_id': 'water_heater.b', 'state': st, 'attributes': {'current_temperature': c}, 'last_changed': '2026-12-20T%s:00+00:00' % lc, 'last_updated': '2026-12-20T%s:00+00:00' % lu}
    Ha = [[hp('eco', 40, '03:00', '03:00'), hp('eco', 41, '03:00', '05:00'), dict(hp('off', 0, '06:00', '06:00'), attributes={}), hp('off', 41, '06:00', '06:30'), hp('unavailable', None, '07:00', '07:00'), hp('eco', 44, '08:00', '08:00')]]
    V = verlauf_bilden([[{'entity_id': 'water_heater.b', 'state': 'eco', 'last_changed': '2026-12-20T03:00:00+00:00'}]], list(SA), SA, minimal=True, ohne_attribute=True, mit_attributen=Ha)
    ck([(p['last_changed'][11:16], p['state']) for p in V[0]] == [('03:00', '40.0'), ('05:00', '41.0'), ('07:00', 'unavailable'), ('08:00', '44.0')] and V == verlauf_bilden(Ha, list(SA), SA, minimal=True, ohne_attribute=True),
       'ATTRIBUT_V1 Verlauf nach last_updated %s' % V)
    ck(attribut_quellen(['sensor.x'] + list(SA), dict(SP, **SA)) == ['water_heater.b'] and attribut_quellen(['sensor.es_norm_netz_w'], SP) == []
       and (attribut_von('climate.a'), attribut_von('sensor.a'), attribut_von(None)) == ('current_temperature', None, None), 'ATTRIBUT_V1 Quellen')
    # FUEHLER_ECHT_V1: was dort niemand messen kann, ist kein Messwert
    ft = lambda w, *r, **a: echt_zustand({'entity_id': 'sensor.f', 'state': w, 'attributes': dict({'unit_of_measurement': '\u00b0C', 'friendly_name': 'F'}, **a), 'last_updated': 'T'}, r)['state']
    r_ = [[ft(w, k) == 'unavailable' for w in ('0', '0.9', '-127', '110.1', '125', '3276.7', '6553.5', '-3276.8')] for k in ('puffer.oben_c', 'puffer.mitte_c', 'puffer.unten_c', 'wp.puffer_c', 'ww.oben_c', 'ww.unten_c')]
    ck(r_ == [[True] * 8] * 6, 'FUEHLER_ECHT_V1 Wasser: %s' % r_)
    ck([ft(w, 'puffer.oben_c') for w in ('1', '4.5', '85', '95', '110')] == ['1', '4.5', '85', '95', '110'], 'FUEHLER_ECHT_V1 Wasser: echte Werte bleiben, auch 85 Grad')
    ck([ft(w, 'aussen.kessel_c') for w in ('0', '0.4', '-25', '45', '-127', '85', '3276.7')] == ['0', '0.4', '-25', '45'] + ['unavailable'] * 3, 'FUEHLER_ECHT_V1 draussen: 0 Grad ist Wetter')
    ck([ft(w, 'kessel.abgas_c') for w in ('0', '20', '240', '800', '3276.7', '-127')] == ['0', '20', '240', '800'] + ['unavailable'] * 2, 'FUEHLER_ECHT_V1 Abgas: der Kessel brennt nicht fuer immer')
    ck([[ft(w, k) for w in ('0', '-0.9', '1.2', '-4', '61', '-127')] for k in ('haus.eg_c', 'haus.mittel_c')] == [['unavailable'] * 2 + ['1.2', '-4'] + ['unavailable'] * 2] * 2, 'FUEHLER_ECHT_V1 Raum')
    ck([ft(w, 'puffer.oben_c', unit_of_measurement='\u00b0F') for w in ('32', '140', '257')] == ['unavailable', '140', 'unavailable'], 'FUEHLER_ECHT_V1 Fahrenheit')
    ck(ft('0', 'ww.oben_c', 'aussen.kessel_c') == '0' and ft('3276.7', 'netz.w') == '3276.7' and ft('0') == '0' and ft('unknown', 'ww.oben_c') == 'unknown' and echt_zustand(None, ['ww.oben_c']) is None
       and ft('0', 'ww.oben_c', unit_of_measurement=None) == 'unavailable', 'FUEHLER_ECHT_V1: ein Ort, an dem es echt sein kann, genuegt; ohne Grenzen, ohne Zahl und ohne Zustand unveraendert')
    z_ = {'entity_id': 'sensor.f', 'state': '3276.7', 'attributes': {'unit_of_measurement': '\u00b0C'}, 'last_updated': 'T'}; y_ = echt_zustand(z_, ['puffer.oben_c'])
    ck(z_['state'] == '3276.7' and 'es_unecht' not in z_['attributes'] and y_['attributes']['es_unecht'] == '3276.7' and '3276.7' in y_['attributes']['grund'] and y_['last_updated'] == 'T', 'FUEHLER_ECHT_V1: das Original bleibt, Zahl und Grund stehen dabei %s' % y_)
    A_ = {'zuordnung': {'aussen.kessel_c': 'sensor.a'}, 'dinge': [{'platz': 'puffer', 'rollen': {'oben_c': 'sensor.o', 'unten_c': 'sensor.es_norm_puffer_unten_c', 'inhalt_kwh': 'sensor.i'}}, {'platz': 'waermepumpe', 'rollen': {'puffer_c': 'sensor.o'}}, 5]}
    K_ = {'eintraege': dict({k: {'platz': k.split('.')[0], 'feld': k.split('.')[1]} for k in ECHT}, **{'wp.puffer_c': {'platz': 'waermepumpe', 'feld': 'puffer_c'}})}
    ck(echt_spec(A_, K_) == {'sensor.a': ['aussen.kessel_c'], 'sensor.o': ['puffer.oben_c', 'wp.puffer_c'], 'sensor.es_norm_puffer_unten_c': ['puffer.unten_c']} and echt_spec(None, None) == {} == echt_spec({}, {}), 'FUEHLER_ECHT_V1 Zuordnung %s' % echt_spec(A_, K_))
    ck([unten_echt(*t) for t in ((85, [30, 32]), (65.0, [45.0, 40.0]), (47, [30, 32]), (47.1, [30, 32]), (85, [None, None]), (None, [30]), (30, [60, None]))] == [False, False, True, False, True, True, True], 'FUEHLER_ECHT_V1: unten nie viel waermer als oben')
    return (not fehl, n[0], fehl)


if __name__ == '__main__':
    import sys
    ok, n, f = selbsttest()
    print('NORM_V1 selbsttest: %s %d Pruefungen' % ('OK' if ok else 'FEHL', n))
    for x in f:
        print('  FEHL', x)
    sys.exit(0 if ok else 1)
