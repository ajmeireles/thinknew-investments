import test from "node:test";
import assert from "node:assert/strict";
import { checkSession, sessionApiEnabled } from "../src/features/auth/session.ts";

test("session verification is opt-in and strictly loopback only", () => {
  assert.equal(sessionApiEnabled("true", "http://127.0.0.1:4174"), true);
  assert.equal(sessionApiEnabled("true", "http://localhost:5173"), true);
  for (const origin of ["https://ajmeireles.github.io", "https://evil.invalid",
    "https://localhost.evil.invalid", "file:///tmp", "invalid"]) {
    assert.equal(sessionApiEnabled("true", origin), false);
  }
  assert.equal(sessionApiEnabled(undefined, "http://localhost:5173"), false);
});

test("session contract rejects mismatches, failures and redirects", async t => {
  const tenant_id = "00000000-0000-0000-0000-000000000001";
  const valid = { subject: "user_test", tenant_id };
  for (const [status, body, expected] of [
    [200, valid, "API verified identity and synthetic tenant for this check."],
    [200, { ...valid, subject: "another" }, "Session response not supported by this preview."],
    [200, { ...valid, tenant_id: "bad" }, "Session response not supported by this preview."],
    [401, {}, "API rejected the session."],
    [403, {}, "No authorized tenant for this session."],
    [503, {}, "Session verification unavailable."],
  ]) {
    const mock = t.mock.method(globalThis, "fetch", async (path, options) => {
      assert.equal(path, "/v1/session");
      assert.equal(options.headers.Authorization, "Bearer synthetic");
      assert.equal(options.redirect, "error");
      assert.equal(options.credentials, "omit");
      assert.equal(options.cache, "no-store");
      return new Response(JSON.stringify(body), { status });
    });
    try {
      assert.equal(await checkSession(async () => "synthetic", "user_test"), expected);
      assert.equal(mock.mock.callCount(), 1);
    } finally {
      mock.mock.restore();
    }
  }
  t.mock.method(globalThis, "fetch", async () => { throw new Error("redirect"); });
  assert.equal(await checkSession(async () => "synthetic", "user_test"),
    "Session verification unavailable.");
});


test("cancelled token acquisition does not send an API request", async t => {
  const controller = new AbortController();
  const fetch = t.mock.method(globalThis, "fetch", async () => { throw new Error("unexpected"); });
  await checkSession(async () => {controller.abort(); return "synthetic";}, "user_test", controller.signal);
  assert.equal(fetch.mock.callCount(), 0);
});

test("permanently pending token acquisition times out without an HTTP request", async t => {
  const request = t.mock.method(globalThis, "fetch", async () => { throw Error("unexpected fetch"); });
  const result = await checkSession(() => new Promise(() => {}), "user_test");
  assert.equal(result, "Session verification unavailable.");
  assert.equal(request.mock.callCount(), 0);
});

test("cancel while token acquisition remains pending returns promptly and never fetches", async t => {
  const controller = new AbortController();
  const request = t.mock.method(globalThis, "fetch", async () => { throw Error("unexpected fetch"); });
  let started;
  const acquisitionStarted = new Promise(resolve => {started = resolve;});
  const pending = checkSession(() => {started(); return new Promise(() => {});}, "user_test", controller.signal);
  await acquisitionStarted;
  controller.abort();
  assert.equal(await pending, "Session verification unavailable.");
  assert.equal(request.mock.callCount(), 0);
});

test("already cancelled checks never acquire a token", async t => {
  const controller = new AbortController();
  controller.abort();
  let called = false;
  const request = t.mock.method(globalThis, "fetch", async () => {throw Error("unexpected fetch");});
  assert.equal(await checkSession(async () => {called = true; return "synthetic";}, "user_test", controller.signal),
    "Session verification unavailable.");
  assert.equal(called, false);
  assert.equal(request.mock.callCount(), 0);
});
