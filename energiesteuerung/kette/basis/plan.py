# -*- coding: utf-8 -*-
"""Plan-Frische (UMBAU_PLAN S4, b1510f): EINE Regel fuer alle Leser von sensor.verteiler.

Ein Plan gilt, wenn UNTEN_MIN <= Alter <= oben (Vorgabe OBEN_MIN = 30 min, E3) und sein status mit 'OK' beginnt; ein
Teilstatus (z4_status, z4b_viertel_status, delta2_status) ebenso. Die untere Grenze -5 min laesst Uhrkoernung und einen
Stempel des Verteilers zu, der den Beginn seines Viertels nennt. Die Texte der Gruende bleiben beim Aufrufer.
"""
import datetime as _dt

UNTEN_MIN = -5.0
OBEN_MIN = 30.0


def alter_min(stand, jetzt):
    """Minuten von stand (ISO-Text oder datetime) bis jetzt; ValueError/TypeError, wenn stand unlesbar"""
    s = stand if isinstance(stand, _dt.datetime) else _dt.datetime.fromisoformat(str(stand))
    return (jetzt - s).total_seconds() / 60.0


def frisch(alter, oben=OBEN_MIN):
    """-> True, wenn UNTEN_MIN <= alter <= oben"""
    return UNTEN_MIN <= alter <= oben


def status_ok(text):
    """-> True, wenn der (Teil-)Status mit 'OK' beginnt ('OK', 'OK · Prognose fortgeschrieben', ...)"""
    return str(text or '').startswith('OK')
