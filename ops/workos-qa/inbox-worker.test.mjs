import test from "node:test";
import assert from "node:assert/strict";
import {makeWorker,authorize} from "./inbox-worker.mjs";
const now=1700000000000;
const clock=()=>now;
const keys=await crypto.subtle.generateKey({name:"RSASSA-PKCS1-v1_5",modulusLength:2048,publicExponent:new Uint8Array([1,0,1]),hash:"SHA-256"},true,["sign","verify"]);
const jwk={...await crypto.subtle.exportKey("jwk",keys.publicKey),kid:"fixture",use:"sig",alg:"RS256"};
const claims={iss:"https://token.actions.githubusercontent.com",aud:"thinknew-workos-staging-qa-inbox",repository:"ajmeireles/thinknew-investments",repository_id:"1519321660",environment:"workos-staging",ref:"refs/heads/main",workflow_ref:"ajmeireles/thinknew-investments/.github/workflows/workos-hosted-qa.yml@refs/heads/main",event_name:"workflow_dispatch",runner_environment:"github-hosted",run_id:"123",run_attempt:"1",iat:now/1000-5,nbf:now/1000-5,exp:now/1000+120};
const b64=x=>Buffer.from(x).toString("base64url");
async function token(overrides={},header={}){
  const first=b64(JSON.stringify({alg:"RS256",kid:"fixture",...header}))+"."+b64(JSON.stringify({...claims,...overrides}));
  return first+"."+b64(await crypto.subtle.sign("RSASSA-PKCS1-v1_5",keys.privateKey,Buffer.from(first)));
}
const fetchKeys=async (url,options)=>{assert.equal(url,"https://token.actions.githubusercontent.com/.well-known/jwks");assert.equal(options.redirect,"error");return Response.json({keys:[jwk]});};
test("valid exact runner claims",async()=>assert.equal((await authorize(await token(),fetchKeys,now)).run_id,"123"));
test("wrong audience, environment, ref, repo, workflow, event and expiry rejected",async()=>{
  for(const wrong of [{aud:"other"},{environment:"dev"},{ref:"refs/heads/other"},{repository_id:"42"},{workflow_ref:"other"},{event_name:"pull_request"},{runner_environment:"self-hosted"},{exp:now/1000-1},{nbf:now/1000+30}]){
    await assert.rejects(authorize(await token(wrong),fetchKeys,now));
  }
});
test("tampered signature and algorithm rejected",async()=>{
  const t=await token();const parts=t.split(".");parts[2]="A"+parts[2].slice(1);if(parts[2]===t.split(".")[2])parts[2]="B"+parts[2].slice(1);
  await assert.rejects(authorize(parts.join("."),fetchKeys,now));
  await assert.rejects(authorize(await token({}, {alg:"none"}),fetchKeys,now));
});
function fixture(entries=[]){
 let reads=0;
 const env={INBOX:{list:async()=>{reads++;return {keys:entries.map(x=>({name:x[0]})),list_complete:true}},get:async k=>entries.find(x=>x[0]===k)?.[1]??null}};
 return {env,worker:makeWorker({fetchKeys,clock}),reads:()=>reads};
}
async function request(t,extra={}){
 return new Request("https://qa.example.invalid/v1/qa-mail",{method:"POST",headers:{"content-type":"application/json",authorization:"Bearer "+t},body:JSON.stringify({since:now-1000,run_id:"123",run_attempt:"1",...extra})});
}
test("unauthorized never reads KV",async()=>{const f=fixture();assert.equal((await f.worker.fetch(await request("bad"),f.env)).status,401);assert.equal(f.reads(),0)});
test("correct authorized fresh mail; no cache",async()=>{const f=fixture([["qa-v1:"+(now-500)+":id","synthetic fixture"]]);const r=await f.worker.fetch(await request(await token()),f.env);assert.equal(r.status,200);assert.equal(r.headers.get("cache-control"),"no-store");assert.equal((await r.json()).raw,"synthetic fixture")});
test("stale, ambiguous, wrong run rejected",async()=>{
 const t=await token();
 for(const [items,status] of [[[["qa-v1:"+(now-1500)+":id","old"]],404],[[["qa-v1:"+now+":id","1"],["qa-v1:"+now+":id2","2"]],409]]){
 const f=fixture(items);assert.equal((await f.worker.fetch(await request(t),f.env)).status,status);
 }
 const f=fixture();assert.equal((await f.worker.fetch(await request(t,{run_id:"456"}),f.env)).status,400);assert.equal(f.reads(),0);
});
test("email recipient and TTL controls",async()=>{
 const writes=[];let rejects=0;
 const worker=makeWorker({clock});const env={INBOX:{put:async(...a)=>writes.push(a)}};
 const mail=(to,rawSize)=>({to,rawSize,raw:"synthetic raw",setReject:()=>rejects++});
 await worker.email(mail("other@example.invalid",13),env);await worker.email(mail("auth@qa.thinknew.pt",70000),env);
 await worker.email(mail("auth@qa.thinknew.pt",13),env);
 assert.equal(rejects,2);assert.equal(writes.length,1);assert.equal(writes[0][2].expirationTtl,600);assert.ok(writes[0][0].startsWith("qa-v1:"+now+":"));
});

const offline=async()=>{throw new Error("transport unavailable")};
const snapshot=(overrides={})=>JSON.stringify({source:"https://token.actions.githubusercontent.com/.well-known/jwks",fetched_at_ms:now-1000,keys:[jwk],...overrides});
test("fresh operator snapshot verifies signature only during network failure",async()=>{
  assert.equal((await authorize(await token(),offline,now,snapshot())).run_id,"123");
  await assert.rejects(authorize(await token({aud:"other"}),offline,now,snapshot()));
  await assert.rejects(authorize(await token({}, {kid:"other"}),offline,now,snapshot()));
  const t=await token();const parts=t.split(".");parts[2]=(parts[2][0]==="A"?"B":"A")+parts[2].slice(1);
  await assert.rejects(authorize(parts.join("."),offline,now,snapshot()));
});
test("expired, future, foreign, malformed and absent snapshots fail closed",async()=>{
  const t=await token();
  for(const s of [undefined,"{}",snapshot({source:"https://example.invalid/jwks"}),snapshot({fetched_at_ms:now-7200000}),snapshot({fetched_at_ms:now+1}),snapshot({keys:[]})]){
    await assert.rejects(authorize(t,offline,now,s));
  }
});
test("live JWKS always prevails; never fallback on HTTP or key rejection",async()=>{
  const t=await token();
  for(const live of [async()=>new Response("",{status:503}),async()=>Response.json({keys:[]}),async()=>Response.json({invalid:true})]){
    await assert.rejects(authorize(t,live,now,snapshot()));
  }
  assert.equal((await authorize(t,fetchKeys,now,"malformed")).run_id,"123");
});
test("snapshot cannot bypass mailbox request validation; probe never reads KV",async()=>{
  const f=fixture();
  const worker=makeWorker({fetchKeys:offline,clock});
  f.env.GITHUB_OIDC_JWKS_SNAPSHOT=snapshot();
  const t=await token();
  assert.equal((await worker.fetch(new Request("https://qa.example.invalid/v1/qa-mail",{method:"POST",headers:{"content-type":"application/json",authorization:"Bearer "+t},body:"{}"}),f.env)).status,400);
  assert.equal(f.reads(),0);
  f.env.GITHUB_OIDC_JWKS_SNAPSHOT=snapshot({fetched_at_ms:now-7200000});
  assert.equal((await worker.fetch(await request(t),f.env)).status,401);
  assert.equal(f.reads(),0);
});
