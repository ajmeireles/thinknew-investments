// Candidate only: deploy after independent review and PO authorization.
const QA = "auth@qa.thinknew.pt";
const REPOSITORY = "ajmeireles/thinknew-investments";
const ISSUER = "https://token.actions.githubusercontent.com";
const AUDIENCE = "thinknew-workos-staging-qa-inbox";
const WORKFLOW = REPOSITORY + "/.github/workflows/workos-hosted-qa.yml@refs/heads/main";
const PREFIX = "qa-v1:";
const MAX_MAIL = 65536;
const enc = new TextEncoder();
const dec = new TextDecoder();

function bytes(value) {
  if (!/^[A-Za-z0-9_-]+$/.test(value)) throw new Error("invalid token");
  const normalized = value.replace(/-/g, "+").replace(/_/g, "/");
  return Uint8Array.from(atob(normalized + "=".repeat((4 - normalized.length % 4) % 4)), c => c.charCodeAt(0));
}
function jsonPart(value) { return JSON.parse(dec.decode(bytes(value))); }

const JWKS_URL = ISSUER + "/.well-known/jwks";
const MAX_SNAPSHOT_AGE = 2 * 60 * 60 * 1000;

// Emergency use only: an operator-provisioned public-key snapshot from the
// exact issuer, never supplied by a request. Expiry is enforced here.
function snapshotKeys(snapshot, now) {
  if (typeof snapshot !== "string" || snapshot.length > 32768) throw new Error("key verification unavailable");
  const parsed = JSON.parse(snapshot);
  if (parsed.source !== JWKS_URL || !Number.isSafeInteger(parsed.fetched_at_ms) ||
      parsed.fetched_at_ms > now || now - parsed.fetched_at_ms >= MAX_SNAPSHOT_AGE ||
      !Array.isArray(parsed.keys) || parsed.keys.length < 1 || parsed.keys.length > 16)
    throw new Error("key verification unavailable");
  return parsed;
}

async function issuerKeys(fetchKeys, now, snapshot) {
  let response;
  try {
    response = await fetchKeys(JWKS_URL, {redirect: "error"});
  } catch {
    // Only transport failure permits the bounded local trust anchor. A live
    // response (even rejection, malformed data or no matching key) wins.
    return snapshotKeys(snapshot, now);
  }
  if (!response.ok) throw new Error("key verification unavailable");
  return response.json();
}

export async function authorize(token, fetchKeys = fetch, now = Date.now(), snapshot) {
  if (typeof token !== "string" || token.length > 12000) throw new Error("invalid token");
  const parts = token.split(".");
  if (parts.length !== 3) throw new Error("invalid token");
  const header = jsonPart(parts[0]);
  const claims = jsonPart(parts[1]);
  if (header.alg !== "RS256" || typeof header.kid !== "string" || header.crit) throw new Error("invalid token");
  const jwks = await issuerKeys(fetchKeys, now, snapshot);
  if (!Array.isArray(jwks.keys)) throw new Error("invalid key set");
  const matches = jwks.keys.filter(k => k.kid === header.kid && k.kty === "RSA" && k.use === "sig" && (!k.alg || k.alg === "RS256"));
  if (matches.length !== 1) throw new Error("invalid key");
  const key = await crypto.subtle.importKey("jwk", matches[0], {name:"RSASSA-PKCS1-v1_5",hash:"SHA-256"}, false, ["verify"]);
  if (!await crypto.subtle.verify("RSASSA-PKCS1-v1_5", key, bytes(parts[2]), enc.encode(parts[0] + "." + parts[1]))) throw new Error("invalid signature");
  const t = now / 1000;
  if (claims.iss !== ISSUER || claims.aud !== AUDIENCE ||
      claims.repository !== REPOSITORY || claims.repository_id !== "1519321660" ||
      claims.environment !== "workos-staging" || claims.ref !== "refs/heads/main" ||
      claims.workflow_ref !== WORKFLOW || claims.event_name !== "workflow_dispatch" ||
      claims.runner_environment !== "github-hosted" ||
      !/^\d+$/.test(claims.run_id) || !/^\d+$/.test(claims.run_attempt) ||
      !Number.isInteger(claims.iat) || !Number.isInteger(claims.nbf) || !Number.isInteger(claims.exp) ||
      claims.iat > t + 10 || claims.nbf > t + 10 || claims.exp <= t ||
      claims.exp <= claims.iat || claims.exp - claims.iat > 600) throw new Error("invalid claims");
  return claims;
}
function reply(status, body = "") {
  return new Response(body, {status, headers:{"cache-control":"no-store", "content-type":"application/json","x-content-type-options":"nosniff"}});
}

export function makeWorker({fetchKeys = fetch, clock = Date.now} = {}) {
  return {
    async email(message, env) {
      if (message.to.toLowerCase() !== QA || message.rawSize > MAX_MAIL) {message.setReject("Unsupported recipient or message size"); return;}
      const raw = await new Response(message.raw).text();
      if (enc.encode(raw).length > MAX_MAIL) {message.setReject("Unsupported message size"); return;}
      const received = clock();
      await env.INBOX.put(PREFIX + String(received) + ":" + crypto.randomUUID(), raw, {expirationTtl:600});
    },
    async fetch(request, env) {
      const url = new URL(request.url);
      if (url.pathname !== "/v1/qa-mail" || url.search || request.method !== "POST") return reply(404);
      const auth = request.headers.get("authorization") || "";
      let claims;
      const now = clock();
      try { claims = await authorize(auth.startsWith("Bearer ") ? auth.slice(7) : "", fetchKeys, now, env.GITHUB_OIDC_JWKS_SNAPSHOT); }
      catch { return reply(401); }
      try {
        if (request.headers.get("content-type") !== "application/json") return reply(400);
        const body = await request.text();
        if (body.length > 256) return reply(400);
        const {since,run_id,run_attempt} = JSON.parse(body);
        if (run_id !== claims.run_id || run_attempt !== claims.run_attempt ||
            !Number.isSafeInteger(since) || since > now || now-since > 300000 ||
            since < claims.iat*1000-10000) return reply(400);
        const listed = await env.INBOX.list({prefix:PREFIX,limit:100});
        if (!listed.list_complete) return reply(409);
        const fresh = listed.keys.map(k => ({name:k.name,received:Number(k.name.split(":")[1])}))
          .filter(k => Number.isSafeInteger(k.received) && k.received >= since && k.received <= now);
        if (!fresh.length) return reply(404);
        if (fresh.length !== 1) return reply(409);
        const raw = await env.INBOX.get(fresh[0].name,"text");
        if (raw === null) return reply(404);
        if (typeof raw !== "string" || enc.encode(raw).length > MAX_MAIL) return reply(409);
        return reply(200,JSON.stringify({received_ms:fresh[0].received,raw}));
      } catch { return reply(503); }
    }
  };
}
export default makeWorker();
