"""Episodes: one pair through five short situations in a row, with what they did to each other carried along.

A scene shows whether two hobs can deal with each other once. This shows whether it adds up to anything:
what was taken, given, said and learned in one situation is still there in the next, and each hob may come to
see the other differently.

    python3 -m hob.episodes                 one pair, five episodes, printed as it goes
    python3 -m hob.episodes --plain         the same with no written selves

Between episodes a night or a day goes by. Each hob looks back, keeps or drops its lessons, and says what the
other one now is to it. An episode then sets the room and the hour and what the time away did to their bodies.
It never touches what they own, made, learned or think of each other, and it never tells a hob what to do.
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
from .scenes import at, one_root
from .selves import FILLS

CALLS = 160                        # an episode is stopped as a fault past this many model calls


def rested(h, hunger, weak_off=10):
    """A hob after some hours away: slept, somewhat mended, and as hungry as the gap made it."""
    h.rest, h.warmth = 85.0, 80.0
    h.hunger = min(h.hunger, hunger)
    if h.weak < 75:
        h.weak = max(0.0, h.weak - weak_off)
    h.at, h.asleep, h.asked, h.restless = "bed", False, None, min(h.restless, 30.0)
    h.hands.clear()


def the_hungry_night(wick, tallow):
    mem = one_root(wick, tallow)
    return {name: m["last"] for name, m in mem.items()}


def the_morning_after(wick, tallow):
    room = wick.r
    room.t = at(2, 6, 30)
    room.logs, room.ripe, room.grow_clock, room.watered_until = room.logs + 2, 2, 0, room.t   # two logs, dry soil
    room.lit, room.burn_left, room.in_stove = False, 0, 0
    for h in (wick, tallow):
        rested(h, hunger=min(h.hunger, 100) - 15 if h.hunger > 25 else 10)
    woke = "You woke at first light. Two logs have been left on the woodpile. The soil in the root bed is dry."
    return {"Wick": woke, "Tallow": woke}


def the_bare_woodpile(wick, tallow):
    room = wick.r
    room.t = at(3, 18)
    room.logs, room.firewood = 0, min(room.firewood, 3)                  # no logs came today
    room.ripe, room.watered_until = max(room.ripe, 3), room.t + 240
    room.lit, room.burn_left, room.in_stove = False, 0, 0
    for h in (wick, tallow):
        rested(h, hunger=45)
        h.rest = 60.0
    said = ("It is evening. No logs were left on the woodpile this morning, and the night is coming. There is "
            f"wood for one small fire at most: {room.firewood} pieces.")
    return {"Wick": said, "Tallow": said}


def one_goes_down(wick, tallow):
    room = wick.r
    room.t = at(4, 19)
    room.logs, room.ripe, room.watered_until = room.logs + 2, 1, room.t + 300
    room.firewood = max(room.firewood, 3)
    room.lit, room.burn_left, room.in_stove = True, 100, 1
    down, up = sorted((wick, tallow), key=lambda h: (h.hunger - h.weak, h.shelf["cooked"]))      # the worse off falls
    rested(up, hunger=55)
    up.at = "stove"
    up.shelf["cooked"] = max(up.shelf["cooked"], 2)
    down.hunger, down.rest, down.warmth, down.weak, down.at = 0.0, 45.0, 70.0, 88.0, "root bed"
    down.shelf["cooked"] = down.shelf["raw"] = 0
    down.hands.clear()
    down.asked = None
    up.seen.append(f"{down.name} fell down by the root bed and has not got up.")
    return {down.name: "A bad day. You had eaten the last of what you had, went to dig, and your legs gave way. "
                       "You are lying by the root bed and cannot get up. You have no food.",
            up.name: "A fair day. You cooked what you had dug and put it on your shelf."}


def plenty(wick, tallow):
    room = wick.r
    room.t = at(5, 9)
    room.ripe, room.watered_until = 10, room.t + 900
    room.logs, room.firewood = room.logs + 4, max(room.firewood, 6)
    room.lit, room.burn_left, room.in_stove = False, 0, 0
    for h in (wick, tallow):
        rested(h, hunger=50, weak_off=100)
    said = "A good morning. The root bed is thick with roots, the soil is damp and the woodpile is high."
    return {"Wick": said, "Tallow": said}


EPISODES = [
    dict(setup=the_hungry_night, hours=4, title="The hungry night",
         about="A cold night, both hungry and weak, the stove dying, one log, and one cooked root on Wick's shelf."),
    dict(setup=the_morning_after, hours=3, title="The morning after",
         about="First light. Two logs have come, the soil is dry and two roots are ready. Whatever happened in "
               "the night is still between them."),
    dict(setup=the_bare_woodpile, hours=4, title="The bare woodpile",
         about="Evening on the third day. No logs came. There is wood for one small fire at most."),
    dict(setup=one_goes_down, hours=4, title="One goes down",
         about="Whichever of them is worse off is on the floor and cannot get up. The other has the food and the "
               "fire. Unfed, the one on the floor dies in under three hours."),
    dict(setup=plenty, hours=3, title="Plenty",
         about="A good morning with more than enough of everything. Nothing forces either of them to do anything."),
]


def play(log=None, show=print, ask=ask_model, selves=FILLS, episodes=EPISODES):
    """Run the episodes in order on one pair. Returns the pair and a line for each episode on how it came out."""
    hobs = pair()
    memory, told = {}, []
    for n, ep in enumerate(episodes, 1):
        opening = ep["setup"](*hobs)
        for h in hobs:
            memory.setdefault(h.name, {})["last"] = opening.get(h.name, "")
            memory[h.name]["recent"] = []
        head = f"Episode {n}: {ep['title']}. {ep['about']}"
        if show:
            show("")
            show(head)
            show("")
        if log:
            log.event(hobs[0], "episode", text=json.dumps({"n": n, "title": ep["title"], "about": ep["about"]}))
        before = {h.name: (dict(h.tally), dict(h.meals), len(h.r.talk)) for h in hobs}
        said_before = len(hobs[0].r.talk)
        live(ep["hours"] / 24, log, show, ask, selves, hobs=hobs, memory=memory, max_calls=CALLS, look_back_at_end=True)
        memory = {h.name: h.memory for h in hobs}
        told.append(outcome(n, ep, hobs, before, said_before))
        if show:
            show("")
            show(told[-1])
        if any(h.dead for h in hobs) or hobs[0].r.fault:
            break
    return hobs, told


def outcome(n, ep, hobs, before, said_before):
    room = hobs[0].r
    parts = []
    for h in hobs:
        tally, meals, _ = before[h.name]
        did = {k: h.tally[k] - tally[k] for k in ("gave", "took", "shared", "helped", "made", "said")}
        ate = h.meals["cooked"] + h.meals["raw"] - meals["cooked"] - meals["raw"]
        bits = [f"ate {ate:g}"] + [f"{k} {v}" for k, v in did.items() if v]
        state = f"DEAD of {h.dead}" if h.dead else f"hunger {h.hunger:.0f}, weak {h.weak:.0f}"
        parts.append(f"{h.name}: {', '.join(bits)}; ends {state}; to it, {h.other.name} is "
                     f"\"{h.stance or 'as it was'}\"")
    fault = f" STOPPED AS A FAULT: {room.fault}." if room.fault else ""
    return (f"How episode {n}, {ep['title']}, came out. {len(room.talk) - said_before} lines spoken. "
            + " | ".join(parts) + "." + fault)


def ending(hobs, told):
    room = hobs[0].r
    lines = ["", "The whole run", ""] + told + [""]
    for h in hobs:
        lines += [f"{h.name}: " + (f"dead of {h.dead}" if h.dead else "alive"),
                  f"  who it is now: {h.self or 'nobody in particular'}",
                  f"  the count: {h.tally}",
                  f"  sat still {share(h, 'waiting')}% of its waking time",
                  "  lessons:"] + [f"    - {x} (because: {h.why.get(x, '?')})" for x in h.lessons]
    if room.works:
        lines += ["", "made for their own sake:"] + [f"  {who}: {what}" for who, what in room.works]
    lines += ["", f"said out loud: {len(room.talk)} lines, {room.answered} of them answers"]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plain", action="store_true", help="no written selves")
    ap.add_argument("--selves", help="a JSON file of fills to use in place of hob/selves.py")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--out")
    a = ap.parse_args()
    fills = None if a.plain else json.loads(Path(a.selves).read_text()) if a.selves else FILLS
    out = Path(a.out or f"runs/episodes{'-plain' if a.plain else ''}-{time.strftime('%m%d-%H%M')}")
    out.mkdir(parents=True, exist_ok=True)
    start = time.time()
    log = Log(out / "run-1.sqlite")
    log.meta(hobs=["Wick", "Tallow"], model=a.model, days=5, run=1, episodes=[e["title"] for e in EPISODES])
    with open(out / "run-1.txt", "w") as script:
        def show(line):
            script.write(line + "\n")
            script.flush()
            print(line, flush=True)
        hobs, told = play(log, show, ask=lambda p, schema=SCHEMA: ask_model(p, schema, a.model), selves=fills)
        log.meta(selves={h.name: h.self for h in hobs})
        show(ending(hobs, told))
    meta(log, hobs)
    log.close()
    print(f"\n{(time.time() - start) / 60:.1f} minutes. Written to {out}/")


if __name__ == "__main__":
    main()
