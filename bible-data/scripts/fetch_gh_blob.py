#!/usr/bin/env python3
"""Fetch selected blobs from a GitHub repo via gh api (raw accept header).

Usage: python3 fetch_gh_blob.py <repo> <tree_sha_tsv> <outdir> <prefix1> [prefix2 ...]
The TSV must have lines: <path>\\t<sha>
"""
import subprocess
import sys
from pathlib import Path


def main() -> None:
    repo, tree_tsv, outdir = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    prefixes = sys.argv[4:]
    outdir.mkdir(parents=True, exist_ok=True)
    for line in tree_tsv.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) != 2:
            continue
        path, sha = parts
        if not any(path == p or path.startswith(p) for p in prefixes):
            continue
        out = outdir / path
        out.parent.mkdir(parents=True, exist_ok=True)
        if out.exists() and out.stat().st_size > 0:
            print(f"skip {path}")
            continue
        res = subprocess.run(
            ["gh", "api", f"/repos/{repo}/git/blobs/{sha}",
             "-H", "Accept: application/vnd.github.raw"],
            capture_output=True,
        )
        if res.returncode != 0 or not res.stdout:
            print(f"FAIL {path}: {res.stderr.decode('utf-8', 'replace')[:200]}")
            continue
        out.write_bytes(res.stdout)
        print(f"ok {len(res.stdout):>9}  {path}")


if __name__ == "__main__":
    main()
