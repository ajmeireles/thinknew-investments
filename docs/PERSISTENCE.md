# Persistence Contract

The PostgreSQL persistence boundary is implemented in
src/investment_ledger/persistence.py.

## Import behavior

For every source document:

1. calculate a SHA-256 hash from the exact source bytes;
2. check the hash within the target portfolio;
3. return the existing document without inserting duplicates when it was already imported;
4. otherwise insert the source document, source rows, financial events and tax records in one transaction.

## Audit chain

The persisted relationship is:

source document -> source record -> financial event -> tax record

Original source rows and original numeric text are preserved. Normalized values remain exact Decimal values until PostgreSQL stores them in NUMERIC columns.

## Current guarantees

- repeated import of the same document is idempotent;
- a failed transaction must not leave a partial document;
- source withholding is stored separately from event net cash;
- explicit zero withholding remains different from unknown withholding;
- the source document remains the evidence anchor.

## Current limitations

- the function expects an already-open PostgreSQL connection;
- portfolio, tenant and broker provisioning are outside this module;
- source-document replacement/versioning is not implemented;
- concurrent imports of the same new hash need a later concurrency test;
- no Neon connection or Cloudflare Worker/API deployment is configured yet.
