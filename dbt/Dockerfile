# Python avec dbt et son connecteur ClickHouse.
FROM python:3.12.16-slim-bookworm
RUN pip install --no-cache-dir --root-user-action=ignore \
    "dbt-core==1.12.8" \
    "dbt-clickhouse==1.10.4"

# Dossier du projet dbt, au lancement à la main comme au lancement par Kestra.
ENV TZ=Pacific/Noumea \
    DBT_PROJECT_DIR=/projet \
    DBT_PROFILES_DIR=/projet

WORKDIR /projet
ENTRYPOINT ["dbt"]
