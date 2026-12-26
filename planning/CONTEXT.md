# Context Architecture

Version 1.0 (locked 23 December 2026). Every agent's context is assembled deterministically by the Kernel's **Context Compiler** from the agent's `context_recipe` field in `registries/agents/<id>.yaml`. No agent ever sees the full raw history or another prospect's data unless explicitly declared below.

## 1. Per-Agent Context Recipes & Size Budgets

| Agent | What Enters Context (Ordered) | Source(s) | Format | Token Budget (Input Cap) | What It May Write | Explicitly Kept Out |
| --- | --- | --- | --- | ---: | --- | --- |
| **`lead`** | 1. Immutable base rules (rendered from live `RULES.md`)<br>2. Owner goal & measure + current campaign forecast<br>3. Pipeline summary table (1 row per prospect: id, stage, last_at, open_blocker)<br>4. Active ACE lessons (`scope=lead`) | `owner.yaml`, SQLite `pipeline` view, `lessons` | Structured JSON + concise markdown table | `6,000` tokens | Task delegations, campaign forecasts, pipeline stage changes, owner escalations | Raw email bodies, full prospect thread transcripts, API keys, eval cases |
| **`research`** | 1. Immutable base rules<br>2. Target company record + known people list<br>3. Product fit criteria & limits (`products/<id>.yaml`)<br>4. Environment Notebook facts (verified only) | `products/*.yaml`, SQLite `prospects`/`people`, `notebook` | Typed JSON cards | `4,500` tokens | Typed prospect/person facts (`source`, `time`), owner-person questions | Other prospect companies, outbound email templates, pricing approval history |
| **`outreach`** | 1. Immutable base rules + live opt-out status check<br>2. **Single** target prospect + person memory card<br>3. Generated product offer & verified `evidence` claims + approved templates<br>4. Active ACE lessons (`scope=outreach`) | `owner.yaml`, `products/*.yaml`, SQLite `memory(prospect_id)` | Typed JSON + template slot schema | `4,000` tokens | Draft effect proposals (`propose_send_email`), follow-up schedules | **All other prospects**, raw inbound replies from other people, unapproved pricing |
| **`conversation`** | 1. Immutable base rules + live prices/tiers<br>2. **Single** prospect thread **Ledger** (structured commitments, open questions, deltas — recited at end of prompt)<br>3. **Typed Reader** extraction of latest inbound message (quoted question text tagged `<untrusted_quote>`)<br>4. Verified product `evidence` & objection answers<br>5. Active ACE lessons (`scope=conversation`) | `owner.yaml`, `products/*.yaml`, SQLite `ledger` + `memory(person_id)`, `Typed Reader` | Structured JSON + end-recited ledger block | `5,500` tokens | Ledger deltas, draft replies, call booking / approval proposals | **Raw unparsed inbound emails**, other prospects, direct external tool handles, eval cases |
| **`pilot`** | 1. Immutable base rules<br>2. Active pilot order ledger (spec, accepted price version, change deltas, Factory v1 `order_id`)<br>3. Product `delivery_channel` schema + latest `order_status`<br>4. Customer contact card (single company) | `products/*.yaml`, SQLite `orders` + `ledger`, delivery adapter | Typed JSON | `4,000` tokens | `propose_pilot_order`, change-order batch, customer status update drafts | Pre-sales outreach history, other customers' orders, unapproved discounts |
| **`typed_reader`** *(Kernel, tool-less)* | 1. Strict JSON extraction schema + current thread ledger item IDs<br>2. Single raw untrusted text payload inside `<untrusted_message>...</untrusted_message>` | Event Inbox or external tool string field | Single-turn strict JSON schema | `2,500` tokens | Structured extraction JSON only (zero tools, zero direct memory/effect writes) | Everything else (no tools, no owner secrets, no pipeline state) |

**Budget enforcement (as built, 26 Dec):** the context compiler (`compile_context`) estimates tokens before every call (`tokens_in_est` in each `agent.step`). Only a step over 100% of its budget is cut: priority 5 sections first (notebook, playbook, lessons), then 6 (pipeline, hand-off notes), then 7 (the ledger, closed rows first); lists are halved before they are dropped, and priority 8 and 9 (rules, prices, facts, evidence, the order, a refused draft) are never cut. Each cut is recorded as `context_cut`. The 80% trigger planned here was never built (F106). Measured sizes: [RELIABILITY.md](RELIABILITY.md) §3.

