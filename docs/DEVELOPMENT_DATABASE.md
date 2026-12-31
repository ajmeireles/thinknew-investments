# Development Database

## Neon environment

The persistent development database is hosted in a dedicated Neon project:

- project name: `thinknew-investments-dev`;
- region: `aws-eu-central-1`;
- PostgreSQL: 17;
- default branch: `main`;
- branch id: `br-fancy-sky-bgd6vs7b`.

No connection string, password or personal financial data is stored in this repository.

## Schema status

The current branch contains migrations 001 through 026. They have been applied to the Neon development database and recorded in `schema_migrations`.

The database currently contains:

- 26 recorded migrations;
- 19 public tables;
- tenant RLS enabled on 13 tenant-owned tables.

The migration files in `db/migrations/` remain the source of truth. Neon is a persistent integration environment, not a replacement for version-controlled migrations.

## Development data boundary

Neon is a private development environment and may contain authorized development imports as well as synthetic validation fixtures. GitHub Actions uses synthetic data only. Real source documents, personal financial data and credentials must remain outside this public repository.

Neon is not production and is not a public data source. The project-specific schema state is recorded here; reusable Neon, security and operational procedures are maintained in [thinknew-infrastructure](https://github.com/ajmeireles/thinknew-infrastructure), especially its [knowledge governance](https://github.com/ajmeireles/thinknew-infrastructure/blob/main/docs/KNOWLEDGE_GOVERNANCE.md), [interfaces](https://github.com/ajmeireles/thinknew-infrastructure/blob/main/docs/interfaces.md) and [qualification](https://github.com/ajmeireles/thinknew-infrastructure/blob/main/docs/qualification.md) records.

## Environment boundaries

- GitHub Actions PostgreSQL remains the isolated test environment.
- Neon is used for persistent development inspection and integration checks.
- Production data and production credentials are out of scope.
- Cloudflare is not required for this phase.
- Any future application connection must use a restricted secret; credentials must never be committed.


## CI and application boundaries

GitHub Actions uses a fresh PostgreSQL service container for each integration run. Migrations are applied from `db/migrations/` and the container is destroyed afterwards. Neon is the persistent development inspection environment; it is not a replacement for version-controlled migrations.

The future application path is `client -> Cloudflare Worker/API -> Cloudflare Hyperdrive -> Neon PostgreSQL`. It is not required for the current phase. Any application connection must use a restricted secret, separate from CI and production credentials. Personalized financial responses must not be cached as shared responses, and real source files remain outside this public repository.


## Shared knowledge boundary

For Neon, Cloudflare Worker/API, Hyperdrive or connector work, consult the current relevant evidence in:

- [thinknew-infrastructure](https://github.com/ajmeireles/thinknew-infrastructure) for reusable infrastructure knowledge;
- [thinknew-connectors](https://github.com/ajmeireles/thinknew-connectors) for reusable connector knowledge.

This repository records only project-specific state and evidence. Distinguish DOCUMENTED, REPORTED, VERIFIED, PASS, NOT_TESTED and BLOCKED. Use official provider documentation for gaps. Do not copy secrets, private endpoints, customer data or unreviewed operational identifiers into this public repository.
