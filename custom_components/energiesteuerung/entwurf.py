# -*- coding: ascii -*-
"""entwurf.py -- die reinen Teile des Einrichtungsdialogs (INTEGRATION_V1): Schreiben nach /config/energiesteuerung, Anzeige-Helfer.
INTEGRATION_V3 (Nacht 7): Antworten -> Entwurf baut kern.entwurf_bauen (eine Wahrheit mit werkzeug/einrichtung.py, nicht mehr hier).
Nur Standardbibliothek (das Gate auf LXC 107 laedt diese Datei ohne Home Assistant)."""
import json
import os
import re

DOMAIN = 'energiesteuerung'
INTEGRATION_VERSION = 'INTEGRATION_V20'   # V20 (03.12.2026, Buendel e3412c): WP_ANHALTEN_V1 (gesicht.py GESICHT_V11), der Entwurf unveraendert. V19 (01.12.2026, Buendel e3312b): Neu konfigurieren am Eintrag (REKONF_V1: derselbe Baum, vorbelegt aus dem Standort, Einsprung je Rolle, Ergebnis nur der Entwurf) und Diagnose (DIAGNOSE_V1); V17/V18 waren das Gesicht; V16 (24.11.2026, S4 Teil A, kern KERN_HA_V11, Katalog V29, Kopie ANLAGE_V19): Fragen ohne Rolle auf Stufe 2 (Netzladen, zweiter Schreiber), nicht scharf im Abschluss; V15 ist das Gesicht (__init__.py, gesicht.py); V14 (22.11.2026, EW10 Teil b, Buendel e1212c, kern unveraendert KERN_HA_V10): Stufe 2 bietet die Steller aus einer Rechnung mit den Antworten von Stufe 1 an (STUFE1_NEU_V1); die Seite Steuerung lehnt eine Wahl ab, mit der ein gewaehlter Steller nicht mehr im Angebot steht (STELLER_FELD_V1); V13 (22.11.2026, EW10 Teil a, kern KERN_HA_V10 aus EINRICHTUNG_V12): wer stellt je Stellweg (Auswahl aus dem Katalog, gerechnet), evcc-Hinweis, Angaben als Zahlenfelder (Seite tarif, Werte-Seiten), ohne_vorlage im Entwurf; V12 (24.11.2026, EW4 T1): die Werte einer Ziel-Frage als Klartext (wert_anzeige, Katalog V23 werte_anzeige); V11 (Tag 11 T1): Stellweg hausakku (Katalog V19, kern KERN_HA_V9 aus EINRICHTUNG_V11, Kopie ANLAGE_V12); V10 (Nacht 10 N3): schon_geraet nach der Geraete-Seite; V9 (Nacht 10 N1): Texte fuer Laien (kern KERN_HA_V8, Katalog V18 mit anzeige); V8 (Nacht 9 N4): Baum mit Heizkreis Haus (EINRICHTUNG_V9, kern KERN_HA_V7, Kopie ANLAGE_V11), Geraete nur W und nie eine Rolle, Abschluss nach Gewicht; V7 (Nacht 9 N3): Gleichstaende, fremdes Geraet nach hinten (EINRICHTUNG_V8, kern KERN_HA_V6); V6 (Nacht 9 N2): Waerme als Zweige (EINRICHTUNG_V7, kern KERN_HA_V5), Zaehlung im Abschluss; V5 (Nacht 8 N2): Stellweg-Fragen auf Stufe 2, Seite Steuerung (EINRICHTUNG_V6, Katalog V17); V4 (Nacht 8 N1): nach Stufe 2 neu gerechnet mit den Antworten (EINRICHTUNG_V5), Kopie ANLAGE_V9; V3 (Nacht 7 N1): Dialog als Baum (EINRICHTUNG_V4); V2 (Block N2): Umkehren nur fuer UMKEHRBAR; Kopien ANLAGE_V8
ORDNER = 'energiesteuerung'                       # unter /config -- der einzige Ort, an den die Integration schreibt
DATEI_ENTWURF = 'anlage_entwurf.json'
DATEI_BERICHT = 'einrichtung_bericht.txt'
_EID = re.compile(r'^[a-z_]+\.[a-z0-9_]+$')


