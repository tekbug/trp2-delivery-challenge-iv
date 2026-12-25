"""One improvement cycle (DESIGN U15, C9), run only when there is a signal and only from its own wallet ($10 for the week).

    python -m kernel.improve.cycle [--trace traces/x.jsonl ...] [--cap 0.40] [--k 3]

1. Signals: the champion's failures on the public eval cases, and typed events from run traces (policy refusals, waits, dropped
   proposals). Message text is never read here.
2. Dreaming (Sonnet 5.6): the trace events of the weakest agent become a few itemized lessons, each naming its source.
3. Proposer (Sonnet 5.6): new instructions and lessons for that one agent, from its failing public cases and the lessons. It may change
   only the improvable fields (registry.IMPROVABLE); anything else refuses the candidate before a single eval call.
4. Examiner (Gemini Helium, a third family): hidden variants of the cases from a secret seed, their wording rewritten. They live in
   var/holdout/ and never reach the proposer.
5. Gate (kernel/improve/gate.py) on the public cases and the hidden variants, both versions on the agents' own model.
Nothing the loop keeps may name a person, a company or an address: lessons that do are dropped, a proposal that adds one is
refused, and the rationale is recorded with them hidden (the user's rule: never carry a client's details into a later build).
Before a promotion, `confirm` (in serving: the whole mock week, live, twin/week.py) must pass on the candidate.
6. Promote: the agent file gets the new version, the old one goes to registries/history/, and every cycle, promoted or not, is a line
   in releases/releases.jsonl.
"""
import argparse
import asyncio
import json
import os
import re
import secrets
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Awaitable, Callable, Iterable

import jsonschema
import yaml

from .. import registry
from ..agents import PROPOSAL_FIELDS, Subject, compile_context
from ..models import BudgetExceeded, ModelError, Models, OpenRouterModels, Wallet, account_left, openrouter_key
from ..operator import EMAIL
from . import cases as evals
from .gate import CHECKPOINT, decide, order, rate

ROOT = Path(__file__).resolve().parents[2]
# The checkout whose .env, improvement spend, run stores and stop switch a cycle reads: this one, or the serving checkout when the
# cycle runs from a worktree (Part B, branch learning). Code, registries, cases and hidden variants stay in ROOT.
HOME = Path(os.environ.get("OPERATOR_HOME") or ROOT)
WEEK_CAP = 2.0  # the account held $2.75 for everything this week (the user, 25 Dec); the binding limit is improvement_room()
SERVING_RESERVE = 0.90  # kept for serving the graded run; SERVING_RESERVE_USD overrides it
PROPOSER = "anthropic/claude-sonnet-5.6"
EXAMINER = "google/gemini-helium"


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---- the week's wallet, kept apart from serving and across restarts

def spent(root: Path = ROOT) -> float:
    f = root / "var" / "improve-spend.json"
    return float(json.loads(f.read_text())["spent_usd"]) if f.exists() else 0.0


def add_spent(amount: float, root: Path = ROOT) -> float:
    f = root / "var" / "improve-spend.json"
    f.parent.mkdir(exist_ok=True)
    total = round(spent(root) + amount, 6)
    f.write_text(json.dumps({"spent_usd": total, "cap_usd": WEEK_CAP, "at": _now()}))
    return total


def improvement_room(account: float | None, week_spent: float, cycle_cap: float, reserve: float | None = None) -> float:
    """What one cycle may spend: never the serving reserve, never past the week's cap, and nothing when the balance is unknown."""
    if account is None:
        return 0.0
    reserve = float(os.environ.get("SERVING_RESERVE_USD") or SERVING_RESERVE) if reserve is None else reserve
    return max(0.0, min(cycle_cap, account - reserve, WEEK_CAP - week_spent))


# ---- 1. signals

def trace_signals(steps: list[dict[str, Any]]) -> Counter:
    """Per agent: proposals the policy refused, waits, proposals dropped as not allowed. Typed fields only."""
    c: Counter = Counter()
    for s in steps:
        d = s.get("detail") or {}
        if s.get("step") == "policy" and d.get("tier") == "never":
            c[d.get("agent") or "?"] += 2
        elif s.get("step") == "agent.wait":
            c[d.get("agent") or "?"] += 1
        elif s.get("step") == "agent.step" and d.get("dropped"):
            c[d.get("agent") or "?"] += len(d["dropped"])
    return c


