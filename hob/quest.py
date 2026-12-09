"""The quest: hobs given their want from outside, and a task engine that carries it out.

The want is whispered: before each day, one hob or the whole village is given a want in a sentence, and it stays
until it is changed. A hob holds a task (learn this, get that, build this there); code carries the task turn after
turn, and the model is asked only when the task is done or blocked, when the hob is spoken to, when something of
its is taken, when its body is in trouble, or when its want changes. Every built or half-built thing has a place and
a state; each hob knows where things are and where it last saw each other hob. A board in the Hollow holds the
goal, the ladder toward it (each rung marked from what really stands in the village), who is doing what, and what
is short. Each hob keeps a notebook; what it does not write down, it does not remember the next day. Each morning
the teller tells yesterday, following the goal.

    python3 -m hob.quest --out runs/moon --whisper "all: Reach the moon."      a fresh day 1, three days
    python3 -m hob.quest whisper runs/moon 2 Wick "Get the kiln built."        a want for day 2 (or "all")
    python3 -m hob.quest calls runs/moon                                       model calls a day
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from . import almanac, folk, teller
from .folk import Run, WORLD, who
from .village import FOOD, LEARNED, RAW, RECIPES, TOPICS, Hob, Village, clock, hour, is_night, part, things

# ── the ladder to the moon: real steps, each from the Almanac; only the first two can be built yet ──
LADDER = [  # name, the Almanac's word for it, what it is for on the way
    ("charcoal clamp", "charcoal", "charcoal: a fuel far hotter than wood, for everything that has to melt"),
    ("kiln", "kiln", "a kiln: fired clay and brick, and a chamber hot enough to smelt in"),
    ("bloomery", "bloomery", "a bloomery: iron smelted out of ore with charcoal"),
    ("forge", "forge", "a forge: iron worked into tools, hoops and tubes"),
    ("saltpetre bed", "saltpeter", "a saltpetre bed: saltpetre, the heart of black powder"),
    ("sulfur pit", "sulfur", "sulfur, the third part of black powder"),
    ("powder mill", "gunpowder", "black powder: charcoal, saltpetre and sulfur ground together"),
    ("fire arrow", "fire arrow", "a fire arrow: the first rocket, a tube of black powder that flies"),
    ("glassworks", "glassblowing", "glass, for lenses to see the moon and aim at it"),
    ("rocket", "rocket", "a rocket big enough to leave the sky"),
]
RECIPES.update({
    "charcoal clamp": dict(place="Woods", needs={"wood": 12, "clay": 4}, hours=6, learn=True,
                           does="Wood smoulders under a skin of clay and comes out as charcoal, which burns far hotter "
                                "than wood."),
    "kiln": dict(place="Stream", needs={"clay": 8, "stone": 6, "wood": 4}, hours=8, learn=True, after="charcoal clamp",
                 does="A chamber of clay and stone that, fed with charcoal, fires clay hard and gets hot enough to "
                      "melt stone."),
})
TOPICS.update({"charcoal clamp": ["charcoal", "charcoal clamp", "charcoal burning", "pyrolysis"],
               "kiln": ["kiln firing", "pottery kiln", "kiln", "brick kiln"]})
LEARNED.update({"charcoal clamp": "Now you know how to build a charcoal clamp in the Woods.",
                "kiln": "Now you know how to build a kiln at the Stream (once there is charcoal from a clamp)."})
almanac.SAY.update({"charcoal clamp": "charcoal"})
SOURCE = {"wood": ("Woods", "gather", "wood"), "reed": ("Stream", "gather", "reed"), "clay": ("Stream", "gather", "clay"),
          "stone": ("Mill", "gather", "stone"), "nail": ("Mill", "nails", None), "flint": ("Woods", "flint", None)}
BUILDABLE = [n for n, _, _ in LADDER if n in RECIPES]
NOTEBOOK_MAX = 3000


def rungs(v):
    """The ladder as the village really stands: built, half-built, can be started, or not buildable yet."""
    out = []
    for n, word, line in LADDER:
        pr = next((p for p in v.projects if p.kind == n), None)
        r = RECIPES.get(n)
        if pr and pr.done:
            out.append(dict(name=n, word=word, line=line, status="built", frac=1.0, place=pr.place))
        elif pr:
            need = sum(r["needs"].values())
            got = sum(min(pr.got[k], m) for k, m in r["needs"].items())
            out.append(dict(name=n, word=word, line=line, status="half-built", place=pr.place, detail=pr.state(),
                            frac=round((got / need + pr.hours / r["hours"]) / 2, 2)))
        elif r and (not r.get("after") or v.done(r["after"])):
            out.append(dict(name=n, word=word, line=line, status="not started", place=r["place"], frac=0.0,
                            detail=f"needs {things(Counter(r['needs']))} and {r['hours']} hours at the {r['place']}"))
        elif r:
            out.append(dict(name=n, word=word, line=line, status=f"waits for the {r['after']}", place=r["place"], frac=0.0,
                            detail=f"needs {things(Counter(r['needs']))} and {r['hours']} hours at the {r['place']}"))
        else:
            out.append(dict(name=n, word=word, line=line, status="cannot be built yet", frac=0.0))
    return out


def board_text(v):
    b = v.board
    lines = [f"THE BOARD in the Hollow. The goal: {b['goal'] or '(none written)'}", "The ladder toward it, marked "
             "from what really stands in the village (the Almanac's word for each step in quotes):"]
    for i, r in enumerate(rungs(v), 1):
        lines.append(f"{i}. {r['name']} (\"{r['word']}\"): {r['status']}" + (f": {r['detail']}" if r.get("detail") else "")
                     + f". For: {r['line']}.")
    nxt = next((r for r in rungs(v) if r["status"] != "built"), None)
    if nxt and nxt["name"] in RECIPES:
        pr = next((p for p in v.projects if p.kind == nxt["name"]), None)
        short = pr.missing() if pr else Counter(RECIPES[nxt["name"]]["needs"])
        lines.append(f"Short for the next step ({nxt['name']}): {things(short) if short else 'nothing: only work'}.")
    doing = {}
    for t, n, text in b["lines"]:
        if text.startswith("doing: "):
            doing[n] = (t, text[7:])
    if doing:
        lines.append("Who is doing what: " + "; ".join(f"{n}: {x} ({clock(t)[-5:]})" for n, (t, x) in doing.items()) + ".")
    notes = [(t, n, x) for t, n, x in b["lines"] if not x.startswith("doing: ")][-8:]
    if notes:
        lines.append("Written on it:\n" + "\n".join(f"- {n} ({clock(t)}): {x}" for t, n, x in notes))
    return "\n".join(lines)


# ── tasks ──
def task_name(t):
    if not t:
        return "nothing"
    k = t["kind"]
    return (f"learn how to build the {t['what']} from the Almanac at the Mill" if k == "learn"
            else f"get {t['n']} {t['what']}" if k == "get"
            else f"build the {t['what']} at the {RECIPES[t['what']]['place']}" if k == "build"
            else "get food: dig roots, fish or empty the trap, and cook it" if k == "food"
            else "fetch six wood for the hearth" if k == "wood"
            else "rest by the hearth" if k == "rest" else k)


def short_name(t):
    if not t:
        return ""
    return {"learn": f"learning: {t.get('what')}", "get": f"getting {t.get('what')}", "build": f"building {t.get('what')}",
            "food": "getting food", "wood": "wood for the hearth", "rest": "resting"}.get(t["kind"], t["kind"])


def menu(v, h):
    """What a hob can take up now: the steps toward the ladder's buildable rungs, then its own upkeep and the
    village's other projects."""
    out = []
    for kind in BUILDABLE:
        if v.done(kind):
            continue
        if kind not in h.knows:
            out.append(dict(kind="learn", what=kind, goal=True))
            continue
        pr = v.site(kind)
        need = pr.missing() if pr else Counter(RECIPES[kind]["needs"])
        for m, n in need.items():
            short = n - h.hands[m]
            if short > 0 and m in SOURCE:
                out.append(dict(kind="get", what=m, n=min(short, 12), goal=True))
        if not RECIPES[kind].get("after") or v.done(RECIPES[kind]["after"]):
            out.append(dict(kind="build", what=kind, goal=True))
    out += [dict(kind="food", goal=False), dict(kind="wood", goal=False)]
    for k, r in RECIPES.items():                  # the village's other work, which is not the goal
        if k not in BUILDABLE and (k in h.knows or not r["learn"]) and k != "bridge" \
                and not any(p.done and p.kind == k and (not r.get("own") or p.owner == h.name) for p in v.projects):
            out.append(dict(kind="build", what=k, goal=False))
        if k not in BUILDABLE and (k in h.knows or not r["learn"]):
            pr = v.site(k, h.name if r.get("own") else None)
            for m, n in (pr.missing().items() if pr and not pr.done else ()):
                if n - h.hands[m] > 0 and m in SOURCE:
                    out.append(dict(kind="get", what=m, n=min(n - h.hands[m], 12), goal=False))
    if h.place == "Hollow" and (h.health < 60 or h.sick):
        out.append(dict(kind="rest", goal=False))
    seen, uniq = {k for k, t in getattr(h, "stuck", {}).items() if v.t - t < 180}, []
    for t in out:
        key = (t["kind"], t.get("what"))
        if key not in seen:
            seen.add(key)
            uniq.append(t)
    return uniq


