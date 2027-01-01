# -*- coding: ascii -*-
"""reihen.py  REIHEN_V1 (24.11.2026, Bauplan S2 Teil b) -- die EINE Lese-Stelle der Lerner fuer HA-Reihen.

Eine Reihe kommt entweder aus Influx (die Abfrage von heute, Zeichen fuer Zeichen) oder aus dem Mitschnitt des Motors
(~/motor/lauf/mitschnitt/<JJJJMMTT>/<entity_id>.jsonl bzw. .jsonl.gz, SCHNITTSTELLE_MOTOR_V1 Abschnitt 5). Der Schalter steht
an genau EINER Stelle: QUELLE unten. Mit QUELLE = 'influx' rechnet alles wie vorher (dieselbe Abfrage, derselbe Transport,
derselbe CSV-Leser beim Aufrufer). Mit 'mitschnitt' baut diese Datei aus den Rohpunkten dieselbe Flux-CSV-Antwort nach, die
der Aufrufer dann mit seinem unveraenderten Leser liest (modell.pl_csv_lesen, lernen.zeilen).
Rueckweg: sed -i "s/^QUELLE = 'mitschnitt'/QUELLE = 'influx'/" ~/basis/reihen.py

Leser: modell.py pl_serie (1-min-Mittel, Geraeteprofile) und nl_serie (15-min-Mittel, Nachlauf), lernen.py reihe (Fenster mit
last/mean je Einheit) und seit REIHEN_V2 lernen.py skala_pruefen (letzter: der letzte Punkt je Einheit im Bereich, Flux last());
werkzeug/mitschnitt_vergleich.py (Mitschnitt gegen Influx, nur lesend). Gate: werkzeug/reihen_gate.py.

Flux-Semantik, auf die sich der Nachbau stuetzt (Belegart in Klammern):
 F1 aggregateWindow(every) = window() + fn + Zeitstempel aus timeSrc (Vorgabe "_stop" = Fensterende) (Doku gelesen:
    docs.influxdata.com/flux/v0/stdlib/universe/aggregatewindow, timeSrc default _stop).
 F2 Eine Zeile gehoert in das Fenster mit _start <= _time < _stop (Doku/Forum InfluxData gelesen).
 F3 Fenstergrenzen an der Epoche ausgerichtet (offset 0s, location UTC); fuer 1m, 15m, 1h gleich der Ortszeit, weil Berlin
    ganze Stunden versetzt ist (Doku nennt die Epoche ausdruecklich nur fuer 1w -- fuer m/h Vermutung, Standard-Verhalten).
 F4 Das erste und das letzte Fenster werden auf die Range-Grenzen gekappt: das letzte Fenster endet bei stop (Zeitstempel
    = stop, nicht die naechste volle Minute), das erste beginnt bei start (bei timeSrc "_start" ist der erste Zeitstempel =
    start). Letzte Grenze: Doku-Beispiel gelesen (Wochenfenster, letzte Zeile 23:59:59 = Range-Stop); erste Grenze: Vermutung
    (gleiche Regel). Beim Influx-Weg mit range(start: -Nd) ist stop = now() der Abfrage und start = now() - N x 24 h (Flux:
    1d = 24 h in UTC) -- der Mitschnitt-Weg nimmt dafuer die Uhr der Maschine beim Aufruf (_jetzt), die beiden Wege sehen
    also nie exakt dasselbe Jetzt (der Unterschied liegt nur im letzten, gekappten Fenster).
 F5 createEmpty: true -> ein leeres Fenster liefert eine Zeile mit _value null; false -> keine Zeile (Doku gelesen).
    Ohne eine einzige Zeile im Bereich gibt es die Tabelle gar nicht -- also auch keine leeren Fenster (Vermutung, Standard).
 F6 fill(usePrevious: true) ersetzt null durch den letzten Nicht-null-Wert derselben Tabelle; fuehrende null bleiben (Doku).
 F7 mean = Summe / Anzahl der Zeilen im Fenster; last = die zeitlich letzte Zeile im Fenster (Doku; Rundung von mean in Go
    gegen Python nicht gemessen -- der Vergleich arbeitet mit 1e-6 relativ).
 F8 Eine Tabelle je Serie: _measurement (= Einheit) + Tags (domain, entity_id = Objekt-ID ohne Domain) + _field. Wechselt
    die Einheit, gibt es zwei Tabellen; jede wird fuer sich gefenstert. Reihenfolge der Tabellen in der Antwort: nach
    Serienschluessel, also Einheit, dann domain (Vermutung, aus dem Speicher-Layout; zaehlt nur, wo zwei Tabellen dasselbe
    Fenster tragen und der Leser per Zeitstempel ueberschreibt -- lernen.reihe). Weitere Tags (tags_attributes, globale
    tags) kennt der Nachbau nicht: wechselt so ein Tag, haette Influx eine Tabelle mehr (Vermutung, Konfiguration unbekannt).
 F9 Gleicher Zeitstempel in derselben Serie = derselbe Punkt, der zuletzt geschriebene gilt (Doku InfluxDB, Punkt-Identitaet).
    Nachgebaut je Ordner-Tag (ein Punkt steht nur im Ordner seines Ortstags); gelesen wird Ordner fuer Ordner in Fenster-Akkus
    (gemessen 24.11.: 60 Tage mit einem Punkt alle 5 s = 1,04 Mio. Punkte -> 3,6 s, 57 MB statt 332 MB mit allen Punkten).

HA-Seite (Quelle homeassistant/components/influxdb/__init__.py gelesen, 24.11.2026): ein Punkt je state_changed-Ereignis
(Zustand oder Attribut), Zeit = event.time_fired; Zustand unknown, unavailable oder '' -> kein Punkt; Feld value =
float(Zustand), sonst state_as_number (on/open/home/locked/above_horizon -> 1, off/closed/not_home/unlocked/below_horizon
-> 0; die Liste aus Erinnerung, nicht gelesen), sonst nur ein Feld state (kein value -> hier fehlend); nicht endliche Zahl
(nan/inf) -> kein value. _measurement = unit_of_measurement, ohne Einheit die volle entity_id (ohne default_measurement in
der HA-Konfiguration -- Vermutung). Mitschnitt-Zeilen mit "i": 1 (Stand beim Verbinden) sind kein Ereignis -> nie ein Punkt.
Offen: ob der Motor t = time_fired schreibt (Schnittstelle sagt nur "epoch s").

Nur Standardbibliothek, Python >= 3.9.
"""
import datetime as _dt
import glob
import gzip
import json
import math
import os
import sys
import time
import urllib.parse as _up
import urllib.request as _ur

