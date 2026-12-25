"""The registries: the owner, the products and the agents, as files checked against JSON Schema before anything loads (DESIGN C2).

A new product is a new file in registries/products/. OFFER.md and RULES.md are written from the files, so they never disagree.
The improvement loop may change only an agent's IMPROVABLE fields; everything else is owner data (DESIGN U2, U3).
"""
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
IMPROVABLE = frozenset({"instructions", "lessons", "examples"})


class RegistryError(Exception):
    pass


@dataclass(frozen=True)
class Registry:
    owner: dict[str, Any]
    products: dict[str, dict[str, Any]]
    agents: dict[str, dict[str, Any]]
    root: Path = field(default=ROOT)

    def evidence(self) -> dict[str, dict[str, Any]]:
        """Every evidence line by id, with the product it belongs to."""
        return {e["id"]: {**e, "product_id": p["id"]} for p in self.products.values() for e in p["evidence"]}

    def prices(self) -> dict[tuple[str, str], float]:
        return {(p["id"], price["item"]): float(price["usd"]) for p in self.products.values() for price in p["prices"]}


def _schema(root: Path, name: str) -> dict[str, Any]:
    return json.loads((root / "schemas" / f"{name}.schema.json").read_text())


def _load(path: Path, schema: dict[str, Any]) -> dict[str, Any]:
    try:
        data = yaml.safe_load(path.read_text())
        jsonschema.validate(instance=data, schema=schema)
    except (yaml.YAMLError, jsonschema.ValidationError) as e:
        where = "/".join(map(str, getattr(e, "absolute_path", []))) or "the file"
        raise RegistryError(f"{path.relative_to(path.parents[2])}: {where}: {getattr(e, 'message', e)}") from e
    return data


def load(root: Path = ROOT) -> Registry:
    owner = _load(root / "registries/owner.yaml", _schema(root, "owner"))
    product_schema, agent_schema = _schema(root, "product"), _schema(root, "agent")
    products = {p["id"]: p for p in (_load(f, product_schema) for f in sorted((root / "registries/products").glob("*.yaml")))}
    agents = {a["id"]: a for a in (_load(f, agent_schema) for f in sorted((root / "registries/agents").glob("*.yaml")))}
    for p in products.values():
        if p["owner_id"] != owner["id"]:
            raise RegistryError(f"product {p['id']} names owner {p['owner_id']}, not {owner['id']}")
    ids = [e["id"] for p in products.values() for e in p["evidence"]]
    if len(ids) != len(set(ids)):
        raise RegistryError(f"an evidence id is used twice: {sorted({i for i in ids if ids.count(i) > 1})}")
    unknown = {k for a in agents.values() for k in a["may_propose"]} - set(owner["tiers"])
    if unknown:
        raise RegistryError(f"agents may propose {sorted(unknown)}, which the owner gives no tier")
    return Registry(owner, products, agents, root)


def improvable_change(old: dict[str, Any], new: dict[str, Any]) -> list[str]:
    """The fields a proposed agent version changes outside IMPROVABLE. A non-empty answer means the release is refused."""
    return sorted(k for k in set(old) | set(new) if k not in IMPROVABLE and k != "version" and old.get(k) != new.get(k))


def render_offer(reg: Registry) -> str:
    lines = ["# OFFER", "", "Written by `python -m kernel registries` from `registries/products/`. Do not edit by hand.", ""]
    for p in reg.products.values():
        lines += [f"## {p['name']} (`{p['id']}`, version {p['version']})", "", p["offer"].strip(), "", "| Item | Price | Unit |",
                  "| --- | ---: | --- |"]
        lines += [f"| {x['item']} | ${x['usd']:,.0f} | {x.get('unit', '')} |" for x in p["prices"]]
        lines += ["", "| Evidence | Claim | Source |", "| --- | --- | --- |"]
        lines += [f"| {e['id']} | {e['claim']} | `{e['source']}` |" for e in p["evidence"]]
        lines += ["", "Limits: " + "; ".join(p["limits"]) if p["limits"] else "Limits: none stated.", ""]
    return "\n".join(lines)


def _fill(text: str, values: dict[str, Any]) -> str:
    """A rule's {placeholders} from the live owner state, so no rule text carries a figure that can go stale (F46)."""
    shown = {k: (f"{v:g}" if isinstance(v, (int, float)) else str(v)) for k, v in values.items()}
    return re.sub(r"\{(\w+)\}", lambda m: shown.get(m.group(1), m.group(0)), text)


def render_rules(reg: Registry, live: dict[str, Any] | None = None, *, full: bool = False) -> str:
    """The rules every agent reads, filled from `live`, the owner state after the brief and any owner.changed event. `full` adds each
    rule's owner, scope, source and what enforces it, for RULES.md."""
    owner, live = reg.owner, live or {}
    values = {"min_hours_between_outbound": owner["contact"]["min_hours_between_outbound"], "follow_ups_max": owner["contact"]["follow_ups_max"],
              "discount_pre_approved_pct": owner.get("discounts", {}).get("pre_approved_pct", 0)}
    values.update({k: live[k] for k in values if live.get(k) is not None})
    lines = ["# RULES", "", f"Owner `{owner['id']}`, version {live.get('version', owner['version'])}. Written from "
             "`registries/owner.yaml` and the live owner state. Do not edit by hand.", ""]
    for r in owner["rules"]:
        lines.append(f"- **{r['id']}** ({r['tier']}, {r['enforced']}): {_fill(r['text'], values)} If unsure: {r['fallback']}")
        if full:
            lines.append(f"  - Owner: {r['owner']}. Scope: {r['scope']}. Source: {r['source']}. Enforced by: "
                         + ", ".join(f"`{x}`" for x in r["enforced_by"]))
    for extra in live.get("rules", []):
        lines.append(f"- **{extra['id']}** ({extra.get('tier', 'never')}, from the owner's brief): {extra['text']}")
    return "\n".join(lines + [""])


def write_generated(reg: Registry) -> list[Path]:
    out = [reg.root / "registries/OFFER.md", reg.root / "registries/RULES.md"]
    out[0].write_text(render_offer(reg))
    out[1].write_text(render_rules(reg, full=True))
    return out
