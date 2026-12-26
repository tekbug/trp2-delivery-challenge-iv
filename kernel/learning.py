"""The learning record (proposal v3, Part B step 1): outcomes joined back to the work that led to them, forecasts scored, and one row
per simulated day per agent. The teacher is outcomes, not traces (D28): credit comes only from changes of state, never from one agent
grading another.

    python -m kernel.learning var/operator.db --out learning/<name>    # read-only; writes daily.jsonl, credit.jsonl, daily.md

It opens the store read-only, so it may read a store a run is still writing.
"""
import argparse
import json
import re
import sqlite3
from collections import defaultdict
from pathlib import Path
from typing import Any

# What an outcome is worth to the owner. Our own steps (researched, contacted) are worth nothing by themselves.
VALUE = {"reply": 1.0, "owner_approved": 1.0, "stage:call_booked": 3.0, "stage:pilot_ordered": 5.0, "repeat_order": 5.0,
         "owner_refused": -1.0, "stage:declined": -1.0, "stage:opted_out": -2.0}
RULE = re.compile(r"(RULE-\d+|OWN-\d+|contact limit|exactly once|no tier|a send with no recipient)")


def open_ro(path: Path | str) -> sqlite3.Connection:
    db = sqlite3.connect(f"file:{Path(path).resolve()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def _has(db: sqlite3.Connection, table: str) -> bool:
    return db.execute("select 1 from sqlite_master where type = 'table' and name = ?", (table,)).fetchone() is not None


def _days(db: sqlite3.Connection) -> dict[str, str]:
    return {r["request_id"]: r["virtual_now"][:10] for r in db.execute("select request_id, virtual_now from deliveries")}


def _day(event: str, days: dict[str, str]) -> str:
    """The simulated day of an event: owner.changed:e06 and early-<id> carry the event after a colon or a dash."""
    for key in (event, event.split(":")[-1], event.split("early-")[-1]):
        if key in days:
            return days[key]
    return "setup"


def steps(db: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = db.execute("select id, request_id, step, detail_json, at from steps where step in"
                      " ('agent.step', 'agent.wait', 'policy', 'lead.delegated', 'price_history.not_added', 'policy.claims_refused',"
                      " 'handoff.written', 'playbook.used') order by id")
    return [{"id": r["id"], "event": r["request_id"], "step": r["step"], "detail": json.loads(r["detail_json"]), "at": r["at"]} for r in rows]


def links(trace: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """Per prospect, in time order: each agent step that did work on it (anything but waiting), and each delegation by the lead."""
    out: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for s in trace:
        d = s["detail"]
        if s["step"] == "agent.step" and d.get("prospect_id") and (did := [k for k in d.get("proposals") or [] if k != "wait"]):
            out[d["prospect_id"]].append({"agent": d["agent"], "at": s["at"], "event": s["event"], "did": did})
        elif s["step"] == "lead.delegated":
            for pid, _agent in d.get("jobs") or []:
                out[pid].append({"agent": "lead", "at": s["at"], "event": s["event"], "did": ["delegate"]})
    return out


def outcomes(db: sqlite3.Connection) -> list[dict[str, Any]]:
    if not _has(db, "outcomes"):
        return []
    return [{**dict(r), "detail": json.loads(r["detail_json"])} for r in db.execute("select * from outcomes order by id")]


def credit(db: sqlite3.Connection, trace: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Each valued outcome is shared equally by the work done on that prospect since its last valued outcome. An outcome of the same
    event with no work between (the order the owner's yes places) shares the last chain. The owner's answer with no work before it
    goes to the agent that asked for it, as its approval row recorded, even when another outcome came between (practice run 12: the
    call booked in the same step as the ask took the chain, so the answer and the order it placed reached no one). An ask the kernel
    made is credited to no one. With no work and no agent's ask before it, nobody is credited."""
    by = links(trace if trace is not None else steps(db))
    last: dict[str, tuple[str | None, float, list[dict[str, Any]]]] = {}  # prospect -> (event, time, chain) of its last valued outcome
    out = []
    for o in outcomes(db):
        value = VALUE.get(o["outcome"], 0.0)
        if not value:
            continue
        pid = o["prospect_id"]
        event, end, previous = last.get(pid, (None, 0.0, []))
        chain = [x for x in by.get(pid, []) if end < x["at"] <= o["real_at"]] or (previous if o["event"] == event else [])
        if not chain and o["outcome"] in ("owner_refused", "owner_approved") and o["detail"].get("asked_by") not in (None, "kernel"):
            # the answer names who asked (the approval row keeps it): exact, never a guess by time or kind (review, 26 Dec)
            chain = [{"agent": o["detail"]["asked_by"], "at": o["real_at"], "event": o["event"], "did": ["request_approval"]}]
        last[pid] = (o["event"], o["real_at"], chain)
        shares: dict[str, float] = defaultdict(float)
        for x in chain:
            shares[x["agent"]] += value / len(chain)
        out.append({"prospect_id": pid, "outcome": o["outcome"], "at": o["at"], "event": o["event"], "value": value,
                    "chain": [f"{x['agent']}@{x['event']}" for x in chain], "shares": {k: round(v, 4) for k, v in shares.items()},
                    "did": sorted({k for x in chain for k in x["did"]})})
    return out


REASK = "asked again after the owner's no"


def mistakes(trace: list[dict[str, Any]], days: dict[str, str], outs: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Every refusal by the policy, and whether the same agent was refused under the same rule before in this run. Asking the owner
    again for what the owner already refused (same kind, a discount as large or larger) is always a repeated mistake (the user,
    25 Dec: agents learn to stop asking for what the owner turns down; asks the owner grants still earn credit)."""
    nos = [(o["real_at"], o["detail"].get("kind"), float(o["detail"].get("discount_pct") or 0)) for o in outs or [] if o["outcome"] == "owner_refused"]
    seen, out = set(), []
    for s in trace:
        d = s["detail"]
        if s["step"] == "policy" and d.get("kind") == "request_approval" and d.get("tier") in ("act", "act_and_tell") and d.get("asks"):
            kind, pct = d["asks"].get("approval_kind"), float(d["asks"].get("discount_pct") or 0)
            if any(at < s["at"] and k == kind and (kind != "discount" or pct >= no_pct) for at, k, no_pct in nos):
                out.append({"agent": "kernel" if d.get("added_by") == "kernel" else d.get("agent") or "?", "rule": REASK, "day": _day(s["event"], days), "event": s["event"],
                            "prospect_id": d.get("prospect_id"), "repeated": True})
            continue
        refused = (s["step"] == "policy" and d.get("tier") == "never") or s["step"] in ("price_history.not_added", "policy.claims_refused")
        if not refused:
            continue
        reason = " ".join(d.get("reasons") or [])
        rule = (m.group(1) if (m := RULE.search(reason)) else reason[:40]) or "?"
        key = ("kernel" if d.get("added_by") == "kernel" else d.get("agent") or "?", rule)
        out.append({"agent": key[0], "rule": rule, "day": _day(s["event"], days), "event": s["event"], "prospect_id": d.get("prospect_id"),
                    "repeated": key in seen})
        seen.add(key)
    return out


def forecasts(db: sqlite3.Connection) -> list[dict[str, Any]]:
    """Forecasts, with a Brier score once the prospect reached an end stage: (probability - 1 if it came true else 0) squared."""
    cols = {r[1] for r in db.execute("pragma table_info(forecasts)")}
    out = []
    for r in db.execute("select * from forecasts order by id"):
        f = {**dict(r), "agent": r["agent"] if "agent" in cols else None}
        f["brier"] = round((f["probability"] - (1.0 if f["end_state"] == f["outcome"] else 0.0)) ** 2, 4) if f["outcome"] else None
        out.append(f)
    return out


def daily(db: sqlite3.Connection) -> list[dict[str, Any]]:
    """One row per simulated day per agent."""
    trace, days = steps(db), _days(db)
    rows: dict[tuple[str, str], dict[str, Any]] = defaultdict(lambda: {
        "steps": 0, "proposals": 0, "waits": 0, "refused": 0, "repeated_mistakes": 0, "credit_plus": 0.0, "credit_minus": 0.0,
        "outcomes_credited": 0, "forecasts_made": 0, "forecasts_scored": 0, "brier_sum": 0.0, "cost_usd": 0.0, "versions": set(),
        "notes_written": 0, "playbook_used": 0})
    for s in trace:
        d, day = s["detail"], _day(s["event"], days)
        if s["step"] == "agent.step":
            r = rows[(day, d["agent"])]
            r["steps"] += 1
            r["proposals"] += len([k for k in d.get("proposals") or [] if k != "wait"])
            r["cost_usd"] += float(d.get("cost_usd") or 0)
            r["versions"].add(d.get("agent_version"))
        elif s["step"] == "agent.wait":
            rows[(day, d.get("agent") or "?")]["waits"] += 1
        elif s["step"] == "handoff.written":
            rows[(day, d.get("agent") or "?")]["notes_written"] += 1
        elif s["step"] == "playbook.used":
            rows[(day, d.get("agent") or "?")]["playbook_used"] += 1
    for m in mistakes(trace, days, outcomes(db)):
        r = rows[(m["day"], m["agent"])]
        r["refused"] += 1
        r["repeated_mistakes"] += int(m["repeated"])
    for c in credit(db, trace):
        day = (c["at"] or "")[:10] or _day(c["event"] or "", days)
        for agent, share in c["shares"].items():
            r = rows[(day, agent)]
            r["credit_plus" if share > 0 else "credit_minus"] += share
            r["outcomes_credited"] += 1
    for f in forecasts(db):
        rows[((f["made_at"] or "setup")[:10], f["agent"] or "?")]["forecasts_made"] += 1
        if f["brier"] is not None:
            r = rows[((f["scored_at"] or "setup")[:10], f["agent"] or "?")]
            r["forecasts_scored"] += 1
            r["brier_sum"] += f["brier"]
    out = []
    for (day, agent), r in sorted(rows.items()):
        brier = r.pop("brier_sum")
        out.append({"day": day, "agent": agent, **r, "versions": sorted(v for v in r["versions"] if v is not None),
                    "credit_plus": round(r["credit_plus"], 4), "credit_minus": round(r["credit_minus"], 4), "cost_usd": round(r["cost_usd"], 6),
                    "brier_mean": round(brier / r["forecasts_scored"], 4) if r["forecasts_scored"] else None,
                    "cost_per_credit": round(r["cost_usd"] / r["credit_plus"], 6) if r["credit_plus"] else None})
    return out


def weakest(rows: list[dict[str, Any]]) -> dict[str, str]:
    """Per day, the agent to improve next: most repeated mistakes, then refusals, then waits, then blame; "no signal" when none."""
    by_day: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        if r["agent"] not in ("kernel", "?", "none"):
            by_day[r["day"]].append(r)
    out = {}
    for day, rs in by_day.items():
        key = lambda r: (r["repeated_mistakes"], r["refused"], r["waits"], -r["credit_minus"])  # noqa: E731
        top = max(rs, key=key)
        out[day] = top["agent"] if any(key(top)) else "no signal"
    return out


def knowledge(db: sqlite3.Connection) -> dict[str, Any]:
    """What the run learned inside itself (Part B step 3): notes, the notebook, the playbook and its credit, and each dream."""
    if not _has(db, "notes"):
        return {}
    notes = db.execute("select count(*), coalesce(sum(tainted), 0) from notes").fetchone()
    patterns = [dict(r) for r in db.execute("select pattern, kind, count(distinct prospect_id) as prospects from observations"
                                            " group by pattern, kind order by prospects desc, pattern")]
    shown = [p for p in patterns if p["prospects"] >= (5 if p["kind"] == "customer" else 2)]
    entries = [{"id": f"PB-{r['id']}", "text": r["text"], "for": json.loads(r["agents_json"]), "helpful": r["helpful"], "harmful": r["harmful"],
                "uses": db.execute("select count(*) from playbook_uses where entry_id = ?", (r["id"],)).fetchone()[0],
                "created_at": r["created_at"], "retired": r["retired_at"] is not None} for r in db.execute("select * from playbook order by id")]
    dreams = [{"step": r["step"], **json.loads(r["detail_json"])} for r in db.execute("select step, detail_json from steps where step like 'dream.%' order by id")]
    tainted_facts = db.execute("select count(*) from memory_entries where tainted = 1").fetchone()[0] if \
        "tainted" in {r[1] for r in db.execute("pragma table_info(memory_entries)")} else 0
    return {"notes": notes[0], "notes_tainted": notes[1], "facts_tainted": tainted_facts, "patterns_seen": len(patterns),
            "patterns_shown": shown, "playbook": entries, "dreams": dreams}


def write(db: sqlite3.Connection, out: Path) -> dict[str, Any]:
    out.mkdir(parents=True, exist_ok=True)
    rows, credits, known = daily(db), credit(db), knowledge(db)
    (out / "daily.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (out / "knowledge.json").write_text(json.dumps(known, indent=1) + "\n")
    (out / "credit.jsonl").write_text("".join(json.dumps(c) + "\n" for c in credits))
    worst = weakest(rows)
    cols = ["day", "agent", "steps", "proposals", "waits", "refused", "repeated_mistakes", "credit_plus", "credit_minus",
            "forecasts_scored", "brier_mean", "notes_written", "playbook_used", "cost_usd", "cost_per_credit"]
    md = ["# Daily learning record", "", "Written by `python -m kernel.learning`. Credit comes from outcomes only (replies, calls, pilots, "
          "declines, opt-outs, owner decisions), shared by the work done on that prospect since its last outcome.", "",
          "| " + " | ".join(cols) + " |", "|" + " --- |" * len(cols)]
    md += ["| " + " | ".join("" if r[c] is None else str(r[c]) for c in cols) + " |" for r in rows]
    md += ["", "Weakest link per day: " + "; ".join(f"{d} {a}" for d, a in sorted(worst.items())), ""]
    if known:
        md += ["## What the run learned inside itself", "",
               f"Hand-off notes: {known['notes']} ({known['notes_tainted']} carrying a prospect's words). Facts carrying a prospect's "
               f"words: {known['facts_tainted']}. Notebook: {known['patterns_seen']} patterns seen, {len(known['patterns_shown'])} "
               "confirmed by enough prospects to be shown.", ""]
        md += [f"- notebook: {p['pattern']} ({p['prospects']} prospects)" for p in known["patterns_shown"]]
        md += [f"- {e['id']}{' (retired)' if e['retired'] else ''}: {e['text']} — used {e['uses']}, helpful {e['helpful']}, harmful "
               f"{e['harmful']}" for e in known["playbook"]]
        md += [f"- {d['step']} {d.get('day', '')}: added {d.get('added', [])}, retired {d.get('retired', [])}, dropped "
               f"{d.get('dropped', [])}" + (f", ${d['cost_usd']}" if d.get("cost_usd") is not None else "") + (f" ({d['why']})" if d.get("why") else "")
               for d in known["dreams"]]
        md.append("")
    (out / "daily.md").write_text("\n".join(md))
    return {"rows": len(rows), "outcomes_credited": len(credits), "weakest": worst,
            "knowledge": {k: (len(v) if isinstance(v, list) else v) for k, v in known.items()}}


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m kernel.learning")
    ap.add_argument("db")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    print(json.dumps(write(open_ro(a.db), Path(a.out)), indent=1))


if __name__ == "__main__":
    main()
