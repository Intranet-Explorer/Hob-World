"""M2: the mind. One model call is one thought, and one thought picks one action. See docs/SPEC-0.md, section 5.

The hob is told how it feels, what is in the room, what it just did and what came of it, its own goal, and the
actions open to it as a numbered list. It answers with a thought, the number of one action, and a goal. When it
wakes from a night's sleep it is asked once what the day before taught it, and those lessons stay in the prompt.

    python3 -m hob.mind                              # one live hob, one world day, every thought printed
    python3 -m hob.mind --days 3 --log runs/wick.sqlite
"""
import argparse
import json
import time
import urllib.request
from collections import deque

from .log import Log
from .run import summary
from .world import DAY, START, World

MODEL = "qwen3.8:27b-mlx"
HOST = "http://localhost:11434"
RECENT = 8                         # actions remembered in the prompt, one short line each
LESSONS = 6                        # lessons the hob keeps. Each time it wakes it writes the list again
LESSON_MAX = 160                   # characters in one lesson
LOOK_BACK = 60                     # actions it is shown when it looks back
SLEPT = 120                        # minutes of sleep that count as a night, for looking back
JUNK_LIMIT = 3                     # unusable answers in a row before the death is the engine's, not the hob's

WHO = ("You are Wick, a hob: a small household creature living alone in one room. Nobody feeds you. "
       "If you do nothing you will weaken and die. You decide what to do next, one action at a time.")

# what any hob would know about its own room without having to find it out
FACTS = ("Two fresh logs are left on the woodpile every morning. No more than that ever comes.",
         "Roots ripen in the bed only while its soil is damp. One watering keeps it damp for a day.",
         "A cooked root fills you far more than a raw one.",
         "By day the room is warm without a fire. Nights are cold: a lit stove keeps the cold off, and you mend "
         "only in warm sleep. Wood burned by day is wood you do not have at night.",
         "Time passes whatever you do. Waiting saves nothing: you get hungrier and more tired either way.",
         "Everything has its place. The axe hangs by the woodpile and the watering can stands at the pump; you use "
         "them there and they go straight back. Roots you are not carrying keep on the shelf by the stove.",
         "You have two hands. Using a tool needs one of them free. A piece of scrap takes a hand, and so does a "
         "root carried loose.",
         "Things can be shaped or joined at the bench. Not every try works, and a try that fails costs only time.")

SCHEMA = {
    "type": "object",
    "properties": {"thought": {"type": "string"}, "choice": {"type": "integer"}, "goal": {"type": "string"}},
    "required": ["thought", "choice", "goal"],
}


LOOKING_BACK = {
    "type": "object",
    "properties": {"lessons": {"type": "array", "items": {"type": "string"}, "maxItems": LESSONS}},
    "required": ["lessons"],
}


