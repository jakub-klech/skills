-- Schemat bazy D1 pluginu druk-3d. Wykonaj raz na pustej bazie `druk3d`.
-- npx wrangler d1 execute druk3d --remote --file schema.sql

CREATE TABLE druk3d_konfig (
  klucz TEXT PRIMARY KEY,
  wartosc TEXT NOT NULL CHECK (json_valid(wartosc)),
  wersja INTEGER NOT NULL,
  opis TEXT,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE druk3d_czesc (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  kategoria TEXT NOT NULL CHECK (kategoria IN ('hotend','plyta','eksploatacja','chemia','narzedzie','sruba','nakretka','wkladka','magnes','lozysko','elektronika','podkladka','inne')),
  nazwa TEXT NOT NULL,
  wymiar TEXT,                       -- wymiar albo norma, np. 'M3x12 DIN 912 A2', '6x2 N35'
  dla TEXT,                          -- drukarka albo 'warsztat'
  status TEXT NOT NULL DEFAULT 'zapas' CHECK (status IN ('zapas','zamontowany','w_uzyciu','zamowiony','niesprawny','wycofany')),
  jednostka TEXT NOT NULL CHECK (jednostka IN ('szt','proc')), -- 'proc': drobnica, 100 szt. = 100
  stan REAL,                         -- sztuki albo procenty; NULL = nieznany
  min REAL,                          -- prog alertu; NULL = dla 'proc' domyslny z druk3d_konfig, dla 'szt' brak progu
  ostatnia_korekta TEXT,             -- data lokalna ostatniego nadpisania stanu przez uzytkownika
  cena_jedn_pln REAL,                -- do kosztu czesci w wydruku; NULL = nieznana
  zmierzone TEXT,                    -- wymiar krytyczny z pomiaru, np. '5,99 x 2,01'
  partia TEXT,                       -- sklep i data dostawy partii
  przeglad_termin TEXT,              -- data lokalna nastepnego przegladu albo wymiany
  sklep TEXT, link TEXT,
  zakup_id INTEGER,                  -- numer z wlasnego rejestru zakupow, opcjonalny
  uwagi TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT
);

CREATE TABLE druk3d_dziennik (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL, -- czas zdarzenia, lokalny, RRRR-MM-DD GG:MM
  krok TEXT, -- np. K1 (kalibracja), W-ORG01 (wydruk); NULL dla luznych zdarzen
  tresc TEXT NOT NULL, -- ze znacznikiem [ZMIERZONE]/[WNIOSEK]/[NIEPEWNE]; poprawka = nowy wpis "korekta wpisu #id"
  tags TEXT, -- po przecinku
  zrodlo TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')) -- UTC
);

CREATE VIRTUAL TABLE druk3d_dziennik_fts USING fts5(tresc, tags, krok, content='druk3d_dziennik', content_rowid='id', tokenize='unicode61 remove_diacritics 2');

CREATE TABLE druk3d_filament (
  kod TEXT PRIMARY KEY CHECK (kod GLOB '[A-Z]*-[0-9][0-9]'), -- TYP-NN, numer bez ponownego uzycia
  typ TEXT NOT NULL,                 -- PLA, PETG, ASA, ABS, TPU
  marka TEXT NOT NULL,
  linia TEXT,                        -- nazwa handlowa linii (PLA Basic, PLA Matte, Hyper-PLA...)
  linia_klasa TEXT NOT NULL CHECK (linia_klasa IN ('zwykly','mat','silk','wypelniony','przezroczysty','inny')),
  kolor TEXT NOT NULL,               -- nazwa koloru producenta
  kolor_grupa TEXT NOT NULL,         -- czarny, bialy, szary, czerwony... (klucz grupy zapasu)
  indeks TEXT,                       -- indeks sklepu albo producenta
  zl_kg REAL,                        -- cena biezacego zapasu; 0 = gratis; NULL = nieznana
  szpula_typ TEXT,                   -- np. 'karton 1 kg', 'wielorazowa'
  tara_g REAL,
  tara_pewna INTEGER NOT NULL DEFAULT 0 CHECK (tara_pewna IN (0,1)),
  rola TEXT NOT NULL DEFAULT 'okazjonalny' CHECK (rola IN ('podstawowy','okazjonalny','do_wycofania')),
  ulubiony INTEGER NOT NULL DEFAULT 0 CHECK (ulubiony IN (0,1)),
  min_g REAL,                        -- prog pozycji; NULL = obowiazuje tylko prog grupy
  zamiennik_kod TEXT REFERENCES druk3d_filament(kod),
  gdzie TEXT,                        -- 'AMS A1'..'AMS A4', 'uchwyt zewn.', 'pojemnik'
  wymaga TEXT,                       -- ograniczenie sprzetowe, np. 'dysza >= 0.6', 'uchwyt zewnetrzny'
  uwagi TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT
);

CREATE TABLE druk3d_filament_ruch (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL CHECK (substr(ts, 1, 10) GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]' AND substr(ts, 11) GLOB ' [0-9][0-9]:[0-9][0-9]'), -- czas zdarzenia, nie zapisu
  kod TEXT NOT NULL REFERENCES druk3d_filament(kod),
  rodzaj TEXT NOT NULL CHECK (rodzaj IN ('wazenie','zakup','wydruk','test','odpad','korekta')),
  delta_g REAL,                      -- zakup > 0; wydruk, test, odpad <= 0; NULL = masa nieznana
  stan_g REAL,                       -- tylko 'wazenie': masa netto pozycji po wazeniu
  pewnosc TEXT NOT NULL CHECK (pewnosc IN ('dokladne','przyblizone','brak')),
  pomiar TEXT,                       -- 'waga','waga brutto - tara','ekran','handy','slicer','szacunek','nominal'
  cena_pln REAL,                     -- tylko 'zakup': cena pozycji bez dostawy
  wydruk_id INTEGER REFERENCES druk3d_wydruk(id),
  zakup_id INTEGER,                  -- numer z wlasnego rejestru zakupow, opcjonalny
  dziennik_id INTEGER,
  uwagi TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  CHECK ((rodzaj = 'wazenie' AND delta_g IS NULL AND stan_g IS NOT NULL AND pewnosc <> 'brak')
      OR (rodzaj <> 'wazenie' AND stan_g IS NULL AND ((delta_g IS NOT NULL AND pewnosc <> 'brak') OR (delta_g IS NULL AND pewnosc = 'brak')))),
  CHECK (delta_g IS NULL OR rodzaj = 'korekta' OR (rodzaj = 'zakup' AND delta_g > 0) OR (rodzaj IN ('wydruk','test','odpad') AND delta_g <= 0))
);

CREATE TABLE druk3d_kalibracja (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  data TEXT NOT NULL,                -- data lokalna RRRR-MM-DD
  poziom TEXT NOT NULL CHECK (poziom IN ('A','B','C','D')), -- A drukarka, B filament x dysza, C proces, D pasowania
  drukarka TEXT NOT NULL DEFAULT 'X2D',
  filament_kod TEXT REFERENCES druk3d_filament(kod), -- NULL dla poziomu A
  dysza TEXT,                        -- '0.4', '0.6'
  hotend_typ TEXT,                   -- 'Standard', 'High Flow'
  preset_proces TEXT,
  parametr TEXT NOT NULL,            -- 'K','flow_ratio','mvs','nitki','ve','magnes_6x2_osmiokat'...
  wartosc TEXT,                      -- wartosc jak zapisana w presecie albo modelu
  wartosc_num REAL,
  kryterium TEXT,
  wynik_opis TEXT,
  kontekst TEXT,                     -- stan VE, partia czesci kupnej, plyta
  wazne_do TEXT,                     -- data lokalna; NULL = do zmiany kontekstu
  zrodlo TEXT,
  dziennik_id INTEGER,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE druk3d_kolejka (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  kod TEXT NOT NULL UNIQUE,          -- np. P12, KUPON-01, TACKA-1
  nazwa TEXT NOT NULL,
  projekt TEXT,                      -- klucz grupowania kosztu, np. ORG01, TACKA
  dla_kogo TEXT,
  termin TEXT,                       -- data lokalna RRRR-MM-DD
  status TEXT NOT NULL DEFAULT 'pomysl' CHECK (status IN ('pomysl','do_zaprojektowania','gotowe_do_druku','w_kolejce','w_druku','do_oceny','zamkniete','wstrzymane','odrzucone')),
  typ TEXT CHECK (typ IN ('wlasny','gotowy','test')),
  funkcjonalna INTEGER NOT NULL DEFAULT 0 CHECK (funkcjonalna IN (0,1)),
  link TEXT,                         -- zrodlo modelu (https)
  licencja TEXT,
  plik TEXT,                         -- sciezka pliku do ciecia
  wymagania TEXT,                    -- sciezka dokumentu WYMAGANIA
  dysza_wymagana TEXT,               -- '0.4', '0.6'; NULL = dowolna
  kalibracja_wymagana INTEGER NOT NULL DEFAULT 0 CHECK (kalibracja_wymagana IN (0,1)),
  poprzednik_id INTEGER REFERENCES druk3d_kolejka(id), -- np. kupon przed pelna czescia
  kolejnosc INTEGER,
  czas_szac_min REAL,
  uwagi TEXT,
  dziennik_id INTEGER,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT
);

CREATE TABLE druk3d_kolejka_potrzeba (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  kolejka_id INTEGER NOT NULL REFERENCES druk3d_kolejka(id),
  filament_kod TEXT REFERENCES druk3d_filament(kod),
  czesc_id INTEGER REFERENCES druk3d_czesc(id),
  ilosc REAL NOT NULL CHECK (ilosc > 0), -- gramy dla filamentu, sztuki dla czesci
  zrodlo TEXT NOT NULL CHECK (zrodlo IN ('slicer','bramka','szacunek')),
  uwagi TEXT,
  CHECK ((filament_kod IS NOT NULL) + (czesc_id IS NOT NULL) = 1)
);

CREATE TABLE druk3d_obserwacja (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL CHECK (substr(ts, 1, 10) GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]' AND substr(ts, 11) GLOB ' [0-9][0-9]:[0-9][0-9]'),
  wydruk_id INTEGER REFERENCES druk3d_wydruk(id), -- NULL: obserwacja na modelu przed drukiem
  d_kod TEXT,                        -- np. D21; kolejne obserwacje tego samego objawu maja ten sam kod
  element TEXT,                      -- element czesci nazwany przez uzytkownika
  opis TEXT NOT NULL,                -- doslownie, gdy zrodlem jest uzytkownik
  zrodlo TEXT NOT NULL CHECK (zrodlo IN ('uzytkownik','zdjecie','pomiar','analiza')),
  zrodlo_ref TEXT,                   -- numery zdjec, plik pomiaru
  klasa TEXT CHECK (klasa IN ('M','P','F','K','H','W','0')),
  klasa_pewna INTEGER NOT NULL DEFAULT 0 CHECK (klasa_pewna IN (0,1)),
  diagnoza TEXT,
  decyzja TEXT CHECK (decyzja IN ('akceptacja','poprawka_modelu','test','naprawa','obserwacja')),
  test_kod TEXT,                     -- np. T8
  status TEXT NOT NULL DEFAULT 'otwarte' CHECK (status IN ('otwarte','obserwacja','test_zaplanowany','zamkniete')),
  dziennik_id INTEGER,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE druk3d_patent (
  kod TEXT PRIMARY KEY CHECK (kod GLOB 'PAT-[0-9][0-9]' OR kod GLOB 'PAT-[0-9][0-9][0-9]'), -- bez ponownego uzycia numeru
  nazwa TEXT NOT NULL,
  problem TEXT NOT NULL,             -- co rozwiazuje
  rozwiazanie TEXT NOT NULL,         -- na czym polega (biezaca wersja)
  rodzaj TEXT NOT NULL CHECK (rodzaj IN ('geometria','slicer','proces','material','montaz')),
  cele TEXT,                         -- po przecinku: drukowalnosc,montaz,wytrzymalosc,estetyka,czas,material
  status TEXT NOT NULL DEFAULT 'pomysl' CHECK (status IN ('pomysl','opracowany','przetestowany','wdrozony','standard','odrzucony','zastapiony')),
  wersja INTEGER NOT NULL DEFAULT 1 CHECK (wersja >= 1),
  parametry TEXT CHECK (parametry IS NULL OR json_valid(parametry)), -- JSON biezacej wersji, np. {"kat_st":45,"luz_mm":0.25}
  ograniczenia TEXT,                 -- kiedy nie stosowac
  sprawdzony_na TEXT,                -- material, dysza, warstwa, na ktorych dziala, np. 'PLA-05, 0.6, 0.30'
  zrodlo TEXT NOT NULL CHECK (zrodlo IN ('uzytkownik','siec','projekt')), -- screen uzytkownika, znalezisko w sieci, wyszlo w projekcie
  zrodlo_ref TEXT,                   -- link https, sciezka screena albo kod projektu/zadania (np. TACKA)
  licencja TEXT,                     -- dla zrodla z sieci
  implementacja TEXT,                -- funkcja generatora albo preset, np. 'zrodlo/gen_tacka.py::wyciecie_szwu'
  pliki TEXT,                        -- folder z plikami patentu, np. 'patenty/PAT-01/'
  bramka TEXT,                       -- reguly bramki, ktorych dotyczy, np. 'K05'
  zastapiony_przez TEXT REFERENCES druk3d_patent(kod),
  tags TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT,
  CHECK (status <> 'zastapiony' OR zastapiony_przez IS NOT NULL)
);

CREATE TABLE druk3d_patent_historia (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL CHECK (substr(ts, 1, 10) GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]' AND substr(ts, 11) GLOB ' [0-9][0-9]:[0-9][0-9]'),
  kod TEXT NOT NULL REFERENCES druk3d_patent(kod),
  wersja INTEGER NOT NULL CHECK (wersja >= 1), -- wersja, ktorej dotyczy zdarzenie
  zdarzenie TEXT NOT NULL CHECK (zdarzenie IN ('utworzenie','nowa_wersja','test','wdrozenie','uwaga','status')),
  opis TEXT NOT NULL,                -- co i dlaczego, ze znacznikiem [ZMIERZONE]/[WNIOSEK]/[NIEPEWNE]
  zrodlo TEXT NOT NULL CHECK (zrodlo IN ('uzytkownik','zdjecie','pomiar','analiza')),
  status_po TEXT CHECK (status_po IS NULL OR status_po IN ('pomysl','opracowany','przetestowany','wdrozony','standard','odrzucony','zastapiony')),
  parametry TEXT CHECK (parametry IS NULL OR json_valid(parametry)), -- migawka parametrow (przy nowej wersji: nowe wartosci)
  wynik TEXT CHECK (wynik IS NULL OR wynik IN ('dziala','czesciowo','nie_dziala','do_oceny')),
  projekt TEXT,                      -- klucz projektu jak druk3d_wydruk.projekt, np. TACKA
  kolejka_id INTEGER REFERENCES druk3d_kolejka(id),
  wydruk_id INTEGER REFERENCES druk3d_wydruk(id),
  obserwacja TEXT,                   -- kod D-xx z druk3d_obserwacja, np. D22
  dziennik_id INTEGER,               -- druk3d_dziennik.id
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  CHECK (zdarzenie NOT IN ('test','wdrozenie') OR (wynik IS NOT NULL AND (wydruk_id IS NOT NULL OR kolejka_id IS NOT NULL))),
  CHECK (zdarzenie IN ('test','wdrozenie') OR wynik IS NULL),
  CHECK (zdarzenie <> 'status' OR status_po IS NOT NULL)
);

CREATE TABLE druk3d_wydruk (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  klucz TEXT NOT NULL UNIQUE,        -- 'RRRR-MM-DD_KOD'
  kod TEXT NOT NULL,                 -- np. ORG01, T1
  nazwa TEXT NOT NULL,               -- [sync] nazwa zadania; recznie: opis
  projekt TEXT,                      -- klucz grupowania kosztu (jak druk3d_kolejka.projekt)
  kolejka_id INTEGER REFERENCES druk3d_kolejka(id),
  typ TEXT CHECK (typ IN ('wlasny','gotowy','test')),
  drukarka TEXT NOT NULL,            -- nazwa jak w druk3d_konfig, pole amortyzacja.drukarka
  data TEXT NOT NULL,                -- data startu RRRR-MM-DD
  start TEXT, koniec TEXT,           -- [sync] 'RRRR-MM-DD GG:MM'
  status TEXT NOT NULL CHECK (status IN ('zaplanowany','w_druku','ukonczony','przerwany','nieudany')),
  -- czasy i masa
  czas_slicer_min REAL,
  czas_min REAL,                     -- czas rzeczywisty z najlepszego zrodla
  czas_zrodlo TEXT,                  -- 'ha','ekran','handy','chmura'
  gramy REAL,                        -- zuzycie przyjete do magazynu
  gramy_zrodlo TEXT,                 -- 'ekran','handy','slicer','szacunek'
  gramy_slicer REAL,
  -- koszty (migawka z dnia wydruku)
  kwh REAL,                          -- [sync] z HA
  koszt_pradu REAL,                  -- [sync] z HA albo kWh x stawka
  koszt_pradu_zrodlo TEXT,           -- 'ha','stawka'
  koszt_materialu REAL,              -- suma ruchow wydruku x zl_kg pozycji w dniu wydruku
  koszt_czesci REAL,
  -- ustawienia
  preset_proces TEXT,
  dysza TEXT, hotend_typ TEXT,       -- np. '0.6', 'Standard'
  plyta TEXT,                        -- [sync]
  material_opis TEXT,                -- czytelny opis materialu; pozycje i gramy sa w druk3d_filament_ruch
  plik TEXT,                         -- sciezka pliku albo folderu wydruku
  zrodlo_modelu TEXT, licencja TEXT,
  -- jakosc
  jakosc_ocena TEXT NOT NULL DEFAULT 'do_oceny' CHECK (jakosc_ocena IN ('do_oceny','bez_uwag','drobne','wady','nieudany','nie_dotyczy')),
  jakosc_opis TEXT,
  uwagi TEXT,
  dziennik_id INTEGER,
  -- kolumny wylacznie opcjonalnej synchronizacji historii drukarki; recznie ich nie zmieniamy
  bambu_task_id TEXT UNIQUE,
  drukarka_serial TEXT,
  status_zrodla TEXT,                -- status z chmury albo HA, bez mapowania
  czas_s INTEGER,
  waga_g REAL, dlugosc_mm REAL,
  filamenty TEXT CHECK (filamenty IS NULL OR json_valid(filamenty)), -- JSON: slot, typ, kolor, g
  zrodlo TEXT,                       -- 'bambu_cloud','ha','recznie','import'
  zsynchronizowano TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT
);

CREATE TABLE druk3d_zapas_grupa (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  material TEXT NOT NULL,            -- = druk3d_filament.typ
  kolor_grupa TEXT NOT NULL,         -- = druk3d_filament.kolor_grupa; '*' = dowolny kolor
  linie_wymienne TEXT NOT NULL,      -- klasy linii po przecinku, np. 'zwykly,mat'; '*' = dowolna
  min_g REAL NOT NULL,
  aktywna INTEGER NOT NULL DEFAULT 1 CHECK (aktywna IN (0,1)),
  uwagi TEXT,
  updated_at TEXT,
  UNIQUE (material, kolor_grupa)
);

CREATE INDEX druk3d_dziennik_ts ON druk3d_dziennik(ts);

CREATE INDEX druk3d_filament_ruch_kod ON druk3d_filament_ruch(kod, ts);

CREATE INDEX druk3d_filament_ruch_wydruk ON druk3d_filament_ruch(wydruk_id);

CREATE INDEX druk3d_kalibracja_kontekst ON druk3d_kalibracja(filament_kod, dysza, parametr);

CREATE INDEX druk3d_kolejka_potrzeba_kolejka ON druk3d_kolejka_potrzeba(kolejka_id);

CREATE INDEX druk3d_kolejka_status ON druk3d_kolejka(status);

CREATE INDEX druk3d_obserwacja_dkod ON druk3d_obserwacja(d_kod);

CREATE INDEX druk3d_patent_historia_kod ON druk3d_patent_historia(kod, ts);

CREATE UNIQUE INDEX druk3d_patent_historia_wersja ON druk3d_patent_historia(kod, wersja) WHERE zdarzenie IN ('utworzenie','nowa_wersja');

CREATE INDEX druk3d_patent_historia_wydruk ON druk3d_patent_historia(wydruk_id);

CREATE INDEX druk3d_wydruk_data ON druk3d_wydruk(data);

CREATE INDEX druk3d_wydruk_projekt ON druk3d_wydruk(projekt);

CREATE VIEW v_druk3d_amortyzacja AS
SELECT k.drukarka, k.od, k.stawka_zl_h, k.cena_pln,
       round(SUM(COALESCE(w.czas_min, 0)) / 60.0, 1) AS godzin,
       SUM(CASE WHEN w.id IS NOT NULL AND w.czas_min IS NULL THEN 1 ELSE 0 END) AS wydrukow_bez_czasu,
       round(SUM(COALESCE(w.czas_min, 0)) / 60.0 * k.stawka_zl_h, 2) AS zamortyzowano_pln,
       round(100.0 * SUM(COALESCE(w.czas_min, 0)) / 60.0 * k.stawka_zl_h / k.cena_pln, 1) AS procent
FROM (SELECT json_extract(wartosc, '$.amortyzacja.drukarka') AS drukarka,
             json_extract(wartosc, '$.amortyzacja.od') AS od,
             json_extract(wartosc, '$.amortyzacja.stawka_zl_h') AS stawka_zl_h,
             json_extract(wartosc, '$.amortyzacja.cena_drukarki_pln') AS cena_pln
      FROM druk3d_konfig WHERE klucz = 'druk3d') k
LEFT JOIN druk3d_wydruk w ON w.drukarka = k.drukarka AND w.data >= k.od;

CREATE VIEW v_druk3d_kalibracja_aktualna AS
SELECT c.*
FROM druk3d_kalibracja c
WHERE c.id = (SELECT c2.id FROM druk3d_kalibracja c2
              WHERE c2.drukarka = c.drukarka AND c2.parametr = c.parametr
                AND COALESCE(c2.filament_kod, '') = COALESCE(c.filament_kod, '')
                AND COALESCE(c2.dysza, '') = COALESCE(c.dysza, '')
                AND COALESCE(c2.hotend_typ, '') = COALESCE(c.hotend_typ, '')
              ORDER BY c2.data DESC, c2.id DESC LIMIT 1);

CREATE VIEW v_druk3d_koszt_projektu AS
SELECT COALESCE(w.projekt, w.kod) AS projekt,
       COUNT(*) AS wydrukow,
       SUM(CASE WHEN w.status <> 'ukonczony' THEN 1 ELSE 0 END) AS nieukonczonych,
       round(SUM(COALESCE(w.czas_min, 0)) / 60.0, 1) AS godzin,
       round(SUM(COALESCE(w.gramy, 0)), 1) AS gramy,
       round(SUM(COALESCE(w.koszt_materialu, 0)), 2) AS koszt_materialu,
       round(SUM(COALESCE(w.koszt_pradu, 0)), 2) AS koszt_pradu,
       round(SUM(COALESCE(w.koszt_czesci, 0)), 2) AS koszt_czesci,
       round(SUM(COALESCE(w.koszt_materialu, 0) + COALESCE(w.koszt_pradu, 0) + COALESCE(w.koszt_czesci, 0)), 2) AS koszt,
       round(SUM(COALESCE(w.koszt_materialu, 0) + COALESCE(w.koszt_pradu, 0) + COALESCE(w.koszt_czesci, 0))
             + SUM(CASE WHEN w.drukarka = (SELECT json_extract(wartosc, '$.amortyzacja.drukarka') FROM druk3d_konfig WHERE klucz = 'druk3d')
                         AND w.data >= (SELECT json_extract(wartosc, '$.amortyzacja.od') FROM druk3d_konfig WHERE klucz = 'druk3d')
                        THEN COALESCE(w.czas_min, 0) ELSE 0 END) / 60.0
               * (SELECT json_extract(wartosc, '$.amortyzacja.stawka_zl_h') FROM druk3d_konfig WHERE klucz = 'druk3d'), 2) AS koszt_z_amortyzacja,
       SUM(CASE WHEN w.status = 'ukonczony' AND w.koszt_materialu IS NULL THEN 1 ELSE 0 END) AS bez_kosztu_materialu
FROM druk3d_wydruk w
GROUP BY COALESCE(w.projekt, w.kod);

CREATE VIEW v_druk3d_obserwacje_otwarte AS
SELECT o.*, w.kod AS wydruk_kod
FROM druk3d_obserwacja o
LEFT JOIN druk3d_wydruk w ON w.id = o.wydruk_id
WHERE o.status <> 'zamkniete'
  AND (o.d_kod IS NULL OR o.id = (SELECT MAX(o2.id) FROM druk3d_obserwacja o2 WHERE o2.d_kod = o.d_kod));

CREATE VIEW v_druk3d_patent_uzycia AS
SELECT h.id, h.ts, h.kod, p.nazwa, h.wersja, h.zdarzenie, h.wynik, h.projekt,
       h.wydruk_id, w.kod AS wydruk_kod, w.nazwa AS wydruk_nazwa, w.data AS wydruk_data,
       h.kolejka_id, q.kod AS zadanie_kod, h.obserwacja, h.opis
FROM druk3d_patent_historia h
JOIN druk3d_patent p ON p.kod = h.kod
LEFT JOIN druk3d_wydruk w ON w.id = h.wydruk_id
LEFT JOIN druk3d_kolejka q ON q.id = h.kolejka_id
WHERE h.zdarzenie IN ('test','wdrozenie');

CREATE VIEW v_druk3d_patenty AS
SELECT p.kod, p.nazwa, p.rodzaj, p.cele, p.status, p.wersja,
       (SELECT MAX(h.ts) FROM druk3d_patent_historia h
         WHERE h.kod = p.kod AND h.wersja = p.wersja AND h.zdarzenie IN ('utworzenie','nowa_wersja')) AS wersja_od,
       p.problem, p.rozwiazanie, p.parametry, p.ograniczenia, p.sprawdzony_na,
       p.implementacja, p.pliki, p.bramka, p.zrodlo, p.zrodlo_ref, p.zastapiony_przez, p.tags,
       (SELECT COUNT(*) FROM druk3d_patent_historia h WHERE h.kod = p.kod AND h.zdarzenie IN ('test','wdrozenie')) AS zastosowan,
       (SELECT COUNT(*) FROM druk3d_patent_historia h WHERE h.kod = p.kod AND h.zdarzenie IN ('test','wdrozenie') AND h.wynik = 'dziala') AS dziala,
       (SELECT COUNT(*) FROM druk3d_patent_historia h WHERE h.kod = p.kod AND h.zdarzenie IN ('test','wdrozenie') AND h.wynik IN ('czesciowo','nie_dziala')) AS problemy,
       (SELECT COUNT(*) FROM druk3d_patent_historia h WHERE h.kod = p.kod AND h.zdarzenie IN ('test','wdrozenie') AND h.wynik = 'dziala' AND h.wersja = p.wersja) AS dziala_w_biezacej,
       (SELECT h.ts || ' ' || h.zdarzenie FROM druk3d_patent_historia h WHERE h.kod = p.kod ORDER BY h.ts DESC, h.id DESC LIMIT 1) AS ostatnie_zdarzenie,
       p.updated_at
FROM druk3d_patent p;

CREATE VIEW v_druk3d_stan AS
WITH kotwica AS (
  SELECT r.kod, r.id, r.ts, r.stan_g, r.pewnosc
  FROM druk3d_filament_ruch r
  WHERE r.rodzaj = 'wazenie'
    AND r.id = (SELECT r2.id FROM druk3d_filament_ruch r2
                WHERE r2.kod = r.kod AND r2.rodzaj = 'wazenie'
                ORDER BY r2.ts DESC, r2.id DESC LIMIT 1)
), po AS (
  SELECT r.kod, SUM(COALESCE(r.delta_g, 0)) AS delta_g,
         MAX(CASE WHEN r.pewnosc <> 'dokladne' THEN 1 ELSE 0 END) AS niepewne
  FROM druk3d_filament_ruch r JOIN kotwica k ON k.kod = r.kod
  WHERE r.rodzaj <> 'wazenie' AND (r.ts > k.ts OR (r.ts = k.ts AND r.id > k.id))
  GROUP BY r.kod
), rez AS (
  SELECT p.filament_kod AS kod, SUM(p.ilosc) AS g
  FROM druk3d_kolejka_potrzeba p JOIN druk3d_kolejka q ON q.id = p.kolejka_id
  WHERE p.filament_kod IS NOT NULL AND q.status IN ('w_kolejce','w_druku')
  GROUP BY p.filament_kod
)
SELECT f.kod, f.typ, f.marka, f.linia, f.linia_klasa, f.kolor, f.kolor_grupa, f.zl_kg, f.rola, f.ulubiony, f.gdzie,
       CASE WHEN k.kod IS NULL THEN NULL ELSE round(k.stan_g + COALESCE(po.delta_g, 0), 1) END AS stan_g,
       CASE WHEN k.kod IS NULL THEN 'brak'
            WHEN k.pewnosc <> 'dokladne' OR COALESCE(po.niepewne, 0) = 1 THEN 'przyblizone'
            ELSE 'dokladne' END AS pewnosc,
       COALESCE(rez.g, 0) AS rezerwacja_g,
       CASE WHEN k.kod IS NULL THEN NULL ELSE round(k.stan_g + COALESCE(po.delta_g, 0) - COALESCE(rez.g, 0), 1) END AS wolne_g,
       k.ts AS wazenie_ts
FROM druk3d_filament f
LEFT JOIN kotwica k ON k.kod = f.kod
LEFT JOIN po ON po.kod = f.kod
LEFT JOIN rez ON rez.kod = f.kod;

CREATE VIEW v_druk3d_zapas AS
SELECT g.id AS grupa_id, g.material, g.kolor_grupa, g.linie_wymienne, g.min_g,
       COUNT(s.kod) AS pozycji,
       group_concat(s.kod, ', ') AS pozycje,
       COALESCE(SUM(s.stan_g), 0) AS stan_g,
       COALESCE(SUM(s.wolne_g), 0) AS wolne_g,
       COALESCE(MAX(CASE WHEN s.pewnosc <> 'dokladne' THEN 1 ELSE 0 END), 0) AS niepewne,
       CASE WHEN COALESCE(SUM(s.wolne_g), 0) < g.min_g THEN 1 ELSE 0 END AS ponizej_progu
FROM druk3d_zapas_grupa g
LEFT JOIN v_druk3d_stan s
  ON s.typ = g.material
 AND (g.kolor_grupa = '*' OR s.kolor_grupa = g.kolor_grupa)
 AND (g.linie_wymienne = '*' OR instr(',' || g.linie_wymienne || ',', ',' || s.linia_klasa || ',') > 0)
WHERE g.aktywna = 1
GROUP BY g.id;

CREATE VIEW v_druk3d_braki AS
SELECT 'kolejka_filament' AS rodzaj, q.kod AS zadanie, p.filament_kod AS obiekt,
       p.ilosc AS potrzeba, s.wolne_g + CASE WHEN q.status = 'w_kolejce' THEN p.ilosc ELSE 0 END AS dostepne,
       s.pewnosc AS pewnosc, q.termin AS termin
FROM druk3d_kolejka_potrzeba p
JOIN druk3d_kolejka q ON q.id = p.kolejka_id
JOIN v_druk3d_stan s ON s.kod = p.filament_kod
WHERE q.status IN ('gotowe_do_druku','w_kolejce')
  AND (s.wolne_g IS NULL
       OR (q.status = 'gotowe_do_druku' AND s.wolne_g < p.ilosc)
       OR (q.status = 'w_kolejce' AND s.wolne_g < 0))
UNION ALL
SELECT 'kolejka_czesc', q.kod, c.nazwa || COALESCE(' ' || c.wymiar, ''),
       p.ilosc, c.stan, CASE WHEN c.stan IS NULL THEN 'brak' WHEN c.jednostka = 'proc' THEN 'przyblizone' ELSE 'dokladne' END, q.termin
FROM druk3d_kolejka_potrzeba p
JOIN druk3d_kolejka q ON q.id = p.kolejka_id
JOIN druk3d_czesc c ON c.id = p.czesc_id
WHERE q.status IN ('gotowe_do_druku','w_kolejce')
  AND (c.stan IS NULL OR c.stan < (SELECT SUM(p2.ilosc) FROM druk3d_kolejka_potrzeba p2 JOIN druk3d_kolejka q2 ON q2.id = p2.kolejka_id
                                   WHERE p2.czesc_id = c.id AND q2.status IN ('gotowe_do_druku','w_kolejce','w_druku')))
UNION ALL
SELECT 'grupa', NULL, z.material || ' ' || z.kolor_grupa, z.min_g, z.wolne_g,
       CASE WHEN z.niepewne = 1 THEN 'przyblizone' ELSE 'dokladne' END, NULL
FROM v_druk3d_zapas z WHERE z.ponizej_progu = 1
UNION ALL
SELECT 'czesc', NULL, c.nazwa || COALESCE(' ' || c.wymiar, ''),
       COALESCE(c.min, CASE WHEN c.jednostka = 'proc' THEN (SELECT json_extract(wartosc, '$.drobnica.min_proc') FROM druk3d_konfig WHERE klucz = 'druk3d') END),
       c.stan, CASE WHEN c.jednostka = 'proc' THEN 'przyblizone' ELSE 'dokladne' END, c.przeglad_termin
FROM druk3d_czesc c
WHERE c.status IN ('zapas','w_uzyciu','zamontowany') AND c.stan IS NOT NULL
  AND c.stan < COALESCE(c.min, CASE WHEN c.jednostka = 'proc' THEN (SELECT json_extract(wartosc, '$.drobnica.min_proc') FROM druk3d_konfig WHERE klucz = 'druk3d') END);

CREATE TRIGGER druk3d_dziennik_ad AFTER DELETE ON druk3d_dziennik BEGIN INSERT INTO druk3d_dziennik_fts(druk3d_dziennik_fts, rowid, tresc, tags, krok) VALUES ('delete', old.id, old.tresc, old.tags, old.krok); END;

CREATE TRIGGER druk3d_dziennik_ai AFTER INSERT ON druk3d_dziennik BEGIN INSERT INTO druk3d_dziennik_fts(rowid, tresc, tags, krok) VALUES (new.id, new.tresc, new.tags, new.krok); END;

CREATE TRIGGER druk3d_dziennik_au AFTER UPDATE ON druk3d_dziennik BEGIN INSERT INTO druk3d_dziennik_fts(druk3d_dziennik_fts, rowid, tresc, tags, krok) VALUES ('delete', old.id, old.tresc, old.tags, old.krok); INSERT INTO druk3d_dziennik_fts(rowid, tresc, tags, krok) VALUES (new.id, new.tresc, new.tags, new.krok); END;

CREATE TRIGGER druk3d_patent_historia_karta
AFTER INSERT ON druk3d_patent_historia
BEGIN
  UPDATE druk3d_patent
     SET wersja = CASE WHEN NEW.zdarzenie = 'nowa_wersja' THEN NEW.wersja ELSE wersja END,
         parametry = CASE WHEN NEW.zdarzenie = 'nowa_wersja' AND NEW.parametry IS NOT NULL THEN NEW.parametry ELSE parametry END,
         status = COALESCE(NEW.status_po, status),
         updated_at = datetime('now')
   WHERE kod = NEW.kod;
END;

CREATE TRIGGER druk3d_patent_historia_wersja_kontrola
BEFORE INSERT ON druk3d_patent_historia
BEGIN
  SELECT RAISE(ABORT, 'patent nie istnieje')
   WHERE NOT EXISTS (SELECT 1 FROM druk3d_patent WHERE kod = NEW.kod);
  SELECT RAISE(ABORT, 'nowa_wersja musi byc kolejna')
   WHERE NEW.zdarzenie = 'nowa_wersja'
     AND NEW.wersja <> (SELECT wersja FROM druk3d_patent WHERE kod = NEW.kod) + 1;
  SELECT RAISE(ABORT, 'wersja wyzsza niz biezaca')
   WHERE NEW.zdarzenie <> 'nowa_wersja'
     AND NEW.wersja > (SELECT wersja FROM druk3d_patent WHERE kod = NEW.kod);
END;

INSERT INTO druk3d_konfig (klucz, wartosc, wersja, opis) VALUES ('druk3d',
'{"amortyzacja":{"drukarka":"X2D","od":"2026-01-01","cena_drukarki_pln":3000,"stawka_zl_h":0.6},"drobnica":{"szt_na_100_proc":100,"krok_proc":5,"min_proc":20},"szacunek_masy_mnoznik":1.15,"weryfikator":{"min_h":4,"min_g":150}}',
1, 'PRZYKLAD: podmien drukarke, date, cene i stawke na wlasne');
