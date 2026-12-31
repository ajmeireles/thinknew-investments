# Numeric Precision Policy

## Objective

Prevent loss of fractional shares, prices, exchange rates, fees, taxes, and other exact decimal values.

## Rules

1. Never use binary floating-point types for financial facts or calculations.
2. Parse source numeric text directly into Python Decimal values.
3. Use an explicit locale/number-format profile at every human or localized input boundary.
4. Preserve the original source text, locale profile and source scale for audit.
5. Keep unrounded intermediate values in the canonical ledger.
6. Apply rounding only at an explicit reporting, broker, or tax boundary.
7. Record the rounding mode, scale, reason, and rule version whenever rounding occurs.
8. Use PostgreSQL NUMERIC/DECIMAL for canonical exact values, not the PostgreSQL money type.
9. Reject or flag values beyond the supported precision instead of silently rounding them.
10. Reject ambiguous separator conventions instead of guessing.

## Locale-aware parsing

The ingestion boundary uses explicit number-format profiles based on locale
conventions. Profiles distinguish decimal and grouping separators and parse
strictly. The canonical core receives Decimal values and never receives a
localized string or a provider-specific separator convention.

The original localized text remains available in source evidence. For example:

raw_text = "1.234,56"
profile = "pt-PT"
canonical_value = Decimal("1234.56")

Changing comma to dot by blind string replacement is not an accepted parsing
strategy.

## Initial implementation target

The canonical schema will use exact numeric columns with validation for quantities, prices, amounts, fees, taxes, and FX rates. The application layer will use Decimal and will not convert values to float.

A provisional precision of up to 18 fractional digits is sufficient for the first implementation, but source values with more precision must be preserved as raw text and handled by an explicit policy rather than silently truncated.

## Display versus ledger

Displayed currency values may be rounded for readability. Display rounding must never overwrite the unrounded ledger value.
