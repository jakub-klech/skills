---
name: "formatki-meblowe"
description: "Projekt prostych mebli i zabudów z płyty (skrzynki, szuflady, przegrody, kanały) i karta formatek dla stolarza: wymiary gotowe, okleiny, otwory, rysunki, PDF, test 3D w FreeCAD, lista zakupów."
metadata:
  version: 1.0.0
---

# Formatki meblowe dla stolarza

Używaj, gdy użytkownik projektuje coś z płyty meblowej (skrzynka, zabudowa, półka, przegroda, osłona) albo chce zlecić docięcie formatek w hurtowni lub u stolarza. Wynik to karta, z którą da się pojechać do warsztatu bez dopytywania.

## 1. Zbierz dane, zanim cokolwiek narysujesz

- **Wnęka albo miejsce w świetle**: szerokość, wysokość, głębokość. Poproś o pomiar w trzech miejscach i licz od najmniejszego wyniku.
- **Materiał**: grubość płyty (domyślnie 18 mm), kolor albo dekor (dopasuj do istniejącego mebla), okleina (domyślnie PCV 1 mm w kolorze płyty, na widoczne krawędzie 2 mm, jeśli użytkownik chce trwalej).
- **Co przechodzi przez meble**: otwory w ścianach, bokach, plecach, kable, kratki, wentylatory, zawiasy. Każdy taki element ma swój wymiar katalogowy i musi być potwierdzony z produktem w ręku (kieszeń kratki, rozstaw śrub wentylatora itd.).
- **Nie zgaduj wymiarów sprzętu**: pytaj o odczyt albo zdjęcie, a wymiar wzięty od sprzedawcy oznacz jako do potwierdzenia.
- **Parametry ze sklepu sprawdzaj z kartą producenta i ze zdrowym rozsądkiem.** Przykład: sprzedawca kratki 17x30 podał kieszeń 301 mm przy licu 301 mm, czyli zero zakładki i lico wpadające w otwór. Producent podawał kieszeń 275 × 152, lico 301 × 170. Zawsze licz zakładkę lica na płytę (min. 5 mm na stronę) i odległość lica od krawędzi formatki.
- **Produkty o krytycznym wymiarze zamawiaj przed cięciem formatek** i mierz je suwmiarką po dostawie (kieszeń kratki, rozstaw śrub, grubość filcu).
- **Instalacje w ścianie, zanim zaplanujesz kołek.** Zapytaj o zdjęcia z budowy albo przebieg przewodów. Nad drzwiami, przy ościeżnicach i narożnikach w ścianach G/K zwykle biegną wiązki. Gdy jest gęsto, mocuj do stropu żelbetowego (wykrywacz na przewody w bruzdach i zbrojenie) zamiast w G/K.
- **Cięcie otworu w ścianie z przewodami:** warstwa po warstwie (nożem albo multitoolem płytko), najpierw mały otwór rewizyjny, przewód odsunąć i przypiąć opaską poza obrys rękawu.
- **Wymiary pomieszczeń, ścian, otworów i stałych mebli** trzymasz w jednym pliku projektu z datą pomiaru. Szacunek z modelu jest tam oznaczony „do zmierzenia”, dopóki użytkownik go nie zmierzy.
- **Masę i wstępny kosztorys liczysz od początku projektu**, przy każdej wersji, nie dopiero w karcie końcowej.
- **Łącząc projekty w jednym modelu, importujesz je z ich plików** (model FreeCAD, generator), nie przepisujesz wymiarów ręcznie.

## 2. Układ współrzędnych i bazy

- Ustal jeden układ dla całego mebla, np. X od wskazanego boku, Y od frontu w głąb, Z od dołu. Zapisz go na górze projektu.
- Dla każdej formatki podaj **krawędź bazową**, od której liczone są wymiary ("od lewej krawędzi", "od krawędzi przedniej", "od dołu"). Stolarz nie zna układu mebla, zna tylko formatkę.
- Jeśli formatkę da się odwrócić bez zmiany sensu (prostokąt z symetrycznym wzorem), napisz to wprost; jeśli nie, oznacz lico, z którego się wierci.

## 3. Wymiary

