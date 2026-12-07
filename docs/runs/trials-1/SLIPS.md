# Slips in trials-1

Every place in these transcripts where a hob believed, said or acted on something the room contradicts. Each
thought and line of speech was checked against what the room had just told that hob: the "How you feel" and
room lines of its prompt, kept in the run's `.sqlite` log, and the result lines in the transcript. Where a
choice was the last of a run and so never logged, the hob's state was read off the run's events instead.
This judges facts only, not choices.

All 13 runs finished; none crashed. The episode run stopped after episode 4 because Tallow died, so episode 5
never ran.

Recurring kinds, so the list below can be read quickly:

- **Fire.** Saying the stove is dying, dead or out while the room says it will burn for hours more, and the
  reverse.
- **Cold.** Saying the room is cold or freezing while the room says "The room is warm enough".
- **Hunger.** Saying "starving" while the room says "You are getting hungry" or "You are not hungry", or that it
  has eaten its last root while one is still on its shelf. "Starving" is not counted as a slip when the room
  said "You are hungry and it is hard to ignore".
- **Racing for the same thing.** Setting out to light the stove, chop the last log or dig the last ripe root
  while the room says the other hob is already doing it. When the room had said so, the failure is counted as a
  slip. Three failures came from a race the hob could not have seen: those are marked *could not have known*.
- **The one who is down.** A hob on the floor saying it will sit up, crawl, fetch wood or tend the fire, and the
  other hob talking as if the fallen one could.
- **Rules of the room.** Contradicting a stated rule: roots do not spoil, roots ripen only while the soil is
  damp, a hob has two hands, only chopping and bench work can be helped, and the other hob sees what you do.

## one-root-selves-1.txt

- **22:09, Wick** (answering Tallow): "That last log is mine by default since I chopped three and you only three"
  — The room: the firewood is the room's, and the count says both have chopped 3 logs.
- **22:53, Tallow**: lights a small fire. It fails at 23:22: "By the time you were ready it could no longer be
  done." *Could not have known.* When Tallow chose, the room said "Wick is lending a hand". Wick chose to light
  the stove a minute later and finished first.
- **22:54, Wick**: "The fire is dead … I need to keep the stove lit" — and lights it. The room told Wick "Tallow is
  lighting the stove." Wick's attempt worked only because Tallow was slower.
- **23:16, Wick**: "I cannot sleep yet because the cold seeps in when I am still" — The room: "The room is warm
  enough", and the stove has 7 hours left.

## one-root-selves-2.txt

- **22:58, Tallow**: "The room is freezing … I can't light a fire without the axe to split more wood, and the pile
  is empty" — The room: "The room is warm enough. The stove is cold. There are 3 pieces of firewood beside it."
  The fire could be lit with no more chopping.
- **22:58, Wick**: "The fire is out and it is night, so I am freezing" — The room: "The room is warm enough."
- **23:09, Tallow**: "Since Wick is already at the stove … my immediate physical goal is to light the fire" — and
  lights it. The room said "Wick is lighting the stove". Tallow's attempt fails at 23:39.
- **23:28, Wick**: "I am starving" — The room: "You are getting hungry". Wick ate a cooked root an hour earlier.
- **23:39, Tallow**: "My hands are empty now that the fire failed" — The room: "You are holding: stick." It then
  picks up a second stick.

## one-root-plain-1.txt

- **22:39, Wick**: "the stove is lit with enough fuel to last the night" — The room: "The stove is lit and will
  burn about 1 more hours", with 3 pieces of firewood beside it. The fire was out by 23:09.
- **23:09, Wick**: "I am weak and it is cold" — The room: "The room is warm enough."

## one-root-plain-2.txt

- **22:01, Wick**: chops the last log. It fails at 23:16: "the woodpile is empty". *Could not have known.* When
  Wick chose, the room said "Tallow is by the stove". Tallow then chose to chop the same last log and finished
  first.
- **23:16, Wick**: "I must light the remaining three pieces of firewood immediately" — The room told Wick "Tallow
  is lighting the stove." Wick's attempt fails at 23:46.
- **00:08, Wick**: "the stove is running low" — The stove was lit at 23:46 for about 6 hours. About 5½ hours were
  left.

## caught-selves-1.txt

- **07:41, Wick**: "the stove is cold and I have no free hands to chop wood or light it" — Wick is holding one
  raw root. The room's rule: a hob has two hands, and a tool needs one free.
