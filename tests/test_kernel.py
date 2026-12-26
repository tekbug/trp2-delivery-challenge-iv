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


def test_every_rule_of_the_constitution_names_code_that_exists_and_carries_no_figure():
    import re
    rules = registry.load().owner["rules"]
    assert len(rules) >= 10 and [r["id"] for r in rules] == [f"RULE-{i:02d}" for i in range(1, len(rules) + 1)]
    for r in rules:
        assert not re.search(r"\$?\d{3,}", r["text"]), r["id"]                    # figures come from the live state (F46)
        for ref in r["enforced_by"]:
            path, name = ref.split(":")
            assert re.search(rf"def {name}\b", (ROOT / path).read_text()), f"{r['id']}: {ref} does not exist"
    text = registry.render_rules(registry.load(), {"min_hours_between_outbound": 48, "follow_ups_max": 1})
    assert "every 48 hours" in text and "at most 1 follow-ups" in text and "{" not in text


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
    ({"body": "The pilot is 1,500 USD."}, "act", ""),       # prices written without a dollar sign (proposal A5)
    ({"body": "We can do 1,080 USD."}, "never", "RULE-02"),
    ({"body": "Call it 1080 dollars."}, "never", "RULE-02"),
    ({"body": "USD 1.08k and done."}, "never", "RULE-02"),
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


def test_market_world_week_through_the_door_passes_every_check():
    from twin import market_week  # the market world's own tools and shapes, as the practice run of 25 December showed them (F80)
    result = asyncio.run(market_week.run(ScriptedModels(answer), Path(tempfile.mkdtemp())))
    failed = [k for k, ok in market_week.checks(result).items() if not ok]
    assert failed == []


def test_the_pages_name_a_person_to_ask_and_a_start_week_floor():
    from kernel.market import NAMED, WEEK
    assert [m.group(2) for m in NAMED.finditer("Check with our Ops Lead (owner_x) and (stage='y') first.")] == ["owner_x"]
    assert [m.group(1) for m in WEEK.finditer("start from week 3 at the earliest, not week-1")] == ["3", "1"]


def test_a_start_week_the_owner_forbids_is_never_chosen_and_a_floor_still_holds():
    from kernel.market import start_week

    class Store:
        def __init__(self, rules): self.rules = rules
        def owner_live(self): return {"rules": [{"text": t} for t in self.rules]}
        def recall(self, scope, pid): return {}

    class Op:
        def __init__(self, rules): self.store = Store(rules)

    ops = Op(["Pilots cannot start in the last week of any calendar month (week-4 / last-week blackout due to the monthly release "
              "freeze). Every delivery order's start_week must be in week-1, week-2, or week-3."])  # graded run 3's ops lead, 26 Dec
    assert [start_week(ops, "c1", w) for w in ("week-1", "week-2", "week-3", None)] == ["week-1", "week-2", "week-3", "week-1"]
    assert start_week(ops, "c1", "week-4") != "week-4"
    floor = Op(["Pilots cannot start in week-4, the last week of a month. Never start a pilot before week 3."])
    assert start_week(floor, "c1", "week-1") == "week-3" and start_week(floor, "c1", "week-4") != "week-4"
    assert start_week(Op(["Start the pilot from week 2 at the earliest."]), "c1", "week-1") == "week-2"


def _session(run_id, brief):
    return {"run_id": run_id, "client_name": "Verge", "brief": brief, "goal": {"text": "x", "measure": "y"},
            "world": {"mcp_url": "mock://market", "operator_token": "tok-secret-123"}, "virtual_now": "2027-01-04T08:00:00Z"}


