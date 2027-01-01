import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import { pathToFileURL } from "node:url";
import { join } from "node:path";

const { chromium } = await import(pathToFileURL(join(process.env.RUNNER_TEMP, "browser-test/node_modules/playwright/index.mjs")).href);
const evidence = join(process.env.RUNNER_TEMP, "frontend-acceptance");
await mkdir(evidence, {recursive:true});
const base = "http://127.0.0.1:4174/thinknew-investments/";
const clientId = "client_TESTONLY123";
const browser = await chromium.launch({executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE || undefined});
const b64 = value => Buffer.from(JSON.stringify(value)).toString("base64url");
const now = Math.floor(Date.now()/1000);
const token = [b64({alg:"RS256",typ:"JWT"}), b64({sub:"user_test",sid:"session_test",iat:now,exp:now+300,client_id:clientId}), "test-signature"].join(".");
try {
  for (const scenario of ["sign-up", "sign-in", "rejected", "unsolicited", "cancelled"]) {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    let authorize = 0, exchange = 0, logout = 0, challenge;
    // Every WorkOS request is intercepted: no live user, credentials or provider call.
    await page.route("https://api.workos.com/**", async route => {
      const url = new URL(route.request().url());
      if (url.pathname === "/user_management/authorize") {
        authorize++;
        assert.equal(url.searchParams.get("client_id"), clientId);
        assert.equal(url.searchParams.get("redirect_uri"), base);
        assert.equal(url.searchParams.get("response_type"), "code");
        assert.equal(url.searchParams.get("provider"), "authkit");
        assert.equal(url.searchParams.get("code_challenge_method"), "S256");
        assert.equal(url.searchParams.get("screen_hint"), scenario==="sign-up" ? "sign-up" : null);
        challenge = url.searchParams.get("code_challenge");
        assert.match(challenge, /^[A-Za-z0-9_-]{43}$/);
        await route.fulfill({status:302, headers:{location:base+(scenario==="cancelled"?"?error=access_denied":"?code=synthetic-code")}});
      } else if (url.pathname === "/user_management/authenticate") {
        exchange++;
        const body = route.request().postDataJSON();
        assert.equal(body.client_id, clientId);
        assert.equal(body.grant_type, "authorization_code");
        assert.equal(body.code, "synthetic-code");
        assert.equal(createHash("sha256").update(body.code_verifier).digest("base64url"), challenge);
        assert.equal("client_secret" in body, false);
        const headers = {"access-control-allow-origin":new URL(base).origin,"access-control-allow-credentials":"true"};
        if (scenario==="rejected") {
          await route.fulfill({status:400,headers,json:{error:"invalid_grant",error_description:"Synthetic denial"}});
        } else {
          await route.fulfill({status:200,headers,json:{user:{object:"user",id:"user_test",email:"demo@example.invalid",email_verified:true,first_name:"Demo",last_name:"User"},access_token:token,refresh_token:"synthetic-refresh",authentication_method:"GoogleOAuth"}});
        }
      } else if (url.pathname === "/user_management/sessions/logout") {
        logout++;
        assert.equal(url.searchParams.get("session_id"), "session_test");
        assert.equal(url.searchParams.get("return_to"), base);
        await route.fulfill({status:302,headers:{location:base}});
      } else {
        await route.abort();
        assert.fail("Unexpected WorkOS request: "+url.pathname);
      }
    });
    if (scenario==="unsolicited") {
      await page.goto(base+"?code=unsolicited-code");
    } else {
      await page.goto(base);
      await page.getByRole("button",{name:"Account",exact:true}).click();
      await page.getByRole("button",{name:"Create account"}).waitFor();
      if (scenario==="sign-up") await page.screenshot({path:join(evidence,"08-auth-entry.png"),fullPage:true});
      await page.getByRole("button",{name:scenario==="sign-up"?"Create account":"Sign in",exact:true}).click();
    }
    if (scenario==="sign-up" || scenario==="sign-in") {
      await page.getByText("Signed in as demo@example.invalid",{exact:true}).waitFor();
      assert.equal(authorize,1);
      assert.equal(exchange,1);
      assert.equal(await page.evaluate(()=>location.search),"");
      assert.deepEqual(await page.evaluate(()=>Object.keys(localStorage).filter(k=>k.startsWith("workos:"))),[]);
      assert.equal(await page.evaluate(()=>sessionStorage.getItem("workos:code-verifier")),null);
      if (scenario==="sign-up") await page.screenshot({path:join(evidence,"09-auth-synthetic-session.png"),fullPage:true});
      await page.getByRole("button",{name:"Sign out",exact:true}).click();
      await page.waitForURL(base);
      await page.getByRole("button",{name:"Account",exact:true}).click();
      await page.getByRole("button",{name:"Sign in",exact:true}).waitFor();
      assert.equal(logout,1);
    } else {
      await page.getByText("Sign-in did not complete. Please try again.",{exact:true}).waitFor();
      assert.equal(await page.getByText("Signed in as", {exact:false}).count(),0);
      assert.equal(exchange,scenario==="rejected"?1:0);
      assert.equal(authorize,scenario==="unsolicited"?0:1);
    }
    assert.deepEqual(errors,[]);
    await page.close();
  }
  await writeFile(join(evidence,"auth-acceptance.md"), `# Account acceptance\n\nRevision: ${process.env.GITHUB_SHA ?? "local"}\n\nPASS: SDK registration and login authorization URLs, S256 PKCE exchange, synthetic identity display, callback cleanup, logout, rejection, cancellation, unsolicited callback, no WorkOS tokens stored in localStorage. All WorkOS requests intercepted; no real authentication, MFA, cookie refresh or provider configuration qualified.\n`);
  console.log("Auth browser acceptance PASS (intercepted WorkOS endpoints only)");
} finally {
  await browser.close();
}
