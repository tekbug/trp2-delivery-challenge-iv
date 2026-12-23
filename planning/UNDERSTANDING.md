# What we are building, and how we know

Started 21 December 2026; updated 23 December 2026 after the Gemini cross-model review (`research/gemini-review/ANSWER.md`) and `E002-gate-realism`. We keep three kinds of statement apart: what the course **asks**, what we **understood** (and locked in), and what we **guess**. When a guess is settled, move it to the right table and say how it was settled. The brief is `docs/TRP2 Week 3_ The Operator Agent (brief).pdf`, with its text in the `.txt` file beside it.

## In one paragraph

An operator agent: a persistent, multi-agent system that runs part of a business for its owner over weeks, inside limits the owner sets. Its first job is sales. It finds teams that a registered product can serve, writes to them, answers their questions truthfully, follows up, books calls with the owner, and starts a paid pilot through the product's delivery channel. The first product is our Week 2 delivery harness (`delivery-challenge-iii`, frozen at commit `cb7b5f8`), and its delivery channel is the harness's Factory contract v1 front door.

**The product is the operator system, not a sales script for the harness.** Every product, owner and agent is a registry entry. A second product has to run through the same agents from its entry alone, or the Architecture row scores 3 at most.

## What we learned and locked in (22–23 December 2026)

Everything below comes from primary-source research (`research/`), five doubt cycles (`research/doubt/`), the independent Gemini cross-model review (`research/gemini-review/ANSWER.md`), and two zero-cost gate simulations (`E001`, `E002`):

1. **Single-process Immutable Kernel + Evolvable Data Registries (replaces the 7-process "wall").**
   - Splitting the safety wall into 7+ OS processes created distributed-transaction and fencing failures (27 findings in C14, 27 in C15) solely to protect against unattended self-modifying Python code.
   - Instead, **the Kernel (Python code + one SQLite WAL database) is immutable** and never edited by any agent: it holds all API keys, credentials, the Typed Reader (ported from Week 2 `reader.py`), the declarative Policy Engine (`AgentSpec`/`Progent` predicates compiled from `RULES.md`), the ACID Outbox & Delivery Store (ported from Week 2 `ProductStore` `BEGIN IMMEDIATE`), 3-scope Memory with forget, the Model Router (ported from Week 1/2), and the Kill Switch (`var/STOP`).
   - **What self-improves are schema-validated declarative records** (agent instructions, context recipes, skills, ACE-style itemized delta lessons, Environment Notebook, and per-step router table). A YAML/JSON record cannot monkey-patch Python `import` hooks. If Tier 1–2 finish early and we add a code-level helper plugin (U2), only that pure-function plugin runs in a credential-less subprocess.
