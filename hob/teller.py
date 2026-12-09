"""The teller: one call that turns a day of a run into a short story about one hob, or one quarrel, for whoever
watches. It follows the hob the day's moments (hob/see.py) turn on most, and the hob it dealt with most.

    python3 -m hob.teller docs/runs/saga3 7               the story of day 7, printed
    python3 -m hob.teller docs/runs/saga3 7 --out story.md
    python3 -m hob.teller docs/runs/saga4/day9.txt       a kept day of a saga grown by branch and pick
    python3 -m hob.teller docs/runs/saga4/day9.txt --follow Bramble
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

from .mind import MODEL, ask
from .see import moments

TELL = """You are the teller of a small village of hobs, little household creatures who live together under an old oak.
Below is one day, as it happened, cut down to what touched {who}: each hob's thought in brackets, what it did,
and what was said. Above it are the day's turns: the moments where something changed. Tell {who}'s day{also} as
one thread, a short story of about 300 words, for a reader who has never met these hobs.

What readers of these days keep choosing: something that cannot be undone; a cause and, hours later, what came
of it; a hob saying the one thing that shows what it is; what a hob chose to say, or not say, after. What they
skip: errands, walking, feeding the fire, and asking and refusing that goes round again. So:

- Start where {who}'s thread starts, not at dawn. Find what {who} wanted today, what stood in its way, what it
  did about it, and what came of it. Leave out everything else, however much of the day it took.
- Tell only what happened. Every sentence says what a hob did, said or thought in the day below. No sentence about
  what it meant, about trust, the village or the season's mood. No similes. Nothing that is not in the day.
- A thought in brackets is only a thought. Only the line after "->" says what a hob did.
- Every one of them is a hob, and a hob is "it", never he or she. "Rat", "Grumbles", "hawk" are names they call
  each other, not what they are. Say nothing of age or looks.
- Plain and a little dry, like a village chronicle read aloud. Past tense.
- Quote what a hob said, word for word, at most four times, and only where the words are the turn.
- The last sentence is the last thing that happened in the thread, told plainly, with nothing after it.
- Give it a short title.

Answer with JSON: {{"title": the title, "story": the story, in paragraphs separated by blank lines}}.

THE DAY'S TURNS:
{turns}

THE DAY, AS IT TOUCHED {upper}:
"""
SCHEMA = {"type": "object", "properties": {"title": {"type": "string"}, "story": {"type": "string"}},
          "required": ["title", "story"]}


def day_text(run, day):
    """The day's lines, without the bookkeeping: no opinions or plans, and long results cut short."""
    if Path(run).is_file():
        text = Path(run).read_text()
    else:
        m = re.search(rf"=== DAWN, day {day}\b.*?(?=\n=== DAWN, day {day + 1}\b|\n=== THE END|\n=== STOPPED|\Z)",
                      (Path(run) / "run.txt").read_text(), re.S)
        if not m:
            raise SystemExit(f"no day {day} in {run}")
        text = m.group(0)
    out = []
    for line in text.splitlines():
        if re.search(r"^\s+(thinks|plan|lessons):", line) or "GOING ON from" in line:
            continue
        line = re.sub(r"\s{2,}", "  ", line.strip())
        out.append(line[:260])
    return "\n".join(out)


WEIGHT = {"death": 5, "blow": 3, "theft": 3, "promise": 2, "hatch": 2, "egg": 2, "want": 1}


def thread(run, text, follow=None):
    """Whom to follow: the hob the day's moments turn on most (or the one asked for), the hob it dealt with most,
    and the day's moments, for the teller to hang the story on."""
    events = (Path(run).parent if Path(run).is_file() else Path(run)) / "events.jsonl"
    clocks = [int(d) * 1440 + int(h) * 60 + int(m) - 1800 for d, h, m in re.findall(r"day (\d+), (\d\d):(\d\d)", text)]
    ev = [json.loads(x) for x in events.read_text().splitlines()] if events.exists() else []
    turns = [m for m in moments(ev) if clocks and min(clocks) <= ev[m[0]]["t"] <= max(clocks)]
    score, ties = Counter(), Counter()
    for _, _, kind, who, what in turns:
        score[who] += WEIGHT[kind]
        for other in re.findall(r"\b[A-Z][a-z]+\b", what):
            if other != who and other in names(ev):
                score[other] += WEIGHT[kind] - 1
                ties[frozenset((who, other))] += WEIGHT[kind]
    who = follow or (score.most_common(1)[0][0] if score else None)
    pair = max((p for p in ties if who in p), key=ties.get, default=None)
    return who, (next(iter(pair - {who})) if pair else None), turns


def names(ev):
    return {n for e in ev[-1:] for n in e.get("hobs", {})} | {e.get("hob") for e in ev if e.get("hob")}


def tell(run, day, model=MODEL, follow=None, lead="", keep=()):
    """`lead`: what to steer by, put before the teller's brief (the quest's goal). `keep`: words whose lines are
    kept even when they are not about the hob followed (the goal's own steps)."""
    text = day_text(run, day)
    who, other, turns = thread(run, text, follow)
    if who:
        names_ = [x for x in (who, other) if x]
        text = "\n".join(line for line in text.splitlines()
                         if any(n in line for n in names_) or line.startswith("=== DAWN")
                         or any(w in line for w in keep))
        p = TELL.format(who=who, upper=who.upper(), also=f", and its quarrel with {other}," if other else "",
                        turns="\n".join(f"- {m[1]}: {m[4]}" for m in turns) or "- none")
    else:                                        # no events to steer by: the whole day
        p = TELL.format(who="the village", upper="THE VILLAGE", also="", turns="- none")
    secs, got = ask(lead + p + text, SCHEMA, model, timeout=600, ctx=16384, predict=1200, temp=0.3)
    d = json.loads(got["message"]["content"])
    return f"## {d['title'].strip()}\n\n{d['story'].strip()}\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("day", type=int, nargs="?")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--out")
    ap.add_argument("--follow", help="the hob to follow (default: the one the day's moments turn on most)")
    a = ap.parse_args()
    story = tell(a.run, a.day, a.model, a.follow)
    Path(a.out).write_text(story) if a.out else print(story)
