"""E014: practice runs played back to back on one frozen kernel, with no change by us between them. Did the agents learn?

    python experiments/E014-hands-off-learning/curve.py traces/practice/practice-run-11-steps-*.jsonl ... [--home <serving checkout>]

For each run, from its own trace and its own store (named by the next run's `store.moved`, or the serving checkout's operator.db for
the last one), and from releases/releases.jsonl: the agent versions it ran, what the dream wrote, which lines the agents used and how
the world's outcomes credited them, the cycle that followed the run and its gate, the world's outcomes, the policy's refusals, and
the money. It writes result.json and curve.md beside this file. Nothing here is typed by hand.
"""
import argparse
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from kernel import learning  # noqa: E402


def rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def store_of(i: int, traces: list[list[dict]], home: Path) -> Path | None:
    nxt = traces[i + 1] if i + 1 < len(traces) else None
    moved = next((r["detail"]["to"] for r in nxt or [] if r["step"] == "store.moved"), None)
    path = home / moved if moved else home / "var" / "operator.db"
    return path if path.exists() else None


def one(label: str, steps: list[dict], db_path: Path | None, releases: dict[str, dict]) -> dict:
    d = lambda r: r.get("detail") or {}  # noqa: E731
    versions = sorted({(d(r)["agent"], d(r)["agent_version"]) for r in steps if r["step"] == "agent.step" and d(r).get("agent")})
    dreams = [r for r in steps if r["step"].startswith("dream.")]
    added = [x for r in dreams if r["step"] == "dream.playbook" for x in d(r).get("added") or []]
    used = Counter(e for r in steps if r["step"] == "playbook.used" for e in d(r).get("entries") or [])
    cycles = [d(r) for r in steps if r["step"] == "improve.cycle"]
    serving = sum(float(d(r).get("cost_usd") or 0) for r in steps if r["step"] == "model.call" and r.get("request_id") != "improve"
                  and not str(d(r).get("purpose") or "").startswith("dream"))  # the dream's own cost is counted with the dreams
    out = {"run": label, "events": sum(r["step"] == "delivery.started" for r in steps), "agents_ran": [f"{a} v{v}" for a, v in versions],
           "dreams": {"wrote": sum(r["step"] == "dream.playbook" for r in dreams), "skipped": sum(r["step"] == "dream.skipped" for r in dreams),
                      "failed": sum(r["step"] == "dream.failed" for r in dreams), "lines_added": added,
                      "lines_dropped": sum(len(d(r).get("dropped") or []) for r in dreams),
                      "cost_usd": round(sum(float(d(r).get("cost_usd") or 0) for r in dreams), 6)},
           "playbook_used": dict(used), "serving_model_usd": round(serving, 6),
           "learning_model_usd": round(sum(float(d(r).get("cost_usd") or 0) for r in steps  # every call a cycle made, cancelled or not
                                           if r["step"] == "model.call" and r.get("request_id") == "improve"), 6),
           "carried_in": [e for r in steps if r["step"] == "playbook.carried_in" for e in d(r).get("entries") or []],
           "carried_out": [d(r) for r in steps if r["step"] == "playbook.carried_out"][-1:],
           "held": [d(r) for r in steps if r["step"] == "improve.held"]}
    if db_path is not None:
        db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        db.row_factory = sqlite3.Row
        pb = [dict(x) for x in db.execute("select id, text, agents_json, helpful, harmful, retired_at from playbook order by id")] \
            if learning._has(db, "playbook") else []
        out["playbook"] = [{"id": f"PB-{x['id']}", "for": json.loads(x["agents_json"]), "helpful": x["helpful"], "harmful": x["harmful"],
                            "retired": bool(x["retired_at"]), "text": x["text"]} for x in pb]
        trace = learning.steps(db)
        outs = learning.outcomes(db)
        out["world"] = {"outcomes": dict(Counter(o["outcome"] for o in outs)),
                        "value": round(sum(learning.VALUE.get(o["outcome"], 0.0) for o in outs), 2),
                        "credited_to": dict(sum((Counter(c["shares"]) for c in learning.credit(db, trace)), Counter()))}
        found = learning.mistakes(trace, learning._days(db), outs)
        out["refusals"] = {"all": len(found), "repeated": sum(m["repeated"] for m in found),
                           "by": dict(Counter(f"{m['agent']}: {m['rule']}" for m in found))}
    out["cycles"], out["cycles_from_last"] = [], []
    for c in cycles:
        rel = releases.get(c.get("cycle") or "", {})
        out["cycles"].append({"outcome": c.get("outcome"), "kind": c.get("kind") or rel.get("kind"), "agent": c.get("agent"),
                              "graduated": c.get("graduated") or rel.get("graduated"), "ungated": c.get("ungated") or rel.get("ungated"),
                              "gate": {k: (rel.get("gate") or {}).get(k) for k in ("rule", "cases", "hidden_cases", "champion_rate",
                                                                                    "challenger_rate", "wins", "losses", "why")} if rel.get("gate") else None,
                              "mock_week": rel.get("mock_week"), "version": f"v{rel['candidate_version']}" if rel.get("candidate_version") else None,
                              "signals": rel.get("signals"), "why": c.get("why"), "cost_usd": c.get("cost_usd")})
        if c.get("day") == "after the last run":  # a stopped run is learnt from when the next opens: it is the last run's cycle
            out["cycles_from_last"].append(out["cycles"].pop())
    return out


