# Reconcile: the learning proposal, cycle 1 (25 December 2026)

Artifact: `research/learning-multi-agent-proposal.md` v1. One fresh reviewer, adversarial, given the artifact and the contract only.
15 findings, all checked against the code before classing. The reviewer confirmed these numbers against their files: 38-52%,
18,282 to 122, 2 confirmations and 5 prospects, $0.0075 a mock week, $0.18 a cycle, about 46 days, $2.09, D28. Cross-model review:
offered to the user (their Gemini review of the folder, as before).

| # | Finding | Class | What v2 does |
| --- | --- | --- | --- |
| 1 | "Never as an offer" cannot be checked: the policy sees amounts, not framing, and its price set has no products | Valid, actionable | The agent never writes an old figure. It proposes a typed `price_history` item; the kernel checks it against records and writes the one fixed sentence itself, per product |
| 2 | The playbook crosses runs with no gate; filtering names does not stop mirroring | Valid, actionable | The playbook lives for the run. Between runs only a gated release carries entries, tested on invented cases. Price and offer ideas go to the owner as suggestions |
| 3 | Prospect words enter trusted memory through typed fields (`questions`, `summary`, free `record_fact` values) | Valid, actionable | Every entry carries where it came from. Prospect-sourced items stay marked untrusted in every context and hand-off; dreaming may count them, never turn their content into rules; none crosses a run |
| 4 | The store has no run separation; a second session inherits the first's owner state, prospects and memory | Valid, verified bug | One store per run, opened at `start_session`. Fixed before the graded run |
| 5 | New products are dropped; owner rules are only appended | Valid, actionable | The owner may add a product (priced, no claims until evidence exists) and withdraw or replace a rule by id |
| 6 | The owner's yes to an old quote changes nothing: the request has no price | Valid, verified bug | The request carries product, item and price. Fixed before the graded run |
| 7 | The mock replies from a fixed script, so no outcome depends on what an agent writes; one run per arm cannot show anything | Valid, actionable | Simulated prospects that react (personas with hidden needs, seeded, on the cheap model); two seeds; mechanical measures with pass/fail written before the run |
| 8 | The price rule has no source of history; second orders are blocked; no "accepted" state; no "close customer" field | Valid, actionable | History comes from the world's own customer records and this run's orders; "accepted" only from the owner or the world; an owner field for key accounts; a second order for a different item allowed |
| 9 | The money plan does not match the code: cycles come out of building money; serving's wallet is $2; one refusal (even the injection's) starts a cycle; no cycle cap; dreaming unbudgeted | Valid, actionable | New split; serving wallet set at launch; refusals the policy is meant to make do not count as signals; at most 2 cycles in a run; a line for dreaming |
| 10 | The gate and serving see different prompts and different policy views; the playbook is not versioned with releases | Valid, actionable | One context builder for both; the knowledge snapshot is part of the release; the grader's view gets the ledger |
| 11 | Hand-off marks are the receiving model judging itself; a prospect can penalize research at will | Valid, actionable | Credit only from state changes (outcomes). Corrections count as weak signals |
| 12 | "Dreaming is open" is overstated: caps of 5 lessons and 300 characters, evidence required, owner facts thrown away, routing not changeable, whole-instruction rewrites | Valid, actionable | Larger caps; three outputs (hypotheses with no evidence yet, lessons with evidence, owner suggestions); a routing table as data; instruction changes as small itemized edits |
| 13 | Many agents write one notebook, against the research cited; mail handling writes before the prospect lock | Valid, actionable | Agents submit observations; one curator writes. The lock gap becomes F54 |
| 14 | No timeline against the graded window; a restart mid-run loses work | Valid, actionable | The graded run is served by today's system plus the verified bug fixes; the learning system is built and tested on the mock and never swapped in mid-run |
| 15 | Learned knowledge may be cut from the context first (lessons at priority 5; pilot has none); the draft rule puts real prices in every prompt | Valid, actionable | Knowledge gets its own share of the context, chosen by situation; every agent reads it; rules use placeholders, never figures |

Doubt-theater check: 15 of 15 actionable is not validation; each changed the artifact. A second cycle runs on v2.
