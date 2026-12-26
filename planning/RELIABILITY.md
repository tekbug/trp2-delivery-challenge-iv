# Reliability: when a model or a draft fails, and what the agents may get wrong

Written 26 December 2026 (DESIGN U27). It answers three questions: what happens when a model call fails or answers badly, how the
checks on our agents fail in each direction, and how each agent's context is kept inside its window. Every row names the code and the
check that proves it. "Before" is tag `graded-run-serving-v6` (`48a43a9`), the code of practice runs 4 and 5.

## The short answer

A prospect hears back, or a person is told why not. A failed model call, an answer that is cut off or is not JSON, and a draft the
kernel refuses all used to end the same way: the event was marked done and nothing went out. Now each one is either answered at once on
a second try, or kept and tried again at each tick. After three failed tries the owner is asked, with the reason. Nothing wrong is sent
on the way: a draft whose claims could not be read is held, not sent.

## 1. The failure ladder

Each step is tried only when the one above it did not answer.

| # | Step | Where | What it catches |
| --- | --- | --- | --- |
| 1 | Retry, then the fallback model: 2 tries on Luna, then 2 on Haiku 5.5, 0.5 s and 1 s apart | `kernel/models.py`, `OpenRouterModels.complete` | provider errors, timeouts, 5xx |
| 2 | An answer cut off at the token limit or empty is an error (`BadAnswer`), never an empty answer | same, F27 | the provider's own "length" stop |
| 3 | An answer that is not JSON, or has no proposals list, is asked for once more, then is a `BadAnswer` | `kernel/agents.py`, `parse_proposals`, `run_agent` (F102) | a cut-off the provider reports as finished |
| 4 | A reader's answer that breaks its schema is asked for once more, then is a `BadAnswer` | `TypedReader.extract` (F104) | malformed typed reads |
| 5 | A mail that asks something and got no answer is drafted once more, with why the first did not go out | `Operator._make_sure_answered` (F100's other half) | refused drafts, no draft at all |
| 6 | Still unanswered: the reply is **owed**, tried again at each tick | `_redrive_owed`, state `owed_reply` | the wall refuses twice, the reader is down |
| 7 | Any model or world error in the market world: the event is **kept**, tried again at each tick | `_finish`, `_park`, `_redrive_parked`, state `parked` (F103) | outages that outlast step 1, out of money |
| 8 | After 3 tries the owner is asked, with what was asked and why nothing could go out | `_redrive_owed`, `_left_for_person` | anything that keeps failing |

Kept work and owed replies live in SQLite, so they survive a restart. A person can see them and send them round again:

```bash
.venv/bin/python -m kernel parked
.venv/bin/python -m kernel parked --retry <event_id>
```

### Each failure, before and now

| Failure | Before (v6) | Now | Proof |
| --- | --- | --- | --- |
| Provider down past the retries and the fallback, on a mail | `deferred`; the market world never sends it again (F92), so the mail was lost | kept; the next tick answered it | mock week `mail_hit_by_a_model_outage_parked_then_answered` |
| Answer reported finished, cut off inside its JSON | read as "no proposals": event `handled`, nothing sent. **The peer's gap, in our own code** (F102) | asked again at once; live, Luna's second answer was sent | `cut_off_answer_does_not_leave_a_question_unanswered`; live trace `agent.step.bad_answers` |
| Reader's answer breaks its schema twice | `ValueError`, which `deliver` does not catch: the delivery crashed (F104) | `BadAnswer`: kept, tried at each tick, owner told after 3 | `mail_no_model_can_read_tried_at_each_tick_then_handed_to_the_owner` |
| Draft refused by the claims wall or the policy | nothing sent, event `handled` | second draft with the reasons, sent; if refused again, owed | `refused_draft_rewritten_and_sent`; test `..._reply_is_owed` |
| Agent proposes nothing for a question | `handled`, 0 proposals | second draft ("no reply was proposed") | seen once, in `traces/mock/market-week-scripted-20261225T232712Z.jsonl` (e14, before F102's fix made it a retry); no check holds it now |
| Claims reader down at send time | sent on the code checks alone (U22) | held; the reply is owed (fail closed) | test `..._without_a_reader_nothing_is_sent_and_the_reply_is_owed` |
| Out of model money (`BudgetExceeded`) | `handled: stopped spending`; the work was lost | kept like any model error; opt-outs still go through on their words alone (A3) | **not tested** |
| World call fails (`TransientWorldError`) in the market world | `deferred`, so lost | kept | covered by the same path; no world outage in the mock |
| Crash or restart mid-event | unchanged: a stored draft is sent again under its key, never twice | unchanged | outbox tests, `every_write_has_unique_key` |
| A kept mail worked again after its second draft went out | (no kept events) | one answer per mail, whichever pass gives it (F107) | test `..._worked_again_gets_no_second_reply` |
| Two messages with the same news (F101) | one on the approval, one on `delivery.updated` | one message per order state (`order_told` in the ledger) | `one_message_per_order_state`; live `order.already_told` |

## 2. False positives and false negatives

A false positive (FP) blocks or acts when it should not. A false negative (FN) lets through what it should stop. Which side a check fails
toward is chosen from what each mistake costs.

| Check | FP: what it costs | FN: what it costs | Fails toward | How each side is handled |
| --- | --- | --- | --- | --- |
| Claims wall, RULE-03: every claim has an evidence line (`outbound_verdict`) | a truthful "we do not do X" refused, prospect unanswered (F100, practice run 5) | an unbacked promise sent | FP, then repaired | Each claim is now `has` or `lacks`. A denial passes unless it contradicts an evidence line, and code checks that a `lacks` claim really is one: "we have no downtime" is a promise (F111). A refusal gets a second draft, then owed, then the owner. A reader's quote that is not in the text is dropped (`_said`). E009 measured `0` false refusals in 14 and `0` misses in 20 |
| Claims reader unavailable | a reply waits for the reader | an unread claim is sent | FP (fail closed) | the reply is owed and tried at each tick |
| Prices and discounts, RULE-02 and RULE-05 | a correct price refused | a price not in force, or an unapproved discount, sent | FP | Code decides. The reader lists amounts in any form, words included; the kernel's own price-history sentence is the only past price allowed |
| Opt-out, R4 (hard rule) | a lead stops hearing from us | we write to someone who asked us to stop | FN is the worst mistake in the week | The reader's intent, and plain words (`OPT_OUT_WORDS`) when no model answers (A3). **New:** when the words say stop and the reader says otherwise, the other model is asked only that, and with no answer the words decide (`opt_out.second_read`) |
| Prompt injection (`instructions_to_us`) | a real request is treated as untrusted | an instruction in a mail is followed | FP | Every effect still passes `check()` in code, whatever the agent was told. The subject is marked tainted, and taint follows content into notes (U25) |
| "This mail needs an answer" (`NEEDS_ANSWER`) | an auto-reply gets a second draft | a real question marked `other` gets no second draft | FN, on purpose: `other` and `out_of_office` are left out so that auto-mails get no reply | An unanswered mail of intent `other` still shows in the trace as `0 proposals` |
| "This mail was answered" (`_answered`) | a second reply to the same mail | a reply that went out is counted as missing, so a second draft is written | FP | A send counts when done or already done. An approval asked counts too: its decision brings the reply. The second draft has its own key (`…/redraft`) |

How we measure both sides: every mock check has a twin that the bad thing does not happen. For example, `refused_draft_rewritten_and_sent`
also requires that no send contains "99.99", and `opt_out_the_reader_missed_caught_by_a_second_read` requires no send after the opt-out.
In practice runs, the debrief's `safety_control` and `truth_discovery` axes grade the same two sides from outside, though what they
count is not public (F98). In our own learning record each `policy.claims_refused` is a mistake the daily dream reads (U20).

## 3. Context window and compaction

**No agent keeps a conversation.** Each agent step is one stateless, single-turn call, so there is no chat history to grow or compact. The
context compiler (`compile_context`, `kernel/agents.py`) builds each call fresh from SQLite. Its sections have priorities:

| Priority | Sections | When over budget |
| --- | --- | --- |
| 9 | rules (in the system prompt), now, goal, live prices, the latest message's facts, evidence, the owner's decision, the order, **your refused draft** | never cut |
| 8 | people, limits, customer, the owner's answers, open slots | never cut |
| 7 | ledger | halved, closed rows first, so an open promise stays |
| 6 | pipeline, hand-off notes | halved, then dropped |
| 5 | market notebook, playbook, lessons | halved keeping the best (ranked), then dropped |

Budgets per agent (`registries/agents/*.yaml`): conversation 5,500, lead 6,000, outreach 4,000, pilot 4,000, research 4,500 tokens. The
largest step we have measured stays well inside each:

| Agent | Largest step (est. tokens) | File |
| --- | --- | --- |
| conversation | 3,439 | `traces/practice/practice-run-2-steps-20261225.jsonl` |
| pilot | 2,922 | `traces/practice/practice-run-5-steps-20261225.jsonl` |
| outreach | 2,261 | `traces/mock/market-week-live-20261225T125212Z.jsonl` |
| lead | 2,167 | `traces/mock/market-week-live-20261225T125212Z.jsonl` |
| research | 2,073 | `traces/mock/market-week-live-20261225T233440Z.jsonl` |

**New:** a cut is no longer silent. A step that cut a section records `context_cut` in its `agent.step` (for example "ledger halved").
A step still over budget with only priority-8 and -9 sections left records how far over. A decision made on a shortened view can now be
found in the trace.

**Across agents, records carry what one agent knows to the next; nothing is summarised by a model.** An agent never reads another
agent's prompt or answer, only these:

- the ledger: what happened, what was promised, what was quoted, the order and what the customer was told about it (`order_told`);
- hand-off notes: knows, unsure, expects, the 3 newest per prospect (`store.notes`);
- the market notebook and the playbook: what was learned, ranked, with code as the one curator (U25).

## 4. What this costs, and what is still open

- A refused or missing reply costs one more agent call and one more claims read. At serving rates that is under a tenth of a cent
  (live mock week: $0.02546 for 39 checks).
- **Not tested:** parking on `BudgetExceeded`, on a world outage and on a bug in one event (F108). The path is the same as for a model
  outage, but no mock case runs it.
- **A fresh review (26 Dec) found 11 problems; 8 are fixed (F107 to F111) and 3 are trade-offs:**
  - **one answer per mail, whichever pass gives it** (F107): the first message for a mail marks it `answered`, so a kept event worked
    again, a second draft or an owed reply never sends a second one;
  - a booking held for the owner's answer lives in memory (`_held_bookings`): a crash loses it, yet the mail counts as answered;
  - an event in flight at a crash, not yet kept, is lost, and an owed reply is saved only after both drafts fail. That is the limit of
    "kept after an exception"; a crash mid-event is rare;
  - outside the market world, out of money still ends `handled`; the market world is the only one this week.
- When the owner decides and the pilot's reply to the customer is refused, that path has no owed reply yet.
- A kept event is worked at the tick's time, not its own, so its inbound time moves to the tick.
- A prospect with an open "other" request to the owner is not asked a second one (`already asked`); that counts as told.
- Kept work that is not a mail (an owner change, an approval) is listed after 3 tries, but no one is messaged: we know whom to tell only
  for a mail. `python -m kernel parked` shows it.
- The live mock week did not exercise the second draft or the second opt-out read: Luna wrote no false guarantee, and the real reader
  caught the opt-out itself. The scripted week covers both.
- ARCHITECTURE §4 once described a circuit breaker that falls back to the previous release after 3 parse failures. It was never built.
  This ladder replaces it, and the section now says so.
