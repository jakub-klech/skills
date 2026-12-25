-- Schema of the D1 database of the 3d-printing plugin. Run once on an empty `print3d` database.
-- npx wrangler d1 execute print3d --remote --file schema.sql

CREATE TABLE print3d_config (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL CHECK (json_valid(value)),
  version INTEGER NOT NULL,
  description TEXT,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE print3d_part (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  category TEXT NOT NULL CHECK (category IN ('hotend','plate','consumable','chemical','tool','screw','nut','insert','magnet','bearing','electronics','washer','other')),
  name TEXT NOT NULL,
  size TEXT,                         -- size or standard, e.g. 'M3x12 DIN 912 A2', '6x2 N35'
  used_for TEXT,                     -- printer or 'workshop'
  status TEXT NOT NULL DEFAULT 'in_stock' CHECK (status IN ('in_stock','mounted','in_use','ordered','broken','retired')),
  unit TEXT NOT NULL CHECK (unit IN ('pcs','pct')), -- 'pct': small parts, 100 pcs = 100
  stock REAL,                        -- pieces or percent; NULL = unknown
  min REAL,                          -- alert threshold; NULL = for 'pct' the default from print3d_config, for 'pcs' no threshold
  last_correction TEXT,              -- local date when the user last overwrote the stock
  unit_price_pln REAL,               -- for the parts cost of a print; NULL = unknown
  measured TEXT,                     -- critical dimension as measured, e.g. '5.99 x 2.01'
  batch TEXT,                        -- shop and delivery date of the batch
  service_due TEXT,                  -- local date of the next service or replacement
  shop TEXT, link TEXT,
  purchase_id INTEGER,               -- number from your own purchase log, optional
  notes TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT
);

CREATE TABLE print3d_journal (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL,                  -- event time, local, YYYY-MM-DD HH:MM
  step TEXT,                         -- e.g. C1 (calibration), P-ORG01 (print); NULL for loose events
  body TEXT NOT NULL,                -- with a [MEASURED]/[INFERRED]/[UNCERTAIN] marker; a correction = a new entry "correction of entry #id"
  tags TEXT,                         -- comma separated
  source TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')) -- UTC
);

CREATE VIRTUAL TABLE print3d_journal_fts USING fts5(body, tags, step, content='print3d_journal', content_rowid='id', tokenize='unicode61 remove_diacritics 2');

CREATE TABLE print3d_filament (
  code TEXT PRIMARY KEY CHECK (code GLOB '[A-Z]*-[0-9][0-9]'), -- TYPE-NN, numbers are never reused
  type TEXT NOT NULL,                -- PLA, PETG, ASA, ABS, TPU
  brand TEXT NOT NULL,
  line TEXT,                         -- trade name of the line (PLA Basic, PLA Matte, Hyper-PLA...)
  line_class TEXT NOT NULL CHECK (line_class IN ('regular','matte','silk','filled','transparent','other')),
  color TEXT NOT NULL,               -- the manufacturer's color name
  color_group TEXT NOT NULL,         -- black, white, gray, red... (key of the stock group)
  sku TEXT,                          -- shop or manufacturer SKU
  pln_kg REAL,                       -- price of the current stock; 0 = free; NULL = unknown
  spool_type TEXT,                   -- e.g. 'cardboard 1 kg', 'reusable'
  tare_g REAL,
  tare_confirmed INTEGER NOT NULL DEFAULT 0 CHECK (tare_confirmed IN (0,1)),
  role TEXT NOT NULL DEFAULT 'occasional' CHECK (role IN ('primary','occasional','to_retire')),
  favorite INTEGER NOT NULL DEFAULT 0 CHECK (favorite IN (0,1)),
  min_g REAL,                        -- threshold of the item; NULL = only the group threshold applies
  substitute_code TEXT REFERENCES print3d_filament(code),
  location TEXT,                     -- 'AMS A1'..'AMS A4', 'external holder', 'container'
  requires TEXT,                     -- hardware limit, e.g. 'nozzle >= 0.6', 'external holder'
  notes TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT
);

CREATE TABLE print3d_filament_movement (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL CHECK (substr(ts, 1, 10) GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]' AND substr(ts, 11) GLOB ' [0-9][0-9]:[0-9][0-9]'), -- time of the event, not of the entry
  code TEXT NOT NULL REFERENCES print3d_filament(code),
  kind TEXT NOT NULL CHECK (kind IN ('weighing','purchase','print','test','waste','correction')),
  delta_g REAL,                      -- purchase > 0; print, test, waste <= 0; NULL = mass unknown
  stock_g REAL,                      -- only 'weighing': net mass of the item after weighing
  certainty TEXT NOT NULL CHECK (certainty IN ('exact','approximate','none')),
  measurement TEXT,                  -- 'scale','gross weight - tare','screen','handy','slicer','estimate','nominal'
  price_pln REAL,                    -- only 'purchase': price of the item without delivery
  print_id INTEGER REFERENCES print3d_print(id),
  purchase_id INTEGER,               -- number from your own purchase log, optional
  journal_id INTEGER,
  notes TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  CHECK ((kind = 'weighing' AND delta_g IS NULL AND stock_g IS NOT NULL AND certainty <> 'none')
      OR (kind <> 'weighing' AND stock_g IS NULL AND ((delta_g IS NOT NULL AND certainty <> 'none') OR (delta_g IS NULL AND certainty = 'none')))),
  CHECK (delta_g IS NULL OR kind = 'correction' OR (kind = 'purchase' AND delta_g > 0) OR (kind IN ('print','test','waste') AND delta_g <= 0))
);

CREATE TABLE print3d_calibration (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  date TEXT NOT NULL,                -- local date YYYY-MM-DD
  level TEXT NOT NULL CHECK (level IN ('A','B','C','D')), -- A printer, B filament x nozzle, C process, D fits
  printer TEXT NOT NULL DEFAULT 'X2D',
  filament_code TEXT REFERENCES print3d_filament(code), -- NULL for level A
  nozzle TEXT,                       -- '0.4', '0.6'
  hotend_type TEXT,                  -- 'Standard', 'High Flow'
  process_preset TEXT,
  parameter TEXT NOT NULL,           -- 'K','flow_ratio','mvs','stringing','ve','magnet_6x2_octagon'...
  value TEXT,                        -- the value as written in the preset or model
  value_num REAL,
  criterion TEXT,
  result_notes TEXT,
  context TEXT,                      -- VE state, batch of the purchased part, plate
  valid_until TEXT,                  -- local date; NULL = until the context changes
  source TEXT,
  journal_id INTEGER,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE print3d_queue (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT NOT NULL UNIQUE,         -- e.g. P12, COUPON-01, TRAY-1
  name TEXT NOT NULL,
  project TEXT,                      -- cost grouping key, e.g. ORG01, TRAY
  for_whom TEXT,
  due_date TEXT,                     -- local date YYYY-MM-DD
  status TEXT NOT NULL DEFAULT 'idea' CHECK (status IN ('idea','to_design','ready_to_print','queued','printing','to_review','closed','on_hold','rejected')),
  type TEXT CHECK (type IN ('own','downloaded','test')),
  functional INTEGER NOT NULL DEFAULT 0 CHECK (functional IN (0,1)),
  link TEXT,                         -- model source (https)
  license TEXT,
  file TEXT,                         -- path of the file to slice
  requirements TEXT,                 -- path of the REQUIREMENTS document
  nozzle_required TEXT,              -- '0.4', '0.6'; NULL = any
  calibration_required INTEGER NOT NULL DEFAULT 0 CHECK (calibration_required IN (0,1)),
  predecessor_id INTEGER REFERENCES print3d_queue(id), -- e.g. a coupon before the full part
  position INTEGER,
  est_time_min REAL,
  notes TEXT,
  journal_id INTEGER,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT
);

CREATE TABLE print3d_queue_need (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  queue_id INTEGER NOT NULL REFERENCES print3d_queue(id),
  filament_code TEXT REFERENCES print3d_filament(code),
  part_id INTEGER REFERENCES print3d_part(id),
  quantity REAL NOT NULL CHECK (quantity > 0), -- grams for filament, pieces for parts
  source TEXT NOT NULL CHECK (source IN ('slicer','gate','estimate')),
  notes TEXT,
  CHECK ((filament_code IS NOT NULL) + (part_id IS NOT NULL) = 1)
);

CREATE TABLE print3d_observation (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL CHECK (substr(ts, 1, 10) GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]' AND substr(ts, 11) GLOB ' [0-9][0-9]:[0-9][0-9]'),
  print_id INTEGER REFERENCES print3d_print(id), -- NULL: an observation on the model before printing
  d_code TEXT,                       -- e.g. D21; later observations of the same symptom share the code
  feature TEXT,                      -- feature of the part as named by the user
  description TEXT NOT NULL,         -- verbatim when the source is the user
  source TEXT NOT NULL CHECK (source IN ('user','photo','measurement','analysis')),
  source_ref TEXT,                   -- photo numbers, measurement file
  cause_class TEXT CHECK (cause_class IN ('M','P','F','C','H','R','0')),
  cause_confirmed INTEGER NOT NULL DEFAULT 0 CHECK (cause_confirmed IN (0,1)),
  diagnosis TEXT,
  decision TEXT CHECK (decision IN ('accept','model_fix','test','repair','observe')),
  test_code TEXT,                    -- e.g. T8
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','watching','test_planned','closed')),
  journal_id INTEGER,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE print3d_trick (
  code TEXT PRIMARY KEY CHECK (code GLOB 'TRK-[0-9][0-9]' OR code GLOB 'TRK-[0-9][0-9][0-9]'), -- numbers are never reused
  name TEXT NOT NULL,
  problem TEXT NOT NULL,             -- what it solves
  solution TEXT NOT NULL,            -- how it works (current version)
  kind TEXT NOT NULL CHECK (kind IN ('geometry','slicer','process','material','assembly')),
  goals TEXT,                        -- comma separated: printability,assembly,strength,looks,time,material
  status TEXT NOT NULL DEFAULT 'idea' CHECK (status IN ('idea','developed','tested','deployed','standard','rejected','replaced')),
  version INTEGER NOT NULL DEFAULT 1 CHECK (version >= 1),
  parameters TEXT CHECK (parameters IS NULL OR json_valid(parameters)), -- JSON of the current version, e.g. {"angle_deg":45,"clearance_mm":0.25}
  limits TEXT,                       -- when not to use it
  tested_on TEXT,                    -- material, nozzle, layer it works with, e.g. 'PLA-05, 0.6, 0.30'
  source TEXT NOT NULL CHECK (source IN ('user','web','project')), -- the user's screenshot, found on the web, came up in a project
  source_ref TEXT,                   -- https link, screenshot path or project/job code (e.g. TRAY)
  license TEXT,                      -- for a web source
  implementation TEXT,               -- generator function or preset, e.g. 'source/gen_tray.py::seam_cutout'
  files TEXT,                        -- folder with the trick's files, e.g. 'tricks/TRK-01/'
  gate TEXT,                         -- gate rules it concerns, e.g. 'K05'
  replaced_by TEXT REFERENCES print3d_trick(code),
  tags TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT,
  CHECK (status <> 'replaced' OR replaced_by IS NOT NULL)
);

CREATE TABLE print3d_trick_history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL CHECK (substr(ts, 1, 10) GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]' AND substr(ts, 11) GLOB ' [0-9][0-9]:[0-9][0-9]'),
  code TEXT NOT NULL REFERENCES print3d_trick(code),
  version INTEGER NOT NULL CHECK (version >= 1), -- the version the event concerns
  event TEXT NOT NULL CHECK (event IN ('created','new_version','test','deployment','note','status')),
  description TEXT NOT NULL,         -- what and why, with a [MEASURED]/[INFERRED]/[UNCERTAIN] marker
  source TEXT NOT NULL CHECK (source IN ('user','photo','measurement','analysis')),
  status_after TEXT CHECK (status_after IS NULL OR status_after IN ('idea','developed','tested','deployed','standard','rejected','replaced')),
  parameters TEXT CHECK (parameters IS NULL OR json_valid(parameters)), -- snapshot of the parameters (for a new version: the new values)
  result TEXT CHECK (result IS NULL OR result IN ('works','partial','fails','to_review')),
  project TEXT,                      -- project key as in print3d_print.project, e.g. TRAY
  queue_id INTEGER REFERENCES print3d_queue(id),
  print_id INTEGER REFERENCES print3d_print(id),
  observation TEXT,                  -- D-xx code from print3d_observation, e.g. D22
  journal_id INTEGER,                -- print3d_journal.id
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  CHECK (event NOT IN ('test','deployment') OR (result IS NOT NULL AND (print_id IS NOT NULL OR queue_id IS NOT NULL))),
  CHECK (event IN ('test','deployment') OR result IS NULL),
  CHECK (event <> 'status' OR status_after IS NOT NULL)
);

CREATE TABLE print3d_print (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  key TEXT NOT NULL UNIQUE,          -- 'YYYY-MM-DD_CODE'
  code TEXT NOT NULL,                -- e.g. ORG01, T1
  name TEXT NOT NULL,                -- [sync] job name; manually: a description
  project TEXT,                      -- cost grouping key (as in print3d_queue.project)
  queue_id INTEGER REFERENCES print3d_queue(id),
  type TEXT CHECK (type IN ('own','downloaded','test')),
  printer TEXT NOT NULL,             -- name as in print3d_config, field amortization.printer
  date TEXT NOT NULL,                -- start date YYYY-MM-DD
  start TEXT, end TEXT,              -- [sync] 'YYYY-MM-DD HH:MM'
  status TEXT NOT NULL CHECK (status IN ('planned','printing','completed','aborted','failed')),
-- times and mass
  slicer_time_min REAL,
  time_min REAL,                     -- actual time from the best source
  time_source TEXT,                  -- 'ha','screen','handy','cloud'
  grams REAL,                        -- consumption booked to the inventory
  grams_source TEXT,                 -- 'screen','handy','slicer','estimate'
  slicer_grams REAL,
-- costs (snapshot from the day of the print)
  kwh REAL,                          -- [sync] from HA
  energy_cost REAL,                  -- [sync] from HA or kWh x rate
  energy_cost_source TEXT,           -- 'ha','rate'
  material_cost REAL,                -- sum of the print's movements x pln_kg of the item on the day of the print
  parts_cost REAL,
-- settings
  process_preset TEXT,
  nozzle TEXT, hotend_type TEXT,     -- e.g. '0.6', 'Standard'
  plate TEXT,                        -- [sync]
  material_description TEXT,         -- readable description of the material; items and grams are in print3d_filament_movement
  file TEXT,                         -- path of the print's file or folder
  model_source TEXT, license TEXT,
-- quality
  quality_rating TEXT NOT NULL DEFAULT 'to_review' CHECK (quality_rating IN ('to_review','no_issues','minor','defects','failed','n_a')),
  quality_notes TEXT,
  notes TEXT,
  journal_id INTEGER,
-- columns only for optional sync of the printer history; do not change them by hand
  bambu_task_id TEXT UNIQUE,
  printer_serial TEXT,
  source_status TEXT,                -- status from the cloud or HA, not mapped
  time_s INTEGER,
  weight_g REAL, length_mm REAL,
  filaments TEXT CHECK (filaments IS NULL OR json_valid(filaments)), -- JSON: slot, type, color, g
  source TEXT,                       -- 'bambu_cloud','ha','manual','import'
  synced_at TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT
);

CREATE TABLE print3d_stock_group (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  material TEXT NOT NULL,            -- = print3d_filament.type
  color_group TEXT NOT NULL,         -- = print3d_filament.color_group; '*' = any color
  interchangeable_lines TEXT NOT NULL, -- line classes, comma separated, e.g. 'regular,matte'; '*' = any
  min_g REAL NOT NULL,
  active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0,1)),
  notes TEXT,
  updated_at TEXT,
  UNIQUE (material, color_group)
);

