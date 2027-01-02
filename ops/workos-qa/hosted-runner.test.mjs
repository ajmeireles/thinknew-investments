import {test} from "node:test";
import assert from "node:assert/strict";
import {chromium} from "../../frontend/tests/browser-tooling/node_modules/playwright/index.mjs";
import {runJourney} from "./hosted-runner.mjs";

const APP="https://ajmeireles.github.io/thinknew-investments/";
const AUTH="https://real-town-99-staging.authkit.app";
const QA="auth@qa.thinknew.pt";
const SECRET="GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ";
const PASSWORD="Synthetic-only-qa";
const OTP="287082";
const marker="QA-123-1";
const form=(path,body,button="Continue")=>`<form method="post" action="${AUTH}/${path}">${body}<button>${button}</button></form>`;
const input=(label,name,type="text")=>`<label>${label}<input name="${name}" type="${type}"></label>`;
const codeForm=path=>form(path,'<input name="code" autocomplete="one-time-code">',"Verify");
const signIn=()=>form("email",input("Email","email"))+`<a href="${AUTH}/sign-up">Sign up</a>`;
const password=()=>form("password",input("Password","password","password"));
const challenge=()=>'<h1>Verify your authenticator</h1>'+codeForm("challenge");

test("same hosted journey, intercepted provider and application, no outbound network",async()=>{
  // A dead loopback proxy is a second barrier against unintended outbound requests.
  const browser=await chromium.launch({proxy:{server:"http://127.0.0.1:9"}});
  try{
    const context=await browser.newContext({serviceWorkers:"block"});
    const page=await context.newPage();page.setDefaultTimeout(5000);
    let account=false,session=false,wrongPassword=0,wrongMfa=0,mailChecks=0,logouts=0,blocked=0;
    await context.route("**/*",async route=>{
      const req=route.request(),u=new URL(req.url()),data=new URLSearchParams(req.postData()||"");
      console.log("fixture request:",req.method(),u.origin,u.pathname,"session:",session);
      const html=(body,status=200)=>route.fulfill({status,headers:{"cache-control":"no-store"},contentType:"text/html",body:`<!doctype html><html><body>${body}</body></html>`});
      // Script navigation ensures the destination is separately intercepted by Playwright.
      const redirect=url=>html(`<script>location.replace(${JSON.stringify(url)})</script>`);
      if(u.origin===new URL(APP).origin && u.pathname===new URL(APP).pathname){
        const body=session?`<div class="shell"><div class="profile-identity"><span>${QA}</span></div><button onclick="document.querySelector('[role=menuitem]').hidden=false">Account</button><a role="menuitem" hidden href="${AUTH}/logout">Sign out</a></div>`:
          `<main></main><script>function render(){document.querySelector('main').innerHTML=location.hash==='#/app'?'<h1>Bem-vindo de volta</h1>':'<h1>O seu património, finalmente com memória.</h1><a href="${AUTH}/sign-in">Entrar</a>'}render();addEventListener('hashchange',render);</script>`;
        return html(body);
      }
      if(u.pathname==="/favicon.ico" && [AUTH,new URL(APP).origin].includes(u.origin))return route.fulfill({status:404,body:""});
      if(u.origin!==AUTH){blocked++;return route.abort();}
      switch(u.pathname){
        case "/sign-in":return html(signIn());
        case "/sign-up":return html(form("register",input("First name","first")+input("Last name","last")+input("Email","email")));
        case "/register":
          assert.equal(data.get("first"),"ThinkNew");assert.equal(data.get("last"),marker);assert.equal(data.get("email"),QA);
          return html(form("create-password",input("Password","password","password")));
        case "/create-password":
          assert.equal(data.get("password"),PASSWORD);
          account=true;
          return html("<h1>Verify your email</h1>"+codeForm("verify-email"));
        case "/verify-email":
          assert.equal(data.get("code"),"123456");mailChecks++;
          return html(`<h1>Set up an authenticator</h1><a href="otpauth://totp/ThinkNew:auth%40qa.thinknew.pt?secret=${SECRET}">Setup URI</a>`+codeForm("enroll"));
        case "/enroll":
          assert.equal(data.get("code"),OTP);session=true;return redirect(APP+"#/app");
        case "/logout":
          session=false;logouts++;return redirect(APP);
        case "/email":
          assert.equal(data.get("email"),QA);assert.equal(account,true);return html(password());
        case "/password":
          if(data.get("password")!==PASSWORD){wrongPassword++;return html('<p role="alert">Invalid password</p>'+password(),401);}
          return html(challenge());
        case "/challenge":
          if(data.get("code")!==OTP){wrongMfa++;return html('<p role="alert">Invalid code</p>'+challenge(),401);}
          session=true;return redirect(APP+"#/app");
        default: blocked++;return route.abort();
      }
    });
    const stages=[];
    try{
      await runJourney(page,{password:PASSWORD,marker,mailCode:async()=>"123456",
        otp:async secret=>{assert.equal(secret,SECRET);return OTP;},onStage:s=>stages.push(s)});
    }catch(error){
      console.log("synthetic fixture failure:",page.url(),await page.locator("body").innerText().catch(()=>"unavailable"));
      throw error;
    }
    assert.equal(wrongPassword,1);assert.equal(wrongMfa,1);assert.equal(mailChecks,1);
    assert.equal(logouts,2);assert.equal(session,false);assert.equal(blocked,0);
    assert.ok(stages.includes("reload restoration"));assert.ok(stages.includes("second logout"));
  }finally{await browser.close();}
});
