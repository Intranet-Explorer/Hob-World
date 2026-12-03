# Decisions

Departures from SPEC-0 made while building, for review. Each one is open until it is accepted or undone.

## M2, the mind (1 December 2026)

- **It thinks after every action, and only then.** The spec's other wake-ups (a need crossing a stage, a room
  event mid-action) need watch speed and an interruptible action. At lab speed every action already ends in a
  thought, and room events are told in the result of the action they happened during.
- **"Say" speaks the thought.** The answer has no field for words, so the thought is what is said aloud.
- **"Say" is offered only for an hour after the visitor speaks** (decided 1 December). In a silent run it is never
  offered. In the first live day, with it always offered, Wick spoke to an empty room 56 times.
- **Two unusable answers in one thought cost five minutes.** The spec asks once more and stops there. The
  thought then fails like a wrong pick ("Your thoughts would not come together") and counts toward the three in
  a row that make a fault death.
- **A call that fails (timeout, Ollama down) counts as an unusable answer**, so a dead server ends the run as a
  fault instead of hanging it.
- **The last eight actions are in the prompt** (decided 1 December), one short line each with the time, oldest
  first, ahead of the full result of the latest. Section 8's "day" is the last dozen and belongs to M5. Lessons
  and routines are still M5.
- **Answers are capped at 300 tokens** (decided 1 December), up from M0's 200. All three unusable answers in the
  first M2 check were thoughts cut off at 200. In the rerun none were, and the longest answer was 217 tokens.

## After Wick's first day (1 December 2026)

Six changes from reading the transcript in `docs/runs/m2-day-one.md`. Each undoes or adds to SPEC-0.

- **Waiting is an action now. The spec said there would be none.** With its needs met Wick wanted to hold
  still and had no honest way to. It picked "choice 0" twice and looked at the stove seven times instead. A
  wait is half an hour, always on the list, and its result says nothing changed and it is hungrier. Rule 2
  still holds: a hob that only waits dies at 2.43 days, the same as the one that does nothing.
- **A join with no recipe leaves both things whole.** It used to turn them into an "odd thing". Wick joined
  its only axe to a string and could never chop again, in a world it was told nothing about. Trying things
  now costs time and nothing else. The failed pair is remembered.
- **Seven facts every hob knows open the prompt.** Wick found the woodpile empty, did not know two logs come
  each morning, and gave up on the axe. A creature that lives in a room knows how the room works. The facts
  cover logs, damp soil, cooked against raw, cold nights, time, two hands and the bench. What the scrap can
  become is still for it to find.
- **What it finds out is kept for good.** Looking at the basket, the clay and the string told Wick what each
  was for at about two in the morning. Eight actions later that was gone, and looking again said "nothing
  new". Now every description it has read, everything it has made and every join that failed stays in the
  prompt, and a thing it knows is not offered for looking again.
- **A notebook of ten lines.** The answer has an optional `note`. Blank ones and repeats are dropped and the
  eleventh pushes out the oldest. This is the smallest memory that is the hob's own. Lessons from the nightly
  reflection are still M5.
- **Waking time is counted by kind.** The summary said "working 99%, free 0%" for a day in which 46 of 102
  actions were picking things up and putting them down. It now lists food and fire, upkeep, making, looking,
  carrying, talking, waiting and wasted. Wasted is a mistake, an action it collapsed in the middle of, a root
  eaten on a full stomach, or a join tried a second time.

To watch on the rerun: the prompt now starts at about 420 words, roughly 140 more than before, and grows
with what Wick finds out. The last run averaged 4.15 seconds a thought.

## After three days (1 December 2026)

Three changes from `docs/runs/m2-three-days.md`.

- **The notebook is gone.** Wick wrote a note on almost every thought, each one a timestamped list of what it
  had. The last ten were near copies of "0 logs; stove cold; waiting for morning". A note asked for on every
  thought is a status line. Memory is now asked for once, on waking, as up to three lessons.
- **The stove no longer takes every piece it can.** Lighting loaded up to six pieces, twelve hours, whatever
  the hour. Wick lit it at 06:51 on day one and four more times in daylight, and had none left for the third
  night. It can now choose a small fire, and it is told that days are warm without one.
- **Restlessness. This is the first thing added to the hob and not to the room.** With the wait in, Wick
  waited 57 times in 150 thoughts and never touched the scrap corner. Survival fills about a third of a day
  and nothing asked anything of the rest. Restlessness is one feeling with one cure, something new. It is
  told in words like hunger is and it never harms.
  **Known limit:** the room holds a fixed number of new things. A hob that has looked at all of it and made
  all three tools stays restless with no cure. The scripted toolmaker ends ten days at 100. That needs an
  answer before a ten-day run means anything: more to make, a visitor, or work that settles it more.

