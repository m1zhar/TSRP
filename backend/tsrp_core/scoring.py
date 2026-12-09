"""Fundamental assessment using TSRP's documented sector policy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import cast

from ._engine import business_quality_detail, financial_strength_detail, supported_score_breakdown
from ._financial import safe_number
from ._methodology import get_sector_model, has_sector_calibration
from ._types import FundamentalScore, Subscore


@dataclass(frozen=True)
class ScoreInputs:
    """Comparable historical ratios and balance components for one issuer."""

    sector: str
    revenue_growth: float | None = None
    operating_margin: float | None = None
    reported_fcf_margin: float | None = None
    roe: float | None = None
    debt_to_assets: float | None = None
    cash: float | None = None
    debt: float | None = None


def financial_health(inputs: ScoreInputs) -> Subscore | None:
    """Assess leverage, reported FCF and liquidity with factor-level evidence."""
    if not has_sector_calibration(inputs.sector):
        return None
    return cast(Subscore, financial_strength_detail(
        safe_number(inputs.cash),
        safe_number(inputs.debt),
        None,
        safe_number(inputs.reported_fcf_margin),
        safe_number(inputs.debt_to_assets),
        get_sector_model(inputs.sector),
    ))


def fundamental_score(inputs: ScoreInputs) -> FundamentalScore:
    """Return the score-v10 trace, including factor weights and coverage."""
    business = None
    if has_sector_calibration(inputs.sector):
        business = business_quality_detail(
            safe_number(inputs.revenue_growth), None, safe_number(inputs.operating_margin),
            None, safe_number(inputs.roe), None, get_sector_model(inputs.sector),
        )
    return cast(FundamentalScore, supported_score_breakdown(business, financial_health(inputs), None, None))
