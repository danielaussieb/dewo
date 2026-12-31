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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/wp_regel_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('_selbsttest', '_mutanten', 'MUTANTEN'):
        raise AttributeError(name)
    import os
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'wp_regel', name)


def main(argv):
    if '--selbsttest' in argv:
        n, f = __getattr__('_selbsttest')(sys.modules[__name__])
        print('WP_REGEL_V1 SELBSTTEST: %d ok / %d FEHL' % (n, f))
        return 1 if f else 0
    if '--mutanten' in argv:
        return 1 if __getattr__('_mutanten')() else 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
