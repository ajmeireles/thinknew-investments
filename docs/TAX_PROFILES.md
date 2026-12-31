# Tax Profiles and Jurisdiction Policies

## Purpose

The ledger is jurisdiction-neutral. A tenant's fiscal profile selects a versioned
policy for a bounded period; it does not rewrite financial events or globally change
the cost-basis engine.

A profile contains:

- tax-residence jurisdiction;
- tax regime;
- tax year;
- reporting currency;
- policy code;
- effective dates.

A policy contains:

- jurisdiction and regime;
- asset scope;
- calculation method, such as FIFO;
- policy version;
- authoritative source reference.

## Portugal first

The initial Portuguese securities policy is represented as metadata for a FIFO
calculation context. It must be expanded and qualified for asset identity, same-rights
matching, institution/depository scope, transfers and corporate actions before being
used for tax filing.

The official CIRS rule states that, for securities of the same nature and with
identical rights, the securities sold are those acquired longest ago. Transfers and
special corporate actions require preservation of the historical acquisition date and
cost when available.

## Immutable calculation runs

Every calculation run snapshots the profile, policy, version and method. If a client
moves jurisdiction or a policy changes, a new run is created. Previous results remain
reproducible and auditable.

The user may select analytical methods for simulations, but a tax-reporting method
must come from the applicable jurisdiction policy. This prevents a user interface
choice from presenting an unsupported method as a legal result.


## Neutral data model

The PostgreSQL model separates `tax_subjects`, `tax_residencies`, `tax_profiles`,
`financial_accounts` and `tax_calculation_runs`. A subject may be an individual or
entity. Existing portfolios remain compatible while an optional subject/account link
is introduced incrementally.

Account type is independent from the instrument held in the account. This allows a
PPR, ISA, IRA, SIPP or ordinary taxable account to apply its own policy to otherwise
similar underlying investments.


## Tenant isolation

`tenant_id` is an explicit isolation key on the fiscal model. Subject, residency, profile,
financial-account and calculation-run relationships use tenant-aware foreign keys;
portfolios can link to subjects/accounts only within the same tenant. A tenant is a
technical isolation boundary, while a `TaxSubject` is the individual or entity whose
fiscal obligations are calculated.


Subject and account creation is tenant-aware: the account service verifies the
subject/tenant pair before writing the account. Cross-tenant account creation is
rejected before any financial data is accepted.
