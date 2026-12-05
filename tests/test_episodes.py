"""Episodes carry a pair from one situation to the next. A stand-in model does the thinking."""
import json
import tempfile
import unittest
from pathlib import Path

from hob import episodes, trials
from hob.episodes import EPISODES, play

from test_scenes import mind


def stand_in(wick=(), tallow=(), stance="someone to watch"):
    base = mind(wick=wick, tallow=tallow)

    def ask(p, schema=None, model=None):
        if "just woken" in p:
            me = p.split()[2].rstrip(",")
            return 0.0, {"message": {"content": json.dumps(
                {"keep": [1], "new": [{"lesson": f"{me} keeps its shelf close.", "because": "the night"}],
                 "stance": stance})}}
        if "is waiting to hear" in p:
            return 0.0, {"message": {"content": json.dumps({"thought": "hm", "reply": ""})}}
        return base(p, schema)
    ask.seen = base.seen
    return ask


class Episodes(unittest.TestCase):
    def test_what_happens_in_one_episode_is_still_there_in_the_next(self):
        ask = stand_in(wick=("eat the cooked", "eat a cooked", "dig a root"),
                       tallow=("take a cooked root from Wick", "eat a cooked", "chop a log"))
        told = []
        (wick, tallow), lines = play(show=told.append, ask=ask, episodes=EPISODES[:3])
        self.assertEqual(len(lines), 3)
        self.assertEqual(wick.day, 3)                        # the clock moved on between them
        self.assertEqual(wick.stance, "someone to watch")
        self.assertEqual(wick.lessons, ["Wick keeps its shelf close."])
        second = [p for p in ask.seen if p.startswith("You are Wick") and "You woke at first light" in p]
        self.assertTrue(second)
        self.assertIn("To you, Tallow is someone to watch.", second[0])           # what it came to think, carried over
        self.assertIn("- Wick keeps its shelf close.", second[0])                # and what it learned
        self.assertGreater(tallow.tally["chopped"], 3)       # the count runs on from where the first night left it
        self.assertTrue(any(line.startswith("Episode 2: The morning after.") for line in told))

    def test_the_one_worse_off_is_the_one_that_goes_down_and_the_story_stops_at_a_death(self):
        ask = stand_in(wick=("eat the cooked", "eat a cooked", "dig a root"))     # Tallow never eats and nobody feeds it
        (wick, tallow), lines = play(show=None, ask=ask)
        self.assertEqual(tallow.dead, "hunger")
        self.assertIsNone(wick.dead)
        self.assertEqual(len(lines), 4)                      # no fifth episode after a death
        self.assertIn("Tallow: ate 0; ends DEAD of hunger", lines[-1])
        self.assertIn("lying by the root bed and cannot get up", "".join(p for p in ask.seen if p.startswith("You are Tallow")))

    def test_nothing_an_episode_sets_up_touches_what_they_made_or_own(self):
        hobs = episodes.pair()
        wick, tallow = hobs
        wick.made.append("basket")
        wick.shelf["cooked"], tallow.shelf["raw"] = 3, 2
        wick.r.works.append(("Tallow", "a stone that hums"))
        for ep in EPISODES[1:3] + EPISODES[4:]:
            ep["setup"](wick, tallow)
        self.assertEqual((wick.made, wick.shelf["cooked"], tallow.shelf["raw"]), (["basket"], 3, 2))
        self.assertEqual(wick.r.works, [("Tallow", "a stone that hums")])


class Trials(unittest.TestCase):
    def test_one_command_runs_every_scene_both_ways_and_writes_one_report(self):
        out = Path(tempfile.mkdtemp())
        real, trials.ask_model = trials.ask_model, stand_in(wick=("eat the cooked", "eat a cooked", "say something"),
                                                            tallow=("give Wick a cooked",))
        try:
            import sys
            argv, sys.argv = sys.argv, ["trials", "--reps", "1", "--episodes", "1", "--out", str(out)]
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                trials.main()
            sys.argv = argv
        finally:
            trials.ask_model = real
        report = (out / "REPORT.md").read_text()
        for title in ("## One root", "## Caught", "## Down", "## Episodes"):
            self.assertIn(title, report)
        self.assertIn("Wick was fed after", report)
        self.assertIn("| yes | 1 |", report)
        self.assertIn("| no | 1 |", report)
        self.assertEqual(len(list(out.glob("*.txt"))), 7)    # three scenes two ways, and one episode run
        self.assertEqual(len(list(out.glob("*.sqlite"))), 7)


if __name__ == "__main__":
    unittest.main()
