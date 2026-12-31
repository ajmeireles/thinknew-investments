# Provider service periods

The canonical ledger preserves provider-neutral financial facts. A provider branch or
service-entity change is recorded separately as a temporal context.

## Trade Republic development fixture

The imported Trade Republic statement contains technical MIGRATION/DELIVERY
pairs dated **2026-09-17**. The Product Owner confirmed that this date corresponds
to the migration from the German Trade Republic branch to the Portuguese branch.

That confirmation is recorded as business context, not inferred from the CSV. The raw
rows remain unchanged and the migration pairs are not treated as disposals.

## Data model

portfolio_service_periods records:

- the portfolio to which the period applies;
- the provider branch code and country;
- the effective date range;
- the evidence document, when available;
- whether the context is confirmed, unconfirmed or superseded.

financial_events.portfolio_service_period_id assigns the period to each normalized
event. This event-level link is required for a source document containing movements
from more than one period. source_documents.portfolio_service_period_id remains
available for documents that are homogeneous and belong entirely to one period.

For the Trade Republic fixture, the migration date is a boundary:

- events dated before 2026-09-17 belong to the German service period;
- events dated on or after 2026-09-17 belong to the Portuguese service period.

The technical migration pairs on the boundary remain technical movements and are not
treated as disposals.

## Fiscal boundary

This context does not itself decide the Portuguese IRS classification. It allows a
future tax policy to distinguish events before and after a provider-branch change,
while still considering the payer, source country, withholding actually applied and
the type of income.

The implementation must preserve:

1. original source rows and numeric text;
2. source withholding as an observed fact;
3. branch/service-period provenance;
4. tax-policy classification as a separate, versioned calculation.

For Portugal, the future reporting layer must determine whether an income belongs
in the relevant Portuguese or foreign-source reporting path. It must not infer that
classification from the branch code alone.
