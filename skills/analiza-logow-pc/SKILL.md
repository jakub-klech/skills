---
name: "analiza-logow-pc"
description: "Analiza logów HWiNFO (CSV), CoreCycler i Event Log Windows przy diagnozowaniu stabilności, OC i wysypek komputera z Windows. Użyj przy każdym pytaniu o crash, zwis, boost, temperatury albo wynik testu stabilności."
metadata:
  version: 1.0.0
---

# Analiza logów PC

## Zanim zaczniesz

- Ustal ścieżki: folder logów HWiNFO, folder CoreCyclera, folder na raporty. Zapisz je w instrukcji projektu albo `CLAUDE.md`, żeby nie pytać drugi raz.
- Przeczytaj notatki projektu, jeśli są: bieżący profil BIOS i sterownika, wcześniejsze awarie tego samego typu, tezy już obalone. Bez tego powtórzysz diagnozę, która już padła.
- Nie masz dostępu do logów: **napisz wprost, czego nie da się sprawdzić.** Nie zgaduj zawartości plików.

## Zasada nadrzędna

Oddzielaj **zmierzone** od **wywnioskowanego**. Każde twierdzenie ma mieć źródło:
konkretną linię logu, wiersz CSV albo zdarzenie z Event Logu. Czego nie da się
sprawdzić, napisz wprost, że to wniosek.

Nie ogłaszaj stabilności po jednym przebiegu. Nigdy.

## Pułapki środowiska, omijaj je od razu

- Python to **`py`**, nie `python3` (`python3` trafia w zaślepkę ze Sklepu)
- Znak **`$` bywa wycinany** z komend w powłoce. Zmienne, `$_`, `$PSItem` nie
  przetrwają. Albo `Select-Object -ExpandProperty`, albo zapisz skrypt do pliku
  i odpal przez `powershell -NoProfile -ExecutionPolicy Bypass -File`
- Konsola koduje w **cp1250** i wywala się na polskich znakach. **Pisz wyniki do
  pliku i czytaj plikiem**, nie przez `print` do konsoli
- `reg query` bywa zablokowane. Zamiennik: `Get-ItemProperty 'HKLM:\...'`
- `foreach(...)` jako wyrażenie nie działa w PowerShell 5.1
- `[double]::TryParse` zwraca 0 dla kropki dziesiętnej (locale). W Pythonie
  podmieniaj przecinek na kropkę, w PowerShell używaj `-as [double]`
- Rozbudowane `Get-Process | Format-Table` potrafi wypluć sto tysięcy znaków.
  Zawężaj przez `-Name` i `ConvertTo-Csv -NoTypeInformation`

**Wzorzec, który działa:** napisz skrypt `.py` albo `.ps1` do folderu projektu,
uruchom go, wynik zapisz do pliku, przeczytaj plik.

## HWiNFO CSV, mechanika parsowania

Opis dotyczy polskiego Windows i polskiej wersji HWiNFO; w innym języku nazwy kolumn i separatory będą inne. Kodowanie zwykle **cp1250**, bywa UTF-8 z BOM (sprawdź pierwsze 3 bajty pliku: EF BB BF, zanim zdekodujesz), około **429 kolumn**, nagłówki po polsku.
Interwał: 2000 ms do testów krótkich, 5000 ms do nocnych.

- **Indeksy kolumn przesuwają się po każdym restarcie** (HWiNFO przenumerowuje
  czujniki). **Mapuj po nazwie nagłówka, nigdy po stałym indeksie**
- **Kotwicz dopasowanie na fragmentach ASCII** (`Globalny`, `Efektywny zegar`,
  `Limit GPU PPT`, `klatek Presented`, `Frame Time`, `Tctl`), bo polskie znaki
  po drodze się psują
- **data bez wiodących zer**: `3.11.2026`, nie `03.11.2026`
- **godzina bez wiodących zer**: `10:9:0.199`, nie `10:09:00.199`.
  `strptime('%H:%M:%S')` się na tym wywala, parsuj ręcznie przez split
- **przecinek dziesiętny**, podmieniaj na kropkę przed `float()`
- ostatnie wiersze pliku to **stopka**, filtruj po długości wiersza i po tym,
  czy pole daty zaczyna się cyfrą
- kolumny `(avg)` bywają puste, bierz surową kolumnę

