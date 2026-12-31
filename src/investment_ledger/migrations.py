"""Apply versioned PostgreSQL migrations with checksum verification."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any


def _checksum(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def apply_migrations(connection: Any, migrations_dir: str | Path) -> list[str]:
    """Apply pending SQL migrations and reject modified applied migrations."""
    directory = Path(migrations_dir)
    migration_files = sorted(directory.glob("*.sql"))
    if not migration_files:
        raise ValueError(f"No SQL migrations found in {directory}")

    with connection.transaction():
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version TEXT PRIMARY KEY,
                checksum TEXT NOT NULL,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )

        applied_versions = {
            row[0]: row[1]
            for row in connection.execute(
                "SELECT version, checksum FROM schema_migrations"
            )
        }

        applied_now: list[str] = []
        for migration_file in migration_files:
            version = migration_file.name
            content = migration_file.read_text()
            checksum = _checksum(content)
            previous_checksum = applied_versions.get(version)

            if previous_checksum is not None:
                if previous_checksum != checksum:
                    raise RuntimeError(
                        f"Applied migration was modified: {version}"
                    )
                continue

            connection.execute(content)
            connection.execute(
                """
                INSERT INTO schema_migrations (version, checksum)
                VALUES (%s, %s)
                """,
                (version, checksum),
            )
            applied_now.append(version)

    return applied_now
