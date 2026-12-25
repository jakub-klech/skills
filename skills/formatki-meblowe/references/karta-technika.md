# Karta dla stolarza: technika

- Nowa rewizja = nowy generator (`gen_formatkiN.py`), który bierze helpery i CSS z poprzedniego (wycinek źródła przez `exec`) i geometrię z `geoN.json`. Ten sam plik HTML publikuj pod tym samym URL artifactu: po przerwie w rozmowie (nowa ścieżka pliku) publikuj z parametrem `url` istniejącego artifactu, inaczej powstaje duplikat. Zapisz URL-e kart w plikach projektu.
- Teksty w instrukcji montażu z liczbami (wysokości, odległości od naroża, luzy) generuj f-stringiem z geometrii; po zmianie wymiaru grep po starych wartościach w HTML.
- Helpery `hdim()` i `vdim()` z liniami pomocniczymi i znacznikami; liczby z przecinkiem dziesiętnym. Czcionka wymiarów min. 13 px w jednostkach rysunku, opisy krawędzi w osobnych liniach (lewy i prawy opis nie mogą się nakładać). Etykiety wymiarów licz z geometrii, nie wpisuj ręcznie (raz pomyliły się przy rysunku odwróconym).
- CSS z tokenami kolorów i trybem ciemnym dla artifactu, plus `@media print`: białe tło, `svg{max-height:118mm}`, `h2{break-after:avoid}`, łamanie stron przed dużymi rysunkami, tabele `break-inside:avoid`.
- Po wygenerowaniu zrób zrzut całej strony i podgląd stron PDF (pdftoppm) i obejrzyj: nachodzące napisy, ucięte tabele, osierocone nagłówki. Popraw przed wysłaniem.
- PDF wyślij plikiem (do druku), stronę jako artifact. Przypomnij, że artifact jest prywatny i trzeba go udostępnić osobie, która ma go zobaczyć.
