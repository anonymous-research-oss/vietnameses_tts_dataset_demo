#!/usr/bin/env python3
"""
Sanitize CSV values by masking usernames inside file paths.

Usage:
  python scripts/sanitize_csv.py <input_csv> <output_csv>
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path


USERNAME_PATTERNS = [
    re.compile(r"([/\\](?:Users|home)[/\\])([^/\\]+)", re.IGNORECASE),
]


def sanitize_value(value: str) -> str:
    if not value:
        return value

    sanitized = value
    for pattern in USERNAME_PATTERNS:
        sanitized = pattern.sub(r"\1anonymous", sanitized)
    return sanitized


def sanitize_csv(input_path: Path, output_path: Path) -> None:
    with input_path.open("r", encoding="utf-8", newline="") as src:
        reader = csv.DictReader(src)
        if reader.fieldnames is None:
            raise ValueError("Input CSV has no header.")

        rows = []
        for row in reader:
            rows.append({k: sanitize_value(v) for k, v in row.items()})

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as dst:
        writer = csv.DictWriter(dst, fieldnames=reader.fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("Usage: python scripts/sanitize_csv.py <input_csv> <output_csv>")
        return 1

    input_path = Path(argv[1]).resolve()
    output_path = Path(argv[2]).resolve()

    if not input_path.exists():
        print(f"Input CSV not found: {input_path}")
        return 1

    sanitize_csv(input_path, output_path)
    print(f"Sanitized CSV written to: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