- Podawaj **wymiary gotowe, razem z okleiną**. Hurtownie i stolarze odejmują okleinę sami, ale trzeba to napisać.
- Luz montażowy: 1 mm na stronę we wnęce (formatka 2 mm krótsza od wnęki), 1 mm między elementami, które mają się wsuwać.
- Wszystko w mm. Tolerancja ± 0,5 mm, chyba że coś wymaga ciaśniej.
- Zapis wymiaru: długość × szerokość × grubość, z dopiskiem, który wymiar jest którym (szer. × wys., wys. × głęb.).
- **Każda formatka ma pełne wymiary w zestawieniu i na rysunku**, także te bez obróbki (prostokąt z oboma wymiarami opisanymi nazwą). Stolarz nie może niczego wyliczać ani zgadywać.
- **Wysokość składaj z warstw i wypisz je**: ślizgi z filcem (zmierzone po zakupie, domyślnie 5 mm), dno, boki, szczelina na uszczelkę, strop. Każdy milimetr zjada margines otworów.
- **Elementy wysuwane** (szuflada, moduł): luz 3 mm na stronę pod uszczelkę szczotkową, ograniczniki tylko w jednym miejscu.
- **Standardowe narzędzia**: średnice otworów z typowego szeregu otwornic (np. 127, 133, 140, 152 mm); wybierając średnicę, powiedz dlaczego. Pod wentylator 140 mm najlepiej Ø140, jeśli margines ≥ 25 mm na to pozwala.
- **Wycięcie pod kratkę z kieszenią** = kieszeń + 2 mm. Pas płyty nad wycięciem w froncie min. ok. 35 mm, jeśli front ma być ciągnięty za ten otwór (pas 27 mm był za cienki wizualnie i wytrzymałościowo).
- **Kanały powietrza**: każdy przelot (pod przegrodą, między komorami, otwór w ścianie) licz jako pole przekroju i porównuj z polem czynnym wentylatorów (140 mm ≈ 13 000 mm² na wirnik). Nie schodź poniżej ok. 0,9 tej wartości. To sito geometrii; ile powietrza przejdzie, liczysz skillem `przeplyw-powietrza`. Wentylator od ścianki min. 20-25 mm; bok wentylatora od strony wylotu zasłaniaj płytą (np. przedłużeniem przegrody, „językiem”), gdy chodzi o hałas.
- **Połączenia preferuj od środka na kątownikach**, gdy użytkownik skręca sam: stolarz tylko tnie, okleja i robi duże otwory, a front nie ma dziur.
- **Pas płyty pod i nad każdym dużym wycięciem: min. 35 mm, sprawdzany automatycznie** w tabeli marginesów dla wszystkich krawędzi, nie tylko górnej. Najłatwiej przeoczyć pas pod wycięciem.
- **Przekroje licz netto**: po odjęciu pianki i dla każdego ustawienia przegrody osobno. Przy zmianie wysokości skrzyni podaj tabelę: obniżenie, szczelina, przekrój vs 0,9 pola wentylatorów.
- **Materiał skrzyni akustycznej**: ścianka min. ok. 7 kg/m² (prawo masy, izolacyjność ok. 24 dB przy 500 Hz). Styropian (ok. 0,6 kg/m²) przepuszcza dźwięk ścianami i jest palny: odpada. Lżejsza alternatywa bez zmiany wymiarów: sklejka topolowa 18 mm.

## 4. Kontrola kolizji (obowiązkowa, przed wysłaniem)

To jest krok, który raz już złapał błąd: listwa pod front zachodziła 7 mm na otwór w boku regału, a jej wkręty wypadały 2 mm od krawędzi otworu.

Dla każdej pary elementów sprawdź w trzech osiach, czy obszary się nakładają:
- formatka vs otwór w meblu lub ścianie,
- wkręt, kołek, otwór vs otwór przelotowy, wycięcie, krawędź (odległości od krawędzi i średnice wyłącznie według sekcji 4a),
- wentylator, ramka kratki, kieszeń vs sąsiednie formatki i wkręty,
- elementy ukryte (kątowniki, klocki, pianka) vs przepływ powietrza i kable.

Przelicz to skryptem albo w tabeli, nie na oko. Kolizję popraw w projekcie i powiedz użytkownikowi wprost, co było źle i co zmieniłeś.

- **Luz nad elementem po uniesieniu** licz z grubością wieszaka, łbów i przetłoczeń kątowników (przetłoczenie w narożu wchodzi w luz).
- **Liczby do rysunku i odpowiedzi bierz z generatora**, nie z pamięci rozmowy.

## 4a. Marginesy wytrzymałościowe (obowiązkowe)

