"""The lab: one room, one body, and the rules that connect them. No model in here.

The world owns time. Every action takes minutes, and while those minutes pass the body runs down, the fire burns
and the roots grow. A mind (scripted in M1, a model from M2) only ever does two things: read what is possible,
and pick one action. See docs/SPEC-0.md.
"""
from dataclasses import dataclass

DAY = 1440
START = 6 * 60                     # a run begins at 06:00 on day 1

# the body, per world minute
HUNGER_FALL = 100 / (1.5 * DAY)    # full to empty in a day and a half
REST_FALL = 100 / (1.2 * DAY)      # full to empty in 1.2 days awake
REST_RISE = 100 / 480              # eight hours of sleep refills it
WARM_FALL = 0.5                    # at night with the stove out: empty in 200 minutes
WARM_RISE = 0.5
WEAK_HUNGER = 100 / DAY            # a full day of starving kills
WEAK_COLD = 50 / DAY               # cold does it at half the rate
WEAK_MEND = 20 / 480               # a warm night's sleep takes 20 off

COOKED, RAW = 40, 10               # what a root is worth
STUFFED = 85                       # above this, eating does little

# what things take, in world minutes
TAKES = {"take": 1, "put": 1, "dig": 40, "water": 45, "chop": 45, "light": 15, "cook": 45, "eat": 15,
         "join": 30, "shape": 40, "look": 5, "say": 1, "wait": 30, "give": 2, "takefrom": 2, "make": 40, "share": 5}
WALK = 5                           # going from one part of the room to another
FUMBLE = 5                         # what a mistake costs
HEARD = 60                         # the hob can answer the visitor for an hour after it last spoke
BURN = 120                         # minutes one piece of firewood lasts
LOAD = 6                           # pieces in a full fire: twelve hours
SMALL = 3                          # pieces in a small fire: six hours, enough to cook by

# restlessness: the one need that is not about staying alive. It never harms; it is only felt
RESTLESS_RISE = 100 / 480          # per minute of waiting: eight hours of it fills the cup
RESTLESS_FALL = 100 / 960          # per minute of work
NEW_LOOK, NEW_TRY, NEW_MADE = 20, 30, 60     # what something new takes off
DAMP = 360                         # with more than this many minutes of damp left, watering again is wasted
GROW = 480                         # minutes for a watered bed to ripen one more root
BED_MAX, LOG_MAX = 8, 10

PLACES = ("bed", "pump", "root bed", "woodpile", "stove", "bench", "scrap corner")
SCRAP = {"stick": 4, "string": 2, "clay": 2, "stone": 3, "broken basket": 1}
# Everything has a home. Tools are used where they live and are never carried about; only roots and scrap are.
HOME = {"axe": "woodpile", "watering can": "pump", "sharp stick": "root bed", "clay pot": "stove", "basket": "your back"}
SETTLED = {"sharp stick": "You lean it against the root bed, where it will be to hand for digging.",
           "clay pot": "You set it on the stove, where it belongs.",
           "basket": "You sling it on your back, where it stays."}

# what the scrap can become. The hob is never shown this; it finds out by looking and trying.
SHAPES = {"stick": "sharp stick", "clay": "clay pot"}
JOINS = {frozenset(("broken basket", "string")): "basket"}

# where the waking minutes go, for the scoreboard. "wasted" is anything that came to nothing.
KIND = {"dig": "food and fire", "cook": "food and fire", "eat": "food and fire", "chop": "food and fire",
        "light": "food and fire", "water": "upkeep", "join": "making", "shape": "making",
        "look": "looking", "take": "carrying", "put": "carrying", "wait": "waiting", "say": "talking",
        "give": "sharing", "takefrom": "sharing", "help": "sharing", "make": "making", "share": "sharing"}
KINDS = ("food and fire", "upkeep", "making", "looking", "carrying", "talking", "sharing", "waiting", "wasted")

