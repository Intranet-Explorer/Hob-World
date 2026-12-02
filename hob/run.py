"""Run one hob through the lab and say how it went.

    python3 -m hob.run --hob idle            # does nothing: should die
    python3 -m hob.run --hob steady          # follows the food chain: should live with time to spare
    python3 -m hob.run --hob toolmaker       # the same, after making tools
    python3 -m hob.run --hob steady --days 3 --show    # print every action
"""
import argparse

from .log import Log
from .scripted import Idle, Steady, Toolmaker
from .world import DAY, KINDS, START, World

HOBS = {"idle": Idle, "steady": Steady, "toolmaker": Toolmaker}


def run(mind, days=10, log=None, show=False):
    w = World()
    end = START + days * DAY
    while not w.dead and w.t < end:
        choice = mind.choose(w)
        if choice is None:
            r = w.idle(30)
            if log:
                log.event(w, "idle", minutes=r.minutes)
            continue
        verb, target = choice
        r = w.act(verb, target)
        if log:
            log.event(w, "act", verb, target, r.ok, r.minutes, r.text)
        if show:
            print(f"{w.clock():>14}  {verb} {target:<26} {'' if r.ok else 'FAILED  '}{r.text}")
    return w


def summary(w, name):
    m = w.minutes
    awake = m["busy"] + m["idle"] + m["lost"]
    lines = [f"hob: {name}",
             (f"died of {w.dead} after {w.elapsed_days:.2f} world days ({w.clock(w.died_at)})" if w.dead
              else f"alive after {w.elapsed_days:.1f} world days"),
             f"awake {awake / 60:.0f} h, asleep {m['asleep'] / 60:.0f} h. Where the waking time went:"]
    for kind in KINDS:
        if w.counts[kind]:
            lines.append(f"  {kind:<14}{100 * w.spent[kind] / awake:3.0f}%   {w.spent[kind] / 60:5.1f} h   {w.counts[kind]:4d} actions")
    lines += [
             f"meals: {w.meals['cooked']} cooked, {w.meals['raw']} raw",
             f"made: {', '.join(w.made) if w.made else 'nothing'}",
             f"on the shelf at the end: {w.shelf['cooked']} cooked, {w.shelf['raw']} raw",
             f"found out about: {', '.join(sorted(w.known)) if w.known else 'nothing'}",
             f"at the end: hunger {w.hunger:.0f}, rest {w.rest:.0f}, warmth {w.warmth:.0f}, weakness {w.weak:.0f}, "
             f"restlessness {w.restless:.0f}"]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hob", choices=sorted(HOBS), default="steady")
    ap.add_argument("--days", type=int, default=10)
    ap.add_argument("--show", action="store_true", help="print every action and its result")
    ap.add_argument("--log", help="write the run to this SQLite file")
    a = ap.parse_args()
    mind = HOBS[a.hob]()
    log = Log(a.log) if a.log else None
    w = run(mind, a.days, log, a.show)
    if log:
        log.meta(hob=mind.name, days=a.days, dead=w.dead, elapsed=w.elapsed_days, minutes=w.minutes)
        log.close()
    print(summary(w, mind.name))


if __name__ == "__main__":
    main()
