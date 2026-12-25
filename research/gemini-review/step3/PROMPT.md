You are an independent reviewer from a different model family. The attached file BUNDLE.md holds one change to an operator agent:
a persistent multi-agent system that sells its owner's products over a simulated market week. The change adds learning inside a
run. Its authors used Claude and want a second model to break it. Assume they are overconfident.

The bundle starts with CONTRACT.md (nine things the change must hold), then the design decision in one paragraph, then the diff,
then the whole of each file the diff touches, so you can follow every caller.

Do these three things, in order.

1. For each of the nine contract points, try to break it. Trace the code; do not trust comments or names. Give a concrete input or
   sequence of events that violates the point, the file and function where it goes wrong, and what happens as a result. If you
   cannot break a point after a real attempt, say "held" and name the line that holds it.
2. Look for what the contract does not name: unstated assumptions, shared state between the background dream and serving, order of
   events, a model answering in an unexpected shape, an empty or huge list, time zones, duplicate ids, retries.
3. Say which of the tests in tests/test_knowledge.py could pass while the behaviour it names is broken.

Do not validate. Do not summarize the change. Report only problems, each with severity (high, medium, low), the contract point,
the place in the code, and the failing sequence. End with the three findings you consider most serious. If you find nothing in a
part after a thorough attempt, say so plainly.
