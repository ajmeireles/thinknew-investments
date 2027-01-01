"""Check structural declarations only; never certify evidence or review approval."""
import json
import re
import sys
from pathlib import Path

SECTIONS = (
    "Functional outcome", "Acceptance criteria", "Reuse and scope",
    "Validation", "Sensitive changes", "Limitations",
)


def read_changed_paths(path: Path) -> list[str]:
    return [entry.decode("utf-8", errors="replace")
            for entry in path.read_bytes().split(bytes([0])) if entry]


def sensitive_paths(paths: list[str]) -> list[str]:
    prefixes = (".github/", "migrations/", "scripts/check_pr_acceptance.py", "src/investment_ledger/",
                "frontend/src/features/auth/")
    return sorted(path for path in paths if path.startswith(prefixes)
                  or path in {"AGENTS.md", "pyproject.toml", "frontend/package-lock.json", "frontend/package.json"})


def validate(body: str, paths: list[str] | None = None) -> list[str]:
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
    if sensitive_paths(paths or []):
        declarations = [parts[i + 1] for i in range(1, len(parts), 2)
                        if parts[i].strip() == "Sensitive changes"]
        if len(declarations) != 1 or not re.search(
            r"(?m)^- Review required: yes\s*$", declarations[0]
        ):
            errors.append("Sensitive paths require '- Review required: yes'")
    return errors


if __name__ == "__main__":
    event = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    paths = read_changed_paths(Path(sys.argv[2]))
    for path in sensitive_paths(paths):
        print(f"Sensitive path: {path!r}")
    errors = validate(event["pull_request"].get("body") or "", paths)
    for error in errors:
        print(error)
    sys.exit(bool(errors))
