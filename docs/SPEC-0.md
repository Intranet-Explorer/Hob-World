# Hob World: SPEC 0, one hob in the lab

28 November 2026. Decisions added 29 November. Revised 30 November after M0 and M1: section 15 lists what changed.

## 1. The question

Can one hob, run by a local model that picks every action itself, keep itself alive and then do something nobody
told it to?

This build exists to answer that and nothing else. It is a lab, not a house. If the answer is no, we find out in
days and the fault is in the brain, the pressure or the hardware. If it is yes, every later feature has something
alive to stand on.

The pass bar, set before any code:

1. **Survives.** The hob lives ten world days with no help, in at least four of five fresh runs.
2. **Goes beyond eating.** Once fed, it does something no prompt asked for, in at least three of five runs.
   Section 11 says how that is counted.
3. **Learns.** Feeding itself costs fewer thoughts on days 8 to 10 than on days 1 to 3.

## 2. Rules carried from PetProject

Five rules the engine may not break. Each one is a mistake PetProject made and measured.

1. **The body never decides.** It walks, carries out one action, and replays a routine the hob already worked
   out. Every choice is the model's.
2. **Doing nothing costs something.** No free rest, no free looking around. Idle time drains the body like any
   other time.
3. **When the hob is passive, change the world.** Never script the behaviour into the body to make the page look
   busy.
4. **Every action gets an honest result.** The world says what happened or exactly why it failed, and the hob
   sees it at its next thought.
5. **Nothing is added until hob one passes.** No second hob, no art, no sound, no new system.

## 3. The lab

One room, held as plain data. No map, no pathfinding. Things are near or far, and moving between them takes time.

| Thing | What it does | What it needs |
| --- | --- | --- |
| Root bed | Grows roots. Six ready at the start, one more every third of a day, eight at most | Watering once a day, or growth stops |
| Water pump | Fills the can | Nothing |
| Woodpile | Holds logs. Six at the start, two more left each morning | Chopping with the axe to make firewood |
| Stove | Cooks roots, warms the room at night. Lighting it loads up to six pieces, which burn twelve hours | Firewood, and lighting |
| Bed | Sleep | Nothing |
| Bench | Where things are joined or shaped | Materials |
| Scrap corner | Sticks, string, clay, stones, a broken basket | Nothing |

**The food chain.** Dig a root, chop wood, light the stove, cook, eat. A raw root can be eaten and is worth a
quarter of a cooked one. That keeps a struggling hob alive long enough to learn, and makes cooking worth the work.

**Improvement has to pay.** A mended basket is slung on the back and carries four roots where hands carry one. A
sharpened stick digs in half the time. A clay pot, held or left by the stove, cooks three roots in the time one
takes. These are real numbers in the world. In M1 a scripted hob with all three worked 28% of its waking time
against 34% without them, about an hour a day back.

**Tuning target.** A competent hob covers its needs in about a third of its waking day. M1 measured 34% for a
scripted hob that never wastes a step, which leaves a real mind room to make mistakes.

## 4. The body

Three needs, each a number from 0 to 100 that the engine updates continuously. The hob never sees the numbers. It
is told how it feels.

| Need | Falls | Restored by | At zero |
| --- | --- | --- | --- |
| Hunger | Full to empty in 1.5 world days | Cooked root +40, raw root +10 | Starving: weakness builds |
| Rest | Full to empty in 1.2 world days awake | Sleep, 8 world hours to refill | Collapses asleep where it stands |
| Warmth | Only at night with the stove out, empty in 200 minutes | A lit stove, or the bed for half the loss | Cold: weakness builds at half the rate |

**Weakness is the road to death.** It rises while hunger or warmth sits at zero. It only mends during sleep in a
warm room, about a fifth of the way back per night. It passes through three stages the hob feels and the page shows: weak (actions take half again as
long), failing (twice as long), collapsed (can only eat or drink what is within reach). A full world day of
starving kills. Cold kills too, at half the rate: in M1 a fed hob that never lit a fire and never went to bed
died of cold in about fifteen days. That is longer than a ten-day run, so within a run cold shows up as bad
sleep, slower mending and a shorter road to death once hunger joins it. In bed with no fire it lives, and sleeps badly: rest comes back at half speed
in a cold room.

