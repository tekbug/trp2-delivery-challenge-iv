# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Tuesday 22 December 2026, evening EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** the research on self-improvement and architecture is done and written up. Nine primary-source notes, two doubt cycles
(126 findings), and E001 (gate statistics, no model money) produced architecture v3, in
[research/rsi-architecture-synthesis.md](../research/rsi-architecture-synthesis.md). Nothing is built; no model money is spent. The
user set Sim Hours aside on 21 December: architecture first, then mocks and experiments, then Sim Hours.

| Next | Where |
| --- | --- |
| **1. The user reads the synthesis** and answers U7 (Week 2's live repair for pilots) and the nightly improvement budget | `research/rsi-architecture-synthesis.md` section 11 |
| 2. Gemini reviews the synthesis against `research/doubt/contract.md` (the user's U6), and its findings are reconciled like the others | `research/doubt/` |
| 3. Write `ARCHITECTURE.md` from v3, and move C1 to C10 in DESIGN.md to decided where v3 settles them | `planning/` |
| 4. E002: A/A run of 10 decision cases × K 3 on the mock with a paid model (under $1), after checking the OpenRouter key | `experiments/` |
| 5. Build tier 1 (the wall, the ledger, memory, the operator mock), then E003 and E004 | synthesis section 9 |

## Waiting for the user

| What | Needed for |
| --- | --- |
| Keys in `.env` (`ANTHROPIC_API_KEY`, `OPEN_ROUTER_API_KEY`). Week 2's OpenRouter key was due to stop just after midnight on 22 December | Any model call |
| The spend cap for one simulated sales week (`RUN_BUDGET_USD`). The workspace habit is $2 an order | Step 5 |
| Does Week 3 have a client case? Only the engineering brief is here | The workspace map |
| U7: does Week 2's live self-repair stay on for pilots the operator places? Adaption Labs, read on request, adapts only per-user memory live | The pilot path |
| The nightly improvement budget, once E002 measures cost per case | The outer loop |
| Gemini's review of the synthesis (the user runs it) | Doubt cycle 3 |
| Let the graders open `delivery-challenge-iii`: the offer's evidence points into it | The final |

## Decided by Claude, not yet confirmed by the user

| Choice | Why |
| --- | --- |
| The brief moved from the workspace root into `docs/`, with a text copy beside it | Briefs live in the repo's `docs/`, out of git |
| `delivery-challenge-iii` stays at its submitted commit `cb7b5f8` | It is the evidence the offer cites. A later commit there would change what a claim points at |
| The self-improvement that the user asked for comes after the basics | The graded rows reward safety, truth and exactly once first ([UNDERSTANDING.md](UNDERSTANDING.md)) |
| The gate and a model gateway run as their own processes and alone hold every credential | A gate inside self-changing code can be patched at import (D3) |
| Owner data (prices, rules, opt-outs) is read live at every check; a customer order finishes on the release it started on | Reviewers found every reading of "session" either let live mutation back in or applied an owner's price change late |
| Promotion uses a sign-test general lane and a hidden-variant fix lane, at α = 0.0125 a cycle | E001 (D5) |
| The brief's business approvals (prices, tiers, new templates) still go to the owner despite U3 | U3 is about engineering changes; the brief requires these |

## Numbers

| | Now |
| --- | --- |
| Tests | 0 |
| Experiments | 1 (E001, simulation) |
| Model money spent this week | $0 |
| Interim submissions used | 0 of 5 |