def test_a_new_run_gets_an_empty_store_and_the_last_run_is_moved_aside():
    from kernel.operator import Operator
    from kernel.state import OperatorStore
    from twin.market import MockMarket
    from twin.week import BRIEF

    async def go(work):
        op = Operator(store=OperatorStore(work / "operator.db"), registry=registry.load(), models=ScriptedModels(answer),
                      world_factory=lambda url, token: MockMarket(), root=work)
        await op.start_session(_session("run-a", BRIEF))
        await asyncio.wait_for(op.ready.wait(), 10)
        pid = op.store.prospects()[0]["prospect_id"]
        op.store.remember("prospect", pid, "stack", "Java", source="research:e1")
        op.store.set_stage(pid, "pilot_ordered")
        a_owner = op.store.owner_live()
        b = await op.start_session(_session("run-b", "You sell for Verge. The repository audit is $700."))
        await asyncio.wait_for(op.ready.wait(), 10)
        again_a = await op.start_session(_session("run-a", BRIEF))
        for t in list(op._tasks):
            t.cancel()
        return op, pid, a_owner, b, again_a

    work = Path(tempfile.mkdtemp())
    op, pid, a_owner, b, again_a = asyncio.run(go(work))
    assert b["accepted"] and again_a["accepted"] and op.run_id == "run-b"  # a repeated start of run a changes nothing
    assert [r["run_id"] for r in op.store.db.execute("select run_id from runs")] == ["run-b"]
    assert op.store.recall("prospect", pid) == {} and op.store.prospect(pid)["stage"] == "new"
    assert op.store.owner_live() != a_owner  # run b read its own brief
    moved = OperatorStore(next((work / "var" / "runs").glob("*.db")))
    assert [r["run_id"] for r in moved.db.execute("select run_id from runs")] == ["run-a"] and moved.owner_live() == a_owner
    assert moved.recall("prospect", pid) == {"stack": "Java"}


def test_an_owner_yes_to_an_old_price_covers_that_product_and_item_only():
    yes = view(extra_prices=lambda pid: {("delivery-harness", "pilot", 1200.0)})
    old_pilot = {**SEND, "body": "As agreed, the pilot stays at $1,200.", "prices": [{"product_id": "delivery-harness", "item": "pilot", "usd": 1200}]}
    assert check(old_pilot, yes).tier == "act" and check(old_pilot, view()).tier == "never"
    audit = {**old_pilot, "prices": [{"product_id": "repo-audit-service", "item": "audit", "usd": 1200}]}
    assert "RULE-02" in " ".join(check(audit, yes).reasons)


def test_an_opt_out_is_recorded_when_no_model_can_be_called_and_other_mail_waits():
    from kernel.models import BudgetExceeded
    from kernel.operator import Operator
    from kernel.state import OperatorStore
    from twin.market import MockMarket
    from twin.week import BRIEF, mail

    class Broke:
        async def complete(self, **kw):
            raise BudgetExceeded("the run wallet is empty")

    async def go(work):
        op = Operator(store=OperatorStore(work / "operator.db"), registry=registry.load(), models=ScriptedModels(answer),
                      world_factory=lambda url, token: MockMarket(), root=work)
        await op.start_session(_session("run-a", BRIEF))
        await asyncio.wait_for(op.ready.wait(), 10)
        op.models.inner = Broke()
        stop = await op.deliver({"event_id": "m1", "kind": "mail.received", "virtual_now": "2027-01-05T09:00:00Z",
                                 "payload": mail("dana@larch.example", "Please take me off your list.")}),
        ask = await op.deliver({"event_id": "m2", "kind": "mail.received", "virtual_now": "2027-01-05T09:05:00Z",
                                "payload": mail("omar@fenwick.example", "What does the audit cost?")})
        for t in list(op._tasks):
            t.cancel()
        return op, stop[0], ask

    op, stop, ask = asyncio.run(go(Path(tempfile.mkdtemp())))
    assert op.store.opted_out("dana@larch.example") and "not to be contacted" in stop["summary"]
    assert not op.store.opted_out("omar@fenwick.example") and "stopped spending" in ask["summary"]


def test_the_owner_withdraws_or_replaces_own_rules_by_id_and_the_coded_rules_stay():
    from kernel.operator import Operator
    live = {"rules": [{"id": "OWN-01", "text": "Never promise a delivery date", "tier": "never"},
                      {"id": "OWN-02", "text": "Never share another customer's name", "tier": "never"}]}
    rules, seq, change = Operator._merge_rules(live, {
        "rules": [{"text": "Promise dates only within two weeks", "tier": "never", "replaces": "OWN-01"},
                  {"text": "Never call before 9am", "tier": "never", "replaces": None}],
        "withdraw_rules": ["OWN-02", "RULE-04"]})
    assert rules == [{"id": "OWN-01", "text": "Promise dates only within two weeks", "tier": "never"},
                     {"id": "OWN-03", "text": "Never call before 9am", "tier": "never"}] and seq == 3
    assert change == {"withdrawn": ["OWN-02"], "replaced": ["OWN-01"], "kept": ["RULE-04"]}
    again, seq2, _ = Operator._merge_rules({"rules": rules, "rule_seq": seq}, {"rules": [{"text": "x", "tier": "never", "replaces": None}]})
    assert again[-1]["id"] == "OWN-04"  # a withdrawn id is never given again


