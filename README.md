# The Saleh Research Project

TSRP is an equity research workspace and Python library for inspecting company fundamentals, estimating the growth implied by an enterprise value, and testing valuation assumptions. The web app tracks data provenance. TSRP Core works offline with financial inputs you supply.

## Try TSRP Core

Use Python 3.11–3.13. Install from a checkout during the release review.

```bash
git clone https://github.com/m1zhar/TSRP.git
cd TSRP
python -m venv .venv
source .venv/bin/activate
python -m pip install .
```

```python
from tsrp_core import discounted_cash_flow, reverse_dcf

assumptions = dict(revenue=100.0, fcf_margin=0.15,
                   discount_rate=0.10, terminal_growth=0.02)
projection = discounted_cash_flow(growth=0.08, **assumptions)
assert projection is not None
implied = reverse_dcf(enterprise_value=projection["enterprise_value"], **assumptions)
print(round(projection["enterprise_value"], 2), implied["status"], implied["growth"])
```

- [Core API, assumptions and integration](docs/core.md)
- [Valuation and financial-statement notebooks](examples/README.md)
- [Financial methodology](docs/research-methodology.md)

## Web application

The [hosted workspace](https://thesrp.vercel.app/) covers TSRP Score, Expectations vs Reality, Valuation, Catalysts & Risks, and What Changed? Live coverage depends on the operator's provider configuration and permissions.

The Next.js UI calls the Python ASGI API in `backend/api`. The backend handles provider requests, freshness, validation and provenance. The application and package share calculations under `backend/tsrp_core`. The standalone distribution requires pandas for financial date and scalar handling.

- [Web app setup, development and deployment](docs/web-app.md)
- [Data-provider rights](docs/data-rights.md)
- [Operational checks](docs/release-runbook.md)
- [Core build and release procedure](docs/core-release.md)

## Contribute

Start with the [contribution guide](CONTRIBUTING.md) and [roadmap](docs/roadmap.md). Use synthetic or explicitly redistributable fixtures. Report security issues through the [security policy](SECURITY.md) and follow the [code of conduct](CODE_OF_CONDUCT.md).

TSRP is research and educational software. Model outputs depend on input assumptions and available evidence. The [MIT licence proposal](docs/licence-proposal.md) is pending owner and provenance review.