VERSION = 'REIHEN_V2'   # LETZTER_V1 (08.12.2026, Buendel e5212b, BAU_2026-12-46 N2): vierte Lese-Stelle letzter() fuer lernen.skala_pruefen (bis LERNEN_V6 eine eigene Influx-Abfrage am Schalter vorbei). V1 (24.11.2026): mittel_1m, mittel_15m, fenster
QUELLE = 'mitschnitt'   # REIHEN_V1: der EINE Schalter -- 'influx' (wie bisher) oder 'mitschnitt' (Motor, S2a). UMGESCHALTET_V1 (07.12.2026, RESTPLAN P2): nach mitschnitt_vergleich --alle GLEICH
QUELLEN = ('influx', 'mitschnitt')
ORDNER = os.path.join(os.path.expanduser('~'), 'motor', 'lauf', 'mitschnitt')
_jetzt = time.time   # Uhr des Mitschnitt-Wegs fuer range(start: -Nd) (das Gate setzt sie fest)

_EINS = ('on', 'locked', 'above_horizon', 'open', 'home')
_NULL = ('off', 'unlocked', 'below_horizon', 'closed', 'not_home')
_UTC = _dt.timezone.utc
NORM_REIHEN = True   # NORM_REIHEN_V1 (20.12.2026, doku BAU_2026-12-70). Rueckweg: sed -i 's/^NORM_REIHEN = True/NORM_REIHEN = False/' basis/reihen.py
_NORM_SPEC = None    # Selbsttest/Gate: {norm_eid: (schluessel, form, eintrag)} fest; sonst aus basis.anlage