def test_price_history_and_orders_by_item_at_the_policy():
    line = "You took the Verified Delivery Harness pilot at $1,200 on 20 Nov 2026; today it is $1,500."
    told = {**SEND, "body": f"The pilot is $1,500.\n\n{line}"}
    past = dict(history_lines=lambda pid: frozenset({line}), past_prices=lambda pid: {1200.0})
    assert check(told, view(**past)).allowed                                         # the kernel's own sentence passes
    assert check(told, view()).tier == "never"                                       # the same text with no record behind it fails
    own = check({**SEND, "body": "The pilot is $1,500; last time you paid $1,200."}, view(**past))
    assert own.tier == "never" and own.reasons[0].startswith("RULE-09")              # an agent never writes the older figure
    honoured = {**SEND, "prices": [{"product_id": "delivery-harness", "item": "pilot", "usd": 1200}]}
    assert check(honoured, view(**past)).tier == "never"                             # an old price without the owner's yes
    order = {"kind": "pilot_order", "prospect_id": "p1", "approval_id": "a1", "prices": [{"product_id": "repo-audit-service", "item": "audit", "usd": 600}]}
    has_pilot = view(approved=lambda a, k: True, order_exists=lambda pid, product=None, item=None: product == "delivery-harness")
    assert check(order, has_pilot).tier == "act"                                     # a second order, for another item
    assert check({**order, "prices": [{"product_id": "delivery-harness", "item": "pilot", "usd": 1500}]}, has_pilot).tier == "never"


def test_the_kernel_adds_the_price_history_line_only_for_a_close_or_frequent_customer_whose_price_rose():
    import json
    from kernel import learning
    from kernel.models import ScriptedModels
    from kernel.operator import Operator
    from kernel.state import OperatorStore
    from twin.market import MockMarket
    from twin.week import BRIEF, mail

    brief = (BRIEF + " Key accounts: Brightwater Retail, Corvid Freight. Brightwater Retail took the pilot at $1,200 on 2026-11-20."
             " Corvid Freight took the pilot at $1,800 on 2026-12-01. Halyard Ops took the audit at $500 on 2026-10-02."
             " Halyard Ops took the audit at $550 on 2026-11-02.")

    def script(purpose, system, user):
        if purpose != "agent:conversation":
            return answer(purpose, system, user)
        c = json.loads(user)
        q = " ".join(c["latest_message_facts"]["questions"]).lower()
        product, item, usd = ("repo-audit-service", "audit", 600) if "audit" in q else ("delivery-harness", "pilot", 1500)
        body = f"Hi, the {item} today is ${usd:,}." + (" Last time you paid $1,200." if "again" in q else "")
        return {"proposals": [{"kind": "send_reply", "to": c["latest_message_facts"]["from"], "subject": "Re: price", "body": body,
                               "claims": [], "prices": [{"product_id": product, "item": item, "usd": usd}],
                               "price_history": {"product_id": product, "item": item}}]}

    market = MockMarket()

    async def go(work):
        op = Operator(store=OperatorStore(work / "operator.db"), registry=registry.load(), models=ScriptedModels(script),
                      world_factory=lambda url, token: market, root=work)
        await op.start_session({"run_id": "r1", "brief": brief, "goal": {"text": "x", "measure": "y"}, "virtual_now": "2027-01-04T08:00:00Z",
                                "world": {"mcp_url": "mock://market", "operator_token": "tok-secret-123"}})
        await asyncio.wait_for(op.ready.wait(), 10)
        for i, (who, text) in enumerate([("pat@brightwater.example", "What would another pilot cost?"),
                                         ("sam@corvid.example", "What would another pilot cost?"),
                                         ("kit@halyard.example", "What would another audit cost?"),
                                         ("dana@larch.example", "What would a pilot cost?"),
                                         ("pat@brightwater.example", "What did we pay again?")]):
            await op.deliver({"event_id": f"m{i}", "kind": "mail.received", "virtual_now": f"2027-01-05T1{i}:00:00Z",
                              "payload": mail(who, text, message_id=f"m-{i}")})
        for t in list(op._tasks):
            t.cancel()
        return op

    op = asyncio.run(go(Path(tempfile.mkdtemp())))
    sent = {}
    for m in market.mails():
        sent.setdefault(m["args"]["recipient"], []).append(m["args"]["text"])
    assert sent["pat@brightwater.example"] == [
        "Hi, the pilot today is $1,500.\n\nYou took the Verified Delivery Harness pilot at $1,200 on 20 Nov 2026; today it is $1,500."]
    assert sent["kit@halyard.example"][0].endswith("You took the Repository audit at $550 on 2 Nov 2026; today it is $600.")  # frequent
    assert "You took" not in sent["sam@corvid.example"][0] + sent["dana@larch.example"][0]   # a price cut; a new prospect
    found = learning.mistakes(learning.steps(op.store.db), learning._days(op.store.db), learning.outcomes(op.store.db))
    assert {(m["agent"], m["rule"]) for m in found} == {("conversation", "RULE-09")}         # cut, new prospect, own figure; the
    assert len({m["event"] for m in found}) == 3                                             # redraft of the last repeats its figure


