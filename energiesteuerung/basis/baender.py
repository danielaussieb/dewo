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
    if st.startswith('FEHLER') and 'nicht lesbar' in st or 'STOPP' in st:
        return 'fehler', 'Home Assistant bekommt gerade keine Werte von diesem Ger\u00e4t' if 'nicht lesbar' in st else 'Ein anderes Programm verstellt dieses Ger\u00e4t'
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
       'fremd': 'In Home Assistant eine Automation suchen, die dieses Ger\u00e4t auch schaltet, und sie ausschalten.',
       'grundzustand': 'Meist l\u00f6st es sich von selbst. Bleibt es so, das Ger\u00e4t pr\u00fcfen.',
       'stumm': 'Bis zu einer halben Stunde warten. Bleibt es so, die App neu starten.',
       'folgt': 'Pr\u00fcfen, ob das Ger\u00e4t erreichbar ist und ob es jemand von Hand verstellt hat.',
       'selbst_aus': 'Ursache ansehen und die Automatik dann wieder einschalten.'}


ANLAUF_SATZ = 'Die App ist gerade neu gestartet und \u00fcbernimmt in wenigen Minuten wieder'   # ANLAUF_BAND_V1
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
        t = 'fremd' if gr and gr.startswith('Ein anderes') else 'stumm' if gr and gr.startswith('Noch keine') else 'grundzustand' if zu == 'hinsehen' else 'fehler'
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
        haelt, gr = False, z['grund']
        if z['zustand'] == 'ok' and z['wort'] is None and any(x['sw'] == sws[0] and x['zustand'] == 'hand' and x['wort'] == 'Automatik aus' for x in L):   # TEILS_AUS_V1 (25.12.2026): Hausakku ausgeschaltet, sein Ladeziel nicht -- der gruene Haken allein sagte, es sei alles an
            z, gr = dict(z, wort='Automatik teils aus'), 'Ein Teil der Automatik ist von Hand ausgeschaltet, den Rest steuert die App weiter'
        a = AB.get(sws[0]) if sws else None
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
            z['wort'] = z['wort'] or (WUERDE.get(f_[2], 'w\u00fcrde jetzt laden' if p in ('hausakku', 'zusatzakku', 'auto') else 'w\u00fcrde jetzt laufen') if f_ else None)
        gg = [x for x in vorgaenge if x.get('sw') in sws and x.get('art') != 'test'][:LETZTE]
        vp = _vorplan(alt, VORPLAN_REIHE[p], 0.02, jetzt) if p in VORPLAN_REIHE and haupt else []
        hand = [x['sw'] for x in L if x['wort'] == 'Automatik aus']
        Z.append({'id': i, 'name': (NAME.get(p) if plaetze.count(p) < 2 else None) or name_klar((G or {}).get('name') or d.get('name') or d.get('text') or i)[:60], 'platz': p, 'sw': sws, 'mess': m,
                  'schalter': handschalter(((G or {}).get('schutz') or {}).get('freigabe')) if z['wort'] == 'von Hand aus' else None,
                  'zustand': z['zustand'], 'wort': z['wort'], 'gesperrt': bool(z['gesperrt']), 'haelt': haelt, 'grund': gr,
                  'folge': 'Die App kann es gerade nicht steuern.' if z['zustand'] == 'fehler' else None, 'tun': z['tun'],
                  'plan': [f for f in F if f[1] > jetzt], 'bedarf': bool(bedarf and not F), 'erwartet': erwartung(G) if bedarf and not F else None, 'voraus_fehlt': voraus_fehlt(G), 'vorplan': vp, 'hand': hand, 'nur': bool(z.get('nur')),
                  'letzte': [{'um': int(sek(x.get('um')) or 0), 'satz': x.get('satz'), 'grund': x.get('grund')} for x in gg]})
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
            continue
        Z.append({'id': i, 'name': (NAME.get(e.get('platz')) if e.get('ding') is None else None) or _wie(e.get('name') or i)[:60], 'platz': e.get('platz'), 'sw': [sw] if sw else [],
                  'mess': None, 'schalter': None, 'zustand': z['zustand'], 'wort': z['wort'], 'gesperrt': bool(z['gesperrt']), 'haelt': False, 'grund': z['grund'], 'folge': None, 'tun': z['tun'],
                  'plan': [f for f in e['fenster'] if f[1] > jetzt], 'bedarf': False, 'erwartet': None, 'voraus_fehlt': False, 'vorplan': [], 'hand': [], 'nur': bool(z.get('nur')), 'letzte': []})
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


