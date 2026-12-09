"""Value an operating business from caller-supplied annual assumptions."""

from __future__ import annotations

from typing import cast

from ._engine import (
    FADE_START_YEAR,
    FORECAST_YEARS,
    SOLVER_HIGH,
    SOLVER_LOW,
    dcf_projection,
    solve_required_growth_detail,
)
from ._financial import safe_number, valid_nonnegative_amounts
from ._types import Projection, ReverseDCF, ScenarioValue, SensitivityPoint


def discounted_cash_flow(
    revenue: float,
    growth: float,
    fcf_margin: float,
    discount_rate: float,
    terminal_growth: float,
    *,
    years: int = FORECAST_YEARS,
    fade_start: int = FADE_START_YEAR,
    start_margin: float | None = None,
) -> Projection | None:
    """Return a year-end cash-flow ledger and enterprise value in revenue units.

    Use decimal rates and a mature pre-debt cash-flow margin above zero.
    A negative initial margin is permitted. Undefined values return None.
    """
    return cast(Projection | None, dcf_projection(
        revenue, growth, fcf_margin, discount_rate, terminal_growth,
        years, fade_start, start_margin,
    ))


def reverse_dcf(
    enterprise_value: float,
    revenue: float,
    fcf_margin: float,
    discount_rate: float,
    terminal_growth: float,
    *,
    years: int = FORECAST_YEARS,
    fade_start: int = FADE_START_YEAR,
    start_margin: float | None = None,
    low: float = SOLVER_LOW,
    high: float = SOLVER_HIGH,
) -> ReverseDCF:
    """Infer starting growth within [low, high] with an explicit solver status."""
    return cast(ReverseDCF, solve_required_growth_detail(
        enterprise_value, revenue, fcf_margin, discount_rate, terminal_growth,
        years, fade_start, start_margin, low, high,
    ))


def valuation_sensitivity(
    revenue: float,
    growth: float,
    fcf_margin: float,
    discount_rate: float,
    terminal_growth: float,
    *,
    start_margin: float | None = None,
) -> list[SensitivityPoint]:
    """Return nine cases in discount-then-growth order using the app's rate policy."""
    discount = safe_number(discount_rate)
    terminal_base = safe_number(terminal_growth)
    if discount is None or terminal_base is None:
        return []
    cells: list[SensitivityPoint] = []
    for rate_delta in (-0.01, 0, 0.01):
        for growth_delta in (-0.005, 0, 0.005):
            rate = discount + rate_delta
            terminal = terminal_base + growth_delta
            projection = None
            if terminal >= 0 and 0.03 <= rate <= 0.20:
                projection = discounted_cash_flow(
                    revenue, growth, fcf_margin, rate, terminal, start_margin=start_margin,
                )
            cells.append({
                "discount_rate": rate,
                "terminal_growth": terminal,
                "enterprise_value": projection["enterprise_value"] if projection is not None else None,
            })
    return cells


def scenario_value(
    revenue: float,
    growth: float,
    fcf_margin: float,
    discount_rate: float,
    terminal_growth: float,
    *,
    cash: float,
    debt: float,
    other_claims: float = 0.0,
    start_margin: float | None = None,
) -> ScenarioValue | None:
    """Revalue a scenario and bridge to common equity in the same currency and scale."""
    if not valid_nonnegative_amounts(cash, debt, other_claims):
        return None
    projection = discounted_cash_flow(
        revenue, growth, fcf_margin, discount_rate, terminal_growth, start_margin=start_margin,
    )
    if projection is None:
        return None
    enterprise_value = projection["enterprise_value"]
    equity_value = safe_number(enterprise_value - float(debt) - float(other_claims) + float(cash))
    return {"enterprise_value": enterprise_value, "equity_value": equity_value}
