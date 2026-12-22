# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Tuesday 22 December 2026, evening EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** research continues; nothing is built or run. The architecture paper is at version 4
([research/rsi-architecture-synthesis.md](../research/rsi-architecture-synthesis.md)). On 22 December: live rollback was decided (U13:
fix forward, operator rollback command); Sim Hours listed the operator contract and its five fault kinds (D8); C12 (live service facts),
C13 (prospect and person memory) and C14 (moving work on a rollback) each had one review and a second draft, and the effect lifecycle they
all depend on became its own choice, C15. Their second reviews (C15's first) are running. The user said "no running yet": no experiment,
paid or free, runs until they say so.

| Next | Where |
| --- | --- |
| **1. The interim, due Wednesday 23 December 20:00 UTC:** one Sim Hours world of our agent system and its market (at least 4 groups, 15 components, 3 companies, 8 people, 5 who behave badly) and at least 3 admitted scenarios. Load `simhours-world-author` and `simhours-scenario-author`; draft locally, validate and admit in Sim Hours; the user submits | brief "Interim: the world of your agent system" |
| 2. The user runs Gemini on `research/gemini-review/` (attach `BUNDLE.md`, paste `PROMPT.md`), saves `ANSWER.md`; Claude reconciles it | `research/gemini-review/README.md` |
| 3. The user's four open choices from the C12 to C15 reviews: rollback as label plus pause; no shared live service state; fold and build; local mock tests | `research/doubt/reconcile-c12v2.md`, `-c13v2`, `-c14v2`, `-c15` |
| 4. Fold what stands into the paper, write `ARCHITECTURE.md` and `CONTEXT.md`, port Week 2's product store for exactly once, build tier 1 on the mock | synthesis sections 6 and 9 |

## Waiting for the user

| What | Needed for |
| --- | --- |
| Keys in `.env` (`ANTHROPIC_API_KEY`, `OPEN_ROUTER_API_KEY`). Week 2's OpenRouter key was due to stop just after midnight on 22 December | Any model call |
| The spend cap for one simulated sales week (`RUN_BUDGET_USD`). The workspace habit is $2 an order | Step 5 |
| Does Week 3 have a client case? Only the engineering brief is here | The workspace map |
| The daily improvement budget, once E002 measures cost per case | The outer loop |
| Gemini's review of the synthesis (the user runs it) | Doubt cycle 3 |
| Allow a practice market session: the operator world's tool names and schemas are readable only inside one | C12, C15 (which tools take keys, which reads exist) |
| The interim (the Sim Hours world of our agent system, 3 admitted scenarios) is due Wednesday 23 December, 20:00 UTC; the user set Sim Hours aside | The interim grade |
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
| "Owner" means the market's business owner; "operator" means our user, who holds the kill switch, the freeze and the rollback command | The C14 review found the two conflated (D9) |
| Effects are keyed by (thread, trigger, slot, generation) and attempt, not by content, and an "unknown" effect is never declared failed | C12 and C14 broke on the undefined lifecycle (C15, in review) |

## Numbers

| | Now |
| --- | --- |
| Tests | 0 |
| Experiments | 1 (E001, simulation); E009 to E011 planned |
| Model money spent this week | $0 |
| Interim submissions used | 0 of 5 |
