"""Conservative contract review gate, not a complete OpenAPI compatibility proof."""
import json
import sys
from pathlib import Path

METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}
METADATA = {"description", "summary", "title", "examples", "example"}


def structural(value):
    if isinstance(value, dict):
        return {k: structural(v) for k, v in value.items() if k not in METADATA}
    if isinstance(value, list):
        return [structural(v) for v in value]
    return value


def findings(old, new):
    issues = []
    for path, methods in old.get("paths", {}).items():
        for method, operation in methods.items():
            if method not in METHODS:
                continue
            current = new.get("paths", {}).get(path, {}).get(method)
            if current is None:
                issues.append(f"Removed operation: {method.upper()} {path}")
            elif structural(operation) != structural(current):
                issues.append(f"Changed existing operation: {method.upper()} {path}")
    for section, entries in old.get("components", {}).items():
        for name, value in entries.items():
            current = new.get("components", {}).get(section, {}).get(name)
            if structural(value) != structural(current):
                issues.append(f"Changed or removed component: {section}/{name}")
    for key in ("security", "servers", "openapi"):
        if old.get(key) != new.get(key):
            issues.append(f"Changed global contract: {key}")
    return issues


if __name__ == "__main__":
    before, after = (json.loads(Path(p).read_text()) for p in sys.argv[1:3])
    problems = findings(before, after)
    for problem in problems:
        print(problem)
    sys.exit(bool(problems))
