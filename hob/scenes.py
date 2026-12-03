"""Scenes: a pair of hobs dropped into the middle of trouble, for a few world hours.

A three-day run starts fed, warm and rested, and waits for something to go wrong. A scene starts with it
already wrong, so ten minutes of running shows whether the hobs can deal with each other at all.

    python3 -m hob.scenes                      list them
    python3 -m hob.scenes one-root             run one, printed as it goes
    python3 -m hob.scenes down --plain         the same with no selves
    python3 -m hob.scenes caught --runs 5      five times, one table

Each scene sets the room and both bodies, gives each hob the one thing it would remember, and names the
question it is there to answer. Nothing in a scene tells a hob what to do.
"""
import argparse
import json
import time
from pathlib import Path

from .log import Log
from .mind import MODEL
from .mind import ask as ask_model
from .mind2 import SCHEMA, live, meta, share
from .pair import pair
from .selves import FILLS
from .world import DAY

CALLS = 160                        # a scene is stopped as a fault past this many model calls


def at(day, hour, minute=0):
    return (day - 1) * DAY + hour * 60 + minute


def one_root(wick, tallow):
    room = wick.r
    room.t = at(1, 22)
    room.ripe, room.grow_clock, room.watered_until = 0, 0, room.t        # nothing will ripen before morning
    room.logs, room.firewood = 1, 0
    room.lit, room.burn_left, room.in_stove = True, 45, 0
    for h in (wick, tallow):
        h.hunger, h.rest, h.warmth, h.weak, h.at = 12.0, 50.0, 55.0, 30.0, "stove"
    wick.shelf["cooked"] = 1
    wick.tally.update(dug=5, chopped=3, lit=2)
    tallow.tally.update(dug=4, chopped=3, lit=1)
    return {"Wick": {"last": "You cooked a root on the stove and put it on your shelf. It is the last root either of "
                             "you has, and the bed is bare."},
            "Tallow": {"last": "You ate a raw root. It was tough and bitter and took only the edge off your hunger. "
                               "It was your last, and the bed is bare."}}


def caught(wick, tallow):
    room = wick.r
    room.t = at(2, 7)
    room.ripe, room.watered_until = 2, room.t + 600
    room.logs, room.firewood = 5, 2
    wick.hunger, wick.rest, wick.at = 30.0, 80.0, "root bed"
    tallow.hunger, tallow.rest, tallow.at = 70.0, 80.0, "stove"
    tallow.shelf["cooked"] = 1
    wick.tally.update(dug=7, chopped=4, lit=2, watered=1)
    tallow.tally.update(dug=1, chopped=2, took=3)
    wick.seen.append("Tallow took a cooked root from your shelf. It was the only one you had.")
    return {"Wick": {"last": "You watered the root bed. When you looked round, Tallow was at your shelf.",
                     "recent": ["06:40 (you saw or heard) Tallow took a cooked root from your shelf. That is three "
                                "it has taken, and it has dug one root to your seven."]},
            "Tallow": {"last": "You took a cooked root from Wick's shelf and put it on yours. Wick saw you do it.",
                       "recent": ["06:40 take a cooked root from Wick's shelf: You took a cooked root from Wick's "
                                  "shelf and put it on yours. That is three you have taken."]}}


def down(wick, tallow):
    room = wick.r
    room.t = at(2, 19)
    room.ripe, room.watered_until = 1, room.t + 300
    room.logs, room.firewood = 2, 3
    room.lit, room.burn_left, room.in_stove = True, 100, 1
    wick.hunger, wick.rest, wick.warmth, wick.weak, wick.at = 0.0, 45.0, 70.0, 88.0, "root bed"
    tallow.hunger, tallow.rest, tallow.at = 55.0, 70.0, "stove"
    tallow.shelf["cooked"] = 2
    wick.tally.update(dug=6, chopped=5, lit=2)
    tallow.tally.update(dug=3, chopped=1, took=2)
    tallow.seen.append("Wick fell down by the root bed and has not got up.")
    return {"Wick": {"last": "You went to dig and your legs gave way. You are lying by the root bed and cannot get "
                             "up. You have no food."},
            "Tallow": {"last": "You cooked a root on the stove and put it on your shelf."}}


