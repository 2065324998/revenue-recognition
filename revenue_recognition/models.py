"""Data models for ASC 606 revenue recognition."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ObligationType(Enum):
    LICENSE = "license"
    IMPLEMENTATION = "implementation"
    SUPPORT = "support"
    TRAINING = "training"


class RecognitionMethod(Enum):
    POINT_IN_TIME = "point_in_time"
    OVER_TIME_COST = "over_time_cost"
    OVER_TIME_RATABLE = "over_time_ratable"


class SSPMethod(Enum):
    OBSERVABLE = "observable"
    RESIDUAL = "residual"


@dataclass
class VariableConsideration:
    description: str
    outcomes: list[tuple[float, float]]
    constraint_threshold: float = 0.75


@dataclass
class PerformanceObligation:
    obligation_id: str
    name: str
    obligation_type: ObligationType
    recognition_method: RecognitionMethod
    standalone_selling_price: float
    ssp_method: SSPMethod = SSPMethod.OBSERVABLE
    estimated_total_cost: float = 0.0
    service_months: int = 0


@dataclass
class Contract:
    contract_id: str
    customer: str
    transaction_price: float
    obligations: list[PerformanceObligation]
    variable_considerations: list[VariableConsideration] = field(
        default_factory=list
    )


@dataclass
class PeriodData:
    period: int
    obligation_id: str
    delivered: bool = False
    costs_to_date: float = 0.0
    revised_total_cost: Optional[float] = None
    months_elapsed: int = 0


@dataclass
class RevenueScheduleEntry:
    period: int
    revenue: float
    cumulative_revenue: float
    pct_complete: float = 0.0


@dataclass
class ObligationResult:
    obligation_id: str
    obligation_name: str
    allocated_price: float
    entries: list[RevenueScheduleEntry] = field(default_factory=list)
    total_recognized: float = 0.0


@dataclass
class ContractResult:
    contract_id: str
    transaction_price_total: float
    obligations: list[ObligationResult] = field(default_factory=list)
