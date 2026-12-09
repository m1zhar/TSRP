"""Shared dated financial inputs and calculation helpers."""

from __future__ import annotations

import math
import re
from collections.abc import Sequence
from datetime import date, datetime

import pandas as pd

MAX_STATEMENT_AGE_DAYS = 550


def safe_number(value: object, default: float | None = None) -> float | None:
    try:
        if value is None or pd.api.types.is_bool(value) or pd.isna(value):
            return default
        result = float(value)
        return result if math.isfinite(result) else default
    except (TypeError, ValueError, OverflowError):
        return default


def finite_product(left: object, right: object) -> float | None:
    """Multiply finite numeric inputs without allowing overflow to escape."""
    left_number = safe_number(left)
    right_number = safe_number(right)
    if left_number is None or right_number is None:
        return None
    return safe_number(left_number * right_number)


def finite_quotient(numerator: object, denominator: object) -> float | None:
    """Divide finite numeric inputs only when the result is finite."""
    numerator_value = safe_number(numerator)
    denominator_value = safe_number(denominator)
    if numerator_value is None or denominator_value in (None, 0):
        return None
    return safe_number(numerator_value / denominator_value)


def perioded_financial_value(
    value: float | None,
    period: str | date | None,
    *,
    as_of: str | date | None = None,
    max_age_days: int = MAX_STATEMENT_AGE_DAYS,
) -> tuple[float | None, str | None]:
    """Return a finite value only for a verifiable, current reporting period."""
    number = safe_number(value)
    if number is None or as_of is None:
        return None, None
    if isinstance(period, str) and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", period.strip()):
        return None, None
    try:
        parsed = pd.Timestamp(period)
        if pd.isna(parsed):
            return None, None
    except (TypeError, ValueError, OverflowError):
        return None, None
    if as_of is not None:
        try:
            observed_at = pd.Timestamp(as_of)
            if pd.isna(observed_at):
                return None, None
            age_days = (observed_at.date() - parsed.date()).days
            if age_days < 0 or age_days > max_age_days:
                return None, None
        except (TypeError, ValueError, OverflowError):
            return None, None
    return number, parsed.date().isoformat()


def statement_period(value: object) -> str | None:
    """Normalize only complete, parseable statement dates to ISO calendar dates."""
    if isinstance(value, str) and not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)?",
        value.strip(),
    ):
        return None
    if not isinstance(value, (str, date, datetime)):
        return None
    try:
        parsed = pd.Timestamp(value)
        if pd.isna(parsed):
            return None
        return parsed.date().isoformat()
    except (TypeError, ValueError, OverflowError):
        return None


def perioded_record(record, *, as_of, max_age_days=MAX_STATEMENT_AGE_DAYS):
    """Return a dated record only when its value and reporting period are current."""
    if not isinstance(record, dict):
        return None
    value, period = perioded_financial_value(
        record.get("value"), record.get("period"), as_of=as_of, max_age_days=max_age_days
    )
    if value is None or period is None:
        return None
    return {**record, "value": value, "period": period}


def records_share_period(*records):
    """Whether every supplied dated record refers to the same complete period."""
    if not records or any(not isinstance(record, dict) for record in records):
        return False
    periods = [statement_period(record.get("period")) for record in records]
    return all(periods) and len(set(periods)) == 1


def valid_nonnegative_amounts(*values: object) -> bool:
    """Require finite, nonnegative amounts before balance-sheet arithmetic."""
    if not values:
        return False
    numbers = [safe_number(value) for value in values]
    return all(number is not None and number >= 0 for number in numbers)


def enterprise_value_from_components(market_cap, debt, cash):
    """Calculate EV from comparable-currency market cap, debt, and cash inputs."""
    if not valid_nonnegative_amounts(market_cap, debt, cash):
        return None
    try:
        value = math.fsum((float(market_cap), float(debt), -float(cash)))
    except (OverflowError, ValueError):
        return None
    return value if math.isfinite(value) else None


def period_aligned_ratio(numerator: object, numerator_period: object, denominator: object, denominator_period: object) -> float | None:
    """Compute a ratio only from finite values sharing one complete statement date."""
    numerator_value = safe_number(numerator)
    denominator_value = safe_number(denominator)
    left_period = statement_period(numerator_period)
    right_period = statement_period(denominator_period)
    if (
        numerator_value is None
        or denominator_value is None
        or denominator_value <= 0
        or left_period is None
        or left_period != right_period
    ):
        return None
    ratio = numerator_value / denominator_value
    return ratio if math.isfinite(ratio) else None


def sum_perioded_records(*records, as_of):
    """Sum dated statement components only when period, unit, and freshness agree."""
    current = [perioded_record(record, as_of=as_of) for record in records]
    if len(current) < 2 or any(record is None for record in current):
        return None
    if not records_share_period(*current):
        return None
    units = [record.get("unit") for record in current]
    if any(not unit for unit in units) or len(set(units)) != 1:
        return None
    values = [safe_number(record.get("value")) for record in current]
    if any(value is None for value in values):
        return None
    try:
        total = math.fsum(values)
    except (OverflowError, ValueError):
        return None
    if not math.isfinite(total):
        return None
    return {**current[-1], "value": total, "components": current}


def normalize_capex(capex):
    """Return capex as a cash outflow, regardless of provider sign convention."""
    value = safe_number(capex)
    return None if value is None else -abs(value)


def compute_fcf(operating_cash_flow: float | None, capex: float | None, reported_fcf: float | None = None) -> float | None:
    """Prefer OCF less capex; use a provider-reported value only as fallback."""
    return compute_fcf_detail(operating_cash_flow, capex, reported_fcf)[0]


def compute_fcf_detail(operating_cash_flow, capex, reported_fcf=None):
    """Return FCF and its actual method so provenance cannot overstate inputs."""
    operating = safe_number(operating_cash_flow)
    spending = normalize_capex(capex)
    if operating is not None and spending is not None:
        calculated = operating + spending
        if math.isfinite(calculated):
            return calculated, "calculated: operating cash flow less capital spending"
        return None, None
    reported = safe_number(reported_fcf)
    if reported is not None:
        return reported, "provider-reported free cash flow; OCF or capex unavailable"
    return None, None


def average_equity_roe(
    net_income: float | None,
    income_period: date | str | None,
    equity_observations: Sequence[tuple[date | str, float | None]],
) -> float | None:
    """Calculate annual ROE using comparable positive opening and closing equity."""
    income = safe_number(net_income)
    period_end = statement_period(income_period)
    if income is None or period_end is None:
        return None
    end = date.fromisoformat(period_end)
    dated = []
    for period, value in equity_observations:
        period_end = statement_period(period)
        amount = safe_number(value)
        if period_end is not None and amount is not None:
            dated.append((date.fromisoformat(period_end), amount))
    current = next((value for day, value in dated if day == end), None)
    candidates = [(day, value) for day, value in dated if 330 <= (end - day).days <= 430]
    if current is None or current <= 0 or not candidates:
        return None
    prior = min(candidates, key=lambda item: abs((end - item[0]).days - 365))[1]
    if prior <= 0:
        return None
    average = (current + prior) / 2
    if not math.isfinite(average) or average <= 0:
        return None
    return safe_number(income / average)
