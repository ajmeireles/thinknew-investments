# Tax and cost basis

## Product boundary

The first target is a reproducible Portugal-oriented annual report from reconciled canonical trades, dividends, interest and withholding. Tax policy is a separately approved, versioned interpretation; neither successful CI nor the ledger certifies tax correctness or readiness for filing. Preserve the original currency and evidence; initial reporting currency is EUR. Tax policy and golden cases require authoritative sources and qualified professional review.

## FIFO

The cost basis strategy consumes acquisition lots ordered by acquisition date, source sequence and lot ID. Partial consumption returns immutable remaining lot state. Each allocation records lot identifier, quantity, unit cost, cost basis, method and inventory pool. A CostBasisPoolKey includes tenant, tax subject, instrument, financial account and institution/depository where applicable. Reject foreign-pool lots, insufficient inventory and non-Decimal quantities; calculation uses exact Decimal without rounding.

The normalized-event bridge turns matching BUY events into acquisition lots and SELL absolute quantity into dispositions; preserve source transaction identifier where available, ignore other instruments, require dates and exact quantities. Technical transfers are not purchases; unresolved transfers are rejected until explicit lineage and complete-lot carry-forward are available. Partial transfers and corporate actions require separate qualification. The strategy rejects mixed currencies, but validation at the acquisition-event bridge remains pending ([#20](https://github.com/ajmeireles/thinknew-investments/issues/20)).

`build_fifo_calculation_snapshot` records ordered input IDs, per-sale allocations, post-sale remaining states (`operation_states`) and final `remaining_lots`; multi-sale snapshots require explicit final lots. Serialize Decimal as text; reject floats, booleans and non-finite values. Reproducible snapshots are not automatically tax-qualified. Average cost, LIFO and other jurisdictions remain deferred.

## Income and tax facts

Gross income − source-country withholding − intermediary withholding = net received when evidence supports the arithmetic. Preserve each layer independently. Distinguish CONFIRMED_WITHHOLDING, CONFIRMED_ZERO, UNKNOWN and NOT_APPLICABLE; blank is not zero. Source withholding is not domestic tax, credit eligibility or an additional tax estimate. ETF fund-level taxation is not investor withholding without evidence.

For Trade Republic cash-balance interest, explicit zero records confirmed zero; positive source tax supports gross = net plus withholding; blank tax preserves net and unknown gross/withholding. Never infer fund-level taxes, FX evidence or missing fields.

A versioned policy depends on residence, tax year, income/asset type, source country, instrument structure, account/wrapper, effective period, method and authoritative references. Record the selected fiscal profile, regime, reporting currency, policy code and version in every run; changes create new runs without altering ledger facts. Portuguese FIFO scope, same-rights matching, institution/depository boundaries, transfers, corporate actions, foreign-tax credits and reporting rules remain open ([#22](https://github.com/ajmeireles/thinknew-investments/issues/22)).

## Manual corrections and distributions

Keep the original source row and document hash. Record reason, before/after snapshots, evidence references, operator and correction kind; distinguish documentary supplementation from manual calculation; reconcile and mark applied. Preserve dividend entitlement quantity, per-unit distribution, currency, gross original amount, payment date and available ex/record dates separately from holdings.

The existing PO-approved manual 28% gross-from-net calculation in the historical document is a bounded development example (D009), not a general Portuguese tax rule or documentary confirmation of other payments. No fiscal interpretation is approved by carrying this example forward. The provider branch-change example is contextual, not a disposal or a tax classification. Original examples and details are retained in the [historical manual-corrections document](https://github.com/ajmeireles/thinknew-investments/blob/fd6335fc4a35537f5ddfeefb516748fc5c183fe6/docs/MANUAL_CORRECTIONS.md); do not copy private source documents or identifying details into the public repository. The correction service/API and generic replay of the associated structures remain incomplete.

## Qualification

Use reconciled source facts, exact Decimal values, source and FX provenance, arithmetic checks, correction lineage, tenant/portfolio boundaries and documentary references. If evidence is missing, label unknown or blocked; do not fill gaps by assumption. Only after explicit fiscal qualification may the software describe results as suitable for filing.
