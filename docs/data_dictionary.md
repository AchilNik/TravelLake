# Data dictionary

What each kind of record is, which ID identifies it, and which source fills which field. Agreed on **2026-12-28** (task 1.4). Table columns and types follow with the DDL in task 4.1.

## Entities and keys

| Entity | One record is | Key | Notes |
|---|---|---|---|
| Country | A country in `seeds/countries.csv` | ISO alpha-2 code | Looked up in Wikidata by QID, because the code `NL` there means the whole Kingdom |
| City | A city in `seeds/cities.csv` | Wikidata QID | |
| Attraction | One real place, whatever number of sources list it | Our own `attraction_id` | Linked to source IDs, see below |
| Category | One type of attraction | Our own short name, e.g. `museum` | List follows in task 3.3 |
| TransportPoint | One OSM transport object | OSM type + ID | `node/123` and `way/123` are different objects |
| WeatherMonthly | One city in one calendar month | City + year and month | |
| Holiday | One holiday in one country on one start date | Country + date + English name | Two holidays can share a date |

These keys identify the record. The gold tables also get surrogate keys (plain numbers used for joins).

## Attractions

**Our own ID.** An attraction keeps the same `attraction_id` for good, even if it gains a Wikidata ID later or its OSM ID changes. The table `silver.attraction_links` records which source records belong to it:

| Column | Meaning |
|---|---|
| `attraction_id` | Our ID |
| `source` | `wikidata` or `osm` |
| `source_record_id` | QID, or OSM type + ID such as `way/222` |
| `match_method`, `confidence` | How the link was made and how sure we are |

A job must look for an existing link before it creates an ID, so that running it again gives the same IDs.

**Which OSM places we keep**

| OSM place | Action | Popularity |
|---|---|---|
| Has a Wikidata ID | Keep; if it has no name, take it from Wikidata | Yes |
| Has a name only | Keep | Empty, meaning "unknown" (not 0) |
| Has neither | Rejects, reason `no name` | n/a |

Places without popularity count in totals but not in popularity rankings.

**Search area.** 10 km from the city centre, the same for OSM and Wikidata. Each attraction belongs to its nearest city. Totals therefore mean "within 10 km of the centre", not "inside the city limits". OSM finds a large place, such as a forest, if any part of it is inside the circle, so its centre can be further away (up to 11.7 km in Paris).

## Which source fills which field

| Entity | Field | Source field |
|---|---|---|
| Country | code, QID | `seeds/countries.csv` |
| | name, population, area, capital, continent | Wikidata: label, `P1082`, `P2046`, `P36`, `P30` |
| City | name, country, coordinates, QID | `seeds/cities.csv` |
| | description | Wikivoyage: `extract` |
| Attraction | name | Wikidata label, else OSM `name:en`, else OSM `name` |
| | coordinates | OSM `lat`/`lon` or `center`, else Wikidata `P625` |
| | category | Wikidata `P31`; OSM `tourism`, `historic`, `amenity`, `leisure`, `place`, `natural` |
| | description | Wikivoyage or Wikipedia: `extract` |
| | popularity | Wikidata `sitelinks`; Pageviews `views` |
| | image link | Wikidata `P18`; Wikipedia `thumbnail` (see task 1.5) |
| TransportPoint | type | OSM `aeroway`, `railway`, `amenity` |
| | name, airport code, coordinates | OSM `name`, `iata`, `lat`/`lon` or `center` |
| WeatherMonthly | temperature, rain | Open-Meteo `temperature_2m_mean`, `precipitation_sum` (daily, combined into months) |
| Holiday | date, name, type, national or regional | OpenHolidays `startDate`, `name`, `type`, `nationwide`; a seed file for Greece |

Which source wins when several have a value is a first proposal; task 3.5 makes it final.

## How often OSM attractions have a Wikidata ID

Measured with Overpass on 2026-12-28, in six cities of different sizes, within 10 km of the centre.

| City | Places | Wikidata ID | Name only | Neither |
|---|---|---|---|---|
| Paris | 3,566 | 39% | 41% | 19% |
| Athens | 3,970 | 7% | 40% | 52% |
| Kraków | 1,186 | 32% | 49% | 20% |
| Rhodes | 401 | 9% | 41% | 50% |
| Český Krumlov | 296 | 21% | 39% | 41% |
| Kiruna | 35 | 17% | 51% | 31% |
| **All** | **9,454** | **23%** | **42%** | **35%** |

By type (each place counted once, under the first type that fits):

| Type | Places | Wikidata ID | Name only | Neither |
|---|---|---|---|---|
| Museums | 437 | 61% | 38% | 1% |
| Religious buildings | 1,886 | 40% | 50% | 10% |
| Historic sites | 717 | 33% | 48% | 19% |
| Other `tourism=attraction` | 732 | 18% | 71% | 11% |
| Natural sights | 427 | 16% | 48% | 36% |
| Squares | 503 | 15% | 69% | 16% |
| Parks | 4,452 | 14% | 31% | 55% |
| Viewpoints | 300 | 2% | 18% | 80% |

**5 km or 10 km?**

| Distance from centre | Places | With a Wikidata ID |
|---|---|---|
| 0 to 5 km | 4,583 | 1,442 (31%) |
| 5 to 10 km | 4,871 | 733 (15%) |

A smaller share of the outer ring has a Wikidata ID, but it still adds 733 such places to the 1,442 in the centre (51% more), so we keep 10 km.

**What this means**
- About a third of places are rejected, mostly unnamed parks.
- Of the 6,116 we keep, 36% can be matched by ID. The other 64% can only be matched by name and distance, and many may have no Wikidata record at all.
- Coverage differs a lot between cities, so compare popularity across cities with care.
- Several OSM objects can share one QID (28 repeats in the sample), and one tag can hold several QIDs (1 case).

**Tags used:** `tourism` = museum, attraction, viewpoint; `historic` = monument, castle, palace, archaeological_site, ruins, fort, city_gate; `amenity=place_of_worship`; `leisure=park`; `place=square`; `natural` = beach, peak, cave_entrance, waterfall. The final list is set in task 2.4.5. `historic=memorial` was left out because it includes many small plaques.

Data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.
