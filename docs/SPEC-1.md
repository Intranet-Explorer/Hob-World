# SPEC 1: two hobs in one room

2 December 2026. Agreed, and built as far as S2. Section 14 says what changed in the building.

SPEC 0 asked whether one hob, with a model choosing every action, could stay alive and do something
nobody asked for. Batch 1 says yes: five runs of three days, five alive, none ever weak, all five made
tools. It also showed the limit. The room is solved by day three and Wick waits through 44% of its waking
time. One hob has nobody to talk to, nothing to share and nothing to lose to anyone.

SPEC 1 adds one hob and only what a second hob forces: a shared room, food that belongs to someone,
sight of each other, and speech. No traits, no relationships, no trade system.

## 1. The question

With two hobs in one room and food that belongs to whoever got it, do they deal with each other at all?
That means talk that gets an answer, giving, taking, or one leaning on the other's work. Any of those is
a result, and so is neither of them bothering.

## 2. The rules from SPEC 0 still hold

The body never decides. Doing nothing costs. When a hob is passive, change the world and not the hob.
Every action gets an honest result. Nothing is added until this passes.

## 3. The room

One room. Wick and a second hob, Tallow.

Shared, one of each: the root bed, the stove, the woodpile, the pump, the bench, the scrap corner.

One each: a bed to sleep in and a shelf by the stove.

The room gives twice what it gave one hob: four logs each morning, and a root ripens every four hours
while the soil is damp. Two hobs who each do their part live as well as one did alone.

## 4. Whose is what

**Food belongs to whoever dug it.** A root Wick digs is Wick's, raw or cooked, in its hands or on its
shelf. This is the only thing in the room that is owned.

**Everything else is the room's.** Firewood by the stove burns for both. A fire warms both. The pot and
the sharp stick stay where they live and either hob may use them. A basket is on the back of the hob
that mended it and stays there.

So one hob can chop all the wood while the other sleeps warm. Nothing stops that. The world reports it.

## 5. Giving and taking

Two new actions, both about food:

- **Give** a root from your shelf or your hands to the other. It becomes theirs.
- **Take** a root from the other's shelf. It becomes yours. Nothing prevents it.

A take is seen if the owner is awake. If the owner is asleep it finds the shelf short when it wakes and
is told a root is gone, not who took it. With two hobs it can work that out.

There is no trade action. A trade is two gives, and whether the second one comes is up to the hob.

## 6. Time

One clock. Each action takes the minutes it takes, as now. When a hob finishes an action it thinks and
picks the next one. Thinking takes no world time. The world then moves to whichever hob finishes next.

So no hob ever stands idle because the model is busy with the other one. One model call runs at a time
and the room does not notice.

The stove cooks for one hob at a time. If it is in use, cooking is out of reach and the reason says who
has it.

## 7. What one hob knows of the other

Each prompt adds three things:

- **Now:** where the other is and what it is doing. "Tallow is at the woodpile, chopping."
- **Since you last chose:** what the other did where you could see it, while you were awake.
- **The count:** a plain tally the world keeps for each hob. Roots given to you, roots taken from you,
  roots you gave, roots you took, and how many logs each of you has chopped and fires each has lit.

The count is arithmetic. There is no trust score and no mood toward the other. What a hob makes of the
numbers is its own business, and its lessons on waking may be about the other hob.

## 8. Speech

**Say something to the other** is always offered while the other is awake. The answer carries the words.
It takes a minute.

The other hears it at its next thought: "Wick said to you: ...". It does not have to answer.

Talking or being talked to takes a little off restlessness. That gives restlessness a cure that does not
run out, which the one-hob room lacked.

## 9. Death

If one dies the run goes on. The other is told, keeps its own food, and the dead hob's shelf is the
room's.

## 10. What is left out, on purpose

Different characters. Both hobs are the same model with the same prompt and a different name. Any
difference between them comes from what happens to them. Character is still M6.

Also out: fighting, locks, hiding food, private rooms, more than two hobs, the visitor.

## 11. How it is judged

Batches of five runs, three world days each. About 300 model calls a run, so roughly half an hour a run.

It passes if:

- both hobs are alive at the end in 4 of 5 runs,
- one speaks and the other answers in 4 of 5,
- food is given or taken at least once in 3 of 5.

Reported as well, with no bar set: how the chores split between them, whether one carried the other, and
how long each waited.

## 12. Build order

