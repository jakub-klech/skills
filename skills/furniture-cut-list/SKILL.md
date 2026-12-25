---
name: furniture-cut-list
description: "Design simple furniture and built-ins from board (boxes, drawers, dividers, air ducts) and a panel cut sheet for a carpenter: finished sizes, edge banding, holes, drawings, PDF, 3D test in FreeCAD, shopping list."
metadata:
  version: 2.0.0
---

# Furniture panels for a carpenter

Use this when the user designs something from furniture board (a box, a built-in, a shelf, a divider, a cover) or wants to order cut panels from a board supplier or a carpenter. The result is a sheet the workshop can work from without asking questions.

## 1. Collect data before you draw anything

- **Niche or clear opening**: width, height, depth. Ask for a measurement in three places and use the smallest result.
- **Material**: board thickness (18 mm by default), color or decor (match the existing furniture), edge banding (1 mm PVC in the board color by default, 2 mm on visible edges if the user wants more durability).
- **What passes through the furniture**: holes in walls, sides, backs, cables, grilles, fans, hinges. Each of these has a catalog dimension that must be confirmed with the product in hand (grille pocket, fan screw spacing and so on).
- **Do not guess equipment dimensions**: ask for a reading or a photo, and mark a dimension taken from a seller as to be confirmed.
- **Check shop parameters against the manufacturer's sheet and common sense.** Example: the seller of a 17x30 grille gave a 301 mm pocket with a 301 mm face, which means zero overlap and a face that falls into the hole. The manufacturer gave a pocket of 275 × 152 and a face of 301 × 170. Always compute the overlap of the face on the board (min. 5 mm per side) and the distance from the face to the panel edge.
- **Order products with a critical dimension before cutting the panels** and measure them with calipers on delivery (grille pocket, screw spacing, felt thickness).
- **Installations in the wall before you plan an anchor.** Ask for construction photos or the cable routes. Above doors, next to door frames and in corners of plasterboard walls there are usually cable bundles. When it is dense, fix to the reinforced concrete ceiling (with a detector for cables in chases and for rebar) instead of plasterboard.
- **Cutting a hole in a wall with cables:** layer by layer (a knife or a multitool set shallow), a small inspection hole first, move the cable aside and tie it outside the outline of the sleeve.
- **Dimensions of rooms, walls, openings and fixed furniture** live in one project file with the measurement date. An estimate from a model is marked "to be measured" there until the user measures it.
- **Compute weight and a preliminary cost from the start of the project**, for every version, not only in the final sheet.
- **When you combine projects in one model, import them from their files** (FreeCAD model, generator), do not retype dimensions.

## 2. Coordinate system and reference edges

- Set one coordinate system for the whole piece, for example X from a named side, Y from the front inward, Z from the bottom. Write it at the top of the project.
- For each panel state the **reference edge** that dimensions are measured from ("from the left edge", "from the front edge", "from the bottom"). The carpenter does not know the coordinate system of the furniture, only the panel.
- If a panel can be flipped without changing anything (a rectangle with a symmetric pattern), say so; if not, mark the face to drill from.

## 3. Dimensions

- Give **finished sizes, including edge banding**. Suppliers and carpenters subtract the banding themselves, but it has to be stated.
- Assembly clearance: 1 mm per side in a niche (a panel 2 mm shorter than the niche), 1 mm between parts that slide into each other.
- Everything in mm. Tolerance ± 0.5 mm unless something needs to be tighter.
- Dimension notation: length × width × thickness, with a note on which one is which (width × height, height × depth).
- **Every panel has full dimensions in the parts list and on the drawing**, including those without machining (a rectangle with both dimensions named). The carpenter must not have to calculate or guess anything.
- **Build the height from layers and list them**: glides with felt (measured after purchase, 5 mm by default), bottom, sides, gasket gap, top. Every millimeter eats into the margin of the holes.
- **Pull-out parts** (drawer, module): 3 mm clearance per side for a brush seal, stops in one place only.
- **Standard tools**: hole diameters from the usual hole saw range (for example 127, 133, 140, 152 mm); say why you picked a diameter. For a 140 mm fan, Ø140 is best if the margin allows it (≥ 25 mm).
- **Cutout for a grille with a pocket** = pocket + 2 mm. The strip of board above a cutout in a front: min. about 35 mm if the front is pulled by that opening (a 27 mm strip was too thin, both visually and in strength).
- **Air ducts**: compute every passage (under a divider, between chambers, a hole in the wall) as a cross-section and compare it with the active area of the fans (140 mm ≈ 13,000 mm² per impeller). Do not go below about 0.9 of that value. This is a geometry sieve; how much air gets through is computed with the `airflow-calculator` skill. Fan to wall: min. 20-25 mm; when noise matters, cover the side of the fan facing the outlet with board (for example an extension of the divider, a "tongue").
- **Prefer joints from the inside on angle brackets** when the user assembles it: the carpenter only cuts, bands and makes the large holes, and the front has no holes.
- **The strip of board below and above every large cutout: min. 35 mm, checked automatically** in the margin table for all edges, not only the top one. The strip below a cutout is the easiest to miss.
- **Compute net cross-sections**: after subtracting foam and separately for every divider position. When the box height changes, give a table: reduction, gap, cross-section against 0.9 of the fan area.
- **Material of an acoustic box**: wall min. about 7 kg/m² (mass law, insulation of about 24 dB at 500 Hz). Polystyrene foam (about 0.6 kg/m²) lets sound through the walls and is flammable, so it is out. A lighter alternative with the same dimensions: 18 mm poplar plywood.