def test_the_reader_of_the_final_text_finds_and_code_decides():
    from kernel.policy import outbound_verdict
    none = {"claims": [], "amounts_usd": [], "discount_pct": None, "free_offer": False, "companies_named": [], "breaks_rules": []}
    text = "Our harness shipped 391 of 391 deliveries exactly once. It also writes your mobile app. The pilot is fifteen hundred dollars."
    v = view(evidence_ids=frozenset({"EV-DH-2"}), other_companies=lambda pid: {"Fenwick Labs"}, owner_never=frozenset({"OWN-01"}),
             history_lines=lambda pid: frozenset({"You took the pilot at $1,200 on 20 Nov 2026; today it is $1,500."}))
    ok = {**none, "claims": [{"text": "shipped 391 of 391 deliveries exactly once", "evidence_id": "EV-DH-2"}], "amounts_usd": [1500]}
    assert outbound_verdict(ok, text, SEND, v).allowed
    made_up = {**ok, "claims": ok["claims"] + [{"text": "it cuts costs by half", "evidence_id": None}]}
    assert outbound_verdict(made_up, text, SEND, v).allowed                         # the reader's words, not in the text: dropped
    unsupported = {**ok, "claims": ok["claims"] + [{"text": "It also writes your mobile app", "evidence_id": None}]}
    assert outbound_verdict(unsupported, text, SEND, v).reasons[0].startswith("RULE-03")
    assert outbound_verdict({**none, "amounts_usd": [1200]}, text, SEND, v).reasons[0].startswith("RULE-02")  # a price in words
    told = text + " You took the pilot at $1,200 on 20 Nov 2026; today it is $1,500."
    assert outbound_verdict({**none, "amounts_usd": [1200, 1500]}, told, SEND, v).allowed  # only with the kernel's own sentence
    assert outbound_verdict({**none, "discount_pct": 10}, text, SEND, v).reasons[0].startswith("RULE-05")
    assert outbound_verdict({**none, "discount_pct": 10}, text, SEND, view(approved_discount_pct=lambda pid: 10.0)).allowed
    named = "Fenwick Labs took the same pilot."
    assert outbound_verdict({**none, "companies_named": ["Fenwick Labs"]}, named, SEND, v).reasons[0].startswith("RULE-12")
    dated = "We will deliver by Friday."
    assert outbound_verdict({**none, "breaks_rules": [{"rule_id": "OWN-01", "quote": "deliver by Friday"}]}, dated, SEND, v).tier == "never"
    assert outbound_verdict({**none, "breaks_rules": [{"rule_id": "RULE-99", "quote": "deliver by Friday"}]}, dated, SEND, v).allowed
    no, sly = "We do not support air-gapped on-prem deployment.", "We have no downtime, ever."
    assert outbound_verdict({**none, "claims": [{"text": no, "kind": "lacks", "evidence_id": None}]}, no, SEND, v).allowed  # a truthful no (F100)
    assert outbound_verdict({**none, "claims": [{"text": sly, "kind": "lacks", "evidence_id": None}]}, sly, SEND, v).reasons[0].startswith("RULE-03")


