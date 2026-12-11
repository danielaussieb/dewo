#!/usr/bin/env python
# gen24_soc_set.py - setzt min/max-SOC der Batterie DIREKT in der Gen24-Config
# (dasselbe Verfahren, mit dem batcontrol schreibt: POST-Delta auf /api/config/batteries,
# Kontrolle ueber das writeSuccess-Array der Antwort + Nachlesen + HA-Sync).
# SICHERHEIT: Dry-Run default; Guards min 0-60 / max 20-100 / min<max; schreibt NUR die
# uebergebenen Keys; verifiziert durch erneutes GET; synct danach input_number.gen24_soc_*
# in HA (damit floor/deckel_effektiv sofort stimmen, nicht erst beim 06:20-Poller).
# Aufruf:  ~/wp/bin/python ~/gen24_soc_set.py --max 80            (Dry-Run: zeigt Plan)
#          ~/wp/bin/python ~/gen24_soc_set.py --max 80 --apply
#          ~/wp/bin/python ~/gen24_soc_set.py --min 30 --apply    (Winter)
#          ~/wp/bin/python ~/gen24_soc_set.py --min 5 --max 100 --apply  (alles frei)
# ~/.wp_env: HASS_URL HASS_TOKEN GEN24_PASSWORD [GEN24_USER GEN24_HOST]
# HINWEIS batcontrol: bei "Charge from Grid"-Ereignissen schreibt batcontrol diese Keys
# mit SEINEN Fenster-Werten (5/100) - Drift wird vom taeglichen Poller sichtbar gemacht
# (quelle-Attribut im Modell). Nach Winter-Netzlade-Naechten ggf. neu setzen.
# SOCSYNC_V1 (03.09.2026, Div. 150): der Gen24 uebernimmt einen POST asynchron - die Nachlese
#   liest bis NACHLESE_MAX mal mit Pause, bevor 'weicht ab' gilt; und der HA-Spiegel
#   input_number.gen24_soc_min/max folgt IMMER dem Nachgelesenen, auch im Zweig 'Nichts zu tun'.
#   Ohne beides lief deckel_manager im Kreis (Hand-Adoption gegen einen veralteten Spiegel).

import os, sys, time, datetime as dt

sys.path.append(os.path.expanduser('~'))
from basis import gen24, ha, zugang
# ROLLEN_KL_V1 (10.11.2026, e1011f, OPTIMIEREN 4 Schritt 3 = Zielbild E1): Entity-Namen ueber Rollen aus ~/anlage; Verhalten gleich.
from basis import anlage as basis_anlage   # ROLLEN_KL_V1 (nur B)
def _rolle(schluessel):   # ROLLEN_KL_V1 (nur B): Schluessel -> entity_id aus ~/anlage; Rolle fehlt am Standort -> eine Entity, die es nicht gibt (Lesen scheitert wie bei einem toten Sensor)
    try:   # ROLLEN_KL_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_KL_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_KL_V1 (nur B)
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLEN_KL_V1 (nur B)

VERSION = 'SOCSYNC_V1'   # GEN24_SOC_SET_V2 (b1510e): Zugang/HA/Digest aus ~/basis; die Kennung SOCSYNC_V1 bleibt (deckel_manager liest die Ausgabe)
NACHLESE_MAX = 5          # Leseversuche nach dem POST
NACHLESE_PAUSE_S = 1.0    # Pause dazwischen
DRY = '--apply' not in sys.argv
ARGS = sys.argv[1:]

def arg(name):
    if name in ARGS and ARGS.index(name) + 1 < len(ARGS):
        try:
            return float(ARGS[ARGS.index(name) + 1])
        except ValueError:
            raise SystemExit('ABBRUCH: %s braucht eine Zahl.' % name)
    return None

NEU_MIN = arg('--min'); NEU_MAX = arg('--max')
if NEU_MIN is None and NEU_MAX is None:
    raise SystemExit('Aufruf: gen24_soc_set.py [--min N] [--max N] [--apply]')
if NEU_MIN is not None and not (0 <= NEU_MIN <= 60):
    raise SystemExit('ABBRUCH: --min muss 0-60 sein (Guard).')
if NEU_MAX is not None and not (20 <= NEU_MAX <= 100):
    raise SystemExit('ABBRUCH: --max muss 20-100 sein (Guard).')

E = zugang.umgebung()
G = gen24.aus_umgebung(E, timeout=12)
HA = ha.HA(*zugang.ha_zugang(env=E), timeout=15)

def digest(method, path, payload=None):
    return G.anfrage(method, path, payload)

