# -*- coding: utf-8 -*-
"""Veroeffentlichen per MQTT (UMBAU_PLAN S4, b1510f): ein Helfer statt je einer Kopie in byd_manager, ecoflow_ost_manager
und deckel_manager. Ablauf wie dort: Client (paho >= 2 mit CallbackAPIVersion.VERSION2, sonst alt), Zugang aus env
(MQTT_USER, MQTT_PASS, MQTT_HOST, MQTT_PORT 1883), connect mit keepalive 10, loop_start, die
Nachrichten in Reihenfolge, warte_s Pause, loop_stop, disconnect. Fehler werden NICHT gefangen -- der Aufrufer meldet sie
mit seinem eigenen Text wie bisher.
MQTT_HOST_AUS_HASS_V1 (10.12.2026, A7/U4, Code der Kette oeffentlich): ohne MQTT_HOST in env ist der Broker der Host von HASS_URL (der Broker
laeuft am HA-Host) -- nie eine feste Adresse im Code. Ohne beide: ValueError (der Aufrufer meldet ihn wie einen toten Broker). Am
Referenzstandort ist der Host von HASS_URL dieselbe Adresse wie die fruehere Vorgabe."""
import time


def mqtt_host(env):
    """MQTT_HOST_AUS_HASS_V1: env['MQTT_HOST'], wenn der Schluessel da ist (wie frueher env.get mit Vorgabe), sonst der Host von env['HASS_URL']."""
    if 'MQTT_HOST' in env:
        return env['MQTT_HOST']
    from urllib.parse import urlsplit
    try:
        h = urlsplit(str(env.get('HASS_URL') or '').strip()).hostname
    except ValueError:
        h = None
    if not h:
        raise ValueError('MQTT: ohne MQTT_HOST und ohne lesbare HASS_URL kein Broker (MQTT_HOST_AUS_HASS_V1)')
    return h


def mqtt_ziele(text):
    """MQTT_HOST_AUS_HASS_V1: prueft einen Quelltext statisch -> (Zahl der connect-Aufrufe, [Zeilen ohne mqtt_host]).
    Ein Aufruf X.connect(a, ...) als eigene Anweisung zaehlt; a muss mqtt_host(..) sein oder ein Name, dessen letzte
    Zuweisung davor in derselben Anweisungsliste mqtt_host(..) ist. Fuer die Selbsttests der Skripte, die selbst verbinden."""
    import ast
    def ist_mh(v_):
        return isinstance(v_, ast.Call) and isinstance(v_.func, ast.Name) and v_.func.id == 'mqtt_host'
    n, schlecht = 0, []
    for k_ in ast.walk(ast.parse(text)):
        for feld_ in ('body', 'orelse', 'finalbody'):
            liste_ = getattr(k_, feld_, None)
            if not isinstance(liste_, list):
                continue
            namen_ = {}
            for s_ in liste_:
                if isinstance(s_, ast.Assign):
                    for z_ in s_.targets:
                        if isinstance(z_, ast.Name):
                            namen_[z_.id] = ist_mh(s_.value)
                if (isinstance(s_, ast.Expr) and isinstance(s_.value, ast.Call) and isinstance(s_.value.func, ast.Attribute)
                        and s_.value.func.attr == 'connect'):
                    n += 1
                    a_ = s_.value.args[0] if s_.value.args else None
                    if not (ist_mh(a_) or (isinstance(a_, ast.Name) and namen_.get(a_.id))):
                        schlecht.append(s_.lineno)
    return n, schlecht


def mqtt_senden(env, nachrichten, warte_s=1.0):
    """nachrichten: [(topic, payload_text, retain)] -> Zahl gesendet"""
    import paho.mqtt.client as mqtt
    try:
        cl = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    except Exception:
        cl = mqtt.Client()
    cl.username_pw_set(env['MQTT_USER'], env.get('MQTT_PASS', ''))
    cl.connect(mqtt_host(env), int(env.get('MQTT_PORT', '1883')), 10)   # MQTT_HOST_AUS_HASS_V1
    cl.loop_start()
    for topic, text, retain in nachrichten:
        cl.publish(topic, text, retain=retain)
    time.sleep(warte_s)
    cl.loop_stop()
    cl.disconnect()
    return len(nachrichten)
