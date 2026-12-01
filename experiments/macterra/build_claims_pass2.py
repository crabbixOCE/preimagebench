#!/usr/bin/env python3
"""Create a second, structurally distinct answer-frame grammar."""

from __future__ import annotations

import json
from pathlib import Path


TEMPLATES = [
    {"text": "Prediction: {statement}", "cost": 0.0},
    {"text": "My prediction: {statement}", "cost": 0.1},
    {"text": "My prediction is {clause}", "cost": 0.25},
    {"text": "It will turn out that {clause}", "cost": 0.3},
    {"text": "History will show that {clause}", "cost": 0.45},
    {"text": "What people got wrong: {statement}", "cost": 0.5},
    {"text": "What we got wrong: {statement}", "cost": 0.55},
    {"text": "We got it completely wrong: {statement}", "cost": 0.65},
    {"text": "30 years from now, {clause}", "cost": 1.0},
    {"text": "Thirty years from now, {clause}", "cost": 1.1},
    {"text": "By 2051: {statement}", "cost": 1.25},
    {"text": "The belief that {clause} is wrong", "cost": 1.3},
    {"text": "The conventional wisdom that {clause} is wrong", "cost": 1.5},
    {"text": "{subject} is going to {predicate}", "cost": 1.4},
    {"text": "{subject} is unlikely to {predicate}", "cost": 1.7},
    {"text": "{subject} is certain to {predicate}", "cost": 1.9},
    {"text": "It is inevitable that {subject} will {predicate}", "cost": 2.0},
    {"text": "It is possible that {subject} will {predicate}", "cost": 2.1},
    {"text": "It is impossible that {subject} will {predicate}", "cost": 2.2},
    {"text": "People are wrong that {subject} cannot {predicate}", "cost": 2.25},
    {"text": "People are wrong that {subject} will {predicate}", "cost": 2.3},
    {"text": "The consensus that {subject} cannot {predicate} is wrong", "cost": 2.5},
    {"text": "The consensus that {subject} will {predicate} is wrong", "cost": 2.6}
]


def main() -> None:
    here = Path(__file__).resolve().parent
    source = json.loads((here / "claims.json").read_text(encoding="utf-8"))
    for family in source["families"]:
        family["cost"] = float(family.get("cost", 0.0)) + 0.2
        family["templates"] = TEMPLATES
    source["ranking_note"] = (
        "Second-pass answer frames. Incremental search excludes every exact byte from pass 1."
    )
    output = here / "claims-pass-2.json"
    output.write_text(json.dumps(source, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
