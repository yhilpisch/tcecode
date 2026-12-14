#!/usr/bin/env python3
"""Load a synthetic dependency inventory and produce a review worksheet."""
from __future__ import annotations

import csv
import json
from pathlib import Path


REQUIRED = {"asset", "owner", "function", "algorithm", "parameters",
            "implementation", "protection_years", "migration_years", "exposure",
            "depends_on", "update_path", "security_floor", "completion_evidence"}


def inventory(path: Path | None = None) -> list[dict]:
    path = path or Path(__file__).with_name("custody_inventory.csv")
    with path.open(newline="") as handle:
        reader = csv.DictReader(handle)
        if not REQUIRED.issubset(reader.fieldnames or []):
            raise ValueError("Inventory schema incomplete")
        rows = list(reader)
    ids = {row["asset"] for row in rows}
    if len(ids) != len(rows):
        raise ValueError("Duplicate asset identifiers")
    for row in rows:
        if any(not row[key].strip() for key in REQUIRED):
            raise ValueError("Inventory fields cannot be blank")
        for dep in row["depends_on"].split(";"):
            if dep != "none" and dep not in ids:
                raise ValueError(f"Unknown dependency: {dep}")
        for key in ("protection_years", "migration_years"):
            if float(row[key]) < 0:
                raise ValueError("Negative lifetime")
    return rows


def worksheet() -> dict:
    rows = inventory()
    return {"inventory": rows,
            "inject": "Official warning: some cryptography is affected; targets and attack costs undisclosed.",
            "decisions": ["What can the statement establish? What remains unknown?",
                          "Which lifetime/dependency requires early migration?",
                          "Which change needs network consensus or vendor replacement?",
                          "Can rollback meet each security floor? If not, what pauses?",
                          "Who owns verification and recovery evidence?"],
            "note": "Worksheet, not an automatic migration ranking or production policy."}


if __name__ == "__main__":
    print(json.dumps(worksheet(), indent=2))