## 4. Collision check (mandatory, before sending)

This step has already caught an error once: a batten behind the front overlapped a hole in the side of the bookcase by 7 mm, and its screws landed 2 mm from the edge of the hole.

For every pair of parts, check in three axes whether they overlap:
- panel vs hole in the furniture or wall,
- screw, dowel, hole vs through hole, cutout, edge (edge distances and diameters only according to section 4a),
- fan, grille frame, pocket vs neighboring panels and screws,
- hidden parts (brackets, blocks, foam) vs airflow and cables.

Compute it with a script or in a table, not by eye. Fix the collision in the design and tell the user plainly what was wrong and what you changed.

- **Clearance above a part when it is lifted**: include the thickness of the hanger, screw heads and bracket embossing (the embossing in the corner eats the clearance).
- **Take numbers for drawings and answers from the generator**, not from memory of the conversation.

## 4a. Strength margins (mandatory)

Check every hole for board splitting and joint capacity, not only for collisions:
- **Hole in the edge of a board**: always centered in the thickness (9 mm for an 18 mm board). The diameter must leave a wall of min. 5 mm on each side: for an 18 mm board at most Ø 8 (dowel Ø 8, pilot Ø 5 for a 7 × 50 confirmat screw). A screw into the edge only with a pilot hole (about 70% of the screw diameter), never without drilling. Board thinner than 16 mm: no holes in the edge, join through the face or with a bracket. Min. **50 mm from the end of the edge** (the confirmat standard). A shorter part means fewer joints, not joints closer to the end.
- **Joining a front to an edge**: a 7 × 50 confirmat (Ø 7 in the face with a countersink, Ø 5 in the edge about 35 deep), not a thin 3.5 screw into the edge.
- **Hole in the face near an edge**: min. 25 mm from the edge, measured from the hole axis, and for holes above Ø 10 from the edge of the hole (as for a bridge). The only exception is a hole that has to hit the center of a board flush with that edge (for example a front flush with a side): then 9 mm for an 18 mm board, and since that is deliberate, say so in the notes.
- **Bridge between large holes** (hole saw) and from a hole to an edge: min. 25 mm.
- **Small blocks**: do not drill into their edges; fix through the face or with a bracket.
- **Cutouts in existing furniture**: check the width of the remaining strip of board and that it does not cross a row of shelf pin holes.
- Print the margin check from a script (min. distances for every hole) before you send the sheet.

## 4b. Fixings and stops

- Every fitting (push-to-open, magnet, catch, stop) needs a fixed surface in the direction of movement. Before you suggest one, point out exactly what it is fixed to, and check that a moving part (for example the back of a drawer) does not pass through that spot when it slides out.
- Nothing is fixed to a thin HDF back. You can only rest against it with felt, near the edge where it is nailed to the side.
- Compare the holding force with the load (felt friction about 0.2-0.3 × weight vs fan overpressure) before you add a catch.
- Have the carpenter assemble the box with confirmats; the front goes on cam fittings so that the face stays clean. The user may get the panels for self-assembly (flat-pack style), so confirmats, caps and cams always go on the shopping list.
- **Write the assembly order** in the notes when the heads of some confirmats become unreachable after assembly (for example divider to divider before they go into the box). The same applies to fans: before the divider goes in, if there is no screwdriver access later, plus a service path for replacement.
- A confirmat in the edge next to a large hole: compute the distance from the end of the hole (35 deep, as in sections 4a and 5) to the edge of the hole saw cut, min. 8 mm.
- **Hangers and fittings from a shop first, custom-made only after that** (more expensive and slower). Before you suggest a ready-made bracket, check: arm length vs required overlap (min. 25 mm per part), thickness, embossing in the corner, strength margin (bending stress and deflection from the moment of the box), position relative to holes in the wall.
- **Drilling next to the wall-ceiling corner**: hole axis min. about 25 mm from the wall (drill chuck radius), a long bit; cut out the acrylic sealant in the corner, otherwise the bracket will not sit flat.
- **Leaks**: what counts are gaps before the labyrinth (rear edges at the wall, the joint of the baffle with the bottom and sides); gaps at the front hardly matter. Seal the internal joints that bypass the labyrinth with acrylic. Test after assembly: smoke (an incense stick) at the edges, because the box is under negative pressure.

