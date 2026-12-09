"""Independent arithmetic and offline integration tests for the public package."""

import math
import unittest
from datetime import date

from tsrp_core import (
    DatedAmount,
    ScoreInputs,
    align_periods,
    aligned_ratio,
    average_equity_roe,
    compute_fcf,
    convert_currency,
    currency_conversion_rate,
    discounted_cash_flow,
    financial_health,
    fundamental_score,
    perioded_financial_value,
    reverse_dcf,
    scenario_value,
    valuation_sensitivity,
)


class ValuationTests(unittest.TestCase):
    def test_constant_perpetuity_reconciles(self) -> None:
        result = discounted_cash_flow(100, 0, .1, .1, 0)
        assert result is not None
        self.assertAlmostEqual(result["enterprise_value"], 100)
        self.assertEqual(len(result["annual_cash_flows"]), 10)
        self.assertAlmostEqual(result["annual_cash_flows"][0]["present_value"], 10 / 1.1)
        self.assertAlmostEqual(result["terminal_present_value"], 100 / 1.1**10)
        self.assertAlmostEqual(result["terminal_value_share"], 1 / 1.1**10)

    def test_reverse_solver_distinguishes_result_and_range(self) -> None:
        result = reverse_dcf(100, 100, .1, .1, 0)
        self.assertEqual(result["status"], "exact")
        self.assertAlmostEqual(result["growth"], 0)
        self.assertEqual(reverse_dcf(1, 100, .1, .1, 0)["status"], "below_range")
        self.assertEqual(reverse_dcf(1e8, 100, .1, .1, 0)["status"], "above_range")
        self.assertEqual(reverse_dcf(100, 100, .1, .1, .1)["status"], "unavailable")

    def test_scenario_bridge_preserves_negative_common_equity(self) -> None:
        result = scenario_value(100, 0, .1, .1, 0, cash=10, debt=120, other_claims=5)
        assert result is not None
        self.assertAlmostEqual(result["equity_value"], -15)
        self.assertIsNone(scenario_value(100, 0, .1, .1, 0, cash=0, debt=-1))
        self.assertIsNone(scenario_value(100, 0, .1, .1, 0, cash=True, debt=0))

    def test_negative_start_margin_and_sensitivity(self) -> None:
        projection = discounted_cash_flow(100, .12, .18, .10, .02, start_margin=-.05)
        cells = valuation_sensitivity(100, .12, .18, .10, .02, start_margin=-.05)
        assert projection is not None
        self.assertLess(projection["annual_cash_flows"][0]["cash_flow"], 0)
        self.assertEqual(len(cells), 9)
        self.assertEqual(cells[4]["enterprise_value"], projection["enterprise_value"])
        self.assertLess(cells[7]["enterprise_value"], cells[1]["enterprise_value"])
        self.assertIsNone(valuation_sensitivity(100, 0, .1, .03, 0)[0]["enterprise_value"])
        self.assertEqual(valuation_sensitivity(100, 0, .1, math.nan, 0), [])


class AlignmentTests(unittest.TestCase):
    def test_matches_both_dates_and_units(self) -> None:
        revenue = DatedAmount(120, date(2025, 12, 31), "eur", "2025-01-01")
        profit = DatedAmount(18, "2025-12-31", "EUR", "2025-01-01")
        quarter = DatedAmount(6, "2025-12-31", "EUR", "2025-10-01")
        mixed = DatedAmount(6, "2025-12-31", "USD", "2025-01-01")
        malformed = DatedAmount(6, "2025-12-31", "EUR", "2026-01-01")
        self.assertEqual(align_periods([quarter, mixed, profit, malformed], [revenue]), [(profit, revenue)])
        self.assertEqual(aligned_ratio(profit, revenue), .15)
        self.assertIsNone(aligned_ratio(quarter, revenue))
        self.assertIsNone(aligned_ratio(mixed, revenue))
        self.assertIsNone(aligned_ratio(profit, DatedAmount(0, "2025-12-31", "EUR", "2025-01-01")))
        with self.assertRaises(ValueError):
            align_periods([revenue, revenue], [profit])

    def test_as_of_and_annual_equity_with_invalid_labels(self) -> None:
        self.assertEqual(perioded_financial_value(10, "2025-12-31", as_of="2026-01-01"), (10, "2025-12-31"))
        self.assertEqual(perioded_financial_value(10, "2025-12-31", as_of="2025-12-30"), (None, None))
        self.assertEqual(perioded_financial_value(10, "2025-12-31", as_of="2027-12-30"), (None, None))
        equity = [("2025-12-31", 120), ("NaT", 10_000), ("2024-12-31", 80)]
        self.assertAlmostEqual(average_equity_roe(20, "2025-12-31", equity), .20)
        self.assertIsNone(average_equity_roe(20, "2025-12-31", equity[:2]))
        self.assertEqual(compute_fcf(40, -25), 15)
        self.assertEqual(compute_fcf(None, 25, -5), -5)

    def test_currency_direction_and_subunit_conversion(self) -> None:
        self.assertEqual(convert_currency(100, "GBp", "GBP"), 1)
        self.assertEqual(convert_currency(2, "GBP", "GBX"), 200)
        self.assertAlmostEqual(convert_currency(150, "GBp", "USD", fx_rate=1.25), 1.875)
        self.assertAlmostEqual(convert_currency(1.875, "USD", "GBp", fx_rate=.8), 150)
        self.assertIsNone(currency_conversion_rate("USD", "EUR"))
        self.assertIsNone(currency_conversion_rate("USD", "EUR", fx_rate=-1))
        self.assertIsNone(currency_conversion_rate("USD", "XXX", fx_rate=1))
        self.assertIsNone(convert_currency(math.inf, "USD", "USD"))


class ScoringTests(unittest.TestCase):
    def test_documented_technology_weights_and_thresholds(self) -> None:
        facts = ScoreInputs(
            sector="Technology", revenue_growth=.10, operating_margin=.15, roe=.125,
            cash=20, debt=40, debt_to_assets=.40, reported_fcf_margin=.11,
        )
        expected_health = (67.5 + 50 + 50) / 3
        health = financial_health(facts)
        trace = fundamental_score(facts)
        assert health is not None
        self.assertAlmostEqual(health["score"], expected_health)
        self.assertAlmostEqual(trace["score"], ((75 + 50 + 50) / 3 + expected_health) / 2)
        self.assertAlmostEqual(trace["evidence_coverage"], 1)
        self.assertEqual(trace["subscores"]["financial_strength"], health)

    def test_incomplete_and_uncalibrated_scores_remain_missing(self) -> None:
        self.assertIsNone(fundamental_score(ScoreInputs("Technology", revenue_growth=.2))["score"])
        self.assertIsNone(financial_health(ScoreInputs("Financial Services", cash=20, debt=0)))
