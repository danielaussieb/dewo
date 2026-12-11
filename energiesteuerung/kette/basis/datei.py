# -*- coding: utf-8 -*-
"""Dateien: atomar schreiben, JSON mit Rueckfall, CSV lesen und anhaengen, Endstueck lesen.
CSV-Texte mit Kommas nur ueber das csv-Modul (STAND 3.11). Eine Zeugen-CSV wird hier nie gekuerzt (Schutzliste)."""
import csv
import json
import os
import tempfile


def atomar_schreiben(pfad, inhalt, kodierung='utf-8'):
    """schreibt in eine Temp-Datei im selben Ordner und tauscht per os.replace; Rechte einer vorhandenen Datei bleiben"""
    pfad = os.path.expanduser(pfad)
    ordner = os.path.dirname(os.path.abspath(pfad))
    modus = os.stat(pfad).st_mode & 0o7777 if os.path.exists(pfad) else None
    fd, tmp = tempfile.mkstemp(prefix='.' + os.path.basename(pfad) + '.', suffix='.tmp', dir=ordner)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(inhalt if isinstance(inhalt, bytes) else inhalt.encode(kodierung))
            f.flush()
            os.fsync(f.fileno())
        if modus is not None:
            os.chmod(tmp, modus)
        os.replace(tmp, pfad)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def json_lesen(pfad, rueckfall=None):
    """-> (wert, '') oder (rueckfall, grund)"""
    try:
        with open(os.path.expanduser(pfad), encoding='utf-8') as f:
            return json.load(f), ''
    except FileNotFoundError:
        return rueckfall, 'fehlt: %s' % pfad
    except (OSError, ValueError) as x:
        return rueckfall, '%s: %s' % (type(x).__name__, str(x)[:80])


def csv_dicts(pfad, kodierung=None):
    """alle Zeilen als dicts (kodierung None = wie open() ohne Angabe, so lasen es die Jobs bisher)"""
    with open(os.path.expanduser(pfad), newline='', encoding=kodierung) as f:
        return list(csv.DictReader(f))


def csv_anhaengen(pfad, kopf, zeilen):
    """haengt Zeilen an; Kopf nur, wenn die Datei neu ist. -> Zahl der Zeilen"""
    pfad = os.path.expanduser(pfad)
    neu = not os.path.exists(pfad)
    with open(pfad, 'a', newline='') as f:
        w = csv.writer(f)
        if neu:
            w.writerow(kopf)
        for z in zeilen:
            w.writerow(z)
    return len(zeilen)


def endstueck(pfad, max_b):
    """die letzten max_b Bytes als Text, ohne die angeschnittene erste Zeile"""
    pfad = os.path.expanduser(pfad)
    groesse = os.path.getsize(pfad)
    with open(pfad, 'rb') as f:
        if groesse > max_b:
            f.seek(groesse - max_b)
            roh = f.read()
            roh = roh[roh.find(b'\n') + 1:]
        else:
            roh = f.read()
    return roh.decode('utf-8', 'replace')
