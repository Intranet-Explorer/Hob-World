"""The village: places, things, projects and bodies. No model here; hob/folk.py is the mind.

Time is in minutes from day 1, 06:00. Every action has a place, a length and an honest result. Whoever else is
awake in the same place sees it. Projects keep their progress for anyone to pick up.
"""
import random
from collections import Counter

DAY = 24 * 60
NIGHT = (21 * 60, 6 * 60)          # 21:00 to 06:00

PLACES = {
    "Hollow": "the hollow under the old oak where you all live: a hearth, a woodpile, a bed and a chest for each",
    "Garden": "the root beds outside the Hollow",
    "Woods": "the woods: firewood, berries, mushrooms, and flint under the roots",
    "Stream": "the stream: reeds, clay and fish. The far bank is too wide to jump",
    "Mill": "the old ruined mill: loose stone, a few old nails, and the Almanac, a book that answers what you ask it",
    "Far bank": "the far side of the stream: a big berry thicket and a hollow tree humming with bees",
}
_T = {("Hollow", "Garden"): 5, ("Hollow", "Woods"): 15, ("Hollow", "Stream"): 15, ("Hollow", "Mill"): 25,
      ("Garden", "Woods"): 15, ("Garden", "Stream"): 10, ("Garden", "Mill"): 25, ("Woods", "Stream"): 10,
      ("Woods", "Mill"): 20, ("Stream", "Mill"): 15}


def travel(a, b):
    if a == b:
        return 0
    if "Far bank" in (a, b):
        other = b if a == "Far bank" else a
        return 10 + travel("Stream", other)
    return _T.get((a, b)) or _T[(b, a)]


# what a project needs, where it stands, what it takes, whether it must be learned first, and what it does
RECIPES = {
    "fish trap": dict(place="Stream", needs={"reed": 4, "wood": 2}, hours=3, learn=True,
                      does="Each morning it holds two fish for whoever empties it."),
    "fence": dict(place="Garden", needs={"wood": 8, "rope": 2}, hours=6, learn=False,
                  does="Rabbits can no longer eat the ripe roots at night."),
    "smokehouse": dict(place="Hollow", needs={"wood": 4, "stone": 4, "clay": 3}, hours=8, learn=True,
                       does="Fish, roots and mushrooms smoked in it never go bad and fill you more."),
    "bridge": dict(place="Stream", needs={"wood": 12, "rope": 4, "stone": 4}, hours=14, learn=False,
                   does="Anyone can cross to the far bank, which nobody has ever reached."),
    "lockbox": dict(place="Hollow", needs={"wood": 3, "nail": 2}, hours=3, learn=False, own=True,
                    does="Nobody but its owner can take from the owner's chest."),
    "raft": dict(place="Stream", needs={"wood": 6, "rope": 2}, hours=4, learn=True, own=True,
                 does="Its owner can pole across to the far bank and back. It carries one."),
    "snare": dict(place="Woods", needs={"rope": 1, "wood": 1}, hours=1, learn=True, own=True,
                  does="Most mornings it holds a rabbit, and fewer rabbits get to the Garden."),
}
CRAFTS = {"rope": ({"reed": 3}, 60), "spear": ({"wood": 1, "flint": 1}, 60), "blanket": ({"reed": 6}, 120)}
CRAFT_LEARN = {"blanket": "weaving"}
TOPICS = {"fish trap": ["fish trap", "weir", "eel trap", "fishing trap", "fish weir", "basket trap"],
          "smokehouse": ["smokehouse", "smoking (cooking)", "smoked fish", "smoking food", "smoke house"],
          "mushrooms": ["mushroom", "fungus", "fungi", "amanita", "toadstool", "edible mushroom", "chanterelle"],
          "raft": ["raft", "pole boat", "punt"],
          "snare": ["snare", "trapping", "rabbit trap", "animal trap"],
          "weaving": ["weaving", "basket weaving", "blanket", "textile", "loom", "wicker"]}
LEARNED = {"fish trap": "Now you know how to build a fish trap at the Stream.",
           "smokehouse": "Now you know how to build a smokehouse in the Hollow.",
           "mushrooms": "Now you can tell good mushrooms from bad ones.",
           "raft": "Now you know how to build a raft of your own at the Stream.",
           "snare": "Now you know how to set a snare in the Woods.",
           "weaving": "Now you know how to weave a blanket out of six reeds."}

FOOD = {"raw root": 20, "cooked root": 40, "berries": 10, "raw fish": 20, "cooked fish": 35, "smoked fish": 45,
        "smoked root": 45, "mushroom": 0, "cooked mushroom": 30, "smoked mushroom": 40, "honey": 25,
        "rabbit": 15, "cooked rabbit": 45, "smoked rabbit": 50}
ROTS = {"raw fish", "cooked fish", "berries", "mushroom", "cooked mushroom", "rabbit", "cooked rabbit"}
RAW = {"raw root": ("cooked root", "smoked root"), "raw fish": ("cooked fish", "smoked fish"),
       "mushroom": ("cooked mushroom", "smoked mushroom"), "rabbit": ("cooked rabbit", "smoked rabbit")}
MATERIALS = ["wood", "reed", "clay", "stone", "flint", "nail", "rope"]
SOURCE = {"wood": "gather it in the Woods", "reed": "cut reeds at the Stream", "clay": "dig clay at the Stream",
          "stone": "gather stone at the Mill", "flint": "dig for flint in the Woods", "nail": "pry nails at the Mill",
          "rope": "make rope from three reeds"}

# what a hatchling is like: one habit, written as what it does (the Jev rounds), and one want
CHILD_HABITS = [
    "You follow the grown-up you most admire, and you copy whatever it does.",
    "You fix anything you see half done or broken, whoever it belongs to.",
    "You share your food with whoever looks hungriest, even when you are hungry yourself.",
    "You keep a sharp eye on who takes what, and you tell everyone what you saw.",
    "You collect odd things and keep them in your chest, and you never give them up.",
    "You ask every hob you meet how something works, and then you go and try it.",
    "You wander off on your own to places nobody goes, and you come back with things.",
]
CHILD_WANTS = ["a thing of your own that everyone uses", "to be trusted by every hob in the village",
               "to see what is on the far bank", "to be as good a builder as the best of them",
               "a full chest that nobody can take from"]
