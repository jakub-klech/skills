# claude-skills

Skills and plugins for Claude: 3D printing, shopping in Poland, PC tuning and diagnostics, Home Assistant, furniture cut lists, airflow and a few more. They come from daily use and are generalized here, without private data and databases.

The instructions are in English. Claude answers in the language you write in.

## What is inside

### Plugins (complete packages)

| plugin | what it does | requirements |
|---|---|---|
| [`3d-printing`](plugins/3d-printing) | Part design with a printability check, print preparation and review, calibration, filament inventory and queue, a tricks catalog. 7 skills, an agent, scripts, a database schema. | Cloudflare (D1), Python; written for the Bambu Lab X2D |
| [`shopping-pl`](plugins/shopping-pl) | For shops in Poland: product selection based on measurements and known flaws, offer comparison with the delivered price and a link in every row. 2 skills. | Apify for Allegro (paid per row); the rest without an account |

### Standalone skills

| skill | what it does | requirements |
|---|---|---|
| [`airflow-calculator`](skills/airflow-calculator) | Airflow calculations: openings, ducts, fans, a PC case | `uv` or Python with `fluids` |
| [`chess-board-sim`](skills/chess-board-sim) | An interactive step by step HTML chess board | nothing (Node for the move verifier) |
| [`cyberpunk-benchmark`](skills/cyberpunk-benchmark) | Cyberpunk 2077 as a measuring instrument: protocol, thresholds, series validation | Windows, the game; access to the results folder |
| [`d1-knowledge-base`](skills/d1-knowledge-base) | A shared database of notes, journals and project state with full-text search | Cloudflare (D1) and the Cloudflare connector |
| [`deal-scanner-pl`](skills/deal-scanner-pl) | Design of a recurring scan of the Polish sites Allegro, Ceneo and OLX | Apify (paid per row), Cloudflare (D1), scheduled tasks in Claude |
| [`equipment-identification`](skills/equipment-identification) | Finds the model of equipment you own from your data before asking you | optionally the Gmail and Home Assistant connectors |
| [`furniture-cut-list`](skills/furniture-cut-list) | A board furniture project and a cut sheet for the carpenter (HTML, PDF) | Python and Playwright for the PDF; FreeCAD through MCP optional |
| [`home-assistant-changes`](skills/home-assistant-changes) | Changing the Home Assistant configuration: backup, journal, API, test | Home Assistant with an administrator account; Claude in Chrome; the HA connector optional |
| [`pc-log-analysis`](skills/pc-log-analysis) | HWiNFO, CoreCycler and Event Log logs for crashes and overclocking | Windows, HWiNFO; Claude access to the logs folder or uploaded files |
| [`product-idea-review`](skills/product-idea-review) | A quick review of a product idea with a verdict and a test | web search |
| [`project-instructions`](skills/project-instructions) | Writing and changing project instructions without silent losses | nothing |
| [`repair-guide`](skills/repair-guide) | A repair guide with frames and links to moments in videos | `yt-dlp`, `ffmpeg`; optionally Whisper |
| [`scheduled-task`](skills/scheduled-task) | The prompt and configuration of a task that runs unattended | scheduled tasks in Claude |
| [`skill-authoring`](skills/skill-authoring) | Quality rules for creating and changing your own skills | nothing (git recommended) |
| [`virtual-try-on`](skills/virtual-try-on) | Trying clothes on in a photo | fal.ai (paid per image) and its connector |

The skills mention each other, but every standalone one works on its own. Install the skills of the `3d-printing` plugin together, because they share a database.

## Accounts and programs

| account | needed by | cost |
|---|---|---|
| Claude | all | skills and plugins are available on every plan; in claude.ai turn on code execution (Settings, Capabilities) |
| [Cloudflare](https://dash.cloudflare.com/sign-up) | `3d-printing`, `d1-knowledge-base`, `deal-scanner-pl` | D1 has a free limit, check the [pricing](https://developers.cloudflare.com/d1/platform/pricing/) |
| [Apify](https://apify.com) | `shopping-pl` (Allegro), `deal-scanner-pl` | actors billed per row; set your own limit per run |
| [fal.ai](https://fal.ai) | `virtual-try-on` | paid per generated image; the photo of the person goes to fal.ai servers |
| Google (Gmail) | `equipment-identification` | optional, read access is enough |

Claude connects to the services in the table through connectors (MCP servers) that you turn on in your account. The Home Assistant connector is described in the [HA documentation](https://www.home-assistant.io/integrations/mcp_server/). There are no keys in this repository and no skill asks you to paste a key into the chat.

## Installation

**Claude Code**

```
/plugin marketplace add mirdion-cmd/claude-skills
/plugin install 3d-printing@claude-skills
/plugin install airflow-calculator@claude-skills
```

**claude.ai and the Claude app**

- The whole repository: Customize, Plugins, Add, Add marketplace, Add from a repository, `mirdion-cmd/claude-skills`. Then add the items you want.
- One skill: pack its folder into a ZIP (the folder inside the archive, named like the skill) and upload it through Plugins, Add, Upload plugin, or in the older layout through Customize, Skills.

The menu layout changes, for the current description see [skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude) and [plugins](https://support.claude.com/en/articles/13837440-use-plugins-in-claude). The `print-verifier` agent works in Claude Code and Cowork, not in an ordinary chat.

## Coming from the Polish version

Version 2.0.0 renamed every plugin, skill, script option and database table. The old names no longer exist, so remove the old plugins and install the new ones. There is no migration script: a database created from the old schema does not work with the new skills.

## Make it yours

1. Databases: `3d-printing`, `d1-knowledge-base` and `deal-scanner-pl` have a `references/schema.sql`. Claude finds the database by name, you do not have to enter identifiers in the skill.
2. Enter paths, the shopping list, cost limits and your city in the project instructions or `CLAUDE.md`. There is an example in the [README of the `shopping-pl` plugin](plugins/shopping-pl/README.md).
3. Approvals: the skills ask for approval before creating databases and before paid operations, but they make some writes without asking (e.g. filament consumption). You can tighten this with your own instructions.
4. Another country: `shopping-pl` and `deal-scanner-pl` are made for the Polish market.

## Reservations

- The thresholds and traps come from specific hardware and from the second half of 2026. Treat them as a starting point.
- The Apify actors belong to other people and change without notice. Check the terms of the site you take data from.
- You do work on mains voltage (230 V), brakes and installations, and overclocking, at your own risk.
- The project is not affiliated with Anthropic or with any of the brands mentioned.

## License

[MIT](LICENSE).
