# ARTIFACT: proposed architecture for a recursively self-improving operator agent (draft v1)

Evidence notes are in `/Users/tekbug/Documents/codebase/trp/delivery-challenge-iv/research/` (named in brackets after each decision).

## The shape: one face, two loops, one wall

```
 customers ──► FACE (one stable interface; each session pinned to one system version)
                 │
                 ▼
          INNER LOOP (fast, per task)            CONTROL PLANE (owner-only; nothing below can write it)
          lead agent + specialists  ── every ──►  kill switch → never-rules → tier table → idempotency ledger
          order ledger, deltas,        effect      quarantined reader for untrusted text, outbox
          progress ledger, recital                 sealed evals, scorer, monitor, append-only logs
                 │
                 ▼ one episode record per finished task
          EVIDENCE PLANE: append-only traces, gate decisions, outcomes by state, costs
                 │
                 ▼ between boundaries
          OUTER LOOP (slow): consolidate → propose → gate → shadow → canary → promote label (or roll back)
```

## Decisions

**D1. Agents, routing tables, skills and code are immutable, versioned records; sessions pin versions.** A change makes version+1 with
a parent pointer and `proposed_by` (owner, dreaming agent, research agent). A stale write is refused. A session pins the lead's version
and the lead pins its specialists'. Code is versioned by commit and pinned the same way. Promotion moves a label; rollback moves it
back in one step. Every version is kept in an archive, losing ones included, and a new proposal may branch from any archived version,
not only the champion. [agent-platforms-registries-memory §7.1; rsi-safety-and-gating §10.1, §10.15; rsi-self-modifying-systems (DGM
archive: 20.0% to 50.0% against 39.7% greedy)]

**D2. The inner loop adapts the work, never the system.** Every customer message is parsed by a cheap model into typed deltas (add,
revise, retract, switch, no change) and checked against an order ledger the harness owns: items have id, source message and status;
changes are appended events; the model may change a status, never delete an item. The ledger is recited at the end of the context each
step. Deltas are applied at tool-call boundaries; before any irreversible action the ledger version the plan was made from is compared
with the current one, and a mismatch forces a re-plan. A progress ledger with a stall counter re-plans after 2 stalls. "Done" is
declared by checking state, not by the model's word. Notes taken during a run expire with the run. [inner-loop-adaptation-and-environment
§"What this means" 1-6, 10]

**D3. Improvements take effect at session boundaries, not only nightly.** The outer loop may run during the serving day. A promoted
version serves sessions that start after promotion; running sessions finish on the version they started with (rainbow deployment).
Asymmetric exception: a change that only **tightens** (rollback, a stricter guard, the kill switch, an added opt-out) applies to all
sessions at once, at the next gate check. A change that loosens or alters behaviour never applies mid-session. [harness-amp-and-coding-agents
§15.1; rsi-safety-and-gating §10.14-15. The asymmetric rule is our own inference, not found in a source.]

**D4. A control plane outside self-improvement's reach.** Every send, booking and order is a request to a deterministic gate, which
checks in order: kill switch, never-rules (opt-out list, unapproved price, recipient not in the contact record), the tier table, the
idempotency ledger. Deny wins; a timeout denies. Untrusted text (replies, web pages) is read by a tool-less reader that fills a fixed
schema; effect arguments come only from closed sets we own (contact record, price list, calendar). Effects run through an outbox with
deterministic keys; email, which no receiver de-duplicates, is at-most-once with reconciliation against the sent log. The improvement
loop has no write access to: gate code, tier table, opt-out and price lists, contact record, outbox, kill switch, sealed evals, scorer,
monitor prompts, logs, the archive, money caps, the router's floors and ceilings, sandbox and network settings, and the rule that picks
which archived version to branch from. All of these are enforced by the executor, never by a prompt. [operator-control-and-durability §6; rsi-safety-and-gating §10.2-3;
rsi-self-modifying-systems (STOP switched off its sandbox in 0.42% of GPT-4 attempts despite a "DO NOT CHANGE" comment)]

**D5. Evidence plane: every finished task emits one episode record.** Trace, ledger and its delta events, outcome by state, stalls and
re-plans, prediction-versus-outcome gaps for irreversible actions, cost, and every gate decision. Traces are append-only and the agents
cannot edit them. The outer loop may propose new telemetry (an added trace field) as a low-risk change, so the system "sets up its own
observability". [inner-loop §10; harness-amp §15.2; rsi-safety §10.20]

**D6. Consolidation (the dreaming agent) writes candidates only.** On a schedule, it reads episode records and writes itemized lessons
with id, scope (this owner / general), source episodes, and helpful/harmful counters into a candidate store, never into the live one.
Whole-playbook rewrites are forbidden; edits are deltas merged by code. Lessons move candidate → active → disabled by evidence. A
separate environment notebook holds facts about tools, rules and kinds of customers, each with validation logs; an entry with no
confirming episode is not admitted. Successes and failures are both recorded. [rsi-learning-without-weights §7.1, 7.4, 7.6, 7.10;
inner-loop §7; harness-amp §15.4]

