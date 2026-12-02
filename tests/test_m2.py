"""M2's checks on the rules around the model, with a fake model. The live check is `python3 -m hob.mind`.

    python3 -m unittest discover tests
"""
import json
import os
import sqlite3
import tempfile
import unittest

from hob.log import Log
from hob.mind import live
from hob.world import START, World


def fake(*answers):
    """A model that gives these answers in turn, then always picks the first action."""
    queue = list(answers)

    def ask(prompt, schema=None):
        a = queue.pop(0) if queue else {"thought": "first thing", "choice": 1, "goal": "keep going"}
        return 0.0, {"message": {"content": a if isinstance(a, str) else json.dumps(a)}}
    return ask


class TheRulesAroundTheModel(unittest.TestCase):
    def test_broken_json_is_asked_again_once_and_then_acted_on(self):
        lines = []
        w = live(days=1, show=lines.append, ask=fake("{not json", {"thought": "dig", "choice": 1, "goal": "eat"}))
        self.assertIsNone(w.dead)
        self.assertIn("unusable answer (1 in a row)", lines[0])
        self.assertNotIn("Your thoughts would not come together", "\n".join(lines[:4]))

    def test_a_wrong_pick_fails_honestly_and_costs_five_minutes(self):
        lines = []
        w = live(days=1, show=lines.append, ask=fake({"thought": "?", "choice": 99, "goal": ""}))
        self.assertIsNone(w.dead)
        self.assertIn("There is no choice 99", lines[2])
        self.assertEqual(w.minutes["lost"], 5)

    def test_junk_three_times_running_is_a_fault_death(self):
        w = live(days=1, show=None, ask=fake("x", "y", "z"))
        self.assertTrue(w.dead.startswith("fault"), w.dead)
        self.assertEqual(w.t, START + 5)                     # one thought fumbled before the third junk answer

    def test_in_a_silent_run_say_is_never_offered(self):
        prompts = []

        def ask(p, schema=None):
            prompts.append(p)
            return fake()(p)
        live(days=1, show=None, ask=ask)
        self.assertGreater(len(prompts), 10)
        self.assertFalse(any("visitor" in p for p in prompts))

    def test_say_is_offered_for_an_hour_after_the_visitor_speaks(self):
        w = World()
        w.visitor_says("hello, Wick")
        self.assertIn(("say", "something to the visitor"), w.possible()[0])
        w.idle(61)
        self.assertNotIn(("say", "something to the visitor"), w.possible()[0])

    def test_the_prompt_holds_the_last_eight_actions_oldest_first(self):
        prompts = []

        def ask(p, schema=None):
            prompts.append(p)
            return fake()(p)
        live(days=1, show=None, ask=ask)
        p = prompts[20]
        recent = p.split("Your last actions, oldest first:\n")[1].split("\n\n")[0].splitlines()
        self.assertEqual(len(recent), 8)
        self.assertEqual(recent, sorted(recent))                # clock times rise down the list

    def test_the_prompt_tells_what_every_hob_knows_and_always_offers_waiting(self):
        prompts = []

        def ask(p, schema=None):
            prompts.append(p)
            return fake()(p)
        live(days=1, show=None, ask=ask)
        self.assertIn("Two fresh logs are left on the woodpile every morning", prompts[0])
        self.assertTrue(all("wait half an hour" in p for p in prompts))

    def test_on_waking_it_looks_back_and_what_it_learned_stays_in_the_prompt(self):
        prompts, asked = [], []
        model = fake()

        def ask(p, schema=None):
            if "You have just woken" in p:
                asked.append(p)
                return 0.0, {"message": {"content": json.dumps({"keep": [1], "new": [
                    {"lesson": "Light the fire at dusk, not at dawn.", "because": "The stove went out in the night."},
                    {"lesson": "A guess with nothing behind it.", "because": " "}]})}}
            prompts.append(p)
            bed = [line for line in p.splitlines() if line.endswith(". sleep in the bed")]
            if bed:                                          # it goes to bed whenever it is tired enough to
                pick = int(bed[0].split(".")[0])
                return 0.0, {"message": {"content": json.dumps({"thought": "bed", "choice": pick, "goal": "sleep"})}}
            return model(p)
        w = live(days=3, show=None, ask=ask)
        self.assertGreaterEqual(len(asked), 2)
        self.assertIn("think back over what you did", asked[0])
        self.assertIn("What every hob knows", asked[0])
        self.assertIn("In all: you ate", asked[0])
        self.assertIn("[This came to nothing.]", asked[0])   # the fake eats on a full stomach
        self.assertIn("The lessons you were going by:\n1. Light the fire at dusk", asked[1])
        self.assertEqual(w.lessons, ["Light the fire at dusk, not at dawn."])      # no reason given, no lesson
        self.assertEqual(w.why[w.lessons[0]], "The stove went out in the night.")
        self.assertNotIn("What you have learned", prompts[0])
        self.assertIn("What you have learned from the days before:\n- Light the fire at dusk", prompts[-1])

    def test_a_look_back_drops_what_it_does_not_keep_and_a_blank_one_forgets_nothing(self):
        from hob.mind import keep, read_lessons
        lessons, why = ["Roots spoil.", "Eat only when hungry.", "Wait little."], {}
        got = read_lessons(json.dumps({"keep": [2, 3, 9], "new": [{"lesson": "Water once a day.",
                                                                  "because": "Two waterings did nothing."}]}), 3)
        dropped, added = keep(lessons, why, *got)
        self.assertEqual(lessons, ["Eat only when hungry.", "Wait little.", "Water once a day."])
        self.assertEqual((dropped, added), (["Roots spoil."], ["Water once a day."]))
        self.assertEqual(keep(lessons, why, [], []), ([], []))
        self.assertEqual(len(lessons), 3)
        keep(lessons, why, [1, 2, 3], [(f"lesson {i}", "it happened") for i in range(5)])
        self.assertEqual(len(lessons), 6)
        self.assertIsNone(read_lessons('{"lessons": []}', 3))

    def test_a_look_back_that_cannot_be_read_teaches_nothing_and_harms_nothing(self):
        w = live(days=2, show=None, ask=fake())               # the fake answers a look back with a thought
        self.assertIsNone(w.dead)
        self.assertEqual(w.lessons, [])

    def test_what_it_has_looked_at_stays_in_the_prompt_all_day(self):
        prompts = []
        w0 = World()
        look = w0.possible()[0].index(("look", "broken basket")) + 1

        def ask(p, schema=None):
            prompts.append(p)
            return model(p)
        model = fake({"thought": "what is that", "choice": look, "goal": "find out"})
        live(days=1, show=None, ask=ask)
        self.assertNotIn("What you have found out", prompts[0])
        self.assertGreater(len(prompts), 30)
        self.assertTrue(all("- broken basket: A woven basket" in p for p in prompts[1:]))
        self.assertFalse(any(". look at the broken basket\n" in p for p in prompts[1:]))   # gone from the list

    def test_every_action_in_the_log_was_chosen_by_a_thought(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "run.sqlite")
            log = Log(path)
            live(days=1, log=log, show=None, ask=fake())
            log.close()
            db = sqlite3.connect(path)
            acts = db.execute("select count(*) from events where kind = 'act'").fetchone()[0]
            chosen = db.execute("select count(*) from thoughts where choice is not null").fetchone()[0]
            self.assertGreater(acts, 10)
            self.assertEqual(acts, chosen)


if __name__ == "__main__":
    unittest.main()
