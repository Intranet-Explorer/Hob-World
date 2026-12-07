<h1 align="center">Hob World</h1>

<p align="center"><img src=".github/badge.svg" alt="built with Claude × Rectangular"></p>

One small creature in one room, run by a local LLM that picks every action itself. It gets hungry, tired and
cold. Nobody feeds it. If it does nothing, it dies.

This is the second attempt at an idea. The first, [PetProject](https://github.com/Intranet-Explorer/PetProject),
grew into a twelve-room house where everything worked except the creatures: a scripted body made their choices
and the model only narrated. Hob World starts from the other end. One hob, called Wick, in a lab. Nothing else
gets built until Wick can keep itself alive and then do something nobody told it to.

## The village (now)

Four hobs (Wick builds, Tallow talks, Moss keeps to itself, Pip steals), six places (the Hollow with its hearth
and chests, the Garden, the Woods, the Stream, the Mill with the Almanac, and the far bank), projects that take
days and anyone can add to, winter, eggs and hatchlings, and death with a cause. Every choice is the model's.
How it got here, night by night, is [docs/LOOP.md](docs/LOOP.md); where it stands and the best scenes so far
are in [docs/VERDICT.md](docs/VERDICT.md).

```sh
python3 -m hob.folk --days 3 --winter 5 --out runs/mine      # a village; each morning is saved as dayN.pkl
python3 -m hob.folk --resume runs/mine/day3.pkl --days 6 --out runs/mine   # go on from a morning
python3 -m hob.see        # then open http://localhost:8766/art (pixel village) or http://localhost:8766 (plain)
```

The pages list every run under `runs/` and `docs/runs/`, follow one that is still going, and scrub back through
any of them. `docs/runs/saga2` is a whole five-day story.

## Where it stood before the village

The world is built and checked, and the model now chooses. The lab page is next.

- **M0, done.** The brain was timed on the lab machine: 2.57 seconds a thought, about 23 a minute, and one
  unusable answer in 200. Given stakes and no idle options, the model worked. It also never once looked at the
  scrap corner, which shaped what the world now tells it.
- **M1, done.** The room, the body, its actions and the log, with no model attached. A hob that does nothing
  dies in two and a half world days. One that follows the food chain lives ten, working a third of its waking
  time. One that makes tools works less.
- **M2, done.** The model reads how it feels, the room and a numbered list of actions, and picks one. After
  four rounds of reading its transcripts and fixing the room, a batch of five three-day runs came back with
  five alive, none ever weak, and tools made in every one. The table is
  [docs/runs/batch-1.md](docs/runs/batch-1.md). What changed along the way and why is in
  [docs/DECISIONS.md](docs/DECISIONS.md).
- **Two hobs, built and not yet run live.** One hob solves the room in three days and then waits. Wick now
  shares the room with Tallow. Food belongs to whoever dug it, either can give a root or take one from the
  other's shelf, and they can talk. The plan and what changed in building it are in
  [docs/SPEC-1.md](docs/SPEC-1.md).

`python3 -m hob.episodes` takes one pair through five situations in a row with their history carried along,
and `python3 -m hob.trials` runs everything in bulk and writes one report.

For a quick look, run a scene: `python3 -m hob.scenes down` drops the pair into trouble for a few world hours
and takes five to ten minutes. `python3 -m hob.scenes` lists them.

To watch a two-hob run, live or afterwards, start `python3 -m hob.watch` and open http://localhost:8765. It
draws the room, both hobs, what each is thinking and everything they say to each other, and it only reads
the logs.

The plan is [docs/SPEC-0.md](docs/SPEC-0.md).

## The pass bar

1. **Survives.** Ten world days with no help, in four of five fresh runs.
2. **Goes beyond eating.** Once fed, it does something no prompt asked for, in three of five runs.
3. **Learns.** Feeding itself costs fewer thoughts at the end than at the start.

## Running it

Needs Python 3.9 or later. Nothing to install.

```sh
python3 -m hob.run --hob idle              # does nothing, and dies
python3 -m hob.run --hob steady --show     # follows the food chain, every action printed
python3 -m hob.run --hob toolmaker         # the same, after a morning at the bench
python3 -m unittest discover tests         # M1's and M2's checks
```

The brain measurement needs [Ollama](https://ollama.com) with the model pulled:

```sh
python3 m0/measure.py --model qwen3.8:27b-mlx
python3 -m hob.mind                        # one live hob, one world day, every thought printed
```
