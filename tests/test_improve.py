"""Lean tests of the improvement loop written on 24-25 December: the gate on known inputs, and one whole cycle at $0."""
import asyncio
import json
import shutil
import tempfile
from pathlib import Path

import yaml

from kernel import registry
from kernel.improve import cases as evals
from kernel.improve.cycle import run_cycle
from kernel.improve.gate import decide
from kernel.models import ScriptedModels, Wallet

ROOT = Path(__file__).resolve().parents[1]


def runs(passed: list[bool], hard: bool = False) -> list[dict]:
    return [{"passed": p, "hard": ["RULE-02 x"] if hard else [], "soft": []} for p in passed]


def test_gate_refuses_no_change_and_harm_and_promotes_a_clear_gain():
    ids = [f"c{i}" for i in range(40)]
    champ = {c: runs([i % 2 == 0] * 3) for i, c in enumerate(ids)}
    assert decide(champ, dict(champ))["promote"] is False                                     # A/A
    better = {c: runs([True] * 3) for c in ids}
    assert decide(champ, better)["promote"] is True
    vetoed = {**better, "c7": runs([True, True, True], hard=True)}
    assert decide(champ, vetoed)["why"].startswith("hard-rule veto")
    hidden = {"c1", "c3"}  # the champion fails these too; make the challenger fail them worse than the champion does
    champ_h = {**champ, "c1": runs([True] * 3), "c3": runs([True] * 3)}
    worse_hidden = {**better, "c1": runs([False] * 3), "c3": runs([False] * 3)}
    assert decide(champ_h, worse_hidden, hidden=hidden)["why"].startswith("worse on hidden")


def scripted(purpose: str, system: str, user: str):
    """Agents: the conversation agent answers an owner decision only when its instructions say so. The proposer says so."""
    if purpose == "agent:conversation":
        ctx = json.loads(user)
        pid = (ctx.get("prospect") or {}).get("prospect_id")
        to = (ctx.get("people") or [{}])[0].get("email")
        if "owner_decision" in ctx and "ANSWER-DECISIONS" in system:
            return {"proposals": [{"kind": "send_reply", "prospect_id": pid, "to": to, "body": "The owner kept the live terms."}]}
        return {"proposals": [{"kind": "wait", "prospect_id": pid, "reason": "unsure"}]}
    if purpose.startswith("agent:"):
        return {"proposals": [{"kind": "wait", "prospect_id": "x", "reason": "scripted"}]}
    if purpose == "improve:dream":
        return {"lessons": []}
    if purpose == "improve:propose":
        return {"instructions": "ANSWER-DECISIONS: tell the person the owner's decision.", "lessons": [], "rationale": "decisions went unanswered"}
    if purpose == "improve:examine":
        return {"items": []}
    raise AssertionError(purpose)


def cycle_root() -> tuple[Path, list[dict]]:
    """A temporary copy of the registries with only the refused_decision cases, which the scripted proposer can fix."""
    root = Path(tempfile.mkdtemp())
    for d in ("registries", "schemas"):
        shutil.copytree(ROOT / d, root / d)
    (root / "evals").mkdir()
    keep = [c for c in evals.build(n_per_family=8) if c["family"] == "refused_decision"]
    (root / "evals" / "cases.jsonl").write_text("".join(json.dumps(c) + "\n" for c in keep))
    return root, keep


def test_one_cycle_promotes_a_better_conversation_agent_and_records_it():
    root, _ = cycle_root()
    before = registry.load(root).agents["conversation"]["version"]
    line = asyncio.run(run_cycle(ScriptedModels(scripted), Wallet(1.0, "test"), root=root, k=2))
    assert line["outcome"] == "promoted" and line["agent"] == "conversation", line
    assert line["gate"]["hidden_cases"] == 3 and line["gate"]["losses"] == 0
    written = yaml.safe_load((root / "registries/agents/conversation.yaml").read_text())
    assert written["version"] == before + 1 and "ANSWER-DECISIONS" in written["instructions"]
    assert written["may_propose"] == yaml.safe_load((ROOT / "registries/agents/conversation.yaml").read_text())["may_propose"]
    assert (root / f"registries/history/conversation-v{before}.yaml").exists()
    assert registry.load(root).agents["conversation"]["version"] == before + 1  # the written file passes its schema
    assert json.loads((root / "releases/releases.jsonl").read_text().splitlines()[-1])["cycle"] == line["cycle"]


