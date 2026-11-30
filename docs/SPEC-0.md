# Hob World: SPEC 0, one hob in the lab

28 November 2026, decisions added 29 November.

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
| Root bed | Grows roots. Six ready at the start, one more every third of a day | Watering once a day, or growth stops |
| Water pump | Fills the can | Nothing |
| Woodpile | Holds logs | Chopping with the axe to make firewood |
| Stove | Cooks roots, warms the room at night | Firewood, and lighting |
| Bed | Sleep | Nothing |
| Bench | Where things are joined or shaped | Materials |
| Scrap corner | Sticks, string, clay, stones, a broken basket | Nothing |

**The food chain.** Dig a root, chop wood, light the stove, cook, eat. A raw root can be eaten and is worth a
quarter of a cooked one. That keeps a struggling hob alive long enough to learn, and makes cooking worth the work.

**Improvement has to pay.** A mended basket carries four roots where hands carry one. A sharpened stick digs in
half the time. A clay pot cooks three roots on one fire. These are real numbers in the world, so a hob that makes
a tool gets its day back.

**Tuning target.** A competent hob covers its needs in about half its waking day. Milestone 1 proves that with a
scripted hob before any model is attached.

## 4. The body

Three needs, each a number from 0 to 100 that the engine updates continuously. The hob never sees the numbers. It
is told how it feels.

| Need | Falls | Restored by | At zero |
| --- | --- | --- | --- |
| Hunger | Full to empty in 1.5 world days | Cooked root +40, raw root +10 | Starving: weakness builds |
| Rest | Full to empty in 1.2 world days awake | Sleep, 8 world hours to refill | Collapses asleep where it stands |
| Warmth | Only at night with the stove out, empty in one night | A lit stove, or the bed for half the loss | Cold: weakness builds at half the rate |

**Weakness is the road to death.** It rises while hunger or warmth sits at zero and falls slowly once the cause
is fixed. It passes through three stages the hob feels and the page shows: weak (actions take half again as
long), failing (twice as long), collapsed (can only eat or drink what is within reach). A full world day of
starving kills. Cold can kill too, at half the rate.

A hob that does nothing dies in about two and a half world days. Raw roots alone do not hold: it would need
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

**What it returns.** A small JSON object, enforced by schema:

```
{
  "thought": "one or two sentences, private",
  "action": "chop",
  "target": "log",
  "with": "axe",
  "goal": "get a fire going before dark"
}
```

The goal is the hob's own and it carries between thoughts until the hob changes it. Nothing in the engine acts on
it. It is there so the next thought continues instead of starting over.

**Who it is.** One short paragraph of character, written as behaviour because that is what the Jev tests showed
works. Runs 1 to 5 use the same plain hob so the baseline is clean. Character as pressure comes in milestone 6.

## 6. Actions and results

Fifteen verbs. Each takes world time, and the engine works out which are possible before every thought.

| Verb | Example | Takes |
| --- | --- | --- |
| take, put | take the axe, put the roots in the basket | moments |
| dig | dig a root | 20 world minutes, 10 with a sharpened stick |
| water | water the bed | 15 minutes, needs a full can |
| fill | fill the can at the pump | 5 minutes |
| chop | chop a log | 30 minutes, makes 3 firewood |
| light | light the stove | 10 minutes, burns 1 firewood every 2 hours |
| cook | cook a root | 25 minutes on a lit stove |
| eat | eat a cooked root | 10 minutes |
| sleep | sleep in the bed | until rested, or until woken by a need |
| join | join the stick and the string | 30 minutes at the bench |
| shape | shape the clay, sharpen the stick | 40 minutes at the bench |
| look | look at the broken basket | 5 minutes, tells what it is and what it could become |
| say | say something to the visitor | moments |
| do | do the routine "supper" | runs its steps |

**What is deliberately missing.** There is no rest, wait, wander, watch or think. Looking at the same thing twice
returns "nothing new" and still costs five minutes. Sleeping when not tired fails.

**Only possible actions are offered,** each with its target. Alongside them the hob gets one line on what is out
of reach and why ("cooking: the stove is cold"). That line is how it finds the next step without being handed it.

**Results are specific.** "You chopped the log into three pieces of firewood." "The stove will not light: there
is no firewood in it." "You joined the stick and the string. It holds, but it does nothing yet." A failed action
costs its time.

**Making things.** Joining and shaping follow a small table of what the scrap can become: a mended basket, a
sharpened stick, a clay pot, a rake, a lid. Anything else joins into a harmless object with no use. The hob is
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

- **The model.** qwen3.8:27b through Ollama on the lab Mac, the same brain PetProject used, so results compare.
  Thinking mode off for ordinary thoughts, on for the night's reflection.
- **What we know.** In the last Jev round this model answered a 280-token choice in a median 1.7 seconds. A
  thought here returns a little more, so expect 2 to 4 seconds.
- **Watch speed.** One world hour is one real minute, so a world day is 24 minutes. Actions take 5 to 40 real
  seconds and a thought fits inside one.
- **Lab speed.** Time jumps straight to the end of the current action. Only the model's time is real. At about
  50 thoughts a world day, a ten-day run should take under an hour and five runs fit in an evening.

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
