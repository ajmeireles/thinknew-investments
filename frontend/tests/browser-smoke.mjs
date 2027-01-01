import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
import { join } from "node:path";

const { chromium } = await import(pathToFileURL(join(process.env.RUNNER_TEMP, "browser-test/node_modules/playwright/index.mjs")).href);
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  await page.goto("http://127.0.0.1:4173/thinknew-investments/");
  await page.getByRole("heading", { name: "Investment overview" }).waitFor();
  await page.getByRole("link", { name: "Instruments", exact: true }).click();
  await page.getByRole("heading", { name: "Instrument catalogue" }).waitFor();
  const search = page.getByRole("searchbox");
  assert.equal(await page.locator("tbody tr").count(), 6);
  for (const query of ["FTWD", "ie0000qlh0g6", "Invesco"]) {
    await search.fill(query);
    await page.getByText("1 of 6", { exact: true }).waitFor();
    assert.equal(await page.locator("tbody tr").count(), 1);
    await page.getByRole("cell", { name: "FTWD", exact: true }).waitFor();
    assert.match(await page.getByRole("link", { name: "Deutsche Börse" }).getAttribute("href"), /^https:\/\/live\.deutsche-boerse\.com\//);
  }
  await search.fill("J.P. Morgan");
  await page.getByText("3 of 6", { exact: true }).waitFor();
  assert.equal(await page.locator("tbody tr").count(), 3);
  await search.fill("no-match");
  await page.getByText("No matching instruments.").waitFor();
  await search.fill("");
  await page.getByText("6 of 6", { exact: true }).waitFor();
  for (const [ticker, charges, policy] of [["FTWD","0.15%","Quarterly"],["JGPI","0.35%","Monthly"],["JEIP","0.35%","Monthly"],["JEQP","0.35%","Monthly"],["VGWD","0.29%","Quarterly"],["FGEQ","0.40%","Quarterly"]]) {
    const row = page.getByRole("row").filter({has: page.getByRole("cell", {name:ticker,exact:true})});
    await row.getByRole("cell",{name:charges,exact:true}).waitFor();
    await row.getByRole("cell",{name:policy,exact:true}).waitFor();
    await row.getByRole("cell",{name:"2027-01-01",exact:true}).waitFor();
    await row.getByText("Provisional — exact issuer document pending",{exact:true}).waitFor();
    assert.match(await row.getByRole("link",{name:"Issuer",exact:true}).getAttribute("href"), /^https:\/\//);
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("link", { name: "Overview", exact: true }).click();
  await page.getByRole("heading", { name: "Investment overview" }).waitFor();
  assert.deepEqual(errors, []);
  console.log("Browser smoke PASS: overview, catalogue, search, empty state, mobile navigation, no uncaught page errors.");
} finally {
  await browser.close();
}