A hob that does nothing dies in about two and a half world days (2.43 in M1). Raw roots alone do not hold: it would need
almost seven a day and the bed grows three, so the bed is stripped inside two days. Cooked, it needs fewer than
two a day.

**Every death has a cause on record.** The log separates the hob's own deaths from faults: the model returned
junk three times running, or the engine offered no possible action. Fault deaths do not count for or against the
pass bar and each one is a bug to fix.

## 5. The mind

One model call is one thought, and one thought picks one action.

**When it thinks.** Only when something calls for it:

- its current action finished or failed
- a need crossed into a new stage (hungry, starving, cold, exhausted)
- something happened in the room (the fire went out, a root ripened, the visitor spoke or changed something)
- a routine it was running hit a step that failed

While a thought is in flight the body keeps doing what it was doing. The world never waits for the model.

**What it is told.** Plain words, short, about 300 tokens:

- how its body feels, worst first ("your stomach has been empty since last night and your hands are slow")
- what it is holding and what is in the room, with states ("the stove is cold, there are two logs but no
  firewood")
- what it just did and what came of it
- the goal it set itself, if any
- up to five memories that bear on this moment
- the routines it knows, by name
- the actions possible right now

**What it returns.** The possible actions are numbered, and the answer is a small JSON object, enforced by
schema, that names one by its number:

```
{
  "thought": "one or two sentences, private",
  "choice": 4,
  "goal": "get a fire going before dark"
}
```

M0 showed why. Asked for a verb and a target, the model was right about what it wanted and loose about how it
wrote it ("sleep in the bed" where "sleep" was expected). A number cannot be misread.

The goal is the hob's own and it carries between thoughts until the hob changes it. Nothing in the engine acts on
it. It is there so the next thought continues instead of starting over.

**Who it is.** One short paragraph of character, written as behaviour because that is what the Jev tests showed
works. Runs 1 to 5 use the same plain hob so the baseline is clean. Character as pressure comes in milestone 6.

## 6. Actions and results

Fifteen verbs. Each takes world time, and the engine works out which are possible before every thought. Going
from one part of the room to another adds five minutes. Times are as tuned in M1.

| Verb | Example | Takes |
| --- | --- | --- |
| take, put | take the axe, put the roots in the basket | moments |
| dig | dig a root | 40 world minutes, 20 with a sharpened stick |
| water | water the bed | 30 minutes, needs a full can |
| fill | fill the can at the pump | 10 minutes |
| chop | chop a log | 45 minutes, makes 3 firewood |
| light | light the stove | 15 minutes, loads up to 6 firewood, each burns 2 hours |
| cook | cook a root | 45 minutes on a lit stove |
| eat | eat a cooked root | 15 minutes |
| sleep | sleep in the bed | until rested, or until woken by a need |
| join | join the stick and the string | 30 minutes at the bench |
| shape | shape the clay, sharpen the stick | 40 minutes at the bench |
| look | look at the broken basket | 5 minutes, tells what it is and what it could become |
| say | say something to the visitor | moments |
| do | do the routine "supper" | runs its steps |

**What is deliberately missing.** There is no rest, wander, watch or think. There is a wait, added after the
first live day (section 15): half an hour passes, and it costs what half an hour costs. A thing already looked
at is not offered again, because what it said stays in the prompt. Sleeping when not tired fails.

**Only possible actions are offered,** each with its target. Alongside them the hob gets one line on what is out
of reach and why ("cooking: the stove is cold"). That line is how it finds the next step without being handed it.

**A wrong pick is a failed action, not a fault.** If the answer names something that is not possible, the world
says why and five minutes are gone. Only an answer that is not valid JSON is asked again, once.

**Results are specific.** "You chopped the log into three pieces of firewood." "The stove will not light: there
is no firewood in it." "You tried to join the stick and the string. They would not hold together. You still have both." A failed action
costs its time.

**Friction is said out loud.** The world tells the hob what its limits cost it: "You can only carry one root in
your hands, so the rest stay in the ground." "It was slow work with bare hands." "You could only cook the one at
a time." "You were not hungry and it did you little good." In M0 the model never once looked at the scrap corner,
because nothing gave it a reason to. A tool should answer a problem the hob has already felt.

**Making things.** Joining and shaping follow a small table of what the scrap can become: a mended basket, a
sharpened stick and a clay pot. Anything else joins into a harmless object with no use. The hob is
never told the table. It finds out by looking and trying.

## 7. Routines

A routine is a run of actions the hob has already done successfully, saved under a name it chose, that the body
can replay without the model.

PetProject found that asking the model for a long plan gets two steps back however many are allowed. So the hob
is never asked to plan ahead. It acts one step at a time, and what worked can be kept.

- **Offered, not imposed.** When a run of actions ends in a need being met (it ate, it got warm), the next
  thought includes: "that worked. Keep it as a routine?" The hob names it or declines.
- **Run as one action.** "do supper" replays the steps. No model calls while it runs.
- **Breaks loudly.** If a step fails (no firewood left), the routine stops, the hob is told which step and why,
  and it thinks.
- **The hob's to change.** It can save a better version over an old one or drop one.

This is the learning the pass bar measures. A hob that has a working "supper" spends one thought on a meal that
took eight on day one, and the thoughts it saved go to something else.

## 8. Memory

Three small stores, all plain text in the hob's own words.

- **The day.** The last dozen actions and results, always in the prompt in short form.
- **Lessons.** One-line facts the hob chose to keep ("raw roots barely help", "the fire dies by morning if I only
  use two"). At most five are pulled into a thought, picked by simple word overlap with the current situation.
  No embeddings in this build.
- **The night.** Before sleep the hob gets one longer thought: what happened today, what to keep as a lesson,
  what it wants tomorrow. Tomorrow's first thought opens with that.

Nothing is written to memory by the engine on the hob's behalf, except the record of what it did.

## 9. Time and the thought budget

The brain is sized first this time. Milestone 0 is a measurement, and the numbers below are estimates until it is
done.

- **The model.** `qwen3.8:27b-mlx` through Ollama on the lab Mac.
  Thinking mode off for ordinary thoughts, on for the night's reflection.
- **What M0 measured.** 200 thoughts: 2.57 seconds at the median, 3.01 at the 90th percentile, 6.24 at worst.
  About 23 thoughts a minute. One answer in 200 was not valid JSON.
- **Watch speed.** One world hour is one real minute, so a world day is 24 minutes. Actions take 5 to 40 real
  seconds and a thought fits inside one.
- **Lab speed.** Time jumps straight to the end of the current action. Only the model's time is real. At about
  50 thoughts a world day, a ten-day run takes about 21 minutes and a batch of five under two hours.

If the measurement comes in much worse than this, the answer is a smaller prompt or a second machine, decided
then. The world does not get a thought ration bolted on afterwards.

## 10. The lab page

One plain page in the browser. No sprites, no sound.

- **Left: the stream.** Each thought in the hob's words, the action it chose, and the world's answer, newest at
  the bottom. This is the thing to watch.
- **Right: the body.** Three bars for hunger, rest and warmth, the weakness stage, what it is holding, its goal,
  its routines and its lessons.
- **Top: the run.** World day and hour, run number, speed switch (watch or lab), and the scoreboard so far.
- **Bottom: the visitor.** A box to say something to the hob, and a few switches to change its world: take the
  roots away, put the fire out, break the axe, add something to the scrap corner.

The switches are how we test whether it adapts, and each use is written to the log so a run that was interfered
with is never counted as unaided.

## 11. The scoreboard

Every thought, action and result goes into one SQLite file per run, written by the engine and never by the hob.
The numbers below come straight from it.

| Number | What it tells us | Pass bar |
| --- | --- | --- |
| Days survived | Whether the brain can keep a body alive | 10, in 4 of 5 runs |
| Free-time acts | Actions outside the food, warmth and sleep chain: looking at scrap, joining, shaping, talking unprompted | At least one made thing or kept tool, in 3 of 5 runs |
| Thoughts per meal | Whether routines are taking over | Lower on days 8 to 10 than days 1 to 3 |
| Failed actions, and what came next | Whether it reads results. A different action after a failure is good, the same one again is not | Reported, no bar yet |
| Repeats | The same action on the same target three times running with no change | Reported, no bar yet |
| Lost time | Share of the day spent on failed or useless actions. This replaces PetProject's idle share | Reported, no bar yet |
| Fault deaths | Deaths caused by the engine or bad model output | Zero before any run counts |

Each batch of five runs ends with a one-page report built from these numbers, with the hob's own words quoted
where they explain a number. A change to the prompt or the world only counts if a fresh batch moves a number.

## 12. Deliberately out

- A second hob, ownership, trade, talk between hobs
- Sprites, the pixel house, sound, music
- Lineage, eggs, ageing, generations
- Weather beyond day and cold night
- The big parts and materials grammar. The scrap corner is a dozen items on purpose
- Personality sheets and trait draws. One plain hob until milestone 6
- Any code from PetProject's engine. The view and the data come back later, piece by piece, when a living hob
  needs them

## 13. Build order

Seven milestones. Each ends in a check, and the next one does not start until it passes.

1. **M0, the measurement.** A script sends 200 thought-shaped prompts to qwen3.8:27b on the lab Mac and reports
   seconds per thought and how often the JSON comes back valid. Check: the numbers are written down and section
   9 is corrected to match.
2. **M1, the world and the body, no model.** The room, the needs, the fifteen verbs, the log. Two scripted hobs
   run through it. Check: the one that does nothing dies near day 2.5, and the one that follows the food chain
   perfectly lives ten days with about half its waking time free.
3. **M2, the mind.** The thought loop, the prompt, the schema, results fed back. Check: one live hob runs a full
   world day with no fault and every action in the log was chosen by the model.
4. **M3, the lab page.** The stream, the body, the run bar, the visitor's box and switches. Check: you can watch
   a hob for ten minutes and follow what it is doing and why.
5. **M4, the first batch.** Five ten-day runs at lab speed and the report. Check: the pass bar's first line,
   survival. This is the first real answer.
6. **M5, routines and memory.** Saved routines, lessons, the night's reflection. Check: the second and third
   lines of the pass bar, on a fresh batch of five.
7. **M6, character as pressure.** One trait written as a need that builds until acted on (restless unless making
   something). Check: across five runs each, the hob with the pressure makes measurably more things than the
   plain hob.

M0 to M4 is the part that tells us whether the idea holds. If M4 fails, we stop and fix the brain or the pressure
before writing anything in M5.

**How it is built.** Python, one process, asyncio, SQLite for the log, a small web server and one HTML page. No
framework and no build step. Specs live in the repo beside the code.

## 14. Decisions

Settled on 29 November:

- **Cold can kill.** Warmth works as written in section 4: weakness builds at half the rate of hunger, and it
  can end a hob.
- **Raw food stays** at a quarter of a cooked root. M1's scripted hobs will show if the number needs moving.
- **The counted runs are silent.** The visitor does not speak or touch the switches in a batch of five. Talking
  to the hob happens in separate runs.
- **The lab Mac runs it.** M0 is measured there.
- **The hob is called Wick.** Its first real problem is keeping a fire lit.

## 15. What changed after M0 and M1

M0 (30 November, 200 thoughts on the lab Mac) and M1 (the world built and run with scripted hobs) moved these:

- **Numbered choices** replace verb and target in the answer (section 5).
- **A wrong pick fails honestly** and costs five minutes. It is not a fault (section 6).
- **Friction is said out loud** in results, so tools answer felt problems (section 6).
- **Wasted eating says so** (section 6).
- **Times roughly doubled** so that a perfect hob works about a third of its day (sections 3 and 6).
- **The stove takes a load.** Lighting loads up to six pieces and wood left beside it is not burned. Without
  this a lit stove ate every piece of firewood in the room (section 3).
- **Two logs arrive each morning.** That is exactly one night's fire, so wood has to be managed (section 3).
- **The basket is worn, not held,** and the pot works from beside the stove. With only two hands, three tools
  left no way to hold an axe (section 3).
- **Weakness mends only in warm sleep,** which is what makes the fire matter beyond cooking (section 4).
- **Three things can be made,** not five. The rake and the lid had no use yet (section 6).

M1's checks, all passing in `tests/test_m1.py`:

| Hob | Result |
| --- | --- |
| Does nothing | Dies of hunger at 2.43 world days |
| Eats only raw roots | Dies of hunger inside ten days |
| Fed, but never lights a fire or goes to bed | Dies of cold at about fifteen days |
| Follows the food chain | Alive at ten days, working 34% of its waking time, never weak |
| The same, after making all three tools | Alive at ten days, working 28% |

## 16. What changed after Wick's first day

The first live day (1 December, 102 thoughts, `docs/runs/m2-day-one.md`) kept Wick alive and fed. It also showed
six places where the world was working against it. The reasons are in `docs/DECISIONS.md`.

- **Waiting is an action.** Half an hour, always offered, and the result says it bought nothing (section 6).
- **A join that does not hold breaks nothing.** Both things stay in hand and only the time is lost. There is
  no "odd thing" any more (section 6).
- **The prompt opens with what every hob knows:** seven plain facts about the room. No recipes (section 5).
- **What it finds out stays found out.** Anything looked at, made, or tried and failed is listed in every
  prompt from then on, and is not offered for looking again (sections 5 and 8).
- **A notebook.** The answer could carry one short note, with the last ten in every prompt. Taken out again
  after the three-day run (section 17).
- **The scoreboard counts waking time by kind:** food and fire, upkeep, making, looking, carrying, talking,
  waiting, wasted. "Working" and "free" meant nothing for a live mind (section 10).

Routines and the nightly reflection are still M5.

## 17. What changed after three days

The three-day run (1 December, 150 thoughts, `docs/runs/m2-three-days.md`) kept Wick alive with no mistakes. It
also waited through half its waking time, made nothing, burned its wood by day and froze on the third night.

- **Two sizes of fire.** A small one takes three pieces and burns six hours. A full one takes six and burns
  twelve. The prompt says the room is warm by day without one (sections 3 and 5).
- **Looking back replaces the notebook.** On waking from two hours of sleep or more, with ten actions or more
  behind it, the hob is asked once what that stretch taught it. It may add three lessons. Nine are kept and
  shown in every prompt. The call costs no world time (section 8, brought forward from M5).
- **Restlessness, a fourth feeling.** It rises while the hob waits (eight hours of waiting fills it) and falls
  slowly while it works. Something new takes a piece off at once: a first look 20, a first try at joining 30,
  a first thing made 60. It is felt from 35 and felt hard from 70. It never weakens the hob (section 4).

## 18. Everything has a home

The second three-day run (1 December, `docs/runs/m2-three-days-b.md`) was the first in which Wick made things
unasked: the basket on day one and the clay pot on day three. It then took the basket off, left the pot by the
bench where it did nothing, and spent 97 of its 213 actions picking things up and putting them down.

- **Tools are used where they live.** The axe hangs by the woodpile and the watering can stands at the pump.
  Chopping and watering need one free hand and nothing else. Filling the can is part of watering (45 minutes).
- **What it makes goes to its place at once.** The basket stays on its back, the pot sits on the stove, the
  sharp stick leans by the root bed. None of them can be put down or carried off.
- **A shelf by the stove.** Roots it is not carrying keep there. Cooked roots go to the shelf and are eaten
  from it.
- **Only roots and scrap are ever in its hands.** Scrap put down goes back to the scrap corner.
- **A join that failed is not offered again.**
- **Answers are capped at 500 tokens.**

This replaces "the basket is worn, not held, and the pot works from beside the stove" in section 15, and the
tool handling in sections 3 and 6.

## 19. Before the first batch

- **The soil is damp, drying out or dry,** and the room says which. Watering with more than six hours of damp
  left does nothing and is counted as wasted (sections 3 and 6).
- **Lessons are rewritten on waking,** six at most, in place of three added each time (section 8).
- **A batch runner,** `python3 -m hob.batch --runs 5 --days 3`, writes each run to its own log and one
  `BATCH.md` comparing them (section 10).
