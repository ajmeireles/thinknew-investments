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
test("logout permits only the approved institutional root", () => {
  const root = "https://ajmeireles.github.io/thinknew-investments/";
  for (const value of [root, undefined, "", " ", "https://example.test/logout", "http://example.test", "javascript:alert(1)", "https://ajmeireles.github.io/thinknew-investments/#/login", "https://ajmeireles.github.io/thinknew-investments/?redirect=evil", "https://user:pass@ajmeireles.github.io/thinknew-investments/"]) {
    assert.equal(institutionalSiteUrl(value), root);
  }
});
