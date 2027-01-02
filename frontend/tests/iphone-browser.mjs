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
  async function assertControlContrast(locator, minimum = 4.5) {
    const ratio = await locator.evaluate(element => {
      const color = getComputedStyle(element).color;
      let surface = element;
      let background = getComputedStyle(surface).backgroundColor;
      while (surface.parentElement && (background === "transparent" || background === "rgba(0, 0, 0, 0)")) {
        surface = surface.parentElement;
        background = getComputedStyle(surface).backgroundColor;
      }
      function luminance(value) {
        const match = value.match(/^rgb\((\d+),\s*(\d+),\s*(\d+)\)$/);
        if (!match) throw new Error("Expected opaque RGB: " + value);
        const channels = match.slice(1).map(x => Number(x) / 255).map(x => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4);
        return .2126 * channels[0] + .7152 * channels[1] + .0722 * channels[2];
      }
      const [bright, dark] = [luminance(color), luminance(background)].sort((a,b) => b-a);
      return (bright + .05) / (dark + .05);
    });
    assert.ok(ratio >= minimum, "Control contrast " + ratio.toFixed(2) + " < " + minimum);
  }
  async function checkDensity(expectedScheme) {
    const density = page.getByRole("combobox", {name:"Density"});
    await density.waitFor();
    const style = await density.evaluate(e => ({appearance:getComputedStyle(e).appearance, scheme:getComputedStyle(e).colorScheme, height:e.getBoundingClientRect().height}));
    assert.equal(style.appearance, "none", "Closed control must use explicit appearance in WebKit");
    assert.equal(style.scheme, expectedScheme);
    assert.ok(style.height >= 44, "Density control must be at least 44px high");
    await assertControlContrast(density);
    await density.selectOption("compact");
    assert.match(await page.locator(".shell").getAttribute("class"), /density-compact/);
    await density.selectOption("comfortable");
    assert.match(await page.locator(".shell").getAttribute("class"), /density-comfortable/);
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
    await page.getByRole("button",{name:"Settings",exact:true}).click();
    await checkDensity("light");
    await capture("display-settings-light");
    await page.getByRole("button",{name:"Done",exact:true}).click();
    await page.getByRole("button",{name:"Change theme",exact:true}).click();
    await page.getByRole("menuitem",{name:"Radiant",exact:true}).click();
    await page.getByRole("button",{name:"Toggle dark mode",exact:true}).click();
    await assertControlContrast(page.getByRole("button",{name:"Toggle light mode",exact:true}), 3);
    await capture("radiant-dark");
    await page.getByRole("button",{name:"Change theme",exact:true}).click();
    const selectedPalette = page.getByRole("menuitem",{name:"Radiant",exact:true});
    await assertControlContrast(selectedPalette);
    const paletteBounds = await page.getByRole("menu").evaluate(e => ({left:e.getBoundingClientRect().left,right:e.getBoundingClientRect().right,width:innerWidth}));
    assert.ok(paletteBounds.left >= 0 && paletteBounds.right <= paletteBounds.width + 1, "Palette menu outside viewport: " + JSON.stringify(paletteBounds));
    await capture("radiant-dark-palette");
    await selectedPalette.click();
    await page.getByRole("button",{name:"Settings",exact:true}).click();
    await page.getByRole("dialog",{name:"Display settings"}).waitFor();
    await checkDensity("dark");
    await capture("display-settings");
    await page.getByRole("button",{name:"Done",exact:true}).click();
  }
  assert.deepEqual(errors,[]);
  await writeFile(join(evidence,"report.md"),"Revision: "+process.env.GITHUB_SHA+"\nPR head: "+(process.env.PR_HEAD_SHA || process.env.GITHUB_SHA)+"\nWebKit iPhone 13 emulation, synthetic data only. PASS: tested states, horizontal overflow and uncaught errors. Unconfigured build additionally checks light/dark density selector appearance, 44px height, selection and targeted computed-color contrast, plus dark theme toggle and selected palette contrast and menu viewport bounds. Screenshots require visual review; full accessibility and physical iPhone not qualified. Configured build tests anonymous gate only.\n");
} finally { await browser.close(); }
