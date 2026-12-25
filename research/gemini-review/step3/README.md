# Gemini review of step 3 (learning inside a run)

A second model tries to break Part B step 3 (DESIGN U25), the code the graded run serves at tag `graded-run-serving-v2`. A fresh Claude
reviewer went first, on 25 December; its eleven findings were fixed before the commit (F73 to F79), and it found one more on the old
`main` (F72). This review is given none of those findings, so it is not led to them.

## How to run it

1. Build the bundle (rebuild after any change to the code): `python research/gemini-review/step3/make_bundle.py`
2. In Gemini (the web app or AI Studio), attach `BUNDLE.md`.
3. Paste the whole of `PROMPT.md` as the message.
4. Save Gemini's full answer as `research/gemini-review/step3/ANSWER.md`. Claude then reconciles it in `RECONCILE.md`: each finding
   classed as a misread of our contract, actionable, a trade-off, or noise.

## What is in the bundle

`CONTRACT.md`, decision U25, the diff from `caf3996` to the tag (kernel, tests, twin), and the whole of the twelve files it touches.
Local paths are replaced by `<workspace>`. Not included: keys, traces, the course brief, the hidden checks, anything sealed in Sim Hours.

`BUNDLE.md` is generated, so git ignores it.
