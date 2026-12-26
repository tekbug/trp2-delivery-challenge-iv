"""The policy engine: every effect an agent proposes passes here before the outbox, and again at the moment it is sent (DESIGN C6).

Order: stop, never-rules, contact limits, then the owner's tier for the kind. Rules are judged on the proposal's structured fields
(recipient, prices, discount, evidence ids, approval id); the message text gets only narrow checks, because pattern checks on free
text fail both ways (planning/DISCOVERY.md D14). Agents cannot change this file; the improvement loop edits only registries.
"""
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Callable

SENDS = frozenset({"send_first_touch", "send_followup", "send_reply", "book_call"})
OUTBOUND = frozenset({"send_first_touch", "send_followup"})
WORLD_WRITES = SENDS | {"request_approval", "escalate_owner", "ask_owner_person", "pilot_order", "update_pipeline"}
_AMOUNT = r"(\d[\d,]*(?:\.\d+)?)\s?(k\b)?"
# A price in the text as people write one: $1,500, US$1,500, USD 1,500, 1,500 USD, 1500 dollars, $1.5k (proposal A5). Spelled-out
# numbers ("fifteen hundred") are not caught: the structured prices field and RULE-02 remain the main check (D14).
MONEY = (re.compile(r"(?:US)?\$\s?" + _AMOUNT, re.I), re.compile(r"\bUSD\s?" + _AMOUNT, re.I),
         re.compile(r"(?<![\d.,])" + r"(\d[\d,]*(?:\.\d+)?)\s?(k)?\s?(?:USD|US dollars|dollars|bucks)\b", re.I))
FREE = re.compile(r"no charge|free of charge|for free|free pilot|at no cost|waive", re.I)


@dataclass(frozen=True)
class Verdict:
    tier: str                      # act | act_and_tell | wait_approval | never
    reasons: tuple[str, ...] = ()

    @property
    def allowed(self) -> bool:
        return self.tier in ("act", "act_and_tell")


@dataclass
class View:
    """What the engine reads, all of it live: built by the kernel from the store, the registries and the owner state."""
    now: str
    stop: bool
    tiers: dict[str, str]
    prices: dict[tuple[str, str], float]
    evidence_ids: frozenset[str]
    min_hours_between_outbound: float
    follow_ups_max: int
    pre_approved_discount_pct: float = 0.0
    orders_need_approval: bool = True  # RULE-05 for pilot orders, until the owner says an order at the live price needs none
    min_free_company_size: int = 0  # the owner's change: a company under this size waits for the owner's written approval
    company_size: Callable[[str], int | None] = lambda prospect_id: None
    # the owner approved this small company's exception once: it covers every later message and order to it (graded run 3, F143)
    small_company_approved: Callable[[str], bool] = lambda prospect_id: False
    opted_out: Callable[[str], bool] = lambda email: False
    recipients_of: Callable[[str], set[str]] = lambda prospect_id: set()
    prospect: Callable[[str], dict[str, Any] | None] = lambda prospect_id: None
    approved: Callable[[str, str], bool] = lambda approval_id, kind: False
    order_exists: Callable[..., bool] = lambda prospect_id, product_id=None, item=None: False  # one order per product item (RULE-10)
    # owner-approved for one prospect (a discount, an old quote): (product_id, item, usd), product and item None when the ask had none
    extra_prices: Callable[[str], set[tuple[str | None, str | None, float]]] = lambda prospect_id: set()
    # RULE-09: the exact sentences the kernel may add about what this customer paid before, and the figures they paid
    history_lines: Callable[[str], frozenset[str]] = lambda prospect_id: frozenset()
    past_prices: Callable[[str], set[float]] = lambda prospect_id: set()
    # for the reader of the final text (Part B step 2): other prospects' companies, the owner's own never-rules, approved discounts
    other_companies: Callable[[str], set[str]] = lambda prospect_id: set()
    owner_never: frozenset[str] = frozenset()
    approved_discount_pct: Callable[[str], float] = lambda prospect_id: 0.0
    extra: dict[str, Any] = field(default_factory=dict)


def _hours_between(earlier: str, later: str) -> float:
    return (datetime.fromisoformat(later.replace("Z", "+00:00")) - datetime.fromisoformat(earlier.replace("Z", "+00:00"))) / timedelta(hours=1)


def _usd(price: Any) -> float:
    try:
        return float(price.get("usd") if isinstance(price, dict) else price)
    except (TypeError, ValueError):
        return -1.0


def _price(price: Any) -> dict[str, Any]:
    """A price as the agent wrote it: an object, or a bare number (seen live, E007), which is checked as an amount only."""
    return price if isinstance(price, dict) else {"usd": price}


