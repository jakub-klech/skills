---
name: benchmark-cyberpunk
description: "Cyberpunk 2077 jako przyrząd pomiarowy przy tuningu PC: protokół serii, odczyt summary.json, próg wykrywalności, porównanie parami, sufity (VSync, limiter), walidacja serii. Użyj przy porównywaniu ustawień CPU, RAM albo GPU wbudowanym benchmarkiem gry."
metadata:
  version: 1.0.0
---

# Cyberpunk 2077 jako przyrząd pomiarowy

Wbudowany benchmark prowadzi kamerę zawsze tą samą ścieżką i zapisuje wynik do pliku, dlatego nadaje się do porównań. Liczby poniżej pochodzą z jednej maszyny (Ryzen X3D, Radeon RX 7900 XTX, 3440x1440, listopad 2026). Służą jako rząd wielkości: własny rozrzut mierzysz u siebie.

Wnioski nie przenoszą się same na inne gry. Strategie w późnej grze zależą od jednego wątku i opóźnienia pamięci, gry z RT od GPU.

## Presety i role

| preset | mierzy | rozrzut (odch. std) | próg przy n=3 |
|---|---|---|---|
| 1280x720, tekstury Niska, RT, skalowanie i FG wyłączone, tłum Duży | CPU i pamięć | ok. 0,5% | ok. 1,2% |
| natywna rozdzielczość, Ultra bez skalowania | GPU | ok. 0,15% | ok. 0,5% |

VSync i limit FPS wyłączone w grze i w sterowniku. W 720p test trwał 64,25-64,27 s w każdym przebiegu: gdy czas odstaje, zmieniły się ustawienia.

**Próg wykrywalności liczysz z rozrzutu bazy, zanim zmierzysz drugą stronę.** Różnica poniżej progu to szum.

## Skąd brać wynik

Gra zapisuje każdy przebieg w `Dokumenty\CD Projekt Red\Cyberpunk 2077\benchmarkResults\benchmark_<data>_<godzina>\`: `summary.json` i `frames.csv`.

`summary.json` (UTF-8 z BOM, klucze w `Data`): `averageFps`, `minFps`, `maxFps`, `time`, `renderWidth`, `renderHeight`, `windowMode`, `verticalSync`, `fpsClamp`, `upscalingType`, `frameGenerationType`, `presetName`. Zauważone kody: `windowMode` 2 to pełny ekran, 1 okno bez krawędzi; `fpsClamp` -1 to brak limitu.

Wyniku nie liczysz z logu HWiNFO: druga połowa testu jest znacznie wolniejsza od pierwszej, więc wynik zależy od tego, ile logu wykracza poza test (rozrzut do 18%). Log służy do potwierdzenia warunków.

## Protokół

1. Zapisz przed pomiarem: co zmieniasz (jedna zmienna), folder logu, próg.
2. Sprawdź w sterowniku VSync i limiter FPS, globalnie i w profilu gry. Po każdej zmianie w sterowniku restartuj grę.
3. 720p: pierwszy przebieg po starcie gry odrzuć (wychodził ok. 4% za wysoko). W presetach ograniczonych przez GPU tego skoku nie było.
4. Cztery przebiegi w jednej sesji gry, bez wychodzenia do pulpitu.
5. Odczytaj wyniki i ustawienia z `summary.json`.
6. Druga strona porównania: ta sama liczba przebiegów, podobnie długa sesja, ten sam tryb okna.

## Jak porównywać dwie serie

- Seria opada w trakcie nagrzewania (w 720p ok. 1,4-2,2% od przebiegu 1 do 4). Porównuj parami według pozycji: pierwszy z pierwszym, drugi z drugim. Jeden znak we wszystkich parach mówi więcej niż sama średnia.
- Baza musi być identyczna poza jedną zmienną, także w ustawieniach, o których myślisz, że są stałe (PBO, tryb okna, sterownik).
- Generowanie klatek: wynik to klatki wyświetlane, nie renderowane. Nie zestawiaj go z serią bez FG, także w 1% low.

## Pułapki

- **Sufit zamiast wyniku.** Rozrzut 0,00% nie dowodzi precyzji. Przy panelu 175 Hz pięć przebiegów dało dokładnie 174,90 FPS, bo sterownik wymuszał VSync mimo wyłączenia w grze. Okrągła wartość (170,00) to zwykle limiter w profilu gry.
- **Skasowany profil GPU.** Sterownik potrafi po cichu wrócić do ustawień fabrycznych. Sprawdź limit mocy w logu.
- **PBO i Curve Optimizer.** Czy działają, pokazuje napięcie rdzeni i zegar względem bazy, nie nazwa profilu.
- **Tło.** Zamknij nakładki, animowane tapety i przeglądarkę. HWiNFO z częstym odczytem też kosztuje: używaj go po obu stronach porównania albo wcale.

## Walidacja serii, przed wnioskiem

Odrzuć serię i powiedz to wprost, gdy:
- czas przebiegu odstaje od pozostałych,
- FPS stoi na częstotliwości panelu albo limiterze,
- `windowMode`, `verticalSync`, `fpsClamp`, rozdzielczość, skalowanie lub FG różnią się między stronami,
- limit mocy GPU, zegary pamięci albo stan PBO różnią się od planowanych,
- strony mają inną liczbę przebiegów albo pierwszy przebieg 720p nie został odrzucony.

## Po pomiarze

Zapisz każdy przebieg, także odrzucony z powodem: wynik, ustawienia, warunki z logu, ścieżkę logu. Twierdzenia oznacz `[ZMIERZONE]`, `[WNIOSEK]` albo `[NIEPEWNE]`. Czytanie logów HWiNFO: skill `analiza-logow-pc`, jeśli jest zainstalowany.
