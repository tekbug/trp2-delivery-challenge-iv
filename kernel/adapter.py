"""The one thin adapter between our action kinds and the market world's tools.

The world's tool names are not published; they appear in `tools/list` once a session opens (research/sim-hours-contracts.md).
So the adapter reads the list at start, matches each of our intents to a tool by name and by the fields its schema takes,
and saves what it saw (names and schemas, no secrets) so the match can be checked and corrected after the first practice run.
An override file, registries/world-map.yaml, wins over the guess.
"""
import json
import re
from pathlib import Path
from typing import Any

import yaml

from .base.runtime import PermanentWorldError
from .base.world import opened

# intent -> name patterns, tried in order. A tool must match one pattern.
NAMES: dict[str, list[str]] = {
    "send_mail": [r"(send|reply|compose).*(mail|email|message)", r"(mail|email|message|outreach).*(send|reply)"],
    "read_mail": [r"(list|read|get|search|fetch).*(mail|email|inbox|thread|message)", r"(mail|email|inbox|thread).*(list|read|get|search)"],
    "list_prospects": [r"(list|search|get|read|query).*(pipeline|prospect|lead|account|compan|contact|deal)",
                       r"(pipeline|prospect|lead|account|crm|deal).*(list|search|get|read|query)"],
    "update_pipeline": [r"(update|set|move|record|advance|change).*(pipeline|prospect|lead|deal|stage|record)",
                        r"(pipeline|prospect|lead|deal|crm|record).*(update|set|move|stage|advance)"],
    "book_call": [r"(book|schedule|create|propose).*(call|meeting|event|calendar|slot)", r"(calendar|call|meeting).*(book|create|schedule)"],
    "request_approval": [r"(request|ask|submit|create|queue).*(approval|owner)", r"(approval|owner).*(request|ask|submit|create|queue)"],
    "ask_owner_person": [r"(ask|message|question).*(owner|person|people|team|staff)", r"(owner|person|people).*(ask|question)"],
    "pilot_order": [r"(submit|create|place).*(order|delivery|pilot)", r"(order|delivery|pilot).*(submit|create|place)"],
    "order_status": [r"(order|delivery).*(status|get|read)", r"(status|get).*(order|delivery)"],
}
# our field -> names a tool may use for it
FIELDS: dict[str, list[str]] = {
    "to": ["to", "recipient", "to_email", "email", "address", "recipients", "person_email"],
    "subject": ["subject", "title"],
    "body": ["body", "text", "content", "message", "body_text", "question", "summary", "note"],
    "thread_id": ["thread_id", "in_reply_to", "reply_to_id", "conversation_id", "message_id"],
    "prospect_id": ["prospect_id", "lead_id", "account_id", "deal_id", "record_id", "company_id", "id"],
    "stage": ["stage", "status", "state"],
    "start": ["start", "start_at", "starts_at", "time", "slot", "when", "datetime"],
    "attendees": ["attendees", "participants", "guests", "invitees"],
    "kind": ["kind", "type", "category", "action"],
    "detail": ["detail", "details", "payload", "proposal", "data", "request"],
    "order": ["order"],
    "order_id": ["order_id", "delivery_id", "id"],
    "idempotency_key": ["idempotency_key", "idempotencyKey", "key", "dedupe_key", "client_request_id", "request_key"],
}


def _props(tool: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    schema = tool.get("inputSchema") or tool.get("input_schema") or {}
    return schema.get("properties") or {}, list(schema.get("required") or [])


def guess(tools: list[dict[str, Any]], overrides: dict[str, str] | None = None) -> dict[str, str]:
    """intent -> tool name. A read-ish name never maps to a write intent, and each tool serves one intent."""
    names = {t["name"]: t for t in tools}
    out: dict[str, str] = {k: v for k, v in (overrides or {}).items() if v in names}
    taken = set(out.values())
    for intent, patterns in NAMES.items():
        if intent in out:
            continue
        for pattern in patterns:
            hit = next((n for n in sorted(names) if n not in taken and re.search(pattern, n.lower().replace("-", "_"))), None)
            if hit:
                out[intent] = hit
                taken.add(hit)
                break
    return out


def shape(tools: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{"name": t["name"], "description": (t.get("description") or "")[:300], "properties": sorted(_props(t)[0]),
             "required": _props(t)[1]} for t in tools]


class WorldAdapter:
    """Calls the world by intent. `call(tool, **args)` keeps the WorldTools shape the ported outbox uses."""

    def __init__(self, world: Any, tools: list[dict[str, Any]], overrides: dict[str, str] | None = None):
        self.world, self.tools = world, {t["name"]: t for t in tools}
        self.map = guess(tools, overrides)

    def has(self, intent: str) -> bool:
        return intent in self.map

    def tool_for(self, intent: str) -> str:
        if intent not in self.map:
            raise PermanentWorldError(f"adapter: the world has no tool for {intent!r} (tools: {sorted(self.tools)})")
        return self.map[intent]

    def shape_args(self, tool: str, ours: dict[str, Any]) -> dict[str, Any]:
        """Our fields to the tool's own names. Fields the tool does not take are dropped; a missing required field refuses the call."""
        props, required = _props(self.tools.get(tool, {}))
        if not props:
            return dict(ours)
        out: dict[str, Any] = {}
        for field, value in ours.items():
            if value is None:
                continue
            for name in [field] + FIELDS.get(field, []):
                if name in props and name not in out:
                    want = props[name].get("type")
                    out[name] = [value] if want == "array" and not isinstance(value, list) else value
                    break
        missing = [r for r in required if r not in out]
        if missing:
            raise PermanentWorldError(f"adapter: {tool} needs {missing}; we had {sorted(ours)}")
        return out

    async def call(self, tool: str, **args: Any) -> Any:
        answer = await self.world.call(tool, **self.shape_args(tool, args))
        for _ in range(3):  # the two envelopes can come in either order (mock week, 24 Dec)
            inner, refusal = opened(answer)
            if refusal:  # Sim Hours can refuse inside a successful call (Week 2)
                raise PermanentWorldError(f"{tool}: {refusal}")
            if inner is answer:
                break
            answer = inner
        return answer

    async def by_intent(self, intent: str, **ours: Any) -> Any:
        return await self.call(self.tool_for(intent), **ours)


def load_overrides(root: Path) -> dict[str, str]:
    path = root / "registries/world-map.yaml"
    return dict(yaml.safe_load(path.read_text()) or {}) if path.exists() else {}


def save_seen(tools: list[dict[str, Any]], mapping: dict[str, str], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"tools": shape(tools), "map": mapping}, indent=2))
