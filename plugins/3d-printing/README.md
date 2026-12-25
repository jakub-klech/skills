# 3d-printing

A plugin for running 3D printing with Claude: from the idea for a part, through the printability check and the print start, to the print review, calibrations and stock.

| component | when |
|---|---|
| skill `print-database` | first setup, database access, shared rules |
| skill `print-design` | any new or changed geometry; contains the printability gate (`scripts/print_check.py`, thresholds in `thresholds.json`) |
| skill `print-preparation` | every print start, also of a ready-made model from the web |
| skill `print-review` | photos and the result of a print, coupon review |
| skill `print-calibration` | new filament, nozzle change, test after a defect, fits |
| skill `print-inventory` | stock of filaments and parts, queue, consumption, cost |
| skill `print-tricks` | catalog of proven solutions for reuse |
| agent `print-verifier` | independent check of the model and the start; only in a session with subagents |

The skills work without the agent.

## Installation (Claude Code)

```
/plugin install 3d-printing --marketplace mirdion-cmd/claude-skills
```

Older version: `/plugin marketplace add mirdion-cmd/claude-skills`, then `/plugin install 3d-printing@claude-skills`.

## Requirements

| what | for | needed |
|---|---|---|
| A Cloudflare account with a D1 database (`print3d`) and the Cloudflare connector in Claude | inventory, queue, prints, calibrations, tricks | yes, except for the gate alone |
| Python 3 with `trimesh shapely numpy scipy pillow manifold3d rtree mapbox_earcut networkx lxml` | printability gate | for design |
| A Bambu Lab printer and Bambu Studio | presets, calibrations, menu names | the skills were written for the X2D with two nozzles and AMS 2 Pro |
| Claude access to the project folder on your computer | presets, STL and 3MF files, `DASHBOARD.md` | recommended |
| Home Assistant with a connector | print time and energy cost | no |
| FreeCAD through MCP, OpenSCAD | preview and parametric models | no |

## First run

1. Install the plugin and turn on the Cloudflare connector.
2. Write: "set up the print database". The `print-database` skill creates the database from `skills/print-database/references/schema.sql` after you approve.
3. Replace the example values in `print3d_config` (printer, price, rate).
4. Add filaments: "I have a spool of black PLA, it weighs 640 g net".

## The gate alone, without the database and without Claude

```
python skills/print-design/scripts/print_check.py part.stl --layer 0.2 --nozzle 0.4 --bed 256x256x256
```

Gate test: `generate_cases.py --root models`, then `regression_test.py --root models`.

## Another printer

Replace `amortization.printer` in `print3d_config`, the print volume in the gate call (`--bed`) and the section "Bambu Studio traps on the X2D" in `print-calibration`. The database and the gate do not depend on the printer model.
