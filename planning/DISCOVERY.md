# Discovery: what surprised us

Newest first. Each entry says what we expected, what happened, and why it matters. Its number is D1 to Dn, and ★ marks the ones worth telling
people.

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
