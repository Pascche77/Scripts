#!/usr/bin/env python3
"""Download selected files from STEPBible/STEPBible-Data via the GitHub blobs API.

Usage: python3 fetch_stepbible.py [tree_tsv] [outdir]
Requires: gh CLI authenticated (gh api). Network via gh only.
"""
import subprocess
import sys
from pathlib import Path

REPO = "STEPBible/STEPBible-Data"

SELECT_PREFIXES = (
    "README.md",
    "Versification/",
    "Morphology codes/",
    "Lexicons/TBESG",
    "Lexicons/TBESH",
    "Translators Amalgamated OT+NT/TAGNT Mat-Jhn",
    "Translators Amalgamated OT+NT/TAHOT Gen-Deu",
)


def main() -> None:
    tree_tsv = Path(sys.argv[1] if len(sys.argv) > 1 else "stepbible-tree-sha.tsv")
    outdir = Path(sys.argv[2] if len(sys.argv) > 2 else "data/stepbible")
    outdir.mkdir(parents=True, exist_ok=True)
    rows = []
    for line in tree_tsv.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) == 2:
            rows.append((parts[0], parts[1]))
    for path, sha in rows:
        if not any(path == p or path.startswith(p) for p in SELECT_PREFIXES):
            continue
        out = outdir / Path(path).name
        if out.exists() and out.stat().st_size > 0:
            print(f"skip (exists) {out.name}")
            continue
        res = subprocess.run(
            ["gh", "api", f"/repos/{REPO}/git/blobs/{sha}",
             "-H", "Accept: application/vnd.github.raw"],
            capture_output=True,
        )
        if res.returncode != 0 or not res.stdout:
            print(f"FAIL {path}: {res.stderr.decode('utf-8', 'replace')[:200]}")
            continue
        out.write_bytes(res.stdout)
        print(f"ok {len(res.stdout):>10}  {out.name}")


if __name__ == "__main__":
    main()
