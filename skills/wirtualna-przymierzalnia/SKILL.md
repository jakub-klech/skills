---
name: "wirtualna-przymierzalnia"
description: "Wirtualna przymiarka ubrań (VTON przez fal.ai) na zdjęciu osoby z linku do produktu lub zdjęcia ubrania: dobór modelu, przygotowanie zdjęć, parametry, ocena wyniku."
metadata:
  version: 1.0.0
---

# Wirtualna przymierzalnia (VTON, fal.ai)

Użyj, gdy użytkownik poda link do produktu albo zdjęcie ubrania i chce zobaczyć, jak rzecz wygląda na nim albo na innej osobie. Narzędzia: konektor Fal.ai (upload_file, run_model / submit_job, wait_for_jobs, show_media). Generowanie jest płatne: ceny obu modeli sprawdź narzędziem `get_pricing` albo `estimate_cost` przed pierwszym użyciem w sesji i podaj je w odpowiedzi. Przed serią więcej niż 5 obrazów (oba modele łącznie) podaj szacunek kosztu i poczekaj na zgodę.

## Zdjęcie bazowe (model_image)
- Zdjęcie osoby dorosłej, która się na to zgodziła, jedno stałe na osobę: tło usunięte, poprawiony balans bieli, od frontu, ręce wzdłuż ciała. Trzymaj je w bibliotece fal i używaj jako domyślnej bazy. Zdjęcie trafia na serwery fal.ai: powiedz o tym przed pierwszym uploadem.
- Nowe zdjęcia bazowe: prosto od frontu, neutralne światło, ręce wzdłuż ciała (skrzyżowane utrudniają testy góry), bez telefonu przy twarzy. Selfie w lustrze deformuje twarz i dłoń.
- Zdjęcia z telefonu bywają obrócone flagą EXIF, a fal czyta surowe piksele: przed uploadem wyprostuj (PIL `ImageOps.exif_transpose`) i wgraj wyprostowaną wersję.

## Zdjęcie ubrania (garment_image)
- Linki do stron sklepów (H&M, Reserved, Zalando) nie są przyjmowane. Wyciągnij bezpośredni URL obrazu produktu (og:image albo galeria), w razie potrzeby przeglądarką.
- Zawsze obejrzyj pobrane zdjęcie (Read) przed VTON. og:image i nazwy plików bywają mylące (plik „biala” przy bordowym produkcie), więc nie ufaj nazwie co do wariantu koloru.
- Dla Google VTON potrzebny packshot samej rzeczy (flat-lay), nie zdjęcie modela w całym stroju.

## Wybór modelu
| Cel | Model | Uwagi |
|---|---|---|
| Kolor i wzór pojedynczej rzeczy | `google/virtual-try-on` | Najwierniejszy kolor i tkanina. Brak parametru kategorii: bierze cały strój ze zdjęcia produktu (packshot spodni z modelem w białym T-shircie nadpisał też górę i buty). Zmienia proporcje sylwetki (skrócił nogi), więc nie do oceny proporcji |
| Krój, proporcje, komplet góra+dół | `fal-ai/fashn/tryon/v1.6` | `category` = `tops` / `bottoms`, `mode` = `quality`; trzyma resztę stroju i budowę ciała. Spłaszcza przygaszone kolory i drobne wzory (bordowy mikrowzór wyszedł szaro-beżowy), bywa mora na tkaninie, raz dał krótki rękaw zamiast długiego |

Domyślnie: Google do koloru, FASHN do kroju i kompletów. Przy wątpliwości puść oba i porównaj. Komplet: FASHN w dwóch krokach (góra, potem dół na wyniku), finalna ocena koloru pojedynczej części w Google.

## Parametry FASHN
- Dół albo teksturowana/skomplikowana baza (cargo, naszywki): `segmentation_free=false`. Przy domyślnym `true` FASHN nie wydziela obszaru i zostawia oryginalne spodnie.

## Ocena wyniku
- VTON pokazuje kolor, krój i styl, nie dopasowanie rozmiaru. Rozmiar oceniaj z wymiarów osoby i z tabeli rozmiarów marki.
- Kolor w cieniu albo w ciepłym świetle wychodzi ciemniejszy niż packshot. Kolor zawsze weryfikuj ze zdjęciem produktu, a jeśli osoba zna swoją paletę kolorów, także z nią.
- Werdykt jak przy ocenie zakupu: TAK / NIE / MOŻE + uzasadnienie, a gdy użytkownik prowadzi listę swoich ubrań, także sprawdzenie, czy podobnej rzeczy już nie ma.
- Pokaż obrazy (show_media), napisz, który model co pokazał i czemu ufać.
