#!/usr/bin/env python3
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "stepbible"
OUT = ROOT / "derived"
OUT.mkdir(exist_ok=True)

LEX_FIELDS = ["strong", "lex_id", "language", "headword", "gloss_en", "gloss_fr", "pos_morph", "definition", "source"]
MORPH_FIELDS = ["code", "language", "domain", "expansion", "source"]
UA_FIELDS = ["ua_id", "text_id", "ref_id", "token_seq", "surface", "lemma", "pos", "morph", "strong", "gloss_en", "gloss_fr", "translation", "transliteration", "phonetic", "notes"]

HTML = re.compile(r"<[^>]+>")


def wanted_strongs() -> set:
    wanted = set()
    for name in ("units_analysis_stepbible.csv", "units_analysis_sblgnt.csv"):
        p = OUT / name
        if not p.exists():
            continue
        with open(p, encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                for s in (row.get("strong") or "").split("/"):
                    s = s.strip()
                    if re.match(r"^[HG]\d+", s):
                        wanted.add(s)
    return wanted


def strip_html(s: str) -> str:
    return HTML.sub(" ", s or "").strip()[:500]


def parse_lexicon(path: Path, lang: str, wanted: set, source: str) -> list:
    rows = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        f = line.split("\t")
        if not f or f[0] not in wanted:
            continue
        headword = f[3] if len(f) > 3 else ""
        gloss = f[4] if len(f) > 4 else ""
        morph = f[5] if len(f) > 5 else ""
        definition = strip_html(f[7]) if len(f) > 7 else ""
        lex_id = f[2] if len(f) > 2 else f[0]
        rows.append([f[0], lex_id, lang, headword, gloss, "", morph, definition, source])
    return rows


def parse_morph(path: Path, lang: str, source: str, limit: int = 60) -> list:
    rows, n = [], 0
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        f = line.split("\t")
        if len(f) >= 2 and re.match(r"^[A-Z]-", f[0]) and "Function=" in f[1]:
            rows.append([f[0], lang, "full", f[1], source])
            n += 1
            if n >= limit:
                break
    return rows


def main() -> None:
    wanted = wanted_strongs()
    print(f"strongs wanted: {len(wanted)}")
    lex = []
    lex += parse_lexicon(DATA / "TBESG - Translators Brief lexicon of Extended Strongs for Greek - STEPBible.org CC BY.txt", "grc", {s for s in wanted if s.startswith("G")}, "TBESG")
    lex += parse_lexicon(DATA / "TBESH - Translators Brief lexicon of Extended Strongs for Hebrew - STEPBible.org CC BY.txt", "hbo", {s for s in wanted if s.startswith("H")}, "TBESH")
    morph = []
    morph += parse_morph(DATA / "TEGMC - Translators Expansion of Greek Morphhology Codes - STEPBible.org CC BY.txt", "grc", "TEGMC")
    morph += parse_morph(DATA / "TEHMC - Translators Expansion of Hebrew Morphology Codes - STEPBible.org CC BY.txt", "hbo", "TEHMC")
    with open(OUT / "lexicon_derived.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(LEX_FIELDS)
        w.writerows(lex)
    with open(OUT / "morphology_codes_derived.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(MORPH_FIELDS)
        w.writerows(morph)
    print(f"lexicon: {len(lex)} rows; morphology_codes: {len(morph)} rows")


if __name__ == "__main__":
    main()
