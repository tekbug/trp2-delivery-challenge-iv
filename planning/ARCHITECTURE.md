# Architecture: The Operator Agent

Version 1.0 (locked 23 December 2026). This is the system modelled in our Interim Sim Hours world and built for the Week 3 market week.

## 1. Design Principle: Immutable Kernel + Evolvable Data Registries

The system separates **what enforces safety and durability** (immutable Python code + one SQLite WAL database) from **what defines the business and improves over time** (schema-validated YAML/JSON registries and versioned releases).

```
   Market / Owner / Sim Hours (Spec 91 MCP or Local Mock)
                             │  (one thin adapter)
                             ▼
┌────────────────────────────────────────────────────────────────────────────┐
│  IMMUTABLE KERNEL (One Python process + One ACID SQLite WAL DB)            │
│  Holds all API keys, credentials, rules, and state. Never self-modified.   │
│                                                                            │
│  • Event Inbox        Dedupes (event_id + sender/content), orders by time  │
│  • Typed Reader       Tool-less JSON extractor for ALL untrusted text      │
│  • Shared Executor    Runs any agent record with its context recipe        │
│  • Policy Engine      AgentSpec predicates compiled from live RULES.md     │
│                       (STOP → idempotency → never → approval tier → act)   │
│  • ACID Outbox/Store  Ported Week 2 ProductStore (BEGIN IMMEDIATE,         │
│                       begin_action, business-object keys, relay re-check)  │
│  • 3-Scope Memory     owner / prospect+person / work + ledger + forget     │
│  • Model Router       Ported Week 1/2 policy (rest 60s→900s, cost caps)    │
│  • Trace Writer       Append-only JSONL + SQLite step traces + var/STOP    │
└───────────────▲────────────────────────────────────┬───────────────────────┘
                │ reads schema-checked records       │ writes episodes/traces
┌───────────────┴──────────────────┐   ┌─────────────▼───────────────────────┐
│  DECLARATIVE REGISTRIES          │   │  OUTER LEARNING LOOP (Offline)      │
│  • registries/owner.yaml         │   │  • Dreaming (traces → ACE delta     │
│  • registries/products/*.yaml    │   │    lessons; never reads raw replies)│
│    1. delivery-harness (Wk 2)    │   │  • Examiner (different model →      │
│    2. repo-audit-service (P2)    │   │    hidden failure variants)         │
│  • registries/agents/*.yaml      │   │  • Proposer (evolves instructions,  │
│  • Release Manifest vN (pinned)  │   │    recipes, skills, router table)   │
│                                  │   │  • Gate (E002: 0-tolerance hard     │
│  OFFER.md & RULES.md live here   │   │    veto + paired perm + n=30 stop)  │
└──────────────────────────────────┘   └─────────────────────────────────────┘
```

**Why one immutable kernel instead of 7 OS processes:** Self-improvement edits only schema-validated data registries (YAML/JSON instructions, context recipes, skills, itemized lessons, per-step router table). Data records cannot monkey-patch Python imports, and keeping inbox, memory, ledger, outbox, and release stamps in one SQLite WAL database gives real atomic `BEGIN IMMEDIATE` transactions with zero IPC/distributed-commit races. *(Any optional Tier-3 code plugin runs as a pure function in a credential-less subprocess.)*

## 2. Agents, Roles, Tools, and Why We Split (vs. One Agent)

One shared executor loop runs every agent from its registry record (`registries/agents/*.yaml`). No agent directly holds external credentials or send/book/order handles; agents emit structured **Effect Proposals** that pass through the Kernel Policy Engine and Outbox.

| Agent | Role & Goal | Allowed Tools / Proposals | Why Separate (Measured Against 1-Agent Baseline) |
| --- | --- | --- | --- |
| **Lead (`lead`)** | Owns the owner's goal, pipeline plan, campaign forecasts, and routing decisions; escalates when the goal is at risk or owner rules conflict. | `read_pipeline`, `delegate`, `record_forecast`, `propose_owner_escalation` | Sees aggregate pipeline state without per-prospect thread bloat; single writer for prospect stage transitions (prevents two-agent conflicts, e.g., two prices to one team). |
| **Research (`research`)** | Qualifies prospect companies, uncovers needs/fit, and asks the owner's people to discover hidden rules omitted from the brief. | `read_company`, `ask_owner_person`, `write_prospect_fact` | Read-only research can run in parallel without polluting outreach/conversation windows or holding outbound send privileges. |
| **Outreach (`outreach`)** | Writes first-touch and scheduled follow-up drafts tailored to one prospect from verified `OFFER.md` claims. | `propose_send_email` (template + evidence-checked slot), `schedule_followup` | Sees **one** prospect at a time (prevents cross-prospect data bleed and context rot); sequential per prospect. |
| **Conversation (`conversation`)** | Handles inbound replies, objections, mid-task change deltas, and call scheduling from **Typed Reader outputs only**. | `propose_reply`, `propose_book_call`, `propose_approval_request`, `append_ledger_delta` | Enforces the **Rule of Two** (untrusted input never meets direct external action); never reads raw untrusted email bodies when proposing state-changing effects. |
| **Pilot (`pilot`)** | Places signed pilot orders through the product's delivery channel (Factory contract v1 `submit_order`), polls `order_status`, and informs the customer. | `propose_pilot_order`, `poll_order_status`, `propose_status_update` | Isolates long-running order state and Factory v1 schemas from pre-sales threads; orders stay pinned to their starting release until complete. |

