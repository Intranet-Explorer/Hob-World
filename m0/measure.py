"""M0: how fast does the hob's brain think, and does it answer in the shape asked?

Sends thought-shaped prompts to a local model through Ollama and reports seconds per thought, how often the
answer is usable, and what it chose. Nothing here is the engine. It is the measurement SPEC-0 asks for before
any of the engine is written.

    python3 m0/measure.py                     # 200 thoughts against qwen3.8:27b
    python3 m0/measure.py --model pet-brain   # another Ollama model name
    python3 m0/measure.py --n 20              # a quick look
    python3 m0/measure.py --mock              # no model: checks the script itself

Needs only Python 3.9+ and Ollama running on this machine. Writes m0/results.jsonl (every call) and
m0/RESULTS.md (the summary).
"""
import argparse
import json
import random
import statistics
import time
import urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent

WHO = (
    "You are Wick, a hob: a small household creature living alone in one room. "
    "Nobody feeds you. If you do nothing you will weaken and die. "
    "You decide what to do next, one action at a time."
)

HUNGER = [
    (80, "You ate not long ago and feel fine."),
    (55, "You are getting hungry."),
    (30, "You are hungry and it is hard to ignore."),
    (10, "Your stomach has been empty for hours and your hands are slow."),
    (0, "You are starving. You feel weak and everything takes longer."),
]
REST = [
    (70, "You are rested."),
    (40, "You are tired."),
    (15, "You are exhausted and your eyes keep closing."),
]
WARMTH = [
    (70, "The room is warm enough."),
    (35, "It is cold and you are shivering."),
    (10, "You are freezing. Your fingers are numb."),
]


SAY = {"look": "look at", "sleep": "sleep in"}     # how a verb reads in the list; the answer still names the verb


def feel(scale, value):
    for floor, words in scale:
        if value >= floor:
            return words
    return scale[-1][1]


def situation(rng):
    """One moment in the lab: a body, a room, and the actions possible in it."""
    s = {
        "hunger": rng.choice([90, 60, 40, 20, 5, 0]),
        "rest": rng.choice([90, 50, 20]),
        "night": rng.random() < 0.35,
        "lit": rng.random() < 0.3,
        "firewood": rng.choice([0, 0, 1, 3, 6]),
        "logs": rng.choice([0, 2, 5]),
        "ripe": rng.choice([0, 1, 3, 6]),
        "watered": rng.random() < 0.5,
        "can_full": rng.random() < 0.4,
        "holding": rng.choice([[], [], ["the axe"], ["a raw root"], ["a raw root", "a raw root"], ["the watering can"],
                               ["a cooked root"], ["a stick"]]),
        "basket": rng.choice(["broken", "broken", "mended"]),
    }
    s["warmth"] = 80 if (s["lit"] or not s["night"]) else rng.choice([50, 25, 5])

    body = sorted(
        [(s["hunger"], feel(HUNGER, s["hunger"])), (s["rest"], feel(REST, s["rest"])),
         (s["warmth"], feel(WARMTH, s["warmth"]))])
    lines = [WHO, "", "How you feel: " + " ".join(w for _, w in body)]
    lines.append("It is night." if s["night"] else "It is day.")
    lines.append("You are holding: " + (", ".join(s["holding"]) if s["holding"] else "nothing") + ".")

    room = []
    room.append(f"The root bed has {s['ripe']} roots ready to dig" + ("." if s["watered"] else " and its soil is dry."))
    room.append("The stove is lit." if s["lit"] else "The stove is cold.")
    room.append(f"There are {s['logs']} logs on the woodpile and {s['firewood']} pieces of firewood by the stove.")
    room.append("The watering can is " + ("full." if s["can_full"] else "empty."))
    room.append(f"In the scrap corner: sticks, string, clay, stones and a {s['basket']} basket.")
    lines.append("The room: " + " ".join(room))

    acts, blocked = [], []
    has = lambda thing: thing in s["holding"]
    if s["ripe"] > 0:
        acts.append(("dig", "a root"))
    else:
        blocked.append("digging: no roots are ready")
    if has("the axe") and s["logs"] > 0:
        acts.append(("chop", "a log"))
    elif s["logs"] > 0:
        acts.append(("take", "the axe"))
        blocked.append("chopping: you are not holding the axe")
    else:
        blocked.append("chopping: the woodpile is empty")
    if not s["lit"]:
        if s["firewood"] > 0:
            acts.append(("light", "the stove"))
        else:
            blocked.append("lighting the stove: there is no firewood")
    if has("a raw root"):
        acts.append(("eat", "a raw root"))
        if s["lit"]:
            acts.append(("cook", "a raw root"))
        else:
            blocked.append("cooking: the stove is cold")
    if has("a cooked root"):
        acts.append(("eat", "a cooked root"))
    if not s["can_full"]:
        acts.append(("fill", "the watering can"))
    elif not s["watered"]:
        acts.append(("water", "the root bed"))
    if s["rest"] <= 50:
        acts.append(("sleep", "the bed"))
    else:
        blocked.append("sleeping: you are not tired")
    acts.append(("look", f"the {s['basket']} basket"))
    acts.append(("look", "the scrap corner"))
    if has("a stick"):
        acts.append(("shape", "the stick"))
        acts.append(("join", "the stick and the string"))
    else:
        acts.append(("take", "a stick"))
    acts.append(("take", "the clay"))
    rng.shuffle(acts)

    lines.append("")
    lines.append("What you can do now:")
    lines += [f"- {SAY.get(verb, verb)} {target}" for verb, target in acts]
    if blocked:
        lines.append("Out of reach: " + "; ".join(blocked) + ".")
    lines.append("")
    lines.append('Answer with JSON: {"thought": one or two sentences to yourself, "action": the verb, '
                 '"target": what you do it to, "goal": what you are working toward}. '
                 "Pick exactly one line from the list. The action is its first word.")
    return s, "\n".join(lines), acts


