# -*- coding: ascii -*-
"""mitschnitt.py -- MITSCHNITT_V1 (24.11.2026, Bauplan S2 Teil a, Buendel e1612b). Teil des Motors (motor.py laedt ihn, wenn
~/motor/motor.json "mitschnitt": true traegt). Nur lesend gegen HA.

Der Motor schneidet die Reihen selbst mit, die laut Messrunde S0 (Chronik BAUPLAN Abschnitt 8) mehr als 10 Tage Rohwerte brauchen:
die Leistung jedes Verbrauchers mit Kennwert name (Rolle w; Lerner Geraeteprofile, 1 min), haus.grundlast_kw (Last-Nachlauf, 15 min)
und die Reihen von lernen.py (PV-Band, stuendlich). Die Entities kommen aus den Rollen in ~/anlage (basis.anlage), nie aus Namen;
eine Rolle, die der Standort nicht hat, fehlt mit Grund im Zustand.
Leseweg: HA-WebSocket `subscribe_entities` mit genau diesen entity_ids (nur lesen). Ein Punkt je Diff, den HA schickt -- Zustand,
Attribut oder force_update (HA schickt einen Diff je state_changed; dieselben Ereignisse schreibt die Influx-Anbindung). Zeit =
last_updated von HA (lu, bei Zustandswechsel lc), nicht die Ankunftszeit. Beim (Wieder-)Verbinden schickt HA den Stand: er wird ein
Punkt, wenn seine Zeit nach dem letzten Punkt der Reihe liegt (ein verpasstes Ereignis, z. B. HA-Neustart), sonst nichts.
Punkte vor dem heutigen Tag werden nicht mehr geschrieben (der Vortag ist gepackt) -- gezaehlt als 'zu_alt'.
Ablage (Schnittstelle Abschnitt 5): ~/motor/lauf/mitschnitt/<JJJJMMTT>/<entity_id>.jsonl, Vortage .jsonl.gz; Zeile
{"t": epoch_s, "v": "<Zustand>", "u": "<Einheit>"|null}. 60 Tage, hoechstens grenze_mb (motor.json mitschnitt_grenze_mb, Vorgabe 300):
darueber gehen die aeltesten Tage zuerst. Lesen nur ueber basis/reihen.py.
"""
import gzip
import json
import os
import shutil
import sys
import threading
import time

VERSION = 'MITSCHNITT_V1'
TAGE = 60
GRENZE_MB = 300
WARNUNG_GETRENNT_S = 600
NEU_LESEN_S = 3600
PING_S = 60
PONG_FRIST_S = 30
PACK_NACH_S = 600   # der Vortag wird erst 10 min nach Mitternacht gepackt
# Rolle -> Takt des Lerners (nur Anzeige); Einzel-Rollen und Listen-Rollen
EINZEL = (('haus.grundlast_kw', '15m'), ('pv.heute_kwh', '1h'), ('pv.prognose_heute_kwh', '1h'), ('pv.prognose_morgen_kwh', '1h'),
          ('pv.faktor_7t', '1h'), ('pv.w', '1h'), ('wp.leistung_gemessen_w', '1h'))
LISTEN = (('pv.zaehler_tag', '1h'), ('pv.prognose_heute_daecher_kwh', '1h'), ('pv.prognose_morgen_daecher_kwh', '1h'))

NORM_MITSCHNITT = True   # NORM_MITSCHNITT_V1 (20.12.2026, doku BAU_2026-12-70). Rueckweg: sed -i 's/^NORM_MITSCHNITT = True/NORM_MITSCHNITT = False/' motor/mitschnitt.py


def _quellen(form):
    """wie basis/norm.quellen: die Quell-Entities einer Normierung (quelle, summe, paar)."""
    if not isinstance(form, dict):
        return []
    if isinstance(form.get('quelle'), str):
        return [form['quelle']]
    for k in ('summe', 'paar'):
        if isinstance(form.get(k), list):
            return [x for x in form[k] if isinstance(x, str)]
    return []


