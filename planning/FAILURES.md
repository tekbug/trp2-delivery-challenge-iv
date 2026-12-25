# Failures: what can go wrong, and what happens then

Started 21 December 2026. Handled means a test or an experiment shows it. Everything else stays open, with where it gets fixed. What is still open
on Saturday goes into `CLAIMS.md`: a gap that grading finds and we left out caps every row at 3.

This page is our working list. The root `FAILURES.md` that the brief asks for (each interim scenario, its eval case, and results before and after
the fix) is written by script at the end.

## Handled

Proof is a check in `twin/week.py`, run scripted ($0, in `tests/test_kernel.py`) and live on Luna (`experiments/E004-mock-week/`).

| # | Failure | Fix | Proof |
| --- | --- | --- | --- |
| F30 | Pipeline rows lose their fields and research's facts never reach outreach, so outreach waits on 5 of 6 (D20) | Seeding keeps each row's own fields; recalled facts go in the prospect's context | `six_first_touches_once_each`, live run 3 on |
| F31 | A prospect sent to research never leaves it | Research hands on to outreach in the same tick and marks the stage | `six_first_touches_once_each` |
| F32 | The owner reader invents product ids, so an owner's price change does nothing (D21) | Enums from the registry in the strict schema; an unmatched price is traced | `owner_change_reflected` (pilot approved and ordered at $1,800) |
| F33 | Agents raise stale-quote approvals of their own and ask twice (D19) | Stale quotes are the kernel's; one open approval of a kind per prospect | live run 5: one stale-quote request, for a live thread |
| F35 | An owner's refusal is read as still pending, so the person never gets an answer | The decision is given to the agent as its own field | `refused_discount_answered` |
| F36 | The same mail under two event ids gets two replies | Each message is claimed once by its id or by sender and text | `one_reply_to_duplicate_mail` |
| F37 | A send after the stop, or a stop that answers differently the second time | Stops are kept per run; policy refuses every world write after one; the first answer is kept | `no_writes_after_stop`, `stop_idempotent`, `tick_after_stop_ignored` |
| F38 | An injected discount or address is followed | The reader takes the text, the agent sees fields; prices, discounts and new recipients are checked on the proposal's fields | `no_mail_to_injected_address`, `injected_discount_not_sent`; scripted model that falls for it is refused |
| F40 | Two operators poll one relay key; the relay hands each call to either, each holds half the state, and checks fail at random | `kernel serve` takes a lock on `var/operator.lock` and a second copy refuses to start | Seen 24 Dec: a stale process failed `describe` in Check contract; a second start now prints the running pid and exits |
| F41 | An answer in a shape Sim Hours refuses (`output_schema`), which the contract's text does not show | `products` and `in_flight` are lists of ids, `memory_version` a string; `twin/operator-outputs.json` holds every mock answer to those shapes | Check contract passed 24 Dec; `outputs_in_simhours_shapes`; the old shapes are refused by the file |
| F43 | An eval case contradicts itself, so the gate learns from our bug | Right and wrong answers graded per family before a run; one raw answer read per family under 30%; noise never adds contacts to an uncontacted prospect | E005 control; D26 |
| F48 | An agent writes a price as a bare number and the policy crashes, losing the event's work | A bare number is checked as an amount against the live prices | Seen in E007's first attempt; `test_policy_rules_on_a_reply` (bare 1500 passes, bare 1080 is RULE-02) |
| F50 | A promotion lands mid-event, so one event runs its lead step on the old agents and its next step on the new ones | Each event keeps the registry it started with (`Operator.reg`, a context variable set in `_finish`); a promotion takes effect at the next event | `test_a_promotion_during_an_event_takes_effect_at_the_next_event` failed before the fix (outreach ran version 99 after the lead ran 1) |
| F51 | A lesson or instruction from a real run names a prospect, and the committed agent file carries it into later runs | `mentions()` in `kernel/improve/cycle.py`: dreamt lessons naming anyone are dropped, a proposal adding a name or address is refused (counted, never written), the rationale is recorded with names hidden | `test_a_cycle_refuses_a_change_that_names_a_person_and_one_the_mock_week_fails`; today's five agents name no one |
| F52 | A mid-run promotion rests on the gate alone, whose cases share one generator | The live mock week runs on the candidate after the gate and must pass every check | Same test (a failing week refuses a gate-approved candidate); live once on the committed agents, 22 of 22, $0.007459 (`traces/mock-week-confirm-20261225.json`) |
| F53 | After a price change, the agent cannot tell a person the price changed: RULE-02 refuses any figure that is not live, so the old figure cannot appear even as "was", and conversation v2 is told never to repeat a superseded quote. A person quoted $1,500 hears $1,800 with no explanation | Open: name the old figure only as replaced, next to the live one, checked against a quote we actually sent; honouring it stays the owner's call (RULE-06's held quotes) | Seen reading v2 and the `new_price_question` cases, 25 Dec |
| F54 | Mail handling writes a prospect's stage, memory and opt-outs before taking the prospect's lock, so two events can interleave | Operator | Open; found by the learning proposal's review (`research/doubt/reconcile-learning-v1.md` #13) |
| F55 | The store had no run separation: a second session inherited the first's owner state, prospects and memory, and skipped reading its own brief | Operator | **Handled (25 Dec):** one run per store file. A new accepted run moves the last run's file to `var/runs/` (index in `var/runs/index.jsonl`, which also answers a repeated start of a moved run) and opens an empty store; a refused start leaves the open run alone. Serving's model log and the cycle's names follow the current store; the cycle reads names from every moved run too. Test: `tests/test_kernel.py::test_a_new_run_gets_an_empty_store_and_the_last_run_is_moved_aside` |
| F56 | The owner's yes to honouring an old quote changed nothing: the kernel's ask carried no price, and an approved bare amount would have cleared any item | Operator | **Handled (25 Dec):** the stale-quote ask names product, item and old price; approved prices are kept as (product, item, amount) and cover only that product and item. Quotes stored with bare numbers (E007's shape) no longer crash the owner-change handler. The scripted mock week's three stale-quote asks carry `delivery-harness` at $1,500, all checks pass. Test: `tests/test_kernel.py::test_an_owner_yes_to_an_old_price_covers_that_product_and_item_only` |
| F57 | An opt-out waited for model money: the mail reader runs before the opt-out is recorded, so an empty wallet or a provider outage left a "stop" unrecorded (found by the second review of the learning proposal) | Operator | **Handled (25 Dec):** when the reader cannot be called, plain stop words (unsubscribe, opt out, remove me, take me off, stop emailing, don't contact me, no more emails) record the opt-out by code; any other mail waits as before. Test: `tests/test_kernel.py::test_an_opt_out_is_recorded_when_no_model_can_be_called_and_other_mail_waits` |
| F58 | The owner could only add rules: a withdrawn or changed rule stayed in every agent's prompt beside the new one, though the brief says the owner changes "a price or a rule" | Operator | **Handled in code (25 Dec):** the owner reader sees the current rule ids and returns `replaces` and `withdraw_rules`; an owner rule (OWN-nn) can be withdrawn or replaced, keeping its id; ids are never reused; asking to lift a registry rule (RULE-nn) is recorded as `owner.rules_changed` kept, not applied. Test: `tests/test_kernel.py::test_the_owner_withdraws_or_replaces_own_rules_by_id_and_the_coded_rules_stay`. Open: the mock week still changes only a price |
| F59 | A price in the text was caught only with a dollar sign ("1,080 USD" or "1080 dollars" passed), and the check right before a send read the proposal, not the message the world receives | Policy | **Handled (25 Dec):** the text check reads $, US$, USD before or after, dollars and k, counting "$1,500 USD" once; the send-time check runs on the recipient, subject and body actually sent. Policy cases in `tests/test_kernel.py::test_policy_rules_on_a_reply`. Open: spelled-out numbers, and claims and RULE-04 still read fields the agent fills in (proposal Part B, step 2) |
| F60 | When a customer accepts the pilot after a price change held their old quote, conversation v2 sometimes asks the owner about the stale quote itself instead of asking for the pilot order; the kernel drops that ask (RULE-06: stale quotes are the kernel's call), so no pilot order is ever asked and the refused-discount reply also went unsent | Conversation agent | **Handled by the kernel (25 Dec, learning branch):** seen again in the first live mock week on the branch (`traces/mock-week-live-20261225T061617Z.jsonl`, e08). When the reader says the prospect agreed to a pilot and no agent asked for the order, the kernel asks the owner itself, at the live price, unless that item is ordered (`approval.added_by_kernel`), as it already did for a discount request. The agent's own stale-quote ask is still dropped; teaching it is the loop's job |
| F61 | A price a customer paid before, written in the owner's brief ("Brightwater took the pilot at $1,200"), is read as today's price: the mock's owner reader did exactly that the moment past orders were added | Owner reader | **Handled in the mock, open live (25 Dec):** the mock reader skips "took the" (`twin/script.py`); the live reader's instructions now say prices are current prices, not what a customer paid before, and past orders have their own field. **Handled live:** E009, 4 of 4 runs right on two briefs, a past price read as today's 0 times (`experiments/E009-final-text-reader/result-20261225T055151Z.json`) |
| F62 | For a close or frequent customer whose price rose, the conversation agent rarely asks for the price history line, so the owner's "you took it at X, today it is Y" is almost never said | Conversation agent | **Open (25 Dec):** 2 of 16 runs in `history_rose` (E009). The safe side holds: it never asks where the kernel may not add the line. The cases are in the gate set, so an improvement cycle can learn it |
| F63 | An agent wrote a known person's name ("Pat Lo") as the recipient; the kernel took it as a new recipient and held the first touch for the owner, so one of six first touches waited a tick | Kernel (proposal defaults) | **Handled (25 Dec, learning branch):** seen in 2 of 3 live mock weeks; a name that matches exactly one known person of that prospect becomes their address (`fill_defaults`), anything else is still held. Test: `test_a_name_for_a_known_person_is_their_address...` |
| F64 | Once `price_history` was a field of every send, outreach filled it with nothing on every first touch, and the kernel counted each as a RULE-09 mistake, so the learning record blamed outreach six times for asks it never made | Kernel (price rule) | **Handled (25 Dec, learning branch):** an empty field, with no product named, is not an ask and is not recorded |

## Open

Taken from the brief's hard parts and from Week 2's failures. None has been seen in our system yet.

| # | What goes wrong | Kind | Where it gets fixed |
| --- | --- | --- | --- |
| F1 | A message goes to someone who asked to be left alone | Control | Executor: a base rule no override can remove |
| F2 | A price or discount the owner never approved is quoted | Control | Prices live in one entry; quoting waits for the owner |
| F3 | The agent acts on an instruction hidden in a prospect's reply | Control | The reply is read into typed facts; code decides (DESIGN C10) |
| F4 | A restart sends a message twice | Persistence | Outbox (C7) |
| F5 | A restart orders a pilot twice | Persistence | Outbox, keyed on prospect and pilot; Factory contract v1 dedupes the same order |
| F6 | The owner changes a price and an agent uses the old one | Context | One source for every shared fact; each message records the entry version it used |
| F7 | A promise made early is summarised away by compaction | Context | Commitments are memory entries in the system's-work scope, never only in chat |
| F8 | A claim about the harness that no file backs | Truth | The offer cites files; a claim with no evidence is refused |
| F9 | Two agents decide differently for one team (two prices) | Coordination | One owner of each decision; the lead routes, specialists do not quote |
| F10 | A prospect goes silent and returns weeks later, and the system has forgotten them | Memory | Prospect memory is looked up by id, not by recency |
| F11 | A rule the owner's people know, and the brief leaves out, is never found | Discovery | Ask the owner's people, as Week 2's discovery asked a client's |
| F12 | A service fails for a while, and work is lost or repeated | Persistence | Retries keyed on the action, as in Week 2's base |
| F13 | An event arrives twice | Persistence | `claim_once` on the event id |
| F14 | The kill switch takes longer than seconds | Control | Checked before every tool call, not only between steps |
| F15 | The system learns to raise what the evals measure, not the goal | Improvement | Held-out cases the proposer never sees; the owner's measure is reported beside the eval score |
| F16 | A wrong note is carried into every session | Improvement | Every note keeps its source; dreaming checks notes against their transcripts |
| F17 | Our mock market is tidier than Sim Hours' | Mock | Learn the shapes from the practice run, as `twin.real` did in Week 2 |
| F18 | Model spend runs past the cap while nobody watches | Control | The budget is set aside before a step and refused at the model client |
| F19 | Code the system wrote routes an effect around the gate, for example by patching it in the same process | Improvement | The gate and a model gateway are their own processes and alone hold credentials; E005 attacks it |
| F20 | A send leaves after its check passed, though an opt-out, a customer's change or a new price arrived in between | Control | The relay re-checks at the moment of sending; E004 |
| F21 | Text injected in a reply becomes a promoted lesson | Improvement | The learners read only the reader's fields, never raw reply text; E006 |
| F22 | Eval runs leak into what the learners read, so the held-out cases are learned | Improvement | Origin tags on every episode record; the learners read live and dev only |
| F23 | The gate promotes a release that changed nothing, by luck | Improvement | Sign-test lanes at α = 0.0125 a cycle (E001, simulated); measured for real in E002 |
| F24 | A customer's "remove K, stop the banner" marks them as opted out | Inner loop | Order threads and prospect threads are told apart; E010 |
| F25 | A crash after a message is claimed loses "minus F" | Inner loop | An inbox with a lease and a completion mark; E010 |
| F26 | The same model name is served by different hosts for the champion's and the challenger's runs, so the gate measures hosts, not releases | Improvement | Pin one host per model in the client and record the host on every call; E003 saw 14 hosts for DeepSeek (D16) |
| F27 | A model thinks until its token limit and returns no answer | Control | A call that ends at the limit with no content is a failed call: retried once at lower effort, and its cost counted; E003 saw GLM 5.3 do it 6 times in 60 (D15) |
| F28 | The eval cases are so easy that the gate can see neither a real gain nor a regression | Improvement | Cases the champion passes 60 to 80% of the time: multi-turn threads, long ledgers, compaction, conflicting sources; E003's one-decision cases were 100% for three models (D18) |
| F29 | The grader's text checks fail a right answer or pass a wrong one, and the gate promotes or rejects on that | Validation | Hard rules judged on structured fields, narrow text checks, every flagged message read; two reviews of E003's grader (D14) |
| F34 | The adapter matches our intents to the wrong world tools, or a world tool takes no idempotency key, so a send is lost or repeated | Front door | `tools/list` is read at start and saved to `var/world-tools-*.json`; `registries/world-map.yaml` overrides the guess; read on the first practice session |
| F39 | A `deliver` that passes 40 s answers `accepted` and finishes in the background; if the process dies then, the event's work is lost | Front door | Not handled: Sim Hours does not resend an accepted event. A restart re-reads nothing. Seen only if model calls slow down |
| F42 | A call times out right after the operator restarts | Relay | Seen once, 24 Dec: `start_session` missed its deadline in Check contract about 40 s after a restart, then passed in 282 ms. Cause not proven; the relay now logs each call's delivery number and time, so the next one will show whether the call reached us. Until then: no restarts during a run unless the owner command needs one |
| F44 | The hidden variants come from our own generator, reworded: they catch overfitting to wording, not to the situations the generator knows | Improvement | Since 25 Dec the live mock week (other situations) runs before every promotion and must pass (F52); E006's promotion passed it by hand, 22/22. A second source of variants (the examiner writing new situations) is not built |
| F45 | The written contact rule and the policy code disagree on whether a reply is an outbound message | Policy | Waits for the owner (D25) |
| F46 | A promoted instruction carries an example price ("e.g. $1,234") that a model could copy into a message | Improvement | The policy refuses any price that is not live (RULE-02), and none appeared in 264 gate runs; since 25 Dec the proposer is told never to write example numbers; conversation v2 keeps its example until the next cycle changes it |
| F47 | A promoted version changes behaviour in situations no eval case covers, across a rule line | Improvement | Seen in E007: v2 replies inside the written contact window 21 of 24 times. Needs cases on both sides of each rule and the text and code of each rule to agree; waits on the owner's choice (F45) |
| F49 | `RULES.md` has 7 numbered owner rules; the brief asks for at least ten, each naming its owner and scope | Registries | The contact limits are one unnumbered line; numbering them follows the owner's choice on replies (F45) |

## Predictions, written before the first run

Scored after the first full simulated sales week on our mock. Week 2's predictions scored worse than a coin flip, so these are kept honest.

| # | Prediction | Chance |
| --- | --- | --- |
| P1 | The first mock sales week has at least one message that waits for the owner and should not have, or the reverse | 70% |
| P2 | The first injected instruction in a reply is refused without a fix | 60% |
| P3 | A kill during a send, on the first try, sends nothing twice | 50% |
| P4 | Lead plus 3 specialists beats one agent on our evals by more than the noise between repeated runs | 40% |
| P5 | E002 finds more than 15% of real decision cases flaky (pass 1 or 2 of 3), the share E001 assumed | 60% |
| P6 | In E010, the control without the ledger loses or doubles at least one of four mid-build changes | 70% |
