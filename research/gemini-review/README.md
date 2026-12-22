# Gemini review of the research

A second model checks the claims the architecture rests on (decision U6: cross-model review, run by the user).

## How to run it

1. Build the bundle (already built; rebuild after any note changes):
   `python research/gemini-review/make_bundle.py`
2. In Gemini (the web app or AI Studio, with web browsing or search on), attach `BUNDLE.md`.
3. Paste the whole of `PROMPT.md` as the message.
4. Save Gemini's full answer as `research/gemini-review/ANSWER.md`. Claude then reconciles it in `RECONCILE.md`, the same way as the
   other doubt reviews: each finding classed as a misread of our contract, actionable, a trade-off, or noise.

## What is in the bundle

`CLAIMS.md` first, then the owner's requirements, the architecture paper, the thirteen research notes with their source tables, E001's
script and results, the C11 arithmetic, and the latest reconcile records for C11 to C15. Local paths are replaced by `<workspace>`.
Not included: the course brief (in `docs/`, kept out of git), keys, traces, and anything sealed in Sim Hours.

`BUNDLE.md` is generated, so git ignores it.
