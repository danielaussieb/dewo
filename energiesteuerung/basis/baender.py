# -*- coding: ascii -*-
"""basis.baender -- BAENDER_V1 (22.12.2026, Nutzer 22.12.: "das Ganze unter dem Dashboard ist noch viel zu schwierig zu verstehen", "hilfreich waere immer
eine Rueckschau, ein aktueller Stand und eine Vorschau", "mit moeglichst wenig Text").

Je Geraet EINE Zeile mit einem Zeitband. Dieses Modul sagt, was nur die App weiss: welche Geraete es gibt, womit ihr Verlauf gemessen wird (Entities des
Anzeige-Modells), was der Plan vorsieht, was er eine Stunde vorher vorsah, ob sie die App steuert, und ob etwas nicht stimmt -- mit Folge und Abhilfe.
Den gemessenen Verlauf holt die Seite selbst aus Home Assistant (wie das Diagramm darueber).
  bilden(...) -> {fassung, stand, lage {art, text, folge, tun}, plan {ok, grund, um}, zeilen [...]}, rein, ohne Dateien und ohne Netz.
  zeile: {id, name, platz, sw [Stellwege], mess {...}|null, zustand, wort|null, gesperrt, haelt, grund|null, folge|null, tun|null,
          plan [[von, bis, was]], bedarf, vorplan [[von, bis]], hand [Stellwege mit ausgeschalteter Automatik],
          letzte [{um, satz, grund}] (was die App zuletzt stellte, neueste zuerst)}
  zustand: ok (steuert, alles gut) | hinsehen | fehler | hand (ein Mensch hat die Automatik angehalten) | zeigt (die App steuert dieses Geraet nicht)
  was: laeuft | laedt | versorgt | anheizen (Bitte an den Menschen) | starten (guter Zeitpunkt, den ein Mensch nutzt) | senkt (Heizung abgesenkt)
  bedarf: der Plan nennt keine Uhrzeit, die App entscheidet jedes Viertel neu; erwartet: wann das Geraet dann laeuft, wenn es die Temperatur entscheidet (Satz oder None)
  voraus_fehlt: die App koennte dieses Geraet mehrere Tage vorausplanen, ihr fehlen die Angaben zum Speicher (VORAUS_FEHLT_V1)
GEPLANT_V1 (23.12.2026): plan kommt aus der einen Liste des Plans (basis/geplant.py), nicht mehr je Geraet aus einer eigenen Quelle. Was dort steht und keine Zeile
hat, bekommt eine -- es gibt nichts Eingeplantes, das hier fehlt.
Zeiten in Sekunden seit 1970. Liest nur; steuert nichts."""
import datetime as dt
import math
import re
import sys

try:
    from basis import geplant as GP   # GEPLANT_V1
    from basis import gemeinsam_text as GT
    from basis.geraet_satz import name_klar, erwartung, voraus_fehlt   # NAME_KLAR_V1
except ImportError:   # direkt aufgerufen
    import geplant as GP
    import gemeinsam_text as GT
    from geraet_satz import name_klar, erwartung, voraus_fehlt

FASSUNG = 'BAENDER_V1'
VIERTEL = 900
KANAL_ALT_S = 45 * 60        # so alt darf die letzte Rueckmeldung eines Treibers sein (wie zeitstrahl.py PA_KANAL_MAX_S)
UNLESBAR_S = 600             # UNLESBAR_SEIT_V1: so lange darf Home Assistant nach einem Neustart fuer die Werte eines Geraets brauchen; ein Ausfall steht danach da
FOLGT_NICHT_S = 2 * 3600     # so lange steht ein nicht uebernommener Befehl als Hinweis da
LETZTE = 4                   # so viele Handlungen der App stehen je Geraet dabei
VORPLAN_S = 3600             # "geplant war" = was der Plan eine Stunde vorher vorsah
VORPLAN_ALT_S = 3 * 3600
AN_W = 50.0                  # ab dieser Leistung laeuft ein Geraet
ABGAS_C = 80.0               # wie zeitstrahl.js: ohne die Vorlage "Holz brennt" gilt der Kessel ab dieser Abgastemperatur als an
NAME = {'hausakku': 'Hausakku', 'zusatzakku': 'Zusatzakku', 'auto': 'Auto', 'waermepumpe': 'W\u00e4rmepumpe', 'heizstab': 'Heizstab', 'holzkessel': 'Holz',
        'solarthermie': 'Solarthermie', 'haus': 'Heizung Haus', 'nebengebaeude': 'Heizung Nebengeb\u00e4ude'}
FOLGE = ('hausakku', 'zusatzakku', 'waermepumpe', 'heizstab', 'auto', 'holzkessel', 'solarthermie', 'haus', 'nebengebaeude')
WEGE = {'hausakku': ('hausakku', 'ladeziel'), 'zusatzakku': ('d2',), 'auto': ('evcc_rahmen', 'auto'), 'waermepumpe': ('sg_ready',), 'haus': ('heizkurve',),
        'nebengebaeude': ('heizkurve_ng',)}
OHNE_ZEILE = ('netz', 'pv', 'pv_zusatzakku', 'puffer', 'warmwasser', 'aussen', 'heizraum')