def find(opts, kind, arg=None, test=None):
    return next((o for o in opts if o[1] == kind and (arg is None or o[2] == arg) and (test is None or test(o))), None)


def go(opts, place):
    return find(opts, "go", place)


def step(v, h, opts):
    """The next action toward the task: an option, "done", or "blocked: why"."""
    t = h.task
    k = t["kind"]
    if k == "learn":
        if t["what"] in h.knows:
            return "done"
        if t.get("read"):
            return f"blocked: you read the Almanac on \"{t['read']}\" and it did not teach you how to build the {t['what']}"
        if h.place != "Mill":
            return go(opts, "Mill") or "blocked: you cannot get to the Mill"
        t["read"] = dict((n, w) for n, w, _ in LADDER)[t["what"]]
        return [find(opts, "lookup"), t["read"]]      # the action, and the word to look up
    if k == "get":
        m = t["what"]
        if h.hands[m] >= t["n"]:
            return "done"
        place, kind, arg = SOURCE[m]
        if m == "nail" and not v.nails:
            return "blocked: the Mill has no nails left"
        if h.place != place:
            return go(opts, place) or f"blocked: you cannot get to the {place}"
        return find(opts, kind, arg) or f"blocked: there is no {m} to be had here now"
    if k == "build":
        kind = t["what"]
        pr = v.site(kind, h.name if RECIPES[kind].get("own") else None)
        if pr and pr.done:
            return "done"
        place = RECIPES[kind]["place"]
        if h.place != place:
            fetch = find(opts, "fetch", test=lambda o: any(k in o[2] for k in (pr.missing() if pr else RECIPES[kind]["needs"])))
            return fetch or go(opts, place) or f"blocked: you cannot get to the {place}"
        if not pr:
            return find(opts, "start", kind) or f"blocked: you cannot start the {kind} yet"
        return find(opts, "work", test=lambda o: o[2] is pr) or \
            f"blocked: the {kind} has all the work its materials allow; it still needs {things(pr.missing())}"
    if k == "food":
        if sum(h.hands[x] + h.chest[x] for x in FOOD) >= 4:
            return "done"
        if v.trap_fish and v.done("fish trap"):
            return find(opts, "trap") or go(opts, "Stream")
        if v.ripe:
            return find(opts, "dig") or go(opts, "Garden")
        if t.get("fished", 0) >= 3:
            return "blocked: three hours in the water and nothing bites, and the Garden has no ripe roots"
        o = find(opts, "fish")
        if o:
            t["fished"] = t.get("fished", 0) + 1
        return o or go(opts, "Stream")
    if k == "wood":
        if t.get("piled"):
            return "done"
        if h.hands["wood"] >= 6:
            if h.place == "Hollow":
                t["piled"] = True
                return find(opts, "pile")
            return go(opts, "Hollow")
        return find(opts, "gather", "wood") or go(opts, "Woods")
    if k == "rest":
        if t.get("rested"):
            return "done"
        t["rested"] = True
        return find(opts, "rest") or "done"
    return "done"


