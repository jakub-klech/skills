# Aktory Apify: parametry i pułapki

Zasada ogólna, limity, zakazy i nowe źródło: SKILL.md, sekcja „Źródła i aktory Apify”. Budżet: SKILL.md, sekcja „Koszty”. Sprawdzone na skanie pamięci RAM DDR5 w listopadzie 2026; aktory i ceny się zmieniają, więc przed użyciem odczytaj bieżący schemat i cennik (`fetch-actor-details`).

## Allegro nowe: `memo23/allegro-scraper`
- Koszt: 0,005 USD start + 0,003 USD za wiersz (20 wierszy = 0,065 USD).
- NIE używaj `searchQueries` z frazą. Fraza "pamięć DDR5 2x8GB" dała 18 z 20 wierszy śmieci (pojedyncze sztuki, SODIMM, inne pojemności). Używaj `startUrls` z URL-em kategorii i filtrami parametrów Allegro, np. `https://allegro.pl/kategoria/podzespoly-komputerowe-pamiec-ram-257226?typ-pamieci=DDR5&pojemnosc-calkowita=16+GB&stan=nowe`. Filtr `pojemnosc-calkowita` działa; `liczba-modulow` NIE był respektowany. Nazwy filtrów dla nowej kategorii sprawdź testem z `maxItemsPerQuery` 5-6 i zobacz w wynikach, czy filtr zadziałał (pole `sourceUrl` pokazuje URL po dodaniu ceny).
- `minPrice`/`maxPrice` działają (mapowane na price_from/price_to). Sortowanie (`sortBy`, `order=p`) NIE daje ściśle rosnącej kolejności, więc pokrycie zapewnia wąski zakres cen plus flaga "możliwa luka", gdy wynik dobije do limitu.
- Pole `parameters` (np. "Liczba modułów", "Pojemność pojedynczego modułu") przychodzi w wynikach listingu bez trybu szczegółowego, za darmo. To nim rozstrzygaj warianty, nie tytułem. Tytuł z samą pojemnością bywa kitem i odwrotnie.
- `priceWithDelivery` jest zawsze puste: cena z dostawą = cena gdy `delivery.free`, a dla użytkownika Allegro Smart także gdy `smart`, cena + `delivery.lowestCost` gdy podane, inaczej NULL.
- Filtruj po `categoryId` (dla RAM: 257226 to DIMM, 77809 to SODIMM). Oznaczaj `sponsored`, ale pozycja nie jest sygnałem jakości.
- Brak trybu przyrostowego. Zapytania drugorzędne (np. wyższa pojemność) puszczaj tylko w runie pełnym.

## Ceneo nowe: `unfenced-group/ceneo-scraper`
- `searchQueries` zwraca śmieci (inne generacje, inne kategorie). Używaj `startUrls` w formie strony wyszukiwania w kategorii, np. `https://www.ceneo.pl/Pamieci_RAM;szukaj-DDR5+2x8GB`, plus `sortBy` "priceAsc", `minPrice`/`maxPrice`, `fetchDetails` false.
- `maxItems` jest wspólny dla wszystkich URL-i w jednym wywołaniu: każdy wariant to osobne wywołanie, inaczej jeden zagłodzi drugi.
- `onlyChanges: true` zwraca tylko nowe produkty i zmiany najniższej ceny. Pusty wynik = brak zmian, nie błąd. Najtańsze źródło (ok. 0,0005 USD za wiersz).
- Cena z Ceneo to najniższa oferta bez dostawy.

## OLX: `piotrv1001/olx-listings-scraper`
- `mode` "urls", `country` "pl", `startUrls` jako obiekty `[{"url": ...}]` (gołe stringi są odrzucane). URL kategorii z filtrami OLX i sortowaniem `search[order]=created_at:desc`. Samo słowo kluczowe z sortowaniem po cenie daje śmieci.
- `postedAfter` (YYYY-MM-DD) pomija starsze ogłoszenia i nie nalicza za nie opłaty: to tryb przyrostowy. Gdy wynik dobije do `maxItems`, zapisz "możliwa luka".
- Aktor NIE obsługuje adresów pojedynczych ogłoszeń (run FAILED).
- Filtry parametrów OLX kłamią (pojemność, typ). Parsuj tytuł i opis; wynik zapisz do pliku i analizuj skryptem (`python -I`).
- `olxDelivery` true = wysyłka przez platformę; zapisuj w `scam_flags` "OLX Delivery: tak/nie".

## Status pojedynczego ogłoszenia OLX (watchlista)
- `WebFetch` na OLX nie działa (client_error). Działa `mcp__Apify__apify--web-fetch`: GET, path "/", query `{"url": ..., "formats": ["links"]}` (ok. 5-7 KB odpowiedzi). Czytaj tylko `fetch.httpStatusCode` (404 = ogłoszenie zniknęło) i `metadata.jsonLd[0].offers.price` / `.availability`.

## Allegro Lokalnie: `logiover/allegro-lokalnie-scraper`
- `searchTerms` zwraca 0 wyników; działa tylko `startUrls` (np. `https://allegrolokalnie.pl/oferty/q/<fraza>`). Nie zwraca miasta, opisu ani sposobu dostawy, kosztuje 0,005 USD za wiersz. Do używek z filtrem lokalizacji się nie nadaje.
