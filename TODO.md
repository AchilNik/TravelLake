# TravelLake — Project TODO

> A travel-data pipeline: ingest sights, destination guides, country facts, weather and holidays from public APIs
> into a data lake, clean and unify them, and serve a star-schema warehouse.
> Goal: a data engineering portfolio project with a reproducible, tested, documented pipeline.

**Last updated:** 2026-12-28
**Legend:** `[ ]` to do · `[~]` in progress · `[x]` done · `[!]` blocked
**Priority:** 🔴 vital (the project doesn't work without it) · 🟠 important · 🟢 secondary / bonus

---

## 0. How to use this file

- Work **top to bottom**. Phases 0–5 are the vital core; everything after builds on them.
- Each task has an ID (e.g. `2.3`). Use it in commit messages: `feat(2.3): raw writer with content hash`.
- A task is only done when its **Done when** line is true. Tick the box and add the date.
- If a decision changes, update the **Decisions** table (section 2) and note why in the **Changelog** (section 12).

---

## 1. Project diagrams

### 1.1 Architecture (data flow)

```mermaid
flowchart LR
    subgraph SRC["Sources (public APIs)"]
        OSM["OpenStreetMap\nOverpass\n(no key)"]
        WV["Wikivoyage / Wikipedia\nREST (no key)"]
        WD["Wikidata\nattractions + country facts\n(no key)"]
        PV["Wikipedia Pageviews\n(no key)"]
        OM["Open-Meteo\n(no key)"]
        OH["OpenHolidays\n(no key)"]
        MY[("MySQL project\n(optional source)")]
    end

    subgraph ORCH["Orchestration: Airflow"]
        direction TB
        T1["Extract tasks"] --> T2["Bronze to Silver"] --> T3["Silver to Gold"] --> T4["Tests / quality"]
    end

    subgraph LAKE["Data lake: RustFS (S3-compatible)"]
        BR["BRONZE\nraw JSON, unchanged\npartitioned by source/date"]
        SI["SILVER\ncleaned Parquet\nunified, deduplicated"]
    end

    subgraph WH["Warehouse: PostgreSQL"]
        GO["GOLD\nstar schema\nfacts + dimensions"]
    end

    subgraph SERVE["Serving"]
        BI["Dashboard\nMetabase / Streamlit"]
        API["REST API\n(optional)"]
        ML["Spark ML\nsimilar places / clusters\n(optional)"]
    end

    OSM --> T1
    WV --> T1
    WD --> T1
    PV --> T1
    OM --> T1
    OH --> T1
    MY -.-> T1

    T1 --> BR
    BR --> T2 --> SI
    SI --> T3 --> GO
    GO --> BI
    GO --> API
    SI --> ML --> GO
    T4 -.checks.-> SI
    T4 -.checks.-> GO
```

### 1.2 Target data model (gold layer, star schema)

```mermaid
erDiagram
    DIM_COUNTRY ||--o{ DIM_CITY : contains
    DIM_CITY ||--o{ FACT_ATTRACTION : has
    DIM_CATEGORY ||--o{ FACT_ATTRACTION : classifies
    DIM_CITY ||--o{ FACT_TRANSPORT_POINT : "is served by"
    DIM_SOURCE ||--o{ FACT_TRANSPORT_POINT : "came from"
    DIM_SOURCE ||--o{ FACT_ATTRACTION : "came from"
    DIM_DATE ||--o{ FACT_WEATHER_MONTHLY : "measured in"
    DIM_CITY ||--o{ FACT_WEATHER_MONTHLY : has
    DIM_COUNTRY ||--o{ FACT_HOLIDAY : has
    DIM_DATE ||--o{ FACT_HOLIDAY : "falls on"

    DIM_COUNTRY {
        int country_key PK
        string iso2
        string iso3
        string name
        string continent
        string wikidata_qid
        date valid_from
        date valid_to
        bool is_current
    }
    DIM_CITY {
        int city_key PK
        int country_key FK
        string name
        float lat
        float lon
        string wikidata_qid
        string image_url
        string image_license
    }
    DIM_CATEGORY {
        int category_key PK
        string name
        string parent_name
    }
    DIM_SOURCE {
        int source_key PK
        string name
        string license
        string base_url
    }
    DIM_DATE {
        int date_key PK
        date full_date
        int year
        int month
    }
    FACT_ATTRACTION {
        bigint attraction_key PK
        string attraction_id
        int city_key FK
        int category_key FK
        int source_key FK
        string name
        float lat
        float lon
        string wikidata_qid
        float popularity_score
        string description
        string image_url
        timestamp loaded_at
    }
    FACT_TRANSPORT_POINT {
        bigint transport_point_key PK
        int city_key FK
        int source_key FK
        string osm_type
        bigint osm_id
        string transport_type
        string name
        string iata_code
        float lat
        float lon
        string wikidata_qid
        float distance_to_centre_km
        timestamp loaded_at
    }
    FACT_WEATHER_MONTHLY {
        int city_key FK
        int date_key FK
        float avg_temp_c
        float total_precip_mm
    }
    FACT_HOLIDAY {
        int country_key FK
        int date_key FK
        string holiday_name
        string type
    }
```

### 1.3 Roadmap (phase dependencies)

```mermaid
flowchart TD
    P0["Phase 0\nFoundation 🔴"] --> P1["Phase 1\nAPI exploration 🔴"]
    P1 --> P2["Phase 2\nBronze ingestion 🔴"]
    P2 --> P3["Phase 3\nSilver cleaning 🔴"]
    P3 --> P4["Phase 4\nGold warehouse 🔴"]
    P4 --> P5["Phase 5\nOrchestration 🔴"]
    P5 --> P6["Phase 6\nData quality 🟠"]
    P5 --> P7["Phase 7\nCI/CD + reproducibility 🟠"]
    P6 --> P8["Phase 8\nDocs + portfolio 🟠"]
    P7 --> P8
    P4 --> S1["Secondary: images 🟢"]
    P4 --> S2["Secondary: Spark ML 🟢"]
    P4 --> S3["Secondary: dashboard + API 🟢"]
    P2 --> S4["Secondary: MySQL as source 🟢"]
    P8 --> S5["Secondary: scale tests, cloud, streaming 🟢"]
```

### 1.4 Folder structure (target)

```text
TravelLake/
├── README.md
├── TODO.md
├── docker-compose.yml
├── Makefile
├── .env.example            # placeholders only, never real keys
├── .gitignore
├── pyproject.toml
├── docs/
│   ├── architecture.md
│   ├── sources.md          # profile of each API (fields, limits, licence)
│   ├── data_dictionary.md
│   └── decisions/          # short ADRs: why RustFS, why Postgres, ...
├── postman/                # exported collection + environment (no keys)
├── samples/                # one real response per API (fixtures)
├── seeds/
│   ├── countries.csv       # ISO codes and Wikidata IDs
│   └── cities.csv          # the cities in scope
├── ingestion/
│   ├── base.py             # connector interface
│   ├── http_client.py      # retries, rate limit, user-agent
│   ├── storage.py          # raw writer (bronze)
│   └── connectors/
│       ├── osm.py
│       ├── wikivoyage.py
│       ├── wikidata.py
│       ├── wikimedia_pageviews.py
│       ├── open_meteo.py
│       └── open_holidays.py
├── transform/
│   ├── silver/             # PySpark jobs: bronze -> silver
│   └── gold/               # SQL / dbt: silver -> gold
├── warehouse/
│   ├── ddl/                # CREATE TABLE scripts
│   └── dbt/                # models, tests, docs
├── orchestration/
│   └── dags/               # Airflow DAGs
├── quality/                # Great Expectations / custom checks
├── tests/
│   ├── unit/
│   └── integration/
└── .github/workflows/      # CI
```

---

## 2. Decisions so far

| Topic                   | Decision                                                                   | Why                                                       | Status            |
| ----------------------- | -------------------------------------------------------------------------- | --------------------------------------------------------- | ----------------- |
| Raw layer               | Files (JSON) in RustFS, partitioned by source and date                     | Mirrors S3/GCS, keeps exact API responses, reprocessable  | Agreed            |
| Clean layer             | Parquet in RustFS                                                          | Columnar, compressed, Spark-native                        | Agreed            |
| Lake storage            | RustFS (was MinIO)                                                         | MinIO is archived, its images can't be pulled; see ADR 001 | Agreed           |
| Gold layer              | PostgreSQL (alt: MySQL, DuckDB)                                            | Strong dimensional modelling, JSONB, PostGIS, dbt support | Agreed (can swap) |
| Orchestration           | Apache Airflow                                                             | Most requested scheduler in job postings                  | Proposed          |
| Transform               | PySpark (silver), dbt (gold)                                               | Matches typical DE stacks                                 | Proposed          |
| Join key across sources | Wikidata QID, plus ISO alpha-2 for countries, plus name and distance as fallback; attractions get our own permanent ID | Only 23% of OSM attractions have a QID, and source IDs can change; see `docs/data_dictionary.md` | Agreed |
| Attraction popularity   | Wikidata + Wikipedia Pageviews (was OpenTripMap)                           | OpenTripMap sign-up is broken; see ADR 002                | Agreed            |
| Transport points        | From OSM, in their own fact table, not mixed with attractions              | Busy stations would distort attraction popularity         | Agreed            |
| Country facts           | Wikidata + `seeds/countries.csv` (was REST Countries)                      | REST Countries forbids storing its data; see ADR 003      | Agreed            |
| Images                  | Store URL + licence + author, do not copy files                            | Avoids redistribution/licence issues                      | Proposed          |
| Project name            | **TravelLake** (alt: Atlas)                                                | Descriptive for recruiters                                | Open              |

---

## 3. PHASE 0 — Foundation 🔴

> Nothing else can start until this is done. Goal: a clean repo you can run with one command.

### 0.1 🔴 Create the repository and name it

- [x] Create a GitHub repo (`travellake` or your chosen name). Initialise with a README stub and a licence (MIT is a safe default). *(2026-12-22: repo `TravelLake`, README, MIT licence)*
- [x] Clone it locally and create the folder structure from section 1.4 (empty folders need a `.gitkeep`). *(2026-12-22)*
- **Why:** a clear structure is the first thing a recruiter sees.
- **Done when:** the repo exists, the structure is pushed, and the README has the project name and a one-line description.

### 0.2 🔴 Git hygiene and secrets handling

- [x] Add a `.gitignore` covering `.env`, `data/`, `__pycache__/`, `.venv/`, Docker volumes, IDE files. *(2026-12-22; also ignores `CLAUDE.md` and `.claude/`)*
- [x] Create `.env.example` with placeholders: `RESTCOUNTRIES_API_KEY=`, `OPENTRIPMAP_API_KEY=`, `POSTGRES_USER=`, `POSTGRES_PASSWORD=`, `MINIO_ROOT_USER=`, `MINIO_ROOT_PASSWORD=`. *(2026-12-22; also `CONTACT_EMAIL`, `POSTGRES_DB/HOST/PORT`, `MINIO_ENDPOINT`)*
- [x] Copy it to `.env` locally and fill in real values. **Never commit `.env`.** *(Copied 2026-12-22; Postgres and storage credentials filled in 2026-12-26, with `MINIO_*` renamed to `S3_*`; contact email still to add; API keys in 0.3.)* *(2026-12-28: no contact email needed any more, the User-Agent links to the GitHub repo.)*
- [x] Optional: add a pre-commit hook (e.g. `gitleaks`) that blocks commits containing secrets. *(2026-12-22: gitleaks v8.30.1 in `.pre-commit-config.yaml`, connected by `make install`; other hooks follow in 7.3.)*
- **Why:** a leaked key in git history is a red flag for reviewers, and hard to undo.
- **Done when:** `git status` never shows `.env`, and `.env.example` is committed.

### 0.3 🔴 Create accounts and get API keys

- [x] ~~**REST Countries v5**: get a key.~~ *(Done and tested, then dropped 2026-12-26: its terms forbid storing the data. Replaced by Wikidata; see `docs/decisions/003-wikidata-for-country-facts.md`.)*
- [x] ~~**OpenTripMap**: get a key.~~ *(Dropped 2026-12-26: its sign-up kept failing with a `500` error. Replaced by Wikidata + Wikipedia Pageviews, which need no key; see `docs/decisions/002-wikidata-and-pageviews-for-attractions.md`.)*
- [x] ~~Put the REST Countries key in `.env`.~~ *(No longer needed: no source uses a key.)*
- [x] Skip anything that asks for a credit card, and note it here if so. *(None did.)*
- **Why:** this is the only keyed source; the rest need no key (verify in Postman, see 1.1).
- **Done when:** the key works in a Postman request (a `200` response, not `401`/`403`).

### 0.4 🔴 Python environment

- [x] Pick Python 3.11 or 3.12. Create a virtual environment (`uv`, `poetry` or `venv`). *(2026-12-22: Python 3.12 via `uv`, pinned in `.python-version`)*
- [x] Create `pyproject.toml` with dependencies: `requests` or `httpx`, `tenacity` (retries), `pydantic`, `pandas` or `polars`, `pyarrow`, `boto3` (MinIO client), `pytest`, `python-dotenv`. *(2026-12-22: chose `requests` and `pandas`)*
- [x] Add dev tools: `ruff` (lint + format), `mypy` (optional), `pre-commit`. *(2026-12-22: `ruff`, `pytest`, `pre-commit`; `mypy` skipped for now. Makefile has `install`, `lint`, `format`, `test`.)*
- **Done when:** `make install` (or the equivalent) builds the environment from scratch.

### 0.5 🔴 Docker Compose skeleton

- [x] Write `docker-compose.yml` with **RustFS** and **PostgreSQL** first (Airflow and Spark are added in later phases). *(2026-12-26)*
- [x] RustFS: ports 9000 (API) and 9001 (console), credentials from `.env`, a named volume. Add an init step that creates the buckets `bronze` and `silver`. *(2026-12-26)*
- [x] PostgreSQL: port 5432, credentials from `.env`, a named volume, and an init script that creates schemas `staging` and `warehouse`. *(2026-12-26)*
- [x] Add healthchecks for both services. *(2026-12-26)*
- **Done when:** `docker compose up -d` starts both; you can open the RustFS console and connect to Postgres with a client (DBeaver / psql).

### 0.6 🔴 Define the project scope

- [x] Choose the initial list: **~10 countries and ~50 cities** (mix regions, include Greece). Put it in `seeds/cities.csv` with columns `city, country_iso2, lat, lon, wikidata_qid` (fill QIDs later if unknown). *(2026-12-26: Europe only to start, 10 countries with 5 cities each; QIDs and coordinates from Wikidata)*
- [x] Write 3–5 **business questions** the warehouse should answer: *(2026-12-26)*
    1. Which attractions are most popular per city and category?
    2. What is the best month to visit a city (weather, plus holidays)?
    3. Which cities have the most museums per capita (or per km²)?
    4. Which attractions are similar to a given one?
    5. Which five cities are closest to a chosen city?
    6. How do you reach a city and its attractions (airports, stations, ferry terminals)? *(added 2026-12-26)*
- **Why:** scope keeps the project finishable and tells you which fields you need.
- **Done when:** the seed file and the question list are in the repo (`docs/scope.md`).

### 0.7 🟠 Makefile with common commands

- [x] Targets: `install`, `up`, `down`, `lint`, `test`, `clean`. *(2026-12-26; `ingest` moved to 2.4, because there is nothing to run yet)*
- **Done when:** a newcomer can run the project from the README using only `make` commands.

---

## 4. PHASE 1 — API exploration 🔴

> Goal: know exactly what each API returns _before_ writing connectors.

### 1.1 🔴 Build a Postman collection per source

- [x] Create a collection **TravelLake** with environment variables: base URLs per source. *(2026-12-26: `postman/`, 12 requests; also `{{contact_email}}`, `{{lat}}`, `{{lon}}`)*
- [x] Add at least these requests (verify each URL against the live docs, since APIs change): *(2026-12-26: all 12 returned `200` from a script)*
    - **Open-Meteo**: forecast and the historical archive endpoint (latitude, longitude, dates, daily variables).
    - **Overpass**: `POST https://overpass-api.de/api/interpreter` with a `tourism=attraction` query for one city. Keep a small `out` limit while testing. A second query gets transport points.
    - **Wikivoyage / Wikipedia**: `page/summary/{title}` and the full-extract endpoint.
    - **OpenHolidays**: `Countries` and `PublicHolidays` for one country and year.
    - **Wikidata** (SPARQL): country facts by Wikidata ID; attractions within a radius of a city, with types, image and number of Wikipedia languages. Tried Kiruna: only 8 places within 5 km have 10+ languages (Athens: 244 or more), so use a low cut-off or none.
    - **Wikipedia Pageviews**: monthly views for one article. Limits for all Wikimedia APIs (new in 2026, may change): 200 requests/minute with a proper User-Agent, 10 without; at most 3 at once.
- [x] Import the two files into Postman, run them, and check you can explain each request. *(2026-12-26)*
- [x] Draft the list of allowed attraction types. *(2026-12-26: see `docs/scope.md`; the matching Wikidata type IDs follow in 2.4.7)*
- **Done when:** every request returns `200` with real data, and you can explain each one.

### 1.2 🔴 Save sample responses

- [x] Save one real response per endpoint in `samples/` (e.g. `samples/osm_athens_attractions.json`). *(2026-12-26: 12 files, licences in `samples/README.md`)*
- [x] Remove anything sensitive (keys never appear in bodies, but check). *(2026-12-26: no key or contact email found)*
- **Why:** they become test fixtures and README material.
- **Done when:** `samples/` has one file per endpoint used.

### 1.3 🔴 Profile every source

- [x] For each source fill a section in `docs/sources.md`: purpose, auth, base URL and version, rate limits, pagination, key fields, **unique identifiers**, nullable fields, languages, update frequency, **licence and attribution requirement**.
- [x] Note surprises (e.g. in Wikidata, `NL` is the whole Kingdom of the Netherlands), and check each source's terms on **storing** data. *(2026-12-26: all services we use allow it)*
- **Done when:** all sources are documented and you know what you can and can't rely on.

### 1.4 🔴 Decide join keys and the unified entities

- [x] List the entities: **Country**, **City**, **Attraction**, **Category**, **TransportPoint**, **WeatherMonthly**, **Holiday**. *(2026-12-28)*
- [x] For each entity decide the canonical key: Country = ISO alpha-2; City = Wikidata QID (fallback: name + country + coordinates); Attraction = our own permanent ID, linked to its Wikidata and OSM IDs; TransportPoint = OSM type + id. *(2026-12-28)*
- [x] Check how often attractions actually have a Wikidata QID in your sample data. This decides how hard the matching in Phase 3 is. *(2026-12-28: measured live in 6 cities: 23% have a QID, 42% only a name, 35% neither)*
- **Done when:** `docs/data_dictionary.md` has the entity list, the keys, and a source-to-field mapping table.

### 1.5 🟠 Check image availability

- [x] In your samples, note which sources return images or image links (Wikipedia thumbnail, Wikidata image property, OSM `image` / `wikimedia_commons` tags) and under which licences. *(2026-12-28: see "Images" in `docs/sources.md`)*
- **Done when:** `docs/sources.md` has an "images" paragraph per source (details in Secondary task S1).

---

## 5. PHASE 2 — Bronze ingestion (raw layer) 🔴

> Goal: reliably copy API responses into RustFS, unchanged, with metadata.

### 2.1 🔴 Connector interface

- [x] In `ingestion/base.py` define an abstract `Connector` with: `name`, `fetch(params) -> iterable of raw responses`, and `partition_key()`. *(2026-12-28)*
- [x] Every connector returns raw payloads plus request metadata; no cleaning here. *(2026-12-28: `RawResponse` keeps the exact bytes)*
- **Why:** new sources can be added without touching the rest (an extensibility story for the README).
- **Done when:** one dummy connector passes through the interface in a unit test.

### 2.2 🔴 Robust HTTP client

- [x] One shared client with: timeouts, **retries with exponential backoff** (on 429/5xx), a **rate limiter** per source, a proper `User-Agent`, and API-key injection from environment variables. *(2026-12-28; key injection left out, because no source needs a key)*
- [x] Log request URL (without keys), status, duration, and retry count. *(2026-12-28; the URL is logged without any parameters)*
- [x] Fail loudly on unexpected statuses. Treat `success: false` bodies, and an Overpass `remark` about an error, as errors too (this is what the REST Countries deprecation looked like). *(2026-12-28; each connector gives the client its own `check_body`)*
- **Done when:** unit tests simulate 429, 500 and timeouts, and the client behaves correctly.

### 2.3 🔴 Raw writer (bronze storage)

- [ ] Path convention: `bronze/source=<name>/entity=<type>/ingest_date=YYYY-MM-DD/<request-id>.json`.
- [ ] Write an **envelope**: `{ source, endpoint, request_params, fetched_at, http_status, api_version, content_sha256, payload }`.
- [ ] Never overwrite an existing file; a new run creates new files.
- **Why:** immutability allows reprocessing without re-calling rate-limited APIs.
- **Done when:** running a connector twice produces two distinct partitions and nothing is overwritten.

### 2.4 🔴 Connectors (one at a time, in this order)

Do them in order of value and simplicity; finish each (including a unit test using a file from `samples/`) before the next.

- [ ] **2.4.1 Open-Meteo** (simple, no key): monthly history for each city in the seed file. Long date ranges count as several calls, so limit by cost, not by number of requests.
- [ ] **2.4.2 Wikidata, country facts**: population, area, capital and continent for `seeds/countries.csv`, looked up by Wikidata ID.
- [ ] **2.4.3 OpenHolidays**: public holidays per country per year. *(Doesn't cover Greece: add `seeds/holidays_gr.csv` from an official source, with a test that fails when the current year is missing.)*
- [x] ~~**2.4.4 Nominatim** (geocoding)~~ *(Dropped 2026-12-26: `seeds/cities.csv` already has coordinates and Wikidata IDs.)*
- [ ] **2.4.5 Overpass** (attractions and transport points): one query of each kind per city; attractions within 10 km, airports within 50 km, other transport within 10 km; respect the timeout and usage policy.
- [ ] **2.4.6 Wikivoyage / Wikipedia**: summary, thumbnail and extract per city and per attraction with a QID or title.
- [ ] **2.4.7 Wikidata, attractions** (extends the 2.4.2 connector): attractions near each city within 10 km (same as OSM), limited to the types in `docs/scope.md` (look up their Wikidata IDs first).
- [ ] **2.4.8 Wikipedia Pageviews**: monthly views for the articles linked from 2.4.7.
- [ ] Add `make ingest` with the first connector: runs ingestion for the seed cities. *(Moved from 0.7.)*
- **Done when:** each connector writes valid bronze files for all seed cities and has at least one test.

### 2.5 🔴 Incremental loading and idempotency

- [ ] Decide per source: **full refresh** (small, static: countries, holidays) or **incremental** (attractions: re-fetch only when stale or new).
- [ ] Add a small state table or JSON (`_state/<source>.json`) with the last successful run and a per-record hash.
- [ ] Re-running the same day must not duplicate or break anything.
- **Done when:** running ingestion twice gives the same silver result, and a changed record is detected by its hash.

### 2.6 🟠 Connector tests

- [ ] Unit tests use saved fixtures (no live network). Add one _optional_ marked integration test per connector that hits the real API (skipped in CI).
- **Done when:** `make test` passes offline.

---

## 6. PHASE 3 — Silver (cleaning and unification) 🔴

> Goal: turn messy per-source JSON into typed, deduplicated, unified Parquet.

### 3.1 🔴 Set up PySpark (or start with pandas/polars, then port)

- [ ] Add a Spark service to Docker Compose (or run locally), configured with S3A access to RustFS (endpoint, credentials, path-style access).
- [ ] Prove it with a trivial job: read one bronze file, write one Parquet file to `silver`.
- **Tip:** if Spark setup blocks you, prototype transforms in pandas first and port later. Don't stall the project on infrastructure.
- **Done when:** a Spark job reads from and writes to RustFS.

### 3.2 🔴 Flatten each source into a typed table

- [ ] Per source, write a job: parse JSON, **flatten nested fields**, select needed columns, cast types, parse dates, keep `source`, `source_record_id`, `fetched_at`.
- Target tables: `silver.countries`, `silver.cities`, `silver.attractions_osm`, `silver.transport_points`, `silver.attractions_wikidata`, `silver.pageviews_monthly`, `silver.guides_wikivoyage`, `silver.weather_monthly`, `silver.holidays`.
- [ ] Write as Parquet **partitioned** (e.g. by `source` / `country_iso2`).
- **Done when:** every silver table exists, has an explicit schema, and loads in a notebook for inspection.

### 3.3 🔴 Standardise

- [ ] Country codes to ISO alpha-2 (and alpha-3), consistent names (trim, Unicode normalise).
- [ ] Coordinates as `double` lat/lon within valid ranges; decide a single CRS (WGS84).
- [ ] Categories mapped to a **small common taxonomy** (e.g. museum, historic site, nature, religious, viewpoint, other) with a mapping table kept in `seeds/category_mapping.csv`.
- [ ] Transport points: map OSM tags to `airport`, `train_station`, `metro_station`, `bus_station`, `ferry_terminal`. Unnamed points go to the rejects with a reason. Merge duplicates (same type and name, close together). A point near two cities is kept once per city.
- [ ] Languages and text: pick a primary language (English), keep the original name in a separate column.
- **Done when:** a mapping table covers every source category, and unmapped ones land in `other` with a warning count.

### 3.4 🔴 Entity resolution (the hard part)

- [ ] Rule 1: match on Wikidata QID when both sides have one.
- [ ] Rule 2: otherwise match on **normalised name + distance** (e.g. same name within 150 m, or fuzzy name similarity above a threshold and within 300 m).
- [ ] Store the match method and a confidence score per link in `silver.attraction_links`. Look for an existing link before creating an `attraction_id`, so IDs stay the same.
- [ ] Use pairs that share a QID as known answers to test rule 2 (hide the QID, then check whether name + distance finds the same pair).
- [ ] Review a random sample of 50 matches by hand; record precision and the false-positive cases in `docs/entity_resolution.md`.
- **Why:** this is the best "real data engineering" talking point in the project.
- **Done when:** the same real-world attraction from OSM and Wikidata produces **one** unified record, with measured match quality.

### 3.5 🔴 Deduplication and survivorship

- [ ] Within a source, deduplicate by `source_record_id` keeping the latest `fetched_at`.
- [ ] Across sources, define **survivorship rules** per field (e.g. name from Wikidata, coordinates from OSM, description from Wikivoyage, popularity from Wikidata language count and Pageviews).
- **Done when:** `silver.attractions` has one row per unified attraction, with the lineage of each field documented.

### 3.6 🟠 Data contracts and quarantine

- [ ] Define the expected schema per silver table (pydantic models or a Spark schema).
- [ ] Rows failing validation (null coordinates, invalid country, out-of-range values) go to `silver_rejects/` with a reason code instead of being silently dropped.
- **Done when:** a deliberately broken sample file ends up in the rejects with the correct reason.

### 3.7 🟠 Transform tests

- [ ] Unit tests for the standardisation and matching functions with small hand-made DataFrames, including edge cases (accents, duplicates, missing QIDs).
- **Done when:** the tests cover each matching rule.

---

## 7. PHASE 4 — Gold (warehouse) 🔴

> Goal: a PostgreSQL star schema that answers the business questions.

### 4.1 🔴 Write the DDL

- [ ] Create `warehouse/ddl/` scripts for the model in section 1.2: `dim_country`, `dim_city`, `dim_category`, `dim_source`, `dim_date`, `fact_attraction`, `fact_transport_point`, `fact_weather_monthly`, `fact_holiday`.
- [ ] Use surrogate keys for dimensions, keep natural keys (`iso2`, `wikidata_qid`) as unique columns.
- [ ] Add primary keys, foreign keys and `NOT NULL` where required; add indexes on foreign keys and on `(lat, lon)`.
- [ ] Document the **grain** of each fact table in `docs/data_dictionary.md` (e.g. `fact_attraction`: one row per unified attraction; `fact_transport_point`: one row per transport point per city it serves).
- **Done when:** the DDL runs on an empty database without errors.

### 4.2 🔴 Load dimensions, then facts

- [ ] Silver Parquet to Postgres via Spark JDBC or a Python loader, into `staging.*` tables first.
- [ ] Upsert into dimensions with `INSERT ... ON CONFLICT DO UPDATE`.
- [ ] Load facts with lookups of the surrogate keys; unknown members get a default "Unknown" dimension row instead of null FKs.
- [ ] Make every load **idempotent** (re-run safe).
- **Done when:** running the load twice leaves identical row counts.

### 4.3 🟠 Slowly changing dimension (SCD Type 2)

- [ ] Apply SCD2 to `dim_country` (or `dim_city`): when a tracked attribute changes, close the old row (`valid_to`, `is_current = false`) and insert a new one.
- [ ] Demonstrate with a simulated change (e.g. edit a sample record) and show both versions in a query.
- **Done when:** a test proves history is kept after a change.

### 4.4 🟠 dbt for the gold layer

- [ ] Add a dbt project in `warehouse/dbt/` with sources pointing to `staging.*`, models for dims/facts, and **tests**: `unique`, `not_null`, `relationships`, `accepted_values`.
- [ ] Generate dbt docs (lineage graph) and screenshot it for the README.
- **Done when:** `dbt build` runs green and the lineage graph renders.

### 4.5 🟠 Marts and analysis views

- [ ] Create views/tables that answer each business question from 0.6 (e.g. `mart_best_month_to_visit`, `mart_top_attractions_per_city`).
- [ ] Add 5–10 saved SQL queries in `docs/example_queries.sql` with comments.
- **Done when:** each business question has a working query and a sample result in the docs.

### 4.6 🟢 PostGIS (optional but valuable)

- [ ] Enable PostGIS, add a geometry column to attractions, add a GiST index, and write a "within N km" query.
- **Done when:** a nearby-attractions query runs with the index (check `EXPLAIN`).

---

## 8. PHASE 5 — Orchestration (Airflow) 🔴

> Goal: one scheduled, observable pipeline instead of scripts run by hand.

### 5.1 🔴 Add Airflow to Docker Compose

- [ ] Use the official image (or the official compose file as a base) with a metadata Postgres (separate DB from the warehouse), webserver, scheduler, and mounted `dags/`, `ingestion/`, `transform/`.
- [ ] Load secrets via Airflow Connections/Variables or environment variables, not hardcoded.
- **Done when:** the Airflow UI opens and a "hello" DAG runs.

### 5.2 🔴 Main DAG

- [ ] Structure: `extract_<source>` (parallel) → `bronze_validation` → `silver_transforms` → `entity_resolution` → `load_gold` → `quality_checks` → `notify`.
- [ ] Configure `retries`, `retry_delay`, `execution_timeout`, `max_active_runs=1`, and a sensible schedule (daily or weekly; weather and attractions change slowly).
- [ ] Use parameters (`ds`, source lists) so a backfill for a past date works.
- **Done when:** a full run succeeds end to end and a failed task can be retried from the UI.

### 5.3 🟠 Failure handling and alerts

- [ ] Add `on_failure_callback` that logs (or sends an email or Slack message if you set one up).
- [ ] Test by breaking a key (set a wrong API key) and confirm the DAG fails visibly, not silently.
- **Done when:** a deliberate failure produces a clear error in the UI and logs.

### 5.4 🟠 Pipeline run audit table

- [ ] Create `warehouse.pipeline_runs` (run_id, started_at, finished_at, status) and `warehouse.source_load_audit` (run_id, source, rows_read, rows_loaded, rows_rejected).
- [ ] Write to them from the DAG.
- **Done when:** after each run you can see row counts per source.

---

## 9. PHASE 6 — Data quality and observability 🟠

### 6.1 🟠 Quality checks at each layer

- [ ] Bronze: file exists, HTTP status OK, non-empty payload, schema version unchanged.
- [ ] Silver: no null keys, valid coordinate ranges, valid ISO codes, row-count within ±X% of the previous run, duplicate rate below a threshold.
- [ ] Gold: dbt tests plus referential integrity, no orphan facts, freshness (`loaded_at` recent).
- [ ] Use Great Expectations, dbt tests or plain SQL checks. Pick one and stick to it.
- **Done when:** a deliberately corrupted file makes the DAG fail at the right step.

### 6.2 🟠 Schema drift detection

- [ ] Compare each new bronze payload's key structure to the last known schema; alert on removed or renamed fields.
- **Why:** this is exactly how the REST Countries v1–v4 shutdown would have been caught.
- **Done when:** removing a field from a fixture triggers a drift warning.

### 6.3 🟢 Basic observability

- [ ] Structured logging (JSON) with `run_id` and `source` in every line.
- [ ] A simple Metabase/Streamlit page showing the latest run status, row counts, and reject counts.
- **Done when:** you can answer "did last night's run work, and how many rows?" in one place.

---

## 10. PHASE 7 — CI/CD and reproducibility 🟠

### 7.1 🟠 GitHub Actions pipeline

- [ ] On every push/PR: install dependencies, run `ruff`, run `pytest` (offline unit tests), and optionally `sqlfluff` on SQL and `dbt parse`.
- [ ] Use repository **secrets** for any key; for tests use fixtures instead.
- [ ] Add a CI status badge to the README.
- **Done when:** a PR with a failing test shows a red check.

### 7.2 🟠 One-command start

- [ ] `make up && make seed && make run` (or similar) brings up the stack, creates buckets and schemas, and runs the pipeline for 2–3 sample cities.
- [ ] Test it on a clean clone (or a fresh machine/VM) to catch missing steps.
- **Done when:** a stranger can follow the README and see data in Postgres within about 15 minutes (not counting image downloads).

### 7.3 🟢 Pre-commit and code quality

- [ ] Pre-commit hooks: `ruff`, trailing whitespace, large file check, secret scan.
- **Done when:** a commit with a key-like string is rejected.

---

## 11. PHASE 8 — Documentation and portfolio 🟠

### 8.1 🟠 README

- [ ] Sections: what it does (2 sentences), **architecture diagram**, tech stack, quick start, project structure, data sources with licences, how each layer works, design decisions and trade-offs, limitations, future work.
- [ ] Include screenshots: Airflow DAG graph, RustFS buckets, dbt lineage, a dashboard or query result.
- **Done when:** someone who has never seen the project understands it in 2 minutes.

### 8.2 🟠 Design decisions and trade-offs

- [ ] Short notes in `docs/decisions/`: why files in RustFS instead of MongoDB, why Postgres, why incremental vs full refresh per source, how you matched entities, what you'd change at 100x scale (partitioning, Spark cluster, orchestration scaling, CDC).
- **Why:** interviewers ask "why" far more than "what".
- **Done when:** at least 5 decision notes exist.

### 8.3 🟠 Licences and attribution

- [ ] Add a `DATA_LICENSES.md` listing each source, its licence (OSM: ODbL; Wikivoyage: CC-BY-SA; Wikidata and Pageviews: CC0; others per their terms) and required attribution text.
- [ ] Show attribution wherever data or images are displayed.
- **Done when:** every source is listed with a link to its terms.

### 8.4 🟠 CV / LinkedIn / interview material

- [ ] Draft 2–3 CV bullet points, e.g. _"Built an end-to-end ELT pipeline (public APIs → S3-compatible data lake → Spark → PostgreSQL star schema) orchestrated with Airflow, with incremental loads, entity resolution across sources, dbt tests and CI."_
- [ ] Prepare a 3-minute walkthrough: problem → architecture → hardest problem (entity resolution, API deprecation) → results → what you'd do next.
- **Done when:** you can present it without reading notes.

---

## 12. SECONDARY TASKS 🟢

> Only start these after phases 0–5 are working. Pick what fits your target job.

### S1 🟢 City and attraction images

- [ ] Source order: Wikidata image (`P18`, always on Wikimedia Commons) → Wikipedia/Wikivoyage thumbnail (only if hosted on Commons) → generated placeholder.
- [ ] Store `image_url`, `image_author`, `image_license`, `image_source_page` in the gold layer. **Link, don't copy.** Author and licence need a separate Wikimedia Commons lookup (see `docs/sources.md`).
- [ ] Add a data-quality check for dead image links.
- **Done when:** at least 80% of seed cities have a preview with attribution.

### S2 🟢 Spark ML: similar places and clustering

- [ ] Build text features (TF-IDF) from descriptions/categories; compute cosine similarity; write `gold.similar_attractions` (top 5 per attraction).
- [ ] Optional: cluster cities by features (attractions per category, climate) with k-means.
- [ ] Evaluate by eye with 10 examples and document them.
- **Done when:** the similarity table exists and a sample query returns sensible neighbours.

### S3 🟢 Serving layer: dashboard and/or API

- [ ] Dashboard: Metabase in Docker (fastest) or Streamlit connected to the gold schema; 3–5 charts answering the business questions, and a city page with image + description + best month.
- [ ] API (optional): FastAPI with `/cities`, `/cities/{id}/attractions`, `/attractions/{id}/similar`, with OpenAPI docs.
- **Done when:** a screenshot or GIF of the dashboard is in the README.

### S4 🟢 Use the existing MySQL project as a source

- [ ] Decide what data it holds that matters here (e.g. users, bookings, reviews) and add a connector that extracts it in batch (incremental by `updated_at`), landing in bronze like any API.
- [ ] Optional: capture changes with Debezium instead.
- **Done when:** MySQL rows appear in silver and join to cities/countries in gold.

### S5 🟢 Scale and performance

- [ ] Generate synthetic data (Faker) to reach 1M+ attraction rows; measure ingestion, transform and query times.
- [ ] Compare queries before/after indexes and partitioning; record the numbers in `docs/benchmarks.md`.
- **Done when:** the README has a before/after table.

### S6 🟢 Cloud deployment

- [ ] Map components to cloud services (S3/GCS for lake, managed Postgres or BigQuery, managed Airflow or Cloud Composer) and describe it in `docs/cloud.md`.
- [ ] Optionally deploy with Terraform on a free tier. Watch costs and set budget alerts.
- **Done when:** the design is documented, and deployed if you chose to.

### S7 🟢 Streaming (only for real-time targeted roles)

- [ ] Simulate events (e.g. attraction page views) into Kafka; consume with Spark Structured Streaming into the lake.
- **Done when:** events flow end to end into a bronze/silver table.

### S8 🟢 More sources and features

- [ ] Add another API (events, airports, exchange rates, air quality) through the existing connector interface.
- [ ] Add a "trip planner" mart combining weather, holidays and attraction density.
- **Done when:** the new connector needs no changes outside `ingestion/connectors/` and the DAG config.

---

## 13. Risks and things to watch

| Risk                                                                                                               | Impact                          | Mitigation                                                                        |
| ------------------------------------------------------------------------------------------------------------------ | ------------------------------- | --------------------------------------------------------------------------------- |
| API deprecation or format change (already happened with REST Countries v1–v4)                                      | Pipeline silently loads nothing | Version pinning, status/body checks (2.2), schema drift (6.2)                     |
| Rate limits and usage policies (Overpass shared servers; Wikimedia 200 req/min) | Blocked IP, failed runs         | Rate limiter, caching, small scope, descriptive User-Agent                        |
| Terms that forbid storing data (happened with REST Countries v5)                                                   | Data must be deleted            | Read each source's terms before writing its connector (1.3)                       |
| Heavy reliance on Wikidata (countries and attractions)                                                             | Two entities fail together      | Bronze keeps earlier answers; retries (2.2)                                       |
| Licences (ODbL, CC-BY-SA, image licences)                                                                          | Legal or credit problems        | Track licence per record, attribution in README/app, link rather than copy images |
| Poor entity matching                                                                                               | Duplicate or wrong attractions  | Measure precision on a manual sample (3.4)                                        |
| Scope creep                                                                                                        | Never finishing                 | Finish phases 0–5 before any secondary task; keep the seed list small             |
| Leaked secrets                                                                                                     | Account abuse                   | `.env` ignored, secret scan, CI secrets                                           |
| Spark/Airflow setup time                                                                                           | Stalls progress                 | Prototype in pandas/polars first; use official compose files                      |
| Group/university rules (if any work derives from a course)                                                         | Academic issues                 | Keep this project independent and original                                        |

---

## 14. Open questions (decide soon)

- [ ] Final **project name**: TravelLake or Atlas (or other)?
- [ ] Gold database: **PostgreSQL** (recommended) or MySQL?
- [ ] Spark in the main path from the start, or pandas/polars first and Spark later?
- [x] Which countries/cities are in scope (list in `seeds/cities.csv`)? *(2026-12-26: 10 European countries, 50 cities; see `docs/scope.md`)*
- [x] Greek holidays: OpenHolidays doesn't list Greece. *(2026-12-26: use a small seed file, built in 2.4.3; Nager.Date's terms don't mention storing data)*
- [ ] Popularity: how do we combine language count and page views into `popularity_score`, and do we also keep monthly views as their own fact table?
- [ ] City population or area for business question 3: take it from Wikidata?
- [ ] Dashboard tool: Metabase or Streamlit?
- [ ] Will the repo be public from day one? (If so, double-check secrets before the first push.)
- [ ] Is the MySQL project part of this pipeline (S4) or kept separate?

---

## 15. Definition of done (whole project)

The project is portfolio-ready when:

- [ ] `docker compose up` plus a documented command sequence runs the whole pipeline on a clean machine.
- [ ] Data flows API → bronze → silver → gold with logged row counts at each step.
- [ ] At least **5 sources** are integrated, with **entity resolution** across at least two of them.
- [ ] The gold star schema answers all business questions from 0.6.
- [ ] Airflow runs it on a schedule, retries failures, and can backfill.
- [ ] Automated tests and data-quality checks run in CI.
- [ ] README has an architecture diagram, screenshots, trade-offs, licences and limitations.
- [ ] You can explain every design decision in an interview.

---

## 16. Changelog

| Date       | Change                                                                                               |
| ---------- | ---------------------------------------------------------------------------------------------------- |
| 2026-12-21 | File created. Stack agreed: MinIO + Parquet + PostgreSQL; REST Countries moved to v5 (key required). |
| 2026-12-22 | 0.1: done (folder structure, MIT licence). 0.2: `.gitignore` added (incl. `CLAUDE.md`, `.claude/`). Added `.gitattributes` forcing LF, because all commands run from WSL. Commits use the GitHub noreply email. `.env.example` added, local `.env` created; gitleaks hook deferred to 0.4. `explanation.md` added as a git-ignored personal study guide. 0.3: REST Countries key obtained; OpenTripMap blocked (500 error on verification email resend). 0.4: done with uv, Python 3.12, `requests` + `pandas`; first Makefile targets and an environment smoke test. 0.2: gitleaks pre-commit hook added and tested with a fake key; existing history scanned, no leaks. |
| 2026-12-26 | 0.5: done. `docker-compose.yml` with RustFS 1.1.0 and PostgreSQL 17. RustFS replaces MinIO, whose repo is archived and whose images can no longer be pulled (`docs/decisions/001-rustfs-for-object-storage.md`). `MINIO_*` variables renamed to `S3_*`. |
| 2026-12-26 | 0.6: done. `seeds/cities.csv` (10 European countries, 50 cities), `docs/scope.md` and an offline seed test. Added business question 5 (five closest cities). Found that OpenHolidays doesn't cover Greece. |
| 2026-12-26 | 0.7: done. `make up`, `make down` and `make clean` added, README quick start written. `make ingest` moved to 2.4. |
| 2026-12-26 | OpenTripMap replaced by Wikidata + Wikipedia Pageviews, because its sign-up is broken (`docs/decisions/002-wikidata-and-pageviews-for-attractions.md`). `OPENTRIPMAP_API_KEY` removed from `.env.example`; new connector tasks 2.4.7 and 2.4.8. |
| 2026-12-26 | 0.3: done. REST Countries key works in Postman. |
| 2026-12-26 | 1.1: Postman collection and environment added in `postman/`; all 15 requests verified live. Reviewed in Postman, so 1.1 is done. |
| 2026-12-26 | 1.2: 12 sample responses saved, with licences and an offline test. Found that REST Countries' terms forbid storing its data for more than 3 days; replacement to be decided. |
| 2026-12-26 | Country facts moved from REST Countries to Wikidata (`docs/decisions/003-wikidata-for-country-facts.md`). Added `seeds/countries.csv` and a country sample, so 1.2 is done. `dim_country.region` became `continent`. `RESTCOUNTRIES_API_KEY` removed: no source needs a key. |
| 2026-12-26 | 1.3: done. `docs/sources.md` profiles all seven services; all allow storing data. New open question: is Nominatim needed? |
| 2026-12-26 | Nominatim dropped: the seed file already has the coordinates. Its Postman request and sample are removed. Greek holidays will come from a seed file (2.4.3). |
| 2026-12-26 | Scope: attraction types agreed. Transport points (airports, stations, ferry terminals) added from OSM as `fact_transport_point`, with business question 6. Tested for Athens, Rhodes and Kiruna. |
| 2026-12-28 | 1.4: done. `docs/data_dictionary.md` has the entities, keys and field mapping. Attractions get our own ID (`attraction_id` added to the model), named OSM places without a QID are kept, unnamed ones are rejected, and the attraction radius is 10 km. |
| 2026-12-28 | 1.5: done. Image links and licences checked per source. Wikidata covers about 90% of places that have a QID; author and licence must be looked up on Wikimedia Commons. |
| 2026-12-28 | 2.1: done. `ingestion/base.py` has `Connector` and `RawResponse`, tested with a dummy connector. Payloads are kept as exact bytes, so the content hash matches what the API sent. |
| 2026-12-28 | 2.2: done. `ingestion/http_client.py` with timeouts, retries, a rate limit per source and logging. The User-Agent links to the public GitHub repo, so `CONTACT_EMAIL` is removed from `.env.example`. |
