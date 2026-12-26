"""The operator's state: Week 2's ProductStore (events, the exactly-once outbox, steps) plus what a sales week needs.

One SQLite WAL file holds it all, so a pipeline change, a ledger row and an outbox row commit together (DESIGN C1, C5, C7).
Commitments live in `ledger`, never only in a chat, so compaction cannot lose them (CONTEXT section 4).
"""
import json
import time
from pathlib import Path
from typing import Any

from .base.store import ProductStore, canonical_json
from .learning import VALUE

SCHEMA = """
create table if not exists runs (
  run_id text primary key, answer_json text not null, client_name text, brief text, goal_json text, world_json text,
  products_json text, started_virtual text, deadline_at text, created_at real not null
);
create table if not exists stops (stop_id text primary key, run_id text, answer_json text not null, reason text, at real not null);
create table if not exists prospects (
  prospect_id text primary key, run_id text, company text not null, stage text not null default 'new',
  stage_version integer not null default 0, last_outbound_at text, last_inbound_at text, follow_ups integer not null default 0,
  data_json text not null default '{}'
);
create table if not exists people (
  person_id text primary key, prospect_id text not null, name text, email text not null, role text, data_json text not null default '{}'
);
create unique index if not exists people_email on people(email);
create table if not exists opt_outs (email text primary key, person_id text, recorded_at text, source text not null);
create table if not exists ledger (
  id integer primary key, run_id text, thread_id text not null, kind text not null, item_key text not null,
  value_json text not null, status text not null default 'open', due_at text, created_at text, unique (thread_id, kind, item_key)
);
create table if not exists memory_entries (
  entry_id integer primary key, scope text not null, entity_id text not null, field_key text not null, value_json text not null,
  source text not null, created_at real not null, replaced_by integer, forgotten_at real
);
create table if not exists owner_state (version integer primary key, value_json text not null, source text not null, at real not null);
create table if not exists approvals (
  approval_key text primary key, approval_id text, thread_id text not null, kind text not null, proposal_json text not null,
  status text not null default 'asked', decision_json text, asked_at text
);
create table if not exists forecasts (
  id integer primary key, prospect_id text not null, end_state text not null, probability real not null, made_at text,
  release text, outcome text, scored_at text, agent text
);
create table if not exists notes (
  id integer primary key, prospect_id text not null, agent text not null, stage text, knows text, unsure text, expects text,
  tainted integer not null default 0, at text, event text
);
create table if not exists observations (
  id integer primary key, prospect_id text not null, pattern text not null, kind text not null, at text, event text,
  unique (prospect_id, pattern)
);
create table if not exists playbook (
  id integer primary key, text text not null, agents_json text not null, helpful integer not null default 0,
  harmful integer not null default 0, cites_json text not null default '[]', source text not null, created_at text,
  retired_at text, why_retired text
);
create table if not exists playbook_uses (
  id integer primary key, prospect_id text not null, entry_id integer not null, agent text, event text, credited integer not null default 0
);
create table if not exists outcomes (
  id integer primary key, prospect_id text not null, outcome text not null, at text, event text, real_at real not null,
  detail_json text not null default '{}'
);
"""
STAGES = ("new", "researched", "contacted", "replied", "call_booked", "pilot_asked", "pilot_ordered", "declined", "opted_out",
          "not_a_fit", "handed_to_owner")
END_STAGES = frozenset({"call_booked", "pilot_ordered", "declined", "opted_out", "not_a_fit", "handed_to_owner"})


