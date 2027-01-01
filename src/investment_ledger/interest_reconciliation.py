"""Account-scoped interest reconciliation; never mutate source facts."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP, localcontext


@dataclass(frozen=True)
class InterestPolicy:
    account_id: str
    effective_from: date
    withholding_rate: Decimal


def reconcile_interest(event, *, account_id: str, policy: InterestPolicy):
    """Return derived EUR amounts separately from the normalized source event."""
    if not account_id or account_id != policy.account_id:
        raise ValueError("Interest policy account mismatch")
    if event.get("event_type") != "INTEREST" or event.get("currency") != "EUR":
        raise ValueError("Only EUR interest is supported")
    if event.get("source_withholding_amount") is not None:
        raise ValueError("Explicit documentary withholding requires separate reconciliation")
    rate = policy.withholding_rate
    net = event.get("net_amount")
    if not isinstance(rate, Decimal) or not rate.is_finite() or not 0 <= rate < 1:
        raise ValueError("Invalid withholding rate")
    if not isinstance(net, Decimal) or not net.is_finite() or net < 0:
        raise ValueError("Invalid credited amount")
    payment_date = date.fromisoformat(event["date"])
    with localcontext() as context:
        context.prec = 50
        if net != net.quantize(Decimal("0.01")):
            raise ValueError("Only cent-denominated credited amounts are supported")
        applied_rate = rate if payment_date >= policy.effective_from else Decimal(0)
        gross = (net / (1 - applied_rate)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        withholding = gross - net
    return {
        "credited_amount": net,
        "estimated_gross_amount": gross,
        "estimated_domestic_withholding": withholding,
        "withholding_rate": applied_rate,
        "status": "DERIVED_FROM_ACCOUNT_POLICY",
    }
