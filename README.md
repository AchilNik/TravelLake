# TravelLake
TravelLake is an end-to-end data engineering pipeline that ingests travel data from public APIs into a data lake (S3-compatible storage/Parquet), unifies it with Spark, and serves a PostgreSQL star schema, orchestrated with Airflow and tested with dbt.

## Local addresses

Copy `.env.example` to `.env`, fill in the credentials, then start the services with `docker compose up -d`. They are reachable only from your own computer.

| Service | Address | Open with | Login (from `.env`) |
|---|---|---|---|
| RustFS console (data lake files) | http://localhost:9001/rustfs/console/ | Browser | `S3_ACCESS_KEY` / `S3_SECRET_KEY` |
| RustFS S3 API | `http://localhost:9000` | Code (e.g. `boto3`) | `S3_ACCESS_KEY` / `S3_SECRET_KEY` |
| PostgreSQL (warehouse) | `localhost:5432`, database `travellake` | Database client (e.g. DBeaver) | `POSTGRES_USER` / `POSTGRES_PASSWORD` |
