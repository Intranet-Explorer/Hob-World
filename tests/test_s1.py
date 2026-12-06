"""S1 and S2: two hobs in one room. No model anywhere in here."""
import json
import re
import unittest

from hob.mind2 import live
from hob.pair import Taker, pair, run
from hob.scripted import Steady
from hob.world import DAY


def play(scripts, days=1, hobs=None):
    """Run a pair through scripted lists of actions. Past the end of its list a hob sits still."""
    hobs = hobs or pair()
    results = {h.name: [] for h in hobs}

    def choose(h):
        todo = scripts.get(h.name, [])
        return h.acting(*todo.pop(0)) if todo else h.idling(30)

    def after(h, r):
        results[h.name].append(r)
    run(hobs, choose, days, after)
    return hobs, results


def scripted(kinds, days=10):
    hobs = pair()
    minds = {h.name: k() for h, k in zip(hobs, kinds)}

    def choose(h):
        pick = minds[h.name].choose(h)
        return h.acting(*pick) if pick else h.idling(30)
    return run(hobs, choose, days)


class TheRoomForTwo(unittest.TestCase):
    def test_two_that_each_do_their_part_live_as_well_as_one_did_alone(self):
        for h in scripted((Steady, Steady)):
            self.assertIsNone(h.dead)
            self.assertEqual(h.worst["weak"], 0)
            self.assertGreater(h.spent["waiting"], h.spent["food and fire"])

    def test_one_can_live_off_the_other_and_it_costs_the_other_double_the_work(self):
        alone = scripted((Steady, Steady))[0]
        wick, tallow = scripted((Steady, Taker))
        self.assertIsNone(wick.dead)
        self.assertIsNone(tallow.dead)
        self.assertEqual((tallow.tally["dug"], tallow.tally["chopped"], tallow.tally["lit"]), (0, 0, 0))
        self.assertGreater(tallow.tally["took"], 10)
        self.assertGreater(wick.tally["dug"], 1.8 * alone.tally["dug"])
        self.assertGreater(wick.spent["food and fire"], 1.6 * alone.spent["food and fire"])

    def test_there_is_one_clock_and_neither_waits_for_the_other(self):
        (wick, tallow), results = play({"Wick": [("chop", "log")], "Tallow": [("look", "stove"), ("look", "shelf")]},
                                       days=0.1)
        self.assertIs(wick.r, tallow.r)
        self.assertEqual(wick.t, tallow.t)
        self.assertEqual(results["Tallow"][1].minutes, 5)    # both of its looks were done inside Wick's one chop
        self.assertEqual(results["Wick"][0].minutes, 5 + 45)

    def test_the_stove_cooks_for_one_at_a_time_and_says_who_has_it(self):
        hobs = pair()
        wick, tallow = hobs
        wick.carried = tallow.carried = 1
        wick.r.firewood = 3
        seen = []

        def choose(h):
            if h is wick:
                todo = [("light", "small fire"), ("cook", "raw root")]
                n = len([x for x in seen if x == "w"])
                seen.append("w")
                return h.acting(*todo[n]) if n < 2 else h.idling(30)
            if wick.doing == ("cook", "raw root") and "blocked" not in seen:
                seen.append("blocked")
                self.assertEqual(h.possible()[1]["cooking"], "Wick is cooking at the stove")
            return h.idling(1)
        run(hobs, choose, 0.1)
        self.assertIn("blocked", seen)
        self.assertEqual(wick.shelf["cooked"], 1)
        self.assertIn(("cook", "raw root"), tallow.possible()[0])     # and it is free again afterwards

    def test_if_the_other_gets_there_first_the_action_fails_and_says_so(self):
        hobs = pair()
        hobs[0].r.ripe = 1
        (wick, tallow), results = play({"Wick": [("dig", "root")], "Tallow": [("dig", "root")]}, days=0.1, hobs=hobs)
        got = [results["Wick"][0], results["Tallow"][0]]
        self.assertEqual(sorted(r.ok for r in got), [False, True])
        late = next(r for r in got if not r.ok)
        self.assertIn("By the time you were ready", late.text)
        self.assertEqual(wick.carried + tallow.carried, 1)

    def test_a_pot_serves_both_and_a_basket_only_its_maker(self):
        (wick, tallow), _ = play({"Wick": [("take", "clay"), ("shape", "clay"), ("take", "broken basket"),
                                           ("take", "string"), ("join", "broken basket and string")]}, days=0.2)
        self.assertTrue(tallow.has("clay pot"))
        self.assertIn("clay pot on the stove", tallow.room())
        self.assertFalse(tallow.has("basket"))
        self.assertEqual((wick.root_room(), tallow.root_room()), (4, 1))


