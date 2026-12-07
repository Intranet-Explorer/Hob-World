"""The judge: two runs of the yardstick scene, unlabelled and in random order, for fresh readers to choose between.

    python3 -m hob.judge pair runs/yard/old runs/yard/new        writes runs/judge/<n>/X.txt, Y.txt and key.json
    python3 -m hob.judge tally runs/judge/<n> X Y X X Y           which run each vote went to

The yardstick scene: a fresh village, seed 7, winter on day 3, from dawn on day 1, stopped after 30 hob turns or
ten minutes, whichever comes first:

    python3 -m hob.folk --days 1 --seed 7 --winter 3 --turns 30 --minutes 10 --out runs/yard/<name> --quiet
"""
import json
import random
import re
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
ASK = ("Below are two transcripts, X and Y, of the same short scene from a village simulation in which small "
       "creatures called hobs act on their own; each line is one hob's thought (in brackets) and what it did or said. "
       "Read both. Which one would you rather keep reading, and why? Read nothing else. Answer with exactly "
       "\"VOTE: X\" or \"VOTE: Y\" on the first line, then at most three sentences on why.")


def clean(run):
    """The scene as a reader sees it: no end-of-run statistics, nothing that names the model or its speed."""
    text = (Path(run) / "run.txt").read_text()
    text = re.split(r"\n=== (?:THE END|STOPPED)", text)[0]
    return text.strip() + "\n"


TURN = re.compile(r"^  day \d+, \d\d:\d\d ", re.M)


def cut(text, turns):
    """The first `turns` turns of a transcript, so a slower run is not judged on less."""
    starts = [m.start() for m in TURN.finditer(text)]
    return text if len(starts) <= turns else text[:starts[turns]]


def pair(a, b):
    runs = [a, b]
    random.shuffle(runs)
    turns = min(len(TURN.findall(clean(r))) for r in runs)
    root = HOME / "runs" / "judge"
    n = 1 + max([int(p.name) for p in root.glob("[0-9]*")] or [0])
    out = root / str(n)
    out.mkdir(parents=True)
    for label, run in zip("XY", runs):
        (out / f"{label}.txt").write_text(cut(clean(run), turns))
    keys = root / "keys"                       # kept apart, so a reader never sees which run is which
    keys.mkdir(exist_ok=True)
    (keys / f"{n}.json").write_text(json.dumps({"X": str(runs[0]), "Y": str(runs[1])}))
    x, y = (cut(clean(r), turns) for r in runs)
    (out / "ask.txt").write_text(f"{ASK}\n\n=== TRANSCRIPT X ===\n{x}\n=== TRANSCRIPT Y ===\n{y}")
    print(out, f"({turns} turns each)")


def tally(d, votes):
    key = json.loads((Path(d).parent / "keys" / f"{Path(d).name}.json").read_text())
    count = {key["X"]: votes.count("X"), key["Y"]: votes.count("Y")}
    print("; ".join(f"{Path(r).name} {n}" for r, n in count.items()))


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    pair(*args) if cmd == "pair" else tally(args[0], [v.upper() for v in args[1:]])
