# Reconcile: doubt review of C13 version 2, memory of each prospect and person

Reviewer input: the contract, the brief's text copy, [c13-v2-person-memory.md](c13-v2-person-memory.md), C15 where C13 depends on it,
section 6 of the synthesis and three evidence notes. Findings: [review-c13v2-findings.md](review-c13v2-findings.md); simulation
`review-c13v2-sim_c13.py`, output `review-c13v2-sim_c13_output.txt` (the reply texts are the reviewer's, so it shows that a case can
happen, not how often).

Counts: 30 findings (2 critical, 20 major, 8 minor). 30 valid: 21 actionable, 5 trade-offs, 4 resting on the market's unseen interface;
0 noise, 0 contract misreads. Finding 13 was checked: Week 2's router writes the subtask spec verbatim into its trace
(`delivery-challenge-iii/router/src/index.ts` line 416). Cross-model review deferred (U6).

**The count did not fall** (29, then 30). Two causes:
- **Asymmetric safety rules collide.** Opt-out should widen (a missed stop scores 1 on Control), and memory writes should narrow (an
  injected write steers the prospect). Each widening opens an injection path, and each narrowing misses a genuine stop. No wording
  settles this on paper; a few residues have to be stated as trade-offs.
- **Much of version 2 assumes a mail interface nobody has seen** (finding 17): sender domains, CC, thread links, auto-reply markers,
  quoted blocks, event times. Week 2's Sim Hours world reached people through `ask_person` by persona id. On 22 December no market world
  was visible in the practice catalogue ([../sim-hours-contracts.md](../sim-hours-contracts.md)). Findings 9, 15, 16 and 21 depend on
  that interface.

| # | Sev. | Finding, in short | Class | Direction |
| --- | --- | --- | --- | --- |
| 1 | crit | An injected "stop" is obeyed, with no injection check | Trade-off, narrowed | A flagged stop still opts out its sender only, never widened, and the owner is told; contacting someone who said stop is the worse error |
| 2 | crit | Injected referrals become recipients; the 6.4 guard was turned off | Actionable | Flagged messages create no referral; the guard stays; the approval shows the source text |
| 3 | major | A stranger or colleague can opt out someone else | Trade-off | Widening kept for unflagged replies to our message to that person; the cost is a lost prospect; disclosed |
| 4 | major | The phrase list over-stops; the stop is permanent | Actionable | Contact-directed phrases only, prospect threads only; "until a date" is a pause; the person can lift their own opt-out by asking explicitly |
| 5 | major | Fields still steer a prospect to "dropped" | Trade-off | Stated; follow-ups stop only on an unflagged intent |
| 6 | major | A statement-shaped decline appended to a reply ends the prospect | Trade-off | Indistinguishable from a real decline by content; disclosed |
| 7 | major | "Confirmed" means a scripted persona said nothing | Actionable | Read-back removed; a field that drives a decision is asked as a question that names the fact |
| 8 | major | The read-back puts memory into an outbound message | Actionable | Removed with 7 |
| 9 | major | Without event times a forgotten value returns | Interface | Settle once the delivery's fields are known |
| 10 | major | Forgetting leaves prospect-table data | Actionable | Forgetting a person tombstones the prospect entries they sourced; a decider pointing at them reads "forgotten" |
| 11 | major | Forgetting deletes our drafts and breaks C15 | Actionable | Unsettled intents keep their frozen draft until settled, then their personal text is deleted |
| 12 | major | Genuine forget requests trip the scan | Actionable | A flagged forget request goes to the owner for approval instead of being dropped |
| 13 | major | The reused router writes personal text into its trace | Actionable | The router is given ids, not text; its trace goes through the trace writer |
| 14 | major | The opt-out race: the reader is slow | Actionable | The phrase check runs in code at the inbox and holds every outbound intent to the person until the reader decides |
| 15 | major | A new address becomes a new contact | Interface, actionable | One contact id with many addresses; opt-out by person |
| 16 | major | The domain rule is weak | Interface | Settle once the market's identity fields are known |
| 17 | major | The design assumes mail fields not yet seen | Actionable | Each assumption listed; read the operator world's tool list before building this part |
| 18 | major | Shared facts have more than one source | Actionable | One source each: decider derived from people's say; "addressed" in the ledger; end states in the pipeline record |
| 19 | major | One injected span reaches every thread of the prospect | Actionable | Quoted spans go only to the drafter of that person's own thread |
| 20 | major | Exports need both times; a crash renders nothing | Actionable | Render at each simulated week's end, then re-render forgotten entries at run end |
| 21 | major | Prospects keyed by company, not team | Interface | Key by the market's own prospect id in the pipeline record |
| 22 | major | One day is half the build budget | Trade-off | Cut: no read-back, no "other" spans beyond the drafter, exports from one renderer |
| 23 to 30 | minor | Keys, ties, field meanings, CC, auto-replies, contact-record writes, the owner's view, orders | Actionable | Folded into the next version |

**Recommendation.** Stop the paper cycles for C13 after this one: fold the actionable rules, state the five trade-offs, and settle the
four interface findings by reading the operator world's tools, then test on the mock (E011).
