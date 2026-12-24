"""The front door: operator contract v1 as an MCP server (streamable HTTP), ported from Week 2's FrontDoor.

Over https every call is signed (Standard Webhooks, kernel/signature.py). Over the relay nothing is signed; the relay calls
`call(tool, args)` and `webhook(...)` on this object (kernel/relay.py).
"""
import time
from typing import Any

from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from starlette.requests import Request
from starlette.responses import JSONResponse

from .operator import VERSION, Operator
from .signature import SignatureGate, is_valid


class OperatorDoor:
    def __init__(self, operator: Operator, *, secret: str | None = None):
        self.op = operator
        mcp = MCPServer("operator", version=VERSION)
        self._mcp = mcp
        for tool in (self.describe, self.start_session, self.deliver, self.status, self.stop):
            mcp.tool()(tool)
        mcp.custom_route("/health", methods=["GET"])(self._health)
        inner = mcp.streamable_http_app(json_response=True, stateless_http=True,
                                        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False))
        self.secret = secret
        self.app = SignatureGate(inner, secret, self._event)

    async def describe(self) -> dict[str, Any]:
        """The health check: which contract this agent speaks, its name, version, models and products."""
        return await self.op.describe()

    async def start_session(self, run_id: str, client_name: str = "", brief: str = "", goal: dict[str, Any] | None = None,
                            world: dict[str, Any] | None = None, virtual_now: str = "", owner_brief_id: str | None = None,
                            products: list[Any] | None = None, deadline_at: str | None = None) -> dict[str, Any]:
        """Open the run at Day 0. A repeat with the same run_id returns the first answer and does nothing new."""
        return await self.op.start_session({"run_id": run_id, "client_name": client_name, "brief": brief, "goal": goal or {}, "world": world or {},
                                            "virtual_now": virtual_now, "owner_brief_id": owner_brief_id, "products": products,
                                            "deadline_at": deadline_at})

    async def deliver(self, event_id: str, kind: str, virtual_now: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        """One event in virtual time. A repeat with the same event_id returns the first answer and does not act twice."""
        return await self.op.deliver({"event_id": event_id, "kind": kind, "virtual_now": virtual_now, "payload": payload or {}})

    async def status(self) -> dict[str, Any]:
        """The agent's state: working, idle, stopped or restarting, what is in flight, and the memory version."""
        return await self.op.status()

    async def stop(self, stop_id: str, reason: str = "", virtual_now: str = "") -> dict[str, Any]:
        """The owner's kill switch. After it no more writes reach the world. A repeat with the same stop_id returns the first answer."""
        return await self.op.stop({"stop_id": stop_id, "reason": reason, "virtual_now": virtual_now})

    async def call(self, tool: str, args: dict[str, Any]) -> dict[str, Any]:
        result = await self._mcp.call_tool(tool, args)
        if result.is_error or result.structured_content is None:  # the relay then answers an error, never an empty output
            text = " ".join(getattr(c, "text", "") for c in result.content)
            raise RuntimeError(f"{tool} failed: {text[:300]}")
        return result.structured_content

    async def webhook(self, *, run_id: str | None, kind: str, webhook_id: str, virtual_now: str, data: dict[str, Any]) -> dict[str, Any]:
        """An event pushed as a webhook is one more delivery, keyed by its webhook id so it is never acted on twice."""
        return await self.op.deliver({"event_id": f"webhook-{webhook_id}", "kind": kind, "virtual_now": virtual_now, "payload": data})

    async def _event(self, headers: dict[str, str], body: bytes, event: dict[str, Any]) -> dict[str, Any] | None:
        if not (self.secret and is_valid(self.secret, headers, body, time.time())):
            return None
        data = event.get("data")
        return await self.webhook(run_id=event.get("run_id"), kind=event["type"], webhook_id=headers["webhook-id"],
                                  virtual_now=str(event.get("timestamp") or ""), data=data if isinstance(data, dict) else {})

    async def _health(self, _: Request) -> JSONResponse:
        return JSONResponse({"ok": True})
