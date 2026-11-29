#!/usr/bin/env python3
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from books_data import BOOKS

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schema"

HEADERS = {
    "canons.csv": ["canon_id", "name", "tradition", "n_books", "description"],
    "books.csv": ["book_id", "osis_id", "name_en", "name_fr", "testament", "canon_id", "ord_in_canon", "chapters"],
    "texts.csv": ["text_id", "title", "short_title", "language", "script", "direction", "format", "license", "redistributable", "source_url", "sword_name", "notes"],
    "references.csv": ["ref_id", "book_id", "chapter", "verse", "subverse", "osis_ref", "usfm_marker", "vref", "versification", "notes"],
    "units_analysis.csv": ["ua_id", "text_id", "ref_id", "token_seq", "surface", "lemma", "pos", "morph", "strong", "gloss_en", "gloss_fr", "translation", "transliteration", "phonetic", "notes"],
    "correspondences.csv": ["corr_id", "corr_type", "text_a", "ref_a", "ua_a", "text_b", "ref_b", "ua_b", "detail", "confidence", "source"],
    "lexicon.csv": ["strong", "lex_id", "language", "headword", "gloss_en", "gloss_fr", "pos_morph", "definition", "source"],
    "morphology_codes.csv": ["code", "language", "domain", "expansion", "source"],
}

CANONS = [
    ["protestant", "Protestant canon", "Protestant", 66, "39 OT + 27 NT books"],
    ["catholic", "Catholic canon", "Roman Catholic", 73, "Protocanon + 7 deuterocanonical books"],
    ["orthodox", "Orthodox canon", "Eastern Orthodox", 79, "Includes Psalm 151 and additional books"],
    ["ethiopian", "Ethiopian canon", "Ethiopian Orthodox", 81, "Wider canon incl. Enoch, Jubilees"],
]

EXAMPLE_TEXTS = [
    ["TAGNT", "STEPBible Translators Amalgamated Greek NT (Mat-Jhn file)", "TAGNT", "grc", "Greek", "ltr", "tsv", "CC BY 4.0", "yes", "https://github.com/STEPBible/STEPBible-Data", "", "Greek NT words with dStrong, morphology, glosses, variants"],
    ["TAHOT", "STEPBible Translators Amalgamated Hebrew OT (Gen-Deu file)", "TAHOT", "hbo", "Hebrew", "rtl", "tsv", "CC BY 4.0", "yes", "https://github.com/STEPBible/STEPBible-Data", "", "Leningrad-based Hebrew OT with morphology and dStrong"],
    ["SBLGNT", "MorphGNT SBLGNT edition", "SBLGNT", "grc", "Greek", "ltr", "txt", "CC BY-SA 4.0 (morphology); SBLGNT EULA (text)", "yes", "https://github.com/morphgnt/sblgnt", "SBLGNT", "Greek NT with Robinson morphology and lemmas"],
    ["TVTMS", "STEPBible Translators Versification Traditions with Methodology", "TVTMS", "eng/heb/lat/grc", "Latin", "ltr", "tsv", "CC BY 4.0", "yes", "https://github.com/STEPBible/STEPBible-Data", "", "Verse mapping between English/Hebrew/Latin/Greek versifications"],
]

EXAMPLE_REFS = [
    ["Gen.1.1", "GEN", 1, 1, "", "Gen.1.1", "\\c 1 \\v 1", "Genesis 1:1", "eng-standard", ""],
    ["John.1.1", "JHN", 1, 1, "", "John.1.1", "\\c 1 \\v 1", "John 1:1", "eng-standard", ""],
]

EXAMPLE_UA = [
    ["TAGNT:John.1.1:01", "TAGNT", "John.1.1", 1, "Ἐν", "ἐν", "P", "PREP", "G1722", "in/on/among", "", "in", "En", "", ""],
    ["TAHOT:Gen.1.1:01", "TAHOT", "Gen.1.1", 1, "בְּרֵאשִׁית", "בְּרֵאשִׁית", "N", "HNcfsa", "H7225", "in beginning", "", "au commencement", "be.re.Shit", "", ""],
]

EXAMPLE_CORR = [
    ["c001", "versification", "fraLSG", "Gen.1.1", "", "engKJV2006", "Gen.1.1", "", "same verse, parallel corpus line 1", 1.0, "BibleNLP/ebible corpus"],
    ["c002", "strong", "TAGNT", "John.1.1", "TAGNT:John.1.1:02", "lexicon", "John.1.1", "", "G0746 = beginning (ἀρχή)", 1.0, "TBESG"],
]

EXAMPLE_LEX = [
    ["G0746", "G0746", "grc", "ἀρχή", "beginning", "commencement", "N-DSF", "beginning, origin", "TBESG"],
]

EXAMPLE_MORPH = [
    ["N-DSF", "grc", "brief", "Function=Noun; Case=Dative; Number=Singular; Gender=Feminine", "TEGMC"],
    ["HNcfsa", "hbo", "brief", "Hebrew Noun common feminine singular absolute", "TEHMC"],
]


def main() -> None:
    SCHEMA.mkdir(parents=True, exist_ok=True)
    rows = {
        "canons.csv": CANONS,
        "texts.csv": EXAMPLE_TEXTS,
        "references.csv": EXAMPLE_REFS,
        "units_analysis.csv": EXAMPLE_UA,
        "correspondences.csv": EXAMPLE_CORR,
        "lexicon.csv": EXAMPLE_LEX,
        "morphology_codes.csv": EXAMPLE_MORPH,
    }
    book_rows = []
    for i, (usfm, osis, en, fr, testament, chapters) in enumerate(BOOKS, start=1):
        canon = "catholic" if testament == "DC" else "protestant"
        book_rows.append([usfm, osis, en, fr, testament, canon, i, chapters])
    rows["books.csv"] = book_rows
    for name, header in HEADERS.items():
        with open(SCHEMA / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(rows.get(name, []))
        print(f"wrote {SCHEMA / name} ({len(rows.get(name, []))} rows)")


if __name__ == "__main__":
    main()
