# zakupy

Dwa skille, które dzielą zakupy na wybór i cenę.

| skill | kiedy |
|---|---|
| `wybor-sprzetu` | „poleć”, „jaki kupić”, „jest sens?”: kompatybilność, wersja PL/EU, niezależne pomiary, znane wady, rekomendacja z alternatywą |
| `ceny-ofert` | „znajdź najtaniej”, „ile kosztuje”, „zrób koszyk”: tabela z ceną z dostawą, dostępnością i linkiem w każdym wierszu |

## Instalacja (Claude Code)

```
/plugin install zakupy --marketplace mirdion-cmd/claude-skille
```

Starsza wersja: `/plugin marketplace add mirdion-cmd/claude-skille`, potem `/plugin install zakupy@claude-skille`.

## Wymagania

| co | do czego | konieczne |
|---|---|---|
| Wyszukiwanie w sieci w Claude | wybór modelu, ceny w sklepach | tak |
| Konto Apify i konektor Apify | oferty z Allegro (aktor `memo23/allegro-scraper`, płatny za wiersz) | do Allegro |
| Lista zakupów (Jira, Todoist, Notion, plik) | zapis decyzji, koszyk | nie |

## Ustaw u siebie

Dopisz do instrukcji projektu albo `CLAUDE.md`:

```
Zakupy:
- Allegro Smart: tak
- limit_runu_usd: 0.10
- bez_pytania_usd: 0.30
- lista zakupów: <gdzie jest i jak do niej pisać>
- co już mam: <plik albo baza z inwentarzem, opcjonalnie>
```

Kwoty to przykład, dobierz własne. Bez limitów Claude zapyta przed każdym płatnym runem.
