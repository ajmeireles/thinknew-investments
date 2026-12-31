# Database Environments

## Development database

The persistent development database will be PostgreSQL hosted by Neon. It is used for:

- inspecting anonymized imports;
- testing queries and reports manually;
- comparing migrations between increments;
- evaluating dividends, interest, withholding, and portfolio balances.

It is not the production database and must not contain credentials or unreviewed personal data in the repository.

## CI database

GitHub Actions starts a fresh PostgreSQL service container for the integration job. The migration is applied from the repository and the schema is inspected by automated tests. The container is destroyed when the job finishes.

This gives us a reproducible database test without depending on the persistent development environment.

## Application path

The planned application path is:

`client -> Cloudflare Worker/API -> Cloudflare Hyperdrive -> Neon PostgreSQL`

Cloudflare Worker secrets and GitHub Actions secrets must be used for connection credentials. No connection string is committed to this public repository.

## Isolation rules

- CI uses test-only credentials and disposable data.
- Development and production credentials are separate.
- Database access is restricted to the minimum required role.
- Personalized financial responses must not be cached as shared responses.
- Real source files remain outside this public repository.
