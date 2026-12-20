import test from "node:test";
import assert from "node:assert/strict";
import {
  createExtension,
  buildExtension,
  validateExtension,
} from "../dist/index.js";
const m = createExtension("local.demo", [
  { action: "roleCount", role: "button" },
]);
test("portable manifest round trip", () => {
  const b = buildExtension(m);
  assert.equal(b.sha256.length, 64);
  assert.deepEqual(validateExtension(JSON.parse(b.json)), m);
});
test("strict local definitions", () => {
  for (const patch of [
    { id: "zero.demo" },
    { appVersion: "9.0.0" },
    { permissions: ["data.export"] },
    { code: "script" },
    { name: "😀".repeat(51) },
    { name: "misleading\u202e" },
    { manifestVersion: 1 },
  ])
    assert.throws(() => validateExtension({ ...m, ...patch }));
});
test("reject unsafe operations", () => {
  for (const steps of [
    [{ action: "preview" }],
    [
      { action: "extractTable" },
      { action: "sort", column: "constructor", direction: "asc" },
    ],
    [{ action: "roleCount", role: "unknown" }],
    [{ action: "execute" }],
  ])
    assert.throws(() => createExtension("local.demo", steps));
});
