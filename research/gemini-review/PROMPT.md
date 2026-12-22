You are an independent reviewer from a different model family. The attached file BUNDLE.md holds the research and architecture of an
operator agent: a persistent multi-agent system that sells its owner's products over a simulated market week, and improves itself under
a gate. Its authors used Claude and want a second model to check their evidence. Assume they are overconfident.

The bundle starts with CLAIMS.md, a list of the claims the architecture rests on, then the owner's requirements (contract.md), the
architecture paper (rsi-architecture-synthesis.md), the research notes with their source tables, one experiment (E001), and the most
recent design reviews.

Do these four things, in order.

1. Check every claim in CLAIMS.md sections A to D against its primary source.
   - Find the source in the "Sources" table of the note named, open its URL, and find the passage.
   - Do not trust our wording. Compare numbers, conditions and scope (which model, which benchmark, which setting).
   - Verdict per claim: Supported / Partly supported (say exactly what differs) / Not supported / Could not open the source.
   - Give the URL and the section or page where you found it, and at most one short sentence of evidence.
   - Mark section E "not checkable" unless you can reach Sim Hours' reference.

2. Recompute the claims marked "Ours" (B2, B5, and the arithmetic in B1 and B3) from the method and code in the bundle. Say whether
   you get the same figures.

3. Check the conclusions. For each design choice below, say whether the cited evidence supports it, what it does not cover, and what
   evidence would overturn it:
   1. The safety checks (the "wall") run as separate processes that alone hold every credential, so self-changing code cannot patch them.
   2. Promotion by a one-sided sign test over 100 to 150 short cases (α = 0.0125), plus a fix lane on hidden variants.
   3. Each piece of work is stamped with the release it started on; a release that passes the gate serves new work within turns.
   4. No automatic live rollback; live faults are fixed forward through the gate; the operator has a rollback command.
   5. Memory written while serving is only typed, appended, per-person fields, never written from untrusted text that can carry
      instructions.
   6. No live choosing among variants by outcome this week, because traffic is tens of conversations a day.
   7. Exactly once: business acts (orders, bookings, approvals) keyed on the business object, retried with the same key.
   8. Nothing learned about a service is shared live across threads (per-effect retries instead of a shared up/down state).

4. List what is missing: important primary sources or results the notes ignore that would contradict or weaken a claim or a choice.
   Only real, citable sources with URLs; say when you are unsure.

Output, in this order: a table for steps 1 and 2 (ID, verdict, URL and section, evidence, what differs); a short section per design
choice for step 3; a list for step 4; and at the end the three findings you consider most serious. Do not invent sources, quotes or
numbers. If you could not open a page, say so rather than guess.