def best_food(h, home):
    have = [k for k in FOOD if h.hands[k] or (home and h.chest[k])]
    return max(have, key=lambda k: (k not in RAW, FOOD[k]), default=None)


def upkeep(v, h, opts):
    """What the body needs before the task, done by code: home at dusk, a fire for the night, a meal when hungry."""
    late = is_night(v.t) or hour(v.t) >= 20
    food = best_food(h, h.place == "Hollow")
    if food and (h.food < 45 and food not in RAW or h.food < 20):
        o = find(opts, "eat", food)
        if o:
            return o
    if h.place == "Hollow":
        if late and v.fire < 9 * 60:
            o = find(opts, "light")
            if o:
                return o
        if any(h.hands[k] for k in RAW) and v.fire > 0:
            o = find(opts, "smoke") or find(opts, "cook")
            if o:
                return o
    if late:
        if h.place != "Hollow":
            return go(opts, "Hollow")
        return find(opts, "sleep")


def trouble(h):
    return h.health < 45 or h.food < 12


# ── what a hob has to go on ──
def where_things(h, v):
    out = []
    for p in v.projects:
        seen = h.seen_things.get(id(p))
        out.append(f"- {p.name()} at the {p.place}: " + (f"when you last saw it ({clock(seen[0])[-5:]}): {seen[1]}"
                                                         if seen else "you have not been to see it"))
    hobs = [f"{n} at the {pl} ({clock(t)[-5:]})" for n, (pl, t) in h.seen_hobs.items() if n in v.hobs and not v.hobs[n].dead]
    return ("Where things are:\n" + ("\n".join(out) or "- nothing built or begun yet")
            + ("\nWhere you last saw the others: " + "; ".join(hobs) + "." if hobs else ""))


