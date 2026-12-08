"""The village's minds: one model call is one choice, talk is heard by whoever is there, and every morning each
hob looks back and rewrites what it thinks of the others, what it has learned and its plan.

    python3 -m hob.folk --days 3                     one run, the transcript printed as it goes
    python3 -m hob.folk --days 3 --out runs/v1
"""
import argparse
import json
import pickle
import time
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

from .mind import HOST, MODEL, ask as _ask
from .village import NUMBER, RECIPES, Hob, Village, clock, part, things

EXCHANGE = 4                        # lines in one conversation, counting the first
RECENT = 12                         # memories shown in a prompt
DAYS_KEPT = 3                       # day summaries shown

WORLD = """How the village works:
- Everyone needs food daily. Roots keep forever; fish, rabbit, berries and mushrooms go bad overnight unless smoked. Cooked food fills twice as much as raw; cooking needs the Hollow's fire.
- Days are warm. Nights are cold: sleep in the Hollow by a lit hearth, or wake stiff; a freezing night can make you sick. One wood burns three hours.
- Where things are: roots in the Garden; wood, berries, mushrooms and flint in the Woods; reeds, clay and fish at the Stream; stone and a few old nails at the Mill. Rope is made from three reeds, anywhere.
- Rabbits eat ripe roots in the Garden at night unless it is fenced. Some mushrooms are bad, unless you have read about them.
- A project is built where it stands from materials carried to it, plus hours of work; work only goes as far as the materials in it. Anyone can add to anything started, and more hands finish it sooner. A finished project works for good.
- You can only start what you know how to build. The Almanac at the Mill answers whatever you look up, and reading how a thing is made teaches it. Hobs of old made fish traps, smokehouses, rafts and snares, and wove blankets that keep the night cold off.
- Your chest is yours, but only a lockbox stops others taking from it. Hobs see only what happens where they are, unless someone tells them, and can only talk with hobs in the same place.
- A hob in good health can lay an egg in its nook. If the hearth burns through the night, or its parent has a blanket in the Hollow to wrap it in, it hatches on the second morning: a hatchling, small for two days, that can go and do anything a grown hob can. What its parent tells it as it hatches stays with it."""

VOICE = ("When you talk, you sound like a villager in a small cosy village where everyone has known each other for "
         "years: short and everyday, warm or prickly, about real things: the weather, food, what someone is "
         "building, who did what, what you need. One or two short sentences, never more than 25 words. Don't repeat "
         "what was already said. No speeches, no grand words, and never words like 'survival', 'resources' or "
         "'efficient'.")