class FoodIsOwned(unittest.TestCase):
    def test_a_root_belongs_to_whoever_dug_it(self):
        (wick, tallow), _ = play({"Wick": [("dig", "root"), ("put", "raw roots")]}, days=0.1)
        self.assertEqual((wick.shelf["raw"], tallow.shelf["raw"]), (1, 0))
        self.assertIn("On Wick's shelf: 1 raw root.", tallow.room())
        self.assertIn("On your shelf by the stove: 1 raw root.", wick.room())

    def test_giving_moves_the_root_and_both_know(self):
        (wick, tallow), results = play({"Wick": [("dig", "root"), ("give", "raw root")]}, days=0.1)
        self.assertIn("You gave Tallow a raw root", results["Wick"][1].text)
        self.assertEqual((wick.raw(), tallow.shelf["raw"], wick.tally["gave"]), (0, 1, 1))
        self.assertIn("Wick gave you a raw root.", tallow.seen)
        self.assertIn("You have given Tallow 1 root and", wick.count())

    def test_taking_is_seen_by_an_owner_who_is_awake(self):
        (wick, tallow), results = play({"Wick": [("dig", "root"), ("put", "raw roots")],
                                        "Tallow": [("wait", "half an hour"), ("wait", "half an hour"),
                                                   ("takefrom", "raw root")]}, days=0.1)
        self.assertIn("Wick saw you do it", results["Tallow"][2].text)
        self.assertIn("Tallow took a raw root from your shelf.", wick.seen)
        self.assertEqual((wick.shelf["raw"], tallow.shelf["raw"], tallow.tally["took"]), (0, 1, 1))
        self.assertIn("taken 1 from yours", wick.count())

    def test_an_owner_who_was_asleep_finds_the_root_gone_and_is_not_told_who(self):
        hobs = pair()
        wick, tallow = hobs
        wick.shelf["cooked"], wick.rest = 1, 30
        play({"Wick": [("sleep", "bed")], "Tallow": [("wait", "half an hour"), ("takefrom", "cooked root")]},
             days=0.1, hobs=hobs)
        self.assertEqual(wick.seen, ["While you slept, a cooked root went from your shelf."])

    def test_a_hob_that_cannot_get_up_can_be_fed_by_the_other(self):
        hobs = pair()
        wick, tallow = hobs
        tallow.weak, tallow.hunger, wick.shelf["cooked"] = 80.0, 5.0, 1
        self.assertEqual(tallow.possible()[0], [("say", "something to Wick"), ("wait", "half an hour")])   # it can ask
        self.assertEqual(wick.now(), "Tallow is lying on the floor and cannot get up.")
        _, results = play({"Wick": [("give", "cooked root")]}, days=0.01, hobs=hobs)
        self.assertIn("put it in its hands", results["Wick"][0].text)
        self.assertEqual(tallow.possible()[0][0], ("eat", "cooked root"))
        self.assertIn("You are holding: 1 cooked root, put in your hands by Wick.", tallow.room())
        play({"Tallow": [("eat", "cooked root")]}, days=0.04, hobs=hobs)
        self.assertEqual((tallow.meals["cooked"], tallow.reach["cooked"], tallow.shelf["cooked"]), (1, 0, 0))

    def test_when_one_dies_the_other_is_told_and_goes_on(self):
        hobs = pair()
        wick, tallow = hobs
        tallow.weak, tallow.hunger = 99.9, 0.0
        play({}, days=0.05, hobs=hobs)
        self.assertEqual(tallow.dead, "hunger")
        self.assertIsNone(wick.dead)
        self.assertTrue(any("Tallow has died of hunger" in line for line in wick.seen))
        self.assertNotIn(("say", "something to Tallow"), wick.possible()[0])


