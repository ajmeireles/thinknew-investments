// Manual protected staging QA runner. Never logs browser errors, credentials or URLs.
import {chromium} from "../../frontend/tests/browser-tooling/node_modules/playwright/index.mjs";
import {spawnSync} from "node:child_process";
import assert from "node:assert/strict";
const APP="https://ajmeireles.github.io/thinknew-investments/";
const AUTH="https://real-town-99-staging.authkit.app";
const INBOX="https://auth-qa-inbox.thinknew.pt/v1/qa-mail";
const QA="auth@qa.thinknew.pt";
const audience="thinknew-workos-staging-qa-inbox";
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let stage="configuration";
let browser;
function helper(op, data={}){
  const script="import json,sys; from scripts.workos_qa_helpers import ephemeral_password,totp,verification_code; d=json.load(sys.stdin); op=d.pop('op'); print(ephemeral_password() if op=='password' else totp(d['secret'],d['timestamp']) if op=='totp' else verification_code(d['raw'].encode(),d['received'],d['since'],d['now']))";
  const result=spawnSync("python",["-c",script],{input:JSON.stringify({op,...data}),encoding:"utf8",stdio:["pipe","pipe","pipe"]});
  if(result.status!==0) throw new Error("helper failed");
  return result.stdout.trim();
}
function pass(label){console.log("PASS: "+label);}
async function oidc(){
  const url=new URL(process.env.ACTIONS_ID_TOKEN_REQUEST_URL);
  if(url.protocol!=="https:"||!url.hostname.endsWith(".actions.githubusercontent.com"))throw new Error("untrusted OIDC endpoint");
  url.searchParams.set("audience",audience);
  const r=await fetch(url,{headers:{Authorization:"Bearer "+process.env.ACTIONS_ID_TOKEN_REQUEST_TOKEN},redirect:"error",signal:AbortSignal.timeout(10000)});
  if(!r.ok)throw new Error("OIDC unavailable");
  const {value}=await r.json();if(typeof value!=="string")throw new Error("OIDC malformed");
  return value;
}
async function emailCode(token,since){
  for(let i=0;i<30;i++){
    const r=await fetch(INBOX,{method:"POST",headers:{authorization:"Bearer "+token,"content-type":"application/json"},body:JSON.stringify({since,run_id:process.env.GITHUB_RUN_ID,run_attempt:process.env.GITHUB_RUN_ATTEMPT}),redirect:"error",signal:AbortSignal.timeout(5000)});
    if(r.status===404){await sleep(3000);continue;}
    if(!r.ok)throw new Error("mailbox request rejected");
    const {received_ms,raw}=await r.json();
    return helper("mail",{raw,received:received_ms/1000,since:since/1000,now:Date.now()/1000});
  }
  throw new Error("mail delivery timeout");
}
function authPage(page){assert.equal(new URL(page.url()).origin,AUTH);}
async function clickContinue(page){
  authPage(page);
  await page.getByRole("button",{name:/^Continue(?: with email)?$|^Continuar(?: com e-mail)?$/i}).click();
}
async function codeField(page,code){
  authPage(page);
  const parts=page.locator('input[maxlength="1"]:visible');
  const count=await parts.count();
  if(count===6){
    for(let i=0;i<6;i++)await parts.nth(i).fill(code[i]);
  }else{
    const whole=page.locator('input[autocomplete="one-time-code"]:visible');
    assert.equal(await whole.count(),1);
    await whole.fill(code);
  }
  // AuthKit may auto-submit. Only click if a visible explicit control remains.
  const submit=page.getByRole("button",{name:/^(Verify|Confirm|Continue|Verificar|Confirmar|Continuar)$/i});
  if(new URL(page.url()).origin===AUTH && await submit.count()===1 && await submit.isEnabled()) await submit.click();
}
async function currentCode(secret){
  const remaining=30-Math.floor(Date.now()/1000)%30;
  if(remaining<7)await sleep((remaining+1)*1000);
  return helper("totp",{secret,timestamp:Math.floor(Date.now()/1000)});
}
async function assertApp(page){
  await page.waitForURL(u=>u.origin===new URL(APP).origin&&u.pathname===new URL(APP).pathname);
  await page.locator(".profile-identity").getByText(QA,{exact:true}).waitFor();
  await page.waitForFunction(()=>!location.search);
  assert.deepEqual(await page.evaluate(()=>Object.keys(localStorage).filter(k=>k.startsWith("workos:"))),[]);
  assert.equal(await page.evaluate(()=>sessionStorage.getItem("workos:code-verifier")),null);
}
async function logout(page){
  await page.getByRole("button",{name:"Account",exact:true}).click();
  await page.getByRole("menuitem",{name:"Sign out",exact:true}).click();
  await page.waitForURL(APP);
  await page.getByRole("heading",{name:"O seu património, finalmente com memória."}).waitFor();
  await page.goto(APP+"#/app");
  await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
  assert.equal(await page.locator(".shell").count(),0);
  await page.reload();
  await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
  assert.equal(await page.locator(".shell").count(),0);
}
try{
  assert.equal(process.env.GITHUB_REF,"refs/heads/main");
  assert.equal(process.env.GITHUB_EVENT_NAME,"workflow_dispatch");
  assert.match(process.env.GITHUB_RUN_ID,/^\d+$/);
  assert.match(process.env.GITHUB_RUN_ATTEMPT,/^\d+$/);
  // Only short-lived credentials; no storage or artifact. Browser subprocess
  // does not inherit the OIDC request token or repository secrets.
  const password=helper("password");
  const env=Object.fromEntries(["PATH","HOME","TMPDIR","LANG","PLAYWRIGHT_BROWSERS_PATH"].filter(k=>process.env[k]).map(k=>[k,process.env[k]]));
  browser=await chromium.launch({env});
  const context=await browser.newContext({locale:"en-US",serviceWorkers:"block"});
  await context.route("**/*",route=>{
    const url=new URL(route.request().url());
    return [new URL(APP).origin,AUTH,"https://api.workos.com"].includes(url.origin)?route.continue():route.abort();
  });
  const page=await context.newPage();page.setDefaultTimeout(20000);
  stage="anonymous route";
  await page.goto(APP+"#/app");await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
  assert.equal(await page.locator(".shell").count(),0);pass(stage);
  stage="institutional entry";
  await page.goto(APP);await page.getByRole("link",{name:"Entrar",exact:true}).click();
  await page.waitForURL(u=>u.origin===AUTH);pass(stage);
  stage="registration";
  await page.getByRole("link",{name:/^Sign up$|^Inscrever-se$/i}).click();
  await page.getByLabel(/First name|^Nome$/i).fill("ThinkNew");
  await page.getByLabel(/Last name|Sobrenome|Apelido/i).fill("QA-"+process.env.GITHUB_RUN_ID+"-"+process.env.GITHUB_RUN_ATTEMPT);
  await page.getByLabel(/^Email$|^E-mail$/i).fill(QA);await clickContinue(page);
  authPage(page);await page.getByLabel(/^Password$|Palavra-passe/i).fill(password);
  const token=await oidc(), since=Date.now();
  await clickContinue(page);
  // Never obtain provider-side verification codes directly. Verify delivery
  // through the dedicated inbox, not merely a successful provider response.
  stage="email verification";
  await page.getByText(/verify your email|check your email|verific.*e-mail/i).first().waitFor();
  await codeField(page,await emailCode(token,since));
  await page.getByText(/set up an authenticator|configurar um aplicativo autenticador/i).first().waitFor();pass(stage);
  stage="MFA enrollment";
  const setup=page.getByText(/view (the )?setup key|show setup key|ver a chave de configuração/i,{exact:false});
  assert.equal(await setup.count(),1);await setup.click();
  const text=await page.locator("body").innerText();
  const possible=[...new Set(text.match(/\b[A-Z2-7]{16,128}\b/g)||[])];
  assert.equal(possible.length,1);
  const secret=possible[0];
  await codeField(page,await currentCode(secret));
  stage="authenticated application";await assertApp(page);pass("MFA enrollment and "+stage);
  stage="reload restoration";
  await page.goto(APP+"#/app");await page.reload();await assertApp(page);pass(stage);
  stage="institutional logout";await logout(page);pass(stage);
  stage="second sign-in";
  await page.goto(APP);await page.getByRole("link",{name:"Entrar",exact:true}).click();
  await page.waitForURL(u=>u.origin===AUTH);
  await page.getByLabel(/^Email$|^E-mail$/i).fill(QA);await clickContinue(page);
  authPage(page);await page.getByLabel(/^Password$|Palavra-passe/i).fill(password);await clickContinue(page);
  stage="MFA challenge";
  await page.getByText(/check your authenticator|verify your authenticator|verifique seu aplicativo autenticador/i).first().waitFor();
  const valid=await currentCode(secret);
  const wrong=String((Number(valid)+1)%1000000).padStart(6,"0");
  await codeField(page,wrong);
  await page.getByText(/invalid code|incorrect code|código inválido|código incorreto/i).first().waitFor();
  assert.equal(await page.locator(".shell").count(),0);pass("invalid MFA rejected");
  await codeField(page,await currentCode(secret));await assertApp(page);pass("valid MFA accepted");
  stage="second logout";await logout(page);pass(stage);
  console.log("NOT TESTED: provider-side revocation API, complete accessibility and password failure.");
}catch{
  // Playwright exceptions can include URLs and typed values: never emit them.
  console.error("FAIL or BLOCKED: "+stage+" (no sensitive diagnostics emitted)");
  process.exitCode=1;
}finally{if(browser)await browser.close();}
