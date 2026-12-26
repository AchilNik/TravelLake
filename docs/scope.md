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

Country codes and Wikidata IDs are in [`seeds/countries.csv`](../seeds/countries.csv).

The mix covers southern, western, central and northern Europe, large capitals and small towns, and climates from Crete to the Arctic. Coordinates and IDs were looked up on Wikidata on 2026-12-26 (Wikidata's data is CC0). Coordinates are WGS84 decimal degrees.

## Business questions

| # | Question | Data needed |
|---|---|---|
| 1 | Which attractions are most popular per city and category? | Attractions, categories, popularity score |
| 2 | What is the best month to visit a city? | Monthly weather, public holidays |
| 3 | Which cities have the most museums per capita (or per km²)? | Attractions, city population or area |
| 4 | Which attractions are similar to a given one? | Attraction descriptions and categories |
| 5 | Which five cities are closest to a chosen city? | City coordinates |
| 6 | How do you reach a city and its attractions? | Transport points, attraction and city coordinates |

Question 5 compares only the cities in our list. Questions 5 and 6 use straight-line distance, not travel distance or time. Routes and timetables are out of scope.

## What counts as an attraction
**Included:** museums, monuments, archaeological sites, religious buildings, castles and palaces, notable squares, parks, viewpoints and natural sights.

**Left out:** transport, schools, government bodies, events and districts.

## Transport points
Kept separately from attractions, because busy stations would distort the popularity ranking. All come from OpenStreetMap:

| Type | Search radius from the city centre |
|---|---|
| Airports with an IATA code | 50 km |
| Train and metro stations, bus stations, ferry terminals | 10 km |

Ordinary bus and tram stops are left out. An airport may serve more than one of our cities. An IATA code does not prove that an airport has scheduled flights.

## How we measure popularity
Question 1 uses two signals: how many Wikipedia languages cover an attraction (from Wikidata) and how often its article is read each month (Wikipedia Pageviews). How they combine into one score is still open.

This measures online interest, not visitor numbers, and favours internationally famous places. See [decision 002](decisions/002-wikidata-and-pageviews-for-attractions.md).

## Known gaps
- **Greek holidays (question 2):** OpenHolidays does not list Greece (checked 2026-12-26). They will come from a small seed file that needs new dates each year.
- **City population or area (question 3):** no planned source or `dim_city` column provides it yet. Wikidata is a candidate.
