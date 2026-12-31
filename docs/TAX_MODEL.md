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