CREATE INDEX print3d_journal_ts ON print3d_journal(ts);

CREATE INDEX print3d_filament_movement_code ON print3d_filament_movement(code, ts);

CREATE INDEX print3d_filament_movement_print ON print3d_filament_movement(print_id);

CREATE INDEX print3d_calibration_context ON print3d_calibration(filament_code, nozzle, parameter);

CREATE INDEX print3d_queue_need_queue ON print3d_queue_need(queue_id);

CREATE INDEX print3d_queue_status ON print3d_queue(status);

CREATE INDEX print3d_observation_dcode ON print3d_observation(d_code);

CREATE INDEX print3d_trick_history_code ON print3d_trick_history(code, ts);

CREATE UNIQUE INDEX print3d_trick_history_version ON print3d_trick_history(code, version) WHERE event IN ('created','new_version');

CREATE INDEX print3d_trick_history_print ON print3d_trick_history(print_id);

CREATE INDEX print3d_print_date ON print3d_print(date);

CREATE INDEX print3d_print_project ON print3d_print(project);

CREATE VIEW v_print3d_amortization AS
SELECT k.printer, k.since, k.rate_pln_h, k.price_pln,
       round(SUM(COALESCE(w.time_min, 0)) / 60.0, 1) AS hours,
       SUM(CASE WHEN w.id IS NOT NULL AND w.time_min IS NULL THEN 1 ELSE 0 END) AS prints_without_time,
       round(SUM(COALESCE(w.time_min, 0)) / 60.0 * k.rate_pln_h, 2) AS amortized_pln,
       round(100.0 * SUM(COALESCE(w.time_min, 0)) / 60.0 * k.rate_pln_h / k.price_pln, 1) AS percent
