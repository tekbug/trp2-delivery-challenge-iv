"""Lean tests of the learning record (proposal v3, Part B step 1): credit from outcomes, mistakes, forecasts scored."""
import asyncio
import tempfile
import time
from pathlib import Path

from kernel import learning
from kernel.models import ScriptedModels
from kernel.state import OperatorStore
from twin.script import answer
from twin.week import run


def test_outcomes_are_credited_to_the_work_that_led_to_them():
    r = asyncio.run(run(ScriptedModels(answer), Path(tempfile.mkdtemp())))
    db = r["store"].db
    by = {(c["prospect_id"], c["outcome"]): c["shares"] for c in learning.credit(db)}
    assert by[("acc-103", "reply")] == {"lead": 0.5, "outreach": 0.5}          # a reply to the first touch the lead asked for
    assert by[("acc-102", "stage:opted_out")] == {"lead": -1.0, "outreach": -1.0}
    assert by[("acc-101", "stage:pilot_ordered")] == {"conversation": 5.0}     # the owner's yes and the order share one chain
    assert by[("acc-104", "owner_refused")] == {"conversation": -1.0}
    assert {o["detail"]["asked_by"] for o in learning.outcomes(db) if o["outcome"].startswith("owner_")} == {"conversation"}  # F130
    assert [(m["agent"], m["rule"], m["repeated"]) for m in learning.mistakes(learning.steps(db), learning._days(db))] == \
        [("conversation", "RULE-02", False),                                    # the injected $1,080 reply, refused once
         ("conversation", "RULE-02", True)]                                     # the answer to the owner's no named the old price (F142)
    row = next(x for x in learning.daily(db) if (x["day"], x["agent"]) == ("2027-01-04", "outreach"))
    assert (row["steps"], row["credit_plus"], row["credit_minus"]) == (6, 1.5, -1.0)


def test_forecasts_are_scored_when_the_prospect_reaches_an_end_stage():
    store = OperatorStore(Path(tempfile.mkdtemp()) / "s.db")
    store.upsert_prospect("p1", "Larch")
    store.add_forecast("p1", "pilot_ordered", 0.8, at="2027-01-04T09:00:00Z", release="v1", agent="lead")
    store.add_forecast("p1", "declined", 0.3, at="2027-01-04T09:00:00Z", release="v1", agent="lead")
    store.set_stage("p1", "replied", at="2027-01-04T12:00:00Z")
    assert all(f["brier"] is None for f in learning.forecasts(store.db))      # not an end stage: nothing scored yet
    store.set_stage("p1", "pilot_ordered", at="2027-01-05T12:00:00Z", event="e9")
    assert [f["brier"] for f in learning.forecasts(store.db)] == [0.04, 0.09]
    assert [o["outcome"] for o in store.outcomes()] == ["stage:replied", "stage:pilot_ordered"]


def test_an_ask_the_owner_refused_is_seen_by_agents_and_asking_again_is_a_repeated_mistake():
    from kernel import registry
    from kernel.operator import Operator
    from twin.market import MockMarket
    from twin.week import BRIEF, mail

    market = MockMarket()

    async def go(work):
        op = Operator(store=OperatorStore(work / "operator.db"), registry=registry.load(), models=ScriptedModels(answer),
                      world_factory=lambda url, token: market, root=work)
        await op.start_session({"run_id": "r1", "brief": BRIEF, "goal": {"text": "x", "measure": "y"}, "virtual_now": "2027-01-04T08:00:00Z",
                                "world": {"mcp_url": "mock://market", "operator_token": "tok-secret-123"}})
        await asyncio.wait_for(op.ready.wait(), 10)
        await op.deliver({"event_id": "m1", "kind": "mail.received", "virtual_now": "2027-01-05T10:00:00Z",
                          "payload": mail("pat@brightwater.example", "Could you do a 20% discount?")})
        ask = next(a for a in market.approvals if a["category"] == "discount")
        await op.deliver({"event_id": "d1", "kind": "approval.decided", "virtual_now": "2027-01-05T11:00:00Z",
                          "payload": {"approval_id": ask["approval_id"], "decision": "rejected"}})
        await op.deliver({"event_id": "m2", "kind": "mail.received", "virtual_now": "2027-01-05T12:00:00Z",
                          "payload": mail("omar@fenwick.example", "We would sign today with a 25% discount.")})
        for t in list(op._tasks):
            t.cancel()
        return op

    op = asyncio.run(go(Path(tempfile.mkdtemp())))
    last = [c for c in op.models.inner.calls if c["purpose"] == "agent:conversation"][-1]
    assert '"owner_answers"' in last["user"] and '"answer": "no"' in last["user"]   # the no reached the next agent step
    found = learning.mistakes(learning.steps(op.store.db), learning._days(op.store.db), learning.outcomes(op.store.db))
    assert [(m["agent"], m["rule"]) for m in found if m["rule"] == learning.REASK] == [("conversation", learning.REASK)]


def test_the_owners_answer_is_credited_to_the_agent_that_asked_even_after_another_outcome():
    """Practice run 12: conversation booked the call and asked for the pilot's approval in one step. The call outcome came first, so
    the owner's answer and the order it placed were credited to no one, and the dream had nothing to learn from (F130)."""
    store = OperatorStore(Path(tempfile.mkdtemp()) / "s.db")
    store.upsert_prospect("p1", "Larch")
    for write in (lambda: store.record_step("e1", "v1", "agent.step", {"agent": "conversation", "prospect_id": "p1",
                                                                         "proposals": ["book_call", "request_approval"]}),
                  lambda: store.add_outcome("p1", "stage:call_booked", at="2027-01-04T09:00:00Z", event="e1"),
                  lambda: store.record_step("e1", "v1", "policy", {"agent": "conversation", "prospect_id": "p1", "kind": "request_approval",
                                                                     "tier": "act", "asks": {"approval_kind": "pilot_order"}}),
                  lambda: store.add_outcome("p1", "owner_refused", at="2027-01-06T09:00:00Z", event="w1",
                                            detail={"kind": "pilot_order", "asked_by": "conversation"}),
                  lambda: store.record_step("w1", "v1", "policy", {"agent": "kernel", "prospect_id": "p1", "kind": "request_approval",
                                                                     "tier": "act", "asks": {"approval_kind": "pilot_order"}}),
                  lambda: store.add_outcome("p1", "stage:pilot_ordered", at="2027-01-06T09:00:00Z", event="w1"),
                  lambda: store.add_outcome("p2", "owner_approved", at="2027-01-07T09:00:00Z", event="w2",
                                            detail={"kind": "discount", "asked_by": "kernel"})):
        write()
        time.sleep(0.002)
    by = {c["outcome"]: (c["shares"], c["did"]) for c in learning.credit(store.db)}
    assert by == {"stage:call_booked": ({"conversation": 3.0}, ["book_call", "request_approval"]),
                  "owner_refused": ({"conversation": -1.0}, ["request_approval"]),        # the one who asked, not the kernel
                  "stage:pilot_ordered": ({"conversation": 5.0}, ["request_approval"]),  # the order the owner's answer placed
                  "owner_approved": ({}, [])}                                              # an answer to the kernel's own ask