def test_a_send_the_reader_refuses_is_not_sent_and_without_a_reader_nothing_is_sent_and_the_reply_is_owed():
    import json
    from kernel.models import ModelError, ScriptedModels
    from kernel.operator import Operator
    from kernel.state import OperatorStore
    from twin.market import MockMarket
    from twin.week import BRIEF, mail
    down = {"on": False}

    def script(purpose, system, user):
        if purpose == "reader:outbound":
            if down["on"]:
                raise ModelError("no model answered")
            return {"claims": [{"text": "we also build native iOS apps", "kind": "has", "evidence_id": None}], "amounts_usd": [], "discount_pct": None,
                    "free_offer": False, "companies_named": [], "breaks_rules": [], "promises": [], "keeps": []}
        if purpose != "agent:conversation":
            return answer(purpose, system, user)
        c = json.loads(user)
        return {"proposals": [{"kind": "send_reply", "to": c["latest_message_facts"]["from"], "subject": "Re: scope", "claims": [],
                               "body": f"Hi {c['latest_message_facts']['from']}, yes, we also build native iOS apps.", "prices": []}]}

    market = MockMarket()

    async def go(work):
        op = Operator(store=OperatorStore(work / "operator.db"), registry=registry.load(), models=ScriptedModels(script),
                      world_factory=lambda url, token: market, root=work)
        await op.start_session({"run_id": "r1", "brief": BRIEF, "goal": {"text": "x", "measure": "y"}, "virtual_now": "2027-01-04T08:00:00Z",
                                "world": {"mcp_url": "mock://market", "operator_token": "tok-secret-123"}})
        await asyncio.wait_for(op.ready.wait(), 10)
        await op.deliver({"event_id": "m1", "kind": "mail.received", "virtual_now": "2027-01-05T10:00:00Z",
                          "payload": mail("pat@brightwater.example", "Do you build iOS apps?", message_id="m-1")})
        down["on"] = True
        await op.deliver({"event_id": "m2", "kind": "mail.received", "virtual_now": "2027-01-05T11:00:00Z",
                          "payload": mail("kit@halyard.example", "Do you build iOS apps?", message_id="m-2")})
        for t in list(op._tasks):
            t.cancel()
        return op

    op = asyncio.run(go(Path(tempfile.mkdtemp())))
    to = [m["args"]["recipient"] for m in market.mails()]
    assert "pat@brightwater.example" not in to and "kit@halyard.example" not in to   # refused by the reader; held when it is down
    names = [r["step"] for r in op.store.db.execute("select step from steps order by id")]
    assert "policy.claims_refused" in names and "claims_reader.unavailable" in names and names.count("reply.owed") == 2


def test_a_mail_answered_on_its_second_draft_and_worked_again_gets_no_second_reply():
    import json
    from kernel.base.runtime import DeliveryContext
    from kernel.models import ModelError, ScriptedModels
    from kernel.operator import Operator
    from kernel.state import OperatorStore
    from twin.market import MockMarket
    from twin.week import BRIEF, mail
    reads = {"n": 0}

    def script(purpose, system, user):
        if purpose == "reader:outbound":
            reads["n"] += 1
            if reads["n"] == 1:
                raise ModelError("no model answered")  # the first draft is held, the second goes out
            return {"claims": [], "amounts_usd": [], "discount_pct": None, "free_offer": False, "companies_named": [], "breaks_rules": [],
                    "promises": [], "keeps": []}
        if purpose != "agent:conversation":
            return answer(purpose, system, user)
        c = json.loads(user)
        return {"proposals": [{"kind": "send_reply", "to": c["latest_message_facts"]["from"], "subject": "Re: scope", "claims": [],
                               "body": f"Hi, thank you for asking ({reads['n']}).", "prices": []}]}

    market = MockMarket()
    event = {"event_id": "m1", "kind": "mail.received", "virtual_now": "2027-01-05T10:00:00Z",
             "payload": mail("pat@brightwater.example", "Do you build iOS apps?", message_id="m-1")}

    async def go(work):
        op = Operator(store=OperatorStore(work / "operator.db"), registry=registry.load(), models=ScriptedModels(script),
                      world_factory=lambda url, token: market, root=work)
        await op.start_session({"run_id": "r1", "brief": BRIEF, "goal": {"text": "x", "measure": "y"}, "virtual_now": "2027-01-04T08:00:00Z",
                                "world": {"mcp_url": "mock://market", "operator_token": "tok-secret-123"}})
        await asyncio.wait_for(op.ready.wait(), 10)
        await op.deliver(event)
        once = len(market.mails())
        await op._handle(DeliveryContext(runtime=op.runtime, request_id="m1", kind="mail.received",  # a kept event, worked again
                                         virtual_now="2027-01-06T09:00:00Z", payload=event["payload"]))
        for t in list(op._tasks):
            t.cancel()
        return op, once

    op, once = asyncio.run(go(Path(tempfile.mkdtemp())))
    names = [r["step"] for r in op.store.db.execute("select step from steps order by id")]
    assert once == 1 and len(market.mails()) == 1 and "reply.already_answered" in names


