# TSRP Core

TSRP Core is an offline Python package for operating-business valuation and fundamental analysis. It accepts caller-supplied values and makes no data-provider requests.

## Installation

From a TSRP checkout, run `python -m pip install .` with Python 3.11–3.13. Use `python -m pip install -e .` for development. The proposed distribution name is `tsrp-core`, and the import is `tsrp_core`. The source and wheel use the same code the web API imports. The root module's documented exports are the public API.

## API

| Function | Inputs and result |
| --- | --- |
| `discounted_cash_flow` | Annual base revenue, initial growth, mature pre-debt FCF margin, discount rate, terminal growth and optional starting margin. Returns annual forecasts, enterprise value, terminal value and its share, or `None`. |
| `reverse_dcf` | Enterprise value and identical operating assumptions. Returns growth, bounds and a status of `exact`, `below_range`, `above_range` or `unavailable`. Default growth bounds are −40% to +120%. |
| `scenario_value` | DCF inputs plus cash, debt and optional other claims. Returns enterprise value and its common-equity residual. Use a currency- and scale-consistent bridge. The default assumes zero additional claims. |
| `valuation_sensitivity` | Nine cases with starting growth and margins held fixed, discount rate shifted by ±1 percentage point and terminal growth by ±0.5 points. Invalid cells have an unavailable value. The grid applies a 3–20% discount rate range and requires terminal growth of at least zero. |
| `financial_health` | A `ScoreInputs` record. Returns the financial-strength component with factors and weights for a supported sector. |
| `fundamental_score` | A `ScoreInputs` record. Returns the score-v10 evidence trace, including business quality, financial strength, coverage and one-factor-at-a-time weight sensitivity. A withheld score is `None`. |
| `DatedAmount`, `align_periods`, `aligned_ratio` | Join or divide observations whose period end, optional period start and currency match. Provide starts for duration facts, positive denominators for ratios, and resolve duplicate keys before joining. |
| `perioded_financial_value` | Value and period with a caller-supplied as-of date. Accepts up to 550 calendar days by default and excludes future periods. A period end alone cannot establish publication timing. |
| `average_equity_roe` | Parent net income with a fiscal end date, and dated parent equity values in the same currency. Uses positive ending equity and the positive prior balance whose 330–430 day gap is closest to 365 days. |
| `compute_fcf` | Operating cash flow minus absolute capex, with optional reported-FCF fallback. This subtotal can differ from pre-debt cash flow used in enterprise valuation. |
| `currency_conversion_rate`, `convert_currency` | Exact scaling for known quote subunits, and an explicit rate when major currencies differ. The rate is target major units per source major unit. Validate rate dates and freshness at the application boundary. |

Use decimal rates and a consistent scale such as millions. The standard ten-year DCF holds starting growth through year five then fades to terminal growth. It uses a Gordon terminal value and requires discount above terminal growth, a positive mature margin and a positive enterprise value. A negative common-equity residual is returned as calculated.

The six score-v10 factors use declared sector thresholds and evidence coverage, with an overall score withheld below 70% coverage or available group weight. Valuation and analyst estimates carry zero weight. Supply already comparable ratios and balances. Store data source, publication date, fiscal period and ownership scope alongside inputs. See the [full methodology](https://github.com/m1zhar/TSRP/blob/main/docs/research-methodology.md).

## Integration

Convert provider or CSV records to a consistent unit and date convention at your application's boundary. Store publication dates separately and filter on them for historical analysis before calling Core.

```python
from tsrp_core import DatedAmount, ScoreInputs, aligned_ratio, fundamental_score

period = dict(period_start="2025-01-01", period_end="2025-12-31", currency="EUR")
margin = aligned_ratio(DatedAmount(18, **period), DatedAmount(120, **period))
trace = fundamental_score(ScoreInputs(
    sector="Industrials",
    revenue_growth=0.08,
    operating_margin=margin,
    reported_fcf_margin=0.09,
    roe=0.14,
    debt_to_assets=0.35,
    cash=24,
    debt=42,
))
print(trace["score"], trace["evidence_coverage"])
```

See the [examples directory](https://github.com/m1zhar/TSRP/tree/main/examples) for executable notebooks and a CSV integration example.
