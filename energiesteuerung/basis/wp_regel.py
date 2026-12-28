# -*- coding: ascii -*-
"""wp_regel.py -- WP_REGEL_V1 (13.12.2026, Bau 1b Strang R, WP_GERAET par. 2): die Urteile der drei GUI-Vorlagen
"WP Startbedingung erfuellt", "WP Stop Bedingung erfuellt", "WP Stop Freigabe" als reine Formel.

Rein: kein HA, keine Uhr, kein Netz (Python >= 3.11). Der Code kennt nur die Schluessel aus geraet.ziel.e / .w, nie die Entity.

    W = {eid: {'state': str, 'attributes': dict, 'last_changed': iso|epoch, 'last_updated': iso|epoch}}   fehlende eid = Entity fehlt
    start_bedingung(e, w, W, t, vorher_an) -> (bool, {teil: wert})
    stop_bedingung(e, w, W, t)             -> (bool, {teil: wert})
    stop_freigabe(e, w, W, t, stop_an)     -> (bool, {teil: wert})
    loese_w(ziel_w, W)                     -> {schluessel: Zahl oder None}   (die Verweise wie `states(x) | float(none)`)

Semantik genau wie Jinja in HA Core 2026.12.0 (gemessen im echten Renderer, ein/claude/gleich_wp.py):
  states() einer fehlenden Entity = 'unknown'; `| float(x)` = Python float() mit Rueckfall bei ValueError/TypeError/OverflowError
  ('12,5' -> x, 'nan'/'inf'/'1_000'/' 12 ' -> float); as_timestamp(v, x) = HA dt_util.parse_datetime (ciso8601, sonst die Regex
  von HA) -> timestamp(), sonst x; eine Zeit ohne Zone gilt in der Zone des HA-Prozesses (HAOS: Europe/Berlin);
  `[..] | sum` = CPython >= 3.12 sum(..., 0) (Neumaier-Ausgleich -- Python 3.11 summiert anders, darum hier ausgeschrieben);
  `[a, b] | min` = Jinja min (das erste kleinste). Die Teile im Rueckgabe-Dict heissen wie die Variablen der Vorlage.
Aufruf: python3.11 -B basis/wp_regel.py --selbsttest | --mutanten
"""
import datetime as _dt
import math
import re
import sys
from zoneinfo import ZoneInfo

FASSUNG = 'WP_REGEL_V1'
ZONE = ZoneInfo('Europe/Berlin')          # Zone des HA-Prozesses (naive Zeiten in as_timestamp)
UTC = _dt.timezone.utc
EPOCH = _dt.datetime(1970, 1, 1, tzinfo=UTC)

# --- Vorgaben der Vorlagen (das x in `| float(x)` der Helfer; Typ wie im Text: int bleibt int) -------------------------------------
VORGABE = {'start_netz_hart': 1800, 'start_deadband': 400, 'kap': None, 'urlaub_auslauf_h': 6, 'puffer_ziel_temp': 50,
           'stop_netzbezug': 100, 'mindestlauf_min': 45}

# --- Konstanten der Vorlagen (mit Namen, Wert wie im Text) -------------------------------------------------------------------------
PLAN_FRISCH_MIN = 30          # _va <= 30
PLAN_ALT_LEER = 9999          # _va, wenn der Verteiler fehlt
KEIN_LIMIT = 9999             # limit ohne Plan-Schwelle
AKKU_START_KWH = 2.0          # _akku_ok
FENSTER_S = 31 * 86400        # Holz aus bis / Urlaub bis: hoechstens 31 Tage voraus
URLAUB_AB_LEER = 9999999999   # float(9999999999)
PUFFER_AB_C = 1.0             # NULL_AUSSETZER_V1 (28.12.2026): Wasser im Puffer hat nie 0 Grad, so meldet sich ein ausgefallener Fuehler -- wie unlesbar, kein Start
ZIEL_OHNE_PLAN_K = 20         # Startschranke ohne frischen Plan: Ziel - 20 K
FLOOR_LEER = 100              # batterie_floor_wp unlesbar -> 100
ENTLADE_MIN_W = 50            # entlad > 50, entlad - _gw > 50, stop_plan
GERAETESPITZE_PUNKTE = 5      # soc < res - 5
GERAETESPITZE_MAX_W = 3500    # [_gw, 3500] | min
AKKU_NETZ_W = -100            # stop_akku: (netz - ohm) > -100
SATT_RL_MIN_C = 55.0          # satt_ruecklauf_c gilt nur 55..62
SATT_RL_MAX_C = 62.0
RL_LEER = 99                  # Ruecklauf unlesbar -> 99 (satt)
UNTEN_LEER = 99               # ISG unten unlesbar -> 99 (satt)
SATT_ZIEL_K = 3.0             # Ruecklauf >= Ziel - 3 K
ISG_SATT_C = 51.5             # ISG unten >= 51,5 C
FLANKE_S = 120                # Verdichter aus mind. 120 s nach SG4 an
PEGEL_S = 1200                # Pegel-Rueckfall: beide >= 1200 s unveraendert
NETZ_FRISCH_S = 300           # Netzzaehler aelter als 300 s -> blind
RUNTIME_LEER = 999            # Freigabe: kein last_changed -> 999 min
UNLESBAR = ['unavailable', 'unknown']
PLAN_WORTE = ['an', 'aus']


# ======================================================================================================================================
# HA-Bausteine
def zahl(x, vorgabe=None):
    """HA `x | float(vorgabe)` (TypeCastExtension.forgiving_float)."""
    try:
        return float(x)
    except (ValueError, TypeError, OverflowError):
        return vorgabe


def _string(x):
    """Jinja `| string` (markupsafe.soft_str)."""
    return x if isinstance(x, str) else str(x)


def _zustand(W, eid):
    if not eid or not isinstance(eid, str):
        return None
    return W.get(eid)


def states(W, eid):
    s = _zustand(W, eid)
    if s is None:
        return 'unknown'
    return s.get('state')


def is_state(W, eid, wert):
    s = _zustand(W, eid)
    return s is not None and s.get('state') == wert


def _attr(s):
    a = s.get('attributes') if s is not None else None
    return a if isinstance(a, dict) else {}


def state_attr(W, eid, name):
    s = _zustand(W, eid)
    if s is None:
        return None
    return _attr(s).get(name)


def jinja_sum(werte):
    """`werte | sum` = CPython >= 3.12 sum(werte, 0) fuer int/float: Ganzzahlen ganzzahlig bis zum ersten float, danach Neumaier."""
    werte = list(werte)
    i = 0
    k = 0
    while k < len(werte) and isinstance(werte[k], int):
        i += werte[k]
        k += 1
    if k == len(werte):
        return i
    f = i + werte[k]
    k += 1
    c = 0.0
    for x in werte[k:]:
        if isinstance(x, float):
            t = f + x
            if abs(f) >= abs(x):
                c += (f - t) + x
            else:
                c += (x - t) + f
            f = t
        else:
            f += float(x)
    if c and math.isfinite(c):
        f += c
    return f


def jinja_min(werte):
    """`werte | min` (Jinja do_min ohne attribute: das erste kleinste; Texte ohne Gross/klein -- hier nur Zahlen)."""
    werte = list(werte)
    m = werte[0]
    for x in werte[1:]:
        if x < m:
            m = x
    return m


