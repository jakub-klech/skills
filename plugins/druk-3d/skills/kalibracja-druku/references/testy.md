# Katalog testów

Przykładowy katalog, zmień go na własny. Pliki i generatory są w `wydruki\testy\` w folderze projektu; wyniki w `druk3d_kalibracja`, przebieg w `druk3d_dziennik` (szukaj po kodzie testu). Stanu „zrobione” albo „do zrobienia” nie czytaj stąd, tylko z rejestru i z pulpitu.

| kod | co sprawdza | zmienna | model | poziom |
|---|---|---|---|---|
| K (automat) | dynamika przepływu | K | automat drukarki | B |
| przepływ | natężenie przepływu | flow ratio | test z menu Kalibracja: przejście zgrubne, potem drobne | B |
| max flow | największy przepływ objętościowy | MVS | test z menu Kalibracja, zakres wokół wartości presetu | B |
| T1b | przebicie wypełnienia na górnej powierzchni | prędkość pełnych warstw wewnętrznych | opis w dzienniku (szukaj `T1b`) | C |
| T3 | drgania wysokich cienkich ścian | zwalnianie od wysokości | gotowy test społeczności | A, C |
| T4 | szew, grudki na narożach | ustawienie szwu | gotowy test społeczności | C |
| T5 | wymiary: otwory, kieszenie nakrętek, wkładki, obrys | wymiar w modelu | kupon wymiarowy (generator w `wydruki\testy\`) | D |
| T5c | kompensacja otworów w slicerze | kompensacja | tylko jako osobny test, nie jako poprawka | D |
| T6d | nitki | preset, potem temperatura, potem retrakcja | gotowy test społeczności, sama siatka | B |
| T7 | gniazda magnesów | kształt i wymiar gniazda | kupon gniazd (generator w `wydruki\testy\`) | D |
| T8 | rysy przejazdów na świeżej warstwie | retrakcja w wypełnieniu | wydruk z dużą płaską warstwą | C |
| VE | dokładność ruchu | kalibracja Vision Encoder | procedura drukarki, potem T5 | A |

Zasady:
- Wynik T5 i T7 obowiązuje tylko w swoim kontekście (skill, sekcja „Kontekst i ważność wyniku”).
- Odrzucony wariant też zapisz w rejestrze, z powodem, żeby nie wracał.
- Nowy test dostaje kolejny kod T dopiero wtedy, gdy żaden istniejący nie sprawdza tej zmiennej.
