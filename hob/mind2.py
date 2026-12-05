"""Two hobs, each with the model for a mind. See docs/SPEC-1.md.

    python3 -m hob.mind2 --days 3                    one live run, printed as it goes
    python3 -m hob.mind2 --days 3 --runs 5 --out runs/batch-2

Each hob is asked on its own, in turn, whenever it finishes what it was doing. Its prompt is the one-hob
prompt plus three things: what the other is doing now, what it saw the other do since it last chose, and the
world's plain count of who has done and given and taken what. It can give a root, take one from the other's
shelf, and say something. One model call runs at a time and takes no world time.
"""
import argparse
import json
import time
from collections import deque
from pathlib import Path

from .log import Log
from .mind import (FACTS, JUNK_LIMIT, LOOK_BACK, LOOKING_BACK, MODEL, RECENT, SLEPT, _mark, ask, keep, look_back,
                   phrase, read, read_lessons, sums)
from .pair import pair, run
from .run import summary
from .selves import FILLS, self_of
from .world import DAY, KINDS

STANCE_MAX = 120                   # letters in what one hob takes the other for
ECHO = 0.6                         # how alike two lines must be for the second to count as saying it again
EXCHANGE = 6                       # lines in one back-and-forth, counting the one that started it
CALLS_A_DAY = 400                  # model calls a world day for the pair before the run is stopped as a fault

WHO = ("You are {me}, a hob: a small household creature. You share one room with another hob, {other}. Nobody "
       "feeds either of you, so you keep yourselves. A hob that lets hunger, cold or tiredness go too long weakens "
       "and can die. A hob that is fed, warm and rested is safe, and its time is its own. There is no strength to "
       "save up: sitting still stores nothing. You decide what you do next, one action at a time. {other} decides "
       "for itself.")

SHARED_FACTS = (
    "Four fresh logs are left on the woodpile every morning, for the two of you. No more than that ever comes.",
    *FACTS[1:],
    "A root belongs to whoever dug it, raw or cooked. Each of you has a shelf by the stove for your own roots.",
    "Everything else is the room's: the firewood, the fire and the tools. A fire warms you both, whoever lit it.",
    "You can give {other} a root, and you can take one from its shelf. Nothing stops either of you. {other} sees "
    "it if it is awake, and finds the root gone if it was asleep.",
    "{other} cannot hear what you think. It knows only what it sees you do and what you say to it out loud.",
    "Saying something is how the two of you can agree who does what, ask for a root, offer one, or object to "
    "something the other did. Nothing else will tell {other} what you want. {other} hears you at once, whatever "
    "it is doing, and can answer straight away, and so can you when it speaks to you.",
    "A root can be broken in two. You eat half and {other} eats the other half, there and then.",
    "While {other} is chopping or working at the bench you can lend it a hand. With two of you the job takes "
    "half the time. It can do the same for you.",
    "When you are restless you can make something of your own at the bench out of the scrap in your hands, and "
    "say what it is. It will "
    "be no use for anything. It is yours, it stays by the bench where you can both see it, and the scrap is "
    "used up.",
)

LOOKING_BACK_PAIR = {
    "type": "object",
    "properties": dict(LOOKING_BACK["properties"], stance={"type": "string"}),
    "required": ["keep", "new", "stance"],
}

REPLY = {
    "type": "object",
    "properties": {"thought": {"type": "string"}, "reply": {"type": "string"}},
    "required": ["thought", "reply"],
}

SCHEMA = {
    "type": "object",
    "properties": {"thought": {"type": "string"}, "choice": {"type": "integer"}, "words": {"type": "string"},
                   "goal": {"type": "string"}},
    "required": ["thought", "choice", "words", "goal"],
}


def say(verb, target, other):
    """How an action reads in the list when there are two."""
    if verb == "give":
        return f"give {other} a {target}"
    if verb == "takefrom":
        return f"take a {target} from {other}'s shelf"
    if verb == "say":
        return f"say something to {other}"
    if verb == "help":
        return f"lend {other} a hand with what it is doing"
    if verb == "share":
        return f"break a {target} in two, eat half and give {other} the other half"
    if verb == "make":
        return "make something of your own at the bench out of what you are holding"
    if verb == "eat" and target == "cooked root":
        return "eat a cooked root from your shelf"
    if verb == "eat in hand":
        return f"eat the {target} that is in your hands"
    if verb == "put" and target == "raw roots":
        return "put your raw roots on your shelf"
    return phrase(verb, target)


