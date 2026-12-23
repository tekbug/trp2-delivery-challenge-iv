# Experiments

One folder per question: `E<number>-<name>/`, holding the script and the result it wrote. A result is a file the script wrote, never a number
typed by hand. Where a check could pass for the wrong reason, add a control that must fail.

| Id | Question | Answer |
| --- | --- | --- |
| E001 | Can a gate of 30 to 150 eval cases tell a better release from a lucky one, without model calls? | Yes on uniform shifts, no with v2 dominance — **superseded by E002** after Gemini review found an uncoupled `collapsed()` bug and uniform-shift overstatement |
| E002 | How do promotion rules behave under realistic heterogeneous edits (fixes + small regressions)? | Coupled E001 collapsed to `20.2%` power; pure ONS e-values gave `29.2%`; **paired permutation + `n=30` futility stop** achieved `54.8%` (`60.1%` full) at `0.7%` A/A, `0.0%` harmful, cutting harmful eval cost `61.6%` |

## E002: gate realism (23 December 2026, no model money)

**Question.** Gemini's cross-model review (`research/gemini-review/ANSWER.md`) found two flaws in E001: (1) `collapsed()` drew fresh independent runs instead of checking the same `(c, h)` draws used by the sign test, and (2) "+10pp" was simulated as a uniform positive log-odds shift on all 100 cases with zero regressions. How does each candidate gate rule perform on a *realistic* `+10pp` edit that fixes ~14% of failing cases (`+0.85`) while regressing ~3.6% of passing cases (`-0.65`)?

**Run.** `python3 experiments/E002-gate-realism/run.py` (standard library, seed 23, 2,000 trials per cell, `n=100, K=3, α=0.0125`). Writes [result.json](E002-gate-realism/result.json). Controls: A/A (no change) and harmful `-5pp` edit.

**Result** (read from `E002-gate-realism/result.json`):

| Rule (`n=100, K=3, α=0.0125`) | A/A | Uniform +10pp | Realistic +10pp (3.6% reg.) | Harmful −5pp | Mean cases (A/A / Harmful) |
| --- | ---: | ---: | ---: | ---: | --- |
| `e001_coupled` (sign test + soft collapse veto) | `0.0050` | `0.9870` | `0.2020` | `0.0000` | `100.0 / 100.0` |
| `ons_evalue` (Waudby-Smith & Ramdas betting) | `0.0005` | `0.8865` | `0.2920` | `0.0000` | `97.5 / 87.5` |
| `paired_perm` (no soft collapse veto) | `0.0060` | `0.9925` | `0.6005` | `0.0000` | `100.0 / 100.0` |
| `paired_perm_futility_30` (+ early reject at `n=30`) | `0.0070` | `0.9895` | `0.5475` | `0.0000` | `62.3 / 38.4` |

**What it means.** Zero-tolerance veto must apply *strictly* to hard safety/policy rules (opt-out, unapproved price, claim without evidence, prompt injection), never to individual soft quality cases. Paired permutation + one futility stop at `n=30` nearly triples realistic power over E001 (`54.8%` vs `20.2%`), rejects 100% of `-5pp` harmful edits, keeps A/A `< 1%`, and cuts wasted eval calls on harmful candidates by `61.6%`.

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
