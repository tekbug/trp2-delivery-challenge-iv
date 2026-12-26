"""Run the operator.

    python -m kernel serve        # over the Sim Hours relay (SIMHOURS_RELAY_KEY) and/or https (SIMHOURS_REGISTRATION_SECRET)
    python -m kernel registries   # check the registries and write registries/OFFER.md and RULES.md

Keys come from .env and stay there; a setting given on the command line wins over .env. The serving wallet is RUN_BUDGET_USD
(default $2, the per-order cap; $0.80 for the graded run, planning/TRACKER.md). Improvement cycles while serving are off unless
IMPROVE_PER_DAY=1 (proposal A6: no gated cycles during a graded run), or IMPROVE_WHEN_IDLE=1: one cycle on a run's whole trace and
what the world did in it, once no event has come for IMPROVE_IDLE_S seconds (default 120; 26 Dec, the agents improve themselves
between runs). The run playbook is dreamt at the first event of each new simulated day from the
serving wallet unless DREAM_PER_DAY=0, and never once less than DREAM_FLOOR (default 0.30, so $0.24 of $0.80) of the wallet is left (Part B step 3:
advisory, inside the run only).
"""
import argparse
import asyncio
import fcntl
import logging
import os
import sys
from pathlib import Path

import uvicorn

from . import registry
from .door import OperatorDoor
from .models import OpenRouterModels, Wallet, openrouter_key
from .operator import Operator
from .relay import Relay
from .state import OperatorStore

ROOT = Path(__file__).resolve().parents[1]
RELAY_URL = "https://simhours.10academy.org/api/mcp/relay"