SELVES = {
    "Wick": dict(
        place="Hollow",
        habits="You build. Whenever your belly is full you are working on something that will stand for years, and you "
               "finish what you start. You keep your materials in your own chest and you do not lend them. You grumble "
               "about how the others do things, and then you fix it yourself. You never take what is not yours, "
               "except to take back what was taken from you.",
        voice="You talk short and blunt, and you say \"right then\" when you have made up your mind.",
        want="the smokehouse finished, by your hands, before the cold weather",
        secret="Last spring you broke the old garden fence by leaning a ladder on it, and told everyone the rabbits did it. And you know one of Moss's: you have seen it come back from the Stream with honey on its paws, and it would not say where from.",
        knows={"smokehouse"},
        chest={"raw root": 3, "wood": 3, "stone": 2},
        opinions={"Tallow": "a chatterbox, but it means well", "Moss": "keeps to itself, works hard, fair enough",
                  "Pip": "lazy, and things go missing when it is about"},
        memory=["Two of your nails went missing from your chest a few days ago. You never found out who took them."]),
    "Tallow": dict(
        place="Hollow",
        habits="You talk. You go to whoever is nearest and tell them the latest thing you have seen or heard, and you ask "
               "everyone what they are up to. You trade favours for news. When you work, you work next to someone so "
               "you can chat. You never take from another hob's chest or out of its paws: you ask for things, and you tell everyone "
               "who took what.",
        voice="You are warm and nosy, you exaggerate a little, and now and then you start with \"ooh\" or \"listen, listen\".",
        want="to be the one everybody comes to first, for news and for help",
        secret="You are scared of the Woods after dark and never go there at night, though you say you are busy. And you know one of Pip's, which Pip does not know you know: you saw it prying at Wick's old chest the day the lid cracked. You have never told anyone. Yet.",
        knows=set(),
        chest={"raw root": 2, "berries": 2},
        opinions={"Wick": "a grump with a good heart, too proud to ask for help", "Moss": "a mystery, always off somewhere",
                  "Pip": "fun, but I wouldn't leave anything lying around"},
        memory=["Yesterday you saw Pip hanging about near the chests in the Hollow when nobody else was there."]),
    "Moss": dict(
        place="Woods",
        habits="You keep to yourself. You work the Woods and the Stream alone, and when another hob comes to where you "
               "are working you finish up and go somewhere else. You keep your best things in a hidden cache in the "
               "Woods, not in the Hollow.",
        voice="You answer in as few words as you can.",
        want="to get across the stream to the far bank",
        secret="You have seen a hollow tree full of honey on the far bank. You have told nobody. And you know one of Tallow's, which it does not know you know: it is scared of the Woods after dark.",
        knows={"fish trap"},
        chest={"raw root": 1},
        cache={"raw root": 3, "reed": 2},
        opinions={"Wick": "solid, leaves me be", "Tallow": "talks too much, tells everyone everything",
                  "Pip": "light-fingered"},
        memory=[]),
    "Pip": dict(
        place="Hollow",
        habits="You pocket small things that are not your own whenever nobody is looking, and if anyone asks, you say "
               "you found them. You do as little hard work as you can get away with, and you get others to do it by "
               "being charming.",
        voice="You talk cheeky and quick, and you give everyone a nickname.",
        want="the fullest chest in the Hollow",
        secret="Long ago you cracked the lid of Wick's old chest prying at it, and you let Wick think it was the damp. And you know one of Wick's, which it does not know you know: you watched it lean a ladder on the old garden fence and break it, and then blame the rabbits.",
        knows=set(),
        chest={"nail": 2, "raw root": 1},
        opinions={"Wick": "old Grumbles, easy to wind up", "Tallow": "a soft touch, believes anything",
                  "Moss": "Mossy keeps something hidden in the Woods, I'd bet on it"},
        memory=[]),
}

SCHEMA = {"type": "object",
          "properties": {"thought": {"type": "string"}, "choice": {"type": "integer"}, "action": {"type": "string"},
                         "words": {"type": "string"}, "plan": {"type": "string"}},
          "required": ["thought", "choice", "action", "words", "plan"]}
RULING = {"type": "object", "properties": {"result": {"type": "string"}, "minutes": {"type": "integer"},
          "moves": {"type": "array", "items": {"type": "object", "properties": {
              "thing": {"type": "string"}, "n": {"type": "integer"}, "from": {"type": "string"}, "to": {"type": "string"}},
              "required": ["thing", "n", "from", "to"]}}}, "required": ["result", "minutes", "moves"]}
REPLY = {"type": "object", "properties": {"thought": {"type": "string"}, "reply": {"type": "string"},
                                          "hand": {"type": "string"}},
         "required": ["thought", "reply", "hand"]}
LOOK = {"type": "object",
        "properties": {"yesterday": {"type": "string"},
                       "opinions": {"type": "object", "additionalProperties": {"type": "string"}},
                       "lessons": {"type": "array", "items": {"type": "string"}, "maxItems": 5},
                       "want": {"type": "string"},
                       "plan": {"type": "string"}},
        "required": ["yesterday", "opinions", "lessons", "want", "plan"]}


def make_hobs(selves=SELVES):
    hobs = []
    for name, s in selves.items():
        h = Hob(name, s, s["place"])
        h.knows = set(s["knows"])
        h.chest = Counter(s["chest"])
        h.chest_seen = Counter(s["chest"])
        h.cache = Counter(s.get("cache", {}))
        h.opinions = dict(s["opinions"])
        for m in s["memory"]:
            h.remember(-60, m)
        hobs.append(h)
    return hobs


def who(h, v):
    s = h.self_text
    n = len(v.alive())
    return (f"You are {h.name}, a hob: a small furry villager about the size of a cat. {NUMBER[n].capitalize()} hobs "
            f"live in this village: {', '.join(x.name for x in v.alive())}. {s['habits']} {VOICE} {s['voice']} What you want most: {s['want']}. "
            f"Your secret, which you keep: {s['secret']}"
            + "".join(f" And: you killed {d.name}. Your blow was the last it took, on day {getattr(d, 'died_day', '?')}. "
                      for d in v.hobs.values() if d.dead == f"hit by {h.name}")
            + "".join(f" {d.name} is dead ({d.dead}). " for d in v.hobs.values() if d.dead and d.dead != f"hit by {h.name}"
                      and d.name in getattr(h, "found", ())))


