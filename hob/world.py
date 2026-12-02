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
TAKES = {"take": 1, "put": 1, "dig": 40, "water": 30, "fill": 10, "chop": 45, "light": 15, "cook": 45, "eat": 15,
         "join": 30, "shape": 40, "look": 5, "say": 1, "wait": 30}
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
GROW = 480                         # minutes for a watered bed to ripen one more root
BED_MAX, LOG_MAX = 8, 10

PLACES = ("bed", "pump", "root bed", "woodpile", "stove", "bench", "scrap corner")
SCRAP = {"stick": 4, "string": 2, "clay": 2, "stone": 3, "broken basket": 1}
HOME = {"axe": "woodpile", "watering can": "pump"}

# what the scrap can become. The hob is never shown this; it finds out by looking and trying.
SHAPES = {"stick": "sharp stick", "clay": "clay pot"}
JOINS = {frozenset(("broken basket", "string")): "basket"}

# where the waking minutes go, for the scoreboard. "wasted" is anything that came to nothing.
KIND = {"dig": "food and fire", "cook": "food and fire", "eat": "food and fire", "chop": "food and fire",
        "light": "food and fire", "water": "upkeep", "fill": "upkeep", "join": "making", "shape": "making",
        "look": "looking", "take": "carrying", "put": "carrying", "wait": "waiting", "say": "talking"}
KINDS = ("food and fire", "upkeep", "making", "looking", "carrying", "talking", "waiting", "wasted")

LOOKS = {
    "broken basket": "A woven basket with its bottom hanging loose. Tied shut again it would hold several roots at once.",
    "basket": "A mended basket. Slung on your back it holds four roots and leaves your hands free.",
    "stick": "A straight stick as long as your arm. Brought to a point, it would break soil faster than fingers do.",
    "sharp stick": "A stick with a hard point. It digs twice as fast as bare hands.",
    "clay": "A lump of wet clay. Shaped into a bowl it could sit on the stove with more than one root in it.",
    "clay pot": "A clay pot. Held or left by the stove, three roots cook in it in the time one takes.",
    "string": "A length of tough string, good for tying one thing to another.",
    "stone": "A smooth stone that fits your hand. Nothing about it suggests a use yet.",
    "axe": "A short axe. It splits a log into three pieces of firewood.",
    "watering can": "A dented watering can. Full, it waters the whole root bed once.",
    "scrap corner": "A heap of things nobody wanted: sticks, string, clay, stones and a broken basket.",
    "root bed": "A bed of dark soil. Roots ripen here as long as the soil is kept watered.",
    "stove": "An iron stove. Lit, it cooks roots and keeps the cold off at night.",
}


@dataclass
class Result:
    ok: bool
    text: str
    minutes: int = 0


