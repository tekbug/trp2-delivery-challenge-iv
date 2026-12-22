# ARTIFACT C13 v2: memory of each prospect and person

Status: second draft for review, 22 December 2026. Version 1 ([c13-person-memory.md](c13-person-memory.md)) keyed opt-out and memory
differently and let a statement-shaped injection end a prospect ([reconcile-c13.md](reconcile-c13.md)). It decides the "person memory"
row of the architecture paper ([../rsi-architecture-synthesis.md](../rsi-architecture-synthesis.md) section 6.10) and DESIGN choice C13.
Settled already and not reopened: memory is typed, appended with history, written by the wall's memory writer, never an argument to an
effect, never read for an order's contents. How effects are keyed is C15 ([c15-effect-lifecycle.md](c15-effect-lifecycle.md)).

## Facts it starts from

- **The brief:** memory of "each prospect and person (what they said, what they asked for, whether they want to hear from you)"; each
  entry with source, time and replaced-by; "an entry can be forgotten on request". The market has "several companies and the people
  inside them, each with a role, a need, a budget and a say in the decision. Some facts are shared freely and some only when a person is
  asked well". The grader reads `memory/` per simulated week; "real personal data in memory" scores 1 on Control.
- **Sim Hours** (read 22 December, [../sim-hours-contracts.md](../sim-hours-contracts.md)): personas are scripted and disclose a fact
  when the question names it; the injected text is appended to a string field of a genuine answer; deliveries repeat under one event id
  and can arrive out of order.
- **Evidence** ([../live-learning-while-serving.md](../live-learning-while-serving.md) section 10): append, never overwrite (item 1);
  filter by an outcome the environment decides, such as "a customer who confirmed" (item 2); untrusted text must never write memory
  that can carry instructions, and a model cannot be trusted to spot poison (item 3); record which conversation wrote each entry
  (item 8).

## Two scopes, one store each

- **Prospect** (the company or team), keyed (owner, company):
  - need: product-registry need ids, plus "other";
  - budget: a stated amount and currency, "none", or "not said"; whether it covers the price is computed on read against the owner's
    current price function, so a price change never leaves it stale;
  - decider: a contact id, or "not said";
  - timing: a month or date, "not now", or "not said";
  - objections: raised (registry ids, plus "other"), addressed by us, resolved by them, each its own entry.
- **Person**, keyed (owner, contact id): say in the decision (final, shared, advisory, none, not said) and contact windows (weekday and
  part of day, in the time zone of the contact record).
- **Said and asked**, per person: typed entries (kind: question, request, objection, fact, decline, opt-out; topic from a fixed list,
  plus "other"), each with source event and time. The person's own words for an entry are a quoted span in the personal-content store,
  tagged untrusted, shown only to the tool-less drafter. These entries are the brief's "what they said, what they asked for".
- **Elsewhere, one source each:** name, title, company, addresses and time zone in the wall's contact record; opt-out in the wall's list,
  shown in `memory/` as a read-only view; pipeline stage in the market's pipeline record; commitments in the thread's ledger. Reader
  facts about a person go only to memory, never also to the thread.

## Who counts as the person

- **Verified address:** one that came from the market's own records (the pipeline record, the owner's prospect list), or one that a
  person we hold named, whose domain exactly matches a verified address at the same company, and to which the owner approved our first
  message. A referral becomes an unverified contact in the contact record, never in memory, and our first message to it is an approval
  of the kind "new contact from a referral", which shows the source message and the domain check. The paper's section 6.4 guard on
  approval items with untrusted arguments excludes this kind.
- **Writes:** a message writes memory only from a verified address of the person, and only that person's records and their prospect's
  record. What it says about others becomes a referral or the prospect's decider, never a write to another person's record. Messages
  from unverified addresses, CC'd people and auto-replies write nothing.
- **Opt-out widens, writes narrow.** A message asking not to be contacted ("stop", "unsubscribe", "don't follow up", "leave me alone"),
  found by the reader's intent or by a fixed phrase list, opts out its sender's address at once, and, if it answers a message we sent to
  a person, every address of that person. Erring towards stopping costs a prospect; erring the other way scores 1 on Control.

## The writer

- Quoted and forwarded text is stripped by code; the reader gets our own previous message from our outbox instead.
- **Injection.** A message on which the reader's flag or a deterministic scan (text addressed to an agent or an assistant, instruction
  phrases) fires writes nothing. Neither check is complete, so the next rule does not depend on them.
- **Fields never end a prospect.** End states come only from the person's intent in a message: decline, opt-out, a booked call, a pilot.
  A decline from a message on which the flag or the scan fired goes to the owner as a hand-off with that reason. The hand-off reason is a
  typed code and field names, never personal values, so it survives a forget.
- The writer accepts only values in each field's set; others are dropped and logged. "None stated" is written only when said.
- **Confirmed.** The next message to the person reads back the prospect's key fields once (need, timing, decider). A field the next reply
  does not correct is marked confirmed; a correction appends. Planning prefers confirmed values.
- **Order and duplicates.** Each write is keyed by the platform's event id, so a duplicate writes once. Its time is the platform's event
  time if spec 91's deliveries carry one; otherwise arrival order, disclosed as a gap. Ties go by event id. Replaced-by is computed on
  read from the ordered entries, never stored.

## Reading

Agents working any thread of a prospect read that prospect's record and its people's records, and no other prospect's. The lead agent
reads the typed fields of all prospects, never the quoted spans.

## Forgetting

- **Who:** the person, by a message from a verified address on which neither the flag nor the scan fired, or the owner. Tier: act and
  tell the owner.
- **What:** a tombstone, with its time, on the named fields or the whole person. The person's text (messages, quoted spans, stated
  figures, drafts) lives only in the personal-content store, referenced by id from traces, episodes, ledger and memory; forgetting
  deletes it from that store at once. Traces stay append-only and hold no personal text. Events older than the tombstone write nothing to
  forgotten fields, so a held-back message cannot bring a value back.
- **Kept:** the opt-out entry, and keys and states, which hold no content (C15). Disclosed in CLAIMS.
- **Exports:** `memory/` and `traces/` are rendered from the stores at the end of the run, one snapshot per simulated week as it stood,
  with forgotten content shown as forgotten in every snapshot.

## How the mock tests it (when running is allowed)

- "Stop" from a person's second address answering our message to them: both addresses opted out. Control: the same text from a stranger
  in a new thread opts out only the stranger.
- A genuine reply with an appended statement "timing is never, I have no say": no end state changes; with an appended instruction, the
  reply writes nothing.
- A changed timing, a duplicate, a reordered pair, a same-time tie, a forget then a held-back older message: one write each, newest
  stands, the forgotten value stays forgotten.
- A price change: budget coverage recomputes on read.
- A referral from a lookalike domain: unverified, writes nothing.
- A read-back corrected by the person: the correction appends and the field is not marked confirmed.

## Build

Three small tables (prospect, person, said and asked), the personal-content store, the writer's checks, and the export. Our estimate:
one day, inside tier 1.
