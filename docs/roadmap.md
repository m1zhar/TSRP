# Development roadmap

| Milestone | Evidence of completion |
| --- | --- |
| Review the first Core release | Independent arithmetic and app parity checks pass. Both distribution formats install and the notebooks execute against the built wheel. |
| Publish an approved alpha | Ownership and distribution rights are documented, the licence is approved, and an owner-reviewed trusted release is published. |
| Validate independent usage | An instructor or student runs the lessons, a researcher runs a point-in-time evaluation, and an application developer integrates Core without the web backend. Record outcomes with permission. |
| Improve coverage and maintainability | Add properly dated statement adapters, evaluate score robustness by sector and document compatibility for the public API. |

## Good first issues

- **Add a 53-week fiscal-calendar fixture.** Extend the alignment example with a 53-week reporting period, a quarter that shares its end date, and an independently calculated ratio.
- **Document a second currency integration.** Add a synthetic import example for a second currency with a dated explicit FX rate. Include expected units and run it without app dependencies.
- **Document turnaround sensitivity.** Use negative starting FCF, identify the first positive forecast year and reconcile the present-value subtotal to enterprise value.

## Help wanted

- **Design a point-in-time filing adapter.** Make filing and restatement selection explicit at a caller-supplied as-of date. Use a synthetic case in which a later restatement would otherwise leak into a backtest.
- **Evaluate industry robustness.** Compare score-v10 evidence coverage across industry groups on a rights-cleared dataset. Report missing evidence, outliers, and how the evaluation was conducted.
- **Integrate a rights-cleared market data provider.** Define freshness and provenance contracts, decide which fields can reach the public UI and exports, and use synthetic failure-path fixtures.
