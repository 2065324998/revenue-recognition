"""ASC 606 revenue recognition engine.

Processes contracts through the five-step revenue recognition model
defined in ASC 606.
"""

from .models import (
    Contract,
    ContractResult,
    PeriodData,
    RecognitionMethod,
)
from .variable_consideration import calculate_total_variable_consideration
from .ssp import allocate_transaction_price
from .recognition import (
    recognize_point_in_time,
    recognize_over_time_cost,
    recognize_over_time_ratable,
)


def process_contract(
    contract: Contract,
    period_data: list[PeriodData],
) -> ContractResult:
    """Process a contract through the ASC 606 five-step model.

    1. Identify the contract (given)
    2. Identify performance obligations (given)
    3. Determine the transaction price (fixed + variable consideration)
    4. Allocate transaction price to performance obligations
    5. Recognize revenue as/when obligations are satisfied
    """
    # Step 3: Determine transaction price
    total_vc = calculate_total_variable_consideration(
        contract.variable_considerations
    )
    transaction_price = contract.transaction_price + total_vc

    # Step 4: Allocate to obligations
    allocations = allocate_transaction_price(
        transaction_price, contract.obligations
    )

    # Step 5: Recognize revenue
    result = ContractResult(
        contract_id=contract.contract_id,
        transaction_price_total=round(transaction_price, 2),
    )

    for obligation in contract.obligations:
        allocated = allocations[obligation.obligation_id]

        ob_periods = sorted(
            [p for p in period_data if p.obligation_id == obligation.obligation_id],
            key=lambda p: p.period,
        )

        if obligation.recognition_method == RecognitionMethod.POINT_IN_TIME:
            ob_result = recognize_point_in_time(obligation, allocated, ob_periods)
        elif obligation.recognition_method == RecognitionMethod.OVER_TIME_COST:
            ob_result = recognize_over_time_cost(obligation, allocated, ob_periods)
        elif obligation.recognition_method == RecognitionMethod.OVER_TIME_RATABLE:
            ob_result = recognize_over_time_ratable(obligation, allocated, ob_periods)
        else:
            raise ValueError(
                f"Unknown recognition method: {obligation.recognition_method}"
            )

        result.obligations.append(ob_result)

    return result
