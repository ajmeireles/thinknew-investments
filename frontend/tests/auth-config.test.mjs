import test from "node:test";
import assert from "node:assert/strict";
import { parseClientId, appRedirectUri, institutionalSiteUrl } from "../src/features/auth/config.ts";

test("only public WorkOS client identifiers enable authentication", () => {
  assert.equal(parseClientId("client_01TEST123"), "client_01TEST123");
  for (const value of [undefined, "", "sk_secret", "client_", "client_a/b", " client_123", "https://evil.test", 123]) {
    assert.equal(parseClientId(value), null);
  }
});
test("callback uses the deployed application base, not untrusted URL parameters", () => {
  assert.equal(appRedirectUri("https://ajmeireles.github.io", "/thinknew-investments/"),
    "https://ajmeireles.github.io/thinknew-investments/");
});
test("logout falls back to the institutional site and accepts only HTTPS return URLs", () => {
  assert.equal(institutionalSiteUrl("https://example.test/logout"), "https://example.test/logout");
  assert.match(institutionalSiteUrl(undefined), /^https:\/\/thinknew-financial-historical-layout-preview-20270101\.fantasticroot65\.chatgpt\.site\/$/);
  assert.match(institutionalSiteUrl("http://example.test"), /^https:\/\/thinknew-financial-historical-layout-preview-20270101\.fantasticroot65\.chatgpt\.site\/$/);
});
