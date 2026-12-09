# Repository audit

Baseline: default branch commit [ddad4e6](https://github.com/m1zhar/TSRP/commit/ddad4e68583bd47bb040ad2ca9b7a88c7288fda9), reviewed 9 December 2026.

| Area | Baseline | Draft PR |
| --- | --- | --- |
| Architecture | Next.js 16 and TypeScript frontend. Python 3.12 ASGI Vercel service. Hosted workspace uses provider-backed research. | Installable Core within the Python service directory so the service and wheel use shared calculations. Provider networking and provenance stay with the app. |
| Financial policy | Score-v10, DCF and reverse DCF, aligned reporting periods, quote-unit scaling, signed scenarios and extensive tests. | Public inputs and typed outputs, shared sensitivity and scenario calculations, explicit offline FX and period alignment, and independent arithmetic tests. |
| Engineering | Locked app dependencies, Dependabot, Python and TypeScript tests, dependency scans, and production smoke checks. Baseline GitHub Quality run 41826731321 succeeded. | Dedicated package matrix with linting and type checks, reproducible wheel and source artifact build, clean install and notebooks, and redacted Gitleaks history scanning. Updated cross-spawn and constrained Soup Sieve after CI found advisories in the existing locks. Added separate npm audit reports for production and development dependencies. The production graph identified seven Next.js advisories and the full graph added two minimatch advisories. Applied patched versions, including minimatch 11.0.10 to address a low-severity advisory detected in the first patched build. |
| Governance | No GitHub-detected licence, automated release or security policy. | Owner-review MIT draft, contribution and security policies, PR and issue templates, examples and a release procedure. |
| Deployment | Vercel Services config checked in. Yahoo transport defaulted off. Local coalescing and provider throttles. | Existing Vercel service layout. Production preview, shared edge rate limit, funded data-provider rights and distribution scope remain outside package verification. |

## Blockers to release

- Obtain ownership and contribution provenance confirmation, then owner approval for the licence and release. Verify that private vulnerability reporting is enabled. Require an independent review and passing checks on the default branch before publishing. The GitHub connection could not read or edit protected-branch settings.
- Confirm a sustained live-data path with written rights to retrieval, display, caching and exports. Verify exact revision, runtime routing and request controls in Vercel Preview.
- Validate score and model assumptions with independent datasets. Current evidence thresholds are policy choices. Automatic financing cost uses a dated USD reference, supported sectors are bounded, and banks require a different valuation approach.
- Confirm the PyPI project name, create owner-approved trusted publishers and publish reviewed artifacts.
- The description and topics require a signed-in GitHub owner session. Suggested description: “Equity research workspace and Python valuation engine for financial statements and caller-supplied data.” Topics: `python`, `equity-research`, `financial-analysis`, `valuation`, `discounted-cash-flow`, `fundamental-analysis`.

## Ecosystem evidence

The GitHub API reported a public repo created 29 July 2026, zero stars, zero forks, zero releases and no detected licence at the baseline. Its PR list had one merge, authored by the owner, and no unique external merged contributor in the lookback window. The public search for merged PRs by the owner in public repositories owned by others returned zero results; GitHub search coverage may vary. The public GitHub dependency graph showed zero dependent repositories and zero dependent packages. PyPI returned HTTP 404 for the proposed name on 9 December 2026, so there is no verified PyPI download count for TSRP Core. No credited recognized-project role was verified. Registry names remain unreserved until published.

OpenSSF Scorecard v5.7.0 assessed the default branch at **4.8/10**. The baseline had CI and Dependabot, and its gaps included branch protection, review, licence, security policy and SAST. The published Scorecard API returned HTTP 404. See the [CI evidence](https://github.com/m1zhar/TSRP/actions/runs/48292793321/job/148264343222). The official OpenSSF Criticality Score v2.0.4 CLI returned 0.16731 using the default scorer with optional deps.dev collection disabled. The Anthropic threshold for this route is 0.4. The GitHub users API reports the owner's account was created on 26 July 2026, so this account reaches two years on 26 July 2028.

Anthropic requires every general eligibility condition and a qualifying Maintainer route or discretionary Ecosystem Impact evaluation. General gates include a GitHub account at least two years old and in good standing, recent public open-source activity and a project using an OSI-approved licence. For the impact track, show independent downstream use and the maintainer's role. A prototype, a draft licence and a roadmap do not establish usage.

- [Anthropic's official terms](https://www.anthropic.com/claude-for-oss-terms)
- [OpenSSF Scorecard](https://github.com/ossf/scorecard)
- [OpenSSF Criticality Score](https://github.com/ossf/criticality_score)
