# Design: the choices, and why

Started 21 December 2026. **Nothing is decided yet.** Each open choice below is settled the same way ([PLAN.md](PLAN.md), "How a choice is made"):
primary sources first (`research/`), then a fresh reviewer who tries to disprove the choice (`doubt-driven-development`), then the cheapest
experiment that could fail. A settled choice moves to "Decided", with its reason, what it trades off and the file that shows it. The rubric asks
for exactly that: "each choice between one agent and several has a reason and a measured effect".

## Open choices

| # | Choice | Options | Leaning, and what would change it |
| --- | --- | --- | --- |
| C1 | **Framework** | Our own small executor in Python (Week 2's stack) / LangGraph (checkpointer and store built in) / Claude Agent SDK | Our own: one loop, agents as records, SQLite like Week 2. A framework wins only if it removes code we would have to write and test (checkpoints, resumable runs) |
| C2 | **Where the registries live** | Files in the repo are the truth and a database is built from them / the database is the truth and files are exported | Files: reviewable diffs, and the brief's "a new product is a new entry". The database keeps versions and rollback for the agents that propose changes |
| C3 | **How Week 2's router comes in** | Port its policy (backup chain, rest memory, ceiling, judge never builds) into the executor's model client / run each agent step through Pi with `router/auto` / run the router as a small service | Port the policy. Pi is a coding agent, and most of our steps are short typed calls. Test: the router's own failure cases (busy, missing, out of money) replayed against the port |
| C4 | **How many agents** | Lead plus 3 specialists (research, outreach, conversation, pilot delivery) / fewer, larger agents | At least lead plus 3, as asked. Each split is measured against one agent on the same eval cases. Sources: Anthropic multi-agent 2025 and Yan 2025 disagree, which is why it is measured |
| C5 | **Memory store** | SQLite tables with scope, source, time, `replaced_by` and `forgotten_at`, exported to `memory/` at the end of each simulated week / files only / a vector store | SQLite plus export. Prospect memory is looked up by id, not by similarity |
| C6 | **Policy tiers** | In the executor, before every tool call / inside each agent's instructions | In the executor. Written rules are followed 38% to 53% of the time (AdhereBench 2026). An opt-out is a rule of the base, and no override can remove it |
| C7 | **Exactly once** | An outbox: store the intended message or order first, send second, mark sent; on restart, finish what is stored / retry and hope the service deduplicates | The outbox, keyed on prospect, thread and step. The same as Week 2's store first, answer second |
| C8 | **The pilot hand-off in our own sales week** | The real harness front door, with building switched off / a stand-in that speaks Factory contract v1 / a full paid build | The stand-in, built from Week 2's `twin/` and contract check. One real `submit_order` to the harness, to show the channel works |
| C9 | **How the system improves itself** | Research agent proposes a new version of an agent record; gate runs held-out evals k times and promotes only on a win with no broken rule; owner approves rules, prices and tiers / no self-improvement, owner edits only | Gated proposals, after the basics pass. Guard against learning the evals (ACE's context collapse, a gate that is too easy). The model that judges is never the one being improved (Week 2 router R8) |
| C10 | **Prompt injection in replies** | A reader that turns a reply into typed facts, framed as untrusted, and code that decides / let the conversation agent read raw replies | The reader. Week 2's `base/reader.py` already does this for customer text |
| C11 | **Live rollback** | *Decided 22 Dec (U13):* no automatic rollback; fix forward through the gate, plus an owner rollback command | Paired replay and a re-gate on live evidence both failed review (`research/doubt/reconcile-c11.md`, `reconcile-c11v2.md`) |
| C12 | **The refusal board (rung 2)** | Typed business refusals from our services, categorical values, shown as advice with expiry / leave rung 2 out this week | The board, if a review and E010 find no leak |
| C13 | **Person-memory fields** | The closed field list, the sender check, whether to filter by outcome | Closed list without outcome filtering; E011 tests poisoning |
| C14 | **Moving orders on the owner's rollback** | How change orders in flight, outboxed drafts, later approvals and re-worded retries carry to the release before | One change order in flight per order, re-checked drafts; tested in E003 |

## The user's decisions (21 and 22 December 2026)

These shape C9. They are the user's word, not yet tested; each still gets its experiment.

| # | Decision | In the user's words, or the option chosen |
| --- | --- | --- |
| U1 | *Replaced by U8 on 22 Dec.* The system's own changes take effect only at a boundary; its work adapts to the customer within a task | "A is a preferred choice, but the capability should be there too … if customer X asks our tool to ran them an Ad and in the middle of the build they so add Y, add Z, minus F, minus K … i want our agent to be capable of understanding those flows while it is also learning" |
| U2 | Self-improvement may change instructions and context, skills, model routing, and executor and tool code | All four options chosen (21 Dec) |
| U3 | No person approves a self-improvement change, code included; the gate stays restrictive and must not be gameable | "i don't want manual approval to be there as i want the system to work by itself without human intervention, so i think the gate should remain restrictive. and i don't want the system to game the gates, or any of the boundaries that we have" (22 Dec). The brief's own business approvals (prices, tiers, new message templates) still go to the owner |
| U4 | During the graded market week, a release that passes the gate may promote at any turn boundary, at most 2 a day; after any rollback, only fix-lane releases until the restored release has 29 clean cases | First "Overnight only" (22 Dec). Asked again after `research/live-continuous-delivery.md` found the clock rule only stood in for pinning: "Any turn, max 2 a day" (22 Dec) |
| U5 | A lesson carries to another owner or product only if it names no customer and a held-out check shows it helps elsewhere | "General lessons only" (21 Dec) |
| U6 | A second model family reviews the documents later | "gemini will review the documents later on" (22 Dec) |
| U7 | Week 2's live self-repair is off for pilots the operator places | "Turn it off for pilots" (22 Dec), after reading `research/adaptive-ai-adaption-labs.md`. The switch is only a default in `PipelineConfig` (`delivery-challenge-iii/harness/pipeline.py:119`, `repairs_while_live`), with no setting outside the code; so a launcher in this repo starts the harness with it off, and the Week 2 repo stays at its submitted commit |
| U8 | More of the system adapts live, on a ladder: the work (0), customer memory (1), environment facts that check themselves (2), runtime settings within owner limits (3), choice among variants that already passed the gate (4), and new behaviour through the gate within hours instead of overnight (5). No release changes inside a running order, and nothing changes inside a running turn | "i don't like the no live mutation and no live adaptation. yes, i have said that, but after the brief run on adaptive labs usages and use cases, i would want you to adjust it better" and, shown the ladder, "Yes, ladder fits" (22 Dec). Each rung is kept or cut by the research notes on live learning, then a doubt pass |
| U9 | When a release is rolled back, its pinned orders move to the release before at their next turn; ledger and memory stay as they are. This is the one exception to "no release changes inside a running order". Since U13, only the owner's rollback command rolls a release back | "Move to last good" (22 Dec), after doubt cycle 1 on the ladder (`research/doubt/reconcile-v4.md` findings 1 and 15) |
| U10 | Rung 4 is logging only this week: one champion, every choice logged with its probability | "Logging only" (22 Dec): telling a 10% reply rate from 15% takes about 1,152 conversations, about 38 days at 30 a day (`research/live-online-learning.md` section 3.4) |
| U11 | Nothing in a turn's release changes during the turn; the owner's data (prices, rules, opt-outs) is read at every check, so the owner's changes apply at once | "Release fixed, your data live" (22 Dec), after doubt cycle 3 found the turn limit had been reworded (`research/doubt/reconcile-v42.md` finding 20) |
| U12 | What three doubt cycles settled goes into the paper as v4; each open part (live rollback, the refusal board, person-memory details, condemned moves) is reviewed on its own | "Fold what held, split the rest" (22 Dec), after cycles of 31, 35 and 37 findings |
| U13 | No automatic live rollback: live faults become fix-lane cases the next release must fix, and the owner has a rollback command, an owner control like the kill switch | "Fix forward + owner command" (22 Dec), after paired replay and a re-gate on live evidence failed review (C11) |

## Decided

None yet.
