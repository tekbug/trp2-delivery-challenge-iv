# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Monday 21 December 2026, about 22:30 EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** Week 3 is open. The brief is read, the repo is set up, and Week 2 is packaged as the skill `verified-delivery-harness`.
Nothing is built and no model money is spent.

| Next | Where |
| --- | --- |
| **1. Research:** the operator contract (not listed yet), the world constraints for the interim, then the sources for C1 to C10 | `research/`, skill `research` |
| 2. Put C1 to C8 through doubt, then write `ARCHITECTURE.md` | [DESIGN.md](DESIGN.md), skill `doubt-driven-development` |
| 3. Draft the interim world from the architecture | Skills `simhours-world-author`, `simhours-scenario-author` |
| 4. E001: the riskiest boundary, once the contract is known | `experiments/` |

## Waiting for the user

| What | Needed for |
| --- | --- |
| Keys in `.env` (`ANTHROPIC_API_KEY`, `OPEN_ROUTER_API_KEY`). Week 2's OpenRouter key was due to stop just after midnight on 22 December | Any model call |
| The spend cap for one simulated sales week (`RUN_BUDGET_USD`). The workspace habit is $2 an order | Step 5 |
| Does Week 3 have a client case? Only the engineering brief is here | The workspace map |
| Let the graders open `delivery-challenge-iii`: the offer's evidence points into it | The final |

## Decided by Claude, not yet confirmed by the user

| Choice | Why |
| --- | --- |
| The brief moved from the workspace root into `docs/`, with a text copy beside it | Briefs live in the repo's `docs/`, out of git |
| `delivery-challenge-iii` stays at its submitted commit `cb7b5f8` | It is the evidence the offer cites. A later commit there would change what a claim points at |
| The self-improvement that the user asked for comes after the basics | The graded rows reward safety, truth and exactly once first ([UNDERSTANDING.md](UNDERSTANDING.md)) |

## Numbers

| | Now |
| --- | --- |
| Tests | 0 |
| Experiments | 0 |
| Model money spent this week | $0 |
| Interim submissions used | 0 of 5 |
