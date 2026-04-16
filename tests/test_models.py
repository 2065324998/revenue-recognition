"""Tests for ASC 606 data models."""

import pytest
from revenue_recognition.models import (
    Contract,
    ContractResult,
    ObligationResult,
    ObligationType,
    PerformanceObligation,
    PeriodData,
    RecognitionMethod,
    RevenueScheduleEntry,
    SSPMethod,
    VariableConsideration,
)


class TestPerformanceObligation:
    def test_create_license(self):
        ob = PerformanceObligation(
            "L1", "License", ObligationType.LICENSE,
            RecognitionMethod.POINT_IN_TIME,
            standalone_selling_price=100000,
        )
        assert ob.obligation_id == "L1"
        assert ob.obligation_type == ObligationType.LICENSE
        assert ob.ssp_method == SSPMethod.OBSERVABLE

    def test_create_implementation(self):
        ob = PerformanceObligation(
            "I1", "Impl", ObligationType.IMPLEMENTATION,
            RecognitionMethod.OVER_TIME_COST,
            standalone_selling_price=50000,
            ssp_method=SSPMethod.RESIDUAL,
            estimated_total_cost=40000,
        )
        assert ob.ssp_method == SSPMethod.RESIDUAL
        assert ob.estimated_total_cost == 40000

    def test_create_support(self):
        ob = PerformanceObligation(
            "S1", "Support", ObligationType.SUPPORT,
            RecognitionMethod.OVER_TIME_RATABLE,
            standalone_selling_price=30000,
            service_months=12,
        )
        assert ob.service_months == 12

    def test_default_cost(self):
        ob = PerformanceObligation(
            "L1", "License", ObligationType.LICENSE,
            RecognitionMethod.POINT_IN_TIME,
            standalone_selling_price=100000,
        )
        assert ob.estimated_total_cost == 0.0

    def test_default_service_months(self):
        ob = PerformanceObligation(
            "L1", "License", ObligationType.LICENSE,
            RecognitionMethod.POINT_IN_TIME,
            standalone_selling_price=100000,
        )
        assert ob.service_months == 0


class TestContract:
    def test_create_contract(self):
        ob = PerformanceObligation(
            "L1", "License", ObligationType.LICENSE,
            RecognitionMethod.POINT_IN_TIME,
            standalone_selling_price=100000,
        )
        contract = Contract("C1", "Acme", 100000, [ob])
        assert contract.contract_id == "C1"
        assert contract.customer == "Acme"
        assert len(contract.obligations) == 1

    def test_contract_with_vc(self):
        ob = PerformanceObligation(
            "L1", "License", ObligationType.LICENSE,
            RecognitionMethod.POINT_IN_TIME,
            standalone_selling_price=100000,
        )
        vc = VariableConsideration("Bonus", [(0.5, 0), (0.5, 10000)])
        contract = Contract("C1", "Acme", 100000, [ob], [vc])
        assert len(contract.variable_considerations) == 1

    def test_empty_vc_list(self):
        ob = PerformanceObligation(
            "L1", "License", ObligationType.LICENSE,
            RecognitionMethod.POINT_IN_TIME,
            standalone_selling_price=100000,
        )
        contract = Contract("C1", "Acme", 100000, [ob])
        assert contract.variable_considerations == []


class TestVariableConsideration:
    def test_create_vc(self):
        vc = VariableConsideration(
            "Performance bonus",
            [(0.3, 0), (0.7, 100000)],
        )
        assert vc.constraint_threshold == 0.75
        assert len(vc.outcomes) == 2

    def test_custom_threshold(self):
        vc = VariableConsideration(
            "Milestone", [(0.5, 50000)],
            constraint_threshold=0.80,
        )
        assert vc.constraint_threshold == 0.80


class TestRevenueScheduleEntry:
    def test_create_entry(self):
        entry = RevenueScheduleEntry(
            period=1, revenue=50000,
            cumulative_revenue=50000, pct_complete=0.5,
        )
        assert entry.revenue == 50000
        assert entry.pct_complete == 0.5


class TestObligationResult:
    def test_create_result(self):
        result = ObligationResult(
            obligation_id="L1",
            obligation_name="License",
            allocated_price=100000,
        )
        assert result.entries == []
        assert result.total_recognized == 0.0


class TestContractResult:
    def test_create_result(self):
        result = ContractResult(
            contract_id="C1",
            transaction_price_total=100000,
        )
        assert result.contract_id == "C1"
        assert result.obligations == []
