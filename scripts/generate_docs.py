"""Regenerate docs that are derived from code and data.

Usage: python scripts/generate_docs.py [--check]

Writes the function index in each docs/divisions page, docs/formula-reference.md
and the formula list in data/tutor-prompt.txt. With --check, changes nothing and
exits 1 if any of them is stale.
"""

import inspect
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import rhystic_math as rm  # noqa: E402

FORMULAS = json.loads((ROOT / "data" / "formulas.json").read_text(encoding="utf-8"))


def between(text, name, body):
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    a, b = text.index(start) + len(start), text.index(end)
    return f"{text[:a]}\n{body}\n{text[b:]}"


def cell(s):
    return s.replace("|", "\\|")


def function_table(division):
    rows = ["## Functions", "", "| Function | Purpose |", "|---|---|"]
    for name in sorted(division.__all__):
        doc = inspect.getdoc(getattr(division, name)) or ""
        summary = " ".join(doc.split("\n\n")[0].split())
        rows.append(f"| `{name}` | {cell(summary)} |")
    return "\n".join(rows)


def outputs():
    out = {}
    for i, division in enumerate(rm.DIVISIONS, 1):
        slug = division.__name__.split(".")[-1].replace("_", "-")
        path = ROOT / "docs" / "divisions" / f"{i:02d}-{slug}.md"
        out[path] = between(path.read_text(encoding="utf-8"), "functions", function_table(division))

    ref = ["# Formula reference", "",
           "Generated from `data/formulas.json` by `scripts/generate_docs.py`. Formulas and descriptions are inherited from "
           "the upstream project and reorganised by division; see [ATTRIBUTION.md](../ATTRIBUTION.md)."]
    current = None
    for f in FORMULAS:
        if f["division"] != current:
            current = f["division"]
            ref += ["", f"## {f['id'].split('.')[0]}. {current}", "", "| # | Formula | Expression | Meaning |", "|---|---|---|---|"]
        ref.append(f"| {f['id']} | {cell(f['name'])} | {cell(f['formula'])} | {cell(f['meaning'])} |")
    out[ROOT / "docs" / "formula-reference.md"] = "\n".join(ref) + "\n"

    prompt = ROOT / "data" / "tutor-prompt.txt"
    sheet = "\n".join(f"{f['id']} [{f['division']}] {f['name']}: {f['formula']}  |  {f['meaning']}  |  Question: {f['question']}"
                      for f in FORMULAS)
    out[prompt] = between(prompt.read_text(encoding="utf-8"), "formulas", sheet)
    return out


def main(argv):
    stale = [p for p, text in outputs().items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    if "--check" in argv:
        for p in stale:
            print(f"stale: {p.relative_to(ROOT).as_posix()}")
        return 1 if stale else 0
    for path, text in outputs().items():
        path.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {len(stale)} file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
