# Traces

What happened in each run, kept so that any number or claim can be followed back. One JSON line per step, in order, never edited.

| Folder | What | Written by |
| --- | --- | --- |
| `mock/` | Runs against our own mock world: `market-week-<scripted\|live>-<stamp>.jsonl` (E013, the market world), `mock-week-*` (E004, the first world), `E003-*` (the model bake-off). **Not Sim Hours results** | `twin/market_week.py`, `twin/week.py`, `experiments/E003-model-bake-off/run.py` |
| `practice/` | Practice runs on the real Sim Hours market world: our steps (`practice-run-<n>-steps-<date>.jsonl`), Sim Hours' own export of a run (`practice-run-<n>-otel-<run id>.json`, OpenTelemetry gen-ai spans), and the contract checks | the operator (`traces/practice/operator-steps.jsonl` while it runs, renamed after the run) |
| `live/` | The graded market week, and nothing else | the operator, started with `RUN_KIND=live` |

The operator writes to `traces/$RUN_KIND/operator-steps.jsonl`; `RUN_KIND` is `practice` unless it is set to `live`. After a run its
file is renamed to name the run, so the next run starts a new one.

Tokens and keys are replaced with `[hidden]` before a line is written. A Sim Hours export is checked by the secret scan before it is
committed. To read one of our traces:

```bash
.venv/bin/python -c "import json,sys; [print(e.get('id') or e.get('at'), e['request_id'], e['step']) for e in map(json.loads, open(sys.argv[1]))]" traces/practice/practice-run-5-steps-20261225.jsonl
```

A mock trace holds the mock's right answers, so no agent that plays a scenario may read this folder.
