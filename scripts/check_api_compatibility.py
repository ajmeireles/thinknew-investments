"""CLI for the API compatibility gate."""
import json
import sys
from pathlib import Path

from investment_ledger.api_compatibility import findings

if __name__ == "__main__":
    before, after = (json.loads(Path(p).read_text()) for p in sys.argv[1:3])
    problems = findings(before, after)
    if "--summary-only" in sys.argv[3:]:
        print(f"API compatibility findings: {len(problems)}")
    else:
        for problem in problems:
            print(problem)
    sys.exit(bool(problems))
