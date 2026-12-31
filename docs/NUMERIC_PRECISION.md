# Numeric Precision Policy

## Objective

Prevent loss of fractional shares, prices, exchange rates, fees, taxes, and other exact decimal values.

## Rules

1. Never use binary floating-point types for financial facts or calculations.
2. Parse source numeric text directly into Python Decimal values.
3. Preserve the original source text and source scale for audit.
4. Keep unrounded intermediate values in the canonical ledger.
5. Apply rounding only at an explicit reporting, broker, or tax boundary.
6. Record the rounding mode, scale, reason, and rule version whenever rounding occurs.
7. Use PostgreSQL NUMERIC/DECIMAL for canonical exact values, not the PostgreSQL money type.
8. Reject or flag values beyond the supported precision instead of silently rounding them.

## Initial implementation target

The canonical schema will use exact numeric columns with validation for quantities, prices, amounts, fees, taxes, and FX rates. The application layer will use Decimal and will not convert values to float.

A provisional precision of up to 18 fractional digits is sufficient for the first implementation, but source values with more precision must be preserved as raw text and handled by an explicit policy rather than silently truncated.

## Display versus ledger

Displayed currency values may be rounded for readability. Display rounding must never overwrite the unrounded ledger value.