FROM (SELECT json_extract(value, '$.amortization.printer') AS printer,
             json_extract(value, '$.amortization.since') AS since,
             json_extract(value, '$.amortization.rate_pln_h') AS rate_pln_h,
             json_extract(value, '$.amortization.printer_price_pln') AS price_pln
      FROM print3d_config WHERE key = 'print3d') k
LEFT JOIN print3d_print w ON w.printer = k.printer AND w.date >= k.since;

CREATE VIEW v_print3d_calibration_current AS
SELECT c.*
FROM print3d_calibration c
WHERE c.id = (SELECT c2.id FROM print3d_calibration c2
              WHERE c2.printer = c.printer AND c2.parameter = c.parameter
                AND COALESCE(c2.filament_code, '') = COALESCE(c.filament_code, '')
                AND COALESCE(c2.nozzle, '') = COALESCE(c.nozzle, '')
                AND COALESCE(c2.hotend_type, '') = COALESCE(c.hotend_type, '')
              ORDER BY c2.date DESC, c2.id DESC LIMIT 1);

CREATE VIEW v_print3d_project_cost AS
SELECT COALESCE(w.project, w.code) AS project,
       COUNT(*) AS prints,
       SUM(CASE WHEN w.status <> 'completed' THEN 1 ELSE 0 END) AS unfinished,
       round(SUM(COALESCE(w.time_min, 0)) / 60.0, 1) AS hours,
       round(SUM(COALESCE(w.grams, 0)), 1) AS grams,
       round(SUM(COALESCE(w.material_cost, 0)), 2) AS material_cost,
       round(SUM(COALESCE(w.energy_cost, 0)), 2) AS energy_cost,
       round(SUM(COALESCE(w.parts_cost, 0)), 2) AS parts_cost,
       round(SUM(COALESCE(w.material_cost, 0) + COALESCE(w.energy_cost, 0) + COALESCE(w.parts_cost, 0)), 2) AS cost,
       round(SUM(COALESCE(w.material_cost, 0) + COALESCE(w.energy_cost, 0) + COALESCE(w.parts_cost, 0))
             + SUM(CASE WHEN w.printer = (SELECT json_extract(value, '$.amortization.printer') FROM print3d_config WHERE key = 'print3d')
                         AND w.date >= (SELECT json_extract(value, '$.amortization.since') FROM print3d_config WHERE key = 'print3d')
                        THEN COALESCE(w.time_min, 0) ELSE 0 END) / 60.0
               * (SELECT json_extract(value, '$.amortization.rate_pln_h') FROM print3d_config WHERE key = 'print3d'), 2) AS cost_with_amortization,
       SUM(CASE WHEN w.status = 'completed' AND w.material_cost IS NULL THEN 1 ELSE 0 END) AS without_material_cost