### Sygnatury diagnostyczne

| co sprawdzić | próg i znaczenie |
|---|---|
| `Limit częstotliwości - Globalny [MHz]` | wartości oczekiwanej nie zakładaj z pamięci ani z tej tabeli: bierz ją z bieżącego profilu (ustawienie PBO/CO i limitu) albo z wcześniejszego logu tego samego profilu. Odczyt jest dynamiczny i zależy od obciążenia: porównuj go z wartością profilu przy tym samym obciążeniu i sprawdzaj, czy płyta nie cofnęła limitu. Stan PBO/CO potwierdzaj przez `CPU VDDCR_VDD Napięcie` względem bazy profilu |
| przerwa > 5 s między próbkami | **zwis systemu albo reset sterownika**, nawet jeśli się pozbierał |
| `Core N T0 Efektywny zegar` vs `Core N Zegar` | **stosunek < 97% = clock stretching** |
| `Core N Zegar (perf #X)` | nawias zdradza **ranking rdzeni wg AMD** |
| `Limit GPU PPT (stały)` | porównaj z wartością ustawioną w sterowniku: spadek do fabrycznej znaczy, że **sterownik skasował profil** |
| `Napięcie rdzenia GPU (VDDCR_GFX)` | realne napięcie pod obciążeniem. Suwak w Adrenalin (AMD) to **sufit krzywej V/f**, nie napięcie zadane |
| `Wykorzystanie GPU D3D [%]` | **powyżej 90% średniej = mierzysz grafikę, nie procesor** |
| `Infinity Fabric (FCLK)`, `Zegar kontrolera pamięci (UCLK)` | ma być płasko na wartościach bieżącego profilu; nie zakładaj liczby z pamięci |
| SPD Hub, temperatura kości | sprawdź próg zdarzenia czujnika i zakres pracy kości w SPD: **próg zdarzenia (często 55 C) to nie granica bezpieczeństwa** |
| ostatni wiersz pliku | **moment zwisu co do sekundy** |

Przy szukaniu momentu awarii zawsze patrz na **obciążony rdzeń**, nie na pierwszy
z brzegu. Rdzeń niebędący pod testem pokazuje idle i łatwo z tego wyciągnąć
błędny wniosek, że cała maszyna stała.

**Dziura powyżej 5 s w logu HWiNFO to najpewniejsze narzędzie diagnostyczne
przy resetach sterownika GPU.** Pokazuje je co do sekundy także wtedy, gdy
Windows nie zapisał niczego.

## CoreCycler

