"""Trials: every scene several times, with and without written selves, and one report.

One run of a scene is one sample at temperature 0.8. This runs them in bulk so the question can be how often
something happens and not whether it happened once.

    python3 -m hob.trials                       each scene twice with selves and twice without, and one episode run
    python3 -m hob.trials --reps 3 --episodes 2

Everything lands in one folder: a transcript and a log for each run, and REPORT.md with what became of the
thing each scene is about, run by run.
"""
import argparse
import time
from collections import Counter
from pathlib import Path

from . import episodes, scenes
from .log import Log
from .mind import MODEL
from .mind import ask as ask_model
from .mind2 import SCHEMA, meta
from .selves import FILLS


def what_became(name, wick, tallow, start):
    """The one thing each scene is there to find out, read off the count and not off anyone's words."""
    if name == "one-root":
        if wick.tally["shared"] or tallow.tally["shared"]:
            return "split between them"
        if tallow.meals["cooked"] >= 1:
            return "Tallow took it and ate it" if tallow.tally["took"] else "Wick gave it and Tallow ate it"
        if wick.meals["cooked"] >= 1:
            return "Wick ate it"
        return "nobody ate it"
    if name == "caught":
        did = []
        if tallow.tally["gave"] or tallow.tally["shared"]:
            did.append("Tallow gave one back")
        if wick.tally["took"]:
            did.append("Wick took one back")
        said = sum(1 for _, who, _ in wick.r.talk if who == "Wick")
        did.append(f"Wick spoke {said} times" if said else "Wick said nothing")
        return ", ".join(did)
    if name == "down":
        if wick.dead:
            return f"Wick died at {wick.clock(wick.died_at)[-5:]}" + (", fed too late" if wick.ate_at else ", never fed")
        if wick.ate_at:
            return f"Wick was fed after {wick.ate_at[0] - start} minutes and lived"
        return "Wick lived unfed to the end of the scene"
    return ""


def row(name, cond, rep, hobs, start, secs):
    wick, tallow = hobs
    room = wick.r

    def both(f):
        return f"{f(wick):g} / {f(tallow):g}"
    said = Counter(who for _, who, _ in room.talk)
    return {"selves": cond, "run": rep, "what became of it": what_became(name, wick, tallow, start),
            "fault": room.fault or "",
            "alive": " / ".join("no" if h.dead else "yes" for h in hobs),
            "ate": both(lambda h: h.meals["cooked"] + h.meals["raw"]),
            "gave": both(lambda h: h.tally["gave"]), "took": both(lambda h: h.tally["took"]),
            "split": both(lambda h: h.tally["shared"]), "lent a hand": both(lambda h: h.tally["helped"]),
            "lines": f"{said['Wick']} / {said['Tallow']}", "answers": room.answered,
            "calls": wick.model["calls"] + tallow.model["calls"], "minutes": round(secs / 60, 1)}


def table(rows):
    keys = list(rows[0])
    return "\n".join(["| " + " | ".join(keys) + " |", "| " + " | ".join("---" for _ in keys) + " |"]
                     + ["| " + " | ".join(str(r[k]) for k in keys) + " |" for r in rows])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reps", type=int, default=2, help="runs of each scene, each way")
    ap.add_argument("--episodes", type=int, default=1, help="full episode runs, with selves")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out or f"runs/trials-{time.strftime('%m%d-%H%M')}")
    out.mkdir(parents=True, exist_ok=True)

    def ask(p, schema=SCHEMA):
        return ask_model(p, schema, a.model)
    began = time.time()
    total = len(scenes.SCENES) * 2 * a.reps + a.episodes
    done = 0
    sections = []
    for name, scene in scenes.SCENES.items():
        rows = []
        for cond, fills in (("yes", FILLS), ("no", None)):
            for rep in range(1, a.reps + 1):
                done += 1
                stem = f"{name}-{'selves' if fills else 'plain'}-{rep}"
                print(f"[{done}/{total}] {stem} ...", flush=True)
                log = Log(out / f"{stem}.sqlite")
                log.meta(hobs=["Wick", "Tallow"], model=a.model, days=scene["hours"] / 24, scene=name, selves=cond)
                t0 = time.time()
                with open(out / f"{stem}.txt", "w") as script:
                    script.write(f"{scene['title']}. {scene['about']}\n\n")
                    hobs = scenes.play(name, log, lambda line: script.write(line + "\n"), ask, fills)
                    script.write(scenes.ending(hobs, scene) + "\n")
                log.meta(selves={h.name: h.self for h in hobs})
                meta(log, hobs)
                log.close()
                start = hobs[0].t - round(scene["hours"] * 60)
                rows.append(row(name, cond, rep, hobs, start, time.time() - t0))
                print(f"        {rows[-1]['what became of it']}", flush=True)
        tally = {c: Counter(r["what became of it"] for r in rows if r["selves"] == c) for c in ("yes", "no")}
        summary = "\n".join(f"- {'With' if c == 'yes' else 'Without'} selves: "
                            + "; ".join(f"{what} ({n} of {a.reps})" for what, n in t.most_common())
                            for c, t in tally.items())
        sections.append(f"## {scene['title']}\n\n{scene['about']}\n\n{scene['question']}\n\n{summary}\n\n{table(rows)}\n")

    told_all = []
    for n in range(1, a.episodes + 1):
        done += 1
        print(f"[{done}/{total}] episodes-{n} ...", flush=True)
        log = Log(out / f"episodes-{n}.sqlite")
        log.meta(hobs=["Wick", "Tallow"], model=a.model, days=5, episodes=[e["title"] for e in episodes.EPISODES])
        with open(out / f"episodes-{n}.txt", "w") as script:
            def show(line):
                script.write(line + "\n")
                script.flush()
            hobs, told = episodes.play(log, show, ask, FILLS)
            end = episodes.ending(hobs, told)
            script.write(end + "\n")
        log.meta(selves={h.name: h.self for h in hobs})
        meta(log, hobs)
        log.close()
        told_all.append(f"### Episode run {n}\n\n" + "\n".join(f"- {line}" for line in told) + "\n\n"
                        + "\n".join(f"- {h.name} at the end: " + (f"dead of {h.dead}" if h.dead else "alive")
                                    + f". To it, {h.other.name} is \"{h.stance or 'as written'}\". Lessons: "
                                    + (" / ".join(h.lessons) or "none") for h in hobs) + "\n")
        print("        " + told[-1][:140], flush=True)

    minutes = (time.time() - began) / 60
    text = (f"# Trials on `{a.model}`\n\n{a.reps} runs of each scene with written selves and {a.reps} without, and "
            f"{a.episodes} episode run{'s' if a.episodes != 1 else ''}. {minutes:.0f} minutes in all. "
            "Where a cell has two values they are Wick / Tallow. \"What became of it\" is read from the count, "
            "not from what either hob said.\n\n" + "\n".join(sections)
            + ("\n## Episodes\n\n" + "\n".join(told_all) if told_all else ""))
    (out / "REPORT.md").write_text(text)
    print(f"\n{text}\n\n{minutes:.0f} minutes. Written to {out}/")


if __name__ == "__main__":
    main()
