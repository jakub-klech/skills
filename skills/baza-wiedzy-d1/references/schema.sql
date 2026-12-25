-- Schemat bazy D1 `kb`. Wykonaj raz: npx wrangler d1 execute kb --remote --file schema.sql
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
  tags TEXT,                         -- po przecinku
  source TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX idx_docs_project ON docs(project_id);
CREATE VIRTUAL TABLE docs_fts USING fts5(title, body, tags, content='docs', content_rowid='id', tokenize='unicode61 remove_diacritics 2');
CREATE TRIGGER docs_ai AFTER INSERT ON docs BEGIN INSERT INTO docs_fts(rowid, title, body, tags) VALUES (new.id, new.title, new.body, new.tags); END;
CREATE TRIGGER docs_ad AFTER DELETE ON docs BEGIN INSERT INTO docs_fts(docs_fts, rowid, title, body, tags) VALUES ('delete', old.id, old.title, old.body, old.tags); END;
CREATE TRIGGER docs_au AFTER UPDATE ON docs BEGIN INSERT INTO docs_fts(docs_fts, rowid, title, body, tags) VALUES ('delete', old.id, old.title, old.body, old.tags); INSERT INTO docs_fts(rowid, title, body, tags) VALUES (new.id, new.title, new.body, new.tags); END;

CREATE TABLE dziennik (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL REFERENCES projects(slug),
  ts TEXT NOT NULL,                  -- czas zdarzenia, lokalny, RRRR-MM-DD GG:MM
  tresc TEXT NOT NULL,
  tags TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX idx_dziennik_slug ON dziennik(slug, ts);

CREATE TABLE stan_projektu (
  slug TEXT PRIMARY KEY REFERENCES projects(slug),
  faza TEXT NOT NULL CHECK (faza IN ('aktywny','uspiony','archiwum')),
  stan TEXT NOT NULL CHECK (length(stan) <= 800),
  w_toku TEXT CHECK (length(w_toku) <= 800),
  blokery TEXT CHECK (length(blokery) <= 400),
  potrzebuje TEXT CHECK (length(potrzebuje) <= 400),
  wersja INTEGER NOT NULL DEFAULT 1,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE stan_projektu_historia (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL, wersja INTEGER NOT NULL,
  faza TEXT, stan TEXT, w_toku TEXT, blokery TEXT, potrzebuje TEXT, updated_at TEXT
);
CREATE TRIGGER stan_projektu_au AFTER UPDATE ON stan_projektu BEGIN INSERT INTO stan_projektu_historia(slug, wersja, faza, stan, w_toku, blokery, potrzebuje, updated_at) VALUES (old.slug, old.wersja, old.faza, old.stan, old.w_toku, old.blokery, old.potrzebuje, old.updated_at); END;

CREATE TABLE stan_zmiany (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL REFERENCES projects(slug),
  ts TEXT NOT NULL DEFAULT (datetime('now')),
  tresc TEXT NOT NULL CHECK (length(tresc) <= 300),
  dotyczy TEXT NOT NULL DEFAULT '*',
  waga TEXT NOT NULL DEFAULT 'info' CHECK (waga IN ('info','wazne','kontrakt'))
);
