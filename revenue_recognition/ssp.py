"""Standalone selling price allocation per ASC 606-10-32.

Allocates the total transaction price to individual performance
obligations based on their relative standalone selling prices.
"""

from .models import PerformanceObligation, SSPMethod


def allocate_transaction_price(
    transaction_price: float,
    obligations: list[PerformanceObligation],
) -> dict[str, float]:
    """Allocate the transaction price to performance obligations.

    Uses the relative standalone selling price method to distribute the
    total transaction price proportionally across all obligations.

    When an obligation's standalone selling price is not directly
    observable (ssp_method == RESIDUAL), the residual approach per
    ASC 606-10-32-34 should be applied: the residual obligation
    receives the transaction price minus the sum of observable SSPs.
    """
    total_ssp = sum(ob.standalone_selling_price for ob in obligations)

    allocations = {}
    for ob in obligations:
        ratio = ob.standalone_selling_price / total_ssp if total_ssp > 0 else 0.0
        allocations[ob.obligation_id] = round(transaction_price * ratio, 2)

    return allocations