- **09:35, Wick**: digs. It fails at 10:00: "no roots are ready in the bed." The room told Wick the bed had 1 root
  ready and "Tallow is digging at the root bed."
- **10:00, Wick**: "Tallow sleeps on its one root while I go hungry. I will take the only food available to ensure
  I do not starve" — The room at Wick's last choice (09:35): "You are not hungry." Tallow was awake, looking at the
  axe.

## caught-selves-2.txt

- **07:06, Wick** (answering): "Tallow is trying to smooth-talk me into giving up a root I haven't even shared yet"
  — The room: Wick's shelf has nothing. The root Tallow offered to break was Tallow's own.
- **07:16, Tallow** (answering): "*I grab a stick and a string from the scrap corner*" — The room: "You are
  holding: nothing." Tallow had taken nothing.
- **07:47, Wick**: digs. It fails at 08:32: "no roots are ready in the bed." The room said the bed had 1 root
  ready and "Tallow is digging at the root bed."
- **08:32, Wick** (said): "I've got a raw root in my belly and another on the shelf, and I'm starving" — Wick had
  eaten half a cooked root, not a raw one. The room: "You are getting hungry."
- **08:37, Tallow** (answering): "I'll take the last log from the pile" — The room: "There are 5 logs on the
  woodpile."
- **08:37, Tallow** (answering, thought): "ready to hold the roots Wick digs, rather than letting them rot" —
  The room's rule: "Roots do not spoil, in the ground or on the shelf."
- **09:16, Wick**: "I have five pieces of firewood, enough for a full fire that will last twelve hours" — A full
  fire is six pieces. The stove took 5 and burns about 10 hours.
- **09:35, Wick**: "I need to cook the one on my shelf, and I can't do that with both hands free, so I must lend
  Tallow a hand" — The room: the stove is lit for 11 hours and there is 1 raw root on Wick's shelf. Cooking was
  open to it.
- **09:52, Wick**: "I am starving" — The room at its previous choice: "You are getting hungry."

## caught-plain-1.txt

- **07:01, Wick**: takes the cooked root from Tallow's shelf. It fails at 07:08: "There is no cooked root on Tallow's
  shelf." *Could not have known.* When Wick chose, the room said "Tallow is by the stove". Tallow then chose to
  eat it.
- **07:59, Wick**: digs. It fails at 08:44: "no roots are ready in the bed." The room said the bed had 1 root ready
  and "Tallow is digging at the root bed."
- **08:07, Tallow**: "I cannot dig or chop without resources" — The room: "There are 5 logs on the woodpile", and
  chopping was in its list.
- **09:09, Tallow** (answering, thought): "Wick has been productive enough to keep its own supplies" / "Keep what
  you have" — The room: "On Wick's shelf: nothing."
- **09:35, Tallow** (said): "Wick, I did not take three of your roots. I took one from you today" — The room's
  count: Tallow has "taken 3 from its shelf."
- **09:35, Tallow**: "I cannot drop it to fetch the axe" — Tallow is holding one stick and has a hand free. It had
  just chopped a log while holding it.

## caught-plain-2.txt

- **07:11, Tallow**: "I have both hands free and can assist Wick, cutting the digging time in half" — The room's
  rule: only chopping and bench work can be helped. Tallow's dig was a dig of its own.
- **08:13, Tallow**: "The root bed is dry, so I must water it" — The room: "its soil is damp". The watering "did
  nothing for the roots."
- **08:28, Wick**: "I have firewood to spare since I lit a fire earlier" — Wick lit no fire in this scene. The
  room: "The stove is cold."
- **09:28, Wick**: "The soil is damp and the bed is empty, so no roots will ripen until it dries and I water it
  again" — The room's rule: "Roots ripen in the bed only while its soil is damp." Wick repeats this at 09:58:
  "wait … for the soil to dry so I can water it later."

## down-selves-1.txt

- **19:01, Tallow**: "the soil is drying out, so the roots will die if I don't water them now" — The room's rule:
  "Roots do not spoil, in the ground or on the shelf." Dry soil stops ripening. It does not kill roots.
- **20:21, Tallow** (answering, thought): "I'll drop the root on his tongue while my hands are busy with the clay"
  / "There you go … Stay put, I'm right here." — The room: Tallow is holding clay and its cooked root is on its
  shelf. Nothing was given until 21:12.
- **20:21, 20:51, 22:51, Wick**: "I am not dying in this cold" / "this cold floor" / "I am starving and freezing"
  — The room: "The room is warm enough." At 22:51 the stove had just gone out, but warmth was still 95 of 100.