class World:
    def __init__(self):
        self.t = START
        self.hunger = self.rest = self.warmth = 100.0
        self.weak = 0.0
        self.restless = 0.0
        self.at = "bed"
        self.asleep = False
        self.hands = []                              # things held, not counting roots
        self.roots = {"raw": 0, "cooked": 0}         # roots carried
        self.loose = {p: [] for p in PLACES}         # things put down somewhere
        for item, place in HOME.items():
            self.loose[place].append(item)
        self.scrap = dict(SCRAP)
        self.ripe, self.grow_clock = 6, 0
        self.watered_until = START + DAY             # the bed starts the first day watered
        self.logs, self.firewood = 6, 0
        self.lit, self.burn_left, self.in_stove = False, 0, 0
        self.can_full = False
        self.known = {}                              # what the hob has found out, in words. It does not fade
        self.tried = set()                           # pairs it has tried to join that would not hold
        self.made = []                               # things the hob made that work
        self.said = []
        self.heard = None                            # when the visitor last spoke
        self.dead = None                             # the cause, once it has one
        self.events = []                             # what happened in the room since last read
        self.minutes = {"busy": 0, "asleep": 0, "idle": 0, "lost": 0}
        self.spent = {k: 0 for k in KINDS}           # waking minutes by what they went on
        self.counts = {k: 0 for k in KINDS}          # and how many actions
        self._wasted = False
        self.meals = {"raw": 0, "cooked": 0}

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
        return (self.t - START) / DAY

    def clock(self):
        return f"day {self.day}, {int(self.hour):02d}:{self.t % 60:02d}"

    # ── the body ─────────────────────────────────────────────────────
    @property
    def stage(self):
        return 3 if self.weak >= 75 else 2 if self.weak >= 50 else 1 if self.weak >= 25 else 0

    def slow(self, minutes):
        return round(minutes * (1, 1.5, 2, 2)[self.stage])

    def _minute(self, kind):
        """One world minute passes. Returns False if the hob can no longer go on with what it was doing."""
        self.t += 1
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

        if self.lit:
            self.burn_left -= 1
            if self.burn_left <= 0:
                if self.in_stove > 0:
                    self.in_stove -= 1
                    self.burn_left = BURN
                else:
                    self.lit = False
                    self.events.append("The fire in the stove has gone out.")
        if self.t < self.watered_until and self.ripe < BED_MAX:
            self.grow_clock += 1
            if self.grow_clock >= GROW:
                self.grow_clock = 0
                self.ripe += 1
        if self.t % DAY == START and self.t > START:
            self.logs = min(LOG_MAX, self.logs + 2)
            self.events.append("Two fresh logs have been left on the woodpile.")

        if self.weak >= 100:
            self.dead = "hunger" if self.hunger <= 0 else "cold"
            return False
        if self.rest <= 0 and not self.asleep:
            return False
        return True

    def _pass(self, minutes, kind):
        """Let time pass. Returns True if all of it passed with the hob still on its feet."""
        for _ in range(minutes):
            if not self._minute(kind):
                return False
        return True

    def _collapse(self):
        """Out of rest: asleep where it stands until it has some back."""
        self.asleep = True
        before = self.t
        while not self.dead and self.rest < 40:
            self._minute("asleep")
        self.asleep = False
        return self.t - before

    def idle(self, minutes=30):
        """Nothing was chosen. Time passes anyway, and it costs what any time costs."""
        if self.dead:
            return Result(False, "", 0)
        before, slept = self.t, 0
        if not self._pass(minutes, "idle") and not self.dead:
            slept = self._collapse()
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
    def carrying_roots(self):
        return self.roots["raw"] + self.roots["cooked"]

    def root_room(self):
        return (4 if "basket" in self.hands else 1) - self.carrying_roots()

    def free_hands(self):
        """Two hands. A mended basket is slung on the back and takes neither."""
        loose_root = 1 if self.carrying_roots() and "basket" not in self.hands else 0
        return 2 - len([h for h in self.hands if h != "basket"]) - loose_root

    def pot_ready(self):
        return "clay pot" in self.hands or "clay pot" in self.loose["stove"]

    def where(self, item):
        for place, things in self.loose.items():
            if item in things:
                return place
        if self.scrap.get(item, 0) > 0:
            return "scrap corner"
        return None

    # ── what can be done right now ───────────────────────────────────
    def possible(self):
        """Every action open at this moment as (verb, target), and one reason for each thing that is not."""
        acts, blocked = [], {}
        if self.dead:
            return acts, blocked
        held = set(self.hands)

        if self.stage == 3:                                   # collapsed: only what is already in its hands
            for kind in ("cooked", "raw"):
                if self.roots[kind]:
                    acts.append(("eat", f"{kind} root"))
            if not acts:
                blocked["everything"] = "you are too weak to stand and there is no food within reach"
            return acts, blocked

        for kind in ("cooked", "raw"):
            if self.roots[kind]:
                acts.append(("eat", f"{kind} root"))
        if not self.carrying_roots():
            blocked["eating"] = "you are not holding any food"

        if self.ripe <= 0:
            blocked["digging"] = "no roots are ready in the bed"
        elif self.root_room() <= 0:
            blocked["digging"] = ("your basket is full" if "basket" in held
                                  else "you can only carry one root in your hands")
        elif self.free_hands() <= 0 and "basket" not in held and not self.carrying_roots():
            blocked["digging"] = "your hands are full"
        else:
            acts.append(("dig", "root"))

        if self.roots["raw"]:
            if self.lit:
                acts.append(("cook", "raw root"))
            else:
                blocked["cooking"] = "the stove is cold"

        if not self.lit:
            if self.firewood > 0:
                acts.append(("light", "small fire"))
                if self.firewood > SMALL:
                    acts.append(("light", "full fire"))
            else:
                blocked["lighting the stove"] = "there is no firewood"

        if self.logs <= 0:
            blocked["chopping"] = "the woodpile is empty"
        elif "axe" not in held:
            blocked["chopping"] = "you are not holding the axe"
        else:
            acts.append(("chop", "log"))

        if "watering can" in held:
            if not self.can_full:
                acts.append(("fill", "watering can"))
            else:
                acts.append(("water", "root bed"))
        else:
            blocked["watering"] = "you are not holding the watering can"

        if self.rest <= 60:
            acts.append(("sleep", "bed"))
        else:
            blocked["sleeping"] = "you are not tired"

        if self.free_hands() > 0:
            seen = set()
            for place in PLACES:
                for item in self.loose[place]:
                    if item not in seen and (not item.endswith("root") or self.root_room() > 0):
                        seen.add(item)
                        acts.append(("take", item))
            for item, n in self.scrap.items():
                if n > 0 and item not in seen:
                    acts.append(("take", item))
        else:
            blocked["picking anything up"] = "your hands are full"
        for item in sorted(held):
            acts.append(("put", item))
        for kind in ("raw", "cooked"):
            if self.roots[kind]:
                acts.append(("put", f"{kind} root"))

        for item in sorted(held):
            if item in SHAPES:
                acts.append(("shape", item))
        things = sorted(held)
        for i, a in enumerate(things):
            for b in things[i + 1:]:
                acts.append(("join", f"{a} and {b}"))

        seen = held | {"scrap corner", "root bed", "stove"} | {i for i, n in self.scrap.items() if n > 0}
        for item in sorted(seen - set(self.known)):              # what it already knows is not offered again
            acts.append(("look", item))
        if self.heard is not None and self.t - self.heard <= HEARD:
            acts.append(("say", "something to the visitor"))
        acts.append(("wait", "half an hour"))
        return acts, blocked

    # ── doing one thing ──────────────────────────────────────────────
    def act(self, verb, target, words=""):
        """Carry out one action. Always returns what happened, in words the hob can read."""
        if self.dead:
            return Result(False, "", 0)
        before = self.t
        self.events.clear()
        acts, blocked = self.possible()
        if (verb, target) not in acts:
            return self.fumble(self._why_not(verb, target, blocked))

        place = self._place_of(verb, target)
        walk = WALK if place and place != self.at else 0
        if verb == "sleep":
            return self._sleep(before, walk)
        need = self.slow(walk + self._time(verb, target))
        if not self._pass(need, "idle" if verb == "wait" else "busy"):
            if self.dead:
                return Result(False, "", self.t - before)
            slept = self._collapse()
            self._tally("wasted", self.t - before - slept)
            return Result(False, f"You were too tired to finish. You fell asleep where you stood and woke "
                                 f"{slept // 60} hours later with nothing done.", self.t - before)
        if place:
            self.at = place
        self._wasted = False
        text = self._effect(verb, target, words)
        self._tally("wasted" if self._wasted else KIND[verb], self.t - before)
        return Result(True, text, self.t - before)

    def fumble(self, why):
        """A mistake: nothing comes of it, and it costs five minutes like any other time."""
        before, slept = self.t, 0
        if not self._pass(self.slow(FUMBLE), "lost") and not self.dead:
            slept = self._collapse()
        self._tally("wasted", self.t - before - slept)
        return Result(False, why, self.t - before)

    def _place_of(self, verb, target):
        if verb == "take":
            return self.where(target)
        return {"dig": "root bed", "water": "root bed", "fill": "pump", "chop": "woodpile", "light": "stove",
                "cook": "stove", "sleep": "bed", "join": "bench", "shape": "bench"}.get(verb)

    def _time(self, verb, target):
        if verb == "dig" and "sharp stick" in self.hands:
            return TAKES["dig"] // 2
        return TAKES[verb]

    def _why_not(self, verb, target, blocked):
        names = {"dig": "digging", "cook": "cooking", "light": "lighting the stove", "chop": "chopping",
                 "water": "watering", "fill": "watering", "sleep": "sleeping", "eat": "eating",
                 "take": "picking anything up"}
        if "everything" in blocked:
            return "You cannot: " + blocked["everything"] + "."
        if verb == "look" and target in self.known:
            return f"You have already looked at the {target}. You know what it is."
        reason = blocked.get(names.get(verb, ""))
        if reason:
            return f"You cannot {verb} that: {reason}."
        return f'You cannot "{verb} {target}" right now. Nothing came of it.'

    def _effect(self, verb, target, words):
        r = self.roots
        if verb == "eat":
            kind = target.split()[0]
            r[kind] -= 1
            self.meals[kind] += 1
            was = self.hunger
            self.hunger = min(100.0, self.hunger + (COOKED if kind == "cooked" else RAW))
            if was >= STUFFED:
                self._wasted = True
                return f"You ate the {kind} root, but you were not hungry and it did you little good. It is gone now."
            if kind == "raw":
                return "You ate the raw root. It was tough and bitter and took only the edge off your hunger."
            return "You ate the cooked root. It was hot and filling."
        if verb == "dig":
            self.ripe -= 1
            r["raw"] += 1
            how = "The sharp stick made quick work of it." if "sharp stick" in self.hands else "It was slow work with bare hands."
            more = ""
            if self.root_room() <= 0 and self.ripe > 0:
                more = (" Your basket is full." if "basket" in self.hands
                        else " You can only carry one root in your hands, so the rest stay in the ground.")
            return f"You dug up a root. {how} {self.ripe} more are ready.{more}"
        if verb == "cook":
            n = min(r["raw"], 3) if self.pot_ready() else 1
            r["raw"] -= n
            r["cooked"] += n
            if n > 1:
                return f"You cooked {n} roots together in the clay pot."
            tail = " You could only cook the one at a time." if r["raw"] else ""
            return "You cooked a root on the stove." + tail
        if verb == "light":
            n = min(self.firewood, SMALL if target == "small fire" else LOAD)
            self.firewood -= n
            self.lit, self.burn_left, self.in_stove = True, BURN, n - 1
            left = f" {self.firewood} pieces are left beside it." if self.firewood else " There is no firewood left beside it."
            return f"You loaded {n} piece{'s' if n > 1 else ''} of firewood and lit the stove. It will burn for about {n * BURN // 60} hours.{left}"
        if verb == "chop":
            self.logs -= 1
            self.firewood += 3
            return f"You split a log into three pieces of firewood. There are {self.firewood} by the stove and {self.logs} logs left."
        if verb == "fill":
            self.can_full = True
            return "You filled the watering can at the pump."
        if verb == "water":
            self.can_full = False
            self.watered_until = self.t + DAY
            return "You watered the root bed. The soil will stay damp for a day."
        if verb == "take":
            if target in self.loose.get(self.at, []):
                self.loose[self.at].remove(target)
            else:
                self.scrap[target] -= 1
            if target.endswith("root"):
                self.roots[target.split()[0]] += 1
            else:
                self.hands.append(target)
            return f"You picked up the {target}."
        if verb == "put":
            if target.endswith("root"):
                self.roots[target.split()[0]] -= 1
            else:
                self.hands.remove(target)
            self.loose[self.at].append(target)
            return f"You put the {target} down by the {self.at}."
        if verb == "shape":
            new = SHAPES[target]
            self.hands[self.hands.index(target)] = new
            self._made(new)
            return {"sharp stick": "You worked the stick against the bench until it had a hard point. You are holding a sharp stick.",
                    "clay pot": "You shaped the clay into a pot and it set firm. You are holding a clay pot."}[new]
        if verb == "join":
            a, b = target.split(" and ")
            new = JOINS.get(frozenset((a, b)))
            if new:
                self.hands.remove(a)
                self.hands.remove(b)
                self.hands.append(new)
                self._made(new)
                return "You tied the bottom of the basket shut with the string. It holds. You sling the mended basket on your back."
            again = frozenset((a, b)) in self.tried
            if not again:
                self._new(NEW_TRY)
            self.tried.add(frozenset((a, b)))
            self.known[f"{a} and {b}"] = "You tried to join them. They would not hold together."
            if again:
                self._wasted = True
                return f"You tried the {a} and the {b} again. They still would not hold together. You have both, as before."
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
            self._new(NEW_MADE)
        self.known[thing] = LOOKS[thing]                      # whoever made it knows what it is for

    def _new(self, worth):
        """Something it had not seen, tried or made before. Nothing else settles a restless hob as fast."""
        self.restless = max(0.0, self.restless - worth)

    def _sleep(self, before, walk):
        if not self._pass(self.slow(walk), "busy"):
            if not self.dead:
                self._collapse()
            return Result(False, "You did not make it to the bed.", self.t - before)
        self.at = "bed"
        self.asleep = True
        stage, was_fed, cold_min = self.stage, self.hunger > 10, 0
        woke = "rested"
        while not self.dead:
            self._minute("asleep")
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

    def room(self):
        held = list(self.hands)
        for kind in ("raw", "cooked"):
            n = self.roots[kind]
            if n:
                held.append(f"{n} {kind} root{'s' if n > 1 else ''}" if n > 1 else f"a {kind} root")
        lines = ["It is night." if self.night else "It is day.",
                 "You are holding: " + (", ".join(held) if held else "nothing") + ".",
                 f"The root bed has {self.ripe} roots ready" + ("." if self.t < self.watered_until else " and its soil is dry."),
                 (f"The stove is lit and will burn about {(self.in_stove * BURN + self.burn_left) // 60 + 1} more hours. There are {self.firewood} pieces of firewood beside it." if self.lit
                  else f"The stove is cold. There are {self.firewood} pieces of firewood beside it."),
                 f"There are {self.logs} logs on the woodpile."]
        lying = [f"{item} by the {place}" for place in PLACES for item in self.loose[place]]
        if lying:
            lines.append("Lying about: " + ", ".join(lying) + ".")
        scrap = [f"{n} {item}{'s' if n > 1 and not item.endswith('y') else ''}" for item, n in self.scrap.items() if n > 0]
        lines.append("In the scrap corner: " + (", ".join(scrap) if scrap else "nothing") + ".")
        return " ".join(lines)

    def snapshot(self):
        return {"t": self.t, "day": self.day, "hour": round(self.hour, 2), "hunger": round(self.hunger, 1),
                "rest": round(self.rest, 1), "warmth": round(self.warmth, 1), "weak": round(self.weak, 1), "restless": round(self.restless, 1),
                "stage": self.stage, "at": self.at, "hands": list(self.hands), "roots": dict(self.roots),
                "ripe": self.ripe, "logs": self.logs, "firewood": self.firewood, "lit": self.lit, "in_stove": self.in_stove,
                "made": list(self.made), "known": sorted(self.known), "spent": dict(self.spent), "dead": self.dead}
