# DEWO Energiesteuerung -- App (APP_V6, S9-Rest, e3712d; vorher APP_V4 e3512f, APP_V2 DEWO_V1). Das Geraet baut dieses Abbild selbst aus dieser
# Datei (kein vorgebautes Image). requests gepinnt (der Planer im Schatten importiert es); basis/ traegt das Lesetor (basis/lesetor.py).
# V10 (A7, e5812b, KETTE_OEFFENTLICH_V1): der Code der Kette liegt im Paket (kette/, die code-Eintraege der Stuetze) -- ohne Option stuetze_von
#   legt start.py (ab APP_START_V14) ihn ins Kettenheim; mit stuetze_von kommt er weiter vom Rechner.
# V9 (e4812d): flock aus util-linux (busybox-flock kennt -w nicht; deckel_manager und die Polls der Gen24-Gruppe brauchen es).
# V7 (e4412d): paho-mqtt gepinnt (der Manager des Zusatzakkus meldet seinen Zustand ueber den Broker der Mosquitto-App).
# V6 KETTE_NUTZER_V1: Nutzer kette ohne Login und ohne Heim -- unter ihm laufen die Planungs-Skripte (start.py bleibt root).
# V11 (Paket 13 / Bau 2b, App 0.18.0, TEST_IN_APP_V1): werkzeug/ (der Stellweg-Test, den der Motor der App startet -- POST /api/v1/stellweg_test).
FROM python:3.11-alpine
RUN apk add --no-cache tzdata flock \
    && pip install --no-cache-dir websocket-client==1.9.2 requests==2.34.2 paho-mqtt==2.1.0 \
    && adduser -D -H -s /sbin/nologin -u 1000 kette
COPY start.py /app/start.py
COPY motor /app/motor
COPY werkzeug /app/werkzeug
COPY basis /app/basis
COPY kette /app/kette
COPY anlage /app/anlage
COPY pruefstandort_attrappe /app/pruefstandort_attrappe
COPY vorgabe /app/vorgabe
COPY ohne_cron /app/ohne_cron
RUN chmod 755 /app/ohne_cron/crontab
CMD ["python3", "-B", "/app/start.py"]