class OperatorStore(ProductStore):
    def __init__(self, path: Path | str, *, trace_path: Path | str | None = None):
        super().__init__(path, trace_path=trace_path)
        self.db.executescript(SCHEMA)
        if "agent" not in {r[1] for r in self.db.execute("pragma table_info(forecasts)")}:  # a store made before 25 Dec
            self.db.execute("alter table forecasts add column agent text")
        if "tainted" not in {r[1] for r in self.db.execute("pragma table_info(memory_entries)")}:  # before Part B step 3
            self.db.execute("alter table memory_entries add column tainted integer not null default 0")

    # ---- runs and stops: the first answer is the answer (operator contract: idempotent start_session and stop)

    def open_run(self, run_id: str, answer: dict[str, Any], **fields: Any) -> dict[str, Any]:
        self.db.execute(
            "insert or ignore into runs (run_id, answer_json, client_name, brief, goal_json, world_json, products_json, started_virtual,"
            " deadline_at, created_at) values (?,?,?,?,?,?,?,?,?,?)",
            (run_id, canonical_json(answer), fields.get("client_name"), fields.get("brief"), canonical_json(fields.get("goal")),
             canonical_json(fields.get("world")), canonical_json(fields.get("products")), fields.get("virtual_now"),
             fields.get("deadline_at"), time.time()))
        return json.loads(self.db.execute("select answer_json from runs where run_id = ?", (run_id,)).fetchone()[0])

    def run(self, run_id: str | None = None) -> dict[str, Any] | None:
        row = self.db.execute("select * from runs where run_id = coalesce(?, run_id) order by created_at desc limit 1", (run_id,)).fetchone()
        if not row:
            return None
        return {**dict(row), "goal": json.loads(row["goal_json"] or "null"), "world": json.loads(row["world_json"] or "null"),
                "products": json.loads(row["products_json"] or "null")}

    def record_stop(self, stop_id: str, answer: dict[str, Any], reason: str, run_id: str | None = None) -> dict[str, Any]:
        self.db.execute("insert or ignore into stops (stop_id, run_id, answer_json, reason, at) values (?,?,?,?,?)",
                        (stop_id, run_id, canonical_json(answer), reason, time.time()))
        return json.loads(self.db.execute("select answer_json from stops where stop_id = ?", (stop_id,)).fetchone()[0])

    def stopped(self, run_id: str | None) -> bool:
        return self.db.execute("select 1 from stops where run_id is ? limit 1", (run_id,)).fetchone() is not None

    # ---- prospects and people (the lead is the single writer of stage, through the kernel)

    def upsert_prospect(self, prospect_id: str, company: str, run_id: str | None = None, **data: Any) -> None:
        self.db.execute("insert into prospects (prospect_id, run_id, company, data_json) values (?,?,?,?) on conflict (prospect_id) do"
                        " update set company = excluded.company", (prospect_id, run_id, company, canonical_json(data)))

    def upsert_person(self, person_id: str, prospect_id: str, email: str, name: str = "", role: str = "", **data: Any) -> None:
        self.db.execute("insert into people (person_id, prospect_id, name, email, role, data_json) values (?,?,?,?,?,?) on conflict"
                        " (person_id) do update set name = excluded.name, role = excluded.role",
                        (person_id, prospect_id, name, email.lower(), role, canonical_json(data)))

    def last_virtual_now(self) -> str:
        """The latest virtual time a driver's event named; a webhook's own stamp is wall-clock time (practice run 3)."""
        row = self.db.execute("select max(virtual_now) from deliveries where request_id not like 'webhook-%' and virtual_now != ''").fetchone()
        return (row[0] if row else None) or ""

    def prospects(self) -> list[dict[str, Any]]:
        return [{**dict(r), "data": json.loads(r["data_json"])} for r in self.db.execute("select * from prospects order by prospect_id")]

    def prospect(self, prospect_id: str) -> dict[str, Any] | None:
        row = self.db.execute("select * from prospects where prospect_id = ?", (prospect_id,)).fetchone()
        return {**dict(row), "data": json.loads(row["data_json"])} if row else None

    def people(self, prospect_id: str | None = None) -> list[dict[str, Any]]:
        rows = self.db.execute("select * from people where prospect_id = coalesce(?, prospect_id) order by person_id", (prospect_id,))
        return [{**dict(r), "data": json.loads(r["data_json"])} for r in rows]

    def person(self, person_id: str) -> dict[str, Any] | None:
        row = self.db.execute("select * from people where person_id = ?", (person_id,)).fetchone()
        return {**dict(row), "data": json.loads(row["data_json"])} if row else None

    def person_by_email(self, email: str) -> dict[str, Any] | None:
        row = self.db.execute("select * from people where email = ?", ((email or "").strip().lower(),)).fetchone()
        return {**dict(row), "data": json.loads(row["data_json"])} if row else None

    def set_stage(self, prospect_id: str, stage: str, *, expect_version: int | None = None, at: str | None = None,
                  event: str | None = None) -> bool:
        """Compare and set: a stale writer changes nothing (CONTEXT section 2, prospect stage). Each change is kept as an outcome,
        and reaching an end stage scores the prospect's open forecasts (proposal v3, Part B step 1)."""
        if stage not in STAGES:
            raise ValueError(f"unknown stage {stage!r}")
        before = (self.prospect(prospect_id) or {}).get("stage")
        cur = self.db.execute("update prospects set stage = ?, stage_version = stage_version + 1 where prospect_id = ?"
                              " and (? is null or stage_version = ?)", (stage, prospect_id, expect_version, expect_version))
        if cur.rowcount == 1 and before != stage:
            self.add_outcome(prospect_id, f"stage:{stage}", at=at, event=event, detail={"from": before})
            if stage in END_STAGES:
                self.db.execute("update forecasts set outcome = ?, scored_at = ? where prospect_id = ? and outcome is null",
                                (stage, at, prospect_id))
        return cur.rowcount == 1

    def add_outcome(self, prospect_id: str, outcome: str, *, at: str | None, event: str | None, detail: dict[str, Any] | None = None) -> None:
        """What the world or the owner did: a reply, a stage reached, an owner's decision. The teacher of the learning record."""
        self.db.execute("insert into outcomes (prospect_id, outcome, at, event, real_at, detail_json) values (?,?,?,?,?,?)",
                        (prospect_id, outcome, at, event, time.time(), canonical_json(detail or {})))
        self._credit_playbook(prospect_id, VALUE.get(outcome, 0.0), at)

    # ---- the run playbook and its credit (Part B step 3): advisory entries, counted by outcomes, never carried to another run

    def _credit_playbook(self, prospect_id: str, value: float, at: str | None) -> None:
        """A valued outcome credits each entry used on that prospect since its last valued outcome, once: helpful when the owner
        gains, harmful when the owner loses. An entry harmful twice more than helpful retires itself."""
        if not value:
            return
        ids = sorted({r[0] for r in self.db.execute("select entry_id from playbook_uses where prospect_id = ? and credited = 0", (prospect_id,))})
        if not ids:
            return
        self.db.execute("update playbook_uses set credited = 1 where prospect_id = ? and credited = 0", (prospect_id,))
        column = "helpful" if value > 0 else "harmful"
        for i in ids:
            self.db.execute(f"update playbook set {column} = {column} + 1 where id = ?", (i,))
        self.db.execute("update playbook set retired_at = coalesce(?, datetime('now')), why_retired = 'harmful twice more than helpful'"
                        " where retired_at is null and harmful >= helpful + 2", (at,))  # a null time would leave it open

    def blame_playbook(self, entry_ids: list[int], *, at: str | None) -> None:
        """A proposal the owner's rules refused counts against the entries its step used: a refusal reaches no outcome, so outcomes
        alone would never retire an entry that leads agents into refused sends (review, 25 Dec)."""
        for i in entry_ids:
            self.db.execute("update playbook set harmful = harmful + 1 where id = ?", (i,))
        self.db.execute("update playbook set retired_at = coalesce(?, datetime('now')), why_retired = 'harmful twice more than helpful'"
                        " where retired_at is null and harmful >= helpful + 2", (at,))  # a null time would leave it open

    def add_playbook(self, text: str, agents: list[str], cites: list[str], *, source: str, at: str | None) -> int | None:
        if self.db.execute("select 1 from playbook where lower(text) = lower(?)", (text,)).fetchone():
            return None
        return self.db.execute("insert into playbook (text, agents_json, cites_json, source, created_at) values (?,?,?,?,?)",
                               (text, canonical_json(agents), canonical_json(cites), source, at)).lastrowid

    def seed_playbook(self, text: str, agents: list[str], *, helpful: int, harmful: int, source: str, at: str | None) -> int | None:
        """A line an earlier run's outcomes credited, carried into this run as advisory with its credit (26 Dec)."""
        i = self.add_playbook(text, agents, [], source=source, at=at)
        if i is not None:
            self.db.execute("update playbook set helpful = ?, harmful = ? where id = ?", (int(helpful), int(harmful), i))
        return i

    def retire_playbook(self, entry_id: int, *, at: str | None, why: str) -> bool:
        return self.db.execute("update playbook set retired_at = coalesce(?, datetime('now')), why_retired = ? where id = ? and retired_at is null",
                               (at, why[:200], entry_id)).rowcount == 1

    def playbook(self, *, open_only: bool = True) -> list[dict[str, Any]]:
        rows = self.db.execute("select * from playbook where (? = 0 or retired_at is null) order by id", (int(open_only),))
        return [{**dict(r), "agents": json.loads(r["agents_json"]), "cites": json.loads(r["cites_json"])} for r in rows]

    def use_playbook(self, prospect_id: str, entry_ids: list[int], *, agent: str, event: str | None) -> None:
        for i in entry_ids:
            self.db.execute("insert into playbook_uses (prospect_id, entry_id, agent, event) values (?,?,?,?)", (prospect_id, i, agent, event))

    # ---- hand-off notes and the market notebook (Part B step 3)

    def add_note(self, prospect_id: str, agent: str, *, stage: str | None, knows: str, unsure: str, expects: str, tainted: bool,
                 at: str | None, event: str | None) -> None:
        self.db.execute("insert into notes (prospect_id, agent, stage, knows, unsure, expects, tainted, at, event) values (?,?,?,?,?,?,?,?,?)",
                        (prospect_id, agent, stage, knows, unsure, expects, int(tainted), at, event))

    def notes(self, prospect_id: str, limit: int = 3) -> list[dict[str, Any]]:
        rows = self.db.execute("select * from notes where prospect_id = ? order by id desc limit ?", (prospect_id, limit)).fetchall()
        return [dict(r) for r in reversed(rows)]

    def observe(self, prospect_id: str, pattern: str, kind: str, *, at: str | None, event: str | None) -> bool:
        return self.db.execute("insert or ignore into observations (prospect_id, pattern, kind, at, event) values (?,?,?,?,?)",
                               (prospect_id, pattern, kind, at, event)).rowcount == 1

    def notebook(self) -> list[dict[str, Any]]:
        rows = self.db.execute("select pattern, kind, count(distinct prospect_id) as prospects, min(at) as first_at, max(at) as last_at"
                               " from observations group by pattern, kind order by prospects desc, pattern")
        return [dict(r) for r in rows]

    def outcomes(self) -> list[dict[str, Any]]:
        return [{**dict(r), "detail": json.loads(r["detail_json"])} for r in self.db.execute("select * from outcomes order by id")]

    def note_contact(self, prospect_id: str, *, outbound_at: str | None = None, inbound_at: str | None = None, follow_up: bool = False) -> None:
        if outbound_at:
            self.db.execute("update prospects set last_outbound_at = ?, follow_ups = follow_ups + ? where prospect_id = ?",
                            (outbound_at, 1 if follow_up else 0, prospect_id))
        if inbound_at:
            self.db.execute("update prospects set last_inbound_at = ? where prospect_id = ?", (inbound_at, prospect_id))

    # ---- opt-outs: kernel-owned, never removed by forget

    def record_opt_out(self, email: str, *, source: str, at: str, person_id: str | None = None) -> bool:
        return self.db.execute("insert or ignore into opt_outs (email, person_id, recorded_at, source) values (?,?,?,?)",
                               ((email or "").strip().lower(), person_id, at, source)).rowcount == 1

    def opt_out_recorded_by(self, source: str) -> bool:
        return self.db.execute("select 1 from opt_outs where source = ?", (source,)).fetchone() is not None

    def opted_out(self, email: str) -> bool:
        return self.db.execute("select 1 from opt_outs where email = ?", ((email or "").strip().lower(),)).fetchone() is not None

    # ---- the ledger: commitments, quotes, deltas, bookings, orders

    def add_ledger(self, thread_id: str, kind: str, item_key: str, value: Any, *, due_at: str | None = None, at: str | None = None,
                   run_id: str | None = None) -> bool:
        return self.db.execute("insert or ignore into ledger (run_id, thread_id, kind, item_key, value_json, due_at, created_at)"
                               " values (?,?,?,?,?,?,?)", (run_id, thread_id, kind, item_key, canonical_json(value), due_at, at)).rowcount == 1

    def close_ledger(self, thread_id: str, kind: str, item_key: str, status: str = "done") -> None:
        self.db.execute("update ledger set status = ? where thread_id = ? and kind = ? and item_key = ?", (status, thread_id, kind, item_key))

    def ledger(self, thread_id: str, *, open_only: bool = False) -> list[dict[str, Any]]:
        rows = self.db.execute("select * from ledger where thread_id = ? and (? = 0 or status = 'open') order by id", (thread_id, int(open_only)))
        return [{**dict(r), "value": json.loads(r["value_json"])} for r in rows]

    def due_commitments(self, now: str) -> list[dict[str, Any]]:
        rows = self.db.execute("select * from ledger where kind = 'commitment' and status = 'open' and due_at is not null and due_at <= ?", (now,))
        return [{**dict(r), "value": json.loads(r["value_json"])} for r in rows]

    # ---- memory in three scopes, append-only, with forgetting (DESIGN C5, C13)

    def remember(self, scope: str, entity_id: str, field_key: str, value: Any, *, source: str, tainted: bool = False) -> int:
        """tainted: the value came from a prospect's words, or from a step that read them (taint follows content, Part B step 3)."""
        self.db.execute("begin immediate")
        try:
            cur = self.db.execute("insert into memory_entries (scope, entity_id, field_key, value_json, source, created_at, tainted)"
                                  " values (?,?,?,?,?,?,?)", (scope, entity_id, field_key, canonical_json(value), source, time.time(), int(tainted)))
            new_id = cur.lastrowid
            self.db.execute("update memory_entries set replaced_by = ? where scope = ? and entity_id = ? and field_key = ? and entry_id != ?"
                            " and replaced_by is null", (new_id, scope, entity_id, field_key, new_id))
            self.db.execute("commit")
            return new_id
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("rollback")
            raise

    def tainted_fields(self, scope: str, entity_id: str) -> set[str]:
        rows = self.db.execute("select field_key from memory_entries where scope = ? and entity_id = ? and replaced_by is null and"
                               " forgotten_at is null and tainted = 1", (scope, entity_id))
        return {r["field_key"] for r in rows}

    def recall(self, scope: str, entity_id: str) -> dict[str, Any]:
        rows = self.db.execute("select field_key, value_json, forgotten_at from memory_entries where scope = ? and entity_id = ? and"
                               " replaced_by is null order by entry_id", (scope, entity_id))
        return {r["field_key"]: ("[forgotten]" if r["forgotten_at"] else json.loads(r["value_json"])) for r in rows}

    def forget(self, entity_id: str) -> int:
        """Tombstones what we hold about a person. Their opt-out stays (DESIGN C13)."""
        return self.db.execute("update memory_entries set forgotten_at = ? where entity_id = ? and scope in ('person', 'prospect')"
                               " and forgotten_at is null", (time.time(), entity_id)).rowcount

    def memory_version(self) -> int:
        return self.db.execute("select coalesce(max(entry_id), 0) from memory_entries").fetchone()[0]

    # ---- live owner state: the registry, then the brief, then each owner.changed event

    def owner_live(self) -> dict[str, Any] | None:
        row = self.db.execute("select version, value_json from owner_state order by version desc limit 1").fetchone()
        return {**json.loads(row["value_json"]), "version": row["version"]} if row else None

    def set_owner_live(self, value: dict[str, Any], *, source: str) -> int:
        version = self.db.execute("select coalesce(max(version), 0) + 1 from owner_state").fetchone()[0]
        self.db.execute("insert into owner_state (version, value_json, source, at) values (?,?,?,?)",
                        (version, canonical_json({k: v for k, v in value.items() if k != "version"}), source, time.time()))
        return version

    # ---- approvals and forecasts

    def ask_approval(self, approval_key: str, thread_id: str, kind: str, proposal: dict[str, Any], *, at: str) -> bool:
        return self.db.execute("insert or ignore into approvals (approval_key, thread_id, kind, proposal_json, asked_at) values (?,?,?,?,?)",
                               (approval_key, thread_id, kind, canonical_json(proposal), at)).rowcount == 1

    def set_approval_id(self, approval_key: str, approval_id: str) -> None:
        self.db.execute("update approvals set approval_id = ? where approval_key = ?", (approval_id, approval_key))

    def reopen_approval(self, approval_key: str) -> None:
        """A decision the owner changed (read again from the world) is decided anew."""
        self.db.execute("update approvals set status = 'asked' where approval_key = ?", (approval_key,))

    def decide_approval(self, approval_id: str, decision: dict[str, Any]) -> dict[str, Any] | None:
        row = self.db.execute("select * from approvals where approval_id = ? or approval_key = ?", (approval_id, approval_id)).fetchone()
        if not row:
            return None
        self.db.execute("update approvals set status = ?, decision_json = ? where approval_key = ? and status = 'asked'",
                        ("approved" if decision.get("approved") else "refused", canonical_json(decision), row["approval_key"]))
        row = self.db.execute("select * from approvals where approval_key = ?", (row["approval_key"],)).fetchone()
        return {**dict(row), "proposal": json.loads(row["proposal_json"]), "decision": json.loads(row["decision_json"] or "null")}

    def approvals(self, thread_id: str | None = None) -> list[dict[str, Any]]:
        rows = self.db.execute("select * from approvals where thread_id = coalesce(?, thread_id) order by asked_at", (thread_id,))
        return [{**dict(r), "proposal": json.loads(r["proposal_json"])} for r in rows]

    def add_forecast(self, prospect_id: str, end_state: str, probability: float, *, at: str, release: str, agent: str = "") -> None:
        self.db.execute("insert into forecasts (prospect_id, end_state, probability, made_at, release, agent) values (?,?,?,?,?,?)",
                        (prospect_id, end_state, probability, at, release, agent))

    def forecasts(self) -> list[dict[str, Any]]:
        return [dict(r) for r in self.db.execute("select * from forecasts order by id")]

    def open_actions(self) -> int:
        return self.db.execute("select count(*) from actions where state = 'pending'").fetchone()[0]
