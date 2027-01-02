import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
import { pathToFileURL } from "node:url";
import { join } from "node:path";

const { chromium } = await import(pathToFileURL(join(process.env.RUNNER_TEMP, "browser-test/node_modules/playwright/index.mjs")).href);
const evidence = join(process.env.RUNNER_TEMP, "frontend-acceptance");
await mkdir(evidence, {recursive:true});
const browser = await chromium.launch({executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE || undefined});
// Targeted acceptance checks, not a full accessibility conformance audit.
async function assertSolidContrast(page, selector, backgroundSelector = selector) {
  const ratio = await page.evaluate(({selector, backgroundSelector}) => {
    const fg = getComputedStyle(document.querySelector(selector)).color;
    const bg = getComputedStyle(document.querySelector(backgroundSelector)).backgroundColor;
    const lum = value => {
      const match = value.match(/^rgb\((\d+),\s*(\d+),\s*(\d+)\)$/);
      if (!match) throw new Error("Expected opaque RGB: "+value);
      const channels = match.slice(1).map(x => Number(x)/255).map(x => x <= .04045 ? x/12.92 : ((x+.055)/1.055)**2.4);
      return .2126*channels[0]+.7152*channels[1]+.0722*channels[2];
    };
    const colors = [lum(fg),lum(bg)].sort((a,b)=>b-a);
    return (colors[0]+.05)/(colors[1]+.05);
  }, {selector,backgroundSelector});
  assert.ok(ratio >= 4.5, selector+" contrast "+ratio.toFixed(2)+" < 4.5");
}
async function assertTargets(page, selector, width) {
  const small = await page.locator(selector).evaluateAll(elements => elements.filter(el => {
    const r=el.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && (r.width < 43.9 || r.height < 43.9);
  }).map(el => el.getAttribute("aria-label") || el.textContent));
  assert.deepEqual(small, [], "Target smaller than 44px at "+width);
}
try {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  const baseUrl = "http://127.0.0.1:4173/thinknew-investments/";
  for (const width of [320,375,390,768,1024,1440]) {
    await page.setViewportSize({width,height:900});
    await page.goto(baseUrl);
    await page.getByRole("heading",{name:"O seu património, finalmente com memória."}).waitFor();
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth+1), "Homepage overflow at "+width);
    await assertSolidContrast(page, ".institutional-header .tn-brand", ".institutional-header");
    await assertSolidContrast(page, ".tn-primary");
    await assertSolidContrast(page, ".institutional-section-head p", ".institutional");
    await assertSolidContrast(page, ".institutional-section .institutional-eyebrow", ".institutional");
    if (width <= 768) await assertTargets(page, ".institutional-nav-cta,.institutional-actions a", width);
    await page.screenshot({path:join(evidence,"home-"+width+".png"),fullPage:true});
    await page.keyboard.press("Tab");
    assert.equal(await page.evaluate(()=>document.activeElement?.classList.contains("tn-brand")), true, "Keyboard reaches institutional logo");
    assert.equal(await page.evaluate(()=>getComputedStyle(document.activeElement).outlineStyle), "solid");
    if (process.env.EXPECT_CONFIGURED_AUTH === "true") await page.goto(baseUrl+"#/login");
    else await page.getByRole("link",{name:"Entrar",exact:true}).click();
    await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth+1), "Login overflow at "+width);
    await assertSolidContrast(page, ".tn-login-intro", ".tn-login-form-side");
    await assertSolidContrast(page, ".tn-login-info", ".tn-login-form-side");
    if (width <= 768) await assertTargets(page, ".tn-back,.tn-submit:not(:disabled)", width);
    await page.screenshot({path:join(evidence,"login-"+width+".png"),fullPage:true});
  }
  await page.setViewportSize({width:1440,height:900});
  await page.goto(baseUrl);
  await page.getByRole("heading", { name: "O seu património, finalmente com memória." }).waitFor();
  await page.getByText("Global Wealth Management Platform", { exact: true }).first().waitFor();
  await page.screenshot({path:join(evidence,"00-institutional.png"),fullPage:true});
  if (process.env.EXPECT_CONFIGURED_AUTH === "true") await page.goto(baseUrl+"#/login");
  else await page.getByRole("link", { name: "Entrar", exact: true }).click();
  await page.getByRole("heading", { name: "Bem-vindo de volta" }).waitFor();
  await page.screenshot({path:join(evidence,"00-login.png"),fullPage:true});
  await page.goto(baseUrl + "#/app");
  assert.ok(["true","false"].includes(process.env.EXPECT_CONFIGURED_AUTH), "Explicit build expectation required");
  if (process.env.EXPECT_CONFIGURED_AUTH === "true") {
    await page.getByRole("heading", {name:"Bem-vindo de volta"}).waitFor();
    await page.screenshot({path:join(evidence,"01-auth-gate.png"),fullPage:true});
    assert.equal(await page.locator(".shell").count(),0);
    assert.deepEqual(errors,[]);
    await writeFile(join(evidence,"acceptance.md"), `Revision: ${process.env.GITHUB_SHA ?? "local"}\nPASS: homepage/login overflow checks at six widths; targeted solid-color contrast, keyboard focus and mobile entry target checks; anonymous application gate. Dashboard NOT TESTED in this build.\n`);
    console.log("Browser smoke PASS: institutional route and configured anonymous application gate.");
  } else {
  await page.getByRole("heading", { name: "Investment overview" }).waitFor();
  assert.equal(await page.getByRole("button", {name:"Import Trade Republic CSV"}).isDisabled(), true);
  await page.getByText("Synthetic demonstration — no real portfolio data").waitFor();
  await page.screenshot({path:join(evidence,"01-overview.png"),fullPage:true});
  for (const width of [320,375,390,768,1024,1440]) {
    await page.setViewportSize({width,height:900});
    const layout = await page.evaluate(()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,overflow:[...document.querySelectorAll(".shell *")].filter(el=>el.getBoundingClientRect().right>innerWidth+1 && !el.closest(".panel")).map(el=>({tag:el.tagName,cls:el.className,right:el.getBoundingClientRect().right})).slice(0,20)}));
    assert.ok(layout.scrollWidth <= width+1, "Dashboard overflow at "+width+": "+JSON.stringify(layout));
    if (width <= 768) await assertTargets(page, ".shell .icon-button,.shell .profile-button,.shell .nav a:not([aria-disabled=true])", width);
    await assertSolidContrast(page, ".shell .label", ".shell .card");
    const region = page.getByRole("region", {name:"Recent transactions"});
    const needsScroll = await region.evaluate(el=>el.scrollWidth > el.clientWidth+1);
    if (width === 1024) assert.equal(needsScroll,false,"Tablet transaction table fits full-width panel");
    if (needsScroll) {
      await region.focus();
      assert.equal(await region.evaluate(el=>document.activeElement===el), true);
      await region.press("ArrowRight");
      await page.waitForFunction(()=>document.querySelector(".transaction-scroll").scrollLeft > 0);
      const reachable = await region.evaluate(el=>{
        el.scrollLeft = el.scrollWidth;
        const last=el.querySelector("tbody tr:last-child td:last-child").getBoundingClientRect();
        const box=el.getBoundingClientRect();
        const visible=last.right <= box.right+1 && last.left >= box.left-1;
        el.scrollLeft=0;
        el.blur();
        return visible;
      });
      assert.equal(reachable,true,"Last transaction amount reachable at "+width);
    } else {
      assert.ok(await region.evaluate(el=>el.querySelector("tbody tr:last-child td:last-child").getBoundingClientRect().right <= el.getBoundingClientRect().right+1));
    }
    await page.screenshot({path:join(evidence,"dashboard-"+width+".png"),fullPage:true});
  }
  const shell = page.locator(".shell");
  await page.getByRole("button", {name:"Close menu", exact:true}).click();
  assert.equal(await page.locator("aside.side.collapsed").count(), 1);
  await page.screenshot({path:join(evidence,"08-sidebar-collapsed.png"),fullPage:true});
  await page.getByRole("button", {name:"Open menu", exact:true}).click();
  assert.equal(await page.getByRole("button", {name:"Language", exact:true}).isDisabled(), true);
  await page.getByRole("button", {name:"Change theme", exact:true}).click();
  await page.getByRole("menuitem", {name:"Radiant", exact:true}).click();
  assert.match(await shell.getAttribute("class"), /palette-radiant/);
  await page.getByRole("button", {name:"Toggle dark mode", exact:true}).click();
  assert.match(await shell.getAttribute("class"), /theme-dark/);
  assert.equal(await shell.evaluate(el => getComputedStyle(el).backgroundColor), "rgb(14, 21, 34)");
  await page.getByRole("button", {name:"Settings", exact:true}).click();
  await page.getByRole("dialog", {name:"Display settings"}).waitFor();
  await page.screenshot({path:join(evidence,"09-display-settings.png"),fullPage:true});
  await page.getByRole("dialog").locator("select").selectOption("compact");
  assert.match(await shell.getAttribute("class"), /density-compact/);
  await page.getByRole("button", {name:"Reset appearance", exact:true}).click();
  assert.match(await shell.getAttribute("class"), /theme-light/);
  assert.match(await shell.getAttribute("class"), /palette-default/);
  await page.getByRole("button", {name:"Done", exact:true}).click();
  await page.getByRole("button", {name:"Refresh", exact:true}).click();
  await page.getByRole("status").filter({hasText:"API not configured — synthetic preview only."}).waitFor();
  await page.getByRole("button", {name:"Account",exact:true}).click();
  await page.getByRole("menuitem", {name:"Account access"}).waitFor();
  await page.screenshot({path:join(evidence,"10-profile-menu.png"),fullPage:true});
  await page.getByRole("menuitem", {name:"Account access"}).click();
  const accountConfigured = await page.getByRole("button", {name:"Create account"}).count() === 1;
  if (accountConfigured) {
    await page.getByText("Use the secure WorkOS sign-in page to register or access your account.").waitFor();
    await page.screenshot({path:join(evidence,"07-account-configured.png"),fullPage:true});
  } else {
    await page.getByText("Registration and sign-in are not configured in this preview.").waitFor();
    await page.screenshot({path:join(evidence,"07-account-unconfigured.png"),fullPage:true});
  }
  await page.getByRole("link", {name:"Overview",exact:true}).click();
  await page.getByRole("link", { name: "Instruments", exact: true }).click();
  await page.getByRole("heading", { name: "Instrument catalogue" }).waitFor();
  const search = page.getByRole("searchbox");
  assert.equal(await page.locator("tbody tr").count(), 6);
  await page.screenshot({path:join(evidence,"02-catalogue.png"),fullPage:true});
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
  await page.screenshot({path:join(evidence,"03-filtered.png"),fullPage:true});
  await search.fill("no-match");
  await page.getByText("No matching instruments.").waitFor();
  await page.screenshot({path:join(evidence,"04-empty.png"),fullPage:true});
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
  await page.getByRole("button",{name:"FTWD",exact:true}).click();
  await page.getByRole("heading",{name:"Invesco FTSE All-World UCITS ETF Dist"}).waitFor();
  await page.getByRole("button",{name:"Close detail"}).click();
  await page.getByRole("button",{name:"Add FTWD",exact:true}).click();
  await page.getByRole("button",{name:"Add JGPI",exact:true}).click();
  await page.getByRole("link",{name:"Demo portfolio",exact:true}).click();
  await page.getByText("2 selected",{exact:true}).waitFor();
  await page.screenshot({path:join(evidence,"06-demo-portfolio.png"),fullPage:true});
  await page.reload();
  await page.getByRole("link",{name:"Demo portfolio",exact:true}).click();
  await page.getByText("2 selected",{exact:true}).waitFor();
  await page.getByRole("button",{name:"Remove FTWD",exact:true}).click();
  await page.getByText("1 selected",{exact:true}).waitFor();
  await page.getByRole("button",{name:"Remove JGPI",exact:true}).click();
  await page.getByText("No instruments selected.",{exact:true}).waitFor();
  await page.reload();
  await page.getByRole("link",{name:"Demo portfolio",exact:true}).click();
  await page.getByText("0 selected",{exact:true}).waitFor();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("link", { name: "Overview", exact: true }).click();
  await page.getByRole("heading", { name: "Investment overview" }).waitFor();
  await page.getByRole("button", {name:"Close menu", exact:true}).click();
  await page.locator("aside.side").waitFor({state:"hidden"});
  await page.getByRole("button", {name:"Open menu", exact:true}).click();
  await page.getByRole("link", {name:"Overview",exact:true}).waitFor();
  await page.screenshot({path:join(evidence,"05-mobile.png"),fullPage:true});
  assert.deepEqual(errors, []);
  await writeFile(join(evidence,"acceptance.md"), `# Frontend acceptance evidence\n\nRevision: ${process.env.GITHUB_SHA ?? "local"}\n\nPASS: six-width homepage/login/dashboard overflow; targeted solid-background contrast, home keyboard focus, 44px mobile entry/navigation targets, and recent transactions table reachability including keyboard scrolling where needed. These checks are not a full accessibility audit.\n\nPASS: desktop/mobile sidebar toggle, disabled language control, palette selection, dark shell background, density and appearance reset, unconfigured API refresh status, account gate is correct for the configured or unconfigured build, navigation, catalogue filtering, empty state, reset, six metadata records, instrument detail, add/remove demo selections, persistence after reload, mobile navigation, no uncaught errors.\n\nNOT FUNCTIONAL: overview metrics, chart, allocation and transactions are static synthetic fixtures; CSV import is disabled. Local selection persistence tested; no actual holdings persistence, authenticated API or live financial calculations tested.\n\nScreenshots are evidence for review, not automated visual approval.\n`);
  console.log("Browser smoke PASS: overview, catalogue, search, empty state, mobile navigation, no uncaught page errors.");
  }
} finally {
  await browser.close();
}