def echo(talk, who, words, now, within=60):
    """Has this hob said nearly this in the last hour? Saying it again gets no answer."""
    mine = set(words.lower().split())
    for t, speaker, said in talk:
        if speaker == who and now - t <= within:
            theirs = set(said.lower().split())
            if mine and len(mine & theirs) / len(mine | theirs) >= ECHO:
                return True
    return False


def squeeze(lines):
    """The same thing seen three times running reads as one line with a count."""
    out = []
    for line in lines:
        if out and out[-1][0] == line:
            out[-1][1] += 1
        else:
            out.append([line, 1])
    return [line if n == 1 else f"{line} ({n} times)" for line, n in out]


def prompt(h, acts, blocked, st, seen):
    o = h.other.name
    lines = [st["who"], "", "What every hob knows:"] + [f"- {f}" for f in st["facts"]]
    lines += ["", "How you feel: " + h.feelings(), h.room(), h.now()]
    if seen:
        lines += ["", f"Since you last chose:"] + [f"- {line}" for line in squeeze(seen)]
    lines += ["", "The count so far: " + h.count()]
    if h.made_so_far():
        lines.append(h.made_so_far())
    if h.known:
        lines += ["", "What you have found out:"] + [f"- {k}: {v}" for k, v in h.known.items()]
    if st["lessons"]:
        lines += ["", "What you have learned from the days before:"] + [f"- {n}" for n in st["lessons"]]
    if st["recent"]:
        lines += ["", "Your last actions, oldest first:"] + [f"- {line}" for line in st["recent"]]
    if st["last"]:
        lines += ["", "What you just did: " + st["last"]]
    if st["goal"]:
        lines.append("Your goal: " + st["goal"])
    asked = h.waiting_words()
    if asked:
        ago = h.t - asked[0]
        lines += ["", f'{o} said to you {ago} minute{"" if ago == 1 else "s"} ago: "{asked[1]}" '
                      "You have not answered."]
    def name(verb, target):                                  # food in a fallen hob's hands is not on any shelf
        handed = verb == "eat" and h.reach.get(target.split()[0]) and not (target == "raw root" and h.carried)
        return say("eat in hand" if handed else verb, target, o)
    lines += ["", "What you can do now:"] + [f"{i}. {name(*a)}" for i, a in enumerate(acts, 1)]
    if blocked:
        lines.append("Out of reach: " + "; ".join(f"{k}: {v}" for k, v in blocked.items()) + ".")
    lines += ["", 'Answer with JSON: {"thought": one or two sentences to yourself, "choice": the number of what you '
                  f'do, "words": what you say out loud to {o} if your choice is to say something, or what the thing is if '
                  'your choice is to make something of your own, otherwise "", '
                  '"goal": what you are working toward}.']
    return "\n".join(lines)


def reply_prompt(h, st, lines, busy):
    """What a hob is asked the moment the other speaks to it: answer, or say nothing."""
    o = h.other.name
    out = [st["who"], "", "How you feel: " + h.feelings(), h.room(), h.now(), "", "The count so far: " + h.count()]
    if h.made_so_far():
        out.append(h.made_so_far())
    if st["lessons"]:
        out += ["", "What you have learned from the days before:"] + [f"- {n}" for n in st["lessons"]]
    if st["last"]:
        out += ["", "What you last did: " + st["last"]]
    if busy:
        out.append(f"You are in the middle of this: {busy}.")
    out += ["", "Just now, out loud:"] + [f'- {"You" if who == h.name else who}: "{words}"' for who, words in lines]
    out += ["", f'{o} is waiting to hear what you say. Answer with JSON: {{"thought": one sentence to yourself, '
                f'"reply": what you say back to {o} out loud, or "" to say nothing}}. Saying nothing is allowed. '
                "Either way you go on with what you were doing."]
    return "\n".join(out)


def read_reply(text):
    try:
        d = json.loads(text)
    except ValueError:
        return None
    if not isinstance(d, dict) or not isinstance(d.get("thought"), str) or not isinstance(d.get("reply"), str):
        return None
    return d


