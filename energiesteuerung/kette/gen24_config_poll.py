#!/usr/bin/env python
# gen24_config_poll.py - taeglicher Mini-Poller (Muster byd_fronius_poll):
# liest die ECHTEN Gen24-Batterieeinstellungen (BAT_M0_SOC_MIN/MAX) per Customer-Login
# und schreibt sie in input_number.gen24_soc_min / gen24_soc_max (Paket gen24_soc.yaml).
# Login-Verfahren = fronius_config_probe v3 (Kombo HA1=MD5/Digest=SHA256, mit Auto-Fallback).
# Bei JEDEM Fehler: NICHTS schreiben (alte Werte bleiben - byd-Poller-Muster, fail-safe).
# Aufruf:  ~/wp/bin/python ~/gen24_config_poll.py           (Dry-Run: zeigt nur)
#          ~/wp/bin/python ~/gen24_config_poll.py --apply   (schreibt nach HA)
# Cron:    20 6 * * *  ~/wp/bin/python ~/gen24_config_poll.py --apply >> ~/gen24_poll.log 2>&1
# ~/.wp_env: HASS_URL HASS_TOKEN GEN24_PASSWORD [GEN24_USER]

# GEN24_CONFIG_POLL_V2 (b1510e, 15.10.2026): Zugang, HA und Digest aus ~/basis (zugang, ha, gen24) -- Logik und Ausgabe
#   wie V1; benannt: Zugang wie basis (Umgebung vor Datei, letzter Eintrag), HA-Fehler als urllib- statt requests-Fehler.
# GEN24_CONFIG_POLL_V3 (01.12.2026, e3312e, GEN24_FELDER_V1): in DERSELBEN Sitzung nach /api/config/batteries auch GET /api/config/timeofuse
#   (nur lesen, dieselbe Frist, vor dem Logout); mit --apply die Feldnamen beider Schreib-Schnittstellen -- nie Werte -- atomar nach
#   ~/motor/lauf/gen24_felder.json (Fassung GEN24_FELDER_V1: um, je Teil pfad/http/felder oder fehler). Dort liest sie der Selbsttest des Motors
#   (motor/staende.py STAENDE_V2) -- der Motor fragt den Gen24 dafuer nie selbst. Namen rekursiv mit Punkt, eine Liste als 'x[]' (Elemente
#   'x[].y', vereinigt), eine leere als 'x[leer]', Schluessel mit '_' (Meta) nicht. Anmeldung abgelehnt: die Datei nennt den Fehler je Teil.
#   SOC-Logik, Ausgabe und rc wie V2, dazu eine Zeile 'Felder: ...'; ein Fehler beim Lesen der Zeitfenster oder beim Schreiben der Datei kostet nur
#   die Datei bzw. eine Zeile, nie das Schreiben der SOC-Werte.
import os, sys, datetime as dt
import json, tempfile   # GEN24_FELDER_V1

sys.path.append(os.path.expanduser('~'))
from basis import gen24, ha, zugang
# ROLLEN_KL_V1 (10.11.2026, e1011f, OPTIMIEREN 4 Schritt 3 = Zielbild E1): Entity-Namen ueber Rollen aus ~/anlage; Verhalten gleich.
from basis import anlage as basis_anlage   # ROLLEN_KL_V1 (nur B)
def _rolle(schluessel):   # ROLLEN_KL_V1 (nur B): Schluessel -> entity_id aus ~/anlage; Rolle fehlt am Standort -> eine Entity, die es nicht gibt (Lesen scheitert wie bei einem toten Sensor)
    try:   # ROLLEN_KL_V1 (nur B)
        return basis_anlage.ent(schluessel)   # ROLLEN_KL_V1 (nur B)
    except basis_anlage.RolleFehlt:   # ROLLEN_KL_V1 (nur B)
        return 'sensor.rolle_fehlt_' + schluessel.replace('.', '_')   # ROLLEN_KL_V1 (nur B)

VERSION = 'GEN24_CONFIG_POLL_V3'   # GEN24_FELDER_V1
FELDER_DATEI = os.path.join(os.path.expanduser('~'), 'motor', 'lauf', 'gen24_felder.json')   # GEN24_FELDER_V1
FELDER_FASSUNG = 'GEN24_FELDER_V1'   # GEN24_FELDER_V1
DRY = '--apply' not in sys.argv

E = zugang.umgebung()
G = gen24.aus_umgebung(E, timeout=10)
HA = ha.HA(*zugang.ha_zugang(env=E), timeout=15)

def digest_get(path):
    return G.anfrage('GET', path)

def feldnamen(j, vor=''):   # GEN24_FELDER_V1: die Namen eines Objekts rekursiv, nie Werte
    aus = set()
    if isinstance(j, dict):
        for k, v in j.items():
            k = str(k)
            if k.startswith('_'):
                continue
            p = vor + k
            if isinstance(v, list):
                aus.add(p + ('[]' if v else '[leer]'))
                for x in v:
                    aus.update(feldnamen(x, p + '[].'))
            else:
                aus.add(p)
                aus.update(feldnamen(v, p + '.'))
    return sorted(aus)


