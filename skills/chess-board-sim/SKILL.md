---
name: chess-board-sim
description: "Build an interactive step-by-step chessboard (HTML artifact) for a line, an opening, a trap or a fragment of a game. Use when you need to show a sequence of moves and the order of captures, not a static diagram."
metadata:
  version: 2.0.0
---

# Interactive chess simulation

Goal: show a chess line move by move so that the ORDER OF CAPTURES is visible. An HTML artifact with no external dependencies except Google Fonts. It works for opening traps, tactics and game fragments.

## Decisions to stick to

1. **No chess engine.** Do not parse SAN, do not generate moves. Encode every ply explicitly as `{from, to}` in square notation (for example `g5`->`f7`). The applier is one line: `b[to]=b[from]; b[from]=null`.
2. **Recompute the board from scratch on every render** (from the starting position to the current index). Deterministic, undo for free, no undo bugs. Collect the trays of captured pieces along the way.
3. **White at the bottom** (a1 bottom left), the universal convention. `row = 8 - rank`, `col = file`. Rank 8 = row 0 (top, black), rank 1 = row 7 (bottom, white).
4. **Pieces ONLY as inline SVG (the PIECES set below). NEVER Unicode glyphs (U+2654..265F), in any variant, neither on the board nor in the trays.** On iOS and Android these characters are rendered from the emoji font, which ignores CSS `color` and `text-stroke`, so both sides come out black (U+265F even has emoji presentation by default). On a desktop it looks fine, so the error does not show while you write. This was a real bug, visible only on a phone. The side color comes only from `fill`/`stroke` through the class `.pc.w` / `.pc.b`.

## Piece set (viewBox 0 0 45 45, format "body|detail lines")

Paste without changes. The pieces were drawn from scratch for this repository (MIT license) and checked visually on both square colors.

