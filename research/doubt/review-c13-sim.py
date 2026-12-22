"""Simulate the C13 writer rules as written, to find where they break.

Rules modelled (artifact lines 49-51, 64-66):
  R1 each write keyed by inbound event id (duplicates write once)
  R2 time = virtual time stamped on the delivery
  R3 a late, older event appends to history but does not replace a newer value
  R4 forget = tombstone on the whole history of the named field
The artifact does not say whether a set field write is a whole snapshot or a delta,
so both readings are run.
"""
import itertools, random

def run(events, mode):
    seen, hist, cur, cur_t, tomb = set(), [], {}, {}, {}
    for ev in events:
        if ev["id"] in seen:           # R1
            continue
        seen.add(ev["id"])
        t = ev["t"]                    # R2
        if ev.get("forget"):
            f = ev["forget"]
            for h in hist:
                if h["field"] == f:
                    h["forgotten"] = True   # R4: history as it stands now
            cur.pop(f, None); cur_t.pop(f, None)
            continue
        f, v = ev["field"], ev["value"]
        hist.append({"id": ev["id"], "field": f, "value": v, "t": t})
        if f in cur_t and t < cur_t[f]:      # R3
            continue
        if mode == "snapshot" or not isinstance(v, tuple):
            cur[f] = v if not isinstance(v, tuple) else set(v[1])
        else:                                 # delta: ("add"/"remove", members)
            op, members = v
            s = set(cur.get(f, set()))
            s = s | set(members) if op == "add" else s - set(members)
            cur[f] = s
        cur_t[f] = t
    return cur, hist

print("== 1. set field, delta reading: two adds, second delivered first (event.reorder)")
evs = [{"id": "e2", "t": 2, "field": "objections", "value": ("add", ["price"])},
       {"id": "e1", "t": 1, "field": "objections", "value": ("add", ["security"])}]
cur, _ = run(evs, "delta"); print("   final objections:", cur["objections"], " expected {'price','security'}")

print("== 2. set field, snapshot reading: each message states only what it mentions, in order")
evs = [{"id": "e1", "t": 1, "field": "objections", "value": ("snap", ["security"])},
       {"id": "e2", "t": 2, "field": "objections", "value": ("snap", ["price"])}]
cur, _ = run(evs, "snapshot"); print("   final objections:", cur["objections"], " expected {'price','security'} (security was never withdrawn)")

print("== 3. forget, then a held-back older message arrives")
evs = [{"id": "e2", "t": 5, "forget": "timing"},
       {"id": "e1", "t": 3, "field": "timing", "value": "now"}]
cur, hist = run(evs, "delta")
print("   current timing after forget:", cur.get("timing"), "| history:", [(h['id'], h['value'], h.get('forgotten', False)) for h in hist])

print("== 4. two messages at the same virtual tick: final value depends on arrival order")
a = {"id": "eA", "t": 7, "field": "timing", "value": "now"}
b = {"id": "eB", "t": 7, "field": "timing", "value": "later"}
print("   A then B ->", run([a, b], "delta")[0]["timing"], "; B then A ->", run([b, a], "delta")[0]["timing"])

print("== 5. stamp is the time of delivery, not of sending (event.reorder holds a delivery back)")
# person says 'now' at send-time 1, then 'never' at send-time 2; the first is held back and delivered at 3
sent = [("e1", 1, "now"), ("e2", 2, "never")]
delivered = [("e2", 2, "never"), ("e1", 3, "now")]   # stamp = delivery tick
cur, _ = run([{"id": i, "t": t, "field": "timing", "value": v} for i, t, v in delivered], "delta")
print("   final timing:", cur["timing"], " the person's last word was 'never'")

print("== 6. replay determinism: 4 messages, 2 share a tick, all arrival orders")
evs = [{"id": "e1", "t": 1, "field": "timing", "value": "this quarter"},
       {"id": "e2", "t": 2, "field": "timing", "value": "now"},
       {"id": "e3", "t": 2, "field": "timing", "value": "later"},
       {"id": "e4", "t": 1, "field": "timing", "value": "never"}]
outs = {}
for p in itertools.permutations(evs):
    outs.setdefault(run(list(p), "delta")[0]["timing"], 0)
    outs[run(list(p), "delta")[0]["timing"]] += 1
print("   final values over 24 orders:", outs)
