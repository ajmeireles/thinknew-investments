"""Validate a generated contract without logging the schema."""
import hashlib
import re
import sys
from pathlib import Path


def verify(expected: str, data: bytes) -> bool:
    digest = expected.strip()
    return bool(re.fullmatch(r"[a-f0-9]{64}", digest)) and (
        hashlib.sha256(data).hexdigest() == digest
    )


if __name__ == "__main__":
    valid = verify(Path(sys.argv[1]).read_text(), Path(sys.argv[2]).read_bytes())
    print("API contract digest matches" if valid else "API contract digest mismatch")
    sys.exit(not valid)