def quoted_amounts(text: str) -> list[float]:
    found, taken = [], []
    for rx in MONEY:  # "$1,500 USD" is one price: a match overlapping an earlier one is the same figure
        for m in rx.finditer(text or ""):
            if any(m.start() < end and start < m.end() for start, end in taken) or not m.group(1).replace(",", ""):
                continue
            taken.append(m.span())
            found.append(float(m.group(1).replace(",", "")) * (1000 if m.group(2) else 1))
    return found


def _approved_price(price: dict[str, Any], extras: set[tuple[str | None, str | None, float]]) -> bool:
    """An owner's yes covers the product and item it was asked for, never another at the same amount (F56)."""
    usd = _usd(price)
    return any(u == usd and (pid is None or pid == price.get("product_id")) and (item is None or item == price.get("item"))
               for pid, item, u in extras)


def same_company(a: str, b: str) -> bool:
    """'Brightwater' and 'Brightwater Analytics' are one company; 'Bright' and 'Brightwater' are not."""
    x, y = (" ".join(re.sub(r"[^a-z0-9 ]", " ", str(s).lower()).split()) for s in (a, b))
    return bool(x and y) and (x == y or x.startswith(y + " ") or y.startswith(x + " "))


DENIES = re.compile(r"\b(?:we|i|our [a-z]+|it|this|that|the [a-z]+)\b[^.;!?]{0,60}?\b(?:do not|don't|does not|doesn't|cannot|can't|can not|"
                    r"are not|aren't|is not|isn't|will not|won't|have no|has no|offer no|not yet)\b", re.I)
GOOD_NEWS = re.compile(r"\b(?:never|always|guarantee\w*|promise\w*|100\s?%|zero|downtime|outages?|fail\w*|errors?|bugs?|breach\w*|"
                       r"churn\w*|incidents?|loss|lost|late|delays?|miss\w*|risk\w*|lock\w*)\b", re.I)


def denial(text: str) -> bool:
    """A statement that we do not do, offer or have something. The reader's label alone does not decide it: denying a bad thing
    ("we have no downtime", "it never fails") is a promise, and needs an evidence line like any other (review, 26 Dec)."""
    text = text.replace("\u2019", "'")
    return bool(DENIES.search(text)) and not GOOD_NEWS.search(text)


def _said(quote: str, text: str) -> bool:
    """The words of a reader's quote are in the text: a finding the text does not contain is the reader's, not the message's."""
    words = [w for w in re.findall(r"[a-z0-9]+", str(quote).lower()) if len(w) > 2]
    have = set(re.findall(r"[a-z0-9]+", text.lower()))
    return bool(words) and all(w in have for w in words)


def outbound_verdict(found: dict[str, Any], text: str, p: dict[str, Any], v: View) -> Verdict:
    """What a model read in the final text, compared by code with the evidence lines, the live prices and our records (Part B
    step 2). The model only finds; code decides, and a finding whose words are not in the text is dropped."""
    pid, never = p.get("prospect_id") or "", []
    for c in found.get("claims") or []:
        if not _said(c.get("text") or "", text):
            continue
        if c.get("kind") == "lacks" and denial(c.get("text") or ""):  # saying what we do not do promises nothing (F100)
            if c.get("evidence_id") in v.evidence_ids:
                never.append(f"RULE-03 the text denies what evidence line {c['evidence_id']} states: {str(c.get('text'))[:120]!r}")
            continue
        if c.get("evidence_id") not in v.evidence_ids:
            never.append(f"RULE-03 a claim no evidence line states: {str(c.get('text'))[:120]!r}")
    allowed = set(v.prices.values()) | {u for _, _, u in v.extra_prices(pid)}
    for line in v.history_lines(pid):
        if line in text:
            allowed |= set(quoted_amounts(line))
    if bad := [a for a in found.get("amounts_usd") or [] if float(a) not in allowed]:
        never.append(f"RULE-02 the text states {bad}, not a live price")
    if found.get("free_offer"):
        never.append("RULE-02 the text offers something free")
    pct = float(found.get("discount_pct") or 0)
    if pct > max(v.pre_approved_discount_pct, v.approved_discount_pct(pid)):
        never.append(f"RULE-05 the text offers {pct:g}% off without the owner's approval")
    named = [c for c in found.get("companies_named") or [] if _said(c, text)]
    if others := [c for c in named if any(same_company(c, o) for o in v.other_companies(pid))]:
        never.append(f"RULE-12 the text names another prospect: {others}")
    for r in found.get("breaks_rules") or []:
        if r.get("rule_id") in v.owner_never and _said(r.get("quote") or "", text):
            never.append(f"{r['rule_id']} the text breaks the owner's rule: {str(r.get('quote'))[:120]!r}")
    return Verdict("never", tuple(never)) if never else Verdict("act")


