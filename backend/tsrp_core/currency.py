"""Exact quote-unit scaling and explicit, caller-supplied FX."""

from __future__ import annotations

from ._engine import fixed_quote_currency_conversion_rate, quote_currency_major_unit
from ._financial import finite_product, finite_quotient, safe_number
from .periods import _currency_code


def currency_conversion_rate(source: str, target: str, *, fx_rate: float | None = None) -> float | None:
    """Return target quote units per source quote unit.

    For different major currencies, pass target major units per source major
    unit. The caller is responsible for currency identification and FX dating.
    """
    source, target = _currency_code(source), _currency_code(target)
    if not source or not target:
        return None
    if source == target:
        return 1.0
    source_major, source_scale = quote_currency_major_unit(source)
    target_major, target_scale = quote_currency_major_unit(target)
    if source_major == target_major:
        return fixed_quote_currency_conversion_rate(source, target)
    rate = safe_number(fx_rate)
    if rate is None or rate <= 0:
        return None
    combined = finite_quotient(finite_product(source_scale, rate), target_scale)
    return combined if combined is not None and combined > 0 else None


def convert_currency(amount: float, source: str, target: str, *, fx_rate: float | None = None) -> float | None:
    """Translate a finite amount with explicit FX or an exact subunit ratio."""
    return finite_product(amount, currency_conversion_rate(source, target, fx_rate=fx_rate))
