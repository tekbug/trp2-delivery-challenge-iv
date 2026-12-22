# ARTIFACT C12 v2: what the system learns live about the services it works through

Status: second draft for review, 22 December 2026. Version 1 ([c12-no-refusal-board.md](c12-no-refusal-board.md)) left no live rung for
facts about the environment and declared possibly-sent effects "failed" ([reconcile-c12.md](reconcile-c12.md)). It decides the "refusal
board" row of the architecture paper ([../rsi-architecture-synthesis.md](../rsi-architecture-synthesis.md) section 6.10) and DESIGN choice
C12. How an effect is keyed, retried and settled is C15 ([c15-effect-lifecycle.md](c15-effect-lifecycle.md)); this artifact relies on it.

## Facts it starts from

- **The owner approved a shape in which facts about the environment adapt live,** between what is known about each customer and runtime
  settings ([contract.md](contract.md), requirement 3).
- **The market's service faults** are five kinds: error windows (503 or 500; some "committed", having run the request), slow windows, an
  instruction appended to any string field of an ok answer, duplicate webhooks under one id, and held-back webhooks. None is a business
  refusal; business refusals are ordinary answers of a service's rules, such as Week 2's `exceeds_remaining` or `out_of_stock`
  ([../sim-hours-contracts.md](../sim-hours-contracts.md), 22 December).
- **Facts that the environment confirms or refutes may apply at once within their scope,** kept with their prediction and retired when it
  fails; anything that changes behaviour for other users needs a gate
  ([../live-learning-while-serving.md](../live-learning-while-serving.md) section 10, items 4 and 5).
- **Envoy's outlier detection** ejects a host after 5 consecutive 5xx for 30 seconds times the number of ejections in a row, capped at 300
  seconds ([../live-online-learning.md](../live-online-learning.md), ENVOY-OD).
- **The cycle 3 objections to a board of refusals:** request values leaked across threads, and a short outage became a long blackout
  ([reconcile-v42.md](reconcile-v42.md) findings 15 and 16).

## The rule

1. **A live fact per service operation: its state.** For each (owner, service, operation) the wall keeps one state, up or down, set only
   by the outcomes of our own calls. Two outage-class answers in a row (C15 rule 5) mark it down. While it is down, new effects on that
   operation wait in the outbox, and one probe goes after a backoff from 60 seconds doubling to 900: the oldest waiting intent, retried
   with its own key (C15 rule 6). A success marks it up, and the waiting intents go in order. The state holds no request values and no
   text from any counterparty. Planners see it ("the calendar is not answering"), so a draft does not say "booked" while the calendar is
   down. The probe is the fact's prediction: it is confirmed or retired by the next answer, so an outage never outlives itself.
2. **What each answer means.** Each service has a table in the wall that sorts its answer codes into outage-class, our fault (bad
   parameters, a missing key: the call did not run, the intent is not run, and the fault goes to the fix lane), and business refusal (a
   named code of the service's rules). An unknown code counts as a business refusal for the thread and is logged for the table. The
   tables come from the operator world's tool list and the practice copy, and are kept by the `twin.real` habit.
3. **A business refusal stays in its thread.** The code, the operation and which typed argument it concerned become a typed note for the
   thread's next step (rung 0, [artifact-v4.2-ladder.md](artifact-v4.2-ladder.md)), which re-plans. A new attempt after a read shows the
   state changed gets the next attempt number, so a new key (C15 rule 2). Refusals count towards the thread's stop-and-ask limit (3 in a
   row, 20 in total). A refusal that leaves the thread no way to its goal goes to the owner as a hand-off with its code.
4. **A repeated business refusal goes to the owner.** The same (service, operation, code) in 3 different threads in one day sends the
   owner one notice through the approval queue, with the code and operation and no request values. If the owner states a rule, it
   becomes owner data and applies at once (U11). It is also a failure signature for the outer loop, at most one cycle per (service,
   operation, code) per day, on the improvement budget. No claim is made that the gate fixes it within the market week.
5. **Read before acting.** Where an effect depends on a service's state (free calendar slots, the pipeline record, an order's status),
   the step reads it first. Answers pass a per-service schema in the wall: only formatted fields (ids, enums, dates, numbers) are typed;
   every free string goes to the reader as untrusted. A failed read is outage-class: the step waits, and the heartbeat treats it as
   unknown, never as "nothing to do". The relay repeats the read at send time for effects that depend on it, and the ledger holds one
   reservation per calendar slot per owner (compare-and-set), so two threads cannot book one slot.
6. **Waiting.** A thread whose effect waits on a down service is "waiting on a service", not stalled; its new inbound messages start new
   turns as usual. The operator is told once per outage per service, not per effect. Virtual time comes from the latest delivery's
   stamp, an assumption until spec 91's schema is readable.
7. **Run notes stay in their thread.** Section 6.3's within-run notes are per thread; nothing a thread learns reaches another thread
   live except the service state of rule 1 and what the owner makes owner data.

## What it gives up

- A business rule that only refusals reveal costs one refused call per thread until the owner states it or a release learns it. Those
  refused calls are in the run's records, and are disclosed.

## How the mock tests it (when running is allowed)

- A 503 window: the state goes down after two answers, effects wait, one probe at a time, all go once when it ends. Control: with each
  thread retrying alone, the mock's call count shows the difference.
- A 429 and a timeout: outage-class. A missing-key refusal: our fault, not run, no retry.
- An injected sentence in a calendar event's description: it reaches the reader, never the planner.
- A calendar that refuses one weekday in 3 threads: the owner gets one notice; a control with refusals in 2 threads sends none.
- A read that fails during a heartbeat: the prospect stays open.

## Build

Rule 1 is a table and a probe in the relay; rules 2 and 5 are data per service; rule 4 is a counter and a notice. Our estimate: half a
day beyond C15, after the operator world's tool list is readable.
