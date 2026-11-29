#!/usr/bin/env python3
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SBLGNT = ROOT / "data" / "sblgnt" / "64-Jn-morphgnt.txt"
if not SBLGNT.exists():
    SBLGNT = Path("/workspace/github__morphgnt__sblgnt/64-Jn-morphgnt.txt")
OUT = ROOT / "derived"
OUT.mkdir(exist_ok=True)

UA_FIELDS = ["ua_id", "text_id", "ref_id", "token_seq", "surface", "lemma", "pos", "morph", "strong", "gloss_en", "gloss_fr", "translation", "transliteration", "phonetic", "notes"]
REF_FIELDS = ["ref_id", "book_id", "chapter", "verse", "subverse", "osis_ref", "usfm_marker", "vref", "versification", "notes"]

BOOKS2 = {"04": "John", "01": "Matt", "02": "Mark", "03": "Luke"}


def main() -> None:
    ua_rows, ref_rows, seen = [], [], set()
    seq_by_verse = {}
    for line in SBLGNT.read_text(encoding="utf-8").splitlines():
        f = line.split()
        if len(f) < 5 or len(f[0]) != 6 or not f[0].isdigit():
            continue
        book = BOOKS2.get(f[0][:2], f[0][:2])
        ch, verse = int(f[0][2:4]), int(f[0][4:6])
        if book != "John" or ch != 1 or verse > 5:
            continue
        ref_id = f"{book}.{ch}.{verse}"
        seq = seq_by_verse.get(ref_id, 0) + 1
        seq_by_verse[ref_id] = seq
        pos = f[1][:1] if f[1] else ""
        morph = f[2] if len(f) > 2 else ""
        surface = f[3]
        lemma = f[-1] if len(f) >= 7 else (f[6] if len(f) > 6 else surface)
        ua_rows.append([f"SBLGNT:{ref_id}:{seq:02d}", "SBLGNT", ref_id, seq, surface, lemma, pos, morph, "", "", "", "", "", "", "Robinson parsing code"])
        if ref_id not in seen:
            seen.add(ref_id)
            ref_rows.append([ref_id, "JHN", ch, verse, "", ref_id, f"\\c {ch} \\v {verse}", f"John {ch}:{verse}", "eng-standard", ""])
    with open(OUT / "units_analysis_sblgnt.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(UA_FIELDS)
        w.writerows(ua_rows)
    with open(OUT / "references_sblgnt.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(REF_FIELDS)
        w.writerows(ref_rows)
    print(f"SBLGNT: {len(ua_rows)} UA rows, {len(ref_rows)} refs")


if __name__ == "__main__":
    main()