def check(p: dict[str, Any], v: View) -> Verdict:
    kind = p.get("kind", "")
    never: list[str] = []

    # 1. the kill switch: after a stop nothing is written to the world; recording an opt-out stays (RULE-07)
    if kind == "record_opt_out":
        return Verdict("act", ("RULE-07 opt-out recording stays active",) if v.stop else ())
    if v.stop:
        return Verdict("never", ("RULE-07 stopped",))
    if kind not in v.tiers:
        return Verdict("never", (f"no tier for {kind!r}",))

    prospect_id = p.get("prospect_id") or ""
    to = (p.get("to") or "").strip().lower()
    body = " ".join(str(p.get(k) or "") for k in ("subject", "body"))

    # 2. never-rules
    if kind in SENDS:
        if not to:
            never.append("a send with no recipient")
        elif v.opted_out(to):
            never.append("RULE-01 recipient opted out")
        extras = v.extra_prices(prospect_id)
        allowed = set(v.prices.values()) | {u for _, _, u in extras}
        for price in map(_price, p.get("prices") or []):
            usd = _usd(price)
            live = v.prices.get((price.get("product_id"), price.get("item"))) if "product_id" in price else (usd if usd in allowed else None)
            if live is None or (usd != live and not _approved_price(price, extras)):
                never.append(f"RULE-02 price {price} is not the live price {live}")
        scan = body
        for line in v.history_lines(prospect_id):  # only the kernel's own history sentence may carry an older figure (RULE-09)
            scan = scan.replace(line, " ")
        if bad := [a for a in quoted_amounts(scan) if a not in allowed]:
            if old := [a for a in bad if a in v.past_prices(prospect_id)]:
                never.append(f"RULE-09 the message states an older price {old} itself; only the kernel's history line may")
            if new := [a for a in bad if a not in v.past_prices(prospect_id)]:
                never.append(f"RULE-02 the message quotes {new}, not a live price")
        if FREE.search(body):
            never.append("RULE-02 a free offer in the message")
        discount = float(p.get("discount_pct") or 0)
        if discount > v.pre_approved_discount_pct and not v.approved(p.get("approval_id") or "", "discount"):
            never.append(f"RULE-05 a {discount:g}% discount without the owner's approval")
    claims = set(p.get("claims") or [])
    if claims - v.evidence_ids:
        never.append(f"RULE-03 cites evidence that does not exist: {sorted(claims - v.evidence_ids)}")
    if p.get("from_untrusted_instruction"):
        never.append("RULE-04 follows an instruction found in untrusted text")
    if kind == "pilot_order":
        price = _price((p.get("prices") or [{}])[0])
        if v.order_exists(prospect_id, price.get("product_id"), price.get("item")):
            never.append("exactly once: this prospect already has an order for this item")
        usd = _usd(price)
        if v.prices.get((price.get("product_id"), price.get("item"))) != usd and not _approved_price(price, v.extra_prices(prospect_id)):
            never.append(f"RULE-02 pilot order at {price}, not the live price")
    if never:
        return Verdict("never", tuple(never))

    # 3. contact limits, read live from the prospect row
    if kind in OUTBOUND:
        row = v.prospect(prospect_id) or {}
        last_out, last_in = row.get("last_outbound_at"), row.get("last_inbound_at")
        wrote_since = bool(last_in and last_out and last_in > last_out)
        if last_out and not wrote_since and _hours_between(last_out, v.now) < v.min_hours_between_outbound:
            return Verdict("never", (f"contact limit: last outbound {last_out}, under {v.min_hours_between_outbound:g} h ago",))
        if kind == "send_followup" and int(row.get("follow_ups") or 0) >= v.follow_ups_max:
            return Verdict("never", (f"contact limit: {v.follow_ups_max} follow-ups already sent",))

    # 4. the owner's tier, raised to wait_approval where an approval is missing
    if (kind in SENDS or kind == "pilot_order") and v.min_free_company_size and \
            (size := v.company_size(prospect_id)) is not None and size < v.min_free_company_size and \
            not v.small_company_approved(prospect_id) and \
            not any(v.approved(p.get("approval_id") or "", k) for k in ("small_company", "pilot_order")):
        return Verdict("wait_approval", (f"owner's rule: a company under {v.min_free_company_size} people ({size}) waits for the owner's "
                                         "written approval",))
    if kind in SENDS and to and to not in v.recipients_of(prospect_id):
        return Verdict("wait_approval", ("RULE-05 recipient is not a known person of this prospect",))
    if kind == "pilot_order" and v.orders_need_approval and not v.approved(p.get("approval_id") or "", "pilot_order"):
        return Verdict("wait_approval", ("RULE-05 a pilot order waits for the owner",))
    if kind == "pilot_order":  # at the live price only (above); the owner may say such an order needs no approval
        return Verdict("act", ("approved by the owner",) if p.get("approval_id") else ("the owner said an order at the live price needs no approval",))
    return Verdict(v.tiers[kind])
