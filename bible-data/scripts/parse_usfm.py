#!/usr/bin/env python3
import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from books_data import BOOKS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "derived"
OUT.mkdir(exist_ok=True)

UA_FIELDS = ["ua_id", "text_id", "ref_id", "token_seq", "surface", "lemma", "pos", "morph", "strong", "gloss_en", "gloss_fr", "translation", "transliteration", "phonetic", "notes"]
REF_FIELDS = ["ref_id", "book_id", "chapter", "verse", "subverse", "osis_ref", "usfm_marker", "vref", "versification", "notes"]

USFM_BOOK_TO_OSIS = {u: o for u, o, *_ in BOOKS}
MARKER = re.compile(r"^\\([a-zA-Z0-9]+)\s*(.*)$")
TOKEN = re.compile(r"\S+")


def clean(text: str) -> str:
    text = re.sub(r"\\[a-zA-Z0-9+*]+\*", "", text)
    text = re.sub(r"\\[a-zA-Z0-9+*]+\s", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def book_id_for(osis: str) -> str:
    for usfm, o, *_ in BOOKS:
        if o == osis:
            return usfm
    return osis


def parse_file(path: Path, text_id: str, max_verses: int) -> tuple[list, list]:
    ua_rows, ref_rows = [], []
    book, chapter, verse, buf = None, None, None, []
    count = 0

    def flush_verse():
        nonlocal verse, buf, count
        if book and chapter and verse and buf:
            text = clean(" ".join(buf))
            ref_id = f"{USFM_BOOK_TO_OSIS.get(book, book)}.{chapter}.{verse}"
            if count < max_verses:
                ref_rows.append([ref_id, book, chapter, verse, "", ref_id, f"\\c {chapter} \\v {verse}", f"{ref_id}", "eng-standard", text[:200]])
                for seq, tok in enumerate(TOKEN.findall(text), start=1):
                    ua_rows.append([f"{text_id}:{ref_id}:{seq:02d}", text_id, ref_id, seq, tok, "", "", "", "", "", "", "", "", "", ""])
                count += 1
        buf.clear()

    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        m = MARKER.match(raw)
        if not m:
            if verse is not None:
                buf.append(raw.strip())
            continue
        tag, rest = m.group(1), m.group(2)
        if tag == "id":
            flush_verse()
            book = rest.split()[0] if rest else None
            chapter = verse = None
        elif tag == "c":
            flush_verse()
            chapter = int(rest.strip()) if rest.strip().isdigit() else None
            verse = None
        elif tag == "v":
            flush_verse()
            parts = rest.split(None, 1)
            verse = parts[0] if parts else None
            buf.append(parts[1] if len(parts) > 1 else "")
        elif tag in ("p", "q1", "q2", "m", "nb", "b", "d", "sp", "s1", "r", "mt1", "mt2", "ms", "mr", "sr", "h", "toc1", "toc2", "toc3"):
            if tag in ("p", "m", "q1", "q2", "nb", "b", "d", "sp", "s1") and verse is not None:
                buf.append(rest)
    flush_verse()
    return ua_rows, ref_rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("usfm", nargs="+")
    ap.add_argument("--text-id", required=True)
    ap.add_argument("--max-verses", type=int, default=10)
    args = ap.parse_args()
    ua_rows, ref_rows = [], []
    for f in args.usfm:
        u, r = parse_file(Path(f), args.text_id, args.max_verses)
        ua_rows += u
        ref_rows += r
    stem = Path(args.usfm[0]).stem
    with open(OUT / f"units_analysis_usfm_{stem}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(UA_FIELDS)
        w.writerows(ua_rows)
    with open(OUT / f"references_usfm_{stem}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(REF_FIELDS)
        w.writerows(ref_rows)
    print(f"USFM {stem}: {len(ua_rows)} UA rows, {len(ref_rows)} refs (text_id={args.text_id})")


if __name__ == "__main__":
    main()