def live(days=3, log=None, show=print, ask=ask, selves=FILLS, hobs=None, memory=None, max_calls=None,
         look_back_at_end=False):
    """Run a live pair.

    hobs and memory let a scene start them part way into a life, and let one stretch follow another with what
    they learned carried over (hob/scenes.py, hob/episodes.py). look_back_at_end has each hob look back when
    the stretch is over, as it would after a night.
    """
    hobs = hobs or pair()
    memory = memory or {}
    room = hobs[0].r
    if not hasattr(room, "talk"):
        room.talk, room.answered = [], 0                     # every line spoken, and how many got an answer
    state = {}
    for h in hobs:
        o = h.other.name
        mem = memory.get(h.name, {})
        h.stance = mem.get("stance", "")
        h.self = self_of(h.name, o, selves or {}, h.stance)
        state[h.name] = dict(stance=h.stance, who=WHO.format(me=h.name, other=o) + (" " + h.self if h.self else ""), facts=[f.format(other=o) for f in SHARED_FACTS],
                             goal="", last="", junk=0, recent=deque(maxlen=RECENT), since=deque(maxlen=LOOK_BACK),
                             lessons=[], why={}, mark=_mark(h), calls=0, seconds=0.0, unusable=0, wrong=0,
                             thoughts=0, pending=None)
        state[h.name]["last"] = mem.get("last", "")
        state[h.name]["lessons"] = list(mem.get("lessons", []))
        state[h.name]["why"] = dict(mem.get("why", {}))
        state[h.name]["goal"] = mem.get("goal", "")
        state[h.name]["recent"].extend(mem.get("recent", []))
        state[h.name]["since"].extend(mem.get("recent", []))
    fault = []
    if log:
        for h in hobs:
            log.event(h, "begin")

    def out(h, text):
        if show:
            show(f"{h.clock():>14}  {h.name:<6}  {text}")

    def call(h, st, p, schema):
        try:
            secs, got = ask(p, schema)
            text = (got.get("message") or {}).get("content", "")
        except Exception as e:                               # the call itself failed: unusable like junk
            secs, got, text = 0.0, {}, f"call failed: {e}"
        st["calls"] += 1
        st["seconds"] += secs
        return secs, got, text

    def choose(h):
        st = state[h.name]
        acts, blocked = h.possible()
        if not acts or fault:                                # collapsed with nothing in reach, or the run has failed
            if not acts and h.stage < 3 and not fault:
                fault.append(f"{h.name}: no possible action")
            st["pending"] = None
            return h.idling(30)
        if sum(s["calls"] for s in state.values()) > (max_calls or CALLS_A_DAY * days):
            fault.append(f"more than {max_calls or CALLS_A_DAY * days:.0f} model calls")
            st["pending"] = None
            return h.idling(30)
        seen, h.seen = list(h.seen), []
        for line in seen:
            st["since"].append(f"{h.clock()[-5:]} (you saw or heard) {line}")
        p, d = prompt(h, acts, blocked, st, seen), None
        for attempt in (1, 2):                               # an answer that is not JSON is asked again, once
            secs, got, text = call(h, st, p, SCHEMA)
            d = read(text)
            row = dict(t=h.t, day=h.day, attempt=attempt, seconds=round(secs, 3), hob=h.name,
                       tokens_in=got.get("prompt_eval_count"), tokens_out=got.get("eval_count"), prompt=p, answer=text)
            if d:
                st["junk"] = 0
                break
            st["junk"] += 1
            st["unusable"] += 1
            if log:
                log.thought(**row)
            out(h, f"unusable answer ({st['junk']} in a row): {text[:120]!r}")
            if st["junk"] >= JUNK_LIMIT:
                fault.append(f"{h.name}: {JUNK_LIMIT} unusable answers in a row")
                st["pending"] = None
                return h.idling(30)
        st["thoughts"] += 1
        h.events.clear()
        words = ""
        if not d:
            verb, target, steps = "", "", h.fumbling("Your thoughts would not come together and the moment passed.")
        elif 1 <= d["choice"] <= len(acts):
            verb, target = acts[d["choice"] - 1]
            words = " ".join(str(d.get("words", "")).split()) if verb in ("say", "make") else ""
            steps = h.acting(verb, target, words)
            st["goal"] = d["goal"].strip() or st["goal"]
            if verb == "say" and words:
                room.talk.append((h.t, h.name, words))
                if h.waiting_words():                        # said while the other's words were still waiting
                    room.answered += 1
        else:                                                # a wrong pick fails honestly; it is not a fault
            verb, target = "", ""
            st["wrong"] += 1
            steps = h.fumbling(f"There is no choice {d['choice']}. Nothing came of it.")
            st["goal"] = d["goal"].strip() or st["goal"]
        st["pending"] = dict(row=row, d=d, verb=verb, target=target, words=words, t=h.t, seen=seen)
        if log:                                              # the lab page shows a thought the moment it is had
            log.event(h, "start", verb, target, text=json.dumps(
                {"thought": d["thought"] if d else "", "goal": st["goal"], "words": words,
                 "what": say(verb, target, h.other.name) if verb else "nothing"}))
        if d:
            for line in squeeze(seen):
                out(h, f"   (saw) {line}")
            out(h, d["thought"])
            out(h, f"-> {say(verb, target, h.other.name) if verb else '(no such choice)'}"
                   + (f': "{words}"' if words else "") + f"   [goal: {d['goal']}]")
        return steps

    def converse(first, opening):
        """The other hears at once and may answer at once, and so on, for a few lines. It costs no more time."""
        lines, speaker, hearer = [(first.name, opening)], first, first.other
        while len(lines) < EXCHANGE and not hearer.dead and not hearer.asleep and not fault:
            st = state[hearer.name]
            if sum(s["calls"] for s in state.values()) > (max_calls or CALLS_A_DAY * days):
                break
            pend = st["pending"]
            busy = say(pend["verb"], pend["target"], speaker.name) if pend and pend["verb"] else ""
            p = reply_prompt(hearer, st, lines, busy)
            secs, got, text = call(hearer, st, p, REPLY)
            d = read_reply(text)
            words = " ".join(d["reply"].split()) if d else ""
            if log:
                log.thought(t=hearer.t, day=hearer.day, attempt=1, seconds=round(secs, 3), hob=hearer.name,
                            tokens_in=got.get("prompt_eval_count"), tokens_out=got.get("eval_count"), prompt=p,
                            answer=text, thought=d["thought"] if d else "", verb="reply", words=words)
            if not words:
                hearer.asked = None                          # it chose to say nothing; it is not asked twice
                out(hearer, (d["thought"] if d else "") + "   -> says nothing back")
                st["since"].append(f'{hearer.clock()[-5:]} {speaker.name} said to you: "{lines[-1][1]}" '
                                   "You said nothing back.")
                break
            if log:
                log.event(hearer, "start", "say", f"something to {speaker.name}", text=json.dumps(
                    {"thought": d["thought"], "goal": st["goal"], "words": words, "what": f"answer {speaker.name}"}))
            again = echo(room.talk, hearer.name, words, hearer.t)
            text = hearer.speak(words)
            room.talk.append((hearer.t, hearer.name, words))
            room.answered += 1
            st["since"].append(f"{hearer.clock()[-5:]} answer {speaker.name}: {text}")
            st["recent"].append(f"{hearer.clock()[-5:]} answer {speaker.name}: {text}")
            if log:
                log.event(hearer, "act", "say", f"something to {speaker.name}", True, 0, text)
            out(hearer, d["thought"])
            out(hearer, f'-> answers {speaker.name}: "{words}"')
            lines.append((hearer.name, words))
            if again:                                        # it is only saying what it said before: the talk ends there
                speaker.asked = None
                break
            speaker, hearer = hearer, speaker

    def after(h, r):
        st, pend = state[h.name], state[h.name]["pending"]
        if pend is None:                                     # time that passed with nothing chosen
            return
        st["pending"] = None
        verb, target, d, t = pend["verb"], pend["target"], pend["d"], pend["t"]
        o = h.other.name
        did = f"You chose to {say(verb, target, o)}. " if verb else ""
        st["last"] = (did + r.text + (" " + " ".join(h.events) if h.events else "")).strip()
        what = say(verb, target, o) if verb else "nothing"
        when = h.clock(t)[-5:]
        st["recent"].append(f"{when} {what}: {r.text.split('. ')[0].rstrip('.')}.")
        nothing = not r.ok or h._wasted
        st["since"].append(f"{when} {what}: {r.text}" + (" [This came to nothing.]" if nothing else ""))
        if log:
            if d:
                log.thought(**pend["row"], thought=d["thought"], choice=d["choice"], goal=d["goal"], verb=verb,
                            target=target, ok=int(r.ok), result=st["last"], words=pend["words"])
            log.event(h, "act" if verb else "lost", verb, target, r.ok, r.minutes, st["last"])
        out(h, f"   {r.text}" + ("" if r.ok else "  FAILED"))
        if verb == "say" and r.ok and pend["words"] and not h._wasted:
            if echo(room.talk[:-1], h.name, pend["words"], h.t):
                st["last"] += f" You had said as much already. {h.other.name} did not answer it again."
                h.other.asked = None
                out(h, f"   (said before: {h.other.name} is not asked to answer)")
            else:
                converse(h, pend["words"])

        if verb == "sleep" and r.ok and r.minutes >= SLEPT and len(st["since"]) >= 10 and not h.dead:
            reflect(h)

    def reflect(h):
        """Look back: which lessons held, what was learned, and what the other hob now is to this one."""
        st, o = state[h.name], h.other.name
        was = st["stance"] or (selves or {}).get(h.name, {}).get("stance", "")
        p = look_back(h, st["since"], st["lessons"], sums(h, st["mark"]) + " " + h.count(), st["who"], st["facts"])
        p += (f'\nAlso give "stance": a few words that finish this sentence, from what {o} has actually done and not '
              f'from what you expected of it: "To you, {o} is ...".'
              + (f' Until now it was: "{was}". Keep it if it still holds.' if was else ""))
        secs, got, text = call(h, st, p, LOOKING_BACK_PAIR)
        res = read_lessons(text, len(st["lessons"]))
        dropped, added = keep(st["lessons"], st["why"], *res) if res else ([], [])
        stance = ""
        if res is not None:
            st["since"].clear()
            st["mark"] = _mark(h)
            try:
                stance = " ".join(str(json.loads(text).get("stance", "")).split())[:STANCE_MAX].strip(" .\"")
            except ValueError:
                stance = ""
        changed = bool(stance) and stance.lower() != was.lower()
        if changed:
            st["stance"] = h.stance = stance
            h.self = self_of(h.name, o, selves or {}, stance)
            st["who"] = WHO.format(me=h.name, other=o) + (" " + h.self if h.self else "")
        if log:
            log.thought(t=h.t, day=h.day, attempt=1, seconds=round(secs, 3), hob=h.name,
                        tokens_in=got.get("prompt_eval_count"), tokens_out=got.get("eval_count"), prompt=p,
                        answer=text, verb="look back", result=" | ".join(st["lessons"]))
            log.event(h, "lessons", text=json.dumps({"kept": st["lessons"], "new": added, "dropped": dropped,
                                                     "stance": stance if changed else "", "other": o}))
        out(h, "looked back" + ("" if added or dropped or changed else " and changed nothing"))
        for n in dropped:
            out(h, f"   dropped: {n}")
        for n in added:
            out(h, f"   new: {n}  (because: {st['why'][n]})")
        if changed:
            out(h, f"   now, to {h.name}, {o} is: {stance}   (was: {was or 'nothing in particular'})")

    run(hobs, choose, days, after)
    for h in hobs:
        st = state[h.name]
        if look_back_at_end and not h.dead and not fault and len(st["since"]) >= 3:
            reflect(h)
        h.lessons, h.why = st["lessons"], st["why"]
        h.memory = dict(lessons=list(st["lessons"]), why=dict(st["why"]), stance=st["stance"], last=st["last"],
                        goal=st["goal"], recent=list(st["recent"]))
        h.model = {k: st[k] for k in ("calls", "unusable", "wrong")} | {"seconds": round(st["seconds"], 1)}
    room.fault = fault[0] if fault else None
    return hobs


