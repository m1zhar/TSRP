import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { chromium } from "playwright";

export async function verifyStudentJourney(origin) {
  const localChrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
  const executablePath = process.env.TSRP_PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH
    ?? (process.platform === "darwin" && existsSync(localChrome) ? localChrome : undefined);
  const browser = await chromium.launch({ executablePath });
  try {
    for (const width of [1440, 390]) {
      const context = await browser.newContext({
        viewport: { width, height: 900 }, isMobile: width < 500, hasTouch: width < 500,
        ignoreHTTPSErrors: true, // The smoke harness creates an ephemeral loopback certificate.
      });
      const page = await context.newPage();
      const pageErrors = [];
      page.on("pageerror", (error) => pageErrors.push(error.message));
      await page.goto(origin, { waitUntil: "domcontentloaded" });
      const analysis = page.waitForResponse((response) => {
        const url = new URL(response.url());
        return url.pathname === "/api/analyze" && url.searchParams.get("ticker") === "TSRP-DEMO";
      }, { timeout: 15_000 });
      await page.getByRole("link", { name: "Try sample company", exact: true }).click();
      try {
        assert.equal((await analysis).status(), 200);
      } catch (error) {
        throw new Error(`Could not open the sample at ${width}px. ${await page.locator("main").innerText()}`, { cause: error });
      }
      await page.getByRole("heading", { name: "Northstar Equipment (demo)", exact: true }).waitFor();
      await page.getByRole("heading", { name: "What does today’s stock price already assume?" }).waitFor();
      await page.locator(".ticker-pill").filter({ hasText: /^Demo data$/u }).waitFor();
      assert.match(await page.locator(".student-lead").innerText(), /model needs revenue to grow by \d/u);
      const comparison = await page.locator(".student-comparison").innerText();
      assert.match(comparison, /Past revenue growth/u);
      assert.match(comparison, /Forecast years 1–5/u);
      assert.match(comparison, /Annualized over 3\.0 years/u);
      await page.getByText(/Discount rate has the biggest effect\./u).waitFor();
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);

      const sources = page.locator(".student-sources");
      await sources.locator("summary").focus();
      await page.keyboard.press("Enter");
      await sources.getByText(/Synthetic demo data.*USD/u).first().waitFor();
      await sources.getByText("Annual revenue", { exact: true }).waitFor();
      await sources.locator("summary").click();
      await page.getByRole("link", { name: "Try your assumptions", exact: true }).click();

      const editor = page.locator("#scenario-editor");
      const baselineInputs = {};
      for (const field of ["starting_growth", "fcf_margin", "discount_rate"]) {
        baselineInputs[field] = await editor.locator(`#scenario-${field}`).inputValue();
      }
      const baseline = editor.locator(".student-scenario-value strong").first();
      await baseline.waitFor();
      const baselineValue = await baseline.innerText();

      for (const [field, value] of Object.entries({ starting_growth: "15", fcf_margin: "16", discount_rate: "14" })) {
        const response = page.waitForResponse((response) =>
          new URL(response.url()).pathname === "/api/scenario" && response.request().method() === "POST",
        );
        await editor.locator(`#scenario-${field}`).fill(value);
        assert.equal((await response).status(), 200, `Changing ${field} should calculate automatically at ${width}px.`);
        await editor.getByText("Scenario business value", { exact: true }).waitFor();
      }
      assert.notEqual(await editor.locator(".student-scenario-value strong").first().innerText(), baselineValue);
      await editor.getByRole("button", { name: "Reset assumptions", exact: true }).click();
      await editor.getByText("Baseline business value", { exact: true }).waitFor();
      assert.equal(await editor.locator(".student-scenario-value strong").first().innerText(), baselineValue);
      for (const [field, value] of Object.entries(baselineInputs)) {
        assert.equal(await editor.locator(`#scenario-${field}`).inputValue(), value, `Reset must restore ${field}.`);
      }
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
      assert.deepEqual(pageErrors, []);
      await context.close();
      console.log(`Student journey passed at ${width}px: select sample company, read takeaway, check sources with the keyboard, edit all three assumptions, and reset.`);
    }
  } finally {
    await browser.close();
  }
}
