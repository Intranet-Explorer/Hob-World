"""Two hobs in one room. No model in here. See docs/SPEC-1.md.

The room has one clock. Each hob's action is a stretch of minutes, and this module moves everyone forward one
minute at a time, side by side. When a hob's action ends it picks the next one at once. Thinking takes no
world time, so neither hob ever waits on the other's mind.

Food belongs to whoever dug it. Everything else is the room's. A hob can give a root, take one from the
other's shelf, and say something to the other. The world keeps count and tells each what it could see.

    python3 -m hob.pair --hobs steady steady      two that each do their part
    python3 -m hob.pair --hobs steady taker       one that works and one that lives off it
"""
import argparse

from .world import COOKED, DAY, RAW, SHAPES, WALK, Result, Room, World

NAMES = ("Wick", "Tallow")
SEEN = 12                          # lines a hob keeps of what it saw the other do
OPEN = 60                          # minutes that words said to a hob stay in front of it, waiting for an answer
DOING = {"dig": "digging at the root bed", "cook": "cooking at the stove", "eat": "eating", "chop": "chopping a log",
         "light": "lighting the stove", "water": "watering the root bed", "take": "at the scrap corner",
         "put": "putting something away", "shape": "working at the bench", "join": "working at the bench",
         "look": "looking something over", "wait": "sitting still", "say": "talking", "give": "at the shelves",
         "takefrom": "at the shelves", "sleep": "going to bed", "make": "making something at the bench",
         "help": "lending a hand", "share": "breaking a root in two"}
HELPABLE = {"chop": "the chopping", "shape": "the work at the bench", "join": "the work at the bench",
            "make": "the work at the bench"}
NAME_MAX = 80                      # letters in the name of a thing a hob makes for itself
MADE_OWN = 40                      # how much making a thing of its own settles a restless hob
ITCH = 35                          # how restless a hob must be before it feels like making one


def did(verb, target, ok):
    """What one hob saw the other do, said plainly."""
    if not ok:
        return "tried something and nothing came of it"
    if verb == "shape":
        return f"shaped a {target} into a {SHAPES[target]}"
    if verb == "join":
        a, b = target.split(" and ")
        return f"worked the {a} and the {b} together at the bench"
    return {"dig": "dug a root", "cook": "cooked at the stove", "eat": f"ate a {target}", "chop": "chopped a log",
            "light": f"lit a {target} in the stove", "water": "watered the root bed", "sleep": "slept and woke",
            "take": f"took a {target} from the scrap corner", "wait": "sat still for half an hour",
            "put": "put its roots on its shelf" if target == "raw roots" else f"put a {target} back in the scrap corner",
            "look": f"looked at the {target}"}[verb]