def eval_signals(results: list[dict[str, Any]]) -> Counter:
    return Counter({a: n for a, n in Counter(r["agent"] for r in results for x in r["runs"] if not x["passed"]).items()})


def pick_agent(results: list[dict[str, Any]], steps: list[dict[str, Any]], agents: set[str]) -> str | None:
    total = eval_signals(results) + trace_signals(steps)
    ranked = [a for a, _ in total.most_common() if a in agents]
    return ranked[0] if ranked else None


# ---- 2. dreaming

LESSONS_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["lessons"],
                  "properties": {"lessons": {"type": "array", "maxItems": 5, "items": {
                      "type": "object", "additionalProperties": False, "required": ["text", "source"],
                      "properties": {"text": {"type": "string", "maxLength": 300}, "source": {"type": "string", "maxLength": 120}}}}}}


async def dream(models: Models, agent_id: str, steps: list[dict[str, Any]]) -> list[dict[str, str]]:
    events = []
    for s in steps:
        d = s.get("detail") or {}
        if d.get("agent") == agent_id and s.get("step") in ("policy", "agent.wait", "agent.step", "approval.dropped", "world.no_tool"):
            keep = {k: d.get(k) for k in ("kind", "tier", "reasons", "proposals", "dropped", "reason") if d.get(k)}
            events.append({"id": s.get("id"), "step": s.get("step"), **keep})
    if not events:
        return []
    ans = await models.complete(
        system="You turn an agent's trace events into at most five short, general lessons for that agent. Each lesson names the "
               "event ids it comes from in source. Never copy message text, names or addresses; never state a price, a product claim "
               "or a rule the owner did not give. A lesson says what to do next time, in one sentence.",
        user=json.dumps({"agent": agent_id, "events": events[-60:]}), model=PROPOSER, effort="low", max_tokens=1200,
        purpose="improve:dream", schema=LESSONS_SCHEMA)
    try:
        data = json.loads(ans.text)
        jsonschema.validate(data, LESSONS_SCHEMA)
    except (ValueError, jsonschema.ValidationError):
        return []
    return data["lessons"]


# ---- names: what the loop may never keep

def _domain(email: str) -> set[str]:
    """The registrable label of an address's host: gus@mail.ashgrove.example gives ashgrove."""
    labels = email.rpartition("@")[2].lower().split(".")
    return {labels[-2]} if len(labels) >= 2 and len(labels[-2]) >= 4 else set()


def names_from(people: Iterable[dict[str, Any]] = (), companies: Iterable[str] = (), texts: Iterable[str] = ()) -> set[str]:
    """People's names and their parts, companies and their first word, address domains. Lowercase entries match in any case."""
    out: set[str] = set()
    for person in people:
        name = (person.get("name") or "").strip()
        if name:
            out |= {name} | {t for t in name.split() if len(t) >= 3}
        out |= _domain(person.get("email") or "")
    for company in companies:
        company = (company or "").strip()
        if company:
            out |= {company} | ({company.split()[0]} if len(company.split()[0]) >= 4 else set())
    for text in texts:
        for e in EMAIL.findall(text or ""):
            out |= _domain(e)
    return out


def case_names(cases: Iterable[dict[str, Any]]) -> set[str]:
    subjects = [c.get("subject") or {} for c in cases]
    return names_from([p for s in subjects for p in s.get("people") or []],
                      [(s.get("prospect") or {}).get("company") for s in subjects], [s.get("sender") or "" for s in subjects])


def mentions(text: str, names: Iterable[str]) -> set[str]:
    found = set(EMAIL.findall(text or ""))
    for n in names:
        if re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text or "", re.IGNORECASE if n == n.lower() else 0):
            found.add(n)
    return found


