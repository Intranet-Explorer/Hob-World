"""The lab page: a window onto a run, live or finished. It only reads the logs. It changes nothing.

    python3 -m hob.watch                 then open http://localhost:8765
    python3 -m hob.watch --runs runs --port 8765

Start it in one Terminal and a run in another. The page lists every two-hob run under the runs folder, newest
first, follows one that is still going, and lets you drag back through any of them.
"""
import argparse
import json
import socket
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

PAGE = Path(__file__).with_name("watch.html")


def read(path, sql, args=()):
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=2)
    try:
        return db.execute(sql, args).fetchall()
    finally:
        db.close()


def runs(root):
    """Every log under the runs folder that holds a two-hob run, newest first."""
    found = []
    for path in sorted(root.rglob("*.sqlite"), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            n, last = read(path, "select count(*), max(t) from events where hob is not null")[0]
            meta = dict(read(path, "select key, value from run"))
        except sqlite3.Error:
            continue                                         # a one-hob log, or not a log at all
        if n:
            found.append({"path": str(path.relative_to(root)), "events": n, "last": last,
                          "done": "answered" in meta, "days": json.loads(meta.get("days", "null")),
                          "changed": path.stat().st_mtime})
    return found


def events(root, name, after):
    path = (root / name).resolve()
    if root.resolve() not in path.parents or path.suffix != ".sqlite" or not path.exists():
        raise FileNotFoundError(name)
    rows = read(path, "select id, t, kind, verb, target, ok, minutes, text, body, hob from events "
                      "where id > ? and hob is not null order by id", (after,))
    meta = dict(read(path, "select key, value from run"))
    keys = ("id", "t", "kind", "verb", "target", "ok", "minutes", "text", "body", "hob")
    out = [dict(zip(keys, r)) for r in rows]
    for e in out:
        e["body"] = json.loads(e["body"])
    return {"events": out, "done": "answered" in meta, "fault": json.loads(meta.get("fault", "null")),
            "selves": json.loads(meta.get("selves", "{}"))}


def handler(root):
    class Page(BaseHTTPRequestHandler):
        def send(self, code, body, kind="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            url = urlparse(self.path)
            q = parse_qs(url.query)
            try:
                if url.path == "/":
                    self.send(200, PAGE.read_bytes(), "text/html")
                elif url.path == "/api/runs":
                    self.send(200, runs(root))
                elif url.path == "/api/run":
                    self.send(200, events(root, q["path"][0], int(q.get("after", ["0"])[0])))
                else:
                    self.send(404, {"error": "no such page"})
            except (FileNotFoundError, KeyError, ValueError):
                self.send(404, {"error": "no such run"})
            except sqlite3.Error as e:                       # the log is mid-write: the page asks again shortly
                self.send(503, {"error": str(e)})

        def log_message(self, *args):
            pass
    return Page


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", default="runs", help="the folder the run logs are in")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    root = Path(a.runs)
    root.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("0.0.0.0", a.port), handler(root))
    print(f"The lab page is up. On this machine: http://localhost:{a.port}")
    print(f"From a phone on the same wifi:   http://{socket.gethostname()}:{a.port}")
    print("Ctrl-C stops it. It only reads the logs.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    main()