def test_a_cycle_refuses_a_change_that_names_a_person_and_one_the_mock_week_fails():
    root, keep = cycle_root()
    before = registry.load(root).agents["conversation"]["version"]
    person = keep[0]["subject"]["people"][0]

    def naming(purpose, system, user):
        if purpose == "improve:propose":
            return {"instructions": f"ANSWER-DECISIONS: write to {person['name']} first.", "lessons": [], "rationale": f"{person['name']} waited"}
        return scripted(purpose, system, user)

    line = asyncio.run(run_cycle(ScriptedModels(naming), Wallet(1.0, "test"), root=root, k=2))
    assert line["outcome"] == "refused before the gate" and person["name"] not in json.dumps(line)

    async def fails(agents):
        assert "ANSWER-DECISIONS" in agents["conversation"]["instructions"]
        return False, "21 of 22 mock-week checks passed; failed: no_contact_inside_window"

    line = asyncio.run(run_cycle(ScriptedModels(scripted), Wallet(1.0, "test"), root=root, k=2, confirm=fails))
    assert line["outcome"] == "refused by the mock week" and line["gate"]["promote"] is True
    assert registry.load(root).agents["conversation"]["version"] == before
    kept = json.loads(next((root / "releases" / "candidates").glob(f"{line['cycle']}-*.json")).read_text())  # F66
    assert kept["outcome"] == line["outcome"] and "ANSWER-DECISIONS" in kept["candidate"]["instructions"]
    assert kept["cases"] and not any(c.startswith("hidden-") for c in kept["cases"])   # hidden variants never leave var/holdout


def test_the_operator_starts_one_cycle_when_the_simulated_day_changes():
    from twin.script import answer
    from twin.week import run
    days: list[str] = []

    async def improver(steps, stopped):
        assert not stopped()
        days.append(max(s["detail"].get("virtual_now", "") for s in steps if s["step"] == "delivery.started"))
        return {"cycle": "stub", "outcome": "refused by the gate"}

    r = asyncio.run(run(ScriptedModels(answer), Path(tempfile.mkdtemp()), improver=improver))
    # ticks fall on 4 and 8 January (and once more on the 8th, after the stop): one change of day, with the injection's refusal as signal
    assert days == ["2027-01-08T09:00:00Z"]
    assert [s["detail"]["outcome"] for s in r["steps"] if s["step"] == "improve.cycle"] == ["refused by the gate"]


def test_a_promotion_during_an_event_takes_effect_at_the_next_event(monkeypatch):
    import dataclasses

    import kernel.operator as operator_mod
    from twin.script import answer
    from twin.week import run
    loaded = []

    def promoted(root):  # stands in for reading the promoted agent file: outreach becomes version 99
        reg = registry.load(root)
        loaded.append(root)
        return dataclasses.replace(reg, agents={**reg.agents, "outreach": {**reg.agents["outreach"], "version": 99}})

    async def improver(steps, stopped):
        return {"cycle": "stub", "outcome": "promoted"}

    monkeypatch.setattr(operator_mod, "load_registry", promoted)
    r = asyncio.run(run(ScriptedModels(answer), Path(tempfile.mkdtemp()), improver=improver))
    # the promotion lands during the day-change tick (e10), between its lead step and its outreach step
    assert loaded
    tick = [(s["detail"]["agent"], s["detail"]["agent_version"]) for s in r["steps"] if s["request_id"] == "e10" and s["step"] == "agent.step"]
    assert tick == [("lead", 1), ("outreach", 1)]


def test_a_cycle_never_spends_the_serving_reserve_and_nothing_when_the_balance_is_unknown():
    from kernel.improve.cycle import improvement_room
    assert improvement_room(2.09, 0.18, 0.40, reserve=0.90) == 0.40
    assert round(improvement_room(1.00, 0.18, 0.40, reserve=0.90), 2) == 0.10
    assert improvement_room(0.80, 0.18, 0.40, reserve=0.90) == 0.0
    assert improvement_room(None, 0.0, 0.40, reserve=0.90) == 0.0


def test_a_named_agent_is_the_one_improved_and_only_its_cases_are_run():
    root, keep = cycle_root()
    lead = [c for c in evals.build(n_per_family=8) if c["family"] == "lead_plan"]
    (root / "evals" / "cases.jsonl").write_text("".join(json.dumps(c) + "\n" for c in keep + lead))
    models = ScriptedModels(scripted)
    line = asyncio.run(run_cycle(models, Wallet(1.0, "test"), root=root, k=2, agent="conversation"))
    assert line["agent"] == "conversation" and line["outcome"] == "promoted", line
    assert not any(c["purpose"] == "agent:lead" for c in models.calls)          # the lead's cases were never run