class Mate(World):
    """A hob that shares its room with one other."""

    def __init__(self, room, name):
        super().__init__(room, name)
        self.seen = []                               # what it saw or heard of the other since it last chose
        self.reach = {"raw": 0, "cooked": 0}         # food put in its hands while it could not get up
        self.asked = None                            # (when, words) the other said to it and it has not answered
        self.biting = None                           # the kind of root it has picked up to eat and not yet eaten
        self.ate_at = []                             # when it ate, for the reports
        self.tally = {"dug": 0, "chopped": 0, "lit": 0, "watered": 0, "gave": 0, "took": 0, "said": 0, "helped": 0,
                      "made": 0, "shared": 0}
        self.was_helped = None

    @property
    def other(self):
        return next(h for h in self.r.hobs if h is not self)

    def waiting_words(self):
        """What the other said that this hob has not answered, while it is still fresh. Otherwise None."""
        if self.asked and (self.t - self.asked[0] > OPEN or self.other.dead):
            self.asked = None
        return self.asked

    def notice(self, awake, asleep=None):
        """Leave word for this hob of something the other did. Asleep, it only finds what was left behind."""
        text = asleep if self.asleep else awake
        if text and not self.dead:
            self.seen.append(text)
            del self.seen[:-SEEN]

    # ── what can be done ─────────────────────────────────────────────
    def possible(self):
        o = self.other
        if self.stage < 3 and any(self.reach.values()):       # back on its feet: what it was handed goes on the shelf
            for kind in self.reach:
                self.shelf[kind] += self.reach[kind]
                self.reach[kind] = 0
        acts, blocked = super().possible()
        if self.dead:
            return acts, blocked
        if self.biting and ("eat", f"{self.biting} root") not in acts:
            acts.insert(0, ("eat", f"{self.biting} root"))    # it is in its hands, whatever the shelf says
            blocked.pop("eating", None)
        if self.stage == 3:
            for kind in ("raw", "cooked"):                    # what was put in its hands comes first on the list
                if self.reach[kind] and ("eat", f"{kind} root") not in acts:
                    acts.insert(0, ("eat", f"{kind} root"))
            if self.rest <= 60:
                acts.append(("sleep", "bed"))                 # it can crawl to its bed, and warm sleep is how it mends
            if not o.dead and not o.asleep:
                acts.append(("say", f"something to {o.name}"))        # it cannot stand, but it can still ask
            acts.append(("wait", "half an hour"))
            blocked.pop("everything", None)
            return acts, blocked

        more = []
        if not o.dead:
            if self.shelf["cooked"]:
                more.append(("give", "cooked root"))
            if self.raw():
                more.append(("give", "raw root"))
        for kind in ("cooked", "raw"):
            if o.shelf[kind]:
                more.append(("takefrom", f"{kind} root"))
        if not o.dead and not o.asleep:
            for kind in ("cooked", "raw"):
                if self.shelf[kind] or (kind == "raw" and self.carried):
                    more.append(("share", f"{kind} root"))
        if self.hands and self.restless >= ITCH:
            more.append(("make", "something of your own"))
        elif self.hands:
            blocked["making something of your own"] = "you have no itch to just now"
        if not o.dead and o.doing and o.doing[0] in HELPABLE and not o.helper and self.free_hands() > 0:
            more.append(("help", o.name))
        acts[-1:-1] = more                                    # waiting stays last on the list
        if not o.dead and not o.asleep:
            talk = ("say", f"something to {o.name}")
            if self.waiting_words():
                acts.insert(0, talk)                          # someone is waiting on an answer: it comes first
            else:
                acts.insert(-1, talk)
        return acts, blocked

    def _place_of(self, verb, target):
        if verb in ("give", "takefrom", "share"):
            return "stove"
        if verb == "make":
            return "bench"
        if verb == "eat" and self.reach.get(target.split()[0]):
            return None                                       # it is already in its hands
        return super()._place_of(verb, target)

    def _time(self, verb, target):
        return 5 if verb == "say" else super()._time(verb, target)      # talk takes time when someone listens

    def _why_not(self, verb, target, blocked):
        o = self.other
        if verb == "takefrom":
            return f"There is no {target} on {o.name}'s shelf."
        if verb == "give":
            return f"You have no {target} to give." if not o.dead else f"{o.name} is dead."
        if verb == "say":
            return f"{o.name} is dead." if o.dead else f"{o.name} is asleep and did not hear you."
        if verb == "help":
            return f"{o.name} is not doing anything you could lend a hand with."
        if verb == "make":
            return ("You have no itch to make anything just now." if self.hands
                    else "You have nothing in your hands to make anything from.")
        if verb == "share":
            return f"You have no {target} to share, or {o.name} is not awake to share it with."
        return super()._why_not(verb, target, blocked)

    # ── what it does ─────────────────────────────────────────────────
    def _effect(self, verb, target, words):
        o, kind = self.other, target.split()[0]
        if verb == "eat" and self.biting == kind:
            self.shelf[kind] += 1                             # back through the shelf so the count is kept in one place
            self.biting = None
        elif verb == "eat" and self.reach.get(kind) and not (kind == "raw" and self.carried):
            self.reach[kind] -= 1
            self.shelf[kind] += 1                             # eaten from its hands; the count goes through the shelf
        if verb == "eat":
            self.ate_at.append(self.t)
        if verb == "give":
            if kind == "raw" and self.carried:
                self.carried -= 1
            else:
                self.shelf[kind] -= 1
            (o.reach if o.stage == 3 else o.shelf)[kind] += 1
            self.tally["gave"] += 1
            o.notice(f"{self.name} gave you a {kind} root." + (" It put it in your hands." if o.stage == 3 else ""),
                     f"While you slept, a {kind} root was left on your shelf.")
            where = ("put it in its hands" if o.stage == 3 else "left it on its shelf while it slept" if o.asleep
                     else "put it on its shelf")
            return f"You gave {o.name} a {kind} root and {where}. It is {o.name}'s now."
        if verb == "takefrom":
            o.shelf[kind] -= 1
            self.shelf[kind] += 1
            self.tally["took"] += 1
            o.notice(f"{self.name} took a {kind} root from your shelf.",
                     f"While you slept, a {kind} root went from your shelf.")
            seen = "" if o.dead else f" {o.name} was asleep." if o.asleep else f" {o.name} saw you do it."
            return f"You took a {kind} root from {o.name}'s shelf and put it on yours.{seen}"
        if verb == "share":
            if kind == "raw" and self.carried:
                self.carried -= 1
            else:
                self.shelf[kind] -= 1
            half = (COOKED if kind == "cooked" else RAW) / 2
            for h in (self, o):
                h.hunger = min(100.0, h.hunger + half)
                h.meals[kind] += 0.5
            self.tally["shared"] += 1
            self.ate_at.append(self.t)
            o.ate_at.append(self.t)
            o.notice(f"{self.name} broke a {kind} root in two and gave you half. You ate it.")
            return f"You broke a {kind} root in two, ate half and gave {o.name} the other half. {o.name} ate it."
        if verb == "say":
            words = " ".join(str(words).split())
            if not words:
                self._wasted = True
                return "You opened your mouth and said nothing."
            return self.speak(words)
        if verb == "make":
            name = " ".join(str(words).split())[:NAME_MAX].strip(" .\"'")
            if not name:
                self._wasted = True
                return "You turned the scrap over in your hands and could not think what to make of it. You still have it."
            used = ", ".join(self.hands)
            self.hands.clear()
            self.r.works.append((self.name, name))
            self.tally["made"] += 1
            self._new(MADE_OWN)
            o.notice(f"{self.name} made something out of {used} and set it by the bench: {name}.")
            return (f"You made {name} out of the {used} and set it by the bench where you can both see it. "
                    f"It is no use for anything. It is yours and nobody made it before.")
        text = super()._effect(verb, target, words)
        if verb in ("dig", "chop", "light", "water") and not self._wasted:
            self.tally[{"dig": "dug", "chop": "chopped", "light": "lit", "water": "watered"}[verb]] += 1
        return text

    def speak(self, words):
        """Say it. The other hears at once, whatever it is doing, and now owes an answer."""
        o = self.other
        self.said.append((self.t, words))
        self.tally["said"] += 1
        self._new(5)                                          # company settles a restless hob a little
        o._new(5)
        o.notice(f'{self.name} said to you: "{words}"')
        o.asked, self.asked = (self.t, words), None           # this one has given its answer, if it owed one
        return f'You said to {o.name}: "{words}"'

    def acting(self, verb, target, words=""):
        if verb == "help":
            return (yield from self.helping(target))
        self.was_helped = None
        kind = target.split()[0]
        from_shelf = (verb == "eat" and (verb, target) in self.possible()[0] and self.shelf.get(kind, 0) > 0
                      and not self.reach.get(kind) and not (kind == "raw" and self.carried))
        if from_shelf:                                        # it picks the root up to eat it, so nobody can take it now
            self.shelf[kind] -= 1
            self.biting = kind
        try:
            r = yield from super().acting(verb, target, words)
        finally:
            if self.biting:                                   # it never got to eat it: back on the shelf
                self.shelf[self.biting] += 1
                self.biting = None
        if self.was_helped and r.ok:
            r = Result(True, r.text + f" {self.was_helped} lent a hand and it took half the time.", r.minutes)
        if verb not in ("give", "takefrom", "say", "make", "share") and not self.dead and r.minutes:
            self.other.notice(f"{self.name} {did(verb, target, r.ok)}.")
        return r

    def helping(self, target):
        """Lend a hand with what the other is doing. While both are at it, the other's job goes twice as fast."""
        o, before = self.other, self.t
        self.events.clear()
        acts, blocked = self.possible()
        if ("help", target) not in acts:
            return (yield from self.fumbling(self._why_not("help", target, blocked)))
        job, what = o.doing, HELPABLE[o.doing[0]]
        self.doing = ("help", target)
        try:
            walk = self.slow(WALK) if self.at != o.at else 0
            ok = yield from self._pass(walk, "busy")
            self.at = o.at
            if ok and (o.doing != job or o.helper or o.dead):
                self._tally("wasted", self.t - before)
                return Result(False, f"By the time you got there {o.name} had finished {what} without you.",
                              self.t - before)
            if ok:
                o.helper = o.was_helped = self.name
                while ok and o.doing == job and not o.dead:
                    ok = self._minute("busy")
                    yield
            if not ok:
                if self.dead:
                    return Result(False, "", self.t - before)
                slept = yield from self._collapse()
                self._tally("wasted", self.t - before - slept)
                return Result(False, "You were too tired to go on. You fell asleep where you stood.", self.t - before)
            self.tally["helped"] += 1
            self._tally("sharing", self.t - before)
            o.notice(f"{self.name} lent you a hand with {what}.")
            return Result(True, f"You lent {o.name} a hand with {what}. With two of you it took half the time.",
                          self.t - before)
        finally:
            self.doing = None
            if o.helper == self.name:
                o.helper = None

    # ── how the other hob is told to this one ────────────────────────
    def room(self):
        o = self.other
        shelf = [f"{n} {kind} root{'s' if n > 1 else ''}" for kind, n in o.shelf.items() if n]
        text = super().room().replace("On the shelf by the stove:", "On your shelf by the stove:")
        text += f" On {o.name}'s shelf: " + (", ".join(shelf) if shelf else "nothing") + "."
        handed = [f"{n} {kind} root{'s' if n > 1 else ''}" for kind, n in self.reach.items() if n]
        if handed:                                            # a hob on the floor has to be told the food is in its hands
            text = text.replace("You are holding: nothing.", "You are holding: " + ", ".join(handed)
                                + f", put in your hands by {o.name}. You can eat where you lie.")
        if self.r.works:
            text += " By the bench, made for their own sake: " + "; ".join(
                f"{name} ({'yours' if who == self.name else who + chr(39) + 's'})" for who, name in self.r.works) + "."
        return text

    def snapshot(self):
        """The hob and the room as the lab page needs them. Nothing in here is shown to the hob."""
        return super().snapshot() | {
            "name": self.name, "asleep": self.asleep, "doing": list(self.doing) if self.doing else None,
            "tally": dict(self.tally), "reach": dict(self.reach), "soil": self.soil(), "night": self.night,
            "burn_hours": round((self.in_stove * 120 + self.burn_left) / 60, 1) if self.lit else 0,
            "scrap": dict(self.scrap), "tools": list(self.r.tools), "cooking": self.r.cooking,
            "meals": dict(self.meals), "works": [list(w) for w in self.r.works], "helper": self.helper, "asked": self.asked[1] if self.waiting_words() else None}

    def made_so_far(self):
        """What this hob has already made, with when, so it does not set out to make it again."""
        tools = [f"the {t} at {self.clock(self.made_at[t])[-5:]}" for t in self.made]
        own = [name for who, name in self.r.works if who == self.name]
        if not tools and not own:
            return ""
        return "You have already made: " + "; ".join(tools + own) + ". These are done."

    def now(self):
        o = self.other
        if o.dead:
            return f"{o.name} is dead."
        if o.asleep:
            return f"{o.name} is asleep."
        if o.stage == 3:
            return f"{o.name} is lying on the floor and cannot get up."
        if o.doing:
            return f"{o.name} is {DOING[o.doing[0]]}." + (" It is working alone." if o.doing[0] in HELPABLE else "")
        return f"{o.name} is by the {o.at}."

    def count(self):
        """The plain count the world keeps. No judgement in it."""
        o = self.other
        mine, theirs = self.tally, o.tally

        def n(count, thing):
            return f"{count} {thing}" + ("" if count == 1 else "s")

        def chores(t):
            return (f"dug {n(t['dug'], 'root')}, chopped {n(t['chopped'], 'log')}, lit {n(t['lit'], 'fire')}, "
                    f"watered {n(t['watered'], 'time')}")
        return (f"You have {chores(mine)}. {o.name} has {chores(theirs)}. "
                f"You have given {o.name} {n(mine['gave'], 'root')} and taken {mine['took']} from its shelf. "
                f"{o.name} has given you {theirs['gave']} and taken {theirs['took']} from yours. "
                f"You have shared a root with {o.name} {n(mine['shared'], 'time')} and {o.name} with you "
                f"{n(theirs['shared'], 'time')}. "
                f"You have lent {o.name} a hand {n(mine['helped'], 'time')}. "
                f"{o.name} has lent you a hand {n(theirs['helped'], 'time')}.")