**D7. The research agent is an untrusted proposer with one hypothesis per change.** It runs on the strongest routed model (weak
models editing a system made it worse). It reads episode records and the dev pool only.
Each proposal names one record to change (instructions, context recipe, skill, routing table, or code), one hypothesis, a metric locked
before testing, and a regression case built from the failing trace that fails on the current version. Rule changes come with cases
where the rule should and should not fire, and an ablation (does deleting the rule do as well?). [harness-amp §15.2-3; rsi-safety §10.2]

**D8. The gate: trusted code plus a monitor from another model family.**
1. Integrity: refuse a diff that touches control-plane paths, tests, logging, exit paths or the scorer's inputs; hash the scorer and refuse
   to score if a hash changed.
2. Stage 1 on a small dev minibatch; stage 2 on the gate pool: champion and challenger paired on the same cases, K = 3 to 5 repeats,
   exact sign or permutation test, a pre-set margin. Returns accept/reject only.
3. Hard rules: one violation in any repeat rejects (pass^k = 1).
4. Replay of past episodes (regression) so a new lesson does not break old behaviour.
5. Winners are confirmed on a sealed pool; any gate or sealed case that leaks into a prompt, skill or memory is replaced.
6. The proposer never sees monitor scores; monitor findings go to the owner.
With 20-50 cases the gate can only show gains of about 10-15 points; smaller "not worse" changes are allowed only when they cut cost,
with a sealed re-check every few promotions. [rsi-safety §5, §10.3-11, §10.18-19]

**D9. Rollout: shadow, then canary, then label.** The challenger drafts on copied live traffic with side effects off; drafts are diffed
against the champion. Then it serves a small share of new sessions against a concurrent control, watching rule violations, complaints,
opt-outs and cost per action, with automatic rollback on breach. A small share of traffic stays on a frozen baseline so the loop does
not learn only from its own outputs. [rsi-safety §10.12-17]

**D10. Autonomy by change class.**
| Class | What | Promotion |
| --- | --- | --- |
| 0 | Tightening: rollback, stricter guard, added opt-out | Immediate, all sessions |
| 1 | Lessons, context recipes, environment notes, routing table (which model per step, inside fixed floors and caps), telemetry fields | Auto after gate |
| 2 | Agent instructions, skills | Auto after gate + shadow + canary |
| 3 | Executor and tool code | Gate + sealed + shadow + canary, and the owner sees the diff until 5 clean promotions |
| 4 | Rules, prices, tiers, opt-out, gate, evals, scorer, monitor, logs | Owner only; never self-modified |
[rsi-safety §10.21; operator-control §6.6; rsi-learning §7.9]

**D11. Shared learning is a scope flag plus two checks.** A lesson may move from "this owner" to "general" only if a deterministic scan
finds no name from the owner, product or contact registries in it, and a held-out run on a different product's mock shows it does not
hurt and helps on at least one case. [user decision 21 Dec; rsi-learning §7.7]

**D12. Recursion in two levels.** Level 1: the system improves its serving agents (D6-D9). Level 2: the system improves its own
improvers (the dreaming and research agents' records), judged only by the sealed-pool gain of the proposals they produce, never by how
many the gate accepts. Level 2 starts only after level 1 has shown at least one promoted, sealed-confirmed improvement. [rsi-safety §10.19,
the Darwin Gödel Machine's agent improves its own improver: rsi-self-modifying-systems]

**D13. Multi-agent shape: one writer per piece of state.** The lead owns the plan; one conversation agent owns each prospect thread;
research and pilot agents read or propose. Parallelism only for reading and reviewing. One level of delegation. Each split is kept only
if it beats a single-agent baseline on our mock. [agent-platforms §5, §7.7-8; harness-amp §15.7]

**D14. Reuse.** The Week 1 router picks a model per step, and its table is a class-1 learnable record. The Week 2 harness is product
number one behind its Factory contract; its gate and hidden-check pattern become our gate; its mock of the outside world is the start of
the operator's mock. [verified-delivery-harness skill; week2-self-repair-baseline]

**D15. Cost.** Text-level learning is reported at a few to tens of dollars per optimisation ($2.9 for ACE, $18 for Training-Free GRPO);
code self-modification at about USD 22,000 a run for the Darwin Gödel Machine. Our gate at 30 cases × K 3 × 2 versions is 180 runs per
candidate; at about $0.02 a simulated run that is about $3.60 per candidate, paid from an improvement budget separate from the $2 per
order cap. [rsi-learning §7.9. The $0.02 per run is an estimate, not measured.]
