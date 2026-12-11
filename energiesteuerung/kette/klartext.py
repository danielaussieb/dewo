#!/usr/bin/env python3
# -*- coding: ascii -*-
"""klartext.py -- KLARTEXT_V1 (23.09.2026) -- EINE Quelle fuer einheitliche Anzeige-Texte.

  Betreiber 23.09.: "das nervt wenn es ueberall anders heisst". schoen(s) macht einen Anzeige-Text einheitlich: Umlaute, Komma statt
  Dezimalpunkt, Euro-Zeichen, Trenner ' . ' / ' -- ' -> Mittelpunkt, ' - ' -> Halbgeviert, und die Wortliste:
    PV-Ueberschuss . freier Akku (was das Haus bis zum naechsten Vollladen nicht braucht) . Akku-Untergrenze (statt Floor/Reserve)
    . Ladeziel (statt Deckel) . Heizstab (statt Ohmpilot) . Heartbeat / Waechter (= Systemcheck).
  Idempotent. Nur fuer ANZEIGE-Felder. Praefixe, die ein Leser prueft (OK, FEHLER, AUSFALL, frei:), bleiben unveraendert.
  Leser: ~/verteiler.py (ab V14), ~/cockpit_publisher.py (TEXTE_V1). Ein Leser importiert geschuetzt: fehlt die Datei, zeigt er
  den Rohtext und meldet 'klartext fehlt' in seinem Status -- der Plan laeuft weiter.

  ~/wp/bin/python -B ~/klartext.py --selftest
"""
import re, sys

VERSION = 'KLARTEXT_V1'


def _k(x, n=1):
    return ('%.*f' % (n, float(x))).replace('.', ',')


_WORT = {'ueber': '\u00fcber', 'Ueber': '\u00dcber', 'fuer': 'f\u00fcr', 'Fuer': 'F\u00fcr', 'fuers': 'f\u00fcrs', 'naechster': 'n\u00e4chster',
         'naechsten': 'n\u00e4chsten', 'naechste': 'n\u00e4chste', 'laeuft': 'l\u00e4uft', 'entlaedt': 'entl\u00e4dt', 'laedt': 'l\u00e4dt', 'haelt': 'h\u00e4lt',
         'noetig': 'n\u00f6tig', 'braechte': 'br\u00e4chte', 'Geraete': 'Ger\u00e4te', 'Geraet': 'Ger\u00e4t', 'Waerme': 'W\u00e4rme', 'Waermeplan': 'W\u00e4rmeplan',
         'Waermebedarf': 'W\u00e4rmebedarf', 'hoeher': 'h\u00f6her', 'spaeter': 'sp\u00e4ter', 'guenstiger': 'g\u00fcnstiger', 'wuerde': 'w\u00fcrde',
         'zurueck': 'zur\u00fcck', 'frueher': 'fr\u00fcher', 'fruehestens': 'fr\u00fchestens', 'Laeufe': 'L\u00e4ufe', 'Laeufen': 'L\u00e4ufen',
         'Messlaeufe': 'Messl\u00e4ufe', 'taeglich': 't\u00e4glich', 'waere': 'w\u00e4re', 'haette': 'h\u00e4tte', 'moeglich': 'm\u00f6glich', 'stuende': 'st\u00fcnde',
         'Geschirrspueler': 'Geschirrsp\u00fcler', 'Spueler': 'Sp\u00fcler', 'Luefter': 'L\u00fcfter', 'Fuehler': 'F\u00fchler', 'koennen': 'k\u00f6nnen',
         'muessen': 'm\u00fcssen', 'Vollstand': 'Vollladen', 'Horizontende': 'Ende der 48 h', 'Ohmpilot': 'Heizstab', 'gehoert': 'geh\u00f6rt', 'Kuehlung': 'K\u00fchlung',
         'unvollstaendig': 'unvollst\u00e4ndig', 'pruefen': 'pr\u00fcfen', 'Pruefung': 'Pr\u00fcfung', 'kaeltere': 'k\u00e4ltere'}
