# Decisions

Departures from SPEC-0 made while building, for review. Each one is open until it is accepted or undone.

## M2, the mind (1 December 2026)

- **It thinks after every action, and only then.** The spec's other wake-ups (a need crossing a stage, a room
  event mid-action) need watch speed and an interruptible action. At lab speed every action already ends in a
  thought, and room events are told in the result of the action they happened during.
- **"Say" speaks the thought.** The answer has no field for words, so the thought is what is said aloud.
- **Two unusable answers in one thought cost five minutes.** The spec asks once more and stops there. The
  thought then fails like a wrong pick ("Your thoughts would not come together") and counts toward the three in
  a row that make a fault death.
- **A call that fails (timeout, Ollama down) counts as an unusable answer**, so a dead server ends the run as a
  fault instead of hanging it.
- **No memory yet.** The prompt holds the last action and its result, as section 5 lists. The day's last dozen
  actions, lessons and routines belong to M5.
- **Answers are capped at 200 tokens**, as in M0. All three unusable answers in the M2 check were thoughts cut
  off at that cap while the hob was confused (the woodpile ran out). Raising it is a one-number change, left for
  review.