## 4c. 3D test in FreeCAD (when the connector is there)

When the session has the `freecad__execute_code` tool, read `references/freecad.md` before building the model: model construction, collision, pull-out and hanging tests, pitfalls, report.

## 5. Machining: how to describe holes

**Hole labels are unique across the whole project** (A on F1, B, C, D on F2, E on F3, G on F4 and so on), never the same names on two panels. For a hole in an edge, add that it goes into the board along its plane.

Every hole has: a label (A1, B1...), diameter, position from the reference edges, depth or "through", drilling side, chamfer or countersink.
- Hole in the face: "Ø 3, 15 deep, in the face".
- Hole in an edge: "Ø 3, 25 deep, in the front edge, centered in the thickness (9 mm)".
- Through hole for a screw head: "Ø 4.5 through, 90° chamfer from the face" (4 mm screw).
- For a confirmat: "Ø 7 through with a countersink from the face" + "Ø 5, 35 deep, in the edge, centered in the thickness".
- Large holes (hole saw): tool diameter and center.
- Rectangular cutouts: from-to range in both axes, corners (sharp or R).
- Standard spacing: 120 mm fan = 105, 140 mm fan = 124.5; opening for a 140 mm fan: Ø140 hole saw (standard), smaller only when the margin is short.
- Enter 3 mm HDF panels (sleeve, duct) in the parts list like any other, with a note on the material and on who glues them.
- Fasteners for 18 mm board: 7 × 50 confirmat into the edge; 4 × 30 screw through the front into the face of the part behind it (pilot Ø 2.5); 3 × 12 into the face from the inside so that it does not come through.

## 6. The sheet for the carpenter

Build one HTML page generated by a Python script (dimensions in mm as SVG units, drawings 1:1 in the viewBox), publish it as an artifact and generate an A4 PDF from it with Playwright.

Contents, in this order:
1. **Header**: name, customer, date, number of items and pieces.
2. **Parts list**: item, name, quantity, finished size, edge banding (which edges), machining summary.
3. **General notes**: material, banding, finished sizes, tolerance, where heights are measured from, what to fit to the product (for example the grille pocket, keeping the center of the cutout), that assembly happens on site.
4. **Drawing of each panel**: view of the face, the reference edge labeled, overall dimensions, a dimension chain to holes and cutouts, banding marked with a colored dashed line, holes in edges shown dashed. A hole table under the drawing.
5. **Assembly view** (for orientation, top view and front section): where each panel goes, what the customer does (holes in existing furniture, in the wall, the sleeve). Draw the top view the way a person standing in front of the furniture sees it: **front at the bottom of the drawing**, left and right as in reality. For air ducts add a **vertical section from the front** through the fan axes, with the air path and passage heights. Flow arrows must not cross labels.
6. **Margin check** as a table (place, distance, threshold, result) plus one sentence with the FreeCAD test result.
7. **Shopping list and cost estimate** (a `noprint` section, for the user only): grouped by seller, each item with a link, a quantity computed from the design (for example the number of confirmats from hole labels) and its purpose. Keep the number of sellers low and include delivery. Mark unchecked prices. The estimate has ranges, with the panels as [UNCERTAIN], a total and a cheaper variant.
8. **Brief for FreeCAD** only when there is no connector (section 4c): markdown with the coordinate system (X right, Y inward, Z up), a table of solids min..max and a ready macro generated from the same geometry file as the sheet.

Technique (generator, drawings, CSS, PDF, publishing): read `references/cut-sheet-tech.md` before you start building the sheet.

## 7. Where to order

Search locally for "custom cut furniture panels" and "board cutting and edge banding" in the user's language, with the city name. Check: whether they do edge banding, minimum order, lead time, order format (PDF, spreadsheet, their own form), reviews of cutting accuracy. Confirm opening hours and terms before recommending.

## 8. Style rules

- Write the sheet in the language of the workshop that will read it.
- Keep dimensions measured by the user apart from those taken from a catalog and those you computed.
- One question at a time, and only when a missing dimension blocks the design; take the rest as assumptions and list them in the notes.
- Give acoustic estimates (attenuation, noise before and after, flow) as a table with bands and an average, including leaks and the resistance of the box, marked [INFERRED], with fan data from the manufacturer's sheet and a suggested measurement. Compute the flow and resistance of the box with the `airflow-calculator` skill.
