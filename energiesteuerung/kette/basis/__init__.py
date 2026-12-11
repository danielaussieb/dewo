# -*- coding: utf-8 -*-
"""basis -- die gemeinsame Bibliothek der Jobs auf LXC 107 (UMBAU_ZIELBILD §2, Stufe S1 b1510a, 15.10.2026).

Nur Standardbibliothek, Python >= 3.9. Ein Job bindet sie mit einer Zeile ein, bevor er sie importiert:

    sys.path.append(os.path.expanduser('~'))   # ~/basis -- ein Job in ~ findet sie schon ueber sys.path[0]

Liegt der Job in einem Buendel-Ordner neben einem eigenen basis/, findet er zuerst diese (sys.path[0] = Ordner des Jobs).

Module (V3 + plan, publish, gen24.sperre_nehmen, Attrappen fuer Prozesse und MQTT, b1510f; V2 + gen24, ha.roh, b1510e): gen24 (Digest-Sitzung des Wechselrichters) . zugang (~/.wp_env, HA-/Influx-Zugang, Maschine) . ha (REST) . web (externe JSON-Abrufe) . zeit . kanal (Fehlerkanal,
Ausgabe) . datei (atomar, JSON, CSV) . selbsttest (Rahmen, Ergebniszeile, Mutanten) . pruefstand (alt gegen neu).
Selbsttest: python3 -B ~/basis/pruef/test_basis.py  ->  SELBSTTEST BASIS_V3: n ok / 0 FEHL
"""
VERSION = 'BASIS_V3'
