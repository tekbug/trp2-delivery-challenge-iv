"""E014: why practice run 11's dreams wrote no line. Replays the last dream's exact input to the dream model and checks each answer.

    python experiments/E014-hands-off-learning/dream_replay.py <a run store snapshot> [--tries 2] [--day 2026-12-26]

The snapshot is a copy of the run's SQLite store taken with the backup API (a plain copy misses the WAL). Each answer is checked as
serving checks it (knowledge.check_dream). Capped at $0.03. The key is read from the serving checkout's .env and never printed.
Writes dream-replay.json beside itself.
"""
import argparse
import asyncio
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from kernel import knowledge, registry  # noqa: E402
from kernel.improve.cycle import PROPOSER  # noqa: E402
from kernel.models import OpenRouterModels, Wallet, openrouter_key  # noqa: E402
from kernel.state import OperatorStore  # noqa: E402


def env_of(path: Path) -> dict[str, str]:
    pairs = (line.split("=", 1) for line in path.read_text().splitlines() if "=" in line and not line.lstrip().startswith("#"))
    return {k.strip(): v.strip().strip('"').strip("'") for k, v in pairs}


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("store")
    ap.add_argument("--tries", type=int, default=2)
    ap.add_argument("--day", default="2026-12-26")
    ap.add_argument("--home", default=str(ROOT.parents[1] if ROOT.parent.name == "var" else ROOT))
    ap.add_argument("--out", default=str(HERE / "dream-replay.json"))
    ap.add_argument("--cap", type=float, default=0.03)
    a = ap.parse_args()
    st = OperatorStore(a.store)
    given = knowledge.dream_input(st.db, st, a.day)
    seen = given.pop("seen")
    models = OpenRouterModels(openrouter_key(env_of(Path(a.home) / ".env")), Wallet(a.cap, "dream-replay"))
    agents, out = set(registry.load().agents), []
    for _ in range(a.tries):
        ans = await models.complete(system=knowledge.DREAM_SYSTEM, user=json.dumps(given), model=PROPOSER, effort="low", max_tokens=1200,
                                    purpose="dream:playbook", schema=knowledge.PLAYBOOK_SCHEMA)
        raw = json.loads(ans.text)
        kept, _, dropped = knowledge.check_dream(raw, given, agents=agents, names=set())
        out.append({"wrote": [x["text"] for x in raw["add"]], "kept": [x["text"] for x in kept], "dropped": dropped,
                    "cost_usd": ans.cost_usd, "tokens_out": ans.tokens_out})
    result = {"day": a.day, "seen": seen, "outcomes_given": len(given["outcomes"]), "mistakes_given": len(given["mistakes"]),
              "model": PROPOSER, "tries": out}
    Path(a.out).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    asyncio.run(main())
