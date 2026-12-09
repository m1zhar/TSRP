# Data rights and provenance

| Source | Used for | Distribution decision |
| --- | --- | --- |
| Caller-supplied values | Any Core calculation | Core accepts values the caller controls. Examples and build artifacts use synthetic inputs. |
| Yahoo Finance via the unofficial `yfinance` adapter | Search, quotes, history, estimates and supplemental statements | Disabled by default. Published terms and help materials identify automated-access and redistribution restrictions. Verify written permission for this transport, datasets, audience, display, caching, exports and derived products before enabling a public feed. |
| SEC EDGAR | Company ticker mapping and annual XBRL facts | Use an identifiable, monitored User-Agent and follow SEC fair-access guidance. Hosted, per-process throttling needs a shared quota. Check rights to issuer-supplied content before packaging whole filings or exhibits. Preserve filing, tag, period and currency provenance. |
| Dated USD benchmark inputs | Estimated capital cost in the web methodology | The two dated values are attributed in source and expire under the methodology. Document the source and verify rights before packaging underlying historical series. |

Public access and a software licence answer different rights questions. A package licence covers licensed source code. Review terms for each data feed and the chain of rights for exchange data and third-party filings. Track separately what operators can retrieve, display, cache, export and redistribute.

- [Yahoo General Terms](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html)
- [Yahoo Finance data providers and display terms](https://help.yahoo.com/kb/SLN2310.html)
- [yfinance project and source licence](https://github.com/ranaroussi/yfinance)
- [SEC EDGAR API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- [SEC developer resources and fair access](https://www.sec.gov/about/developer-resources)
