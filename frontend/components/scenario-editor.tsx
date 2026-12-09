"use client";

import type { FormEvent } from "react";
import { money, pct } from "@/lib/format";
import { SCENARIO_DRAFT_LIMITS, type ScenarioDraft } from "@/lib/scenario-draft";
import type { AssumptionImpact, Assumptions, Company } from "@/lib/types";

const fields = {
  starting_growth: { label: "Starting revenue growth", help: "Annual sales growth in forecast years 1–5." },
  fcf_margin: { label: "Cash-flow margin", help: "The share of sales that becomes cash before debt payments. The model moves toward this margin." },
  discount_rate: { label: "Discount rate", help: "The return used to turn future cash into today’s value. It must exceed long-run growth." },
  terminal_growth: { label: "Long-run growth", help: "Assumed annual growth after year 10." },
} satisfies Record<keyof Assumptions, { label: string; help: string }>;

export function AssumptionImpactSummary({ impact, currency }: { impact?: AssumptionImpact[]; currency: string }) {
  if (!impact?.length) return null;
  const [strongest] = impact;
  const size = money(Math.abs(strongest.change), currency, true);
  return <div className="student-impact">
    <p><strong>{fields[strongest.field].label} {impact.length === 3 ? "has the biggest effect" : "has the biggest effect among the inputs tested"}.</strong>{" "}
      Raising it by one percentage point {strongest.change < 0 ? "reduces" : "increases"} the estimated value of the business by {size}.</p>
    <details className="student-disclosure">
      <summary>Compare the effect of each assumption</summary>
      <p>Each test raises one input by one percentage point and holds the others fixed.</p>
      <dl className="student-data-list">
        {impact.map(({ field, change }) => <div key={field}><dt>{fields[field].label}</dt><dd>{change < 0 ? "−" : "+"}{money(Math.abs(change), currency, true)}</dd></div>)}
      </dl>
      {impact.length < 3 && <p>Some increases fall outside the supported ranges.</p>}
    </details>
  </div>;
}

export type ScenarioEditorProps = {
  company: Company;
  draft: ScenarioDraft;
  setDraftField: (field: keyof Assumptions, value: string) => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
  onReset: () => void;
  result: Company["scenario"];
  baselineActive: boolean;
  loading: boolean;
  error: string;
  validationErrors: Partial<Record<keyof Assumptions, string>>;
  unavailable: string | null;
  storageAvailable: boolean;
};

export function ScenarioEditor({
  company, draft, setDraftField, onSubmit, onReset, result, baselineActive,
  loading, error, validationErrors, unavailable, storageAvailable, live = false,
}: ScenarioEditorProps & { live?: boolean }) {
  const currency = company.reporting_currency;
  const value = result?.enterprise_value ?? (baselineActive ? company.valuation_projection?.enterprise_value : undefined);
  const title = live ? "Try a scenario" : "Test your own assumptions";
  if (unavailable) return <section className="content-panel student-panel scenario-unavailable" id="scenario-editor">
    <h2>{title}</h2><p>{unavailable}</p>
  </section>;

  const renderField = (field: keyof Assumptions) => {
    const { label, help } = fields[field];
    const errorMessage = validationErrors[field];
    const [minimum, maximum] = SCENARIO_DRAFT_LIMITS[field];
    return <label className="assumption-field" key={field}>
      <span>{label}</span>
      <div className={`percent-input${errorMessage ? " input-invalid" : ""}`}>
        <input id={`scenario-${field}`} type="number" min={minimum} max={maximum} step="any"
          value={draft[field]} onChange={(event) => setDraftField(field, event.target.value)}
          aria-invalid={Boolean(errorMessage)} aria-describedby={errorMessage ? `${field}-help ${field}-error` : `${field}-help`} />
        <b aria-hidden="true">%</b>
      </div>
      <small id={`${field}-help`}>{help}</small>
      {errorMessage && <small className="field-error" id={`${field}-error`}>{errorMessage}</small>}
    </label>;
  };

  return <section className="content-panel student-panel" id="scenario-editor" aria-labelledby="student-scenario-heading">
    <h2 id="student-scenario-heading">{title}</h2>
    <p>{live ? "Edit the percentages to update the value. TSRP sends valid edits after a short pause." : "Choose the assumptions you want to test, then calculate."}</p>
    <form className="assumption-form student-assumptions" onSubmit={onSubmit} noValidate>
      <div className="student-assumption-grid">
        {renderField("starting_growth")}
        {renderField("fcf_margin")}
        {renderField("discount_rate")}
      </div>
      <details className="student-disclosure" open={validationErrors.terminal_growth ? true : undefined}>
        <summary>Long-run growth <span>{draft.terminal_growth ? pct(Number(draft.terminal_growth) / 100) : "Enter a value"}</span></summary>
        {renderField("terminal_growth")}
      </details>
      {!storageAvailable && <p className="scenario-storage-note">Tab storage is unavailable. Refreshing may clear your inputs.</p>}
      {Object.keys(validationErrors).length > 0 && <div className="form-error scenario-validation-summary" id="scenario-validation-summary" role="alert" tabIndex={-1}>
        <strong>Correct the highlighted inputs.</strong>
        <ul>{(Object.keys(fields) as (keyof Assumptions)[]).filter((field) => validationErrors[field]).map((field) => <li key={field}>
          <a href={`#scenario-${field}`}>{fields[field].label}. {validationErrors[field]}</a>
        </li>)}</ul>
      </div>}
      <div className="assumption-actions">
        <button className={`button ${live ? "button-secondary" : "button-primary"}`} type="submit" disabled={loading}>Calculate scenario</button>
        <button className="button button-quiet" type="button" onClick={onReset}>Reset assumptions</button>
      </div>
    </form>
    {error && <p className="form-error" role="alert">{error}</p>}
    <div className="student-scenario-status" role="status" aria-atomic="true">
      {loading ? <p>Updating the estimate…</p> : value != null ? <div className={`student-scenario-value${result ? " scenario-result" : ""}`}>
        <div><span>{result ? "Scenario business value" : "Baseline business value"}</span><strong className="tabular">{money(value, currency, true)}</strong><small>{currency} · Value of the business before the cash and debt adjustment</small></div>
        {result && <div><span>Value for shareholders</span><strong className="tabular">{result.equity_value === null ? "Unavailable" : money(result.equity_value, currency, true)}</strong><small>{result.equity_value === null ? "The calculation needs comparable cash and debt figures." : `${currency} · After cash, debt and identified ownership claims`}</small></div>}
      </div> : <p>{error ? "Scenario value unavailable." : "Enter the starting growth, cash-flow margin and discount rate to see a scenario value."}</p>}
    </div>
    {result && <AssumptionImpactSummary impact={result.assumption_impact} currency={currency} />}
  </section>;
}
