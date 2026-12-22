# Reconcile: doubt review of C14 version 1, moving orders on the owner's rollback

Reviewer input: the contract, the brief's text copy, [c14-rollback-moves.md](c14-rollback-moves.md), section 6 of the synthesis, three
evidence notes, and `reconcile-v41.md` finding 2. Findings: [review-c14-findings.md](review-c14-findings.md); simulation
[review-c14-sim_c14.py](review-c14-sim_c14.py), output [review-c14-sim_c14_output.txt](review-c14-sim_c14_output.txt).

Counts: 24 findings (3 critical, 14 major, 7 minor). All valid; 23 actionable, 1 trade-off; 0 noise, 0 contract misreads. Cross-model
review deferred (U6).

**The three critical findings.** (1) A withdrawn intent keeps a key that the rollback target rebuilds identically, so the stored
withdrawn record answers it and the effect is lost. (2) "The relay finishes with the same key" contradicts v3's at-most-once email and
rests on a key the mail tool may not take. (3) Withdrawal at each order's next turn races the relay, so a draft can go out after the
rollback.

**Two things this review found beyond C14.** The effect lifecycle is undefined, which is also what broke C12, so it becomes its own
artifact, C15 ([c15-effect-lifecycle.md](c15-effect-lifecycle.md)). And the market week has two "owners": Sim Hours' scripted business
owner, who approves, refuses and changes prices, and our user, who runs the system (finding 24). The rollback command belongs to our
user, the operator.

Version 2: [c14-v2-rollback-moves.md](c14-v2-rollback-moves.md).

| # | Sev. | Finding, in short | Class | In version 2 |
| --- | --- | --- | --- | --- |
| 1 | crit | Withdrawn keys collide with the target's identical rebuild | Actionable | C15: a redo is a new intent with a new id; an approval carries over only for identical content |
| 2 | crit | "Finish with the same key" against at-most-once email | Actionable | C15: keyed tools retry with frozen content; keyless tools never retry |
| 3 | crit | Lazy withdrawal races the relay | Actionable | Withdrawal is eager, in the command's transaction, by compare-and-set against the relay's pickup |
| 4 | major | Target is not "last fault-free"; nothing for a non-champion | Actionable | The operator names R and may name T; any release with open work can be rolled back |
| 5 | major | U4's fix-lane-only rule deadlocks after a rollback | Actionable | That rule is removed; the general lane against T, as usual |
| 6 | major | The trigger key breaks four ways | Actionable | C15: slots declared in a persisted plan; per-tick timer ids persisted; platform event ids |
| 7 | major | Which stamp a retried turn uses | Actionable | After the command, retries run on T from the ledger; R's intents already sending are kept |
| 8 | major | "Redo if the ledger needs it" loses replies, notices, hand-offs | Actionable | Each withdrawn intent becomes a redo item T must handle, and the thread gets a turn at once |
| 9 | major | The move splits one turn's effects; promises | Actionable | A turn's intents are withdrawn together or kept together; a promise goes with its intent |
| 10 | major | Late approvals: edits dropped, no approved state, duplicates | Actionable | C15: "approved" is kept at the move; edits go to the redraft; one live request |
| 11 | major | A person with two orders | Actionable | Only orders stamped R move; the person's other threads follow their newest order not on R |
| 12 | major | Prospect threads not covered | Actionable | The eager withdrawal covers every intent R drafted, prospects included |
| 13 | major | R's tail unbounded | Actionable | In-progress turns stop after their current step; paused and retried turns resume on T |
| 14 | major | Sequence-number target, chained moves, first release | Actionable | Target resolved at move time along the chain; a release with no earlier one: freeze and kill switch |
| 15 | major | The bar is bypassed; promotion race | Actionable | Compare-and-set on the label; a challenger judged against R re-runs against T; rebundles go through the gate |
| 16 | major | T rewords an unknown R reply on a new trigger | Actionable | C15: an unknown intent blocks every message to the same recipient until settled |
| 17 | major | A refused change order loses its deltas | Actionable | C15: a definite "not run" returns the deltas to pending with the next attempt number |
| 18 | minor | R's checkpoint names R-only skills | Actionable | T resumes from the ledger's typed state only |
| 19 | minor | Owner data and notebook facts at the move | Actionable | Owner data is never in a release; run notes stay per thread (C12) |
| 20 | minor | Kill switch, atomicity, concurrent commands | Actionable | One transaction with compare-and-set; operator commands are allowed under the kill switch |
| 21 | minor | Citations | Actionable | Corrected |
| 22 | minor | Mock tests | Actionable | Added |
| 23 | minor | Not costed | Trade-off | Estimate stated; open orders are few (the registry's capacity, for example one pilot at a time) |
| 24 | minor | Two owners | Actionable | Terms: owner (the market's business owner) and operator (our user) |