Każdy otwór sprawdź pod kątem pęknięcia płyty i nośności połączenia, nie tylko kolizji:
- **Otwór w krawędzi (czole) płyty**: zawsze w osi grubości (środek w połowie grubości, 9 mm przy płycie 18). Średnica taka, żeby z każdej strony została ścianka min. 5 mm: przy płycie 18 mm najwyżej Ø 8 (kołek Ø 8, pilot Ø 5 pod konfirmat 7 × 50). Wkręt w krawędź tylko z pilotem (ok. 70% średnicy wkrętu), nigdy bez nawiercenia. Płyta cieńsza niż 16 mm: bez otworów w krawędzi, łącz przez lico albo kątownikiem. Min. **50 mm od końca krawędzi** (standard konfirmatów). Krótszy element = mniej połączeń, nie bliżej końca.
- **Połączenie front z krawędzią**: konfirmat 7 × 50 (Ø 7 w licu z pogłębieniem, Ø 5 w krawędzi gł. ok. 35), nie cienki wkręt 3,5 w czoło.
- **Otwór w licu blisko krawędzi**: min. 25 mm od krawędzi, liczone od osi otworu, a przy otworze powyżej Ø 10 od jego krawędzi (jak mostek). Wyjątek tylko wtedy, gdy otwór musi trafić w oś płyty licującej się z tą krawędzią (np. front licowany z bokiem): wtedy 9 mm przy płycie 18 mm i to jest celowe, napisz to w uwagach.
- **Mostek między dużymi otworami** (otwornica) i od otworu do krawędzi: min. 25 mm.
- **Małe klocki**: nie wierć w ich krawędziach; mocuj przez lico albo kątownikiem.
- **Wycięcia w istniejącym meblu**: sprawdź szerokość pozostałego pasa płyty i czy nie przecina rzędu otworów pod kołki półek.
- Wypisz wynik kontroli marginesów skryptem (min. odległości dla każdego otworu), zanim wyślesz kartę.

## 4b. Mocowania i ograniczniki

- Każde okucie (push-to-open, magnes, zatrzask, ogranicznik) potrzebuje stałej powierzchni w kierunku ruchu. Zanim je zaproponujesz, wskaż, do czego dokładnie się mocuje, i sprawdź, czy element ruchomy (np. plecy szuflady) nie przechodzi przez to miejsce przy wysuwie.
- Do cienkich pleców HDF niczego nie mocujemy. Można się o nie oprzeć filcem tylko przy krawędzi, gdzie są przybite do boku.
- Siłę trzymania porównaj z obciążeniem (tarcie filcu ok. 0,2-0,3 × ciężar vs nadciśnienie wentylatorów), zanim dodasz zatrzask.
- Skrzynię zlecaj stolarzowi do skręcenia na konfirmaty; front na złączach mimośrodowych, żeby lico zostało czyste. Użytkownik może dostać formatki do samodzielnego złożenia (jak IKEA), więc konfirmaty, zaślepki i mimośrody zawsze trafiają na listę zakupów.
- **Kolejność montażu** wypisz w uwagach, gdy łby którychś konfirmatów stają się niedostępne po złożeniu (np. przegroda z przegrodą przed wstawieniem do skrzyni). Tak samo montaż wentylatorów: przed wstawieniem przegrody, jeśli potem nie ma dojścia wkrętakiem, i ścieżka serwisowa na wymianę.
- Konfirmat w krawędzi obok dużego otworu: licz odległość końca otworu (gł. 35, jak w sekcjach 4a i 5) od krawędzi otwornicy, min. 8 mm.
- **Wieszaki i okucia najpierw ze sklepu, dopiero potem na zamówienie** (drożej i dłużej). Przed zaproponowaniem gotowego kątownika sprawdź: długość ramienia vs wymagana zakładka (min. 25 mm na element), grubość, przetłoczenie w narożu, zapas wytrzymałości (naprężenie w zgięciu i ugięcie od momentu skrzyni), położenie względem otworów w ścianie.
- **Wiercenie przy narożniku ściana-strop**: oś otworu min. ok. 25 mm od ściany (promień uchwytu wkrętarki), długie wiertło; akryl w narożniku wyciąć, bo kątownik nie siądzie.
- **Nieszczelności**: liczą się szpary przed labiryntem (tylne krawędzie przy ścianie, złącze kulisy z dnem i bokami); szpary przy froncie prawie nie. Złącza wewnętrzne obejścia labiryntu uszczelnij akrylem. Test po montażu: dym (kadzidełko) przy krawędziach, bo skrzynia jest w podciśnieniu.

## 4c. Test 3D w FreeCAD (gdy jest konektor)

Gdy w sesji jest narzędzie `freecad__execute_code`, przed budową modelu przeczytaj `references/freecad.md`: budowa modelu, testy kolizji, wysuwu i zawieszania, pułapki, raport.

## 5. Obróbka: jak opisać otwory

**Oznaczenia otworów unikalne w całym projekcie** (A na F1, B, C, D na F2, E na F3, G na F4 itd.), nigdy te same nazwy na dwóch formatkach. Przy otworze w krawędzi dopisz, że idzie w głąb płyty wzdłuż jej płaszczyzny.

