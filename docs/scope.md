# Project scope

## Countries and cities
The first version covers **10 European countries with 5 cities each**. The list is in [`seeds/cities.csv`](../seeds/cities.csv).

| Country | Cities |
|---|---|
| Greece (GR) | Athens, Thessaloniki, Heraklion, Rhodes, Chania |
| Italy (IT) | Rome, Florence, Venice, Milan, Naples |
| Spain (ES) | Barcelona, Madrid, Seville, Valencia, Granada |
| Portugal (PT) | Lisbon, Porto, Faro, Coimbra, Braga |
| France (FR) | Paris, Lyon, Nice, Marseille, Bordeaux |
| Germany (DE) | Berlin, Munich, Hamburg, Cologne, Dresden |
| Netherlands (NL) | Amsterdam, Rotterdam, Utrecht, The Hague, Maastricht |
| Czechia (CZ) | Prague, Brno, Český Krumlov, Olomouc, Karlovy Vary |
| Poland (PL) | Kraków, Warsaw, Gdańsk, Wrocław, Poznań |
| Sweden (SE) | Stockholm, Gothenburg, Malmö, Uppsala, Kiruna |

The mix covers southern, western, central and northern Europe, large capitals and small towns, and climates from Crete to the Arctic. Coordinates and IDs were looked up on Wikidata on 2026-12-26 (Wikidata's data is CC0). Coordinates are WGS84 decimal degrees.

## Business questions

| # | Question | Data needed |
|---|---|---|
| 1 | Which attractions are most popular per city and category? | Attractions, categories, popularity score |
| 2 | What is the best month to visit a city? | Monthly weather, public holidays |
| 3 | Which cities have the most museums per capita (or per km²)? | Attractions, city population or area |
| 4 | Which attractions are similar to a given one? | Attraction descriptions and categories |
| 5 | Which five cities are closest to a chosen city? | City coordinates |

Question 5 compares only the cities in our list and uses straight-line distance, not travel distance or time.

## How we measure popularity
Question 1 uses two signals: how many Wikipedia languages cover an attraction (from Wikidata) and how often its article is read each month (Wikipedia Pageviews). How they combine into one score is still open.

This measures online interest, not visitor numbers, and favours internationally famous places. See [decision 002](decisions/002-wikidata-and-pageviews-for-attractions.md).

## Known gaps
- **Greek holidays (question 2):** OpenHolidays does not list Greece (checked 2026-12-26). Another source is needed for it.
- **City population or area (question 3):** no planned source or `dim_city` column provides it yet. Wikidata is a candidate.
