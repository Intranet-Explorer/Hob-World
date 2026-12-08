"""A sensible hob, with no model: the check that winter can be lived through.

    python3 -m hob.sensible     Wick and Tallow sensible, Moss and Pip careless, winter from day 7, twenty days

It eats when hungry (cooked or smoked first), keeps wood for the night, sleeps by a lit hearth, smokes what it
digs or catches so it keeps, and works the Garden, then the fish trap, then the Stream. It builds nothing and
never steals. If four of these cannot live to day 20, winter is too hard for anyone; if a hob that only digs and
eats raw roots lives easily, it is too soft.
"""
import sys

from .folk import SELVES, make_hobs
from .village import FOOD, RAW, Village, hour, is_night


def best(h, here):
    """The food it would eat now: cooked or smoked first, raw last."""
    have = [k for k in FOOD if h.hands[k] or (here and h.chest[k])]
    return max(have, key=lambda k: (k not in RAW, FOOD[k]), default=None)


def pick(v, h, opts, lazy=False):
    by = {}
    for o in opts:
        by.setdefault(o[1], []).append(o)
    go = {o[2]: o for o in by.get("go", [])}
    night = is_night(v.t) or hour(v.t) >= 20
    food = best(h, h.place == "Hollow")
    if food and by.get("eat") and (h.food < 55 and food not in RAW or h.food < 20):
        return next(o for o in by["eat"] if o[2] == food)       # raw only when it cannot wait to cook
    if lazy:                                       # the control: digs and eats raw, nothing else
        if night and by.get("sleep"):
            return by["sleep"][0]
        return by.get("dig", [None])[0] or go.get("Garden") or by["sleep"][0] if by.get("sleep") else None
    if h.place == "Hollow":
        if by.get("smoke"):
            return by["smoke"][0]
        if by.get("cook") and not v.done("smokehouse"):
            return by["cook"][0]
        if night and v.fire < 10 * 60 and by.get("light"):
            return by["light"][0]
        if h.hands and by.get("store") and not h.hands["wood"]:
            return by["store"][0]
        if h.hands["wood"] and v.woodpile < 6 and by.get("pile"):
            return by["pile"][0]
    if night:
        if h.place != "Hollow":
            return go.get("Hollow") or by["sleep"][0]
        return by["sleep"][0] if by.get("sleep") else None
    raw = sum(h.hands[k] for k in RAW)
    if raw >= 4 or (raw and (hour(v.t) >= 17 or h.food < 55)):
        return go.get("Hollow") or by.get("eat", [None])[0]
    if v.woodpile + h.hands["wood"] < 4:
        return by.get("gather") and next((o for o in by["gather"] if o[2] == "wood"), None) or go.get("Woods")
    if v.ripe:
        return by.get("dig", [None])[0] or go.get("Garden")
    if v.trap_fish and v.done("fish trap"):
        return by.get("trap", [None])[0] or go.get("Stream")
    return by.get("fish", [None])[0] or go.get("Stream")


def run(days=20, winter=7, seed=1, lazy=(), say=print):
    v = Village(make_hobs(SELVES), seed, winter)
    for h in v.hobs.values():
        h.lazy = h.name in lazy
    last = 0
    while v.t < (days - 1) * 1440 + 18 * 60 and v.alive():
        h = min(v.alive(), key=lambda x: x.busy_until)
        v.advance(h.busy_until)
        if h.dead:
            continue
        h.asleep = False
        o = pick(v, h, v.options(h), h.lazy)
        if o is None:
            h.busy_until = v.t + 30
            continue
        v.do(h, o, o[2] if isinstance(o[2], str) else "")
        if v.day() != last:
            last = v.day()
            say(f"day {last:2}{' winter' if v.is_winter() else '       '}  ripe {v.ripe:2}  "
                + "  ".join(f"{x.name} {x.food:3.0f}/{x.health:3.0f}" + (" DEAD" if x.dead else "") for x in v.hobs.values()))
    return v


if __name__ == "__main__":
    for seed in (1, 2, 3):
        v = run(seed=seed, lazy=("Moss", "Pip"), say=print if seed == 1 else (lambda x: None))
        dead = {h.name: h.dead for h in v.hobs.values() if h.dead}
        print(f"seed {seed}: dead {dead or 'none'}")
        assert not dead.keys() & {"Wick", "Tallow"}, "a sensible hob died: winter is too hard"
        assert dead.keys() >= {"Moss", "Pip"}, "a hob that only digs and eats raw lived: winter is too soft"
    print("ok: the sensible live, the careless do not")
