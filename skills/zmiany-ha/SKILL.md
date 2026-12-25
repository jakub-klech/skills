---
name: zmiany-ha
description: "Zmiana konfiguracji działającego Home Assistanta (automatyzacje, pomocniki, skrypty, integracje, nowe urządzenie w istniejącym wzorcu): odczyt stanu, kopia, dziennik, edycja przez API w karcie przeglądarki, test, wycofanie."
metadata:
  version: 1.0.0
---

# Zmiany w Home Assistant

Używaj, gdy Claude sam zmienia konfigurację Home Assistanta (HA). Nie używaj do instrukcji, które wykonuje człowiek, ani do pytań tylko o bieżący stan.

## 1. Start

1. Notatki instalacji, jeśli są: konwencje nazw, pomocniki, wcześniejsze zmiany.
2. „Zrób analogicznie jak przy X”: najpierw znajdź automatyzację X i skopiuj jej wzorzec, nie projektuj od zera.
3. Stan na żywo: konektor HA (`GetLiveContext`) albo `h.states` w karcie (sekcja 2). Encji nie zgadujesz: każde `entity_id` w nowej konfiguracji pochodzi z odczytu z tej sesji.

## 2. Dostęp

- Serwer MCP Home Assistanta daje stan i intencje (włącz, wyłącz, temperatura). Konfiguracji nim nie zmienisz.
- Konfigurację zmieniasz w karcie przeglądarki, w której użytkownik jest zalogowany do HA kontem administratora (Claude in Chrome, adres instalacji, np. `http://homeassistant.local:8123`). Hasła nie wpisujesz. Najlepiej użyć osobnego konta administratora dla Claude: zmiany są wtedy widoczne w historii pod jego nazwą.
- W karcie HA, przez narzędzie wykonujące JavaScript, odczekaj ok. 2 s po załadowaniu, potem `const h=document.querySelector('home-assistant').hass;`
  - odczyt automatyzacji: `await h.callApi('GET','config/automation/config/<id>')`
  - zapis: zmodyfikuj obiekt, `delete cfg.id`, `await h.callApi('POST','config/automation/config/<id>',cfg)`, odczekaj 1,5 s
  - włączenie i uruchomienie: `h.callService('automation','turn_on'|'trigger',{entity_id})`
  - wynik przebiegu: `h.callWS({type:'trace/list',domain:'automation',item_id:'<id>'})`, ostatni ślad: `state`, `error`, `script_execution`
- Jedno wywołanie JS to jedna logiczna operacja z odczytem zwrotnym. Zapis potwierdzasz ponownym GET albo stanem encji.
- To wewnętrzne API interfejsu HA i może się zmienić między wersjami. Gdy wywołanie zwraca błąd, nie próbuj na ślepo: sprawdź wersję HA i zaproponuj zmianę przez interfejs.

## 3. Kolejność pracy

1. Plan w odpowiedzi: co, na jakich encjach, jak cofnąć. Dopisanie encji do istniejącego wzorca na polecenie użytkownika wykonujesz od razu. Rzeczy nowe dla systemu (integracja, dodatek, wystawienie encji do asystenta albo na zewnątrz) czekają na decyzję.
2. Kopia zapasowa HA przed zmianą. Zapisz jej godzinę.
3. Wpis w dzienniku zmian PRZED zmianą: plan, encje, sposób cofnięcia. Dziennikiem może być plik `ha-dziennik.md`.
4. Zmiana przez API. Opis automatyzacji (`description`) zawiera: co robi, konwencję pomocników, odwołanie do dziennika. Dzięki temu następne dopisanie urządzenia nie wymaga szukania.
5. Weryfikacja: uruchomienie albo próba na sucho (np. próg zmieniony tymczasowo, bez wysyłki), ślad bez błędów, stan encji. Czego nie da się sprawdzić bez fizycznego działania (zamoczenie czujnika, otwarcie okna), to zadanie dla użytkownika z oczekiwanym wynikiem.
6. Ekspozycja nowych encji: `h.callWS({type:'homeassistant/expose_entity/list'})`. Przy włączonym automatycznym udostępnianiu nowa encja może być od razu sterowalna przez asystenta. Encję sterowalną, której użytkownik nie kazał wystawić, wypisz w raporcie. Ekspozycji sam nie zmieniasz.
7. Wpis w dzienniku PO zmianie: jako zmierzone tylko to, co odczytałeś.

Godziny w dzienniku bierzesz z zegara HA albo ze śladu, nie z szacunku.

## 4. Pułapki

- Zigbee2MQTT: encja staje się `unavailable` tylko przy włączonym `availability`. Bez tego automatyzacje typu „niedostępny 30 min” nigdy nie zadziałają.
- Integracje przez chmurę (np. Tuya): niedostępność może oznaczać awarię chmury, nie urządzenia.
- Urządzenia z `assumed_state` nie raportują prawdziwego stanu: potwierdza go tylko obserwacja.
- Głowice z własnym harmonogramem w trybie `auto` zwykle wymagają `heat`, żeby HA mógł nimi sterować.
- Gdy integracja robi coś natywnie (np. wykrywanie okna w termostacie), nie dubluj tego automatyzacją.

## 5. Powiadomienia

Nową akcję powiadomienia kopiujesz z istniejącej automatyzacji o tym samym poziomie pilności, z blokadą powtórek (pomocnik `input_datetime` albo `input_text`). Alarm przebijający tryb cichy tylko dla zdarzeń wymagających natychmiastowej reakcji (zalanie, dym), za zgodą użytkownika.

## 6. Granice

- Tokenów i haseł nie zapisujesz w czacie, dzienniku ani opisach automatyzacji.
- Zamków, bram, alarmu i ogrzewania nie testujesz przez faktyczne uruchomienie bez zgody.

## 7. Raport

1. Co działa i od kiedy (jedno zdanie na automatyzację, nazwy encji w `kodzie`).
2. Co sprawdziłeś i o której, co jest tylko wnioskiem.
3. Cofnięcie: kroki albo kopia z godziną.
4. Testy po stronie użytkownika jako checklista.
