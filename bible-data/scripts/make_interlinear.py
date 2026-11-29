#!/usr/bin/env python3
import argparse
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LAYERS = ["surface", "transliteration", "lemma", "strong", "morph", "gloss_en", "translation"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "db" / "bible.db"))
    ap.add_argument("--ref", required=True)
    ap.add_argument("--text", required=True)
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    conn = sqlite3.connect(args.db)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        f"SELECT * FROM units_analysis WHERE text_id=? AND ref_id=? ORDER BY token_seq",
        (args.text, args.ref),
    ).fetchall()
    if not rows:
        raise SystemExit(f"no units for {args.text} {args.ref}")
    out = Path(args.out) if args.out else ROOT / "derived" / f"interlinear_{args.ref.replace('.', '_')}_{args.text}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["layer"] + [f"tok{i+1}" for i in range(len(rows))])
        for layer in LAYERS:
            w.writerow([layer] + [r[layer] or "" for r in rows])
    print(f"interlinear table: {out} ({len(rows)} tokens)")
    print(" | ".join(r["surface"] or "" for r in rows))
    for layer in LAYERS[1:]:
        print(f"{layer:>15} | " + " | ".join((r[layer] or "") for r in rows))
    corr = conn.execute(
        "SELECT corr_type, text_a, ref_a, text_b, ref_b, detail FROM correspondences WHERE ref_a=? OR ref_b=?",
        (args.ref, args.ref),
    ).fetchall()
    print("--- parallel/correspondence rows ---")
    for c in corr:
        print("  ", c["corr_type"], c["text_a"], c["ref_a"], "<->", c["text_b"], c["ref_b"])
        print("     ", (c["detail"] or "")[:160])
    conn.close()


if __name__ == "__main__":
    main()