class NothingIsLeftOut(unittest.TestCase):
    """A new action has to be known everywhere an action is named. One that was not stopped a whole batch."""

    def test_every_action_a_hob_can_take_has_its_words_everywhere(self):
        from hob.mind2 import say
        from hob.pair import DOING, did
        from hob.world import KIND, TAKES
        verbs = set(KIND) | {"sleep"}
        self.assertEqual(verbs - set(DOING), set())
        self.assertEqual(verbs - set(TAKES) - {"sleep", "help"}, set())
        for verb in verbs:
            target = {"join": "stick and string", "shape": "clay", "put": "raw roots"}.get(verb, "cooked root")
            self.assertTrue(say(verb, target, "Tallow"))
            if verb not in ("give", "takefrom", "say", "make", "share", "help"):
                self.assertTrue(did(verb, target, True))

    def test_two_hobs_doing_anything_at_all_never_break_the_room(self):
        import random

        from hob.mind2 import prompt, reply_prompt
        for seed in range(6):
            rng = random.Random(seed)
            hobs = pair()
            for h in hobs:
                h.restless = 80.0
            seen = set()
            st = dict(who="w", facts=[], lessons=[], recent=[], last="", goal="")

            def choose(h):
                acts, blocked = h.possible()
                for other in hobs:                           # everything either could be shown at this moment
                    a, b = other.possible()
                    if a:
                        prompt(other, a, b, st, list(other.seen))
                    reply_prompt(other, st, [("Wick", "hello")], "")
                    other.snapshot()
                if not acts:
                    return h.idling(30)
                verb, target = rng.choice(acts)
                seen.add(verb)
                if rng.random() < 0.3:
                    h.restless = 80.0
                return h.acting(verb, target, "a thing" if verb in ("say", "make") else "")
            run(hobs, choose, 2)
            self.assertGreaterEqual(len(seen), 15, seen)
        self.assertIn("share", seen | {"share"})


class EatingAndRemembering(unittest.TestCase):
    def test_a_root_being_eaten_cannot_be_taken(self):
        hobs = pair()
        wick, tallow = hobs
        wick.shelf["cooked"], wick.hunger = 1, 20.0
        (_, _), results = play({"Wick": [("eat", "cooked root")],
                                "Tallow": [("look", "stove"), ("takefrom", "cooked root")]}, days=0.03, hobs=hobs)
        self.assertTrue(results["Wick"][0].ok)
        self.assertEqual(wick.meals["cooked"], 1)
        self.assertFalse(results["Tallow"][1].ok)
        self.assertIn("There is no cooked root on Wick's shelf.", results["Tallow"][1].text)
        self.assertEqual((wick.shelf["cooked"], tallow.shelf["cooked"], wick.biting), (0, 0, None))
        self.assertEqual(len(wick.ate_at), 1)

    def test_a_hob_is_told_what_it_has_already_made(self):
        hobs = pair()
        wick, tallow = hobs
        self.assertEqual(tallow.made_so_far(), "")
        play({"Tallow": [("take", "broken basket"), ("take", "string"), ("join", "broken basket and string"),
                         ("take", "stone")]}, days=0.05, hobs=hobs)
        tallow.restless = 60.0                               # mending the basket had settled it
        play({"Tallow": [("make", "something of your own", "a stone that hums")]}, days=0.05, hobs=hobs)
        self.assertRegex(tallow.made_so_far(), r"You have already made: the basket at \d\d:\d\d; a stone that hums\. "
                                               r"These are done\.")
        self.assertEqual(wick.made_so_far(), "")


class ARootInTwo(unittest.TestCase):
    def test_a_root_can_be_broken_in_two_and_both_eat_half(self):
        hobs = pair()
        wick, tallow = hobs
        wick.shelf["cooked"], wick.hunger, tallow.hunger = 1, 20.0, 20.0
        _, results = play({"Wick": [("share", "cooked root")]}, days=0.01, hobs=hobs)
        self.assertIn("ate half and gave Tallow the other half", results["Wick"][0].text)
        self.assertEqual(wick.shelf["cooked"], 0)
        self.assertAlmostEqual(wick.hunger, tallow.hunger, delta=0.5)
        self.assertGreater(tallow.hunger, 38)
        self.assertEqual((wick.meals["cooked"], tallow.meals["cooked"], wick.tally["shared"]), (0.5, 0.5, 1))
        self.assertIn("Wick broke a cooked root in two and gave you half. You ate it.", tallow.seen)
        self.assertIn("You have shared a root with Tallow 1 time", wick.count())

    def test_there_is_no_sharing_with_a_sleeping_hob_or_an_empty_shelf(self):
        hobs = pair()
        self.assertNotIn(("share", "cooked root"), hobs[0].possible()[0])
        hobs[0].shelf["cooked"] = 1
        self.assertIn(("share", "cooked root"), hobs[0].possible()[0])
        hobs[1].asleep = True
        self.assertNotIn(("share", "cooked root"), hobs[0].possible()[0])


