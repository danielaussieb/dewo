# -*- coding: ascii -*-
"""SCHALT_TEST_ANZEIGE_V1 (22.12.2026, Paket 39, Nutzer 21.12.: beim Schalt-Test sieht man nicht, was gerade passiert).

Aus der Auskunft der App (GET /api/v1/schalt_test bzw. zustand.schalt_tests, Motor SCHALT_TEST_V1) wird der Text, den der Mensch liest: jeder Schritt mit
Stand und Wert, waehrend der Test laeuft; danach das Ergebnis mit Uhrzeit, Alter, Grund und Gueltigkeit. Rein: kein Home Assistant, kein Netz, keine Datei --
die Schritte im Dialog stehen in optionen.py, die Abfrage in gesicht.py (schalt_test_holen), der Sensor in sensor.py.
Ein Eintrag je Geraet: {name, phase laeuft|bestanden|fehl|keiner, start, stand, grund, kein_test, selbst, gilt_bis, schritte: [{text, stand, um}]}.
Pruefen: python3 -I -B schalt_anzeige.py --selbsttest"""
from datetime import datetime, timedelta, timezone

MARKE = 'SCHALT_TEST_ANZEIGE_V1'
ZEICHEN = {'offen': '\u26aa', 'laeuft': '\u23f3', 'ok': '\u2705', 'fehler': '\u274c', 'uebersprungen': '\u2796', 'entfallen': '\u2796'}
WORTE = {'laeuft': 'l\u00e4uft gerade', 'bestanden': 'bestanden', 'fehl': 'nicht bestanden', 'kein_test': 'nicht gelaufen', 'keiner': 'noch keiner'}
WORT_ZEICHEN = {'laeuft': '\u23f3', 'bestanden': '\u2705', 'fehl': '\u274c', 'kein_test': '\u2796', 'keiner': '\u26aa'}
SCHRITTE_MAX = 60
TEXT_MAX = 300
KURZ_AB = 8   # waehrend des Tests: ab mehr Schritten nur die Umgebung des laufenden (am Handy ist die Fortschrittsseite schmal), danach alle
NOCH_KEINER = 'Hier lief noch kein Schalt-Test.'
SELBST = 'Diesen Test macht die App selbst, sobald sie das Ger\u00e4t steuert \u2013 du musst nichts tun.'
WEITER_LAEUFT = 'Du kannst das Fenster schlie\u00dfen: der Test l\u00e4uft in der App weiter.'
STUMM = 'Die App antwortet gerade nicht. Der Test l\u00e4uft dort weiter \u2013 das Ergebnis steht sp\u00e4ter unter \u201eSchalt-Tests ansehen\u201c.'


def _d(x):
    return x if isinstance(x, dict) else {}


def eintrag(tests, sw):
    """{stellweg: Eintrag} (schalt_tests der App) -> der Eintrag von sw oder None (kennt die App nicht, falsche Form)."""
    e = _d(tests).get(sw)
    return e if isinstance(e, dict) and e.get('phase') in ('laeuft', 'bestanden', 'fehl', 'keiner') else None


def wort(e):
    """Eintrag -> Schluessel aus WORTE; ein Test, dem eine Vorbedingung fehlte, ist nicht gelaufen (kein Fehlschlag)."""
    p = _d(e).get('phase')
    if p == 'fehl' and _d(e).get('kein_test') is True:
        return 'kein_test'
    return p if p in WORTE else 'keiner'


def laeuft(e):
    return wort(e) == 'laeuft'


def zeit(iso):
    """ISO-Text mit Zeitzone -> datetime, sonst None."""
    try:
        t = datetime.fromisoformat(iso) if isinstance(iso, str) else None
    except ValueError:
        return None
    return t if t is not None and t.tzinfo is not None else None