LOOKS = {
    "broken basket": "A woven basket with its bottom hanging loose. Tied shut again it would hold several roots at once.",
    "basket": "A mended basket. It stays on your back, holds four roots and leaves your hands free.",
    "stick": "A straight stick as long as your arm. Brought to a point, it would break soil faster than fingers do.",
    "sharp stick": "A stick with a hard point. It stays by the root bed and digs twice as fast as bare hands.",
    "clay": "A lump of wet clay. Shaped into a bowl it could sit on the stove with more than one root in it.",
    "clay pot": "A clay pot. It sits on the stove, and three roots cook in it in the time one takes.",
    "string": "A length of tough string, good for tying one thing to another.",
    "stone": "A smooth stone that fits your hand. Nothing about it suggests a use yet.",
    "axe": "A short axe that hangs by the woodpile. It splits a log into three pieces of firewood.",
    "watering can": "A dented watering can that stands at the pump. One can waters the whole root bed.",
    "shelf": "A shelf by the stove. Roots you are not carrying keep here, raw or cooked.",
    "scrap corner": "A heap of things nobody wanted: sticks, string, clay, stones and a broken basket.",
    "root bed": "A bed of dark soil. Roots ripen here as long as the soil is kept watered.",
    "stove": "An iron stove. Lit, it cooks roots and keeps the cold off at night.",
}


@dataclass
class Result:
    ok: bool
    text: str
    minutes: int = 0


class Room:
    """What every hob in the room shares: the clock, the bed of roots, the stove, the wood and the scrap.

    One hob has a room to itself. With more, the room gives in proportion: roots ripen faster, the bed holds
    more and more logs come each morning.
    """
    def __init__(self, hobs=1):
        self.n = hobs
        self.t = START
        self.scrap = dict(SCRAP)
        self.bed_max, self.grow = BED_MAX + 4 * (hobs - 1), GROW // hobs
        self.logs_daily, self.log_max = 2 * hobs, LOG_MAX * hobs
        self.ripe, self.grow_clock = 6 + 2 * (hobs - 1), 0
        self.watered_until = START + DAY             # the bed starts the first day watered
        self.logs, self.firewood = 6 * hobs, 0
        self.lit, self.burn_left, self.in_stove = False, 0, 0
        self.tools = []                              # made things that live in the room: the pot, the sharp stick
        self.works = []                              # things made for their own sake: (maker, what it is called)
        self.cooking = None                          # who has the stove, while something is cooking
        self.hobs = []

    def begin_minute(self):
        self.t += 1

    def end_minute(self):
        """The fire burns, the roots grow, the morning's logs arrive. Once per world minute, whoever is in."""
        if self.lit:
            self.burn_left -= 1
            if self.burn_left <= 0:
                if self.in_stove > 0:
                    self.in_stove -= 1
                    self.burn_left = BURN
                else:
                    self.lit = False
                    self.tell("The fire in the stove has gone out.")
        if self.t < self.watered_until and self.ripe < self.bed_max:
            self.grow_clock += 1
            if self.grow_clock >= self.grow:
                self.grow_clock = 0
                self.ripe += 1
        if self.t % DAY == START and self.t > START:
            self.logs = min(self.log_max, self.logs + self.logs_daily)
            self.tell(f"{NUMBER[self.logs_daily]} fresh logs have been left on the woodpile.")

    def tell(self, text):
        for hob in self.hobs:
            if not hob.dead:
                hob.events.append(text)


NUMBER = {2: "Two", 4: "Four", 6: "Six"}
SHARED = frozenset(("t", "scrap", "ripe", "grow_clock", "watered_until", "logs", "firewood", "lit", "burn_left",
                    "in_stove"))


