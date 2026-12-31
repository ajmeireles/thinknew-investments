# Import Pipeline

## Flow

~~~text
Original file/API -> fingerprint -> source parser -> staging validation
-> canonical events -> reconciliation -> calculations -> optional external sync
~~~

## Broker adapters

Each broker has a versioned adapter containing:

- column mapping;
- sign conventions;
- date and timezone rules;
- currency and FX rules;
- event classification rules;
- tax semantics;
- special technical movements;
- known limitations and fixtures.

## Trade Republic first adapter

The first adapter must cover:

- BUY and SELL;
- CUSTOMER_INBOUND and outbound transfers;
- DIVIDEND;
- INTEREST_PAYMENT;
- fees and tax fields;
- original currency and FX rate;
- DELIVERY/MIGRATION as technical movements;
- duplicate and reconciliation checks.

## Safety gates

No external upload is permitted until:

1. import validation passes;
2. cash and quantity reconciliation is reviewed;
3. tax ambiguities are recorded;
4. a small controlled Stock Events test is approved.
