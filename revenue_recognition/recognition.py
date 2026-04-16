"""Revenue recognition timing per ASC 606-10-25.

Implements point-in-time and over-time recognition methods for
individual performance obligations.
"""

from .models import (
    PerformanceObligation,
    PeriodData,
    ObligationResult,
    RevenueScheduleEntry,
)


def recognize_point_in_time(
    obligation: PerformanceObligation,
    allocated_price: float,
    periods: list[PeriodData],
) -> ObligationResult:
    """Recognize revenue at the point when control transfers."""
    result = ObligationResult(
        obligation_id=obligation.obligation_id,
        obligation_name=obligation.name,
        allocated_price=allocated_price,
    )

    cumulative = 0.0
    for period in periods:
        revenue = allocated_price if period.delivered and cumulative == 0 else 0.0
        cumulative += revenue
        result.entries.append(RevenueScheduleEntry(
            period=period.period,
            revenue=round(revenue, 2),
            cumulative_revenue=round(cumulative, 2),
            pct_complete=1.0 if cumulative > 0 else 0.0,
        ))

    result.total_recognized = round(cumulative, 2)
    return result


def recognize_over_time_cost(
    obligation: PerformanceObligation,
    allocated_price: float,
    periods: list[PeriodData],
) -> ObligationResult:
    """Recognize revenue over time using the cost-to-cost (input) method.

    Revenue is recognized based on the proportion of costs incurred
    relative to total estimated costs.
    """
    result = ObligationResult(
        obligation_id=obligation.obligation_id,
        obligation_name=obligation.name,
        allocated_price=allocated_price,
    )

    est_total = obligation.estimated_total_cost
    prev_costs = 0.0
    cumulative_revenue = 0.0

    for period in periods:
        costs_this_period = period.costs_to_date - prev_costs
        prev_costs = period.costs_to_date

        pct = costs_this_period / est_total if est_total > 0 else 0.0
        revenue = allocated_price * pct
        cumulative_revenue += revenue

        overall_pct = period.costs_to_date / est_total if est_total > 0 else 0.0

        result.entries.append(RevenueScheduleEntry(
            period=period.period,
            revenue=round(revenue, 2),
            cumulative_revenue=round(cumulative_revenue, 2),
            pct_complete=round(min(overall_pct, 1.0), 4),
        ))

    result.total_recognized = round(cumulative_revenue, 2)
    return result


def recognize_over_time_ratable(
    obligation: PerformanceObligation,
    allocated_price: float,
    periods: list[PeriodData],
) -> ObligationResult:
    """Recognize revenue ratably (straight-line) over the service period."""
    result = ObligationResult(
        obligation_id=obligation.obligation_id,
        obligation_name=obligation.name,
        allocated_price=allocated_price,
    )

    total_months = obligation.service_months
    cumulative = 0.0

    for period in periods:
        pct = period.months_elapsed / total_months if total_months > 0 else 0.0
        pct = min(pct, 1.0)

        new_cumulative = allocated_price * pct
        period_revenue = new_cumulative - cumulative
        cumulative = new_cumulative

        result.entries.append(RevenueScheduleEntry(
            period=period.period,
            revenue=round(period_revenue, 2),
            cumulative_revenue=round(cumulative, 2),
            pct_complete=round(pct, 4),
        ))

    result.total_recognized = round(cumulative, 2)
    return result
