"""The teller: one call that turns a day of a run into a short story, for whoever watches.

    python3 -m hob.teller docs/runs/saga3 7               the story of day 7, printed
    python3 -m hob.teller docs/runs/saga3 7 --out story.md
    python3 -m hob.teller docs/runs/saga4/day9.txt       a kept day of a saga grown by branch and pick
"""
import argparse
import re
from pathlib import Path

from .mind import MODEL, ask

TELL = """You are the teller of a small village of hobs, little household creatures who live together under an old oak.
Below is everything that happened on one day, as it happened: each hob's thought in brackets, what it did, and what
was said. Tell the day as a short story of about 350 words, for a reader who has never met these hobs.

- Tell only what happened. Every sentence says what a hob did, said or thought in the day below, or what the
  weather or the world did. No sentence about what it meant, about trust, the village or the season's mood. No
  similes. Nothing that is not in the day.
- A thought in brackets is only a thought. A hob that meant to steal, or raised a paw and let it drop, did not
  steal. Only the line after "->" says what it did.
- Every one of them is a hob, and a hob is "it", never he or she. "Rat", "Grumbles", "Soft Tallow" are names they
  call each other, not what they are. Say nothing of age or looks: the day does not tell you.
- Find the thread: the one or two things that mattered today, and let the rest go.
- Plain and a little dry, like a village chronicle read aloud. Past tense.
- The last sentence is the last thing that happened in the thread, told plainly, with nothing after it.
- You may quote what a hob said, word for word, at most four times.
- Give it a short title.

Answer with JSON: {"title": the title, "story": the story, in paragraphs separated by blank lines}.

THE DAY:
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


def tell(run, day, model=MODEL):
    secs, got = ask(TELL + day_text(run, day), SCHEMA, model, timeout=600, ctx=16384, predict=1200, temp=0.3)
    import json
    d = json.loads(got["message"]["content"])
    return f"## {d['title'].strip()}\n\n{d['story'].strip()}\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("day", type=int, nargs="?")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--out")
    a = ap.parse_args()
    story = tell(a.run, a.day, a.model)
    Path(a.out).write_text(story) if a.out else print(story)