def ha_sync(neu_min, neu_max):
    """HA-Spiegel = Nachgelesenes. Ein Fehler ist rc 2 (Gen24 ist dann trotzdem gesetzt)."""
    for ent, val in ((_rolle('regler.gen24_soc_min'), neu_min), (_rolle('regler.gen24_soc_max'), neu_max)):
        status, _ = HA.roh('/api/services/input_number/set_value', {'entity_id': ent, 'value': val})
        print('  HA-Sync %s = %.0f -> HTTP %d' % (ent, val, status))
        if status >= 400:
            print('WARNUNG: HA-Sync fehlgeschlagen (HTTP %d) - Gen24 ist gesetzt, Spiegel nicht.' % status)
            sys.exit(2)

def main():
    print('== gen24_soc_set %s  %s  %s ==' % (dt.datetime.now().strftime('%d.%m. %H:%M'),
                                          'DRY-RUN' if DRY else 'APPLY', VERSION))
    if digest('GET', '/api/commands/Login').status_code != 200:
        raise SystemExit('ABBRUCH: Login fehlgeschlagen.')
    r = digest('GET', '/api/config/batteries')
    if r.status_code != 200:
        raise SystemExit('ABBRUCH: Config nicht lesbar (HTTP %d).' % r.status_code)
    j = r.json()
    ist_min = float(j.get('BAT_M0_SOC_MIN')); ist_max = float(j.get('BAT_M0_SOC_MAX'))
    ziel_min = NEU_MIN if NEU_MIN is not None else ist_min
    ziel_max = NEU_MAX if NEU_MAX is not None else ist_max
    print('IST:  min %.0f / max %.0f (MODE %s)' % (ist_min, ist_max, j.get('BAT_M0_SOC_MODE')))
    print('ZIEL: min %.0f / max %.0f' % (ziel_min, ziel_max))
    if ziel_min >= ziel_max:
        raise SystemExit('ABBRUCH: min >= max (Guard).')
    if ziel_min == ist_min and ziel_max == ist_max:
        if not DRY:
            ha_sync(ist_min, ist_max)   # SOCSYNC_V1: der Spiegel folgt dem Gen24
        print('Nichts zu tun - Werte stehen schon so%s.' % ('' if DRY else ', Spiegel nachgezogen'))
        return
    if DRY:
        print('DRY-RUN. Mit --apply schreiben.'); return

    delta = {'BAT_M0_SOC_MODE': 'manual'}
    if NEU_MIN is not None:
        delta['BAT_M0_SOC_MIN'] = int(ziel_min)
    if NEU_MAX is not None:
        delta['BAT_M0_SOC_MAX'] = int(ziel_max)
    w = digest('POST', '/api/config/batteries', payload=delta)
    print('POST -> HTTP %d  Antwort: %s' % (w.status_code, w.text[:200]))
    if w.status_code != 200:
        raise SystemExit('ABBRUCH: Schreiben fehlgeschlagen.')
    try:
        ok = w.json().get('writeSuccess', [])
    except ValueError:
        ok = []
    fehl = [k for k in delta if k not in ok]
    if fehl:
        raise SystemExit('ABBRUCH: writeSuccess fehlt fuer %s.' % fehl)

    # Nachlesen = die Wahrheit (nicht der Antwort glauben). SOCSYNC_V1: der Gen24 uebernimmt
    # asynchron - bis NACHLESE_MAX mal lesen, mit Pause, bevor 'weicht ab' gilt (Div. 150).
    neu_min = neu_max = None
    for versuch in range(1, NACHLESE_MAX + 1):
        j2 = digest('GET', '/api/config/batteries').json()
        neu_min = float(j2.get('BAT_M0_SOC_MIN')); neu_max = float(j2.get('BAT_M0_SOC_MAX'))
        print('NACHGELESEN (%d): min %.0f / max %.0f' % (versuch, neu_min, neu_max))
        if neu_min == ziel_min and neu_max == ziel_max:
            break
        time.sleep(NACHLESE_PAUSE_S)
    if neu_min != ziel_min or neu_max != ziel_max:
        print('WARNUNG: Nachlese weicht ab nach %d Versuchen - HA-Sync uebersprungen, bitte pruefen.' % NACHLESE_MAX)
        sys.exit(1)
    try:
        digest('GET', '/api/commands/Logout')
    except Exception:
        pass
    # HA sofort syncen (sonst hinkt floor/deckel_effektiv bis zum 06:20-Poller)
    ha_sync(neu_min, neu_max)
    print('OK - Gen24 gesetzt, Modell aktuell.')

if __name__ == '__main__':
    main()