Każdy otwór ma: oznaczenie (A1, B1...), średnicę, położenie od krawędzi bazowych, głębokość albo "przelotowy", stronę wiercenia, fazę lub pogłębienie.
- Otwór w licu: "Ø 3 gł. 15 w licu".
- Otwór w krawędzi: "Ø 3 gł. 25 w krawędzi przedniej, w osi grubości (9 mm)".
- Przelotowy pod łeb wkrętu: "Ø 4,5 przelotowy, faza 90° od lica" (wkręt 4).
- Pod konfirmat: "Ø 7 przelotowy z pogłębieniem od lica" + "Ø 5 gł. 35 w krawędzi, w osi grubości".
- Duże otwory (otwornica): średnica narzędzia i środek.
- Wycięcia prostokątne: zakres od-do w obu osiach, naroża (ostre albo R).
- Rozstawy standardowe: wentylator 120 mm = 105, 140 mm = 124,5; otwór pod 140 mm: otwornica Ø140 (standard), mniejsza tylko gdy brakuje marginesu.
- Formatki z HDF 3 mm (rękaw, kanał) wpisuj do zestawienia jak każdą inną, z dopiskiem materiału i informacją, kto skleja.
- Złącza do płyty 18 mm: konfirmat 7 × 50 w krawędź; wkręt 4 × 30 przez front w lico elementu za nim (pilot Ø 2,5); 3 × 12 w lico od środka, żeby nie przebić.

## 6. Karta dla stolarza

Zbuduj jedną stronę HTML generowaną skryptem Python (wymiary w mm jako jednostki SVG, rysunki w skali 1:1 w viewBox), opublikuj jako artifact i wygeneruj z niej PDF A4 Playwrightem.

Zawartość, w tej kolejności:
1. **Nagłówek**: nazwa, zamawiający, data, liczba pozycji i sztuk.
2. **Zestawienie**: poz., nazwa, szt., wymiar gotowy, okleina (które krawędzie), skrót obróbki.
3. **Uwagi ogólne**: materiał, okleina, wymiary gotowe, tolerancja, skąd liczone wysokości, co dopasować do produktu (np. kieszeń kratki, z zachowaniem środka wycięcia), że montaż jest na miejscu.
4. **Rysunek każdej formatki**: widok od lica, krawędź bazowa opisana, wymiary całkowite, łańcuch wymiarów do otworów i wycięć, okleina zaznaczona linią przerywaną w kolorze, otwory w krawędzi pokazane kreskowo. Pod rysunkiem tabela otworów.
5. **Widok złożenia** (poglądowy, z góry i przekrój od frontu): gdzie stoi każda formatka, co robi zamawiający sam (otwory w istniejącym meblu, ścianie, rękaw). Widok z góry rysuj tak, jak patrzy człowiek stojący przed meblem: **front na dole rysunku**, lewa i prawa strona zgodne z rzeczywistością. Przy kanałach powietrza dodaj **przekrój pionowy od frontu** przez osie wentylatorów, z drogą powietrza i wysokościami przelotów. Strzałki przepływu nie mogą przecinać napisów.
6. **Kontrola marginesów** jako tabela (miejsce, odległość, próg, wynik) plus zdanie o wyniku testu FreeCAD.
7. **Lista zakupów i kosztorys** (sekcja `noprint`, tylko dla użytkownika): pogrupowane wg sprzedawcy, każda pozycja z linkiem, ilością policzoną z projektu (np. liczba konfirmatów z oznaczeń otworów) i celem. Minimalizuj liczbę sprzedawców i policz dostawę. Ceny niesprawdzone oznacz. Kosztorys z widełkami i pozycją formatek jako [NIEPEWNE], suma i wariant tańszy.
8. **Brief dla FreeCAD** tylko wtedy, gdy nie ma konektora (sekcja 4c): markdown z układem współrzędnych (X w prawo, Y w głąb, Z w górę), tabelą brył min..max i gotowym makrem generowanym z tego samego pliku geometrii co karta.

Technika (generator, rysunki, CSS, PDF, publikacja): zanim zaczniesz budować kartę, przeczytaj `references/karta-technika.md`.

## 7. Gdzie zlecić

Szukaj lokalnie frazami „formatki meblowe na wymiar”, „cięcie i oklejanie płyt” i nazwą miasta. Sprawdź: czy oklejają, minimalne zamówienie, termin, format zlecenia (PDF, arkusz, własny formularz), opinie o dokładności cięcia. Godziny i warunki potwierdź przed poleceniem.

## 8. Zasady stylu

- Po polsku, bez myślników typu em dash i en dash jako pauzy.
- Oddzielaj wymiary zmierzone przez użytkownika od przyjętych z katalogu i od wyliczonych.
- Jedno pytanie na raz, tylko gdy brak wymiaru blokuje projekt; resztę przyjmij jako założenie i wypisz w uwagach.
- Szacunki akustyczne (tłumienie, hałas przed i po, przepływ) podawaj tabelą z pasmami i średnią, z wliczonymi nieszczelnościami i oporem skrzyni, oznaczone [WNIOSEK], z danymi wentylatora z karty producenta i propozycją pomiaru. Przepływ i opór skrzyni liczysz skillem `przeplyw-powietrza`.
