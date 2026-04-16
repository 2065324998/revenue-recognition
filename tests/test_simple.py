"""Tests for simple single-obligation contracts.

These cover basic recognition scenarios where variable consideration,
SSP allocation, and cost revisions are not involved.
"""

import pytest
from revenue_recognition.models import (
    Contract,
    ObligationType,
    PerformanceObligation,
    PeriodData,
    RecognitionMethod,
)
from revenue_recognition.engine import process_contract


class TestSingleLicense:
    """Point-in-time recognition for a single license obligation."""

    def test_license_delivered(self):
        contract = Contract("C1", "Customer", 100000, [
            PerformanceObligation(
                "L1", "License", ObligationType.LICENSE,
                RecognitionMethod.POINT_IN_TIME,
                standalone_selling_price=100000,
            ),
        ])
        periods = [PeriodData(period=1, obligation_id="L1", delivered=True)]
        result = process_contract(contract, periods)
        lic = result.obligations[0]
        assert lic.allocated_price == pytest.approx(100000, abs=0.01)
        assert lic.entries[0].revenue == pytest.approx(100000, abs=0.01)

    def test_license_not_delivered(self):
        contract = Contract("C1", "Customer", 100000, [
            PerformanceObligation(
                "L1", "License", ObligationType.LICENSE,
                RecognitionMethod.POINT_IN_TIME,
                standalone_selling_price=100000,
            ),
        ])
        periods = [PeriodData(period=1, obligation_id="L1", delivered=False)]
        result = process_contract(contract, periods)
        lic = result.obligations[0]
        assert lic.entries[0].revenue == pytest.approx(0, abs=0.01)

    def test_license_delivered_period_2(self):
        contract = Contract("C1", "Customer", 100000, [
            PerformanceObligation(
                "L1", "License", ObligationType.LICENSE,
                RecognitionMethod.POINT_IN_TIME,
                standalone_selling_price=100000,
            ),
        ])
        periods = [
            PeriodData(period=1, obligation_id="L1", delivered=False),
            PeriodData(period=2, obligation_id="L1", delivered=True),
        ]
        result = process_contract(contract, periods)
        lic = result.obligations[0]
        assert lic.entries[0].revenue == pytest.approx(0, abs=0.01)
        assert lic.entries[1].revenue == pytest.approx(100000, abs=0.01)


class TestSingleSupport:
    """Ratable recognition for a single support obligation."""

    def test_support_quarterly(self):
        contract = Contract("C1", "Customer", 60000, [
            PerformanceObligation(
                "S1", "Support", ObligationType.SUPPORT,
                RecognitionMethod.OVER_TIME_RATABLE,
                standalone_selling_price=60000,
                service_months=12,
            ),
        ])
        periods = [
            PeriodData(period=1, obligation_id="S1", months_elapsed=3),
            PeriodData(period=2, obligation_id="S1", months_elapsed=6),
        ]
        result = process_contract(contract, periods)
        sup = result.obligations[0]
        assert sup.entries[0].revenue == pytest.approx(15000, abs=0.01)
        assert sup.entries[1].revenue == pytest.approx(15000, abs=0.01)

    def test_support_full_year(self):
        contract = Contract("C1", "Customer", 60000, [
            PerformanceObligation(
                "S1", "Support", ObligationType.SUPPORT,
                RecognitionMethod.OVER_TIME_RATABLE,
                standalone_selling_price=60000,
                service_months=12,
            ),
        ])
        periods = [
            PeriodData(period=1, obligation_id="S1", months_elapsed=6),
            PeriodData(period=2, obligation_id="S1", months_elapsed=12),
        ]
        result = process_contract(contract, periods)
        sup = result.obligations[0]
        assert sup.total_recognized == pytest.approx(60000, abs=0.01)


class TestSingleImplementation:
    """Cost-to-cost recognition for a single implementation obligation."""

    def test_impl_two_periods(self):
        contract = Contract("C1", "Customer", 100000, [
            PerformanceObligation(
                "I1", "Impl", ObligationType.IMPLEMENTATION,
                RecognitionMethod.OVER_TIME_COST,
                standalone_selling_price=100000,
                estimated_total_cost=80000,
            ),
        ])
        periods = [
            PeriodData(period=1, obligation_id="I1", costs_to_date=32000),
            PeriodData(period=2, obligation_id="I1", costs_to_date=80000),
        ]
        result = process_contract(contract, periods)
        impl = result.obligations[0]
        # Period 1: 32/80 = 40% -> $40K
        assert impl.entries[0].revenue == pytest.approx(40000, abs=0.01)
        # Period 2: 48/80 = 60% -> $60K
        assert impl.entries[1].revenue == pytest.approx(60000, abs=0.01)

    def test_impl_total(self):
        contract = Contract("C1", "Customer", 100000, [
            PerformanceObligation(
                "I1", "Impl", ObligationType.IMPLEMENTATION,
                RecognitionMethod.OVER_TIME_COST,
                standalone_selling_price=100000,
                estimated_total_cost=80000,
            ),
        ])
        periods = [
            PeriodData(period=1, obligation_id="I1", costs_to_date=40000),
            PeriodData(period=2, obligation_id="I1", costs_to_date=80000),
        ]
        result = process_contract(contract, periods)
        impl = result.obligations[0]
        assert impl.total_recognized == pytest.approx(100000, abs=0.01)

    def test_impl_three_periods(self):
        contract = Contract("C1", "Customer", 200000, [
            PerformanceObligation(
                "I1", "Impl", ObligationType.IMPLEMENTATION,
                RecognitionMethod.OVER_TIME_COST,
                standalone_selling_price=200000,
                estimated_total_cost=100000,
            ),
        ])
        periods = [
            PeriodData(period=1, obligation_id="I1", costs_to_date=25000),
            PeriodData(period=2, obligation_id="I1", costs_to_date=60000),
            PeriodData(period=3, obligation_id="I1", costs_to_date=100000),
        ]
        result = process_contract(contract, periods)
        impl = result.obligations[0]
        # 25/100=25% -> $50K, 35/100=35% -> $70K, 40/100=40% -> $80K
        assert impl.entries[0].revenue == pytest.approx(50000, abs=0.01)
        assert impl.entries[1].revenue == pytest.approx(70000, abs=0.01)
        assert impl.entries[2].revenue == pytest.approx(80000, abs=0.01)
