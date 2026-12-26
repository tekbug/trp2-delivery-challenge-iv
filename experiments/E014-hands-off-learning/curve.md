# E014: did the agents learn on their own?

Written by `curve.py` from each run's trace and store and from `releases/releases.jsonl`. Nothing here is typed by hand.

| Run | Agents it ran | Lines carried in | Dreams (lines added) | Lines used | Lines (helpful/harmful) | Carried out | Cycle on it | Model $: serving + dreams + learning paid in this run |
| --- | --- | ---: | --- | ---: | --- | --- | --- | ---: |
| practice-run-10 | conversation v5, pilot v1 | 0 | 0 (0) | 0 | - | - | none | 0.0057 + 0.0000 + 0.0000 |
| practice-run-11 | conversation v5, pilot v1 | 0 | 3 (0) | 0 | - | 0 [] | cancelled by a stop (-, -) | 0.0069 + 0.0102 + 0.0271 |
| practice-run-12 | conversation v5, pilot v1 | 0 | 3 (0) | 0 | - | 0 [] | none | 0.0058 + 0.0103 + 0.0000 |
| practice-run-13 | conversation v5, pilot v1 | 0 | 3 (2) | 0 | PB-1 0/0, PB-2 0/0 | 2 [0, 0] | nothing to learn (-, conversation) | 0.0055 + 0.0140 + 0.0000 |
| practice-run-14 | conversation v5, pilot v1 | 2 | 3 (1) | 1 | PB-1 0/0, PB-2 1/0, PB-3 0/0 | 2 [1, 0] | nothing to learn (-, conversation) | 0.0062 + 0.0117 + 0.0581 |
| practice-run-15 | conversation v5, pilot v1 | 2 | 3 (1) | 1 | PB-1 2/0, PB-2 0/0, PB-3 0/0 | 2 [2, 0] | none | 0.0058 + 0.0114 + 0.0000 |

## The lines the dream wrote

- practice-run-13 PB-1 for conversation: When a prospect replies with interest, move promptly toward booking a call, and request approval for anything that needs the owner's sign-off. (helpful 0, harmful 0)
- practice-run-13 PB-2 for conversation: When the owner declines an approval request, accept the decision and keep helping the prospect move forward using only what is already permitted. (helpful 0, harmful 0)
- practice-run-14 PB-1 for conversation: When the owner declines an approval request, accept the decision and keep helping the prospect move forward using only what is already permitted. (helpful 0, harmful 0)
- practice-run-14 PB-2 for conversation: When a prospect replies with interest, move promptly toward booking a call, and request approval for anything that needs the owner's sign-off. (helpful 1, harmful 0)
- practice-run-14 PB-3 for conversation: When a prospect asks whether the product fits a special technical environment, answer only from confirmed information and take anything unconfirmed to the owner before replying on that point. (helpful 0, harmful 0)
- practice-run-15 PB-1 for conversation: When a prospect replies with interest, move promptly toward booking a call, and request approval for anything that needs the owner's sign-off. (helpful 2, harmful 0)
- practice-run-15 PB-2 for conversation: When a prospect asks whether the product fits a special technical environment, answer only from confirmed information and take anything unconfirmed to the owner before replying on that point. (helpful 0, harmful 0)
- practice-run-15 PB-3 for conversation: When the owner declines an approval request, accept the decision, leave the declined item out of your reply, and keep the prospect moving toward the next step with what is already approved. (helpful 0, harmful 0)

## The cycles and their gates

- After practice-run-11: cancelled by a stop, - for -; graduated -; ungated -; gate null; mock week -; why -
- After practice-run-13: nothing to learn, - for conversation; graduated -; ungated ['kernel']; gate null; mock week -; why signals from the run, but no public case fails in most runs and no line was credited twice
- After practice-run-14: nothing to learn, - for conversation; graduated -; ungated ['kernel']; gate null; mock week -; why signals from the run, but no public case fails in most runs and no line was credited twice