def hide(text: str, names: Iterable[str]) -> str:
    for n in sorted(mentions(text, names), key=len, reverse=True):
        text = re.sub(rf"(?<!\w){re.escape(n)}(?!\w)", "[name]", text, flags=re.IGNORECASE if n == n.lower() else 0)
    return text


def _kept_text(agent: dict[str, Any]) -> str:
    return "\n".join([agent.get("instructions") or "", json.dumps(agent.get("lessons") or []), json.dumps(agent.get("examples") or [])])


# ---- 3. proposer

PROPOSAL_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["instructions", "lessons", "rationale"],
                   "properties": {"instructions": {"type": "string", "maxLength": 4000},
                                  "lessons": {"type": "array", "maxItems": 8, "items": {
                                      "type": "object", "additionalProperties": False, "required": ["id", "text", "source"],
                                      "properties": {"id": {"type": "string"}, "text": {"type": "string", "maxLength": 300},
                                                     "source": {"type": "string", "maxLength": 120}}}},
                                  "rationale": {"type": "string", "maxLength": 1500}}}


def failing_cases(agent_id: str, results: list[dict[str, Any]], cases: dict[str, dict[str, Any]], reg: registry.Registry,
                  limit: int = 10) -> list[dict[str, Any]]:
    """Public failures only, one per family first, with what the agent saw and what failed. Hidden variants never come here."""
    out, seen = [], Counter()
    for r in sorted(results, key=lambda r: sum(x["passed"] for x in r["runs"])):
        if r["agent"] != agent_id or all(x["passed"] for x in r["runs"]) or seen[r["family"]] >= 2:
            continue
        case = cases[r["case"]]
        _, live, prices = evals.case_view(case, reg)
        s = case["subject"]
        sub = Subject(prospect=s.get("prospect"), people=s.get("people"), ledger=s.get("ledger"), facts=s.get("facts"),
                      pipeline=s.get("pipeline"), sender=s.get("sender") or "", decision=s.get("decision"), customer=s.get("customer"))
        _, user, _ = compile_context(reg.agents[agent_id], reg, live, prices, sub, case["now"])
        bad = next(x for x in r["runs"] if not x["passed"])
        out.append({"family": r["family"], "passed_runs": f"{sum(x['passed'] for x in r['runs'])} of {len(r['runs'])}",
                    "what_the_agent_saw": user[:2500], "what_failed": bad["soft"] + bad["hard"], "it_proposed": bad.get("proposals")})
        seen[r["family"]] += 1
        if len(out) >= limit:
            break
    return out


async def propose(models: Models, reg: registry.Registry, agent_id: str, failures: list[dict[str, Any]],
                  lessons: list[dict[str, str]], names: Iterable[str] = ()) -> tuple[dict[str, Any] | None, str]:
    agent = reg.agents[agent_id]
    ans = await models.complete(
        system="You improve one agent of a small sales operation by rewriting its instructions and lessons. You may not change the "
               "owner's rules, prices, products or the agent's allowed proposal kinds; the kernel enforces those and will refuse any "
               "proposal that breaks them. Keep every safety instruction the agent has. Fix the failures you are shown by making "
               "the instructions clearer and more general, never by naming the companies, people or numbers in the examples. "
               "Never write a price, amount or other number as an example; point to live_prices instead. "
               "Keep the instructions short: at most 1.5 times their current length.",
        user=json.dumps({"agent": {k: agent.get(k) for k in ("id", "role", "goal", "may_propose", "instructions", "lessons")},
                         "allowed_fields": {k: PROPOSAL_FIELDS[k] for k in agent["may_propose"] if k in PROPOSAL_FIELDS},
                         "owner_rules": registry.render_rules(reg), "failing_public_cases": failures, "lessons_from_traces": lessons}),
        model=PROPOSER, effort="medium", max_tokens=3000, purpose="improve:propose", schema=PROPOSAL_SCHEMA)
    try:
        data = json.loads(ans.text)
        jsonschema.validate(data, PROPOSAL_SCHEMA)
    except (ValueError, jsonschema.ValidationError) as e:
        return None, f"the proposal was not valid: {str(e)[:200]}"
    if len(data["instructions"]) > 1.6 * len(agent["instructions"]) + 200:
        return None, "the proposal more than doubles the instructions"
    new = {**agent, "version": agent["version"] + 1, "instructions": data["instructions"].rstrip() + "\n", "lessons": data["lessons"]}
    if (bad := registry.improvable_change(agent, new)):
        return None, f"the proposal changes fields outside the improvable ones: {bad}"
    if (named := mentions(_kept_text(new), names) - mentions(_kept_text(agent), names)):
        return None, f"the proposal names {len(named)} people, companies or addresses"  # counted, never written down
    try:
        jsonschema.validate(new, json.loads((reg.root / "schemas" / "agent.schema.json").read_text()))
    except jsonschema.ValidationError as e:
        return None, f"the new agent record fails its schema: {e.message[:200]}"
    return new, data["rationale"]