Logi są w podfolderze `logs\` katalogu CoreCyclera.

- Potwierdzenie, że CO faktycznie wchodzi: linia **`Curve Optimizer values successfuly set`**
  plus wyliczenie offsetów dla wszystkich rdzeni. Brak tej linii = PBO wyłączone w BIOS,
  a cały przebieg testuje ustawienia fabryczne
- **`suspendPeriodically` musi być 0.** Metoda `Threads` wiesza y-crunchera:
  wątki wracają jako „ok", obciążenie zostaje na zerze, leci błąd `CPULOAD`,
  po czym skrypt sam wisi
- **120 s to czas na test, nie na rdzeń.** Przy trzech testach to ponad 6 min na rdzeń
- Stan po zwisie: plik `.automode` (timestamp, testowany rdzeń, wartości CO).
  **Timestamp liczony z czasu lokalnego, nie UTC.** Nie przeliczaj jako UTC
- **Wartości CO znikają po restarcie.** Każdy pomiar bez restartu po teście jest
  pomiarem nieudokumentowanej konfiguracji
- Wyjście tylko przez CTRL+C, inaczej zostaje Scheduled Task
  `\CoreCycler\CoreCycler AutoMode Startup Task`

**Czysty y-cruncher jednordzeniowy nie dowodzi stabilności CO.** Na jednej maszynie
(Ryzen X3D) ponad 2 h testów przy CO ok. -40 dało zero błędów obliczeniowych, a mimo to
twarde zamrożenie: test nie dotyka **przejścia idle do pełnego boostu.**

## Event Log, klasyfikacja wysypki

To rozróżnienie decyduje, kogo obwiniasz. Sprawdź, nie zgaduj.

| objaw | ślad | winowajca |
|---|---|---|
| zwis systemu | `6008` + `Kernel-Power 41`, brak minidumpa | CPU, RAM, zasilanie |
| BSOD | `6008` + `41` + plik w `C:\Windows\Minidump` | sterownik albo CPU/RAM |
| wysypka sterownika GPU | `Display 4101` (TDR) | GPU, sterownik |
| wysypka gry | `Application Error 1000` z nazwą exe | gra, sterownik, rzadziej CPU |
| **brak POST** | **zero wpisów**, system nie doszedł do Windows | szukaj gdzie indziej |
| **zwis w BIOS** | nic, czasem `6008` z ręcznego resetu | **nie myl z niestabilnością** |
| nic w logach | brak wpisów | nierozstrzygnięte |

**Brak `6008` znaczy, że system przeżył. To wyklucza zwis, ale nie wyklucza błędu
obliczeniowego CPU**, który potrafi wywalić samą aplikację.

**Nie licz każdego `6008` jako awarii.** Ręczny reset na obudowie
zostawia ten sam ślad. Zapytaj.

**`User32 1074` + `Winlogon 7002` przed startem to zwykłe wyłączenie albo restart
(menu Start, Windows Update), nie awaria.**

Zapytania, które działają:

```powershell
Get-WinEvent -FilterHashtable @{LogName='System'; Id=6008,41}
Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='Microsoft-Windows-WHEA-Logger'}
Get-WinEvent -FilterHashtable @{LogName='Application'; Id=1000,1001}
Get-ChildItem 'C:\Windows\Minidump'
```

Uwaga: `Id=13,14` w logu System to zwykłe markery zamknięcia i startu
(Kernel-General, Wininit), **nie TDR**. Nie myl ich przy filtrowaniu.

## Awarie startu, osobna klasa

**Nieudany POST nie zostawia żadnego śladu w Event Logu.** Nie szukaj tych awarii w logach systemowych.

**Zgaszone diody EZ Debug to nie jest wskaźnik zwisu.** Na MSI dioda
zapala się na etapie, na którym POST stanął, i gaśnie, gdy etap przechodzi.
Zwis na pamięci zostawia **DRAM zapaloną na stałe**. Wszystkie cztery ciemne
znaczą „POST jeszcze nie ruszył".

**Czas startu to darmowy wskaźnik.** Na DDR5 kilka sekund do POST = płyta
użyła zapisanego treningu pamięci (Memory Context Restore). Minuta albo dwie = pełny trening od zera.

## Korelacja, zanim postawisz tezę

Przy każdej wysypce zestaw trzy rzeczy:

1. **Czas z Event Logu** co do sekundy
2. **Ostatnie wiersze HWiNFO** z tego okna
3. **Co było wtedy ustawione**, odczytane z logu, a nie z nazwy pliku ani z pamięci

Nazwy plików kłamią: log opisany jako „Boost +200” bywa nagrany z wyłączonym +200.
**Zawsze weryfikuj stan czujnikiem, nie etykietą.**

**Jeśli dwie zmienne ruszyły się razem, wynik jest splątany i nie dowodzi niczego.**
Oznacz go jako splątany i zaproponuj eksperyment
rozdzielający, zamiast wskazywać winnego.

**Zastrzeżenie o liczbie próbek nie jest ozdobą.** Jeśli piszesz, że jedna próbka
nie wystarcza, wynik zostaje splątany, a nie „prawie pewny”.

Wysypka, błąd TM5 albo WHEA w trakcie strojenia RAM: cofnij ostatni krok. Dwie porażki
z rzędu: wróć do ostatniego stabilnego profilu i dopiero wtedy planuj dalej.

## Powtarzalność benchmarków

Minimum trzy przebiegi. **Próg wykrywalności licz z rozrzutu bazy przed zmianą.** Zmiana poniżej progu to szum, nie wynik.

## Po analizie

Zapisz w notatkach projektu: co się stało i kiedy (co do sekundy), jakie były ustawienia, wniosek ze statusem (udowodnione, splątane, otwarte, obalone), następny krok. Poprawka to nowy wpis, nie zmiana starego.

Każde twierdzenie ma znacznik `[ZMIERZONE]`, `[WNIOSEK]` albo `[NIEPEWNE]`. Surowy log zostaje na dysku, w notatkach jest ścieżka.
