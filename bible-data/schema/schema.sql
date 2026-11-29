PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS canons (
  canon_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  tradition TEXT,
  n_books INTEGER,
  description TEXT
);

CREATE TABLE IF NOT EXISTS books (
  book_id TEXT PRIMARY KEY,
  osis_id TEXT NOT NULL UNIQUE,
  name_en TEXT NOT NULL,
  name_fr TEXT,
  testament TEXT,
  canon_id TEXT REFERENCES canons(canon_id),
  ord_in_canon INTEGER,
  chapters INTEGER
);

CREATE TABLE IF NOT EXISTS texts (
  text_id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  short_title TEXT,
  language TEXT,
  script TEXT,
  direction TEXT,
  format TEXT,
  license TEXT,
  redistributable TEXT,
  source_url TEXT,
  sword_name TEXT,
  notes TEXT
);

CREATE TABLE IF NOT EXISTS "references" (
  ref_id TEXT PRIMARY KEY,
  book_id TEXT REFERENCES books(book_id),
  chapter INTEGER,
  verse INTEGER,
  subverse TEXT,
  osis_ref TEXT,
  usfm_marker TEXT,
  vref TEXT,
  versification TEXT,
  notes TEXT
);

CREATE TABLE IF NOT EXISTS units_analysis (
  ua_id TEXT PRIMARY KEY,
  text_id TEXT REFERENCES texts(text_id),
  ref_id TEXT REFERENCES "references"(ref_id),
  token_seq INTEGER,
  surface TEXT,
  lemma TEXT,
  pos TEXT,
  morph TEXT,
  strong TEXT,
  gloss_en TEXT,
  gloss_fr TEXT,
  translation TEXT,
  transliteration TEXT,
  phonetic TEXT,
  notes TEXT
);

CREATE TABLE IF NOT EXISTS correspondences (
  corr_id TEXT PRIMARY KEY,
  corr_type TEXT,
  text_a TEXT,
  ref_a TEXT,
  ua_a TEXT,
  text_b TEXT,
  ref_b TEXT,
  ua_b TEXT,
  detail TEXT,
  confidence REAL,
  source TEXT
);

CREATE TABLE IF NOT EXISTS lexicon (
  strong TEXT PRIMARY KEY,
  lex_id TEXT,
  language TEXT,
  headword TEXT,
  gloss_en TEXT,
  gloss_fr TEXT,
  pos_morph TEXT,
  definition TEXT,
  source TEXT
);

CREATE TABLE IF NOT EXISTS morphology_codes (
  code TEXT NOT NULL,
  language TEXT NOT NULL,
  domain TEXT,
  expansion TEXT,
  source TEXT,
  PRIMARY KEY (code, language)
);

CREATE INDEX IF NOT EXISTS idx_ua_text_ref ON units_analysis(text_id, ref_id);
CREATE INDEX IF NOT EXISTS idx_ua_strong ON units_analysis(strong);
CREATE INDEX IF NOT EXISTS idx_ua_lemma ON units_analysis(lemma);
CREATE INDEX IF NOT EXISTS idx_corr_a ON correspondences(text_a, ref_a);
CREATE INDEX IF NOT EXISTS idx_corr_b ON correspondences(text_b, ref_b);
CREATE INDEX IF NOT EXISTS idx_ref_book ON "references"(book_id, chapter, verse);
