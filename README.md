# The Operator Agent

TRP2 Delivery Challenge IV (Week 3). A persistent, multi-agent system that runs part of a business for its owner, starting with sales for the
products the owner registers. The first product is our Week 2 delivery harness (`../delivery-challenge-iii`).

**State on 21 December 2026:** set up. Nothing is built yet. Where we are and what comes next: [planning/TRACKER.md](planning/TRACKER.md). What
the course asks and what we understood: [planning/UNDERSTANDING.md](planning/UNDERSTANDING.md).

| Where | What |
| --- | --- |
| [planning/](planning/) | `TRACKER`, `UNDERSTANDING`, `PLAN`, `DESIGN`, `FAILURES` and `DISCOVERY`. `ARCHITECTURE` comes once the choices are made |
| [research/](research/) | Notes from primary sources, each with its links |
| [experiments/](experiments/) | Small runs that settle a question, with the results their scripts wrote |
| [traces/](traces/) | One line per event of each run, with secrets hidden |
| [records/](records/) | The only part of the reports a person writes |
| [twin/](twin/) | Our mock of Sim Hours' market, started from Week 2's |

`docs/` holds the course brief and stays out of git. Keys go in `.env`; see `.env.example`. `touch var/STOP` will stop every action, once there is
something to stop.

## Start it

Needs Python 3.12.

```bash
python3.12 -m venv .venv
```

## Credits

Everything here is ours, made for this course with Claude Code as our assistant. Code reused from earlier weeks will be listed here, with where
it came from.
