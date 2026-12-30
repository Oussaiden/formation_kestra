# Python avec dlt (outil de chargement de données) et son lien vers ClickHouse.
FROM python:3.12.16-slim-bookworm
RUN pip install --no-cache-dir --root-user-action=ignore \
    "dlt[clickhouse]==1.34.0" \
    "clickhouse-connect==1.14.0" \
    "clickhouse-driver==0.2.11" \
    "pyarrow==27.0.0"

# Réglages communs au lancement à la main et au lancement par Kestra.
# Adresse de ClickHouse dans Docker. Pas de mot de passe.
ENV TZ=Pacific/Noumea \
    PYTHONDONTWRITEBYTECODE=1 \
    DESTINATION__CLICKHOUSE__CREDENTIALS__HOST=clickhouse \
    DESTINATION__CLICKHOUSE__CREDENTIALS__PORT=9000 \
    DESTINATION__CLICKHOUSE__CREDENTIALS__HTTP_PORT=8123 \
    DESTINATION__CLICKHOUSE__CREDENTIALS__SECURE=0 \
    DESTINATION__CLICKHOUSE__CREDENTIALS__USERNAME=default \
    DESTINATION__CLICKHOUSE__CREDENTIALS__PASSWORD="" \
    DESTINATION__CLICKHOUSE__DATASET_MODE=database \
    RUNTIME__DLTHUB_TELEMETRY=false
# DATASET_MODE=database : chaque jeu de données dlt devient une base ClickHouse,
# ce que dbt demande. TELEMETRY=false : aucune statistique envoyée à l'éditeur.

WORKDIR /projet
ENTRYPOINT ["python"]
