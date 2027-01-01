import test from "node:test";
import assert from "node:assert/strict";
import { parseClientId, appRedirectUri } from "../src/features/auth/config.ts";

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