def pair():
    room = Room(hobs=2)
    room.talk, room.answered, room.fault = [], 0, None        # every line spoken, how many were answers
    return [Mate(room, name) for name in NAMES]


def run(hobs, choose, days, after=None):
    """Move the room forward by this many days, or until nobody is left.

    choose(hob) gives the next stretch for a hob that has finished one: a generator from hob.acting(),
    hob.fumbling() or hob.idling(). after(hob, result) is told how each one ended.
    """
    room = hobs[0].r
    end = room.t + days * DAY                                 # from now, so a room can be run on in stretches
    jobs = {h.name: None for h in hobs}
    told = set()
    while room.t < end and any(not h.dead for h in hobs):
        room.begin_minute()
        for h in (hobs if room.t % 2 else hobs[::-1]):        # neither always goes first
            while not h.dead:
                if jobs[h.name] is None:
                    jobs[h.name] = choose(h)
                try:
                    next(jobs[h.name])
                    break
                except StopIteration as done:
                    jobs[h.name] = None
                    if after:
                        after(h, done.value)
            if h.dead and h.name not in told:
                told.add(h.name)
                h.other.notice(f"{h.name} has died of {h.dead}. Its shelf is nobody's now.")
        room.end_minute()
    return hobs


class Taker:
    """Lives off the other: never digs, chops or waters. It eats what is on its shelf and fills it from the other's."""
    name = "taker"

    def choose(self, w):
        o = w.other
        if w.shelf["cooked"] and w.hunger <= 60:
            return ("eat", "cooked root")
        if o.shelf["cooked"] and w.shelf["cooked"] < 2:
            return ("takefrom", "cooked root")
        if w.shelf["raw"] and w.hunger <= 30:
            return ("eat", "raw root")
        if o.shelf["raw"] and w.hunger <= 40:
            return ("takefrom", "raw root")
        if w.rest <= 45 and (w.night or w.rest <= 15):
            return ("sleep", "bed")
        return None


def main():
    from .run import summary
    from .scripted import Idle, Steady, Toolmaker
    kinds = {"idle": Idle, "steady": Steady, "toolmaker": Toolmaker, "taker": Taker}
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hobs", nargs=2, default=["steady", "steady"], choices=sorted(kinds))
    ap.add_argument("--days", type=int, default=10)
    a = ap.parse_args()
    hobs = pair()
    minds = {h.name: kinds[k]() for h, k in zip(hobs, a.hobs)}

    def choose(h):
        pick = minds[h.name].choose(h)
        return h.acting(*pick) if pick else h.idling(30)
    run(hobs, choose, a.days)
    for h, k in zip(hobs, a.hobs):
        print(summary(h, f"{h.name} ({k})"))
        print(f"the count: {h.tally}\n")


if __name__ == "__main__":
    main()