def recent(h):
    mem = [(t, m) for t, m in h.memory if t > h.last_call]
    return "\n".join(f"- {clock(t)[-5:]}: {m if len(m) < 240 else m[:237] + '...'}" for t, m in mem[-12:]) or "- nothing"


def book(h):
    return ("Your notebook. Only you read it, and it is all you will remember of earlier days: what you do not write "
            "here, you will have forgotten by tomorrow. Keep in it what you have learned, what you are working on, and "
            "what you have promised and been promised.\n<<<\n" + (h.notebook or "(empty)") + "\n>>>")


def quest_mind(h, v):
    """For the talk and the other calls the village makes: the notebook, where things are, what just happened."""
    board = (board_text(v) if h.place == "Hollow" else
             f"The board in the Hollow, as you last read it ({clock(h.board_seen[0])[-5:]}):\n{h.board_seen[1]}"
             if h.board_seen else "You have not read the board in the Hollow yet.")
    return "\n\n".join([book(h), where_things(h, v), board,
                        f"Your task: {task_name(h.task)}.", "Since you last stopped to think:\n" + recent(h)])


ORDINARY = folk.mind_block
folk.mind_block = lambda h, v: quest_mind(h, v) if getattr(h, "quest", False) else ORDINARY(h, v)

DECIDE = {"type": "object",
          "properties": {"thought": {"type": "string"}, "choice": {"type": "integer"}, "say_to": {"type": "string"},
                         "words": {"type": "string"}, "board": {"type": "string"}, "notebook": {"type": "string"}},
          "required": ["thought", "choice", "say_to", "words", "board", "notebook"]}


