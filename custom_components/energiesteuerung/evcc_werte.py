# -*- coding: ascii -*-
"""evcc_werte.py -- EVCC_DIREKT_V1 (24.12.2026): die Antwort von evcc (GET /api/state) -> die Werte, die ein Haus ohne die evcc-Integration in Home Assistant nicht haette. Namen,
Einheiten und Richtung wie bei der evcc-Integration (sensor.evcc_<ladepunkt>_charge_power ...): Vorschlag, Plan und Grundlast kennen sie so schon. Ohne Home Assistant, ohne Netz.

/api/state nennt auch Zugangsdaten (influx, mqtt): werte() liest nur die Felder unten, nichts anderes geht weiter. Waermeerzeuger und Dauergeraete an evcc sind kein Auto."""
import math
import re
import unicodedata

VOR = 'evcc_'
MODI = ('off', 'pv', 'minpv', 'now')


def zahl(x):
    if isinstance(x, bool) or not isinstance(x, (int, float, str)):
        return None
    try:
        v = float(x)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def kennung(titel, nr):
    """Titel des Ladepunkts, wie Home Assistant ihn in eine Kennung schreibt (Umlaut ohne Punkte); ohne Titel die Nummer in evcc."""
    t = unicodedata.normalize('NFKD', str(titel or '').lower().replace('\xdf', 'ss'))
    return re.sub(r'[^a-z0-9]+', '_', ''.join(c for c in t if not unicodedata.combining(c))).strip('_')[:40] or 'ladepunkt_%d' % nr


def ladepunkte(st):
    """-> [(Kennung, Titel, Ladepunkt)] der Autos, jede Kennung einmal."""
    aus, da = [], set()
    for nr, lp in enumerate(st.get('loadpoints') if isinstance(st.get('loadpoints'), list) else (), 1):
        if not isinstance(lp, dict) or lp.get('chargerFeatureHeating') or lp.get('chargerFeatureIntegratedDevice'):
            continue
        k = kennung(lp.get('title'), nr)
        if k in da:
            k = '%s_%d' % (k, nr)
        da.add(k)
        aus.append((k, ' '.join(str(lp.get('title') or 'Ladepunkt %d' % nr).split())[:40], lp))
    return aus


def werte(st):
    """/api/state -> {entity_id: {'wert', 'name'[, 'einheit', 'klasse', 'zaehlt', 'auswahl']}}. wert None: evcc nennt ihn gerade nicht. Was evcc gar nicht fuehrt (kein Hausakku), fehlt.
    Wirft nie."""
    if not isinstance(st, dict):
        return {}
    st = st['result'] if isinstance(st.get('result'), dict) else st
    aus = {}

    def dazu(eid, wert, name, einheit=None, klasse=None, zaehlt=None, auswahl=None, stellen=None):
        w = wert if stellen is None or wert is None else round(wert, stellen or None)
        aus[eid] = {k: v for k, v in (('wert', w), ('name', '[evcc] ' + name), ('einheit', einheit), ('klasse', klasse), ('zaehlt', zaehlt), ('auswahl', auswahl)) if k == 'wert' or v is not None}

    ja = lambda x: x if isinstance(x, bool) else None
    for k, t, lp in ladepunkte(st):
        p = VOR + k
        w, wh, s = zahl(lp.get('chargePower')), zahl(lp.get('chargeRemainingEnergy')), zahl(lp.get('chargeRemainingDuration'))
        dazu('binary_sensor.%s_charging' % p, ja(lp.get('charging')), t + ' L\u00e4dt')
        dazu('binary_sensor.%s_connected' % p, ja(lp.get('connected')), t + ' Verbunden')
        m = str(lp.get('mode') or '').strip().lower()[:20]
        dazu('select.%s_mode' % p, m or None, t + ' Modus', auswahl=list(MODI) + ([m] if m and m not in MODI else []))
        dazu('sensor.%s_charge_power' % p, None if w is None else w / 1000.0, t + ' Ladeleistung', 'kW', 'power', 'measurement', stellen=3)
        dazu('sensor.%s_charge_remaining_energy' % p, wh / 1000.0 if wh is not None and wh > 0 else None, t + ' Ladeenergie verbleibend', 'kWh', 'energy', 'total', stellen=3)
        dazu('sensor.%s_charge_remaining_duration' % p, s if s is not None and s > 0 else None, t + ' Laderestzeit', 's', 'duration', 'measurement', stellen=0)
    g, b = st.get('grid'), st.get('battery')
    for feld, wert, name in (('grid_power', g.get('power') if isinstance(g, dict) else st.get('gridPower'), 'Leistung Netz'), ('home_power', st.get('homePower'), 'Leistung Heim'),
                             ('pv_power', st.get('pvPower') if st.get('pv') != [] else None, 'Leistung PV')):
        if zahl(wert) is not None:
            dazu('sensor.' + VOR + feld, zahl(wert), name, 'W', 'power', 'measurement', stellen=1)
    soc, bw = (b.get('soc'), b.get('power')) if isinstance(b, dict) else (st.get('batterySoc'), st.get('batteryPower')) if b else (None, None)
    if b and zahl(soc) is not None:
        dazu('sensor.' + VOR + 'battery_power', zahl(bw), 'Leistung Batterie', 'W', 'power', 'measurement', stellen=1)
        dazu('sensor.' + VOR + 'battery_soc', zahl(soc), 'Batterie Ladezustand', '%', 'battery', 'measurement', stellen=1)
        z = zahl(st.get('bufferSoc'))
        z = None if z is None or not 0 <= z <= 100 else '%d' % round(z)
        dazu('select.' + VOR + 'buffer_soc', z, 'Hausbatterie: Fahrzeug zuerst', auswahl=['%d' % x for x in sorted({*range(0, 101, 5), int(z or 0)})])
    if zahl(st.get('tariffGrid')) is not None and str(st.get('currency') or 'EUR').upper() == 'EUR':
        dazu('sensor.' + VOR + 'tariff_grid', zahl(st['tariffGrid']), 'Kosten Netz', '\u20ac/kWh', None, 'measurement', stellen=4)
    return aus


