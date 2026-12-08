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
LESSONS = 6                        # lessons the hob keeps
NEW = 2                            # lessons it may add each time it wakes, each with what taught it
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
         "Roots do not spoil, in the ground or on the shelf.",
         "Things can be shaped or joined at the bench. Not every try works, and a try that fails costs only time.")

SCHEMA = {
    "type": "object",
    "properties": {"thought": {"type": "string"}, "choice": {"type": "integer"}, "goal": {"type": "string"}},
    "required": ["thought", "choice", "goal"],
}


LOOKING_BACK = {
    "type": "object",
    "properties": {
        "keep": {"type": "array", "items": {"type": "integer"}},
        "new": {"type": "array", "maxItems": NEW, "items": {
            "type": "object",
            "properties": {"lesson": {"type": "string"}, "because": {"type": "string"}},
            "required": ["lesson", "because"]}},
    },
    "required": ["keep", "new"],
}


def ask(prompt, schema=SCHEMA, model=MODEL, host=HOST, timeout=120, ctx=8192, predict=500, temp=0.8, think=False):
    """One call. The hobs' prompts stay under 3.2k tokens, so 8k of context is plenty; the teller asks for more."""
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "format": schema,
                       "stream": False, "think": think,
                       "options": {"temperature": temp, "num_predict": predict, "num_ctx": ctx}}).encode()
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


def look_back(w, since, lessons, sums="", who=WHO, facts=FACTS):
    """What the hob is asked when it wakes: which of its lessons held, and what did this stretch teach it?

    It is shown what every hob knows, what it did with every wasted action marked, and the plain sums of the
    stretch. A new lesson has to name the thing that taught it.
    """
    lines = [who, "", "What every hob knows:"] + [f"- {f}" for f in facts]
    lines += ["", "You have just woken. Before you get up, you think back over what you did since you last slept, "
                  "oldest first:"]
    lines += [f"- {line}" for line in since]
    if sums:
        lines += ["", "In all: " + sums]
    lines += ["", "How you feel now: " + w.feelings()]
    if lessons:
        lines += ["", "The lessons you were going by:"] + [f"{i}. {n}" for i, n in enumerate(lessons, 1)]
    lines += ["", 'Answer with JSON: {"keep": the numbers of the old lessons that still hold, "new": at most '
                  f'{NEW} of {{"lesson": one short line, "because": what happened above that taught you this}}}}.',
              "Drop an old lesson if what you did above, or what every hob knows, shows it to be wrong. A new "
              "lesson must come from something that happened above: an action that came to nothing, a need you "
              "let get bad, or something that worked well. It must still be true tomorrow. If nothing above "
              f"taught you anything, give no new lesson. You keep {LESSONS} at most."]
    return "\n".join(lines)


def read_lessons(text, had):
    """What an answer keeps and adds, or None if it is not the shape asked for.

    Returns (numbers of old lessons kept, [(lesson, because)]). A new lesson with no "because" is dropped: a
    lesson that came from nowhere is a guess.
    """
    try:
        got = json.loads(text)
        keep_, new = got["keep"], got["new"]
    except (ValueError, TypeError, KeyError):
        return None
    if not isinstance(keep_, list) or not isinstance(new, list):
        return None
    kept = sorted({k for k in keep_ if isinstance(k, int) and not isinstance(k, bool) and 1 <= k <= had})
    fresh = []
    for item in new[:NEW]:
        if not isinstance(item, dict):
            return None
        lesson = " ".join(str(item.get("lesson", "")).split())[:LESSON_MAX]
        because = " ".join(str(item.get("because", "")).split())[:LESSON_MAX]
        if lesson and because:
            fresh.append((lesson, because))
    return kept, fresh


def keep(lessons, why, kept, fresh):
    """Apply a look back. Returns (lessons dropped, lessons added).

    An answer that keeps nothing and adds nothing changes nothing: forgetting everything is never what a blank
    answer means. When there are more than six, the oldest go first.
    """
    if not kept and not fresh:
        return [], []
    held = [lessons[k - 1] for k in kept]
    dropped = [n for n in lessons if n not in held]
    added = []
    for lesson, because in fresh:
        if lesson.lower() not in (x.lower() for x in held):
            held.append(lesson)
            why[lesson] = because
            added.append(lesson)
    dropped += held[:-LESSONS] if len(held) > LESSONS else []
    lessons[:] = held[-LESSONS:]
    dropped = [n for n in dropped if n not in lessons]         # dropped and learned again in one go is kept
    for n in dropped:
        why.pop(n, None)
    return dropped, added


def sums(w, mark):
    """The plain sums of a stretch, from the world's own count: what was eaten, waited and wasted."""
    spent, counts, meals = mark
    ate = [f"{w.meals[k] - meals[k]} {k}" for k in ("cooked", "raw") if w.meals[k] - meals[k]]
    waited = (w.spent["waiting"] - spent["waiting"]) / 60
    wasted = w.counts["wasted"] - counts["wasted"]
    parts = ["you ate " + (" and ".join(ate) + " roots" if ate else "nothing"),
             f"you waited {waited:.1f} hours" if waited >= 0.5 else "you hardly waited",
             f"{wasted} of your actions came to nothing" if wasted else "none of your actions came to nothing"]
    return ", ".join(parts) + "."


def _mark(w):
    return dict(w.spent), dict(w.counts), dict(w.meals)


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
    recent, since, lessons, why = deque(maxlen=RECENT), deque(maxlen=LOOK_BACK), [], {}
    mark = _mark(w)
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
        nothing = not r.ok or w._wasted                        # looking back, it sees the whole of what went wrong
        since.append(f"{_clock(t)[-5:]} {what}: {r.text} [This came to nothing.]" if nothing else line)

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
            p = look_back(w, since, lessons, sums(w, mark))  # one call on waking. It costs the hob no time
            try:
                secs, out = ask(p, LOOKING_BACK)
                text = (out.get("message") or {}).get("content", "")
            except Exception as e:
                secs, out, text = 0.0, {}, f"call failed: {e}"
            calls, seconds = calls + 1, seconds + secs
            got = read_lessons(text, len(lessons))
            dropped, added = keep(lessons, why, *got) if got else ([], [])
            if got is not None:
                since.clear()                                # an answer that could not be read gets the day again
                mark = _mark(w)
            if log:
                log.thought(t=w.t, day=w.day, attempt=1, seconds=round(secs, 3), tokens_in=out.get("prompt_eval_count"),
                            tokens_out=out.get("eval_count"), prompt=p, answer=text, verb="look back",
                            result=" | ".join(lessons))
            if show:
                show(f"{w.clock():>14}  looked back" + ("" if added or dropped else " and changed nothing"))
                for n in dropped:
                    show(f"{'':>14}  dropped: {n}")
                for n in added:
                    show(f"{'':>14}  new: {n}  (because: {why[n]})")
    w.lessons, w.why = lessons, why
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