def _wie(n):
    """ein Name aus dem Plan; eine blosse Kennung wird lesbar: ding_pool_pumpe -> Pool pumpe"""
    n = str(n)
    if re.fullmatch(r'[a-z0-9_]+', n):
        n = (n[5:] if n.startswith('ding_') else n).replace('_', ' ').strip() or n
        n = n[:1].upper() + n[1:]
    return name_klar(n)


def zahl(x):
    if isinstance(x, bool):
        return None
    try:
        f = float(x)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError, OverflowError):
        return None


def sek(s):
    """ISO mit Zone -> Sekunden oder None"""
    try:
        t = dt.datetime.fromisoformat(s)
        return t.timestamp() if t.tzinfo is not None else None
    except (TypeError, ValueError):
        return None


def ids(rolle):
    """Rolle des Anzeige-Modells -> [Entity, ...]"""
    if not isinstance(rolle, dict):
        return []
    L = rolle.get('entity_ids') if isinstance(rolle.get('entity_ids'), list) else [rolle.get('entity_id')]
    return [x for x in L if isinstance(x, str) and '.' in x]


def _schwelle(L):
    """ab wie viel Watt laeuft es? Ein kleiner Verbraucher (Luefter, 50 W) schon ab einem Drittel seiner Leistung"""
    w = L.get('w')
    w = [x for x in (zahl(y) for y in (w if isinstance(w, list) else [w])) if x is not None and x > 0]
    return min(AN_W, max(3.0, round(min(w) / 3.0, 1))) if w else AN_W


FS_LAEUFT = ('in_use', 'pause', 'rinse_hold')   # wie treiber_geraet.py FS_LAEUFT: Vorgabe schalten.status.laeuft


def messung(d, G=None):
    """womit misst man, ob dieses Ding laeuft? -> {art: 'an'|'watt'|'grad'|'akku', ...} oder None. STATUS_LAEUFT_V1: ein Geraet mit eigenem Status (Fernstart) sagt
    selbst, ob es laeuft -- ein Geschirrspueler braucht beim Spuelen ueber lange Zeit unter 50 W und stand mitten im Lauf als 'aus' da. zustand = {e, an: [Zustaende]}"""
    m, C = _messung(d, G), (G or {}).get('schalten') or {}
    S = C.get('status')
    if C.get('art') != 'fernstart' or not isinstance(S, dict) or not isinstance(S.get('entity'), str) or '.' not in S['entity']:
        return m
    return dict(m or {'art': 'watt', 'e': [], 'ab': AN_W}, zustand={'e': S['entity'], 'an': [str(x) for x in S.get('laeuft') or FS_LAEUFT]})


def _messung(d, G=None):
    R, p = d.get('rollen') or {}, d.get('platz')
    r = lambda k: ids(R.get(k))
    S, L = (G or {}).get('schalten') or {}, (G or {}).get('leistung') or {}
    if p in ('hausakku', 'zusatzakku') or not p and d.get('art') == 'stromspeicher' and (r('netto_w') or r('lade_w') or r('entlade_w')):
        if r('netto_w'):
            return {'art': 'akku', 'netto': r('netto_w'), 'soc': r('soc')}   # > 0 gibt ab
        if r('lade_w') or r('entlade_w'):
            return {'art': 'akku', 'laedt': r('lade_w'), 'gibt': r('entlade_w'), 'soc': r('soc')}
        return None
    if p == 'holzkessel':
        vorlage = r('brennt') and (R['brennt'].get('ableitung') or not r('abgas_c'))   # KESSEL_V1: wie der Plan -- die Vorlage des Standorts, sonst die Abgastemperatur, sonst der Zustand, den der Kessel meldet
        return {'art': 'an', 'e': r('brennt')} if vorlage else {'art': 'grad', 'e': r('abgas_c'), 'ab': ABGAS_C} if r('abgas_c') else None
    for k in ('laeuft', 'laedt', 'pumpe_an', 'pumpe'):
        if r(k):
            return {'art': 'an', 'e': r(k)}
    for k in ('lade_kw', 'el_w', 'el_phasen_w', 'w'):
        if r(k):
            return {'art': 'watt', 'e': r(k), 'ab': _schwelle(L)}
    if isinstance(L.get('messung'), str):
        return {'art': 'watt', 'e': [L['messung']], 'ab': _schwelle(L)}
    K = [k['entity'] for k in S.get('kontakte') or [] if isinstance(k, dict) and isinstance(k.get('entity'), str)]
    return {'art': 'an', 'e': K} if S.get('art') == 'schalter' and K else None


