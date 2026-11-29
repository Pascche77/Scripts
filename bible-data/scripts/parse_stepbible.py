#!/usr/bin/env python3
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from books_data import STEP_ABBR_TO_OSIS

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "stepbible"
OUT = ROOT / "derived"
OUT.mkdir(exist_ok=True)

TAGNT = DATA / "TAGNT Mat-Jhn - Translators Amalgamated Greek NT - STEPBible.org CC-BY.txt"
TAHOT = DATA / "TAHOT Gen-Deu - Translators Amalgamated Hebrew OT - STEPBible.org CC BY.txt"

UA_FIELDS = ["ua_id", "text_id", "ref_id", "token_seq", "surface", "lemma", "pos", "morph", "strong", "gloss_en", "gloss_fr", "translation", "transliteration", "phonetic", "notes"]
REF_FIELDS = ["ref_id", "book_id", "chapter", "verse", "subverse", "osis_ref", "usfm_marker", "vref", "versification", "notes"]

KEEP_NT = {("John", 1, v) for v in range(1, 6)}
KEEP_OT = {("Gen", 1, v) for v in range(1, 4)}


def osis_from_step(abbr: str) -> str:
    return STEP_ABBR_TO_OSIS.get(abbr, abbr)


def parse_tagngt() -> tuple[list, list]:
    ua_rows, ref_rows, seen_refs = [], [], set()
    pat = re.compile(r"^([A-Za-z0-9]{3})\.(\d+)\.(\d+)#(\d+)(=[A-Z]+)?\t")
    for line in TAGNT.read_text(encoding="utf-8-sig").splitlines():
        m = pat.match(line)
        if not m:
            continue
        book = osis_from_step(m.group(1))
        ch, verse = int(m.group(2)), int(m.group(3))
        if (book, ch, verse) not in KEEP_NT:
            continue
        f = line.split("\t")
        seq = int(m.group(4))
        ref_id = f"{book}.{ch}.{verse}"
        word = f[1] if len(f) > 1 else ""
        surface, translit = word, ""
        if " (" in word:
            surface, rest = word.split(" (", 1)
            translit = rest.rstrip(")")
        gloss = f[2] if len(f) > 2 else ""
        strong, morph = "", ""
        if len(f) > 3 and "=" in f[3]:
            strong, morph = f[3].split("=", 1)
        lemma = ""
        if len(f) > 4 and "=" in f[4]:
            lemma = f[4].split("=", 1)[0]
        translation = f[9] if len(f) > 9 else ""
        ua_rows.append([f"TAGNT:{ref_id}:{seq:02d}", "TAGNT", ref_id, seq, surface, lemma, morph[:1], morph, strong, gloss, "", translation, translit, "", ""])
        if ref_id not in seen_refs:
            seen_refs.add(ref_id)
            ref_rows.append([ref_id, "JHN", ch, verse, "", ref_id, f"\\c {ch} \\v {verse}", f"John {ch}:{verse}", "eng-standard", ""])
    return ua_rows, ref_rows


def parse_tahot() -> tuple[list, list]:
    ua_rows, ref_rows = [], []
    cur_ref, cur_words, cur_trans, cur_gram = None, [], [], []

    def flush():
        nonlocal cur_ref, cur_words, cur_trans, cur_gram
        if cur_ref is None:
            return
        book, ch, verse = cur_ref
        ref_id = f"{book}.{ch}.{verse}"
        if (book, ch, verse) in KEEP_OT:
            ref_rows.append([ref_id, "GEN", ch, verse, "", ref_id, f"\\c {ch} \\v {verse}", f"Genesis {ch}:{verse}", "eng-standard", ""])
            for i, cell in enumerate(cur_words):
                cell = cell.strip()
                if not cell:
                    continue
                surface, translit = cell, ""
                if "(" in cell and cell.endswith(")"):
                    translit, rest = cell.split("(", 1)
                    surface = rest[:-1]
                strong, morph = "", ""
                if i < len(cur_gram):
                    g = cur_gram[i].strip()
                    parts = [p for p in g.split("/") if "=" in p]
                    if parts:
                        strong = "/".join(p.split("=", 1)[0] for p in parts)
                        morph = "/".join(p.split("=", 1)[1] for p in parts)
                translation = cur_trans[i] if i < len(cur_trans) else ""
                ua_rows.append([f"TAHOT:{ref_id}:{i + 1:02d}", "TAHOT", ref_id, i + 1, surface, surface, morph[:1], morph, strong, "", "", translation, translit.strip(), "", ""])
        cur_ref, cur_words, cur_trans, cur_gram = None, [], [], []

    head = re.compile(r"^# (Gen|Exo)\.(\d+)\.(\d+)\t(.*)$")
    cont = re.compile(r"^#_((?:Gen|Exo)\.(\d+)\.(\d+))\t(.*)$")
    for line in TAHOT.read_text(encoding="utf-8-sig").splitlines():
        m = head.match(line)
        if m:
            flush()
            cur_ref = (osis_from_step(m.group(1)), int(m.group(2)), int(m.group(3)))
            cur_words = m.group(4).split("\t")
            continue
        m = cont.match(line)
        if m and cur_ref and cur_ref[0] == osis_from_step(m.group(1)) and (cur_ref[1], cur_ref[2]) == (int(m.group(2)), int(m.group(3))):
            cur_words += m.group(4).split("\t")
            continue
        if line.startswith("#_Translation\t") and cur_ref:
            cur_trans = line.split("\t")[1:]
            continue
        if line.startswith("#_Word+Grammar\t") and cur_ref:
            cur_gram = line.split("\t")[1:]
            continue
    flush()
    return ua_rows, ref_rows


def write_csv(name: str, fields: list, rows: list) -> None:
    with open(OUT / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(fields)
        w.writerows(rows)
    print(f"wrote {OUT / name}: {len(rows)} rows")


def main() -> None:
    ua1, refs1 = parse_tagngt()
    ua2, refs2 = parse_tahot()
    write_csv("units_analysis_stepbible.csv", UA_FIELDS, ua1 + ua2)
    write_csv("references_stepbible.csv", REF_FIELDS, refs1 + refs2)


if __name__ == "__main__":
    main()
