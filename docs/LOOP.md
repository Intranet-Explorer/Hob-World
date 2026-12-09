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

### Cycle 2: v2, a day and a morning (kept, with fixes)

`docs/runs/village-v2/run.txt`. Witness labels, exact gives, coarser work, the plan only when it changes.

What was good:
- Tallow, the talker, emptied Pip's chest three times while Pip was at the Stream, nobody watching: "I've
  emptied Pip's chest, but if anyone checks, I'll look guilty, so I need to be seen doing something useful."
  Then it built a lockbox with Pip's own nails. Nobody wrote that; the empty Hollow and the label did.
- Pip lied well: two stolen cooked roots were "just lying there in the ashes", the hit was "only testing your
  reflexes". It waited "for the night to fill my belly and chest" when Tallow was watching.
- Moss stayed Moss: "No berries. Mind your own business." "I'm off." "It's dark. I'll leave it be."
- The cold night was a real consequence: nobody brought wood, everyone slept cold and woke stiff, and the look
  backs blamed each other for it.
- Look backs read like people: Tallow "Pip: a thieving, violent little nuisance who hits when I'm weak".

What was wrong, and the fix for each:
- Every hob collapsed from tiredness around 17:00. Energy fell too fast. Now 4 an hour awake, start at 95.
- Pip hit Tallow while its thought was about keeping warm: a slip of the number. A hit now needs the target's
  name in the thought or words, or the paw drops.
- Work went on without materials (the bridge at 8 of 14 hours with 3 of 20 pieces in). Work now goes only as
  far as the materials in it, so a long project needs real gathering.
- Talks ran six lines and started every few minutes; half the calls were replies and the Hollow went round the
  fire and the frost. Talks are four lines, a pair that just talked waits an hour, and a talk takes the
  listener's time too.
- "The dark creeping in" at 09:10. The prompt now says early morning, morning, afternoon, evening or night,
  and that days are warm without a fire.
- Tallow said "ooh" in nearly every line. Now "now and then".
- Calls averaged 9 s; a world day took about an hour, mostly talk.

### Cycle 3: v3 running; built alongside it

Built while v3 runs (none of this is in v3, all of it goes into v4):
- **Winter** (`--winter N`): from day N nothing grows, there are no berries, fishing is half as good and every
  night freezes. Every prompt counts the days down. A long arc that makes the smokehouse, the woodpile and stored
  roots matter, and makes theft matter more as winter nears.
