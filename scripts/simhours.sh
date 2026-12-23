#!/usr/bin/env bash
# Check the Week 3 interim world (world.v3) and its 7 scenarios (scenario.public.v3 / scenario.sealed.v3)
# offline against the Dec 23 Sim Hours v3 skill checkers, then pack the project zips for Sim Hours.
#   scripts/simhours.sh          check everything, then write dist/simhours/{world-only,verge-operator-bundle}.zip
#   scripts/simhours.sh check    check only
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORLD_SKILL_DIR="$(cd "$ROOT/.." && pwd)/.claude/skills/simhours-world-author"
SCEN_SKILL_DIR="$(cd "$ROOT/.." && pwd)/.claude/skills/simhours-scenario-author"

PY="$ROOT/.venv/bin/python"
if ! "$PY" -c "import yaml" 2>/dev/null; then
  if [ -x "$ROOT/../delivery-challenge-ii/.venv/bin/python" ]; then
    PY="$ROOT/../delivery-challenge-ii/.venv/bin/python"
  fi
fi
"$PY" -c "import yaml" 2>/dev/null || { echo "Need pyyaml in $PY"; exit 1; }

SRC="$ROOT/interim/world"
OUT="$ROOT/dist/simhours"
STAGE="$OUT/stage"
mode="${1:-pack}"

rm -rf "$STAGE"; mkdir -p "$STAGE"

echo "== world (world.v3, Dec 23 check.py)"
"$PY" -I "$WORLD_SKILL_DIR/scripts/check.py" "$SRC/world.yaml"
"$PY" -I "$ROOT/scripts/simhours_slugs.py" "$SRC/world.yaml"

world_zip="$OUT/world-only.zip"
bundle_zip="$OUT/verge-operator-bundle.zip"
if [ "$mode" = pack ]; then
  rm -f "$world_zip"
  (cd "$SRC" && zip -q -X "$world_zip" world.yaml)
  echo "== world-only: $world_zip ($(wc -c < "$world_zip" | tr -d ' ') bytes)"
fi

echo "== world pins (each scenario's world_ref names world.yaml's id and version)"
if ! "$PY" -I "$ROOT/scripts/simhours_world_pin.py" --check; then
  rm -f "$bundle_zip"
  echo "Check world-only.zip in Sim Hours, then: python scripts/simhours_world_pin.py sha256:<its world hash>"
  echo "The bundle was not built (an old one would fail on world_pin_mismatch)."
  exit 1
fi

echo "== briefs (instruction_md equals the rendered brief, or brief_render_mismatch)"
"$PY" -I "$ROOT/scripts/simhours_brief.py" --check

shopt -s nullglob
scen_dirs=("$SRC"/scenarios/*/)
if [ ${#scen_dirs[@]} -gt 0 ]; then
  for dir in "${scen_dirs[@]}"; do
    id="$(basename "$dir")"
    echo "== $id (scenario.*.v3, Dec 23 check.py)"
    grep -q "^id: $id\$" "$dir/scenario.yaml" || { echo "folder name must equal the scenario id"; exit 1; }
    mkdir -p "$STAGE/$id"
    cp "$dir"/{scenario,sealed,rubric}.yaml "$STAGE/$id/"
    cp "$SRC/world.yaml" "$STAGE/$id/world.yaml"
    "$PY" -I "$SCEN_SKILL_DIR/scripts/check.py" "$STAGE/$id"
    "$PY" -I "$ROOT/scripts/simhours_slugs.py" "$dir"/{scenario,sealed,rubric}.yaml
  done
fi

[ "$mode" = pack ] || exit 0
rm -f "$bundle_zip"
(cd "$SRC" && zip -q -X "$bundle_zip" world.yaml scenarios/*/scenario.yaml scenarios/*/sealed.yaml scenarios/*/rubric.yaml)
echo "== bundle: $bundle_zip ($(wc -c < "$bundle_zip" | tr -d ' ') bytes; the limit is 2 MiB)"
unzip -l "$bundle_zip" | sed -n '4,$p'
