# Python avec dbt et son connecteur ClickHouse.
FROM python:3.12.16-slim-bookworm
RUN pip install --no-cache-dir --root-user-action=ignore \
    "dbt-core==1.12.8" \
    "dbt-clickhouse==1.10.4"
WORKDIR /projet
ENTRYPOINT ["dbt"]