def _norm_laden():
    """NORM_V1: basis/norm.py neben dieser Datei -- als Paket-Teil, sonst ueber den Pfad (der Verteiler und Gates laden basis-Dateien per
    Dateipfad, ohne Paket); fehlt die Datei (allein kopiert), None: ohne Normierung im Standort aendert sich nichts, mit ihr nennt pruefe() es."""
    try:
        from . import norm as n
        return n
    except ImportError:
        pass
    import importlib.util as _ilu
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'norm.py')
    m = sys.modules.get('es_basis_norm')
    if m is not None and getattr(m, '__file__', None) == p:
        return m
    if not os.path.isfile(p):
        return None
    sp = _ilu.spec_from_file_location('es_basis_norm', p)
    m = _ilu.module_from_spec(sp)
    sp.loader.exec_module(m)
    sys.modules['es_basis_norm'] = m
    return m


def _norm():
    return _norm_laden()


def _norm_spec():
    """NORM_REIHEN_V1: -> {norm_eid: (schluessel, form, eintrag)} des Standorts; {} ohne Normierung, ohne Standort oder bei einem Fehler
    (dann fehlen die Norm-Reihen -- fail-safe; anlage.pruefe() nennt den Fehler)."""
    if not NORM_REIHEN:
        return {}
    if _NORM_SPEC is not None:
        return _NORM_SPEC
    try:
        if _norm() is None:
            return {}
        try:
            from . import anlage as a
        except ImportError:
            import anlage as a
        return a.norm_quellen()
    except Exception:
        return {}


def _ortszone():
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(os.environ.get('TZ') or 'Europe/Berlin')
    except Exception:
        return None


def _faellt(L):
    """zaehlt er je Tag? Dann faellt er in dieser Reihe einmal auf weniger als die Haelfte; ein Gesamtzaehler faellt nie"""
    W = [v for _t, v in L if v is not None]
    return any(y < 0.5 * x for x, y in zip(W, W[1:]))


def _stand_bis_nachts(L, taeglich, n, tz):
    """AUSFALL_REIHE_V1: ein Zaehler (kWh) behaelt seinen Stand, auch wenn sein Geraet schlaeft. Zaehlt er je Tag, dann nur bis Mitternacht: danach gaelte sonst der Ertrag von gestern fuer heute,
    bis er sich wieder meldet."""
    out = []
    for i, (t, v) in enumerate(L):
        if v is not None:
            out.append((t, v))
        elif taeglich:
            m = n.mitternacht(n.mitternacht(t, tz) + _dt.timedelta(hours=30), tz).astimezone(_UTC)   # die naechste, auch am Tag der Zeitumstellung
            if i + 1 == len(L) or L[i + 1][0] > m:
                out.append((m, None))
    return out