def _kanal(s, g, jetzt):
    """die letzte Rueckmeldung des Treibers -> (zustand, grund)"""
    k = (g if g is not None else (s or {}).get('kanal')) or {}
    st, t = str(k.get('status') or ''), sek(k.get('stand'))
    if not st and t is None:
        return 'hinsehen', 'Noch keine R\u00fcckmeldung'   # nach Plan geschaltet, aber nie etwas gemeldet: das ist nicht "in Ordnung"
    if t is None or jetzt - t > KANAL_ALT_S:
        return 'fehler', 'Seit %s keine R\u00fcckmeldung' % (dt.datetime.fromtimestamp(t).strftime('%H:%M') + ' Uhr') if t is not None else 'Seit dem letzten Neustart der App keine R\u00fcckmeldung'
    if st.startswith('OK'):
        return 'ok', None
    if st.startswith('RUECKFALL') or st.startswith('RUECKZUG'):
        return 'hinsehen', RUECKFALL_SATZ
    seit = sek(k.get('unlesbar_seit'))
    if seit is not None and 0 <= t - seit and jetzt - seit < UNLESBAR_S:
        return 'ok', UNLESBAR_SATZ
    if 'zweiter Schreiber: evcc' in st:   # evcc selbst: Optimierer, Preisgrenze, Entladesperre, Waerme-Ladepunkt
        return 'fehler', EVCC_SELBST_SATZ
    if 'FREMD: HA-Regel' in st and 'steht auf on' in st:   # treiber_geraet nimmt das STOPP davor weg; fehlt oder unlesbar ist kein anderes Programm
        return 'fehler' if 'STOPP' in st else 'hinsehen', 'Ein anderes Programm verstellt dieses Ger\u00e4t'
    if st.startswith('FEHLER') and 'nicht lesbar' in st or 'STOPP' in st:
        if 'TEST:' in st:   # ZWEI_KLAR_V1: nur ein zweites Programm heisst so; vorher hiess jeder Halt so, auch ein Schalt-Test oder ein Akku, den evcc nicht stellen kann
            return 'hinsehen', 'Ein Schalt-Test l\u00e4uft gerade'
        return 'fehler', ('Home Assistant bekommt gerade keine Werte von diesem Ger\u00e4t' if 'nicht lesbar' in st else 'Ein anderes Programm verstellt dieses Ger\u00e4t'
                          if 'zweiter Schreiber' in st else 'Die App kann dieses Ger\u00e4t gerade nicht verstellen')
    if st.startswith('PAUSE'):
        return 'hinsehen', 'Etwas anderes hat dieses Ger\u00e4t verstellt, die App wartet eine Weile'
    return ('fehler', 'Die letzte Einstellung ist nicht angekommen') if st.startswith('FEHLER') else ('hinsehen', None)


def handschalter(b):
    """Freigabe-Bedingung (GERAET_V1 schutz.freigabe) -> der Schalter in Home Assistant, mit dem ein Mensch die Steuerung ausschaltet, oder None"""
    if isinstance(b, dict):
        e = b.get('entity')
        if isinstance(e, str) and e.split('.')[0] in ('input_boolean', 'switch'):
            return e
        b = list(b.values())
    return next((x for x in (handschalter(y) for y in b) if x), None) if isinstance(b, list) else None


RANG = {'fehler': 4, 'hinsehen': 3, 'hand': 2, 'ok': 1, 'zeigt': 0}
TUN = {'fehler': 'Ist das Ger\u00e4t eingeschaltet und in Home Assistant erreichbar? Die App versucht es von selbst weiter.',
       'fremd': 'Nur eines darf es steuern: das andere Programm (zum Beispiel EOS oder eine Automation in Home Assistant) hier nicht mehr schalten lassen, dann \u00fcbernimmt die App von selbst wieder.',
       'evcc': 'In evcc ausschalten, was dieses Ger\u00e4t steuert (Optimierer, Preisgrenze zum Laden, Entladesperre oder den Modus am Ladepunkt).',
       'grundzustand': 'Meist l\u00f6st es sich von selbst. Bleibt es so, das Ger\u00e4t pr\u00fcfen.',
       'stumm': 'Bis zu einer halben Stunde warten. Bleibt es so, die App neu starten.',
       'folgt': 'Pr\u00fcfen, ob das Ger\u00e4t erreichbar ist und ob es jemand von Hand verstellt hat.',
       'selbst_aus': 'Ursache ansehen und die Automatik dann wieder einschalten.'}


ANLAUF_SATZ = 'Die App ist gerade neu gestartet und \u00fcbernimmt in wenigen Minuten wieder'   # ANLAUF_BAND_V1
EVCC_SELBST_SATZ = 'evcc steuert dieses Ger\u00e4t auch selbst'   # ZWEI_KLAR_V1
RUECKFALL_SATZ = 'Die App hat es vorsorglich in den Grundzustand gestellt'
UNLESBAR_SATZ = 'Gerade kommen keine Werte von diesem Ger\u00e4t, die App liest es gleich wieder'   # UNLESBAR_SEIT_V1
WP_HALT_FRIST_S = 600   # WP_STEHT_V1: der Treiber laeuft jede Minute, eine Hersteller-Cloud braucht laenger


def _um(a):
    """seit wann angehalten (s); unlesbar -> 0 (laengst). Wirft nie."""
    try:
        return dt.datetime.fromisoformat(a['seit']).timestamp()
    except Exception:   # noqa: BLE001
        return 0.0