def read_env(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


async def serve() -> None:
    from .base.world import McpWorld
    relay_key, secret = os.environ.get("SIMHOURS_RELAY_KEY", ""), os.environ.get("SIMHOURS_REGISTRATION_SECRET", "")
    if not relay_key and not secret:
        sys.exit("Set SIMHOURS_RELAY_KEY (relay endpoint) or SIMHOURS_REGISTRATION_SECRET (https endpoint) in .env")
    key = openrouter_key()
    if not key:
        sys.exit("Set OPEN_ROUTER_KEY in .env")
    var = ROOT / "var"
    var.mkdir(exist_ok=True)
    lock = open(var / "operator.lock", "a+")
    try:  # two operators on one relay key split the calls between them, each with half the state (24 December)
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.seek(0)
        sys.exit(f"Another operator is running (pid {lock.read().strip() or '?'}). Stop it first.")
    lock.seek(0), lock.truncate(), lock.write(str(os.getpid())), lock.flush()
    kind = os.environ.get("RUN_KIND", "practice")  # traces/practice/ for a practice run; RUN_KIND=live for the graded market week
    if kind not in ("practice", "live"):
        sys.exit("RUN_KIND is practice or live")
    store = OperatorStore(var / "operator.db", trace_path=ROOT / "traces" / kind / "operator-steps.jsonl")
    store.hide(key, relay_key, secret)
    wallet = Wallet(float(os.environ.get("RUN_BUDGET_USD") or 2.0), "run")
    models = OpenRouterModels(key, wallet, on_call=lambda c: op.store.record_step("model", os.environ.get("RELEASE", "v1"), "model.call", c))
    improver = None
    per_day, when_idle = os.environ.get("IMPROVE_PER_DAY", "0") == "1", os.environ.get("IMPROVE_WHEN_IDLE", "0") == "1"
    if per_day or when_idle:
        from twin.week import confirm as on_mock_week

        from .improve.cycle import add_spent, improvement_room, names_from, product_terms, run_cycle, spent
        from .models import account_left

        async def improver(steps, stopped, world=None):  # its own wallet, apart from serving: never the serving reserve (DESIGN U15, 25 Dec)
            if (var / "STOP").exists():
                return {"outcome": "skipped", "why": "var/STOP"}
            room = improvement_room(await asyncio.to_thread(account_left, key), spent(), float(os.environ.get("IMPROVE_CYCLE_CAP_USD") or 0.40))
            if room < float(os.environ.get("IMPROVE_MIN_ROOM_USD") or 0.15):  # a cycle that cannot finish only spends (review, 26 Dec)
                return {"outcome": "skipped", "why": "no room: the account's balance less the serving reserve, or the week's cap"}
            w = Wallet(room, "improve")
            m = OpenRouterModels(key, w, on_call=lambda c: op.store.record_step("improve", "loop", "model.call", c))
            try:
                return await run_cycle(m, w, steps=steps, reason="the world went quiet" if world is not None else "simulated day",
                                       stopped=lambda: stopped() or (var / "STOP").exists(), world=world, home=ROOT,
                                       names=names_from(op.store.people(), [p["company"] for p in op.store.prospects()])
                                       | product_terms(op.reg.products.values()) | set((world or {}).get("names") or []),
                                       confirm=lambda agents: on_mock_week(m, agents))
            finally:
                add_spent(w.spent)
    op = Operator(store=store, registry=registry.load(), models=models, release=os.environ.get("RELEASE", "v1"),
                  world_factory=lambda url, token: McpWorld(url, token, timeout_s=20.0), improver=improver, improve_per_day=per_day, carry_playbook=when_idle,
                  dream_per_day=os.environ.get("DREAM_PER_DAY", "1") == "1", dream_floor=float(os.environ.get("DREAM_FLOOR") or 0.30))
    store.record_step("serve", op.release, "serve.start", {"wallet_usd": wallet.cap, "improve_per_day": per_day, "improve_when_idle": when_idle,
                                                           "dream_per_day": op.dream_per_day,
                                                           "agents": {a: v["version"] for a, v in op.reg.agents.items()}})
    door = OperatorDoor(op, secret=secret or None)
    ways = []
    if relay_key:
        ways.append(Relay(door, os.environ.get("SIMHOURS_RELAY_URL") or RELAY_URL, relay_key, keep=var / "relay-shapes.jsonl").run())
    if secret:
        server = uvicorn.Server(uvicorn.Config(door.app, host=os.environ.get("HOST") or "127.0.0.1", port=int(os.environ.get("PORT") or 8765)))
        ways.append(server.serve())
    tasks = [asyncio.create_task(w) for w in ways]
    # apart from the ways in: serving never waits on it, and it never ends serving
    quiet = asyncio.create_task(op.watch_idle(float(os.environ.get("IMPROVE_IDLE_S") or 120))) if when_idle and improver else None
    try:
        await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    finally:
        for t in tasks + ([quiet] if quiet else []):
            t.cancel()
        op.store.close()  # a new run swaps the store (F55), so always the operator's current one


def parked(retry: list[str]) -> None:
    """Work kept after a failure, and replies owed: what, since when, how often tried and why. Read from the operator's store."""
    import json
    store = OperatorStore(ROOT / "var" / "operator.db")
    for event_id in retry:
        got = store.load_state("parked", event_id)
        if got is None:
            print(f"{event_id}: not kept")
            continue
        store.save_state("parked", event_id, {**got.value, "attempts": 0, "told": None}, policy_version=got.policy_version)
        print(f"{event_id}: worked again at the next tick")
    rows = store.db.execute("select namespace, item_key, value_json from state where namespace in ('parked', 'owed_reply') order by updated_at")
    n = 0
    for r in rows:
        v, n = json.loads(r["value_json"]), n + 1
        if r["namespace"] == "parked":
            print(f"kept   {r['item_key']}  {v['kind']}  since {v.get('first_at')}  tries {v.get('attempts')}"
                  f"{'  owner told ' + v['told'] if v.get('told') else ''}  {v.get('error', '')[:120]}")
        else:
            print(f"owed   {v['prospect_id']} <{v['to']}>  since {v.get('since')}  tries {v.get('attempts')}  {'; '.join(v.get('why') or [])[:160]}")
    if not n:
        print("nothing kept, no reply owed")
    store.close()


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m kernel")
    ap.add_argument("mode", choices=["serve", "registries", "parked"])
    ap.add_argument("--retry", nargs="+", metavar="EVENT", help="with parked: send these kept events round again at the next tick")
    args = ap.parse_args()
    mode = args.mode
    if mode == "parked":
        return parked(args.retry or [])
    read_env(ROOT / ".env")
    if mode == "registries":
        for path in registry.write_generated(registry.load()):
            print(path.relative_to(ROOT))
        return
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    logging.getLogger("httpx2").setLevel(logging.WARNING)
    asyncio.run(serve())


if __name__ == "__main__":
    main()
