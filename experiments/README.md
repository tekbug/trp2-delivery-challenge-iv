# Experiments

One folder per question: `E<number>-<name>/`, holding the script and the result it wrote. A result is a file the script wrote, never a number
typed by hand. Where a check could pass for the wrong reason, add a control that must fail.

| Id | Question | Answer |
| --- | --- | --- |
| E001 | Can a gate of 30 to 150 eval cases tell a better release from a lucky one, without model calls? | Yes, with a sign test on many short decision cases; no, with the "dominance" rule of draft v2. See below |

## E001: gate statistics (22 December 2026, no model money)

**Question.** The self-improvement gate must promote a release only when it beats the champion (the user's "pass the previous
versions"). The second doubt reviewer simulated draft v2's rule and found it inert on flaky cases and promoting no-change releases 5 to
20% of the time on stable ones. Does a different rule do better at our scale?

**Run.** `python3 experiments/E001-gate-statistics/run.py` (34 s, standard library, seed 22, 3,000 trials per cell). It writes
[result.json](E001-gate-statistics/result.json). Two pools: the "flaky" pool of `research/rsi-safety-and-gating.md` section 5
(per-case pass chance from Beta(2.1, 0.9)), and a "decision" pool of short cases scored by end state (60% nearly always passed, 25%
nearly always failed, 15% flaky; an assumption to be measured). Controls that must fail: an A/A test (the challenger is the champion)
and a change that lifts half the cases and drops the other half.

**Result** (read from `result.json`):
- **General lane** (one-sided exact sign test on per-case differences, K = 3, no collapsed case). On the decision pool at n = 100 and
  α = 0.0125: no-change releases promoted 0.0077 of the time, +5 points 0.5077, +10 points 0.9877; half-up-half-down 0.0033. On the
  flaky pool at n = 30 and α = 0.05 (draft v1's size): +10 points only 0.3987.
- **Fix lane** (hidden variants of a failure, each passed at least 5 of 6 runs by the challenger and failed at least 2 of 3 by the
  champion, plus no harm on the general pool at p < 0.1). At n = 100 with 3 variants: no-change 0.0, a real fix 0.7377, a fragile fix
  0.0963, a fix that costs 5 points elsewhere 0.0677. A first, stricter version (variants passed K of K twice, harm at p < 0.2)
  promoted a real fix far less often, so it was loosened once; that first run's file was overwritten and is not cited.

**What it means.** A gate can be calibrated at our scale if its cases are many, short and scored by end state, and if wins are tested
with a sign test rather than "the challenger never loses a case". Gains of 5 points stay mostly invisible.

**What it does not show.** Real cases are not independent and their flakiness is unknown: the decision pool is an assumption. The next
step is a cheap paid run that measures real per-case flakiness with an A/A test on the mock.
