# Reconcile: doubt review of C11 version 2, re-gate on live evidence

The reviewer read the contract, the brief's text copy, [c11-regate.md](c11-regate.md), section 6 of the synthesis, E001's script and
results, and two evidence notes, and nothing else in this folder. Findings: [review-c11v2-findings.md](review-c11v2-findings.md).
Simulations built on E001's own pools and functions: `review-c11v2-sim1.py` to `review-c11v2-sim5.py`.

Counts: 23 findings (4 critical, 13 major, 6 minor). 23 valid, 0 noise, 0 contract misreads. Cross-model review deferred (U6).
Finding 1 was checked against the code: E001's `no_harm` (`experiments/E001-gate-statistics/run.py` lines 87 to 97) counts a collapsed
case as harm, so the harm direction is not the promotion test turned round, and version 2's "0.0077 by the same test" was wrong.

**What the numbers say.** Run as E001 wrote it, the harm test condemns an identical release 4.6% of the time per re-gate at n = 100 and
7.2% at n = 150, so 0.21 over 5 re-gates. Keeping the collapse rule as a veto instead holds false alarms down but catches a 10-point drop
only 0.51 of the time at n = 100. The variant lane cannot condemn with fewer than 7 variants at α = 0.0125, since even 6 of 6 gives
p = 0.0156. And after a condemnation the fix lane cannot promote anything, because the restored champion already passes the variants.

| # | Sev. | Finding, in short | Class |
| --- | --- | --- | --- |
| 1 | crit | The false-alarm figure is wrong: E001's harm test counts collapse as harm (4.6 to 7.2% per re-gate); as a veto, detection falls to 0.51 | Valid |
| 2 | crit | The variant lane cannot condemn with fewer than 7 variants | Valid |
| 3 | crit | Normal approvals, the owner's scripted price change, late opt-outs and outages count as events | Valid |
| 4 | crit | The fix lane deadlocks after a condemnation | Valid |
| 5 | major | The must-pass pool only grows, and some variants can never be passed | Valid |
| 6 | major | A pool built from R's events alone keeps v1's selection bias | Valid |
| 7 | major | "A day of market time" has unknown length | Valid |
| 8 | major | Descendants are compared with condemned baselines | Valid |
| 9 | major | Stalled threads still effectively wait; retries burn the $2 | Valid |
| 10 | major | Retrying a turn re-words a message under a new key | Valid, belongs to C14 |
| 11 | major | Condemned-move gaps (change orders in flight, drafts, pending approvals) | Valid, belongs to C14 |
| 12 | major | The re-gate fails open on a shared budget; cost understated | Valid |
| 13 | major | An outsider steers the pool through the examiner | Valid |
| 14 | major | "None left" does not hold together | Valid |
| 15 | major | Forget contradicts "no personal data" | Valid |
| 16 | major | The pool is not scoped by owner and product | Valid |
| 17 | major | Owner rejections and edits are not events | Valid |
| 18 | minor | Crash events on system turns have no reader fields | Valid |
| 19 | minor | Orders move one at a time, so a person can face two releases | Valid |
| 20 | minor | A condemnation overrides the owner's freeze; the owner cannot condemn | Valid |
| 21 | minor | The chain back lands on releases never compared with R | Valid |
| 22 | minor | On E001's flaky pool an identical release is condemned 13.5 to 19% of the time | Valid |
| 23 | minor | Departs from the delivery note without a source; no build estimate | Valid |

## Where C11 stands after two reviews

Two designs for automatic live rollback have failed, for the same underlying reason as the counting rules before them (DISCOVERY D7):
at tens of turns a day, a rule either fires falsely often enough to stop improvement, or misses all but very large regressions.

- Version 1 judged a release on one input and condemned equally good releases.
- Version 2 judged it on the gate's pools and gets 4.6% false alarms per run, or 0.51 detection.

A third version could drop the collapse rule from the harm test, require at least 7 variants, and promote after a condemnation by the
general lane plus the variants. Its numbers would have to be simulated (E009, no cost) before anyone could say it works, and findings 3,
5 to 9 and 12 to 21 would still need answers.

The alternative is to stop rolling back automatically: live faults become fix-lane cases and the next release must pass them (fix
forward); the wall keeps the hard rules whatever the release does; and the owner has a rollback command, an owner control like the kill
switch, which moves orders as U9 says. This answers findings 1 to 9, 12, 14, 17, 21 and 22 by removing what they attack. It gives up an
automatic undo of a quality regression that the gate missed, which at this traffic no rule tested so far could catch reliably.

The choice goes to the owner.
