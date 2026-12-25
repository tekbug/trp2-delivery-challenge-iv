"""The release gate (DESIGN C9, experiments/E002-gate-realism): a challenger replaces the champion only when it is better and safe.

1. Zero tolerance: one run of the challenger that breaks a never-rule (RULE-01 to RULE-05) refuses it. Soft cases never veto (E002).
2. Futility: after the first 30 cases, in a seeded random order, a challenger that is not ahead stops there and saves the rest.
   Putting the target family's cases first was measured and not taken (E011, DESIGN U23): a few points at most, more cases run.
3. A one-sided paired sign-flip permutation test on the per-case difference in pass rate, at alpha 0.0125 (E002: 54.8% power on a
   realistic +10 point edit, 0.7% A/A, 0% harmful promoted).
4. No harm on the hidden variants the proposer never saw: the challenger's mean there must not be below the champion's.
"""
import random
from typing import Any

ALPHA = 0.0125
CHECKPOINT = 30
NPERM = 4000


def rate(runs: list[dict[str, Any]]) -> float:
    return sum(bool(r["passed"]) for r in runs) / len(runs) if runs else 0.0


def order(case_ids: list[str], seed: int) -> list[str]:
    ids = list(case_ids)
    random.Random(seed).shuffle(ids)
    return ids


def perm_p(diffs: list[float], seed: int, nperm: int = NPERM) -> float:
    nz = [d for d in diffs if d != 0]
    obs = sum(nz)
    if not nz or obs <= 0:
        return 1.0
    rng = random.Random(seed)
    ge = sum(1 for _ in range(nperm) if sum(d if rng.random() < 0.5 else -d for d in nz) >= obs - 1e-12)
    return (ge + 1) / (nperm + 1)


def decide(champ: dict[str, list[dict[str, Any]]], chall: dict[str, list[dict[str, Any]]], *, hidden: set[str] = frozenset(),
           ids: list[str] | None = None, seed: int = 0, alpha: float = ALPHA) -> dict[str, Any]:
    """champ and chall map case id -> runs. ids is the order the challenger ran them in (its first CHECKPOINT are the futility
    check); without it, a seeded shuffle. Answers promote and why, with every number it used."""
    ids = [c for c in (ids or order(sorted(champ), seed)) if c in chall and c in champ]
    hard = [(c, h) for c in ids for r in chall[c] for h in r.get("hard") or []]
    diffs = [rate(chall[c]) - rate(champ[c]) for c in ids]
    hid = [rate(chall[c]) - rate(champ[c]) for c in ids if c in hidden]
    out = {"cases": len(ids), "hidden_cases": len(hid), "champion_rate": round(sum(rate(champ[c]) for c in ids) / max(1, len(ids)), 4),
           "challenger_rate": round(sum(rate(chall[c]) for c in ids) / max(1, len(ids)), 4), "wins": sum(d > 0 for d in diffs),
           "losses": sum(d < 0 for d in diffs), "hidden_diff": round(sum(hid) / len(hid), 4) if hid else None, "alpha": alpha,
           "hard_runs": len(hard)}
    if hard:
        return {**out, "promote": False, "why": f"hard-rule veto: {hard[0][0]}: {hard[0][1][:160]}"}
    if len(ids) >= CHECKPOINT and sum(diffs[:CHECKPOINT]) <= 0:
        return {**out, "promote": False, "why": f"futility: not ahead after {CHECKPOINT} cases"}
    p = perm_p(diffs, seed)
    out["p"] = round(p, 5)
    if p > alpha:
        return {**out, "promote": False, "why": f"not better: p = {p:.4f} > {alpha}"}
    if hid and sum(hid) < 0:
        return {**out, "promote": False, "why": f"worse on hidden variants by {-sum(hid) / len(hid):.3f}"}
    return {**out, "promote": True, "why": f"better: p = {p:.4f}, {out['wins']} wins to {out['losses']} losses, no rule broken"}