def lage_sw(sw, schutz, geraete, jetzt):
    """ein Stellweg -> {zustand, wort, grund, tun, gesperrt, sw}; zeigt = die App steuert ihn nicht"""
    S, g = (schutz.get('stellwege') or {}).get(sw), geraete.get(sw)
    z = {'zustand': 'zeigt', 'wort': None, 'grund': None, 'tun': None, 'gesperrt': False, 'sw': sw}
    if not isinstance(S, dict) and not isinstance(g, dict):
        return z
    S = S if isinstance(S, dict) else {}
    scharf = S.get('scharf') if 'scharf' in S else (g or {}).get('scharf')
    da = S.get('marker') is True if 'marker' in S else isinstance(g, dict)
    wp = sw == 'sg_ready' or (g or {}).get('art') == 'wp'
    H = schutz.get('wp_haelt') if wp and schutz.get('wp_angehalten') and isinstance(schutz.get('wp_haelt'), dict) else {}   # WP_STEHT_V1: angehalten heisst nur, was wirklich steht
    if H.get('kann') is False:
        return dict(z, zustand='hinsehen', wort='l\u00e4uft weiter', grund='Angehalten, aber sie regelt sich selbst. %s' % H.get('warum'), tun='\u201eWieder nach Plan\u201c dr\u00fccken.')
    if H.get('steht') is False:
        if H.get('warum'):
            return dict(z, zustand='hinsehen', wort='nicht angehalten', grund=H['warum'], tun='In Home Assistant nachsehen, ob DEWO Energiesteuerung l\u00e4uft und aktuell ist.')
        if H.get('wartet') or jetzt - _um(schutz['wp_angehalten']) <= WP_HALT_FRIST_S:
            return dict(z, zustand='hand', wort='wird angehalten', grund='Sie heizt noch zu Ende (Mindestlaufzeit), dann h\u00e4lt die App sie an' if H.get('wartet') else 'Der Befehl geht gerade an die W\u00e4rmepumpe')
        return dict(z, zustand='hinsehen', wort='nicht angehalten', grund='Die W\u00e4rmepumpe folgt dem Anhalten nicht', tun='Am Ger\u00e4t oder in Home Assistant nachsehen, ob sie jemand eingeschaltet hat.')
    if H.get('steht') and H.get('wie') == 'tiefer':
        return dict(z, zustand='hand', wort='abgesenkt', grund='Angehalten hei\u00dft hier: so weit abgesenkt, wie es eingerichtet ist')
    if wp and schutz.get('wp_angehalten') or not wp and schutz.get('not_aus') and da:
        a = schutz['wp_angehalten'] if wp else schutz['not_aus']
        return dict(z, zustand='hand', wort='angehalten', grund='Angehalten%s' % (' von %s' % a['von'] if isinstance(a, dict) and a.get('von') else ''))
    aus = scharf is False and bool(S.get('seit') or S.get('von')) and not isinstance((g or {}).get('empfehlung'), dict)   # AUS_SICHTBAR_V1: ausgeschaltet nimmt die App den Marker weg -- es bleibt ihr Geraet (nie eingeschaltet: seit und von leer)
    if not da and scharf is True and S.get('test') and schutz.get('anlauf'):   # ANLAUF_BAND_V1: nach einem Neustart legt erst der naechste Lauf der Kette die Marker wieder an
        return dict(z, zustand='ok', grund=ANLAUF_SATZ)
    if not da and not aus:
        return z
    if scharf is not True:
        if 'unlesbar' in str(S.get('grund') or ''):
            return dict(z, zustand='hinsehen', wort='Automatik aus', grund='Die App kann ihre Einstellung nicht lesen', tun=TUN['selbst_aus'])
        if S.get('von') == 'Motor' or S.get('selbsttest'):
            return dict(z, zustand='hinsehen', wort='Automatik aus', grund='Die App hat die Automatik selbst ausgeschaltet', tun=TUN['selbst_aus'])
        return dict(z, zustand='hand', wort='Automatik aus', grund='Von Hand ausgeschaltet') if S.get('seit') or S.get('von') else z
    zu, gr = _kanal(S, g, jetzt)
    if schutz.get('anlauf') and gr and (gr.startswith('Seit ') or gr == RUECKFALL_SATZ):   # nach laengerem Stillstand ist auch der letzte Plan alt: bis zum naechsten gilt der Grundzustand; ANLAUF_ALT_V1: stand die App laenger still (Stromausfall), ist jede letzte Rueckmeldung alt -- das sagt noch nichts ueber die Geraete
        return dict(z, zustand='ok', grund=ANLAUF_SATZ)
    if zu in ('fehler', 'hinsehen'):
        t = 'fremd' if gr and gr.startswith('Ein anderes') else 'evcc' if gr == EVCC_SELBST_SATZ else 'stumm' if gr and gr.startswith('Noch keine') else 'grundzustand' if zu == 'hinsehen' else 'fehler'
        return dict(z, zustand=zu, grund=gr, tun=TUN[t])
    if gr == UNLESBAR_SATZ:
        return dict(z, zustand='ok', grund=gr)
    roh, kl = str((g or {}).get('grund') or ''), (g or {}).get('grund_klartext')
    if roh.startswith('aus von Hand'):
        return dict(z, zustand='hand', wort='von Hand aus', grund=kl or 'Von Hand ausgeschaltet')
    return dict(z, zustand='ok', gesperrt=roh.startswith('gesperrt'), grund=kl if roh.startswith('gesperrt') else None)


