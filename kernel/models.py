"""The model client: GPT-6 Luna first, Claude Haiku 5.5 when it fails, a wallet that cannot be overspent (DESIGN U15, U16).

From E003 (experiments/E003-model-bake-off): record the host of every call, mark the fixed prefix for caching on Claude models,
and count an answer cut off at the token limit as a failed call, not an empty answer (planning/FAILURES.md F26, F27).
"""
import asyncio
import json
import os
import threading
import time
from dataclasses import dataclass
from typing import Any, Callable, Protocol

import httpx2

OPENROUTER = "https://openrouter.ai/api/v1"
# USD per million tokens, read from OpenRouter on 24 December 2026 (research/model-prices-2026-12-24.json)
PRICES = {"openai/gpt-6-luna": (0.10, 0.50), "anthropic/claude-haiku-5.5": (0.10, 0.50), "anthropic/claude-sonnet-5.6": (2.0, 10.0),
          "google/gemini-helium": (1.5, 7.5)}


class ModelError(Exception):
    pass


class BudgetExceeded(ModelError):
    pass


class BadAnswer(ModelError):
    """The model answered, and the answer cannot be used: cut off, empty, not JSON, or not in the shape asked for. It is handled as
    an error, never as an answer with nothing in it (the gap where nothing wrong goes out, yet the work is marked done)."""


@dataclass(frozen=True)
class ModelAnswer:
    text: str
    model: str
    host: str = ""
    cost_usd: float = 0.0
    tokens_in: int = 0
    tokens_out: int = 0
    tokens_reasoning: int = 0
    seconds: float = 0.0


class Models(Protocol):
    async def complete(self, *, system: str, user: str, model: str, fallback: str | None = None, effort: str = "low",
                       max_tokens: int = 2000, purpose: str = "", schema: dict[str, Any] | None = None) -> ModelAnswer: ...


class Wallet:
    """Reserves the worst case before a call and settles the real cost after, so the cap is never passed (from E003)."""

    def __init__(self, cap_usd: float, name: str = "serving"):
        self.cap, self.name, self.spent, self.reserved = cap_usd, name, 0.0, 0.0
        self._lock = threading.Lock()

    def reserve(self, amount: float) -> None:
        with self._lock:
            if self.spent + self.reserved + amount > self.cap:
                raise BudgetExceeded(f"the {self.name} wallet has ${self.cap - self.spent - self.reserved:.4f} left, a call may cost ${amount:.4f}")
            self.reserved += amount

    def settle(self, reserved: float, actual: float) -> None:
        with self._lock:
            self.reserved -= reserved
            self.spent += actual

    def left(self) -> float:
        return self.cap - self.spent - self.reserved


def worst_case(model: str, prompt_chars: int, max_tokens: int) -> float:
    inp, out = PRICES.get(model, (5.0, 25.0))
    return (prompt_chars / 3 * inp + max_tokens * out) / 1e6


class OpenRouterModels:
    def __init__(self, api_key: str, wallet: Wallet, *, base_url: str = OPENROUTER, timeout_s: float = 60.0,
                 on_call: Callable[[dict[str, Any]], None] | None = None):
        self._key, self.wallet, self.base_url, self.timeout_s = api_key, wallet, base_url.rstrip("/"), timeout_s
        self.on_call = on_call

    async def complete(self, *, system: str, user: str, model: str, fallback: str | None = None, effort: str = "low",
                       max_tokens: int = 2000, purpose: str = "", schema: dict[str, Any] | None = None) -> ModelAnswer:
        errors = []
        for name in [model] + ([fallback] if fallback else []):
            for attempt in range(2):
                try:
                    return await self._once(system, user, name, effort, max_tokens, purpose, schema)
                except BudgetExceeded:
                    raise
                except ModelError as e:
                    errors.append(f"{name}: {e}")
                    await asyncio.sleep(0.5 * (attempt + 1))
        raise ModelError("; ".join(errors))

    async def _once(self, system: str, user: str, model: str, effort: str, max_tokens: int, purpose: str,
                    schema: dict[str, Any] | None = None) -> ModelAnswer:
        system_part: Any = system
        if model.startswith("anthropic/"):  # Claude caches only what is marked (D17)
            system_part = [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
        body = {"model": model, "max_tokens": max_tokens, "usage": {"include": True}, "reasoning": {"effort": effort},
                "messages": [{"role": "system", "content": system_part}, {"role": "user", "content": user}]}
        if schema:
            body["response_format"] = {"type": "json_schema", "json_schema": {"name": purpose.split(":")[-1] or "answer", "strict": True,
                                                                               "schema": schema}}
        hold = worst_case(model, len(system) + len(user), max_tokens)
        self.wallet.reserve(hold)
        started, cost = time.monotonic(), 0.0
        try:
            async with httpx2.AsyncClient(timeout=self.timeout_s) as http:
                resp = await http.post(f"{self.base_url}/chat/completions", json=body, headers={"Authorization": f"Bearer {self._key}"})
            if resp.status_code != 200:
                raise ModelError(f"HTTP {resp.status_code}")
            data = resp.json()
            if "error" in data:
                raise ModelError(str(data["error"])[:200])
            usage = data.get("usage") or {}
            cost = float(usage["cost"]) if isinstance(usage.get("cost"), (int, float)) else hold
            choice = (data.get("choices") or [{}])[0]
            text = (choice.get("message") or {}).get("content") or ""
            if choice.get("finish_reason") == "length" or not text.strip():
                raise BadAnswer("no answer: cut off at the token limit or empty")  # F27
            answer = ModelAnswer(text, model, data.get("provider") or "", cost, int(usage.get("prompt_tokens") or 0),
                                 int(usage.get("completion_tokens") or 0),
                                 int((usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0),
                                 round(time.monotonic() - started, 2))
        except httpx2.HTTPError as e:
            raise ModelError(f"transport: {type(e).__name__}") from e
        finally:
            self.wallet.settle(hold, cost)
        if self.on_call:
            self.on_call({"purpose": purpose, "model": answer.model, "host": answer.host, "cost_usd": answer.cost_usd,
                          "tokens_in": answer.tokens_in, "tokens_out": answer.tokens_out, "seconds": answer.seconds})
        return answer


class ScriptedModels:
    """A $0 model for tests and the mock week: `script(purpose, system, user)` returns the answer as a dict or text."""

    def __init__(self, script: Callable[[str, str, str], Any]):
        self.script, self.calls = script, []

    async def complete(self, *, system: str, user: str, model: str, fallback: str | None = None, effort: str = "low",
                       max_tokens: int = 2000, purpose: str = "", schema: dict[str, Any] | None = None) -> ModelAnswer:
        self.calls.append({"purpose": purpose, "model": model, "user": user})
        out = self.script(purpose, system, user)
        return ModelAnswer(out if isinstance(out, str) else json.dumps(out), f"scripted:{model}")


def account_left(key: str, timeout_s: float = 15.0) -> float | None:
    """Dollars left on the OpenRouter account (credits less usage), or None when it cannot be read. The key is never logged."""
    import urllib.request
    req = urllib.request.Request("https://openrouter.ai/api/v1/credits", headers={"Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as r:
            d = json.loads(r.read())["data"]
        return float(d["total_credits"]) - float(d["total_usage"])
    except Exception:  # unreadable balance: the caller treats it as no money
        return None


def openrouter_key(env: dict[str, str] | None = None) -> str:
    env = env if env is not None else dict(os.environ)
    return env.get("OPEN_ROUTER_API_KEY") or env.get("OPEN_ROUTER_KEY") or ""