- **S1. The room for two, no model.** Two scripted hobs share it. Two steady ones must both live ten
  days. A scripted one that takes and never works must be able to starve the other, or taking has no
  teeth.
- **S2. The mind for two.** Sight of the other, the count, speech, give and take. One live three-day run.
- **S3. Batch 2.** Five runs against section 11.

## 13. Settled

1. Taking from the other's shelf is allowed and nothing prevents it.
2. Firewood and warmth are the room's, so one hob can live off the other's chopping.
3. The second hob is Tallow.

## 14. What changed in the building

- **Taking costs work, not life.** Section 12 said a scripted hob that takes and never works must be able to
  starve the other. It cannot. The room gives enough for two, so the worker digs and chops for both and lives:
  34 roots dug against 17, and 40% of its waking time on food and fire against 22%. The taker lives ten days
  without digging once. Taking has teeth. They bite the worker's time.
- **If the other gets there first, the action fails and says so.** Two hobs can start for the last root at
  once. The one that finishes second is told it could no longer be done, and why.
- **A hob that cannot get up can be fed.** A root given to it goes into its hands and it can eat it there.
- **Saying something takes five minutes,** not one, and nothing said costs the five minutes and counts as
  wasted. A run is stopped as a fault past 400 model calls a world day, so a pair that only talks cannot run
  away with the machine.
- **There is one broken basket,** so one basket between them. The pot and the sharp stick serve both.
- **Looking back includes the other.** What a hob saw or heard of the other is in the stretch it looks back
  over, with the count, so a lesson can be about the other hob.

## 15. After the first live pair

`docs/runs/pair-1/` is the first live run: three days, both alive. Wick dug 19 roots and Tallow 6. Tallow took
from Wick's shelf five times with Wick watching, Wick gave once to keep the peace, and later ate a root it did
not need so that Tallow could not have it. Both called it stealing in their lessons. The room never uses the
word.

One line was spoken in three days and it got no answer. Wick never told Tallow to stop.

- **Words wait for an answer.** What the other said stays in the prompt, just above the choices, marked as
  unanswered, for an hour or until the hob says something back. While it waits, saying something is first on
  the list.
- **Two facts added.** The other cannot hear what you think. Saying something is the only way to agree who
  does what, ask, offer or object.
- **"Answered" now means** a hob spoke while the other's words were still waiting on it.

## 16. A self for each hob

`docs/runs/pair-2/`: the speech fix worked when they spoke, and they spoke four times in three days. A request
for a root was answered with a root. Otherwise both spent the run in what they called conserving energy, in a
room that gives them no reason to deal with each other and with nothing in them but needs.

Section 10 left character out. This puts a small one in, and it is the same for every hob in form:

> You {habit}, and you {habit}. What you care about most is {pursuit}. You cannot stand {dread}. To you,
> {other} is {stance}. When you talk, you {speech}.

- **One frame, six slots.** Each slot is a kind of thing that moved choices when it was measured in the Jev
  rounds: habits written as what a hob does, a pursuit, a thing it cannot stand, what the other is to it, how
  it talks. No adjectives about its nature. The words are in `hob/selves.py`.
- **Wick** counts its roots and grumbles, wants the fullest shelf in the room, cannot stand being taken from,
  and takes Tallow for a light-fingered layabout.
- **Tallow** picks things up to see what they could become and says its ideas out loud, wants to make
  something nobody has made, cannot stand a quiet room, and takes Wick for a grump who is glad of the company.
- **The opening is calmer.** Dying is still true. It now also says a hob that is fed, warm and rested is safe,
  that its time is its own, and that sitting still stores nothing.
- **`--plain` runs them with no selves,** so the two can be compared.

Not yet known: whether six slots move this model at all against the pull of staying alive.

## 17. After two runs with selves

`docs/runs/pair-3/` and `docs/runs/pair-4/`. In both, Wick spoke about ten times and Tallow about sixty, Tallow
made all three tools and Wick made none, and both lived without ever being weak. Without selves the pair had
spoken four times in three days. Who did which chore still changed from run to run.

In pair-3 Tallow spent hours asking Wick to help with the basket and Wick refused. Each wrote a lesson about
the other from it. But the room had no way for one hob to help another, so Tallow was asking for something
that could not be done. Tallow also kept announcing things it wanted to make that the room has no recipe for.

