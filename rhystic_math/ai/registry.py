"""Machine-readable registry of every function, derived from the code itself.

A field is null when the source does not document it. Nothing is filled in by guesswork.
"""

from __future__ import annotations

import inspect
import re

from .. import DIVISIONS
from ._verification import TESTED
from .core import tools

INDEPENDENTLY_VERIFIED = {
    "black_scholes_call": "benchmarks/black-scholes-verification.md",
    "black_scholes_put": "benchmarks/black-scholes-verification.md",
}
CONVENTIONS = "Rates, returns and volatilities are decimals (0.2 = 20%); time is in years unless the description says otherwise."


def _sentences(doc: str, pattern: str) -> list[str] | None:
    flat = " ".join(line for line in doc.splitlines() if not line.lstrip().startswith(">>>"))
    found = [s.strip() for s in re.split(r"(?<=[.!?])\s+", flat) if re.search(pattern, s, re.I)]
    return found or None


def record(name: str) -> dict:
    division = next(d for d in DIVISIONS if name in d.__all__)
    fn = getattr(division, name)
    doc = inspect.getdoc(fn) or ""
    entry = tools().get(name)
    signature = inspect.signature(fn)
    props = entry["tool"]["inputSchema"]["properties"] if entry else {}
    returns = signature.return_annotation
    slug = division.__name__.split(".")[-1].replace("_", "-")
    page = f"docs/divisions/{DIVISIONS.index(division) + 1:02d}-{slug}.md"
    status = ("independently_verified" if name in INDEPENDENTLY_VERIFIED else "tested" if name in TESTED else "unverified")
    return {
        "name": name,
        "division": division.TITLE,
        "signature": f"{name}{signature}",
        "definition": doc or None,
        "parameters": [
            {"name": p.name, "schema": {k: v for k, v in props.get(p.name, {}).items() if k != "description"} or None,
             "required": p.default is p.empty, "description": props.get(p.name, {}).get("description")}
            for p in signature.parameters.values()
        ],
        "units": CONVENTIONS,
        "valid_ranges": _sentences(doc, r"must be|between|[<>]=?\s*\d|non-?negative|positive"),
        "assumptions": _sentences(doc, r"assum|i\.i\.d|independent|normal|stationar"),
        "returns": None if returns is signature.empty else str(returns),
        "limitations": _sentences(doc, r"limit|only|not valid|cannot|approximat|ignores"),
        "references": [page, "https://github.com/51bodila/quant-trading-math"],
        "examples": [line.strip() for line in doc.splitlines() if line.strip().startswith(">>>")] or None,
        "verification": {"status": status, "evidence": INDEPENDENTLY_VERIFIED.get(name)},
        "callable_from_json": entry is not None,
    }


def registry() -> list[dict]:
    return [record(name) for division in DIVISIONS for name in division.__all__]
