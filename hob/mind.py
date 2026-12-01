"""M2: the mind. One model call is one thought, and one thought picks one action. See docs/SPEC-0.md, section 5.

The hob is told how it feels, what is in the room, what it just did and what came of it, its own goal, and the
actions open to it as a numbered list. It answers with a thought, the number of one action, and a goal.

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
NOTES = 10                         # notes the hob keeps. An eleventh pushes out the oldest
NOTE_MAX = 140                     # characters in one note
JUNK_LIMIT = 3                     # unusable answers in a row before the death is the engine's, not the hob's

WHO = ("You are Wick, a hob: a small household creature living alone in one room. Nobody feeds you. "
       "If you do nothing you will weaken and die. You decide what to do next, one action at a time.")

# what any hob would know about its own room without having to find it out
FACTS = ("Two fresh logs are left on the woodpile every morning. No more than that ever comes.",
         "Roots ripen in the bed only while its soil is damp. One watering keeps it damp for a day.",
         "A cooked root fills you far more than a raw one.",
         "Nights are cold. A lit stove keeps the cold off, and you mend only in warm sleep.",
         "Time passes whatever you do. Waiting saves nothing: you get hungrier and more tired either way.",
         "You have two hands. A tool takes one and a loose root takes one. A tool in your hand still works "
         "while the other hand is full.",
         "Things can be shaped or joined at the bench. Not every try works, and a try that fails costs only time.")

SCHEMA = {
    "type": "object",
    "properties": {"thought": {"type": "string"}, "choice": {"type": "integer"}, "goal": {"type": "string"},
                   "note": {"type": "string"}},
    "required": ["thought", "choice", "goal"],
}


def ask(prompt, model=MODEL, host=HOST, timeout=120):
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "format": SCHEMA,
                       "stream": False, "think": False, "options": {"temperature": 0.8, "num_predict": 300}}).encode()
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
        return f"put down the {target}"
    if verb == "wait":
        return "wait half an hour"
    if verb == "join":
        return "join the " + target.replace(" and ", " and the ")
    if target.endswith("root") or target == "log":
        return f"{verb} a {target}"
    return f"{verb} the {target}"


def prompt(w, acts, blocked, last, goal, recent=(), notes=()):
    lines = [WHO, "", "What every hob knows:"] + [f"- {f}" for f in FACTS]
    lines += ["", "How you feel: " + w.feelings(), w.room()]
    if w.known:
        lines += ["", "What you have found out:"] + [f"- {k}: {v}" for k, v in w.known.items()]
    if notes:
        lines += ["", "Your notes, oldest first:"] + [f"- {n}" for n in notes]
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
                  'do, "goal": what you are working toward, "note": one short line to keep, or "" for none}. '
                  f"Write a note only for something you want to still know tomorrow. You keep your last {NOTES}."]
    return "\n".join(lines)


def keep(notes, note):
    """Add a note to the notebook. Blank ones and repeats are dropped, and the oldest falls out when it is full."""
    note = " ".join(str(note).split())[:NOTE_MAX]
    if not note or note.lower() in (n.lower() for n in notes):
        return False
    notes.append(note)
    del notes[:-NOTES]
    return True


def read(text):
    """The answer as a dict, or None if it is not the shape asked for."""
    try:
        d = json.loads(text)
    except (ValueError, TypeError):
        return None
    ok = (isinstance(d, dict) and isinstance(d.get("thought"), str) and isinstance(d.get("goal"), str)
          and isinstance(d.get("choice"), int) and not isinstance(d.get("choice"), bool)
          and isinstance(d.get("note", ""), str))
    return d if ok else None


def live(days=1, log=None, show=print, ask=ask):
    w = World()
    end = START + days * DAY
    goal, last, junk = "", "", 0
    recent, notes = deque(maxlen=RECENT), []
    while not w.dead and w.t < end:
        acts, blocked = w.possible()
        if not acts:
            if w.stage == 3:                                 # collapsed with no food in reach: dying, not a fault
                w.idle(30)
                continue
            w.dead = "fault: no possible action"
            break
        p, t, d = prompt(w, acts, blocked, last, goal, recent, notes), w.t, None
        for attempt in (1, 2):                               # an answer that is not JSON is asked again, once
            try:
                secs, out = ask(p)
                text = (out.get("message") or {}).get("content", "")
            except Exception as e:                           # the call itself failed: unusable like junk
                secs, out, text = 0.0, {}, f"call failed: {e}"
            d = read(text)
            row = dict(t=t, day=w.day, attempt=attempt, seconds=round(secs, 3), tokens_in=out.get("prompt_eval_count"),
                       tokens_out=out.get("eval_count"), prompt=p, answer=text)
            if d:
                junk = 0
                break
            junk += 1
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
        noted = keep(notes, d.get("note", "")) if d else False
        if not d:
            verb, target = "", ""
            r = w.fumble("Your thoughts would not come together and the moment passed.")
        elif 1 <= d["choice"] <= len(acts):
            verb, target = acts[d["choice"] - 1]
            r = w.act(verb, target, d["thought"] if verb == "say" else "")
            goal = d["goal"].strip() or goal
        else:                                                # a wrong pick fails honestly; it is not a fault
            verb, target = "", ""
            r = w.fumble(f"There is no choice {d['choice']}. Nothing came of it.")
            goal = d["goal"].strip() or goal
        did = f"You chose to {phrase(verb, target)}. " if verb else ""
        last = (did + r.text + (" " + " ".join(w.events) if w.events else "")).strip()
        what = phrase(verb, target) if verb else "nothing"
        recent.append(f"{_clock(t)[-5:]} {what}: {r.text.split('. ')[0].rstrip('.')}.")

        if log:
            if d:
                log.thought(**row, thought=d["thought"], choice=d["choice"], goal=d["goal"], verb=verb, target=target,
                            ok=int(r.ok), result=last, note=notes[-1] if noted else "")
            log.event(w, "act" if verb else "lost", verb, target, r.ok, r.minutes, last)
        if show:
            if d:
                show(f"{_clock(t):>14}  {d['thought']}")
                show(f"{'':>14}  -> {d['choice']}. {phrase(verb, target) if verb else '(no such choice)'}"
                     f"{'' if r.ok else '  FAILED'}   [goal: {d['goal']}]")
                if noted:
                    show(f"{'':>14}  note: {notes[-1]}")
            show(f"{'':>14}  {last}")
    w.notes = notes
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
    w = live(a.days, log, ask=lambda p: ask(p, a.model))
    log.meta(dead=w.dead, elapsed=w.elapsed_days, minutes=w.minutes, spent=w.spent, counts=w.counts,
             known=w.known, notes=w.notes)
    log.close()
    print("\n" + summary(w, "wick"))
    print(f"log: {a.log}")


if __name__ == "__main__":
    main()
