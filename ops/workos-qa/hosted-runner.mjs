// Manual protected staging QA runner. Never logs browser errors, credentials or URLs.
import {chromium} from "../../frontend/tests/browser-tooling/node_modules/playwright/index.mjs";
import {spawnSync} from "node:child_process";
import assert from "node:assert/strict";
import {pathToFileURL} from "node:url";
const APP="https://ajmeireles.github.io/thinknew-investments/";
const AUTH="https://real-town-99-staging.authkit.app";
const INBOX="https://auth-qa-inbox.thinknew.pt/v1/qa-mail";
const QA="auth@qa.thinknew.pt";
const audience="thinknew-workos-staging-qa-inbox";
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const safeEnv=()=>Object.fromEntries(["PATH","HOME","TMPDIR","LANG","PLAYWRIGHT_BROWSERS_PATH"].filter(k=>process.env[k]).map(k=>[k,process.env[k]]));
function helper(op, data={}){
  const script="import json,sys; from scripts.workos_qa_helpers import ephemeral_password,totp,verification_code,enrollment_secret; d=json.load(sys.stdin); op=d.pop('op'); print(ephemeral_password() if op=='password' else totp(d['secret'],d['timestamp']) if op=='totp' else enrollment_secret(d['uri']) if op=='enrollment' else verification_code(d['raw'].encode(),d['received'],d['since'],d['now']))";
  const result=spawnSync("python",["-c",script],{input:JSON.stringify({op,...data}),encoding:"utf8",env:safeEnv(),stdio:["pipe","pipe","pipe"]});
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
  await page.goBack();
  if(new URL(page.url()).origin===new URL(APP).origin){
    await page.getByRole("heading",{name:/^Bem-vindo de volta$|^O seu património, finalmente com memória\.$/}).waitFor();
    assert.equal(await page.locator(".shell").count(),0);
    pass("browser back returned to anonymous application");
  }else{
    console.log("NOT TESTED: browser back returned to a different origin");
  }
  await page.goto(APP+"#/app");
  await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
  assert.equal(await page.locator(".shell").count(),0);
  await page.reload();
  await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
  assert.equal(await page.locator(".shell").count(),0);
}
// The same journey runs against a fully intercepted fixture in PR CI.
export async function runJourney(page,{password,marker,mailCode,onStage=()=>{},otp=currentCode}){
  let stage;
  const setStage=value=>{stage=value;onStage(value);};
  setStage("anonymous route");
  await page.goto(APP+"#/app");await page.getByRole("heading",{name:"Bem-vindo de volta"}).waitFor();
  assert.equal(await page.locator(".shell").count(),0);pass(stage);
  setStage("institutional entry");
  await page.goto(APP);await page.getByRole("link",{name:"Entrar",exact:true}).click();
  await page.waitForURL(u=>u.origin===AUTH);pass(stage);
  setStage("registration");
  await page.getByRole("link",{name:/^Sign up$|^Inscrever-se$/i}).click();
  await page.getByLabel(/First name|^Nome$/i).fill("ThinkNew");
  await page.getByLabel(/Last name|Sobrenome|Apelido/i).fill(marker);
  await page.getByLabel(/^Email$|^E-mail$/i).fill(QA);await clickContinue(page);
  authPage(page);await page.getByLabel(/^Password$|Palavra-passe/i).fill(password);
  const since=Date.now();
  await clickContinue(page);
  // Never obtain provider-side verification codes directly. Verify delivery
  // through the dedicated inbox, not merely a successful provider response.
  setStage("email verification");
  await page.getByText(/verify your email|check your email|verific.*e-mail/i).first().waitFor();
  await codeField(page,await mailCode(since));
  await page.getByText(/set up an authenticator|configurar um aplicativo autenticador/i).first().waitFor();pass(stage);
  setStage("MFA enrollment");
  authPage(page);
  // Accept only a provider-supplied otpauth URI. Never infer identity or
  // enrollment parameters from arbitrary text or a bare setup key.
  const uris=await page.locator('a[href^="otpauth://"], input[value^="otpauth://"]').evaluateAll(
    els=>[...new Set(els.map(e=>e.getAttribute("href")||e.value))]);
  assert.equal(uris.length,1,"Provider did not expose a unique enrollment URI");
  const secret=helper("enrollment",{uri:uris[0]});
  await codeField(page,await otp(secret));
  setStage("authenticated application");await assertApp(page);pass("MFA enrollment and "+stage);
  setStage("reload restoration");
  await page.goto(APP+"#/app");await page.reload();await assertApp(page);pass(stage);
  setStage("institutional logout");await logout(page);pass(stage);
  setStage("second sign-in");
  await page.goto(APP);await page.getByRole("link",{name:"Entrar",exact:true}).click();
  await page.waitForURL(u=>u.origin===AUTH);
  await page.getByLabel(/^Email$|^E-mail$/i).fill(QA);await clickContinue(page);
  authPage(page);
  const passwordInput=page.getByLabel(/^Password$|Palavra-passe/i);
  await passwordInput.fill(password+"-wrong");
  await rejected(page,()=>clickContinue(page),/invalid password|incorrect password|invalid credentials|palavra-passe incorreta/i);
  await passwordInput.fill(password);await clickContinue(page);
  pass("invalid password rejected");
  setStage("MFA challenge");
  await page.getByText(/check your authenticator|verify your authenticator|verifique seu aplicativo autenticador/i).first().waitFor();
  const valid=await otp(secret);
  const wrong=String((Number(valid)+1)%1000000).padStart(6,"0");
  await rejected(page,()=>codeField(page,wrong),/invalid code|incorrect code|código inválido|código incorreto/i);
  pass("invalid MFA rejected");
  await codeField(page,await otp(secret));await assertApp(page);pass("valid MFA accepted");
  setStage("second logout");await logout(page);pass(stage);
  console.log("NOT TESTED: provider-side revocation API and complete accessibility.");
}

async function rejected(page,submit,message){
  authPage(page);
  const alert=page.getByRole("alert").filter({hasText:message});
  assert.equal(await alert.count(),0,"Rejection already visible before submission");
  const response=page.waitForResponse(r=>new URL(r.url()).origin===AUTH
    && r.request().method()==="POST" && [400,401,403,422].includes(r.status()));
  await Promise.all([response,submit()]);
  await alert.waitFor();
  authPage(page);
}

async function main(){
  let stage="configuration",browser;
  try{
    assert.equal(process.env.GITHUB_REF,"refs/heads/main");
    assert.equal(process.env.GITHUB_EVENT_NAME,"workflow_dispatch");
    assert.match(process.env.GITHUB_RUN_ID,/^\d+$/);
    assert.match(process.env.GITHUB_RUN_ATTEMPT,/^\d+$/);
    const password=helper("password");
    browser=await chromium.launch({env:safeEnv()});
    const context=await browser.newContext({locale:"en-US",serviceWorkers:"block"});
    await context.route("**/*",route=>{
      const url=new URL(route.request().url());
      return [new URL(APP).origin,AUTH,"https://api.workos.com"].includes(url.origin)?route.continue():route.abort();
    });
    const page=await context.newPage();page.setDefaultTimeout(20000);
    await runJourney(page,{password,marker:"QA-"+process.env.GITHUB_RUN_ID+"-"+process.env.GITHUB_RUN_ATTEMPT,
      onStage:value=>{stage=value;},mailCode:async since=>emailCode(await oidc(),since)});
  }catch{
    console.error("FAIL or BLOCKED: "+stage+" (no sensitive diagnostics emitted)");
    process.exitCode=1;
  }finally{if(browser)await browser.close();}
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href)await main();