_PHRASE = [('[Viertel] ', ''), ('ueber der Reserve', '\u00fcber der Untergrenze'), ('kein Rest-Export fuer den Ohmpilot', 'kein PV-\u00dcberschuss \u00fcbrig f\u00fcr den Heizstab'),
           ('aus dem Akku ueber dem Floor', 'aus dem Akku (\u00fcber der Untergrenze)'), ('ueber dem Floor', '\u00fcber der Untergrenze'),
           ('Akku am Floor', 'Akku an der Untergrenze'), ('unter Floor', 'unter der Untergrenze'), ('(bis Floor)', '(bis zur Untergrenze)'),
           ('(Floor ', '(Untergrenze '), (', Deckel ', ', Ladeziel '), ('(bis Deckel ', '(bis Ladeziel '), ('fuer Haushalt', 'f\u00fcrs Haus'),
           ('fuer WP (Tier 2)', 'f\u00fcr die WP'), ('WP (Tier 2)', 'die WP'),
           ('Platz UND Export am selben Tag: eine Regel bremst', 'Puffer hat Platz und trotzdem Export am selben Tag: eine Regel bremst'),
           ('/ Mindestpause)', '/ Pause 30 min)'), ('PV ohne Platz', 'PV-\u00dcberschuss ohne Platz im Puffer')]

def schoen(s):
    """Anzeige-Text einheitlich: Umlaute, Komma, Euro-Zeichen, Trenner ' \u00b7 ', Wortliste. Idempotent."""
    import re
    if not isinstance(s, str) or not s:
        return s
    t = s
    m = re.match(r'^WW (\d+) C >= (\d+): Ohmpilot aus$', t)
    if m:
        t = 'Warmwasser %s \u00b0C: Heizstab aus (heizt nur bis %s \u00b0C)' % (m.group(1), m.group(2))
    m = re.match(r'^Netz 48 h bei PV x ([\d.]+): (.*) -> (\d+) \(hoeher spart < ([\d.]+) kWh\)$', t)
    if m:
        paare = ' \u00b7 '.join('%s %%: %s kWh' % (p.split(':')[0].strip(), _k(p.split(':')[1])) for p in m.group(2).split(' . '))
        t = 'Ladeziel %s %% \u2013 Netzbezug in 48 h je Ladeziel: %s (PV vorsichtig \u00d7%s; h\u00f6her spart < %s kWh)' % (
            m.group(3), paare, _k(m.group(1), 2), _k(m.group(4)))
    t = re.sub(r' \. Horizont: (\d+)/(\d+) Viertel gehalten', lambda x: ' \u00b7 Prognose am Ende %s Viertel fortgeschrieben' % x.group(1)
               if x.group(1) == x.group(2) else ' \u00b7 Prognose am Ende fortgeschrieben (PV %s, W\u00e4rme %s Viertel)' % (x.group(1), x.group(2)), t)
    t = re.sub(r'Startschranke unten (\d+) C', lambda x: 'Start erst bei unten \u2264 %s \u00b0C' % x.group(1), t)
    t = re.sub(r' ?\[PV-Horizont ([\d.]+) h, ([\d.]+) kWh\]', lambda x: ' \u00b7 PV-Prognose noch %s h (%s kWh)' % (_k(x.group(1), 1), _k(x.group(2))), t)
    t = re.sub(r' ?\[Marge ([\d.]+) = 1/\(Band ([\d.]+) x eta ([\d.]+)\)\]', lambda x: ' \u00b7 Sicherheitsmarge \u00d7%s' % _k(x.group(1), 2), t)
    for a, b in _PHRASE:
        t = t.replace(a, b)
    t = t.replace(' - ', ' \u2013 ')
    t = re.sub(r'(?<![\w.:,])(\d+)\.(\d+)(?![\d.:])', r'\1,\2', t)
    t = re.sub(r'statt (\d+,\d+) sofort', lambda x: 'statt %s \u20ac sofort' % x.group(1), t)
    t = re.sub(r'(\d) EUR\b', lambda x: '%s \u20ac' % x.group(1), t).replace(' EUR', ' \u20ac')
    t = re.sub(r'(\d) C\b', lambda x: '%s \u00b0C' % x.group(1), t)
    t = t.replace(' -- ', ' \u00b7 ').replace(' . ', ' \u00b7 ').replace(' -> ', ' \u2192 ').replace(' >= ', ' \u2265 ')
    t = re.sub(r'(?<!PV-)\bUeberschuss\b', 'PV-\u00dcberschuss', t)
    t = re.sub(r'\b(%s)\b' % '|'.join(sorted(_WORT, key=len, reverse=True)), lambda x: _WORT[x.group(1)], t)
    return t


