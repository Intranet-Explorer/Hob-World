# The overnight loop

Night of 6 to 7 December 2026. The goal: hobs that are interesting to watch. This file is the night's memory: what
was tried, what happened, kept or reverted, what is next. Newest cycle at the bottom.

## Where it started

Two hobs, one room, survival chores. Read before starting: SPEC-1, DECISIONS, trials-1, and in PetProject
FINDINGS.md, docs/JEV.md and docs/LESSONS.md (on its `final` branch).

What the transcripts show:
- Every line is about the body: hunger, the stove, logs. Speech is survival reports or insults ("grumpy lumpy
  potato", "skittish thief"), not villagers.
- Nothing lasts. No work takes longer than an hour, nothing made has a use, so nothing carries from day to day.
- The two hobs act alike. The six-slot self changed how they talk, not what they do.
- One room means every act is seen by the other and there is nothing to hide, go to, or find.
- Jev (PetProject) said: behaviour lines move a model, motives do not; a model given only small passive options
  picks the smallest one whatever its sheet says. Hob World's own lesson: stakes make the model act.

## The plan

Build a village beside the old code (`hob/village.py` for the world, `hob/folk.py` for minds and the run) instead
of patching the one-room pair:
- Four hobs with behaviour, not motive: a builder, a talker, a lone wolf, a thief. Each with a want and a secret.
- Places with travel time: the Hollow (home, hearth, a chest each), the Garden, the Woods, the Stream, the old
  Mill with the Almanac, and a far bank only a bridge reaches.
- Projects that take days, have real effects and can be worked by anyone: a fish trap, a fence, a smokehouse,
  a bridge, a lockbox. Materials must be gathered and carried to them.
- Ownership and theft: chests in the Hollow, seen only by who is there. A lockbox stops it.
- Talk only with who is in the same place, overheard by anyone there. So gossip carries news.
- The Almanac looks things up on Wikipedia; reading how a thing is made teaches the recipe.
- A look back each morning rewrites opinions of each hob, lessons and the day's plan.

## Cycles

### Cycle 1: the village (kept)

Built `hob/village.py`, `hob/folk.py` and `hob/almanac.py` beside the old code. Four hobs, six places, five
projects, chests, a secret cache, talk heard by whoever is there, a look back each morning.

Run v1 (`docs/runs/village-v1/run.txt`, four world hours before I stopped it to speed things up): more happened
in the first hour than in any earlier transcript. Pip took from Wick's chest at 06:00, in front of Wick and
Tallow. Wick answered by starting a lockbox, then took its two nails back from Pip's chest to finish it.
Tallow told Wick what Pip had done, then helped build the lockbox to be the one who helped. Moss went off
alone, started a fish trap and said eleven words to Pip. Pip started the bridge so it could get at the honey
and tried to charm Moss into doing the work. The four did different things, not only said them.

What was wrong:
- Pip stole in front of witnesses every time; its thought said "he won't notice". Nothing told it who was
  watching. Now every "take from X's chest" option says who is watching.
- Give took the most plentiful thing when the words were empty, so Pip meant to give a berry and gave a root.
  Give is now one option per thing carried.
- Too many five-minute chores (put wood in, pick up, deposit): a world day took an hour. Work now puts in the
  materials you carry; gathering is two hours for twice as much.
- Calls took 9 to 11 s at 2,000 prompt tokens. The shared rules now come first, so the model server can
  reuse them, the thought is one sentence and the plan is only rewritten when it changes: 7 s.
- Wick said it had no stone while its chest held two: the reply prompt did not show the chest. Now it does.
- A hob at home now notices what is missing from its chest even if nobody saw the theft.
