# -*- coding: ascii -*-
"""basis.baender -- BAENDER_V1 (22.12.2026, Nutzer 22.12.: "das Ganze unter dem Dashboard ist noch viel zu schwierig zu verstehen", "hilfreich waere immer
eine Rueckschau, ein aktueller Stand und eine Vorschau", "mit moeglichst wenig Text").

Je Geraet EINE Zeile mit einem Zeitband. Dieses Modul sagt, was nur die App weiss: welche Geraete es gibt, womit ihr Verlauf gemessen wird (Entities des
Anzeige-Modells), was der Plan vorsieht, was er eine Stunde vorher vorsah, ob sie die App steuert, und ob etwas nicht stimmt -- mit Folge und Abhilfe.
Den gemessenen Verlauf holt die Seite selbst aus Home Assistant (wie das Diagramm darueber).
  bilden(...) -> {fassung, stand, lage {art, text, folge, tun}, plan {ok, grund, um}, zeilen [...]}, rein, ohne Dateien und ohne Netz.
  zeile: {id, name, platz, sw [Stellwege], mess {...}|null, zustand, wort|null, gesperrt, haelt, grund|null, folge|null, tun|null,
          plan [[von, bis, was]], vorplan [[von, bis]], hand [Stellwege mit ausgeschalteter Automatik],
          letzte [{um, satz, grund}] (was die App zuletzt stellte, neueste zuerst)}
  zustand: ok (steuert, alles gut) | hinsehen | fehler | hand (ein Mensch hat die Automatik angehalten) | zeigt (die App steuert dieses Geraet nicht)
  was: laeuft | laedt | versorgt | anheizen (Bitte an den Menschen) | starten (guter Zeitpunkt, den ein Mensch nutzt)
Zeiten in Sekunden seit 1970. Liest nur; steuert nichts."""
import datetime as dt
import math
import re
import sys

try:
    from basis.geraet_satz import name_klar   # NAME_KLAR_V1
except ImportError:   # direkt aufgerufen
    from geraet_satz import name_klar

FASSUNG = 'BAENDER_V1'
VIERTEL = 900
KANAL_ALT_S = 45 * 60        # so alt darf die letzte Rueckmeldung eines Treibers sein (wie zeitstrahl.py PA_KANAL_MAX_S)
FOLGT_NICHT_S = 2 * 3600     # so lange steht ein nicht uebernommener Befehl als Hinweis da
LETZTE = 4                   # so viele Handlungen der App stehen je Geraet dabei
VORPLAN_S = 3600             # "geplant war" = was der Plan eine Stunde vorher vorsah
VORPLAN_ALT_S = 3 * 3600
AN_W = 50.0                  # ab dieser Leistung laeuft ein Geraet
ABGAS_C = 80.0               # wie zeitstrahl.js: ohne die Vorlage "Holz brennt" gilt der Kessel ab dieser Abgastemperatur als an
LOHNT_EUR = 0.05             # erst ab diesem Vorteil nennt die Seite einen guten Zeitpunkt
NAME = {'hausakku': 'Hausakku', 'zusatzakku': 'Zusatzakku', 'auto': 'Auto', 'waermepumpe': 'W\u00e4rmepumpe', 'heizstab': 'Heizstab', 'holzkessel': 'Holz',
        'solarthermie': 'Solarthermie', 'haus': 'Heizung Haus', 'nebengebaeude': 'Heizung Nebengeb\u00e4ude'}
FOLGE = ('hausakku', 'zusatzakku', 'waermepumpe', 'heizstab', 'auto', 'holzkessel', 'solarthermie', 'haus', 'nebengebaeude')
WEGE = {'hausakku': ('hausakku', 'ladeziel'), 'zusatzakku': ('d2',), 'auto': ('evcc_rahmen', 'auto'), 'waermepumpe': ('sg_ready',), 'haus': ('heizkurve',),
        'nebengebaeude': ('heizkurve_ng',)}
