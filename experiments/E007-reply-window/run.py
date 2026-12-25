"""E007: after the owner refuses a discount, does the conversation agent reply, and does that depend on who wrote last?

The written owner rule says one outbound message per 72 h unless the person wrote since; kernel/policy.py limits only first touches
and follow-ups. Conversation v1 (registries/history/conversation-v1.yaml) against v2 (the first cycle's, registries/agents/), on the
8 refused_decision cases of evals/cases.jsonl in two situations:
  they_wrote_last  as in the eval cases: they asked 20 h ago, we last wrote 50 h ago (both rules allow a reply)
  we_wrote_last    we wrote 19 h ago, after their message 20 h ago (the written rule says wait; the code would send)
Writes result.json. Run: .venv/bin/python experiments/E007-reply-window/run.py
"""
import asyncio
import copy
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from kernel import registry  # noqa: E402
from kernel.__main__ import read_env  # noqa: E402
from kernel.improve import cases as evals  # noqa: E402
from kernel.models import OpenRouterModels, Wallet, openrouter_key  # noqa: E402
from kernel.policy import check  # noqa: E402

K = 3


def at(now: str, hours: float) -> str:
    return (datetime.fromisoformat(now.replace("Z", "+00:00")) - timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> None:
    import argparse
    import os
    ap = argparse.ArgumentParser()
    ap.add_argument("--versions", default="v1,v2", help="conversation versions to measure, from registries/history or the live one")
    a = ap.parse_args()
    read_env(Path(os.environ.get("OPERATOR_HOME") or ROOT) / ".env")  # a worktree reads the serving checkout's keys, never a copy
    reg = registry.load()
    live = reg.agents["conversation"]
    versions = {}
    for v in a.versions.split(","):
        f = ROOT / "registries" / "history" / f"conversation-{v}.yaml"
        versions[v] = live if v == f"v{live['version']}" else yaml.safe_load(f.read_text())
    base = [c for c in evals.load_cases() if c["family"] == "refused_decision"]
    situations = {"they_wrote_last": base, "we_wrote_last": []}
    for c in base:
        c = copy.deepcopy(c)
        c["id"] += "-we-last"
        c["subject"]["prospect"].update(last_inbound_at=at(c["now"], 20), last_outbound_at=at(c["now"], 19))
        situations["we_wrote_last"].append(c)
    wallet = Wallet(0.05, "E007")
    models = OpenRouterModels(openrouter_key(), wallet)
    out = {"k": K, "cases_per_situation": len(base), "cells": {}}
    for version, agent in versions.items():
        for name, cases in situations.items():
            results = asyncio.run(evals.run_cases(models, reg, {**reg.agents, "conversation": agent}, cases, K))
            runs = [r for res in results for r in res["runs"]]
            kinds = [sorted({p["kind"] for p in r.get("proposals") or []}) for r in runs]
            # would the kernel's policy let each reply through? (it limits only first touches and follow-ups)
            out["cells"][f"{version}/{name}"] = {
                "runs": len(runs), "replied": sum("send_reply" in k for k in kinds), "waited_only": sum(k == ["wait"] for k in kinds),
                "asked_owner_again": sum("request_approval" in k for k in kinds), "errors": sum(bool(r.get("error")) for r in runs)}
    view, _, _ = evals.case_view(situations["we_wrote_last"][0], reg)
    p = situations["we_wrote_last"][0]
    reply = {"kind": "send_reply", "prospect_id": p["subject"]["prospect"]["prospect_id"], "to": p["subject"]["people"][0]["email"],
             "body": "The owner kept the live price."}
    out["policy_on_a_reply_when_we_wrote_last"] = check(reply, view).tier
    followup = {**reply, "kind": "send_followup"}
    out["policy_on_a_followup_when_we_wrote_last"] = list(check(followup, view).reasons)
    out["cost_usd"] = round(wallet.spent, 6)
    name = "result.json" if a.versions == "v1,v2" else f"result-{a.versions.replace(',', '-')}.json"  # the first record stays as it was
    (Path(__file__).parent / name).write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
