# Persistence Contract

The PostgreSQL persistence boundary is implemented in
src/investment_ledger/persistence.py.

## Import behavior

For every source document:

1. calculate a SHA-256 hash from the exact source bytes;
2. check the hash within the target portfolio;
3. return the existing document without inserting duplicates when it was already imported;
4. otherwise insert the source document, source rows, financial events and tax records in one transaction.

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
- a failed transaction must not leave a partial document;
- source withholding is stored separately from event net cash;
- explicit zero withholding remains different from unknown withholding;
- committed imports can be reversed without deleting evidence;
- confirmed external reversals can be reflected locally;
- reversal origin and reason can be audited;
- the source document remains the evidence anchor.

## Current limitations

- the function expects an already-open PostgreSQL connection;
- portfolio, tenant and broker provisioning are outside this module;
- source-document replacement/versioning is not implemented;
- concurrent imports of the same new hash need a later concurrency test;
- no Neon connection or Cloudflare Worker/API deployment is configured yet;
- no Stock Events provider adapter or remote reversal endpoint has been qualified.
