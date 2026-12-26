# TravelLake
TravelLake is an end-to-end data engineering pipeline that ingests travel data from public APIs into a data lake (S3-compatible storage/Parquet), unifies it with Spark, and serves a PostgreSQL star schema, orchestrated with Airflow and tested with dbt.

## Quick start

You need Docker with Compose, [uv](https://docs.astral.sh/uv/), Make and Git, on Linux or WSL.

1. `make install`: set up Python and the packages.
2. `cp .env.example .env`, then fill in `POSTGRES_USER`, `POSTGRES_PASSWORD`, `S3_ACCESS_KEY` and `S3_SECRET_KEY` with values of your choice.
3. `make up`: start the data lake and the database.
4. `make test`: run the tests.

`make down` stops the services and keeps the data. `make help` lists every command. The ingestion pipeline is still being built; see [TODO.md](TODO.md) for progress.

## Local addresses

The services run after `make up` and are reachable only from your own computer.

| Service | Address | Open with | Login (from `.env`) |
|---|---|---|---|
| RustFS console (data lake files) | http://localhost:9001/rustfs/console/ | Browser | `S3_ACCESS_KEY` / `S3_SECRET_KEY` |
| RustFS S3 API | `http://localhost:9000` | Code (e.g. `boto3`) | `S3_ACCESS_KEY` / `S3_SECRET_KEY` |
| PostgreSQL (warehouse) | `localhost:5432`, database `travellake` | Database client (e.g. DBeaver) | `POSTGRES_USER` / `POSTGRES_PASSWORD` |
