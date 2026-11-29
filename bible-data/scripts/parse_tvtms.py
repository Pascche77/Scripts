#!/usr/bin/env python3
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from books_data import STEP_ABBR_TO_OSIS, BOOKS

ROOT = Path(__file__).resolve().parent.parent
TVTMS = ROOT / "data" / "stepbible" / "TVTMS - Translators Versification Traditions with Methodology for Standardisation for Eng+Heb+Lat+Grk+Others - STEPBible.org CC BY.txt"
OUT = ROOT / "derived"
OUT.mkdir(exist_ok=True)

CORR_FIELDS = ["corr_id", "corr_type", "text_a", "ref_a", "ua_a", "text_b", "ref_b", "ua_b", "detail", "confidence", "source"]
REF_FIELDS = ["ref_id", "book_id", "chapter", "verse", "subverse", "osis_ref", "usfm_marker", "vref", "versification", "notes"]

ROW = re.compile(r"^([A-Za-z]{3})\.(\d+):(\d+)([!a-z]*)\t")


def book_id_for(osis: str) -> str:
    for usfm, o, *_ in BOOKS:
        if o == osis:
            return usfm
    return osis


def ref_id_of(abbr: str, ch: int, verse: int, sub: str) -> str:
    osis = STEP_ABBR_TO_OSIS.get(abbr, abbr)
    sub = sub.lstrip("!")
    return f"{osis}.{ch}.{verse}" + (f"!{sub}" if sub else "")


def main() -> None:
    corr_rows, ref_rows, seen = [], [], set()
    n = 0
    for line in TVTMS.read_text(encoding="utf-8-sig").splitlines():
        m = ROW.match(line)
        if not m:
            continue
        cells = line.split("\t")
        cols = [c.strip() for c in cells if c.strip()]
        if len(cols) < 2:
            continue
        ra = ref_id_of(m.group(1), int(m.group(2)), int(m.group(3)), m.group(4))
        diff = next((c for c in cols[1:] if c != cols[0]), None)
        if diff is None:
            continue
        n += 1
        if n > 25:
            break
        bm = re.match(r"([A-Za-z]{3})\.(\d+):(\d+)([!a-z-]*)", diff)
        rb = ref_id_of(bm.group(1), int(bm.group(2)), int(bm.group(3)), bm.group(4)) if bm else diff
        corr_rows.append([f"vs{n:03d}", "versification", "eng-standard", ra, "", "source-tradition", rb, "", " | ".join(cols), 1.0, "STEPBible TVTMS"])
        for rid in (ra, rb):
            if rid not in seen:
                seen.add(rid)
                mm = re.match(r"([A-Za-z0-9]+)\.(\d+)\.(\d+)(?:!([a-z]))?", rid)
                osis = mm.group(1)
                ref_rows.append([rid, book_id_for(osis), int(mm.group(2)), int(mm.group(3)), mm.group(4) or "", rid, "", "", "eng-standard", "TVTMS mapping"])
    with open(OUT / "correspondences_tvtms.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(CORR_FIELDS)
        w.writerows(corr_rows)
    with open(OUT / "references_tvtms.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(REF_FIELDS)
        w.writerows(ref_rows)
    print(f"TVTMS: {len(corr_rows)} correspondences, {len(ref_rows)} refs")


if __name__ == "__main__":
    main()
