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

test("prereleases need an exact target", async () => {
  const fs = await import("node:fs/promises");
  const base = new URL("../dist/", import.meta.url);
  const temp = await fs.mkdtemp(new URL(".alpha-", base));
  try {
    const schema = JSON.parse(
      await fs.readFile(
        new URL("protocol/extension-schema.json", base),
        "utf8",
      ),
    );
    schema["x-bowl"].appVersion = "0.1.0-alpha.1";
    await fs.mkdir(temp + "/protocol");
    await fs.writeFile(
      temp + "/protocol/extension-schema.json",
      JSON.stringify(schema),
    );
    await fs.copyFile(new URL("extensions.js", base), temp + "/extensions.js");
    const api = await import(temp + "/extensions.js");
    assert.throws(
      () => api.validateExtension({ ...m, appVersion: ">=0.0.1 <0.2.0" }),
      /Incompatible/,
    );
    assert.equal(
      api.validateExtension({ ...m, appVersion: "0.1.0-alpha.1" }).id,
      m.id,
    );
  } finally {
    await fs.rm(temp, { force: true, recursive: true });
  }
});
