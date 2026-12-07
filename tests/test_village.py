import unittest
from collections import Counter

from hob.folk import make_hobs
from hob.village import Project, Village


def village():
    v = Village(make_hobs(), seed=1)
    return v, v.hobs["Wick"], v.hobs["Tallow"], v.hobs["Moss"], v.hobs["Pip"]


def opt(v, h, kind, arg=None):
    for o in v.options(h):
        if o[1] == kind and (arg is None or o[2] == arg or (isinstance(o[2], tuple) and o[2][0] == arg)):
            return o


class Village_(unittest.TestCase):
    def test_theft_is_seen_only_by_who_is_there(self):
        v, wick, tallow, moss, pip = village()
        o = opt(v, pip, "steal", wick)
        self.assertIn("Wick and Tallow are here", o[0])
        self.assertIn("saw you", v.do(pip, o, "wood"))
        wick.place = tallow.place = "Garden"
        o = opt(v, pip, "steal", wick)
        self.assertIn("nobody will see", o[0])
        self.assertIn("Nobody saw", v.do(pip, o, "stone"))
        wick.place = "Hollow"
        v._check_chest(wick)
        self.assertIn("short", wick.memory[-1][1])

    def test_lockbox_stops_taking(self):
        v, wick, tallow, moss, pip = village()
        pr = Project("lockbox", "Wick")
        pr.done = True
        v.projects.append(pr)
        self.assertIsNone(opt(v, pip, "steal", wick))

    def test_work_goes_only_as_far_as_the_materials(self):
        v, wick, *_ = village()
        pr = Project("smokehouse", "Wick")
        v.projects.append(pr)
        wick.chest.clear()
        self.assertIsNone(opt(v, wick, "work", pr))           # nothing in it yet, nothing in hand or chest
        wick.hands = Counter(wood=4, stone=4)                  # 8 of 11 pieces: 8 of 11 parts of 8 hours
        for _ in range(4):
            o = opt(v, wick, "work", pr)
            if o:
                v.do(wick, o)
        self.assertAlmostEqual(pr.hours, 8 * 8 / 11, places=5)
        self.assertFalse(pr.done)

    def test_fish_rot_overnight_and_roots_keep(self):
        v, wick, *_ = village()
        wick.hands = Counter({"raw fish": 2, "raw root": 2})
        v.advance(24 * 60)
        self.assertEqual(wick.hands["raw fish"], 0)
        self.assertEqual(wick.hands["raw root"], 2)

    def test_a_hob_that_never_eats_starves(self):
        v, wick, *_ = village()
        for h in v.hobs.values():
            h.asleep, h.busy_until = True, 10 ** 9
        v.advance(6 * 24 * 60)
        self.assertEqual(wick.dead, "starved")


class Learned(unittest.TestCase):
    def test_a_blanket_keeps_the_cold_off(self):
        v, wick, tallow, *_ = village()
        wick.hands["blanket"] = 1
        for h in (wick, tallow):
            h.asleep, h.busy_until = True, 10 ** 9
        v.advance(23 * 60)                                     # to 05:00, the night with no fire
        self.assertEqual(wick.chilled_night, 0)
        self.assertGreater(tallow.chilled_night, 5 * 60)

    def test_only_the_raft_owner_crosses(self):
        v, wick, tallow, moss, pip = village()
        pr = Project("raft", "Moss")
        pr.done = True
        v.projects.append(pr)
        moss.place = pip.place = "Stream"
        self.assertTrue(any(o[1] == "go" and o[2] == "Far bank" for o in v.options(moss)))
        self.assertFalse(any(o[1] == "go" and o[2] == "Far bank" for o in v.options(pip)))


class Eggs(unittest.TestCase):
    def test_a_warm_egg_hatches_with_its_parents_words(self):
        v, wick, *_ = village()
        v.advance(24 * 60)                                     # day 2
        wick.food, wick.health = 90, 100
        v.do(wick, opt(v, wick, "lay"), "Bramble: keep the fire in")
        v.fire = 10 ** 6
        v.advance(v.t + 2 * 24 * 60)
        self.assertIn("Bramble", v.hobs)
        self.assertIn("keep the fire in", v.hobs["Bramble"].self_text["habits"])
        self.assertEqual(v.hobs["Bramble"].parent, "Wick")

    def test_cold_egg(self):
        v, wick, *_ = village()
        v.advance(24 * 60)
        wick.food, wick.health = 90, 100
        v.do(wick, opt(v, wick, "lay"), "Nettle")
        v.fire = 0
        v.advance(v.t + 2 * 24 * 60)
        self.assertNotIn("Nettle", v.hobs)
        self.assertIn("went cold", " ".join(m for _, m in wick.memory))

    def test_a_blanket_keeps_an_egg_warm(self):
        v, wick, *_ = village()
        v.advance(24 * 60)
        wick.food, wick.health = 90, 100
        v.do(wick, opt(v, wick, "lay"), "Ember")
        wick.chest["blanket"] = 1
        v.fire = 0
        v.advance(v.t + 2 * 24 * 60)
        self.assertIn("Ember", v.hobs)


class Death(unittest.TestCase):
    def test_a_body_is_found_and_can_be_buried(self):
        v, wick, tallow, moss, pip = village()
        moss.health, moss.place, tallow.place = 10, "Hollow", "Garden"
        v.hurt(moss, 20, "hit by Pip")
        self.assertEqual(moss.dead, "hit by Pip")
        tallow.place = "Hollow"
        o = opt(v, tallow, "bury", moss)                       # looking about the Hollow finds the body
        self.assertIn("bruised", " ".join(m for _, m in tallow.memory))
        self.assertNotIn("Moss", " ".join(m for _, m in pip.memory if "find" in m))
        v.do(tallow, o)
        self.assertIn("Moss", v.graves)
        self.assertIsNone(opt(v, wick, "bury", moss))


if __name__ == "__main__":
    unittest.main()
