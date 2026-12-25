-- Schema of the D1 database `deal-scanner`. Run once: npx wrangler d1 execute deal-scanner --remote --file schema.sql
CREATE TABLE listings (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  source TEXT NOT NULL,              -- allegro, ceneo, olx
  offer_id TEXT NOT NULL,
  category TEXT NOT NULL,
  title TEXT, url TEXT,
  price_pln REAL, price_with_delivery_pln REAL,
  condition TEXT, seller TEXT, location TEXT,
  sponsored INTEGER DEFAULT 0,
  kit_type TEXT,                     -- candidate type or 'other'
  model TEXT,
  attrs TEXT CHECK (attrs IS NULL OR json_valid(attrs)), -- category-specific attributes, JSON
  scam_score INTEGER DEFAULT 0, scam_flags TEXT,
  verdict TEXT,                      -- strong, good, ok, low, ignore, suspect
  status TEXT NOT NULL DEFAULT 'active', -- active, gone
  first_seen TEXT NOT NULL, last_seen TEXT NOT NULL, disappeared_at TEXT,
  UNIQUE (source, offer_id)
);
CREATE TABLE price_history (id INTEGER PRIMARY KEY AUTOINCREMENT, listing_id INTEGER NOT NULL REFERENCES listings(id), scanned_at TEXT NOT NULL, price_pln REAL, price_with_delivery_pln REAL);
CREATE TABLE scans (id INTEGER PRIMARY KEY AUTOINCREMENT, started_at TEXT NOT NULL, source TEXT NOT NULL, category TEXT NOT NULL, items_count INTEGER, new_count INTEGER, cost_usd REAL, status TEXT, notes TEXT);
CREATE TABLE thresholds (id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT NOT NULL, kit_type TEXT NOT NULL, condition TEXT NOT NULL, good_pln REAL, strong_pln REAL, scam_flag_pln REAL, note TEXT, UNIQUE (category, kit_type, condition));
CREATE TABLE alerts (id INTEGER PRIMARY KEY AUTOINCREMENT, listing_id INTEGER NOT NULL REFERENCES listings(id), level TEXT NOT NULL, price_pln REAL, sent_at TEXT NOT NULL, UNIQUE (listing_id, level));
CREATE TABLE watchlist (id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT NOT NULL, source TEXT NOT NULL, offer_id TEXT NOT NULL, label TEXT, note TEXT, ref_price_pln REAL, added_at TEXT DEFAULT (datetime('now')), active INTEGER DEFAULT 1, UNIQUE (category, source, offer_id));
