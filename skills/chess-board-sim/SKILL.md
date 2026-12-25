---
name: "chess-board-sim"
description: "Buduj interaktywną szachownicę krok po kroku (artefakt HTML) dla wariantu, debiutu, pułapki albo fragmentu partii. Użyj, gdy trzeba pokazać sekwencję ruchów i kolejność bić, a nie statyczny diagram."
metadata:
  version: 1.0.0
---

# Interaktywna symulacja szachowa

Cel: pokazać linię szachową ruch po ruchu, tak żeby widać było KOLEJNOŚĆ BIĆ. Artefakt HTML, zero zależności zewnętrznych poza fontami Google. Działa dla pułapek debiutowych, taktyk, fragmentów partii.

## Decyzje, których się trzymać

1. **Bez silnika szachowego.** Nie parsuj SAN, nie generuj ruchów. Każdy półruch koduj jawnie jako `{from, to}` w notacji pól (np. `g5`->`f7`). Applier to jedna linijka: `b[to]=b[from]; b[from]=null`.
2. **Przelicz planszę od zera przy każdym renderze** (od pozycji startowej do bieżącego indeksu). Deterministyczne, cofanie za darmo, brak bugów undo. Przy okazji zbieraj tacki zbitych bierek.
3. **Białe na dole** (a1 lewy-dół), konwencja uniwersalna. `row = 8 - rank`, `col = file`. Rank 8 = row 0 (góra, czarne), rank 1 = row 7 (dół, białe).
4. **Figury WYŁĄCZNIE jako inline SVG (zestaw PIECES poniżej). NIGDY glify Unicode (U+2654..265F), w żadnym wariancie, ani na planszy, ani w tackach.** Na iOS i Androidzie te znaki renderują się z fontu emoji, który ignoruje CSS `color` i `text-stroke`, więc obie strony wychodzą czarne (♟ ma wręcz domyślną prezentację emoji). Na desktopie wygląda dobrze, więc błąd nie wychodzi przy pisaniu. To był realny błąd, widoczny dopiero na telefonie. Kolor strony daje tylko `fill`/`stroke` przez klasę `.pc.w` / `.pc.b`.

## Zestaw figur (viewBox 0 0 45 45, format "bryła|linie detalu")

Wklej bez zmian. Figury narysowane od zera na potrzeby tego repo (licencja MIT), sprawdzone wizualnie na obu kolorach pól.

```js
const PIECES={
P:'<path d="M18 21H27L30.5 34H14.5Z"/><circle cx="22.5" cy="15" r="6.5"/><rect x="11" y="34" width="23" height="6" rx="2"/>|<path d="M17.5 21H27.5"/>',
R:'<path d="M15 17H30L32 34H13Z"/><path d="M11 6H16.5V10H20V6H25V10H28.5V6H34V17H11Z"/><rect x="9" y="34" width="27" height="6" rx="2"/>|<path d="M15 21H30M13.6 30H31.4"/>',
B:'<path d="M18 26H27L30 34H15Z"/><path d="M22.5 8C29 13 31 18 28.5 26H16.5C14 18 16 13 22.5 8Z"/><circle cx="22.5" cy="6.5" r="2.5"/><rect x="10" y="34" width="25" height="6" rx="2"/>|<path d="M22.5 14V22M18.5 18H26.5M16.5 26H28.5"/>',
N:'<path d="M14 34C14 27 21 25 21 20L13 23L9 18L17 9L18 4L23 8C31 10 34 20 32 34Z"/><rect x="10" y="34" width="25" height="6" rx="2"/>|<path d="M26 13C29 18 29.5 24 28.5 30"/><circle cx="18.5" cy="13.5" r="1.4"/>',
Q:'<path d="M13 34L7 13L15.5 21L22.5 9L29.5 21L38 13L32 34Z"/><circle cx="7" cy="11" r="2.5"/><circle cx="22.5" cy="7" r="2.8"/><circle cx="38" cy="11" r="2.5"/><rect x="9" y="34" width="27" height="6" rx="2"/>|<path d="M12.5 29.5H32.5"/><circle cx="22.5" cy="24" r="1.7"/>',
K:'<path d="M20.7 2H24.3V5H27.5V8.6H24.3V13H20.7V8.6H17.5V5H20.7Z"/><path d="M14 34L9 17Q15 11 22.5 13Q30 11 36 17L31 34Z"/><rect x="9" y="34" width="27" height="6" rx="2"/>|<path d="M13 29.5H32M22.5 17V25.5"/>'
};
const NAMES={K:"król",Q:"hetman",R:"wieża",B:"goniec",N:"skoczek",P:"pion"};
function svgPiece(p){const [bd,ln]=PIECES[p.t].split("|");
 return '<svg class="pc '+p.s+'" viewBox="0 0 45 45" role="img" aria-label="'+(p.s==="w"?"biały ":"czarny ")+NAMES[p.t]+'"><g class="bd">'+bd+'</g><g class="ln">'+ln+'</g></svg>';}
```

