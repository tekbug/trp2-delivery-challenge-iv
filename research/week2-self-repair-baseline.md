# What Week 2's self-correcting loop really did

Written 21 December 2026 from our own primary source: `delivery-challenge-iii` at commit `cb7b5f8`, its code, `planning/DESIGN.md` and its
records. This is the baseline the Week 3 architecture has to improve on. Every claim names its file.

## In one paragraph

Week 2 had a **repair loop, not a learning loop.** While a version served live traffic, code watched what the client's services
answered. When the answers broke a trigger, the judge rewrote its checks into the real shape and the builder rebuilt the app's code.
The gate decided, and the repair went live beside the old build under the same rules version. This happened at most twice per
version, within one order's money (`harness/pipeline.py`, `_learn_while_live`; `planning/DESIGN.md` choice 8l). By the user's rule it
kept nothing between runs: what it learned died with the order (`harness/live_answers.py`, docstring). It worked in the sense that
repairs went live on Friday (`RELEASES.md`: Larkspur v1 "Repaired while live (#2)", v2 "(#1)"). But it had no memory of lessons, no
held-out test that the repair never shaped, and no measure of whether a repair improved outcomes.

## The loop, step by step

| Step | What happened | File |
| --- | --- | --- |
| Observe | The live app records each service answer (`world.answered`, `world.refused`), crashes and deliveries | `harness/base/runtime.py`, `harness/live_answers.py` (`LiveSignals`) |
| Trigger | Any one of these: answers unlike the checks' assumed shapes (after a warm-up); a permanent refusal not seen in practice; a crash; hand-overs at 70% or more of at least 5 deliveries; fallbacks at 60% or more of at least 8; 2 or more wrong `deferred` hand-overs | `harness/pipeline.py`, lines around `handover_spike` and `urgent_live` |
| Propose | The judge re-shapes the affected checks to the real answers (`Examiner.in_real_shape`). The builder rebuilds from the real answers with no word of the checks (`LIVE_PROMPT`) | `harness/judge.py`, `harness/pipeline.py` |
| Gate | The same deterministic gate as a first build: every check, money-moving checks run twice, red checks first | `harness/gate.py` |
| Deploy | The repair starts beside the old build under the same rules version, and one database transaction makes it live | `harness/pipeline.py`, `harness/deploy.py` |
| Limits | At most 2 repairs per version (`max_live_repairs = 2`). A repair that finds less than $0.30 left does not start. The same trigger is never acted on twice (`seen_signals`) | `harness/pipeline.py`, `planning/DESIGN.md` 8l |
| Strengthen the checks | Before release, `planted.py` mutates money rules (up to 3 AST mutations) and asks the examiner for up to 2 boundary checks if a mutant survives | `harness/planted.py`, `DESIGN.md` (root) |

## What it got right, and keeps

- **The gate decides, and nothing goes live with a red check** (the user's rule, 15 December).
- **The builder never sees the checks.** It hears the symptom and the fault layer. That separation of proposer and evaluator is what the
  self-improvement literature also insists on.
- **It acts on evidence from the real environment, not on guesses.** D57 showed a gate is only as true as the answers its checks were
  written from (`planning/DISCOVERY.md`).
- **It is bounded:** a count limit, a money reserve, and deduplicated triggers.
- **It is agnostic:** it learns only inside a run, from that client's own services (`live_answers.py`; memory note "agnostic means no mirroring").

## What makes it mutation rather than learning

These are the gaps the Week 3 design has to close. Each comes from the code or the records.

1. **The candidate and its test moved together.** On a repair, the judge rewrote the checks from the same live answers that the repair
   was built from. Nothing stayed fixed that the repair had not influenced. There was no held-out set.
2. **One trial, then live.** Money-moving checks ran twice, but no case was repeated k times. No pass^k. So "better" and "lucky" could
   not be told apart.
3. **No regression test on what already happened.** The repair was not replayed against the deliveries the old build had already
   served. `scripts/replay_shift.py` existed for that, but only for our offline rehearsals.
4. **No outcome measure.** Nothing recorded whether the repair raised correct outcomes. Friday ended with 36 of 42 graded cases right
   and six misses listed in `CLAIMS.md`. We cannot say how many of the 36 the repairs gained or lost.
5. **It changed the system while customers were inside it.** Cases that arrived before the repair met the guesses
   (`planning/DESIGN.md` 8l, last column). A case in flight could meet two builds.
6. **Nothing was learned.** Each trigger led to code. No lesson was written down with its evidence. By the user's rule, nothing
   carried over to the next client, so every run started from zero. That rule was right, because the lessons named the client.
   But the general lessons ("money comes only from records", "honour the customer's count") were carried by hand, through commits
   (`git log`, F36 and F37 fixes).
7. **The change was always code.** The cheapest levers were never what the loop changed: an instruction, a note, a check of the
   environment.

## What Week 3 should take from this

- Keep: the gate, the separation of proposer and evaluator, triggers from real evidence, the hard limits, and agnosticism.
- Add: a held-out set the proposer never shapes, repeated trials, replay against recorded traffic before promotion, an outcome measure
  before and after, promotion only at a boundary, and lessons kept as records with evidence. A lesson carries over only if it names
  no customer, as the user decided on 21 December.
- Separate: the customer's changing request inside a task (the inner loop) from the system changing itself (the outer loop). In Week 2,
  a change order was handled by the same building machinery as a repair.
