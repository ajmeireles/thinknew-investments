# Persistence Contract

The PostgreSQL persistence boundary is implemented in
src/investment_ledger/persistence.py.

## Import behavior

For every source document:

1. calculate a SHA-256 hash from the exact source bytes;
2. acquire a transaction-scoped PostgreSQL advisory lock for the portfolio/hash pair;
3. check the hash within the target portfolio;
4. return the existing document without inserting duplicates when it was already imported;
5. otherwise insert the source document, source rows, financial events and tax records in one transaction.

The advisory lock closes the race where two workers could both observe no row before either worker commits. It is scoped to the transaction and released automatically on commit or rollback.

## Current implementation boundary

`persist_document()` currently persists source documents, source records,
financial events and tax records transactionally. The schema also contains
documentary-evidence links, service-period links, manual-correction records and
income-distribution details, but the generic import function does not populate
those structures yet. They require explicit, separately tested operations and
must not be described as replayable by the generic importer until implemented.

## Source provenance

The canonical event does not contain provider-specific business logic, but its
source document retains searchable provenance:

- source kind, such as BROKER_FILE_CSV, BROKER_API or MANUAL_ENTRY;
- source system, such as a broker or bank code;
- original filename and SHA-256 content hash;
- external source reference or account-independent import reference;
- operator who entered the data, when applicable;
- reason for a manual entry or correction, when applicable;
- original source rows, numeric text and source transaction identifiers;
- source locale, IANA timezone and calendar.

This lets management and support answer where an event came from and how its
numbers and dates were interpreted without making core calculations depend on
the originating provider.

## Temporal policy

- date-only financial fields remain dates and are not shifted by timezone;
- timestamps with an offset are normalized to UTC for the canonical instant;
- naive local timestamps require an explicit source timezone;
- nonexistent or ambiguous daylight-saving timestamps are rejected unless the
  source provides enough information to disambiguate them;
- presentation locale and user timezone are display concerns, not canonical
  storage rules.

## Transaction rollback

If any insert or validation step fails before the transaction commits, PostgreSQL rolls back the complete import. No partial source document, event or tax record should remain.

## Post-commit reversal

If an error is discovered after a successful commit, use
src/investment_ledger/reversal.py.

The reversal process:

1. requires a non-empty reason;
2. locks and marks the source document as REVERSED;
3. marks its financial events as VOIDED;
4. preserves all original source rows and values;
5. is idempotent when requested again;
6. refuses to proceed automatically when an event has already been externally synchronized.

This is an auditable business reversal, not a destructive database delete.

## External reversal confirmation

The module src/investment_ledger/external_reversal.py records the outcome of an approved provider operation. It does not call a remote API.

The provider-neutral contract in
src/investment_ledger/external_adapter.py defines:

- the audit fields required to request a reversal;
- normalized outcomes: REQUESTED, REVERSED, FAILED and BLOCKED;
- the read method required to confirm the provider status;
- the rule that adapters return data but do not update the local database directly.

The orchestration in
src/investment_ledger/external_sync_service.py:

1. loads and validates the local synchronization record;
2. verifies that the adapter matches the stored provider;
3. calls the adapter outside the local database transaction;
4. records the normalized result locally;
5. converts adapter exceptions to FAILED without voiding the local event;
6. leaves a still-pending REQUESTED provider status unchanged during polling.

- REQUESTED records that a remote reversal was started.
- REQUESTED also records whether the initiator was USER, SYSTEM or PROVIDER, who requested it, the reason and any remote request identifier.
- FAILED or BLOCKED keeps the local event unchanged and stores the reason.
- REVERSED is accepted only after the provider confirms success, then marks the local event VOIDED.
- Repeating a confirmed reversal is idempotent.

A provider adapter must be implemented and officially qualified before any remote reversal is enabled.

## Audit chain

The persisted relationship is:

source document -> source record -> financial event -> tax record

Original source rows and original numeric text are preserved. Normalized values remain exact Decimal values until PostgreSQL stores them in NUMERIC columns.

## Current guarantees

- repeated import of the same document is idempotent;
- concurrent import of the same portfolio/document hash is serialized and remains idempotent;
- a failed transaction must not leave a partial document;
- source provenance remains queryable without provider-specific core logic;
- source dates, timestamps and temporal provenance remain queryable;
- source withholding is stored separately from event net cash;
- explicit zero withholding remains different from unknown withholding;
- committed imports can be reversed without deleting evidence;
- confirmed external reversals can be reflected locally;
- reversal origin and reason can be audited;
- provider exceptions do not automatically void local events;
- the source document remains the evidence anchor.

