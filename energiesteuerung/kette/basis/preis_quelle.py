# -*- coding: ascii -*-
"""basis.preis_quelle -- PREIS_QUELLE_V1 (20.12.2026, Luecke P1/P2 der RECHERCHE_2026-12-70_UNIVERSELL, Bauform BAU_2026-12-70_PREIS_PV).

Macht aus der Preis-Entity eines Standorts -- gleich, welche Integration sie liefert -- die EINE Form, die Verteiler (vt_02 tibber_viertel) und
zeitreihe.py (schatten_rest.preise_aus_ha) seit Tibber lesen ("Tibber-Form"):
  state            Preis jetzt in ct/kWh (Text)
  heute_viertel    [{"t": "HH:MM", "ct": x}, ...] je Viertel des Kalendertags (92/96/100), Ortszeit
  morgen_viertel   dasselbe fuer morgen, nur wenn der ganze Tag bekannt ist
  viertel_abruf    jetzt (Ortszeit, ISO) -- der Tag von heute_viertel (DST_PREIS_V1 im Verteiler)
  viertel_status   'OK' | 'OK, morgen noch offen' | 'OK, <n> vergangene Viertel ergaenzt'
  unit_of_measurement 'ct/kWh', quelle (erkannte Form), raster_min, brutto (Text, nur mit Aufschlag), fassung
Gerufen von basis/norm.py (Quellform `reihe: preis`, BAU_2026-12-70_NORMIERUNG) und von basis/evcc_quelle.py (viertel_liste).

Erkannte Formen (Feldnamen aus dem Quellcode der Integrationen, belegt 20.12.2026):
  tibber        heute_viertel/morgen_viertel (unser Poller, evcc_quelle) -- wird unveraendert durchgereicht
  liste         Attribut-Liste von dicts mit Zeit + Preis: EPEX Spot `data` (start_time/end_time/price_per_kwh), Tibber Prices HACS
                `data` (start_time/price_per_kwh), ENTSO-E `prices` bzw. `prices_today`+`prices_tomorrow` (time/price, str(datetime)),
                Nordpool HACS `raw_today`+`raw_tomorrow` (start/end/value), Aktions-Spiegel der Integration `reihe` ([start, ende, wert])
  evcc_intg     `rates` {start_utc, deltas_in_minutes, values} (ha-evcc, compress_general)
  zeitpunkte    dict {iso: wert} in einem Attribut (Rueckfall)
Einheit: unit_of_measurement der Entity (bzw. `einheit`/`unit` am Attribut, Nordpool `price_in_cents`); umgerechnet NUR ueber norm.umrechnen.
Unbekannt oder nicht umrechenbar -> unavailable mit Grund, nie geraten.
Raster: aus den Zeitstempeln. Ein Viertel ist das zeitgewichtete Mittel aller Intervalle, die es ueberdecken (60/30 min -> wiederholt,
5 min -> gemittelt). Ein Viertel, das nicht ganz ueberdeckt ist, fehlt. Fehlt ein KOMMENDES Viertel von heute: unavailable. Vergangene Viertel
von heute (Quellen, die erst ab jetzt liefern) werden mit dem ersten bekannten Wert des Tages ergaenzt und im Status gezaehlt -- sie planen nichts.
Netto -> brutto (Form der Normierung): nur wenn aufschlag_ct_kwh gesetzt ist: ct = (ct + aufschlag) x (1 + mwst_pct/100)
(dieselbe Formel wie evcc: (price + charges) x (1 + tax)). Ohne Aufschlag gilt die Quelle als Endpreis.

Preis nach Uhrzeit (ZONEN_V1, 23.12.2026): `zonen` in der Form = Zu- oder Abschlag je Fenster in ct/kWh brutto, zuletzt gerechnet, auch auf die Tibber-Form.
Das deckt das zeitvariable Netzentgelt nach Par. 14a EnWG (Modul 3; Abstand zum Standardpreis, die Fenster gelten taeglich in Ortszeit, in hoechstens
zwei Quartalen darf der Netzbetreiber darauf verzichten -- BNetzA BK8-22/010-A, FAQ) und Tag/Nacht-Tarife. Fester Preis mit Zonen: quelle FEST_EID und
`fest_ct`; diese Entity gibt es in Home Assistant nicht, die Reihe entsteht hier.

Nur Standardbibliothek, rein (keine Uhr ausser dem Argument jetzt, kein Netz, keine Datei). aus_zustand() wirft nie.
"""
import datetime as _dt
import math

FASSUNG = 'PREIS_QUELLE_V1'
VIERTEL_S = 900
ZIEL = 'ct/kWh'
LISTEN_ATTR = (('raw_today', 'raw_tomorrow'), ('prices_today', 'prices_tomorrow'), ('data',), ('prices',), ('reihe',), ('rates',))
ZEIT_K = ('start_time', 'start', 'startsAt', 'starts_at', 'time', 'period_start', 'von', 't')
ENDE_K = ('end_time', 'end', 'endsAt', 'ends_at', 'bis')
WERT_K = ('price_per_kwh', 'price', 'total', 'value', 'wert', 'ct', 'preis')
DICT_ATTR = ('prices_dict', 'preise', 'werte')
KW_AUFSCHLAG = 'aufschlag_ct_kwh'   # in der Form der Normierung (BAU_2026-12-70_NORMIERUNG par. 2a REIHE_V1: Parameter stehen in der Form)
KW_MWST = 'mwst_pct'
KW_ZONEN = 'zonen'                    # [{'von': 'HH:MM', 'bis': 'HH:MM', 'ct': brutto, ['quartale': [1..4]], ['tage': [0..6], Montag = 0]}]
KW_FEST = 'fest_ct'
FEST_EID = 'sensor.es_festpreis'
FORM_SCHLUESSEL = ('reihe', 'quelle', 'einheit', KW_AUFSCHLAG, KW_MWST, KW_ZONEN, KW_FEST)
ZONEN_MAX = 24
NETTO_VERDACHT_CT = 10.0   # Gegenprobe: ein Endpreis liegt in DE im Tagesmittel ueber 10 ct/kWh; ein Boersenpreis meist darunter

_UM = None   # Attrappe fuer den Selbsttest; sonst norm.umrechnen


def _norm():
    """basis/norm.py neben dieser Datei -- als Paket-Teil, sonst ueber den Pfad (wie anlage._norm_laden: Verteiler und Gates laden basis-Dateien
    per Dateipfad, ohne Paket). Fehlt sie, ImportError (der Aufrufer macht daraus unavailable mit Grund)."""
    try:
        from . import norm as n
        return n
    except ImportError:
        pass
    import importlib.util as _ilu
    import os as _os
    import sys as _sys
    p = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'norm.py')
    m = _sys.modules.get('es_basis_norm')
    if m is not None and getattr(m, '__file__', None) == p:
        return m
    if not _os.path.isfile(p):
        raise ImportError('basis/norm.py fehlt')
    sp = _ilu.spec_from_file_location('es_basis_norm', p)
    m = _ilu.module_from_spec(sp)
    _sys.modules['es_basis_norm'] = m
    sp.loader.exec_module(m)
    return m


def _umrechnen(wert, von, nach):
    f = _UM if _UM is not None else _norm().umrechnen   # BAU_2026-12-70_NORMIERUNG par. 4: Einheiten nur ueber norm.umrechnen
    return f(wert, von, nach)


def _zahl(x):
    if isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        if isinstance(x, str) and x.count(',') == 1 and '.' not in x:   # N6: Komma nur in Attributen von HACS-Integrationen
            try:
                v = float(x.replace(',', '.'))
            except ValueError:
                return None
        else:
            return None
    return v if math.isfinite(v) else None


