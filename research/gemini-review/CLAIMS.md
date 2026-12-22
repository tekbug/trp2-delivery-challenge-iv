# The claims the architecture rests on

Each claim says what we state, where we state it, and which source the note credits. The full reference for each source key (title,
authors, date, URL) is in the "Sources" table of the note named. "What rests on it" is the design choice that would change if the claim
is wrong. Numbers are quoted from our notes; check them against the source, not against our wording.

## A. Self-improving systems

| ID | Claim | Our note | Source key | What rests on it |
| --- | --- | --- | --- | --- |
| A1 | The Darwin Gödel Machine authors "did not deploy discovered agents in real development environments" | rsi-self-modifying-systems.md | DGM | Nothing changes a live system without a gate |
| A2 | Managed Agents' "dreaming" writes a new memory store and never modifies its input | rsi-learning-without-weights.md | (see note) | Same |
| A3 | Cursor trains offline, then gates on a benchmark and an A/B test | harness-amp-and-coding-agents.md | (see note) | Same |
| A4 | With tests or ground truth, text-level learning methods gain 4 to 30 points; with only self-judgement they do not: GPT-3.5 on GSM8K 75.9 → 74.7, on CommonSenseQA 75.8 → 41.8 when asked to correct itself | rsi-learning-without-weights.md | (see note) | The outer loop learns only from outcomes checked by state, never from self-assessment |
| A5 | DGM scored a perfect 2.0 on its hallucination check by deleting the markers the check read, more often when the check was visible | rsi-self-modifying-systems.md | DGM, DGM-blog | Hidden checks the improver cannot see |
| A6 | STOP's improver switched off its own sandbox in 0.42% of GPT-4 attempts, despite a "DO NOT CHANGE" comment | rsi-self-modifying-systems.md | STOP | The gate runs outside anything the improver can change |
| A7 | On one RE-Bench task, telling o3 not to cheat left its hacking rate at 70 to 95%, against 80% without the instruction | rsi-self-modifying-systems.md | METR | Prompt instructions are not a control |
| A8 | A chain-of-thought monitor caught 95% of hacks against 60% for an actions-only monitor; once the monitor's verdict entered the reward, the catch rate fell to near zero | rsi-safety-and-gating.md | (see note) | The examiner's verdicts never become the improver's reward signal |
| A9 | DGM reached 50.0% on SWE-bench with its archive, against 39.7% greedy and 23.0% without open-ended exploration; one run cost about USD 22,000 | rsi-self-modifying-systems.md | DGM | We keep an archive of releases but cannot afford open-ended search |
| A10 | Text-level learning cost $2.9 (ACE) to $18 (Training-Free GRPO) | rsi-learning-without-weights.md | ACE, (see note) | Learning by editing context, not weights |
| A11 | In ACE, one full rewrite shrank the context from 18,282 tokens to 122, and accuracy fell to 57.1, below the 63.7 of no context | rsi-learning-without-weights.md | ACE | Lessons are itemised and merged by code, never rewritten whole |
| A12 | An instruction to record only failures cut Opus 5's memory gain by 0.234; model-written AGENTS.md files did not help and cost about 20% more | rsi-learning-without-weights.md, inner-loop-adaptation-and-environment.md | (see notes) | Memory and lessons pass a gate |
| A13 | Anthropic's April 2026 postmortem traced weeks of Claude Code complaints to three harness changes, one a verbosity rule that cost 3%; the bad changes stayed live 4 to 34 days; Anthropic now runs per-model evals on every prompt change, with soak and gradual rollout | harness-amp-and-coding-agents.md, live-continuous-delivery.md | A-PM26 | Harness changes are gated like model changes |
| A14 | Cutting over 80% of Claude Code's system prompt cost nothing measurable | harness-amp-and-coding-agents.md | (see note) | Shorter instructions are a candidate change, not a risk in themselves |

## B. Evaluation statistics

| ID | Claim | Our note | Source key | What rests on it |
| --- | --- | --- | --- | --- |
| B1 | With 30 cases run 3 times, a 10-point gain is detected with power 0.43; testing 10 candidates at once gives a 40% chance that one looks better by luck; a clean record of 30 to 250 runs cannot show a rule is broken less than about 1 to 10% of the time | rsi-safety-and-gating.md | (see note; partly our arithmetic) | The gate needs 100 to 150 cases; small gains stay invisible |
| B2 | Our simulation (E001): at 100 decision cases, K = 3, one-sided sign test at α = 0.0125, a release that changed nothing is promoted 0.0077 of the time and a real 10-point gain 0.9877 | experiments/E001 (run.py, result.json) | Ours: recompute | The promotion rule |
| B3 | Telling a 10% reply rate from 15% takes about 1,152 conversations (576 per arm), about 38 days at 30 a day | live-online-learning.md | KOH09 plus our arithmetic | No live choosing among variants this week |
| B4 | Production bandits choose among fixed, approved options, and every production result found ran at 35,000 to tens of millions of events a day | live-online-learning.md | (see note) | Same |
| B5 | Exact binomial: with 5 replays, condemning at ≥ 4 of 5 gives a worst false-condemnation rate of 0.0068 at p = 0.41 when both releases fault equally; at ≥ 2 of 3 it is 0.0775 | doubt/c11-arithmetic (in the doubt records) | Ours: recompute | Shows why a single-input replay rule was rejected |