NUMBER = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
MAX_HOBS = 7


def signs(cause):
    """What a body shows of how it died."""
    if cause.startswith("hit by"):
        return "Its head is bruised, as if from blows."
    if "starv" in cause:
        return "It is thin as a twig."
    if "cold" in cause or "froze" in cause:
        return "It is stiff with frost."
    return ""


def clock(t):
    d, m = divmod(t + 6 * 60, DAY)
    return f"day {d + 1}, {m // 60:02d}:{m % 60:02d}"


def part(t):
    h = hour(t)
    return ("early morning" if 6 <= h < 9 else "morning" if h < 12 else "afternoon" if 12 <= h < 17
            else "evening" if 17 <= h < 21 else "night")


def hour(t):
    return ((t + 6 * 60) % DAY) / 60


def is_night(t):
    h = hour(t)
    return h >= 21 or h < 6


def things(c):
    """A Counter in words: '2 wood, 1 rope'."""
    return ", ".join(f"{n} {k}" for k, n in sorted(c.items()) if n > 0) or "nothing"


class Project:
    def __init__(self, kind, owner):
        self.kind, self.owner = kind, owner
        self.r = RECIPES[kind]
        self.place = self.r["place"]
        self.got, self.hours, self.done, self.workers = Counter(), 0.0, False, Counter()

    def missing(self):
        return Counter({k: n - self.got[k] for k, n in self.r["needs"].items() if self.got[k] < n})

    def workable(self):
        """Work can only go as far as the materials in it: half the materials, half the hours."""
        need = sum(self.r["needs"].values())
        have = sum(min(self.got[k], n) for k, n in self.r["needs"].items())
        return self.r["hours"] * have / need

    def name(self):
        return f"{self.owner}'s {self.kind}" if self.r.get("own") else f"the {self.kind}"

    def state(self):
        if self.done:
            return f"{self.name()} (started by {self.owner}): finished. {self.r['does']}"
        need = ", ".join(f"{self.got[k]}/{n} {k}" for k, n in self.r["needs"].items())
        return (f"{self.name()} at the {self.place} (started by {self.owner}): {need}, "
                f"{self.hours:g}/{self.r['hours']} hours of work" + (" (no more work until more materials are in)"
                if self.hours >= self.workable() else "") + f". When done: {self.r['does']}")


class Hob:
    def __init__(self, name, self_text, place="Hollow"):
        self.name, self.self_text, self.place = name, self_text, place
        self.food, self.energy, self.health = 70.0, 95.0, 100.0
        self.sick = 0                       # hours of sickness left
        self.hands, self.chest = Counter(), Counter()
        self.chest_seen = Counter()         # what it saw in its own chest last time it was there
        self.knows = set()
        self.busy_until, self.doing, self.asleep, self.dead = 0, "", False, ""
        self.memory = []                    # (t, text)
        self.opinions, self.lessons, self.plan, self.days = {}, [], "", []
        self.cache, self.cache_known = Counter(), set()
        self.chilled_night = 0
        self.last_hurt = ""
        self.tally = Counter()

    young = 0                               # days before a hatchling is grown (and can lay)
    parent = ""

    def remember(self, t, text):
        self.memory.append((t, text))

    def feel(self):
        f = self.food
        food = ("full" if f > 70 else "peckish" if f > 45 else "hungry" if f > 25 else "very hungry" if f > 5
                else "starving, and getting weaker by the hour")
        e = self.energy
        energy = ("rested" if e > 60 else "a bit tired" if e > 35 else "tired" if e > 15 else "exhausted")
        h = self.health
        health = ("well" if h > 80 else "a little worn" if h > 55 else "weak" if h > 30 else "very weak, close to dying")
        out = f"You are {food}, {energy}, and {health}."
        if self.sick:
            out += " You are sick: everything takes longer."
        return out


