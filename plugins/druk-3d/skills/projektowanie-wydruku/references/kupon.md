# Kupon z wycinków części

Kupon sprawdza niewiadome (pasowanie w nowym kontekście, nowy detal). Błędy projektu (mosty, wsporniki, skórki) łapie bramka, nie kupon.

## Budowa

- Wycinki pochodzą z prawdziwych części i z tego samego generatora co pełna część. Osobna geometria „na próbę” niczego nie dowodzi.
- Każdy wycinek jest jedną wyspą na 1. warstwie. Rowek otwarty od stołu tnie wycinek na paski, które się odrywają.
- Wycinek nie kończy się tam, gdzie pełna część ma podporę albo mostek. Krawędź cięcia sprawdź w bramce (K05): wspornik na krawędzi cięcia, którego pełna część nie ma, to wada kuponu.
- Warianty jednej zmiennej oznaczasz kropkami (1, 2, 3). Jedna zmienna na wycinek.
- Kupon przechodzi przez bramkę jak pełna część.
- Najpierw gotowy test społeczności. Z serwisu z modelami bierzesz samą siatkę: projekt autora niesie jego ustawienia.

## Dokumenty kuponu

W `ustawienia.md` kuponu:
- tabela: część, kropki, wariant, co sprawdza (numer niewiadomej)
- legenda rozmieszczenia na stole i kolejność oceny
- nawisy i mostki, które zostają celowo, z wymiarem

Instrukcja oceny dla użytkownika: kroki po kolei, rysunek, szablon wyników do skopiowania.

## Ocena

- O pasowaniu decyduje próba w ręku, nie suwmiarka. „Trzyma bez siły”, nie „na wcisk”.
- Gniazda magnesów próbuj pojedynczo, pozostałe magnesy z dala.
- Zdjęcia: element z widocznym oznaczeniem wariantu, potem jego obroty, potem następny.
- Wynik zapisujesz według skilla `ocena-wydruku` (obserwacje) i `kalibracja-druku` (pasowanie z kontekstem w rejestrze).
- Tabela po ocenie: założenie, zmierzone, decyzja. Zmiana parametru generatora po akceptacji użytkownika.