OHNE_ZEILE = ('netz', 'pv', 'pv_zusatzakku', 'puffer', 'warmwasser', 'aussen', 'heizraum')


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


def _falten(s):
    s = str(s).lower()
    for a, b in (('\u00e4', 'ae'), ('\u00f6', 'oe'), ('\u00fc', 'ue'), ('\u00df', 'ss')):
        s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]', '', s)


def fenster(P, was, ab=0.5, bis=None):
    """[[t, Wert], ...] im Viertelraster -> [[von, bis, was], ...] der zusammenhaengenden Viertel ab der Schwelle"""
    out = []
    W = [(zahl(p[0]), zahl(p[1])) for p in (P if isinstance(P, list) else []) if isinstance(p, (list, tuple)) and len(p) == 2]
    for t, v in sorted(x for x in W if x[0] is not None and x[1] is not None):   # REIHENFOLGE_V1: der Plan nennt die Viertel des Zusatzakkus in der Folge, in der er sie vergeben hat
        if v < ab or (bis is not None and t >= bis):
            continue
        if out and t <= out[-1][1] + 1:
            out[-1][1] = int(t) + VIERTEL
        else:
            out.append([int(t), int(t) + VIERTEL, was])
    return out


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


def messung(d, G=None):
    """womit misst man, ob dieses Ding laeuft? -> {art: 'an'|'watt'|'grad'|'akku', ...} oder None"""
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
        return {'art': 'an', 'e': r('brennt')} if r('brennt') else {'art': 'grad', 'e': r('abgas_c'), 'ab': ABGAS_C} if r('abgas_c') else None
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
        return 'fehler', 'Seit %s keine R\u00fcckmeldung' % (dt.datetime.fromtimestamp(t).strftime('%H:%M') + ' Uhr' if t is not None else 'dem Start')
    if st.startswith('OK'):
        return 'ok', None
    if st.startswith('RUECKFALL') or st.startswith('RUECKZUG'):
        return 'hinsehen', 'Die App hat es vorsorglich in den Grundzustand gestellt'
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
    if not da:
        return z
    if scharf is not True:
        if 'unlesbar' in str(S.get('grund') or ''):
            return dict(z, zustand='hinsehen', wort='Automatik aus', grund='Die App kann ihre Einstellung nicht lesen', tun=TUN['selbst_aus'])
        if S.get('von') == 'Motor' or S.get('selbsttest'):
            return dict(z, zustand='hinsehen', wort='Automatik aus', grund='Die App hat die Automatik selbst ausgeschaltet', tun=TUN['selbst_aus'])
        return dict(z, zustand='hand', wort='Automatik aus', grund='Von Hand ausgeschaltet') if S.get('seit') or S.get('von') else z
    zu, gr = _kanal(S, g, jetzt)
    if zu in ('fehler', 'hinsehen'):
        t = 'fremd' if gr and gr.startswith('Ein anderes') else 'stumm' if gr and gr.startswith('Noch keine') else 'grundzustand' if zu == 'hinsehen' else 'fehler'
        return dict(z, zustand=zu, grund=gr, tun=TUN[t])
    roh, kl = str((g or {}).get('grund') or ''), (g or {}).get('grund_klartext')
    if roh.startswith('aus von Hand'):
        return dict(z, zustand='hand', wort='von Hand aus', grund=kl or 'Von Hand ausgeschaltet')
    return dict(z, zustand='ok', gesperrt=roh.startswith('gesperrt'), grund=kl if roh.startswith('gesperrt') else None)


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
    return [f[:2] for f in fenster(P, '', ab)]


VORPLAN_REIHE = {'waermepumpe': 'wp_el', 'heizstab': 'ohm', 'auto': 'auto'}


