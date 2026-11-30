<h1 align="center">Hob World</h1>

<p align="center"><img src=".github/badge.svg" alt="built with Claude × Rectangular"></p>

One small creature in one room, run by a local LLM that picks every action itself. It gets hungry, tired and
cold. Nobody feeds it. If it does nothing, it dies.

This is the second attempt at an idea. The first, [PetProject](https://github.com/Intranet-Explorer/PetProject),
grew into a twelve-room house where everything worked except the creatures: a scripted body made their choices
and the model only narrated. Hob World starts from the other end. One hob, called Wick, in a lab. Nothing else
gets built until Wick can keep itself alive and then do something nobody told it to.

## Where it stands

Nothing runs yet. The spec is written and the first step is a measurement.

- [docs/SPEC-0.md](docs/SPEC-0.md): the whole plan for hob one, with the pass bar set before any code.
- [m0/measure.py](m0/measure.py): milestone 0. It times the brain on the lab machine and checks that it answers
  in the shape the engine will need.

## The pass bar

1. **Survives.** Ten world days with no help, in four of five fresh runs.
2. **Goes beyond eating.** Once fed, it does something no prompt asked for, in three of five runs.
3. **Learns.** Feeding itself costs fewer thoughts at the end than at the start.

## Running the measurement

Needs Python 3.9 or later and [Ollama](https://ollama.com) with the model pulled.

```sh
python3 m0/measure.py            # 200 thoughts against qwen3.8:27b
python3 m0/measure.py --n 20     # a quick look
```

It writes `m0/RESULTS.md`.
