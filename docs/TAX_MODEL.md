# Tax Model

The tax model separates economic facts from tax assumptions.

## Dividend layers

~~~text
gross dividend
 - source-country withholding
 - intermediary withholding
 = net cash received
~~~

Portugal reporting and foreign-tax-credit calculations are separate derived views. The system must retain the gross amount, the amount actually withheld, the evidence, and the applicable rule version.

## Required states

- CONFIRMED_WITHHOLDING
- CONFIRMED_ZERO
- UNKNOWN
- NOT_APPLICABLE

A blank source field is not automatically equivalent to zero.

## ETF caution

An ETF may have tax applied inside the fund before distribution. That is not automatically the same as a tax withheld from the investor and must not be recorded as an investor tax credit without evidence.

## Jurisdiction

Rules must be versioned by tax residence, tax year, income type, source country, and instrument structure.


## Profiles and policy runs

A fiscal profile selects a versioned policy for a bounded period; it does not rewrite financial events or globally change the cost-basis engine. The profile records tax residence, regime, tax year, reporting currency, policy code and effective dates. The policy records jurisdiction, regime, asset scope, method, version and authoritative source.

Every calculation run snapshots the profile, policy, version and method. A residence or policy change creates a new run so prior results remain reproducible. The initial Portugal securities context is metadata for development and is not qualified for tax filing until asset identity, same-rights matching, institution/depository scope, transfers and corporate actions are validated.

The neutral model separates tax subjects, residencies, profiles, financial accounts and calculation runs. Account type is independent of the instrument held. Tenant-aware relationships reject cross-tenant associations. A tenant is a technical isolation boundary; a tax subject is the individual or entity whose obligations are calculated.
