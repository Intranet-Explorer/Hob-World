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
        self.assertIsNone(opt(v, wick, "work", pr))           # nothing in it yet, nothing in hand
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


if __name__ == "__main__":
    unittest.main()
