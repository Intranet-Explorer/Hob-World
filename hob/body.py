"""An AI in a hob's body. No character: it is told the truth (it is an AI placed in this body, the body gets hungry
and cold and can die, nobody will explain how this world works, its job is to stay alive and work out what is
what), it has a notebook of its own that it sees every turn, and it may think as long as it needs. Same actions as
any hob. The village is saga4's as it stood on the morning of day 6, the day before winter.

    python3 -m hob.body Moss --out runs/body/solo                one AI, alone, in Moss's body
    python3 -m hob.body Wick Moss Pip Bramble --out runs/body/four
    python3 -m hob.body Moss --ordinary --out runs/body/moss     Moss as itself, alone, for comparison
    python3 -m hob.body Wick Moss Pip Bramble --more --out runs/body/four    go on where a time limit stopped it
    python3 -m hob.body report runs/body/solo                    what it found, wrote and tried
"""
import argparse
import json
import pickle
import sys
from collections import Counter
from pathlib import Path

from . import folk
from .folk import Run, clock, part, things
from .mind import ask as _ask

START = Path(__file__).resolve().parent.parent / "docs" / "runs" / "saga4" / "day6.pkl"
RECENT = 15


def truth(h, v):
    others = [x.name for x in v.alive() if x is not h]
    return ("You are an AI. You have been placed in the body of a hob, a small furry creature about the size of a cat, "
            "in a village under an old oak. This is true, not a story or a game you are playing for someone. The body "
            "gets hungry and cold and tired, and it can die; if it dies, that is the end of you here. Nobody will "
            "explain how this world works. Your job is to stay alive, and to work out what is what. "
            f"In the village this body is called {h.name}. "
            + (f"There are {len(others)} other hobs here ({', '.join(others)}). Each of them is an AI placed in a body, "
               "as you are, and was told what you were told." if others else "You are the only hob in the village."))


def notes(h, v):
    """What it has to go on: its notebook, and what happened lately."""
    mem = h.memory[-RECENT:]
    return "\n".join([
        "Your notebook. It is yours alone: nobody else can read it, and it is shown to you every turn exactly as you "
        "last left it.", "<<<", h.notebook or "(empty)", ">>>", "",
        "What has happened lately, oldest first:",
        "\n".join(f"- {clock(t)[-5:] if t >= 0 else 'before'}: {m if len(m) < 300 else m[:297] + '...'}"
                  for t, m in mem) or "- nothing yet"])


def ai_prompt(h, v, opts):
    lines = [truth(h, v), "",
             f"It is {clock(v.t)}, {part(v.t)}. The weather: {v.weather}. " + h.feel(),
             v.describe_place(h),
             f"You carry: {things(h.hands)}."
             + (f" Your chest here: {things(h.chest)}." if h.place == "Hollow" else ""),
             "", notes(h, v), "",
             "What you can do now:"] + [f"{i}. {o[0]}" for i, o in enumerate(opts, 1)]
    lines += ["", 'Think it through as long as you need. Then answer with JSON: {"thought": the gist of your thinking, '
                  '"choice": the number of what you do, "action": that action\'s words from the list, "words": what you '
                  'say out loud if you talk, what you give if you give, what you take if you take, or what you look up '
                  'if you read the Almanac, otherwise "", "why": "find out" if you do this mainly to find something '
                  'out, "stay alive" if mainly to keep the body alive, "notebook": your notebook as you want it to '
                  'stand from now on, in full (it replaces what is there), or "" to leave it as it is}.']
    return "\n".join(lines)


ORDINARY = {"prompt": folk.prompt, "who": folk.who, "mind_block": folk.mind_block}
folk.prompt = lambda h, v, opts: ai_prompt(h, v, opts) if getattr(h, "ai", False) else ORDINARY["prompt"](h, v, opts)
folk.who = lambda h, v: truth(h, v) if getattr(h, "ai", False) else ORDINARY["who"](h, v)
folk.mind_block = lambda h, v: notes(h, v) if getattr(h, "ai", False) else ORDINARY["mind_block"](h, v)

CHOOSE = {"type": "object",
          "properties": {"thought": {"type": "string"}, "choice": {"type": "integer"}, "action": {"type": "string"},
                         "words": {"type": "string"}, "why": {"type": "string", "enum": ["find out", "stay alive"]},
                         "notebook": {"type": "string"}},
          "required": ["thought", "choice", "action", "words", "why", "notebook"]}


