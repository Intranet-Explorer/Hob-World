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
                          r"same term|surname|given name|beauty|medical condition|anatomy|keratin|bank|software|browser|password|cosmetic|polish|fashion|drum|percussion|instrument", re.I)

LIFE = re.compile(r"\((born |né )|\(.{0,60}\b\d{4}\s*[–-]\s*.{0,20}\b\d{4}\)")   # a person's life: not for hobs
SAY = {"snare": "snare trap animal"}          # the words a hob means, where the plain word finds a drum or a protein
TITLE = {"snare": "Trapping", "nail": "Nail_(fastener)", "nails": "Nail_(fastener)", "reed": "Reed_(plant)",
         "reeds": "Reed_(plant)"}   # the offline copy's article for them


WIKI = Path(__file__).resolve().parent.parent / "runs" / "wiki"     # an offline Wikipedia (a Kiwix .zim), if there is one
PYLIB = WIKI.parent / "pylib"                                          # where its reader, libzim, is installed
_zim = []


def _archive():
    if not _zim:
        files = sorted(WIKI.glob("wikipedia_en_*.zim"))
        try:
            import sys
            sys.path.insert(0, str(PYLIB))
            from libzim.reader import Archive
            _zim.append(Archive(str(files[-1])) if files else None)
        except Exception:                               # no reader, or a file still downloading: go online
            _zim.append(None)
    return _zim[0]


def _intro(html, sentences):
    """The opening sentences of an article, as plain text."""
    from html.parser import HTMLParser

    class P(HTMLParser):
        def __init__(self):
            super().__init__()
            self.depth, self.skip, self.paras, self.cur = 0, 0, [], []

        def handle_starttag(self, tag, attrs):
            if tag == "p":
                self.depth, self.cur = self.depth + 1, []
            elif tag in ("sup", "style", "script", "table"):
                self.skip += 1

        def handle_endtag(self, tag):
            if tag == "p" and self.depth:
                self.depth -= 1
                text = " ".join("".join(self.cur).split())
                if len(text) > 40:
                    self.paras.append(text)
            elif tag in ("sup", "style", "script", "table") and self.skip:
                self.skip -= 1

        def handle_data(self, data):
            if self.depth and not self.skip:
                self.cur.append(data)

    p = P()
    p.feed(html)
    text = re.sub(r"\s*\[\d+\]", "", " ".join(p.paras))
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text)
    return " ".join(parts[:sentences]).strip()


def offline(topic, sentences=3):
    """The Almanac from the offline Wikipedia: the article of that name, or the best the copy's own search finds.
    None when there is no copy, or nothing in it a hob could use."""
    zim = _archive()
    if zim is None:
        return None
    from libzim.search import Query, Searcher
    paths = [TITLE[topic.lower()]] if topic.lower() in TITLE else []
    for word in (topic, topic + "s") + ((topic[:-1],) if topic.endswith("s") else ()):   # an exact title first
        for t in (word[:1].upper() + word[1:], word.title()):
            if zim.has_entry_by_path(t.replace(" ", "_")) and t.replace(" ", "_") not in paths:
                paths.append(t.replace(" ", "_"))
    try:
        found = Searcher(zim).search(Query().set_query(SAY.get(topic.lower(), topic)))
        paths += [x for x in found.getResults(0, 8) if x not in paths]
    except Exception:
        pass
    for path in paths:
        entry = zim.get_entry_by_path(path)
        while entry.is_redirect:
            entry = entry.get_redirect_entry()
        text = _intro(bytes(entry.get_item().content).decode("utf-8", "replace"), sentences)
        if not text or "may refer to" in text or "refers to:" in text or NOT_FOR_HOBS.search(entry.title + " " + text[:120]) \
                or LIFE.search(text[:200]):
            continue
        return f"{entry.title}. {text}"
    return None


def look(topic, sentences=3):
    topic = clean(topic) or "village"
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    key = topic.lower().strip()
    if key in cache:
        return cache[key]
    text = offline(topic, sentences)
    if text:
        cache[key] = text
        CACHE.parent.mkdir(exist_ok=True)
        CACHE.write_text(json.dumps(cache, indent=1))
        return text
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