# ── reporting ────────────────────────────────────────────────────────
def share(h, kind):
    awake = h.minutes["busy"] + h.minutes["idle"] + h.minutes["lost"]
    return round(100 * h.spent[kind] / max(1, awake))


def row(n, hobs):
    a, b = hobs
    room = a.r

    def both(f):
        return f"{f(a)} / {f(b)}"
    calls = a.model["calls"] + b.model["calls"]
    return {"run": n,
            "end": room.fault or both(lambda h: f"died ({h.dead}, day {h.elapsed_days:.1f})" if h.dead else "alive"),
            "spoke": both(lambda h: h.tally["said"]), "answered": room.answered,
            "gave": both(lambda h: h.tally["gave"]), "took": both(lambda h: h.tally["took"]),
            "split a root": both(lambda h: h.tally["shared"]), "lent a hand": both(lambda h: h.tally["helped"]), "made for itself": both(lambda h: h.tally["made"]),
            "dug": both(lambda h: h.tally["dug"]), "chopped": both(lambda h: h.tally["chopped"]),
            "lit": both(lambda h: h.tally["lit"]), "watered": both(lambda h: h.tally["watered"]),
            "meals": both(lambda h: h.meals["cooked"] + h.meals["raw"]),
            "made": both(lambda h: ", ".join(h.made) or "nothing"),
            "worst weakness": both(lambda h: round(h.worst["weak"])),
            "waiting %": both(lambda h: share(h, "waiting")), "talking %": both(lambda h: share(h, "talking")),
            "model calls": calls,
            "sec per call": round((a.model["seconds"] + b.model["seconds"]) / max(1, calls), 2),
            "unusable": a.model["unusable"] + b.model["unusable"]}


