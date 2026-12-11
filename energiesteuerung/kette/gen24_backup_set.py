#!/usr/bin/env python
# gen24_backup_set.py - setzt die Gen24-NOTSTROM-Werte (Reservekapazitaet / Warnlimit) direkt
# in der Wechselrichter-Config. Schwesterwerkzeug zu gen24_soc_set.py, gleiches Verfahren:
# POST-Delta auf /api/config/batteries, Kontrolle ueber writeSuccess + Nachlese + HA-Sync.
# SCHREIBPFAD BEWIESEN 26.07. (gen24_backup_nooptest: writeSuccess fuer beide Keys, Nachlese ok).
# GUARDS: reserve 5..95 (Herstellervalidator laut _meta), warn 5..95, reserve < max_soc.
# --read: nur lesen + nach HA spiegeln (fuer den taeglichen Cron; schreibt NICHTS am Gen24).
# Aufruf:  ~/wp/bin/python ~/gen24_backup_set.py --read
#          ~/wp/bin/python ~/gen24_backup_set.py --reserve 30            (Dry-Run)
#          ~/wp/bin/python ~/gen24_backup_set.py --reserve 30 --apply
#          ~/wp/bin/python ~/gen24_backup_set.py --warn 10 --apply
# ~/.wp_env: HASS_URL HASS_TOKEN GEN24_PASSWORD [GEN24_USER GEN24_HOST]
# GEN24_BACKUP_SET_V2 (b1510e, 15.10.2026): Zugang/HA/Digest aus ~/basis -- Logik und Ausgabe wie V1.
import os, sys, datetime as dt

sys.path.append(os.path.expanduser('~'))
from basis import gen24, ha, zugang
# ROLLEN_KL_V1 (10.11.2026, e1011f, OPTIMIEREN 4 Schritt 3 = Zielbild E1): Entity-Namen ueber Rollen aus ~/anlage; Verhalten gleich.
from basis import anlage as basis_anlage   # ROLLEN_KL_V1 (nur B)
def _rolle(schluessel):   # ROLLEN_KL_V1 (nur B): Schluessel -> entity_id aus ~/anlage; Rolle fehlt am Standort -> eine Entity, die es nicht gibt (Lesen scheitert wie bei einem toten Sensor)
    try:   # ROLLEN_KL_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_KL_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_KL_V1 (nur B)
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLEN_KL_V1 (nur B)

ARGS = sys.argv[1:]
DRY = '--apply' not in ARGS
NUR_LESEN = '--read' in ARGS
K_RES, K_WARN = 'HYB_BACKUP_RESERVED', 'HYB_BACKUP_CRITICALSOC'
HA_RES, HA_WARN = _rolle('regler.gen24_backup_reserve'), _rolle('regler.gen24_backup_warn')

def arg(name):
    if name in ARGS and ARGS.index(name) + 1 < len(ARGS):
        try:
            return float(ARGS[ARGS.index(name) + 1])
        except ValueError:
            raise SystemExit('ABBRUCH: %s braucht eine Zahl.' % name)
    return None

NEU_RES, NEU_WARN = arg('--reserve'), arg('--warn')
if not NUR_LESEN and NEU_RES is None and NEU_WARN is None:
    raise SystemExit('Aufruf: gen24_backup_set.py [--read] [--reserve N] [--warn N] [--apply]')
for nm, v in (('--reserve', NEU_RES), ('--warn', NEU_WARN)):
    if v is not None and not (5 <= v <= 95):
        raise SystemExit('ABBRUCH: %s muss 5..95 sein (Gen24-Validator).' % nm)

E = zugang.umgebung()
G = gen24.aus_umgebung(E, timeout=12, pw_pflicht=False)
if not G._pw:
    raise SystemExit('ABBRUCH: GEN24_PASSWORD fehlt in ~/.wp_env.')
HA = ha.HA(*zugang.ha_zugang(env=E), timeout=15)

def digest(method, path, payload=None):
    return G.anfrage(method, path, payload)

def ha_sync(ent, val):
    status, _ = HA.roh('/api/services/input_number/set_value', {'entity_id': ent, 'value': val})
    print('  HA-Sync %s = %s -> HTTP %d' % (ent, val, status))

def main():
    print('== gen24_backup_set %s  %s ==' % (dt.datetime.now().strftime('%d.%m. %H:%M'),
          'READ' if NUR_LESEN else ('DRY-RUN' if DRY else 'APPLY')))
    if digest('GET', '/api/commands/Login').status_code != 200:
        raise SystemExit('ABBRUCH: Login fehlgeschlagen.')
    r = digest('GET', '/api/config/batteries')
    if r.status_code != 200:
        raise SystemExit('ABBRUCH: Config nicht lesbar (HTTP %d).' % r.status_code)
    j = r.json()
    ist_res, ist_warn = float(j.get(K_RES)), float(j.get(K_WARN))
    soc_max = float(j.get('BAT_M0_SOC_MAX'))
    print('IST:  Reserve %.0f / Warnlimit %.0f  (SOC max %.0f)' % (ist_res, ist_warn, soc_max))
    if NUR_LESEN:
        ha_sync(HA_RES, ist_res); ha_sync(HA_WARN, ist_warn)
        print('Nur gelesen + gespiegelt.'); return
    ziel_res = NEU_RES if NEU_RES is not None else ist_res
    ziel_warn = NEU_WARN if NEU_WARN is not None else ist_warn
    print('ZIEL: Reserve %.0f / Warnlimit %.0f' % (ziel_res, ziel_warn))
    if ziel_res >= soc_max:
        raise SystemExit('ABBRUCH: Reserve %.0f >= SOC max %.0f - nichts nutzbar (Guard).'
                         % (ziel_res, soc_max))
    delta = {}
    if NEU_RES is not None and ziel_res != ist_res:
        delta[K_RES] = int(ziel_res)
    if NEU_WARN is not None and ziel_warn != ist_warn:
        delta[K_WARN] = int(ziel_warn)
    if not delta:
        print('Nichts zu tun - Werte stehen schon so.')
        ha_sync(HA_RES, ist_res); ha_sync(HA_WARN, ist_warn); return
    if DRY:
        print('DRY-RUN. Wuerde schreiben: %s. Mit --apply anwenden.' % delta); return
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
    r2 = digest('GET', '/api/config/batteries')
    n_res, n_warn = float(r2.json().get(K_RES)), float(r2.json().get(K_WARN))
    print('NACHGELESEN: Reserve %.0f / Warnlimit %.0f' % (n_res, n_warn))
    if (K_RES in delta and n_res != ziel_res) or (K_WARN in delta and n_warn != ziel_warn):
        raise SystemExit('WARNUNG: Nachlese weicht ab - HA-Sync uebersprungen, bitte pruefen.')
    try:
        digest('GET', '/api/commands/Logout')
    except Exception:
        pass
    ha_sync(HA_RES, n_res); ha_sync(HA_WARN, n_warn)
    print('OK - Gen24 gesetzt, HA aktuell.')

if __name__ == '__main__':
    main()