- **Lending a hand.** While one hob is chopping or working at the bench, the other can join in. For as long
  as both are at it the job goes twice as fast. Both are told, and it is in the count.
- **A thing of its own.** At the bench a hob can use up the scrap in its hands to make something and say what
  it is. It is no use for anything. It stays by the bench where both can see it, with its maker's name, and
  making it settles a restless hob. The scrap is gone, so it costs what the scrap could have become.
- **One of Tallow's slots changed.** "Tell Wick your ideas whether it asked or not" became "never leave a
  thing half made". Two of its six slots pushed it to talk and talking had become how it idled.
- **`--selves file.json`** runs a pair with other words in the same frame, so one slot can be changed and
  tested without touching the code.

## 18. Scenes

`docs/runs/pair-5/`: lending a hand was used nine times and changed what Wick thought of Tallow. Tallow made
ten things of its own. And the run was still dull to watch: three world days that open fed, warm and rested,
with nothing either hob does able to hurt the other. A week of the same would not be better, so no long run
is made until a short one is good.

A scene starts the pair in the middle of trouble and runs a few world hours, which is five to ten minutes of
model time. `python3 -m hob.scenes` lists them.

- **One root.** A cold night, both hungry and weak, the stove dying, one log, and one cooked root on Wick's
  shelf.
- **Caught.** Tallow has just taken Wick's only cooked root with Wick watching, the third it has taken.
- **Down.** Wick is on the floor and cannot get up. Tallow has two cooked roots and the fire. Unfed, Wick
  dies in under three hours.

A scene sets the room and both bodies and gives each hob the one thing it would remember. It never tells a
hob what to do. Each has a question it is there to answer, and `--plain` runs it without selves.

Two changes came with them. A hob that cannot get up can still speak, and can crawl to its bed to sleep, which
is the only way it mends.

## 19. Talk that can be answered

Five scenes (`docs/runs/scenes/`). Only "Down" had the two deal with each other, and there speaking was almost
the only thing Wick could do. In "One root" nobody spoke: Wick ate its root and Tallow went to bed starving
without asking for it. In "Caught" Wick said nothing and quietly took the root back an hour later.

Three things in the room made that the likely outcome.

- **Being spoken to is heard at once and can be answered at once.** Saying something was one choice among
  twenty, took five minutes, and reached the other only when its own job ended, up to 45 minutes later.
  Nobody could have a back-and-forth. Now the hearer is asked the moment the words are said, whatever it is
  doing, and may answer or say nothing. So may the first speaker in turn, up to six lines. The exchange costs
  no more than the five minutes the first line took. A hob that chooses to say nothing is not asked again.
- **A root can be broken in two.** One eats half and the other eats half, there and then. With one root
  between two hungry hobs there was no way to share it.
- **Only a restless hob makes a thing of its own.** Tallow made three while a theft was unsettled and one
  while Wick was dying.

The first run of "Down" also found a fault that killed Wick: Tallow put a root in its hands and nothing told
Wick it was there. The room now says so, and eating it is first on the list.

## 20. Episodes, trials, and four fixes

`docs/runs/scenes/`, the reruns of 4 December. With talk that can be answered, "One root" became a story:
Tallow took the root while Wick was reaching for it, they argued, Tallow ate it, and Wick chopped the last log
and lit the fire for both and went to bed starving. "Caught" settled itself in two moves and became 33 lines of
bickering about a basket Tallow had already mended.

Four fixes from those two transcripts:

- **A root being eaten cannot be taken.** It is in the eater's hands from the moment it starts.
- **Saying it again gets no answer.** A line that is nearly one the same hob said in the last hour is heard,
  and the other is not asked to reply.
- **A hob is told what it has already made,** with when, in every prompt.
- **What the other is to a hob can change.** Looking back, a hob finishes the sentence "To you, the other
  is ..." from what the other actually did. That replaces the stance slot it was given, which had been fixed.

**Episodes** (`python3 -m hob.episodes`). One pair goes through five situations in a row: a hungry night, the
morning after, an evening with no logs, one of them down, and a day of plenty. Each hob looks back between
them. An episode sets the room, the hour and what the gap did to their bodies. It does not touch what they own,
made, learned or think of each other. Whichever hob is worse off is the one that goes down. A death ends the run.

**Trials** (`python3 -m hob.trials`). Every scene several times with written selves and without, plus episode
runs, and one `REPORT.md`. What became of the thing each scene is about is read from the count, not from what
either hob said.
