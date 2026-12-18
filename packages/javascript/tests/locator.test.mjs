import test from "node:test";
import assert from "node:assert/strict";
import { Locator } from "../dist/index.js";

test("complete signed-in scan and ambiguity", async () => {
  const item = { name: "Sample", role: "textbox", enabled: true };
  const page = { scan: async () => ({ elements: [item, item] }) };
  const q = new Locator(page, "sam", { partial: true, ignoreCase: true });
  assert.equal(await q.count(), 2);
  assert.equal(await q.one(1), item);
  await assert.rejects(q.one(), { code: "AMBIGUOUS_ELEMENT" });
  page.scan = async () => ({ elements: [item], possiblyTruncated: true });
  await assert.rejects(q.count(), { code: "RATE_LIMITED" });
});
