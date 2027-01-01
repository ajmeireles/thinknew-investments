"""Read-only, explicitly scoped identity lookup; no automatic tenant provisioning."""
from collections.abc import Callable
from typing import Any
from uuid import UUID

from investment_ledger.database import set_read_only_transaction


class TenantBindingUnavailable(Exception):
    """The trusted membership source cannot be queried."""


def postgres_tenant_binding(
    connect: Callable[[], Any], *, issuer: str, client_id: str,
) -> Callable[[str], UUID | None]:
    """Build a resolver for one trusted verifier configuration.

    Supply a dedicated connection factory with SELECT-only access to the
    identity table; never use an application or migration owner connection.
    """
    if not issuer.strip() or not client_id.strip():
        raise ValueError("Trusted issuer and client ID are required")

    def lookup(subject: str) -> UUID | None:
        import psycopg

        try:
            with connect() as connection, connection.transaction():
                set_read_only_transaction(connection)
                row = connection.execute(
                    """
                    SELECT tenant_id FROM identity.tenant_bindings
                    WHERE issuer = %s AND client_id = %s AND subject = %s
                    """,
                    (issuer, client_id, subject),
                ).fetchone()
                return row[0] if row is not None else None
        except psycopg.Error as exc:
            raise TenantBindingUnavailable from exc

    return lookup
