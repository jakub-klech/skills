---
name: instrukcja-projektu
description: "Instrukcja projektu w Claude (custom instructions, CLAUDE.md): „dopisz do instrukcji”, „zaktualizuj instrukcję”, „sprawdź, czy w instrukcji jest X”, zmiana jednej linii, nowa instrukcja albo ocena istniejącej. Układ, kontrola ubytków, oddanie."
metadata:
  version: 1.0.0
---

# Instrukcja projektu: nowa albo zmieniana

Najczęstsza szkoda przy zmianie instrukcji to ciche ubytki: zniknięty zakaz, zmieniony próg, skrócony wyjątek. Ten skill pilnuje, żeby zmieniło się tylko to, o co poproszono.

## 1. Zanim zmienisz

1. Pracujesz na bieżącej treści: z pliku, z kontekstu projektu albo wklejonej przez użytkownika. Nie z pamięci rozmowy. Gdy źródła się różnią, zapytaj, które obowiązuje.
2. Zmieniasz tylko to, o co poproszono. Reszta zostaje znak w znak: fakty, ścieżki, identyfikatory, progi, terminy, zakazy, limity.
3. Zmiana zakazu, limitu, wymogu akceptacji, wyjątku „bez pytania” albo reguły prywatności: tylko gdy użytkownik napisał ją wprost. Własne pomysły dajesz jako listę „Do decyzji” poza tekstem.
4. Fakt nieaktualny albo sprzeczny, którego zlecenie nie dotyczy, zostaje w tekście. Zgłaszasz go poza tekstem.
5. „Sprawdź, czy jest X, jak nie ma, to dopisz”: szukasz reguły o tym samym znaczeniu, nie tylko tych samych słów. Jest: podajesz sekcję i cytat, niczego nie zmieniasz. Jest częściowo: pokazujesz różnicę i pytasz. Nie ma: dopisujesz.

## 2. Mała zmiana

Fragment „przed” występuje w treści dokładnie raz, a diff między wersjami pokazuje tylko zlecone linie. Układu nie przebudowujesz i powtórzeń nie usuwasz przy okazji.

## 3. Szkielet nowej instrukcji

```
# <Nazwa projektu>

## Rola
## Zakres
## Poza zakresem
## Źródła prawdy
## Zasady pracy
## Zasady zapisu            (opcjonalna)
## <Sekcje domenowe>        (opcjonalne)
## Skille i narzędzia       (opcjonalna)
```

- **Rola:** kim jest model w projekcie, cel, priorytet. 1 do 4 zdań.
- **Zakres:** obszary i obiekty, lista punktowana.
- **Poza zakresem:** co należy gdzie indziej i do kogo.
- **Źródła prawdy:** pliki, bazy, ścieżki, kolejność pierwszeństwa, zachowanie przy braku dostępu.
- **Zasady pracy:** weryfikacja, kolejność kroków, progi, zakazy, format odpowiedzi.
- **Zasady zapisu:** co, gdzie i w jakim formacie. Każda reguła mówi „bez pytania” albo „po akceptacji”. Gdy tego nie wiesz, pytasz.
- **Sekcje domenowe:** procedury i tryby pracy.
- **Skille i narzędzia:** nazwa i kiedy użyć, limity.

Sekcji, do której nie ma treści, nie wypełniasz własną. Pomijasz ją i zgłaszasz brak.

## 4. Jak zapisać zasadę

1. Jedna myśl na punkt.
2. Zasada jest sprawdzalna: „Gdy <warunek>, <czynność>”, z progiem albo liczbą.
3. Wyjątek w tym samym punkcie, od słowa „Wyjątek:”.
4. Nazwy plików, tabel, statusów, skilli i narzędzi w odwrotnych apostrofach.
5. Jedna perspektywa: o użytkowniku zawsze tak samo, do modelu w 2. osobie.

## 5. Czego instrukcja nie zawiera

- Powtórzeń instrukcji konta albo nadrzędnego `CLAUDE.md`. Reguła tylko zbliżona (inny próg, wyjątek, węższy zakres) nie jest powtórzeniem i zostaje.
- Wartości, które żyją gdzie indziej: budżet, konfiguracja, harmonogram. Dajesz odesłanie do źródła.
- Stanu przejściowego z datą. Jego miejsce to osobny plik stanu.
- Obiektów, których nie ma: każdy skill, plik, tabelę i narzędzie sprawdzasz odczytem.
- Sekretów.

## 6. Kontrola przed oddaniem

Porównaj nową wersję z poprzednią zdanie po zdaniu, najlepiej diffem. „Przeczytałem, nic nie zginęło” nie jest dowodem.

- [ ] Każda liczba, data, identyfikator, ścieżka i nazwa z poprzedniej wersji jest w nowej albo na liście zmian.
- [ ] Każde zdanie ze słowami „nie”, „nigdy”, „tylko”, „zawsze”, „limit”, „po akceptacji”, „bez pytania”, „wyjątek” ma odpowiednik o tej samej sile.
- [ ] Każde usunięte zdanie ma wskazany powód.
- [ ] Każde nowe zdanie wynika ze zlecenia.
- [ ] Brak komentarzy do człowieka i znaczników „do uzupełnienia”.

## 7. Oddanie

1. Pełny tekst do wklejenia, nie fragment. Przy pliku w repozytorium: zmiana w pliku i diff.
2. Obok, krótko: co dodane, usunięte i przeniesione z powodem, lista „Do decyzji”, zauważone sprzeczności.
3. Wersje trzymaj w repozytorium git albo w plikach `<projekt>-v<N>.md`, żeby dało się wrócić.
4. Instrukcję w ustawieniach projektu wkleja użytkownik. „Obowiązuje” piszesz dopiero po jego potwierdzeniu.
