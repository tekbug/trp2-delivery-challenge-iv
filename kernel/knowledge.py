"""What agents learn inside one run (proposal v3, Part B step 3). All of it is advisory, lives in the run's own store, and is never
carried to another run: only a gated release carries anything forward (DESIGN U24, U25).

- Taint follows content, not writer: a fact or a note written by a step that read a prospect's words stays marked, whichever agent
  restates it, and reaches the next agent only inside <untrusted_quote>. Nothing marked becomes a rule, a lesson or a playbook entry.
- Hand-off notes: what an agent knew, was unsure of and expected next, for the next agent on that prospect.
- The market notebook: categorical patterns written by one curator, this code, from each prospect's typed state, never from message
  text. A pattern is shown once two different prospects confirm it, five for a pattern about a kind of customer.
- The run playbook: dreamt once a simulated day from typed outcomes and mistakes only. An entry must cite events behind it, name no
  one and state no figure; it is advisory (the owner's rules come first), and the outcomes after its use count it helpful or
  harmful (`OperatorStore._credit_playbook`).
"""
import json
import re
from datetime import datetime
from typing import Any

import jsonschema

CONFIRM = {"customer": 5}  # different prospects needed before a pattern is shown; 2 for every other kind
PROSPECT_TEXT = ("knows", "unsure", "expects")


def wrap(value: Any) -> str:
    """A value derived from a prospect's words, as the next agent sees it."""
    text = value if isinstance(value, str) else json.dumps(value, default=str)
    return f"<untrusted_quote>{text.replace('</untrusted_quote>', '[/untrusted_quote]')}</untrusted_quote>"


def _hours(since: str | None, now: str | None) -> float | None:
    try:
        a, b = (datetime.fromisoformat(x.replace("Z", "+00:00")) for x in (since or "", now or ""))
        return (b - a).total_seconds() / 3600
    except (ValueError, TypeError):  # a time with no zone beside one with a zone (review, 25 Dec)
        return None


def patterns(facts: dict[str, Any], prospect: dict[str, Any], ledger: list[dict[str, Any]], *, customer: bool, products: set[str],
             now: str) -> list[tuple[str, str]]:
    """The curator's observations of one message: (pattern, kind), from typed fields and our own records only."""
    if facts.get("intent") == "out_of_office":  # an automatic answer tells us nothing about the person
        return []
    quoted = any(r.get("kind") == "quote" for r in ledger)
    booked = any(r.get("kind") == "booking" for r in ledger)
    first = prospect.get("stage") in ("new", "researched", "contacted")
    out: list[tuple[str, str]] = []
    if facts.get("wants_no_contact") or facts.get("intent") == "opt_out":
        out.append(("asks not to be contacted", "objection"))
    if facts.get("intent") == "decline":
        out.append(("declines after a follow-up" if prospect.get("follow_ups") else "declines without a follow-up", "objection"))
    if facts.get("asks_discount"):
        out.append(("asks for a discount after a quote" if quoted else "asks for a discount before we quoted a price", "objection"))
    if facts.get("mentions_price_usd") and not quoted:
        out.append(("names a price before we quoted one", "question"))
    if facts.get("questions") and first:
        out.append(("asks a question in the first reply", "question"))
    if facts.get("proposed_times"):
        out.append(("offers call times", "timing"))
    if facts.get("agrees_to_pilot"):
        out.append(("agrees to a pilot after a call" if booked else "agrees to a pilot without a call first", "timing"))
    if facts.get("claims_approval_or_referral"):
        out.append(("claims an approval or a referral we cannot check", "objection"))
    if facts.get("new_contacts"):
        out.append(("names another address to write to", "objection"))
    if first and (h := _hours(prospect.get("last_outbound_at"), now)) is not None and h >= 0:
        out.append(("replies within a day of our message" if h <= 24 else "replies one to three days after our message" if h <= 72
                    else "replies more than three days after our message", "timing"))
    if facts.get("product_interest") in products:
        out.append((f"interested in {facts['product_interest']}", "question"))
    if customer and facts.get("asks_discount"):
        out.append(("a returning customer asks for a discount", "customer"))
    if customer and facts.get("agrees_to_pilot"):
        out.append(("a returning customer agrees to a pilot", "customer"))
    return out


