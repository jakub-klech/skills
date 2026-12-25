# Tools: generators, gate, assembly description

## Choosing a generator

- manifold3d in Python (the session workspace): quick coupons, Gridfinity plates and bins. Make grids as a 2D shape and one extrusion. `offset` in the positional form: `offset(r, JoinType.Round, 2.0, 48)`.
- OpenSCAD on the user's computer: when the model is to go to a site with a configurator. Read the program path, backend and the way of running scripts from the existing `.ps1` scripts in the folder of the print project (`openscad\`), not from memory.
- FreeCAD through MCP: a preview for the user and fit tests. Mass boolean operations hang the GUI: compute meshes outside FreeCAD and import them ready. Before work check the connection state with the RPC status tool.
- 3MF for Bambu Studio: without a project settings file from a template Studio opens the file as "geometry only". Names of objects and plates in English, without the characters `< > : / \ | ? * "` (check K16).
- Files to the user's disk: the device connection tools (write with a check of the modification time). Prints in `prints\<project>\`, the generator in `source\`.

## Gate environment

Python 3 with the libraries: `trimesh`, `shapely`, `numpy`, `scipy`, `pillow`, `manifold3d`, `rtree`, `mapbox_earcut`, `networkx`, `lxml` (3MF). A library is missing: `pip install --break-system-packages <name>` in the session workspace. Copy files from the user to a separate directory and run `python3 -I`.

Time: a part of up to about 250 x 200 x 50 mm takes from ten to twenty seconds. A tall model with a dense mesh (hundreds of layers, tens of MB) may take several minutes: run `--only K01,K09,K10` first, then the rest in the background, with the option `--timing`.

Limitations that you mention in the result:
- A 3MF with several parts of one object is computed as the union of the solids; K03 reports parts thinner than a layer.
- K05 computes the span in 4 directions (0, 45, 90, 135 degrees) on a 0.1 mm raster; a diagonal span may come out longer than measured in the model.
- K05 also measures the void width: the diameter of the circle inscribed in the area of a layer under which the layer below has no material (0.1 mm raster, a result about 0.15 mm larger than in the model). A short span is not enough: a 3.8 mm void between the corners of 4 feet under 2 layers of the ridge gave hanging perimeters on the print. Thresholds and scope (all voids or only under a skin of at most 2 layers) are in `thresholds.json`.
- K10 does not recognize whether a thin wall has a free end. You check a WARN on the model.
- K13 and K14 work only with an assembly description.

## Assembly description (`--assembly file.json`)

File paths relative to the folder of the description. The parts in `parts` are in the assembly frame (not the print frame).

```json
{
  "parts": {
    "side": {"file": "assembly/side.stl"},
    "base": {"file": "assembly/base.stl"}
  },
  "collision_pairs": [
    {"a": "side", "b": "base", "clearance_mm": 0.15}
  ],
  "assembly": [
    {"moving": "side", "fixed": "base", "insert_direction": [0, 0, -1], "travel_mm": 12}
  ],
  "usable_zone": [
    {"file": "tray_print.stl", "min": [3, 3, 8], "max": [248, 186, 47], "insert_direction": [0, 1, 0]}
  ],
  "gridfinity": [
    {"file": "tray_print.stl", "x0": -0.25, "y0": -0.25, "nx": 6, "ny": 5}
  ]
}
```

- `collision_pairs` (K11): the common volume when assembled. With `clearance_mm` the script runs a negative control: a shift by the clearance plus 0.1 mm must give a collision in at least one direction, otherwise the parts do not touch or the frame is wrong.
- `assembly` (K12): `insert_direction` is the direction in which the moving part travels while being inserted, `travel_mm` is the length of the path. The script checks the positions 0, 25, 50 and 75% of the path. You take the direction and the path from the requirements (the question about the assembly direction), you do not guess.
- `usable_zone` (K13): a cuboid in which the contents move, and the direction of inserting them. Fronts facing against the insert direction are reported. Leave a wall that is meant to stop the contents (a back stop) outside the zone. A split part: the zone starts behind the seam plane, because the front at the seam is covered by the other half.
- `gridfinity` (K14): `x0`, `y0` is the corner of the 42 mm grid in the file's frame, `nx`, `ny` the number of cells; optionally `pitch` and `clearance_per_side`.