```css
svg.pc{display:block;width:88%;height:88%;position:relative;z-index:2;filter:drop-shadow(0 1px 1px rgba(0,0,0,.3));overflow:visible}
.pc.w .bd{fill:#f6f1e6;stroke:#23262c;stroke-width:1.4;stroke-linejoin:round}
.pc.w .ln{fill:none;stroke:#23262c;stroke-width:1.2;stroke-linecap:round}
.pc.b .bd{fill:#23262c;stroke:#0e1013;stroke-width:1.4;stroke-linejoin:round}
.pc.b .ln{fill:none;stroke:#e9e0cd;stroke-width:1.2;stroke-linecap:round}
.pc.w .ln circle{fill:#23262c;stroke:none} .pc.b .ln circle{fill:#e9e0cd;stroke:none}
.tray .row svg.pc{width:28px;height:28px}
```

Animacja bicia: tylko `transform` (np. scale 1.4 -> 1), nie `color` (SVG go nie używa). Pola `.sq` potrzebują `min-width:0;min-height:0`, żeby SVG 88% nie rozpychało gridu.

## Model danych

```js
const LINES = {
  slug: {
    label:"Nazwa zakładki", hint:"krótki podtytuł",
    intro:"Zdanie wstępu, pokazywane w pozycji startowej.",
    fix:"<b>Reguła:</b> zielona ramka na końcu linii.",
    plies:[
      {san:"e4", from:"e2", to:"e4", side:"w"},
      {san:"Qe7", from:"d8", to:"e7", side:"b", tag:"blunder", note:"Czemu to błąd."},
      {san:"Bxf7+", from:"c4", to:"f7", side:"w", tag:"demo", check:"e8", note:"..."}
    ]
  }
};
```

Pola półruchu: `san` (etykieta), `from`/`to` (pola), `side` (`w`/`b`), opcjonalnie `tag` (`blunder`|`good`|`key`|`demo`), `note` (polski, 2. osoba, zero em dash), `check` (pole króla pod szachem, rysuje czerwony pierścień). Ruchy specjalne mają jawne pola, bo applier przesuwa jedną bierkę: roszada `also:{from:"h1",to:"f1"}` (ruch wieży; `from`/`to` to ruch króla), bicie w przelocie `ep:"d5"` (pole zbijanego piona), promocja `promo:"Q"`. Weryfikator i `buildState` obsługują te pola identycznie.

## Weryfikator (ZAWSZE przed publikacją)

Literacki błąd w `from`/`to` psuje całą planszę. Odpal krótki skrypt node z TYMI SAMYMI tablicami `plies`, który dla każdego półruchu sprawdza: czy na `from` stoi bierka strony `side`; czy obecność `x` w `san` zgadza się z zajętością pola `to`; i wypisuje tacki zbitych. Porównaj tacki z ręczną analizą. Dopiero gdy zero błędów, wklej identyczne tablice do HTML.