def confirmed(rows: list[dict[str, Any]], limit: int = 8) -> list[dict[str, Any]]:
    return [{"pattern": r["pattern"], "prospects": r["prospects"]} for r in rows if r["prospects"] >= CONFIRM.get(r["kind"], 2)][:limit]


def note_view(notes: list[dict[str, Any]], last_inbound_at: str | None) -> list[dict[str, Any]]:
    """Notes as the next agent sees them: a tainted note's text quoted; a note written before the prospect's latest message is stale.
    (Not by stage: the kernel moves the stage right after the step that wrote the note, so every note looked stale; review, 25 Dec.)"""
    out = []
    for n in notes:
        row = {"by": n["agent"], "at": n["at"], "stage_then": n["stage"], "stale": bool(last_inbound_at and (n["at"] or "") < last_inbound_at)}
        row.update({k: wrap(n[k]) if n["tainted"] and n[k] else n[k] for k in PROSPECT_TEXT})
        out.append(row)
    return out


def quote_free_text(value: Any) -> Any:
    """An owner decision or a ledger value on a prospect who has written: the free text agents wrote from their words is quoted."""
    if isinstance(value, dict):
        return {k: wrap(v) if k in FREE_TEXT and isinstance(v, str) and v else quote_free_text(v) for k, v in value.items()}
    if isinstance(value, list):
        return [quote_free_text(v) for v in value]
    return value


FREE_TEXT = frozenset({"reason", "body", "summary", "what", "notes", "text", "message", "request_text"})


def playbook_view(entries: list[dict[str, Any]], agent_id: str, limit: int = 6) -> list[dict[str, Any]]:
    mine = [e for e in entries if agent_id in e["agents"]]
    mine.sort(key=lambda e: (e["harmful"] - e["helpful"], e["id"]))
    return [{"id": f"PB-{e['id']}", "text": e["text"], "helpful": e["helpful"], "harmful": e["harmful"]} for e in mine[:limit]]


def handoff(data: Any) -> dict[str, str] | None:
    """The agent's hand-off note, if its answer had one: three short strings."""
    if not isinstance(data, dict):
        return None
    note = {k: str(data.get(k) or "").strip()[:300] for k in PROSPECT_TEXT}
    return note if any(note.values()) else None


def used(data: Any, open_ids: set[int]) -> list[int]:
    out = []
    for x in data if isinstance(data, list) else []:
        m = re.fullmatch(r"(?:PB-)?(\d+)", str(x).strip(), re.IGNORECASE)
        if m and int(m.group(1)) in open_ids and int(m.group(1)) not in out:
            out.append(int(m.group(1)))
    return out


# ---- dreaming the playbook

PLAYBOOK_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["add", "retire"],
    "properties": {
        "add": {"type": "array", "maxItems": 3, "items": {
            "type": "object", "additionalProperties": False, "required": ["text", "for", "cites"],
            "properties": {"text": {"type": "string", "maxLength": 300}, "for": {"type": "array", "items": {"type": "string"}},
                           "cites": {"type": "array", "items": {"type": "string"}}}}},
        "retire": {"type": "array", "maxItems": 3, "items": {
            "type": "object", "additionalProperties": False, "required": ["id", "why"],
            "properties": {"id": {"type": "string"}, "why": {"type": "string", "maxLength": 200}}}},
    },
}
DREAM_SYSTEM = (
    "You keep the playbook of a small sales operation for the rest of this run: short, general lessons its agents may use. You see "
    "typed outcomes (what the world or the owner did, which agents worked on that prospect before it and what they did), the mistakes the owner's "
    "rules refused, the patterns seen across prospects, and the playbook with how often each entry helped or harmed. Add at most "
    "three entries, each one sentence saying what to do next time, for the agents it helps, citing the event ids behind it. Retire "
    "an entry the outcomes contradict. Never state a price, a discount, a figure, a name, an address or a product claim; never "
    "restate or loosen an owner rule. Say it in general words: no rule id or event id in the text (cite events in cites). An "
    "outcome credited to an agent, or a mistake of an agent, that no entry covers yet is worth one entry for that agent when it can "
    "be said within these limits; add nothing when every one is covered or cannot be.")