def reihen_des_standorts(anlage):
    """-> ([{rolle, entity_id, takt}], [Grund je fehlender Rolle]). Eine Entity, die mehrere Rollen traegt, steht einmal da (erste Rolle)."""
    out, fehlt, gesehen = [], [], set()
    nq = {}
    if NORM_MITSCHNITT and hasattr(anlage, 'norm_quellen'):
        try:
            nq = anlage.norm_quellen() or {}
        except Exception as ex:
            fehlt.append('Normierung: %s' % str(ex)[:150])

    def dazu(rolle, e, takt):
        if e in nq:   # NORM_MITSCHNITT_V1: eine Norm-Entity gibt es in HA nicht -- ihre Quellen mitschneiden, reihen.py rechnet beim Lesen
            for q in _quellen(nq[e][1]):
                if q not in nq:
                    dazu('%s<%s' % (rolle, q), q, takt)
            return
        if e in gesehen:
            return
        gesehen.add(e)
        out.append({'rolle': rolle, 'entity_id': e, 'takt': takt})
    try:
        for d in anlage.dinge('verbraucher'):
            n = (d.get('kennwerte') or {}).get('name')
            w = (d.get('rollen') or {}).get('w')
            if isinstance(n, str) and n.strip() and isinstance(w, str) and '.' in w:
                dazu('verbraucher.%s.w' % d.get('id'), w, '1m')
    except Exception as ex:
        fehlt.append('Verbraucher: %s' % str(ex)[:150])
    for k, takt in EINZEL:
        try:
            dazu(k, anlage.ent(k), takt)
        except Exception as ex:
            fehlt.append('%s: %s' % (k, str(ex)[:150]))
    try:   # ABGABE_MITSCHNITT_V1 (22.12.2026): steckt die Abgabe des Zusatzakkus in pv.w (Ding am Platz pv_zusatzakku), zieht lernen.py sie ab -- dazu braucht es die Reihe
        if hasattr(anlage, 'hat_platz') and anlage.hat_platz('pv_zusatzakku'):
            dazu('d2.batterie_w', anlage.ent('d2.batterie_w'), '1h')
    except Exception as ex:
        fehlt.append('d2.batterie_w: %s' % str(ex)[:150])
    for k, takt in LISTEN:
        try:
            for i, e in enumerate(anlage.liste(k)):
                dazu('%s[%d]' % (k, i), e, takt)
        except Exception as ex:
            fehlt.append('%s: %s' % (k, str(ex)[:150]))
    return out, fehlt


def tag_von(t):
    return time.strftime('%Y%m%d', time.localtime(t))


def iso(t):
    import datetime as dt
    return dt.datetime.fromtimestamp(t).astimezone().isoformat(timespec='seconds') if t else None


