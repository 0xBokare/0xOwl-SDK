import { Browser } from "@bowl/sdk";
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";

const [socketPath, instance, origin] = process.argv.slice(2);
assert.equal(new URL(origin).hostname, "127.0.0.1");
const browser = await Browser.connect({
  socketPath,
  instance,
  label: "Node navigation fixture",
  capabilities: ["metadata", "navigate"],
  credentialProvider: () => readFileSync(0, "utf8").trim(),
});
try {
  const page = browser.authorizedTab();
  assert.equal(await page.origin(), origin);
  assert.equal(await page.title(), "Bowl protocol fixture");
  const result = await page.navigate(origin + "/next");
  assert(result.dispatched && result.authorizationEnds);
} finally {
  await browser.disconnect();
}
console.log("SDK_NAVIGATION_PASS Node");
