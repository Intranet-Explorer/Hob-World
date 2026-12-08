"""The village page: a window onto a run, live or finished. It reads events.jsonl and changes nothing.

    python3 -m hob.see                   then open http://localhost:8766 (or /art for the pixel-art view)

It lists every village run under runs/ and docs/runs/, newest first, follows one that is still going, and lets
you drag back through any of them.
"""
import argparse
import difflib
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

HOME = Path(__file__).resolve().parent.parent
PAGE = Path(__file__).with_name("village.html")
ART = Path(__file__).with_name("art.html")          # the pixel-art view, at /art
SPRITE = Path(__file__).with_name("hobsprite.js")
PICS = Path(__file__).with_name("art")              # its pictures, licences and font, at /art/...
KINDS = {".png": "image/png", ".woff2": "font/woff2", ".txt": "text/plain; charset=utf-8", ".md": "text/markdown; charset=utf-8"}
ROOTS = [HOME / "runs", HOME / "docs" / "runs"]


def runs():
    found = []
    for root in ROOTS:
        for p in root.rglob("events.jsonl"):
            found.append({"run": str(p.parent.relative_to(HOME)), "changed": p.stat().st_mtime})
    return sorted(found, key=lambda r: r["changed"], reverse=True)


def events(run, start):
    path = (HOME / run / "events.jsonl").resolve()
    if not any(r.resolve() in path.parents for r in ROOTS) or not path.exists():
        raise FileNotFoundError(run)
    lines = path.read_text().splitlines()
    return [json.loads(x) for x in lines[start:] if x.strip()]


PROMISE = re.compile(r"\b(?:I'll|I will|I promise(?: to)?|I'm going to)\s+(?:\w+\s+)?(?:give|bring|fetch|share|pay|repay|return)\b", re.I)


def moments(ev):
    """What a watcher would want to jump to: deaths, blows, thefts somebody saw, hatchings, eggs, broken promises,
    a want changing. Each is (index into the events, clock, kind, who, text)."""
    out, wanted = [], {}
    for i, e in enumerate(ev):
        t, who = e.get("type"), e.get("hob", "")
        if t == "death":
            out.append((i, e["clock"], "death", who, f"{who} dies ({e['text'].split('Cause: ')[-1].rstrip('.')})"))
        elif t == "hatch":
            out.append((i, e["clock"], "hatch", who, f"{who} hatches, {e['text'].split(': ')[-1].rstrip('.')}"))
        elif t == "want":                       # only a want that is new, not yesterday's in other words
            was, wanted[who] = wanted.get(who), e["text"]
            if was is None or difflib.SequenceMatcher(None, was.lower().split(), e["text"].lower().split()).ratio() < 0.4:
                out.append((i, e["clock"], "want", who, f"{who} {e['text']}"))
        elif t == "act" and e.get("kind") == "hit":
            out.append((i, e["clock"], "blow", who, f"{who} {e['act'].replace('hit', 'hits', 1)}"))
        elif t == "act" and e.get("kind") in ("steal", "raid") and " saw" in e["result"]:
            out.append((i, e["clock"], "theft", who, f"{who}: {e['result']}"))
        elif t == "act" and e.get("kind") == "lay":
            out.append((i, e["clock"], "egg", who, f"{who} lays an egg"))
        elif t == "talk":
            for line in e["lines"]:
                if not PROMISE.search(line["said"]):
                    continue
                to = e["to"] if line["who"] == e["hob"] else e["hob"]
                later = ev[i + 1:]
                dawn = next((j for j, x in enumerate(later) if x.get("type") == "dawn"), None)
                if dawn is None:
                    continue                    # the day is not over: too soon to say
                if not any(x.get("kind") == "give" and x.get("hob") == line["who"] and f"give {to} " in x["act"]
                           for x in later[:dawn]):
                    out.append((i, e["clock"], "promise", line["who"],
                                f'{line["who"]} to {to}: "{line["said"]}", and never did'))
    return out


class Page(BaseHTTPRequestHandler):
    def send(self, code, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        try:
            if u.path == "/":
                return self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            if u.path == "/art":
                return self.send(200, ART.read_bytes(), "text/html; charset=utf-8")
            if u.path == "/hobsprite.js":
                return self.send(200, SPRITE.read_bytes(), "text/javascript; charset=utf-8")
            if u.path.startswith("/art/"):
                f = (PICS / unquote(u.path[5:])).resolve()
                if PICS.resolve() in f.parents and f.is_file() and f.suffix in KINDS:
                    return self.send(200, f.read_bytes(), KINDS[f.suffix])
            if u.path == "/runs":
                return self.send(200, runs())
            if u.path == "/moments":
                return self.send(200, moments(events(q["run"][0], 0)))
            if u.path == "/events":
                return self.send(200, events(q["run"][0], int(q.get("from", ["0"])[0])))
        except (FileNotFoundError, KeyError, ValueError):
            pass
        self.send(404, {"error": "not found"})

    def log_message(self, *a):
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8766)
    a = ap.parse_args()
    print(f"http://localhost:{a.port}")
    ThreadingHTTPServer(("127.0.0.1", a.port), Page).serve_forever()


if __name__ == "__main__":
    main()