def selftest():
    ok = fehl = 0

    def pr(b, w):
        nonlocal ok, fehl
        ok, fehl = ok + bool(b), fehl + (not b)
        print('%s  %s' % ('ok  ' if b else 'FEHL', w.encode('ascii', 'replace').decode()))
    F = [  # (roh, soll) -- die echten Texte vom 23.09. 20:01 (texte_2309.txt)
        ('ab 19:45 -- 0.7 von 0.7 kWh aus dem Akku ueber dem Floor . 0.13 EUR (Warten braechte nur 0.05 EUR)',
         'ab 19:45 \u00b7 0,7 von 0,7 kWh aus dem Akku (\u00fcber der Untergrenze) \u00b7 0,13 \u20ac (Warten br\u00e4chte nur 0,05 \u20ac)'),
        ('ab morgen 14:45 -- 3.1 von 5.6 kWh aus Ueberschuss, 2.5 aus dem Akku . 0.76 EUR statt 1.10 sofort',
         'ab morgen 14:45 \u00b7 3,1 von 5,6 kWh aus PV-\u00dcberschuss, 2,5 aus dem Akku \u00b7 0,76 \u20ac statt 1,10 \u20ac sofort'),
        ('OK: 5 Geraete, nichts angemeldet . Profile: 4 gelernt, 1 gemessen', 'OK: 5 Ger\u00e4te, nichts angemeldet \u00b7 Profile: 4 gelernt, 1 gemessen'),
        ('WW 66 C >= 52: Ohmpilot aus', 'Warmwasser 66 \u00b0C: Heizstab aus (heizt nur bis 52 \u00b0C)'),
        ('frei: Vorrat deckt dieses Viertel (0.13 von 0.13 kWh)', 'frei: Vorrat deckt dieses Viertel (0,13 von 0,13 kWh)'),
        ('normal (4.1 kWh ueber der Reserve)', 'normal (4,1 kWh \u00fcber der Untergrenze)'),
        ('reichlich Vorrat (5.0 kWh) - Akku stuende sonst nur oben', 'reichlich Vorrat (5,0 kWh) \u2013 Akku st\u00fcnde sonst nur oben'),
        ('[Viertel] Defizit jetzt (0.1 kWh, 0.510 EUR) gehoert zu den teuersten gedeckten Vierteln [PV-Horizont 16.75 h, 13.0 kWh]',
         'Defizit jetzt (0,1 kWh, 0,510 \u20ac) geh\u00f6rt zu den teuersten gedeckten Vierteln \u00b7 PV-Prognose noch 16,8 h (13,0 kWh)'),
        ('teure Stunde (Rang 0.95), aber BYD deckt (73 %) \u2192 Ost schont sich, halten', 'teure Stunde (Rang 0,95), aber BYD deckt (73 %) \u2192 Ost schont sich, halten'),
        ('ab 24.09. 10:00 -- 2026-09-23T18:26:00+02:00 . 192.0.2.26', 'ab 24.09. 10:00 \u00b7 2026-09-23T18:26:00+02:00 \u00b7 192.0.2.26'),
        ('FEHLER: x . y', 'FEHLER: x \u00b7 y'),
    ]
    for roh, soll in F:
        ist = schoen(roh)
        pr(ist == soll, '%s -> %s' % (roh[:50], ist[:90]))
        pr(schoen(ist) == ist, '  idempotent')
    pr(schoen(None) is None and schoen('') == '', 'None und leer bleiben')
    m = [x for x in F if schoen(x[0]).startswith(x[0].split(':')[0]) is False and x[0][:2] in ('OK', 'FE', 'fr')]
    pr(not m, 'Praefixe OK/FEHLER/frei: bleiben')
    print('SELBSTTEST %s: %d ok / %d FEHL' % (VERSION, ok, fehl))
    return fehl == 0


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(0 if selftest() else 1)
    print(VERSION + ' -- Modul; --selftest')
