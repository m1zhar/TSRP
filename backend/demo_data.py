"""Synthetic annual statements and quotes for the built-in company example."""

from datetime import date, datetime, timedelta

import pandas as pd


DEMO_TICKER = "TSRP-DEMO"
DEMO_SOURCE = "Synthetic demo data"
DEMO_DISCOUNT_RATE = 0.10


def example_company_data(now: datetime) -> dict:
    """Supply complete sample statements without making any provider requests."""
    years = [date(now.year - offset, 12, 31) for offset in range(1, 5)]
    revenues = [120, 110, 102, 94]

    def statements(rows):
        return pd.DataFrame(
            {day.isoformat(): [values[index] * 1_000_000 for values in rows.values()]
             for index, day in enumerate(years)},
            index=list(rows),
        )

    return {
        "info": {
            "symbol": DEMO_TICKER, "quoteType": "EQUITY",
            "longName": "Northstar Equipment (demo)", "fullExchangeName": "Fictional listing",
            "sector": "Industrials", "industry": "Equipment manufacturing",
            "currency": "USD", "financialCurrency": "USD", "regularMarketTime": now.timestamp(),
            "currentPrice": 28, "previousClose": 27.5, "marketCap": 280_000_000,
            "sharesOutstanding": 10_000_000,
        },
        "financials": statements({
            "Total Revenue": revenues, "Gross Profit": [46, 41, 38, 34],
            "Operating Income": [26, 22, 21, 19], "Pretax Income": [25, 21, 20, 18],
            "Tax Provision": [6, 5, 5, 4], "Net Income": [19, 16, 15, 14],
            "Net Income Common Stockholders": [19, 16, 15, 14],
            "EBITDA": [34, 30, 28, 26], "Interest Expense": [2, 2, 2, 2],
        }),
        "balance": statements({
            "Cash And Cash Equivalents": [18, 16, 15, 12], "Total Debt": [42, 40, 40, 39],
            "Total Assets": [140, 132, 122, 114], "Stockholders Equity": [76, 69, 62, 56],
        }),
        "cashflow": statements({
            "Operating Cash Flow": [24, 21, 20, 18], "Capital Expenditure": [-13, -12, -11, -11],
            "Depreciation And Amortization": [8, 8, 7, 7], "Change In Working Capital": [-1.5, -1, -1, -1],
        }),
        "history": pd.DataFrame(
            {"Close": [25.0, 25.8, 27.5, 28.0], "Volume": [100_000, 98_000, 110_000, 115_000]},
            index=[now.date() - timedelta(days=days) for days in (9, 6, 3, 0)],
        ),
        "sec": (None, {"kind": "unavailable", "label": "Demo uses fictional statements"}),
    }
