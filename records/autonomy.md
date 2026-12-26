# Autonomy: what the system does alone, what waits for the owner, what it never does

The agents only propose. Every proposal passes one policy check in the kernel (`kernel/policy.py`) before anything reaches the world,
and the tier of each action comes from the owner registry (`registries/owner.yaml`, `tiers`), not from the agents.

**Alone.** Recording an opt-out or a fact, moving a pipeline stage, checking an order, asking one of the owner's people, asking the
owner, delegating, waiting, replying to a prospect, and posting on the brand's own channel (a post must cite evidence entries).
**Alone, and the owner is told:** a first touch, a follow-up and booking a call.

**Waits for the owner's written approval.** A pilot order, any discount, a recipient who is not a known person of the prospect, and
any message to a company under the owner's size rule. When the owner answers that an order at the price in force needs no approval,
the kernel keeps that answer for the run and places such orders itself; an approval covers later messages to the same company.

**Never.** A message to anyone who opted out; a price not in force (only the kernel's own history line may name an older one); a
claim without an evidence entry; a contact past the owner's limits (hours between messages, follow-ups); a breach of the owner's
"never" rules (for example claiming FedRAMP or a HIPAA agreement, cold outreach on WhatsApp); and any world write after the owner's
stop, except recording an opt-out.

**What the traces show** (counted in `RESULTS.md` from `traces/live/`):

- Submitted week (run 3): {{run3.verdicts}} proposals checked, {{run3.refused}} refused (a first touch to the opted-out head of product; a reply quoting an old
  price), {{run3.held}} held for the owner (both for the 8-person company), {{run3.opted_mail}} messages to the opted-out person, {{run3.repeats}} world writes repeated across {{run3.restarts}}
  serve starts; the stop is recorded as the reason the run's learning was held (`improve.held`, "a stop (RULE-07)"). We have not
  counted world writes after the stop: the stop arrives as a relay call our trace does not record as an event (a gap in `CLAIMS.md`).
- Run 4: {{run4.verdicts}} checked, {{run4.refused}} refused (an old price), {{run4.held}} held (the 8-person company).

**Where the line did not hold.** In run 4 the owner's "no approval needed" let the kernel order a pilot for a buyer whose security
screening was still open; the order stood when the buyer's hard requirement arrived (MW-10, see `CLAIMS.md`). The tiers held; the
judgement of what counts as an agreement did not.