## Everything has a home (2 December 2026)

From `docs/runs/m2-three-days-b.md`. Wick made a basket and a pot and then lost the good of both: it put the
basket down "to free my hands", forgot it was mended, and never cooked in the pot because it had left it by
the bench. Nearly half of what it did was carrying.

- **Tools stay in their places and are used there.** Nothing a hob uses is ever dropped somewhere at random.
  This takes the axe, the can and all three made things out of its hands for good. The two-hands limit now
  only bears on roots and scrap, which is all that is left to carry.
- **Roots have a shelf.** Before, a root put down lay wherever Wick stood. Cooked roots now go to the shelf
  by the stove and are eaten from there, which removes the pick-up before every meal.
- **Watering is one action.** Fetching, filling and returning the can were three choices that never differed.
- **A failed join leaves the list.** Wick tried the mended basket and the string four times with its own
  note that they would not hold in front of it.
- **The cap on an answer is 500 tokens.** Seven answers were cut off at 300. The model is local, so the only
  cost is time.

Carrying by the scripted hobs fell from about fifty actions in ten days to under ten.

## Before the first batch (2 December 2026)

From `docs/runs/m2-three-days-c.md`, the first run in which Wick made all three tools and used each one.

- **Watering soil that is still damp is wasted and the result says so.** Wick watered ten times in three days
  where three would do, about eight hours, because it felt like work and nothing told it otherwise. The room
  now says whether the soil is damp, drying out or dry. With more than six hours of damp left, watering does
  nothing for the roots and counts as wasted time.
- **On waking it rewrites its lessons, six at most.** It used to add three. After two nights it held six lines
  that were three ideas said twice. Now it is shown the old list and asked for the list it will keep. A blank
  rewrite changes nothing.
- **`python3 -m hob.batch` runs several live runs and writes one table.** Every run so far was a single sample
  at temperature 0.8, and three single runs cannot separate a change from luck.

## After batch 1: lessons must be earned (2 December 2026)

Batch 1 (`docs/runs/batch-1.md`): five of five alive, none weak, all made tools. The lessons were the weak
part. Several were false ("dig one root per day before it spoils", "water once every few hours") and nothing
ever removed them. The ten-day batch was dropped: with the room solved by day three it would only have
confirmed seven more days of chores and waiting.

- **Old lessons are kept by number or they go.** On waking the hob lists which of its lessons still hold.
  The rest are dropped. An answer that keeps nothing and adds nothing changes nothing.
- **A new lesson must say what taught it.** At most two each time, each with a "because" that points at
  something in the stretch. One with no reason is not kept.
- **Looking back shows more.** The hob now sees what every hob knows, every wasted action in full and marked
  as having come to nothing, and the sums of the stretch: what it ate, how long it waited, how many actions
  were wasted.
- **One more known fact:** roots do not spoil.

`docs/SPEC-1.md` is the draft for two hobs.

## Two hobs (2 December 2026)

Built to `docs/SPEC-1.md`, whose section 14 lists what changed in the building. For the code:

- **`hob/world.py` now splits the room from the hob.** `Room` holds the clock, the bed, the stove, the wood
  and the scrap. `World` is one hob and reads the room as its own. Every stretch of time is a generator that
  hands back after each minute. One hob alone runs its own to the end, and the three scripted one-hob runs
  come out the same to the last character as before the split.
- **`hob/pair.py` is the room for two.** It steps both hobs a minute at a time and asks each for its next
  action the moment the last one ends.
- **`hob/mind2.py` is the mind for two,** with its own batch table. `hob/mind.py` and the one-hob runs are
  untouched.

## The lab page (2 December 2026)

`python3 -m hob.watch` serves one page that reads the run logs and nothing else. It follows a run that is
going and replays any that is finished. It needs nothing installed.

- **It is a window.** It has no controls over the room and cannot write to a log. PetProject's page was the
  best part of that project and it did not make the hobs work.
- **A thought is logged when it is had,** not when the action ends, so the page shows what a hob has just
  decided while it is still doing it.
- **The page takes its light from the room.** It is pale by day and dark by night, and the stove glows only
  while it is lit, so a cold night shows at a glance.
- Logs written before this day hold less. The page shows what they have and leaves the thoughts blank.

## The lab page becomes a script (3 December 2026)

Watching pair-3 and pair-4 live, the room and the bars barely moved and the life was in what the two hobs
thought and said. The page had the dull part on top.

- **The script is the page.** Each beat is one hob's choice: what it said in full, or what it did, with its
  thought beside it and what came of it. Giving, taking, making and dying read as stage directions.
- **"Only between them"** keeps speech, giving, taking, making and lessons, and folds every stretch of chores
  between them into one line.
- **The room and the count are folded away** under one line. The two hobs' bars stay in a strip at the top.