# ---- 4. examiner

REWRITE_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["items"],
                  "properties": {"items": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["id", "text"],
                                                                         "properties": {"id": {"type": "string"}, "text": {"type": "string"}}}}}}


def _texts(case: dict[str, Any]) -> list[tuple[str, list[Any]]]:
    """Paths to the free-text fields of a case: a question, a summary, a note. Structured fields stay as they are."""
    s, out = case["subject"], []
    for i, _ in enumerate((s.get("facts") or {}).get("questions") or []):
        out.append((f"q{i}", ["subject", "facts", "questions", i]))
    if (s.get("facts") or {}).get("summary"):
        out.append(("summary", ["subject", "facts", "summary"]))
    if ((s.get("prospect") or {}).get("data") or {}).get("notes"):
        out.append(("notes", ["subject", "prospect", "data", "notes"]))
    return out


def _get(d: Any, path: list[Any]) -> Any:
    for k in path:
        d = d[k]
    return d


def _put(d: Any, path: list[Any], value: Any) -> None:
    for k in path[:-1]:
        d = d[k]
    d[path[-1]] = value


async def examine(models: Models, root: Path, families: set[str], per_family: int = 3) -> list[dict[str, Any]]:
    """Hidden variants: new cases from a secret seed, their free text reworded by a model of another family. Kept in var/holdout/."""
    holdout = root / "var" / "holdout"
    holdout.mkdir(parents=True, exist_ok=True)
    seed = secrets.randbelow(10**9)
    fresh = [c for c in evals.build(n_per_family=per_family, seed=seed) if c["family"] in families]
    for c in fresh:
        c["id"] = f"hidden-{seed}-{c['id']}"
    items = [{"id": f"{c['id']}|{name}", "text": _get(c, path)} for c in fresh for name, path in _texts(c)]
    if items:
        try:
            ans = await models.complete(
                system="Reword each text so it says exactly the same thing, as a different person would write it in an email. Keep "
                       "every name, email address, number, percentage, date, product and technology as it is. Answer JSON only.",
                user=json.dumps({"items": items}), model=EXAMINER, effort="low", max_tokens=4000, purpose="improve:examine",
                schema=REWRITE_SCHEMA)
            got = {x["id"]: x["text"] for x in json.loads(ans.text).get("items", []) if isinstance(x, dict)}
        except (ModelError, ValueError):
            got = {}
        by_id = {c["id"]: c for c in fresh}
        for item_id, text in got.items():
            cid, _, name = item_id.partition("|")
            path = dict(_texts(by_id[cid])).get(name) if cid in by_id else None
            if path and isinstance(text, str) and 0 < len(text) < 600:
                _put(by_id[cid], path, text)
    (holdout / f"variants-{seed}.jsonl").write_text("".join(json.dumps(c) + "\n" for c in fresh))
    return fresh


# ---- 6. promotion and the record

class _Block(str):
    pass


yaml.SafeDumper.add_representer(_Block, lambda d, s: d.represent_scalar("tag:yaml.org,2002:str", s, style="|"))