# --- Zeit: HA dt_util.parse_datetime = ciso8601, sonst die Regex von HA --------------------------------------------------------------
_C_ZEIT_EXT = r'(?:[Tt ](?P<h>[0-9]{2})(?::(?P<m>[0-9]{2})(?::(?P<s>[0-9]{2})(?:[.,](?P<f>[0-9]+))?)?)?(?P<tz>[Zz]|[+-][0-9]{2}(?::?[0-9]{2})?)?)?'
_C_ZEIT_BAS = r'(?:[Tt ](?P<h>[0-9]{2})(?:(?P<m>[0-9]{2})(?:(?P<s>[0-9]{2})(?:[.,](?P<f>[0-9]+))?)?)?(?P<tz>[Zz]|[+-][0-9]{2}(?::?[0-9]{2})?)?)?'
_C_EXT = re.compile(r'(?P<Y>[0-9]{4})-(?:(?P<M>[0-9]{2})(?:-(?P<D>[0-9]{2}))?|W(?P<W>[0-9]{2})(?:-(?P<WD>[0-9]))?|(?P<O>[0-9]{3}))' + _C_ZEIT_EXT)
_C_BAS = re.compile(r'(?P<Y>[0-9]{4})(?:(?P<M>[0-9]{2})(?P<D>[0-9]{2})|W(?P<W>[0-9]{2})(?P<WD>[0-9])?|(?P<O>[0-9]{3}))' + _C_ZEIT_BAS)
_HA_RE = re.compile(   # homeassistant/util/dt.py DATETIME_RE, woertlich
    r"(?P<year>\d{4})-(?P<month>\d{1,2})-(?P<day>\d{1,2})"
    r"[T ](?P<hour>\d{1,2}):(?P<minute>\d{1,2})"
    r"(?::(?P<second>\d{1,2})(?:\.(?P<microsecond>\d{1,6})\d{0,6})?)?"
    r"(?P<tzinfo>Z|[+-]\d{2}(?::?\d{2}(?::?\d{2})?)?)?$"
)


def _ciso(s):
    """ciso8601.parse_datetime (2.x) nachgebaut; Fehler -> ValueError."""
    m = _C_EXT.fullmatch(s) or _C_BAS.fullmatch(s)
    if m is None:
        raise ValueError('ciso')
    g = m.groupdict()
    y = int(g['Y'])
    if g['W'] is not None:
        d = _dt.date.fromisocalendar(y, int(g['W']), int(g['WD']) if g['WD'] is not None else 1)
    elif g['O'] is not None:
        o = int(g['O'])
        n = 366 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 365
        if not 1 <= o <= n:
            raise ValueError('ordinal')
        d = _dt.date(y, 1, 1) + _dt.timedelta(days=o - 1)
    else:
        d = _dt.date(y, int(g['M']), int(g['D']) if g['D'] is not None else 1)
    h = int(g['h']) if g['h'] is not None else 0
    mi = int(g['m']) if g['m'] is not None else 0
    se = int(g['s']) if g['s'] is not None else 0
    us = int(g['f'][:6].ljust(6, '0')) if g['f'] is not None else 0
    tz = None
    if g['tz'] is not None:
        z = g['tz']
        if z in ('Z', 'z'):
            tz = UTC
        else:
            zz = z[1:].replace(':', '')
            th, tm = int(zz[:2]), int(zz[2:4] or 0)
            if tm > 59:
                raise ValueError('tzminute')
            off = _dt.timedelta(hours=th, minutes=tm)
            tz = _dt.timezone(-off if z[0] == '-' else off)
    tag = 0
    if h == 24:
        if mi or se or us:
            raise ValueError('hour 24')
        h, tag = 0, 1
    r = _dt.datetime(d.year, d.month, d.day, h, mi, se, us, tzinfo=tz)
    return r + _dt.timedelta(days=tag) if tag else r


def parse_datetime(s):
    """homeassistant.util.dt.parse_datetime(str): datetime, None (nicht erkannt) oder ValueError (erkannt, ungueltig)."""
    try:
        return _ciso(s)
    except (ValueError, IndexError):
        pass
    m = _HA_RE.match(s)
    if not m:
        return None
    kws = m.groupdict()
    if kws['microsecond']:
        kws['microsecond'] = kws['microsecond'].ljust(6, '0')
    tzs = kws.pop('tzinfo')
    tz = None
    if tzs == 'Z':
        tz = UTC
    elif tzs is not None:
        od = tzs[1:].replace(':', '')
        off = _dt.timedelta(hours=int(od[:2]), minutes=int(od[2:4] or 0), seconds=int(od[4:] or 0))
        if tzs[0] == '-':
            off = -off
        tz = _dt.timezone(off)
    kws = {k: int(v) for k, v in kws.items() if v is not None}
    kws['tzinfo'] = tz
    return _dt.datetime(**kws)