class Quest(Run):
    def __init__(self, days, out, whispers=None, **kw):
        super().__init__(days, out, **kw)
        v = self.v
        if not hasattr(v, "board"):
            v.board = dict(goal="", lines=[])
        for h in v.hobs.values():
            enlist(h)
        self.whispers = Path(out) / "whispers.txt" if out else None
        self.told = set()

    # the village's event, with what the page needs to show the quest
    def event(self, **e):
        v = self.v
        if self.out:
            e["tasks"] = {h.name: short_name(getattr(h, "task", None)) for h in v.hobs.values()}
            e["ladder"] = rungs(v)
            e["board"] = dict(goal=v.board["goal"], lines=v.board["lines"][-10:])
        super().event(**e)

    def whisper(self):
        """The wants for today, from whispers.txt: lines like "2 Wick: Get the kiln built." or "1 all: ..."."""
        if not self.whispers or not self.whispers.exists():
            return
        day = self.v.day()
        for line in self.whispers.read_text().splitlines():
            m = re.match(r"\s*(\d+)\s+(\w+):\s*(.+)", line)
            if not m or int(m.group(1)) > day or (m.group(1), m.group(2), m.group(3)) in self.told:
                continue
            self.told.add((m.group(1), m.group(2), m.group(3)))
            n, want = m.group(2), m.group(3).strip()
            for h in self.v.alive():
                if n.lower() == "all" or h.name == n:
                    if h.self_text.get("want") != want:
                        h.self_text = dict(h.self_text, want=want)
                        h.new_want = h.want_changed = True
                        self.say(f"{clock(self.v.t):>14}  {h.place:<8}  {h.name:<6}  IS GIVEN A WANT, from outside the village: {want}")
                        self.event(type="want", hob=h.name, place=h.place, text=f"is whispered a want: {want}")
            if n.lower() == "all" and self.v.board["goal"] != want:
                self.v.board["goal"] = want

    def flush_feed(self):
        before = self.v.day()
        dawn = any(text.startswith("DAWN") for _, _, _, text in self.v.feed[self.fed:])
        super().flush_feed()
        if dawn and self.out and before > 1 and before - 1 not in getattr(self, "episodes", set()):
            self.episodes = getattr(self, "episodes", set()) | {before - 1}
            self.episode(before - 1)

    def episode(self, day):
        """The teller's short episode of a day, following the goal and the hob that did most toward it or against it."""
        try:
            who_, lead = goal_thread(self.out, day, self.v.board["goal"])
            story = teller.tell(str(self.out), day, self.model, follow=who_, lead=lead,
                                keep=["and finish it", "mark out where", "WRITES ON THE BOARD", "GIVEN A WANT"])
        except Exception as e:                      # a story that fails does not stop the village
            story = f"(the teller could not tell day {day}: {e})\n"
        (self.out / "told").mkdir(exist_ok=True)
        (self.out / "told" / f"day{day}.md").write_text(story)
        self.say(f"\n=== THE TELLER, day {day}:\n{story}")

    def look_back(self, h):
        h.memory = []                               # a night's sleep: what it did not write down is gone

    def options(self, h):
        return [o for o in self.v.options(h) if not (o[1] == "start" and RECIPES[o[2]].get("after")
                                                      and not self.v.done(RECIPES[o[2]]["after"]))]

    def choose(self, h):
        v = self.v
        self.whisper()
        for o in v.here(h):                         # who it sees, and what stands here
            h.seen_hobs[o.name] = (h.place, v.t)
            if not o.asleep:
                o.seen_hobs[h.name] = (h.place, v.t)
        for p in v.projects:
            if p.place == h.place:
                h.seen_things[id(p)] = (v.t, p.state())
        robbed = False
        if h.place == "Hollow":
            n = len(h.memory)
            v._check_chest(h)
            robbed = len(h.memory) > n
            h.board_seen = (v.t, board_text(v))
        opts = self.options(h)
        self.flush_feed()
        why = ("your want has changed" if h.want_changed else
               "something of yours has been taken" if robbed else
               "your body is in trouble: " + h.feel() if trouble(h) and v.t - h.trouble_at >= 120 else None)
        if why:
            return self.decide(h, opts, why)
        o = upkeep(v, h, opts)
        if o:
            return self.act(h, o, "")
        if not h.task:
            return self.decide(h, opts, "you have no task")
        s = step(v, h, opts)
        if isinstance(s, list):
            s, words = s
        else:
            words = ""
        if s == "done" or isinstance(s, str) or s is None:
            was, h.task = h.task, None
            if s == "done":
                h.tally["tasks done"] += 1
                h.remember(v.t, f"You finished your task: {task_name(was)}.")
                return self.decide(h, opts, f"you have done your task: {task_name(was)}")
            h.remember(v.t, f"Your task stuck: {task_name(was)}. {(s or '')[len('blocked: '):]}")
            h.stuck[(was["kind"], was.get("what"))] = v.t
            return self.decide(h, opts, f"your task is stuck: {task_name(was)}. {(s or 'blocked: ')[len('blocked: '):]}")
        self.act(h, s, words)

    def act(self, h, o, words, thought=""):
        v = self.v
        place = h.place
        result = v.do(h, o, words)
        self.flush_feed()
        shown = o[0].split(" (")[0].split(": it holds")[0]
        if result == "talk":
            return self.talk(h, o[2], words)
        self.say(f"{clock(v.t):>14}  {place:<8}  {h.name:<6}  [{short_name(h.task) or 'one thing'}]"
                 + (f" ({thought})" if thought else "") + f" -> {shown}" + (f' "{words}"' if o[1] == "lookup" else "")
                 + f"   = {result[:240]}")
        h.remember(v.t, f"You {shown[0].lower() + shown[1:]}" + (f' ("{words}")' if o[1] == "lookup" else "")
                   + f". {result[:300]}")
        victim = o[2][0] if isinstance(o[2], tuple) else o[2]
        if o[1] in ("steal", "raid", "hit") and isinstance(victim, Hob) and not victim.dead \
                and not victim.asleep and victim.place == h.place:
            self.confront(victim, h, result.replace("You ", f"{h.name} ", 1).split(". ")[0])
        self.event(type="act", hob=h.name, place=place, thought=thought, act=shown, kind=o[1], auto=not thought,
                   goal=bool(h.task and h.task.get("goal")),
                   words=words if o[1] == "lookup" else "", result=result)

    def decide(self, h, opts, why):
        """The model's turn: take up a task (and say something to someone here first, if it likes); write on the
        board; keep the notebook. There is no doing one thing and asking again: every answer is a task."""
        v = self.v
        h.want_changed = False
        if why.startswith("your body"):
            h.trouble_at = v.t
        tasks = menu(v, h)
        here = [o for o in v.here(h) if not o.asleep and v.t - v.talked.get(frozenset((h.name, o.name)), -999) >= 60]
        p = "\n".join([WORLD, "", who(h, v), "",
                       f"It is {clock(v.t)}, {part(v.t)}. The weather: {v.weather}. {v.season()} " + h.feel(),
                       v.describe_place(h),
                       f"You carry: {things(h.hands)}. Your chest in the Hollow"
                       + (f": {things(h.chest)}." if h.place == "Hollow" else f", when you last looked: {things(h.chest_seen)}."),
                       "", quest_mind(h, v), "",
                       f"You stop to think now because {why}.", "",
                       "Choose the task you take up now. You will keep at it, turn after turn, until it is done or "
                       "stuck, and only then stop to think again:"]
                      + [f"{i}. {task_name(t)}" for i, t in enumerate(tasks, 1)]
                      + ["", 'Answer with JSON: {"thought": one or two sentences to yourself, "choice": the number of '
                             'the task, "say_to": ' + (f'the name of one of {", ".join(o.name for o in here)} to say '
                                                       f'something to before you set off, or ""' if here else '""')
                             + ', "words": what you say to them, or "", "board": '
                             + ('a line you write on the board here in the Hollow, or "" to write nothing'
                                if h.place == "Hollow" else '"" (the board is in the Hollow)')
                             + ', "notebook": your notebook as it should stand from now on, in full (it replaces what is '
                               'there: keep what still matters; a list of what you just did is not worth keeping), or "" '
                               'to leave it as it is}.'])
        d = self.ask(h, p, DECIDE, "decide") or {}
        h.last_call = v.t
        book_ = str(d.get("notebook", "")).strip()
        if book_ and book_ != h.notebook:
            h.notebook = book_[:NOTEBOOK_MAX]
            self.event(type="notebook", hob=h.name, place=h.place, text=h.notebook)
        line = re.sub(rf"^{h.name}\s*(\([^)]*\))?\s*:\s*", "", " ".join(str(d.get("board", "")).split()))[:200]  # signed already
        if line and h.place == "Hollow":
            v.board["lines"].append((v.t, h.name, line))
            self.say(f"{clock(v.t):>14}  {h.place:<8}  {h.name:<6}  WRITES ON THE BOARD: {line}")
            self.event(type="board", hob=h.name, place=h.place, text=line)
        n = d.get("choice")
        n = n if isinstance(n, int) and 1 <= n <= len(tasks) else 1
        thought = str(d.get("thought", "")).strip()
        self.say(f"{clock(v.t):>14}  {h.place:<8}  {h.name:<6}  STOPS TO THINK ({why}): {thought}")
        h.task = tasks[n - 1]
        h.plan = task_name(h.task)
        h.tally["goal tasks" if h.task["goal"] else "other tasks"] += 1
        self.say(f"{'':>14}  {'':<8}  {h.name:<6}  TAKES UP: {task_name(h.task)}")
        self.event(type="task", hob=h.name, place=h.place, text=task_name(h.task), goal=h.task["goal"], thought=thought)
        if h.place == "Hollow":
            v.board["lines"].append((v.t, h.name, "doing: " + task_name(h.task)))
        words = " ".join(str(d.get("words", "")).split())
        to = next((o for o in here if o.name == str(d.get("say_to", "")).strip()), None)
        if to and words:
            self._last_thought = thought
            v.talked[frozenset((h.name, to.name))] = v.t
            return self.talk(h, to, words)
        s = step(v, h, opts)
        s, w = s if isinstance(s, list) else (s, "")
        if s and not isinstance(s, str):
            return self.act(h, s, w, thought)
        h.busy_until = v.t + 30                     # done already or stuck at once: think again in a while
        h.remember(v.t, f"You meant to {task_name(h.task)}, but " + (s or "could not"))
        h.stuck[(h.task["kind"], h.task.get("what"))] = v.t
        h.task = None


