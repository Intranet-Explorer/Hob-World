"""The judge: two runs of the yardstick scene, unlabelled and in random order, for fresh readers to choose between.

    python3 -m hob.judge pair runs/ab/x/old-1 runs/ab/x/new-1     writes runs/judge/<n>/X.txt, Y.txt and ask.txt
    python3 -m hob.judge pair a b c                                three runs, X, Y and Z, for branch-and-pick
    python3 -m hob.judge tally runs/judge/<n> X                    which run each vote went to

The yardstick scene: saga3 from dawn on day 4 (docs/yardstick/saga3-day4.pkl), the same world, random state
included, for both sides, stopped after 30 hob turns or ten minutes. hob/ab.sh runs it five times on the old code
and five on the new, and each of five readers reads its own pair. A change stays only at 5 of 5; 4 of 5 is
"probably" and is run again; less is a loss.
"""
import json
import random
import re
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
ASK = ("Below are {n} transcripts, {names}, of the same short scene from a village simulation in which small "
       "creatures called hobs act on their own; each line is one hob's thought (in brackets) and what it did or said. "
       "Read them all. Which one would you rather keep reading, and why? Read nothing else. Answer with exactly "
       "{votes} on the first line, then at most three sentences on why.")


def clean(run):
    """The scene as a reader sees it: no end-of-run statistics, nothing that names the model or its speed, and
    nothing after the next dawn (a branch runs past it to save it, and that morning is not kept)."""
    text = (Path(run) / "run.txt").read_text()
    text = re.split(r"\n=== (?:THE END|STOPPED|DAWN)", text)[0]
    return text.strip() + "\n"


TURN = re.compile(r"^ +day \d+, \d\d:\d\d ", re.M)


def cut(text, turns):
    """The first `turns` turns of a transcript, so a slower run is not judged on less."""
    starts = [m.start() for m in TURN.finditer(text)]
    return text if len(starts) <= turns else text[:starts[turns]]


def pair(*runs):
    runs = list(runs)
    random.shuffle(runs)
    labels = "XYZ"[:len(runs)]
    turns = min(len(TURN.findall(clean(r))) for r in runs)
    root = HOME / "runs" / "judge"
    n = 1 + max([int(p.name) for p in root.glob("[0-9]*")] or [0])
    out = root / str(n)
    out.mkdir(parents=True)
    keys = root / "keys"                       # kept apart, so a reader never sees which run is which
    keys.mkdir(exist_ok=True)
    (keys / f"{n}.json").write_text(json.dumps(dict(zip(labels, map(str, runs)))))
    ask = ASK.format(n=["", "", "two", "three"][len(runs)], names=", ".join(labels[:-1]) + " and " + labels[-1],
                     votes=" or ".join(f'"VOTE: {l}"' for l in labels))
    for label, run in zip(labels, runs):
        ask += f"\n\n=== TRANSCRIPT {label} ===\n{cut(clean(run), turns)}"
    (out / "ask.txt").write_text(ask)
    print(out, f"({turns} turns each)")


def tally(d, votes):
    key = json.loads((Path(d).parent / "keys" / f"{Path(d).name}.json").read_text())
    print("; ".join(f"{run} {votes.count(label)}" for label, run in key.items()))


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    pair(*args) if cmd == "pair" else tally(args[0], [v.upper() for v in args[1:]])