def _ts(d):
    """datetime.timestamp() wie im HA-Prozess: mit Zone exakt; ohne Zone die lokale Zeit (ZONE), Sekunden ganz + us / 1e6 wie CPython."""
    if d.tzinfo is None or d.utcoffset() is None:
        a = d.replace(microsecond=0, tzinfo=ZONE)
        return ((a - EPOCH) // _dt.timedelta(seconds=1)) + d.microsecond / 1e6
    return d.timestamp()


def as_timestamp(v, vorgabe):
    """HA `as_timestamp(v, vorgabe)`."""
    try:
        d = v if isinstance(v, _dt.datetime) else parse_datetime(str(v))
        if d is None:
            raise ValueError('not a valid date/time.')
        return _ts(d)
    except (ValueError, TypeError):
        return vorgabe


def _w_zeit(v):
    """last_changed/last_updated aus W (HA: immer ein datetime): ISO-Text, Epoche oder datetime -> datetime; unlesbar -> None."""
    try:
        if isinstance(v, _dt.datetime):
            return v
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return _dt.datetime.fromtimestamp(v, UTC)
        if isinstance(v, str):
            return parse_datetime(v)
    except (ValueError, OverflowError, OSError):
        return None
    return None


def _w_ts(v):
    """`as_timestamp(<state>.last_changed, 0)` fuer eine Zeit aus W."""
    d = _w_zeit(v)
    return 0 if d is None else _ts(d)


def _aware(d):
    return d.replace(tzinfo=ZONE) if (d.tzinfo is None or d.utcoffset() is None) else d


def _jetzt_aus(t):
    """now() in HA hat Mikrosekunden: t auf die Mikrosekunde wie ein datetime."""
    d = _dt.datetime.fromtimestamp(t, UTC)
    return d, d.timestamp()


def _wv(w, k):
    """Helfer-Zahl: aufgeloester Verweis; None (unlesbar) -> Vorgabe der Vorlage."""
    v = (w or {}).get(k)
    if v is None:
        return VORGABE[k]
    return zahl(v, VORGABE[k])


def loese_w(ziel_w, W):
    """Die Verweise aus geraet.ziel.w aufloesen wie `states(entity) | float(none)`: Zahl oder None (unlesbar, Entity fehlt)."""
    out = {}
    for k, d in (ziel_w or {}).items():
        if isinstance(d, dict):
            out[k] = zahl(states(W, d.get('entity')), None) if d.get('entity') else zahl(d.get('vorgabe'), None)
        elif isinstance(d, (int, float)) and not isinstance(d, bool):
            out[k] = float(d)
        else:
            out[k] = None
    return out


# ======================================================================================================================================
# Plan (sensor.verteiler) und die zwei Schluessel fuer Netz -- in Start und Stopp woertlich gleich
def _plan(e, W, jetzt):
    v = _zustand(W, e.get('verteiler'))
    va = _attr(v)
    _va = ((jetzt - as_timestamp(va.get('stand'), 0)) / 60) if v is not None else PLAN_ALT_LEER
    _vf = v is not None and _va <= PLAN_FRISCH_MIN and _string(va.get('status')).startswith('OK') and va.get('wp_freigabe') in PLAN_WORTE
    _nab = as_timestamp(va.get('wp_freigabe_naechste_ab'), 0) if _vf else 0
    _nx = _vf and _nab > 0 and jetzt >= _nab and va.get('wp_freigabe_naechste') in PLAN_WORTE
    return va, _va, _vf, _nab, _nx


def _soc(e, W):
    """AKKU_BLIND_V1 (Paket 46): der Ladestand in 0..100 %, sonst None -- wie der Verteiler ihn liest (255 % ist keiner)"""
    x = zahl(states(W, e.get('soc')), None)
    return x if x is not None and 0.0 <= x <= 100.0 else None


def _akku_blind(e, W, va, _vf):
    """AKKU_BLIND_V1: der Ladestand dieses Akkus fehlt, und der frische Plan weiss es und rechnet ohne ihn (nur ein anderer Akku blind: die Regel wie immer)"""
    return bool(_vf and va.get('akku_blind')) and _soc(e, W) is None


def _netz_unlesbar(e, W, jetzt):
    _nz = _zustand(W, e.get('netz_w'))
    return (_nz is None or (jetzt - _w_ts(_nz.get('last_updated') or _nz.get('last_changed'))) > NETZ_FRISCH_S) or states(W, e.get('netz_w')) in UNLESBAR


def _netz(e, w, W, jetzt, va, _vf, _nx):
    _hab = zahl(state_attr(W, e.get('holz_aus_bis'), 'timestamp'), 0)
    _uab = zahl(state_attr(W, e.get('urlaub_bis'), 'timestamp'), 0)
    _uba = zahl(state_attr(W, e.get('urlaub_ab'), 'timestamp'), URLAUB_AB_LEER)
    _jetzt = jetzt
    _netz_ok = _vf and ((_hab > _jetzt and _hab <= _jetzt + FENSTER_S)
                        or (_uab > _jetzt and _uab <= _jetzt + FENSTER_S and _uba < _uab
                            and _jetzt >= _uba - _wv(w, 'urlaub_auslauf_h') * 3600)) \
        and (va.get('wp_freigabe_netz_naechste') if _nx else va.get('wp_freigabe_netz')) == 'ja'
    return _hab, _uab, _uba, _jetzt, _netz_ok


# ======================================================================================================================================
def start_bedingung(e, w, W, t, vorher_an):
    """Vorlage "WP Startbedingung erfuellt"; vorher_an = is_state(this.entity_id, 'on')."""
    e = e or {}
    _, jetzt = _jetzt_aus(t)
    aktiv = is_state(W, e.get('aktiv'), 'on')
    block = is_state(W, e.get('sommer_block'), 'on')
    export = -(zahl(states(W, e.get('netz_w')), 0))
    hart = _wv(w, 'start_netz_hart')
    glatt = zahl(states(W, e.get('ueber_glatt')), None)
    ohm = zahl(states(W, e.get('ohm')), 0)
    ueber = (glatt if glatt is not None else zahl(states(W, e.get('ueber')), 0)) + ohm
    va, _va, _vf, _nab, _nx = _plan(e, W, jetzt)
    _fr = va.get('wp_freigabe_naechste') if _nx else (va.get('wp_freigabe') if _vf else None)
    _vs = zahl(va.get('wp_schwelle_naechste_w' if _nx else 'wp_schwelle_w'), None) if _vf else None
    limit = _vs if _vs is not None else KEIN_LIMIT
    deadband = _wv(w, 'start_deadband')
    laeuft = is_state(W, e.get('kontakt'), 'on') or bool(vorher_an)
    eff_limit = (limit - deadband) if laeuft else limit
    _s = _soc(e, W); soc = 0 if _s is None else _s   # 0.0 bleibt 0.0, wie in der Vorlage
    res = zahl(states(W, e.get('floor')), FLOOR_LEER)
    _kap = _wv(w, 'kap')
    _akku_ok = _kap is not None and _s is not None and (soc - res) * _kap / 100 >= AKKU_START_KWH   # ohne Ladestand traegt kein Akku den Start
    _hab, _uab, _uba, _jetzt, _netz_ok = _netz(e, w, W, jetzt, va, _vf, _nx)
    standard = (_fr == 'an') and (ueber > eff_limit or _akku_ok or _netz_ok)
    _isg = zahl(states(W, e.get('isg_unten')), None)
    _schr = zahl(va.get('schranke_c'), None) if _vf else None
    _isg_ok = _isg is not None and _isg >= PUFFER_AB_C and _isg <= (_schr if _schr is not None else _wv(w, 'puffer_ziel_temp') - ZIEL_OHNE_PLAN_K)
    _halt = is_state(W, e.get('angehalten'), 'on')
    erg = aktiv and not block and _isg_ok and not _halt and (standard if _vf else export > hart)
    if _akku_blind(e, W, va, _vf) and _netz_unlesbar(e, W, jetzt): erg = False   # AKKU_BLIND_V1: sonst startete sie nach Plan und stop_bedingung hielte sie gleich wieder an (Takten)
    teile = {'aktiv': aktiv, 'block': block, 'export': export, 'hart': hart, 'glatt': glatt, 'ohm': ohm, 'ueber': ueber, '_va': _va,
             '_vf': _vf, '_nab': _nab, '_nx': _nx, '_fr': _fr, '_vs': _vs, 'limit': limit, 'deadband': deadband, 'laeuft': laeuft,
             'eff_limit': eff_limit, 'soc': soc, 'res': res, '_kap': _kap, '_akku_ok': _akku_ok, '_hab': _hab, '_uab': _uab,
             '_uba': _uba, '_jetzt': _jetzt, '_netz_ok': _netz_ok, 'standard': standard, '_isg': _isg, '_schr': _schr,
             '_isg_ok': _isg_ok, '_halt': _halt}
    return bool(erg), teile


def stop_bedingung(e, w, W, t):
    """Vorlage "WP Stop Bedingung erfuellt"."""
    e = e or {}
    _, jetzt = _jetzt_aus(t)
    netz = zahl(states(W, e.get('netz_w')), 0)
    lad = zahl(states(W, e.get('lade_w')), 0)
    entlad = zahl(states(W, e.get('entlade_w')), 0)
    soc = _soc(e, W); soc = 0 if soc is None else soc   # 0.0 bleibt 0.0, wie in der Vorlage
    res = zahl(states(W, e.get('floor')), FLOOR_LEER)
    ohm = zahl(states(W, e.get('ohm')), 0)
    bezug_echt = netz - lad - ohm
    stop_netz = bezug_echt > _wv(w, 'stop_netzbezug')
    gl = e.get('geraete_w') or []
    gl = [gl] if isinstance(gl, str) else list(gl)
    _gw = jinja_sum([zahl(states(W, x), 0) for x in gl])
    _gw = jinja_min([_gw, GERAETESPITZE_MAX_W])
    stop_soc = soc < res and entlad > ENTLADE_MIN_W and (entlad - _gw > ENTLADE_MIN_W or soc < res - GERAETESPITZE_PUNKTE)
    va, _va, _vf, _nab, _nx = _plan(e, W, jetzt)
    _plan_an = _vf and (va.get('wp_freigabe_naechste') if _nx else va.get('wp_freigabe')) == 'an'
    _hab, _uab, _uba, _jetzt, _netz_ok = _netz(e, w, W, jetzt, va, _vf, _nx)
    stop_netz = stop_netz and not _netz_ok
    stop_plan = entlad > ENTLADE_MIN_W and not _plan_an
    _sa = _vf and (va.get('wp_stopp_akku_naechste') if _nx else va.get('wp_stopp_akku')) == 'ja'
    stop_akku = _sa and (netz - ohm) > AKKU_NETZ_W
    sg4 = is_state(W, e.get('sg_zustand'), '4')
    _m = _zustand(W, e.get('modell'))
    _rls = zahl(_attr(_m).get('satt_ruecklauf_c'), None) if _m is not None else None
    _rls = _rls if (_rls is not None and SATT_RL_MIN_C <= _rls <= SATT_RL_MAX_C) else None
    rl = zahl(states(W, e.get('ruecklauf')), None)
    _sz = (rl if rl is not None else RL_LEER) >= zahl(states(W, e.get('isg_ziel')), 0) - SATT_ZIEL_K \
        or zahl(states(W, e.get('isg_unten')), UNTEN_LEER) >= ISG_SATT_C
    _vd = _zustand(W, e.get('verdichter'))
    _s4 = _zustand(W, e.get('kontakt'))
    satt = sg4 and _vd is not None and _s4 is not None and _vd.get('state') == 'off' and _s4.get('state') == 'on' \
        and (((_w_ts(_vd.get('last_changed')) - _w_ts(_s4.get('last_changed'))) >= FLANKE_S and _sz)
             or (jetzt - _w_ts(_vd.get('last_changed')) >= PEGEL_S and jetzt - _w_ts(_s4.get('last_changed')) >= PEGEL_S))
    stop_ziel = sg4 and ((_rls is not None and rl is not None and rl >= _rls) or satt)
    _ab = _akku_blind(e, W, va, _vf)
    blind = _netz_unlesbar(e, W, jetzt) or not _ab and (_soc(e, W) is None or any(states(W, e.get(k_)) in UNLESBAR for k_ in ('lade_w', 'entlade_w')))
    if _ab and _netz_ok: stop_soc = False   # AKKU_BLIND_V1: ein Lauf, dem der Plan Netzstrom erlaubt, endet nicht am unbekannten Ladestand
    _halt = is_state(W, e.get('angehalten'), 'on')
    erg = stop_netz or stop_soc or stop_plan or stop_akku or stop_ziel or blind or _halt
    teile = {'netz': netz, 'lad': lad, 'entlad': entlad, 'soc': soc, 'res': res, 'ohm': ohm, 'bezug_echt': bezug_echt,
             'stop_netz': stop_netz, '_gw': _gw, 'stop_soc': stop_soc, '_va': _va, '_vf': _vf, '_nab': _nab, '_nx': _nx,
             '_plan_an': _plan_an, '_hab': _hab, '_uab': _uab, '_uba': _uba, '_jetzt': _jetzt, '_netz_ok': _netz_ok,
             'stop_plan': stop_plan, '_sa': _sa, 'stop_akku': stop_akku, 'sg4': sg4, '_rls': _rls, 'rl': rl, '_sz': _sz,
             'satt': satt, 'stop_ziel': stop_ziel, 'blind': blind, '_halt': _halt}
    if _ab: teile['akku_blind'] = True   # AKKU_BLIND_V1 (Leser: treiber_geraet.py, Akku hart)
    return bool(erg), teile


def stop_freigabe(e, w, W, t, stop_an):
    """Vorlage "WP Stop Freigabe"; stop_an = die Vorlage "WP Stop Bedingung erfuellt" steht auf on (in HA ihr is_state)."""
    e = e or {}
    jdt, _ = _jetzt_aus(t)
    an = is_state(W, e.get('kontakt'), 'on')
    min_min = _wv(w, 'mindestlauf_min')
    s4 = _zustand(W, e.get('kontakt'))
    lc = _w_zeit(s4.get('last_changed')) if s4 is not None else None
    runtime = ((jdt - _aware(lc)).total_seconds() / 60) if lc else RUNTIME_LEER
    erg = an and bool(stop_an) and runtime >= min_min
    return bool(erg), {'an': an, 'min_min': min_min, 'runtime': runtime}


# ======================================================================================================================================
# Selbsttest (Faelle aus dem Text der Vorlagen hergeleitet, nicht aus dem Renderer)
def _selbsttest(M, laut=True):
    U = M._dt.timezone.utc
    T0 = M._dt.datetime(2026, 12, 13, 10, 7, 30, tzinfo=U)
    t = T0.timestamp()
    n_ok = [0]
    fehl = []

    def iso(sek):
        return (T0 + M._dt.timedelta(seconds=sek)).isoformat()

    def ok(b, text):
        if b:
            n_ok[0] += 1
        else:
            fehl.append(text)

    def chk(fn, text):
        try:
            ok(bool(fn()), text)
        except Exception as ex:   # noqa: BLE001
            fehl.append('%s: Ausnahme %r' % (text, ex))

    def _try(fn):
        try:
            return fn()
        except Exception:   # noqa: BLE001
            return None

    KEYS = ['aktiv', 'sommer_block', 'netz_w', 'ueber_glatt', 'ueber', 'ohm', 'verteiler', 'kontakt', 'soc', 'floor', 'holz_aus_bis',
            'urlaub_bis', 'urlaub_ab', 'isg_unten', 'isg_ziel', 'ruecklauf', 'sg_zustand', 'verdichter', 'angehalten', 'lade_w',
            'entlade_w', 'modell']
    E = {k: 'x.' + k for k in KEYS}
    E['geraete_w'] = ['x.g%d' % i for i in range(5)]

    def basis():
        Wb = {}

        def s(k, st, at=None, lc=-3600, lu=None):
            Wb[E[k]] = {'state': st, 'attributes': at or {}, 'last_changed': iso(lc), 'last_updated': iso(lu if lu is not None else lc)}
        s('aktiv', 'on'); s('sommer_block', 'off'); s('netz_w', '-500', lc=-10); s('ueber_glatt', '2500'); s('ueber', '0'); s('ohm', '0')
        s('verteiler', '3.0', {'stand': iso(-300), 'status': 'OK', 'wp_freigabe': 'an', 'wp_schwelle_w': 1900, 'schranke_c': 40,
                               'wp_freigabe_naechste': 'aus', 'wp_freigabe_naechste_ab': iso(300), 'wp_freigabe_netz': 'nein',
                               'wp_stopp_akku': 'nein'})
        s('kontakt', 'off'); s('soc', '50'); s('floor', '30'); s('isg_unten', '35'); s('isg_ziel', '60'); s('ruecklauf', '30')
        s('sg_zustand', '1'); s('verdichter', 'off', lc=-5400); s('angehalten', 'off'); s('lade_w', '0'); s('entlade_w', '0')
        s('modell', '1', {'satt_ruecklauf_c': 59.0})
        s('holz_aus_bis', '2026-01-01 00:00:00', {'timestamp': 0}); s('urlaub_bis', 'x', {'timestamp': 0})
        s('urlaub_ab', 'x', {'timestamp': 9999999999})
        for g in E['geraete_w']:
            Wb[g] = {'state': '0', 'attributes': {}, 'last_changed': iso(-60), 'last_updated': iso(-60)}
        return Wb

    WB = {'start_netz_hart': 1800.0, 'start_deadband': 400.0, 'kap': 5.0, 'urlaub_auslauf_h': 6.0, 'puffer_ziel_temp': 60.0,
          'stop_netzbezug': 100.0, 'mindestlauf_min': 45.0}

    def fall(fn, soll, text, aend=None, wa=None, e=None, **kw):
        Wx = basis()
        for eid, st in (aend or {}).items():
            k = E.get(eid, eid)
            if st is None:
                Wx.pop(k, None)
            elif isinstance(st, dict):
                Wx[k] = dict(Wx.get(k, {}), **st)
            else:
                Wx[k] = dict(Wx[k], state=st)
        wx = dict(WB, **(wa or {}))
        try:
            r, teile = fn(e if e is not None else E, wx, Wx, kw.pop('tt', t), **kw)
        except Exception as ex:   # noqa: BLE001
            fehl.append('%s: Ausnahme %r' % (text, ex))
            return None
        ok(r is soll, '%s: %r statt %r' % (text, r, soll))
        return teile

    def plan(**a):
        b = basis()[E['verteiler']]['attributes']
        b.update(a)
        for k in [k for k, v in a.items() if v is _WEG]:
            b.pop(k)
        return {'verteiler': {'attributes': b}}

    st = M.start_bedingung
    sp = M.stop_bedingung
    fg = M.stop_freigabe

    # --- Start ---
    tl = fall(st, True, 'S1 Basis: Plan an, Ueberschuss 2500 > 1900', vorher_an=False)
    ok(tl is not None and tl['_vf'] is True and tl['_nx'] is False and tl['limit'] == 1900.0 and tl['_fr'] == 'an', 'S1 Teile %r' % (tl,))
    fall(st, False, 'S2 Ueberschuss 1800 < 1900, Akku 1 kWh', {'ueber_glatt': '1800'}, vorher_an=False)
    fall(st, True, 'S3 Akku genau 2,0 kWh', {'ueber_glatt': '1800'}, {'kap': 10.0}, vorher_an=False)
    fall(st, False, 'S4 Akku 1,99 kWh', {'ueber_glatt': '1800', 'soc': '49.9'}, {'kap': 10.0}, vorher_an=False)
    fall(st, False, 'S5 kap unlesbar -> kein Akku', {'ueber_glatt': '1800'}, {'kap': None}, vorher_an=False)
    fall(st, True, 'S6 laeuft (Kontakt an): Grenze 1900 - 400', {'ueber_glatt': '1600', 'kontakt': 'on'}, vorher_an=False)
    fall(st, True, 'S7 laeuft (this an)', {'ueber_glatt': '1600'}, vorher_an=True)
    fall(st, False, 'S8 laeuft nicht', {'ueber_glatt': '1600'}, vorher_an=False)
    fall(st, True, 'S9 glatt unlesbar -> ueber', {'ueber_glatt': 'unavailable', 'ueber': '1950'}, vorher_an=False)
    fall(st, True, 'S10 beide unlesbar, Ohmpilot 2000', {'ueber_glatt': '12,5', 'ueber': 'abc', 'ohm': '2000'}, vorher_an=False)
    fall(st, False, 'S11 Plan 31 min alt, Export 500', plan(stand=iso(-1860)), vorher_an=False)
    fall(st, True, 'S12 Plan genau 30 min alt', plan(stand=iso(-1800)), vorher_an=False)
    fall(st, True, 'S13 ohne Plan, Export 1801', dict(plan(stand=iso(-1860)), netz_w='-1801'), vorher_an=False)
    fall(st, False, 'S14 ohne Plan, Export 1800 (strikt)', dict(plan(stand=iso(-1860)), netz_w='-1800'), vorher_an=False)
    fall(st, True, 'S15 ohne Plan, Helfer hart 1000', dict(plan(stand=iso(-1860)), netz_w='-1500'), {'start_netz_hart': 1000.0}, vorher_an=False)
    fall(st, False, 'S16 ohne Plan, Helfer unlesbar -> 1800', dict(plan(stand=iso(-1860)), netz_w='-1500'), {'start_netz_hart': None}, vorher_an=False)
    fall(st, False, 'S17 Status FEHLER', plan(status='FEHLER: x'), vorher_an=False)
    fall(st, False, 'S18 Status None', plan(status=None), vorher_an=False)
    fall(st, True, 'S19 Status OK-Praefix', plan(status='OK (3)'), vorher_an=False)
    fall(st, False, 'S20 wp_freigabe unbekannt', plan(wp_freigabe='x'), vorher_an=False)
    fall(st, False, 'S21 naechstes Viertel aus ab jetzt-1', plan(wp_freigabe_naechste_ab=iso(-1)), vorher_an=False)
    fall(st, False, 'S22 naechstes Viertel aus ab genau jetzt', plan(wp_freigabe_naechste_ab=iso(0)), vorher_an=False)
    fall(st, True, 'S23 naechstes Viertel unbekannt -> laufendes', plan(wp_freigabe_naechste_ab=iso(-1), wp_freigabe_naechste='x'), vorher_an=False)
    fall(st, True, 'S24 naechste_ab leer -> laufendes', plan(wp_freigabe_naechste_ab=''), vorher_an=False)
    fall(st, False, 'S25 naechstes an, Schwelle 3000', plan(wp_freigabe_naechste_ab=iso(-1), wp_freigabe_naechste='an',
                                                           wp_schwelle_naechste_w='3000'), vorher_an=False)
    fall(st, False, 'S26 Schwelle unlesbar -> 9999', plan(wp_schwelle_w='abc'), vorher_an=False)
    fall(st, True, 'S27 Holz aus bis +1 h, Netz ja', dict(plan(wp_freigabe_netz='ja'), ueber_glatt='0',
                                                         holz_aus_bis={'attributes': {'timestamp': t + 3600}}), vorher_an=False)
    fall(st, False, 'S28 Holz aus bis = jetzt', dict(plan(wp_freigabe_netz='ja'), ueber_glatt='0',
                                                    holz_aus_bis={'attributes': {'timestamp': t}}), vorher_an=False)
    fall(st, True, 'S29 Holz aus bis = jetzt + 31 d', dict(plan(wp_freigabe_netz='ja'), ueber_glatt='0',
                                                          holz_aus_bis={'attributes': {'timestamp': t + 31 * 86400}}), vorher_an=False)
    fall(st, False, 'S30 Holz aus bis = jetzt + 31 d + 1', dict(plan(wp_freigabe_netz='ja'), ueber_glatt='0',
                                                               holz_aus_bis={'attributes': {'timestamp': t + 31 * 86400 + 1}}), vorher_an=False)
    fall(st, False, 'S31 Holz aktiv, Netz nein', dict(plan(), ueber_glatt='0', holz_aus_bis={'attributes': {'timestamp': t + 3600}}), vorher_an=False)
    ur = {'urlaub_bis': {'attributes': {'timestamp': t + 86400}}}
    fall(st, True, 'S32 Urlaub, ab = jetzt + 6 h (Grenze)', dict(plan(wp_freigabe_netz='ja'), ueber_glatt='0', urlaub_ab={'attributes': {'timestamp': t + 6 * 3600}}, **ur), vorher_an=False)
    fall(st, False, 'S33 Urlaub, ab = jetzt + 6 h + 1', dict(plan(wp_freigabe_netz='ja'), ueber_glatt='0', urlaub_ab={'attributes': {'timestamp': t + 6 * 3600 + 1}}, **ur), vorher_an=False)
    fall(st, False, 'S34 Urlaub, ab = bis', dict(plan(wp_freigabe_netz='ja'), ueber_glatt='0', urlaub_ab={'attributes': {'timestamp': t + 3600}},
                                                   urlaub_bis={'attributes': {'timestamp': t + 3600}}), vorher_an=False)
    fall(st, True, 'S35 Urlaub, Auslauf 24 h', dict(plan(wp_freigabe_netz='ja'), ueber_glatt='0', urlaub_ab={'attributes': {'timestamp': t + 20 * 3600}}, **ur),
         {'urlaub_auslauf_h': 24.0}, vorher_an=False)
    fall(st, True, 'S36 Netz naechstes Viertel ja', dict(plan(wp_freigabe_netz='nein', wp_freigabe_netz_naechste='ja', wp_freigabe_naechste='an',
                                                             wp_freigabe_naechste_ab=iso(-60), wp_schwelle_naechste_w=5000), ueber_glatt='0',
                                                        holz_aus_bis={'attributes': {'timestamp': t + 3600}}), vorher_an=False)
    fall(st, False, 'S37 ISG 41 > Schranke 40', {'isg_unten': '41'}, vorher_an=False)
    fall(st, True, 'S38 ohne Schranke: Ziel 60 - 20 = 40', dict(plan(schranke_c=_WEG), isg_unten='40'), vorher_an=False)
    fall(st, False, 'S39 ISG unlesbar', {'isg_unten': 'unavailable'}, vorher_an=False)
    for x_, soll_ in (('0', False), ('0.0', False), ('0.9', False), ('-127', False), ('1.0', True)):   # NULL_AUSSETZER_V1
        fall(st, soll_, 'S39b ISG %s mit Plan' % x_, {'isg_unten': x_}, vorher_an=False)
        fall(st, soll_, 'S39c ISG %s ohne Plan, 2600 W Einspeisung' % x_, {'verteiler': None, 'netz_w': '-2600', 'isg_unten': x_}, vorher_an=False)
    fall(st, False, 'S40 Ziel unlesbar -> 50 - 20 = 30', dict(plan(schranke_c=None), isg_unten='35'), {'puffer_ziel_temp': None}, vorher_an=False)
    fall(st, False, 'S41 angehalten', {'angehalten': 'on'}, vorher_an=False)
    fall(st, True, 'S42 angehalten unavailable', {'angehalten': 'unavailable'}, vorher_an=False)
    fall(st, False, 'S43 aktiv aus', {'aktiv': 'off'}, vorher_an=False)
    fall(st, False, 'S44 Sommerblock', {'sommer_block': 'on'}, vorher_an=False)
    fall(st, False, 'S45 aktiv fehlt', {'aktiv': None}, vorher_an=False)
    fall(st, False, 'S46 Schluessel aktiv fehlt in e', e={k: v for k, v in E.items() if k != 'aktiv'}, vorher_an=False)
    tl = fall(st, False, 'S47 Verteiler fehlt', {'verteiler': None}, vorher_an=False)
    ok(tl is not None and tl['_va'] == 9999 and tl['_vf'] is False and tl['_fr'] is None, 'S47 Teile %r' % (tl,))
    fall(st, False, 'S48 Stand als Epoche -> 0 -> alt', plan(stand=t - 60), vorher_an=False)
    fall(st, True, 'S49 Stand ohne Zone = Berlin', plan(stand='2026-12-13 11:05:00'), vorher_an=False)
    fall(st, False, 'S50 Stand ohne Zone 1 h zu alt (UTC gelesen)', plan(stand='2026-12-13 10:05:00'), vorher_an=False)
    fall(st, True, 'S51 Stand t-Trenner klein', plan(stand='2026-12-13t10:05:00Z'), vorher_an=False)
    fall(st, True, 'S52 Stand Grundformat', plan(stand='20261213T100500Z'), vorher_an=False)
    fall(st, True, 'S53 Stand Regex-Rueckfall (Zeilenende)', plan(stand='2026-12-13T10:05:00+00:00\n'), vorher_an=False)
    fall(st, False, 'S54 wp_freigabe aus', plan(wp_freigabe='aus'), vorher_an=False)
    fall(st, True, 'S55 Zeiten als Epoche in W', {'kontakt': {'last_changed': t - 60, 'last_updated': t - 60}}, vorher_an=False)

    # AKKU_BLIND_V1: der Plan rechnet ohne den Hausakku, dessen Ladestand fehlt -- sie laeuft nach Plan, ohne zu takten
    B_ = plan(akku_blind='Der Ladestand des Hausakkus fehlt'); tot_ = {'soc': 'unavailable'}
    fall(st, True, 'B1 Start nach Plan ohne Ladestand', dict(B_, **tot_), vorher_an=False)
    fall(sp, False, 'B2 kein Stopp ohne Ladestand, wenn der Plan es weiss', dict(B_, **tot_))
    fall(sp, True, 'B3 ohne das Wort des Plans wie bisher: Stopp', dict(tot_))
    fall(sp, False, 'B4 auch ohne Akkuleistung kein Stopp', dict(B_, lade_w='unavailable', entlade_w='unavailable', **tot_))
    fall(st, False, 'B5 Netzzaehler tot: kein Start', dict(B_, netz_w='unavailable', **tot_), vorher_an=False)
    fall(st, False, 'B6 ohne Ladestand traegt kein Akku den Start (unsinnige Kapazitaet)', {'ueber_glatt': '0', 'soc': 'nan'}, {'kap': float('inf')}, vorher_an=False)
    fall(st, False, 'B7 ohne Ladestand traegt kein Akku den Start (unsinnige Untergrenze)', {'ueber_glatt': '0', 'soc': 'unavailable', 'floor': '-30'}, {'kap': 10.0}, vorher_an=False)
    fall(sp, True, 'B6 Netzzaehler tot: Stopp', dict(B_, netz_w='unavailable', **tot_))
    fall(sp, True, 'B7 der Akku entlaedt fuer sie: Stopp', dict(B_, entlade_w='1500', **tot_))
    fall(sp, False, 'B8 im Lauf mit erlaubtem Netzstrom kein Stopp am unbekannten Ladestand', dict(plan(akku_blind='x', wp_freigabe_netz='ja'), entlade_w='1500', netz_w='500', holz_aus_bis={'attributes': {'timestamp': t + 3600}}, **tot_))

    fall(st, False, 'B9 255 % ist kein Ladestand: kein Start auf Akkustrom', dict(B_, soc='255', ueber_glatt='0'), vorher_an=False)
    fall(sp, False, 'B10 255 %: der Plan weiss es, kein Stopp', dict(B_, soc='255'))
    tl = fall(sp, False, 'B11 nur ein anderer Akku ist blind: die Regel wie immer', dict(B_))
    ok(tl is not None and 'akku_blind' not in tl, 'B11 Teile')

    # --- Stopp ---
    tl = fall(sp, False, 'T1 Basis')
    ok(tl is not None and tl['_plan_an'] is True and tl['blind'] is False and tl['_gw'] == 0.0, 'T1 Teile %r' % (tl,))
    fall(sp, True, 'T2 Netzbezug 150 > 100', {'netz_w': '150'})
    fall(sp, False, 'T3 Bezug 150 - Laden 60 = 90', {'netz_w': '150', 'lade_w': '60'})
    fall(sp, False, 'T4 Bezug 150 - Ohm 50 = 100 (strikt)', {'netz_w': '150', 'ohm': '50'})
    fall(sp, True, 'T5 Bezug 101', {'netz_w': '101'})
    fall(sp, False, 'T6 Helfer stop_netzbezug 200', {'netz_w': '150'}, {'stop_netzbezug': 200.0})
    fall(sp, True, 'T7 Helfer unlesbar -> 100', {'netz_w': '150'}, {'stop_netzbezug': None})
    fall(sp, False, 'T8 Netz-Schluessel unterdrueckt stop_netz', dict(plan(wp_freigabe_netz='ja'), netz_w='500',
                                                                     holz_aus_bis={'attributes': {'timestamp': t + 3600}}))
    fall(sp, True, 'T9 SoC unter Floor, Entladung 400', {'soc': '29', 'entlade_w': '400'})
    fall(sp, False, 'T10 Geraet zieht 380 W', {'soc': '29', 'entlade_w': '400', 'x.g0': '380'})
    fall(sp, True, 'T11 Geraet, aber SoC < Floor - 5', {'soc': '24.9', 'entlade_w': '400', 'x.g0': '380'})
    fall(sp, False, 'T12 Geraet, SoC = Floor - 5', {'soc': '25', 'entlade_w': '400', 'x.g0': '380'})
    fall(sp, True, 'T13 Geraetespitze hoechstens 3500', {'soc': '29', 'entlade_w': '3600', 'x.g0': '2000', 'x.g1': '2000'})
    fall(sp, False, 'T14 Entladung 50 (strikt)', {'soc': '29', 'entlade_w': '50'})
    fall(sp, True, 'T15 Plan aus, Entladung 60', dict(plan(wp_freigabe='aus'), entlade_w='60'))
    fall(sp, False, 'T16 Plan an, Entladung 60', {'entlade_w': '60'})
    fall(sp, True, 'T17 kein frischer Plan, Entladung 60', dict(plan(stand=iso(-1860)), entlade_w='60'))
    fall(sp, True, 'T18 Akku vor WP, nichts ins Netz', dict(plan(wp_stopp_akku='ja'), netz_w='-99'))
    fall(sp, False, 'T19 Akku vor WP, -100 W ins Netz', dict(plan(wp_stopp_akku='ja'), netz_w='-100'))
    fall(sp, False, 'T20 Akku vor WP, Heizstab 150', dict(plan(wp_stopp_akku='ja'), netz_w='0', ohm='150'))
    fall(sp, True, 'T21 SG4, Ruecklauf 59,5 >= 59', {'sg_zustand': '4', 'ruecklauf': '59.5', 'verdichter': 'on'})
    fall(sp, False, 'T22 SG4, Ruecklauf 58,9', {'sg_zustand': '4', 'ruecklauf': '58.9', 'verdichter': 'on'})
    fall(sp, False, 'T23 satt_ruecklauf_c 54,9 ungueltig', {'sg_zustand': '4', 'ruecklauf': '59.5', 'verdichter': 'on',
                                                            'modell': {'attributes': {'satt_ruecklauf_c': 54.9}}})
    fall(sp, True, 'T24 satt_ruecklauf_c 55 gueltig', {'sg_zustand': '4', 'ruecklauf': '59.5', 'verdichter': 'on',
                                                       'modell': {'attributes': {'satt_ruecklauf_c': 55}}})
    fall(sp, True, 'T25 satt_ruecklauf_c 62,0 gueltig', {'sg_zustand': '4', 'ruecklauf': '62', 'verdichter': 'on',
                                                         'modell': {'attributes': {'satt_ruecklauf_c': '62.0'}}})
    fall(sp, False, 'T26 satt_ruecklauf_c 62,1 ungueltig', {'sg_zustand': '4', 'ruecklauf': '65', 'verdichter': 'on',
                                                            'modell': {'attributes': {'satt_ruecklauf_c': 62.1}}})
    fall(sp, False, 'T27 kein SG4', {'sg_zustand': '4.0', 'ruecklauf': '59.5', 'verdichter': 'on'})
    sat = {'sg_zustand': '4', 'kontakt': {'state': 'on', 'last_changed': iso(-1000)}, 'verdichter': {'state': 'off', 'last_changed': iso(-400)}}
    fall(sp, False, 'T28 Flanke, aber nicht am Ziel', dict(sat))
    fall(sp, True, 'T29 Flanke, ISG unten 52', dict(sat, isg_unten='52'))
    fall(sp, True, 'T30 Flanke, Ruecklauf 57 = Ziel - 3', dict(sat, ruecklauf='57'))
    fall(sp, True, 'T31 Flanke, Ruecklauf unlesbar -> 99', dict(sat, ruecklauf='abc'))
    fall(sp, False, 'T32 Flanke 119 s', dict(sat, isg_unten='52', verdichter={'state': 'off', 'last_changed': iso(-1000 + 119)}))
    fall(sp, True, 'T33 Flanke 120 s', dict(sat, isg_unten='52', verdichter={'state': 'off', 'last_changed': iso(-1000 + 120)}))
    fall(sp, True, 'T34 Pegel 1200/1300 s', dict(sat, kontakt={'state': 'on', 'last_changed': iso(-1300)}, verdichter={'state': 'off', 'last_changed': iso(-1200)}))
    fall(sp, False, 'T35 Pegel 1199 s', dict(sat, kontakt={'state': 'on', 'last_changed': iso(-1300)}, verdichter={'state': 'off', 'last_changed': iso(-1199)}))
    fall(sp, False, 'T36 Verdichter fehlt', dict(sat, isg_unten='52', verdichter=None))
    fall(sp, True, 'T37 Netzzaehler 301 s alt', {'netz_w': {'last_updated': iso(-301), 'last_changed': iso(-400)}})
    fall(sp, False, 'T38 Netzzaehler 300 s alt', {'netz_w': {'last_updated': iso(-300), 'last_changed': iso(-400)}})
    fall(sp, True, 'T39 Netzzaehler fehlt', {'netz_w': None})
    fall(sp, True, 'T40 Laden unknown', {'lade_w': 'unknown'})
    fall(sp, True, 'T41 Laden fehlt (states = unknown)', {'lade_w': None})
    fall(sp, True, 'T42 SoC unavailable', {'soc': 'unavailable'})
    fall(sp, False, 'T43 Entladen abc (nicht blind)', {'entlade_w': 'abc'})
    fall(sp, True, 'T44 angehalten', {'angehalten': 'on'})
    fall(sp, True, 'T45 Netzzaehler-Zeit als Epoche 301 s', {'netz_w': {'last_updated': t - 301, 'last_changed': t - 400}})

    # --- Freigabe ---
    fr = {'kontakt': {'state': 'on', 'last_changed': iso(-2700)}}
    tl = fall(fg, True, 'F1 Lauf 45 min, Stopp an', fr, stop_an=True)
    ok(tl is not None and tl['runtime'] == 45.0 and tl['an'] is True, 'F1 Teile %r' % (tl,))
    fall(fg, False, 'F2 Lauf 44:59', {'kontakt': {'state': 'on', 'last_changed': iso(-2699)}}, stop_an=True)
    fall(fg, False, 'F3 Lauf 45 min - 1 us', {'kontakt': {'state': 'on', 'last_changed': (T0 - M._dt.timedelta(seconds=2700) + M._dt.timedelta(microseconds=1)).isoformat()}}, stop_an=True)
    fall(fg, False, 'F4 Stopp aus', fr, stop_an=False)
    fall(fg, False, 'F5 Kontakt aus', {'kontakt': {'state': 'off', 'last_changed': iso(-9000)}}, stop_an=True)
    fall(fg, False, 'F6 Kontakt fehlt', {'kontakt': None}, stop_an=True)
    fall(fg, True, 'F7 Mindestlauf unlesbar -> 45', fr, {'mindestlauf_min': None}, stop_an=True)
    fall(fg, False, 'F8 Mindestlauf 60', fr, {'mindestlauf_min': 60.0}, stop_an=True)
    fall(fg, False, 'F9 Mindestlauf nan', fr, {'mindestlauf_min': float('nan')}, stop_an=True)
    fall(fg, True, 'F10 last_changed als Epoche', {'kontakt': {'state': 'on', 'last_changed': t - 2700}}, stop_an=True)
    fall(fg, True, 'F11 ohne last_changed -> 999', {'kontakt': {'state': 'on', 'last_changed': None}}, stop_an=True)

    # --- Bausteine ---
    nan = float('nan')
    chk(lambda: M.zahl('12,5', 7) == 7 and M.zahl(' 12 ', 0) == 12.0 and M.zahl('1_000', 0) == 1000.0 and M.zahl('1e3', 0) == 1000.0, 'zahl Texte')
    chk(lambda: math.isnan(M.zahl('nan', 0)) and M.zahl('-inf', 0) == -math.inf and M.zahl(None, 3) == 3 and M.zahl(True, 0) == 1.0, 'zahl nan/inf/None/bool')
    chk(lambda: M.zahl(10 ** 400, 5) == 5 and M.zahl([1], 4) == 4 and M.zahl('', None) is None, 'zahl Ueberlauf/Liste/leer')
    chk(lambda: M.as_timestamp('2026-12-13T10:07:30Z', 0) == t and M.as_timestamp('2026-12-13T11:07:30+01:00', 0) == t, 'as_timestamp Zone')
    chk(lambda: M.as_timestamp('2026-12-13 11:07:30', 0) == t and M.as_timestamp('2026-06-13 12:07:30', 0) == t - 183 * 86400, 'as_timestamp ohne Zone (Berlin, Sommerzeit)')
    chk(lambda: M.as_timestamp('2026-W50-7T10:07:30Z', 0) == t and M.as_timestamp('2026-347T10:07:30Z', 0) == t and M.as_timestamp('2026347T100730Z', 0) == t, 'as_timestamp Woche/Ordinal')
    chk(lambda: M.as_timestamp('2026-12-12T24:00Z', 0) == t - 36450 and M.as_timestamp('2026-12-13T10:07:30,5Z', 0) == t + 0.5, 'as_timestamp 24:00 / Komma')
    chk(lambda: M.as_timestamp('2026-2-3T1:2:3Z', 0) == M._dt.datetime(2026, 2, 3, 1, 2, 3, tzinfo=U).timestamp(), 'as_timestamp Regex einstellig')
    chk(lambda: M.as_timestamp('2026-12-13T10:07:30+01:00:30', 0) == t - 3630, 'as_timestamp Regex Sekunden-Offset')
    chk(lambda: M.as_timestamp('abc', 0) == 0 and M.as_timestamp(None, 0) == 0 and M.as_timestamp(1765620450, 0) == 0 and M.as_timestamp('2026', 0) == 0, 'as_timestamp unlesbar')
    chk(lambda: M.as_timestamp('2026-02-30T00:00Z', -1) == -1 and M.as_timestamp('2026-12-13T10:07:60Z', -1) == -1 and M.as_timestamp('2026-12-13T24:00:01Z', -1) == -1, 'as_timestamp ungueltig')
    chk(lambda: M.as_timestamp('2026-12-13T10:07:30+01:60', -1) == t - 7200 and M.as_timestamp('2026-12-13T1007', -1) == -1 and M.as_timestamp('20261213T10:07', -1) == -1, 'as_timestamp Mischformen')
    chk(lambda: M.jinja_sum([1e16, 1.0, -1e16, 0.0, 0.0]) == 1.0, 'sum Neumaier')
    chk(lambda: type(M.jinja_sum([0, 0, 0, 0, 0])) is int and M.jinja_sum([0, 1.5, 0, 0.25, 0]) == 1.75, 'sum int/float')
    chk(lambda: M.jinja_sum([math.inf, 1.0, 0, 0, 0]) == math.inf and math.isnan(M.jinja_sum([math.inf, -math.inf, 0.0])), 'sum inf')
    chk(lambda: math.isnan(M.jinja_min([nan, 3500])) and M.jinja_min([5000.0, 3500]) == 3500 and M.jinja_min([3500.0, 3500]) == 3500.0, 'min')
    chk(lambda: M.loese_w({'a': {'entity': 'x.h', 'vorgabe': 1}, 'b': {'entity': 'x.fehlt'}, 'c': {'entity': 'x.n'}},
                 {'x.h': {'state': '12.5'}, 'x.n': {'state': 'nan'}})['a'] == 12.5, 'loese_w Zahl')
    lw = _try(lambda: M.loese_w({'b': {'entity': 'x.fehlt'}, 'c': {'entity': 'x.n'}, 'd': {'entity': 'x.k'}}, {'x.n': {'state': 'nan'}, 'x.k': {'state': '12,5'}}))
    chk(lambda: lw is not None and lw['b'] is None and math.isnan(lw['c']) and lw['d'] is None, 'loese_w fehlt/nan/Komma %r' % (lw,))
    chk(lambda: M.states({}, 'x.a') == 'unknown' and M.states({}, None) == 'unknown' and M.is_state({}, 'x.a', 'unknown') is False, 'states fehlend')
    chk(lambda: M._string(None) == 'None' and M._string(5) == '5', 'string')

    for f in fehl:
        if laut:
            print('FEHL ' + f)
    return n_ok[0], len(fehl)


_WEG = object()

MUTANTEN = [
    ('_isg >= PUFFER_AB_C and ', ''),
    ("va.get('akku_blind')) and _soc(e, W) is None", "va.get('akku_blind'))"),
    ("0.0 <= x <= 100.0 else None", "x == x else None"),
    ("_kap is not None and _s is not None and", "_kap is not None and"),
    ("return bool(_vf and va.get('akku_blind')) and", "return False and"),
    ("    if _akku_blind(e, W, va, _vf) and _netz_unlesbar(e, W, jetzt): erg = False", "    if False: erg = False"),
    ("    if _ab and _netz_ok: stop_soc = False", "    if False: stop_soc = False"),
    ("_va <= PLAN_FRISCH_MIN", "_va < PLAN_FRISCH_MIN"),
    ("(standard if _vf else export > hart)", "(standard if _vf else export >= hart)"),
    ("* _kap / 100 >= AKKU_START_KWH", "* _kap / 100 > AKKU_START_KWH"),
    ("_nab > 0 and jetzt >= _nab", "_nab > 0 and jetzt > _nab"),
    ("(netz - ohm) > AKKU_NETZ_W", "(netz - ohm) >= AKKU_NETZ_W"),
    ("_w_ts(_s4.get('last_changed'))) >= FLANKE_S", "_w_ts(_s4.get('last_changed'))) > FLANKE_S"),
    ("_nz.get('last_changed'))) > NETZ_FRISCH_S", "_nz.get('last_changed'))) >= NETZ_FRISCH_S"),
    ("soc < res - GERAETESPITZE_PUNKTE", "soc <= res - GERAETESPITZE_PUNKTE"),
    ("        return 'unknown'", "        return ''"),
    ("                c += (f - t) + x", "                c += 0.0"),
    ("(?:[Tt ](?P<h>[0-9]{2})(?::(?P<m>", "(?:[T ](?P<h>[0-9]{2})(?::(?P<m>"),
    ("_gw = jinja_min([_gw, GERAETESPITZE_MAX_W])", "_gw = _gw"),
    ("except (ValueError, TypeError, OverflowError):\n        return vorgabe", "except (ValueError, TypeError):\n        return vorgabe"),
    ("runtime >= min_min", "runtime > min_min"),
    ("and _uba < _uab", "and _uba <= _uab"),
    ("or bool(vorher_an)", "or False"),
    ("SATT_RL_MIN_C <= _rls <= SATT_RL_MAX_C", "SATT_RL_MIN_C < _rls <= SATT_RL_MAX_C"),
    ("_hab <= _jetzt + FENSTER_S", "_hab < _jetzt + FENSTER_S"),
    ("return ((a - EPOCH) // _dt.timedelta(seconds=1)) + d.microsecond / 1e6", "return (a.replace(tzinfo=UTC) - EPOCH) // _dt.timedelta(seconds=1) + d.microsecond / 1e6"),
    ("ISG_SATT_C = 51.5", "ISG_SATT_C = 52.5"),
]


def _mutanten():
    import types
    with open(__file__, encoding='ascii') as f:
        ganz = f.read()
    cut = ganz.index('\nMUTANTEN = [')
    src, rest = ganz[:cut], ganz[cut:]
    n_ok = n_fehl = 0
    for alt, neu in MUTANTEN:
        if src.count(alt) != 1:
            print('FEHL Mutant nicht eindeutig (%d): %r' % (src.count(alt), alt))
            n_fehl += 1
            continue
        m = types.ModuleType('wp_regel_mutant')
        m.__file__ = __file__
        exec(compile(src.replace(alt, neu) + rest, 'wp_regel_mutant', 'exec'), m.__dict__)
        _, f = _selbsttest(m, laut=False)
        if f > 0:
            n_ok += 1
        else:
            n_fehl += 1
            print('FEHL Mutant ueberlebt: %r -> %r' % (alt, neu))
    print('WP_REGEL_V1 MUTANTEN: %d ok / %d FEHL' % (n_ok, n_fehl))
    return n_fehl


def main(argv):
    if '--selbsttest' in argv:
        n, f = _selbsttest(sys.modules[__name__])
        print('WP_REGEL_V1 SELBSTTEST: %d ok / %d FEHL' % (n, f))
        return 1 if f else 0
    if '--mutanten' in argv:
        return 1 if _mutanten() else 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