FROM print3d_print w
GROUP BY COALESCE(w.project, w.code);

CREATE VIEW v_print3d_observations_open AS
SELECT o.*, w.code AS print_code
FROM print3d_observation o
LEFT JOIN print3d_print w ON w.id = o.print_id
WHERE o.status <> 'closed'
  AND (o.d_code IS NULL OR o.id = (SELECT MAX(o2.id) FROM print3d_observation o2 WHERE o2.d_code = o.d_code));

CREATE VIEW v_print3d_trick_uses AS
SELECT h.id, h.ts, h.code, p.name, h.version, h.event, h.result, h.project,
       h.print_id, w.code AS print_code, w.name AS print_name, w.date AS print_date,
       h.queue_id, q.code AS job_code, h.observation, h.description
FROM print3d_trick_history h
JOIN print3d_trick p ON p.code = h.code
LEFT JOIN print3d_print w ON w.id = h.print_id
LEFT JOIN print3d_queue q ON q.id = h.queue_id
WHERE h.event IN ('test','deployment');

CREATE VIEW v_print3d_tricks AS
SELECT p.code, p.name, p.kind, p.goals, p.status, p.version,
       (SELECT MAX(h.ts) FROM print3d_trick_history h
         WHERE h.code = p.code AND h.version = p.version AND h.event IN ('created','new_version')) AS version_since,
       p.problem, p.solution, p.parameters, p.limits, p.tested_on,
       p.implementation, p.files, p.gate, p.source, p.source_ref, p.replaced_by, p.tags,
       (SELECT COUNT(*) FROM print3d_trick_history h WHERE h.code = p.code AND h.event IN ('test','deployment')) AS uses,
       (SELECT COUNT(*) FROM print3d_trick_history h WHERE h.code = p.code AND h.event IN ('test','deployment') AND h.result = 'works') AS works,
       (SELECT COUNT(*) FROM print3d_trick_history h WHERE h.code = p.code AND h.event IN ('test','deployment') AND h.result IN ('partial','fails')) AS problems,
       (SELECT COUNT(*) FROM print3d_trick_history h WHERE h.code = p.code AND h.event IN ('test','deployment') AND h.result = 'works' AND h.version = p.version) AS works_in_current,
       (SELECT h.ts || ' ' || h.event FROM print3d_trick_history h WHERE h.code = p.code ORDER BY h.ts DESC, h.id DESC LIMIT 1) AS last_event,
       p.updated_at