def ask(prompt, schema=SCHEMA, model=MODEL, host=HOST, timeout=120):
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "format": schema,
                       "stream": False, "think": False, "options": {"temperature": 0.8, "num_predict": 500}}).encode()
    req = urllib.request.Request(host + "/api/chat", data=body, headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        out = json.load(r)
    return time.perf_counter() - t0, out


def phrase(verb, target):
    """How an action reads in the list."""
    if verb == "look":
        return f"look at the {target}"
    if verb == "sleep":
        return "sleep in the bed"
    if verb == "say":
        return "say something to the visitor"
    if verb == "put":
        return ("put your raw roots on the shelf" if target == "raw roots"
                else f"put the {target} back in the scrap corner")
    if verb == "water":
        return "water the root bed"
    if verb == "eat":
        return f"eat a {target}" + (" from the shelf" if target == "cooked root" else "")
    if verb == "light":
        return ("light a small fire in the stove (three pieces, six hours)" if target == "small fire"
                else "light a full fire in the stove (six pieces, twelve hours)")
    if verb == "wait":
        return "wait half an hour"
    if verb == "join":
        return "join the " + target.replace(" and ", " and the ")
    if target.endswith("root") or target == "log":
        return f"{verb} a {target}"
    return f"{verb} the {target}"


def prompt(w, acts, blocked, last, goal, recent=(), lessons=()):
    lines = [WHO, "", "What every hob knows:"] + [f"- {f}" for f in FACTS]
    lines += ["", "How you feel: " + w.feelings(), w.room()]
    if w.known:
        lines += ["", "What you have found out:"] + [f"- {k}: {v}" for k, v in w.known.items()]
    if lessons:
        lines += ["", "What you have learned from the days before:"] + [f"- {n}" for n in lessons]
    if recent:
        lines += ["", "Your last actions, oldest first:"] + [f"- {line}" for line in recent]
    if last:
        lines += ["", "What you just did: " + last]
    if goal:
        lines.append("Your goal: " + goal)
    lines += ["", "What you can do now:"] + [f"{i}. {phrase(*a)}" for i, a in enumerate(acts, 1)]
    if blocked:
        lines.append("Out of reach: " + "; ".join(f"{k}: {v}" for k, v in blocked.items()) + ".")
    lines += ["", 'Answer with JSON: {"thought": one or two sentences to yourself, "choice": the number of what you '
                  'do, "goal": what you are working toward}.']
    return "\n".join(lines)


def look_back(w, since, lessons):
    """What the hob is asked when it wakes: what did the time since it last slept teach it?"""
    lines = [WHO, "", "You have just woken. Before you get up, you think back over what you did since you last slept, "
                      "oldest first:"]
    lines += [f"- {line}" for line in since]
    lines += ["", "How you feel now: " + w.feelings()]
    if lessons:
        lines += ["", "What you had already learned:"] + [f"- {n}" for n in lessons]
    lines += ["", f'Answer with JSON: {{"lessons": the short lines you will keep from now on, {LESSONS} at most}}. '
                  "A lesson is something you would do differently, or do again, that will still be true tomorrow. "
                  "Keep the old ones that still hold, put two that say the same thing into one, drop any that "
                  "turned out wrong, and add what this stretch taught you. Do not list what you have or what "
                  "time it is; that changes."]
    return "\n".join(lines)


def read_lessons(text):
    """The lessons in an answer, cleaned, or None if it is not the shape asked for."""
    try:
        got = json.loads(text)["lessons"]
    except (ValueError, TypeError, KeyError):
        return None
    if not isinstance(got, list) or not all(isinstance(x, str) for x in got):
        return None
    return [" ".join(x.split())[:LESSON_MAX] for x in got if x.strip()]


def keep(lessons, new):
    """The hob's own rewrite of its lessons replaces the old list. Returns the lines that are new in it.

    Exact repeats are dropped and only the first six count. An empty rewrite changes nothing: forgetting
    everything is never what a blank answer means.
    """
    fresh = []
    for n in new:
        if n.lower() not in (x.lower() for x in fresh):
            fresh.append(n)
    fresh = fresh[:LESSONS]
    if not fresh:
        return []
    added = [n for n in fresh if n.lower() not in (x.lower() for x in lessons)]
    lessons[:] = fresh
    return added


def read(text):
    """The answer as a dict, or None if it is not the shape asked for."""
    try:
        d = json.loads(text)
    except (ValueError, TypeError):
        return None
    ok = (isinstance(d, dict) and isinstance(d.get("thought"), str) and isinstance(d.get("goal"), str)
          and isinstance(d.get("choice"), int) and not isinstance(d.get("choice"), bool))
    return d if ok else None


def live(days=1, log=None, show=print, ask=ask):
    w = World()
    end = START + days * DAY
    goal, last, junk = "", "", 0
    recent, since, lessons = deque(maxlen=RECENT), deque(maxlen=LOOK_BACK), []
    calls, seconds, junked, wrong = 0, 0.0, 0, 0
    while not w.dead and w.t < end:
        acts, blocked = w.possible()
        if not acts:
            if w.stage == 3:                                 # collapsed with no food in reach: dying, not a fault
                w.idle(30)
                continue
            w.dead = "fault: no possible action"
            break
        p, t, d = prompt(w, acts, blocked, last, goal, recent, lessons), w.t, None
        for attempt in (1, 2):                               # an answer that is not JSON is asked again, once
            try:
                secs, out = ask(p)
                text = (out.get("message") or {}).get("content", "")
            except Exception as e:                           # the call itself failed: unusable like junk
                secs, out, text = 0.0, {}, f"call failed: {e}"
            calls, seconds = calls + 1, seconds + secs
            d = read(text)
            row = dict(t=t, day=w.day, attempt=attempt, seconds=round(secs, 3), tokens_in=out.get("prompt_eval_count"),
                       tokens_out=out.get("eval_count"), prompt=p, answer=text)
            if d:
                junk = 0
                break
            junk += 1
            junked += 1
            if log:
                log.thought(**row)
            if show:
                show(f"{w.clock():>14}  unusable answer ({junk} in a row): {text[:120]!r}")
            if junk >= JUNK_LIMIT:
                w.dead = f"fault: {JUNK_LIMIT} unusable answers in a row"
                break
        if w.dead:
            break

        w.events.clear()
        if not d:
            verb, target = "", ""
            r = w.fumble("Your thoughts would not come together and the moment passed.")
        elif 1 <= d["choice"] <= len(acts):
            verb, target = acts[d["choice"] - 1]
            r = w.act(verb, target, d["thought"] if verb == "say" else "")
            goal = d["goal"].strip() or goal
        else:                                                # a wrong pick fails honestly; it is not a fault
            verb, target = "", ""
            wrong += 1
            r = w.fumble(f"There is no choice {d['choice']}. Nothing came of it.")
            goal = d["goal"].strip() or goal
        did = f"You chose to {phrase(verb, target)}. " if verb else ""
        last = (did + r.text + (" " + " ".join(w.events) if w.events else "")).strip()
        what = phrase(verb, target) if verb else "nothing"
        line = f"{_clock(t)[-5:]} {what}: {r.text.split('. ')[0].rstrip('.')}."
        recent.append(line)
        since.append(line)

        if log:
            if d:
                log.thought(**row, thought=d["thought"], choice=d["choice"], goal=d["goal"], verb=verb, target=target,
                            ok=int(r.ok), result=last)
            log.event(w, "act" if verb else "lost", verb, target, r.ok, r.minutes, last)
        if show:
            if d:
                show(f"{_clock(t):>14}  {d['thought']}")
                show(f"{'':>14}  -> {d['choice']}. {phrase(verb, target) if verb else '(no such choice)'}"
                     f"{'' if r.ok else '  FAILED'}   [goal: {d['goal']}]")
            show(f"{'':>14}  {last}")

        if verb == "sleep" and r.ok and r.minutes >= SLEPT and len(since) >= 10 and not w.dead:
            p = look_back(w, since, lessons)                 # one call on waking. It costs the hob no time
            try:
                secs, out = ask(p, LOOKING_BACK)
                text = (out.get("message") or {}).get("content", "")
            except Exception as e:
                secs, out, text = 0.0, {}, f"call failed: {e}"
            calls, seconds = calls + 1, seconds + secs
            new = read_lessons(text)
            added = keep(lessons, new) if new else []
            if new is not None:
                since.clear()                                # an answer that could not be read gets the day again
            if log:
                log.thought(t=w.t, day=w.day, attempt=1, seconds=round(secs, 3), tokens_in=out.get("prompt_eval_count"),
                            tokens_out=out.get("eval_count"), prompt=p, answer=text, verb="look back",
                            result=" | ".join(lessons))
            if show:
                show(f"{w.clock():>14}  looked back" + ("" if added else " and changed nothing"))
                for n in lessons if added else ():
                    show(f"{'':>14}  {'new ' if n in added else 'kept'}: {n}")
    w.lessons = lessons
    w.model = {"calls": calls, "seconds": round(seconds, 1), "unusable": junked, "wrong picks": wrong}
    return w


def _clock(t):
    return f"day {t // DAY + 1}, {(t % DAY) // 60:02d}:{t % 60:02d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=1)
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--log", default=f"runs/wick-{time.strftime('%Y%m%d-%H%M')}.sqlite")
    a = ap.parse_args()
    log = Log(a.log)
    log.meta(hob="wick", model=a.model, days=a.days)
    w = live(a.days, log, ask=lambda p, schema=SCHEMA: ask(p, schema, a.model))
    log.meta(dead=w.dead, elapsed=w.elapsed_days, minutes=w.minutes, spent=w.spent, counts=w.counts,
             known=w.known, lessons=w.lessons, model=w.model, made_at=w.made_at, worst=w.worst)
    log.close()
    print("\n" + summary(w, "wick"))
    print(f"log: {a.log}")


if __name__ == "__main__":
    main()