def _zeit(x, tz):
    """ISO (mit T oder Leerzeichen wie str(datetime)), datetime oder Unix-Sekunden -> unix float. Ohne Zone: Ortszeit tz. Sonst None."""
    try:
        if isinstance(x, bool):
            return None
        if isinstance(x, (int, float)):
            return float(x) if math.isfinite(x) and x > 1e9 else None
        if isinstance(x, _dt.datetime):
            d = x
        elif isinstance(x, str):
            d = _dt.datetime.fromisoformat(x.strip().replace('Z', '+00:00'))
        else:
            return None
        if d.tzinfo is None:
            d = d.replace(tzinfo=tz)
        return d.timestamp()
    except (ValueError, OverflowError, OSError):
        return None


def _erstes(d, keys):
    for k in keys:
        if k in d:
            return d[k]
    return None


def _einheit(zustand, attr_einheit=None):
    a = zustand.get('attributes') or {}
    if attr_einheit:
        return attr_einheit
    if a.get('price_in_cents') is True:   # Nordpool HACS: Cent je eingestellter Einheit (kWh, Wh oder MWh) -- MWh/Wh nie still als kWh
        u = str(a.get('unit') or 'kWh')
        return 'ct/' + ('MWh' if 'MWh' in u else 'Wh' if u.endswith('/Wh') or u == 'Wh' else 'kWh')
    for k in ('unit_of_measurement', 'unit', 'einheit'):
        u = a.get(k)
        if isinstance(u, str) and '/' in u:
            return u.strip()
    return None


def _leer(p):
    """PREIS_LEER_V1 (22.12.2026, Gesamtpruefung): ein Eintrag mit Zeit und leerem Preis ist eine Luecke, keine fremde Form -- aeltere Nord-Pool-Fassungen und
    ENTSO-E listen morgen so, bevor die Preise da sind; bis hierher fielen damit auch die Preise von heute weg"""
    if isinstance(p, dict):
        W = [p[k] for k in WERT_K if k in p]
        return bool(W) and all(map(_leer_wert, W))
    return _leer_wert(p[2 if len(p) >= 3 else 1])


def _leer_wert(w):
    return w is None or isinstance(w, float) and math.isnan(w) or isinstance(w, str) and w.strip().lower() in ('', 'unknown', 'unavailable', 'none', 'null', 'nan')


def _aus_liste(L, tz):
    """[dict|list] -> [(start, ende|None, wert)] oder None (Form passt nicht)."""
    out = []
    for p in L:
        if isinstance(p, dict):
            s, e, w = _zeit(_erstes(p, ZEIT_K), tz), _erstes(p, ENDE_K), _zahl(_erstes(p, WERT_K))
            e = _zeit(e, tz) if e is not None else None
        elif isinstance(p, (list, tuple)) and len(p) >= 2:
            s = _zeit(p[0], tz)
            e = _zeit(p[1], tz) if len(p) >= 3 else None
            w = _zahl(p[2] if len(p) >= 3 else p[1])
        else:
            return None
        if s is None or w is None and not _leer(p):
            return None
        out.append((s, e, w))
    return out


def _aus_rates(r, tz):
    """ha-evcc compress_general: start_utc + deltas_in_minutes (Abstand je zwei Starts, n-1 Stueck) + values."""
    s0 = _zeit(r.get('start_utc'), tz)
    d, v = r.get('deltas_in_minutes'), r.get('values')
    if s0 is None or not isinstance(d, list) or not isinstance(v, list) or not v or len(d) != len(v) - 1:
        return None
    out, t = [], s0
    for i, w in enumerate(v):
        w = _zahl(w)
        if w is None:
            return None
        dm = _zahl(d[i]) if i < len(d) else (_zahl(d[-1]) if d else None)
        if dm is None or dm <= 0:
            return None
        out.append((t, t + dm * 60.0, w))
        t += dm * 60.0
    return out


def intervalle(zustand, tz, einheit=None):
    """Zustand einer HA-Entity (dict state/attributes) -> {'form', 'einheit', 'iv': [(start, ende, wert)] sortiert, ende ergaenzt} oder
    {'form': None, 'grund': str}. Tibber-Form -> {'form': 'tibber'} (ohne iv). Wirft nie."""
    try:
        if not isinstance(zustand, dict):
            return {'form': None, 'grund': 'Preis-Entity fehlt'}
        if str(zustand.get('state')) in ('unavailable', 'unknown'):
            return {'form': None, 'grund': 'Preis-Entity ist %s' % zustand.get('state')}
        a = zustand.get('attributes') or {}
        if isinstance(a.get('heute_viertel'), list) and a.get('heute_viertel'):
            return {'form': 'tibber'}
        iv, form, ae = None, None, None
        for keys in LISTEN_ATTR:
            teile = [a.get(k) for k in keys]
            if keys == ('rates',):
                if isinstance(teile[0], dict):
                    iv, form = _aus_rates(teile[0], tz), 'evcc_intg'
                    if iv is not None:
                        break
                continue
            if not isinstance(teile[0], list) or not teile[0]:
                continue
            L = [x for t in teile if isinstance(t, list) for x in t]
            iv = _aus_liste(L, tz)
            if iv is not None:
                form = 'liste:' + '+'.join(keys)
                if keys == ('reihe',):
                    ae = a.get('reihe_einheit')
                break
        if iv is None:
            for k in DICT_ATTR + ('watts_unbenutzt',):
                d = a.get(k)
                if isinstance(d, dict) and d:
                    L = [(_zeit(t, tz), None, _zahl(w)) for t, w in d.items()]
                    if all(x[0] is not None and (x[2] is not None or _leer_wert(w)) for x, w in zip(L, d.values())) and any(x[2] is not None for x in L):   # PREIS_LEER_V1
                        iv, form = L, 'zeitpunkte:' + k
                        break
        if not iv:
            return {'form': None, 'grund': 'keine Preisreihe in den Attributen erkannt'}
        iv = sorted(iv, key=lambda x: x[:1])
        # RASTER_KAPPE_V1: ein fehlendes Ende ist der naechste Anfang, hoechstens ein Raster (kleinster Abstand der Anfaenge)
        # weiter -- eine Luecke in der Reihe bleibt Luecke und wird nie still mit dem Wert davor gefuellt.
        schritte = [b[0] - a_[0] for a_, b in zip(iv, iv[1:]) if b[0] > a_[0]]
        raster = min(schritte) if schritte else None
        voll = []
        for i, (s, e, w) in enumerate(iv):
            if w is None:   # PREIS_LEER_V1: eine Luecke; Raster und naechster Anfang kennen sie
                continue
            if e is None:
                if raster is None:
                    return {'form': None, 'grund': 'Preisreihe mit nur einem Eintrag ohne Ende'}
                e = s + raster
                if i + 1 < len(iv):
                    e = min(e, iv[i + 1][0])
            if e <= s:
                return {'form': None, 'grund': 'Preisreihe: Ende vor Anfang'}
            voll.append((s, e, w))
        if not voll:
            return {'form': None, 'grund': 'Preisreihe ohne einen einzigen Wert'}
        u = einheit or _einheit(zustand, ae)
        if u is None:
            return {'form': None, 'grund': 'Preisreihe ohne Einheit (bitte in der Einrichtung angeben)'}
        return {'form': form, 'einheit': u, 'iv': voll, 'raster_min': int(round(min(e - s for s, e, _ in voll) / 60.0))}
    except Exception as x:   # noqa: BLE001
        return {'form': None, 'grund': 'preis_quelle: %s' % type(x).__name__}


def viertel_des_tags(tag, tz):
    """Starts (unix) der Viertel des Kalendertags in tz -- 92/96/100 an den Umstelltagen."""
    a = _dt.datetime(tag.year, tag.month, tag.day, tzinfo=tz).timestamp()
    n_ = tag + _dt.timedelta(days=1)
    b = _dt.datetime(n_.year, n_.month, n_.day, tzinfo=tz).timestamp()
    return [a + VIERTEL_S * i for i in range(int(round((b - a) / VIERTEL_S)))]