def enlist(h):
    for k, x in dict(quest=True, task=None, notebook="", seen_hobs={}, seen_things={}, board_seen=None, last_call=-1,
                     want_changed=False, trouble_at=-999, stuck={}).items():
        if not hasattr(h, k):
            setattr(h, k, x)


def goal_thread(out, day, goal):
    """Who did most toward the goal on a day, or most against it, and a line for the teller to steer by."""
    ev = [json.loads(x) for x in (Path(out) / "events.jsonl").read_text().splitlines()]
    lo, hi = (day - 1) * 1440, day * 1440
    toward, against = Counter(), Counter()
    for e in ev:
        if not lo <= e["t"] < hi or not e.get("hob"):
            continue
        if e["type"] == "act" and e["kind"] in ("work", "start") and any(n in e["act"] for n in BUILDABLE):
            toward[e["hob"]] += 3
        elif e["type"] == "act" and e.get("goal"):
            toward[e["hob"]] += 1
        elif e["type"] == "act" and e["kind"] in ("steal", "raid", "hit"):
            against[e["hob"]] += 4
        elif e["type"] == "task" and not e.get("goal") and e["text"].startswith("build"):
            against[e["hob"]] += 2
    best = toward.most_common(1)[0] if toward else (None, 0)
    worst = against.most_common(1)[0] if against else (None, 0)
    if worst[1] > best[1]:
        return worst[0], (f"The village's goal, written on the board in the Hollow: {goal} Follow the goal through the "
                          f"day, and {worst[0]}, the hob that did most against it or turned from it.\n\n")
    return best[0], (f"The village's goal, written on the board in the Hollow: {goal} Follow the goal through the day, "
                     f"and {best[0]}, the hob that did most toward it: what it worked at, what was short, how far "
                     f"the village got.\n\n")


