# -*- coding: utf-8 -*-
"""Zeit: eine Zone, echte Zeit, Viertel, Alter. Gerechnet wird in echter Zeit (Epoche); die Ortszeit traegt den Versatz
ihres Augenblicks (REGELN_TECHNIK §11.97). jetzt() ist die Wanduhr der Maschine mit Versatz (LXC 107: Europe/Berlin)."""
import datetime as _dt

try:
    from zoneinfo import ZoneInfo
    ZONE = ZoneInfo('Europe/Berlin')
except Exception:          # ohne Zonendatenbank: Versatz der Maschine (der Aufrufer sieht es an zone_quelle)
    ZONE = None
ZONE_QUELLE = 'Europe/Berlin' if ZONE is not None else 'Maschine (zoneinfo fehlt)'


def jetzt():
    """zeitzonenbewusst, Versatz der Maschine (= datetime.now().astimezone())"""
    return _dt.datetime.now().astimezone()


def ort(t):
    """t in Europe/Berlin (ohne Zonendatenbank: Maschinenzone)"""
    return t.astimezone(ZONE) if ZONE is not None else t.astimezone()


def iso(t):
    return t.isoformat(timespec='seconds')


def parse_iso(s):
    """ISO-Text -> datetime ('Z' wird +00:00)"""
    return _dt.datetime.fromisoformat(str(s).strip().replace('Z', '+00:00'))


def viertel(t):
    """Beginn des laufenden Viertels (echte Zeit)"""
    return t - _dt.timedelta(minutes=t.minute % 15, seconds=t.second, microseconds=t.microsecond)


def alter_min(stand, bezug):
    """Minuten von stand (ISO-Text oder datetime) bis bezug; None, wenn stand unlesbar"""
    try:
        s = stand if isinstance(stand, _dt.datetime) else parse_iso(stand)
        return (bezug - s).total_seconds() / 60.0
    except (TypeError, ValueError):
        return None