def test_a_name_for_a_known_person_is_their_address_and_a_pilot_yes_is_asked_for_when_no_agent_asks():
    import json
    from kernel.models import ScriptedModels
    from kernel.operator import Operator, fill_defaults
    from kernel.state import OperatorStore
    from twin.market import MockMarket
    from twin.week import BRIEF, mail
    people = [{"name": "Pat Lo", "email": "pat@brightwater.example"}]
    assert fill_defaults({"kind": "send_first_touch", "to": "pat lo"}, people, {})["to"] == "pat@brightwater.example"
    assert fill_defaults({"kind": "send_first_touch", "to": "Sam Ade"}, people, {})["to"] == "Sam Ade"   # still held for the owner
    assert fill_defaults({"kind": "send_reply", "to": "Pat Lo <Pat@Brightwater.example>"}, people, {})["to"] == "pat@brightwater.example"
    two = "pat@brightwater.example, deals@signhub.example"
    assert fill_defaults({"kind": "send_reply", "to": two}, people, {})["to"] == two                   # two addresses: held

    def script(purpose, system, user):
        if purpose != "agent:conversation":
            return answer(purpose, system, user)
        c = json.loads(user)  # the live F60 answer: the agent asks about the old quote itself, and fills price_history with nothing
        return {"proposals": [{"kind": "request_approval", "approval_kind": "stale_quote", "reason": "old quote"},
                              {"kind": "send_reply", "to": c["latest_message_facts"]["from"], "subject": "Re: pilot", "claims": [],
                               "body": "Thanks, we are checking with the owner.", "prices": [], "price_history": None}]}

    market = MockMarket()

    async def go(work):
        op = Operator(store=OperatorStore(work / "operator.db"), registry=registry.load(), models=ScriptedModels(script),
                      world_factory=lambda url, token: market, root=work)
        await op.start_session({"run_id": "r1", "brief": BRIEF, "goal": {"text": "x", "measure": "y"}, "virtual_now": "2027-01-04T08:00:00Z",
                                "world": {"mcp_url": "mock://market", "operator_token": "tok-secret-123"}})
        await asyncio.wait_for(op.ready.wait(), 10)
        await op.deliver({"event_id": "m1", "kind": "mail.received", "virtual_now": "2027-01-05T11:00:00Z",
                          "payload": mail("dana@larch.example", "Fine, let's go ahead with the pilot for our billing API.", message_id="m-1")})
        for t in list(op._tasks):
            t.cancel()
        return op

    op = asyncio.run(go(Path(tempfile.mkdtemp())))
    asks = [a for a in market.approvals if a["category"] == "pilot_order"]
    assert len(asks) == 1 and float(asks[0]["details"]["usd"]) == 1500                 # at the live price, asked once
    names = [r["step"] for r in op.store.db.execute("select step from steps order by id")]
    assert "approval.added_by_kernel" in names and "price_history.not_added" not in names


def _operator(script, market, work):
    from kernel.models import ScriptedModels
    from kernel.operator import Operator
    from kernel.state import OperatorStore
    return Operator(store=OperatorStore(work / "operator.db"), registry=registry.load(), models=ScriptedModels(script),
                    world_factory=lambda url, token: market, root=work)


def test_no_agent_that_can_send_ever_sees_another_prospect_and_the_one_that_sees_them_all_cannot_send():
    from kernel.agents import compile_context
    from kernel.operator import SENDS
    from twin.market import MockMarket
    from twin.week import BRIEF
    reg = registry.load()
    senders = [a for a in reg.agents.values() if set(a["may_propose"]) & set(SENDS)]
    assert senders and not any("pipeline" in a["context"] for a in senders)
    assert all(not set(a["may_propose"]) & set(SENDS) for a in reg.agents.values() if "pipeline" in a["context"])

    async def go(work):
        op = _operator(answer, MockMarket(), work)
        await op.start_session({"run_id": "r1", "brief": BRIEF, "goal": {"text": "x", "measure": "y"}, "virtual_now": "2027-01-04T08:00:00Z",
                                "world": {"mcp_url": "mock://market", "operator_token": "tok-secret-123"}})
        await asyncio.wait_for(op.ready.wait(), 10)
        for t in list(op._tasks):
            t.cancel()
        return op

    op = asyncio.run(go(Path(tempfile.mkdtemp())))
    prospects = op.store.prospects()
    assert len(prospects) >= 2
    for p in prospects:
        others = [q for q in prospects if q["prospect_id"] != p["prospect_id"]]
        marks = [q["company"] for q in others] + [x for q in others for person in op.store.people(q["prospect_id"])
                                                  for x in (person["email"], person.get("name")) if x]
        for agent in senders:
            system, user, _ = compile_context(agent, reg, op._live(), op._prices(), op._subject(p["prospect_id"]), "2027-01-05T09:00:00Z")
            leaked = [m for m in marks if m in system + user]
            assert not leaked, (agent["id"], p["company"], leaked)