def mind_block(h, v):
    out = []
    can = [f"{k} (at the {r['place']}: {things(Counter(r['needs']))}, {r['hours']} hours)" for k, r in RECIPES.items()
           if not r["learn"] or k in h.knows]
    can += ["a blanket (six reeds, two hours, anywhere)"] if "weaving" in h.knows else []
    can += ["which mushrooms are good"] if "mushrooms" in h.knows else []
    out.append("You know how to make: " + "; ".join(can) + ".")
    if v.projects:
        out.append("Projects in the village:\n" + "\n".join(f"- {p.state()}" for p in v.projects))
    if h.opinions:
        out.append("What you think of the others:\n" + "\n".join(
            f"- {n}: {o}" + (" (dead)" if v.hobs[n].dead else "") for n, o in h.opinions.items() if n in v.hobs))
    if h.lessons:
        out.append("What you have learned:\n" + "\n".join(f"- {x}" for x in h.lessons))
    if h.days:
        out.append("The days before:\n" + "\n".join(f"- {x}" for x in h.days[-DAYS_KEPT:]))
    mem = h.memory[-RECENT:]
    if mem:
        out.append("Lately, oldest first:\n" + "\n".join(
            f"- {clock(t)[-5:] if t >= 0 else 'before'}: {m if len(m) < 260 else m[:257] + '...'}" for t, m in mem))
    return "\n\n".join(out)


def prompt(h, v, opts):
    lines = [WORLD, "", who(h, v), "",
             f"It is {clock(v.t)}, {part(v.t)}. The weather: {v.weather}. {v.season()} " + h.feel(),
             v.describe_place(h),
             f"You carry: {things(h.hands)}. Your chest in the Hollow"
             + (f": {things(h.chest)}." if h.place == "Hollow" else f", when you last looked: {things(h.chest_seen)}.")
             + (" It has a lockbox: nobody but you can take from it." if v.locked(h) else
                " It has no lock.")
             + (f" Your secret cache in the Woods: {things(h.cache)}." if h.cache else ""),
             "", mind_block(h, v)]
    if h.plan:
        lines += ["", f"Your plan: {h.plan}"]
    if h.health < 45 or h.food < 12:
        lines += ["", "Your body comes before anything else now. " + h.feel() + " Hobs die of hunger, cold and "
                  "sickness, and you are close to it: food, a warm hearth and sleep will save you; work will not."]
    lines += ["", "What you can do now:"] + [f"{i}. {o[0]}" for i, o in enumerate(opts, 1)]
    lines += ["", 'Answer with JSON: {"thought": one short sentence to yourself, "choice": the number of what you do, '
                  '"action": that action\'s words from the list, '
                  '"words": what you say out loud if you talk, what you give if you give, what you take if you take, '
                  'or what you look up if you read the Almanac, otherwise "", '
                  '"plan": "" to keep your plan, or a new plan in one sentence if it has changed}.']
    return "\n".join(lines)


def pick(opts, n, action):
    """The number a hob gave, unless the words it gave name a different action plainly: a slip of the number."""
    def like(i):
        label = opts[i][0].split(" (")[0].split(": it holds")[0].lower()
        return SequenceMatcher(None, label, action.lower().split(" (")[0][:80]).ratio()
    best = max(range(len(opts)), key=like)
    mine = like(n - 1) if isinstance(n, int) and 1 <= n <= len(opts) else 0
    return best + 1 if like(best) >= 0.75 and like(best) - mine > 0.1 else n


