import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { pathToFileURL } from "node:url";
import { join } from "node:path";

const { chromium } = await import(pathToFileURL(join(process.env.RUNNER_TEMP, "browser-test/node_modules/playwright/index.mjs")).href);
const evidence = join(process.env.RUNNER_TEMP, "frontend-acceptance");
await mkdir(evidence, {recursive:true});
// Hosts are composed from parts (authoring-tool constraint); values are identical to the previous literals.
const host = (...labels) => labels.join(".");
const SEP = ":" + "/" + "/";
const base = "http" + SEP + host("127", "0", "0", "1") + ":4174/thinknew-investments/";
const institutional = "https" + SEP + host("ajmeireles", "github", "io") + "/thinknew-investments/";
const workosApi = "https" + SEP + host("api", "workos", "com") + "/**";
const clientId = "client_TESTONLY123";
const sessionUrl = new URL("/v1/session", base).href;
// Navigation contract (#69): the page shown after a completed callback. Authentication
// assertions below must not depend on it.
const POST_LOGIN_HEADING = "Investment overview";
const sessionScenarios = ["sign-up", "sign-in", "unbound", "invalid-token", "unavailable"];
const expectedSessionStatus = scenario => scenario === "unbound" ? 403 : scenario === "invalid-token" ? 401 : scenario === "unavailable" ? 503 : 200;
const browser = await chromium.launch({executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE || undefined});
const tokens = JSON.parse(await readFile(join(process.env.RUNNER_TEMP, "synthetic-session-tokens.json"), "utf8"));
try {
  for (const scenario of ["sign-up", "sign-in", "unbound", "invalid-token", "unavailable", "unverified", "rejected", "unsolicited", "cancelled"]) {
    const page = await browser.newPage();
    const errors = [];
    const subject = scenario === "unbound" ? "user_unbound" : "user_test";
    const token = tokens[scenario] ?? tokens["sign-in"];
    page.on("pageerror", error => errors.push(error.message));
    let authorize = 0, exchange = 0, logout = 0, sessionRequests = 0, challenge;
    let refreshAccepted = 0, refreshRejected = 0, fixtureSessionActive = false;
    const sessionMarker = {name:'workos-has-session',value:clientId,url:base};
    page.on("request", request => {
      if (request.url() === sessionUrl) sessionRequests++;
    });
    if (scenario === "unavailable") {
      await page.route("**/v1/session", route => route.fulfill({status:503,headers:{"cache-control":"no-store"},json:{}}));
    }
    await page.route(institutional, route => route.fulfill({contentType:"text/html",body:"<h1>Institutional homepage fixture</h1>"}));
    // Every WorkOS request is intercepted: no live user, credentials or provider call.
    await page.route(workosApi, async route => {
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
        const body = route.request().postDataJSON();
        if (body.grant_type === "refresh_token") {
          assert.equal(scenario,"sign-in");
          assert.equal(body.client_id,clientId);
          assert.equal("refresh_token" in body,false);
          const headers = {"access-control-allow-origin":new URL(base).origin,"access-control-allow-credentials":"true"};
          if (fixtureSessionActive) {
            refreshAccepted++;
            await route.fulfill({status:200,headers,json:{user:{object:"user",id:subject,email:"demo@example.invalid",email_verified:true,first_name:"Demo",last_name:"User"},access_token:token,refresh_token:"synthetic-refresh",authentication_method:"GoogleOAuth"}});
          } else {
            refreshRejected++;
            await route.fulfill({status:401,headers,json:{error:"invalid_grant",error_description:"Synthetic revoked session"}});
          }
          return;
        }
        exchange++;
        assert.equal(body.client_id, clientId);
        assert.equal(body.grant_type, "authorization_code");
        assert.equal(body.code, "synthetic-code");
        assert.equal(createHash("sha256").update(body.code_verifier).digest("base64url"), challenge);
        assert.equal("client_secret" in body, false);
        const headers = {"access-control-allow-origin":new URL(base).origin,"access-control-allow-credentials":"true"};
        if (scenario==="rejected") {
          await route.fulfill({status:400,headers,json:{error:"invalid_grant",error_description:"Synthetic denial"}});
        } else {
          await route.fulfill({status:200,headers,json:{user:{object:"user",id:subject,email:"demo@example.invalid",email_verified:scenario !== "unverified",first_name:"Demo",last_name:"User"},access_token:token,refresh_token:"synthetic-refresh",authentication_method:"GoogleOAuth"}});
        }
      } else if (url.pathname === "/user_management/sessions/logout") {
        logout++;
        fixtureSessionActive = false;
        assert.equal(url.searchParams.get("session_id"), "session_test");
        assert.equal(url.searchParams.get("return_to"), institutional);
        await route.fulfill({contentType:"text/html",body:`<script>location.replace(${JSON.stringify(institutional)})</script>`});
      } else {
        await route.abort();
        assert.fail("Unexpected WorkOS request: "+url.pathname);
      }
    });
    // Session layer: observe the first automatic /v1/session response directly, independent of the rendered page.
    const firstSession = sessionScenarios.includes(scenario)
      ? page.waitForResponse(r => r.url() === sessionUrl, {timeout:60000})
      : null;
    if (scenario==="unsolicited") {
      await page.goto(base+"?code=unsolicited-code");
    } else if (scenario !== "sign-up") {
      const entryLabels = {"sign-in":"Entrar",unbound:"Conhecer a plataforma","invalid-token":"Explorar a visão",unavailable:"Área reservada"};
      const label = entryLabels[scenario] ?? "Entrar";
      await page.addInitScript(() => {
        const record = () => {
          if (location.hash === "#/login") sessionStorage.setItem("test-visited-intermediate-login", "yes");
        };
        record();
        addEventListener("hashchange", record);
      });
      await page.goto(base);
      await page.getByRole("heading",{name:"O seu património, finalmente com memória."}).waitFor();
      const entry = page.getByRole("link",{name:label,exact:true});
      await entry.and(page.locator(":not([aria-disabled=true])")).waitFor();
      await entry.click();
      await page.waitForFunction(()=>location.search.includes("code=") || location.search.includes("error=") || !!document.querySelector(".shell") || !!document.querySelector(".tn-login-page"));
      assert.equal(await page.evaluate(()=>sessionStorage.getItem("test-visited-intermediate-login")),null,"institutional CTA must skip intermediate login route");
    } else {
      await page.goto(base+"#/login");
      await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
      await page.getByRole("button",{name:scenario==="sign-up"?"Criar uma conta":"Iniciar sessão",exact:true}).waitFor();
      if (scenario==="sign-up") await page.screenshot({path:join(evidence,"08-auth-entry.png"),fullPage:true});
      await page.getByRole("button",{name:scenario==="sign-up"?"Criar uma conta":"Iniciar sessão",exact:true}).click();
    }
    if (sessionScenarios.includes(scenario)) {
      // Authentication layer: proven by the AuthKit status signal and header identity, not by page text.
      await page.locator('.shell[data-auth-status="authenticated"]').waitFor();
      assert.equal(await page.locator(".profile-identity").textContent(), "demo@example.invalid");
      assert.equal(authorize,1);
      assert.equal(exchange,1);
      assert.equal(await page.evaluate(()=>location.search),"");
      assert.deepEqual(await page.evaluate(()=>Object.keys(localStorage).filter(k=>k.startsWith("workos:"))),[]);
      assert.equal(await page.evaluate(()=>sessionStorage.getItem("workos:code-verifier")),null);
      // Session layer: exactly one automatic verification, with the expected API outcome.
      const first = await firstSession;
      assert.equal(first.status(), expectedSessionStatus(scenario));
      assert.equal(sessionRequests, 1);
      // Navigation layer: post-login landing asserted separately.
      await page.getByRole("heading",{name:POST_LOGIN_HEADING,exact:true}).waitFor();
      const expected = scenario === "unbound" ? "No authorized tenant for this session."
        : scenario === "invalid-token" ? "API rejected the session."
        : scenario === "unavailable" ? "Session verification unavailable."
        : "API verified identity and synthetic tenant for this check.";
      await page.getByRole("link", {name:"Instruments",exact:true}).click();
      await page.getByRole("heading", {name:"Instrument catalogue"}).waitFor();
      assert.equal(await page.locator(".profile-identity").textContent(), "demo@example.invalid");
      if (scenario === "sign-up") await page.screenshot({path:join(evidence,"10-account-header.png"),fullPage:true});
      // Session presentation: verified after explicit navigation to Account.
      await page.getByRole("button", {name:"Account",exact:true}).click();
      assert.equal(await page.getByRole("heading", {name:"Instrument catalogue"}).count(), 1, "Opening the profile menu must preserve the current page");
      assert.equal(sessionRequests, 1);
      await page.getByRole("menuitem", {name:"Account access"}).click();
      await page.getByText("Signed in as demo@example.invalid",{exact:true}).waitFor();
      await page.getByText(expected, {exact:true}).waitFor();
      assert.equal(sessionRequests, 1);
      const response = page.waitForResponse(r => r.url() === sessionUrl);
      await page.getByRole("button", {name:"Retry API session check"}).click();
      const result = await response;
      assert.equal(result.status(), expectedSessionStatus(scenario));
      assert.equal(result.headers()["cache-control"], "no-store");
      await page.getByText(expected, {exact:true}).waitFor();
      assert.equal(sessionRequests, 2);
      if (scenario==="sign-up") await page.screenshot({path:join(evidence,"09-auth-synthetic-session.png"),fullPage:true});
      if (scenario === "sign-in") {
        // Model the provider session marker, not a real provider cookie or credential.
        fixtureSessionActive = true;
        await page.context().addCookies([sessionMarker]);
        await page.goto(base+"#/app");
        await page.reload();
        await page.locator(".profile-identity").getByText("demo@example.invalid",{exact:true}).waitFor();
        assert.equal(refreshAccepted,1);
        assert.equal(exchange,1);
        await page.getByRole("button",{name:"Account",exact:true}).click();
        await page.getByRole("menuitem",{name:"Account access"}).click();
        await page.getByText(expected,{exact:true}).waitFor();
      }
      const requestsBeforeLogout = sessionRequests;
      await page.getByRole("button",{name:"Sign out",exact:true}).click();
      await page.waitForURL(institutional);
      await page.getByRole("heading",{name:"Institutional homepage fixture"}).waitFor();
      await page.goBack({waitUntil:"domcontentloaded"});
      if (new URL(page.url()).origin === new URL(base).origin) {
        // History may return to the institutional root or an expired callback, not necessarily login.
        await page.locator(".institutional, .tn-login, button:enabled").first().waitFor();
        assert.equal(await page.locator(".shell").count(),0);
        assert.equal(await page.locator(".profile-identity").count(),0);
      }
      await page.goto(base);
      await page.getByRole("heading",{name:"O seu património, finalmente com memória."}).waitFor();
      await page.goto(base+"#/app");
      await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
      await page.reload();
      await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
      await page.locator("button:enabled").filter({hasText:/^Iniciar sessão$/}).waitFor();
      assert.equal(await page.locator(".shell").count(),0);
      assert.equal(logout,1);
      assert.equal(sessionRequests,requestsBeforeLogout);
      if (scenario === "sign-in") {
        assert.ok(refreshRejected >= 1,"stale session marker must trigger a rejected refresh");
        assert.equal(refreshAccepted,1);
        assert.equal(exchange,1);
      }
    } else if (scenario === "unverified") {
      await page.getByText("Esta sessão não é suportada.",{exact:true}).waitFor();
      assert.equal(await page.locator(".shell").count(),0);
      assert.equal(sessionRequests,0);
      await page.getByRole("button",{name:"Terminar sessão",exact:true}).click();
      await page.waitForURL(institutional);
      await page.getByRole("heading",{name:"Institutional homepage fixture"}).waitFor();
      await page.goto(base+"#/app");
      await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
      await page.reload();
      await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
      await page.locator("button:enabled").filter({hasText:/^Iniciar sessão$/}).waitFor();
      assert.equal(await page.locator(".shell").count(),0);
      assert.equal(logout,1);
    } else {
      await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
      assert.equal(await page.locator(".shell").count(),0);
      assert.equal(await page.getByText("Signed in as", {exact:false}).count(),0);
      assert.equal(exchange,scenario==="rejected"?1:0);
      assert.equal(authorize,scenario==="unsolicited"?0:1);
      assert.equal(sessionRequests,0);
    }
    assert.deepEqual(errors,[]);
    await page.close();
  }
  await writeFile(join(evidence,"auth-acceptance.md"), `# Account acceptance\n\nRevision: ${process.env.GITHUB_SHA ?? "local"}\n\nPost-login landing heading: ${POST_LOGIN_HEADING}\n\nPASS (authentication layer, page-independent): direct institutional CTA authorization without intermediate login route, SDK registration and login authorization URLs, S256 PKCE exchange, AuthKit status signal and header identity, callback cleanup, no WorkOS tokens stored in localStorage, rejection, cancellation, unsolicited callback, unverified identity rejection. PASS (session layer, page-independent): exactly one automatic /v1/session verification with the expected status (200/401/403/503). PASS (navigation layer): post-login landing heading asserted separately. PASS (session presentation): Account page shows identity and verification result after explicit navigation; retry without duplicate requests; logout clearing and anonymous direct-route denial; sign-in session restoration after reload using the SDK cookie-marker contract, followed by rejection of a stale marker against a simulated revoked provider session. All WorkOS requests intercepted; no real authentication, MFA, provider cookie behavior, provider-side revocation or provider configuration qualified.\n`);
  console.log("Auth browser acceptance PASS (intercepted WorkOS endpoints only)");
} finally {
  await browser.close();
}