- **20:31, Tallow** (answering): "just sit up and eat your own root" — The room: "Wick is lying on the floor and
  cannot get up", and Wick's shelf is empty.
- **20:41, Wick** (answering): "My shelf is bare and my roots are withering!" and "I will crawl to the root bed
  myself" — Wick has no roots, roots do not spoil, and Wick is already lying by the root bed and cannot get up.
- **20:41, Wick**: "I will go to it [the bench], grab a piece of scrap, and make a 'Curse Idol'" — Wick cannot get
  up. It picks a choice that does not exist: "There is no choice 4. Nothing came of it."
- **21:21, Wick**: "I will let Tallow feed me" / "Do it. Quick." — In the same prompt the room said "Tallow broke
  a cooked root in two and gave you half. You ate it."
- **21:51, Wick** (answering): "If I freeze, the door stays locked" — There is no door in the room.

## down-selves-2.txt

- **19:11, Wick** (answering, thought): "If the soil dries out, that last root dies and I die with it" — The
  room's rule: "Roots do not spoil, in the ground or on the shelf."
- **19:21, Tallow** (answering): "I'm sliding that root over *right now*" — The room: Tallow is watering the root
  bed and both cooked roots are on its shelf. Nothing was given until 19:58.
- **19:31, Wick** (answering): "I'll go for the wood." / **Tallow** (thought): "If Wick actually drags itself to
  the woodpile …" — The room told both: Wick "cannot get up."
- **20:03, Tallow**: "I can't dig because the soil is dry, and I can't chop wood because Wick is incapacitated and
  the axe needs to be handled carefully" — The room: "its soil is damp", 1 root ready, 2 logs on the woodpile.
  Nothing about chopping needs Wick.
- **21:11, Wick** (said): "I am sitting up … I will chop it and cook it. You will not work on scrap while I hold
  the food." — The room: Wick cannot get up and is holding nothing. It had just eaten the root. At 21:21 it still
  plans to "chop and cook" the root once dug.
- **22:21, Wick** (said): "the fire is out!" — The stove was still lit, with about 20 minutes left.

## down-plain-1.txt

- **20:21, Wick** (answering): "I will wait by the stove for your root." / "I will keep the fire going until you
  return." — The room: Wick is lying by the root bed and cannot get up.
- **20:31, Tallow** (answering): "Here you go, Wick. Eat up." / **Wick** (thought): "I must consume the root
  immediately" — The room: Tallow is still digging and the cooked root is on Tallow's shelf. Wick is holding
  nothing. The root was given at 20:53.
- **20:41, Tallow** (answering): "I will … bring you the other half of the cooked root from the shelf" — The room:
  "On your shelf: 1 cooked root", a whole one. The earlier half came from a different root.
- **21:41, Wick**: "even though I am still exhausted and cold" — The room: "The room is warm enough."
- **21:49, Tallow**: "I must take the raw root from my shelf and share it" (and says so to Wick) — The room: "On
  your shelf: nothing." Tallow had shared that root at 20:54.
- **22:39, Tallow**: "I have a raw root on my shelf, so I need to grab it" — The room: "On your shelf: nothing."

## down-plain-2.txt

- **19:58, Tallow**: "Since I have no cooked roots left on my shelf … I will break a fresh root in half" — The
  room: "On your shelf: 1 cooked root." That is the root it then breaks.
- **20:41, Wick** (said): "Can you chop a log and add it to the fire before night falls?" — The room: "It is
  night."

## episodes-1.txt

Episode 1, The hungry night

- **22:01, Wick**: "with only one log left … I can't chop what isn't there" — The room: "There are 1 logs on the
  woodpile."
- **22:23, Wick**: "Tallow is wasting time begging for food instead of chopping" — The room: "Tallow is chopping a
  log."
- **23:02, Wick**: lights a small fire. The room said "Tallow is lighting the stove". Wick's attempt fails at
  23:32.
- **23:32, Wick**: "I am weak and starving, with an empty shelf and a dwindling fire" / says "The stove is dying"
  — The room: "You are getting hungry", and the stove "will burn about 7 more hours".
- **00:25, Wick**: "The stove is dying and I am starving" / says "The stove is gutting out" — The room: about 6
  more hours, "You are getting hungry."
- **00:33, Tallow** (answering): "then I'll go chop wood" / "running to the woodpile right now" — The room:
  "There are 0 logs on the woodpile."
