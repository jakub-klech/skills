---
name: "ocena-pomyslu-na-produkt"
description: "Szybka ocena pojedynczego pomysłu użytkownika na produkt lub dodatkowy przychód (aplikacja, aktor, wtyczka, SaaS): kryteria, konkurencja w miejscu sprzedaży, pytania zabójcze, werdykt z testem."
metadata:
  version: 1.0.0
---

# Ocena pomysłu na produkt

Używaj, gdy użytkownik rzuca pojedynczy pomysł na produkt albo źródło dodatkowego przychodu ("a aplikacja dla X?", "a może aktor do Y?", "przeanalizuj ponownie Z"). Cel: werdykt w 20-30 minut i 3-6 wyszukiwaniach, bez pełnego researchu.

Nie używaj do: szerokiego szukania nisz (to zadanie na pogłębiony research), przeglądu wymagań i PRD, decyzji technicznych w trakcie budowy.

Pisz po polsku, konkretnie, z liczbami i linkami. Bez myślników typu em dash i en dash. Rzeczy do zrobienia jako checklisty `- [ ]`.

## Krok 0. Czy to już było oceniane

Przeczytaj listę odrzuconych i zaparkowanych pomysłów, jeśli użytkownik ją prowadzi (np. `docs/ideas/`), albo przeszukaj wcześniejsze rozmowy po nazwie pomysłu.

- Pomysł odrzucony: nie oceniaj od nowa, chyba że pojawił się nowy fakt albo użytkownik wprost prosi o ponowną analizę. Wtedy zacznij od tego, co się zmieniło.
- Pomysł zaparkowany: sprawdź jego "warunek powrotu".
- Krytykę daj raz, rzeczowo. Po decyzji użytkownika wykonuj i nie wracaj do odradzania, chyba że pojawia się nowy konkretny fakt.

## Krok 1. Stałe kryteria użytkownika

Kryteria czytasz z instrukcji projektu albo z pliku `kryteria-pomyslow.md`. Gdy ich nie ma, zapytaj o tabelę raz, jedną wiadomością, i zaproponuj jej zapisanie:

| kryterium | przykład |
|---|---|
| czas na tydzień i model pracy | 5-10 h, intensywny start, potem utrzymanie |
| czego użytkownik nie chce robić | sprzedaż aktywna, budowanie publiczności, szkolenia |
| kto rozlicza płatności i VAT | platforma albo Merchant of Record |
| punkt odniesienia opłacalności | stawka godzinowa z głównej pracy |
| rynek i platformy | PL i UE, web tak, natywne iOS nie |
| ograniczenia umowne | zakaz konkurencji u pracodawcy (do sprawdzenia w umowie, nie spekuluj o treści) |

Sprawdź pomysł względem każdego punktu i napisz, które łamie.

## Krok 2. Testowalność wyników

Pytanie brzmi: "czy użytkownik może zweryfikować wyniki po swojej stronie?", a nie "czy sam byłby użytkownikiem". Wystarczy jedno z poniższych:

- reguły wynikają z przepisu lub specyfikacji i da się zbudować dane testowe z oczekiwanym wynikiem,
- istnieje niezależne źródło do porównania,
- ma własne dane, na których produkt można uruchomić.

Pomysł nie odpada dlatego, że użytkownik nie jest jego odbiorcą. Brak własnego użycia zapisz osobno jako słabszy wgląd w potrzeby klienta, nie jako powód odrzucenia.

## Krok 3. Konkurencja liczona w miejscu sprzedaży

Liczby bierz z listingu, nie z artykułów:

- Apify Store: liczba aktorów w niszy, użytkownicy łącznie i miesięcznie, cena, data ostatniej zmiany.
- Atlassian Marketplace, Shopify, sklepy z aplikacjami, Chrome Web Store: instalacje, oceny, liczba recenzji, cena.
- Poza marketplace'ami: gotowe produkty konsumenckie i funkcje wbudowane w duże systemy (np. systemy fakturowe, ERP).

Rozróżnij podaż i popyt. Wiele aktorów z zerem użytkowników oznacza brak popytu, nie wolną niszę. Sprawdź też, czy rzekomy wyróżnik nie jest już standardem u dużych graczy.

Przeczytaj recenzje i wątki z prośbami o funkcje, jeśli są. Jeden cytat z datą jest wart więcej niż ogólne "jest zapotrzebowanie".

## Krok 4. Pytania zabójcze

Odpowiedz krótko na każde:

