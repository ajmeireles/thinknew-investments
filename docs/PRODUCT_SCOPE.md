# Product Scope: Portugal First, Global Ready

## Decision

ThinkNew Investments is designed with a global architectural horizon, but the first functional and fiscal implementation is Portugal.

This follows the Start Small, Think Big principle:

> Build and validate a solid Portuguese investment workflow first, while keeping the financial core provider-neutral, jurisdiction-neutral and extensible.

Future countries, languages, regional formats and fiscal policies are expansion paths. They are not current implementation requirements.

## Current product scope

The initial product must prioritize:

- Portuguese tax residence and Portuguese tax-policy qualification.
- Securities held through supported broker, bank, file, API and manual-entry sources.
- EUR as the initial reporting currency while preserving original currencies.
- Exact Decimal-based financial facts and traceable FX evidence.
- FIFO as the first cost-basis method, subject to Portuguese policy qualification.
- Source-document preservation, staging validation and reconciliation.
- Dividends, interest, fees, withholding and cash movements with explicit tax states.
- Multi-tenant and multi-portfolio isolation.
- Controlled optional synchronization with external providers such as Stock Events.

The first concrete source adapter is Trade Republic. Its adapter is an entry boundary, not part of the canonical financial model.

## What must remain provider- and jurisdiction-neutral

The canonical core must not depend on:

- a specific broker or bank;
- Stock Events or another external application;
- a database vendor or deployment platform;
- Portuguese presentation formats;
- a single tax authority;
- a single transport such as CSV or API.

The core owns immutable source facts, canonical events, audit lineage and calculation contracts. Adapters own source-specific mapping, transport, authentication, sign conventions, locale parsing and known limitations.

Tax policies interpret canonical facts. They do not rewrite the ledger or embed jurisdiction rules into the core.

## Portugal-first tax boundary

The first fiscal policy is Portugal. It must be versioned and qualified by at least:

- tax residence;
- tax year;
- income or transaction type;
- source country;
- asset or instrument structure;
- applicable account or wrapper;
- calculation method;
- effective dates;
- authoritative source references.

The Portuguese implementation must be treated as a supported policy only after the relevant rules and golden cases have been reviewed by an appropriately qualified tax professional.

The system must distinguish:

- source-country withholding;
- intermediary withholding;
- Portuguese tax applicability;
- foreign-tax credit;
- additional tax estimate;
- unknown or unavailable evidence.

A missing value must not silently become zero.

## Global-ready foundations

The following foundations are required now because they protect the integrity of the Portuguese implementation and enable later expansion:

- Preserve original currency, reporting currency and FX evidence separately.
- Store timestamps and source dates without changing historical facts when display preferences change.
- Use Decimal and PostgreSQL NUMERIC for financial values.
- Keep source text, locale profile and precision evidence for parsed numbers.
- Version calculation policies and store the policy snapshot used by each run.
- Isolate tenants explicitly and keep portfolios, accounts and tax subjects tenant-consistent.
- Keep presentation preferences separate from ledger facts.
- Keep provider adapters behind stable source and external-sync contracts.

Being global-ready means preserving these boundaries. It does not mean implementing every country or regional format now.

## Deferred scope

The following are intentionally deferred until a concrete requirement exists:

- tax engines for countries other than Portugal;
- translations beyond the initial application language;
- multiple tax-residence policies in production;
- regional presentation profiles beyond the required Portuguese profile;
- country-specific account wrappers outside the initial supported scope;
- additional cost-basis methods such as LIFO or average cost;
- broad broker/API coverage;
- distributed services or infrastructure introduced only for hypothetical scale.

Deferred does not mean forbidden. Each expansion should be introduced through a versioned policy, adapter or presentation boundary without changing historical ledger facts.

## Delivery sequence

1. Complete the Portuguese canonical ingestion contract.
2. Validate Trade Republic imports with anonymized golden cases.
3. Reconcile cash, quantities, fees, taxes and FX before calculations.
4. Qualify Portuguese FIFO scope, including institution/depository boundaries, transfers and corporate actions.
5. Produce reproducible calculation runs and reporting outputs.
6. Add external synchronization only after canonical reconciliation is accepted.
7. Add a second jurisdiction only when a real product requirement, authoritative sources and validated cases are available.

## Definition of alignment

A change is aligned with this scope when it:

- advances the Portuguese product outcome;
- preserves immutable source evidence;
- keeps the core independent from providers and jurisdictions;
- avoids premature international complexity;
- records assumptions and limitations;
- is testable with reproducible evidence.

A change is out of scope when it adds speculative country functionality, couples the core to a provider, or changes historical financial facts for presentation convenience.

## Status

This document records the current product strategy. It complements:

- docs/ARCHITECTURE.md;
- docs/DATA_MODEL.md;
- docs/TAX_MODEL.md;
- docs/TAX_PROFILES.md;
- docs/IMPORT_PIPELINE.md;
- docs/PHASE_0.md.

The repository may evolve the implementation, but changes to the first-jurisdiction strategy should be recorded as an explicit product decision.