def _norm_punkte(eid, sp, a, b, o, info):
    """NORM_REIHEN_V1: Punkte einer Norm-Entity im Bereich [a, b) -> [(t, wert, einheit der Rolle)] aus den Rohpunkten ihrer Quellen
    (je Punkt nach seiner Einheit umgerechnet; zwischen zwei Punkten gilt der letzte Wert jeder Quelle, wie basis/norm.reihe).
    zaehler tag liest ab Mitternacht des ersten Tags (sonst fehlte der Anfangsstand). Reihen-Rollen (reihe) und an/aus haben keine Reihe."""
    n = _norm()
    k, f, x = sp[eid]
    if not isinstance(f, dict) or 'reihe' in f or 'an_wenn' in f or 'an_wenn_text' in f or 'attribut' in f:   # ATTRIBUT_V1: gespeichert ist nur der Zustand ("eco"), nie die Temperatur
        return []
    soll = n.einheit((x or {}).get('einheit'))
    tz = _ortszone()
    a0 = a
    if f.get('zaehler') == 'tag':
        a0 = n.mitternacht(_dt.datetime.fromtimestamp(a, _UTC), tz).timestamp()
    R = {}
    Q = n.quellen(f); aus = AUSFALL_REIHE and len(Q) > 1 and (soll in ('W', 'kW', 'MW') or soll in ('Wh', 'kWh', 'MWh') and f.get('zaehler') != 'tag')
    for q in Q:
        L = []
        for tag in _tage(a0, b):
            for t, w, u in _ordner_punkte(q, tag, a0, b, o, info, aus):
                try:
                    v = None if w is None else n.umrechnen(w, n.einheit(f.get('einheit') or u), soll)
                except Exception:
                    v = None
                L.append((_dt.datetime.fromtimestamp(t, _UTC), v))
        L.sort(key=lambda p: p[0])
        R[q] = L
    if aus and soll not in ('W', 'kW', 'MW'):
        je_tag = any(_faellt(L) for L in R.values())   # einer genuegt: die Zaehler einer Summe zaehlen gleich, und wer gleich am ersten Tag fuer immer ausfiel, zeigt es selbst nicht mehr
        R = {q: _stand_bis_nachts(L, je_tag, n, tz) for q, L in R.items()}
    f2 = {kk: vv for kk, vv in f.items() if kk != 'einheit'}
    out = []
    for t, v in n.reihe(k, f2, x, R, {q: (x or {}).get('einheit') for q in R}, tz):
        ts = t.timestamp()
        if v is not None and a <= ts < b:
            out.append((ts, float(v), (x or {}).get('einheit')))
    return out


def quelle():
    """-> der Schalter; ein unbekannter Wert ist ein Fehler (nie still Influx)."""
    if QUELLE not in QUELLEN:
        raise ValueError('reihen: QUELLE %r unbekannt (erlaubt: %s)' % (QUELLE, ', '.join(QUELLEN)))
    return QUELLE


# ---------------------------------------------------------------- Influx (die Abfragen von heute, Zeichen fuer Zeichen)
def flux_1m(bucket, tage, oid):
    """modell.pl_serie bis MODELL_V32"""
    return ('from(bucket: "%s") |> range(start: -%dd) '
            '|> filter(fn: (r) => r._measurement == "W" and r._field == "value" and r.entity_id == "%s") '
            '|> aggregateWindow(every: 1m, fn: mean, createEmpty: true) |> fill(usePrevious: true) '
            '|> keep(columns: ["_time", "_value"])' % (bucket, tage, oid))


def flux_15m(bucket, tage, oid):
    """modell.nl_serie bis MODELL_V32"""
    return ('from(bucket: "%s") |> range(start: -%dd) '
            '|> filter(fn: (r) => r._measurement == "W" and r._field == "value" and r.entity_id == "%s") '
            '|> aggregateWindow(every: 15m, fn: mean, createEmpty: true, timeSrc: "_start") '
            '|> keep(columns: ["_time", "_value"])' % (bucket, tage, oid))


