import { AssumptionImpactSummary, ScenarioEditor, type ScenarioEditorProps } from "@/components/scenario-editor";
import { dateLabel, finite, money, pct } from "@/lib/format";
import { analystEstimateShortLabel } from "@/lib/research-signals";
import { analystAvailabilityReason, modelGrowthLabel } from "@/lib/research-brief";
import type { Company } from "@/lib/types";

type Props = {
  company: Company;
  scenario: ScenarioEditorProps;
  marketDataStale: boolean;
  valuationReason: string;
  source: (key: string) => string;
};

function missingGrowth(c: Company, stale: boolean, reason: string): string {
  if (!c.sector_methodology_supported) return "This sector requires a different valuation model.";
  if (stale) return "Refresh the share price and market data before interpreting implied growth.";
  if (!finite(c.revenue)) return "A comparable annual revenue figure is needed. Check the latest company filing.";
  if (!finite(c.enterprise_value)) return "The model needs a company value based on the share price and comparable cash and debt.";
  if (!finite(c.model_fcf_margin) || !finite(c.discount_rate)) {
    return "The baseline needs a usable cash-flow margin and discount rate. If the scenario editor is available, supply those assumptions there.";
  }
  return reason;
}

export function StudentExpectations({ company: c, scenario, marketDataStale, valuationReason, source }: Props) {
  const exact = !marketDataStale && c.solver_status === "exact" && finite(c.required_growth);
  const history = finite(c.historical_growth) && c.historical_growth_years > 0;
  const bounded = !marketDataStale && (c.solver_status === "below_range" || c.solver_status === "above_range");
  const takeaway = exact
    ? `At this price, the model needs revenue to grow by ${pct(c.required_growth)} per year at the start of its forecast.`
    : bounded
      ? `The growth needed to match this price is ${c.solver_status === "above_range" ? "above" : "below"} the model’s tested range.`
      : "The model cannot infer a growth rate from the available data.";
  const historyPeriod = c.sources.historical_growth;
  const historyDates = historyPeriod && "period" in historyPeriod ? historyPeriod.period : "";

  return <div className="view-stack student-workspace">
    <section className="content-panel student-panel student-takeaway" aria-labelledby="price-question">
      <h2 id="price-question">What does today’s stock price already assume?</h2>
      <p className="student-lead">{takeaway}</p>
      {finite(c.price) && <p className="student-note">{c.is_demo ? "Sample share price" : "Observed share price"} {money(c.price, c.trading_currency)} · {c.trading_currency}{c.market_at && ` · ${dateLabel(c.market_at, true)} UTC`}</p>}
      {exact ? <p>Implied growth is the growth this model needs to justify the price. TSRP holds the cash-flow margin target and discount rate fixed while it solves for growth.</p>
        : <p>{bounded ? `The model only tested ${pct(c.solver_low)} to ${pct(c.solver_high)} with these assumptions.` : missingGrowth(c, marketDataStale, valuationReason)}</p>}

      <dl className="student-comparison">
        <div><dt><small>Model output</small>Implied revenue growth</dt><dd><strong className="tabular">{exact || bounded ? modelGrowthLabel(c) : "Unavailable"}</strong><span>Forecast years 1–5. Growth then moves toward the long-run rate by year 10.</span></dd>
        </div>
        <div><dt><small>Observed performance</small>Past revenue growth</dt><dd><strong className="tabular">{history ? pct(c.historical_growth) : "Unavailable"}</strong><span>{history ? `Annualized over ${c.historical_growth_years.toFixed(1)} years${historyDates ? ` · ${historyDates}` : ""}` : "Comparable annual revenue for at least two years is needed."}</span></dd>
        </div>
        <div><dt><small>Model assumptions</small>Cash-flow margin and discount rate</dt><dd><strong className="tabular">{pct(c.model_fcf_margin)} / {pct(c.discount_rate)}</strong><span>The first is the share of sales that becomes cash in the long run. The second is the return used to value future cash.</span></dd>
        </div>
      </dl>
      {history && exact && <p className="student-note">Compare the scale of these growth rates. The historical period and the forecast cover different years.</p>}
      {exact && <AssumptionImpactSummary impact={c.assumption_impact} currency={c.reporting_currency} />}
      {!scenario.unavailable && <a className="button button-primary student-next" href="#scenario-editor">Try your assumptions</a>}

      <details className="student-disclosure student-sources">
        <summary>Check the sources</summary>
        <dl className="student-data-list">
          <div><dt>{c.is_demo ? "Sample share price" : "Observed share price"}</dt><dd>{money(c.price, c.trading_currency)} · {source("share_price")}</dd></div>
          <div><dt>Annual revenue</dt><dd>{money(c.revenue, c.reporting_currency, true)} · {source("revenue")}</dd></div>
          <div><dt>Past revenue growth</dt><dd>{source("historical_growth")}</dd></div>
          <div><dt>Free cash flow</dt><dd>{money(c.free_cash_flow, c.reporting_currency, true)} · {source("free_cash_flow")}</dd></div>
          <div><dt>Cash-flow margin basis</dt><dd>{source("unlevered_cash_flow")}</dd></div>
          <div><dt>Discount-rate basis</dt><dd>{source("valuation_assumptions")}</dd></div>
          <div><dt>Business value used in the solve</dt><dd>{money(c.enterprise_value, c.reporting_currency, true)} · {source("enterprise_value")}</dd></div>
        </dl>
        {c.sec_status.cik && /^\d{1,10}$/u.test(c.sec_status.cik) && <a href={`https://www.sec.gov/edgar/browse/?CIK=${c.sec_status.cik}`} target="_blank" rel="noreferrer">Find the company’s SEC filings</a>}
      </details>
      <details className="student-disclosure">
        <summary>Analyst estimates and latest annual results</summary>
        <dl className="student-data-list">
          <div><dt>{analystEstimateShortLabel(c.analyst_estimate_period)}</dt><dd>{finite(c.consensus_growth) ? `${pct(c.consensus_growth)} · ${source("analyst_growth")}` : "Unavailable. A dated analyst revenue estimate is needed."} {finite(c.consensus_growth) && analystAvailabilityReason(c)}</dd></div>
          <div><dt>Latest annual revenue</dt><dd>{money(c.revenue, c.reporting_currency, true)}{c.revenue_period && ` · Year ended ${dateLabel(c.revenue_period)}`}</dd></div>
          <div><dt>Reported free cash flow</dt><dd>{money(c.free_cash_flow, c.reporting_currency, true)}{c.fcf_period && ` · Year ended ${dateLabel(c.fcf_period)}`}. Cash from operations after capital spending.</dd></div>
        </dl>
      </details>
    </section>
    <ScenarioEditor {...scenario} live />
  </div>;
}