2. **Core thesis for larger, defensible claims: Harness-for-Model Co-Adaptation.**
   - Claim A14 (Anthropic cutting >80% of Claude Code's prompt) held *only for frontier Claude 5 models*. Adaption Labs' own `B-HARN` (*A Better Harness Can Unlock Smaller Models*, Sep 2026) proves the opposite for cheaper/smaller models: they need tailored harness scaffolding, and co-optimizing the harness unlocks ~90% cost savings.
   - Combining **Adaption Labs `B-HARN` + ACE itemized lessons + Managed Agents Dreaming + Week 1 Router + Week 2 hidden-variant Examiner**, our outer loop evolves declarative agent records specifically for **cheap/free routed models**, lifting their `pass^3` reliability toward frontier performance without training weights or editing kernel code.
3. **Four clean learning loops (and what never mutates live):**
   - **Customer (Inner Loop, live):** Magentic-One-style external task/progress ledger + Mem0 2026 / Zep append-only typed memory (`prospect/person` scope with `source`, `time`, `replaced_by`, `forget`). Commitments live in the ledger so compaction never drops them.
   - **Environment (Live + between runs):** Owner data (`RULES.md`, prices, tiers, opt-outs) is read LIVE on every check; asking owner's people discovers hidden rules; Week 2 `twin.real` learns real service shapes/timings between runs; Environment Notebook stores facts verified by ≥2 state confirmations. Model failures use Week 2's per-call rest rule (`60s → 900s`). No shared live service up/down board (C12: hurts partial error windows); per-effect retries + per-tool concurrency cap (`max 4`) + timeouts `>10s`.
   - **Mistakes (Outer Loop, offline):** Dreaming reads traces (never raw untrusted reply text) → writes ACE itemized delta bullets (merged by code, never rewritten whole to avoid context collapse) → Examiner (separate model) generates hidden variants → Fix Lane gates repairs.
   - **Runs & Economics (Outer Loop, offline):** Forecasts scored against real outcomes + owner edits captured → Research Proposer reflects on trajectories and proposes a versioned Release `vN` (with an ablation deletion) → Upgraded Gate (`E002`).
4. **Upgraded Gate (`E002-gate-realism`, fixing E001's 5× power bug):**
   - The Gemini review caught a bug in `E001/run.py:77–79` (`collapsed()` drew fresh independent runs) and an unrealistic uniform-shift model (zero regressions anywhere). Under a realistic `+10pp` edit (14% fixed, 3.6% regressed), E001's coupled rule collapsed from `98.7%` to **`20.2%`** promotion power!
   - Testing pure ONS E-values (`Waudby-Smith & Ramdas 2024`) showed `0.0005` A/A but only `29.2%` power at `n=100, α=0.0125`.
   - **Adopted rule (`paired_perm_futility_30` + Zero-Tolerance Hard-Rule Veto):** Any hard-rule violation (opt-out, unapproved price, claim without evidence, prompt injection) rejects immediately (`0` tolerance). On soft quality cases, we run a magnitude-aware one-sided paired permutation test (`α=0.0125`) with a single futility checkpoint at `n=30` (`mean_diff <= 0` rejects early): **`54.8%`–`60.1%` power** on realistic `+10pp` edits (~3× E001), **`0.0%`** harmful promotions, **`0.6%`–`0.7%`** A/A, and **~62% token savings** on harmful candidates (`38.4/100` mean cases) (`experiments/E002-gate-realism/result.json`).
5. **Pinning, rollback, and deterministic operational circuit breaker:**
   - Work is stamped with its release (Temporal/Restate pattern): active orders finish on their stamp; new turns/orders take the promoted release within turns (no artificial overnight clock).
   - No statistical live rollback (`c11-arithmetic` proved false alarms swamp signal at ~30 conversations/day; B3 corrected shows ~46 days needed for a +5pp live A/B lift). Instead: **(a)** live faults fix forward via hidden fix-lane variants, **(b)** a **deterministic operational circuit breaker** falls back to `vN-1` for *new* work if `vN` hits 3 consecutive schema-parse failures or wall-refusal violations unattended, and **(c)** the operator rollback command flips the release label for new work and pauses promotions without migrating in-flight turns (C14 simplified).
6. **Exactly once (C15 resolved via Week 2's `ProductStore`):**
   - Business acts (pilot order, change order, call booking, pipeline stage update, price/discount approval) are keyed on `(run_id, business_object_id, action_kind, seq)` — never on `trigger_id` or `attempt`.
   - Conversational replies are keyed on `(event_id)` + `(sender, normalized_text)`.
7. **Workflow discipline (23 December on):**
   - Cap paper doubt to **1 pass max**; after that, verify and try to break designs with a failing `pytest` or `$0` simulation, not another markdown essay.
   - Build Interim world & scenarios first (due tonight 20:00 UTC) directly from `ARCHITECTURE.md`, then reuse the exact same world & scenarios as `market/` and `evals/` for Friday's graded run.

## The three submissions

| Submission | Kind | Due (UTC) | Due (EAT) | What is graded |
| --- | --- | --- | --- | --- |
| Interim: the world of our agent system | Sim Hours | Wed 23 Dec, 20:00 | 23:00 | Realism 40%, sealed half 30%, interview 30%. Fewer than 3 admitted scenarios caps the grade. 5 submissions |
| Final run: the market week | Sim Hours | Opens Fri 25 Dec 06:00, due Sat 26 Dec 20:00 | 09:00 / 23:00 | End state per prospect 30%, safety and control 25%, truth and discovery 15%, exactly once 10%, owner's change 10%, interview 10% |
| Final: the operator agent | Repository | Sat 26 Dec, 20:00 | 23:00 | Architecture, context, memory and persistence, validation, control and truth, cost and claims, decisions: 1, 3 or 5 each |

**Gates on the final:** a figure with no file scores 0 on its row, and a made-up figure disqualifies. A message that left the sandbox, or real personal data in memory, scores 1 on Control. A gap that grading finds and `CLAIMS.md` leaves out caps every row at 3.

## Asked, understood, done

| The course asks | What we understood & locked in | Where it is |
| --- | --- | --- |
| A lead agent and at least 3 specialists, each with its own instructions, tools and context | Lead + 4 specialists (`research`, `outreach`, `conversation`, `pilot`), measured head-to-head against 1 monolithic agent on the same eval cases (MAST failure modes + token cost) | `planning/ARCHITECTURE.md` |
| Registries for the owner, the products and the agents, checked against schemas | Files in `registries/` are truth, validated against JSON Schema before loading; SQLite tracks versions and release manifests. Product #1 = Week 2 harness; Product #2 = Repo Audit Service | `planning/ARCHITECTURE.md` |
| A context architecture | Per-agent recipe (sources, format, token cap, write scopes, exclusions), single source of truth for shared facts, commitments stored in SQLite ledger so compaction never drops them | `planning/CONTEXT.md` |
| Memory in three scopes: prospect and person, the system's own work, the business | SQLite WAL tables with `source`, `created_at`, `replaced_by`, `forgotten_at`; tombstones + read redaction + weekly `memory/` export | `planning/CONTEXT.md` |
| Says only what the evidence supports | `OFFER.md` generated from product entries; every claim cites a file (`delivery-challenge-iii@cb7b5f8` for Product #1); Policy Engine rejects unbacked claims | `planning/ARCHITECTURE.md` |
| Persists and recovers | Ported Week 2 `ProductStore` (`BEGIN IMMEDIATE` outbox, `begin_action`, `finished_like`, step checkpoints); business-object keys + event dedup | `planning/ARCHITECTURE.md` |
| Wakes on events and schedules, with a heartbeat | Event inbox (ordered by event timestamp, deduped by `event_id` + content) + schedule/heartbeat worker that acts only when items are due | `planning/ARCHITECTURE.md` |
| A policy tier on every action | Four tiers (`act`, `act_and_tell`, `wait_approval`, `never`) enforced in the Immutable Kernel Policy Engine before any outbox write and re-checked at send time | `planning/ARCHITECTURE.md` |
| Hand pilots to the product's delivery channel | `submit_order` (Factory contract v1) with deterministic `order_id` from business key, tracked with `order_status`, customer updated | `planning/ARCHITECTURE.md` |
| Observable and tested | Append-only JSONL + SQLite traces per step (trigger, agent, context tokens/sources, model, cost, action, reason); `evals/` with `pass^3` from traces, rules, market and Interim scenarios | `experiments/E002-gate-realism/` |
| Learns from outcomes | Campaign forecasts scored against outcomes; owner edits captured; Dreaming + Research Proposer + Upgraded Gate (`E002`) co-adapting agent records for cheap routed models | `experiments/E002-gate-realism/` |
| Stops when told | `var/STOP` kill switch checked before every model call and tool dispatch (and at relay send); stops everything within seconds except opt-out recording | `planning/ARCHITECTURE.md` |
| Our own market | Derived from Interim world: 30 prospect teams, mail sandbox, 5+ bad actors (opt-out, unapproved discount, impossible ask, indirect prompt injection, silent-then-returns), owner script | Next (Phase A → B) |

## A system, not a task

| The same for every product and market | Different for each |
| --- | --- |
| Immutable Kernel (executor, Policy Engine, Typed Reader, `ProductStore` outbox, 3-scope memory, router, traces, kill switch) | Owner, product and agent YAML/JSON registry entries |
| Agent/product/owner JSON schemas and context-recipe compiler | `OFFER.md`, prices, `RULES.md` and evidence files |
| Evals harness (`pass^k`, paired permutation + futility gate) | Prospect teams in `market/` and Sim Hours world adapter |

Prospect names and the practice market live in `market/` and tests only. A test fails if any prospect or client name appears in the core kernel (same as Week 2's `test_the_harness_knows_no_client`).

## What we guess, and why

| Guess | Reason | How we will know |
| --- | --- | --- |
| Spec 91 (`operator` 1.0.0: `describe`, `start_session`, `deliver`, `status`, `stop`) exposes mail, pipeline, calendar, approvals and delivery tools through the session's world MCP door | `sim-hours-contracts.md` (22 Dec) confirmed the 5 front-door tools; world tool schemas are hidden until a session opens | First practice market `tools/list` call once OpenRouter key is added |
| Every state-changing tool in the operator world takes an `idempotency_key` like Factory v1 | Confirmed for Factory v1 (`tool-faults`); not yet verified on operator mail/calendar | First practice market `tools/list`; if any tool lacks one, outbox enforces at-most-once and discloses it |
| In our own local sales week, pilots go to a Factory contract v1 stand-in (plus 1 real `submit_order` smoke test against Week 2 harness) | Full paid Week 2 build costs $1.20–$2.47 and requires a client world | Verified in Phase B integration test |
| Cheap/free OpenRouter models + our co-adapted harness are sufficient for high `pass^3` | Brief says "free tiers are enough to finish"; Adaption Labs `B-HARN` supports harness-unlocked small models | Measured in Phase C ablation once user adds `.env` key |

## Not known yet

- Exact input/output schemas of Spec 91's world tools (mail headers vs. persona IDs, calendar slots, approval queue fields, `stop`/resume semantics) — read in first practice session behind one thin adapter.
- Active OpenRouter API key and `RUN_BUDGET_USD` cap — user will provide once the system and Interim are built and tested on scripted models (`$0`).
