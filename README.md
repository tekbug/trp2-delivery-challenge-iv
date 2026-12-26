# The Operator Agent

TRP2 Delivery Challenge IV (Week 3). A persistent, multi-agent system that runs part of a business for its owner, starting with sales for the
products the owner registers. The first product is our Week 2 delivery harness (`../delivery-challenge-iii`).

**State on 25 December 2026:** the operator is registered with Sim Hours and passes its contract check, runs end to end on our mock market (`E004`), and improves itself behind a gate (`E006`). Where we are and what comes next: [planning/TRACKER.md](planning/TRACKER.md). How it fits together: [planning/ARCHITECTURE.md](planning/ARCHITECTURE.md) section 6.

| Where | What |
| --- | --- |
| [planning/](planning/) | `TRACKER`, `UNDERSTANDING`, `PLAN`, `DESIGN`, `ARCHITECTURE`, `CONTEXT`, `RELIABILITY` (bad answers, refused drafts, false positives and negatives), `FAILURES` and `DISCOVERY` |
| [kernel/](kernel/) | The operator: front door, orchestration, policy, outbox, memory, model client, world adapter |
| [registries/](registries/) | The owner, the products and the five agents, as files; `OFFER.md` and `RULES.md` are written from them |
| [schemas/](schemas/) | JSON Schemas every registry file must pass before it loads |
| [evals/](evals/) | The public eval cases, written by `python -m kernel.improve.cases build` |
| [releases/](releases/) | One line per improvement cycle, promoted or not |
| [research/](research/) | Notes from primary sources, each with its links |
| [experiments/](experiments/) | Small runs that settle a question, with the results their scripts wrote |
| [traces/](traces/) | One line per event of each run, with secrets hidden: `mock/` (our mock world), `practice/` (practice runs on Sim Hours), `live/` (the graded week); see its README |
| [records/](records/) | The only part of the reports a person writes |
| [twin/](twin/) | Our mock market world, a scripted model, and the mock week (`python -m twin.week`) |

`docs/` holds the course brief and stays out of git. Keys go in `.env`; see `.env.example`. `touch var/STOP` stops every write to the world.

## Start it

Needs Python 3.12.

```bash
python3.12 -m venv .venv
```

```bash
.venv/bin/pip install -r requirements.txt
```

```bash
.venv/bin/python -m pytest -q tests
```

```bash
.venv/bin/python -m twin.week
```

```bash
.venv/bin/python -m kernel serve
```

`twin.week --live` runs the real agents on OpenRouter (capped at $0.25). `python -m kernel.improve.cases run` measures the live release on the eval cases; `IMPROVE_WHEN_IDLE=1` makes `serve` learn from each run once the world goes quiet (DESIGN C16). `python -m kernel.improve.cycle --trace <trace>` runs one improvement cycle (its own $10 wallet, `releases/releases.jsonl`). `kernel serve` needs `SIMHOURS_RELAY_KEY` (or
`SIMHOURS_REGISTRATION_SECRET`) and `OPEN_ROUTER_KEY` in `.env`. `python -m kernel registries` checks the registries and rewrites
`OFFER.md` and `RULES.md`.

## Where each part of the submission is

| The brief asks for | Here |
| --- | --- |
| The system, how to start it | this README, `kernel/` |
| `OFFER.md`, `RULES.md`, registry schemas and entries | `registries/OFFER.md`, `registries/RULES.md`, `schemas/`, `registries/` |
| `ARCHITECTURE.md`, `CONTEXT.md`, `FAILURES.md` | `planning/ARCHITECTURE.md`, `planning/CONTEXT.md`, `planning/FAILURES.md` |
| `market/` | `market/README.md` (the mock market in `twin/`, built from `interim/world/`) |
| `memory/` | `memory/run-3/week-1.json` to `week-4.json` (the submitted week) |
| `traces/` | `traces/live/graded-run-3-steps-20261226.jsonl` (submitted), runs 1, 2 and 4 beside it, with the world's debriefs |
| `evals/` | `evals/cases.jsonl`, gate results per cycle in `releases/releases.jsonl`, mock weeks in `experiments/E013-market-week/` |
| `RESULTS.md`, `AUTONOMY.md`, `CLAIMS.md` | at the root; `RESULTS.md` and `memory/` are written by `scripts/make_results.py` |

## Credits

Everything here is ours, made for this course with Claude Code as our assistant. From Week 2 (`delivery-challenge-iii@cb7b5f8`): the outbox,
runtime, world client and reader helpers in `kernel/base/`, and `kernel/relay.py`, `kernel/relaylink.py`, `kernel/signature.py`; see
`kernel/base/ORIGIN.md`.
