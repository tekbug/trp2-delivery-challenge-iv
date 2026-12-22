# Discovery: what surprised us

Newest first. Each entry says what we expected, what happened, and why it matters. Its number is D1 to Dn, and ★ marks the ones worth telling
people.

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