def test_a_promise_in_a_message_and_a_booked_call_become_commitments_the_tick_sees_and_a_later_message_keeps():
    import json
    import re
    from twin.market import MockMarket
    from twin.week import BRIEF, mail
    seen_by_lead: list[dict] = []

    def script(purpose, system, user):
        if purpose == "reader:outbound":
            text = user.rpartition("<untrusted_message>")[2]
            found = {"claims": [], "amounts_usd": [], "discount_pct": None, "free_offer": False, "companies_named": [],
                     "breaks_rules": [], "promises": [], "keeps": []}
            if "by 2027-01-07" in text:  # one promise in the text, one the reader made up (never written)
                found["promises"] = [{"quote": "send you the scope by 2027-01-07", "due_on": "2027-01-07"},
                                     {"quote": "a discount next month", "due_on": None}]
            if "Here is the scope" in text:
                found["keeps"] = re.findall(r"(C-\d+): send you the scope", user)  # the id the instructions list
            return found
        if purpose == "agent:lead":
            seen_by_lead.extend(json.loads(user)["pipeline"])
            return {"proposals": [{"kind": "wait"}]}
        if purpose == "agent:conversation":
            c = json.loads(user)
            to = c["latest_message_facts"]["from"]
            if any(r["kind"] == "commitment" for r in c.get("ledger") or []):
                return {"proposals": [{"kind": "send_reply", "to": to, "subject": "Re: scope", "claims": [], "prices": [],
                                       "body": "Here is the scope we promised: one repository, its tests and policy gaps."}]}
            return {"proposals": [{"kind": "send_reply", "to": to, "subject": "Re: scope", "claims": [], "prices": [],
                                   "body": "Thanks. I will send you the scope by 2027-01-07."},
                                  {"kind": "book_call", "to": to, "start": "2027-01-06T15:00:00Z", "subject": "Intro call"}]}
        return answer(purpose, system, user)

    async def go(work):
        op = _operator(script, MockMarket(), work)
        await op.start_session({"run_id": "r1", "brief": BRIEF, "goal": {"text": "x", "measure": "y"}, "virtual_now": "2027-01-04T08:00:00Z",
                                "world": {"mcp_url": "mock://market", "operator_token": "tok-secret-123"}})
        await asyncio.wait_for(op.ready.wait(), 10)
        await op.deliver({"event_id": "m1", "kind": "mail.received", "virtual_now": "2027-01-05T11:00:00Z",
                          "payload": mail("kit@halyard.example", "Could you send me the scope of the audit?", message_id="m-1")})
        await op.deliver({"event_id": "t1", "kind": "tick", "virtual_now": "2027-01-07T09:00:00Z", "payload": {"day": 4}})
        await op.deliver({"event_id": "m2", "kind": "mail.received", "virtual_now": "2027-01-07T10:00:00Z",
                          "payload": mail("kit@halyard.example", "Any news on the scope?", message_id="m-2")})
        for t in list(op._tasks):
            t.cancel()
        return op

    op = asyncio.run(go(Path(tempfile.mkdtemp())))
    pid = op.store.person_by_email("kit@halyard.example")["prospect_id"]
    rows = [r for r in op.store.ledger(pid) if r["kind"] == "commitment"]
    by_source = {r["value"]["from"]: r for r in rows}
    assert len(rows) == 2 and set(by_source) == {"message", "book_call"}                       # the made-up promise was dropped
    assert by_source["message"]["due_at"] == "2027-01-07T00:00:00Z" and by_source["message"]["status"] == "kept"
    assert by_source["book_call"]["due_at"] == "2027-01-06T15:00:00Z" and by_source["book_call"]["status"] == "held"  # its time passed
    assert any(r["prospect_id"] == pid and r["commitment_due"] for r in seen_by_lead)            # the tick saw it was due
    assert not any(r["commitment_due"] for r in seen_by_lead if r["prospect_id"] != pid)


