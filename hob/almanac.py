"""The Almanac at the mill: Wikipedia's opening lines on whatever a hob looks up. Cached on disk, so a run can be
replayed without the network and the same question always reads the same."""
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parent.parent / "runs" / "almanac.json"
UA = {"User-Agent": "HobWorld/0.1 (a village simulation; offline cache)"}


def _get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=15) as r:
        return json.load(r)


def look(topic, sentences=3):
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    key = topic.lower().strip()
    if key in cache:
        return cache[key]
    try:
        q = urllib.parse.quote(topic)
        hits = _get(f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={q}&srlimit=1&format=json")
        title = hits["query"]["search"][0]["title"]
        s = _get("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title.replace(" ", "_")))
        text = " ".join(re.split(r"(?<=[.!?])\s+", s.get("extract", "")))
        parts = re.split(r"(?<=[.!?])\s+", text)
        text = f"{title}. " + " ".join(parts[:sentences])
    except Exception:
        return "The pages are stuck together and you can't make anything out."
    cache[key] = text
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cache, indent=1))
    return text


if __name__ == "__main__":
    import sys
    print(look(" ".join(sys.argv[1:]) or "fish trap"))