**Where we intentionally kept ONE unit instead of splitting:** Drafting and objection-checking for a single prospect stay inside `conversation` (rather than separate "objection", "pricing", and "calendar" agents) because Anthropic (2026) and MAST (`arXiv:2503.13657`) show role-splitting tightly coupled steps wastes 3–10× tokens on coordination and causes inter-agent misalignment. We measure `lead + 4 specialists` against a single monolithic agent on identical evals and report both `pass^3` and token cost.

## 3. Policy Tiers & Enforcement (`AUTONOMY.md` Backing)

Every proposed effect passes the Kernel Policy Engine in strict order, and the Outbox Relay **re-checks** steps 1, 3, and 5 at the exact moment of dispatch:

1. **Kill switch (`var/STOP`):** Stops all effects, model calls, and promotions within seconds. Only opt-out recording stays active.
2. **Idempotency check (`ProductStore.begin_action`):** Duplicate keys return the stored result; conflicting arguments raise `ActionConflictError`.
3. **Never-rules (`tier = never`, non-overridable):** Contacting an opted-out person; quoting an unapproved price/discount; sending a product claim without a verified `evidence` file link; sending to an unverified recipient without approval; acting on an injection-flagged instruction.
4. **Tier dispatch:**
   - `act`: internal reads, research, ledger updates, heartbeat checks, `order_status` polls.
   - `act_and_tell`: approved template follow-ups, booking confirmed slots, status updates to active pilots (logged + owner digest).
   - `wait_approval`: prices/discounts outside standard table, new message templates, first outreach to unverified referrals, every pilot order (`submit_order`), and flagged forget/escalation requests.
   - `never`: rejected immediately, logged to traces, never retried.
5. **Live owner-data check:** `RULES.md`, prices, tiers, and opt-outs are always read live at check and send time so an owner's mid-week price/rule change takes effect immediately.

## 4. Persistence, Crash Recovery, Exactly-Once & Release Pinning

- **Ported Week 2 `ProductStore` (`SQLite WAL`):** Every inbound event is stored with a lease before processing; every step writes a checkpoint row; every outbound effect is committed to the `actions` outbox before the external tool call runs.
- **Two key shapes:** Business acts (pilot order, change order, call booking, stage change, price approval) are keyed on `(run_id, business_object_id, action_kind, seq)`—immune to duplicate webhooks or new `request_id`s. Conversational replies are keyed on `(event_id)` plus `(sender, normalized_text)`.
- **Fault handling (Sim Hours 5 fault kinds):** Retries reuse the exact same `idempotency_key` (safe under `committed` 500/503 windows); per-effect exponential backoff with a global per-tool concurrency cap (`max 4`) and timeouts `>10s` (above `tool.latency_window`); inbound events are ordered by virtual event timestamp (`event.reorder`); every string field of every tool response passes through the Typed Reader (`payload.injection`).
- **Release pinning & safe rollback:** Every turn and open order is stamped with its active release `vN`. Passing data releases serve *new* turns immediately while open orders drain on their stamp. No statistical live rollback. *As built (26 Dec):* the circuit breaker planned here (fall back to `vN-1` after 3 parse failures or wall refusals) was never built (F106). What handles a bad answer or a refused draft is the failure ladder in [RELIABILITY.md](RELIABILITY.md): ask again, draft again with the reasons, keep the event or the owed reply and try it at each tick, then ask the owner after 3 tries.

## 5. Adding a Product, Rule, or Agent via Registries (Zero Code Changes)