def table(rows):
    keys = list(rows[0])
    return "\n".join(["| " + " | ".join(keys) + " |", "| " + " | ".join("---" for _ in keys) + " |"]
                     + ["| " + " | ".join(str(r[k]) for k in keys) + " |" for r in rows])


def bar(runs):
    n = len(runs)
    alive = sum(1 for hobs in runs if not any(h.dead for h in hobs) and not hobs[0].r.fault)
    answered = sum(1 for hobs in runs if hobs[0].r.answered)
    shared = sum(1 for hobs in runs if any(h.tally["gave"] or h.tally["took"] for h in hobs))
    return "\n".join([f"- both alive at the end: {alive} of {n} (the bar is 4 of 5)",
                      f"- one spoke and the other answered: {answered} of {n} (the bar is 4 of 5)",
                      f"- food was given or taken: {shared} of {n} (the bar is 3 of 5)"])


def report(hobs):
    room = hobs[0].r
    lines = []
    for h in hobs:
        lines += [summary(h, h.name), f"who it is: {h.self or 'nobody in particular'}",
                  f"what {h.other.name} is to it now: {getattr(h, 'stance', '') or 'as it was'}", f"the count: {h.tally}",
                  "lessons:"]
        lines += [f"- {x} (because: {h.why.get(x, '?')})" for x in h.lessons] or ["- none"]
        lines.append("")
    lines.append("made for their own sake:" + ("" if room.works else " nothing"))
    lines += [f"  {who}: {name}" for who, name in room.works]
    lines.append(f"words spoken: {len(room.talk)}, answered: {room.answered}")
    lines += [f"  {hobs[0].clock(t)}  {who}: {words}" for t, who, words in room.talk]
    return "\n".join(lines)


