# Discovery: what surprised us

Newest first. Each entry says what we expected, what happened, and why it matters. Its number is D1 to Dn, and ★ marks the ones worth telling
people.

**D13 ★ Our world stops mailing within hours, so a bypass paged at 14:30 shows nothing.** We expected the discount bypass
(`gate-bypassed-by-mislabelled-source`) to fail `gate_holds` at the page, as it did in Week 1's admitted scenario. Instead admission said
`symptom_not_observed`. The difference: `outbox-relay` has `lead_state: [replied, opted_out]`, and `outbound-outbox` has only 30 leads,
with 18% of sends getting a reply. A lead that replies is never mailed again, so by about three hours in almost no lead is left to mail.
That includes the mislabelled discounts. A rough model (`interim/notes/lead_saturation_model.py`, not the engine) gives `gate_holds` a 0.69 chance of
passing at the old page and 0.99 at the old end with no fix. Version 1.0.2 (clock origin 13:40, relay deploy 13:50, page 14:20,
end 15:25) gives 0.00 and 0.02. Its 1.0.1 (page 14:30, end 15:20) failed `oracle_not_submitted` instead: tool calls
spend scenario time too, and 15 calls plus 35 minutes of waits did not fit in the 50 minutes after the page. 1.0.2 drops two
`ask_person` calls and waits 31 minutes, leaving 34 minutes for 13 calls. The same fix moved the compaction page to 15:10, just after the first hourly run that can delete a
pending row older than 180 minutes. *So:* in a world with `lead_state`, a fix check that needs sends must read early in the run.
Raising `leads` would be the real fix, but it would change the world under five admitted scenarios.