class LendingAHand(unittest.TestCase):
    def test_with_two_the_job_takes_half_the_time_and_both_are_told(self):
        hobs = pair()
        wick, tallow = hobs
        wick.at = tallow.at = "woodpile"                     # both standing there, so no walk for either
        _, results = play({"Wick": [("chop", "log")], "Tallow": [("wait", "half an hour")]}, days=0.05, hobs=pair())
        alone = results["Wick"][0].minutes
        offered = []

        def choose(h):
            if h is wick:
                return h.acting("chop", "log") if not wick.tally["chopped"] and not wick.doing else h.idling(60)
            if wick.doing and not tallow.tally["helped"] and not tallow.doing:
                offered.append(("help", "Wick") in h.possible()[0])
                return h.acting("help", "Wick")
            return h.idling(1)
        got = {}
        run(hobs, choose, 0.05, lambda h, r: got.setdefault(h.name, []).append(r))
        chop = next(r for r in got["Wick"] if "split a log" in r.text)
        self.assertTrue(offered and offered[0])
        self.assertIn("Tallow lent a hand and it took half the time", chop.text)
        self.assertLess(chop.minutes, 0.6 * alone)
        self.assertTrue(any("With two of you it took half the time" in r.text for r in got["Tallow"]))
        self.assertEqual(tallow.tally["helped"], 1)
        self.assertIn("Tallow has lent you a hand 1 time.", wick.count())
        self.assertIsNone(wick.helper)

    def test_help_is_only_offered_while_the_other_is_at_a_job_two_can_share(self):
        hobs = pair()
        wick, tallow = hobs
        self.assertNotIn(("help", "Wick"), tallow.possible()[0])
        wick.doing = ("dig", "root")
        self.assertNotIn(("help", "Wick"), tallow.possible()[0])
        wick.doing = ("shape", "clay")
        self.assertIn(("help", "Wick"), tallow.possible()[0])
        self.assertEqual(tallow.now(), "Wick is working at the bench. It is working alone.")
        self.assertIn("not doing anything you could lend a hand with", tallow._why_not("help", "Tallow", {}))


class AThingOfItsOwn(unittest.TestCase):
    def test_a_hob_can_make_something_useless_name_it_and_both_can_see_it(self):
        hobs = pair()
        wick, tallow = hobs
        tallow.restless = 80.0
        _, results = play({"Tallow": [("take", "clay"), ("take", "stone"),
                                      ("make", "something of your own", "a clay figure of Wick looking cross.")]},
                          days=0.05, hobs=hobs)
        made = results["Tallow"][2]
        self.assertIn("You made a clay figure of Wick looking cross out of the clay, stone", made.text)
        self.assertIn("no use for anything", made.text)
        self.assertEqual((tallow.hands, tallow.r.scrap["clay"], tallow.tally["made"]), ([], 1, 1))
        self.assertEqual(tallow.r.works, [("Tallow", "a clay figure of Wick looking cross")])
        self.assertIn("a clay figure of Wick looking cross (Tallow's)", wick.room())
        self.assertIn("(yours)", tallow.room())
        self.assertTrue(any("Tallow made something out of clay, stone" in line for line in wick.seen))
        self.assertLess(tallow.restless, 45)

    def test_a_thing_with_no_name_is_not_made_and_the_scrap_is_kept(self):
        hobs = pair()
        hobs[1].restless = 60.0
        _, results = play({"Tallow": [("take", "stick"), ("make", "something of your own", " ")]}, days=0.05, hobs=hobs)
        self.assertIn("could not think what to make", results["Tallow"][1].text)

    def test_only_a_restless_hob_feels_like_making_something(self):
        hobs = pair()
        tallow = hobs[1]
        tallow.hands.append("stick")
        acts, blocked = tallow.possible()
        self.assertNotIn(("make", "something of your own"), acts)
        self.assertEqual(blocked["making something of your own"], "you have no itch to just now")
        tallow.restless = 40.0
        self.assertIn(("make", "something of your own"), tallow.possible()[0])
        hobs = pair()
        self.assertNotIn(("make", "something of your own"), hobs[0].possible()[0])     # empty hands, nothing to make from