def wert_anzeige(KAT, z, w):
    """INTEGRATION_V12 (24.11.2026, EW4 T1, Katalog V23): der Klartext des Werts w der Ziel-Frage z -- ziele.<z>.werte_anzeige[w], ohne ihn der Wert
    selbst (der alte Weg). Wirft nie."""
    try:
        t = (((KAT.get('ziele') or {}).get(z) or {}).get('werte_anzeige') or {}).get(w)
    except (AttributeError, TypeError):
        t = None
    return t if isinstance(t, str) and t.strip() else str(w)


def schluessel_zu(KAT, platz, feld):
    """(Platz, Feld) eines Hinweises -> Katalog-Schluessel der Rolle oder None."""
    for k, e in sorted(KAT['eintraege'].items()):
        if e.get('gruppe') == 'rolle' and e.get('platz') == platz and e.get('feld') == feld:
            return k
    return None


def ziel_ordner(conf_pfad):
    """/config/energiesteuerung als echter Ordner unter /config (nie ein Symlink, nie ausserhalb). -> Pfad; wirft ValueError."""
    basis = os.path.realpath(conf_pfad)
    o = os.path.join(basis, ORDNER)
    if os.path.islink(o):
        raise ValueError('%s ist ein Symlink -- die Integration schreibt nur in einen echten Ordner' % ORDNER)
    os.makedirs(o, exist_ok=True)
    if os.path.realpath(o) != o or os.path.dirname(o) != basis:
        raise ValueError('%s liegt nicht direkt unter der Konfiguration' % ORDNER)
    return o


def schreiben(conf_pfad, entwurf, bericht):
    """im Executor: Entwurf (mit Marke) und Bericht nach /config/energiesteuerung -- neu anlegen und umbenennen (ein Symlink am Ziel
    wird ersetzt, nie verfolgt). -> {name: pfad}."""
    o = ziel_ordner(conf_pfad)
    S = dict(entwurf)
    S['entwurf'] = True
    aus = {}
    for n_, t_ in ((DATEI_ENTWURF, json.dumps(S, ensure_ascii=False, indent=1) + '\n'), (DATEI_BERICHT, bericht)):
        ziel = os.path.join(o, n_)
        tmp = os.path.join(o, '.%s.tmp%d' % (n_, os.getpid()))
        if os.path.lexists(tmp) and not os.path.isdir(tmp):   # Rest eines gescheiterten Versuchs im selben Prozess (Zweitpruefer e2311a)
            os.unlink(tmp)
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o644)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as fh:
                fh.write(t_)
            os.replace(tmp, ziel)
        except BaseException:
            if os.path.lexists(tmp):
                os.unlink(tmp)
            raise
        aus[n_] = ziel
    return aus


def _anzeige(Z, eid):
    a = (Z.get(eid) or {}).get('attributes') or {}
    n = a.get('friendly_name')
    return '%s (%s)' % (n, eid) if isinstance(n, str) and n else eid


def _gefunden(grund):
    m = re.match(r'^\d+ von \d+ Rollen mit Kandidaten, (\d+) passend', str(grund or ''))   # JA_BELEGT_V1: gezaehlt wird, was auch vorbelegt wuerde
    if m:
        return {'0': 'nichts Passendes gefunden', '1': '1 passender Wert gefunden'}.get(m.group(1), '%s passende Werte gefunden' % m.group(1))
    m = re.match(r'^(\d+) von (\d+) (Rollen|Stellgliedern)', str(grund or ''))   # V9: auch die Stellweg-Fragen
    if not m:
        return str(grund or '')
    return 'nichts gefunden' if m.group(1) == '0' else '%s von %s %s gefunden' % (m.group(1), m.group(2), 'Werten' if m.group(3) == 'Rollen' else 'Einstellungen')