def md(result: list[dict]) -> str:
    lines = ["# E014: did the agents learn on their own?", "", "Written by `curve.py` from each run's trace and store and from "
             "`releases/releases.jsonl`. Nothing here is typed by hand.", "",
             "| Run | Agents it ran | Lines carried in | Dreams (lines added) | Lines used | Lines (helpful/harmful) | Carried out | "
             "Cycle on it | Model $: serving + dreams + learning paid in this run |", "| --- | --- | ---: | --- | ---: | --- | --- | --- | ---: |"]
    for r in result:
        cyc = "; ".join(f"{c['outcome']} ({c['kind'] or '-'}, {c['agent'] or '-'}{', ' + c['version'] if c['version'] else ''})"
                        for c in r["cycles"]) or "none"
        cred = ", ".join(f"{p['id']} {p['helpful']}/{p['harmful']}" for p in r.get("playbook") or []) or "-"
        money = f"{r['serving_model_usd']:.4f} + {r['dreams']['cost_usd']:.4f} + {r['learning_model_usd']:.4f}"
        out = r["carried_out"][0] if r["carried_out"] else None
        lines.append(f"| {r['run']} | {', '.join(r['agents_ran']) or '-'} | {len(r['carried_in'])} | {r['dreams']['wrote']} "
                     f"({len(r['dreams']['lines_added'])}) | {sum(r['playbook_used'].values())} | {cred} | "
                     f"{(str(out['lines']) + ' ' + str(out['credit'])) if out else '-'} | {cyc} | {money} |")
    lines += ["", "## The lines the dream wrote", ""]
    for r in result:
        for p in r.get("playbook") or []:
            lines.append(f"- {r['run']} {p['id']} for {', '.join(p['for'])}: {p['text']} (helpful {p['helpful']}, harmful {p['harmful']}"
                         f"{', retired' if p['retired'] else ''})")
    lines += ["", "## The cycles and their gates", ""]
    for r in result:
        for c in r["cycles"]:
            lines.append(f"- After {r['run']}: {c['outcome']}, {c['kind'] or '-'} for {c['agent'] or '-'}; graduated {c['graduated'] or '-'}; "
                         f"ungated {c['ungated'] or '-'}; gate {json.dumps(c['gate'])}; mock week {c['mock_week'] or '-'}; why {c['why'] or '-'}")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("traces", nargs="+")
    ap.add_argument("--home", default=str(ROOT), help="the serving checkout, whose var/ holds the run stores")
    a = ap.parse_args()
    home = Path(a.home)
    rel_file = home / "releases" / "releases.jsonl"
    releases = {json.loads(x)["cycle"]: json.loads(x) for x in rel_file.read_text().splitlines() if x.strip()} if rel_file.exists() else {}
    paths = [Path(t) for t in a.traces]
    traces = [rows(p) for p in paths]
    result = [one(p.name.split("-steps")[0], t, store_of(i, traces, home), releases) for i, (p, t) in enumerate(zip(paths, traces))]
    for i, r in enumerate(result):  # money stays with the trace that paid it; the cycle is listed under the run it learnt from
        later = r.pop("cycles_from_last")
        if i:
            result[i - 1]["cycles"] += [{**c, "paid_in": r["run"]} for c in later]
    (HERE / "result.json").write_text(json.dumps(result, indent=1) + "\n")
    (HERE / "curve.md").write_text(md(result))
    print(md(result))


if __name__ == "__main__":
    main()