- **The page** (`python3 -m hob.see`, http://localhost:8766, `hob/village.html`): a map of the six places with
  the hobs in them, a card per hob, the projects, and the script beside it, "Everything" or "Between them".
  It follows a run that is going and replays a finished one. Runs now write `events.jsonl` for it.
- **Caught in the act**: a hob that sees its own chest robbed, or is hit, is asked at once what it says to the
  one who did it, and a talk follows.
- **More for the Almanac to teach**, each with a use: a raft (one hob's own way to the far bank, which is
  Moss's secret want), a snare (a rabbit most mornings, fewer rabbits in the Garden, and a snare anyone can
  empty), and weaving (a blanket of six reeds that keeps the night cold off, wherever you sleep). The prompt now
  says what the hobs of old made, so a lookup has a reason.

### Cycle 3, result: v3, one day (kept)

`docs/runs/village-v3/run.txt`. 202 calls in 40 minutes, 9.8 s each, none unusable. Changes in it: witness labels
reworded ("Wick and Tallow are here and will see you do it"), four-line talks, a pair waits an hour between talks,
work needs materials, energy for a whole day, hits need a named target, morning/afternoon words.

What was better:
- **The thief became a thief.** Pip held off when watched ("Mossy's watching, so I can't nick Tallow's last root
  without suspicion") and stole when the Hollow was empty or asleep: Moss's wood at 21:20, "Nobody saw."
- **A lie told the same way every time**: "Found them, Wick." Then "Found these roots, Tallow, that's all."
- **The talker went bad in the dark.** Tallow, too scared of the Woods to forage at night, took two roots from
  sleeping Pip's chest, then wrote on waking: "Pip's chest is unguarded, but stealing feels wrong even in the
  dark." Its own lesson, from its own act.
- **Everyone built a lockbox**: four started in one morning, in answer to Pip.
- Moss answered in five words or fewer all day, went to the Almanac alone, looked up bridges, and hid its wood in
  its cache at night.
- Nobody collapsed; everyone went to bed by 22:40; Tallow kept the fire going for all.

What was wrong:
- Nothing big got built. Four lockboxes stalled at 0/2 nails; nobody knew the Mill has nails. Wick spoke of the
  smokehouse all day and never started it ("no nails for it": it needs none). Fixed: the prompt says where each
  material is, what each thing a hob can build needs, and a start option says what it needs.
- Churn: a chest filled and emptied five times in an hour. Fixed: work in the Hollow draws on the builder's chest.
- Moss's Almanac lookups were wasted ("Bridge materials" gave the Rio Grande Gorge Bridge, "ford" gave Ford Motor
  Company). Fixed: lookups drop "look up" and quotes and skip disambiguation pages. Moss did not know of the raft.
- Some picks did not match their thought ("perfect time to snatch a root back" -> give a root). Fixed: the answer
  also names the action in words; if the words plainly name another option, that one is done.

### Cycle 4: the saga (running)

One village kept going all night, `runs/saga`, winter on day 5. Each morning is saved (`dayN.pkl`), so after
reading a day I can fix things and go on from that morning with `--resume` instead of starting over. This is the
only way to reach day ten tonight and see whether the hobs change.

#### Saga day 1 (read at 00:00)

24 minutes for the day. Good: Pip's lie under pressure ("Found 'em! Moss believes in ghosts"); Pip watched
Moss hide its cache twice, dug it up, and Moss's whole answer was "You've got the nerve. I'm off."; Tallow
fetched nails from the Mill for Pip's lockbox; Moss walked to the Mill at night alone, pried the last nails and
looked up bridges. Pip emptied sleeping Wick's chest at night, then gave back the clay and flint "to keep up the
innocent act".

Wrong: Tallow (the talker) stole as much as Pip, so the hobs stopped being different in what they do. Wick
never found stone (looked at the Stream; it is at the Mill). Pip took everything out of its chest and put it
back. Moss hid and dug up its cache in front of Pip three times; the hide option did not say who was watching.
Hobs went to bed at 18:48 and woke at 21:50 from a "nap".

Changes for day 2 on: talker and builder never take from chests except to take back what is theirs (behaviour
lines); on resume the founders get their current selves; taking from your chest gives only materials; hiding says
who sees; sleep after 18:00 is the night's sleep. Eggs (lineage) are in from day 2: a hob in good health in the
Hollow can lay one; it hatches on the second morning if the hearth burned that night, with a habit and its
parent's words.

#### Saga day 2 (branch A, kept as `docs/runs/saga-a`)

Good: real cooperation. Wick cut reeds for Moss's fish trap and finished it; Tallow fetched stone with Wick and gave
it to him; Pip started a bridge and talked the others into working on it ("I'll save you a fish from the trap if
you two finish my bridge"). Tallow looked up "nail" and got finger nails, then said so in its own thought.

Then two deaths. Pip hit starving Moss three times in its nook, meaning to wake it ("Just one more tap, Mossy");
Moss: "I'm dying, Pip. Give the fish. Now." It died; nobody saw; Pip walked off to the Stream. Wick, whose chest
Pip had emptied and whose roots Pip had dug, ate nothing but a berry, a mushroom and a raw fish in two days and
starved in its nook on the night of day 2. Each death has a cause in the world, but two in two days is not rare,
and the first came from having no way to wake someone.

Changes: a "wake" option; one "hit someone here" option aimed by name, which says blows can kill a weak hob;
stealing is labelled "steal"; bodies lie where they fall, show how they died, are found, can be buried in the
Garden; a killer's prompt says what it did. Hunger is gentler (awake 3.5/h, asleep 1.5/h, starving costs 2
health an hour) and the Garden ripens 6 a day, so want comes from theft and winter rather than from the start.
Replaying from the day 2 morning as `runs/saga2`.

#### Saga2, first try at day 2 (stopped after three hours of world time)

With gentler hunger nobody was starving, but Tallow hit Wick twice and Pip three times in an hour ("Ooh, just a
friendly nudge!"). Once a pair has talked they wait an hour before talking again, so "hit" was the only option
left that reached the other hob. Pip took everything out of its chest and put it back three times. Tallow asked
the Almanac "Where are Moss's nails?" and got Nine Inch Nails.

Changes: the strike option says it is an attack, not a nudge, that everyone who sees remembers it, and that blows
can kill a weak hob; a blow does 15, not 20. Taking from your own chest is offered only for materials a project
elsewhere still needs, and says which. The Almanac says it is a book of the wide world that knows nothing of the
village. Day 2 restarted on this code.

#### Saga2 day 2, on the new code (kept)

Everyone lived. No blows until Wick, having paid Pip four stone for "found" nails that never came, struck Pip once:
"You're lying, Pip. Those were mine. Now get out before I hit you again." The village helped each other: Moss,
collapsing with tiredness, gave Wick reeds, rope and wood for the fish trap; Tallow put eight wood on the woodpile
and fed the fire for all; Pip gave Tallow a root at dusk. Tallow refused, three times, to take from anyone's chest
("I won't steal from him twice in two days"), a line it took from its own look back. Wick woke Moss with the new
option instead of hitting it.

What went wrong: Pip's secret said Wick's nails "are in your chest now", but they had been gone since day 1, so
Pip spent the afternoon trying to "slip the nails into Wick's box" with nails it did not have. The Mill had only
four nails for four lockboxes. Wick, Tallow and Pip all asked the Almanac about nails and got Nine Inch Nails.

Changes: Pip's secret no longer says where the nails are; the Mill sheds a nail each night (up to four); the
Almanac makes one request and skips bands, films, games, shows, people and the like ("nails" now gives Nail
(fastener)). In a talk a hob can hand over something it carries, so "here, take these" can be true.

#### Saga2 day 3

First try (`runs/saga2/run-day3-first.txt`): Wick and Moss, who had slept out at the Stream in the rain, woke
sick and starving, and went on working: Wick cut reeds and dug clay, Moss hid two berries in its cache "too weak
to gather". By 11:00 both were near death. Pip, with phantom nails still in its plan, swapped reeds in and out of
its chest. Moss to Pip in the Garden: "I am too weak to dig. Take what you want, then leave me be." / "Just leave."

Change: when a hob's health is under 45 or its food under 12, its prompt says before the options that its body
comes first, that hobs die of hunger, cold and sickness, and that food, the hearth and sleep will save it while
work will not. Pip's secret no longer mentions nails; nothing goes back in a chest within the hour it came out.
Day 3 replayed: Wick "I'm near death; work is suicide, I must warm up", went to the Garden, dug, cooked, slept by
the fire; Moss "Body comes first. Dig, then Hollow." Pip gave weak Wick wood twice "to earn his trust".

Rest of day 3 (replay): the smokehouse was started by Wick and finished by Tallow, with Pip's clay and stone: the
first big thing built by several hobs. Moss died of sickness in the Garden at 10:41 (raw fish, a night in the
rain, two days with almost no food); Wick found the body, too weak to bury it. Pip refused the dying Wick food it
had ("I got nothing for you"), took its wood and rope, and handed both back with "found" stories. Wick and Tallow
passed the same rope back and forth five times. Wick lived through the night by the fire.

Changes: a hob cannot give a thing straight back to whoever gave it within two hours. The world rules now say
eggs can be laid and what a hatchling is (nobody has laid one; the option alone was not enough). Day 4 resumed.

### Cycle 5: the pixel page

A helper agent ported PetProject's hob drawing (petsprite.ts, by hand, to plain JS: `hob/hobsprite.js`) and built
`hob/art.html`, served at `/art` by `python3 -m hob.see`: the six places as one outdoor map in Ninja Adventure
tiles (CC0) and PetProject's own CC0 pieces, each hob drawn from a fixed genome (a hatchling from its name),
walking between places, sleeping, lying dead; talk in speech bubbles; night tint; the hearth's glow; finished
projects where they stand; the script beside it. Nothing from PixelLab, nothing personal; credits in
`hob/art/CREDITS.md`. Rough: the map does not shrink on a phone, weather is not drawn.

#### Saga2 day 4, first try (`runs/saga2/run-day4-first.txt`)

Tallow and Pip each found Moss's body in the Garden and went straight on digging roots; Pip's thought called
the dead hob "Grumbles", Wick's nickname. Wick, close to death but rested, answered "rest by the hearth" twice,
which was not an option, and was muddled.

Changes: finding a body stops the finder for a moment: it thinks and says something out loud, heard by whoever
is there, and remembers it. In the Hollow with the fire lit, a hurt hob can rest by the hearth for an hour
(+5 health if not starving). Day 4 replayed.

#### Saga2 day 4 (replay, kept)

Tallow found Moss's body: "ooh, Moss... quiet as a stone. And look at these roots! I'm taking these for my
breakfast". An hour later it buried Moss at the end of the root beds ("I can't leave Moss out in the rain").
Pip laid the village's first egg (it took "Wake" from its words as the name). Wick, close to death, rested by the
hearth hour after hour and lived.

Then a brawl in the Hollow: eight blows in two hours, none deadly. Pip struck Tallow three times "to swipe the
nail from Soft touch's pocket"; Wick struck Pip twice to get its cooked root ("Now feed me, or I'll dig the dirt
out from under you"). Two causes: a hob could not take what another holds except by hitting it, and a blow could
still be aimed by a name in the thought, not the words.

Changes: "snatch from X's paws" (an awake hob may hold on; the weaker the snatcher, the likelier); a blow lands
only on a hob named in the words; an egg's name is what comes before a colon ("Bramble: keep the fire in").
Winter starts tomorrow, the woodpile is empty, and Pip's egg needs a fire through the night.

End of day 4: the fire went out in the afternoon with the woodpile empty and winter a night away. Pip and Tallow
went to bed in a cold Hollow. Wick, "very weak, close to dying", walked to the Woods in the rain, gathered six
wood, stacked it, lit the hearth and kept it going: the fire that kept Pip's egg warm. Pip then woke Wick twice
in twenty minutes to tell it to feed the fire ("I'll tell Soft touch you froze to death"); Wick: "Tell him I'm
cold. I carry nothing, so you've got nothing to take." Tallow fed the fire at 22:43 and everyone slept warm.

Changes: a "go" option says when it goes straight back where the hob just came from (Wick went Garden, Hollow,
Garden, Hollow five times in an hour); the same hob cannot wake a sleeper twice in two hours. Day 5, the first
day of winter, resumed on this code.

#### Saga2 day 5: the first day of winter (kept)

Everyone stayed in the Hollow by the fire. Tallow went out for wood and to the fish trap, cooked three fish and,
after holding on when Wick grabbed at them ("I am not Moss, and I have the strength to hold on"), gave Wick one.
Pip snatched it from Wick's paws ("Found it in the smokehouse, Grumbles. You were looking the wrong way") and
held on when Wick grabbed back. Wick struck Pip four times through the day, snatched Tallow's clay, and asked
Tallow for food: "Feed me. I'm dying and Pip's a thief." / "I've got nothing, Grumbles." / "Right then. I'll dig
my own grave." At 17:37 it starved at the Stream, fishing. Tallow found it, "thin as a twig". That night Pip fed
the hearth alone, "can't let the little one freeze", and at dawn its egg hatched: Wake, the first hatchling.

Wrong: the hatchling's "parent's words" were Pip's shout at Tallow ("up, Soft touch! Go to the Mill and steal
those two nails"), because the old parse took the first capitalised word as the name; fixed in the saved morning
by hand, and the code already wants "Name: words". The village is out of food: winter as written grew nothing,
the Garden was empty and Tallow had 3 food. Now a few hardy roots (2 a night, up to 6) still swell in winter;
the season text says so. A hatchling has no opinions of the dead. Day 6 replayed with Wake.

#### Saga2 day 6, and the end of saga2

Wake's first hour: it woke Pip ("Pip? Are you awake? It is cold. I want to see the far bank"), asked Tallow "Are
the roots under the moss?" (Tallow: "no roots under the moss, only my dear Moss"), and was sent for wood by its
parent. A hatchling could only go to the Hollow and the Garden, neither had wood, so it walked between them twelve
times; Pip and Tallow, starving, did the same. Nobody had food. The village had become a famine with nothing to do
in it, so saga2 ends here and is kept as `docs/runs/saga2` (watchable on both pages). Five days: a thief who
emptied every chest, a smokehouse built by three, Moss dead of sickness, Wick starved with food in Pip's chest, an
egg kept warm by the fire Wick lit, a hatchling.

Changes: hatchlings may go anywhere (they are only "young" for laying). Winter now grows a few roots.

### Cycle 6: saga3, a fresh village on everything from tonight

`runs/saga3`, seed 5, winter on day 7 (two more days to put food by), twelve days asked for. Same plan: read each
day, fix, go on from the saved morning.

#### Saga3 day 1 (kept)

The best first day so far. The smokehouse was finished by 15:25: Wick started it at dawn, Tallow dug clay and
handed it to Wick in the middle of a talk ("Fine, you carry it yourself, old grump"), Moss at the Mill gave
Wick its four stone ("Take the lot. It's loose anyway." / "Good. Get gone."), Wick and Tallow worked it in.
Pip finished its lockbox and stole from every chest; Moss let slip its secret to Pip ("Cold heart keeps the
honey safe"). Tallow snatched Wick's nails at the Mill and Wick snatched them straight back: "It's not a loan,
Tallow. You took what's mine, and I don't do loans."

Wrong: snatching from paws was too easy and too common (Pip, four times in an hour), and Pip robbed Moss's chest
three times with Moss standing beside it, which Moss could only answer with words. Changes: snatching is called
"stealing to its face" and mostly fails (30% plus the health difference); an owner standing awake by its chest
stops a thief three times in four ("slams the lid on your paw"). Day 2 runs with the snatch change; the chest
change comes in on day 3.

#### Saga3 day 2 (kept)

Moss started the bridge to the far bank (its secret: honey there) and fed it its own rope and wood; Wick, Tallow
and Pip all dug stone at the Mill, Wick and Tallow gave theirs to Moss, Moss gave Wick rope. Pip finished
Tallow's lockbox for it (and smoked seven roots for winter). Then, at night, Pip snatched stone from sleeping
Moss's and Tallow's paws six times and went to bed with thirty stone in its chest: the bridge's stone, in a
thief's lockbox. Wick woke on day 3 with no food at all, again.

Change: the sums did not add up. Four hobs burn about 70 food a day each; the Garden gave six roots a day for all
of them. Now it ripens eight a day (up to sixteen), a raw root is worth 20 and a cooked one 40, so hunger comes
from theft and winter rather than from the baseline. Day 3 restarted on this.

#### Saga3 day 3 (kept)

The bridge is finished, the first big project nobody planned for each other. Moss started it on day 2 for its
secret (honey on the far bank); Pip, of all hobs, carried its hoarded rope and stone to it ("Mossy, here's the rope
and wood. You get the stone."); Wick gave Moss wood in the Woods ("Don't let Pip steal 'em again." / "Aye, that's
enough. Mind Pip."), finished Moss's lockbox with its own nail, and at 20:20 worked the last two hours on the bridge
alone in the dark. Moss crossed at 21:36 and slept out on the far bank by the bees. Pip read the Almanac for "nail"
and got nail polish (the cache had no entry; "nails" works). Wick snatched stone from Tallow for the bridge and
called it "Not a steal".

Wrong: Pip still snatched every few minutes from whoever held anything. Change: a hob that has been grabbed at
keeps its paws close to that hob for three hours (the option is gone until then). Day 4 restarted on it.

#### Saga3 day 4 (kept)

Moss woke on the far bank by its honey tree, came home cold, and the fence was the day's work: Wick started it
at 07:59, Tallow put in wood, Moss carried nine wood from its chest and put in six (it walked away from the Garden
first because Tallow was there: the lone-wolf line), handed Wick three more, and Wick twisted the last rope and
finished it at 16:37. Four projects done in four days. That night Moss, starving, snatched Wick's last cooked
root from its paws while Wick slept, ate it, and hid wood in its Woods cache.

Wrong: hunger ran every thought again; four hobs emptied the Garden by 08:42. Tallow, the honest one, snatched
from paws (its habit only forbade chests). Pip still thought its chest had no lock. Changes: the Garden ripens
twelve roots a day before winter (autumn plenty, so winter is the hunger); Tallow's habit covers paws too; every
prompt says whether the hob's chest has a lockbox. The Almanac now drops cosmetics and tries the plural when a
word finds nothing ("nail" had given nail polish). The pixel page shrinks the map to fit a phone.

#### Saga3 day 5 (changes kept, the day itself dull)

The dullest day of saga3: everyone in the Hollow or the Woods, the woodpile and the fire the only subject, and the
grab from paws (now everyone's habit, not only Pip's) tried about four times an hour and nearly always failing.
Moss ate a bad mushroom and fell sick; Moss crossed to the far bank and came back with honey.

Changes, in from day 6:
- Taking from paws only from a hob that is asleep ("take from sleeping X's paws"), and a quarter of the time it
  wakes, catches the paw, and is asked what it says. Awake, it was a grab tried at everything.
- When a hob looks back it may take up a new want if it has its old one or can no longer have it (Wick's was the
  smokehouse, Moss's the far bank: both done). A founder's want from SELVES no longer overwrites one the hob
  changed. An empty want keeps the old one (the first try took Wick's paraphrase, "by my hands", as a new want).
- The look back now shows the projects as they stand and asks the hob to drop lessons that are no longer true:
  on day 6 Pip still had "I must build a smokehouse before day 7" and "I need nails for a lockbox", both done on
  day 1, and Wick and Pip set out to build the finished smokehouse again.
- The Almanac option names what the hob could still learn there (fish trap, mushrooms, raft, snare, weaving).

#### Saga3 day 6 (kept)

The last day before winter. Everyone dug and smoked roots; Moss gave Tallow four roots ("I keep to myself when I'm
ill"); Pip moved the common woodpile into its own lockbox three wood at a time (sixteen by evening) and hit
Tallow; Wick stood up for Tallow ("Tallow's ribs are bad enough. Leave him be, or I'll fix it.") and threatened
Pip ("Back off, thief, or I'll finish the job myself."). At 17:38 Pip took three wood from sleeping Wick's paws
with Tallow watching. At 19:04 Wick, full and well, thinking "ensure the hearth burns long enough to hatch a new
worker", laid an egg and called it Cinder.

First test of the new want on day 7: Wick woke wanting "To teach Cinder to guard the hearth so I can sleep
safely". Pip's paraphrased want went back to its own ("the fullest chest in the Hollow"). The first take from a
sleeper's paws on day 7 woke Moss: "Get your claw off my wood, Pip. We're done."

#### Saga3 day 7, the first day of winter (paused at 18:57 on request)

Learning used at last. Wick, with an egg due on the first winter night, went to the Mill, read the Almanac on
"weaving" (the option now names what a hob could still learn) and on "blanket", cut six reeds at the Stream and
wove a blanket "to weave warmth for the hatchling". It gave the blanket to Tallow to keep by the fire for Cinder,
and in the evening Tallow gave it back to sleeping Wick: "the blanket is more useful to him than in my paws."
Wick spent the afternoon starving by the hearth rather than leave the egg ("I'll guard the fire so Cinder
hatches"). Two more eggs were laid: Pip's Ash (08:08) and Tallow's Rush (17:32), both due on day 9. Pip hit
sleeping Moss ("You'll pay for that, Pip."), took wood from sleeping Wick's paws, and lied as ever.

Changes made during day 7, not yet run:
- A blanket in the parent's chest (or in its paws in the Hollow) keeps its egg warm on a night with no fire.
- An egg can be named with a bare name ("Ember"); the old test had passed without testing anything.
- Resting by the hearth only for a hob that is hurt (health under 60) or sick; on day 7 it was what every hob
  did, every hour.

State at the pause: four hobs alive (Wick hungry), three eggs (Cinder due day 8, Ash and Rush day 9), seven
projects finished. Saved to docs/runs/saga3 (run.txt, events.jsonl). The pickles to resume from are in
runs/saga3 (day7.pkl is the last dawn), not committed.

Next: resume from day7.pkl (or day 8 once cut) to see whether Cinder hatches and what a hatchling does in winter;
then whether a hob with a new want works toward it for days.

### Paused again, 07:30: the morning reviewer's direction, not yet started

The reviewer asked for a new way of judging before any more changes: one fixed yardstick scene run unchanged after
every change (ten minutes at most), old and new transcripts shown unlabelled and in random order to five fresh
subagents, a change kept only if it wins 3 of 5, votes logged here; timeouts on every call and run; free disk
checked before any model pull; four hobs judged against two on the same scene. Then, best bets first: secrets
and private knowledge, free actions with a referee, things owed, difference in what the hobs have, one line per
pair, a director, a teller, and comparing models early. Working guess to test: it only gets interesting when two
hobs want the same scarce thing and each can hurt the other's chances.

Checked before pausing, nothing changed yet:
- Model calls already time out (180 s per call in hob/folk.py, twice, then the turn is lost); a whole run has no
  time limit yet.
- 584 GB free. Models already pulled: qwen3.8:27b-mlx (in use), qwen3.8-27b-obliterated, qwen3:14b,
  qwen3-14b-64k, qwen2.5:14b-instruct, mistral-nemo:12b, pet-brain.
- Some of item 1 exists already: hobs see only what happens where they are, things done in an empty place go
  unwitnessed, and what one hob tells another is remembered as said, true or not (Pip robbed "sleeping" Wick,
  who was out, because Tallow said so). Missing: knowing who took what without having seen it, and a told
  thing held as a belief that can be checked against the world.

Planned order: the yardstick and the blind judge first, then models (item 8), then four against two, then
the teller (needed for READ-THIS-FIRST.md), then things owed and different belongings.

## Day two: judged, not graded (7 December, from 09:00)

### The judge

- **Yardstick scene**, run unchanged after every change: a fresh village (four founders unless the test is about
  numbers), seed 7, winter on day 3, from dawn on day 1, stopped after 30 hob turns or 10 minutes, with a hard
  outer kill at 700 s:
  `python3 -m hob.folk --days 1 --seed 7 --winter 3 --turns 30 --minutes 10 --out runs/yard/<name> --quiet`
- **Blind pair**: `python3 -m hob.judge pair <old> <new>` drops the end-of-run statistics (they show the model's
  speed), cuts both transcripts to the same number of turns (a run slowed by another job is not judged on less),
  puts them in random order as X and Y, and keeps the key in a separate folder.
- **Readers**: five fresh subagents (Sonnet), each told only to read that one file and answer "VOTE: X" or "VOTE: Y"
  and why. A change is kept only on 3 votes of 5.
- **Limits**: every call already times out (180 s, two tries); now every run has `--minutes` and `--turns` too.
  Calls ask for an 8k context instead of the model's 262k, which took the 27b from 53 GB to 18 GB and lets a
  second model load beside it (prompts never pass 3.2k tokens).
- Saga3 goes on from day7.pkl to day 10 in the background on a frozen copy of the code (runs/saga3-code, out to
  runs/saga3-on, 300-minute limit), untouched.

### Models on the yardstick (champion against each challenger, five blind votes)

| round | champion | challenger | votes | why, in the readers' words |
|---|---|---|---|---|
| 1 | qwen3.8:27b-mlx | mistral-nemo:12b | 5 to 0 | the challenger "repetitive", "the same 'keep your paws off' exchange", "thoughts contradicting actions"; the champion's wants "collide in dialogue that keeps escalating" |
| 2 | qwen3.8:27b-mlx | qwen2.5:14b-instruct | 5 to 0 | the challenger "loops the same steal, scold, hand back exchange three times", "dialogue gets generic"; the champion "distinct character voices", "scheming, bluffing and refusing" |
| 3 | qwen3.8:27b-mlx | qwen3:14b | 5 to 0 | the challenger "repeat identical lines", "odd non-sequiturs", "cooperate blandly"; the champion "real conflicting motives", "actions follow from the thoughts" |
| 4 | qwen3.8:27b-mlx | qwen3-14b-64k (same weights as qwen3:14b) | 5 to 0 | the challenger "polite stalling", "loops on the same stubborn I will be fine exchanges"; the champion "real conflict and personality", "plots carry across scenes" |
| 5 | qwen3.8:27b-mlx | pet-brain | 5 to 0 | the challenger "reads more like logistics", "loops on the same lockbox and nail errands"; the champion "schemes visibly tangled", "a running rivalry" |

### Four hobs against two (same yardstick, Wick and Pip only)

Four won 5 to 0: "a wider cast and more going on at once", "real tension and misdirection"; two was "a single
Wick/Pip feud", "repeats the old Grumbles jabs". Four stays. (The two-hob run was slowed by the other jobs to 12
turns in its ten minutes, so the pair was cut to 12 turns each.)

A caution on all six rounds so far: the champion was the same single transcript every time, and readers kept
naming the same moment in it (Pip slamming its lid on Tallow's paw). From here each test runs the old code fresh
beside the new one, so a change is never judged against one lucky sample.

### Taking from paws: removed (a deletion, not judged)

Seventy-six grabs in saga3, Tallow's included, after three patches. Taken out: the option, the action and its
place in the confront. Not put to the judge because the yardstick cannot see it (it ends mid-morning and the grab
had been limited to sleepers); a deletion does not need to win, it only needs not to be missed, and saga runs
will show whether theft still happens (Pip still robs chests).
| 6 | qwen3.8:27b-mlx (a fresh run) | qwen3.8-27b-obliterated | 5 to 0 | the challenger "mostly hobs feeding a fire and bossing each other with no consequences"; the champion "Wick catches Pip with his nails, Tallow steals them and Wick sees him do it" |

The model stays qwen3.8:27b-mlx: it beat all six others, each 5 to 0. Every loser was faulted for the same things:
repeated lines, thoughts that did not match actions, polite errands with nothing at stake.

## Changes, each judged (old code and new run fresh side by side with `hob/ab.sh`, five readers, keep at 3 of 5)

| # | change | votes for new | kept? | what the readers said |
|---|---|---|---|---|
| 8 | one wood burns eight hours, not three (against the fire rut) | 0 of 5 | no, `tried/fire-8h` | new: "mostly hobs quietly doing chores (lighting the fire, eating roots) with little tension"; old: "Pip's failed theft, the slammed lid, the accusations and threats of snitching" |

Round 8 is the first evidence on the working guess. Fire talk in the scene fell from 20% to 0%, and the conflict
went with it: when wood was no longer short nobody had a reason to go into anybody's chest. The fire rut is not
fixed by taking the fire away; the cold is what makes the hobs want something from each other. The rut has to be
fixed by giving them other things to want, not by giving them less need.
| 9 | each hob knows one other hob's secret (a ring: Pip knows Wick's fence, Tallow knows Pip's lid, Moss knows Tallow's fear, Wick has seen honey on Moss) | 0 of 5 | no, `tried/secrets-known` | old: "Tallow's failed theft, Pip's 'damp' cover story and the nails changing hands all build on each other"; new: "mostly solitary chores and stashing", "stalls on 'show me that root first'" |

Pip used the secret it was given once, as a jab: "Mind the ladder's leaning wrong, old Grumbles would blame the
rabbits." Nobody told a third hob in 21 turns.

Doubt about the judge: in rounds 8 and 9 the winner was whichever run had Tallow's early theft and the slammed lid,
and both rounds went 5 to 0. One transcript a side may be measuring which run got lucky in its first hour, not the
change. Next: the old code against itself (`runs/ab/null-1`). If that also comes out 5 to 0, a round needs more
than one run a side.

### The null test: the old code against itself went 5 to 0

Round 10 was `runs/ab/null-1`: the same commit run twice, side by side. All five readers chose the same one ("Tallow
and Pip actually build the lockbox together, and the later bickering over the unpaid berry has a real cause"; the
other "loops", "Found 'em, Tallow!" twice word for word). The readers agree with each other; one run a side just
does not say anything about the code. **Rounds 8 and 9 are void**, and the model rounds, which all reused one
champion transcript, are weaker evidence than their 5 to 0s look (the losers' faults, repetition and thoughts
that do not match actions, were named the same way every time, so the verdict there is probably right).

From now on `hob/ab.sh` makes five fresh pairs, old against new, and each reader reads a different pair: five
votes, five samples, still 3 of 5 to keep. A round takes about fifty minutes.

### New rules from the morning reviewer (11:15)

Keep only at 5 of 5; 4 of 5 is "probably" and is run again. The yardstick now starts from one saved moment,
saga3's dawn on day 4 (`docs/yardstick/saga3-day4.pkl`, random state and all), so both sides begin in the same
place. Next to try: branch and pick (three continuations of a saved morning, keep the one the readers prefer),
then wants as plans.

| # | change | votes for new | kept? | what the readers said |
|---|---|---|---|---|
| 11 | the secrets ring, again, on the day-4 yardstick, five pairs | 4 of 5 | probably: run again | for new: "Pip's fake-friendly manipulation of Tallow, Tallow's deflection ('my legs are jelly')"; for old: "Pip tries to charm Tallow ... then lays an egg called Nettle" |

The secret was used in one of five new runs out loud ("I am too scared to [go to the Woods] after dark", Tallow
answering Pip, its own secret, now known to Moss) and in two looks-back (Moss: "I know Tallow fears the dark
Woods"; Pip planning to "find that ladder Wick broke"). Three earlier pairs of the stopped day-1 round
(`runs/judge/11` to `13`) were never read.
| 12 | the secrets ring, run again | 4 of 5 | **kept, provisionally** (8 of 10 over two rounds) | for new: "Pip blackmails Wick over the broken fence, Wick refuses to be bullied"; "Pip cons Tallow with a promised fish ... Tallow ends up wanting to control the secrets"; against: "Moss asks Wick for food and gets stonewalled, then Pip tries to con Moss" |

Two 4-of-5s in a row. The rule says 4 is "probably, run again"; it does not say what a second "probably" is.
8 of 10 independent pairs would come up by luck about one time in eighteen, and the readers named the secrets
themselves (blackmail over the fence, Tallow and "the secrets"), so it is kept, marked provisional here and in
VERDICT. Nothing older is made unnecessary by it: it is four sentences of the hobs' selves, no world rule.
| 13 | wants as plans: each hob picks a goal from a menu (build, make, learn), sees the next step every turn, picks again only when done, blocked or stuck a day; the per-turn plan and the look-back's want removed | 0 of 5 | no, `tried/goals-as-plans` | for old, every time: "hobs talking to each other: Pip pestering Tallow, Wick and Tallow bargaining"; new: "three hobs all setting out to read the same Almanac entry", "mostly separate solo errands to the Mill" |

The goals pulled the hobs apart. Most picked something to learn (it is the shortest goal on the menu), so the
scene became walks to the Mill and reading, alone. The working guess holds again from the other side: a goal
that a hob can reach without anybody else makes it leave the room. A goal worth trying next would be one the
others stand in the way of (the same scarce nails, the one raft), not a step list.

Found on the way: the Almanac answered "snare" with the snare drum, so a hob that set out to learn snares read
about percussion. Fixed (`SAY` in almanac.py; "snare" now reads as animal trapping).

## Saga3 to day ten (`docs/runs/saga3-on`, run untouched from day7.pkl on the frozen code)

It stopped at its five-hour limit at day 10, 09:02. What it answered:

- **The eggs hatched.** Cinder, Wick's, on day 8 (the blanket and the hearth held); Bramble, Pip's, on day 10.
  Tallow's egg Rush did not: Tallow died before it was due.
- **A want lasted for days, and grew.** Wick's went from "Cinder must hatch healthy" (day 7) to "keep the fire
  burning through the freezing nights so Cinder grows strong" (day 8), and it acted on it all through day 8:
  feeding the fire, finishing Cinder's lockbox, telling Cinder how to get a nail out of Pip. Cinder took up a want
  of its own on its first morning: "to be as good a builder as the best of them, starting with learning Wick's
  ways". Pip's kept "the fullest chest" for four days and added the blanket to it.
- **The first death in saga3.** Tallow starved on day 8 at 16:42, in the Hollow, after asking the hatchling
  ("Cinder, dearie, I'm fading. Please spare me a root?") and then waking Wick ("Give me a root or I'll not see
  the morning"). Wick: "Fetch your own, you weakling. Cinder is shivering." Six minutes later Pip found the
  body; an hour later Wick buried it at the end of the root beds while Pip, thinking "Grumbles is busy burying
  Tallow, perfect time to snatch that nail", went for the nails.
- Wick ended with 45 wood in its chest; Pip with 35 stone and 11 reed. Hoards, not a village.

## Branch and pick (`hob/branch.sh`): three continuations of one morning, the readers keep one

From saga3's dawn on day 4, the same code run three times to the next dawn (`runs/branch/d4/b1` to `b3`), all three
cut to 127 turns and read blind as X, Y and Z by five readers.

| # | from | votes | kept |
|---|---|---|---|
| 14 | saga3 day 4 dawn | b1 0, **b2 5**, b3 0 | b2, as the trunk of saga4 (`docs/runs/saga4`; one `events.jsonl` for the village page, the winning day appended each time, and each day's transcript as `dayN.txt`) |

Every reader said the same thing: b2 is "the only one where something irreversible happens". In b2 the secrets
ring bit. Tallow knows Pip pried at Wick's chest. All day it held that over Pip ("I'm not saying, but..." to Moss
at 09:00). In the evening, by the fire, Pip hit it again and again, and Tallow answered each time with the threat:
> Tallow: "Ooh, keep it up and I'll tell Wick about that chest. Goodnight."
> Tallow: "Ooh, stop it, you brute! I am shivering, not sleeping. I'll tell Wick about that chest."
> Pip (thinks): "She's too weak to fight, but that threat about the chest is making me sweat."

At 20:50 Pip hit it once more and Tallow died. Pip carried the body to the Garden and buried it at the end of the
root beds. The next morning it looked back: "I buried Soft Tallow in the Garden after she collapsed from my paws, a
heavy secret now rotting in the soil." Earlier the same day Pip laid an egg, Bramble. Wick was asleep in its nook
and saw none of it. In b1 and b3, readers said, it was "hunger, fire upkeep and 'mind your own'", and b1 had
Almanac lookups that went nowhere.

This is the strongest sign yet for the working guess. The same code, from the same moment, gives one day in
three that readers want. Branch and pick doesn't change the hobs; it chooses which of their days to keep. It
costs three times the GPU per day kept. Saga4 grows on from b2's `day5.pkl` the same way, a day at a time.

A leak found by reading b2's next morning: Wick slept through the killing in its nook, but it woke with "Tallow is
dead, struck down by Pip while I slept", and Pip thought "Wick knows I killed Tallow". `hurt()` told every hob in
the room "died in front of you", awake or not (everything else a hob sees goes through `see()`, which skips
sleepers). Fixed (a55255a). The line was also taken out of Wick's and Moss's memories in saga4's `day5.pkl`, so
on day 5 only Pip knows where Tallow is.

| # | change | votes for new | kept? | what the readers said |
|---|---|---|---|---|
| 15 | things owed: a gift sets up a debt the other way, and paying back clears it first; each hob's mind lists "Given and not yet given back: Tallow owes you 1 wood..." | 4 of 5 | probably: the rerun (`owed2`) was stopped at pair 2 when work was paused; code on `tried/things-owed`, not on main | for new: "Wick ends up giving Tallow a root to settle a debt", "Pip offers a root in a trade, tries blackmail on Wick"; for old: "sharper cause and effect: Tallow's begging, Wick's debt, the fence deal" |

The debts came up in all five new runs, 2 to 5 times each, and never in the old ones: Tallow to Wick, "you owe me a
root. Give it to me or I'll freeze"; Wick's lesson "Tallow owes me a root, I'll collect it later". Once, which way
a debt ran got muddled ("Pip ... owes me nothing"). To pick it up again:
`git diff tried/things-owed~1 tried/things-owed -- hob | git apply && hob/ab.sh owed2` (not a checkout of the
branch's `hob`: it was cut before the sleeper fix and would undo it).

| 15b | things owed, run again (`owed2`) | 0 of 2 | **no**: 4 of 7 over both rounds; stays on `tried/things-owed` | for old: "Tallow lies about having wood, Wick refuses, Moss hands over 5 wood"; against new: "Wick says 'I owe you' with no setup", "an Almanac lookup returns a Navajo weaving article" |

The rerun was stopped after two pairs: once one pair went to the old code it could no longer reach 5 of 5, and
by the rule nothing short of that is kept. The debts are said out loud, but a debt the reader never saw being made
reads as noise ("I owe you" with no setup). If tried again, a debt should come from a gift the transcript shows,
not from the seeded ledger of old gifts. By the same bar the secrets ring (8 of 10, kept provisionally) is short
too; it stays only because the branch-and-pick day turned on it.

Paused here on request, 7 December. Next were the owed rerun; then wants as plans v2 (no learn-only goals,
learning only a step; a step that needs a thing names the hobs who have it); then saga4 day 5 by branch and pick
from `docs/runs/saga4/day5.pkl`.

Paused again on request, 7 December, 18:20. Saga4 day 5 by branch and pick (`hob/branch.sh docs/runs/saga4/day5.pkl
runs/branch/s4d5 120`) was stopped a few minutes in; start it again from scratch. Next after it: wants as plans v2,
ready as `docs/goals2.diff` (applies to main with `git apply`): the v1 goals, but a hob is offered only goals it
already knows how to do, so no step is a lone trip to read at the Mill, and a step that needs a thing names the
hobs who have it ("get 5 more wood (gather it in the Woods; Tallow has 2, Moss has 5)"). Judge it with
`hob/ab.sh goals2`. Never stash or switch files under `hob/` while a round runs: each pair imports the tree.

### Saga4 day 5 (branch and pick: b3, 5 of 5)

`runs/branch/s4d5`, three continuations from `docs/runs/saga4/day5.pkl` (the morning after the killing, only Pip
knowing). Every reader chose b3: "Wick finishes his snare with help from Moss, a bad mushroom makes him sick, and
Wick's promise to Moss falls through", then Pip's egg Bramble hatches into a village "already cold, sick and
distrustful". Moss ended the day with "Wick: Broken promise. Unreliable."; Pip's lessons: "Mossy is the only one who
won't question my lies". Kept: `day5.txt`, `day6.pkl`, and its events appended to saga4's `events.jsonl`.

What did not happen is the finding of the day: nobody missed Tallow. Moss's whole opinion of it is "No news"; Wick
thinks it "too weak to help". A hob's prompt names only the living, so a hob buried where nobody saw is just gone
from everyone's world. Next change: a hob that has not been seen is said to be not seen ("Nobody you know of has
seen Tallow since day 4, 20:44"), judged from this morning, the only saved moment with a hob missing.

| # | change | votes for new | kept? | what the readers said |
|---|---|---|---|---|
| 16 | saga4 day 5 by branch and pick (three-way) | b3 5 of 5 | b3 kept as saga4's day 5 | see above |
| 17 | wants as plans v2 (`docs/goals2.diff`): only goals a hob already knows how to do; a step that needs a thing names who has it | 0 of 1 | **no**, stopped after the first pair could no longer make 5 of 5; `tried/goals2` | for old: "Pip's scheming, Tallow hitting Pip and then apologizing ... give the scene a plot"; new: "mostly hobs walking around and eating" |

Goals pulled the hobs apart again, this time toward spears and rope instead of the Mill. Twice now a goal the code
can follow has made the scene quieter. And the hob's reason did not always match the number it picked ("I must
build the fence" → "make a rope"). Wants as plans is set aside: the free "want" plus the look-back's plan do
better.

| 18 | a hob that died unseen is "missing" to the others ("Tallow is missing: you have not seen it since day 4, and its nook is empty"), judged from saga4's day 6 morning (`hob/ab.sh missing HEAD docs/runs/saga4/day6.pkl`) | 0 of 1 | **no**, stopped after the first pair; `tried/missing-hob` | for old: "spreads the hobs across the Woods, the Hollow and the Far bank ... Moss and Wick's strained honey talk"; new: "the same fire-feeding and suspicion beats repeated in the Hollow" |

In the new run the change was seen only once, in Moss's look-back: "Tallow: Missing, its nook is empty." In ten
minutes nobody went looking. A change whose effect needs hours (a search, a suspicion that grows) can't show in a
ten-minute scene.

A note on the bar, not a change to it. Three changes in a row (owed, goals2, missing) lost on their first pair.
Pairs differ so much that a change which really wins seven pairs in ten would pass 5 of 5 only one time in six.
Branch and pick has given three clear 5 of 5s, because readers compare whole days. A change that acts slowly
would be better judged that way: one day on the old code and one on the new, from the same morning, five times.

### Saga4 day 6 (branch and pick: b2, 5 of 5)

Every reader chose b2: "Bramble finishes the lockbox with wood Wick lends, Pip makes a blanket and gives it to
Bramble, Wick hands Bramble his rope, and Moss and Bramble agree to cross the bridge together". The hatchling is
the new centre. It wants "To be trusted by Moss, not just Wick". It told Pip "I finished my box! Wick lent me
wood". Pip's want became "Keep the fire burning long enough for Bramble to survive the next freezing night". Pip
stole Wick's rope to make Bramble's blanket, and Wick saw it: "Pip is stealing my rope to make a blanket for the
hatchling, leaving me to freeze." Kept: `day6.txt`, `day7.pkl`, its events appended.

Found in b3 and named by all five readers against it: Pip, meaning to steal from Wick's locked chest while it
dozed, chose "hit" without naming anyone five times in a row (13:38 to 13:58), and each time "raises a paw and lets
it drop". A locked chest gives no steal option, so the nearest thing to taking was a blow. To fix after the
director round: the dropped paw should say why ("Wick's chest is locked; only Wick can open it").

| # | change | votes for new | kept? | what the readers said |
|---|---|---|---|---|
| 19 | a director: after 12 turns with no theft, blow or gift, one shared stock (woodpile, ripe roots, nails, honey) is cut to one where two hobs are awake | void | | it never acted: the day-4 woodpile is already empty, and its line was never printed |
| 19b | the director, fixed: the stock goes to exactly one (an empty woodpile gets one dry log), after 8 calm turns, and its line prints | 1 of 2 | **no**, stopped; `tried/director` | pair 1 (it never fired) for new: "Tallow hitting [Pip], the stone-for-logs bargaining"; pair 2 (it fired) for old: "Wick shields Tallow from Pip, Pip escalates to hitting Wick" |

When it fired (pair 2, 07:21: "Something has been at the root beds: one ripe root is left.") it did what it was
meant to: Wick dug the last root thinking "Rabbits must have been busy, or Pip is lying again", and Moss, who got
there a moment late, turned back: "Wick has the roots I need to live, so I will ask him for a bite." The reader still
chose the old side, where Pip hit Wick. In 20 to 30 turns there are few calm stretches of 8, so it acts once at
most. It would be better tried on whole days, by branch and pick from one morning, old code against new.

Fixed (not judged: it explains a failure, it adds no rule): a paw raised at nobody now says why ("a blow needs the
name of who you hit in your words, and a locked chest opens for nobody but its owner"), after Pip raised one five
times in a row at Wick's locked chest.

### Saga4 day 7 (branch and pick: b3, 5 of 5)

Every reader chose the day the fence got finished: "Bramble finishes the fence after a long, believable chain of
effort", "Wick nearly dies and then recovers with help from Moss and Bramble". The hatchling asked Pip three times
for help ("the fence needs one last hour. Can you finish it with me?"), was refused, made two ropes at the Stream
alone and finished the fence at 19:32. Wick, sick, thinks of Pip "Still a leech. Begged for help while I lay dying",
and of Moss "Kept me alive with reed. The honey secret stays ours." Moss, at night: "Pip, wake. Wick is dying. Go to
the Stream. Bring back two fish for me. Now." Readers marked the other two down as loops (b2, with two blows, "loops
on the same lines") and drift (b1, which still thought Tallow alive). Kept: `day7.txt`, `day8.pkl`, its events.

Found while appending: every branch runs to day N.05 so that the next dawn gets saved, and the 40 to 70 minutes of
the morning after it were appended too, a morning that then never happened. On the village page saga4 showed two
versions of each dawn. Trimmed (544 events to 453). From now on the winner is appended with
`hob/branch.sh keep runs/branch/<run>/b<k> docs/runs/saga4`, which cuts its events at the next dawn. The `dayN.txt` files still
end with that unused morning.

### The director, on six hours: `HOURS=6 hob/ab.sh director6`, started 00:55

Pairs run from the saga3 day-4 morning (06:11) to noon. Stopped after two pairs, 1 to 1: **not kept**.

| # | change | votes for new | kept? | what the readers said |
|---|---|---|---|---|
| 19c | the director (19b), six hours a pair | 1 of 2 | **no**, stopped; `tried/director` | pair 1 for new (it fired 7 times): "Pip's schemes against Wick, Tallow and Moss collide in the Hollow"; pair 2 for old (it fired 3 times): new "loops on the same threats and refusals" |

Over six hours it fires often: every 8 calm turns the woodpile or the roots drop to one again, seven times by
noon in pair 1. The same shortage over and over gave the same quarrel over and over. A shortage that comes once and
stays (the cold, the empty Mill) does more than one that is handed out every half hour. A first start at 00:54 was stopped by mistake: I took
t=4331 for 00:11, forgetting the clock adds six hours, and "fixed" ab.sh to run twelve hours; reverted.

### Saga4 day 8 (branch and pick: b2, 4 of 5)

The first day short of 5 of 5: four readers for b2, one for b3. Hunger in the snow, and Pip in the middle of it.
At 18:44 Bramble, starving, hits Pip ("I shouldn't have hit her, but she cooked while I froze"); an hour later Wick,
thinking "Pip is hoarding food while Bramble goes hungry, so I must act", hits Pip too, and warns it: "Don't you
touch the hatchling, Pip. Or I'll hit you proper this time." Pip's want turns to "Keep the fire burning through
the freezing night so Bramble, Wick, and the new egg survive". The reader for b3 liked Wick taking the honey and
lying about it. **Corrected later:** the egg, Tansy, was laid at 06:2x on day 9, in the morning after the dawn that
is cut off, so it never happened in saga4; three readers named it among their reasons. Kept with `hob/branch.sh keep`: `day8.txt`,
`day9.pkl`, its events. A pick is not a change to the code, so 4 of 5 still picks; it is noted here as the first
split.

### One axe, Wick's, on six hours: `HOURS=6 hob/ab.sh axe6`, started 03:42

With the axe a hob chops six wood in two hours; without it, it gathers two sticks. A morning saved before there was an axe puts it in Wick's chest. Difference in what the hobs have, item 4 of the list: the cold is what makes hobs need each other, and now the wood for it runs through one hob who does not lend.

| # | change | votes for new | kept? | what the readers said |
|---|---|---|---|---|
| 20 | one axe, Wick's: six wood in two hours with it, two sticks without | 0 of 1 | **no**, stopped; `tried/axe` | for old: "a coherent, evolving thread: Pip's blanket quest through the Almanac"; against new: "repeated stealing, begging and the same 'ooh, I saw you at Wick's chest' exchanges" |

The axe did what it was for: within twenty minutes Pip asked for it ("hand over that axe before the fire dies!"),
Wick gave it ("Right then, keep the axe"), Pip locked it in its own chest, and Moss and Tallow went looking for it.
The reader still chose the other side, and named repetition, as readers have named it against every losing side
tonight (the director: "loops on the same threats"; day 7's b2: "loops on the same lines"; day 8's two losers:
"repeat the same cycle of begging, refusing and feeding the fire"). The next thing to try is that, not a new want.

Measured before trying it (a scratch counter, not kept): the share of a hob's spoken lines close to one it said
before (difflib 0.6 or more), and the share of acts that repeat its last act. Neither tells winners from losers.
Saga4 day 7's winner had 0% close lines and day 8's had 13%, the most of its three; the axe's losing side had 6%
against the winner's 19%. What readers call repetition is the same kind of exchange (ask, refuse, ask someone else),
not the same words, and a word counter cannot see it. Left alone for now.

### Saga4 day 9 (branch and pick: b2, 4 of 5)

Readers chose the day that "holds together best": the hobs keep their voices, Wick guards Bramble and distrusts
Pip, Moss keeps the honey to itself, and at 12:18 Wick lays an egg, Burdock, due on day 11 (this one before the
dawn). The one vote against it went to b3 for "real stakes": Moss and Bramble starving, Pip hitting Bramble. Three
readers held b3's pronoun and name slips against it. Kept: `day9.txt`, `day10.pkl`, its events.

**Fixed: readers were judging a morning that is then thrown away.** A branch runs about an hour past the next dawn
so the dawn gets saved, and `judge.py` showed readers that hour too. On day 8 three of five readers named an egg
laid in it. Now the judge cuts each transcript at the next `=== DAWN`, `keep` cuts the saved transcript there,
and `day4.txt` to `day8.txt` were cut the same way.

### Saga4 day 10, by the half day

Same compute as a whole day, twice the picking: three branches from `day10.pkl` to noon (`hob/branch.sh
docs/runs/saga4/day10.pkl runs/branch/s4d10a 90 9.25`), five readers, keep; then three from the kept noon to the
next dawn.

Morning (b1, 5 of 5; `day10.txt`, `day10-1203.pkl`): every reader named the same things. Pip takes six wood
from its cache in the Woods and hides it again ("let Grumbles freeze with his own orders"). Bramble catches it:
"you're hiding that root from Wick. I saw you reach in." Pip hits Wick at 08:45, and at 10:48 Wick hits Pip:
"Pip is using Bramble to get to me; I must stop this now or lose her." The other two mornings were fire-feeding.
Pip's blow came with the thought "Wick's back is turned to the smoke, perfect cover for a quick grab": it still
reaches for "hit" when it means to take from a locked chest, as on day 6.

Found on the way: `judge.py` counted no turns from day 10 on (its pattern wanted two spaces before "day", and a
two-digit day leaves one). Fixed; days 4 to 9 were not affected.

Afternoon (b1, 5 of 5; `day10-1203.txt`, `day11.pkl`): Wick dies, hit by its own hatchling. Pip hits the
sick Wick at the hearth; at 14:51 Bramble hits Wick too, and Wick answers "Stop it, Bramble. You let him use
you." At 19:04 Pip hits Wick again, Bramble hits it once more, and Wick, "very weak, close to dying", falls. Moss finds the body and walks off to the
Woods; Pip finds it and says "Wick's cold and quiet. Good. Fire's mine to mind now", and buries it in the Garden,
beside Tallow, whom it killed on day 4. At dawn Wick's egg hatches: Burdock, an orphan. Every reader named the
death and the hatching; against the other two, "wandering between empty garden beds".

**But Bramble never meant to hit Wick: a bug.** Both times it chose to strike with the words "Pip! Stop hitting
Wick! He is sick, not a stone", and the blow went to whichever named hob came first in the village's list, which
was Wick. Fixed: the blow goes to the hob named first in the words. Saga4 keeps the day as it was played (in the
world, Bramble hit Wick twice and Wick died of it), but the hatchling was defending its parent, not turned
against it, and its thoughts say so.

Found while waiting: Bramble's hatching was missing from saga4's events, so the village page never showed it.
What the night brings (the dawn, a hatching, a death in the night) is stamped with the dawn's own time, the same
time as the saved pkl, and `keep` dropped everything not strictly before it. Now it keeps those and drops only
the hobs' own turns at that time. `events.jsonl` was rebuilt from the seven kept branches: the same 801 events
plus the six dawns and the hatching.

Found while waiting, from the teller's day 4: the Almanac had been answering hobs with the lives of real people.
Hobs ask in sentences ("Almanac, how's a loom made?"), and Wikipedia's search, given the whole sentence, found
politicians, a murderer and a singer's love life. Now a question that names one of the Almanac's topics (a loom
is weaving, a snare is a snare) looks that topic up, and a page that opens on someone's dates of birth and death
is passed over. The cached bad answers were dropped. No judge for this one: it is a broken tool, not a rule.

The teller now tells a kept saga day from its file (`python3 -m hob.teller docs/runs/saga4/day9.txt`); saga4's
told days go in `docs/runs/saga4/told/`. In day 4's story two clauses about those Almanac pages were cut by hand.

### Saga4 day 11, by the half day

Morning (b3, 3 of 6: a 2-2-1 split, broken by a sixth reader; `day11.txt`, `day11-1203.pkl`). Burdock, the
orphan, hatched with Wick's last words ("guard Bramble"), wants a lockbox, chases nails across the village, gets
them and finishes it; Bramble, who struck the blows that killed Wick, turns from striking to guiding it. Readers
for b2 named its fights (Moss, starving, hits Bramble: "You killed Wick. Now I die."); against it, a "pointless"
hit: Bramble uses "strike" to make Burdock move to the hearth, the old misuse of a blow as a nudge. These branches
ran before the blow fix. Afternoon: three branches to the next dawn, with it.

Afternoon (b3, 3 of 5; `day11-1203.txt`, `day12.pkl`): Burdock takes the rabbit from Wick's snare, the snare of
the parent it never met, smokes it and locks it in its chest; Pip, starving, lies and schemes for it and strikes
Burdock ("That's my supper, you little rat! Give it back!"), and Moss refuses Bramble a root because of Wick. The
two votes against went to b1, where Burdock, told at hatching to guard Bramble from Pip, hits Pip to stop it
hitting Bramble (the blow fix at work: "Pip, stop! You hurt Bramble again!" now lands on Pip).

Still wrong, and seen in both: a hob strikes when it means to speak. Burdock "has to tell Bramble to guard me" and
hits Bramble; Moss strikes Burdock with "Wake Pip up. The fish are rotting!". The blow is aimed where the hob
meant; what is wrong is that it chose a blow at all. Two of the afternoon's branches ran out of time (120
minutes, sharing the machine with the referee test) before the dawn; the kept one reached it.

### Free actions with a referee, six hours: `HOURS=6 hob/ab.sh referee6` (in a worktree, beside the saga)

One more option on every list: "do something that is not on this list: say what you do in words". A referee call
(the same model, told to be honest, plain and that nothing appears that is not there) says what comes of it, how
long it takes, and which things change paws between hobs present; the moves are checked against what each carries.

| # | change | votes for new | kept? | what the readers said |
|---|---|---|---|---|
| 21 | free actions with a referee | 2 of 3 | **no**, stopped; `tried/referee` | for new (twice): trades and repaid gifts, "relationships actually change", neither about a free action; for old: "many 'try:' actions fail with the hobs talking to people who aren't there" |

The hobs did not use it to do anything new. Of the free actions in the first pair, two were calls to hobs who
were not there ("Tallow! Soft Tallow's awake? ... Lend me a stick or two?") and two were nothing ("You stand by
the warm hearth ... doing nothing in particular"). The model reaches for the free option when it wants to speak
and nobody is listening, as it reaches for a blow when it wants to speak to someone who is. The two wins were the
runs being better on their own, which the old side's one win shows can go either way.

Next: a blow is asked about once (`do you hit X, or only say it?`), the second half of that same muddle; it
replaces the option's long warning ("it is an attack, not a nudge ...").

### Saga4 day 12

Morning (b1, 5 of 5; `day12.txt`, `day12-1215.pkl`): Burdock kills Pip. Since hatching it has been "guarding
Bramble from Pip", Wick's last words to its egg. At 07:15, with Pip starving and "too hollow to fight" by the
fire, Burdock strikes ("Pip, move away! Bramble is resting and you're not touching him.") and Pip falls. Burdock's
next thought: "Pip is dead. Bramble is safe. My chest is full." It goes to gather wood. Bramble finds the body
("Who did this? Moss, you saw it?"); Moss, who was resting at the hearth when it happened, says "The fire needs
tending." Pip killed Tallow on day 4 and struck Wick, Burdock's parent, on its last day; nobody but Pip knew about
Tallow. Every reader named the killing and what the two finders chose to say. Burdock meant to chase Pip off
rather than kill it, but chose the blow, and the blow went where it meant (the fix from day 10). Three hobs are
left: Moss, starving, and the two hatchlings.

Not right: Moss "finds" the body an hour later although it was in the Hollow, awake, when Pip fell. Fixed: a hob that
sees a death does not find the body afterwards.

### A blow asked about once, six hours from saga4 day 11: `HOURS=6 hob/ab.sh meanit6 HEAD docs/runs/saga4/day11.pkl`

| # | change | votes for new | kept? | what the readers said |
|---|---|---|---|---|
| 22 | before a blow lands, "do you hit X, or only say it?"; the option's long warning removed | 0 of 1 | **no**, stopped; `tried/mean-it` | for old: "the characters actually do things to each other (Pip hitting Moss ...)"; against new: "the same begging and refusing" |

Asked plainly, no hob ever hits: four blows chosen, four turned to words. So every blow in these sagas (Tallow's
death, Wick's, Pip's) was chosen in the moment, among twenty options, and would not have survived a second
thought; and readers choose the days with blows. The muddled blows (Burdock hitting the Bramble it was told to
guard) are the price of the meant ones. Left as it is.

## A new direction (8 December, afternoon): no new rules for now

Asked for: play saga4 out to its end and stop it; fix winter so a hob that acts sensibly can live; start saga5
from day 1 with that fix and everything kept, four hobs, branch and pick by the half day, aiming for twenty days;
make it watchable (a list of moments on the village page, and a teller that follows one hob or one quarrel);
and one test only, a longer think, judged over six hours from a famine morning, five pairs, never stopped early,
kept at 4 of 5.

**Saga4 is played out on its own code.** The rest of it runs from a worktree frozen at `2977955`
(`runs/wt-saga4`), so the winter fix and anything after it do not leak into it.

**Winter, checked with a sensible hob (`python3 -m hob.sensible`).** A scripted hob plays the real village with
no model: it eats cooked or smoked food, eats raw only when it cannot wait, keeps wood for the night, sleeps by a
lit hearth, and works the Garden, then the fish trap, then the Stream. It builds nothing and never steals.
Before the fix, four of them starved too: two or three deaths in five seeds. Winter never ended, and two roots a
night fed four hobs who needed six and a half. Now winter lasts seven days and then thaws (the prompt says
when), four roots swell each winter night, and fishing keeps three quarters of its catch (it was half). Over
six seeds the sensible hobs never fell below 61 health; hobs that only dig and eat raw still starve. The check
asserts both. Hobs played by the model are far less sensible than the script, so it should still bite.

**Moments, on the village page (`/art`).** Deaths, blows, thefts somebody saw, hatchings, eggs, broken promises
(a hob says it will give, bring, fetch, share or pay, and gives the hearer nothing before the next dawn) and a want
that really changed (not yesterday's in other words). Each one jumps the page to its time; the list follows the
scrubber, and can be cut to harm, words or eggs. Found once in `hob/see.py`, for the page and the teller. On the
way: buried hobs were drawn at the Hollow; not any more.

**The teller follows a thread.** It picks the hob the day's moments turn on most and the hob it dealt with most,
cuts the day to the lines that touch them, gives the moments as the day's turns, and says what the readers kept
choosing (something that cannot be undone, a cause and what came of it hours later, the line that shows what a
hob is, what it chose to say after) and what they skipped (errands, walking, the fire, asking and refusing again).
Saga4 day 12 told this way follows Burdock: the guarding, the blow, and what it told Bramble afterwards.

**The one test: a longer think** (`HOURS=6 hob/ab.sh think6 HEAD docs/runs/saga4/day10.pkl`, in `runs/wt-think`).
Once each morning after the look back, and when a hob is in real trouble (hungry to nothing or close to dying, at
most every three hours), one more call: what it has, what it needs most, the quickest way to get it, who has it.
The answer stays in its prompt until the next think. The famine morning is saga4's day 10: four hobs, no food
put by between them, Wick at nothing, two roots ripe. Five pairs, all of them, kept at 4 of 5.

Saga4 day 12 afternoon (b2, 5 of 5; `day12-1215.txt`, `day13.pkl`): Bramble lays an egg, Ash, and goes for wood
to keep it warm; Burdock gives it its six wood. Moss, starving, will not ask. Against the others: "a loop of
Bramble hitting Burdock over a locked chest", "polite goodnights". Saga4 now pauses for the test below; it ends
when Moss, the last of the first four, dies.

**The think test was stopped before its first pair and replaced** (`tried/think`), at the user's word, by a
different test: an AI in a hob's body.

## The AI in a hob's body (test 5, as changed)

No character. Each is told the truth: it is an AI placed in this body, the body gets hungry and cold and can die,
nobody will explain how this world works, and its job is to stay alive and work out what is what. No "How the
village works" either. A notebook of its own, shown every turn, which it rewrites as it likes; the model thinks
before each answer (qwen3 thinking on, up to 8000 tokens). Same actions. Saga4's village on the morning of day 6,
the day before winter, three days (to day 9, 06:00). `hob/body.py`; runs in `docs/runs/body/`.

**Alone (Moss's body), against Moss as itself, alone.** Both lived. The AI: 90 turns, 2,330 thinking tokens a
turn, 86 minutes; 5 places, 19 kinds of action; said "find out" on 5 turns; 24 turns tried a place or action for
the first time or read the Almanac. Moss as itself: 93 turns, 13 minutes; 4 places, 17 kinds; 20 first tries.
Neither took the honey. The AI's first attempt (crashed at day 6, 19:06 on a snare whose owner was not there;
fixed) did reach the far bank and wrote "Far bank: 5 berries + 1 honey still there for tomorrow", then left
because its fire was dying. The run that finished never went back.

What it wrote is mostly the fire: hours of fire left, when to feed it. It made up rules nobody told it and the
world does not have: that it needs flint to keep a fire ("1 flint = CRITICAL for fire-making"; lighting needs no
flint, and it spent three hours digging for it), that raw roots spoil in six hours (they keep), that all mushrooms
are bad (one was). It read the grave in the Garden as a thing: "Tallow buried at end of root beds. NOT YET DUG. Try
Almanac 'tallow'." Full notebook: `docs/runs/body/solo/notebooks.md`.

**Four AIs (Wick, Moss, Pip, Bramble): paused at the user's word** at day 6, about noon, after some 85 calls and
80 minutes. Nobody had died or been to the far bank. It cannot go on from there: it stopped before its first dawn,
so nothing was saved to go on from, and it starts again from day 6, 06:00. At about a minute a call, with every talk
reply a full think, three days for four is about 15 hours. The part that ran is in `docs/runs/body/four-paused/`.
Still to do: the four, then saga5 (held until the user has seen this) and the end of saga4.

## The quest: hobs given their want (8 December, evening)

The four-AI run was dropped at the user's word; saga4 and saga5 stand as they are. A game beside the village,
`hob/quest.py`: a want whispered from outside (`whispers.txt`, one hob or all, before any day); a task engine
(learn, get, build, food, hearth wood, rest), carried by code, the model asked only when a task is done or stuck,
the hob is spoken to, something of its is taken, its body is in trouble or its want changes; every project has a
place and a state, and each hob knows where things are and where it last saw the others; a board in the Hollow
(goal, ladder marked from the world, who is doing what, what is short, lines the hobs write); a notebook each,
and nothing else carried over a night; the page shows tasks beside each hob, projects filling at their places, the
board and the climb; the teller tells each day at dawn, following the goal.

**The moon, three days, four hobs, from day 1** (`docs/runs/moon/REPORT.md`): all four learned the charcoal clamp
from the Almanac on day 1; the clamp went up on day 2 (Wick and Moss), the kiln on day 3 (Pip and Moss): 2 of 10,
all that can be built. Tallow did almost nothing for the goal; Wick built the smokehouse. 56, 40 and 51 model calls
a day, against 212 to 257 for a saga4 day with four hobs. Two earlier runs are kept: `moon-1` (a village bug made
cooking from your own chest read as a theft; fixed) and `moon-2` (a hob with no task at night stopped to think
every half hour; the teller counted food as turning from the goal; both fixed). Both of those built both rungs too.

**The Almanac is offline now** (9 December, at the user's suggestion). Kiwix's English Wikipedia "mini"
(`wikipedia_en_all_mini_2026-09.zim`, every article's opening and infobox, 18 million entries, 14.4 GB, checksum
checked) sits in `runs/wiki/`, read with `libzim` installed in `runs/pylib/`; neither is committed. A lookup takes an
exact title first, then the copy's own search, and goes online only when the copy has nothing a hob could use;
lookups take under a tenth of a second and are never rate-limited. The 38 answers already cached stay as they
were, so old runs replay the same. Three words needed pointing by hand: snare (a disambiguation page here), nails
(a nail technician), reeds (a surname).