## Current limitations

- the function expects an already-open PostgreSQL connection;
- portfolio, tenant and broker provisioning are outside this module;
- source-document replacement/versioning is not implemented;
- event-level execution timestamps are not yet added to the canonical schema;
- generic persistence does not yet write service-period links, correction records or income-distribution details;
- no Neon connection or Cloudflare Worker/API deployment is configured yet;
- no concrete Stock Events provider adapter or remote reversal endpoint has been qualified.


### Currency representation

The core accepts multiple currencies without converting them at ingestion. Currency
codes are normalized to uppercase three-letter ISO 4217-style codes at the persistence
boundary (for example, `usd` becomes `USD`). Invalid codes are rejected. The original
amount and original currency remain available alongside the event currency and any
explicit `fx_rate`; no exchange rate is invented or silently applied.

The client's display currency is a presentation preference. Changing it must not
rewrite historical event amounts or source-document provenance. Currency conversion,
valuation and foreign-exchange gain/loss calculations are separate domain operations
and require an explicit rate source and valuation timestamp.


When an event includes `fx_rate`, the optional `fx_rate_source` and `fx_rate_timestamp` fields identify where and when that rate was obtained. A future valuation service may require these fields; ingestion itself does not fetch or invent rates.


The database also rejects incomplete FX context: an FX rate requires both currencies, and an FX source or timestamp cannot be stored without the rate itself. This protects the ledger from presenting partial exchange evidence as a completed conversion.


A taxa de câmbio não é obrigatória para todos os movimentos. Um movimento em moeda já disponível na carteira, ou qualquer operação em que a moeda de origem e a moeda do evento sejam a mesma, pode ser registado sem `fx_rate`. A ausência de taxa significa “não houve conversão registada”, não “dados em falta”.


Financial events may also carry an optional `event_timestamp` in UTC. It is populated only when the source provides an explicit timezone-aware timestamp. Date-only source values remain dates; naive timestamps are rejected rather than assigned an arbitrary timezone. The original source row remains the audit evidence.


PostgreSQL also enforces the canonical three-letter uppercase format on portfolio, instrument and event currency columns. This is a final integrity gate in addition to adapter and application validation.


### FX rate direction

When both currencies are present, `fx_rate` is expressed as units of `currency` per one unit of `original_currency`. For example, `original_currency=USD`, `currency=EUR` and `fx_rate=0.90` means 1 USD = 0.90 EUR. The database requires `original_amount` and `original_currency` to appear together, and an FX rate requires that original amount context.


## Portfolio integrity backfill

Migration 016 blocks new incomplete portfolios while historical rows remain reviewable. The read-only audit is:

```sh
python scripts/audit_portfolio_integrity.py
```

Remediation proposals are private JSON outside the repository and are validated with:

```sh
python scripts/validate_portfolio_remediations.py /private/path/remediations.json
```

Validation uses a dedicated read-only audit role with `BYPASSRLS`; it is not an application role and a READY result is not authorization to write. Any approved backfill requires explicit Product Owner/accounting approval, a transaction, operator/evidence/reason recording, a post-write audit and rollback on invariant failure. Ambiguous portfolios remain blocked. Only an empty audit result permits validating the deferred constraint and considering a later `NOT NULL` migration.

## Numeric and currency contract

Financial facts use Python `Decimal` and PostgreSQL `NUMERIC`, never binary floating point or PostgreSQL `money`. Source numeric text, locale profile and source scale remain available for audit. Parsing uses an explicit locale profile and rejects ambiguous separators; blind comma/dot replacement is not valid.

Canonical storage keeps unrounded values. Rounding occurs only at an explicit reporting, broker or tax boundary and records scale, mode, reason and rule version. Values beyond supported precision are rejected or flagged rather than silently truncated. The initial implementation targets up to 18 fractional digits while retaining higher-precision source text.

Currency codes are normalized to uppercase three-letter codes. Original amount/currency remain separate from any reporting amount and explicit FX evidence. An FX rate requires both currencies and a source or timestamp cannot exist without the rate. A rate is expressed as units of event currency per one unit of original currency. No rate is invented. Same-currency movements may legitimately have no FX rate. Date-only values remain dates; timezone-aware timestamps are normalized to UTC and ambiguous naive timestamps are rejected.
