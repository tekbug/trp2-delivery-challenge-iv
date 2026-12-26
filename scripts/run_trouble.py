"""Count graded run 2's timeouts and what followed, from our own trace. Prints JSON."""
import json, sys, collections, datetime as dt
T = sys.argv[1]
utc = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc)
rows = [json.loads(l) for l in open(T)]
def is_timeout(s): return "Timeout" in s or "timed out" in s.lower()
c = collections.Counter(); by_tool = collections.Counter(); tmo_at = []; first_ev = None; vt = []
refused = collections.Counter(); refused_tool = collections.Counter(); failed_actions = collections.Counter()
seed = None; parked = 0; deliveries = collections.Counter(); late = []
for r in rows:
    s, d = r["step"], r.get("detail") or {}
    txt = json.dumps(d)
    if s == "delivery.started":
        vt.append(d.get("virtual_now")); deliveries[d.get("kind")] += 1
        first_ev = first_ev or r["at"]
    if s == "market.seed_failed": seed = (r["at"], d.get("error"))
    if is_timeout(txt) and s in ("world.retry", "market.seed_failed", "market.channels_unread", "action.failed", "market.ask_failed",
                                 "world.failed", "delivery.parked", "market.record_failed", "world.error"):
        c[s] += 1; by_tool[(s, d.get("tool") or "-")] += 1; tmo_at.append(r["at"])
    if s == "world.refused":
        err = str(d.get("error"))
        refused[err.split(": ", 1)[-1][:60]] += 1; refused_tool[d.get("tool")] += 1
    if s == "action.failed": failed_actions[str(d.get("tool"))] += 1
    if s == "delivery.parked": parked += 1
    if s == "delivery.finished" and isinstance(d.get("seconds"), (int, float)) and d["seconds"] > 10: late.append(d["seconds"])
steps = collections.Counter(r["step"] for r in rows)
out = {
    "trace": T, "lines": len(rows),
    "serve_start_utc": str(utc(next(r["at"] for r in rows if r["step"] == "serve.start"))),
    "first_event_utc": str(utc(first_ev)) if first_ev else None, "last_line_utc": str(utc(rows[-1]["at"])),
    "virtual_first": min(v for v in vt if v) if vt else None, "virtual_last": max(v for v in vt if v) if vt else None,
    "deliveries_by_kind": dict(deliveries),
    "seed_failed": [str(utc(seed[0])), seed[1]] if seed else None,
    "timeouts_by_step": dict(c), "timeouts_by_step_and_tool": {f"{a} {b}": n for (a, b), n in by_tool.most_common()},
    "timeout_window_utc": [str(utc(min(tmo_at))), str(utc(max(tmo_at)))] if tmo_at else None,
    "world_refused_by_reason": dict(refused), "world_refused_by_tool": dict(refused_tool),
    "action_failed_by_tool": dict(failed_actions), "delivery_parked": parked,
    "slow_deliveries_over_10s": late,
    "prospects_by_source": None,
    "step_counts": {k: v for k, v in steps.most_common() if k in ("world.retry", "world.refused", "action.failed", "effect.refused_by_world",
                    "market.record_failed", "market.channels_unread", "market.seed_failed", "delivery.parked", "delivery.finished",
                    "model.call", "delivery.started")},
}
print(json.dumps(out, indent=1))