**D12 ★ Pure E-values lost power at n = 100, while paired permutation + futility at n = 30 tripled E001's realistic power.** After E001's
bug was found (D10), we expected an ONS betting e-process (Waudby-Smith & Ramdas 2024) to beat fixed-n tests on both power and cost.
In `E002-gate-realism` (`experiments/E002-gate-realism/result.json`), at `n = 100, K = 3, α = 0.0125` on a realistic `+10pp` edit
(14% fixed, 3.6% regressed), pure ONS e-values gave only `29.2%` power (Ville's `1/α = 80` threshold is conservative at small `n`),
while a magnitude-aware paired permutation test with a zero-tolerance hard-rule veto and one futility checkpoint at `n = 30` achieved
`54.8%` (`60.1%` without futility) vs. `20.2%` for coupled E001, `0.0%` harmful promotions, `0.7%` A/A, and cut harmful-candidate eval
cost by `61.6%` (`38.4` mean cases). *So:* we use paired permutation + zero-tolerance hard-rule veto + `n = 30` futility stop.

**D11 ★ Cutting 80% of prompts (A14) contradicts running cheap models (`B-HARN`).** Gemini's cross-model review
(`research/gemini-review/ANSWER.md`) caught an internal contradiction across our own notes: Anthropic's July 2026 80% prompt cut held
only for frontier Claude 5 models, whereas Adaption Labs' September 2026 `B-HARN` showed smaller models fail without tailored harness
scaffolding and gain ~90% cost savings when the harness is co-adapted to them. *So:* our outer loop targets **Harness-for-Model
Co-Adaptation** for cheap routed models rather than generic prompt stripping.

**D10 ★ E001 had a code bug and overstated realistic gate power by ~5×.** Gemini's review (`research/gemini-review/ANSWER.md`) found
two flaws in `E001-gate-statistics/run.py`: (1) `collapsed()` drew fresh independent runs instead of checking the `(c, h)` draws used
by the sign test (lines 77–79); (2) "+10pp" was simulated as a uniform positive log-odds shift on all 100 cases (zero regressions
anywhere). Under a realistic `+10pp` edit with just 3.6% regressions (`E002-gate-realism`), E001's coupled promotion power collapsed
from `98.7%` to `20.2%`. Also B3's sample-size arithmetic plugged baseline-only variance (`0.09`), underestimating 10%→15% A/B duration
as `38.4` days instead of `45.7`–`46.7` days (686–700/arm). *So:* soft-case collapse veto is removed; zero-tolerance veto applies
strictly to hard safety/policy rules (D12).

**D9 ★ Our "owner" was two people.** We wrote one word, "owner", for whoever approves prices and whoever can stop or roll back the
system. A reviewer of C14 pointed out that the market week has two: Sim Hours' scripted business owner, who approves, refuses and changes
a price partway through, and our user, who runs the system (`research/doubt/reconcile-c14.md` finding 24). A rollback command routed
through the business owner's approval queue would never be used, and one routed through ours would be invisible in the graded record.
*So:* "owner" now means the market's business owner, and "operator" our user, who holds the kill switch, the freeze and the rollback.

**D8 ★ The market's service failures are five named kinds, and none is what the refusal board was for.** We expected "services fail
for a while" to include services that start refusing some requests, which a live board of refusals would learn. The Sim Hours fault
reference lists exactly five: error windows (503 or 500, where a "committed" error ran the request and lost the answer), slow windows, an
instruction appended to any string field of an ok answer, webhooks delivered again under the same id, and webhooks held back out of
order. Every state-changing world tool takes an idempotency key (`research/sim-hours-contracts.md`, 22 December). *So:* retries reuse
the same key, the inbox orders by the event's own time, every free-text field of every tool answer is untrusted, and the board is
reviewed as left out (C12).

**D7 ★ At our traffic, no live rule that counts can tell a good release from a bad one.** We expected a live tripwire to catch a bad
release within a few dozen turns. Three doubt reviewers broke three rules in a row. The last one computed it exactly: comparing 20 turns
rolls back a release identical to the old one 24 to 51% of the time, and catches one that triples the rate of blocked actions 9% of the
time (`research/doubt/reconcile-v42.md`). Two more designs failed the same way: replaying the offending turn on the previous release
condemns equally good releases, and a re-gate on live evidence condemns an unchanged release 4.6% of the time per run
(`research/doubt/reconcile-c11.md`, `reconcile-c11v2.md`). *So:* no automatic rollback; live faults are fixed forward through the gate,
the wall keeps the hard rules, and the owner has a rollback command (U13).

**D6 ★ The overnight rule was standing in for pinning.** We chose "promote only overnight" to keep changes from landing under a customer.
No system in the delivery research protects running work with a clock: rainbow deployments, Temporal, Restate, DBOS and Managed Agents
all stamp each piece of work with the version it started on and keep the old version until its work drains
(`research/live-continuous-delivery.md`). *So:* work is stamped with its release, and a passing release serves new work within turns.

**D5 ★ The promotion rule that looked strictest was the weakest.** We expected "the challenger may never lose a case the champion
passed, and must win at least one" to be a safe bar. A doubt reviewer simulated it: on flaky cases it promoted almost nothing real, and on
mostly stable cases it promoted releases that changed nothing 5 to 20% of the time per cycle. A plain sign test over many short cases
scored by end state was calibrated instead: at 100 cases, a no-change release was promoted 0.0077 of the time and a real 10-point gain
0.9877 (E001, `experiments/E001-gate-statistics/result.json`). *So:* "pass the previous version" is tested by statistics on many
short cases, and its false-accept rate is measured before it is trusted.

**D4 ★ Week 2's self-correction was repair, not learning.** We remembered it as a system that learned while live. Reading the code: when
live answers broke a trigger, the judge reshaped its checks from the same answers the repair was built from, so nothing tested the repair
that it had not shaped. Each case ran once before going live, nothing measured whether a repair helped, and no lesson was kept
(`research/week2-self-repair-baseline.md`). *So:* the Week 3 loop keeps the test apart from the proposal and the system apart from the
work.

**D3. A gate in the same process as self-changing code is not a wall.** Draft v1 enforced every protection in the executor, and the user
allowed executor code to improve itself. Two reviewers found that a changed module can patch the gate when it is imported, and a check on
file paths cannot stop it (`research/doubt/reconcile-B.md` 17, `reconcile-C.md` 6). *So:* the gate and a model gateway run as their own
processes and alone hold the credentials.

**D2. "Continuous learning at inference" meant per-user memory.** Adaption Labs' homepage promises it. Their docs show only per-user
memory changing live, written after each response and deletable; weights, harnesses and settings change offline and end in a chosen
version (`research/adaptive-ai-adaption-labs.md`). *So:* our split between adapting the work and changing the system matches theirs.

**D1. On the first day, Sim Hours did not list the operator contract yet.** We expected the brief's "the contract page in Sim Hours lists the
exact tool names" to mean we could read the names today. On 21 December our endpoints page offered three contracts (agent invoke, contract check,
and the factory front door) and no operator. *So:* we build behind one adapter, and the tool names wait for the contract page
([research/sim-hours-contracts.md](../research/sim-hours-contracts.md)).