def bilden(modell, schutz=None, geraete=None, plan=None, roh=None, alt=(), dinge=None, vorgaenge=(), jetzt=0.0, grund_text=None):
    """modell = ANZEIGE_V1; schutz = zustand.schutz; geraete = zustand.geraete; plan = PLAN_ANZEIGE_V1; roh = attr der Plan-Datei; alt = fruehere Plaene fuer
    _vorplan; dinge = {id: GERAET_V1}; vorgaenge = Journal (neueste zuerst); grund_text(grund, sw) -> Klartext|None."""
    schutz, geraete, roh, dinge = schutz or {}, geraete or {}, roh or {}, dinge or {}
    plan = plan if isinstance(plan, dict) else {}
    pok = plan.get('ok') is True
    R = {r['name']: r.get('punkte') for r in plan.get('reihen') or [] if isinstance(r, dict) and isinstance(r.get('name'), str)} if pok else {}
    AB = {a.get('stellweg'): a for a in plan.get('absicht') or [] if isinstance(a, dict)} if pok else {}
    je_id = {g.get('id'): sw for sw, g in geraete.items() if isinstance(g, dict)}
    Z, erster = [], {}
    plaetze = [d.get('platz') for d in (modell or {}).get('dinge') or []]
    for d in (modell or {}).get('dinge') or []:
        p, i = d.get('platz'), d.get('id')
        if p in OHNE_ZEILE or d.get('art') in ('gezeigt', 'umgebung', 'quelle') or not i:
            continue
        G = dinge.get(i)
        m = messung(d, G)
        haupt = not p or erster.setdefault(p, i) == i   # Stellweg und Plan des Platzes gehoeren dem ersten Ding dort; das zweite traegt nur seinen eigenen
        sws = [s for s in (WEGE.get(p, ()) if haupt else ()) if s in (schutz.get('stellwege') or {}) or s in geraete]
        if i in je_id and je_id[i] not in sws:
            sws.append(je_id[i])
        if m is None and not sws:
            continue
        L = sorted((lage_sw(s, schutz, geraete, jetzt) for s in sws), key=lambda x: -RANG[x['zustand']])
        z = L[0] if L else {'zustand': 'zeigt', 'wort': None, 'grund': None, 'tun': None, 'gesperrt': False, 'sw': None}
        v = next((v for v in vorgaenge if v.get('sw') in sws and v.get('art') != 'test'), None)
        if z['zustand'] == 'ok' and v is not None and (v.get('folgt') is False or v.get('ok') is False) and jetzt - (sek(v.get('um')) or 0) < FOLGT_NICHT_S:
            z = dict(z, zustand='hinsehen', grund='Das Ger\u00e4t hat den letzten Befehl nicht \u00fcbernommen', tun=TUN['folgt'], sw=v.get('sw'))
        haelt, gr = False, z['grund']
        a = AB.get(sws[0]) if sws else None
        if z['zustand'] in ('ok', 'hinsehen') and a:
            w = str(a.get('wort') or '')
            if p == 'hausakku':
                haelt = w.startswith('halten') or w.startswith('sperr')
            elif p != 'zusatzakku':
                z['gesperrt'] = z['gesperrt'] or w.startswith('gesperrt')
            if gr is None and grund_text is not None:
                gr = grund_text(a.get('grund'), sws[0])
        if z['zustand'] in ('ok', 'zeigt') and p == 'auto' and isinstance(roh.get('auto'), dict) and roh['auto'].get('angesteckt') is False:
            gr = 'Nicht angesteckt'
        # Vorschau
        F = []
        if not haupt or z['zustand'] == 'hand':
            F = []   # von Hand angehalten: der Plan gilt nicht
        elif p == 'waermepumpe':
            F = fenster(R.get('wp_laeuft'), 'laeuft') or fenster(R.get('wp'), 'laeuft', 0.05)
        elif p == 'heizstab':
            F = fenster(R.get('heizstab'), 'laeuft', 0.05)
        elif p == 'auto':
            F = fenster(R.get('auto'), 'laedt', 0.05)
        elif p == 'solarthermie':
            F = fenster(R.get('solar'), 'laeuft')
        elif p == 'holzkessel':
            F = fenster(R.get('holz'), 'anheizen')
        elif p == 'zusatzakku' and isinstance(roh.get('delta2'), dict):
            F = fenster([[sek(x), 1] for x in roh['delta2'].get('viertel') or [] if sek(x) is not None and sek(x) + VIERTEL > jetzt], 'versorgt')
        else:
            H = next((x for n, x in (roh.get('geraete') or {}).items() if isinstance(x, dict) and _falten(n) in (_falten(i), _falten(d.get('name') or d.get('text')))), None)
            if H and pok:
                von, bis = sek(H.get('start')), sek(H.get('ende'))
                if von is not None and bis is not None and von < bis and bis > jetzt:
                    if H.get('angemeldet') is True:
                        F = [[int(von), int(bis), 'laeuft']]
                    elif (zahl(H.get('ersparnis_eur')) or 0) >= LOHNT_EUR:
                        F = [[int(von), int(bis), 'starten']]
        gg = [x for x in vorgaenge if x.get('sw') in sws and x.get('art') != 'test'][:LETZTE]
        vp = _vorplan(alt, VORPLAN_REIHE[p], 0.02, jetzt) if p in VORPLAN_REIHE and haupt else []
        hand = [x['sw'] for x in L if x['wort'] == 'Automatik aus']
        Z.append({'id': i, 'name': (NAME.get(p) if plaetze.count(p) < 2 else None) or name_klar((G or {}).get('name') or d.get('name') or d.get('text') or i)[:60], 'platz': p, 'sw': sws, 'mess': m,
                  'schalter': handschalter(((G or {}).get('schutz') or {}).get('freigabe')) if z['wort'] == 'von Hand aus' else None,
                  'zustand': z['zustand'], 'wort': z['wort'], 'gesperrt': bool(z['gesperrt']), 'haelt': haelt, 'grund': gr,
                  'folge': 'Die App kann es gerade nicht steuern.' if z['zustand'] == 'fehler' else None, 'tun': z['tun'],
                  'plan': [f for f in F if f[1] > jetzt], 'vorplan': vp, 'hand': hand,
                  'letzte': [{'um': int(sek(x.get('um')) or 0), 'satz': x.get('satz'), 'grund': x.get('grund')} for x in gg]})
    n = {z['id']: k for k, z in enumerate(Z)}
    Z.sort(key=lambda z: (FOLGE.index(z['platz']) if z['platz'] in FOLGE else len(FOLGE) + (0 if z['sw'] else 1), n[z['id']]))
    F_, H_ = [z for z in Z if z['zustand'] == 'fehler'], [z for z in Z if z['zustand'] == 'hinsehen']
    wp_ = any(z['platz'] == 'waermepumpe' and z['sw'] for z in Z)
    if F_:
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
    B = lambda **k: bilden(**dict(dict(modell=M, schutz=S, geraete=G, plan=P, roh=roh, alt=alt, dinge={'bad': bad}, jetzt=J, grund_text=lambda g, s: 'Klar: %s' % g), **k))
    b = B()
    z = {x['id']: x for x in b['zeilen']}
    ck([x['id'] for x in b['zeilen']] == ['akku', 'd2', 'wp', 'auto', 'holz', 'bad', 'geschirrspueler'], 'Reihenfolge; ohne Netz und ohne ein Ding, das weder misst noch stellt %s' % list(z))
    ck(b['lage']['art'] == 'ok' and z['wp']['zustand'] == 'ok' and z['wp']['gesperrt'] and z['wp']['grund'] == 'Klar: kein X', 'alles gut, die WP gesperrt mit Grund')
    ck(z['wp']['plan'] == [[q + 900, q + 2700, 'laeuft'], [q + 3600, q + 4500, 'laeuft']], 'Vorschau: zusammenhaengende Viertel, getrennte Laeufe getrennt')
    ck(z['wp']['vorplan'] == [[q - 2700, q - 1800]], 'geplant war: nur der Plan, der mindestens eine Stunde vorher galt %s' % z['wp']['vorplan'])
    ck(z['akku']['haelt'] and z['akku']['mess']['art'] == 'akku' and z['d2']['plan'] == [[q + 7200, q + 9000, 'versorgt']], 'Akkus: haelt zurueck, Vorschau ohne vergangene Viertel')
    ck(z['bad']['zustand'] == 'hand' and z['bad']['wort'] == 'von Hand aus' and z['bad']['name'] == 'Bad-Heizk\u00f6rper' and z['bad']['mess'] == {'art': 'an', 'e': ['switch.b']}, 'von Hand aus ist kein Fehler; Name mit Umlaut')
    ck(z['holz']['plan'][0][2] == 'anheizen' and z['holz']['mess']['art'] == 'grad' and z['holz']['zustand'] == 'zeigt', 'Holz: Bitte an den Menschen')
    ck(z['geschirrspueler']['plan'] == [[q + 900, q + 9000, 'starten']] and z['auto']['grund'] == 'Nicht angesteckt', 'Haushaltsgeraet: guter Zeitpunkt; Auto nicht angesteckt')
    ck(fenster([[q + 900, 9.0], [q, 9.0], [q + 5400, 9.0], [q + 1800, 9.0], [q + 1800, 'x']], 'versorgt') == [[q, q + 2700, 'versorgt'], [q + 5400, q + 6300, 'versorgt']], 'REIHENFOLGE_V1: Viertel in beliebiger Folge ergeben dieselben Fenster')
    r2 = dict(roh, geraete={'Geschirrsp\u00fcler': dict(roh['geraete']['Geschirrsp\u00fcler'], ersparnis_eur=0.0)})
    ck({x['id']: x for x in B(roh=r2)['zeilen']}['geschirrspueler']['plan'] == [], 'ohne Vorteil kein Vorschlag')
    st = lambda n, **k: dict(S, stellwege=dict(S['stellwege'], **{n: sw(**k)}))
    x = B(schutz=st('d2', kanal=kan(a=3600)))
    ck(x['lage']['art'] == 'fehler' and x['lage']['text'] == 'Zusatzakku reagiert nicht' and x['lage']['tun'], 'alte Rueckmeldung: Fehler mit Abhilfe')
    x = B(schutz=st('ladeziel', kanal=kan('FEHLER: kaputt')))
    ck({y['id']: y for y in x['zeilen']}['akku']['zustand'] == 'fehler', 'der schlechtere von zwei Stellwegen zaehlt')
    x = B(schutz=st('d2', kanal=kan('RUECKFALL: x')))
    ck(x['lage']['art'] == 'hinsehen' and 'Zusatzakku' in x['lage']['text'], 'Rueckfall: hinsehen')
    x = {y['id']: y for y in B(schutz=st('d2', scharf=False, von='Anna', seit='x'))['zeilen']}['d2']
    ck(x['zustand'] == 'hand' and x['wort'] == 'Automatik aus' and x['hand'] == ['d2'], 'Automatik von Hand aus')
    x = B(schutz=st('d2', scharf=False, von='Motor', seit='x'))
    ck(x['lage']['art'] == 'hinsehen', 'die App hat selbst ausgeschaltet: hinsehen')
    ck(B(schutz=dict(S, not_aus={'von': 'Anna'}))['lage']['text'] == 'Steuerung angehalten', 'Not-Aus')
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
    ck(x['lage']['text'] == 'Kein aktueller Plan' and all(not y['plan'] for y in x['zeilen'] if y['id'] != 'd2'), 'ohne Plan keine Vorschau')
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
    ck(bilden(None, jetzt=J)['zeilen'] == [] and bilden({'dinge': [{}]}, plan={'ok': True, 'reihen': [{}]}, jetzt=J)['zeilen'] == [], 'leere und kaputte Eingaben')
    print('SELBSTTEST %s: %d Pruefungen, %d Fehler' % (FASSUNG, len(f), f.count(False)))
    return 1 if False in f else 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