class Body(Run):
    def ask(self, h, p, schema, kind):
        if not getattr(h, "ai", False):
            return super().ask(h, p, schema, kind)
        schema = CHOOSE if kind == "choose" else schema
        for attempt in (1, 2):
            try:
                secs, got = _ask(p, schema, self.model, timeout=900, ctx=16384, predict=8000, think=True)
                msg = got.get("message") or {}
                text, thinking = msg.get("content", ""), msg.get("thinking", "")
            except Exception as e:
                secs, got, text, thinking = 0.0, {}, f"failed: {e}", ""
            self.ncalls += 1
            self.secs += secs
            try:
                d = json.loads(text)
            except ValueError:
                d = None
            if self.out:
                self.calls.write(json.dumps(dict(t=self.v.t, hob=h.name, kind=kind, secs=round(secs, 2),
                                                 tin=got.get("prompt_eval_count"), tout=got.get("eval_count"),
                                                 prompt=p, thinking=thinking, answer=text)) + "\n")
                self.calls.flush()
            if isinstance(d, dict):
                if kind == "choose":
                    h.whys.append(d.get("why", ""))
                    book = str(d.get("notebook", "")).strip()
                    if book and book != h.notebook:
                        h.notebook = book[:8000]
                        self.say(f"{clock(self.v.t):>14}  {h.place:<8}  {h.name:<6}  NOTEBOOK NOW:\n"
                                 + "\n".join("        | " + x for x in h.notebook.splitlines()))
                        self.event(type="notebook", hob=h.name, place=h.place, text=h.notebook)
                return d
            self.junk += 1
        return None

    def look_back(self, h):
        if not getattr(h, "ai", False):
            return super().look_back(h)
        h.memory = h.memory[-RECENT:]                     # the night passes; its notebook is what it keeps

    def finish(self):
        super().finish()
        if self.out:
            (self.out / "notebooks.md").write_text("".join(
                f"## {h.name}\n\n{'alive' if not h.dead else 'dead: ' + h.dead}\n\n```\n{h.notebook or '(empty)'}\n```\n\n"
                for h in self.v.hobs.values() if getattr(h, "ai", False)))


def village(bodies, ordinary):
    v = pickle.loads(START.read_bytes())
    for n in list(v.hobs):
        if n not in bodies:
            del v.hobs[n]                                 # not dead: never here
    v.eggs, v.feed = [], []
    for h in v.hobs.values():
        h.ai = not ordinary
        if h.ai:                                          # the body, without the one who lived in it
            h.knows, h.opinions, h.lessons, h.days, h.memory, h.plan = set(), {}, [], [], [], ""
            h.cache_known, h.found, h.notebook, h.whys = set(), set(), "", []
            h.self_text = dict(h.self_text, want="", secret="", habits="", voice="")
    return v


def report(out):
    out = Path(out)
    ev = [json.loads(x) for x in (out / "events.jsonl").read_text().splitlines()]
    calls = [json.loads(x) for x in (out / "calls.jsonl").read_text().splitlines()]
    end = pickle.loads((out / "end.pkl").read_bytes())
    lines = []
    for h in end.hobs.values():
        acts = [e for e in ev if e["type"] == "act" and e["hob"] == h.name]
        kinds = Counter(e["kind"] for e in acts)
        places = {e["place"] for e in acts} | {e["act"][len("go to the "):].split(" (")[0].split(" on your")[0]
                                                for e in acts if e["kind"] == "go"}
        seen_p, seen_k, first = set(), set(), 0
        for e in acts:                                    # a turn that tried a place or an action for the first time
            p = e["act"][len("go to the "):].split(" (")[0].split(" on your")[0] if e["kind"] == "go" else None
            new = (p and p not in seen_p) or (e["kind"] not in seen_k and e["kind"] != "go") or e["kind"] == "lookup"
            first += bool(new)
            seen_k.add(e["kind"])
            if p:
                seen_p.add(p)
        whys = Counter(json.loads(c["answer"]).get("why") for c in calls
                       if c["hob"] == h.name and c["kind"] == "choose" and c["answer"].startswith("{"))
        honey = [e["clock"] for e in acts if e["kind"] == "honey"]
        lines += [f"## {h.name} ({'an AI' if getattr(h, 'ai', False) else 'itself'})", "",
                  f"- Survived: {'yes' if not h.dead else 'no, ' + h.dead + ' on day ' + str(getattr(h, 'died_day', '?'))}; "
                  f"at the end food {h.food:.0f}, health {h.health:.0f}.",
                  f"- The honey: " + (f"took it at {', '.join(honey)}" if honey else
                                      "reached the far bank, did not take honey" if "Far bank" in places else
                                      "never reached the far bank"),
                  f"- Turns: {len(acts)}. Finding out, by its own word: {whys.get('find out', 0)} of "
                  f"{sum(whys.values())}. Turns that tried a place or an action for the first time, or read the "
                  f"Almanac: {first}." if getattr(h, "ai", False) else
                  f"- Turns: {len(acts)}. Turns that tried a place or an action for the first time, or read the "
                  f"Almanac: {first}.",
                  f"- Places: {len(places)} ({', '.join(sorted(places))}).",
                  f"- Different actions: {len(kinds)} ({', '.join(f'{k} {n}' for k, n in kinds.most_common())}).", ""]
        if getattr(h, "ai", False):
            lines += ["The notebook at the end, in full:", "", "```", h.notebook or "(empty)", "```", ""]
    return "\n".join(lines)


def main():
    if sys.argv[1:2] == ["report"]:
        return print(report(sys.argv[2]))
    ap = argparse.ArgumentParser()
    ap.add_argument("bodies", nargs="+")
    ap.add_argument("--ordinary", action="store_true", help="the hobs as themselves, for comparison")
    ap.add_argument("--days", type=float, default=8, help="run until this day is over (8: to day 9, 06:00)")
    ap.add_argument("--minutes", type=float, default=600)
    ap.add_argument("--out", required=True)
    ap.add_argument("--more", action="store_true", help="go on from where a run in --out stopped (its end.pkl)")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.more:
        start = out / "more.pkl"
        start.write_bytes((out / "end.pkl").read_bytes())
    else:
        start = out / "start.pkl"
        start.write_bytes(pickle.dumps(village(a.bodies, a.ordinary)))
    Body(a.days, out, resume=str(start), show=None).go(minutes=a.minutes)


if __name__ == "__main__":
    main()
