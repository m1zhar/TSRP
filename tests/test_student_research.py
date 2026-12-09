"""Contracts for the beginner-facing demo and one-input-at-a-time valuation."""

import unittest
from unittest.mock import patch

from demo_data import DEMO_SOURCE, DEMO_TICKER
from research_service import analyze_company, analyze_scenario
from scenario_context import scenario_basis_from_company
from tsrp_core import discounted_cash_flow


class StudentResearchTests(unittest.TestCase):
    def test_demo_uses_synthetic_sources_and_a_complete_valuation(self):
        with patch("research_service._require_yahoo_access", side_effect=AssertionError), patch(
            "research_service._sec_facts", side_effect=AssertionError,
        ):
            company = analyze_company(DEMO_TICKER)["company"]
        self.assertTrue(company["is_demo"])
        self.assertEqual(company["sources"]["share_price"]["source"], DEMO_SOURCE)
        self.assertEqual(company["sources"]["historical_growth"]["source"], DEMO_SOURCE)
        self.assertEqual(company["solver_status"], "exact")
        self.assertAlmostEqual(
            company["valuation_projection"]["enterprise_value"], company["enterprise_value"], places=2,
        )
        self.assertEqual(len(company["assumption_impact"]), 3)

    def test_each_sensitivity_uses_the_same_core_model_as_its_scenario(self):
        company = analyze_company(DEMO_TICKER)["company"]
        inputs = {**company["assumptions"], "fcf_margin": 0.175}
        result = analyze_scenario(DEMO_TICKER, inputs, scenario_basis_from_company(company))
        changes = result["assumption_impact"]
        self.assertEqual(len(changes), 3)
        self.assertEqual(changes, sorted(changes, key=lambda row: abs(row["change"]), reverse=True))
        for item in changes:
            trial = {**inputs, item["field"]: inputs[item["field"]] + 0.01}
            forecast = discounted_cash_flow(
                company["revenue"], trial["starting_growth"], trial["fcf_margin"],
                trial["discount_rate"], trial["terminal_growth"], start_margin=company["unlevered_fcf_margin"],
            )
            self.assertAlmostEqual(item["change"], forecast["enterprise_value"] - result["enterprise_value"])
