"""Result types for the public calculations."""

from __future__ import annotations

from typing import Literal, TypedDict


class CashFlowRow(TypedDict):
    year: int
    revenue_growth: float
    revenue: float
    cash_flow_margin: float
    cash_flow: float
    present_value: float


class Projection(TypedDict):
    enterprise_value: float
    annual_cash_flows: list[CashFlowRow]
    terminal_value: float
    terminal_present_value: float
    terminal_value_share: float


class ReverseDCF(TypedDict):
    growth: float | None
    status: Literal["exact", "below_range", "above_range", "unavailable"]
    low: float | None
    high: float | None


class SensitivityPoint(TypedDict):
    discount_rate: float
    terminal_growth: float
    enterprise_value: float | None


class ScenarioValue(TypedDict):
    enterprise_value: float
    equity_value: float | None


class Factor(TypedDict):
    key: str
    label: str
    normalization: str
    value: float | None
    weight: float


class Subscore(TypedDict):
    score: float | None
    evidence_coverage: float
    components: list[Factor]


class ScoreGroup(TypedDict):
    key: str
    label: str
    value: float | None
    weight: float
    evidence_coverage: float
    applied_weight: float
    contribution: float | None


class WeightSensitivity(TypedDict):
    low: float
    high: float
    weight_variation: float
    kind: str


class GrowthComparison(TypedDict):
    historical_growth: float | None
    required_growth: float | None
    growth_clamped: bool


class Subscores(TypedDict):
    business_quality: Subscore | None
    financial_strength: Subscore | None


class FundamentalScore(TypedDict):
    score: float | None
    components: list[ScoreGroup]
    growth_comparison_inputs: GrowthComparison
    subscores: Subscores
    evidence_coverage: float
    minimum_evidence_coverage: float
    growth_comparison_available: bool
    weight_sensitivity: WeightSensitivity | None
