# Apify actors: parameters and pitfalls

General rule, limits, bans and new sources: SKILL.md, section "Sources and Apify actors". Budget: SKILL.md, section "Costs". Verified on a DDR5 RAM scan in November 2026; actors and prices change, so read the current schema and pricing (`fetch-actor-details`) before use.

## Allegro, new items: `memo23/allegro-scraper`
- Cost: 0.005 USD per start + 0.003 USD per row (20 rows = 0.065 USD).
- Do NOT use `searchQueries` with a phrase. The phrase "pamięć DDR5 2x8GB" gave 18 junk rows out of 20 (single modules, SODIMM, other capacities). Use `startUrls` with a category URL and Allegro parameter filters, for example `https://allegro.pl/kategoria/podzespoly-komputerowe-pamiec-ram-257226?typ-pamieci=DDR5&pojemnosc-calkowita=16+GB&stan=nowe`. The `pojemnosc-calkowita` (total capacity) filter works; `liczba-modulow` (number of modules) was NOT respected. Check filter names for a new category with a test at `maxItemsPerQuery` 5 to 6 and see in the results whether the filter worked (the `sourceUrl` field shows the URL after the price was added).
- `minPrice`/`maxPrice` work (mapped to price_from/price_to). Sorting (`sortBy`, `order=p`) does NOT give a strictly ascending order, so coverage comes from a narrow price range plus a "possible gap" flag when the result hits the limit.
- The `parameters` field (for example "Liczba modułów", "Pojemność pojedynczego modułu") arrives in listing results without detail mode, for free. Use it to tell variants apart, not the title. A title with only the capacity may be a kit, and the other way round.
- `priceWithDelivery` is always empty: price with delivery = the price when `delivery.free`, and for an Allegro Smart subscriber also when `smart`; the price + `delivery.lowestCost` when given; otherwise NULL.
- Filter by `categoryId` (for RAM: 257226 is DIMM, 77809 is SODIMM). Mark `sponsored`, but position is not a quality signal.
- No incremental mode. Run secondary queries (for example a higher capacity) only in a full run.

## Ceneo, new items: `unfenced-group/ceneo-scraper`
- `searchQueries` returns junk (other generations, other categories). Use `startUrls` in the form of an in-category search page, for example `https://www.ceneo.pl/Pamieci_RAM;szukaj-DDR5+2x8GB`, plus `sortBy` "priceAsc", `minPrice`/`maxPrice`, `fetchDetails` false.
- `maxItems` is shared by all URLs in one call: make each variant a separate call, otherwise one starves the other.
- `onlyChanges: true` returns only new products and changes of the lowest price. An empty result means no changes, not an error. The cheapest source (about 0.0005 USD per row).
- The Ceneo price is the lowest offer without delivery.

## OLX: `piotrv1001/olx-listings-scraper`
- `mode` "urls", `country` "pl", `startUrls` as objects `[{"url": ...}]` (bare strings are rejected). A category URL with OLX filters and sorting `search[order]=created_at:desc`. A keyword alone with sorting by price gives junk.
- `postedAfter` (YYYY-MM-DD) skips older listings and does not charge for them: this is the incremental mode. When the result hits `maxItems`, record "possible gap".
- The actor does NOT support addresses of single listings (run FAILED).
- OLX parameter filters lie (capacity, type). Parse the title and description; save the result to a file and analyze it with a script (`python -I`).
- `olxDelivery` true = shipping through the platform; store "OLX Delivery: yes/no" in `scam_flags`.

## Status of a single OLX listing (watchlist)
- `WebFetch` on OLX does not work (client_error). `mcp__Apify__apify--web-fetch` does: GET, path "/", query `{"url": ..., "formats": ["links"]}` (about 5 to 7 KB of response). Read only `fetch.httpStatusCode` (404 = the listing is gone) and `metadata.jsonLd[0].offers.price` / `.availability`.

## Allegro Lokalnie: `logiover/allegro-lokalnie-scraper`
- `searchTerms` returns 0 results; only `startUrls` works (for example `https://allegrolokalnie.pl/oferty/q/<phrase>`). It returns no city, description or delivery method and costs 0.005 USD per row. Not suitable for used items with a location filter.