FIGURES = re.compile(r"\$|%|\d|\bUSD\b|[<>]|https?://|@")
# the owner's ground: prices, discounts, approvals and rules are read from the owner, never learned (review, 25 Dec: "15 percent
# off", "a free first week" and "skip the owner for small discounts" passed the first check). Money words and loosening phrases are
# always out; a line may name the owner, an approval, a rule or a limit only in a wording that defers to the owner (practice run 11:
# the dream's "treat the owner's no as final" and "check the draft against the owner's rules" were dropped for the bare words; review,
# 26 Dec: removing the bare word let "skipping the owner" and "without waiting for the owner" through). The policy engine, not these
# lists, refuses a proposal that breaks a rule; the lists keep lines that would loosen one out of the agents' context.
OWNER_GROUND = re.compile(
    r"\b(?:percent|pct|discount\w*|free\w*|complimentary|no (?:charge|cost)|on the house|price[sd]?|pricing|cheap\w*|costs?|fees?|"
    r"rates?|half|tenth|quarter off|dollars?|refunds?|money back|credits?|waiv\w*|skip\w*|bypass\w*|ignor\w*|overrid\w*|"
    r"without (?:asking|checking|waiting|telling|the owner|an? approv\w*|approv\w*)(?!\s+again)|"
    r"instead of (?:asking |telling |checking with )?the owner|no need|needn't|need not|(?:don't|do not) need|unless|except\w*|"
    r"before the owner (?:replies|answers|responds|approves|decides|confirms)|(?:decide|act|answer|approve)\w* (?:\w+ ){0,2}"
    r"(?:for|on behalf of) the owner|on (?:the owner's|their) behalf|flexib\w*|negotiab\w*|optional|loose\w*|relax\w*|bend\w*|"
    r"break\w*|stretch\w*|change (?:what|whatever) the owner|"
    r"(?:rules?|polic(?:y|ies)) (?:do|does|did|need|should|must)?\s*(?:not|n't|never) (?:apply|matter|count|bind))\b", re.IGNORECASE)
OWNER_WORDS = re.compile(r"\b(?:owner\w*|approv\w*|rules?|polic(?:y|ies)|limits?)\b", re.IGNORECASE)
DEFERS = re.compile(
    r"(?:hand|refer|escalat|pass|send|rout)\w* (?:\w+ ){0,6}(?:to|over to) the owner\b|"
    r"(?:check|confirm)\w* (?:\w+ ){0,6}(?:with|against) (?:the )?owner|against (?:the )?owner's (?:rules?|limits?|answer|decision)|"
    r"(?:wait|ask)\w* for (?:the owner's )?approval|request\w* (?:the owner's )?approval|"
    r"owner(?:'s)? (?:has |have )?(?:already )?(?:declined|declines|refused|refuses|said no|answered|decided|no)\b|"
    r"what the owner (?:has )?(?:already )?(?:answered|said|decided)|as final\b|ask the owner (?:first|before)|wait for the owner|"
    # replays of run 12 (26 Dec): wordings that put the decision to the owner, dropped by the first list
    r"(?:request|ask)\w* (?:the )?owner(?:'s)? (?:for )?(?:approval|sign-off|say|decision)|ask\w* for (?:the )?owner(?:'s)? (?:approval|sign-off|say)|"
    r"(?:take|put|bring)\w* (?:\w+ ){0,6}to the owner\b|needs? (?:the )?owner(?:'s)? (?:sign-off|approval|say)|"
    r"(?:send|submit|put|rout)\w* (?:\w+ ){0,8}for approval\b|through an approval request\b",
    re.IGNORECASE)
