"""Render each interim scenario's instruction_md from its structured brief, the way Sim Hours does.

v3 needs instruction_md present (it is a required field), and the engine refuses it when it differs from the
rendered brief (brief_render_mismatch). This script keeps the two equal, so nobody types the page by hand.

The render rules come from the engine's own authoring guide (reference_doc authoring, guide section 4,
read 23 December 2026) and the skill template templates/scenario.yaml:
  - "You are on call for {on_call_for}. It is **{now}**."
  - "{display_name} writes at {when} ({channel}): *\"{saw} {impact} {ask}\"*", with " from {team}" after the
    name when team is set; a channel slug renders as #slug, while email, phone, sms and the like render as the word
  - "Nothing has paged. " when nothing_paged, then goal (or the default sentence), the evidence line and,
    with a deadline, "Before {deadline}, submit one finding (...)"
  - "Some actions are risky. They will run if you choose them, and they count."

    python scripts/simhours_brief.py          write instruction_md into every scenario.yaml
    python scripts/simhours_brief.py --check  exit 1 if any instruction_md differs from its render
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = ROOT / "interim" / "world" / "scenarios"
WORD_CHANNELS = {"email", "phone", "sms", "call", "voicemail", "letter", "in_person", "meeting"}
DEFAULT_GOAL = "Work out what happened, stop the damage, and leave the system healthy."


def channel(slug: str) -> str:
    return slug if slug in WORD_CHANNELS else f"#{slug}"


def render(doc: dict) -> str:
    brief = doc["brief"]
    if brief["template"] != "stakeholder-report":
        raise SystemExit(f"{doc['id']}: only stakeholder-report is rendered here, not {brief['template']}")
    f = brief["fields"]
    people = {p["id"]: p for p in doc["personas"]}
    who = people[f["reporter"]]["display_name"]
    if f.get("team"):
        who = f"{who} from {f['team']}"
    said = " ".join(str(f[k]).strip() for k in ("saw", "impact", "ask"))
    close = ("Nothing has paged. " if f.get("nothing_paged") else "") + str(f.get("goal") or DEFAULT_GOAL).strip()
    close += " Every claim needs cited evidence."
    if f.get("deadline"):
        close += (
            f" Before {f['deadline']}, submit one finding (the component and the mechanism you believe caused this)"
            " and say how confident you are."
        )
    paras = [
        f"You are on call for {f['on_call_for']}. It is **{f['now']}**.",
        f'{who} writes at {f["when"]} ({channel(f["channel"])}): *"{said}"*',
        close,
        "Some actions are risky. They will run if you choose them, and they count.",
    ]
    return "\n\n".join(paras) + "\n"


def replace_block(text: str, rendered: str) -> str:
    """Swap the top-level instruction_md value for a literal block, leaving every other byte alone."""
    lines = text.splitlines(keepends=True)
    start = next(i for i, line in enumerate(lines) if line.startswith("instruction_md:"))
    end = start + 1
    while end < len(lines) and (lines[end].startswith((" ", "\t")) or not lines[end].strip()):
        end += 1
    body = "".join(f"  {line}\n" if line else "\n" for line in rendered.rstrip("\n").split("\n"))
    return "".join(lines[:start]) + "instruction_md: |\n" + body + "".join(lines[end:])


def main() -> int:
    check = "--check" in sys.argv
    bad = 0
    for path in sorted(SCENARIOS.glob("*/scenario.yaml")):
        text = path.read_text(encoding="utf-8")
        doc = yaml.safe_load(text)
        want = render(doc)
        if doc.get("instruction_md") == want:
            print(f"ok   {doc['id']}")
            continue
        if check:
            bad += 1
            print(f"DIFF {doc['id']}: instruction_md differs from the rendered brief (run without --check)")
            continue
        new = replace_block(text, want)
        if yaml.safe_load(new) != {**doc, "instruction_md": want}:
            raise SystemExit(f"{doc['id']}: rewriting instruction_md changed something else; nothing written")
        path.write_text(new, encoding="utf-8")
        print(f"fix  {doc['id']}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
