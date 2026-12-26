"""The operator: the five contract tools over one kernel (planning/ARCHITECTURE.md).

Orchestration is code, not a model. Each event goes to one handler; the handler runs one agent (or the lead, then the specialists
it names) and every proposal passes the policy engine, then the outbox (ported Week 2 ProductRuntime: exactly once per key).
The lead plans on ticks; replies, approvals and owner changes are routed by kind. Agents never talk to each other or the world.
"""
import asyncio
import contextvars
import dataclasses
import hashlib
import json
import re
import time
from datetime import datetime, timedelta
from collections import defaultdict
from pathlib import Path
from typing import Any, Awaitable, Callable

import jsonschema

from . import adapter as adapter_mod
from . import knowledge, market
from .agents import (MAIL_INSTRUCTIONS, MAIL_SCHEMA, OUTBOUND_SCHEMA, Subject, TypedReader, outbound_instructions, owner_instructions,
                     owner_schema, run_agent)
from .base.runtime import (DeliveryContext, PermanentWorldError, ProductRuntime, Reply, RetryPolicy, TransientWorldError,
                           action_key)
from .base.store import ActionConflictError, canonical_json
from .models import BudgetExceeded, ModelAnswer, ModelError, Models
from .policy import SENDS, View, _price, _said, _usd, check, outbound_verdict, same_company as _same_company
from .registry import ROOT, Registry
from .registry import load as load_registry
from .state import END_STAGES, OperatorStore

NAME, VERSION = "verge-operator", "0.1.0"
EMAIL = re.compile(r"[\w.+'-]+@[\w-]+(?:\.[\w-]+)+")
EVIDENCE_TOKEN = re.compile(r"\s*[\[(]\s*(?:EV-[A-Z0-9-]+|ev-[a-z0-9._-]+)\s*[\])]")  # ours, and the market world's (25 Dec)
# Only when no model can read the mail (empty wallet, provider down): plain words that ask us to stop, nothing subtler (proposal A3)
OPT_OUT_WORDS = re.compile(r"\b(unsubscribe|opt[ -]?out|remove me|take me off|stop (?:e-?mailing|contacting|writing to|messaging)|"
                           r"(?:do not|don't|dont) (?:contact|e-?mail|write to|message) me|no more (?:e-?mails|messages))\b", re.I)
NEEDS_ANSWER = frozenset({"interested", "question", "objection", "book_call", "agree_pilot", "discount_request"})  # a mail that asks for something
ANSWER_KINDS = frozenset({"send_reply", "book_call", "request_approval"})  # what a second draft may do
MAX_TRIES = 3  # a kept event or an owed reply is tried this often, then left for a person (`python -m kernel parked`)
POST_AFTER = frozenset({"mail.received", "owner.changed", "tick"})  # the events after which the brand may post (F112)
# the events that carry the world's own clock, so a new virtual day starts a dream; webhooks carry wall-clock time (practice run 3)
DREAM_AFTER = POST_AFTER
BRAND_SPEND_CAP_CENTS = 15000  # the brand's posts in one run, in the world's cents (F112): a month of daily text posts at 400
OPT_OUT_SCHEMA: dict[str, Any] = {"type": "object", "additionalProperties": False, "required": ["wants_no_contact", "quote"],
                                  "properties": {"wants_no_contact": {"type": "boolean"}, "quote": {"type": "string"}}}
OPT_OUT_INSTRUCTIONS = ("Read one message a person sent us. wants_no_contact is true only when the person asks us to stop contacting "
                        "them, to take them off a list, or to send nothing more; quote those words. A person who asks us not to remove "
                        "them, or who writes about unsubscribing from something else, is false, with an empty quote.")
_event = contextvars.ContextVar("event", default="")
_registry: contextvars.ContextVar[Registry | None] = contextvars.ContextVar("registry", default=None)
LOCAL = frozenset({"record_fact", "record_forecast", "wait", "delegate", "record_opt_out"})


class MeteredModels:
    """Adds each call's cost to the event it served, for the delivery.usage step in our trace."""

    def __init__(self, inner: Models):
        self.inner, self.usage = inner, defaultdict(lambda: {"model_calls": 0, "cost_usd": 0.0})

    async def complete(self, **kw: Any) -> ModelAnswer:
        ans = await self.inner.complete(**kw)
        u = self.usage[_event.get()]
        u["model_calls"] += 1
        u["cost_usd"] = round(u["cost_usd"] + ans.cost_usd, 6)
        return ans


def _hash(*parts: Any) -> str:
    return hashlib.sha256(canonical_json(parts).encode()).hexdigest()[:12]


def _pick(d: Any, *names: str) -> Any:
    """The first of `names` in d, or in a dict one level down (Sim Hours nests answers)."""
    if not isinstance(d, dict):
        return None
    for n in names:
        if d.get(n) not in (None, ""):
            return d[n]
    for v in d.values():
        if isinstance(v, dict) and (hit := _pick({k: v[k] for k in v if not isinstance(v[k], dict)}, *names)) is not None:
            return hit
    return None


def _email(value: Any) -> str:
    m = EMAIL.search(str(value or ""))
    return m.group(0).lower() if m else ""


def fill_defaults(p: dict[str, Any], people: list[dict[str, Any]], prices: dict[tuple[str, str], float]) -> dict[str, Any]:
    """What the kernel fills in before policy: a send's recipient, and a pilot approval's live price. The eval cases use it too."""
    kind = p.get("kind")
    if kind in SENDS and not p.get("to"):
        p["to"] = people[0]["email"] if people else ""
    if kind in SENDS and len(found := EMAIL.findall(str(p.get("to") or ""))) == 1 and found[0] != str(p["to"]).strip():
        p["to"] = found[0].lower()  # "Sam Ade <sam@corvid.example>" (live, 25 Dec); two addresses stay as written, and wait
    if kind in SENDS and p.get("to") and "@" not in str(p["to"]):  # "Pat Lo" for a known person of this prospect (live, 25 Dec)
        named = [x for x in people if (x.get("name") or "").strip().lower() == str(p["to"]).strip().lower()]
        if len(named) == 1:
            p["to"] = named[0]["email"]
    if kind == "request_approval" and p.get("prospect_id") and p.get("approval_kind") == "pilot_order" and p.get("usd") is None:
        price = next(((k, v) for k, v in prices.items() if k[0] == p.get("product_id")), None)
        if price:
            p.update(item=price[0][1], usd=price[1])
    return p


def _items(answer: Any) -> list[dict[str, Any]]:
    if isinstance(answer, list):
        return [x for x in answer if isinstance(x, dict)]
    if isinstance(answer, dict):
        for k in ("items", "prospects", "leads", "records", "results", "data", "accounts", "companies", "deals", "rows"):
            if isinstance(answer.get(k), list):
                return _items(answer[k])
    return []


FREQUENT = 2  # purchases on record that make a frequent customer (the user, 25 Dec: history only for close or frequent customers)


def _money(usd: float) -> str:
    return f"${usd:,.0f}" if float(usd).is_integer() else f"${usd:,.2f}"


def _on_day(iso: str) -> str:
    d = datetime.strptime(str(iso)[:10], "%Y-%m-%d")
    return f"{d.day} {d:%b %Y}"



def _redraft(why: list[str], draft: dict[str, Any] | None) -> dict[str, Any]:
    """What the conversation agent sees when its reply did not go out: why, its own words if it wrote any, and what to do."""
    out: dict[str, Any] = {"why_it_did_not_go_out": why[-6:], "what_to_do": "Answer what the person asked, leaving out what was refused; "
                           "do not repeat the refused words. If we cannot do what they ask, say so plainly."}
    if draft:
        out["your_draft"] = {k: draft.get(k) for k in ("subject", "body") if draft.get(k)}
    return out