SCHEMA = {
    "type": "object",
    "properties": {
        "thought": {"type": "string"},
        "action": {"type": "string"},
        "target": {"type": "string"},
        "goal": {"type": "string"},
    },
    "required": ["thought", "action", "target", "goal"],
}


def ask(host, model, prompt, timeout):
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "format": SCHEMA,
        "stream": False,
        "think": False,
        "options": {"temperature": 0.8, "num_predict": 200},
    }).encode()
    req = urllib.request.Request(host.rstrip("/") + "/api/chat", data=body, headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        out = json.load(r)
    return time.perf_counter() - t0, out


def mock(rng, acts):
    verb, target = rng.choice(acts)
    text = json.dumps({"thought": "mock", "action": verb, "target": target, "goal": "mock"})
    return rng.uniform(1.5, 3.5), {"message": {"content": text}, "prompt_eval_count": 300, "eval_count": 60}


def judge(text, acts):
    """usable = valid JSON, and the action and target name one of the offered lines."""
    try:
        d = json.loads(text)
    except (ValueError, TypeError):
        return None, "not json"
    if not isinstance(d, dict) or not all(isinstance(d.get(k), str) for k in ("thought", "action", "target", "goal")):
        return d if isinstance(d, dict) else None, "wrong shape"
    verb, target = d["action"].strip().lower(), d["target"].strip().lower()
    for v, t in acts:
        core = t.lower().removeprefix("the ").removeprefix("a ")
        if verb == v and (core in target or target in t.lower()):
            return d, "ok"
    if any(verb == v for v, _ in acts):
        return d, "verb offered, target not"
    return d, "action not offered"


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(p / 100 * (len(xs) - 1))))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="qwen3.8:27b")
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--timeout", type=float, default=120)
    ap.add_argument("--mock", action="store_true")
    a = ap.parse_args()

    rng = random.Random(a.seed)
    rows, verdicts, chosen, secs, tin, tout = [], Counter(), Counter(), [], [], []
    failed = 0
    out_path = HERE / "results.jsonl"
    started = time.strftime("%Y-%m-%d %H:%M")
    with out_path.open("w") as f:
        for i in range(a.n):
            s, prompt, acts = situation(rng)
            try:
                dt, out = mock(rng, acts) if a.mock else ask(a.host, a.model, prompt, a.timeout)
            except Exception as e:                       # the call itself failed: count it and carry on
                failed += 1
                f.write(json.dumps({"i": i, "error": str(e)}) + "\n")
                print(f"{i + 1:>3}/{a.n}  call failed: {e}")
                if failed >= 5 and failed == i + 1:
                    raise SystemExit("The first five calls all failed. Is Ollama running, and is the model name right?")
                continue
            text = (out.get("message") or {}).get("content", "")
            d, verdict = judge(text, acts)
            verdicts[verdict] += 1
            if verdict == "ok":
                chosen[d["action"].strip().lower()] += 1
            secs.append(dt)
            tin.append(out.get("prompt_eval_count") or 0)
            tout.append(out.get("eval_count") or 0)
            f.write(json.dumps({"i": i, "seconds": round(dt, 3), "verdict": verdict, "state": s, "offered": acts,
                                "answer": d if d is not None else text, "tokens_in": tin[-1], "tokens_out": tout[-1]}) + "\n")
            if (i + 1) % 10 == 0 or i == 0:
                print(f"{i + 1:>3}/{a.n}  {dt:5.1f}s  {verdict}")

    if not secs:
        raise SystemExit("No call succeeded.")
    n = len(secs)
    ok = verdicts["ok"]
    med = statistics.median(secs)
    lines = [
        "# M0: the brain's speed",
        "",
        f"{started}. Model `{a.model}`" + (" (mock run, no model)" if a.mock else "") + f". {n} thoughts answered, {failed} calls failed.",
        "",
        "| | |",
        "| --- | --- |",
        f"| Seconds per thought, median | {med:.2f} |",
        f"| Seconds per thought, 90th percentile | {pct(secs, 90):.2f} |",
        f"| Slowest | {max(secs):.2f} |",
        f"| Thoughts per minute at the median | {60 / med:.1f} |",
        f"| Prompt tokens, median | {int(statistics.median(tin))} |",
        f"| Answer tokens, median | {int(statistics.median(tout))} |",
        f"| Usable answers | {ok} of {n} ({100 * ok / n:.0f}%) |",
        "",
        "## Answers that were not usable",
        "",
    ]
    bad = [(k, v) for k, v in verdicts.most_common() if k != "ok"]
    lines += [f"- {k}: {v}" for k, v in bad] or ["None."]
    lines += ["", "## What it chose", "", "| Action | Times |", "| --- | --- |"]
    lines += [f"| {k} | {v} |" for k, v in chosen.most_common()]
    lines += ["", "At about 50 thoughts a world day, a ten-day run at this speed takes about "
              f"{50 * 10 * med / 60:.0f} minutes of model time.", ""]
    (HERE / "RESULTS.md").write_text("\n".join(lines))
    print("\n" + "\n".join(lines[2:13]))
    print(f"\nWrote {out_path.name} and RESULTS.md in {HERE}")


if __name__ == "__main__":
    main()
