# druk-3d

Plugin do prowadzenia druku 3D z Claude: od pomysłu na część, przez kontrolę drukowalności i start druku, po ocenę wydruku, kalibracje i stan magazynu.

| składnik | kiedy |
|---|---|
| skill `baza-druku` | pierwsza konfiguracja, dostęp do bazy, zasady wspólne |
| skill `projektowanie-wydruku` | każda nowa albo zmieniana geometria; zawiera bramkę drukowalności (`scripts/kontrola_druku.py`, progi w `progi.json`) |
| skill `przygotowanie-wydruku` | każdy start druku, także gotowego modelu z sieci |
| skill `ocena-wydruku` | zdjęcia i wynik wydruku, ocena kuponu |
| skill `kalibracja-druku` | nowy filament, zmiana dyszy, test po wadzie, pasowania |
| skill `magazyn-druku` | stan filamentów i części, kolejka, zużycie, koszt |
| skill `patenty` | katalog sprawdzonych rozwiązań do ponownego użycia |
| agent `druk3d-weryfikator` | niezależna kontrola modelu i startu; tylko w sesji z subagentami |

Skille działają bez agenta.

## Instalacja (Claude Code)

```
/plugin install druk-3d --marketplace mirdion-cmd/claude-skills
```

Starsza wersja: `/plugin marketplace add mirdion-cmd/claude-skills`, potem `/plugin install druk-3d@claude-skills`.

## Wymagania

| co | do czego | konieczne |
|---|---|---|
| Konto Cloudflare z bazą D1 (`druk3d`) i konektor Cloudflare w Claude | magazyn, kolejka, wydruki, kalibracje, patenty | tak, poza samą bramką |
| Python 3 z `trimesh shapely numpy scipy pillow manifold3d rtree mapbox_earcut networkx lxml` | bramka drukowalności | do projektowania |
| Drukarka Bambu Lab i Bambu Studio | presety, kalibracje, nazwy menu | skille były pisane dla X2D z dwiema dyszami i AMS 2 Pro |
| Dostęp Claude do folderu projektu na komputerze | presety, pliki STL i 3MF, `PULPIT.md` | zalecane |
| Home Assistant z konektorem | czas i koszt prądu wydruku | nie |
| FreeCAD przez MCP, OpenSCAD | podgląd i modele parametryczne | nie |

## Pierwsze uruchomienie

1. Zainstaluj plugin i włącz konektor Cloudflare.
2. Napisz: „skonfiguruj bazę druku”. Skill `baza-druku` założy bazę ze `skills/baza-druku/references/schema.sql` po twojej akceptacji.
3. Podmień przykładowe wartości w `druk3d_konfig` (drukarka, cena, stawka).
4. Dodaj filamenty: „mam szpulę PLA czarny, waży 640 g netto”.

## Sama bramka, bez bazy i bez Claude

```
python skills/projektowanie-wydruku/scripts/kontrola_druku.py czesc.stl --warstwa 0.2 --dysza 0.4 --pole 256x256x256
```

Test bramki: `generuj_przypadki.py --korzen modele`, potem `test_regresji.py --korzen modele`.

## Inna drukarka

Podmień `amortyzacja.drukarka` w `druk3d_konfig`, pole druku w wywołaniu bramki (`--pole`) i sekcję „Pułapki Bambu Studio na X2D” w `kalibracja-druku`. Baza i bramka nie zależą od modelu drukarki.
