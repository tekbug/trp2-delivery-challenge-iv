# Reconcile: doubt review of C13 version 1, person memory

Reviewer input: the contract, the brief's text copy, [c13-person-memory.md](c13-person-memory.md), section 6 of the synthesis and three
evidence notes. Findings: [review-c13-findings.md](review-c13-findings.md); simulations [review-c13-sim.py](review-c13-sim.py),
[review-c13-sim2.py](review-c13-sim2.py), output [review-c13-sim-output.txt](review-c13-sim-output.txt).

Counts: 29 findings (2 critical, 19 major, 8 minor). 28 valid (26 actionable, 2 trade-offs), 1 noise, 0 contract misreads. Cross-model
review deferred (U6).

**The two critical findings.** (1) Opt-out goes by sender address and memory by person, so a "stop" from a person's other address leaves
their known address open: a message to someone who opted out. (2) Sim Hours appends the injected text to a genuine reply, so it passes the
sender check; worded as a statement it sets closed values, and a prospect could be ended on them.

**What changes.** Version 2 ([c13-v2-person-memory.md](c13-v2-person-memory.md)): a prospect (team) scope above the person; "what they
said and asked" as typed entries whose quoted words live in a personal-content store that forget deletes; opt-out widened to the person a
reply answers for; fields never end a prospect; a read-back marks fields confirmed; a deterministic scan beside the reader's flag.

| # | Sev. | Finding, in short | Class | In version 2 |
| --- | --- | --- | --- | --- |
| 1 | crit | Opt-out by address misses the person's other address | Actionable | A stop opts out its sender and every address of the person the reply answers for |
| 2 | crit | Statement-shaped injection passes and can end a prospect | Actionable | Fields never end a prospect; a decline carrying a scan hit or flag goes to the owner with that reason |
| 3 | major | The injection flag is an LLM | Actionable, trade-off left | A deterministic scan beside it; tests do not depend on the flag; the residue is disclosed |
| 4 | major | No team scope | Actionable | Prospect record per (owner, company) above person records |
| 5 | major | "Said and asked" left out of `memory/`; hidden facts have no field | Actionable | Typed said-and-asked entries with quoted spans in the personal-content store |
| 6 | major | Thread reader facts are a second store | Actionable | Reader facts go only to memory; the thread holds messages and commitments |
| 7 | major | Budget band goes stale on a price change | Actionable | The stated amount is stored; the band is computed on read |
| 8 | major | Lists from our registry; "none stated" false | Actionable | Registry ids plus "other" with a quoted span; absence is "not said" |
| 9 | major | Decider information lost; role overlaps say | Actionable | The prospect's decider is a contact id; role merged into "say", title from the contact record |
| 10 | major | Set semantics undefined | Actionable | Each add and remove is its own entry; objections raised, addressed, resolved |
| 11 | major | Ordering assumes a send-time stamp | Actionable | The platform's event time if spec 91 gives one, else arrival order, disclosed; ties by event id |
| 12 | major | Forget then a held-back message revives the value | Actionable | Events older than the forget write nothing to forgotten fields |
| 13 | major | Forget misses traces, drafts, exports | Actionable | Personal content only in one store referenced by id; exports rendered at run end |
| 14 | major | "No outcome filter" contradicts item 2 | Actionable | A read-back marks a field confirmed when the next reply does not correct it |
| 15 | major | "Verified" undefined; lookalike referral domains | Actionable | Verified means from the market's records, or exact domain match plus the owner's approval |
| 16 | major | Referral approvals trip 6.4's guard; memory as an argument | Actionable | Referrals go to the wall's contact record; a named approval kind with the source shown |
| 17 | major | No identity resolution | Actionable | Contact record ids; new addresses linked and verified by the domain rule; CC'd people unverified |
| 18 | major | "Don't follow up" is not an opt-out | Actionable | Any ask not to be contacted is an opt-out, by reader or phrase list |
| 19 | major | Field-based "declined" is the wrong end state | Actionable | End states come from the person's intent, with a typed reason code |
| 20 | major | Forget has no tier, can be injected, is irreversible | Actionable | Act and tell; not from a message with a flag or scan hit; irreversibility stated |
| 21 | major | Not sized | Trade-off | Estimate stated |
| 22 | minor | Two dedupe keys | Actionable | Both use the platform's event id |
| 23 | minor | Late entries rewrite replaced-by | Actionable | Replaced-by computed on read |
| 24 | minor | Keys after forget leak short content | Actionable | Keys hold no content (C15) |
| 25 | minor | Stripping quotes loses the question | Actionable | The reader gets our previous message from our outbox |
| 26 | minor | No time zone, no dates | Actionable | Time zone from the contact record; timing as a month or date |
| 27 | minor | Unforgettable opt-out must be disclosed | Actionable | In CLAIMS |
| 28 | minor | Hidden variants keep forgotten facts | Noise | Variants hold placeholders, never identities (U13) |
| 29 | minor | Mock tests missing | Actionable | Added |
