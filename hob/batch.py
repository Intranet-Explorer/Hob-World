"""Several live runs back to back, and one table to compare them. A single run is one sample.

    python3 -m hob.batch --runs 5 --days 3
"""
import argparse
import time

from .log import Log
from .mind import MODEL, SCHEMA, ask, live
from .world import DAY, KINDS


def when(t):
    return f"day {t // DAY + 1} {(t % DAY) // 60:02d}:{t % 60:02d}"


def row(n, w):
    awake = w.minutes["busy"] + w.minutes["idle"] + w.minutes["lost"]
    share = {k: round(100 * w.spent[k] / awake) for k in KINDS}
    made = ", ".join(f"{thing} ({when(w.made_at[thing])})" for thing in w.made) or "nothing"
    m = w.model
    return {"run": n, "end": f"died of {w.dead}, day {w.elapsed_days:.1f}" if w.dead else "alive",
            "made": made, "meals": f"{w.meals['cooked']} cooked, {w.meals['raw']} raw",
            "worst weakness": round(w.worst["weak"]), "coldest": round(w.worst["warmth"]),
            "hungriest": round(w.worst["hunger"]), "waiting %": share["waiting"], "food and fire %": share["food and fire"],
            "upkeep %": share["upkeep"], "carrying %": share["carrying"], "wasted %": share["wasted"],
            "model calls": m["calls"], "sec per call": round(m["seconds"] / max(1, m["calls"]), 2),
            "unusable": m["unusable"], "wrong picks": m["wrong picks"], "lessons": len(w.lessons)}


def table(rows):
    keys = list(rows[0])
    out = ["| " + " | ".join(keys) + " |", "| " + " | ".join("---" for _ in keys) + " |"]
    out += ["| " + " | ".join(str(r[k]) for k in keys) + " |" for r in rows]
    return "\n".join(out)


def tally(worlds):
    n = len(worlds)
    lines = [f"alive at the end: {sum(1 for w in worlds if not w.dead)} of {n}",
             f"made at least one thing: {sum(1 for w in worlds if w.made)} of {n}"]
    for thing in ("basket", "clay pot", "sharp stick"):
        lines.append(f"made the {thing}: {sum(1 for w in worlds if thing in w.made)} of {n}")
    lines.append(f"ever weak (weakness 25 or more): {sum(1 for w in worlds if w.worst['weak'] >= 25)} of {n}")
    return "\n".join(f"- {line}" for line in lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--days", type=int, default=3)
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--out", default=f"runs/batch-{time.strftime('%Y%m%d-%H%M')}")
    a = ap.parse_args()
    worlds, rows = [], []
    for n in range(1, a.runs + 1):
        path = f"{a.out}/run-{n}.sqlite"
        log = Log(path)
        log.meta(hob="wick", model=a.model, days=a.days, run=n)
        print(f"run {n} of {a.runs} ...", flush=True)
        w = live(a.days, log, show=None, ask=lambda p, schema=SCHEMA: ask(p, schema, a.model))
        log.meta(dead=w.dead, elapsed=w.elapsed_days, minutes=w.minutes, spent=w.spent, counts=w.counts,
                 known=w.known, lessons=w.lessons, model=w.model, made_at=w.made_at, worst=w.worst)
        log.close()
        worlds.append(w)
        rows.append(row(n, w))
        print(f"  {rows[-1]['end']}; made: {rows[-1]['made']}", flush=True)
    text = (f"# Batch: {a.runs} runs of {a.days} world days on `{a.model}`\n\n{tally(worlds)}\n\n{table(rows)}\n\n"
            "## Lessons at the end of each run\n\n"
            + "\n\n".join(f"Run {n}:\n" + ("\n".join(f"- {x} (because: {w.why.get(x, '?')})" for x in w.lessons) or "- none")
                           for n, w in enumerate(worlds, 1)) + "\n")
    with open(f"{a.out}/BATCH.md", "w") as f:
        f.write(text)
    print("\n" + text)
    print(f"written to {a.out}/BATCH.md")


if __name__ == "__main__":
    main()
