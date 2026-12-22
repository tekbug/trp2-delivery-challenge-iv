# Reconcile: doubt review of C14 version 2, moving open work on the operator's rollback

Reviewer input: the contract, the brief's text copy, [c14-v2-rollback-moves.md](c14-v2-rollback-moves.md), C15 where C14 depends on it,
section 6 of the synthesis, three evidence notes, and `reconcile-c11v2.md` finding 4. Findings:
[review-c14v2-findings.md](review-c14v2-findings.md); simulation `review-c14v2-sim_c14v2.py`, output `review-c14v2-sim_c14v2_output.txt`
(part D reuses E001's gate functions).

Counts: 27 findings (3 critical, 18 major, 6 minor). All valid; 0 noise, 0 contract misreads. Two of them (13 and 14) are decisions that
belong to the user. Cross-model review deferred (U6).

**The count rose** (24, then 27), and every critical finding in both cycles sits in the machinery that moves work already in flight from
R to T:
- cycle 1: a withdrawn key collides with T's rebuild; "finish with the same key"; lazy withdrawal races the relay;
- cycle 2: nothing fences R after the command commits; one stopped turn gets two turns on T; the next promotion, built on R, undoes the
  rollback (0.51 if R was 5 points better on the gate pool, 0.99 if 10, by E001's functions).

Moving work mid-flight between two behaviours is what the delivery research says not to do: long work is pinned and moves only at a
declared boundary ([../live-continuous-delivery.md](../live-continuous-delivery.md)). U9 chose to move orders when rollback was to be
automatic and frequent. Since U13 it is a rare operator command.

**The simpler design, for the user to decide.** The rollback moves the label and stops promotions until the operator lifts the stop.
Open orders, and turns in progress, finish on the release they started on, as every other pinned piece of work does. The wall keeps the
hard rules whatever that release does. If the operator wants an order off R at once, the existing controls do it: the kill switch, or
handing the order to the owner. This removes findings 1, 2, 4 to 8, 15 to 20, 22, 25 and 27 by removing what they attack, and answers 3,
9 and 14 with the stop. It reverses U9 and changes U4's rule after a rollback, so it is the user's choice.

| # | Sev. | Finding, in short | Class | Under the simpler design |
| --- | --- | --- | --- | --- |
| 1 | crit | Nothing fences R after the commit | Actionable | Gone: R's turns finish on R |
| 2 | crit | One stopped turn gets two turns on T | Actionable | Gone: no redo turns |
| 3 | crit | The next promotion undoes the rollback | Actionable | Promotions stop until the operator lifts the stop |
| 4 | major | Keep-together never withdraws approvals | Actionable | Gone |
| 5 | major | An approved intent splits its turn | Actionable | Gone |
| 6 | major | Kept turns' planned slots have no drafter | Actionable | Gone |
| 7 | major | "One transaction" spans several wall services | Actionable | Only the label and the stop change, in one store |
| 8 | major | Withdrawn approval requests stay live | Actionable | Gone |
| 9 | major | R's descendants keep its fault | Actionable | The stop covers them; the operator can roll back the champion again |
| 10 | major | Default T is not "last fault-free" | Actionable | The operator names T or takes the release before R; stated |
| 11 | major | A named T could be ungated | Actionable | T must be a release that passed the gate |
| 12 | major | Under the kill switch "nothing changes until resumed" | Actionable | The command changes only the label and the stop; nothing fires on resume |
| 13 | major | The command moved from owner to operator | User's decision | Confirm that "owner command" in U13 meant the user, the operator (D9) |
| 14 | major | U4's rule after a rollback removed without asking | User's decision | Replaced by the stop, if the user agrees |
| 15 | major | "Ledger and memory unchanged" contradicted | Actionable | True again: the command writes only the label and the stop |
| 16 | major | Withdrawn change orders lose their deltas | Actionable | Gone |
| 17 | major | Kept intents that end "not run" have no owner | Actionable | Gone |
| 18 | major | A redo answers an old trigger | Actionable | Gone |
| 19 | major | The rollback's cost against $2 an order | Actionable | Gone: no redrafting |
| 20 | major | One trigger split across R and T | Actionable | Gone |
| 21 | major | Failure paths untested | Actionable | Fewer paths; tests listed in the next version |
| 22 | minor | The sweep is unbounded | Actionable | Gone |
| 23 | minor | Chained-rollback wording; lifting the bar | Actionable | The bar becomes the stop, lifted by the operator |
| 24 | minor | The first release cannot be rolled back | Actionable | Stated; the stop and the kill switch remain |
| 25 | minor | A person can face two releases | Actionable | The settled stamping rule already covers it |
| 26 | minor | The command is invisible in Sim Hours' record | Actionable | Disclosed in CLAIMS with its trace |
| 27 | minor | An owner decision racing the command | Actionable | Gone |
