#!/usr/bin/env python3
import argparse
import json
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent


def rows_as_dicts(cur) -> list:
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


class Handler(BaseHTTPRequestHandler):
    db_path = str(ROOT / "db" / "bible.db")

    def _send(self, code: int, obj) -> None:
        body = json.dumps(obj, ensure_ascii=False, indent=1).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        u = urlparse(self.path)
        q = parse_qs(u.query)
        conn = sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True)
        try:
            if u.path == "/api/texts":
                cur = conn.execute("SELECT * FROM texts ORDER BY text_id")
                self._send(200, rows_as_dicts(cur))
            elif u.path == "/api/books":
                sql = "SELECT * FROM books"
                args = ()
                if "canon" in q:
                    sql += " WHERE canon_id=?"
                    args = (q["canon"][0],)
                cur = conn.execute(sql + " ORDER BY ord_in_canon", args)
                self._send(200, rows_as_dicts(cur))
            elif u.path == "/api/ua":
                ref, text = q.get("ref", [""])[0], q.get("text", [""])[0]
                cur = conn.execute(
                    "SELECT * FROM units_analysis WHERE ref_id=? AND (?='' OR text_id=?) ORDER BY text_id, token_seq",
                    (ref, text, text),
                )
                self._send(200, rows_as_dicts(cur))
            elif u.path == "/api/interlinear":
                ref, text = q.get("ref", [""])[0], q.get("text", [""])[0]
                cur = conn.execute(
                    "SELECT * FROM units_analysis WHERE ref_id=? AND text_id=? ORDER BY token_seq",
                    (ref, text),
                )
                rows = rows_as_dicts(cur)
                layers = {}
                for r in rows:
                    for k in ("surface", "transliteration", "lemma", "strong", "morph", "gloss_en", "translation"):
                        layers.setdefault(k, []).append(r.get(k) or "")
                self._send(200, {"ref": ref, "text": text, "tokens": len(rows), "layers": layers})
            elif u.path == "/api/corr":
                ref = q.get("ref", [""])[0]
                cur = conn.execute(
                    "SELECT * FROM correspondences WHERE ref_a=? OR ref_b=?",
                    (ref, ref),
                )
                self._send(200, rows_as_dicts(cur))
            elif u.path == "/api/lex":
                strong = q.get("strong", [""])[0]
                cur = conn.execute("SELECT * FROM lexicon WHERE strong=?", (strong,))
                self._send(200, rows_as_dicts(cur))
            elif u.path == "/api/search":
                lemma = q.get("lemma", [""])[0]
                text = q.get("text", [""])[0]
                cur = conn.execute(
                    "SELECT ua_id, text_id, ref_id, token_seq, surface, lemma, strong, morph, gloss_en FROM units_analysis WHERE lemma LIKE ? AND (?='' OR text_id=?) LIMIT 200",
                    (f"%{lemma}%", text, text),
                )
                self._send(200, rows_as_dicts(cur))
            else:
                self._send(200, {"endpoints": ["/api/texts", "/api/books?canon=", "/api/ua?ref=&text=", "/api/interlinear?ref=&text=", "/api/corr?ref=", "/api/lex?strong=", "/api/search?lemma=&text="]})
        finally:
            conn.close()

    def log_message(self, fmt, *args) -> None:
        pass


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "db" / "bible.db"))
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    Handler.db_path = args.db
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"read-only API on http://{args.host}:{args.port}/api/ (db={args.db})")
    srv.serve_forever()


if __name__ == "__main__":
    main()