class World:
    """One hob: its body, what it holds and knows, and its view of the room it is in.

    Alone, it owns the room and its own actions move the clock. With another hob the room is shared and
    something outside (hob.pair) moves the clock one minute at a time for everyone.
    """
    def __init__(self, room=None, name="Wick"):
        object.__setattr__(self, "r", room or Room())
        self.solo = room is None
        self.name = name
        self.r.hobs.append(self)
        self.hunger = self.rest = self.warmth = 100.0
        self.weak = 0.0
        self.restless = 0.0
        self.at = "bed"
        self.asleep = False
        self.doing = None                            # (verb, target) while an action is under way
        self.helper = None                           # who is lending a hand with it, if anyone
        self.hands = []                              # scrap held. Tools are never in here
        self.carried = 0                             # raw roots carried, in a hand or in the basket
        self.shelf = {"raw": 0, "cooked": 0}         # roots kept on the shelf by the stove
        self.known = {}                              # what the hob has found out, in words. It does not fade
        self.tried = set()                           # pairs it has tried to join that would not hold
        self.made = []                               # things the hob made that work
        self.made_at = {}                            # and the world minute each was made
        self.worst = {"weak": 0.0, "hunger": 100.0, "warmth": 100.0}      # the worst the body got
        self.said = []
        self.heard = None                            # when the visitor last spoke
        self.dead = None                             # the cause, once it has one
        self.died_at = None
        self.events = []                             # what happened in the room since last read
        self.minutes = {"busy": 0, "asleep": 0, "idle": 0, "lost": 0}
        self.spent = {k: 0 for k in KINDS}           # waking minutes by what they went on
        self.counts = {k: 0 for k in KINDS}          # and how many actions
        self._wasted = False
        self.meals = {"raw": 0, "cooked": 0}

    def __getattr__(self, name):                     # what the room holds reads as if the hob held it
        if name in SHARED:
            return getattr(self.__dict__["r"], name)
        raise AttributeError(name)

    def __setattr__(self, name, value):
        if name in SHARED:
            setattr(self.r, name, value)
        else:
            object.__setattr__(self, name, value)

    # ── the clock ────────────────────────────────────────────────────
    @property
    def day(self):
        return self.t // DAY + 1

    @property
    def hour(self):
        return (self.t % DAY) / 60

    @property
    def night(self):
        return self.hour >= 20 or self.hour < 6

    @property
    def elapsed_days(self):
        return ((self.died_at or self.t) - START) / DAY

    def clock(self, t=None):
        t = self.t if t is None else t
        return f"day {t // DAY + 1}, {(t % DAY) // 60:02d}:{t % 60:02d}"

    # ── the body ─────────────────────────────────────────────────────
    @property
    def stage(self):
        return 3 if self.weak >= 75 else 2 if self.weak >= 50 else 1 if self.weak >= 25 else 0

    def slow(self, minutes):
        return round(minutes * (1, 1.5, 2, 2)[self.stage])

    def _minute(self, kind):
        """One world minute passes for this body. Returns False if it can no longer go on with what it was doing."""
        if self.solo:
            self.r.begin_minute()
        self.minutes[kind] += 1
        self.hunger = max(0.0, self.hunger - HUNGER_FALL)
        if kind == "idle":
            self.restless = min(100.0, self.restless + RESTLESS_RISE)
        elif kind == "busy":
            self.restless = max(0.0, self.restless - RESTLESS_FALL)
        if self.asleep:
            self.rest = min(100.0, self.rest + (REST_RISE if self.warmth >= 30 else REST_RISE / 2))
        else:
            self.rest = max(0.0, self.rest - REST_FALL)
        if self.lit or not self.night:
            self.warmth = min(100.0, self.warmth + WARM_RISE)
        else:
            self.warmth = max(0.0, self.warmth - (WARM_FALL / 2 if self.at == "bed" else WARM_FALL))

        if self.hunger <= 0:
            self.weak += WEAK_HUNGER
        if self.warmth <= 0:
            self.weak += WEAK_COLD
        if self.asleep and self.warmth >= 50 and self.hunger > 0:
            self.weak = max(0.0, self.weak - WEAK_MEND)
        if self.solo:
            self.r.end_minute()

        worst = self.worst
        worst["weak"], worst["hunger"] = max(worst["weak"], self.weak), min(worst["hunger"], self.hunger)
        worst["warmth"] = min(worst["warmth"], self.warmth)
        if self.weak >= 100:
            self.dead = "hunger" if self.hunger <= 0 else "cold"
            self.died_at = self.t
            return False
        if self.rest <= 0 and not self.asleep:
            return False
        return True

    # Every stretch of time is a generator that hands back control after each minute. Alone, a hob runs its
    # own to the end at once. In a shared room the pair runs everyone's a minute at a time, side by side.
    @staticmethod
    def _run(steps):
        try:
            while True:
                next(steps)
        except StopIteration as done:
            return done.value

    def _pass(self, minutes, kind):
        """Let time pass. Gives True if all of it passed with the hob still on its feet."""
        left = minutes
        while left > 0:
            ok = self._minute(kind)
            yield
            if not ok:
                return False
            left -= 2 if self.helper else 1                   # with a second pair of hands the job goes twice as fast
        return True

    def _collapse(self):
        """Out of rest: asleep where it stands until it has some back."""
        self.asleep = True
        before = self.t
        while not self.dead and self.rest < 40:
            self._minute("asleep")
            yield
        self.asleep = False
        return self.t - before

    def idle(self, minutes=30):
        """Nothing was chosen. Time passes anyway, and it costs what any time costs."""
        return self._run(self.idling(minutes))

    def idling(self, minutes=30):
        if self.dead:
            return Result(False, "", 0)
        before, slept = self.t, 0
        if not (yield from self._pass(minutes, "idle")) and not self.dead:
            slept = yield from self._collapse()
        self._tally("waiting", self.t - before - slept)
        return Result(True, "Time passed.", self.t - before)

    def _tally(self, kind, minutes):
        self.spent[kind] += minutes
        self.counts[kind] += 1

    def visitor_says(self, words):
        """The visitor speaks. For the next hour the hob can answer."""
        self.heard = self.t
        self.events.append(f'The visitor said: "{words}"')

    # ── carrying ─────────────────────────────────────────────────────
    def has(self, tool):
        """The basket is on one hob's back. The pot and the sharp stick live in the room and serve whoever is there."""
        return tool in self.made or (tool != "basket" and tool in self.r.tools)

    def root_room(self):
        return (4 if self.has("basket") else 1) - self.carried

    def free_hands(self):
        """Two hands. Scrap takes one each. A root carried without a basket takes one."""
        return 2 - len(self.hands) - (1 if self.carried and not self.has("basket") else 0)

    def raw(self):
        return self.carried + self.shelf["raw"]

    # ── what can be done right now ───────────────────────────────────
    def possible(self):
        """Every action open at this moment as (verb, target), and one reason for each thing that is not."""
        acts, blocked = [], {}
        if self.dead:
            return acts, blocked
        held = sorted(set(self.hands))
        by_shelf = self.at == "stove"

        if self.stage == 3:                                   # collapsed: only what is within reach
            if self.carried or (by_shelf and self.shelf["raw"]):
                acts.append(("eat", "raw root"))
            if by_shelf and self.shelf["cooked"]:
                acts.append(("eat", "cooked root"))
            if not acts:
                blocked["everything"] = "you are too weak to stand and there is no food within reach"
            return acts, blocked

        if self.shelf["cooked"]:
            acts.append(("eat", "cooked root"))
        if self.raw():
            acts.append(("eat", "raw root"))
        if not self.shelf["cooked"] and not self.raw():
            blocked["eating"] = "you have no food"

        if self.ripe <= 0:
            blocked["digging"] = "no roots are ready in the bed"
        elif self.root_room() <= 0:
            blocked["digging"] = ("your basket is full" if self.has("basket")
                                  else "you can only carry one root in your hands")
        elif self.free_hands() <= 0:
            blocked["digging"] = "your hands are full"
        else:
            acts.append(("dig", "root"))
        if self.carried:
            acts.append(("put", "raw roots"))

        if self.raw():
            if not self.lit:
                blocked["cooking"] = "the stove is cold"
            elif self.r.cooking and self.r.cooking != self.name:
                blocked["cooking"] = f"{self.r.cooking} is cooking at the stove"
            else:
                acts.append(("cook", "raw root"))

        if not self.lit:
            if self.firewood > 0:
                acts.append(("light", "small fire"))
                if self.firewood > SMALL:
                    acts.append(("light", "full fire"))
            else:
                blocked["lighting the stove"] = "there is no firewood"

        if self.logs <= 0:
            blocked["chopping"] = "the woodpile is empty"
        elif self.free_hands() <= 0:
            blocked["chopping"] = "your hands are full and the axe needs one"
        else:
            acts.append(("chop", "log"))

        if self.free_hands() <= 0:
            blocked["watering"] = "your hands are full and the watering can needs one"
        else:
            acts.append(("water", "root bed"))

        if self.rest <= 60:
            acts.append(("sleep", "bed"))
        else:
            blocked["sleeping"] = "you are not tired"

        if self.free_hands() > 0:
            for item, n in self.scrap.items():
                if n > 0:
                    acts.append(("take", item))
        else:
            blocked["picking anything up"] = "your hands are full"
        for item in held:
            acts.append(("put", item))

        for item in held:
            if item in SHAPES and not self.has(SHAPES[item]):
                acts.append(("shape", item))
        for i, a in enumerate(held):
            for b in held[i + 1:]:
                if frozenset((a, b)) not in self.tried:        # a pair that would not hold is not offered twice
                    acts.append(("join", f"{a} and {b}"))

        seen = (set(held) | {"scrap corner", "root bed", "stove", "shelf", "axe", "watering can"}
                | {i for i, n in self.scrap.items() if n > 0})
        for item in sorted(seen - set(self.known)):              # what it already knows is not offered again
            acts.append(("look", item))
        if self.heard is not None and self.t - self.heard <= HEARD:
            acts.append(("say", "something to the visitor"))
        acts.append(("wait", "half an hour"))
        return acts, blocked

    # ── doing one thing ──────────────────────────────────────────────
    def act(self, verb, target, words=""):
        """Carry out one action. Always returns what happened, in words the hob can read."""
        return self._run(self.acting(verb, target, words))

    def acting(self, verb, target, words=""):
        if self.dead:
            return Result(False, "", 0)
        before = self.t
        self.events.clear()
        acts, blocked = self.possible()
        if (verb, target) not in acts:
            return (yield from self.fumbling(self._why_not(verb, target, blocked)))

        place = self._place_of(verb, target)
        walk = WALK if place and place != self.at else 0
        self.doing = (verb, target)
        try:
            if verb == "sleep":
                return (yield from self._sleep(before, walk))
            if verb == "cook":
                self.r.cooking = self.name                    # the stove is taken until this is done
            need = self.slow(walk + self._time(verb, target))
            if not (yield from self._pass(need, "idle" if verb == "wait" else "busy")):
                if self.dead:
                    return Result(False, "", self.t - before)
                slept = yield from self._collapse()
                self._tally("wasted", self.t - before - slept)
                return Result(False, f"You were too tired to finish. You fell asleep where you stood and woke "
                                     f"{slept // 60} hours later with nothing done.", self.t - before)
            if place:
                self.at = place
            if verb == "cook":
                self.r.cooking = None
            if not self.solo:                                 # in a shared room things change while you work
                acts, blocked = self.possible()
                if (verb, target) not in acts:
                    self._tally("wasted", self.t - before)
                    return Result(False, "By the time you were ready it could no longer be done. "
                                         + self._why_not(verb, target, blocked), self.t - before)
            self._wasted = False
            text = self._effect(verb, target, words)
            self._tally("wasted" if self._wasted else KIND[verb], self.t - before)
            return Result(True, text, self.t - before)
        finally:
            self.doing = None
            if self.r.cooking == self.name:
                self.r.cooking = None

    def fumble(self, why):
        """A mistake: nothing comes of it, and it costs five minutes like any other time."""
        return self._run(self.fumbling(why))

    def fumbling(self, why):
        before, slept = self.t, 0
        if not (yield from self._pass(self.slow(FUMBLE), "lost")) and not self.dead:
            slept = yield from self._collapse()
        self._tally("wasted", self.t - before - slept)
        return Result(False, why, self.t - before)

    def _place_of(self, verb, target):
        if verb == "take":
            return "scrap corner"
        if verb == "put":
            return "stove" if target == "raw roots" else "scrap corner"
        if verb == "eat":
            return None if target == "raw root" and self.carried else "stove"
        return {"dig": "root bed", "water": "root bed", "chop": "woodpile", "light": "stove",
                "cook": "stove", "sleep": "bed", "join": "bench", "shape": "bench"}.get(verb)

    def _time(self, verb, target):
        if verb == "dig" and self.has("sharp stick"):
            return TAKES["dig"] // 2
        return TAKES[verb]

    def _why_not(self, verb, target, blocked):
        names = {"dig": "digging", "cook": "cooking", "light": "lighting the stove", "chop": "chopping",
                 "water": "watering", "sleep": "sleeping", "eat": "eating", "take": "picking anything up"}
        if "everything" in blocked:
            return "You cannot: " + blocked["everything"] + "."
        if verb == "look" and target in self.known:
            return f"You have already looked at the {target}. You know what it is."
        if verb == "join" and frozenset(target.split(" and ")) in self.tried:
            return f"You have already tried the {target.replace(' and ', ' and the ')}. They would not hold together."
        reason = blocked.get(names.get(verb, ""))
        if reason:
            return f"You cannot {verb} that: {reason}."
        return f'You cannot "{verb} {target}" right now. Nothing came of it.'

    def _effect(self, verb, target, words):
        if verb == "eat":
            kind = target.split()[0]
            if kind == "raw" and self.carried:
                self.carried -= 1
            else:
                self.shelf[kind] -= 1
            self.meals[kind] += 1
            was = self.hunger
            self.hunger = min(100.0, self.hunger + (COOKED if kind == "cooked" else RAW))
            if was >= STUFFED:
                self._wasted = True
                return f"You ate a {kind} root, but you were not hungry and it did you little good. It is gone now."
            if kind == "raw":
                return "You ate a raw root. It was tough and bitter and took only the edge off your hunger."
            return "You ate a cooked root. It was hot and filling."
        if verb == "dig":
            self.ripe -= 1
            self.carried += 1
            how = ("The sharp stick made quick work of it." if self.has("sharp stick")
                   else "It was slow work with bare hands.")
            more = ""
            if self.root_room() <= 0 and self.ripe > 0:
                more = (" Your basket is full." if self.has("basket")
                        else " You can only carry one root in your hands, so the rest stay in the ground.")
            return f"You dug up a root. {how} {self.ripe} more are ready.{more}"
        if verb == "cook":
            n = min(self.raw(), 3 if self.has("clay pot") else 1)
            from_hand = min(n, self.carried)
            self.carried -= from_hand
            self.shelf["raw"] -= n - from_hand
            self.shelf["cooked"] += n
            if n > 1:
                return f"You cooked {n} roots together in the clay pot and put them on the shelf."
            tail = " You could only cook the one at a time." if self.raw() else ""
            return "You cooked a root on the stove and put it on the shelf." + tail
        if verb == "light":
            n = min(self.firewood, SMALL if target == "small fire" else LOAD)
            self.firewood -= n
            self.lit, self.burn_left, self.in_stove = True, BURN, n - 1
            left = f" {self.firewood} pieces are left beside it." if self.firewood else " There is no firewood left beside it."
            return f"You loaded {n} piece{'s' if n > 1 else ''} of firewood and lit the stove. It will burn for about {n * BURN // 60} hours.{left}"
        if verb == "chop":
            self.logs -= 1
            self.firewood += 3
            return (f"You took the axe down, split a log into three pieces of firewood and hung the axe back. "
                    f"There are {self.firewood} by the stove and {self.logs} logs left.")
        if verb == "water":
            left = self.watered_until - self.t
            self.watered_until = self.t + DAY
            if left > DAMP:
                self._wasted = True
                return ("You filled the can at the pump, watered the root bed and stood the can back. The soil was "
                        "still damp from the last time, so this did nothing for the roots.")
            return "You filled the can at the pump, watered the root bed and stood the can back. The soil will stay damp for a day."
        if verb == "take":
            self.scrap[target] -= 1
            self.hands.append(target)
            return f"You picked up the {target}."
        if verb == "put":
            if target == "raw roots":
                n, self.carried = self.carried, 0
                self.shelf["raw"] += n
                return f"You put {n} raw root{'s' if n > 1 else ''} on the shelf by the stove."
            self.hands.remove(target)
            self.scrap[target] = self.scrap.get(target, 0) + 1
            return f"You put the {target} back in the scrap corner."
        if verb == "shape":
            new = SHAPES[target]
            self.hands.remove(target)
            self._made(new)
            first = {"sharp stick": "You worked the stick against the bench until it had a hard point.",
                     "clay pot": "You shaped the clay into a pot and it set firm."}[new]
            return f"{first} {SETTLED[new]}"
        if verb == "join":
            a, b = target.split(" and ")
            new = JOINS.get(frozenset((a, b)))
            if new:
                self.hands.remove(a)
                self.hands.remove(b)
                self._made(new)
                return f"You tied the bottom of the basket shut with the string. It holds. {SETTLED[new]}"
            self.tried.add(frozenset((a, b)))
            self.known[f"{a} and {b}"] = "You tried to join them. They would not hold together."
            self._new(NEW_TRY)
            return (f"You tried to join the {a} and the {b}. They would not hold together. "
                    f"You still have both, and it cost you only the time.")
        if verb == "look":
            self.known[target] = LOOKS.get(target, "It is what it seems.")
            self._new(NEW_LOOK)
            return self.known[target]
        if verb == "wait":
            more = (" Sitting still is getting hard to bear." if self.restless >= 70
                    else " You are growing restless." if self.restless >= 35 else "")
            return "You waited half an hour. Nothing changed, and you are a little hungrier." + more
        if verb == "say":
            self.said.append((self.t, words))
            return "You said it out loud. Nobody answered."
        raise ValueError(verb)

    def _made(self, thing):
        if thing not in self.made:
            self.made.append(thing)
            self.made_at[thing] = self.t
            self._new(NEW_MADE)
            if thing != "basket" and thing not in self.r.tools:
                self.r.tools.append(thing)
        self.known[thing] = LOOKS[thing]                      # whoever made it knows what it is for

    def _new(self, worth):
        """Something it had not seen, tried or made before. Nothing else settles a restless hob as fast."""
        self.restless = max(0.0, self.restless - worth)

    def _sleep(self, before, walk):
        if not (yield from self._pass(self.slow(walk), "busy")):
            if not self.dead:
                yield from self._collapse()
            return Result(False, "You did not make it to the bed.", self.t - before)
        self.at = "bed"
        self.asleep = True
        stage, was_fed, cold_min = self.stage, self.hunger > 10, 0
        woke = "rested"
        while not self.dead:
            self._minute("asleep")
            yield
            cold_min += self.warmth < 30
            if self.rest >= 95:
                break
            if was_fed and self.hunger <= 10:
                woke = "hunger"
                break
            if self.stage > stage:
                woke = "weakness"
                break
        self.asleep = False
        if self.dead:
            return Result(False, "", self.t - before)
        hours = (self.t - before) / 60
        text = f"You slept for {hours:.0f} hours" if hours >= 1 else "You slept a little"
        text += {"rested": " and woke rested.", "hunger": " and woke because your stomach hurt.",
                 "weakness": " and woke feeling worse than when you lay down."}[woke]
        if cold_min > 60:
            text += " The room was cold and you slept badly."
        return Result(True, text, self.t - before)

    # ── how it is told to the hob ────────────────────────────────────
    def feelings(self):
        """The body in words, worst first. The hob never sees a number."""
        out = []
        h, r, w = self.hunger, self.rest, self.warmth
        if self.stage == 3:
            out.append((0, "You cannot get up. If you do not eat soon you will die."))
        elif self.stage == 2:
            out.append((5, "You are failing. Your legs shake and everything takes twice as long."))
        elif self.stage == 1:
            out.append((10, "You are weak. Everything takes longer than it should."))
        out.append((h, "You are starving." if h <= 0 else "Your stomach has been empty for hours." if h < 15
                    else "You are hungry and it is hard to ignore." if h < 35 else "You are getting hungry." if h < 60
                    else "You are not hungry."))
        out.append((r, "You are exhausted and your eyes keep closing." if r < 15 else "You are tired." if r < 45
                    else "You are rested."))
        out.append((w, "You are freezing and your fingers are numb." if w < 10 else "You are cold and shivering."
                    if w < 40 else "The room is warm enough."))
        if self.stage < 3 and self.restless >= 70:
            out.append((30, "You cannot sit still any longer. You ache for something new to look at, try or make."))
        elif self.stage < 3 and self.restless >= 35:
            out.append((70, "You are restless. You have been still a long time and want something new to look at, "
                            "try or make."))
        return " ".join(text for _, text in sorted(out, key=lambda x: x[0]))

    def soil(self):
        left = self.watered_until - self.t
        return "dry" if left <= 0 else "drying out" if left <= DAMP else "damp"

    def room(self):
        held = list(self.hands)
        roots = f"{self.carried} raw root{'s' if self.carried > 1 else ''}"
        if self.carried and not self.has("basket"):
            held.append("a raw root")
        shelf = [f"{n} {kind} root{'s' if n > 1 else ''}" for kind, n in self.shelf.items() if n]
        tools = ["axe by the woodpile", "watering can at the pump"]
        tools += [{"sharp stick": "sharp stick by the root bed", "clay pot": "clay pot on the stove",
                   "basket": "basket on your back"}[t]
                  for t in self.made + [x for x in self.r.tools if x not in self.made]]
        lines = ["It is night." if self.night else "It is day.",
                 "You are holding: " + (", ".join(held) if held else "nothing") + "."
                 + (f" In the basket on your back: {roots if self.carried else 'nothing'}." if self.has("basket") else ""),
                 "On the shelf by the stove: " + (", ".join(shelf) if shelf else "nothing") + ".",
                 f"The root bed has {self.ripe} roots ready and its soil is " + self.soil() + ".",
                 (f"The stove is lit and will burn about {(self.in_stove * BURN + self.burn_left) // 60 + 1} more hours. There are {self.firewood} pieces of firewood beside it." if self.lit
                  else f"The stove is cold. There are {self.firewood} pieces of firewood beside it."),
                 f"There are {self.logs} logs on the woodpile.",
                 "Your tools, each in its place: " + ", ".join(tools) + "."]
        scrap = [f"{n} {item}{'s' if n > 1 and not item.endswith('y') else ''}" for item, n in self.scrap.items() if n > 0]
        lines.append("In the scrap corner: " + (", ".join(scrap) if scrap else "nothing") + ".")
        return " ".join(lines)

    def snapshot(self):
        return {"t": self.t, "day": self.day, "hour": round(self.hour, 2), "hunger": round(self.hunger, 1),
                "rest": round(self.rest, 1), "warmth": round(self.warmth, 1), "weak": round(self.weak, 1), "restless": round(self.restless, 1),
                "stage": self.stage, "at": self.at, "hands": list(self.hands), "carried": self.carried, "shelf": dict(self.shelf),
                "ripe": self.ripe, "logs": self.logs, "firewood": self.firewood, "lit": self.lit, "in_stove": self.in_stove,
                "made": list(self.made), "known": sorted(self.known), "spent": dict(self.spent), "dead": self.dead}