FROM print3d_trick p;

CREATE VIEW v_print3d_stock AS
WITH anchor AS (
  SELECT r.code, r.id, r.ts, r.stock_g, r.certainty
  FROM print3d_filament_movement r
  WHERE r.kind = 'weighing'
    AND r.id = (SELECT r2.id FROM print3d_filament_movement r2
                WHERE r2.code = r.code AND r2.kind = 'weighing'
                ORDER BY r2.ts DESC, r2.id DESC LIMIT 1)
), after_anchor AS (
  SELECT r.code, SUM(COALESCE(r.delta_g, 0)) AS delta_g,
         MAX(CASE WHEN r.certainty <> 'exact' THEN 1 ELSE 0 END) AS uncertain
  FROM print3d_filament_movement r JOIN anchor k ON k.code = r.code
  WHERE r.kind <> 'weighing' AND (r.ts > k.ts OR (r.ts = k.ts AND r.id > k.id))
  GROUP BY r.code
), reserved AS (
  SELECT p.filament_code AS code, SUM(p.quantity) AS g
  FROM print3d_queue_need p JOIN print3d_queue q ON q.id = p.queue_id
  WHERE p.filament_code IS NOT NULL AND q.status IN ('queued','printing')
  GROUP BY p.filament_code
)
SELECT f.code, f.type, f.brand, f.line, f.line_class, f.color, f.color_group, f.pln_kg, f.role, f.favorite, f.location,
       CASE WHEN k.code IS NULL THEN NULL ELSE round(k.stock_g + COALESCE(after_anchor.delta_g, 0), 1) END AS stock_g,
       CASE WHEN k.code IS NULL THEN 'none'
            WHEN k.certainty <> 'exact' OR COALESCE(after_anchor.uncertain, 0) = 1 THEN 'approximate'
            ELSE 'exact' END AS certainty,
       COALESCE(reserved.g, 0) AS reserved_g,
       CASE WHEN k.code IS NULL THEN NULL ELSE round(k.stock_g + COALESCE(after_anchor.delta_g, 0) - COALESCE(reserved.g, 0), 1) END AS free_g,
       k.ts AS weighed_ts