def uhr(iso, jetzt):
    """'heute 14:03', 'gestern 14:03', '18.12. 14:03' in der Zeitzone von jetzt; ohne brauchbare Zeit ''."""
    t = zeit(iso)
    if t is None:
        return ''
    t = t.astimezone(jetzt.tzinfo)
    tage = (jetzt.date() - t.date()).days
    return '%s %s' % ({0: 'heute', 1: 'gestern'}.get(tage, t.strftime('%d.%m.')), t.strftime('%H:%M'))


def von_bis(von, bis, jetzt):
    """TEST_ZEIT_V1: 'heute 14:03 bis 14:06' -- der Beginn steht vorn wie auf der Hauptseite; eine Zeit allein, wenn die andere fehlt oder dieselbe Minute ist."""
    a, b = zeit(von), uhr(bis, jetzt)
    a = uhr(von, jetzt) if a is not None and b and a <= zeit(bis) else ''
    return b if not a or a == b else '%s bis %s' % (a, b.split(' ', 1)[1] if a.split(' ')[0] == b.split(' ')[0] else b)


def alter(iso, jetzt):
    """'gerade eben', 'vor 5 min', 'vor 3 h', 'vor 2 Tagen'; ohne brauchbare Zeit oder aus der Zukunft ''."""
    t = zeit(iso)
    s = (jetzt - t).total_seconds() if t is not None else -61
    if s < -60:
        return ''
    if s < 60:
        return 'gerade eben'
    if s < 3600:
        return 'vor %d min' % (s // 60)
    if s < 48 * 3600:
        return 'vor %d h' % (s // 3600)
    return 'vor %d Tagen' % (s // 86400)


def dauer(iso, jetzt):
    """seit wann: '0:42 min'; ohne brauchbare Zeit ''."""
    t = zeit(iso)
    s = int((jetzt - t).total_seconds()) if t is not None else -1
    return '%d:%02d min' % (s // 60, s % 60) if s >= 0 else ''


def glatt(t):
    """ein Text der App fuer die Anzeige: eine Zeile, nichts davon wirkt als Formatierung."""
    t = ' '.join(''.join(c if c.isprintable() else ' ' for c in t).split())[:TEXT_MAX] if isinstance(t, str) else ''
    return ''.join('\\' + c if c in '\\`*_[]<>|~#' else c for c in t)


def schritte(e, roh=False):
    """-> [(Stand, Text)] der heilen Schritte in ihrer Reihenfolge; roh: der Text ohne Schutz vor Formatierung (Attribut eines Sensors)."""
    L = _d(e).get('schritte')
    return [(x['stand'], x['text'][:TEXT_MAX] if roh else glatt(x['text'])) for x in (L if isinstance(L, list) else [])[:SCHRITTE_MAX]
            if isinstance(x, dict) and x.get('stand') in ZEICHEN and glatt(x.get('text'))]


def kurz(L):
    """[(Stand, Text)] -> bei mehr als KURZ_AB Schritten: Erledigtes bis auf die letzten zwei und Offenes nach den naechsten drei zusammengefasst."""
    i = next((k for k, (s, _t) in enumerate(L) if s in ('laeuft', 'offen')), len(L))
    if len(L) <= KURZ_AB:
        return L
    vor, nach = max(0, i - 2), min(len(L), i + 4)
    rot = [x for x in L[:vor] if x[0] == 'fehler']   # was scheiterte, bleibt sichtbar
    return ([('ok', '%d Schritte erledigt' % (vor - len(rot)))] + rot if vor - len(rot) > 1 else L[:vor]) + L[vor:nach] + ([('offen', 'dann noch %d Schritte' % (len(L) - nach))] if len(L) - nach > 1 else L[nach:])


def tafel(e, alle=True):
    """je Schritt eine Zeile, als Tabelle (Zeichen, Text): Home Assistant setzt die Fortschrittsseite mittig, nur in einer Tabelle stehen die Schritte
    buendig untereinander. Was gerade laeuft, steht fett. Ohne Schritte ''."""
    L = ['| %s | %s |' % (ZEICHEN[s], '**%s**' % t if s == 'laeuft' else t) for s, t in (schritte(e) if alle else kurz(schritte(e)))]
    return '\n'.join(['| | Schritt |', '|:-:|:-|'] + L) if L else ''


def text_lauf(e, jetzt):
    """was waehrend des Tests dasteht: seit wann, Schritt fuer Schritt, und dass man das Fenster schliessen darf."""
    n = len(schritte(e))
    i = next((k for k, (s, _t) in enumerate(schritte(e), 1) if s == 'laeuft'), None)
    kopf = ' \u00b7 '.join(x for x in ('Schritt %d von %d' % (i, n) if i else '', 'l\u00e4uft seit %s' % dauer(_d(e).get('start'), jetzt) if dauer(_d(e).get('start'), jetzt) else '') if x)
    return '\n\n'.join(x for x in (kopf, tafel(e, alle=False) or 'Der Test beginnt \u2026', WEITER_LAEUFT) if x)


EINZELHEITEN = 'Was dabei genau geschaltet wurde, steht auf der Seite \u201eStrom + W\u00e4rme\u201c unter \u201eWas die App geregelt hat\u201c.'   # STELLJOURNAL_V1


def fremd_satz(e, an):
    """FREMD_KLAR_V1: der Test scheiterte, weil etwas anderes dasselbe Geraet schaltet -> was zu tun ist (an: die Automatik ist an), sonst ''. Rein."""
    f = _d(e).get('fremd')
    if wort(e) != 'fehl' or not isinstance(f, str):
        return ''
    n = glatt(f)
    wer = 'Schalte \u201e%s\u201c in Home Assistant aus' % n if n else 'War es jemand von Hand, teste einfach noch einmal. Sonst such, was es noch schaltet, zum Beispiel eine Automation in Home Assistant, evcc oder ein Energiemanager, und schalte es dort aus'
    return 'Nur eins darf dieses Ger\u00e4t schalten. %s und teste dann noch einmal.%s' % (wer, ' Soll es dort bleiben, schalte hier die Automatik aus.' if an else '')


def text_ergebnis(e, jetzt, danach='', an=False):
    """was nach dem Test dasteht: Ergebnis mit Uhrzeit und Alter, Grund, Gueltigkeit, die Schritte; danach: was jetzt gilt (ein Satz des Aufrufers)."""
    w = wort(e)
    if w == 'keiner':
        return '\n\n'.join(x for x in (NOCH_KEINER, SELBST if _d(e).get('selbst') is True else '', glatt(_d(e).get('grund'))) if x)
    wann = ', '.join(x for x in (von_bis(_d(e).get('start'), _d(e).get('stand'), jetzt), alter(_d(e).get('stand'), jetzt)) if x)
    kopf = '%s **%s**%s' % (WORT_ZEICHEN[w], WORTE[w][0].upper() + WORTE[w][1:], ' \u2013 %s' % wann if wann else '')
    g = glatt(_d(e).get('grund')) if w != 'bestanden' else ''
    offen = glatt(_d(e).get('offen')) if w == 'bestanden' else ''   # WIRKUNG_OFFEN_V1: was der Test nicht geprueft hat
    bis = zeit(_d(e).get('gilt_bis'))
    gilt = 'Gilt bis %s.' % bis.astimezone(jetzt.tzinfo).strftime('%d.%m.%Y') if bis is not None and bis > jetzt else ''
    if gilt and w != 'bestanden':
        gilt = 'Der letzte bestandene Test gilt noch bis %s.' % bis.astimezone(jetzt.tzinfo).strftime('%d.%m.%Y') if not (an and w == 'fehl') else ''   # FREMD_KLAR_V1: an der eingeschalteten Automatik las sich das wie "erfolgreich"; danach sagt, was gilt
    if gilt and _d(e).get('selbst') is True:
        gilt += ' Die App erneuert ihn rechtzeitig selbst.'
    elif gilt and w == 'bestanden':   # GILT_DANACH_V1 (Paket 56): solange die Automatik an ist, erneuert der Motor auch die uebrigen Tests (motor.py tests_erneuern)
        gilt += ' Solange die Automatik an ist, erneuert die App ihn rechtzeitig selbst.'
    return '\n\n'.join(x for x in ('\n'.join(y for y in (kopf, 'Grund: %s' % g if g else '') if y), offen, tafel(e), gilt, EINZELHEITEN if w in ('bestanden', 'fehl') and schritte(e) else '', danach) if x)


def label(e, jetzt):
    """eine Zeile fuer die Liste: 'Hausakku \u00b7 bestanden \u00b7 vor 2 h'."""
    w = wort(e)
    n = _d(e).get('name')
    a = alter(_d(e).get('stand'), jetzt) if w not in ('laeuft', 'keiner') else ''
    return '%s %s' % (WORT_ZEICHEN[w], ' \u00b7 '.join(x for x in (n if isinstance(n, str) and n.strip() else 'Ger\u00e4t', WORTE[w], a) if x))


def reihe(tests):
    """[stellweg] fuer die Liste: was laeuft zuerst, dann das Juengste, zuletzt was noch keinen Test hatte."""
    def k(sw):
        e = eintrag(tests, sw)
        t = zeit(e.get('stand')) or zeit(e.get('start'))
        return ({'laeuft': 0, 'keiner': 2}.get(wort(e), 1), -(t.timestamp() if t is not None else 0), str(e.get('name')), sw)
    return sorted((sw for sw in _d(tests) if eintrag(tests, sw) is not None), key=k)


def juengster(tests):
    """-> (stellweg, Eintrag) des laufenden, sonst des juengsten Tests; ohne Test (None, None)."""
    L = [sw for sw in reihe(tests) if wort(eintrag(tests, sw)) != 'keiner']
    return (L[0], eintrag(tests, L[0])) if L else (None, None)


def aktuell(e):
    """der Schritt, um den es gerade geht: der laufende, sonst der gescheiterte, sonst der letzte erledigte; ohne Schritte None."""
    L = [x for x in _d(e).get('schritte') or [] if isinstance(x, dict) and isinstance(x.get('text'), str)] if isinstance(_d(e).get('schritte'), list) else []
    return next((x['text'][:TEXT_MAX] for w in ('laeuft', 'fehler', 'ok') for x in (reversed(L) if w == 'ok' else L) if x.get('stand') == w), None)


def bild(e):
    """was sich an der Anzeige aendern kann (ohne die Uhr): aendert es sich, wird neu gezeigt."""
    return wort(e), tuple(schritte(e))


def selbsttest():
    n, bad = [0], []

    def ck(b, text):
        n[0] += 1
        if not b:
            bad.append(text)
    tz = timezone(timedelta(hours=1))
    j = datetime(2026, 12, 22, 14, 10, 0, tzinfo=tz)
    iso = lambda s: (j - timedelta(seconds=s)).isoformat()   # noqa: E731
    lauf = {'name': 'Heizl\u00fcfter', 'phase': 'laeuft', 'start': iso(42), 'stand': iso(42), 'schritte': [
        {'text': 'Steuerung angehalten', 'stand': 'ok'}, {'text': 'Einschalten: meldet 21,5', 'stand': 'laeuft'}, {'text': 'Zur\u00fcck auf aus', 'stand': 'offen'}]}
    t = text_lauf(lauf, j)
    ck(t.split('\n\n') == ['Schritt 2 von 3 \u00b7 l\u00e4uft seit 0:42 min',
                           '| | Schritt |\n|:-:|:-|\n| \u2705 | Steuerung angehalten |\n| \u23f3 | **Einschalten: meldet 21,5** |\n| \u26aa | Zur\u00fcck auf aus |', WEITER_LAEUFT], 'Lauf: %r' % t)
    ck(laeuft(lauf) and not laeuft({}) and aktuell(lauf) == 'Einschalten: meldet 21,5', 'laeuft')
    ck(text_lauf({'phase': 'laeuft'}, j) == 'Der Test beginnt \u2026\n\n' + WEITER_LAEUFT, 'Lauf ohne Schritte')
    lang = lambda i, n: {'phase': 'laeuft', 'schritte': [{'text': 'S%d' % k, 'stand': 'ok' if k < i else 'laeuft' if k == i else 'offen'} for k in range(n)]}   # noqa: E731
    ck([t for _s, t in kurz(schritte(lang(6, 14)))] == ['4 Schritte erledigt', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'dann noch 4 Schritte'], 'kurz')
    ck([len(kurz(schritte(lang(i, 14)))) for i in (0, 2, 3, 10, 11, 13)] == [5, 7, 8, 7, 6, 4] and kurz(schritte(lang(3, 8))) == schritte(lang(3, 8))
       and kurz([('ok', 'a'), ('fehler', 'b'), ('ok', 'c')] + schritte(lang(3, 10)))[:2] == [('ok', '3 Schritte erledigt'), ('fehler', 'b')], 'kurz am Rand %s' % [len(kurz(schritte(lang(i, 14)))) for i in (0, 2, 3, 10, 11, 13)])
    ck('Schritt 7 von 14' in text_lauf(lang(6, 14), j) and 'S13' in text_ergebnis(dict(lang(13, 14), phase='bestanden'), j) and 'S0 ' in text_ergebnis(dict(lang(13, 14), phase='bestanden'), j), 'Ergebnis zeigt alle Schritte')
    gut = {'name': 'Hausakku', 'phase': 'bestanden', 'start': iso(500), 'stand': iso(300), 'gilt_bis': (j + timedelta(days=30)).isoformat(), 'selbst': True, 'grund': 'egal',
           'schritte': [{'text': 'Der Akku folgt: 623 W', 'stand': 'ok'}]}
    ck([von_bis(a, b, j) for a, b in ((iso(500), iso(300)), (iso(300), iso(290)), (None, iso(300)), ('x', iso(300)), (iso(200), iso(300)), (iso(300), None), (iso(15 * 3600), iso(300)))]
       == ['heute 14:01 bis 14:05', 'heute 14:05', 'heute 14:05', 'heute 14:05', 'heute 14:05', '', 'gestern 23:10 bis heute 14:05'], 'TEST_ZEIT_V1 %s' % von_bis(iso(15 * 3600), iso(300), j))
    t = text_ergebnis(gut, j, 'Danach.')
    ck(t.split('\n\n') == ['\u2705 **Bestanden** \u2013 heute 14:01 bis 14:05, vor 5 min', '| | Schritt |\n|:-:|:-|\n| \u2705 | Der Akku folgt: 623 W |',
                           'Gilt bis 21.01.2027. Die App erneuert ihn rechtzeitig selbst.', EINZELHEITEN, 'Danach.'], 'bestanden: %r' % t)
    t = text_ergebnis(dict(gut, offen='Nur gesendet.'), j).split('\n\n')
    ck(t[1] == 'Nur gesendet.' and t[2].startswith('| | Schritt') and 'Nur gesendet.' not in text_ergebnis(dict(gut, phase='fehl', offen='Nur gesendet.'), j), 'WIRKUNG_OFFEN_V1: %r' % t)
    fehl = {'name': 'L\u00fcfter', 'phase': 'fehl', 'stand': iso(26 * 3600), 'grund': 'Das Ger\u00e4t meldet weiter aus', 'kein_test': False, 'gilt_bis': (j + timedelta(days=3)).isoformat(),
            'schritte': [{'text': 'Einschalten', 'stand': 'fehler'}, {'text': 'Zur\u00fcck', 'stand': 'entfallen'}]}
    t = text_ergebnis(fehl, j)
    ck(t.split('\n\n') == ['\u274c **Nicht bestanden** \u2013 gestern 12:10, vor 26 h\nGrund: Das Ger\u00e4t meldet weiter aus', '| | Schritt |\n|:-:|:-|\n| \u274c | Einschalten |\n| \u2796 | Zur\u00fcck |',
                           'Der letzte bestandene Test gilt noch bis 25.12.2026.', EINZELHEITEN], 'nicht bestanden: %r' % t)
    kein = dict(fehl, kein_test=True, grund='Es l\u00e4dt gerade ein Auto', gilt_bis=iso(5))
    t = text_ergebnis(kein, j)
    ck(t.startswith('\u2796 **Nicht gelaufen**') and 'Gilt' not in t and 'gilt' not in t and wort(kein) == 'kein_test', 'nicht gelaufen, abgelaufene Frist: %r' % t)
    ck(EINZELHEITEN not in t, 'nicht gelaufen: kein Verweis auf Schaltungen')
    ck(text_ergebnis({'phase': 'keiner', 'selbst': True}, j) == NOCH_KEINER + '\n\n' + SELBST and text_ergebnis({'phase': 'keiner', 'selbst': False}, j) == NOCH_KEINER, 'noch keiner')
    ck(glatt('a_b *c* <b>\nd|') == 'a\\_b \\*c\\* \\<b\\> d\\|' and glatt(None) == '' and len(glatt('x' * 999)) == TEXT_MAX, 'glatt')
    ck([alter(iso(s), j) for s in (0, 59, 60, 3599, 3600, 48 * 3600 - 1, 48 * 3600)] == ['gerade eben', 'gerade eben', 'vor 1 min', 'vor 59 min', 'vor 1 h', 'vor 47 h', 'vor 2 Tagen']
       and alter(iso(-300), j) == '' and alter('2026-12-22T14:00:00', j) == '' and alter(None, j) == '', 'Alter')
    ck(uhr('2026-12-22T00:30:00+00:00', j) == 'heute 01:30' and uhr('2026-12-19T23:30:00+00:00', j) == '20.12. 00:30' and uhr('x', j) == '', 'Uhr in der Zeitzone des Hauses')
    T = {'a': dict(gut), 'b': dict(lauf), 'c': {'phase': 'keiner', 'name': 'C'}, 'd': dict(fehl), 'e': {'phase': 'seltsam'}, 'f': None}
    ck(reihe(T) == ['b', 'a', 'd', 'c'] and juengster(T)[0] == 'b' and juengster({'c': T['c']}) == (None, None) and juengster(None) == (None, None), 'Reihe %s' % reihe(T))
    ck(label(T['a'], j) == '\u2705 Hausakku \u00b7 bestanden \u00b7 vor 5 min' and label(T['b'], j) == '\u23f3 Heizl\u00fcfter \u00b7 l\u00e4uft gerade'
       and label(T['c'], j) == '\u26aa C \u00b7 noch keiner', 'Label')
    ck(eintrag(T, 'e') is None and eintrag(T, 'f') is None and eintrag(None, 'a') is None and eintrag(T, 'a') is T['a'], 'Eintrag')
    ck(bild(lauf) != bild(dict(lauf, schritte=[dict(lauf['schritte'][0])] + [dict(lauf['schritte'][1], text='meldet 30')] + [lauf['schritte'][2]])) and bild(lauf) == bild(dict(lauf, stand='x')), 'Bild')
    ck(aktuell(fehl) == 'Einschalten' and aktuell(gut) == 'Der Akku folgt: 623 W' and aktuell({}) is None and aktuell({'schritte': 'x'}) is None, 'aktuell')
    ck(schritte({'schritte': [{'text': 'a'}, 'x', {'text': '', 'stand': 'ok'}, {'text': 5, 'stand': 'ok'}, {'text': 'g', 'stand': 'ok'}]}) == [('ok', 'g')] and schritte({'schritte': {}}) == [], 'krumme Schritte')
    print('%s SELBSTTEST %d ok / %d FEHL%s' % (MARKE, n[0] - len(bad), len(bad), ''.join('\nFEHL ' + b for b in bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
