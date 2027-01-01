# Architecture

## Scope and boundaries

Portugal first, global-ready without speculative implementation. Trade Republic is the initial adapter; the ledger is independent of brokers, external applications, database vendors and jurisdictions. Preserve the existing multi-tenant and multi-portfolio foundations.

Source evidence → adapter/staging → canonical facts → reconciliation → calculations → reports. External adapters are optional and cannot redefine source facts or tax evidence.

## Product development direction

Frontend React and FastAPI are the primary product priorities (PO direction, 2027-01-01). Evolve supporting layers incrementally when required by concrete user journeys, preserving canonical contracts, security and qualification gates. Stock Events integration is suspended until explicit contrary PO instruction; existing implementation and evidence are retained. See [current priorities](STATUS.md#current-product-priorities-po-direction-2027-01-01).

## Presentation boundary

The independent React/TypeScript/Vite frontend is a synthetic-only DEV preview. GitHub Pages publication is authorized for the preview branch and main after separately authorized integration ([PO approval](https://github.com/ajmeireles/thinknew-investments/pull/36#issuecomment-8279213651)). No real portfolio data, credentials or private database connection may be published. A future authenticated read-only FastAPI/OpenAPI layer will expose canonical facts and derived results without moving financial calculations into the browser. The HTTP foundation is implemented in `investment_ledger.http_api`, separate from the transport-neutral ingestion adapter. It exposes health and capabilities only, with no private data or database access. Local browser-to-API capability checks and offline behavior passed CI at the recorded PR #48 checkpoint. Authenticated data access and deployed API connectivity remain unqualified.

## OpenAPI and multiplatform clients

OpenAPI is the authoritative HTTP contract for React and future Android/iOS clients. Define user outcomes and contract changes before implementation; generate the specification from FastAPI/Pydantic rather than maintaining a second handwritten schema. Keep stable operation IDs, versioned business routes, explicit response/error models and documented security requirements. Financial calculations and tenant authorization remain server-side. Represent exact financial decimals without binary floating-point loss across the wire.

Generate typed clients from the contract and qualify compatibility in CI before expanding financial endpoints. Evaluate openapi-typescript/openapi-fetch and contract-diff/testing tools against the existing dependency and security gates; no generator is selected or qualified yet. Native mobile development is deferred; React Native/Expo is a candidate, not a binding choice. Mobile authentication, secure token storage and tenant binding require separate qualification. The current public health/capabilities foundation has no authenticated or private endpoints.

## Canonical model

- Tenant isolates technical access; tax subject represents a person or entity; tax residency/profile is time-bounded. Broker and financial account are distinct from portfolio, which is a logical investment view. New portfolios require tenant-consistent subject/account references; legacy incomplete portfolios require controlled remediation. Account uniqueness is tenant/broker/external identifier when present (nullable for manual accounts).
- Instrument primarily uses ISIN, with provider aliases. Source document (exact-byte SHA-256, source kind/system, locale, timezone, filename/reference and operator where applicable) → source record (original row, sequence, numeric text) → financial event → separate tax records. Preserve source transaction identity, event status, dates, instrument, quantities, original/event currencies, amounts, fees, withholding, net and warnings.
- Evidence links, provider service periods, correction history, distribution details, custody-transfer lineage, lots, calculation runs and external synchronization records preserve context without rewriting observed evidence. Entitlement quantity is not holding quantity.
- Analytical metrics and presentation are derived, not canonical. Prefer regular views; materialized views only when measured need justifies explicit refresh semantics. Tenant locale, IANA timezone, display currency and calendar affect display/input defaults only; historical facts are untouched. Idempotent preference upsert validates settings.

## Import and persistence

Source adapters own transport, mapping, locale, sign, classification, timestamps, documented FX/tax semantics and fixtures. Manual entry requires identity, date, event type and exact decimal input; JSON/API transport stays outside the core.

Trade Republic maps BUY/SELL, dividends, cash interest, deposits/withdrawals, cash transfers, referral income and technical custody movements. BUY quantity is positive, amount negative; SELL quantity negative, amount positive. Dividend quantities are informational. Paired technical movements have no economic impact only when net quantity and value are zero; preserve original acquisition lineage. Blank tax is unknown, explicit zero confirmed zero. Cash-balance interest is not a security holding. A provider service-period change is temporal context, not a disposal or a fiscal classification.

Validate source shape, duplicates and exact numeric fidelity before persistence. Only documented fee/tax absolute-value transformations are allowed. Reconcile source counts/fingerprint, cash by currency, instrument quantities, fees, dividends, interest, withholding, transfers and opening/closing balances. Classify discrepancies (match, rounding, missing data, classification difference, unresolved, expected technical movement) with evidence and explanation. Keep real reconciliation reports private.

`persist_document()` hashes exact bytes, locks portfolio/hash within the transaction, returns the existing document on repeat import and atomically persists document, rows, events and tax records. Roll back on any failure. The generic importer does not yet populate evidence links, service-period links, correction records or income-distribution details as a replayable general operation. Provisioning and source-document replacement/versioning are outside this module. See [issue #18](https://github.com/ajmeireles/thinknew-investments/issues/18).

Use a reasoned, idempotent business reversal (REVERSED document, VOIDED events), never destroy original rows; refuse automatic reversal when already externally synchronized. External adapters return normalized REQUESTED/REVERSED/FAILED/BLOCKED status without direct database writes. Void only after confirmed provider reversal; failures leave events unchanged. Stock Events payload mapping is qualified locally only for BUY/SELL and standalone cash movements. Dividends, interest, other income and technical migration remain unqualified; no remote writes or reversals. Existing external sync and remediation/backfill tools are frozen until a concrete need arises.

## Precision, dates and currencies

Use Python Decimal and PostgreSQL NUMERIC, never float or money; retain source numeric text, locale and scale. Reject ambiguous separators and unsupported precision (initial target 18 fractional digits). Store unrounded values; explicit rounding boundaries record scale, mode, reason and rule version. Normalize three-letter uppercase currency codes. Preserve original amount/currency together and separate from event currency. FX rate means event-currency units per original-currency unit; requires original context and both currencies. Source/timestamp requires a rate. Do not invent rates or FX dates; same-currency events may have no rate. Date-only values stay dates, explicit timezone-aware instants normalize to UTC; reject ambiguous/nonexistent naive timestamps without disambiguating evidence.

## Database and operational boundaries

All migrations 001–027 in `db/migrations/` are immutable schema history. The previously verified private Neon development inventory was 27 recorded migrations, 19 public tables and 16 tenant RLS tables (RLS enabled and forced by migrations 017/027); verify current state and checksums before authorized work. CI uses fresh disposable PostgreSQL; destructive tests require exact database `investments_test`, explicit `ALLOW_DESTRUCTIVE_TEST_DB=1`, local configuration and actual loopback connection, rejecting remote/service/address indirection. The full PostgreSQL suite must execute with zero skips.

Neon is development, not production. Operations require separate authorization, versioned migrations or controlled repeatable scripts; no ad hoc writes. Use restricted credentials outside GitHub; never expose or cache personalized responses as shared data. Before operational use, qualify local forwarding, environment protection, checksum comparison and non-superuser tenant isolation ([#19](https://github.com/ajmeireles/thinknew-investments/issues/19), [#21](https://github.com/ajmeireles/thinknew-investments/issues/21)). Backfill uses read-only audit, private proposals, explicit approval, transaction and post-write verification; a READY result is not authorization.

Shared infrastructure/connector procedures live in [thinknew-infrastructure](https://github.com/ajmeireles/thinknew-infrastructure) and [thinknew-connectors](https://github.com/ajmeireles/thinknew-connectors). Cloudflare/Hyperdrive and live API deployment are deferred.

## Durable decisions

| Decision | Status |
| --- | --- |
| Provider-neutral canonical facts; separate immutable evidence, normalization, derived calculations and presentation; Trade Republic is only an adapter. | Accepted |
| GitHub is the authoritative project knowledge store; Neon is private persistent development state. | Accepted |
| Portugal-first; keep FIFO and exact data foundations, defer global tax engines, other cost methods and speculative integrations. | Accepted |
| Business, fiscal and analytical interpretations require evidence and explicit PO approval; do not infer them from available columns. | Accepted |
| Coherent independently testable functional increments, CI and focused review; batch related changes within the existing PR, not one PR per technical edit. Independent audit at operational/fiscal/production milestones or critical changes. Explicit PO authorization for merges, Neon operations, external writes and production remains in force. | Simplified workflow |
| Repository stays public; retained historical numerical examples have no demonstrated direct identifiers, but real/synthetic provenance and indirect association are unresolved. PO accepted residual risk for consolidation; reopen if real provenance is confirmed. No history rewrite; no private data, credentials or unredacted files. | Accepted for consolidation ([#23](https://github.com/ajmeireles/thinknew-investments/issues/23)) |

Historical decisions, operational commands, mapping tables and original validation evidence are preserved at the [consolidation revision](https://github.com/ajmeireles/thinknew-investments/tree/fd6335fc4a35537f5ddfeefb516748fc5c183fe6/docs). The fiscal development example is scoped in [Tax and cost basis](TAX_AND_COST_BASIS.md).
