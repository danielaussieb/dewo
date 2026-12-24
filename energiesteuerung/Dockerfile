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
# RECHENPAKET_V1 (GEMEINSAM_V1): der Loeser fuer den gemeinsamen Plan, fertig gebaut fuer musl, je Prozessor mit Pruefsumme; nie aus dem Quelltext (das
#   dauerte auf einem Raspberry Stunden). Eine eigene Zeile, die nie scheitert: ohne ihn plant die App nach den einfachen Regeln, und der Systemcheck sagt es.
#   Der Import laeuft gleich mit, weil das Geraet sein Abbild selbst baut: ein Prozessor, der die Pakete nicht kann, zeigt sich hier.
RUN printf '%s\n' \
        'highspy==1.16.1 --hash=sha256:29cf24cd5f3c2c4cc6add1be56854d22aff20a8afee8b14dcf7333f9dbce7cf7 --hash=sha256:46bc715f2e508e8615e418d4c870fa91a26c317b7b0ebbcf100f2bd4f3ad56fc' \
        'numpy==2.4.6 --hash=sha256:f407cb6b8e9d6d8c626bc73c945db1706035af8fd632295547bf1c9e46d092d6 --hash=sha256:c2d37ab77531417474168eb79d6d80b14f821a966818505d03013d0833edb7a8' > /tmp/rechenpaket.txt; \
    if pip install --no-cache-dir --retries 2 --timeout 60 --only-binary=:all: --require-hashes -r /tmp/rechenpaket.txt && python3 -c 'import numpy, highspy; highspy.Highs()'; \
    then find /usr/local/lib/python3.11/site-packages/numpy -type d -name tests -prune -exec rm -rf {} +; echo 'Rechenpaket: da'; \
    else pip uninstall -y highspy numpy; echo 'HINWEIS Rechenpaket fehlt: die App plant nach den einfachen Regeln weiter'; fi; rm -f /tmp/rechenpaket.txt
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