def viertel_wert(iv, q):
    """zeitgewichtetes Mittel der Intervalle ueber [q, q+900) oder None, wenn das Viertel nicht ganz ueberdeckt ist."""
    s = e = 0.0
    for a, b, w in iv:
        lo, hi = max(a, q), min(b, q + VIERTEL_S)
        if hi > lo:
            s += w * (hi - lo)
            e += hi - lo
    return s / e if e >= VIERTEL_S - 1e-6 else None


def viertel_liste(iv, tag, tz, faktor=None, nachher=None):
    """-> [{"t": "HH:MM", "ct": x}] des Kalendertags oder (None, Anzahl fehlender) . faktor(wert) -> ct; nachher(unix) -> True, wenn das
    Viertel vorbei ist und fehlen darf (dann der erste bekannte Wert). -> (liste|None, ergaenzt, fehlend)"""
    qs = viertel_des_tags(tag, tz)
    roh = [viertel_wert(iv, q) for q in qs]
    erst = next((w for w in roh if w is not None), None)
    out, erg, fehl = [], 0, 0
    for q, w in zip(qs, roh):
        if w is None:
            if nachher is not None and nachher(q) and erst is not None:
                w = erst
                erg += 1
            else:
                fehl += 1
                continue
        ct = faktor(w) if faktor else w
        out.append({'t': _dt.datetime.fromtimestamp(q, tz).strftime('%H:%M'), 'ct': round(ct, 4)})
    return (out if not fehl else None), erg, fehl


def brutto_regel(kennwerte):
    """Form der Normierung (dict) -> (funktion ct -> ct, Text) . Ohne aufschlag_ct_kwh: (None, None) = Quelle ist Endpreis."""
    k = kennwerte if isinstance(kennwerte, dict) else {}
    auf = _zahl(k.get(KW_AUFSCHLAG))
    if auf is None:
        return None, None
    mw = _zahl(k.get(KW_MWST))
    mw = 0.0 if mw is None else mw
    return (lambda ct: (ct + auf) * (1.0 + mw / 100.0)), '(Boerse + %.2f ct) x %.2f' % (auf, 1.0 + mw / 100.0)


def _minute(x):
    """'HH:MM' (00:00..24:00, nur ganze Viertel) -> Minute des Tags oder None"""
    t = x.split(':') if isinstance(x, str) else []
    if len(t) != 2 or not all(len(y) in (1, 2) and y.isascii() and y.isdigit() for y in t):
        return None
    m = int(t[0]) * 60 + int(t[1])
    return m if int(t[1]) < 60 and m <= 1440 and m % 15 == 0 else None


def _zone_gilt(z, minute, wochentag, quartal):
    a, b = _minute(z['von']), _minute(z['bis'])
    drin = a <= minute < b if a < b else minute >= a or minute < b   # von 23:45 bis 04:45: ueber Mitternacht, beide Teile zaehlen zu ihrem eigenen Kalendertag
    return drin and wochentag in z.get('tage', range(7)) and quartal in z.get('quartale', (1, 2, 3, 4))