## 2. Single Source of Truth for Shared Facts

No shared business fact is ever duplicated across agent prompts. Every agent reads the same canonical record at assembly time:

| Shared Fact | Single Source of Truth | Versioned? | How Updates Propagate |
| --- | --- | --- | --- |
| **Prices, discounts, approval tiers, rules** | `registries/owner.yaml` (rendered to `RULES.md` + SQLite `owner_state`) | Yes (`owner_version` + timestamp) | Read **live** on every Context Compile, Policy Engine check, and Outbox Relay send. Old-price quotes are flagged to owner. |
| **Product offer, capabilities, limits, evidence files** | `registries/products/<id>.yaml` (rendered to `OFFER.md`) | Yes (`product_version`) | Every outbound claim records `(product_id, product_version, evidence_path)`. |
| **Opt-out list** | SQLite `opt_outs` table (Kernel-owned, immutable to agents) | Yes (`recorded_at`, `source_event_id`) | Checked at Inbox, Policy Engine, and Outbox Relay send. `forget` never removes an opt-out tombstone. |
| **Prospect stage & decider** | SQLite `pipeline` table (single writer: `lead` via Kernel) | Yes (`stage_version`, CAS) | Read-only view for all other agents; prevents conflicting decisions or double outreach. |
| **Commitments & mid-task deltas** | SQLite `ledger` table (append-only events per thread/order) | Yes (`intent_version`, CAS) | Recited as structured JSON at the bottom of `conversation` and `pilot` contexts every step. |

## 3. Three Memory Scopes, Replacement, and Forgetting

All persistent memory lives in SQLite WAL (`memory_entries`) and is exported to `memory/week-N.json` and `memory/week-N.md` at the end of each simulated week. Every entry stores: `entry_id`, `scope`, `entity_id`, `field_key`, `value_json`, `source` (event/trace/file ID), `created_at`, `replaced_by` (nullable `entry_id`), and `forgotten_at` (nullable timestamp).

1. **Prospect & Person scope (`scope = prospect` / `person`):** What each person said, asked for, objected to, their role/authority, and whether they want to hear from us. Written only by Kernel code from Typed Reader fields (never raw untrusted text).
2. **System Work scope (`scope = work`):** Messages sent (with `product_version` & `owner_version`), open follow-ups, pending approvals, campaign forecasts vs. outcomes, pilot order states, and **commitments**.
3. **Business scope (`scope = business`):** Canonical owner rules, product entries, verified Environment Notebook facts, and gate-promoted ACE lessons.

- **Replacement (Append-Only History — Mem0 2026 / Zep pattern):** Updating a fact inserts a new row and sets `replaced_by = new_entry_id` on the prior row. Historical entries are never overwritten in place, preserving full auditability.
- **Forgetting on request (`forget(person_id)`):** Sets `forgotten_at = now` on every `prospect`/`person` entry sourced from that person, redacts their personal text on all subsequent reads (including trace views and weekly memory re-exports), keeps unsettled in-flight outbox keys frozen only until settled then scrubs personal text, and **never** clears the person's `opt_outs` entry (preventing a forget request from re-enabling spam). Lessons and eval pools contain zero personal data.

## 4. How Compaction Keeps Commitments

Chat history is treated as disposable working scratch, **never** as the store of commitments:
- Whenever the agent makes or records a commitment (a promised follow-up date, an approved price quote, a booked call slot, a customer's `"add Y / minus F"` scope delta, or an evidence link promised), the Kernel writes an explicit row to SQLite `ledger` (`kind = commitment | delta | quote | booking`).
- *As built (26 Dec):* no agent keeps a conversation. Each step is one stateless call built fresh from SQLite, so nothing is summarised and there is no rolling summary. The ledger goes into every step at priority 7, and when it must be cut, closed rows go first, so an open promise stays. The rolling summary and the turn-3 promise test planned here were never built (F106); the commitment checks of E009 and the mock week hold promises instead.