FROM print3d_filament f
LEFT JOIN anchor k ON k.code = f.code
LEFT JOIN after_anchor ON after_anchor.code = f.code
LEFT JOIN reserved ON reserved.code = f.code;

CREATE VIEW v_print3d_stock_groups AS
SELECT g.id AS group_id, g.material, g.color_group, g.interchangeable_lines, g.min_g,
       COUNT(s.code) AS item_count,
       group_concat(s.code, ', ') AS items,
       COALESCE(SUM(s.stock_g), 0) AS stock_g,
       COALESCE(SUM(s.free_g), 0) AS free_g,
       COALESCE(MAX(CASE WHEN s.certainty <> 'exact' THEN 1 ELSE 0 END), 0) AS uncertain,
       CASE WHEN COALESCE(SUM(s.free_g), 0) < g.min_g THEN 1 ELSE 0 END AS below_threshold
FROM print3d_stock_group g
LEFT JOIN v_print3d_stock s
  ON s.type = g.material
 AND (g.color_group = '*' OR s.color_group = g.color_group)
 AND (g.interchangeable_lines = '*' OR instr(',' || g.interchangeable_lines || ',', ',' || s.line_class || ',') > 0)
WHERE g.active = 1
GROUP BY g.id;

CREATE VIEW v_print3d_shortages AS
SELECT 'queue_filament' AS kind, q.code AS job, p.filament_code AS item,
       p.quantity AS needed, s.free_g + CASE WHEN q.status = 'queued' THEN p.quantity ELSE 0 END AS available,
       s.certainty AS certainty, q.due_date AS due_date
