"""Variable consideration estimation per ASC 606-10-32.

Handles the estimation and inclusion of variable consideration
components in the transaction price.
"""


def estimate_variable_consideration(
    outcomes: list[tuple[float, float]],
) -> float:
    """Estimate variable consideration using the expected value method.

    Computes the probability-weighted sum of possible outcome amounts.
    """
    return sum(prob * amount for prob, amount in outcomes)


def calculate_total_variable_consideration(
    variable_considerations,
) -> float:
    """Calculate total variable consideration for a contract.

    Estimates each variable consideration component and returns the
    aggregate amount to include in the transaction price.

    Per ASC 606-10-32-11, variable consideration should be constrained
    to amounts where it is probable that a significant reversal of
    cumulative revenue recognized will not occur.
    """
    total = 0.0
    for vc in variable_considerations:
        estimated = estimate_variable_consideration(vc.outcomes)
        total += estimated
    return total