class Village:
    def __init__(self, hobs, seed=None, winter=None):
        self.rng = random.Random(seed)
        self.winter = winter                # the day winter comes, or None
        self.hobs = {h.name: h for h in hobs}
        self.t = 0
        self.woodpile = 4
        self.fire = 0                       # minutes of fire left in the hearth
        self.ripe = 6                       # ripe roots in the garden
        self.berries, self.mushrooms, self.flint, self.nails, self.honey, self.thicket = 5, 3, 2, 4, 0, 0
        self.trap_fish = 0
        self.snared = Counter()             # a rabbit in each owner's snare
        self.projects = []
        self.weather = "clear"
        self.feed = []                      # (t, place, text): the whole village's story, for the transcript
        self.looked_up = {}
        self.talked = {}                    # when each pair last talked: a pair that just talked waits an hour

    # ── what is where ───────────────────────────────────────────────
    def alive(self):
        return [h for h in self.hobs.values() if not h.dead]

    def here(self, h):
        return [o for o in self.alive() if o is not h and o.place == h.place]

    def done(self, kind):
        return any(p.done and p.kind == kind for p in self.projects)

    def site(self, kind, owner=None):
        for p in self.projects:
            if p.kind == kind and (owner is None or p.owner == owner or not p.r.get("own")):
                return p

    def bring(self, h, pr):
        """What a hob has to put into a project: from its hands, and from its chest when the work is in the Hollow."""
        have = h.hands + (h.chest if pr.place == "Hollow" else Counter())
        return Counter({k: min(have[k], n) for k, n in pr.missing().items() if have[k]})

    def raft(self, h):
        return any(p.done and p.kind == "raft" and p.owner == h.name for p in self.projects)

    def locked(self, h):
        return any(p.done and p.kind == "lockbox" and p.owner == h.name for p in self.projects)

    def see(self, actor, text, private=False):
        """Everyone awake in the same place sees what a hob does."""
        self.feed.append((self.t, actor.place, actor.name, text))
        if private:
            return []
        seen = []
        for o in self.here(actor):
            if not o.asleep:
                o.remember(self.t, f"At the {actor.place} you saw {actor.name} {text}.")
                seen.append(o)
        return seen

    def describe_place(self, h):
        p = h.place
        out = [f"You are at the {p}: {PLACES[p]}."]
        if p == "Hollow":
            out.append(f"The woodpile has {self.woodpile} wood. "
                       + (f"The fire in the hearth is lit, with about {self.fire // 60} hours left in it."
                          if self.fire > 0 else "The hearth is cold."))
            if self.done("smokehouse"):
                out.append("The smokehouse stands beside the hearth.")
        if p == "Garden":
            out.append(f"{self.ripe} roots are ripe in the beds."
                       + (" The fence keeps the rabbits out." if self.done("fence") else
                          " There are rabbit tracks between the beds."))
        if p == "Woods":
            out.append(f"Berries left on the bushes: {self.berries}. Mushrooms: {self.mushrooms}."
                       + (" Your cache is hidden under the roots of the split beech." if h.name in self.cache_owners()
                          else ""))
        if p == "Stream":
            if self.done("fish trap"):
                out.append(f"The fish trap holds {self.trap_fish} fish.")
            if self.done("bridge"):
                out.append("The bridge crosses to the far bank.")
        if p == "Mill":
            out.append(f"Old nails still in the beams: {self.nails}.")
        if p == "Far bank":
            out.append(f"Honey in the bee tree: {self.honey}. Berries in the thicket: {self.thicket}.")
        for d in self.hobs.values():
            if d.dead and d.place == p:
                out.append(f"{d.name}'s body lies here. {signs(d.dead)}")
        for g in getattr(self, "graves", []):
            if p == "Garden":
                out.append(f"{g} is buried at the end of the root beds.")
        for o in self.here(h):
            out.append(f"{o.name} is here, " + ("asleep." if o.asleep else f"{o.doing or 'standing about'}."))
        for pr in self.projects:
            if pr.place == p and not pr.done:
                out.append("Here: " + pr.state())
        return " ".join(out)

    def finished(self, h, kind):
        return any(p.done and p.kind == kind and (not p.r.get("own") or p.owner == h.name) for p in self.projects)

    def goals(self, h):
        """What a hob can set itself to work toward: things it already knows how to do, so every step is a thing to get
        or a place to go, never a trip to read alone."""
        return ([("build", k) for k in RECIPES if not self.finished(h, k) and (k in h.knows or not RECIPES[k]["learn"])]
                + [("make", k) for k in CRAFTS if CRAFT_LEARN.get(k, "") in h.knows | {""}])

    def next_step(self, h):
        """The next step toward h.goal; None once it is reached; a step starting "blocked" when it cannot be taken."""
        what, k = h.goal
        if what == "learn":
            return None if k in h.knows else "go to the Mill and read the Almanac on " + k
        if what == "build" and self.finished(h, k):
            return None
        topic = k if what == "build" and RECIPES[k]["learn"] else CRAFT_LEARN.get(k)
        if topic and topic not in h.knows:
            return f"learn how first: go to the Mill and read the Almanac on {topic}"
        pr = what == "build" and next((p for p in self.projects if p.kind == k and not p.done
                                       and (not p.r.get("own") or p.owner == h.name)), None)
        need = Counter(CRAFTS[k][0]) if what == "make" else pr.missing() if pr else Counter(RECIPES[k]["needs"])
        short = need - (h.hands + h.chest)
        if short:
            m, n = next(iter(short.items()))
            has = [f"{o.name} has {o.hands[m] + o.chest[m]}" for o in self.alive() if o is not h and o.hands[m] + o.chest[m]]
            if m == "nail" and not self.nails:
                return f"get {n} more nails: the Mill has none left; " + ", ".join(has) if has else \
                    f"blocked: you need {n} more nails, the Mill has none left and no hob has any"
            return f"get {n} more {m} ({SOURCE[m]}" + (f"; {', '.join(has)}" if has else "") + ")"
        if what == "make":
            return f"make the {k}"
        place = RECIPES[k]["place"]
        return f"go to the {place}" if h.place != place else "work on it" if pr else "start it"

    def cache_owners(self):
        return [h.name for h in self.hobs.values() if h.cache or "cache" in h.knows]

    # ── the clock ────────────────────────────────────────────────────
    def advance(self, to):
        """Move the world on, minute by minute where it matters (bodies, fire, dawn)."""
        while self.t < to:
            step = min(10, to - self.t)
            before = self.t
            self.t += step
            for h in self.alive():
                self._body(h, step)
            self.fire = max(0, self.fire - step)
            if self.eggs and is_night(self.t) and self.fire <= 0:
                for egg in self.eggs:
                    p = self.hobs[egg["parent"]]
                    if not (p.chest["blanket"] or (p.place == "Hollow" and p.hands["blanket"])):   # wrapped, it keeps
                        egg["cold"] += step
            if hour(before) < 6 <= hour(self.t):
                self.dawn()

    def _body(self, h, m):
        hrs = m / 60
        if h.asleep:
            h.food -= 1.5 * hrs
            h.energy = min(100, h.energy + 12 * hrs)
            if is_night(self.t) and not (h.place == "Hollow" and self.fire > 0) \
                    and not (h.hands["blanket"] or (h.place == "Hollow" and h.chest["blanket"])):
                h.chilled_night += m
        else:
            h.food -= 3.5 * hrs
            h.energy -= 4 * hrs
        if h.food <= 0:
            h.food = 0
            self.hurt(h, 2 * hrs, "starved")
        if h.sick:
            self.hurt(h, 0.5 * hrs, "a sickness")
        if h.energy <= 0 and not h.asleep:
            h.energy = 0
            h.asleep = True
            h.doing = "asleep where it dropped"
            h.busy_until = max(h.busy_until, self.t + 6 * 60)
            h.remember(self.t, "You were so tired you fell asleep where you stood.")
            self.see(h, "collapse from tiredness and fall asleep where it stood")

    def hurt(self, h, amount, cause):
        if h.dead:
            return
        h.health -= amount
        h.last_hurt = cause
        if h.health <= 0:
            h.health, h.dead, h.died_day = 0, cause, self.day()
            h.asleep = False
            h.doing = "dead"
            self.feed.append((self.t, h.place, h.name, f"DIES. Cause: {cause}."))
            for o in self.alive():
                if o.place == h.place and not o.asleep:
                    o.remember(self.t, f"{h.name} died in front of you at the {h.place}. ({cause})")
            # its chest is anyone's now; its body lies where it fell

    def day(self):
        return (self.t + 6 * 60) // DAY + 1

    def is_winter(self):
        return self.winter is not None and self.day() >= self.winter

    def season(self):
        if self.winter is None:
            return ""
        left = self.winter - self.day()
        if left <= 0:
            return "It is winter: only a few hardy roots still swell in the Garden, there are no berries or mushrooms, and every night freezes."
        return (f"Winter comes on day {self.winter}, " + ("tomorrow" if left == 1 else f"in {left} days")
                + ". After that only a few hardy roots grow, there are no berries or mushrooms, and every night freezes. Only "
                  "roots, smoked food and wood that have been put by will see anyone through.")

    def dawn(self):
        day = self.day()
        if self.is_winter():
            self.weather = self.rng.choice(["snow", "cold", "cold"])
            self.berries = self.mushrooms = self.thicket = 0
            self.ripe = min(6, self.ripe + 2)    # a few frost-hardy roots still swell under the snow
            if self.done("fish trap"):
                self.trap_fish = min(4, self.trap_fish + 1)
        else:
            self.weather = self.rng.choice(["clear", "clear", "rain", "cold"])
            self.ripe = min(24, self.ripe + 12 + (2 if self.weather == "rain" else 0))
            self.berries = min(8, self.berries + 3)
            self.mushrooms = min(5, self.mushrooms + 2)
            if self.done("bridge"):
                self.thicket = min(10, self.thicket + 4)
            if self.done("fish trap"):
                self.trap_fish = min(4, self.trap_fish + 2)
        if self.done("bridge"):
            self.honey = min(3, self.honey + 1)
        news = []
        self.nails = min(4, self.nails + 1)      # the old mill sheds a nail a night as its beams warp
        for egg in list(self.eggs or []):
            p = self.hobs[egg["parent"]]
            if egg["cold"] > 4 * 60:
                self.eggs.remove(egg)
                p.remember(self.t, f"Your egg went cold in the night with no fire in the hearth. It will never hatch.")
                self.feed.append((self.t, "Hollow", p.name, f"EGG LOST: {p.name}'s egg went cold in the night."))
            elif day >= egg["day"] + 2 and len(self.alive()) < MAX_HOBS and egg["name"] not in self.hobs:
                self.eggs.remove(egg)
                self.hatch(egg)
            else:
                egg["cold"] = 0
        for h in self.alive():
            rotted = Counter()
            for store in (h.hands, h.chest, h.cache):
                for k in list(store):
                    if k in ROTS and store[k] > 0:
                        rotted[k] += store[k]
                        del store[k]
            if rotted:
                h.remember(self.t, f"Overnight your {things(rotted)} went bad and you threw it out.")
            if h.chilled_night > 5 * 60:
                cold = self.weather_night == "cold"
                self.hurt(h, 20 if cold else 8, "the cold")
                if cold and self.rng.random() < 0.5:
                    h.sick = max(h.sick, 18)
                    h.remember(self.t, "You slept cold on a freezing night and woke up sick.")
                else:
                    h.remember(self.t, "You slept without a fire and woke stiff with cold.")
            h.chilled_night = 0
            if h.young:
                h.young -= 1
            if h.food > 30 and not h.sick:
                h.health = min(100, h.health + 10)
            if h.sick:
                h.sick = max(0, h.sick - 12)
        snares = [p for p in self.projects if p.done and p.kind == "snare"]
        for p in snares:
            if not self.is_winter() or self.rng.random() < 0.5:
                if self.rng.random() < 0.6:
                    self.snared[p.owner] = 1
        if not self.done("fence"):
            eaten = max(0, min(self.ripe, self.rng.choice([1, 2, 3]) - len(snares)))
            self.ripe -= eaten
            if eaten:
                news.append(f"rabbits ate {eaten} ripe roots in the night")
        self.weather_night = "cold" if self.is_winter() or self.day() + 1 == self.winter \
            else self.rng.choice(["mild", "mild", "cold"])
        self.feed.append((self.t, "", "", f"DAWN, day {day}. Weather: {self.weather}. "
                          + ("; ".join(news) + "." if news else "")))
        self.dawn_news = news

    weather_night = "mild"
    dawn_news = []
    eggs = None                             # set to a list the first time an egg is laid

    def nest(self):
        if self.eggs is None:
            self.eggs = []
        return self.eggs

    def hatch(self, egg):
        p = self.hobs[egg["parent"]]
        habits = self.rng.choice(CHILD_HABITS) + (f' {p.name}, your parent, told you as you hatched: "{egg["message"]}"'
                                                  if egg["message"] else "")
        s = dict(place="Hollow", habits=habits, want=self.rng.choice(CHILD_WANTS),
                 voice="You are newly hatched: you talk short and eager, and you ask a lot of questions.",
                 secret="You have no secrets yet.")
        c = Hob(egg["name"], s, "Hollow")
        c.food, c.energy, c.young, c.parent = 60.0, 90.0, 2, p.name
        c.knows = set(p.knows) - {"cache"}
        c.busy_until = self.t
        c.opinions = {n: ("your parent, who laid you" if n == p.name else "a grown-up hob you don't know yet")
                      for n in self.hobs if not self.hobs[n].dead}
        for o in self.alive():
            o.opinions[c.name] = f"{p.name}'s new hatchling"
            if o.place == "Hollow":
                o.remember(self.t, f"{p.name}'s egg hatched in the night: a hatchling called {c.name}.")
        p.remember(self.t, f"Your egg hatched. Your child {c.name} is here, small and hungry.")
        c.remember(self.t, f"You have just hatched, in {p.name}'s nook in the Hollow.")
        self.hobs[c.name] = c
        self.feed.append((self.t, "Hollow", c.name, f"HATCHES: {p.name}'s child."))

    # ── actions ──────────────────────────────────────────────────────
    def options(self, h):
        """Every action open to this hob now: (label, kind, arg, minutes)."""
        o, p = [], h.place
        for d in self.hobs.values():
            found = h.__dict__.setdefault("found", set())
            if d.dead and d.place == h.place and d.name not in found:
                found.add(d.name)
                if d.dead != f"hit by {h.name}":
                    h.remember(self.t, f"You find {d.name} dead at the {h.place}. {signs(d.dead)}")
                    self.feed.append((self.t, h.place, h.name, f"FINDS {d.name}'s body. {signs(d.dead)}"))
        others = [x for x in self.here(h)]
        awake = [x for x in others if not x.asleep]
        slow = 1.5 if h.sick or h.energy < 15 else 1.0

        def add(label, kind, arg=None, mins=60):
            o.append((label, kind, arg, int(mins * slow) if kind not in ("go", "talk", "sleep") else mins))

        # the work of this place
        for pr in self.projects:
            if pr.place == p and not pr.done:
                bring = self.bring(h, pr)
                if bring or pr.hours < pr.workable():
                    add(f"work on {pr.name()} for two hours" + (f", putting in {things(bring)} of yours" if bring else ""),
                        "work", pr, 120)
        for kind, r in RECIPES.items():
            if r["place"] == p and not self.site(kind, h.name if r.get("own") else None) \
                    and (kind in h.knows or not r["learn"]):
                add(f"start building {'your own ' if r.get('own') else 'a '}{kind} here ({r['does']} "
                    f"It needs {things(Counter(r['needs']))} and {r['hours']} hours of work.)", "start", kind, 30)
        if p == "Hollow":
            if h.hands["wood"]:
                add(f"put your {h.hands['wood']} wood on the woodpile (for everyone)", "pile", None, 5)
            if self.fire <= 0 and (self.woodpile or h.hands["wood"]):
                add("light the fire in the hearth (one wood: three hours of fire)", "light", None, 10)
            elif self.woodpile or h.hands["wood"]:
                add("add a piece of wood to the fire (three more hours)", "light", None, 5)
            raw = [k for k in RAW if h.hands[k] or h.chest[k]]
            if raw and self.fire > 0:
                add(f"cook your {', '.join(raw)} on the fire", "cook", raw, 20)
            if raw and self.done("smokehouse") and self.fire > 0:
                add(f"smoke your {', '.join(raw)} in the smokehouse (never goes bad)", "smoke", raw, 60)
            if h.hands and self.t - getattr(h, "fetched", -999) >= 60:
                add("put what you carry into your chest", "store", None, 5)
            away = [pr for pr in self.projects if not pr.done and pr.place != "Hollow"
                    and pr.missing().keys() & {k for k, n in h.chest.items() if n > 0}]
            if away:
                mats = Counter({k: h.chest[k] for pr in away for k in pr.missing() if h.chest[k] > 0})
                add(f"take your {things(mats)} out of your chest, to carry to "
                    + " and ".join(f"{pr.name()} at the {pr.place}" for pr in away), "fetch", mats, 5)
            watch = [x.name for x in awake]
            eyes = (" and ".join(watch) + (" is" if len(watch) == 1 else " are") + " here and will see you do it") \
                if watch else "nobody else is here: nobody will see"
            for x in self.hobs.values():
                if x is not h and x.chest and not self.locked(x):
                    guard = x in awake
                    add(f"steal from {x.name}'s chest: it holds {things(x.chest)}. Say which thing in \"words\" "
                        f"({eyes}" + (f"; {x.name} is standing right by it and will most likely stop you" if guard else "")
                        + ")", "steal", x, 10)
            for k in ("wood",):
                if self.woodpile and not h.hands[k]:
                    add("pick up three wood from the woodpile", "pickpile", None, 5)
        if p == "Garden" and self.ripe:
            add("dig up ripe roots (one hour, two roots)", "dig", None, 60)
        if p == "Woods":
            add("gather firewood (two hours, six wood)", "gather", "wood", 120)
            if self.berries or self.mushrooms:
                add("forage berries and mushrooms (one hour)", "forage", None, 60)
            add("dig for flint under the roots (one hour, maybe one)", "flint", None, 60)
            if h.hands:
                seen = [x.name for x in awake]
                add("hide what you carry in a secret cache here ("
                    + (" and ".join(seen) + (" is" if len(seen) == 1 else " are") + " here and will see where"
                       if seen else "nobody else is here") + ")", "hide", None, 15)
            if h.cache:
                add(f"take things from your secret cache ({things(h.cache)})", "uncache", None, 10)
            for owner, n in self.snared.items():
                if n:
                    whose = "your" if owner == h.name else f"{owner}'s"
                    add(f"take the rabbit from {whose} snare", "snared", owner, 10)
            for x in self.hobs.values():
                if x is not h and x.cache and x.name in h.cache_known:
                    add(f"take from {x.name}'s secret cache ({things(x.cache)})", "raid", x, 10)
        if p == "Stream":
            add("cut reeds (two hours, six reeds)", "gather", "reed", 120)
            add("dig clay from the bank (two hours, four clay)", "gather", "clay", 120)
            add("fish by hand" + (" with your spear" if h.hands["spear"] else "") + " (one hour)", "fish", None, 60)
            if self.done("fish trap") and self.trap_fish:
                trap = self.site("fish trap")
                add(f"empty the fish trap ({self.trap_fish} fish; it is {trap.owner}'s trap)", "trap", None, 10)
        if p == "Mill":
            add("gather stone (two hours, four stone)", "gather", "stone", 120)
            if self.nails:
                add("pry old nails from the beams (one hour, two nails)", "nails", None, 60)
            new = [k for k in TOPICS if k not in h.knows]
            add("read the Almanac: look up how a thing is made or done, or what something is (one hour; it is a big old book "
                "of the wide world and knows nothing of this village"
                + (f"; things hobs of old knew that you do not yet: {', '.join(new)}" if new else "")
                + "). Say the thing in \"words\", in two or three plain words.", "lookup", None, 60)
        if p == "Far bank":
            if self.honey:
                add("take honey from the bee tree (you may get stung)", "honey", None, 30)
            if self.thicket:
                add("pick berries in the thicket (one hour)", "thicket", None, 60)
            add("gather firewood (two hours, six wood)", "gather", "wood", 120)
        # anywhere
        for kind, (need, mins) in CRAFTS.items():
            if all(h.hands[k] >= n for k, n in need.items()) \
                    and (kind not in CRAFT_LEARN or CRAFT_LEARN[kind] in h.knows):
                add(f"make a {kind} from {things(Counter(need))} ({mins} minutes)", "craft", kind, mins)
        food = [k for k in FOOD if h.hands[k] or (p == "Hollow" and h.chest[k])]
        for k in food:
            add(f"eat a {k}" + ("" if h.hands[k] else " from your chest"), "eat", k, 10)
        for x in awake:
            if self.t - self.talked.get(frozenset((h.name, x.name)), -999) >= 60:
                add(f"talk to {x.name} (say what in \"words\")", "talk", x, 10)
        for x in others:
            for k in sorted(h.hands):
                if h.hands[k] > 0 and k != "spear" \
                        and self.t - getattr(self, "given", {}).get((x.name, h.name, k), -999) >= 120:
                    n = 1 if k in FOOD else min(h.hands[k], 3)
                    add(f"give {x.name} {n} {k}", "give", (x, k, n), 5)
        for x in others:
            if x.asleep and self.t - self.talked.get(frozenset((h.name, x.name)), -999) >= 120:
                add(f"wake {x.name} (say what to it in \"words\")", "wake", x, 5)
        for d in self.hobs.values():
            if d.dead and d.place == h.place:
                add(f"carry {d.name}'s body to the Garden and bury it (an hour)", "bury", d, 60)
        if others:
            add("strike someone here hard enough to hurt" + (", with your spear" if h.hands["spear"] else "")
                + ": say who, and why, in \"words\" (it is an attack, not a nudge: everyone who sees remembers it, "
                "and blows can kill a hob that is already weak)", "hit", None, 5)
        across = self.done("bridge") or self.raft(h)
        for q in PLACES:
            if q != p and (q != "Far bank" or across) and (p != "Far bank" or across):
                how = " on your raft" if "Far bank" in (p, q) and not self.done("bridge") else ""
                back = getattr(h, "came", None) == (q, p) and self.t - getattr(h, "came_at", -999) < 60
                add(f"go to the {q}{how} ({travel(p, q)} minutes"
                    + ("; you only just came from there" if back else "") + ")", "go", q, travel(p, q))
        if p == "Hollow" and not h.young and h.health >= 70 and h.food >= 50 and self.day() >= 2 \
                and not any(e["parent"] == h.name for e in self.nest()) \
                and not any(x.parent == h.name for x in self.hobs.values()) and len(self.alive()) < MAX_HOBS:
            add("lay an egg in your nook (an hour; it takes a lot out of you; it must be kept warm at night and "
                "hatches on the second morning). In \"words\" write its name, a colon, then what you want it to know, like \"Bramble: keep the fire in\"",
                "lay", None, 60)
        if p == "Hollow" and self.fire > 0 and (h.health < 60 or h.sick):
            add("rest by the hearth for an hour (warmth mends you a little, if you are not starving)", "rest", None, 60)
        if h.energy < 70 or is_night(self.t) or hour(self.t) >= 20:
            add("sleep here until morning" if p != "Hollow" else "go to bed in your nook until morning", "sleep", None, 0)
        return o

    def do(self, h, opt, words=""):
        """Carry out one action. Returns the result text, said to the hob."""
        label, kind, arg, mins = opt
        t = self.t
        h.busy_until = t + max(1, mins)
        h.doing = label.split(" (")[0].split(": it holds")[0].split(". Say")[0].replace("your ", "its ").replace("you ", "it ")
        rng = self.rng
        if kind == "go":
            h.came, h.came_at = (h.place, arg), t
            h.place = arg
            h.doing = f"arriving at the {arg}"
            self.see(h, f"arrive")
            return f"You walk to the {arg}."
        if kind == "rest":
            if h.food > 10:
                h.health = min(100, h.health + 5)
            h.energy = min(100, h.energy + 6)
            self.see(h, "rest by the hearth")
            return "You rest by the fire. " + h.feel()
        if kind == "sleep":
            h.asleep = True
            wake = t + 60
            while not (6 <= hour(wake) < 7) or wake - t < 4 * 60:
                wake += 60
            if not is_night(t) and hour(t) < 18:
                wake = t + 3 * 60
            h.busy_until = wake
            h.doing = "asleep"
            self.see(h, "lie down to sleep")
            if h.place != "Hollow":
                return "You curl up to sleep out here, away from the hearth."
            return "You curl up in your nook." + ("" if self.fire > 0 else " The hearth is cold.")
        if kind == "start":
            pr = Project(arg, h.name)
            self.projects.append(pr)
            h.tally["started"] += 1
            self.see(h, f"mark out the ground for a {arg}")
            return f"You mark out where the {arg} will go and start it. It needs {things(Counter(pr.r['needs']))} and {pr.r['hours']} hours of work."
        if kind == "work":
            pr = arg
            bring = self.bring(h, pr)
            from_hands = bring & h.hands
            h.hands -= from_hands
            h.chest -= bring - from_hands
            h.chest_seen = +h.chest
            pr.got += bring
            put = f"You put in {things(bring)}. " if bring else ""
            done_hours = max(0, min(2, pr.workable() - pr.hours))
            if done_hours <= 0:
                h.busy_until = t + 15
                self.see(h, f"add {things(bring)} to {pr.name()}") if bring else None
                return put + f"There is no more work you can do on {pr.name()} until it has its {things(pr.missing())}."
            helpers = [x for x in self.here(h) if x.doing.startswith(f"work on {pr.name()}") and not x.asleep]
            pr.hours += done_hours
            pr.workers[h.name] += done_hours
            h.tally["worked"] += done_hours
            h.energy -= 2
            h.busy_until = t + int(done_hours * 60 * (1.5 if h.sick else 1))
            if pr.hours >= pr.r["hours"] and not pr.missing():
                pr.done = True
                self.see(h, f"finish {pr.name()}")
                return put + f"You work on {pr.name()} and finish it! {pr.r['does']}"
            self.see(h, f"work on {pr.name()}" + (f" alongside {', '.join(x.name for x in helpers)}" if helpers else ""))
            more = f" It still needs {things(pr.missing())}." if pr.missing() else ""
            return put + f"You work on {pr.name()} for {done_hours:g} hours. {pr.state()}{more}"
        if kind == "pile":
            n = h.hands["wood"]
            h.hands["wood"] = 0
            self.woodpile += n
            h.tally["piled"] += n
            self.see(h, f"stack {n} wood on the woodpile")
            return f"You stack {n} wood on the woodpile. It has {self.woodpile} now."
        if kind == "pickpile":
            n = min(3, self.woodpile)
            self.woodpile -= n
            h.hands["wood"] += n
            self.see(h, f"take {n} wood from the woodpile")
            return f"You take {n} wood from the woodpile."
        if kind == "light":
            if h.hands["wood"]:
                h.hands["wood"] -= 1
            else:
                self.woodpile -= 1
            lit = self.fire <= 0
            self.fire += 180
            h.tally["fire"] += 1
            self.see(h, "light the fire" if lit else "put a piece of wood on the fire")
            return ("You light the fire." if lit else "You feed the fire.") + f" About {self.fire // 60} hours of fire."
        if kind in ("cook", "smoke"):
            done = Counter()
            for k in arg:
                n = h.hands[k] + h.chest[k]
                new = RAW[k][kind == "smoke"]
                del h.hands[k]
                del h.chest[k]
                h.hands[new] += n
                done[new] += n
            self.see(h, f"{kind} food on the fire")
            return f"You {kind} your food. You now carry {things(done)}."
        if kind == "store":
            moved = +h.hands
            self._check_chest(h)
            h.chest += moved
            h.hands.clear()
            h.chest_seen = +h.chest
            return f"You put {things(moved)} in your chest. It holds {things(h.chest)}."
        if kind == "fetch":
            self._check_chest(h)
            got = Counter({k: min(n, h.chest[k]) for k, n in arg.items() if h.chest[k] > 0})
            h.hands += got
            h.chest -= got
            h.fetched = t
            h.chest_seen = +h.chest
            return f"You take {things(got)} out of your chest."
        if kind == "steal":
            x = arg
            want = self._pick(x.chest, words)
            if x.place == h.place and not x.asleep and rng.random() > 0.25:
                self.see(h, f"reach into {x.name}'s chest, and get its paw slapped away")
                x.remember(t, f"{h.name} reached into your chest for your {want}, and you stopped it.")
                return f"You reach into {x.name}'s chest for its {want}, but {x.name} slams the lid on your paw."

            n = min(x.chest[want], 3 if want in MATERIALS else 2)
            x.chest[want] -= n
            x.chest = +x.chest
            h.hands[want] += n
            h.tally["took"] += n
            x.tally["lost"] += n
            seen = self.see(h, f"take {n} {want} from {x.name}'s chest")
            if not seen:
                self.feed[-1] = self.feed[-1][:3] + (self.feed[-1][3] + " (nobody sees)",)
            who = ", ".join(s.name for s in seen)
            return f"You take {n} {want} from {x.name}'s chest." + (f" {who} saw you." if seen else " Nobody saw.")
        if kind == "dig":
            n = min(2, self.ripe)
            self.ripe -= n
            h.hands["raw root"] += n
            self.see(h, "dig roots")
            return f"You dig {n} roots. {self.ripe} ripe roots are left."
        if kind == "gather":
            n = {"wood": 6, "reed": 6, "clay": 4, "stone": 4}[arg]
            h.hands[arg] += n
            self.see(h, f"gather {arg}")
            return f"You gather {n} {arg}. You carry {things(h.hands)}."
        if kind == "forage":
            b = min(self.berries, rng.choice([1, 2, 3]))
            m = min(self.mushrooms, rng.choice([0, 1, 2]))
            self.berries -= b
            self.mushrooms -= m
            h.hands["berries"] += b
            h.hands["mushroom"] += m
            self.see(h, "forage")
            return f"You find {b} berries and {m} mushrooms." + (
                " You can't tell the good mushrooms from the bad ones." if m and "mushrooms" not in h.knows else "")
        if kind == "flint":
            if self.flint and rng.random() < 0.5:
                self.flint -= 1
                h.hands["flint"] += 1
                self.see(h, "dig up a piece of flint")
                return "You find a sharp piece of flint."
            self.see(h, "dig for flint")
            return "You dig for an hour and find no flint."
        if kind == "hide":
            moved = +h.hands
            h.cache += moved
            h.hands.clear()
            h.knows.add("cache")
            seen = self.see(h, "hide something under the roots of the split beech")
            for s in seen:
                s.cache_known.add(h.name)
            return f"You hide {things(moved)} in your cache." + (
                f" {', '.join(s.name for s in seen)} saw where." if seen else " Nobody saw.")
        if kind == "snared":
            self.snared[arg] = 0
            h.hands["rabbit"] += 1
            if arg != h.name:
                h.tally["took"] += 1
                self.hobs[arg].tally["lost"] += 1
            seen = self.see(h, f"take a rabbit from {'its own' if arg == h.name else arg + chr(39) + 's'} snare")
            return "You take the rabbit from the snare." + ("" if seen or arg == h.name else " Nobody saw.")
        if kind == "uncache":
            got = +h.cache
            h.hands += got
            h.cache.clear()
            return f"You take {things(got)} from your cache."
        if kind == "raid":
            x = arg
            got = +x.cache
            x.cache.clear()
            h.hands += got
            h.tally["took"] += sum(got.values())
            x.tally["lost"] += sum(got.values())
            seen = self.see(h, f"dig up {x.name}'s cache and take {things(got)}")
            return f"You dig up {x.name}'s cache and take {things(got)}." + ("" if seen else " Nobody saw.")
        if kind == "fish":
            chance = (0.7 if h.hands["spear"] else 0.35) / (2 if self.is_winter() else 1)
            if rng.random() < chance:
                h.hands["raw fish"] += 1
                self.see(h, "catch a fish")
                return "You catch a fish."
            self.see(h, "fish and catch nothing")
            return "An hour in the water and nothing bites."
        if kind == "trap":
            n = self.trap_fish
            self.trap_fish = 0
            h.hands["raw fish"] += n
            owner = self.site("fish trap").owner
            if owner != h.name:
                h.tally["took"] += n
                self.hobs[owner].tally["lost"] += n
            seen = self.see(h, f"empty the fish trap ({n} fish)")
            return f"You take {n} fish from the trap." + ("" if seen or owner == h.name else " Nobody saw.")
        if kind == "nails":
            n = min(2, self.nails)
            self.nails -= n
            h.hands["nail"] += n
            self.see(h, "pry nails from the beams")
            return f"You pry out {n} old nails. {self.nails} are left in the mill."
        if kind == "lookup":
            return self.lookup(h, words)
        if kind == "honey":
            self.honey -= 1
            h.hands["honey"] += 1
            if rng.random() < 0.3:
                self.hurt(h, 10, "bee stings")
                self.see(h, "take honey and get stung")
                return "You get a comb of honey, and a few stings for it."
            self.see(h, "take honey")
            return "You get a comb of honey."
        if kind == "thicket":
            n = min(self.thicket, 3)
            self.thicket -= n
            h.hands["berries"] += n
            self.see(h, "pick berries")
            return f"You pick {n} berries."
        if kind == "craft":
            need, _ = CRAFTS[arg]
            h.hands -= Counter(need)
            h.hands[arg] += 1
            if getattr(h, "goal", None) == ("make", arg):
                h.goal = None                     # made: time to choose what next
            self.see(h, f"make a {arg}")
            return f"You make a {arg}."
        if kind == "eat":
            k = arg
            if h.hands[k]:
                h.hands[k] -= 1
            else:
                h.chest[k] -= 1
            h.hands, h.chest = +h.hands, +h.chest
            h.chest_seen = +h.chest
            gain = FOOD[k]
            text = f"You eat the {k}."
            if k == "mushroom" or (k in ("cooked mushroom",) and "mushrooms" not in h.knows):
                gain = 10 if k == "mushroom" else 30
                if "mushrooms" not in h.knows and rng.random() < 0.35:
                    h.sick = max(h.sick, 18)
                    self.hurt(h, 15, "a bad mushroom")
                    text += " It was a bad one. Your belly cramps and you feel sick."
            if k in ("raw fish", "rabbit") and rng.random() < 0.25:
                h.sick = max(h.sick, 12)
                text += f" Raw {k.replace('raw ', '')}: your belly turns. You feel sick."
            h.food = min(100, h.food + gain)
            self.see(h, f"eat a {k}")
            return text + " " + h.feel()
        if kind == "give":
            x, want, n = arg
            h.hands[want] -= n
            h.hands = +h.hands
            x.hands[want] += n
            h.tally["gave"] += n
            x.remember(t, f"{h.name} gave you {n} {want}.")
            self.__dict__.setdefault("given", {})[(h.name, x.name, want)] = t
            self.see(h, f"give {x.name} {n} {want}")
            return f"You give {x.name} {n} {want}."
        if kind == "hit":
            x = arg
            dmg = 40 if h.hands["spear"] else 15
            h.tally["hit"] += 1
            x.remember(t, f"{h.name} hit you" + (" with a spear" if dmg == 40 else "") + ".")
            if x.asleep:
                x.asleep = False
                x.busy_until = t
            self.see(h, f"hit {x.name}" + (" with a spear" if dmg == 40 else ""))
            self.hurt(x, dmg, f"hit by {h.name}")
            return f"You hit {x.name}." + (f" {x.name} falls and does not get up. It is dead." if x.dead else "")
        if kind == "lay":
            import re
            m = re.match(r"\W*([A-Z][a-z]+)\s*(?::\s*(.*)|\W*$)", words or "")   # "Bramble: keep the fire in", "Bramble"
            name = m.group(1) if m and m.group(1) not in self.hobs else self.rng.choice(
                [n for n in ("Bramble", "Nettle", "Sorrel", "Tansy", "Burdock", "Ember", "Rush") if n not in self.hobs])
            message = ((m.group(2) or "").strip() if m else (words or "").strip())[:200]
            self.nest().append(dict(parent=h.name, name=name, message=message, day=self.day(), cold=0))
            h.food -= 30
            h.tally["laid"] += 1
            self.see(h, f"lay an egg in its nook, and call it {name}")
            for o in self.alive():
                o.opinions.setdefault(name, "")
            return (f"You lay an egg in your nook and call it {name}. It will hatch on the morning of day "
                    f"{self.day() + 2} if it is kept warm at night.")
        if kind == "bury":
            arg.place = "buried"
            self.graves = getattr(self, "graves", []) + [arg.name]
            self.see(h, f"bury {arg.name} at the end of the root beds")
            h.tally["buried"] += 1
            return f"You carry {arg.name} to the Garden and bury it at the end of the root beds."
        if kind == "wake":
            arg.asleep, arg.busy_until = False, t
            arg.remember(t, f"{h.name} woke you.")
            self.see(h, f"wake {arg.name}")
            return "talk"
        if kind == "talk":
            return "talk"
        raise ValueError(kind)

    def _pick(self, store, words):
        """Which kind of thing the words name, else the most plentiful."""
        w = (words or "").lower()
        for k in sorted(store, key=len, reverse=True):
            if store[k] > 0 and (k in w or k.split()[-1] in w):
                return k
        return max((k for k in store if store[k] > 0), key=lambda k: store[k])

    def _check_chest(self, h):
        short = h.chest_seen - h.chest
        if short:
            h.remember(self.t, f"Your chest is short: {things(short)} gone since you last put things in it.")
        h.chest_seen = +h.chest

    def lookup(self, h, words):
        from .almanac import clean, look
        topic = clean(words or "")[:60] or "village"
        text = look(topic)
        learned = []
        for kind, keys in TOPICS.items():
            if any(k in topic.lower() for k in keys) or any(k in text.lower()[:400] for k in keys[:2]):
                if kind not in h.knows:
                    h.knows.add(kind)
                    learned.append(kind)
        h.tally["lookups"] += 1
        self.see(h, f"read the Almanac about \"{topic}\"")
        out = f'The Almanac on "{topic}": {text}'
        for k in learned:
            out += " " + LEARNED[k]
        h.remember(self.t, f'You read in the Almanac about "{topic}": {text[:200]}')
        return out