FROM print3d_queue_need p
JOIN print3d_queue q ON q.id = p.queue_id
JOIN v_print3d_stock s ON s.code = p.filament_code
WHERE q.status IN ('ready_to_print','queued')
  AND (s.free_g IS NULL
       OR (q.status = 'ready_to_print' AND s.free_g < p.quantity)
       OR (q.status = 'queued' AND s.free_g < 0))
UNION ALL
SELECT 'queue_part', q.code, c.name || COALESCE(' ' || c.size, ''),
       p.quantity, c.stock, CASE WHEN c.stock IS NULL THEN 'none' WHEN c.unit = 'pct' THEN 'approximate' ELSE 'exact' END, q.due_date
FROM print3d_queue_need p
JOIN print3d_queue q ON q.id = p.queue_id
JOIN print3d_part c ON c.id = p.part_id
WHERE q.status IN ('ready_to_print','queued')
  AND (c.stock IS NULL OR c.stock < (SELECT SUM(p2.quantity) FROM print3d_queue_need p2 JOIN print3d_queue q2 ON q2.id = p2.queue_id
                                   WHERE p2.part_id = c.id AND q2.status IN ('ready_to_print','queued','printing')))
UNION ALL
SELECT 'group', NULL, z.material || ' ' || z.color_group, z.min_g, z.free_g,
       CASE WHEN z.uncertain = 1 THEN 'approximate' ELSE 'exact' END, NULL
