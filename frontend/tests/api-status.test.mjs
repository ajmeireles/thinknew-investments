import { test } from "node:test";
import assert from "node:assert/strict";
import { checkApi } from "../src/features/api/status.ts";

test("capability status distinguishes configuration, reachability and contract", async t => {
  assert.match(await checkApi(undefined), /not configured/);
  assert.match(await checkApi("http://example.com"), /configuration invalid/);
  for (const base of ["https://user:secret@example.com", "https://example.com/path", "https://example.com/?x=1", "https://example.com/#fragment"]) {
    assert.match(await checkApi(base), /configuration invalid/);
  }
  const mock = t.mock.method(globalThis, "fetch", async (url, options) => {
    assert.equal(url.href, "https://example.com/v1/capabilities");
    assert.equal(options.credentials, "omit");
    assert.equal(options.redirect, "error");
    return Response.json({mode:"foundation", authenticated_data:false, private_data:false});
  });
  assert.match(await checkApi("https://example.com"), /API reachable/);
  mock.mock.mockImplementation(async () => Response.json({mode:"other"}));
  assert.match(await checkApi("https://example.com"), /contract not supported/);
  mock.mock.mockImplementation(async () => Response.json(null));
  assert.match(await checkApi("https://example.com"), /contract not supported/);
  mock.mock.mockImplementation(async () => new Response("", {status:503}));
  assert.match(await checkApi("https://example.com"), /API unavailable/);
  mock.mock.mockImplementation(async () => { throw new Error("offline"); });
  assert.match(await checkApi("https://example.com"), /API unavailable/);
});
