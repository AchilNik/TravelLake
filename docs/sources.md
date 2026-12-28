# Data sources

What each source gives us, its limits and what its rules allow. Terms, limits and responses were checked on **2026-12-26**; check them again before relying on them.

This is our reading of the terms for a small, non-commercial project, not legal advice.

## Overview

| Source | We use it for | Key | Main limit | Data licence | May we store it? |
|---|---|---|---|---|---|
| [Overpass (OSM)](#overpass-openstreetmap) | Attractions, transport points | No | 1 connection for scripts | ODbL 1.0 | Yes |
| [Wikidata](#wikidata) | Attractions, country facts, IDs | No | 60 s query time per minute | CC0 | Yes |
| [Wikipedia and Wikivoyage](#wikipedia-and-wikivoyage) | Descriptions, guides, image links | No | 200 requests/minute | CC BY-SA 4.0 (text) | Yes |
| [Wikipedia Pageviews](#wikipedia-pageviews) | Popularity | No | 200 requests/minute | CC0 | Yes |
| [Open-Meteo](#open-meteo) | Weather history | No | 600/minute, 5,000/hour, 10,000/day | CC BY 4.0 | Yes |
| [OpenHolidays](#openholidays) | Public holidays | No | None found | ODbL 1.0 | Yes |

**Every request** needs a User-Agent that names the project and gives a contact; ours links to the GitHub repo. The OpenStreetMap services do not accept library defaults such as `python-requests`, and Wikimedia limits unidentified clients to 10 requests per minute.

**What the licences ask for**
- **CC0:** nothing.
- **CC BY:** credit the source, link the licence and say if we changed the data.
- **CC BY-SA:** the same, and adapted text must keep the same licence.
- **ODbL:** credit the source; a public database derived from it must stay under ODbL. This matters if we ever publish our merged tables.

## Overpass (OpenStreetMap)

- **Purpose:** attractions and transport points around each city.
- **Endpoint:** `POST https://overpass-api.de/api/interpreter`, form field `data`, written in Overpass QL.
- **Limits:** scripts may use one connection. The guideline is at most about 10,000 requests and 1 GB per day.
- **Rules:** run by volunteers of FOSSGIS. Mass downloads are forbidden, and commercial use is restricted. We plan about 100 small queries per refresh.
- **Pagination:** none. The `out` limit cuts results off **without saying so**.
- **Identifier:** `type` + `id` together (`node/123` and `way/123` are different things). IDs can change when mappers redraw a place.
- **Key fields:** `lat`/`lon` for nodes, `center` for ways and relations; everything else is in `tags`.
- **Often missing:** any tag. In our Athens samples, 4 of 20 attractions had no name and 14 had no `wikidata` tag; 26 of 117 transport points had no name.
- **Languages:** `name` is in the local language, `name:en` is optional.
- **Updates:** within minutes of an edit.
- **Watch out:** a query that runs out of time can return `200` with an error in `remark`, so the client must check that field.
- **Attribution:** "© OpenStreetMap contributors", linked to <https://www.openstreetmap.org/copyright>.
- **Fallback:** downloadable country extracts (e.g. Geofabrik) if the service becomes unavailable or we need more data.
- **Terms:** [FOSSGIS terms](https://www.fossgis.de/arbeitsgruppen/osm-server/nutzungsbedingungen/), [usage guideline](https://dev.overpass-api.de/overpass-doc/en/preface/commons.html)

## Wikidata

- **Purpose:** attractions near a city, country facts and the IDs that join our sources.
- **Endpoint:** `POST https://query.wikidata.org/sparql`, form field `query`, header `Accept: application/sparql-results+json`.
- **Limits:** a query stops after 60 seconds. Each client gets 60 seconds of query time per minute, 30 failed queries per minute and 5 parallel queries. We use one at a time.
- **Pagination:** `LIMIT` and `OFFSET`, with a fixed `ORDER BY`.
- **Identifier:** the QID (e.g. `Q10288`), sent as a full URL.
- **Key fields:** label, types (`P31`), coordinates (`P625`), image (`P18`), language count (`sitelinks`), population (`P1082`), area (`P2046`).
- **Often missing:** image (9 of 50 rows in our Athens sample) and English label in small places, where the QID appears instead.
- **Languages:** labels in many languages; we ask for English first.
- **Updates:** continuous, by volunteers. Values can be wrong or change without notice.
- **Watch out:**
  - One item can fill several rows, for example when it has two coordinates (6 extra rows in the sample).
  - Coordinates come as `Point(lon lat)`, longitude first.
  - The code `NL` belongs to the whole Kingdom of the Netherlands, so we look countries up by QID.
  - Response times varied from 1 to 18 seconds for the same query.
- **Attribution:** not required; we credit it anyway.
- **Terms:** [licensing](https://www.wikidata.org/wiki/Wikidata:Licensing), [query limits](https://www.mediawiki.org/wiki/Wikidata_Query_Service/User_Manual#Query_limits)

## Wikipedia and Wikivoyage

- **Purpose:** short descriptions, travel guide text and image links.
- **Endpoints:**
  - Summary: `GET https://en.wikipedia.org/api/rest_v1/page/summary/{title}` (same path on `en.wikivoyage.org`)
  - Full text: `GET https://en.wikivoyage.org/w/api.php?action=query&prop=extracts&explaintext=1`
- **Limits:** 200 requests per minute with a proper User-Agent, 10 without; at most 3 at once. These limits are new in 2026 and may change.
- **Identifier:** `wikibase_item` (the QID); also `pageid` and `revision`.
- **Key fields:** `extract`, `description`, `coordinates`, `thumbnail`, `originalimage`, `content_urls`.
- **Often missing:** thumbnail and coordinates; many places have no Wikivoyage page.
- **Languages:** one site per language; we use English.
- **Updates:** continuous. `revision` shows whether a page changed.
- **Watch out:** titles can redirect or lead to a disambiguation page (`type` is then not `standard`). Images have their own licences, which the summary does not include.
- **Attribution:** link to the article, name "Wikipedia/Wikivoyage contributors", link the licence and note any changes.
- **Terms:** [rate limits](https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits), [Wikimedia terms of use](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use)

## Wikipedia Pageviews

- **Purpose:** how often an attraction's article is read, our popularity signal.
- **Endpoint:** `GET https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{project}/all-access/user/{article}/monthly/{start}/{end}`
- **Limits:** as for Wikipedia. Its own page asks us to wait for each answer before sending the next request.
- **Identifier:** project + article title + month. There is no QID, so we keep the link from Wikidata.
- **Key fields:** `article`, `timestamp` (`YYYYMMDDHH`), `views`.
- **History:** from July 2015.
- **Watch out:** titles use underscores and must be URL-encoded. Views are counted per title, so a renamed article splits its history. Use only complete months. `user` leaves out known bots only.
- **Attribution:** not required; we credit it anyway.
- **Terms:** [access policy](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/access-policy.html)

## Open-Meteo

- **Purpose:** past weather per city.
- **Endpoint:** `GET https://archive-api.open-meteo.com/v1/archive`
- **Limits:** 600 calls per minute, 5,000 per hour, 10,000 per day and 300,000 per month. **Long date ranges count as several calls:** one city cost 5 for a year and 52 for ten years, so 50 cities with ten years each (about 2,600) must be spread over at least 5 minutes. The `X-RateLimit-Cost` header shows the cost.
- **Rules:** the free service is for **non-commercial use only**. A site with adverts or subscriptions would need a paid plan.
- **Pagination:** none; choose a date range.
- **Identifier:** none. Our key is city + date.
- **Key fields:** `daily.time`, `daily.temperature_2m_mean`, `daily.precipitation_sum`, `daily_units`.
- **Shape:** parallel lists: the third temperature belongs to the third date.
- **History:** from 1940. Different weather models cover different periods; the docs advise using only ERA5 or ERA5-Land for comparisons over decades.
- **Updates:** ERA5 is about 5 days behind.
- **Watch out:** daily values only in our request, so we calculate months ourselves. The returned coordinates are those of the nearest grid cell, not the exact ones we sent.
- **Attribution:** "Weather data by Open-Meteo.com", with links to the site and licence.
- **Terms:** [terms](https://open-meteo.com/en/terms), [licence](https://open-meteo.com/en/license)

## OpenHolidays

- **Purpose:** public holidays per country and year.
- **Endpoints:** `GET https://openholidaysapi.org/PublicHolidays` and `/Countries`
- **Limits:** we found no published limit. We send one request at a time.
- **Pagination:** none.
- **Identifier:** `id` (a UUID).
- **Key fields:** `startDate`, `endDate`, `type`, `name` (a list with one entry per language), `nationwide`, `subdivisions`.
- **Languages:** choose with `languageIsoCode`.
- **Watch out:**
  - Greece is not covered; our other nine countries are. Greek holidays will come from a seed file.
  - Many holidays are regional: 12 of Italy's 23 entries for 2026. A national calendar must filter on `nationwide`.
- **Attribution:** "OpenHolidays API", linked, with the ODbL licence.
- **Terms:** [data licence](https://github.com/openpotato/openholidaysapi.data/blob/main/LICENSE)

## Images

Checked on 2026-12-28. We store the link, author, licence and source page, never the image file.

- **Wikidata:** the best source. `P18` gives a file on Wikimedia Commons, but no author or licence. 1,931 of 2,146 items linked from OSM in six cities had one (90%); Athens had the lowest share of the larger cities (75%).
- **Wikipedia and Wikivoyage:** `thumbnail` (330 px wide in our samples) and `originalimage`, without author or licence. Both samples point to Commons. A link containing `/wikipedia/en/` instead of `/wikipedia/commons/` is a file held by English Wikipedia itself, which may not be free to reuse: skip it.
- **OpenStreetMap:** rarely useful. Of 6,116 places we would keep, 336 (5%) had an `image` or `wikimedia_commons` tag, and only 46 of those had no Wikidata ID. More than half of the `wikimedia_commons` tags name a category, not one file. `image` can point to any website, with unknown rights: use it only when it leads to Commons.
- **Pageviews, Open-Meteo, OpenHolidays:** no images.

**Finding the author and licence:** ask Wikimedia Commons, `https://commons.wikimedia.org/w/api.php` with `action=query&prop=imageinfo&iiprop=url|extmetadata`, up to 50 files per request. It needs no key.

| Our field | Commons field |
|---|---|
| `image_url` | `url` |
| `image_source_page` | `descriptionurl` |
| `image_author` | `Artist` (contains HTML, must be cleaned) |
| `image_license` | `LicenseShortName`, with `LicenseUrl` |

**Licences found** for the 36 images in our Athens Wikidata sample: 25 CC BY-SA, 2 CC BY, 4 CC0, 4 public domain and 1 with a custom name (`Nagi BY SA`). One had no author and four had no licence link.

**Rules for us**
- The licence belongs to each image, not to the source. Wikidata is CC0, but its images are not.
- CC BY and CC BY-SA images need the author, the licence and a link to it wherever they are shown.
- No image is shown if its licence is missing or not recognised.
- Commons does not guarantee that its licence details are correct, and other rights may apply ([reuse guide](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia)).

About a third of the places we keep would get an image from Wikidata. The rest need a placeholder.

## Not used

| Source | Why |
|---|---|
| OpenTripMap | Sign-up is broken ([decision 002](decisions/002-wikidata-and-pageviews-for-attractions.md)) |
| Nominatim | `seeds/cities.csv` already has the coordinates and IDs it would give us |
| Nager.Date | Has Greek holidays, but its [terms](https://nagerholidays.com/legal/termsofservice) do not say whether we may store the data |
| REST Countries | Terms forbid storing the data ([decision 003](decisions/003-wikidata-for-country-facts.md)) |