FROM v_print3d_stock_groups z WHERE z.below_threshold = 1
UNION ALL
SELECT 'part', NULL, c.name || COALESCE(' ' || c.size, ''),
       COALESCE(c.min, CASE WHEN c.unit = 'pct' THEN (SELECT json_extract(value, '$.small_parts.min_pct') FROM print3d_config WHERE key = 'print3d') END),
       c.stock, CASE WHEN c.unit = 'pct' THEN 'approximate' ELSE 'exact' END, c.service_due
FROM print3d_part c
WHERE c.status IN ('in_stock','in_use','mounted') AND c.stock IS NOT NULL
  AND c.stock < COALESCE(c.min, CASE WHEN c.unit = 'pct' THEN (SELECT json_extract(value, '$.small_parts.min_pct') FROM print3d_config WHERE key = 'print3d') END);

CREATE TRIGGER print3d_journal_ad AFTER DELETE ON print3d_journal BEGIN INSERT INTO print3d_journal_fts(print3d_journal_fts, rowid, body, tags, step) VALUES ('delete', old.id, old.body, old.tags, old.step); END;

CREATE TRIGGER print3d_journal_ai AFTER INSERT ON print3d_journal BEGIN INSERT INTO print3d_journal_fts(rowid, body, tags, step) VALUES (new.id, new.body, new.tags, new.step); END;

CREATE TRIGGER print3d_journal_au AFTER UPDATE ON print3d_journal BEGIN INSERT INTO print3d_journal_fts(print3d_journal_fts, rowid, body, tags, step) VALUES ('delete', old.id, old.body, old.tags, old.step); INSERT INTO print3d_journal_fts(rowid, body, tags, step) VALUES (new.id, new.body, new.tags, new.step); END;

CREATE TRIGGER print3d_trick_history_card
AFTER INSERT ON print3d_trick_history
BEGIN
  UPDATE print3d_trick
     SET version = CASE WHEN NEW.event = 'new_version' THEN NEW.version ELSE version END,
         parameters = CASE WHEN NEW.event = 'new_version' AND NEW.parameters IS NOT NULL THEN NEW.parameters ELSE parameters END,
         status = COALESCE(NEW.status_after, status),
         updated_at = datetime('now')
   WHERE code = NEW.code;
END;

CREATE TRIGGER print3d_trick_history_version_check
BEFORE INSERT ON print3d_trick_history
BEGIN
  SELECT RAISE(ABORT, 'the trick does not exist')
   WHERE NOT EXISTS (SELECT 1 FROM print3d_trick WHERE code = NEW.code);
  SELECT RAISE(ABORT, 'new_version must be the next number')
   WHERE NEW.event = 'new_version'
     AND NEW.version <> (SELECT version FROM print3d_trick WHERE code = NEW.code) + 1;
  SELECT RAISE(ABORT, 'version is higher than the current one')
   WHERE NEW.event <> 'new_version'
     AND NEW.version > (SELECT version FROM print3d_trick WHERE code = NEW.code);
END;

INSERT INTO print3d_config (key, value, version, description) VALUES ('print3d',
'{"amortization":{"printer":"X2D","since":"2026-01-01","printer_price_pln":3000,"rate_pln_h":0.6},"small_parts":{"pcs_per_100_pct":100,"step_pct":5,"min_pct":20},"mass_estimate_factor":1.15,"verifier":{"min_h":4,"min_g":150}}',
1, 'EXAMPLE: replace the printer, date, price and rate with your own');
