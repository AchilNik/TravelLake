# 002: Wikidata and Wikipedia Pageviews instead of OpenTripMap

**Date:** 2026-12-26 · **Status:** accepted

## Context
OpenTripMap was planned as the second attractions source and the only source of a popularity score. It needs an API key, but its sign-up has failed since at least 2026-12-22: sending the verification email returns a `500` error.

## Decision
Use two Wikimedia sources that need no key:
- **Wikidata** (SPARQL query service): attractions near a city, their types, coordinates, image links and number of Wikipedia languages.
- **Wikipedia Pageviews API**: monthly views of each attraction's article.

A test for Athens on 2026-12-26 (5 km radius, at least 10 language links, maximum 300 rows) returned 244 places in about 4 seconds. 242 had an English Wikipedia article and 214 had an image.

## Alternatives
- **Wait for OpenTripMap:** no sign of when sign-up will work, and an unreliable provider is a risk.
- **Geoapify:** free tier without a credit card, but it needs a key and we found no popularity score.
- **Foursquare:** its usage guidelines do not permit storing most data on the free tier, so it does not fit a data lake.

## Consequences
- No sign-up. Wikidata's structured data and the pageview data are CC0; image files have their own licences, which we still record.
- Wikidata IDs (QIDs) are our planned join key. OSM places tagged with a QID match directly, and those pairs can be used to check the name-and-distance matching.
- Wikidata returns more than attractions (the test included a metro system and a Eurovision edition), so we need a list of allowed types.
- Popularity means online interest, not visitor numbers, and favours places that are famous internationally.
- Only Athens has been tested. Coverage of smaller cities and the current rate limits must be checked in phase 1.
