# Python avec dlt (outil de chargement de données) et son lien vers ClickHouse.
FROM python:3.12.16-slim-bookworm
RUN pip install --no-cache-dir --root-user-action=ignore \
    "dlt[clickhouse]==1.34.0" \
    "clickhouse-connect==1.14.0" \
    "clickhouse-driver==0.2.11" \
    "pyarrow==27.0.0"
WORKDIR /projet
ENTRYPOINT ["python"]