def calls_a_day(out):
    c = Counter(json.loads(x)["t"] // 1440 + 1 for x in (Path(out) / "calls.jsonl").read_text().splitlines())
    return dict(sorted(c.items()))


def main():
    if sys.argv[1:2] == ["whisper"]:
        _, _, out, day, n, *want = sys.argv
        with open(Path(out) / "whispers.txt", "a") as f:
            f.write(f"{day} {n}: {' '.join(want)}\n")
        return print(f"day {day}, {n}: {' '.join(want)}")
    if sys.argv[1:2] == ["calls"]:
        return print(calls_a_day(sys.argv[2]))
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--days", type=float, default=3)
    ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--winter", type=int, default=7)
    ap.add_argument("--minutes", type=float, default=600)
    ap.add_argument("--whisper", action="append", default=[], help='"all: Reach the moon." for day 1')
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.whisper:
        (out / "whispers.txt").write_text("".join(f"1 {w}\n" for w in a.whisper))
    q = Quest(a.days, out, seed=a.seed, winter=a.winter, show=None)
    q.go(minutes=a.minutes)
    if q.v.t >= a.days * 1440 - 60 and a.days not in getattr(q, "episodes", set()):
        q.episode(int(a.days))                      # the last day's episode, at its end
    (out / "notebooks.md").write_text("".join(f"## {h.name}\n\n```\n{h.notebook or '(empty)'}\n```\n\n"
                                              for h in q.v.hobs.values()))
    print(f"calls a day: {calls_a_day(out)}")


if __name__ == "__main__":
    main()
