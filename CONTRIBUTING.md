# Contributing to TSRP

Start with the [roadmap](docs/roadmap.md) or open an issue describing the research problem. For methodology changes, include an example with expected results, units, periods, ownership scope and a derivation or source.

## Develop locally

Use Python 3.12 for the web backend, Node.js 22, pnpm 11.19 and uv for the service lock. Core supports Python 3.11–3.13. Follow the [web app guide](docs/web-app.md) to start both services.

```bash
(cd backend && uv sync --locked --no-install-project)
PYTHONPATH=backend backend/.venv/bin/python -W error::DeprecationWarning -m unittest -q
(cd frontend && pnpm install --frozen-lockfile && pnpm lint && pnpm typecheck && pnpm test:node)
```

- Keep math in `backend/tsrp_core`. Put provider adapters, credentials and provenance in the app.
- Preserve past outputs unless the change fixes a documented error and has a targeted regression. Mark score, API-schema or model-version changes explicitly.
- Keep environment values local. When adding a dependency, identify its licence and include lockfile changes where required.
- Link your issue and describe checks run in the pull request. Read [SECURITY.md](SECURITY.md) for private vulnerability reporting.

The [licence proposal](docs/licence-proposal.md) describes the approval and ownership review for future releases.
