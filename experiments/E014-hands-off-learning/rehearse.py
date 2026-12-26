"""E014 rehearsal at $0: the whole learning chain on the mock market week with scripted models, before any paid run.

    python experiments/E014-hands-off-learning/rehearse.py

Two mock runs back to back on one operator, as the practice runs will be played: each run's events up to the stop, then the world goes
quiet; the operator writes the lines the world credited for the next run, and the real improvement cycle runs on a copy of the
registries and cases (scripted agents, so it costs nothing). The second run starts with the carried lines (if run 1 carried none, with one line a pretend earlier run credited, as a
control of the carry-in). Writes rehearsal.json.
"""
import asyncio
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from kernel import registry  # noqa: E402
from kernel.improve.cycle import run_cycle  # noqa: E402
from kernel.models import ScriptedModels, Wallet  # noqa: E402
from twin import market_week  # noqa: E402
from twin.script import answer  # noqa: E402


def scripted(purpose: str, system: str, user: str):
    if purpose == "improve:examine":
        return {"items": []}
    if purpose == "improve:dream":
        return {"lessons": []}
    return answer(purpose, system, user)


async def main() -> None:
    work = Path(tempfile.mkdtemp(prefix="e014-"))
    for d in ("registries", "schemas", "evals"):
        shutil.copytree(ROOT / d, work / d)
    lines = []

    async def improver(steps, stopped, world=None):
        line = await run_cycle(ScriptedModels(scripted), Wallet(1.0, "rehearsal"), root=work, steps=steps, k=2, world=world,
                               home=work, stopped=stopped, reason="the world went quiet")
        lines.append(line)
        return line

    runs = []
    for n in (1, 2):
        if n == 2 and not json.loads((work / "var" / "carried-playbook.json").read_text())["lines"]:  # control: a line an earlier run credited
            (work / "var" / "carried-playbook.json").write_text(json.dumps({"lines": [
                {"text": "Confirm what the person asked for before offering anything new.", "for": ["conversation"], "helpful": 1, "harmful": 0}]}))
        r = await market_week.run(ScriptedModels(answer), Path(tempfile.mkdtemp()), reg=registry.load(work), learn=improver,
                                  learn_root=work)
        steps = r["steps"]
        runs.append({"run": n, "carried_in": [s["detail"]["entries"] for s in steps if s["step"] == "playbook.carried_in"],
                     "dreams": [s["detail"].get("added") for s in steps if s["step"] == "dream.playbook"],
                     "used": sum(s["step"] == "playbook.used" for s in steps),
                     "playbook": [{k: e[k] for k in ("id", "text", "helpful", "harmful")} for e in r["store"].playbook(open_only=False)],
                     "carried_out": [s["detail"] for s in steps if s["step"] == "playbook.carried_out"],
                     "cycle": [s["detail"] for s in steps if s["step"] == "improve.cycle"],
                     "conversation_version": registry.load(work).agents["conversation"]["version"]})
    keep = [{k: x.get(k) for k in ("outcome", "kind", "agent", "graduated", "ungated", "signals", "gate", "why", "cost_usd")} for x in lines]
    out = {"runs": runs, "cycles": keep}
    (HERE / "rehearsal.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps(out, indent=1, default=str)[:6000])


if __name__ == "__main__":
    asyncio.run(main())
