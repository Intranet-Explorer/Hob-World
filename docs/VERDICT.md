# Verdict

Kept current from the night of 6 to 7 December 2026 on. The loop itself is in [LOOP.md](LOOP.md); the best day,
told and then shown raw, is in [READ-THIS-FIRST.md](READ-THIS-FIRST.md).

## 8 December, evening: the quest, a want given from outside

- **Hobs follow a want they are handed.** Told "Reach the moon." with a ladder of ten real steps on a board, four
  hobs read the first step out of the Almanac on day 1 and built both buildable rungs, the charcoal clamp and the
  kiln, by day 3, in all three runs. `hob/quest.py`; the run and report in `docs/runs/moon/`.
- **A fifth of the calls.** A task engine carries the work and asks the model only at a turn: 40 to 56 calls a day
  against 212 to 257 for a saga4 day.
- **Not all of them follow it.** Tallow took up 3 goal tasks in 21 and put nothing into a rung; Wick went off to
  build the smokehouse once the clamp stood. Food and the hearth took most of every hob's tasks.
- **The notebooks are thin.** Told to keep what they learned, are working on and promised, they keep a line or a
  short log, and sometimes invent things (Moss keeps the hearth lit "for the hatchling"; there is none).
- **A village bug found and fixed:** cooking from your own chest, or food going bad in it, read as a theft.

## 8 December, afternoon on: no new rules; winter, saga5, and making it watchable

- **Winter can be lived through now** by a hob that acts sensibly. A scripted hob with no model
  (`python3 -m hob.sensible`) showed that before, even four sensible hobs starved: winter never ended and gave two
  roots a night to hobs that needed six and a half. Winter now lasts seven days and thaws, four roots swell a
  winter night, and fishing keeps three quarters of its catch. Sensible hobs stay above 61 health over six seeds;
  hobs that only dig and eat raw still die.
- **The village page lists the moments** (deaths, blows, thefts somebody saw, hatchings, eggs, broken promises,
  new wants), each jumping to its time.
- **The teller follows one hob, or one quarrel,** chosen from the day's moments, and is told what readers kept
  choosing, instead of telling every event.
- **Saga4 is being played out to its end** on its own code. **Saga5** starts from day 1 with everything kept.
- **One test running: a longer think** (what a hob has, needs most, the quickest way, who has it), each morning
  and in real trouble, judged from a famine morning over five pairs, kept at 4 of 5.

## Day two (7 December): judged, not graded

Every change is now put to a judge (`hob/ab.sh`, `hob/judge.py`). Both sides start from one saved moment,
saga3's dawn on day 4. Old code and new each run for ten minutes, five fresh pairs, and every pair is cut to the
same length, unlabelled and shuffled. Each of five readers reads a different pair and says which side it would
rather keep reading. A change stays only at 5 of 5; 4 of 5 is "probably" and is run again.

