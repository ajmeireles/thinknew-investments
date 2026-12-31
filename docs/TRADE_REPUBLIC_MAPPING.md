# Trade Republic Source Mapping

This document defines the first versioned mapping from Trade Republic exports to canonical events.

| Source type/category | Canonical event | Economic impact |
| --- | --- | --- |
| BUY / TRADING | BUY | increases quantity and cash outflow |
| SELL / TRADING | SELL | decreases quantity and cash inflow |
| DIVIDEND / CASH | DIVIDEND | income and cash inflow |
| INTEREST_PAYMENT / CASH | INTEREST | income and cash inflow |
| CUSTOMER_INBOUND / CASH | CASH_DEPOSIT | cash inflow |
| CUSTOMER_OUTBOUND_REQUEST / CASH | CASH_WITHDRAWAL | cash outflow |
| TRANSFER_INBOUND / CASH | CASH_TRANSFER_IN | cash inflow |
| TRANSFER_INSTANT_INBOUND / CASH | CASH_TRANSFER_IN | cash inflow |
| TRANSFER_OUT / CASH | CASH_TRANSFER_OUT | cash outflow |
| REFERRAL / CASH | OTHER_INCOME | cash inflow |
| MIGRATION / DELIVERY | TECHNICAL_MIGRATION | no economic impact when paired |

## Sign conventions

The adapter must not assume that all brokers use the same signs. For Trade Republic:

- BUY quantity is positive and amount is negative;
- SELL quantity is negative and amount is positive;
- cash inflows have positive amount;
- cash outflows have negative amount;
- fees and tax fields may be negative;
- dividend share quantity is informational and must not be added to holdings.

## Tax rules

- A non-zero source tax field becomes confirmed withholding.
- An explicit zero becomes confirmed zero.
- A blank tax field becomes UNKNOWN.
- Tax evidence from a statement image or fiscal document is linked as an additional source record.
- ETF fund-level taxation must not be treated as investor withholding without evidence.

## Technical movements

Paired DELIVERY/MIGRATION rows are preserved for audit but excluded from economic buy, sell, cash, and tax totals when their net quantity and value are zero.
