"""The lab page only reads. These check what it reads and that it cannot be pointed outside the runs folder."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from test_s1 import model  # noqa: E402

from hob import mind2  # noqa: E402
from hob.log import Log  # noqa: E402
from hob.watch import events, runs  # noqa: E402


class TheLabPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(tempfile.mkdtemp())
        log = Log(cls.root / "demo" / "run-1.sqlite")
        log.meta(days=1)
        hobs = mind2.live(1, log, show=None, ask=model())
        mind2.meta(log, hobs)
        log.close()

    def test_it_lists_the_run_and_knows_it_is_finished(self):
        found = runs(self.root)
        self.assertEqual([r["path"] for r in found], ["demo/run-1.sqlite"])
        self.assertTrue(found[0]["done"])

    def test_every_thought_is_there_the_moment_it_is_had(self):
        got = events(self.root, "demo/run-1.sqlite", 0)["events"]
        self.assertEqual([e["kind"] for e in got[:2]], ["begin", "begin"])
        starts = [e for e in got if e["kind"] == "start"]
        ends = [e for e in got if e["kind"] in ("act", "lost")]
        self.assertGreater(len(starts), 20)
        self.assertLessEqual(len(starts) - len(ends), 2)      # at most the two still under way at the end
        self.assertIn('"thought"', starts[0]["text"])
        for key in ("name", "tally", "meals", "soil", "burn_hours", "shelf", "hunger", "at"):
            self.assertIn(key, starts[0]["body"])

    def test_it_hands_over_only_what_is_new(self):
        got = events(self.root, "demo/run-1.sqlite", 0)["events"]
        later = events(self.root, "demo/run-1.sqlite", got[9]["id"])["events"]
        self.assertEqual(len(later), len(got) - 10)

    def test_it_cannot_be_pointed_outside_the_runs_folder(self):
        with self.assertRaises(FileNotFoundError):
            events(self.root, "../../etc/passwd", 0)
        with self.assertRaises(FileNotFoundError):
            events(self.root, "demo/nothing.sqlite", 0)


if __name__ == "__main__":
    unittest.main()
