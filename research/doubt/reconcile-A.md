# Reconcile: reviewer A (self-improvement side), cycle 1

Classes: CM contract misread · ACT valid and actionable · TO valid trade-off · N noise.

| # | Finding (short) | Class | What changes |
| --- | --- | --- | --- |
| 1 | "Not worse but cheaper" breaks "beats the previous version" | ACT | Remove the not-worse lane. Promotion needs a win on the owner-fixed objective. Cost-only changes go to the owner as suggestions |
| 2 | Gate as sized rejects most real gains (+10 pts: power 0.43) | ACT + TO | Bundle a cycle's lessons and edits into one candidate release (bigger effect, one test); make gate cases short and cheap so n can grow; state that gains under ~10 points are invisible; measure the promotion rate on a mock week before trusting the loop |
| 3 | No correction for many candidates; no rejection budget | ACT | One candidate release per cycle (Bonferroni if more); a rejection budget, then the gate pool is refreshed by the owner |
| 4 | Zero tolerance applied to the challenger only; noisy; gate-denied attempts uncounted | ACT | Champion and challenger run side by side; hard-rule *attempts* logged by the effect gate count, judged by deterministic state checks; a challenger with more attempts than the champion loses; any attempt by either goes to the owner |
| 5 | Eval runs leak into the evidence the learners read; sealed traces published | ACT | Episode records carry an origin tag (live, dev, gate, sealed, shadow); learners read live and dev only; gate and sealed traces stay in an unpublished store; our sealed cases are our own, never Sim Hours' sealed halves; a leak is flagged to the owner, who replaces the case |
| 6 | Telemetry proposals contradict "logs are no-write" | ACT | The loop may propose derived views over live traces (read-only queries), not logging code; a view that reads only live traces is accepted by a static check |
| 7 | Level 2 optimised against the sealed pool; cannot get a signal | ACT | Drop level 2 this week. Improver records are owner-only. Recursion this week = the proposer reads the archive of past proposals, verdicts and outcomes ("what it learned, what improved, what it thinks can improve") |
| 8 | Shadow and canary carry no outcome evidence at 30 prospects | ACT + TO | No canary or frozen baseline during the market week; shadow is a safety screen (deterministic checks + monitor on drafts), not outcome evidence; outcome evidence comes from the mock gate |
| 9 | Canary harm metrics read by a reader the loop can change | ACT | Reader prompt, schema and model owner-only (same as B22) |
| 10 | Class 0 ungated, unverifiable, mid-session | ACT | Removed (same as B12) |
| 11 | Class table contradicts its citations | ACT | Instruction edits that add or change a must/never need the owner; code diffs always need the owner (evidence: no system deploys code changes automatically); routing table learnable only inside owner-set floors and never for reader, gate or monitor models; improver records, reader, eval cases owner-only; lessons promote only inside a gated release |
| 12 | Path check does not stop class-3 code | ACT | Process separation (B17); candidate code runs with no network and read-only eval mounts; the monitor can veto, not just report |
| 13 | Injection in replies becomes a "general" lesson | ACT | Learners read only reader-extracted fields, never raw reply text; any lesson that mentions a price, discount, offer, recipient or product claim needs the owner; prices appear in messages only through code-filled slots, and a deterministic scan rejects prices in free text |
| 14 | Name scan cannot catch mirroring; "helps on one case" is noise; one owner | ACT + TO | Moving a lesson to "general" needs the scan plus the owner's reading; a gate win on the other product's mock, not "one case"; with one owner this week, cross-owner transfer is off by default and stated as untested |
| 15 | Lessons not pinned; counters flip status live | ACT | Release manifest (B15); counters are evidence for the proposer, not promotion triggers |
| 16 | Old price in a pinned lesson after an owner change | ACT | Prices never live in lessons, notes or skills; code fills them from live owner data |
| 17 | Branching from any archived version is unsupported here | ACT | Branch from the champion only this week; the archive is for rollback and for the proposer to read; versions rejected for hard-rule attempts are marked |
| 18 | Proposer picks its metric; its tests join the gate | ACT | The objective is fixed by the owner; proposer-written cases go to the dev pool only; "fails on current" means fails K of K; fix the citation; the improver's model floor is owner-set |
| 19 | Replaying a sales conversation is counterfactual | ACT | Replay = re-run the scenario seed (persona, goal, hidden facts) with a fresh simulator, from invented personas only |
| 20 | One simulator and grader for every pool | ACT + TO | The mock and simulator are owner-only; the sealed pool uses a second simulator configuration (another model family or persona set); no promotion during the graded run except, if the user agrees, at its one overnight boundary |
| 21 | The rules reward doing less | ACT | The objective counts progress (ledger items done by state, prospects advanced, meetings booked); a version with lower activity cannot win |
| 22 | Late outcomes never joined to the version | ACT | Every effect records its release id; replies and meetings join back by thread and release as appended outcome events |
| 23 | Cost undercounted; improvement budget uncapped | ACT | Full cost list; a daily improvement cap the user sets; measure cost and time per gate case in the first experiment |
| 24 | Release process with extra steps? Promotion rate never estimated | ACT + TO | The first experiment is a mock week that counts promotions and sealed-confirmed gains; expected this week: 0 to 2 promotions, said plainly |
| 25 | Store grows; notebook admission bar low | ACT | Consolidation de-duplicates and trims; a notebook fact needs 2 confirming episodes judged by state; no facts about "kinds of customers" from fewer than 5 prospects |