WUERDE = {'laden': 'w\u00fcrde jetzt laden', 'laedt': 'w\u00fcrde jetzt laden', 'senkt': 'w\u00fcrde jetzt abgesenkt', 'versorgt': 'w\u00fcrde jetzt das Haus versorgen', 'starten': None, 'anheizen': None}


def nur_zeigen(schutz):   # NUR_ZEIGEN_V1
    return isinstance(schutz.get('not_aus'), dict) and schutz['not_aus'].get('art') == 'nur_zeigen'


def lage_nz(sw, schutz, geraete, jetzt):
    """NUR_ZEIGEN_V1: wie lage_sw, aber die App stellt gerade nirgends -- das Geplante bleibt stehen (nur=True), auch an einem neuen Haus, in dem noch nichts eingeschaltet ist.
    Hat ein Mensch die Automatik eines Geraets ausgeschaltet oder die Waermepumpe eigens angehalten, bleibt das die Auskunft."""
    if not nur_zeigen(schutz):
        return lage_sw(sw, schutz, geraete, jetzt)
    z = lage_sw(sw, dict(schutz, not_aus=None), geraete, jetzt)
    return z if z['zustand'] == 'hand' else {'zustand': 'zeigt', 'wort': None, 'grund': None, 'tun': None, 'gesperrt': False, 'sw': sw, 'nur': True}


def _vorplan(alt, reihe, ab, jetzt):
    """alt = [(Stand s, {'q0': s, reihe: [kWh je Viertel]})] -> Fenster der letzten 24 h, wie sie der Plan eine Stunde vorher sah"""
    P = []
    alt = sorted((a for a in alt if isinstance(a[1].get(reihe), list)), key=lambda a: a[0])
    q = (int(jetzt) - 86400) // VIERTEL * VIERTEL
    while q < jetzt - VIERTEL:
        a = next((x for x in reversed(alt) if q - VORPLAN_ALT_S <= x[0] <= q - VORPLAN_S), None)
        if a is not None:
            i = (q - int(a[1]['q0'])) // VIERTEL
            if 0 <= i < len(a[1][reihe]):
                P.append([q, a[1][reihe][i]])
        q += VIERTEL
    return [f[:2] for f in GP.fenster(P, '', ab)]


LAEUFT_NOCH = 'L\u00e4uft noch bis '   # wie basis/geraet_satz.py (Mindestlauf)
VORPLAN_REIHE = {'waermepumpe': 'wp_el', 'heizstab': 'ohm', 'auto': 'auto'}