```js
const PIECES={
P:'<path d="M18 21H27L30.5 34H14.5Z"/><circle cx="22.5" cy="15" r="6.5"/><rect x="11" y="34" width="23" height="6" rx="2"/>|<path d="M17.5 21H27.5"/>',
R:'<path d="M15 17H30L32 34H13Z"/><path d="M11 6H16.5V10H20V6H25V10H28.5V6H34V17H11Z"/><rect x="9" y="34" width="27" height="6" rx="2"/>|<path d="M15 21H30M13.6 30H31.4"/>',
B:'<path d="M18 26H27L30 34H15Z"/><path d="M22.5 8C29 13 31 18 28.5 26H16.5C14 18 16 13 22.5 8Z"/><circle cx="22.5" cy="6.5" r="2.5"/><rect x="10" y="34" width="25" height="6" rx="2"/>|<path d="M22.5 14V22M18.5 18H26.5M16.5 26H28.5"/>',
N:'<path d="M14 34C14 27 21 25 21 20L13 23L9 18L17 9L18 4L23 8C31 10 34 20 32 34Z"/><rect x="10" y="34" width="25" height="6" rx="2"/>|<path d="M26 13C29 18 29.5 24 28.5 30"/><circle cx="18.5" cy="13.5" r="1.4"/>',
Q:'<path d="M13 34L7 13L15.5 21L22.5 9L29.5 21L38 13L32 34Z"/><circle cx="7" cy="11" r="2.5"/><circle cx="22.5" cy="7" r="2.8"/><circle cx="38" cy="11" r="2.5"/><rect x="9" y="34" width="27" height="6" rx="2"/>|<path d="M12.5 29.5H32.5"/><circle cx="22.5" cy="24" r="1.7"/>',
K:'<path d="M20.7 2H24.3V5H27.5V8.6H24.3V13H20.7V8.6H17.5V5H20.7Z"/><path d="M14 34L9 17Q15 11 22.5 13Q30 11 36 17L31 34Z"/><rect x="9" y="34" width="27" height="6" rx="2"/>|<path d="M13 29.5H32M22.5 17V25.5"/>'
};
const NAMES={K:"king",Q:"queen",R:"rook",B:"bishop",N:"knight",P:"pawn"};
function svgPiece(p){const [bd,ln]=PIECES[p.t].split("|");
 return '<svg class="pc '+p.s+'" viewBox="0 0 45 45" role="img" aria-label="'+(p.s==="w"?"white ":"black ")+NAMES[p.t]+'"><g class="bd">'+bd+'</g><g class="ln">'+ln+'</g></svg>';}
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

Capture animation: only `transform` (for example scale 1.4 -> 1), not `color` (the SVG does not use it). The `.sq` squares need `min-width:0;min-height:0` so that the 88% SVG does not stretch the grid.

## Data model

```js
const LINES = {
  slug: {
    label:"Tab name", hint:"short subtitle",
    intro:"An introductory sentence, shown in the starting position.",
    fix:"<b>Rule:</b> the green box at the end of the line.",
    plies:[
      {san:"e4", from:"e2", to:"e4", side:"w"},
      {san:"Qe7", from:"d8", to:"e7", side:"b", tag:"blunder", note:"Why this is a mistake."},
      {san:"Bxf7+", from:"c4", to:"f7", side:"w", tag:"demo", check:"e8", note:"..."}
    ]
  }
};
```

Fields of a ply: `san` (label), `from`/`to` (squares), `side` (`w`/`b`), optionally `tag` (`blunder`|`good`|`key`|`demo`), `note` (the user's language, second person, no em dash), `check` (the square of the king in check, draws a red ring). Special moves have explicit fields because the applier moves one piece: castling `also:{from:"h1",to:"f1"}` (the rook move; `from`/`to` is the king move), en passant `ep:"d5"` (the square of the captured pawn), promotion `promo:"Q"`. The verifier and `buildState` handle these fields identically.

## Verifier (ALWAYS before publishing)

A typo in `from`/`to` ruins the whole board. Run a short node script with THE SAME `plies` arrays that checks for every ply: whether a piece of side `side` stands on `from`; whether an `x` in `san` matches the occupancy of the `to` square; and prints the trays of captured pieces. Compare the trays with a manual analysis. Only with zero errors paste the identical arrays into the HTML.

```js
const FILES="abcdefgh"; const idx=s=>(8-(+s[1]))*8+FILES.indexOf(s[0]);
function startBoard(){const b=Array(64).fill(null);const B=["R","N","B","Q","K","B","N","R"];for(let c=0;c<8;c++){b[c]={s:"b",t:B[c]};b[8+c]={s:"b",t:"P"};b[48+c]={s:"w",t:"P"};b[56+c]={s:"w",t:B[c]};}return b;}
function check(plies){const b=startBoard(),tray={w:[],b:[]};for(const p of plies){const f=idx(p.from),t=idx(p.to),m=b[f],cap=b[t];if(!m)console.log("ERROR no piece",p.san);else if(m.s!==p.side)console.log("ERROR wrong side",p.san);const epc=p.ep?b[idx(p.ep)]:null;if(p.ep&&!epc)console.log("ERROR ep without a pawn",p.san);if(p.san.includes("x")&&!cap&&!epc)console.log("ERROR x without a capture",p.san);if(!p.san.includes("x")&&cap)console.log("ERROR capture without x",p.san);if(cap)tray[p.side].push(cap.s+cap.t);if(epc){tray[p.side].push(epc.s+epc.t);b[idx(p.ep)]=null;}b[t]=(p.promo&&m)?{s:m.s,t:p.promo}:m;b[f]=null;if(p.also){const a=idx(p.also.from),z=idx(p.also.to);if(!b[a])console.log("ERROR also: no piece",p.san);b[z]=b[a];b[a]=null;}}console.log(tray);}
```

A second test before publishing: `grep` the finished HTML for characters U+2654..265F. The result must be 0.

## Features that make the simulation useful

- **Trays of captured pieces** on both sides with a point total (P1 N3 B3 R5 Q9). They are what makes the order of captures explicit. The most important element. Drawn with the same `svgPiece`.
- **Stepper**: Next/Back, left/right arrows, reset. The move list (scoresheet) is clickable, jumps to a position and highlights the current one.
- **Note panel** with a tag badge (mistake/good/key/demo) and the text for the current ply.
- **Highlighting** of the `from` square (faint) and `to` (frame), a capture pulse on `to`, a red ring on `check`.
- **Green `fix` box** with the rule, shown on the last ply of the line.
- **Tabs** per variant (`LINES`), index reset on change.

## Render (skeleton)

```js
function buildState(line,upto){const b=startBoard(),tray={w:[],b:[]};let from=-1,to=-1,cap=null;
 for(let i=0;i<=upto;i++){const p=line.plies[i],f=idx(p.from),t=idx(p.to),m=b[f],c=b[t];const e=p.ep?b[idx(p.ep)]:null;if(c)tray[p.side].push(c);if(e){tray[p.side].push(e);b[idx(p.ep)]=null;}b[t]=(p.promo&&m)?{s:m.s,t:p.promo}:m;b[f]=null;if(p.also){b[idx(p.also.to)]=b[idx(p.also.from)];b[idx(p.also.from)]=null;}if(i===upto){from=f;to=t;cap=(c||e)?t:null;}}
 return {b,tray,from,to,cap};}
```
Render the board as an 8x8 grid (row-major from row0=rank8), a piece through `sq.insertAdjacentHTML("beforeend", svgPiece(piece))`. Coordinates a-h on the bottom row, 1-8 on the left column.

## Page rules

- The page chrome follows the theme (tokens `--bg/--fg/--panel/--line/--accent` plus dark variants). **The palette of the board and pieces is the same in both themes**, because the board is a separate object.
- `<title>` = a short name (for example "The f7 trap"), not a description.
- Side margin `max(16px, env(safe-area-inset-*))`. Board `aspect-ratio:1`, `max-width:100%`, the layout collapses to one column on a phone.
- Fonts only from Google (link). Everything else inline. No other CDN.
- Notes in the user's language, second person, no em dash (commas/parentheses/periods).

## Order of work

1. Write out `plies` with explicit `from`/`to` and notes.
2. Run the node verifier, fix typos, check the trays.
3. Paste the arrays into the HTML, build the rest from the skeleton and the PIECES set.
4. Grep for Unicode piece glyphs (must be 0).
5. Hand over the artifact or the HTML file. When fixing, update the same artifact so that the link does not change.