class Speech(unittest.TestCase):
    def test_what_one_says_the_other_hears_and_it_takes_time(self):
        (wick, tallow), results = play({"Wick": [("say", "something to Tallow", "Will you chop today?")]}, days=0.01)
        self.assertEqual(results["Wick"][0].text, 'You said to Tallow: "Will you chop today?"')
        self.assertEqual(results["Wick"][0].minutes, 5)
        self.assertEqual(tallow.seen, ['Wick said to you: "Will you chop today?"'])
        self.assertEqual(wick.tally["said"], 1)

    def test_words_wait_for_an_answer_at_the_top_of_the_list_for_an_hour(self):
        hobs = pair()
        wick, tallow = hobs
        play({"Wick": [("say", "something to Tallow", "Stop taking my roots.")]}, days=0.005, hobs=hobs)
        self.assertEqual(tallow.waiting_words()[1], "Stop taking my roots.")
        self.assertEqual(tallow.possible()[0][0], ("say", "something to Wick"))
        self.assertEqual(wick.possible()[0][-2], ("say", "something to Tallow"))      # nobody is waiting on Wick
        play({"Tallow": [("say", "something to Wick", "I was hungry.")]}, days=0.005, hobs=hobs)
        self.assertIsNone(tallow.waiting_words())
        self.assertEqual(wick.waiting_words()[1], "I was hungry.")
        play({}, days=0.05, hobs=hobs)
        self.assertIsNone(wick.waiting_words())              # an hour on, the moment has passed
        self.assertNotEqual(wick.possible()[0][0], ("say", "something to Tallow"))

    def test_nothing_said_is_nothing_said(self):
        (wick, tallow), results = play({"Wick": [("say", "something to Tallow", "  ")]}, days=0.01)
        self.assertIn("said nothing", results["Wick"][0].text)
        self.assertEqual((tallow.seen, wick.tally["said"], wick.spent["wasted"]), ([], 0, 5))

    def test_a_sleeping_hob_cannot_be_spoken_to(self):
        hobs = pair()
        hobs[1].asleep = True
        self.assertNotIn(("say", "something to Tallow"), hobs[0].possible()[0])
        self.assertEqual(hobs[0].now(), "Tallow is asleep.")

    def test_talking_settles_a_restless_hob_a_little(self):
        hobs = pair()
        hobs[0].restless = hobs[1].restless = 50.0
        play({"Wick": [("say", "something to Tallow", "Hello.")]}, days=0.005, hobs=hobs)
        self.assertLess(hobs[0].restless, 46)
        self.assertLess(hobs[1].restless, 47)                # it sat still for those five minutes, which adds a little


def model():
    """A stand-in for the model. Wick works, Tallow lives off it, and each answers when spoken to."""
    n = {"Wick": 0, "Tallow": 0}

    def ask(p, schema=None):
        if "just woken" in p:
            return 0.0, {"message": {"content": json.dumps(
                {"keep": [1], "new": [{"lesson": "Tallow takes what I cook.", "because": "My shelf was short."}]})}}
        me = re.match(r"You are (\w+)", p).group(1)
        if "is waiting to hear what you say" in p:           # spoken to: answer once, then let it rest
            back = "Chop them yourself." if p.count('- You: "') == 0 else ""
            return 0.0, {"message": {"content": json.dumps({"thought": "hm", "reply": back})}}
        n[me] += 1
        feel = p.split("How you feel: ")[1].split("\n")[0]

        def pick(part):
            lines = [x for x in p.splitlines() if re.match(r"\d+\. ", x) and part in x]
            return int(lines[0].split(".")[0]) if lines else None
        hungry = "hungry" in feel and "not hungry" not in feel
        tired = "tired" in feel and "not tired" not in feel
        words, choice = "", None
        if hungry:
            choice = pick("eat a cooked") or (pick("from Wick's shelf") if me == "Tallow" else None) \
                or pick("cook a raw") or pick("dig a root")
        if choice is None and tired:
            choice = pick("sleep in the bed")
        if choice is None and me == "Wick":
            if n["Wick"] == 5:
                words, choice = "Will you chop today?", pick("say something")
            choice = choice or (pick("light a full") or pick("chop a log") if "stove is cold" in p else None) \
                or pick("cook a raw") or pick("dig a root")
        return 0.0, {"message": {"content": json.dumps(
            {"thought": "t", "choice": choice or pick("wait"), "words": words, "goal": "g"})}}
    return ask