def felder_teil(pfad, r, fehler=None):   # GEN24_FELDER_V1: eine Antwort -> {pfad, http, felder} oder {pfad, http?, fehler}
    if fehler is not None:
        return {'pfad': pfad, 'fehler': fehler}
    if r.status_code != 200:
        return {'pfad': pfad, 'http': r.status_code, 'fehler': 'HTTP %d' % r.status_code}
    try:
        j = r.json()
    except ValueError:
        return {'pfad': pfad, 'http': 200, 'fehler': 'Antwort kein JSON'}
    if not isinstance(j, dict) or not j:
        return {'pfad': pfad, 'http': 200, 'fehler': 'Antwort kein Objekt'}
    return {'pfad': pfad, 'http': 200, 'felder': feldnamen(j)}


def felder_schreiben(teile):   # GEN24_FELDER_V1: eine Zeile; mit --apply atomar die Datei -- ein Fehler hier kostet nur die Datei
    z = ', '.join('%s %s' % (k, ('%d' % len(v['felder'])) if 'felder' in v else 'FEHLER ' + v['fehler']) for k, v in sorted(teile.items()))
    if DRY:
        print('Felder: %s (Dry-Run: Datei nicht geschrieben)' % z)
        return
    try:
        d = os.path.dirname(FELDER_DATEI)
        os.makedirs(d, exist_ok=True)
        inhalt = json.dumps({'fassung': FELDER_FASSUNG, 'um': dt.datetime.now().astimezone().isoformat(timespec='seconds'), 'von': VERSION,
                             'pfade': teile}, ensure_ascii=True, indent=1, sort_keys=True) + '\n'
        fd, tmp = tempfile.mkstemp(prefix='.gen24_felder.', suffix='.neu', dir=d)
        try:
            with os.fdopen(fd, 'w', encoding='ascii') as f:
                f.write(inhalt)
                f.flush()
                os.fsync(f.fileno())
            os.chmod(tmp, 0o644)
            os.replace(tmp, FELDER_DATEI)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
        print('Felder: %s -> %s' % (z, os.path.basename(FELDER_DATEI)))
    except (OSError, ValueError) as e:
        print('WARNUNG: Felder-Datei nicht geschrieben (%s) -- SOC-Werte unberuehrt.' % type(e).__name__)


def main():
    print('== gen24_config_poll %s  %s ==' % (dt.datetime.now().strftime('%d.%m. %H:%M'),
                                              'DRY-RUN' if DRY else 'APPLY'))
    r = digest_get('/api/commands/Login')
    if r.status_code != 200:
        felder_schreiben({'batteries': felder_teil('/api/config/batteries', None, 'Anmeldung HTTP %d' % r.status_code),   # GEN24_FELDER_V1
                          'timeofuse': felder_teil('/api/config/timeofuse', None, 'Anmeldung HTTP %d' % r.status_code)})   # GEN24_FELDER_V1
        print('FEHLER: Login HTTP %d - nichts geschrieben.' % r.status_code); sys.exit(1)
    r = digest_get('/api/config/batteries')
    try:   # GEN24_FELDER_V1: dieselbe Sitzung, vor dem Logout, nur lesen
        r_tou, f_tou = digest_get('/api/config/timeofuse'), None
    except Exception as e:   # GEN24_FELDER_V1: kostet nur die Datei
        r_tou, f_tou = None, type(e).__name__
    try:
        digest_get('/api/commands/Logout')
    except Exception:
        pass
    felder_schreiben({'batteries': felder_teil('/api/config/batteries', r),   # GEN24_FELDER_V1
                      'timeofuse': felder_teil('/api/config/timeofuse', r_tou, f_tou)})   # GEN24_FELDER_V1
    if r.status_code != 200:
        print('FEHLER: /api/config/batteries HTTP %d - nichts geschrieben.' % r.status_code)
        sys.exit(1)
    j = r.json()
    smin = j.get('BAT_M0_SOC_MIN'); smax = j.get('BAT_M0_SOC_MAX')
    mode = j.get('BAT_M0_SOC_MODE'); cfg = j.get('HYB_EVU_CHARGEFROMGRID')
    print('Gen24: SOC_MIN=%s SOC_MAX=%s MODE=%s ChargeFromGrid=%s (Kombo %s)'
          % (smin, smax, mode, cfg, G.kombo))
    # Plausibilitaets-Guards (L30: keiner Zahl glauben, die nicht plausibel ist)
    try:
        smin = float(smin); smax = float(smax)
    except (TypeError, ValueError):
        print('FEHLER: SOC-Werte nicht numerisch - nichts geschrieben.'); sys.exit(1)
    if not (0 <= smin <= 60 and 20 <= smax <= 100 and smin < smax):
        print('FEHLER: unplausibel (min %s max %s) - nichts geschrieben.' % (smin, smax))
        sys.exit(1)
    if DRY:
        print('DRY-RUN ok. Mit --apply nach HA schreiben:')
        print('  input_number.gen24_soc_min = %.0f / gen24_soc_max = %.0f' % (smin, smax))
        return
    for ent, val in ((_rolle('regler.gen24_soc_min'), smin), (_rolle('regler.gen24_soc_max'), smax)):
        status, _ = HA.roh('/api/services/input_number/set_value', {'entity_id': ent, 'value': val})
        print('  %s = %.0f -> HTTP %d' % (ent, val, status))
        if status >= 400:
            print('FEHLER beim Schreiben - Rest abgebrochen.'); sys.exit(1)
    print('OK.')

if __name__ == '__main__':
    main()
