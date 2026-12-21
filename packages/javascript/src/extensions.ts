import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { createHash } from "node:crypto";
import type { Ajv } from "ajv";
const schema = JSON.parse(
  readFileSync(
    new URL("./protocol/extension-schema.json", import.meta.url),
    "utf8",
  ),
);
const rules = schema["x-bowl"];
const ajv: Ajv = new (createRequire(import.meta.url)("ajv"))({
  strict: false,
  ownProperties: true,
});
const check = ajv.compile(schema);
export type ExtensionStep = {
  action: string;
  column?: string;
  value?: string;
  direction?: "asc" | "desc";
  rows?: number;
  role?: string;
};
export interface ExtensionDefinition {
  manifestVersion: 1 | 2;
  id: string;
  version: string;
  author: string;
  name: string;
  description: string;
  category: string;
  appVersion: string;
  license?: string;
  permissions: string[];
  entry: { type: "declarative"; steps: ExtensionStep[] };
}
export function createExtension(
  id: string,
  steps: ExtensionStep[],
): ExtensionDefinition {
  return validateExtension({
    manifestVersion: 2,
    id,
    name: "Local example",
    description: "Inspect a synthetic fixture",
    author: "Local developer",
    license: "MIT",
    category: "developer",
    version: "1.0.0",
    appVersion: rules.appVersion,
    permissions: [...new Set(steps.map((x) => rules.scopes[x.action]))],
    entry: { type: "declarative", steps },
  });
}
export function validateExtension(input: unknown): ExtensionDefinition {
  const raw = JSON.stringify(input);
  if (!raw || Buffer.byteLength(raw) > rules.bytes) throw Error("Invalid size");
  const m: ExtensionDefinition = JSON.parse(raw);
  if (!check(m) || m.id.startsWith("zero."))
    throw Error("Invalid local definition");
  const n = (v: string) =>
    v
      .split(".")
      .map((x) => x.padStart(6, "0"))
      .join("");
  const b = new RegExp(rules.interval).exec(m.appVersion);
  if (
    m.appVersion !== rules.appVersion &&
    (!b ||
      rules.appVersion.includes("-") ||
      n(b[1]) > n(rules.appVersion) ||
      n(b[2]) <= n(rules.appVersion))
  )
    throw Error("Incompatible browser");
  if (
    m.name.length > 100 ||
    m.author.length > 100 ||
    m.description.length > 500 ||
    (m.license?.length ?? 0) > 48 ||
    m.entry.steps.some((s) => (s.value?.length ?? 0) > 200)
  )
    throw Error("Text exceeds browser limit");
  const needed = new Set<string>();
  let data = false;
  for (const x of m.entry.steps) {
    if (
      x.column &&
      ["constructor", "prototype", "__proto__"].includes(x.column)
    )
      throw Error("Unsafe column");
    if (!data && rules.requiresDataset.includes(x.action))
      throw Error("Extract first");
    data ||= rules.extracts.includes(x.action);
    needed.add(rules.scopes[x.action]);
  }
  if (data && m.permissions.includes("data.export")) needed.add("data.export");
  if (
    needed.size !== m.permissions.length ||
    [...needed].some((x) => !m.permissions.includes(x))
  )
    throw Error("Permissions do not match");
  JSON.stringify(m, (_, v) => {
    if (
      typeof v === "string" &&
      /[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]/.test(v)
    )
      throw Error("Unsafe characters");
    return v;
  });
  return m;
}
export function buildExtension(input: unknown) {
  const json =
    JSON.stringify(
      validateExtension(input),
      (_, x) =>
        x && typeof x === "object" && !Array.isArray(x)
          ? Object.fromEntries(
              Object.keys(x)
                .sort()
                .map((k) => [k, x[k]]),
            )
          : x,
      2,
    ) + "\n";
  return { json, sha256: createHash("sha256").update(json).digest("hex") };
}