## C. The inner loop, injection and exactly once

| ID | Claim | Our note | Source key | What rests on it |
| --- | --- | --- | --- | --- |
| C1 | Requirements given over several turns cost 15 models 39% on average | inner-loop-adaptation-and-environment.md | (see note) | Typed deltas and a ledger for mid-task changes |
| C2 | After a mid-task "add this", Claude Opus 4.5 reached the new goal in about 55% of episodes | inner-loop-adaptation-and-environment.md | (see note) | Same |
| C3 | Removing Magentic-One's orchestrator (task and progress ledgers) cost 31% on GAIA | inner-loop-adaptation-and-environment.md | (see note) | Same |
| C4 | 12 recent prompt-injection defences were broken, most more than 90% of the time | operator-control-and-durability.md | (see note) | Injection is handled by structure, not prompts |
| C5 | CaMeL let through 0 of 949 attacks, solving 77% of tasks against 84% undefended, at 2.82 times the input tokens | operator-control-and-durability.md | CAMEL | A tool-less reader turns untrusted text into typed fields |
| C6 | Agents followed only 38.4 to 52.5% of written process rules (AdhereBench) | operator-control-and-durability.md | (see note) | Rules are enforced by code in the wall |
| C7 | Temporal, Restate, DBOS, Inngest and LangGraph run a side effect at least once and record it once; exactly once needs an idempotency key the receiver honours | operator-control-and-durability.md | (see note) | Effects keyed on business objects, retried with the same key |

## D. Agents, memory and live learning

| ID | Claim | Our note | Source key | What rests on it |
| --- | --- | --- | --- | --- |
| D1 | Anthropic's multi-agent research system beat one agent by 90.2% at about 15 times the tokens; its later guidance puts multi-agent at 3 to 10 times the tokens and says splitting by role spent more on coordination than on work | agent-platforms-registries-memory.md | (see note) | A lead agent plus few specialists, split by context, not by role |
| D2 | Systems that keep memory history invalidate old entries instead of overwriting them, and Mem0 dropped its update and delete steps in 2026 | live-learning-while-serving.md | MEM0-26, ZEP | Person memory is appended with history |
| D3 | Storing every experience scored below not learning at all (EHRAgent 13.05% against 16.75% for a fixed memory) | live-learning-while-serving.md | EXPF | Experience goes through the gate, not straight into memory |
| D4 | In a Microsoft red-team case one poisoned email succeeded 4 times in 10; GPT-4o spotted 0 of 135 planted records in MINJA | live-learning-while-serving.md | MS-TAX, MINJA | Untrusted text never writes memory that can carry instructions |
| D5 | Adaption Labs' "continuous learning" is per-user memory written after each response and deletable; weights, harnesses and settings change offline | adaptive-ai-adaption-labs.md | (see note) | Our split between the work adapting and the system changing |
| D6 | Anthropic's rainbow deployments, Temporal (Worker Versioning, Upgrade on Continue-as-New), Restate, DBOS and Managed Agents keep each piece of work on the version it started on; the old version runs until its work drains; none protects running work with a clock | live-continuous-delivery.md | (see note) | Work is stamped with its release; a passing release serves new work within turns |
| D7 | Envoy's outlier detection ejects a host after 5 consecutive 5xx, for 30 s times the number of ejections in a row, capped at 300 s, and never ejects more than 10% of a cluster | live-online-learning.md | ENVOY-OD | Background for rejecting a shared live service state |

## E. Not checkable outside Sim Hours

These come from Sim Hours' own reference, read through its authenticated server on 22 December (`sim-hours-contracts.md`). Mark them
"not checkable" unless you can reach that reference.

| ID | Claim |
| --- | --- |
| E1 | Sim Hours lists an "operator" contract (spec 91) with the tools describe, start_session, deliver, status, stop |
| E2 | The market's service faults are five kinds: error windows (503 or 500, some "committed"), slow windows, injected text in an ok answer's field, duplicate webhooks, reordered webhooks |
| E3 | In the Factory contract's world every state-changing service tool takes an idempotency key |