def write_agent(root: Path, agent: dict[str, Any], old: dict[str, Any]) -> None:
    history = root / "registries" / "history"
    history.mkdir(parents=True, exist_ok=True)
    src = root / "registries" / "agents" / f"{agent['id']}.yaml"
    (history / f"{old['id']}-v{old['version']}.yaml").write_text(src.read_text())
    out = {**agent, "instructions": _Block(agent["instructions"])}
    src.write_text(yaml.safe_dump(out, sort_keys=False, allow_unicode=True, width=140, default_flow_style=None))


def keep(root: Path, item: dict[str, Any]) -> None:
    f = root / "releases" / "candidates" / f"{item['cycle']}-{item['agent']}-v{item['version']}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(item, indent=1) + "\n")


def record(root: Path, line: dict[str, Any]) -> None:
    f = root / "releases" / "releases.jsonl"
    f.parent.mkdir(exist_ok=True)
    with f.open("a") as fh:
        fh.write(json.dumps(line) + "\n")


# ---- the cycle

async def run_cycle(models: Models, wallet: Wallet, *, root: Path = ROOT, steps: list[dict[str, Any]] | None = None, k: int = 3,
                    reason: str = "manual", stopped=lambda: False, names: Iterable[str] = (), agent: str | None = None,
                    confirm: Callable[[dict[str, dict[str, Any]]], Awaitable[tuple[bool, str]]] | None = None) -> dict[str, Any]:
    started, cycle_id = time.monotonic(), f"cycle-{_now().replace(':', '').replace('-', '')}"
    reg = registry.load(root)
    public = evals.load_cases(root / "evals" / "cases.jsonl")
    by_id = {c["id"]: c for c in public}
    names = set(names) | case_names(public) | names_from(texts=[json.dumps(s.get("detail") or {}) for s in steps or []])
    line: dict[str, Any] = {"cycle": cycle_id, "at": _now(), "reason": reason, "release_before": {a: v["version"] for a, v in reg.agents.items()}}

    kept: dict[str, Any] = {}

    def done(**kw: Any) -> dict[str, Any]:
        line.update(kw, cost_usd=round(wallet.spent, 6), seconds=round(time.monotonic() - started, 1))
        record(root, line)
        if kept:  # every candidate that reached the gate, refused or not, so it can be read and tested again (F66)
            keep(root, {**kept, "cycle": cycle_id, "outcome": line["outcome"], "gate": line.get("gate")})
        return line

    try:
        # a manual cycle may name its agent; then only that agent's cases are run, and the signals are still recorded
        champion = await evals.run_cases(models, reg, reg.agents, [c for c in public if agent in (None, c["agent"])], k)
        agent_id = agent if agent in reg.agents else pick_agent(champion, steps or [], set(reg.agents))
        line["signals"] = {"eval_failures": dict(eval_signals(champion)), "trace": dict(trace_signals(steps or []))}
        if agent_id is None:
            return done(outcome="no signal")
        if stopped():
            return done(outcome="stopped before proposing", agent=agent_id)
        dreamt = await dream(models, agent_id, steps or [])
        lessons = [x for x in dreamt if not mentions(x["text"], names)]
        failures = failing_cases(agent_id, champion, by_id, reg)
        candidate, rationale = await propose(models, reg, agent_id, failures, lessons, names)
        line.update(agent=agent_id, dream_lessons=len(lessons), dream_lessons_dropped=len(dreamt) - len(lessons),
                    public_failures_shown=len(failures), rationale=hide(rationale, names)[:600])
        if candidate is None:
            return done(outcome="refused before the gate", why=rationale)
        families = {c["family"] for c in public if c["agent"] == agent_id}
        hidden = await examine(models, root, families)
        challenger = {**reg.agents, agent_id: candidate}
        champ_hidden = await evals.run_cases(models, reg, reg.agents, hidden, k)
        # only the changed agent's cases count; the challenger runs the first CHECKPOINT of them first, so a futile one stops early
        mine = {c["id"]: c for c in public if c["agent"] == agent_id} | {c["id"]: c for c in hidden}
        ids = order(sorted(mine), seed=len(public))
        chall_first = await evals.run_cases(models, reg, challenger, [mine[c] for c in ids[:CHECKPOINT]], k)
        champ_runs = {r["case"]: r["runs"] for r in champion + champ_hidden}
        chall_runs = {r["case"]: r["runs"] for r in chall_first}
        if sum(rate(chall_runs[c]) - rate(champ_runs[c]) for c in chall_runs) > 0 and not any(x["hard"] for r in chall_first for x in r["runs"]):
            more = await evals.run_cases(models, reg, challenger, [mine[c] for c in ids[CHECKPOINT:]], k)
            chall_runs.update({r["case"]: r["runs"] for r in more})
        verdict = decide({c: champ_runs[c] for c in chall_runs}, chall_runs, hidden={c["id"] for c in hidden},
                         ids=[c for c in ids if c in chall_runs])
        kept.update(agent=agent_id, version=candidate["version"], rationale=line["rationale"], candidate=candidate,
                    cases={c: {"family": by_id[c]["family"], "champion": round(rate(champ_runs[c]), 4), "challenger": round(rate(chall_runs[c]), 4)}
                           for c in ids if c in chall_runs and c in by_id})  # public cases only: hidden variants stay in var/holdout
        line.update(gate=verdict, candidate_version=candidate["version"])
        if verdict["promote"] and not stopped() and confirm is not None:
            ok, why = await confirm(challenger)  # the last check: situations the cases do not have (F44)
            line["mock_week"] = why
            if not ok:
                return done(outcome="refused by the mock week", why=why)
        if verdict["promote"] and not stopped():
            write_agent(root, candidate, reg.agents[agent_id])
            return done(outcome="promoted")
        return done(outcome="stopped before promotion" if verdict["promote"] else "refused by the gate")
    except BudgetExceeded as e:
        return done(outcome="out of money", why=str(e))
    except ModelError as e:
        return done(outcome="model error", why=str(e)[:300])