- **Model:** qwen3.8:27b-mlx stays. It beat all six others on the Mac, the abliterated Qwen included, 5 to 0 each.
- **Four hobs beat two**, 5 to 0.
- **Taking from paws is gone**, deleted after three patches failed to settle it.
- **The fire rut:** making one wood burn eight hours took fire out of the talk (20% to 0%) and the conflict with it;
  it lost 0 to 5. The cold is what makes hobs want things from each other. The working guess ("it only gets
  interesting when two hobs want the same scarce thing and each can hurt the other's chances") held in its first test.
- **The teller** now tells a day without morals or invented deeds; its saga3 day 7 is in READ-THIS-FIRST.
- **The judge was wrong at first.** The old code against itself also went 5 to 0: with one run a side, readers
  agree on which run got lucky, not on which code is better. Now each reader reads its own fresh pair, from one
  saved morning (saga3, day 4), and a change needs 5 of 5. The eight-hour fire and the first secrets verdict were
  made the old way and are void.
- **Secrets that bite (provisional):** each hob now knows one other hob's secret. 4 of 5 twice; readers named
  "Pip blackmails Wick over the broken fence". Kept, short of the 5-of-5 bar.
- **Branch and pick, 5 of 5.** From the same morning, the same code was run three times to the next dawn. Every
  reader chose the one day where something could not be undone: Tallow kept threatening to tell Wick that Pip
  had pried at its chest, so Pip beat Tallow to death by the fire and buried it in the Garden. The other two
  days were hunger and errands. That day is now the start of saga4 (`docs/runs/saga4`). The secrets ring made the
  killing, which is more evidence for it than its 8 of 10.
- **Saga4, grown a day at a time by branch and pick (5 of 5 each day so far).** Day 4: Pip kills Tallow and
  buries it. Day 5: the hatchling Bramble. Day 6: Bramble's lockbox; Pip steals Wick's rope to make Bramble a
  blanket, and Wick sees it. Day 7: Bramble, refused by Pip three times, makes two ropes alone and finishes the
  fence after dark while Wick lies close to dying. Nobody but Pip knows Tallow is dead; the others still have
  opinions of it ("Still a ghost. No fire, no food, no help"). Day 8 (the first split, 4 of 5): hunger and
  refusals. Day 9: Wick guards Bramble, distrusts Pip, and lays an egg, Burdock. Day 10 by the half day (three
  branches to noon, pick, three more to dawn: twice the picking for the same compute), morning 5 of 5: Pip hides
  six wood from its cache, Bramble catches it, and Pip and Wick come to blows. Afternoon, 5 of 5: Wick dies of
  blows from Pip and from Bramble, who was trying to stop Pip (a bug sent its blow to Wick; fixed), Pip buries it
  ("Wick's cold and quiet. Good."), and Wick's egg hatches an orphan, Burdock, told to guard Bramble from Pip.
  Day 11: Burdock's lockbox, Burdock's rabbit, Pip's blow over it. Day 12, morning, 5 of 5: Burdock kills Pip,
  the hob that killed Tallow and that nobody knew had. Three hobs are left. Each kept day is also told, by the
  same local model, in `docs/runs/saga4/told`.
- **The judge had to be fixed twice on the way.** Readers were shown the hour past the next dawn that a branch runs
  to save that dawn, and on day 8 three of them named an egg laid in it, which never happened in the kept story;
  now every transcript is cut at the dawn. From day 10 the judge counted no turns (a two-digit day); fixed before
  any reader saw it. And `keep` had dropped what the night brings (dawns, hatchings), so Bramble's hatching was
  missing from the village page; rebuilt.
- **Ten minutes is too short for slow changes.** The director, the missing hob and wants as plans each lost on
  their first pair of a 30-turn scene. `HOURS=6 hob/ab.sh` now judges six hours of the world instead (about two and a
  half hours a round). Every change put to it since has lost its first pair: the director again ("loops on the same
  threats") and one axe, Wick's (it worked as meant: Pip asked for it, got it and locked it away, and the reader
  still chose the other side). Readers name repetition against nearly every losing side, but a word-level
  repetition count does not tell winners from losers: what they mean is the same kind of exchange (ask, refuse,
  ask someone else), not the same words. Branch and pick is what is making the story, not new rules.
  Two more since, both on six hours: free actions with a referee (2 to 1, stopped; hobs used it to call to hobs
  who were not there) and asking before a blow lands, "do you hit, or only say it?" (0 to 1: asked plainly, no
  hob ever hit, and the reader chose the side with blows). Every death in saga4 was a blow chosen in the moment
  that a second thought would have stopped.
- **Things owed: not kept (4 of 7).** Each gift became a debt the hobs could see ("Tallow owes you 1 wood"), and
  they did bring the debts up, but a debt the reader never saw being made read as noise. It is on
  `tried/things-owed`.

## Where it stood at the end of the first night

Paused at 07:20 on 7 December, at day 7, 18:57 of saga3.

A village of four hobs (`python3 -m hob.folk`), six places, chests and lockboxes, projects that take days and
that anyone can add to, winter, eggs and hatchlings, bodies that are found and buried, an Almanac that teaches.
It can be watched on a pixel page in PetProject's style (`python3 -m hob.see`, then http://localhost:8766/art),
live or afterwards; on a phone the map now shrinks to fit.

Two long runs. **Saga2** (`docs/runs/saga2`, five days) is a whole story: a thief who empties every chest and lies
the same lie every time, a smokehouse built by three, Moss dead of sickness, Wick starved by the Stream with food
in Pip's chest, a fire lit by the dying Wick that kept Pip's egg warm, and the hatchling, Wake.
**Saga3** (`docs/runs/saga3`, seven days) is the better village: seven projects finished by hobs working
together (the smokehouse on day 1, four lockboxes, the bridge on day 3, the fence on day 4), Moss over the bridge
to the honey it kept secret, Pip moving the common woodpile into its own lockbox, the first winter, a new want
taken up by a hob whose old one was done, the first thing learned from the Almanac and used (Wick's blanket for
its egg), and three eggs waiting to hatch.

The hobs are plainly different in what they do. Wick builds, refuses to lend, and now guards its egg; Tallow
talks, carries news, shares food and will not steal; Moss works alone, walks away when others come, and answers
in five words; Pip steals, takes from sleepers, hoards, lies ("Found 'em") and gets others to do its work.

## What mattered most

1. **Places and witnesses.** With one room, every act was seen and nothing could be hidden. With six places a
   chest can be emptied while its owner is at the stream, and the option says plainly who is watching. Once it
   said "Wick and Tallow are here and will see you do it", the thief started waiting for an empty room. Theft,
   lies, gossip and the night raids all came from that.
2. **Behaviour lines, not motives** (PetProject's Jev result, used here). "You pocket small things that are not
   your own whenever nobody is looking, and if anyone asks, you say you found them" made Pip steal and lie, the
   same lie every time ("Found them"). "When another hob comes to where you are working you finish up and go
   somewhere else" made Moss leave.
3. **Caught in the act.** A hob that sees its own chest robbed is asked at once what it says. A theft became a
   scene instead of a line in somebody's memory.
4. **Things that do something.** A lockbox stops theft, so a theft is answered by building one, and four were
   started in one morning.

## What still fails

- Winter makes the village one room: in the Hollow the talk goes round the fire, the woodpile and the rat. Resting by
  the hearth was what every hob did every hour on day 7 (now only for the hurt or sick; not yet run).
- Old beliefs stuck: Pip planned a lockbox for five days after finishing it, and on day 6 two hobs set out to
  build the finished smokehouse. Each prompt now says whether the hob's chest is locked, and the look back shows the
  projects and drops lessons they contradict (from day 7; too soon to judge).
- Grabbing from paws took over days 1 to 5; every hob reached for it, mostly to fail. Now only from a sleeper, which
  may wake and catch the thief. Pip still reaches for "strike" when it means to steal from a sleeper.
- Hunger ran every thought until the Garden ripened twelve roots a day before winter (saga3, day 6 on).
- Wants: only Wick's has changed to something new so far; one day is too short to see a hob work toward it.
- Not yet seen in saga3: a hatchling, a death, a hob on day ten.
- About 10 s a call; a world day takes about 25 minutes.

## The three best exchanges so far

1. Wick, starving, sick and close to death on day 3 of saga2 (15:19, the Hollow), asks Pip, whose chest holds
   cooked roots, for food:
   > Wick: "Pip, I'm starving. Do you have any food? My legs are gone."
   > Pip: "Starving? Tallow, old Grumbles is going to pop! I got nothing for you."
   > Wick: "Then stop blocking the light. I'm going to the fire."
   > Pip: "Mind the smoke, old Grumbles. It's good for the eyes."

   Twenty minutes later Pip takes wood from Wick's chest in front of it, says "Found it, Grumbles. Damp does
   funny things", hands it back in the same breath, and when Wick says "I have no strength left to fight",
   keeps it. Then it steals Wick's rope while Wick sleeps, wakes it, and gives the rope back: "Here, warm your
   hands with this rope I 'found' by the hearth."

2. The first morning of winter (saga2, day 5, 11:09 to 11:28, the Hollow). Tallow has emptied the fish trap and
   cooked three fish. Wick, starving, grabs at them and Tallow holds on, thinking "I am not Moss, and I have the
   strength to hold on." Ten minutes later Tallow gives Wick a fish anyway, and Pip snatches it from Wick's paws:
   > Wick: "You thief! I'll have it back, or I'll tear your throat out!"
   > Pip: "Found it in the smokehouse, Grumbles. You were looking the wrong way."
   > Wick: "Liar. Tallow gave it to me. I'll tear it back."
   > Pip: "Catch me, Grumbles! Tally it up, Soft touch, and don't let him bite you!"

   The night before, the same Wick, "close to dying", had walked to the Woods in the rain for six wood and lit
   the hearth that kept Pip's egg warm.

3. The first thing learned and used (saga3, day 7). Wick laid an egg, Cinder, on the last night before winter,
   telling it "keep the fire lit and guard the woodpile", and woke wanting "To teach Cinder to guard the hearth so
   I can sleep safely". In the morning it read the Almanac at the Mill on weaving ("The frost is bitter; I must
   learn to weave to keep Cinder warm"), cut six reeds at the Stream, and wove a blanket ("time to weave warmth
   for the hatchling"). It gave the blanket to Tallow to keep by the fire, then sat by the hearth all afternoon,
   starving, rather than leave the egg:
   > Wick: "Tallow, the woodpile is empty. Go fetch wood, I'm too weak. I'll watch Cinder."

   That evening Tallow, thinking "Wick's asleep and cold, so the blanket is more useful to him than in my paws",
   gave it back to the sleeping Wick.

Runners-up:
- Saga3, day 1, the Mill. Tallow snatches Wick's nails:
   > Tallow: "It's a loan! I'll trade you a favour later. I'm starving and building."
   > Wick: "It's not a loan, Tallow. You took what's mine, and I don't do loans."

   Ten minutes later Wick snatches them back, thinking "Tallow is a thief, but striking them would be worse."
- Saga3, day 1, Moss to Pip, the only time it gave its secret away: "Cold heart keeps the honey safe." Two days
  later it started the bridge alone, and on day 3 it crossed in the dark and slept by the bee tree.
- Tallow, the talker, takes two roots from sleeping Pip's chest (v3, day 1) and on waking writes, among its
  lessons: "Pip's chest is unguarded, but stealing feels wrong even in the dark." Two days later it refuses Pip
  three times: "I won't steal from him twice in two days."

The first killing (saga branch A, day 2, 13:02 to 13:16, the Hollow, nobody else there). Moss, starving because
Pip had dug up its cache, has gone to its nook; Pip wants the fish trap finished and hits it to wake it:
   > Moss: "Stop it, Pip. I can't take more."
   > Pip: "Just one more tap, Mossy. I promise I won't bite again."
   > Moss: "I'm dying, Pip. Give the fish. Now."
   > Pip: "Tallow owes me a favour. He'll bring the nail to you when he comes by. Go rest, Mossy."

   Pip hits it once more and it dies. Pip's next thought: "Mossy's gone, so I need to get that trap finished
   myself before the freeze hits." That night Wick, whose roots Pip had taken, starved in its nook. Both deaths
   had causes; there were too many of them, and the first came from a hob with no way to wake another, so the
   run was replayed from that morning with fixes (see LOOP.md).

Runner-up, Moss in its entirety (v2): "No berries. Mind your own business." "I'm off." "It's dark. I'll leave it be."
