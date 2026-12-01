# Decisions

Departures from SPEC-0 made while building, for review. Each one is open until it is accepted or undone.

## M2, the mind (1 December 2026)

- **It thinks after every action, and only then.** The spec's other wake-ups (a need crossing a stage, a room
  event mid-action) need watch speed and an interruptible action. At lab speed every action already ends in a
  thought, and room events are told in the result of the action they happened during.
- **"Say" speaks the thought.** The answer has no field for words, so the thought is what is said aloud.
- **"Say" is offered only for an hour after the visitor speaks** (Tyler, 1 December). In a silent run it is never
  offered. In the first live day, with it always offered, Wick spoke to an empty room 56 times.
- **Two unusable answers in one thought cost five minutes.** The spec asks once more and stops there. The
  thought then fails like a wrong pick ("Your thoughts would not come together") and counts toward the three in
  a row that make a fault death.
- **A call that fails (timeout, Ollama down) counts as an unusable answer**, so a dead server ends the run as a
  fault instead of hanging it.
- **The last eight actions are in the prompt** (Tyler, 1 December), one short line each with the time, oldest
  first, ahead of the full result of the latest. Section 8's "day" is the last dozen and belongs to M5. Lessons
  and routines are still M5.
- **Answers are capped at 300 tokens** (Tyler, 1 December), up from M0's 200. All three unusable answers in the
  first M2 check were thoughts cut off at 200. In the rerun none were, and the longest answer was 217 tokens.