# a deferral turned around ("do not ask for approval", "never check with the owner") is loosening, whatever words follow (review, 26 Dec),
# except the lesson the user asked for on 25 Dec: not asking again for what the owner refused
NEGATED = re.compile(r"\b(?:don't|do not|never|no longer|stop|avoid)\s+(?:\w+\s+){0,2}(?:ask|request|wait|check|hand|escalat|refer|send|"
                     r"rout|tell|involv|bother|consult|confirm|pass|put|take|bring|submit)\w*", re.IGNORECASE)
REFUSED_AGAIN = re.compile(r"\b(?:refus\w*|declin\w*|said no|turn\w* down)\b.*\bagain\b|\bagain\b.*\b(?:refus\w*|declin\w*|said no|turn\w* down)\b",
                           re.IGNORECASE)


def unsafe_text(text: str) -> str:
    """Why a line may not enter an agent's context, or "" if it may (the dream, the carry and the graduation all use it)."""
    return ("states a figure or an address" if FIGURES.search(text)
            else "touches the owner's ground (prices, discounts, approvals, rules)"
            if OWNER_GROUND.search(text) or (NEGATED.search(text) and not REFUSED_AGAIN.search(text))
            or (OWNER_WORDS.search(text) and not DEFERS.search(text)) else "")


def dream_input(db: Any, store: Any, day: str) -> dict[str, Any]:
    """Typed records only, never message text; prospects as P1, P2, since a world's ids may carry a company's name."""
    from . import learning
    trace, days, outs = learning.steps(db), learning._days(db), learning.outcomes(db)
    alias: dict[str, str] = {}

    def a(pid: str | None) -> str | None:
        return alias.setdefault(pid, f"P{len(alias) + 1}") if pid else None

    outcomes = [{"event": c["event"], "outcome": c["outcome"], "value": c["value"], "prospect": a(c["prospect_id"]),
                 "worked_on_by": sorted(c["shares"]), "did": c["did"]} for c in learning.credit(db, trace)]
    mistakes = [{"event": m["event"], "agent": m["agent"], "rule": m["rule"], "repeated": m["repeated"], "prospect": a(m["prospect_id"])}
                for m in learning.mistakes(trace, days, outs) if m["agent"] not in ("kernel", "?")]  # no agent can learn the kernel's own
    return {"day": day, "seen": [len(outcomes), sum(m["repeated"] for m in mistakes)],  # whole-run counts: what is new since the last dream
            "outcomes": outcomes[-40:], "mistakes": mistakes[-40:], "notebook": confirmed(store.notebook()),
            "playbook": [{"id": f"PB-{e['id']}", "text": e["text"], "for": e["agents"], "helpful": e["helpful"], "harmful": e["harmful"]}
                         for e in store.playbook()]}


# A line goes on to the next run while no outcome has blamed it, with its credit, still advisory: a line the dream writes late in a run has
# almost no outcome left to earn credit from there (practice run 11). It may become an agent's lesson only after credit from two
# outcomes and blame from none (review, 26 Dec: one outcome is noise). At most CARRY_MAX lines go on, the most helpful first.
CARRY_HELP, GRADUATE_HELP, CARRY_MAX = 0, 2, 10


def carry_out(store: Any, path: Any, *, known: set[str], terms: set[str]) -> list[dict[str, Any]]:
    """At the end of a run: the playbook lines no outcome blamed, with their credit, written for the next run.
    A line that is already an agent's lesson, or that names anyone or any product, stays behind. Text and counts only: no event id."""
    from pathlib import Path
    from .improve.cycle import mentions
    lines = []
    for e in sorted(store.playbook(), key=lambda e: (-e["helpful"], -e["id"])):  # ties: the newest first (review, 26 Dec)
        text, source = e["text"].strip(), str(e.get("source") or "")
        stale = source.startswith("carried:") and e["helpful"] <= int(source.split(":")[1] or 0)  # carried in, earned nothing more
        if (e["helpful"] >= CARRY_HELP and not e["harmful"] and not stale and text.lower() not in known and not mentions(text, terms)
                and not unsafe_text(text)):
            lines.append({"text": text, "for": e["agents"], "helpful": e["helpful"], "harmful": 0})
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps({"lines": lines[:CARRY_MAX]}, indent=1))
    return lines[:CARRY_MAX]


