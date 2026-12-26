# 003: Wikidata instead of REST Countries for country facts

**Date:** 2026-12-26 · **Status:** accepted

## Context
REST Countries v5 was the planned source of country facts, and its API works. However, section 5 of its [terms](https://restcountries.com/legal/terms-of-service) (read on 2026-12-26) allows caching for at most three days and forbids storing or archiving the data beyond that, in any form. Bronze keeps raw responses permanently, and gold keeps history.

## Decision
Take population, area, capital and continent from Wikidata, whose structured data is CC0. Keep ISO codes and Wikidata IDs in `seeds/countries.csv`.

## Alternatives
- **Delete REST Countries data after three days:** breaks the rule that bronze is permanent, and silver and gold would have to be purged too.
- **Ask for permission or a paid plan:** the terms we read list no exception for paid plans, and a portfolio project should not depend on one.

## Consequences
- No source needs an API key any more.
- We look countries up by Wikidata ID, not ISO code: in Wikidata, `NL` points to the whole Kingdom of the Netherlands, including its Caribbean parts.
- ISO codes come from the seed file, because Wikidata has no ISO3 code for the entry we use for the Netherlands.
- Currencies are left out: Wikidata mixes in old and overseas ones, and no business question needs them.
- France's population and area include its overseas regions.
- Wikidata is edited by volunteers, so values need range checks in silver.
- We depend more on one provider: Wikidata now supplies both countries and attractions.