```js
const FILES="abcdefgh"; const idx=s=>(8-(+s[1]))*8+FILES.indexOf(s[0]);
function startBoard(){const b=Array(64).fill(null);const B=["R","N","B","Q","K","B","N","R"];for(let c=0;c<8;c++){b[c]={s:"b",t:B[c]};b[8+c]={s:"b",t:"P"};b[48+c]={s:"w",t:"P"};b[56+c]={s:"w",t:B[c]};}return b;}
function check(plies){const b=startBoard(),tray={w:[],b:[]};for(const p of plies){const f=idx(p.from),t=idx(p.to),m=b[f],cap=b[t];if(!m)console.log("BLAD brak bierki",p.san);else if(m.s!==p.side)console.log("BLAD zla strona",p.san);const epc=p.ep?b[idx(p.ep)]:null;if(p.ep&&!epc)console.log("BLAD ep bez piona",p.san);if(p.san.includes("x")&&!cap&&!epc)console.log("BLAD x bez bicia",p.san);if(!p.san.includes("x")&&cap)console.log("BLAD bicie bez x",p.san);if(cap)tray[p.side].push(cap.s+cap.t);if(epc){tray[p.side].push(epc.s+epc.t);b[idx(p.ep)]=null;}b[t]=(p.promo&&m)?{s:m.s,t:p.promo}:m;b[f]=null;if(p.also){const a=idx(p.also.from),z=idx(p.also.to);if(!b[a])console.log("BLAD also brak bierki",p.san);b[z]=b[a];b[a]=null;}}console.log(tray);}
```

Drugi test przed publikacją: `grep` gotowego HTML pod kątem znaków U+2654..265F. Wynik musi być 0.

## Funkcje, które robią symulację użyteczną

- **Tacki zbitych bierek** po obu stronach z sumą punktów (P1 N3 B3 R5 Q9). To one czynią kolejność bić jawną. Najważniejszy element. Rysowane tym samym `svgPiece`.
- **Stepper**: Dalej/Cofnij, strzałki lewo/prawo, reset. Lista ruchów (scoresheet) klikalna, skacze do pozycji, podświetla bieżący.
- **Panel notatki** z plakietką taga (błąd/dobrze/klucz/pokaz) i tekstem do bieżącego półruchu.
- **Podświetlenie** pola `from` (słabe) i `to` (ramka), puls bicia na `to`, czerwony pierścień na `check`.
- **Zielona ramka `fix`** z regułą, pokazywana na ostatnim półruchu linii.
- **Zakładki** per wariant (`LINES`), reset indeksu przy zmianie.

## Render (szkielet)

```js
function buildState(line,upto){const b=startBoard(),tray={w:[],b:[]};let from=-1,to=-1,cap=null;
 for(let i=0;i<=upto;i++){const p=line.plies[i],f=idx(p.from),t=idx(p.to),m=b[f],c=b[t];const e=p.ep?b[idx(p.ep)]:null;if(c)tray[p.side].push(c);if(e){tray[p.side].push(e);b[idx(p.ep)]=null;}b[t]=(p.promo&&m)?{s:m.s,t:p.promo}:m;b[f]=null;if(p.also){b[idx(p.also.to)]=b[idx(p.also.from)];b[idx(p.also.from)]=null;}if(i===upto){from=f;to=t;cap=(c||e)?t:null;}}
 return {b,tray,from,to,cap};}
```
Renderuj planszę jako grid 8x8 (row-major od row0=rank8), figurę przez `sq.insertAdjacentHTML("beforeend", svgPiece(piece))`. Współrzędne a-h na dolnym rzędzie, 1-8 na lewej kolumnie.

## Reguły strony

- Chrome strony motywo-zależny (tokeny `--bg/--fg/--panel/--line/--accent` plus warianty dark). **Paleta planszy i figur stała w obu motywach**, bo plansza to osobny obiekt.
- `<title>` = krótka nazwa (np. "Pułapka na f7"), nie opis.
- Boczny margines `max(16px, env(safe-area-inset-*))`. Plansza `aspect-ratio:1`, `max-width:100%`, układ zwija się do kolumny na telefonie.
- Fonty tylko z Google (link). Reszta inline. Zero innych CDN.
- Notatki po polsku, 2. osoba, zero em dash (przecinki/nawiasy/kropki).

## Kolejność pracy

1. Rozpisz `plies` z jawnymi `from`/`to` i notatkami.
2. Odpal weryfikator node, popraw literówki, sprawdź tacki.
3. Wklej tablice do HTML, zbuduj resztę ze szkieletu i zestawu PIECES.
4. Grep na glify Unicode figur (musi być 0).
5. Oddaj artefakt albo plik HTML. Przy poprawce aktualizuj ten sam artefakt, żeby link się nie zmienił.