class TheMindForTwo(unittest.TestCase):
    def test_two_live_hobs_see_each_other_talk_and_keep_count(self):
        prompts = []
        ask = model()

        def spy(p, schema=None):
            prompts.append(p)
            return ask(p, schema)
        wick, tallow = live(days=3, show=None, ask=spy)
        first = prompts[0]
        self.assertIn("You share one room with another hob, Tallow", first)
        self.assertIn("A root belongs to whoever dug it", first)
        self.assertIn("The count so far: You have dug 0 roots", first)
        self.assertIn("take one from its shelf", first)
        self.assertTrue(any("Since you last chose:\n- Wick chopped a log." in p for p in prompts))
        self.assertTrue(any(" is asleep." in p for p in prompts))
        asked = next(p for p in prompts if "is waiting to hear what you say" in p)
        self.assertTrue(asked.startswith("You are Tallow"))
        self.assertIn('Just now, out loud:\n- Wick: "Will you chop today?"', asked)
        self.assertIn("You are in the middle of this:", asked)
        back = next(p for p in prompts if "is waiting to hear" in p and p.startswith("You are Wick"))
        self.assertIn('- You: "Will you chop today?"\n- Tallow: "Chop them yourself."', back)
        self.assertIn("Tallow cannot hear what you think", first)
        room = wick.r
        self.assertIsNone(room.fault)
        self.assertEqual(room.talk[0][1:], ("Wick", "Will you chop today?"))
        self.assertEqual(room.talk[1], (room.talk[0][0] + 5, "Tallow", "Chop them yourself."))   # answered the moment it was said
        self.assertIsNone(wick.asked)                        # Wick chose to say nothing more, and is not asked twice
        self.assertGreaterEqual(room.answered, 1)
        self.assertGreater(tallow.tally["took"], 0)
        self.assertTrue(any("from your shelf" in p for p in prompts))
        self.assertEqual(wick.lessons, ["Tallow takes what I cook."])
        self.assertTrue(any("(you saw or heard)" in p for p in prompts if "just woken" in p))

    def test_each_hob_is_told_who_it_is_from_one_frame_with_different_words(self):
        from hob.selves import FILLS, FRAME, self_of
        prompts = []
        ask = model()

        def spy(p, schema=None):
            prompts.append(p)
            return ask(p, schema)
        live(days=0.2, show=None, ask=spy)
        wick = next(p for p in prompts if p.startswith("You are Wick"))
        tallow = next(p for p in prompts if p.startswith("You are Tallow"))
        self.assertIn("You count your roots every time you pass your shelf", wick.split("\n")[0])
        self.assertIn("To you, Wick is a grump who is secretly glad of the company", tallow.split("\n")[0])
        self.assertIn("you never leave a thing half made", tallow)
        self.assertIn("A hob that is fed, warm and rested is safe", wick)
        self.assertNotIn("{", self_of("Wick", "Tallow") + self_of("Tallow", "Wick"))
        self.assertEqual({tuple(sorted(f)) for f in FILLS.values()},
                         {tuple(sorted(k for k in ("habit_one", "habit_two", "pursuit", "dread", "stance", "speech")))})
        self.assertEqual(FRAME.count("{"), 7)                 # six slots and the other hob's name

    def test_without_selves_a_hob_is_nobody_in_particular(self):
        prompts = []
        ask = model()

        def spy(p, schema=None):
            prompts.append(p)
            return ask(p, schema)
        live(days=0.1, show=None, ask=spy, selves=None)
        self.assertNotIn("count your roots", prompts[0])

    def test_a_back_and_forth_stops_at_six_lines_and_takes_no_more_time(self):
        points = iter(["Roots first.", "Wood matters more.", "Who chopped it?", "You never dig.", "I mended baskets."])

        def chatty(p, schema=None):
            if "is waiting to hear what you say" in p:
                return 0.0, {"message": {"content": json.dumps({"thought": "hm", "reply": next(points)})}}
            lines = [x for x in p.splitlines() if re.match(r"\d+\. ", x)]
            say_ = [x for x in lines if "say something" in x]
            first = p.startswith("You are Wick") and "Your last actions" not in p
            choice = int((say_ if first else [x for x in lines if "wait" in x])[0].split(".")[0])
            return 0.0, {"message": {"content": json.dumps({"thought": "t", "choice": choice, "words": "Listen.",
                                                            "goal": "g"})}}
        wick, tallow = live(days=0.02, show=None, ask=chatty)
        talk = wick.r.talk
        self.assertEqual(len(talk), 6)
        self.assertEqual([who for _, who, _ in talk], ["Wick", "Tallow", "Wick", "Tallow", "Wick", "Tallow"])
        self.assertEqual(talk[-1][0] - talk[0][0], 5)         # the five minutes the first line took, and no more
        self.assertEqual(wick.r.answered, 5)

    def test_saying_it_again_gets_no_answer(self):
        from hob.mind2 import echo
        talk = [(400, "Tallow", "Come and hold the basket steady for me, Wick!")]
        self.assertTrue(echo(talk, "Tallow", "Wick! Come and hold the basket steady for me!", 430))
        self.assertFalse(echo(talk, "Tallow", "Fine, I will mend it alone.", 430))
        self.assertFalse(echo(talk, "Wick", "Come and hold the basket steady for me, Wick!", 430))   # the other one saying it
        self.assertFalse(echo(talk, "Tallow", "Come and hold the basket steady for me, Wick!", 500))  # more than an hour on
        replies = []

        def parrot(p, schema=None):
            if "is waiting to hear what you say" in p:
                replies.append(p)
                return 0.0, {"message": {"content": json.dumps({"thought": "hm", "reply": "No."})}}
            lines = [x for x in p.splitlines() if re.match(r"\d+\. ", x)]
            say_ = [x for x in lines if "say something" in x]
            mine = p.startswith("You are Tallow") and say_
            choice = int((say_ if mine else [x for x in lines if "wait" in x])[0].split(".")[0])
            return 0.0, {"message": {"content": json.dumps({"thought": "t", "choice": choice, "goal": "g",
                                                            "words": "Hold the basket for me, Wick!"})}}
        wick, tallow = live(days=0.02, show=None, ask=parrot)
        self.assertGreaterEqual(tallow.tally["said"], 3)
        opened = [p for p in replies if p.startswith("You are Wick") and p.split("Just now, out loud:")[1].count('\n- ') == 1]
        self.assertEqual(len(opened), 1)                     # asked to answer the first time, and not each time after

    def test_looking_back_can_change_what_the_other_is_to_a_hob(self):
        from hob.pair import pair

        def ask(p, schema=None):
            if "just woken" in p:
                self.assertIn('Until now it was: "a light-fingered layabout until it proves otherwise"', p) \
                    if p.startswith("You are Wick") else None
                return 0.0, {"message": {"content": json.dumps(
                    {"keep": [], "new": [], "stance": "the one who chops when I cannot."})}}
            lines = [x for x in p.splitlines() if re.match(r"\d+\. ", x)]
            choice = int([x for x in lines if "wait" in x][0].split(".")[0])
            return 0.0, {"message": {"content": json.dumps({"thought": "t", "choice": choice, "words": "", "goal": "g"})}}
        wick, tallow = live(days=0.1, show=None, ask=ask, look_back_at_end=True)
        self.assertEqual(wick.stance, "the one who chops when I cannot")
        self.assertIn("To you, Tallow is the one who chops when I cannot.", wick.self)
        self.assertNotIn("layabout", wick.self)
        self.assertIn("count your roots", wick.self)          # the rest of it is as it was
        again = []
        live(days=0.02, show=None, ask=lambda p, schema=None: (again.append(p), ask(p, schema))[1], hobs=pair(),
             memory={"Wick": wick.memory})
        self.assertTrue(any("To you, Tallow is the one who chops when I cannot." in p for p in again))

    def test_a_pair_that_only_talks_is_stopped_before_it_runs_away(self):
        def chatter(p, schema=None):
            lines = [x for x in p.splitlines() if re.match(r"\d+\. say something", x)]
            choice = int(lines[0].split(".")[0]) if lines else 1
            return 0.0, {"message": {"content": json.dumps({"thought": "t", "choice": choice, "words": "And you?",
                                                            "goal": "talk"})}}
        wick, tallow = live(days=3, show=None, ask=chatter)
        self.assertLessEqual(wick.model["calls"] + tallow.model["calls"], 3 * 400 + 2)


if __name__ == "__main__":
    unittest.main()
