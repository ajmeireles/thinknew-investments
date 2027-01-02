import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
import { join } from "node:path";
const { chromium } = await import(pathToFileURL(join(process.env.RUNNER_TEMP,"browser-test/node_modules/playwright/index.mjs")).href);
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.goto("http://127.0.0.1:4175/thinknew-investments/#/app");
  const offline = process.env.API_OFFLINE === "1";
  const request = page.waitForRequest(r => r.url().endsWith("/v1/capabilities"));
  await page.getByRole("button",{name:"Refresh",exact:true}).click();
  assert.equal((await request).method(),"GET");
  await page.getByRole("status").filter({hasText:offline ? "API unavailable" : "API reachable — private data unavailable."}).waitFor();
  console.log(offline ? "Offline state PASS" : "Real FastAPI HTTP round trip PASS");
} finally { await browser.close(); }
