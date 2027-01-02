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
        ez = ((zustand or {}).get('attributes') or {}).get('ersatz')
        if isinstance(ez, str) and ez:   # ZWEITE_QUELLE_V1: der Preis kommt gerade aus der zweiten Quelle (basis/boersenpreis.py)
            a['ersatz'] = ez[:120]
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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/preis_quelle_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import os
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'preis_quelle', name)


if __name__ == '__main__':
    import sys
    sys.exit(__getattr__('selbsttest')() if '--selbsttest' in sys.argv else 2)