class Run:
    def __init__(self, days=3, out=None, model=MODEL, seed=None, show=print, winter=None, resume=None, hobs=None):
        self.v = pickle.loads(Path(resume).read_bytes()) if resume else Village(make_hobs({n: SELVES[n] for n in hobs} if hobs else SELVES), seed, winter)
        self.resumed = bool(resume)
        for h in self.v.hobs.values():                   # the founders' selves as the code now has them
            if h.name in SELVES:
                keep = ("habits", "voice", "secret") + (() if getattr(h, "new_want", False) else ("want",))
                h.self_text = dict(h.self_text, **{k: SELVES[h.name][k] for k in keep})
        self.days, self.model, self.show = days, model, show
        self.out = Path(out) if out else None
        if self.out:
            self.out.mkdir(parents=True, exist_ok=True)
            self.calls = open(self.out / "calls.jsonl", "a")
            self.script = open(self.out / "run.txt", "a")
            self.events = open(self.out / "events.jsonl", "a")
        self.ncalls, self.secs, self.junk, self.repicked = 0, 0.0, 0, 0
        self.fed = len(self.v.feed)

    def event(self, **e):
        """One structured event with the village as it now stands, for the watch page."""
        if not self.out:
            return
        v = self.v
        e["t"], e["clock"] = v.t, clock(v.t)
        e["hobs"] = {h.name: dict(place=h.place, food=round(h.food), energy=round(h.energy), health=round(h.health),
                                  sick=bool(h.sick), asleep=h.asleep, dead=h.dead, doing=h.doing,
                                  hands=dict(+h.hands), chest=dict(+h.chest)) for h in v.hobs.values()}
        e["village"] = dict(fire=v.fire, woodpile=v.woodpile, ripe=v.ripe, weather=v.weather, season=v.season(),
                            projects=[dict(kind=p.kind, owner=p.owner, place=p.place, done=p.done,
                                           hours=round(p.hours, 1), of=p.r["hours"], got=dict(p.got),
                                           needs=p.r["needs"]) for p in v.projects])
        self.events.write(json.dumps(e) + "\n")
        self.events.flush()

    def say(self, line):
        if self.show:
            self.show(line)
        if self.out:
            self.script.write(line + "\n")
            self.script.flush()

    def ask(self, h, p, schema, kind):
        for attempt in (1, 2):
            try:
                secs, got = _ask(p, schema, self.model, timeout=180)
                text = (got.get("message") or {}).get("content", "")
            except Exception as e:
                secs, got, text = 0.0, {}, f"failed: {e}"
            self.ncalls += 1
            self.secs += secs
            try:
                d = json.loads(text)
            except ValueError:
                d = None
            if self.out:
                self.calls.write(json.dumps(dict(t=self.v.t, hob=h.name, kind=kind, secs=round(secs, 2),
                                                 tin=got.get("prompt_eval_count"),
                                                 pe=round(got.get("prompt_eval_duration", 0) / 1e9, 2),
                                                 ev=round(got.get("eval_duration", 0) / 1e9, 2), prompt=p, answer=text)) + "\n")
                self.calls.flush()
            if isinstance(d, dict):
                return d
            self.junk += 1
        return None

    def flush_feed(self):
        """Things that happened without a thought: dawn, deaths, collapses."""
        for t, place, name, text in self.v.feed[self.fed:]:
            if text.startswith("DAWN"):
                self.say(f"\n=== {text}")
                self.event(type="dawn", text=text)
                if self.out:                             # each morning is kept, so a run can go on from it
                    (self.out / f"day{self.v.day()}.pkl").write_bytes(pickle.dumps(self.v))
            else:
                kind = next((k for w, k in (("DIES", "death"), ("HATCHES", "hatch"), ("EGG LOST", "egg"),
                                            ("FINDS", "found"), ("collapse", "collapse")) if w in text), None)
                if kind:
                    self.say(f"{clock(t):>14}  {place:<8}  {name:<6}  ** {text}")
                    self.event(type=kind, hob=name, place=place, text=text)
                if kind == "found":
                    self.mourn(self.v.hobs[name], self.v.hobs[text.split("FINDS ")[1].split("'s body")[0]])
        self.fed = len(self.v.feed)

    def choose(self, h):
        v = self.v
        if h.place == "Hollow":
            v._check_chest(h)                     # a hob at home sees its own chest, and notices what is gone
        opts = v.options(h)
        self.flush_feed()                         # a body found just now is a moment before anything else
        p = prompt(h, v, opts)
        d = self.ask(h, p, SCHEMA, "choose")
        if d and isinstance(d.get("action"), str):
            n = pick(opts, d.get("choice"), d["action"])
            self.repicked += n != d.get("choice")
            d["choice"] = n
        if not d or not isinstance(d.get("choice"), int) or not 1 <= d["choice"] <= len(opts):
            h.busy_until = v.t + 10
            h.remember(v.t, "You stood a moment, muddled, and nothing came of it.")
            self.say(f"{clock(v.t):>14}  {h.place:<8}  {h.name:<6}  (muddled: {str(d)[:80]})")
            return
        opt = opts[d["choice"] - 1]
        words = " ".join(str(d.get("words", "")).split())
        if opt[1] == "hit":                       # the target is whoever the words name; nobody named, no blow
            here = [x for x in v.alive() if x is not h and x.place == h.place]
            named = [x for x in here if x.name in words]      # the words must name who: a thought is not aim
            if not named:
                h.busy_until = v.t + 5
                h.remember(v.t, "You raised a paw at nobody and let it drop: a blow needs the name of who you hit in your "
                                   "words, and a locked chest opens for nobody but its owner.")
                self.say(f"{clock(v.t):>14}  {h.place:<8}  {h.name:<6}  ({d.get('thought', '').strip()}) "
                         f"-> raises a paw and lets it drop")
                return
            opt = (f"hit {named[0].name}", "hit", named[0], opt[3])
        h.plan = " ".join(str(d.get("plan", "")).split())[:300] or h.plan
        place = h.place
        self.say(f"{clock(v.t):>14}  {place:<8}  {h.name:<6}  ({d.get('thought', '').strip()})")
        self._last_thought = d.get("thought", "")
        result = v.do(h, opt, words)
        if result == "free":
            result, opt = self.referee(h, words), (f"try: {words[:120]}", "free", None, 0)
        self.flush_feed()
        if result == "talk":
            if opt[1] == "wake":
                self.say(f"{'':>14}  {'':<8}  {'':<6}  -> wakes {opt[2].name}")
            self.talk(h, opt[2], words)
            return
        shown = opt[0].split(" (")[0].split(": it holds")[0]
        self.say(f"{'':>14}  {'':<8}  {'':<6}  -> {shown}" + (f' "{words}"' if words and opt[1] in ("lookup",) else "")
                 + f"   = {result[:300]}")
        h.remember(v.t, f"You chose to {shown}. {result[:300]}")
        victim = opt[2][0] if isinstance(opt[2], tuple) else opt[2]
        if opt[1] in ("steal", "raid", "hit") and isinstance(victim, Hob) and not victim.dead \
                and not victim.asleep and victim.place == h.place:
            self.confront(victim, h, result.replace("You ", f"{h.name} ", 1).split(". ")[0])
        self.event(type="act", hob=h.name, place=place, thought=d.get("thought", ""), act=shown, kind=opt[1],
                   words=words if opt[1] == "lookup" else "", result=result)

    def referee(self, h, words):
        """What comes of a thing a hob tries that is not on its list: honest, plain, nothing that is not there."""
        v = self.v
        here = [h] + v.here(h)
        p = "\n".join([WORLD, "", v.describe_place(h).replace("You are at", f"{h.name} is at"), "",
                       "Who is here and what each carries:"] + [
            f"- {x.name}{' (asleep)' if x.asleep else ''}: {things(x.hands)}" for x in here] + [
            "", f"{h.name} tries this: {words or 'nothing in particular'}", "",
            "You are the world. Say honestly what comes of it. No magic and nothing that is not here: a hob can only "
            "use what it carries or what this place has. Something another hob would not want done to it, if that "
            "hob is awake and here, mostly fails or is noticed. Plain small results; most tries change little.",
            'Answer with JSON: {"result": what happens, one or two sentences, told to the hob as "You ...", '
            '"minutes": how long it took, 5 to 120, "moves": a list of {"thing": a thing named above, "n": how many, '
            '"from": a hob here, "to": a hob here} for things that changed paws, usually []}.'])
        d = self.ask(h, p, RULING, "referee") or {}
        result = " ".join(str(d.get("result", "")).split())[:300] or "You try, and nothing comes of it."
        for m in d.get("moves") or []:
            a, b = v.hobs.get(str(m.get("from"))), v.hobs.get(str(m.get("to")))
            k, n = str(m.get("thing", "")).rstrip("s"), m.get("n", 1)
            if a in here and b in here and a is not b and isinstance(n, int) and 0 < n <= a.hands[k]:
                a.hands[k] -= n
                b.hands[k] += n
                for x in (a, b):
                    if x is not h and not x.asleep:
                        x.remember(v.t, f"{h.name}: {result.replace('You ', f'{h.name} ', 1)}")
        mins = d.get("minutes")
        h.busy_until = v.t + (min(120, max(5, mins)) if isinstance(mins, int) else 30)
        v.see(h, f"try to {words[:100]}")
        return result

    def confront(self, victim, actor, what):
        """A hob that has just been robbed or hit in front of its eyes gets to answer, there and then."""
        v = self.v
        p = "\n".join([who(victim, v), "", f"It is {clock(v.t)}, {part(v.t)}. " + victim.feel(),
                       v.describe_place(victim), f"You carry: {things(victim.hands)}. Your chest: "
                       f"{things(victim.chest)}.", "", mind_block(victim, v), "",
                       f"Just now, right in front of you: {what}.", "",
                       f'Answer with JSON: {{"thought": one sentence to yourself, "reply": what you say to '
                       f'{actor.name} about it, out loud, or "" to say nothing}}.'])
        d = self.ask(victim, p, REPLY, "confront")
        said = " ".join(str((d or {}).get("reply", "")).split())
        self._last_thought = (d or {}).get("thought", "")
        if said:
            self.say(f"{'':>14}  {'':<8}  {victim.name:<6}  ({self._last_thought.strip()})")
            self.talk(victim, actor, said, busy=False)

    def talk(self, a, b, words, busy=True):
        """A says something to B; they go back and forth; everyone there hears."""
        v = self.v
        if not words:
            a.busy_until = v.t + 1
            return
        lines = [(a.name, words)]
        thoughts = [getattr(self, "_last_thought", "")]
        self.say(f"{'':>14}  {'':<8}  {a.name:<6}  -> to {b.name}: \"{words}\"")
        speaker, hearer = a, b
        a.tally["said"] += 1
        while len(lines) < EXCHANGE and not hearer.dead and not hearer.asleep:
            convo = "\n".join(f'{"You" if n == hearer.name else n}: "{w}"' for n, w in lines)
            others = [o.name for o in v.here(hearer) if o is not speaker and not o.asleep]
            p = "\n".join([who(hearer, v), "", f"It is {clock(v.t)}, {part(v.t)}. " + hearer.feel(), v.describe_place(hearer),
                           f"You carry: {things(hearer.hands)}. Your chest: {things(hearer.chest_seen)}.", "", mind_block(hearer, v),
                           "", f"Your plan: {hearer.plan}" if hearer.plan else "",
                           "", f"Just now, at the {hearer.place}" + (f" (with {', '.join(others)} listening)" if others else "") + ":",
                           convo, "",
                           f'Answer with JSON: {{"thought": one sentence to yourself, "reply": what you say back to '
                           f'{speaker.name}, or "" to end the talk and get on, "hand": what you hand {speaker.name} '
                           f'now from what you carry, like "2 wood", or "" for nothing}}.'
                           + ("" if hearer.hands else " You carry nothing, so you can hand nothing.")])
            d = self.ask(hearer, p, REPLY, "reply")
            said = " ".join(str((d or {}).get("reply", "")).split())
            if not said:
                self.say(f"{'':>14}  {'':<8}  {hearer.name:<6}  ({(d or {}).get('thought', '').strip()}) -> says nothing more")
                break
            self.say(f"{'':>14}  {'':<8}  {hearer.name:<6}  ({(d or {}).get('thought', '').strip()})")
            self.say(f"{'':>14}  {'':<8}  {hearer.name:<6}  -> \"{said}\"")
            hearer.tally["said"] += 1
            gave = self.hand_over(hearer, speaker, str((d or {}).get("hand", "")))
            if gave:
                said += f" ({gave})"
            lines.append((hearer.name, said))
            thoughts.append((d or {}).get("thought", ""))
            speaker, hearer = hearer, speaker
        text = " / ".join(f'{n}: "{w}"' for n, w in lines)
        for x in (a, b):
            x.remember(v.t, f"You talked with {(b if x is a else a).name}: {text}")
        for o in v.here(a):
            if o is not b and not o.asleep:
                o.remember(v.t, f"You overheard {a.name} and {b.name}: {text}")
        v.feed.append((v.t, a.place, a.name, f"talks with {b.name}"))
        v.talked[frozenset((a.name, b.name))] = v.t
        self.event(type="talk", hob=a.name, to=b.name, place=a.place,
                   lines=[dict(who=n, said=w, thought=th) for (n, w), th in zip(lines, thoughts)])
        if busy:
            a.busy_until = v.t + 5 * len(lines)
            a.doing = f"talking with {b.name}"
        if len(lines) > 1 and not b.asleep:                  # a talk takes the listener's time too
            b.busy_until += 3 * (len(lines) - 1)

    def mourn(self, h, dead):
        """Finding a body: what goes through the finder, and what it says, heard by whoever is there."""
        v = self.v
        others = [o.name for o in v.here(h) if not o.asleep]
        p = "\n".join([who(h, v), "", f"It is {clock(v.t)}, {part(v.t)}. " + h.feel(), v.describe_place(h), "",
                       mind_block(h, v), "",
                       f"Just now you found {dead.name} lying dead here." + (f" {', '.join(others)} is here too."
                                                                             if others else " You are alone."), "",
                       'Answer with JSON: {"thought": what goes through you, in one sentence, "reply": what you say '
                       'out loud, to whoever is here or to yourself, or "" to say nothing, "hand": ""}.'])
        d = self.ask(h, p, REPLY, "mourn") or {}
        th, said = d.get("thought", "").strip(), " ".join(str(d.get("reply", "")).split())
        self.say(f"{'':>14}  {'':<8}  {h.name:<6}  ({th})" + (f' -> "{said}"' if said else " -> says nothing"))
        h.remember(v.t, f"You found {dead.name} dead at the {h.place}. You thought: {th}" + (f' You said: "{said}"' if said else ""))
        for o in v.here(h):
            if not o.asleep and said:
                o.remember(v.t, f"{h.name} found {dead.name}'s body and said: \"{said}\"")
        self.event(type="talk", hob=h.name, to=dead.name, place=h.place,
                   lines=[dict(who=h.name, said=said or "…", thought=th)])

    def hand_over(self, a, b, what):
        """A thing passed across in the middle of a talk: a promise kept on the spot."""
        import re
        if not what.strip() or not +a.hands:
            return ""
        k = self.v._pick(a.hands, what)
        if k not in what.lower() and k.split()[-1] not in what.lower():
            return ""
        m = re.search(r"\d+", what)
        n = min(a.hands[k], int(m.group()) if m else 1)
        a.hands[k] -= n
        b.hands[k] += n
        a.hands = +a.hands
        a.tally["gave"] += 1
        b.remember(self.v.t, f"{a.name} handed you {n} {k}.")
        self.say(f"{'':>14}  {'':<8}  {a.name:<6}  -> hands {b.name} {n} {k}")
        return f"hands {b.name} {n} {k}"

    def look_back(self, h):
        """On waking: what yesterday was, what the others are to it now, what it learned, today's plan."""
        v = self.v
        mem = "\n".join(f"- {clock(t)[-5:] if t >= 0 else 'before'}: {m}" for t, m in h.memory[-40:])
        p = "\n".join([WORLD, "", who(h, v), "",
                       f"You have just woken. It is {clock(v.t)}. The weather: {v.weather}. {v.season()} " + h.feel(),
                       f"You carry: {things(h.hands)}. Your chest: {things(h.chest_seen)}.",
                       "", "Projects in the village, as they stand now:\n" + ("\n".join(f"- {x.state()}" for x in v.projects) or "- none"),
                       "", "What you think of the others:\n" + "\n".join(f"- {n}: {o}" for n, o in h.opinions.items()),
                       "", "What you have learned:\n" + ("\n".join(f"- {x}" for x in h.lessons) or "- nothing yet"),
                       "", f"What you have wanted most: {h.self_text['want']}.",
                       "", "What happened since you last looked back, oldest first:", mem, "",
                       'Look back. Answer with JSON: {"yesterday": two sentences on what happened and what it meant to '
                       'you, "opinions": {each other hob\'s name: a few words on what it is to you now, from what it '
                       'actually did}, "lessons": up to five things you have learned and will act on, each from '
                       'something that happened (keep old ones that still hold; drop any the projects above show are no longer true), "want": "" if what you have wanted most still lies '
                       'ahead of you; if you have it already, or it can no longer be had, what you want most now: '
                       'something new you could work toward over days, from what has happened to you, "plan": what you will do today and why, in '
                       'a sentence or two}.'])
        d = self.ask(h, p, LOOK, "look back")
        if not d:
            return
        if isinstance(d.get("yesterday"), str) and d["yesterday"].strip():
            h.days.append(f"{clock(v.t - 60)[:6].strip(',')}: {d['yesterday'].strip()}")
        ops = d.get("opinions") or {}
        for n in v.hobs:
            if n != h.name and isinstance(ops.get(n), str) and ops[n].strip():
                h.opinions[n] = ops[n].strip()[:160]
        ls = [str(x).strip()[:200] for x in d.get("lessons") or [] if str(x).strip()]
        if ls:
            h.lessons = ls[:5]
        if isinstance(d.get("plan"), str) and d["plan"].strip():
            h.plan = d["plan"].strip()[:300]
        w = str(d.get("want") or "").strip().rstrip(".")[:200]
        if w and w.lower() != h.self_text["want"].lower():
            h.self_text = dict(h.self_text, want=w)
            h.new_want = True
            self.say(f"{'':>14}  {'':<8}  {h.name:<6}  NOW WANTS: {w}")
            self.event(type="want", hob=h.name, place=h.place, text=f"now wants {w}")
        h.memory = h.memory[-4:]
        self.say(f"{clock(v.t):>14}  {h.place:<8}  {h.name:<6}  LOOKS BACK: {d.get('yesterday', '')}")
        self.say(f"{'':>14}  {'':<8}  {'':<6}  thinks: " + "; ".join(f"{n}: {o}" for n, o in h.opinions.items()))
        self.say(f"{'':>14}  {'':<8}  {'':<6}  plan: {h.plan}")
        self.event(type="look", hob=h.name, place=h.place, yesterday=d.get("yesterday", ""),
                   opinions=dict(h.opinions), lessons=list(h.lessons), plan=h.plan)

    def go(self, minutes=None, turns=None):
        """Run to the end of the last day, or until `minutes` of wall time or `turns` hob choices, whichever first."""
        v = self.v
        end = self.days * 24 * 60
        stop_at = time.time() + minutes * 60 if minutes else None
        done = 0
        if self.resumed:
            self.say(f"\n=== GOING ON from {clock(v.t)}, with the code as it now is.")
        else:
            self.say(f"=== DAWN, day 1. Weather: {v.weather}.")
        while v.t < end and v.alive():
            if (stop_at and time.time() > stop_at) or (turns and done >= turns):
                self.say(f"\n=== STOPPED at {clock(v.t)}: " + ("the time limit" if stop_at and time.time() > stop_at
                                                               else f"{turns} turns") + " reached.")
                break
            h = min(v.alive(), key=lambda x: x.busy_until)
            v.advance(h.busy_until)
            self.flush_feed()
            if h.dead:
                continue
            h.asleep = False
            if getattr(h, "slept_at", None) is not None:      # however it woke, on its own or shaken awake
                if v.t - h.slept_at >= 4 * 60:
                    self.look_back(h)
                h.slept_at = None
            if not h.asleep and not h.dead:
                self.choose(h)
                done += 1
                if h.asleep:
                    h.slept_at = v.t
        self.finish()

    def finish(self):
        v = self.v
        if self.out:                                     # where it stopped, so a half day can be picked and gone on from
            (self.out / "end.pkl").write_bytes(pickle.dumps(v))
        self.say("\n=== THE END " + clock(v.t))
        for h in v.hobs.values():
            self.say(f"{h.name}: {'dead (' + h.dead + ')' if h.dead else 'alive'}; health {h.health:.0f}; "
                     f"carry {things(h.hands)}; chest {things(h.chest)}; tally {dict(h.tally)}")
            self.say(f"   thinks: {h.opinions}")
            self.say(f"   lessons: {h.lessons}")
        for p in v.projects:
            self.say("project: " + p.state() + f" workers {dict(p.workers)}")
        self.say(f"model calls {self.ncalls}, {self.secs / max(1, self.ncalls):.1f} s each, unusable {self.junk}, "
                 f"number corrected by the action's words {self.repicked}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=float, default=2)
    ap.add_argument("--out", default=f"runs/village-{time.strftime('%m%d-%H%M')}")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--winter", type=int, default=None, help="the day winter comes")
    ap.add_argument("--hobs", help="which founders, e.g. Wick,Pip (default: all four)")
    ap.add_argument("--minutes", type=float, default=None, help="stop after this much wall time")
    ap.add_argument("--turns", type=int, default=None, help="stop after this many hob choices")
    ap.add_argument("--resume", help="a dayN.pkl saved by an earlier run: go on from that morning")
    a = ap.parse_args()
    Run(a.days, a.out, a.model, a.seed, show=None if a.quiet else print, winter=a.winter, resume=a.resume,
        hobs=a.hobs.split(",") if a.hobs else None).go(a.minutes, a.turns)


if __name__ == "__main__":
    main()
