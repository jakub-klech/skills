# Objawy, przyczyny, działania i protokół zdjęć

Wersja startowa z praktyki na jednej drukarce Bambu Lab. Tabela podpowiada pierwszą hipotezę; rozstrzyga sprawdzenie z kolumny „sprawdzenie”.

## Objaw, przyczyna, działanie

| objaw | najczęstsza przyczyna | litera | sprawdzenie | działanie |
|---|---|---|---|---|
| pętle i nitki pod stropem otworu, pierścień w powietrzu | płaski strop nad otworem albo pogłębieniem od stołu | M | przekrój modelu, podgląd warstw, bramka K06 | zmiana geometrii (warstwy ofiarne, stożek, inny kierunek śruby) |
| część oderwana, wąski pasek przewrócony | wyspa 1. warstwy za mała | M | bramka K02 | poprawka wycinka albo orientacji |
| przebita skórka, odcisk napisu po drugiej stronie | za mało warstw nad kieszenią albo za napisem | M | bramka K07, grubość w przekroju | więcej materiału nad kieszenią |
| kształt na 1. warstwie zalany do prostokąta albo zniknął | element cieńszy niż warstwa | M | bramka K03 | kształt wyciągnięty na pełne warstwy |
| duże płaskie powierzchnie wiszą, nitki od spodu | dno albo strop nad pustką | M | bramka K05 (mostki, wsporniki) | dno w stopkach, podparcie w modelu |
| wiszące obwody i prześwit w pierwszej warstwie nad małą pustką (skrzyżowanie stopek, styk naroży) | pustka szersza niż ok. 3 mm pod skórką 2 warstw, krótkie przęsło | M | bramka K05 (szerokość pustki), przekrój warstw w miejscu wady | komin albo podparcie w modelu |
| defekty rosnące z wysokością na cienkich ścianach | drgania wolnego końca | M, potem P | film zwolniony, bramka K10 | druk na płasko, spięcie ścian, zwalnianie od wysokości |
| przebicie wypełnienia, nierówny połysk góry | pełne warstwy wewnętrzne za szybko | P | prędkość objętościowa w podglądzie | limit w presecie (wartość z rejestru kalibracji) |
| rozwarstwione krawędzie stopni, zadziory w otworach | podniesione prędkości nawisu | P | porównanie z presetem systemowym | nawisy systemowe |
| ukośne rysy na świeżej warstwie, zarycie dyszy w 1.-2. warstwę | przyczyna nierozstrzygnięta; kandydaci: retrakcja w wypełnieniu, wysokość 1. warstwy, nadmiar na skrzyżowaniach, oś Z | brak litery, dopóki test nie rozstrzygnie | zdjęcie warstwy, porównanie filamentów na tym samym pliku | obserwacja, test jednej zmiennej po decyzji użytkownika |
| puszyste, włosowate nitki, ciemniejsze na tle części (PLA Matte) | wyciek na przejazdach bez retrakcji | P | jak wyżej; wspólna przyczyna z rysami | najpierw test przejazdów, potem temperatura na teście nitek |
| nitki PETG | preset Generic zamiast presetu producenta | P | nazwa presetu filamentu w pliku | właściwy preset; dopiero potem temperatura, retrakcja |
| grudki na narożach, nierówne linie na jednej ścianie | szew | P | widok szwu w podglądzie | test szwu |
| okrągłe otwory nieco za małe | zwężenie otworów w FDM, stała cecha | K | kupon wymiarowy | pasowanie w modelu z rejestru kalibracji, nie kompensacja w slicerze |
| obrys i owalność poza normą | kalibracja ruchu (Vision Encoder) nieaktualna albo wyłączona | K, H | przełącznik w opcjach druku, `wazne_do` w rejestrze | kalibracja |
| smugi, niedoekstruzja jednej szpuli | szpula albo podawanie (karton, opór) | F | ten sam plik z inną szpulą | zmiana szpuli, uchwyt zewnętrzny |
| komunikat o zbyt dużym oporze w AMS | szpula kartonowa, ranty | F, H | obrót szpuli ręką | adapter, przewinięcie, uchwyt zewnętrzny |
| wymiar w Z inny niż w modelu | grubość nie jest wielokrotnością warstwy | M | bramka K08 | poprawka wymiaru |
| magnes nie trzyma | zły typ gniazda albo tworzywo między magnesem a stalą | M, W | próba każdego gniazda osobno | standard gniazda z rejestru; pytanie, co jest po drugiej stronie |
| część zgodna z modelem, ale nie działa (zawartość wystaje, zahacza) | wymaganie nie było zebrane | W | porównanie z dokumentem WYMAGANIA, bramka K13 | nowe W-xx, nowa wersja modelu |
| złącze nie daje się złożyć albo koliduje przy wsuwaniu | kolizja na drodze montażu | M | bramka K12 | poprawka złącza |
| szorstka powierzchnia, znaki, tekstura | cecha modelu albo płyty | 0 | pytanie do użytkownika, model autora | brak |

## Protokół zdjęć

Lista dla użytkownika przy pierwszej ocenie danego typu części:
- ekran podsumowania druku (albo zrzut z Bambu Handy)
- spód (pierwsza warstwa) na wprost
- ściany w świetle bocznym (linie, szew i drgania widać tylko pod kątem)
- górna powierzchnia w świetle bocznym
- każdy nawis, most, otwór i gniazdo z bliska
- część z pasowaniem: złożenie i zdjęcie szczeliny
- kupon: element z widocznym oznaczeniem wariantu, potem jego obroty, potem następny
- przy wadzie: jedno zdjęcie z linijką albo suwmiarką w kadrze
- nowy preset albo filament: pierwsze 2 do 3 warstw w trakcie druku

## Lekcje z ocen

- Ciemne smugi na matowej bieli okazały się cienkimi nitkami, nie brudem: nieznany ślad opisuj i pytaj.
- Obserwacja przypisana do złego elementu wymagała korekty: element nazywa użytkownik.
- Ważenie szpuli po serii testów bez gramów jest kontrolą rachunku magazynu; proponuj je przy stanie przybliżonym, nie rutynowo.