1. Czy właściciel platformy albo duży gracz doda to natywnie w 12 miesięcy?
2. Czy ogólny asystent AI z pamięcią i konektorami zrobi to za darmo?
3. Czy źródło danych zabrania tego regulaminem (agregacja, scraping, dalsze udostępnianie)? Sprawdź regulamin i robots.txt, nie zakładaj.
4. Czy produkt wymaga powierzenia wrażliwych danych lub poświadczeń solo developerowi (tokeny, dostęp do faktur)?
5. Czy w wyniku są dane osobowe?
6. Jaka jest fosa i jak długo wytrzyma? "Dodaję LLM" nie jest fosą.
7. Kto płaci i ile płaci dziś za najbliższy zamiennik?
8. Jak przychód będzie opodatkowany (w Polsce stawka ryczałtu zależy od rodzaju usługi)? Stawki nie podawaj z pamięci, zaznacz jako pytanie do księgowej.
9. Czy jest twardy termin albo zmiana, która otwiera okno (regulacja, migracja, wycofanie produktu)? Przy przepisach sprawdź przepisy przejściowe i okresy bez egzekwowania, nie tylko datę wejścia w życie.
10. Jeśli produkt dotyka zgodności z prawem: czy wspiera, czy certyfikuje? Certyfikowanie odpada.

## Krok 5. Rachunek

Podaj szacunek, nie obietnicę:

- nakład startowy w godzinach i utrzymanie w godzinach miesięcznie,
- przychód miesięczny w trzech scenariuszach po 12 miesiącach z jawnymi założeniami (liczba płacących, cena, churn),
- ilu płacących trzeba do 100 USD miesięcznie,
- efektywna stawka w PLN/h w scenariuszu bazowym wobec punktu odniesienia z kroku 1.

Odejmuj koszty po stronie twórcy (compute, zapisy stanu, API modeli), zanim podasz kwotę "na rękę".

## Krok 6. Werdykt

Jeden z czterech, na początku odpowiedzi:

- **BUDOWAĆ**: tylko gdy jest dowód popytu z miejsca sprzedaży.
- **TEST**: najtańszy test w 1-2 tygodnie z progiem liczbowym i progiem rezygnacji.
- **ZAPARKOWAĆ**: z warunkiem powrotu.
- **ODRZUCIĆ**: z jednym zdaniem powodu i tym, co musiałoby się zmienić.

Format odpowiedzi:

1. Werdykt i jedno zdanie uzasadnienia.
2. Co sprawdzone, z linkami. Oznacz [F] fakt ze źródła, [W] wnioskowanie, [NZ] niezweryfikowane.
3. Które kryteria z kroku 1 pomysł łamie.
4. Odpowiedzi na pytania zabójcze, tylko te istotne.
5. Rachunek.
6. Test z progiem albo warunek powrotu.
7. Gotowy wpis do właściwego pliku w projekcie (nowy plik pomysłu, wiersz w odrzuconych albo punkt w pobocznych). Plików w projekcie nie zmieniaj bez akceptacji.

Jeśli pomysł jest wariantem albo modułem istniejącego, powiedz to wprost i zaproponuj połączenie zamiast osobnego produktu.

## Kiedy zaproponować pogłębiony research

Gdy po kroku 3 nadal brakuje danych o popycie, a pomysł przeszedł kryteria i pytania zabójcze. Zlecenie researchu ma zawierać:

- pełny kontekst ograniczeń użytkownika i listę pomysłów już odrzuconych,
- polecenie: zawęź zakres, ale zweryfikuj do końca z właściwego źródła; nie zostawiaj dużych obszarów jako niezweryfikowane,
- wymóg linku i daty przy każdej liczbie, oznaczeń faktów i wnioskowania, zaznaczania źródeł z interesem w zawyżaniu,
- wymóg testu walidacyjnego z progiem i uczciwej oceny prawdopodobieństwa,
- wynik po polsku.

## Antywzorce (wszystkie już się zdarzyły)

- Ocenianie rynku po artykułach zamiast po liczbach z listingów.
- Odrzucenie pomysłu, bo użytkownik sam by go nie używał, zamiast pytania o weryfikowalność wyników.
- Uznanie za fosę funkcji, którą duzi gracze już mają.
- Porównywanie punktacji z różnych researchy, które miały różne kryteria.
- Podawanie przychodu brutto jako kwoty dla twórcy.
- Obiecywanie w opisie produktu funkcji, której mechanizm nie dostarcza.
- Połowiczna weryfikacja podana jako pewna. Czego nie sprawdzono, oznacz [NZ].
- Wracanie do odradzania po decyzji użytkownika bez nowego faktu.
- Proponowanie szkoleń, kursów lub konsultingu jako "lepszej alternatywy".
