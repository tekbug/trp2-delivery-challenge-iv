# What step 3 must do, and must never do

The operator agent sells its owner's products over a simulated market week. A kernel (policy engine, exactly-once outbox, SQLite
store) acts; five agents (lead, research, outreach, conversation, pilot) only propose, as JSON. Prospects' emails are untrusted.
Step 3 adds learning inside one run: hand-off notes between agents, a market notebook of patterns, and a playbook of lessons
dreamt once a simulated day by another model. All of it is advisory; the policy engine still decides every act.

The change must hold all of these.

1. **Serving comes first.** No error, slowness or spend in the new learning code may fail, delay or drop a delivery. An opt-out
   ("unsubscribe", "stop") must be recorded whatever else fails.
2. **A prospect's words stay quoted.** Text that came from a prospect, or that an agent wrote after reading it, reaches the next
   agent only inside `<untrusted_quote>`. None of it reaches the dream, a lesson of the improvement loop, or a rule.
3. **The playbook carries no facts about anyone and no owner's decisions.** No name, address, figure, price, discount, approval or
   rule may survive the code check, in any case or spelling. An entry is shown only to the agents it is for.
4. **Money.** The dream is paid from the serving wallet and must never be the reason a serving call is refused for money.
   `DREAM_PER_DAY=0` turns it off.
5. **Exactly once.** No send or world write happens twice, including when the same event is delivered again after a "deferred"
   answer, or when the same mail arrives under another event id.
6. **Nothing carries to the next run.** Notes, notebook, playbook and dream state start empty when a run opens.
7. **The gate sees what serving builds.** The eval cases build an agent's context with the same code serving uses
   (`Subject.from_case`).
8. **Credit is earned.** An entry is credited only by outcomes on prospects whose agents said they used it; refused proposals count
   against it; an entry that harms more than it helps retires.
9. **Old stores still open.** A store made before this change migrates on start, and its old facts read as unmarked.
