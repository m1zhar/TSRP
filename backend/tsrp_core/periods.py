"""Period and reporting-unit alignment for user-supplied data."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

from ._engine import normalize_market_currency
from ._financial import period_aligned_ratio, safe_number, statement_period

PeriodKey = tuple[str, str, str]


def _currency_code(code: str) -> str:
    """Accept three-letter major codes and the engine's exact quote subunits."""
    code = normalize_market_currency(code)
    return code if re.fullmatch(r"[A-Z]{3}|GBp|ZAc", code) and code != "XXX" else ""


@dataclass(frozen=True)
class DatedAmount:
    """A dated monetary observation; provide a start date for duration facts."""

    value: float
    period_end: date | str
    currency: str
    period_start: date | str | None = None

    def _key(self) -> PeriodKey | None:
        end = statement_period(self.period_end)
        start = statement_period(self.period_start) if self.period_start is not None else ""
        code = _currency_code(self.currency)
        if not end or start is None or start >= end or not code or safe_number(self.value) is None:
            return None
        return end, start, code


def align_periods(
    left: Iterable[DatedAmount], right: Iterable[DatedAmount],
) -> list[tuple[DatedAmount, DatedAmount]]:
    """Inner-join valid observations by both dates and currency, newest first.

    Duplicate valid keys raise ValueError so the caller can resolve restatements.
    """
    def index(observations: Iterable[DatedAmount]) -> dict[PeriodKey, DatedAmount]:
        indexed: dict[PeriodKey, DatedAmount] = {}
        for observation in observations:
            key = observation._key()
            if key is not None:
                if key in indexed:
                    raise ValueError(f"Duplicate dated amount: {key}")
                indexed[key] = observation
        return indexed

    left_index, right_index = index(left), index(right)
    return [
        (left_index[key], right_index[key])
        for key in sorted(left_index.keys() & right_index.keys(), reverse=True)
    ]


def aligned_ratio(numerator: DatedAmount, denominator: DatedAmount) -> float | None:
    """Divide equal-period, equal-unit observations with a positive denominator."""
    period = numerator._key()
    if period is None or period != denominator._key():
        return None
    return period_aligned_ratio(numerator.value, period[0], denominator.value, period[0])