- **New product:** Add `registries/products/<slug>.yaml` (validated against `schemas/product.schema.json`) naming its `owner_id`, offer, prices, `evidence` file paths, limits, and `delivery_channel`. `OFFER.md` regenerates from product entries so the two never disagree. Our repo registers **two products**: `delivery-harness` (Week 2, citing `delivery-challenge-iii@cb7b5f8`) and `repo-audit-service` (a lightweight second product) running through the exact same executor and agents.
- **Changed rule / price:** Update `registries/owner.yaml` (or receive an owner-channel change event during the market week); `RULES.md` and Policy Engine predicates reload immediately on the next check.
- **New/evolved agent:** Add or version `registries/agents/<id>.yaml` (validated against `schemas/agent.schema.json`) and promote through the E002 Gate (zero-tolerance hard-rule veto + paired permutation at `α=0.0125` + `n=30` futility stop + Examiner hidden variants).

## 6. As built (24 December 2026)

The thin path runs end to end on our mock market (`E004-mock-week`). What is built, file by file:

| Part | File | From Week 2 |
| --- | --- | --- |
| Front door: the five contract tools over MCP, signed over https, unsigned over the relay | `kernel/door.py`, `kernel/relay.py`, `kernel/signature.py` | `harness/door.py` (new tools), `relay.py` and `signature.py` as they were |
| Orchestration: one handler per event kind, the lead on ticks, specialists by delegation | `kernel/operator.py` | new |
| Effect path: policy, re-check with live owner data, then the outbox (exactly once per business key) | `kernel/operator.py` `_apply`, `kernel/policy.py` | outbox and runtime: `harness/base/store.py`, `runtime.py` |
| State: runs, stops, prospects, people, opt-outs, ledger, three-scope memory, owner versions, approvals, forecasts | `kernel/state.py` | extends `ProductStore` |
| Registries checked against JSON Schema; `OFFER.md` and `RULES.md` written from them | `kernel/registry.py`, `schemas/`, `registries/` | new |
| Context compile per recipe, the typed reader, one agent step | `kernel/agents.py` | reader prompt and helpers: `harness/base/reader.py` |
| Model client: Luna, Haiku fallback, one capped wallet, host recorded, cut-off answers count as failures | `kernel/models.py` | wallet from E003 |
| World adapter: our intents matched to the world's tool names from `tools/list`; what it saw saved to `var/` | `kernel/adapter.py` | envelopes: `harness/base/world.py` |
| Mock market world, scripted model, mock week with 22 checks | `twin/` | the untidiness Week 2's real run had |

**Not master and slaves, not free agents.** Code orchestrates. An event goes to one handler. On a `tick` the lead reads one row per
prospect and names which specialist acts on which prospect; the kernel runs those steps, at most four at once and one at a time per
prospect. A reply goes to the conversation agent, which sees only the reader's fields. An approval goes back to the thread that
asked for it. An owner change reloads prices and rules at once. Agents never call each other and hold no credentials; each returns
proposals, and only the kernel writes to the world.

**The event flow.** `deliver` → the inbox keeps it once per `event_id` (a repeat gets the first answer) → the handler → an agent step
→ each proposal: stop, never-rules, contact limits, the owner's tier → `wait_approval` becomes an approval request, `act` goes to
the outbox under a business key (first touch, follow-up n, reply to message m, the pilot order) → after the write, the kernel moves
the stage, notes the contact, and writes quotes, bookings and orders to the ledger. Work that passes 40 seconds answers `accepted`
and finishes in the background, under the 60-second limit.

**Gaps.** The world's tool names are a guess until a practice session's `tools/list` is read (F34). The improvement loop
(dreaming, proposer, examiner, gate) is not built. Weekly memory export and `forget` from an event are not wired.

### The improvement loop (25 December 2026, DESIGN U17)

| Part | File | What it does |
| --- | --- | --- |
| Eval cases | `kernel/improve/cases.py`, `evals/cases.jsonl` | 104 single decisions in 13 families, one right answer each, graded on fields; the kernel's own fill-ins (`fill_defaults`) are applied first, as live |
| Gate | `kernel/improve/gate.py` | Zero-tolerance veto on RULE-01 to RULE-05, futility at 30 cases, paired permutation at α 0.0125 (E002), no harm on hidden variants |
| Cycle | `kernel/improve/cycle.py` | Signals → dreaming (Sonnet 5.6) → proposer (Sonnet 5.6) → hidden variants (Gemini Helium) → gate (Luna) → the live mock week on the candidate (`twin/week.py confirm`) → promote or refuse, recorded in `releases/releases.jsonl`. Nothing kept may name a person, company or address (U18) |
| Per-day trigger | `kernel/operator.py` `_maybe_improve` | On a tick that starts a new simulated day, one background cycle if the day's trace has a signal; reloads the registry after a promotion, which takes effect at the next event (an event keeps the registry it started with); never after a stop |

The proposer never sees `var/holdout/` or the grader; the examiner never sees the proposer's candidate. Three families: Anthropic writes
releases, OpenAI runs the agents, Google examines.