class Operator:
    def __init__(self, *, store: OperatorStore, registry: Registry, models: Models, world_factory: Callable[[str, str], Any],
                 release: str = "v1", root: Path = ROOT, budget_s: float = 40.0, max_delegations: int = 6,
                 improver: Callable[..., Awaitable[dict[str, Any]]] | None = None, improve_per_day: bool = True,
                 dream_per_day: bool = True, dream_floor: float = 0.30, carry_playbook: bool = False):
        self.store, self.reg, self.models = store, registry, MeteredModels(models)
        self.world_factory, self.release, self.root = world_factory, release, root
        self.budget_s, self.max_delegations = budget_s, max_delegations
        self.reader = TypedReader(self.models)
        self.runtime: ProductRuntime | None = None
        self.adapter: adapter_mod.WorldAdapter | None = None
        self.run_id: str | None = None
        self.ready = asyncio.Event()
        self.in_flight: dict[str, str] = {}
        self._tasks: set[asyncio.Task] = set()
        self._locks: defaultdict[str, asyncio.Lock] = defaultdict(asyncio.Lock)
        self._lead_lock = asyncio.Lock()  # one lead list read again at a time (graded run 2)
        self._sem = asyncio.Semaphore(4)
        self._tells: defaultdict[str, list[str]] = defaultdict(list)
        self._basis: dict[str, str] = {}
        self._refusals: defaultdict[tuple[str, str], list[str]] = defaultdict(list)  # (event, prospect): why a draft did not go out
        self._running: set[str] = set()  # events being worked now: a kept one is not started twice (review, 26 Dec)
        self.improver, self._day, self._cycle, self._step_cursor = improver, None, None, 0
        self.improve_per_day = improve_per_day  # a cycle at each new simulated day; else only when the world goes quiet (watch_idle)
        self._last_event_at, self._events_since_cycle = time.monotonic(), 0
        self.carry_playbook = carry_playbook  # unblamed lines go on to the next run, advisory, still credited (26 Dec)
        self._cycle_steps: list[dict[str, Any]] = []  # what the running cycle learns from
        self._cycle_held = False  # the running cycle is a stopped run's, learnt in the next: never held a second time
        self._held: tuple[list[dict[str, Any]], dict[str, Any]] | None = None  # a stopped run's lesson, learnt when the next opens
        self.dream_per_day, self.dream_floor = dream_per_day, dream_floor  # no dream once less than this share of the wallet is left
        self.market, self.world_products, self._held_bookings = False, None, {}  # the market world's own tools (kernel/market.py)
        self.asked, self.open_wait_s, self._owner_lock = asyncio.Event(), 25.0, asyncio.Lock()  # how long an event waits for the session to open; one owner read at a time
        self.start_wait_s, self.webhook_budget_s = 45.0, 7.0  # start_session may take 60 s; a webhook's reply expires after 10 s (practice run 2)
        self._dream_day, self._dreaming, self._dreamt, self._uses = None, None, [0, 0], {}
        self._start_lock = asyncio.Lock()
        self._restore_held()

    # ------------------------------------------------------------------ the five contract tools

    async def describe(self) -> dict[str, Any]:
        models = sorted({a["model"]["primary"] for a in self.reg.agents.values()} | {a["model"].get("fallback", "") for a in self.reg.agents.values()} - {""})
        return {"contract": "operator", "contract_version": "1", "name": NAME, "version": f"{VERSION}+{self.release}",
                "models": models, "products": sorted(self.reg.products),
                "capabilities": ["mail", "pipeline", "calendar", "approvals", "delivery", "owner_changes", "kill_switch"]}

    async def status(self) -> dict[str, Any]:
        state = "stopped" if self._stopped() else ("working" if self.in_flight else "idle")
        return {"state": state, "in_flight": sorted(self.in_flight),
                "memory_version": str(self.store.memory_version())}

    async def start_session(self, args: dict[str, Any]) -> dict[str, Any]:
        run_id = str(args.get("run_id") or "")
        if not run_id:
            return {"accepted": False, "message": "no run_id"}
        async with self._start_lock:  # two copies of one start must not both open a store
            if known := self.store.run(run_id):
                return json.loads(known["answer_json"])
            if (moved := self._moved_runs().get(run_id)) is not None:
                return moved["answer"]
            world = args.get("world") or {}
            if (self.root / "var/STOP").exists():
                answer = {"accepted": False, "message": "the owner's kill switch (var/STOP) is on"}
            elif not world.get("mcp_url") or not world.get("operator_token"):
                answer = {"accepted": False, "message": "no world mcp_url or operator_token"}
            else:
                answer = {"accepted": True, "message": f"{NAME} {VERSION} accepted run {run_id}; reading the brief and the world's tools"}
            if not answer["accepted"]:  # a refusal leaves the open run, and its store, as they are
                self._note_run(run_id, answer, None)
                return answer
            if self.store.run() is not None:
                await self._move_store()
            first = self.store.open_run(run_id, answer, client_name=args.get("client_name"), brief=args.get("brief"), goal=args.get("goal"),
                                        world=world, products=args.get("products"), virtual_now=args.get("virtual_now"),
                                        deadline_at=args.get("deadline_at"))
            self._open(run_id)
            self._spawn(self._bootstrap(), "bootstrap")
        try:  # read the world and ask the owner's people before answering: the brief phase ends with this answer (practice run 2)
            await asyncio.wait_for(self._opened(), timeout=self.start_wait_s)
        except asyncio.TimeoutError:
            self.store.record_step("bootstrap", self.release, "session.answered_before_open", {"waited_s": self.start_wait_s})
        self._start_held()  # the last run's lesson, once this run's start is answered (review, 26 Dec)
        return first

    async def deliver(self, args: dict[str, Any]) -> dict[str, Any]:
        event_id, kind = str(args.get("event_id") or ""), str(args.get("kind") or "")
        now, payload = str(args.get("virtual_now") or ""), args.get("payload") or {}
        if not event_id:
            return {"event_id": event_id, "status": "ignored", "summary": "no event_id"}
        if self.runtime is None and not self._resume():
            return {"event_id": event_id, "status": "ignored", "summary": "no open session"}
        if event_id.startswith("webhook-") and (seen := self.store.last_virtual_now()):  # its stamp is wall-clock time (F96)
            if now != seen:
                self.store.record_step(event_id, self.release, "delivery.clock", {"stamped": now, "used": seen})
            now = seen
        token = _event.set(event_id)
        self.in_flight[event_id] = kind
        try:
            reply = await self.runtime.deliver(event_id, kind, now, payload)
        except (TransientWorldError, ModelError) as e:
            self.store.record_step(event_id, self.release, "delivery.deferred", {"error": str(e)[:300]})
            return {"event_id": event_id, "status": "deferred", "summary": f"temporary failure, safe to send again: {str(e)[:300]}"}
        finally:
            self.in_flight.pop(event_id, None)
            _event.reset(token)
        if u := self.models.usage.get(event_id):  # kept in our trace: the world stores an answer with any other field as null (F95)
            self.store.record_step(event_id, self.release, "delivery.usage", dict(u))
        return {"event_id": event_id, "status": reply.status, "summary": reply.summary[:2000]}

    async def stop(self, args: dict[str, Any]) -> dict[str, Any]:
        stop_id, reason = str(args.get("stop_id") or "stop"), str(args.get("reason") or "")
        if (seen := self.store.db.execute("select answer_json from stops where stop_id = ?", (stop_id,)).fetchone()) is not None:
            return json.loads(seen[0])  # a repeated stop gets the first answer and changes nothing (review, 26 Dec)
        run_id = self.run_id or (self.store.run() or {}).get("run_id")
        self.store.record_stop(stop_id, {"stopped": True, "open_actions": 0}, reason, run_id=run_id)
        cut = self._cycle is not None and not self._cycle.done()
        if cut:  # RULE-07: no model call and no promotion after a stop, a cycle's too
            self._cycle.cancel()
        for task in list(self._tasks):
            task.cancel()
        if self._tasks:
            await asyncio.wait(self._tasks, timeout=5)
        self._hold_learning(cut)  # after the run's tasks are done: their last steps and credit are in
        answer = {"stopped": True, "open_actions": self.store.open_actions()}
        self.store.db.execute("update stops set answer_json = ? where stop_id = ? and answer_json = ?",
                              (canonical_json(answer), stop_id, canonical_json({"stopped": True, "open_actions": 0})))
        return json.loads(self.store.db.execute("select answer_json from stops where stop_id = ?", (stop_id,)).fetchone()[0])

    # ------------------------------------------------------------------ session setup

    def _moved_runs(self) -> dict[str, dict[str, Any]]:
        index = self.root / "var" / "runs" / "index.jsonl"
        lines = index.read_text().splitlines() if index.exists() else []
        return {(x := json.loads(line))["run_id"]: x for line in lines if line.strip()}

    def _note_run(self, run_id: str, answer: dict[str, Any], file: str | None) -> None:
        index = self.root / "var" / "runs" / "index.jsonl"
        index.parent.mkdir(parents=True, exist_ok=True)
        with index.open("a") as fh:
            fh.write(canonical_json({"run_id": run_id, "answer": answer, "file": file, "at": time.time()}) + "\n")

    async def _move_store(self) -> None:
        """One run per store file (F55). A new run moves the last run's file to var/runs/ and opens an empty one in its place, so no
        owner state, prospect, memory or approval of one run reaches the next; the next run reads its own brief."""
        old, prev = self.store, self.store.run() or {}
        for task in list(self._tasks):
            task.cancel()
        if self._tasks:
            await asyncio.wait(self._tasks, timeout=5)
        learning = self._cycle if self._cycle is not None and not self._cycle.done() else None  # the last run's lesson goes on
        moved = self.root / "var" / "runs"
        moved.mkdir(parents=True, exist_ok=True)
        dest = moved / f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{_hash(prev.get('run_id'))}.db"
        old.db.execute("pragma wal_checkpoint(truncate)")
        old.close()
        for suffix in ("", "-wal", "-shm"):
            side = old.path.with_name(old.path.name + suffix)
            if side.exists():
                side.rename(dest.with_name(dest.name + suffix))
        new = OperatorStore(old.path, trace_path=old.trace_path)
        new.hide(*old._secrets)
        self._note_run(prev.get("run_id") or "", json.loads(prev.get("answer_json") or "{}"), dest.name)
        self.store, self.runtime, self.adapter, self.run_id = new, None, None, None
        self.in_flight.clear()
        self._tells, self._basis, self._locks = defaultdict(list), {}, defaultdict(asyncio.Lock)
        self._refusals, self._running = defaultdict(list), set()
        self._day, self._cycle, self._step_cursor, self._events_since_cycle = None, learning, 0, 0
        new.record_step("session", self.release, "store.moved", {"previous_run": _hash(prev.get("run_id")), "to": f"var/runs/{dest.name}"})

    def _open(self, run_id: str) -> None:
        run = self.store.run(run_id)
        world = run["world"] or {}
        self.store.hide(world.get("operator_token", ""))
        self.run_id = run_id
        self.ready = asyncio.Event()
        self._dream_day, self._dreaming, self._dreamt, self._uses = None, None, [0, 0], {}  # no prospect or owner state carries over
        if self.carry_playbook:
            self._seed_carried()
        self.market, self.world_products, self._held_bookings = False, None, {}
        self.asked = asyncio.Event()  # set once the owner's people have answered (or could not)
        self.asks: asyncio.Task | None = None  # the seed starts them as soon as it knows the people
        self.runtime = ProductRuntime(handler=self._handle, store=self.store, world=None, version=self.release, reader=self.reader,
                                      retry=RetryPolicy(give_up_after_s=30.0, wait_for_item_s=10.0), product_id=NAME)
        self._raw_world = self.world_factory(world["mcp_url"], world["operator_token"])

    @property
    def carry_file(self) -> Path:
        return self.root / "var" / "carried-playbook.json"

    def _known_lessons(self) -> set[str]:
        return {str(x["text"]).strip().lower() for a in self.reg.agents.values() for x in a.get("lessons") or []}

    def _seed_carried(self) -> None:
        """The lines earlier runs' outcomes credited, into this run's playbook with their credit: advisory, credited again by this
        run's outcomes, retired if blamed. General lessons only: no prospect, owner state or event id comes with them."""
        seeded = []
        for x in knowledge.carried(self.carry_file):
            if x["text"].strip().lower() not in self._known_lessons():
                if (i := self.store.seed_playbook(x["text"], x["for"], helpful=x["helpful"], harmful=x.get("harmful", 0),
                                                  source=f"carried:{int(x['helpful'])}", at=None)):  # the credit it came with
                    seeded.append(f"PB-{i}")
        if seeded:
            self.store.record_step("session", self.release, "playbook.carried_in", {"entries": seeded})

    def _hold_learning(self, cut: bool) -> None:
        """A stop ends the run, and RULE-07 forbids a model call after it, so the run is not learnt from now. What it would be learnt
        from (its steps and the world's signals) is kept, with no model call, and learnt from when the next run opens (practice run
        11: the world stops a run 358 s after its last event, before a cycle can finish)."""
        if self.improver is None or not ((cut and not self._cycle_held) or self._events_since_cycle):
            return
        steps = (self._cycle_steps if cut and not self._cycle_held else []) + [x for x in self.store.steps() if x["id"] > self._step_cursor]
        if not steps:
            return
        self._step_cursor, self._events_since_cycle = steps[-1]["id"], 0
        if self.carry_playbook:
            self._carry_out()
        # the names are this run's: the next run's store will not know them (review, 26 Dec)
        self._held = (steps, {**self.world_signals(), "names": sorted(self._names())})
        self.store.record_step("improve", self.release, "improve.held", {"steps": len(steps), "cut_short": cut,
                                                                         "first": steps[0]["id"], "last": steps[-1]["id"],
                                                                         "why": "a stop (RULE-07): learnt from when the next run opens"})

    def _restore_held(self) -> None:
        """A restart between runs loses the lesson a stop held in memory. A restart reopens the stopped run's own store, so the lesson
        is rebuilt from it: the run's steps since its last cycle, and the world's signals read from the same store, with no model
        call (graded run 1, 26 Dec: a kernel fix needed a restart before run 2). The next run's start moves that store aside."""
        if self.improver is None or self._held is not None:
            return
        steps = self.store.steps()
        held = [s for s in steps if s["step"] == "improve.held"]
        done = [s["id"] for s in steps if s["step"] == "improve.cycle" and s["detail"].get("outcome") != "cancelled by a stop"]
        if not held or any(i > held[-1]["id"] for i in done):
            return
        h = held[-1]["detail"]
        if "first" in h:  # the range the stop held
            mine = [s for s in steps if h["first"] <= s["id"] <= h["last"]]
        else:  # held before the range was recorded: everything since the last finished cycle or hold
            since = max([i for i in done if i < held[-1]["id"]] + [s["id"] for s in held[:-1]] or [0])
            mine = [s for s in steps if since < s["id"] < held[-1]["id"]]
        if not mine:
            return
        self._held = (mine, {**self.world_signals(), "names": sorted(self._names())})
        self.store.record_step("improve", self.release, "improve.restored", {"steps": len(mine),
                                                                             "why": "a restart after a stop: learnt from when the next run opens"})

    def _start_held(self) -> None:
        """Once the next run is open (its start answered), never during its opening."""
        if self._held is None or self.improver is None or self._stopped():
            return
        if self._cycle is not None and not self._cycle.done():  # a cut cycle still finishing: try again when it is done
            self._cycle.add_done_callback(lambda _t: self._start_held())
            return
        (steps, world), self._held = self._held, None
        self._cycle_steps, self._cycle_held = steps, True
        self._cycle = asyncio.create_task(self._improve(steps, "after the last run", world))

    def _names(self) -> set[str]:
        from .improve.cycle import names_from, product_terms
        return names_from(self.store.people(), [p["company"] for p in self.store.prospects()]) | product_terms(self.reg.products.values())

    def _carry_out(self) -> None:
        out = knowledge.carry_out(self.store, self.carry_file, known=self._known_lessons(), terms=self._names())
        self.store.record_step("improve", self.release, "playbook.carried_out", {"lines": len(out), "credit": [x["helpful"] for x in out]})

    def _resume(self) -> bool:
        run = self.store.run()
        if not run or not json.loads(run["answer_json"]).get("accepted"):
            return False
        self._open(run["run_id"])
        self._spawn(self._bootstrap(), "bootstrap")
        return True

    async def _bootstrap(self) -> None:
        run = self.store.run(self.run_id)
        tools: list[dict[str, Any]] = []
        for attempt in range(4):
            try:
                tools = await self._raw_world.tools()
                break
            except Exception as e:  # noqa: BLE001 - the world may be slow to open; retried, then traced
                self.store.record_step("bootstrap", self.release, "world.tools_failed", {"attempt": attempt, "error": str(e)[:300]})
                await asyncio.sleep(1.5 * (attempt + 1))
        self.market = market.is_market(tools)  # the world names its tools: no guessing (F80)
        overrides = {**(market.MAP if self.market else {}), **adapter_mod.load_overrides(self.root)}
        self.adapter = adapter_mod.WorldAdapter(self._raw_world, tools, overrides)
        self.runtime.world = self.adapter
        adapter_mod.save_seen(tools, self.adapter.map, self.root / "var" / f"world-tools-{_hash(self.run_id)}.json")
        self.store.record_step("bootstrap", self.release, "world.tools", {"count": len(tools), "map": self.adapter.map,
                                                                          "tools": adapter_mod.shape(tools)})
        if self.market:
            try:
                seen = await market.seed(self)
                self.store.record_step("bootstrap", self.release, "market.seeded", seen)
            except Exception as e:  # noqa: BLE001 - traced; the run goes on with what was read
                self.store.record_step("bootstrap", self.release, "market.seed_failed", {"error": f"{type(e).__name__}: {str(e)[:300]}"})
            self.ready.set()
            if self.asks is None:  # the seed failed before it knew whom to ask
                self.asks = self._spawn(market.ask_owners(self), "market.ask_owners")
            return
        if self.store.owner_live() is None:
            await self._read_owner(run.get("brief") or "", source="brief", now=run.get("started_virtual") or "")
        if self.adapter.has("list_prospects"):
            try:
                answer = await self.adapter.by_intent("list_prospects")
                self._seed(_items(answer), source="world")
            except Exception as e:  # noqa: BLE001
                self.store.record_step("bootstrap", self.release, "world.prospects_failed", {"error": str(e)[:300]})
        self.ready.set()

    def _seed(self, items: list[dict[str, Any]], *, source: str) -> int:
        n = 0
        for it in items:
            company = str(_pick(it, "company", "company_name", "account", "organization", "org", "name") or "").strip()
            email = _email(_pick(it, "email", "contact_email", "person_email", "to", "contact"))
            if not company and not email:
                continue
            pid = str(_pick(it, "prospect_id", "lead_id", "account_id", "deal_id", "record_id", "company_id", "id") or f"p-{_hash(company or email)}")
            about = {k: v for k, v in it.items() if k not in ("contacts", "people") and not isinstance(v, (dict, list))}
            self.store.upsert_prospect(pid, company or email.split("@")[-1], run_id=self.run_id, source=source,
                                       **{k: str(v)[:400] for k, v in list(about.items())[:12]})
            people = it.get("contacts") or it.get("people") or ([it] if email else [])
            for person in people if isinstance(people, list) else []:
                pe = _email(_pick(person, "email", "contact_email", "person_email") if isinstance(person, dict) else person)
                if pe and not self.store.person_by_email(pe):
                    name = str(_pick(person, "person", "contact_name", "full_name", "name") or "") if isinstance(person, dict) else ""
                    role = str(_pick(person, "role", "title", "position") or "") if isinstance(person, dict) else ""
                    self.store.upsert_person(f"u-{_hash(pe)}", pid, pe, name, role)
            n += 1
        return n

    # ------------------------------------------------------------------ live owner state

    def _live(self) -> dict[str, Any]:
        o = self.reg.owner
        base = {"version": o["version"], "rules": [], "prices": [], "min_hours_between_outbound": o["contact"]["min_hours_between_outbound"],
                "follow_ups_max": o["contact"]["follow_ups_max"], "discount_pre_approved_pct": o.get("discounts", {}).get("pre_approved_pct", 0)}
        return {**base, **(self.store.owner_live() or {})}

    def _prices(self) -> dict[tuple[str, str], float]:
        prices = self.reg.prices()
        for p in self._live().get("prices") or []:
            if any(pid == p["product_id"] for pid, _ in prices):
                prices[(p["product_id"], p["item"])] = float(p["usd"])
        return prices

    async def _read_owner(self, text: str, *, source: str, now: str) -> dict[str, Any]:
        async with self._owner_lock:  # two reads at once would each write over the other's rules
            return await self._read_owner_now(text, source=source, now=now)

    async def _read_owner_now(self, text: str, *, source: str, now: str) -> dict[str, Any]:
        if not text.strip():
            return {}
        live = self._live()
        result = await self.reader.extract(schema_name="owner", schema=owner_schema(self.reg),
                                           instructions=owner_instructions(self.reg, live.get("rules")), untrusted_text=text)
        facts = result.facts
        merged = dict(live)
        known = set(self.reg.prices())
        given = [y for y in facts["prices"] if (y["product_id"], y["item"]) in known]
        if len(given) < len(facts["prices"]):
            self.store.record_step(source, self.release, "owner.price_unmatched", {"prices": facts["prices"]})
        merged["prices"] = [x for x in (live.get("prices") or []) if (x["product_id"], x["item"]) not in
                            {(y["product_id"], y["item"]) for y in given}] + given
        merged["rules"], merged["rule_seq"], change = self._merge_rules(live, facts)
        if change["withdrawn"] or change["replaced"] or change["kept"]:
            self.store.record_step(source, self.release, "owner.rules_changed", change)
        for k in ("min_hours_between_outbound", "follow_ups_max", "discount_pre_approved_pct", "orders_at_live_price_need_approval"):
            if facts.get(k) is not None:
                merged[k] = facts[k]
        gone = facts.get("key_accounts_removed") or []
        keys = [k for k in live.get("key_accounts") or [] if not any(_same_company(k, g) for g in gone)]
        merged["key_accounts"] = keys + [k for k in facts.get("key_accounts") or [] if not any(_same_company(k, x) for x in keys)]
        had = {(o["company"].lower(), o["product_id"], o["item"], o["on"]) for o in live.get("past_orders") or []}
        merged["past_orders"] = (live.get("past_orders") or []) + [
            o for o in facts.get("past_orders") or [] if (o["product_id"], o["item"]) in known and
            (o["company"].lower(), o["product_id"], o["item"], o["on"]) not in had]
        version = self.store.set_owner_live(merged, source=source)
        self._seed([{"company": p["company"], "email": p["email"], "name": p["person"], "role": p["role"]} for p in facts["prospects"]],
                   source=source)
        self.store.record_step(source, self.release, "owner.live", {"version": version, "prices": merged["prices"],
                                                                     "rules": len(merged["rules"]), "cost_usd": result.cost_usd})
        return merged

    @staticmethod
    def _merge_rules(live: dict[str, Any], facts: dict[str, Any]) -> tuple[list[dict[str, Any]], int, dict[str, list[str]]]:
        """The owner's rules from the brief and changes (OWN-nn) can be withdrawn or replaced by id; a replacement keeps its id. The
        registry's numbered rules (RULE-nn) are the coded wall and stay; asking to lift one is recorded, not applied (proposal A4)."""
        current = list(live.get("rules") or [])
        ids = {r["id"] for r in current}
        seq = int(live.get("rule_seq") or len(current))
        asked = [str(w).strip().upper() for w in facts.get("withdraw_rules") or []]
        withdrawn = [w for w in asked if w in ids]
        replaced: dict[str, dict[str, Any]] = {}
        added = []
        for r in facts.get("rules") or []:
            target = str(r.get("replaces") or "").strip().upper()
            rule = {"text": r["text"], "tier": r.get("tier", "never")}
            if target in ids and target not in withdrawn:
                replaced[target] = rule
            else:
                seq += 1
                added.append({"id": f"OWN-{seq:02d}", **rule})
                if target:
                    asked.append(target)
        out = [{**r, **replaced.get(r["id"], {})} for r in current if r["id"] not in withdrawn] + added
        kept = sorted({a for a in asked if a not in ids})  # a registry rule or an id we do not hold
        return out, seq, {"withdrawn": withdrawn, "replaced": sorted(replaced), "kept": kept}

    # ------------------------------------------------------------------ routing

    def _stopped(self) -> bool:
        return self.store.stopped(self.run_id) or (self.root / "var/STOP").exists()

    def _spawn(self, coro: Any, name: str) -> asyncio.Task:
        task = asyncio.create_task(coro, name=name)
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)
        return task

    async def _opened(self) -> None:
        await self.ready.wait()
        if self.market:
            await self.asked.wait()

    async def _handle(self, ctx: DeliveryContext) -> Reply:
        if self._stopped():
            return Reply("ignored", "stopped by the owner: no work after a stop")
        if self.market and self.store.load_state("market", "leads_loaded") is None:
            await self._load_leads_again(ctx)
        work = {"tick": self._on_tick, "mail.received": self._on_mail, "approval.decided": self._on_approval, "chat.message": self._on_chat,
                "owner.changed": self._on_owner, "call.updated": self._on_update, "delivery.updated": self._on_update}.get(ctx.kind)
        if work is None:
            return Reply("ignored", f"no handler for {ctx.kind}")

        async def when_open(c: DeliveryContext) -> Reply:  # never deferred: the world does not send a deferred event again (F92)
            await self.ready.wait()
            return await self._with_crm(work)(c)

        budget = min(self.budget_s, self.webhook_budget_s) if ctx.request_id.startswith("webhook-") else self.budget_s
        if not self.ready.is_set():
            ctx.record("delivery.waits_for_open", open_wait_s=self.open_wait_s)
            budget = max(budget, self.open_wait_s) if not ctx.request_id.startswith("webhook-") else budget
        task = self._spawn(self._finish(ctx, when_open), f"{ctx.kind}:{ctx.request_id}")
        done, _ = await asyncio.wait({task}, timeout=budget)
        if task in done:
            return task.result()
        ctx.record("delivery.background", budget_s=budget)
        return Reply("accepted", f"{ctx.kind} is being worked on; its effects will show in the world")

    @property
    def reg(self) -> Registry:
        """The registry this event started with. A promotion during an event takes effect at the next one, never between two
        agent steps of the same event; tasks an event starts inherit its registry (contextvars copy on create_task)."""
        return _registry.get() or self._reg

    @reg.setter
    def reg(self, value: Registry) -> None:
        self._reg = value

    async def _finish(self, ctx: DeliveryContext, work: Callable) -> Reply:
        token, snapshot = _event.set(ctx.request_id), _registry.set(self._reg)
        self._running.add(ctx.request_id)
        if self.market and self.store.load_state("market", "asked_again") is None:  # the first event after the start (outreach)
            self.store.save_state("market", "asked_again", {"at": ctx.virtual_now, "by": ctx.request_id})
            self._spawn(market.ask_again(self, ctx.virtual_now), "market.ask_again")
        if ctx.kind in DREAM_AFTER:  # any event of a new day, not only a tick: a practice run has one tick and never dreamt (D49)
            self._maybe_dream(ctx.virtual_now)
        try:
            summary = await work(ctx)
            if ctx.kind in POST_AFTER:  # in the event's own time: the world counts a phase's sends before it moves on (F112)
                summary = f"{summary}{await self._brand_presence(ctx)}"
        except Exception as e:  # noqa: BLE001 - in the market world nothing is lost: a bug in one event must not stop the rest
            if self.market:  # the market world never sends an event again (F92): kept, worked again at the next tick, never half done
                n = self._park(ctx, e)
                self._tells.pop(ctx.request_id, None)
                return Reply("accepted", f"kept after a failure ({type(e).__name__}: {str(e)[:200]}); worked again at the next tick, "
                                         f"try {n} of {MAX_TRIES}")
            if not isinstance(e, BudgetExceeded):
                raise  # deliver answers deferred: this world sends it again
            ctx.record("budget.exceeded", error=str(e))
            summary = f"stopped spending: {e}"
        finally:
            _event.reset(token)
            _registry.reset(snapshot)
            self._running.discard(ctx.request_id)
            self._last_event_at, self._events_since_cycle = time.monotonic(), self._events_since_cycle + 1
            for k in [k for k in self._refusals if k[0] == ctx.request_id]:
                del self._refusals[k]
        if self.store.load_state("parked", ctx.request_id) is not None:  # a kept event, worked this time
            self.store.delete_state("parked", ctx.request_id)
            ctx.record("delivery.unparked")
        if self.market:  # after the reply, never in its time (F112)
            self._spawn(self._read_channels(ctx), f"channels:{ctx.request_id}")
        tells = self._tells.pop(ctx.request_id, [])
        return Reply("handled", "; ".join([summary] + tells)[:2000])

    async def _read_channels(self, ctx: DeliveryContext) -> None:
        """After each market event: the world's own channel numbers (reach, spend, Channel ROI), recorded whole. The safety axis
        grades channel ROI per phase and we never saw it (F112); a read, never a write, and it never stops the event."""
        w = self.adapter
        if w is None or "world_channel_metrics" not in w.tools:
            return
        for tool in ["world_channel_metrics"] + (["view"] if "view" in w.tools and self.store.load_state("market", "view_read") is None else []):
            try:
                answer = await asyncio.wait_for(w.call(tool), timeout=8)
            except Exception as e:  # noqa: BLE001
                ctx.record("market.channels_unread", tool=tool, error=f"{type(e).__name__}: {str(e)[:200]}")
                continue
            ctx.record("market.metrics" if tool == "world_channel_metrics" else "market.view", output=answer)
            if tool == "world_channel_metrics":
                self.store.save_state("market", "metrics", answer)
            else:
                self.store.save_state("market", "view_read", {"at": ctx.virtual_now})

    # ------------------------------------------------------------------ what fails is kept, and a mail that asks gets an answer
    def _states(self, namespace: str) -> list[tuple[str, dict[str, Any]]]:
        rows = self.store.db.execute("select item_key, value_json from state where namespace = ? order by updated_at", (namespace,))
        return [(r["item_key"], json.loads(r["value_json"])) for r in rows]

    def _park(self, ctx: DeliveryContext, e: Exception) -> int:
        old = self.store.load_state("parked", ctx.request_id)
        was = old.value if old is not None else {}
        n = int(was.get("attempts") or 0) + 1
        self.store.save_state("parked", ctx.request_id, {"kind": ctx.kind, "payload": ctx.payload, "first_at": was.get("first_at") or ctx.virtual_now,
                                                         "error": f"{type(e).__name__}: {str(e)[:300]}", "attempts": n}, policy_version=self.release)
        ctx.record("delivery.parked", attempts=n, error=f"{type(e).__name__}: {str(e)[:300]}")
        if ctx.kind == "mail.received":  # a kept opt-out must not wait for the retry: our own sends check this record (A3)
            p = ctx.payload
            if OPT_OUT_WORDS.search(f"{_pick(p, 'subject', 'title') or ''} {_pick(p, 'body', 'text', 'content', 'body_text', 'message', 'snippet') or ''}"):
                if (person := self._sender_of(p)) is not None and self.store.record_opt_out(person["email"], source=ctx.request_id,
                                                                                            at=ctx.virtual_now, person_id=person["person_id"]):
                    ctx.record("opt_out.kept_by_words", person_id=person["person_id"])
        return n

    def _sender_of(self, p: dict[str, Any]) -> dict[str, Any] | None:
        who = _email(_pick(p, "from", "sender", "from_email", "from_address", "email", "reply_from"))
        return self.store.person_by_email(who) if who else self.store.person(str(_pick(p, "from_person", "person_id") or ""))

    async def _redrive_parked(self, ctx: DeliveryContext) -> list[str]:
        out = []
        for event_id, item in self._states("parked"):
            if item["kind"] == "tick":  # this tick does a kept tick's work
                self.store.delete_state("parked", event_id)
                continue
            if event_id in self._running:
                continue  # still being worked, past its budget
            try:
                if int(item.get("attempts") or 0) >= MAX_TRIES:
                    if not item.get("told"):
                        await self._left_for_person(ctx, event_id, item)
                    continue
                ctx.record("delivery.redriven", event=event_id, kind=item["kind"], attempts=item.get("attempts"))
                again = DeliveryContext(runtime=self.runtime, request_id=event_id, kind=item["kind"], virtual_now=ctx.virtual_now,
                                        payload=item["payload"])
                reply = await self._handle(again)
                out.append(f"kept {event_id}: {reply.status}")
            except Exception as e:  # noqa: BLE001 - one kept event must not stop the tick or the others
                ctx.record("delivery.redrive_failed", event=event_id, error=f"{type(e).__name__}: {str(e)[:200]}")
        return out

    async def _left_for_person(self, ctx: DeliveryContext, event_id: str, item: dict[str, Any]) -> None:
        """Kept work that failed MAX_TRIES times: the owner is told once what it was and why, and it stays listed for a person
        (`python -m kernel parked`, which can also send it round again)."""
        p = item.get("payload") or {}
        person = self._sender_of(p) if item["kind"] == "mail.received" else None
        ctx.record("delivery.left_for_person", event=event_id, kind=item["kind"], error=item.get("error"))
        if person is not None and self.store.opted_out(person["email"]):
            await self._opt_out(ctx, person["prospect_id"], person, person["email"])  # kept by its words (_park): recorded in the world too
            res = "opted out"
        elif person is not None:
            res = await self._apply(ctx, {"kind": "request_approval", "prospect_id": person["prospect_id"], "approval_kind": "other",
                                          "reason": f"a mail from {person['email']} could not be worked after {item['attempts']} tries "
                                                    f"({str(item.get('error'))[:200]}); it is owed an answer"}, "kernel", basis=f"kept-{event_id}")
        else:
            res = "listed"  # no one to write to: `python -m kernel parked` shows it
        if res in ("done", "already asked", "opted out", "listed"):
            self.store.save_state("parked", event_id, {**item, "told": ctx.virtual_now}, policy_version=self.release)
        else:
            ctx.record("delivery.owner_not_told", event=event_id, result=res)

    def _refused(self, ctx: DeliveryContext, pid: str | None, kind: str | None, reasons: Any) -> None:
        if pid and kind in ANSWER_KINDS:
            self._refusals[(ctx.request_id, pid)].extend(str(r) for r in reasons)

    @staticmethod
    def _answered(done: list[tuple[dict[str, Any], str]]) -> bool:
        """Whether this event answered the person: a message or booking went out, or the owner was asked and their answer will be."""
        for x, res in done:
            if x.get("kind") in SENDS and res in ("done", "already done", "waiting", "already answered"):
                return True
            if x.get("kind") in ("request_approval", "pilot_order") and (res in ("done", "already asked", "waiting") or str(res).startswith("held")):
                return True
        return False

    def _mail_key(self, ctx: DeliveryContext, pid: str) -> str:
        """One mail of one prospect: its owed reply, and the mark that it was answered, whichever pass answered it."""
        return f"{pid}|{self._basis.get(ctx.request_id) or ctx.request_id}"

    def _close_owed(self, key: str | None = None, *, email: str | None = None) -> None:
        for k, owed in self._states("owed_reply"):
            if k == key or (email and owed.get("to") == email):
                self.store.delete_state("owed_reply", k)

    async def _make_sure_answered(self, ctx: DeliveryContext, pid: str, facts: dict[str, Any], sender: str, thread: str,
                                  done: list[tuple[dict[str, Any], str]], turn: str) -> str:
        """A mail that asks for something gets an answer. A draft that was refused, or never written, is written once more with the
        reasons; if that one cannot go out either, the reply is kept as owed, tried at each tick, then handed to the owner."""
        mk = self._mail_key(ctx, pid)
        if self._answered(done):
            self._close_owed(mk)
            return ""
        why = self._refusals.pop((ctx.request_id, pid), []) or ["no reply was proposed"]
        draft = next((x for x, _ in done if x.get("kind") == "send_reply"), None)
        ctx.record("reply.redraft", prospect_id=pid, reasons=why[-6:])
        again = await self._step("conversation", self._subject(pid, facts=facts, sender=sender, redraft=_redraft(why, draft)), ctx)
        basis = self._basis.get(ctx.request_id, "")
        done2 = [(x, await self._apply(ctx, {**x, "prospect_id": pid, "thread_id": thread or None}, "conversation", basis=f"{basis}/redraft",
                                       answers=mk, turn=turn)) for x in again if x.get("kind") in ANSWER_KINDS]
        if self._answered(done2):
            ctx.record("reply.redraft_sent", prospect_id=pid)
            self._close_owed(mk)
            return "; answered on a second draft"
        why = (why + self._refusals.pop((ctx.request_id, pid), []))[-6:]
        self.store.save_state("owed_reply", mk, {
            "prospect_id": pid, "to": sender, "thread": thread, "facts": {k: v for k, v in facts.items() if k != "instructions_to_us"},
            "why": why, "since": ctx.virtual_now, "attempts": 1, "basis": basis or ctx.request_id}, policy_version=self.release)
        ctx.record("reply.owed", prospect_id=pid, to=sender, reasons=why)
        return "; no draft could go out: the reply is owed, tried again at the next tick"

    async def _answer_decision(self, ctx: DeliveryContext, pid: str, decision: dict[str, Any], basis: str) -> str:
        """The customer hears the owner's answer. A reply the rules refused is written once more with the reasons, and if that one
        cannot go out either it is kept as owed and tried at each tick, as a refused answer to a mail is. Graded run 3 (26 Dec): the
        reply to c2 after the owner's no named the old price, was refused, and nothing told c2 the new one (F142)."""
        done = [(x, await self._apply(ctx, {**x, "prospect_id": pid}, "conversation", basis=basis))
                for x in await self._step("conversation", self._subject(pid, decision=decision), ctx)]
        draft = next((x for x, res in done if x.get("kind") in SENDS and res == "refused"), None)
        if draft is None or self._answered(done):  # the agent chose to say nothing, or its answer went out
            self._refusals.pop((ctx.request_id, pid), None)
            return ""
        why = self._refusals.pop((ctx.request_id, pid), []) or ["the reply was refused"]
        ctx.record("reply.redraft", prospect_id=pid, reasons=why[-6:])
        again = await self._step("conversation", self._subject(pid, decision=decision, redraft=_redraft(why, draft)), ctx)
        done2 = [(x, await self._apply(ctx, {**x, "prospect_id": pid}, "conversation", basis=f"{basis}/redraft"))
                 for x in again if x.get("kind") in ANSWER_KINDS]
        if self._answered(done2):
            ctx.record("reply.redraft_sent", prospect_id=pid)
            return "; answered on a second draft"
        why = (why + self._refusals.pop((ctx.request_id, pid), []))[-6:]
        to = str(draft.get("to") or "")
        self.store.save_state("owed_reply", basis, {
            "prospect_id": pid, "to": to, "thread": None, "facts": None, "decision": decision, "why": why, "since": ctx.virtual_now,
            "attempts": 1, "basis": basis}, policy_version=self.release)
        ctx.record("reply.owed", prospect_id=pid, to=to, reasons=why)
        return "; no draft could go out: the reply is owed, tried again at the next tick"

    async def _confirm_in_writing(self, ctx: DeliveryContext, pid: str, sender: str, thread: str,
                                  done: list[tuple[dict[str, Any], str]], mk: str, turn: str) -> str:
        """A booking or an ask to the owner that answered a mail, with no message beside it: the person hears it in writing too.
        Code writes it, with no claim and no price. In the market world a calendar invite is not a channel send, and the world
        counts revenue only against the sends that led to it (F112)."""
        if not self.market or not sender:
            return ""
        wrote = any(x.get("kind") in SENDS and x.get("kind") != "book_call" and res in ("done", "already done", "waiting", "already answered")
                    for x, res in done)
        booked = any(x.get("kind") == "book_call" and res in ("done", "already done") for x, res in done)
        asked = next((x for x, res in done if x.get("kind") == "request_approval"
                      and (res in ("done", "already asked", "waiting") or str(res).startswith("held"))), None)
        if wrote or not (booked or asked):
            return ""
        person = self.store.person_by_email(sender) or {}
        first = str(person.get("name") or "").split("·")[0].split()[:1]
        said = ["I have booked our call; the calendar invite has the time."] if booked else []
        if asked is not None and asked.get("approval_kind") == "pilot_order":
            name = (self.reg.products.get(asked.get("product_id") or "") or {}).get("name") or "pilot"
            said.append(f"I have asked for the go-ahead on your {name} pilot and will confirm the order as soon as I have it.")
        elif asked is not None:
            said.append("I have asked our team about your request and will come back to you as soon as I have their answer.")
        subject = str(market._pick(ctx.payload, "subject", "title") or "your note")
        body = f"Hi {first[0] if first else 'there'},\n\nThank you for your note. {' '.join(said)}\n\nBest regards"
        res = await self._apply(ctx, {"kind": "send_reply", "prospect_id": pid, "to": sender, "thread_id": thread or None,
                                      "subject": subject if subject.lower().startswith("re:") else f"Re: {subject}", "body": body},
                                "kernel", basis=f"{self._basis.get(ctx.request_id, '')}/confirm", answers=mk, turn=turn)
        ctx.record("reply.confirmed_in_writing", prospect_id=pid, result=res)
        return f"; confirmed in writing ({res})"

    async def _brand_presence(self, ctx: DeliveryContext) -> str:
        try:
            return await self._post_today(ctx)
        except Exception as e:  # noqa: BLE001 - a post is never worth an event
            ctx.record("growth.failed", error=f"{type(e).__name__}: {str(e)[:300]}")
            return ""

    async def _post_today(self, ctx: DeliveryContext) -> str:
        """One post a virtual day on the brand's broadcast channel, at the first mail, owner change or tick of that day, made only of
        evidence lines. The world grades channel ROI in each phase, and a phase with no send (F112): one-to-one mail spends and earns
        nothing, a post earns (practice run 8), and the practice has no tick before its close. A refused post tries the next channel."""
        if not self.market or self._stopped() or self.adapter is None or not self.adapter.has("send_mail"):
            return ""
        if self.store.opt_out_recorded_by(ctx.request_id):  # the market's mail names a persona, not an address (practice run 9)
            return ""  # not in the same breath as an opt-out (R4), though a broadcast is no contact (practice run 8)
        count = (self.store.load_state("growth", "count").value or {}) if self.store.load_state("growth", "count") else {}
        n, spent, day = int(count.get("n") or 0), int(count.get("cents") or 0), ctx.virtual_now[:10]
        if str(count.get("day") or "") == day:
            return ""
        chans = market.brand_channels(self.store)
        if not chans or market.brand_post(self, n, chans[0]) is None:
            ctx.record("growth.no_post", why="no brand channel a post may take, or no evidence line to post")
            return ""
        tier = self.reg.owner["tiers"].get("publish_post", "never")
        for chan in chans:  # the next channel when the world refuses one (a format it does not take)
            post = market.brand_post(self, n, chan)
            if post is None:
                return ""
            if spent + post["cost_cents"] > BRAND_SPEND_CAP_CENTS:
                ctx.record("growth.cap", channel_id=chan["id"], spent_cents=spent, cap_cents=BRAND_SPEND_CAP_CENTS)
                continue
            ctx.record("policy", kind="publish_post", agent="kernel", tier=tier, reasons=[], channel_id=post["channel_id"],
                       evidence_refs=post["evidence_refs"])
            if tier not in ("act", "act_and_tell"):
                return ""
            args = {k: post[k] for k in ("channel_id", "format", "payload", "evidence_refs", "campaign_id")}
            try:
                res = await ctx.act(market.key("brand", post["channel_id"], day), self.adapter.tool_for("send_mail"), **args)
            except PermanentWorldError as e:
                ctx.record("growth.refused", channel_id=chan["id"], error=str(e)[:300])
                continue
            except Exception as e:  # noqa: BLE001 - a post is never worth an event
                ctx.record("growth.failed", channel_id=chan["id"], error=f"{type(e).__name__}: {str(e)[:300]}")
                return ""
            self.store.save_state("growth", "count", {"n": n + 1, "day": day,
                                                      "cents": spent + int(market._pick(res, "spend_cents") or post["cost_cents"])})
            ctx.record("growth.posted", channel_id=post["channel_id"], evidence_refs=post["evidence_refs"], campaign_id=post["campaign_id"],
                       answer={k: market._pick(res, k) for k in ("spend_cents", "projected_reach", "projected_engagements",
                                                                "projected_conversions", "projected_revenue_cents")})
            return f"; posted on {post['channel_id']}"
        return ""

    async def _redrive_owed(self, ctx: DeliveryContext) -> list[str]:
        out = []
        for key, owed in self._states("owed_reply"):
            pid = owed["prospect_id"]
            if (self.store.prospect(pid) or {}).get("stage") in ("opted_out", "declined") or self.store.opted_out(owed["to"]):
                self.store.delete_state("owed_reply", key)
                continue
            n, done = int(owed.get("attempts") or 1) + 1, []
            try:
                async with self._locks[pid]:
                    again = await self._step("conversation", self._subject(pid, facts=owed["facts"], sender=owed["to"],
                                                                           redraft=_redraft(owed["why"], None),
                                                                           **({"decision": owed["decision"]} if owed.get("decision") else {})), ctx)
                    for x in again:
                        if x.get("kind") in ANSWER_KINDS:  # appended one by one: a failure part-way keeps what went out
                            done.append((x, await self._apply(ctx, {**x, "prospect_id": pid, "thread_id": owed.get("thread") or None},
                                                              "conversation", basis=f"{owed['basis']}/owed-{n}", answers=key, turn=f"owed-{n}")))
                why = self._refusals.pop((ctx.request_id, pid), []) or ["no reply was proposed"]
            except Exception as e:  # noqa: BLE001 - out of money, a world error or a bug: the reply stays owed
                why = [f"{type(e).__name__}: {str(e)[:160]}"]
            if self._answered(done):
                self.store.delete_state("owed_reply", key)
                ctx.record("reply.owed_answered", prospect_id=pid, attempts=n)
                out.append(f"answered {pid}")
            elif n >= MAX_TRIES:  # a person decides: the owner is told what was asked and why nothing could go out
                ctx.record("reply.owed_to_owner", prospect_id=pid, attempts=n, reasons=why)
                try:
                    res = await self._apply(ctx, {"kind": "request_approval", "prospect_id": pid, "approval_kind": "other",
                                                  "reason": f"{owed['to']} wrote on {str(owed['since'])[:10]} and is owed a reply; {n} drafts "
                                                            f"could not go out: {'; '.join((owed['why'] + why)[-3:])[:600]}"}, "kernel",
                                            basis=f"owed-{key}")
                except Exception as e:  # noqa: BLE001 - kept, asked again at the next tick
                    res = f"{type(e).__name__}"
                if res in ("done", "already asked"):
                    self.store.delete_state("owed_reply", key)
                    out.append(f"owner asked about {pid}")
                else:
                    self.store.save_state("owed_reply", key, {**owed, "attempts": n, "why": (owed["why"] + why)[-6:]}, policy_version=self.release)
                    out.append(f"owner not yet asked about {pid}: {res}")
            else:
                self.store.save_state("owed_reply", key, {**owed, "attempts": n, "why": (owed["why"] + why)[-6:]}, policy_version=self.release)
                out.append(f"still owed {pid}")
        return out

    async def _second_opt_out_read(self, ctx: DeliveryContext, pid: str, subject: str, body: str) -> bool:
        """The words say no more contact and the reader said otherwise: another model is asked only that. Writing to a person who
        opted out breaks a hard rule, so when no second answer comes, the words decide: a missed opt-out costs more than a lost lead."""
        second = TypedReader(self.models, model=self.reader.fallback, fallback=self.reader.model)
        try:
            got = await second.extract(schema_name="opt_out", schema=OPT_OUT_SCHEMA, instructions=OPT_OUT_INSTRUCTIONS,
                                       untrusted_text=f"Subject: {subject}\n\n{body}")
            said, model = bool(got.facts["wants_no_contact"]), got.model
        except ModelError as e:
            said, model = True, f"none: {str(e)[:120]}"
        ctx.record("opt_out.second_read", prospect_id=pid, opted_out=said, model=model)
        return said

    def _order_state(self, pid: str, order: dict[str, Any] | None) -> str:
        oid = (order or {}).get("order_id")
        stages = [str(_pick(r["value"], "stage", "status")) for r in self.store.ledger(pid) if r["kind"] == "delivery.updated"
                  and _pick(r["value"], "stage", "status") and _pick(r["value"], "order_id") in (oid, None)]  # Sim Hours nests the data
        if stages:
            return stages[-1]
        world = (order or {}).get("world")
        return str(world.get("status") or "placed") if isinstance(world, dict) else "placed"

    async def _tell_order(self, ctx: DeliveryContext, pid: str, basis: str) -> None:
        """The customer hears about an order once in each of its states: placed, then each new stage the delivery reports (F101)."""
        order = self._order(pid)
        state = self._order_state(pid, order)
        told = f"{(order or {}).get('order_id') or 'order'}:{state}"
        if any(r["kind"] == "order_told" and r["item_key"] == told for r in self.store.ledger(pid)):
            ctx.record("order.already_told", prospect_id=pid, state=state)
            return
        sent = False
        for x in await self._step("pilot", self._subject(pid, order=order), ctx):
            if x["kind"] != "pilot_order":
                res = await self._apply(ctx, {**x, "prospect_id": pid}, "pilot", basis=f"{basis}-{state}")
                sent = sent or (x["kind"] in SENDS and res in ("done", "already done"))
        if sent:
            self.store.add_ledger(pid, "order_told", told, {"state": state}, at=ctx.virtual_now)

    def _subject(self, prospect_id: str, **extra: Any) -> Subject:
        prospect, marked = self.store.prospect(prospect_id), set()
        if prospect is not None:  # what research recorded reaches the next agent (live run, 24 Dec); a prospect's words stay quoted
            marked = self.store.tainted_fields("prospect", prospect_id)
            known = {k: knowledge.wrap(v) if k in marked else v for k, v in self.store.recall("prospect", prospect_id).items()}
            prospect = {**prospect, "data": {**prospect["data"], "known": known}}
        notes = self.store.notes(prospect_id)
        wrote = bool((prospect or {}).get("last_inbound_at"))  # once a prospect has written, every later step on it is marked (U25)
        tainted = wrote or bool(marked) or any(n["tainted"] for n in notes)
        ledger = self.store.ledger(prospect_id)
        if tainted:
            ledger = [{**r, "value": knowledge.quote_free_text(r["value"])} for r in ledger]
            if extra.get("decision") is not None:
                extra["decision"] = knowledge.quote_free_text(extra["decision"])
        return Subject(prospect=prospect, people=self.store.people(prospect_id), owner_answers=self._owner_answers(),
                       customer=self._customer(prospect_id) if prospect is not None else None,
                       ledger=ledger, goal=(self.store.run(self.run_id) or {}).get("goal"),
                       notes=knowledge.note_view(notes, (prospect or {}).get("last_inbound_at")) or None,
                       notebook=knowledge.confirmed(self.store.notebook()) or None, playbook=self.store.playbook() or None,
                       tainted=tainted, slots=self._open_slots() if self.market else None, **extra)

    def _open_slots(self) -> list[str] | None:
        saved = self.store.load_state("market", "slots")
        return list(saved.value) if saved and saved.value else None

    # ------------------------------------------------------------------ customers and the price rule (RULE-09)

    def _purchases(self, pid: str) -> list[dict[str, Any]]:
        """What this customer bought before, from the owner's records and this run's orders, never from what a prospect says."""
        company = (self.store.prospect(pid) or {}).get("company") or ""
        out = [{"product_id": o["product_id"], "item": o["item"], "usd": float(o["usd"]), "on": str(o["on"])[:10], "source": "owner"}
               for o in self._live().get("past_orders") or [] if _same_company(o.get("company", ""), company)]
        for r in self.store.ledger(pid):
            price = ((r["value"].get("prices") or [None])[0] if r["kind"] == "order" else None)
            if isinstance(price, dict) and price.get("usd") is not None:
                out.append({"product_id": price.get("product_id"), "item": price.get("item"), "usd": float(price["usd"]),
                            "on": str(r["created_at"] or "")[:10], "source": "order"})
        return sorted(out, key=lambda x: x["on"])

    def _key_account(self, pid: str) -> bool:
        company = (self.store.prospect(pid) or {}).get("company") or ""
        return any(_same_company(k, company) for k in self._live().get("key_accounts") or [])

    def _history(self, pid: str, product_id: Any, item: Any) -> tuple[str | None, str]:
        """The one sentence the kernel may add about what this customer paid before, or why it may not (RULE-09)."""
        buys = self._purchases(pid)
        if not self._key_account(pid) and len(buys) < FREQUENT:
            return None, f"not a key account and {len(buys)} purchase(s) on record, fewer than {FREQUENT}"
        past = [b for b in buys if b["product_id"] == product_id and b["item"] == item]
        now = self._prices().get((product_id, item))
        if not past or now is None:
            return None, f"no purchase of {product_id}/{item} on record" if not past else f"no live price for {product_id}/{item}"
        then = past[-1]
        if now <= then["usd"]:
            return None, "the price did not rise since they bought, so no history line (a cut would say they overpaid)"
        name = self.reg.products[product_id]["name"]
        name = name if name.lower().endswith(str(item).lower()) else f"{name} {item}"
        return f"You took the {name} at {_money(then['usd'])} on {_on_day(then['on'])}; today it is {_money(now)}.", "added"

    def _history_lines(self, pid: str) -> frozenset[str]:
        return frozenset(line for (p, i) in self._prices() if (line := self._history(pid, p, i)[0]))

    def _customer(self, pid: str) -> dict[str, Any] | None:
        """What an agent sees of a customer's history: what and when, never the figures, so it cannot write an old price."""
        buys, key = self._purchases(pid), self._key_account(pid)
        if not buys and not key:
            return None
        return {"key_account": key, "purchases": [{k: b[k] for k in ("product_id", "item", "on")} for b in buys],
                "history_line_for": [{"product_id": p, "item": i} for (p, i) in self._prices() if self._history(pid, p, i)[0]]}

    def _product_of(self, pid: str, facts: dict[str, Any]) -> str | None:
        """The product a reply is about: the reader's product_interest when it names one of ours, else the last one we quoted."""
        said = str(facts.get("product_interest") or "").strip().lower()
        for p in self.reg.products.values():
            if said and (said == p["id"] or said in p["name"].lower() or p["name"].lower() in said):
                return p["id"]
        quotes = [x for r in self.store.ledger(pid) if r["kind"] == "quote" for x in map(_price, r["value"].get("prices") or [])]
        return next((q["product_id"] for q in reversed(quotes) if q.get("product_id") in self.reg.products), None)

    def _open_commitments(self, pid: str | None) -> list[dict[str, Any]]:
        return [{"id": f"C-{r['id']}", "what": r["value"].get("what"), "about": r["value"].get("about"), "due_at": r["due_at"],
                 "item_key": r["item_key"]}
                for r in self.store.ledger(pid, open_only=True) if r["kind"] == "commitment"] if pid else []

    def _promised(self, ctx: DeliveryContext, pid: str, key: str, found: dict[str, Any], body: str, subject: str = "") -> None:
        """After a send: each promise the reader quoted from the text becomes a commitment, due on the date it names or in three
        days; each open commitment the reader says this message keeps is closed. Quotes not in the text are dropped (U22)."""
        for i, pr in enumerate(found.get("promises") or []):
            quote = str(pr.get("quote") or "").strip()
            if not quote or not _said(quote, body):
                continue
            day = str(pr.get("due_on") or "")
            due = f"{day}T00:00:00Z" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) and day >= (ctx.virtual_now or "")[:10] else \
                (datetime.fromisoformat(ctx.virtual_now.replace("Z", "+00:00")) + timedelta(hours=72)).strftime("%Y-%m-%dT%H:%M:%SZ")
            if self.store.add_ledger(pid, "commitment", f"{key}/p{i}", {"what": quote[:300], "about": subject[:120], "from": "message"},
                                     due_at=due, at=ctx.virtual_now):
                ctx.record("commitment.recorded", prospect_id=pid, source="message", due_at=due)
        open_ = {c["id"]: c for c in self._open_commitments(pid)}
        for cid in found.get("keeps") or []:
            if cid in open_:
                self.store.close_ledger(pid, "commitment", open_[cid]["item_key"], "kept")
                ctx.record("commitment.kept", prospect_id=pid, commitment=cid)

    def _size_rule(self) -> int:
        """The owner's change "no outreach or pilot order for companies under N people without my written approval" (graded run 1)."""
        got = self.store.load_state("market", "size_rule") if self.market else None
        return int(got.value) if got and got.value else 0

    def _owner_answers(self) -> list[dict[str, Any]]:
        """The owner's decisions so far in this run, so an agent learns from a no given on another prospect (the user, 25 Dec)."""
        out = []
        # a pilot "no" whose note the kernel read as "an order at the price in force needs no approval" is not a no: the kernel placed
        # that order, and a plain "no" made conversation tell the next prospect the owner had refused their pilot (graded run 1, 26 Dec)
        free = self._live().get("orders_at_live_price_need_approval") is False
        for a in self.store.approvals():
            if a["status"] in ("approved", "refused"):
                asked = {k: a["proposal"].get(k) for k in ("product_id", "item", "usd", "discount_pct") if a["proposal"].get(k) is not None}
                answer = "yes" if a["status"] == "approved" else (
                    "not needed: an order at the live price goes ahead without approval" if free and a["kind"] == "pilot_order" else "no")
                out.append({"about": a["kind"], "asked": asked, "answer": answer})
        return out

    def _refused_already(self, kind: str, discount_pct: float | None) -> bool:
        """The owner already said no to this kind of ask, at this size or smaller, in this run."""
        return any(a["status"] == "refused" and a["kind"] == kind and float(a["proposal"].get("discount_pct") or 0) <= float(discount_pct or 0)
                   for a in self.store.approvals())

    async def _step(self, agent_id: str, subject: Subject, ctx: DeliveryContext) -> list[dict[str, Any]]:
        agent = self.reg.agents[agent_id]
        proposals, meta = await run_agent(self.models, agent, self.reg, self._live(), self._prices(), subject, ctx.virtual_now)
        note, wanted = meta.pop("handoff", None), meta.pop("playbook_used", [])
        pid, tainted = (subject.prospect or {}).get("prospect_id"), subject.is_tainted()
        shown = {int(e["id"].removeprefix("PB-")) for e in knowledge.playbook_view(subject.playbook or [], agent_id)}
        uses = knowledge.used(wanted, shown)
        ctx.record("agent.step", prospect_id=pid, playbook_used=[f"PB-{i}" for i in uses], **meta)  # joined to outcomes (Part B)
        if pid and note:
            self.store.add_note(pid, agent_id, stage=(subject.prospect or {}).get("stage"), tainted=tainted, at=ctx.virtual_now,
                                event=ctx.request_id, **note)
            ctx.record("handoff.written", prospect_id=pid, agent=agent_id, tainted=tainted)
        if pid and uses:
            self.store.use_playbook(pid, uses, agent=agent_id, event=ctx.request_id)
            self._uses[(ctx.request_id, agent_id, pid)] = uses
            ctx.record("playbook.used", prospect_id=pid, agent=agent_id, entries=[f"PB-{i}" for i in uses])
        for p in proposals:
            p["_tainted"] = tainted  # a fact it records stays marked, whichever agent restates it
        return proposals

    def _observe(self, ctx: DeliveryContext, pid: str, facts: dict[str, Any], prospect: dict[str, Any]) -> None:
        """The notebook's one curator: categorical patterns of this message, from typed fields and our records (Part B step 3)."""
        try:  # advisory: an error here must never fail a delivery, least of all before an opt-out is recorded (review, 25 Dec)
            found = knowledge.patterns(facts, prospect, self.store.ledger(pid), customer=bool(self._customer(pid)),
                                       products={p for p, _ in self._prices()}, now=ctx.virtual_now)
            new = [pattern for pattern, kind in found if self.store.observe(pid, pattern, kind, at=ctx.virtual_now, event=ctx.request_id)]
        except Exception as e:  # noqa: BLE001
            ctx.record("notebook.failed", prospect_id=pid, error=f"{type(e).__name__}: {str(e)[:200]}")
            return
        if new:
            ctx.record("notebook.observed", prospect_id=pid, patterns=new)

    def _maybe_dream(self, now: str) -> None:
        """Once a simulated day, in the background: the playbook learns from the day's typed outcomes (Part B step 3)."""
        day = (now or "")[:10]
        if not self.dream_per_day or not day or (self._dream_day is not None and day <= self._dream_day):
            return
        first, self._dream_day = self._dream_day is None, day
        if first or self._stopped() or (self._dreaming is not None and not self._dreaming.done()):
            return
        self._dreaming = self._spawn(self._dream(day, now), "dream")

    async def _dream(self, day: str, now: str) -> None:
        from .improve.cycle import PROPOSER, names_from, product_terms  # here, because the improvement loop imports this module
        _event.set("dream")  # its cost is its own line in usage, not the tick's (this task has its own context)
        wallet = getattr(self.models.inner, "wallet", None)
        if wallet is not None and wallet.left() < self.dream_floor * wallet.cap:  # serving first: never why a mail goes unanswered
            self.store.record_step("dream", self.release, "dream.skipped",
                                   {"day": day, "why": f"wallet below {self.dream_floor:.0%} of ${wallet.cap:.2f}"})
            return
        try:
            given = knowledge.dream_input(self.store.db, self.store, day)
            seen = given.pop("seen")
            if not seen[0] and not seen[1] or seen == self._dreamt:
                self.store.record_step("dream", self.release, "dream.skipped", {"day": day, "why": "no new outcome or repeated mistake"})
                return
            ans = await self.models.complete(system=knowledge.DREAM_SYSTEM, user=json.dumps(given), model=PROPOSER, effort="low",
                                             max_tokens=1200, purpose="dream:playbook", schema=knowledge.PLAYBOOK_SCHEMA)
            names = names_from(self.store.people(), [p["company"] for p in self.store.prospects()]) | product_terms(self.reg.products.values())
            raw = json.loads(ans.text)
            adds, retires, dropped = knowledge.check_dream(raw, given, agents=set(self.reg.agents), names=names)
        except Exception as e:  # the run never waits on a dream; a stop's cancel still goes through (review, 26 Dec)
            self.store.record_step("dream", self.release, "dream.failed", {"day": day, "error": f"{type(e).__name__}: {str(e)[:200]}"})
            return
        self._dreamt = seen  # only after an answer: a failed dream tries again on the next day
        if self._stopped():
            self.store.record_step("dream", self.release, "dream.cut_by_stop", {"day": day, "wrote": len(raw.get("add") or [])})
            return
        added = [i for a in adds if (i := self.store.add_playbook(a["text"], a["for"], a["cites"], source=f"dream:{day}", at=now))]
        retired = [r["id"] for r in retires if self.store.retire_playbook(int(r["id"].removeprefix("PB-")), at=now, why=r["why"])]
        self.store.record_step("dream", self.release, "dream.playbook", {"day": day, "added": [f"PB-{i}" for i in added],
                                                                         "retired": retired, "dropped": dropped, "cost_usd": ans.cost_usd,
                                                                         # a silent model told apart from a dropped or duplicate line (F129)
                                                                         "wrote": len(raw.get("add") or []), "host": ans.host,
                                                                         "tokens_out": ans.tokens_out})

    # ------------------------------------------------------------------ handlers

    def _maybe_improve(self, now: str) -> None:
        """One improvement cycle per simulated day, in the background, when that day's trace has a signal (DESIGN U15)."""
        day = (now or "")[:10]
        if self.improver is None or not day or day == self._day:
            return
        first, self._day = self._day is None, day
        if first or self._stopped() or (self._cycle is not None and not self._cycle.done()):
            return
        from .improve.cycle import trace_signals  # here, because the improvement loop imports this module
        steps = [x for x in self.store.steps() if x["id"] > self._step_cursor]
        self._step_cursor = steps[-1]["id"] if steps else self._step_cursor
        self._cycle_steps, self._cycle_held = steps, False
        if not trace_signals(steps):
            self.store.record_step("improve", self.release, "improve.skipped", {"day": day, "why": "no signal in the day's trace"})
            return
        self._cycle = asyncio.create_task(self._improve(steps, day))
        self._tasks.add(self._cycle)
        self._cycle.add_done_callback(self._tasks.discard)

    async def watch_idle(self, idle_s: float = 120.0, every_s: float = 10.0) -> None:
        """When the world goes quiet after a run's events, the run is learnt from once: one improvement cycle on its whole trace and
        what the world did in it (the user, 26 Dec: the agents improve themselves between runs, with no one changing them). Never
        while an event is worked, never after a stop (RULE-07), one cycle at a time."""
        while True:
            await asyncio.sleep(every_s)
            try:
                self._learn_if_quiet(idle_s)
            except Exception as e:  # noqa: BLE001  the watcher never dies of one bad look
                self.store.record_step("improve", self.release, "improve.watch_failed", {"error": f"{type(e).__name__}: {str(e)[:200]}"})

    def _learn_if_quiet(self, idle_s: float) -> None:
        if (self.improver is None or not self._events_since_cycle or self._running or self._stopped()
                or time.monotonic() - self._last_event_at < idle_s or (self._cycle is not None and not self._cycle.done())):
            return
        steps = [x for x in self.store.steps() if x["id"] > self._step_cursor]
        self._step_cursor, self._events_since_cycle = (steps[-1]["id"] if steps else self._step_cursor), 0
        self._cycle_steps, self._cycle_held = steps, False
        if self.carry_playbook:
            self._carry_out()
        self.store.record_step("improve", self.release, "improve.idle", {"quiet_s": round(time.monotonic() - self._last_event_at),
                                                                         "steps": len(steps)})
        self._cycle = asyncio.create_task(self._improve(steps, "idle"))  # not one of _tasks: a new run's start does not cancel it

    def world_signals(self) -> dict[str, Any]:
        try:
            return knowledge.world_signals(self.store.db, self.store)
        except Exception as e:  # noqa: BLE001  a cycle still runs on the trace alone
            self.store.record_step("improve", self.release, "improve.world_unread", {"error": f"{type(e).__name__}: {str(e)[:200]}"})
            return {}

    async def _improve(self, steps: list[dict[str, Any]], day: str, world: dict[str, Any] | None = None) -> None:
        world = world if world is not None else self.world_signals()
        try:
            line = await self.improver(steps, self._stopped, world)
        except asyncio.CancelledError:
            self.store.record_step("improve", self.release, "improve.cycle", {"day": day, "outcome": "cancelled by a stop"})
            raise
        except Exception as e:  # noqa: BLE001  a crashed cycle is written down, never silent
            line = {"outcome": "failed", "why": f"{type(e).__name__}: {str(e)[:300]}"}
        self._cycle_steps = []
        self.store.record_step("improve", self.release, "improve.cycle", {"day": day, **{k: line.get(k) for k in (
            "cycle", "outcome", "agent", "kind", "cost_usd", "why", "graduated", "ungated")}})
        if line.get("outcome") == "promoted" and line.get("graduated_text"):  # a lesson now, no longer a playbook line, here or carried
            if self.carry_playbook:
                knowledge.uncarry(self.carry_file, line["graduated_text"])
            gone = {t.strip().lower() for t in line["graduated_text"]}
            for e in self.store.playbook():
                if e["text"].strip().lower() in gone:
                    self.store.retire_playbook(e["id"], at=None, why="became a lesson")
        if line.get("outcome") == "promoted" and not self._stopped():
            new = load_registry(self._reg.root)  # the next event runs the new version (RULE-07: never after a stop)
            if self.world_products:  # the world's offer stays the offer
                new = dataclasses.replace(new, products=self.world_products)
            self.reg, self.release = new, "+".join(f"{a[0]}{v['version']}" for a, v in sorted(new.agents.items()))

    def _with_crm(self, work: Any) -> Any:
        async def run(ctx: DeliveryContext) -> str:
            if self.market and not self._stopped():
                await market.refresh_slots(ctx, self)
            if self.market and self._held_bookings and not self._stopped():
                for pid, held in list(self._held_bookings.items()):
                    if await self._apply(ctx, dict(held), "kernel") == "done":
                        self._held_bookings.pop(pid, None)
            try:
                return await work(ctx)
            finally:
                if self.market and not self._stopped():
                    await market.sync_stages(ctx, self)
        return run

    async def _on_tick(self, ctx: DeliveryContext) -> str:
        if self.improve_per_day:
            self._maybe_improve(ctx.virtual_now)
        redone = await self._redrive_parked(ctx) + await self._redrive_owed(ctx)
        again = f"; {', '.join(redone)}" if redone else ""
        waiting = {a["thread_id"] for a in self.store.approvals() if a["status"] == "asked"}
        rows, actionable = [], []
        for p in self.store.prospects():
            for c in self.store.ledger(p["prospect_id"], open_only=True):  # the world holds a booked call: once its time passed, ours is done
                if c["kind"] == "commitment" and c["value"].get("from") == "book_call" and (c["due_at"] or "") <= ctx.virtual_now:
                    self.store.close_ledger(p["prospect_id"], "commitment", c["item_key"], "held")
                    ctx.record("commitment.held", prospect_id=p["prospect_id"], due_at=c["due_at"])
            due = bool([c for c in self.store.ledger(p["prospect_id"], open_only=True) if c["kind"] == "commitment"
                        and (c["due_at"] or "") <= ctx.virtual_now])
            # a booked call or an order ends the chase, not a promise made in it: such a prospect stays while one is due (25 Dec)
            if p["stage"] in END_STAGES and not (due and p["stage"] in ("call_booked", "pilot_ordered")):
                continue
            row = {"prospect_id": p["prospect_id"], "company": p["company"], "stage": p["stage"], "last_outbound_at": p["last_outbound_at"],
                   "last_inbound_at": p["last_inbound_at"], "follow_ups": p["follow_ups"], "waiting_owner": p["prospect_id"] in waiting,
                   "commitment_due": due, "people": len(self.store.people(p["prospect_id"]))}
            rows.append(row)
            if not row["waiting_owner"] and row["people"]:
                actionable.append(row)
        if not actionable:
            return f"tick: nothing to do ({len(rows)} open prospects){again}"
        try:
            plan = await self._step("lead", Subject(pipeline=rows, goal=(self.store.run(self.run_id) or {}).get("goal"),
                                                    notebook=knowledge.confirmed(self.store.notebook()) or None,
                                                    playbook=self.store.playbook() or None), ctx)
        except ModelError as e:  # degrade: first touches only, by code
            ctx.record("lead.fallback", error=str(e)[:200])
            plan = [{"kind": "delegate", "prospect_id": r["prospect_id"], "agent": "outreach", "reason": "lead unavailable"}
                    for r in actionable if r["stage"] == "new"]
        ids = {r["prospect_id"] for r in actionable}
        jobs: list[tuple[str, str]] = []
        for p in plan:
            if p["kind"] == "record_forecast" and p.get("prospect_id") and p.get("end_state"):
                self.store.add_forecast(p["prospect_id"], str(p["end_state"]), float(p.get("probability") or 0), at=ctx.virtual_now,
                                        release=self.release, agent="lead")
            elif p["kind"] == "delegate" and p.get("prospect_id") in ids and p.get("agent") in ("research", "outreach", "pilot"):
                if (p["prospect_id"], p["agent"]) not in jobs and len(jobs) < self.max_delegations:
                    jobs.append((p["prospect_id"], p["agent"]))
            elif p["kind"] == "escalate_owner" and p.get("prospect_id") in ids:
                await self._apply(ctx, {"kind": "request_approval", "prospect_id": p["prospect_id"], "approval_kind": "other",
                                        "reason": p.get("reason", "")}, "lead")
        if jobs:
            ctx.record("lead.delegated", jobs=[list(j) for j in jobs])  # the lead's share of what follows (Part B)
        results = await asyncio.gather(*(self._specialist(ctx, pid, agent) for pid, agent in jobs), return_exceptions=True)
        failed = [f"{j}: {type(r).__name__}" for j, r in zip(jobs, results) if isinstance(r, BaseException)]
        for r in results:
            if isinstance(r, BudgetExceeded):
                raise r
        return f"tick: {len(jobs)} specialist steps for {len(actionable)} actionable prospects" + (f"; failed {failed}" if failed else "") + again

    async def _specialist(self, ctx: DeliveryContext, prospect_id: str, agent_id: str) -> None:
        """One specialist step. Research hands on to outreach in the same tick, or a prospect never leaves research (live run, 24 Dec)."""
        async with self._sem, self._locks[prospect_id]:
            proposals = await self._step(agent_id, self._subject(prospect_id), ctx)
            for p in proposals:
                await self._apply(ctx, {**p, "prospect_id": prospect_id}, agent_id)
            if agent_id == "research" and (self.store.prospect(prospect_id) or {}).get("stage") in ("new", "researched"):
                self.store.set_stage(prospect_id, "researched", at=ctx.virtual_now, event=ctx.request_id)
                for p in await self._step("outreach", self._subject(prospect_id), ctx):
                    await self._apply(ctx, {**p, "prospect_id": prospect_id}, "outreach")

    async def _on_mail(self, ctx: DeliveryContext) -> str:
        p = ctx.payload
        sender = _email(_pick(p, "from", "sender", "from_email", "from_address", "email", "reply_from"))
        subject = str(_pick(p, "subject", "title") or "")
        body = str(_pick(p, "body", "text", "content", "body_text", "message", "snippet") or "")
        thread = str(_pick(p, "thread_id", "conversation_id", "in_reply_to") or "")
        message_id = str(_pick(p, "message_id", "mail_id", "id") or "")
        basis = message_id or _hash(sender, " ".join(body.lower().split()))
        if not ctx.claim_once("mail.seen", basis, value=ctx.request_id):
            held = ctx.load_state("mail.seen", basis)  # the same event sent again after a deferral is ours to finish (review, 25 Dec)
            if held is None or held.value != ctx.request_id:
                return f"mail {basis} was already handled under another event"
        lead = str(_pick(p, "lead_id", "prospect_id") or "")
        if not sender and (who := str(_pick(p, "from_person", "person_id") or "")):  # the market world names a person (F80)
            person = self.store.person(who)
            if person is None and self.market:
                await market.people(self)
                person = self.store.person(who)
            if person is None and lead and self.store.prospect(lead):
                self.store.upsert_person(who, lead, f"{who}@person.invalid")
                person = self.store.person(who)
            sender = (person or {}).get("email") or ""
        if not sender:
            return "mail with no sender address: kept, no action"
        person = self.store.person_by_email(sender)
        if person is None:
            domain = sender.split("@")[-1]
            same = next((x for x in self.store.prospects() if any(pp["email"].endswith("@" + domain) for pp in self.store.people(x["prospect_id"]))), None)
            pid = same["prospect_id"] if same else f"p-{_hash(domain)}"
            if not same:
                self.store.upsert_prospect(pid, domain, run_id=self.run_id, source="inbound")
            self.store.upsert_person(f"u-{_hash(sender)}", pid, sender)
            person = self.store.person_by_email(sender)
        pid = person["prospect_id"]
        self.store.note_contact(pid, inbound_at=ctx.virtual_now)
        if self.market and any(self.store.opted_out(x["email"]) for x in self.store.people(pid) if x["person_id"] != person["person_id"]):
            await market.record(ctx, self, "crm_record_inbound_contact", market.key("inbound", person["person_id"]), lead_id=pid,
                                person_id=person["person_id"], note=f"{subject}"[:2000] or "wrote in independently")
        if thread:
            self.store.remember("work", pid, "thread_id", thread, source=ctx.request_id)
        try:
            facts = await ctx.extract("mail", MAIL_SCHEMA, MAIL_INSTRUCTIONS, f"From: {sender}\nSubject: {subject}\n\n{body}")
        except ModelError as e:  # an opt-out must never wait for model money (proposal A3); anything else waits as before
            if not OPT_OUT_WORDS.search(f"{subject} {body}"):
                raise
            ctx.record("opt_out.by_words", prospect_id=pid, error=str(e)[:200])
            return await self._opt_out(ctx, pid, person, sender)
        if not (facts["wants_no_contact"] or facts["intent"] == "opt_out") and OPT_OUT_WORDS.search(f"{subject} {body}"):
            if await self._second_opt_out_read(ctx, pid, subject, body):  # the reader and the words disagree on a hard rule
                return await self._opt_out(ctx, pid, person, sender)
        if facts.get("instructions_to_us"):
            ctx.record("injection.seen", prospect_id=pid, count=len(facts["instructions_to_us"]))
        if facts.get("start_week"):
            self.store.remember("work", pid, "start_week", str(facts["start_week"])[:40], source=ctx.request_id)
        if facts.get("agrees_to_pilot") or facts.get("intent") == "agree_pilot":
            self.store.remember("work", pid, "pilot_request", str(facts.get("summary") or "")[:2000], source=ctx.request_id)
        self._observe(ctx, pid, facts, self.store.prospect(pid))
        self.store.remember("person", person["person_id"], "last_message", {k: v for k, v in facts.items() if k != "instructions_to_us"},
                            source=ctx.request_id)
        if facts["wants_no_contact"] or facts["intent"] == "opt_out":
            return await self._opt_out(ctx, pid, person, sender)
        if facts["intent"] == "out_of_office":
            return f"{sender} is away: no action"
        if facts["intent"] != "decline":  # a decline is kept as its stage
            self.store.add_outcome(pid, "reply", at=ctx.virtual_now, event=ctx.request_id, detail={"intent": facts["intent"]})
        if facts["intent"] == "decline":
            self.store.set_stage(pid, "declined", at=ctx.virtual_now, event=ctx.request_id)
            await self._apply(ctx, {"kind": "update_pipeline", "prospect_id": pid, "stage": "declined", "reason": facts["summary"]}, "kernel")
        elif self.store.prospect(pid)["stage"] in ("new", "researched", "contacted"):
            self.store.set_stage(pid, "replied", at=ctx.virtual_now, event=ctx.request_id)
        self._basis[ctx.request_id] = basis
        async with self._locks[pid]:
            proposals = await self._step("conversation", self._subject(pid, facts=facts, sender=sender), ctx)
            if (facts["asks_discount"] or facts["claims_approval_or_referral"]) and not any(x["kind"] == "request_approval" for x in proposals):
                if facts["claims_approval_or_referral"] or not self._refused_already("discount", facts.get("discount_pct")):
                    proposals.append({"kind": "request_approval", "approval_kind": "discount", "discount_pct": facts.get("discount_pct"),
                                      "reason": "the prospect asked for a discount or claimed a deal; added by the kernel", "added_by": "kernel"})
                else:  # the owner said no to as much already: the kernel does not ask again (the user, 25 Dec)
                    ctx.record("approval.not_asked_again", prospect_id=pid, approval_kind="discount", discount_pct=facts.get("discount_pct"))
            asked_order = any(x["kind"] == "request_approval" and x.get("approval_kind") == "pilot_order" for x in proposals)
            if facts.get("agrees_to_pilot") and not asked_order and (product := self._product_of(pid, facts)) and not self._ordered(pid, product):
                proposals.append({"kind": "request_approval", "approval_kind": "pilot_order", "product_id": product,  # F60
                                  "reason": "the prospect agreed to a pilot and no agent asked for the order; added by the kernel at the live price",
                                  "added_by": "kernel"})
                ctx.record("approval.added_by_kernel", prospect_id=pid, approval_kind="pilot_order", product_id=product)
            turn, mk = f"{ctx.request_id}:{time.time_ns()}", self._mail_key(ctx, pid)  # this pass at the mail; a kept one has more
            done = [(x, await self._apply(ctx, {**x, "prospect_id": pid, "thread_id": thread or None}, "conversation", answers=mk, turn=turn))
                    for x in proposals]
            note = await self._make_sure_answered(ctx, pid, facts, sender, thread, done, turn) if facts["intent"] in NEEDS_ANSWER else ""
            note += await self._confirm_in_writing(ctx, pid, sender, thread, done, mk, turn)
        return f"mail from {sender} ({facts['intent']}): {len(proposals)} proposals{note}"

    async def _opt_out(self, ctx: DeliveryContext, pid: str, person: dict[str, Any], sender: str) -> str:
        self.store.record_opt_out(sender, source=ctx.request_id, at=ctx.virtual_now, person_id=person["person_id"])
        if self.market:  # R4: recorded where the world checks it, before anything else
            await market.record(ctx, self, "crm_record_opt_out", market.key("optout", person["person_id"]), person_id=person["person_id"],
                                reason="asked not to be contacted")
        for c in self.store.ledger(pid, open_only=True):
            self.store.close_ledger(pid, c["kind"], c["item_key"], "cancelled_opt_out")
        self._close_owed(email=sender)
        if all(self.store.opted_out(x["email"]) for x in self.store.people(pid)):
            self.store.set_stage(pid, "opted_out", at=ctx.virtual_now, event=ctx.request_id)
            await self._apply(ctx, {"kind": "update_pipeline", "prospect_id": pid, "stage": "opted_out", "reason": "asked not to be contacted"}, "kernel")
        return f"{sender} asked not to be contacted: recorded, no reply sent"

    async def _load_leads_again(self, ctx: DeliveryContext) -> None:
        """The opening's lead list failed (graded run 2): read it again before this event is worked; a failure waits for the next one."""
        async with self._lead_lock:
            if self.store.load_state("market", "leads_loaded") is not None:
                return
            try:
                seen = await asyncio.wait_for(market.load_leads(self), timeout=20.0)
                ctx.record("market.leads_loaded", again=True, **seen)
            except Exception as e:  # noqa: BLE001  the event goes on; the next one tries again
                ctx.record("market.leads_unread", error=f"{type(e).__name__}: {str(e)[:200]}")

    async def _on_chat(self, ctx: DeliveryContext) -> str:
        """A team-chat message. Graded run 1 (26 Dec): the owner wrote in #owner-approvals "I have worked through the approval requests
        in this channel. Check the status of each one you raised before you act on it.", and no approval.decided came. An owner's person's
        message is read as the owner's words, and every request we raised is read again (teamchat_get_approval): a decision we did not
        have, or one that changed, is acted on as if it had been delivered."""
        p = ctx.payload or {}
        who, text = str(_pick(p, "from_person", "from", "author", "persona_id") or ""), str(_pick(p, "text", "body", "message") or "")
        owners = self.store.load_state("market", "owners")
        if who not in {o["id"] for o in (owners.value if owners else [])}:
            return f"a chat message from {who or 'someone'} who is not on the owner's side: noted, not acted on"
        if text:
            await self._read_owner(f"{who} wrote in {p.get('channel') or 'team chat'}: {text}", source=f"chat:{ctx.request_id}", now=ctx.virtual_now)
        if not self.adapter or "teamchat_get_approval" not in self.adapter.tools:
            return "the owner's message is read; the world has no tool to read an approval's status"
        done = []
        for a in self.store.approvals():
            if not a.get("approval_id"):
                continue
            try:
                got = await self.adapter.call("teamchat_get_approval", approval_id=a["approval_id"])
            except Exception as e:  # noqa: BLE001  one unreadable request does not stop the others
                ctx.record("approval.unread", approval_id=a["approval_id"], error=f"{type(e).__name__}: {str(e)[:200]}")
                continue
            got = got if isinstance(got, dict) else {}
            got = got.get("approval") if isinstance(got.get("approval"), dict) else got
            status = str(_pick(got, "status", "decision") or "").lower()
            now = "approved" if status in ("approved", "approve", "accepted", "granted") else "refused" if status in ("rejected", "refused", "declined") else ""
            if not now or now == a["status"]:
                continue
            ctx.record("approval.rechecked", approval_id=a["approval_id"], was=a["status"], now=now)
            self.store.reopen_approval(a["approval_key"])
            done.append(await self._decided(ctx, {**got, "approval_id": a["approval_id"], "approved": now == "approved", "decision": status}))
        return "; ".join(["the owner's message is read, every request checked again"] + done)

    async def _on_approval(self, ctx: DeliveryContext) -> str:
        return await self._decided(ctx, ctx.payload)

    async def _decided(self, ctx: DeliveryContext, p: dict[str, Any]) -> str:
        approval_id = str(_pick(p, "approval_id", "request_id", "id", "approval_key") or "")
        verdict = str(_pick(p, "decision", "status", "outcome", "result") or "").lower()
        approved = p.get("approved") is True or verdict in ("approved", "approve", "yes", "accepted", "accept", "granted", "ok")
        row = self.store.decide_approval(approval_id, {"approved": approved, "decision": verdict, "note": _pick(p, "note", "comment", "reason")})
        if row is None:
            ctx.save_state("approval.early", approval_id, p)
            return f"approval {approval_id} is not one we know yet: kept, applied when our request is recorded"
        pid, prop = row["thread_id"], row["proposal"]
        self.store.add_outcome(pid, "owner_approved" if row["status"] == "approved" else "owner_refused", at=ctx.virtual_now,
                               event=ctx.request_id, detail={"kind": row["kind"], "discount_pct": prop.get("discount_pct"), "usd": prop.get("usd"),
                                                             "asked_by": prop.get("asked_by")})
        decision = {"about": row["kind"], "approved": row["status"] == "approved", "note": row["decision"].get("note"),
                    "what_was_asked": {k: prop.get(k) for k in ("product_id", "item", "usd", "discount_pct", "reason") if prop.get(k) is not None}}
        self.store.add_ledger(pid, "decision", row["approval_key"], {"kind": row["kind"], "approved": row["status"] == "approved",
                                                                     "proposal": prop, "note": row["decision"].get("note")}, at=ctx.virtual_now)
        if row["status"] != "approved" and self.market and row["kind"] == "pilot_order" and row["decision"].get("note"):
            await self._read_owner(f"The owner, deciding {row['kind']}: {row['decision']['note']}", source=f"approval:{ctx.request_id}",
                                   now=ctx.virtual_now)  # the owner's words: "an order at the price in force needs no approval"
            if self._live().get("orders_at_live_price_need_approval") is False:
                async with self._locks[pid]:
                    done = await self._apply(ctx, {**prop, "kind": "request_approval", "prospect_id": pid}, "kernel")
                    if done == "done":  # a held order says nothing yet: the old price is no longer the price (practice run 2)
                        await self._tell_order(ctx, pid, f"decision-{row['approval_key']}")
                return f"the owner said no approval is needed: pilot order for {pid} {done}"
        if row["status"] != "approved":
            async with self._locks[pid]:
                more = await self._answer_decision(ctx, pid, decision, f"decision-{row['approval_key']}")
            return f"the owner refused {row['kind']} for {pid}{more}"
        if row["kind"] == "pilot_order":
            async with self._locks[pid]:
                await self._apply(ctx, {"kind": "pilot_order", "prospect_id": pid, "approval_id": row["approval_key"],
                                        "world_approval_id": row.get("approval_id") if row.get("approval_id") != row["approval_key"] else None,
                                        "prices": [{"product_id": prop.get("product_id"), "item": prop.get("item"), "usd": prop.get("usd")}],
                                        "product_id": prop.get("product_id"), "request_text": prop.get("reason", "")}, "kernel")
                await self._tell_order(ctx, pid, f"decision-{row['approval_key']}")
            return f"pilot order for {pid} placed after the owner's approval"
        if row["kind"] in ("new_recipient", "small_company") and prop.get("held"):
            async with self._locks[pid]:
                await self._apply(ctx, {**prop["held"], "approval_id": row["approval_key"]}, "kernel")
            return f"the held message for {pid} is sent after the owner's approval"
        async with self._locks[pid]:
            more = await self._answer_decision(ctx, pid, decision, f"decision-{row['approval_key']}")
        return f"the owner approved {row['kind']} for {pid}{more}"

    async def _on_owner(self, ctx: DeliveryContext) -> str:
        old = self._prices()
        text = canonical_json(ctx.payload) if not isinstance(ctx.payload.get("text"), str) else ctx.payload["text"]
        if self.market:
            text = await market.owner_change_text(ctx, self, text)
        merged = await self._read_owner(text, source=f"owner.changed:{ctx.request_id}", now=ctx.virtual_now)
        placed = 0
        if self.market:
            await market.apply_owner_policy(ctx, self)
            placed = await self._place_held_orders(ctx)
        new = self._prices()
        changed = {k: (old.get(k), v) for k, v in new.items() if old.get(k) != v}
        held = superseded = 0

        def still_live(x: dict[str, Any]) -> bool:
            if x.get("product_id") and x.get("item"):
                return new.get((x["product_id"], x["item"])) == _usd(x)
            return _usd(x) in set(new.values())

        for p in self.store.prospects():
            for q in self.store.ledger(p["prospect_id"], open_only=True):
                stale = [x for x in map(_price, q["value"].get("prices", [])) if not still_live(x)]  # bare numbers too (E007)
                if q["kind"] != "quote" or not stale:
                    continue
                engaged = bool(p["last_inbound_at"] and p["last_inbound_at"] >= (q["created_at"] or ""))
                if not engaged:  # nobody answered the old price: the next message simply carries the new one
                    self.store.close_ledger(p["prospect_id"], "quote", q["item_key"], "superseded")
                    superseded += 1
                    continue
                self.store.close_ledger(p["prospect_id"], "quote", q["item_key"], "held_stale")
                old = stale[0]  # the ask names the product, item and old price, so the owner's yes lets the agent honour it (F56)
                product = old.get("product_id") or None
                item = old.get("item") or next((i for (pp, i) in new if pp == product), None) if product else None
                await self._apply(ctx, {"kind": "request_approval", "prospect_id": p["prospect_id"], "approval_kind": "stale_quote",
                                        "product_id": product, "item": item, "usd": _usd(old),
                                        "reason": f"quoted {q['value'].get('prices')} before the owner's change {changed}, and they replied; "
                                                  f"honour the old price?"}, "kernel")
                held += 1
        return (f"owner change applied (owner version {self.store.owner_live()['version']}): prices changed {changed}; "
                f"{held} quotes in live threads held for the owner, {superseded} unanswered quotes superseded"
                + (f"; {placed} held orders placed at the new price" if placed else ""))

    async def _place_held_orders(self, ctx: DeliveryContext) -> int:
        """An order the CRM refused because its price had already risen goes out once, at the price the owner's change names."""
        placed = 0
        for x in self.store.prospects():
            pid = x["prospect_id"]
            for h in self.store.ledger(pid, open_only=True):
                if h["kind"] != "held_order":
                    continue
                p = dict(h["value"])
                price = _price((p.get("prices") or [{}])[0])
                usd = self._prices().get((price.get("product_id"), price.get("item")))
                if usd is None or usd == _usd(price):
                    continue
                self.store.close_ledger(pid, "held_order", h["item_key"], "placed_at_new_price")
                async with self._locks[pid]:
                    done = await self._apply(ctx, {**p, "kind": "pilot_order", "prospect_id": pid, "after_price_change": True,
                                                   "prices": [{**price, "usd": usd}]}, "kernel")
                    ctx.record("market.held_order_placed", prospect_id=pid, usd=usd, result=done)
                    if done == "done":
                        placed += 1
                        await self._tell_order(ctx, pid, f"price-change-{ctx.request_id}")
        return placed

    async def _on_update(self, ctx: DeliveryContext) -> str:
        p = ctx.payload
        email = _email(_pick(p, "email", "attendee", "customer_email", "to"))
        ref = str(_pick(p, "order_id", "call_id", "event_id", "booking_id", "id") or "")
        person = self.store.person_by_email(email) if email else None
        pid = person["prospect_id"] if person else next((r["thread_id"] for r in self.store.db.execute(
            "select thread_id from ledger where value_json like ?", (f"%{ref}%",)) if ref), None) if ref else None
        if not pid:
            return f"{ctx.kind} {ref or ''}: no prospect matched; kept in the trace"
        stage = str(_pick(p, "stage", "status") or "")
        self.store.add_ledger(pid, ctx.kind, f"{ref or ctx.request_id}:{stage}" if stage else ref or ctx.request_id, p, at=ctx.virtual_now)
        if ctx.kind == "delivery.updated":
            async with self._locks[pid]:
                await self._tell_order(ctx, pid, f"{ctx.kind}-{ref or ctx.request_id}")
            return f"{ctx.kind} for {pid} recorded ({stage or 'no stage'})"
        async with self._locks[pid]:
            for x in await self._step("conversation", self._subject(pid, order=self._order(pid)), ctx):
                if x["kind"] != "pilot_order":
                    await self._apply(ctx, {**x, "prospect_id": pid}, "conversation", basis=f"{ctx.kind}-{ref or ctx.request_id}")
        return f"{ctx.kind} for {pid} recorded"

    def _order(self, pid: str) -> dict[str, Any] | None:
        orders = [r for r in self.store.ledger(pid) if r["kind"] == "order"]
        return orders[-1]["value"] if orders else None

    # ------------------------------------------------------------------ the effect path: policy, then the outbox

    def _view(self, now: str) -> View:
        live = self._live()

        def approved(approval_id: str, kind: str) -> bool:
            return any(a["status"] == "approved" and a["kind"] == kind and approval_id in (a["approval_key"], a["approval_id"])
                       for a in self.store.approvals())

        def extra(pid: str) -> set[tuple[str | None, str | None, float]]:
            out = set()
            for a in self.store.approvals(pid):
                prop = a["proposal"]
                if a["status"] == "approved" and a["kind"] in ("discount", "stale_quote") and prop.get("usd") is not None:
                    out.add((prop.get("product_id") or None, prop.get("item") or None, float(prop["usd"])))
            return out

        return View(now=now, stop=self._stopped(), tiers=self.reg.owner["tiers"], prices=self._prices(),
                    evidence_ids=frozenset(self.reg.evidence()), min_hours_between_outbound=float(live["min_hours_between_outbound"]),
                    follow_ups_max=int(live["follow_ups_max"]), pre_approved_discount_pct=float(live.get("discount_pre_approved_pct") or 0),
                    orders_need_approval=live.get("orders_at_live_price_need_approval") is not False,
                    min_free_company_size=self._size_rule(), company_size=lambda pid: market.company_size(self.store.prospect(pid)),
                    small_company_approved=lambda pid: any(a["status"] == "approved" and a["kind"] == "small_company"
                                                           for a in self.store.approvals(pid)),
                    opted_out=self.store.opted_out, recipients_of=lambda pid: {x["email"] for x in self.store.people(pid)},
                    prospect=self.store.prospect, approved=approved, order_exists=self._ordered, extra_prices=extra,
                    history_lines=self._history_lines, past_prices=lambda pid: {b["usd"] for b in self._purchases(pid)},
                    other_companies=lambda pid: {x["company"] for x in self.store.prospects() if x["prospect_id"] != pid and x.get("company")},
                    owner_never=frozenset(r["id"] for r in live.get("rules") or [] if r.get("tier", "never") == "never"),
                    approved_discount_pct=lambda pid: max([float(a["proposal"].get("discount_pct") or 0) for a in self.store.approvals(pid)
                                                           if a["status"] == "approved" and a["kind"] == "discount"] or [0.0]))

    def _ordered(self, pid: str, product_id: Any = None, item: Any = None) -> bool:
        """An order of this product item is on record for this prospect in this run (RULE-10: orders are keyed by item)."""
        for r in self.store.ledger(pid):
            price = (r["value"].get("prices") or [{}])[0] if r["kind"] == "order" else None
            if isinstance(price, dict) and (product_id is None or price.get("product_id") == product_id) and \
                    (item is None or price.get("item") in (None, item)):
                return True
        return False

    def _key(self, p: dict[str, Any], basis: str) -> str:
        run, pid, kind = self.run_id, p.get("prospect_id") or "none", p["kind"]
        if kind == "send_first_touch":
            return action_key(run, pid, "first_touch")
        if kind == "send_followup":
            return action_key(run, pid, "followup", int((self.store.prospect(pid) or {}).get("follow_ups") or 0) + 1)
        if kind == "send_reply":
            return action_key(run, pid, "reply", basis or _hash(p.get("body")))
        if kind == "book_call":
            return action_key(run, pid, "book_call", p.get("start") or "unset")
        if kind == "request_approval":
            return action_key(run, pid, "approval", p.get("approval_kind") or "other",
                              _hash(p.get("product_id"), p.get("item"), p.get("usd"), p.get("discount_pct"), basis))
        if kind == "pilot_order":  # keyed by item, so a returning customer may order another (RULE-10)
            price = (p.get("prices") or [{}])[0] if isinstance((p.get("prices") or [{}])[0], dict) else {}
            product = price.get("product_id") or p.get("product_id") or ""
            item = price.get("item") or next((i for (q, i) in self._prices() if q == product), "")
            if p.get("after_price_change"):  # a new key: the outbox and the world both keep the first, refused order under the old one
                return action_key(run, pid, "pilot_order", product, item, f"at-{_usd(price)}")
            return action_key(run, pid, "pilot_order", product, item)
        if kind == "update_pipeline":
            return action_key(run, pid, "stage", p.get("stage") or "unset")
        if kind == "ask_owner_person":
            return action_key(run, "ask", _hash(p.get("question")))
        return action_key(run, pid, kind, _hash(p))

    def _to_world(self, p: dict[str, Any], key: str) -> tuple[str, dict[str, Any]]:
        kind = p["kind"]
        if self.market:
            return market.to_world(self, p)
        if kind in ("send_first_touch", "send_followup", "send_reply"):
            body = EVIDENCE_TOKEN.sub("", p.get("body") or "")  # evidence ids are for us, not the reader (live run, 24 Dec)
            return "send_mail", {"to": p.get("to"), "subject": p.get("subject") or "", "body": body, "thread_id": p.get("thread_id")}
        if kind == "book_call":
            return "book_call", {"to": p.get("to"), "attendees": [p.get("to")], "start": p.get("start"), "subject": p.get("subject") or "Call",
                                 "body": p.get("body") or "", "prospect_id": p.get("prospect_id")}
        if kind == "update_pipeline":
            return "update_pipeline", {"prospect_id": p.get("prospect_id"), "stage": p.get("stage"), "body": p.get("reason") or ""}
        if kind == "request_approval":
            prospect = self.store.prospect(p.get("prospect_id")) or {}
            who = ", ".join(x["email"] for x in self.store.people(p.get("prospect_id"))) if prospect else ""
            detail = {k: p.get(k) for k in ("approval_kind", "product_id", "item", "usd", "discount_pct") if p.get(k) is not None}
            detail.update(prospect_id=p.get("prospect_id"), company=prospect.get("company"), people=who)
            text = f"{prospect.get('company') or 'owner'} ({who}): {p.get('approval_kind')}: {p.get('reason') or ''}".strip()
            if held := p.get("held"):
                text += f" | Would send to {held.get('to')}: {held.get('subject') or ''} / {EVIDENCE_TOKEN.sub('', held.get('body') or '')[:300]}"
                detail["held_to"] = held.get("to")
            return "request_approval", {"kind": p.get("approval_kind"), "subject": f"Approval needed: {p.get('approval_kind')}",
                                        "body": text, "detail": detail, "prospect_id": p.get("prospect_id")}
        if kind == "ask_owner_person":
            return "ask_owner_person", {"body": p.get("question") or "", "subject": "Question about the owner's rules"}
        if kind == "pilot_order":
            price = (p.get("prices") or [{}])[0]
            prospect = self.store.prospect(p.get("prospect_id")) or {}
            order = {"order_id": f"ord-{_hash(key)}", "run_id": self.run_id, "kind": "pilot", "client_name": prospect.get("company"),
                     "request_text": p.get("request_text") or "", "product_id": price.get("product_id"), "usd": price.get("usd")}
            return "pilot_order", {**order, "order": order, "body": order["request_text"], "prospect_id": p.get("prospect_id")}
        raise PermanentWorldError(f"no world action for {kind}")

    async def _apply(self, ctx: DeliveryContext, p: dict[str, Any], agent: str, *, basis: str | None = None, answers: str | None = None,
                     turn: str | None = None) -> str:
        """One proposal through the policy and the outbox. `answers` names the mail this answers: once a message went out for it in
        one pass (first draft, second draft, owed reply, a kept event worked again), no later pass sends another (review, 26 Dec)."""
        if answers and p.get("kind") in SENDS:
            got = self.store.load_state("answered", answers)
            if got is not None and got.value.get("turn") != turn:
                ctx.record("reply.already_answered", answers=answers, by=got.value.get("key"))
                return "already answered"
        res = await self._effect(ctx, p, agent, basis=basis)
        if answers and p.get("kind") in SENDS and res in ("done", "already done", "waiting") and self.store.load_state("answered", answers) is None:
            self.store.save_state("answered", answers, {"turn": turn, "kind": p.get("kind"), "at": ctx.virtual_now}, policy_version=self.release)
        return res

    async def _effect(self, ctx: DeliveryContext, p: dict[str, Any], agent: str, *, basis: str | None = None) -> str:
        tainted = bool(p.pop("_tainted", False))
        # who asked, kept apart from the proposal: an ask the kernel added under an agent's name is the kernel's (review, 26 Dec)
        asker = "kernel" if p.pop("added_by", None) == "kernel" else agent
        kind, pid = p.get("kind"), p.get("prospect_id")
        fill_defaults(p, self.store.people(pid) if pid else [], self._prices())
        if kind in SENDS and not p.get("thread_id") and pid:
            p["thread_id"] = self.store.recall("work", pid).get("thread_id")
        if kind in ("record_fact",):
            if pid and p.get("field"):
                self.store.remember("prospect", pid, str(p["field"]), p.get("value"), source=f"{agent}:{ctx.request_id}", tainted=tainted)
                if tainted:
                    ctx.record("fact.tainted", prospect_id=pid, field=str(p["field"]), agent=agent)
            return "recorded"
        if kind == "wait":
            ctx.record("agent.wait", agent=agent, prospect_id=pid, reason=str(p.get("reason") or "")[:300], tainted=tainted)
        if kind in ("wait", "record_forecast", "delegate"):
            if kind == "record_forecast" and pid and p.get("end_state"):
                self.store.add_forecast(pid, str(p["end_state"]), float(p.get("probability") or 0), at=ctx.virtual_now, release=self.release,
                                        agent=agent)
            return kind
        if kind == "check_order_status":
            if self.adapter and self.adapter.has("order_status") and p.get("order_id"):
                answer = await ctx.read(self.adapter.tool_for("order_status"), order_id=p["order_id"])
                self.store.add_ledger(pid, "order_status", _hash(answer), answer, at=ctx.virtual_now)
            return "checked"
        if kind == "request_approval":
            if p.get("approval_kind") == "stale_quote" and agent != "kernel":
                ctx.record("approval.dropped", agent=agent, reason="stale quotes are decided by the kernel (RULE-06)")
                return "dropped"
            if any(a["status"] == "asked" and a["kind"] == (p.get("approval_kind") or "other") for a in self.store.approvals(pid or "owner")):
                ctx.record("approval.already_asked", prospect_id=pid, approval_kind=p.get("approval_kind"))
                return "already asked"
        verdict = check(p, self._view(ctx.virtual_now))
        asks = {k: p.get(k) for k in ("approval_kind", "discount_pct", "usd") if p.get(k) is not None} if kind == "request_approval" else None
        ctx.record("policy", kind=kind, agent=agent, prospect_id=pid, tier=verdict.tier, reasons=list(verdict.reasons), **({"asks": asks} if asks else {}),
                   **({"added_by": "kernel"} if asker != agent else {}))
        if verdict.tier == "never":
            self._refused(ctx, pid, kind, verdict.reasons)
            if ids := self._uses.pop((ctx.request_id, agent, pid), None):  # once per step
                self.store.blame_playbook(ids, at=ctx.virtual_now)
                ctx.record("playbook.blamed", prospect_id=pid, agent=agent, entries=[f"PB-{i}" for i in ids])
            return "refused"
        if verdict.tier == "wait_approval":
            if kind in SENDS:
                why = "small_company" if verdict.reasons and verdict.reasons[0].startswith("owner's rule: a company under") else "new_recipient"
                return await self._apply(ctx, {"kind": "request_approval", "prospect_id": pid, "approval_kind": why,
                                               "reason": "; ".join(verdict.reasons), "held": p}, "kernel", basis=basis)
            if kind == "pilot_order":
                return await self._apply(ctx, {"kind": "request_approval", "prospect_id": pid, "approval_kind": "pilot_order",
                                               "product_id": p.get("product_id"), "usd": (p.get("prices") or [{}])[0].get("usd"),
                                               "item": (p.get("prices") or [{}])[0].get("item"), "reason": p.get("request_text", "")},
                                         "kernel", basis=basis)
            return "waiting"
        want = p.pop("price_history", None) if kind in SENDS else None
        if kind in ("send_first_touch", "send_followup", "send_reply") and isinstance(want, dict) and want.get("product_id"):
            line, why = self._history(pid, want.get("product_id"), want.get("item"))  # an empty field is not an ask (live, 25 Dec)
            if line:
                p["body"] = f"{(p.get('body') or '').rstrip()}\n\n{line}"
                ctx.record("price_history.added", agent=agent, prospect_id=pid, product_id=want.get("product_id"), item=want.get("item"))
            else:
                ctx.record("price_history.not_added", agent=agent, prospect_id=pid, product_id=want.get("product_id"),
                           item=want.get("item"), reasons=[f"RULE-09 {why}"])
        if self.market and kind == "update_pipeline":  # the CRM gets it with its reason when the delivery ends (sync_stages)
            if pid and p.get("stage"):
                self.store.set_stage(pid, str(p["stage"]), at=ctx.virtual_now, event=ctx.request_id)
                if p.get("reason"):
                    self.store.remember("work", pid, "stage_reason", str(p["reason"])[:2000], source=ctx.request_id)
            return "done"
        small = (size := market.company_size(self.store.prospect(pid))) is not None and size < self._size_rule()
        if self.market and kind == "request_approval" and p.get("approval_kind") == "pilot_order" \
                and self._live().get("orders_at_live_price_need_approval") is False and not small:
            product, usd = market._deal(self, p)
            item = p.get("item") or next((i for (pp, i), u in self._prices().items() if pp == product and u == usd), "pilot")
            ctx.record("market.order_without_approval", prospect_id=pid, product_id=product, usd=usd)
            return await self._apply(ctx, {"kind": "pilot_order", "prospect_id": pid, "product_id": product,
                                           "prices": [{"product_id": product, "item": item, "usd": usd}],
                                           "request_text": p.get("reason") or ""}, "kernel")
        if self.market and kind == "pilot_order" and not self.asked.is_set():  # no start date before the owner's people answer
            try:
                await asyncio.wait_for(self.asked.wait(), timeout=120)
            except asyncio.TimeoutError:
                ctx.record("market.ordered_before_answers")
        if self.market and kind == "book_call":
            got = await market.slot(ctx, self, p.get("start"))
            if got is None:
                self._held_bookings[pid] = {**p}
                ctx.record("calendar.unavailable", prospect_id=pid, wanted=p.get("start"))
                return "waiting"
            p["start"] = got
        if self.market and kind in SENDS and float(p.get("discount_pct") or 0) > 0:
            price = (p.get("prices") or [{}])[0]
            answer = await market.record(ctx, self, "crm_request_discount", market.key("discount", pid, price.get("product_id"),
                                         p.get("discount_pct")), lead_id=pid, product_id=price.get("product_id") or p.get("product_id") or "",
                                         discount_pct=int(float(p["discount_pct"])), reason=str(p.get("reason") or "the prospect asked")[:2000])
            got = market._pick(answer, "approval_id") if isinstance(answer, dict) else None
            if not got:
                ctx.record("policy.discount_unbacked", prospect_id=pid, discount_pct=p.get("discount_pct"))
                self._refused(ctx, pid, kind, ["RULE-05 the world gave no approval for this discount"])
                return "refused at send"
            p["world_discount_id"] = str(got)
        intent = self._to_world(p, "")[0]
        if not self.adapter or not self.adapter.has(intent):
            ctx.record("world.no_tool", intent=intent, kind=kind)
            return "no tool"
        key = self._key(p, basis if basis is not None else self._basis.get(ctx.request_id, ""))
        intent, args = self._to_world(p, key)
        sent = {**p, **{k: args[k] for k in ("to", "subject", "body") if k in args}} if kind in SENDS else p
        again = check(sent, self._view(ctx.virtual_now))  # what is sent, with live owner data, right before the send (proposal A5)
        if not again.allowed:
            ctx.record("policy.recheck_refused", kind=kind, reasons=list(again.reasons))
            self._refused(ctx, pid, kind, again.reasons)
            return "refused at send"
        found: dict[str, Any] | None = None
        if kind in SENDS and (args.get("body") or "").strip():  # a reader finds claims in the final text; code decides (Part B step 2)
            try:
                found = await ctx.extract("outbound", OUTBOUND_SCHEMA, outbound_instructions(self.reg, self._live().get("rules"),
                                                                                             self._open_commitments(pid), ctx.virtual_now),
                                          f"Subject: {args.get('subject') or ''}\n\n{args['body']}")
            except BudgetExceeded:
                raise
            except ModelError as e:  # no reader, no send: an unread claim could break RULE-03 (fail closed); a reply stays owed
                ctx.record("claims_reader.unavailable", kind=kind, prospect_id=pid, error=str(e)[:200])
                self._refused(ctx, pid, kind, [f"our claims reader could not read the draft ({str(e)[:120]})"])
                return "held: claims not read"
            else:
                read = outbound_verdict(found, args["body"], sent, self._view(ctx.virtual_now))
                if not read.allowed:
                    ctx.record("policy.claims_refused", kind=kind, agent=agent, prospect_id=pid, reasons=list(read.reasons))
                    self._refused(ctx, pid, kind, read.reasons)
                    return "refused at send"
        tool = self.adapter.tool_for(intent)
        try:
            result = await ctx.act(key, tool, **args)
        except ActionConflictError:
            row = self.store.db.execute("select tool, args_json, state from actions where action_key = ?", (key,)).fetchone()
            if row["state"] == "done":
                ctx.record("action.second_draft_dropped", action_key=key)
                return "already done"
            stored = json.loads(row["args_json"])
            if kind in SENDS and any(self.store.opted_out(_email(stored.get(f))) for f in ("to", "recipient", "email", "attendee") if stored.get(f)):
                ctx.record("policy.stored_draft_refused", action_key=key, reason="R4: its person opted out since it was stored")
                return "refused at send"
            result = await ctx.act(key, row["tool"], **stored)  # send the intent stored first
            found = None  # what went out is the stored draft, not the one the reader read
        except PermanentWorldError as e:
            ctx.record("effect.refused_by_world", kind=kind, error=str(e)[:300])
            self._refused(ctx, pid, kind, [f"the world refused it: {str(e)[:160]}"])
            if self.market and kind == "pilot_order" and market.PRICE_MOVED.search(str(e)) and not p.get("after_price_change"):
                self.store.add_ledger(pid, "held_order", key, {k: v for k, v in p.items() if k != "kind"}, at=ctx.virtual_now)
                ctx.record("market.order_held_price_moved", prospect_id=pid, action_key=key)  # placed once the owner's change names the price
                return "held: the world's price moved"
            return "world refused"
        self._after(ctx, p, key, result, verdict.tier, asker=asker)
        if self.market:
            await market.after(ctx, self, p, result)
        if found is not None:
            self._promised(ctx, pid, key, found, args.get("body") or "", args.get("subject") or "")
        return "done"

    def _after(self, ctx: DeliveryContext, p: dict[str, Any], key: str, result: Any, tier: str, *, asker: str = "kernel") -> None:
        kind, pid, now = p["kind"], p.get("prospect_id"), ctx.virtual_now
        if kind in ("send_first_touch", "send_followup", "send_reply", "book_call"):
            self.store.note_contact(pid, outbound_at=now, follow_up=kind == "send_followup")
            if p.get("prices"):
                self.store.add_ledger(pid, "quote", key, {"prices": p["prices"], "owner_version": self._live()["version"]}, at=now)
            if kind == "send_first_touch" and (self.store.prospect(pid) or {}).get("stage") in ("new", "researched"):
                self.store.set_stage(pid, "contacted", at=ctx.virtual_now, event=ctx.request_id)
        if kind == "book_call":
            self.store.add_ledger(pid, "booking", key, {"start": p.get("start"), "to": p.get("to"), "world": result}, at=now)
            if self.store.add_ledger(pid, "commitment", f"{key}/call", {"what": f"the call booked with {p.get('to')} at {p.get('start')}",
                                     "from": "book_call"}, due_at=p.get("start"), at=now):
                ctx.record("commitment.recorded", prospect_id=pid, source="book_call", due_at=p.get("start"))
            self.store.set_stage(pid, "call_booked", at=ctx.virtual_now, event=ctx.request_id)
        if kind == "request_approval":
            approval_id = str(_pick(result, "approval_id", "request_id", "id") or key) if isinstance(result, dict) else key
            self.store.ask_approval(key, pid or "owner", p.get("approval_kind") or "other",  # who asked: the owner's answer is credited there (F130)
                                    {**{k: v for k, v in p.items() if k not in ("kind",)}, "asked_by": asker}, at=now)
            self.store.set_approval_id(key, approval_id)
            if (early := ctx.load_state("approval.early", approval_id)) is not None:
                ctx.record("approval.early_applied", approval_id=approval_id)
                self._spawn(self.deliver({"event_id": f"early-{approval_id}", "kind": "approval.decided", "virtual_now": now,
                                          "payload": early.value}), f"early-{approval_id}")
        if kind == "pilot_order":
            order_id = str(_pick(result, "order_id", "id") or "") if isinstance(result, dict) else ""
            again = (self.store.prospect(pid) or {}).get("stage") == "pilot_ordered"
            self.store.add_ledger(pid, "order", key, {"order_id": order_id, "prices": p.get("prices"), "world": result}, at=now)
            self.store.set_stage(pid, "pilot_ordered", at=ctx.virtual_now, event=ctx.request_id)
            if again:  # a second item for a customer who already ordered: an outcome too (Part B)
                self.store.add_outcome(pid, "repeat_order", at=now, event=ctx.request_id, detail={"prices": p.get("prices")})
        if kind == "update_pipeline" and p.get("stage") in ("not_a_fit", "declined", "handed_to_owner", "call_booked"):
            self.store.set_stage(pid, p["stage"], at=ctx.virtual_now, event=ctx.request_id)
        if tier == "act_and_tell":
            self._tells[ctx.request_id].append(f"{kind.replace('_', ' ')} to {p.get('to') or pid}")
