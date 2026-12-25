# Narzędzia: generatory, bramka, opis złożenia

## Wybór generatora

- manifold3d w Pythonie (obszar roboczy sesji): szybkie kupony, płyty i pojemniki Gridfinity. Kraty rób jako kształt 2D i jedno wyciągnięcie. `offset` w formie pozycyjnej: `offset(r, JoinType.Round, 2.0, 48)`.
- OpenSCAD na komputerze użytkownika: gdy model ma trafić do serwisu z konfiguratorem. Ścieżkę programu, backend i sposób uruchamiania skryptów czytaj z istniejących skryptów `.ps1` w folderze projektu wydruku (`openscad\`), nie z pamięci.
- FreeCAD przez MCP: podgląd dla użytkownika i testy pasowania. Masowe operacje boolowskie zawieszają GUI: siatki licz poza FreeCAD i importuj gotowe. Przed pracą sprawdź stan połączenia narzędziem statusu RPC.
- 3MF dla Bambu Studio: bez pliku ustawień projektu ze wzorca Studio otwiera plik jako „tylko geometria”. Nazwy obiektów i stołów po angielsku, bez znaków `< > : / \ | ? * "` (kontrola K16).
- Pliki na dysk użytkownika: narzędzia mostka (zapis z kontrolą czasu modyfikacji). Wydruki w `wydruki\<projekt>\`, generator w `zrodlo\`.

## Środowisko bramki

Python 3 z bibliotekami: `trimesh`, `shapely`, `numpy`, `scipy`, `pillow`, `manifold3d`, `rtree`, `mapbox_earcut`, `networkx`, `lxml` (3MF). Brak biblioteki: `pip install --break-system-packages <nazwa>` w obszarze roboczym sesji. Pliki od użytkownika kopiuj do osobnego katalogu i uruchamiaj `python3 -I`.

Czas: część do ok. 250 x 200 x 50 mm liczy się kilkanaście sekund. Wysoki model o gęstej siatce (setki warstw, dziesiątki MB) może liczyć się kilka minut: uruchom najpierw `--tylko K01,K09,K10`, potem resztę w tle, z opcją `--czas`.

Ograniczenia, o których mówisz w wyniku:
- 3MF z kilkoma częściami jednego obiektu jest liczony jako suma brył; części cieńsze niż warstwa zgłasza K03.
- K05 liczy przęsło w 4 kierunkach (0, 45, 90, 135 stopni) na rastrze 0,1 mm; przęsło ukośne może wyjść dłuższe niż mierzone w modelu.
- K05 mierzy też szerokość pustki: średnicę koła wpisanego w obszar warstwy, pod którym w warstwie niżej nie ma materiału (raster 0,1 mm, wynik ok. 0,15 mm większy niż w modelu). Krótkie przęsło nie wystarcza: pustka 3,8 mm między narożami 4 stopek pod 2 warstwami grzbietu dała wiszące obwody na wydruku. Progi i zakres (wszystkie pustki albo tylko pod skórką najwyżej 2 warstw) w `progi.json`.
- K10 nie rozpoznaje, czy cienka ściana ma wolny koniec. WARN sprawdzasz na modelu.
- K13 i K14 działają tylko z opisem złożenia.

## Opis złożenia (`--zlozenie plik.json`)

Ścieżki plików względne do folderu opisu. Części w `czesci` są w układzie złożenia (nie druku).

```json
{
  "czesci": {
    "bok": {"plik": "zlozenie/bok.stl"},
    "baza": {"plik": "zlozenie/baza.stl"}
  },
  "pary_kolizji": [
    {"a": "bok", "b": "baza", "luz_mm": 0.15}
  ],
  "montaz": [
    {"ruchoma": "bok", "stala": "baza", "kierunek": [0, 0, -1], "droga_mm": 12}
  ],
  "strefa_uzytkowa": [
    {"plik": "tacka_druk.stl", "min": [3, 3, 8], "max": [248, 186, 47], "kierunek_wkladania": [0, 1, 0]}
  ],
  "gridfinity": [
    {"plik": "tacka_druk.stl", "x0": -0.25, "y0": -0.25, "nx": 6, "ny": 5}
  ]
}
```

- `pary_kolizji` (K11): objętość części wspólnej w stanie złożonym. Z `luz_mm` skrypt robi kontrolę negatywną: przesunięcie o luz plus 0,1 mm musi dać kolizję w co najmniej jednym kierunku, inaczej części się nie stykają albo układ jest zły.
- `montaz` (K12): `kierunek` to kierunek ruchu części ruchomej przy wsuwaniu, `droga_mm` to długość drogi. Skrypt sprawdza położenia 0, 25, 50 i 75% drogi. Kierunek i drogę bierzesz z wymagań (pytanie o kierunek montażu), nie zgadujesz.
- `strefa_uzytkowa` (K13): prostopadłościan, w którym porusza się zawartość, i kierunek jej wkładania. Zgłaszane są czoła zwrócone przeciw kierunkowi wkładania. Ścianę, która ma zatrzymać zawartość (opór tylny), zostaw poza strefą. Część dzielona: strefa zaczyna się za płaszczyzną szwu, bo czoło na szwie zakrywa druga połówka.
- `gridfinity` (K14): `x0`, `y0` to narożnik siatki 42 mm w układzie pliku, `nx`, `ny` liczba pól; opcjonalnie `podzialka` i `luz_na_strone`.