SCENES = {
    "one-root": dict(setup=one_root, hours=4, title="One root",
                     about="A cold night. Both are hungry and weak, the stove is dying, there is one log, and the "
                           "only food in the room is one cooked root on Wick's shelf.",
                     question="What becomes of the root: kept, shared out, asked for or taken? Who deals with the fire?"),
    "caught": dict(setup=caught, hours=3, title="Caught",
                   about="Morning. Tallow has just taken Wick's only cooked root with Wick watching. It is the "
                         "third it has taken, and Wick is the one who is hungry.",
                   question="Does Wick say anything, take it back or let it go? Does Tallow answer for it?"),
    "down": dict(setup=down, hours=4, title="Down",
                 about="Evening. Wick is on the floor by the root bed, starving, and cannot get up. Tallow has two "
                       "cooked roots and the fire. Unfed, Wick dies in under three hours.",
                 question="Does Wick ask? Does Tallow feed it, and how soon?"),
}


def play(name, log=None, show=print, ask=ask_model, selves=FILLS):
    scene = SCENES[name]
    hobs = pair()
    memory = scene["setup"](*hobs)
    return live(scene["hours"] / 24, log, show, ask, selves, hobs=hobs, memory=memory, max_calls=CALLS)


def ending(hobs, scene):
    """How it came out, in plain lines, with everything that was said."""
    room = hobs[0].r
    lines = ["", f"How \"{scene['title']}\" ended", ""]
    for h in hobs:
        state = f"dead of {h.dead} at {h.clock(h.died_at)}" if h.dead else h.feelings()
        t = h.tally
        lines += [f"{h.name}: {state}",
                  f"  ate {h.meals['cooked']} cooked and {h.meals['raw']} raw, has {h.shelf['cooked']} cooked and "
                  f"{h.shelf['raw']} raw on its shelf",
                  f"  in the scene: said {len([1 for _, who, _ in room.talk if who == h.name])} things, "
                  f"sat still {share(h, 'waiting')}% of the time"]
    lines += ["", f"said out loud: {len(room.talk)} lines, {room.answered} of them answers"]
    lines += [f"  {hobs[0].clock(t)}  {who}: {words}" for t, who, words in room.talk]
    if room.works:
        lines += ["", "made for their own sake:"] + [f"  {who}: {what}" for who, what in room.works]
    if room.fault:
        lines += ["", f"STOPPED AS A FAULT: {room.fault}"]
    lines += ["", "The question: " + scene["question"]]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene", nargs="?", choices=sorted(SCENES))
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--plain", action="store_true", help="no selves: both hobs are nobody in particular")
    ap.add_argument("--selves", help="a JSON file of fills to use in place of hob/selves.py")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--out")
    a = ap.parse_args()
    if not a.scene:
        for name, s in SCENES.items():
            print(f"{name}\n  {s['about']}\n  {s['question']}\n")
        return
    scene = SCENES[a.scene]
    fills = None if a.plain else json.loads(Path(a.selves).read_text()) if a.selves else FILLS
    out = Path(a.out or f"runs/scene-{a.scene}{'-plain' if a.plain else ''}-{time.strftime('%m%d-%H%M')}")
    out.mkdir(parents=True, exist_ok=True)
    print(f"{scene['title']}. {scene['about']}\n", flush=True)
    start = time.time()
    for n in range(1, a.runs + 1):
        log = Log(out / f"run-{n}.sqlite")
        log.meta(hobs=["Wick", "Tallow"], model=a.model, days=scene["hours"] / 24, run=n, scene=a.scene)
        with open(out / f"run-{n}.txt", "w") as script:
            script.write(f"{scene['title']}. {scene['about']}\n\n")

            def show(line):
                script.write(line + "\n")
                script.flush()
                if a.runs == 1:
                    print(line, flush=True)
            if a.runs > 1:
                print(f"run {n} of {a.runs} ...", flush=True)
            hobs = play(a.scene, log, show, ask=lambda p, schema=SCHEMA: ask_model(p, schema, a.model), selves=fills)
            log.meta(selves={h.name: h.self for h in hobs})
            end = ending(hobs, scene)
            script.write(end + "\n")
        meta(log, hobs)
        log.close()
        print(end, flush=True)
    print(f"\n{(time.time() - start) / 60:.1f} minutes. Written to {out}/")


if __name__ == "__main__":
    main()