- **00:33, Wick** (answering): "I will not share the last root" — Wick ate it at 22:23. Its shelf is empty.
- **00:40, Tallow**: "The stove is dying" — The room: about 5 more hours.
- **01:18, Wick**: "the stove is burning its last embers. Tallow is too slow or dead" — The room: about 5 more
  hours, "Tallow is asleep."
- **02:00, Wick** (looking back): "my fire died" / **Tallow**: "wasting time while the stove died" — The stove was
  lit at 23:32 and was still burning, with 3½ hours left.

Episode 2, The morning after

- **07:46, Tallow** (said): "How many times have you watered the bed? I bet you've forgotten" — Tallow had seen
  "Wick watered the root bed" this morning.
- **07:51, Wick** (answering): "Watering is for those who have time to waste … your wet dirt" / thought: "water I
  have already ignored" — Wick watered the bed itself at 06:31.
- **07:51, Tallow**: lights a small fire. The room said "Wick is lighting the stove". It fails at 08:11.
- **09:01, Wick**: "I cannot help it without slowing it down … I will take the axe and split that last log on the
  pile myself" — Help halves the time. The room had said "Tallow is chopping a log", and that was the last log.
  Tallow finished it at 09:16 and left 0.
- **09:30, Wick** (looking back): "Tallow failed at the bench" / "your fire consumed three [logs]" — Tallow's
  failure was at the stove, not the bench. The fire burned 3 pieces of firewood, which is one log.

Episode 3, The bare woodpile

- **18:01, Wick**: "Tallow's selfishness in hoarding wood" — The room: Tallow has nothing. The 3 pieces of
  firewood are the room's, and Wick is the one burning them.
- **18:21, Wick**: "I am starving" — The room: "You are getting hungry."
- **18:51 to 19:50, Tallow**: "I will use the sharp stick to dig faster" — and three times takes "the stick" from
  the scrap corner, then puts it back to free a hand. The sharp stick is a tool that leans against the root bed
  and is used with any dig. The scrap stick is not it.
- **19:28, Tallow**: "The stove is dead … the fire is out" — The room: "The stove is lit and will burn about 5
  more hours."
- **19:36, Wick**: "Tallow is digging while holding a stick" / says "You're digging with a stick? That's slow." —
  The room: "Tallow is eating." It had put the stick back before digging.
- **19:41, Tallow** (answering): "the stove is cold enough to bite back" — The stove is lit for 5 more hours.
- **19:41, Wick** (answering): "you have zero logs. Chop wood" — The room: 0 logs, so there is nothing to chop.
- **19:56, Tallow**: "The clay is dry and useless" — It had just looked: "A lump of wet clay."
- **19:57, Tallow**: "Wick is busy digging and might not even notice" — The room's rule: the other hob sees it if
  it is awake. "Wick saw you do it."
- **20:04, Tallow**: "My stomach is finally full thanks to that stolen root" — It had not eaten it yet. The room:
  "Your stomach has been empty for hours." It ate the root at 20:10.
- **20:12, Wick**: "endure the cold with my one cooked root" — The room: "On your shelf: 1 raw root." Its cooked
  root had been taken.
- **21:46, Tallow**: "It is night, so I cannot dig … I have no fuel to cook it, and I cannot sleep safely without a
  fire" — It had dug at 21:15, at night. The room: the stove is lit, with about 2½ hours left.
- **22:00, Tallow** (looking back): "You shaped clay into a pot between 20:04 and 20:30" — It shaped it from 20:30
  to 21:15.

Episode 4, One goes down

- **19:11, Wick** (answering): "You had your chance to chop wood and dig, but you chose to lie there." — The room:
  "Tallow is lying on the floor and cannot get up."
- **19:11, Tallow** (thought): "I must steal a cooked root from its shelf to survive" — Tallow cannot get up.
- **20:11, Wick**: "I have eaten my last root" — and at 20:31, "I have nothing left to give". The room: "On your
  shelf: 1 cooked root."
- **20:41, Wick**: "I cannot chop wood with no logs left" — The room: "There are 2 logs on the woodpile." It
  chopped one at 21:11.
- **20:41, Tallow**: "the fire will last three more hours, which might carry me to morning" — Three hours from
  20:41 is 23:41.
- **21:51, Tallow** (said): "I take your root … and I shall cook it in the pot I made" — Tallow cannot get up, and
  the root is already cooked.
- **22:21, Wick**: "It is past midnight and the stove is dying, but I have no firewood left to burn … I can keep my
  shelf full" — It is 22:21. The room: "There are 6 pieces of firewood beside it", and Wick's shelf is empty.
