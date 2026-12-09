"""Load one annual reporting period into an application's research pipeline."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from tsrp_core import DatedAmount, ScoreInputs, aligned_ratio, fundamental_score


def analyze_statement(path: Path) -> dict[str, object]:
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    amounts: dict[str, DatedAmount] = {}
    for row in rows:
        metric = row["metric"]
        if metric in amounts:
            raise ValueError(f"Duplicate metric {metric}")
        amounts[metric] = DatedAmount(
            float(row["value"]), row["period_end"], row["currency"], row["period_start"],
        )
    margin = aligned_ratio(amounts["operating_income"], amounts["revenue"])
    fcf_margin = aligned_ratio(amounts["reported_fcf"], amounts["revenue"])
    score = fundamental_score(ScoreInputs(
        sector="Industrials",
        operating_margin=margin,
        reported_fcf_margin=fcf_margin,
    ))
    return {
        "operating_margin": margin,
        "reported_fcf_margin": fcf_margin,
        "score": score["score"],
        "evidence_coverage": score["evidence_coverage"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("statement", type=Path, nargs="?", default=Path(__file__).with_name("statement.csv"))
    args = parser.parse_args()
    print(json.dumps(analyze_statement(args.statement), allow_nan=False, indent=2))