def iso_z(t):
    """wie lernen.iso_z: UTC, ganze Sekunden (abgeschnitten)"""
    return t.astimezone(_UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def flux_fenster(bucket, eid, start, stop, fenster, fn):
    """lernen.reihe bis LERNEN_V5"""
    return ('from(bucket: "%s")\n  |> range(start: %s, stop: %s)\n'
            '  |> filter(fn: (r) => r.entity_id == "%s" and r._field == "value")\n'
            '  |> aggregateWindow(every: %s, fn: %s, createEmpty: false)\n'
            '  |> keep(columns: ["_time", "_value", "_measurement"])\n' % (bucket, iso_z(start), iso_z(stop), eid, fenster, fn))


def flux_letzter(bucket, eid, start, stop):
    """lernen.skala_pruefen bis LERNEN_V6"""
    return ('from(bucket: "%s")\n  |> range(start: %s, stop: %s)\n'
            '  |> filter(fn: (r) => r.entity_id == "%s" and r._field == "value")\n'
            '  |> last()\n  |> keep(columns: ["_time", "_value", "_measurement"])\n' % (bucket, iso_z(start), iso_z(stop), eid))


def influx_post(cfg, q):
    """HTTP-Abfrage wie modell.pl_serie bis V32 -> Antworttext (Flux-CSV)."""
    rq = _ur.Request(cfg['url'].rstrip('/') + '/api/v2/query?org=' + _up.quote(cfg['org']), data=q.encode(), method='POST',
                     headers={'Authorization': 'Token ' + cfg['token'], 'Content-Type': 'application/vnd.flux', 'Accept': 'application/csv'})
    with _ur.urlopen(rq, timeout=120) as r:
        return r.read().decode('utf-8')


# ---------------------------------------------------------------- Mitschnitt: Rohpunkte
def _sek(x):
    """Epoche (Zahl) oder zeitzonenbewusstes datetime -> Epoche s (float)"""
    if isinstance(x, _dt.datetime):
        if x.tzinfo is None:
            raise ValueError('reihen: datetime ohne Zeitzone')
        return x.timestamp()
    return float(x)


def wert_ha(v):
    """Zustand als Text -> Zahl, wie die Influx-Anbindung von HA das Feld value schreibt; None = kein value-Feld."""
    if v is None:
        return None
    s = str(v)
    if s in ('unknown', 'unavailable', ''):
        return None
    try:
        x = float(s)
    except ValueError:
        if s in _EINS:
            x = 1.0
        elif s in _NULL:
            x = 0.0
        else:
            return None
    return x if math.isfinite(x) else None


def _tage(a, b):
    """Ordner-Tage (JJJJMMTT) von a bis b, je einen Tag Rand (Ortsdatum; der Rand faengt eine abweichende Zone ab)."""
    try:
        from zoneinfo import ZoneInfo
        z = ZoneInfo('Europe/Berlin')
    except Exception:
        z = None
    d0 = _dt.datetime.fromtimestamp(a, z).date() - _dt.timedelta(days=1)
    d1 = _dt.datetime.fromtimestamp(b, z).date() + _dt.timedelta(days=1)
    out = []
    while d0 <= d1:
        out.append(d0.strftime('%Y%m%d'))
        d0 += _dt.timedelta(days=1)
    return out


def _zeilen_datei(pfad, info):
    op = gzip.open if pfad.endswith('.gz') else open
    with op(pfad, 'rt', encoding='utf-8', errors='replace') as fh:
        for z in fh:
            z = z.strip()
            if not z:
                continue
            try:
                d = json.loads(z)
                t = float(d['t'])
            except (ValueError, KeyError, TypeError):
                info['kaputt'] = info.get('kaputt', 0) + 1   # z. B. die halb geschriebene letzte Zeile der offenen Datei
                continue
            yield d, t


def entities(oid, start, stop, ordner=None):
    """Objekt-ID (ohne Domain) -> sortierte Liste der entity_ids mit Dateien im Bereich (wie der Influx-Filter r.entity_id == oid:
    jede Domain). Eine volle entity_id (mit Punkt) -> [sie selbst]."""
    if '.' in oid:
        return [oid]
    o = ordner or ORDNER
    gef = {e for e in _norm_spec() if e.split('.', 1)[-1] == oid}   # NORM_REIHEN_V1: Norm-Entities haben keine eigenen Dateien
    for tag in _tage(_sek(start), _sek(stop)):
        for p in glob.glob(os.path.join(o, tag, '*.' + glob.escape(oid) + '.jsonl')) + \
                glob.glob(os.path.join(o, tag, '*.' + glob.escape(oid) + '.jsonl.gz')):
            n = os.path.basename(p)
            gef.add(n[:-9] if n.endswith('.jsonl.gz') else n[:-6])
    return sorted(e for e in gef if e.split('.', 1)[-1] == oid)


AUSFALL_REIHE = True   # AUSFALL_REIHE_V1 (01.01.2027, frischer Blick 67). Rueckweg: sed -i 's/^AUSFALL_REIHE = True/AUSFALL_REIHE = False/' basis/reihen.py


def _ordner_punkte(entity_id, tag, a, b, o, info, ausfall=False):
    """Punkte einer entity_id aus EINEM Ordner-Tag (.jsonl.gz, dann .jsonl) im Bereich [a, b) -> [(t, wert, einheit)] nach t.
    Ohne i-Zeilen, nur Werte mit Feld value (wert_ha); Dubletten (gleiche Einheit, gleiche Mikrosekunde, z. B. derselbe Punkt in
    .jsonl und .jsonl.gz) einmal, der zuletzt gelesene gilt (F9). Ein Punkt steht nur im Ordner seines Ortstags (Schnittstelle
    Abschnitt 5) -- ueber Ordner hinweg wird nicht entdoppelt (spart den Speicher fuer 60 Tage).
    ausfall (AUSFALL_REIHE_V1): 'unavailable' und 'unknown' kommen als Punkt ohne Wert mit. Wer mehrere Quellen verrechnet, rechnete sonst mit dem letzten Wert der toten weiter."""
    je = {}
    for p in (os.path.join(o, tag, entity_id + '.jsonl.gz'), os.path.join(o, tag, entity_id + '.jsonl')):
        if not os.path.exists(p):
            continue
        for d, t in _zeilen_datei(p, info):
            if d.get('i'):
                continue
            if not (a <= t < b):
                continue
            w = wert_ha(d.get('v'))
            if w is None and not (ausfall and d.get('v') in ('unavailable', 'unknown')):
                continue
            u = d.get('u')
            u = None if u in (None, '') else str(u)
            je[(u, int(round(t * 1e6)))] = (t, w, u)
    return sorted(je.values(), key=lambda x: x[0])


def punkte(entity_id, start, stop, ordner=None, info=None):
    """Rohpunkte einer entity_id (mit Domain) im Bereich [start, stop) -> [(t, wert, einheit)] nach t sortiert (je Ordner-Tag
    wie _ordner_punkte). info (dict) zaehlt kaputte Zeilen ('kaputt')."""
    a, b = _sek(start), _sek(stop)
    o = ordner or ORDNER
    info = {} if info is None else info
    sp = _norm_spec()
    if entity_id in sp:   # NORM_REIHEN_V1
        return _norm_punkte(entity_id, sp, a, b, o, info)
    out = []
    for tag in _tage(a, b):
        out.extend(_ordner_punkte(entity_id, tag, a, b, o, info))
    out.sort(key=lambda x: x[0])
    return out


# ---------------------------------------------------------------- Flux nachgebaut
def _einwerfen(fach, t, w, e):
    """ein Punkt in sein Fenster: [Summe, Anzahl, t des letzten, letzter Wert]; Summe in Lesereihenfolge (= Zeit) aufaddiert,
    nicht mit sum() -- dessen Rundung haengt ab 3.12 von der Python-Fassung ab."""
    k = int(math.floor(t / e))
    x = fach.get(k)
    if x is None:
        fach[k] = [w, 1, t, w]
    else:
        x[0] += w
        x[1] += 1
        if t >= x[2]:
            x[2], x[3] = t, w


def _ausgeben(fach, a, b, e, fn, create_empty, time_src, fill_previous):
    """Fenster-Akkus -> [(zeitstempel, wert|None)] (F1-F7)"""
    if fn not in ('mean', 'last'):
        raise ValueError('reihen: fn %r nicht nachgebaut' % fn)
    if time_src not in ('_stop', '_start'):
        raise ValueError('reihen: timeSrc %r nicht nachgebaut' % time_src)
    if not fach or e <= 0 or b <= a:
        return []
    out = []
    k, k1 = int(math.floor(a / e)), int(math.ceil(b / e)) - 1
    vorher = None
    while k <= k1:
        ws, we = max(k * e, a), min((k + 1) * e, b)
        x = fach.get(k)
        if x is not None:
            w = (x[0] / x[1]) if fn == 'mean' else x[3]
        elif create_empty:
            w = None
        else:
            k += 1
            continue
        if fill_previous:
            if w is None:
                w = vorher
            else:
                vorher = w
        out.append((we if time_src == '_stop' else ws, w))
        k += 1
    return out


def aggregiere(pkt, start, stop, every_s, fn, create_empty, time_src='_stop', fill_previous=False):
    """Punkte EINER Tabelle [(t, wert, ...)] -> [(zeitstempel, wert|None)] wie aggregateWindow (+ fill usePrevious).
    Fenster [k*every, (k+1)*every) an der Epoche, auf [start, stop) gekappt (F3, F4); Zeitstempel = gekapptes Ende
    (time_src '_stop') bzw. gekappter Anfang ('_start'); fn 'mean' oder 'last'; leere Fenster None (create_empty) oder
    weg; ohne Punkt im Bereich keine Tabelle -> []."""
    a, b, e = _sek(start), _sek(stop), float(every_s)
    fach = {}
    for x in sorted(pkt, key=lambda p: p[0]):
        if a <= x[0] < b:
            _einwerfen(fach, x[0], x[1], e)
    return _ausgeben(fach, a, b, e, fn, create_empty, time_src, fill_previous)


def _messung(u, eid):
    return u if u is not None else eid   # HA: ohne Einheit die volle entity_id (ohne default_measurement)


IN_WATT = {'kW': 1000.0, 'MW': 1000000.0}   # MESSUNG_KW_V1


def _nach_watt(m, w, messung):
    """MESSUNG_KW_V1 (24.12.2026): ist nur W gefragt, zaehlt auch, was in kW oder MW aufgezeichnet ist, umgerechnet -> (messung, wert). Je Punkt: wer die Einheit in
    Home Assistant umstellt, behaelt eine Reihe. Bis dahin wurde ein Geraet mit einem Sensor in kW nie gelernt."""
    return ('W', w * IN_WATT[m]) if messung == 'W' and m in IN_WATT else (m, w)


def tabellen(oid, start, stop, every_s, fn, create_empty, time_src='_stop', fill_previous=False, messung=None, ordner=None, info=None):
    """Objekt-ID -> [(messung, domain, [(t, wert|None)])] je Serie (Einheit x Domain), in der Reihenfolge des Serienschluessels
    (F8); messung gesetzt = nur diese Einheit (wie r._measurement == ...). Liest Ordner fuer Ordner in die Fenster-Akkus
    (gleiches Ergebnis wie aggregiere(punkte(...)) je Serie, ohne alle Punkte im Speicher)."""
    a, b, e = _sek(start), _sek(stop), float(every_s)
    o = ordner or ORDNER
    info = {} if info is None else info
    je = {}
    sp = _norm_spec()
    for eid in entities(oid, a, b, o):
        dom = eid.split('.', 1)[0]
        if eid in sp:   # NORM_REIHEN_V1: aus den Quellen, eine Serie in der Einheit der Rolle
            for t, w, u in _norm_punkte(eid, sp, a, b, o, info):
                m, w = _nach_watt(_messung(u, eid), w, messung)
                if messung is not None and m != messung:
                    continue
                _einwerfen(je.setdefault((m, dom), {}), t, w, e)
            continue
        for tag in _tage(a, b):
            for t, w, u in _ordner_punkte(eid, tag, a, b, o, info):
                m, w = _nach_watt(_messung(u, eid), w, messung)
                if messung is not None and m != messung:
                    continue
                _einwerfen(je.setdefault((m, dom), {}), t, w, e)
    out = []
    for (m, dom) in sorted(je):
        rows = _ausgeben(je[(m, dom)], a, b, e, fn, create_empty, time_src, fill_previous)
        if rows:
            out.append((m, dom, rows))
    return out


def _rfc(t):
    d = _dt.datetime.fromtimestamp(t, _UTC)
    return d.strftime('%Y-%m-%dT%H:%M:%SZ') if d.microsecond == 0 else d.strftime('%Y-%m-%dT%H:%M:%S.%fZ')


def csv_text(tabs, mit_messung):
    """Tabellen -> Flux-CSV (Kopf je Tabelle, Leerzeile dazwischen, CRLF wie influx); leerer Wert = null."""
    z = []
    for i, (m, _dom, rows) in enumerate(tabs):
        if i:
            z.append('')
        z.append(',result,table,_time,_value' + (',_measurement' if mit_messung else ''))
        for t, w in rows:
            z.append(',_result,%d,%s,%s%s' % (i, _rfc(t), '' if w is None else repr(float(w)), (',' + m) if mit_messung else ''))
    return '\r\n'.join(z) + ('\r\n' if z else '')


_DAUER = {'s': 1, 'm': 60, 'h': 3600, 'd': 86400}


def dauer_s(text):
    """'1m', '15m', '1h' -> Sekunden (nur eine Zahl mit einer Einheit; sonst ValueError)"""
    s = str(text).strip()
    if len(s) < 2 or s[-1] not in _DAUER or not s[:-1].isdigit():
        raise ValueError('reihen: Fensterlaenge %r nicht nachgebaut' % text)
    return int(s[:-1]) * _DAUER[s[-1]]


# ---------------------------------------------------------------- die drei Lese-Stellen der Lerner (der Schalter)
def mittel_1m(cfg, oid, tage, bucket):
    """modell.pl_serie: 1-min-Mittel (Messung W) der letzten tage x 24 h, leere Minuten mit dem Vorwert -> Flux-CSV-Text."""
    if quelle() == 'influx':
        return influx_post(cfg, flux_1m(bucket, tage, oid))
    stop = float(_jetzt())
    return csv_text(tabellen(oid, stop - tage * 86400.0, stop, 60, 'mean', True, '_stop', True, messung='W'), False)


def mittel_15m(cfg, oid, tage, bucket):
    """modell.nl_serie: 15-min-Mittel (Messung W), Zeitstempel Viertelanfang, leere Viertel null -> Flux-CSV-Text."""
    if quelle() == 'influx':
        return influx_post(cfg, flux_15m(bucket, tage, oid))
    stop = float(_jetzt())
    return csv_text(tabellen(oid, stop - tage * 86400.0, stop, 900, 'mean', True, '_start', False, messung='W'), False)


def fenster(eid, start, stop, runner, every, fn, bucket):
    """lernen.reihe: Fenster [start, stop) (ganze Sekunden wie iso_z), jede Einheit, createEmpty false -> Flux-CSV-Text mit
    _measurement. runner(flux) ist der Influx-Weg des Aufrufers (CLI); der Mitschnitt fragt ihn nicht."""
    if quelle() == 'influx':
        return runner(flux_fenster(bucket, eid, start, stop, every, fn))
    a = _dt.datetime.strptime(iso_z(start), '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=_UTC)
    b = _dt.datetime.strptime(iso_z(stop), '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=_UTC)
    return csv_text(tabellen(eid, a, b, dauer_s(every), fn, False, '_stop', False), True)


def letzter(eid, start, stop, runner, bucket):
    """lernen.skala_pruefen (LETZTER_V1): der letzte Punkt je Serie (Einheit x Domain) in [start, stop) (ganze Sekunden wie iso_z) ->
    Flux-CSV-Text mit _measurement, wie Flux last() je Tabelle; Reihenfolge der Tabellen nach Serienschluessel (F8). runner(flux) ist
    der Influx-Weg des Aufrufers; der Mitschnitt fragt ihn nicht."""
    if quelle() == 'influx':
        return runner(flux_letzter(bucket, eid, start, stop))
    a = _dt.datetime.strptime(iso_z(start), '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=_UTC).timestamp()
    b = _dt.datetime.strptime(iso_z(stop), '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=_UTC).timestamp()
    je = {}
    for e in entities(eid, a, b):
        dom = e.split('.', 1)[0]
        for t, w, u in punkte(e, a, b):
            k = (_messung(u, e), dom)
            if k not in je or t >= je[k][0]:
                je[k] = (t, w)
    return csv_text([(m, dom, [je[(m, dom)]]) for (m, dom) in sorted(je)], True)
