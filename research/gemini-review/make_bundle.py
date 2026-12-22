"""Build BUNDLE.md for the Gemini review: CLAIMS.md, the contract, the paper, the research notes, E001 and the latest reviews.

Absolute local paths are replaced by <workspace>, so no user name leaves the machine. Run from anywhere:
    python research/gemini-review/make_bundle.py
"""
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
FILES = [
    "research/gemini-review/CLAIMS.md",
    "research/doubt/contract.md",
    "research/rsi-architecture-synthesis.md",
    "research/rsi-self-modifying-systems.md",
    "research/rsi-learning-without-weights.md",
    "research/rsi-safety-and-gating.md",
    "research/harness-amp-and-coding-agents.md",
    "research/agent-platforms-registries-memory.md",
    "research/inner-loop-adaptation-and-environment.md",
    "research/operator-control-and-durability.md",
    "research/adaptive-ai-adaption-labs.md",
    "research/live-learning-while-serving.md",
    "research/live-online-learning.md",
    "research/live-continuous-delivery.md",
    "research/week2-self-repair-baseline.md",
    "research/sim-hours-contracts.md",
    "experiments/E001-gate-statistics/run.py",
    "experiments/E001-gate-statistics/result.json",
    "research/doubt/c11-arithmetic.py",
    "research/doubt/c11-arithmetic.txt",
    "research/doubt/reconcile-c11.md",
    "research/doubt/reconcile-c11v2.md",
    "research/doubt/reconcile-c12v2.md",
    "research/doubt/reconcile-c13v2.md",
    "research/doubt/reconcile-c14v2.md",
    "research/doubt/reconcile-c15.md",
]
LOCAL = re.compile(r"/Users/[^/\s]+/Documents/codebase/trp/")


def main() -> None:
    parts = ["# BUNDLE for the Gemini review\n\nEach file starts with a line `===== FILE: <path> =====`.\n"]
    for name in FILES:
        text = LOCAL.sub("<workspace>/", (REPO / name).read_text(encoding="utf-8"))
        parts.append(f"\n===== FILE: {name} =====\n\n{text}")
    out = HERE / "BUNDLE.md"
    out.write_text("".join(parts), encoding="utf-8")
    body = out.read_text(encoding="utf-8")
    assert not LOCAL.search(body), "a local path is still in the bundle"
    print(f"{out.relative_to(REPO)}: {len(FILES)} files, {len(body):,} characters")


if __name__ == "__main__":
    main()