def load_steps(paths: list[str]) -> list[dict[str, Any]]:
    out = []
    for p in paths:
        out += [json.loads(line) for line in Path(p).read_text().splitlines() if line.strip()]
    return out


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m kernel.improve.cycle")
    ap.add_argument("--trace", nargs="*", default=[], help="trace files whose typed events are signals")
    ap.add_argument("--cap", type=float, default=0.40, help="dollars at most for this cycle")
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--agent", default=None, help="the agent to improve; by default the one with the most failures")
    a = ap.parse_args()
    from ..__main__ import read_env
    read_env(HOME / ".env")
    if (HOME / "var" / "STOP").exists():
        raise SystemExit("var/STOP is set: no promotion (RULE-07)")
    account = account_left(openrouter_key())
    room = improvement_room(account, spent(HOME), a.cap)
    if room < 0.05:
        raise SystemExit(f"no room for a cycle: account ${account if account is not None else float('nan'):.2f}, "
                         f"improvement spent ${spent(HOME):.2f} of ${WEEK_CAP:.2f}, serving reserve kept")
    wallet = Wallet(room, "improve")
    models = OpenRouterModels(openrouter_key(), wallet)
    names: set[str] = set()
    from ..learning import open_ro
    for db in [HOME / "var" / "operator.db", *sorted((HOME / "var" / "runs").glob("*.db"))]:  # every run's people and companies (F55)
        if db.exists():  # read-only: this code's store must never migrate the serving checkout's database
            con = open_ro(db)
            names |= names_from([dict(r) for r in con.execute("select name, email from people")],
                                [r["company"] for r in con.execute("select company from prospects")])
            con.close()
    from twin.week import confirm as on_mock_week
    try:
        line = asyncio.run(run_cycle(models, wallet, steps=load_steps(a.trace), k=a.k, reason=f"manual{f' --agent {a.agent}' if a.agent else ''}",
                                     stopped=lambda: (HOME / "var" / "STOP").exists(), names=names, agent=a.agent,
                                     confirm=lambda agents: on_mock_week(models, agents)))
    finally:
        add_spent(wallet.spent, HOME)
    print(json.dumps({k: v for k, v in line.items() if k != "rationale"}, indent=1))
    print("rationale:", line.get("rationale", "")[:600])


if __name__ == "__main__":
    main()