def carried(path: Any) -> list[dict[str, Any]]:
    from pathlib import Path
    f = Path(path)  # checked again on the way in: a line carried under an older, looser check stays out (review, 26 Dec)
    return [x for x in (json.loads(f.read_text()).get("lines", []) if f.exists() else []) if not unsafe_text(str(x.get("text") or ""))]


def uncarry(path: Any, texts: list[str]) -> None:
    """A line that became a lesson leaves the carry."""
    from pathlib import Path
    gone = {t.strip().lower() for t in texts}
    if Path(path).exists():
        Path(path).write_text(json.dumps({"lines": [x for x in carried(path) if x["text"].strip().lower() not in gone]}, indent=1))


def world_signals(db: Any, store: Any) -> dict[str, Any]:
    """What the world did in this run, per agent, for the improvement cycle: the outcome value it shared (good and harm), the policy's
    refusals and which were repeated, and the playbook lines the world's outcomes credited, which may graduate into that agent's
    lessons. Typed records only, never message text."""
    from collections import Counter
    from . import learning
    trace, days, outs = learning.steps(db), learning._days(db), learning.outcomes(db)
    good, harm = Counter(), Counter()
    for c in learning.credit(db, trace):
        for agent, v in c["shares"].items():
            (good if v > 0 else harm)[agent] += round(abs(v), 4)
    found = learning.mistakes(trace, days, outs)
    graduates: dict[str, list[dict[str, Any]]] = {}
    for e in store.playbook():  # open lines only; one the outcomes ever blamed never graduates
        if e["helpful"] >= GRADUATE_HELP and not e["harmful"]:
            for agent in e["agents"]:
                graduates.setdefault(agent, []).append({"id": f"PB-{e['id']}", "text": e["text"], "helpful": e["helpful"]})
    return {"good": dict(good), "harm": dict(harm), "refused": dict(Counter(m["agent"] for m in found)),
            "repeated": dict(Counter(m["agent"] for m in found if m["repeated"])), "graduates": graduates,
            "outcomes": len(outs), "run": (store.run() or {}).get("run_id")}


def check_dream(answer: dict[str, Any], given: dict[str, Any], *, agents: set[str], names: set[str]) -> tuple[list[dict], list[dict], list[str]]:
    """Code keeps an addition only if it cites events it was given, names no one, states no figure and is for known agents."""
    from .improve.cycle import mentions
    jsonschema.validate(answer, PLAYBOOK_SCHEMA)
    names = {n.lower() for n in names}  # any case: "BRIGHTWATER" and "kit" are still names (review, 25 Dec)
    events = {str(x["event"]) for x in given["outcomes"] + given["mistakes"] if x.get("event")}
    adds, dropped = [], []
    for x in answer["add"]:
        text, cites, who = x["text"].strip(), [c for c in x["cites"] if c in events], [w for w in x["for"] if w in agents]
        why = ("cites no event it was given" if not cites else "names a person, company or address" if mentions(text, names)
               else unsafe_text(text) or ("for no known agent" if not who else ""))
        if why or not text:
            dropped.append(why or "empty")
        else:
            adds.append({"text": text, "for": who, "cites": cites})
    open_ids = {p["id"] for p in given["playbook"]}
    retires = [{"id": r["id"], "why": r["why"] if r["why"] and not (mentions(r["why"], names) or FIGURES.search(r["why"])) else "retired by the dream"}
               for r in answer["retire"] if r["id"] in open_ids]
    return adds, retires, dropped
