"""Build BUNDLE.md for the Gemini review of Part B step 3 (learning inside a run): the contract, the diff it added, and the whole of
the files it touches, so a reviewer can follow every caller.

Absolute local paths are replaced by <workspace>, so no user name leaves the machine. Run from the repository root:
    python research/gemini-review/step3/make_bundle.py
"""
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BASE, HEAD = "caf3996", "graded-run-serving-v2"  # the commit before step 3, and the serving tag with it
WHOLE = ["kernel/knowledge.py", "kernel/operator.py", "kernel/agents.py", "kernel/state.py", "kernel/learning.py", "kernel/policy.py",
         "kernel/models.py", "kernel/base/runtime.py", "kernel/improve/cases.py", "kernel/improve/cycle.py", "kernel/__main__.py",
         "tests/test_knowledge.py"]
LOCAL = re.compile(r"/Users/[^/\s]+/Documents/codebase/trp/")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout


def main() -> None:
    u25 = next(l for l in (REPO / "planning/DESIGN.md").read_text(encoding="utf-8").splitlines() if l.startswith("- **U25 "))
    parts = ["# BUNDLE for the Gemini review of step 3\n\nEach part starts with a line `===== FILE: <path> =====`.\n",
             f"\n===== FILE: research/gemini-review/step3/CONTRACT.md =====\n\n{(HERE / 'CONTRACT.md').read_text(encoding='utf-8')}",
             f"\n===== FILE: planning/DESIGN.md (decision U25 only) =====\n\n{u25}\n",
             f"\n===== FILE: the diff {BASE}..{HEAD} (kernel, tests, twin) =====\n\n```diff\n"
             f"{git('diff', BASE, HEAD, '--', 'kernel', 'tests', 'twin')}```\n"]
    for name in WHOLE:
        parts.append(f"\n===== FILE: {name} (whole, at {HEAD}) =====\n\n```python\n{git('show', f'{HEAD}:{name}')}```\n")
    body = LOCAL.sub("<workspace>/", "".join(parts))
    assert not LOCAL.search(body), "a local path is still in the bundle"
    out = HERE / "BUNDLE.md"
    out.write_text(body, encoding="utf-8")
    print(f"{out.relative_to(REPO)}: the diff and {len(WHOLE)} whole files, {len(body):,} characters")


if __name__ == "__main__":
    main()
