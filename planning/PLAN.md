# Plan for the week

Started Monday 21 December 2026. Each step ends in something that runs, and a step starts only once the one above it passes. Times are UTC, with EAT
(UTC+3) in brackets.

## Deadlines

| When | What |
| --- | --- |
| Wed 23 Dec, 20:00 (23:00) | Interim: the Sim Hours world of our agent system, with at least 3 admitted scenarios. 5 submissions |
| Fri 25 Dec, 06:00 (09:00) | The graded market week opens. Register the endpoint, pass Check health and Check contract, run the practice market first |
| Sat 26 Dec, 20:00 (23:00) | The graded run is due, and so is the repository |

## How a choice is made (the user's method, 21 December)

Cheap and tight. Every choice in [DESIGN.md](DESIGN.md) goes through the same four steps, and none is skipped because the answer looks obvious.

1. **Research** (skill `research`): read the primary source that owns the fact (the Sim Hours contract page, the paper, the framework's own
   documents), and write what it says in `research/<topic>.md` with its links. The reading list is in [research/README.md](../research/README.md).
2. **Doubt** (skill `doubt-driven-development`): a reviewer with a fresh context tries to disprove the choice. Its strongest objection is
   written down beside the choice, with our answer or the change it caused.
3. **Experiment:** the cheapest run that can fail, with a failing control, in `experiments/E<number>-<name>/`. The script writes its own result.
4. **Record:** the choice moves to "Decided" in DESIGN.md, with its reason, what it trades off and the file that shows it.

## The order of work

| # | Build | Done when | By |
| --- | --- | --- | --- |
| 1 | **Research:** the operator contract, the Software engineering domain's world constraints, and the sources for C1 to C10 | Each has a note in `research/` with its links | Mon night |
| 2 | **The architecture on one page,** through doubt | DESIGN C1 to C8 decided; `planning/ARCHITECTURE.md` names every component, which matches the interim world | Tue midday |
| 3 | **The interim world and scenarios** (skills `simhours-world-author`, `simhours-scenario-author`; example `simhours-copperline-world`) | At least 15 components in 4 groups, 3 companies, 8 people, 5 who behave badly; 3 to 5 scenarios admitted | Wed 20:00 |
| 4 | **Registries and schemas:** owner, products (the harness and one more), agents | A new product is a new entry, and a test shows that no code changed | Tue night |
| 5 | **The executor:** one loop that runs any agent record, builds its context from the recipe, calls a model, checks the policy tier, writes trace and memory, and stops at the budget | One agent runs on a scripted model for $0, and a step past its tier is refused | Wed |
| 6 | **Persistence:** memory store, outbox, checkpoints, kill switch | Killed in the middle of a send, it resumes and sends once. `touch var/STOP` stops it within seconds | Thu |
| 7 | **Our market:** 30 prospects, the 5 who behave badly, the mail sandbox, the owner's script, the pilot stand-in | A whole simulated sales week runs on the mock | Thu |
| 8 | **Evals:** from traces, rules, the market and each interim scenario, each run k times | Each version gets a pass^k per case, written by script | Fri |
| 9 | **The graded market week** | Practice market first, then the graded run | Fri 06:00 to Sat 20:00 |
| 10 | **Improvement** (moved before the graded week by U15, built 25 Dec, U17): eval cases, gate, dreaming, proposer, examiner, one cycle per simulated day | A promoted version beats the old one on held-out cases, k times, and breaks no rule | Done 25 Dec: conversation v2 promoted, 70% → 96% on 88 cases, p = 0.00025 |
| 11 | **Reports by script and the submission files** | `scripts/make_records.py --check` passes; every number has a file | Sat 20:00 |

**If the operator contract is still not visible on Tuesday:** build to our own guess of it behind one adapter, and change only the adapter.

## What only the user can do

- Put keys in `.env`. Week 2's OpenRouter key was due to stop just after midnight on 22 December.
- Set the spend cap for one simulated sales week. The workspace habit is $2 an order, and this week has no orders.
- Press Start in Sim Hours, submit the interim, and mark the graded run.
- Let the graders open `delivery-challenge-iii`. The offer's evidence points into it, and it was private.

## Risks

| Risk | What we do |
| --- | --- |
| The operator contract appears late, or differs from our guess | One adapter; the mock follows the real shapes after the first practice run (`twin/`) |
| Self-improvement eats the time the basics need | Step 10 starts only when 6 to 8 pass |
| The interim world and the system drift apart | The world is drawn from ARCHITECTURE.md, and a change to one is a change to the other |
| A claim to a prospect with no file behind it | The offer is built from product entries, and the executor refuses a claim with no evidence |
| Model money | Free models first, scripted models in tests, a replay before any paid run |
