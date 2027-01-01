"""Validate PR acceptance metadata without executing untrusted PR text."""
import json
import re
import sys
from pathlib import Path

SECTIONS = (
    "Functional outcome", "Acceptance criteria", "Reuse and scope",
    "Validation", "Sensitive changes", "Limitations",
)


def validate(body: str) -> list[str]:
    parts = re.split(r"(?m)^## ([^\n]+)\s*$", body)
    errors = []
    for name in SECTIONS:
        values = [parts[i + 1].strip() for i in range(1, len(parts), 2)
                  if parts[i].strip() == name]
        if len(values) != 1 or not values[0] or values[0].lower() in {
            "todo", "tbd", "n/a", "pending", "-"
        }:
            errors.append(f"Missing, duplicate or placeholder section: {name}")
        elif name == "Acceptance criteria" and not re.search(
            r"(?m)^-\s+\S", values[0]
        ):
            errors.append("Acceptance criteria require at least one bullet")
    return errors


if __name__ == "__main__":
    event = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    errors = validate(event["pull_request"].get("body") or "")
    for error in errors:
        print(error)
    sys.exit(bool(errors))
