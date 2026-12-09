# Examples

Install TSRP Core from the repository root with `python -m pip install .`. To open notebooks interactively, install JupyterLab in that environment and run `python -m jupyterlab examples`.

| Example | Exercise |
| --- | --- |
| [Valuation notebook](valuation.ipynb) | Reconcile cash flows and terminal value, solve implied growth, and inspect rate/growth sensitivity on a synthetic issuer. |
| [Fundamentals notebook](fundamentals.ipynb) | Compare financial periods, exclude a mismatched quarter, calculate margins and leverage, and trace score coverage. |
| [CSV integration](statement_csv.py) | Validate a dated CSV statement, align its ratios, and serialize a research result for an application. Run `python examples/statement_csv.py [path-to-csv]`. |

All examples work offline with self-contained synthetic inputs. The Core workflow executes both notebooks with the built wheel.
