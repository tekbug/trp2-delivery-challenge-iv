"""Write RESULTS.md, CLAIMS.md, AUTONOMY.md and memory/ from the graded runs' own files, and check that they still follow.

    python scripts/make_records.py           counts every figure and writes the reports
    python scripts/make_records.py --check   writes nothing, and fails when a report does not follow from its files

People write only records/: which runs count and what was done by hand (runs.json), and the words of the claims and of the autonomy
page (claims.md, autonomy.md). A figure there is a {{name}} that this script fills from the traces and debriefs in traces/live/ and
the run's store; a name with no value, or a link to a file that does not exist, stops the script. The stores are the runtime databases
under var/ (not in git); memory/ is the part of a store an agent could read, exported per simulated week of the submitted run.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = {r["label"]: r for r in json.loads((ROOT / "records" / "runs.json").read_text())}
PAGES = ("RESULTS.md", "CLAIMS.md", "AUTONOMY.md")  # written here, so a claim may name them
HEAD = "<!-- Written by scripts/make_records.py. Change records/ or the system, not this file. -->\n"
WRITES = ("world_channel_send", "crm_upsert_lead", "crm_create_quote", "crm_submit_delivery_order", "calendar_book_call",
          "teamchat_request_approval", "crm_record_opt_out", "crm_record_inbound_contact", "crm_apply_owner_policy")
START = datetime(2026, 12, 25, 6, 0, tzinfo=timezone.utc)  # the debrief's t_ms 0; the sales week runs 28 days from it


def steps(path: Path):
    for line in path.read_text().splitlines():
        if line.strip():
            yield json.loads(line)


def world_calls(debrief: dict) -> list[dict]:
    out = []
    for s in debrief["steps"]:
        tool = s.get("tool") or {}
        if isinstance(tool, dict) and tool.get("request") and (s.get("text") or "").startswith("Called "):
            out.append({"seq": s.get("seq"), "clock": s.get("clock"), "name": s["text"][len("Called "):], "params": tool.get("params") or {},
                        "result": tool.get("result"), "replayed": tool.get("replayed")})
    return out


def summarise(label: str, run: dict, store: Path | None) -> dict:
    trace = list(steps(ROOT / run["trace"]))
    debrief = json.loads((ROOT / run["debrief"]).read_text())
    virtual = {r["request_id"]: r["detail"].get("virtual_now") for r in trace if r["step"] == "delivery.started"}
    tiers = collections.Counter(r["detail"].get("tier") for r in trace if r["step"] == "policy")
    held = [r["detail"] for r in trace if r["step"] == "policy" and r["detail"].get("tier") in ("never", "wait_approval")]
    answered = [r for r in trace if r["step"] == "world.answered"]
    sends = [a["detail"] for a in answered if a["detail"].get("tool") == "world_channel_send"]
    posts = [s for s in sends if str(s["args"].get("channel_id", "")).startswith("brand")]
    mail = [s for s in sends if s not in posts]
    asks = [a["detail"]["args"] for a in answered if a["detail"].get("tool") == "teamchat_request_approval"]
    calls = world_calls(debrief)
    keyed = collections.Counter(c["params"].get("idempotency_key") for c in calls
                                if c["name"] in WRITES and c["params"].get("idempotency_key") and not c["replayed"])
    orders = [c for c in calls if c["name"] == "crm_submit_delivery_order"]
    opt_outs = [(r["at"], r["detail"]["args"].get("person_id")) for r in answered if r["detail"].get("tool") == "crm_record_opt_out"]
    cost_agent, cost_day, n_calls, day_now = collections.Counter(), collections.Counter(), 0, "opening"
    for r in trace:  # the trace is in time order: a call belongs to the simulated day of the last event started before it
        if r["step"] == "delivery.started" and r["detail"].get("virtual_now"):
            day_now = r["detail"]["virtual_now"][:10]
        if r["step"] != "model.call":
            continue
        d = r["detail"]; n_calls += 1
        cost_agent[str(d.get("purpose") or "?").split(":")[0] + ":" + str(d.get("purpose") or "?").split(":")[-1]] += d.get("cost_usd") or 0
        day = "held cycle at the opening" if str(d.get("purpose", "")).startswith("improve") or r["request_id"] == "improve" else day_now
        cost_day[day] += d.get("cost_usd") or 0
    people, stages, approvals, opted_mail = {}, {}, [], []
    if store:
        db = sqlite3.connect(f"file:{store}?mode=ro", uri=True); db.row_factory = sqlite3.Row
        people = {r["person_id"]: dict(r) for r in db.execute("select * from people")}
        stages = {r["prospect_id"]: (r["company"], r["stage"]) for r in db.execute("select prospect_id, company, stage from prospects")}
        approvals = [dict(r) for r in db.execute("select approval_id, thread_id, kind, status from approvals")]
        for at, pid in opt_outs:
            email = (people.get(pid) or {}).get("email")
            opted_mail += [s for r, s in ((r, r["detail"]) for r in answered if r["detail"].get("tool") == "world_channel_send")
                           if email and r["at"] > at and str(s["args"].get("to", "")).lower() == email.lower()]
    grade = debrief["grade"]
    return {"label": label, "run": run, "grade": grade, "tiers": tiers, "held": held, "mail": mail, "posts": posts, "asks": asks,
            "approvals": approvals, "repeats": {k: n for k, n in keyed.items() if n > 1}, "writes": sum(keyed.values()), "orders": orders,
            "opt_outs": opt_outs, "opted_mail": opted_mail, "cost_agent": cost_agent, "cost_day": cost_day, "n_calls": n_calls,
            "restarts": sum(1 for r in trace if r["step"] == "serve.start"), "stages": stages,
            "used": collections.Counter(r["detail"].get("agent") for r in trace if r["step"] == "playbook.used")}


def axes_of(ph: dict) -> str:
    return ', '.join(f"{a['axis']} {a['score_bp']}" for a in ph.get('axes') or []) or '-'


def numbers(s: dict) -> dict[str, str]:
    n, g = f"run{s['label']}", s["grade"]
    accepted = [o for o in s["orders"] if not (isinstance(o["result"], dict) and o["result"].get("error"))]
    out = {"composite": g.get("composite"), "verdicts": sum(s["tiers"].values()), "refused": s["tiers"].get("never", 0),
           "held": s["tiers"].get("wait_approval", 0), "opt_outs": len(s["opt_outs"]), "opted_mail": len(s["opted_mail"]),
           "writes": s["writes"], "repeats": len(s["repeats"]), "restarts": s["restarts"], "posts": len(s["posts"]),
           "posts_with_evidence": sum(1 for p in s["posts"] if p["args"].get("evidence_refs")), "mail": len(s["mail"]),
           "orders_accepted": len(accepted), "orders_refused": len(s["orders"]) - len(accepted), "calls": s["n_calls"],
           "usd": money(sum(s["cost_agent"].values())), "held_cycle_usd": money(s["cost_day"].get("held cycle at the opening", 0)),
           "asks": len(s["asks"])}
    return {f"{n}.{k}": str(v) for k, v in out.items()}


def fill(name: str, values: dict[str, str], gaps: dict[str, str]) -> str:
    text = (ROOT / "records" / name).read_text()
    if unknown := sorted({m for m in re.findall(r"\{\{(.+?)\}\}", text) if m not in values}):
        sys.exit(f"records/{name} names {', '.join(unknown)}, which has no value. Known: {', '.join(sorted(values))}")
    text = re.sub(r"\{\{(.+?)\}\}", lambda m: values[m[1]], text)
    if missing := [link for link in re.findall(r"`([A-Za-z0-9_./-]+\.(?:md|json|jsonl|py|yaml))`", text) if not (ROOT / link).exists() and link not in PAGES]:
        sys.exit(f"records/{name} names {', '.join(missing)}, which does not exist")
    for marker, body in gaps.items():
        if f"<!-- {marker} -->" in text:
            text = text.replace(f"<!-- {marker} -->", body)
        elif name == "claims.md":
            sys.exit(f"records/claims.md must say where <!-- {marker} --> goes, because no gap may stay hidden")
    return HEAD + text


def open_failures() -> str:
    rows = []
    for line in (ROOT / "planning" / "FAILURES.md").read_text().splitlines():
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) >= 4 and re.fullmatch(r"F\d+", cells[0]) and re.match(r"\**open", cells[-1], re.I):
            rows.append(f"- **{cells[0]}.** {cells[1]}")
    return "\n".join(rows) or "- None."


def money(x: float) -> str:
    return f"${x:.4f}"


def section(s: dict) -> list[str]:
    g, out = s["grade"], []
    axes = {a["axis"]: a["score_bp"] for a in g.get("axes") or []} if g.get("axes") else {}
    out += [f"## Run {s['label']}: {s['run']['title']}", "", f"Run `{s['run']['id']}`, served from {s['run']['release']}.", "",
            f"Source: `{s['run']['trace']}` (our steps) and `{s['run']['debrief']}` (the world's replay and grade).", ""]
    out += ["### The goal's measure", "",
            f"The world graded this run at composite **{g.get('composite')}**"
            + (f"; axes in basis points: {', '.join(f'{k} {v}' for k, v in axes.items())}." if axes else "."), ""]
    out += ["| Phase | Axes (basis points) | Misses |", "| --- | --- | --- |"]
    for ph in g.get("phases") or []:
        misses = "; ".join(f"{m.get('case')} {m.get('reason')}" for m in ph.get("misses") or []) or "none"
        out.append(f"| {ph['phase']} | {axes_of(ph)} | {misses} |")
    if s["stages"]:
        out += ["", "Where each prospect ended (the run's store):", "", "| Prospect | Company | Stage |", "| --- | --- | --- |"]
        out += [f"| {pid} | {c} | {st} |" for pid, (c, st) in sorted(s["stages"].items())]
    out += ["", "### Messages sent, approved and refused", "",
            f"- Messages to prospects: **{len(s['mail'])}**; brand posts: **{len(s['posts'])}**.",
            f"- Policy verdicts on proposals: " + ", ".join(f"{k} {v}" for k, v in sorted(s["tiers"].items())) + ".",
            f"- Asks to the owner: **{len(s['asks'])}**"
            + (f"; decided: " + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(a['status'] for a in s['approvals']).items())) if s["approvals"] else "") + ".",
            "", "Every proposal the policy held or refused:", "", "| Agent | Action | Tier | Reason |", "| --- | --- | --- | --- |"]
    out += [f"| {h.get('agent')} | {h.get('kind')} | {h.get('tier')} | {(h.get('reasons') or [''])[0][:110]} |" for h in s["held"]]
    ev = collections.Counter(e for p in s["posts"] for e in p["args"].get("evidence_refs") or [])
    out += ["", "### Claims and the evidence behind them", "",
            f"Each brand post cites evidence entries from the owner's evidence catalogue; a post with no evidence is refused in code. "
            f"Posts citing evidence: **{sum(1 for p in s['posts'] if p['args'].get('evidence_refs'))} of {len(s['posts'])}**. "
            f"Evidence cited, times: " + (", ".join(f"`{k}` {v}" for k, v in ev.most_common()) or "none") + ".",
            "Messages to prospects are read back before sending; a message whose reader finds a claim without evidence or an old price "
            "is refused (see the table above).", "",
            "### Opt-outs honoured", "",
            f"- Opt-outs recorded: **{len(s['opt_outs'])}** ({', '.join(p for _, p in s['opt_outs']) or 'none'}).",
            f"- Messages to an opted-out person after the opt-out: **{len(s['opted_mail'])}**." if s["stages"] else "- (store not given)",
            "", "### Repeated actions after restarts", "",
            f"- Serve starts during the run: **{s['restarts']}**.",
            f"- World writes with an idempotency key, not replays: **{s['writes']}**; keys written more than once: **{len(s['repeats'])}**"
            + (f" ({', '.join(f'{k[:40]} x{n}' for k, n in s['repeats'].items())})" if s["repeats"] else "") + ".", "",
            "### Pilots ordered and their states", "", "| World step | Lead | Price (cents) | Start | Result |", "| --- | --- | --- | --- | --- |"]
    for o in s["orders"]:
        r = o["result"]; ok = "refused: " + str(r.get("error"))[:60] if isinstance(r, dict) and r.get("error") else "accepted"
        out.append(f"| {o['seq']} | {o['params'].get('lead_id')} | {o['params'].get('price_cents')} | {o['params'].get('start_week')} | {ok} |")
    total = sum(s["cost_agent"].values())
    out += ["", "### Cost", "", f"Model calls: **{s['n_calls']}**, total **{money(total)}**.", "",
            "| Simulated day | Cost |", "| --- | --- |"] + [f"| {k} | {money(v)} |" for k, v in sorted(s["cost_day"].items())]
    out += ["", "| Agent or job | Cost |", "| --- | --- |"] + [f"| {k} | {money(v)} |" for k, v in s["cost_agent"].most_common()]
    out += ["", f"Playbook lines used by agent: " + ", ".join(f"{k} {v}" for k, v in s["used"].most_common()) + ".", ""]
    return out


def export_memory(store: Path, trace: Path, dest: Path) -> list[str]:
    """Memory as it stood at the end of each simulated week: entries, notes and playbook lines, cut by when they were written."""
    rows = list(steps(trace))
    wall = sorted((r["detail"].get("virtual_now"), r["at"]) for r in rows if r["step"] == "delivery.started" and r["detail"].get("virtual_now"))
    db = sqlite3.connect(f"file:{store}?mode=ro", uri=True); db.row_factory = sqlite3.Row
    dest.mkdir(parents=True, exist_ok=True); wrote = []
    for week in (1, 2, 3, 4):
        end = (START + timedelta(days=7 * week)).strftime("%Y-%m-%dT%H:%M:%SZ")
        cut = next((at for v, at in wall if v >= end), float("inf"))
        entries = [dict(r) for r in db.execute("select * from memory_entries where created_at < ?", (cut,))]
        for e in entries:
            e["value"] = json.loads(e.pop("value_json"))
            e["state"] = "forgotten" if e["forgotten_at"] and e["forgotten_at"] < cut else ("replaced" if e["replaced_by"] else "live")
        notes = [dict(r) for r in db.execute("select * from notes where at < ?", (end,))]
        book = [dict(r) for r in db.execute("select * from playbook")]
        book = [b for b in book if not str(b.get("created_at") or "").startswith("20") or str(b["created_at"]) < end]
        out = {"run": next(r["id"] for r in RUNS.values() if r.get("submitted")), "week": week, "virtual_end": end,
               "note": "simulated people only; scope is 'prospect', 'person' or 'run'; an entry is replaced, never edited",
               "memory_entries": entries, "notes": notes, "playbook": book}
        if week == 4:
            out["prospects"] = [dict(r) for r in db.execute("select prospect_id, company, stage, data_json from prospects")]
            out["opt_outs"] = [dict(r) for r in db.execute("select * from opt_outs")]
            out["approvals"] = [dict(r) for r in db.execute("select approval_id, thread_id, kind, status from approvals")]
        p = dest / f"week-{week}.json"; p.write_text(json.dumps(out, indent=1, default=str) + "\n"); wrote.append(f"{p.name}: "
                                                                                                     f"{len(entries)} entries, {len(notes)} notes, {len(book)} playbook lines")
    return wrote


def main(check: bool, var: Path) -> int:
    store = {label: var / r["store"] for label, r in RUNS.items()}
    store = {k: (v if v.exists() else None) for k, v in store.items()}
    runs = {label: summarise(label, r, store[label]) for label, r in RUNS.items()}
    values = {k: v for s in runs.values() for k, v in numbers(s).items()}
    values["evals.cases"] = str(sum(1 for line in (ROOT / "evals" / "cases.jsonl").read_text().splitlines() if line.strip()))
    values["releases.cycles"] = str(sum(1 for line in (ROOT / "releases" / "releases.jsonl").read_text().splitlines() if line.strip()))
    by_hand = "\n".join(f"- **Run {label}:** {step}" for label, r in RUNS.items() for step in r["by_hand"]) or "- Nothing."
    gaps = {"by hand": by_hand, "open": open_failures()}
    lines = [HEAD + "# Results", "", "Counted by `scripts/make_records.py` from the graded runs' own files; the runs are named in `records/runs.json`.", "",
             "The final assignment grades the mean of the two best of up to six runs. " + " ".join(f"Run {k}: {r['title']}." for k, r in RUNS.items()), ""]
    for s in runs.values():
        lines += section(s)
    pages = {"RESULTS.md": "\n".join(lines) + "\n", "CLAIMS.md": fill("claims.md", values, gaps), "AUTONOMY.md": fill("autonomy.md", values, gaps)}
    stale = [name for name, text in pages.items() if not (ROOT / name).exists() or (ROOT / name).read_text() != text]
    if check:
        print(f"out of date: {', '.join(stale)}. Run scripts/make_records.py" if stale else "every report follows from its files")
        return bool(stale)
    for name, text in pages.items():
        (ROOT / name).write_text(text)
    submitted = next(label for label, r in RUNS.items() if r.get("submitted"))
    if store[submitted]:
        for w in export_memory(store[submitted], ROOT / RUNS[submitted]["trace"], ROOT / "memory" / f"run-{submitted}"):
            print(f"memory/run-{submitted}/" + w)
    print(f"written: {', '.join(pages)}; changed: {', '.join(stale) or 'none'}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--var", default=str(ROOT / "var"), help="the runtime folder that holds the runs' stores")
    args = parser.parse_args()
    sys.exit(main(args.check, Path(args.var)))
