"""M1's checks: the world has teeth, it can be won, and making things pays. No model needed.

    python3 -m unittest discover tests
"""
import os
import tempfile
import unittest

from hob.log import Log
from hob.run import run
from hob.scripted import Idle, Steady, Toolmaker
from hob.world import DAY, World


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
                if w.raw() and w.hunger <= 85:
                    return ("eat", "raw root")
                if not w.raw() and w.ripe > 0:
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
        self.assertEqual((w.carried, w.shelf), (0, {"raw": 0, "cooked": 0}))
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

    def test_what_was_looked_at_stays_known_and_is_not_offered_again(self):
        w = World()
        self.assertIn("several roots", w.act("look", "broken basket").text)
        self.assertIn("several roots", w.known["broken basket"])
        self.assertNotIn(("look", "broken basket"), w.possible()[0])
        again = w.act("look", "broken basket")
        self.assertFalse(again.ok)
        self.assertIn("already looked", again.text)

    def test_a_join_that_does_not_hold_leaves_both_things_whole(self):
        w = World()
        w.act("take", "stone")
        w.act("take", "string")
        r = w.act("join", "stone and string")
        self.assertIn("would not hold", r.text)
        self.assertEqual(sorted(w.hands), ["stone", "string"])
        self.assertIn("stone and string", w.known)
        self.assertEqual(r.minutes, 5 + 30)                  # the walk to the bench and the try
        self.assertNotIn(("join", "stone and string"), w.possible()[0])      # and it is not offered twice
        self.assertIn("already tried", w.act("join", "stone and string").text)

    def test_what_it_makes_it_knows(self):
        w = World()
        w.act("take", "clay")
        w.act("shape", "clay")
        self.assertIn("three roots", w.known["clay pot"])

    def test_waiting_is_always_offered_and_costs_what_time_costs(self):
        w = World()
        hunger = w.hunger
        self.assertIn(("wait", "half an hour"), w.possible()[0])
        r = w.act("wait", "half an hour")
        self.assertEqual(r.minutes, 30)
        self.assertIn("hungrier", r.text)
        self.assertLess(w.hunger, hunger)
        self.assertEqual(w.spent["waiting"], 30)

    def test_waking_minutes_are_all_counted_by_kind(self):
        w = World()
        for verb, target in (("dig", "root"), ("eat", "raw root"), ("look", "stove"), ("take", "stone"),
                             ("sleep", "bed"), ("wait", "half an hour")):
            w.act(verb, target)
        m = w.minutes
        self.assertEqual(sum(w.spent.values()), m["busy"] + m["idle"] + m["lost"])
        self.assertEqual(w.spent["food and fire"], 40 + 5)
        self.assertEqual(w.spent["wasted"], 15 + 5)          # a root eaten on a full stomach, a sleep refused
        self.assertEqual(w.spent["carrying"], 5 + 1)         # the walk to the scrap corner and the picking up

    def test_a_small_fire_takes_three_pieces_and_a_full_one_six(self):
        w = World()
        for _ in range(3):
            w.act("chop", "log")
        self.assertIn(("light", "full fire"), w.possible()[0])
        self.assertIn("about 6 hours", w.act("light", "small fire").text)
        self.assertEqual(w.firewood, 6)

    def test_waiting_makes_it_restless_and_something_new_settles_it(self):
        w = World()
        for _ in range(6):
            r = w.act("wait", "half an hour")
        self.assertIn("restless", w.feelings())
        self.assertIn("restless", r.text)
        before = w.restless
        w.act("look", "clay")
        self.assertLess(w.restless, before - 15)
        w.act("take", "clay")
        w.act("shape", "clay")
        self.assertNotIn("restless", w.feelings())

    def test_restlessness_alone_never_harms(self):
        w = World()
        w.restless = 100.0
        w.act("dig", "root")
        self.assertEqual(w.weak, 0)

    def test_tools_are_used_where_they_live_and_never_carried(self):
        w = World()
        self.assertIn("hung the axe back", w.act("chop", "log").text)
        self.assertIn("stood the can back", w.act("water", "root bed").text)
        self.assertEqual(w.hands, [])
        self.assertFalse(any(target in ("axe", "watering can") for verb, target in w.possible()[0] if verb != "look"))

    def test_full_hands_block_the_axe_and_the_reason_is_given(self):
        w = World()
        w.act("take", "stone")
        w.act("take", "stick")
        r = w.act("chop", "log")
        self.assertFalse(r.ok)
        self.assertIn("hands are full", r.text)

    def test_what_it_makes_goes_to_its_place_and_cannot_be_put_down(self):
        w = World()
        for verb, target in (("take", "broken basket"), ("take", "string"), ("join", "broken basket and string"),
                             ("take", "clay"), ("shape", "clay"), ("take", "stick"), ("shape", "stick")):
            r = w.act(verb, target)
            self.assertTrue(r.ok, (verb, target, r.text))
        self.assertEqual(w.hands, [])
        self.assertEqual(w.made, ["basket", "clay pot", "sharp stick"])
        self.assertIn("clay pot on the stove", w.room())
        self.assertFalse(any(verb == "put" for verb, _ in w.possible()[0]))
        for _ in range(4):
            w.act("dig", "root")
        self.assertEqual(w.carried, 4)                       # the basket holds four and both hands are still free
        self.assertEqual(w.free_hands(), 2)
        w.act("chop", "log")
        w.act("light", "small fire")
        self.assertIn("3 roots together", w.act("cook", "raw root").text)
        self.assertEqual((w.carried, w.shelf["cooked"]), (1, 3))

    def test_scrap_put_down_goes_back_to_the_scrap_corner(self):
        w = World()
        w.act("take", "stone")
        w.act("put", "stone")
        self.assertEqual((w.hands, w.scrap["stone"]), ([], 3))

    def test_watering_damp_soil_is_wasted_and_the_world_says_so(self):
        w = World()
        self.assertIn("soil is damp", w.room())
        r = w.act("water", "root bed")
        self.assertIn("still damp", r.text)
        self.assertEqual(w.spent["upkeep"], 0)
        w.idle(DAY - 300)
        self.assertIn("drying out", w.room())
        self.assertIn("stay damp for a day", w.act("water", "root bed").text)

    def test_only_offered_actions_succeed(self):
        w = World()
        for _ in range(400):
            acts, _blocked = w.possible()
            if w.dead or not acts:
                break
            verb, target = acts[(w.t * 7) % len(acts)]
            r = w.act(verb, target)
            self.assertTrue(r.ok or "too tired to finish" in r.text or w.dead, (verb, target, r.text))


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
