# DEWO Energiesteuerung -- App (APP_V4, S9 Teil 1b, e3512f; vorher APP_V2 DEWO_V1). Das Geraet baut dieses Abbild selbst aus dieser Datei (kein
# vorgebautes Image). requests gepinnt (der Planer im Schatten importiert es); basis/ traegt das Lesetor (basis/lesetor.py).
FROM python:3.11-alpine
RUN apk add --no-cache tzdata \
    && pip install --no-cache-dir websocket-client==1.9.2 requests==2.34.2
COPY start.py /app/start.py
COPY motor /app/motor
COPY basis /app/basis
COPY anlage /app/anlage
COPY pruefstandort_attrappe /app/pruefstandort_attrappe
COPY vorgabe /app/vorgabe
COPY ohne_cron /app/ohne_cron
RUN chmod 755 /app/ohne_cron/crontab
CMD ["python3", "-B", "/app/start.py"]
