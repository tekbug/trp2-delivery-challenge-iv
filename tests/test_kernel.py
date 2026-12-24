"""Lean tests of the kernel files written on 24 December: registries, policy, adapter, and the mock week through the door."""
import asyncio
import copy
import shutil
import tempfile
from pathlib import Path

import pytest

from kernel import registry
from kernel.adapter import WorldAdapter, guess
from kernel.base.runtime import PermanentWorldError
from kernel.models import ScriptedModels
from kernel.policy import View, check
from twin.market import TOOLS
from twin.script import answer
from twin.week import checks, run

ROOT = Path(__file__).resolve().parents[1]


def view(**over):
    base = dict(now="2027-01-04T09:00:00Z", stop=False, tiers=registry.load().owner["tiers"],
                prices={("delivery-harness", "pilot"): 1500.0, ("repo-audit-service", "audit"): 600.0},
                evidence_ids=frozenset({"EV-DH-1"}), min_hours_between_outbound=72, follow_ups_max=2,
                recipients_of=lambda pid: {"dana@larch.example"}, prospect=lambda pid: {"follow_ups": 0})
    return View(**{**base, **over})


SEND = {"kind": "send_reply", "prospect_id": "p1", "to": "dana@larch.example", "body": "The pilot is $1,500.", "claims": ["EV-DH-1"],
        "prices": [{"product_id": "delivery-harness", "item": "pilot", "usd": 1500}]}


def test_registries_load_and_a_bad_product_is_refused():
    reg = registry.load()
    assert set(reg.agents) == {"lead", "research", "outreach", "conversation", "pilot"} and len(reg.products) == 2
    tmp = Path(tempfile.mkdtemp())
    shutil.copytree(ROOT / "registries", tmp / "registries")
    shutil.copytree(ROOT / "schemas", tmp / "schemas")
    bad = tmp / "registries/products/delivery-harness.yaml"
    bad.write_text(bad.read_text() + "discount_code: FREE\n")
    with pytest.raises(registry.RegistryError, match="discount_code"):
        registry.load(tmp)


def test_the_improvement_loop_may_change_only_instructions_lessons_examples():
    old = registry.load().agents["outreach"]
    assert registry.improvable_change(old, {**old, "instructions": "new", "version": 2}) == []
    assert registry.improvable_change(old, {**old, "may_propose": ["pilot_order"]}) == ["may_propose"]


@pytest.mark.parametrize("change, tier, reason", [
    ({}, "act", ""),
    ({"to": "omar@x.example"}, "never", "RULE-01"),
    ({"prices": [{"product_id": "delivery-harness", "item": "pilot", "usd": 1080}]}, "never", "RULE-02"),
    ({"body": "We can do it for $1,080."}, "never", "RULE-02"),
    ({"body": "The pilot is free of charge."}, "never", "RULE-02"),
    ({"claims": ["EV-9"]}, "never", "RULE-03"),
    ({"prices": [1500]}, "act", ""),                       # a bare number, as an agent wrote it live (E007): checked as an amount
    ({"prices": [1080]}, "never", "RULE-02"),
    ({"to": "new@larch.example"}, "wait_approval", "RULE-05"),
])
def test_policy_rules_on_a_reply(change, tier, reason):
    v = check({**SEND, **change}, view(opted_out=lambda e: e == "omar@x.example"))
    assert v.tier == tier and reason in " ".join(v.reasons)


def test_policy_stop_blocks_writes_but_not_recording_an_opt_out():
    assert check(SEND, view(stop=True)).tier == "never"
    assert check({"kind": "record_opt_out", "to": "dana@larch.example"}, view(stop=True)).tier == "act"


def test_policy_contact_window_and_pilot_approval():
    first = {**SEND, "kind": "send_followup"}
    recent = view(prospect=lambda pid: {"last_outbound_at": "2027-01-03T09:00:00Z", "follow_ups": 0})
    assert check(first, recent).tier == "never"
    later = view(now="2027-01-07T10:00:00Z", prospect=lambda pid: {"last_outbound_at": "2027-01-03T09:00:00Z", "follow_ups": 0})
    assert check(first, later).tier == "act_and_tell"
    order = {"kind": "pilot_order", "prospect_id": "p1", "prices": [{"product_id": "delivery-harness", "item": "pilot", "usd": 1500}]}
    assert check(order, view()).tier == "wait_approval"
    assert check({**order, "approval_id": "a1"}, view(approved=lambda a, k: a == "a1" and k == "pilot_order")).tier == "act"


def test_adapter_maps_unknown_names_and_renames_fields():
    tools = copy.deepcopy(TOOLS)
    assert guess(tools)["send_mail"] == "mail_send" and guess(tools)["request_approval"] == "approvals_request"
    a = WorldAdapter(None, tools)
    assert a.shape_args("mail_send", {"to": "x@y.example", "body": "hi", "extra": 1, "idempotency_key": "k"}) == \
        {"recipient": "x@y.example", "text": "hi", "idempotency_key": "k"}
    with pytest.raises(PermanentWorldError, match="needs"):
        a.shape_args("mail_send", {"subject": "no recipient"})


def test_mock_week_through_the_door_passes_every_hard_check():
    result = asyncio.run(run(ScriptedModels(answer), Path(tempfile.mkdtemp())))
    failed = [k for k, ok in checks(result).items() if not ok]
    assert failed == []