def zonen_fehler(Z):
    """ZONEN_V1: -> [Text]; leer = gut. Zwei Fenster duerfen sich nie ueberschneiden."""
    if not isinstance(Z, list) or not 1 <= len(Z) <= ZONEN_MAX:
        return ['Preis nach Uhrzeit: 1 bis %d Zeitfenster' % ZONEN_MAX]
    for i, z in enumerate(Z):
        n = 'zonen %d' % (i + 1)
        if not isinstance(z, dict) or not {'von', 'bis', 'ct'} <= set(z) <= {'von', 'bis', 'ct', 'quartale', 'tage'}:
            return ['%s: braucht von, bis, ct' % n]
        a, b = _minute(z['von']), _minute(z['bis'])
        if a is None or b is None or a == b or a == 1440:
            return ['%s: von und bis als Uhrzeit in Viertelstunden, z. B. 16:45 und 20:15' % n]
        if isinstance(z['ct'], str) or _zahl(z['ct']) is None or not -100 <= _zahl(z['ct']) <= 100:
            return ['%s: ct muss eine Zahl -100..100 sein' % n]
        for k, w in (('quartale', range(1, 5)), ('tage', range(7))):
            v = z.get(k, [w[0]])
            if not isinstance(v, list) or not v or len(set(map(str, v))) != len(v) or not all(isinstance(x, int) and not isinstance(x, bool) and x in w for x in v):
                return ['%s: %s aus %d..%d' % (n, k, w[0], w[-1])]
    for q in range(1, 5):
        for t in range(7):
            for m in range(0, 1440, 15):
                if sum(_zone_gilt(z, m, t, q) for z in Z) > 1:
                    return ['zonen: zwei Fenster ueberschneiden sich um %02d:%02d' % (m // 60, m % 60)]
    return []


def zuschlag(Z, unix, tz):
    """ZONEN_V1: Zu- oder Abschlag (ct/kWh brutto) im Viertel ab unix; ohne Fenster 0. Z ist geprueft (zonen_fehler)."""
    d = _dt.datetime.fromtimestamp(unix, tz)
    return next((float(z['ct']) for z in Z or () if _zone_gilt(z, d.hour * 60 + d.minute, d.weekday(), (d.month + 2) // 3)), 0.0)


def fenster_text(x):
    """'16:45-20:15, 23 bis 5 Uhr' -> [(von, bis)] als 'HH:MM'; ValueError mit Klartext fuer den Menschen."""
    import re
    out = []
    for t in re.split(r'[,;\n]|\bund\b', str(x or '')):
        t = t.strip()
        if not t:
            continue
        m = re.fullmatch(r'(?:von\s+)?(\d{1,2})(?:[:.](\d{2}))?\s*(?:Uhr)?\s*(?:-|\u2013|\u2014|bis)\s*(\d{1,2})(?:[:.](\d{2}))?\s*(?:Uhr)?', t, re.I)
        p = ['%02d:%s' % (int(a), b or '00') for a, b in ((m[1], m[2]), (m[3], m[4]))] if m else None
        if not p or None in (_minute(p[0]), _minute(p[1])) or p[0] in (p[1], '24:00'):
            raise ValueError('\u201e%s\u201c verstehe ich nicht. Bitte so: 16:45-20:15, in Viertelstunden' % t[:40])
        out.append(tuple(p))
    return out


def modul3(standard, hoch, niedrig, fenster_hoch, fenster_niedrig, quartale=(1, 2, 3, 4)):
    """Zeitvariables Netzentgelt (Par. 14a EnWG, Modul 3), wie es im Preisblatt des Netzbetreibers steht: drei Arbeitspreise in ct/kWh, alle mit Mehrwertsteuer, die Fenster
    als Text (fenster_text), die Quartale, in denen es gilt. -> (zonen, [Hinweis]); ValueError mit Klartext. Die Hinweise sind weich: Vorgaben laut BDEW-Anwendungshilfe
    Modul 3 V1.2 (Hoch hoechstens das Doppelte, Niedrig 10 bis 40 % des Standardpreises, Hoch mindestens 2 h am Tag, mindestens zwei Quartale)."""
    P = [_zahl(x) for x in (standard, hoch, niedrig)]
    if None in P or not all(0 <= x <= 50 for x in P) or P[0] <= 0:
        raise ValueError('Bitte alle drei Preise in Cent je kWh eintragen, 0 bis 50')
    s, h, n = P
    if not n <= s <= h or n == h:
        raise ValueError('Der Niedrigtarif muss unter und der Hochtarif \u00fcber dem Standardtarif liegen')
    H, N = fenster_text(fenster_hoch), fenster_text(fenster_niedrig)
    if not H and not N:
        raise ValueError('Bitte mindestens ein Zeitfenster eintragen')
    q = sorted(set(quartale or ()))
    if not q or not all(isinstance(x, int) and not isinstance(x, bool) and 1 <= x <= 4 for x in q):
        raise ValueError('Bitte mindestens ein Quartal ausw\u00e4hlen')
    Z = [dict({'von': a, 'bis': b, 'ct': round(p - s, 4)}, **({} if q == [1, 2, 3, 4] else {'quartale': q})) for L, p in ((H, h), (N, n)) for a, b in L]
    f = zonen_fehler(Z)
    if f:
        raise ValueError('Zwei Zeitfenster \u00fcberschneiden sich' if 'ueberschneiden' in f[0] else f[0])
    hin = []
    if h > 2 * s * 1.01:
        hin.append('Der Hochtarif ist mehr als doppelt so hoch wie der Standardtarif. Das ist nicht erlaubt, bitte noch einmal auf das Preisblatt sehen.')
    if not 0.099 * s <= n <= 0.404 * s:
        hin.append('Der Niedrigtarif liegt sonst bei 10 bis 40 % des Standardtarifs, bitte noch einmal auf das Preisblatt sehen.')
    if sum((_minute(b) - _minute(a)) % 1440 for a, b in H) < 120:
        hin.append('Der Hochtarif gilt sonst mindestens zwei Stunden am Tag.')
    if len(q) < 2:
        hin.append('Das zeitvariable Netzentgelt gilt sonst in mindestens zwei Quartalen.')
    return Z, hin


def einspeise_vorschlag(kwp, inbetrieb, smartmeter_seit=None, heute=None):
    """Vorschlag fuer die Einrichtung (deutsche Hausanlage unter 100 kW mit fester Verguetung), kein Rechtsrat -- der Mensch bestaetigt oder aendert ihn. inbetrieb, smartmeter_seit: date.
    -> {'grenze_pct', 'einspeise_grenze_kw': Zahl oder None, 'einspeisung_null_negativ': 0/1}. Quellen (23.12.2026): Par. 9 und Par. 100 Abs. 46 EEG (ab 25.02.2025: 60 % bis zum Einbau von
    Smart Meter und Steuerbox), Par. 51 Abs. 2 EEG (0 ct erst nach dem Jahr, in dem der Smart Meter kam); ab 2027 50 % (EEG 2027, vom Bundesrat am 18.12.2026 gebilligt, Verkuendung
    und Zustimmung der EU standen noch aus). Ob die Steuerbox eingebaut ist, weiss nur der Mensch: mit Smart Meter schlaegt die App die Grenze weiter vor."""
    k = _zahl(kwp)
    if k is None or not 0 < k < 100:
        raise ValueError('Bitte die Leistung der PV-Anlage in kWp angeben, unter 100')
    inbetrieb, smartmeter_seit = (x.date() if isinstance(x, _dt.datetime) else x for x in (inbetrieb, smartmeter_seit))
    if not isinstance(inbetrieb, _dt.date):
        raise ValueError('Bitte das Datum der Inbetriebnahme angeben')
    heute = heute or _dt.date.today()
    pct = None if inbetrieb < _dt.date(2025, 2, 25) else 60 if inbetrieb < _dt.date(2027, 1, 1) else 50
    null = pct is not None and smartmeter_seit is not None and smartmeter_seit.year < heute.year
    return {'grenze_pct': pct, 'einspeise_grenze_kw': None if pct is None else round(k * pct / 100.0, 2), 'einspeisung_null_negativ': 1 if null else 0}


def _zonen_dazu(erg, jetzt, tz, Z):
    """ZONEN_V1: Tibber-Form -> dieselbe mit Zu- und Abschlaegen (neues Objekt). Wirft ValueError, wenn eine Liste nicht zu ihrem Tag passt: dann gilt kein Preis statt eines falschen."""
    a = dict(erg['attributes'])
    try:
        ab = _dt.datetime.fromisoformat(str(a.get('viertel_abruf')).replace('Z', '+00:00'))
        tag = (ab.astimezone(tz) if ab.tzinfo else ab).date()
    except ValueError:
        raise ValueError('Zeitpunkt des Abrufs fehlt')
    jt, jw = jetzt.timestamp(), None
    for i, k in enumerate(('heute_viertel', 'morgen_viertel')):
        L = a.get(k)
        if not isinstance(L, list) or not L:
            continue
        qs = viertel_des_tags(tag + _dt.timedelta(days=i), tz)
        if len(L) != len(qs):
            raise ValueError('%s passt nicht zu seinem Tag' % k)
        neu = []
        for q, x in zip(qs, L):
            w = _zahl(x.get('ct')) if isinstance(x, dict) else _zahl(x)
            if isinstance(x, dict) and ('ct' not in x or w is None and x['ct'] is not None):
                raise ValueError('%s ohne ct' % k)
            if w is not None:
                w = round(w + zuschlag(Z, q, tz), 4)
                if q <= jt < q + VIERTEL_S:
                    jw = w
            neu.append(dict(x, ct=w) if isinstance(x, dict) else {'t': _dt.datetime.fromtimestamp(q, tz).strftime('%H:%M'), 'ct': w})   # benannt: eine blanke Zahl unter 3 laese der Verteiler als Euro
        a[k] = neu
    for k in ('heute', 'morgen'):   # Stundenlisten des Pollers kennen die Fenster nicht
        a.pop(k, None)
    a[KW_ZONEN] = Z
    if jw is None:   # die Listen reichen nicht bis jetzt (Quelle steht still): der Zuschlag gilt trotzdem
        w = _zahl(erg.get('state'))
        jw = None if w is None else w + zuschlag(Z, jt, tz)
    return {'state': str(erg.get('state')) if jw is None else '%.4f' % jw, 'attributes': a}


def zustand_fest(ct, jetzt, tz):
    """ZONEN_V1: der feste Preis als Reihe in Tibber-Form (heute und morgen bekannt)."""
    heute = jetzt.astimezone(tz).date()
    L = [[{'t': _dt.datetime.fromtimestamp(q, tz).strftime('%H:%M'), 'ct': round(float(ct), 4)} for q in viertel_des_tags(heute + _dt.timedelta(days=i), tz)] for i in (0, 1)]
    return {'state': '%.4f' % float(ct), 'attributes': {'heute_viertel': L[0], 'morgen_viertel': L[1], 'viertel_abruf': jetzt.astimezone(tz).isoformat(timespec='seconds'),
            'viertel_status': 'OK', 'unit_of_measurement': ZIEL, 'quelle': 'fest', 'raster_min': 15, 'reihe_fassung': FASSUNG}}


def aus_zustand(zustand, jetzt, tz, kennwerte=None, einheit=None):
    """_aus_zustand() und danach die Fenster der Form (ZONEN_V1). Wirft nie."""
    r = _aus_zustand(zustand, jetzt, tz, kennwerte, einheit)
    Z = kennwerte.get(KW_ZONEN) if isinstance(kennwerte, dict) else None
    if Z is None or r['state'] == 'unavailable':
        return r
    try:
        f = zonen_fehler(Z)
        if f:
            raise ValueError(f[0])
        return _zonen_dazu(r, jetzt, tz, Z)
    except Exception as x:   # noqa: BLE001
        return {'state': 'unavailable', 'attributes': {'grund': ('Preis nach Uhrzeit: %s' % x)[:200], 'unit_of_measurement': ZIEL, 'reihe_fassung': FASSUNG}}


def _aus_zustand(zustand, jetzt, tz, kennwerte=None, einheit=None):
    """-> {'state', 'attributes'} in Tibber-Form, oder {'state': 'unavailable', 'attributes': {'grund': ...}}. kennwerte: die Form (Aufschlag,
    MwSt); einheit: Einheit der Quelle laut Form (schlaegt die von HA). Wirft nie."""
    def tot(g):
        return {'state': 'unavailable', 'attributes': {'grund': g[:200], 'unit_of_measurement': ZIEL, 'reihe_fassung': FASSUNG}}
    try:
        r = intervalle(zustand, tz, einheit)
        if r['form'] == 'tibber':   # schon Tibber-Form (Poller, evcc_quelle): unveraendert
            a = dict(zustand.get('attributes') or {})
            a.setdefault('reihe_fassung', FASSUNG)
            return {'state': zustand.get('state'), 'attributes': a}
        if r['form'] is None:
            return tot(r['grund'])
        try:
            f_um = (lambda w, u=r['einheit']: _umrechnen(w, u, ZIEL))
            f_um(1.0)
        except Exception:   # noqa: BLE001
            return tot('Einheit %s ist kein Preis je kWh' % r['einheit'])
        br, br_txt = brutto_regel(kennwerte)
        faktor = (lambda w: br(f_um(w))) if br else f_um
        jt = jetzt.timestamp()
        heute = jetzt.astimezone(tz).date()
        h, erg, fehl = viertel_liste(r['iv'], heute, tz, faktor, nachher=lambda q: q + VIERTEL_S <= jt)
        if h is None:
            return tot('Preisreihe deckt heute nicht ganz (%d kommende Viertel fehlen)' % fehl)
        m, _, _ = viertel_liste(r['iv'], heute + _dt.timedelta(days=1), tz, faktor)
        jw = next((faktor(w) for w in [viertel_wert(r['iv'], q) for q in viertel_des_tags(heute, tz) if q <= jt < q + VIERTEL_S] if w is not None), None)
        if jw is None:
            return tot('Preis jetzt fehlt in der Reihe')
        st = 'OK' + (', %d vergangene Viertel ergaenzt' % erg if erg else '') + ('' if m is not None else ', morgen noch offen')
        a = {'heute_viertel': h, 'viertel_abruf': jetzt.astimezone(tz).isoformat(timespec='seconds'), 'viertel_status': st,
             'unit_of_measurement': ZIEL, 'quelle': r['form'], 'raster_min': r['raster_min'], 'einheit_quelle': r['einheit'], 'reihe_fassung': FASSUNG}
        if m is not None:
            a['morgen_viertel'] = m
        if br_txt:
            a['brutto'] = br_txt
        return {'state': '%.4f' % jw, 'attributes': a}
    except Exception as x:   # noqa: BLE001
        return tot('preis_quelle: %s' % type(x).__name__)


def pruefe_form(schluessel, form, eintrag):
    """REIHE_V1 (norm.py): Fehler der Form {'reihe': 'preis', 'quelle': eid, ['einheit'], ['aufschlag_ct_kwh'], ['mwst_pct']} -> [str]."""
    n = 'normierung %s' % schluessel
    f = []
    if not isinstance(form, dict):
        return ['%s: keine Form' % n]
    if not isinstance(form.get('quelle'), str) or '.' not in form.get('quelle', ''):
        f.append('%s: reihe preis braucht genau eine quelle (Entity)' % n)
    for k in form:
        if k not in FORM_SCHLUESSEL:
            f.append('%s: %s gibt es bei reihe preis nicht' % (n, k))
    if (eintrag or {}).get('einheit') != ZIEL:
        f.append('%s: reihe preis nur fuer Rollen in %s' % (n, ZIEL))
    auf, mw = form.get(KW_AUFSCHLAG), form.get(KW_MWST)
    if auf is not None and (_zahl(auf) is None or not -50 <= _zahl(auf) <= 100):
        f.append('%s: %s muss eine Zahl -50..100 sein' % (n, KW_AUFSCHLAG))
    if mw is not None and (_zahl(mw) is None or not 0 <= _zahl(mw) <= 30):
        f.append('%s: %s muss eine Zahl 0..30 sein' % (n, KW_MWST))
    if mw is not None and auf is None:
        f.append('%s: %s ohne %s' % (n, KW_MWST, KW_AUFSCHLAG))
    if form.get('einheit') is not None and not isinstance(form.get('einheit'), str):
        f.append('%s: einheit muss Text sein' % n)
    if KW_ZONEN in form:   # ZONEN_V1
        f += ['%s: %s' % (n, x) for x in zonen_fehler(form[KW_ZONEN])]
    fe = form.get(KW_FEST)
    if (form.get('quelle') == FEST_EID) != (fe is not None):
        f.append('%s: %s und die Quelle %s gehoeren zusammen' % (n, KW_FEST, FEST_EID))
    elif fe is not None and (isinstance(fe, str) or _zahl(fe) is None or not 1 <= _zahl(fe) <= 200 or auf is not None or KW_ZONEN not in form):
        f.append('%s: %s ist der Preis 1..200 ct/kWh ausserhalb der Fenster, mit zonen, ohne Aufschlag' % (n, KW_FEST))
    return f


def normiert(zustaende, form, eintrag, jetzt, tz, kennwerte=None):
    """REIHE_V1 (norm.py zustand): zustaende {eid: HA-Zustand} -> {state, attributes} in Tibber-Form. kennwerte bleibt ungenutzt (Parameter in form)."""
    q = form.get('quelle') if isinstance(form, dict) else None
    if q == FEST_EID and _zahl(form.get(KW_FEST)) is not None:   # ZONEN_V1
        return dict(aus_zustand(zustand_fest(form[KW_FEST], jetzt, tz), jetzt, tz, form), stand=jetzt)   # ohne Quelle in Home Assistant: der Stand ist jetzt
    return aus_zustand((zustaende or {}).get(q), jetzt, tz, form, form.get('einheit') if isinstance(form, dict) else None)


def kandidaten(zustaende, jetzt, tz):
    """Einrichtung (Stufe B der Normierung): alle Entities, deren Attribute eine Preisreihe tragen -> [{entity, form, raster_min, einheit,
    jetzt_ct, morgen, normierung, frage}], die beste zuerst (Tibber-Form, dann mit morgen, dann feineres Raster). normierung ist der Vorschlag
    fuer anlage.json normierung['preis.tibber'] (None bei Tibber-Form: dann direkt zuordnen). frage: Gegenprobe Boersenpreis oder None. Wirft nie."""
    out = []
    try:
        for eid in sorted(e for e in (zustaende or {}) if isinstance(e, str) and e.startswith('sensor.') and not e.startswith('sensor.es_norm_')):
            z = zustaende[eid]
            r = intervalle(z, tz)
            if r.get('form') is None:
                continue
            n = aus_zustand(z, jetzt, tz)
            if n['state'] == 'unavailable':
                continue
            a = n['attributes']
            form = None if r['form'] == 'tibber' else {'reihe': 'preis', 'quelle': eid}
            out.append({'entity': eid, 'form': r['form'], 'raster_min': r.get('raster_min', 15), 'einheit': r.get('einheit', ZIEL),
                        'jetzt_ct': round(float(n['state']), 2), 'morgen': 'morgen_viertel' in a, 'normierung': form, 'frage': gegenprobe(n)})
        out.sort(key=lambda c: (c['normierung'] is not None, not c['morgen'], c['raster_min'], c['entity']))
    except Exception:   # noqa: BLE001
        return out
    return out


def gegenprobe(norm_zustand, kennwerte=None):
    """Einrichtung: Frage in Klartext oder None. Mittel heute < NETTO_VERDACHT_CT ohne erklaerten Aufschlag -> vermutlich Boersenpreis."""
    try:
        a = (norm_zustand or {}).get('attributes') or {}
        L = [x['ct'] for x in a.get('heute_viertel') or [] if isinstance(x, dict) and _zahl(x.get('ct')) is not None]
        if not L or brutto_regel(kennwerte)[0] is not None:
            return None
        mi = sum(L) / len(L)
        if mi < NETTO_VERDACHT_CT:
            return ('Der Strompreis liegt heute im Mittel bei %.1f ct/kWh. Das sieht nach dem reinen Boersenpreis aus. Bitte unter '
                    '"Preisaufschlag" eintragen, was Netzentgelt, Steuern und Abgaben je kWh dazu kosten (steht auf der Rechnung).' % mi)
        return None
    except Exception:   # noqa: BLE001
        return None


def selbsttest():
    import json
    from zoneinfo import ZoneInfo
    global _UM
    tz = ZoneInfo('Europe/Berlin')
    F = {'EUR/kWh': 100.0, '\u20ac/kWh': 100.0, 'ct/kWh': 1.0, 'EUR/MWh': 0.1, 'c/kWh': None}

    def attrappe(w, von, nach):   # nur Faktoren fuer den Test; im Betrieb norm.umrechnen
        if nach != 'ct/kWh' or F.get(von) is None:
            raise ValueError('nicht umrechenbar')
        return w * F[von]
    alt, _UM = _UM, attrappe
    ok, fehl = [0], []

    def ck(b, t):
        if b:
            ok[0] += 1
        else:
            fehl.append(t)
            print('FEHL ' + t)
    try:
        tag = _dt.date(2026, 12, 20)
        jetzt = _dt.datetime(2026, 12, 20, 13, 7, tzinfo=tz)
        a0 = _dt.datetime(2026, 12, 20, tzinfo=tz)

        def iso(k, schritt_min=60, sep='T'):
            return (a0 + _dt.timedelta(minutes=schritt_min * k)).isoformat(sep=sep)
        # EPEX Spot: Stunden, EUR/kWh, data mit start/end, 48 h
        ep = {'state': '0.25', 'attributes': {'unit_of_measurement': '\u20ac/kWh', 'data': [
            {'start_time': iso(i), 'end_time': iso(i + 1), 'price_per_kwh': 0.10 + 0.01 * (i % 24)} for i in range(48)]}}
        z = aus_zustand(ep, jetzt, tz)
        A = z['attributes']
        ck(len(A['heute_viertel']) == 96 and len(A['morgen_viertel']) == 96, 'EPEX Stunden -> 96/96 Viertel')
        ck(A['heute_viertel'][13 * 4 + 2] == {'t': '13:30', 'ct': 23.0} and z['state'] == '23.0000', 'EPEX 13:30 = 23 ct, jetzt 23 (%s)' % z['state'])
        ck(A['quelle'] == 'liste:data' and A['raster_min'] == 60 and A['viertel_status'] == 'OK', 'Form/Raster/Status EPEX')
        # Brutto: (23 + 17) x 1,19
        zb = aus_zustand(ep, jetzt, tz, {KW_AUFSCHLAG: 17, KW_MWST: 19})
        ck(abs(float(zb['state']) - 47.6) < 1e-6 and 'brutto' in zb['attributes'], 'Netto -> brutto (23+17)x1,19 = 47,6')
        bo = dict(ep, attributes=dict(ep['attributes'], data=[dict(x, price_per_kwh=x['price_per_kwh'] - 0.12) for x in ep['attributes']['data']]))
        zbo = aus_zustand(bo, jetzt, tz)
        ck(gegenprobe(zbo) is not None and gegenprobe(zbo, {KW_AUFSCHLAG: 17}) is None and gegenprobe(z) is None,
           'Gegenprobe fragt bei Boersenpreis (9,5 ct), nicht mit Aufschlag, nicht bei 21,5 ct')
        # ENTSO-E: str(datetime) mit Leerzeichen, EUR/MWh, prices_today + prices_tomorrow, Viertel
        en = {'state': '100', 'attributes': {'unit_of_measurement': 'EUR/MWh',
              'prices_today': [{'time': iso(i, 15, ' '), 'price': 100.0 + i} for i in range(96)],
              'prices_tomorrow': [{'time': iso(96 + i, 15, ' '), 'price': 50.0} for i in range(96)]}}
        ze = aus_zustand(en, jetzt, tz)
        ck(ze['attributes']['heute_viertel'][52] == {'t': '13:00', 'ct': 15.2} and ze['attributes']['raster_min'] == 15, 'ENTSO-E MWh -> ct, Viertel 13:00 = 15,2')
        ck(ze['attributes']['morgen_viertel'][0]['ct'] == 5.0, 'ENTSO-E morgen')
        enl = dict(en, attributes=dict(en['attributes'], prices_today=[x for i, x in enumerate(en['attributes']['prices_today']) if i != 60]))
        zel = aus_zustand(enl, jetzt, tz)
        ck(zel['state'] == 'unavailable' and 'kommende' in zel['attributes']['grund'],
           'ENTSO-E ohne Ende, Viertel 15:00 fehlt -> Luecke bleibt (nicht mit 14:45 gefuellt)')
        for w_, wie in ((None, True), ('', True), ('unknown', True), (float('nan'), True), ('kaputt', False)):   # PREIS_LEER_V1: morgen gelistet, aber noch leer -> heute gilt; Text statt Zahl bleibt fremde Form
            zl = aus_zustand(dict(en, attributes=dict(en['attributes'], prices_tomorrow=[dict(x, price=w_) for x in en['attributes']['prices_tomorrow']])), jetzt, tz)
            ck((zl['state'] == ze['state'] and 'morgen_viertel' not in zl['attributes']) == wie and (zl['state'] == 'unavailable') != wie, 'morgen %r (%s)' % (w_, zl['state']))
        zl = aus_zustand(dict(en, attributes=dict(en['attributes'], prices_today=[dict(x, price=None) if i == 60 else x for i, x in enumerate(en['attributes']['prices_today'])])), jetzt, tz)
        ck(zl['state'] == 'unavailable' and 'kommende' in zl['attributes']['grund'], 'ein leeres Viertel heute bleibt eine Luecke, nie der Wert davor')
        zl = aus_zustand(dict(en, attributes=dict(en['attributes'], prices_today=[dict(x, price=None) if i % 2 else x for i, x in enumerate(en['attributes']['prices_today'])])), jetzt, tz)
        ck(zl['state'] == 'unavailable' and intervalle(dict(en, attributes={'unit_of_measurement': 'EUR/MWh', 'prices_today': [dict(x, price=None) if i % 2 else x for i, x in enumerate(en['attributes']['prices_today'])]}), tz)['raster_min'] == 15,
           'jedes zweite Viertel leer: das Raster bleibt 15 min, nichts wird gefuellt')
        ck(intervalle(dict(en, attributes={'unit_of_measurement': 'EUR/MWh', 'prices_today': [dict(x, price=None) for x in en['attributes']['prices_today']]}), tz)['form'] is None, 'nur leere Preise: keine Reihe')
        # Nordpool HACS: raw_today/raw_tomorrow start/end/value, price_in_cents
        npl = {'state': '20', 'attributes': {'price_in_cents': True, 'unit': 'c/kWh',
               'raw_today': [{'start': iso(i), 'end': iso(i + 1), 'value': 20.0} for i in range(24)], 'raw_tomorrow': []}}
        zn = aus_zustand(npl, jetzt, tz)
        zm = aus_zustand(dict(npl, attributes=dict(npl['attributes'], unit='MWh')), jetzt, tz)
        ck(zm['state'] == 'unavailable', 'Nordpool HACS Cent je MWh -> nicht still als ct/kWh (%s)' % zm['state'])
        ck(zn['state'] == '20.0000' and 'morgen_viertel' not in zn['attributes'] and 'morgen noch offen' in zn['attributes']['viertel_status'],
           'Nordpool HACS in Cent, morgen leer -> kein morgen_viertel')
        # ha-evcc rates (komprimiert), Viertel ab jetzt-Viertel (Vergangenes fehlt) -> ergaenzt
        q_jetzt = _dt.datetime(2026, 12, 20, 13, 0, tzinfo=tz)
        rates = {'start_utc': q_jetzt.astimezone(_dt.timezone.utc).isoformat(), 'deltas_in_minutes': [15] * 199, 'values': [0.3] * 200}
        zr = aus_zustand({'state': '0.3', 'attributes': {'unit_of_measurement': 'EUR/kWh', 'rates': rates}}, jetzt, tz)
        ck(zr['state'] == '30.0000' and '52 vergangene Viertel ergaenzt' in zr['attributes']['viertel_status'], 'evcc rates, Vergangenes ergaenzt (%s)' % zr['attributes'].get('viertel_status'))
        # Aktions-Spiegel der Integration: reihe [[start, ende, wert]], 5-min-Raster -> gemittelt
        rh = [[iso(i, 5), iso(i + 1, 5), 0.20 if i % 3 else 0.50] for i in range(288)]
        zh = aus_zustand({'state': '0.2', 'attributes': {'reihe': rh, 'reihe_einheit': 'EUR/kWh'}}, jetzt, tz)
        ck(abs(zh['attributes']['heute_viertel'][0]['ct'] - 30.0) < 1e-9, '5-min-Raster gemittelt: (50+20+20)/3 = 30')
        rh2 = [x for i, x in enumerate(rh) if i != 14 * 12 + 1]   # ein 5-min-Stueck um 14:05 fehlt -> Viertel 14:00 nicht ganz
        zh2 = aus_zustand({'state': '0.2', 'attributes': {'reihe': rh2, 'reihe_einheit': 'EUR/kWh'}}, jetzt, tz)
        ck(zh2['state'] == 'unavailable', 'Viertel nur teils ueberdeckt -> fehlt (kommend: unavailable)')
        # Schnittstelle REIHE_V1 (norm.py): normiert(zustaende, form, eintrag, ...) und pruefe_form
        E_ = {'gruppe': 'rolle', 'einheit': 'ct/kWh'}
        fo = {'reihe': 'preis', 'quelle': 'sensor.epex', 'aufschlag_ct_kwh': 17, 'mwst_pct': 19}
        ck(pruefe_form('preis.tibber', fo, E_) == [], 'pruefe_form gut')
        ck(len(pruefe_form('preis.tibber', {'reihe': 'preis', 'summe': ['a.b', 'c.d'], 'mwst_pct': 40}, E_)) == 4, 'pruefe_form: summe, MwSt zu hoch, ohne Aufschlag, ohne quelle')
        zf = normiert({'sensor.epex': ep}, fo, E_, jetzt, tz, None)
        ck(abs(float(zf['state']) - 47.6) < 1e-6, 'normiert ueber die Form: Aufschlag und MwSt aus der Form')
        ck(normiert({'sensor.epex': {'state': '1', 'attributes': {'data': ep['attributes']['data']}}}, dict(fo, einheit='EUR/kWh'), E_, jetzt, tz)['state'] != 'unavailable',
           'einheit in der Form ersetzt die fehlende Einheit')
        # Tibber-Form unveraendert
        tb = {'state': '28.1', 'attributes': {'heute_viertel': [{'t': '00:00', 'ct': 28.1}], 'viertel_abruf': 'x'}}
        ck(aus_zustand(tb, jetzt, tz)['attributes']['heute_viertel'] == tb['attributes']['heute_viertel'], 'Tibber-Form durchgereicht')
        # Umstelltag Maerz: 92 Viertel
        a3 = _dt.datetime(2026, 3, 29, tzinfo=tz)
        u3 = {'state': '1', 'attributes': {'unit_of_measurement': 'ct/kWh', 'data': [
            {'start_time': (a3.astimezone(_dt.timezone.utc) + _dt.timedelta(hours=i)).isoformat(), 'price_per_kwh': 25.0} for i in range(30)]}}
        z3 = aus_zustand(u3, _dt.datetime(2026, 3, 29, 12, 0, tzinfo=tz), tz)
        ck(len(z3['attributes']['heute_viertel']) == 92, 'Umstelltag 92 Viertel')
        # Gegenproben, die beissen muessen
        ck(aus_zustand({'state': '1', 'attributes': {'data': ep['attributes']['data']}}, jetzt, tz)['state'] == 'unavailable', 'ohne Einheit -> unavailable')
        ck(aus_zustand({'state': '1', 'attributes': {'unit_of_measurement': 'kWh/EUR', 'data': ep['attributes']['data']}}, jetzt, tz)['state'] == 'unavailable',
           'fremde Einheit -> unavailable')
        luecke = dict(ep, attributes=dict(ep['attributes'], data=[x for i, x in enumerate(ep['attributes']['data']) if i != 15]))
        zl = aus_zustand(luecke, jetzt, tz)
        ck(zl['state'] == 'unavailable' and 'kommende' in zl['attributes']['grund'], 'Luecke 15 Uhr (kommend) -> unavailable')
        luecke2 = dict(ep, attributes=dict(ep['attributes'], data=[x for i, x in enumerate(ep['attributes']['data']) if i != 30]))
        ck('morgen_viertel' not in aus_zustand(luecke2, jetzt, tz)['attributes'], 'Luecke morgen -> kein morgen_viertel')
        ck(aus_zustand({'state': 'unavailable', 'attributes': ep['attributes']}, jetzt, tz)['state'] == 'unavailable', 'tote Entity -> unavailable')
        ck(aus_zustand(None, jetzt, tz)['state'] == 'unavailable' and aus_zustand({'state': '1', 'attributes': {}}, jetzt, tz)['state'] == 'unavailable', 'nichts -> unavailable')
        kap = dict(ep, attributes=dict(ep['attributes'], data=ep['attributes']['data'][:5] + [{'start_time': 'x', 'price_per_kwh': 1}]))
        ck(aus_zustand(kap, jetzt, tz)['state'] == 'unavailable', 'kaputter Eintrag -> unavailable')
        ck(aus_zustand({'state': '1', 'attributes': {'unit_of_measurement': 'EUR/kWh', 'rates': dict(rates, deltas_in_minutes=[15] * 10)}}, jetzt, tz)['state']
           == 'unavailable', 'rates mit falscher Laenge -> unavailable')
        K_ = kandidaten({'sensor.epex': ep, 'sensor.npl': npl, 'sensor.tib': {'state': '28', 'attributes': {'heute_viertel': [{'t': '00:00', 'ct': 28}]}},
                         'sensor.leer': {'state': '1', 'attributes': {}}, 'sensor.es_norm_preis_tibber': ep}, jetzt, tz)
        ck([c['entity'] for c in K_] == ['sensor.tib', 'sensor.epex', 'sensor.npl'] and K_[1]['normierung'] == {'reihe': 'preis', 'quelle': 'sensor.epex'}
           and K_[0]['normierung'] is None and K_[1]['morgen'] and not K_[2]['morgen'], 'Kandidaten: Tibber-Form zuerst, dann mit morgen, Norm-Entities nie')
        json.dumps(z)
        # ZONEN_V1: Modul 3 wie E.DIS 2027 (Hoch 10,12, Standard 6,52, Niedrig 0,65 ct brutto; die Lage der Fenster ist hier ein Beispiel)
        Z3 = [{'von': '16:45', 'bis': '20:15', 'ct': 3.6, 'quartale': [1, 4]}, {'von': '23:45', 'bis': '4:45', 'ct': -5.87, 'quartale': [1, 4]}]
        ct = lambda e, h, m=0, k='heute_viertel': e['attributes'][k][h * 4 + m // 15]['ct']   # noqa: E731
        zo = aus_zustand(ep, jetzt, tz, {KW_ZONEN: Z3})
        ck([ct(zo, *x) for x in ((16, 30), (16, 45), (20, 0), (20, 15), (23, 30), (23, 45), (4, 30), (4, 45))] == [26.0, 29.6, 33.6, 30.0, 33.0, 27.13, 8.13, 14.0] and ct(zo, 0, 0, 'morgen_viertel') == 4.13
           and zo['state'] == '23.0000' and zo['attributes'][KW_ZONEN] == Z3, 'Fenster auf Viertel genau, ueber Mitternacht, morgen auch (%s)' % zo['state'])
        ck(aus_zustand(ep, jetzt.replace(hour=17), tz, {KW_ZONEN: Z3})['state'] == '30.6000' and ct(aus_zustand(ep, jetzt, tz, {KW_AUFSCHLAG: 17, KW_MWST: 19, KW_ZONEN: Z3}), 17) == round(44 * 1.19 + 3.6, 4),
           'der Preis jetzt mit Fenster; die Fenster sind brutto, nach Aufschlag und Mehrwertsteuer')
        tv = {'state': '30', 'attributes': {'heute_viertel': [{'t': 'x', 'ct': 30.0}] * 96, 'heute': [{'h': 0, 'ct': 30}], 'viertel_abruf': jetzt.isoformat()}}
        tz_ = aus_zustand(tv, jetzt.replace(hour=18), tz, {KW_ZONEN: Z3})
        ck(tz_['state'] == '33.6000' and ct(tz_, 3) == 24.13 and 'heute' not in tz_['attributes'] and tv['attributes']['heute_viertel'][72]['ct'] == 30.0, 'auch auf die Tibber-Form, das Original bleibt')
        ck(aus_zustand({'state': '1', 'attributes': dict(tv['attributes'], heute_viertel=[{'t': 'x', 'ct': 30.0}] * 95)}, jetzt, tz, {KW_ZONEN: Z3})['state'] == 'unavailable'
           and aus_zustand({'state': '1', 'attributes': dict(tv['attributes'], viertel_abruf=None)}, jetzt, tz, {KW_ZONEN: Z3})['state'] == 'unavailable', 'Liste passt nicht zum Tag -> kein Preis, nie ein falscher')
        ff = {'reihe': 'preis', 'quelle': FEST_EID, KW_FEST: 32, KW_ZONEN: Z3}
        for t_, n_, w_ in ((_dt.datetime(2026, 7, 1, 18, tzinfo=tz), 96, '32.0000'), (_dt.datetime(2026, 3, 29, 18, tzinfo=tz), 92, '35.6000'), (_dt.datetime(2026, 10, 25, 3, tzinfo=tz), 100, '26.1300')):
            x_ = normiert({}, ff, E_, t_, tz)
            ck(x_['state'] == w_ and len(x_['attributes']['heute_viertel']) == n_ and x_['attributes']['heute_viertel'][-1] == {'t': '23:45', 'ct': 32.0 if n_ == 96 else 26.13},
               'fester Preis mit Fenstern, Quartal und Umstelltag %s (%s)' % (t_.date(), x_['state']))
        we = aus_zustand(ep, jetzt, tz, {KW_ZONEN: [{'von': '00:00', 'bis': '24:00', 'ct': -5, 'tage': [5, 6]}]})   # 20.12.2026 ist ein Sonntag
        ck(ct(we, 0) == 5.0 and ct(we, 0, 0, 'morgen_viertel') == 10.0, 'nur am Wochenende')
        ck(pruefe_form('preis.tibber', ff, E_) == [] and pruefe_form('preis.tibber', dict(fo, zonen=Z3), E_) == [], 'pruefe_form: Fenster gut')
        for b_ in ([], 'x', [{}], [dict(Z3[0], von='16:50')], [dict(Z3[0], bis='16:45')], [dict(Z3[0], bis='25:00')], [dict(Z3[0], von='24:00')], [dict(Z3[0], ct='3')], [dict(Z3[0], ct=float('nan'))], [dict(Z3[0], x=1)],
                   [dict(Z3[0], quartale=[])], [dict(Z3[0], quartale=[0])], [dict(Z3[0], quartale=[True])], [dict(Z3[0], tage=[7])], [Z3[0], {'von': '20:00', 'bis': '21:00', 'ct': 1}], [Z3[0]] * 25):
            ck(pruefe_form('preis.tibber', dict(fo, zonen=b_), E_) != [] and aus_zustand(ep, jetzt, tz, {KW_ZONEN: b_})['state'] == 'unavailable', 'kaputte Fenster %r' % (b_,))
        zs_ = {'state': '30.0', 'attributes': {'heute_viertel': [30.0] * 96, 'morgen_viertel': [], 'viertel_abruf': (jetzt - _dt.timedelta(days=2)).isoformat(), 'viertel_status': 'OK', 'unit_of_measurement': ZIEL}}
        zg_ = [{'von': '00:00', 'bis': '24:00', 'ct': 3.5}]
        ck(aus_zustand(zs_, jetzt, tz, {KW_ZONEN: zg_})['state'] == '33.5000', 'Quelle steht still: der Preis jetzt traegt den Zuschlag trotzdem (%s)' % aus_zustand(zs_, jetzt, tz, {KW_ZONEN: zg_})['state'])
        ck(fenster_text('von 22 bis 6 Uhr') == [('22:00', '06:00')] and fenster_text('16\u201420') == [('16:00', '20:00')], 'Fenster wie gesprochen')
        for f_ in (lambda: modul3(8, 12, 2, '16-20', '1-5', None), lambda: modul3(8, 12, 2, '16-20', '1-5', [5]), lambda: einspeise_vorschlag(10, None)):
            try:
                f_(); gut_ = False
            except ValueError as x_:
                gut_ = str(x_).startswith('Bitte')
            ck(gut_, 'Fehlerhafte Angabe: ein Satz fuer den Menschen')
        ck(zonen_fehler([Z3[0], dict(Z3[0], quartale=[2, 3], ct=1)]) == [], 'dieselbe Uhrzeit in anderen Quartalen ist keine Ueberschneidung')
        for b_ in ({KW_FEST: None}, {KW_FEST: 0.32}, {KW_FEST: '32'}, {'quelle': 'sensor.x'}, {KW_AUFSCHLAG: 3}):
            ck(pruefe_form('preis.tibber', dict(ff, **b_), E_) != [], 'fester Preis falsch %r' % (b_,))
        D_ = _dt.date
        ck([tuple(einspeise_vorschlag(10, *x).values()) for x in ((D_(2024, 5, 1), D_(2025, 1, 1), D_(2026, 12, 23)), (D_(2025, 2, 25), None, D_(2026, 12, 23)), (D_(2025, 6, 1), D_(2026, 3, 1), D_(2026, 12, 23)),
            (D_(2025, 6, 1), D_(2026, 3, 1), D_(2027, 1, 1)), (D_(2027, 1, 1), None, D_(2027, 2, 1)))] == [(None, None, 0), (60, 6.0, 0), (60, 6.0, 0), (60, 6.0, 1), (50, 5.0, 0)], 'Vorschlag Einspeisung je Jahrgang')
        ck(modul3(6.52, 10.12, 0.65, '16:45 - 20:15', '23:45 bis 4:45', [1, 4]) == ([dict(Z3[0]), dict(Z3[1], bis='04:45')], []), 'modul3 wie im Preisblatt')
        ck(fenster_text('6-8 Uhr; 17.30\u201319 und 23 Uhr bis 24:00') == [('06:00', '08:00'), ('17:30', '19:00'), ('23:00', '24:00')] and fenster_text('') == [], 'Schreibweisen der Fenster')
        ck([len(modul3(*x)[1]) for x in ((6, 13, 2, '16-20', '1-5'), (6, 9, 3, '16-20', '1-5'), (6, 9, 2, '16-17', '1-5'), (6, 9, 2, '16-20', '1-5', [1]), (6, 9, 2, '16-20', '1-5'))] == [1, 1, 1, 1, 0], 'weiche Hinweise')
        for x_ in ((6, 5, 2, '16-20', ''), (6, 9, 7, '16-20', ''), (6, 9, 2, '', ''), (6, 9, 2, '16-20', '19-21'), (6, 9, 2, '16:50-20', ''), (6, 9, 2, 'abends', ''), (6, None, 2, '16-20', ''), (0, 9, 0, '16-20', '')):
            try:
                modul3(*x_)
                ck(False, 'modul3 nimmt %r' % (x_,))
            except ValueError as e_:
                ck(len(str(e_)) > 20, 'modul3 sagt, was falsch ist')
        ck(pruefe_form('preis.tibber', {k: v for k, v in ff.items() if k != KW_ZONEN}, E_) != [], 'fester Preis ohne Fenster gehoert in den Kennwert')
    finally:
        _UM = alt
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
