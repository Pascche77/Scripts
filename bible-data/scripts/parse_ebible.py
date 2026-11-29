#!/usr/bin/env python3
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from books_data import BOOKS

ROOT = Path(__file__).resolve().parent.parent
EB = ROOT / "data" / "ebible"
OUT = ROOT / "derived"
OUT.mkdir(exist_ok=True)

UA_FIELDS = ["ua_id", "text_id", "ref_id", "token_seq", "surface", "lemma", "pos", "morph", "strong", "gloss_en", "gloss_fr", "translation", "transliteration", "phonetic", "notes"]
REF_FIELDS = ["ref_id", "book_id", "chapter", "verse", "subverse", "osis_ref", "usfm_marker", "vref", "versification", "notes"]
TEXT_FIELDS = ["text_id", "title", "short_title", "language", "script", "direction", "format", "license", "redistributable", "source_url", "sword_name", "notes"]
CORR_FIELDS = ["corr_id", "corr_type", "text_a", "ref_a", "ua_a", "text_b", "ref_b", "ua_b", "detail", "confidence", "source"]

WANTED = {
    "fra-fraLSG": ("fraLSG", "corpus/fra-fraLSG.txt", "Au commencement était la Parole", True),
    "eng-eng_kjv2006": ("engKJV2006", "corpus/eng-eng_kjv2006.txt", "In the beginning was the Word", True),
    "grc-grc_tisch": ("grcTisch", "corpus/grc-grc_tisch.txt", "Ἐν ἀρχῇ ἦν ὁ λόγος", False),
}

TOKEN = re.compile(r"\S+")


def book_id_for(osis: str) -> str:
    for usfm, o, *_ in BOOKS:
        if o == osis:
            return usfm
    return osis


def load_translations() -> dict:
    meta = {}
    with open(EB / "metadata" / "translations.csv", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            meta[row["translationId"]] = row
    return meta


def find_line(lines: list, anchor: str) -> int:
    for i, line in enumerate(lines):
        if anchor in line:
            return i
    raise SystemExit(f"anchor not found: {anchor}")


def main() -> None:
    meta = load_translations()
    texts_rows, ua_rows, ref_rows, corr_rows = [], [], [], []
    verse_texts = {}
    for tid, (text_id, rel, anchor, with_ot) in WANTED.items():
        path = EB / rel
        if not path.exists():
            print(f"missing {path}, skip")
            continue
        m = meta.get(tid, {})
        texts_rows.append([text_id, m.get("title", tid), m.get("shortTitle", text_id), m.get("languageCode", ""), m.get("script", ""), m.get("textDirection", "ltr"), "corpus txt (verse per line, unified 41899-line index) + USFM zip", f"see data/ebible/metadata/licenses/{tid}-copr.htm", m.get("Redistributable", ""), f"https://ebible.org/Scriptures/{tid}_usfm.zip", m.get("swordName", ""), "eBible.org corpus via BibleNLP/ebible"])
        lines = path.read_text(encoding="utf-8").splitlines()
        j1 = find_line(lines, anchor)
        samples = []
        if with_ot:
            samples += [("Gen", 1, v, i) for i, v in enumerate(range(1, 4))]
        samples += [("John", 1, v, j1 + v - 1) for v in range(1, 6)]
        for osis, ch, verse, idx in samples:
            if idx >= len(lines):
                continue
            ref_id = f"{osis}.{ch}.{verse}"
            text = lines[idx].strip()
            if not text:
                continue
            verse_texts[(text_id, ref_id)] = text
            ref_rows.append([ref_id, book_id_for(osis), ch, verse, "", ref_id, f"\\c {ch} \\v {verse}", f"{osis} {ch}:{verse}", "eng-standard", text[:200]])
            for seq, tok in enumerate(TOKEN.findall(text), start=1):
                ua_rows.append([f"{text_id}:{ref_id}:{seq:02d}", text_id, ref_id, seq, tok, "", "", "", "", "", "", "", "", "", ""])
        print(f"{text_id}: John.1.1 at line {j1 + 1}, sampled {len(samples)} verses from {rel}")

    pairs = [
        ("fraLSG", "Gen.1.1", "engKJV2006", "Gen.1.1"),
        ("fraLSG", "Gen.1.1", "TAHOT", "Gen.1.1"),
        ("fraLSG", "John.1.1", "engKJV2006", "John.1.1"),
        ("fraLSG", "John.1.1", "grcTisch", "John.1.1"),
        ("fraLSG", "John.1.1", "TAGNT", "John.1.1"),
        ("engKJV2006", "John.1.1", "SBLGNT", "John.1.1"),
    ]
    n = 0
    for ta, ra, tb, rb in pairs:
        n += 1
        da = verse_texts.get((ta, ra), "(original-language units, see units_analysis)")
        db = verse_texts.get((tb, rb), "(original-language units, see units_analysis)")
        corr_rows.append([f"pv{n:03d}", "parallel_verse", ta, ra, "", tb, rb, "", f"{ta}: {da} || {tb}: {db}", 1.0, "BibleNLP/ebible unified corpus index + STEPBible/SBLGNT"])

    def write(name, fields, rows):
        with open(OUT / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(fields)
            w.writerows(rows)
        print(f"wrote {OUT / name}: {len(rows)} rows")

    write("units_analysis_ebible.csv", UA_FIELDS, ua_rows)
    write("references_ebible.csv", REF_FIELDS, ref_rows)
    write("texts_ebible.csv", TEXT_FIELDS, texts_rows)
    write("correspondences_ebible.csv", CORR_FIELDS, corr_rows)
    for (t, r), v in sorted(verse_texts.items()):
        print(f"  {t} {r}: {v[:90]}")


if __name__ == "__main__":
    main()
