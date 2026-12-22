# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Tuesday 22 December 2026, evening EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** research continues; nothing is built or run. The architecture paper is at version 4
([research/rsi-architecture-synthesis.md](../research/rsi-architecture-synthesis.md)): twelve primary-source notes, five doubt cycles
(229 findings) and E001. On 22 December the user asked for more live adaptation (U8). Three notes and three doubt cycles settled
stamping work with its release, data releases within turns, person memory and Week 2's rest rule (section 6.10). Live rollback is
decided (U13: fix forward, owner rollback command). The refusal board, person-memory details and condemned moves are open (C12 to C14),
each to be reviewed on its own (U12). The user said
"no running yet": no experiment, paid or free, runs until they say so.

| Next | Where |
| --- | --- |
| **1. Review C12, the refusal board, on its own** (a fresh reviewer, the contract, and a one-page artifact) | `research/doubt/`, `planning/DESIGN.md` C12 |
| 2. Then C13 (person memory) and C14 (moving orders on the owner's rollback), one review each | `planning/DESIGN.md` |
| 3. Gemini reviews the paper against `research/doubt/contract.md` (the user runs it, U6) | `research/doubt/` |
| 4. When the user allows running: E002 (under $1, after checking the OpenRouter key) | `experiments/` |
| 5. Write `ARCHITECTURE.md` from v4, then build tier 1 | synthesis sections 6 and 9 |

## Waiting for the user

| What | Needed for |
| --- | --- |
| Keys in `.env` (`ANTHROPIC_API_KEY`, `OPEN_ROUTER_API_KEY`). Week 2's OpenRouter key was due to stop just after midnight on 22 December | Any model call |
| The spend cap for one simulated sales week (`RUN_BUDGET_USD`). The workspace habit is $2 an order | Step 5 |
| Does Week 3 have a client case? Only the engineering brief is here | The workspace map |
| The daily improvement budget, once E002 measures cost per case | The outer loop |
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
| Work is stamped with the release it started on; a passing data release serves new work within turns | The overnight rule was standing in for pinning (D6, U4, U8) |
| No automatic live rollback; fix forward and an owner rollback command (U13) | Counting rules, paired replay and a re-gate all failed review (D7) |

## Numbers

| | Now |
| --- | --- |
| Tests | 0 |
| Experiments | 1 (E001, simulation); E009 to E011 planned |
| Model money spent this week | $0 |
| Interim submissions used | 0 of 5 |
