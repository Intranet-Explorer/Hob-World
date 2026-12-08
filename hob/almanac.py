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


def clean(topic):
    """What a hob asks, without the asking: 'Look up \'log bridge\'.' is log bridge."""
    t = re.sub(r"^\s*(look up|read about|about|how to)\s*", "", topic.strip(), flags=re.I)
    return t.strip(" .'\"?!:")


# what a hob in a village has no use for: the world's bands, films, shows and celebrities
NOT_FOR_HOBS = re.compile(r"band|album|song|singer|rapper|film|television|tv |series|show|novel|game|"
                          r"company|brand|footballer|politician|actor|actress|musician|born|disambiguation|"
                          r"same term|beauty|medical condition|anatomy|keratin|bank|software|browser|password|cosmetic|polish|fashion|drum|percussion|instrument", re.I)

LIFE = re.compile(r"\((born |né )|\(.{0,60}\b\d{4}\s*[–-]\s*.{0,20}\b\d{4}\)")   # a person's life: not for hobs
SAY = {"snare": "snare trap animal"}          # the words a hob means, where the plain word finds a drum or a protein


def look(topic, sentences=3):
    topic = clean(topic) or "village"
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    key = topic.lower().strip()
    if key in cache:
        return cache[key]
    try:
        good = []
        for word in (SAY.get(key, topic), topic + "s"):     # "nail" finds nail polish; "nails" finds the fastener
            q = urllib.parse.quote(word)
            r = _get("https://en.wikipedia.org/w/api.php?action=query&generator=search&gsrlimit=8&prop=description|extracts"
                     f"&exintro=1&explaintext=1&exsentences={sentences}&format=json&gsrsearch={q}")
            hits = sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
            good = [p for p in hits if not NOT_FOR_HOBS.search(p.get("description", "") + " " + p["title"])
                    and "may refer to" not in p.get("extract", "")
                    and not LIFE.search(p.get("extract", "")[:200])]
            if good:
                break
        text = (f"{good[0]['title']}. {good[0].get('extract', '').strip()}" if good
                else "The Almanac has nothing on that a hob could use.")
    except Exception:
        return "The pages are stuck together and you can't make anything out."
    cache[key] = text
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cache, indent=1))
    return text


if __name__ == "__main__":
    import sys
    print(look(" ".join(sys.argv[1:]) or "fish trap"))