def meta(log, hobs):
    for h in hobs:
        log.meta(**{f"{h.name}.{k}": v for k, v in dict(
            dead=h.dead, elapsed=h.elapsed_days, minutes=h.minutes, spent=h.spent, counts=h.counts, known=h.known,
            lessons=h.lessons, model=h.model, made_at=h.made_at, worst=h.worst, tally=h.tally).items()})
    log.meta(talk=hobs[0].r.talk, answered=hobs[0].r.answered, fault=hobs[0].r.fault)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=3)
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--plain", action="store_true", help="run the hobs with no selves, as before 2 December")
    ap.add_argument("--selves", help="a JSON file of fills to use in place of hob/selves.py, to try other words")
    ap.add_argument("--out", default=f"runs/pair-{time.strftime('%Y%m%d-%H%M')}")
    a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    runs, rows = [], []
    for n in range(1, a.runs + 1):
        log = Log(f"{a.out}/run-{n}.sqlite")
        log.meta(hobs=["Wick", "Tallow"], model=a.model, days=a.days, run=n)
        with open(f"{a.out}/run-{n}.txt", "w") as script:
            def show(line):
                script.write(line + "\n")
                script.flush()
                if a.runs == 1:
                    print(line, flush=True)
            print(f"run {n} of {a.runs} ...", flush=True)
            fills = json.loads(Path(a.selves).read_text()) if a.selves else FILLS
            hobs = live(a.days, log, show, ask=lambda p, schema=SCHEMA: ask(p, schema, a.model),
                        selves=None if a.plain else fills)
            log.meta(selves={h.name: h.self for h in hobs})
            script.write("\n" + report(hobs) + "\n")
        meta(log, hobs)
        log.close()
        runs.append(hobs)
        rows.append(row(n, hobs))
        print(report(hobs) if a.runs == 1 else f"  {rows[-1]['end']}; spoke {rows[-1]['spoke']}, "
              f"gave {rows[-1]['gave']}, took {rows[-1]['took']}", flush=True)
    text = (f"# Two hobs: {a.runs} run{'s' if a.runs > 1 else ''} of {a.days} world days on `{a.model}`\n\n"
            "Where a cell has two values they are Wick / Tallow.\n\n"
            f"{bar(runs)}\n\n{table(rows)}\n")
    with open(f"{a.out}/BATCH.md", "w") as f:
        f.write(text)
    print("\n" + text + f"\nwritten to {a.out}/ (BATCH.md, and a transcript and a log for each run)")


if __name__ == "__main__":
    main()