class Mitschnitt:
    def __init__(self, home, verbinde=None, zugang=None, anlage=None, uhr=None, grenze_mb=GRENZE_MB, tage=TAGE, fehl=None):
        self.home = home
        self.ordner = os.path.join(home, 'motor', 'lauf', 'mitschnitt')
        self.verbinde = verbinde
        self.zugang = zugang
        self.anlage = anlage
        self.uhr = uhr or time.time
        self.grenze_b = int(grenze_mb * 1024 * 1024)
        self.tage = tage
        self.fehl_aussen = fehl
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.reihen, self.fehlt = [], []
        self.je = {}            # entity_id -> {punkte_heute, letzter_wert, letzte_einheit, letzter_um}
        self.attr_u = {}        # entity_id -> Einheit (aus den Attributen)
        self.letzt_t = {}       # entity_id -> Zeit des letzten geschriebenen Punkts
        self.fh = {}            # entity_id -> (tag, Datei)
        self.verbunden_seit = None
        self.getrennt_seit = self.uhr()
        self.fehler = None
        self.zu_alt = 0
        self.platz_b = 0
        self.tag = None
        self.th = None
        self.ws = None
        self.gelesen_um = 0
        self.pack_offen = False

    # -- Ablage
    def _datei(self, eid, tag):
        f = self.fh.get(eid)
        if f and f[0] == tag:
            return f[1]
        if f:
            f[1].close()
        o = os.path.join(self.ordner, tag)
        os.makedirs(o, exist_ok=True)
        h = open(os.path.join(o, '%s.jsonl' % eid), 'a', encoding='utf-8')
        self.fh[eid] = (tag, h)
        return h

    def schreibe(self, eid, t, v, u):
        heute = tag_von(self.uhr())
        if self.tag is not None and self.tag != heute:
            self.tageswechsel()
        tag = tag_von(t)
        lt = time.localtime(self.uhr())
        tag_anfang = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1))
        offen_gestern = (tag < heute and t >= tag_anfang - 300           # hoechstens 5 min vor Mitternacht, Vortag noch nicht gepackt
                         and not os.path.exists(os.path.join(self.ordner, tag, '%s.jsonl.gz' % eid)))
        if tag < heute and not offen_gestern:
            self.zu_alt += 1
            return False
        h = self._datei(eid, tag)
        h.write(json.dumps({'t': round(float(t), 6), 'v': v, 'u': u}, ensure_ascii=True, separators=(',', ':')) + '\n')
        h.flush()
        self.letzt_t[eid] = t
        with self.lock:
            j = self.je.setdefault(eid, {'punkte_heute': 0})
            if tag == heute:
                j['punkte_heute'] += 1
            j.update(letzter_wert=v, letzte_einheit=u, letzter_um=t)
        return True

    def schliessen(self):
        for _eid, (_tag, h) in list(self.fh.items()):
            h.close()
        self.fh = {}

    def tageswechsel(self, jetzt=None):
        """Vortage packen, ueber 60 Tage und ueber der Grenze die aeltesten Tage weg, Platz messen. Einmal je Tag und beim Start."""
        jetzt = self.uhr() if jetzt is None else jetzt
        heute = tag_von(jetzt)
        lt = time.localtime(jetzt)
        frisch = jetzt - time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1)) < PACK_NACH_S
        bis = tag_von(jetzt - 86400) if frisch else heute     # die ersten 10 min nach Mitternacht bleibt gestern offen (spaete Ereignisse)
        self.pack_offen = frisch
        for eid in [e for e, (tg, _h) in self.fh.items() if tg < bis]:
            self.fh.pop(eid)[1].close()
        if not os.path.isdir(self.ordner):
            self.platz_b = 0
            return
        tage = sorted(d for d in os.listdir(self.ordner) if len(d) == 8 and d.isdigit() and os.path.isdir(os.path.join(self.ordner, d)))
        for d in tage:
            if d >= bis:
                continue
            o = os.path.join(self.ordner, d)
            for f in sorted(os.listdir(o)):
                if f.endswith('.jsonl'):
                    p = os.path.join(o, f)
                    with open(p, 'rb') as a, gzip.open(p + '.gz.neu', 'wb') as b:
                        shutil.copyfileobj(a, b)
                    os.replace(p + '.gz.neu', p + '.gz')
                    os.remove(p)
        grenze_tag = tag_von(jetzt - self.tage * 86400)
        for d in tage:
            if d < grenze_tag:
                shutil.rmtree(os.path.join(self.ordner, d))
        tage = sorted(d for d in os.listdir(self.ordner) if len(d) == 8 and d.isdigit() and os.path.isdir(os.path.join(self.ordner, d)))
        groesse = {d: sum(os.path.getsize(os.path.join(self.ordner, d, f)) for f in os.listdir(os.path.join(self.ordner, d))) for d in tage}
        while sum(groesse.values()) > self.grenze_b and len(groesse) > 1:
            d = min(groesse)
            shutil.rmtree(os.path.join(self.ordner, d))
            del groesse[d]
            self._fehl('Platz: Tag %s geloescht (Grenze %d MB)' % (d, self.grenze_b // 1048576))
        self.platz_b = sum(groesse.values())
        if self.tag != heute:
            with self.lock:
                for j in self.je.values():
                    j['punkte_heute'] = 0
        self.tag = heute

    # -- Verarbeitung der HA-Nachrichten (rein bis auf schreibe)
    def verarbeite(self, msg):
        """eine Nachricht von subscribe_entities -> Zahl geschriebener Punkte."""
        ev = msg.get('event') or {}
        n = 0
        for eid, st in (ev.get('a') or {}).items():          # Stand beim Verbinden (und neue Entity)
            if eid not in self._ids():
                continue
            self.attr_u[eid] = (st.get('a') or {}).get('unit_of_measurement')
            with self.lock:     # den Stand immer merken, auch wenn er nicht geschrieben wird (Zweitpruefer e1612b: sonst v null)
                self.je.setdefault(eid, {'punkte_heute': 0})['stand'] = st.get('s')
            t = st.get('lu') or st.get('lc')
            if t is None:
                continue
            letzt = self.letzt_t.get(eid)
            if letzt is None:
                letzt = self._letzter_punkt_datei(eid)
            if letzt is not None and float(t) <= letzt:
                continue
            n += self.schreibe(eid, float(t), st.get('s'), self.attr_u[eid])
        for eid, d in (ev.get('c') or {}).items():
            if eid not in self._ids():
                continue
            plus = d.get('+') or {}
            minus = d.get('-') or {}
            if 'unit_of_measurement' in (minus.get('a') or []):
                self.attr_u[eid] = None
            if 'unit_of_measurement' in (plus.get('a') or {}):
                self.attr_u[eid] = plus['a']['unit_of_measurement']
            t = plus.get('lu') or plus.get('lc')
            if t is None:
                continue
            with self.lock:
                j = self.je.setdefault(eid, {'punkte_heute': 0})
                if 's' in plus:
                    j['stand'] = plus['s']
                v = j.get('stand', j.get('letzter_wert'))
            n += self.schreibe(eid, float(t), v, self.attr_u.get(eid))
        return n

    def _letzter_punkt_datei(self, eid):
        """nach einem Neustart des Motors: die Zeit des letzten Punkts von heute aus der Datei (sonst None)."""
        p = os.path.join(self.ordner, tag_von(self.uhr()), '%s.jsonl' % eid)
        try:
            with open(p, 'rb') as f:
                f.seek(max(0, os.path.getsize(p) - 4096))
                z = [x for x in f.read().splitlines() if x.strip()]
            if z:
                d = json.loads(z[-1].decode('utf-8'))
                with self.lock:
                    j = self.je.setdefault(eid, {'punkte_heute': 0})
                    j.setdefault('letzter_wert', d.get('v'))
                    j.setdefault('letzte_einheit', d.get('u'))
                    j.setdefault('letzter_um', d.get('t'))
                self.letzt_t[eid] = float(d['t'])
                return float(d['t'])
        except (OSError, ValueError, KeyError):
            pass
        return None

    @staticmethod
    def _frisch(jetzt):
        lt = time.localtime(jetzt)
        return jetzt - time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1)) < PACK_NACH_S

    def _ids(self):
        return {r['entity_id'] for r in self.reihen}

    def _fehl(self, text):
        neu = not self.fehler or self.fehler.get('text') != str(text)[:300]
        self.fehler = {'um': iso(self.uhr()), 'text': str(text)[:300]}
        if self.fehl_aussen and neu:      # derselbe Fehler alle paar Sekunden verdraengt sonst die Fehlerliste des Motors
            self.fehl_aussen('Mitschnitt: %s' % text)

    # -- Verbindung
    def reihen_lesen(self):
        if self.anlage is None:
            sys.path.append(self.home) if self.home not in sys.path else None
            from basis import anlage as a
            self.anlage = a
        try:
            self.anlage.neu_laden()
        except Exception:
            pass
        r, f = reihen_des_standorts(self.anlage)
        with self.lock:
            self.reihen, self.fehlt = r, f
        self.gelesen_um = self.uhr()
        return r

    def _verbinde(self):
        if self.zugang is None:
            sys.path.append(self.home) if self.home not in sys.path else None
            from basis import zugang as z
            self.zugang = lambda: z.ha_zugang(pfad=os.path.join(self.home, '.wp_env'))
        url, tok = self.zugang()
        if self.verbinde is None:
            import websocket
            self.verbinde = lambda u: websocket.create_connection(u, timeout=PONG_FRIST_S)
        ws = self.verbinde(url.replace('http', 'ws', 1) + '/api/websocket')
        m = json.loads(ws.recv())
        if m.get('type') != 'auth_required':
            raise RuntimeError('HA: erwartet auth_required, kam %s' % m.get('type'))
        ws.send(json.dumps({'type': 'auth', 'access_token': tok}))
        m = json.loads(ws.recv())
        if m.get('type') != 'auth_ok':
            raise RuntimeError('HA: Anmeldung abgelehnt (%s)' % m.get('type'))
        ids = sorted(self._ids())
        ws.send(json.dumps({'id': 1, 'type': 'subscribe_entities', 'entity_ids': ids}))
        return ws

    def sitzung(self):
        """eine Verbindung bis zum Abbruch; wirft bei Fehlern (der Aufrufer wartet und verbindet neu)."""
        self.reihen_lesen()
        if not self.reihen:
            raise RuntimeError('keine Reihe am Standort (%s)' % '; '.join(self.fehlt[:3]))
        self.ws = ws = self._verbinde()
        naechste_id, ping_offen, ping_um = 2, None, self.uhr()
        try:
            while not self.stop.is_set():
                try:
                    roh = ws.recv()
                except Exception as ex:
                    if type(ex).__name__ != 'WebSocketTimeoutException':
                        raise
                    roh = None
                jetzt = self.uhr()
                if roh:
                    m = json.loads(roh)
                    if m.get('type') == 'result' and m.get('id') == 1:
                        if not m.get('success'):
                            raise RuntimeError('HA lehnt subscribe_entities ab: %s' % (m.get('error') or {}).get('message'))
                        self.verbunden_seit, self.getrennt_seit = jetzt, None
                    elif m.get('type') == 'event' and m.get('id') == 1:
                        self.verarbeite(m)
                    elif m.get('type') == 'pong' and m.get('id') == ping_offen:
                        ping_offen = None
                if ping_offen is not None and jetzt - ping_um > PONG_FRIST_S:
                    raise RuntimeError('HA antwortet nicht auf ping (%d s)' % PONG_FRIST_S)
                if ping_offen is None and jetzt - ping_um > PING_S:
                    ping_offen, ping_um = naechste_id, jetzt
                    naechste_id += 1
                    ws.send(json.dumps({'id': ping_offen, 'type': 'ping'}))
                if tag_von(jetzt) != self.tag or (self.pack_offen and not self._frisch(jetzt)):
                    self.tageswechsel(jetzt)
                if jetzt - self.gelesen_um > NEU_LESEN_S:
                    alt = self._ids()
                    self.reihen_lesen()
                    if self._ids() != alt:
                        return 'Rollen geaendert -- neu verbinden'
        finally:
            try:
                ws.close()
            except Exception:
                pass
            self.ws = None
            if self.verbunden_seit is not None:
                self.getrennt_seit = self.uhr()
            self.verbunden_seit = None
        return 'gestoppt'

    def lauf(self):
        warte = 2
        while not self.stop.is_set():
            try:
                self.tageswechsel()
                self.sitzung()
                warte = 2
            except Exception as ex:
                if not self.stop.is_set():
                    self._fehl('%s: %s' % (type(ex).__name__, ex))
                self.stop.wait(warte)
                warte = min(10, warte * 2)      # nach einem HA-Neustart schnell wieder da (Zweitpruefer e1612b: 60 s verloren Punkte)
        self.schliessen()

    def start(self):
        self.th = threading.Thread(target=self.lauf, name='mitschnitt', daemon=True)
        self.th.start()

    def stopp(self, warte=10):
        self.stop.set()
        ws = self.ws
        if ws is not None:
            try:
                ws.close()
            except Exception:
                pass
        if self.th:
            self.th.join(warte)

    # -- Zustand (Schnittstelle Abschnitt 1, /api/v1/mitschnitt)
    def zustand(self):
        jetzt = self.uhr()
        with self.lock:
            reihen = []
            for r in self.reihen:
                j = self.je.get(r['entity_id']) or {}
                lu = j.get('letzter_um')
                reihen.append(dict(r, punkte_heute=j.get('punkte_heute', 0), letzter_wert=j.get('letzter_wert'),
                                   letzte_einheit=j.get('letzte_einheit'), letzter_um=iso(lu), alter_s=round(jetzt - lu, 1) if lu else None))
            fehlt = list(self.fehlt)
        tage = sorted(d for d in os.listdir(self.ordner) if len(d) == 8 and d.isdigit() and os.path.isdir(os.path.join(self.ordner, d))) if os.path.isdir(self.ordner) else []
        getrennt = None if self.getrennt_seit is None else round(jetzt - self.getrennt_seit, 1)
        d = {'aktiv': not self.stop.is_set(), 'version': VERSION,
             'verbindung': 'verbunden seit %s' % iso(self.verbunden_seit) if self.verbunden_seit else 'getrennt seit %s' % iso(self.getrennt_seit),
             'getrennt_s': getrennt, 'reihen': reihen, 'fehlt': fehlt, 'tage': len(tage), 'aeltester_tag': tage[0] if tage else None,
             'platz_b': self.platz_b, 'grenze_b': self.grenze_b, 'zu_alt': self.zu_alt, 'fehler': self.fehler}
        if getrennt is not None and getrennt > WARNUNG_GETRENNT_S:
            d['warnung'] = 'Mitschnitt ohne Verbindung zu HA seit %d min' % (getrennt // 60)
        return d


# ---------------------------------------------------------------- Selbsttest (motor.py --selbsttest ruft ihn mit)
class _Anlage:
    def __init__(self, dinge, ent, listen):
        self._d, self._e, self._l = dinge, ent, listen

    def neu_laden(self):
        pass

    def dinge(self, art=None):
        return [d for d in self._d if art is None or d['art'] == art]

    def ent(self, k):
        if k not in self._e:
            raise LookupError('anlage: Rolle %s ist hier nicht zugeordnet' % k)
        return self._e[k]

    def liste(self, k):
        if k not in self._l:
            raise LookupError('anlage: Listen-Rolle %s ist hier nicht zugeordnet' % k)
        return list(self._l[k])


class _WS:
    def __init__(self, nachrichten, motor_stop):
        self.rein = list(nachrichten)
        self.raus = []
        self.zu = False
        self.stop = motor_stop

    def recv(self):
        if not self.rein:
            self.stop.set()
            raise type('WebSocketTimeoutException', (Exception,), {})()
        x = self.rein.pop(0)
        if isinstance(x, Exception):
            raise x
        return json.dumps(x)

    def send(self, t):
        self.raus.append(json.loads(t))

    def close(self):
        self.zu = True


def selbsttest(ck, tmp):
    import datetime as dt
    home = os.path.join(tmp, 'ms_home')
    os.makedirs(home)
    an = _Anlage([{'id': 'gs', 'art': 'verbraucher', 'kennwerte': {'name': 'GS'}, 'rollen': {'w': 'sensor.gs_w'}},
                  {'id': 'sauna', 'art': 'verbraucher', 'kennwerte': {'name': 'Sauna'}, 'rollen': {}},
                  {'id': 'x', 'art': 'verbraucher', 'kennwerte': {}, 'rollen': {'w': 'sensor.x_w'}}],
                 {'haus.grundlast_kw': 'sensor.last', 'pv.w': 'sensor.pv', 'pv.heute_kwh': 'sensor.pv'},
                 {'pv.zaehler_tag': ['sensor.z1', 'sensor.z2']})
    r, f = reihen_des_standorts(an)
    ck([x['entity_id'] for x in r] == ['sensor.gs_w', 'sensor.last', 'sensor.pv', 'sensor.z1', 'sensor.z2'] and r[0]['takt'] == '1m'
       and r[1]['takt'] == '15m', 'Mitschnitt: Reihen aus Rollen (Verbraucher nur mit name und w, Entity einmal)')
    ck(len(f) == 6 and any('wp.leistung_gemessen_w' in x for x in f), 'Mitschnitt: fehlende Rollen mit Grund (%d)' % len(f))
    an_d = _Anlage([], {'d2.batterie_w': 'sensor.d2_b'}, {})
    an_d.hat_platz = lambda p: p == 'pv_zusatzakku'
    an_o = _Anlage([], {'d2.batterie_w': 'sensor.d2_b'}, {})
    an_o.hat_platz = lambda p: False
    ck([x['entity_id'] for x in reihen_des_standorts(an_d)[0]] == ['sensor.d2_b'] and reihen_des_standorts(an_o)[0] == [],
       'Mitschnitt ABGABE_MITSCHNITT_V1: die Leistung des Zusatzakkus nur, wenn er in der PV-Leistung steckt')
    # NORM_MITSCHNITT_V1: eine Rolle auf einer Norm-Entity -> ihre Quellen (einmal), nie die Norm-Entity selbst
    an_n = _Anlage([], {'pv.w': 'sensor.es_norm_pv_w', 'haus.grundlast_kw': 'sensor.q_a'}, {})
    an_n.norm_quellen = lambda: {'sensor.es_norm_pv_w': ('pv.w', {'summe': ['sensor.q_a', 'sensor.q_b']}, {})}
    r_n, f_n = reihen_des_standorts(an_n)
    ck([x['entity_id'] for x in r_n] == ['sensor.q_a', 'sensor.q_b'] and r_n[1]['rolle'] == 'pv.w<sensor.q_b',
       'Mitschnitt NORM: Quellen der Norm-Entity statt ihrer selbst %s' % r_n)
    an_k = _Anlage([], {'pv.w': 'sensor.es_norm_pv_w'}, {})
    an_k.norm_quellen = lambda: (_ for _ in ()).throw(ValueError('normierung fehlerhaft'))
    r_k, f_k = reihen_des_standorts(an_k)
    ck(any('Normierung' in x for x in f_k) and [x['entity_id'] for x in r_k] == ['sensor.es_norm_pv_w'],
       'Mitschnitt NORM: kaputte Normierung mit Grund, Rolle wie bisher %s' % f_k)
    t0 = time.mktime(dt.datetime(2026, 11, 24, 10, 0).timetuple())
    uhr = [t0]
    ms = Mitschnitt(home, anlage=an, uhr=lambda: uhr[0], zugang=lambda: ('http://ha:8123', 'k'), grenze_mb=1)
    nachr = [{'type': 'auth_required'}, {'type': 'auth_ok'}, {'id': 1, 'type': 'result', 'success': True},
             {'id': 1, 'type': 'event', 'event': {'a': {'sensor.gs_w': {'s': '5.0', 'a': {'unit_of_measurement': 'W'}, 'lc': t0 - 7200, 'lu': t0 - 100},
                                                        'sensor.last': {'s': '0.8', 'a': {'unit_of_measurement': 'kW'}, 'lc': t0 - 90000},
                                                        'sensor.fremd': {'s': '1', 'a': {}, 'lc': t0}}}},
             {'id': 1, 'type': 'event', 'event': {'c': {'sensor.gs_w': {'+': {'s': '1200.5', 'lc': t0 + 10}}}}},
             {'id': 1, 'type': 'event', 'event': {'c': {'sensor.gs_w': {'+': {'lu': t0 + 20}}}}},
             {'id': 1, 'type': 'event', 'event': {'c': {'sensor.gs_w': {'+': {'s': '0', 'lc': t0 + 30, 'a': {'unit_of_measurement': 'kW'}}}}}},
             {'id': 1, 'type': 'event', 'event': {'c': {'sensor.gs_w': {'+': {'s': 'unavailable', 'lc': t0 + 40}, '-': {'a': ['unit_of_measurement']}}}}}]
    gesehen = {}

    def verbinde(u):
        gesehen['url'] = u
        gesehen['ws'] = _WS(nachr, ms.stop)
        return gesehen['ws']
    ms.verbinde = verbinde
    ms.tageswechsel()
    erg = ms.sitzung()
    ws = gesehen['ws']
    ck(gesehen['url'] == 'ws://ha:8123/api/websocket' and ws.raus[0] == {'type': 'auth', 'access_token': 'k'}
       and ws.raus[1] == {'id': 1, 'type': 'subscribe_entities', 'entity_ids': ['sensor.gs_w', 'sensor.last', 'sensor.pv', 'sensor.z1', 'sensor.z2']}
       and ws.zu and erg == 'gestoppt', 'Mitschnitt: Anmeldung, subscribe_entities nur mit den Rollen, Verbindung zu')
    p = os.path.join(home, 'motor/lauf/mitschnitt/20261124/sensor.gs_w.jsonl')
    z = [json.loads(x) for x in open(p)]
    ck([(x['t'] - t0, x['v'], x['u']) for x in z] == [(-100, '5.0', 'W'), (10, '1200.5', 'W'), (20, '1200.5', 'W'), (30, '0', 'kW'), (40, 'unavailable', None)],
       'Mitschnitt: Stand von heute (lu), Zustand, nur lu (force_update/Attribut), Einheit aus Attributen, Einheit weg: %s' % [(x['t'] - t0, x['v'], x['u']) for x in z])
    ck(not os.path.exists(os.path.join(home, 'motor/lauf/mitschnitt/20261123')) and ms.zu_alt == 1 and not any('fremd' in f for f in os.listdir(os.path.dirname(p))),
       'Mitschnitt: Stand vom Vortag nicht geschrieben (zu_alt), fremde Entity nie')
    # Wiederverbinden: Stand mit gleicher Zeit -> kein Punkt; neuer Motor liest den letzten Punkt aus der Datei
    ms2 = Mitschnitt(home, anlage=an, uhr=lambda: uhr[0], zugang=lambda: ('https://ha', 'k'))
    ms2.reihen_lesen()
    n = ms2.verarbeite({'event': {'a': {'sensor.gs_w': {'s': 'unavailable', 'a': {}, 'lc': t0 + 40}}}})
    n2 = ms2.verarbeite({'event': {'a': {'sensor.gs_w': {'s': '7', 'a': {'unit_of_measurement': 'W'}, 'lc': t0 + 50}}}})
    ck(n == 0 and n2 == 1 and len(open(p).read().splitlines()) == 6, 'Mitschnitt: Wiederverbinden schreibt nur Neueres (letzter Punkt aus der Datei)')
    z0 = ms2.zustand()
    ck(z0['reihen'][0]['letzter_wert'] == '7' and z0['reihen'][0]['punkte_heute'] == 1 and z0['tage'] == 1 and 'warnung' not in z0,
       'Mitschnitt: Zustand je Reihe; getrennt seit dem Start (< 10 min) -> noch keine Warnung')
    ms2.schliessen()
    # Zweitpruefer e1612b: Stand vom Vortag (nicht geschrieben) + reiner Attribut-Diff -> der Zustand, nie null
    ms6 = Mitschnitt(home, anlage=an, uhr=lambda: uhr[0], zugang=lambda: ('http://ha', 'k'))
    ms6.reihen_lesen()
    ms6.tageswechsel()
    ms6.verarbeite({'event': {'a': {'sensor.last': {'s': '0.8', 'a': {'unit_of_measurement': 'kW'}, 'lc': t0 - 90000}}}})
    ms6.verarbeite({'event': {'c': {'sensor.last': {'+': {'lu': t0 + 60, 'a': {'friendly_name': 'x'}}}}}})
    zl = [json.loads(x) for x in open(os.path.join(home, 'motor/lauf/mitschnitt/20261124/sensor.last.jsonl'))]
    ck([(x['v'], x['u']) for x in zl] == [('0.8', 'kW')], 'Mitschnitt: Attribut-Diff nach einem Stand vom Vortag schreibt den Zustand (%s)' % zl)
    # Ereignis von 23:59:59, verarbeitet nach Mitternacht: Vortag, solange nicht gepackt
    uhr[0] = time.mktime(dt.datetime(2026, 11, 25, 0, 0, 3).timetuple())
    za = ms6.zu_alt
    ms6.verarbeite({'event': {'c': {'sensor.last': {'+': {'s': '0.9', 'lc': uhr[0] - 4}}}}})
    ck(os.path.join(home, 'motor/lauf/mitschnitt/20261124/sensor.last.jsonl') and ms6.zu_alt == za and
       open(os.path.join(home, 'motor/lauf/mitschnitt/20261124/sensor.last.jsonl')).read().count('0.9') == 1, 'Mitschnitt: spaetes Ereignis von gestern landet im Vortag (nicht gepackt)')
    uhr[0] += 700
    ms6.tageswechsel()
    ck(os.path.isfile(os.path.join(home, 'motor/lauf/mitschnitt/20261124/sensor.last.jsonl.gz')) and not ms6.pack_offen, 'Mitschnitt: Vortag gepackt 10 min nach Mitternacht')
    ms6.schliessen()
    uhr[0] = t0
    open(os.path.join(home, 'motor/lauf/mitschnitt/20260101'), 'w').write('keine Mappe')
    ms6.tageswechsel()
    ck(os.path.isfile(os.path.join(home, 'motor/lauf/mitschnitt/20260101')), 'Mitschnitt: Datei mit Tagesnamen stoert den Tageswechsel nicht')
    os.remove(os.path.join(home, 'motor/lauf/mitschnitt/20260101'))
    # Tageswechsel: packen, 60 Tage, Grenze
    alt = os.path.join(home, 'motor/lauf/mitschnitt/20260901')
    os.makedirs(alt)
    open(os.path.join(alt, 'sensor.gs_w.jsonl.gz'), 'wb').write(b'x')
    zwi = os.path.join(home, 'motor/lauf/mitschnitt/20261120')
    os.makedirs(zwi)
    open(os.path.join(zwi, 'sensor.gs_w.jsonl.gz'), 'wb').write(os.urandom(1100000))
    uhr[0] = t0 + 86400
    ms.stop.clear()
    ms.tageswechsel()
    tg = sorted(os.listdir(ms.ordner))
    ck(tg == ['20261124'] and os.path.isfile(p + '.gz') and not os.path.exists(p) and gzip.open(p + '.gz').read().count(b'\n') == 6,
       'Mitschnitt: Vortag gepackt, > 60 Tage weg, ueber der Grenze (1 MB) der aelteste Tag weg: %s' % tg)
    ck(ms.fehler and 'Platz' in ms.fehler['text'], 'Mitschnitt: Loeschen wegen Platz steht im Fehlerfeld')
    # Abbruch der Verbindung: Ausnahme -> lauf wartet und verbindet neu; ping ohne pong -> Abbruch
    ms3 = Mitschnitt(home, anlage=an, uhr=lambda: uhr[0], zugang=lambda: ('http://ha', 'k'))
    versuche = []

    def verbinde3(u):
        versuche.append(u)
        if len(versuche) == 1:
            raise OSError('Verbindung abgelehnt')
        return _WS([{'type': 'auth_required'}, {'type': 'auth_invalid'}], ms3.stop)
    ms3.verbinde = verbinde3
    ms3.stop.wait = lambda s: (len(versuche) >= 2 and ms3.stop.set()) or None
    ms3.lauf()
    ck(len(versuche) == 2 and 'abgelehnt' in ms3.fehler['text'] and ms3.verbunden_seit is None, 'Mitschnitt: Fehler -> warten, neu verbinden; Anmeldung abgelehnt steht im Fehler')
    ms4 = Mitschnitt(home, anlage=an, uhr=lambda: uhr[0], zugang=lambda: ('http://ha', 'k'))
    still = _WS([{'type': 'auth_required'}, {'type': 'auth_ok'}, {'id': 1, 'type': 'result', 'success': True}], ms4.stop)
    ms4.verbinde = lambda u: still
    zaehl = [0]

    def recv4():
        zaehl[0] += 1
        uhr[0] += 31
        if still.rein:
            return json.dumps(still.rein.pop(0))
        if zaehl[0] > 50:
            ms4.stop.set()
        raise type('WebSocketTimeoutException', (Exception,), {})()
    still.recv = recv4
    try:
        ms4.sitzung()
        ck(False, 'Mitschnitt: ping ohne pong -> Abbruch')
    except RuntimeError as ex:
        ck('ping' in str(ex) and any(x.get('type') == 'ping' for x in still.raus), 'Mitschnitt: ping ohne pong -> Abbruch')
    aussen = []
    ms7 = Mitschnitt(home, anlage=an, uhr=lambda: uhr[0], zugang=lambda: ('http://ha', 'k'), fehl=aussen.append)
    for x in ('HA weg', 'HA weg', 'HA weg', 'anderer Grund'):
        ms7._fehl(x)
    ck(aussen == ['Mitschnitt: HA weg', 'Mitschnitt: anderer Grund'], 'Mitschnitt: derselbe Fehler geht nur einmal an den Motor (%s)' % aussen)
    ms5 = Mitschnitt(home, anlage=_Anlage([], {}, {}), uhr=lambda: uhr[0], zugang=lambda: ('http://ha', 'k'))
    try:
        ms5.sitzung()
        ck(False, 'Mitschnitt: ohne Reihe -> Fehler mit Grund')
    except RuntimeError as ex:
        ck('keine Reihe' in str(ex), 'Mitschnitt: ohne Reihe -> Fehler mit Grund')
