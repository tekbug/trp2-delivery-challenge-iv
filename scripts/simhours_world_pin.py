"""Keep every interim scenario's world_ref in step with world.yaml.

Each scenario.public.v3 pins world_ref {id, version, world_hash}. The engine computes world_hash over the
resolved world (not the file), so it cannot be made offline: after a world change, Check world-only.zip in
Sim Hours (or read the world_pin_mismatch it reports) and pass the hash it gives.

    python scripts/simhours_world_pin.py sha256:<64 hex>   set id, version (from world.yaml) and world_hash
    python scripts/simhours_world_pin.py --check           exit 1 if any id or version differs from world.yaml
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
WORLD = ROOT / "interim" / "world" / "world.yaml"
SCENARIOS = ROOT / "interim" / "world" / "scenarios"
HASH = re.compile(r"^sha256:[0-9a-f]{64}$")


def main() -> int:
    world = yaml.safe_load(WORLD.read_text(encoding="utf-8"))
    args = sys.argv[1:]
    new_hash = next((a for a in args if a != "--check"), None)
    if new_hash is not None and not HASH.match(new_hash):
        raise SystemExit("expected sha256:<64 lowercase hex>")
    bad = 0
    for path in sorted(SCENARIOS.glob("*/scenario.yaml")):
        text = path.read_text(encoding="utf-8")
        ref = yaml.safe_load(text)["world_ref"]
        if new_hash is None:
            ok = ref["id"] == world["id"] and str(ref["version"]) == str(world["version"])
            bad += not ok
            state = "ok  " if ok else "DIFF"
            print(f"{state} {path.parent.name}: pins {ref['id']}@{ref['version']} {ref['world_hash'][:19]}…")
            continue
        block = (
            f"world_ref:\n  id: {world['id']}\n  version: {world['version']}\n  world_hash: {new_hash}\n"
        )
        text = re.sub(r"^world_ref:\n(?:  .*\n){3}", block, text, count=1, flags=re.M)
        path.write_text(text, encoding="utf-8")
        print(f"pin  {path.parent.name}: {world['id']}@{world['version']} {new_hash[:19]}…")
    if bad:
        print(f"world.yaml is {world['id']}@{world['version']}: re-pin with the hash Sim Hours gives for it")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