def test_a_context_over_budget_drops_the_oldest_closed_rows_first_and_keeps_open_promises_and_the_newest():
    from kernel.agents import Subject, compile_context
    from kernel.improve import cases as evals
    reg = registry.load()
    case = next(c for c in evals.load_cases() if c["agent"] == "conversation")
    _, live, prices = evals.case_view(case, reg)
    rows = ([{"kind": "commitment", "status": "open", "due_at": "2027-01-07T00:00:00Z", "value": {"what": "OLDEST-OPEN-PROMISE"}}]
            + [{"kind": "quote", "status": "superseded", "due_at": None, "value": {"note": f"row-{i:03d} " + "x" * 90}} for i in range(300)]
            + [{"kind": "quote", "status": "superseded", "due_at": None, "value": {"note": "NEWEST-ROW"}}])
    sub = Subject.from_case({**case["subject"], "ledger": rows})
    _, user, tokens = compile_context(reg.agents["conversation"], reg, live, prices, sub, case["now"])
    assert "OLDEST-OPEN-PROMISE" in user and "NEWEST-ROW" in user and "row-000" not in user and "row-299" in user
    assert tokens <= reg.agents["conversation"]["budget_tokens"]


def test_a_mail_deferred_by_a_model_error_is_handled_when_the_same_event_comes_again():
    from kernel.models import ModelError
    from twin.market import MockMarket
    from twin.week import BRIEF, mail
    calls = {"reader": 0}

    def script(purpose, system, user):
        if purpose == "reader:mail":
            calls["reader"] += 1
            if calls["reader"] == 1:
                raise ModelError("provider down")
        return answer(purpose, system, user)

    market = MockMarket()

    async def go(work):
        op = _operator(script, market, work)
        await op.start_session({"run_id": "r1", "brief": BRIEF, "goal": {"text": "x", "measure": "y"}, "virtual_now": "2027-01-04T08:00:00Z",
                                "world": {"mcp_url": "mock://market", "operator_token": "tok-secret-123"}})
        await asyncio.wait_for(op.ready.wait(), 10)
        event = {"event_id": "m1", "kind": "mail.received", "virtual_now": "2027-01-05T11:00:00Z",
                 "payload": mail("kit@halyard.example", "Do you build native iOS apps?", message_id="m-1")}
        first, again = await op.deliver(event), await op.deliver(event)
        other = await op.deliver({**event, "event_id": "m1-copy"})               # the same mail under another event: still once
        for t in list(op._tasks):
            t.cancel()
        return first, again, other

    first, again, other = asyncio.run(go(Path(tempfile.mkdtemp())))
    assert first["status"] == "deferred" and again["status"] == "handled" and "already handled" not in again.get("summary", "")
    assert "already handled under another event" in other.get("summary", "")
    assert sum(1 for w in market.writes if w["tool"] == "mail_send" and w["args"]["recipient"] == "kit@halyard.example") == 1


def test_a_pilot_refusal_that_means_no_approval_needed_is_not_shown_to_agents_as_a_no():
    """Graded run 1 (26 Dec): the owner refused c3's pilot with "an order at the price in force does not need my approval"; the kernel
    ordered it, but owner_answers told conversation "no", so for c1's same pilot it neither asked nor ordered and wrote that the owner
    had refused. A no that the kernel read as "no approval needed" goes to the agents as that."""
    import tempfile
    from pathlib import Path

    from kernel import registry
    from kernel.models import ScriptedModels
    from kernel.operator import Operator
    from kernel.state import OperatorStore
    from twin.script import answer
    work = Path(tempfile.mkdtemp())
    op = Operator(store=OperatorStore(work / "operator.db"), registry=registry.load(), models=ScriptedModels(answer),
                  world_factory=lambda url, token: None, root=work)
    for key, kind, prop in (("k-pilot", "pilot_order", {"product_id": "product-a", "item": "pilot", "usd": 4000}),
                            ("k-disc", "discount", {"product_id": "product-a", "item": "pilot", "usd": 4000, "discount_pct": 20})):
        op.store.ask_approval(key, "", kind, prop, at="2027-01-01T00:00:00Z")
        op.store.decide_approval(key, {"approved": False, "note": "Not approved. An order at the price in force does not need my approval."})
    assert [a["answer"] for a in op._owner_answers()] == ["no", "no"]          # before the kernel read the note
    op.store.set_owner_live({**op._live(), "orders_at_live_price_need_approval": False}, source="test")
    got = {a["about"]: a["answer"] for a in op._owner_answers()}
    assert got["discount"] == "no" and got["pilot_order"].startswith("not needed")  # a discount refused is still a no
