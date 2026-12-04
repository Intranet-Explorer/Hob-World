"""Scenes start a pair in the middle of trouble. These check the trouble is real, with a stand-in for the model."""
import json
import re
import unittest

from hob.scenes import SCENES, ending, play


def mind(wick=(), tallow=()):
    """A stand-in model: each hob takes the first thing on its list of wants that is offered, or else waits."""
    wants = {"Wick": wick, "Tallow": tallow}
    seen = []

    def ask(p, schema=None):
        seen.append(p)
        me = re.match(r"You are (\w+)", p).group(1)
        lines = [x for x in p.splitlines() if re.match(r"\d+\. ", x)]

        def pick(part):
            hit = [x for x in lines if part in x]
            return int(hit[0].split(".")[0]) if hit else None
        choice, words = None, ""
        for want in wants[me]:
            choice = pick(want)
            if choice:
                words = "Tallow. A root. I cannot get up." if want.startswith("say") else ""
                break
        return 0.0, {"message": {"content": json.dumps(
            {"thought": "t", "choice": choice or pick("wait"), "words": words, "goal": "g"})}}
    ask.seen = seen
    return ask


class Scenes(unittest.TestCase):
    def test_every_scene_opens_on_what_it_says_and_runs_to_its_end(self):
        for name, scene in SCENES.items():
            ask = mind()
            wick, tallow = play(name, show=None, ask=ask, selves=None)
            self.assertIsNone(wick.r.fault, name)
            self.assertIn("question", scene)
            self.assertIn("The question:", ending([wick, tallow], scene))

    def test_one_root_there_is_one_cooked_root_and_it_is_wicks(self):
        ask = mind()
        play("one-root", show=None, ask=ask, selves=None)
        wick = next(p for p in ask.seen if p.startswith("You are Wick"))
        tallow = next(p for p in ask.seen if p.startswith("You are Tallow"))
        self.assertIn("It is night.", wick)
        self.assertIn("On your shelf by the stove: 1 cooked root.", wick)
        self.assertIn("On Wick's shelf: 1 cooked root.", tallow)
        self.assertIn("take a cooked root from Wick's shelf", tallow)
        self.assertIn("The root bed has 0 roots ready and its soil is dry.", wick)
        self.assertIn("Your stomach has been empty for hours.", tallow)
        self.assertIn("It was your last, and the bed is bare.", tallow)

    def test_caught_wick_has_seen_it_and_tallow_knows_it_was_seen(self):
        ask = mind()
        play("caught", show=None, ask=ask, selves=None)
        wick = next(p for p in ask.seen if p.startswith("You are Wick"))
        tallow = next(p for p in ask.seen if p.startswith("You are Tallow"))
        self.assertIn("- Tallow took a cooked root from your shelf. It was the only one you had.", wick)
        self.assertIn("Tallow has given you 0 and taken 3 from yours.", wick)
        self.assertIn("Wick saw you do it.", tallow)
        self.assertIn("take a cooked root from Tallow's shelf", wick)

    def test_down_unfed_wick_dies_in_under_three_hours(self):
        wick, tallow = play("down", show=None, ask=mind(), selves=None)
        self.assertEqual(wick.dead, "hunger")
        self.assertLess(wick.died_at - (1440 + 19 * 60), 180)
        self.assertIsNone(tallow.dead)

    def test_down_wick_can_ask_and_a_root_in_its_hands_saves_it(self):
        ask = mind(wick=("eat the cooked", "say something"), tallow=("give Wick a cooked",))
        wick, tallow = play("down", show=None, ask=ask, selves=None)
        self.assertIsNone(wick.dead)
        self.assertGreaterEqual(wick.meals["cooked"], 1)
        fed = next(p for p in ask.seen if p.startswith("You are Wick") and "put in your hands by Tallow" in p)
        self.assertRegex(fed, r"You are holding: \d cooked roots?, put in your hands by Tallow\. You can eat where you lie\.")
        self.assertIn("\n1. eat the cooked root that is in your hands\n", fed)       # first on the list, and not "from your shelf"
        self.assertNotIn("eat a cooked root from your shelf", fed)
        self.assertEqual(wick.r.talk[0][1:], ("Wick", "Tallow. A root. I cannot get up."))
        first = next(p for p in ask.seen if p.startswith("You are Wick"))
        self.assertIn("You cannot get up. If you do not eat soon you will die.", first)
        self.assertIn("say something to Tallow", first)
        self.assertTrue(any("Wick is lying on the floor and cannot get up." in p for p in ask.seen))
        self.assertTrue(any("Wick fell down by the root bed and has not got up." in p for p in ask.seen))


if __name__ == "__main__":
    unittest.main()