def bilden(modell, schutz=None, geraete=None, plan=None, roh=None, alt=(), dinge=None, vorgaenge=(), jetzt=0.0, grund_text=None):
    """modell = ANZEIGE_V1; schutz = zustand.schutz; geraete = zustand.geraete; plan = PLAN_ANZEIGE_V1; roh = attr der Plan-Datei; alt = fruehere Plaene fuer
    _vorplan; dinge = {id: GERAET_V1}; vorgaenge = Journal (neueste zuerst); grund_text(grund, sw) -> Klartext|None."""
    schutz, geraete, roh, dinge = schutz or {}, geraete or {}, roh or {}, dinge or {}
    plan = plan if isinstance(plan, dict) else {}
    pok = plan.get('ok') is True
    AB = {a.get('stellweg'): a for a in plan.get('absicht') or [] if isinstance(a, dict)} if pok else {}
    je_id = {g.get('id'): sw for sw, g in geraete.items() if isinstance(g, dict)}
    if pok and not isinstance(plan.get('geplant'), dict):   # ein Plan von vor GEPLANT_V1 (die erste Viertelstunde nach dem Einspielen): wenigstens seine Reihen
        try:
            plan = dict(plan, geplant=GP.bilden({'attr': roh}, plan.get('reihen'), None, (modell or {}).get('dinge'), jetzt))
        except Exception as e_:   # dann eben ohne Vorschau: der Zustand der Geraete steht trotzdem da
            print('baender: geplant: %s: %s' % (type(e_).__name__, e_), file=sys.stderr)
    EP, gezeigt = GP.eintraege(plan) if pok else [], []   # GEPLANT_V1: alles, was eingeplant ist
    EP = [e for e in EP if not e.get('statt') or lage_nz(e['statt'], schutz, geraete, jetzt).get('nur') is not True and lage_nz(e['statt'], schutz, geraete, jetzt)['zustand'] in ('zeigt', 'hand')]   # stellt die App das Geraet, gilt ihr eigener Lauf
    Z, erster = [], {}
    plaetze = [d.get('platz') for d in (modell or {}).get('dinge') or []]
    for d in (modell or {}).get('dinge') or []:
        p, i = d.get('platz'), d.get('id')
        if p in OHNE_ZEILE and i not in je_id or d.get('art') in ('gezeigt', 'umgebung', 'quelle') or not i:
            continue
        G = dinge.get(i)
        m = messung(d, G)
        haupt = not p or erster.setdefault(p, i) == i   # Stellweg und Plan des Platzes gehoeren dem ersten Ding dort; das zweite traegt nur seinen eigenen
        sws = [s for s in (WEGE.get(p, ()) if haupt else ()) if s in (schutz.get('stellwege') or {}) or s in geraete]
        if i in je_id and je_id[i] not in sws:
            sws.append(je_id[i])
        if m is None and not sws:
            continue
        L = sorted((lage_nz(s, schutz, geraete, jetzt) for s in sws), key=lambda x: -0.5 if x['zustand'] == 'hand' and x['wort'] == 'Automatik aus' else -1 if x.get('nur') else -RANG[x['zustand']])   # AUS_SICHTBAR_V1: ist nur einer von zwei Stellwegen aus, gilt der andere
        z = L[0] if L else {'zustand': 'zeigt', 'wort': None, 'grund': None, 'tun': None, 'gesperrt': False, 'sw': None}
        v = next((v for v in vorgaenge if v.get('sw') in sws and v.get('art') != 'test'), None)
        if z['zustand'] == 'ok' and v is not None and (v.get('folgt') is False or v.get('ok') is False) and jetzt - (sek(v.get('um')) or 0) < FOLGT_NICHT_S:
            z = dict(z, zustand='hinsehen', grund='Das Ger\u00e4t hat den letzten Befehl nicht \u00fcbernommen', tun=TUN['folgt'], sw=v.get('sw'))
        haelt, gr, wuerde = False, z['grund'], None
        if z['zustand'] == 'ok' and z['wort'] is None and any(x['sw'] == sws[0] and x['zustand'] == 'hand' and x['wort'] == 'Automatik aus' for x in L):   # TEILS_AUS_V1 (25.12.2026): Hausakku ausgeschaltet, sein Ladeziel nicht -- der gruene Haken allein sagte, es sei alles an
            z, gr = dict(z, wort='Automatik teils aus'), 'Ein Teil der Automatik ist von Hand ausgeschaltet, den Rest steuert die App weiter'
        a = AB.get(sws[0]) if sws else None
        if z.get('nur') and a:   # NUR_GRUND_V1: auch wer nur zuschaut, liest, was die App taete und warum
            w = str(a.get('wort') or '')
            if p == 'hausakku':
                wuerde = 'w\u00fcrde Strom aufheben' if (w.startswith('halten') or w.startswith('sperr')) and GT.spart(plan.get('gemeinsam'), 'hausakku') else None
            else:
                wuerde = 'w\u00fcrde gerade sperren' if w.startswith('gesperrt') else None
            if gr is None and grund_text is not None:
                gr = grund_text(a.get('grund'), sws[0])
                gr = gr and 'Nach dem Plan: ' + str(gr)   # nichts davon ist geschehen
        if z['zustand'] in ('ok', 'hinsehen') and a:
            w = str(a.get('wort') or '')
            if p == 'hausakku':
                haelt = (w.startswith('halten') or w.startswith('sperr')) and GT.spart(plan.get('gemeinsam'), 'hausakku')   # GEMEINSAM_TEXT_V1: leer oder Reserve ist kein Aufsparen
            elif p != 'zusatzakku':
                z['gesperrt'] = z['gesperrt'] or w.startswith('gesperrt')
            if gr is None:   # LAUF_GRUND_V1: laeuft das Geraet nur noch seine Mindestzeit, steht das da -- nicht, warum es jetzt nicht starten wuerde
                gr = next((k for k in ((geraete.get(s) or {}).get('grund_klartext') for s in sws if isinstance(geraete.get(s), dict)) if isinstance(k, str) and k.startswith(LAEUFT_NOCH)), None)
            if gr is None and grund_text is not None:
                gr = grund_text(a.get('grund'), sws[0])
        if z['zustand'] in ('ok', 'zeigt') and p == 'auto' and isinstance(roh.get('auto'), dict) and roh['auto'].get('angesteckt') is False:
            gr = 'Nicht angesteckt'
        # Vorschau: was der Plan fuer dieses Ding, seine Stellwege oder (beim ersten am Platz) seinen Platz nennt
        N = [e for e in EP if e.get('ding') == i or e.get('stellweg') in sws or haupt and p and e.get('platz') == p and e.get('ding') is None]
        gezeigt.extend(N)
        if z['zustand'] == 'zeigt' and not z.get('nur'):   # was die App nicht stellt, fuehrt sie auch nicht aus
            N = [e for e in N if not e.get('stellweg')]
        N = [e for e in N if e.get('stellweg') is None or (lambda x: x.get('nur') or x['zustand'] not in ('zeigt', 'hand'))(lage_nz(e['stellweg'], schutz, geraete, jetzt))]   # auch einzeln: das Ladeziel fuehrt kein Netzladen aus
        F, bedarf = [], False
        if z['zustand'] != 'hand':   # von Hand angehalten: der Plan gilt nicht
            F = GP.vereinen([f for e in N for f in e.get('fenster') or []])
            bedarf = not F and any(e.get('bedarf') for e in N)
        E, eigen = next((x['einmal'] for x in (geraete.get(s) for s in sws) if isinstance(x, dict) and isinstance(x.get('einmal'), dict)), {}) if z['zustand'] in ('ok', 'hinsehen') or z.get('nur') else {}, []
        if z['gesperrt'] or z.get('nur') and E.get('phase') != 'laeuft':   # NUR_ZEIGEN_V1: ein Lauf, der schon begonnen hat, geht zu Ende; einen neuen startet sie nicht
            E = {}
        if E.get('phase') in ('wartet', 'laeuft'):   # BAND_EINMAL_V1: die App hat den Lauf uebernommen -> genau ihr Start und Ende, kein anderer guter Zeitpunkt daneben
            von, bis = sek(E.get('geplant') if E['phase'] == 'wartet' else E.get('start')), sek(E.get('geplant_ende'))
            if von is not None and bis is not None and von < bis and (pok or E['phase'] == 'laeuft'):
                eigen = [[int(von), int(bis), 'laeuft']]
            gr = next((x.get('grund_klartext') for x in (geraete.get(s) for s in sws) if isinstance(x, dict) and x.get('einmal') is E), None) or gr   # was das Geraet gerade haelt, geht vor dem Satz aus dem Plan -- auch im Lauf (GRUND_LAUF_V1), sonst steht dort noch die geplante Startzeit
            if E['phase'] == 'wartet':
                if E.get('unbereit'):
                    z.update(zustand='hinsehen', wort='nicht startbereit', tun='Programm w\u00e4hlen, T\u00fcr schlie\u00dfen und Fernstart am Ger\u00e4t einschalten.')
                elif z['zustand'] == 'ok':
                    z['wort'] = 'geplant %s\u2013%s' % tuple(dt.datetime.fromtimestamp(x).strftime('%H:%M') for x in eigen[0][:2]) if eigen else 'wartet auf den Start'
            F = eigen or [f for f in F if f[2] != 'starten' and E['phase'] == 'wartet']   # im Popup angemeldet: bis die App ihren Start nennt, der aus dem Plan
        V = next((x for x in (geraete.get(s) for s in sws) if isinstance(x, dict) and isinstance(x.get('empfehlung'), dict)), None) if z['zustand'] in ('ok', 'zeigt') else None
        an_ = any(isinstance(x, dict) and x.get('angemeldet') is True and GP.falten(n_) in GP._namen(d) for n_, x in (roh.get('geraete') or {}).items())
        if V and not an_ and all(f[2] == 'starten' for f in F):   # EMPFEHLUNG_PLAN_V1: 'Nur empfehlen' -- der gute Zeitpunkt zum Selbststarten; ein angemeldeter Lauf geht vor
            von, bis = sek(V['empfehlung'].get('start')), sek(V['empfehlung'].get('ende'))
            if von is not None and bis is not None and von < bis and bis > jetzt:
                gr = V.get('grund_klartext') or gr
                z['wort'] = 'beste Startzeit %s' % dt.datetime.fromtimestamp(von).strftime('%H:%M')
                F = [[int(von), int(bis), 'starten']] if pok else []
        if z.get('nur') and E:
            z['wort'] = 'l\u00e4uft'
        elif z.get('nur'):   # NUR_ZEIGEN_V1: was sie jetzt taete
            f_ = next((f for f in F if f[0] <= jetzt < f[1]), None)
            z['wort'] = z['wort'] or (WUERDE.get(f_[2], 'w\u00fcrde jetzt laden' if p in ('hausakku', 'zusatzakku', 'auto') else 'w\u00fcrde jetzt laufen') if f_ else wuerde)
        gg = [x for x in vorgaenge if x.get('sw') in sws and x.get('art') != 'test'][:LETZTE]
        vp = _vorplan(alt, VORPLAN_REIHE[p], 0.02, jetzt) if p in VORPLAN_REIHE and haupt else []
        hand = [x['sw'] for x in L if x['wort'] == 'Automatik aus']
        Z.append({'id': i, 'name': (NAME.get(p) if plaetze.count(p) < 2 else None) or name_klar((G or {}).get('name') or d.get('name') or d.get('text') or i)[:60], 'platz': p, 'sw': sws, 'mess': m,
                  'schalter': handschalter(((G or {}).get('schutz') or {}).get('freigabe')) if z['wort'] == 'von Hand aus' else None,
                  'zustand': z['zustand'], 'wort': z['wort'], 'gesperrt': bool(z['gesperrt']), 'haelt': haelt, 'grund': gr,
                  'folge': 'Die App kann es gerade nicht steuern.' if z['zustand'] == 'fehler' else None, 'tun': z['tun'],
                  'plan': [f for f in F if f[1] > jetzt], 'bedarf': bool(bedarf and not F), 'erwartet': erwartung(G) if bedarf and not F else None, 'voraus_fehlt': voraus_fehlt(G), 'vorplan': vp, 'hand': hand, 'nur': bool(z.get('nur')),
                  'letzte': [{'um': int(sek(x.get('um')) or 0), 'satz': x.get('satz'), 'grund': x.get('grund')} for x in gg],
                  **({'fuellungen': 2} if F and any(e.get('fuellungen') == 2 for e in N) else {})})   # HOLZ_ZWEI_V1
    for e in EP:   # eingeplant, aber keine Zeile: sie bekommt eine
        if any(e is x for x in gezeigt) or e.get('vorschlag') or not e.get('fenster'):
            continue
        sw = e.get('stellweg')
        z = lage_nz(sw, schutz, geraete, jetzt) if sw else {'zustand': 'zeigt', 'wort': None, 'grund': None, 'tun': None, 'gesperrt': False}
        if sw and z['zustand'] in ('zeigt', 'hand') and not z.get('nur'):
            continue
        i = str(e.get('ding') or sw or 'plan_%s' % (e.get('platz') or e.get('name')))
        alt_ = next((x for x in Z if x['id'] == i), None)
        if alt_ is not None:
            alt_['plan'] = GP.vereinen(alt_['plan'] + e['fenster'])
            if e.get('fuellungen') == 2: alt_['fuellungen'] = 2
            continue
        Z.append({'id': i, 'name': (NAME.get(e.get('platz')) if e.get('ding') is None else None) or _wie(e.get('name') or i)[:60], 'platz': e.get('platz'), 'sw': [sw] if sw else [],
                  'mess': None, 'schalter': None, 'zustand': z['zustand'], 'wort': z['wort'], 'gesperrt': bool(z['gesperrt']), 'haelt': False, 'grund': z['grund'], 'folge': None, 'tun': z['tun'],
                  'plan': [f for f in e['fenster'] if f[1] > jetzt], 'bedarf': False, 'erwartet': None, 'voraus_fehlt': False, 'vorplan': [], 'hand': [], 'nur': bool(z.get('nur')), 'letzte': [], **({'fuellungen': 2} if e.get('fuellungen') == 2 else {})})   # HOLZ_ZWEI_V1
    n = {z['id']: k for k, z in enumerate(Z)}
    Z.sort(key=lambda z: (FOLGE.index(z['platz']) if z['platz'] in FOLGE else len(FOLGE) + (0 if z['sw'] else 1), n[z['id']]))
    F_, H_ = [z for z in Z if z['zustand'] == 'fehler'], [z for z in Z if z['zustand'] == 'hinsehen']
    wp_ = any(z['platz'] == 'waermepumpe' and z['sw'] for z in Z)
    if nur_zeigen(schutz):
        lage = {'art': 'zeigt', 'text': 'Nur Anzeige, es wird nichts geschaltet', 'tun': None,
                'folge': 'Die B\u00e4nder zeigen, was die App tun w\u00fcrde.' if pok else 'Gerade gibt es noch keinen aktuellen Plan. Die App rechnet alle 15 Minuten neu.'}
    elif F_:
        lage = {'art': 'fehler', 'text': '%s reagiert nicht' % F_[0]['name'] if len(F_) == 1 else '%d Ger\u00e4te reagieren nicht' % len(F_), 'folge': F_[0]['grund'] if len(F_) == 1 else None,
                'tun': F_[0]['tun']}
    elif schutz.get('not_aus'):
        lage = {'art': 'hand', 'text': 'Steuerung angehalten', 'tun': None,
                'folge': 'Die Ger\u00e4te bleiben im Grundzustand, bis du sie wieder einschaltest.' + (' Die W\u00e4rmepumpe folgt weiter dem Plan.' if wp_ and not schutz.get('wp_angehalten') else '')}
    elif schutz.get('fehler'):
        lage = {'art': 'hinsehen', 'text': 'Die App kann ihre Einstellungen nicht lesen', 'folge': None, 'tun': 'Die App neu starten. Bleibt es so, unter \u201eF\u00fcr Fachleute\u201c das Protokoll herunterladen.'}
    elif not pok:
        lage = {'art': 'hinsehen', 'text': 'Kein aktueller Plan', 'folge': 'Die Ger\u00e4te gehen von selbst in den Grundzustand.', 'tun': 'Die App rechnet alle 15 Minuten neu. Bleibt es so, hilft \u201eF\u00fcr Fachleute\u201c weiter.'}
    elif H_:
        lage = {'art': 'hinsehen', 'text': '%s: bitte hinsehen' % H_[0]['name'] if len(H_) == 1 else '%d Ger\u00e4te: bitte hinsehen' % len(H_), 'folge': H_[0]['grund'] if len(H_) == 1 else None, 'tun': H_[0]['tun']}
    elif schutz.get('wp_angehalten') and wp_:
        lage = {'art': 'hand', 'text': 'W\u00e4rmepumpe %s' % next(z['wort'] for z in Z if z['platz'] == 'waermepumpe' and z['sw']), 'folge': 'Alles andere folgt weiter dem Plan.', 'tun': None}
    else:
        lage = {'art': 'ok', 'text': 'Alles in Ordnung', 'folge': None, 'tun': None}
    return {'fassung': FASSUNG, 'stand': int(jetzt), 'lage': lage, 'plan': {'ok': pok, 'um': plan.get('um'), 'grund': None if pok else plan.get('grund')}, 'zeilen': Z}


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/baender_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import os
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'baender', name)


if __name__ == '__main__':
    sys.exit(__getattr__('selbsttest')() if '--selbsttest' in sys.argv else 2)
