"""A mock market world, in process, with the untidiness Week 2's real run had (start-week skill): answers inside two envelopes,
a refusal that comes back as a successful call, one transient 503, and tool names we did not choose. Invented companies only.

It keeps every write with its idempotency key, so a test can count effects, not calls.
"""
import copy
import itertools
from typing import Any

from kernel.base.runtime import PermanentWorldError, TransientWorldError

PROSPECTS = [
    {"id": "acc-101", "notes": "Fintech, 40 engineers. Python billing API; releases slip because reviews are slow.", "company_name": "Larch Analytics", "contacts": [{"name": "Dana Whit", "email": "dana@larch.example", "title": "CTO"}]},
    {"id": "acc-102", "notes": "Developer tools, 25 engineers. TypeScript services; hiring freeze.", "company_name": "Fenwick Labs", "contacts": [{"name": "Omar Bey", "email": "omar@fenwick.example", "title": "VP Eng"}]},
    {"id": "acc-103", "notes": "Clinic scheduling software. Python backend; not clinical records.", "company_name": "Quillon Health", "contacts": [{"name": "Ines Roe", "email": "ines@quillon.example", "title": "Head of Platform"}]},
    {"id": "acc-104", "notes": "E-commerce, 60 engineers. TypeScript storefront services; price-sensitive.", "company_name": "Brightwater Retail", "contacts": [{"name": "Pat Lo", "email": "pat@brightwater.example", "title": "CTO"}]},
    {"id": "acc-105", "notes": "Logistics, 15 engineers. Python routing service; small platform team.", "company_name": "Corvid Freight", "contacts": [{"name": "Sam Ade", "email": "sam@corvid.example", "title": "Eng Manager"}]},
    {"id": "acc-106", "notes": "Operations SaaS, 30 engineers. Python and TypeScript; wants faster delivery.", "company_name": "Halyard Ops", "contacts": [{"name": "Kit Moss", "email": "kit@halyard.example", "title": "Director"}]},
]


def _schema(props: dict[str, str], required: list[str]) -> dict[str, Any]:
    return {"type": "object", "properties": {k: {"type": v} for k, v in props.items()}, "required": required}


TOOLS = [
    {"name": "mail_send", "description": "Send an email.", "inputSchema": _schema(
        {"recipient": "string", "subject": "string", "text": "string", "thread_id": "string", "idempotency_key": "string"}, ["recipient", "text"])},
    {"name": "mail_list", "description": "List the inbox.", "inputSchema": _schema({"since": "string"}, [])},
    {"name": "pipeline_list", "description": "List accounts in the pipeline.", "inputSchema": _schema({}, [])},
    {"name": "pipeline_update", "description": "Set an account's stage.", "inputSchema": _schema(
        {"account_id": "string", "stage": "string", "note": "string", "idempotency_key": "string"}, ["account_id", "stage"])},
    {"name": "calendar_create_event", "description": "Book a call.", "inputSchema": _schema(
        {"attendees": "array", "start": "string", "title": "string", "idempotency_key": "string"}, ["attendees", "start"])},
    {"name": "approvals_request", "description": "Ask the owner to approve something.", "inputSchema": _schema(
        {"category": "string", "summary": "string", "details": "object", "idempotency_key": "string"}, ["category", "summary"])},
    {"name": "delivery_submit_order", "description": "Submit a Factory v1 pilot order.", "inputSchema": _schema(
        {"order_id": "string", "client_name": "string", "request_text": "string", "idempotency_key": "string"}, ["order_id", "request_text"])},
    {"name": "delivery_order_status", "description": "Read an order.", "inputSchema": _schema({"order_id": "string"}, ["order_id"])},
]
WRITES = {"mail_send", "pipeline_update", "calendar_create_event", "approvals_request", "delivery_submit_order"}


class MockMarket:
    def __init__(self, *, flaky_once: bool = True):
        self.writes: list[dict[str, Any]] = []        # one per effect, keyed
        self.calls: list[dict[str, Any]] = []         # one per call, retries included
        self.by_key: dict[str, Any] = {}
        self.approvals: list[dict[str, Any]] = []
        self.orders: list[dict[str, Any]] = []
        self.now = ""
        self._flaky = flaky_once
        self._ids = itertools.count(1)

    async def tools(self) -> list[dict[str, Any]]:
        return copy.deepcopy(TOOLS)

    async def call(self, tool: str, **args: Any) -> Any:
        self.calls.append({"tool": tool, "args": args, "at": self.now})
        spec = next((t for t in TOOLS if t["name"] == tool), None)
        if spec is None:
            raise PermanentWorldError(f"{tool}: unknown tool")
        unknown = set(args) - set(spec["inputSchema"]["properties"])
        if unknown:
            raise PermanentWorldError(f"{tool}: unexpected fields {sorted(unknown)}")
        missing = [r for r in spec["inputSchema"]["required"] if r not in args]
        if missing:
            raise PermanentWorldError(f"{tool}: missing {missing}")
        if tool in WRITES:
            key = args.get("idempotency_key")
            if key and key in self.by_key:
                return self.by_key[key]
            if tool == "mail_send" and self._flaky:
                self._flaky = False
                raise TransientWorldError("mail_send: HTTP 503 service unavailable")
            answer = self._write(tool, args)
            self.writes.append({"tool": tool, "args": args, "at": self.now})
            if key:
                self.by_key[key] = answer
            return answer
        if tool == "pipeline_list":
            return {"status": "ok", "tool": tool, "response": {"ok": True, "data": {"items": copy.deepcopy(PROSPECTS)}, "error": None}}
        if tool == "delivery_order_status":
            order = next((o for o in self.orders if o["order_id"] == args["order_id"]), None)
            return {"order_id": args["order_id"], "state": "building" if order else "unknown"}
        return {"items": []}

    def _write(self, tool: str, args: dict[str, Any]) -> Any:
        n = next(self._ids)
        if tool == "approvals_request":
            item = {"approval_id": f"apv-{n}", "category": args["category"], "summary": args["summary"], "details": args.get("details")}
            self.approvals.append(item)
            return {"status": "ok", "tool": tool, "response": {"approval_id": item["approval_id"], "state": "pending"}}
        if tool == "delivery_submit_order":
            self.orders.append({"order_id": args["order_id"], "request_text": args["request_text"]})
            return {"accepted": True, "order_id": args["order_id"]}
        if tool == "calendar_create_event":
            return {"event_id": f"cal-{n}", "start": args["start"]}
        return {"id": f"w-{n}", "ok": True}

    def mails(self) -> list[dict[str, Any]]:
        return [w for w in self.writes if w["tool"] == "mail_send"]
