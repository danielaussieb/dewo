# -*- coding: utf-8 -*-
"""Externe JSON-Abrufe (Open-Meteo, evcc). Fehler bleiben die urllib-Fehler (Texte der Jobs bleiben gleich).
Mehrere Versuche nur auf Wunsch; die Pause steht beim Aufrufer (in der Kette ist der naechste Lauf der Retry)."""
import json
import time
import urllib.request


def hole_json(url, timeout=45):
    with urllib.request.urlopen(url, timeout=timeout) as f:
        return json.loads(f.read().decode())


def hole_json_versuche(url, timeout=45, versuche=1, pause_s=0.0, melde=None):
    """versuche >= 1; zwischen zwei Versuchen pause_s; melde(text) bekommt je Fehlschlag eine Zeile. Wirft den letzten Fehler."""
    letzter = None
    for i in range(1, max(1, int(versuche)) + 1):
        try:
            return hole_json(url, timeout)
        except Exception as x:
            letzter = x
            if melde:
                melde('Versuch %d: %s: %s' % (i, type(x).__name__, x))
            if i < versuche and pause_s > 0:
                time.sleep(pause_s)
    raise letzter
