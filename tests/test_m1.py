"""M1's checks: the world has teeth, it can be won, and making things pays. No model needed.

    python3 -m unittest discover tests
"""
import os
import tempfile
import unittest

from hob.log import Log
from hob.run import run
from hob.scripted import Idle, Steady, Toolmaker
from hob.world import World


def work_share(w):
    m = w.minutes
    return m["busy"] / (m["busy"] + m["idle"] + m["lost"])


class TheWorldHasTeeth(unittest.TestCase):
    def test_a_hob_that_does_nothing_starves_in_about_two_and_a_half_days(self):
        w = run(Idle(), days=10)
        self.assertEqual(w.dead, "hunger")
        self.assertTrue(2.2 <= w.elapsed_days <= 2.7, w.elapsed_days)

    def test_cold_alone_can_kill(self):
        w = World()
        w.at = "bench"
        while not w.dead and w.elapsed_days < 30:
            w.hunger = 100.0                     # fed by magic, never lights a fire, never goes to bed
            w.idle(30)
        self.assertEqual(w.dead, "cold")

    def test_raw_roots_alone_do_not_hold(self):
        class RawOnly:
            def choose(self, w):
                if w.roots["raw"] and w.hunger <= 85:
                    return ("eat", "raw root")
                if not w.roots["raw"] and w.ripe > 0:
                    return ("dig", "root")
                if w.rest <= 45:
                    return ("sleep", "bed")
                return None
        w = run(RawOnly(), days=10)
        self.assertEqual(w.dead, "hunger")


class TheWorldCanBeWon(unittest.TestCase):
    def test_a_hob_that_follows_the_food_chain_lives_with_time_to_spare(self):
        w = run(Steady(), days=10)
        self.assertIsNone(w.dead)
        self.assertEqual(w.minutes["lost"], 0)
        self.assertLess(w.weak, 1)
        self.assertTrue(0.25 <= work_share(w) <= 0.45, work_share(w))

    def test_making_tools_gives_time_back(self):
        plain, handy = run(Steady(), days=10), run(Toolmaker(), days=10)
        self.assertIsNone(handy.dead)
        self.assertEqual(sorted(handy.made), ["basket", "clay pot", "sharp stick"])
        self.assertLess(handy.minutes["busy"], plain.minutes["busy"] * 0.9)


class ResultsAreHonest(unittest.TestCase):
    def test_a_wrong_pick_fails_with_its_reason_and_costs_time(self):
        w = World()
        r = w.act("cook", "raw root")
        self.assertFalse(r.ok)
        self.assertGreater(r.minutes, 0)
        self.assertEqual(w.roots, {"raw": 0, "cooked": 0})
        w.act("dig", "root")
        r = w.act("cook", "raw root")
        self.assertIn("the stove is cold", r.text)

    def test_bare_hands_carry_one_root_and_the_world_says_so(self):
        w = World()
        r = w.act("dig", "root")
        self.assertIn("only carry one root", r.text)
        r = w.act("dig", "root")
        self.assertFalse(r.ok)
        self.assertIn("only carry one root", r.text)

    def test_eating_when_full_is_wasted_and_the_world_says_so(self):
        w = World()
        w.act("dig", "root")
        r = w.act("eat", "raw root")
        self.assertIn("not hungry", r.text)

    def test_sleeping_when_rested_fails(self):
        r = World().act("sleep", "bed")
        self.assertFalse(r.ok)
        self.assertIn("not tired", r.text)

    def test_looking_twice_tells_nothing_new(self):
        w = World()
        first = w.act("look", "broken basket").text
        self.assertIn("several roots", first)
        self.assertIn("Nothing new", w.act("look", "broken basket").text)

    def test_only_offered_actions_succeed(self):
        w = World()
        for _ in range(400):
            acts, _blocked = w.possible()
            if w.dead or not acts:
                break
            verb, target = acts[(w.t * 7) % len(acts)]
            self.assertTrue(w.act(verb, target).ok, (verb, target))


class TheLog(unittest.TestCase):
    def test_every_action_is_written_down(self):
        path = os.path.join(tempfile.mkdtemp(), "run.sqlite")
        log = Log(path)
        run(Steady(), days=1, log=log)
        n = log.db.execute("select count(*) from events where kind = 'act'").fetchone()[0]
        log.close()
        self.assertGreater(n, 10)


if __name__ == "__main__":
    unittest.main()
