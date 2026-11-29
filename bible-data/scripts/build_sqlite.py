#!/usr/bin/env python3
import argparse
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schema"
DERIVED = ROOT / "derived"

TABLES = ["canons", "books", "texts", "references", "units_analysis", "correspondences", "lexicon", "morphology_codes"]


def load_csv(conn: sqlite3.Connection, table: str, path: Path) -> int:
    with open(path, encoding="utf-8-sig") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        cols = [c for c in header]
        placeholders = ",".join("?" for _ in cols)
        sql = f'INSERT OR REPLACE INTO "{table}" ({",".join(chr(34)+c+chr(34) for c in cols)}) VALUES ({placeholders})'
        n = 0
        for row in reader:
            row = (row + [""] * len(cols))[: len(cols)]
            conn.execute(sql, row)
            n += 1
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "db" / "bible.db"))
    args = ap.parse_args()
    db = Path(args.db)
    db.parent.mkdir(parents=True, exist_ok=True)
    if db.exists():
        db.unlink()
    conn = sqlite3.connect(db)
    conn.executescript((SCHEMA / "schema.sql").read_text(encoding="utf-8"))
    conn.execute("PRAGMA journal_mode=WAL")
    for table in TABLES:
        total = 0
        for base in (SCHEMA, DERIVED):
            for path in sorted(base.glob(f"{table}*.csv")):
                if path.name == f"{table}.csv" or path.name.startswith(f"{table}_"):
                    total += load_csv(conn, table, path)
        conn.commit()
        print(f"{table}: {total} rows loaded")
    violations = conn.execute("PRAGMA foreign_key_check").fetchall()
    print(f"foreign_key_check violations: {len(violations)}")
    for t in TABLES:
        print(f'  count {t} = {conn.execute(f"SELECT COUNT(*) FROM \"{t}\"").fetchone()[0]}')
    print("--- sanity: TAGNT John.1.1 ---")
    for row in conn.execute(
        "SELECT token_seq, surface, transliteration, lemma, strong, morph, gloss_en, translation FROM units_analysis WHERE text_id='TAGNT' AND ref_id='John.1.1' ORDER BY token_seq"
    ):
        print("  ", row)
    print("--- sanity: correspondences for John.1.1 ---")
    for row in conn.execute(
        "SELECT corr_id, corr_type, text_a, ref_a, text_b, ref_b FROM correspondences WHERE ref_a='John.1.1' OR ref_b='John.1.1'"
    ):
        print("  ", row)
    print("--- sanity: lexicon G0746 ---")
    print("  ", conn.execute("SELECT strong, headword, gloss_en, definition FROM lexicon WHERE strong='G0746'").fetchone())
    conn.close()
    print(f"db written: {db} ({db.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