def zustand(w):
    """ein Eintrag aus werte() -> der Text, den Home Assistant als Zustand zeigt."""
    v = w['wert']
    return 'unknown' if v is None else ('on' if v else 'off') if isinstance(v, bool) else str(v)


def zustaende(st, um=None):
    """fuer die Einrichtung, bevor es die Werte in Home Assistant gibt: -> {entity_id: Zustand} in der Form von config_flow.zustaende()."""
    return {e: {'entity_id': e, 'state': zustand(w), 'last_updated': um, 'attributes': {n: w[k] for k, n in (
        ('name', 'friendly_name'), ('einheit', 'unit_of_measurement'), ('klasse', 'device_class'), ('zaehlt', 'state_class'), ('auswahl', 'options')) if k in w}} for e, w in werte(st).items()}


def hat_evcc(Z):
    """kennt Home Assistant schon einen Ladepunkt von evcc? Dann gilt der, nie zwei Quellen."""
    return any(isinstance(e, str) and re.match(r'(binary_sensor\.evcc_.+_charging|sensor\.evcc_.+_charge_power|select\.evcc_.+_mode)$', e) for e in Z or ())


def selbsttest():
    ok, fehl = [0], []

    def ck(b, t):
        if b:
            ok[0] += 1
        else:
            fehl.append(t); print('FEHL ' + t)
    L = [{'title': 'S\xfcd ', 'charging': True, 'connected': True, 'mode': 'pv', 'chargePower': 7360.4, 'chargeRemainingEnergy': 12000, 'chargeRemainingDuration': 5870.4},
         {'title': 'Keller', 'chargerFeatureHeating': True, 'mode': 'pv', 'chargePower': 900}, {'title': 'Stab', 'chargerFeatureIntegratedDevice': True},
         {'title': '', 'charging': False, 'connected': False, 'mode': 'smart', 'chargePower': 0, 'chargeRemainingEnergy': 0, 'chargeRemainingDuration': 0}, {'title': 'S\xfcd', 'chargePower': 'x'}, 'kaputt']
    S = {'loadpoints': L, 'grid': {'power': 457.66}, 'pvPower': 0.4, 'homePower': 455, 'battery': {'soc': 90.25, 'power': -1200, 'devices': []}, 'bufferSoc': 82, 'tariffGrid': 0.338,
         'influx': {'token': 'GEHEIM'}, 'mqtt': {'password': 'GEHEIM'}}
    W = werte({'result': S})
    w = lambda e: W[e]['wert']
    ck(VOR == 'evcc' + '_', 'der Vorsatz der evcc-Integration')
    ck(w('sensor.' + VOR + 'sud_charge_power') == 7.36 and W['sensor.' + VOR + 'sud_charge_power']['einheit'] == 'kW' and w('sensor.' + VOR + 'sud_charge_remaining_energy') == 12.0 and w('sensor.' + VOR + 'sud_charge_remaining_duration') == 5870
       and w('binary_sensor.' + VOR + 'sud_charging') is True and w('select.' + VOR + 'sud_mode') == 'pv', 'ein ladendes Auto, Einheiten wie die evcc-Integration')
    ck(not any('keller' in e or 'stab' in e for e in W), 'Waermeerzeuger und Dauergeraete sind kein Auto')
    ck(w('sensor.' + VOR + 'ladepunkt_4_charge_remaining_energy') is None and w('binary_sensor.' + VOR + 'ladepunkt_4_connected') is False and 'smart' in W['select.' + VOR + 'ladepunkt_4_mode']['auswahl'] and w('sensor.' + VOR + 'ladepunkt_4_charge_power') == 0.0,
       'nichts angesteckt: keine Restmenge statt null; ein neuer Modus bleibt lesbar')
    ck(w('sensor.' + VOR + 'sud_5_charge_power') is None and zustand(W['binary_sensor.' + VOR + 'sud_5_charging']) == 'unknown', 'gleicher Name: eigene Kennung; Unlesbares ist unbekannt, nie 0 oder aus')
    ck(w('sensor.' + VOR + 'grid_power') == 457.7 and w('sensor.' + VOR + 'battery_power') == -1200 and w('sensor.' + VOR + 'battery_soc') == 90.2 and w('select.' + VOR + 'buffer_soc') == '82' and '82' in W['select.' + VOR + 'buffer_soc']['auswahl'],
       'Netz und Hausakku, Richtung wie in evcc (plus = entlaedt)')
    ck('GEHEIM' not in repr(W) and 'GEHEIM' not in repr(zustaende(S)), 'keine Zugangsdaten')
    A = werte({'loadpoints': [], 'gridPower': -3, 'battery': [{'soc': 5}], 'batterySoc': 50, 'batteryPower': 10})
    ck(A['sensor.' + VOR + 'grid_power']['wert'] == -3 and A['sensor.' + VOR + 'battery_soc']['wert'] == 50, 'aelteres evcc: Felder ohne Gruppe')
    ck(werte({'loadpoints': [], 'battery': [], 'batterySoc': 0, 'batteryPower': 0, 'pv': [], 'pvPower': 0}) == {} and werte(None) == {} and werte({'loadpoints': 7}) == {} and 'sensor.' + VOR + 'tariff_grid' not in werte({'tariffGrid': 0.3, 'currency': 'CHF'}),
       'ohne Hausakku und PV keine Werte dazu; Kaputtes wirft nicht')
    Z = zustaende(S, 'um')
    ck(Z['sensor.' + VOR + 'sud_charge_power'] == {'entity_id': 'sensor.' + VOR + 'sud_charge_power', 'state': '7.36', 'last_updated': 'um',
                                             'attributes': {'friendly_name': '[evcc] S\xfcd Ladeleistung', 'unit_of_measurement': 'kW', 'device_class': 'power', 'state_class': 'measurement'}}
       and Z['binary_sensor.' + VOR + 'sud_charging']['state'] == 'on', 'Zustaende fuer die Einrichtung')
    ck(hat_evcc(Z) and hat_evcc({'select.' + VOR + 'hof_mode': 1}) and not hat_evcc({'sensor.' + VOR + 'grid_power': 1, 'sensor.auto': 1}) and not hat_evcc(None), 'kennt Home Assistant evcc schon?')
    print('EVCC_WERTE_V1 SELBSTTEST: %d ok / %d FEHL' % (ok[0], len(fehl)))
    return not fehl


if __name__ == '__main__':
    raise SystemExit(0 if selbsttest() else 1)
