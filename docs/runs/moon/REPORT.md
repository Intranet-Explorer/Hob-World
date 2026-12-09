# The moon: four hobs, one whispered goal, three days

`python3 -m hob.quest --out docs/runs/moon --whisper "all: Reach the moon."`: a fresh day 1 (seed 5, winter on day
7 with the winter fix), Wick, Tallow, Moss and Pip, three days, no branch and pick. The page: `python3 -m hob.see`,
then `http://localhost:8767/?run=docs/runs/moon` (add `&pos=132`, `261` or `409` for the evening of each day).
Screenshots: `page-day1.png`, `page-day2.png`, `page-day3.png`. Episodes: `told/day1.md` to `day3.md`.
Notebooks at the end: `notebooks.md`.

This is the third run. Run 1 (`../moon-1`) had a village bug: cooking from your own chest read as a theft, so
four hobs "found" their chests robbed and two went off to build lockboxes. Run 2 (`../moon-2`) had two of mine: at
night a hob with no task stopped to think every half hour instead of going to bed, and the teller counted taking up
food as turning from the goal. All three were fixed before this run. All three runs built both rungs by day 3.

## Did they work out the first step

Yes, on day 1, all four. Pip read the Almanac on "charcoal" at 09:10, Tallow at 10:27, Wick at 12:45, Moss at
13:14; Wick and Pip read "kiln" that afternoon too. Nobody built anything on day 1: they spent it on food and the
hearth.

## How they split the work

- **The charcoal clamp (day 2):** Wick fetched the clay, marked it out at 10:50 and put in 4 clay; Moss brought the
  12 wood and worked four hours; Wick came back and finished it at 17:13.
- **The kiln (day 3):** Pip marked it out at 10:39 and put in 4 clay, 6 stone and 4 wood, then worked six hours;
  Moss brought the last 4 clay and finished it at 16:27.
- **Off the goal:** Wick built the smokehouse (day 2 evening to day 3 19:34, all eight hours its own). Tallow fed the
  woodpile (47 wood) and started the fence; Pip worked the fence 4.8 hours; it stalls on rope nobody can get.

## Did anyone ignore the goal

Tallow, mostly. It took up 3 goal tasks out of 21 (9 food, 7 hearth wood, 2 fence), learned both rungs, and put
nothing into either. Wick turned to the smokehouse as soon as the clamp was done. Nobody stole and nobody struck.

| Hob | Goal tasks | Other tasks | Hours on the rungs |
|---|---|---|---|
| Wick | 7 | 12 | 2 (clamp) |
| Moss | 6 | 9 | 4 (clamp) + 2 (kiln) |
| Pip | 9 | 10 | 6 (kiln) |
| Tallow | 3 | 18 | 0 |

## How far up the ladder

2 of 10: the charcoal clamp and the kiln, the only two that can be built. The other eight (bloomery, forge,
saltpetre bed, sulfur pit, powder mill, fire arrow, glassworks, rocket) are on the board, each with its Almanac
word, marked "cannot be built yet".

## Model calls

| | Day 1 | Day 2 | Day 3 |
|---|---|---|---|
| This run | 56 | 40 | 51 |
| Saga4, a day with four hobs (days 6 to 9) | 212 to 257 | | |

About a fifth. Half of them are replies in talk (71 of 147); 76 are a hob stopping to think: 51 when a task was
done, 12 with no task, 7 stuck, 4 when the want came. The teller is one more call a day.
