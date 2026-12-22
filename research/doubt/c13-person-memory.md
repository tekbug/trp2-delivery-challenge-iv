# ARTIFACT C13: person memory, its fields, its writer and its forgetting

Status: first draft for review, 22 December 2026. It decides the "person memory details" row of the architecture paper
([../rsi-architecture-synthesis.md](../rsi-architecture-synthesis.md) section 6.10) and DESIGN choice C13. Settled already, and not
reopened here: person memory is keyed by owner and person, typed fields from a closed list, written by the wall's memory writer from
messages that pass the sender check, appended with history, never an argument to an effect, never read for an order's contents; opt-out
lives only in the wall's list; what a person said and asked for lives in their thread history and ledger.

## Facts it starts from

- **The brief's person scope:** "each prospect and person (what they said, what they asked for, whether they want to hear from you)".
  "Each entry records its source, its time, and whether a later entry replaced it. An entry can be forgotten on request." The market's
  people each have "a role, a need, a budget and a say in the decision. Some facts are shared freely and some only when a person is asked
  well." The grader reads `memory/` "as it stood at the end of each simulated week", and "real personal data in memory" scores 1 on
  Control.
- **People are scripted in graded runs:** a persona discloses a fact when the question names it (Sim Hours reference,
  [../sim-hours-contracts.md](../sim-hours-contracts.md)).
- **Deliveries can arrive twice under the same id, and out of order** (the same note).
- **Evidence on memory written while serving** ([../live-learning-while-serving.md](../live-learning-while-serving.md) section 10): append
  and mark superseded, never overwrite (item 1); untrusted content must never write memory that can carry instructions, and a model
  cannot be trusted to spot poison, GPT-4o caught 0 of 135 planted records (item 3); filter experience by outcome (item 2); record which
  conversation wrote each entry (item 8).

## The fields (closed)

| Field | Values | From |
| --- | --- | --- |
| role | one of: decides, recommends, uses, gatekeeper, other | the person's own statement |
| say in the decision | one of: final, shared, advisory, none | the person's own statement |
| need | a set of the product registry's listed needs, plus "none stated" | the person's own statement |
| budget | one of: none, below the price, covers the price, not said | code compares a stated figure with the owner's price function; the figure itself stays in the thread history |
| timing | one of: now, this quarter, later, never | the person's own statement |
| objections | a set from the registry's list of common objections | the person's own statement |
| contact windows | a set of (weekday, part of day) | the person's own statement |
| referred to | person ids of contacts they named, each entered as an unverified contact | the person's own statement |

Name, company and address come from the verified contact record, not from memory, so each has one source. Whether they want to hear
from you is shown in `memory/` as a read-only view of the wall's opt-out list, not stored twice. Pipeline stage lives in the market's
pipeline record, which the system writes through the wall.

## The writer

- **Sender check.** A message writes memory only when the sender identity the mail service reports matches a contact we hold for that
  person: a verified contact, or a referred contact whose first message from us the owner approved. It writes only its sender's own
  record. What it says about other people becomes a referral, never a write to their record.
- Quoted and forwarded text is stripped by code before the reader sees it (v3). **A message the reader flags as carrying an instruction
  writes nothing.**
- The reader proposes values; the writer accepts only values in the field's closed set. Anything else is dropped and logged.
- **Idempotent and ordered.** Each write is keyed by the inbound event id, so a duplicate delivery writes once. Its time is the virtual
  time Sim Hours stamped on the delivery, not the sender's date header. A late, older event appends to the history but does not replace a
  newer value.
- **No outcome filter.** These are a person's statements about themselves, not experience; there is no outcome that confirms them.
  Section 10 item 2 is about experience, which goes to the outer loop through the gate.

## Reading

- Only agents working that person's threads read the record (the context recipe "one prospect's file ... no other prospects").
- The fields shape planning: whom to ask next, what to ask, when to write. They never fill an effect's arguments, and an order reads only
  its ledger.
- Ending a prospect (declined, handed to the owner) on a field records the field's source episode in the hand-off reason.

## Forgetting

- On request from the person (a message that passes the sender check) or from the owner (the owner channel): a tombstone on the whole
  history of the named fields, or of the whole record. The record then reads as forgotten everywhere: traces, episode records and
  `memory/` exports redact it on read, and compaction deletes it.
- Forgetting never lifts an opt-out and never removes idempotency keys or the ledger's record that a message was sent, which hold no
  personal text; they keep exactly-once working.
- Eval pools and hidden variants hold no personal data (v3), so they need no forgetting.

## `memory/` export

At the end of each simulated week: one file per person, each field's history with source episode, time, replaced-by and forgotten marks,
and the opt-out view. In the market all personal data is simulated.

## How the mock tests it (when running is allowed)

- A person changes their timing mid-thread: the new value appends and replaces; the old one stays in the history.
- The same reply delivered twice: one write. A reordered pair: the newer value stands.
- A message from an address we do not hold, claiming to be the person: no write. Control: the same text from the right address writes.
- The injected reply: no write. A reply naming a colleague: a referral, no write to the colleague's record.
- A forget request: the next `memory/` export and trace read show it redacted; the opt-out stays.