# ---------------- Selbsttest ----------------
def selbsttest():
    f = []

    def ck(b, t):
        f.append(bool(b))
        print('  %s %s' % ('ok  ' if b else 'FEHL', t))
    J = 1797932880.0   # 22.12.2026 10:48
    ck(handschalter({'entity': 'input_boolean.x', 'op': '==', 'wert': 'on'}) == 'input_boolean.x' and handschalter({'alle': [{'entity': 'sensor.t'}, {'entity': 'switch.y'}]}) == 'switch.y'
       and handschalter({'entity': 'sensor.t'}) is None and handschalter(None) is None, 'Schalter von Hand: aus der Freigabe, nur echte Schalter')
    iso = lambda t: dt.datetime.fromtimestamp(t).astimezone().isoformat()
    ding = lambda i, p, art='waermeerzeuger', **r: {'id': i, 'platz': p, 'art': art, 'text': i, 'name': None, 'rollen': {k: {'entity_id': v} for k, v in r.items()}}
    M = {'dinge': [ding('netz', 'netz', 'quelle', w='sensor.n'), ding('akku', 'hausakku', 'stromspeicher', lade_w='sensor.l', entlade_w='sensor.e', soc='sensor.s'),
                   ding('d2', 'zusatzakku', 'stromspeicher', netto_w='sensor.d'), ding('wp', 'waermepumpe', laeuft='binary_sensor.v'), ding('holz', 'holzkessel', abgas_c='sensor.a'),
                   ding('geschirrspueler', None, 'verbraucher', w='sensor.g'), ding('bad', None, 'verbraucher'), ding('leer', None, 'verbraucher'),
                   ding('auto', 'auto', 'stromspeicher', lade_kw='sensor.kw')]}
    bad = {'name': 'Bad-Heizkoerper', 'schalten': {'art': 'schalter', 'kontakte': [{'entity': 'switch.b'}]}}
    kan = lambda st='OK: x', a=60: {'status': st, 'stand': iso(J - a)}
    sw = lambda **k: dict({'scharf': True, 'marker': True, 'kanal': kan()}, **k)
    S = {'not_aus': None, 'wp_angehalten': None, 'stellwege': {'hausakku': sw(), 'ladeziel': sw(), 'd2': sw(), 'sg_ready': sw(), 'ding_bad': sw()}}
    G = {'ding_bad': dict(kan(), id='bad', scharf=True, grund='aus von Hand: Schalter aus', grund_klartext='Steuerung von Hand aus'), 'sg_ready': dict(kan(), id='wp', scharf=True, art='wp', grund='Ruhe')}
    q = int(J) // 900 * 900
    P = {'ok': True, 'um': 'x', 'reihen': [{'name': 'wp_laeuft', 'punkte': [[q, 0], [q + 900, 1], [q + 1800, 1], [q + 2700, 0], [q + 3600, 1]]}, {'name': 'holz', 'punkte': [[q, 1.0]]}],
         'absicht': [{'stellweg': 'hausakku', 'wort': 'halten', 'grund': 'roh'}, {'stellweg': 'sg_ready', 'wort': 'gesperrt', 'grund': 'kein X'}]}
    roh = {'delta2': {'viertel': [iso(q - 900), iso(q + 7200), iso(q + 8100)]}, 'auto': {'angesteckt': False},
           'geraete': {'Geschirrsp\u00fcler': {'start': iso(q + 900), 'ende': iso(q + 9000), 'angemeldet': False, 'ersparnis_eur': 0.2}}}
    alt = [(J - 7200, {'q0': q - 7200, 'wp_el': [0, 0, 0, 0, 0.4, 0.4, 0, 0]}), (J - 1800, {'q0': q - 1800, 'wp_el': [0.4] * 8})]
    def B(**k):
        k = dict(dict(modell=M, schutz=S, geraete=G, plan=P, roh=roh, alt=alt, dinge={'bad': bad}, jetzt=J, grund_text=lambda g, s: 'Klar: %s' % g), **k)
        if k['plan'].get('ok') and 'geplant' not in k['plan']:   # wie zeitstrahl.py
            k['plan'] = dict(k['plan'], geplant=GP.bilden({'attr': k['roh']}, k['plan']['reihen'], k.pop('absicht', None), k['modell']['dinge'], k['jetzt']))
        return bilden(**{a_: b_ for a_, b_ in k.items() if a_ != 'absicht'})
    b = B()
    z = {x['id']: x for x in b['zeilen']}
    ck([x['id'] for x in b['zeilen']] == ['akku', 'd2', 'wp', 'auto', 'holz', 'bad', 'geschirrspueler'], 'Reihenfolge; ohne Netz und ohne ein Ding, das weder misst noch stellt %s' % list(z))
    ck(b['lage']['art'] == 'ok' and z['wp']['zustand'] == 'ok' and z['wp']['gesperrt'] and z['wp']['grund'] == 'Klar: kein X', 'alles gut, die WP gesperrt mit Grund')
    ck([next(x_ for x_ in B(geraete=dict(G, sg_ready=dict(G['sg_ready'], grund_klartext=t_)))['zeilen'] if x_['id'] == 'wp')['grund'] for t_ in ('L\u00e4uft noch bis 11:05 Uhr (Mindestlaufzeit)', 'Startet in ein bis zwei Minuten', None)]
       == ['L\u00e4uft noch bis 11:05 Uhr (Mindestlaufzeit)', 'Klar: kein X', 'Klar: kein X'], 'LAUF_GRUND_V1: im Mindestlauf steht, bis wann sie laeuft')
    ck(z['wp']['plan'] == [[q + 900, q + 2700, 'laeuft'], [q + 3600, q + 4500, 'laeuft']], 'Vorschau: zusammenhaengende Viertel, getrennte Laeufe getrennt')
    ck(z['wp']['vorplan'] == [[q - 2700, q - 1800]], 'geplant war: nur der Plan, der mindestens eine Stunde vorher galt %s' % z['wp']['vorplan'])
    fs_ = lambda **k: messung({'rollen': {}, 'art': 'verbraucher'}, {'leistung': {'w': 2000, 'messung': 'sensor.w'}, 'schalten': dict({'art': 'fernstart', 'status': {'entity': 'sensor.st', 'laeuft': ['spuelt']}}, **k)})
    ck(fs_() == {'art': 'watt', 'e': ['sensor.w'], 'ab': 50.0, 'zustand': {'e': 'sensor.st', 'an': ['spuelt']}}, 'STATUS_LAEUFT_V1: der Status des Geraets steht neben der Leistung')
    ck(fs_(status={'entity': 'sensor.st'})['zustand']['an'] == list(FS_LAEUFT) and all('zustand' not in fs_(**k_) for k_ in ({'status': None}, {'status': {}}, {'status': {'entity': 'x'}}, {'art': 'schalter'})), 'STATUS_LAEUFT_V1: Vorgabe der Zustaende; ohne Status wie bisher')
    ck(messung({'rollen': {}}, {'schalten': {'art': 'fernstart', 'status': {'entity': 'sensor.st'}}})['e'] == [], 'STATUS_LAEUFT_V1: ohne Leistungsmessung zaehlt der Status allein')
    ck(messung({'rollen': {}}, {'schalten': None, 'leistung': {'messung': 'sensor.w'}}) == {'art': 'watt', 'e': ['sensor.w'], 'ab': 50.0}, 'STATUS_LAEUFT_V1: ein Geraet ohne Schaltweg')
    ck([next(x_ for x_ in B(plan=dict(P, gemeinsam={'status': st_, 'geraete': {'hausakku': {'weil': {'art': a_}}}}))['zeilen'] if x_['id'] == 'akku')['haelt'] for st_, a_ in (('OK', 'leer'), ('OK', 'spaeter_teurer'), ('RUECKFALL', 'leer'))] == [False, True, True], 'GEMEINSAM_TEXT_V1: spart Strom auf steht nur da, wo das der Grund ist')
    ck(z['akku']['haelt'] and z['akku']['mess']['art'] == 'akku' and z['d2']['plan'] == [[q + 7200, q + 9000, 'versorgt']], 'Akkus: haelt zurueck, Vorschau ohne vergangene Viertel')
    ck(z['bad']['zustand'] == 'hand' and z['bad']['wort'] == 'von Hand aus' and z['bad']['name'] == 'Bad-Heizk\u00f6rper' and z['bad']['mess'] == {'art': 'an', 'e': ['switch.b']}, 'von Hand aus ist kein Fehler; Name mit Umlaut')
    ck(z['holz']['plan'][0][2] == 'anheizen' and z['holz']['mess']['art'] == 'grad' and z['holz']['zustand'] == 'zeigt', 'Holz: Bitte an den Menschen')
    ck(z['geschirrspueler']['plan'] == [[q + 900, q + 9000, 'starten']] and z['auto']['grund'] == 'Nicht angesteckt', 'Haushaltsgeraet: guter Zeitpunkt; Auto nicht angesteckt')
    def spk(E_, _P=P, _R=roh, _B={}, **k):   # noqa: B006
        g_ = dict(dict(kan(), id='geschirrspueler', scharf=True, grund='wartet auf den Start 12:00', grund_klartext='Wartet auf den Start um 12:00 Uhr', einmal=E_), **k)
        return next(x_ for x_ in B(geraete=dict(G, ding_g=g_), plan=_P, roh=_R, **_B)['zeilen'] if x_['id'] == 'geschirrspueler')
    ve_ = {'start': iso(q + 5400), 'ende': iso(q + 12600)}
    v_ = [spk(None, scharf=s_, empfehlung=e_, grund='x', grund_klartext='Beste Startzeit') for s_, e_ in ((False, ve_), (True, ve_), (False, None), (False, {'start': 'x', 'ende': None}))]
    ck([x_['plan'] for x_ in v_] == [[[q + 5400, q + 12600, 'starten']]] * 2 + [[[q + 900, q + 9000, 'starten']]] * 2 and v_[0]['wort'] == 'beste Startzeit %s' % dt.datetime.fromtimestamp(q + 5400).strftime('%H:%M')
       and v_[0]['grund'] == 'Beste Startzeit' and v_[0]['zustand'] in ('ok', 'zeigt') and v_[2]['wort'] is None, 'EMPFEHLUNG_PLAN_V1 Nur empfehlen: der gute Zeitpunkt, mit Uhrzeit in der Zeile %s' % [(x_['zustand'], x_['wort'], x_['plan']) for x_ in v_])
    ra_ = dict(roh, geraete=dict((n_, dict(x_, angemeldet=True)) for n_, x_ in roh['geraete'].items()))
    ck(spk(None, scharf=False, empfehlung=ve_, _R=ra_)['plan'] == [[q + 900, q + 9000, 'laeuft']], 'EMPFEHLUNG_PLAN_V1 im Popup angemeldet geht vor')
    wa_ = {'phase': 'wartet', 'geplant': iso(q + 4500), 'geplant_ende': iso(q + 14100)}
    r_ = [spk(x_) for x_ in (wa_, dict(wa_, phase='laeuft', start=iso(q - 900)), dict(wa_, geplant=None, geplant_ende=None), dict(wa_, phase='fertig'), dict(wa_, geplant_ende='x'))]
    uhr_ = 'geplant %s\u2013%s' % tuple(dt.datetime.fromtimestamp(x_).strftime('%H:%M') for x_ in (q + 4500, q + 14100))
    ck([x_['plan'] for x_ in r_] == [[[q + 4500, q + 14100, 'laeuft']], [[q - 900, q + 14100, 'laeuft']], [], [[q + 900, q + 9000, 'starten']], []]
       and [x_['wort'] for x_ in r_] == [uhr_, None, 'wartet auf den Start', None, 'wartet auf den Start'] and r_[0]['zustand'] == 'ok',
       'BAND_EINMAL_V1 von der App uebernommen: genau ihr Lauf von Start bis Ende, mit Uhrzeit in der Zeile, kein anderer guter Zeitpunkt daneben %s' % [(x_['plan'], x_['wort']) for x_ in r_])
    nb_ = {'schutz': dict(S, not_aus={'von': 'Anna', 'art': 'nur_zeigen'})}
    r_ = [spk(x_, _B=nb_) for x_ in (dict(wa_, phase='laeuft', start=iso(q - 900)), wa_)]
    ck([(x_['plan'], x_['wort'], x_['nur']) for x_ in r_] == [([[q - 900, q + 14100, 'laeuft']], 'l\u00e4uft', True), ([[q + 900, q + 9000, 'starten']], None, True)],
       'NUR_ZEIGEN_V1 ein begonnener Lauf steht als Lauf da, ein wartender nur als guter Zeitpunkt %s' % [(x_['plan'], x_['wort']) for x_ in r_])
    pa_ = dict(P, absicht=P['absicht'] + [{'stellweg': 'ding_g', 'wort': 'aus', 'grund': 'Plansatz'}])
    ck(spk(wa_, _P=pa_)['grund'] == 'Wartet auf den Start um 12:00 Uhr', 'BAND_EINMAL_V1 der Grund des Geraets geht vor dem Satz aus dem Plan')
    ck(spk(dict(wa_, phase='laeuft', start=iso(q - 900)), _P=pa_, grund='laeuft seit 11:00', grund_klartext='L\u00e4uft seit 11:00 Uhr')['grund'] == 'L\u00e4uft seit 11:00 Uhr', 'GRUND_LAUF_V1 im Lauf steht, seit wann es laeuft, nicht mehr die geplante Startzeit')
    u_ = spk(dict(wa_, unbereit=iso(J)), _P=pa_)
    ck((u_['zustand'], u_['wort'], bool(u_['tun'])) == ('hinsehen', 'nicht startbereit', True), 'BAND_EINMAL_V1 nicht startbereit: bitte hinsehen, mit Abhilfe')
    g_ = spk(wa_, grund='gesperrt: X')
    ck(g_['wort'] is None and [q + 4500, q + 14100, 'laeuft'] not in g_['plan'], 'BAND_EINMAL_V1 gesperrt: kein geplanter Lauf')
    ck(spk(wa_, _P={'ok': False})['plan'] == [], 'BAND_EINMAL_V1 ohne aktuellen Plan kein Band')
    rA = dict(roh, geraete={'Geschirrsp\u00fcler': dict(roh['geraete']['Geschirrsp\u00fcler'], angemeldet=True)})
    ck(spk(dict(wa_, geplant=None), _R=rA)['plan'] == [[q + 900, q + 9000, 'laeuft']], 'BAND_EINMAL_V1 im Popup angemeldet, noch keine Zeit am Geraet: das Fenster des Plans')
    ck(spk(wa_, **{'scharf': False})['plan'] != [[q + 4500, q + 14100, 'laeuft']], 'BAND_EINMAL_V1 Automatik aus: kein geplanter Lauf')
    r2 = dict(roh, geraete={'Geschirrsp\u00fcler': dict(roh['geraete']['Geschirrsp\u00fcler'], ersparnis_eur=0.0)})
    ck({x['id']: x for x in B(roh=r2)['zeilen']}['geschirrspueler']['plan'] == [], 'ohne Vorteil kein Vorschlag')
    st = lambda n, **k: dict(S, stellwege=dict(S['stellwege'], **{n: sw(**k)}))
    x = [{y['id']: y for y in B(schutz=dict(st('d2', kanal=k_), anlauf=True))['zeilen']}['d2'] for k_ in (kan(a=3600), kan('FEHLER: x'))]
    ck([(y['zustand'], y['grund'] == ANLAUF_SATZ) for y in x] == [('ok', True), ('fehler', False)], 'ANLAUF_ALT_V1 nach langem Stillstand rot nur, was seit dem Start wirklich scheitert %s' % [(y['zustand'], y['grund']) for y in x])
    x = [{y['id']: y for y in B(schutz=st('d2', kanal=dict(kan('FEHLER: Geraet nicht lesbar: x'), **({'unlesbar_seit': dt.datetime.fromtimestamp(J - s_).astimezone().isoformat()} if s_ else {}))))['zeilen']}['d2']
         for s_ in (120, UNLESBAR_S, None)]
    ck([(y['zustand'], y['grund'] == UNLESBAR_SATZ) for y in x] == [('ok', True), ('fehler', False), ('fehler', False)], 'UNLESBAR_SEIT_V1 nach einem Neustart kurz ohne Werte: kein Fehler; laenger oder ohne Beginn schon %s' % x)
    x = [{y['id']: y for y in B(schutz=dict(st('d2', kanal=kan('RUECKFALL: Absicht alt')), anlauf=a_))['zeilen']}['d2'] for a_ in (True, False)]
    ck([(y['zustand'], y['grund'] == ANLAUF_SATZ) for y in x] == [('ok', True), ('hinsehen', False)], 'ANLAUF_ALT_V1 nach einem Stromausfall ist der letzte Plan alt: kein Hinweis, bis der naechste da ist %s' % x)
    x = B(schutz=st('d2', kanal=kan(a=3600)))
    ck(x['lage']['art'] == 'fehler' and x['lage']['text'] == 'Zusatzakku reagiert nicht' and x['lage']['tun'], 'alte Rueckmeldung: Fehler mit Abhilfe')
    x = B(schutz=st('ladeziel', kanal=kan('FEHLER: kaputt')))
    ck({y['id']: y for y in x['zeilen']}['akku']['zustand'] == 'fehler', 'der schlechtere von zwei Stellwegen zaehlt')
    x = B(schutz=st('d2', kanal=kan('RUECKFALL: x')))
    ck(x['lage']['art'] == 'hinsehen' and 'Zusatzakku' in x['lage']['text'], 'Rueckfall: hinsehen')
    x = {y['id']: y for y in B(schutz=st('d2', scharf=False, von='Anna', seit='x'))['zeilen']}['d2']
    ck(x['zustand'] == 'hand' and x['wort'] == 'Automatik aus' and x['hand'] == ['d2'], 'Automatik von Hand aus')
    x = [{y['id']: y for y in B(schutz=st('d2', scharf=False, marker=False, von=v_, seit=s_))['zeilen']}['d2'] for v_, s_ in (('Anna', 'x'), ('Motor', 'x'), (None, None))]
    y_ = {y['id']: y for y in B(schutz=st('ladeziel', scharf=False, marker=False, von='Anna', seit='x'))['zeilen']}['akku']
    ck(y_['zustand'] == 'ok' and y_['wort'] is None and y_['hand'] == ['ladeziel'], 'AUS_SICHTBAR_V1 nur das Ladeziel aus: der Hausakku folgt weiter dem Plan %s' % [y_['zustand'], y_['wort'], y_['hand']])
    ck([(y['zustand'], y['wort']) for y in x] == [('hand', 'Automatik aus'), ('hinsehen', 'Automatik aus'), ('zeigt', None)], 'AUS_SICHTBAR_V1 ausgeschaltet, Marker weg: Automatik aus; nie eingeschaltet: nur gezeigt %s' % [(y['zustand'], y['wort']) for y in x])
    x = [{y['id']: y for y in B(schutz=S_)['zeilen']}['akku'] for S_ in (st('hausakku', scharf=False, marker=False, von='Anna', seit='x'), S)]
    ck((x[0]['zustand'], x[0]['wort'], x[0]['hand']) == ('ok', 'Automatik teils aus', ['hausakku']) and 'teils' not in str(x[1]['wort']), 'TEILS_AUS_V1 Hausakku aus, Ladeziel an: teils aus %s' % [(y['zustand'], y['wort'], y['hand']) for y in x])
    x = [{y['id']: y for y in B(schutz=dict(st('d2', scharf=True, marker=False, test=t_), anlauf=a_))['zeilen']}['d2'] for t_, a_ in (('2026-12-01', True), ('2026-12-01', False), (None, True))]
    ck([(y['zustand'], y['grund']) for y in x] == [('ok', ANLAUF_SATZ), ('zeigt', None), ('zeigt', None)], 'ANLAUF_BAND_V1 gleich nach dem Neustart bleibt es ein Geraet der App, spaeter oder ohne Test nicht %s' % [(y['zustand'], y['grund']) for y in x])
    x = B(schutz=st('d2', scharf=False, von='Motor', seit='x'))
    ck(x['lage']['art'] == 'hinsehen', 'die App hat selbst ausgeschaltet: hinsehen')
    ck(B(schutz=dict(S, not_aus={'von': 'Anna'}))['lage']['text'] == 'Steuerung angehalten', 'Not-Aus')
    nz_, ok_ = dict(S, not_aus={'von': 'Anna', 'art': 'nur_zeigen'}), B(schutz=S)   # NUR_ZEIGEN_V1
    n1, o1 = B(schutz=nz_), {y['id']: y for y in ok_['zeilen']}
    m1 = {y['id']: y for y in n1['zeilen']}
    ck(n1['lage']['art'] == 'zeigt' and n1['lage']['text'] == 'Nur Anzeige, es wird nichts geschaltet' and {i_: y['plan'] for i_, y in m1.items() if y['nur']} == {i_: o1[i_]['plan'] for i_, y in m1.items() if y['nur']}
       and any(y['nur'] and y['plan'] for y in m1.values()) and not any(y['zustand'] in ('ok', 'hinsehen', 'fehler') for y in m1.values()), 'NUR_ZEIGEN_V1 alles Geplante bleibt stehen, nichts gilt als gesteuert (%s)' % [(i_, y['zustand'], y['wort'], len(y['plan'])) for i_, y in m1.items()])
    leer_ = dict(nz_, stellwege={k_: dict(v_, scharf=False, seit=None, von=None, marker=False) for k_, v_ in S['stellwege'].items()})
    n2 = {y['id']: y for y in B(schutz=leer_, geraete={})['zeilen']}
    ck(all(n2[i_]['plan'] == y['plan'] for i_, y in m1.items() if y['nur'] and y['sw'] and i_ in n2) and any(y['nur'] and y['plan'] for y in n2.values()), 'NUR_ZEIGEN_V1 auch am neuen Haus, in dem noch nichts eingeschaltet ist (%s)' % [(i_, y['nur'], len(y['plan'])) for i_, y in n2.items()])
    a_ = {y['id']: y for y in B(schutz=dict(st('ladeziel', scharf=False, marker=False, von='Anna', seit='x'), not_aus=nz_['not_aus']))['zeilen']}['akku']
    ck(a_['nur'] and a_['wort'] != 'Automatik aus' and a_['hand'] == ['ladeziel'], 'NUR_ZEIGEN_V1 nur das Ladeziel aus: der Hausakku zeigt weiter seinen Plan %s' % [a_['zustand'], a_['wort'], a_['hand']])
    n3 = {y['id']: y for y in B(schutz=dict(nz_, wp_angehalten={'von': 'Anna'}))['zeilen']}
    ck(n3['wp']['zustand'] == 'hand' and n3['wp']['plan'] == [], 'NUR_ZEIGEN_V1 eigens angehalten bleibt angehalten')
    x = {y['id']: y for y in B(schutz=dict(S, wp_angehalten={'von': 'Anna'}))['zeilen']}
    ck(x['wp']['wort'] == 'angehalten' and x['d2']['zustand'] == 'ok', 'nur die WP angehalten')
    def hl(um=3600, **h):   # WP_STEHT_V1
        x_ = B(schutz=dict(S, wp_angehalten={'von': 'Anna', 'seit': iso(J - um)}, wp_haelt=dict({'kann': True, 'wie': 'aus', 'warum': None, 'steht': None, 'wartet': False}, **h)))
        y_ = {y['id']: y for y in x_['zeilen']}['wp']
        return y_['zustand'], y_['wort'], x_['lage']['art'], x_['lage']['text']
    ck([hl(), hl(steht=True)] == [('hand', 'angehalten', 'hand', 'W\u00e4rmepumpe angehalten')] * 2, 'WP_STEHT_V1: sie steht oder die App weiss es nicht: angehalten')
    ck(hl(steht=True, wie='tiefer') == ('hand', 'abgesenkt', 'hand', 'W\u00e4rmepumpe abgesenkt'), 'WP_STEHT_V1: nur abgesenkt heisst nicht angehalten')
    ck([hl(steht=False, wartet=True), hl(60, steht=False)] == [('hand', 'wird angehalten', 'hand', 'W\u00e4rmepumpe wird angehalten')] * 2, 'WP_STEHT_V1: im Mindestlauf und kurz nach dem Druecken: wird angehalten (%s)' % (hl(steht=False, wartet=True),))
    ck(hl(60, steht=False, warum='Y.')[:3] == ('hinsehen', 'nicht angehalten', 'hinsehen'), 'WP_STEHT_V1: ein bekannter Grund steht gleich da')
    ck([hl(steht=False)[:3], hl(kann=False, warum='X.')[:3]] == [('hinsehen', 'nicht angehalten', 'hinsehen'), ('hinsehen', 'l\u00e4uft weiter', 'hinsehen')], 'WP_STEHT_V1: sie steht nicht: nie angehalten')
    x = B(plan={'ok': False, 'grund': 'alt'})
    ck(x['lage']['text'] == 'Kein aktueller Plan' and all(not y['plan'] for y in x['zeilen']), 'ohne Plan keine Vorschau')
    x = B(vorgaenge=[{'sw': 'd2', 'art': 'test', 'folgt': False, 'um': iso(J - 60)}, {'sw': 'd2', 'art': 'regelung', 'folgt': False, 'ok': True, 'um': iso(J - 600)}])
    ck(x['lage']['art'] == 'hinsehen' and B(vorgaenge=[{'sw': 'd2', 'art': 'regelung', 'folgt': False, 'um': iso(J - 9000)}])['lage']['art'] == 'ok', 'folgt nicht: hinsehen, aber nicht ewig; Tests zaehlen nicht')
    x = bilden(M, {}, {}, P, jetzt=J)
    ck(x['lage']['art'] == 'ok' and all(y['zustand'] == 'zeigt' for y in x['zeilen']), 'ein Haus, in dem die App noch nichts stellt')
    x = B(schutz=st('d2', kanal=None))
    ck(x['lage']['art'] == 'hinsehen' and 'Zusatzakku' in x['lage']['text'], 'nach Plan, aber nie gemeldet: hinsehen, nie "alles in Ordnung"')
    ck(B(schutz=st('d2', scharf=False, grund='scharf-Datei unlesbar'))['lage']['art'] == 'hinsehen' and B(schutz=dict(S, fehler='x'))['lage']['art'] == 'hinsehen', 'Einstellungen unlesbar: hinsehen')
    x = B(schutz=dict(S, wp_angehalten={'von': 'Anna'}))
    ck(x['lage']['text'] == 'W\u00e4rmepumpe angehalten' and {y['id']: y for y in x['zeilen']}['wp']['plan'] == [], 'WP angehalten: steht oben, kein Plan im Band')
    ck(B(schutz=dict(S, not_aus={'von': 'Anna'}))['lage']['folge'].endswith('folgt weiter dem Plan.'), 'Not-Aus nimmt die WP aus')
    ck(B(schutz=dict(st('sg_ready', kanal=kan('FEHLER: x')), not_aus={'von': 'A'}), geraete={})['lage']['art'] == 'fehler', 'ein Fehler der WP steht vor dem Not-Aus')
    M2 = {'dinge': M['dinge'] + [dict(ding('zoe', 'auto', 'stromspeicher', lade_kw='sensor.kw2'), name='Zoe'), ding('wp2', 'waermepumpe', laeuft='binary_sensor.v2'), ding('akku3', None, 'stromspeicher', netto_w='sensor.n3')]}
    x = {y['id']: y for y in B(modell=M2)['zeilen']}
    ck(x['zoe']['name'] == 'Zoe' and x['wp2']['plan'] == [] and x['wp2']['sw'] == [] and x['wp']['plan'] and x['wp']['name'] != x['wp2']['name'] and x['akku3']['mess']['art'] == 'akku', 'zwei am selben Platz: eigene Namen, der Plan nur beim ersten; dritter Akku')
    # GEPLANT_V1: nichts Eingeplantes fehlt
    zl = lambda a, b_, w, **z_: {'ab': iso(q + a * 900), 'bis': iso(q + b_ * 900), 'wort': w, 'zusatz': z_}
    ab_ = lambda **k: {'stellwege': {a_: {'status': 'OK', 'zeilen': b_} for a_, b_ in k.items()}}
    gn = dict(kan(), id='leer', scharf=True, grund='x')
    x = {y['id']: y for y in B(absicht=ab_(ding_leer=[zl(4, 8, 'gern')]), geraete=dict(G, ding_leer=gn))['zeilen']}
    ck(x['leer']['plan'] == [[q + 3600, q + 7200, 'laeuft']] and x['leer']['sw'] == ['ding_leer'], 'GEPLANT_V1: ein neues Geraet ohne Messung und ohne eigene Regel hier steht mit seinem Fenster da')
    x = {y['id']: y for y in B(absicht=ab_(ding_fremd=[zl(4, 8, 'gern')]), geraete=dict(G, ding_fremd=dict(gn, id='nicht_im_modell')))['zeilen']}
    ck(x['ding_fremd']['plan'] == [[q + 3600, q + 7200, 'laeuft']] and x['ding_fremd']['zustand'] == 'ok' and x['ding_fremd']['name'] == 'Fremd', 'GEPLANT_V1: auch ein Stellweg, den das Modell nicht kennt, bekommt eine Zeile')
    x = {y['id']: y for y in B(absicht=ab_(ding_leer=[zl(4, 8, 'gern')], ding_bad=[zl(4, 8, 'gern')]))['zeilen']}
    ck('leer' not in x and x['bad']['plan'] == [], 'GEPLANT_V1: was die App nicht stellt oder von Hand aus ist, ist nicht eingeplant')
    x = {y['id']: y for y in B(absicht=ab_(ding_leer=[zl(0, 2, 'gern')]), geraete=dict(G, ding_leer=gn))['zeilen']}
    ck(x['leer']['bedarf'] and not x['leer']['plan'] and not x['wp']['bedarf'], 'GEPLANT_V1: entscheidet die App jedes Viertel neu, sagt die Zeile es statt eine Uhrzeit zu erfinden')
    ck(x['leer']['erwartet'] is None and all('erwartet' in y for y in x.values()), 'PUMPE_ERWARTET_V1: ohne bekannte Temperaturen bleibt der allgemeine Satz')
    wv_ = lambda **k_: next(y_ for y_ in B(absicht=ab_(ding_leer=[zl(0, 2, 'gern')]), geraete=dict(G, ding_leer=gn), dinge={'leer': dict({'vorlage': 'ww_waermepumpe', 'schalten': {'art': 'betriebsart'}}, **k_)})['zeilen'] if y_['id'] == 'leer')['voraus_fehlt']
    ck(wv_() is True and wv_(wasser={'liter': 300}) is False and wv_(vorlage='pool_entfeuchter') is False and wv_(schalten={'art': 'empfehlung'}) is False and x['leer']['voraus_fehlt'] is False,
       'VORAUS_FEHLT_V1: nur die Warmwasser-Waermepumpe ohne Angaben zum Speicher')
    import json, os
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'anlage', 'katalog.json'), encoding='utf-8') as fh_:
        pu_ = json.load(fh_)['geraete_vorlagen']['umwaelzpumpe']['vorschlag']
    y = next(y_ for y_ in B(absicht=ab_(ding_leer=[zl(0, 2, 'frei')]), geraete=dict(G, ding_leer=gn), dinge={'leer': pu_})['zeilen'] if y_['id'] == 'leer')   # vt_09 sagt ihr immer 'frei'
    ck(y['bedarf'] and 'unter 52' in y['erwartet'] and 'mindestens 5 Grad' in y['erwartet'], 'PUMPE_ERWARTET_V1: die Zeile sagt, bei welchen Temperaturen sie laeuft: %s' % ascii(y['erwartet']))
    for an_, soll in ((True, [[q + 3600, q + 7200, 'laeuft']]), (False, [[q, q + 9000, 'laeuft']])):
        x = {y['id']: y for y in B(absicht=ab_(ding_leer=[zl(4, 8, 'gern')]), geraete=dict(G, ding_leer=dict(gn, scharf=an_)), roh={'buchung': {'leer': {'von': iso(q), 'bis': iso(q + 9000)}}})['zeilen']}
        ck(x['leer']['plan'] == soll, 'GEPLANT_V1: Lauf der App vor der Buchung; stellt sie das Geraet nicht, gilt die Buchung (%s)' % an_)
    x = {y['id']: y for y in bilden(M, S, G, {k: v for k, v in P.items() if k != 'geplant'}, jetzt=J)['zeilen']}
    ck('geplant' not in P and x['wp']['plan'][0] == [q + 900, q + 2700, 'laeuft'], 'GEPLANT_V1: ein Plan von vor dem Einspielen zeigt wenigstens seine Reihen')
    M3 = {'dinge': [y for y in M['dinge'] if y['id'] != 'holz']}
    x = {y['id']: y for y in B(modell=M3)['zeilen']}
    ck(x['plan_holzkessel']['name'] == 'Holz' and x['plan_holzkessel']['plan'][0][2] == 'anheizen' and 'plan_geschirrspueler' not in x, 'GEPLANT_V1: geplantes Holz ohne Messung am Kessel bekommt eine Zeile')
    hk_ = lambda **R_: messung({'platz': 'holzkessel', 'rollen': {k_: w_ if isinstance(w_, dict) else {'entity_id': w_} for k_, w_ in R_.items()}})   # KESSEL_V1
    ck(hk_(abgas_c='sensor.a', brennt='binary_sensor.b')['art'] == 'grad' and hk_(brennt='binary_sensor.b') == {'art': 'an', 'e': ['binary_sensor.b']}
       and hk_(abgas_c='sensor.a', brennt={'entity_id': 'binary_sensor.v', 'ableitung': True})['e'] == ['binary_sensor.v'] and hk_(kessel_c='sensor.k') is None,
       'KESSEL_V1: die Vorlage des Standorts, sonst die Abgastemperatur, sonst der Zustand, den der Kessel meldet')
    M4 = {'dinge': M['dinge'] + [ding('bwwp', 'warmwasser')]}
    x = {y['id']: y for y in B(modell=M4, absicht=ab_(ding_bwwp=[zl(4, 8, 'gern')]), geraete=dict(G, ding_bwwp=dict(gn, id='bwwp')))['zeilen']}
    ck(x['bwwp']['plan'] == [[q + 3600, q + 7200, 'laeuft']], 'GEPLANT_V1: ein gestelltes Geraet am Warmwasser hat eine Zeile')
    x = {y['id']: y for y in B(plan=dict(P, reihen=P['reihen'] + [{'name': 'auto', 'punkte': [[q, 11.0]]}, {'name': 'ladepunkt_1', 'titel': 'Kwauto', 'punkte': [[q, 0]]}, {'name': 'ladepunkt_2', 'titel': 'Garage', 'punkte': [[q + 900, 11.0]]}]),
                                modell={'dinge': [dict(y, rollen={'lade_kw': {'entity_id': 'sensor.evcc_kwauto_power'}}) if y['id'] == 'auto' else y for y in M['dinge']]})['zeilen']}
    ck(x['auto']['plan'] == [] and x['plan_Garage']['name'] == 'Garage' and x['plan_Garage']['plan'] == [[q + 900, q + 1800, 'laedt']], 'GEPLANT_V1: das Auto am zweiten Ladepunkt hat seine eigene Zeile')
    x = {y['id']: y for y in B(plan=dict(P, reihen=P['reihen'] + [{'name': 'auto', 'punkte': [[q, 11.0]]}, {'name': 'ladepunkt_1', 'titel': 'Kwauto', 'punkte': [[q, 0]]}, {'name': 'ladepunkt_2', 'titel': 'Garage', 'punkte': [[q + 900, 11.0]]}]),
                                modell={'dinge': [dict(y, rollen={'lade_kw': {'entity_id': 'sensor.evcc_kwauto_power'}}) if y['id'] == 'auto' else y for y in M['dinge']]
                                        + [{'id': 'wb2', 'art': 'verbraucher', 'platz': None, 'text': 'Wallbox Garage', 'rollen': {'w': {'entity_id': 'sensor.evcc_garage_charge_power'}}}]})['zeilen']}
    ck('plan_Garage' not in x and x['wb2']['name'] == 'Wallbox Garage' and x['wb2']['plan'] == [[q + 900, q + 1800, 'laedt']] and x['wb2']['mess'], 'WALLBOX_MESSUNG_V1: die zweite Wallbox mit eigener Messung steht einmal da, mit Verlauf und Fahrplan')
    ck(bilden(None, jetzt=J)['zeilen'] == [] and bilden({'dinge': [{}]}, plan={'ok': True, 'reihen': [{}]}, jetzt=J)['zeilen'] == [], 'leere und kaputte Eingaben')
    print('SELBSTTEST %s: %d Pruefungen, %d Fehler' % (FASSUNG, len(f), f.count(False)))
    return 1 if False in f else 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
