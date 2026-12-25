# claude-skills

Skille i pluginy do Claude po polsku: druk 3D, zakupy na polskim rynku, tuning i diagnostyka PC, Home Assistant, formatki meblowe, przepływ powietrza i kilka innych. Powstały w codziennym użyciu, tu są w wersji uogólnionej, bez prywatnych danych i baz.

*English summary: [below](#english).*

## Co jest w środku

### Pluginy (całe paczki)

| plugin | co robi | wymagania |
|---|---|---|
| [`druk-3d`](plugins/druk-3d) | Projektowanie części z kontrolą drukowalności, przygotowanie i ocena wydruku, kalibracja, magazyn filamentów i kolejka, katalog patentów. 7 skilli, agent, skrypty, schemat bazy. | Cloudflare (D1), Python; pisany pod Bambu Lab X2D |
| [`zakupy`](plugins/zakupy) | Wybór sprzętu na podstawie pomiarów i znanych wad, porównanie ofert z ceną z dostawą i linkiem w każdym wierszu. 2 skille. | Apify do Allegro (płatne za wiersz); reszta bez konta |

### Skille samodzielne

| skill | co robi | wymagania |
|---|---|---|
| [`analiza-logow-pc`](skills/analiza-logow-pc) | Logi HWiNFO, CoreCycler i Event Log przy wysypkach i OC | Windows, HWiNFO; dostęp Claude do folderu z logami albo wgranie plików |
| [`baza-wiedzy-d1`](skills/baza-wiedzy-d1) | Wspólna baza notatek, dzienników i stanu projektów z wyszukiwaniem pełnotekstowym | Cloudflare (D1) i konektor Cloudflare |
| [`benchmark-cyberpunk`](skills/benchmark-cyberpunk) | Cyberpunk 2077 jako przyrząd pomiarowy: protokół, progi, walidacja serii | Windows, gra; dostęp do folderu z wynikami |
| [`chess-board-sim`](skills/chess-board-sim) | Interaktywna szachownica HTML krok po kroku | nic (Node do weryfikatora ruchów) |
| [`formatki-meblowe`](skills/formatki-meblowe) | Projekt mebla z płyty i karta formatek dla stolarza (HTML, PDF) | Python i Playwright do PDF; FreeCAD przez MCP opcjonalnie |
| [`identyfikacja-sprzetu`](skills/identyfikacja-sprzetu) | Ustala model posiadanego sprzętu z danych, zanim zapyta | opcjonalnie konektory Gmail i Home Assistant |
| [`instrukcja-projektu`](skills/instrukcja-projektu) | Pisanie i zmiana instrukcji projektu bez cichych ubytków | nic |
| [`ocena-pomyslu-na-produkt`](skills/ocena-pomyslu-na-produkt) | Szybka ocena pomysłu na produkt z werdyktem i testem | wyszukiwanie w sieci |
| [`poradnik-naprawczy`](skills/poradnik-naprawczy) | Poradnik naprawy z klatkami i linkami do momentów w filmach | `yt-dlp`, `ffmpeg`; opcjonalnie Whisper |
| [`przeplyw-powietrza`](skills/przeplyw-powietrza) | Obliczenia przepływu: otwory, kanały, wentylatory, obudowa PC | `uv` albo Python z `fluids` |
| [`skaner-ofert`](skills/skaner-ofert) | Projekt cyklicznego skanu Allegro, Ceneo i OLX | Apify (płatne za wiersz), Cloudflare (D1), zadania cykliczne w Claude |
| [`wirtualna-przymierzalnia`](skills/wirtualna-przymierzalnia) | Przymiarka ubrań na zdjęciu | fal.ai (płatne za obraz) i konektor |
| [`zadanie-cykliczne`](skills/zadanie-cykliczne) | Prompt i konfiguracja zadania działającego bez nadzoru | zadania cykliczne w Claude |
| [`zmiana-skilla`](skills/zmiana-skilla) | Reguły jakości przy tworzeniu i zmianie własnych skilli | nic (git zalecany) |
| [`zmiany-ha`](skills/zmiany-ha) | Zmiana konfiguracji Home Assistanta: kopia, dziennik, API, test | Home Assistant z kontem administratora; Claude in Chrome; konektor HA opcjonalnie |

Skille wspominają się nawzajem, ale każdy samodzielny działa sam. Skille pluginu `druk-3d` instaluj razem, bo korzystają ze wspólnej bazy.

## Konta i programy

| konto | potrzebują | koszt |
|---|---|---|
| Claude | wszystkie | skille i pluginy są na każdym planie; w claude.ai włącz wykonywanie kodu (Settings, Capabilities) |
| [Cloudflare](https://dash.cloudflare.com/sign-up) | `druk-3d`, `baza-wiedzy-d1`, `skaner-ofert` | D1 ma darmowy limit, sprawdź [cennik](https://developers.cloudflare.com/d1/platform/pricing/) |
| [Apify](https://apify.com) | `zakupy` (Allegro), `skaner-ofert` | aktory rozliczane za wiersz; ustaw własny limit na run |
| [fal.ai](https://fal.ai) | `wirtualna-przymierzalnia` | płatne za wygenerowany obraz; zdjęcie osoby trafia na serwery fal.ai |
| Google (Gmail) | `identyfikacja-sprzetu` | opcjonalne, wystarczy odczyt |

Do usług z tabeli Claude łączy się przez konektory (serwery MCP), które włączasz na swoim koncie. Konektor Home Assistanta opisuje [dokumentacja HA](https://www.home-assistant.io/integrations/mcp_server/). W repo nie ma żadnych kluczy i żaden skill nie prosi o wklejenie klucza do czatu.

## Instalacja

**Claude Code**

```
/plugin marketplace add mirdion-cmd/claude-skills
/plugin install druk-3d@claude-skills
/plugin install przeplyw-powietrza@claude-skills
```

**claude.ai i aplikacja Claude**

- Całe repo: Customize, Plugins, Add, Add marketplace, Add from a repository, `mirdion-cmd/claude-skills`. Potem dodaj wybrane pozycje.
- Jeden skill: spakuj jego folder do ZIP (folder w środku archiwum, nazwa taka jak nazwa skilla) i wgraj go przez Plugins, Add, Upload plugin, a w starszym układzie przez Customize, Skills.

Układ menu się zmienia, aktualny opis: [skille](https://support.claude.com/en/articles/12512180-use-skills-in-claude), [pluginy](https://support.claude.com/en/articles/13837440-use-plugins-in-claude). Agent `druk3d-weryfikator` działa w Claude Code i Cowork, w zwykłym czacie nie.

## Dopasuj do siebie

1. Bazy: `druk-3d`, `baza-wiedzy-d1` i `skaner-ofert` mają `references/schema.sql`. Claude znajduje bazę po nazwie, nie musisz wpisywać identyfikatorów do skilla.
2. Ścieżki, listę zakupów, limity kosztów i miasto wpisz w instrukcji projektu albo `CLAUDE.md`. Przykład jest w [README pluginu `zakupy`](plugins/zakupy/README.md).
3. Zgody: skille proszą o akceptację przed zakładaniem baz i płatnymi operacjami, ale część zapisów robią bez pytania (np. zużycie filamentu). Zaostrzysz to własną instrukcją.
4. Inny kraj albo język: `zakupy` i `skaner-ofert` są pod polski rynek, `analiza-logow-pc` opisuje polską wersję HWiNFO.

## Zastrzeżenia

- Progi i pułapki pochodzą z konkretnego sprzętu i z drugiej połowy 2026 roku. Traktuj je jako punkt startu.
- Aktory Apify są cudze i zmieniają się bez zapowiedzi. Sprawdź regulamin serwisu, z którego pobierasz dane.
- Prace przy 230 V, hamulcach, instalacjach i podkręcanie wykonujesz na własną odpowiedzialność.
- Projekt nie jest powiązany z Anthropic ani z żadną z wymienionych marek.

## Licencja

[MIT](LICENSE).

## English

Claude skills and plugins written in Polish, generalized from daily use. Two plugins: `druk-3d` (3D printing workflow with a printability checker and a Cloudflare D1 inventory) and `zakupy` (product selection and price comparison for the Polish market). Fifteen standalone skills cover PC log analysis, benchmarking, Home Assistant changes, furniture panel cut lists, airflow calculations, repair guides, offer scanning, virtual try-on and skill or prompt authoring.

Install in Claude Code with `/plugin marketplace add mirdion-cmd/claude-skills`, then `/plugin install <name>@claude-skills`. Depending on the skill you may need a Cloudflare, Apify or fal.ai account; see the requirement columns above. Apify and fal.ai usage is paid. The instructions are in Polish, so Claude will tend to answer in Polish. MIT license.
