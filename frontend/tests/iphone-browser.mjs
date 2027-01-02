import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
const { webkit, devices } = await import(pathToFileURL(join(process.env.RUNNER_TEMP,"browser-test/node_modules/playwright/index.mjs")).href);
const evidence = join(process.env.RUNNER_TEMP,"frontend-acceptance","iphone13");
await mkdir(evidence,{recursive:true});
const browser = await webkit.launch();
try {
  const page = await browser.newPage({...devices["iPhone 13"]});
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  const base = "http://127.0.0.1:4173/thinknew-investments/";
  async function capture(name) {
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth+1), "Horizontal overflow: "+name);
    await page.screenshot({path:join(evidence,name+".png")});
  }
  await page.goto(base);
  await page.getByRole("heading",{name:"O seu património, finalmente com memória."}).waitFor();
  await capture("home");
  await page.goto(base+"#/login");
  await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
  await capture("login");
  await page.goto(base+"#/app");
  if(process.env.EXPECT_CONFIGURED_AUTH === "true") {
    await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
    assert.equal(await page.locator(".shell").count(),0);
  } else {
    await page.getByRole("heading",{name:"Investment overview"}).waitFor();
    await capture("overview");
    await page.getByRole("button",{name:"Close menu",exact:true}).click();
    await page.locator("aside.side").waitFor({state:"hidden"});
    await capture("sidebar-closed");
    await page.getByRole("button",{name:"Open menu",exact:true}).click();
    await page.getByRole("link",{name:"Overview",exact:true}).waitFor();
    await capture("sidebar-open");
    await page.getByRole("button",{name:"Close menu",exact:true}).click();
    await page.getByRole("button",{name:"Account",exact:true}).click();
    await page.getByRole("menuitem",{name:"Account access"}).waitFor();
    assert.equal(await page.getByRole("heading",{name:"Investment overview"}).count(),1);
    await capture("profile-menu");
    await page.getByRole("button",{name:"Account",exact:true}).click();
    await page.getByRole("button",{name:"Change theme",exact:true}).click();
    await page.getByRole("menuitem",{name:"Radiant",exact:true}).click();
    await page.getByRole("button",{name:"Toggle dark mode",exact:true}).click();
    await capture("radiant-dark");
    await page.getByRole("button",{name:"Settings",exact:true}).click();
    await page.getByRole("dialog",{name:"Display settings"}).waitFor();
    await capture("display-settings");
    await page.getByRole("button",{name:"Done",exact:true}).click();
  }
  assert.deepEqual(errors,[]);
  await writeFile(join(evidence,"report.md"),"Revision: "+process.env.GITHUB_SHA+"\nPR head: "+(process.env.PR_HEAD_SHA || process.env.GITHUB_SHA)+"\nWebKit iPhone 13 emulation, synthetic data only. PASS: tested states, horizontal overflow and uncaught errors. Screenshots require visual review; contrast and physical iPhone not qualified. Configured build tests anonymous gate only.\n");
} finally { await browser.close(); }
