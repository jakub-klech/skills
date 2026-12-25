-- Schema of the D1 database `kb`. Run once: npx wrangler d1 execute kb --remote --file schema.sql
CREATE TABLE projects (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  description TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE docs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  body TEXT NOT NULL,                -- markdown
  tags TEXT,                         -- comma separated
  source TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX idx_docs_project ON docs(project_id);
CREATE VIRTUAL TABLE docs_fts USING fts5(title, body, tags, content='docs', content_rowid='id', tokenize='unicode61 remove_diacritics 2');
CREATE TRIGGER docs_ai AFTER INSERT ON docs BEGIN INSERT INTO docs_fts(rowid, title, body, tags) VALUES (new.id, new.title, new.body, new.tags); END;
CREATE TRIGGER docs_ad AFTER DELETE ON docs BEGIN INSERT INTO docs_fts(docs_fts, rowid, title, body, tags) VALUES ('delete', old.id, old.title, old.body, old.tags); END;
CREATE TRIGGER docs_au AFTER UPDATE ON docs BEGIN INSERT INTO docs_fts(docs_fts, rowid, title, body, tags) VALUES ('delete', old.id, old.title, old.body, old.tags); INSERT INTO docs_fts(rowid, title, body, tags) VALUES (new.id, new.title, new.body, new.tags); END;

CREATE TABLE journal (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL REFERENCES projects(slug),
  ts TEXT NOT NULL,                  -- event time, local, YYYY-MM-DD HH:MM
  body TEXT NOT NULL,
  tags TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX idx_journal_slug ON journal(slug, ts);

CREATE TABLE project_state (
  slug TEXT PRIMARY KEY REFERENCES projects(slug),
  phase TEXT NOT NULL CHECK (phase IN ('active','dormant','archived')),
  summary TEXT NOT NULL CHECK (length(summary) <= 800),
  in_progress TEXT CHECK (length(in_progress) <= 800),
  blockers TEXT CHECK (length(blockers) <= 400),
  needs TEXT CHECK (length(needs) <= 400),
  version INTEGER NOT NULL DEFAULT 1,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE project_state_history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL, version INTEGER NOT NULL,
  phase TEXT, summary TEXT, in_progress TEXT, blockers TEXT, needs TEXT, updated_at TEXT
);
CREATE TRIGGER project_state_au AFTER UPDATE ON project_state BEGIN INSERT INTO project_state_history(slug, version, phase, summary, in_progress, blockers, needs, updated_at) VALUES (old.slug, old.version, old.phase, old.summary, old.in_progress, old.blockers, old.needs, old.updated_at); END;

CREATE TABLE project_changes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL REFERENCES projects(slug),
  ts TEXT NOT NULL DEFAULT (datetime('now')),
  body TEXT NOT NULL CHECK (length(body) <= 300),
  affects TEXT NOT NULL DEFAULT '*',
  weight TEXT NOT NULL DEFAULT 'info' CHECK (weight IN ('info','important','contract'))
);
